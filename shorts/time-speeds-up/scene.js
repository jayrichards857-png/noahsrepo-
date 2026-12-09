// "Why does time speed up as you get older?" — low-poly 3D YouTube Short.
// Everything is a pure function of time t (seconds), so any frame can be rendered on its own.
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { GTAOPass } from 'three/addons/postprocessing/GTAOPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';

const W = 1080, H = 1920, FPS = 30;
export const DURATION = 54.4;
const params = new URLSearchParams(location.search);
const USE_AO = params.get('ao') !== '0';

// ---------- helpers ----------
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lerp = (a, b, k) => a + (b - a) * k;
const range = (t, a, b) => clamp((t - a) / (b - a));
const ease = k => k * k * (3 - 2 * k);
const easeOut = k => 1 - Math.pow(1 - k, 3);
const easeInOut = k => (k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2);
const pop = k => (k <= 0 ? 0 : k >= 1 ? 1 : 1 + 2.2 * Math.pow(k - 1, 3) + 1.2 * Math.pow(k - 1, 2)); // overshoot
const bump = (t, c, w) => Math.max(0, 1 - Math.abs(t - c) / w);
function rng(seed) { return () => { seed |= 0; seed = (seed + 0x6D2B79F5) | 0; let x = Math.imul(seed ^ (seed >>> 15), 1 | seed); x = (x + Math.imul(x ^ (x >>> 7), 61 | x)) ^ x; return ((x ^ (x >>> 14)) >>> 0) / 4294967296; }; }
const V = (x, y, z) => new THREE.Vector3(x, y, z);
const lerpV = (a, b, k) => a.clone().lerp(b, k);

const matCache = new Map();
function mat(color, { rough = 0.8, metal = 0, flat = true, emissive = null, ei = 1, opacity = 1 } = {}) {
  const key = [color, rough, metal, flat, emissive, ei, opacity].join('|');
  if (!matCache.has(key)) {
    const m = new THREE.MeshStandardMaterial({ color, roughness: rough, metalness: metal, flatShading: flat });
    if (emissive) { m.emissive = new THREE.Color(emissive); m.emissiveIntensity = ei; }
    if (opacity < 1) { m.transparent = true; m.opacity = opacity; m.depthWrite = false; }
    matCache.set(key, m);
  }
  return matCache.get(key);
}
const dbl = m => { m.side = THREE.DoubleSide; return m; };
let _mouthMat = null;
function mouthMat() { // a wide open grin with teeth and tongue, like the reference avatar
  if (_mouthMat) return _mouthMat;
  const c = document.createElement('canvas'); c.width = 512; c.height = 256; const g = c.getContext('2d');
  const shape = () => { g.beginPath(); g.moveTo(22, 26); g.quadraticCurveTo(256, 62, 490, 26); g.ellipse(256, 26, 234, 214, 0, 0, Math.PI); g.closePath(); };
  shape(); g.fillStyle = '#4b1418'; g.fill();
  g.save(); shape(); g.clip();
  g.fillStyle = '#ffffff'; g.beginPath(); g.moveTo(0, 0); g.lineTo(512, 0); g.lineTo(512, 58); g.quadraticCurveTo(256, 118, 0, 58); g.closePath(); g.fill();
  g.fillStyle = '#e46f6a'; g.beginPath(); g.ellipse(256, 250, 150, 92, 0, 0, Math.PI * 2); g.fill();
  g.restore();
  shape(); g.lineWidth = 10; g.strokeStyle = '#3a0f12'; g.stroke();
  const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4;
  _mouthMat = new THREE.MeshStandardMaterial({ map: tex, alphaTest: 0.5, roughness: 0.55, polygonOffset: true, polygonOffsetFactor: -2 });
  return _mouthMat;
}
function mesh(geo, material, { cast = true, receive = true } = {}) {
  const m = new THREE.Mesh(geo, material); m.castShadow = cast; m.receiveShadow = receive; return m;
}
const box = (w, h, d) => new THREE.BoxGeometry(w, h, d);
const rbox = (w, h, d, r = 0.03) => new RoundedBoxGeometry(w, h, d, 2, r);
const cyl = (rt, rb, h, s = 10) => new THREE.CylinderGeometry(rt, rb, h, s);
const sph = (r, w = 14, h = 10) => new THREE.SphereGeometry(r, w, h);
const ico = (r, d = 1) => new THREE.IcosahedronGeometry(r, d);
function at(obj, x, y, z, parent) { obj.position.set(x, y, z); if (parent) parent.add(obj); return obj; }
function shade(hex, l) { const c = new THREE.Color(hex); c.offsetHSL(0, 0, l); return '#' + c.getHexString(); }

// Bend a flat shape so it hugs a sphere of radius R (for mouth / decals on the head).
function curve(geo, R) {
  const p = geo.attributes.position;
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i); p.setZ(i, p.getZ(i) + Math.sqrt(Math.max(0, R * R - x * x - y * y)) - R); }
  geo.computeVertexNormals(); return geo;
}

// Gradient sky dome.
function skyDome(top, bottom, r = 90) {
  const m = new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false,
    uniforms: { top: { value: new THREE.Color(top) }, bottom: { value: new THREE.Color(bottom) } },
    vertexShader: 'varying vec3 vp; void main(){ vp = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }',
    fragmentShader: 'uniform vec3 top; uniform vec3 bottom; varying vec3 vp; void main(){ float k = smoothstep(-0.05, 0.55, vp.y); gl_FragColor = vec4(mix(bottom, top, k), 1.0); }',
  });
  const s = new THREE.Mesh(new THREE.SphereGeometry(r, 24, 12), m); s.renderOrder = -1; return s;
}

function sunLight(color, intensity, pos, size, mapSize = 2048) {
  const l = new THREE.DirectionalLight(color, intensity);
  l.position.copy(pos); l.castShadow = true;
  l.shadow.mapSize.set(mapSize, mapSize);
  const c = l.shadow.camera; c.left = -size; c.right = size; c.top = size; c.bottom = -size; c.near = 0.5; c.far = 60;
  l.shadow.bias = -0.0004; l.shadow.normalBias = 0.02; l.shadow.radius = 4;
  return l;
}

