// Props for "The Republic of Molossia" (a self-declared micronation near Dayton, Nevada, run by Kevin Baugh since 1977/1998).
//   Flags: Molossia's "Grand Triune" (blue over white over green), the flag of East Germany (black-red-gold with the
//   hammer-and-compass emblem) and the flag of reunified Germany. Cloth is a segmented plane whose ripple is a pure
//   function of time (userData.wave(t)).
//   Office: a desk, chair, nameplate, telephone, rubber stamp, a passport, valora coins and notes, a tube of cookie dough
//   (the valora is said to be backed by cookie dough), a wall map, a flag stand.
//   Outside: a US rural mailbox, a grill and a picnic table, bunting, a small garden locomotive, an SUV and a Trabant 601.
// Rule against flicker: parts that touch meet face to face from opposite sides or are offset by at least 5 mm.
import { THREE, mat, mesh, box, cyl, at, V, rbox } from './engine.js';
export const sm = (c, rough = 0.8, extra = {}) => mat(c, { rough, flat: false, ...extra });
export function canvasTex(w, h, draw) { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t; }
const lam = (map, rough = 0.8, extra = {}) => new THREE.MeshStandardMaterial({ map, roughness: rough, ...extra });

// ---------------- flags ----------------
export const FLAG = {
  mol: (g, w, h) => { [['#2a5aa8', 0], ['#f4f2ec', 1], ['#2e8a3e', 2]].forEach(([c, i]) => { g.fillStyle = c; g.fillRect(0, i * h / 3, w, h / 3 + 1); }); },
  gdr: (g, w, h) => { [['#141414', 0], ['#d22018', 1], ['#f2c418', 2]].forEach(([c, i]) => { g.fillStyle = c; g.fillRect(0, i * h / 3, w, h / 3 + 1); });
    // the emblem: a hammer and a pair of compasses inside a wreath of rye, on the middle of the flag (simplified)
    const cx = w / 2, cy = h / 2, R = h * 0.27; g.strokeStyle = '#f2c418'; g.lineWidth = h * 0.035; g.beginPath(); g.arc(cx, cy, R, Math.PI * 0.62, Math.PI * 2.38); g.stroke();
    g.fillStyle = '#d22018'; g.beginPath(); g.arc(cx, cy, R * 0.84, 0, Math.PI * 2); g.fill();
    g.strokeStyle = '#f2c418'; g.lineWidth = h * 0.03; g.beginPath(); g.moveTo(cx - R * 0.45, cy + R * 0.5); g.lineTo(cx + R * 0.35, cy - R * 0.5); g.stroke(); g.fillStyle = '#f2c418'; g.fillRect(cx + R * 0.15, cy - R * 0.62, R * 0.42, R * 0.16);
    g.beginPath(); g.moveTo(cx, cy - R * 0.62); g.lineTo(cx - R * 0.42, cy + R * 0.55); g.moveTo(cx, cy - R * 0.62); g.lineTo(cx + R * 0.42, cy + R * 0.55); g.stroke();
    g.fillStyle = '#141414'; g.fillRect(cx - R * 0.7, cy + R * 0.62, R * 1.4, R * 0.14); },
  de: (g, w, h) => { [['#141414', 0], ['#d22018', 1], ['#f2c418', 2]].forEach(([c, i]) => { g.fillStyle = c; g.fillRect(0, i * h / 3, w, h / 3 + 1); }); },
};
// a cloth flag hanging from its hoist edge at the local origin, extending along +x: w x h metres
export function makeFlag(kind, w = 1.5, h = 0.9, amp = 0.12) {
  const geo = new THREE.PlaneGeometry(w, h, 24, 8); geo.translate(w / 2, -h / 2, 0); const base = geo.attributes.position.array.slice();
  const m = new THREE.MeshStandardMaterial({ map: canvasTex(300, 180, FLAG[kind]), roughness: 0.85, side: THREE.DoubleSide });
  const flag = mesh(geo, m); flag.userData.noClip = true;
  flag.userData.wave = (t, k = 1) => { const p = geo.attributes.position.array; for (let i = 0; i < p.length; i += 3) { const x = base[i], y = base[i + 1], u = x / w;
      p[i + 2] = k * amp * u * (Math.sin(u * 7.5 - t * 6.2 + y * 1.3) + 0.35 * Math.sin(u * 15 - t * 9.1)); p[i] = x * (1 - 0.04 * k * u * u); p[i + 1] = y - k * 0.03 * u * u * (1 - Math.abs(Math.sin(t * 1.3))); }
    geo.attributes.position.needsUpdate = true; geo.computeVertexNormals(); };
  flag.userData.wave(0); return flag;
}
// a flagpole with a ball finial and a halyard; userData.hoist(k) runs the flag from the bottom (0) to the top (1)
export function makeFlagpole(kind, H = 7, fw = 1.8, fh = 1.1) {
  const g = new THREE.Group(), steel = sm('#d8dade', 0.3, { metal: 0.7 });
  at(mesh(cyl(0.045, 0.07, H, 10), steel), 0, H / 2, 0, g); at(mesh(new THREE.SphereGeometry(0.1, 10, 8), sm('#d4a640', 0.3, { metal: 0.8 })), 0, H + 0.08, 0, g);
  at(mesh(cyl(0.25, 0.3, 0.2, 12), sm('#9a9690', 0.9)), 0, 0.1, 0, g);   // concrete footing (its top 1 cm above the pole's base plate)
  const flag = makeFlag(kind, fw, fh); const fg = at(new THREE.Group(), 0.055, 0, 0, g); fg.add(flag);
  const rope = at(mesh(cyl(0.006, 0.006, H - 1.1, 4), sm('#f0f0f0', 0.6), { cast: false }), 0.09, (H - 1.1) / 2 + 1.0, 0, g); rope.userData.noClip = true;
  g.userData = { flag, fg, H, hoist: k => { fg.position.y = 1.2 + fh + (H - 0.15 - 1.2 - fh) * k; } };
  g.userData.hoist(1); return g;
}
// a small flag on a stand (desk or floor)
export function makeFlagStand(kind, h = 2.0) {
  const g = new THREE.Group(); at(mesh(cyl(0.02, 0.02, h, 8), sm('#7a5a2a', 0.5)), 0, h / 2, 0, g); at(mesh(new THREE.SphereGeometry(0.04, 8, 6), sm('#d4a640', 0.3, { metal: 0.8 })), 0, h + 0.03, 0, g);
  at(mesh(cyl(0.2, 0.22, 0.05, 14), sm('#2a2a2a', 0.5)), 0, 0.025, 0, g);
  const f = makeFlag(kind, 0.9, 0.56, 0.05); f.position.set(0.025, h - 0.04, 0); g.add(f); g.userData.flag = f; return g;
}

