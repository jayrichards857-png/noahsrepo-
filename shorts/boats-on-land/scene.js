// "Why can't boats drive on land?" — low-poly comedy Short (55.2 s). Every frame is a pure function of time t.
import {
  THREE, clamp, lerp, range, ease, easeOut, easeInOut, rng, V, lerpV, mat, mesh, box, rbox, cyl, sph, ico, at, shade,
  skyDome, sunLight, makePerson, rest, blink, talk, walk, createRenderer,
} from './engine.js';

const FPS = 30, DURATION = 55.2, FREEZE = 54.0;
const q = new URLSearchParams(location.search);
const { renderer, scene, camera, composer, camSet } = createRenderer({ ao: q.get('ao') !== '0', fov: 38 });
document.getElementById('stage').prepend(renderer.domElement);
renderer.toneMappingExposure = 1.12;

// ================= THE NEIGHBORHOOD =================
const world = new THREE.Group(); scene.add(world);
world.add(skyDome('#3f8fe0', '#ffe2b8', 200));
scene.fog = new THREE.Fog('#f3dcc0', 45, 150);
world.add(new THREE.HemisphereLight('#cfe6ff', '#8a7a55', 0.9));
const sun = sunLight('#ffe0b0', 2.9, V(-28, 16, 6), 30, 4096); world.add(sun, sun.target);
const R = rng(7);
// ground layers
at(mesh(box(200, 0.1, 9), mat('#3d4047', { rough: 0.95 })), 0, -0.05, 0, world);                       // road
for (let x = -60; x < 60; x += 4) at(mesh(box(2, 0.02, 0.18), mat('#f2c94c'), { cast: false }), x, 0.01, 0, world); // centre dashes
for (const s of [-1, 1]) {
  at(mesh(box(200, 0.2, 0.3), mat('#bdb7aa')), 0, 0.05, s * 4.6, world);                               // curb
  at(mesh(box(200, 0.14, 2.4), mat('#d6d0c3', { rough: 0.95 })), 0, -0.07, s * 5.9, world);              // sidewalk
  for (let x = -60; x < 60; x += 1.6) at(mesh(box(0.04, 0.01, 2.4), mat('#b9b3a6'), { cast: false }), x, 0.005, s * 5.9, world);
}
at(mesh(box(200, 0.1, 60), mat('#79b94e', { rough: 1 })), 0, -0.06, 37.1, world);                      // south lawns
at(mesh(box(200, 0.1, 60), mat('#79b94e', { rough: 1 })), 0, -0.06, -37.1, world);                     // north lawns
// houses: pastel boxes with gable roofs, porches, windows
function house(x, z, face, w, d, color, roof) {
  const g = at(new THREE.Group(), x, 0, z, world); g.rotation.y = face;
  at(mesh(box(w, 3.6, d), mat(color, { rough: 0.9 })), 0, 1.8, 0, g);
  const sh = new THREE.Shape([new THREE.Vector2(-w / 2 - 0.4, 0), new THREE.Vector2(w / 2 + 0.4, 0), new THREE.Vector2(0, 2.4)]);
  const rg = new THREE.ExtrudeGeometry(sh, { depth: d + 0.8, bevelEnabled: false }); rg.translate(0, 0, -(d + 0.8) / 2);
  at(mesh(rg, mat(roof, { rough: 0.8 })), 0, 3.6, 0, g);
  const glass = mat('#2f4458', { rough: 0.15, metal: 0.3 }), trim = mat('#f7f3ea');
  for (const wx of [-w / 3, w / 3]) { at(mesh(box(1.3, 1.2, 0.08), trim), wx, 2.0, d / 2 + 0.03, g); at(mesh(box(1.1, 1.0, 0.1), glass), wx, 2.0, d / 2 + 0.05, g); }
  at(mesh(box(1.1, 2.2, 0.1), mat(shade(roof, 0.05))), 0, 1.1, d / 2 + 0.05, g);
  at(mesh(box(2.4, 0.2, 1.4), mat('#c8c1b3')), 0, 0.1, d / 2 + 0.7, g);
  return g;
}
const PAL = [['#f4d6a0', '#a8553a'], ['#a8d0e6', '#4a5a6a'], ['#f2b8a2', '#7a4a3a'], ['#cfe3b0', '#5a6a4a'], ['#f6e7b0', '#8a5a3a'], ['#d9c2e8', '#5a4a6a']];
[-40, -28, -16, 16, 28].forEach((x, i) => house(x, -17, 0, 8, 7, PAL[i % 6][0], PAL[i % 6][1]));
[-30, -18, -6, 6, 18, 30].forEach((x, i) => house(x, 17, Math.PI, 8, 7, PAL[(i + 2) % 6][0], PAL[(i + 2) % 6][1]));
for (const x of [-40, -28, -16, 16, 28]) at(mesh(box(3, 0.06, 9), mat('#a9a49a')), x + 2.5, 0.02, -9.4, world);   // driveways
for (const x of [-30, -18, -6, 6, 18, 30]) at(mesh(box(3, 0.06, 9), mat('#a9a49a')), x - 2.5, 0.02, 9.4, world);
// convenience store with its parking lot
{
  const g = at(new THREE.Group(), 2.5, 0, -17, world);
  at(mesh(box(15, 4.6, 8), mat('#efe6d2', { rough: 0.9 })), 0, 2.3, 0, g);
  at(mesh(box(15.4, 0.5, 8.4), mat('#d24a3a')), 0, 4.7, 0, g);
  at(mesh(box(12, 2.6, 0.1), mat('#22384e', { rough: 0.1, metal: 0.4, emissive: '#3a5a7a', ei: 0.25 })), -0.6, 1.5, 4.03, g);
  for (let x = -6; x <= 5; x += 2.2) at(mesh(box(0.12, 2.7, 0.14), mat('#dcdcdc', { metal: 0.5 })), x, 1.5, 4.06, g);
  const st = document.createElement('canvas'); st.width = 1024; st.height = 160; const c2 = st.getContext('2d');
  c2.fillStyle = '#d24a3a'; c2.fillRect(0, 0, 1024, 160); c2.fillStyle = '#fff'; c2.font = '900 104px Inter, sans-serif'; c2.textAlign = 'center'; c2.fillText('CORNER MART 24/7', 512, 118);
  const stt = new THREE.CanvasTexture(st); stt.colorSpace = THREE.SRGBColorSpace;
  at(mesh(box(11, 1.6, 0.12), new THREE.MeshStandardMaterial({ map: stt, emissive: '#ffffff', emissiveMap: stt, emissiveIntensity: 0.25 })), 0, 3.55, 4.1, g);
  // awning stripes
  for (let i = 0; i < 12; i++) { const a = at(mesh(box(1.2, 0.08, 1.4), mat(i % 2 ? '#ffffff' : '#d24a3a')), -6.6 + i * 1.2, 3.0, 4.6, g); a.rotation.x = 0.3; }
  at(mesh(rbox(1.2, 1.3, 0.8, 0.06), mat('#e8eef2')), 6.2, 0.65, 4.6, g); at(mesh(box(1.0, 0.3, 0.05), mat('#3a7ac9')), 6.2, 1.0, 5.02, g); // ice chest
  at(mesh(rbox(1.0, 2.0, 0.8, 0.05), mat('#c9312a')), -6.8, 1.0, 4.7, g);                                                                  // vending machine
  // lot with painted stalls
  at(mesh(box(18, 0.06, 7), mat('#45474e', { rough: 0.95 })), 2.5, 0.02, -9.6, world);
  for (let x = -5.5; x <= 10.5; x += 2.8) at(mesh(box(0.12, 0.02, 4.2), mat('#f2f2f2'), { cast: false }), x, 0.06, -10.6, world);
}
// trees: palms and round ones
function palm(x, z, h) {
  const g = at(new THREE.Group(), x, 0, z, world), tr = mat('#8a6a48');
  for (let i = 0; i < 6; i++) { const s = at(mesh(cyl(0.16, 0.2, h / 6 + 0.05, 6), tr), Math.sin(i * 0.5) * 0.15 * i / 6, h / 12 + (i * h) / 6, 0, g); s.rotation.z = 0.04 * i; }
  const top = at(new THREE.Group(), 0.12, h, 0, g);
  for (let i = 0; i < 7; i++) {
    const f = at(new THREE.Group(), 0, 0, 0, top); f.rotation.y = (i / 7) * Math.PI * 2;
    const leaf = at(mesh(box(2.6, 0.06, 0.55), mat(i % 2 ? '#3f9a3a' : '#4daa42', { rough: 0.8 })), 1.25, -0.35, 0, f); leaf.rotation.z = -0.45;
  }
}
function tree(x, z, s) {
  const g = at(new THREE.Group(), x, 0, z, world);
  at(mesh(cyl(0.18 * s, 0.25 * s, 2.2 * s, 6), mat('#5a3b26')), 0, 1.1 * s, 0, g);
  at(mesh(ico(1.5 * s, 1), mat('#4a9a3e', { rough: 0.9 })), 0, 3.0 * s, 0, g);
  at(mesh(ico(1.0 * s, 1), mat('#5aaa48', { rough: 0.9 })), 0.7 * s, 2.5 * s, 0.4 * s, g);
}
for (const x of [-34, -22, -10, 14, 26]) palm(x, -7.6, 7.5 + (x % 3));
for (const x of [-20, -8, 11, 22, 30]) palm(x, 7.6, 7 + (x % 2));
for (const [x, z] of [[-33, -13], [-21, -12.5], [-9, -13], [-24, 13], [-12, 12.5], [12, 13], [24, 12.5]]) tree(x, z, 0.9 + R() * 0.4);
// streetlights, hydrant, mailbox
for (const x of [-16, 8, 26]) for (const s of [-1, 1]) {
  at(mesh(cyl(0.08, 0.1, 6, 6), mat('#5d6166', { metal: 0.4 })), x, 3, s * 4.9, world);
  at(mesh(box(1.4, 0.1, 0.12), mat('#5d6166')), x, 6, s * 4.4, world); at(mesh(box(0.5, 0.15, 0.3), mat('#f4f1e6', { emissive: '#fff2c8', ei: 0.3 })), x, 5.92, s * 3.9, world);
}
{ const h = at(new THREE.Group(), -2.6, 0, 4.95, world), red = mat('#d0342c', { rough: 0.5 });
  at(mesh(cyl(0.16, 0.2, 0.7, 8), red), 0, 0.35, 0, h); at(mesh(sph(0.17, 8, 6), red), 0, 0.72, 0, h); at(mesh(cyl(0.06, 0.06, 0.5, 6), red), 0, 0.45, 0, h).rotation.z = Math.PI / 2; }
{ const m = at(new THREE.Group(), -6.6, 0, 7.4, world); at(mesh(cyl(0.05, 0.05, 1.1, 6), mat('#5a4a3a')), 0, 0.55, 0, m); at(mesh(rbox(0.35, 0.4, 0.6, 0.12), mat('#2a4a8a', { metal: 0.3 })), 0, 1.25, 0, m); }

