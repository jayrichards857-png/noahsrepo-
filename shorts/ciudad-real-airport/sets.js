// Sets for the Ciudad Real airport Short: the La Mancha plain with the airport (terminal inside and out, runway,
// apron, tower, car park), the construction site that becomes it, and a court auction room. 1 unit = 1 m.
import { THREE, mat, mesh, rbox, box, cyl, at, V, rng, clamp, lerp, mergeGeometries, shade } from './engine.js';
import { glowSprite } from './plane.js';

const sm = (c, rough = 0.7, extra = {}) => mat(c, { rough, flat: false, ...extra });
export const canvasTex = (w, h, draw, rep = null) => { const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'); draw(g, w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; if (rep) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep); } t.userData = { c, g }; return t; };
const merged = (geos, m, o) => mesh(mergeGeometries(geos), m, o);
const B = (w, h, d, x, y, z) => new THREE.BoxGeometry(w, h, d).translate(x, y, z);
const flat = (w, d, x, z, y = 0) => new THREE.PlaneGeometry(w, d).rotateX(-Math.PI / 2).translate(x, y, z);
const polyOff = m => { m.polygonOffset = true; m.polygonOffsetFactor = -2; m.polygonOffsetUnits = -2; return m; };

// ---------------- layout ----------------
export const T = { x0: -110, x1: 110, z0: -22, z1: 22, roofY: 13.6 };   // terminal footprint
export const RWY = { z: -380, x0: -2000, x1: 2000, w: 60 };
export const STAND = V(110, 0, -86);                                     // remote stand (jet nose toward the terminal)
export const RIDGE = { z: 1650, h: 34 };
export const ridgeH = (x, z) => RIDGE.h * Math.exp(-(((z - RIDGE.z) / 130) ** 2)) * clamp(1 - (Math.abs(x) - 500) / 500, 0, 1);

// ---------------- props ----------------
export function oliveTree(R) {
  const g = new THREE.Group();
  const trunk = at(mesh(cyl(0.16, 0.26, 1.4, 6), sm('#6a5440', 0.9)), 0, 0.7, 0, g); trunk.rotation.z = (R() - 0.5) * 0.3;
  const leaf = mat('#7f8a5e', { rough: 0.95 });
  for (let k = 0; k < 3; k++) { const b = at(mesh(new THREE.IcosahedronGeometry(0.9 + R() * 0.4, 0), leaf), (R() - 0.5) * 1.1, 1.7 + R() * 0.6, (R() - 0.5) * 1.1, g); b.scale.y = 0.75; b.rotation.set(R() * 3, R() * 3, R() * 3); }
  return g;
}
function windmill(R) { // La Mancha style: white round tower, dark conical cap, four lattice sails
  const g = new THREE.Group();
  const white = sm('#efe9dc', 0.95), cap = sm('#3e3a36', 0.8), wood = sm('#5a4634', 0.85);
  at(mesh(cyl(3.0, 3.5, 9, 14), white), 0, 4.5, 0, g);
  at(mesh(new THREE.ConeGeometry(3.4, 3.4, 14), cap), 0, 10.7, 0, g);
  at(mesh(box(1.1, 2.0, 0.3), sm('#4a3626', 0.8)), 0, 1.0, 3.42, g);
  for (const [y, a] of [[5.2, 0.4], [7.4, -0.9]]) { const w = at(mesh(box(0.6, 0.8, 0.3), sm('#3a2c22', 0.8)), Math.sin(a) * 3.15, y, Math.cos(a) * 3.15, g); w.rotation.y = a; }
  const hub = at(new THREE.Group(), 0, 9.6, 3.4, g); hub.rotation.x = -0.12;
  at(mesh(cyl(0.35, 0.35, 0.8, 8), wood), 0, 0, -0.2, hub).rotation.x = Math.PI / 2;
  const sails = at(new THREE.Group(), 0, 0, 0.25, hub);
  for (let k = 0; k < 4; k++) {
    const arm = at(new THREE.Group(), 0, 0, 0, sails); arm.rotation.z = k * Math.PI / 2;
    at(mesh(box(0.22, 10.5, 0.22), wood), 0, 5.2, 0, arm);
    const frame = [];
    for (let i = 0; i < 9; i++) frame.push(B(1.9, 0.07, 0.07, 1.0, 1.6 + i * 1.08, 0.08));
    frame.push(B(0.07, 9, 0.07, 1.95, 5.9, 0.08));
    at(merged(frame, wood), 0, 0, 0, arm);
  }
  return { g, sails };
}
export function makeCar(color = '#a24a3a') {
  const g = new THREE.Group(), body = sm(color, 0.45, { metal: 0.25 }), dark = sm('#1d2228', 0.2, { metal: 0.3 }), tyre = sm('#1a1a1a', 0.85), chrome = sm('#c9ccd0', 0.3, { metal: 0.7 });
  at(mesh(rbox(1.72, 0.62, 3.9, 0.16), body), 0, 0.62, 0, g);
  at(mesh(rbox(1.56, 0.6, 2.1, 0.18), body), 0, 1.15, -0.25, g);
  at(mesh(rbox(1.6, 0.46, 1.9, 0.12), dark), 0, 1.17, -0.25, g); // windows band
  const ws = at(mesh(box(1.42, 0.5, 0.04), dark), 0, 1.13, 0.83, g); ws.rotation.x = -0.55;
  for (const [x, z] of [[-0.78, 1.25], [0.78, 1.25], [-0.78, -1.25], [0.78, -1.25]]) { at(mesh(cyl(0.33, 0.33, 0.24, 14), tyre), x, 0.33, z, g).rotation.z = Math.PI / 2; at(mesh(cyl(0.17, 0.17, 0.26, 10), chrome), x, 0.33, z, g).rotation.z = Math.PI / 2; }
  for (const s of [-1, 1]) { at(mesh(rbox(0.32, 0.14, 0.06, 0.03), mat('#fff6dc', { emissive: '#fff1c8', ei: 0.4 })), s * 0.58, 0.72, 1.95, g); at(mesh(rbox(0.3, 0.14, 0.06, 0.03), mat('#a01d1d', { emissive: '#7a1010', ei: 0.3 })), s * 0.6, 0.78, -1.95, g); }
  at(mesh(box(1.5, 0.1, 0.08), chrome), 0, 0.45, 1.97, g); at(mesh(box(1.5, 0.1, 0.08), chrome), 0, 0.45, -1.97, g);
  const sign = canvasTex(512, 300, (c, w, h) => { c.fillStyle = '#fbf6e8'; c.fillRect(0, 0, w, h); c.strokeStyle = '#b3201e'; c.lineWidth = 16; c.strokeRect(8, 8, w - 16, h - 16); c.fillStyle = '#b3201e'; c.font = '800 92px "Playfair Display"'; c.textAlign = 'center'; c.fillText('SE VENDE', w / 2, 118); c.fillStyle = '#1f1a15'; c.font = '700 96px "Playfair Display"'; c.fillText('12.000 €', w / 2, 238); });
  const sg = at(mesh(new THREE.PlaneGeometry(0.62, 0.36), new THREE.MeshStandardMaterial({ map: sign, roughness: 0.8 }), { cast: false }), 0.32, 0.03, 0.035, ws);
  return { g, sign: sg };
}
export function makeTruck(kind = 'dump', color = '#d9a233') {
  const g = new THREE.Group(), paint = sm(color, 0.55), dark = sm('#22262b', 0.4), tyre = sm('#1a1a1a', 0.85), grey = sm('#8a8a86', 0.7);
  at(mesh(rbox(2.4, 2.2, 2.0, 0.15), paint), 0, 2.0, 3.2, g);
  at(mesh(box(2.2, 0.9, 0.06), dark), 0, 2.45, 4.22, g);
  at(mesh(box(2.3, 0.5, 6.6), grey), 0, 0.95, 0.4, g);
  for (const z of [3.1, -0.4, -1.9]) for (const s of [-1, 1]) at(mesh(cyl(0.55, 0.55, 0.45, 12), tyre), s * 1.05, 0.55, z, g).rotation.z = Math.PI / 2;
  let drum = null;
  if (kind === 'dump') { at(mesh(box(2.4, 1.3, 4.2), paint), 0, 1.9, -0.6, g); at(mesh(box(2.1, 0.5, 3.9), sm('#8a6a48', 1)), 0, 2.45, -0.6, g); }
  else { drum = at(new THREE.Group(), 0, 2.25, -0.7, g); drum.rotation.x = -0.25; const d = at(mesh(new THREE.CylinderGeometry(0.9, 1.3, 4.2, 12), sm('#e8e2d4', 0.5)), 0, 0, 0, drum); d.rotation.x = Math.PI / 2; for (let k = 0; k < 4; k++) { const s = at(mesh(box(0.12, 0.12, 4.0), sm('#c23b2b', 0.6)), 0, 0, 0, drum); s.position.set(Math.cos(k * 1.57) * 1.1, Math.sin(k * 1.57) * 1.1, 0); } }
  return { g, drum };
}
export function makeCrane() {
  const g = new THREE.Group(), y = sm('#e2b13c', 0.55), steel = sm('#5b5f63', 0.5), conc = sm('#a8a49b', 0.95);
  const H = 52, mast = [];
  for (const [x, z] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) mast.push(B(0.2, H, 0.2, x * 0.9, H / 2, z * 0.9));
  for (let k = 0; k < H / 2.2; k++) { const yy = 1 + k * 2.2; for (let f = 0; f < 4; f++) { const ge = new THREE.BoxGeometry(0.1, 2.6, 0.1).rotateZ(k % 2 ? 0.7 : -0.7); const r = f * Math.PI / 2; ge.translate(0, yy, 0.9); ge.rotateY(r); mast.push(ge); } }
  at(merged(mast, y), 0, 0, 0, g);
  at(mesh(box(4, 1.2, 4), conc), 0, 0.6, 0, g);
  const top = at(new THREE.Group(), 0, H, 0, g);
  const jib = [];
  jib.push(B(0.18, 0.18, 52, -0.6, 0, 22), B(0.18, 0.18, 52, 0.6, 0, 22), B(0.18, 0.18, 52, 0, 1.4, 22));
  for (let k = 0; k < 24; k++) { const z = -3 + k * 2.15; jib.push(new THREE.BoxGeometry(0.08, 1.7, 0.08).rotateX(k % 2 ? 0.6 : -0.6).translate(0.3, 0.7, z), new THREE.BoxGeometry(0.08, 1.7, 0.08).rotateX(k % 2 ? -0.6 : 0.6).translate(-0.3, 0.7, z)); }
  jib.push(B(0.2, 0.2, 16, -0.6, 0, -9), B(0.2, 0.2, 16, 0.6, 0, -9), B(0.12, 7, 0.12, 0, 3.5, 0));
  at(merged(jib, y), 0, 0, 0, top);
  at(mesh(box(2.2, 2.4, 3), conc), 0, -0.6, -15.5, top);
  at(mesh(rbox(1.8, 1.8, 2, 0.1), sm('#e8e4da', 0.5)), 1.6, -1.0, 1.2, top);
  at(mesh(box(1.5, 1.0, 0.05), sm('#24313c', 0.2)), 1.6, -0.8, 2.22, top);
  const trolley = at(new THREE.Group(), 0, -0.2, 30, top);
  at(mesh(box(1.4, 0.4, 1.2), steel), 0, 0, 0, trolley);
  const cable = at(mesh(cyl(0.03, 0.03, 1, 4), steel, { cast: false }), 0, 0, 0, trolley);
  const hook = at(new THREE.Group(), 0, -20, 0, trolley);
  at(mesh(box(0.5, 0.6, 0.3), sm('#c23b2b', 0.5)), 0, 0, 0, hook);
  const load = at(merged([B(0.35, 0.5, 9, 0, -1.6, 0), B(0.35, 0.5, 9, 0.45, -1.6, 0), B(0.35, 0.5, 9, -0.45, -1.6, 0)], sm('#8c4b32', 0.6)), 0, 0, 0, hook);
  const set = (yaw, reach, drop) => { top.rotation.y = yaw; trolley.position.z = reach; hook.position.y = -drop; cable.scale.y = drop; cable.position.y = -drop / 2; };
  return { g, top, set, H };
}
function hardHat(color = '#f2c230') {
  const g = new THREE.Group(), m = sm(color, 0.45);
  const dome = at(mesh(new THREE.SphereGeometry(0.28, 14, 7, 0, Math.PI * 2, 0, Math.PI / 2), m), 0, 0.43, -0.01, g); dome.scale.set(0.95, 0.72, 1.0);
  at(mesh(cyl(0.3, 0.3, 0.03, 16), m), 0, 0.435, 0.03, g).scale.z = 1.12;
  at(mesh(box(0.05, 0.03, 0.42), m), 0, 0.62, 0, g);
  return g;
}
export { hardHat };
export function suitcase(color) {
  const g = new THREE.Group(), m = sm(color, 0.5), dark = sm('#222', 0.4);
  // hangs from the hand: the telescopic handle in the hand, the case trailing behind and below on its wheels
  const piv = at(new THREE.Group(), 0, 0, 0, g); piv.rotation.x = 0.5;
  at(mesh(box(0.025, 0.42, 0.025), dark), 0.06, -0.2, 0, piv); at(mesh(box(0.025, 0.42, 0.025), dark), -0.06, -0.2, 0, piv);
  at(mesh(rbox(0.38, 0.56, 0.24, 0.05), m), 0, -0.68, 0, piv);
  at(mesh(box(0.16, 0.03, 0.05), dark), 0, 0.0, 0, piv);
  return g;
}

// ---------------- in-world departures board ----------------
export function boardTex() {
  const t = canvasTex(1400, 700, () => {});
  t.userData.draw = (rows) => {
    const g = t.userData.g, w = 1400, h = 700; g.fillStyle = '#121110'; g.fillRect(0, 0, w, h);
    g.fillStyle = '#1e1c1a'; g.fillRect(0, 0, w, 100); g.fillStyle = '#f4ecdc'; g.font = '700 54px "Playfair Display"'; g.fillText('SALIDAS · DEPARTURES', 36, 70);
    g.font = '600 30px "Cormorant Garamond"'; g.fillStyle = '#b8ab95'; ['HORA', 'DESTINO', 'PUERTA', 'ESTADO'].forEach((s, i) => g.fillText(s, [36, 230, 820, 1020][i], 140));
    rows.forEach((r, i) => {
      const y = 180 + i * 64;
      for (let c = 0; c < 21; c++) { g.fillStyle = c % 2 ? '#24211e' : '#211e1b'; const x = 30 + c * 64; if (c === 4 || c === 15 || c === 17) continue; g.fillRect(x, y, 58, 54); g.fillStyle = '#0c0b0a'; g.fillRect(x, y + 26, 58, 2); }
      if (!r) return;
      g.font = '700 42px "Playfair Display"'; g.fillStyle = '#f2d77a';
      const put = (s, c0) => [...s].forEach((ch, k) => { g.fillText(ch, 30 + (c0 + k) * 64 + 29 - g.measureText(ch).width / 2, y + 42); });
      put(r[0], 0); put(r[1], 5); put(r[2], 13); g.fillStyle = r[4] || '#f2d77a'; put(r[3], 15 + 3);
    });
    t.needsUpdate = true;
  };
  return t;
}
export const BOARD_BUSY = [['0905', 'BARCELONA', 'A2', 'ON TIME'], ['0920', 'PARIS', 'A4', 'BOARDING', '#9fe08a'], ['0935', 'LONDRES', 'B1', 'ON TIME'], ['0950', 'PALMA', 'A1', 'ON TIME'], ['1005', 'ROMA', 'B3', 'DELAYED', '#ff8a6a'], ['1020', 'BERLIN', 'A3', 'ON TIME'], ['1040', 'MILAN', 'B2', 'ON TIME'], ['1055', 'AMSTERDAM', 'A5', 'ON TIME']];
export const BOARD_EMPTY = [['1205', 'BARCELONA', 'A1', 'ON TIME'], null, null, null, null, null, null, null];

// ================= THE PLAIN + AIRPORT =================
export function buildWorld(root) {
  const G = at(new THREE.Group(), 0, 0, 0, root), R = rng(2008);
  const W = { G };
  // ---- farmland patchwork ----
  const fields = canvasTex(2048, 2048, (g, w, h) => {
    const cols = ['#c8a35f', '#d6b673', '#a77e52', '#b89c63', '#8b8a57', '#c2a46a', '#9a7c55', '#d1ad66', '#7e8556'];
    let x = 0; while (x < w) { const fw = 30 + R() * 90; let y = 0; while (y < h) { const fh = 40 + R() * 160, c = cols[Math.floor(R() * cols.length)];
      g.fillStyle = c; g.fillRect(x, y, fw + 1, fh + 1);
      g.strokeStyle = shade(c, -0.05); g.lineWidth = 1; g.globalAlpha = 0.5; const vert = R() < 0.5;
      for (let k = 2; k < (vert ? fw : fh); k += 3) { g.beginPath(); if (vert) { g.moveTo(x + k, y); g.lineTo(x + k, y + fh); } else { g.moveTo(x, y + k); g.lineTo(x + fw, y + k); } g.stroke(); }
      g.globalAlpha = 1; y += fh; } x += fw; }
    g.strokeStyle = 'rgba(90,70,45,0.35)'; g.lineWidth = 2; for (let i = 0; i < 18; i++) { g.beginPath(); const y0 = R() * h; g.moveTo(0, y0); g.bezierCurveTo(w * 0.3, y0 + (R() - 0.5) * 300, w * 0.6, y0 + (R() - 0.5) * 300, w, y0 + (R() - 0.5) * 200); g.stroke(); }
  });
  at(mesh(new THREE.PlaneGeometry(16000, 16000).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ map: fields, roughness: 1 }), { cast: false }), 0, -0.3, 0, G);
  // airport grounds: dry grass
  const grass = canvasTex(512, 512, (g, w, h) => { g.fillStyle = '#a99b68'; g.fillRect(0, 0, w, h); for (let i = 0; i < 6000; i++) { g.fillStyle = ['#9c8e5c', '#b3a571', '#a1925f', '#ad9d69', '#958857'][i % 5]; g.fillRect(R() * w, R() * h, 2 + R() * 5, 2 + R() * 5); } }, [120, 30]);
  W.grounds = at(mesh(new THREE.PlaneGeometry(4800, 1400).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ map: grass, roughness: 1 })), 0, -0.05, -150, G);
  W.grounds.receiveShadow = true;
  // ---- the windmill ridge ----
  const rg = new THREE.PlaneGeometry(2400, 700, 120, 40).rotateX(-Math.PI / 2), rp = rg.attributes.position;
  for (let i = 0; i < rp.count; i++) { const x = rp.getX(i), z = rp.getZ(i) + RIDGE.z; rp.setY(i, ridgeH(x, z) - 0.25 + Math.sin(x * 0.03) * 0.6); }
  rg.computeVertexNormals();
  at(mesh(rg, mat('#a8915e', { rough: 1 })), 0, 0, RIDGE.z, G);
  W.mills = [];
  for (const [x, dz] of [[-60, -12], [-10, 4], [40, -6], [95, 8], [150, -4], [-120, 6]]) { const m = windmill(R), z = RIDGE.z + dz; m.g.position.set(x, ridgeH(x, z) - 0.4, z); m.g.rotation.y = Math.PI + (R() - 0.5) * 0.5; G.add(m.g); W.mills.push(m); }
  // ---- olive groves (rows) ----
  const ot = oliveTree(rng(4)), trunkG = [], crownG = [];
  ot.updateMatrixWorld(true); ot.traverse(o => { if (o.isMesh) { const g = o.geometry.clone().applyMatrix4(o.matrixWorld); (o.material.color.getHexString() === '6a5440' ? trunkG : crownG).push(g); } });
  const tG = mergeGeometries(trunkG), cG = mergeGeometries(crownG), spots = [];
  const grove = (x0, z0, nx, nz, dx = 9, dz = 9) => { for (let i = 0; i < nx; i++) for (let j = 0; j < nz; j++) spots.push([x0 + i * dx + (R() - 0.5) * 1.5, z0 + j * dz + (R() - 0.5) * 1.5]); };
  grove(-560, 420, 30, 14); grove(240, 380, 34, 16); grove(-700, 820, 50, 10); grove(120, 900, 40, 12); grove(-300, 1250, 60, 8); grove(-900, -900, 40, 20); grove(400, -1000, 40, 16);
  const tI = new THREE.InstancedMesh(tG, sm('#6a5440', 0.9), spots.length), cI = new THREE.InstancedMesh(cG, mat('#7f8a5e', { rough: 0.95 }), spots.length), m4 = new THREE.Matrix4(), q = new THREE.Quaternion();
  spots.forEach(([x, z], i) => { const s = 0.8 + R() * 0.5; q.setFromEuler(new THREE.Euler(0, R() * 6, 0)); m4.compose(V(x, ridgeH(x, z) - 0.2, z), q, V(s, s, s)); tI.setMatrixAt(i, m4); cI.setMatrixAt(i, m4); });
  tI.castShadow = cI.castShadow = true; tI.receiveShadow = cI.receiveShadow = true; G.add(tI, cI);
  // ---- distant sierras ----
  const hillM = mat('#8e8a70', { rough: 1 });
  for (let i = 0; i < 26; i++) { const a = (i / 26) * Math.PI * 2 + R() * 0.2, r = 5200 + R() * 1800; const h = at(mesh(new THREE.ConeGeometry(500 + R() * 700, 120 + R() * 260, 7), hillM, { cast: false }), Math.cos(a) * r, -10, Math.sin(a) * r, G); h.scale.z = 0.5 + R() * 0.6; h.rotation.y = R() * 3; }

  // ================= AIRPORT =================
  const paving = at(new THREE.Group(), 0, 0, 0, G); W.paving = paving;
  const conc = new THREE.MeshStandardMaterial({ color: '#c4bba9', roughness: 0.9 }), asph = new THREE.MeshStandardMaterial({ color: '#5f5c57', roughness: 0.92 });
  // apron + taxiways
  at(merged([flat(560, 160, 0, -102), flat(26, 200, -220, -270), flat(26, 200, 220, -270)], conc), 0, 0, 0, paving);
  const apronLines = []; const lineY = 0.03;
  for (const x of [-50, 30, 110, 190]) { apronLines.push(flat(0.35, 60, x, -60, lineY)); apronLines.push(flat(10, 0.35, x, -88, lineY)); }
  apronLines.push(flat(520, 0.35, 0, -150, lineY)); apronLines.push(flat(0.35, 200, -220, -270, lineY)); apronLines.push(flat(0.35, 200, 220, -270, lineY));
  at(merged(apronLines, polyOff(sm('#e0b43a', 0.7))), 0, 0, 0, paving);
  // runway
  at(mesh(flat(RWY.x1 - RWY.x0, RWY.w, 0, RWY.z), asph), 0, 0.01, 0, G);
  const rm = [];
  for (let x = RWY.x0 + 160; x < RWY.x1 - 160; x += 50) rm.push(flat(30, 0.9, x, RWY.z, 0.04));
  for (const s of [-1, 1]) rm.push(flat(RWY.x1 - RWY.x0, 0.9, 0, RWY.z + s * (RWY.w / 2 - 1.5), 0.04));
  for (const end of [RWY.x0 + 12, RWY.x1 - 12]) for (let i = 0; i < 8; i++) for (const s of [-1, 1]) rm.push(flat(30, 1.8, end + (end < 0 ? 10 : -10), RWY.z + s * (4 + i * 3), 0.04));
  for (const end of [RWY.x0 + 300, RWY.x1 - 300]) for (const s of [-1, 1]) rm.push(flat(45, 6, end, RWY.z + s * 10, 0.04));
  for (const [end, d] of [[RWY.x0 + 600, 1], [RWY.x1 - 600, -1]]) for (const s of [-1, 1]) for (let i = 0; i < 2; i++) rm.push(flat(22, 1.8, end, RWY.z + s * (7 + i * 3.2), 0.04));
  at(merged(rm, polyOff(sm('#e9e6de', 0.6))), 0, 0, 0, G);
  const numTex = n => canvasTex(256, 256, (g) => { g.fillStyle = '#e9e6de'; g.font = '800 200px Arial'; g.textAlign = 'center'; g.fillText(n, 128, 200); });
  for (const [n, x, rot] of [['10', RWY.x0 + 80, Math.PI / 2], ['28', RWY.x1 - 80, -Math.PI / 2]]) { const p = at(mesh(new THREE.PlaneGeometry(22, 22), polyOff(new THREE.MeshStandardMaterial({ map: numTex(n), transparent: true, roughness: 0.6 })), { cast: false }), x, 0.05, RWY.z, G); p.rotation.set(-Math.PI / 2, 0, rot); }
  const edgeL = []; for (let x = RWY.x0; x <= RWY.x1; x += 60) for (const s of [-1, 1]) edgeL.push(new THREE.CylinderGeometry(0.15, 0.2, 0.4, 6).translate(x, 0.2, RWY.z + s * (RWY.w / 2 + 1)));
  at(merged(edgeL, mat('#efe6c8', { emissive: '#fff0c0', ei: 0.3 })), 0, 0, 0, G);
  // landside: curb road, car park, access road
  at(merged([flat(440, 12, 0, 36), flat(14, 3000, 0, 1730)], asph), 0, 0, 0, paving);
  at(mesh(flat(240, 8, 0, 26), sm('#cfc6b4', 0.8)), 0, 0.02, 0, paving);
  const bays = canvasTex(512, 512, (g, w, h) => { g.fillStyle = '#625f5a'; g.fillRect(0, 0, w, h); for (let i = 0; i < 4000; i++) { g.fillStyle = R() < 0.5 ? '#5a5752' : '#6a6761'; g.fillRect(R() * w, R() * h, 2, 2); } g.fillStyle = '#e6e2d8'; for (let i = 0; i <= 8; i++) { g.fillRect(i * 64 - 2, 0, 4, 200); g.fillRect(i * 64 - 2, 312, 4, 200); } g.fillRect(0, 198, w, 4); g.fillRect(0, 310, w, 4); }, [16, 9]);
  at(mesh(flat(320, 180, 0, 140), new THREE.MeshStandardMaterial({ map: bays, roughness: 0.92 })), 0, 0.01, 0, paving);
  const lamps = []; for (let x = -140; x <= 140; x += 40) for (let z = 70; z <= 220; z += 50) { lamps.push(B(0.25, 9, 0.25, x, 4.5, z), B(2.2, 0.2, 0.4, x, 9, z)); }
  at(merged(lamps, sm('#6b6e70', 0.5, { metal: 0.4 })), 0, 0, 0, paving);

  // ---- the terminal ----
  const term = at(new THREE.Group(), 0, 0, 0, G); W.term = term;
  const built = at(new THREE.Group(), 0, 0, 0, term); W.built = built;
  const floorTex = canvasTex(512, 512, (g, w, h) => { g.fillStyle = '#ddd2bb'; g.fillRect(0, 0, w, h); for (let i = 0; i < 3000; i++) { g.fillStyle = R() < 0.5 ? 'rgba(160,140,110,0.12)' : 'rgba(255,255,255,0.12)'; g.fillRect(R() * w, R() * h, 3, 3); } g.fillStyle = '#c4b79e'; g.fillRect(0, 0, w, 3); g.fillRect(0, 0, 3, h); g.fillRect(0, 254, w, 3); g.fillRect(254, 0, 3, h); }, [44, 9]);
  at(mesh(flat(T.x1 - T.x0, T.z1 - T.z0, 0, 0, 0.015), new THREE.MeshStandardMaterial({ map: floorTex, roughness: 0.3, metalness: 0.05 })), 0, 0, 0, built);
  // glass curtain walls with mullions (both long sides)
  const glass = new THREE.MeshStandardMaterial({ color: '#a9c1cc', transparent: true, opacity: 0.16, roughness: 0.05, metalness: 0.3, depthWrite: false });
  const steel = sm('#3a3f45', 0.45, { metal: 0.5 });
  const mull = [];
  for (const z of [T.z0, T.z1]) {
    const gl = at(mesh(new THREE.PlaneGeometry(T.x1 - T.x0, T.roofY - 0.3), glass, { cast: false, receive: false }), 0, (T.roofY - 0.3) / 2, z, built); gl.userData.noAO = true; if (z > 0) gl.userData.front = true;
    for (let x = T.x0; x <= T.x1; x += 3.6) mull.push(B(0.16, T.roofY, 0.24, x, T.roofY / 2, z));
    for (const y of [0.1, 3.4, 6.8, 10.2]) mull.push(B(T.x1 - T.x0, 0.14, 0.24, 0, y, z));
  }
  at(merged(mull, steel), 0, 0, 0, built);
  W.glassMat = glass;
  // end walls
  for (const x of [T.x0, T.x1]) at(mesh(box(0.8, T.roofY, T.z1 - T.z0), sm('#e6dac3', 0.9)), x, T.roofY / 2, 0, built);
  // roof: arched timber-lined strips with skylight gaps
  const roofMats = [sm('#f0ece4', 0.6), sm('#f0ece4', 0.6), sm('#e9e5dd', 0.7), sm('#b98b57', 0.75), sm('#f0ece4', 0.6), sm('#f0ece4', 0.6)];
  const arc = z => T.roofY + 1.5 * (1 - ((z - 2) / 31) ** 2);
  W.roofArc = arc;
  const roof = at(new THREE.Group(), 0, 0, 0, built); W.roof = roof;
  for (let x = -117; x < 117; x += 12.3) {
    const g = new THREE.BoxGeometry(11, 0.9, 62, 1, 1, 24).translate(x + 5.5, 0, 2), p = g.attributes.position;
    for (let i = 0; i < p.count; i++) p.setY(i, p.getY(i) + arc(p.getZ(i)));
    g.computeVertexNormals(); at(mesh(g, roofMats), 0, 0, 0, roof);
  }
  for (let x = -117 + 11; x < 117; x += 12.3) { const g = new THREE.PlaneGeometry(1.3, 62, 1, 24).rotateX(-Math.PI / 2).translate(x + 0.65, 0, 2), p = g.attributes.position; for (let i = 0; i < p.count; i++) p.setY(i, arc(p.getZ(i)) + 0.3); at(mesh(g, glass, { cast: false, receive: false }), 0, 0, 0, roof).userData.noAO = true; }
  // tree columns
  const colM = sm('#f2efe8', 0.5), cols = [];
  for (let x = -96; x <= 96; x += 24) for (const z of [-9, 11]) {
    cols.push(new THREE.CylinderGeometry(0.42, 0.5, 10, 12).translate(x, 5, z));
    for (let k = 0; k < 4; k++) { const a = k * Math.PI / 2 + Math.PI / 4, len = 5.2; const b = new THREE.CylinderGeometry(0.16, 0.22, len, 8).translate(0, len / 2, 0).rotateZ(0.62).rotateY(a).translate(x, 10, z); cols.push(b); }
  }
  for (let x = -96; x <= 96; x += 24) if (x !== 0) cols.push(new THREE.CylinderGeometry(0.3, 0.3, arc(30) - 0.4, 10).translate(x, (arc(30) - 0.4) / 2, 30));
  at(merged(cols, colM), 0, 0, 0, built);
  // ceiling lights (four banks that switch off one after another)
  W.lightBanks = [];
  for (let b = 0; b < 4; b++) {
    const geos = []; for (let x = -105 + b * 55; x < -105 + (b + 1) * 55 - 4; x += 6.15) for (const z of [-16, -4, 6, 16]) geos.push(new THREE.CylinderGeometry(0.55, 0.55, 0.12, 12).translate(x + 3, arc(z) - 0.52, z));
    const lm = new THREE.MeshStandardMaterial({ color: '#fff4dc', emissive: '#ffe6b8', emissiveIntensity: 1.6, roughness: 0.4 });
    const lmesh = at(mesh(mergeGeometries(geos), lm, { cast: false }), 0, 0, 0, built);
    const pl = at(new THREE.PointLight('#ffdcaa', 0, 70, 1.4), -105 + b * 55 + 27, 9, 4, built);
    W.lightBanks.push({ lm, lmesh, pl });
  }
  // landside fascia sign above the entrance
  const fasc = canvasTex(2048, 160, (g, w, h) => { g.fillStyle = '#f2eee6'; g.fillRect(0, 0, w, h); g.fillStyle = '#2b3442'; g.font = '700 104px "Playfair Display"'; g.textAlign = 'center'; g.fillText('AEROPUERTO  CENTRAL  CIUDAD  REAL', w / 2, 116); });
  at(mesh(new THREE.PlaneGeometry(64, 5), new THREE.MeshStandardMaterial({ map: fasc, roughness: 0.7 }), { cast: false }), 0, arc(33) - 2.2, 33.05, built);
  at(mesh(box(64.6, 5.4, 0.5), sm('#f2eee6', 0.7)), 0, arc(33) - 2.2, 32.78, built);
  // entrance vestibule with sliding doors (handles for the chain)
  const ent = at(new THREE.Group(), 0, 0, T.z1, built); W.ent = ent;
  const frameM = sm('#2c3035', 0.4, { metal: 0.5 });
  at(merged([B(12.4, 0.5, 3.2, 0, 4.6, 1.5), B(0.4, 4.8, 3.2, -6.0, 2.4, 1.5), B(0.4, 4.8, 3.2, 6.0, 2.4, 1.5), B(0.25, 4.4, 0.2, -3, 2.2, 3.0), B(0.25, 4.4, 0.2, 3, 2.2, 3.0), B(0.2, 4.4, 0.2, 0, 2.2, 3.05)], frameM), 0, 0, 0, ent);
  for (const x of [-4.5, -1.5, 1.5, 4.5]) { const d = at(mesh(new THREE.PlaneGeometry(2.9, 4.3), glass, { cast: false, receive: false }), x, 2.2, 3.0, ent); d.userData.noAO = true; }
  W.handles = [-0.35, 0.35].map(x => at(mesh(box(0.06, 1.1, 0.06), sm('#c9ccd0', 0.25, { metal: 0.8 })), x, 1.2, 3.18, ent));
  const dep = canvasTex(1024, 140, (g, w, h) => { g.fillStyle = '#1f2630'; g.fillRect(0, 0, w, h); g.fillStyle = '#f2d77a'; g.font = '700 70px "Playfair Display"'; g.textAlign = 'center'; g.fillText('SALIDAS · DEPARTURES', w / 2, 96); });
  W.depSignMat = null;
  // ---- interior: check-in row ----
  const intr = at(new THREE.Group(), 0, 0, 0, built); W.intr = intr;
  const wood = sm('#8a6a48', 0.7), desk = sm('#d9d4ca', 0.5), deskTop = sm('#3a3632', 0.4), belt = sm('#242424', 0.6);
  at(mesh(box(122, 3.4, 0.5), wood), -20, 1.7, -4.4, intr);
  at(mesh(box(122, 0.7, 0.55), sm('#f0e8d8', 0.7)), -20, 3.05, -4.38, intr);
  const deskG = [], topG = [], beltG = [], monG = [];
  W.desks = [];
  for (let i = 0, x = -78; x < 40; x += 2.9, i++) {
    deskG.push(B(1.9, 1.0, 0.75, x, 0.5, -1.9)); topG.push(B(1.95, 0.05, 0.8, x, 1.02, -1.9));
    beltG.push(B(0.75, 0.42, 2.2, x + 1.45, 0.21, -2.9)); monG.push(B(0.42, 0.3, 0.05, x - 0.4, 1.25, -2.1));
    W.desks.push(x);
  }
  at(merged(deskG, desk), 0, 0, 0, intr); at(merged(topG, deskTop), 0, 0, 0, intr); at(merged(beltG, belt), 0, 0, 0, intr); at(merged(monG, sm('#1c2026', 0.3)), 0, 0, 0, intr);
  const numbers = canvasTex(2048, 64, (g, w, h) => { g.fillStyle = '#f0e8d8'; g.fillRect(0, 0, w, h); g.fillStyle = '#2b3442'; g.font = '700 40px "Playfair Display"'; g.textAlign = 'center'; for (let i = 0; i < 41; i++) g.fillText(String(i + 1), (i + 0.5) * (w / 41.4), 48); });
  at(mesh(new THREE.PlaneGeometry(120, 0.6), new THREE.MeshStandardMaterial({ map: numbers, roughness: 0.7 }), { cast: false }), -19.2, 3.05, -4.09, intr);
  // "closed" signs on most counters
  const closedTex = canvasTex(256, 96, (g, w, h) => { g.fillStyle = '#f7f1e3'; g.fillRect(0, 0, w, h); g.strokeStyle = '#a3262a'; g.lineWidth = 8; g.strokeRect(4, 4, w - 8, h - 8); g.fillStyle = '#a3262a'; g.font = '800 54px "Playfair Display"'; g.textAlign = 'center'; g.fillText('CERRADO', w / 2, 68); });
  W.closedSigns = at(new THREE.Group(), 0, 0, 0, intr);
  W.desks.forEach((x, i) => { if (i % 2) return; const s = at(mesh(new THREE.PlaneGeometry(0.5, 0.19), new THREE.MeshStandardMaterial({ map: closedTex, roughness: 0.7 }), { cast: false }), x + 0.3, 1.15, -1.49, W.closedSigns); s.rotation.x = -0.25; });
  // hanging departures board
  W.board = boardTex(); W.board.userData.draw(BOARD_BUSY);
  const bd = at(new THREE.Group(), -30, 6.0, -4.0, intr); bd.scale.setScalar(0.8); W.boardG = bd;
  at(mesh(rbox(9.4, 4.9, 0.4, 0.08), sm('#1d1b19', 0.5)), 0, 0, 0, bd);
  W.boardScreen = at(mesh(new THREE.PlaneGeometry(9, 4.5), new THREE.MeshBasicMaterial({ map: W.board, color: new THREE.Color(1.15, 1.15, 1.15) }), { cast: false }), 0, 0, 0.21, bd);
  W.boardEmpty = boardTex(); W.boardEmpty.userData.draw(BOARD_EMPTY);
  for (const x of [-3.8, 3.8]) at(mesh(cyl(0.02, 0.02, 6, 4), steel, { cast: false }), x, 5.3, 0, bd);
  // gate seating along the airside glass and in the middle
  const seat = mergeGeometries([B(0.5, 0.06, 0.5, 0, 0.45, 0), B(0.5, 0.5, 0.06, 0, 0.72, -0.24), B(0.06, 0.45, 0.06, 0, 0.22, 0)]);
  const seatSpots = [];
  for (let x = -100; x < 100; x += 9) for (const [z, yaw] of [[-15.2, Math.PI], [-17.8, 0]]) if (Math.abs(x + 30) > 6) for (let k = 0; k < 8; k++) seatSpots.push([x + k * 0.56, z, yaw]);
  for (let x = 46; x < 100; x += 9) for (const [z, yaw] of [[2, 0], [3.6, Math.PI]]) for (let k = 0; k < 8; k++) seatSpots.push([x + k * 0.56, z, yaw]);
  const seats = new THREE.InstancedMesh(seat, sm('#43566b', 0.55), seatSpots.length);
  seatSpots.forEach(([x, z, yaw], i) => { q.setFromEuler(new THREE.Euler(0, yaw, 0)); m4.compose(V(x, 0, z), q, V(1, 1, 1)); seats.setMatrixAt(i, m4); });
  seats.castShadow = seats.receiveShadow = true; intr.add(seats);
  // planters with olive trees, a shuttered café
  for (const x of [-62, -38, 2, 26]) { at(mesh(cyl(1.1, 0.9, 0.9, 12), sm('#b9a68a', 0.8)), x, 0.45, 14, intr); const o = oliveTree(rng(x + 300)); o.position.set(x, 0.85, 14); o.scale.setScalar(1.15); intr.add(o); }
  const cafe = at(new THREE.Group(), 70, 0, 12, intr);
  at(mesh(box(10, 3.6, 5), sm('#e9e1d2', 0.7)), 0, 1.8, 0, cafe);
  const shutter = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#9aa0a4'; g.fillRect(0, 0, w, h); g.fillStyle = '#80868a'; for (let y = 0; y < h; y += 12) g.fillRect(0, y, w, 3); }, [3, 2]);
  at(mesh(new THREE.PlaneGeometry(8.6, 2.8), new THREE.MeshStandardMaterial({ map: shutter, roughness: 0.5, metalness: 0.4 }), { cast: false }), 0, 1.5, 2.52, cafe);
  const cafeT = canvasTex(512, 96, (g, w, h) => { g.fillStyle = '#5a3a26'; g.fillRect(0, 0, w, h); g.fillStyle = '#f4ecdc'; g.font = 'italic 600 70px "Cormorant Garamond"'; g.textAlign = 'center'; g.fillText('Café · Bar', w / 2, 70); });
  at(mesh(new THREE.PlaneGeometry(5, 0.95), new THREE.MeshStandardMaterial({ map: cafeT, roughness: 0.7 }), { cast: false }), 0, 3.15, 2.52, cafe);
  // jet bridges on the airside
  W.bridges = [];
  for (const x of [-50, 30]) {
    const jb = at(new THREE.Group(), x, 0, T.z0, built);
    at(mesh(box(3, 3, 24), sm('#a7adb3', 0.5, { metal: 0.3 })), 0, 4.6, -12.5, jb);
    at(mesh(box(3.05, 0.6, 24), sm('#2a3440', 0.2)), 0, 5.2, -12.5, jb);
    at(mesh(box(4, 3.6, 3.2), sm('#a7adb3', 0.5)), 0, 4.6, -25.8, jb);
    for (const z of [-8, -20]) at(mesh(box(0.4, 3.1, 0.4), sm('#5b6066', 0.5)), 0, 1.55, z, jb);
    W.bridges.push(jb);
  }
  // control tower and a hangar
  const tw = at(new THREE.Group(), -190, 0, 4, G);
  at(mesh(box(16, 6, 14), sm('#e3d8c2', 0.9)), 0, 3, 0, tw);
  at(mesh(cyl(2.8, 3.4, 34, 12), sm('#e9dfcb', 0.85)), 0, 20, 0, tw);
  at(mesh(cyl(6.2, 4.2, 2.4, 10), sm('#e9dfcb', 0.85)), 0, 38, 0, tw);
  at(mesh(cyl(6.4, 6.4, 3.6, 10), sm('#2a3a48', 0.15, { metal: 0.4 })), 0, 41, 0, tw);
  at(mesh(cyl(6.8, 6.8, 0.6, 10), sm('#d8cdb6', 0.8)), 0, 43.1, 0, tw);
  at(mesh(cyl(0.08, 0.08, 6, 4), steel), 1.5, 46.4, 0, tw);
  W.tower = tw;
  const hg = at(new THREE.Group(), 340, 0, -120, G);
  const hangarG = new THREE.CylinderGeometry(30, 30, 70, 20, 1, false, -Math.PI / 2, Math.PI); hangarG.rotateX(Math.PI / 2); hangarG.scale(1, 0.55, 1);
  at(mesh(hangarG, sm('#c9c0ae', 0.7, { metal: 0.2 })), 0, 0, 0, hg);
  at(mesh(new THREE.PlaneGeometry(56, 15), sm('#5b5650', 0.8)), 0, 7.5, 35.1, hg);
  // remote stand airstairs
  const stairs = at(new THREE.Group(), 0, 0, 0, G); W.stairs = stairs;
  const stM = sm('#e9e6de', 0.6), stD = sm('#3d4247', 0.5);
  at(mesh(box(2.4, 1.0, 5.6), sm('#d9a233', 0.6)), 0, 0.7, 0, stairs);
  for (let k = 0; k < 13; k++) at(mesh(box(1.4, 0.06, 0.32), stM), 0, 0.3 + k * 0.215, 2.6 - k * 0.36, stairs);
  for (const s of [-1, 1]) { const rail = at(mesh(box(0.06, 0.06, 5.6), stD), s * 0.72, 2.3, 0.2, stairs); rail.rotation.x = -Math.asin(2.8 / 5.6) * 0.95 + 0.1 * 0; rail.rotation.x = Math.atan2(2.8, 4.7); }
  at(mesh(box(1.6, 0.1, 1.2), stM), 0, 3.08, -2.2, stairs);

  // ================= CONSTRUCTION (variant shown at the start) =================
  const cons = at(new THREE.Group(), 0, 0, 0, G); cons.visible = false; W.cons = cons;
  const dirt = canvasTex(512, 512, (g, w, h) => { g.fillStyle = '#9c7a55'; g.fillRect(0, 0, w, h); for (let i = 0; i < 5000; i++) { g.fillStyle = ['#8e6e4b', '#a8865f', '#94724f', '#b08f68'][i % 4]; g.fillRect(R() * w, R() * h, 2 + R() * 6, 2 + R() * 6); } for (let i = 0; i < 30; i++) { g.strokeStyle = 'rgba(70,50,30,0.35)'; g.lineWidth = 3; g.beginPath(); g.moveTo(R() * w, R() * h); g.lineTo(R() * w, R() * h); g.stroke(); } }, [24, 16]);
  at(mesh(flat(520, 320, 0, 20), new THREE.MeshStandardMaterial({ map: dirt, roughness: 1 })), 0, 0.0, 0, cons);
  at(mesh(box(T.x1 - T.x0, 0.5, T.z1 - T.z0), sm('#b0aca3', 0.95)), 0, 0.25, 0, cons);
  const prim = sm('#8c4b32', 0.6), stl = [];
  for (let x = T.x0 + 2; x <= T.x1 - 2; x += 12) for (const z of [-22, -9, 11, 22]) { const h = x < 30 ? 14 : x < 70 ? 9 : 4.5; stl.push(B(0.5, h, 0.5, x, h / 2, z)); }
  for (let x = T.x0 + 2; x <= 30; x += 12) { stl.push(B(0.4, 0.7, 44, x, 14, 0)); }
  for (const z of [-22, -9, 11, 22]) stl.push(B(132, 0.6, 0.4, T.x0 + 2 + 66, 14, z));
  for (const z of [-22, 22]) stl.push(B(170, 0.4, 0.3, T.x0 + 2 + 85, 7, z));
  at(merged(stl, prim), 0, 0, 0, cons);
  const piles = []; for (let i = 0; i < 7; i++) piles.push(new THREE.ConeGeometry(4 + R() * 3, 3 + R() * 2, 8).translate(-150 + i * 22 + R() * 6, 1.5, 55 + R() * 20));
  at(merged(piles, sm('#c9a46c', 1)), 0, 0, 0, cons);
  const stacks = []; for (let i = 0; i < 5; i++) for (let k = 0; k < 6; k++) stacks.push(B(0.4, 0.4, 10, 130 + i * 6 + (k % 3) * 0.5, 0.2 + Math.floor(k / 3) * 0.45, 40 + (k % 3) * 0.5));
  at(merged(stacks, prim), 0, 0, 0, cons);
  const cabins = []; for (let i = 0; i < 5; i++) cabins.push(B(6, 2.6, 2.5, -170 + i * 6.4, 1.3, 90));
  at(merged(cabins, sm('#ece8de', 0.7)), 0, 0, 0, cons);
  const cw = []; for (let i = 0; i < 5; i++) cw.push(B(1.0, 0.8, 0.05, -170 + i * 6.4, 1.6, 91.27));
  at(merged(cw, sm('#2a3440', 0.2)), 0, 0, 0, cons);
  W.cranes = [makeCrane(), makeCrane()];
  W.cranes[0].g.position.set(-55, 0, 36); W.cranes[1].g.position.set(48, 0, -40); W.cranes.forEach(c => cons.add(c.g));
  W.trucks = [makeTruck('dump', '#d9a233'), makeTruck('mixer', '#ece6d8')]; W.trucks.forEach(t => cons.add(t.g));
  W.sparks = [0, 1, 2].map(i => at(glowSprite('#ffd27a', 3), -60 + i * 34, 14.2, i % 2 ? 11 : -9, cons));
  return W;
}