// ---------- characters ----------
// A wooden-mannequin person: rounded features, visible joints, t-shirt. Root sits at the feet, facing +z.
function makePerson(o = {}) {
  const { skin = '#a86a42', hair = 'afro', hairColor = '#121212', shirt = '#1b1b1d', pants = '#2c3850', shoes = '#262626',
    mustache = false, backpack = null, clipboard = false, seed = 1, pupil = '#2b1a10' } = o;
  const r = rng(seed);
  const M = {
    skin: mat(skin, { rough: 0.55 }), joint: mat(shade(skin, -0.07), { rough: 0.45 }),
    shirt: mat(shirt, { rough: 0.92 }), pants: mat(pants, { rough: 0.9 }), shoes: mat(shoes, { rough: 0.6 }),
    hair: mat(hairColor, { rough: 0.62 }), white: mat('#fbfbf8', { rough: 0.25, flat: false }), pupil: mat(pupil, { rough: 0.2, flat: false }),
    black: mat('#0b0b0b', { rough: 0.2, flat: false }), brow: mat(hair === 'afro' ? '#140d08' : shade(hairColor, -0.05), { rough: 0.6 }),
    mouth: dbl(mat('#5b1a1c', { rough: 0.7, flat: false })), teeth: dbl(mat('#ffffff', { rough: 0.35, flat: false })), tongue: dbl(mat('#e0706a', { rough: 0.6, flat: false })),
    cheek: mat('#ff7f86', { rough: 0.9, flat: false, opacity: 0.42 }),
  };
  const root = new THREE.Group();
  const body = at(new THREE.Group(), 0, 0, 0, root);
  const P = { root, body, legs: [], arms: [] };

  // legs
  for (const s of [-1, 1]) {
    const hip = at(new THREE.Group(), 0.1 * s, 0.86, 0, body);
    at(mesh(cyl(0.08, 0.07, 0.44, 9), M.pants), 0, -0.22, 0, hip);
    const knee = at(new THREE.Group(), 0, -0.44, 0, hip);
    at(mesh(sph(0.068, 9, 7), M.pants), 0, 0, 0, knee);
    at(mesh(cyl(0.068, 0.06, 0.4, 9), M.pants), 0, -0.2, 0, knee);
    at(mesh(rbox(0.13, 0.08, 0.26, 0.03), M.shoes), 0, -0.38, 0.045, knee);
    P.legs.push({ hip, knee });
  }
  // pelvis + torso (t-shirt)
  const pelvis = at(mesh(cyl(0.19, 0.18, 0.18, 10), M.pants), 0, 0.9, 0, body); pelvis.scale.z = 0.72;
  const torso = at(mesh(cyl(0.205, 0.195, 0.58, 10), M.shirt), 0, 1.22, 0, body); torso.scale.z = 0.7;
  const chest = at(mesh(sph(0.205, 10, 6), M.shirt), 0, 1.44, 0, body); chest.scale.set(1.08, 0.38, 0.72);
  P.torso = torso;
  // neck
  at(mesh(cyl(0.058, 0.064, 0.13, 8), M.skin), 0, 1.55, 0, body);
  // arms
  for (const s of [-1, 1]) {
    const sh = at(new THREE.Group(), 0.24 * s, 1.43, 0, body);
    at(mesh(sph(0.088, 10, 8), M.shirt), 0, 0, 0, sh);
    at(mesh(cyl(0.088, 0.082, 0.2, 9), M.shirt), 0, -0.08, 0, sh);
    at(mesh(cyl(0.047, 0.043, 0.2, 8), M.skin), 0, -0.22, 0, sh);
    const elbow = at(new THREE.Group(), 0, -0.33, 0, sh);
    at(mesh(sph(0.052, 10, 8), M.joint), 0, 0, 0, elbow);
    at(mesh(cyl(0.043, 0.037, 0.24, 8), M.skin), 0, -0.13, 0, elbow);
    const wrist = at(new THREE.Group(), 0, -0.265, 0, elbow);
    at(mesh(sph(0.036, 8, 6), M.joint), 0, 0, 0, wrist);
    const hand = at(mesh(rbox(0.088, 0.11, 0.036, 0.016), M.skin), 0, -0.07, 0, wrist);
    const thumb = at(mesh(cyl(0.015, 0.014, 0.055, 6), M.skin), -0.05 * s, -0.045, 0.01, wrist); thumb.rotation.z = 0.6 * s;
    P.arms.push({ sh, elbow, wrist, hand, s });
  }
  // head
  const neck = at(new THREE.Group(), 0, 1.57, 0, body);
  const head = at(new THREE.Group(), 0, 0.25, 0, neck);
  P.neck = neck; P.head = head;
  const R = 0.26;
  const skull = at(mesh(new THREE.IcosahedronGeometry(R, 3), M.skin), 0, 0, 0, head); skull.scale.set(1, 1.05, 0.97);
  const onHead = (x, y, z, k = 1) => { const d = V(x, y, z).normalize(); return V(d.x * R * k, d.y * R * 1.05 * k, d.z * R * 0.97 * k); };
  const place = (obj, dir, k = 1) => { obj.position.copy(onHead(...dir, k)); obj.lookAt(onHead(...dir, k).multiplyScalar(3)); head.add(obj); return obj; };
  // ears
  for (const s of [-1, 1]) { const e = at(mesh(sph(0.058, 10, 8), M.skin), 0.255 * s, -0.02, -0.01, head); e.scale.set(0.45, 1, 0.8); }
  // eyes
  P.eyes = [];
  for (const s of [-1, 1]) {
    const eye = place(new THREE.Group(), [0.34 * s, 0.07, 0.94], 0.93);
    const white = at(mesh(sph(0.066, 18, 14), M.white, { cast: false }), 0, 0, 0, eye); white.scale.z = 0.62;
    const iris = at(mesh(sph(0.042, 16, 12), M.pupil, { cast: false }), 0, -0.004, 0.026, eye); iris.scale.z = 0.5;
    const pup = at(mesh(sph(0.024, 12, 10), M.black, { cast: false }), 0, -0.004, 0.044, eye); pup.scale.z = 0.4;
    at(mesh(sph(0.011, 8, 6), M.white, { cast: false }), 0.012, 0.012, 0.052, eye);
    P.eyes.push(eye);
  }
  // eyebrows (arches)
  P.brows = [];
  for (const s of [-1, 1]) {
    const g = new THREE.TorusGeometry(0.058, 0.0135, 6, 12, Math.PI * 0.62);
    const b = mesh(g, M.brow, { cast: false }); b.rotation.z = Math.PI * 0.19;
    const holder = place(new THREE.Group(), [0.35 * s, 0.4, 0.87], 1.0); holder.add(b); b.position.y = -0.045;
    holder.rotation.z += -0.12 * s;
    P.brows.push(holder);
  }
  // nose
  place(mesh(sph(0.033, 10, 8), mat(shade(skin, -0.04), { rough: 0.5 }), { cast: false }), [0, -0.07, 1], 1.0).scale.set(1.15, 0.85, 0.8);
  // cheeks
  for (const s of [-1, 1]) { const c = place(mesh(sph(0.048, 12, 8), M.cheek, { cast: false }), [0.56 * s, -0.2, 0.8], 0.985); c.scale.set(1, 0.72, 0.2); }
  // mouth: big open grin (drawn texture on a curved patch) that opens wider when talking
  const mouth = place(new THREE.Group(), [0, -0.33, 0.94], 1.0);
  const mg = curve(new THREE.PlaneGeometry(0.2, 0.1, 20, 10), R * 1.0); mg.translate(0, 0, 0.004);
  at(mesh(mg, mouthMat(), { cast: false }), 0, 0, 0, mouth);
  P.mouth = mouth;
  if (mustache) { const m = place(mesh(new THREE.CapsuleGeometry(0.014, 0.06, 4, 8), M.hair, { cast: false }), [0, -0.2, 1], 1.0); m.rotation.z = Math.PI / 2; }

  // hair
  if (hair === 'afro' || hair === 'curly' || hair === 'grey') {
    const curly = hair !== 'afro';
    const centre = curly ? V(0, 0.07, -0.02) : V(0, 0.1, -0.05);
    const radii = curly ? V(0.275, 0.28, 0.285) : V(0.37, 0.335, 0.355);
    const tilt = curly ? 0.25 : 0.35, spread = curly ? 1.18 : 1.42;
    const axis = V(0, Math.cos(tilt), -Math.sin(tilt));
    const N = curly ? 520 : 300, pts = [];
    for (let i = 0; i < N; i++) {
      const y = 1 - (2 * (i + 0.5)) / N, rr = Math.sqrt(1 - y * y), th = i * 2.39996;
      const d = V(Math.cos(th) * rr, y, Math.sin(th) * rr);
      if (d.dot(axis) > Math.cos(spread)) pts.push(d);
    }
    const im = new THREE.InstancedMesh(ico(1, 1), M.hair, pts.length); im.castShadow = true; im.receiveShadow = true;
    const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler();
    pts.forEach((d, i) => {
      const s = curly ? 0.045 + r() * 0.018 : 0.07 + r() * 0.022;
      const p = V(d.x * radii.x, d.y * radii.y, d.z * radii.z).add(centre);
      e.set(r() * 6, r() * 6, r() * 6); q.setFromEuler(e);
      m4.compose(p, q, V(s, s, s)); im.setMatrixAt(i, m4);
    });
    head.add(im);
    // inner cap so no skin shows between the curls
    const cap = mesh(new THREE.SphereGeometry(1, 20, 12, 0, Math.PI * 2, 0, spread * 0.97), M.hair);
    cap.scale.copy(radii).multiplyScalar(0.9); cap.position.copy(centre); cap.rotation.x = -tilt; head.add(cap);
  } else if (hair === 'short') {
    const cap = mesh(new THREE.SphereGeometry(R * 1.04, 18, 10, 0, Math.PI * 2, 0, 1.25), M.hair);
    cap.rotation.x = -0.45; cap.position.y = 0.02; cap.scale.set(1, 1.05, 0.98); head.add(cap);
  }

  if (backpack) {
    const bp = at(mesh(rbox(0.36, 0.42, 0.18, 0.05), mat(backpack, { rough: 0.7 })), 0, 1.2, -0.21, body);
    at(mesh(rbox(0.26, 0.16, 0.06, 0.03), mat(shade(backpack, -0.08), { rough: 0.7 })), 0, -0.1, -0.1, bp);
    for (const s of [-1, 1]) { const st = at(mesh(box(0.05, 0.46, 0.03), mat(shade(backpack, -0.12))), 0.13 * s, 1.22, 0.15, body); st.rotation.x = -0.12; }
  }
  if (clipboard) {
    const cb = at(mesh(box(0.2, 0.27, 0.015), mat('#a0703f', { rough: 0.6 })), 0.02, -0.1, 0.035, P.arms[0].wrist);
    at(mesh(box(0.17, 0.22, 0.004), mat('#fafafa')), 0, -0.015, 0.009, cb);
    cb.rotation.x = -0.6;
  }
  rest(P);
  return P;
}

function rest(P) {
  P.mouth.scale.set(1, 0.62, 1);
  P.body.position.set(0, 0, 0); P.body.rotation.set(0, 0, 0);
  for (const a of P.arms) { a.sh.rotation.set(0, 0, 0.1 * a.s); a.elbow.rotation.set(-0.12, 0, 0); a.wrist.rotation.set(0, a.s * 1.4, 0); }
  for (const l of P.legs) { l.hip.rotation.set(0, 0, 0); l.knee.rotation.set(0, 0, 0); }
  P.neck.rotation.set(0, 0, 0); P.head.rotation.set(0, 0, 0);
  for (const e of P.eyes) e.scale.set(1, 1, 1);
  for (const b of P.brows) b.position.y = b.userData.y0 ?? (b.userData.y0 = b.position.y);
}
function idle(P, t, k = 1) {
  P.body.position.y = Math.sin(t * 2.1) * 0.006 * k;
  P.neck.rotation.y = Math.sin(t * 0.7) * 0.06 * k;
  P.neck.rotation.z = Math.sin(t * 0.53 + 1) * 0.035 * k;
  for (const a of P.arms) { a.sh.rotation.z = a.s * (0.1 + Math.sin(t * 1.3 + a.s) * 0.015 * k); }
}
function blink(P, t, offset = 0) {
  const k = (t + offset) % 3.4; const b = k < 0.14 ? Math.sin((k / 0.14) * Math.PI) : 0;
  for (const e of P.eyes) e.scale.y = 1 - 0.9 * b;
}
function talk(P, amp) { P.mouth.scale.y = 0.45 + amp * 0.75; P.mouth.scale.x = 1 - amp * 0.06; }
function walk(P, phase, k = 1) {
  const s = Math.sin(phase);
  P.legs[0].hip.rotation.x = s * 0.55 * k; P.legs[1].hip.rotation.x = -s * 0.55 * k;
  P.legs[0].knee.rotation.x = Math.max(0, -Math.cos(phase)) * 0.7 * k; P.legs[1].knee.rotation.x = Math.max(0, Math.cos(phase)) * 0.7 * k;
  P.arms[0].sh.rotation.x = -s * 0.5 * k; P.arms[1].sh.rotation.x = s * 0.5 * k;
  P.body.position.y = Math.abs(Math.cos(phase)) * 0.035 * k;
}
function wave(P, t, k = 1, side = 1) { // side 1 = right arm (index 1)
  const a = P.arms[side === 1 ? 1 : 0];
  a.sh.rotation.z = a.s * lerp(0.1, 2.55, k);
  a.sh.rotation.x = lerp(0, -0.15, k);
  a.elbow.rotation.z = a.s * (Math.sin(t * 9) * 0.35 + 0.25) * k;
  a.elbow.rotation.x = lerp(-0.12, 0, k);
  a.wrist.rotation.y = lerp(a.s * 1.4, 0, k);
}