// ---------- cars ----------
function car(color, len = 4.4) {
  const g = new THREE.Group(), body = mat(color, { rough: 0.35, metal: 0.2 }), glass = mat('#1d2733', { rough: 0.1, metal: 0.4 });
  at(mesh(rbox(len, 0.75, 1.9, 0.22), body), 0, 0.68, 0, g);
  const cab = at(mesh(rbox(len * 0.52, 0.62, 1.7, 0.18), glass), -0.15, 1.3, 0, g); cab.scale.set(1, 1, 1);
  at(mesh(rbox(len * 0.46, 0.1, 1.72, 0.05), body), -0.15, 1.62, 0, g);
  for (const [x, z] of [[len * 0.32, 0.86], [len * 0.32, -0.86], [-len * 0.32, 0.86], [-len * 0.32, -0.86]]) {
    const w = at(mesh(cyl(0.36, 0.36, 0.26, 12), mat('#161616')), x, 0.36, z, g); w.rotation.x = Math.PI / 2;
    const hub = at(mesh(cyl(0.2, 0.2, 0.28, 8), mat('#c9ccd0', { metal: 0.7, rough: 0.3 })), x, 0.36, z, g); hub.rotation.x = Math.PI / 2;
  }
  for (const z of [-0.65, 0.65]) { at(mesh(box(0.06, 0.16, 0.38), mat('#fff6d8', { emissive: '#fff6d8', ei: 0.4 })), len / 2, 0.75, z, g); at(mesh(box(0.06, 0.14, 0.34), mat('#c8221c', { emissive: '#c8221c', ei: 0.3 })), -len / 2, 0.75, z, g); }
  return g;
}
[[-21, -3.5, '#d8d8d8'], [-9.5, -3.5, '#2e5a9a'], [12.5, -3.5, '#a83232'], [-15, 3.5, '#2f2f33'], [7.5, 3.5, '#b9bec4'], [22, 3.5, '#e2c24a']]
  .forEach(([x, z, c]) => { const k = car(c); at(k, x, 0, z, world); if (z > 0) k.rotation.y = Math.PI; });
for (const [x, c] of [[-1.4, '#ffffff'], [4.2, '#3a6a4a'], [7.0, '#7a7a80']]) { const k = car(c); at(k, x, 0, -9.8, world); k.rotation.y = -Math.PI / 2; }
const passer = car('#e0582a'); world.add(passer); // a car driving past in the opening

