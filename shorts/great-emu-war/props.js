// Props: a 1930s army truck, a Lewis gun, binoculars, an enamel mug, and the Minister's office.
import { THREE, mat, mesh, box, rbox, cyl, at, shade, V, rng } from './engine.js';

const sm = (c, rough = 0.6, extra = {}) => mat(c, { rough, flat: false, ...extra });

// ---------- truck: origin on the ground midway between the axles, drives along +x ----------
export const TRAY_Y = 1.06;
export function makeTruck() {
  const T = new THREE.Group(), body = at(new THREE.Group(), 0, 0, 0, T);
  const drab = sm('#5a6147', 0.7), dark = sm('#2a2c28', 0.6), chrome = sm('#c9cdd0', 0.25, { metal: 0.85 }), glass = sm('#25323b', 0.1, { metal: 0.4 }),
    wood = mat('#7a5a3a', { rough: 0.9 });
  at(mesh(box(5.0, 0.18, 0.9), dark), -0.2, 0.62, 0, body);
  at(mesh(rbox(1.35, 0.72, 1.02, 0.09), drab), 2.02, 1.12, 0, body);
  at(mesh(rbox(0.1, 0.84, 0.98, 0.03), chrome), 2.72, 1.12, 0, body);
  for (let i = -4; i <= 4; i++) at(mesh(box(0.04, 0.7, 0.05), dark), 2.775, 1.12, i * 0.1, body);
  for (const s of [-1, 1]) {
    at(mesh(cyl(0.025, 0.025, 0.3, 6), dark), 2.62, 1.0, s * 0.68, body);
    const hl = at(mesh(cyl(0.12, 0.1, 0.14, 12), chrome), 2.72, 1.2, s * 0.68, body); hl.rotation.z = Math.PI / 2;
    at(mesh(new THREE.CircleGeometry(0.1, 12), mat('#fff6dc', { emissive: '#fff1c4', ei: 0.3, flat: false })), 2.795, 1.2, s * 0.68, body).rotation.y = Math.PI / 2;
    // front mudguards and running boards
    const mg = at(mesh(new THREE.CylinderGeometry(0.56, 0.56, 0.36, 14, 1, true, -Math.PI / 2, Math.PI), drab), 1.7, 0.47, s * 0.88, body);
    mg.rotation.x = Math.PI / 2; mg.material.side = THREE.DoubleSide;
    at(mesh(box(1.35, 0.05, 0.3), dark), 0.55, 0.52, s * 0.98, body);
  }
  // cab
  at(mesh(rbox(0.95, 1.3, 1.78, 0.07), drab), 0.85, 1.42, 0, body);
  at(mesh(box(0.04, 0.5, 1.5), glass), 1.33, 1.75, 0, body);
  for (const s of [-1, 1]) at(mesh(box(0.55, 0.45, 0.04), glass), 0.85, 1.78, s * 0.895, body);
  at(mesh(rbox(1.08, 0.08, 1.9, 0.03), drab), 0.85, 2.1, 0, body);
  // tray with dropsides
  at(mesh(box(3.1, 0.1, 1.96), wood), -1.2, TRAY_Y - 0.05, 0, body);
  for (const s of [-1, 1]) { at(mesh(box(3.1, 0.46, 0.06), drab), -1.2, TRAY_Y + 0.23, s * 0.95, body); for (let x = -2.6; x <= 0.2; x += 0.7) at(mesh(box(0.06, 0.48, 0.08), dark), x, TRAY_Y + 0.23, s * 0.97, body); }
  at(mesh(box(0.06, 0.6, 1.96), drab), 0.33, TRAY_Y + 0.3, 0, body);
  at(mesh(box(0.06, 0.46, 1.96), drab), -2.73, TRAY_Y + 0.23, 0, body);
  for (const s of [-1, 1]) { const rg = at(mesh(new THREE.CylinderGeometry(0.55, 0.55, 0.4, 14, 1, true, -Math.PI / 2, Math.PI), drab), -1.5, 0.47, s * 0.86, body); rg.rotation.x = Math.PI / 2; }
  // wheels
  const wheels = [];
  for (const [x, z] of [[1.7, 0.86], [1.7, -0.86], [-1.5, 0.86], [-1.5, -0.86]]) {
    const w = at(new THREE.Group(), x, 0.45, z, T);
    const tyre = at(mesh(new THREE.TorusGeometry(0.36, 0.1, 8, 18), sm('#1b1b1b', 0.9)), 0, 0, 0, w);
    at(mesh(cyl(0.27, 0.27, 0.12, 14), sm('#3b4032', 0.6)), 0, 0, 0, w).rotation.x = Math.PI / 2;
    for (let i = 0; i < 6; i++) { const sp = at(mesh(box(0.05, 0.5, 0.05), sm('#4a5040', 0.6)), 0, 0, z > 0 ? 0.04 : -0.04, w); sp.rotation.z = (i / 6) * Math.PI; }
    at(mesh(cyl(0.08, 0.08, 0.16, 10), chrome), 0, 0, 0, w).rotation.x = Math.PI / 2;
    wheels.push(w);
  }
  at(mesh(new THREE.TorusGeometry(0.33, 0.09, 6, 16), sm('#1b1b1b', 0.9)), 0.33, 1.65, -0.96, body).rotation.y = 0; // spare tyre on the cab side
  return { T, body, wheels };
}

