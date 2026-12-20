// Props for "The Great Maple Syrup Heist" (Quebec, 2011-2012): 205-litre steel drums (the reserve's syrup barrels are
// white painted steel drums of about 270 kg / 600 lb each), wooden pallets, a warehouse forklift, a box truck, a police
// cruiser, trees (snowy spruce, bare sugar maples), glass syrup bottles, a sap bucket, a siphon pump and hoses.
// Every part that touches another part meets it face to face from opposite sides or is offset by at least 5 mm, so no
// two surfaces ever share a plane facing the same way (no z-fighting flicker).
import { THREE, mat, mesh, box, cyl, at, V, mergeGeometries } from './engine.js';
export const sm = (c, rough = 0.8, extra = {}) => mat(c, { rough, flat: false, ...extra });
const G = (geo, x, y, z, rx = 0, ry = 0, rz = 0) => { const g = geo.clone(); if (rx) g.rotateX(rx); if (ry) g.rotateY(ry); if (rz) g.rotateZ(rz); g.translate(x, y, z); return g; };
const nonIdx = g => (g.index ? g.toNonIndexed() : g);
const merge = list => mergeGeometries(list.map(g => { const n = nonIdx(g); for (const k of Object.keys(n.attributes)) if (!['position', 'normal', 'uv', 'color'].includes(k)) n.deleteAttribute(k); if (!n.attributes.uv) n.setAttribute('uv', new THREE.Float32BufferAttribute(new Float32Array(n.attributes.position.count * 2), 2)); return n; }));
const paint = (g, hex) => { const c = new THREE.Color(hex), n = g.attributes.position.count, a = new Float32Array(n * 3); for (let i = 0; i < n; i++) { a[i * 3] = c.r; a[i * 3 + 1] = c.g; a[i * 3 + 2] = c.b; } g.setAttribute('color', new THREE.BufferAttribute(a, 3)); return g; };
const colored = list => merge(list.map(([g, c]) => paint(nonIdx(g), c)));

