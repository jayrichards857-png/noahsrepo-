// "The night the Berlin Wall opened" — low-poly 3D YouTube Short (41.6 s).
// Every frame is a pure function of time t, so frames can be rendered in any order.
import {
  THREE, clamp, lerp, range, ease, easeOut, easeInOut, pop, rng, V, lerpV, mat, mesh, box, rbox, cyl, sph, ico, at, shade,
  skyDome, sunLight, makePerson, rest, idle, blink, talk, walk, wave, createRenderer, capHTML, fmt, mergeGeometries,
} from './engine.js';

const FPS = 30;
export const DURATION = 41.6;
const params = new URLSearchParams(location.search);
const { renderer, scene, camera, composer, sets, newSet, camSet } = createRenderer({ ao: params.get('ao') !== '0', fov: 40 });
document.getElementById('stage').prepend(renderer.domElement);

// ---------- shared bits ----------
const UNIFORM = '#787b68', UNIFORM_P = '#6a6d5c';
const PEOPLE = {
  me: () => makePerson({ jacket: '#4b6a93', seed: 51 }), // the narrator: afro, denim jacket over the black tee
  mom: () => makePerson({ skin: '#8a5636', hair: 'bun', hairColor: '#151515', shirt: '#d9c7a8', jacket: '#7b2f3b', pants: '#3a3a46', seed: 52 }),
  sis: () => { const p = makePerson({ skin: '#94603e', hair: 'puffs', hairColor: '#151515', shirt: '#f0e6d2', jacket: '#e3a33a', pants: '#5a4a7a', shoes: '#c84a3a', seed: 53 }); p.root.scale.setScalar(0.58); p.neck.scale.setScalar(1.32); return p; },
  friend: () => makePerson({ skin: '#ecc7a8', hair: 'curly', hairColor: '#5c3a22', mustache: true, jacket: '#3f5f4a', seed: 54, pupil: '#4a3020' }),
  guard: seed => makePerson({ skin: seed % 2 ? '#e7c2a2' : '#d9ad8a', hair: 'short', hairColor: '#3b2a1e', shirt: UNIFORM, pants: UNIFORM_P, shoes: '#151515', cap: UNIFORM, seed }),
};
function stars(n, r, seed) {
  const R = rng(seed), p = [];
  for (let i = 0; i < n; i++) { const th = R() * 6.283, y = 0.12 + R() * 0.88, rr = Math.sqrt(1 - y * y); p.push(Math.cos(th) * rr * r, y * r, Math.sin(th) * rr * r); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3));
  return new THREE.Points(g, new THREE.PointsMaterial({ color: '#ffffff', size: 2, sizeAttenuation: false, transparent: true, opacity: 0.75, fog: false }));
}
function glow(color, r) { const m = new THREE.Mesh(sph(r, 10, 8), new THREE.MeshBasicMaterial({ color })); m.userData.noAO = true; return m; }
// Building facade with a grid of windows, some lit.
function windowTex(seed, cols, rows, lit, { wall = '#3a3a40', on = ['#ffd58a', '#ffe9b8', '#ffc56b'], off = '#1c2028' } = {}) {
  const R = rng(seed), c = document.createElement('canvas'); c.width = cols * 16; c.height = rows * 20;
  const g = c.getContext('2d'); g.fillStyle = wall; g.fillRect(0, 0, c.width, c.height);
  for (let y = 0; y < rows; y++) for (let x = 0; x < cols; x++) { g.fillStyle = R() < lit ? on[Math.floor(R() * on.length)] : off; g.fillRect(x * 16 + 4, y * 20 + 5, 8, 11); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}
function facade(w, h, d, seed, lit, opts = {}) {
  const tex = windowTex(seed, Math.max(2, Math.round(w * 1.6)), Math.max(2, Math.round(h * 1.1)), lit, opts);
  const m = new THREE.MeshStandardMaterial({ color: opts.tint || '#ffffff', map: tex, emissive: '#ffffff', emissiveMap: tex, emissiveIntensity: opts.glow ?? 0.55, roughness: 0.9 });
  return mesh(box(w, h, d), m);
}
function stripeTex(a, b, n) {
  const c = document.createElement('canvas'); c.width = 256; c.height = 16; const g = c.getContext('2d');
  for (let i = 0; i < n; i++) { g.fillStyle = i % 2 ? b : a; g.fillRect((i * 256) / n, 0, 256 / n + 1, 16); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}
// The Berlin Wall's "Grenzmauer 75": 3.6 m L-shaped concrete panels with a round pipe on top (1 m ≈ 1.17 units here).
function wallRun(parent, x0, x1, z, { foot = 1, color = '#cbc7bd' } = {}) {
  const g = new THREE.Group(); parent.add(g);
  const cm = mat(color, { rough: 0.95 });
  for (let x = x0; x < x1 - 0.1; x += 1.4) {
    at(mesh(box(1.37, 4.2, 0.22), cm), x + 0.7, 2.1, z, g);
    at(mesh(box(1.37, 0.16, 1.1), cm), x + 0.7, 0.08, z + 0.6 * foot, g);
  }
  const pipe = at(mesh(cyl(0.24, 0.24, x1 - x0, 12), mat(shade(color, 0.03), { rough: 0.9 })), (x0 + x1) / 2, 4.42, z, g); pipe.rotation.z = Math.PI / 2;
  return g;
}
function trabant(color) { // the little East German two-stroke car
  const g = new THREE.Group(), body = mat(color, { rough: 0.45 }), dark = mat('#1d2630', { rough: 0.2 });
  at(mesh(rbox(4.1, 0.78, 1.75, 0.2), body), 0, 0.64, 0, g);
  at(mesh(rbox(2.15, 0.58, 1.6, 0.12), dark), -0.25, 1.28, 0, g);
  at(mesh(rbox(2.05, 0.12, 1.62, 0.05), mat(shade(color, 0.08), { rough: 0.45 })), -0.25, 1.6, 0, g);
  for (const [x, z] of [[1.35, 0.8], [1.35, -0.8], [-1.35, 0.8], [-1.35, -0.8]]) { const w = at(mesh(cyl(0.33, 0.33, 0.22, 12), mat('#1a1a1a')), x, 0.33, z, g); w.rotation.x = Math.PI / 2; }
  for (const z of [-0.6, 0.6]) { at(glow('#fff4cf', 0.11), 2.06, 0.72, z, g); at(glow('#ff3b30', 0.07), -2.06, 0.72, z, g); }
  at(mesh(box(0.06, 0.16, 1.4), mat('#c9c9c9', { metal: 0.6, rough: 0.3 })), 2.07, 0.45, 0, g);
  g.rotation.y = Math.PI / 2; // nose points to -z
  return g;
}

// ---------- instanced crowds ----------
const CG = (() => {
  const legs = mergeGeometries([cyl(0.075, 0.07, 0.82, 7).translate(-0.095, 0.41, 0), cyl(0.075, 0.07, 0.82, 7).translate(0.095, 0.41, 0)]);
  const coatBody = () => cyl(0.2, 0.25, 0.8, 8).scale(1, 1, 0.75).translate(0, 1.2, 0);
  const armDown = s => cyl(0.065, 0.06, 0.68, 6).rotateZ(s * 0.12).translate(s * 0.27, 1.2, 0);
  const armUp = s => cyl(0.065, 0.06, 0.7, 6).translate(0, 0.35, 0).rotateZ(-s * 0.45).translate(s * 0.24, 1.5, 0);
  return {
    legs, coatDown: mergeGeometries([coatBody(), armDown(-1), armDown(1)]), coatUp: mergeGeometries([coatBody(), armUp(-1), armUp(1)]),
    head: ico(0.23, 1).translate(0, 1.84, 0), hair: new THREE.SphereGeometry(0.242, 10, 6, 0, Math.PI * 2, 0, 1.35).rotateX(-0.3).translate(0, 1.87, -0.01),
  };
})();
const COATS = ['#4b5d7a', '#7a3b3b', '#6b6b5a', '#3f4a3a', '#8a7a5a', '#2f3a4f', '#9a6a3a', '#5a4a6a', '#b0a58a', '#3a3a3a', '#6a7f99', '#8c4f2e', '#a3a6a8'];
const SKINS = ['#f1c9a5', '#e6bc98', '#d9a77f', '#c68863', '#a86a42', '#7d4a2d'];
const HAIRS = ['#1b1b1b', '#3b2416', '#6b4423', '#a36a3a', '#d9b26a', '#8a8a8a'];
function makeCrowd(parent, N, seed, up = 0.3) {
  const R = rng(seed);
  const mk = (g, color = '#ffffff') => { const m = new THREE.InstancedMesh(g, new THREE.MeshStandardMaterial({ color, roughness: 0.85, flatShading: true }), N); m.castShadow = true; m.receiveShadow = true; m.instanceMatrix.setUsage(THREE.DynamicDrawUsage); parent.add(m); return m; };
  const C = { N, legs: mk(CG.legs, '#2b2e36'), coatD: mk(CG.coatDown), coatU: mk(CG.coatUp), head: mk(CG.head), hair: mk(CG.hair), p: [] };
  const col = new THREE.Color();
  for (let i = 0; i < N; i++) {
    const p = { up: R() < up, sc: 0.9 + R() * 0.16, ph: R() * 6.283, r: R(), r2: R(), r3: R(), x: 0, y: 0, z: 0, rot: 0, vis: 1, bob: 0 };
    col.set(COATS[Math.floor(R() * COATS.length)]); C.coatD.setColorAt(i, col); C.coatU.setColorAt(i, col);
    col.set(SKINS[Math.floor(R() * SKINS.length)]); C.head.setColorAt(i, col);
    col.set(HAIRS[Math.floor(R() * HAIRS.length)]); C.hair.setColorAt(i, col);
    C.p.push(p);
  }
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), hide = new THREE.Matrix4().makeScale(1e-5, 1e-5, 1e-5);
  C.update = () => {
    C.p.forEach((p, i) => {
      if (p.vis <= 0.001) { for (const m of [C.legs, C.coatD, C.coatU, C.head, C.hair]) m.setMatrixAt(i, hide); return; }
      e.set(0, p.rot, 0); q.setFromEuler(e); const s = p.sc * p.vis;
      m4.compose(V(p.x, p.y + p.bob, p.z), q, V(s, s, s));
      C.legs.setMatrixAt(i, m4); C.head.setMatrixAt(i, m4); C.hair.setMatrixAt(i, m4);
      (p.up ? C.coatU : C.coatD).setMatrixAt(i, m4); (p.up ? C.coatD : C.coatU).setMatrixAt(i, hide);
    });
    for (const m of [C.legs, C.coatD, C.coatU, C.head, C.hair]) m.instanceMatrix.needsUpdate = true;
  };
  return C;
}

// ---------- poses ----------
function sitPose(P) { for (const l of P.legs) { l.hip.rotation.x = -Math.PI / 2; l.knee.rotation.x = Math.PI / 2; } }
function hug(P, k, t = 0) { // wrap both arms around someone in front
  for (const a of P.arms) {
    const hi = a.s > 0 ? 1 : 0; // one arm over the shoulder, one round the waist
    a.sh.rotation.x = lerp(0, hi ? -1.55 : -1.0, k); a.sh.rotation.z = a.s * lerp(0.1, hi ? 0.5 : 0.42, k);
    a.elbow.rotation.z = -a.s * 1.55 * k; a.elbow.rotation.x = lerp(-0.12, -0.1, k); a.wrist.rotation.y = lerp(a.s * 1.4, a.s * 0.4, k);
  }
  P.body.rotation.y = Math.sin(t * 2.2) * 0.06 * k; // gentle rocking
}
function armsUp(P, k, t = 0, wobble = 1) {
  for (const a of P.arms) {
    a.sh.rotation.z = a.s * lerp(0.1, 2.75 + Math.sin(t * 6 + a.s) * 0.12 * wobble, k);
    a.elbow.rotation.z = a.s * 0.25 * k; a.wrist.rotation.y = lerp(a.s * 1.4, 0, k);
  }
}
function handsOnHead(P, k) {
  for (const a of P.arms) { a.sh.rotation.z = a.s * lerp(0.1, 2.35, k); a.sh.rotation.x = lerp(0, -0.35, k); a.elbow.rotation.z = a.s * 1.75 * k; a.wrist.rotation.y = lerp(a.s * 1.4, a.s * 0.2, k); }
}

// ================= SET 1: THE WALL AT NIGHT =================
const wallSet = newSet('wall');
const WL = {};
{
  const g = wallSet;
  g.add(skyDome('#070d22', '#22304f', 150)); g.add(stars(600, 140, 5));
  g.add(new THREE.HemisphereLight('#8fa6d9', '#2a2a30', 0.5));
  const moon = sunLight('#a9bcff', 0.85, V(-10, 16, 8), 16); g.add(moon, moon.target);
  // East street and sidewalk
  at(mesh(box(70, 0.1, 16), mat('#3b3d43', { rough: 0.95 })), 0, -0.05, 9, g);
  at(mesh(box(70, 0.14, 1.4), mat('#6a6862')), 0, -0.03, 1.6, g);
  // inner signal fence (see-through mesh) at z = 1.0
  const fc = document.createElement('canvas'); fc.width = 32; fc.height = 32; const fg = fc.getContext('2d');
  fg.strokeStyle = '#c9ced4'; fg.lineWidth = 2; fg.beginPath(); fg.moveTo(0, 0); fg.lineTo(32, 32); fg.moveTo(32, 0); fg.lineTo(0, 32); fg.stroke();
  const ft = new THREE.CanvasTexture(fc); ft.wrapS = ft.wrapT = THREE.RepeatWrapping; ft.repeat.set(140, 7);
  const fenceM = new THREE.MeshStandardMaterial({ map: ft, alphaMap: ft, alphaTest: 0.35, transparent: false, metalness: 0.5, roughness: 0.5, side: THREE.DoubleSide });
  at(mesh(new THREE.PlaneGeometry(70, 2.4), fenceM, { cast: false }), 0, 1.25, 1.0, g);
  for (let x = -34; x <= 34; x += 2.5) at(mesh(cyl(0.05, 0.05, 2.7, 6), mat('#5f6366', { metal: 0.5, rough: 0.5 })), x, 1.35, 1.0, g);
  for (const y of [2.45, 0.1]) { const w = at(mesh(cyl(0.025, 0.025, 70, 4), mat('#8a8f94', { metal: 0.6 })), 0, y, 1.0, g); w.rotation.z = Math.PI / 2; }
  // death strip: raked sand, patrol road, lamps, anti-vehicle "hedgehogs"
  at(mesh(box(70, 0.06, 8.2), mat('#bdb092', { rough: 1 })), 0, -0.02, -3.2, g);
  at(mesh(box(70, 0.08, 2.4), mat('#8e8c86')), 0, 0.0, -2.0, g);
  WL.lampHeads = [];
  for (const x of [-15, -5, 5, 15]) {
    at(mesh(cyl(0.09, 0.12, 6.6, 6), mat('#6b6e70', { metal: 0.4 })), x, 3.3, -0.4, g);
    at(mesh(box(0.14, 0.12, 1.4), mat('#6b6e70')), x, 6.55, -1.0, g);
    at(mesh(box(0.5, 0.2, 0.7), mat('#ffe2a8', { emissive: '#ffcf8a', ei: 2.0 })), x, 6.45, -1.6, g);
  }
  for (const x of [-5, 5]) { const l = new THREE.PointLight('#ffb766', 40, 22, 1.5); l.position.set(x, 6.2, -1.6); g.add(l); }
  const hedgeM = mat('#4a4c50', { metal: 0.5, rough: 0.5 });
  for (let x = -16; x <= 16; x += 2.6) {
    const h = at(new THREE.Group(), x + (x % 3) * 0.2, 0.5, -5.6, g);
    at(mesh(box(0.12, 1.4, 0.12), hedgeM), 0, 0, 0, h).rotation.z = 0.8;
    at(mesh(box(0.12, 1.4, 0.12), hedgeM), 0, 0, 0, h).rotation.z = -0.8;
    at(mesh(box(0.12, 1.4, 0.12), hedgeM), 0, 0, 0, h).rotation.x = Math.PI / 2;
  }
  // watchtower (BT-9: square, ~9 m, copper-tinted windows) with a sweeping searchlight
  const tw = at(new THREE.Group(), 6.2, 0, -3.4, g);
  const conc = mat('#b9b4a8', { rough: 0.95 });
  at(mesh(box(2.3, 9.4, 2.3), conc), 0, 4.7, 0, tw);
  at(mesh(box(3.0, 1.9, 3.0), conc), 0, 10.35, 0, tw);
  const winM = mat('#6b4528', { rough: 0.2, emissive: '#b5733a', ei: 0.55 });
  for (const [x, z, w, d] of [[0, 1.51, 2.5, 0.04], [0, -1.51, 2.5, 0.04], [1.51, 0, 0.04, 2.5], [-1.51, 0, 0.04, 2.5]]) at(mesh(box(w, 0.85, d), winM), x, 10.45, z, tw);
  at(mesh(box(3.3, 0.2, 3.3), mat('#8f8b82')), 0, 11.4, 0, tw);
  for (const [x, z] of [[1.55, 1.55], [-1.55, 1.55], [1.55, -1.55], [-1.55, -1.55]]) at(mesh(cyl(0.035, 0.035, 0.7, 4), mat('#5a5a5a')), x, 11.85, z, tw);
  WL.lamp = at(new THREE.Group(), 0, 11.75, 0.6, tw);
  at(mesh(cyl(0.28, 0.22, 0.5, 12), mat('#3a3d40', { metal: 0.5, rough: 0.4 })), 0, 0, 0, WL.lamp).rotation.x = Math.PI / 2;
  at(glow('#f4f8ff', 0.2), 0, 0, 0.26, WL.lamp);
  WL.spot = new THREE.SpotLight('#eaf2ff', 400, 45, 0.16, 0.5, 1.3); WL.spot.castShadow = false;
  WL.spot.position.set(6.2, 11.75, -2.8); g.add(WL.spot); g.add(WL.spot.target);
  const beamGeo = new THREE.ConeGeometry(1, 1, 24, 1, true); beamGeo.translate(0, -0.5, 0); beamGeo.rotateX(-Math.PI / 2);
  WL.beam = new THREE.Mesh(beamGeo, new THREE.MeshBasicMaterial({ color: '#dbe6ff', transparent: true, opacity: 0.09, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide }));
  WL.beam.userData.noAO = true; g.add(WL.beam);
  WL.pool = new THREE.Mesh(new THREE.CircleGeometry(1, 24), new THREE.MeshBasicMaterial({ color: '#cfdcff', transparent: true, opacity: 0.22, blending: THREE.AdditiveBlending, depthWrite: false }));
  WL.pool.rotation.x = -Math.PI / 2; WL.pool.userData.noAO = true; g.add(WL.pool);
  // the main wall, plain on the East side, with the foot pointing into the strip
  wallRun(g, -35, 35, -7.5, { foot: 1 });
  // West Berlin: street, viewing platform, lit buildings and neon
  at(mesh(box(70, 0.1, 40), mat('#4b4e55', { rough: 0.95 })), 0, -0.05, -28, g);
  const deck = at(new THREE.Group(), -1.1, 0, -10.1, g);
  const wood = mat('#8a6a48', { rough: 0.85 });
  at(mesh(box(4.6, 0.25, 2.6), wood), 0, 4.6, 0, deck);
  for (const [x, z] of [[-2.1, -1.1], [2.1, -1.1], [-2.1, 1.1], [2.1, 1.1]]) at(mesh(box(0.2, 4.6, 0.2), wood), x, 2.3, z, deck);
  at(mesh(box(4.6, 0.08, 0.08), wood), 0, 5.55, 1.25, deck);
  for (let x = -2.2; x <= 2.21; x += 0.55) at(mesh(box(0.06, 0.9, 0.06), wood), x, 5.1, 1.25, deck);
  const stair = at(mesh(box(1.0, 0.15, 6.8), wood), 3.0, 2.3, -2.9, deck); stair.rotation.x = -0.75;
  at(mesh(box(0.9, 0.7, 0.7), mat('#7a5a3a')), 0.15, 5.08, -0.2, deck); // crate for the little one
  const westCols = ['#3a3540', '#40363a', '#353b45'];
  let k = 0;
  for (let x = -30; x < 30; x += 7.5) {
    const h = 8 + ((k * 37) % 9);
    at(facade(6.8, h, 6, 100 + k, 0.55, { wall: westCols[k % 3], glow: 0.7 }), x + 3.4, h / 2, -26 - (k % 2) * 3, g);
    k++;
  }
  for (const [x, y, c, w] of [[-9, 6.5, '#ff4fa0', 3.2], [4, 8.2, '#41e0ff', 2.6], [13, 5.6, '#ffd23f', 2.2], [-20, 7.5, '#7cff6b', 2.4]]) {
    const n = at(mesh(rbox(w, 0.5, 0.15, 0.08), new THREE.MeshBasicMaterial({ color: c }), { cast: false }), x, y, -22.6, g); n.userData.noAO = true;
  }
  const wl = new THREE.PointLight('#ffb070', 30, 30, 1.2); wl.position.set(-1, 6, -14); g.add(wl);
  // East apartment blocks behind the narrator (seen when the camera looks back)
  for (let x = -30, i = 0; x < 30; x += 12, i++) at(facade(11, 14, 6, 200 + i, 0.25, { wall: '#5a574f', glow: 0.45 }), x + 6, 7, 18, g);
  // people
  WL.me = PEOPLE.me(); g.add(WL.me.root);
  WL.mom = PEOPLE.mom(); at(WL.mom.root, -2.0, 4.725, -10.4, g);
  WL.sis = PEOPLE.sis(); at(WL.sis.root, -0.95, 5.43, -10.3, g);
  WL.friend = PEOPLE.friend(); at(WL.friend.root, 0.25, 4.725, -10.5, g);
  WL.guard = PEOPLE.guard(61); g.add(WL.guard.root);
}

// ================= SET 2: BERLIN FROM ABOVE (city model) =================
const citySet = newSet('city');
const CT = {};
{
  const g = citySet;
  CT.dome = skyDome('#7fb6e6', '#dfeaf2', 150); g.add(CT.dome);
  CT.stars = stars(500, 140, 9); g.add(CT.stars);
  CT.hemi = new THREE.HemisphereLight('#eef6ff', '#6b6458', 1.0); g.add(CT.hemi);
  CT.sun = sunLight('#fff1d8', 2.2, V(14, 26, 12), 17); g.add(CT.sun, CT.sun.target);
  at(mesh(cyl(14.6, 14.2, 1.0, 56), mat('#4a4744', { rough: 0.9 })), 0, -0.5, 0, g);
  CT.ground = at(mesh(cyl(14.4, 14.4, 0.06, 56), mat('#9d9789', { rough: 1 })), 0, 0.0, 0, g);
  // West Berlin outline: an enclave completely surrounded by the wall
  const cx = -4.4, cz = -0.4, loop = [];
  for (let i = 0; i < 160; i++) {
    const th = (i / 160) * Math.PI * 2, r = 7.0 * (1 + 0.09 * Math.sin(3 * th + 0.5) + 0.05 * Math.cos(5 * th));
    loop.push(new THREE.Vector2(cx + Math.cos(th) * r * 0.8, cz + Math.sin(th) * r * 1.08));
  }
  const inWest = (x, z) => { let c = false; for (let i = 0, j = loop.length - 1; i < loop.length; j = i++) { const a = loop[i], b = loop[j]; if ((a.y > z) !== (b.y > z) && x < ((b.x - a.x) * (z - a.y)) / (b.y - a.y) + a.x) c = !c; } return c; };
  const distLoop = (x, z) => Math.min(...loop.map(p => Math.hypot(p.x - x, p.y - z)));
  const ws = new THREE.Shape(loop.map(p => new THREE.Vector2(p.x, -p.y)));
  const wg = new THREE.ShapeGeometry(ws); wg.rotateX(-Math.PI / 2);
  at(mesh(wg, mat('#8f9584', { rough: 1 })), 0, 0.035, 0, g);
  // the Spree
  const river = new THREE.CatmullRomCurve3([V(14, 0, -4.5), V(8, 0, -2.6), V(3.5, 0, -3.6), V(0, 0, -1.4), V(-4, 0, -2.6), V(-8, 0, -0.6), V(-14, 0, 1.2)]);
  const rpts = river.getSpacedPoints(90);
  const riverM = mat('#4f86b8', { rough: 0.25, flat: false });
  for (let i = 0; i < rpts.length - 1; i++) { const a = rpts[i], b = rpts[i + 1]; const s = at(mesh(box(a.distanceTo(b) + 0.05, 0.04, 0.85), riverM, { cast: false }), (a.x + b.x) / 2, 0.05, (a.z + b.z) / 2, g); s.rotation.y = -Math.atan2(b.z - a.z, b.x - a.x); }
  const nearRiver = (x, z) => rpts.some(p => Math.hypot(p.x - x, p.z - z) < 0.75);
  // Tiergarten park (West, by the wall)
  const park = V(-0.9, 0, 1.4);
  for (let i = 0; i < 26; i++) { const a = i * 2.4, r = 0.3 + (i % 5) * 0.3; at(mesh(ico(0.28, 0), mat(i % 2 ? '#4c8a46' : '#5a9a4e')), park.x + Math.cos(a) * r * 1.4, 0.3, park.z + Math.sin(a) * r, g); }
  // buildings (instanced): West in warmer pastels, East in grey-beige prefab tones
  const R = rng(17), blds = [];
  for (let x = -13.6; x <= 13.6; x += 0.62) for (let z = -13.6; z <= 13.6; z += 0.62) {
    const jx = x + (R() - 0.5) * 0.1, jz = z + (R() - 0.5) * 0.1;
    if (Math.hypot(jx, jz) > 13.7 || nearRiver(jx, jz) || Math.hypot(jx - park.x, (jz - park.z) * 1.4) < 1.9 || distLoop(jx, jz) < 0.6) continue;
    if (R() < 0.12) continue; // streets / squares
    const west = inWest(jx, jz), centre = Math.max(0, 1 - Math.hypot(jx - 2.5, jz + 1) / 9);
    blds.push({ x: jx, z: jz, west, h: 0.22 + R() * 0.55 + centre * 0.9 * R(), w: 0.42 + R() * 0.1, d: west ? 0.42 + R() * 0.1 : (R() < 0.4 ? 0.9 : 0.46), rot: R() < 0.5 ? 0 : Math.PI / 2, r: R() });
  }
  const bg = box(1, 1, 1); bg.translate(0, 0.5, 0);
  CT.blds = new THREE.InstancedMesh(bg, new THREE.MeshStandardMaterial({ roughness: 0.9, flatShading: true }), blds.length);
  CT.blds.castShadow = true; CT.blds.receiveShadow = true; g.add(CT.blds);
  const wc = ['#d9c2a3', '#c9a27e', '#e0d3b8', '#b8c4c9', '#d3a58f', '#c2b59b'], ec = ['#c9c4b8', '#b9b5aa', '#d8d2c4', '#a9a69e', '#c4bba8'];
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), col = new THREE.Color();
  blds.forEach((b, i) => {
    q.setFromEuler(new THREE.Euler(0, b.rot, 0)); m4.compose(V(b.x, 0.03, b.z), q, V(b.w, b.h, b.d)); CT.blds.setMatrixAt(i, m4);
    col.set(b.west ? wc[Math.floor(b.r * wc.length)] : ec[Math.floor(b.r * ec.length)]); CT.blds.setColorAt(i, col);
  });
  CT.bldList = blds;
  { // night version of every building: dark block with lit windows (unlit material so it glows)
    const c = document.createElement('canvas'); c.width = 64; c.height = 64; const x2 = c.getContext('2d');
    x2.fillStyle = '#23252d'; x2.fillRect(0, 0, 64, 64);
    for (let yy = 0; yy < 4; yy++) for (let xx = 0; xx < 3; xx++) { x2.fillStyle = (xx + yy * 2) % 5 === 1 ? '#3a3326' : '#ffcf73'; x2.fillRect(6 + xx * 20, 6 + yy * 15, 11, 8); }
    const tx = new THREE.CanvasTexture(c); tx.colorSpace = THREE.SRGBColorSpace;
    const side = new THREE.MeshBasicMaterial({ map: tx }), roof = new THREE.MeshBasicMaterial({ color: '#2a2d36' });
    const ng = box(1, 1, 1); ng.translate(0, 0.5, 0);
    CT.night = new THREE.InstancedMesh(ng, [side, side, roof, roof, side, side], blds.length);
    CT.night.instanceMatrix.setUsage(THREE.DynamicDrawUsage); CT.night.userData.noAO = true; g.add(CT.night);
    const nc = new THREE.Color(); blds.forEach((bd, i) => { nc.set(bd.west ? '#f4f4ff' : '#ffc890'); CT.night.setColorAt(i, nc); });
  }
  // night lights on the rooftops
  CT.lights = new THREE.InstancedMesh(box(0.14, 0.06, 0.14), new THREE.MeshBasicMaterial({ color: '#ffd27a' }), blds.length);
  CT.lights.userData.noAO = true; CT.lights.instanceMatrix.setUsage(THREE.DynamicDrawUsage); g.add(CT.lights);
  // TV tower at Alexanderplatz (finished 1969)
  CT.tower = at(new THREE.Group(), 3.4, 0, -1.6, g);
  const steel = mat('#cfd4da', { metal: 0.45, rough: 0.35 });
  at(mesh(cyl(0.08, 0.17, 4.6, 10), mat('#d8d6d0')), 0, 2.3, 0, CT.tower);
  at(mesh(ico(0.4, 2), steel), 0, 3.75, 0, CT.tower);
  at(mesh(cyl(0.035, 0.05, 0.9, 6), mat('#e2e2e2')), 0, 4.5, 0, CT.tower);
  at(mesh(cyl(0.03, 0.035, 0.6, 6), mat('#d23b30')), 0, 5.2, 0, CT.tower);
  // the wall around West Berlin, plus the pale death strip on the East side of it
  CT.wall = [];
  const wallM = CT.wallM = new THREE.MeshStandardMaterial({ color: '#f4f1ea', roughness: 0.9, flatShading: true, emissive: '#fff3dc', emissiveIntensity: 0 }), stripM = CT.stripM = new THREE.MeshStandardMaterial({ color: '#e3dac2', roughness: 1, flatShading: true, emissive: '#ffae55', emissiveIntensity: 0 });
  const total = loop.length;
  for (let i = 0; i < total; i++) {
    const a = loop[i], b = loop[(i + 1) % total], ang = -Math.atan2(b.y - a.y, b.x - a.x);
    const nx = (b.y - a.y), nz = -(b.x - a.x), nl = Math.hypot(nx, nz) || 1; // outward normal (loop is counter-clockwise)
    const seg = at(mesh(box(a.distanceTo(b) + 0.05, 0.62, 0.15), wallM), (a.x + b.x) / 2, 0.31, (a.y + b.y) / 2, g); seg.rotation.y = ang;
    const st = at(mesh(box(a.distanceTo(b) + 0.05, 0.02, 0.42), stripM, { cast: false }), (a.x + b.x) / 2 + (nx / nl) * 0.3, 0.045, (a.y + b.y) / 2 + (nz / nl) * 0.3, g); st.rotation.y = ang;
    CT.wall.push({ seg, st, u: i / total });
  }
  CT.westLabel = V(-4.6, 1.2, 0.2); CT.eastLabel = V(3.1, 1.2, -6.6);
}

