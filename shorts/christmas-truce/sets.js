// Sets for "The Christmas Truce" Short (Flanders, December 1914). One battlefield: two front-line trenches 30 m apart,
// running along x, with no man's land between them.
//   British front trench at z = BZ (it faces -z, towards the Germans); German front trench at z = GZ (it faces +z).
//   Each trench: a duckboard floor, a fire-step along the front wall, plank-revetted walls, a sandbag parapet in front
//   and a lower parados behind, and a short ladder at the fire-step. Barbed wire on stakes on both sides of no man's land,
//   with a gap in the middle. Craters, shattered trees, ruined farms, poplar stumps on the horizon.
import { THREE, rng, V, mat, mesh, box, cyl, at, mergeGeometries, shade } from './engine.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';

export const BZ = 15, GZ = -15, TW = 0.75;          // trench centre lines and half width (inside the walls)
export const FLOOR = -1.4, DUCK = -1.34, STEP = -0.9; // trench floor, top of the duckboards, top of the fire-step
export const PAR_H = 0.45, PAR_D = 0.8, GAP_H = 0.15;  // parapet height and depth; in the gap at a ladder it is one bag high
export const GLADS = [-0.8, -6.2, 4.8], BLADS = [0.6, -5.4, 5.6];   // x of the ladders (the first of each is the heroes')
export const GLAD = GLADS[0], BLAD = BLADS[0];
export const XL = 170;                                  // the lines run from -XL to XL
const sm = (c, rough = 0.85, extra = {}) => mat(c, { rough, flat: false, ...extra });
const fl = (c, rough = 0.9) => mat(c, { rough, flat: true });
const glow = (c, ei = 1.5) => mat(c, { emissive: c, ei, flat: false });
const sstep = (a, b, x) => { const k = Math.min(1, Math.max(0, (x - a) / (b - a))); return k * k * (3 - 2 * k); };
const RB = (w, h, d, r = 0.04) => new RoundedBoxGeometry(w, h, d, 1, r);

// the front wall of each trench (the side facing the enemy) and the outer edge of its parapet
export const BFRONT = BZ - TW, GFRONT = GZ + TW;
export const BPAR = BFRONT - PAR_D, GPAR = GFRONT + PAR_D;
export const GAP_W = 0.65;   // half width of the gap in the parapet at each ladder
export const FS = 0.65;      // depth of the fire-step
export const LAD_W = 0.28, LAD_A = 0.2;   // ladder foot distance from the front wall, and its lean
export const gapAt = (x, side) => (side === 'G' ? GLADS : BLADS).some(l => Math.abs(x - l) < GAP_W);

// ---------------- terrain ----------------
// craters [x, z, radius, depth]; the middle of no man's land (where they meet and play) is left smooth
export const CRATERS = [];
{ const r = rng(1914); let n = 0;
  while (n < 70) { const x = (r() - 0.5) * 2 * 120, z = (r() - 0.5) * 2 * 60, rad = 1.2 + r() * 2.6;
    if (Math.abs(z - BZ) < 3.2 + rad || Math.abs(z - GZ) < 3.2 + rad) continue;
    if (Math.abs(x) < 16 + rad && Math.abs(z) < 12) continue;
    if (Math.abs(x) < 8 && Math.abs(z) < 30) continue;   // the meeting path and the camera lanes
    CRATERS.push([x, z, rad, 0.35 + r() * 0.5]); n++; } }
// small shell holes in the middle of no man's land, clear of the paths, the meeting place and the football pitch
{ const r = rng(2512); let n = 0, tries = 0;
  while (n < 16 && tries++ < 4000) { const x = (r() - 0.5) * 30, z = (r() - 0.5) * 21, rad = 0.6 + r() * 0.8;
    if (Math.abs(x) < 3.4 + rad) continue; if ([-6.2, 4.8, -5.4, 5.6].some(l => Math.abs(x - l) < 1.3 + rad)) continue;
    if (Math.hypot(x + 3.4, z - 1.2) < 2.4 + rad) continue; if (CRATERS.some(c => Math.hypot(c[0] - x, c[1] - z) < c[2] + rad + 0.6)) continue;
    CRATERS.push([x, z, rad, 0.12 + r() * 0.16]); n++; } }