// ---------- a speedboat on a trailer (the "this thing") ----------
function hullShape(L, B) { // top view: flat stern, straight sides, pointed bow
  const s = new THREE.Shape(); s.moveTo(-L / 2, -B / 2); s.lineTo(L * 0.18, -B / 2); s.quadraticCurveTo(L * 0.42, -B / 2, L / 2, 0);
  s.quadraticCurveTo(L * 0.42, B / 2, L * 0.18, B / 2); s.lineTo(-L / 2, B / 2); s.closePath(); return s;
}
function hull(L, B, H, color, stripe) {
  const g = new THREE.Group();
  const geo = new THREE.ExtrudeGeometry(hullShape(L, B), { depth: H, bevelEnabled: true, bevelSize: 0.08, bevelThickness: 0.08, bevelSegments: 1, curveSegments: 6 });
  geo.rotateX(-Math.PI / 2); // extrude upwards
  at(mesh(geo, mat(color, { rough: 0.35 })), 0, 0, 0, g);
  const sg = new THREE.ExtrudeGeometry(hullShape(L + 0.22, B + 0.22), { depth: H * 0.16, bevelEnabled: false, curveSegments: 6 }); sg.rotateX(-Math.PI / 2);
  at(mesh(sg, mat(stripe, { rough: 0.4 })), 0, H * 0.18, 0, g);
  return g;
}
{
  const g = at(new THREE.Group(), -13.5, 0, -11.5, world); g.rotation.y = -Math.PI / 2; // nose toward the street
  const steel = mat('#8a8f95', { metal: 0.6, rough: 0.4 });
  at(mesh(box(5.4, 0.12, 0.12), steel), 0, 0.55, 0.7, g); at(mesh(box(5.4, 0.12, 0.12), steel), 0, 0.55, -0.7, g); at(mesh(box(1.6, 0.12, 0.12), steel), 3.3, 0.5, 0, g);
  for (const z of [-0.95, 0.95]) { const w = at(mesh(cyl(0.34, 0.34, 0.22, 12), mat('#161616')), -0.6, 0.34, z, g); w.rotation.x = Math.PI / 2; }
  const b = at(hull(5.2, 2.0, 0.8, '#f7f7f4', '#c8322a'), 0, 0.7, 0, g);
  at(mesh(box(0.5, 0.45, 1.5), mat('#9fd0e6', { rough: 0.1, opacity: 0.6 })), 0.7, 0.95, 0, b).rotation.z = 0.5;
  at(mesh(rbox(0.5, 0.9, 0.5, 0.08), mat('#222')), -2.75, 0.4, 0, b);
}

// ---------- the land yacht ----------
const YACHT = (() => {
  const g = new THREE.Group(); world.add(g);
  const body = at(new THREE.Group(), 0, 1.15, 0, g); g.userData.body = body;
  body.add(hull(17, 4.8, 2.2, '#fbfbf8', '#1f3a5f'));
  const white = mat('#f4f4f2', { rough: 0.35 }), glass = mat('#1b2a3c', { rough: 0.08, metal: 0.5 }), teak = mat('#b8895a', { rough: 0.8 });
  at(mesh(box(15, 0.08, 4.4), teak), -0.5, 2.3, 0, body);
  at(mesh(rbox(9.5, 1.5, 3.9, 0.25), white), -1.6, 3.05, 0, body);
  at(mesh(box(9.6, 0.62, 3.96), glass), -1.4, 3.15, 0, body);
  at(mesh(rbox(6.5, 1.25, 3.4, 0.22), white), -2.6, 4.4, 0, body);
  at(mesh(box(6.6, 0.5, 3.46), glass), -2.4, 4.45, 0, body);
  at(mesh(box(5.0, 0.16, 3.6), white), -3.0, 5.6, 0, body);
  for (const [x, z] of [[-5.2, 1.5], [-5.2, -1.5], [-1.0, 1.5], [-1.0, -1.5]]) at(mesh(cyl(0.05, 0.05, 0.6, 6), mat('#d8dde2', { metal: 0.7 })), x, 5.3, z, body);
  const arch = at(new THREE.Group(), -3.4, 5.7, 0, body);
  for (const z of [-1.3, 1.3]) { const a = at(mesh(box(0.25, 1.2, 0.25), white), 0, 0.5, z, arch); a.rotation.x = z > 0 ? -0.25 : 0.25; }
  at(mesh(box(0.3, 0.25, 2.2), white), 0, 1.05, 0, arch); at(mesh(cyl(0.35, 0.35, 0.15, 12), mat('#e8e8e8')), 0, 1.3, 0, arch);
  for (let x = 2.8; x < 8; x += 0.8) for (const z of [-1, 1]) { const w = x < 5 ? 2.15 : 2.15 * (1 - (x - 5) / 3.6); at(mesh(cyl(0.03, 0.03, 0.7, 4), mat('#d8dde2', { metal: 0.8, rough: 0.2 })), x, 2.65, z * w, body); }
  // name on the side
  const nc = document.createElement('canvas'); nc.width = 1024; nc.height = 160; const n2 = nc.getContext('2d');
  n2.fillStyle = '#1f3a5f'; n2.font = 'italic 900 112px Inter, sans-serif'; n2.textAlign = 'center'; n2.fillText('LAND YACHT', 512, 118);
  const nt = new THREE.CanvasTexture(nc); nt.colorSpace = THREE.SRGBColorSpace;
  const nm = new THREE.MeshBasicMaterial({ map: nt, transparent: true });
  for (const s of [-1, 1]) { const p = at(mesh(new THREE.PlaneGeometry(5.2, 0.8), nm, { cast: false }), -3.5, 1.45, s * 2.53, body); if (s < 0) p.rotation.y = Math.PI; }
  // flag + horn lights
  at(mesh(cyl(0.03, 0.03, 1.4, 4), mat('#ccc')), -8.4, 2.9, 0, body);
  g.userData.lights = [];
  for (const z of [-1.4, 1.4]) { const l = at(mesh(sph(0.16, 8, 6), new THREE.MeshStandardMaterial({ color: '#fff7d8', emissive: '#fff2b0', emissiveIntensity: 0.4 })), 7.6, 1.6, z * 0.5, body); g.userData.lights.push(l.material); }
  // wheels (big monster-truck tyres with chrome hubs)
  g.userData.wheels = [];
  for (const x of [-6.2, -2.4, 1.6, 5.0]) for (const s of [-1, 1]) {
    const w = at(new THREE.Group(), x, 0.82, s * (x > 4 ? 1.7 : 2.25), g);
    const tyre = at(mesh(cyl(0.82, 0.82, 0.62, 14), mat('#151515', { rough: 0.9 })), 0, 0, 0, w); tyre.rotation.x = Math.PI / 2;
    const hub = at(mesh(cyl(0.45, 0.45, 0.66, 8), mat('#d9dde2', { metal: 0.85, rough: 0.2 })), 0, 0, 0, w); hub.rotation.x = Math.PI / 2;
    g.userData.wheels.push(w);
  }
  return g;
})();

