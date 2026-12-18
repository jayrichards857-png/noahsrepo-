// A blocky black boar in the style of the characters: a deep barrel body, short legs with dark hooves, a long head
// ending in a round snout disc, upright ears that tip forward, two small tusks and a curly tail.
// Root sits on the ground between the four hooves and faces +z. Every pose is a pure function of its inputs.
import { THREE, mat, mesh, rbox, cyl, at, shade } from './engine.js';

const sm = (c, rough = 0.85) => mat(c, { rough, flat: false });
export const PIG_HIP = 0.33;
const LEG_A = 0.17, LEG_B = 0.14;

export function makePig(o = {}) {
  const { coat = '#3a3330', belly = '#4a413a', snout = '#7a5a54', hoof = '#1a1614', eye = '#0e0c0a' } = o;
  const M = { coat: sm(coat, 0.9), belly: sm(belly, 0.9), snout: sm(snout, 0.6), hoof: sm(hoof, 0.5), eye: sm(eye, 0.25), nostril: sm('#1a1010', 0.6),
    white: mat('#ffffff', { rough: 0.2, flat: false, emissive: '#ffffff', ei: 0.4 }), tusk: sm('#e8e0cc', 0.4), bristle: sm(shade(coat, -0.03), 0.95) };
  const root = new THREE.Group();
  const body = at(new THREE.Group(), 0, PIG_HIP, 0.22, root);
  at(mesh(rbox(0.46, 0.44, 0.96, 0.14), M.coat), 0, 0.1, -0.24, body);                                   // barrel
  at(mesh(rbox(0.36, 0.08, 0.78, 0.04), M.belly, { cast: false }), 0, -0.1, -0.24, body);                 // belly
  at(mesh(rbox(0.1, 0.05, 0.7, 0.025), M.bristle, { cast: false }), 0, 0.33, -0.18, body);                // bristly ridge along the back
  at(mesh(rbox(0.48, 0.4, 0.28, 0.12), M.coat), 0, 0.11, 0.12, body);                                     // heavy shoulders
  const legs = [];
  for (const [zf, front] of [[0.12, true], [-0.6, false]]) for (const s of [-1, 1]) {
    const hip = at(new THREE.Group(), 0.13 * s, 0, zf, body);
    at(mesh(rbox(0.15, LEG_A + 0.1, 0.17, 0.05), M.coat), 0, -LEG_A / 2 + 0.05, 0, hip);
    const knee = at(new THREE.Group(), 0, -LEG_A, 0, hip);
    at(mesh(rbox(0.11, LEG_B, 0.12, 0.035), M.coat), 0, -LEG_B / 2 + 0.01, 0, knee);
    at(mesh(rbox(0.12, 0.05, 0.14, 0.02), M.hoof), 0, -LEG_B + 0.015, 0.012, knee);
    legs.push({ hip, knee, front, s });
  }
  const neck = at(new THREE.Group(), 0, 0.12, 0.24, body);
  at(mesh(rbox(0.4, 0.34, 0.2, 0.1), M.coat), 0, 0, 0.02, neck);
  const head = at(new THREE.Group(), 0, 0.02, 0.1, neck);
  at(mesh(rbox(0.34, 0.3, 0.3, 0.09), M.coat), 0, 0.02, 0.08, head);                                     // skull
  const face = at(mesh(rbox(0.24, 0.2, 0.2, 0.06), M.coat), 0, -0.03, 0.27, head); face.rotation.x = 0.12;   // long face
  const sn = at(mesh(cyl(0.085, 0.09, 0.1, 14), M.coat), 0, -0.05, 0.39, head); sn.rotation.x = Math.PI / 2 + 0.1;
  const disc = at(mesh(cyl(0.088, 0.088, 0.02, 14), M.snout, { cast: false }), 0, -0.055, 0.445, head); disc.rotation.x = Math.PI / 2 + 0.1;
  for (const s of [-1, 1]) at(mesh(rbox(0.03, 0.04, 0.012, 0.01), M.nostril, { cast: false }), 0.03 * s, -0.057, 0.456, head);
  const jaw = at(new THREE.Group(), 0, -0.12, 0.2, head);
  at(mesh(rbox(0.2, 0.05, 0.2, 0.02), M.coat), 0, 0, 0.06, jaw);
  for (const s of [-1, 1]) { const tk = at(mesh(new THREE.ConeGeometry(0.014, 0.06, 5), M.tusk, { cast: false }), 0.085 * s, -0.08, 0.36, head); tk.rotation.z = -0.3 * s; }
  const eyes = [];
  for (const s of [-1, 1]) {
    const e = at(new THREE.Group(), 0.1 * s, 0.07, 0.235, head);
    at(mesh(rbox(0.04, 0.035, 0.012, 0.01), M.eye, { cast: false }), 0, 0, 0, e);
    at(mesh(rbox(0.012, 0.012, 0.006, 0.004), M.white, { cast: false }), 0.008, 0.008, 0.007, e);
    eyes.push(e);
  }
  const ears = [];
  const earGeo = new THREE.ConeGeometry(0.085, 0.18, 4); earGeo.rotateY(Math.PI / 4); earGeo.scale(1, 1, 0.4); earGeo.translate(0, 0.08, 0);
  for (const s of [-1, 1]) { const base = at(new THREE.Group(), 0.12 * s, 0.15, 0.04, head); at(mesh(earGeo, M.coat), 0, 0, 0, base); base.rotation.set(0.5, 0, -0.35 * s); ears.push({ base, s }); }
  // curly tail: four short segments that coil
  const tail = at(new THREE.Group(), 0, 0.2, -0.72, body); const tsegs = [tail]; let par = tail;
  for (let i = 0; i < 4; i++) { const seg = at(new THREE.Group(), 0, 0, i ? -0.045 : 0, par); at(mesh(rbox(0.035, 0.035, 0.055, 0.015), M.coat), 0, 0, -0.025, seg); tsegs.push(seg); par = seg; }
  const P = { root, body, legs, neck, head, jaw, eyes, ears, tail, tsegs, o };
  pigRest(P);
  return P;
}

