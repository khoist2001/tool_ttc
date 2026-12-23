# -*- coding: utf-8 -*-
"""
KHOIYI TTC WEB UI SERVER
Chạy độc lập trong thư mục web_ui/, tái sử dụng lõi từ ../khoiYi_ttc_v2.py
Không cần cài thêm thư viện ngoài (chỉ dùng Python stdlib + requests đã có sẵn).
"""

import os
import sys
import json
import time
import queue
import random
import socket
import threading
import webbrowser
from pathlib import Path
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse

WEB_UI_DIR = Path(__file__).resolve().parent
STATIC_DIR = WEB_UI_DIR / "static"
ROOT_DIR = WEB_UI_DIR.parent
UI_CONFIG_FILE = WEB_UI_DIR / "ui_config.json"

# Thêm thư mục gốc để import lõi mà không đụng vào file khoiYi_ttc_v2.py
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import khoiYi_ttc_v2 as core

TOKEN_FILE = ROOT_DIR / core.TOKEN_FILE
COOKIE_FILE = ROOT_DIR / "cookie_fb.txt"
PROXY_FILE = ROOT_DIR / "proxy.txt"

MIME_TYPES = {
    ".html": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "application/javascript; charset=utf-8",
    ".svg": "image/svg+xml",
    ".json": "application/json; charset=utf-8",
    ".png": "image/png",
    ".ico": "image/x-icon",
}


def load_saved_tokens():
    if TOKEN_FILE.exists():
        try:
            data = json.loads(TOKEN_FILE.read_text(encoding="utf-8"))
            return data if isinstance(data, list) else []
        except Exception:
            return []
    return []


def save_saved_tokens(tokens):
    TOKEN_FILE.write_text(json.dumps(tokens, ensure_ascii=False, indent=2), encoding="utf-8")


def load_ui_config():
    default = {
        "selected_keys": ["2", "5"],
        "delay_sec": 15,
        "run_per_acc": 10,
        "job_break_limit": 3,
        "auto_switch": True,
        "use_proxy": False,
    }
    if UI_CONFIG_FILE.exists():
        try:
            saved = json.loads(UI_CONFIG_FILE.read_text(encoding="utf-8"))
            if isinstance(saved, dict):
                default.update(saved)
        except Exception:
            pass
    # Lọc lại các key hợp lệ trong NV_CONFIG
    valid = [k for k in default.get("selected_keys", []) if k in core.NV_CONFIG]
    default["selected_keys"] = valid or ["2", "5"]
    return default


def save_ui_config(cfg):
    try:
        UI_CONFIG_FILE.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")
    except Exception:
        pass


