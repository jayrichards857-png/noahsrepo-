// Sets for "The 28-Year Walk Home" (Karl Bushby's Goliath Expedition, 1998-2026). Each set is its own group, all built
// around the origin and shown one at a time: a terraced street in Hull, the Patagonian steppe outside Punta Arenas, the
// Darien jungle, a Mexican desert road, the Bering Strait pack ice, open sea (the Caspian shore, the Channel and the
// white cliffs of Dover), a French country road to the clifftop at Cap Gris-Nez, and a low-poly globe for the route.
// Each set exports the height of its walkable ground, so that feet always stand on it.
import { THREE, rng, V, mat, mesh, box, cyl, rbox, at, mergeGeometries, shade } from './engine.js';

const sm = (c, rough = 0.85, extra = {}) => mat(c, { rough, flat: false, ...extra });
const fl = (c, rough = 0.9) => mat(c, { rough, flat: true });
const glow = (c, ei = 1.5) => mat(c, { emissive: c, ei, flat: false });
export const sstep = (a, b, x) => { const k = Math.min(1, Math.max(0, (x - a) / (b - a))); return k * k * (3 - 2 * k); };
const hash2 = (i, j) => { const h = Math.sin(i * 127.1 + j * 311.7) * 43758.5453; return h - Math.floor(h); };
export const vnoise = (x, z) => { const i = Math.floor(x), j = Math.floor(z), fx = x - i, fz = z - j, u = fx * fx * (3 - 2 * fx), v = fz * fz * (3 - 2 * fz);
  return (hash2(i, j) * (1 - u) + hash2(i + 1, j) * u) * (1 - v) + (hash2(i, j + 1) * (1 - u) + hash2(i + 1, j + 1) * u) * v; };

// ---------------- canvas textures ----------------
function canvasTex(w, h, draw, rep = [1, 1]) { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep[0], rep[1]); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t; }
const texMat = (t, rough = 0.9, extra = {}) => new THREE.MeshStandardMaterial({ map: t, roughness: rough, ...extra });
const speck = (g, w, h, n, cols, r, smin = 1, smax = 3) => { for (let i = 0; i < n; i++) { g.fillStyle = cols[Math.floor(r() * cols.length)]; const s = smin + r() * (smax - smin); g.fillRect(r() * w, r() * h, s, s); } };
export const TEX = {};
function unionFlag(g, w, h) { // the Union Flag, drawn to its usual construction (counterchanged red saltire simplified)
  g.fillStyle = '#012169'; g.fillRect(0, 0, w, h);
  const diag = (lw, col) => { g.strokeStyle = col; g.lineWidth = lw; g.beginPath(); g.moveTo(0, 0); g.lineTo(w, h); g.moveTo(w, 0); g.lineTo(0, h); g.stroke(); };
  diag(h * 0.2, '#ffffff'); g.save(); g.beginPath(); g.rect(0, 0, w, h); g.clip();
  g.strokeStyle = '#C8102E'; g.lineWidth = h * 0.067; const o = h * 0.033;
  g.beginPath(); g.moveTo(0, -o); g.lineTo(w / 2, h / 2 - o); g.moveTo(w, h + o); g.lineTo(w / 2, h / 2 + o); g.moveTo(w + o * 0, -o * 0 + o); g.lineTo(w / 2 + o, h / 2); g.moveTo(-o * 0, h - o); g.lineTo(w / 2 - o, h / 2); g.stroke(); g.restore();
  g.fillStyle = '#ffffff'; g.fillRect(w / 2 - h / 6, 0, h / 3, h); g.fillRect(0, h / 3, w, h / 3);
  g.fillStyle = '#C8102E'; g.fillRect(w / 2 - h / 10, 0, h / 5, h); g.fillRect(0, h * 0.4, w, h / 5);
}
function makeTextures() {
  const r = rng(1998);
  TEX.brick = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#b8aa98'; g.fillRect(0, 0, w, h);
    for (let y = 0; y < h; y += 16) for (let x = -16 + (y / 16 % 2) * 16; x < w; x += 32) { const v = r(); g.fillStyle = `rgb(${150 + v * 40},${72 + v * 26},${52 + v * 18})`; g.fillRect(x + 1.5, y + 1.5, 29, 13); }
    speck(g, w, h, 700, ['rgba(40,24,18,0.25)', 'rgba(230,220,210,0.12)'], r, 1, 3); }, [3, 3.4]);
  TEX.slate = canvasTex(128, 128, (g, w, h) => { g.fillStyle = '#3a3e44'; g.fillRect(0, 0, w, h);
    for (let y = 0; y < h; y += 16) { for (let x = (y / 16 % 2) * 12; x < w; x += 24) { const v = r(); g.fillStyle = `rgb(${54 + v * 16},${58 + v * 16},${66 + v * 16})`; g.fillRect(x + 1, y + 1, 22, 14); } } }, [6, 4]);
  TEX.flag = canvasTex(240, 120, unionFlag);
  TEX.flagSmall = TEX.flag;
  TEX.banner = canvasTex(1024, 128, (g, w, h) => { g.fillStyle = '#f7f3ea'; g.fillRect(0, 0, w, h);
    g.fillStyle = '#C8102E'; g.fillRect(0, 0, w, 10); g.fillRect(0, h - 10, w, 10); g.fillStyle = '#012169'; g.fillRect(0, 10, w, 6); g.fillRect(0, h - 16, w, 6);
    g.font = '800 72px Rubik'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#012169'; g.fillText('WELCOME HOME SON', w / 2, h / 2 + 3); });
  TEX.signPA = canvasTex(512, 160, (g, w, h) => { g.fillStyle = '#1f6b45'; g.fillRect(0, 0, w, h); g.strokeStyle = '#f2f2ea'; g.lineWidth = 8; g.strokeRect(10, 10, w - 20, h - 20);
    g.font = '700 56px Rubik'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#f2f2ea'; g.fillText('PUNTA ARENAS', w / 2, h / 2 + 3); });
  TEX.asphalt = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#4a4a4c'; g.fillRect(0, 0, w, h); speck(g, w, h, 3000, ['rgba(20,20,22,0.35)', 'rgba(140,140,140,0.18)', 'rgba(90,90,92,0.4)'], r, 1, 3); }, [2, 80]);
  TEX.paving = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#8e8a84'; g.fillRect(0, 0, w, h);
    for (let y = 0; y < h; y += 64) for (let x = 0; x < w; x += 64) { const v = r(); g.fillStyle = `rgb(${160 + v * 18},${156 + v * 18},${150 + v * 16})`; g.fillRect(x + 2, y + 2, 60, 60); }
    speck(g, w, h, 600, ['rgba(60,60,60,0.2)', 'rgba(250,250,250,0.1)'], r, 1, 2); }, [40, 1]);
  TEX.cliff = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#e9e6dc'; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 60; i++) { g.fillStyle = `rgba(${150 + r() * 40},${150 + r() * 40},${140 + r() * 30},0.35)`; g.fillRect(r() * w, 0, 1 + r() * 4, h); }
    for (let y = 30; y < h; y += 34 + r() * 20) { g.fillStyle = 'rgba(80,80,74,0.45)'; for (let x = 0; x < w; x += 6) g.fillRect(x, y + Math.sin(x / 20) * 2, 4, 3); } }, [30, 1]);
}

// ---------------- generic helpers ----------------
// a terrain patch: (w x d) centred at (cx, cz), heights from hf, colours from cf(x, z, h) -> THREE.Color
function terrainMesh(cx, cz, w, d, sx, sz, hf, cf, rough = 0.95) {
  const g = new THREE.PlaneGeometry(w, d, sx, sz); g.rotateX(-Math.PI / 2); const p = g.attributes.position, col = new Float32Array(p.count * 3);
  for (let i = 0; i < p.count; i++) { const x = p.getX(i) + cx, z = p.getZ(i) + cz, h = hf(x, z); p.setXYZ(i, x, h, z); const c = cf(x, z, h); col[i * 3] = c.r; col[i * 3 + 1] = c.g; col[i * 3 + 2] = c.b; }
  g.setAttribute('color', new THREE.BufferAttribute(col, 3)); g.computeVertexNormals();
  const m = mesh(g, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: rough, flatShading: true }), { cast: false }); return m;
}
const C = (hex) => new THREE.Color(hex);
const mix = (a, b, k) => a.clone().lerp(b, Math.min(1, Math.max(0, k)));
// instanced scatter: fn(i, o) fills an Object3D (position/rotation/scale) and returns false to skip
function scatter(parent, geo, material, n, fn, { cast = true, receive = true } = {}) {
  const im = new THREE.InstancedMesh(geo, material, n), o = new THREE.Object3D(); let k = 0;
  for (let i = 0; i < n * 4 && k < n; i++) { o.position.set(0, 0, 0); o.rotation.set(0, 0, 0); o.scale.set(1, 1, 1); if (fn(i, o) === false) continue; o.updateMatrix(); im.setMatrixAt(k++, o.matrix); }
  im.count = k; im.castShadow = cast; im.receiveShadow = receive; parent.add(im); return im;
}
const merged = (parts, material, opts) => mesh(mergeGeometries(parts), material, opts);
const G = (geo, x, y, z, rx = 0, ry = 0, rz = 0, s = null) => { const g = geo.clone(); if (s) g.scale(...s); if (rx) g.rotateX(rx); if (rz) g.rotateZ(rz); if (ry) g.rotateY(ry); g.translate(x, y, z); return g; };
function lineMesh(points, r, material, sides = 4) { // a thin tube through points (wires, ropes)
  const curve = new THREE.CatmullRomCurve3(points); return mesh(new THREE.TubeGeometry(curve, Math.max(4, points.length * 3), r, sides, false), material, { cast: false }); }

