// Building kit for the Yamaguchi Short: textures, tiled roofs, wooden houses, trees, poles, hills, instanced towns.
// Units are metres. Everything is original low-poly geometry with textures painted on canvases at load time.
import { THREE, mat, mesh, box, rbox, cyl, ico, at, shade, rng, V, clamp, lerp, mergeGeometries } from './engine.js';
export const JP = '"Shippori Mincho", serif';
export const hsh = (i, k = 0) => { const h = Math.sin(i * 127.1 + k * 311.7 + 0.5) * 43758.5453; return h - Math.floor(h); };
const cache = {};
export const M = (c, rough = 0.85, o = {}) => { const k = c + rough + JSON.stringify(o); return cache[k] || (cache[k] = mat(c, { rough, flat: false, ...o })); };
export const F = (c, rough = 0.95) => M(c, rough, { flat: true });
export const tex = (w, h, draw, rep = null) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; if (rep) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep); } return t; };
export const TM = (map, rough = 0.9, o = {}) => new THREE.MeshStandardMaterial({ map, roughness: rough, metalness: 0, ...o });
const speck = (g, w, h, n, a, seed = 1) => { const r = rng(seed); for (let i = 0; i < n; i++) { const d = r() < 0.5; g.fillStyle = `rgba(${d ? '0,0,0' : '255,255,255'},${a * r()})`; const s = 1 + r() * 3; g.fillRect(r() * w, r() * h, s, s); } };
const planks = (g, x, y, w, h, n, base, vert = true, seed = 3) => { const r = rng(seed); for (let i = 0; i < n; i++) { g.fillStyle = shade(base, (r() - 0.5) * 0.06); if (vert) g.fillRect(x + i * w / n, y, w / n - 1.5, h); else g.fillRect(x, y + i * h / n, w, h / n - 1.5); } };
export { speck, planks };

