// A blocky sled dog in the style of the characters: thick-coated body, a pale face mask under a dark cap, upright
// triangular ears, a bushy tail curled over the back, and a working harness (chest band and back strap).
// Root sits on the ground between the four paws and faces +z. D.tug is the harness ring above the tail (tug line),
// D.collar the neck ring at the front of the chest (neck line).
import { THREE, mat, mesh, rbox, at, shade } from './engine.js';

const sm = (c, rough = 0.85) => mat(c, { rough, flat: false });
export const DOG_HIP = 0.42;
const LEG_A = 0.21, LEG_B = 0.18;

export function makeHusky(o = {}) {
  const { coat = '#7a7470', pale = '#ece6da', dark = '#3a3634', harness = '#a8302a', eye = '#16120e', bronze = null, seed = 1 } = o;
  const M = bronze ? { coat: sm(bronze, 0.35), pale: sm(bronze, 0.35), dark: sm(shade(bronze, -0.06), 0.4), eye: sm(shade(bronze, -0.12), 0.4), nose: sm(shade(bronze, -0.12), 0.4), white: sm(bronze, 0.4), tongue: sm(bronze, 0.4), harness: sm(bronze, 0.35) }
    : { coat: sm(coat), pale: sm(pale), dark: sm(dark), eye: sm(eye, 0.25), nose: sm('#141010', 0.35), white: mat('#ffffff', { rough: 0.2, flat: false, emissive: '#ffffff', ei: 0.4 }), tongue: sm('#d87078', 0.5), harness: sm(harness, 0.7) };
  if (bronze) { for (const k in M) { M[k].metalness = 0.35; } }
  const root = new THREE.Group();
  const body = at(new THREE.Group(), 0, DOG_HIP, 0.28, root);
  at(mesh(rbox(0.34, 0.31, 0.82, 0.09), M.coat), 0, 0.07, -0.31, body);                                    // body
  at(mesh(rbox(0.35, 0.07, 0.66, 0.03), M.dark, { cast: false }), 0, 0.2, -0.33, body);                   // dark saddle
  at(mesh(rbox(0.27, 0.1, 0.62, 0.04), M.pale, { cast: false }), 0, -0.07, -0.3, body);                   // pale belly
  at(mesh(rbox(0.3, 0.28, 0.24, 0.08), M.pale), 0, 0.03, 0.06, body);                                     // pale chest
  // harness: a padded chest band, a strap along the spine, a ring above the tail
  if (!bronze) {
    at(mesh(rbox(0.355, 0.05, 0.3, 0.02), M.harness, { cast: false }), 0, 0.235, -0.02, body);
    at(mesh(rbox(0.37, 0.24, 0.05, 0.02), M.harness, { cast: false }), 0, 0.08, 0.0, body);
    at(mesh(rbox(0.09, 0.03, 0.72, 0.012), M.harness, { cast: false }), 0, 0.24, -0.32, body);
    for (const s of [-1, 1]) at(mesh(rbox(0.03, 0.05, 0.6, 0.012), M.harness, { cast: false }), 0.175 * s, 0.1, -0.3, body);
  }
  const tug = at(new THREE.Object3D(), 0, 0.22, -0.72, body);
  const collar = at(new THREE.Object3D(), 0, 0.2, 0.2, body);
  const legs = [];
  for (const [zf, front] of [[0, true], [-0.6, false]]) for (const s of [-1, 1]) {
    const hip = at(new THREE.Group(), 0.11 * s, 0, zf, body);
    at(mesh(rbox(0.14, LEG_A + 0.1, 0.16, 0.045), M.coat), 0, -LEG_A / 2 + 0.05, 0, hip);
    const knee = at(new THREE.Group(), 0, -LEG_A, 0, hip);
    at(mesh(rbox(0.11, LEG_B + 0.03, 0.12, 0.035), M.pale), 0, -LEG_B / 2, 0, knee);
    at(mesh(rbox(0.13, 0.06, 0.17, 0.025), M.pale), 0, -LEG_B, 0.025, knee);
    legs.push({ hip, knee, front, s });
  }
  // neck ruff and head
  const neck = at(new THREE.Group(), 0, 0.15, 0.1, body);
  at(mesh(rbox(0.3, 0.26, 0.24, 0.08), M.coat), 0, 0.05, -0.02, neck);
  const head = at(new THREE.Group(), 0, 0.18, 0.08, neck);
  at(mesh(rbox(0.32, 0.27, 0.28, 0.07), M.coat), 0, 0.04, 0.0, head);                                    // skull (dark cap)
  at(mesh(rbox(0.3, 0.15, 0.04, 0.02), M.pale, { cast: false }), 0, -0.02, 0.135, head);                  // pale mask
  at(mesh(rbox(0.07, 0.12, 0.03, 0.015), M.pale, { cast: false }), 0, 0.1, 0.14, head);                   // blaze between the eyes
  at(mesh(rbox(0.17, 0.12, 0.2, 0.045), M.pale), 0, -0.04, 0.22, head);                                  // muzzle
  at(mesh(rbox(0.085, 0.055, 0.05, 0.018), M.nose, { cast: false }), 0, 0.01, 0.32, head);
  const jaw = at(new THREE.Group(), 0, -0.1, 0.15, head);
  at(mesh(rbox(0.15, 0.04, 0.16, 0.015), M.pale), 0, -0.01, 0.07, jaw);
  const tongue = at(mesh(rbox(0.07, 0.015, 0.1, 0.007), M.tongue, { cast: false }), 0, 0.012, 0.11, jaw); tongue.visible = false;
  const eyes = [];
  for (const s of [-1, 1]) {
    const e = at(new THREE.Group(), 0.08 * s, 0.07, 0.143, head);
    at(mesh(rbox(0.05, 0.045, 0.012, 0.012), M.eye, { cast: false }), 0, 0, 0, e);
    if (!bronze) at(mesh(rbox(0.014, 0.014, 0.006, 0.004), M.white, { cast: false }), 0.01, 0.01, 0.007, e);
    eyes.push(e);
    at(mesh(rbox(0.05, 0.018, 0.01, 0.005), M.pale, { cast: false }), 0.085 * s, 0.115, 0.142, head);    // pale brow spot
  }
  const ears = [];
  const earGeo = new THREE.ConeGeometry(0.075, 0.17, 4); earGeo.rotateY(Math.PI / 4); earGeo.scale(1, 1, 0.55);
  for (const s of [-1, 1]) {
    const base = at(new THREE.Group(), 0.1 * s, 0.17, -0.03, head);
    at(mesh(earGeo, M.coat), 0, 0.075, 0, base);
    if (!bronze) at(mesh(rbox(0.06, 0.1, 0.01, 0.004), M.pale, { cast: false }), 0, 0.05, 0.02, base);
    base.rotation.z = -0.18 * s; ears.push({ base, s });
  }
  // bushy tail: three segments that curl up over the back
  const tail = at(new THREE.Group(), 0, 0.16, -0.7, body);
  at(mesh(rbox(0.12, 0.12, 0.2, 0.05), M.coat), 0, 0, -0.08, tail);
  const tail2 = at(new THREE.Group(), 0, 0, -0.17, tail);
  at(mesh(rbox(0.13, 0.13, 0.2, 0.05), M.coat), 0, 0, -0.08, tail2);
  const tail3 = at(new THREE.Group(), 0, 0, -0.17, tail2);
  at(mesh(rbox(0.11, 0.11, 0.16, 0.045), M.pale), 0, 0, -0.06, tail3);
  const D = { root, body, legs, neck, head, jaw, tongue, eyes, ears, tail, tail2, tail3, tug, collar, o };
  dogRest(D);
  return D;
}