// ================= PROPS =================
// a two-wheeled expedition cart: box body under a tarp, two spoked wheels, an A-frame tow bar to a hitch at the walker's belt.
// origin = the middle of the axle on the ground; the tow bar points along +z; userData.wheels spin with distance.
export function makeCart() {
  const g = new THREE.Group(), body = sm('#2c3a4a', 0.6), tarp = sm('#c9772e', 0.85), steel = sm('#8a9096', 0.35, { metal: 0.6 }), tyre = sm('#1c1c1e', 0.8);
  const R = 0.33; g.userData.R = R;
  at(mesh(rbox(0.74, 0.34, 1.0, 0.04), body), 0, R + 0.12, 0.05, g);
  at(mesh(rbox(0.7, 0.2, 0.92, 0.07), tarp), 0, R + 0.38, 0.05, g);
  for (const z of [-0.2, 0.25]) at(mesh(box(0.76, 0.025, 0.04), sm('#1c1c1c', 0.7), { cast: false }), 0, R + 0.4, z + 0.05, g);
  at(mesh(rbox(0.3, 0.16, 0.2, 0.03), sm('#3e4a2c', 0.8)), 0.15, R + 0.53, -0.2, g);    // a duffel bag on top
  at(mesh(cyl(0.012, 0.012, 0.86, 6), steel), 0, R, 0, g).rotation.z = Math.PI / 2;
  const wheels = [];
  for (const s of [-1, 1]) { const w = at(new THREE.Group(), 0.43 * s, R, 0, g);
    const t = mesh(new THREE.TorusGeometry(R - 0.035, 0.035, 6, 18), tyre); t.rotation.y = Math.PI / 2; w.add(t);
    for (let k = 0; k < 6; k++) { const sp = mesh(box(0.012, (R - 0.05) * 2, 0.012), steel, { cast: false }); sp.rotation.x = (k / 6) * Math.PI; w.add(sp); }
    at(mesh(cyl(0.04, 0.04, 0.06, 8), steel), 0, 0, 0, w).rotation.z = Math.PI / 2; wheels.push(w); }
  // tow bar: two arms from the front corners to a hitch point; built along +z, the hitch at local (0, hitchY, L)
  const L = 1.25; g.userData.L = L;
  const arms = new THREE.Group(); arms.position.set(0, R + 0.1, 0.5); g.add(arms); g.userData.arms = arms;
  for (const s of [-1, 1]) { const a = mesh(cyl(0.016, 0.016, 1, 6), steel); a.userData.s = s; arms.add(a); }
  g.userData.wheels = wheels; return g;
}
// pose a cart behind a walker: hitch = world point at his back belt, heading = his facing yaw, dist = distance walked
export function poseCart(cart, hitch, yaw, groundY, dist) {
  const R = cart.userData.R, L = cart.userData.L, f = V(Math.sin(yaw), 0, Math.cos(yaw));
  const axle = hitch.clone().addScaledVector(f, -(L + 0.5 - 0.05)); axle.y = groundY(axle.x, axle.z);
  cart.visible = true; cart.position.copy(axle); cart.rotation.order = 'YXZ';
  const pitch = Math.atan2((groundY(axle.x + f.x * 0.6, axle.z + f.z * 0.6) - axle.y), 0.6); cart.rotation.set(-pitch, yaw, 0);
  cart.userData.wheels.forEach(w => w.rotation.x = dist / R);
  // aim the tow arms at the hitch, from the front corners of the body
  cart.updateMatrixWorld(true); const arms = cart.userData.arms, hl = arms.worldToLocal(hitch.clone());
  arms.children.forEach(a => { const s = a.userData.s, A = V(0.3 * s, 0, 0), D = hl.clone().sub(A), len = D.length();
    a.position.copy(A).addScaledVector(D, 0.5); a.scale.set(1, len, 1); a.quaternion.setFromUnitVectors(V(0, 1, 0), D.normalize()); });
}
// a backpack, added to a character's body (worn on the back, below the hood)
export function addBackpack(P, col = '#3c4a3a') {
  const g = new THREE.Group(), m = sm(col, 0.85), d = sm(shade(col, -0.06), 0.85), strap = sm('#1e1e1e', 0.7);
  at(mesh(rbox(0.42, 0.44, 0.2, 0.05), m), 0, 0.29, -0.255, g);
  at(mesh(rbox(0.36, 0.14, 0.06, 0.03), d), 0, 0.17, -0.37, g);
  at(mesh(rbox(0.44, 0.1, 0.12, 0.04), sm('#c9772e', 0.85)), 0, 0.555, -0.25, g);    // a rolled mat on top
  for (const s of [-1, 1]) { at(mesh(box(0.06, 0.02, 0.3), strap, { cast: false }), 0.13 * s, 0.655, -0.02, g); at(mesh(box(0.06, 0.4, 0.02), strap, { cast: false }), 0.13 * s, 0.45, 0.175, g); }
  at(mesh(box(0.58, 0.05, 0.33), strap, { cast: false }), 0, 0.06, 0, g);   // hip belt
  P.body.add(g); P.pack = g; return g;
}
// a hip belt with a hitch ring at the back, for pulling the cart
export function addHarness(P) { const g = new THREE.Group(), strap = sm('#1e1e1e', 0.7);
  at(mesh(box(0.585, 0.055, 0.32), strap, { cast: false }), 0, 0.07, 0, g); at(mesh(rbox(0.08, 0.07, 0.06, 0.02), sm('#8a9096', 0.35, { metal: 0.6 })), 0, 0.07, -0.175, g);
  P.body.add(g); P.harness = g; return g; }
// a pickup truck (origin: on the ground under the middle of the rear axle line; faces +z), driver seat on the left (-x)
export function makePickup(col = '#d9d6cf') {
  const g = new THREE.Group(), paint = sm(col, 0.4, { metal: 0.3 }), dark = sm('#1d2024', 0.6), glass = new THREE.MeshStandardMaterial({ color: '#3a4a58', roughness: 0.1, metalness: 0.3, transparent: true, opacity: 0.3, depthWrite: false }), tyre = sm('#1a1a1a', 0.85), chrome = sm('#c8ccd0', 0.25, { metal: 0.8 });
  // lower body in three parts so the cab section is open inside (the driver's legs sit in a footwell, not inside a solid block)
  at(mesh(rbox(1.86, 0.62, 2.35, 0.08), paint), 0, 0.72, -0.075, g);            // under the bed
  at(mesh(rbox(1.86, 0.62, 0.93, 0.08), paint), 0, 0.72, 3.385, g);             // engine bay
  for (const s of [-1, 1]) at(mesh(box(0.09, 0.62, 1.98), paint), 0.887 * s, 0.72, 2.01, g);   // door bottoms
  at(mesh(box(1.7, 0.04, 1.9), dark, { cast: false }), 0, 0.37, 2.01, g);        // cab floor
  at(mesh(box(1.5, 0.19, 0.32), sm('#2a2a2c', 0.8), { cast: false }), 0, 0.485, 1.77, g);   // bench seat cushion
  // the cab is a hollow shell (door panels, pillars, roof, see-through glass) so the driver can be seen inside
  for (const s of [-1, 1]) { at(mesh(box(0.07, 0.16, 1.9), paint), 0.865 * s, 1.1, 2.0, g); at(mesh(box(0.02, 0.44, 1.74), glass, { cast: false }), 0.88 * s, 1.4, 2.0, g);
    for (const z of [1.08, 2.92]) at(mesh(box(0.08, 0.5, 0.1), paint), 0.86 * s, 1.4, z, g); }
  at(mesh(box(1.8, 0.66, 0.08), paint), 0, 1.35, 1.05, g);                        // back wall of the cab
  at(mesh(box(1.8, 0.16, 0.08), paint), 0, 1.1, 2.96, g);                         // scuttle under the windscreen
  at(mesh(box(1.66, 0.48, 0.02), glass, { cast: false }), 0, 1.4, 2.98, g).rotation.x = -0.3;    // windscreen
  at(mesh(box(1.7, 0.06, 0.4), sm('#1d2024', 0.6), { cast: false }), 0, 1.2, 2.75, g);            // dashboard
  at(mesh(rbox(1.84, 0.1, 1.98, 0.04), paint), 0, 1.66, 2.0, g);                // roof
  for (const s of [-1, 1]) at(mesh(box(0.08, 0.45, 2.1), paint), 0.89 * s, 1.24, -0.3, g);   // bed sides
  at(mesh(box(1.86, 0.45, 0.08), paint), 0, 1.24, -1.3, g);                      // tailgate
  at(mesh(box(1.7, 0.04, 2.1), dark, { cast: false }), 0, 1.04, -0.3, g);           // bed floor
  at(mesh(box(1.7, 0.3, 0.1), chrome), 0, 0.62, 3.86, g); at(mesh(box(1.5, 0.28, 0.06), dark), 0, 0.92, 3.86, g);   // bumper, grille
  for (const s of [-1, 1]) at(mesh(box(0.3, 0.14, 0.04), glow('#fff6dc', 0.6)), 0.68 * s, 0.95, 3.87, g);
  for (const s of [-1, 1]) at(mesh(box(0.22, 0.2, 0.04), glow('#c02020', 0.4)), 0.8 * s, 1.1, -1.35, g);
  const wheels = [];
  for (const z of [0, 3.0]) for (const s of [-1, 1]) { const w = at(new THREE.Group(), 0.86 * s, 0.4, z, g); const t = mesh(cyl(0.4, 0.4, 0.28, 14), tyre); t.rotation.z = Math.PI / 2; w.add(t);
    const hub = mesh(cyl(0.2, 0.2, 0.3, 10), chrome); hub.rotation.z = Math.PI / 2; w.add(hub); wheels.push(w); }
  g.userData.wheels = wheels; g.userData.seat = V(0.42, 0.72, 1.85); g.userData.glass = glass; return g;
}
// a support boat (a white motor cruiser), origin at the waterline amidships, bow along +z
export function makeBoat(col = '#f2f2ee', stripe = '#1f5a8c') {
  const g = new THREE.Group(), hull = sm(col, 0.45), st = sm(stripe, 0.5), dark = sm('#20262c', 0.3, { metal: 0.3 }), rail = sm('#c8ccd0', 0.3, { metal: 0.8 });
  const sh = new THREE.Shape(); sh.moveTo(-1.4, -4.2); sh.lineTo(1.4, -4.2); sh.lineTo(1.45, 1.5); sh.quadraticCurveTo(1.2, 3.8, 0, 5.0); sh.quadraticCurveTo(-1.2, 3.8, -1.45, 1.5); sh.closePath();
  const hg = new THREE.ExtrudeGeometry(sh, { depth: 1.5, bevelEnabled: true, bevelSize: 0.12, bevelThickness: 0.12, bevelSegments: 1 }); hg.rotateX(Math.PI / 2); hg.translate(0, 0.9, 0);
  at(mesh(hg, hull), 0, 0, 0, g);
  const sg = new THREE.ExtrudeGeometry(sh, { depth: 0.16, bevelEnabled: false }); sg.rotateX(Math.PI / 2); sg.scale(1.04, 1, 1.01); sg.translate(0, 0.5, 0); at(mesh(sg, st, { cast: false }), 0, 0, 0, g);
  at(mesh(rbox(2.2, 1.1, 3.2, 0.12), hull), 0, 1.45, -0.6, g);                    // cabin
  at(mesh(box(2.24, 0.42, 2.6), dark), 0, 1.6, -0.5, g);                          // windows band
  at(mesh(rbox(2.3, 0.1, 3.4, 0.04), hull), 0, 2.05, -0.6, g);
  at(mesh(cyl(0.05, 0.05, 1.1, 6), rail), 0, 2.6, -1.2, g); at(mesh(box(0.5, 0.06, 0.06), rail), 0, 3.05, -1.2, g);   // mast
  for (const s of [-1, 1]) for (let k = 0; k < 6; k++) at(mesh(cyl(0.02, 0.02, 0.4, 5), rail, { cast: false }), 1.3 * s, 1.1, -3.6 + k * 1.2, g);
  for (const s of [-1, 1]) at(mesh(box(0.03, 0.03, 7.4), rail, { cast: false }), 1.3 * s, 1.3, -0.6, g);
  return g;
}
// a pulk (expedition sledge), origin at the middle of its runners, front along +z; userData.front = trace attach point (local)
export function makePulk(col = '#c23a2b') {
  const g = new THREE.Group(), shell = sm(shade(col, -0.05), 0.45), cover = sm(col, 0.8), strap = sm('#1c1c1c', 0.7);
  at(mesh(rbox(0.55, 0.22, 1.7, 0.08), shell), 0, 0.11, 0, g); const nose = at(mesh(rbox(0.55, 0.2, 0.4, 0.09), shell), 0, 0.18, 0.92, g); nose.rotation.x = -0.5;
  at(mesh(rbox(0.5, 0.18, 1.5, 0.08), cover), 0, 0.27, -0.05, g);
  for (const z of [-0.5, 0, 0.5]) at(mesh(box(0.56, 0.03, 0.05), strap, { cast: false }), 0, 0.3, z, g);
  g.userData.front = V(0, 0.22, 1.05); return g;
}
// small hand flag on a stick (origin at the bottom of the stick, stick along +y)
export function makeHandFlag() { const g = new THREE.Group();
  at(mesh(cyl(0.008, 0.008, 0.55, 5), sm('#e8e2d6', 0.7), { cast: false }), 0, 0.275, 0, g);
  const f = at(mesh(new THREE.PlaneGeometry(0.3, 0.15, 6, 1), texMat(TEX.flag, 0.8, { side: THREE.DoubleSide }), { cast: false }), 0.155, 0.47, 0, g); g.userData.cloth = f; return g; }
