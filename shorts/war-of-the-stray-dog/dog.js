// A blocky village dog in the same style as the characters: box body, box head with a painted-on face, two-part legs.
// Root sits on the ground between the four paws and faces +z.
import { THREE, mat, mesh, rbox, at, shade } from './engine.js';

const sm = (c, rough = 0.8) => mat(c, { rough, flat: false });
export const DOG_HIP = 0.4;                // hip and shoulder pivot height
const LEG_A = 0.2, LEG_B = 0.17;           // upper and lower leg; the paw adds 0.03 below the lower leg

export function makeDog(o = {}) {
  const { coat = '#c8955a', chest = '#f0e2c8', dark = '#7a4e2a', seed = 1 } = o;
  const M = { coat: sm(coat), chest: sm(chest), dark: sm(dark), eye: sm('#121212', 0.25), nose: sm('#1a1412', 0.35),
    white: mat('#ffffff', { rough: 0.2, flat: false, emissive: '#ffffff', ei: 0.4 }), mouth: sm('#5a1e1e', 0.6), tongue: sm('#e07a80', 0.5) };
  const root = new THREE.Group();
  // the body pivots at the shoulders (front hips) so it can tip back to sit
  const body = at(new THREE.Group(), 0, DOG_HIP, 0.28, root);
  const torso = at(mesh(rbox(0.36, 0.32, 0.8, 0.08), M.coat), 0, 0.07, -0.3, body);
  at(mesh(rbox(0.28, 0.24, 0.3, 0.07), M.chest, { cast: false }), 0, -0.0, 0.04, body);               // pale chest
  at(mesh(rbox(0.37, 0.07, 0.42, 0.03), M.dark, { cast: false }), 0, 0.21, -0.36, body);             // darker saddle on the back
  const legs = [];
  for (const [zf, front] of [[0, true], [-0.58, false]]) for (const s of [-1, 1]) {
    const hip = at(new THREE.Group(), 0.115 * s, 0, zf, body);
    at(mesh(rbox(0.13, LEG_A + 0.08, 0.15, 0.04), M.coat), 0, -LEG_A / 2 + 0.04, 0, hip);
    const knee = at(new THREE.Group(), 0, -LEG_A, 0, hip);
    at(mesh(rbox(0.11, LEG_B + 0.03, 0.12, 0.035), M.coat), 0, -LEG_B / 2, 0, knee);
    at(mesh(rbox(0.13, 0.06, 0.17, 0.025), M.chest), 0, -LEG_B - 0.0, 0.025, knee);                   // white paw
    legs.push({ hip, knee, front, s });
  }
  // neck and head: a big boxy head with a long muzzle, ears hanging at the sides
  const neck = at(new THREE.Group(), 0, 0.16, 0.08, body);
  at(mesh(rbox(0.24, 0.2, 0.2, 0.06), M.coat), 0, 0.05, 0.0, neck);
  const head = at(new THREE.Group(), 0, 0.17, 0.08, neck);
  at(mesh(rbox(0.36, 0.3, 0.3, 0.07), M.coat), 0, 0.04, 0.0, head);
  at(mesh(rbox(0.2, 0.13, 0.2, 0.045), M.coat), 0, -0.04, 0.22, head);                                // muzzle
  at(mesh(rbox(0.16, 0.06, 0.12, 0.025), M.chest, { cast: false }), 0, -0.085, 0.27, head);           // pale chin
  at(mesh(rbox(0.09, 0.06, 0.05, 0.018), M.nose, { cast: false }), 0, 0.01, 0.33, head);               // nose
  const jaw = at(new THREE.Group(), 0, -0.1, 0.15, head);                                            // the lower jaw opens to bark or pant
  at(mesh(rbox(0.16, 0.04, 0.17, 0.015), M.chest), 0, -0.01, 0.08, jaw);
  const tongue = at(mesh(rbox(0.08, 0.015, 0.1, 0.007), M.tongue, { cast: false }), 0, 0.012, 0.12, jaw); tongue.visible = false;
  const eyes = [];
  for (const s of [-1, 1]) {
    const e = at(new THREE.Group(), 0.085 * s, 0.09, 0.152, head);
    at(mesh(rbox(0.05, 0.066, 0.012, 0.012), M.eye, { cast: false }), 0, 0, 0, e);
    at(mesh(rbox(0.016, 0.018, 0.006, 0.004), M.white, { cast: false }), 0.009, 0.016, 0.007, e);
    eyes.push(e);
    at(mesh(rbox(0.065, 0.016, 0.01, 0.005), M.dark, { cast: false }), 0.085 * s, 0.15, 0.153, head).rotation.z = 0.12 * s; // brow spot
  }
  const ears = [];
  for (const s of [-1, 1]) {
    const base = at(new THREE.Group(), 0.175 * s, 0.17, -0.02, head);
    at(mesh(rbox(0.05, 0.06, 0.13, 0.02), M.dark), 0.005 * s, -0.01, 0, base);
    const tip = at(new THREE.Group(), 0.02 * s, -0.03, 0, base);
    at(mesh(rbox(0.045, 0.17, 0.12, 0.02), M.dark), 0, -0.085, 0.0, tip);
    ears.push({ base, tip, s });
  }
  // tail: two segments
  const tail = at(new THREE.Group(), 0, 0.14, -0.68, body);
  at(mesh(rbox(0.075, 0.075, 0.18, 0.03), M.coat), 0, 0, -0.08, tail);
  const tail2 = at(new THREE.Group(), 0, 0, -0.16, tail);
  at(mesh(rbox(0.07, 0.07, 0.16, 0.03), M.chest), 0, 0, -0.07, tail2);
  const D = { root, body, torso, legs, neck, head, jaw, tongue, eyes, ears, tail, tail2 };
  dogRest(D);
  return D;
}