// ---------- renderer ----------
const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1); renderer.setSize(W, H);
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.05;
document.getElementById('stage').prepend(renderer.domElement);

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(38, W / H, 0.05, 200);
const composer = new EffectComposer(renderer, new THREE.WebGLRenderTarget(W, H, { samples: 4, type: THREE.HalfFloatType }));
composer.addPass(new RenderPass(scene, camera));
if (USE_AO) {
  const ao = new GTAOPass(scene, camera, W, H);
  ao.updateGtaoMaterial({ radius: 0.35, distanceExponent: 1.4, thickness: 1.2, scale: 1.0, samples: 12 });
  ao.blendIntensity = 0.85;
  composer.addPass(ao);
}
composer.addPass(new OutputPass());

const sets = {};
function newSet(name) { const g = new THREE.Group(); g.visible = false; scene.add(g); sets[name] = g; return g; }

// ================= SET 1: ROOM (narrator talks to camera) =================
const room = newSet('room');
const R_ = {};
{
  room.add(new THREE.HemisphereLight('#fff3e2', '#7a5a40', 1.15));
  const key = sunLight('#ffd7a6', 2.6, V(-3.2, 4.8, 3.6), 4); room.add(key); room.add(key.target);
  const fill = new THREE.DirectionalLight('#bcd4ff', 0.5); fill.position.set(4, 2, 3); room.add(fill);
  const lampL = new THREE.PointLight('#ffb35c', 3.0, 4, 1.6); lampL.position.set(-1.05, 1.95, -1.4); room.add(lampL);
  // floor planks
  for (let i = 0; i < 12; i++) at(mesh(box(0.5, 0.1, 9), mat(i % 2 ? '#b9824f' : '#c38b56', { rough: 0.7 })), -3 + i * 0.5 + 0.25, -0.05, 2, room);
  const rug = at(mesh(cyl(1.25, 1.25, 0.02, 10), mat('#7d8f7a', { rough: 1 })), 0, 0.01, 0.2, room); rug.scale.z = 0.6;
  // back wall with wainscot
  at(mesh(box(8, 5, 0.12), mat('#eadcc4', { rough: 0.95 })), 0, 2.5, -2.35, room);
  at(mesh(box(8, 0.95, 0.06), mat('#c9b291', { rough: 0.9 })), 0, 0.475, -2.27, room);
  at(mesh(box(8, 0.05, 0.09), mat('#f4ecdf')), 0, 0.97, -2.26, room);
  at(mesh(box(8, 0.14, 0.08), mat('#f4ecdf')), 0, 0.07, -2.26, room);
  // sofa behind narrator
  const sofa = at(new THREE.Group(), 0.15, 0, -1.75, room);
  const sm = mat('#5f7f9c', { rough: 0.95 });
  at(mesh(rbox(2.2, 0.42, 0.75, 0.07), sm), 0, 0.33, 0, sofa);
  at(mesh(rbox(2.2, 0.55, 0.22, 0.07), sm), 0, 0.78, -0.28, sofa);
  for (const s of [-1, 1]) at(mesh(rbox(0.22, 0.38, 0.75, 0.07), sm), 1.1 * s, 0.6, 0, sofa);
  for (const s of [-1, 1]) at(mesh(rbox(0.95, 0.14, 0.6, 0.06), mat('#6b8ba8', { rough: 0.95 })), 0.5 * s, 0.6, 0.04, sofa);
  at(mesh(rbox(0.34, 0.34, 0.12, 0.05), mat('#e4a44a', { rough: 0.9 })), -0.7, 0.86, -0.12, sofa).rotation.z = 0.2;
  // floor lamp (left)
  const lamp = at(new THREE.Group(), -1.05, 0, -1.4, room);
  at(mesh(cyl(0.16, 0.18, 0.04, 10), mat('#2a2a2a', { rough: 0.4 })), 0, 0.02, 0, lamp);
  at(mesh(cyl(0.018, 0.018, 1.7, 6), mat('#2a2a2a', { rough: 0.4 })), 0, 0.87, 0, lamp);
  at(mesh(cyl(0.16, 0.26, 0.32, 10, 1), mat('#fff1d6', { emissive: '#ffcf8a', ei: 0.9, rough: 0.9 })), 0, 1.82, 0, lamp);
  // plant (right)
  const plant = at(new THREE.Group(), 1.15, 0, -1.6, room);
  at(mesh(cyl(0.2, 0.15, 0.36, 8), mat('#d8cfc0', { rough: 0.7 })), 0, 0.18, 0, plant);
  const leafM = [mat('#4f8a4a'), mat('#3f7a3e'), mat('#62a15a')];
  for (let i = 0; i < 9; i++) { const l = at(mesh(new THREE.ConeGeometry(0.09, 0.62, 4), leafM[i % 3]), Math.cos(i * 2.4) * 0.1, 0.62, Math.sin(i * 2.4) * 0.1, plant); l.rotation.set(Math.sin(i * 2.4) * 0.5, 0, -Math.cos(i * 2.4) * 0.5); }
  // shelf with books (right, high)
  const shelf = at(new THREE.Group(), 0.95, 1.95, -2.2, room);
  at(mesh(box(0.9, 0.05, 0.25), mat('#8a5a35')), 0, 0, 0, shelf);
  const bookC = ['#c44d3a', '#2f5f8a', '#e0b04a', '#4c8a5c', '#7a4a8a'];
  for (let i = 0; i < 5; i++) { const h = 0.22 + (i % 3) * 0.04; at(mesh(box(0.07, h, 0.19), mat(bookC[i])), -0.3 + i * 0.08, h / 2 + 0.025, 0, shelf); }
  at(mesh(ico(0.07, 0), mat('#e8e2d6')), 0.25, 0.1, 0, shelf);
  // wall clock (top right)
  const clock = at(new THREE.Group(), 0.62, 2.72, -2.27, room);
  at(mesh(cyl(0.34, 0.34, 0.06, 24), mat('#2d2d2d', { rough: 0.4 })), 0, 0, 0, clock).rotation.x = Math.PI / 2;
  at(mesh(cyl(0.3, 0.3, 0.065, 24), mat('#fbf7ee', { rough: 0.6 })), 0, 0, 0.005, clock).rotation.x = Math.PI / 2;
  for (let i = 0; i < 12; i++) { const a = (i / 12) * Math.PI * 2; at(mesh(box(0.018, i % 3 ? 0.04 : 0.07, 0.01), mat('#2d2d2d')), Math.sin(a) * 0.25, Math.cos(a) * 0.25, 0.04, clock).rotation.z = -a; }
  const hourP = at(new THREE.Group(), 0, 0, 0.045, clock), minP = at(new THREE.Group(), 0, 0, 0.05, clock);
  at(mesh(box(0.028, 0.15, 0.01), mat('#1a1a1a')), 0, 0.065, 0, hourP);
  at(mesh(box(0.018, 0.23, 0.01), mat('#1a1a1a')), 0, 0.1, 0, minP);
  at(mesh(cyl(0.022, 0.022, 0.02, 10), mat('#d23b30')), 0, 0, 0.06, clock).rotation.x = Math.PI / 2;
  R_.hourP = hourP; R_.minP = minP;
  // wall calendar (top left) with tear-off pages
  const cal = at(new THREE.Group(), -0.62, 2.55, -2.27, room);
  at(mesh(box(0.42, 0.52, 0.02), mat('#fbfaf6')), 0, 0, 0, cal);
  at(mesh(box(0.42, 0.13, 0.025), mat('#d6453a')), 0, 0.2, 0.002, cal);
  for (let r = 0; r < 4; r++) for (let c = 0; c < 5; c++) at(mesh(box(0.05, 0.04, 0.005), mat(r === 1 && c === 2 ? '#d6453a' : '#c9c2b5')), -0.14 + c * 0.07, 0.07 - r * 0.075, 0.013, cal);
  R_.pages = [];
  for (let i = 0; i < 7; i++) {
    const pv = at(new THREE.Group(), 0, 0.135, 0.02 + i * 0.002, cal);
    const pg = at(mesh(box(0.4, 0.38, 0.004), mat(i % 2 ? '#fffdf8' : '#f6f1e6'), { cast: false }), 0, -0.19, 0, pv);
    at(mesh(box(0.2, 0.06, 0.003), mat('#bdb5a6'), { cast: false }), 0, 0.05, 0.003, pg);
    pv.visible = false; R_.pages.push(pv);
  }
  // picture frame (left, low)
  const fr = at(new THREE.Group(), -0.95, 1.4, -2.27, room);
  at(mesh(box(0.42, 0.32, 0.03), mat('#3b2b20')), 0, 0, 0, fr);
  at(mesh(box(0.36, 0.26, 0.01), mat('#9cc7e0', { rough: 1 })), 0, 0, 0.016, fr);
  at(mesh(new THREE.ConeGeometry(0.1, 0.12, 4), mat('#5c8f5a')), -0.06, -0.06, 0.02, fr).rotation.y = 0.78;
  at(mesh(new THREE.ConeGeometry(0.08, 0.09, 4), mat('#6fa26a')), 0.08, -0.075, 0.02, fr).rotation.y = 0.78;
  // the lightbulb idea that pops above his head
  const bulb = at(new THREE.Group(), 0.3, 2.52, 0.05, room);
  at(mesh(ico(0.1, 1), mat('#ffe27a', { emissive: '#ffd23a', ei: 1.6, rough: 0.3 })), 0, 0.05, 0, bulb);
  at(mesh(cyl(0.045, 0.04, 0.07, 8), mat('#9a9a9a', { rough: 0.3, metal: 0.6 })), 0, -0.1, 0, bulb);
  const bulbLight = new THREE.PointLight('#ffd66b', 0, 2.5, 1.5); bulb.add(bulbLight);
  R_.bulb = bulb; R_.bulbLight = bulbLight;
  R_.narrator = makePerson({ seed: 11 });
  room.add(R_.narrator.root);
}