// a parked hatchback (origin on the ground, middle; faces +x)
function makeCar(col, seed) { const g = new THREE.Group(), p = sm(col, 0.4, { metal: 0.3 }), glass = sm('#2a3440', 0.15, { metal: 0.3 }), tyre = sm('#1a1a1a', 0.85);
  at(mesh(rbox(3.9, 0.6, 1.7, 0.12), p), 0, 0.58, 0, g); at(mesh(rbox(2.3, 0.55, 1.56, 0.14), p), -0.25, 1.1, 0, g); at(mesh(box(2.2, 0.36, 1.6), glass), -0.25, 1.12, 0, g);
  for (const x of [-1.25, 1.25]) for (const s of [-1, 1]) { const t = at(mesh(cyl(0.3, 0.3, 0.2, 12), tyre), x, 0.3, 0.78 * s, g); t.rotation.x = Math.PI / 2; }
  for (const s of [-1, 1]) at(mesh(box(0.04, 0.12, 0.3), glow('#fff4d8', 0.3)), 1.95, 0.7, 0.55 * s, g);
  return g; }
function makeLamp(h = 5.2) { const g = new THREE.Group(), m = sm('#2c3034', 0.5, { metal: 0.4 });
  at(mesh(cyl(0.06, 0.08, h, 8), m), 0, h / 2, 0, g); const arm = at(mesh(box(0.08, 0.08, 0.9), m), 0, h - 0.05, 0.4, g);
  const head = at(mesh(rbox(0.3, 0.12, 0.5, 0.03), m), 0, h - 0.12, 0.85, g); const lens = at(mesh(box(0.24, 0.03, 0.4), glow('#ffd9a0', 0.0)), 0, h - 0.19, 0.85, g); g.userData.lens = lens; return g; }

// ================= SETS =================
export const S = {};   // name -> group
export const H = {};   // name -> walkable height (x, z)

