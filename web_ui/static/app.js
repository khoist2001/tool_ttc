(() => {
  "use strict";

  const state = {
    snapshot: null,
    logs: [],
    filter: "all",
    search: "",
    clockOffset: 0, // server_time - client_time (seconds)
    settingsDirty: false,
    displayedXu: 0,
    lastKnownXu: 0,
    newestLogKey: null,
  };

  const $ = (id) => document.getElementById(id);

  // ==================== HELPERS ====================
  function escapeHtml(str) {
    return String(str ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function formatNumber(n) {
    const num = Number(n || 0);
    return Number.isFinite(num) ? num.toLocaleString("vi-VN") : "0";
  }

  function formatDuration(sec) {
    const s = Math.max(0, Math.floor(sec));
    const h = String(Math.floor(s / 3600)).padStart(2, "0");
    const m = String(Math.floor((s % 3600) / 60)).padStart(2, "0");
    const r = String(s % 60).padStart(2, "0");
    return `${h}:${m}:${r}`;
  }

  function showToast(msg, type = "info") {
    const stack = $("toastStack");
    const el = document.createElement("div");
    el.className = `toast toast-${type}`;
    el.textContent = msg;
    stack.appendChild(el);
    setTimeout(() => {
      el.style.opacity = "0";
      setTimeout(() => el.remove(), 220);
    }, 3200);
  }

  function spawnCoinPop(amount) {
    const layer = $("coinFloatLayer");
    const xuEl = $("kpiXu");
    if (layer && amount > 0) {
      const pop = document.createElement("span");
      pop.className = "coin-pop";
      pop.textContent = `+${formatNumber(amount)} Xu`;
      layer.appendChild(pop);
      setTimeout(() => pop.remove(), 1350);
    }
    if (xuEl) {
      xuEl.classList.remove("xu-pop");
      void xuEl.offsetWidth;
      xuEl.classList.add("xu-pop");
    }
    if (window.FX3D) window.FX3D.coinBurst();
  }

  function animateXuCounter(targetXu) {
    const target = Number(targetXu || 0);
    const start = state.displayedXu;
    if (start === target) {
      $("kpiXu").textContent = formatNumber(target);
      return;
    }
    const diff = target - start;
    const dur = Math.min(550, Math.max(180, Math.abs(diff) * 0.4));
    const t0 = performance.now();
    function step(now) {
      const t = Math.min(1, (now - t0) / dur);
      const eased = 1 - Math.pow(1 - t, 3);
      const cur = Math.round(start + diff * eased);
      state.displayedXu = cur;
      $("kpiXu").textContent = formatNumber(cur);
      if (t < 1) requestAnimationFrame(step);
    }
    requestAnimationFrame(step);
  }

  async function apiPost(url, payload = {}) {
    const res = await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await res.json().catch(() => ({ ok: false, error: "Phản hồi lỗi từ server" }));
    if (!res.ok || data.ok === false) {
      throw new Error(data.error || `HTTP ${res.status}`);
    }
    return data;
  }

  async function apiGet(url) {
    const res = await fetch(url);
    return res.json();
  }

  // ==================== RENDERING ====================
  function renderState(snap) {
    state.snapshot = snap;
    if (snap.server_time) {
      state.clockOffset = snap.server_time - Date.now() / 1000;
    }

    // Sync 3D holographic engine with live worker status
    if (window.FX3D) window.FX3D.setMode(snap.status);

    // 1. Status pill & main buttons
    const pill = $("statusPill");
    const labelMap = {
      idle: "Sẵn sàng",
      running: "Đang chạy",
      paused: "Tạm dừng",
      stopping: "Đang dừng...",
    };
    pill.className = `status-pill status-${snap.status}`;
    $("statusLabel").textContent = labelMap[snap.status] || snap.status;

    const isRunning = snap.status === "running";
    const isPaused = snap.status === "paused";
    const isIdle = snap.status === "idle";

    $("btnStart").disabled = !isIdle;
    $("btnPause").disabled = !(isRunning || isPaused);
    $("btnPauseText").textContent = isPaused ? "Tiếp tục" : "Tạm dừng";
    $("btnStop").disabled = isIdle || snap.status === "stopping";
    $("telemetryBar").classList.toggle("is-running", isRunning);

    // 2. Top TTC account pill
    const ttcTop = $("ttcUserTop");
    const ttcBadge = $("ttcBadge");
    if (snap.ttc_account) {
      ttcTop.textContent = `${snap.ttc_account.user} · ${formatNumber(snap.ttc_account.xu)} Xu`;
      ttcBadge.classList.add("logged-in");
    } else {
      ttcTop.textContent = "Chưa đăng nhập TTC";
      ttcBadge.classList.remove("logged-in");
    }

    // 3. KPI cards with smooth rolling Xu counter
    const newXu = snap.ttc_account ? Number(snap.ttc_account.xu || 0) : 0;
    animateXuCounter(newXu);
    state.lastKnownXu = newXu;

    $("kpiSessionXu").textContent = `+${formatNumber(snap.stats.session_xu)} Xu`;
    $("kpiSuccess").textContent = formatNumber(snap.stats.success);
    $("kpiFailed").textContent = formatNumber(snap.stats.failed);
    const totalDone = (snap.stats.success || 0) + (snap.stats.failed || 0);
    const rate = totalDone > 0 ? Math.round((snap.stats.success / totalDone) * 100) : 0;
    $("kpiRate").textContent = `${rate}%`;

    const activeFb = snap.fb_accounts.find((a) => a.active);
    const liveCount = snap.fb_accounts.filter((a) => a.status === "live" || a.status === "warning").length;
    const cpCount = snap.fb_accounts.filter((a) => a.status === "checkpoint").length;
    $("kpiActiveNick").textContent = activeFb ? `${activeFb.name}` : "Chưa nạp Cookie";
    $("kpiNickSummary").textContent = `${liveCount} LIVE · ${cpCount} Checkpoint`;
    $("tabCookieCount").textContent = String(liveCount);
    $("tabProxyCount").textContent = String(snap.proxy_stats.live || 0);

    // 4. Phase text & spinner
    $("phaseText").textContent = snap.phase || "Sẵn sàng";
    $("phaseSpinner").classList.toggle("hidden", !isRunning);

    // 5. Jobs grid (live toggleable!)
    renderJobsGrid(snap);

    // 6. Settings inputs
    $("toggleAutoSwitch").checked = Boolean(snap.settings.auto_switch);
    if (!state.settingsDirty) {
      $("inpDelay").value = snap.settings.delay_sec ?? 15;
      $("inpRunPerAcc").value = snap.settings.run_per_acc ?? 10;
      $("inpBreakLimit").value = snap.settings.job_break_limit ?? 3;
    }

    // 7. Saved TTC accounts & FB accounts & Proxy stats
    renderSavedTtc(snap);
    renderFbAccounts(snap);
    const ps = snap.proxy_stats || {};
    $("proxyStatsText").textContent = ps.total
      ? `LIVE: ${ps.live}/${ps.total} (Chết: ${ps.dead})`
      : "Chưa dùng Proxy";
  }

  function renderJobsGrid(snap) {
    const grid = $("jobsGrid");
    const selectedSet = new Set(snap.settings.selected_keys || []);
    const cooldowns = snap.task_cooldowns || {};

    grid.innerHTML = (snap.nv_config || [])
      .map((item) => {
        const isSel = selectedSet.has(item.id);
        const cd = cooldowns[item.key];
        const badge = cd ? `<span class="job-chip-badge">${cd}s</span>` : "";
        return `
          <button type="button" class="job-chip ${isSel ? "selected" : ""}" data-job-id="${escapeHtml(item.id)}" aria-pressed="${isSel}">
            <span class="job-chip-main">
              <span class="job-chip-key-row">
                <span class="job-led" aria-hidden="true"></span>
                <span class="job-chip-key">${escapeHtml(item.key)}</span>
              </span>
              <span class="job-chip-name">${escapeHtml(item.name)}</span>
            </span>
            ${badge}
          </button>
        `;
      })
      .join("");
  }

  function renderSavedTtc(snap) {
    const list = $("savedTtcList");
    const items = snap.saved_ttc || [];
    if (!items.length) {
      list.innerHTML = `<div class="empty-hint">Chưa có tài khoản TTC nào được lưu. Nhập Access_token bên dưới.</div>`;
      return;
    }
    const activeIdx = snap.ttc_account ? snap.ttc_account.token_idx : -1;
    list.innerHTML = items
      .map((acc) => {
        const isAct = acc.index === activeIdx;
        return `
          <div class="list-item ${isAct ? "is-active" : ""}">
            <div class="list-item-info">
              <span class="list-item-title">${escapeHtml(acc.user)} ${isAct ? '<span class="badge badge-success">Đang dùng</span>' : ""}</span>
              <span class="list-item-sub mono">Xu: ${formatNumber(acc.xu)} · ${escapeHtml(acc.token_preview)}</span>
            </div>
            <div class="list-item-actions">
              <button class="btn btn-sm ${isAct ? "btn-secondary" : "btn-primary"} btn-3d" data-ttc-login="${acc.index}" type="button">${isAct ? "Làm mới" : "Chọn"}</button>
              <button class="btn btn-sm btn-danger" data-ttc-del="${acc.index}" type="button" aria-label="Xóa tài khoản">Xóa</button>
            </div>
          </div>
        `;
      })
      .join("");
  }

  function renderFbAccounts(snap) {
    const list = $("fbList");
    const items = snap.fb_accounts || [];
    if (!items.length) {
      list.innerHTML = `<div class="empty-hint">Chưa nạp Cookie Facebook. Bấm "Nạp từ cookie_fb.txt" để kiểm tra nhanh.</div>`;
      return;
    }
    const badgeMap = {
      live: `<span class="badge badge-success">LIVE</span>`,
      warning: `<span class="badge badge-warning">CẢNH BÁO</span>`,
      checkpoint: `<span class="badge badge-error">CHECKPOINT</span>`,
      dead: `<span class="badge badge-error">DIE</span>`,
    };
    list.innerHTML = items
      .map((fb) => {
        const canSelect = (fb.status === "live" || fb.status === "warning") && !fb.active;
        return `
          <div class="list-item ${fb.active ? "is-active" : ""}">
            <div class="list-item-info">
              <span class="list-item-title">${escapeHtml(fb.name)} ${badgeMap[fb.status] || ""}</span>
              <span class="list-item-sub mono">ID: ${escapeHtml(fb.id)} · ${fb.jobs_done} job · ${escapeHtml(fb.reason)}</span>
            </div>
            <div class="list-item-actions">
              ${
                fb.active
                  ? `<span class="badge badge-info">Đang chạy</span>`
                  : canSelect
                    ? `<button class="btn btn-sm btn-secondary" data-fb-select="${fb.index}" type="button">Đặt chạy</button>`
                    : ""
              }
            </div>
          </div>
        `;
      })
      .join("");
  }

  function renderLogs(animateTop = false) {
    const tbody = $("logTableBody");
    const q = state.search.trim().toLowerCase();
    const filtered = state.logs.filter((row) => {
      if (state.filter === "success" && !(row.type === "job" && row.status === "success")) return false;
      if (state.filter === "error" && !(row.type === "job" && row.status === "error")) return false;
      if (state.filter === "system" && row.type !== "system") return false;
      if (q) {
        const hay = `${row.post_id || ""} ${row.job_key || ""} ${row.nick || ""} ${row.detail || ""} ${row.message || ""}`.toLowerCase();
        if (!hay.includes(q)) return false;
      }
      return true;
    });

    if (!filtered.length) {
      tbody.innerHTML = `<tr class="empty-row"><td colspan="8">Không có dòng nhật ký phù hợp.</td></tr>`;
      return;
    }

    tbody.innerHTML = filtered
      .map((row, idx) => {
        const enterCls = animateTop && idx === 0 ? " row-enter" : "";
        if (row.type === "system") {
          return `
            <tr class="sys-row sys-${escapeHtml(row.level || "info")}${enterCls}">
              <td class="mono">—</td>
              <td class="mono">${escapeHtml(row.time)}</td>
              <td colspan="6">${escapeHtml(row.message)}</td>
            </tr>
          `;
        }
        const ok = row.status === "success";
        return `
          <tr class="${ok ? "job-ok" : "job-err"}${enterCls}">
            <td class="mono">${escapeHtml(row.stt)}</td>
            <td class="mono">${escapeHtml(row.time)}</td>
            <td>${escapeHtml(row.nick)}</td>
            <td><span class="badge badge-type">${escapeHtml(row.job_key)}</span></td>
            <td class="mono">${escapeHtml(row.post_id)}</td>
            <td><span class="badge ${ok ? "badge-success" : "badge-error"}">${escapeHtml(row.status_text)}</span></td>
            <td class="mono ${ok ? "text-green" : "text-danger"}">${ok ? "+" + formatNumber(row.xu_plus) : "+0"}</td>
            <td class="detail-cell" title="${escapeHtml(row.detail || "")}">${escapeHtml(row.detail || "—")}</td>
          </tr>
        `;
      })
      .join("");
  }

  // ==================== 60 FPS SMOOTH TELEMETRY LOOP ====================
  function tickAnimation() {
    const snap = state.snapshot;
    if (snap && !document.hidden) {
      const nowServer = Date.now() / 1000 + state.clockOffset;

      const cd = snap.countdown || {};
      const fill = $("progressFill");
      const timer = $("countdownTimer");
      const track = fill.parentElement;

      if (cd.active && cd.duration > 0 && cd.ends_at > nowServer) {
        const rem = Math.max(0, cd.ends_at - nowServer);
        const pct = Math.min(100, Math.max(0, ((cd.duration - rem) / cd.duration) * 100));
        fill.style.width = `${pct.toFixed(2)}%`;
        track.setAttribute("aria-valuenow", String(Math.round(pct)));
        timer.textContent = `${rem.toFixed(1)}s`;
      } else if (snap.status === "running") {
        fill.style.width = "100%";
        timer.textContent = "";
      } else {
        fill.style.width = "0%";
        timer.textContent = "";
      }

      if (snap.stats && snap.stats.started_at && snap.status !== "idle") {
        const elapsed = Math.max(1, nowServer - snap.stats.started_at);
        $("kpiElapsed").textContent = formatDuration(elapsed);
        const xuPerHour = Math.round(((snap.stats.session_xu || 0) / elapsed) * 3600);
        $("kpiSpeed").innerHTML = `${formatNumber(xuPerHour)} <span class="kpi-unit">xu/giờ</span>`;
      }
    }
    requestAnimationFrame(tickAnimation);
  }

  // ==================== EVENT BINDINGS ====================
  function bindEvents() {
    // 3D FX Toggle Button
    const btnFx = $("btnToggleFx");
    const syncFxBtn = () => {
      const on = window.FX3D ? window.FX3D.isEnabled() : false;
      btnFx.classList.toggle("active", on);
      btnFx.setAttribute("aria-pressed", String(on));
      $("fxLabel").textContent = on ? "3D FX: ON" : "3D FX: OFF";
    };
    syncFxBtn();
    btnFx.addEventListener("click", () => {
      if (!window.FX3D) return;
      window.FX3D.setEnabled(!window.FX3D.isEnabled());
      syncFxBtn();
    });

    // Worker Start / Pause / Stop
    $("btnStart").addEventListener("click", async () => {
      try {
        await apiPost("/api/worker/start");
      } catch (e) {
        showToast(e.message, "error");
      }
    });

    $("btnPause").addEventListener("click", async () => {
      if (!state.snapshot) return;
      try {
        if (state.snapshot.status === "paused") {
          await apiPost("/api/worker/resume");
        } else {
          await apiPost("/api/worker/pause");
        }
      } catch (e) {
        showToast(e.message, "error");
      }
    });

    $("btnStop").addEventListener("click", async () => {
      try {
        await apiPost("/api/worker/stop");
      } catch (e) {
        showToast(e.message, "error");
      }
    });

    // Live job chip toggle
    $("jobsGrid").addEventListener("click", async (ev) => {
      const btn = ev.target.closest("[data-job-id]");
      if (!btn || !state.snapshot) return;
      const id = btn.getAttribute("data-job-id");
      const current = new Set(state.snapshot.settings.selected_keys || []);
      if (current.has(id)) {
        if (current.size === 1) {
          showToast("Phải giữ ít nhất 1 nhiệm vụ được chọn.", "warning");
          return;
        }
        current.delete(id);
      } else {
        current.add(id);
      }
      try {
        await apiPost("/api/settings", { selected_keys: Array.from(current) });
      } catch (e) {
        showToast(e.message, "error");
      }
    });

    $("btnSelectAllJobs").addEventListener("click", async () => {
      if (!state.snapshot) return;
      const allIds = state.snapshot.nv_config.map((c) => c.id);
      await apiPost("/api/settings", { selected_keys: allIds });
      showToast("Đã chọn tất cả nhiệm vụ.", "success");
    });

    $("btnSelectDefaultJobs").addEventListener("click", async () => {
      await apiPost("/api/settings", { selected_keys: ["2", "5"] });
      showToast("Đã chuyển về mặc định (LIKE_RE + CX_RE).", "info");
    });

    $("toggleAutoSwitch").addEventListener("change", async (ev) => {
      await apiPost("/api/settings", { auto_switch: ev.target.checked });
    });

    // Settings inputs
    ["inpDelay", "inpRunPerAcc", "inpBreakLimit"].forEach((id) => {
      $(id).addEventListener("input", () => {
        state.settingsDirty = true;
      });
    });

    $("btnSaveSettings").addEventListener("click", async () => {
      try {
        await apiPost("/api/settings", {
          delay_sec: Number($("inpDelay").value || 15),
          run_per_acc: Number($("inpRunPerAcc").value || 10),
          job_break_limit: Number($("inpBreakLimit").value || 3),
        });
        state.settingsDirty = false;
        showToast("Đã áp dụng cấu hình mới.", "success");
      } catch (e) {
        showToast(e.message, "error");
      }
    });

    // Account Tabs
    document.querySelectorAll(".tab-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        const target = btn.getAttribute("data-tab");
        document.querySelectorAll(".tab-btn").forEach((b) => {
          const active = b === btn;
          b.classList.toggle("active", active);
          b.setAttribute("aria-selected", String(active));
        });
        document.querySelectorAll(".tab-panel").forEach((p) => {
          p.classList.toggle("active", p.id === `tab-${target}`);
        });
      });
    });

    // TTC Login & Delete
    $("btnLoginTtc").addEventListener("click", async () => {
      const tok = $("inpTtcToken").value.trim();
      if (!tok) {
        showToast("Hãy nhập Access_token TuongTacCheo.", "warning");
        return;
      }
      const btn = $("btnLoginTtc");
      btn.disabled = true;
      try {
        const res = await apiPost("/api/ttc/login", { token: tok });
        $("inpTtcToken").value = "";
        showToast(`Đăng nhập thành công: ${res.account.user}`, "success");
        if (window.FX3D) window.FX3D.coinBurst();
      } catch (e) {
        showToast(e.message, "error");
      } finally {
        btn.disabled = false;
      }
    });

    $("savedTtcList").addEventListener("click", async (ev) => {
      const loginBtn = ev.target.closest("[data-ttc-login]");
      const delBtn = ev.target.closest("[data-ttc-del]");
      if (loginBtn) {
        loginBtn.disabled = true;
        try {
          const idx = Number(loginBtn.getAttribute("data-ttc-login"));
          const res = await apiPost("/api/ttc/login", { saved_index: idx });
          showToast(`Đã đăng nhập: ${res.account.user} (${formatNumber(res.account.xu)} Xu)`, "success");
        } catch (e) {
          showToast(e.message, "error");
        } finally {
          loginBtn.disabled = false;
        }
      } else if (delBtn) {
        const idx = Number(delBtn.getAttribute("data-ttc-del"));
        try {
          await apiPost("/api/ttc/delete", { index: idx });
          showToast("Đã xóa tài khoản TTC.", "warning");
        } catch (e) {
          showToast(e.message, "error");
        }
      }
    });

    // FB Cookies
    $("btnToggleCookieInput").addEventListener("click", async () => {
      const box = $("cookiePasteBox");
      const opening = box.classList.contains("hidden");
      box.classList.toggle("hidden");
      if (opening && !$("txtCookies").value.trim()) {
        const f = await apiGet("/api/files/cookies");
        if (f.ok && f.text) $("txtCookies").value = f.text;
      }
    });

    $("btnLoadCookieFile").addEventListener("click", async () => {
      const btn = $("btnLoadCookieFile");
      btn.disabled = true;
      showToast("Đang kiểm tra Cookie trong cookie_fb.txt...", "info");
      try {
        const res = await apiPost("/api/cookies/load", { from_file: true });
        showToast(`Nạp xong: ${res.live}/${res.total} Cookie LIVE`, res.live ? "success" : "error");
      } catch (e) {
        showToast(e.message, "error");
      } finally {
        btn.disabled = false;
      }
    });

    $("btnCheckCookies").addEventListener("click", async () => {
      const btn = $("btnCheckCookies");
      btn.disabled = true;
      showToast("Đang kiểm tra danh sách Cookie...", "info");
      try {
        const res = await apiPost("/api/cookies/load", {
          cookies_text: $("txtCookies").value,
          save_file: $("chkSaveCookieFile").checked,
        });
        showToast(`Kiểm tra xong: ${res.live}/${res.total} Cookie LIVE`, res.live ? "success" : "error");
        $("cookiePasteBox").classList.add("hidden");
      } catch (e) {
        showToast(e.message, "error");
      } finally {
        btn.disabled = false;
      }
    });

    $("fbList").addEventListener("click", async (ev) => {
      const btn = ev.target.closest("[data-fb-select]");
      if (!btn) return;
      try {
        await apiPost("/api/cookies/select", { index: Number(btn.getAttribute("data-fb-select")) });
        showToast("Đã đổi nick Facebook đang chạy.", "success");
      } catch (e) {
        showToast(e.message, "error");
      }
    });

    // Proxies
    $("btnLoadProxyFile").addEventListener("click", async () => {
      const btn = $("btnLoadProxyFile");
      btn.disabled = true;
      showToast("Đang kiểm tra live/die cho proxy.txt...", "info");
      try {
        const res = await apiPost("/api/proxies/check", { from_file: true });
        showToast(`Proxy LIVE: ${res.live}/${res.total}`, res.live ? "success" : "warning");
      } catch (e) {
        showToast(e.message, "error");
      } finally {
        btn.disabled = false;
      }
    });

    $("btnCheckProxies").addEventListener("click", async () => {
      const btn = $("btnCheckProxies");
      btn.disabled = true;
      showToast("Đang kiểm tra Proxy sống/chết...", "info");
      try {
        const res = await apiPost("/api/proxies/check", {
          proxy_text: $("txtProxies").value,
          save_file: $("chkSaveProxyFile").checked,
        });
        showToast(`Proxy LIVE: ${res.live}/${res.total}`, res.live ? "success" : "warning");
      } catch (e) {
        showToast(e.message, "error");
      } finally {
        btn.disabled = false;
      }
    });

    // Log filters & search & clear
    document.querySelectorAll(".filter-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.filter = btn.getAttribute("data-filter");
        document.querySelectorAll(".filter-btn").forEach((b) => b.classList.toggle("active", b === btn));
        renderLogs(false);
      });
    });

    $("inpLogSearch").addEventListener("input", (ev) => {
      state.search = ev.target.value;
      renderLogs(false);
    });

    $("btnClearLogs").addEventListener("click", async () => {
      await apiPost("/api/logs/clear");
      state.logs = [];
      renderLogs(false);
    });
  }

  // ==================== INIT & SSE ====================
  async function init() {
    bindEvents();
    requestAnimationFrame(tickAnimation);

    try {
      const initial = await apiGet("/api/state");
      state.logs = initial.logs || [];
      if (initial.ttc_account) {
        state.displayedXu = Number(initial.ttc_account.xu || 0);
      }
      renderState(initial);
      renderLogs(false);
    } catch (e) {
      showToast("Không kết nối được server Web UI.", "error");
    }

    const es = new EventSource("/api/events");
    es.addEventListener("state", (ev) => {
      try {
        renderState(JSON.parse(ev.data));
      } catch (_) {}
    });
    es.addEventListener("log", (ev) => {
      try {
        const entry = JSON.parse(ev.data);
        state.logs.unshift(entry);
        if (state.logs.length > 300) state.logs.length = 300;
        renderLogs(true);
        if (entry.type === "job") {
          if (entry.status === "success" && entry.xu_plus > 0) {
            spawnCoinPop(entry.xu_plus);
          } else if (entry.status === "error" && window.FX3D) {
            window.FX3D.errorPulse();
          }
        }
      } catch (_) {}
    });
    es.addEventListener("logs_cleared", () => {
      state.logs = [];
      renderLogs(false);
    });
  }

  init();
})();