// ================= SET 3: EAST BERLIN APARTMENT (Nov 9, 18:53) =================
const flatSet = newSet('flat');
const FL = {};
{
  const g = flatSet;
  g.add(new THREE.HemisphereLight('#ffe9cc', '#3a2c20', 0.45));
  const lampL = new THREE.PointLight('#ffb766', 6, 6, 1.6); lampL.position.set(1.3, 1.6, 2.0); g.add(lampL);
  FL.tvLight = new THREE.PointLight('#9fc3ff', 6, 6, 1.4); FL.tvLight.position.set(0, 1.0, -1.4); g.add(FL.tvLight);
  // 70s wallpaper
  const wc = document.createElement('canvas'); wc.width = 128; wc.height = 128; const w2 = wc.getContext('2d');
  w2.fillStyle = '#d6c49a'; w2.fillRect(0, 0, 128, 128);
  for (const [x, y, c] of [[32, 32, '#b5793d'], [96, 96, '#b5793d'], [96, 32, '#8a9a5b'], [32, 96, '#8a9a5b']]) { w2.fillStyle = c; w2.beginPath(); w2.arc(x, y, 22, 0, 7); w2.fill(); w2.fillStyle = '#d6c49a'; w2.beginPath(); w2.arc(x, y, 12, 0, 7); w2.fill(); w2.fillStyle = c; w2.beginPath(); w2.arc(x, y, 6, 0, 7); w2.fill(); }
  const wt = new THREE.CanvasTexture(wc); wt.colorSpace = THREE.SRGBColorSpace; wt.wrapS = wt.wrapT = THREE.RepeatWrapping; wt.repeat.set(16, 7);
  const wallM = new THREE.MeshStandardMaterial({ map: wt, roughness: 0.95 });
  at(mesh(box(7, 3.2, 0.1), wallM), 0, 1.6, -2.65, g);
  at(mesh(box(7, 3.2, 0.1), wallM), 0, 1.6, 3.65, g);
  at(mesh(box(0.1, 3.2, 6.4), wallM), -3.3, 1.6, 0.5, g);
  at(mesh(box(0.1, 3.2, 6.4), wallM), 3.3, 1.6, 0.5, g);
  for (let i = 0; i < 14; i++) at(mesh(box(0.5, 0.1, 6.4), mat(i % 2 ? '#7a5638' : '#85603f', { rough: 0.7 })), -3.25 + i * 0.5, -0.05, 0.5, g);
  const rug = at(mesh(box(2.6, 0.02, 1.8), mat('#8c3b2e', { rough: 1 })), 0, 0.01, 0.2, g);
  // TV on a sideboard
  at(mesh(box(2.0, 0.62, 0.55), mat('#6b4a2e', { rough: 0.6 })), 0, 0.31, -2.3, g);
  for (const x of [-0.5, 0.5]) at(mesh(box(0.9, 0.5, 0.02), mat('#5a3d25')), x, 0.31, -2.02, g);
  const tv = at(new THREE.Group(), 0, 0.62, -2.25, g);
  at(mesh(rbox(1.0, 0.78, 0.62, 0.05), mat('#3d3026', { rough: 0.5 })), 0, 0.39, 0, tv);
  at(mesh(rbox(0.72, 0.56, 0.04, 0.06), mat('#1c1c1c', { rough: 0.3 })), -0.1, 0.42, 0.31, tv);
  const tvc = tvCanvas(); FL.tvTex = new THREE.CanvasTexture(tvc); FL.tvTex.colorSpace = THREE.SRGBColorSpace;
  FL.screen = new THREE.MeshBasicMaterial({ map: FL.tvTex });
  const scr = at(mesh(new THREE.PlaneGeometry(0.64, 0.48), FL.screen, { cast: false }), -0.1, 0.42, 0.335, tv); scr.userData.noAO = true;
  for (const y of [0.55, 0.42, 0.29]) at(mesh(cyl(0.03, 0.03, 0.03, 10), mat('#b8b8b8', { metal: 0.6 })), 0.37, y, 0.32, tv).rotation.x = Math.PI / 2;
  for (const s of [-1, 1]) { const a = at(mesh(cyl(0.008, 0.008, 0.7, 4), mat('#9a9a9a', { metal: 0.7 })), 0.12 * s, 1.05, -0.1, tv); a.rotation.z = -0.5 * s; }
  // armchair facing the TV, side table with lamp, shelf, clock at 18:53
  const chair = at(new THREE.Group(), 0, 0, 1.55, g), cm = mat('#b5652d', { rough: 0.95 });
  at(mesh(rbox(1.05, 0.4, 0.95, 0.08), cm), 0, 0.2, 0, chair);
  at(mesh(rbox(1.05, 1.0, 0.24, 0.08), cm), 0, 0.7, 0.45, chair);
  for (const s of [-1, 1]) at(mesh(rbox(0.2, 0.3, 0.95, 0.06), cm), 0.55 * s, 0.52, 0, chair);
  at(mesh(box(0.5, 0.6, 0.5), mat('#6b4a2e')), 1.25, 0.3, 1.9, g);
  at(mesh(cyl(0.05, 0.08, 0.35, 8), mat('#d9b44a', { metal: 0.5 })), 1.25, 0.78, 1.9, g);
  at(mesh(cyl(0.14, 0.24, 0.28, 10), mat('#f2e2c2', { emissive: '#ffcf8a', ei: 0.9 })), 1.25, 1.06, 1.9, g);
  at(mesh(box(1.4, 0.05, 0.28), mat('#6b4a2e')), -1.8, 1.75, -2.45, g);
  const bc = ['#7a3b3b', '#3f5a7a', '#c9a24a', '#4c6a4a'];
  for (let i = 0; i < 9; i++) at(mesh(box(0.1, 0.26 + (i % 3) * 0.04, 0.2), mat(bc[i % 4])), -2.35 + i * 0.12, 1.9, -2.45, g);
  const clock = at(new THREE.Group(), 1.6, 2.15, -2.58, g);
  at(mesh(cyl(0.22, 0.22, 0.04, 20), mat('#2d2d2d')), 0, 0, 0, clock).rotation.x = Math.PI / 2;
  at(mesh(cyl(0.19, 0.19, 0.045, 20), mat('#f4efe2')), 0, 0, 0.004, clock).rotation.x = Math.PI / 2;
  const hh = at(new THREE.Group(), 0, 0, 0.03, clock), mm = at(new THREE.Group(), 0, 0, 0.035, clock);
  at(mesh(box(0.02, 0.09, 0.006), mat('#111')), 0, 0.04, 0, hh); at(mesh(box(0.013, 0.14, 0.006), mat('#111')), 0, 0.065, 0, mm);
  hh.rotation.z = -((6 + 53 / 60) / 12) * Math.PI * 2; mm.rotation.z = -(53 / 60) * Math.PI * 2;
  // window to the night street behind the armchair
  const win = at(new THREE.Group(), -0.9, 1.7, 3.58, g);
  at(mesh(box(1.5, 1.3, 0.06), mat('#efe9dc')), 0, 0, 0, win);
  at(mesh(new THREE.PlaneGeometry(1.38, 1.18), new THREE.MeshBasicMaterial({ map: windowTex(77, 8, 6, 0.35, { wall: '#141c30', off: '#0d1322' }) }), { cast: false }), 0, 0, -0.035, win).rotation.y = Math.PI;
  for (const s of [-1, 1]) at(mesh(box(0.42, 1.6, 0.05), mat('#a3542e', { rough: 1 })), 0.92 * s, -0.05, -0.08, win);
  FL.me = PEOPLE.me(); g.add(FL.me.root);
}
function tvCanvas() { // a generic 1989 press conference on East German TV (no real likenesses)
  const c = document.createElement('canvas'); c.width = 320; c.height = 240; const g = c.getContext('2d');
  for (let x = 0; x < 320; x += 16) { g.fillStyle = (x / 16) % 2 ? '#435b70' : '#3a5165'; g.fillRect(x, 0, 16, 150); }
  g.fillStyle = '#6b4a2e'; g.fillRect(0, 150, 320, 90); g.fillStyle = '#e8e2d0'; g.fillRect(0, 150, 320, 7);
  for (const [x, tone] of [[52, '#c9a38a'], [122, '#d5ad92'], [198, '#c79f86'], [268, '#d1a98d']]) {
    g.fillStyle = '#2b2f36'; g.beginPath(); g.ellipse(x, 152, 34, 46, 0, Math.PI, 2 * Math.PI); g.fill();
    g.fillStyle = tone; g.beginPath(); g.ellipse(x, 88, 15, 19, 0, 0, 7); g.fill();
    g.fillStyle = '#9a8a7a'; g.beginPath(); g.ellipse(x, 74, 15, 8, 0, Math.PI, 2 * Math.PI); g.fill();
    g.fillStyle = '#f2f2f2'; g.fillRect(x - 5, 108, 10, 24); g.fillStyle = '#6a2b2b'; g.fillRect(x - 2, 110, 4, 20);
    g.fillStyle = '#111'; g.fillRect(x - 15, 126, 3, 26); g.fillRect(x + 11, 124, 3, 28);
    g.beginPath(); g.arc(x - 13.5, 125, 4.5, 0, 7); g.arc(x + 12.5, 123, 4.5, 0, 7); g.fill();
  }
  g.fillStyle = '#f5f5f0'; g.fillRect(96, 160, 40, 10); g.fillRect(178, 162, 36, 9);
  g.fillStyle = 'rgba(0,0,0,0.2)'; for (let y = 0; y < 240; y += 3) g.fillRect(0, y, 320, 1);
  const gr = g.createRadialGradient(160, 120, 70, 160, 120, 210); gr.addColorStop(0, 'rgba(0,0,0,0)'); gr.addColorStop(1, 'rgba(0,0,0,0.6)'); g.fillStyle = gr; g.fillRect(0, 0, 320, 240);
  return c;
}

