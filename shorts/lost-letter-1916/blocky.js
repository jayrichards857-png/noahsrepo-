// Blocky (R6-style) characters: box head with a painted-on face, box torso, one-piece arms and legs.
// Root sits at the feet and faces +z. Left side of the character is +x.
import { THREE, mat, mesh, rbox, box, cyl, at, shade, rng, mergeGeometries, V } from './engine.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
const RoundedBox = (w, h, d) => new RoundedBoxGeometry(w, h, d, 1, Math.min(w, h, d) * 0.22);

const sm = (c, rough = 0.75, extra = {}) => mat(c, { rough, flat: false, ...extra });
const HIP = 0.74, SHOULDER_Y = 0.6, NECK_Y = 0.64;

function hatGeoms(kind) {
  const g = [];
  if (kind === 'slouch') {
    // flat brim on the right, the left side pinned up against the crown
    const brim = new THREE.Shape(), up = new THREE.Shape(), cut = 0.3, rx = 0.47, rz = 0.43;
    const pts = [];
    for (let i = 0; i <= 48; i++) { const a = (i / 48) * Math.PI * 2; pts.push([Math.cos(a) * rx, Math.sin(a) * rz]); }
    const left = pts.filter(p => p[0] <= cut), right = pts.filter(p => p[0] >= cut);
    const zc = rz * Math.sqrt(1 - (cut / rx) ** 2);
    brim.moveTo(cut, -zc); brim.lineTo(cut, zc);
    left.filter(p => p[1] > 0).sort((a, b) => b[0] - a[0]).forEach(p => brim.lineTo(p[0], p[1]));
    left.filter(p => p[1] <= 0).sort((a, b) => a[0] - b[0]).forEach(p => brim.lineTo(p[0], p[1]));
    brim.closePath();
    up.moveTo(0, -zc); right.sort((a, b) => a[1] - b[1]).forEach(p => up.lineTo(p[0] - cut, p[1])); up.lineTo(0, zc); up.closePath();
    g.push(['brim', brim, cut, zc], ['up', up, cut, zc]);
  }
  return g;
}