export function terrain(x, z) {
  let h = 0.07 * Math.sin(x / 3.1 + z / 4.7) + 0.05 * Math.sin(x / 5.3 - z / 2.9) + 0.03 * Math.sin(x / 1.7 + z / 2.3);
  const centre = 1 - sstep(10, 18, Math.abs(x)) * 1; h *= 1 - 0.75 * centre * (1 - sstep(10, 13, Math.abs(z)));
  for (const [cx, cz, rad, d] of CRATERS) { const q = Math.hypot(x - cx, z - cz) / rad; if (q < 1) h -= d * (1 - q * q); else if (q < 1.45) h += d * 0.22 * Math.sin((q - 1) / 0.45 * Math.PI); }
  // level near the trenches so the ground meets the top of the walls
  const e = Math.min(Math.abs(z - BZ), Math.abs(z - GZ));
  return h * sstep(TW + 0.05, TW + 2.6, e);
}
// the walkable height anywhere
export function groundH(x, z) {
  if (Math.abs(z - BZ) < TW) return z < BFRONT + FS ? STEP : DUCK;
  if (Math.abs(z - GZ) < TW) return z > GFRONT - FS ? STEP : DUCK;
  if (z >= BPAR && z < BFRONT) return gapAt(x, 'B') ? GAP_H : PAR_H;
  if (z > GFRONT && z <= GPAR) return gapAt(x, 'G') ? GAP_H : PAR_H;
  return terrain(x, z);
}
// smooth value noise (no regular stripes): hashed lattice, bilinear with smoothstep weights
const hash2 = (i, j) => { const h = Math.sin(i * 127.1 + j * 311.7) * 43758.5453; return h - Math.floor(h); };
export const vnoise = (x, z) => { const i = Math.floor(x), j = Math.floor(z), fx = x - i, fz = z - j, u = fx * fx * (3 - 2 * fx), v = fz * fz * (3 - 2 * fz);
  return (hash2(i, j) * (1 - u) + hash2(i + 1, j) * u) * (1 - v) + (hash2(i, j + 1) * (1 - u) + hash2(i + 1, j + 1) * u) * v; };
const snowNoise = (x, z) => 0.62 * vnoise(x / 3.7 + 11, z / 3.7) + 0.38 * vnoise(x / 1.3, z / 1.3 + 5);

// ---------------- canvas textures ----------------
function canvasTex(w, h, draw, rep = [1, 1]) { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep[0], rep[1]); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t; }
const texMat = (t, rough = 0.9, extra = {}) => new THREE.MeshStandardMaterial({ map: t, roughness: rough, ...extra });
const speck = (g, w, h, n, cols, r, smin = 1, smax = 3) => { for (let i = 0; i < n; i++) { g.fillStyle = cols[Math.floor(r() * cols.length)]; const s = smin + r() * (smax - smin); g.fillRect(r() * w, r() * h, s, s); } };
export const TEX = {};
function makeTextures() {
  const r = rng(1224);
  TEX.planks = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#4a3828'; g.fillRect(0, 0, w, h);
    for (let y = 0; y < h; y += 32) { const v = r(); g.fillStyle = `rgb(${92 + v * 30},${70 + v * 22},${50 + v * 14})`; g.fillRect(0, y + 1, w, 29); g.fillStyle = 'rgba(30,20,12,0.35)'; for (let k = 0; k < 6; k++) g.fillRect(r() * w, y + 4 + r() * 22, 30 + r() * 60, 1); }
    for (let x = 0; x < w; x += 128) { g.fillStyle = '#3a2a1c'; g.fillRect(x + 60, 0, 10, h); }
    speck(g, w, h, 900, ['rgba(40,28,18,0.3)', 'rgba(140,110,80,0.18)', 'rgba(90,70,50,0.3)'], r, 1, 3); }, [40, 1]);
  TEX.wicker = canvasTex(256, 128, (g, w, h) => { g.fillStyle = '#3e3022'; g.fillRect(0, 0, w, h);
    for (let y = 0; y < h; y += 8) { g.strokeStyle = `rgba(${110 + r() * 30},${86 + r() * 20},${58 + r() * 12},0.9)`; g.lineWidth = 5; g.beginPath(); for (let x = 0; x <= w; x += 16) g.lineTo(x, y + 4 + ((x / 16 + y / 8) % 2 ? 2 : -2)); g.stroke(); }
    for (let x = 8; x < w; x += 48) { g.fillStyle = '#2e2216'; g.fillRect(x, 0, 6, h); } }, [60, 1]);
  TEX.mud = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#3e3024'; g.fillRect(0, 0, w, h); speck(g, w, h, 2500, ['rgba(20,14,8,0.35)', 'rgba(90,72,52,0.3)', 'rgba(120,110,100,0.12)'], r, 2, 7);
    for (let i = 0; i < 18; i++) { g.fillStyle = 'rgba(150,160,170,0.25)'; g.beginPath(); g.ellipse(r() * w, r() * h, 8 + r() * 22, 4 + r() * 8, r() * 3, 0, 7); g.fill(); } }, [220, 1]);
  TEX.burlap = canvasTex(128, 64, (g, w, h) => { g.fillStyle = '#8a7656'; g.fillRect(0, 0, w, h); for (let y = 0; y < h; y += 3) { g.fillStyle = 'rgba(60,46,30,0.25)'; g.fillRect(0, y, w, 1); } for (let x = 0; x < w; x += 3) { g.fillStyle = 'rgba(160,140,100,0.18)'; g.fillRect(x, 0, 1, h); }
    for (let x = 0; x < w; x += 32) for (let y = 0; y < h; y += 16) { g.fillStyle = 'rgba(40,30,20,0.35)'; g.fillRect(x, y + 14, 32, 2); g.fillRect(x + 30, y, 2, 16); } speck(g, w, h, 300, ['rgba(60,46,30,0.3)', 'rgba(230,230,230,0.25)'], r, 1, 3); }, [200, 1]);
  TEX.brick = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#7a6a5a'; g.fillRect(0, 0, w, h);
    for (let y = 0; y < h; y += 16) for (let x = -16 + (y / 16 % 2) * 16; x < w; x += 32) { const v = r(); g.fillStyle = `rgb(${130 + v * 40},${70 + v * 22},${54 + v * 16})`; g.fillRect(x + 1, y + 1, 30, 14); }
    speck(g, w, h, 900, ['rgba(40,30,25,0.3)', 'rgba(220,220,220,0.12)'], r, 1, 3); }, [2, 2]);
  TEX.photo = canvasTex(120, 160, (g, w, h) => { g.fillStyle = '#d8ccb0'; g.fillRect(0, 0, w, h); g.fillStyle = '#8a7e68'; g.fillRect(10, 10, w - 20, h - 40); g.fillStyle = '#4a4236';
    g.beginPath(); g.ellipse(45, 60, 14, 17, 0, 0, 7); g.fill(); g.fillRect(28, 76, 34, 54); g.beginPath(); g.ellipse(78, 72, 11, 13, 0, 0, 7); g.fill(); g.fillRect(65, 85, 26, 45); });
}