// ================= SET 2: THE STUDY (1,865 people) =================
const study = newSet('study');
const S_ = {};
{
  study.add(skyDome('#9cc6e4', '#eef0ea'));
  study.add(new THREE.HemisphereLight('#ffffff', '#b9a98f', 1.1));
  const sun = sunLight('#fff1dc', 2.4, V(7, 14, 9), 14, 4096); study.add(sun); study.add(sun.target);
  at(mesh(cyl(34, 34, 0.2, 40), mat('#e8dfcd', { rough: 1 })), 0, -0.1, 0, study);
  // researchers in the middle
  S_.r1 = makePerson({ skin: '#e8c3a0', hair: 'short', hairColor: '#5b3b26', shirt: '#f3f3f1', pants: '#3b3f48', clipboard: true, seed: 21, pupil: '#3a5f7d' });
  S_.r2 = makePerson({ skin: '#d9a77f', hair: 'short', hairColor: '#2b2b2b', shirt: '#f3f3f1', pants: '#41352c', clipboard: true, seed: 22 });
  at(S_.r1.root, -0.38, 0, 0, study); at(S_.r2.root, 0.38, 0, 0.05, study);
  S_.r1.root.rotation.y = 0.25; S_.r2.root.rotation.y = -0.25;
  // the crowd: one instanced mesh per body part, placed on a sunflower spiral so it grows outward
  const N = 1865, r = rng(7);
  const bodyGeo = cyl(0.1, 0.13, 0.42, 7); bodyGeo.translate(0, 0.21, 0);
  const headGeo = ico(0.115, 1); headGeo.translate(0, 0.55, 0);
  const hairGeo = new THREE.SphereGeometry(0.122, 10, 6, 0, Math.PI * 2, 0, 1.3); hairGeo.translate(0, 0.565, -0.01);
  const mk = g => { const m = new THREE.InstancedMesh(g, new THREE.MeshStandardMaterial({ roughness: 0.85, flatShading: true }), N); m.castShadow = true; m.receiveShadow = true; m.instanceMatrix.setUsage(THREE.DynamicDrawUsage); study.add(m); return m; };
  S_.bodies = mk(bodyGeo); S_.heads = mk(headGeo); S_.hairs = mk(hairGeo);
  const shirts = ['#e4572e', '#2e86ab', '#f3a712', '#4c956c', '#8e5572', '#3d5a80', '#ee6c4d', '#29335c', '#a4243b', '#6a994e', '#f2cc8f', '#577590'];
  const skins = ['#f1c9a5', '#e0ac85', '#c68863', '#a86a42', '#7d4a2d', '#5a3420'];
  const hairs = ['#1b1b1b', '#3b2416', '#6b4423', '#a36a3a', '#d9b26a'];
  S_.people = [];
  for (let i = 0; i < N; i++) {
    const rad = 1.05 + 0.245 * Math.sqrt(i), th = i * 2.39996;
    const age = 16 + Math.floor(r() * 65);
    const p = { x: Math.cos(th) * rad + (r() - 0.5) * 0.08, z: Math.sin(th) * rad + (r() - 0.5) * 0.08, rot: r() * 6.28, sc: 0.9 + r() * 0.25, age, old: age >= 50,
      shirt: new THREE.Color(shirts[Math.floor(r() * shirts.length)]), skin: new THREE.Color(skins[Math.floor(r() * skins.length)]),
      hair: new THREE.Color(age >= 50 ? (r() < 0.5 ? '#d8d8d8' : '#b5b5b5') : hairs[Math.floor(r() * hairs.length)]) };
    S_.people.push(p);
  }
  S_.fade = new THREE.Color('#d9d2c2');
}

// ================= SET 3: CHILDHOOD (first day of school) =================
const child = newSet('child');
const C_ = {};
{
  child.add(skyDome('#5fb4ea', '#d8f0fb'));
  child.add(new THREE.HemisphereLight('#e8f6ff', '#6b8f4e', 1.15));
  const sun = sunLight('#fff3d6', 2.7, V(5, 9, 6), 9); child.add(sun); child.add(sun.target);
  // rolling low-poly ground
  const gg = new THREE.PlaneGeometry(70, 70, 34, 34); gg.rotateX(-Math.PI / 2);
  const gp = gg.attributes.position, rr = rng(3);
  for (let i = 0; i < gp.count; i++) { const x = gp.getX(i), z = gp.getZ(i); const d = Math.max(0, Math.hypot(x * 0.55, (z + 5) * 0.7) - 6); gp.setY(i, d > 0 ? Math.min(3, d * 0.12) * (0.6 + rr() * 0.8) : 0); }
  gg.computeVertexNormals();
  at(mesh(gg, mat('#7cc25a', { rough: 1 })), 0, 0, 0, child);
  // path and school yard
  at(mesh(box(1.4, 0.02, 13), mat('#e9d6a8', { rough: 1 })), 0, 0.01, -5.5, child);
  at(mesh(box(7, 0.02, 1.8), mat('#e9d6a8', { rough: 1 })), 0, 0.012, -10.8, child);
  // school
  const sc = at(new THREE.Group(), 0, 0, -12.5, child);
  const brick = mat('#c75a43', { rough: 0.9 }), trim = mat('#f5efe4', { rough: 0.7 }), roofM = mat('#465166', { rough: 0.8 });
  at(mesh(box(6.4, 2.7, 2.2), brick), 0, 1.35, 0, sc);
  at(mesh(box(6.6, 0.16, 2.4), trim), 0, 2.75, 0, sc);
  const roofShape = new THREE.Shape(); roofShape.moveTo(-1.45, 0); roofShape.lineTo(1.45, 0); roofShape.lineTo(0, 1.15); roofShape.lineTo(-1.45, 0);
  const roofGeo = new THREE.ExtrudeGeometry(roofShape, { depth: 6.8, bevelEnabled: false }); roofGeo.translate(0, 0, -3.4); roofGeo.rotateY(Math.PI / 2);
  at(mesh(roofGeo, roofM), 0, 2.82, 0, sc);
  const tower = at(new THREE.Group(), 0, 2.6, 1.0, sc);
  at(mesh(box(1.5, 2.1, 0.5), brick), 0, 0.6, 0, tower);
  at(mesh(new THREE.ConeGeometry(1.08, 0.75, 4), roofM), 0, 2.02, 0, tower).rotation.y = Math.PI / 4;
  const cf = at(mesh(cyl(0.34, 0.34, 0.06, 20), trim), 0, 1.05, 0.26, tower); cf.rotation.x = Math.PI / 2;
  at(mesh(box(0.04, 0.24, 0.02), mat('#222')), 0, 1.13, 0.3, tower);
  at(mesh(box(0.16, 0.04, 0.02), mat('#222')), 0.07, 1.05, 0.3, tower);
  at(mesh(box(1.0, 1.4, 0.12), mat('#2f5d8a', { rough: 0.5 })), 0, 0.7, 1.11, sc);
  at(mesh(box(1.2, 0.12, 0.2), trim), 0, 1.45, 1.12, sc);
  at(mesh(box(1.8, 0.12, 0.7), mat('#d9d2c4')), 0, 0.06, 1.4, sc);
  const winM = mat('#9fd6f5', { rough: 0.2, emissive: '#6fb6e0', ei: 0.25 });
  for (const x of [-2.5, -1.6, 1.6, 2.5]) for (const y of [0.95, 2.05]) { at(mesh(box(0.62, 0.62, 0.1), trim), x, y, 1.1, sc); at(mesh(box(0.5, 0.5, 0.12), winM), x, y, 1.12, sc); }
  // flag
  at(mesh(cyl(0.03, 0.03, 3.6, 6), mat('#cfcfcf', { metal: 0.5, rough: 0.3 })), 3.6, 1.8, 0.8, sc);
  C_.flag = at(mesh(box(0.7, 0.42, 0.02), mat('#e14b3b')), 3.95, 3.3, 0.8, sc);
  // trees and bushes
  const treeAt = (x, z, s, c) => { const g = at(new THREE.Group(), x, 0, z, child); at(mesh(cyl(0.09 * s, 0.13 * s, 1.0 * s, 6), mat('#7a5233')), 0, 0.5 * s, 0, g); at(mesh(ico(0.62 * s, 0), mat(c)), 0, 1.35 * s, 0, g); at(mesh(ico(0.45 * s, 0), mat(shade(c, 0.05))), 0.25 * s, 1.75 * s, 0.1 * s, g); return g; };
  treeAt(-4.4, -11.2, 1.6, '#4f9a45'); treeAt(4.8, -10.8, 1.4, '#5aa84a'); treeAt(-3.0, -3.2, 1.1, '#62ad50'); treeAt(3.3, -2.6, 1.2, '#4f9a45'); treeAt(-7, -15, 2.2, '#478f3f'); treeAt(7.5, -15.5, 2, '#5aa84a');
  for (const [x, z] of [[-1.3, -9.2], [1.4, -9.0], [-2.2, -1.2], [2.0, -0.6], [-1.6, -5.0], [1.8, -4.6]]) at(mesh(ico(0.35, 0), mat('#5aa84a')), x, 0.22, z, child);
  // picket fence
  for (let i = 0; i < 14; i++) for (const s of [-1, 1]) { const x = s * (1.0 + i * 0.32); if (Math.abs(x) > 4.7) continue; at(mesh(box(0.07, 0.5, 0.04), trim), x, 0.25, -9.7, child); }
  for (const s of [-1, 1]) at(mesh(box(3.7, 0.05, 0.03), trim), s * 2.85, 0.36, -9.7, child);
  // clouds
  const cloudM = mat('#ffffff', { rough: 1, emissive: '#ffffff', ei: 0.75 });
  for (const [x, y, z, s] of [[-3.2, 6.2, -22, 1.6], [3.2, 7.4, -26, 2.0], [-0.5, 9.0, -30, 1.5], [5.5, 5.4, -20, 1.2]]) { const g = at(new THREE.Group(), x, y, z, child); for (let i = 0; i < 4; i++) at(mesh(ico(0.6 * s * (1 - i * 0.12), 0), cloudM, { cast: false }), (i - 1.5) * 0.65 * s, (i % 2) * 0.2 * s, 0, g); }
  // kids
  C_.kid = makePerson({ shirt: '#f2b632', pants: '#3b5a8a', shoes: '#c84a3a', backpack: '#d8443a', seed: 31 });
  C_.kid.root.scale.setScalar(0.6); C_.kid.neck.scale.setScalar(1.32);
  child.add(C_.kid.root);
  C_.friend = makePerson({ skin: '#ecc7a8', hair: 'curly', hairColor: '#5c3a22', shirt: '#3e9b6c', pants: '#4a4a58', shoes: '#2f6fb0', backpack: '#2f6fb0', seed: 32, pupil: '#4a3020' });
  C_.friend.root.scale.setScalar(0.6); C_.friend.neck.scale.setScalar(1.32);
  child.add(C_.friend.root);
  // balloons
  C_.balloons = [];
  const bc = ['#e8463a', '#f2b632', '#3a8ee8', '#4cb86a', '#ee6fa8', '#f07c2a', '#8a5ad8'];
  for (let i = 0; i < 7; i++) {
    const g = new THREE.Group();
    const b = at(mesh(sph(0.2, 10, 8), mat(bc[i], { rough: 0.25 })), 0, 0, 0, g); b.scale.y = 1.2;
    at(mesh(new THREE.ConeGeometry(0.04, 0.06, 6), mat(bc[i])), 0, -0.25, 0, g).rotation.x = Math.PI;
    at(mesh(cyl(0.004, 0.004, 0.9, 3), mat('#eeeeee'), { cast: false }), 0, -0.72, 0, g);
    child.add(g); g.userData = { x: -1.6 + i * 0.53 + Math.sin(i * 3) * 0.15, z: -2.6 - (i % 3) * 0.35, d: i * 0.13, ph: i * 1.7 };
    C_.balloons.push(g);
  }
  // memory cards (all different = unique memories)
  C_.cards = [];
  const cardCols = ['#ff6b5a', '#ffb43a', '#4fb8ff', '#58c97a', '#c77dff', '#ff7fb6', '#2ec4b6', '#ffd23f', '#6a8dff', '#ff8c42'];
  const icons = iconShapes();
  for (let i = 0; i < 40; i++) {
    const g = new THREE.Group();
    at(mesh(rbox(0.5, 0.6, 0.03, 0.012), mat('#fbfaf5', { rough: 0.6 })), 0, 0, 0, g);
    const col = cardCols[i % cardCols.length];
    at(mesh(box(0.42, 0.42, 0.01), mat(col, { rough: 0.7, emissive: col, ei: 0.15 })), 0, 0.045, 0.016, g);
    const ic = at(mesh(new THREE.ShapeGeometry(icons[i % icons.length]), mat('#ffffff', { rough: 0.6 }), { cast: false }), 0, 0.045, 0.023, g);
    ic.scale.setScalar(0.13);
    child.add(g); g.visible = false; C_.cards.push(g);
  }
}