class TTCWebEngine:
    """Bộ điều khiển nền thread-safe + phát sự kiện realtime qua SSE."""

    TASK_FAIL_LIMIT = 2
    TASK_COOLDOWN_SEC = 300
    MAX_SEEN_JOBS = 2000
    MAX_LOGS = 300

    def __init__(self):
        self.lock = threading.RLock()
        self.subscribers = []

        # Cấu hình lưu trữ
        self.settings = load_ui_config()

        # Tài khoản TTC hiện tại
        self.ttc = None
        self.ttc_account = None  # {"user": ..., "xu": ..., "token_idx": ...}

        # Danh sách Proxy & Facebook accounts
        self.live_proxies = []
        self.proxy_stats = {"total": 0, "live": 0, "dead": 0}
        self.fb_accounts = []  # list of dicts: {"fb": Facebook, "id", "name", "status", "has_dtsg", "proxy", "jobs_done", "reason"}
        self.fb_index = 0
        self.configured_fb_id = None

        # Trạng thái worker
        self.status = "idle"  # idle | running | paused | stopping
        self.phase = "Sẵn sàng"
        self.countdown = {"active": False, "label": "", "duration": 0, "ends_at": 0}
        self._stop_event = threading.Event()
        self._pause_event = threading.Event()
        self._wake_event = threading.Event()
        self._worker_thread = None

        # Thống kê & log
        self.stats = {
            "stt": 0,
            "success": 0,
            "failed": 0,
            "session_xu": 0,
            "started_at": None,
        }
        self.logs = []
        self.task_fail = {}
        self.task_cooldown = {}
        self.seen_jobs = {}

    # ---------------- SSE Pub/Sub ----------------
    def subscribe(self):
        q = queue.Queue(maxsize=100)
        with self.lock:
            self.subscribers.append(q)
        return q

    def unsubscribe(self, q):
        with self.lock:
            if q in self.subscribers:
                self.subscribers.remove(q)

    def _emit(self, event_type, payload):
        with self.lock:
            subs = list(self.subscribers)
        msg = (event_type, payload)
        for q in subs:
            try:
                q.put_nowait(msg)
            except queue.Full:
                try:
                    q.get_nowait()
                    q.put_nowait(msg)
                except Exception:
                    pass

    def emit_state(self):
        self._emit("state", self.get_state_snapshot())

    def add_log(self, entry):
        with self.lock:
            self.logs.insert(0, entry)
            if len(self.logs) > self.MAX_LOGS:
                self.logs = self.logs[: self.MAX_LOGS]
        self._emit("log", entry)

    def add_notice(self, message, level="info"):
        entry = {
            "type": "system",
            "level": level,
            "time": datetime.now().strftime("%H:%M:%S"),
            "message": message,
        }
        self.add_log(entry)

    # ---------------- State Snapshot ----------------
    def get_state_snapshot(self):
        with self.lock:
            now = time.time()
            cooldowns = {}
            for k, cfg in core.NV_CONFIG.items():
                rem = int(self.task_cooldown.get(cfg["key"], 0) - now)
                if rem > 0:
                    cooldowns[cfg["key"]] = rem

            fb_list = []
            for idx, item in enumerate(self.fb_accounts):
                fb_list.append({
                    "index": idx,
                    "id": item["id"],
                    "name": item["name"],
                    "status": item["status"],
                    "has_dtsg": item["has_dtsg"],
                    "proxy": item["proxy"] or "",
                    "jobs_done": item["jobs_done"],
                    "reason": item["reason"],
                    "active": idx == self.fb_index and item["status"] in ("live", "warning"),
                })

            tokens = load_saved_tokens()
            saved_ttc = [
                {
                    "index": i,
                    "user": acc.get("user", "User"),
                    "xu": str(acc.get("xu", "0")),
                    "token_preview": str(acc.get("token", ""))[:18] + "...",
                }
                for i, acc in enumerate(tokens)
            ]

            return {
                "status": self.status,
                "phase": self.phase,
                "countdown": dict(self.countdown),
                "server_time": time.time(),
                "ttc_account": dict(self.ttc_account) if self.ttc_account else None,
                "saved_ttc": saved_ttc,
                "fb_accounts": fb_list,
                "fb_index": self.fb_index,
                "proxy_stats": dict(self.proxy_stats),
                "settings": dict(self.settings),
                "nv_config": [
                    {"id": k, "key": v["key"], "name": v["name"]}
                    for k, v in core.NV_CONFIG.items()
                ],
                "task_cooldowns": cooldowns,
                "stats": dict(self.stats),
                "cookie_file_exists": COOKIE_FILE.exists(),
                "proxy_file_exists": PROXY_FILE.exists(),
            }

    # ---------------- TTC Accounts ----------------
    def login_ttc(self, token=None, saved_index=None):
        tokens = load_saved_tokens()
        raw_token = None
        idx_used = None

        if saved_index is not None:
            try:
                idx = int(saved_index)
                if 0 <= idx < len(tokens):
                    raw_token = str(tokens[idx].get("token", "")).strip()
                    idx_used = idx
            except Exception:
                pass
        elif token:
            raw_token = str(token).strip()

        if not raw_token:
            return {"ok": False, "error": "Vui lòng nhập Access_token TTC hợp lệ."}

        ttc_client = core.TuongTacCheo(raw_token)
        info = ttc_client.login()
        if info.get("status") != "success":
            return {"ok": False, "error": info.get("msg", "Đăng nhập TTC thất bại.")}

        user = info.get("user", "User")
        xu = str(info.get("xu", "0"))

        if idx_used is not None:
            tokens[idx_used]["user"] = user
            tokens[idx_used]["xu"] = xu
        else:
            existing = next((i for i, t in enumerate(tokens) if t.get("token") == raw_token), None)
            if existing is not None:
                tokens[existing]["user"] = user
                tokens[existing]["xu"] = xu
                idx_used = existing
            else:
                tokens.append({"user": user, "token": raw_token, "xu": xu})
                idx_used = len(tokens) - 1
        save_saved_tokens(tokens)

        with self.lock:
            self.ttc = ttc_client
            self.ttc_account = {"user": user, "xu": xu, "token_idx": idx_used}
            self.configured_fb_id = None

        self.add_notice(f"Đăng nhập TTC thành công: {user} (Số dư: {xu} Xu)", "success")
        self.emit_state()
        return {"ok": True, "account": self.ttc_account}

    def delete_ttc_account(self, idx):
        tokens = load_saved_tokens()
        if not (0 <= idx < len(tokens)):
            return {"ok": False, "error": "Không tìm thấy tài khoản để xóa."}
        removed = tokens.pop(idx)
        save_saved_tokens(tokens)
        with self.lock:
            if self.ttc_account and self.ttc_account.get("token_idx") == idx:
                self.ttc = None
                self.ttc_account = None
        self.add_notice(f"Đã xóa tài khoản TTC: {removed.get('user', 'User')}", "warning")
        self.emit_state()
        return {"ok": True}

    # ---------------- Proxies ----------------
    def read_proxy_file_text(self):
        if PROXY_FILE.exists():
            return PROXY_FILE.read_text(encoding="utf-8", errors="replace")
        return ""

    def check_and_set_proxies(self, proxy_text=None, from_file=False, save_file=False):
        if from_file:
            raw_list = core.load_proxies(str(PROXY_FILE))
        else:
            text = str(proxy_text or "")
            if save_file:
                PROXY_FILE.write_text(text, encoding="utf-8")
            raw_list = [l.strip() for l in text.splitlines() if l.strip() and not l.strip().startswith("#")]

        if not raw_list:
            with self.lock:
                self.live_proxies = []
                self.proxy_stats = {"total": 0, "live": 0, "dead": 0}
                self.settings["use_proxy"] = False
                save_ui_config(self.settings)
            self.add_notice("Danh sách Proxy trống — chạy bằng mạng gốc.", "info")
            self.emit_state()
            return {"ok": True, "total": 0, "live": 0, "dead": 0}

        live, dead = core.filter_live_proxies(raw_list)
        with self.lock:
            self.live_proxies = live
            self.proxy_stats = {"total": len(raw_list), "live": len(live), "dead": dead}
            self.settings["use_proxy"] = len(live) > 0
            save_ui_config(self.settings)

        lvl = "success" if live else "warning"
        self.add_notice(f"Kiểm tra Proxy xong: {len(live)}/{len(raw_list)} LIVE (loại {dead} chết).", lvl)
        self.emit_state()
        return {"ok": True, "total": len(raw_list), "live": len(live), "dead": dead}

    # ---------------- Facebook Cookies ----------------
    def read_cookie_file_text(self):
        if COOKIE_FILE.exists():
            return COOKIE_FILE.read_text(encoding="utf-8", errors="replace")
        return ""

    def load_fb_cookies(self, cookies_text=None, from_file=False, save_file=False):
        if from_file:
            if not COOKIE_FILE.exists():
                return {"ok": False, "error": "Chưa có file cookie_fb.txt trong thư mục gốc."}
            raw_lines = [
                l.strip()
                for l in COOKIE_FILE.read_text(encoding="utf-8", errors="replace").splitlines()
                if l.strip() and not l.strip().startswith("#")
            ]
        else:
            text = str(cookies_text or "")
            if save_file:
                COOKIE_FILE.write_text(text, encoding="utf-8")
            raw_lines = [l.strip() for l in text.splitlines() if l.strip() and not l.strip().startswith("#")]

        if not raw_lines:
            return {"ok": False, "error": "Không có Cookie Facebook nào để kiểm tra."}

        with self.lock:
            proxies = list(self.live_proxies) if self.settings.get("use_proxy") else []

        def _check_one(args):
            idx, c_raw = args
            clean_cookie = "".join(c_raw.split())
            has_xs = "xs=" in clean_cookie
            prx = proxies[idx % len(proxies)] if proxies else None
            if not has_xs:
                return {
                    "fb": None,
                    "id": f"cookie_{idx + 1}",
                    "name": f"Cookie #{idx + 1}",
                    "status": "dead",
                    "has_dtsg": False,
                    "proxy": prx,
                    "jobs_done": 0,
                    "reason": "Thiếu trường xs= trong Cookie",
                }
            fb_obj = core.Facebook(clean_cookie, proxy=prx)
            info = fb_obj.info()
            if info.get("is_checkpoint"):
                st = "checkpoint"
                reason = info.get("checkpoint_reason") or "Checkpoint / hết phiên"
            elif info.get("has_dtsg"):
                st = "live"
                reason = "DTSG OK"
            elif info.get("id"):
                st = "warning"
                reason = "Không lấy được fb_dtsg (có thể bị hạn chế)"
            else:
                st = "dead"
                reason = "Cookie hết hạn hoặc sai định dạng"
            return {
                "fb": fb_obj if st in ("live", "warning") else None,
                "id": info.get("id") or f"cookie_{idx + 1}",
                "name": info.get("name") or info.get("id") or f"Cookie #{idx + 1}",
                "status": st,
                "has_dtsg": bool(info.get("has_dtsg")),
                "proxy": prx,
                "jobs_done": 0,
                "reason": reason,
            }

        results = []
        workers = min(6, len(raw_lines))
        with ThreadPoolExecutor(max_workers=workers) as ex:
            for item in ex.map(_check_one, enumerate(raw_lines)):
                results.append(item)

        live_count = sum(1 for r in results if r["status"] in ("live", "warning"))
        first_live = next((i for i, r in enumerate(results) if r["status"] in ("live", "warning")), 0)

        with self.lock:
            self.fb_accounts = results
            self.fb_index = first_live
            self.configured_fb_id = None

        self.add_notice(f"Đã kiểm tra {len(results)} Cookie FB: {live_count} LIVE / {len(results) - live_count} lỗi.", "success" if live_count else "error")
        self.emit_state()
        return {"ok": True, "total": len(results), "live": live_count}

    def select_fb_account(self, index):
        with self.lock:
            if not (0 <= index < len(self.fb_accounts)):
                return {"ok": False, "error": "Chỉ số nick FB không hợp lệ."}
            item = self.fb_accounts[index]
            if item["status"] not in ("live", "warning") or item["fb"] is None:
                return {"ok": False, "error": "Nick FB này đang chết hoặc bị Checkpoint."}
            self.fb_index = index
            self.configured_fb_id = None
            self.task_fail.clear()
            self.task_cooldown.clear()
            self._wake_event.set()
        self.add_notice(f"Đã chuyển sang nick FB: {item['name']} ({item['id']})", "info")
        self.emit_state()
        return {"ok": True}

    # ---------------- Live Settings ----------------
    def update_settings(self, data):
        with self.lock:
            changed_jobs = False
            if "selected_keys" in data and isinstance(data["selected_keys"], list):
                valid = list(dict.fromkeys(str(k) for k in data["selected_keys"] if str(k) in core.NV_CONFIG))
                if valid:
                    if valid != self.settings.get("selected_keys"):
                        changed_jobs = True
                    self.settings["selected_keys"] = valid
            if "delay_sec" in data:
                try:
                    self.settings["delay_sec"] = max(1, int(data["delay_sec"]))
                except Exception:
                    pass
            if "run_per_acc" in data:
                try:
                    self.settings["run_per_acc"] = max(1, int(data["run_per_acc"]))
                except Exception:
                    pass
            if "job_break_limit" in data:
                try:
                    self.settings["job_break_limit"] = max(1, int(data["job_break_limit"]))
                except Exception:
                    pass
            if "auto_switch" in data:
                self.settings["auto_switch"] = bool(data["auto_switch"])
            if "use_proxy" in data:
                self.settings["use_proxy"] = bool(data["use_proxy"])

            save_ui_config(self.settings)

            if changed_jobs:
                self.task_fail.clear()
                self.task_cooldown.clear()
                # Đánh thức worker nếu đang chờ hết job để chuyển ngay sang nhiệm vụ mới
                self._wake_event.set()
                names = ", ".join(core.NV_CONFIG[k]["key"] for k in self.settings["selected_keys"])
                self.add_notice(f"Đã cập nhật nhiệm vụ trực tiếp: {names}", "info")

        self.emit_state()
        return {"ok": True, "settings": dict(self.settings)}

    # ---------------- Worker Controls ----------------
    def start(self):
        with self.lock:
            if self.status in ("running", "paused"):
                return {"ok": False, "error": "Tool đang chạy rồi."}
            if self.ttc is None:
                return {"ok": False, "error": "Vui lòng đăng nhập tài khoản TuongTacCheo trước."}
            live_indices = [i for i, a in enumerate(self.fb_accounts) if a["status"] in ("live", "warning") and a["fb"] is not None]
            if not live_indices:
                return {"ok": False, "error": "Vui lòng nạp ít nhất 1 Cookie Facebook LIVE trước."}
            if self.fb_index not in live_indices:
                self.fb_index = live_indices[0]

            self._stop_event.clear()
            self._pause_event.clear()
            self._wake_event.clear()
            self.status = "running"
            self.phase = "Đang khởi động..."
            self.countdown = {"active": False, "label": "", "duration": 0, "ends_at": 0}
            self.stats = {
                "stt": 0,
                "success": 0,
                "failed": 0,
                "session_xu": 0,
                "started_at": time.time(),
            }
            self.task_fail.clear()
            self.task_cooldown.clear()
            self.configured_fb_id = None

            self._worker_thread = threading.Thread(target=self._run_loop, daemon=True)
            self._worker_thread.start()

        self.add_notice("Bắt đầu chạy phiên cày xu mới.", "success")
        self.emit_state()
        return {"ok": True}

    def pause(self):
        with self.lock:
            if self.status != "running":
                return {"ok": False, "error": "Tool không ở trạng thái đang chạy."}
            self._pause_event.set()
            self._wake_event.set()
            self.status = "paused"
            self.phase = "Đã tạm dừng"
            self.countdown = {"active": False, "label": "", "duration": 0, "ends_at": 0}
        self.add_notice("Đã tạm dừng tool.", "warning")
        self.emit_state()
        return {"ok": True}

    def resume(self):
        with self.lock:
            if self.status != "paused":
                return {"ok": False, "error": "Tool không ở trạng thái tạm dừng."}
            self._pause_event.clear()
            self.status = "running"
            self.phase = "Tiếp tục chạy..."
        self.add_notice("Tiếp tục chạy tool.", "success")
        self.emit_state()
        return {"ok": True}

    def stop(self):
        with self.lock:
            if self.status == "idle":
                return {"ok": True}
            self.status = "stopping"
            self.phase = "Đang dừng an toàn..."
            self._stop_event.set()
            self._pause_event.clear()
            self._wake_event.set()
            self.countdown = {"active": False, "label": "", "duration": 0, "ends_at": 0}
        self.emit_state()
        return {"ok": True}

    def clear_logs(self):
        with self.lock:
            self.logs = []
        self._emit("logs_cleared", {})
        return {"ok": True}

    # ---------------- Internal Helpers ----------------
    def _set_phase(self, text, countdown=None):
        with self.lock:
            self.phase = text
            if countdown is not None:
                self.countdown = countdown
            else:
                self.countdown = {"active": False, "label": "", "duration": 0, "ends_at": 0}
        self.emit_state()

    def _wait(self, seconds, label, allow_wake=True):
        """Chờ mượt có cập nhật ends_at cho thanh tiến trình 60fps trên browser."""
        if seconds <= 0:
            return
        self._wake_event.clear()
        ends_at = time.time() + seconds
        self._set_phase(label, {"active": True, "label": label, "duration": seconds, "ends_at": ends_at})
        while not self._stop_event.is_set():
            if allow_wake and (self._wake_event.is_set() or self._pause_event.is_set()):
                break
            rem = ends_at - time.time()
            if rem <= 0:
                break
            time.sleep(min(0.15, rem))
        with self.lock:
            self.countdown = {"active": False, "label": "", "duration": 0, "ends_at": 0}

    def _wait_if_paused(self):
        while self._pause_event.is_set() and not self._stop_event.is_set():
            time.sleep(0.2)

    def _job_seen_keys(self, fb_uid, job_key, job_obj):
        pid = str(job_obj.get("idpost") or job_obj.get("id") or "").strip()
        tid = core.extract_post_id(job_obj) or pid
        keys = []
        if pid:
            keys.append((fb_uid, job_key, pid))
        if tid and tid != pid:
            keys.append((fb_uid, job_key, tid))
        return keys

    def _is_job_seen(self, fb_uid, job_key, job_obj):
        return any(k in self.seen_jobs for k in self._job_seen_keys(fb_uid, job_key, job_obj))

    def _mark_job_seen(self, fb_uid, job_key, job_obj):
        for k in self._job_seen_keys(fb_uid, job_key, job_obj):
            self.seen_jobs[k] = True
            if len(self.seen_jobs) > self.MAX_SEEN_JOBS:
                self.seen_jobs.pop(next(iter(self.seen_jobs)))

    def _get_live_fb_indices(self):
        with self.lock:
            return [i for i, a in enumerate(self.fb_accounts) if a["status"] in ("live", "warning") and a["fb"] is not None]

    def _rotate_next_fb(self):
        with self.lock:
            live = [i for i, a in enumerate(self.fb_accounts) if a["status"] in ("live", "warning") and a["fb"] is not None]
            if len(live) <= 1:
                return False
            pos = live.index(self.fb_index) if self.fb_index in live else -1
            self.fb_index = live[(pos + 1) % len(live)]
            self.configured_fb_id = None
            nxt = self.fb_accounts[self.fb_index]
        self.add_notice(f"Chuyển sang nick FB tiếp theo: {nxt['name']} ({nxt['id']})", "info")
        self.emit_state()
        return True

    # ---------------- Main Worker Loop ----------------
    def _run_loop(self):
        jobs_done_acc = 0
        fail_streak = 0

        try:
            while not self._stop_event.is_set():
                self._wait_if_paused()
                if self._stop_event.is_set():
                    break

                live_indices = self._get_live_fb_indices()
                if not live_indices:
                    self.add_notice("Đã hết nick Facebook LIVE trong danh sách. Tự động dừng tool!", "error")
                    break

                with self.lock:
                    if self.fb_index not in live_indices:
                        self.fb_index = live_indices[0]
                    acc_entry = self.fb_accounts[self.fb_index]
                    current_fb = acc_entry["fb"]
                    ttc = self.ttc
                    selected_configs = [core.NV_CONFIG[k] for k in self.settings["selected_keys"] if k in core.NV_CONFIG]
                    auto_switch = bool(self.settings.get("auto_switch", True))

                if not selected_configs:
                    self._wait(2, "Chưa chọn nhiệm vụ nào...")
                    continue

                # Cấu hình nick FB lên TTC
                if self.configured_fb_id != current_fb.user_id:
                    self._set_phase(f"Đang cấu hình nick TTC ({current_fb.name})...")
                    cfg_res = ttc.cauhinh(current_fb.user_id)
                    self.configured_fb_id = current_fb.user_id
                    if cfg_res == "1":
                        self.add_notice(f"Đã đặt nick cấu hình TTC: {current_fb.name} ({current_fb.user_id})", "success")
                    else:
                        self.add_notice(f"Đặt nick cấu hình TTC thất bại ({current_fb.user_id}): {cfg_res or 'Trống'}. Hãy thêm nick vào mục Cấu hình FB trên TTC!", "error")

                now = time.time()
                primary = [c for c in selected_configs if now >= self.task_cooldown.get(c["key"], 0)]
                random.shuffle(primary)
                run_list = [(c, False) for c in primary]

                if auto_switch:
                    sel_keys = {c["key"] for c in selected_configs}
                    fallback = [c for c in core.NV_CONFIG.values() if c["key"] not in sel_keys and now >= self.task_cooldown.get(c["key"], 0)]
                    random.shuffle(fallback)
                    run_list += [(c, True) for c in fallback]

                found_any_job = False
                fallback_announced = False
                restart_outer = False

                for cfg, is_fallback in run_list:
                    self._wait_if_paused()
                    if self._stop_event.is_set() or self._wake_event.is_set():
                        restart_outer = True
                        break
                    if is_fallback and found_any_job:
                        break
                    if is_fallback and not fallback_announced:
                        fallback_announced = True
                        self.add_notice("Nhiệm vụ đã chọn đang hết job / lỗi → đang quét nhiệm vụ khác còn job...", "warning")

                    self._set_phase(f"Đang tải nhiệm vụ [{cfg['key']}]...")
                    jobs = ttc.getjob(cfg["get_url"])
                    if not jobs:
                        continue

                    fresh_jobs = [j for j in jobs if not self._is_job_seen(current_fb.user_id, cfg["key"], j)]
                    if not fresh_jobs:
                        continue

                    found_any_job = True
                    if is_fallback:
                        self.add_notice(f"Tìm thấy {len(fresh_jobs)} job mới ở [{cfg['name']}], chuyển sang làm...", "info")

                    for job in fresh_jobs:
                        self._wait_if_paused()
                        if self._stop_event.is_set() or self._wake_event.is_set():
                            restart_outer = True
                            break

                        # Kiểm tra nếu người dùng đổi danh sách nhiệm vụ ngay lúc đang chạy
                        with self.lock:
                            cur_selected_keys = {core.NV_CONFIG[k]["key"] for k in self.settings["selected_keys"] if k in core.NV_CONFIG}
                            delay_sec = int(self.settings.get("delay_sec", 15))
                            run_per_acc = int(self.settings.get("run_per_acc", 10))
                            job_break_limit = int(self.settings.get("job_break_limit", 3))
                            auto_switch = bool(self.settings.get("auto_switch", True))
                        if not is_fallback and cfg["key"] not in cur_selected_keys:
                            restart_outer = True
                            break

                        post_id = str(job.get("idpost") or job.get("id") or "").strip()
                        display_id = core.extract_post_id(job) or post_id
                        now_str = datetime.now().strftime("%H:%M:%S")
                        switch_task = False

                        self._mark_job_seen(current_fb.user_id, cfg["key"], job)
                        self._set_phase(f"Đang làm [{cfg['key']}] ID {display_id}...")
                        success = core.do_job(current_fb, job, cfg["key"])

                        if success:
                            # Chờ 5 giây chuẩn TTC (không ngắt ngang để không mất xu)
                            self._wait(5, f"Xác nhận nhận xu [{cfg['key']}]", allow_wake=False)
                            self._set_phase(f"Đang nhận xu [{cfg['key']}] ID {display_id}...")
                            loaicx_claim = job.get("loaicx") if cfg["key"] == "CX_CMT" else None
                            res_claim = ttc.nhanxu(cfg["claim_url"], post_id, loaicx=loaicx_claim)

                            with self.lock:
                                self.stats["stt"] += 1
                                stt_val = self.stats["stt"]

                            if res_claim.get("success") and res_claim.get("xu_them", 0) > 0:
                                xu_them = int(res_claim.get("xu_them", 0))
                                xu_tong = int(res_claim.get("xu_tong", ttc.current_xu))
                                jobs_done_acc += 1
                                fail_streak = 0
                                self.task_fail[cfg["key"]] = 0
                                with self.lock:
                                    self.stats["success"] += 1
                                    self.stats["session_xu"] += xu_them
                                    acc_entry["jobs_done"] += 1
                                    if self.ttc_account:
                                        self.ttc_account["xu"] = str(xu_tong)
                                self.add_log({
                                    "type": "job",
                                    "stt": stt_val,
                                    "time": now_str,
                                    "nick": current_fb.name,
                                    "nick_id": current_fb.user_id,
                                    "job_key": cfg["key"],
                                    "post_id": display_id,
                                    "status": "success",
                                    "status_text": "THÀNH CÔNG",
                                    "xu_plus": xu_them,
                                    "xu_total": xu_tong,
                                    "detail": res_claim.get("mess", ""),
                                })
                            else:
                                fail_streak += 1
                                switch_task = True
                                err_msg = str(res_claim.get("error", "Lỗi nhận xu"))
                                xu_tong = int(res_claim.get("xu_tong", ttc.current_xu))
                                with self.lock:
                                    self.stats["failed"] += 1
                                self.add_log({
                                    "type": "job",
                                    "stt": stt_val,
                                    "time": now_str,
                                    "nick": current_fb.name,
                                    "nick_id": current_fb.user_id,
                                    "job_key": cfg["key"],
                                    "post_id": display_id,
                                    "status": "error",
                                    "status_text": "LỖI NHẬN XU",
                                    "xu_plus": 0,
                                    "xu_total": xu_tong,
                                    "detail": err_msg,
                                })
                        else:
                            fail_streak += 1
                            switch_task = True
                            with self.lock:
                                self.stats["stt"] += 1
                                self.stats["failed"] += 1
                                stt_val = self.stats["stt"]
                            fb_err = getattr(current_fb, "last_error", "") or "Facebook thao tác thất bại"
                            self.add_log({
                                "type": "job",
                                "stt": stt_val,
                                "time": now_str,
                                "nick": current_fb.name,
                                "nick_id": current_fb.user_id,
                                "job_key": cfg["key"],
                                "post_id": display_id,
                                "status": "error",
                                "status_text": "FB FAILED",
                                "xu_plus": 0,
                                "xu_total": ttc.current_xu,
                                "detail": fb_err,
                            })

                            # Tự phát hiện Checkpoint / hết phiên giữa lúc chạy -> loại khỏi vòng xoay
                            if getattr(current_fb, "is_checkpoint", False):
                                reason = getattr(current_fb, "checkpoint_reason", "") or fb_err
                                with self.lock:
                                    acc_entry["status"] = "checkpoint"
                                    acc_entry["reason"] = reason
                                    acc_entry["fb"] = None
                                    self.configured_fb_id = None
                                    self.task_fail.clear()
                                    self.task_cooldown.clear()
                                jobs_done_acc = 0
                                fail_streak = 0
                                self.add_notice(f"PHÁT HIỆN CHECKPOINT: {current_fb.name} ({current_fb.user_id}) — {reason}. Đã tự loại nick!", "error")
                                self.emit_state()
                                restart_outer = True
                                break

                        self.emit_state()

                        # Đếm lỗi theo loại nhiệm vụ để tự động đổi nhiệm vụ
                        if switch_task and auto_switch:
                            self.task_fail[cfg["key"]] = self.task_fail.get(cfg["key"], 0) + 1
                            if self.task_fail[cfg["key"]] >= self.TASK_FAIL_LIMIT:
                                self.task_cooldown[cfg["key"]] = time.time() + self.TASK_COOLDOWN_SEC
                                self.task_fail[cfg["key"]] = 0
                                self.add_notice(f"[{cfg['key']}] lỗi {self.TASK_FAIL_LIMIT} lần liên tiếp → tạm bỏ qua {self.TASK_COOLDOWN_SEC // 60} phút, chuyển nhiệm vụ khác.", "warning")
                            else:
                                self.add_notice(f"[{cfg['key']}] bị lỗi → chuyển sang nhiệm vụ khác.", "warning")

                        # Đổi nick khi làm đủ quota hoặc lỗi liên tiếp
                        if jobs_done_acc >= run_per_acc or fail_streak >= job_break_limit:
                            hit_fail = fail_streak >= job_break_limit
                            jobs_done_acc = 0
                            fail_streak = 0
                            if self._rotate_next_fb():
                                restart_outer = True
                                break
                            elif hit_fail:
                                self.add_notice(f"Lỗi {job_break_limit} lần liên tiếp. Tạm nghỉ 30s bảo vệ nick...", "warning")
                                self._wait(30, "Tạm nghỉ bảo vệ nick")
                                restart_outer = True
                                break

                        self._wait(delay_sec, f"Chờ lượt tiếp theo ({cfg['key']})")
                        if self._stop_event.is_set() or self._wake_event.is_set():
                            restart_outer = True
                            break
                        if switch_task and auto_switch:
                            break

                    if restart_outer or self._stop_event.is_set():
                        break

                if self._stop_event.is_set():
                    break
                if restart_outer:
                    self._wake_event.clear()
                    continue

                if not found_any_job:
                    lbl = "Tất cả nhiệm vụ hết job / chờ countdown" if auto_switch else "Hết job / chờ countdown"
                    self._wait(15, lbl)
                    self._wake_event.clear()

        except Exception as e:
            self.add_notice(f"Lỗi hệ thống trong worker: {e}", "error")
        finally:
            with self.lock:
                self.status = "idle"
                self.phase = "Đã dừng"
                self.countdown = {"active": False, "label": "", "duration": 0, "ends_at": 0}
                self._stop_event.clear()
                self._pause_event.clear()
                self._wake_event.clear()
            self.add_notice("Phiên chạy đã dừng an toàn.", "info")
            self.emit_state()