// ---------- textures ----------
export const TX = {};
export function makeTextures() {
  // kawara roof tiles: columns of convex tiles in overlapping rows
  TX.roof = tex(256, 256, (g, w, h) => { g.fillStyle = '#c8c8cc'; g.fillRect(0, 0, w, h); for (let y = 0; y < 8; y++) for (let x = 0; x < 10; x++) { const X = x * w / 10, Y = y * h / 8, cw = w / 10; const v = 0.86 + 0.14 * hsh(x + y * 10, 2); const gr = g.createLinearGradient(X, 0, X + cw, 0); gr.addColorStop(0, `rgba(60,60,66,${0.75 * v})`); gr.addColorStop(0.35, `rgba(235,235,240,${0.9 * v})`); gr.addColorStop(0.7, `rgba(150,150,156,${v})`); gr.addColorStop(1, `rgba(50,50,56,${0.8 * v})`); g.fillStyle = gr; g.fillRect(X, Y, cw, h / 8); g.fillStyle = 'rgba(20,20,24,0.55)'; g.fillRect(X, Y + h / 8 - 4, cw, 4); } }, [1, 1]);
  const lattice = (g, x, y, w, h, lit = '#d9cfb4') => { g.fillStyle = '#3a2a1c'; g.fillRect(x - 4, y - 4, w + 8, h + 8); g.fillStyle = lit; g.fillRect(x, y, w, h); g.fillStyle = '#4a3626'; const n = Math.max(3, Math.round(w / 12)); for (let i = 1; i < n; i++) g.fillRect(x + i * w / n - 1.2, y, 2.4, h); g.fillRect(x, y + h * 0.33, w, 2.4); g.fillRect(x, y + h * 0.66, w, 2.4); };
  const post = (g, w, h, n, c = '#4a3524') => { g.fillStyle = c; for (let i = 0; i <= n; i++) g.fillRect(i * (w - 8) / n, 0, 8, h); g.fillRect(0, 0, w, 8); };
  const board = (g, x, y, w, h, c) => planks(g, x, y, w, h, Math.round(w / 13), c, true, 7);
  // one-storey and two-storey wall skins (shared by all four sides)
  TX.w1 = [0, 1].map(k => tex(256, 128, (g, w, h) => { g.fillStyle = k ? '#e6dcc4' : '#b89a72'; g.fillRect(0, 0, w, h); if (!k) board(g, 0, 0, w, h, '#a68660'); speck(g, w, h, 500, 0.08, 4 + k); post(g, w, h, 4); board(g, 8, 84, 240, 44, '#6e5034'); lattice(g, 18, 30, 40, 44, '#cfc6ae'); lattice(g, 80, 30, 40, 92, '#e2d8bc'); lattice(g, 140, 30, 40, 92, '#d4cab0'); lattice(g, 200, 30, 40, 44, '#b0a88e'); }));
  TX.w2 = [0, 1].map(k => tex(256, 256, (g, w, h) => { g.fillStyle = k ? '#ece2cc' : '#a88a62'; g.fillRect(0, 0, w, h); if (!k) board(g, 0, 0, w, h, '#96774f'); speck(g, w, h, 900, 0.08, 6 + k); post(g, w, h, 4); g.fillStyle = '#3e2c1e'; g.fillRect(0, 118, w, 14); lattice(g, 18, 36, 100, 56, '#d8ceb2'); lattice(g, 138, 36, 100, 56, '#c6bc9e'); g.fillStyle = '#5a4028'; g.fillRect(10, 96, 236, 6); board(g, 8, 212, 240, 44, '#5e442c'); lattice(g, 18, 156, 44, 48, '#b8ae94'); lattice(g, 80, 152, 44, 100, '#e0d6b8'); lattice(g, 136, 152, 44, 100, '#d0c6a8'); lattice(g, 198, 156, 40, 48, '#a69c82'); }));
  TX.conc = [0, 1].map(k => tex(256, 256, (g, w, h) => { g.fillStyle = k ? '#c6bca8' : '#b4a890'; g.fillRect(0, 0, w, h); speck(g, w, h, 1500, 0.1, 11 + k); for (let y = 0; y < 5; y++) for (let x = 0; x < 6; x++) { g.fillStyle = '#7e7460'; g.fillRect(x * 42 + 9, y * 50 + 13, 26, 30); g.fillStyle = hsh(x * 7 + y, k) > 0.5 ? '#40505a' : '#53626a'; g.fillRect(x * 42 + 11, y * 50 + 15, 22, 26); g.fillStyle = '#ddd4c0'; g.fillRect(x * 42 + 21, y * 50 + 15, 2, 26); } }));
  TX.modern = [0, 1].map(k => tex(256, 256, (g, w, h) => { g.fillStyle = k ? '#efe9dc' : '#e2ddd2'; g.fillRect(0, 0, w, h); speck(g, w, h, 500, 0.05, 21 + k); if (k) for (let y = 0; y < 7; y++) { g.fillStyle = '#c9c2b4'; g.fillRect(0, y * 36 + 24, w, 7); for (let x = 0; x < 7; x++) { g.fillStyle = hsh(x * 5 + y, 3) > 0.4 ? '#5a7486' : '#8aa2ae'; g.fillRect(x * 36 + 6, y * 36 + 6, 26, 18); } } else for (let y = 0; y < 2; y++) for (let x = 0; x < 3; x++) { g.fillStyle = '#6a5a4a'; g.fillRect(x * 84 + 16, y * 122 + 34, 56, 52); g.fillStyle = '#6e8896'; g.fillRect(x * 84 + 20, y * 122 + 38, 23, 44); g.fillRect(x * 84 + 45, y * 122 + 38, 23, 44); } }));
  TX.shed = tex(256, 128, (g, w, h) => { g.fillStyle = '#8c8478'; g.fillRect(0, 0, w, h); for (let i = 0; i < 64; i++) { g.fillStyle = i % 2 ? '#7c7468' : '#9a9286'; g.fillRect(i * 4, 0, 3, h); } for (let i = 0; i < 6; i++) { g.fillStyle = '#4a5254'; g.fillRect(i * 42 + 8, 30, 30, 34); g.fillStyle = '#aab0ac'; for (let k = 1; k < 3; k++) g.fillRect(i * 42 + 8 + k * 10, 30, 2, 34); g.fillRect(i * 42 + 8, 46, 30, 2); } speck(g, w, h, 900, 0.16, 9); });
  TX.dirt = tex(512, 512, (g, w, h) => { g.fillStyle = '#a88c64'; g.fillRect(0, 0, w, h); speck(g, w, h, 9000, 0.16, 31); const r = rng(8); for (let i = 0; i < 160; i++) { g.fillStyle = `rgba(${r() < 0.5 ? '120,96,66' : '196,172,132'},${0.2 * r()})`; g.beginPath(); g.ellipse(r() * w, r() * h, 10 + r() * 34, 5 + r() * 14, r() * 3, 0, 7); g.fill(); } });
  TX.stone = tex(512, 256, (g, w, h) => { g.fillStyle = '#5a5348'; g.fillRect(0, 0, w, h); const r = rng(12); for (let y = 0; y < 6; y++) { let x = -r() * 40; while (x < w) { const ww = 38 + r() * 44; g.fillStyle = shade(['#93897a', '#857b6c', '#a1978a', '#7c7466'][Math.floor(r() * 4)], (r() - 0.5) * 0.05); g.beginPath(); g.roundRect(x + 2, y * h / 6 + 2, ww - 4, h / 6 - 4, 8); g.fill(); x += ww; } } speck(g, w, h, 5000, 0.14, 13); });
  TX.pave = tex(512, 512, (g, w, h) => { g.fillStyle = '#7e7464'; g.fillRect(0, 0, w, h); const r = rng(14); for (let y = 0; y < 8; y++) for (let x = 0; x < 6; x++) { const o = (y % 2) * 42; g.fillStyle = shade('#b0a48e', (r() - 0.5) * 0.1); g.fillRect((x * 86 + o) % w + 2, y * 64 + 2, 82, 60); if ((x * 86 + o) % w + 84 > w) g.fillRect((x * 86 + o) % w - w + 2, y * 64 + 2, 82, 60); } speck(g, w, h, 6000, 0.12, 15); });
  TX.floor = tex(512, 512, (g, w, h) => { g.fillStyle = '#3e2a1a'; g.fillRect(0, 0, w, h); const r = rng(16); for (let i = 0; i < 12; i++) { let y = -r() * 200; while (y < h) { const L = 150 + r() * 160; g.fillStyle = shade('#7a5636', (r() - 0.5) * 0.08); g.fillRect(i * w / 12, y, w / 12 - 2, L - 2); y += L; } } speck(g, w, h, 5000, 0.1, 17); });
  TX.sea = tex(512, 512, (g, w, h) => { g.fillStyle = '#5d8590'; g.fillRect(0, 0, w, h); const r = rng(18); for (let i = 0; i < 900; i++) { g.fillStyle = `rgba(${r() < 0.55 ? '40,72,86' : '190,214,214'},${0.10 + 0.2 * r()})`; g.fillRect(r() * w, r() * h, 12 + r() * 50, 1.5 + r() * 2); } });
  TX.grass = tex(512, 512, (g, w, h) => { g.fillStyle = '#7d8a4a'; g.fillRect(0, 0, w, h); speck(g, w, h, 12000, 0.17, 41); const r = rng(9); for (let i = 0; i < 220; i++) { g.fillStyle = `rgba(${r() < 0.5 ? '84,104,48' : '160,156,88'},${0.22 * r()})`; g.beginPath(); g.ellipse(r() * w, r() * h, 8 + r() * 30, 6 + r() * 16, r() * 3, 0, 7); g.fill(); } });
  TX.tatami = tex(512, 256, (g, w, h) => { g.fillStyle = '#c3b078'; g.fillRect(0, 0, w, h); for (let y = 0; y < h; y += 3) { g.fillStyle = `rgba(90,76,36,${0.12 + 0.1 * hsh(y, 1)})`; g.fillRect(0, y, w, 1.4); } g.fillStyle = '#2e3a2c'; g.fillRect(0, 0, w, 12); g.fillRect(0, h - 12, w, 12); });
  TX.plaster = tex(512, 512, (g, w, h) => { g.fillStyle = '#d8ccb0'; g.fillRect(0, 0, w, h); speck(g, w, h, 7000, 0.07, 51); });
}
export const rep = (t, x, y) => { const c = t.clone(); c.wrapS = c.wrapT = THREE.RepeatWrapping; c.repeat.set(x, y); c.needsUpdate = true; return c; };