function iconShapes() {
  const star = new THREE.Shape(); for (let i = 0; i <= 10; i++) { const a = (i / 10) * Math.PI * 2 + Math.PI / 2, r = i % 2 ? 0.45 : 1; const x = Math.cos(a) * r, y = Math.sin(a) * r; i ? star.lineTo(x, y) : star.moveTo(x, y); }
  const heart = new THREE.Shape(); heart.moveTo(0, -0.9); heart.bezierCurveTo(-1.2, -0.1, -0.9, 0.95, 0, 0.45); heart.bezierCurveTo(0.9, 0.95, 1.2, -0.1, 0, -0.9);
  const sun = new THREE.Shape(); for (let i = 0; i <= 24; i++) { const a = (i / 24) * Math.PI * 2, r = i % 2 ? 0.62 : 0.95; const x = Math.cos(a) * r, y = Math.sin(a) * r; i ? sun.lineTo(x, y) : sun.moveTo(x, y); }
  const house = new THREE.Shape(); house.moveTo(-0.8, -0.8); house.lineTo(0.8, -0.8); house.lineTo(0.8, 0.15); house.lineTo(0, 0.9); house.lineTo(-0.8, 0.15); house.lineTo(-0.8, -0.8);
  const tri = new THREE.Shape(); tri.moveTo(-0.9, -0.7); tri.lineTo(0.9, -0.7); tri.lineTo(0, 0.9); tri.lineTo(-0.9, -0.7);
  const circ = new THREE.Shape(); circ.absarc(0, 0, 0.8, 0, Math.PI * 2, false);
  const bolt = new THREE.Shape(); bolt.moveTo(0.2, 1); bolt.lineTo(-0.6, -0.1); bolt.lineTo(-0.05, -0.1); bolt.lineTo(-0.3, -1); bolt.lineTo(0.6, 0.15); bolt.lineTo(0.05, 0.15); bolt.lineTo(0.2, 1);
  return [star, heart, sun, house, tri, circ, bolt];
}

// ================= SET 4: ADULT ROUTINE (diorama apartment) =================
const adult = newSet('adult');
const A_ = {};
{
  adult.add(skyDome('#2a3346', '#151a24'));
  A_.hemi = new THREE.HemisphereLight('#dfe8ff', '#4a3b30', 0.9); adult.add(A_.hemi);
  A_.sun = sunLight('#fff0d8', 2.2, V(3.5, 6, 5), 4.5); adult.add(A_.sun); adult.add(A_.sun.target);
  A_.lamp = new THREE.PointLight('#ffb766', 0, 5, 1.5); A_.lamp.position.set(-0.4, 1.3, -1.0); adult.add(A_.lamp);
  const floorM = mat('#b78656', { rough: 0.75 }), wallB = mat('#9db1c6', { rough: 0.95 }), wallL = mat('#8ca1b8', { rough: 0.95 }), base = mat('#3a3f4b', { rough: 0.9 });
  at(mesh(box(4.0, 0.25, 3.4), base), 0, -0.2, 0, adult);
  for (let i = 0; i < 8; i++) at(mesh(box(0.5, 0.06, 3.4), mat(i % 2 ? '#b07f50' : '#bc8b5a', { rough: 0.75 })), -1.75 + i * 0.5, -0.04, 0, adult);
  at(mesh(box(4.0, 2.7, 0.12), wallB), 0, 1.35, -1.76, adult);
  at(mesh(box(0.12, 2.7, 3.4), wallL), -2.06, 1.35, -0.06, adult);
  at(mesh(box(4.0, 0.1, 0.06), mat('#eef1f4')), 0, 0.05, -1.68, adult);
  const rug = at(mesh(cyl(0.85, 0.85, 0.02, 10), mat('#c9a46a', { rough: 1 })), 0.25, 0.0, 0.35, adult); rug.scale.z = 0.7;
  // window above the bed (colour follows the time of day)
  const win = at(new THREE.Group(), -1.15, 1.75, -1.69, adult);
  at(mesh(box(0.95, 0.75, 0.05), mat('#f2f2ef')), 0, 0, 0, win);
  A_.glass = new THREE.MeshStandardMaterial({ color: '#9fd3ff', emissive: '#9fd3ff', emissiveIntensity: 0.9, roughness: 0.3 });
  at(mesh(box(0.83, 0.63, 0.04), A_.glass, { cast: false }), 0, 0, 0.012, win);
  at(mesh(box(0.04, 0.63, 0.05), mat('#f2f2ef')), 0, 0, 0.02, win); at(mesh(box(0.83, 0.04, 0.05), mat('#f2f2ef')), 0, 0, 0.02, win);
  // bed
  const bed = at(new THREE.Group(), -1.2, 0, -0.65, adult);
  at(mesh(box(1.05, 0.3, 2.0), mat('#8a5a35')), 0, 0.15, 0, bed);
  at(mesh(box(1.05, 0.75, 0.1), mat('#7a4d2c')), 0, 0.37, -1.0, bed);
  at(mesh(rbox(0.98, 0.16, 1.92, 0.05), mat('#f4f1ea', { rough: 0.9 })), 0, 0.38, 0, bed);
  at(mesh(rbox(0.6, 0.12, 0.32, 0.05), mat('#ffffff', { rough: 0.9 })), 0, 0.51, -0.75, bed);
  A_.blanket = at(mesh(rbox(1.02, 0.12, 1.35, 0.05), mat('#4f6fae', { rough: 0.95 })), 0, 0.5, 0.3, bed);
  A_.bed = bed;
  // nightstand
  at(mesh(box(0.38, 0.45, 0.35), mat('#8a5a35')), -0.4, 0.225, -1.5, adult);
  at(mesh(cyl(0.07, 0.1, 0.2, 8), mat('#fff1d6', { emissive: '#ffcf8a', ei: 0.6 })), -0.4, 0.6, -1.5, adult);
  // desk + monitor + chair
  const desk = at(new THREE.Group(), 0.62, 0, -1.42, adult);
  at(mesh(box(1.15, 0.06, 0.6), mat('#d7c3a3')), 0, 0.76, 0, desk);
  for (const [x, z] of [[-0.52, -0.25], [0.52, -0.25], [-0.52, 0.25], [0.52, 0.25]]) at(mesh(box(0.05, 0.76, 0.05), mat('#4a4a4a')), x, 0.38, z, desk);
  at(mesh(box(0.62, 0.38, 0.04), mat('#222')), 0, 1.12, -0.15, desk);
  A_.screen = new THREE.MeshStandardMaterial({ color: '#7fb6ff', emissive: '#7fb6ff', emissiveIntensity: 0.8 });
  at(mesh(box(0.56, 0.32, 0.01), A_.screen, { cast: false }), 0, 1.12, -0.127, desk);
  at(mesh(box(0.05, 0.16, 0.05), mat('#333')), 0, 0.86, -0.18, desk);
  at(mesh(box(0.4, 0.02, 0.14), mat('#ececec')), 0, 0.8, 0.08, desk);
  at(mesh(cyl(0.05, 0.04, 0.1, 8), mat('#e2554a')), 0.42, 0.84, 0.05, desk);
  const chair = at(new THREE.Group(), 0.62, 0, -0.72, adult);
  at(mesh(rbox(0.48, 0.08, 0.46, 0.03), mat('#2f3440')), 0, 0.46, 0, chair);
  at(mesh(rbox(0.48, 0.5, 0.07, 0.03), mat('#2f3440')), 0, 0.76, 0.22, chair);
  at(mesh(cyl(0.03, 0.03, 0.42, 6), mat('#555')), 0, 0.22, 0, chair);
  at(mesh(cyl(0.24, 0.24, 0.03, 5), mat('#555')), 0, 0.02, 0, chair);
  // door
  const doorP = at(new THREE.Group(), 1.92, 0, -1.68, adult);
  at(mesh(box(0.12, 2.1, 0.08), mat('#f2f2ef')), 0.06, 1.05, 0, doorP);
  at(mesh(box(0.12, 2.1, 0.08), mat('#f2f2ef')), -0.84, 1.05, 0, doorP);
  at(mesh(box(0.98, 0.1, 0.08), mat('#f2f2ef')), -0.39, 2.1, 0, doorP);
  at(mesh(box(0.78, 2.02, 0.02), mat('#1b2130')), -0.39, 1.01, -0.03, doorP);
  const hinge = at(new THREE.Group(), 0.0, 0, 0.0, doorP);
  const door = at(mesh(box(0.8, 2.02, 0.06), mat('#9a6b42')), -0.4, 1.01, 0.03, hinge);
  at(mesh(sph(0.035), mat('#d9b44a', { metal: 0.6, rough: 0.3 })), -0.32, -0.0, 0.05, door);
  A_.hinge = hinge;
  // wall clock above desk
  const clock = at(new THREE.Group(), 0.62, 2.12, -1.69, adult);
  at(mesh(cyl(0.24, 0.24, 0.05, 24), mat('#2d2d2d')), 0, 0, 0, clock).rotation.x = Math.PI / 2;
  at(mesh(cyl(0.21, 0.21, 0.055, 24), mat('#fbf7ee')), 0, 0, 0.004, clock).rotation.x = Math.PI / 2;
  A_.hourP = at(new THREE.Group(), 0, 0, 0.035, clock); A_.minP = at(new THREE.Group(), 0, 0, 0.04, clock);
  at(mesh(box(0.022, 0.1, 0.008), mat('#1a1a1a')), 0, 0.045, 0, A_.hourP); at(mesh(box(0.014, 0.16, 0.008), mat('#1a1a1a')), 0, 0.07, 0, A_.minP);
  // plant
  at(mesh(cyl(0.14, 0.11, 0.26, 8), mat('#d8cfc0')), 1.75, 0.13, 0.9, adult);
  at(mesh(ico(0.26, 0), mat('#4f8a4a')), 1.75, 0.45, 0.9, adult);
  A_.me = makePerson({ seed: 41 });
  A_.me.root.scale.setScalar(0.82);
  adult.add(A_.me.root);
  // grey, identical memory cards
  A_.cards = [];
  const icons = iconShapes();
  for (let i = 0; i < 22; i++) {
    const g = new THREE.Group();
    at(mesh(rbox(0.42, 0.5, 0.025, 0.01), mat('#e9e9e6', { rough: 0.7 })), 0, 0, 0, g);
    at(mesh(box(0.35, 0.35, 0.01), mat('#9aa0a8', { rough: 0.8 })), 0, 0.04, 0.014, g);
    const ic = at(mesh(new THREE.ShapeGeometry(icons[3]), mat('#d9dce0'), { cast: false }), 0, 0.04, 0.02, g); ic.scale.setScalar(0.1);
    adult.add(g); g.visible = false; A_.cards.push(g);
  }
}