// ---------- props ----------
const bottle = (() => { const g = new THREE.Group(); at(mesh(cyl(0.045, 0.045, 0.22, 10), mat('#9fd4f0', { rough: 0.1, opacity: 0.75 })), 0, 0, 0, g);
  at(mesh(cyl(0.03, 0.045, 0.05, 10), mat('#9fd4f0', { rough: 0.1, opacity: 0.75 })), 0, 0.135, 0, g); at(mesh(cyl(0.022, 0.022, 0.03, 8), mat('#2a6ad0')), 0, 0.17, 0, g);
  at(mesh(cyl(0.047, 0.047, 0.07, 10), mat('#2a8ad0')), 0, -0.02, 0, g); return g; })();
const phone = at(mesh(rbox(0.08, 0.15, 0.012, 0.01), mat('#1a1a1a', { rough: 0.3 })), 0, 0, 0);

// ================= CAST =================
function chains(P) {
  const silver = new THREE.MeshStandardMaterial({ color: '#e6e9ed', metalness: 1, roughness: 0.26 });
  for (const [front, side, back, lr, tube, n] of [[1.39, 1.53, 1.555, 0.0125, 0.0042, 46], [1.32, 1.52, 1.55, 0.0085, 0.0026, 70]]) {
    const curve = new THREE.CatmullRomCurve3([V(0, back, -0.105), V(0.1, back, -0.075), V(0.155, side, 0), V(0.125, (side + front) / 2 + 0.01, 0.112),
      V(0, front, 0.172), V(-0.125, (side + front) / 2 + 0.01, 0.112), V(-0.155, side, 0), V(-0.1, back, -0.075)], true, 'centripetal');
    const im = new THREE.InstancedMesh(new THREE.TorusGeometry(lr, tube, 5, 10), silver, n), m4 = new THREE.Matrix4(), qt = new THREE.Quaternion();
    for (let i = 0; i < n; i++) { const u = i / n, p = curve.getPointAt(u), t = curve.getTangentAt(u); qt.setFromUnitVectors(V(1, 0, 0), t); qt.premultiply(new THREE.Quaternion().setFromAxisAngle(t, i % 2 ? Math.PI / 2 : 0.25)); m4.compose(p, qt, V(1, 1, 1)); im.setMatrixAt(i, m4); }
    P.body.add(im);
  }
}
const add = P => { world.add(P.root); return P; };
const MAIN = add(makePerson({ skin: '#cf956f', hair: 'none', shirt: '#111114', jacket: '#24272e', pants: '#2b2e35', shoes: '#ededed', mask: '#141416', pupil: '#3b2414', browTube: 0.018, browArc: 0.5, seed: 77 }));
chains(MAIN);
const FRIEND = add(makePerson({ seed: 51, pants: '#6f8fb8', shoes: '#efefef' }));
const PEDS = [
  makePerson({ skin: '#7a4a2e', hair: 'puffs', hairColor: '#1a1310', shirt: '#f4efe6', jacket: '#e0a93a', pants: '#2d3a5a', shoes: '#f1f1f1', seed: 61 }),       // P1 asks where to park
  makePerson({ skin: '#e6c09c', hair: 'crop', hairColor: '#121212', shirt: '#e8e8e8', jacket: '#2e6b5f', pants: '#c9c2b0', shoes: '#333', seed: 62 }),            // P2 shakes his head
  makePerson({ skin: '#efcdab', hair: 'bun', hairColor: '#141414', shirt: '#fff', jacket: '#f29ab0', pants: '#3b3b46', shoes: '#f5f5f5', seed: 63 }),              // P3 can't stop laughing
  makePerson({ skin: '#5e3a24', hair: 'grey', hairColor: '#d6d6d6', mustache: true, shirt: '#e9e2cf', jacket: '#7a3b3b', pants: '#4a4a52', shoes: '#3a2a20', seed: 64 }), // P4 confused
  makePerson({ skin: '#d9ae88', hair: 'short', hairColor: '#151515', shirt: '#222', jacket: '#3a5fb0', pants: '#2b2b2b', shoes: '#e44', seed: 65 }),              // P5 filming it
  makePerson({ skin: '#9a6040', hair: 'afro', hairColor: '#2a1a10', shirt: '#f2f2f2', jacket: '#7d4fa0', pants: '#1f2a44', shoes: '#fff', seed: 66 }),             // P6 argues back
].map(add);
PEDS[4].arms[0].wrist.add(phone); phone.position.set(0, -0.1, 0.03);
MAIN.arms[0].wrist.add(bottle); bottle.position.set(0, -0.1, 0.06);