// ================= SET 4: THE CHECKPOINT (night of Nov 9) =================
const cpSet = newSet('cp');
const CP = {};
{
  const g = cpSet;
  g.add(skyDome('#070d22', '#1f2c4a', 160)); g.add(stars(500, 150, 11));
  g.add(new THREE.HemisphereLight('#9fb2dd', '#2a2a30', 0.5));
  const key = sunLight('#e8f0ff', 1.3, V(6, 16, -4), 18); g.add(key, key.target);
  at(mesh(box(14, 0.1, 160), mat('#3a3c41', { rough: 0.95 })), 0, -0.05, 10, g);
  for (const s of [-1, 1]) at(mesh(box(6, 0.16, 160), mat('#6c6a64')), s * 10, -0.02, 10, g);
  for (let z = -40; z < 70; z += 4) at(mesh(box(0.15, 0.02, 2), mat('#d9d6cc'), { cast: false }), 0.9, 0.01, z, g);
  // East Berlin apartment blocks lining the street
  for (let z = 8, i = 0; z < 80; z += 14, i++) for (const s of [-1, 1]) at(facade(7, 16, 12, 300 + i * 2 + (s > 0), 0.3, { wall: '#56534b', glow: 0.5 }), s * 16.5, 8, z, g);
  // West side buildings beyond the checkpoint
  for (let z = -18, i = 0; z > -70; z -= 14, i++) for (const s of [-1, 1]) at(facade(7, 12, 12, 400 + i * 2 + (s > 0), 0.6, { wall: '#3d3a42', glow: 0.7 }), s * 16.5, 6, z, g);
  // the wall runs across, with the checkpoint lanes cut through it
  wallRun(g, -40, -4.6, -1.4, { foot: 1 }); wallRun(g, 4.6, 40, -1.4, { foot: 1 });
  const conc = mat('#c9c5bb', { rough: 0.95 });
  for (const s of [-1, 1]) for (let z = -12; z < -1.4; z += 1.4) at(mesh(box(0.22, 3.4, 1.37), conc), s * 4.6, 1.7, z + 0.7, g);
  // control area roof, booths, floodlights
  at(mesh(box(10.5, 0.35, 6), mat('#d7d3c8')), 0, 4.6, -6.8, g);
  for (const [x, z] of [[-4.2, -4.2], [4.2, -4.2], [-4.2, -9.4], [4.2, -9.4]]) at(mesh(box(0.3, 4.4, 0.3), mat('#9a978f')), x, 2.2, z, g);
  for (const [x, z] of [[2.9, -6.2], [-2.9, -7.6]]) { at(mesh(box(1.5, 2.4, 1.5), mat('#d8d4c8')), x, 1.2, z, g); at(mesh(box(1.55, 0.7, 1.55), mat('#e8d9a8', { emissive: '#ffd58a', ei: 0.7 })), x, 1.6, z, g); }
  CP.floods = [];
  for (const [x, z] of [[-6.2, 1.8], [6.2, 1.8], [-6.2, -9.5], [6.2, -9.5]]) {
    at(mesh(cyl(0.1, 0.14, 8.6, 6), mat('#6b6e70', { metal: 0.4 })), x, 4.3, z, g);
    const h = at(mesh(box(0.9, 0.5, 0.5), mat('#f6f9ff', { emissive: '#eef4ff', ei: 2.2 })), x * 0.9, 8.5, z, g); CP.floods.push(h);
  }
  for (const [x, z] of [[-4, 0.5], [4, 0.5], [0, -8]]) { const l = new THREE.PointLight('#e8f0ff', 55, 26, 1.4); l.position.set(x, 7.5, z); g.add(l); }
  // barrier boom (red/white) and steel gate
  const st = stripeTex('#d92b2b', '#f4f4f0', 12);
  at(mesh(box(0.35, 1.3, 0.35), mat('#d92b2b')), -4.0, 0.65, 0.0, g);
  CP.boom = at(new THREE.Group(), -4.0, 1.2, 0.0, g);
  at(mesh(box(8.2, 0.16, 0.16), new THREE.MeshStandardMaterial({ map: st, roughness: 0.6 })), 4.1, 0, 0, CP.boom);
  CP.gates = [];
  const steel = mat('#5a5e62', { metal: 0.6, rough: 0.4 });
  for (const s of [-1, 1]) {
    const piv = at(new THREE.Group(), 4.3 * s, 0, -1.3, g), leaf = at(new THREE.Group(), -2.1 * s, 0, 0, piv);
    for (const y of [0.15, 2.2]) at(mesh(box(4.2, 0.1, 0.08), steel), 0, y, 0, leaf);
    for (let x = -2.05; x <= 2.06; x += 0.3) at(mesh(box(0.05, 2.1, 0.05), steel), x, 1.17, 0, leaf);
    CP.gates.push({ piv, s });
  }
  // Trabants queuing on the right lane
  const tc = ['#9fb7c9', '#e0d6bd', '#c9c9c4', '#7fa08a', '#d9b98a'];
  CP.cars = [7, 12.5, 18, 23.5, 29].map((z, i) => at(trabant(tc[i]), 2.4, 0, z, g));
  // crowd
  CP.crowd = makeCrowd(g, 700, 23, 0.22);
  const R = rng(29);
  CP.crowd.p.forEach(p => {
    const d = Math.pow(R(), 0.8);
    p.x0 = -4.0 + R() * 5.2; p.z0 = 2.6 + d * 34;
    p.speed = 1.6 + R() * 0.9;
    p.rx = (R() - 0.5) * 13; p.rz = -4 - R() * 22; p.rrot = R() * 6.283;
  });
  // guards, narrator, family, strangers hugging
  CP.g1 = PEOPLE.guard(71); at(CP.g1.root, -2.7, 0, -0.75, g);
  CP.g2 = PEOPLE.guard(72); at(CP.g2.root, 3.3, 0, -2.4, g);
  CP.me = PEOPLE.me(); g.add(CP.me.root);
  CP.mom = PEOPLE.mom(); g.add(CP.mom.root);
  CP.sis = PEOPLE.sis(); g.add(CP.sis.root);
  CP.pairs = [];
  const pc = [['#7a3b3b', '#3f4a3a'], ['#6a7f99', '#b0a58a'], ['#8c4f2e', '#4b5d7a']];
  for (let i = 0; i < 3; i++) {
    const a = makePerson({ skin: SKINS[i], hair: i % 2 ? 'short' : 'curly', hairColor: HAIRS[i + 1], jacket: pc[i][0], seed: 80 + i });
    const b = makePerson({ skin: SKINS[i + 2], hair: 'short', hairColor: HAIRS[i], jacket: pc[i][1], seed: 90 + i });
    g.add(a.root, b.root); CP.pairs.push([a, b]);
  }
}