export function makeBlocky(o = {}) {
  const { skin = '#f1caa6', shirt = '#161616', sleeves = 'short', pants = '#2f3d57', shoes = '#ececec', hair = 'short', hairColor = '#3a2a1e',
    hat = null, hatColor = '#6e5a44', bandColor = '#3b2f25', mustache = false, browColor = null, seed = 1, eyeScale = 1,
    tunic = false, belt = '#5b3a22', buckle = '#b8963c', buttons = '#b8963c', pouches = null, visor = '#121212', braces = null, suit = null, tie = null, sam = false, puttees = null, vest = null, collar = null, headset = false, hivis = null, scarf = null, jacket = null, uniform = null, glasses = false, beard = null, soulPatch = false, chains = null, gloves = null, beanie = null, lanyard = null, hairLen = 1, wrinkles = 0, pendant = null, hoodie = null, trim = null, parka = null, ruff = '#d9cdb6', goggles = null, swimcap = null, highlight = null } = o;
  const r = rng(seed);
  const HB = ['boater', 'cartwheel', 'bowler', 'tophat', 'kepi'].includes(o.hat) || (o.hat && o.hair === 'bun');   // round-crowned hats sit on top of the hair, which is pressed flat under them
  const M = { skin: sm(skin, 0.6), shirt: sm(shirt, 0.85), pants: sm(pants, 0.88), shoes: sm(shoes, 0.55), hair: sm(hairColor, 0.8),
    eye: sm('#121212', 0.85), white: mat('#ffffff', { rough: 0.2, flat: false, emissive: '#ffffff', ei: 0.4 }), mouth: sm('#4a1a1a', 0.6),
    brow: sm(browColor || shade(hairColor, -0.04), 0.7), nose: sm(shade(skin, -0.05), 0.6) };
  const root = new THREE.Group();
  const body = at(new THREE.Group(), 0, HIP, 0, root);
  const P = { root, body, arms: [], legs: [], o, hands: [] };

  // ---- legs ----
  for (const s of [-1, 1]) {
    const hip = at(new THREE.Group(), 0.14 * s, HIP, 0, root);
    at(mesh(o.trunk ? rbox(0.225, 0.45, 0.235, 0.045) : rbox(0.27, 0.45, 0.28, 0.045), M.pants), 0, -0.2, 0, hip); // thigh (runs past the knee to fill the corner when bent)
    const knee = at(new THREE.Group(), 0, -0.31, 0, hip);
    if (o.trunk) { // 1570s: trunk hose, stuffed out from waist to mid-thigh, with strips (panes) of a second cloth over them
      const K = o.trunkK || 1, rx = 0.158 * K, ry = 0.155 * (0.6 + 0.4 * K), rz = 0.176 * K, y0 = -0.085 - 0.05 * (K - 1), x0 = 0.012 * s + 0.05 * s * (K - 1);
      at(mesh(new THREE.SphereGeometry(1, 16, 10), sm(o.trunk, 0.8)), x0, y0, 0, hip).scale.set(rx, ry, rz);
      if (o.pane) { const gs = [], n = o.paneN || 9; for (let i = 0; i < n; i++) gs.push(new THREE.SphereGeometry(1, 2, 10, i * 2 * Math.PI / n, 2 * Math.PI / n * 0.5, 0.3, 2.5)); at(mesh(mergeGeometries(gs), sm(o.pane, 0.75), { cast: false }), x0, y0, 0, hip).scale.set(rx + 0.009, ry + 0.007, rz + 0.009); }
      at(mesh(rbox(0.208, 0.36, 0.218, 0.045), M.pants), 0, -0.165, 0, knee); if (o.garter) at(mesh(rbox(0.226, 0.035, 0.236, 0.012), sm(o.garter, 0.7), { cast: false }), 0, -0.03, 0, knee);
    } else if (o.stock) { // 1640s: baggy knee breeches gathered over thin woollen stockings
      at(mesh(rbox(0.292, 0.3, 0.302, 0.06), M.pants), 0, -0.2, 0, hip);
      at(mesh(rbox(0.215, 0.36, 0.225, 0.045), sm(o.stock, 0.92)), 0, -0.17, 0, knee);
      at(mesh(rbox(0.232, 0.04, 0.242, 0.012), sm(o.garter || shade(pants, -0.08), 0.8), { cast: false }), 0, -0.135, 0, knee);
    } else if (o.boots) { // riding boots with a wide folded top
      const bm = sm(o.boots, 0.6); at(mesh(rbox(0.225, 0.36, 0.235, 0.04), bm), 0, -0.17, 0, knee); at(mesh(rbox(0.305, 0.1, 0.315, 0.035), sm(shade(o.boots, 0.05), 0.65)), 0, -0.125, 0, knee);
    } else at(mesh(rbox(0.268, 0.33, 0.278, 0.045), M.pants), 0, -0.155, 0, knee);
    if (puttees) at(mesh(rbox(0.278, 0.24, 0.288, 0.045), sm(puttees, 0.9)), 0, -0.16, 0, knee);
    at(mesh(rbox(o.stock || o.boots || o.trunk ? 0.25 : 0.285, 0.13, 0.33, 0.045), o.boots ? sm(o.boots, 0.6) : M.shoes), 0, -0.365, 0.025, knee);
    if (o.stock) at(mesh(rbox(0.15, 0.022, 0.05, 0.008), sm(o.latchet || '#3a3028', 0.7), { cast: false }), 0, -0.302, 0.1, knee);
    if (o.winin) for (let i = 0; i < 4; i++) for (const q of [-1, 1]) { const w = at(mesh(rbox(0.284, 0.022, 0.29, 0.008), sm(o.winin, 0.9), { cast: false }), 0, -0.05 - i * 0.075, 0, knee); w.rotation.z = q * 0.2; }
    P.legs.push({ hip, knee, s });
  }
  if (o.armband) at(mesh(rbox(0.232, 0.055, 0.272, 0.012), sm(o.armband, 0.8), { cast: false }), 0, 0, 0, root).name = 'armband';
  if (o.skirt) { // a long skirt over the legs, for standing figures
    const sk = new THREE.CylinderGeometry(0.33, 0.4, HIP - 0.06, 8); sk.scale(1, 1, 0.75);
    P.skirt = at(mesh(sk, sm(o.skirt, 0.9)), 0, (HIP - 0.06) / 2 + 0.06, 0, root);   // hidden while seated (the legs, in the skirt's colour, show instead)
  }
  if (o.gown) { // a full woollen skirt to the ankle, with a linen apron over the front (standing or gently walking figures)
    const G = new THREE.Group(); root.add(G); const sk = o.slim ? new THREE.CylinderGeometry(0.288, 0.352, 0.7, 16) : new THREE.CylinderGeometry(0.3, o.wide || 0.47, 0.7, 20); sk.scale(1, 1, o.slim ? 0.9 : 0.82); at(mesh(sk, sm(o.gown, 0.92)), 0, 0.42, 0, G);
    const hem = o.slim ? new THREE.CylinderGeometry(0.352, 0.36, 0.05, 16) : new THREE.CylinderGeometry((o.wide || 0.47) - 0.008, (o.wide || 0.47) + 0.006, 0.05, 20); hem.scale(1, 1, o.slim ? 0.9 : 0.82); at(mesh(hem, sm(shade(o.gown, -0.06), 0.92), { cast: false }), 0, 0.09, 0, G);
    if (o.lapron) { const a = new THREE.CylinderGeometry(0.318, 0.468, 0.6, 7, 1, true, -0.62, 1.24); a.scale(1, 1, 0.84); const am = sm(o.lapron, 0.95).clone(); am.side = THREE.DoubleSide; at(mesh(a, am), 0, 0.47, 0.006, G); }
    const wd = o.wide || 0.47, fr = o.slim ? [0.288, 0.352, 0.9] : [0.3, wd, 0.82], front = (hw, off, c, rough) => { const a = new THREE.CylinderGeometry(fr[0] + off, fr[1] + off, 0.68, 5, 1, true, -hw, hw * 2); a.scale(1, 1, fr[2]); const am = sm(c, rough).clone(); am.side = THREE.DoubleSide; at(mesh(a, am, { cast: false }), 0, 0.42, 0, G); };
    if (o.forepart) { front(0.36, 0.008, o.forepart, 0.6); for (const q of [-1, 1]) { const b = at(mesh(rbox(0.035, 0.72, 0.02, 0.008), sm(o.fguard || '#c9a24a', 0.45), { cast: false }), 0, 0, 0, G), x0 = Math.sin(0.36) * fr[0], x1 = Math.sin(0.36) * wd, z0 = Math.cos(0.36) * fr[0] * 0.82, z1 = Math.cos(0.36) * wd * 0.82; b.position.set(q * (x0 + x1) / 2, 0.42, (z0 + z1) / 2 + 0.012); b.rotation.set(-Math.atan2(z1 - z0, 0.7), 0, q * Math.atan2(x1 - x0, 0.7), 'XYZ'); b.rotation.y = q * 0.3; } }
    if (o.gbtn) for (let i = 0; i < 9; i++) { const v = i / 9, rr = (fr[0] + (fr[1] - fr[0]) * v) * fr[2]; at(mesh(new THREE.SphereGeometry(0.016, 8, 6), sm(o.gbtn, 0.35), { cast: false }), 0, 0.75 - v * 0.7, rr + 0.004, G); }
    if (o.clavi) for (const q of [-1, 1]) { const x0 = q * 0.13, w0 = 0.05, a = new THREE.CylinderGeometry(fr[0] + 0.006, fr[1] + 0.006, 0.68, 3, 1, true, q * 0.42 - 0.085, 0.17); a.scale(1, 1, fr[2]); void x0; void w0; at(mesh(a, sm(o.clavi, 0.8), { cast: false }), 0, 0.42, 0, G); }
    if (o.planeta) { const c = new THREE.CylinderGeometry(0.345, 0.47, 0.4, 22, 1, true); c.scale(1, 1, 0.84); const cm = sm(o.planeta, 0.82).clone(); cm.side = THREE.DoubleSide; at(mesh(c, cm), 0, 0.58, 0, G); { const cp = new THREE.CircleGeometry(0.343, 22).rotateX(-Math.PI / 2); cp.scale(1, 1, 0.84); at(mesh(cp, sm(o.planeta, 0.82)), 0, 0.776, 0, G); } const h = new THREE.CylinderGeometry(0.4655, 0.473, 0.035, 22, 1, true); h.scale(1, 1, 0.845); const hm = sm(o.orph || shade(o.planeta, 0.1), 0.6).clone(); hm.side = THREE.DoubleSide; at(mesh(h, hm, { cast: false }), 0, 0.392, 0, G); if (o.pall) for (const q of [1, -1]) { const b = at(mesh(rbox(0.075, 0.33, 0.02, 0.008), sm('#f8f4ea', 0.9), { cast: false }), 0, 0.605, q * 0.35, G); b.rotation.x = -q * 0.26; const k = at(mesh(rbox(0.045, 0.014, 0.012, 0.004), sm('#1c1816', 0.8), { cast: false }), 0, 0.52, q * 0.386, G); const k2 = at(mesh(rbox(0.014, 0.05, 0.012, 0.004), sm('#1c1816', 0.8), { cast: false }), 0, 0.52, q * 0.386, G); k.rotation.x = k2.rotation.x = -q * 0.22; } }
    P.skirt = G;
  }
  // ---- torso ----
  const torsoM = suit ? sm(suit, 0.8) : M.shirt;
  at(mesh(rbox(0.56, 0.64, 0.3, 0.055), torsoM), 0, 0.32, 0, body);
  const detail = (w, h, d, c, x, y, z, rough = 0.8) => at(mesh(rbox(w, h, d, Math.min(w, h, d) * 0.45), typeof c === 'string' ? sm(c, rough) : c, { cast: false }), x, y, z, body);
  if (tunic) {
    const pk = shade(shirt, -0.05);
    for (const s of [-1, 1]) { detail(0.14, 0.12, 0.03, pk, 0.135 * s, 0.47, 0.152); detail(0.15, 0.13, 0.03, pk, 0.14 * s, 0.13, 0.152); }
    for (const y of [0.52, 0.4, 0.28, 0.1]) detail(0.025, 0.025, 0.02, buttons, 0, y, 0.158, 0.35);
    detail(0.575, 0.065, 0.315, belt, 0, 0.21, 0, 0.6); detail(0.07, 0.06, 0.02, buckle, 0, 0.21, 0.16, 0.35);
    if (pouches) for (const s of [-1, 1]) for (const k of [0, 1]) detail(0.09, 0.1, 0.05, pouches, s * (0.1 + k * 0.1), 0.2, 0.17, 0.7);
    detail(0.3, 0.06, 0.22, shade(shirt, -0.03), 0, 0.64, 0.02);
  }
  if (sam) { // Sam Browne belt, across the chest
    const st = at(mesh(rbox(0.05, 0.72, 0.31, 0.02), sm('#5b3a22', 0.6), { cast: false }), 0.02, 0.36, 0, body); st.rotation.z = 0.62;
  }
  if (braces) for (const s of [-1, 1]) for (const z of [0.151, -0.151]) detail(0.045, 0.64, 0.012, braces, 0.12 * s, 0.32, z);
  if (vest) { for (const s of [-1, 1]) detail(0.2, 0.5, 0.02, vest, 0.16 * s, 0.25, 0.152); detail(0.56, 0.5, 0.02, vest, 0, 0.25, -0.152); }
  if (o.rich) { // tailoring and trimmings: soles, belts, pockets, collars, buttons, stitching (one set per kind of outfit)
    const q = rng(seed * 7 + 3), pick = a => a[Math.floor(q() * a.length)], dk = shade(shirt, -0.07), lt = shade(shirt, 0.07);
    for (const l of P.legs) { if (!o.cow) at(mesh(rbox(o.plainShoe && o.stock ? 0.258 : o.plainShoe ? 0.291 : 0.298, 0.036, o.plainShoe ? 0.336 : 0.343, 0.012), sm(suit && !o.plainShoe ? '#17120f' : o.plainShoe ? shade(shoes, -0.05) : '#cfc8ba', 0.8), { cast: false }), 0, -0.413, 0.025, l.knee); if (!suit && !o.gown && !o.cow && !o.plainShoe) { at(mesh(rbox(0.13, 0.05, 0.012, 0.005), sm(shade(shoes, -0.12), 0.7), { cast: false }), 0, -0.36, 0.187, l.knee); for (const y of [-0.375, -0.35]) at(mesh(rbox(0.1, 0.009, 0.008, 0.003), sm('#f4f0e6', 0.7), { cast: false }), 0, y, 0.195, l.knee); } if (!o.gown && !(o.plainShoe && o.stock)) at(mesh(rbox(0.012, 0.3, 0.012, 0.004), sm(shade(pants, -0.05), 0.9), { cast: false }), l.s * 0.133, -0.16, 0, l.knee); }
    if (!o.gown && !o.jumper && !o.plainT) { detail(0.572, 0.05, 0.312, suit ? '#1c1714' : pick(['#4a3222', '#2a2420', '#6a4a30']), 0, 0.03, 0, 0.6); if (!(o.dbt || o.narr || o.jk2 || o.shirtw)) detail(0.07, 0.045, 0.016, suit ? '#c9ccd2' : '#c29a48', 0, 0.03, 0.16, 0.35); }
    if (suit) { const ld = shade(suit, -0.045), lf = shade(suit, 0.03); for (const s of [-1, 1]) { const l = detail(0.075, 0.29, 0.014, lf, 0.082 * s, 0.505, 0.158); l.rotation.z = -0.33 * s; const n = detail(0.06, 0.018, 0.016, ld, 0.125 * s, 0.545, 0.16); n.rotation.z = 0.35 * s; detail(0.135, 0.038, 0.016, lf, 0.17 * s, 0.165, 0.157); detail(0.125, 0.008, 0.018, ld, 0.17 * s, 0.187, 0.157); } detail(0.092, 0.022, 0.014, lf, 0.18, 0.43, 0.157); if (tie) { detail(0.06, 0.03, 0.012, '#f6f2e8', 0.18, 0.448, 0.156); for (const y of [0.43, 0.48, 0.53]) { const k = detail(0.044, 0.012, 0.014, shade(tie, 0.13), 0, y, 0.1615, 0.5); k.rotation.z = 0.5; } detail(0.06, 0.008, 0.012, '#d8c07a', 0, 0.455, 0.168, 0.3); } else { detail(0.026, 0.026, 0.01, '#e0c27a', -0.17, 0.46, 0.158, 0.3); for (const s of [-1, 1]) { const c = detail(0.09, 0.05, 0.02, '#f6f2e8', 0.055 * s, 0.63, 0.155); c.rotation.z = -0.5 * s; } } detail(0.012, 0.3, 0.012, ld, 0, 0.16, -0.151); for (const s of [-1, 1]) detail(0.012, 0.5, 0.012, ld, 0.13 * s, 0.33, -0.151); }
    else if (o.gown) { for (const s of [-1, 1]) for (const x of [0.09, 0.16, 0.23]) detail(0.018, 0.58, 0.014, shade(shirt, x === 0.16 ? 0.05 : -0.03), x * s, 0.32, 0.152); detail(0.03, 0.62, 0.016, shade(shirt, 0.06), 0, 0.32, 0.153); detail(0.3, 0.09, 0.02, shade(shirt, 0.04), 0, 0.56, -0.153); }
    else if (!o.plainT && !o.jacket && !vest && !o.hoodie && !o.pockets && !o.jumper && !(o.dbt || o.narr || o.jk2 || o.shirtw)) { const k = Math.floor(q() * 4); if (k === 0) { detail(0.05, 0.6, 0.014, lt, 0, 0.32, 0.152); for (let i = 0; i < 6; i++) detail(0.018, 0.018, 0.012, '#f4eee0', 0, 0.57 - i * 0.095, 0.162, 0.4); detail(0.11, 0.115, 0.012, lt, 0.16, 0.44, 0.153); detail(0.115, 0.02, 0.014, dk, 0.16, 0.495, 0.154); for (const s of [-1, 1]) { const c = detail(0.12, 0.055, 0.03, lt, 0.065 * s, 0.625, 0.15); c.rotation.z = -0.35 * s; } } else if (k === 1) { for (let i = 0; i < 4; i++) detail(0.566, 0.04, 0.306, i % 2 ? lt : dk, 0, 0.17 + i * 0.12, 0); detail(0.24, 0.035, 0.24, dk, 0, 0.64, 0.02); } else if (k === 2) { detail(0.568, 0.07, 0.308, dk, 0, 0.085, 0); detail(0.27, 0.045, 0.25, dk, 0, 0.64, 0.02); for (let i = 0; i < 7; i++) { const c = detail(0.045, 0.045, 0.01, i % 2 ? lt : dk, -0.21 + i * 0.07, 0.42, 0.151); c.rotation.z = Math.PI / 4; } } else { for (const s of [-1, 1]) { const c = detail(0.12, 0.06, 0.03, lt, 0.065 * s, 0.622, 0.15); c.rotation.z = -0.35 * s; } detail(0.055, 0.17, 0.014, lt, 0, 0.53, 0.152); for (let i = 0; i < 3; i++) detail(0.016, 0.016, 0.012, '#f4eee0', 0, 0.58 - i * 0.05, 0.162, 0.4); for (const x of [-0.2, -0.1, 0.1, 0.2]) detail(0.012, 0.6, 0.008, dk, x, 0.32, 0.151); } }
    if (o.jacket) { const jd = shade(o.jacket, -0.08), jl = shade(o.jacket, 0.04); for (const s of [-1, 1]) { detail(0.14, 0.13, 0.014, jl, 0.19 * s, 0.12, 0.166); detail(0.146, 0.035, 0.018, jd, 0.19 * s, 0.185, 0.168); detail(0.01, 0.6, 0.01, jd, 0.092 * s, 0.31, 0.166); detail(0.2, 0.01, 0.01, jd, 0.18 * s, 0.018, 0.166); for (const x of [0.13, 0.25]) detail(0.006, 0.11, 0.01, jd, x * s, 0.115, 0.174); } for (const y of [0.34, 0.24, 0.14]) detail(0.024, 0.024, 0.014, '#2a2a2e', 0.105, y, 0.168, 0.35); detail(0.1, 0.022, 0.014, jd, 0.21, 0.43, 0.167); detail(0.014, 0.07, 0.014, '#c4553e', 0.195, 0.455, 0.168, 0.4); detail(0.014, 0.055, 0.014, '#2e4a7a', 0.225, 0.45, 0.168, 0.4); detail(0.012, 0.6, 0.01, jd, 0, 0.31, -0.166); detail(0.56, 0.012, 0.01, jd, 0, 0.46, -0.166); }
    if (o.lanyard) { detail(0.046, 0.05, 0.006, '#5a7a9a', -0.012, 0.343, 0.1645, 0.6); detail(0.024, 0.026, 0.006, skin, -0.012, 0.346, 0.167, 0.6); detail(0.08, 0.02, 0.006, lanyard, 0, 0.297, 0.1645, 0.6); for (const y of [0.322, 0.312]) detail(0.06, 0.005, 0.005, '#5a5248', 0, y, 0.1645); detail(0.03, 0.018, 0.016, '#a8adb2', 0, 0.393, 0.16, 0.3); }
  }
  if (suit) {
    const sh = new THREE.Shape([new THREE.Vector2(-0.09, 0.0), new THREE.Vector2(0.09, 0.0), new THREE.Vector2(0, -0.26)]);
    const sg = new THREE.ExtrudeGeometry(sh, { depth: 0.01, bevelEnabled: false });
    if (!o.dbl && !o.single) at(mesh(sg, sm('#f1efe8', 0.7), { cast: false }), 0, 0.64, 0.15, body);
    if (tie) { detail(0.04, 0.2, 0.012, tie, 0, 0.5, 0.16, 0.5); detail(0.045, 0.035, 0.014, tie, 0, 0.6, 0.161, 0.5); }
    if (!o.dbl && !o.single) for (const y of [0.3, 0.16]) detail(0.022, 0.022, 0.015, '#1c1c1c', 0.03, y, 0.155, 0.4);
  }
  if (o.redcross) { detail(0.26, 0.34, 0.012, '#f4f2ec', 0, 0.44, 0.158); detail(0.06, 0.16, 0.014, '#c8202a', 0, 0.48, 0.165); detail(0.16, 0.06, 0.014, '#c8202a', 0, 0.48, 0.165); }
  if (collar) detail(0.32, 0.05, 0.24, collar, 0, 0.645, 0.01);
  if (o.lifejacket) { // inflatable life jacket: fat panels front and back and a collar roll
    const lj = sm(o.lifejacket, 0.7);
    for (const s of [-1, 1]) { at(mesh(rbox(0.21, 0.42, 0.07, 0.03), lj, { cast: false }), 0.15 * s, 0.38, 0.17, body); }
    at(mesh(rbox(0.5, 0.42, 0.06, 0.03), lj, { cast: false }), 0, 0.38, -0.17, body);
    at(mesh(rbox(0.5, 0.08, 0.36, 0.03), lj, { cast: false }), 0, 0.62, 0, body);
    for (const y of [0.3, 0.45]) at(mesh(box(0.56, 0.025, 0.37), sm('#3a3a30', 0.8), { cast: false }), 0, y, 0, body);
  }
  if (hivis) { // high-visibility vest with reflective bands
    for (const s of [-1, 1]) detail(0.2, 0.5, 0.02, hivis, 0.165 * s, 0.3, 0.152);
    detail(0.57, 0.5, 0.02, hivis, 0, 0.3, -0.152);
    for (const y of [0.17, 0.3]) { for (const s of [-1, 1]) detail(0.2, 0.035, 0.024, '#d9dde0', 0.165 * s, y, 0.153, 0.3); detail(0.57, 0.035, 0.024, '#d9dde0', 0, y, -0.153, 0.3); }
  }
  if (jacket) { // open jacket over the shirt
    for (const s of [-1, 1]) detail(0.2, 0.62, 0.025, jacket, 0.18 * s, 0.31, 0.152);
    detail(0.575, 0.62, 0.025, jacket, 0, 0.31, -0.152);
    for (const s of [-1, 1]) detail(0.025, 0.62, 0.3, jacket, 0.285 * s, 0.31, 0);
    for (const s of [-1, 1]) { const l = detail(0.08, 0.2, 0.03, shade(jacket, -0.04), 0.1 * s, 0.53, 0.16); l.rotation.z = 0.35 * s; }
  }
  if (uniform) { // cabin-crew or officer uniform: lapels, buttons, a name badge
    for (const s of [-1, 1]) { const l = detail(0.08, 0.22, 0.02, shade(uniform, -0.06), 0.07 * s, 0.52, 0.155); l.rotation.z = 0.4 * s; }
    for (const y of [0.34, 0.2]) detail(0.024, 0.024, 0.014, '#c9a640', 0, y, 0.157, 0.3);
    detail(0.09, 0.03, 0.012, '#c9a640', -0.15, 0.46, 0.156, 0.3);
  }

  if (pendant) { // a thin cord in a V with a pale pendant, worn over the top
    for (const sd of [-1, 1]) { const c = detail(0.012, 0.2, 0.01, '#2a2018', 0.045 * sd, 0.555, 0.153, 0.7); c.rotation.z = -0.42 * sd; }
    detail(0.05, 0.065, 0.016, pendant, 0, 0.445, 0.158, 0.4);
  }
  if (hoodie) { // open zip hoodie over a T-shirt; coloured trim along the zip edges; the hood lies flat behind the neck
    for (const sd of [-1, 1]) { detail(0.2, 0.62, 0.026, hoodie, 0.18 * sd, 0.31, 0.152); if (trim) detail(0.022, 0.62, 0.03, trim, 0.074 * sd, 0.31, 0.153, 0.6); }
    detail(0.575, 0.62, 0.026, hoodie, 0, 0.31, -0.152);
    for (const sd of [-1, 1]) detail(0.026, 0.62, 0.3, hoodie, 0.285 * sd, 0.31, 0);
    detail(0.575, 0.07, 0.31, shade(hoodie, -0.02), 0, 0.03, 0);                      // ribbed hem
    const hd = at(mesh(rbox(0.4, 0.13, 0.11, 0.04), sm(hoodie, 0.9)), 0, 0.6, -0.215, body); hd.rotation.x = 0.25;
    if (trim) { const hl = at(mesh(rbox(0.3, 0.02, 0.08, 0.008), sm(trim, 0.6), { cast: false }), 0, 0.665, -0.2, body); hl.rotation.x = 0.25; }
  }
  if (parka) { // quilted expedition parka: a puffy shell over the torso reaching the hips, with a darker hem band
    const pm = sm(parka, 0.7);
    at(mesh(rbox(0.58, 0.74, 0.34, 0.08), pm), 0, 0.3, 0, body);
    for (const y of [0.2, 0.42]) detail(0.585, 0.02, 0.345, shade(parka, -0.08), 0, y, 0, 0.7);
    detail(0.03, 0.66, 0.02, shade(parka, -0.12), 0.04, 0.33, 0.172, 0.5);             // zip
    detail(0.585, 0.06, 0.345, shade(parka, -0.1), 0, -0.035, 0, 0.8);
  }
  if (chains) { // two silver chains: rows of small links hanging in a U across the chest
    const cm = sm(chains, 0.25, { metal: 0.9 });
    for (const [depth, wid, n] of [[0.11, 0.17, 15], [0.2, 0.21, 19]]) {
      const geos = [];
      for (let i = 0; i <= n; i++) { const u = i / n, x = (u - 0.5) * 2 * wid, y = 0.64 - depth * (1 - ((u - 0.5) * 2) ** 2); const g = new THREE.TorusGeometry(0.011, 0.0042, 4, 6); if (i % 2) g.rotateY(Math.PI / 2); g.rotateZ(Math.atan(depth * 2 * ((u - 0.5) * 2) / wid)); g.translate(x, y, 0.158); geos.push(g); }
      at(mesh(mergeGeometries(geos), cm, { cast: false }), 0, 0, 0, body);
    }
  }
  if (o.necktie) { detail(0.045, 0.27, 0.014, o.necktie, 0, 0.45, 0.157, 0.6); detail(0.052, 0.042, 0.018, o.necktie, 0, 0.6, 0.159, 0.6); }
  if (o.pockets) { for (const sd of [-1, 1]) { detail(0.115, 0.105, 0.016, o.pockets, 0.185 * sd, 0.44, 0.17); detail(0.12, 0.03, 0.02, shade(o.pockets, -0.05), 0.185 * sd, 0.485, 0.172); detail(0.135, 0.13, 0.016, o.pockets, 0.185 * sd, 0.13, 0.17); detail(0.14, 0.032, 0.02, shade(o.pockets, -0.05), 0.185 * sd, 0.19, 0.172); } detail(0.6, 0.05, 0.345, shade(o.pockets, -0.1), 0, 0.27, 0.0).visible = false; }
  if (o.satchel) { // a leather strap over the shoulder (front and back) and a satchel behind the hip
    for (const z of [0.182, -0.176]) { const b = detail(0.048, 0.7, 0.012, o.satchel, 0.0, 0.35, z, 0.55); b.rotation.z = (z > 0 ? 1 : 1) * 0.62; } detail(0.055, 0.02, 0.37, o.satchel, -0.205, 0.645, 0.003, 0.55);
    detail(0.34, 0.25, 0.1, o.satchel, 0.09, 0.05, -0.235, 0.55); detail(0.345, 0.11, 0.108, shade(o.satchel, -0.04), 0.09, 0.125, -0.236, 0.55); detail(0.05, 0.05, 0.012, '#b8963c', 0.09, 0.08, -0.292, 0.35); }
  if (o.apron) { detail(0.44, 0.5, 0.016, o.apron, 0, 0.27, 0.156, 0.9); for (const sd of [-1, 1]) detail(0.05, 0.2, 0.016, o.apron, 0.15 * sd, 0.56, 0.156, 0.9); detail(0.572, 0.05, 0.316, shade(o.apron, -0.05), 0, 0.22, 0, 0.9); }
  if (o.robe) { for (const sd of [-1, 1]) { const l = detail(0.07, 0.36, 0.016, shade(o.robe, 0.12), 0.062 * sd, 0.46, 0.156, 0.9); l.rotation.z = 0.33 * sd; } detail(0.575, 0.09, 0.318, '#2e3444', 0, 0.2, 0, 0.9); }
  if (o.trimc) { for (const sd of [-1, 1]) { const l = detail(0.05, 0.24, 0.014, o.trimc, 0.07 * sd, 0.52, 0.156, 0.8); l.rotation.z = 0.42 * sd; } detail(0.07, 0.07, 0.022, '#9a2a2a', 0, 0.4, 0.162, 0.7); }
  if (lanyard) { for (const s of [-1, 1]) { const l = detail(0.018, 0.26, 0.01, lanyard, 0.06 * s, 0.5, 0.156, 0.6); l.rotation.z = -0.22 * s; } detail(0.09, 0.12, 0.012, '#f2f0ea', 0, 0.33, 0.158, 0.5); }

  if (o.crossbelts) { // white pipeclayed cross belts (marines, 1850s): an X over the chest and back
    for (const sd of [-1, 1]) for (const z of [0.153, -0.153]) { const b = detail(0.06, 0.74, 0.014, o.crossbelts, 0, 0.33, z, 0.6); b.rotation.z = 0.6 * sd; }
    detail(0.08, 0.07, 0.02, '#c9a640', 0, 0.33, 0.162, 0.3);
  }
  if (o.dbl) for (const sd of [-1, 1]) for (const y of [0.56, 0.45, 0.34, 0.23]) detail(0.026, 0.026, 0.016, o.dbl, 0.1 * sd, y, 0.157, 0.3);   // double-breasted buttons
  if (o.single) for (const y of [0.58, 0.48, 0.38, 0.28, 0.18]) detail(0.024, 0.024, 0.016, o.single, 0, y, 0.157, 0.3);
  if (o.muffler) { detail(0.37, 0.085, 0.31, o.muffler, 0, 0.628, 0.015, 0.95); const mt = detail(0.09, 0.24, 0.03, o.muffler, 0.07, 0.49, 0.176, 0.95); mt.rotation.z = 0.1; }   // a neckerchief or muffler
  if (o.facings) detail(0.34, 0.07, 0.26, o.facings, 0, 0.635, 0.01, 0.7);   // a standing coloured collar
  if (o.sash) { const b = detail(0.07, 0.74, 0.32, o.sash, 0, 0.36, 0, 0.7); b.rotation.z = -0.62; }
  if (o.frock) { // the skirts of a knee-length frock coat (standing figures only: walking legs would swing through them)
    const fm = sm(o.frock, 0.8); at(mesh(rbox(0.6, 0.36, 0.33, 0.05), fm), 0, -0.14, 0, body);
  }
  if (o.peplum) { detail(0.585, o.buffed ? 0.17 : 0.11, 0.33, o.peplum, 0, o.buffed ? -0.01 : 0.03, 0, 0.8); detail(0.575, 0.03, 0.318, o.girdle || shade(o.peplum, -0.09), 0, 0.105, 0, 0.6); }
  if (o.doublet) { // a close row of small buttons, shoulder wings
    for (let i = 0; i < 8; i++) detail(0.02, 0.02, 0.014, o.doublet, 0, 0.16 + i * 0.052, 0.156, 0.35);
    detail(0.012, 0.5, 0.008, shade(shirt, -0.09), 0.018, 0.37, 0.152, 0.8);
  }
  if (o.band) { // the falling band: a broad flat linen collar lying over the shoulders
    detail(0.45, 0.04, 0.335, o.band, 0, 0.642, 0.0, 0.9);
    for (const sd of [-1, 1]) { const f = detail(0.185, 0.135, 0.016, o.band, 0.1 * sd, 0.575, 0.163, 0.9); f.rotation.z = 0.12 * sd; }
    detail(0.43, 0.13, 0.016, o.band, 0, 0.58, -0.163, 0.9);
    if (o.lace) for (const sd of [-1, 1]) { const f = detail(0.185, 0.03, 0.018, o.lace, 0.107 * sd, 0.512, 0.1635, 0.9); f.rotation.z = 0.12 * sd; }
  }
  if (o.kerch) { // a woman's linen neckerchief pinned at the breast
    detail(0.5, 0.045, 0.335, o.kerch, 0, 0.64, 0, 0.95); for (const sd of [-1, 1]) { const f = detail(0.2, 0.25, 0.016, o.kerch, 0.115 * sd, 0.53, 0.163, 0.95); f.rotation.z = -0.3 * sd; } detail(0.46, 0.2, 0.016, o.kerch, 0, 0.55, -0.163, 0.95);
  }
  if (o.lacing) for (let i = 0; i < 5; i++) detail(0.12, 0.012, 0.01, o.lacing, 0, 0.14 + i * 0.055, 0.155, 0.6);
  if (o.cuirass) { // back-and-breast armour
    const cm = sm(o.cuirass, 0.32, { metal: 0.75 }); at(mesh(rbox(0.585, 0.46, 0.345, 0.07), cm), 0, 0.36, 0, body); at(mesh(rbox(0.05, 0.4, 0.03, 0.012), cm, { cast: false }), 0, 0.36, 0.172, body); detail(0.59, 0.04, 0.352, shade(o.cuirass, -0.08), 0, 0.15, 0, 0.4);
  }
  if (o.bandolier) { // a leather strap hung with wooden powder charges
    const st = at(mesh(rbox(0.055, 0.76, 0.318, 0.01), sm(o.bandolier, 0.7), { cast: false }), 0, 0.35, 0, body); st.rotation.z = 0.66;
    for (let i = 0; i < 6; i++) { const u = -0.27 + i * 0.1; detail(0.034, 0.075, 0.034, '#7a5a38', -u * 0.78, 0.33 + u * 0.98 * 0.98 - 0.03, 0.176, 0.7); }
  }
  if (o.cloak) { // a short cloak hanging down the back from the shoulders
    const ck = sm(o.cloak, 0.93), g = new THREE.Group(); at(g, 0, 0.63, -0.165, body); P.cloak = g; g.rotation.x = 0.07;
    at(mesh(rbox(0.6, 0.92, 0.045, 0.02), ck), 0, -0.44, -0.025, g); for (const x of [-0.2, 0, 0.2]) at(mesh(rbox(0.05, 0.86, 0.03, 0.014), sm(shade(o.cloak, -0.035), 0.93), { cast: false }), x, -0.45, -0.05, g);
    at(mesh(rbox(0.56, 0.09, 0.1, 0.035), ck), 0, 0.0, -0.01, g);
  }
  // cloth below the waist (work smock, frock coat, overcoat): a front and a back panel hinged at the hips; fitFlaps() turns each with the leg behind it
  const flaps = (c, len) => { const fm = sm(c, 0.9); P.flaps = [1, -1].map(sd => { const f = at(new THREE.Group(), 0, 0.02, 0, body); at(mesh(rbox(0.6, len, 0.035, 0.014), fm), 0, -len / 2 + 0.03, sd * 0.175, f); for (const q of [-1, 1]) at(mesh(rbox(0.03, len - 0.01, 0.168, 0.012), fm), q * 0.297, -len / 2 + 0.03, sd * 0.088, f); return f; }); };
  if (o.smock) { // the long white cotton blouse of the museum's workmen
    const wm = sm(o.smock, 0.92), wd = shade(o.smock, -0.09); at(mesh(rbox(0.588, 0.63, 0.35, 0.06), wm), 0, 0.335, 0, body); detail(0.016, 0.56, 0.01, wd, 0.02, 0.34, 0.1745, 0.9);
    for (const y of [0.54, 0.4, 0.26, 0.12]) detail(0.024, 0.024, 0.014, '#b8ae98', -0.012, y, 0.177, 0.5); for (const sd of [-1, 1]) { const c = detail(0.13, 0.07, 0.03, wm, 0.085 * sd, 0.63, 0.15); c.rotation.z = 0.25 * sd; } detail(0.13, 0.12, 0.012, shade(o.smock, -0.05), 0.16, 0.42, 0.177, 0.9);
    for (const x of [-0.16, 0.13]) detail(0.012, 0.3, 0.008, wd, x, 0.2, 0.1735, 0.9); flaps(o.smock, 0.36);
  }
  if (o.tails) { flaps(o.tails, o.tailLen || 0.44); }
  if (o.tunicq) { flaps(o.shirt || shirt, 0.36); P.flaps.forEach((f, i) => { at(mesh(rbox(0.606, 0.04, 0.04, 0.012), sm(o.hemc || shade(shirt, 0.12), 0.8), { cast: false }), 0, -0.3, (i ? -1 : 1) * 0.1755, f); }); detail(0.578, 0.05, 0.322, o.belt9 || '#4a3020', 0, 0.075, 0, 0.6); detail(0.055, 0.05, 0.014, '#b8963c', 0, 0.075, 0.166, 0.35); detail(0.2, 0.05, 0.314, o.hemc || shade(shirt, 0.12), 0, 0.622, 0, 0.8); }
  if (o.clavi) for (const q of [-1, 1]) detail(0.05, 0.6, 0.312, o.clavi, 0.13 * q, 0.33, 0, 0.8);
  if (o.mail) { const mm = sm(o.mail, 0.45, { metal: 0.55 }); at(mesh(rbox(0.59, 0.62, 0.33, 0.05), mm), 0, 0.33, 0, body); for (let i = 0; i < 7; i++) detail(0.594, 0.01, 0.334, shade(o.mail, -0.1), 0, 0.12 + i * 0.075, 0, 0.6); detail(0.604, 0.06, 0.345, '#4a2e1e', 0, 0.075, 0, 0.6); detail(0.06, 0.055, 0.016, '#b8963c', 0, 0.075, 0.176, 0.35); }
  if (o.planeta) { // the bell-shaped chasuble of the time, falling from the neck over the arms
    const pm = sm(o.planeta, 0.82), or = o.orph || shade(o.planeta, 0.1); at(mesh(rbox(0.605, 0.68, 0.36, 0.06), pm), 0, 0.31, 0, body); detail(0.26, 0.05, 0.372, or, 0, 0.628, 0, 0.6); if (!o.pall) { detail(0.05, 0.6, 0.366, or, 0, 0.3, 0, 0.6); for (const q of [-1, 1]) { const b = detail(0.042, 0.3, 0.366, or, 0.09 * q, 0.52, 0, 0.6); b.rotation.z = -q * 0.62; } } }
  if (o.pall) { // the pallium: a white wool band with dark crosses, worn over everything by the pope
    const w = '#f8f4ea', k = '#1c1816'; for (const q of [-1, 1]) { const b = detail(0.07, 0.36, 0.385, w, 0.112 * q, 0.525, 0, 0.9); b.rotation.z = -q * 0.68; detail(0.16, 0.045, 0.24, w, 0.2 * q, 0.647, 0, 0.9).rotation.z = -q * 0.06; } detail(0.075, 0.46, 0.388, w, 0, 0.2, 0, 0.9); for (const z of [1, -1]) for (const [x, y] of [[0, 0.32], [0, 0.1], [0.15, 0.565], [-0.15, 0.565]]) { detail(0.045, 0.014, 0.012, k, x, y, z * 0.194, 0.8); detail(0.014, 0.05, 0.012, k, x, y, z * 0.194, 0.8); } }
  if (o.mantle) { // a wool cloak pinned with a round brooch on the right shoulder
    const f = detail(0.4, 0.5, 0.03, o.mantle, 0.1, 0.4, 0.176, 0.93); f.rotation.z = 0.24; const e = detail(0.41, 0.03, 0.034, shade(o.mantle, 0.1), 0.05, 0.17, 0.177, 0.9); e.rotation.z = 0.24; detail(0.6, 0.06, 0.36, o.mantle, 0.0, 0.632, 0, 0.93); const b = at(mesh(new THREE.CylinderGeometry(0.036, 0.036, 0.02, 14).rotateX(Math.PI / 2), sm('#d8b04a', 0.3, { metal: 0.6 }), { cast: false }), -0.16, 0.6, 0.195, body); at(mesh(new THREE.SphereGeometry(0.014, 8, 6), sm('#8a1e2a', 0.25), { cast: false }), 0, 0, 0.012, b); }
  if (o.cowl) { detail(0.42, 0.11, 0.36, o.cowl, 0, 0.632, -0.02, 0.95); detail(0.34, 0.24, 0.1, shade(o.cowl, -0.03), 0, 0.55, -0.2, 0.95); }
  if (o.lapq) { // robes over a seated lap; shown by seatRobe()
    const g = new THREE.Group(); body.add(g); P.lap = g; g.visible = false; const lc = o.planeta || o.gown, al = o.gown || lc; at(mesh(rbox(0.66, 0.32, 0.6, 0.07), sm(lc, 0.82)), 0, 0.005, 0.2, g); at(mesh(rbox(0.6, 0.39, 0.36, 0.05), sm(al, 0.92)), 0, -0.235, 0.31, g); if (o.planeta) { at(mesh(rbox(0.665, 0.04, 0.03, 0.012), sm(o.orph || shade(o.planeta, 0.1), 0.6), { cast: false }), 0, -0.13, 0.494, g); } for (const x of [-0.2, -0.07, 0.07, 0.2]) at(mesh(rbox(0.035, 0.3, 0.03, 0.012), sm(shade(al, -0.05), 0.92), { cast: false }), x, -0.27, 0.487, g); if (o.pall) { at(mesh(rbox(0.075, 0.022, 0.4, 0.008), sm('#f8f4ea', 0.9), { cast: false }), 0, 0.168, 0.3, g); at(mesh(rbox(0.075, 0.24, 0.022, 0.008), sm('#f8f4ea', 0.9), { cast: false }), 0, 0.02, 0.504, g); at(mesh(rbox(0.045, 0.014, 0.01, 0.004), sm('#1c1816', 0.8), { cast: false }), 0, -0.02, 0.516, g); at(mesh(rbox(0.014, 0.05, 0.01, 0.004), sm('#1c1816', 0.8), { cast: false }), 0, -0.02, 0.516, g); } }
  if (o.furc) detail(0.44, 0.09, 0.33, o.furc, 0, 0.625, 0.0, 0.98);
  if (o.jerkin) { // a sleeveless leather jerkin over the doublet, laced down the front, with short skirts and a belt
    const jm = sm(o.jerkin, 0.62), jd = shade(o.jerkin, -0.07); at(mesh(rbox(0.582, 0.6, 0.322, 0.055), jm), 0, 0.325, 0, body); at(mesh(rbox(0.6, 0.1, 0.34, 0.02), jm), 0, 0.045, 0, body); detail(0.014, 0.5, 0.01, jd, 0, 0.36, 0.1605, 0.8);
    for (let i = 0; i < 5; i++) detail(0.07, 0.012, 0.01, '#2e2018', 0, 0.24 + i * 0.075, 0.1635, 0.7); detail(0.604, 0.05, 0.346, '#3e2a1c', 0, 0.105, 0, 0.55); detail(0.06, 0.055, 0.014, '#b8963c', 0, 0.105, 0.174, 0.35); if (o.pouch) detail(0.13, 0.13, 0.06, o.pouch, 0.2, 0.05, 0.19, 0.6);
  }
  if (o.guard) { for (const sd of [-1, 1]) detail(0.028, 0.5, 0.01, o.guard, 0.045 * sd, 0.37, 0.153, 0.4); for (let i = 0; i < 4; i++) for (const sd of [-1, 1]) { const g = detail(0.16, 0.02, 0.01, o.guard, 0.15 * sd, 0.2 + i * 0.1, 0.1525, 0.4); g.rotation.z = 0.28 * sd; } detail(0.576, 0.03, 0.316, o.guard, 0, 0.115, 0, 0.4); }
  if (o.stomach) { const g = new THREE.Shape([[-0.13, 0.6], [0.13, 0.6], [0.03, -0.02], [-0.03, -0.02]].map(q => new THREE.Vector2(...q))); at(mesh(new THREE.ExtrudeGeometry(g, { depth: 0.012, bevelEnabled: false }), sm(o.stomach, 0.5), { cast: false }), 0, 0, 0.15, body); for (let i = 0; i < 4; i++) at(mesh(new THREE.SphereGeometry(0.018, 8, 6), sm(i % 2 ? '#8a1e2a' : '#f6f0e2', 0.25), { cast: false }), 0, 0.5 - i * 0.13, 0.165, body); }
  if (o.pearls) for (const [dep, wid, n] of o.pearls === 2 ? [[0.1, 0.15, 13], [0.24, 0.17, 17]] : [[0.1, 0.15, 13]]) for (let i = 0; i <= n; i++) { const u = i / n * 2 - 1; at(mesh(new THREE.SphereGeometry(0.013, 6, 5), sm('#fbf6ea', 0.25), { cast: false }), u * wid, 0.62 - dep * (1 - u * u), 0.168, body); }
  if (o.btns) for (const x of [-0.035, 0.035]) for (let i = 0; i < 9; i++) at(mesh(new THREE.SphereGeometry(0.015, 8, 6), sm(o.btns, 0.35), { cast: false }), x, 0.12 + i * 0.055, 0.156, body);
  if (o.chainq) { for (const sd of [-1, 1]) for (let i = 0; i < 8; i++) { const u = i / 7; const l = detail(0.045, 0.03, 0.012, o.chainq, sd * (0.18 - 0.15 * u * u), 0.6 - 0.26 * u, 0.158, 0.3); l.rotation.z = sd * 0.9 * (1 - u * 0.4); } detail(0.06, 0.07, 0.016, o.chainq, 0, 0.32, 0.16, 0.3); }
  if (o.nruff) { // a starched linen ruff: a goffered disc round the neck
    const R0 = 0.255 * o.nruff, h = 0.05, N = 96, pos = [], idx = []; for (let i = 0; i < N; i++) { const a = i / N * 2 * Math.PI, w = 1 + 0.07 * Math.sin(a * 24), dy = 0.013 * Math.cos(a * 24); pos.push(Math.sin(a) * R0 * w, h / 2 + dy, Math.cos(a) * R0 * w * 0.95, Math.sin(a) * R0 * w, -h / 2 + dy, Math.cos(a) * R0 * w * 0.95, Math.sin(a) * 0.1, h / 2 + 0.01, Math.cos(a) * 0.1, Math.sin(a) * 0.1, -h / 2, Math.cos(a) * 0.1); }
    for (let i = 0; i < N; i++) { const a = i * 4, b = ((i + 1) % N) * 4; idx.push(a + 1, b + 1, b, a + 1, b, a, a, b, b + 2, a, b + 2, a + 2, b + 1, a + 1, a + 3, b + 1, a + 3, b + 3); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); const g2 = g.toNonIndexed(); g2.computeVertexNormals(); g2.setAttribute('uv', new THREE.Float32BufferAttribute(new Float32Array(g2.attributes.position.count * 2), 2)); at(mesh(g2, mat(o.ruffC || '#fbf7ec', { rough: 0.9, flat: true })), 0, 0.634, 0.012, body); }
  if (o.standc) { // the great open lace collar behind the head
    const N = 26, sp = new THREE.Shape(); sp.moveTo(-0.2, 0); for (let i = 0; i <= N; i++) { const a = Math.PI * (1.08 - 1.16 * i / N), r = 0.4 * (i % 2 ? 1 : 0.93); sp.lineTo(Math.cos(a) * r, 0.14 + Math.sin(a) * r); } sp.lineTo(0.2, 0); const cg = new THREE.ExtrudeGeometry(sp, { depth: 0.012, bevelEnabled: false }), c = at(mesh(cg, sm(o.standc, 0.9)), 0, 0.62, -0.262, body); c.rotation.x = -0.14; for (let i = 0; i < 9; i++) { const a = Math.PI * (0.04 + 0.92 * i / 8); const p = at(mesh(new THREE.SphereGeometry(0.017, 6, 5), sm('#f6efdc', 0.25), { cast: false }), Math.cos(a) * 0.36, 0.14 + Math.sin(a) * 0.36, 0.02, c); void p; } }
  // ---- arms ----
  for (const s of [-1, 1]) {
    const sh = at(new THREE.Group(), 0.395 * s, SHOULDER_Y, 0, body);
    const armM = suit ? sm(suit, 0.8) : parka ? sm(parka, 0.7) : hoodie ? sm(hoodie, 0.9) : jacket ? sm(jacket, 0.85) : uniform ? sm(uniform, 0.8) : M.shirt;
    if (sleeves === 'long') {
      at(mesh(rbox(0.22, 0.5, 0.26, 0.05), armM), 0, -0.21, 0, sh);
      if (tunic || suit) at(mesh(rbox(0.226, 0.05, 0.266, 0.02), sm(shade(suit || o.shirt, -0.06))), 0, -0.43, 0, sh);
      at(mesh(rbox(0.19, 0.16, 0.23, 0.05), gloves ? sm(gloves, 0.85) : M.skin), 0, -0.54, 0, sh);
      if (parka) at(mesh(rbox(0.235, 0.06, 0.275, 0.025), sm(shade(parka, -0.1), 0.8)), 0, -0.44, 0, sh);
      if (hoodie && trim) at(mesh(rbox(0.226, 0.03, 0.266, 0.01), sm(trim, 0.6), { cast: false }), 0, -0.05, 0, sh);
    } else if (sleeves === 'rolled') {
      at(mesh(rbox(0.225, 0.3, 0.265, 0.05), armM), 0, -0.11, 0, sh);
      at(mesh(rbox(0.235, 0.06, 0.275, 0.025), sm(shade(shirt, -0.05))), 0, -0.25, 0, sh);
      at(mesh(rbox(0.2, 0.38, 0.235, 0.05), M.skin), 0, -0.43, 0, sh);
    } else {
      at(mesh(rbox(0.228, 0.24, 0.268, 0.05), armM), 0, -0.08, 0, sh);
      at(mesh(rbox(0.2, 0.44, 0.235, 0.05), M.skin), 0, -0.4, 0, sh);
    }
    if (o.planeta) { at(mesh(rbox(0.29, 0.34, 0.335, 0.07), sm(o.planeta, 0.82)), 0.0, -0.085, 0, sh); at(mesh(rbox(0.294, 0.03, 0.339, 0.012), sm(o.orph || shade(o.planeta, 0.1), 0.6), { cast: false }), 0, -0.235, 0, sh); }
    if (o.dalm) { at(mesh(rbox(0.28, 0.16, 0.325, 0.04), armM), 0, -0.34, 0, sh); if (o.clavi) for (const y of [-0.3, -0.36]) at(mesh(rbox(0.284, 0.022, 0.329, 0.008), sm(o.clavi, 0.8), { cast: false }), 0, y, 0, sh); }
    if (o.mail) { at(mesh(rbox(0.25, 0.27, 0.29, 0.05), sm(o.mail, 0.45, { metal: 0.55 })), 0, -0.09, 0, sh); for (let i = 0; i < 3; i++) at(mesh(rbox(0.254, 0.01, 0.294, 0.004), sm(shade(o.mail, -0.1), 0.6), { cast: false }), 0, -0.03 - i * 0.07, 0, sh); }
    if (o.bony) for (let i = 0; i < 4; i++) { const f = at(mesh(rbox(0.03, 0.13, 0.034, 0.012), M.skin), 0, -0.66, -0.075 + i * 0.05, sh); f.rotation.z = 0.05 * s; at(mesh(rbox(0.036, 0.022, 0.04, 0.01), M.skin, { cast: false }), 0, -0.645, -0.075 + i * 0.05, sh); }
    if (o.cuffs) at(mesh(rbox(0.236, 0.075, 0.276, 0.02), sm(o.cuffs, 0.95), { cast: false }), 0, -0.435, 0, sh);
    if (o.wings) at(mesh(rbox(0.25, 0.05, 0.29, 0.02), sm(o.wings, 0.8), { cast: false }), 0.006 * s, 0.025, 0, sh);
    if (o.puff) at(mesh(rbox(0.268, 0.25, 0.306, 0.09), armM), 0.012 * s, -0.09, 0, sh);   // leg-of-mutton sleeve
    if (o.slash) for (const q of [-0.07, 0, 0.07]) at(mesh(rbox(0.024, 0.15, 0.012, 0.005), sm(o.slash, 0.7), { cast: false }), 0.012 * s + q, -0.09, 0.15, sh);
    if (o.slguard) for (const y of [-0.27, -0.35]) at(mesh(rbox(0.228, 0.022, 0.268, 0.008), sm(o.slguard, 0.4), { cast: false }), 0, y, 0, sh);
    if (o.btns) for (let i = 0; i < 5; i++) at(mesh(new THREE.SphereGeometry(0.012, 6, 5), sm(o.btns, 0.35), { cast: false }), 0, -0.18 - i * 0.05, 0.131, sh);
    if (o.epaulettes) at(mesh(rbox(0.25, 0.05, 0.27, 0.02), sm(o.epaulettes, 0.35, { metal: 0.5 }), { cast: false }), 0, 0.03, 0, sh);
    if (o.armband && s === 1) { const ab = root.children.find(q => q.name === 'armband'); sh.add(ab); ab.position.set(0, -0.36, 0); }
    const hand = at(new THREE.Group(), 0, -0.56, 0, sh);
    P.arms.push({ sh, s }); P.hands.push(hand);
  }
  // ---- head ----
  const neck = at(new THREE.Group(), 0, NECK_Y, 0, body);
  at(mesh(new THREE.CylinderGeometry(0.1, 0.11, 0.06, 10), M.skin), 0, 0.01, 0, neck);
  const head = at(new THREE.Group(), 0, 0, 0, neck);
  at(mesh(rbox(0.44, 0.42, 0.4, 0.075), M.skin), 0, 0.235, 0, head);
  P.neck = neck; P.head = head;
  // face (painted-on look: thin features sitting on the front face)
  const FZ = 0.2;
  P.eyes = []; P.brows = [];
  for (const s of [-1, 1]) {
    const e = at(new THREE.Group(), 0.09 * s, 0.255, FZ, head);
    at(mesh(rbox(0.056 * eyeScale, 0.088 * eyeScale, 0.018, 0.016), M.eye, { cast: false }), 0, 0, 0, e);
    at(mesh(rbox(0.018, 0.024, 0.01, 0.006), M.white, { cast: false }), 0.011, 0.02 * eyeScale, 0.01, e);
    P.eyes.push(e);
    const b = at(new THREE.Group(), 0.092 * s, 0.338, FZ + 0.002, head);
    at(mesh(rbox(0.085, 0.02, 0.016, 0.008), M.brow, { cast: false }), 0, 0, 0, b).rotation.z = -0.08 * s;
    b.userData.y0 = 0.338; P.brows.push(b);
  }
  if (!o.skull) at(mesh(rbox(0.04, 0.05, 0.022, 0.012), M.nose, { cast: false }), 0, 0.195, FZ + 0.004, head);
  const smile = at(mesh(new THREE.TorusGeometry(0.052, 0.0085, 5, 14, Math.PI), M.mouth, { cast: false }), 0, 0.15, FZ + 0.002, head);
  smile.rotation.z = Math.PI; smile.scale.set(1, 0.75, 0.6);
  const open = at(new THREE.Group(), 0, 0.128, FZ + 0.001, head);
  at(mesh(rbox(0.1, 0.06, 0.016, 0.02), M.mouth, { cast: false }), 0, 0, 0, open);
  at(mesh(rbox(0.074, 0.014, 0.012, 0.005), M.white, { cast: false }), 0, 0.019, 0.004, open);
  if (hair === 'curly') { open.clear(); const D = new THREE.Shape(); D.moveTo(-0.062, 0.03); D.quadraticCurveTo(0, 0.018, 0.062, 0.03); D.quadraticCurveTo(0.056, -0.038, 0, -0.04); D.quadraticCurveTo(-0.056, -0.038, -0.062, 0.03); at(mesh(new THREE.ExtrudeGeometry(D, { depth: 0.008, bevelEnabled: false, curveSegments: 8 }), sm('#2a1010', 0.7), { cast: false }), 0, 0, 0, open);
    const T = new THREE.Shape(); T.moveTo(-0.053, 0.0255); T.quadraticCurveTo(0, 0.0145, 0.053, 0.0255); T.lineTo(0.046, 0.009); T.quadraticCurveTo(0, -0.001, -0.046, 0.009); T.closePath(); at(mesh(new THREE.ExtrudeGeometry(T, { depth: 0.004, bevelEnabled: false, curveSegments: 6 }), M.white, { cast: false }), 0, 0, 0.0075, open); const tg = at(mesh(new THREE.SphereGeometry(0.028, 12, 8), sm('#c8443a', 0.6), { cast: false }), 0, -0.026, 0.0075, open); tg.scale.set(1, 0.42, 0.16); }
  P.smile = smile; P.open = open;
  if (o.skull) { // Formosus, nine months dead: a dry skull, empty sockets, a row of teeth. Nothing gory.
    [...P.eyes, ...P.brows].forEach(g => g.children.forEach(c => { c.visible = false; })); smile.children.length; P.bone = true; const dk = sm('#1b1410', 0.95), sd2 = sm(shade(skin, -0.1), 0.8), th = sm('#efe6cc', 0.5);
    for (const q of [-1, 1]) { at(mesh(rbox(0.125, 0.125, 0.012, 0.005), sd2, { cast: false }), 0.098 * q, 0.262, FZ, head); const e = at(mesh(new THREE.CylinderGeometry(0.05, 0.05, 0.014, 14).rotateX(Math.PI / 2), dk, { cast: false }), 0.098 * q, 0.262, FZ + 0.004, head); e.scale.set(1, 1.05, 1); at(mesh(rbox(0.1, 0.03, 0.03, 0.012), sm(shade(skin, 0.03), 0.7), { cast: false }), 0.098 * q, 0.333, FZ + 0.006, head).rotation.z = 0.12 * q; at(mesh(rbox(0.07, 0.1, 0.01, 0.004), sd2, { cast: false }), 0.165 * q, 0.14, FZ, head); }
    const nz = new THREE.Shape([[-0.026, 0], [0.026, 0], [0, 0.06]].map(a => new THREE.Vector2(...a))); at(mesh(new THREE.ExtrudeGeometry(nz, { depth: 0.01, bevelEnabled: false }), dk, { cast: false }), 0, 0.165, FZ + 0.012, head);
    at(mesh(rbox(0.21, 0.07, 0.012, 0.005), dk, { cast: false }), 0, 0.105, FZ, head); for (let i = 0; i < 7; i++) for (const y of [0.121, 0.089]) at(mesh(rbox(0.025, 0.027, 0.014, 0.005), th, { cast: false }), (i - 3) * 0.0285, y, FZ + 0.005, head); for (const [x, y, r2, l] of [[-0.12, 0.4, 0.5, 0.07], [-0.09, 0.385, -0.7, 0.05], [0.13, 0.39, 1.0, 0.05]]) at(mesh(rbox(l, 0.007, 0.006, 0.003), sd2, { cast: false }), x, y, FZ + 0.001, head).rotation.z = r2; }
  if (mustache) { const m = at(mesh(rbox(0.13, mustache === 'thin' ? 0.016 : 0.03, 0.025, 0.007), M.hair, { cast: false }), 0, mustache === 'thin' ? 0.174 : 0.168, FZ + 0.008, head); m.scale.x = mustache === 'wide' ? 1.2 : 1; }
  if (o.whiskers) { // mutton-chop side whiskers joined to the moustache, the chin left bare
    const wm = sm(o.whiskers, 0.9);
    for (const sd of [-1, 1]) { at(mesh(rbox(0.11, 0.17, 0.03, 0.02), wm, { cast: false }), 0.165 * sd, 0.13, FZ + 0.004, head); at(mesh(rbox(0.03, 0.26, 0.22, 0.012), wm), 0.222 * sd, 0.15, 0.07, head); }
    at(mesh(rbox(0.24, 0.04, 0.028, 0.012), wm, { cast: false }), 0, 0.17, FZ + 0.009, head);
  }
  if (o.flush) { const fm2 = sm(o.flush, 0.7); for (const sd of [-1, 1]) at(mesh(rbox(0.075, 0.045, 0.008, 0.003), fm2, { cast: false }), 0.15 * sd, 0.185, FZ, head); at(mesh(rbox(0.043, 0.036, 0.024, 0.01), fm2, { cast: false }), 0, 0.188, FZ + 0.006, head); }   // rosy cheeks and nose
  if (soulPatch) at(mesh(rbox(0.03, 0.04, 0.02, 0.008), M.hair, { cast: false }), 0, 0.088, FZ + 0.006, head);
  if (beard) { // short boxy beard along the jaw, leaving the mouth clear
    const bm = sm(beard, 0.9);
    at(mesh(rbox(0.452, 0.075, 0.03, 0.02), bm, { cast: false }), 0, 0.055, FZ + 0.004, head);
    for (const s of [-1, 1]) { at(mesh(rbox(0.1, 0.13, 0.03, 0.02), bm, { cast: false }), 0.176 * s, 0.11, FZ + 0.004, head); at(mesh(rbox(0.03, 0.2, 0.2, 0.012), bm), 0.222 * s, 0.13, 0.08, head); }
    at(mesh(rbox(0.16, 0.035, 0.026, 0.01), bm, { cast: false }), 0, 0.172, FZ + 0.008, head);
    at(mesh(rbox(0.44, 0.07, 0.4, 0.02), bm), 0, 0.03, 0, head);
  }

  if (wrinkles > 0) { // age lines: two across the forehead, crow's feet beside the eyes
    const wm = sm(shade(skin, -0.11), 0.7), k = wrinkles;
    for (const [y, w] of [[0.388, 0.2], [0.41, 0.15]]) at(mesh(rbox(w * (0.6 + 0.4 * k), 0.008, 0.006, 0.003), wm, { cast: false }), 0, y, FZ + 0.003, head);
    for (const sd of [-1, 1]) for (const [dy, r] of [[0.012, 0.45], [-0.012, -0.45]]) { const c = at(mesh(rbox(0.032 * (0.5 + 0.5 * k), 0.007, 0.006, 0.003), wm, { cast: false }), 0.152 * sd, 0.262 + dy, FZ + 0.003, head); c.rotation.z = r * sd; }
  }
  // ---- hair ----
  if (hair === 'shaggy') { // jaw-length, messy, parted in the middle, falling at the temples (shorter with hairLen < 1)
    const hl = sm(highlight || shade(hairColor, 0.08), 0.8), yb = 0.06 + (1 - hairLen) * 0.2;
    at(mesh(rbox(0.47, 0.11, 0.43, 0.045), M.hair), 0, 0.44, -0.005, head);
    at(mesh(rbox(0.47, 0.47 - yb, 0.07, 0.03), M.hair), 0, (0.47 + yb) / 2, -0.2, head);
    for (const sd of [-1, 1]) at(mesh(rbox(0.045, 0.46 - yb - 0.02, 0.33, 0.015), M.hair), 0.235 * sd, (0.46 + yb + 0.02) / 2, -0.035, head);
    for (const sd of [-1, 1]) { const f = at(mesh(rbox(0.16, 0.13, 0.05, 0.02), M.hair), 0.135 * sd, 0.415, 0.2, head); f.rotation.z = 0.3 * sd; // fringe falling either side of the parting
      const f2 = at(mesh(rbox(0.07, 0.17 + 0.08 * hairLen, 0.05, 0.02), M.hair), 0.205 * sd, 0.37 - 0.04 * hairLen, 0.19, head); f2.rotation.z = 0.12 * sd; }
    const R5 = rng(seed + 21), geos = [], geosH = [];
    // top: flat locks fanning out from the centre parting and sloping down to the sides
    for (let i = 0; i < 14; i++) { const sd = i % 2 ? 1 : -1, z = -0.17 + (Math.floor(i / 2) / 6) * 0.34 + (R5() - 0.5) * 0.03;
      const g = RoundedBox(0.21, 0.035, 0.068 + R5() * 0.015); g.rotateZ(-0.3 * sd + (R5() - 0.5) * 0.06); g.translate(0.11 * sd, 0.482, z); (R5() < 0.4 ? geosH : geos).push(g); }
    // sides and back: locks hanging down, flicking out a little at the ends (windswept)
    for (let i = 0; i < 22; i++) { const u = R5(), side = R5() < 0.5 ? -1 : 1; let x, y, z, rz = 0, rx = 0;
      if (u < 0.6) { x = 0.247 * side; z = -0.19 + R5() * 0.3; y = yb + 0.1 + R5() * (0.3 - yb); rz = (0.12 + R5() * 0.12) * side; }
      else { x = (R5() - 0.5) * 0.42; z = -0.228; y = yb + 0.09 + R5() * (0.3 - yb); rx = -0.08 - R5() * 0.1; }
      const g = RoundedBox(0.055 + R5() * 0.025, 0.15 + R5() * 0.09, 0.055 + R5() * 0.02); g.rotateX(rx); g.rotateZ(rz); g.translate(x, y, z);
      (R5() < 0.35 ? geosH : geos).push(g); }
    head.add(mesh(mergeGeometries(geos), mat(hairColor, { rough: 0.85, flat: true }))); if (geosH.length) head.add(mesh(mergeGeometries(geosH), hl));
  } else if (hair === 'swept') { // combed straight back from the forehead with volume on top, over the collar at the back
    const hl = sm(highlight || shade(hairColor, 0.07), 0.8), yb = 0.08 + (1 - hairLen) * 0.12;
    at(mesh(rbox(0.47, 0.12, 0.44, 0.05), M.hair), 0, 0.455, -0.015, head);
    const q1 = at(mesh(rbox(0.45, 0.1, 0.26, 0.05), M.hair), 0, 0.495, 0.04, head); q1.rotation.x = -0.2; // quiff rising at the front, sloping back
    const q2 = at(mesh(rbox(0.43, 0.085, 0.09, 0.042), M.hair), 0, 0.52, 0.16, head); q2.rotation.x = -0.35;
    at(mesh(rbox(0.47, 0.48 - yb, 0.07, 0.03), M.hair), 0, (0.48 + yb) / 2, -0.205, head);
    const flick = at(mesh(rbox(0.46, 0.05, 0.08, 0.022), M.hair), 0, yb + 0.03, -0.222, head); flick.rotation.x = 0.35; // ends flicking over the collar
    for (const sd of [-1, 1]) { at(mesh(rbox(0.04, 0.2, 0.3, 0.015), M.hair), 0.232 * sd, 0.37, -0.05, head);
      for (let k = 0; k < 2; k++) { const sw = at(mesh(rbox(0.03, 0.035, 0.28 - k * 0.04, 0.012), hl), 0.25 * sd, 0.45 - k * 0.055, -0.03 - k * 0.02, head); sw.rotation.x = -0.22; } }
    const R6 = rng(seed + 31), geos = [];
    for (let i = 0; i < 5; i++) { const g = RoundedBox(0.04, 0.02, 0.2 + R6() * 0.06); g.rotateX(-0.2); g.translate(-0.15 + i * 0.075 + (R6() - 0.5) * 0.02, 0.538, 0.0); geos.push(g); }
    head.add(mesh(mergeGeometries(geos), hl));
  }
  if (parka && o.hood !== false) { // hood up around the head, framed by a fur ruff (hair stays hidden)
    const pm = sm(parka, 0.7), fm = mat(ruff, { rough: 0.95, flat: true });
    at(mesh(rbox(0.53, 0.07, 0.47, 0.03), pm), 0, 0.48, -0.02, head);
    at(mesh(rbox(0.53, 0.5, 0.06, 0.025), pm), 0, 0.24, -0.235, head);
    for (const sd of [-1, 1]) at(mesh(rbox(0.05, 0.5, 0.45, 0.02), pm), 0.258 * sd, 0.24, -0.02, head);
    const R7 = rng(seed + 41), geos = [];
    const ring = []; for (let i = 0; i < 20; i++) { const a = -0.1 + (i / 19) * (Math.PI + 0.2); ring.push([Math.cos(a) * 0.255, 0.22 + Math.sin(a) * 0.27]); }
    for (const [x, y] of ring) { const g = RoundedBox(0.09 + R7() * 0.03, 0.09 + R7() * 0.03, 0.08); g.rotateZ(R7()); g.translate(x, Math.max(0.03, y), 0.225); geos.push(g); }
    head.add(mesh(mergeGeometries(geos), fm));
  }
  if (swimcap) { // silicone swim cap over the top, back and sides of the head
    const cm = sm(swimcap, 0.35);
    at(mesh(rbox(0.47, 0.13, 0.44, 0.06), cm), 0, 0.43, -0.005, head);
    at(mesh(rbox(0.47, 0.22, 0.06, 0.03), cm), 0, 0.33, -0.2, head);
    for (const sd of [-1, 1]) at(mesh(rbox(0.04, 0.16, 0.36, 0.015), cm), 0.232 * sd, 0.36, -0.03, head);
  }
  if (goggles) { // a strap round the head and two dark lenses: 'down' over the eyes, 'up' on the forehead or hood
    const up = goggles === 'up', gy = up ? (parka ? 0.46 : 0.4) : 0.258, gz = up && parka ? 0.27 : 0.212, gw = parka ? 0.285 : 0.238;
    const lm = sm('#1d2a33', 0.15, { metal: 0.3 }), st = sm(up && parka ? '#2b2b2b' : (swimcap ? shade(swimcap, -0.25) : '#2b2b2b'), 0.6);
    const gog = at(new THREE.Group(), 0, gy, 0, head); P.gog = gog; P.gogY = { up: parka ? 0.46 : 0.4, down: 0.258 };
    for (const sd of [-1, 1]) { at(mesh(rbox(0.12, 0.075, 0.035, 0.015), lm, { cast: false }), 0.085 * sd, 0, gz, gog); at(mesh(rbox(0.025, 0.03, 0.4, 0.008), st, { cast: false }), gw * sd, 0, 0.0, gog); }
    at(mesh(rbox(0.05, 0.025, 0.03, 0.008), st, { cast: false }), 0, 0, gz, gog);
  }
  if (hair === 'curly') {
    const geos = [], base = new THREE.BoxGeometry(1, 1, 1);
    const R2 = rng(seed + 9);
    const pts = [];
    for (let i = 0; i < 520 && pts.length < 120; i++) {
      // pick a point on the upper head surface: top, sides and back above the ears, hairline above the brows
      const face = R2();
      let x, y, z;
      if (face < 0.34) { x = (R2() - 0.5) * 0.46; z = (R2() - 0.5) * 0.42; y = 0.45; }
      else if (face < 0.56) { x = (R2() < 0.5 ? -1 : 1) * 0.225; z = (R2() - 0.5) * 0.42; y = 0.26 + R2() * 0.2; if (z > 0.1 && y < 0.36) continue; }
      else if (face < 0.8) { z = -0.205; x = (R2() - 0.5) * 0.46; y = 0.14 + R2() * 0.32; }
      else { z = 0.205; x = (R2() - 0.5) * 0.46; y = 0.4 + R2() * 0.06; }
      if (pts.some(p => Math.hypot(p[0] - x, p[1] - y, p[2] - z) < 0.06)) continue;
      pts.push([x, y, z]);
    }
    for (const [x, y, z] of pts) {
      const sz = 0.085 + R2() * 0.045, g = base.clone();
      const out = V(x, y - 0.235, z).normalize().multiplyScalar(0.03);
      g.scale(sz, sz, sz); g.rotateX(R2() * 1.2); g.rotateY(R2() * 1.2); g.rotateZ(R2() * 1.2);
      g.translate(x + out.x, y + 0.02 + Math.max(0, out.y), z + out.z);
      geos.push(g);
    }
    const hm = mesh(mergeGeometries(geos), mat(hairColor, { rough: 0.85, flat: true })); head.add(hm);
    // a solid cap under the curls so no skin shows through the gaps
    at(mesh(rbox(0.455, 0.1, 0.415, 0.05), M.hair), 0, 0.42, -0.003, head);
    at(mesh(rbox(0.455, 0.25, 0.08, 0.04), M.hair), 0, 0.33, -0.17, head);
  } else if (hair === 'short' || hair === 'side' || hair === 'grey') {
    at(mesh(rbox(0.458, HB ? 0.08 : 0.09, 0.418, HB ? 0.039 : 0.045), M.hair), 0, HB ? 0.415 : 0.42, -0.002, head);
    at(mesh(rbox(0.458, 0.24, 0.07, 0.035), M.hair), 0, 0.32, -0.178, head);
    for (const s of [-1, 1]) at(mesh(rbox(0.03, 0.16, 0.26, 0.012), M.hair), 0.222 * s, 0.35, -0.06, head);
    if (hair === 'side') at(mesh(rbox(0.26, 0.07, 0.14, 0.03), M.hair), -0.07, 0.465, 0.12, head);
  }
  if (hair === 'cavalier') { // long loose curls to the collar and below, as worn at court
    at(mesh(rbox(0.468, 0.11, 0.43, 0.05), M.hair), 0, 0.435, -0.005, head); at(mesh(rbox(0.468, 0.44, 0.075, 0.035), M.hair), 0, 0.235, -0.2, head);
    const Rc = rng(seed + 51), gs = []; for (const sd of [-1, 1]) for (let r2 = 0; r2 < 3; r2++) for (let k = 0; k < 6; k++) { const g = RoundedBox(0.085 + Rc() * 0.02, 0.1, 0.1 + Rc() * 0.02); g.rotateZ((Rc() - 0.5) * 0.5); g.rotateY((Rc() - 0.5) * 0.6); g.translate(sd * (0.255 + 0.012 * k * 0.7 + (Rc() - 0.5) * 0.02), 0.41 - k * 0.075, -0.17 + r2 * 0.105); gs.push(g); }
    for (let i = 0; i < 6; i++) for (let k = 0; k < 3; k++) { const g = RoundedBox(0.09, 0.1, 0.08); g.rotateZ((Rc() - 0.5) * 0.6); g.translate(-0.2 + i * 0.08, 0.1 - k * 0.07, -0.235); gs.push(g); }
    for (const sd of [-1, 1]) { const f = RoundedBox(0.2, 0.075, 0.06); f.rotateZ(0.22 * sd); f.translate(0.115 * sd, 0.435, 0.195); gs.push(f); }
    head.add(mesh(mergeGeometries(gs), mat(hairColor, { rough: 0.85, flat: true })));
  }
  if (o.vandyke) { // a narrow pointed beard and an upturned moustache
    const vm = sm(o.vandyke, 0.9); at(mesh(rbox(0.07, 0.1, 0.03, 0.012), vm, { cast: false }), 0, 0.062, FZ + 0.008, head); at(mesh(rbox(0.045, 0.07, 0.03, 0.012), vm, { cast: false }), 0, 0.0, FZ + 0.004, head);
    for (const sd of [-1, 1]) { const m2 = at(mesh(rbox(0.075, 0.02, 0.022, 0.007), vm, { cast: false }), 0.038 * sd, 0.176, FZ + 0.008, head); m2.rotation.z = 0.28 * sd; }
  }
  if (o.coif) { // a white linen coif with a little hair showing at the forehead
    const cm = sm(o.coif, 0.95), ce = sm(shade(o.coif, -0.05), 0.95); at(mesh(rbox(0.49, 0.12, 0.36, 0.05), cm), 0, 0.455, -0.045, head); at(mesh(rbox(0.49, 0.36, 0.09, 0.04), cm), 0, 0.3, -0.2, head);
    for (const sd of [-1, 1]) at(mesh(rbox(0.04, 0.3, 0.31, 0.015), cm), 0.242 * sd, 0.31, -0.06, head); at(mesh(rbox(0.5, 0.045, 0.035, 0.014), ce), 0, 0.485, 0.13, head); for (const sd of [-1, 1]) at(mesh(rbox(0.045, 0.31, 0.035, 0.014), ce), 0.247 * sd, 0.32, 0.1, head);
  }
  if (hair === 'bun') { // short tousled hair with a fringe and a top knot
    at(mesh(rbox(0.462, 0.1, 0.422, 0.045), M.hair), 0, 0.425, -0.002, head);
    at(mesh(rbox(0.462, 0.26, 0.07, 0.035), M.hair), 0, 0.33, -0.18, head);
    for (const s of [-1, 1]) at(mesh(rbox(0.03, 0.17, 0.27, 0.012), M.hair), 0.224 * s, 0.355, -0.06, head);
    const R4 = rng(seed + 3), geos = [];
    for (let i = 0; i < 9; i++) { const g = RoundedBox(0.075 + R4() * 0.03, 0.075 + R4() * 0.03, 0.07); g.rotateZ((R4() - 0.5) * 0.6); g.translate(-0.2 + i * 0.05, 0.43 - Math.abs(i - 4) * 0.004 - R4() * 0.02, 0.19); geos.push(g); }
    for (let i = 0; i < (hat ? 0 : 12); i++) { const g = RoundedBox(0.09, 0.07 + R4() * 0.03, 0.09); g.rotateY(R4()); g.translate((R4() - 0.5) * 0.4, 0.47 + R4() * 0.02, (R4() - 0.5) * 0.36); geos.push(g); }
    head.add(mesh(mergeGeometries(geos), mat(hairColor, { rough: 0.85, flat: true })));
    if (hat) { at(mesh(RoundedBox(0.2, 0.17, 0.13), M.hair), 0, 0.32, -0.26, head); }   // pinned low at the back, under the hat
    else { const bun = at(mesh(RoundedBox(0.2, 0.17, 0.19), M.hair), 0, 0.57, -0.05, head); bun.rotation.y = 0.3;
    at(mesh(RoundedBox(0.12, 0.05, 0.12), M.hair), 0, 0.5, -0.05, head); }
  }
  if (beanie) { at(mesh(rbox(0.47, 0.16, 0.43, 0.06), sm(beanie, 0.95)), 0, 0.47, -0.005, head); at(mesh(rbox(0.48, 0.07, 0.44, 0.03), sm(shade(beanie, -0.06), 0.95)), 0, 0.39, -0.005, head); }
  if (hair === 'afro') { // big rounded afro built from chunky cubes, like the avatar
    const R3 = rng(seed + 5), geos = [], C = V(0, 0.4, -0.04), RX = 0.355, RY = 0.335, RZ = 0.335, c = 0.088;
    for (let ix = -5; ix <= 5; ix++) for (let iy = -4; iy <= 5; iy++) for (let iz = -5; iz <= 5; iz++) {
      const x = ix * c, y = C.y + iy * c, z = C.z + iz * c;
      const e = (x / RX) ** 2 + ((y - C.y) / RY) ** 2 + ((z - C.z) / RZ) ** 2;
      if (e > 1 || e < 0.42) continue;                         // a shell; the core is filled by a solid block
      if (z > 0.02 && y < 0.43) continue;                      // keep the face and forehead clear
      if (y < 0.16 && z > -0.12) continue;                     // nothing below the ears at the sides
      if (Math.abs(x) < 0.235 && y < 0.445 && z > -0.215 && y > 0.02) continue; // never inside the head
      const g = RoundedBox(c * (0.96 + R3() * 0.22), c * (0.96 + R3() * 0.22), c * (0.96 + R3() * 0.22));
      g.rotateX((R3() - 0.5) * 0.25); g.rotateY((R3() - 0.5) * 0.25); g.rotateZ((R3() - 0.5) * 0.25);
      g.translate(x + (R3() - 0.5) * 0.02, y + (R3() - 0.5) * 0.02, z + (R3() - 0.5) * 0.02);
      geos.push(g);
    }
    head.add(mesh(mergeGeometries(geos), mat(hairColor, { rough: 0.9, flat: true })));
    const core = at(mesh(new THREE.SphereGeometry(1, 16, 12), M.hair), C.x, C.y + 0.02, C.z - 0.01, head); core.scale.set(RX * 0.8, RY * 0.8, RZ * 0.8);
    at(mesh(rbox(0.452, 0.1, 0.24, 0.04), M.hair), 0, 0.42, -0.09, head);   // under the front curls
    at(mesh(rbox(0.455, 0.3, 0.08, 0.04), M.hair), 0, 0.3, -0.18, head);    // back of the head
    for (const s of [-1, 1]) at(mesh(rbox(0.03, 0.2, 0.2, 0.012), M.hair), 0.225 * s, 0.33, -0.08, head); // sideburns above the ears
  } else if (hair === 'bob' || hair === 'long') { // straight hair cut at the jaw or the shoulders
    const lo = hair === 'long' ? 0.03 : 0.12;
    at(mesh(rbox(0.47, HB ? 0.075 : 0.1, 0.43, HB ? 0.036 : 0.045), M.hair), 0, HB ? 0.4175 : 0.43, -0.005, head);
    at(mesh(rbox(0.47, 0.445 - lo, 0.06, 0.03), M.hair), 0, (0.445 + lo) / 2 + 0.02, -0.2, head);
    for (const s of [-1, 1]) at(mesh(rbox(0.04, 0.445 - lo, 0.36, 0.015), M.hair), 0.232 * s, (0.445 + lo) / 2 + 0.02, -0.03, head);
    at(mesh(rbox(0.47, 0.07, 0.05, 0.02), M.hair), 0, 0.42, 0.19, head); // fringe line
  } else if (hair === 'bald') {
    for (const s of [-1, 1]) at(mesh(rbox(0.03, 0.12, 0.24, 0.012), M.hair), 0.222 * s, 0.3, -0.07, head);
    at(mesh(rbox(0.458, 0.12, 0.04, 0.015), M.hair), 0, 0.29, -0.198, head);
  }
  if (hair === 'tonsure') { // a clerk's shaven crown with a ring of hair
    at(mesh(rbox(0.33, 0.05, 0.29, 0.022), sm(shade(skin, -0.03), 0.9)), 0, 0.447, 0, head);
    for (const s of [-1, 1]) at(mesh(rbox(0.036, 0.19, 0.34, 0.015), M.hair), 0.225 * s, 0.335, -0.03, head); at(mesh(rbox(0.468, 0.23, 0.05, 0.02), M.hair), 0, 0.315, -0.198, head); at(mesh(rbox(0.468, 0.075, 0.05, 0.02), M.hair), 0, 0.402, 0.186, head); for (const s of [-1, 1]) at(mesh(rbox(0.07, 0.06, 0.38, 0.022), M.hair), 0.19 * s, 0.43, 0, head); for (const q of [-1, 1]) at(mesh(rbox(0.4, 0.05, 0.075, 0.02), M.hair), 0, 0.436, 0.17 * q, head); }
  if (o.palla) { // a woman's veil over the hair and shoulders
    const vm = sm(o.palla, 0.94), vd = sm(o.pallb || shade(o.palla, -0.07), 0.94); at(mesh(rbox(0.5, 0.11, 0.45, 0.05), vm), 0, 0.445, -0.01, head); at(mesh(rbox(0.5, 0.52, 0.075, 0.035), vm), 0, 0.2, -0.212, head); for (const q of [-1, 1]) at(mesh(rbox(0.045, 0.44, 0.37, 0.02), vm), 0.24 * q, 0.235, -0.045, head); at(mesh(rbox(0.505, 0.035, 0.03, 0.012), vd, { cast: false }), 0, 0.41, 0.207, head); at(mesh(rbox(0.52, 0.12, 0.38, 0.05), vm), 0, 0.615, -0.01, body); at(mesh(rbox(0.5, 0.3, 0.045, 0.02), vm), 0, 0.5, -0.185, body); }
  if (hair === 'qcurls') { // Elizabeth's high-dressed red curls, pinned with pearls
    const Rq = rng(seed + 71), gs = []; for (let r2 = 0; r2 < 3; r2++) for (let i = 0; i < 11; i++) { const a = (i + 0.5 * (r2 % 2)) / 11 * Math.PI, g = new THREE.IcosahedronGeometry(0.062 + 0.012 * Rq(), 1); g.translate(Math.cos(a) * (0.235 - r2 * 0.045), 0.33 + Math.sin(a) * (0.12 + 0.05 * r2), 0.12 - r2 * 0.075); gs.push(g); } at(mesh(mergeGeometries(gs), M.hair), 0, 0, 0, head); at(mesh(rbox(0.46, 0.14, 0.4, 0.06), M.hair), 0, 0.43, -0.03, head); at(mesh(rbox(0.46, 0.3, 0.08, 0.035), M.hair), 0, 0.29, -0.19, head); for (const q of [-1, 1]) at(mesh(rbox(0.045, 0.16, 0.26, 0.02), M.hair), 0.228 * q, 0.35, -0.06, head); for (const [x, y] of [[-0.14, 0.44], [0, 0.475], [0.14, 0.44]]) at(mesh(new THREE.SphereGeometry(0.02, 6, 5), sm('#fbf6ea', 0.25), { cast: false }), x, y, 0.2, head);
  }
  if (hair === 'updo') { // about 1910: long hair pinned up into a soft roll all round, with a knot behind
    at(mesh(rbox(0.485, HB ? 0.095 : 0.14, 0.45, HB ? 0.046 : 0.06), M.hair), 0, HB ? 0.4075 : 0.43, -0.005, head); at(mesh(rbox(0.47, 0.25, 0.08, 0.035), M.hair), 0, 0.31, -0.19, head); for (const s of [-1, 1]) at(mesh(rbox(0.045, 0.2, 0.32, 0.02), M.hair), 0.232 * s, 0.33, -0.04, head); at(mesh(rbox(0.21, 0.17, 0.12, 0.05), M.hair), 0, 0.31, -0.265, head);
  }
  if (scarf) { // headscarf framing the face and resting on the shoulders
    const sc = sm(scarf, 0.9);
    at(mesh(rbox(0.5, 0.07, 0.46, 0.03), sc), 0, 0.475, -0.01, head);
    for (const s of [-1, 1]) at(mesh(rbox(0.035, 0.5, 0.46, 0.015), sc), 0.245 * s, 0.24, -0.01, head);
    at(mesh(rbox(0.5, 0.5, 0.035, 0.015), sc), 0, 0.24, -0.225, head);
    at(mesh(rbox(0.5, 0.06, 0.04, 0.02), sc), 0, 0.43, 0.215, head);
    at(mesh(rbox(0.5, 0.08, 0.04, 0.02), sc), 0, 0.03, 0.215, head);
    const drape = at(mesh(rbox(0.6, 0.12, 0.36, 0.05), sc), 0, -0.03, 0, head); drape.userData.cloth = true;
  }
  if (glasses) {
    const gm = sm('#1c1c1c', 0.35);
    for (const s of [-1, 1]) { const f = at(mesh(new THREE.TorusGeometry(0.05, 0.007, 4, 4), gm, { cast: false }), 0.09 * s, 0.255, 0.208, head); f.rotation.z = Math.PI / 4; f.scale.set(1.25, 1, 1); }
    at(mesh(box(0.05, 0.008, 0.008), gm, { cast: false }), 0, 0.262, 0.208, head);
  }
  if (headset) { // headband, ear cups and a boom microphone
    const hm = sm('#202226', 0.4);
    const band = at(mesh(new THREE.TorusGeometry(0.245, 0.014, 5, 16, Math.PI), hm), 0, 0.27, -0.02, head);
    for (const s of [-1, 1]) at(mesh(rbox(0.035, 0.1, 0.085, 0.015), hm), 0.24 * s, 0.24, -0.01, head);
    const boom = at(mesh(box(0.012, 0.012, 0.16), hm, { cast: false }), 0.2, 0.17, 0.1, head); boom.rotation.y = -0.5;
    at(mesh(rbox(0.03, 0.02, 0.03, 0.008), hm, { cast: false }), 0.15, 0.17, 0.205, head);
    P.headset = band;
  }
  if (o.bandage) { const bm = sm(o.bandage, 0.95), bs = sm(shade(o.bandage, -0.07), 0.95);
    if (o.bandHead !== false) { const w1 = at(mesh(rbox(0.478, 0.05, 0.438, 0.012), bm), 0, 0.383, -0.001, head); w1.rotation.z = 0.05; const w2 = at(mesh(rbox(0.484, 0.05, 0.444, 0.012), bs), 0, 0.42, -0.001, head); w2.rotation.z = -0.04; const w3 = at(mesh(rbox(0.49, 0.042, 0.45, 0.012), bm), 0, 0.452, -0.001, head); w3.rotation.z = 0.03; at(mesh(rbox(0.40, 0.085, 0.37, 0.02), bs), 0, 0.50, 0.0, head); at(mesh(rbox(0.13, 0.092, 0.374, 0.014), bm), 0.04, 0.501, 0.0, head); at(mesh(rbox(0.03, 0.15, 0.17, 0.012), bm), 0.228, 0.28, -0.02, head); }
    if (o.bandArm !== false) for (let i = 0; i < 6; i++) { const w = at(mesh(rbox(0.236 + (i % 2) * 0.006, 0.066, 0.276 + (i % 2) * 0.006, 0.014), i % 2 ? bs : bm), 0, -0.1 - i * 0.06, 0, P.arms[1].sh); w.rotation.z = i % 2 ? 0.07 : -0.05; } }
  // ---- hats ----
  if (hat) {
    const hatG = at(new THREE.Group(), 0, HB ? 0.472 : (hat === 'flatcap' || hat === 'peaked') && hair !== 'bald' && hair !== 'shaggy' ? 0.45 : 0.41, 0, head); P.hat = hatG;
    const hm = sm(hatColor, 0.9);
    if (hat === 'phryg') { // the pope's tall white cap of the time, long before the triple crown: a soft cone with a gold band
      const w = sm(hatColor, 0.85), au = sm(bandColor, 0.35, { metal: 0.55 }); const c1 = at(mesh(squareRim(new THREE.LatheGeometry([[0.264, 0], [0.262, 0.07], [0.25, 0.15], [0.226, 0.23], [0.188, 0.3], [0.13, 0.355], [0.062, 0.385], [0.0001, 0.392]].map(q => new THREE.Vector2(...q)), 40), 0.05, 0.3), w), 0, 0, 0, hatG); c1.scale.z = 0.92; const b = at(mesh(squareRim(new THREE.CylinderGeometry(0.268, 0.27, 0.055, 40), 1, 2), au, { cast: false }), 0, 0.03, 0, hatG); b.scale.z = 0.92; const st = at(mesh(rbox(0.045, 0.2, 0.02, 0.008), au, { cast: false }), 0, 0.142, 0.228, hatG); st.rotation.x = -0.2; for (let i = 0; i < 9; i++) { const a = (i - 4) * 0.33; at(mesh(new THREE.SphereGeometry(0.016, 8, 6), sm(i % 2 ? '#8a1e2a' : '#2f5e7a', 0.25), { cast: false }), Math.sin(a) * 0.27 * rimK(a), 0.03, Math.cos(a) * 0.27 * 0.92 * rimK(a), hatG); } if (o.lappets) for (const q of [-1, 1]) at(mesh(rbox(0.06, 0.34, 0.016, 0.006), w, { cast: false }), 0.08 * q, -0.15, -0.262, hatG);
    } else if (hat === 'spangen') { // a riveted iron helmet of plates and bands
      const ir = sm('#8a8f94', 0.4, { metal: 0.65 }), bz = sm('#a8843c', 0.4, { metal: 0.6 }); const c = at(mesh(new THREE.ConeGeometry(0.275, 0.33, 32, 6), ir), 0, 0.17, -0.002, hatG); c.scale.z = 0.94; const p = c.geometry.attributes.position; for (let i = 0; i < p.count; i++) { const y = p.getY(i) / 0.33 + 0.5, r2 = Math.hypot(p.getX(i), p.getZ(i)); if (r2 > 1e-4) { const k = 0.275 * Math.sqrt(Math.max(0, 1 - y * y * 0.98)) / r2; p.setX(i, p.getX(i) * k); p.setZ(i, p.getZ(i) * k); } } squareRim(c.geometry, -0.12, 0.08); const b = at(mesh(squareRim(new THREE.CylinderGeometry(0.284, 0.286, 0.06, 40), 1, 2), bz), 0, 0.02, -0.002, hatG); b.scale.z = 0.94; for (let i = 0; i < 4; i++) { const g = at(new THREE.Group(), 0, 0, 0, hatG); g.rotation.y = i * Math.PI / 2; const q = at(mesh(new THREE.TorusGeometry(0.276, 0.018, 5, 12, Math.PI / 2), bz, { cast: false }), 0, 0.012, 0, g); q.scale.set(1, 1.16, 1.4); } at(mesh(new THREE.SphereGeometry(0.028, 8, 6), bz), 0, 0.335, 0, hatG); at(mesh(rbox(0.05, 0.11, 0.022, 0.008), bz, { cast: false }), 0, -0.035, 0.262, hatG); for (const q of [-1, 1]) at(mesh(rbox(0.03, 0.2, 0.15, 0.012), ir), 0.247 * q, -0.1, 0.02, hatG);
    } else if (hat === 'slouch') {
      const crown = at(mesh(new THREE.CylinderGeometry(0.22, 0.29, 0.17, 14), hm), 0, 0.095, 0, hatG); crown.scale.z = 0.92;
      at(mesh(new THREE.BoxGeometry(0.05, 0.02, 0.3), sm(shade(hatColor, -0.08))), 0, 0.182, 0, hatG);
      const band = at(mesh(new THREE.CylinderGeometry(0.296, 0.3, 0.065, 14), sm(bandColor, 0.9)), 0, 0.03, 0, hatG); band.scale.z = 0.92;
      for (const [name, shape, cut] of hatGeoms('slouch')) {
        const g = new THREE.ExtrudeGeometry(shape, { depth: 0.02, bevelEnabled: false, curveSegments: 4 });
        g.rotateX(Math.PI / 2); // shape (x, y) -> (x, z)
        if (name === 'brim') at(mesh(g, hm), 0, 0.01, 0, hatG);
        else { const f = at(new THREE.Group(), cut, 0.0, 0, hatG); const m = at(mesh(g, hm), 0, 0, 0, f); f.rotation.z = 1.35;
          const badge = at(mesh(rbox(0.06, 0.05, 0.015, 0.006), sm('#c9a640', 0.3, { metal: 0.6 }), { cast: false }), 0.07, -0.022, 0, f); badge.rotation.x = Math.PI / 2; }
      }
    } else if (hat === 'capotain') { // the tall-crowned felt hat of the 1640s: a tapering crown, a plain ribbon band (no buckle: that is a later myth), a flat brim
      const crown = at(mesh(new THREE.CylinderGeometry(0.17, 0.262, 0.31, 16), hm), 0, 0.165, -0.005, hatG); crown.scale.z = 0.94;
      at(mesh(new THREE.CylinderGeometry(0.252, 0.268, 0.05, 16), sm(bandColor, 0.75)), 0, 0.035, -0.005, hatG).scale.z = 0.945;
      const brim = at(mesh(new THREE.CylinderGeometry(0.43, 0.44, 0.022, 22), hm), 0, 0.004, 0, hatG); brim.scale.z = 0.95; hatG.rotation.x = -0.03;
    } else if (hat === 'cavalier') { // a broad soft brim pinned up on one side, with an ostrich plume
      const crown = at(mesh(new THREE.CylinderGeometry(0.215, 0.265, 0.2, 16), hm), 0, 0.105, 0, hatG); crown.scale.z = 0.94; at(mesh(new THREE.CylinderGeometry(0.262, 0.271, 0.05, 16), sm(bandColor, 0.6)), 0, 0.035, 0, hatG).scale.z = 0.945;
      const bg = new THREE.CylinderGeometry(0.5, 0.5, 0.02, 28, 3), bp = bg.attributes.position; for (let i = 0; i < bp.count; i++) { const x = bp.getX(i), z = bp.getZ(i), u = Math.max(0, x - 0.2); bp.setY(i, bp.getY(i) + Math.min(0.2, u * u * 2.4) + 0.05 * Math.max(0, z - 0.1)); } bg.computeVertexNormals(); const brim = at(mesh(bg, hm), 0, 0.006, 0, hatG); brim.scale.z = 0.9;
      const pl = [], pm = sm(o.plume || '#e8e0d0', 0.95); for (let i = 0; i < 9; i++) { const u = i / 8, g = RoundedBox(0.1 + 0.05 * Math.sin(u * 3), 0.07, 0.11); g.rotateZ(u * 1.2); g.translate(0.21 + 0.03 * Math.sin(u * 2), 0.09 + 0.16 * Math.sin(u * 2.6), 0.14 - u * 0.55); pl.push(g); } at(mesh(mergeGeometries(pl), pm), 0, 0, 0, hatG);
    } else if (hat === 'lobster') { // the lobster-tailed pot of Parliament's horse: a ribbed skull, a peak, three face bars, a jointed neck guard
      const st = sm(hatColor, 0.38, { metal: 0.7 }), sd2 = sm(shade(hatColor, -0.1), 0.42, { metal: 0.7 }); const dome = at(mesh(new THREE.SphereGeometry(0.285, 16, 8, 0, Math.PI * 2, 0, Math.PI / 2), st), 0, -0.02, -0.01, hatG); dome.scale.set(1, 0.92, 1.0);
      for (const a of [-0.6, 0, 0.6]) { const rg = at(mesh(new THREE.TorusGeometry(0.287, 0.011, 4, 14, Math.PI), sd2, { cast: false }), 0, -0.02, -0.01, hatG); rg.scale.y = 0.93; rg.rotation.y = Math.PI / 2; rg.rotation.z = 0; rg.rotation.order = 'ZYX'; rg.rotation.z = a * 0.9; }
      at(mesh(new THREE.CylinderGeometry(0.288, 0.292, 0.05, 18), sd2), 0, -0.03, -0.01, hatG); const pk = at(mesh(rbox(0.44, 0.02, 0.13, 0.008), st), 0, -0.02, 0.32, hatG); pk.rotation.x = 0.12;
      for (const x of [-0.12, 0, 0.12]) at(mesh(box(0.013, 0.3, 0.013), sd2, { cast: false }), x, -0.185, 0.335 - Math.abs(x) * 0.1, hatG); at(mesh(box(0.27, 0.013, 0.013), sd2, { cast: false }), 0, -0.33, 0.33, hatG);
      for (let i = 0; i < 3; i++) { const n = at(mesh(rbox(0.46 - i * 0.02, 0.085, 0.03, 0.01), i % 2 ? sd2 : st), 0, -0.09 - i * 0.07, -0.28 - i * 0.03, hatG); n.rotation.x = 0.4; } for (const s of [-1, 1]) at(mesh(rbox(0.025, 0.26, 0.15, 0.01), st), 0.252 * s, -0.16, 0.04, hatG);
    } else if (hat === 'flatcap' && o.ncap) { // a newsboy cap: eight soft panels, a button, a short peak
      const cr = at(mesh(new THREE.CylinderGeometry(0.315, 0.27, 0.09, 8), hm), 0, 0.05, -0.012, hatG); cr.scale.z = 0.96; const tp = at(mesh(new THREE.CylinderGeometry(0.09, 0.315, 0.06, 8), sm(shade(hatColor, 0.03), 0.95)), 0, 0.125, -0.012, hatG); tp.scale.z = 0.96; at(mesh(new THREE.CylinderGeometry(0.026, 0.026, 0.02, 8), sm(shade(hatColor, -0.06))), 0, 0.162, -0.012, hatG); const v = at(mesh(rbox(0.34, 0.022, 0.15, 0.01), sm(shade(hatColor, -0.04))), 0, 0.0, 0.285, hatG); v.rotation.x = 0.2;
    } else if (hat === 'flatcap') { // the statute cap: a knitted wool cap with a flat round crown and a narrow brim
      at(mesh(new THREE.CylinderGeometry(0.29, 0.262, 0.075, 18), hm), 0, 0.075, -0.008, hatG).scale.z = 0.95; at(mesh(new THREE.CylinderGeometry(0.2, 0.29, 0.03, 18), sm(shade(hatColor, 0.02), 0.95)), 0, 0.127, -0.008, hatG).scale.z = 0.95; at(mesh(new THREE.CylinderGeometry(0.262, 0.262, 0.06, 18), sm(shade(hatColor, -0.04), 0.95)), 0, 0.01, -0.005, hatG).scale.z = 0.93; at(mesh(new THREE.CylinderGeometry(0.335, 0.34, 0.02, 20), hm), 0, 0.03, 0, hatG).scale.z = 0.94;
    } else if (hat === 'bonnet') { // a courtier's velvet bonnet: a gathered crown, a jewelled band, a curled ostrich feather
      const cr = at(mesh(new THREE.SphereGeometry(0.29, 16, 8, 0, Math.PI * 2, 0, Math.PI / 2), hm), 0, 0.03, -0.01, hatG); cr.scale.set(1, 0.6, 0.94); at(mesh(new THREE.CylinderGeometry(0.284, 0.284, 0.045, 18), sm(bandColor, 0.4)), 0, 0.035, -0.005, hatG).scale.z = 0.945; at(mesh(new THREE.CylinderGeometry(0.36, 0.365, 0.02, 20), hm), 0, 0.008, 0, hatG).scale.z = 0.94; for (let i = 0; i < 7; i++) { const a = -1.2 + i * 0.4; at(mesh(new THREE.SphereGeometry(0.016, 6, 5), sm(i % 2 ? '#fbf6ea' : '#9a1e2a', 0.25), { cast: false }), Math.sin(a) * 0.288, 0.037, Math.cos(a) * 0.272 - 0.005, hatG); }
      const pl = []; for (let i = 0; i < 9; i++) { const u = i / 8, g = RoundedBox(0.085 + 0.05 * Math.sin(u * 3), 0.07, 0.1); g.rotateZ(u * 1.0); g.translate(0.26 + 0.05 * Math.sin(u * 2.2), 0.08 + 0.17 * Math.sin(u * 2.5), 0.1 - u * 0.44); pl.push(g); } at(mesh(mergeGeometries(pl), sm(o.plume || '#f4ecdc', 0.95)), 0, 0, 0, hatG);
    } else if (hat === 'frhood') { // the French hood: a crescent set back on the hair, edged with gold and pearls, a veil behind
      const cres = new THREE.TorusGeometry(0.265, 0.035, 6, 22, Math.PI), c = at(mesh(cres, hm), 0, -0.1, -0.03, hatG); c.scale.set(0.98, 0.98, 1.6); const e = at(mesh(new THREE.TorusGeometry(0.262, 0.014, 5, 24, Math.PI), sm(bandColor, 0.35)), 0, -0.1, 0.028, hatG); void e; for (let i = 1; i < 12; i++) { const a = i / 12 * Math.PI; at(mesh(new THREE.SphereGeometry(0.014, 6, 5), sm('#fbf6ea', 0.25), { cast: false }), Math.cos(a) * 0.262, -0.1 + Math.sin(a) * 0.262, 0.045, hatG); } at(mesh(rbox(0.46, 0.5, 0.05, 0.02), hm), 0, -0.13, -0.265, hatG);
    } else if (hat === 'crownq') { // a small jewelled crown
      const gm = sm('#d8b04a', 0.28, { metal: 0.7 }); at(mesh(new THREE.CylinderGeometry(0.185, 0.175, 0.055, 18), gm), 0, 0.12, -0.01, hatG); for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4; const c = at(mesh(new THREE.ConeGeometry(0.032, 0.1, 4), gm), Math.sin(a) * 0.176, 0.19, Math.cos(a) * 0.176 - 0.01, hatG); c.rotation.y = a; at(mesh(new THREE.SphereGeometry(0.018, 6, 5), sm(i % 2 ? '#fbf6ea' : '#a81e2c', 0.25), { cast: false }), Math.sin(a) * 0.186, 0.12, Math.cos(a) * 0.186 - 0.01, hatG); at(mesh(new THREE.SphereGeometry(0.016, 6, 5), sm('#fbf6ea', 0.25), { cast: false }), Math.sin(a) * 0.176, 0.245, Math.cos(a) * 0.176 - 0.01, hatG); }
    } else if (hat === 'capp') { // the Florentine cappuccio: a stuffed roll round the head, a soft crest falling to one side
      const r1 = at(mesh(new THREE.TorusGeometry(0.235, 0.068, 8, 20), hm), 0, 0.045, -0.005, hatG); r1.rotation.x = Math.PI / 2; at(mesh(new THREE.SphereGeometry(0.22, 12, 7, 0, Math.PI * 2, 0, Math.PI / 2), sm(shade(hatColor, -0.03), 0.92)), 0, 0.05, 0, hatG).scale.y = 0.6; const f = at(mesh(rbox(0.05, 0.4, 0.2, 0.022), sm(shade(hatColor, -0.02), 0.92)), 0.325, -0.1, -0.06, hatG); f.rotation.z = 0.1;
    } else if (hat === 'circlet') { // a gold band with pearls over netted hair
      at(mesh(new THREE.TorusGeometry(0.262, 0.018, 6, 24), sm(hatColor, 0.3, { metal: 0.6 })), 0, 0.03, -0.005, hatG).rotation.x = Math.PI / 2; for (let i = 0; i < 9; i++) { const a = -1.4 + i * 0.35; at(mesh(new THREE.SphereGeometry(0.02, 6, 5), sm('#fbf6ea', 0.25), { cast: false }), Math.sin(a) * 0.276, 0.035, Math.cos(a) * 0.272, hatG); }
    } else if (hat === 'montero') { // a soldier's or countryman's soft cap with a turned-up flap all round
      at(mesh(rbox(0.46, 0.2, 0.42, 0.09), hm), 0, 0.09, -0.005, hatG); at(mesh(rbox(0.5, 0.11, 0.46, 0.035), sm(shade(hatColor, 0.05), 0.92)), 0, 0.02, -0.005, hatG);
    } else if (hat === 'hood') { // a wool hood for the cold
      at(mesh(rbox(0.52, 0.12, 0.46, 0.05), hm), 0, 0.07, -0.02, hatG); at(mesh(rbox(0.52, 0.44, 0.07, 0.03), hm), 0, -0.15, -0.235, hatG); for (const s of [-1, 1]) at(mesh(rbox(0.045, 0.42, 0.4, 0.018), hm), 0.256 * s, -0.15, -0.03, hatG); at(mesh(rbox(0.64, 0.11, 0.42, 0.045), hm), 0, -0.4, -0.01, hatG);
    } else if (hat === 'felt') {
      const crown = at(mesh(new THREE.CylinderGeometry(0.235, 0.29, 0.19, 14), hm), 0, 0.105, 0, hatG); crown.scale.z = 0.93;
      at(mesh(new THREE.BoxGeometry(0.06, 0.02, 0.26), sm(shade(hatColor, -0.08))), 0, 0.2, 0.0, hatG);
      const band = at(mesh(new THREE.CylinderGeometry(0.293, 0.297, 0.05, 14), sm(bandColor, 0.9)), 0, 0.035, 0, hatG); band.scale.z = 0.93;
      const brim = at(mesh(o.fed ? new THREE.CylinderGeometry(0.372, 0.382, 0.022, 22) : new THREE.CylinderGeometry(0.44, 0.47, 0.025, 20), hm), 0, 0.012, 0, hatG); brim.scale.z = o.fed ? 1.02 : 0.92; if (o.fed) hatG.rotation.x = 0.05;
    } else if (hat === 'softcap') { // 1970s soft worker's cap: a rounded crown, slightly wider at the top, and a short stiff visor
      at(mesh(rbox(0.47, 0.15, 0.45, 0.06), hm), 0, 0.05, -0.005, hatG);
      at(mesh(rbox(0.5, 0.06, 0.47, 0.03), hm), 0, 0.12, -0.01, hatG);
      at(mesh(rbox(0.475, 0.035, 0.455, 0.012), sm(shade(hatColor, -0.06), 0.9)), 0, -0.02, -0.005, hatG);
      const v = at(mesh(rbox(0.36, 0.022, 0.14, 0.01), sm(shade(hatColor, -0.05), 0.85)), 0, -0.03, 0.27, hatG); v.rotation.x = 0.18;
    } else if (hat === 'peaked') { // 1940s officer's peaked cap: a flat round top over a band, a short black visor and a gold badge
      const top = at(mesh(new THREE.CylinderGeometry(0.31, 0.27, 0.07, 18), hm), 0, 0.1, -0.01, hatG); top.scale.z = 0.94;
      const band = at(mesh(new THREE.CylinderGeometry(0.262, 0.258, 0.08, 18), sm(bandColor, 0.85)), 0, 0.03, 0, hatG); band.scale.z = 0.92;
      const v = at(mesh(rbox(0.34, 0.02, 0.14, 0.008), sm('#121212', 0.3)), 0, -0.005, 0.25, hatG); v.rotation.x = 0.28;
      at(mesh(rbox(0.07, 0.06, 0.015, 0.006), sm('#c9a640', 0.3, { metal: 0.6 }), { cast: false }), 0, 0.05, 0.245, hatG);
    } else if (hat === 'sdcap') { // British 1914 service-dress cap: a stiff khaki top, a band, a brown leather peak and a small brass badge
      const top = at(mesh(new THREE.CylinderGeometry(0.3, 0.27, 0.075, 18), hm), 0, 0.1, -0.01, hatG); top.scale.z = 0.94;
      const band = at(mesh(new THREE.CylinderGeometry(0.262, 0.258, 0.085, 18), sm(bandColor, 0.88)), 0, 0.03, 0, hatG); band.scale.z = 0.92;
      const v = at(mesh(rbox(0.34, 0.02, 0.15, 0.008), sm(visor, 0.4)), 0, -0.005, 0.255, hatG); v.rotation.x = 0.3;
      at(mesh(rbox(0.05, 0.05, 0.012, 0.006), sm('#b8963c', 0.3, { metal: 0.6 }), { cast: false }), 0, 0.055, 0.245, hatG);
    } else if (hat === 'pickel') { // German 1914 spiked helmet under its field-grey cloth cover: a tall dome, a front peak, a neck guard, the spike
      const dome = at(mesh(new THREE.SphereGeometry(0.27, 16, 8, 0, Math.PI * 2, 0, Math.PI / 2), hm), 0, -0.01, -0.005, hatG); dome.scale.set(1, 1.12, 1.06);
      at(mesh(new THREE.CylinderGeometry(0.272, 0.276, 0.05, 16), hm), 0, 0.0, -0.005, hatG).scale.z = 1.06;
      const v = at(mesh(rbox(0.32, 0.016, 0.08, 0.006), sm('#3a3028', 0.45)), 0, 0.01, 0.265, hatG); v.rotation.x = 0.15;
      const ng = at(mesh(rbox(0.42, 0.02, 0.16, 0.008), hm), 0, -0.03, -0.27, hatG); ng.rotation.x = -0.5;
      at(mesh(new THREE.CylinderGeometry(0.045, 0.06, 0.05, 8), hm), 0, 0.31, -0.005, hatG);
      at(mesh(new THREE.ConeGeometry(0.03, 0.12, 8), sm('#4a4a44', 0.4, { metal: 0.5 })), 0, 0.39, -0.005, hatG);
    } else if (hat === 'mutze') { // German field cap: no peak, a soft field-grey crown over a red band
      const crown = at(mesh(new THREE.CylinderGeometry(0.285, 0.262, 0.1, 18), hm), 0, 0.085, -0.005, hatG); crown.scale.z = 0.93;
      const band = at(mesh(new THREE.CylinderGeometry(0.264, 0.262, 0.07, 18), sm(bandColor, 0.85)), 0, 0.01, 0, hatG); band.scale.z = 0.92;
    } else if (hat === 'brodie') { // British steel helmet: a shallow dome on a wide flat brim, with a chin strap
      const dome = at(mesh(new THREE.SphereGeometry(0.27, 14, 7, 0, Math.PI * 2, 0, Math.PI / 2), hm), 0, 0.0, 0, hatG); dome.scale.set(1, 0.62, 0.96);
      const brim = at(mesh(new THREE.CylinderGeometry(0.4, 0.42, 0.02, 18), hm), 0, 0.0, 0, hatG); brim.scale.z = 0.94;
      for (const s of [-1, 1]) at(mesh(box(0.015, 0.3, 0.03), sm('#4a3a26', 0.8), { cast: false }), 0.225 * s, -0.2, 0.02, hatG);
    } else if (hat === 'm1') { // US M1 steel helmet (in use into the 1980s): a deep rounded dome with a rolled rim and a chin strap
      const dome = at(mesh(new THREE.SphereGeometry(0.3, 16, 8, 0, Math.PI * 2, 0, Math.PI / 2), hm), 0, -0.075, 0, hatG); dome.scale.set(1, 0.8, 0.97);
      const rim = at(mesh(new THREE.TorusGeometry(0.3, 0.018, 5, 20), hm), 0, -0.075, 0, hatG); rim.rotation.x = Math.PI / 2; rim.scale.y = 0.97;
      for (const s of [-1, 1]) at(mesh(box(0.015, 0.24, 0.03), sm('#3a3a26', 0.8), { cast: false }), 0.232 * s, -0.2, 0.03, hatG);
    } else if (hat === 'beret') { // a soft flat cap, pulled down to one side
      const b = at(mesh(new THREE.CylinderGeometry(0.29, 0.25, 0.08, 16), hm), 0.03, 0.02, 0, hatG); b.scale.z = 0.95; b.rotation.z = -0.12;
      at(mesh(new THREE.CylinderGeometry(0.012, 0.012, 0.04, 6), hm), 0.035, 0.075, 0, hatG);
    } else if (hat === 'kepi') { // 1920s khaki kepi: a stiff crown leaning forward, a flat top, a short visor and a chin strap
      const crown = at(mesh(new THREE.CylinderGeometry(0.235, 0.262, 0.2, 16), hm), 0, 0.08, -0.01, hatG); crown.scale.z = 0.92; crown.rotation.x = 0.1;
      const band = at(mesh(new THREE.CylinderGeometry(0.266, 0.266, 0.06, 16), sm(bandColor, 0.85)), 0, 0.01, 0, hatG); band.scale.z = 0.93;
      const v = at(mesh(rbox(0.3, 0.02, 0.12, 0.008), sm('#1e1a16', 0.35)), 0, -0.012, 0.245, hatG); v.rotation.x = 0.3;
      at(mesh(rbox(0.3, 0.018, 0.012, 0.005), sm('#2a2018', 0.5), { cast: false }), 0, 0.03, 0.247, hatG);
    } else if (hat === 'flatcap') { // 1910s cloth flat cap: a low crown pulled forward over a short stiff peak
      const cr = at(mesh(rbox(0.5, 0.1, 0.5, 0.045), hm), 0, 0.04, 0.02, hatG); cr.rotation.x = 0.1;
      at(mesh(rbox(0.46, 0.05, 0.44, 0.02), sm(shade(hatColor, -0.04), 0.9)), 0, -0.005, -0.01, hatG);
      const pk = at(mesh(rbox(0.4, 0.022, 0.13, 0.01), sm(shade(hatColor, -0.07), 0.9)), 0, -0.01, 0.27, hatG); pk.rotation.x = 0.22;
      at(mesh(cyl(0.022, 0.022, 0.012, 8), sm(shade(hatColor, -0.1), 0.9), { cast: false }), 0, 0.1, 0.12, hatG);
    } else if (hat === 'bowler') { // a hard round-crowned bowler with a narrow curled brim
      const dome = at(mesh(new THREE.SphereGeometry(0.255, 16, 8, 0, Math.PI * 2, 0, Math.PI / 2), hm), 0, 0.04, 0, hatG); dome.scale.set(1, 0.9, 0.95);
      at(mesh(cyl(0.258, 0.26, 0.05, 16), sm(bandColor, 0.6)), 0, 0.03, 0, hatG).scale.z = 0.95;
      const brim = at(mesh(new THREE.TorusGeometry(0.31, 0.03, 5, 20), hm), 0, 0.0, 0, hatG); brim.rotation.x = Math.PI / 2; brim.scale.set(1, 0.92, 0.6);
      at(mesh(cyl(0.33, 0.33, 0.015, 20), hm), 0, -0.005, 0, hatG).scale.z = 0.92;
    } else if (hat === 'custodian') { // police custodian helmet: a tall domed shell with a comb, a small badge and a narrow brim
      const shell = at(mesh(new THREE.SphereGeometry(0.27, 16, 10, 0, Math.PI * 2, 0, Math.PI / 2), hm), 0, 0.0, -0.01, hatG); shell.scale.set(0.98, 1.55, 1.08);
      at(mesh(cyl(0.275, 0.29, 0.08, 16), hm), 0, 0.01, -0.01, hatG).scale.z = 1.08;
      const comb = at(mesh(rbox(0.04, 0.05, 0.42, 0.015), sm(shade(hatColor, -0.06), 0.8)), 0, 0.42, -0.01, hatG); comb.scale.y = 1;
      at(mesh(cyl(0.025, 0.035, 0.05, 8), sm('#c9c4b8', 0.3, { metal: 0.7 })), 0, 0.455, -0.01, hatG);
      const badge = at(mesh(rbox(0.09, 0.11, 0.015, 0.01), sm('#d8d4c8', 0.3, { metal: 0.7 }), { cast: false }), 0, 0.17, 0.285, hatG); badge.rotation.x = -0.25;
      const brim = at(mesh(cyl(0.33, 0.34, 0.018, 18), hm), 0, -0.02, -0.01, hatG); brim.scale.z = 1.05;
    } else if (hat === 'brass' || hat === 'leather') { // fireman's helmet (British brass, or the American black leather): a dome with a high crest, a front peak and a long neck guard
      const br = hat === 'leather' ? sm('#1a1614', 0.4) : sm('#d4a640', 0.25, { metal: 0.85 }), brd = hat === 'leather' ? sm('#0e0c0a', 0.45) : sm('#b8892e', 0.3, { metal: 0.85 });
      const dome = at(mesh(new THREE.SphereGeometry(0.27, 16, 8, 0, Math.PI * 2, 0, Math.PI / 2), br), 0, 0.0, -0.01, hatG); dome.scale.set(1, 1.15, 1.08);
      at(mesh(cyl(0.272, 0.278, 0.05, 16), brd), 0, 0.0, -0.01, hatG).scale.z = 1.08;
      const crest = new THREE.Shape([new THREE.Vector2(-0.26, 0.02), new THREE.Vector2(-0.18, 0.2), new THREE.Vector2(0.05, 0.27), new THREE.Vector2(0.22, 0.16), new THREE.Vector2(0.24, 0.02)]);
      const cg = new THREE.ExtrudeGeometry(crest, { depth: 0.035, bevelEnabled: false }); cg.rotateY(-Math.PI / 2); cg.translate(0.0175, 0.22, 0);
      at(mesh(cg, brd), 0, 0, -0.01, hatG);
      const pk = at(mesh(rbox(0.36, 0.018, 0.13, 0.008), br), 0, -0.01, 0.29, hatG); pk.rotation.x = 0.3;
      const ng = at(mesh(rbox(0.48, 0.02, 0.22, 0.01), br), 0, -0.06, -0.28, hatG); ng.rotation.x = -0.45;
    } else if (hat === 'straw') { // plain wide-brim straw sun hat
      const crown = at(mesh(new THREE.CylinderGeometry(0.22, 0.27, 0.14, 12), hm), 0, 0.08, 0, hatG); crown.scale.z = 0.93;
      const band = at(mesh(new THREE.CylinderGeometry(0.272, 0.275, 0.04, 12), sm(bandColor, 0.9)), 0, 0.03, 0, hatG); band.scale.z = 0.93;
      const brim = at(mesh(new THREE.CylinderGeometry(0.47, 0.5, 0.022, 18), hm), 0, 0.01, 0, hatG); brim.scale.z = 0.93;
    } else if (hat === 'boater') { // a stiff straw boater: a flat crown, a ribbon and a flat brim
      at(mesh(cyl(0.245, 0.25, 0.13, 18), hm), 0, 0.07, 0, hatG).scale.z = 0.92;
      at(mesh(cyl(0.256, 0.256, 0.055, 18), sm(bandColor, 0.7)), 0, 0.045, 0, hatG).scale.z = 0.925;
      at(mesh(cyl(0.375, 0.375, 0.02, 22), hm), 0, 0.0, 0, hatG).scale.z = 0.93;
    } else if (hat === 'cloche') { // a deep felt cloche of the 1920s: a bell pulled low over the hair, a turned-down brim, a ribbon and a bow
      at(mesh(rbox(0.5, 0.2, 0.47, 0.085), hm), 0, 0.055, -0.005, hatG); at(mesh(rbox(0.42, 0.1, 0.39, 0.05), hm), 0, 0.155, -0.012, hatG); at(mesh(rbox(0.512, 0.05, 0.482, 0.02), sm(bandColor, 0.8)), 0, 0.0, -0.005, hatG); at(mesh(rbox(0.56, 0.03, 0.53, 0.014), hm), 0, -0.036, 0.004, hatG); at(mesh(rbox(0.03, 0.08, 0.1, 0.012), sm(bandColor, 0.8)), 0.262, 0.01, 0.06, hatG);
    } else if (hat === 'lady' && o.tilt) { // a small 1930s summer hat worn at a slant: a shallow crown, a narrow brim, a ribbon and a flower
      const tl = new THREE.Group(); hatG.add(tl); tl.rotation.set(0.07, 0, -0.1); at(mesh(cyl(0.2, 0.25, 0.1, 16), hm), 0, 0.065, -0.01, tl).scale.z = 0.92; at(mesh(cyl(0.256, 0.256, 0.036, 16), sm(bandColor, 0.7)), 0, 0.03, -0.01, tl).scale.z = 0.925; at(mesh(cyl(0.33, 0.34, 0.018, 22), hm), 0, 0.004, 0.01, tl).scale.z = 0.95; for (let i = 0; i < 5; i++) { const a = i * 1.257; at(mesh(new THREE.SphereGeometry(0.026, 7, 5), sm(bandColor, 0.85), { cast: false }), 0.235 + 0.012, 0.06 + 0.032 * Math.sin(a), 0.08 + 0.032 * Math.cos(a), tl); } at(mesh(new THREE.SphereGeometry(0.02, 7, 5), sm('#e8c060', 0.7), { cast: false }), 0.262, 0.06, 0.08, tl);
    } else if (hat === 'lady') { // a lady's trimmed hat of the 1890s: a tilted brim, a low crown, ribbon and a plume
      const tilt = new THREE.Group(); hatG.add(tilt); tilt.rotation.x = 0.08;
      at(mesh(cyl(0.2, 0.235, 0.13, 14), hm), 0, 0.08, -0.01, tilt).scale.z = 0.92; at(mesh(cyl(0.243, 0.243, 0.045, 14), sm(bandColor, 0.7)), 0, 0.035, -0.01, tilt).scale.z = 0.925;
      at(mesh(cyl(0.38, 0.4, 0.02, 20), hm), 0, 0.005, 0, tilt).scale.z = 0.9;
      const pl = at(mesh(new THREE.SphereGeometry(0.1, 10, 8), sm(bandColor, 0.95)), 0.14, 0.17, -0.02, tilt); pl.scale.set(0.55, 1.3, 1.1); pl.rotation.z = -0.35; at(mesh(new THREE.SphereGeometry(0.055, 8, 6), sm(shade(bandColor, 0.12), 0.9)), 0.12, 0.09, 0.16, tilt);
    } else if (hat === 'tophat') { // a gentleman's tall silk top hat with a band and a narrow brim
      const crown = at(mesh(cyl(0.245, 0.235, 0.36, 16), hm), 0, 0.18, 0, hatG); crown.scale.z = 0.9;
      at(mesh(cyl(0.24, 0.24, 0.06, 16), sm(bandColor, 0.6)), 0, 0.04, 0, hatG).scale.z = 0.905;
      const brim = at(mesh(cyl(0.36, 0.37, 0.022, 20), hm), 0, 0.0, 0, hatG); brim.scale.z = 0.9;
    } else if (hat === 'shako') { // 1855 British infantry shako: a tall stiff crown leaning forward, a black peak, a brass plate and a ball tuft
      const crown = at(mesh(cyl(0.235, 0.26, 0.3, 16), hm), 0, 0.12, -0.02, hatG); crown.scale.z = 0.95; crown.rotation.x = 0.08;
      at(mesh(cyl(0.262, 0.262, 0.04, 16), sm(bandColor, 0.6)), 0, -0.01, 0, hatG).scale.z = 0.95;
      const v = at(mesh(rbox(0.32, 0.02, 0.13, 0.008), sm('#121212', 0.3)), 0, -0.02, 0.25, hatG); v.rotation.x = 0.25;
      const pl = at(mesh(rbox(0.11, 0.13, 0.015, 0.01), sm('#c9a640', 0.3, { metal: 0.7 }), { cast: false }), 0, 0.13, 0.255, hatG); pl.rotation.x = -0.08;
      at(mesh(new THREE.SphereGeometry(0.045, 8, 6), sm('#f2efe6', 0.8)), 0, 0.3, 0.17, hatG);
    } else if (hat === 'bicorne') { // a naval officer's cocked hat, worn fore and aft: a tall half-moon with a gold loop
      const s = new THREE.Shape(); s.moveTo(-0.34, 0); s.quadraticCurveTo(-0.28, 0.2, 0, 0.24); s.quadraticCurveTo(0.28, 0.2, 0.34, 0); s.lineTo(-0.34, 0);
      const g = new THREE.ExtrudeGeometry(s, { depth: 0.2, bevelEnabled: true, bevelSize: 0.02, bevelThickness: 0.02, bevelSegments: 1, curveSegments: 8 }); g.translate(0, 0, -0.1); g.rotateY(Math.PI / 2);
      at(mesh(g, hm), 0, -0.02, 0, hatG);
      for (const sd of [-1, 1]) at(mesh(rbox(0.012, 0.15, 0.04, 0.004), sm('#c9a640', 0.3, { metal: 0.7 }), { cast: false }), 0.127 * sd, 0.1, 0.06, hatG);
      at(mesh(cyl(0.03, 0.03, 0.012, 8), sm('#c9a640', 0.3, { metal: 0.7 }), { cast: false }), 0.13, 0.17, 0.06, hatG).rotation.z = Math.PI / 2;
    } else if (hat === 'cartwheel') { // about 1910: a very broad brim under a big soft crown heaped with flowers and ribbon
      const tilt = new THREE.Group(); hatG.add(tilt); tilt.rotation.set(0.05, 0, 0.07); const crown = at(mesh(new THREE.SphereGeometry(0.27, 14, 8, 0, Math.PI * 2, 0, Math.PI / 2), hm), 0, 0.02, -0.01, tilt); crown.scale.set(1, 0.78, 0.95);
      at(mesh(cyl(0.274, 0.276, 0.05, 16), sm(bandColor, 0.7)), 0, 0.035, -0.01, tilt).scale.z = 0.955; at(mesh(cyl(0.455, 0.465, 0.02, 24), hm), 0, 0.0, 0, tilt).scale.z = 0.94;
      const Rh = rng(seed + 61), g1 = [], g2 = []; for (let i = 0; i < 9; i++) { const a = -0.5 + i * 0.34, g = new THREE.IcosahedronGeometry(0.05 + Rh() * 0.03, 0); g.translate(Math.cos(a) * 0.27, 0.07 + Rh() * 0.07, Math.sin(a) * 0.25); (i % 2 ? g1 : g2).push(g); } at(mesh(mergeGeometries(g1), sm(bandColor, 0.95)), 0, 0, 0, tilt); at(mesh(mergeGeometries(g2), sm(o.flower || shade(bandColor, 0.14), 0.95)), 0, 0, 0, tilt);
    } else if (hat === 'sailor') { // a seaman's low glazed round hat with a ribbon
      const crown = at(mesh(cyl(0.255, 0.27, 0.12, 16), hm), 0, 0.05, 0, hatG); crown.scale.z = 0.94;
      at(mesh(cyl(0.272, 0.273, 0.04, 16), sm(bandColor, 0.5)), 0, 0.02, 0, hatG).scale.z = 0.945;
      at(mesh(cyl(0.34, 0.35, 0.02, 18), hm), 0, -0.005, 0, hatG).scale.z = 0.94;
    } else if (hat === 'forage') { // US Army 1858 forage cap: a soft dark-blue crown slouching forward over a black leather visor
      const crown = at(mesh(cyl(0.25, 0.262, 0.22, 16), hm), 0, 0.09, 0.02, hatG); crown.scale.z = 0.93; crown.rotation.x = 0.28;
      const top = at(mesh(cyl(0.25, 0.25, 0.03, 16), sm(shade(hatColor, -0.04), 0.9)), 0, 0.2, 0.06, hatG); top.scale.z = 0.93; top.rotation.x = 0.28;
      at(mesh(cyl(0.264, 0.264, 0.05, 16), hm), 0, 0.0, 0, hatG).scale.z = 0.93;
      const v = at(mesh(rbox(0.3, 0.02, 0.12, 0.008), sm('#121212', 0.3)), 0, -0.02, 0.245, hatG); v.rotation.x = 0.3;
      at(mesh(rbox(0.07, 0.05, 0.012, 0.006), sm('#c9a640', 0.3, { metal: 0.7 }), { cast: false }), 0, 0.1, 0.265, hatG);
    }
  }
  if (hat && o.hatTurn) P.hat.rotation.y = o.hatTurn;
  rest(P);
  return P;
}