ENGINE = TTCWebEngine()


class RequestHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, format, *args):
        # Tắt log HTTP rườm rà trong terminal
        return

    def _send_json(self, data, status=200):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _read_json_body(self):
        length = int(self.headers.get("Content-Length", "0") or 0)
        if length <= 0:
            return {}
        raw = self.rfile.read(length)
        try:
            return json.loads(raw.decode("utf-8"))
        except Exception:
            return {}

    def _serve_static(self, rel_path):
        rel_path = rel_path.lstrip("/") or "index.html"
        file_path = (STATIC_DIR / rel_path).resolve()
        if not str(file_path).startswith(str(STATIC_DIR.resolve())) or not file_path.is_file():
            self.send_error(404, "Not Found")
            return
        content = file_path.read_bytes()
        mime = MIME_TYPES.get(file_path.suffix.lower(), "application/octet-stream")
        self.send_response(200)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(content)))
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        self.wfile.write(content)

    def _handle_sse(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream; charset=utf-8")
        self.send_header("Cache-Control", "no-cache")
        self.send_header("Connection", "keep-alive")
        self.end_headers()

        q = ENGINE.subscribe()
        try:
            # Gửi snapshot ban đầu ngay khi kết nối
            init_payload = json.dumps(ENGINE.get_state_snapshot(), ensure_ascii=False)
            self.wfile.write(f"event: state\ndata: {init_payload}\n\n".encode("utf-8"))
            self.wfile.flush()

            while True:
                try:
                    ev_type, payload = q.get(timeout=15)
                    data_str = json.dumps(payload, ensure_ascii=False)
                    self.wfile.write(f"event: {ev_type}\ndata: {data_str}\n\n".encode("utf-8"))
                    self.wfile.flush()
                except queue.Empty:
                    self.wfile.write(b": keepalive\n\n")
                    self.wfile.flush()
        except Exception:
            pass
        finally:
            ENGINE.unsubscribe(q)

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path

        if path == "/api/events":
            self._handle_sse()
            return
        if path == "/api/state":
            snap = ENGINE.get_state_snapshot()
            with ENGINE.lock:
                snap["logs"] = list(ENGINE.logs)
            self._send_json(snap)
            return
        if path == "/api/files/cookies":
            self._send_json({"ok": True, "text": ENGINE.read_cookie_file_text()})
            return
        if path == "/api/files/proxies":
            self._send_json({"ok": True, "text": ENGINE.read_proxy_file_text()})
            return

        if path == "/" or path == "/index.html":
            self._serve_static("index.html")
            return
        if path.startswith("/static/"):
            self._serve_static(path[len("/static/"):])
            return
        self._serve_static(path)

    def do_POST(self):
        path = urlparse(self.path).path
        body = self._read_json_body()

        if path == "/api/ttc/login":
            res = ENGINE.login_ttc(token=body.get("token"), saved_index=body.get("saved_index"))
            self._send_json(res, 200 if res.get("ok") else 400)
            return
        if path == "/api/ttc/delete":
            res = ENGINE.delete_ttc_account(int(body.get("index", -1)))
            self._send_json(res, 200 if res.get("ok") else 400)
            return
        if path == "/api/cookies/load":
            res = ENGINE.load_fb_cookies(
                cookies_text=body.get("cookies_text"),
                from_file=bool(body.get("from_file", False)),
                save_file=bool(body.get("save_file", False)),
            )
            self._send_json(res, 200 if res.get("ok") else 400)
            return
        if path == "/api/cookies/select":
            res = ENGINE.select_fb_account(int(body.get("index", -1)))
            self._send_json(res, 200 if res.get("ok") else 400)
            return
        if path == "/api/proxies/check":
            res = ENGINE.check_and_set_proxies(
                proxy_text=body.get("proxy_text"),
                from_file=bool(body.get("from_file", False)),
                save_file=bool(body.get("save_file", False)),
            )
            self._send_json(res, 200 if res.get("ok") else 400)
            return
        if path == "/api/settings":
            res = ENGINE.update_settings(body)
            self._send_json(res)
            return
        if path == "/api/worker/start":
            res = ENGINE.start()
            self._send_json(res, 200 if res.get("ok") else 400)
            return
        if path == "/api/worker/pause":
            res = ENGINE.pause()
            self._send_json(res, 200 if res.get("ok") else 400)
            return
        if path == "/api/worker/resume":
            res = ENGINE.resume()
            self._send_json(res, 200 if res.get("ok") else 400)
            return
        if path == "/api/worker/stop":
            res = ENGINE.stop()
            self._send_json(res)
            return
        if path == "/api/logs/clear":
            res = ENGINE.clear_logs()
            self._send_json(res)
            return

        self._send_json({"ok": False, "error": "Endpoint không tồn tại"}, 404)


def pick_free_port(preferred=8765):
    for port in range(preferred, preferred + 20):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            try:
                s.bind(("127.0.0.1", port))
                return port
            except OSError:
                continue
    return 0


def main():
    port = int(os.environ.get("TTC_UI_PORT", "0") or 0) or pick_free_port(8765)
    no_browser = "--no-browser" in sys.argv
    host = "127.0.0.1"
    server = ThreadingHTTPServer((host, port), RequestHandler)
    actual_port = server.server_address[1]
    url = f"http://{host}:{actual_port}"

    print("=" * 60)
    print("  KHOIYI TTC STUDIO — WEB UI DASHBOARD")
    print(f"  Địa chỉ: {url}")
    print("  Nhấn Ctrl+C để tắt server Web UI.")
    print("=" * 60)

    if not no_browser:
        threading.Timer(0.6, lambda: webbrowser.open(url)).start()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[*] Đang tắt Web UI...")
        ENGINE.stop()
        server.shutdown()


if __name__ == "__main__":
    main()