// ---------- timeline ----------
const SHOTS = [
  { id: 'intro', start: 0, end: 6.72, set: 'room' },
  { id: 'science', start: 6.72, end: 10.42, set: 'room' },
  { id: 'study', start: 10.42, end: 21.5, set: 'study' },
  { id: 'interesting', start: 21.5, end: 23.56, set: 'room' },
  { id: 'school', start: 23.56, end: 29.92, set: 'child' },
  { id: 'memories', start: 29.92, end: 35.32, set: 'child' },
  { id: 'routine', start: 35.32, end: 42.6, set: 'adult' },
  { id: 'blend', start: 42.6, end: 47.98, set: 'adult' },
  { id: 'outro', start: 47.98, end: DURATION, set: 'room' },
];
const shotAt = t => SHOTS.find(s => t >= s.start && t < s.end) || SHOTS[SHOTS.length - 1];

let AMP = [];
const ampAt = t => AMP[Math.min(AMP.length - 1, Math.max(0, Math.round(t * FPS)))] || 0;

function camSet(pos, target, fov = 38) { camera.position.copy(pos); camera.lookAt(target); camera.fov = fov; camera.updateProjectionMatrix(); }

// ----- room shots -----
function updateRoom(t, shot) {
  const P = R_.narrator; rest(P); idle(P, t); blink(P, t, 0.4);
  const amp = ampAt(t); talk(P, amp);
  // hands gesture a little with the voice
  const g = Math.sin(t * 2.3) * 0.5 + 0.5;
  P.arms[0].elbow.rotation.x = -0.25 - amp * 0.55 * g; P.arms[1].elbow.rotation.x = -0.25 - amp * 0.55 * (1 - g);
  P.arms[0].sh.rotation.x = -0.08 - amp * 0.15 * g; P.arms[1].sh.rotation.x = -0.08 - amp * 0.15 * (1 - g);
  for (const a of P.arms) a.wrist.rotation.y = a.s * 0.9;
  P.neck.rotation.x = Math.sin(t * 3.1) * 0.03 * amp;

  // clock: normal speed, except a crazy spin on "disappear in the blink of an eye"
  let spin = t * 0.08;
  if (shot.id === 'intro') spin += easeInOut(range(t, 4.7, 6.3)) * 40;
  R_.minP.rotation.z = -(spin * 12 + 1.2); R_.hourP.rotation.z = -(spin + 3.9);
  // calendar pages fly off in the blink
  R_.pages.forEach((pv, i) => {
    const k = shot.id === 'intro' ? range(t, 4.85 + i * 0.16, 5.55 + i * 0.16) : 0;
    pv.visible = k > 0 && k < 1;
    pv.rotation.x = -easeOut(k) * 2.2; pv.position.set(0.15 * k * (i % 2 ? 1 : -1), 0.135 + k * 0.5, 0.02 + i * 0.002 + k * 0.6);
    pv.rotation.z = k * (i % 2 ? 0.8 : -0.8);
  });
  // idea bulb
  const bk = shot.id === 'science' ? pop(range(t, 8.55, 8.95)) * (1 - range(t, 10.0, 10.3)) : 0;
  R_.bulb.visible = bk > 0.01; R_.bulb.scale.setScalar(Math.max(0.001, bk)); R_.bulb.rotation.z = Math.sin(t * 4) * 0.08; R_.bulbLight.intensity = bk * 2.5;
  if (shot.id === 'science') { // points up at the idea
    const k = ease(range(t, 8.4, 8.8)) * (1 - ease(range(t, 9.8, 10.2)));
    const a = P.arms[1]; a.sh.rotation.z = a.s * lerp(0.1, 2.3, k); a.elbow.rotation.z = a.s * 0.5 * k; a.wrist.rotation.y = lerp(a.s * 0.9, 0, k);
    P.neck.rotation.z += -0.12 * k; P.neck.rotation.x += -0.12 * k;
  }
  if (shot.id === 'interesting') { // lean in, eyebrows up
    const k = ease(range(t, 21.6, 22.3));
    P.body.rotation.x = 0.13 * k; P.body.position.z = 0.08 * k;
    for (const b of P.brows) b.position.y = b.userData.y0 + 0.025 * k;
  }
  if (shot.id === 'outro') {
    const k = ease(range(t, 50.8, 51.4)) * (1 - ease(range(t, 53.4, 54.0)));
    for (const a of P.arms) { a.sh.rotation.z = a.s * lerp(0.1, 0.55, k); a.elbow.rotation.x = lerp(a.elbow.rotation.x, -1.0, k); a.wrist.rotation.y = lerp(a.s * 0.9, a.s * 0.3, k); }
  }

  const lt = t - shot.start, d = shot.end - shot.start, k = ease(lt / d);
  if (shot.id === 'intro') camSet(lerpV(V(0.35, 1.62, 4.7), V(0.12, 1.58, 3.7), k), V(0, 1.6, 0), 40);
  if (shot.id === 'science') camSet(lerpV(V(-0.55, 1.85, 2.75), V(-0.4, 1.86, 2.45), k), V(0.05, 1.85, 0), 38);
  if (shot.id === 'interesting') camSet(lerpV(V(0.3, 1.86, 2.75), V(0.08, 1.84, 2.25), easeOut(lt / d)), V(0, 1.8, 0), 38);
  if (shot.id === 'outro') camSet(lerpV(V(0.0, 1.62, 3.9), V(0.15, 1.65, 3.2), k), V(0, 1.6, 0), 40);
}

// ----- study shot -----
const m4 = new THREE.Matrix4(), q4 = new THREE.Quaternion(), e4 = new THREE.Euler(), tmpC = new THREE.Color();
function updateStudy(t, shot) {
  for (const [P, off] of [[S_.r1, 0], [S_.r2, 1.3]]) {
    rest(P); idle(P, t + off); blink(P, t, off);
    const a = P.arms[0]; a.sh.rotation.x = -0.75; a.elbow.rotation.x = -0.9; a.wrist.rotation.y = 0; a.wrist.rotation.x = 0.2;
    const b = P.arms[1]; b.sh.rotation.x = -0.45; b.elbow.rotation.x = -1.2 + Math.sin(t * 6 + off) * 0.12; b.wrist.rotation.y = 0;
    P.neck.rotation.x = 0.25; P.mouth.scale.y = 0.4;
  }
  const count = 1865 * easeInOut(range(t, 13.95, 16.6));
  const oldK = ease(range(t, 17.3, 18.0));
  S_.people.forEach((p, i) => {
    const appear = clamp(count - i, 0, 1) > 0 ? pop(clamp((count - i) / 60)) : 0;
    const lift = p.old ? oldK * (0.08 + Math.abs(Math.sin(t * 5 + i)) * 0.06) : 0;
    const s = Math.max(0.0001, appear * p.sc * (p.old ? 1 + oldK * 0.12 : 1));
    e4.set(0, p.rot, 0); q4.setFromEuler(e4);
    m4.compose(V(p.x, lift, p.z), q4, V(s, s, s));
    S_.bodies.setMatrixAt(i, m4); S_.heads.setMatrixAt(i, m4); S_.hairs.setMatrixAt(i, m4);
    const f = p.old ? 0 : oldK * 0.78;
    S_.bodies.setColorAt(i, tmpC.copy(p.shirt).lerp(S_.fade, f));
    S_.heads.setColorAt(i, tmpC.copy(p.skin).lerp(S_.fade, f));
    S_.hairs.setColorAt(i, tmpC.copy(p.hair).lerp(S_.fade, f));
  });
  for (const m of [S_.bodies, S_.heads, S_.hairs]) { m.instanceMatrix.needsUpdate = true; m.instanceColor.needsUpdate = true; }
  // camera: close on the researchers, then crane up as the crowd grows
  const k1 = easeInOut(range(t, 13.7, 17.0));
  const close = lerpV(V(0.15, 1.75, 5.2), V(0.45, 1.7, 4.4), range(t, 10.42, 13.7));
  const high = lerpV(V(0, 10.5, 14.5), V(-4.2, 8.2, 12.5), ease(range(t, 17.0, 21.5)));
  const pos = lerpV(close, high, k1);
  const tgt = lerpV(V(0, 1.35, 0), V(0, 0, -1.2), k1);
  camSet(pos, tgt, lerp(38, 42, k1));
}