// ---- posing helpers ----
export function rest(P) {
  P.root.rotation.set(0, P.root.rotation.y, 0);
  P.body.position.set(0, HIP, 0); P.body.rotation.set(0, 0, 0);
  for (const a of P.arms) a.sh.rotation.set(0, 0, 0.06 * a.s);
  for (const l of P.legs) { l.hip.rotation.set(0, 0, 0); l.knee.rotation.set(0, 0, 0); l.hip.position.y = HIP; }
  P.neck.rotation.set(0, 0, 0);
  for (const e of P.eyes) e.scale.set(1, 1, 1);
  for (const b of P.brows) { b.position.y = b.userData.y0; b.rotation.z = 0; }
  P.smile.visible = true; P.open.visible = false; P.open.scale.set(1, 1, 1);
  if (P.seatBlock) P.seatBlock.visible = false;
  if (P.skirt) P.skirt.visible = true; if (P.lap) P.lap.visible = false;
  P.smile.rotation.z = Math.PI; P.smile.position.y = 0.15; P.smile.scale.set(1, 0.75, 0.6);
}
// a downturned mouth
// a round hat turned into a rounded square at its rim, so it closes round a square head; back to round by height y1
export function squareRim(g, y0, y1) { const p = g.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i), r = Math.hypot(x, z); if (r < 1e-4) continue; const c = Math.abs(x / r), q = Math.abs(z / r), f = 1 / Math.pow(c ** 8 + q ** 8, 1 / 8), u = Math.min(1, Math.max(0, (p.getY(i) - y0) / (y1 - y0))), k = 1 + (f - 1) * (1 - u * u * (3 - 2 * u)); p.setX(i, x * k); p.setZ(i, z * k); } g.computeVertexNormals(); return g; }
export const rimK = a => 1 / Math.pow(Math.abs(Math.sin(a)) ** 8 + Math.abs(Math.cos(a)) ** 8, 1 / 8);
export function neutral(P) { if (P.bone) { P.smile.visible = P.open.visible = false; return; } P.smile.visible = true; P.open.visible = false; P.smile.scale.set(0.85, 0.22, 0.6); }
export function frown(P) { if (P.bone) { P.smile.visible = P.open.visible = false; return; } P.smile.visible = true; P.open.visible = false; P.smile.rotation.z = 0; P.smile.position.y = 0.112; P.smile.scale.set(0.8, 0.5, 0.6); }
// arm: x = forward swing (negative = forward), z = outward; both in radians, mirrored per side
export function arm(P, i, x, z = 0.06, twist = 0) { const a = P.arms[i]; a.sh.rotation.set(x, twist * a.s, z * a.s); }
export function talk(P, amp) {
  const open = amp > 0.06;
  P.smile.visible = !open; P.open.visible = open;
  P.open.scale.set(1 - amp * 0.15, 0.35 + amp * 1.15, 1);
}
export function blink(P, t, off = 0) {
  const k = (t + off) % 3.7, b = k < 0.13 && t > 0.6 ? Math.sin((k / 0.13) * Math.PI) : 0;
  for (const e of P.eyes) e.scale.y = Math.max(0.12, 1 - b);
}
export function brows(P, up = 0, angry = 0) {
  P.brows.forEach((b, i) => { const s = i ? 1 : -1; b.position.y = b.userData.y0 + up * 0.025; b.rotation.z = s * angry * 0.3; });
}
// straight-leg walk; feet stay on the ground (the body dips at the ends of the stride)
export function walk(P, phase, k = 1) {
  const s = Math.sin(phase) * 0.48 * k;
  P.legs[0].hip.rotation.x = s; P.legs[1].hip.rotation.x = -s;
  P.arms[0].sh.rotation.x = -s * 0.85; P.arms[1].sh.rotation.x = s * 0.85;
  const dip = HIP * (1 - Math.cos(s));
  P.body.position.y = HIP - dip; for (const l of P.legs) l.hip.position.y = HIP - dip;
  P.body.rotation.y = Math.sin(phase) * 0.05 * k;
}
// running: longer strides, the knee folds on the forward swing, the body leans in; arms pump. Call groundSnap after.
export function run(P, phase, k = 1) {
  P.legs.forEach((l, i) => { const ph = phase + (i ? Math.PI : 0); l.hip.position.y = HIP;
    l.hip.rotation.x = Math.sin(ph) * 0.78 * k; l.knee.rotation.x = (Math.max(0, -Math.cos(ph)) * 1.35 + 0.12) * k; });
  P.arms.forEach((a, i) => { a.sh.rotation.x = -Math.sin(phase + (i ? Math.PI : 0)) * 0.95 * k - 0.15 * k; a.sh.rotation.z = 0.1 * a.s; });
  P.body.position.y = HIP; P.body.rotation.x = 0.2 * k; P.body.rotation.y = Math.sin(phase) * 0.08 * k;
}
export function resetLegs(P) { for (const l of P.legs) { l.hip.position.y = HIP; l.knee.rotation.set(0, 0, 0); } }
const _b = new THREE.Box3();
// drop or lift the whole character so its lowest point touches y = ground
export function groundSnap(P, ground = 0) {
  P.root.updateMatrixWorld(true); _b.setFromObject(P.root, true);
  P.root.position.y += ground - _b.min.y;
}
// seat someone in long robes: the skirt is put away and cloth lies over the lap and shins
export function seatRobe(P, on = true) { if (P.lap) { P.lap.visible = on; if (P.skirt && on) P.skirt.visible = false; } }
export const HIP_H = HIP;
// turn the cloth panels with the legs: the front one with the leading leg, the back one with the trailing leg
export function fitFlaps(P) { if (!P.flaps) return; const a = P.legs[0].hip.rotation.x, b = P.legs[1].hip.rotation.x, bx = P.body.rotation.x, seated = a < -1 && b < -1; P.flaps[0].rotation.x = Math.min(0, a, b) - bx; P.flaps[1].rotation.x = Math.max(0, a, b) - bx; P.flaps[1].visible = !seated; }

