// Terracotta warriors, horses and the clay look. Every figure is built as a little hierarchy of boxes
// (so arms and legs can be posed), then baked into ONE geometry with vertex colours: one draw call per figure,
// or one InstancedMesh per variant for the far ranks.
// Root sits at the bottom of the square base plate, the figure faces +z, its left side is +x.
import { THREE, rng, mergeGeometries, V } from './engine.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';

// ---------- clay look ----------
let _clayTex = null;
export function clayTex() { // fine speckle + faint streaks, multiplies the vertex colour
  if (_clayTex) return _clayTex;
  const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d'); const r = rng(77);
  g.fillStyle = '#f2f2f2'; g.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 5200; i++) { const v = 205 + Math.floor(r() * 50); g.fillStyle = `rgba(${v},${v - 4},${v - 8},${0.25 + r() * 0.35})`; const s = 1 + r() * 2.2; g.fillRect(r() * 256, r() * 256, s, s); }
  for (let i = 0; i < 120; i++) { const v = 170 + Math.floor(r() * 40); g.fillStyle = `rgba(${v},${v - 6},${v - 12},${0.05 + r() * 0.08})`; g.beginPath(); g.arc(r() * 256, r() * 256, 1 + r() * 3, 0, 7); g.fill(); }
  _clayTex = new THREE.CanvasTexture(c); _clayTex.wrapS = _clayTex.wrapT = THREE.RepeatWrapping; _clayTex.colorSpace = THREE.SRGBColorSpace;
  return _clayTex;
}
const _mats = {};
export function clayMat(kind = 'clay') {
  if (_mats[kind]) return _mats[kind];
  const m = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: kind === 'paint' ? 0.7 : 0.93, metalness: 0, map: clayTex() });
  if (kind === 'ghost') { m.transparent = true; m.opacity = 0.0; m.depthWrite = false; m.emissive = new THREE.Color('#ffcf7a'); m.emissiveIntensity = 0.6; }
  return (_mats[kind] = m);
}
export const CLAY = '#a8866b';
const shade = (hex, l, s = 0) => { const c = new THREE.Color(hex); c.offsetHSL(0, s, l); return '#' + c.getHexString(); };

// ---------- bake a hierarchy of coloured box meshes into one vertex-coloured geometry ----------
const _c = new THREE.Color();
export function bake(group) {
  group.updateMatrixWorld(true); const inv = new THREE.Matrix4().copy(group.matrixWorld).invert(); const geos = [];
  group.traverse(o => { if (!o.isMesh) return; let g = o.geometry.index ? o.geometry.toNonIndexed() : o.geometry.clone();
    g.applyMatrix4(new THREE.Matrix4().multiplyMatrices(inv, o.matrixWorld)); _c.set(o.userData.col || '#ffffff');
    const n = g.attributes.position.count, cols = new Float32Array(n * 3); for (let i = 0; i < n; i++) { cols[i * 3] = _c.r; cols[i * 3 + 1] = _c.g; cols[i * 3 + 2] = _c.b; }
    g.setAttribute('color', new THREE.BufferAttribute(cols, 3)); for (const k of Object.keys(g.attributes)) if (!['position', 'normal', 'uv', 'color'].includes(k)) g.deleteAttribute(k);
    geos.push(g); });
  const m = mergeGeometries(geos); m.computeBoundingSphere(); m.computeBoundingBox(); return m;
}