// ----- childhood shots -----
function updateChild(t, shot) {
  const K = C_.kid, F = C_.friend;
  rest(K); rest(F); blink(K, t, 1.1); blink(F, t, 2.2);
  K.mouth.scale.y = 0.8; F.mouth.scale.y = 0.8;
  C_.flag.rotation.y = Math.sin(t * 3) * 0.15;
  // kid walks in from the right, turns and waves (first day of school photo)
  const wk = range(t, 23.56, 26.0);
  const kx = lerp(2.4, 0.3, easeOut(wk)) ;
  K.root.position.set(kx, 0, -1.6);
  if (t < 26.0) { walk(K, t * 9.5, 1 - range(t, 25.6, 26.0)); K.root.rotation.y = -Math.PI / 2; }
  K.root.rotation.y = lerp(-Math.PI / 2, 0, ease(range(t, 25.75, 26.3)));
  if (t >= 26.0) { idle(K, t); wave(K, t, ease(range(t, 26.25, 26.6)) * (1 - ease(range(t, 29.3, 29.8)))); }
  // friend runs in from the left at "new friendships"
  const fk = range(t, 27.2, 28.2);
  F.root.position.set(lerp(-2.8, -0.45, easeOut(fk)), 0, -1.75);
  F.root.visible = t > 27.15;
  if (t < 28.2) { walk(F, t * 12, 1 - range(t, 27.95, 28.2)); F.root.rotation.y = Math.PI / 2; }
  F.root.rotation.y = lerp(Math.PI / 2, 0.15, ease(range(t, 28.0, 28.45)));
  if (t >= 28.2) { idle(F, t + 1); wave(F, t + 0.4, ease(range(t, 28.4, 28.75)) * (1 - ease(range(t, 29.4, 29.9))), -1); }
  // balloons on "exciting experiences"
  C_.balloons.forEach((b, i) => {
    const u = b.userData, k = range(t, 28.35 + u.d, 31.6 + u.d);
    b.visible = k > 0 && k < 1;
    b.position.set(u.x + Math.sin(t * 1.3 + u.ph) * 0.12 * k, 0.55 + k * 5.5, u.z);
    b.rotation.z = Math.sin(t * 1.7 + u.ph) * 0.12;
  });

  if (shot.id === 'school') {
    const k = ease(range(t, 23.56, 29.92));
    camSet(lerpV(V(0.55, 0.85, 3.1), V(0.1, 0.8, 2.45), k), lerpV(V(0.9, 1.25, -2.2), V(0, 1.2, -2.0), k), 40);
    for (const c of C_.cards) c.visible = false;
    return;
  }
  // memories: unique, colourful cards pour out of his head and trail far into the sky
  K.neck.rotation.x = -0.35 * ease(range(t, 29.95, 30.6));
  F.neck.rotation.x = -0.3 * ease(range(t, 30.2, 30.9)); F.neck.rotation.y = 0.25;
  const headP = V(0.3, 1.45, -1.6);
  C_.cards.forEach((c, i) => {
    const t0 = 30.15 + i * 0.115, k = range(t, t0, t0 + 0.75);
    c.visible = k > 0;
    const u = i / (C_.cards.length - 1);
    const target = V(Math.sin(u * Math.PI * 3.2) * 1.7 * (1 - u * 0.25) + 0.2, 2.05 + u * 3.4 + Math.sin(i * 1.7) * 0.2, -1.4 - u * 10.5);
    const e = easeOut(k);
    const p = lerpV(headP, target, e); p.y += Math.sin(e * Math.PI) * 0.6;
    c.position.copy(p);
    c.scale.setScalar(Math.max(0.001, pop(clamp(k * 1.6)) * (0.7 + u * 0.9)));
    c.lookAt(camera.position); c.rotation.z += Math.sin(i * 2.1 + t * 1.2) * 0.12;
  });
  const k = easeInOut(range(t, 29.92, 35.32));
  const pos = lerpV(V(0.4, 1.35, 1.5), V(1.0, 2.0, 4.8), k);
  camSet(pos, lerpV(V(0.3, 1.55, -1.6), V(0.1, 2.9, -6.0), k), lerp(40, 46, k));
  for (const c of C_.cards) if (c.visible) { c.lookAt(camera.position); }
}

// ----- adult shots -----
const DAYS = ['MONDAY', 'TUESDAY', 'WEDNESDAY', 'THURSDAY', 'FRIDAY', 'SATURDAY', 'SUNDAY'];
const MONTHS = ['JANUARY', 'FEBRUARY', 'MARCH', 'APRIL', 'MAY', 'JUNE', 'JULY', 'AUGUST', 'SEPTEMBER', 'OCTOBER', 'NOVEMBER', 'DECEMBER'];
// Where he is in the daily loop: 0 sleep, 1 wake, 2 work, 3 home.
function routine(t) {
  if (t < 38.55) return { st: 0, day: 0, sky: lerp(0.0, 0.12, range(t, 36, 38.55)), cyc: 0 };
  if (t < 39.25) return { st: 1, day: 0, sky: 0.25, cyc: 0 };
  if (t < 40.25) return { st: 2, day: 0, sky: 0.5, cyc: 0 };
  if (t < 40.9) return { st: 3, day: 0, sky: 0.75, cyc: 0 };
  const tau = Math.min(t, 42.6) - 40.9;
  const cyc = 0.75 + 0.9 * tau + 1.15 * tau * tau * tau; // speeds up
  const f = cyc % 1;
  return { st: Math.floor(f * 4), day: Math.floor(cyc + 0.25), sky: f, cyc };
}
function skyColor(f) { // f: 0 night, .25 morning, .5 day, .75 evening
  const stops = [['#1d2b4f', 0], ['#ffc48a', 0.22], ['#9fd3ff', 0.4], ['#9fd3ff', 0.62], ['#ff9a57', 0.78], ['#1d2b4f', 0.95], ['#1d2b4f', 1]];
  for (let i = 0; i < stops.length - 1; i++) if (f <= stops[i + 1][1]) return new THREE.Color(stops[i][0]).lerp(new THREE.Color(stops[i + 1][0]), (f - stops[i][1]) / (stops[i + 1][1] - stops[i][1]));
  return new THREE.Color(stops[0][0]);
}
function updateAdult(t, shot) {
  const P = A_.me; rest(P); blink(P, t, 0.7);
  P.mouth.scale.set(0.7, 0.16, 1); // no big grin any more
  const r = shot.id === 'routine' ? routine(t) : { st: -1, sky: 0.82, day: 0, cyc: 0 };
  const sc = skyColor(r.sky);
  A_.glass.color.copy(sc); A_.glass.emissive.copy(sc);
  const dayLight = clamp(1 - Math.abs(r.sky - 0.5) * 2.4, 0, 1);
  A_.sun.intensity = 0.6 + dayLight * 2.0; A_.sun.color.copy(new THREE.Color('#ffe6c8').lerp(new THREE.Color('#9fb6ff'), 1 - dayLight));
  A_.hemi.intensity = 0.55 + dayLight * 0.5;
  A_.lamp.intensity = (1 - dayLight) * 2.2;
  if (shot.id === 'blend') { A_.sun.intensity = 1.6; A_.hemi.intensity = 0.95; A_.lamp.intensity = 2.0; }
  A_.screen.emissiveIntensity = r.st === 2 || shot.id === 'blend' ? 1.0 : 0.15;
  const spin = shot.id === 'routine' ? (r.cyc ? r.cyc * 6.28 : (t - 35.32) * 0.6) : (t - 42.6) * 4 + 20;
  A_.minP.rotation.z = -spin * 12; A_.hourP.rotation.z = -spin;
  A_.hinge.rotation.y = r.st === 3 ? (r.cyc ? -1.1 : -1.1 * (1 - ease(range(t, 40.5, 40.9)))) : 0;
  P.root.rotation.set(0, 0, 0);
  A_.blanket.position.y = 0.5; A_.blanket.scale.y = 1;
  if (r.st === 0) { // asleep in bed
    P.root.position.set(-1.2, 0.6, 0.25); P.root.rotation.x = -Math.PI / 2;
    for (const a of P.arms) { a.sh.rotation.z = a.s * 0.05; }
    for (const e of P.eyes) e.scale.y = 0.08;
    P.body.position.y = Math.sin(t * 1.6) * 0.008;
    A_.blanket.position.y = 0.66; A_.blanket.scale.y = 2.2;
  } else if (r.st === 1) { // wake up, stretch
    P.root.position.set(-0.45, 0, -0.2);
    const k = r.cyc ? 1 : ease(range(t, 38.6, 38.95));
    for (const a of P.arms) { a.sh.rotation.z = a.s * lerp(0.1, 2.75, k); a.elbow.rotation.z = a.s * 0.3 * k; a.wrist.rotation.y = 0; }
    for (const e of P.eyes) e.scale.y = 0.45;
    P.mouth.scale.set(0.6, 0.7 + Math.sin(t * 6) * 0.15, 1); // yawn
  } else if (r.st === 2) { // at the desk, back to us
    P.root.position.set(0.62, -0.15, -0.68); P.root.rotation.y = Math.PI;
    for (const l of P.legs) { l.hip.rotation.x = -Math.PI / 2; l.knee.rotation.x = Math.PI / 2; }
    for (const a of P.arms) { a.sh.rotation.x = -0.85; a.elbow.rotation.x = -0.65 + Math.sin(t * 14 + a.s) * 0.06; a.wrist.rotation.y = 0; a.wrist.rotation.x = 1.2; }
  } else if (r.st === 3) { // home again, tired
    P.root.position.set(1.2, 0, -0.75); P.root.rotation.y = -0.3;
    P.neck.rotation.x = 0.3; for (const e of P.eyes) e.scale.y = 0.55;
    P.body.rotation.x = 0.06;
  } else { // blend: standing in the middle of the room, looking up at the memories
    idle(P, t, 0.6);
    P.root.position.set(0.25, 0, 0.35);
    P.neck.rotation.x = -0.32 * ease(range(t, 42.7, 43.3));
    for (const e of P.eyes) e.scale.y = Math.min(e.scale.y, 0.8);
  }
  // grey, identical memory cards stack up into one and fade
  A_.cards.forEach((c, i) => {
    const t0 = 42.95 + i * 0.17, k = shot.id === 'blend' ? range(t, t0, t0 + 0.55) : 0;
    const gone = range(t, 46.6, 47.3);
    c.visible = k > 0 && gone < 1;
    const from = V(0.25, 1.55, 0.35), to = V(0.25 + Math.sin(i) * 0.03 * (1 - range(t, 44.6, 45.6)), 2.2, 0.45 + i * 0.004);
    const p = lerpV(from, to, easeOut(k)); p.y += Math.sin(k * Math.PI) * 0.25;
    c.position.copy(p);
    c.scale.setScalar(Math.max(0.001, pop(clamp(k * 1.5)) * (1 - ease(gone))));
    c.lookAt(camera.position);
    c.rotation.z += (1 - easeOut(k)) * (i % 2 ? 0.6 : -0.6);
  });
  if (shot.id === 'routine') {
    const k = ease(range(t, 35.32, 42.6));
    camSet(lerpV(V(2.1, 3.6, 8.2), V(1.6, 3.1, 7.2), k), V(0.22, 0.95, -0.55), 40);
  } else {
    const k = easeInOut(range(t, 42.6, 47.98));
    camSet(lerpV(V(1.0, 2.0, 5.0), V(0.65, 2.0, 3.9), k), lerpV(V(0.2, 1.75, 0.2), V(0.25, 1.85, 0.35), k), 40);
  }
}