// ---------------- the office ----------------
export function makeDesk() { // a wooden desk 1.6 x 0.8, top at 0.76
  const g = new THREE.Group(), w = sm('#6a4a2e', 0.6), w2 = sm('#5a3e26', 0.7);
  at(mesh(box(1.6, 0.04, 0.8), w), 0, 0.74, 0, g);
  for (const s of [-1, 1]) at(mesh(box(0.42, 0.7, 0.74), w2), s * 0.56, 0.35, 0, g);
  at(mesh(box(0.7, 0.5, 0.03), w2), 0, 0.45, -0.34, g);   // modesty panel
  for (const s of [-1, 1]) for (const y of [0.18, 0.42, 0.62]) at(mesh(box(0.36, 0.17, 0.01), sm('#7a5838', 0.6)), s * 0.56, y, 0.375, g);   // drawer fronts, 5 mm proud
  return g;
}
export function makeChair() { // an office chair facing +z; seat top at 0.48
  const g = new THREE.Group(), k = sm('#1e1e22', 0.6), l = sm('#3a2418', 0.5);
  at(mesh(rbox(0.5, 0.08, 0.48, 0.03), l), 0, 0.44, 0, g); at(mesh(rbox(0.48, 0.62, 0.07, 0.03), l), 0, 0.82, -0.23, g);
  at(mesh(cyl(0.03, 0.03, 0.36, 8), k), 0, 0.22, 0, g); for (let i = 0; i < 5; i++) { const a = i / 5 * Math.PI * 2; const b = at(mesh(box(0.05, 0.04, 0.3), k), Math.sin(a) * 0.14, 0.03 + i * 0.006, Math.cos(a) * 0.14, g); b.rotation.y = a; }
  return g;
}
export function makePhone() { const g = new THREE.Group(), k = sm('#2a2a2c', 0.4); at(mesh(rbox(0.2, 0.06, 0.18, 0.02), k), 0, 0.03, 0, g); at(mesh(rbox(0.22, 0.04, 0.05, 0.015), k), 0, 0.085, -0.03, g); return g; }
export function makeNameplate(text) { const g = new THREE.Group(); const t = canvasTex(256, 48, (c, w, h) => { c.fillStyle = '#2a2016'; c.fillRect(0, 0, w, h); c.strokeStyle = '#c8a040'; c.lineWidth = 3; c.strokeRect(3, 3, w - 6, h - 6); c.fillStyle = '#e8c860'; c.font = '700 26px Rubik'; c.textAlign = 'center'; c.fillText(text, w / 2, 33); });
  const m = new THREE.Mesh(box(0.36, 0.07, 0.04), [sm('#2a2016'), sm('#2a2016'), sm('#2a2016'), sm('#2a2016'), lam(t, 0.4), sm('#2a2016')]); m.castShadow = true; at(m, 0, 0.035, 0, g); return g; }
