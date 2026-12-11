// Blocky (R6-style) characters: box head with a painted-on face, box torso, one-piece arms and legs.
// Root sits at the feet and faces +z. Left side of the character is +x.
import { THREE, mat, mesh, rbox, at, shade, rng, mergeGeometries, V } from './engine.js';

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
    tunic = false, braces = null, suit = null, tie = null, sam = false, puttees = null, vest = null, collar = null } = o;
  const r = rng(seed);
  const M = { skin: sm(skin, 0.6), shirt: sm(shirt, 0.85), pants: sm(pants, 0.88), shoes: sm(shoes, 0.55), hair: sm(hairColor, 0.8),
    eye: sm('#121212', 0.25), white: mat('#ffffff', { rough: 0.2, flat: false, emissive: '#ffffff', ei: 0.4 }), mouth: sm('#4a1a1a', 0.6),
    brow: sm(browColor || shade(hairColor, -0.04), 0.7), nose: sm(shade(skin, -0.05), 0.6) };
  const root = new THREE.Group();
  const body = at(new THREE.Group(), 0, HIP, 0, root);
  const P = { root, body, arms: [], legs: [], o, hands: [] };

  // ---- legs ----
  for (const s of [-1, 1]) {
    const hip = at(new THREE.Group(), 0.14 * s, HIP, 0, root);
    at(mesh(rbox(0.27, 0.62, 0.28, 0.045), M.pants), 0, -0.31, 0, hip);
    if (puttees) at(mesh(rbox(0.278, 0.24, 0.288, 0.045), sm(puttees, 0.9)), 0, -0.47, 0, hip);
    at(mesh(rbox(0.285, 0.13, 0.33, 0.045), M.shoes), 0, -0.675, 0.025, hip);
    P.legs.push({ hip, s });
  }
  // ---- torso ----
  const torsoM = suit ? sm(suit, 0.8) : M.shirt;
  at(mesh(rbox(0.56, 0.64, 0.3, 0.055), torsoM), 0, 0.32, 0, body);
  const detail = (w, h, d, c, x, y, z, rough = 0.8) => at(mesh(rbox(w, h, d, Math.min(w, h, d) * 0.45), typeof c === 'string' ? sm(c, rough) : c, { cast: false }), x, y, z, body);
  if (tunic) {
    const pk = shade(shirt, -0.05);
    for (const s of [-1, 1]) { detail(0.14, 0.12, 0.03, pk, 0.135 * s, 0.47, 0.152); detail(0.15, 0.13, 0.03, pk, 0.14 * s, 0.13, 0.152); }
    for (const y of [0.52, 0.4, 0.28, 0.1]) detail(0.025, 0.025, 0.02, '#b8963c', 0, y, 0.158, 0.35);
    detail(0.575, 0.065, 0.315, '#5b3a22', 0, 0.21, 0, 0.6); detail(0.07, 0.06, 0.02, '#b8963c', 0, 0.21, 0.16, 0.35);
    detail(0.3, 0.06, 0.22, shade(shirt, -0.03), 0, 0.64, 0.02);
  }
  if (sam) { // Sam Browne belt, across the chest
    const st = at(mesh(rbox(0.05, 0.72, 0.31, 0.02), sm('#5b3a22', 0.6), { cast: false }), 0.02, 0.36, 0, body); st.rotation.z = 0.62;
  }
  if (braces) for (const s of [-1, 1]) for (const z of [0.151, -0.151]) detail(0.045, 0.64, 0.012, braces, 0.12 * s, 0.32, z);
  if (vest) { for (const s of [-1, 1]) detail(0.2, 0.5, 0.02, vest, 0.16 * s, 0.25, 0.152); detail(0.56, 0.5, 0.02, vest, 0, 0.25, -0.152); }
  if (suit) {
    const sh = new THREE.Shape([new THREE.Vector2(-0.09, 0.0), new THREE.Vector2(0.09, 0.0), new THREE.Vector2(0, -0.26)]);
    const sg = new THREE.ExtrudeGeometry(sh, { depth: 0.01, bevelEnabled: false });
    at(mesh(sg, sm('#f1efe8', 0.7), { cast: false }), 0, 0.64, 0.15, body);
    if (tie) { detail(0.04, 0.2, 0.012, tie, 0, 0.5, 0.16, 0.5); detail(0.045, 0.035, 0.014, tie, 0, 0.6, 0.161, 0.5); }
    for (const y of [0.3, 0.16]) detail(0.022, 0.022, 0.015, '#1c1c1c', 0.03, y, 0.155, 0.4);
  }
  if (collar) detail(0.32, 0.05, 0.24, collar, 0, 0.645, 0.01);

  // ---- arms ----
  for (const s of [-1, 1]) {
    const sh = at(new THREE.Group(), 0.395 * s, SHOULDER_Y, 0, body);
    const armM = suit ? sm(suit, 0.8) : M.shirt;
    if (sleeves === 'long') {
      at(mesh(rbox(0.22, 0.5, 0.26, 0.05), armM), 0, -0.21, 0, sh);
      if (tunic || suit) at(mesh(rbox(0.226, 0.05, 0.266, 0.02), sm(shade(suit || o.shirt, -0.06))), 0, -0.43, 0, sh);
      at(mesh(rbox(0.19, 0.16, 0.23, 0.05), M.skin), 0, -0.54, 0, sh);
    } else if (sleeves === 'rolled') {
      at(mesh(rbox(0.225, 0.3, 0.265, 0.05), armM), 0, -0.11, 0, sh);
      at(mesh(rbox(0.235, 0.06, 0.275, 0.025), sm(shade(shirt, -0.05))), 0, -0.25, 0, sh);
      at(mesh(rbox(0.2, 0.38, 0.235, 0.05), M.skin), 0, -0.43, 0, sh);
    } else {
      at(mesh(rbox(0.228, 0.24, 0.268, 0.05), armM), 0, -0.08, 0, sh);
      at(mesh(rbox(0.2, 0.44, 0.235, 0.05), M.skin), 0, -0.4, 0, sh);
    }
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
  at(mesh(rbox(0.04, 0.05, 0.022, 0.012), M.nose, { cast: false }), 0, 0.195, FZ + 0.004, head);
  const smile = at(mesh(new THREE.TorusGeometry(0.052, 0.0085, 5, 14, Math.PI), M.mouth, { cast: false }), 0, 0.15, FZ + 0.002, head);
  smile.rotation.z = Math.PI; smile.scale.set(1, 0.75, 0.6);
  const open = at(new THREE.Group(), 0, 0.128, FZ + 0.001, head);
  at(mesh(rbox(0.1, 0.06, 0.016, 0.02), M.mouth, { cast: false }), 0, 0, 0, open);
  at(mesh(rbox(0.074, 0.014, 0.012, 0.005), M.white, { cast: false }), 0, 0.019, 0.004, open);
  P.smile = smile; P.open = open;
  if (mustache) { const m = at(mesh(rbox(0.13, 0.03, 0.025, 0.012), M.hair, { cast: false }), 0, 0.168, FZ + 0.008, head); m.scale.x = mustache === 'wide' ? 1.2 : 1; }

  // ---- hair ----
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
    at(mesh(rbox(0.458, 0.09, 0.418, 0.045), M.hair), 0, 0.42, -0.002, head);
    at(mesh(rbox(0.458, 0.24, 0.07, 0.035), M.hair), 0, 0.32, -0.178, head);
    for (const s of [-1, 1]) at(mesh(rbox(0.03, 0.16, 0.26, 0.012), M.hair), 0.222 * s, 0.35, -0.06, head);
    if (hair === 'side') at(mesh(rbox(0.26, 0.07, 0.14, 0.03), M.hair), -0.07, 0.465, 0.12, head);
  }
  // ---- hats ----
  if (hat) {
    const hatG = at(new THREE.Group(), 0, 0.41, 0, head); P.hat = hatG;
    const hm = sm(hatColor, 0.9);
    if (hat === 'slouch') {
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
    } else if (hat === 'felt') {
      const crown = at(mesh(new THREE.CylinderGeometry(0.235, 0.29, 0.19, 14), hm), 0, 0.105, 0, hatG); crown.scale.z = 0.93;
      at(mesh(new THREE.BoxGeometry(0.06, 0.02, 0.26), sm(shade(hatColor, -0.08))), 0, 0.2, 0.0, hatG);
      const band = at(mesh(new THREE.CylinderGeometry(0.293, 0.297, 0.05, 14), sm(bandColor, 0.9)), 0, 0.035, 0, hatG); band.scale.z = 0.93;
      const brim = at(mesh(new THREE.CylinderGeometry(0.44, 0.47, 0.025, 20), hm), 0, 0.012, 0, hatG); brim.scale.z = 0.92;
    }
  }
  rest(P);
  return P;
}