export function dogRest(D) {
  D.body.position.set(0, DOG_HIP, 0.28); D.body.rotation.set(0, 0, 0);
  for (const l of D.legs) { l.hip.rotation.set(0, 0, 0); l.knee.rotation.set(0, 0, 0); }
  D.neck.rotation.set(0, 0, 0); D.head.rotation.set(0, 0, 0); D.jaw.rotation.x = 0; D.tongue.visible = false;
  D.tail.rotation.set(1.15, 0, 0); D.tail2.rotation.set(1.0, 0, 0); D.tail3.rotation.set(0.8, 0, 0);
  for (const e of D.eyes) e.scale.set(1, 1, 1);
  for (const e of D.ears) e.base.rotation.set(0, 0, -0.18 * e.s);
}
export function dogBlink(D, t, off = 0) { const k = (t + off) % 4.3, b = k < 0.12 ? Math.sin((k / 0.12) * Math.PI) : 0; for (const e of D.eyes) e.scale.y = Math.max(0.12, 1 - b); }
export function dogPant(D, t, k = 1) { D.jaw.rotation.x = (0.28 + 0.08 * Math.sin(t * 14)) * k; D.tongue.visible = k > 0.3; }
export function dogLook(D, yaw = 0, pitch = 0, tilt = 0) { D.neck.rotation.y = yaw * 0.5; D.head.rotation.y = yaw * 0.5; D.head.rotation.x += pitch; D.head.rotation.z = tilt; }
export function dogWag(D, t, k = 1, speed = 9) { D.tail.rotation.y = Math.sin(t * speed) * 0.35 * k; }
// ears laid back (running into the wind) or pricked
export function dogEars(D, back = 0) { for (const e of D.ears) e.base.rotation.set(-0.9 * back, 0, -0.18 * e.s * (1 - back * 0.5)); }
// stand alert in harness: weight forward, head up
export function dogStand(D, t, seed = 0, k = 1) {
  D.body.position.y = DOG_HIP + Math.sin(t * 1.7 + seed) * 0.006;
  D.neck.rotation.x = -0.1 * k; D.head.rotation.x = 0.05 * k;
  D.tail.rotation.y = Math.sin(t * 2.1 + seed) * 0.08;
}
export function dogSit(D, k = 1) {
  const p = 0.48 * k;
  D.body.rotation.x = -p;
  for (const l of D.legs) {
    if (l.front) { l.hip.rotation.x = p; l.knee.rotation.x = 0; }
    else { l.hip.rotation.x = p - 1.35 * k; l.knee.rotation.x = 2.5 * k; }
  }
  D.neck.rotation.x = p * 0.6; D.head.rotation.x = p * 0.35;
  D.tail.rotation.x = 1.15 - 1.4 * k; D.tail2.rotation.x = 1.0 - 0.6 * k; D.tail3.rotation.x = 0.8 - 0.4 * k;
}
// a lying rest: chest down, legs tucked
export function dogLie(D, k = 1) {
  D.body.position.y = DOG_HIP - 0.27 * k;
  for (const l of D.legs) { if (l.front) { l.hip.rotation.x = -1.45 * k; l.knee.rotation.x = 0; } else { l.hip.rotation.x = -1.2 * k; l.knee.rotation.x = 2.4 * k; } }
  D.neck.rotation.x = -0.05 * k;
}
// gallop/lope in harness: front pair and hind pair half a stride apart, the back flexes, the tail stays up
export function dogRun(D, phase, k = 1) {
  const sw = 0.7 * k;
  D.legs.forEach(l => { const ph = phase + (l.front ? 0 : Math.PI * 0.9) + (l.s > 0 ? 0.25 : 0); const a = Math.sin(ph) * sw;
    l.hip.rotation.x = a; l.knee.rotation.x = (l.front ? -1 : 1) * Math.max(0, Math.cos(ph)) * 0.95 * k; });
  D.body.rotation.x = Math.sin(phase + 0.4) * 0.08 * k;
  D.body.position.y = DOG_HIP + (Math.sin(phase * 2 + 0.6) * 0.5 + 0.5) * 0.05 * k - 0.035 * k;
  D.neck.rotation.x = 0.12 * k - Math.sin(phase + 0.4) * 0.1 * k;
  D.tail.rotation.x = 1.15 - 0.55 * k; D.tail2.rotation.x = 1.0 - 0.3 * k;
}
export function dogTrot(D, phase, k = 1) {
  const sw = 0.4 * k;
  D.legs.forEach(l => { const ph = phase + ((l.front ? 0 : Math.PI) + (l.s > 0 ? Math.PI : 0)); const a = Math.sin(ph) * sw;
    l.hip.rotation.x = a; l.knee.rotation.x = (l.front ? -1 : 1) * Math.max(0, Math.cos(ph)) * 0.6 * k; });
  D.body.position.y = DOG_HIP + Math.abs(Math.sin(phase * 2)) * 0.02 * k - 0.01 * k;
}
const _b = new THREE.Box3();
export function dogGround(D, ground = 0) { D.root.updateMatrixWorld(true); _b.setFromObject(D.root, true); D.root.position.y += ground - _b.min.y; }