// ---------------- props ----------------
export function makeRifle(kind = 'smle') { const g = new THREE.Group(); // origin at the butt, barrel along +y; 1.13 m long
  const wood = sm(kind === 'g98' ? '#6a4a2c' : '#5a3e28', 0.7), steel = sm('#2a2a2c', 0.4, { metal: 0.6 });
  at(mesh(RB(0.055, 0.3, 0.045, 0.014), wood), 0, 0.15, 0, g); at(mesh(box(0.04, kind === 'g98' ? 0.52 : 0.6, 0.042), wood), 0, kind === 'g98' ? 0.56 : 0.6, 0, g);
  at(mesh(cyl(0.011, 0.011, kind === 'g98' ? 0.42 : 0.3, 6), steel), 0, kind === 'g98' ? 0.98 : 1.02, 0.012, g); at(mesh(box(0.025, 0.07, 0.05), steel), 0, 0.4, 0.028, g);
  at(mesh(box(0.008, 0.05, 0.05), steel), 0.02, 0.42, 0.045, g); // bolt handle
  return g; }
export function makeLadder() { const g = new THREE.Group(); const w = sm('#6a5238', 0.8); // base at the origin, running up +y for 1.46 m, 0.44 m wide
  for (const s of [-1, 1]) at(mesh(box(0.05, 1.46, 0.06), w), 0.22 * s, 0.73, 0, g);
  const rungs = []; for (let k = 1; k <= 4; k++) { const y = k * 0.3; at(mesh(cyl(0.022, 0.022, 0.44, 6), w), 0, y, 0, g).rotation.z = Math.PI / 2; rungs.push(y); }
  g.userData.rungs = rungs; return g; }
// a small Christmas tree with candles; userData.candles = [{ p: local wick position, flame }]
export function makeTree(h = 0.7, n = 7, seed = 1, pot = 'crate') {
  const g = new THREE.Group(), r = rng(seed), green = fl('#2c4a30', 0.9), dark = fl('#223c26', 0.9);
  let base = 0;
  if (pot === 'crate') { at(mesh(RB(0.2, 0.14, 0.2, 0.015), sm('#6a5036', 0.8)), 0, 0.07, 0, g); base = 0.14; }
  at(mesh(cyl(0.025, 0.03, h * 0.25, 6), sm('#4a3426', 0.9)), 0, base + h * 0.12, 0, g);
  const tiers = [[0.24, 0.28, 0.42], [0.2, 0.24, 0.62], [0.15, 0.2, 0.8], [0.09, 0.16, 1.0]];
  tiers.forEach(([rad, th, top], i) => { const c = at(mesh(new THREE.ConeGeometry(rad * h / 0.7, th * h / 0.7, 7), i % 2 ? dark : green), 0, base + top * h - th * h / 0.7 / 2 + 0.02, 0, g); c.rotation.y = i * 0.4; });
  // snow on the top tier
  const candles = [], wax = sm('#f2ecd8', 0.5), fm = glow('#ffd27a', 2.2);
  for (let k = 0; k < n; k++) { const ti = k % 3, [rad, th, top] = tiers[ti], a = k * 2.399 + seed, y = base + (top - th * 0.85) * h + 0.02, rr = rad * h / 0.7 * 0.86;
    const p = V(Math.cos(a) * rr, y, Math.sin(a) * rr); at(mesh(cyl(0.011, 0.011, 0.055, 6), wax), p.x, p.y + 0.0275, p.z, g);
    const f = at(mesh(new THREE.ConeGeometry(0.011, 0.04, 6), fm, { cast: false }), p.x, p.y + 0.075, p.z, g); f.visible = false; candles.push({ p: V(p.x, p.y + 0.06, p.z), flame: f }); }
  const star = at(mesh(new THREE.OctahedronGeometry(0.035, 0), sm('#d8c070', 0.3, { metal: 0.6 })), 0, base + h + 0.04, 0, g);
  g.userData.candles = candles; g.userData.top = base + h; return g;
}
export function makeBall() { const g = new THREE.Group(); const b = at(mesh(new THREE.IcosahedronGeometry(0.11, 1), fl('#7a4a28', 0.6)), 0, 0, 0, g);
  // stitched leather panels: darker seams
  for (const rot of [[0, 0, 0], [Math.PI / 2, 0, 0], [0, 0, Math.PI / 2]]) { const s = at(mesh(new THREE.TorusGeometry(0.111, 0.004, 4, 16), sm('#3a2414', 0.7), { cast: false }), 0, 0, 0, g); s.rotation.set(...rot); }
  return g; }