// ---------- overlays ----------
const $ = id => document.getElementById(id);
const el = { topSmall: $('topSmall'), topBig: $('topBig'), stat: $('stat'), statLabel: $('statLabel'), statValue: $('statValue'), statDesc: $('statDesc'), statRule: $('statRule').firstElementChild, title: $('title'), caption: $('caption'), flash: $('flash'), canvas: renderer.domElement };
const fmt = n => Math.round(n).toLocaleString('en-US');
const hhmm = mins => { mins = ((Math.floor(mins) % 1440) + 1440) % 1440; return String(Math.floor(mins / 60)).padStart(2, '0') + ':' + String(mins % 60).padStart(2, '0'); };

// caption chunks: [start, end, text with *red* words]
const CAPS = [
  [7.0, 7.9, 'Well, believe it or not,'], [7.9, 10.3, 'there is actually *science* behind this.'],
  [10.54, 12.1, 'A *2010* study by researchers'], [12.1, 13.9, 'William Friedman and Steve Janssen'],
  [13.9, 16.55, 'surveyed *1,865 people*'], [16.55, 18.15, 'and found that *older people*'],
  [18.15, 19.4, 'were more likely to feel like'], [19.4, 21.45, 'the past 10 years had *flown by.*'],
  [21.95, 23.5, "But here's where it gets *interesting.*"],
  [23.62, 24.45, "When we're young,"], [24.45, 26.25, 'almost everything is a *first.*'],
  [26.3, 27.45, 'Your *first* day of school,'], [27.45, 28.33, '*new* friendships,'], [28.33, 29.95, 'and *exciting* experiences.'],
  [29.98, 31.65, 'Your brain creates tons'], [31.65, 32.9, 'of *unique memories,*'], [32.9, 34.1, 'making those years feel *longer*'], [34.1, 35.3, 'when you look back.'],
  [35.32, 36.82, 'But as you get *older,*'], [36.82, 38.5, 'life becomes more *repetitive.*'],
  [38.52, 39.22, 'You wake up,'], [39.22, 40.22, 'go to school or work,'], [40.22, 40.88, 'come home,'], [40.88, 42.8, 'and do it all *over again.*'],
  [42.9, 44.68, 'Your memories start *blending together,*'], [44.68, 46.38, 'making entire months and years'], [46.38, 47.95, 'feel like they *disappeared.*'],
  [48.0, 49.38, 'So the truth is,'], [49.38, 50.84, "time *isn't* actually speeding up."], [50.84, 52.15, 'Your brain is just'], [52.15, 54.4, 'experiencing it *differently.*'],
];
const capHTML = s => s.replace(/\*(.+?)\*/g, '<span class="red">$1</span>');
let lastCap = null;

function updateOverlay(t, shot) {
  // title card
  const tk = range(t, 0.15, 0.6) * (1 - range(t, 6.2, 6.7));
  el.title.style.opacity = tk; el.title.style.transform = `translateY(${(1 - ease(range(t, 0.15, 0.8))) * 24}px)`;
  // captions
  const c = CAPS.find(c => t >= c[0] && t < c[1]);
  if (c !== lastCap) { el.caption.innerHTML = c ? capHTML(c[2]) : ''; lastCap = c; }
  if (c) { const k = ease(range(t, c[0], c[0] + 0.14)); el.caption.style.opacity = k; el.caption.style.transform = `translateY(${(1 - k) * 16}px)`; }

  // top clock + stat block
  let top = '', big = '', label = '', value = '', desc = '', bar = 0;
  const id = shot.id;
  if (id === 'intro' || id === 'science' || id === 'interesting') {
    top = 'TUESDAY · AGE 24';
    let mins = 19 * 60 + 42 + t / 6;
    big = id === 'intro' && t > 4.8 && t < 6.3 ? hhmm(mins + Math.floor((t - 4.8) * 997)) : hhmm(mins);
    label = 'FIRSTS THIS YEAR'; value = '2'; desc = 'new experiences so far'; bar = 0.04;
  } else if (id === 'study') {
    top = 'FRIEDMAN & JANSSEN'; big = '2010';
    const n = 1865 * easeInOut(range(t, 13.95, 16.6));
    label = 'PEOPLE SURVEYED'; value = fmt(n); desc = 'ages 16 to 80'; bar = n / 1865;
  } else if (id === 'school' || id === 'memories') {
    top = 'MONDAY · AGE 6'; big = hhmm(8 * 60 + 12 + (t - 23.56) / 3);
    let n = 0;
    for (const w of [25.46, 26.34, 27.48, 28.48]) if (t >= w) n++;
    if (id === 'memories') n = 4 + Math.floor(clamp((t - 30.15) / (C_.cards.length * 0.115), 0, 1) * 143);
    label = 'FIRSTS THIS YEAR'; value = fmt(n); desc = 'new experiences so far'; bar = Math.min(1, n / 147);
  } else if (id === 'routine') {
    const r = routine(t);
    top = DAYS[r.day % 7] + ' · AGE 24';
    const st = r.st, f = r.cyc ? (r.cyc % 1) : 0;
    big = r.cyc ? hhmm(f * 1440 + 360) : hhmm([4 * 60 + (t - 35.32) * 40, 7 * 60, 9 * 60 + (t - 39.25) * 60, 18 * 60 + 30][st]);
    const days = r.cyc ? 1 + Math.pow(r.cyc - 0.75, 2.6) * 22 : 1;
    label = 'DAYS ON REPEAT'; value = fmt(Math.min(days, 365)); desc = 'wake · work · home · sleep'; bar = Math.min(1, days / 365);
  } else if (id === 'blend') {
    const m = Math.floor((t - 42.6) * 3.4);
    top = MONTHS[m % 12]; big = String(2026 + Math.floor(m / 12));
    label = 'FIRSTS THIS YEAR'; value = '<span class="red">2</span>'; desc = 'new experiences so far'; bar = 0.04;
  } else {
    top = 'TUESDAY · AGE 24'; big = hhmm(19 * 60 + 43 + (t - 47.98) / 6);
    label = "TIME'S REAL SPEED"; value = '1<small>×</small>'; desc = 'it never changed'; bar = 1;
  }
  el.topSmall.textContent = top; el.topBig.textContent = big;
  el.statLabel.textContent = label; el.statValue.innerHTML = value; el.statDesc.textContent = desc;
  el.statRule.style.width = (clamp(bar) * 100).toFixed(1) + '%';
  el.stat.style.opacity = id === 'intro' ? range(t, 0.3, 0.8) : 1;
  // memories go grey in the blending shot
  const grey = id === 'blend' ? ease(range(t, 43.0, 46.5)) : 0;
  el.canvas.style.filter = grey > 0 ? `saturate(${1 - grey * 0.75}) brightness(${1 - grey * 0.05})` : 'none';
  // quick dip to black at the very end
  el.flash.style.opacity = range(t, DURATION - 0.45, DURATION - 0.05);
}

// ---------- frame ----------
const FOGS = { study: new THREE.Fog('#e7ebe6', 16, 42), child: new THREE.Fog('#cfeaf8', 18, 55) };
function renderFrame(t) {
  const shot = shotAt(t);
  for (const [name, g] of Object.entries(sets)) g.visible = name === shot.set;
  scene.fog = FOGS[shot.set] || null;
  if (shot.set === 'room') updateRoom(t, shot);
  if (shot.set === 'study') updateStudy(t, shot);
  if (shot.set === 'child') updateChild(t, shot);
  if (shot.set === 'adult') updateAdult(t, shot);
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
  renderFrame(0); // warm up shaders
  window.ready = true;
})();