// ================= COURT AUCTION ROOM =================
export function buildAuction(root) {
  const G = at(new THREE.Group(), 0, 0, 0, root), R = rng(77);
  const parquet = canvasTex(512, 512, (g, w, h) => { for (let y = 0; y < h; y += 32) for (let x = 0; x < w; x += 128) { g.fillStyle = ['#7a5434', '#835b38', '#6f4b2e', '#8a6240'][Math.floor(R() * 4)]; const o = (y / 32) % 2 ? 64 : 0; g.fillRect(x + o, y, 126, 30); g.fillRect(x + o - 128, y, 126, 30); } }, [6, 5]);
  at(mesh(flat(16, 13, 0, 0), new THREE.MeshStandardMaterial({ map: parquet, roughness: 0.5 })), 0, 0, 0, G);
  const wall = sm('#e6dcc6', 0.9), panel = sm('#5e3f28', 0.6);
  at(mesh(box(16, 5, 0.3), wall), 0, 2.5, -6.5, G); at(mesh(box(16, 5, 0.3), wall), 0, 2.5, 6.5, G);
  at(mesh(box(0.3, 5, 13), wall), -8, 2.5, 0, G); at(mesh(box(0.3, 5, 13), wall), 8, 2.5, 0, G);
  at(mesh(box(16, 0.3, 13), sm('#efe9dc', 0.9), { cast: false }), 0, 5.1, 0, G);
  const wains = []; wains.push(B(15.9, 1.3, 0.08, 0, 0.65, -6.32), B(0.08, 1.3, 12.9, -7.82, 0.65, 0), B(0.08, 1.3, 12.9, 7.82, 0.65, 0));
  for (let x = -7.4; x < 8; x += 1.6) wains.push(B(0.06, 1.1, 0.04, x, 0.65, -6.27));
  wains.push(B(15.9, 0.08, 0.14, 0, 1.33, -6.3));
  at(merged(wains, panel), 0, 0, 0, G);
  // windows on the left wall with light coming in
  for (const z of [-3.2, 1.2]) { at(mesh(box(0.1, 2.4, 1.8), mat('#fff4dc', { emissive: '#ffe9c4', ei: 1.4 }), { cast: false }), -7.82, 2.6, z, G); at(merged([B(0.12, 2.5, 0.08, 0, 0, 0), B(0.12, 0.08, 1.85, 0, 0, 0)], sm('#f4efe6', 0.6)), -7.8, 2.6, z, G); }
  const beamM = new THREE.MeshBasicMaterial({ color: '#ffe6b8', transparent: true, opacity: 0.07, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide });
  
  // dais, lectern, flags
  at(mesh(box(6, 0.3, 2.6), sm('#6b4a30', 0.6)), 0, 0.15, -5.1, G);
  const lect = at(new THREE.Group(), 0, 0.3, -4.35, G);
  at(mesh(box(1.5, 1.15, 0.7), sm('#4e3220', 0.55)), 0, 0.575, 0, lect);
  at(mesh(box(1.7, 0.06, 0.85), sm('#3e281a', 0.5)), 0, 1.18, -0.02, lect);
  const sub = canvasTex(512, 128, (g, w, h) => { g.fillStyle = '#efe4cc'; g.fillRect(0, 0, w, h); g.strokeStyle = '#8a6a30'; g.lineWidth = 6; g.strokeRect(6, 6, w - 12, h - 12); g.fillStyle = '#3a2618'; g.font = '700 74px "Playfair Display"'; g.textAlign = 'center'; g.fillText('SUBASTA', w / 2, 90); });
  at(mesh(new THREE.PlaneGeometry(1.1, 0.28), new THREE.MeshStandardMaterial({ map: sub, roughness: 0.7 }), { cast: false }), 0, 0.78, 0.356, lect);
  const block = at(mesh(cyl(0.11, 0.12, 0.05, 14), sm('#5a3a22', 0.4)), -0.42, 1.235, 0.12, lect);
  const clock = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#f6efe0'; g.beginPath(); g.arc(128, 128, 120, 0, 7); g.fill(); g.strokeStyle = '#3a2618'; g.lineWidth = 10; g.stroke(); g.fillStyle = '#3a2618'; for (let i = 0; i < 12; i++) { const a = i * Math.PI / 6; g.fillRect(128 + Math.sin(a) * 96 - 4, 128 - Math.cos(a) * 96 - 8, 8, 16); } g.lineWidth = 8; g.beginPath(); g.moveTo(128, 128); g.lineTo(128 + 50, 128 - 20); g.moveTo(128, 128); g.lineTo(128 - 10, 128 - 80); g.stroke(); });
  at(mesh(new THREE.CircleGeometry(0.4, 24), new THREE.MeshStandardMaterial({ map: clock, roughness: 0.6 }), { cast: false }), 2.9, 3.4, -6.33, G);
  // easel with a painting of the airport, and the lot card
  const paint = canvasTex(1024, 720, (g, w, h) => {
    const sky = g.createLinearGradient(0, 0, 0, h * 0.55); sky.addColorStop(0, '#9fb7c4'); sky.addColorStop(1, '#efdcb6'); g.fillStyle = sky; g.fillRect(0, 0, w, h * 0.55);
    g.fillStyle = '#9e9472'; g.beginPath(); g.moveTo(0, h * 0.5); for (let x = 0; x <= w; x += 64) g.lineTo(x, h * 0.5 - 20 - Math.sin(x * 0.01) * 18); g.lineTo(w, h * 0.56); g.lineTo(0, h * 0.56); g.fill();
    g.fillStyle = '#c9a866'; g.fillRect(0, h * 0.55, w, h * 0.45);
    for (let i = 0; i < 9; i++) { g.fillStyle = ['#b8955a', '#d4b574', '#a88a58'][i % 3]; g.fillRect(0, h * 0.6 + i * 32, w, 16); }
    g.fillStyle = '#5d5a55'; g.fillRect(0, h * 0.62, w, 22);
    g.fillStyle = '#e9e4da'; g.beginPath(); g.moveTo(170, h * 0.6); g.quadraticCurveTo(512, h * 0.43, 860, h * 0.6); g.lineTo(860, h * 0.615); g.lineTo(170, h * 0.615); g.fill();
    g.fillStyle = '#8fb0bf'; g.fillRect(200, h * 0.555, 630, 38); g.fillStyle = '#4b5560'; for (let x = 200; x < 830; x += 22) g.fillRect(x, h * 0.555, 3, 38);
    g.fillStyle = '#e9dfcb'; g.fillRect(900, h * 0.3, 18, 150); g.fillStyle = '#2a3a48'; g.fillRect(886, h * 0.27, 46, 26);
    g.fillStyle = '#c9a640'; g.strokeStyle = 'rgba(60,40,20,0.25)'; g.lineWidth = 2; for (let i = 0; i < 300; i++) { g.beginPath(); const x = Math.random() * w, y = Math.random() * h; g.moveTo(x, y); g.lineTo(x + 14, y + 4); g.stroke(); }
  });
  const easel = at(new THREE.Group(), -3.4, 0, -4.1, G); easel.rotation.y = 0.35;
  for (const [x, rz] of [[-0.55, -0.12], [0.55, 0.12]]) { const l = at(mesh(box(0.06, 2.3, 0.06), sm('#6b4a30', 0.6)), x, 1.12, 0.1, easel); l.rotation.z = rz; }
  const back = at(mesh(box(0.06, 2.2, 0.06), sm('#6b4a30', 0.6)), 0, 1.05, -0.45, easel); back.rotation.x = 0.35;
  at(mesh(box(1.3, 0.06, 0.12), sm('#6b4a30', 0.6)), 0, 0.85, 0.14, easel);
  at(mesh(box(1.66, 1.2, 0.08), sm('#b08a3a', 0.35, { metal: 0.6 })), 0, 1.5, 0.15, easel);
  at(mesh(new THREE.PlaneGeometry(1.5, 1.05), new THREE.MeshStandardMaterial({ map: paint, roughness: 0.8 }), { cast: false }), 0, 1.5, 0.195, easel);
  const lot = canvasTex(256, 128, (g, w, h) => { g.fillStyle = '#f6efe0'; g.fillRect(0, 0, w, h); g.fillStyle = '#a3262a'; g.font = '800 60px "Playfair Display"'; g.textAlign = 'center'; g.fillText('LOTE 1', w / 2, 84); });
  at(mesh(new THREE.PlaneGeometry(0.42, 0.21), new THREE.MeshStandardMaterial({ map: lot, roughness: 0.7 }), { cast: false }), 0.45, 0.98, 0.2, easel);
  // chairs
  const chair = mergeGeometries([B(0.5, 0.06, 0.48, 0, 0.47, 0), B(0.5, 0.55, 0.05, 0, 0.78, -0.22), B(0.05, 0.47, 0.05, -0.22, 0.235, 0.2), B(0.05, 0.47, 0.05, 0.22, 0.235, 0.2), B(0.05, 0.47, 0.05, -0.22, 0.235, -0.2), B(0.05, 0.47, 0.05, 0.22, 0.235, -0.2)]);
  const chairSpots = []; for (let r = 0; r < 4; r++) for (let c = 0; c < 8; c++) if (c !== 3 && c !== 4 || r > 9) chairSpots.push(V(-3.85 + c * 1.1, 0, -1.6 + r * 1.3));
  const chairs = new THREE.InstancedMesh(chair, sm('#5a3a24', 0.55), chairSpots.length), m4 = new THREE.Matrix4();
  chairSpots.forEach((p, i) => { m4.makeRotationY(Math.PI); m4.setPosition(p.x, 0, p.z); chairs.setMatrixAt(i, m4); }); chairs.castShadow = chairs.receiveShadow = true; G.add(chairs);
  // the gavel (handle along x, head at the end); the paddle
  const gavel = at(new THREE.Group(), 0, 0, 0, G);
  at(mesh(cyl(0.018, 0.022, 0.32, 8), sm('#4a2e1a', 0.45)), 0, 0, -0.16, gavel).rotation.x = Math.PI / 2;
  at(mesh(cyl(0.05, 0.05, 0.16, 12), sm('#5a3a22', 0.4)), 0, 0, -0.33, gavel).rotation.z = Math.PI / 2;
  const padTex = canvasTex(128, 128, (g, w, h) => { g.fillStyle = '#f7f2e6'; g.fillRect(0, 0, w, h); g.fillStyle = '#1f1a15'; g.font = '800 96px "Playfair Display"'; g.textAlign = 'center'; g.fillText('7', w / 2, 100); });
  const paddle = at(new THREE.Group(), 0, 0, 0, G);
  at(mesh(cyl(0.012, 0.012, 0.3, 6), sm('#6b4a30', 0.6)), 0, -0.15, 0, paddle);
  at(mesh(box(0.24, 0.24, 0.01), sm('#f7f2e6', 0.7)), 0, 0.1, 0, paddle);
  for (const s of [1, -1]) { const f = at(mesh(new THREE.PlaneGeometry(0.22, 0.22), new THREE.MeshStandardMaterial({ map: padTex, roughness: 0.7 }), { cast: false }), 0, 0.1, 0.006 * s, paddle); if (s < 0) f.rotation.y = Math.PI; }
  const lamp = at(new THREE.PointLight('#ffe2b4', 0, 18, 1.4), 0, 4.4, -1, G);
  const lampG = []; for (const [x, z] of [[-3, -2.5], [3, -2.5], [-3, 2.5], [3, 2.5]]) lampG.push(new THREE.SphereGeometry(0.28, 12, 8).translate(x, 4.55, z));
  at(mesh(mergeGeometries(lampG), mat('#fff3dc', { emissive: '#ffe8c0', ei: 1.2 }), { cast: false }), 0, 0, 0, G);
  return { G, lect, block, gavel, paddle, chairSpots, lamp, easel };
}
const dbl = m => { m.side = THREE.DoubleSide; return m; };