// ================= SET 5: BRANDENBURG GATE (night of Nov 9–10) =================
const gateSet = newSet('gate');
const GT = {};
{
  const g = gateSet;
  g.add(skyDome('#060b1d', '#1d2944', 200)); g.add(stars(700, 190, 13));
  g.add(new THREE.HemisphereLight('#9fb2dd', '#2a2a30', 0.55));
  const key = sunLight('#e6eeff', 1.9, V(7, 15, 16), 20); g.add(key, key.target);
  at(mesh(box(140, 0.1, 110), mat('#4f5156', { rough: 0.95 })), 0, -0.05, -25, g);
  // Tiergarten trees on the West side
  const R = rng(31);
  for (let i = 0; i < 46; i++) {
    const s = R() < 0.5 ? -1 : 1, x = s * (17 + R() * 22), z = 8 - R() * 50, sz = 1.6 + R() * 1.4;
    const t = at(new THREE.Group(), x, 0, z, g);
    at(mesh(cyl(0.18 * sz, 0.25 * sz, 2.2 * sz, 6), mat('#3d2c20')), 0, 1.1 * sz, 0, t);
    at(mesh(ico(1.4 * sz, 0), mat(i % 2 ? '#24402a' : '#2c4a30')), 0, 2.9 * sz, 0, t);
  }
  // the thick, flat-topped wall that curved in front of the gate
  GT.wallTop = 3.2;
  const pm = mat('#d6d2c9', { rough: 0.95 }), pmTop = mat('#e2ded5', { rough: 0.9 });
  for (let th = -0.52; th <= 0.52; th += 2.0 / 32) {
    const x = Math.sin(th) * 32, z = -40 + Math.cos(th) * 32;
    const seg = at(mesh(box(2.0, 3.2, 2.1), pm), x, 1.6, z - 0.3, g); seg.rotation.y = th;
    const top = at(mesh(box(2.02, 0.08, 2.15), pmTop), x, 3.22, z - 0.3, g); top.rotation.y = th;
  }
  // Brandenburg Gate (12 Doric columns, five passages, Quadriga facing east), floodlit
  const gate = at(new THREE.Group(), 0, 0, -40, g);
  const sand = mat('#dccca6', { rough: 0.85 });
  at(mesh(box(50, 0.6, 15), sand), 0, 0.3, 0, gate);
  for (const x of [-17.3, -10.8, -4.3, 4.3, 10.8, 17.3]) {
    for (const z of [5.4, -5.4]) {
      at(mesh(box(2.5, 0.5, 2.5), sand), x, 0.85, z, gate);
      at(mesh(cyl(0.98, 1.08, 17.0, 16), sand), x, 9.6, z, gate);
      at(mesh(box(2.6, 0.55, 2.6), sand), x, 18.35, z, gate);
    }
    at(mesh(box(1.6, 17.5, 9.0), sand), x, 9.35, 0, gate);
  }
  at(mesh(box(38.5, 3.2, 14.2), sand), 0, 20.2, 0, gate);
  for (let x = -18; x <= 18; x += 1.5) at(mesh(box(0.5, 1.5, 0.2), mat('#d9cdb1')), x, 20.3, 7.15, gate);
  at(mesh(box(26, 3.6, 12), sand), 0, 23.6, 0, gate);
  at(mesh(box(28, 0.5, 12.6), sand), 0, 25.6, 0, gate);
  for (const s of [-1, 1]) { at(mesh(box(11, 11, 14), sand), s * 30, 5.8, 0, gate); at(mesh(box(11.6, 0.8, 14.6), sand), s * 30, 11.6, 0, gate); }
  const cu = mat('#5f8f7a', { rough: 0.5, metal: 0.3 });
  const quad = at(new THREE.Group(), 0, 25.85, -0.5, gate);
  at(mesh(box(8, 1.0, 5.5), sand), 0, 0.5, 0, quad);
  for (const x of [-2.7, -0.9, 0.9, 2.7]) {
    const h = at(new THREE.Group(), x, 1.0, -0.6, quad);
    at(mesh(rbox(0.9, 1.2, 2.7, 0.25), cu), 0, 1.75, 0, h);
    const nk = at(mesh(rbox(0.55, 1.5, 0.6, 0.2), cu), 0, 2.75, -1.25, h); nk.rotation.x = -0.45;
    for (const [lx, lz] of [[-0.25, -1], [0.25, -1], [-0.25, 1], [0.25, 1]]) at(mesh(cyl(0.12, 0.1, 1.2, 6), cu), lx, 0.6, lz, h);
  }
  at(mesh(rbox(2.4, 1.4, 1.4, 0.2), cu), 0, 1.9, 1.2, quad);
  at(mesh(cyl(0.35, 0.55, 2.2, 8), cu), 0, 3.7, 1.3, quad);
  at(mesh(ico(0.38, 1), cu), 0, 5.0, 1.3, quad);
  for (const s of [-1, 1]) { const wg = at(mesh(box(0.15, 1.6, 0.9), cu), 0.55 * s, 4.4, 1.6, quad); wg.rotation.z = 0.45 * s; }
  at(mesh(cyl(0.06, 0.06, 4.4, 6), cu), 0.85, 4.6, 0.9, quad);
  at(mesh(new THREE.TorusGeometry(0.45, 0.08, 6, 14), cu), 0.85, 6.9, 0.9, quad);
  for (const [x, c] of [[-14, '#ffc477'], [14, '#ffc477'], [0, '#ffd9a6']]) { const l = new THREE.PointLight(c, 120, 70, 1.2); l.position.set(x, 3, -24); g.add(l); }
  // crowds: on top of the wall and in front of it
  GT.top = makeCrowd(g, 70, 41, 0.6);
  GT.top.p.forEach((p, i) => { const th = -0.48 + (i / 69) * 0.96 + (p.r - 0.5) * 0.008; p.th = th; p.x = Math.sin(th) * 32 + (p.r2 - 0.5) * 0.3; p.z = -40 + Math.cos(th) * 32 + (p.r3 - 0.5) * 0.7; p.y = GT.wallTop; p.rot = th + (p.r < 0.75 ? 0 : Math.PI) + (p.r2 - 0.5) * 0.6; if (Math.abs(p.x) < 1.6) p.vis = 0; });
  GT.plaza = makeCrowd(g, 420, 43, 0.45);
  GT.plaza.p.forEach(p => { p.x = (p.r - 0.5) * 30; p.z = -6.4 + Math.pow(p.r2, 1.3) * 15; p.rot = Math.PI + (p.r3 - 0.5) * 1.2; p.hide0 = p.z > 3 && Math.abs(p.x) < 2.5; });
  // camera flashes
  GT.flashes = [];
  for (let i = 0; i < 40; i++) { const f = glow('#ffffff', 0.12); f.visible = false; g.add(f); GT.flashes.push({ f, i, x: (R() - 0.5) * 26, y: 2 + R() * 1.5, z: -5 + R() * 11, ph: R() * 3 }); }
  GT.me = PEOPLE.me(); g.add(GT.me.root);
  GT.friend = PEOPLE.friend(); g.add(GT.friend.root);
}