// ---- posing helpers ----
export function rest(P) {
  P.root.rotation.set(0, P.root.rotation.y, 0);
  P.body.position.set(0, HIP, 0); P.body.rotation.set(0, 0, 0);
  for (const a of P.arms) a.sh.rotation.set(0, 0, 0.06 * a.s);
  for (const l of P.legs) l.hip.rotation.set(0, 0, 0);
  P.neck.rotation.set(0, 0, 0);
  for (const e of P.eyes) e.scale.set(1, 1, 1);
  for (const b of P.brows) { b.position.y = b.userData.y0; b.rotation.z = 0; }
  P.smile.visible = true; P.open.visible = false; P.open.scale.set(1, 1, 1);
  P.smile.rotation.z = Math.PI; P.smile.position.y = 0.15; P.smile.scale.set(1, 0.75, 0.6);
}
// a downturned mouth
export function neutral(P) { P.smile.visible = true; P.open.visible = false; P.smile.scale.set(0.85, 0.22, 0.6); }
export function frown(P) { P.smile.visible = true; P.open.visible = false; P.smile.rotation.z = 0; P.smile.position.y = 0.112; P.smile.scale.set(0.8, 0.5, 0.6); }
// arm: x = forward swing (negative = forward), z = outward; both in radians, mirrored per side
export function arm(P, i, x, z = 0.06, twist = 0) { const a = P.arms[i]; a.sh.rotation.set(x, twist * a.s, z * a.s); }
export function talk(P, amp) {
  const open = amp > 0.06;
  P.smile.visible = !open; P.open.visible = open;
  P.open.scale.set(1 - amp * 0.15, 0.35 + amp * 1.15, 1);
}
export function blink(P, t, off = 0) {
  const k = (t + off) % 3.7, b = k < 0.13 ? Math.sin((k / 0.13) * Math.PI) : 0;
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
export function resetLegs(P) { for (const l of P.legs) l.hip.position.y = HIP; }
const _b = new THREE.Box3();
// drop or lift the whole character so its lowest point touches y = ground
export function groundSnap(P, ground = 0) {
  P.root.updateMatrixWorld(true); _b.setFromObject(P.root, true);
  P.root.position.y += ground - _b.min.y;
}
export const HIP_H = HIP;