export function makeStamp() { // a rubber stamp: wooden handle, a block, the rubber face at the bottom
  const g = new THREE.Group(); at(mesh(new THREE.SphereGeometry(0.03, 10, 8), sm('#7a2a1a', 0.5)), 0, 0.12, 0, g); at(mesh(cyl(0.016, 0.02, 0.07, 8), sm('#6a4a2e', 0.6)), 0, 0.07, 0, g);
  at(mesh(box(0.08, 0.03, 0.05), sm('#4a3a2a', 0.6)), 0, 0.022, 0, g); at(mesh(box(0.075, 0.008, 0.045), sm('#2a2a6a', 0.8)), 0, 0.004, 0, g); return g; }
export function makePassport(open = true) { // an open passport lying flat: two pages and the cover, a stamp mark (userData.mark) to show
  const g = new THREE.Group(), cover = sm('#2a2a5a', 0.7);
  at(mesh(box(0.25, 0.006, 0.175), cover), 0, 0.003, 0, g);
  const page = canvasTex(256, 180, (c, w, h) => { c.fillStyle = '#ece4d0'; c.fillRect(0, 0, w, h); c.strokeStyle = 'rgba(80,100,140,0.25)'; for (let y = 10; y < h; y += 12) { c.beginPath(); c.moveTo(0, y); c.lineTo(w, y); c.stroke(); } c.fillStyle = 'rgba(60,60,80,0.35)'; c.fillRect(w / 2 - 1, 0, 2, h); });
  at(mesh(box(0.24, 0.005, 0.165), lam(page, 0.9)), 0, 0.0085, 0, g);
  const markT = canvasTex(128, 128, (c, w, h) => { c.clearRect(0, 0, w, h); c.strokeStyle = '#2a3a9a'; c.lineWidth = 7; c.beginPath(); c.arc(64, 64, 52, 0, Math.PI * 2); c.stroke(); c.lineWidth = 3; c.beginPath(); c.arc(64, 64, 40, 0, Math.PI * 2); c.stroke();
    c.fillStyle = '#2a3a9a'; c.font = '700 17px Rubik'; c.textAlign = 'center'; c.fillText('MOLOSSIA', 64, 60); c.font = '500 13px Rubik'; c.fillText('ENTRY', 64, 80); });
  const mark = at(mesh(new THREE.PlaneGeometry(0.07, 0.07).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ map: markT, transparent: true, roughness: 0.9, depthWrite: false }), { cast: false }), 0.055, 0.0165, 0.01, g); mark.userData.noClip = true;
  g.userData.mark = mark; return g;
}
export function makeCoin(r = 0.016, col = '#c8a858') { return mesh(cyl(r, r, 0.004, 16), sm(col, 0.3, { metal: 0.7 })); }
export function makeNote(value = '5', col = '#4a7a5a') { const t = canvasTex(256, 120, (c, w, h) => { c.fillStyle = '#e4ddc4'; c.fillRect(0, 0, w, h); c.fillStyle = col; c.fillRect(6, 6, w - 12, h - 12); c.fillStyle = '#e4ddc4'; c.fillRect(14, 14, w - 28, h - 28);
    c.fillStyle = col; c.font = '700 22px Rubik'; c.textAlign = 'center'; c.fillText('BANK OF MOLOSSIA', w / 2, 44); c.font = '700 44px "Playfair Display"'; c.fillText(value, w / 2, 94); c.font = '500 16px Rubik'; c.fillText('VALORA', 40, 98); c.fillText('VALORA', w - 40, 98); });
  return mesh(box(0.156, 0.002, 0.073), [sm('#e4ddc4'), sm('#e4ddc4'), lam(t, 0.85), sm('#e4ddc4'), sm('#e4ddc4'), sm('#e4ddc4')]); }