// ---------- poses ----------
// arm keys: sx (forward -), sz (out), ex (bend), ez (side bend), wy (palm turn); body: lean, twist
const A = (sx, sz, ex, ez = 0, wy = 0) => ({ sx, sz, ex, ez, wy });
const REST = A(0, 0.1, -0.12, 0, 1.4);
const POSES = {
  rest: [REST, REST],
  palms: [A(-0.75, 0.45, -0.85, 0, 0.2), A(-0.75, 0.45, -0.85, 0, 0.2)],
  shrug: [A(-0.35, 0.7, -1.35, 0, -0.3), A(-0.35, 0.7, -1.35, 0, -0.3)],
  pointR: [A(-1.5, 0.12, -0.05, 0, 0), A(-0.2, 0.15, -0.3, 0, 1.4)],
  pointSideR: [A(-0.35, 1.35, -0.05, 0, 0), A(-0.2, 0.18, -0.3, 0, 1.4)],
  thumbBack: [A(0.25, 0.55, -2.1, 0, 0.4), A(-0.5, 0.3, -0.8, 0, 0.5)],
  wide: [A(-0.4, 1.55, -0.15, 0, 0), A(-0.4, 1.55, -0.15, 0, 0)],
  huge: [A(-0.2, 2.35, -0.1, 0, 0), A(-0.2, 2.35, -0.1, 0, 0)],
  chop: [A(-1.05, 0.25, -0.6, 0, 0.6), A(-0.6, 0.35, -0.9, 0, 0.6)],
  countR: [A(-1.0, 0.25, -1.7, 0, 0.2), A(-0.95, 0.3, -1.2, 0, 0.6)],
  bottle: [A(-1.15, 0.25, -1.05, 0, 0.6), A(-0.55, 0.4, -0.9, 0, 0.3)],
  hips: [A(0.1, 0.6, -0.3, -1.6, 0.6), A(0.1, 0.6, -0.3, -1.6, 0.6)],
  cross: [A(-0.95, 0.12, -0.15, -2.0, 0.6), A(-0.85, 0.12, -0.15, -2.0, 0.6)],
  wheel: [A(-1.1, 0.3, -1.0, 0, 0.3), A(-1.1, 0.3, -1.0, 0, 0.3)],
  boom: [A(-0.6, 2.0, -0.05, 0, 0), A(-0.6, 2.0, -0.05, 0, 0)],
  listen: [A(-0.9, 0.35, -1.75, 0, 0), A(-0.2, 0.2, -0.4, 0, 1.4)],
  wag: [A(-1.05, 0.2, -1.55, 0, 0.1), A(0.1, 0.6, -0.3, -1.6, 0.6)],
  marquee: [A(-0.6, 1.9, -0.6, 0, 0), A(-0.6, 1.9, -0.6, 0, 0)],
  scratch: [A(-0.3, 2.3, -0.1, 1.75, 0.2), A(-0.2, 0.15, -0.3, 0, 1.4)],
  phone: [A(-1.35, 0.1, -1.05, 0, 0), A(-0.3, 0.2, -0.5, 0, 1.4)],
  laugh: [A(-0.45, 0.25, -0.4, -1.25, 0.6), A(-0.45, 0.25, -0.4, -1.25, 0.6)],
  argue: [A(-1.35, 0.25, -0.35, 0, 0), A(0.1, 0.6, -0.3, -1.6, 0.6)],
  hand: [A(-0.6, 0.35, -1.0, 0, 0.1), A(0.1, 0.6, -0.3, -1.6, 0.6)],
};
const mixA = (a, b, k) => ({ sx: lerp(a.sx, b.sx, k), sz: lerp(a.sz, b.sz, k), ex: lerp(a.ex, b.ex, k), ez: lerp(a.ez, b.ez, k), wy: lerp(a.wy, b.wy, k) });
// keyframes: [time, pose, blend seconds]
function poseAt(keys, t) {
  let i = 0; while (i + 1 < keys.length && keys[i + 1][0] <= t) i++;
  const cur = POSES[keys[i][1]]; if (i === 0 && t < keys[0][0]) return cur;
  const prev = i > 0 ? POSES[keys[i - 1][1]] : cur, k = ease(range(t, keys[i][0], keys[i][0] + (keys[i][2] ?? 0.22)));
  return [mixA(prev[0], cur[0], k), mixA(prev[1], cur[1], k)];
}
function applyArms(P, arms, t, beat = 0) {
  P.arms.forEach((a, i) => {
    const p = arms[i];
    a.sh.rotation.set(p.sx - beat * 0.22 * Math.sin(t * 8 + i), 0, a.s * p.sz); a.elbow.rotation.set(p.ex - beat * 0.15 * Math.sin(t * 8 + i + 1), 0, a.s * p.ez); a.wrist.rotation.set(0, a.s * p.wy, 0);
  });
}
function brows(P, angry = 0, up = 0, tilt = 0) {
  P.brows.forEach((b, i) => { const s = i ? 1 : -1; b.userData.rz0 ??= b.rotation.z; b.rotation.z = b.userData.rz0 + s * 0.38 * angry; b.position.y = b.userData.y0 + 0.022 * up + s * 0.012 * tilt; });
}
const face = (P, tx, tz) => { const d = V(tx - P.root.position.x, 0, tz - P.root.position.z); return Math.atan2(d.x, d.z); };
function lookAtY(P, tx, tz, k = 1) { const want = face(P, tx, tz); let d = want - P.root.rotation.y; d = Math.atan2(Math.sin(d), Math.cos(d)); P.neck.rotation.y = clamp(d, -1.0, 1.0) * k; }

// ---------- audio-driven mouths ----------
let AUD = null, CAPS = [];
const amp = (spk, t) => { const a = AUD.amp[spk]; return a[Math.min(a.length - 1, Math.max(0, Math.round(t * FPS)))] || 0; };

