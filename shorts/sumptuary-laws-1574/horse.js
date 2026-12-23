// A blocky draught horse (bay, black mane and tail, a collar and harness) with jointed legs, neck and head, and a
// two-wheeled-axle dray wagon. Root at the hooves, facing +z.
import { THREE, mat, mesh, box, cyl, at, rbox } from './engine.js';
const sm = (c, rough = 0.8, extra = {}) => mat(c, { rough, flat: false, ...extra });

export function makeHorse(o = {}) {
  const coat = sm(o.coat || '#6a3e22', 0.7), dark = sm(o.mane || '#1a1410', 0.8), hoof = sm('#2a2420', 0.6), leather = sm('#2a1a12', 0.6), brass = sm('#c9a640', 0.3, { metal: 0.8 });
  const blaze = sm('#efe6d6', 0.7), eye = sm('#0e0c0a', 0.2);
  const root = new THREE.Group(), body = at(new THREE.Group(), 0, 0, 0, root);
  at(mesh(rbox(0.62, 0.66, 1.6, 0.12), coat), 0, 1.3, 0, body);                     // barrel
  at(mesh(rbox(0.6, 0.62, 0.5, 0.12), coat), 0, 1.36, 0.66, body);                  // chest
  at(mesh(rbox(0.62, 0.6, 0.5, 0.12), coat), 0, 1.34, -0.64, body);                 // rump
  if (o.ride) { // saddle, saddle-cloth, breast strap and girth
    const cl = sm(o.cloth || '#7a2a26', 0.9), gd = sm('#c9a640', 0.4, { metal: 0.6 }); at(mesh(rbox(0.68, 0.05, 0.86, 0.02), cl), 0, 1.645, -0.02, body); for (const s of [-1, 1]) { at(mesh(rbox(0.035, 0.5, 0.86, 0.012), cl), s * 0.33, 1.42, -0.02, body); at(mesh(box(0.042, 0.045, 0.87), gd), s * 0.331, 1.19, -0.02, body); }
    at(mesh(rbox(0.36, 0.09, 0.52, 0.04), leather), 0, 1.7, -0.02, body); at(mesh(rbox(0.36, 0.17, 0.08, 0.03), leather), 0, 1.76, -0.3, body); at(mesh(box(0.645, 0.09, 0.04), leather), 0, 1.42, 0.9, body); at(mesh(box(0.632, 0.67, 0.07), leather), 0, 1.3, 0.42, body);
  } else {
  // collar and back strap
  const collar = at(mesh(new THREE.TorusGeometry(0.34, 0.08, 6, 14), leather), 0, 1.62, 0.86, body); collar.scale.set(0.95, 1.25, 1);
  at(mesh(box(0.66, 0.08, 0.14), leather), 0, 1.65, 0.05, body); at(mesh(box(0.64, 0.5, 0.06), leather), 0, 1.36, 0.05, body).scale.set(1.065, 1, 1);
  at(mesh(box(0.06, 0.06, 0.08), brass), 0.34, 1.5, 0.05, body); at(mesh(box(0.06, 0.06, 0.08), brass), -0.34, 1.5, 0.05, body);
  }
  // legs: hip pivots with a knee
  const legs = [[0.19, 0.74], [-0.19, 0.74], [0.19, -0.72], [-0.19, -0.72]].map(([x, z], i) => {
    const hip = at(new THREE.Group(), x, 1.1, z, body);
    at(mesh(rbox(0.2, 0.52, 0.24, 0.05), coat), 0, -0.24, 0, hip);
    const knee = at(new THREE.Group(), 0, -0.5, 0, hip);
    at(mesh(rbox(0.15, 0.5, 0.16, 0.04), coat), 0, -0.25, 0, knee);
    at(mesh(cyl(0.11, 0.13, 0.12, 8), sm('#d8cfc0', 0.9)), 0, -0.49, 0.0, knee);          // feathering above the hoof
    at(mesh(box(0.18, 0.08, 0.2), hoof), 0, -0.56, 0.01, knee);
    return { hip, knee, front: i < 2 };
  });
  // neck and head
  const neck = at(new THREE.Group(), 0, 1.55, 0.86, body); neck.rotation.x = 0.6;
  at(mesh(rbox(0.36, 0.86, 0.5, 0.1), coat), 0, 0.38, 0.02, neck);
  at(mesh(box(0.1, 0.8, 0.16), dark), 0, 0.42, -0.24, neck);                         // mane
  const head = at(new THREE.Group(), 0, 0.82, 0.04, neck); head.rotation.x = 0.75;
  at(mesh(rbox(0.3, 0.32, 0.62, 0.08), coat), 0, 0, 0.2, head);
  at(mesh(rbox(0.24, 0.24, 0.24, 0.06), coat), 0, -0.04, 0.5, head);
  at(mesh(box(0.08, 0.02, 0.4), blaze), 0, 0.165, 0.28, head);
  for (const s of [-1, 1]) { at(mesh(box(0.07, 0.16, 0.05), coat), s * 0.09, 0.22, -0.04, head); at(mesh(box(0.025, 0.05, 0.07), eye), s * 0.155, 0.06, 0.16, head); }
  at(mesh(box(0.32, 0.05, 0.05), leather), 0, -0.02, 0.44, head);                      // bridle noseband
  at(mesh(box(0.32, 0.05, 0.05), leather), 0, 0.12, 0.08, head);
  if (o.ride) for (const s of [-1, 1]) { const r = at(mesh(box(0.018, 0.03, 0.95), leather), s * 0.17, 0.02, -0.02, head); r.rotation.x = 0.55; r.position.set(s * 0.165, -0.24, 0.02); }
  // tail
  const tail = at(new THREE.Group(), 0, 1.5, -0.9, body); tail.rotation.x = -0.35;
  at(mesh(box(0.12, 0.7, 0.12), dark), 0, -0.32, -0.04, tail);
  root.userData = { body, legs, neck, head, tail };
  return root;
}
// pose: walk phase (radians), head bob, a rear/struggle amount (0..1) and a tail swish
export function horsePose(H, { phase = 0, k = 0, struggle = 0, t = 0 } = {}) {
  const U = H.userData;
  U.legs.forEach((l, i) => { const ph = phase + [0, Math.PI, Math.PI * 0.5, Math.PI * 1.5][i];
    l.hip.rotation.x = Math.sin(ph) * 0.35 * k + (l.front ? -0.5 * struggle * (0.6 + 0.4 * Math.sin(t * 7 + i)) : 0.15 * struggle);
    l.knee.rotation.x = l.front ? Math.max(0, -Math.cos(ph)) * 0.6 * k + 0.9 * struggle * (0.5 + 0.5 * Math.sin(t * 7 + i)) : -Math.max(0, Math.cos(ph)) * 0.4 * k; });
  U.body.rotation.x = -0.22 * struggle * (0.6 + 0.4 * Math.sin(t * 3.5)); U.body.position.y = 0.04 * k * Math.abs(Math.sin(phase));
  U.neck.rotation.x = 0.6 + 0.06 * Math.sin(phase * 2) * k - 0.5 * struggle * (0.5 + 0.5 * Math.sin(t * 3.5 + 1));
  U.head.rotation.x = 0.75 + 0.25 * struggle * Math.sin(t * 5);
  U.tail.rotation.z = Math.sin(t * 2.3) * 0.25 + struggle * Math.sin(t * 9) * 0.3;
}
// a flat dray wagon with barrels: bed 3.4 x 1.5 m, four spoked wheels, shafts forward (+z)
export function makeWagon(o = {}) {
  const g = new THREE.Group(), wood = sm(o.wood || '#6a4a2e', 0.85), dk = sm('#3a2a1c', 0.85), iron = sm('#26221e', 0.5, { metal: 0.5 });
  at(mesh(box(1.5, 0.1, 3.4), wood), 0, 1.0, 0, g);
  for (const s of [-1, 1]) at(mesh(box(0.06, 0.3, 3.4), dk), s * 0.75, 1.18, 0, g);
  at(mesh(box(1.5, 0.3, 0.06), dk), 0, 1.18, -1.7, g);
  at(mesh(box(1.2, 0.5, 0.4), dk), 0, 1.3, 1.45, g);                                   // driver's box
  const wheels = [];
  for (const [z, r] of [[1.05, 0.42], [-1.1, 0.6]]) for (const s of [-1, 1]) {
    const w = at(new THREE.Group(), s * 0.86, r, z, g); w.rotation.z = Math.PI / 2;
    at(mesh(new THREE.TorusGeometry(r - 0.04, 0.045, 6, 18), iron), 0, 0, 0, w).rotation.x = Math.PI / 2;
    at(mesh(cyl(0.09, 0.09, 0.16, 8), dk), 0, 0, 0, w);
    for (let k = 0; k < 6; k++) { const sp = at(mesh(box(0.04, (r - 0.06) * 2, 0.04), wood), 0, 0, 0, w); sp.rotation.y = 0; sp.rotation.x = k * Math.PI / 6; }
    wheels.push(w); }
  for (const s of [-1, 1]) { const sh = at(mesh(box(0.06, 0.06, 2.2), wood), s * 0.42, 1.0, 2.7, g); sh.rotation.x = 0.12; }
  if (o.barrels !== false) { const bm = sm('#7a5434', 0.85), hoop = sm('#2a2622', 0.5, { metal: 0.5 });
    for (const [x, z] of [[-0.38, -1.1], [0.38, -1.1], [-0.38, -0.3], [0.38, -0.3], [0, 0.5]]) { const b = at(new THREE.Group(), x, 1.05, z, g);
      at(mesh(cyl(0.3, 0.3, 0.82, 12), bm), 0, 0.41, 0, b); for (const y of [0.12, 0.7]) at(mesh(cyl(0.31, 0.31, 0.05, 12), hoop), 0, y, 0, b); } }
  g.userData = { wheels };
  return g;
}
