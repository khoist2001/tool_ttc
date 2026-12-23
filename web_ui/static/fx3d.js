/* ==========================================================================
   khoiYi TTC 3D Engine (Pure Lightweight Canvas 3D Projection + Tilt Glare)
   - 3D Perspective Cyber-Grid Floor with depth fog & live speed reaction
   - Floating 3D Wireframe Icosahedron + Orbiting Rings with mouse parallax
   - Depth-sorted Neural Particle Field + Coin-Burst Shockwave Sparks
   - Live 3D Holographic Core Octahedron in Telemetry Strip
   - Interactive 3D Tilt + Dynamic Specular Glare on KPI Cards
   - Zero external CDN dependencies, stops offscreen/hidden, respects reduced-motion
   ========================================================================== */
(() => {
  "use strict";

  const reducedMotion = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  let fxEnabled = !reducedMotion;
  let engineMode = "idle"; // idle | running | paused | stopping
  let pulseFlash = 0;      // >0 green coin pulse, <0 red error pulse

  const mouse = { x: 0, y: 0, tx: 0, ty: 0 };

  // ---------------- 3D Math Utilities ----------------
  function rotX(p, a) {
    const c = Math.cos(a), s = Math.sin(a);
    return [p[0], p[1] * c - p[2] * s, p[1] * s + p[2] * c];
  }
  function rotY(p, a) {
    const c = Math.cos(a), s = Math.sin(a);
    return [p[0] * c + p[2] * s, p[1], -p[0] * s + p[2] * c];
  }
  function rotZ(p, a) {
    const c = Math.cos(a), s = Math.sin(a);
    return [p[0] * c - p[1] * s, p[0] * s + p[1] * c, p[2]];
  }

  // Regular Icosahedron geometry (12 vertices, 30 edges)
  const PHI = (1 + Math.sqrt(5)) / 2;
  const ICO_RAW = [
    [-1, PHI, 0], [1, PHI, 0], [-1, -PHI, 0], [1, -PHI, 0],
    [0, -1, PHI], [0, 1, PHI], [0, -1, -PHI], [0, 1, -PHI],
    [PHI, 0, -1], [PHI, 0, 1], [-PHI, 0, -1], [-PHI, 0, 1],
  ].map(([x, y, z]) => {
    const len = Math.hypot(x, y, z);
    return [x / len, y / len, z / len];
  });

  const ICO_EDGES = [];
  for (let i = 0; i < ICO_RAW.length; i++) {
    for (let j = i + 1; j < ICO_RAW.length; j++) {
      const d = Math.hypot(
        ICO_RAW[i][0] - ICO_RAW[j][0],
        ICO_RAW[i][1] - ICO_RAW[j][1],
        ICO_RAW[i][2] - ICO_RAW[j][2]
      );
      if (d < 1.15) ICO_EDGES.push([i, j]);
    }
  }

  // Octahedron geometry for compact 3D Holographic Core
  const OCT_VERTS = [
    [0, 1, 0], [0, -1, 0], [1, 0, 0], [-1, 0, 0], [0, 0, 1], [0, 0, -1],
  ];
  const OCT_EDGES = [
    [0, 2], [0, 3], [0, 4], [0, 5],
    [1, 2], [1, 3], [1, 4], [1, 5],
    [2, 4], [4, 3], [3, 5], [5, 2],
  ];

  // ---------------- Background 3D Scene ----------------
  const bgCanvas = document.getElementById("bg3d");
  const bgCtx = bgCanvas ? bgCanvas.getContext("2d") : null;
  let W = 0, H = 0, DPR = 1;

  const PARTICLE_COUNT = 85;
  const particles = [];
  const sparks = [];

  function initParticles() {
    particles.length = 0;
    for (let i = 0; i < PARTICLE_COUNT; i++) {
      particles.push({
        x: (Math.random() - 0.5) * 1600,
        y: (Math.random() - 0.5) * 900,
        z: Math.random() * 900 + 120,
        vx: (Math.random() - 0.5) * 0.25,
        vy: (Math.random() - 0.5) * 0.22,
        vz: -(Math.random() * 0.65 + 0.25),
        hue: Math.random() > 0.45 ? "cyan" : "green",
      });
    }
  }

  function resizeBg() {
    if (!bgCanvas || !bgCtx) return;
    DPR = Math.min(window.devicePixelRatio || 1, 2);
    W = window.innerWidth;
    H = window.innerHeight;
    bgCanvas.width = Math.floor(W * DPR);
    bgCanvas.height = Math.floor(H * DPR);
    bgCtx.setTransform(DPR, 0, 0, DPR, 0, 0);
  }

  function spawnCoinBurst() {
    if (!fxEnabled || !bgCanvas) return;
    pulseFlash = 1.0;
    const cx = W * 0.22;
    const cy = 145;
    for (let i = 0; i < 24; i++) {
      const ang = (Math.PI * 2 * i) / 24 + (Math.random() - 0.5) * 0.3;
      const spd = 2.0 + Math.random() * 4.2;
      sparks.push({
        x: cx,
        y: cy,
        vx: Math.cos(ang) * spd,
        vy: Math.sin(ang) * spd - 1.2,
        life: 1.0,
        decay: 0.018 + Math.random() * 0.016,
        size: 1.8 + Math.random() * 2.2,
        color: i % 3 === 0 ? "#38BDF8" : "#4ADE80",
      });
    }
  }

  function triggerErrorPulse() {
    if (!fxEnabled) return;
    pulseFlash = -0.85;
  }

  let gridOffset = 0;
  let polyAngle = 0;

  function drawBgScene(dt) {
    if (!bgCtx || !W || !H) return;
    bgCtx.clearRect(0, 0, W, H);

    const speedMult = engineMode === "running" ? 2.1 : engineMode === "paused" ? 0.35 : 0.8;
    gridOffset = (gridOffset + dt * 28 * speedMult) % 70;
    polyAngle += dt * 0.32 * speedMult;

    // Smooth mouse parallax
    mouse.x += (mouse.tx - mouse.x) * 0.06;
    mouse.y += (mouse.ty - mouse.y) * 0.06;

    const horizonY = H * 0.56 + mouse.y * 18;
    const vanishX = W * 0.5 + mouse.x * 36;
    const fov = 420;

    // 1. 3D Perspective Cyber-Grid Floor
    const floorDepth = 1150;
    const gridSpan = 1600;
    const cols = 18;
    const rows = 15;
    const camY = 210;

    const accentRgb = pulseFlash > 0.05
      ? "74, 222, 128"
      : pulseFlash < -0.05
        ? "248, 113, 113"
        : engineMode === "running"
          ? "34, 197, 94"
          : "56, 189, 248";

    // Horizontal depth lines moving toward viewer
    for (let r = 0; r < rows; r++) {
      const z = floorDepth - ((r * 70 + gridOffset) % floorDepth) + 60;
      const scale = fov / z;
      const y = horizonY + camY * scale;
      if (y > H + 10) continue;
      const alpha = Math.max(0, Math.min(0.22, (1 - z / (floorDepth + 80)) * 0.24));
      bgCtx.strokeStyle = `rgba(${accentRgb}, ${alpha.toFixed(3)})`;
      bgCtx.lineWidth = 1;
      bgCtx.beginPath();
      bgCtx.moveTo(0, y);
      bgCtx.lineTo(W, y);
      bgCtx.stroke();
    }

    // Vertical converging rails
    for (let c = -cols / 2; c <= cols / 2; c++) {
      const worldX = (c / (cols / 2)) * gridSpan;
      const zNear = 70;
      const zFar = floorDepth;
      const x1 = vanishX + worldX * (fov / zFar);
      const y1 = horizonY + camY * (fov / zFar);
      const x2 = vanishX + worldX * (fov / zNear);
      const y2 = horizonY + camY * (fov / zNear);
      const grad = bgCtx.createLinearGradient(x1, y1, x2, y2);
      grad.addColorStop(0, `rgba(${accentRgb}, 0)`);
      grad.addColorStop(0.65, `rgba(${accentRgb}, 0.14)`);
      grad.addColorStop(1, `rgba(${accentRgb}, 0.24)`);
      bgCtx.strokeStyle = grad;
      bgCtx.lineWidth = 1;
      bgCtx.beginPath();
      bgCtx.moveTo(x1, y1);
      bgCtx.lineTo(x2, y2);
      bgCtx.stroke();
    }

    // 2. Floating 3D Wireframe Icosahedron (top-right subtle spatial sculpture)
    const cx = W * 0.84 + mouse.x * 26;
    const cy = H * 0.26 + mouse.y * 20;
    const radius = Math.min(W, H) * 0.15;
    const projVerts = ICO_RAW.map((v) => {
      let p = rotY(v, polyAngle);
      p = rotX(p, polyAngle * 0.63 + mouse.y * 0.25);
      p = rotZ(p, polyAngle * 0.21);
      const z = p[2] * radius + 480;
      const s = 420 / z;
      return { x: cx + p[0] * radius * s, y: cy + p[1] * radius * s, z: p[2] };
    });

    bgCtx.lineWidth = 1.1;
    for (let i = 0; i < ICO_EDGES.length; i++) {
      const a = projVerts[ICO_EDGES[i][0]];
      const b = projVerts[ICO_EDGES[i][1]];
      const depthAlpha = Math.max(0.05, Math.min(0.28, ((a.z + b.z) * 0.5 + 1.2) * 0.13));
      bgCtx.strokeStyle = `rgba(${accentRgb}, ${depthAlpha.toFixed(3)})`;
      bgCtx.beginPath();
      bgCtx.moveTo(a.x, a.y);
      bgCtx.lineTo(b.x, b.y);
      bgCtx.stroke();
    }
    for (let i = 0; i < projVerts.length; i++) {
      const v = projVerts[i];
      const a = Math.max(0.1, Math.min(0.55, (v.z + 1.2) * 0.24));
      bgCtx.fillStyle = `rgba(186, 230, 253, ${a.toFixed(3)})`;
      bgCtx.beginPath();
      bgCtx.arc(v.x, v.y, v.z > 0 ? 2.4 : 1.5, 0, Math.PI * 2);
      bgCtx.fill();
    }

    // 3. 3D Neural Starfield Particles + Subtle Proximity Links
    const projected = [];
    for (let i = 0; i < particles.length; i++) {
      const p = particles[i];
      p.x += p.vx * speedMult;
      p.y += p.vy * speedMult;
      p.z += p.vz * speedMult;
      if (p.z < 90) {
        p.z = 1000;
        p.x = (Math.random() - 0.5) * 1600;
        p.y = (Math.random() - 0.5) * 900;
      }
      const scale = fov / p.z;
      const sx = W * 0.5 + (p.x + mouse.x * 80) * scale;
      const sy = H * 0.45 + (p.y + mouse.y * 50) * scale;
      if (sx < -20 || sx > W + 20 || sy < -20 || sy > H + 20) continue;
      const alpha = Math.max(0.06, Math.min(0.68, (1 - p.z / 1050) * 0.72));
      const size = Math.max(0.8, (1 - p.z / 1050) * 2.4);
      projected.push({ sx, sy, alpha, size, hue: p.hue });

      bgCtx.fillStyle = p.hue === "green"
        ? `rgba(74, 222, 128, ${alpha.toFixed(3)})`
        : `rgba(56, 189, 248, ${alpha.toFixed(3)})`;
      bgCtx.beginPath();
      bgCtx.arc(sx, sy, size, 0, Math.PI * 2);
      bgCtx.fill();
    }

    // Lightweight constellation lines (capped checks for 60fps)
    const linkMax = Math.min(projected.length, 46);
    for (let i = 0; i < linkMax; i++) {
      for (let j = i + 1; j < linkMax; j++) {
        const dx = projected[i].sx - projected[j].sx;
        const dy = projected[i].sy - projected[j].sy;
        const d2 = dx * dx + dy * dy;
        if (d2 < 14500) {
          const a = (1 - d2 / 14500) * 0.14;
          bgCtx.strokeStyle = `rgba(56, 189, 248, ${a.toFixed(3)})`;
          bgCtx.lineWidth = 0.8;
          bgCtx.beginPath();
          bgCtx.moveTo(projected[i].sx, projected[i].sy);
          bgCtx.lineTo(projected[j].sx, projected[j].sy);
          bgCtx.stroke();
        }
      }
    }

    // 4. Coin Burst Sparks
    for (let i = sparks.length - 1; i >= 0; i--) {
      const sp = sparks[i];
      sp.x += sp.vx;
      sp.y += sp.vy;
      sp.vy += 0.08;
      sp.life -= sp.decay;
      if (sp.life <= 0) {
        sparks.splice(i, 1);
        continue;
      }
      bgCtx.globalAlpha = sp.life;
      bgCtx.fillStyle = sp.color;
      bgCtx.beginPath();
      bgCtx.arc(sp.x, sp.y, sp.size * sp.life, 0, Math.PI * 2);
      bgCtx.fill();
      bgCtx.globalAlpha = 1;
    }

    // Decay flash
    if (pulseFlash > 0) pulseFlash = Math.max(0, pulseFlash - dt * 1.4);
    if (pulseFlash < 0) pulseFlash = Math.min(0, pulseFlash + dt * 1.6);
  }

  // ---------------- Mini 3D Holographic Core (Telemetry Strip) ----------------
  const coreCanvas = document.getElementById("core3d");
  const coreCtx = coreCanvas ? coreCanvas.getContext("2d") : null;
  let coreAngle = 0;

  function setupCoreCanvas() {
    if (!coreCanvas || !coreCtx) return;
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    coreCanvas.width = Math.floor(54 * dpr);
    coreCanvas.height = Math.floor(54 * dpr);
    coreCanvas.style.width = "54px";
    coreCanvas.style.height = "54px";
    coreCtx.setTransform(dpr, 0, 0, dpr, 0, 0);
  }

  function drawCore3D(dt) {
    if (!coreCtx) return;
    const cx = 27, cy = 27;
    coreCtx.clearRect(0, 0, 54, 54);

    const spinSpeed = engineMode === "running" ? 2.4 : engineMode === "paused" ? 0.35 : 0.9;
    coreAngle += dt * spinSpeed;

    let mainColor = "#38BDF8";
    let glowColor = "rgba(56, 189, 248, 0.55)";
    if (pulseFlash > 0.1 || engineMode === "running") {
      mainColor = "#4ADE80";
      glowColor = "rgba(34, 197, 94, 0.65)";
    } else if (pulseFlash < -0.1 || engineMode === "stopping") {
      mainColor = "#F87171";
      glowColor = "rgba(239, 68, 68, 0.65)";
    } else if (engineMode === "paused") {
      mainColor = "#FBBF24";
      glowColor = "rgba(245, 158, 11, 0.55)";
    }

    // Outer orbital ring (tilted ellipse in 3D)
    coreCtx.save();
    coreCtx.translate(cx, cy);
    coreCtx.rotate(coreAngle * 0.6);
    coreCtx.strokeStyle = glowColor;
    coreCtx.lineWidth = 1.1;
    coreCtx.beginPath();
    coreCtx.ellipse(0, 0, 22, 9, 0.4, 0, Math.PI * 2);
    coreCtx.stroke();
    coreCtx.restore();

    // Second counter-orbiting ring
    coreCtx.save();
    coreCtx.translate(cx, cy);
    coreCtx.rotate(-coreAngle * 0.45);
    coreCtx.strokeStyle = "rgba(186, 230, 253, 0.35)";
    coreCtx.lineWidth = 0.9;
    coreCtx.beginPath();
    coreCtx.ellipse(0, 0, 20, 7, -0.5, 0, Math.PI * 2);
    coreCtx.stroke();
    coreCtx.restore();

    // Spinning 3D Octahedron crystal
    const r = 13 + (pulseFlash > 0 ? pulseFlash * 2.5 : 0);
    const pts = OCT_VERTS.map((v) => {
      let p = rotY(v, coreAngle);
      p = rotX(p, coreAngle * 0.72);
      const s = 90 / (90 - p[2] * r);
      return [cx + p[0] * r * s, cy + p[1] * r * s];
    });

    coreCtx.save();
    coreCtx.shadowColor = mainColor;
    coreCtx.shadowBlur = 10;
    coreCtx.strokeStyle = mainColor;
    coreCtx.lineWidth = 1.4;
    for (let i = 0; i < OCT_EDGES.length; i++) {
      const a = pts[OCT_EDGES[i][0]];
      const b = pts[OCT_EDGES[i][1]];
      coreCtx.beginPath();
      coreCtx.moveTo(a[0], a[1]);
      coreCtx.lineTo(b[0], b[1]);
      coreCtx.stroke();
    }
    // Glowing inner core dot
    coreCtx.fillStyle = "#F8FAFC";
    coreCtx.beginPath();
    coreCtx.arc(cx, cy, 2.3, 0, Math.PI * 2);
    coreCtx.fill();
    coreCtx.restore();
  }

  // ---------------- Interactive 3D Card Tilt + Glare ----------------
  function initTiltCards() {
    const cards = document.querySelectorAll("[data-tilt]");
    cards.forEach((card) => {
      const onMove = (e) => {
        if (!fxEnabled) return;
        const rect = card.getBoundingClientRect();
        const px = (e.clientX - rect.left) / rect.width;
        const py = (e.clientY - rect.top) / rect.height;
        const rx = (0.5 - py) * 11; // subtle ±5.5deg
        const ry = (px - 0.5) * 12; // subtle ±6deg
        card.style.setProperty("--mx", `${(px * 100).toFixed(1)}%`);
        card.style.setProperty("--my", `${(py * 100).toFixed(1)}%`);
        card.style.transform = `rotateX(${rx.toFixed(2)}deg) rotateY(${ry.toFixed(2)}deg) translateZ(4px)`;
      };
      const onLeave = () => {
        card.style.transform = "rotateX(0deg) rotateY(0deg) translateZ(0px)";
      };
      card.addEventListener("pointermove", onMove);
      card.addEventListener("pointerleave", onLeave);
    });
  }

  // ---------------- Main Loop ----------------
  let lastTs = performance.now();
  function loop(ts) {
    const dt = Math.min(0.05, (ts - lastTs) / 1000);
    lastTs = ts;
    if (!document.hidden && fxEnabled) {
      drawBgScene(dt);
      drawCore3D(dt);
    }
    requestAnimationFrame(loop);
  }

  function setEnabled(on) {
    fxEnabled = Boolean(on);
    document.body.classList.toggle("fx-off", !fxEnabled);
    if (!fxEnabled && bgCtx) {
      bgCtx.clearRect(0, 0, W, H);
      document.querySelectorAll("[data-tilt]").forEach((c) => {
        c.style.transform = "";
      });
    }
    // Render static clean core snapshot when turned off
    if (!fxEnabled && coreCtx) {
      drawCore3D(0);
    }
  }

  // Bind global pointer for subtle parallax
  window.addEventListener("pointermove", (e) => {
    if (!fxEnabled || !W || !H) return;
    mouse.tx = (e.clientX / W - 0.5) * 2;
    mouse.ty = (e.clientY / H - 0.5) * 2;
  }, { passive: true });

  window.addEventListener("resize", resizeBg);

  initParticles();
  resizeBg();
  setupCoreCanvas();
  initTiltCards();
  setEnabled(fxEnabled);
  drawCore3D(0);
  requestAnimationFrame(loop);

  window.FX3D = {
    setMode(mode) {
      engineMode = mode || "idle";
      if (!fxEnabled) drawCore3D(0);
    },
    isEnabled() {
      return fxEnabled;
    },
    setEnabled,
    coinBurst: spawnCoinBurst,
    errorPulse: triggerErrorPulse,
  };
})();
