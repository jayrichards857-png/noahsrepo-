// Shared low-poly engine: helpers, the mannequin characters and the renderer.
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { GTAOPass } from 'three/addons/postprocessing/GTAOPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
export { mergeGeometries };
export { THREE };

// ---------- helpers ----------
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const lerp = (a, b, k) => a + (b - a) * k;
export const range = (t, a, b) => clamp((t - a) / (b - a));
export const ease = k => k * k * (3 - 2 * k);
export const easeOut = k => 1 - Math.pow(1 - k, 3);
export const easeInOut = k => (k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2);
export const pop = k => (k <= 0 ? 0 : k >= 1 ? 1 : 1 + 2.2 * Math.pow(k - 1, 3) + 1.2 * Math.pow(k - 1, 2)); // overshoot
export const bump = (t, c, w) => Math.max(0, 1 - Math.abs(t - c) / w);
export function rng(seed) { return () => { seed |= 0; seed = (seed + 0x6D2B79F5) | 0; let x = Math.imul(seed ^ (seed >>> 15), 1 | seed); x = (x + Math.imul(x ^ (x >>> 7), 61 | x)) ^ x; return ((x ^ (x >>> 14)) >>> 0) / 4294967296; }; }
export const V = (x, y, z) => new THREE.Vector3(x, y, z);
export const lerpV = (a, b, k) => a.clone().lerp(b, k);

const matCache = new Map();
export function mat(color, { rough = 0.8, metal = 0, flat = true, emissive = null, ei = 1, opacity = 1 } = {}) {
  const key = [color, rough, metal, flat, emissive, ei, opacity].join('|');
  if (!matCache.has(key)) {
    const m = new THREE.MeshStandardMaterial({ color, roughness: rough, metalness: metal, flatShading: flat });
    if (emissive) { m.emissive = new THREE.Color(emissive); m.emissiveIntensity = ei; }
    if (opacity < 1) { m.transparent = true; m.opacity = opacity; m.depthWrite = false; }
    matCache.set(key, m);
  }
  return matCache.get(key);
}
export const dbl = m => { m.side = THREE.DoubleSide; return m; };
let _mouthMat = null;
export function mouthMat() { // a wide open grin with teeth and tongue, like the reference avatar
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
export function mesh(geo, material, { cast = true, receive = true } = {}) {
  const m = new THREE.Mesh(geo, material); m.castShadow = cast; m.receiveShadow = receive; return m;
}
export const box = (w, h, d) => new THREE.BoxGeometry(w, h, d);
let RSEG = 2; export const setSeg = n => { RSEG = n; };   // lighter boxes for people who only ever stand far away
export const rbox = (w, h, d, r = 0.03) => RSEG === 1 ? (Math.min(w, h, d) < 0.055 ? new THREE.BoxGeometry(w, h, d) : new RoundedBoxGeometry(w, h, d, 1, r)) : new RoundedBoxGeometry(w, h, d, 2, r);
export const cyl = (rt, rb, h, s = 10) => new THREE.CylinderGeometry(rt, rb, h, s);
export const sph = (r, w = 14, h = 10) => new THREE.SphereGeometry(r, w, h);
export const ico = (r, d = 1) => new THREE.IcosahedronGeometry(r, d);
export function at(obj, x, y, z, parent) { obj.position.set(x, y, z); if (parent) parent.add(obj); return obj; }
export function shade(hex, l) { const c = new THREE.Color(hex); c.offsetHSL(0, 0, l); return '#' + c.getHexString(); }

// Bend a flat shape so it hugs a sphere of radius R (for mouth / decals on the head).
export function curve(geo, R) {
  const p = geo.attributes.position;
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i); p.setZ(i, p.getZ(i) + Math.sqrt(Math.max(0, R * R - x * x - y * y)) - R); }
  geo.computeVertexNormals(); return geo;
}