// ================= TIMELINE =================
const SHOTS = [
  ['open', 0, 3.78], ['rant1', 3.78, 4.95], ['boat', 4.95, 5.8], ['rant2', 5.8, 9.0],
  ['friend1', 9.0, 11.6], ['rant3', 11.6, 16.05], ['friend2', 16.05, 18.0], ['rant4', 18.0, 21.6],
  ['pace1', 21.6, 24.9], ['pace2', 24.9, 28.95], ['ped1', 28.95, 30.25], ['rant5', 30.25, 31.95], ['ped2', 31.95, 32.55], ['rant6', 32.55, 37.9],
  ['proposal', 37.9, 43.0], ['friend3', 43.0, 45.05], ['landyacht', 45.05, 47.25], ['ongzz', 47.25, 48.8],
  ['reveal', 48.8, 50.3], ['innovation', 50.3, 51.95], ['driveoff', 51.95, FREEZE], ['freeze', FREEZE, 99],
];
const shotAt = t => SHOTS.find(s => t >= s[1] && t < s[2]);
// the main character's gestures, on the words
const MAIN_KEYS = [
  [0, 'rest'], [0.3, 'palms'], [1.55, 'pointR', 0.15], [2.2, 'chop', 0.15], [3.0, 'shrug'],
  [3.82, 'palms'], [4.7, 'thumbBack', 0.15], [5.8, 'chop'], [6.1, 'wide', 0.25], [7.9, 'thumbBack', 0.2], [8.7, 'shrug'],
  [9.0, 'hips', 0.4], [11.6, 'chop', 0.15], [12.9, 'pointR', 0.15], [13.6, 'chop'], [14.4, 'palms', 0.15], [15.0, 'chop', 0.12],
  [16.05, 'cross', 0.35], [18.0, 'bottle', 0.25],
  [21.7, 'palms'], [23.4, 'pointR', 0.2], [24.0, 'wide'], [24.9, 'chop'], [25.6, 'pointSideR', 0.15], [26.3, 'palms'], [27.3, 'huge', 0.3],
  [28.95, 'hips', 0.3], [30.3, 'chop', 0.1], [30.95, 'pointR', 0.12],
  [32.5, 'countR', 0.2], [33.0, 'palms', 0.12], [33.9, 'countR', 0.12], [34.35, 'chop', 0.12], [34.85, 'countR', 0.12], [35.2, 'palms', 0.12], [36.25, 'wide', 0.2], [36.9, 'chop', 0.1], [37.2, 'boom', 0.12],
  [37.9, 'pointR', 0.18], [38.6, 'listen', 0.2], [39.3, 'wheel', 0.25], [41.2, 'boom', 0.08], [41.9, 'palms', 0.2],
  [43.0, 'cross', 0.35], [45.05, 'wag', 0.12], [45.7, 'marquee', 0.35], [47.25, 'palms', 0.2], [48.3, 'pointR', 0.15],
  [48.8, 'rest', 0.3], [50.3, 'hips', 0.3],
];
function mainState(t) {
  // position / facing; camera-side (+z) for scenes 1–2, road-side (-z) from scene 3
  let x = 0, z = 5.6, ry = 0, moving = 0;
  if (t < 0.3) ry = Math.PI;
  else if (t < 0.75) ry = lerp(Math.PI, 0, easeOut(range(t, 0.3, 0.75)));
  if (t >= 9.0 && t < 11.6) ry = 1.35;                         // facing his friend
  if (t >= 11.6 && t < 21.6) ry = 0.45;
  if (t >= 16.05 && t < 18.0) ry = 1.2;
  if (t >= 21.6 && t < 48.8) {                                  // pacing in front of the group (camera on the road side)
    z = 5.7;
    const legs = [[21.6, -1.2], [23.6, 1.0], [25.4, 1.0], [26.6, -0.6], [28.95, -0.6], [32.6, -0.6], [34.0, 1.1], [35.6, -0.8], [37.9, 0]];
    let i = 0; while (i + 1 < legs.length && legs[i + 1][0] <= t) i++;
    const [t0, x0] = legs[i], [t1, x1] = legs[Math.min(i + 1, legs.length - 1)];
    const k = t1 > t0 ? easeInOut(range(t, t0, t0 + Math.min(1.2, t1 - t0))) : 1; x = lerp(x0, x1, k);
    moving = (t1 > t0 && k > 0 && k < 1 && Math.abs(x1 - x0) > 0.1) ? 1 : 0;
    ry = Math.PI + (x1 > x0 ? 0.5 : -0.5) * moving + Math.sin(t * 0.9) * 0.15;
    if (t > 28.95 && t < 30.25) ry = face({ root: { position: V(x, 0, z) } }, PED_SPOTS[0][0], PED_SPOTS[0][1]);
    if (t >= 43.0 && t < 45.05) ry = Math.PI - 1.0;
    if (t >= 47.25) ry = Math.PI;
  }
  if (t >= 48.8) { x = lerp(0.2, 2.3, easeInOut(range(t, 48.8, 50.2))); z = lerp(5.6, 5.2, range(t, 48.8, 50.2)); ry = t < 50.25 ? lerp(Math.PI, 0.25, range(t, 48.8, 50.2)) : 0.25; moving = t < 50.2 ? 1 : 0; }
  return { x, z, ry, moving };
}
const PED_SPOTS = [[-2.7, 7.3], [-1.3, 8.3], [0.6, 8.8], [2.4, 8.2], [3.6, 7.0], [-3.7, 6.2]];
const FRIEND_SPOT = (t) => (t < 21.6 ? [1.25, 5.3] : t < 48.8 ? [2.1, 5.3] : [4.2, 6.6]);

