// Farm rabbits by the hundred. Each part of a rabbit (rump, chest, head, ears, legs ...) is one instanced mesh, so a whole flock costs a dozen draw calls.
// A hop is a cycle of its own: the hind legs push, the body arches over, the front feet land first. Flocks are worked out once, the same way every time, as
// two small discs per rabbit that are never allowed to overlap each other, people's legs, wheels or cages; the shots then read positions back by time.
import { THREE, mergeGeometries, clamp, lerp, rng, ease } from './engine.js';
import { hsh } from './kit.js';
// a box with its edges cut off and the faces' normals kept at the corners: it shades like a rounded box for a third of the triangles
const cbox = (w, h, d, r) => { const a = [w / 2, h / 2, d / 2], ps = [], ns = [], ix = [], id = {}; r = Math.min(r, Math.min(...a) * 0.98); for (const sx of [-1, 1]) for (const sy of [-1, 1]) for (const sz of [-1, 1]) for (let f = 0; f < 3; f++) { const s = [sx, sy, sz]; id[sx + ',' + sy + ',' + sz + ',' + f] = ps.length / 3; ps.push(...[0, 1, 2].map(k => s[k] * (a[k] - (k === f ? 0 : r)))); ns.push(...[0, 1, 2].map(k => k === f ? s[k] : 0)); }
  const P = i => new THREE.Vector3(ps[i * 3], ps[i * 3 + 1], ps[i * 3 + 2]), tri = (i, j, k) => { const A = P(i), b = P(j), c = P(k), n = b.clone().sub(A).cross(c.clone().sub(A)); ix.push(...(n.dot(A.add(b).add(c)) > 0 ? [i, j, k] : [i, k, j])); }, I = (s, f) => id[s.join(',') + ',' + f];
  for (let f = 0; f < 3; f++) { const [u, v] = [0, 1, 2].filter(k => k !== f); for (const q of [-1, 1]) { const c = (x, y) => { const s = [0, 0, 0]; s[f] = q; s[u] = x; s[v] = y; return I(s, f); }; tri(c(-1, -1), c(1, -1), c(1, 1)); tri(c(-1, -1), c(1, 1), c(-1, 1)); }
    for (const x of [-1, 1]) for (const y of [-1, 1]) { const c = (z, k) => { const s = [0, 0, 0]; s[f] = z; s[u] = x; s[v] = y; return I(s, k); }; tri(c(-1, u), c(1, u), c(1, v)); tri(c(-1, u), c(1, v), c(-1, v)); } }
  for (const sx of [-1, 1]) for (const sy of [-1, 1]) for (const sz of [-1, 1]) tri(I([sx, sy, sz], 0), I([sx, sy, sz], 1), I([sx, sy, sz], 2));
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(ps, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(ns, 3)); g.setIndex(ix); return g; };
const B = (w, h, d, r, x, y, z, rx = 0, ry = 0, rz = 0) => { const g = cbox(w, h, d, r); g.rotateX(rx); g.rotateY(ry); g.rotateZ(rz); g.translate(x, y, z); return g; };
const J = L => mergeGeometries(L);
const PARTS = () => ({
  rump: [1, J([B(0.2, 0.19, 0.25, 0.07, 0, 0.005, -0.085), B(0.16, 0.1, 0.24, 0.045, 0, 0.07, -0.05), B(0.07, 0.15, 0.17, 0.034, 0.092, -0.03, -0.085), B(0.07, 0.15, 0.17, 0.034, -0.092, -0.03, -0.085)]), 'a'],
  chest: [1, J([B(0.165, 0.165, 0.2, 0.055, 0, -0.004, 0.085), B(0.12, 0.12, 0.12, 0.04, 0, 0.045, 0.145, -0.5)]), 'b'],
  tail: [1, B(0.078, 0.078, 0.07, 0.03, 0, 0.05, -0.222), 't'],
  head: [1, J([B(0.136, 0.13, 0.165, 0.045, 0, 0.035, 0.045), B(0.1, 0.06, 0.06, 0.024, 0, 0.084, 0.02)]), 'h'],
  muz: [1, J([B(0.098, 0.074, 0.075, 0.028, 0, 0.012, 0.128), B(0.03, 0.1, 0.012, 0.005, 0, 0.066, 0.122, -0.18)]), 'm'],
  eye: [1, J([B(0.016, 0.038, 0.038, 0.007, 0.066, 0.052, 0.07), B(0.016, 0.038, 0.038, 0.007, -0.066, 0.052, 0.07)]), 'e'],
  gl: [1, J([B(0.005, 0.012, 0.012, 0.002, 0.075, 0.06, 0.077), B(0.005, 0.012, 0.012, 0.002, -0.075, 0.06, 0.077)]), '#ffffff'],
  nose: [1, J([B(0.03, 0.018, 0.012, 0.005, 0, 0.034, 0.166)]), 'n'],
  wh: [1, J([-1, 1].flatMap(s => [0, 1].map(i => B(0.085, 0.0022, 0.0022, 0.001, s * 0.082, 0.014 + 0.014 * i, 0.145, 0, s * 0.35, s * (0.16 * i - 0.06))))), '#f4f0e8'],
  ear: [2, J([B(0.05, 0.19, 0.026, 0.011, 0, 0.095, 0), B(0.036, 0.04, 0.022, 0.01, 0, 0.195, 0)]), 'r'],
  ein: [2, B(0.028, 0.15, 0.006, 0.002, 0, 0.098, 0.0142), 'i'],
  fore: [2, J([B(0.05, 0.1, 0.054, 0.018, 0, -0.045, 0), B(0.054, 0.034, 0.08, 0.014, 0, -0.09, 0.014)]), 'f'],
  hind: [2, J([B(0.052, 0.09, 0.07, 0.018, 0, -0.02, -0.02), B(0.056, 0.044, 0.175, 0.018, 0, -0.0615, 0.045)]), 'p'],
});
// coats of farm rabbits: rump, chest, head, ears, blaze, feet, tail, eye
const COATS = [
  ['#f4f0e8', '#f4f0e8', '#f4f0e8', '#efe6dc', '#fbf8f2', '#f4f0e8', '#ffffff', '#a8404c', '#e8a8a4'], ['#8e9098', '#9a9ca4', '#8e9098', '#7c7e88', '#c8c8cc', '#a8a8b0', '#f0eee8', '#17130f', '#c89a98'],
  ['#2c282c', '#f6f2ea', '#2c282c', '#242024', '#f8f4ec', '#f4f0e8', '#f6f2ea', '#0e0c0c', '#9a6a6c'], ['#c8925a', '#d8a872', '#c8925a', '#b47e48', '#f2dcb8', '#e4c294', '#fbf4e4', '#17130f', '#e0a898'],
  ['#7a4e34', '#f4ece0', '#7a4e34', '#6a4028', '#f6efe4', '#f2e8da', '#f6f0e6', '#17130f', '#c08a80'], ['#e8d4b0', '#efdfc0', '#e8d4b0', '#dcc49a', '#faf0dc', '#f0e0c4', '#fffaf0', '#17130f', '#e8b4a8'],
  ['#f6f2ea', '#f6f2ea', '#f6f2ea', '#2e2a2e', '#3a3438', '#f4f0e8', '#2e2a2e', '#17130f', '#8a6a6c'], ['#b8b4b0', '#f2eee6', '#b8b4b0', '#a09c98', '#f6f2ea', '#eeeae2', '#f6f2ea', '#17130f', '#d0a8a4'],
  ['#a86a3c', '#b87c4c', '#a86a3c', '#8e5630', '#e0bc90', '#c89264', '#f4e8d4', '#17130f', '#cc9484'],
];
const WILD = ['#85694a', '#92765a', '#7e6246', '#6e543a', '#c0a888', '#9a8060', '#f2ece0', '#120e0a', '#b88a78'];
const KEY = { a: 0, b: 1, h: 2, r: 3, m: 4, f: 5, p: 5, t: 6, e: 7, i: 8, n: 8 };
export function rabbitPool(scene, N = 420) {
  const P = PARTS(), R = {}, cache = {}, col = c => cache[c] || (cache[c] = new THREE.Color(c)), root = new THREE.Group(); root.name = 'rabbits'; scene.add(root);
  for (const k in P) { const [n, g, c] = P[k], m = new THREE.MeshStandardMaterial({ color: '#ffffff', roughness: k === 'eye' ? 0.25 : 0.92 }), o = new THREE.InstancedMesh(g, m, N * n); o.frustumCulled = false; o.userData.noClip = true; const sm = k === 'eye' || k === 'gl' || k === 'nose' || k === 'wh' || k === 'ein'; o.castShadow = !sm; o.receiveShadow = !sm; o.setColorAt(0, col('#fff')); root.add(o); R[k] = { o, n, c }; }
  const m0 = new THREE.Matrix4(), mb = new THREE.Matrix4(), mh = new THREE.Matrix4(), ml = new THREE.Matrix4(), mt = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), p = new THREE.Vector3(), s = new THREE.Vector3();
  const mk = (M_, x, y, z, rx, ry, rz, sx = 1, sy = sx, sz = sx, ord = 'XYZ') => M_.compose(p.set(x, y, z), q.setFromEuler(e.set(rx, ry, rz, ord)), s.set(sx, sy, sz));
  const pool = { n: 0, N, root, list: [],
    begin() { pool.n = 0; pool.list.length = 0; },
    // f: place in the hop (0 to 1), k: 0 sitting, 1 running; rear: 0 to 1 up on the hind legs; fly: extra height; look: head turn; wild: a brown wild rabbit
    add(x, y, z, yaw, { f = 0, k = 0, rear = 0, fly = 0, sc = 1, id = 0, t = 0, look = 0, nod = 0, tilt = 0, wild = false, coat = null, big = 1, alert = 0 } = {}) {
      const i = pool.n; if (i >= N) return; pool.n++; pool.list.push([x, y + fly, z, yaw, sc, rear, id]);
      f = ((f % 1) + 1) % 1; const C = wild ? WILD : COATS[coat === null ? Math.floor(hsh(id, 31) * COATS.length) % COATS.length : coat], fl = f > 0.3, u = fl ? (f - 0.3) / 0.7 : f / 0.3;
      const lift = k * (fl ? (0.1 + 0.05 * big) * Math.sin(Math.PI * u) : -0.012 * Math.sin(Math.PI * u)), pit = k * (fl ? -0.34 : 0.34) * Math.cos(Math.PI * u);
      const br = 0.5 + 0.5 * Math.sin(t * 3.1 + id * 1.7), tw = Math.max(0, Math.sin(t * 1.7 + id * 2.3) - 0.75) * 4, sit0 = (1 - k) * (1 - rear);
      const pitch = lerp(-0.16 * sit0 + pit, -1.12 + 0.06 * Math.sin(t * 5 + id), rear), h = fl ? lerp(1.15, -0.95, ease(u)) : lerp(-0.95, 1.15, ease(u)), fo = fl ? lerp(0.75, -1.05, ease(u)) : lerp(-1.05, 0.75, ease(u));
      mk(m0, x, y + fly, z, 0, yaw, 0, sc);
      // the body turns about its haunches, so a rabbit that sits up keeps its hind feet on the ground
      const px = -0.05, pz = -0.1, by = 0.15 + lift + 0.05 * rear + 0.003 * br * sit0; mk(mt, 0, by + px, pz, pitch, 0, tilt); mb.multiplyMatrices(m0, mt); mk(mt, 0, -px, -pz, 0, 0, 0); mb.multiply(mt);
      const set = (k_, j, M_) => { const r = R[k_]; r.o.setMatrixAt(i * r.n + j, M_); r.o.setColorAt(i * r.n + j, col(r.c[0] === '#' ? r.c : C[KEY[r.c]])); };
      set('rump', 0, mb); set('chest', 0, mb); set('tail', 0, mb);
      const munch = (1 - k) * 0.02 * Math.sin(t * 11 + id), hx = -pitch * lerp(0.75, 0.62, rear) + nod + 0.05 * Math.sin(t * 1.3 + id) * (1 - k) - 0.12 * k - 0.1 * alert + munch;
      mk(mt, 0, 0.062 + 0.012 * alert, 0.185, hx, look + (1 - k) * 0.18 * Math.sin(t * 0.7 + id * 3.1), 0, 1, 1, 1, 'YXZ'); mh.multiplyMatrices(mb, mt);
      for (const k_ of ['head', 'muz', 'eye', 'gl', 'nose', 'wh']) set(k_, 0, mh);
      for (const j of [0, 1]) { const sd = j ? 1 : -1, eb = lerp(-0.28, -1.0 - 0.22 * Math.sin(2 * Math.PI * f), k * 0.85) * (1 - alert) + 0.06 * alert + (j ? tw * 0.16 : 0); mk(mt, sd * 0.035, 0.09, 0.0, eb, sd * 0.28 * (1 - alert), -sd * (0.13 + 0.06 * (1 - k) + (j ? 0 : tw * 0.1)), 1, 1, 1, 'XZY'); ml.multiplyMatrices(mh, mt); set('ear', j, ml); set('ein', j, ml); }
      for (const j of [0, 1]) { const sd = j ? 1 : -1, off = j ? 0.03 : -0.03;
        // front feet: planted when it sits, reaching when it leaps, paddling when it is up on its hind legs
        const stretch = 1 + sit0 * 0.38; mk(mt, sd * 0.05, -0.048, 0.125, lerp(-pitch * (1 - k) + (fo + off) * k, -1.05 + 0.35 * Math.sin(t * 9 + id + j * 2.4), rear), 0, 0, 1, lerp(stretch, 1.1, rear), 1); ml.multiplyMatrices(mb, mt); set('fore', j, ml);
        mk(mt, sd * 0.094, -0.066, -0.1, -pitch * (1 - k) + (h + off) * k, 0, 0); ml.multiplyMatrices(mb, mt); set('hind', j, ml); } },
    end() { root.visible = pool.n > 0; for (const k in R) { const r = R[k]; r.o.count = pool.n * r.n; r.o.instanceMatrix.needsUpdate = true; r.o.instanceColor.needsUpdate = true; } } };
  root.visible = false; return pool;
}
// ---------- a flock, worked out step by step ----------
// start(i, r) -> [x, z, yaw]; want(i, x, z, t, st) -> wished velocity [vx, vz]; obs(t) -> discs [x, z, r] and boxes [x0, x1, z0, z1] (4 numbers)
const gauss = (A, n, N, w) => { const o = new Float32Array(A.length), K = []; let s = 0; for (let j = -w; j <= w; j++) { const g = Math.exp(-2 * (j / w) ** 2); K.push(g); s += g; } for (let i = 0; i < n; i++) for (let k = 0; k < N; k++) { let v = 0; for (let j = -w; j <= w; j++) v += K[j + w] * A[clamp(k + j, 0, N - 1) * n + i]; o[k * n + i] = v / s; } return o; };
export function flock({ n, seed = 1, T, start, want, obs = () => [], R = 0.118, dt = 1 / 30, it = 5, smooth = 4, warm = 0, size = [0.86, 1.1], push = 1, face = null }) {
  const N = Math.ceil((T + warm) / dt) + 1, r = rng(seed), X = new Float32Array(n), Z = new Float32Array(n), Y = new Float32Array(n), VX = new Float32Array(n), VZ = new Float32Array(n), S = new Float32Array(n), A = new Float32Array(n * N), D = new Float32Array(n * N), YW = new Float32Array(n * N), st = { r, n, X, Z, VX, VZ };
  for (let i = 0; i < n; i++) { const [x, z, y = 0] = start(i, r, st); X[i] = x; Z[i] = z; Y[i] = y; S[i] = lerp(size[0], size[1], hsh(i, 77 + seed)); }
  const YS = Float32Array.from(Y);
  const H = 0.155, cs = 0.66, solve = (t, iters) => { const O = obs(t); for (let q = 0; q < iters; q++) { const G = new Map(), kx = i => Math.floor(X[i] / cs), kz = i => Math.floor(Z[i] / cs); for (let i = 0; i < n; i++) { const k = kx(i) * 4096 + kz(i); const g = G.get(k); if (g) g.push(i); else G.set(k, [i]); }
      for (let i = 0; i < n; i++) { const a = kx(i), b = kz(i), sa = Math.sin(Y[i]), ca = Math.cos(Y[i]), ra = R * S[i], ha = H * S[i]; for (let u = -1; u <= 1; u++) for (let v = -1; v <= 1; v++) { const g = G.get((a + u) * 4096 + b + v); if (!g) continue; for (const j of g) { if (j <= i) continue; const sb = Math.sin(Y[j]), cb = Math.cos(Y[j]), rb = R * S[j], hb = H * S[j]; for (const p of [1, -1]) for (const w of [1, -1]) { let dx = X[j] + sb * hb * w - X[i] - sa * ha * p, dz = Z[j] + cb * hb * w - Z[i] - ca * ha * p, d = Math.hypot(dx, dz), m = ra + rb - d; if (m > 0) { if (d < 1e-4) { dx = 1e-3 * (i % 3 - 1); dz = 1e-3; d = Math.hypot(dx, dz); } m *= 0.5 * push; X[i] -= dx / d * m; Z[i] -= dz / d * m; X[j] += dx / d * m; Z[j] += dz / d * m; } } } }
        for (const o of O) for (const p of [1, -1]) { const x = X[i] + sa * ha * p, z = Z[i] + ca * ha * p; if (o.length === 3) { const dx = x - o[0], dz = z - o[1], d = Math.hypot(dx, dz) || 1e-4, m = o[2] + ra - d; if (m > 0) { X[i] += dx / d * m; Z[i] += dz / d * m; } } else { const [x0, x1, z0, z1] = o, x_ = x - clamp(x, x0, x1), z_ = z - clamp(z, z0, z1), d = Math.hypot(x_, z_); if (d > 1e-6) { const m = ra - d; if (m > 0) { X[i] += x_ / d * m; Z[i] += z_ / d * m; } } else { const e = [x - x0, x1 - x, z - z0, z1 - z], w = e.indexOf(Math.min(...e)); if (w === 0) X[i] -= e[0] + ra; else if (w === 1) X[i] += e[1] + ra; else if (w === 2) Z[i] -= e[2] + ra; else Z[i] += e[3] + ra; } } } } } };
  solve(-warm, 30);
  const PX = new Float32Array(n), PZ = new Float32Array(n);
  for (let k = 0; k < N; k++) { const t = k * dt - warm; for (let i = 0; i < n; i++) { A[k * n + i] = X[i]; D[k * n + i] = Z[i]; YW[k * n + i] = Y[i]; PX[i] = X[i]; PZ[i] = Z[i]; }
    for (let i = 0; i < n; i++) { const [wx, wz] = want(i, X[i], Z[i], t, st), a = Math.min(1, dt * 7); VX[i] += (wx - VX[i]) * a; VZ[i] += (wz - VZ[i]) * a; X[i] += VX[i] * dt; Z[i] += VZ[i] * dt; }
    solve(t + dt, it);
    for (let i = 0; i < n; i++) { const vx = (X[i] - PX[i]) / dt, vz = (Z[i] - PZ[i]) / dt; VX[i] = lerp(VX[i], clamp(vx, -7, 7), 0.5); VZ[i] = lerp(VZ[i], clamp(vz, -7, 7), 0.5); const v = Math.hypot(VX[i], VZ[i]), go = clamp((v - 0.45) / 0.5); let w = null; if (go > 0) w = Math.atan2(VX[i], VZ[i]); else if (face) w = face(i, X[i], Z[i], t, st); if (w !== null && w !== undefined) { let d = w - Y[i]; d = Math.atan2(Math.sin(d), Math.cos(d)); const m = (go > 0 ? Math.min(9, 1 + 4 * v) * (0.3 + 0.7 * go) : 2.6) * dt; Y[i] += clamp(d * (go > 0 ? 1 : 0.16), -m, m); } } }
  // smooth the paths, then read headings and hops off the smoothed paths
  const sx = gauss(A, n, N, smooth), sz = gauss(D, n, N, smooth), F = new Float32Array(n * N), K = new Float32Array(n * N), cy = new Float32Array(n * N), sy = new Float32Array(n * N);
  for (let i = 0; i < n; i++) { let ph = hsh(i, 5 + seed), yw = YS[i]; for (let k = 0; k < N; k++) { const a = Math.max(0, k - 1), b = Math.min(N - 1, k + 1), dx = (sx[b * n + i] - sx[a * n + i]) / ((b - a) * dt), dz = (sz[b * n + i] - sz[a * n + i]) / ((b - a) * dt), v = Math.hypot(dx, dz); yw = YW[k * n + i]; cy[k * n + i] = Math.cos(yw); sy[k * n + i] = Math.sin(yw); ph += v * dt / lerp(0.34, 0.95, clamp(v / 4.5)); F[k * n + i] = ph; K[k * n + i] = ease(clamp((v - 0.12) / 0.7)); } }
  const cs_ = gauss(cy, n, N, 3), sn_ = gauss(sy, n, N, 3), Ks = gauss(K, n, N, 3);
  return { n, S, N, dt, warm, at(i, t) { const q = clamp((t + warm) / dt, 0, N - 1.001), k = Math.floor(q), u = q - k, a = k * n + i, b = a + n; const w = Math.atan2(lerp(sn_[a], sn_[b], u), lerp(cs_[a], cs_[b], u)), o = 0.05 * S[i]; return [lerp(sx[a], sx[b], u) - Math.sin(w) * o, lerp(sz[a], sz[b], u) - Math.cos(w) * o, w, lerp(F[a], F[b], u), lerp(Ks[a], Ks[b], u)]; } };
}