// ---------- timeline ----------
const SHOTS = [
  { id: 'intro', start: 0, end: 5.1, set: 'wall' },
  { id: 'divided', start: 5.1, end: 9.42, set: 'city' },
  { id: 'separated', start: 9.42, end: 12.38, set: 'wall' },
  { id: 'difficult', start: 12.38, end: 15.1, set: 'wall' },
  { id: 'tv', start: 15.1, end: 19.06, set: 'flat' },
  { id: 'react', start: 19.06, end: 22.1, set: 'flat' },
  { id: 'rush', start: 22.1, end: 24.74, set: 'cp' },
  { id: 'gates', start: 24.74, end: 27.55, set: 'cp' },
  { id: 'reunion', start: 27.55, end: 30.08, set: 'cp' },
  { id: 'climb', start: 30.08, end: 32.34, set: 'gate' },
  { id: 'together', start: 32.34, end: 36.94, set: 'city' },
  { id: 'history', start: 36.94, end: DURATION, set: 'gate' },
];
const shotAt = t => SHOTS.find(s => t >= s.start && t < s.end) || SHOTS[SHOTS.length - 1];
let AMP = [];
const ampAt = t => AMP[Math.min(AMP.length - 1, Math.max(0, Math.round(t * FPS)))] || 0;

// ----- the wall at night -----
function updateWall(t, shot) {
  const me = WL.me; rest(me); idle(me, t); blink(me, t, 0.3);
  for (const P of [WL.mom, WL.sis, WL.friend]) { rest(P); idle(P, t + P.root.position.x); blink(P, t, P.root.position.x); P.mouth.scale.y = 0.35; }
  // family keeps waving from the platform
  wave(WL.mom, t + 0.3, 0.85); wave(WL.sis, t + 0.9, 1, -1); wave(WL.friend, t, 0.7);
  // searchlight sweeps the strip
  const sx = Math.sin(t * 0.55) * 11 - 1, sz = -3.4 + Math.sin(t * 0.9) * 1.8;
  const tgt = V(sx, 0, sz), src = WL.spot.position;
  WL.spot.target.position.copy(tgt); WL.beam.position.copy(src); WL.beam.lookAt(tgt);
  const L = src.distanceTo(tgt), rad = L * Math.tan(0.16) * 0.85; WL.beam.scale.set(rad, rad, L);
  WL.pool.position.set(sx, 0.03, sz); WL.pool.scale.setScalar(rad * 1.05);
  WL.lamp.lookAt(tgt);
  // patrol guard walks along the patrol road
  const G = WL.guard; rest(G); blink(G, t, 1.7);
  G.root.position.set(-9 + (t - 9) * 1.1, 0, -2.0); G.root.rotation.y = Math.PI / 2; walk(G, t * 6.5, 0.8); G.mouth.scale.set(0.6, 0.15, 1);

  if (shot.id === 'intro') {
    me.root.position.set(0, 0, 3.2);
    const turn = ease(range(t, 2.5, 3.3));
    me.root.rotation.y = turn * Math.PI;
    talk(me, ampAt(t) * (1 - turn));
    if (turn > 0.5) me.mouth.scale.y = 0.35;
    const k = easeInOut(range(t, 2.2, 5.1));
    camSet(lerpV(V(0.25, 1.75, 7.4), V(0.6, 6.6, 9.2), k), lerpV(V(0, 1.75, 3.2), V(-0.6, 4.6, -9), k), 40);
  } else if (shot.id === 'separated') {
    me.root.position.set(0.15, 0, 3.4); me.root.rotation.y = Math.PI;
    me.mouth.scale.y = 0.3; me.neck.rotation.x = -0.12;
    wave(me, t * 0.7, ease(range(t, 10.4, 10.9)) * 0.75);
    const k = ease(range(t, 9.42, 12.38));
    camSet(lerpV(V(0.72, 2.6, 6.7), V(0.66, 2.62, 6.1), k), V(-0.9, 3.7, -9.5), 40);
  } else {
    me.root.position.set(0, 0, 40); // off screen
    const k = ease(range(t, 12.38, 15.1));
    camSet(lerpV(V(-10.5, 1.9, -0.9), V(-8.8, 2.1, -1.0), k), lerpV(V(6.2, 5.6, -3.8), V(6.2, 6.2, -3.8), k), 42);
  }
}

