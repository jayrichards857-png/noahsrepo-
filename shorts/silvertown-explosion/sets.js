// Sets for "The Silvertown Explosion" (19 January 1917): the Silvertown riverside in East London (a terrace on North
// Woolwich Road with the fire station, Fort Street running north, the Brunner Mond works on the Thames, the Greenwich
// gasholder across the river), the melt-pot room inside the TNT plant, a parlour on Fort Street, and a stylized map of
// London's East End. Each set is its own group, shown one at a time, and exports the height of its walkable ground.
import { THREE, rng, V, mat, mesh, box, cyl, sph, rbox, at, mergeGeometries, shade } from './engine.js';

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

export const TEX = {};
function makeTextures() {
  const r = rng(1917);
  // London stock brick (the yellow-grey brick of East End terraces) and red engineering brick for the works
  const brickTex = (base, rgb, rep) => canvasTex(256, 256, (g, w, h) => { g.fillStyle = base; g.fillRect(0, 0, w, h);
    for (let y = 0; y < h; y += 16) for (let x = -16 + (y / 16 % 2) * 16; x < w; x += 32) { const v = r(); g.fillStyle = `rgb(${rgb[0] + v * 34},${rgb[1] + v * 26},${rgb[2] + v * 18})`; g.fillRect(x + 1.5, y + 1.5, 29, 13); }
    speck(g, w, h, 900, ['rgba(30,22,16,0.28)', 'rgba(230,220,200,0.1)', 'rgba(20,16,12,0.18)'], r, 1, 3); }, rep);
  TEX.stock = brickTex('#8a8070', [168, 146, 108], [3, 3.4]);
  TEX.red = brickTex('#7a6a60', [132, 62, 46], [4, 4]);
  TEX.slate = canvasTex(128, 128, (g, w, h) => { g.fillStyle = '#2e3236'; g.fillRect(0, 0, w, h);
    for (let y = 0; y < h; y += 16) { for (let x = (y / 16 % 2) * 12; x < w; x += 24) { const v = r(); g.fillStyle = `rgb(${50 + v * 14},${54 + v * 14},${60 + v * 14})`; g.fillRect(x + 1, y + 1, 22, 14); } } }, [6, 4]);
  // granite setts for the roads, York stone flags for the pavements
  TEX.setts = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#3a3836'; g.fillRect(0, 0, w, h);
    for (let y = 0; y < h; y += 16) for (let x = (y / 16 % 2) * 12; x < w; x += 24) { const v = r(); g.fillStyle = `rgb(${92 + v * 30},${88 + v * 28},${84 + v * 26})`; g.fillRect(x + 1.5, y + 1.5, 21, 13); }
    speck(g, w, h, 900, ['rgba(20,18,16,0.3)', 'rgba(200,190,180,0.08)'], r, 1, 2); }, [40, 2]);
  TEX.flags = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#6a6660'; g.fillRect(0, 0, w, h);
    for (let y = 0; y < h; y += 64) for (let x = (y / 64 % 2) * 32; x < w; x += 64) { const v = r(); g.fillStyle = `rgb(${128 + v * 22},${122 + v * 20},${112 + v * 18})`; g.fillRect(x + 2, y + 2, 60, 60); }
    speck(g, w, h, 700, ['rgba(40,36,30,0.25)', 'rgba(240,230,210,0.08)'], r, 1, 2); }, [40, 1]);
  TEX.corr = canvasTex(64, 64, (g, w, h) => { for (let x = 0; x < w; x++) { const v = 0.5 + 0.5 * Math.sin(x / w * Math.PI * 8); g.fillStyle = `rgb(${70 + v * 40},${72 + v * 40},${74 + v * 38})`; g.fillRect(x, 0, 1, h); }
    speck(g, w, h, 120, ['rgba(110,60,30,0.35)', 'rgba(30,30,30,0.2)'], r, 1, 4); }, [6, 2]);
  TEX.planks = canvasTex(256, 256, (g, w, h) => { for (let x = 0; x < w; x += 32) { const v = r(); g.fillStyle = `rgb(${96 + v * 30},${70 + v * 22},${46 + v * 14})`; g.fillRect(x, 0, 31, h); g.fillStyle = 'rgba(20,14,8,0.5)'; g.fillRect(x + 31, 0, 1, h);
      for (let y = 0; y < h; y += 96 + r() * 60) g.fillRect(x, y, 31, 1); }
    speck(g, w, h, 500, ['rgba(30,20,12,0.25)'], r, 1, 3); }, [4, 4]);
  TEX.paper = canvasTex(512, 512, (g, w, h) => { g.fillStyle = '#c9b48e'; g.fillRect(0, 0, w, h);
    for (let y = 0; y < h; y += 64) for (let x = 0; x < w; x += 48) { g.fillStyle = r() < 0.5 ? 'rgba(120,80,60,0.08)' : 'rgba(255,240,210,0.06)'; g.fillRect(x, y, 48, 64); }
    g.strokeStyle = 'rgba(120,60,50,0.35)'; g.lineWidth = 2; for (let x = 0; x < w; x += 128) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.stroke(); }
    speck(g, w, h, 1500, ['rgba(90,60,40,0.12)', 'rgba(255,250,230,0.1)'], r, 1, 3); }, [3, 2]);
  TEX.crate = canvasTex(128, 128, (g, w, h) => { g.fillStyle = '#8a6a44'; g.fillRect(0, 0, w, h); g.fillStyle = 'rgba(40,26,14,0.5)'; for (let y = 0; y < h; y += 32) g.fillRect(0, y, w, 2);
    g.font = '700 30px Rubik'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = 'rgba(30,20,12,0.85)'; g.fillText('T.N.T.', w / 2, h / 2 + 2); g.strokeStyle = 'rgba(40,26,14,0.7)'; g.lineWidth = 6; g.strokeRect(3, 3, w - 6, h - 6); });
  TEX.wallpaper = canvasTex(128, 128, (g, w, h) => { g.fillStyle = '#7a8a6a'; g.fillRect(0, 0, w, h);
    for (let y = 0; y < h; y += 32) for (let x = (y / 32 % 2) * 16; x < w; x += 32) { g.fillStyle = 'rgba(230,220,180,0.35)'; g.beginPath(); g.arc(x + 8, y + 8, 5, 0, Math.PI * 2); g.fill(); }
    for (let x = 0; x < w; x += 32) { g.fillStyle = 'rgba(60,70,50,0.35)'; g.fillRect(x, 0, 2, h); } }, [6, 2]);
  TEX.sign = canvasTex(1024, 128, (g, w, h) => { g.fillStyle = '#1e2a22'; g.fillRect(0, 0, w, h); g.strokeStyle = '#d8c89a'; g.lineWidth = 6; g.strokeRect(8, 8, w - 16, h - 16);
    g.font = '700 58px "Playfair Display"'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#e8dcb4'; g.fillText('BRUNNER, MOND & CO. LTD.', w / 2, h / 2 + 4); });
  TEX.station = canvasTex(512, 96, (g, w, h) => { g.fillStyle = '#ece4cc'; g.fillRect(0, 0, w, h); g.font = '700 44px "Playfair Display"'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#3a2a22'; g.fillText('FIRE STATION', w / 2, h / 2 + 3); });
}

// ================= PROPS =================
// a gas street lamp: a fluted iron post, a ladder bar, and a four-paned lantern (userData.lens glows at night)
function makeGasLamp(h = 3.6) { const g = new THREE.Group(), m = sm('#1e2224', 0.5, { metal: 0.4 });
  at(mesh(cyl(0.07, 0.11, h, 8), m), 0, h / 2, 0, g); at(mesh(cyl(0.14, 0.16, 0.3, 8), m), 0, 0.15, 0, g);
  at(mesh(box(0.7, 0.05, 0.05), m), 0, h - 0.35, 0, g);
  at(mesh(cyl(0.2, 0.12, 0.5, 4), glow('#ffd28a', 0.0)), 0, h + 0.25, 0, g).rotation.y = Math.PI / 4;
  const lens = g.children[g.children.length - 1]; g.userData.lens = lens;
  at(mesh(new THREE.ConeGeometry(0.26, 0.22, 4), m), 0, h + 0.62, 0, g).rotation.y = Math.PI / 4; at(mesh(cyl(0.03, 0.03, 0.12, 6), m), 0, h + 0.78, 0, g);
  return g; }
export function makeBarrel(col = '#7a5a3a') { const g = new THREE.Group(); const w = sm(col, 0.85), hoop = sm('#2a2622', 0.5, { metal: 0.5 });
  const sh = new THREE.LatheGeometry([[0.001, 0], [0.27, 0], [0.3, 0.15], [0.315, 0.45], [0.3, 0.75], [0.27, 0.9], [0.001, 0.9]].map(([a, b]) => new THREE.Vector2(a, b)), 10);
  at(mesh(sh, w), 0, 0, 0, g); for (const y of [0.12, 0.78]) at(mesh(cyl(0.285, 0.285, 0.04, 10), hoop, { cast: false }), 0, y, 0, g); return g; }
export function makeCrate() { return mesh(box(0.8, 0.6, 0.6), texMat(TEX.crate, 0.9)); }
// a stretcher: two poles and a canvas bed (origin at the middle, poles along z)
export function makeStretcher() { const g = new THREE.Group(), w = sm('#6a5038', 0.8), c = sm('#b8ae96', 0.95);
  for (const s of [-1, 1]) at(mesh(cyl(0.025, 0.025, 2.9, 6), w), 0.3 * s, 0, 0, g).rotation.x = Math.PI / 2;
  at(mesh(box(0.56, 0.02, 1.8), c), 0, -0.01, 0, g); return g; }
// a fire hose: a flexible tube through points (rebuilt per frame by the scene)
// a 1910s motor fire engine: red body, brass radiator and bell, open seats, a wheeled escape ladder on top
export function makeEngine() { const g = new THREE.Group(), red = sm('#a8241e', 0.45), brass = sm('#d4a640', 0.25, { metal: 0.85 }), blk = sm('#1a1816', 0.7), tyre = sm('#121212', 0.9);
  at(mesh(rbox(1.9, 0.5, 5.6, 0.06), red), 0, 0.85, 0, g);
  at(mesh(rbox(1.3, 0.75, 1.4, 0.08), red), 0, 1.28, 2.0, g);                                   // bonnet
  at(mesh(box(1.2, 0.8, 0.1), brass), 0, 1.25, 2.72, g);                                       // radiator
  at(mesh(box(1.86, 0.35, 0.9), blk), 0, 1.25, 0.9, g);                                        // seat back
  at(mesh(box(1.8, 0.1, 1.2), sm('#3a1a16', 0.8)), 0, 1.12, 0.6, g);
  at(mesh(cyl(0.38, 0.38, 1.4, 12), brass), 0, 1.4, -1.5, g).rotation.x = Math.PI / 2;           // the pump drum
  at(mesh(new THREE.SphereGeometry(0.13, 10, 8), brass), 0.85, 1.55, 1.4, g);                   // bell
  for (const s of [-1, 1]) at(mesh(box(0.08, 0.08, 6.2), sm('#8a6a3a', 0.8)), 0.55 * s, 2.1, -0.4, g); // escape ladder rails
  for (let z = -3.2; z < 2.6; z += 0.4) at(mesh(cyl(0.025, 0.025, 1.1, 5), sm('#8a6a3a', 0.8), { cast: false }), 0, 2.1, z, g).rotation.z = Math.PI / 2;
  for (const s of [-1, 1]) for (const z of [-1.9, 1.9]) { const wh = at(mesh(cyl(0.52, 0.52, 0.2, 14), tyre), 0.95 * s, 0.52, z, g); wh.rotation.z = Math.PI / 2; at(mesh(cyl(0.2, 0.2, 0.22, 8), brass), 0.95 * s, 0.52, z, g).rotation.z = Math.PI / 2; }
  for (const s of [-1, 1]) at(mesh(box(0.2, 0.05, 4.6), blk), 1.0 * s, 0.68, 0, g);              // running boards
  return g; }

// ================= SETS =================
export const S = {};   // name -> group
export const H = {};   // name -> walkable height (x, z)
// ---------- SILVERTOWN, 1917 ----------
// North Woolwich Road runs along x (roadway |z| < 3, pavements to |z| = 4.2). North of it, a terrace faces the road
// (facades at z = 5) with the fire station in it; Fort Street runs north from the road at x = 0 (roadway |x| < 3,
// facades at x = +-5). South of the road the works sit behind a wall (z = -5) down to the wharf (z = -46) on the Thames.
// Across the river (z < -300) lies the Greenwich peninsula with its gasholder. Ground is y = 0, roadways 0.1 lower.
export const HW = 4.8, MELT = V(4, 0, -21), GASHOLDER = V(-40, 0, -340);
const inRoad = (x, z) => Math.abs(z) < 3 || (Math.abs(x) < 3 && z > 0);
H.sil = (x, z) => (z < -46 ? -1.6 : inRoad(x, z) ? -0.1 : 0);
// a terraced house, front at local z = 0 facing +z, 4.8 m wide, 7 m deep. o.shell = hollow (walls only, for the collapse);
// returns the group, with userData.parts (separately animated pieces) when shell is set
function makeHouse(seed, o = {}) {
  const g = new THREE.Group(), r = rng(seed);
  const brickM = texMat(TEX.stock, 0.92, { color: new THREE.Color(o.tint || '#ffffff') });
  const white = sm('#d8d2c2', 0.7), stone = sm('#bdb5a2', 0.85), glassM = o.glass, doorC = o.door || '#2a3a2a';
  const dx = -1.4, DW = 1.0, bx = 0.9; const parts = [];
  const part = (obj, kind) => { g.add(obj); parts.push({ obj, kind, p0: obj.position.clone(), r0: obj.rotation.clone() }); return obj; };
  if (o.shell) { // hollow: front panels (each falls on its own), side and back walls, and an interior floor
    const T = 0.25;
    const panel = (xa, xb, ya, yb) => { const p = new THREE.Group(); p.position.set((xa + xb) / 2, ya, -T / 2); at(mesh(box(xb - xa, yb - ya, T), brickM), 0, (yb - ya) / 2, 0, p); return part(p, 'front'); };
    const X0 = -HW / 2 + T, X1 = HW / 2 - T;
    panel(X0, dx - DW / 2, 0, 2.8).userData.fall = 'hinge'; panel(dx + DW / 2, X1, 0, 2.8).userData.fall = 'hinge'; panel(dx - DW / 2, dx + DW / 2, 2.2, 2.8).userData.fall = 'lintel';
    panel(X0, -0.3, 2.8, 5.4).userData.fall = 'upper'; panel(-0.3, X1, 2.8, 5.4).userData.fall = 'upper';
    for (const s of [-1, 1]) at(mesh(box(T, 5.4, 7), brickM), (HW / 2 - T / 2) * s, 2.7, -3.5, g);
    at(mesh(box(HW, 5.4, T), brickM), 0, 2.7, -7 + T / 2, g);
    // the roof in two halves that lift off; each is a pivot at the eaves
    for (const s of [1, -1]) { const p = new THREE.Group(); p.position.set(0, 5.4, s > 0 ? 0 : -7); const sl = Math.atan2(1.9, 3.5);
      const slab = at(mesh(box(HW + 0.1, 0.14, Math.hypot(3.5, 1.9)), texMat(TEX.slate, 0.8)), 0, 0.95, -s * 1.75, p); slab.rotation.x = s * sl; part(p, 'roof'); }
    const ch = new THREE.Group(); ch.position.set(-HW / 2 + 0.31, 6.4, -3.5); at(mesh(box(0.62, 1.3, 0.95), brickM), 0, 0.65, 0, ch); for (const z of [-0.25, 0.25]) at(mesh(cyl(0.09, 0.11, 0.36, 8), sm('#8a4a32', 0.8)), 0, 1.45, z, ch); part(ch, 'chimney');
    // windows: glass panes as separate parts (they burst first)
    for (const [wx, wy, ww, wh] of [[bx, 1.5, 1.6, 1.4], [dx, 4.25, 0.9, 1.3], [bx, 4.25, 0.9, 1.3]]) { const p = mesh(box(ww, wh, 0.04), glassM); p.position.set(wx, wy, 0.02); part(p, 'glass'); }
  } else {
    at(mesh(new THREE.BoxGeometry(HW, 5.4, 7), brickM), 0, 2.7, -3.5, g);
    if (!o.roofless) { const rs = new THREE.Shape([new THREE.Vector2(-3.55, 0), new THREE.Vector2(3.55, 0), new THREE.Vector2(0, 1.9)]);
      const rg = new THREE.ExtrudeGeometry(rs, { depth: HW + 0.02, bevelEnabled: false }); rg.rotateY(Math.PI / 2); rg.translate(-(HW + 0.02) / 2, 5.4, -3.5); at(mesh(rg, texMat(TEX.slate, 0.8)), 0, 0, 0, g); }
    else { // the slates stripped by the blast: bare rafters over the walls
      for (let k = -2; k <= 2; k++) for (const s of [-1, 1]) { const rf = at(mesh(box(0.08, 0.1, 4.0), sm('#4a3a2a', 0.9)), k * 1.1, 6.35, -3.5 + s * 1.75, g); rf.rotation.x = -s * Math.atan2(1.9, 3.5); } }
    at(mesh(new THREE.BoxGeometry(0.62, 1.3, 0.95), brickM), -HW / 2, 7.1, -3.5, g); for (const z of [-3.75, -3.25]) at(mesh(cyl(0.09, 0.11, 0.36, 8), sm('#8a4a32', 0.8)), -HW / 2, 8.0, z, g);
    // ground-floor sash window and two upper sashes; glass is shared (lit at night, black when blown in)
    for (const [wx, wy, ww, wh] of [[bx, 1.5, 1.6, 1.4], [dx, 4.25, 0.9, 1.3], [bx, 4.25, 0.9, 1.3]]) { at(mesh(box(ww + 0.16, wh + 0.16, 0.05), white), wx, wy, 0.01, g); at(mesh(box(ww, wh, 0.04), glassM), wx, wy, 0.04, g); at(mesh(box(ww + 0.3, 0.1, 0.16), stone), wx, wy - wh / 2 - 0.1, 0.08, g); }
  }
  // the door (recessed, panelled) and its step; a fanlight above
  if (o.shell) { const d = new THREE.Group(); d.position.set(dx, 0.1, -0.15); at(mesh(box(DW - 0.04, 2.05, 0.06), sm(doorC, 0.5)), 0, 1.03, 0, d); d.userData.fall = 'hinge'; part(d, 'front'); }
  else { at(mesh(box(DW, 2.05, 0.06), sm(doorC, 0.5)), dx, 1.12, 0.03, g); at(mesh(box(DW, 0.3, 0.04), glassM), dx, 2.32, 0.04, g); }
  at(mesh(box(DW + 0.3, 0.15, 0.4), stone), dx, 0.075, 0.2, g); at(mesh(box(DW + 0.3, 0.12, 0.1), stone), dx, 2.56, 0.05, g);
  at(mesh(box(HW + 0.02, 0.14, 0.14), sm('#1e2022', 0.6)), 0, 5.38, 0.06, g);                       // gutter
  g.userData.parts = parts; return g;
}
// rubble: a heap of brick chunks and broken timbers (instanced), seeded
function rubble(parent, cx, cz, w, d, h, seed, n = 140) {
  const r = rng(seed), chunk = new THREE.DodecahedronGeometry(0.28, 0);
  scatter(parent, chunk, sm('#8a7a62', 0.95), n, (i, ob) => { const u = r() - 0.5, v = r() - 0.5, k = 1 - Math.min(1, Math.hypot(u, v) * 2); ob.position.set(cx + u * w, Math.max(0, k * h * (0.6 + 0.4 * r()) - 0.1), cz + v * d); ob.rotation.set(r() * 3, r() * 3, r() * 3); ob.scale.setScalar(0.5 + r() * 1.3); });
  scatter(parent, chunk, sm('#7a4a36', 0.95), (n * 0.4) | 0, (i, ob) => { const u = r() - 0.5, v = r() - 0.5; ob.position.set(cx + u * w * 0.9, r() * h * 0.5, cz + v * d * 0.9); ob.rotation.set(r() * 3, r() * 3, r() * 3); ob.scale.setScalar(0.4 + r() * 0.8); });
  scatter(parent, new THREE.BoxGeometry(0.14, 0.14, 2.6), sm('#4a3a2a', 0.9), (n * 0.12) | 0, (i, ob) => { ob.position.set(cx + (r() - 0.5) * w, h * 0.3 + r() * h * 0.5, cz + (r() - 0.5) * d); ob.rotation.set((r() - 0.5) * 1.2, r() * 3, (r() - 0.5) * 0.9); });
}
// a broken wall: a jagged-topped brick slab (heights from a seeded profile)
function brokenWall(parent, x0, x1, z, hmax, seed, brickM, thick = 0.3, axis = 'x') {
  const r = rng(seed), n = Math.max(2, Math.round(Math.abs(x1 - x0) / 0.6)), w = (x1 - x0) / n;
  for (let i = 0; i < n; i++) { const hh = Math.max(0.3, hmax * (0.25 + 0.75 * Math.abs(Math.sin(i * 1.7 + seed)) * r())); const m = mesh(box(Math.abs(w) + 0.02, hh, thick), brickM);
    if (axis === 'x') m.position.set(x0 + w * (i + 0.5), hh / 2, z); else { m.position.set(z, hh / 2, x0 + w * (i + 0.5)); m.rotation.y = Math.PI / 2; } parent.add(m); }
}
function buildSil(scene) {
  const g = new THREE.Group(); scene.add(g); S.sil = g; g.visible = false; const U = g.userData;
  const glassM = new THREE.MeshStandardMaterial({ color: '#2a3038', roughness: 0.15, metalness: 0.3, emissive: new THREE.Color('#ffb868'), emissiveIntensity: 0 }); U.glass = glassM;
  const redM = texMat(TEX.red, 0.92), redM2 = texMat(TEX.red, 0.92), stockM = texMat(TEX.stock, 0.92), slateM = texMat(TEX.slate, 0.8), stone = sm('#b8b0a0', 0.85), iron = sm('#2a2c2e', 0.6, { metal: 0.4 });
  // ground: setts on the roadways, flags on the pavements, cinders in the works, wharf timbers
  const plane = (w, d, m, x, y, z) => { const p = at(mesh(new THREE.PlaneGeometry(w, d), m, { cast: false }), x, y, z, g); p.rotation.x = -Math.PI / 2; return p; };
  const settsA = texMat(TEX.setts, 0.95); settsA.map = TEX.setts.clone(); settsA.map.repeat.set(60, 2); settsA.map.needsUpdate = true;
  plane(240, 6, settsA, 0, -0.1, 0);
  const settsB = texMat(TEX.setts, 0.95); settsB.map = TEX.setts.clone(); settsB.map.repeat.set(2, 50); settsB.map.needsUpdate = true; plane(6, 200, settsB, 0, -0.1, 103);
  for (const s of [-1, 1]) { plane(240, 2.0, texMat(TEX.flags, 0.9), 0, 0, 4.0 * s); at(mesh(box(240, 0.14, 0.16), stone, { cast: false }), 0, -0.07, 3.0 * s, g); }
  for (const s of [-1, 1]) { const f = texMat(TEX.flags, 0.9); f.map = TEX.flags.clone(); f.map.repeat.set(1, 40); f.map.needsUpdate = true; plane(1.8, 200, f, 3.9 * s, 0, 105); at(mesh(box(0.16, 0.14, 200), stone, { cast: false }), 3.0 * s, -0.07, 104.2, g); }
  plane(400, 400, sm('#3a3630', 0.98), 0, -0.13, 100);                                                 // beyond (back yards)
  plane(240, 41, sm('#4a443c', 0.98), 0, -0.01, -25.5);                                                // the works yard (cinders)
  // the river: a dark plane with a faint sheen; the far bank
  const water = new THREE.MeshStandardMaterial({ color: '#2a3438', roughness: 0.25, metalness: 0.5 }); U.water = water;
  plane(1400, 300, water, 0, -1.6, -196);
  plane(1400, 400, sm('#3a3a34', 0.95), 0, -0.6, -546);
  at(mesh(box(240, 1.7, 0.6), sm('#4a3e30', 0.9)), 0, -0.8, -46.2, g);                                  // the wharf edge (timber piling)
  // ---- the terrace facing the road (z = 5), with the fire station; destructible hero houses at x < -5 ----
  const DOORS = ['#2a3a2a', '#3a2622', '#22283a', '#1a1a1a', '#4a3a22', '#2a2a2a'];
  U.houses = []; U.heroes = []; U.damaged = new THREE.Group(); U.intact = new THREE.Group(); g.add(U.damaged, U.intact);
  for (let k = 0; k < 14; k++) for (const s of [-1, 1]) {
    const x = s * (6.6 + HW * k); if (s > 0 && (k === 2 || k === 3)) continue;   // the fire station's plot
    const seed = 700 + k * 7 + s * 3, r = rng(seed), tint = ['#ffffff', '#f2e8dc', '#e8dccc', '#f8efe2'][Math.floor(r() * 4)], door = DOORS[Math.floor(r() * DOORS.length)];
    const hero = s < 0 && k >= 2 && k <= 5;
    if (hero) { const h = makeHouse(seed, { tint, door, glass: glassM, shell: true }); h.position.set(x, 0, 5); h.rotation.y = Math.PI; U.intact.add(h); U.heroes.push(h); }
    else { const h = makeHouse(seed, { tint, door, glass: glassM }); h.position.set(x, 0, 5); h.rotation.y = Math.PI; U.intact.add(h);
      const d = makeHouse(seed, { tint, door, glass: sm('#0e0e10', 0.9), roofless: Math.abs(x) < 40 }); d.position.copy(h.position); d.rotation.y = Math.PI; U.damaged.add(d); }
  }
  // the hero houses after the blast: broken walls and heaps of rubble
  U.ruins = new THREE.Group(); g.add(U.ruins);
  for (const h of U.heroes) { const x = h.position.x; brokenWall(U.ruins, x - HW / 2, x + HW / 2, 5.1, 2.6, Math.round(-x * 3), stockM, 0.25); brokenWall(U.ruins, x - HW / 2, x + HW / 2, 11.9, 3.8, Math.round(-x * 5), stockM, 0.25); rubble(U.ruins, x, 7.5, HW, 6, 1.6, Math.round(-x * 11), 90); }
  // the fire station: red brick, two arched appliance doors, a hose tower
  const fs = new THREE.Group(); fs.position.set(6.6 + HW * 2.5, 0, 5); U.intact.add(fs);
  at(mesh(box(9.6, 7.5, 9), redM), 0, 3.75, 4.5, fs); at(mesh(box(2.6, 13, 2.6), redM), 3.4, 6.5, 6.5, fs); at(mesh(new THREE.ConeGeometry(2.1, 1.6, 4), slateM), 3.4, 13.8, 6.5, fs).rotation.y = Math.PI / 4;
  for (const dx of [-2.3, 1.1]) { at(mesh(box(2.6, 3.4, 0.08), sm('#5a1a16', 0.5)), dx, 1.7, -0.05, fs); at(mesh(cyl(1.3, 1.3, 0.1, 12, 1, false, 0, Math.PI), stone), dx, 3.4, -0.02, fs).rotation.set(Math.PI / 2, 0, Math.PI / 2 * 0); }
  at(mesh(new THREE.PlaneGeometry(4.2, 0.8), texMat(TEX.station, 0.8), { cast: false }), -0.6, 5.4, -0.06, fs).rotation.y = Math.PI;
  for (const dx of [-3.2, -0.6, 2.0]) at(mesh(box(1.1, 1.4, 0.05), glassM), dx, 6.2, -0.04, fs);
  const fsR = new THREE.Group(); fsR.position.copy(fs.position); U.ruins.add(fsR); brokenWall(fsR, -4.8, 4.8, -0.05, 3.2, 77, redM, 0.35); rubble(fsR, 0, 4, 9, 8, 2.4, 78, 160); brokenWall(fsR, 0.5, 8.5, 4.8, 6, 79, redM, 0.35, 'z');
  // ---- Fort Street: terraces both sides, running north from the road ----
  for (let k = 0; k < 18; k++) for (const s of [-1, 1]) { const seed = 1300 + k * 5 + s, r = rng(seed);
    const h = makeHouse(seed, { tint: ['#ffffff', '#efe4d6', '#e4d8c8'][Math.floor(r() * 3)], door: DOORS[Math.floor(r() * DOORS.length)], glass: glassM });
    h.position.set(5 * s, 0, 14.6 + HW * k); h.rotation.y = s < 0 ? Math.PI / 2 : -Math.PI / 2; g.add(h); }
  // gas lamps along Fort Street and the road (userData.lamps)
  U.lamps = [];
  for (let z = 10; z < 90; z += 12) for (const s of [-1, 1]) { const l = makeGasLamp(); l.position.set(3.35 * s, 0, z + (s > 0 ? 6 : 0)); g.add(l); U.lamps.push(l); }
  for (let x = -60; x <= 60; x += 15) { const l = makeGasLamp(); l.position.set(x + 7, 0, 3.35); g.add(l); U.lamps.push(l); }
  // ---- the works: a boundary wall, the main works building, the TNT melt house, the chimney, sheds, tanks, a jetty ----
  const works = new THREE.Group(); g.add(works); U.works = works;
  for (const [x0, x1] of [[-60, -3.5], [3.5, 60]]) at(mesh(box(x1 - x0, 2.6, 0.4), redM2), (x0 + x1) / 2, 1.3, -5.2, works);
  for (const s of [-1, 1]) at(mesh(box(0.8, 3.4, 0.8), redM2), 3.5 * s, 1.7, -5.2, works);
  const gate = at(mesh(box(7, 2.3, 0.08), iron), 0, 1.15, -5.4, works); U.gate = gate;
  at(mesh(new THREE.PlaneGeometry(7.6, 0.95), texMat(TEX.sign, 0.8), { cast: false }), 0, 3.0, -4.96, works);
  const shedRoof = (w, d, x, y, z, m) => { const rs = new THREE.Shape([new THREE.Vector2(-d / 2 - 0.3, 0), new THREE.Vector2(d / 2 + 0.3, 0), new THREE.Vector2(0, d * 0.28)]);
    const rg = new THREE.ExtrudeGeometry(rs, { depth: w + 0.4, bevelEnabled: false }); rg.rotateY(Math.PI / 2); rg.translate(-(w + 0.4) / 2 + x, y, z); return at(mesh(rg, m), 0, 0, 0, works); };
  const winRow = (x0, x1, y, z, face = 1) => { for (let x = x0; x <= x1; x += 2.2) at(mesh(box(1.1, 1.6, 0.06), glassM), x, y, z + 0.04 * face, works); };
  // main works building (soda crystals, before the war)
  at(mesh(box(22, 12, 18), redM), -17, 6, -21, works); shedRoof(22, 18, -17, 12, -21, slateM); for (const y of [2.2, 6.0, 9.6]) winRow(-27, -7, y, -12, 1);
  // the melt house (TNT purification): tall, with a louvred lantern on the ridge
  const melt = new THREE.Group(); works.add(melt); U.melt = melt;
  at(mesh(box(12, 14, 14), redM), MELT.x, 7, MELT.z, melt); const mr = shedRoof(12, 14, MELT.x, 14, MELT.z, slateM); works.remove(mr); melt.add(mr);
  at(mesh(box(2.4, 1.6, 10), sm('#3a3430', 0.8)), MELT.x, 18.6, MELT.z, melt);
  const meltGlass = new THREE.MeshStandardMaterial({ color: '#2a2018', roughness: 0.3, emissive: new THREE.Color('#ff8a30'), emissiveIntensity: 0 }); U.meltGlass = meltGlass;
  for (const y of [3, 7.5, 11.5]) for (let x = MELT.x - 4.4; x <= MELT.x + 4.4; x += 2.2) for (const [zz, ry] of [[MELT.z + 7.04, 0], [MELT.z - 7.04, 0]]) at(mesh(box(1.1, 1.8, 0.06), meltGlass), x, y, zz, melt);
  for (const y of [3, 7.5, 11.5]) for (let z = MELT.z - 4.4; z <= MELT.z + 4.4; z += 2.2) at(mesh(box(0.06, 1.8, 1.1), meltGlass), MELT.x - 6.04, y, z, melt);
  // the chimney: tall, round, red brick, with a banded top
  const chim = new THREE.Group(); works.add(chim); chim.position.set(16, 0, -34); U.chimney = chim;
  at(mesh(box(4, 3, 4), redM), 0, 1.5, 0, chim); at(mesh(cyl(1.2, 1.8, 34, 12), redM), 0, 20, 0, chim); at(mesh(cyl(1.45, 1.3, 1.2, 12), sm('#3a3430', 0.8)), 0, 37.4, 0, chim);
  // sheds of corrugated iron, storage tanks, stacked barrels
  const corr = texMat(TEX.corr, 0.6, { metalness: 0.3 });
  for (const [x, z, w, d, h] of [[24, -16, 16, 12, 6], [42, -22, 14, 18, 7], [-40, -16, 14, 12, 6], [-44, -34, 18, 14, 8]]) { at(mesh(box(w, h, d), corr), x, h / 2, z, works); shedRoof(w, d, x, h, z, corr); }
  for (const [x, z] of [[28, -38], [34, -38], [-24, -40]]) { at(mesh(cyl(3, 3, 6, 16), sm('#4a4e50', 0.6, { metal: 0.4 })), x, 3, z, works); at(mesh(cyl(3.05, 3.05, 0.2, 16), iron), x, 6.05, z, works); }
  // a jetty and a moored sailing barge
  at(mesh(box(6, 0.3, 16), sm('#5a4836', 0.9)), -8, 0.0, -52, works); for (const x of [-10.6, -5.4]) for (let z = -45; z > -60; z -= 3) at(mesh(cyl(0.18, 0.18, 2.2, 6), sm('#3a2e22', 0.9)), x, -0.9, z, works);
  const barge = new THREE.Group(); barge.position.set(6, -1.5, -58); works.add(barge); at(mesh(rbox(5, 1.5, 18, 0.3), sm('#2a2420', 0.8)), 0, 0.7, 0, barge); at(mesh(cyl(0.15, 0.2, 16, 6), sm('#5a4430', 0.9)), 0, 9, 2, barge);
  const sail = new THREE.Shape([new THREE.Vector2(0, 0), new THREE.Vector2(6, 0), new THREE.Vector2(0.5, 11)]); at(mesh(new THREE.ShapeGeometry(sail), sm('#8a3a24', 0.9, { side: THREE.DoubleSide })), 0.1, 3, 2.2, barge).rotation.y = Math.PI / 2;
  // ---- the works after the blast: flattened, burning rubble, a stump of the melt house, twisted girders; the chimney stands ----
  const wr = new THREE.Group(); g.add(wr); U.worksRuin = wr;
  rubble(wr, MELT.x, MELT.z, 30, 26, 2.6, 901, 420); rubble(wr, -17, -21, 24, 20, 3.0, 902, 300); rubble(wr, 26, -18, 18, 14, 1.8, 903, 160);
  brokenWall(wr, -28, -6, -12, 5.5, 904, redM, 0.4); brokenWall(wr, -28, -6, -30, 7.5, 905, redM, 0.4); brokenWall(wr, -30, -12, -28, 4.0, 906, redM, 0.4, 'z');
  for (const [x0, x1] of [[-60, -14], [10, 60]]) brokenWall(wr, x0, x1, -5.2, 2.2, 907 + x0, redM2, 0.4);
  { const r = rng(911); for (let i = 0; i < 14; i++) { const gd = at(mesh(box(0.3, 0.3, 4 + r() * 5), sm('#2a2420', 0.6, { metal: 0.5 })), MELT.x + (r() - 0.5) * 22, 0.8 + r() * 2.5, MELT.z + (r() - 0.5) * 18, wr); gd.rotation.set((r() - 0.5) * 1.4, r() * 3, (r() - 0.5) * 1.2); } }
  const crater = at(mesh(cyl(9, 6, 0.2, 18), sm('#1e1a16', 1)), MELT.x, -0.05, MELT.z, wr);
  for (const [x, z] of [[28, -38], [-24, -40]]) { const tk = at(mesh(cyl(3, 3, 3.5, 16, 1, true), sm('#3a3c3e', 0.7, { metal: 0.4, side: THREE.DoubleSide })), x, 1.75, z, wr); tk.rotation.z = 0.25; }
  at(mesh(box(4, 3, 4), redM), 16, 1.5, -34, wr); at(mesh(cyl(1.2, 1.8, 34, 12), redM), 16, 20, -34, wr); at(mesh(cyl(1.45, 1.3, 1.2, 12), sm('#3a3430', 0.8)), 16, 37.4, -34, wr);
  // ---- across the river: the Greenwich peninsula, low sheds and the great gasholder (frame and bell) ----
  const far = new THREE.Group(); g.add(far);
  for (let i = 0; i < 26; i++) { const r = rng(1500 + i); at(mesh(box(10 + r() * 30, 4 + r() * 10, 10 + r() * 20), sm(['#3a3430', '#4a3e34', '#2e2c2a'][i % 3], 0.9)), -300 + i * 24 + r() * 10, 2, -330 - r() * 80, far); }
  const gas = new THREE.Group(); gas.position.copy(GASHOLDER); far.add(gas); U.gas = gas;
  const bell = at(mesh(cyl(30, 30, 34, 28), sm('#4a5048', 0.6, { metal: 0.3 })), 0, 17, 0, gas); U.gasBell = bell;
  at(mesh(cyl(30.3, 30.3, 0.6, 28), iron), 0, 34.2, 0, gas);
  for (let a = 0; a < 16; a++) { const an = a / 16 * Math.PI * 2; at(mesh(box(0.8, 46, 0.8), iron), Math.cos(an) * 32, 23, Math.sin(an) * 32, gas); }
  for (const y of [15, 30, 45]) { const ring = at(mesh(new THREE.TorusGeometry(32, 0.35, 4, 32), iron), 0, y, 0, gas); ring.rotation.x = Math.PI / 2; }
  // more terraces beyond (rooftops seen from above), and London's haze to the west
  const roofs = new THREE.Group(); g.add(roofs); { const r = rng(1600);
    for (let i = 0; i < 70; i++) { const x = -140 + (i % 14) * 20 + (r() - 0.5) * 2, z = 30 + Math.floor(i / 14) * 22; if (Math.abs(x) < 12 && z < 100) continue; at(mesh(box(16, 5.4, 7), stockM), x, 2.7, z, roofs); const rs = new THREE.Shape([new THREE.Vector2(-3.6, 0), new THREE.Vector2(3.6, 0), new THREE.Vector2(0, 1.9)]); const rg = new THREE.ExtrudeGeometry(rs, { depth: 16, bevelEnabled: false }); rg.rotateY(Math.PI / 2); rg.translate(x - 8, 5.4, z); at(mesh(rg, slateM), 0, 0, 0, roofs); } }
  // ---- the wider city: plain blocks (terraces, warehouses, a few taller buildings, chimneys and church spires) filling the
  // distance on both banks, so the riverside reads as part of a big city. No windows or detail: fog does the rest.
  { const r = rng(1700), cols = ['#5a4a40', '#4e4440', '#625548', '#3e3a38', '#56504a'], geos = cols.map(() => []), tall = [], spires = [];
    const blk = (x, z, w, d, h, c) => { const b = new THREE.BoxGeometry(w, h, d); b.rotateY((r() - 0.5) * 0.12); b.translate(x, h / 2 - 0.2, z); geos[c].push(b); };
    const tooNear = (x, z) => (z > -60 && z < 128 && Math.abs(x) < 150) || (z < -46 && z > -300) || Math.hypot(x - GASHOLDER.x, z - GASHOLDER.z) < 45 || (z <= -300 && z > -420 && Math.abs(x) < 320);
    for (let i = 0; i < 1500; i++) { const x = (r() - 0.5) * 1500, z = -900 + r() * 1600; if (tooNear(x, z)) continue;
      const far = Math.min(1, Math.hypot(x, z) / 700), west = x < -200 ? 1.35 : 1;   // towards the City of London it gets taller
      const w = 12 + r() * 26, d = 10 + r() * 20, h = (5 + r() * 12 + (r() < 0.12 ? 10 + r() * 18 : 0)) * west * (0.9 + 0.3 * far);
      blk(x, z, w, d, h, Math.floor(r() * cols.length));
      if (r() < 0.07) tall.push([x + (r() - 0.5) * w * 0.6, z + (r() - 0.5) * d * 0.6, h]);
      if (r() < 0.02) spires.push([x, z, h]); }
    for (const [x, z, h] of tall) { const c = new THREE.CylinderGeometry(0.9, 1.3, 18 + r() * 14, 8); c.translate(x, h + 8, z); geos[3].push(c); }    // factory chimneys
    for (const [x, z, h] of spires) { const tw = new THREE.BoxGeometry(5, 14, 5); tw.translate(x, h + 7, z); geos[1].push(tw); const sp = new THREE.ConeGeometry(3.2, 16, 4); sp.rotateY(Math.PI / 4); sp.translate(x, h + 22, z); geos[1].push(sp); }   // church towers
    const city = new THREE.Group(); g.add(city); U.city = city;
    geos.forEach((gs, i) => { if (gs.length) at(mesh(mergeGeometries(gs), sm(cols[i], 0.95), { cast: false }), 0, 0, 0, city); }); }
  // switches
  U.setState = state => { // 'intact' | 'ruin'
    const ruin = state === 'ruin'; U.works.visible = !ruin; U.worksRuin.visible = ruin; U.ruins.visible = ruin; U.damaged.visible = ruin; U.intact.visible = !ruin;
    U.heroes.forEach(h => { h.visible = !ruin; }); fs.visible = !ruin; U.gasBell.visible = !ruin; };
  U.setState('intact');
  return g;
}

// ---------- THE MELT-POT ROOM (interior of the TNT plant) ----------
// A brick room 16 x 11 m, 6 m high, floor y = 0, centred at the origin; the door to the stairs at x = +8 (the east wall).
// Three iron melt pots on brick plinths along z = -1.5, each under a hood; casks and crates of TNT along the walls.
export const POTS = [V(-4.5, 0, -1.5), V(0, 0, -1.5), V(4.5, 0, -1.5)];
H.floor = () => 0;
function buildFloor(scene) {
  const g = new THREE.Group(); scene.add(g); S.floor = g; g.visible = false; const U = g.userData;
  const brick = texMat(TEX.red, 0.92); brick.side = THREE.BackSide; brick.map = TEX.red.clone(); brick.map.repeat.set(5, 2); brick.map.needsUpdate = true;
  const planks = texMat(TEX.planks, 0.9);
  const none = new THREE.MeshBasicMaterial({ visible: false });
  at(mesh(new THREE.BoxGeometry(16, 6, 11), [brick, brick, none, planks, brick, brick], { cast: false }), 0, 3, 0, g);
  const floor = at(mesh(new THREE.PlaneGeometry(16, 11), planks, { cast: false }), 0, 0.001, 0, g); floor.rotation.x = -Math.PI / 2; planks.map.repeat.set(5, 3);
  const ceil = at(mesh(new THREE.PlaneGeometry(16, 11), sm('#3a3430', 0.9), { cast: false }), 0, 6, 0, g); ceil.rotation.x = Math.PI / 2;
  for (let x = -6; x <= 6; x += 3) at(mesh(box(0.3, 0.4, 11), sm('#4a3a2a', 0.85)), x, 5.8, 0, g);                       // beams
  // high windows on the north wall (z = -5.5): night or day behind them (userData.winMat)
  const winMat = new THREE.MeshStandardMaterial({ color: '#1a2230', emissive: new THREE.Color('#1a2a40'), emissiveIntensity: 1 }); U.winMat = winMat;
  for (let x = -6; x <= 6; x += 3) { at(mesh(box(1.4, 1.8, 0.05), winMat, { cast: false }), x, 4.3, -5.47, g); at(mesh(box(1.5, 0.06, 0.1), sm('#3a3430', 0.8)), x, 3.37, -5.44, g); at(mesh(box(0.05, 1.8, 0.07), sm('#3a3430', 0.8)), x, 4.3, -5.45, g); }
  // the door to the stairs (east wall), open
  at(mesh(box(0.1, 2.4, 1.6), sm('#0a0806', 1)), 7.97, 1.2, 2.5, g); at(mesh(box(0.08, 2.4, 0.06), sm('#4a3a2a', 0.8)), 7.9, 1.2, 1.67, g); at(mesh(box(0.08, 2.4, 0.06), sm('#4a3a2a', 0.8)), 7.9, 1.2, 3.33, g);
  // the melt pots: iron pans on brick plinths, steam hoods and flues to the roof
  const ironM = sm('#2a2a2c', 0.5, { metal: 0.6 }), brickP = texMat(TEX.red, 0.92);
  U.pots = POTS.map(p => { const pg = new THREE.Group(); pg.position.copy(p); g.add(pg);
    at(mesh(box(2.0, 0.55, 2.0), brickP), 0, 0.275, 0, pg);
    const pan = at(mesh(new THREE.CylinderGeometry(0.9, 0.7, 0.6, 16, 1, true), sm('#2a2a2c', 0.5, { metal: 0.6, side: THREE.DoubleSide })), 0, 0.85, 0, pg);
    at(mesh(new THREE.CylinderGeometry(0.7, 0.7, 0.04, 16), ironM), 0, 0.57, 0, pg);
    at(mesh(new THREE.TorusGeometry(0.9, 0.05, 5, 18), ironM), 0, 1.15, 0, pg).rotation.x = Math.PI / 2;
    const melt = at(mesh(new THREE.CircleGeometry(0.86, 16), mat('#c8a04a', { rough: 0.3, emissive: '#6a4a10', ei: 0.4, flat: false })), 0, 1.04, 0, pg); melt.rotation.x = -Math.PI / 2;
    at(mesh(new THREE.ConeGeometry(1.1, 0.8, 4, 1, true), sm('#3a3a3c', 0.6, { metal: 0.4, side: THREE.DoubleSide })), 0, 3.0, 0, pg).rotation.y = Math.PI / 4;
    at(mesh(cyl(0.22, 0.22, 2.6, 8), ironM), 0, 4.7, 0, pg);
    for (const s of [-1, 1]) at(mesh(box(0.08, 1.5, 0.08), ironM), 0.75 * s, 1.9, -0.75, pg);
    return { g: pg, melt }; });
  // casks of crude TNT and crates along the walls, a bench, scales
  const bar = (x, z, n = 1) => { for (let i = 0; i < n; i++) { const b = makeBarrel(); b.position.set(x + i * 0.62, 0, z); g.add(b); } };
  bar(-7.2, 4.6, 4); bar(-7.2, 3.9, 3); bar(3.4, 4.7, 3);
  for (const [x, y, z] of [[-1.6, 0.3, 4.8], [-0.8, 0.3, 4.8], [-1.2, 0.9, 4.8], [6.6, 0.3, -4.6], [6.6, 0.9, -4.6], [5.8, 0.3, -4.6]]) { const c = makeCrate(); c.position.set(x, y, z); g.add(c); }
  at(mesh(box(2.6, 0.08, 0.9), sm('#6a5038', 0.8)), -5.5, 0.95, -4.6, g); for (const s of [-1, 1]) for (const z of [-4.25, -4.95]) at(mesh(box(0.08, 0.95, 0.08), sm('#4a3828', 0.8)), -5.5 + 1.2 * s, 0.475, z, g);
  // hanging lamps (userData.lampMats glow)
  U.lamps = []; for (const x of [-4.5, 0, 4.5]) for (const z of [2.2]) { const l = new THREE.Group(); l.position.set(x, 4.2, z); g.add(l); at(mesh(cyl(0.01, 0.01, 1.6, 4), sm('#1a1a1a', 0.5)), 0, 0.8, 0, l); at(mesh(new THREE.ConeGeometry(0.32, 0.22, 10, 1, true), sm('#2a3a2a', 0.5, { side: THREE.DoubleSide })), 0, 0, 0, l); at(mesh(sph(0.1, 8, 6), glow('#ffd8a0', 2.0)), 0, -0.08, 0, l); U.lamps.push(l); }
  return g;
}

// ---------- A PARLOUR on Fort Street (for the windows blown in) ----------
// A small front room 4 x 4 m, 2.9 m high, centred at the origin; the window in the south wall (z = -2), the camera at the
// north side looking at it. A table with tea things, two chairs, the fireplace on the west wall. Floor y = 0.
H.parlour = () => 0;
function buildParlour(scene) {
  const g = new THREE.Group(); scene.add(g); S.parlour = g; g.visible = false; const U = g.userData;
  const paper = texMat(TEX.wallpaper, 0.9); paper.side = THREE.BackSide; const none = new THREE.MeshBasicMaterial({ visible: false });
  const boards = texMat(TEX.planks, 0.85); boards.map = TEX.planks.clone(); boards.map.repeat.set(2, 2); boards.map.needsUpdate = true;
  // the room minus the south wall (that wall has the window opening; built from pieces)
  at(mesh(new THREE.BoxGeometry(4, 2.9, 4), [paper, paper, sm('#d8d0c0', 0.9, { side: THREE.BackSide }), none, none, paper], { cast: false }), 0, 1.45, 0, g);
  const fl = at(mesh(new THREE.PlaneGeometry(4, 4), boards, { cast: false }), 0, 0.001, 0, g); fl.rotation.x = -Math.PI / 2;
  const wallM = texMat(TEX.wallpaper, 0.9); const sw = (x0, x1, y0, y1) => at(mesh(box(x1 - x0, y1 - y0, 0.25), wallM), (x0 + x1) / 2, (y0 + y1) / 2, -2.12, g);
  sw(-2, -0.8, 0, 2.9); sw(0.8, 2, 0, 2.9); sw(-0.8, 0.8, 0, 0.85); sw(-0.8, 0.8, 2.35, 2.9);
  // outside the window: the street at night, lit orange by the fire (a backdrop card)
  const night = new THREE.MeshBasicMaterial({ color: '#1a1a2a' }); U.outside = night; at(mesh(new THREE.PlaneGeometry(8, 5), night, { cast: false }), 0, 1.6, -4.5, g);
  // the window: sash frame, two panes (userData.panes), net curtains, heavy curtains
  const frame = sm('#e8e2d2', 0.6);
  for (const [x, y, w, h] of [[0, 0.88, 1.6, 0.06], [0, 2.32, 1.6, 0.06], [0, 1.6, 1.6, 0.05], [-0.78, 1.6, 0.05, 1.5], [0.78, 1.6, 0.05, 1.5]]) at(mesh(box(w, h, 0.08), frame), x, y, -2.02, g);
  U.panes = [0, 1].map(k => { const p = at(mesh(box(1.52, 0.66, 0.02), new THREE.MeshStandardMaterial({ color: '#40485a', roughness: 0.05, metalness: 0.2, transparent: true, opacity: 0.35 }), { cast: false }), 0, k ? 1.96 : 1.24, -2.03, g); return p; });
  U.curtains = [-1, 1].map(s => { const c = new THREE.Group(); c.position.set(0.95 * s, 2.45, -1.9); g.add(c); at(mesh(box(0.42, 2.2, 0.06), sm('#7a2a2a', 0.95)), 0, -1.1, 0, c); return c; });
  U.nets = [-1, 1].map(s => { const c = new THREE.Group(); c.position.set(0.4 * s, 2.3, -1.97); g.add(c); at(mesh(box(0.78, 1.4, 0.01), new THREE.MeshStandardMaterial({ color: '#f2eee2', roughness: 0.9, transparent: true, opacity: 0.55, side: THREE.DoubleSide }), { cast: false }), 0, -0.7, 0, c); return c; });
  // table with a cloth, teapot, cups, an oil lamp (userData.lamp)
  const tbl = new THREE.Group(); tbl.position.set(0, 0, -0.4); g.add(tbl); U.table = tbl;
  at(mesh(box(1.3, 0.05, 0.9), sm('#5a3a26', 0.7)), 0, 0.74, 0, tbl); for (const sx of [-1, 1]) for (const sz of [-1, 1]) at(mesh(box(0.06, 0.74, 0.06), sm('#4a3020', 0.7)), 0.58 * sx, 0.37, 0.38 * sz, tbl);
  at(mesh(box(1.36, 0.012, 0.96), sm('#efe8d8', 0.9), { cast: false }), 0, 0.772, 0, tbl);
  const china = sm('#f4f0e6', 0.35); U.cups = [];
  at(mesh(sph(0.1, 10, 8), china), -0.2, 0.86, 0.05, tbl).scale.set(1, 0.85, 1); at(mesh(cyl(0.012, 0.02, 0.12, 6), china), -0.08, 0.88, 0.05, tbl).rotation.z = -1.0;
  for (const [x, z] of [[0.25, 0.2], [0.3, -0.22]]) { U.cups.push(at(mesh(cyl(0.045, 0.035, 0.07, 10), china), x, 0.815, z, tbl)); at(mesh(cyl(0.08, 0.08, 0.01, 12), china, { cast: false }), x, 0.783, z, tbl); }
  const lamp = new THREE.Group(); lamp.position.set(0.45, 0.78, -0.1); tbl.add(lamp); at(mesh(cyl(0.07, 0.1, 0.12, 10), sm('#8a6a3a', 0.4, { metal: 0.6 })), 0, 0.06, 0, lamp);
  at(mesh(cyl(0.045, 0.06, 0.24, 10), new THREE.MeshStandardMaterial({ color: '#fff0c8', emissive: new THREE.Color('#ffc870'), emissiveIntensity: 1.4, transparent: true, opacity: 0.8 }), { cast: false }), 0, 0.24, 0, lamp); U.lamp = lamp;
  // chairs (a mother on the west side, her daughter on the east side) — seat height 0.46
  U.chairs = [[-1.17, -0.4, Math.PI / 2], [1.17, -0.4, -Math.PI / 2]].map(([x, z, ry]) => { const c = new THREE.Group(); c.position.set(x, 0, z); c.rotation.y = ry; g.add(c);
    at(mesh(box(0.46, 0.05, 0.44), sm('#4a3020', 0.7)), 0, 0.44, 0, c); for (const sx of [-1, 1]) for (const sz of [-1, 1]) at(mesh(box(0.045, 0.44, 0.045), sm('#3a2418', 0.7)), 0.2 * sx, 0.22, 0.19 * sz, c);
    at(mesh(box(0.46, 0.55, 0.04), sm('#4a3020', 0.7)), 0, 0.74, -0.21, c); return c; });
  // fireplace on the west wall, a mantel clock, a picture
  at(mesh(box(0.3, 1.1, 1.4), sm('#2a2626', 0.6)), -1.86, 0.55, 0.8, g); at(mesh(box(0.4, 0.08, 1.6), sm('#5a3a26', 0.7)), -1.82, 1.14, 0.8, g);
  at(mesh(box(0.12, 0.5, 0.7), mat('#ff8a30', { emissive: '#ff6a10', ei: 0.8 }), { cast: false }), -1.7, 0.3, 0.8, g);
  at(mesh(box(0.14, 0.24, 0.2), sm('#3a2418', 0.6)), -1.8, 1.3, 0.8, g);
  at(mesh(box(0.04, 0.5, 0.7), sm('#6a5038', 0.7)), 1.97, 1.7, 0.5, g);
  return g;
}

// ---------- THE MAP: London's East End and the Thames, 1917 (stylized, approximate) ----------
// 1 unit = 1 km, x east, -z north, the map on y = 0 centred on Silvertown (0, 0). Labels are pinned by the overlay.
export const MAPLL = (lon, lat) => V((lon - 0.03) * 69.4, 0, -(lat - 51.502) * 111.2);
export const MAPPINS = { sil: MAPLL(0.03, 51.502), city: MAPLL(-0.09, 51.514), green: MAPLL(0.002, 51.493), wool: MAPLL(0.068, 51.492), west: MAPLL(-0.135, 51.5) };
function buildMap(scene) {
  const g = new THREE.Group(); scene.add(g); S.map = g; g.visible = false;
  // the Thames, approximately, west to east (lon, lat)
  const T = [[-0.18, 51.485], [-0.15, 51.484], [-0.125, 51.497], [-0.118, 51.506], [-0.104, 51.509], [-0.088, 51.507], [-0.075, 51.505], [-0.06, 51.503], [-0.045, 51.503], [-0.033, 51.508],
    [-0.024, 51.502], [-0.021, 51.492], [-0.012, 51.486], [-0.004, 51.485], [0.004, 51.49], [0.007, 51.499], [0.004, 51.506], [0.012, 51.508], [0.022, 51.501], [0.034, 51.499], [0.05, 51.497],
    [0.066, 51.495], [0.085, 51.502], [0.105, 51.508], [0.13, 51.507], [0.16, 51.5]];
  const W = 1024, Hh = 1024, LON0 = -0.18, LON1 = 0.16, LAT0 = 51.44, LAT1 = 51.56;
  const X = lon => (lon - LON0) / (LON1 - LON0) * W, Y = lat => (1 - (lat - LAT0) / (LAT1 - LAT0)) * Hh;
  const tex = canvasTex(W, Hh, (c, w, h) => { const r = rng(55);
    c.fillStyle = '#d8c8a2'; c.fillRect(0, 0, w, h);
    for (let i = 0; i < 2600; i++) { const x = r() * w, y = r() * h; const lon = LON0 + x / w * (LON1 - LON0), lat = LAT1 - y / h * (LAT1 - LAT0); const dense = Math.exp(-((lon + 0.05) ** 2) / 0.01 - ((lat - 51.51) ** 2) / 0.0012);
      if (r() < 0.25 + 0.7 * dense) { c.fillStyle = `rgba(${120 + r() * 30},${80 + r() * 20},${60 + r() * 16},${0.18 + 0.25 * dense})`; c.fillRect(x, y, 3 + r() * 6, 2 + r() * 4); } }
    c.strokeStyle = 'rgba(110,70,50,0.18)'; c.lineWidth = 1; for (let k = 0; k < 40; k++) { c.beginPath(); c.moveTo(r() * w, r() * h); c.lineTo(r() * w, r() * h); c.stroke(); }
    c.lineCap = 'round'; c.lineJoin = 'round';
    for (const [lw, col] of [[30, '#5a7488'], [22, '#7c98ac']]) { c.strokeStyle = col; c.lineWidth = lw; c.beginPath(); T.forEach(([lo, la], i) => i ? c.lineTo(X(lo), Y(la)) : c.moveTo(X(lo), Y(la))); c.stroke(); }
    c.strokeStyle = 'rgba(70,50,40,0.5)'; c.lineWidth = 3; c.setLineDash([10, 8]); c.strokeRect(14, 14, w - 28, h - 28); }, [1, 1]);
  const kmW = (LON1 - LON0) * 69.4, kmH = (LAT1 - LAT0) * 111.2;
  const plane = at(mesh(new THREE.PlaneGeometry(kmW, kmH), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.95 }), { cast: false, receive: true }), (LON0 + LON1) / 2 * 69.4 - 0.03 * 69.4, 0, -((LAT0 + LAT1) / 2 - 51.502) * 111.2, g); plane.rotation.x = -Math.PI / 2;
  // a few raised blocks of buildings for depth (more towards the City)
  const r = rng(56); scatter(g, new THREE.BoxGeometry(0.12, 0.1, 0.12), sm('#9a7a60', 0.9), 900, (i, o) => { const lon = LON0 + r() * (LON1 - LON0), lat = LAT0 + r() * (LAT1 - LAT0);
    const d = T.reduce((m, [a, b]) => Math.min(m, Math.hypot((a - lon) * 69.4, (b - lat) * 111.2)), 9); if (d < 0.55) return false; const dense = Math.exp(-((lon + 0.05) ** 2) / 0.012 - ((lat - 51.51) ** 2) / 0.0015);
    if (r() > 0.3 + 0.7 * dense) return false; const p = MAPLL(lon, lat); o.position.set(p.x, 0.05, p.z); o.scale.set(1 + r() * 2, 0.6 + r() * 2.5 * (0.3 + dense), 1 + r() * 2); }, { cast: true });
  // the shock rings and the blast glow (driven by the scene)
  const ringM = () => new THREE.MeshBasicMaterial({ color: '#ffb060', transparent: true, opacity: 0, depthWrite: false, side: THREE.DoubleSide });
  g.userData.rings = Array.from({ length: 4 }, () => { const m = mesh(new THREE.RingGeometry(0.96, 1, 64), ringM(), { cast: false }); m.rotation.x = -Math.PI / 2; m.position.copy(MAPPINS.sil).setY(0.08); g.add(m); m.userData.noAO = true; return m; });
  return g;
}

export function buildSets(scene) { makeTextures(); buildSil(scene); buildFloor(scene); buildParlour(scene); buildMap(scene); }