// ---------------- the drum ----------------
export const DR = { r: 0.29, h: 0.88, hoop: 0.302 };
// the instanced (crowd) drum: body with a top, two rolling hoops and the top chime
export function drumGeo(seg = 12) {
  const body = new THREE.CylinderGeometry(DR.r, DR.r, 0.865, seg, 1, false); body.translate(0, 0.4325, 0);
  const parts = [[body, '#ffffff']];
  for (const y of [0.29, 0.59]) { const h = new THREE.CylinderGeometry(DR.hoop, DR.hoop, 0.032, seg, 1, true); h.translate(0, y, 0); parts.push([h, '#e4e4e4']); }
  const chime = new THREE.CylinderGeometry(0.296, 0.296, 0.03, seg, 1, true); chime.translate(0, 0.865, 0); parts.push([chime, '#dcdcdc']);   // the rolled rim stands 15 mm above the lid
  return colored(parts);
}
export const DRUM_WHITE = '#e9e7e1';
// a hero drum with bungs, a lid that can come off (userData.lid) and an interior with a liquid level (userData.liquid)
export function makeDrum({ color = DRUM_WHITE, open = false } = {}) {
  const g = new THREE.Group(), m = sm(color, 0.5, { metal: 0.25 }), m2 = sm('#d8d6d0', 0.45, { metal: 0.3 });
  const body = new THREE.CylinderGeometry(DR.r, DR.r, 0.865, 18, 1, true); at(mesh(body, m), 0, 0.4325, 0, g);
  at(mesh(new THREE.CircleGeometry(DR.r, 18).rotateX(Math.PI / 2), m), 0, 0.001, 0, g);   // bottom (faces down)
  const inner = mesh(new THREE.CylinderGeometry(DR.r - 0.008, DR.r - 0.008, 0.85, 18, 1, true), sm('#6a6660', 0.7, { metal: 0.4 })); inner.material = inner.material.clone(); inner.material.side = THREE.BackSide; at(inner, 0, 0.44, 0, g);
  for (const y of [0.29, 0.59]) at(mesh(new THREE.TorusGeometry(0.296, 0.012, 5, 22).rotateX(Math.PI / 2), m2), 0, y, 0, g);
  at(mesh(new THREE.TorusGeometry(0.288, 0.011, 5, 22).rotateX(Math.PI / 2), m2), 0, 0.872, 0, g);   // chime
  const lid = new THREE.Group(); at(lid, 0, 0.862, 0, g);
  at(mesh(new THREE.CylinderGeometry(0.284, 0.284, 0.006, 18), m), 0, 0, 0, lid);
  for (const [x, z, r] of [[0.17, 0.05, 0.034], [-0.19, -0.02, 0.022]]) at(mesh(new THREE.CylinderGeometry(r, r, 0.016, 10), sm('#b8b4ac', 0.4, { metal: 0.6 })), x, 0.011, z, lid);
  // liquid inside (shown when the lid is off): a disc whose height is set by userData.level (0..1)
  const liquid = at(mesh(new THREE.CircleGeometry(DR.r - 0.012, 18).rotateX(-Math.PI / 2), sm('#7a4a1a', 0.08)), 0, 0.7, 0, g); liquid.visible = open;
  g.userData = { lid, liquid, setLevel: (k, col) => { liquid.position.y = 0.03 + 0.8 * k; if (col) liquid.material.color.set(col); } };
  lid.visible = !open;
  return g;
}
// ---------------- the pallet (1.2 m square, 0.14 m tall) ----------------
export const PAL_H = 0.14, TIER = PAL_H + DR.h;
export function palletGeo() {
  const parts = [];
  for (let k = -2; k <= 2; k++) parts.push([G(box(1.2, 0.022, 0.15), 0, 0.129, k * 0.2625), k % 2 ? '#a88a60' : '#b49468']);
  for (const x of [-0.55, 0, 0.55]) parts.push([G(box(0.1, 0.1, 1.2), x, 0.068, 0), '#8a6e4a']);
  for (const z of [-0.5, 0, 0.5]) parts.push([G(box(1.2, 0.018, 0.15), 0, 0.009, z), '#9a7c54']);
  return colored(parts);
}
// ---------------- the forklift: forward is +z; userData.set(lift) raises the carriage (fork height above the floor) ----------------
export function makeForklift() {
  const g = new THREE.Group(), Y = sm('#e2a81e', 0.55), K = sm('#1c1c1e', 0.6), Gm = sm('#3a3a3c', 0.5, { metal: 0.5 }), T = sm('#141414', 0.9);
  // chassis: front of the body at z = 0.55, counterweight at the back
  at(mesh(box(1.12, 0.62, 1.7), Y), 0, 0.53, -0.3, g);
  at(mesh(box(1.16, 0.55, 0.5), Gm), 0, 0.62, -1.38, g);              // counterweight
  at(mesh(box(1.0, 0.1, 0.9), K), 0, 0.89, -0.1, g);                   // floor plate / cowl
  at(mesh(box(0.4, 0.3, 0.4), K), 0, 1.09, -0.4, g); at(mesh(box(0.5, 0.12, 0.46), K), 0, 1.3, -0.4, g); at(mesh(box(0.5, 0.5, 0.1), K), 0, 1.6, -0.68, g);   // seat (cushion top 1.36) on a pedestal, backrest
  const col = at(mesh(box(0.08, 0.76, 0.08), K), 0, 1.32, 0.2, g); col.rotation.x = -0.25; const sw = at(mesh(new THREE.TorusGeometry(0.15, 0.018, 5, 14), K), 0, 1.7, 0.12, g); sw.rotation.x = -1.1; g.userData_wheel = V(0, 1.7, 0.12);
  // overhead guard
  for (const x of [-0.5, 0.5]) for (const z of [0.4, -0.95]) at(mesh(box(0.06, 1.95, 0.06), K), x, 1.825, z, g);
  at(mesh(box(1.06, 0.05, 1.41), K), 0, 2.825, -0.275, g);
  for (let k = 0; k < 4; k++) at(mesh(box(0.98, 0.03, 0.05), K), 0, 2.865, 0.25 - k * 0.35, g);
  // wheels
  for (const [x, z, r] of [[-0.48, 0.32, 0.32], [0.48, 0.32, 0.32], [-0.46, -1.15, 0.27], [0.46, -1.15, 0.27]]) { const w = at(mesh(new THREE.CylinderGeometry(r, r, 0.24, 14).rotateZ(Math.PI / 2), T), x, r, z, g); at(mesh(new THREE.CylinderGeometry(r * 0.55, r * 0.55, 0.25, 10).rotateZ(Math.PI / 2), Gm), x, r, z, g); }
  // mast: outer rails fixed to the chassis front, inner rails and the carriage ride up
  const mast = at(new THREE.Group(), 0, 0, 0.7, g);
  for (const x of [-0.36, 0.36]) at(mesh(box(0.08, 2.1, 0.12), Gm), x, 1.11, 0, mast);
  at(mesh(box(0.84, 0.08, 0.1), Gm), 0, 2.13, 0, mast); at(mesh(box(0.84, 0.08, 0.1), Gm), 0, 0.12, 0, mast);
  const inner = at(new THREE.Group(), 0, 0, 0, mast);
  for (const x of [-0.27, 0.27]) at(mesh(box(0.07, 2.1, 0.08), sm('#4a4a4c', 0.5, { metal: 0.5 })), x, 1.13, 0.1, inner);
  at(mesh(box(0.62, 0.07, 0.07), sm('#4a4a4c', 0.5, { metal: 0.5 })), 0, 2.15, 0.1, inner);
  const car = at(new THREE.Group(), 0, 0, 0.2, mast);
  at(mesh(box(0.98, 0.5, 0.06), K), 0, 0.3, 0, car);                       // carriage plate
  for (let k = 0; k < 4; k++) at(mesh(box(0.04, 0.6, 0.03), K), -0.36 + k * 0.24, 0.85, 0.0, car);   // load backrest
  for (const x of [-0.32, 0.32]) { at(mesh(box(0.12, 0.05, 1.1), Gm), x, 0.025, 0.58, car); at(mesh(box(0.11, 0.5, 0.05), Gm), x, 0.27, 0.06, car); }
  g.userData = { wheel: g.userData_wheel, mast, inner, car, tipZ: 0.7 + 0.2 + 1.13, set: lift => { car.position.y = lift; inner.position.y = Math.max(0, lift - 1.25); } };
  // fork top at car.y + 0.05; a pallet carried on the forks sits with its base at fork top
  g.userData.forkTop = () => car.position.y + 0.05;
  g.userData.loadAt = V(0, 0, 0.7 + 0.2 + 0.70);   // pallet centre on the forks (its back edge 1.5 cm clear of the fork shanks), local
  g.userData.palBase = () => car.position.y + 0.05 - 0.115;   // tine tops 3 mm under the pallet's top deck   // the forks ride in the pallet's pockets (between its top and bottom boards)
  return g;
}
// ---------------- a box truck (cube van), forward +z; the rear roll-up door can be open (userData.door 0..1) ----------------
export function makeBoxTruck({ cab = '#e8e8e6', boxC = '#e2e0da', stripe = null } = {}) {
  const g = new THREE.Group(), C = sm(cab, 0.4, { metal: 0.3 }), B = sm(boxC, 0.6), K = sm('#1a1a1c', 0.6), T = sm('#121212', 0.9), Gl = sm('#1e2a34', 0.15, { metal: 0.3 }), R = sm('#8a8a8a', 0.35, { metal: 0.7 });
  // cab (front at z = 4.4)
  at(mesh(box(2.3, 1.05, 1.7), C), 0, 1.0, 3.5, g);                        // lower cab
  at(mesh(box(2.2, 0.95, 1.3), C), 0, 2.0, 3.25, g);                        // upper cab
  at(mesh(box(2.21, 0.6, 0.02), Gl), 0, 2.08, 3.905, g);                   // windscreen (in front of the cab face by 5 mm)
  for (const s of [-1, 1]) at(mesh(box(0.02, 0.5, 0.75), Gl), s * 1.106, 2.1, 3.35, g);
  at(mesh(box(2.0, 0.42, 0.08), K), 0, 0.85, 4.38, g);                      // grille
  for (const s of [-1, 1]) at(mesh(box(0.34, 0.16, 0.04), sm('#fff8e0', 0.2, { emissive: '#fff4d8', ei: 0.4 })), s * 0.82, 1.15, 4.37, g);
  at(mesh(box(2.4, 0.22, 0.2), K), 0, 0.5, 4.38, g);                        // bumper
  for (const s of [-1, 1]) at(mesh(box(0.06, 0.3, 0.18), K), s * 1.25, 2.1, 3.7, g);   // mirrors
  // chassis
  at(mesh(box(1.0, 0.25, 7.6), K), 0, 0.7, -0.3, g);
  // the box: floor at y 1.15, 6.0 m long (z -3.6 .. 2.4), open at the back
  const BX = at(new THREE.Group(), 0, 0, 0, g);
  at(mesh(box(2.44, 0.1, 6.0), K), 0, 1.1, -0.6, BX);                       // floor
    for (const s of [-1, 1]) { at(mesh(box(0.04, 2.5, 6.0), B), s * 1.2, 2.4, -0.6, BX); }
  at(mesh(box(2.44, 0.04, 6.0), B), 0, 3.67, -0.6, BX); at(mesh(box(2.36, 2.5, 0.04), B), 0, 2.4, 2.38, BX);
  at(mesh(box(2.34, 0.02, 5.9), sm('#7a6a54', 0.85)), 0, 1.16, -0.6, BX);    // plank deck on top of the floor
  // rear frame and the roll-up door (rolls up into the roof)
  for (const s of [-1, 1]) at(mesh(box(0.1, 2.56, 0.1), R), s * 1.18, 2.4, -3.62, BX);
  at(mesh(box(2.43, 0.11, 0.09), R), 0, 3.62, -3.62, BX);   // header: inset 5 mm from the posts' faces
  const door = at(mesh(box(2.24, 2.4, 0.03), sm('#d8d6d0', 0.55)), 0, 2.4, -3.585, BX);
  if (stripe) for (const s of [-1, 1]) at(mesh(box(0.01, 0.25, 5.8), sm(stripe, 0.6)), s * 1.23, 1.6, -0.6, BX);
  at(mesh(box(2.4, 0.15, 0.25), K), 0, 0.9, -3.75, g);                      // rear bumper / step
  for (const s of [-1, 1]) at(mesh(box(0.2, 0.12, 0.03), sm('#c01818', 0.3, { emissive: '#ff2010', ei: 0.4 })), s * 1.05, 1.0, -3.89, g);
  // wheels: front single, rear dual
  const wheels = [];
  for (const [x, z] of [[-1.006, 3.3], [1.006, 3.3], [-0.92, -1.9], [0.92, -1.9]]) { const w = at(new THREE.Group(), x, 0.48, z, g); at(mesh(new THREE.CylinderGeometry(0.48, 0.48, x * x > 0.9 ? 0.3 : 0.58, 16).rotateZ(Math.PI / 2), T), 0, 0, 0, w); at(mesh(new THREE.CylinderGeometry(0.24, 0.24, x * x > 0.9 ? 0.31 : 0.59, 10).rotateZ(Math.PI / 2), R), 0, 0, 0, w); wheels.push(w); }
  g.userData = { wheels, door, bedY: 1.17, rearZ: -3.6, setDoor: k => { door.scale.y = 1 - 0.95 * k; door.position.y = 3.6 - 1.2 * door.scale.y; door.visible = k < 0.99; } };
  return g;
}
// ---------------- a police cruiser (generic: white with a blue band, light bar), forward +z ----------------
export function makeCruiser() {
  const g = new THREE.Group(), W = sm('#f2f2f0', 0.35, { metal: 0.2 }), K = sm('#16161a', 0.6), T = sm('#121212', 0.9), Gl = sm('#1a2430', 0.12, { metal: 0.3 });
  const side = (() => { const c = document.createElement('canvas'); c.width = 512; c.height = 64; const x = c.getContext('2d'); x.fillStyle = '#f2f2f0'; x.fillRect(0, 0, 512, 64); x.fillStyle = '#1e3a7a'; x.fillRect(0, 22, 512, 22); x.fillStyle = '#f2f2f0'; x.font = '700 18px Rubik'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText('POLICE', 256, 33); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return new THREE.MeshStandardMaterial({ map: t, roughness: 0.35, metalness: 0.2 }); })();
  const sideR = side.clone(); sideR.map = side.map.clone(); sideR.map.wrapS = THREE.RepeatWrapping; sideR.map.repeat.x = -1; sideR.map.needsUpdate = true;
  at(new THREE.Mesh(box(1.86, 0.62, 4.9), [sideR, side, W, K, W, W]), 0, 0.68, 0, g).castShadow = true;   // body: the band and lettering on the flanks
  at(mesh(box(1.66, 0.5, 2.3), W), 0, 1.24, -0.2, g);                       // cabin
  at(mesh(box(1.62, 0.4, 0.02), Gl), 0, 1.25, 0.955, g); at(mesh(box(1.62, 0.36, 0.02), Gl), 0, 1.25, -1.355, g);
  for (const s of [-1, 1]) at(mesh(box(0.02, 0.36, 2.0), Gl), s * 0.835, 1.27, -0.2, g);
  at(mesh(box(1.7, 0.18, 0.12), K), 0, 0.5, 2.48, g); at(mesh(box(1.7, 0.18, 0.12), K), 0, 0.5, -2.48, g);
  for (const s of [-1, 1]) at(mesh(box(0.36, 0.12, 0.03), sm('#fff8e0', 0.2, { emissive: '#fff4d8', ei: 0.6 })), s * 0.62, 0.82, 2.456, g);
  // light bar: two halves that flash (userData.flash(t))
  at(mesh(box(1.2, 0.06, 0.3), K), 0, 1.52, -0.1, g);
  const red = at(mesh(box(0.56, 0.1, 0.26), new THREE.MeshStandardMaterial({ color: '#8a1010', emissive: '#ff1a1a', emissiveIntensity: 0 })), -0.3, 1.6, -0.1, g);
  const blue = at(mesh(box(0.56, 0.1, 0.26), new THREE.MeshStandardMaterial({ color: '#10208a', emissive: '#2a4aff', emissiveIntensity: 0 })), 0.3, 1.6, -0.1, g);
  for (const [x, z] of [[-0.86, 1.55], [0.86, 1.55], [-0.86, -1.5], [0.86, -1.5]]) at(mesh(new THREE.CylinderGeometry(0.34, 0.34, 0.24, 14).rotateZ(Math.PI / 2), T), x, 0.34, z, g);
  g.userData = { flash: t => { const a = (Math.sin(t * 14) > 0) ? 1 : 0; red.material.emissiveIntensity = 3.5 * a; blue.material.emissiveIntensity = 3.5 * (1 - a); return a; } };
  return g;
}
// ---------------- trees ----------------
// snowy spruce: trunk and three tiers; vertex colours fade from dark green to snow-dusted tips
export function spruceGeo() {
  const parts = [[G(cyl(0.12, 0.16, 1.4, 5), 0, 0.7, 0), '#4a3a2c']];
  const tiers = [[1.7, 1.0, 2.2], [1.3, 2.1, 2.0], [0.85, 3.1, 1.8]];
  for (const [r, y, h] of tiers) { const c = new THREE.ConeGeometry(r, h, 7, 1); c.translate(0, y + h / 2, 0); const n = nonIdx(c); const p = n.attributes.position, a = new Float32Array(p.count * 3);
    for (let i = 0; i < p.count; i++) { const k = (p.getY(i) - y) / h; const cc = new THREE.Color('#1e3a2a').lerp(new THREE.Color('#e8eef2'), k > 0.6 ? 0.85 : k > 0.2 ? 0.25 : 0.05); a[i * 3] = cc.r; a[i * 3 + 1] = cc.g; a[i * 3 + 2] = cc.b; }
    n.setAttribute('color', new THREE.BufferAttribute(a, 3)); parts.push([n, null]); }
  return merge(parts.map(([g, c]) => (c ? paint(nonIdx(g), c) : g)));
}
// a bare sugar maple: trunk forking into limbs and twigs (winter)
export function mapleGeo(seed = 1) {
  const parts = []; let s = seed; const r = () => { s = (s * 16807) % 2147483647; return s / 2147483647; };
  const limb = (x, y, z, len, rad, ax, az, depth) => { const c = cyl(rad * 0.6, rad, len, 5); c.translate(0, len / 2, 0); c.rotateX(ax); c.rotateZ(az); c.translate(x, y, z);
    parts.push([c, depth ? '#6a6058' : '#5a5048']); if (depth >= 2) return; const tip = V(0, len, 0).applyEuler(new THREE.Euler(ax, 0, az)).add(V(x, y, z));
    for (let k = 0; k < 3; k++) limb(tip.x, tip.y, tip.z, len * 0.62, rad * 0.55, ax + (r() - 0.5) * 1.3, az + (r() - 0.5) * 1.3, depth + 1); };
  parts.push([G(cyl(0.2, 0.26, 3.2, 6), 0, 1.6, 0), '#5a5048']);
  for (let k = 0; k < 4; k++) { const a = k * 1.7 + r(); limb(0, 3.0, 0, 2.4, 0.15, Math.sin(a) * 0.6, Math.cos(a) * 0.6, 0); }
  return colored(parts);
}
// leafy crown blobs for the same maple (summer); scaled 0..1 for the time-lapse
export function crownGeo() { const parts = []; for (const [x, y, z, r] of [[0, 6.2, 0, 2.6], [1.6, 5.4, 0.6, 1.9], [-1.5, 5.6, -0.5, 2.0], [0.4, 5.0, -1.6, 1.8], [-0.4, 5.2, 1.6, 1.8]]) parts.push([G(new THREE.IcosahedronGeometry(r, 0), x, y, z), '#ffffff']); return colored(parts); }
// ---------------- small props ----------------
export function makeBottle(fill = '#8a4a14') {   // a 540 ml glass syrup bottle: amber syrup, a white cap and a label
  const g = new THREE.Group(); const prof = [[0, 0], [0.034, 0], [0.036, 0.006], [0.036, 0.13], [0.03, 0.155], [0.014, 0.18], [0.013, 0.2], [0, 0.2]].map(([x, y]) => new THREE.Vector2(x, y));
  at(mesh(new THREE.LatheGeometry(prof, 16), sm(fill, 0.08, { emissive: '#3a1404', ei: 0.35 })), 0, 0, 0, g);
  at(mesh(new THREE.CylinderGeometry(0.0145, 0.0145, 0.022, 12), sm('#f0ece4', 0.5)), 0, 0.207, 0, g);
  at(mesh(new THREE.CylinderGeometry(0.0375, 0.0375, 0.06, 16, 1, true), sm('#e8dcc0', 0.7)), 0, 0.075, 0, g);   // label wraps 1.5 mm proud of the glass
  return g;
}
export function makeSapBucket() {   // a galvanised sap bucket with a peaked lid on a spile
  const g = new THREE.Group(), m = sm('#a8acb0', 0.35, { metal: 0.8 });
  at(mesh(new THREE.CylinderGeometry(0.15, 0.12, 0.3, 12, 1, true), m), 0, -0.15, 0.17, g);
  at(mesh(new THREE.CircleGeometry(0.12, 12).rotateX(Math.PI / 2), m), 0, -0.299, 0.17, g);
  const lid = at(mesh(new THREE.ConeGeometry(0.19, 0.1, 4, 1).rotateY(Math.PI / 4), m), 0, 0.06, 0.17, g); lid.scale.z = 1.1;
  at(mesh(new THREE.CylinderGeometry(0.008, 0.008, 0.14, 6).rotateX(Math.PI / 2), m), 0, 0.0, 0.07, g);
  return g;
}
export function makeClipboard() { const g = new THREE.Group(); at(mesh(box(0.23, 0.32, 0.012), sm('#8a6a44', 0.7)), 0, 0, 0, g); at(mesh(box(0.2, 0.26, 0.004), sm('#f4f2ea', 0.9)), 0, -0.015, 0.008, g); at(mesh(box(0.1, 0.03, 0.02), sm('#b8b8b8', 0.3, { metal: 0.8 })), 0, 0.142, 0.012, g); return g; }
export function makeFlashlight() { const g = new THREE.Group(); at(mesh(new THREE.CylinderGeometry(0.022, 0.022, 0.2, 10).rotateX(Math.PI / 2), sm('#1a1a1c', 0.5)), 0, 0, 0, g); at(mesh(new THREE.CylinderGeometry(0.034, 0.024, 0.05, 12).rotateX(Math.PI / 2), sm('#1a1a1c', 0.5)), 0, 0, 0.12, g); at(mesh(new THREE.CircleGeometry(0.03, 12), sm('#fffbe8', 0.2, { emissive: '#fff8e0', ei: 2.5 })), 0, 0, 0.149, g); return g; }
// a hose as a tube through points (rebuilt per frame by the scene)
export function tube(points, r, m, seg = 24) { return new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(points), seg, r, 6), m); }