// ----- the city model -----
const tmpM = new THREE.Matrix4(), tmpQ = new THREE.Quaternion();
function updateCity(t, shot) {
  const night = shot.id === 'together';
  CT.dome.material.uniforms.top.value.set(night ? '#060b1d' : '#7fb6e6');
  CT.dome.material.uniforms.bottom.value.set(night ? '#1d2944' : '#dfeaf2');
  CT.stars.visible = night;
  CT.sun.intensity = night ? 0.5 : 2.2; CT.sun.color.set(night ? '#9fb6ff' : '#fff1d8');
  CT.hemi.intensity = night ? 0.35 : 1.0;
  // the wall goes up (1961) ... and comes down (1989)
  const build = range(t, 5.35, 8.3), fall = night ? range(t, 33.0, 35.6) : 0;
  CT.wall.forEach(w => {
    const up = build >= 1 ? 1 : clamp((build - w.u) * 12);
    const down = night ? clamp((fall - Math.abs(w.u - 0.55) * 0.9) * 4) : 0;
    const h = night ? 1 - down : up;
    w.seg.visible = h > 0.01; w.seg.scale.y = Math.max(0.01, h); w.seg.position.y = 0.31 * h;
    w.st.visible = night || h > 0.01;
  });
  // TV tower rises when the counter passes 1969
  const year = 1961 + 28 * easeInOut(range(t, 5.3, 9.1));
  CT.tower.scale.y = night ? 1 : clamp((year - 1966) / 3);
  CT.tower.visible = CT.tower.scale.y > 0.01;
  // night lights: West lit; East lights up as the wall comes down
  const lightOn = night ? range(t, 33.2, 36.4) : 0;
  CT.bldList.forEach((b, i) => {
    let s = 0;
    if (night) s = 1;
    s = clamp(s);
    tmpM.compose(V(b.x, 0.03 + b.h + 0.03, b.z), tmpQ, V(s * b.w * 0.9, s, s * b.d * 0.9)); CT.lights.setMatrixAt(i, tmpM);
    const n = s > 0.5 ? 1.03 : 1e-5; tmpQ.setFromEuler(new THREE.Euler(0, b.rot, 0));
    tmpM.compose(V(b.x, 0.028, b.z), tmpQ, V(b.w * n, b.h * n + (n > 1 ? 0.004 : 0), b.d * n)); CT.night.setMatrixAt(i, tmpM); tmpQ.identity();
  });
  CT.lights.instanceMatrix.needsUpdate = true; CT.night.instanceMatrix.needsUpdate = true;
  CT.lights.visible = false; CT.night.visible = night;
  CT.wallM.emissiveIntensity = night ? 0.35 : 0;
  CT.stripM.emissiveIntensity = night ? 1.6 * lightOn : 0; // the old death strip fills with light
  if (!night) {
    const k = ease(range(t, 5.1, 9.42));
    camSet(lerpV(V(2.2, 50, 21), V(0.8, 45, 18.5), k), V(-2.2, 0, -0.8), 34);
  } else {
    const k = ease(range(t, 32.34, 36.94));
    camSet(lerpV(V(-1.5, 44, 18), V(0.8, 50, 21.5), k), V(-1.6, 0, -0.8), 34);
  }
}