function updateMain(t) {
  const P = MAIN, s = mainState(t); rest(P);
  P.root.position.set(s.x, 0, s.z); P.root.rotation.y = s.ry;
  const a = amp('M', t), talking = a > 0.05;
  applyArms(P, poseAt(MAIN_KEYS, t), t, (s.moving ? 0 : 1) * a);
  // wheel-rolling forearms and bottle shake
  if (t >= 39.3 && t < 41.2) P.arms.forEach((ar, i) => { ar.elbow.rotation.x = -1.0 + 0.55 * Math.sin(t * 13 + i * Math.PI); });
  if (t >= 18.0 && t < 21.6) P.arms[0].wrist.rotation.z = Math.sin(t * 16) * 0.35 * clamp(a * 2);
  bottle.visible = t >= 18.0 && t < 21.6;
  if (s.moving) walk(P, t * 9, 0.9);
  // body language: leans in when shouting, head bobs on the beats
  P.body.rotation.x = 0.1 * a + (t >= 47.25 && t < 48.8 ? 0.22 : 0);
  P.body.rotation.y = Math.sin(t * 2.3) * 0.08 * a;
  P.neck.rotation.x = Math.sin(t * 9.5) * 0.08 * a - 0.04;
  P.neck.rotation.z = Math.sin(t * 3.1) * 0.06;
  talk(P, a); P.mouth.scale.y = talking ? 0.45 + a * 1.0 : 0.35;
  if (t >= 50.3) P.mouth.scale.y = Math.max(P.mouth.scale.y, 0.75);
  brows(P, talking ? 0.6 + 0.4 * a : 0.3, t >= 45.7 && t < 47.25 ? 1 : 0);
  blink(P, t, 0.2);
  for (const e of P.eyes) e.scale.multiplyScalar(1 + 0.08 * a);
  if (t >= 50.3) { P.body.rotation.x = -0.12; P.neck.rotation.x = -0.15; } // proud, chest out
}
// confused / deadpan friend
const FRIEND_KEYS = [[0, 'rest'], [9.1, 'shrug', 0.3], [11.4, 'rest', 0.4], [16.5, 'palms', 0.3], [18.0, 'rest', 0.4], [21.6, 'cross', 0.01], [43.1, 'hand', 0.3], [45.0, 'cross', 0.4], [48.8, 'rest', 0.01], [50.6, 'scratch', 0.4]];
function updateFriend(t) {
  const P = FRIEND; rest(P); const [x, z] = FRIEND_SPOT(t); P.root.position.set(x, 0, z);
  const m = mainState(t);
  P.root.rotation.y = t < 21.6 ? -1.05 : t >= 43.0 && t < 45.1 ? face(P, 1.2, 3.3) : t < 48.8 ? face(P, m.x, m.z) - 0.4 : Math.PI + 0.35;
  applyArms(P, poseAt(FRIEND_KEYS, t), t);
  if (t < 43.0 || (t >= 45.1 && t < 48.8)) lookAtY(P, m.x, m.z, 0.8);
  const a = amp('F', t); talk(P, a); if (a < 0.05) P.mouth.scale.y = 0.3;
  P.neck.rotation.z = (t > 9 && t < 11.6) || (t > 16 && t < 16.5) ? 0.22 : 0.05; // head tilt: "what?"
  brows(P, 0, (t > 9 && t < 11.7) || (t > 15.9 && t < 18) ? 1 : 0.3, t > 43 && t < 45.2 ? 1 : 0);
  blink(P, t, 1.3); P.body.position.y = Math.sin(t * 2) * 0.006;
  if (t >= 48.8) { P.mouth.scale.y = 1.0; brows(P, 0, 1); }       // jaw drop at the yacht
}
// the neighbors: each has their own reaction track
const PED_KEYS = [
  [[0, 'rest'], [24.0, 'hand', 0.3], [29.05, 'argue', 0.25], [30.4, 'hand', 0.3], [36.5, 'argue', 0.3], [37.8, 'hand', 0.3]],                // P1 sceptical, asks
  [[0, 'rest'], [21.6, 'cross', 0.01], [48.8, 'rest', 0.3]],                                                                               // P2 arms crossed, shakes head
  [[0, 'rest'], [21.6, 'rest', 0.01], [24.1, 'laugh', 0.3], [26.0, 'rest', 0.5], [27.6, 'laugh', 0.25], [31.2, 'laugh', 0.2], [37.0, 'laugh', 0.3]], // P3 laughing
  [[0, 'rest'], [21.6, 'rest', 0.01], [22.4, 'scratch', 0.5], [25.5, 'rest', 0.5], [33.0, 'scratch', 0.4], [36.2, 'rest', 0.5]],               // P4 confused
  [[0, 'rest'], [21.6, 'phone', 0.01]],                                                                                                    // P5 filming
  [[0, 'rest'], [21.6, 'rest', 0.01], [33.2, 'argue', 0.25], [35.4, 'hips', 0.3], [36.6, 'argue', 0.2], [38.0, 'hips', 0.3], [43.2, 'shrug', 0.3], [45.0, 'hips', 0.3]], // P6 argues back
];
function updatePeds(t) {
  const m = mainState(t);
  PEDS.forEach((P, i) => {
    rest(P); P.root.visible = true;
    let [x, z] = PED_SPOTS[i], ry = 0, moving = false;
    if (t < 21.6) { // before they gather: two walk past on the far sidewalk, one hangs at the store, the rest are elsewhere
      if (i === 1) { x = -14 + t * 1.25; z = -5.5; ry = Math.PI / 2; moving = true; }
      else if (i === 2) { x = 6 - t * 1.1; z = -6.3; ry = -Math.PI / 2; moving = true; }
      else if (i === 3) { x = 6.5; z = -12.0; ry = 0.4; }
      else { P.root.visible = false; }
    } else if (t >= 48.8) { // everyone lines the curb to stare at the yacht
      x = [-3.6, -1.9, -0.4, 1.0, -2.9, -5.2][i]; z = [6.3, 6.9, 6.2, 6.8, 7.4, 6.9][i]; ry = face({ root: { position: V(x, 0, z) } }, clamp(YACHT.position.x + 2, -30, 30), 0);
    } else ry = face(P, m.x, m.z);
    P.root.position.set(x, 0, z); P.root.rotation.y = ry;
    applyArms(P, poseAt(PED_KEYS[i], t), t);
    if (moving) walk(P, t * 7 + i, 0.8);
    if (t >= 21.6 && t < 48.8) lookAtY(P, m.x, m.z, 0.7);
    blink(P, t, i * 0.7);
    P.mouth.scale.y = 0.32; brows(P, 0, 0.2);
    if (i === 0) { const a = amp('P', t); if (a > 0.05) talk(P, a); brows(P, 0.2, t > 28.9 && t < 30.4 ? 0.8 : 0.2, 1); P.body.rotation.y = 0.1; }
    if (i === 1 && t > 31.9 && t < 33.2) P.neck.rotation.y += Math.sin((t - 31.9) * 11) * 0.38 * (1 - range(t, 32.8, 33.2)); // slow head shake
    if (i === 1) brows(P, 0.4, 0, 0);
    if (i === 2 && t < 48.8 && ((t > 24.1 && t < 26) || t > 27.6)) { P.body.position.y = Math.abs(Math.sin(t * 13)) * 0.03; P.body.rotation.x = 0.12 + Math.sin(t * 13) * 0.05; P.mouth.scale.y = 0.9 + Math.sin(t * 26) * 0.15; for (const e of P.eyes) e.scale.y = 0.35; brows(P, 0, 1); }
    if (i === 3) { brows(P, 0, 0.7, 1); P.neck.rotation.z = 0.18; }
    if (i === 4 && t >= 21.6 && t < 48.8) { P.mouth.scale.y = 0.6 + 0.2 * Math.sin(t * 5); P.neck.rotation.x = 0.05; }
    if (i === 5 && t >= 33.2 && t < 38) { const k = Math.sin(t * 14); P.arms[0].elbow.rotation.x = -0.35 + 0.25 * k; P.mouth.scale.y = 0.55 + 0.25 * Math.abs(k); brows(P, 0.6, 0, 0); }
    if (t >= 48.8) { P.mouth.scale.y = 1.05; brows(P, 0, 1); for (const e of P.eyes) e.scale.multiplyScalar(1.12); P.neck.rotation.y = 0; }
    if (i === 4 && t >= 48.8) applyArms(P, POSES.phone, t); // still filming
  });
}
function updateCars(t) {
  passer.visible = t < 3.8; passer.position.set(-30 + t * 15, 0, -1.9); passer.rotation.y = 0;
  // yacht path: rolls in, stops beside him, honks, drives away
  let x = -60;
  if (t >= 48.8) x = t < 50.3 ? lerp(-36, -1.5, easeOut(range(t, 48.8, 50.3))) : t < 52.3 ? -1.5 : -1.5 + Math.pow(t - 52.3, 2) * 4.5;
  YACHT.position.set(x, 0, 0); YACHT.visible = t >= 48.8;
  YACHT.userData.wheels.forEach(w => { w.rotation.z = -x / 0.82; });
  const honk = (t > 51.95 && t < 52.27) || (t > 52.35 && t < 53.2);
  YACHT.userData.body.position.y = 1.15 + (honk ? Math.sin(t * 60) * 0.03 : 0) + Math.sin(t * 3) * 0.02;
  YACHT.userData.body.rotation.z = t < 50.3 ? -0.04 * (1 - range(t, 49.8, 50.3)) : 0;
  YACHT.userData.lights.forEach(m => { m.emissiveIntensity = honk ? 2.5 : 0.4; });
}