export function makeDoughTube() { // a refrigerated tube of chocolate-chip cookie dough (generic label), lying on its side along x
  const t = canvasTex(256, 128, (c, w, h) => { c.fillStyle = '#e8e2d2'; c.fillRect(0, 0, w, h); c.fillStyle = '#2a5ab8'; c.fillRect(0, 22, w, 84); c.fillStyle = '#f4f0e4'; c.font = 'italic 700 26px "Playfair Display"'; c.textAlign = 'center'; c.fillText('cookie dough', w / 2, 62); c.font = '500 15px Rubik'; c.fillText('CHOCOLATE CHIP', w / 2, 88);
    c.fillStyle = '#6a3a1a'; for (let i = 0; i < 9; i++) c.fillRect(20 + i * 26, 100, 7, 5); });
  const g = new THREE.Group(); const body = at(mesh(new THREE.CylinderGeometry(0.032, 0.032, 0.2, 18, 1, true).rotateZ(Math.PI / 2), lam(t, 0.5)), 0, 0.032, 0, g); body.material.side = THREE.DoubleSide;
  for (const s of [-1, 1]) at(mesh(new THREE.CylinderGeometry(0.03, 0.026, 0.012, 18).rotateZ(Math.PI / 2), sm('#c8c8cc', 0.3, { metal: 0.7 })), s * 0.106, 0.032, 0, g);
  return g;
}
// a framed wall map (a texture), w x h, facing +z
export function makeWallMap(tex, w = 1.6, h = 0.94) {
  const g = new THREE.Group();
  at(mesh(box(w + 0.08, h + 0.08, 0.03), sm('#5a3e26', 0.6)), 0, 0, 0.015, g); at(mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.8 }), { cast: false }), 0, 0, 0.036, g);
  return g;
}
export function makePin(col = '#d22018') { const g = new THREE.Group(); at(mesh(new THREE.SphereGeometry(0.022, 8, 6), sm(col, 0.4)), 0, 0, 0.05, g); at(mesh(cyl(0.003, 0.003, 0.05, 4).rotateX(Math.PI / 2), sm('#c0c0c0', 0.3, { metal: 0.8 })), 0, 0, 0.025, g); return g; }