export function pigRest(P) {
  P.root.rotation.x = 0; P.root.rotation.z = 0;
  P.body.position.y = PIG_HIP; P.body.rotation.set(0, 0, 0);
  for (const l of P.legs) { l.hip.rotation.set(0, 0, 0); l.knee.rotation.set(0, 0, 0); }
  P.neck.rotation.set(0, 0, 0); P.head.rotation.set(0, 0, 0); P.jaw.rotation.set(0, 0, 0);
  for (const e of P.eyes) e.scale.set(1, 1, 1);
  P.ears.forEach(e => e.base.rotation.set(0.5, 0, -0.35 * e.s));
  P.tsegs.forEach((s, i) => s.rotation.set(i ? 0.9 : -0.6, i ? 0.4 : 0, 0));
}
// a trot: diagonal pairs swing together, the body bobs a little and the head nods
export function pigWalk(P, phase, k = 1) {
  P.legs.forEach(l => { const diag = (l.front ? 1 : -1) * l.s > 0 ? 0 : Math.PI; const sw = Math.sin(phase + diag) * 0.5 * k;
    l.hip.rotation.x = sw; l.knee.rotation.x = (l.front ? -1 : 1) * Math.max(0, Math.cos(phase + diag)) * 0.45 * k; });
  P.body.position.y = PIG_HIP + Math.abs(Math.sin(phase)) * 0.015 * k; P.neck.rotation.x = Math.sin(phase * 2) * 0.05 * k;
}
// rooting: head down, snout nudging the soil in short shoves, ears flopping, tail flicking
export function pigRoot(P, t, k = 1) {
  const sh = Math.max(0, Math.sin(t * 6.3)) ** 2, sway = Math.sin(t * 1.7);
  P.neck.rotation.x = (0.55 + 0.12 * sh) * k; P.head.rotation.x = (0.25 + 0.08 * sh) * k; P.neck.rotation.y = 0.18 * sway * k;
  P.body.rotation.x = 0.06 * k; P.legs.forEach(l => { if (l.front) { l.hip.rotation.x = -0.06 * k; } });
  P.ears.forEach(e => { e.base.rotation.x = 0.5 + 0.25 * sh * k; });
}
export function pigLook(P, yaw = 0, pitch = 0) { P.neck.rotation.y = yaw * 0.6; P.head.rotation.y = yaw * 0.4; P.neck.rotation.x = pitch * 0.6; P.head.rotation.x = pitch * 0.4; }
export function pigBlink(P, t, off = 0) { const k = (t + off) % 3.3, b = k < 0.12 ? Math.sin((k / 0.12) * Math.PI) : 0; for (const e of P.eyes) e.scale.y = Math.max(0.12, 1 - b); }
export function pigTail(P, t, k = 1) { P.tsegs.forEach((s, i) => { if (i) s.rotation.y = 0.4 + Math.sin(t * 9 + i) * 0.25 * k; }); P.tail.rotation.y = Math.sin(t * 5) * 0.3 * k; }
export function pigEars(P, t, k = 1) { P.ears.forEach(e => { e.base.rotation.x += Math.sin(t * 3.1 + e.s) * 0.12 * k; e.base.rotation.z = -0.35 * e.s + Math.sin(t * 2.3 + e.s * 2) * 0.08 * k; }); }
const _b = new THREE.Box3();
export function pigGround(P, g = 0) { P.root.position.y = 0; P.root.updateMatrixWorld(true); let mn = Infinity;
  for (const l of P.legs) { _b.setFromObject(l.knee, true); mn = Math.min(mn, _b.min.y); } P.root.position.y += g - mn; }