// ---------- roof shapes (unit size: 1 x 1 x 1, eaves at y = 0, ridge along x) ----------
export function roofGeo(hip = 0) { // hip = how far the ridge is pulled in from each end (0 = gable)
  const L = 0.5, W = 0.5, R = 0.5 - hip, p = [], uv = [], n = [];
  const quad = (a, b, c, d, ua, ub, uc, ud) => { for (const [q, u] of [[a, ua], [b, ub], [c, uc], [a, ua], [c, uc], [d, ud]]) { p.push(...q); uv.push(...u); } };
  quad([-L, 0, W], [L, 0, W], [R, 1, 0], [-R, 1, 0], [0, 0], [2, 0], [1 + R * 2, 1], [1 - R * 2, 1]);
  quad([L, 0, -W], [-L, 0, -W], [-R, 1, 0], [R, 1, 0], [0, 0], [2, 0], [1 + R * 2, 1], [1 - R * 2, 1]);
  const tri = (a, b, c, u) => { p.push(...a, ...b, ...c); uv.push(...u); };
  tri([L, 0, W], [L, 0, -W], [R, 1, 0], hip ? [0, 0, 1.6, 0, 0.8, 1] : [0.02, 0.02, 0.03, 0.02, 0.02, 0.03]);
  tri([-L, 0, -W], [-L, 0, W], [-R, 1, 0], hip ? [0, 0, 1.6, 0, 0.8, 1] : [0.02, 0.02, 0.03, 0.02, 0.02, 0.03]);
  quad([-L, 0, -W], [L, 0, -W], [L, 0, W], [-L, 0, W], [0.02, 0.02], [0.03, 0.02], [0.03, 0.03], [0.02, 0.03]);
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.computeVertexNormals(); void n; return g;
}
export const baseBox = () => { const g = box(1, 1, 1); g.translate(0, 0.5, 0); return g; };
const _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _s = new THREE.Vector3(), _p = new THREE.Vector3(), _Y = V(0, 1, 0), _c = new THREE.Color();