// ---------------- outside ----------------
export function makeMailbox() { // a US rural mailbox on a wooden post: a hollow steel box (rounded top) open at the front, a door hinged at the
  // bottom (userData.setDoor(k), 0 shut .. 1 open flat), a red flag on the side (userData.setFlag(k), 0 down .. 1 up). Door faces +z.
  const g = new THREE.Group(), steel = sm('#9aa0a6', 0.4, { metal: 0.6 }), inner = sm('#3a3e42', 0.8);
  const steelD = steel.clone(); steelD.side = THREE.DoubleSide;
  at(mesh(box(0.1, 1.0, 0.1), sm('#6a5038', 0.8)), 0, 0.5, 0, g);
  const bx = at(new THREE.Group(), 0, 1.0, 0.05, g);   // the box: floor at y 0, front at z 0.25, back at z -0.25
  at(mesh(box(0.24, 0.012, 0.5), steel), 0, 0.006, 0, bx);
  for (const s of [-1, 1]) at(mesh(box(0.012, 0.08, 0.5), steel), s * 0.114, 0.052, 0, bx);
  const top = at(mesh(new THREE.CylinderGeometry(0.12, 0.12, 0.5, 14, 1, true, -Math.PI / 2, Math.PI), steelD), 0, 0.092, 0, bx); top.rotation.x = -Math.PI / 2;
  at(mesh(box(0.24, 0.092, 0.012), steel), 0, 0.046, -0.256, bx); const cap = at(mesh(new THREE.CircleGeometry(0.12, 14, 0, Math.PI), steelD), 0, 0.092, -0.25, bx); cap.rotation.y = Math.PI;
  at(mesh(box(0.2, 0.004, 0.46), inner, { cast: false }), 0, 0.014, 0, bx);   // a dark liner on the floor inside
  const dsh = new THREE.Shape(); dsh.moveTo(-0.122, 0); dsh.lineTo(0.122, 0); dsh.lineTo(0.122, 0.092); dsh.absarc(0, 0.092, 0.122, 0, Math.PI, false); dsh.lineTo(-0.122, 0);
  const dg = new THREE.ExtrudeGeometry(dsh, { depth: 0.012, bevelEnabled: false });
  const hinge = at(new THREE.Group(), 0, 0, 0.252, bx); at(mesh(dg, steel), 0, 0, 0, hinge);
  at(mesh(box(0.05, 0.02, 0.03), sm('#5a5e62', 0.5, { metal: 0.6 })), 0, 0.16, 0.026, hinge);
  const fl = at(new THREE.Group(), 0.135, 0.08, -0.08, bx); at(mesh(box(0.012, 0.03, 0.2), sm('#c82018', 0.5)), 0, 0, 0.1, fl); at(mesh(box(0.024, 0.09, 0.07), sm('#c82018', 0.5)), 0.003, 0.03, 0.2, fl);
  g.userData.setDoor = k => { hinge.rotation.x = k * 1.62; };
  g.userData.setFlag = k => { fl.rotation.x = -k * Math.PI / 2; };
  g.userData.box = bx; return g;
}
export function makeEnvelope() { const t = canvasTex(128, 64, (c, w, h) => { c.fillStyle = '#f4f0e6'; c.fillRect(0, 0, w, h); c.fillStyle = '#c8202a'; c.fillRect(w - 26, 6, 18, 22); c.fillStyle = 'rgba(40,40,60,0.6)'; for (let i = 0; i < 3; i++) c.fillRect(40, 30 + i * 8, 50, 3); });
  return mesh(box(0.2, 0.004, 0.1), [sm('#f4f0e6'), sm('#f4f0e6'), lam(t, 0.8), sm('#f4f0e6'), sm('#f4f0e6'), sm('#f4f0e6')]); }
export function makeFlashlight() { const g = new THREE.Group(), k = sm('#2a2a2c', 0.4, { metal: 0.4 }); at(mesh(cyl(0.022, 0.022, 0.2, 10).rotateX(Math.PI / 2), k), 0, 0, 0, g); at(mesh(cyl(0.034, 0.024, 0.05, 10).rotateX(Math.PI / 2), k), 0, 0, 0.12, g);
  at(mesh(new THREE.CircleGeometry(0.03, 12), new THREE.MeshStandardMaterial({ color: '#fff8e0', emissive: '#fff4d0', emissiveIntensity: 2 }), { cast: false }), 0, 0, 0.151, g); return g; }