// Sit on a seat whose cushion top is at height `seat` (root at floor level). Thighs lie (almost) level on the
// cushion, the shins angle forward just enough for the soles to reach the floor, and a pants-coloured seat block
// fills the space under the torso. Returns the knee height.
export const THIGH = 0.31, SHIN = 0.43, LEG_D = 0.14;
const clampN = (x, a, b) => Math.min(b, Math.max(a, x));
export function sit(P, seat = 0.29, spread = 0) {
  const h = seat + LEG_D, a = Math.PI / 2 - 0.04;
  const kneeY = h - THIGH * Math.cos(a), b = Math.acos(clampN(kneeY / SHIN, 0, 1));
  P.body.position.y = h;
  for (const l of P.legs) { l.hip.position.y = h; l.hip.rotation.set(-a, 0, spread * l.s); l.knee.rotation.set(a - b, 0, 0); }
  if (!P.seatBlock) { P.seatBlock = at(mesh(rbox(0.54, 0.15, 0.27, 0.04), sm(P.o.pants || '#2f3d57', 0.88)), 0, -0.07, -0.01, P.body); }
  P.seatBlock.visible = true; if (P.skirt) P.skirt.visible = false;
  return kneeY;
}
// kneel on the right knee (left foot planted) — used for crouching beside something on the ground.
// Right shin lies back along the ground (toe and knee down), left shin is vertical with the sole on the ground.
export function kneel(P, k = 1) {
  const L = P.legs[1], R = P.legs[0], h = lerpN(HIP, 0.496, k);
  L.hip.rotation.set(-1.35 * k, 0, 0.04 * k); L.knee.rotation.set(1.35 * k, 0, 0);
  R.hip.rotation.set(0.15 * k, 0, -0.04 * k); R.knee.rotation.set(1.45 * k, 0, 0);
  P.body.position.y = h; for (const l of P.legs) l.hip.position.y = h;
  P.body.rotation.x = 0.1 * k;
}
const lerpN = (a, b, k) => a + (b - a) * k;

// crouch to pick something up: thighs forward, shins back, feet under the hips, body leaning over
export function crouch(P, k = 1, lean = 0.55) {
  const a = 1.0 * k, b = a + Math.asin(Math.min(1, THIGH * Math.sin(a) / SHIN));
  const h = THIGH * Math.cos(a) + SHIN * Math.cos(b - a) + (HIP - THIGH - SHIN);
  P.body.position.y = h; for (const l of P.legs) { l.hip.position.y = h; l.hip.rotation.set(-a, 0, 0.03 * l.s); l.knee.rotation.set(b, 0, 0); }
  P.body.rotation.x = lean * k;
}