// ---------- cameras ----------
const shake = (t, k = 1) => V(Math.sin(t * 7.3) * 0.012 * k + Math.sin(t * 13.1) * 0.006 * k, Math.sin(t * 6.1 + 1) * 0.01 * k, 0);
function cameraFor(id, t, s0, s1) {
  const k = range(t, s0, s1), m = mainState(t), head = V(m.x, 1.78, m.z);
  let pos, tgt, fov = 38;
  switch (id) {
    case 'open': { const z = easeInOut(range(t, 0.2, 3.7)); pos = lerpV(V(4.0, 2.3, 13.5), V(0.9, 1.95, 9.0), z); tgt = lerpV(V(0, 1.5, 4.8), V(0, 1.72, 5.5), z); fov = lerp(40, 34, z); break; }
    case 'rant1': pos = V(0.35 + 0.1 * k, 1.9, 7.85 - 0.15 * k); tgt = head.clone().add(V(0, -0.02, 0)); fov = 33; break;
    case 'boat': pos = lerpV(V(-9.4, 1.7, -4.6), V(-10.4, 1.6, -5.9), easeOut(k)); tgt = V(-13.5, 1.0, -11.5); fov = 36; break;
    case 'rant2': pos = V(-0.65 + 0.25 * k, 1.35, 8.3 - 0.4 * k); tgt = V(0, 1.6, 5.6); fov = 38; break;
    case 'friend1': pos = V(-1.3, 2.05, 7.0); tgt = V(1.25, 1.7, 5.3); fov = 36; break;
    case 'rant3': pos = lerpV(V(1.25, 1.85, 7.4), V(1.0, 1.85, 7.0), k); tgt = head; fov = 33; break;
    case 'friend2': pos = lerpV(V(0.6, 1.9, 12.3), V(0.6, 1.85, 11.6), k); tgt = V(0.6, 1.4, 5.45); fov = 40; break;
    case 'rant4': { const z = ease(range(t, 20.3, 20.45)); pos = lerpV(V(0.25, 1.85, 7.7), V(0.08, 1.86, 6.45), z); tgt = head; fov = lerp(34, 30, z); break; }
    case 'pace1': pos = V(lerp(-0.6, 0.6, k), 2.4, -0.6); tgt = V(m.x * 0.6, 1.35, 7.0); fov = 40; break;
    case 'pace2': pos = V(-1.3 + m.x * 0.4, 1.25, 2.0); tgt = V(m.x, 1.7, 6.2); fov = 38; break;
    case 'ped1': pos = V(-1.25, 1.72, 6.0); tgt = V(-2.7, 1.72, 7.3); fov = 32; break;
    case 'rant5': { const z = ease(range(t, 30.25, 30.4)); pos = lerpV(V(m.x + 0.4, 1.8, 2.4), V(m.x + 0.25, 1.83, 3.75), z); tgt = head; fov = 33; break; }
    case 'ped2': pos = V(-0.55, 1.75, 6.75); tgt = V(-1.3, 1.73, 8.3); fov = 32; break;
    case 'rant6': pos = V(lerp(-1.6, 1.3, k), 1.65, 2.5); tgt = V(m.x, 1.6, 6.0); fov = 40; break;
    case 'proposal': { const z = ease(range(t, 41.15, 41.3)); pos = lerpV(V(0.9, 0.65, 3.0), V(0.5, 0.95, 3.9), z); tgt = V(m.x, 1.85, 5.7); fov = lerp(40, 34, z); break; }
    case 'friend3': pos = lerpV(V(1.2, 1.72, 3.3), V(1.3, 1.72, 3.5), k); tgt = V(2.1, 1.62, 5.3); fov = 34; break;
    case 'landyacht': pos = lerpV(V(0.6, 1.7, 3.3), V(0.4, 1.75, 3.7), k); tgt = head; fov = 34; break;
    case 'ongzz': pos = lerpV(V(0.0, 1.8, 3.6), V(0.0, 1.8, 4.15), easeOut(k)); tgt = head.clone().add(V(0, -0.04, -0.2)); fov = 32; break;
    case 'reveal': pos = lerpV(V(9.5, 2.6, 7.7), V(8.6, 2.4, 7.5), k); tgt = lerpV(V(-14, 2.2, 1.0), V(-12, 2.6, 1.2), k); fov = 40; break;
    case 'innovation': pos = lerpV(V(3.7, 1.2, 8.6), V(3.5, 1.25, 8.2), k); tgt = V(2.0, 2.0, 4.0); fov = 42; break;
    case 'driveoff': { const z = easeInOut(range(t, 52.55, 53.95)); pos = lerpV(V(3.5, 1.25, 8.2), V(-3, 13, 15), z); tgt = lerpV(V(2.0, 2.0, 4.0), V(YACHT.position.x * 0.6, 2.0, 0), z); fov = 38; break; }
  }
  return { pos: pos.add(shake(t, id === 'reveal' || id === 'driveoff' ? 0.6 : 1)), tgt, fov };
}

// ---------- captions ----------
const cap = document.getElementById('cap'), flash = document.getElementById('flash'), tag = document.getElementById('tag');
let lastHTML = '';
function updateCaptions(t) {
  const c = t < FREEZE ? CAPS.find(c => t >= c.s && t < c.e) : null;
  let html = '';
  if (c) { let cur = 0; c.words.forEach((w, i) => { if (t >= w.s) cur = i; }); html = c.words.map((w, i) => `<span class="${i === cur ? 'on' : ''}">${w.w}</span>`).join(''); cap.className = 'layer ' + c.spk; }
  if (html !== lastHTML) { cap.innerHTML = html; lastHTML = html; }
  if (c) { const k = ease(range(t, c.s, c.s + 0.08)); cap.style.transform = `scale(${0.85 + 0.15 * k})`; cap.style.opacity = 1; } else cap.style.opacity = 0;
}

// ---------- frame ----------
function renderFrame(tIn) {
  const t = Math.min(tIn, FREEZE);
  updateMain(t); updateFriend(t); updatePeds(t); updateCars(t);
  const sh = shotAt(t) || SHOTS[SHOTS.length - 2], id = sh[0] === 'freeze' ? 'driveoff' : sh[0];
  const c = cameraFor(id, t, sh[1], id === 'driveoff' ? FREEZE : sh[2]);
  camSet(c.pos, c.tgt, c.fov);
  updateCaptions(tIn);
  // freeze-frame: colour pop, white flash, little zoom punch, tag
  const fz = tIn >= FREEZE ? 1 : 0, fk = range(tIn, FREEZE, FREEZE + 0.25);
  renderer.domElement.style.filter = fz ? 'saturate(1.5) contrast(1.15)' : 'none';
  renderer.domElement.style.transform = fz ? `scale(${1.06 - 0.02 * fk})` : 'none';
  flash.style.opacity = fz ? 0.85 * (1 - fk) : 0;
  tag.style.opacity = fz ? ease(range(tIn, FREEZE + 0.1, FREEZE + 0.3)) : 0;
  tag.style.transform = `scale(${fz ? 1 + 0.25 * (1 - ease(range(tIn, FREEZE + 0.1, FREEZE + 0.3))) : 1}) rotate(-4deg)`;
  composer.render();
}
window.renderFrame = renderFrame; window.DURATION = DURATION; window.FPS = FPS;
(async () => {
  AUD = await (await fetch('audio.json')).json(); CAPS = await (await fetch('captions.json')).json();
  await document.fonts.load('900 84px Inter'); await document.fonts.ready;
  renderFrame(0); window.ready = true;
})();