export function makePen() { const g = new THREE.Group(); at(mesh(cyl(0.006, 0.006, 0.14, 6), sm('#1a1a3a', 0.3)), 0, 0.07, 0, g); at(mesh(new THREE.ConeGeometry(0.006, 0.02, 6).rotateX(Math.PI), sm('#c8a040', 0.3, { metal: 0.8 })), 0, -0.01, 0, g); return g; }
export function makePaper() { const t = canvasTex(128, 180, (c, w, h) => { c.fillStyle = '#f6f2e8'; c.fillRect(0, 0, w, h); c.fillStyle = '#2a5aa8'; c.fillRect(44, 10, 40, 5); c.fillStyle = '#2e8a3e'; c.fillRect(44, 20, 40, 5); c.fillStyle = 'rgba(40,40,60,0.55)'; c.font = '700 11px Rubik'; c.textAlign = 'center'; c.fillText('DECREE', w / 2, 42); for (let y = 54; y < 150; y += 9) c.fillRect(14, y, 70 + ((y * 13) % 30), 3); });
  return mesh(box(0.21, 0.003, 0.297), [sm('#f6f2e8'), sm('#f6f2e8'), lam(t, 0.9), sm('#f6f2e8'), sm('#f6f2e8'), sm('#f6f2e8')], { cast: false }); }
export function makeLectern() { const g = new THREE.Group(), w = sm('#6a4a2e', 0.6); at(mesh(box(0.6, 1.0, 0.4), w), 0, 0.5, 0, g); const top = at(mesh(box(0.66, 0.04, 0.5), sm('#5a3e26', 0.6)), 0, 1.08, 0.0, g); top.rotation.x = -0.18;
  const t = canvasTex(128, 128, (c, ww, h) => { c.fillStyle = '#2a5aa8'; c.fillRect(0, 0, ww, h / 3); c.fillStyle = '#f4f2ec'; c.fillRect(0, h / 3, ww, h / 3); c.fillStyle = '#2e8a3e'; c.fillRect(0, 2 * h / 3, ww, h / 3); });
  at(mesh(new THREE.PlaneGeometry(0.4, 0.4), lam(t, 0.8), { cast: false }), 0, 0.6, 0.206, g); return g; }
export function makeSpatula() { const g = new THREE.Group(); at(mesh(cyl(0.01, 0.01, 0.3, 6), sm('#2a2a2a', 0.5)), 0, 0.15, 0, g); at(mesh(box(0.08, 0.1, 0.004), sm('#c8ccd0', 0.3, { metal: 0.8 })), 0, -0.04, 0, g); return g; }
export function makeGrill() { // a kettle grill on three legs, lid raised to one side
  const g = new THREE.Group(), k = sm('#1a1a1c', 0.35, { metal: 0.3 });
  const bowl = at(mesh(new THREE.SphereGeometry(0.29, 14, 8, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2), k), 0, 0.82, 0, g); bowl.material.side = THREE.DoubleSide;
  for (let i = 0; i < 3; i++) { const a = i / 3 * Math.PI * 2, l = at(mesh(cyl(0.015, 0.015, 0.78, 6), k), Math.sin(a) * 0.17, 0.38, Math.cos(a) * 0.17, g); l.rotation.set(Math.cos(a) * 0.18, 0, -Math.sin(a) * 0.18); }
  at(mesh(cyl(0.27, 0.27, 0.006, 16), sm('#8a8a8a', 0.4, { metal: 0.7 })), 0, 0.8, 0, g);   // grate
  for (const [x, z] of [[-0.08, 0.05], [0.09, -0.04], [0.02, 0.12]]) at(mesh(rbox(0.12, 0.03, 0.08, 0.01), sm('#5a2a16', 0.7)), x, 0.818, z, g);   // burgers on the grate
  return g;
}
export function makePicnicTable() { const g = new THREE.Group(), w = sm('#8a6a44', 0.8);
  at(mesh(box(1.8, 0.05, 0.8), w), 0, 0.74, 0, g); for (const s of [-1, 1]) { at(mesh(box(1.8, 0.04, 0.26), w), 0, 0.44, s * 0.6, g); for (const x of [-0.7, 0.7]) { const l = at(mesh(box(0.07, 0.8, 0.07), w), x, 0.38, s * 0.3, g); l.rotation.x = -s * 0.42; } }
  return g; }