// an instanced town: list of { x, y, z, w, d, h, r (yaw), rh (roof height), kind: 0 one-storey, 1 two-storey, 2 concrete, tint, roof }
export class Town {
  constructor(list, { parent, walls = null, roofTint = ['#5c5e66', '#6c6c72', '#4e5058', '#74685c', '#5a554e'], shadow = true } = {}) {
    this.list = list; this.g = new THREE.Group(); parent.add(this.g); this.parts = [];
    const W = walls || [TX.w1[0], TX.w1[1], TX.w2[0], TX.w2[1], TX.conc[0], TX.conc[1]], groups = {};
    list.forEach((b, i) => { b.i = i; const sk = b.skin ?? (b.kind * 2 + (hsh(i, 5) > 0.5 ? 1 : 0)); (groups[sk] = groups[sk] || []).push(b); });
    const mk = (geo, m, n) => { const o = new THREE.InstancedMesh(geo, m, n); o.castShadow = o.receiveShadow = shadow; o.frustumCulled = false; this.g.add(o); return o; };
    for (const [sk, L] of Object.entries(groups)) { const o = mk(baseBox(), TM(W[sk], 0.92), L.length); this.parts.push([o, L, 'wall']); L.forEach((b, j) => o.setColorAt(j, _c.set(b.tint || shade('#ffffff', -0.16 * hsh(b.i, 7))))); }
    const gab = list.filter(b => b.kind < 2 && hsh(b.i, 8) < 0.55), hip = list.filter(b => b.kind < 2 && hsh(b.i, 8) >= 0.55), flat = list.filter(b => b.kind === 2);
    for (const [L, geo] of [[gab, roofGeo(0)], [hip, roofGeo(0.24)]]) if (L.length) { const o = mk(geo, TM(TX.roof, 0.7), L.length); this.parts.push([o, L, 'roof']); L.forEach((b, j) => o.setColorAt(j, _c.set(b.roof || shade(roofTint[Math.floor(hsh(b.i, 9) * roofTint.length)], (hsh(b.i, 10) - 0.5) * 0.08 + 0.1)))); }
    if (flat.length) { const o = mk(baseBox(), M('#a49a88', 0.95), flat.length); this.parts.push([o, flat, 'flat']); }
    this.set(() => 1);
  }
  set(f) { // f(b) -> standing fraction, 1 = whole, 0 = flattened
    for (const [o, L, part] of this.parts) { L.forEach((b, j) => { const k = f(b), conc = b.kind === 2, kk = conc ? lerp(0.45, 1, k) : lerp(0.1, 1, k), fall = 1 - k;
      _q.setFromAxisAngle(_Y, b.r + fall * (hsh(b.i, 21) - 0.5) * 0.7);
      if (part === 'wall') { _p.set(b.x, b.y - (b.sink || 0), b.z); _s.set(b.w, (b.h + (b.sink || 0)) * kk, b.d); }
      else if (part === 'roof') { _p.set(b.x + fall * (hsh(b.i, 22) - 0.5) * 3, b.y + b.h * kk - 0.02, b.z + fall * (hsh(b.i, 23) - 0.5) * 3); _s.set(b.w * 1.16 + 0.5, b.rh * lerp(0.3, 1, k), b.d * 1.2 + 0.5); }
      else { _p.set(b.x, b.y + b.h * kk, b.z); _s.set(b.w * 1.03, 0.7 * (conc ? k : 1) + 0.001, b.d * 1.03); }
      _m.compose(_p, _q, _s); o.setMatrixAt(j, _m); }); o.instanceMatrix.needsUpdate = true; }
  }
}
// scattered instances of one geometry: list of [x, y, z, sx, sy, sz, yaw, colour, tilt]
export function scatter(geo, material, list, parent, { shadow = true, clip = false } = {}) { const o = new THREE.InstancedMesh(geo, material, list.length), e = new THREE.Euler(); o.castShadow = o.receiveShadow = shadow; o.frustumCulled = false;
  list.forEach(([x, y, z, a, b, c, r = 0, col = null, tl = 0], i) => { _p.set(x, y, z); _q.setFromEuler(e.set(tl, r, tl * 0.7)); _s.set(a, b, c); o.setMatrixAt(i, _m.compose(_p, _q, _s)); o.setColorAt(i, _c.set(col || '#ffffff')); }); parent.add(o); void clip; return o; }