// ---------- HULL: a terraced street ----------
// The street runs along x. Terraces of two-storey red-brick houses face it on both sides (facades at z = -5 and z = +5),
// pavements at y = 0, the road 0.12 lower. Mum's house is house 0 on the north side: its door at MUMDOOR.
export const HW = 4.8, FACADE = -5, MUMDOOR = V(-1.4, 0.15, -5);
H.street = (x, z) => { if (Math.abs(x - MUMDOOR.x) < 0.66 && z > FACADE - 1.9 && z < FACADE + 0.45) return 0.15; return Math.abs(z) < 3 ? -0.12 : 0; };
function makeHouse(seed, o = {}) {
  const g = new THREE.Group(), r = rng(seed);
  const painted = o.painted, brickM = painted ? sm(painted, 0.9) : texMat(TEX.brick, 0.92, { color: new THREE.Color(o.tint || '#ffffff') });
  const white = sm('#f1efe9', 0.6), stone = sm('#d9d2c2', 0.85), glassM = o.glass, doorC = o.door || '#2a3d6a';
  const dx = -1.4, DW = 1.1, x0 = dx - DW / 2, x1 = dx + DW / 2, TOPD = 2.05;
  if (o.open) { // a real doorway: the front wall has a hole, and a hallway lies behind it (a box seen from inside)
    at(mesh(new THREE.BoxGeometry(HW, 5.4, 3.7), brickM), 0, 2.7, -5.15, g);   // the house behind the hall
    const slab = (xa, xb, ya, yb) => at(mesh(new THREE.BoxGeometry(xb - xa, yb - ya, 0.3), brickM), (xa + xb) / 2, (ya + yb) / 2, -0.15, g);
    slab(-HW / 2, x0, 0, 5.4); slab(x1, HW / 2, 0, 5.4); slab(x0, x1, TOPD, 5.4); slab(x0, x1, 0, 0.15);
    const hall = new THREE.MeshStandardMaterial({ color: '#d6c2a0', roughness: 0.9, side: THREE.BackSide, emissive: new THREE.Color('#ffcf90'), emissiveIntensity: 0.12 });
    // the hall: a box seen from inside, 3 m deep, with no front face (so a camera inside can look out through the door)
    const none = new THREE.MeshBasicMaterial({ visible: false });
    at(mesh(new THREE.BoxGeometry(1.6, 2.3, 3.0), [hall, hall, hall, hall, none, hall], { cast: false }), dx, 0.15 + 1.15, -0.3 - 1.5, g);
    at(mesh(box(0.3, 0.02, 0.12), sm('#8a6a4a', 0.8), { cast: false }), dx + 0.6, 1.0, -3.3 + 0.06, g);   // a little shelf inside
    at(mesh(box(0.5, 0.7, 0.04), sm('#6a5038', 0.7), { cast: false }), dx + 0.79, 1.55, -2.4, g).rotation.y = -Math.PI / 2;   // a picture on the wall
    at(mesh(box(0.42, 0.58, 0.02), sm('#c9b48a', 0.8), { cast: false }), dx + 0.762, 1.55, -2.4, g).rotation.y = -Math.PI / 2;
    g.userData.hallMat = hall;
  } else at(mesh(new THREE.BoxGeometry(HW, 5.4, 7), brickM), 0, 2.7, -3.5, g);
  // roof: a prism along x, slate
  const rs = new THREE.Shape([new THREE.Vector2(-3.75, 0), new THREE.Vector2(3.75, 0), new THREE.Vector2(0, 1.9)]);
  const rg = new THREE.ExtrudeGeometry(rs, { depth: HW + 0.02, bevelEnabled: false }); rg.rotateY(Math.PI / 2); rg.translate(-(HW + 0.02) / 2, 5.4, -3.5);
  at(mesh(rg, texMat(TEX.slate, 0.8)), 0, 0, 0, g);
  at(mesh(box(HW + 0.02, 0.12, 0.16), sm('#22262a', 0.6)), 0, 5.38, 0.06, g);   // gutter
  // chimney on the left party wall
  at(mesh(new THREE.BoxGeometry(0.62, 1.3, 0.95), brickM), -HW / 2, 7.1, -3.5, g); at(mesh(box(0.7, 0.08, 1.02), stone), -HW / 2, 7.78, -3.5, g);
  for (const z of [-3.75, -3.25]) at(mesh(cyl(0.09, 0.11, 0.36, 8), sm('#a8583a', 0.8)), -HW / 2, 8.0, z, g);
  // door (x = -1.4): white surround, fanlight, a stone step; the door leaf swings inwards on a hinge (userData.door)
  for (const s of [-1, 1]) at(mesh(box(0.12, 2.45, 0.1), white), dx + (DW / 2 + 0.06) * s, 1.22, 0.04, g);
  at(mesh(box(DW + 0.36, 0.14, 0.14), white), dx, 2.5, 0.05, g);
  if (!o.open) at(mesh(box(DW, TOPD - 0.15, 0.1), sm('#1a1a1a', 0.9)), dx, (TOPD + 0.15) / 2, -0.06, g);   // dark reveal behind the leaf
  at(mesh(box(DW, 0.3, 0.03), glassM), dx, TOPD + 0.17, 0.0, g);
  const hinge = at(new THREE.Group(), x0 + 0.02, 0.15, -0.06, g);
  const leaf = at(new THREE.Group(), DW / 2 - 0.02, 0, 0, hinge); at(mesh(rbox(DW - 0.04, TOPD - 0.17, 0.06, 0.015), sm(doorC, 0.45)), 0, (TOPD - 0.17) / 2, 0, leaf);
  for (const y of [0.5, 1.3]) at(mesh(box(DW - 0.3, 0.5, 0.02), sm(shade(doorC, -0.04), 0.5), { cast: false }), 0, y, 0.035, leaf);
  at(mesh(cyl(0.025, 0.025, 0.05, 8), sm('#c8a848', 0.3, { metal: 0.8 }), { cast: false }), DW / 2 - 0.14, 0.95, 0.06, leaf).rotation.x = Math.PI / 2;
  at(mesh(box(0.16, 0.06, 0.02), sm('#c8a848', 0.3, { metal: 0.8 }), { cast: false }), 0, 1.05, 0.04, leaf);
  g.userData.door = hinge;
  at(mesh(box(DW + 0.3, 0.15, 0.45), stone), dx, 0.075, 0.225, g);
  // ground-floor bay window (x = +0.9)
  const bx = 0.9; at(mesh(box(2.3, 0.4, 0.62), stone), bx, 0.2, 0.31, g);
  at(mesh(box(2.2, 2.1, 0.58), white), bx, 1.45, 0.29, g);
  for (const k of [-1, 0, 1]) at(mesh(box(0.6, 1.6, 0.04), glassM), bx + k * 0.68, 1.5, 0.6, g);
  for (const s of [-1, 1]) at(mesh(box(0.04, 1.6, 0.42), glassM), bx + 1.105 * s, 1.5, 0.3, g);
  const br = at(mesh(box(2.4, 0.12, 0.8), sm('#3a3e44', 0.7)), bx, 2.58, 0.3, g); br.rotation.x = 0.28;
  // upper sash windows
  for (const wx of [dx, bx]) { at(mesh(box(1.1, 1.5, 0.06), white), wx, 4.25, 0.02, g); at(mesh(box(0.94, 0.64, 0.04), glassM), wx, 4.6, 0.05, g); at(mesh(box(0.94, 0.64, 0.04), glassM), wx, 3.9, 0.05, g);
    at(mesh(box(1.25, 0.1, 0.16), stone), wx, 3.45, 0.08, g); at(mesh(box(1.25, 0.16, 0.08), stone), wx, 5.05, 0.04, g); }
  if (r() < 0.3) { const d = at(mesh(cyl(0.28, 0.28, 0.06, 14), sm('#d8d8d8', 0.4)), 1.9, 4.7, 0.12, g); d.rotation.x = 1.2; }   // satellite dish
  if (o.bin) { const b = at(new THREE.Group(), dx + 0.95, 0, 0.45, g); at(mesh(rbox(0.58, 1.0, 0.7, 0.04), sm(o.bin, 0.6)), 0, 0.52, 0, b); at(mesh(rbox(0.62, 0.06, 0.76, 0.02), sm(shade(o.bin, -0.05), 0.6)), 0, 1.04, 0, b); }
  return g;
}
function buildStreet(scene) {
  const g = new THREE.Group(); scene.add(g); S.street = g; g.visible = false;
  // window glass: dark by day; warm at dusk (userData.glass.emissiveIntensity)
  const glassM = new THREE.MeshStandardMaterial({ color: '#3a4652', roughness: 0.1, metalness: 0.4, emissive: new THREE.Color('#ffb868'), emissiveIntensity: 0 });
  g.userData.glass = glassM;
  // road, kerbs, pavements
  const road = at(mesh(new THREE.PlaneGeometry(200, 6), texMat(TEX.asphalt, 0.95), { cast: false }), 0, -0.12, 0, g); road.rotation.x = -Math.PI / 2; TEX.asphalt.repeat.set(30, 1);
  for (const s of [-1, 1]) { const pv = at(mesh(new THREE.PlaneGeometry(200, 2), texMat(TEX.paving, 0.9), { cast: false }), 0, 0, 4 * s, g); pv.rotation.x = -Math.PI / 2;
    at(mesh(box(200, 0.14, 0.18), sm('#a8a49c', 0.85), { cast: false }), 0, -0.05, 3.0 * s, g); }
  for (let x = -96; x < 96; x += 3) at(mesh(box(1.4, 0.005, 0.1), sm('#e8e6e0', 0.6), { cast: false }), x, -0.115, 0, g);   // centre line
  const houses = []; const DOORS = ['#2a3d6a', '#7a1f24', '#1f4a34', '#1a1a1a', '#6a5a8a', '#2a5a7a', '#8a6a2a'], BINS = ['#2a4a2a', '#2c2c2e', '#3a5a8a', null, null];
  for (let i = -9; i <= 9; i++) for (const side of [-1, 1]) {
    const r = rng(500 + i * 7 + side * 3), painted = r() < 0.18 ? ['#e6dcc6', '#ece8de', '#d8cdb4'][Math.floor(r() * 3)] : null;
    const h = makeHouse(900 + i * 13 + side, { painted, tint: ['#ffffff', '#f2e2d8', '#e8d4c6', '#f8ece2'][Math.floor(r() * 4)], door: i === 0 && side === -1 ? '#1f4a34' : DOORS[Math.floor(r() * DOORS.length)], glass: glassM, open: i === 0 && side === -1, bin: i === 0 && side === -1 ? null : BINS[Math.floor(r() * BINS.length)] });
    h.position.set(i * HW, 0, 5 * side); h.rotation.y = side === -1 ? 0 : Math.PI; g.add(h); houses.push({ i, side, h }); }
  g.userData.mum = houses.find(o => o.i === 0 && o.side === -1).h;
  // street lamps
  const lamps = [];
  for (let x = -35; x <= 35; x += 14) for (const s of [-1, 1]) { const l = makeLamp(); l.position.set(x + (s > 0 ? 7 : 0), 0, 3.35 * s); l.rotation.y = s > 0 ? Math.PI : 0; g.add(l); lamps.push(l); }
  g.userData.lamps = lamps;
  // parked cars, kept clear of the stretch in front of mum's house
  const CARS = ['#8a1f22', '#c8c8c4', '#1f3a5a', '#2a2a2c', '#5a6a72', '#e2e0da', '#3a5a3a'];
  [[-30, -1], [-21.5, -1], [-12, 1], [-26, 1], [14, -1], [22, -1], [31, 1], [19, 1], [-40, 1], [40, -1]].forEach(([x, s], k) => { const c = makeCar(CARS[k % CARS.length], k); c.position.set(x, -0.12, 2.0 * s); c.rotation.y = s > 0 ? Math.PI : 0; g.add(c); });
  // the homecoming dressing: bunting across the street, flags from windows, the banner on mum's house (userData.party)
  const party = new THREE.Group(); g.add(party); g.userData.party = party;
  const red = sm('#C8102E', 0.7), wht = sm('#f4f2ec', 0.7), blu = sm('#012169', 0.7), cord = sm('#e8e4dc', 0.7);
  for (const [x0, x1] of [[-12, -4], [-4, 4], [4, 12], [-20, -12], [12, 20]]) {
    const A = V(x0, 5.22, -5.05), B = V(x1, 5.22, 5.05), pts = []; for (let k = 0; k <= 10; k++) { const u = k / 10, p = A.clone().lerp(B, u); p.y -= Math.sin(Math.PI * u) * 0.9; pts.push(p); }
    party.add(lineMesh(pts, 0.012, cord));
    const curve = new THREE.CatmullRomCurve3(pts); const tri = new THREE.BufferGeometry(); tri.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-0.14, 0, 0, 0.14, 0, 0, 0, -0.3, 0]), 3)); tri.computeVertexNormals();
    for (let k = 1; k < 26; k++) { const u = k / 26, p = curve.getPoint(u), tg = curve.getTangent(u); const f = mesh(tri, [red, wht, blu][k % 3], { cast: false }); f.material = f.material.clone(); f.material.side = THREE.DoubleSide; f.position.copy(p); f.lookAt(p.clone().add(V(-tg.z, 0, tg.x))); f.rotateZ(0); party.add(f); }
  }
  const flagM = texMat(TEX.flag, 0.8, { side: THREE.DoubleSide });
  for (const [x, z, s] of [[-4.8 + 0.9, -5, 1], [9.6 - 1.4, -5, 1], [-14.4 + 0.9, -5, 1], [4.8 - 1.4, 5, -1], [-9.6 + 0.9, 5, -1], [14.4 + 0.9, 5, -1]]) {
    const pole = at(new THREE.Group(), x, 5.15, z + 0.05 * s, party); pole.rotation.x = 0.75 * s;
    at(mesh(cyl(0.02, 0.02, 1.6, 6), sm('#e8e2d6', 0.6), { cast: false }), 0, 0.8, 0, pole);
    const fm = at(mesh(new THREE.PlaneGeometry(1.0, 0.5, 8, 1), flagM, { cast: false }), 0.5, 1.3, 0, pole); fm.rotation.y = Math.PI / 2 * 0; fm.userData.wave = true; }
  const ban = at(mesh(new THREE.PlaneGeometry(4.3, 0.52), texMat(TEX.banner, 0.85), { cast: false }), 0, 3.12, -5 + 0.035, party);
  g.userData.banner = ban;
  // the far ends of the street fade into more terraces
  for (const x of [-100, 100]) at(mesh(new THREE.BoxGeometry(4, 9, 30), sm('#8a5a48', 0.9)), x, 4.5, 0, g);
  return g;
}

// ---------- PATAGONIA: the road north out of Punta Arenas ----------
// The road runs along z (north = -z), centred on x = 0, 7 m wide. The Strait of Magellan lies to the east (x > 60).
// The town is to the south (z > 20). Further north the road climbs a long hill (the storm shot, z < -380).
export const ROAD_W = 7;
const roadH = z => 18 * sstep(-380, -620, z) + 0.6 * Math.sin(z / 70);
H.pata = (x, z) => { const ax = Math.abs(x); let h = roadH(z) + (1.6 * Math.sin(x / 37 + z / 53) + 1.0 * Math.sin(x / 21 - z / 31) + 0.6 * vnoise(x / 9, z / 9)) * sstep(6, 30, ax) - 0.12 * sstep(3.5, 4.6, ax) * (1 - sstep(5.5, 7, ax));
  if (x > 45) h -= (x - 45) * 0.14; return h; };
