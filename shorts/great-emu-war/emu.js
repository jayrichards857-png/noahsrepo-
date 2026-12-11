// Low-poly emus drawn as one instanced mesh per body part, so a whole herd costs a few draw calls.
// Legs are solved with 2-bone IK every frame, so the standing foot always rests on the ground.
import { THREE, mat, mesh, rbox, at, rng, V, clamp } from './engine.js';

const LU = 0.44, LL = 0.52; // visible upper leg (to the backward-bending ankle), lower leg
export const EMU_H = 0.86;

function shaggy(seed) {
  const g = new THREE.IcosahedronGeometry(1, 2), p = g.attributes.position, r = rng(seed), v = new THREE.Vector3();
  const cache = new Map();
  for (let i = 0; i < p.count; i++) {
    v.fromBufferAttribute(p, i); const key = v.toArray().map(n => n.toFixed(3)).join();
    if (!cache.has(key)) cache.set(key, 0.92 + r() * 0.16);
    const k = cache.get(key);
    v.multiplyScalar(k); if (v.y < 0) v.y *= 0.8;
    v.set(v.x * 0.34, v.y * 0.3, v.z * 0.5);
    if (v.z < -0.2) v.y -= (-0.2 - v.z) * 0.5; // drooping rump
    p.setXYZ(i, v.x, v.y, v.z);
  }
  g.computeVertexNormals(); return g;
}
function skirt(seed) { // hanging feather fringe around the thighs
  const g = new THREE.CylinderGeometry(0.27, 0.34, 0.34, 14, 1, true), p = g.attributes.position, r = rng(seed);
  for (let i = 0; i < p.count; i++) if (p.getY(i) < 0) p.setY(i, p.getY(i) - r() * 0.12);
  g.scale(1, 1, 1.35); g.computeVertexNormals(); return g;
}

export function makeHerd(scene, N) {
  // ---- template rig ----
  const T = new THREE.Group();
  const bodyP = at(new THREE.Group(), 0, EMU_H, 0, T);
  const parts = [];
  const add = (geo, m, parent, x, y, z, cast = true) => { const o = at(new THREE.Mesh(geo, m), x, y, z, parent); parts.push({ o, cast }); return o; };
  const feather = mat('#6d5b49', { rough: 0.95 }), feather2 = mat('#59493b', { rough: 0.95, side: THREE.DoubleSide });
  feather2.side = THREE.DoubleSide;
  const skinBlue = mat('#6e8191', { rough: 0.7, flat: false }), dark = mat('#3a332d', { rough: 0.8 }), legM = mat('#7c786f', { rough: 0.75 }),
    beakM = mat('#2a2622', { rough: 0.5 }), eyeM = mat('#7a3a1c', { rough: 0.2, flat: false });
  add(shaggy(3), feather, bodyP, 0, 0.24, -0.04);
  add(skirt(5), feather2, bodyP, 0, 0.06, -0.06);
  const neck = at(new THREE.Group(), 0, 0.36, 0.3, bodyP);
  const ng = new THREE.CylinderGeometry(0.06, 0.09, 0.36, 8); ng.translate(0, 0.18, 0);
  add(ng, mat('#54473b', { rough: 0.95 }), neck, 0, 0, 0);
  const neck2 = at(new THREE.Group(), 0, 0.34, 0, neck);
  const ng2 = new THREE.CylinderGeometry(0.04, 0.055, 0.36, 8); ng2.translate(0, 0.18, 0);
  add(ng2, skinBlue, neck2, 0, 0, 0);
  const head = at(new THREE.Group(), 0, 0.36, 0, neck2);
  add(rbox(0.1, 0.09, 0.15, 0.035), dark, head, 0, 0.035, 0.035);
  add(rbox(0.045, 0.028, 0.09, 0.012), beakM, head, 0, 0.018, 0.14);
  for (const s of [-1, 1]) add(new THREE.SphereGeometry(0.017, 8, 6), eyeM, head, 0.047 * s, 0.05, 0.065, false);
  const legs = [];
  for (const s of [-1, 1]) {
    const hip = at(new THREE.Group(), 0.12 * s, 0, 0.02, bodyP);
    const ug = new THREE.CylinderGeometry(0.035, 0.05, LU, 6); ug.translate(0, -LU / 2, 0);
    add(ug, legM, hip, 0, 0, 0);
    const ank = at(new THREE.Group(), 0, -LU, 0, hip);
    const lg = new THREE.CylinderGeometry(0.026, 0.03, LL, 6); lg.translate(0, -LL / 2, 0);
    add(lg, legM, ank, 0, 0, 0);
    const foot = at(new THREE.Group(), 0, -LL, 0, ank);
    for (const a of [-0.38, 0, 0.38]) { const tg = rbox(0.026, 0.022, 0.12, 0.009); tg.translate(0, 0.011, 0.055); const t = add(tg, legM, foot, 0, 0, 0, false); t.rotation.y = a; }
    legs.push({ hip, ank, foot, s });
  }
  // ---- instanced copies ----
  const inst = parts.map(({ o, cast }) => {
    const im = new THREE.InstancedMesh(o.geometry, o.material, N);
    im.castShadow = cast; im.receiveShadow = true; im.frustumCulled = false; im.count = 0;
    scene.add(im); return im;
  });
  const H = { T, bodyP, neck, neck2, head, legs, inst, parts, N, n: 0 };
  return H;
}