// ---------- Lewis gun: origin at the pistol grip, barrel along +z ----------
export function makeLewis() {
  const G = new THREE.Group();
  const metal = sm('#2b2e30', 0.45, { metal: 0.6 }), wood = sm('#6a4428', 0.7), alu = sm('#4a4e50', 0.5, { metal: 0.5 });
  const st = new THREE.Shape([new THREE.Vector2(-0.52, -0.08), new THREE.Vector2(-0.52, 0.06), new THREE.Vector2(-0.12, 0.07), new THREE.Vector2(-0.12, 0.0)]);
  const sg = new THREE.ExtrudeGeometry(st, { depth: 0.045, bevelEnabled: true, bevelSize: 0.008, bevelThickness: 0.008, bevelSegments: 1 });
  sg.translate(0, 0, -0.0225); sg.rotateY(-Math.PI / 2); // shape x -> -z
  at(mesh(sg, wood), 0, 0.0, 0, G);
  at(mesh(rbox(0.075, 0.1, 0.36, 0.015), metal), 0, 0.045, 0.05, G);
  const pan = at(mesh(cyl(0.135, 0.135, 0.045, 22), metal), 0, 0.12, 0.07, G);
  at(mesh(cyl(0.04, 0.04, 0.06, 10), alu), 0, 0.125, 0.07, G);
  for (let i = 0; i < 12; i++) { const r = at(mesh(box(0.012, 0.048, 0.12), alu), 0, 0, 0, pan); const a = (i / 12) * Math.PI * 2; r.position.set(Math.cos(a) * 0.08, 0, Math.sin(a) * 0.08); r.rotation.y = -a; }
  const sh = at(mesh(cyl(0.058, 0.058, 0.58, 14), alu), 0, 0.05, 0.5, G); sh.rotation.x = Math.PI / 2;
  for (let z = 0.25; z < 0.78; z += 0.06) { const f = at(mesh(new THREE.TorusGeometry(0.058, 0.006, 4, 14), metal), 0, 0.05, z, G); }
  const cone = at(mesh(new THREE.CylinderGeometry(0.03, 0.058, 0.08, 12), metal), 0, 0.05, 0.83, G); cone.rotation.x = Math.PI / 2;
  const grip = at(mesh(rbox(0.035, 0.12, 0.05, 0.012), wood), 0, -0.06, -0.03, G); grip.rotation.x = -0.25;
  // bipod (legs are scaled so their feet reach the ground)
  const bip = at(new THREE.Group(), 0, 0.0, 0.66, G), legs = [];
  for (const s of [-1, 1]) {
    const l = at(new THREE.Group(), 0, 0, 0, bip); l.rotation.set(-0.35, 0, s * 0.32);
    const lg = new THREE.CylinderGeometry(0.008, 0.01, 1, 5); lg.translate(0, -0.5, 0);
    const m = at(mesh(lg, metal), 0, 0, 0, l); legs.push({ l, m, s });
  }
  // muzzle flash
  const flash = at(new THREE.Group(), 0, 0.05, 0.9, G);
  const fm = new THREE.MeshBasicMaterial({ color: '#ffd27a', transparent: true, opacity: 0.95, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide });
  for (let i = 0; i < 3; i++) { const p = at(mesh(new THREE.PlaneGeometry(0.22, 0.5), fm, { cast: false, receive: false }), 0, 0, 0.18, flash); p.rotation.set(Math.PI / 2, (i / 3) * Math.PI, 0); p.userData.noAO = true; }
  const core = at(mesh(new THREE.SphereGeometry(0.07, 10, 8), fm, { cast: false, receive: false }), 0, 0, 0.04, flash); core.userData.noAO = true;
  flash.visible = false;
  const light = new THREE.PointLight('#ffc070', 0, 4, 2); light.position.set(0, 0.1, 0.95); G.add(light);
  return { G, bip, legs, flash, light, setBipod(len) { for (const { m } of legs) m.scale.y = len; } };
}

