// Road vehicles of Paris in 1911 for the Mona Lisa Short: a horse-drawn fiacre, a two-horse omnibus and a motor taxi
// (after the red Renault cabs of the time, with their sloping bonnets). All face +z with the road at y = 0.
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

const hitch = (g, z, xs, coats, sc) => xs.map((x, i) => { const h = makeHorse({ coat: coats[i % coats.length], mane: i % 2 ? '#2a1a10' : '#14100c' }); h.scale.setScalar(sc); at(h, x, 0, z, g); return h; });
const trot = hs => (d, t, k = 1) => hs.forEach((h, i) => horsePose(h, { phase: d * 2.1 + i * 0.7, k, t: t + i * 0.6 }));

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
  const panel = txt(1024, 256, (c, w, h) => { c.fillStyle = body; c.fillRect(0, 0, w, h); c.strokeStyle = '#e8c868'; c.lineWidth = 5; c.strokeRect(14, 14, w - 28, h - 28); c.fillStyle = '#f0d078'; c.textAlign = 'center'; c.font = '700 92px Rubik'; c.letterSpacing = '6px'; c.fillText('LOUVRE – PASSY', w / 2, 118); c.font = '700 54px Rubik'; c.fillText('PLACE DE LA CONCORDE · TROCADÉRO', w / 2, 198, w - 80); });
  const ad = txt(1024, 150, (c, w, h) => { c.fillStyle = '#20386a'; c.fillRect(0, 0, w, h); c.fillStyle = '#f6eedc'; c.textAlign = 'center'; c.font = '800 104px "Playfair Display"'; c.letterSpacing = '8px'; c.fillText('CHOCOLAT DU MATIN', w / 2, 112, w - 50); });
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
  g.userData = { roll: roller(ws), trot: trot(hs), len: [-2.95, 5.5], half: 1.05, seats: [{ p: V(0, 2.467, 1.3), s: 0.306 }, spots[0], spots[3], spots[4]], hands: [V(-0.14, 3.16, 1.77), V(0.14, 3.16, 1.77)] };
  return g;
}