// Gradient sky dome.
export function skyDome(top, bottom, r = 90) {
  const m = new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false,
    uniforms: { top: { value: new THREE.Color(top) }, bottom: { value: new THREE.Color(bottom) } },
    vertexShader: 'varying vec3 vp; void main(){ vp = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }',
    fragmentShader: 'uniform vec3 top; uniform vec3 bottom; varying vec3 vp; void main(){ float k = smoothstep(-0.05, 0.55, vp.y); gl_FragColor = vec4(mix(bottom, top, k), 1.0); }',
  });
  const s = new THREE.Mesh(new THREE.SphereGeometry(r, 24, 12), m); s.renderOrder = -1; return s;
}

export function sunLight(color, intensity, pos, size, mapSize = 2048) {
  const l = new THREE.DirectionalLight(color, intensity);
  l.position.copy(pos); l.castShadow = true;
  l.shadow.mapSize.set(mapSize, mapSize);
  const c = l.shadow.camera; c.left = -size; c.right = size; c.top = size; c.bottom = -size; c.near = 0.5; c.far = 60;
  l.shadow.bias = -0.0004; l.shadow.normalBias = 0.02; l.shadow.radius = 4;
  return l;
}

// ---------- characters ----------
// A wooden-mannequin person: rounded features, visible joints, t-shirt. Root sits at the feet, facing +z.
export function makePerson(o = {}) {
  const { skin = '#a86a42', hair = 'afro', hairColor = '#121212', shirt = '#1b1b1d', pants = '#2c3850', shoes = '#262626',
    mustache = false, backpack = null, clipboard = false, seed = 1, pupil = '#2b1a10', jacket = null, cap = null, browTube = 0.0135, browArc = 0.62, chin = false, bun = false, mask = null } = o;
  const r = rng(seed);
  const M = {
    skin: mat(skin, { rough: 0.55 }), joint: mat(shade(skin, -0.07), { rough: 0.45 }),
    shirt: mat(shirt, { rough: 0.92 }), pants: mat(pants, { rough: 0.9 }), shoes: mat(shoes, { rough: 0.6 }),
    hair: mat(hairColor, { rough: 0.62 }), white: mat('#fbfbf8', { rough: 0.25, flat: false }), pupil: mat(pupil, { rough: 0.2, flat: false }),
    black: mat('#0b0b0b', { rough: 0.2, flat: false }), brow: mat(hair === 'afro' ? '#140d08' : shade(hairColor, -0.05), { rough: 0.6 }),
    mouth: dbl(mat('#5b1a1c', { rough: 0.7, flat: false })), teeth: dbl(mat('#ffffff', { rough: 0.35, flat: false })), tongue: dbl(mat('#e0706a', { rough: 0.6, flat: false })),
    cheek: mat('#ff7f86', { rough: 0.9, flat: false, opacity: 0.42 }),
  };
  M.top = jacket ? mat(jacket, { rough: 0.85 }) : M.shirt; // outer layer
  M.sleeve = jacket ? M.top : M.skin;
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
  const torso = at(mesh(cyl(jacket ? 0.215 : 0.205, jacket ? 0.21 : 0.195, jacket ? 0.62 : 0.58, 10), M.top), 0, jacket ? 1.2 : 1.22, 0, body); torso.scale.z = 0.7;
  const chest = at(mesh(sph(0.205, 10, 6), M.top), 0, 1.44, 0, body); chest.scale.set(jacket ? 1.13 : 1.08, 0.38, jacket ? 0.76 : 0.72);
  if (jacket) { // open jacket: the black tee shows down the front, plus a collar
    at(mesh(box(0.13, 0.5, 0.02), M.shirt), 0, 1.2, 0.148, body);
    for (const s of [-1, 1]) { const c = at(mesh(box(0.1, 0.17, 0.04), M.top), 0.085 * s, 1.47, 0.12, body); c.rotation.set(-0.35, 0, -0.5 * s); }
    for (const s of [-1, 1]) at(mesh(box(0.012, 0.5, 0.025), mat(shade(jacket, -0.1))), 0.07 * s, 1.2, 0.152, body);
  }
  P.torso = torso;
  // neck
  const maskM = mask ? mat(mask, { rough: 1 }) : null;
  at(mesh(cyl(0.058, 0.064, 0.13, 8), maskM || M.skin), 0, 1.55, 0, body);
  // arms
  for (const s of [-1, 1]) {
    const sh = at(new THREE.Group(), 0.24 * s, 1.43, 0, body);
    at(mesh(sph(0.088, 10, 8), M.top), 0, 0, 0, sh);
    at(mesh(cyl(0.088, 0.082, 0.2, 9), M.top), 0, -0.08, 0, sh);
    at(mesh(cyl(jacket ? 0.07 : 0.047, jacket ? 0.064 : 0.043, 0.2, 8), M.sleeve), 0, -0.22, 0, sh);
    const elbow = at(new THREE.Group(), 0, -0.33, 0, sh);
    at(mesh(sph(jacket ? 0.066 : 0.052, 10, 8), jacket ? M.top : M.joint), 0, 0, 0, elbow);
    at(mesh(cyl(jacket ? 0.062 : 0.043, jacket ? 0.056 : 0.037, 0.24, 8), M.sleeve), 0, -0.13, 0, elbow);
    if (jacket) at(mesh(cyl(0.06, 0.06, 0.03, 8), mat(shade(jacket, -0.1))), 0, -0.24, 0, elbow);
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
  for (const s of [-1, 1]) { const e = at(mesh(sph(0.058, 10, 8), maskM || M.skin), 0.255 * s, -0.02, -0.01, head); e.scale.set(0.45, 1, 0.8); }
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
    const g = new THREE.TorusGeometry(0.058, browTube, 6, 12, Math.PI * browArc);
    const b = mesh(g, M.brow, { cast: false }); b.rotation.z = Math.PI * (0.5 - browArc / 2);
    const holder = place(new THREE.Group(), [0.35 * s, 0.4, 0.87], 1.0); holder.add(b); b.position.y = -0.045;
    holder.rotation.z += -0.12 * s;
    P.brows.push(holder);
  }
  // nose
  place(mesh(sph(0.033, 10, 8), maskM || mat(shade(skin, -0.04), { rough: 0.5 }), { cast: false }), [0, -0.07, 1], 1.0).scale.set(1.15, 0.85, 0.8);
  // cheeks
  if (!mask) for (const s of [-1, 1]) { const c = place(mesh(sph(0.048, 12, 8), M.cheek, { cast: false }), [0.56 * s, -0.2, 0.8], 0.985); c.scale.set(1, 0.72, 0.2); }
  if (mask) { // knitted ski mask: one wide opening for the eyes and brows, one for the mouth
    const g = new THREE.IcosahedronGeometry(R, 4).toNonIndexed(), p = g.attributes.position, keep = [];
    for (let i = 0; i < p.count; i += 3) {
      const c = V(0, 0, 0); for (let j = 0; j < 3; j++) c.add(V(p.getX(i + j), p.getY(i + j), p.getZ(i + j)));
      c.normalize();
      const eyes = c.z > 0.35 && (c.x / 0.66) ** 2 + ((c.y - 0.2) / 0.29) ** 2 < 1;
      const mouthHole = c.z > 0.35 && (c.x / 0.34) ** 2 + ((c.y + 0.37) / 0.2) ** 2 < 1;
      if (!eyes && !mouthHole) for (let j = 0; j < 3; j++) keep.push(p.getX(i + j), p.getY(i + j), p.getZ(i + j));
    }
    const mg = new THREE.BufferGeometry(); mg.setAttribute('position', new THREE.Float32BufferAttribute(keep, 3)); mg.computeVertexNormals();
    const mk = mesh(mg, maskM); mk.scale.set(1.035, 1.085, 1.005); head.add(mk);
  }
  // mouth: big open grin (drawn texture on a curved patch) that opens wider when talking
  const mouth = place(new THREE.Group(), [0, -0.33, 0.94], 1.0);
  const mg = curve(new THREE.PlaneGeometry(0.2, 0.1, 20, 10), R * 1.0); mg.translate(0, 0, 0.004);
  at(mesh(mg, mouthMat(), { cast: false }), 0, 0, 0, mouth);
  P.mouth = mouth;
  if (mustache === 'thin') { // a thin mustache that droops slightly at the ends
    const arc = new THREE.QuadraticBezierCurve3(V(-0.07, -0.016, 0), V(0, 0.008, 0.006), V(0.07, -0.016, 0));
    place(mesh(new THREE.TubeGeometry(arc, 12, 0.0076, 6, false), M.hair, { cast: false }), [0, -0.2, 1], 1.0);
  } else if (mustache) { const m = place(mesh(new THREE.CapsuleGeometry(0.014, 0.06, 4, 8), M.hair, { cast: false }), [0, -0.2, 1], 1.0); m.rotation.z = Math.PI / 2; }
  if (chin) { // small patch under the lip and a thin strip on the chin
    const sp = place(mesh(new THREE.ConeGeometry(0.016, 0.034, 6), M.hair, { cast: false }), [0, -0.62, 0.78], 1.0); sp.rotation.z += Math.PI; sp.scale.set(1, 1, 0.35);
  }

  // hair
  const curls = (centre, radii, tilt, spread, N, smin, srange, color = M.hair, capIt = true) => {
    const axis = V(0, Math.cos(tilt), -Math.sin(tilt)), pts = [];
    for (let i = 0; i < N; i++) {
      const y = 1 - (2 * (i + 0.5)) / N, rr = Math.sqrt(1 - y * y), th = i * 2.39996;
      const d = V(Math.cos(th) * rr, y, Math.sin(th) * rr);
      if (d.dot(axis) > Math.cos(spread)) pts.push(d);
    }
    const im = new THREE.InstancedMesh(ico(1, 1), color, pts.length); im.castShadow = true; im.receiveShadow = true;
    const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler();
    pts.forEach((d, i) => {
      const sz = smin + r() * srange;
      const p = V(d.x * radii.x, d.y * radii.y, d.z * radii.z).add(centre);
      e.set(r() * 6, r() * 6, r() * 6); q.setFromEuler(e);
      m4.compose(p, q, V(sz, sz, sz)); im.setMatrixAt(i, m4);
    });
    head.add(im);
    if (capIt) { // inner cap so no skin shows between the curls
      const c = mesh(new THREE.SphereGeometry(1, 20, 12, 0, Math.PI * 2, 0, Math.min(Math.PI, spread * 0.97)), color);
      c.scale.copy(radii).multiplyScalar(0.9); c.position.copy(centre); c.rotation.x = -tilt; head.add(c);
    }
  };
  if (hair === 'afro') curls(V(0, 0.1, -0.05), V(0.37, 0.335, 0.355), 0.35, 1.42, 300, 0.07, 0.022);
  else if (hair === 'curly' || hair === 'grey') curls(V(0, 0.07, -0.02), V(0.275, 0.28, 0.285), 0.25, 1.18, 520, 0.045, 0.018);
  else if (hair === 'bun' || hair === 'puffs') {
    curls(V(0, 0.04, -0.02), V(0.272, 0.285, 0.27), 0.3, 1.2, 420, 0.035, 0.012);
    if (hair === 'bun') curls(V(0, 0.3, -0.12), V(0.15, 0.13, 0.15), 0, Math.PI, 110, 0.045, 0.015, M.hair, false);
    else for (const sx of [-1, 1]) curls(V(0.25 * sx, 0.2, -0.04), V(0.14, 0.14, 0.14), 0, Math.PI, 110, 0.04, 0.014, M.hair, false);
  } else if (hair === 'crop') { // short textured crop combed forward into a fringe
    const minY = d => (d.z > 0 ? lerp(0.26, 0.8, Math.pow(d.z, 1.2)) : lerp(0.26, -0.38, Math.pow(-d.z, 0.9)));
    // dark under-layer, trimmed to the hairline
    const sg = new THREE.SphereGeometry(R, 28, 18).toNonIndexed(), sp = sg.attributes.position, keep = [];
    for (let i = 0; i < sp.count; i += 3) {
      const c = V(0, 0, 0); for (let j = 0; j < 3; j++) c.add(V(sp.getX(i + j), sp.getY(i + j), sp.getZ(i + j)));
      c.normalize(); if (c.y >= minY(c) - 0.02) for (let j = 0; j < 3; j++) keep.push(sp.getX(i + j), sp.getY(i + j), sp.getZ(i + j));
    }
    const cg = new THREE.BufferGeometry(); cg.setAttribute('position', new THREE.Float32BufferAttribute(keep, 3)); cg.computeVertexNormals();
    const capM = mesh(cg, M.hair); capM.scale.set(1.02, 1.07, 0.99); head.add(capM);
    // locks: flat low-poly chunks lying on the head, combed forward (and down at the back)
    const lockGeo = ico(1, 0), locks = [], bunDir = V(0, 0.9, -0.44).normalize();
    const add = (d, w, l, comb, lift = 1.04) => locks.push({ d, w, l, comb, lift });
    const N = 340;
    for (let i = 0; i < N; i++) {
      const y = 1 - (2 * (i + 0.5)) / N, rr = Math.sqrt(1 - y * y), th = i * 2.39996;
      const d = V(Math.cos(th) * rr, y, Math.sin(th) * rr);
      if (d.y < minY(d) + 0.03) continue;
      let comb = V(0, -1, 0.15).lerp(V(0, -0.1, 1), clamp((d.z + 0.55) / 0.9)).normalize();
      if (bun && d.z < 0.5) comb = bunDir.clone().sub(d).normalize(); // top and back pulled up into the bun
      add(d, 0.042 + r() * 0.02, (0.075 + r() * 0.035) * (d.z > 0.45 ? 0.72 : 1), comb, 1.022 + r() * 0.012 + Math.max(0, d.y) * 0.02);
    }
    for (let i = 0; i < 9; i++) { // short fringe on the upper forehead
      const x = -0.4 + i * 0.1 + (r() - 0.5) * 0.03, d = V(x, 1.18 + Math.abs(x) * 0.1 + (r() - 0.5) * 0.04, 0.7).normalize();
      add(d, 0.05 + r() * 0.015, 0.075 + r() * 0.015, V(x * 0.5 + (r() - 0.5) * 0.3, -1, 0.3).normalize(), 1.03);
    }
    const im = new THREE.InstancedMesh(lockGeo, M.hair, locks.length); im.castShadow = true; im.receiveShadow = true;
    const m4 = new THREE.Matrix4(), sc = new THREE.Matrix4();
    locks.forEach((L, i) => {
      const n = L.d.clone(), t = L.comb.clone().sub(n.clone().multiplyScalar(n.dot(L.comb))).normalize(), x = V(0, 0, 0).crossVectors(n, t).normalize();
      t.applyAxisAngle(n, (r() - 0.5) * 0.5); x.crossVectors(n, t).normalize();
      m4.makeBasis(x, n, t); sc.makeScale(L.w, 0.016 + r() * 0.008, L.l); m4.multiply(sc);
      const p = V(L.d.x * R * L.lift, L.d.y * R * 1.05 * L.lift, L.d.z * R * 0.97 * L.lift).add(t.clone().multiplyScalar(L.l * 0.25));
      m4.setPosition(p); im.setMatrixAt(i, m4);
    });
    head.add(im);
    if (bun) { // top-knot: a twisted ball of hair with a hair tie at the base
      const base = V(bunDir.x * R, bunDir.y * R * 1.05, bunDir.z * R * 0.97);
      const knot = at(new THREE.Group(), 0, 0, 0, head); knot.position.copy(base.clone().add(bunDir.clone().multiplyScalar(0.1)));
      knot.quaternion.setFromUnitVectors(V(0, 0, 1), bunDir); // local +z points out of the head
      const ball = at(mesh(ico(0.115, 1), M.hair), 0, 0, 0.01, knot); ball.scale.set(1.08, 1.0, 0.92);
      for (let k = 0; k < 7; k++) { // wrapped strands
        const w = at(mesh(new THREE.TorusGeometry(0.094, 0.026, 5, 10, Math.PI * 1.25), M.hair), 0, 0, 0.012 + (k % 3 - 1) * 0.02, knot);
        w.rotation.set((r() - 0.5) * 0.9, (r() - 0.5) * 0.9, k * 0.9);
      }
      at(mesh(new THREE.TorusGeometry(0.062, 0.013, 6, 14), mat('#2a2a2e', { rough: 0.5 })), 0, 0, -0.08, knot);
      at(mesh(cyl(0.06, 0.075, 0.07, 10), M.hair), 0, 0, -0.085, knot).rotation.x = Math.PI / 2; // gathered hair under the tie
    }
  } else if (hair === 'short') {
    const c = mesh(new THREE.SphereGeometry(R * 1.04, 18, 10, 0, Math.PI * 2, 0, 1.25), M.hair);
    c.rotation.x = -0.45; c.position.y = 0.02; c.scale.set(1, 1.05, 0.98); head.add(c);
  }
  if (cap) { // peaked uniform cap
    const cm = mat(cap, { rough: 0.8 });
    const crown = at(mesh(cyl(0.3, 0.255, 0.13, 14), cm), 0, 0.2, -0.01, head); crown.scale.z = 1.05;
    at(mesh(cyl(0.262, 0.262, 0.06, 14), mat('#2f4a32', { rough: 0.7 })), 0, 0.15, -0.01, head);
    const visor = at(mesh(new THREE.CylinderGeometry(0.2, 0.2, 0.015, 14, 1, false, -Math.PI / 2, Math.PI), mat('#141414', { rough: 0.3 })), 0, 0.13, 0.17, head);
    visor.scale.z = 0.55; visor.rotation.x = 0.18;
    at(mesh(cyl(0.025, 0.025, 0.012, 8), mat('#c9a23a', { metal: 0.6, rough: 0.3 })), 0, 0.21, 0.265, head).rotation.x = Math.PI / 2;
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

export function rest(P) {
  P.mouth.scale.set(1, 0.62, 1);
  P.body.position.set(0, 0, 0); P.body.rotation.set(0, 0, 0);
  for (const a of P.arms) { a.sh.rotation.set(0, 0, 0.1 * a.s); a.elbow.rotation.set(-0.12, 0, 0); a.wrist.rotation.set(0, a.s * 1.4, 0); }
  for (const l of P.legs) { l.hip.rotation.set(0, 0, 0); l.knee.rotation.set(0, 0, 0); }
  P.neck.rotation.set(0, 0, 0); P.head.rotation.set(0, 0, 0);
  for (const e of P.eyes) e.scale.set(1, 1, 1);
  for (const b of P.brows) b.position.y = b.userData.y0 ?? (b.userData.y0 = b.position.y);
}
export function idle(P, t, k = 1) {
  P.body.position.y = Math.sin(t * 2.1) * 0.006 * k;
  P.neck.rotation.y = Math.sin(t * 0.7) * 0.06 * k;
  P.neck.rotation.z = Math.sin(t * 0.53 + 1) * 0.035 * k;
  for (const a of P.arms) { a.sh.rotation.z = a.s * (0.1 + Math.sin(t * 1.3 + a.s) * 0.015 * k); }
}
export function blink(P, t, offset = 0) {
  const k = (t + offset) % 3.4; const b = k < 0.14 ? Math.sin((k / 0.14) * Math.PI) : 0;
  for (const e of P.eyes) e.scale.y = 1 - 0.9 * b;
}
export function talk(P, amp) { P.mouth.scale.y = 0.45 + amp * 0.75; P.mouth.scale.x = 1 - amp * 0.06; }
export function walk(P, phase, k = 1) {
  const s = Math.sin(phase);
  P.legs[0].hip.rotation.x = s * 0.55 * k; P.legs[1].hip.rotation.x = -s * 0.55 * k;
  P.legs[0].knee.rotation.x = Math.max(0, -Math.cos(phase)) * 0.7 * k; P.legs[1].knee.rotation.x = Math.max(0, Math.cos(phase)) * 0.7 * k;
  P.arms[0].sh.rotation.x = -s * 0.5 * k; P.arms[1].sh.rotation.x = s * 0.5 * k;
  P.body.position.y = Math.abs(Math.cos(phase)) * 0.035 * k;
}
export function wave(P, t, k = 1, side = 1) { // side 1 = right arm (index 1)
  const a = P.arms[side === 1 ? 1 : 0];
  a.sh.rotation.z = a.s * lerp(0.1, 2.55, k);
  a.sh.rotation.x = lerp(0, -0.15, k);
  a.elbow.rotation.z = a.s * (Math.sin(t * 9) * 0.35 + 0.25) * k;
  a.elbow.rotation.x = lerp(-0.12, 0, k);
  a.wrist.rotation.y = lerp(a.s * 1.4, 0, k);
}


// ---------- renderer ----------
export function createRenderer({ W = 1080, H = 1920, ao = true, fov = 38 } = {}) {
  const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true, reversedDepthBuffer: true });
  renderer.setPixelRatio(1); renderer.setSize(W, H);
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap;
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.05;
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(fov, W / H, 0.05, 400);
  const composer = new EffectComposer(renderer, new THREE.WebGLRenderTarget(W, H, { samples: 4, type: THREE.HalfFloatType, depthTexture: new THREE.DepthTexture(W, H, THREE.FloatType) }));
  composer.addPass(new RenderPass(scene, camera));
  if (ao) {
    const pass = new GTAOPass(scene, camera, W, H);
    pass.updateGtaoMaterial({ radius: 0.35, distanceExponent: 1.4, thickness: 1.2, scale: 1.0, samples: 12 });
    pass.blendIntensity = 0.85;
    // contact shading is only a few pixels wide far away, where it turns into dark specks on slopes: fade it out between 24 and 44 metres
    const gm = pass.gtaoMaterial, cut = 'gl_FragColor = FRAGMENT_OUTPUT;'; if (!gm.fragmentShader.includes(cut)) throw new Error('GTAO shader changed');
    gm.fragmentShader = gm.fragmentShader.replace(cut, 'ao = mix(ao, 1.0, smoothstep(24.0, 44.0, -viewPos.z)); ' + cut); gm.needsUpdate = true;
    // glowing see-through things (light beams, glows) are tagged userData.noAO and skipped by the AO pass
    const orig = pass._overrideVisibility.bind(pass);
    pass._overrideVisibility = function () {
      orig();
      const cache = this._visibilityCache;
      this.scene.traverse(o => { if (o.userData.noAO && o.visible) { o.visible = false; cache.push(o); } });
    };
    composer.addPass(pass);
    composer.aoPass = pass;
  }
  composer.addPass(new OutputPass());
  const sets = {};
  const newSet = name => { const g = new THREE.Group(); g.visible = false; scene.add(g); sets[name] = g; return g; };
  const camSet = (pos, target, f = fov) => { camera.position.copy(pos); camera.lookAt(target); camera.fov = f; camera.updateProjectionMatrix(); };
  return { renderer, scene, camera, composer, sets, newSet, camSet };
}

// Caption chunks are [start, end, 'text with *red* words'].
export const capHTML = s => s.replace(/\*(.+?)\*/g, '<span class="red">$1</span>');
export const fmt = n => Math.round(n).toLocaleString('en-US');