export function makeTin() { const g = new THREE.Group(); const brass = sm('#c8a048', 0.3, { metal: 0.75 });
  at(mesh(RB(0.13, 0.03, 0.085, 0.008), brass), 0, 0, 0, g); at(mesh(box(0.08, 0.002, 0.05), sm('#9a7a34', 0.4, { metal: 0.6 }), { cast: false }), 0, 0.016, 0, g); return g; }
export function makeCigarBox() { const g = new THREE.Group(); at(mesh(RB(0.12, 0.035, 0.08, 0.006), sm('#7a4a2a', 0.6)), 0, 0, 0, g); at(mesh(box(0.06, 0.002, 0.04), sm('#d8c890', 0.5), { cast: false }), 0, 0.018, 0, g); return g; }
export function makeSausage() { const g = new THREE.Group(); const s = at(mesh(new THREE.CapsuleGeometry(0.022, 0.2, 4, 8), sm('#8a3a2a', 0.5)), 0, 0, 0, g); s.rotation.z = Math.PI / 2; return g; }
export function makeChoc() { const g = new THREE.Group(); at(mesh(RB(0.09, 0.015, 0.05, 0.004), sm('#c8c0a8', 0.6)), 0, 0, 0, g); at(mesh(box(0.092, 0.017, 0.02), sm('#6a2a2a', 0.6)), 0, 0, 0, g); return g; }
export function makePhoto() { const g = new THREE.Group(); const p = new THREE.PlaneGeometry(0.09, 0.12); at(mesh(p, texMat(TEX.photo, 0.7), { cast: false }), 0, 0, 0, g).material.side = THREE.DoubleSide; return g; }
export function makeCap(col = '#7d6b47', german = false) { const g = new THREE.Group(); // a cap lying on the ground (goalpost)
  if (german) { at(mesh(cyl(0.13, 0.12, 0.05, 12), sm('#9a2a24', 0.8)), 0, 0.025, 0, g); at(mesh(cyl(0.135, 0.13, 0.05, 12), sm(col, 0.85)), 0, 0.075, 0, g); }
  else { at(mesh(cyl(0.15, 0.13, 0.07, 12), sm(col, 0.85)), 0, 0.035, 0, g); at(mesh(RB(0.2, 0.012, 0.09, 0.005), sm('#3a2a1c', 0.4)), 0, 0.006, 0.15, g); }
  return g; }
export function makeMatch() { const g = new THREE.Group(); at(mesh(box(0.006, 0.006, 0.07), sm('#d8c8a0', 0.7), { cast: false }), 0, 0, 0.035, g); at(mesh(box(0.009, 0.009, 0.012), sm('#6a2a1a', 0.6), { cast: false }), 0, 0, 0.072, g);
  const f = at(mesh(new THREE.ConeGeometry(0.01, 0.035, 6), glow('#ffcf70', 2.4), { cast: false }), 0, 0.012, 0.074, g); g.userData.flame = f; return g; }
function brazier(parent, x, y, z) { const g = at(new THREE.Group(), x, y, z, parent); const iron = sm('#2a2622', 0.6, { metal: 0.4 });
  for (const s of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) at(mesh(box(0.025, 0.36, 0.025), iron), 0.13 * s[0], 0.18, 0.13 * s[1], g);
  const pot = at(mesh(new THREE.CylinderGeometry(0.2, 0.16, 0.3, 8, 1, true), iron), 0, 0.5, 0, g); pot.material.side = THREE.DoubleSide;
  const coal = at(mesh(new THREE.CylinderGeometry(0.18, 0.18, 0.04, 8), glow('#ff7a2a', 1.6), { cast: false }), 0, 0.6, 0, g);
  for (let i = 0; i < 8; i++) { const a = i * 0.785; at(mesh(box(0.03, 0.03, 0.015), glow('#ffa040', 2.2), { cast: false }), Math.cos(a) * 0.185, 0.45, Math.sin(a) * 0.185, g).rotation.y = -a; }
  g.userData.coal = coal; return g; }