// ---------------- the motor taxi: closed cab behind, driver in the open, radiator behind a coal-scuttle bonnet ----------------
export function makeTaxi({ body = '#a8281c', trim = '#e0b030' } = {}) {
  const g = new THREE.Group(), b = sm(body, 0.35), k = sm('#1a1718', 0.4), y = sm(trim, 0.5), W = { tyre: RUBBER, rim: y, spoke: y, cap: BRASS };
  for (const s of [-1, 1]) at(mesh(box(0.08, 0.09, 3.3), IRON), s * 0.36, 0.5, 0.2, g);
  // the passenger cab
  at(mesh(rbox(1.34, 0.66, 1.42, 0.05), b), 0, 0.91, -0.78, g); at(mesh(box(1.38, 0.04, 1.46), k), 0, 1.262, -0.78, g);
  for (const s of [-1, 1]) { for (const z of [-1.44, -0.82, -0.12]) at(mesh(box(0.06, 0.66, 0.07), k), s * 0.635, 1.612, z, g); at(mesh(box(0.012, 0.64, 1.3), GLASS), s * 0.635, 1.61, -0.78, g); at(mesh(box(0.012, 0.4, 0.5), k), s * 0.678, 0.93, -0.47, g); at(mesh(box(0.03, 0.03, 0.12), BRASS), s * 0.69, 1.16, -0.32, g); }
  at(mesh(box(1.2, 0.66, 0.05), k), 0, 1.612, -1.46, g); for (const s of [-1, 1]) at(mesh(box(0.5, 0.66, 0.05), k), s * 0.35, 1.612, -0.09, g); at(mesh(rbox(1.44, 0.08, 1.6, 0.035), k), 0, 1.982, -0.78, g);
  at(mesh(rbox(1.1, 0.34, 0.4, 0.05), LEATHER), 0, 1.42, -1.2, g);
  // the driver's bench, floor, dashboard
  at(mesh(box(1.26, 0.07, 1.06), k), 0, 0.585, 0.47, g); at(mesh(rbox(1.16, 0.3, 0.44, 0.03), b), 0, 0.775, 0.17, g); at(mesh(rbox(1.18, 0.07, 0.46, 0.03), LEATHER), 0, 0.965, 0.18, g); at(mesh(rbox(1.14, 0.38, 0.08, 0.03), LEATHER), 0, 1.03, -0.015, g);
  at(mesh(rbox(1.16, 0.5, 0.06, 0.02), b), 0, 0.875, 1.0, g);
  // bonnet: high at the back, sloping to a low nose
  const pr = new THREE.Shape([[0, 0], [1.12, 0], [1.14, 0.14], [0.9, 0.34], [0.3, 0.56], [0, 0.6]].map(p => new THREE.Vector2(...p))), bn = new THREE.ExtrudeGeometry(pr, { depth: 0.68, bevelEnabled: true, bevelSize: 0.03, bevelThickness: 0.03, bevelSegments: 2 }); bn.rotateY(-Math.PI / 2); bn.translate(0.34, 0.55, 1.1); g.add(mesh(bn, b));
  at(mesh(rbox(0.86, 0.6, 0.075, 0.02), BRASS), 0, 0.93, 1.082, g); for (const s of [-1, 1]) for (let i = 0; i < 4; i++) at(mesh(box(0.012, 0.13, 0.04), k), s * 0.376, 0.72, 1.35 + i * 0.13, g);
  for (const s of [-1, 1]) { const h = cyl(0.1, 0.085, 0.14, 14); h.rotateX(Math.PI / 2); at(mesh(h, BRASS), s * 0.5, 0.88, 1.75, g); const f = cyl(0.083, 0.083, 0.012, 14); f.rotateX(Math.PI / 2); at(mesh(f, LAMPGLASS), s * 0.5, 0.88, 1.827, g); at(mesh(box(0.03, 0.2, 0.03), IRON), s * 0.5, 0.7, 1.75, g); lamp(g, s * 0.745, 1.42, 0.02, 0.85); }
  // steering wheel, mudguards, running boards, meter with its flag
  g.add(rod(V(-0.26, 0.75, 1.0), V(-0.26, 1.36, 0.72), 0.018, BRASS)); const sw = at(noClip(mesh(new THREE.TorusGeometry(0.17, 0.014, 6, 24), k)), -0.26, 1.37, 0.715, g); sw.rotation.x = Math.PI / 2 - 0.43 + Math.PI; const sp = at(noClip(mesh(box(0.32, 0.014, 0.022), BRASS)), -0.26, 1.367, 0.717, g); sp.rotation.x = 0.43;
  for (const s of [-1, 1]) { for (const [z, r] of [[1.45, 0.48], [-1.05, 0.52]]) { const m = new THREE.CylinderGeometry(r, r, 0.27, 14, 1, true, -1.25, 2.5); m.rotateZ(Math.PI / 2); m.rotateX(0); const mm = k.clone(); mm.side = THREE.DoubleSide; const o = at(mesh(m, mm), s * 0.72, 0.42, z, g); o.rotation.x = -Math.PI / 2; } at(mesh(box(0.26, 0.035, 1.5), k), s * 0.72, 0.4, 0.2, g); }
  at(mesh(rbox(0.13, 0.16, 0.12, 0.02), BRASS), 0.5, 1.09, 0.95, g); at(mesh(box(0.012, 0.14, 0.012), k), 0.5, 1.24, 0.95, g); at(mesh(box(0.13, 0.08, 0.012), sm('#efe4c8', 0.7)), 0.56, 1.3, 0.965, g);
  const ws = []; for (const s of [-1, 1]) { ws.push(wheel(0.41, 12, W, s * 0.72, 1.45, g)); ws.push(wheel(0.43, 12, W, s * 0.72, -1.05, g)); } for (const [z, q] of [[1.45, 0.41], [-1.05, 0.43]]) { const a = cyl(0.028, 0.028, 1.34, 8); a.rotateZ(Math.PI / 2); at(mesh(a, IRON), 0, q, z, g); }
  g.userData = { roll: roller(ws), trot: () => {}, len: [-1.75, 2.3], half: 0.88, seats: [{ p: V(-0.26, 0.62, 0.24), s: 0.38 }], hands: [V(-0.4, 1.4, 0.66), V(-0.12, 1.4, 0.66)] };
  return g;
}