function buildPata(scene) {
  const g = new THREE.Group(); scene.add(g); S.pata = g; g.visible = false; const r = rng(1101);
  const grassA = C('#b8a060'), grassB = C('#8f8a52'), grassC = C('#c9b27a'), gravel = C('#8e8676'), sand = C('#bfae8a');
  g.add(terrainMesh(0, -300, 640, 1260, 160, 315, H.pata, (x, z, h) => { const ax = Math.abs(x); if (ax < 5.2) return gravel.clone(); if (x > 52 && h < 0.5) return sand.clone();
    return mix(mix(grassA, grassB, vnoise(x / 23, z / 23)), grassC, vnoise(x / 7 + 3, z / 7) * 0.6); }));
  // the road (asphalt, following the terrain), with a dashed centre line
  const rg = new THREE.PlaneGeometry(ROAD_W, 1200, 2, 600); rg.rotateX(-Math.PI / 2); const rp = rg.attributes.position;
  for (let i = 0; i < rp.count; i++) { const z = rp.getZ(i) - 300; rp.setY(i, roadH(z) + 0.035); rp.setZ(i, z); } rg.computeVertexNormals();
  const tex = TEX.asphalt.clone(); tex.needsUpdate = true; tex.repeat.set(1, 200);
  at(mesh(rg, texMat(tex, 0.95), { cast: false }), 0, 0, 0, g);
  scatter(g, box(0.14, 0.01, 3), sm('#eeeae0', 0.6), 100, (i, o) => { const z = 280 - i * 12; if (z < -890) return false; o.position.set(0, roadH(z) + 0.045, z); o.rotation.x = Math.atan2(roadH(z - 1) - roadH(z + 1), 2) * -1; }, { cast: false });
  for (const s of [-1, 1]) scatter(g, box(0.12, 0.01, 6), sm('#eeeae0', 0.6), 200, (i, o) => { const z = 290 - i * 6; if (z < -890) return false; o.position.set(3.3 * s, roadH(z) + 0.045, z); }, { cast: false });
  // grass tussocks (coirón)
  const tuft = new THREE.ConeGeometry(0.22, 0.42, 5); tuft.translate(0, 0.18, 0);
  scatter(g, tuft, fl('#c2a862', 0.95), 5000, (i, o) => { const x = (r() - 0.5) * 240, z = 120 - r() * 860; if (Math.abs(x) < 5.6 || x > 55) return false; o.position.set(x, H.pata(x, z), z); const s = 0.6 + r() * 0.9; o.scale.set(s, s * (0.7 + r() * 0.6), s); o.rotation.y = r() * 6; }, { cast: false });
  scatter(g, new THREE.IcosahedronGeometry(0.4, 0), fl('#6a6a3a', 0.95), 900, (i, o) => { const x = (r() - 0.5) * 240, z = 120 - r() * 860; if (Math.abs(x) < 6 || x > 55) return false; o.position.set(x, H.pata(x, z) + 0.1, z); const s = 0.5 + r() * 1.2; o.scale.set(s * 1.4, s * 0.6, s); }, { cast: false });
  // sheep fence: posts and wires either side of the road
  for (const s of [-1, 1]) {
    scatter(g, box(0.1, 1.1, 0.1), sm('#6a5a44', 0.9), 260, (i, o) => { const z = 60 - i * 5; if (z < -900) return false; const x = 11 * s; o.position.set(x, H.pata(x, z) + 0.5, z); o.rotation.z = (r() - 0.5) * 0.08; });
    for (let z0 = 60; z0 > -890; z0 -= 50) for (const y of [0.45, 0.8]) { const pts = []; for (let k = 0; k <= 10; k++) { const z = z0 - k * 5; pts.push(V(11 * s, H.pata(11 * s, z) + y, z)); } g.add(lineMesh(pts, 0.008, sm('#9a9a96', 0.5, { metal: 0.5 }), 3)); }
  }
  // wind-bent trees (the westerly bends them to the east)
  const trunkM = sm('#5a4a3a', 0.9), leafM = fl('#4a5a2c', 0.9);
  for (let k = 0; k < 26; k++) { const x = (r() < 0.5 ? -1 : 1) * (16 + r() * 50), z = 40 - r() * 700; if (x > 50) continue; const t = at(new THREE.Group(), x, H.pata(x, z), z, g); const s = 0.8 + r() * 0.8; t.scale.setScalar(s);
    const a = at(mesh(cyl(0.12, 0.2, 2.2, 6), trunkM), 0.35, 1.0, 0, t); a.rotation.z = -0.4; const b = at(mesh(cyl(0.08, 0.12, 1.8, 6), trunkM), 1.25, 2.3, 0, t); b.rotation.z = -1.0;
    const c = at(mesh(new THREE.IcosahedronGeometry(1, 1), leafM), 2.0, 2.65, 0, t); c.scale.set(1.9, 0.55, 1.0); }
  // sheep grazing to the east
  const wool = fl('#ece6d6', 0.95), face = sm('#2a2622', 0.8);
  for (let k = 0; k < 14; k++) { const x = 18 + r() * 30, z = -40 - r() * 240, y = H.pata(x, z); const sh = at(new THREE.Group(), x, y, z, g); sh.rotation.y = r() * 6;
    at(mesh(rbox(0.9, 0.55, 0.55, 0.18), wool), 0, 0.62, 0, sh); at(mesh(rbox(0.28, 0.3, 0.24, 0.06), face), 0.55, 0.62 + (r() < 0.6 ? -0.18 : 0.05), 0, sh);
    for (const [lx, lz] of [[-0.3, -0.15], [-0.3, 0.15], [0.3, -0.15], [0.3, 0.15]]) at(mesh(box(0.08, 0.36, 0.08), face), lx, 0.18, lz, sh); }
  // the strait: water to the east and the hills of Tierra del Fuego far across it
  const water = at(mesh(new THREE.PlaneGeometry(3000, 3000), sm('#4f6f84', 0.25, { metal: 0.1 }), { cast: false }), 1560, -1.6, -300, g); water.rotation.x = -Math.PI / 2;
  for (let k = 0; k < 14; k++) { const m = at(mesh(new THREE.ConeGeometry(120 + r() * 140, 30 + r() * 40, 6), fl('#6a7a86', 0.95), { cast: false }), 1400 + r() * 300, -2, 400 - k * 160, g); m.scale.z = 2.2; }
  // the Andes to the west, snow on the peaks
  const rock = fl('#6a6e78', 0.9), snow = fl('#f2f4f6', 0.7);
  for (let k = 0; k < 22; k++) { const x = -420 - r() * 500, z = 300 - k * 90 - r() * 60, hgt = 120 + r() * 200, rad = 150 + r() * 160; const m = at(new THREE.Group(), x, -4, z, g);
    at(mesh(new THREE.ConeGeometry(rad, hgt, 6), rock, { cast: false }), 0, hgt / 2, 0, m); at(mesh(new THREE.ConeGeometry(rad * 0.36, hgt * 0.36, 6), snow, { cast: false }), 0, hgt * 0.83, 0, m); m.rotation.y = r() * 3; }
  // closer foothills along the storm climb
  for (let k = 0; k < 16; k++) { const x = (r() < 0.5 ? -1 : 1) * (60 + r() * 120), z = -420 - r() * 400, hgt = 30 + r() * 50; at(mesh(new THREE.ConeGeometry(50 + r() * 50, hgt, 6), fl('#7a7458', 0.95)), x, H.pata(x, z) - 3 + hgt / 2, z, g).rotation.y = r() * 3; }
  // Punta Arenas behind (south): bright painted houses with tin roofs, and the shore
  const WALLS = ['#d8443a', '#f0c23a', '#3a7ab8', '#e8e4da', '#5aa06a', '#e8823a', '#c85a8a', '#f4f0e6'], ROOFS = ['#b83a2a', '#3a6a4a', '#8a8e92', '#2a4a6a'];
  for (let k = 0; k < 90; k++) { const x = -70 + r() * 120, z = 30 + r() * 140; if (Math.abs(x) < 9) continue; const w = 5 + r() * 5, d = 6 + r() * 5, h = 3 + r() * (r() < 0.2 ? 6 : 2.5); const y = H.pata(x, z); const hs = at(new THREE.Group(), x, y, z, g); hs.rotation.y = (r() < 0.5 ? 0 : Math.PI / 2) + (r() - 0.5) * 0.1;
    at(mesh(box(w, h, d), sm(WALLS[k % WALLS.length], 0.8)), 0, h / 2, 0, hs);
    const rsh = new THREE.Shape([new THREE.Vector2(-d / 2 - 0.2, 0), new THREE.Vector2(d / 2 + 0.2, 0), new THREE.Vector2(0, 1.4)]); const rgg = new THREE.ExtrudeGeometry(rsh, { depth: w + 0.3, bevelEnabled: false }); rgg.rotateY(Math.PI / 2); rgg.translate(-(w + 0.3) / 2, h, 0);
    at(mesh(rgg, sm(ROOFS[k % ROOFS.length], 0.6, { metal: 0.3 })), 0, 0, 0, hs);
    for (let wi = 0; wi < 2; wi++) at(mesh(box(0.8, 0.9, 0.05), sm('#2a3440', 0.2)), -w / 4 + wi * w / 2, h * 0.55, d / 2 + 0.02, hs); }
  // the city sign (faces north, -z) and a km post
  const sg = at(new THREE.Group(), 9.6, H.pata(9.6, 15), 15, g);
  for (const s of [-1, 1]) at(mesh(cyl(0.05, 0.05, 2.6, 8), sm('#9aa0a4', 0.4, { metal: 0.6 })), 0.9 * s, 1.3, 0, sg);
  at(mesh(box(2.3, 0.72, 0.05), sm('#9aa0a4', 0.4, { metal: 0.6 })), 0, 2.15, 0.0, sg);
  const face2 = at(mesh(new THREE.PlaneGeometry(2.2, 0.66), texMat(TEX.signPA, 0.6), { cast: false }), 0, 2.15, -0.03, sg); face2.rotation.y = Math.PI;
  return g;
}