// ---------- the warrior ----------
// o: { seed, armor: 'plates'|'robe'|'officer', pose: 'spear'|'sides'|'archer'|'kneel'|'general', hair: 'knotR'|'knotC'|'braid'|'cap'|'officer',
//      brow, stache: 0 none|'up'|'droop'|'full'|'thin', chin: 0|'tuft'|'goatee'|'beard', wide (head width), lod: 'near'|'far', paint: false|{...},
//      bun: false (the hidden cameo: the bun guy's bun, mustache, soul patch and chains, in clay) }
export function warriorGroup(o = {}) {
  const r = rng((o.seed || 1) * 131 + 7), near = o.lod !== 'far', hero = !o.lod || o.lod === 'hero';
  const B = hero ? (w, h, d) => new RoundedBoxGeometry(w, h, d, 1, Math.min(w, h, d) * 0.18) : (w, h, d) => new THREE.BoxGeometry(w, h, d);
  const Bp = (w, h, d) => new THREE.BoxGeometry(w, h, d);
  const P = o.paint || null, base = o.clay || shade(CLAY, (r() - 0.5) * 0.05, (r() - 0.5) * 0.04);
  const C = { // colour per part: clay shades, or paint
    skin: P ? P.skin : base, hair: P ? '#1c1714' : shade(base, -0.085), dark: P ? '#1c1714' : shade(base, -0.13), feat: P ? '#2a201c' : shade(base, -0.1),
    robe: P ? P.robe : shade(base, 0.01), robe2: P ? P.robe2 : shade(base, -0.02), pants: P ? P.pants : shade(base, -0.015), shoe: P ? '#3a2a20' : shade(base, -0.04),
    plate: P ? '#2b2522' : shade(base, -0.035, -0.03), lace: P ? '#c24a32' : shade(base, -0.07), rivet: P ? '#c9b48a' : shade(base, 0.04), plinth: shade(o.clay || CLAY, -0.02),
  };
  const root = new THREE.Group();
  const box = (w, h, d, col, x, y, z, par, rx = 0, ry = 0, rz = 0) => { const m = new THREE.Mesh(B(w, h, d)); m.userData.col = col; m.position.set(x, y, z); m.rotation.set(rx, ry, rz); (par || root).add(m); return m; };
  const pbox = (w, h, d, col, x, y, z, par, rx = 0, ry = 0, rz = 0) => { const m = new THREE.Mesh(Bp(w, h, d)); m.userData.col = col; m.position.set(x, y, z); m.rotation.set(rx, ry, rz); (par || root).add(m); return m; };
  const grp = (x, y, z, par) => { const g = new THREE.Group(); g.position.set(x, y, z); (par || root).add(g); return g; };
  const PL = 0.07; // base plate
  box(0.66, PL, 0.62, C.plinth, 0, PL / 2, 0.02);
  const kneel = o.pose === 'kneel', HIPY = PL + 0.74;
  // ---- legs ----
  const hipY = kneel ? PL + 0.47 : HIPY;
  const legs = [-1, 1].map(s => {
    const hip = grp(0.14 * s, hipY, 0);
    const thigh = box(0.26, 0.4, 0.27, C.pants, 0, -0.18, 0, hip);
    const knee = grp(0, -0.31, 0, hip);
    box(0.25, 0.3, 0.26, C.pants, 0, -0.14, 0, knee);
    if (near) for (const y of [-0.06, -0.14, -0.22]) box(0.262, 0.035, 0.272, shade(C.pants, -0.03), 0, y, 0, knee); // puttee bands
    box(0.27, 0.12, 0.34, C.shoe, 0, -0.37, 0.03, knee);
    if (near) box(0.25, 0.04, 0.06, C.shoe, 0, -0.32, 0.19, knee, -0.5); // square toe turned up
    return { hip, knee, thigh, s };
  });
  if (kneel) { // left knee up, right knee down, shin flat on the plate behind
    const L = legs[1], R = legs[0];
    L.hip.rotation.set(-1.45, 0, 0.05); L.knee.rotation.set(1.45, 0, 0);
    R.hip.rotation.set(0.1, 0, -0.03); R.knee.rotation.set(1.48, 0, 0);
  }
  const body = grp(0, hipY, 0);
  // ---- robe skirt (flared), torso ----
  const skirtH = o.armor === 'officer' ? 0.5 : 0.4;
  const skirt = new THREE.Mesh(near ? new THREE.CylinderGeometry(0.33, 0.4, skirtH, 4, 1) : new THREE.CylinderGeometry(0.33, 0.4, skirtH, 4, 1)); skirt.rotation.y = Math.PI / 4; skirt.scale.set(1.05, 1, 0.62); skirt.position.set(0, 0.08 - skirtH / 2 + 0.1, 0); skirt.userData.col = C.robe2;
  if (!kneel) body.add(skirt); else { const sk = box(0.62, 0.22, 0.42, C.robe2, 0, -0.02, 0.02, body); }
  box(0.58, 0.66, 0.34, C.robe, 0, 0.36, 0, body);
  // crossed collar (right over left) and neckerchief
  if (near) { const col = box(0.06, 0.5, 0.02, shade(C.robe, -0.05), 0.04, 0.47, 0.172, body, 0, 0, -0.5); col.userData.col = P ? P.robe2 : shade(C.robe, -0.05); }
  box(0.3, 0.06, 0.26, P ? P.scarf : shade(C.robe, -0.04), 0, 0.69, 0.01, body);
  // belt with a hook
  box(0.6, 0.05, 0.36, shade(C.robe, -0.06), 0, 0.12, 0, body); if (near) box(0.05, 0.04, 0.03, C.rivet, 0.05, 0.12, 0.185, body);
  // ---- armour ----
  if (o.armor === 'plates' || o.armor === 'officer') {
    if (near) {
      const cols = 6, rows = o.armor === 'officer' ? 9 : 7, pw = 0.088, ph = 0.078, top = 0.64;
      for (const side of [1, -1]) for (let i = 0; i < rows; i++) for (let j = 0; j < cols; j++) {
        const x = (j - (cols - 1) / 2) * (pw + 0.006), y = top - i * (ph - 0.006), z = side * (0.185 + i * 0.003);
        if (o.armor === 'officer' && i < 3 && Math.abs(j - 2.5) < 1.5 && side > 0) continue; // officers: plain chest panel
        pbox(pw, ph, 0.022, C.plate, x, y, z, body);
        if (hero) pbox(0.016, 0.016, 0.012, C.rivet, x, y + 0.02, z + side * 0.013, body);
      }
      for (const side of [1, -1]) box(0.6, 0.03, 0.012, C.lace, 0, 0.67, side * 0.19, body);
      if (o.armor === 'officer') { box(0.36, 0.3, 0.02, P ? P.robe : shade(C.robe, 0.02), 0, 0.53, 0.19, body); for (const s of [-1, 1]) box(0.05, 0.12, 0.03, C.lace, 0.14 * s, 0.6, 0.205, body, 0, 0, 0.3 * s); }
    } else { box(0.6, 0.62, 0.38, C.plate, 0, 0.36, 0, body); }
  }
  // ---- arms ----
  const arms = [-1, 1].map(s => {
    const sh = grp(0.395 * s, 0.6, 0, body);
    box(0.23, 0.3, 0.26, C.robe, 0, -0.12, 0, sh);
    if ((o.armor === 'plates' || o.armor === 'officer') && near) for (let i = 0; i < 3; i++) for (let j = 0; j < 2; j++) pbox(0.1, 0.075, 0.27, C.plate, s * 0.012 + (j - 0.5) * 0.105 * 0 + 0, -0.02 - i * 0.07, (j - 0.5) * 0.13, sh, 0, 0, s * 0.1);
    const el = grp(0, -0.27, 0, sh);
    box(0.205, 0.28, 0.235, C.robe2, 0, -0.13, 0, el);
    if (near) box(0.215, 0.05, 0.245, shade(C.robe2, -0.05), 0, -0.25, 0, el); // cuff
    const fist = box(0.17, 0.15, 0.19, C.skin, 0, -0.33, 0.01, el);
    return { sh, el, fist, s };
  });
  const A = (i, x, z, e = 0, tw = 0) => { const a = arms[i]; a.sh.rotation.set(x, tw * a.s, z * a.s); a.el.rotation.set(e, 0, 0); };
  if (o.pose === 'spear' || !o.pose) { A(0, -0.25, 0.08, -1.25); A(1, 0.02, 0.06, -0.12); } // right fist forward and up (held a spear)
  else if (o.pose === 'sides') { A(0, 0.02, 0.07, -0.15); A(1, 0.02, 0.07, -0.15); }
  else if (o.pose === 'archer') { A(1, -0.55, 0.35, -0.5); A(0, -0.35, 0.1, -1.4, 0.4); body.rotation.y = 0.35; }
  else if (o.pose === 'kneel') { A(0, -0.3, 0.12, -1.1); A(1, -0.7, -0.35, -1.0); body.rotation.y = 0.12; }
  else if (o.pose === 'general') { A(0, -0.25, 0.25, -1.05, -0.3); A(1, -0.25, 0.25, -1.05, -0.3); }
  // ---- head ----
  const neck = grp(0, 0.66, 0, body);
  box(0.17, 0.1, 0.17, C.skin, 0, 0.04, 0, neck);
  const hw = o.wide || (0.38 + r() * 0.06), hh = 0.43, hd = 0.4;
  const head = grp(0, 0.08, 0, neck);
  box(hw, hh, hd, C.skin, 0, hh / 2, 0, head);
  const FZ = hd / 2;
  if (near) {
    // ears
    for (const s of [-1, 1]) box(0.04, 0.1, 0.08, C.skin, s * (hw / 2 + 0.01), 0.22, -0.01, head);
    // brows: stern ridges; brow = tilt (positive: inner ends lower = frown)
    const bt = o.brow ?? (0.1 + r() * 0.25);
    for (const s of [-1, 1]) box(0.1, 0.024, 0.03, C.feat, s * 0.085, 0.31, FZ + 0.008, head, 0, 0, s * bt);
    // eyes: almond lids, no pupils (they were painted on)
    for (const s of [-1, 1]) { box(0.072, 0.026, 0.014, C.dark, s * 0.085, 0.262, FZ + 0.002, head); box(0.08, 0.012, 0.02, C.skin, s * 0.085, 0.279, FZ + 0.006, head); }
    // nose
    const nose = box(0.055, 0.1, 0.05, C.skin, 0, 0.2, FZ + 0.012, head); nose.rotation.x = -0.12;
    box(0.07, 0.025, 0.04, shade(C.skin, -0.03), 0, 0.155, FZ + 0.012, head);
    // mouth
    box(0.085, 0.012, 0.012, C.dark, 0, 0.115, FZ + 0.003, head);
    // facial hair
    const st = o.stache ?? [0, 'up', 'droop', 'full', 'thin', 'up'][Math.floor(r() * 6)];
    if (st === 'up') for (const s of [-1, 1]) box(0.07, 0.022, 0.02, C.feat, s * 0.045, 0.145, FZ + 0.014, head, 0, 0, s * 0.35);
    if (st === 'droop') for (const s of [-1, 1]) box(0.07, 0.022, 0.02, C.feat, s * 0.045, 0.138, FZ + 0.014, head, 0, 0, -s * 0.4);
    if (st === 'full') box(0.13, 0.032, 0.022, C.feat, 0, 0.143, FZ + 0.014, head);
    if (st === 'thin') box(0.12, 0.014, 0.018, C.feat, 0, 0.142, FZ + 0.013, head);
    const ch = o.chin ?? [0, 'tuft', 0, 'goatee', 'beard', 'tuft'][Math.floor(r() * 6)];
    if (ch === 'tuft') box(0.035, 0.04, 0.02, C.feat, 0, 0.08, FZ + 0.004, head);
    if (ch === 'goatee') box(0.05, 0.08, 0.025, C.feat, 0, 0.055, FZ + 0.004, head);
    if (ch === 'beard') { box(hw - 0.04, 0.06, 0.03, C.feat, 0, 0.04, FZ - 0.004, head); for (const s of [-1, 1]) box(0.03, 0.18, 0.16, C.feat, s * (hw / 2 - 0.005), 0.12, FZ - 0.08, head); }
  } else { box(0.07, 0.03, 0.02, C.dark, 0, 0.27, FZ, head); }
  // ---- hair and headwear ----
  const hair = o.hair || ['knotR', 'knotR', 'braid', 'knotC', 'knotR'][Math.floor(r() * 5)];
  if (hair !== 'cap' && hair !== 'officer') {
    box(hw + 0.012, 0.1, hd + 0.01, C.hair, 0, hh - 0.03, -0.004, head); // scalp
    box(hw + 0.012, 0.26, 0.1, C.hair, 0, hh - 0.16, -hd / 2 + 0.045, head); // back
    for (const s of [-1, 1]) box(0.03, 0.14, 0.2, C.hair, s * (hw / 2 + 0.005), hh - 0.1, -0.08, head); // sides above the ears
    if (hero) for (let i = 0; i < 5; i++) box(hw + 0.025, 0.008, 0.01, shade(C.hair, -0.04), 0, hh - 0.01 - i * 0.003, 0.17 - i * 0.08, head); // combed lines
  }
  if (hair === 'knotR' || hair === 'knotC') {
    const x = hair === 'knotR' ? hw * 0.22 : 0, k = grp(x, hh + 0.02, -0.03, head);
    const kn = new THREE.Mesh(near ? new THREE.SphereGeometry(0.068, 10, 7) : new THREE.BoxGeometry(0.12, 0.1, 0.12)); kn.scale.set(1, 0.9, 1); kn.position.y = 0.06; kn.userData.col = C.hair; k.add(kn);
    const kb = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.06, 0.05, near ? 8 : 4)); kb.position.y = 0.0; kb.userData.col = C.hair; k.add(kb);
    box(0.09, 0.02, 0.09, C.lace, 0, 0.025, 0, k); if (hair === 'knotR') k.rotation.z = -0.18;
  }
  if (hair === 'braid') { // flat braided bun at the back
    for (let i = 0; i < (near ? 5 : 1); i++) box(0.24, 0.05, 0.05, shade(C.hair, (i % 2) * -0.03), 0, hh - 0.08 - i * 0.04, -hd / 2 - 0.02, head, 0.15, 0, 0);
    box(0.2, 0.06, 0.18, C.hair, 0, hh + 0.02, -0.08, head);
  }
  if (hair === 'cap') { box(hw + 0.04, 0.16, hd + 0.04, C.robe2, 0, hh + 0.01, -0.01, head); box(0.18, 0.08, 0.16, C.robe2, 0, hh + 0.12, -0.02, head); for (const s of [-1, 1]) box(0.02, 0.24, 0.02, C.lace, s * (hw / 2 + 0.02), 0.18, 0.06, head); }
  if (hair === 'officer') { // the long, two-tailed officer's headdress
    box(hw + 0.02, 0.12, hd + 0.02, C.hair, 0, hh - 0.04, -0.005, head);
    box(0.26, 0.05, 0.36, C.plate, 0, hh + 0.04, -0.06, head, 0.25, 0, 0);
    for (const s of [-1, 1]) box(0.05, 0.12, 0.05, C.plate, s * 0.1, hh + 0.04, -0.26, head);
    for (const s of [-1, 1]) box(0.02, 0.26, 0.02, C.lace, s * (hw / 2 + 0.01), 0.16, 0.07, head);
  }
  if (o.bun && near) { // the cameo: a big round bun on top, thin mustache + soul patch, two chain necklaces, all in clay
    const k = grp(0, hh + 0.02, -0.02, head); const bn = new THREE.Mesh(new THREE.SphereGeometry(0.095, 10, 8)); bn.scale.set(1, 0.85, 1); bn.position.y = 0.07; bn.userData.col = C.hair; k.add(bn);
    for (let i = 0; i < 2; i++) { const n = 13 + i * 4, d = 0.1 + i * 0.08, wd = 0.16 + i * 0.04; for (let j = 0; j <= n; j++) { const u = j / n, x = (u - 0.5) * 2 * wd, y = 0.66 - d * (1 - ((u - 0.5) * 2) ** 2); box(0.022, 0.022, 0.016, shade(C.rivet, 0.03), x, y, 0.19, body); } }
  }
  root.userData = { legs, arms, body, head, neck };
  return root;
}
export function warriorGeo(o) { return bake(warriorGroup(o)); }
export function warriorMesh(o, kind) { const m = new THREE.Mesh(warriorGeo(o), clayMat(kind || (o.paint ? 'paint' : 'clay'))); m.castShadow = true; m.receiveShadow = true; return m; }