// ---------------- world ----------------
export function buildWorld(scene) {
  makeTextures();
  const W = { G: {} }, G = W.G;
  const root = new THREE.Group(); scene.add(root); G.field = root;
  const r = rng(25);

  // ground: no man's land between the parapets' outer edges is built with the parapet zone, then the rear areas
  const strip = (z0, z1, x0, x1, nx, nz) => {
    const geo = new THREE.PlaneGeometry(x1 - x0, z1 - z0, nx, nz); geo.rotateX(-Math.PI / 2); geo.translate((x0 + x1) / 2, 0, (z0 + z1) / 2);
    const pos = geo.attributes.position, cols = [], c = new THREE.Color(), snow = new THREE.Color('#e2e8ee'), snow2 = new THREE.Color('#c9d2da'), mud = new THREE.Color('#5e4c3c'), mud2 = new THREE.Color('#7a6a58');
    for (let i = 0; i < pos.count; i++) { const x = pos.getX(i), z = pos.getZ(i); const y = terrain(x, z); pos.setY(i, y);
      let k = snowNoise(x, z); for (const [cx, cz, rad] of CRATERS) { const q = Math.hypot(x - cx, z - cz) / rad; if (q < 1.25) k -= 0.55 * (1 - q / 1.25); }
      const e = Math.min(Math.abs(z - BZ), Math.abs(z - GZ)); if (e < 2.4) k -= 0.25 * (1 - e / 2.4);   // trampled near the trenches
      c.copy(snow).lerp(snow2, sstep(0.3, 0.75, vnoise(x / 0.9 + 3, z / 0.9))); if (k < 0.34) c.copy(mud2).lerp(mud, sstep(0.34, 0.08, k)).lerp(snow2, sstep(0.2, 0.34, k) * 0.5);
      cols.push(c.r, c.g, c.b); }
    geo.setAttribute('color', new THREE.Float32BufferAttribute(cols, 3)); geo.computeVertexNormals();
    const m = mesh(geo, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.95, flatShading: true }), { cast: false }); root.add(m); return m; };
  strip(GFRONT, BFRONT, -60, 60, 240, 57); strip(GFRONT, BFRONT, -XL, -60, 55, 14); strip(GFRONT, BFRONT, 60, XL, 55, 14);
  strip(BZ + TW, BZ + TW + 30, -60, 60, 120, 30); strip(BZ + TW, BZ + TW + 30, -XL, -60, 30, 10); strip(BZ + TW, BZ + TW + 30, 60, XL, 30, 10);
  strip(GZ - TW - 30, GZ - TW, -60, 60, 120, 30); strip(GZ - TW - 30, GZ - TW, -XL, -60, 30, 10); strip(GZ - TW - 30, GZ - TW, 60, XL, 30, 10);
  strip(BZ + TW + 30, BZ + TW + 400, -XL - 200, XL + 200, 90, 50); strip(GZ - TW - 400, GZ - TW - 30, -XL - 200, XL + 200, 90, 50);
  strip(GZ - TW - 30, BZ + TW + 30, -XL - 200, -XL, 30, 20); strip(GZ - TW - 30, BZ + TW + 30, XL, XL + 200, 30, 20);
  // icy water in some craters
  const ice = new THREE.MeshStandardMaterial({ color: '#9aaab4', roughness: 0.15, metalness: 0.1 });
  for (const [cx, cz, rad, d] of CRATERS) if (rad > 2) { const disc = new THREE.CircleGeometry(rad * 0.55, 10); disc.rotateX(-Math.PI / 2); at(mesh(disc, ice, { cast: false }), cx, terrain(cx, cz) + d * 0.55 * 0.3 + 0.02, cz, root); }

  // trenches
  const planks = texMat(TEX.planks, 0.9), wicker = texMat(TEX.wicker, 0.95), mud = texMat(TEX.mud, 0.95), burl = texMat(TEX.burlap, 0.95);
  const bagM = sm('#8a7656', 0.95), bagM2 = sm('#7a684a', 0.95), snowM = sm('#e6ecf0', 0.9);
  const trench = (zc, face, wallM) => { // face: +1 if the front wall is at zc + TW (German), -1 if at zc - TW (British)
    const L = 2 * XL;
    const fl0 = new THREE.PlaneGeometry(L, 2 * TW); fl0.rotateX(-Math.PI / 2); at(mesh(fl0, mud, { cast: false }), 0, FLOOR, zc, root);
    for (const s of [-1, 1]) { const wg = new THREE.PlaneGeometry(L, -FLOOR); const w = at(mesh(wg, wallM, { cast: false }), 0, FLOOR / 2, zc + s * TW, root); w.rotation.y = s > 0 ? Math.PI : 0; }
    // the fire-step along the front wall
    const fz = zc + face * (TW - FS / 2), step = at(mesh(box(L, STEP - FLOOR, FS), planks), 0, (STEP + FLOOR) / 2, fz, root);
    const stepTop = new THREE.PlaneGeometry(L, FS); stepTop.rotateX(-Math.PI / 2); at(mesh(stepTop, mud, { cast: false }), 0, STEP + 0.002, fz, root);
    // revetment posts
    const posts = []; for (let x = -60; x <= 60; x += 2.2) for (const s of [-1, 1]) { const g = box(0.1, -FLOOR + 0.1, 0.1); g.translate(x, FLOOR / 2 + 0.05, zc + s * (TW - 0.05)); posts.push(g); }
    root.add(mesh(mergeGeometries(posts), sm('#3e2c1e', 0.85)));
    // duckboards on the floor (not under the fire-step)
    const slats = [], fw = 2 * TW - FS, fzc = zc - face * FS / 2;
    for (let x = -50; x <= 50; x += 0.16) { const g = box(0.11, 0.03, fw - 0.12); g.translate(x, DUCK - 0.015, fzc); slats.push(g); }
    for (const s of [-1, 1]) { const g = box(100, 0.05, 0.07); g.translate(0, DUCK - 0.055, fzc + s * (fw / 2 - 0.15)); slats.push(g); }
    root.add(mesh(mergeGeometries(slats), sm('#6a5640', 0.85), { cast: false }));
    // parapet (front) and parados (rear) of sandbags; a one-bag gap at the ladder
    const bags = [], bags2 = [], caps = [], par0 = zc + face * TW, lads = (face > 0 ? GLADS : BLADS).slice().sort((a, b) => a - b);
    const row = (zz, y, x0, x1, off, alt) => { for (let x = x0 + off + 0.25; x + 0.25 <= x1; x += 0.52) { const g = RB(0.5, 0.15, 0.3, 0.05); g.rotateY((r() - 0.5) * 0.08); g.translate(x, y + 0.075, zz); (alt && r() < 0.5 ? bags2 : bags).push(g); } };
    for (let k = 0; k < 3; k++) for (let j = 0; j < 2; j++) { const zz = par0 + face * (0.2 + j * 0.4), y = k * 0.15;
      if (k === 0) row(zz, y, -45, 45, (k % 2) * 0.26, true);
      else { let x0 = -45; for (const l of lads) { row(zz, y, x0, l - GAP_W, (k % 2) * 0.26, true); x0 = l + GAP_W; } row(zz, y, x0, 45, (k % 2) * 0.26, true); } }
    // snow lying on top of the parapet
    { let x0 = -45; for (const l of [...lads, 45 + GAP_W]) { const x1 = l - GAP_W - 0.02; const g = box(x1 - x0, 0.04, PAR_D - 0.06); g.translate((x0 + x1) / 2, PAR_H + 0.005, par0 + face * PAR_D / 2); caps.push(g); x0 = l + GAP_W + 0.02; } }
    for (const l of lads) { const g = box(2 * GAP_W, 0.03, PAR_D - 0.06); g.translate(l, GAP_H + 0.0, par0 + face * PAR_D / 2); caps.push(g); }
    const pd0 = zc - face * TW; for (let k = 0; k < 2; k++) for (let j = 0; j < 2; j++) row(pd0 - face * (0.2 + j * 0.4), k * 0.15, -45, 45, (k % 2) * 0.26, true);
    { const g = box(90, 0.035, 0.74); g.translate(0, 0.3 + 0.005, pd0 - face * 0.4); caps.push(g); }
    root.add(mesh(mergeGeometries(bags), bagM), mesh(mergeGeometries(bags2), bagM2), mesh(mergeGeometries(caps), snowM, { cast: false }));
    // beyond the detailed stretch: plain long banks
    for (const s of [-1, 1]) { const x0 = 45 * s, x1 = XL * s, cx = (x0 + x1) / 2, w = Math.abs(x1 - x0);
      at(mesh(box(w, PAR_H, PAR_D), burl), cx, PAR_H / 2, par0 + face * PAR_D / 2, root); at(mesh(box(w, 0.04, PAR_D - 0.06), snowM, { cast: false }), cx, PAR_H + 0.005, par0 + face * PAR_D / 2, root);
      at(mesh(box(w, 0.3, 0.8), burl), cx, 0.15, pd0 - face * 0.4, root); }
    // the ladder: on the fire-step, leaning on the parapet
    return (face > 0 ? GLADS : BLADS).map(l => { const L1 = makeLadder(); L1.position.set(l, STEP, zc + face * (TW - LAD_W)); L1.rotation.x = face * LAD_A; root.add(L1); return L1; });
  };
  // ladders (world): base point, unit direction up the rails, rung distances along the rails
  const lad = L => { L.updateMatrixWorld(true); const base = L.localToWorld(V(0, 0, 0)); return { base, dir: L.localToWorld(V(0, 1, 0)).sub(base).normalize(), rungs: L.userData.rungs, obj: L }; };
  W.gLadders = trench(GZ, 1, wicker).map(lad); W.bLadders = trench(BZ, -1, planks).map(lad);

  // communication trenches running to the rear (seen from the air), and support lines further back
  const dark = sm('#2e2620', 0.95);
  for (const [zc, s] of [[BZ, 1], [GZ, -1]]) {
    for (const x of [-120, -64, -22, 26, 70, 128]) { const len = 45; at(mesh(box(1.3, 0.05, len), dark, { cast: false }), x + 6 * Math.sin(x), 0.02, zc + s * (TW + len / 2), root); }
    const z2 = zc + s * 46; at(mesh(box(2 * XL, 0.05, 1.4), dark, { cast: false }), 0, 0.03, z2, root); at(mesh(box(2 * XL, 0.3, 0.7), burl), 0, 0.15, z2 - s * 1.05, root);
  }

  // barbed wire on stakes, both sides of no man's land, with a gap in the middle
  const wireM = sm('#3a3632', 0.5, { metal: 0.4 }), stakeM = sm('#4a3a2a', 0.85);
  const stakes = [], wires = [];
  const seg = (a, b, th = 0.008) => { const d = b.clone().sub(a), L = d.length(); const g = new THREE.CylinderGeometry(th, th, L, 3); g.translate(0, L / 2, 0); g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(V(0, 1, 0), d.normalize())); g.translate(a.x, a.y, a.z); wires.push(g); };
  for (const zw of [-9.2, 9.2]) {
    const xs = []; for (let x = -XL; x <= XL; x += 3) xs.push(x + (r() - 0.5) * 0.6);
    for (let i = 0; i < xs.length; i++) { const x = xs[i]; if (Math.abs(x) < 7.5) continue; const z = zw + (r() - 0.5) * 0.5, h = 0.9 + r() * 0.3, y0 = terrain(x, z);
      const g = box(0.06, h, 0.06); g.rotateZ((r() - 0.5) * 0.2); g.translate(x, y0 + h / 2 - 0.1, z); stakes.push(g);
      const n = xs[i + 1]; if (n === undefined || Math.abs(n) < 7.5) continue; const z2 = zw + (r() - 0.5) * 0.5, y2 = terrain(n, z2);
      for (const yy of [0.25, 0.55, 0.82]) { const sag = 0.05 + r() * 0.06; const m = V((x + n) / 2, (y0 + y2) / 2 + yy - sag, (z + z2) / 2 + (r() - 0.5) * 0.15); seg(V(x, y0 + yy, z), m); seg(m, V(n, y2 + yy, z2)); }
      seg(V(x, y0 + 0.82, z), V(n, y2 + 0.25, z2)); seg(V(x, y0 + 0.25, z), V(n, y2 + 0.82, z2));
      // loose coils lying between the stakes
      for (let k = 0; k < 5; k++) { const a = k / 5, p = V(x + (n - x) * a, 0, z + (z2 - z) * a); const q = V(x + (n - x) * (a + 0.2), 0, z + (z2 - z) * (a + 0.2)); p.y = terrain(p.x, p.z) + 0.12 + 0.1 * Math.sin(k * 2); q.y = terrain(q.x, q.z) + 0.12 + 0.1 * Math.cos(k * 2); seg(p, q, 0.006); } } }
  root.add(mesh(mergeGeometries(stakes), stakeM), mesh(mergeGeometries(wires), wireM, { cast: false }));

  // shattered trees: bare trunks with a few broken limbs
  const bark = sm('#3a3028', 0.95), barkS = sm('#4a4038', 0.95);
  const stump = (x, z, h, seed) => { const rr = rng(seed), t = at(new THREE.Group(), x, terrain(x, z) - 0.1, z, root); const trunk = at(mesh(cyl(0.12 + h * 0.012, 0.2 + h * 0.02, h, 6), bark), 0, h / 2, 0, t); trunk.rotation.z = (rr() - 0.5) * 0.15;
    for (let k = 0; k < 1 + Math.floor(rr() * 3); k++) { const L = 0.6 + rr() * 1.4, y = h * (0.45 + rr() * 0.45), b = at(new THREE.Group(), 0, y, 0, t); b.rotation.set(0, rr() * 6.28, 0.6 + rr() * 0.7); at(mesh(cyl(0.035, 0.07, L, 5), barkS), 0, L / 2, 0, b); }
    at(mesh(new THREE.ConeGeometry(0.13 + h * 0.012, 0.35, 6), bark), 0, h + 0.15, 0, t).rotation.z = 0.5; };
  const TREES = [[-14, -5, 3.2], [13, 6, 2.4], [-26, 8, 4.5], [24, -7, 5.0], [-40, -10, 3.0], [38, 9, 2.8], [-7, -31, 6.5], [9, 33, 5.5], [-30, 28, 7.0], [33, -26, 6.0], [-55, -40, 5.0], [52, 45, 6.5],
    [-12, 52, 8], [15, -58, 7.5], [-70, 20, 5], [72, -18, 4.5], [0, -90, 9], [-35, -95, 8], [40, 95, 8]];
  TREES.forEach(([x, z, h], i) => stump(x, z, h, 300 + i));
  // a row of poplars on the horizon behind each line, most of them broken
  for (let i = 0; i < 40; i++) { const x = -200 + i * 10.3, z = -150 - (i % 3) * 3; if (i % 3 === 0) stump(x, z, 9 + (i % 4), 500 + i); else { const p = at(new THREE.Group(), x, -0.1, z, root); at(mesh(cyl(0.2, 0.3, 3, 6), bark), 0, 1.5, 0, p); const c = at(mesh(new THREE.ConeGeometry(1.4, 11, 7), fl('#4a4a40', 0.95)), 0, 8.5, 0, p); } }
  for (let i = 0; i < 30; i++) { const x = -170 + i * 11.7, z = 160 + (i % 2) * 4; stump(x, z, 8 + (i % 5), 700 + i); }
  // ruined farms
  const brick = texMat(TEX.brick, 0.9), roofM = sm('#5a3a2e', 0.85), beam = sm('#2e241c', 0.85);
  const ruin = (x, z, yaw, seed) => { const rr = rng(seed), g = at(new THREE.Group(), x, -0.05, z, root); g.rotation.y = yaw;
    const wall = (w, h, px, pz, ry, broken) => { const m = at(mesh(box(w, h, 0.35), brick), px, h / 2, pz, g); m.rotation.y = ry; if (broken) { const c = at(mesh(box(w * 0.4, h * 0.5, 0.36), brick), px + Math.cos(ry) * w * 0.3, h + h * 0.2, pz - Math.sin(ry) * w * 0.3, g); c.rotation.y = ry; } };
    wall(8, 3.2, 0, -3, 0, true); wall(6, 2.0, -4, 0, Math.PI / 2, false); wall(6, 4.2, 4, 0, Math.PI / 2, true); wall(3, 1.4, -2, 3, 0, false);
    for (let k = 0; k < 4; k++) { const b = at(mesh(box(0.18, 0.18, 4 + rr() * 2), beam), -2 + k * 1.4, 3 + rr() * 0.8, -1 + rr(), g); b.rotation.set(0.3 + rr() * 0.4, rr() * 0.4, (rr() - 0.5) * 0.4); }
    const roof = at(mesh(box(5, 0.12, 3.5), roofM), 1.5, 3.4, -1.6, g); roof.rotation.x = 0.5;
    for (let k = 0; k < 14; k++) at(mesh(box(0.3 + rr() * 0.5, 0.2 + rr() * 0.3, 0.3 + rr() * 0.4), brick), (rr() - 0.5) * 9, 0.1, (rr() - 0.5) * 7, g).rotation.y = rr() * 3; };
  ruin(-24, -52, 0.3, 1); ruin(30, 62, -0.4, 2); ruin(-80, 70, 0.8, 3); ruin(95, -75, -0.2, 4);
  // a broken church tower far behind the German line
  { const g = at(new THREE.Group(), 55, -0.1, -210, root); at(mesh(box(7, 22, 7), brick), 0, 11, 0, g); at(mesh(box(3, 5, 7.1), brick), -2, 24.5, 0, g); at(mesh(box(12, 8, 18), brick), 0, 4, 12, g); }

  // trench furniture near the middle of each line
  const crateM = sm('#6a5036', 0.85), tinM = sm('#5a5a52', 0.5, { metal: 0.5 });
  // British: braziers, a dugout entrance, crates, a periscope, mugs; rifles are posed by the scene
  W.braziers = [brazier(root, -3.2, DUCK, BZ + 0.38), brazier(root, 9.5, DUCK, BZ + 0.38)];
  const dug = (x, zc, face) => { const z = zc - face * TW; const g = at(new THREE.Group(), x, FLOOR, z, root);
    at(mesh(box(1.0, 1.3, 0.04), sm('#0e0c0a', 1)), 0, 0.68, -face * 0.03, g); for (const s of [-1, 1]) at(mesh(box(0.14, 1.42, 0.14), beam), 0.55 * s, 0.71, 0, g); at(mesh(box(1.3, 0.16, 0.16), beam), 0, 1.42, 0, g);
    const blanket = at(mesh(box(0.5, 1.05, 0.02), sm('#5a4a3a', 0.95)), -0.24, 0.62, face * 0.02, g); blanket.rotation.z = 0.04; };
  dug(4.2, BZ, -1); dug(-4.6, GZ, 1); dug(14, GZ, 1); dug(-12, BZ, -1);
  for (const [x, z, n] of [[-6.4, BZ + 0.42, 2], [6.6, BZ + 0.45, 1], [-8.0, GZ - 0.42, 2], [3.4, GZ - 0.45, 1]]) for (let k = 0; k < n; k++) at(mesh(RB(0.5, 0.32, 0.36, 0.02), crateM), x + k * 0.05, DUCK + 0.16 + k * 0.32, z, root).rotation.y = k * 0.2;
  { const p = at(new THREE.Group(), 6.2, STEP, BFRONT + 0.12, root); at(mesh(box(0.06, 1.35, 0.06), tinM), 0, 0.675, 0, p); at(mesh(box(0.06, 0.06, 0.12), tinM), 0, 1.35, -0.03, p); }
  for (const [x, z, y] of [[-1.8, BFRONT + 0.2, STEP], [-1.6, BFRONT + 0.3, STEP], [2.4, GFRONT - 0.25, STEP]]) at(mesh(cyl(0.035, 0.03, 0.08, 8), tinM), x, y + 0.04, z, root);
  // German: the ammunition crate where the little tree stands, and a hanging lantern
  W.gCrate = at(mesh(RB(0.6, 0.4, 0.4, 0.02), crateM), 0.6, DUCK + 0.2, GZ - 0.2, root);
  W.gLantern = at(new THREE.Group(), 2.6, -0.25, GZ - TW + 0.1, root); at(mesh(box(0.12, 0.16, 0.12), sm('#2a2622', 0.5, { metal: 0.4 })), 0, 0, 0, W.gLantern); W.gLanternGlass = at(mesh(box(0.09, 0.11, 0.09), glow('#ffcc70', 0.0), { cast: false }), 0, 0, 0, W.gLantern);

  // Christmas trees: one on the crate in the German trench, a row along the German parapet, and one left in no man's land
  W.crateTree = makeTree(0.62, 8, 7, 'none'); W.crateTree.position.set(0.6, DUCK + 0.4, GZ - 0.2); root.add(W.crateTree);
  W.parTrees = [-1.75, 2.05, -9.5, 9.0, -17, 16.5, -27, 26, -38, 37, -52, 50].map((x, i) => { const t = makeTree(0.66, 6, 20 + i); t.position.set(x, PAR_H + 0.02, GFRONT + PAR_D * 0.5); root.add(t); return t; });
  W.leftTree = makeTree(0.6, 7, 77); root.add(W.leftTree);   // placed by the scene (the tree left behind in the snow)
  return W;
}
