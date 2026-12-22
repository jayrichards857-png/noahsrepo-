// Road vehicles of late-Victorian London for "The first drunk-driving arrest": the Bersey electric cab, a hansom, a
// four-wheeled growler, a two-horse omnibus and a brewer's dray. All face +z with the road at y = 0.
//   The Bersey follows what is documented (brougham-style body by Mulliner, driver outside, solid rubber tyres, a battery
//   tray slung under the frame, electric lamps, black and yellow paint); the driver's controls are a plausible stand-in.
// Tyres are rotationally symmetric, so only the spokes and hub turn (userData.roll(distance)).
// Rule against flicker: parts that touch meet face to face from opposite sides or are offset by at least 5 mm.
import { THREE, mat, mesh, box, cyl, at, V, rbox, mergeGeometries } from './engine.js';
import { makeHorse, horsePose } from './horse.js';
const sm = (c, rough = 0.8, extra = {}) => mat(c, { rough, flat: false, ...extra });
const noClip = m => { m.userData.noClip = true; return m; };
export const GLASS = new THREE.MeshStandardMaterial({ color: '#9fb4bc', roughness: 0.08, metalness: 0.2, transparent: true, opacity: 0.32, depthWrite: false });
export const LAMPGLASS = new THREE.MeshStandardMaterial({ color: '#fff2d0', roughness: 0.3, emissive: '#ffd890', emissiveIntensity: 0.15 });
const rod = (a, b, r, m, s = 6) => { const d = b.clone().sub(a), o = mesh(cyl(r, r, d.length(), s), m); o.position.copy(a).addScaledVector(d, 0.5); o.quaternion.setFromUnitVectors(V(0, 1, 0), d.normalize()); return o; };
const line = (pts, r, m) => noClip(mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 14, r, 5), m, { cast: false }));

function wheel(r, n, mats, x, z, parent) {
  const g = at(new THREE.Group(), x, r, z, parent), hubR = Math.min(0.1, r * 0.19);
  const tyre = new THREE.TorusGeometry(r - 0.034, 0.034, 8, 36); tyre.rotateY(Math.PI / 2); g.add(mesh(tyre, mats.tyre));
  const fel = new THREE.TorusGeometry(r - 0.085, 0.03, 6, 32); fel.rotateY(Math.PI / 2); g.add(noClip(mesh(fel, mats.rim)));
  const spin = new THREE.Group(); g.add(spin); const L = r - 0.09 - hubR * 0.75, parts = [];
  for (let k = 0; k < n; k++) { const s = box(0.026, L, 0.036); s.translate(0, hubR * 0.75 + L / 2, 0); s.rotateX(k * Math.PI * 2 / n); parts.push(s); }
  spin.add(noClip(mesh(mergeGeometries(parts), mats.spoke)));
  const h = cyl(hubR, hubR, 0.13, 10); h.rotateZ(Math.PI / 2); spin.add(noClip(mesh(h, mats.rim)));
  const cp = cyl(hubR * 0.5, hubR * 0.5, 0.17, 8); cp.rotateZ(Math.PI / 2); spin.add(noClip(mesh(cp, mats.cap)));
  return { g, spin, r };
}
const roller = ws => d => ws.forEach(w => { w.spin.rotation.x = d / w.r; });
const BRASS = sm('#c9a24a', 0.3, { metal: 0.8 }), IRON = sm('#1c1a1a', 0.5, { metal: 0.4 }), RUBBER = sm('#2a2725', 0.9), LEATHER = sm('#4a2a1c', 0.6), REIN = sm('#2a1a12', 0.7);
// a carriage lamp: brass case with a glowing pane front and side
function lamp(parent, x, y, z, s = 1) { const g = at(new THREE.Group(), x, y, z, parent); g.scale.setScalar(s);
  at(mesh(box(0.11, 0.17, 0.11), LAMPGLASS), 0, 0, 0, g); for (const [a, b] of [[-1, -1], [-1, 1], [1, -1], [1, 1]]) at(mesh(box(0.024, 0.18, 0.024), BRASS), a * 0.054, 0, b * 0.054, g);
  at(mesh(box(0.15, 0.03, 0.15), BRASS), 0, -0.103, 0, g); at(mesh(new THREE.ConeGeometry(0.1, 0.09, 4).rotateY(Math.PI / 4), BRASS), 0, 0.133, 0, g); return g; }