function solve(f, h) {
  let d = Math.hypot(f, h); const dd = clamp(d, Math.abs(LU - LL) + 1e-3, LU + LL - 1e-3);
  const a = Math.atan2(f, h), b = Math.acos(clamp((LU * LU + dd * dd - LL * LL) / (2 * LU * dd), -1, 1));
  const t1 = a - b, jx = LU * Math.sin(t1), jy = -LU * Math.cos(t1);
  const t2 = Math.atan2(f - jx, jy + h);
  return [t1, t2];
}

// state: { x, z, yaw, run (0..1), phase, speed, neck (0 upright, 1 running), peck (0..1), headYaw, crouch (0..1), alert (0..1), scale }
export function poseEmu(H, s) {
  const { T, bodyP, neck, neck2, head, legs } = H;
  const sc = s.scale ?? 1, run = s.run ?? 0, crouch = s.crouch ?? 0, ph = s.phase ?? 0;
  T.position.set(s.x, 0, s.z); T.rotation.set(0, s.yaw ?? 0, 0); T.scale.setScalar(sc);
  const stride = 0.25 + 0.85 * run, lift = 0.1 + 0.22 * run;
  let hh = EMU_H - 0.1 * run - 0.5 * crouch;
  const bob = run * 0.05 * Math.abs(Math.cos(ph)) + (1 - run) * 0.008 * Math.sin(ph * 2);
  hh += bob;
  bodyP.position.y = hh; bodyP.rotation.set(0.1 * run - 0.05 * (s.alert ?? 0) + 0.15 * crouch, 0, Math.sin(ph) * 0.04 * run);
  const step = (s.step ?? (run > 0 ? 1 : 0));
  legs.forEach((L, i) => {
    const p = ph + i * Math.PI;
    let f, y;
    const u = ((p % (Math.PI * 2)) + Math.PI * 2) % (Math.PI * 2);
    if (step <= 0) { f = 0.03; y = 0; }
    else if (u < Math.PI) { f = stride / 2 - stride * (u / Math.PI); y = 0; }
    else { const k = (u - Math.PI) / Math.PI; f = -stride / 2 + stride * (k * k * (3 - 2 * k)); y = lift * Math.sin(Math.PI * k); }
    f *= step; y *= step;
    // body pitch moves the hip forward/back a little; compensate so the planted foot stays put
    const [t1, t2] = solve(f + 0.03 * (1 - step), hh - y);
    L.hip.rotation.set(-t1 - bodyP.rotation.x, 0, 0);
    L.ank.rotation.set(-(t2 - t1), 0, 0);
    L.foot.rotation.set(t2, 0, 0);
  });
  // neck: upright S-curve, stretched forward when running, down to the ground when pecking
  const peck = s.peck ?? 0, alert = s.alert ?? 0;
  const n1 = -0.15 + 0.5 * run + 1.25 * peck - 0.15 * alert + 0.6 * crouch, n2 = 0.25 - 0.2 * run + 0.45 * peck - 0.2 * alert + 0.5 * crouch;
  neck.rotation.set(n1, (s.headYaw ?? 0) * 0.4, 0);
  neck2.rotation.set(n2, (s.headYaw ?? 0) * 0.6, 0);
  head.rotation.set(-(n1 + n2 + bodyP.rotation.x) + 0.15 * peck + (s.headTilt ?? 0) * 0, 0, s.headTilt ?? 0);
}

const _m = new THREE.Matrix4();
export function beginHerd(H) { H.n = 0; }
export function addEmu(H, s) {
  if (H.n >= H.N) return;
  poseEmu(H, s); H.T.updateMatrixWorld(true);
  H.parts.forEach(({ o }, k) => H.inst[k].setMatrixAt(H.n, o.matrixWorld));
  H.n++;
}
export function endHerd(H) {
  for (const im of H.inst) { im.count = H.n; im.instanceMatrix.needsUpdate = true; }
}