// ---------- detailed houses for the foreground ----------
// front faces +z; origin at ground level in the middle of the front wall; w wide, d deep
export function house({ w = 6, d = 7, floors = 2, wall = '#e2d6bc', wood = '#5a4028', roof = '#5e6068', shop = null, seed = 1, noren = '#2c3a5e', goods = true } = {}) {
  const G = new THREE.Group(), H1 = 2.7, H2 = 2.35, wm = M(wood, 0.9), dk = M(shade(wood, -0.08), 0.9), paper = M('#eadfc2', 0.95), wl = TM(rep(TX.plaster, w / 4, 1), 0.95, { color: wall });
  at(mesh(box(w, 0.3, d), M('#8b8272', 0.95)), 0, 0.15, -d / 2, G);                               // stone sill
  const body = (y, h, ww, dd, zf) => { at(mesh(box(ww, h, dd), wl), 0, y + h / 2, zf - dd / 2, G); for (const s of [-1, 1]) at(mesh(box(0.16, h, 0.16), wm), s * (ww / 2 - 0.04), y + h / 2, zf, G); };
  body(0.3, H1 - 0.3, w - 0.3, d - 0.4, -0.2); const n = Math.max(2, Math.round((w - 0.6) / 1.5)), pw = (w - 0.6) / n;
  // ground floor: sliding lattice doors or an open shop front
  for (let i = 0; i < n; i++) { const x = -(w - 0.6) / 2 + (i + 0.5) * pw; const door = shop ? true : i === Math.floor(n / 2) || hsh(seed, i) > 0.6; const y0 = door ? 0.34 : 1.0, y1 = 2.25;
    at(mesh(box(pw - 0.1, y1 - y0, 0.05), paper), x, (y0 + y1) / 2, -0.17, G); const bars = Math.round((pw - 0.1) / 0.17); for (let b = 0; b <= bars; b++) at(mesh(box(0.03, y1 - y0, 0.05), wm, { cast: false }), x - (pw - 0.1) / 2 + b * (pw - 0.1) / bars, (y0 + y1) / 2, -0.125, G);
    for (const yy of [y0, (y0 + y1) / 2, y1]) at(mesh(box(pw - 0.04, 0.06, 0.07), wm, { cast: false }), x, yy, -0.12, G); if (!door) at(mesh(box(pw - 0.1, 0.64, 0.06), dk), x, 0.66, -0.15, G); }
  // the pent roof over the ground floor
  if (floors > 1) { const p = at(mesh(box(w + 0.5, 0.07, 1.25), TM(rep(TX.roof, w / 2.2, 0.6), 0.7, { color: shade(roof, 0.12) })), 0, H1 + 0.02, 0.3, G); p.rotation.x = 0.3; for (let i = 0; i <= n; i++) at(mesh(box(0.08, 0.1, 0.8), wm), -(w - 0.6) / 2 + i * pw, H1 - 0.2, 0.2, G);
    body(H1, H2, w - 0.7, d - 1.4, -0.7); const m2 = Math.max(2, n - 1), qw = (w - 1.2) / m2; for (let i = 0; i < m2; i++) { const x = -(w - 1.2) / 2 + (i + 0.5) * qw; at(mesh(box(qw - 0.1, 1.15, 0.05), paper), x, H1 + 1.3, -0.67, G); for (let b = 0; b <= 6; b++) at(mesh(box(0.028, 1.15, 0.05), wm, { cast: false }), x - (qw - 0.1) / 2 + b * (qw - 0.1) / 6, H1 + 1.3, -0.625, G); for (const yy of [0.72, 1.3, 1.88]) at(mesh(box(qw - 0.04, 0.055, 0.07), wm, { cast: false }), x, H1 + yy, -0.62, G); }
    at(mesh(box(w - 0.8, 0.07, 0.07), wm), 0, H1 + 0.98, -0.42, G); for (let i = 0; i <= 12; i++) at(mesh(box(0.035, 0.4, 0.035), wm, { cast: false }), -(w - 0.9) / 2 + i * (w - 0.9) / 12, H1 + 0.76, -0.42, G); }
  // main roof
  const top = floors > 1 ? H1 + H2 : H1, rd = floors > 1 ? d - 1.4 : d - 0.4, zf = floors > 1 ? -0.7 : -0.2; const rf = at(mesh(roofGeo(hsh(seed, 3) > 0.5 ? 0.2 : 0), TM(rep(TX.roof, w / 3, 1.6), 0.7, { color: shade(roof, 0.12) })), 0, top - 0.02, zf - rd / 2, G); const rh = 1.5 + w * 0.08; rf.scale.set(w + 0.6, rh, rd + 1.3); const rl = hsh(seed, 3) > 0.5 ? 0.6 : 1; at(mesh(box((w + 0.6) * rl, 0.22, 0.26), M(shade(roof, -0.02), 0.7)), 0, top + rh + 0.03, zf - rd / 2, G);
  at(mesh(box(w + 0.58, 0.09, 0.05), wm), 0, top - 0.06, zf + 0.6, G);
  if (shop) { // noren curtain, a vertical signboard, crates
    const nr = tex(256, 80, (g, a, b) => { g.fillStyle = noren; g.fillRect(0, 0, a, b); g.fillStyle = 'rgba(0,0,0,0.35)'; for (let i = 1; i < 5; i++) g.fillRect(i * a / 5, 12, 2, b); g.fillStyle = '#efe6d2'; g.font = `700 52px ${JP}`; g.textAlign = 'center'; [...shop].forEach((ch, i) => g.fillText(ch, a / 2 + (i - (shop.length - 1) / 2) * 62, 60)); });
    at(mesh(box(w * 0.62, 0.55, 0.03), TM(nr, 0.95)), 0, 2.0, -0.04, G); const sg = tex(80, 240, (g, a, b) => { planks(g, 0, 0, a, b, 5, '#c8a26a', true, seed); g.strokeStyle = '#3a2616'; g.lineWidth = 6; g.strokeRect(3, 3, a - 6, b - 6); g.fillStyle = '#1e140c'; g.font = `700 56px ${JP}`; g.textAlign = 'center'; [...shop].forEach((ch, i) => g.fillText(ch, a / 2, 78 + i * (150 / Math.max(1, shop.length - 1 || 1)))); });
    at(mesh(box(0.5, 1.5, 0.08), TM(sg, 0.9)), w / 2 - 0.55, 1.55, 0.02, G);
    if (goods) for (let i = 0; i < 3; i++) { const c = at(mesh(box(0.6, 0.36, 0.45), wm), -w / 2 + 0.6 + i * 0.68, 0.18, 0.42, G); at(mesh(ico(0.12, 1), F(['#b0562e', '#8a9a44', '#d8b060'][i])), 0, 0.24, 0, c); at(mesh(ico(0.11, 1), F(['#b86a3a', '#7a8a3c', '#caa04c'][i])), 0.16, 0.22, 0.05, c); at(mesh(ico(0.11, 1), F(['#a84a2a', '#93a34c', '#e0ba6c'][i])), -0.17, 0.22, -0.04, c); } }
  return G;
}
// a wooden utility pole with crossarms and insulators; wires are strung with `wire`
export const POLE_H = 7.2;
export function pole(parent, x, z, y = 0, yaw = 0) { const G = at(new THREE.Group(), x, y, z, parent); G.rotation.y = yaw; const w = M('#5e4a36', 0.95); at(mesh(cyl(0.1, 0.15, POLE_H, 8), w), 0, POLE_H / 2, 0, G); for (const h of [0.35, 0.95]) { at(mesh(box(1.7, 0.1, 0.1), w), 0, POLE_H - h, 0.12, G); for (const s of [-0.75, -0.35, 0.35, 0.75]) at(mesh(cyl(0.035, 0.05, 0.14, 6), M('#e8e4d8', 0.4), { cast: false }), s, POLE_H - h + 0.12, 0.12, G); } const lamp = at(mesh(cyl(0.05, 0.2, 0.14, 10), M('#3a4038', 0.6)), 0.62, POLE_H - 2.35, 0.12, G); at(mesh(box(0.6, 0.05, 0.05), w), 0.32, POLE_H - 2.27, 0.12, G); void lamp; return G; }
export function wires(parent, pts, sag = 0.5) { const p = []; for (let k = 0; k < pts.length - 1; k++) for (const [o, h] of [[-0.75, 0.21], [-0.35, 0.21], [0.35, 0.21], [0.75, 0.21], [0.55, 0.81]]) { const a = pts[k], b = pts[k + 1], dx = b.x - a.x, dz = b.z - a.z, L = Math.hypot(dx, dz), nx = dz / L, nz = -dx / L; for (let i = 0; i < 10; i++) for (const u of [i / 10, (i + 1) / 10]) p.push(a.x + dx * u + nx * o, lerp(a.y, b.y, u) + POLE_H - h - sag * 4 * u * (1 - u), a.z + dz * u + nz * o + 0.0); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); const l = new THREE.LineSegments(g, new THREE.LineBasicMaterial({ color: '#2a2620', transparent: true, opacity: 0.75 })); l.userData.noAO = true; parent.add(l); return l; }
// trees: rounded broadleaf, a layered Japanese pine
export function tree(parent, x, z, y = 0, s = 1, c = '#5f7a3a', seed = 1) { const G = at(new THREE.Group(), x, y, z, parent); G.scale.setScalar(s); at(mesh(cyl(0.12, 0.2, 2.2, 7), F('#5a4632')), 0, 1.1, 0, G); for (let i = 0; i < 6; i++) { const a = i * 1.05 + hsh(seed, i), r = i ? 0.75 : 0; const b = at(mesh(ico(0.85 + 0.35 * hsh(seed, i + 9), 1), F(shade(c, (hsh(seed, i + 3) - 0.5) * 0.09))), Math.cos(a) * r, 2.6 + 0.8 * hsh(seed, i + 5) + (i ? 0 : 0.6), Math.sin(a) * r, G); b.rotation.set(a, i, 0); } return G; }
export function pine(parent, x, z, y = 0, s = 1, seed = 1) { const G = at(new THREE.Group(), x, y, z, parent); G.scale.setScalar(s); const lean = (hsh(seed, 1) - 0.5) * 0.5; let px = 0; for (let i = 0; i < 4; i++) { const seg = at(mesh(cyl(0.11 - i * 0.02, 0.14 - i * 0.02, 1.15, 7), F('#4e3a2a')), px + lean * 0.35, 0.55 + i * 1.05, 0, G); seg.rotation.z = -lean * 0.7; px += lean * 0.7; const cl = at(mesh(ico(1, 1), F(shade('#40562e', (hsh(seed, i + 2) - 0.5) * 0.08))), px + (i % 2 ? 0.7 : -0.7) * (1 - i * 0.18), 1.7 + i * 0.85, (hsh(seed, i + 7) - 0.5) * 0.7, G); cl.scale.set(1.25 - i * 0.2, 0.34, 1.0 - i * 0.14); cl.rotation.y = i; } return G; }
// a hill range as a faceted ridge strip: f(u) gives the height along its length
export function ridge(parent, { x0, x1, z, depth = 300, h = 200, n = 60, rows = 5, c = '#6b7d5c', seed = 1, y = 0, base = -5 }) { const p = [], col = [], idx = [], C = new THREE.Color(c), r = rng(seed); const H = u => { let v = 0, a = 1, f = 3.1; for (let k = 0; k < 4; k++) { v += a * (0.5 + 0.5 * Math.sin(u * f * 6.283 + seed * 1.7 + k * 2.3)); a *= 0.5; f *= 2.1; } return v / 1.875; };
  for (let j = 0; j <= rows; j++) for (let i = 0; i <= n; i++) { const u = i / n, k = j / rows, prof = Math.sin(k * Math.PI); p.push(lerp(x0, x1, u) + (r() - 0.5) * (x1 - x0) / n * 0.7, base + (h * (0.35 + 0.65 * H(u)) * prof + (r() - 0.5) * h * 0.07) * (j && j < rows ? 1 : 0), z + depth / 2 - depth * k + (r() - 0.5) * depth / rows * 0.4); const q = C.clone().offsetHSL((r() - 0.5) * 0.02, 0, (r() - 0.5) * 0.05); col.push(q.r, q.g, q.b); }
  for (let j = 0; j < rows; j++) for (let i = 0; i < n; i++) { const a = j * (n + 1) + i, b = a + 1, d = a + n + 1, e = d + 1; idx.push(a, b, e, a, e, d); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); g.setIndex(idx); const f = g.toNonIndexed(); f.computeVertexNormals(); const m = new THREE.Mesh(f, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 1, flatShading: true })); m.position.y = y; m.receiveShadow = true; m.frustumCulled = false; parent.add(m); return m; }
