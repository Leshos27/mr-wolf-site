/* Holographic architecture: small wireframe scenes drawn on 2D canvas.
   Each container <div class="viz" data-scene="..."> gets a canvas; scenes build from the ground up
   when they first come into view, then turn slowly. Offscreen scenes do not render. */
(() => {
  const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const PAL = { com: [140, 184, 244], res: [232, 194, 134], silver: [224, 230, 238] };

  const rng = (seed) => () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  const easeOut = (x) => 1 - Math.pow(1 - Math.max(0, Math.min(1, x)), 3);

  /* ---------- scene vocabulary ---------- */
  const B = (x, z, w, d, h, o = {}) => Object.assign({ type: 'box', x, z, w, d, h, y: 0 }, o);
  const Tr = (x, z, h, r) => ({ type: 'tree', x, z, h, r });

  const SCENES = {
    commercial: { acc: 'com', items: [
      B(-2.2, -3.6, 5, 2, 1.6, { front: 'store' }),
      B(0, 0, 3, 3, 11, { win: [12, 3] }), B(0, 0, 2, 2, 2.2, { y: 11, win: [2, 2] }),
      B(4.2, -0.8, 2.6, 2.6, 8, { win: [9, 3] }), B(-3.9, 1.2, 2.4, 2.4, 6, { win: [7, 2] }),
      B(1.6, 3.7, 1.8, 1.8, 9, { win: [10, 2] }), B(4.8, 3.4, 2, 2, 4.4, { win: [5, 2] }),
    ], antenna: [0, 13.2, 0, 15.6] },
    residential: { acc: 'res', items: [
      B(-3.2, 1.2, 4, 3, 2.6, { roof: 1.6, win: [1, 2], door: true }),
      B(2.6, -1.4, 3.6, 2.8, 7.2, { win: [8, 3], door: true }),
      B(3.8, 3.4, 2.4, 2, 1.8, { roof: 1.1, win: [1, 1] }),
      Tr(-0.4, 3.6, 2.6, 0.8), Tr(-5.6, -1.4, 3, 0.9), Tr(0.2, -3.6, 2.2, 0.7),
    ] },
    cafe: { acc: 'com', items: [
      B(0, 0, 5.4, 3.6, 2.8, { front: 'store', awning: true }),
      B(1.4, -0.6, 0.8, 0.8, 1.4, { y: 2.8 }),
      Tr(-3.6, 2.4, 2.2, 0.7),
    ] },
    shop: { acc: 'com', items: [
      B(0, 0, 5.6, 3.2, 3.6, { front: 'store', sign: true }),
      B(0, -0.4, 5.6, 2.4, 3, { y: 3.6, win: [3, 5] }),
    ] },
    warehouse: { acc: 'com', items: [
      B(0, 0, 8, 4.4, 3.2, { roof: 0.9, gates: 3 }),
      B(-5.6, 1.2, 2.4, 2, 1.4, {}),
    ] },
    office: { acc: 'com', items: [
      B(0, 0, 3.4, 3.4, 10, { win: [12, 3] }), B(0, 0, 4.6, 4.6, 1.4, { front: 'store' }),
      B(3.6, 1.6, 2, 2, 5, { win: [6, 2] }),
    ], antenna: [0, 10, 0, 11.6] },
    house: { acc: 'res', items: [
      B(0, 0, 5.4, 3.8, 3, { roof: 2, win: [1, 3], door: true }),
      B(3.6, 0.6, 2.2, 2.6, 2.2, { roof: 1.2 }),
      Tr(-4.2, 2.2, 3, 1), Tr(4.8, -2.6, 2.4, 0.8),
    ] },
    network: { acc: 'com', network: true, items: [
      B(0, 0, 1.8, 1.8, 4.2, { win: [4, 2], hub: true }),
      B(6, 0, 1.6, 1.4, 1.6, { front: 'store' }), B(3, 5.2, 1.6, 1.4, 1.4, { front: 'store' }), B(-3, 5.2, 1.6, 1.4, 1.8, { front: 'store' }),
      B(-6, 0, 1.6, 1.4, 1.5, { front: 'store' }), B(-3, -5.2, 1.6, 1.4, 1.7, { front: 'store' }), B(3, -5.2, 1.6, 1.4, 1.4, { front: 'store' }),
    ] },
    salon: { acc: 'com', items: [
      B(0, 0, 4.4, 3, 3.2, { front: 'store', sign: true }), B(0, -0.3, 4.4, 2.4, 2.6, { y: 3.2, win: [2, 4] }),
      Tr(-3.4, 1.6, 2, 0.6),
    ] },
    clinic: { acc: 'com', items: [
      B(0, 0, 5.4, 3.6, 5.2, { win: [4, 4], door: true, cross: true }), B(-3.9, 0.4, 2.2, 2.8, 2.4, { win: [2, 2] }),
    ] },
    fitness: { acc: 'com', items: [
      B(0, 0, 7, 4.2, 3.6, { front: 'store', sign: true }), B(1.6, -0.4, 3, 3, 1.2, { y: 3.6 }),
    ] },
    factory: { acc: 'com', items: [
      B(-0.6, 0, 6.6, 4.4, 4, { roof: 1, gates: 2 }), B(4, 1.4, 0.8, 0.8, 7.5, {}), B(-5.2, 1.4, 2, 1.8, 1.6, {}),
    ] },
    flat: { acc: 'res', items: [
      B(0, 0, 5.2, 3, 8, { win: [9, 5], door: true }), Tr(-3.8, 2, 2.4, 0.8), Tr(3.8, 2.2, 2, 0.7),
    ] },
    apartments: { acc: 'res', items: [
      B(0, 0, 3.4, 3.4, 11, { win: [13, 3] }), B(0, 0, 5, 4.4, 1.4, { front: 'store' }), B(3.4, -1.6, 2.2, 2.2, 7, { win: [8, 2] }),
    ] },
    townhouse: { acc: 'res', items: [
      B(-3, 0, 2.9, 3.4, 3.2, { roof: 1.4, win: [2, 1], door: true }), B(0, 0, 2.9, 3.4, 3.2, { roof: 1.4, win: [2, 1], door: true }),
      B(3, 0, 2.9, 3.4, 3.2, { roof: 1.4, win: [2, 1], door: true }), Tr(-5.6, 2.4, 2.2, 0.7), Tr(5.6, 2.2, 2.4, 0.8),
    ] },
    dacha: { acc: 'res', items: [
      B(0, 0, 3.6, 3, 2.2, { roof: 1.6, win: [1, 2], door: true }), B(3.3, 1.4, 1.4, 1.4, 1.4, { roof: 0.6 }),
      Tr(-3.2, 1.6, 2.6, 0.9), Tr(-2.4, -2.6, 2.2, 0.8), Tr(2.6, -2.4, 2.8, 0.9),
    ] },
    estate: { acc: 'res', items: [
      B(0, 0, 7, 4, 3.6, { roof: 1.8, win: [2, 5], door: true }),
      B(-5.4, 0.8, 2.6, 3, 2.6, { roof: 1.2, win: [1, 2] }), B(5.4, 0.8, 2.6, 3, 2.6, { roof: 1.2, win: [1, 2] }),
      Tr(-2.6, 4, 2.6, 0.8), Tr(2.6, 4, 2.6, 0.8),
    ] },
    portfolio: { acc: 'com', portfolio: true, items: [
      B(-4.6, 0.4, 2.6, 2.4, 4.2, { win: [5, 2] }), B(0, -0.4, 3, 2.6, 2.4, { roof: 1.4, win: [1, 2], door: true }),
      B(4.6, 0.4, 2.6, 2.6, 6, { win: [7, 2] }),
    ] },
  };

  /* ---------- one scene on one canvas ---------- */
  function Viz(el) {
    const def = SCENES[el.dataset.scene] || SCENES.commercial;
    const acc = PAL[el.dataset.acc || def.acc];
    const cv = document.createElement('canvas');
    cv.setAttribute('aria-hidden', 'true');
    el.appendChild(cv);
    const ctx = cv.getContext('2d');
    const rnd = rng(el.dataset.scene.length * 977 + 13);
    const items = def.items.map((it, i) => Object.assign({}, it, { i, seed: rnd() * 1000 }));
    const boxes = items.filter((i) => i.type === 'box');
    let maxH = 0, R = 0;
    items.forEach((it) => {
      const top = (it.y || 0) + it.h + (it.roof || 0);
      maxH = Math.max(maxH, top);
      R = Math.max(R, Math.hypot(Math.abs(it.x) + (it.w || 1) / 2, Math.abs(it.z) + (it.d || 1) / 2));
    });
    if (def.antenna) maxH = Math.max(maxH, def.antenna[3]);
    const extent = Math.ceil(R + 3);
    const stars = Array.from({ length: 70 }, () => ({ x: rnd(), y: rnd(), r: rnd() * 1.2 + 0.2, p: rnd() * 6.28 }));
    const lit = new Map();
    let lastT = 0, W = 0, H = 0, DPR = 1, t0 = null, running = false, raf = 0, seen = false, hover = 0, px = 0, py = 0, tx = 0, ty = 0;
    const fine = window.matchMedia('(hover: hover) and (pointer: fine)').matches;
    // only the opening scenes (tiles, page heroes) build from the ground; the rest arrive already built
    const r0 = el.getBoundingClientRect();
    const build = !!el.closest('.tile, .p-hero') && r0.top < window.innerHeight && r0.bottom > 0;
    const OFF = build ? 0 : 6;

    // data-band="tile": on desktop the scene is sized to the free space between the tile's tag and its title
    let bandT = 0, bandB = 0;
    const measureBand = () => {
      bandT = bandB = 0;
      const tile = el.dataset.band === 'tile' && window.innerWidth > 960 && el.closest('.tile');
      if (!tile) return;
      const tr = tile.getBoundingClientRect(), top = tile.querySelector('.tile-top'), body = tile.querySelector('.tile-body');
      if (top) bandT = top.getBoundingClientRect().bottom - tr.top + 8;
      if (body) bandB = tr.bottom - body.getBoundingClientRect().top - 24;
    };
    const resize = () => {
      measureBand();
      const r = el.getBoundingClientRect();
      DPR = Math.min(2, window.devicePixelRatio || 1);
      W = Math.max(1, r.width); H = Math.max(1, r.height);
      cv.width = Math.round(W * DPR); cv.height = Math.round(H * DPR);
      ctx.setTransform(DPR, 0, 0, DPR, 0, 0);
      draw(running ? lastT : (reduce || seen || !build ? 99 : 0));
    };

    const narrow = () => window.innerWidth < 961;
    const cam = (t) => {
      const cxF = parseFloat((narrow() && el.dataset.cxm) || el.dataset.cx || 0.5);
      // on phones an opened object card gives its scene a separate strip on top
      const strip = narrow() && el.dataset.fit === 'h' && !!el.closest('.is-open');
      const cyF = strip ? 0.56 : parseFloat((narrow() && el.dataset.cym) || el.dataset.cy || 0.5);
      const zoom = parseFloat((narrow() && el.dataset.zoomm) || el.dataset.zoom || 1) * (1 + hover * 0.05);
      const yaw = 0.62 + (reduce ? 0 : (fine ? 0.2 : 0.42) * Math.sin(t * (fine ? 0.11 : 0.16))) + px * 0.28;
      const pitch = 0.36 + py * 0.06;
      const D = R * 3.4 + maxH;
      // cards that change width (commercial objects) keep the scene the same size: it follows the height
      const fitH = el.dataset.fit === 'h';
      const HB = bandT || bandB ? Math.max(80, H - bandT - bandB) : H;
      const base = fitH ? Math.min(W * 1.5, H * 0.82) : Math.min(W, HB * 1.25);
      const f = base * 0.62 * (fitH ? zoom / 1.5 : zoom) * (strip ? 1.35 : 1) * D / (R * 2 + maxH * 0.6);
      return { cx: W * cxF, cy: bandT || bandB ? bandT + HB * cyF : H * cyF, yaw, pitch, D, f, cyW: maxH * 0.42 };
    };
    const proj = (c, x, y, z) => {
      const cy = Math.cos(c.yaw), sy = Math.sin(c.yaw), cp = Math.cos(c.pitch), sp = Math.sin(c.pitch);
      const yy = y - c.cyW;
      const x1 = x * cy - z * sy, z1 = x * sy + z * cy;
      const y2 = yy * cp - z1 * sp, z2 = yy * sp + z1 * cp;
      const dep = z2 + c.D, k = c.f / dep;
      return [c.cx + x1 * k, c.cy - y2 * k, dep, k];
    };
    const rgba = (c, a) => `rgba(${c[0]}, ${c[1]}, ${c[2]}, ${a})`;
    const mix = (a, b, k) => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k].map(Math.round);
    const line = (a, b, col, alpha, w = 1) => {
      ctx.strokeStyle = rgba(col, alpha * 0.16); ctx.lineWidth = w * 4;
      ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.lineTo(b[0], b[1]); ctx.stroke();
      ctx.strokeStyle = rgba(col, alpha); ctx.lineWidth = w;
      ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.lineTo(b[0], b[1]); ctx.stroke();
    };
    const poly = (pts, fill) => { ctx.fillStyle = fill; ctx.beginPath(); pts.forEach((p, i) => (i ? ctx.lineTo(p[0], p[1]) : ctx.moveTo(p[0], p[1]))); ctx.closePath(); ctx.fill(); };

    function drawBox(c, b, g, t, power) {
      const h = b.h * easeOut(g), y0 = b.y || 0, y1 = y0 + h;
      if (h <= 0.01) return;
      const x0 = b.x - b.w / 2, x1 = b.x + b.w / 2, z0 = b.z - b.d / 2, z1 = b.z + b.d / 2;
      const P = (x, y, z) => proj(c, x, y, z);
      const v = [P(x0, y0, z0), P(x1, y0, z0), P(x1, y0, z1), P(x0, y0, z1), P(x0, y1, z0), P(x1, y1, z0), P(x1, y1, z1), P(x0, y1, z1)];
      const centre = P(b.x, y0 + h / 2, b.z)[2];
      const col = mix(PAL.silver, acc, 0.55 + 0.45 * power);
      // faces: +z, -z, +x, -x with their 4 corners and an axis description for windows
      const faces = [
        { idx: [3, 2, 6, 7], c: [b.x, y0 + h / 2, z1], u: [1, 0, 0], len: b.w, n: 'z+' },
        { idx: [1, 0, 4, 5], c: [b.x, y0 + h / 2, z0], u: [-1, 0, 0], len: b.w, n: 'z-' },
        { idx: [2, 1, 5, 6], c: [x1, y0 + h / 2, b.z], u: [0, 0, -1], len: b.d, n: 'x+' },
        { idx: [0, 3, 7, 4], c: [x0, y0 + h / 2, b.z], u: [0, 0, 1], len: b.d, n: 'x-' },
      ];
      ctx.globalCompositeOperation = 'lighter';
      // footprint glow
      if (!y0) poly([v[0], v[1], v[2], v[3]], rgba(acc, 0.07 * g));
      faces.forEach((f) => {
        const front = P(f.c[0], f.c[1], f.c[2])[2] < centre;
        if (!front) return;
        poly(f.idx.map((i) => v[i]), rgba(col, 0.035 + 0.03 * power));
        const fp = (u, yy, out = 0) => {
          const nx = f.n === 'x+' ? out : f.n === 'x-' ? -out : 0, nz = f.n === 'z+' ? out : f.n === 'z-' ? -out : 0;
          return P(f.c[0] + f.u[0] * u + nx, yy, f.c[2] + f.u[2] * u + nz);
        };
        const wf = g > 0.85 ? (g - 0.85) / 0.15 : 0;
        if (b.win && wf > 0) {
          const [rows, cols] = b.win;
          for (let r = 0; r < rows; r++) for (let k = 0; k < cols; k++) {
            const u = ((k + 0.5) / cols - 0.5) * f.len * 0.78;
            const yy = y0 + (b.h * (r + 0.5) / rows) * 0.9 + b.h * 0.05;
            if (yy > y1) continue;
            const key = b.i + f.n + r + '-' + k;
            if (!lit.has(key)) lit.set(key, rnd());
            const s = lit.get(key);
            const on = s > 0.55 ? 0.35 + 0.65 * (0.5 + 0.5 * Math.sin(t * 0.6 + s * 40)) : 0.12;
            const p = fp(u, yy);
            const sw = Math.max(1.2, 0.22 * p[3] * f.len / cols), shh = Math.max(1.4, 0.34 * p[3] * b.h / rows * 0.9);
            ctx.fillStyle = rgba(s > 0.55 ? acc : PAL.silver, (0.25 + 0.75 * on * (0.4 + 0.6 * power)) * wf);
            ctx.fillRect(p[0] - sw / 2, p[1] - shh / 2, sw, shh);
          }
        }
        if (f.n === 'z+' && wf > 0) {
          if (b.front === 'store') {
            const a = fp(-f.len * 0.42, y0 + 0.15), bb = fp(f.len * 0.42, y0 + 0.15), cc = fp(f.len * 0.42, y0 + Math.min(h, b.h) * 0.72), d = fp(-f.len * 0.42, y0 + Math.min(h, b.h) * 0.72);
            poly([a, bb, cc, d], rgba(acc, (0.10 + 0.12 * power) * wf));
            for (let m = 1; m < 5; m++) { const u = -f.len * 0.42 + f.len * 0.84 * m / 5; line(fp(u, y0 + 0.15), fp(u, y0 + Math.min(h, b.h) * 0.72), acc, 0.35 * wf, 0.8); }
          }
          if (b.door) {
            const dw = Math.min(0.5, f.len * 0.1);
            poly([fp(-dw, y0), fp(dw, y0), fp(dw, y0 + 1.1), fp(-dw, y0 + 1.1)], rgba(acc, 0.55 * wf));
          }
          if (b.gates) {
            for (let k = 0; k < b.gates; k++) {
              const u = ((k + 0.5) / b.gates - 0.5) * f.len * 0.8, gw = f.len * 0.1;
              poly([fp(u - gw, y0), fp(u + gw, y0), fp(u + gw, y0 + 2.1), fp(u - gw, y0 + 2.1)], rgba(acc, (0.12 + 0.1 * power) * wf));
              line(fp(u - gw, y0 + 2.1), fp(u + gw, y0 + 2.1), acc, 0.6 * wf, 0.8);
            }
          }
          if (b.awning) {
            const yA = y0 + b.h * 0.78;
            const a = fp(-f.len * 0.46, yA), bb = fp(f.len * 0.46, yA), cc = fp(f.len * 0.46, yA - 0.45, 1.1), d = fp(-f.len * 0.46, yA - 0.45, 1.1);
            poly([a, bb, cc, d], rgba(acc, 0.16 * wf));
            line(d, cc, acc, 0.8 * wf, 1);
          }
          if (b.cross) {
            const yc = y0 + b.h * 0.8, s = 0.55;
            line(fp(-s, yc), fp(s, yc), acc, 0.95 * wf, 2.4);
            line(fp(0, yc - s), fp(0, yc + s), acc, 0.95 * wf, 2.4);
          }
          if (b.sign) line(fp(-f.len * 0.4, y0 + b.h * 0.86), fp(f.len * 0.4, y0 + b.h * 0.86), acc, 0.9 * wf, 2);
        }
      });
      // edges
      const E = [[0, 1], [1, 2], [2, 3], [3, 0], [4, 5], [5, 6], [6, 7], [7, 4], [0, 4], [1, 5], [2, 6], [3, 7]];
      E.forEach(([a, bb], k) => line(v[a], v[bb], k >= 4 && k < 8 ? mix(col, PAL.silver, 0.5) : col, (0.55 + 0.35 * power) * Math.min(1, g * 1.4), 1));
      // gable roof, ridge along x
      if (b.roof && g > 0.6) {
        const rg = easeOut((g - 0.6) / 0.4), ry = y1 + b.roof * rg;
        const r0 = P(x0, ry, b.z), r1 = P(x1, ry, b.z);
        line(r0, r1, PAL.silver, 0.85, 1);
        [[4, r0], [7, r0], [5, r1], [6, r1]].forEach(([i, r]) => line(v[i], r, col, 0.75, 1));
        poly([v[7], v[6], r1, r0], rgba(col, 0.05 + 0.03 * power));
      }
      ctx.globalCompositeOperation = 'source-over';
    }

    function drawTree(c, tr, g) {
      if (g <= 0) return;
      const base = proj(c, tr.x, 0, tr.z), top = proj(c, tr.x, tr.h * 0.55 * easeOut(g), tr.z), crown = proj(c, tr.x, tr.h * 0.78, tr.z);
      ctx.globalCompositeOperation = 'lighter';
      line(base, top, PAL.silver, 0.5, 1);
      if (g > 0.5) {
        const r = tr.r * crown[3] * easeOut((g - 0.5) / 0.5);
        ctx.strokeStyle = rgba(acc, 0.55); ctx.lineWidth = 1;
        ctx.beginPath(); ctx.arc(crown[0], crown[1], r, 0, Math.PI * 2); ctx.stroke();
        ctx.fillStyle = rgba(acc, 0.06); ctx.fill();
      }
      ctx.globalCompositeOperation = 'source-over';
    }

    function draw(t) {
      const c = cam(t);
      ctx.clearRect(0, 0, W, H);
      // stars
      stars.forEach((s) => {
        const a = 0.15 + 0.45 * (0.5 + 0.5 * Math.sin(t * 0.8 + s.p));
        ctx.fillStyle = rgba(PAL.silver, a);
        ctx.fillRect(((s.x + t * 0.004) % 1) * W, s.y * H * 0.85, s.r, s.r);
      });
      // horizon glow
      const hz = proj(c, 0, 0, 0);
      const gl = ctx.createRadialGradient(hz[0], hz[1], 0, hz[0], hz[1], Math.max(W, H) * 0.55);
      gl.addColorStop(0, rgba(acc, 0.16)); gl.addColorStop(1, rgba(acc, 0));
      ctx.fillStyle = gl; ctx.fillRect(0, 0, W, H);
      // floor grid
      const gIn = easeOut(t / 1.2);
      ctx.globalCompositeOperation = 'lighter';
      for (let k = -extent; k <= extent; k += 1) {
        for (let s = -extent; s < extent; s += 1) {
          const dA = Math.hypot(k, s + 0.5) / extent;
          const a = Math.max(0, 1 - dA) * 0.22 * gIn;
          if (a < 0.01) continue;
          const p1 = proj(c, k, 0, s), p2 = proj(c, k, 0, s + 1), q1 = proj(c, s, 0, k), q2 = proj(c, s + 1, 0, k);
          ctx.strokeStyle = rgba(acc, a); ctx.lineWidth = 0.6;
          ctx.beginPath(); ctx.moveTo(p1[0], p1[1]); ctx.lineTo(p2[0], p2[1]); ctx.moveTo(q1[0], q1[1]); ctx.lineTo(q2[0], q2[1]); ctx.stroke();
        }
      }
      ctx.globalCompositeOperation = 'source-over';

      // network links with travelling pulses
      if (def.network) {
        const hub = boxes[0];
        boxes.slice(1).forEach((n, i) => {
          const g = Math.max(0, Math.min(1, (t - 0.6 - i * 0.12) / 1));
          if (g <= 0) return;
          const a = proj(c, hub.x, 0.02, hub.z), b2 = proj(c, hub.x + (n.x - hub.x) * g, 0.02, hub.z + (n.z - hub.z) * g);
          ctx.globalCompositeOperation = 'lighter';
          line(a, b2, acc, 0.45, 1);
          if (g >= 1) {
            for (let q = 0; q < 2; q++) {
              const ph = ((t * 0.45 + i * 0.17 + q * 0.5) % 1);
              const dir = q ? ph : 1 - ph;
              const p = proj(c, hub.x + (n.x - hub.x) * dir, 0.05, hub.z + (n.z - hub.z) * dir);
              ctx.fillStyle = rgba(PAL.silver, 0.95);
              ctx.beginPath(); ctx.arc(p[0], p[1], 2.2, 0, Math.PI * 2); ctx.fill();
              ctx.fillStyle = rgba(acc, 0.25);
              ctx.beginPath(); ctx.arc(p[0], p[1], 7, 0, Math.PI * 2); ctx.fill();
            }
          }
          ctx.globalCompositeOperation = 'source-over';
        });
      }

      // build: each element rises with a stagger; portfolio lights its objects in turn
      const order = items.slice().sort((a, b) => proj(c, b.x, 0, b.z)[2] - proj(c, a.x, 0, a.z)[2]);
      const cycle = def.portfolio ? (t % 7) : 0;
      order.forEach((it) => {
        const g = reduce ? 1 : Math.max(0, Math.min(1, (t - 0.25 - it.i * 0.16) / 1.3));
        let power = 0.5;
        if (def.portfolio) power = cycle > 1 + it.i * 0.7 ? 1 : 0;
        else if (it.hub) power = 1;
        if (it.type === 'box') drawBox(c, it, g, t, power);
        else drawTree(c, it, g);
      });
      if (def.antenna) {
        const g = Math.max(0, Math.min(1, (t - 1.6) / 0.8));
        if (g > 0) {
          const [ax, ay, az, aTop] = def.antenna;
          ctx.globalCompositeOperation = 'lighter';
          const top = proj(c, ax, ay + (aTop - ay) * easeOut(g), az);
          line(proj(c, ax, ay, az), top, PAL.silver, 0.8, 1);
          const blink = 0.5 + 0.5 * Math.sin(t * 3);
          ctx.fillStyle = rgba(acc, 0.4 + 0.6 * blink); ctx.beginPath(); ctx.arc(top[0], top[1], 2.4, 0, Math.PI * 2); ctx.fill();
          ctx.globalCompositeOperation = 'source-over';
        }
      }
      // scanner plane sweeping upward
      if (!reduce && t > 2.2) {
        const ph = ((t - 2.2) % 6.5) / 6.5;
        if (ph < 0.6) {
          const ys = maxH * 1.05 * easeOut(ph / 0.6), a = Math.sin(Math.PI * ph / 0.6);
          const e = extent * 0.75;
          const sq = [proj(c, -e, ys, -e), proj(c, e, ys, -e), proj(c, e, ys, e), proj(c, -e, ys, e)];
          ctx.globalCompositeOperation = 'lighter';
          poly(sq, rgba(acc, 0.03 * a));
          boxes.forEach((b) => {
            const y0 = b.y || 0;
            if (ys < y0 || ys > y0 + b.h) return;
            const r = [proj(c, b.x - b.w / 2, ys, b.z - b.d / 2), proj(c, b.x + b.w / 2, ys, b.z - b.d / 2), proj(c, b.x + b.w / 2, ys, b.z + b.d / 2), proj(c, b.x - b.w / 2, ys, b.z + b.d / 2)];
            for (let k = 0; k < 4; k++) line(r[k], r[(k + 1) % 4], PAL.silver, 0.9 * a, 1.2);
          });
          ctx.globalCompositeOperation = 'source-over';
        }
      }
    }

    const loop = (now) => {
      if (t0 === null) t0 = now;
      const host = el.closest('a, .tile, .next');
      const target = fine && host && host.matches(':hover') ? 1 : 0;
      hover += (target - hover) * 0.08;
      // the scene eases towards the pointer instead of jumping to it
      px += (tx - px) * 0.06; py += (ty - py) * 0.06;
      lastT = (now - t0) / 1000 + OFF;
      draw(lastT);
      if (running) raf = requestAnimationFrame(loop);
    };
    const start = () => { if (running || reduce) return; running = true; raf = requestAnimationFrame(loop); };
    const stop = () => { running = false; cancelAnimationFrame(raf); };

    if ('ResizeObserver' in window) new ResizeObserver(resize).observe(el); else window.addEventListener('resize', resize);
    resize();
    if (reduce) { draw(99); return; }
    draw(build ? 0 : 99);
    const io = new IntersectionObserver((en) => en.forEach((e) => {
      if (e.isIntersecting) { seen = true; start(); } else stop();
    }), { threshold: 0.05 });
    io.observe(el);
    document.addEventListener('visibilitychange', () => { if (document.hidden) stop(); else if (seen) start(); });
    if (fine) {
      const host = el.closest('.tile, .next, .obj') || el;
      host.addEventListener('pointermove', (e) => {
        const r = el.getBoundingClientRect();
        tx = Math.max(-0.5, Math.min(0.5, (e.clientX - r.left) / r.width - 0.5));
        ty = Math.max(-0.5, Math.min(0.5, (e.clientY - r.top) / r.height - 0.5));
      });
      host.addEventListener('pointerleave', () => { tx = 0; ty = 0; });
    }
  }

  const boot = () => document.querySelectorAll('.viz[data-scene]').forEach((el) => { try { Viz(el); } catch (e) { /* a scene failing leaves its dark ground */ } });
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot); else boot();
})();