export function makeBinoculars() {
  const g = new THREE.Group(), m = sm('#1d1d1d', 0.5);
  for (const s of [-1, 1]) { const b = at(mesh(cyl(0.035, 0.04, 0.16, 10), m), s * 0.05, 0, 0, g); b.rotation.x = Math.PI / 2; }
  at(mesh(box(0.06, 0.02, 0.05), m), 0, 0, 0, g); return g;
}
export function makeMug() {
  const g = new THREE.Group(), m = sm('#f2f0ea', 0.35);
  at(mesh(new THREE.CylinderGeometry(0.045, 0.04, 0.09, 14, 1, true), m), 0, 0.045, 0, g).material.side = THREE.DoubleSide;
  at(mesh(new THREE.CircleGeometry(0.04, 14), sm('#3a2a1e', 0.2)), 0, 0.07, 0, g).rotation.x = -Math.PI / 2;
  at(mesh(new THREE.TorusGeometry(0.046, 0.004, 4, 16), sm('#1f3f6a', 0.4)), 0, 0.09, 0, g).rotation.x = Math.PI / 2;
  at(mesh(new THREE.TorusGeometry(0.025, 0.007, 5, 10, Math.PI), m), 0.05, 0.045, 0, g).rotation.z = -Math.PI / 2;
  return g;
}