// ---------- horse (terracotta, no base) ----------
export function horseGroup(o = {}) {
  const r = rng((o.seed || 1) * 17 + 3), near = o.lod !== 'far';
  const B = near ? (w, h, d) => new RoundedBoxGeometry(w, h, d, 1, Math.min(w, h, d) * 0.2) : (w, h, d) => new THREE.BoxGeometry(w, h, d);
  const base = o.clay || shade(CLAY, (r() - 0.5) * 0.04), dk = shade(base, -0.08);
  const root = new THREE.Group();
  const box = (w, h, d, col, x, y, z, rx = 0, ry = 0, rz = 0) => { const m = new THREE.Mesh(B(w, h, d)); m.userData.col = col; m.position.set(x, y, z); m.rotation.set(rx, ry, rz); root.add(m); return m; };
  box(0.56, 0.6, 1.55, base, 0, 1.18, 0); // barrel
  box(0.5, 0.5, 0.5, base, 0, 1.25, 0.62); box(0.5, 0.52, 0.45, base, 0, 1.22, -0.6); // chest, rump
  for (const [x, z] of [[0.17, 0.6], [-0.17, 0.6], [0.17, -0.58], [-0.17, -0.58]]) { box(0.17, 0.66, 0.18, base, x, 0.58, z); box(0.18, 0.08, 0.2, dk, x, 0.04, z + 0.01); }
  const nk = new THREE.Group(); nk.position.set(0, 1.36, 0.78); nk.rotation.x = 0.62; root.add(nk);
  const nb = (w, h, d, col, x, y, z, rx = 0) => { const m = new THREE.Mesh(B(w, h, d)); m.userData.col = col; m.position.set(x, y, z); m.rotation.x = rx; nk.add(m); return m; };
  nb(0.34, 0.78, 0.46, base, 0, 0.36, 0); // neck, leaning forward
  nb(0.09, 0.66, 0.14, dk, 0, 0.42, -0.24); // clipped upright mane
  const hd = new THREE.Group(); hd.position.set(0, 0.78, 0.06); hd.rotation.x = 0.55; nk.add(hd);
  const hb = (w, h, d, col, x, y, z) => { const m = new THREE.Mesh(B(w, h, d)); m.userData.col = col; m.position.set(x, y, z); hd.add(m); return m; };
  hb(0.28, 0.3, 0.6, base, 0, 0, 0.18); hb(0.22, 0.22, 0.2, base, 0, -0.03, 0.47); // head, muzzle
  for (const s of [-1, 1]) hb(0.06, 0.15, 0.05, base, s * 0.08, 0.2, -0.04); // ears, pricked
  if (near) { for (const s of [-1, 1]) hb(0.02, 0.04, 0.07, dk, s * 0.145, 0.04, 0.15); hb(0.1, 0.03, 0.04, dk, 0, -0.06, 0.58); }
  box(0.12, 0.3, 0.12, dk, 0, 1.12, -0.92, -0.4); // tail, knotted
  return root;
}
export function horseGeo(o) { return bake(horseGroup(o)); }

// ---------- broken pieces (for the well and the excavation) ----------
export function piece(kind, seed = 1, col = CLAY) {
  const g = new THREE.Group(); const r = rng(seed);
  if (kind === 'head') { const w = warriorGroup({ seed, lod: 'near', hair: 'knotR', stache: 'up', chin: 'tuft', clay: col }); const h = w.userData.head; h.parent.remove(h); h.position.set(0, 0, 0); h.rotation.set(0, 0, 0); g.add(h); }
  return g;
}