// ----- the apartment -----
function updateFlat(t, shot) {
  const me = FL.me; rest(me); blink(me, t, 0.2);
  const fl = 0.85 + 0.15 * Math.sin(t * 23) * Math.sin(t * 7.3);
  FL.tvLight.intensity = 6 * fl; FL.screen.color.setScalar(0.92 + 0.08 * fl);
  const up = shot.id === 'react' ? ease(range(t, 19.25, 19.85)) : 0;
  me.root.rotation.y = Math.PI;
  if (up < 1) { // sitting in the armchair
    sitPose(me);
    for (const l of me.legs) { l.hip.rotation.x = lerp(-Math.PI / 2, 0, up); l.knee.rotation.x = lerp(Math.PI / 2, 0, up); }
  }
  me.root.position.set(0, lerp(-0.37, 0, up), lerp(1.62, 1.0, up));
  me.body.rotation.x = Math.sin(up * Math.PI) * 0.25;
  for (const a of me.arms) { a.sh.rotation.x = lerp(-0.5, 0, up); a.elbow.rotation.x = lerp(-0.6, -0.12, up); a.wrist.rotation.y = a.s * 0.9; }
  me.mouth.scale.y = 0.32;
  if (shot.id === 'react') {
    const h = ease(range(t, 19.6, 20.0)) * (1 - ease(range(t, 20.9, 21.3)));
    handsOnHead(me, h);
    armsUp(me, ease(range(t, 21.0, 21.4)), t, 1);
    me.mouth.scale.set(1, lerp(0.32, 1.1, ease(range(t, 19.4, 19.8))), 1);
    for (const b of me.brows) b.position.y = b.userData.y0 + 0.025 * ease(range(t, 19.4, 19.7));
    const k = ease(range(t, 19.06, 22.1));
    camSet(lerpV(V(0.55, 1.35, -1.6), V(0.4, 1.45, -1.25), k), lerpV(V(0, 1.15, 1.4), V(0, 1.75, 1.05), k), 40);
  } else {
    me.neck.rotation.x = 0.05;
    const k = easeInOut(range(t, 15.1, 19.06));
    const cp = lerpV(V(-0.42, 2.45, 3.3), V(-0.08, 1.1, -1.0), k); cp.y = lerp(2.45, 1.1, k * k);
    camSet(cp, lerpV(V(-0.1, 0.85, -1.9), V(-0.1, 1.04, -1.92), k), 40);
  }
}

// ----- the checkpoint -----
function updateCp(t, shot) {
  const open = range(t, 26.2, 26.9);
  CP.boom.rotation.z = ease(open) * 1.35;
  for (const gt of CP.gates) gt.piv.rotation.y = gt.s * -ease(range(t, 26.3, 27.2)) * 1.45;
  for (const f of CP.floods) f.material.emissiveIntensity = 2.2;
  // cars creep forward
  CP.cars.forEach((c, i) => { c.position.z = [7, 12.5, 18, 23.5, 29][i] - easeOut(range(t, 22, 26)) * 1.5 - Math.max(0, t - 26.6) * 1.2; });
  // guards
  for (const G of [CP.g1, CP.g2]) { rest(G); idle(G, t + 2, 0.5); blink(G, t, 0.9); G.mouth.scale.set(0.6, 0.15, 1); G.root.rotation.y = Math.PI * 0.15; }
  CP.g1.root.rotation.y = 0.9;
  { const a = CP.g1.arms[0], k = ease(range(t, 25.9, 26.3)); a.sh.rotation.x = -0.7 * k; a.sh.rotation.z = a.s * lerp(0.1, 1.2, ease(open)); a.wrist.rotation.y = 0; }
  // narrator and family
  const me = CP.me, mom = CP.mom, sis = CP.sis; rest(me); rest(mom); rest(sis); blink(me, t, 0.3); blink(mom, t, 1.1); blink(sis, t, 2.1);
  mom.root.visible = sis.root.visible = shot.id === 'reunion';
  for (const [a, b] of CP.pairs) a.root.visible = b.root.visible = shot.id === 'reunion';
  if (shot.id === 'rush') {
    const z = lerp(9.5, 3.4, range(t, 22.1, 24.74));
    me.root.position.set(-0.7, 0, z); me.root.rotation.y = Math.PI; walk(me, t * 8.5, 0.9); me.mouth.scale.y = 0.6;
    const k = ease(range(t, 22.1, 24.74));
    camSet(lerpV(V(4.2, 8.6, 27), V(3.2, 7.0, 20.5), k), V(-0.6, 1.0, -1.0), 40);
  } else if (shot.id === 'gates') {
    const go = Math.max(0, t - 26.55);
    me.root.position.set(-0.8, 0, 0.75 - go * 1.6); me.root.rotation.y = Math.PI;
    if (go > 0) walk(me, t * 8.5, clamp(go * 3)); else idle(me, t);
    me.mouth.scale.y = lerp(0.35, 1.0, ease(range(t, 26.3, 26.6)));
    for (const b of me.brows) b.position.y = b.userData.y0 + 0.02 * ease(range(t, 26.2, 26.5));
    armsUp(me, ease(range(t, 26.6, 27.0)), t, 1);
    const k = ease(range(t, 24.74, 27.55));
    camSet(lerpV(V(-1.6, 2.5, -9.0), V(-1.4, 2.4, -8.0), k), lerpV(V(-0.6, 1.5, 0.8), V(-0.7, 1.5, 0.0), k), 40);
  } else { // reunion: hug on the West side
    me.root.position.set(0.32, 0, -8.62); me.root.rotation.y = Math.PI;
    mom.root.position.set(0.02, 0, -8.98); mom.root.rotation.y = 0;
    sis.root.position.set(0.78, 0, -8.42); sis.root.rotation.y = -Math.PI / 2 - 0.35;
    const k = ease(range(t, 27.6, 28.1));
    hug(me, k, t); hug(mom, k, t + 0.5); hug(sis, ease(range(t, 27.9, 28.4)) * 0.8, t);
    me.mouth.scale.y = 0.9; mom.mouth.scale.y = 0.8; sis.mouth.scale.y = 0.9;
    for (const e of me.eyes) e.scale.y = 0.35; // eyes closed in a happy squeeze
    me.neck.rotation.z = -0.18; mom.neck.rotation.z = -0.18; me.neck.rotation.y = 0.25; mom.neck.rotation.y = 0.25; sis.neck.rotation.x = -0.3;
    const spots = [[-1.6, -6.2, 0.4], [-3.6, -5.4, -0.3], [-2.3, -3.8, 0.9]];
    CP.pairs.forEach(([a, b], i) => {
      rest(a); rest(b); const [x, z, r] = spots[i];
      a.root.position.set(x + Math.sin(r) * 0.25, 0, z + Math.cos(r) * 0.25); a.root.rotation.y = r + Math.PI;
      b.root.position.set(x - Math.sin(r) * 0.25, 0, z - Math.cos(r) * 0.25); b.root.rotation.y = r;
      const kk = ease(range(t, 27.6 + i * 0.25, 28.2 + i * 0.25)); hug(a, kk, t + i); hug(b, kk, t + i + 0.4); a.mouth.scale.y = 0.8; b.mouth.scale.y = 0.8;
    });
    const kc = ease(range(t, 27.55, 30.08));
    camSet(lerpV(V(3.0, 2.1, -12.2), V(2.65, 2.05, -11.6), kc), V(0.2, 1.45, -8.75), 40);
  }
  // crowd
  const C = CP.crowd;
  C.p.forEach(p => {
    if (shot.id === 'reunion') { // milling around on the West side
      p.x = p.rx; p.z = p.rz; p.rot = p.rrot + Math.sin(t * 0.8 + p.ph) * 0.3; p.bob = Math.abs(Math.sin(t * 2 + p.ph)) * 0.02; p.y = 0;
      const cx = camera.position.x, cz = camera.position.z, dx = 0.2 - cx, dz = -8.75 - cz, L2 = dx * dx + dz * dz;
      const u = clamp(((p.x - cx) * dx + (p.z - cz) * dz) / L2), lineD = Math.hypot(p.x - cx - u * dx, p.z - cz - u * dz);
      p.vis = lineD < 1.1 || Math.hypot(p.x - 0.3, p.z + 8.8) < 1.8 || Math.hypot(p.x + 1.6, p.z + 6.2) < 0.9 || Math.hypot(p.x + 3.6, p.z + 5.4) < 0.9 || Math.hypot(p.x + 2.3, p.z + 3.8) < 0.9 ? 0 : 1;
      return;
    }
    p.vis = 1;
    const zt = 0.95 + (p.z0 - 2.6) * 0.42;
    let z = lerp(p.z0, zt, easeOut(range(t, 21.6, 26.2)));
    z -= Math.max(0, t - 26.5) * p.speed * ease(range(t, 26.5, 27.0)) * 1.3;
    p.x = p.x0; p.z = z; p.rot = Math.PI; p.y = 0;
    if (Math.hypot(p.x - CP.me.root.position.x, p.z - CP.me.root.position.z) < 0.62) p.vis = 0;
    const moving = t < 26.0 || t > 26.5;
    p.bob = moving ? Math.abs(Math.sin(t * 9 + p.ph)) * 0.05 : 0;
  });
  C.update();
}