// ---------- THE DARIEN GAP: a jungle trail ----------
// The trail winds along z (heading -z); trailX(z) is its centre line.
export const trailX = z => 1.2 * Math.sin(z / 9) + 0.6 * Math.sin(z / 4.3);
H.jungle = (x, z) => { const d = Math.abs(x - trailX(z)); return 0.25 * Math.sin(x / 3.1 + z / 4.3) + 0.2 * Math.sin(x / 1.7 - z / 2.9) * sstep(1.2, 3, d) + 0.35 * vnoise(x / 2.5, z / 2.5) * sstep(1.0, 3, d) - 0.08 * (1 - sstep(0.6, 1.2, d)); };
function buildJungle(scene) {
  const g = new THREE.Group(); scene.add(g); S.jungle = g; g.visible = false; const r = rng(2001);
  const mud = C('#4a3a26'), mud2 = C('#5e4a30'), floor = C('#3e4a24'), floor2 = C('#5a5a2a');
  g.add(terrainMesh(0, -10, 80, 120, 120, 180, H.jungle, (x, z) => { const d = Math.abs(x - trailX(z)); if (d < 1.0) return mix(mud, mud2, vnoise(x * 2, z * 2)); return mix(mix(floor, floor2, vnoise(x / 3, z / 3)), mud, 1 - sstep(1.0, 1.6, d)); }));
  const bark = [sm('#5a4c3c', 0.95), sm('#6a6050', 0.95), sm('#4a4034', 0.95)], leaf = [fl('#2f5a26', 0.9), fl('#3c6a2c', 0.9), fl('#24461e', 0.9), fl('#4a7a32', 0.9)];
  const free = (x, z, m) => Math.abs(x - trailX(z)) > m;
  // big rainforest trees with buttress roots and a high canopy
  for (let k = 0; k < 70; k++) { const x = (r() - 0.5) * 60, z = 25 - r() * 90; if (!free(x, z, 2.4)) continue; const y = H.jungle(x, z), t = at(new THREE.Group(), x, y, z, g), hgt = 14 + r() * 10, rad = 0.35 + r() * 0.45, bm = bark[k % 3];
    at(mesh(cyl(rad * 0.7, rad, hgt, 7), bm), 0, hgt / 2, 0, t);
    for (let b = 0; b < 4; b++) { const a = b * 1.57 + r(); const f = at(mesh(box(0.12, 1.4, rad * 2.2), bm), Math.cos(a) * rad * 0.9, 0.6, Math.sin(a) * rad * 0.9, t); f.rotation.y = -a + Math.PI / 2; f.rotation.x = 0; }
    for (let c = 0; c < 5; c++) { const cr = 2.5 + r() * 2.5; at(mesh(new THREE.IcosahedronGeometry(cr, 1), leaf[(k + c) % 4]), (r() - 0.5) * 5, hgt + (r() - 0.3) * 2.5, (r() - 0.5) * 5, t).scale.y = 0.55; }
    // hanging vines
    for (let v = 0; v < 2; v++) { const vx = (r() - 0.5) * 3, vz = (r() - 0.5) * 3, L = 5 + r() * 8; at(mesh(cyl(0.025, 0.025, L, 4), sm('#3a4a22', 0.9), { cast: false }), vx, hgt - L / 2, vz, t); } }
  // palms
  for (let k = 0; k < 40; k++) { const x = (r() - 0.5) * 50, z = 20 - r() * 80; if (!free(x, z, 2.0)) continue; const y = H.jungle(x, z), t = at(new THREE.Group(), x, y, z, g), hgt = 3 + r() * 4;
    const tr = at(mesh(cyl(0.09, 0.14, hgt, 6), sm('#6a5a40', 0.9)), 0, hgt / 2, 0, t); tr.rotation.z = (r() - 0.5) * 0.25;
    for (let f = 0; f < 8; f++) { const a = f * 0.785 + r() * 0.3, fr = at(new THREE.Group(), 0, hgt, 0, t); fr.rotation.y = a; const leafm = at(mesh(box(0.5, 0.03, 2.2), leaf[f % 4]), 0, 0, 1.0, fr); fr.rotation.x = 0; leafm.rotation.x = 0.45; } }
  // ferns and big-leaved plants along the trail edges
  const fern = new THREE.BoxGeometry(0.16, 0.02, 0.9); fern.translate(0, 0, 0.45);
  scatter(g, fern, fl('#3e7a2e', 0.9), 2600, (i, o) => { const c = Math.floor(i / 8), x = (hash2(c, 1) - 0.5) * 44, z = 22 - hash2(c, 2) * 80; if (!free(x, z, 1.25)) return false; o.position.set(x, H.jungle(x, z) + 0.05, z); o.rotation.set(-0.5 - hash2(c, i) * 0.4, (i % 8) * 0.785 + hash2(c, 3), 0, 'YXZ'); const s = 0.6 + hash2(c, 4) * 0.9; o.scale.set(s, s, s); }, { cast: false });
  const bigleaf = new THREE.SphereGeometry(0.5, 6, 4); bigleaf.scale(0.6, 0.06, 1.0); bigleaf.translate(0, 0, 0.5);
  scatter(g, bigleaf, fl('#2e6a26', 0.85), 1400, (i, o) => { const c = Math.floor(i / 5), x = (hash2(c, 7) - 0.5) * 40, z = 22 - hash2(c, 8) * 80; if (!free(x, z, 1.4)) return false; o.position.set(x, H.jungle(x, z) + 0.3 + hash2(c, i) * 0.5, z); o.rotation.set(-0.3, (i % 5) * 1.25 + hash2(c, 9), 0, 'YXZ'); const s = 0.8 + hash2(c, 10); o.scale.set(s, s, s); }, { cast: false });
  // fallen log across part of the trail edge
  const lg = at(mesh(cyl(0.3, 0.32, 5, 8), bark[0]), trailX(-14) + 2.6, H.jungle(trailX(-14) + 2.6, -14) + 0.2, -14, g); lg.rotation.set(0, 0.7, Math.PI / 2);
  return g;
}

// ---------- MEXICO: a desert road ----------
// The highway runs along x (Karl walks towards +x) at z = 0, 7 m wide.
H.desert = (x, z) => { const az = Math.abs(z); return (0.8 * Math.sin(x / 23 + z / 17) + 0.5 * Math.sin(x / 11 - z / 13) + 0.3 * vnoise(x / 5, z / 5)) * sstep(5.5, 25, az) - 0.08 * sstep(3.5, 4.6, az) * (1 - sstep(5.5, 7, az)); };
function buildDesert(scene) {
  const g = new THREE.Group(); scene.add(g); S.desert = g; g.visible = false; const r = rng(2002);
  const s1 = C('#d8a86a'), s2 = C('#c8925a'), s3 = C('#e2bc84'), grav = C('#a88a68');
  g.add(terrainMesh(0, 0, 900, 700, 225, 175, H.desert, (x, z) => Math.abs(z) < 5 ? grav.clone() : mix(mix(s1, s2, vnoise(x / 30, z / 30)), s3, vnoise(x / 6, z / 6) * 0.5)));
  const road = at(mesh(new THREE.PlaneGeometry(900, ROAD_W), (() => { const t = TEX.asphalt.clone(); t.needsUpdate = true; t.repeat.set(150, 1); return texMat(t, 0.95); })(), { cast: false }), 0, 0.03, 0, g); road.rotation.x = -Math.PI / 2;
  scatter(g, box(3, 0.01, 0.14), sm('#e8c84a', 0.6), 160, (i, o) => { const x = -440 + i * 6; o.position.set(x, 0.04, 0); }, { cast: false });
  for (const s of [-1, 1]) at(mesh(box(900, 0.01, 0.12), sm('#eeeae0', 0.6), { cast: false }), 0, 0.04, 3.3 * s, g);
  // saguaros, prickly pear, creosote bushes, rocks
  const cact = sm('#4a7a3a', 0.8), cactD = sm('#3e6a32', 0.8);
  for (let k = 0; k < 140; k++) { const x = (r() - 0.5) * 360, z = (r() < 0.5 ? -1 : 1) * (8 + r() * 120); const y = H.desert(x, z), t = at(new THREE.Group(), x, y, z, g), hgt = 3 + r() * 4, s = 0.25 + r() * 0.1;
    at(mesh(cyl(s, s * 1.05, hgt, 8), cact), 0, hgt / 2, 0, t); at(mesh(new THREE.SphereGeometry(s, 8, 4, 0, Math.PI * 2, 0, Math.PI / 2), cact), 0, hgt, 0, t);
    for (let a = 0; a < (r() < 0.3 ? 0 : 1 + Math.floor(r() * 2.5)); a++) { const sd = a % 2 ? 1 : -1, ay = hgt * (0.35 + r() * 0.25), ah = 0.8 + r() * 1.4, rot = r() * 3;
      const arm = at(new THREE.Group(), 0, ay, 0, t); arm.rotation.y = rot; at(mesh(cyl(s * 0.7, s * 0.7, 0.6, 7), cactD), 0.3 * sd, 0, 0, arm).rotation.z = Math.PI / 2;
      at(mesh(cyl(s * 0.7, s * 0.7, ah, 7), cactD), 0.6 * sd, ah / 2, 0, arm); at(mesh(new THREE.SphereGeometry(s * 0.7, 7, 3, 0, Math.PI * 2, 0, Math.PI / 2), cactD), 0.6 * sd, ah, 0, arm); } }
  const pad = new THREE.SphereGeometry(0.3, 6, 4); pad.scale(1, 1.2, 0.25);
  scatter(g, pad, fl('#5a8a44', 0.8), 700, (i, o) => { const c = Math.floor(i / 5), x = (hash2(c, 1) - 0.5) * 300, z = (hash2(c, 2) < 0.5 ? -1 : 1) * (6 + hash2(c, 3) * 80); o.position.set(x + (i % 5) * 0.25, H.desert(x, z) + 0.25 + (i % 2) * 0.35, z); o.rotation.y = hash2(c, i) * 3; o.rotation.z = (hash2(i, c) - 0.5); });
  scatter(g, new THREE.IcosahedronGeometry(0.5, 0), fl('#6a6a3a', 0.95), 1200, (i, o) => { const x = (r() - 0.5) * 400, z = (r() < 0.5 ? -1 : 1) * (5.6 + r() * 150); o.position.set(x, H.desert(x, z) + 0.15, z); const s = 0.4 + r() * 0.9; o.scale.set(s * 1.3, s * 0.7, s); }, { cast: false });
  scatter(g, new THREE.DodecahedronGeometry(0.6, 0), fl('#9a6a4a', 0.9), 400, (i, o) => { const x = (r() - 0.5) * 400, z = (r() < 0.5 ? -1 : 1) * (7 + r() * 150); o.position.set(x, H.desert(x, z), z); const s = 0.3 + r() * 1.4; o.scale.set(s, s * 0.6, s * 0.9); o.rotation.set(r(), r() * 3, r()); });
  // mesas and buttes on the horizon
  const red = [fl('#b8643a', 0.9), fl('#a4583a', 0.9), fl('#c87a4a', 0.9)];
  for (let k = 0; k < 18; k++) { const x = -700 + k * 85 + r() * 40, z = -(280 + r() * 260), w = 60 + r() * 140, h = 40 + r() * 70; const m = at(new THREE.Group(), x, -2, z, g);
    at(mesh(new THREE.CylinderGeometry(w * 0.5, w * 0.62, h, 7), red[k % 3], { cast: false }), 0, h / 2, 0, m); at(mesh(new THREE.CylinderGeometry(w * 0.66, w * 0.8, h * 0.3, 7), red[(k + 1) % 3], { cast: false }), 0, h * 0.15, 0, m); m.scale.z = 0.5; m.rotation.y = r(); }
  // telephone poles along the road, with wires
  const poleM = sm('#6a5a46', 0.9);
  for (let x = -300; x <= 300; x += 40) { const p = at(new THREE.Group(), x, 0, -9, g); at(mesh(cyl(0.11, 0.14, 8, 6), poleM), 0, 4, 0, p); at(mesh(box(0.12, 0.12, 1.6), poleM), 0, 7.4, 0, p); }
  for (let x = -300; x < 300; x += 40) for (const dz of [-0.7, 0.7]) { const pts = []; for (let k = 0; k <= 8; k++) { const u = k / 8; pts.push(V(x + 40 * u, 7.55 - Math.sin(Math.PI * u) * 0.7, -9 + dz)); } g.add(lineMesh(pts, 0.012, sm('#2a2a2a', 0.6), 3)); }
  return g;
}