export function sign(parent, text, x, y, z, { w = 0.6, h = 1.8, yaw = 0, bg = '#d8c8a4', fg = '#1e140c', size = 0.62, vert = true, rot = 0 } = {}) { const W = Math.round(120 * w / Math.max(w, h) * 4), HH = Math.round(120 * h / Math.max(w, h) * 4); const t = tex(W, HH, (g, a, b) => { g.fillStyle = bg; g.fillRect(0, 0, a, b); speck(g, a, b, 400, 0.12, 3); g.strokeStyle = fg; g.lineWidth = 5; g.strokeRect(6, 6, a - 12, b - 12); g.fillStyle = fg; const ch = [...text], fs = vert ? Math.min(a * 0.72, b / ch.length * 0.8) : Math.min(b * 0.66, a / ch.length * 0.86); g.font = `700 ${fs}px ${JP}`; g.textAlign = 'center'; g.textBaseline = 'middle'; ch.forEach((c2, i) => vert ? g.fillText(c2, a / 2, b * (i + 0.5) / ch.length * 0.92 + b * 0.05) : g.fillText(c2, a * (i + 0.5) / ch.length * 0.92 + a * 0.04, b / 2)); }); void size; const m = at(mesh(box(w, h, 0.06), [M('#4a3524'), M('#4a3524'), M('#4a3524'), M('#4a3524'), TM(t, 0.85), M('#4a3524')]), x, y, z, parent); m.rotation.set(0, yaw, rot); return m; }
export { THREE, mat, mesh, box, rbox, cyl, ico, at, shade, rng, V, clamp, lerp, mergeGeometries };