// ---------------- the Bersey electric cab ----------------
export const BERSEY = { floor: 1.135, seat: 0.305, seatZ: 0.6, wheel: V(0, 1.86, 1.03), front: 1.87, axF: 1.05, axR: -1.0, tr: 0.66 };
export function makeBersey() {
  const g = new THREE.Group(), blk = sm('#15151a', 0.32), yel = sm('#e2a81c', 0.42), W = { tyre: RUBBER, rim: yel, spoke: yel, cap: BRASS };
  const rails = sm('#2a282c', 0.6);
  for (const s of [-1, 1]) at(mesh(box(0.08, 0.08, 2.95), rails), s * 0.4, 0.6, 0.02, g);
  at(mesh(box(0.98, 0.3, 1.5), sm('#1a1816', 0.7)), 0, 0.39, -0.02, g);                                  // the battery tray, slung under the frame
  for (const z of [-0.6, 0.0, 0.55]) at(mesh(box(1.02, 0.04, 0.05), IRON), 0, 0.33, z, g);              // its straps
  // the passenger body: yellow below, black pillars, roof and rear quarters above, glazed doors and front
  at(mesh(rbox(1.36, 0.72, 1.76, 0.05), yel), 0, 1.005, -0.6, g);
  at(mesh(box(1.4, 0.05, 1.8), blk), 0, 1.385, -0.6, g);
  for (const s of [-1, 1]) { at(mesh(box(0.07, 0.69, 0.07), blk), s * 0.64, 1.755, 0.225, g); at(mesh(box(0.05, 0.69, 0.06), blk), s * 0.64, 1.755, -0.72, g);
    at(mesh(rbox(0.06, 0.69, 0.7, 0.02), blk), s * 0.64, 1.755, -1.105, g);
    at(mesh(box(0.012, 0.67, 0.86), GLASS), s * 0.64, 1.75, -0.25, g);
    at(mesh(box(0.02, 0.6, 0.78), yel), s * 0.688, 1.02, -0.25, g); for (const z of [-0.655, 0.155]) at(mesh(box(0.026, 0.64, 0.022), blk), s * 0.69, 1.02, z, g);
    at(mesh(box(0.05, 0.025, 0.1), BRASS), s * 0.72, 1.2, 0.05, g); at(mesh(box(0.2, 0.03, 0.34), IRON), s * 0.78, 0.56, -0.25, g); at(mesh(box(0.3, 0.03, 0.05), IRON), s * 0.59, 0.505, -0.25, g);
    lamp(g, s * 0.79, 1.62, 0.2, 1.0); at(mesh(box(0.07, 0.03, 0.03), BRASS), s * 0.708, 1.6, 0.2, g); }
  at(mesh(box(1.2, 0.69, 0.05), blk), 0, 1.755, -1.44, g); at(mesh(box(1.2, 0.67, 0.012), GLASS), 0, 1.75, 0.225, g);
  at(mesh(rbox(1.18, 0.42, 0.14, 0.05), LEATHER), 0, 1.63, -1.33, g);
  at(mesh(rbox(1.5, 0.1, 1.98, 0.045), blk), 0, 2.155, -0.6, g); at(mesh(rbox(1.3, 0.05, 1.7, 0.02), blk), 0, 2.225, -0.6, g);
  // the driver's box in front, a floorboard and a leather dash
  at(mesh(box(0.66, 0.3, 0.5), blk), 0, 0.795, 0.62, g); at(mesh(rbox(1.12, 0.42, 0.44, 0.03), blk), 0, 1.16, 0.52, g);
  for (const s of [-1, 1]) at(mesh(box(0.012, 0.28, 0.34), yel), s * 0.568, 1.16, 0.52, g);
  at(mesh(rbox(1.0, 0.06, 0.41, 0.02), LEATHER), 0, 1.403, 0.55, g); at(mesh(rbox(1.0, 0.26, 0.05, 0.02), LEATHER), 0, 1.565, 0.325, g);
  at(mesh(box(1.1, 0.045, 0.94), sm('#3a2a1e', 0.8)), 0, 1.1085, 1.215, g); at(mesh(box(0.6, 0.14, 0.72), blk), 0, 1.014, 1.27, g);
  const dash = at(new THREE.Group(), 0, 1.135, 1.67, g); dash.rotation.x = 0.16; at(mesh(rbox(1.1, 0.42, 0.045, 0.018), sm('#1c1614', 0.45)), 0, 0.21, 0, dash); at(mesh(box(1.12, 0.03, 0.06), BRASS), 0, 0.436, 0, dash);
  const top = BERSEY.wheel; g.add(rod(V(0, 1.14, 1.55), top.clone().add(V(0, -0.02, 0.012)), 0.018, BRASS));
  const sw = at(new THREE.Group(), top.x, top.y, top.z, g); sw.rotation.x = -(Math.PI / 2 + 0.55); const rim = at(noClip(mesh(new THREE.TorusGeometry(0.17, 0.014, 6, 24), sm('#2a1a10', 0.5))), 0, 0, 0, sw);
  for (let k = 0; k < 3; k++) { const sp = noClip(mesh(box(0.015, 0.16, 0.012), BRASS)); sp.geometry.translate(0, 0.085, 0); sp.rotation.z = k * Math.PI * 2 / 3; rim.add(sp); }
  g.add(rod(V(0.47, 1.14, 1.2), V(0.47, 1.7, 1.12), 0.013, IRON)); at(mesh(cyl(0.026, 0.026, 0.05, 8), BRASS), 0.47, 1.72, 1.117, g);     // the speed lever
  for (const s of [-1, 1]) { const h = cyl(0.1, 0.085, 0.13, 14); h.rotateX(Math.PI / 2); at(mesh(h, BRASS), s * 0.36, 1.27, 1.785, g); const f = cyl(0.082, 0.082, 0.012, 14); f.rotateX(Math.PI / 2); at(mesh(f, LAMPGLASS), s * 0.36, 1.27, 1.857, g); }
  // springs, axles and wheels (the front pair steers)
  for (const [z, y] of [[1.05, 0.42], [-1.0, 0.5]]) { const a = cyl(0.028, 0.028, 1.2, 8); a.rotateZ(Math.PI / 2); at(mesh(a, IRON), 0, y, z, g); for (const s of [-1, 1]) at(mesh(box(0.05, 0.05, 0.62), IRON), s * 0.5, y + 0.075, z, g); }
  const steer = [-1, 1].map(s => at(new THREE.Group(), s * 0.68, 0, 1.05, g)); const ws = [];
  steer.forEach(p => ws.push(wheel(0.42, 12, W, 0, 0, p))); for (const s of [-1, 1]) ws.push(wheel(0.5, 14, W, s * 0.74, -1.0, g));
  g.userData = { roll: roller(ws), steer: a => { steer.forEach(p => p.rotation.y = a); rim.rotation.z = a * 4; }, len: [-1.55, 1.9], half: 0.86,
    seats: [{ p: V(0, BERSEY.floor, BERSEY.seatZ), s: BERSEY.seat }], lamps: [V(-0.36, 1.27, 1.95), V(0.36, 1.27, 1.95)], sides: [V(-0.79, 1.62, 0.3), V(0.79, 1.62, 0.3)] };
  return g;
}