export function dogRest(D) {
  D.body.position.y = DOG_HIP; D.body.rotation.set(0, 0, 0);
  for (const l of D.legs) { l.hip.rotation.set(0, 0, 0); l.knee.rotation.set(0, 0, 0); }
  D.neck.rotation.set(0, 0, 0); D.head.rotation.set(0, 0, 0); D.jaw.rotation.x = 0; D.tongue.visible = false;
  D.tail.rotation.set(-0.6, 0, 0); D.tail2.rotation.set(-0.4, 0, 0);
  for (const e of D.eyes) e.scale.set(1, 1, 1);
  for (const e of D.ears) { e.tip.rotation.set(0, 0, 0.12 * e.s); }
}
// tail wag: side to side, fast when happy
export function dogWag(D, t, k = 1, speed = 11) { D.tail.rotation.y = Math.sin(t * speed) * 0.55 * k; D.tail2.rotation.y = Math.sin(t * speed - 0.8) * 0.4 * k; }
export function dogBlink(D, t, off = 0) { const k = (t + off) % 4.1, b = k < 0.12 ? Math.sin((k / 0.12) * Math.PI) : 0; for (const e of D.eyes) e.scale.y = Math.max(0.12, 1 - b); }
export function dogPant(D, t, k = 1) { D.jaw.rotation.x = (0.25 + 0.08 * Math.sin(t * 14)) * k; D.tongue.visible = k > 0.3; }
export function dogBark(D, k) { D.jaw.rotation.x = 0.55 * k; D.tongue.visible = false; D.head.rotation.x = -0.15 * k; }
// head tilt (the curious look) and where the head points
export function dogLook(D, yaw = 0, pitch = 0, tilt = 0) { D.neck.rotation.y = yaw * 0.5; D.head.rotation.y = yaw * 0.5; D.head.rotation.x += pitch; D.head.rotation.z = tilt; }
export function dogEars(D, perk = 0, flap = 0) { for (const e of D.ears) { e.tip.rotation.z = (0.12 + perk * 0.9 + flap) * e.s; e.tip.rotation.x = -0.1 * perk; } }

// Sit: the hind end drops, the front legs stay straight and planted, the head stays level.
export function dogSit(D, k = 1) {
  const p = 0.42 * k;                      // body pitch, nose up
  D.body.rotation.x = -p;
  for (const l of D.legs) {
    if (l.front) { l.hip.rotation.x = p; l.knee.rotation.x = 0; }
    else { l.hip.rotation.x = p - 1.3 * k; l.knee.rotation.x = 2.45 * k; }
  }
  D.neck.rotation.x = p * 0.7; D.head.rotation.x = p * 0.3;
  D.tail.rotation.x = -0.6 + 0.35 * k; D.tail2.rotation.x = -0.4 + 0.5 * k;
}
// Trot: diagonal pairs move together.
export function dogTrot(D, phase, k = 1) {
  const sw = 0.42 * k;
  D.legs.forEach((l, i) => { const ph = phase + ((l.front ? 0 : Math.PI) + (l.s > 0 ? Math.PI : 0)); const a = Math.sin(ph) * sw;
    l.hip.rotation.x = a; l.knee.rotation.x = (l.front ? -1 : 1) * Math.max(0, Math.cos(ph)) * 0.6 * k; });
  D.body.position.y = DOG_HIP + Math.abs(Math.sin(phase * 2)) * 0.02 * k - 0.01 * k;
  D.head.rotation.x = Math.sin(phase * 2) * 0.04 * k;
}
// Gallop: front pair and hind pair swing together, half a stride apart; the back flexes and the body rocks.
export function dogRun(D, phase, k = 1) {
  const sw = 0.75 * k;
  D.legs.forEach(l => { const ph = phase + (l.front ? 0 : Math.PI * 0.9) + (l.s > 0 ? 0.25 : 0); const a = Math.sin(ph) * sw;
    l.hip.rotation.x = a; l.knee.rotation.x = (l.front ? -1 : 1) * Math.max(0, Math.cos(ph)) * 1.0 * k; });
  D.body.rotation.x = Math.sin(phase + 0.4) * 0.09 * k;
  D.body.position.y = DOG_HIP + (Math.sin(phase * 2 + 0.6) * 0.5 + 0.5) * 0.06 * k - 0.03 * k;
  D.neck.rotation.x = -Math.sin(phase + 0.4) * 0.12 * k;
  D.tail.rotation.x = -0.9 * k - 0.4 * (1 - k); D.tail2.rotation.x = -0.1;
  for (const e of D.ears) e.tip.rotation.z = (0.25 + (Math.sin(phase * 2) * 0.5 + 0.5) * 0.6 * k) * e.s;
}
const _b = new THREE.Box3();
// put the lowest paw on the ground
export function dogGround(D, ground = 0) { D.root.updateMatrixWorld(true); _b.setFromObject(D.root, true); D.root.position.y += ground - _b.min.y; }