// ---------- THE BERING STRAIT: pack ice ----------
// The walkers head towards -x (west, towards Russia). The ice is flat where they walk (|z| < 3), with pressure ridges
// and open leads around.
H.ice = (x, z) => 0.06 * Math.sin(x / 3 + z / 5) + 0.05 * vnoise(x / 2, z / 2) + 0.5 * sstep(5, 14, Math.abs(z)) * vnoise(x / 9, z / 9);
function buildIce(scene) {
  const g = new THREE.Group(); scene.add(g); S.ice = g; g.visible = false; const r = rng(2006);
  const w1 = C('#eef3f7'), w2 = C('#d4e2ec'), w3 = C('#c4d6e4');
  g.add(terrainMesh(0, 0, 700, 500, 175, 125, H.ice, (x, z) => mix(mix(w1, w2, vnoise(x / 8, z / 8)), w3, vnoise(x / 2.3, z / 2.3) * 0.4)));
  // pressure ridges: rubble of tilted ice blocks along lines across the floe
  const blk = new THREE.BoxGeometry(1, 1, 1), iceM = sm('#d8e8f2', 0.35), iceM2 = sm('#b8d4e6', 0.3);
  const ridges = [[V(-200, 0, -16), V(200, 0, -26)], [V(-200, 0, 22), V(200, 0, 12)], [V(-60, 0, -160), V(30, 0, -40)], [V(-14, 0, 6), V(-30, 0, 60)], [V(-120, 0, -30), V(-70, 0, -90)]];
  for (const [A, B] of ridges) { const L = A.distanceTo(B), n = Math.floor(L * 1.2);
    scatter(g, blk, r() < 0.5 ? iceM : iceM2, n, (i, o) => { const u = r(), p = A.clone().lerp(B, u); p.x += (r() - 0.5) * 2; p.z += (r() - 0.5) * 2.5; if (Math.abs(p.z) < 3.2 && Math.abs(p.x) < 60) return false; const s = 0.5 + r() * 1.6; o.position.set(p.x, H.ice(p.x, p.z) + s * 0.25, p.z); o.scale.set(s * (0.6 + r()), s * (0.2 + r() * 0.5), s * (0.6 + r())); o.rotation.set((r() - 0.5) * 1.2, r() * 3, (r() - 0.5) * 1.2); }); }
  // open leads of dark water with small floes
  const waterM = sm('#1e3446', 0.15, { metal: 0.2 });
  for (const [x, z, w, d, a] of [[-40, -9, 70, 3.2, 0.1], [30, 10, 50, 2.6, -0.15], [-120, 30, 80, 5, 0.3], [80, -40, 60, 6, -0.4]]) { const l = at(mesh(new THREE.PlaneGeometry(w, d), waterM, { cast: false }), x, -0.02, z, g); l.rotation.set(-Math.PI / 2, 0, a);
    for (let k = 0; k < 6; k++) { const fx = x + (r() - 0.5) * w * 0.8; at(mesh(new THREE.CylinderGeometry(0.4 + r() * 0.7, 0.5 + r() * 0.7, 0.18, 6), iceM), fx, 0.0, z + (fx - x) * -Math.tan(a) + (r() - 0.5) * d * 0.4, g).rotation.y = r(); } }
  // sastrugi (wind-carved snow ridges)
  const sg = new THREE.SphereGeometry(0.6, 6, 3); sg.scale(2.4, 0.2, 0.6);
  scatter(g, sg, fl('#f2f6fa', 0.8), 900, (i, o) => { const x = (r() - 0.5) * 300, z = (r() - 0.5) * 200; if (Math.abs(z) < 2.2 && Math.abs(x) < 80) return false; o.position.set(x, H.ice(x, z), z); o.rotation.y = 0.3 + (r() - 0.5) * 0.3; const s = 0.6 + r(); o.scale.set(s, s, s); }, { cast: false });
  // the Chukotka coast: low dark hills on the far horizon
  for (let k = 0; k < 10; k++) at(mesh(new THREE.ConeGeometry(100 + r() * 120, 30 + r() * 40, 5), fl('#8a96a2', 0.95), { cast: false }), -900 - r() * 200, -4, -400 + k * 90, g).scale.z = 1.6;
  return g;
}

// ---------- THE SEA: the Caspian off Kazakhstan, the English Channel ----------
// Water at y = 0 (animated waves near the action), a beach to the +z side (the Kazakh shore; toggle userData.beach),
// the white cliffs of Dover far off to -z (userData.cliffs).
export const waveH = (x, z, t) => 0.09 * Math.sin(x * 0.55 + t * 1.6) + 0.07 * Math.sin(z * 0.72 - t * 1.25 + x * 0.2) + 0.04 * Math.sin((x + z) * 1.3 + t * 2.4);
H.beach = (x, z) => -1.6 + (z - 6) * 0.11 + 0.15 * Math.sin(x / 7) + 0.6 * sstep(26, 44, z) * vnoise(x / 6, z / 6) * 2;
function buildSea(scene) {
  const g = new THREE.Group(); scene.add(g); S.sea = g; g.visible = false; const r = rng(2024);
  // near water: a faceted grid displaced every frame (userData.update(t, cx, cz)); far water: a flat plane
  const N = 90, SZ = 120; const wg = new THREE.PlaneGeometry(SZ, SZ, N, N); wg.rotateX(-Math.PI / 2);
  const waterM = new THREE.MeshStandardMaterial({ color: '#2f7088', roughness: 0.22, metalness: 0.1, flatShading: true, transparent: true, opacity: 0.94 });
  const water = mesh(wg, waterM, { cast: false }); water.userData.base = Float32Array.from(wg.attributes.position.array); g.add(water); water.renderOrder = 1;
  const far = at(mesh(new THREE.PlaneGeometry(6000, 6000), new THREE.MeshStandardMaterial({ color: '#2c6a82', roughness: 0.3, metalness: 0.1 }), { cast: false }), 0, -0.12, 0, g); far.rotation.x = -Math.PI / 2;
  g.userData.water = water; g.userData.waterM = waterM; g.userData.farM = far.material;
  g.userData.update = (t, cx, cz, amp = 1) => { water.position.set(Math.round(cx / (SZ / N)) * (SZ / N), 0, Math.round(cz / (SZ / N)) * (SZ / N)); const p = wg.attributes.position, b = water.userData.base;
    for (let i = 0; i < p.count; i++) { const x = b[i * 3] + water.position.x, z = b[i * 3 + 2] + water.position.z; const edge = 1 - sstep(SZ * 0.36, SZ * 0.5, Math.max(Math.abs(b[i * 3]), Math.abs(b[i * 3 + 2]))); p.setY(i, (waveH(x, z, t) * amp - 0.12 * (1 - edge)) ); }
    p.needsUpdate = true; wg.computeVertexNormals(); };
  // the Kazakh shore: a sandy beach and low scrubby dunes
  const beach = new THREE.Group(); g.add(beach); g.userData.beach = beach;
  const sA = C('#d8c49a'), sB = C('#c8b288'), wet = C('#a89470');
  beach.add(terrainMesh(0, 60, 400, 120, 160, 60, H.beach, (x, z, h) => h < 0.15 ? wet.clone() : mix(sA, sB, vnoise(x / 5, z / 5))));
  scatter(beach, new THREE.IcosahedronGeometry(0.35, 0), fl('#8a8a5a', 0.95), 600, (i, o) => { const x = (r() - 0.5) * 300, z = 22 + r() * 60; o.position.set(x, H.beach(x, z) + 0.05, z); const s = 0.5 + r(); o.scale.set(s * 1.4, s * 0.6, s); }, { cast: false });
  scatter(beach, new THREE.DodecahedronGeometry(0.3, 0), fl('#9a8a72', 0.9), 120, (i, o) => { const x = (r() - 0.5) * 120, z = 14 + r() * 20; o.position.set(x, H.beach(x, z), z); const s = 0.3 + r() * 0.8; o.scale.set(s, s * 0.5, s); o.rotation.y = r() * 3; });
  // the white cliffs of Dover (seen from the sea): a long chalk wall with a green top
  const cliffs = new THREE.Group(); g.add(cliffs); g.userData.cliffs = cliffs;
  const cg = new THREE.PlaneGeometry(2600, 110, 260, 8); const cp = cg.attributes.position;
  for (let i = 0; i < cp.count; i++) { const x = cp.getX(i), y = cp.getY(i); cp.setZ(i, 8 * Math.sin(x / 37) + 5 * Math.sin(x / 13) + (y > 40 ? -6 : 0) + (hash2(Math.round(x), Math.round(y)) - 0.5) * 3); cp.setY(i, y + 55 + 14 * Math.sin(x / 210) * (y > 0 ? 1 : 0.5)); }
  cg.computeVertexNormals(); const ct = TEX.cliff.clone(); ct.needsUpdate = true; ct.repeat.set(40, 1);
  at(mesh(cg, texMat(ct, 0.9, { flatShading: true }), { cast: false }), 0, -2, -1400, cliffs);
  const top = at(mesh(new THREE.BoxGeometry(2600, 6, 400), fl('#6a8a4a', 0.95), { cast: false }), 0, 116, -1610, cliffs);
  return g;
}