const hitch = (g, z, xs, coats, sc) => xs.map((x, i) => { const h = makeHorse({ coat: coats[i % coats.length], mane: i % 2 ? '#2a1a10' : '#14100c' }); h.scale.setScalar(sc); at(h, x, 0, z, g); return h; });
const trot = hs => (d, t, k = 1) => hs.forEach((h, i) => horsePose(h, { phase: d * 2.1 + i * 0.7, k, t: t + i * 0.6 }));

// ---------------- hansom: two big wheels, half doors in front, the driver high at the back ----------------
export function makeHansom({ body = '#17161a', trim = '#7a1e1e', coat = '#5a3420' } = {}) {
  const g = new THREE.Group(), b = sm(body, 0.35), t = sm(trim, 0.5), W = { tyre: RUBBER, rim: t, spoke: t, cap: BRASS };
  at(mesh(rbox(1.16, 0.1, 1.3, 0.03), b), 0, 0.62, -0.1, g);                                             // floor
  for (const s of [-1, 1]) { at(mesh(rbox(0.05, 0.62, 1.2, 0.02), b), s * 0.56, 0.985, -0.12, g); at(mesh(box(0.05, 0.72, 0.42), b), s * 0.56, 1.66, -0.51, g); at(mesh(box(0.05, 0.72, 0.05), b), s * 0.56, 1.66, 0.45, g);
    at(mesh(box(0.012, 0.7, 0.66), GLASS), s * 0.56, 1.65, 0.07, g); at(mesh(box(0.012, 0.36, 0.9), t), s * 0.592, 1.0, -0.12, g); lamp(g, s * 0.67, 1.55, 0.44, 0.95); }
  at(mesh(box(1.06, 1.35, 0.05), b), 0, 1.345, -0.695, g); at(mesh(rbox(1.0, 0.2, 0.42, 0.05), LEATHER), 0, 0.98, -0.45, g); at(mesh(rbox(1.0, 0.5, 0.1, 0.04), LEATHER), 0, 1.36, -0.61, g);
  for (const s of [-1, 1]) at(mesh(rbox(0.5, 0.56, 0.04, 0.015), b), s * 0.265, 0.97, 0.5, g);          // the folding half doors
  at(mesh(rbox(1.24, 0.07, 1.36, 0.03), b), 0, 2.06, -0.08, g);
  // the driver's perch behind the roof
  at(mesh(box(0.9, 0.05, 0.62), b), 0, 2.075, -1.09, g); for (const s of [-1, 1]) g.add(rod(V(s * 0.36, 0.7, -0.75), V(s * 0.36, 2.04, -1.3), 0.02, IRON));
  at(mesh(box(0.6, 0.235, 0.26), b), 0, 2.2185, -1.27, g); at(mesh(rbox(0.64, 0.06, 0.4, 0.02), LEATHER), 0, 2.368, -1.2, g); at(mesh(rbox(0.64, 0.24, 0.04, 0.015), LEATHER), 0, 2.53, -1.43, g);
  const ws = [-1, 1].map(s => wheel(0.76, 16, W, s * 0.82, -0.2, g)); const ax = cyl(0.03, 0.03, 1.55, 8); ax.rotateZ(Math.PI / 2); at(mesh(ax, IRON), 0, 0.5, -0.2, g);
  for (const s of [-1, 1]) at(mesh(box(0.05, 0.24, 0.08), IRON), s * 0.72, 0.64, -0.2, g);
  for (const s of [-1, 1]) g.add(rod(V(s * 0.5, 0.72, 0.56), V(s * 0.46, 1.22, 3.3), 0.03, t));         // shafts
  const hs = hitch(g, 2.25, [0], [coat], 0.92);
  for (const s of [-1, 1]) g.add(line([V(s * 0.14, 2.86, -0.7), V(s * 0.2, 2.4, 0.7), V(s * 0.24, 2.1, 2.2), V(s * 0.17, 2.18, 3.45)], 0.01, REIN));
  g.userData = { roll: roller(ws), trot: trot(hs), len: [-1.5, 4.2], half: 0.88, seats: [{ p: V(0, 2.103, -1.17), s: 0.305 }], hands: [V(-0.14, 2.86, -0.7), V(0.14, 2.86, -0.7)] };
  return g;
}
// ---------------- growler: a four-wheeled closed cab with a front box ----------------
export function makeGrowler({ body = '#1c2430', trim = '#8a6a2a', coat = '#4a2c1a' } = {}) {
  const g = new THREE.Group(), b = sm(body, 0.4), t = sm(trim, 0.5), W = { tyre: RUBBER, rim: t, spoke: t, cap: BRASS };
  at(mesh(rbox(1.36, 0.66, 1.8, 0.06), b), 0, 1.05, -0.55, g); at(mesh(box(1.4, 0.045, 1.84), t), 0, 1.405, -0.55, g);
  for (const s of [-1, 1]) { for (const z of [-1.4, -0.86, -0.24, 0.3]) at(mesh(box(0.06, 0.66, 0.07), b), s * 0.645, 1.757, z, g); at(mesh(box(0.012, 0.64, 1.66), GLASS), s * 0.645, 1.75, -0.55, g); at(mesh(box(0.012, 0.42, 0.52), t), s * 0.688, 1.08, -0.55, g);
    lamp(g, s * 0.77, 1.7, 0.33, 0.95); at(mesh(box(0.2, 0.03, 0.4), IRON), s * 0.7, 0.6, -0.55, g); }
  at(mesh(box(1.22, 0.66, 0.05), b), 0, 1.757, -1.41, g); at(mesh(box(1.22, 0.66, 0.05), b), 0, 1.757, 0.31, g); at(mesh(rbox(1.46, 0.09, 1.96, 0.04), b), 0, 2.135, -0.55, g);
  at(mesh(rbox(0.8, 0.34, 0.5, 0.03), sm('#6a4226', 0.7)), -0.12, 2.355, -0.8, g); for (const z of [-0.95, -0.65]) at(mesh(box(0.82, 0.36, 0.04), LEATHER), -0.12, 2.36, z, g);
  at(mesh(rbox(1.0, 0.5, 0.46, 0.03), b), 0, 1.33, 0.63, g); at(mesh(rbox(1.04, 0.06, 0.48, 0.02), LEATHER), 0, 1.615, 0.63, g); at(mesh(box(1.0, 0.045, 0.64), sm('#3a2a1e', 0.8)), 0, 1.3205, 1.27, g); at(mesh(box(0.6, 0.23, 0.36), b), 0, 1.18, 1.13, g);
  at(mesh(box(0.6, 0.26, 0.9), b), 0, 0.93, 0.85, g); const d = at(mesh(rbox(1.0, 0.42, 0.04, 0.015), sm('#1c1614', 0.5)), 0, 1.555, 1.62, g); d.rotation.x = 0.2;
  const ws = [wheel(0.44, 12, W, -0.66, 1.0, g), wheel(0.44, 12, W, 0.66, 1.0, g), wheel(0.56, 14, W, -0.76, -0.95, g), wheel(0.56, 14, W, 0.76, -0.95, g)];
  for (const [z, y] of [[1.0, 0.44], [-0.95, 0.56]]) { const a = cyl(0.03, 0.03, 1.3, 8); a.rotateZ(Math.PI / 2); at(mesh(a, IRON), 0, y, z, g); }
  for (const s of [-1, 1]) g.add(rod(V(s * 0.46, 0.84, 1.36), V(s * 0.46, 1.2, 4.1), 0.03, t));
  const hs = hitch(g, 3.0, [0], [coat], 0.94);
  for (const s of [-1, 1]) g.add(line([V(s * 0.14, 2.06, 1.18), V(s * 0.2, 1.95, 2.2), V(s * 0.24, 1.98, 3.2), V(s * 0.17, 2.2, 4.2)], 0.01, REIN));
  g.userData = { roll: roller(ws), trot: trot(hs), len: [-1.55, 4.95], half: 0.88, seats: [{ p: V(0, 1.345, 0.72), s: 0.306 }], hands: [V(-0.14, 2.06, 1.18), V(0.14, 2.06, 1.18)] };
  return g;
}
// ---------------- the two-horse omnibus with garden seats on the roof ----------------
const txt = (w, h, draw) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return new THREE.MeshStandardMaterial({ map: t, roughness: 0.6 }); };
export function makeOmnibus({ body = '#7a2018', coats = ['#6a3e22', '#3a2618'] } = {}) {
  const g = new THREE.Group(), b = sm(body, 0.45), cr = sm('#e8d8a8', 0.55), dk = sm('#2a1a14', 0.7), W = { tyre: IRON, rim: cr, spoke: cr, cap: BRASS };
  const panel = txt(1024, 256, (c, w, h) => { c.fillStyle = body; c.fillRect(0, 0, w, h); c.strokeStyle = '#e8c868'; c.lineWidth = 5; c.strokeRect(14, 14, w - 28, h - 28); c.fillStyle = '#f0d078'; c.textAlign = 'center'; c.font = '700 92px Rubik'; c.letterSpacing = '6px'; c.fillText('OXFORD STREET', w / 2, 118); c.font = '700 54px Rubik'; c.fillText('BOND STREET · PICCADILLY', w / 2, 198); });
  const ad = txt(1024, 150, (c, w, h) => { c.fillStyle = '#20386a'; c.fillRect(0, 0, w, h); c.fillStyle = '#f6eedc'; c.textAlign = 'center'; c.font = '800 104px "Playfair Display"'; c.letterSpacing = '8px'; c.fillText('PURE BREAKFAST COCOA', w / 2, 112, w - 50); });
  const sideBox = (w, h, d, m, o) => { const k = o; return mesh(new THREE.BoxGeometry(w, h, d), [m, m, k, k, k, k]); };
  at(sideBox(1.76, 0.74, 3.5, panel, b), 0, 1.12, -0.35, g);                                             // lower panels, with the route
  for (const s of [-1, 1]) { for (let i = 0; i < 6; i++) at(mesh(box(0.06, 0.74, 0.07), cr), s * 0.83, 1.86, -2.05 + i * 0.68, g); at(mesh(box(0.012, 0.72, 3.4), GLASS), s * 0.83, 1.85, -0.35, g);
    at(sideBox(0.05, 0.5, 3.5, ad, dk), s * 0.93, 2.65, -0.35, g); for (const z of [-1.9, -0.8, 0.3, 1.2]) at(mesh(box(0.04, 0.3, 0.04), IRON), s * 0.88, 2.5, z, g); }
  at(mesh(box(1.6, 0.74, 0.05), b), 0, 1.86, 1.36, g); at(mesh(box(1.92, 0.1, 3.66), dk), 0, 2.29, -0.35, g);
  // garden seats: benches facing forward, two rows with an aisle
  const slat = sm('#a87a44', 0.7); const spots = [];
  for (const z of [-1.55, -0.65, 0.25]) for (const s of [-1, 1]) { at(mesh(box(0.66, 0.05, 0.31), slat), s * 0.5, 2.618, z - 0.03, g); at(mesh(box(0.66, 0.36, 0.04), slat), s * 0.5, 2.86, z - 0.27, g); for (const q of [-0.26, 0.26]) at(mesh(box(0.04, 0.252, 0.24), IRON), s * 0.5 + q, 2.467, z - 0.03, g); spots.push({ p: V(s * 0.36, 2.343, z - 0.02), s: 0.306 }); }
  // the driver's seat at the front edge of the roof
  at(mesh(box(0.72, 0.36, 0.38), dk), 0, 2.525, 1.23, g); at(mesh(rbox(0.76, 0.06, 0.4, 0.02), LEATHER), 0, 2.735, 1.24, g); at(mesh(box(1.0, 0.05, 0.5), dk), 0, 2.44, 1.77, g); for (const s of [-1, 1]) g.add(rod(V(s * 0.4, 1.6, 1.41), V(s * 0.4, 2.41, 1.9), 0.02, IRON));
  // the rear platform and the curving stair
  at(mesh(box(1.5, 0.08, 0.8), dk), 0, 0.6, -2.52, g); for (let i = 0; i < 6; i++) { const a = i / 5 * 1.3; at(mesh(box(0.5, 0.04, 0.24), slat), 0.42 - 0.1 * Math.sin(a), 0.92 + i * 0.27, -2.76 + i * 0.09, g); }
  g.add(rod(V(-0.68, 0.65, -2.86), V(-0.68, 2.24, -2.12), 0.018, BRASS)); g.add(rod(V(0.74, 0.65, -2.86), V(0.74, 2.9, -2.24), 0.018, BRASS));
  const ws = [wheel(0.5, 12, W, -0.74, 1.05, g), wheel(0.5, 12, W, 0.74, 1.05, g), wheel(0.62, 14, W, -0.98, -1.15, g), wheel(0.62, 14, W, 0.98, -1.15, g)];
  at(mesh(box(0.9, 0.2, 3.1), dk), 0, 0.63, -0.4, g);
  for (const [z, y] of [[1.05, 0.5], [-1.15, 0.62]]) { const a = cyl(0.03, 0.03, z > 0 ? 1.4 : 1.86, 8); a.rotateZ(Math.PI / 2); at(noClip(mesh(a, IRON)), 0, y, z, g); }
  g.add(rod(V(0, 0.72, 1.2), V(0, 1.2, 4.7), 0.035, slat));                                              // the pole between the pair
  const hs = hitch(g, 3.45, [-0.48, 0.48], coats, 0.98);
  for (const s of [-1, 1]) g.add(line([V(s * 0.14, 3.16, 1.77), V(s * 0.3, 2.6, 2.6), V(s * 0.48, 2.12, 3.6), V(s * 0.48, 2.3, 4.75)], 0.01, REIN));
  g.userData = { roll: roller(ws), trot: trot(hs), len: [-2.95, 5.5], half: 1.05, seats: [{ p: V(0, 2.467, 1.3), s: 0.306 }, ...spots], hands: [V(-0.14, 3.16, 1.77), V(0.14, 3.16, 1.77)] };
  return g;
}
// ---------------- a brewer's dray with barrels ----------------
export function makeDray({ coat = '#7a4a2a' } = {}) {
  const g = new THREE.Group(), w = sm('#6a4a2e', 0.85), t = sm('#a8341e', 0.6), W = { tyre: IRON, rim: t, spoke: t, cap: IRON };
  at(mesh(box(1.5, 0.1, 3.3), w), 0, 1.05, -0.5, g); for (const s of [-1, 1]) at(mesh(box(0.06, 0.28, 3.3), t), s * 0.785, 1.14, -0.5, g); at(mesh(box(1.5, 0.28, 0.06), t), 0, 1.24, -2.12, g);
  const bm = sm('#8a5c36', 0.8), hoop = sm('#2a2622', 0.5, { metal: 0.5 });
  for (const z of [-1.75, -1.05, -0.35]) for (const s of [-1, 1]) { const b = at(new THREE.Group(), s * 0.36, 1.105, z, g); const bg = new THREE.LatheGeometry([[0, 0], [0.24, 0], [0.31, 0.4], [0.24, 0.8], [0, 0.8]].map(p => new THREE.Vector2(...p)), 14); b.add(mesh(bg, bm)); for (const [y, r] of [[0.1, 0.272], [0.4, 0.318], [0.7, 0.272]]) at(mesh(cyl(r, r, 0.04, 14), hoop), 0, y, 0, b); }
  at(mesh(box(1.2, 0.245, 0.42), w), 0, 1.2235, 0.55, g); at(mesh(rbox(1.2, 0.05, 0.44, 0.02), LEATHER), 0, 1.374, 0.55, g); at(mesh(box(1.2, 0.045, 0.5), w), 0, 1.078, 1.4, g); at(mesh(box(0.7, 0.2, 0.9), w), 0, 0.89, 1.2, g);
  const ws = [wheel(0.46, 12, W, -0.7, 0.85, g), wheel(0.46, 12, W, 0.7, 0.85, g), wheel(0.6, 14, W, -0.9, -1.2, g), wheel(0.6, 14, W, 0.9, -1.2, g)];
  for (const [z, y, l] of [[0.85, 0.46, 1.34], [-1.2, 0.6, 1.72]]) { const a = cyl(0.035, 0.035, l, 8); a.rotateZ(Math.PI / 2); at(mesh(a, IRON), 0, y, z, g); }
  for (const s of [-1, 1]) g.add(rod(V(s * 0.46, 0.9, 1.7), V(s * 0.46, 1.2, 4.2), 0.032, w));
  const hs = hitch(g, 3.15, [0], [coat], 1.0);
  for (const s of [-1, 1]) g.add(line([V(s * 0.14, 1.8, 1.08), V(s * 0.2, 1.85, 2.2), V(s * 0.26, 2.05, 3.3), V(s * 0.18, 2.3, 4.4)], 0.01, REIN));
  g.userData = { roll: roller(ws), trot: trot(hs), len: [-2.2, 5.1], half: 0.98, seats: [{ p: V(0, 1.102, 0.62), s: 0.306 }], hands: [V(-0.14, 1.8, 1.08), V(0.14, 1.8, 1.08)] };
  return g;
}