// ----- the Brandenburg Gate -----
function updateGate(t, shot) {
  const me = GT.me, fr = GT.friend; rest(me); rest(fr); blink(me, t, 0.4); blink(fr, t, 1.3);
  const top = GT.wallTop;
  GT.top.p.forEach(p => { p.bob = p.up ? Math.abs(Math.sin(t * 4 + p.ph)) * 0.06 : 0; });
  GT.top.update();
  GT.plaza.p.forEach(p => { p.bob = Math.abs(Math.sin(t * (p.up ? 4.5 : 2) + p.ph)) * (p.up ? 0.07 : 0.02); p.y = 0; p.vis = p.hide0 ? 0 : 1; if (shot.id === 'climb' && p.z > -6.2 && Math.abs(p.x) < 4.5) p.vis = 0; });
  GT.plaza.update();
  GT.flashes.forEach(fl => { const k = (t * 1.7 + fl.ph * 3.1) % 4.3; fl.f.visible = k < 0.07; fl.f.position.set(fl.x, fl.y, fl.z); });
  fr.root.position.set(-0.85, top, -7.7); fr.root.rotation.y = 0.15;
  if (shot.id === 'climb') {
    const c = ease(range(t, 30.2, 31.3));
    me.root.position.set(0.25, lerp(0.0, top, c), lerp(-6.75, -7.75, c));
    me.root.rotation.y = lerp(Math.PI, 0.0, ease(range(t, 31.15, 31.6)));
    if (c < 1) { for (const a of me.arms) { a.sh.rotation.z = a.s * 2.9; a.sh.rotation.x = -0.25; a.wrist.rotation.y = 0; } me.legs[0].hip.rotation.x = -0.9 * Math.sin(c * Math.PI); me.legs[0].knee.rotation.x = 1.2 * Math.sin(c * Math.PI); }
    else armsUp(me, ease(range(t, 31.35, 31.7)), t, 1);
    me.mouth.scale.y = 1.0;
    // friend reaches down and pulls him up
    const pull = 1 - ease(range(t, 31.0, 31.4));
    const a = fr.arms[1]; a.sh.rotation.x = lerp(0, -1.1, pull); a.sh.rotation.z = a.s * 0.2; a.wrist.rotation.y = 0; fr.body.rotation.x = 0.35 * pull;
    if (pull < 0.5) armsUp(fr, ease(range(t, 31.4, 31.8)), t + 0.5, 1);
    fr.mouth.scale.y = 0.9;
    const k = ease(range(t, 30.08, 32.34));
    camSet(lerpV(V(2.0, 1.7, 0.2), V(1.6, 2.6, -0.6), k), lerpV(V(-0.2, 3.0, -7.6), V(-0.2, 4.4, -7.8), k), 42);
  } else {
    me.root.position.set(0.25, top, -7.75); me.root.rotation.y = 0.05;
    armsUp(me, 1, t, 1); talk(me, ampAt(t)); me.mouth.scale.y = Math.max(me.mouth.scale.y, 0.75);
    armsUp(fr, 1, t + 0.5, 1); fr.mouth.scale.y = 0.9;
    const k = easeInOut(range(t, 36.94, 41.4));
    camSet(lerpV(V(0.6, 5.0, -3.4), V(0.0, 16, 36), k), lerpV(V(0.1, 5.0, -7.8), V(0, 10, -30), k), 42);
  }
}

// ---------- overlays ----------
const $ = id => document.getElementById(id);
const el = { topSmall: $('topSmall'), topBig: $('topBig'), stat: $('stat'), statLabel: $('statLabel'), statValue: $('statValue'), statDesc: $('statDesc'),
  statRule: $('statRule').firstElementChild, title: $('title'), caption: $('caption'), flash: $('flash'), labWest: $('labWest'), labEast: $('labEast'), endcard: $('endcard') };
const CAPS = [
  [5.2, 6.44, 'For *28 years*,'], [6.44, 7.62, 'the *Berlin Wall* divided'], [7.62, 9.42, 'East and West Berlin.'],
  [9.5, 10.75, '*Families* were separated,'], [10.75, 12.38, "friends couldn't visit each other,"], [12.38, 13.5, 'and crossing the wall'], [13.5, 15.1, 'was extremely *difficult.*'],
  [15.24, 16.32, 'But on *November 9th,*'], [16.32, 17.7, '*1989,*'], [17.7, 19.05, 'everything *changed.*'],
  [19.1, 20.18, 'East Germany announced'], [20.18, 22.1, 'that people could *cross the border.*'],
  [22.4, 23.05, '*Thousands* of people'], [23.05, 24.75, 'rushed toward the checkpoints.'],
  [24.78, 25.62, 'And eventually,'], [25.62, 27.55, 'the guards *opened the gates.*'],
  [27.62, 28.98, 'Strangers *hugged,*'], [28.98, 30.14, 'families *reunited,*'], [30.14, 32.3, 'and people began *climbing the wall.*'],
  [32.38, 34.74, 'After *28 years* of separation,'], [34.74, 36.92, 'Berlin was finally *coming together* again.'],
  [37.32, 38.3, 'It became one of'], [38.3, 39.56, 'the most *unforgettable* moments'], [39.56, 40.75, 'in modern history.'],
];
let lastCap = null;
const project = v => { camera.updateMatrixWorld(); const p = v.clone().project(camera); return [(p.x * 0.5 + 0.5) * 1080, (-p.y * 0.5 + 0.5) * 1920]; };
function updateOverlay(t, shot) {
  const tk = range(t, 0.15, 0.6) * (1 - range(t, 4.6, 5.05));
  el.title.style.opacity = tk; el.title.style.transform = `translateY(${(1 - ease(range(t, 0.15, 0.8))) * 24}px)`;
  const c = CAPS.find(c => t >= c[0] && t < c[1]);
  if (c !== lastCap) { el.caption.innerHTML = c ? capHTML(c[2]) : ''; lastCap = c; }
  if (c) { const k = ease(range(t, c[0], c[0] + 0.14)); el.caption.style.opacity = k; el.caption.style.transform = `translateY(${(1 - k) * 16}px)`; }
  const id = shot.id;
  let top = '', big = '', label = 'DAYS DIVIDED', value = '10,314', desc = 'since August 13, 1961', bar = 1;
  if (id === 'intro' || id === 'separated' || id === 'difficult') { top = 'EAST BERLIN'; big = '1989'; }
  else if (id === 'divided') {
    const k = easeInOut(range(t, 5.3, 9.1));
    top = 'BERLIN'; big = String(Math.floor(1961 + 28 * k)); value = fmt(10314 * k); bar = k;
  } else if (id === 'tv' || id === 'react') {
    top = 'THURSDAY · NOV 9, 1989'; big = id === 'tv' ? '18:53' : '18:57';
    label = 'THE BORDER'; value = 'Closed'; desc = 'for 10,315 days'; bar = 0.03;
  } else if (id === 'rush' || id === 'gates') {
    top = id === 'rush' ? 'THURSDAY · NOV 9, 1989' : 'BORNHOLMER STRASSE';
    big = id === 'rush' ? hhmm(22 * 60 + 52 + (t - 22.1) * 1.5) : '23:30';
    const open = t >= 26.5;
    label = 'THE BORDER'; value = open ? '<span class="red">Open</span>' : 'Closed'; desc = open ? 'after 10,315 days' : 'for 10,315 days'; bar = open ? 1 : 0.03;
  } else if (id === 'reunion') {
    top = 'THURSDAY · NOV 9, 1989'; big = '23:41'; label = 'THE BORDER'; value = '<span class="red">Open</span>'; desc = 'after 10,315 days';
  } else if (id === 'together') {
    top = 'BERLIN'; big = '1989'; label = 'DIVIDED FOR'; value = '28 years'; desc = 'August 1961 – November 1989'; bar = 1;
  } else {
    top = 'BRANDENBURG GATE'; big = 'NOV 10, 1989'; label = 'THE BORDER'; value = '<span class="red">Open</span>'; desc = 'after 10,315 days';
  }
  el.topSmall.textContent = top; el.topBig.textContent = big;
  el.statLabel.textContent = label; el.statValue.innerHTML = value; el.statDesc.textContent = desc;
  el.statRule.style.width = (clamp(bar) * 100).toFixed(1) + '%';
  el.stat.style.opacity = id === 'intro' ? range(t, 0.3, 0.8) : 1;
  // map labels in the city shots
  const showLab = shot.set === 'city' ? range(t, shot.start + 0.4, shot.start + 0.9) * (id === 'together' ? 1 - range(t, 34.2, 35.0) : 1) : 0;
  for (const [e, v] of [[el.labWest, CT.westLabel], [el.labEast, CT.eastLabel]]) {
    e.style.opacity = showLab;
    if (showLab > 0) { const [x, y] = project(v); e.style.left = x + 'px'; e.style.top = y + 'px'; }
  }
  // end card once the narration is over
  const ek = range(t, 40.7, 41.1);
  el.endcard.style.opacity = ek; el.stat.style.opacity = id === 'intro' ? el.stat.style.opacity : 1 - ek; document.getElementById('top').style.opacity = 1 - ek; el.caption.style.opacity = t > 40.75 ? 0 : el.caption.style.opacity;
  el.flash.style.opacity = range(t, DURATION - 0.3, DURATION - 0.02) * 0.9;
}
const hhmm = mins => { mins = ((Math.floor(mins) % 1440) + 1440) % 1440; return String(Math.floor(mins / 60)).padStart(2, '0') + ':' + String(mins % 60).padStart(2, '0'); };

// ---------- frame ----------
const FOGS = { wall: new THREE.Fog('#141c33', 30, 90), cp: new THREE.Fog('#141c33', 35, 110), gate: new THREE.Fog('#111a30', 45, 120), city: null, flat: null };
function renderFrame(t) {
  const shot = shotAt(t);
  for (const [name, g] of Object.entries(sets)) g.visible = name === shot.set;
  scene.fog = FOGS[shot.set] || null;
  if (shot.set === 'wall') updateWall(t, shot);
  if (shot.set === 'city') updateCity(t, shot);
  if (shot.set === 'flat') updateFlat(t, shot);
  if (shot.set === 'cp') updateCp(t, shot);
  if (shot.set === 'gate') updateGate(t, shot);
  updateOverlay(t, shot);
  composer.render();
}
window.renderFrame = renderFrame;
window.DURATION = DURATION; window.FPS = FPS;
(async () => {
  AMP = await (await fetch('amp.json')).json();
  await document.fonts.load('600 68px Cormorant'); await document.fonts.load('italic 600 68px Cormorant');
  await document.fonts.load('500 80px Cormorant'); await document.fonts.load('italic 500 40px Cormorant');
  await document.fonts.load('700 50px Inter'); await document.fonts.load('600 24px Inter');
  await document.fonts.ready;
  renderFrame(0);
  window.ready = true;
})();