// ---------- FRANCE: a poplar-lined road to the clifftop at Cap Gris-Nez ----------
// The road runs along x towards the sea (+x). The cliff edge is at x = CLIFF_X; the sea is far below; the white cliffs of
// England are on the horizon across the Channel. A lighthouse stands near the edge.
export const CLIFF_X = 70;
H.france = (x, z) => { const az = Math.abs(z); let h = (0.6 * Math.sin(x / 31 + z / 23) + 0.4 * Math.sin(x / 13 - z / 19)) * sstep(5, 20, az) + 0.003 * (x - CLIFF_X) * 0; if (x > CLIFF_X) h -= Math.min(48, (x - CLIFF_X) * 2.6); return h; };
function buildFrance(scene) {
  const g = new THREE.Group(); scene.add(g); S.france = g; g.visible = false; const r = rng(2026);
  const fields = [C('#7aa04a'), C('#a8b85a'), C('#c8b866'), C('#6a8a3a'), C('#8aa858')], cliffC = C('#e6e2d4'), turf = C('#6a9a46');
  g.add(terrainMesh(-80, 0, 400, 400, 200, 200, H.france, (x, z, h) => { if (h < -2) return mix(cliffC, C('#bdb6a4'), vnoise(x, z)); if (x > CLIFF_X - 25) return mix(turf, C('#8ab05a'), vnoise(x / 4, z / 4));
    const fi = Math.floor(hash2(Math.floor(x / 40), Math.floor(z / 30)) * 5); return mix(fields[fi], fields[(fi + 1) % 5], vnoise(x / 8, z / 8) * 0.3); }));
  const road = at(mesh(new THREE.PlaneGeometry(CLIFF_X - 18 + 260, 5.5), (() => { const t = TEX.asphalt.clone(); t.needsUpdate = true; t.repeat.set(50, 1); return texMat(t, 0.95); })(), { cast: false }), (CLIFF_X - 18 - 260) / 2, 0.03, 0, g); road.rotation.x = -Math.PI / 2;
  // a footpath on from the road end to the edge
  const fp = at(mesh(new THREE.PlaneGeometry(16, 1.4), fl('#b8a888', 0.95), { cast: false }), CLIFF_X - 10, 0.025, 1.0, g); fp.rotation.x = -Math.PI / 2;
  // Lombardy poplars along the road
  const pop = fl('#4a6a2e', 0.9), pop2 = fl('#5a7a36', 0.9), trunk = sm('#5a5044', 0.9);
  for (let x = -250; x < CLIFF_X - 30; x += 9) for (const s of [-1, 1]) { const px = x + (s > 0 ? 4.5 : 0), pz = 4.6 * s, t = at(new THREE.Group(), px, H.france(px, pz), pz, g), h = 11 + hash2(px, s) * 4;
    at(mesh(cyl(0.18, 0.25, 3, 6), trunk), 0, 1.5, 0, t); const c = at(mesh(new THREE.IcosahedronGeometry(1, 1), hash2(px, 3) < 0.5 ? pop : pop2), 0, 2.4 + h * 0.45, 0, t); c.scale.set(1.5, h * 0.48, 1.5); }
  // a farmhouse with a barn
  const fh = at(new THREE.Group(), -40, 0, -26, g); at(mesh(box(14, 5, 8), sm('#e8e0cc', 0.9)), 0, 2.5, 0, fh);
  const rsh = new THREE.Shape([new THREE.Vector2(-4.3, 0), new THREE.Vector2(4.3, 0), new THREE.Vector2(0, 3.4)]); const rgg = new THREE.ExtrudeGeometry(rsh, { depth: 14.4, bevelEnabled: false }); rgg.rotateY(Math.PI / 2); rgg.translate(-7.2, 5, 0); at(mesh(rgg, sm('#8a3a2a', 0.8)), 0, 0, 0, fh);
  // hedges between the fields
  scatter(g, new THREE.BoxGeometry(1, 1, 1), fl('#3e5a2a', 0.95), 120, (i, o) => { const x = -250 + (i % 12) * 26, z = (i < 60 ? -1 : 1) * (14 + Math.floor((i % 60) / 12) * 30); if (x > CLIFF_X - 30) return false; o.position.set(x, H.france(x, z) + 0.6, z); o.scale.set(24, 1.3, 1.4); });
  // the lighthouse (a white tower with a black lantern) near the edge
  const lh = at(new THREE.Group(), CLIFF_X - 14, 0, -22, g);
  at(mesh(cyl(2.0, 2.6, 22, 12), sm('#f2f0ea', 0.7)), 0, 11, 0, lh); at(mesh(cyl(2.9, 2.9, 0.5, 12), sm('#2a2a2c', 0.6)), 0, 22.2, 0, lh);
  at(mesh(cyl(1.5, 1.5, 2.4, 10), sm('#3a4a5a', 0.2, { metal: 0.4 })), 0, 23.6, 0, lh); at(mesh(new THREE.ConeGeometry(1.8, 1.4, 10), sm('#2a2a2c', 0.6)), 0, 25.5, 0, lh);
  at(mesh(box(6, 3.5, 7), sm('#ece8de', 0.8)), -5.5, 1.75, 0, lh);
  // a low wooden fence back from the edge
  for (let z = -40; z <= 40; z += 2.5) { if (z > -2.6 && z < 7.4) continue; at(mesh(box(0.1, 0.9, 0.1), sm('#7a6a52', 0.9)), CLIFF_X - 4, 0.45, z, g); }
  for (const [z0, z1] of [[-40, -2.6], [7.4, 40]]) at(mesh(box(0.06, 0.06, z1 - z0), sm('#7a6a52', 0.9)), CLIFF_X - 4, 0.75, (z0 + z1) / 2, g);
  // the sea below and England on the horizon
  const sea = at(mesh(new THREE.PlaneGeometry(8000, 8000), sm('#3a7488', 0.25, { metal: 0.1 }), { cast: false }), 3000, -45, 0, g); sea.rotation.x = -Math.PI / 2;
  const cg = new THREE.PlaneGeometry(3200, 60, 160, 4), cp = cg.attributes.position;
  for (let i = 0; i < cp.count; i++) { const x = cp.getX(i), y = cp.getY(i); cp.setZ(i, 10 * Math.sin(x / 50)); cp.setY(i, y + 30 + 10 * Math.sin(x / 300)); } cg.computeVertexNormals();
  const ct = TEX.cliff.clone(); ct.needsUpdate = true; ct.repeat.set(30, 1); const eng = at(mesh(cg, texMat(ct, 0.9), { cast: false }), 2600, -46, -300, g); eng.rotation.y = -Math.PI / 2;
  at(mesh(new THREE.BoxGeometry(400, 5, 3200), fl('#7a9a5a', 0.95), { cast: false }), 2800, 24, -300, g);
  return g;
}

// ---------- THE GLOBE ----------
// An icosphere coloured from a 1-degree land mask (globe.json); land faces stand a little proud of the sea.
// ll(lon, lat, r) gives a point on (or above) the surface; continents can be lit up one at a time (userData.light(id, k)).
export const GR = 5;
export const ll = (lon, lat, r = GR) => { const a = lon * Math.PI / 180, b = lat * Math.PI / 180; return V(r * Math.cos(b) * Math.sin(a), r * Math.sin(b), r * Math.cos(b) * Math.cos(a)); };
function buildGlobe(scene, mask) {
  const g = new THREE.Group(); scene.add(g); S.globe = g; g.visible = false;
  const base = new THREE.IcosahedronGeometry(GR, 48).toNonIndexed(), p = base.attributes.position, n = p.count, col = new Float32Array(n * 3), cont = new Uint8Array(n);
  const at2 = (lon, lat) => { const i = Math.min(359, Math.max(0, Math.floor(lon + 180))), j = Math.min(179, Math.max(0, Math.floor(lat + 90))); return +mask.rows[j][i]; };
  const sea1 = C('#1f5a8a'), sea2 = C('#2a72a2'), green = C('#5e9a4c'), green2 = C('#7aa858'), tan = C('#d4b47a'), ice = C('#eef2f4'), v = new THREE.Vector3();
  for (let f = 0; f < n; f += 3) { v.set(0, 0, 0); for (let k = 0; k < 3; k++) v.add(V(p.getX(f + k), p.getY(f + k), p.getZ(f + k))); v.normalize();
    const lat = Math.asin(v.y) * 180 / Math.PI, lon = Math.atan2(v.x, v.z) * 180 / Math.PI, c = at2(lon, lat);
    let cc; if (!c) cc = mix(sea1, sea2, 0.5 + 0.5 * Math.sin(lon * 0.13 + lat * 0.21));
    else { const arid = (Math.abs(lat) > 14 && Math.abs(lat) < 34 && (c === 6 || c === 4 && lon < 75 || c === 1) ) || (c === 3 && lat > 28 && lat < 40 && lon < -102) || (c === 2 && lat < -18 && lat > -30 && lon < -66) || (c === 4 && lat > 38 && lat < 48 && lon > 55 && lon < 115);
      cc = arid ? mix(tan, green2, vnoise(lon / 4, lat / 4) * 0.4) : mix(green, green2, vnoise(lon / 5, lat / 5));
      if (Math.abs(lat) > 66 || lat < -58 || (c === 3 && lon > -73 && lon < -12 && lat > 59)) cc = ice.clone(); else if (lat > 56 && (c === 4 || c === 3)) cc = mix(cc, C('#5a7a5a'), 0.5); }
    const lift = c ? 1.012 : 1; for (let k = 0; k < 3; k++) { p.setXYZ(f + k, p.getX(f + k) * lift, p.getY(f + k) * lift, p.getZ(f + k) * lift); col.set([cc.r, cc.g, cc.b], (f + k) * 3); cont[f + k] = c; } }
  base.setAttribute('color', new THREE.BufferAttribute(col, 3)); base.computeVertexNormals();
  const gm = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.8, flatShading: true });
  const globe = mesh(base, gm, { cast: false }); g.add(globe);
  const base0 = Float32Array.from(col);
  // light up continents: blend their colour towards gold (k 0..1)
  g.userData.light = (ids) => { const c = base.attributes.color, gold = C('#f5c242');
    for (let i = 0; i < n; i++) { const k = ids[cont[i]] || 0; c.array[i * 3] = base0[i * 3] + (gold.r - base0[i * 3]) * k * 0.8; c.array[i * 3 + 1] = base0[i * 3 + 1] + (gold.g - base0[i * 3 + 1]) * k * 0.8; c.array[i * 3 + 2] = base0[i * 3 + 2] + (gold.b - base0[i * 3 + 2]) * k * 0.8; }
    c.needsUpdate = true; };
  // a soft atmosphere rim
  const atm = mesh(new THREE.SphereGeometry(GR * 1.06, 48, 32), new THREE.MeshBasicMaterial({ color: '#7ab8ff', transparent: true, opacity: 0.12, side: THREE.BackSide, depthWrite: false }), { cast: false, receive: false }); atm.userData.noAO = true; g.add(atm);
  return g;
}

export function buildSets(scene, mask) {
  makeTextures();
  buildStreet(scene); buildPata(scene); buildJungle(scene); buildDesert(scene); buildIce(scene); buildSea(scene); buildFrance(scene); buildGlobe(scene, mask);
  return S;
}