// bunting: small triangular pennants in Molossia's colours on a line between two points
export function makeBunting(a, b, n = 14, sag = 0.35) {
  const g = new THREE.Group(), cols = ['#2a5aa8', '#f4f2ec', '#2e8a3e'];
  const pts = []; for (let i = 0; i <= 20; i++) { const k = i / 20; pts.push(a.clone().lerp(b, k).add(V(0, -sag * 4 * k * (1 - k), 0))); }
  const line = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 24, 0.006, 4), sm('#e8e8e8', 0.6)); line.userData.noClip = true; g.add(line);
  const tri = new THREE.BufferGeometry().setFromPoints([V(-0.09, 0, 0), V(0.09, 0, 0), V(0, -0.2, 0)]); tri.computeVertexNormals();
  for (let i = 1; i < n; i++) { const k = i / n, p = a.clone().lerp(b, k).add(V(0, -sag * 4 * k * (1 - k) - 0.008, 0)); const m = new THREE.Mesh(tri, new THREE.MeshStandardMaterial({ color: cols[i % 3], roughness: 0.8, side: THREE.DoubleSide })); m.position.copy(p); m.lookAt(p.clone().add(V(-(b.z - a.z), 0, b.x - a.x))); m.userData.noClip = true; g.add(m); }
  return g;
}
export function makeTrack(len = 8) { // narrow-gauge garden railway: two rails on sleepers along x (rail tops at 0.08)
  const g = new THREE.Group(); for (let x = -len / 2 + 0.15; x < len / 2; x += 0.3) at(mesh(box(0.08, 0.04, 0.42), sm('#5a4434', 0.9)), x, 0.02, 0, g);
  for (const s of [-1, 1]) at(mesh(box(len, 0.04, 0.025), sm('#6a6a6e', 0.4, { metal: 0.7 })), 0, 0.06, s * 0.13, g);
  return g;
}
export function makeLoco() { // a small live-steam-style garden locomotive, forward +x, wheels on the rails at y 0.08
  const g = new THREE.Group(), red = sm('#8a1e1a', 0.4), k = sm('#1a1a1c', 0.5), brass = sm('#c8a040', 0.3, { metal: 0.8 });
  at(mesh(box(0.9, 0.06, 0.34), k), 0, 0.17, 0, g);
  at(mesh(cyl(0.13, 0.13, 0.5, 14).rotateZ(Math.PI / 2), red), 0.15, 0.34, 0, g); at(mesh(cyl(0.135, 0.135, 0.03, 14).rotateZ(Math.PI / 2), brass), 0.25, 0.34, 0, g);
  at(mesh(cyl(0.04, 0.05, 0.16, 10), k), 0.33, 0.54, 0, g); at(mesh(box(0.3, 0.34, 0.34), red), -0.28, 0.37, 0, g); at(mesh(box(0.36, 0.03, 0.4), k), -0.28, 0.555, 0, g);
  for (const x of [-0.25, 0.05, 0.3]) for (const s of [-1, 1]) at(mesh(cyl(0.075, 0.075, 0.03, 12).rotateX(Math.PI / 2), k), x, 0.155, s * 0.13, g);
  return g;
}
export function makeSUV(col = '#7a8a96') { // a present-day mid-size SUV, forward +z, about 4.7 m
  const g = new THREE.Group(), b = sm(col, 0.3, { metal: 0.4 }), k = sm('#141416', 0.6), gl = sm('#1a2430', 0.1, { metal: 0.4 }), T = sm('#121212', 0.9);
  at(mesh(rbox(1.86, 0.72, 4.7, 0.08), b), 0, 0.76, 0, g); at(mesh(rbox(1.7, 0.6, 2.6, 0.08), b), 0, 1.4, -0.35, g);
  at(mesh(box(1.58, 0.5, 0.02), gl), 0, 1.42, 0.956, g); at(mesh(box(1.58, 0.44, 0.02), gl), 0, 1.42, -1.656, g); for (const s of [-1, 1]) at(mesh(box(0.02, 0.44, 2.3), gl), s * 0.856, 1.43, -0.35, g);
  for (const s of [-1, 1]) { at(mesh(box(0.36, 0.12, 0.03), sm('#fff6dc', 0.2, { emissive: '#fff2d0', ei: 0.6 })), s * 0.66, 0.92, 2.351, g); at(mesh(box(0.3, 0.1, 0.03), sm('#a01010', 0.3, { emissive: '#ff2010', ei: 0.3 })), s * 0.7, 0.95, -2.351, g); }
  at(mesh(box(1.9, 0.2, 0.14), k), 0, 0.48, 2.33, g); at(mesh(box(1.9, 0.2, 0.14), k), 0, 0.48, -2.33, g);
  const wheels = []; for (const [x, z] of [[-0.86, 1.45], [0.86, 1.45], [-0.86, -1.45], [0.86, -1.45]]) { const w = at(new THREE.Group(), x, 0.38, z, g); at(mesh(cyl(0.38, 0.38, 0.26, 16).rotateZ(Math.PI / 2), T), 0, 0, 0, w); at(mesh(cyl(0.2, 0.2, 0.27, 8).rotateZ(Math.PI / 2), sm('#9aa0a6', 0.3, { metal: 0.7 })), 0, 0, 0, w); wheels.push(w); }
  g.userData.wheels = wheels; return g;
}
export function makeTrabant(col = '#9ab0b4') { // Trabant 601: a small two-door saloon with a flat bonnet, a thin roof and a short boot, about 3.5 m, forward +z
  const g = new THREE.Group(), b = sm(col, 0.45), w = sm('#f0ece4', 0.5), k = sm('#141416', 0.6), gl = sm('#1a2430', 0.1, { metal: 0.4 }), T = sm('#121212', 0.9);
  at(mesh(rbox(1.5, 0.52, 3.5, 0.06), b), 0, 0.56, 0, g); at(mesh(rbox(1.36, 0.46, 1.7, 0.05), b), 0, 1.04, -0.2, g); at(mesh(box(1.38, 0.03, 1.72), w), 0, 1.285, -0.2, g);   // white roof cap 1 cm above the cabin top
  at(mesh(box(1.24, 0.36, 0.02), gl), 0, 1.05, 0.656, g); at(mesh(box(1.2, 0.32, 0.02), gl), 0, 1.05, -1.056, g); for (const s of [-1, 1]) at(mesh(box(0.02, 0.32, 1.5), gl), s * 0.686, 1.06, -0.2, g);
  for (const s of [-1, 1]) at(mesh(cyl(0.08, 0.08, 0.03, 12).rotateX(Math.PI / 2), sm('#fff6dc', 0.2, { emissive: '#fff2d0', ei: 0.5 })), s * 0.55, 0.66, 1.761, g);
  at(mesh(box(1.4, 0.12, 0.1), w), 0, 0.36, 1.76, g); at(mesh(box(1.4, 0.12, 0.1), w), 0, 0.36, -1.76, g);
  for (const [x, z] of [[-0.62, 1.15], [0.62, 1.15], [-0.62, -1.1], [0.62, -1.1]]) { const wh = at(new THREE.Group(), x, 0.3, z, g); at(mesh(cyl(0.3, 0.3, 0.2, 14).rotateZ(Math.PI / 2), T), 0, 0, 0, wh); at(mesh(cyl(0.15, 0.15, 0.21, 8).rotateZ(Math.PI / 2), w), 0, 0, 0, wh); }
  return g;
}
export function tube(points, r, m, seg = 24) { return new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(points), seg, r, 6), m); }