// ---------- the Minister's office (its own set, centred on the origin) ----------
export function makeOffice(scene) {
  const O = new THREE.Group(); scene.add(O);
  const paneling = mat('#5a3a24', { rough: 0.7, flat: false }), plaster = mat('#d9ccb0', { rough: 0.95 }), floorM = mat('#6b4a2e', { rough: 0.8 });
  at(mesh(box(8, 0.1, 7), floorM), 0, -0.05, 0, O);
  at(mesh(box(5, 0.02, 3.4), mat('#7d2a25', { rough: 1 })), 0, 0.011, -0.6, O);
  at(mesh(box(8, 0.1, 7), plaster), 0, 3.25, 0, O);
  // back wall with a tall window (the light source)
  const back = (x0, x1, y0, y1) => at(mesh(box(x1 - x0, y1 - y0, 0.2), plaster), (x0 + x1) / 2, (y0 + y1) / 2, -3.1, O);
  back(-4, -1.1, 0, 3.2); back(1.1, 4, 0, 3.2); back(-1.1, 1.1, 0, 0.9); back(-1.1, 1.1, 2.7, 3.2);
  at(mesh(box(8, 1.0, 0.04), paneling), 0, 0.5, -2.99, O);
  for (const x of [-1.15, 1.15]) at(mesh(box(0.12, 1.9, 0.26), mat('#f1ead8')), x, 1.8, -3.08, O);
  at(mesh(box(2.4, 0.12, 0.3), mat('#f1ead8')), 0, 0.88, -3.02, O); at(mesh(box(2.4, 0.1, 0.26), mat('#f1ead8')), 0, 2.72, -3.08, O);
  at(mesh(box(0.06, 1.8, 0.06), mat('#f1ead8')), 0, 1.8, -3.08, O); at(mesh(box(2.2, 0.06, 0.06), mat('#f1ead8')), 0, 1.8, -3.08, O);
  const sky = at(mesh(new THREE.PlaneGeometry(4, 3), new THREE.MeshBasicMaterial({ color: '#f7dcb0' }), { cast: false, receive: false }), 0, 1.8, -3.6, O); sky.userData.noAO = true;
  for (const s of [-1, 1]) { at(mesh(box(0.2, 3.2, 7), plaster), 4 * s, 1.6, 0, O); at(mesh(box(0.04, 1.0, 7), paneling), 3.89 * s, 0.5, 0, O); }
  // curtains
  for (const s of [-1, 1]) at(mesh(rbox(0.45, 2.3, 0.12, 0.05), mat('#6e2624', { rough: 1, flat: false })), s * 1.45, 1.65, -2.9, O);
  // desk with a knee hole
  const deskM = mat('#4a2c19', { rough: 0.5, flat: false });
  at(mesh(rbox(2.0, 0.06, 0.95, 0.02), deskM), 0, 0.78, -1.2, O);
  for (const s of [-1, 1]) at(mesh(box(0.5, 0.75, 0.9), deskM), s * 0.73, 0.375, -1.2, O);
  at(mesh(box(0.96, 0.55, 0.04), deskM), 0, 0.5, -0.78, O);
  at(mesh(box(0.7, 0.008, 0.45), mat('#2f4a3a', { rough: 0.9 })), 0, 0.814, -1.15, O);
  // lamp, telephone, inkwell, nameplate, papers
  const lamp = at(new THREE.Group(), -0.72, 0.81, -1.4, O);
  at(mesh(cyl(0.08, 0.1, 0.03, 12), sm('#b08d3a', 0.3, { metal: 0.7 })), 0, 0.015, 0, lamp);
  at(mesh(cyl(0.015, 0.015, 0.34, 6), sm('#b08d3a', 0.3, { metal: 0.7 })), 0, 0.2, 0, lamp);
  const shade_ = at(mesh(new THREE.CylinderGeometry(0.06, 0.12, 0.12, 14, 1, true), mat('#1f6b45', { rough: 0.3, flat: false, emissive: '#2f8b5a', ei: 0.35 })), 0, 0.38, 0, lamp); shade_.material.side = THREE.DoubleSide;
  const bulb = new THREE.PointLight('#ffd08a', 6, 4, 1.6); bulb.position.set(-0.72, 1.12, -1.4); O.add(bulb);
  const ph = at(new THREE.Group(), 0.72, 0.81, -1.45, O), blk = sm('#151515', 0.3);
  at(mesh(cyl(0.06, 0.075, 0.03, 12), blk), 0, 0.015, 0, ph); at(mesh(cyl(0.015, 0.015, 0.26, 8), blk), 0, 0.16, 0, ph); at(mesh(cyl(0.035, 0.03, 0.06, 10), blk), 0, 0.31, 0, ph);
  const rec = at(mesh(cyl(0.02, 0.028, 0.09, 8), blk), 0.08, 0.22, 0, ph); rec.rotation.z = 0.2;
  at(mesh(rbox(0.07, 0.05, 0.07, 0.01), sm('#1c2a4a', 0.1)), 0.45, 0.835, -1.5, O);
  const np = document.createElement('canvas'); np.width = 512; np.height = 96; const n2 = np.getContext('2d');
  n2.fillStyle = '#b9933f'; n2.fillRect(0, 0, 512, 96); n2.fillStyle = '#2b1d0e'; n2.font = '700 40px "Special Elite", monospace'; n2.textAlign = 'center'; n2.fillText('MINISTER FOR DEFENCE', 256, 62);
  const nt = new THREE.CanvasTexture(np); nt.colorSpace = THREE.SRGBColorSpace;
  const plate = at(mesh(box(0.5, 0.09, 0.03), new THREE.MeshStandardMaterial({ map: nt, roughness: 0.35, metalness: 0.5 })), 0, 0.855, -0.78, O); plate.rotation.x = -0.25;
  // the request, and the stamp that approves it
  const paperC = document.createElement('canvas'); paperC.width = 512; paperC.height = 680;
  const drawPaper = stamped => {
    const c = paperC.getContext('2d'); c.fillStyle = '#f4eedd'; c.fillRect(0, 0, 512, 680);
    c.fillStyle = '#2a2622'; c.font = '700 34px "Special Elite", monospace'; c.textAlign = 'center'; c.fillText('REQUEST FOR', 256, 80); c.fillText('MILITARY ASSISTANCE', 256, 122);
    c.font = '26px "Special Elite", monospace'; c.textAlign = 'left';
    ['Re: EMUS, Campion district.', '', 'The birds are destroying', 'our wheat crops and', 'knocking down fences.', '', 'We request machine', 'guns and soldiers.'].forEach((l, i) => c.fillText(l, 44, 200 + i * 40));
    if (stamped) { c.save(); c.translate(256, 340); c.rotate(-0.06); c.globalAlpha = 0.9; c.strokeStyle = '#c0322a'; c.lineWidth = 7; c.strokeRect(-128, -50, 256, 100); c.fillStyle = '#c0322a'; c.font = '50px "Black Ops One", sans-serif'; c.textAlign = 'center'; c.fillText('APPROVED', 0, 18); c.restore(); }
    paperTex.needsUpdate = true;
  };
  const paperTex = new THREE.CanvasTexture(paperC); paperTex.colorSpace = THREE.SRGBColorSpace;
  const paper = at(mesh(new THREE.PlaneGeometry(0.3, 0.4), new THREE.MeshStandardMaterial({ map: paperTex, roughness: 0.9 }), { cast: false }), 0.05, 0.82, -1.05, O);
  paper.rotation.x = -Math.PI / 2; paper.rotation.z = 0.06;
  const stamp = new THREE.Group();
  at(mesh(rbox(0.16, 0.025, 0.07, 0.006), sm('#8a2a22', 0.6)), 0, -0.095, 0, stamp);
  at(mesh(cyl(0.022, 0.022, 0.06, 8), sm('#3a2618', 0.5)), 0, -0.055, 0, stamp);
  at(mesh(new THREE.SphereGeometry(0.035, 10, 8), sm('#3a2618', 0.5)), 0, -0.015, 0, stamp);
  // a 1932 Australian flag (Blue Ensign) on a stand
  const fc = document.createElement('canvas'); fc.width = 512; fc.height = 256; const f = fc.getContext('2d');
  f.fillStyle = '#012169'; f.fillRect(0, 0, 512, 256);
  const uj = (c, w, h) => { c.save(); c.beginPath(); c.rect(0, 0, w, h); c.clip(); c.strokeStyle = '#fff'; c.lineWidth = 26; c.beginPath(); c.moveTo(0, 0); c.lineTo(w, h); c.moveTo(w, 0); c.lineTo(0, h); c.stroke(); c.strokeStyle = '#c8102e'; c.lineWidth = 9; c.beginPath(); c.moveTo(0, 0); c.lineTo(w, h); c.moveTo(w, 0); c.lineTo(0, h); c.stroke(); c.fillStyle = '#fff'; c.fillRect(w / 2 - 21, 0, 42, h); c.fillRect(0, h / 2 - 21, w, 42); c.fillStyle = '#c8102e'; c.fillRect(w / 2 - 13, 0, 26, h); c.fillRect(0, h / 2 - 13, w, 26); c.restore(); };
  uj(f, 256, 128);
  const star = (x, y, r, n) => { f.fillStyle = '#fff'; f.beginPath(); for (let i = 0; i < n * 2; i++) { const a = (i / (n * 2)) * Math.PI * 2 - Math.PI / 2, rr = i % 2 ? r * 0.45 : r; f.lineTo(x + Math.cos(a) * rr, y + Math.sin(a) * rr); } f.closePath(); f.fill(); };
  star(128, 192, 38, 7); star(384, 214, 20, 7); star(320, 120, 20, 7); star(384, 40, 20, 7); star(440, 102, 20, 7); star(412, 140, 11, 5);
  const ft = new THREE.CanvasTexture(fc); ft.colorSpace = THREE.SRGBColorSpace;
  const fg = new THREE.PlaneGeometry(1.1, 0.55, 16, 4); const fp = fg.attributes.position;
  for (let i = 0; i < fp.count; i++) { const x = fp.getX(i) + 0.55; fp.setZ(i, Math.sin(x * 5) * 0.04 * x); fp.setY(i, fp.getY(i) - x * x * 0.12); }
  fg.computeVertexNormals();
  const pole = at(new THREE.Group(), 2.6, 0, -2.4, O);
  at(mesh(cyl(0.02, 0.02, 2.3, 8), sm('#c9a640', 0.3, { metal: 0.7 })), 0, 1.15, 0, pole);
  at(mesh(cyl(0.18, 0.22, 0.06, 12), sm('#3a2618', 0.5)), 0, 0.03, 0, pole);
  at(mesh(fg, new THREE.MeshStandardMaterial({ map: ft, roughness: 0.9, side: THREE.DoubleSide })), 0.57, 1.95, 0, pole).rotation.y = -0.5;
  // bookshelf
  const bs = at(new THREE.Group(), -3.6, 0, -1.2, O); bs.rotation.y = Math.PI / 2;
  at(mesh(box(2.2, 2.2, 0.4), deskM), 0, 1.1, -0.05, bs);
  const R = rng(4);
  for (const y of [0.35, 0.9, 1.45]) for (let x = -0.95; x < 0.95; ) { const w = 0.05 + R() * 0.05, h = 0.32 + R() * 0.12; at(mesh(box(w, h, 0.26), mat(['#6e2624', '#2c3e5a', '#3e5a3a', '#7a5a2a', '#4a3a5a'][Math.floor(R() * 5)], { rough: 0.8 })), x + w / 2, y + h / 2, 0.08, bs); x += w + 0.006; }
  for (const y of [0.3, 0.85, 1.4, 1.95]) at(mesh(box(2.1, 0.04, 0.36), deskM), 0, y, 0, bs);
  // wall map of Western Australia's wheatbelt (stylised)
  const mc = document.createElement('canvas'); mc.width = 400; mc.height = 300; const m2 = mc.getContext('2d');
  m2.fillStyle = '#efe3c2'; m2.fillRect(0, 0, 400, 300); m2.strokeStyle = '#7a5a2a'; m2.lineWidth = 4; m2.strokeRect(6, 6, 388, 288);
  m2.fillStyle = '#d9c391'; m2.beginPath(); [[60, 40], [210, 30], [330, 60], [350, 200], [250, 270], [120, 260], [50, 170]].forEach(([x, y], i) => i ? m2.lineTo(x, y) : m2.moveTo(x, y)); m2.closePath(); m2.fill();
  m2.fillStyle = '#c0322a'; m2.beginPath(); m2.arc(230, 140, 9, 0, 7); m2.fill(); m2.fillStyle = '#2a2622'; m2.font = '22px "Special Elite", monospace'; m2.fillText('CAMPION', 160, 175);
  const mt = new THREE.CanvasTexture(mc); mt.colorSpace = THREE.SRGBColorSpace;
  const mapG = at(new THREE.Group(), 3.88, 1.75, -0.6, O); mapG.rotation.y = -Math.PI / 2;
  at(mesh(box(1.1, 0.85, 0.04), sm('#3a2618', 0.5)), 0, 0, 0, mapG); at(mesh(new THREE.PlaneGeometry(1.0, 0.75), new THREE.MeshStandardMaterial({ map: mt, roughness: 0.9 })), 0, 0, 0.025, mapG);
  return { O, paper, drawPaper, stamp, bulb };
}
