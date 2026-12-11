// Character reference renders in the low-poly mannequin style.
// ?mode=hero   — waving, outdoor background (square)
// ?mode=lineup — front / three-quarter / side / back on a studio floor
// ?mode=head   — head-and-shoulders close-up
import { THREE, V, at, mesh, mat, ico, cyl, sph, rng, skyDome, makePerson, rest, wave, mergeGeometries } from './engine.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { GTAOPass } from 'three/addons/postprocessing/GTAOPass.js';
import { BokehPass } from 'three/addons/postprocessing/BokehPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

const q = new URLSearchParams(location.search);
const mode = q.get('mode') || 'hero';
const W = +(q.get('w') || 2048), H = +(q.get('h') || 2048);

const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1); renderer.setSize(W, H);
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.0;
document.body.appendChild(renderer.domElement);
const scene = new THREE.Scene();
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
scene.environmentIntensity = 0.35;
const camera = new THREE.PerspectiveCamera(30, W / H, 0.05, 500);

// ---------- the character ----------
function makeGuy() {
  const P = makePerson({
    skin: '#cf956f', hair: 'crop', hairColor: '#1d1712', shirt: '#151517', pants: '#34466a', shoes: '#ececec',
    mustache: 'thin', chin: true, bun: true, pupil: '#3b2414', browTube: 0.0185, browArc: 0.5, seed: 77,
  });
  // two silver chains: a chunky curb chain and a finer one that hangs a little lower
  const silver = new THREE.MeshStandardMaterial({ color: '#e6e9ed', metalness: 1, roughness: 0.26 });
  const chain = (front, side, back, linkR, tube, n) => {
    const curve = new THREE.CatmullRomCurve3([
      V(0, back, -0.105), V(0.1, back, -0.075), V(0.148, side, 0.0), V(0.12, (side + front) / 2 + 0.01, 0.105),
      V(0, front, 0.158), V(-0.12, (side + front) / 2 + 0.01, 0.105), V(-0.148, side, 0.0), V(-0.1, back, -0.075),
    ], true, 'centripetal');
    const g = new THREE.TorusGeometry(linkR, tube, 5, 10), im = new THREE.InstancedMesh(g, silver, n);
    const m4 = new THREE.Matrix4(), qt = new THREE.Quaternion(), up = V(0, 0, 1);
    for (let i = 0; i < n; i++) {
      const u = i / n, p = curve.getPointAt(u), t = curve.getTangentAt(u);
      qt.setFromUnitVectors(V(1, 0, 0), t);
      const twist = new THREE.Quaternion().setFromAxisAngle(t, i % 2 ? Math.PI / 2 : 0.25);
      qt.premultiply(twist);
      m4.compose(p, qt, V(1, 1, 1)); im.setMatrixAt(i, m4);
    }
    im.castShadow = true; P.body.add(im);
  };
  chain(1.405, 1.515, 1.545, 0.0125, 0.0042, 46);
  chain(1.335, 1.505, 1.54, 0.0085, 0.0026, 70);
  { // sit the mouth a little lower on the face so the mustache has room above it
    const R = 0.26, oh = (x, y, z, k = 1) => { const d = V(x, y, z).normalize(); return V(d.x * R * k, d.y * R * 1.05 * k, d.z * R * 0.97 * k); };
    P.head.remove(P.mouth); P.mouth.position.copy(oh(0, -0.39, 0.92)); P.mouth.lookAt(oh(0, -0.39, 0.92).multiplyScalar(3)); P.head.add(P.mouth);
  }
  for (const b of P.brows) { b.position.y -= 0.014; b.userData.y0 = b.position.y; }
  return P;
}

// ---------- post-processing ----------
const composer = new EffectComposer(renderer, new THREE.WebGLRenderTarget(W, H, { samples: 4, type: THREE.HalfFloatType }));
composer.addPass(new RenderPass(scene, camera));
const ao = new GTAOPass(scene, camera, W, H);
ao.updateGtaoMaterial({ radius: 0.3, distanceExponent: 1.4, thickness: 1.2, scale: 1.0, samples: 16 });
ao.blendIntensity = 0.8;
{ // skip see-through / glowing things in the AO pass
  const orig = ao._overrideVisibility.bind(ao);
  ao._overrideVisibility = function () { orig(); const cache = this._visibilityCache;
    this.scene.traverse(o => { if (o.userData.noAO && o.visible) { o.visible = false; cache.push(o); } }); };
}
if (q.get('ao') !== '0') composer.addPass(ao);
let bokeh = null;

// ---------- sets ----------
if (mode === 'hero') {
  scene.add(skyDome('#2b86ea', '#a8d6fb', 220));
  scene.fog = new THREE.Fog('#cfe6f7', 40, 140);
  scene.add(new THREE.HemisphereLight('#e8f4ff', '#6f9a52', 1.0));
  const sun = new THREE.DirectionalLight('#fff4e0', 2.6); sun.position.set(-6, 9, 7); sun.castShadow = true;
  sun.shadow.mapSize.set(4096, 4096); Object.assign(sun.shadow.camera, { left: -4, right: 4, top: 4, bottom: -4, near: 1, far: 40 });
  sun.shadow.bias = -0.0003; sun.shadow.normalBias = 0.015; sun.shadow.radius = 5;
  scene.add(sun, sun.target);
  const fill = new THREE.DirectionalLight('#cfe3ff', 0.6); fill.position.set(6, 3, 5); scene.add(fill);
  // sun glare in the top-left corner
  const gc = document.createElement('canvas'); gc.width = gc.height = 256; const gx = gc.getContext('2d');
  const gr = gx.createRadialGradient(128, 128, 0, 128, 128, 128); gr.addColorStop(0, 'rgba(255,255,245,1)'); gr.addColorStop(0.25, 'rgba(255,252,235,0.75)'); gr.addColorStop(1, 'rgba(255,250,230,0)');
  gx.fillStyle = gr; gx.fillRect(0, 0, 256, 256);
  const glare = new THREE.Sprite(new THREE.SpriteMaterial({ map: new THREE.CanvasTexture(gc), blending: THREE.AdditiveBlending, depthWrite: false, fog: false }));
  glare.scale.set(70, 70, 1); glare.position.set(-34, 40, -90); glare.userData.noAO = true; scene.add(glare);
  // ground, rolling hills, trees and puffy clouds
  const R = rng(4);
  at(mesh(new THREE.CircleGeometry(160, 48).rotateX(-Math.PI / 2), mat('#79c257', { rough: 1 })), 0, 0, 0, scene);
  const hillCols = ['#6cbc4c', '#5eae42', '#83c95e', '#57a23d'];
  for (let i = 0; i < 14; i++) {
    const h = at(mesh(ico(1, 2), mat(hillCols[i % 4], { rough: 1 })), -60 + i * 9 + R() * 4, -2, -28 - R() * 40, scene);
    h.scale.set(14 + R() * 10, 5 + R() * 6, 10 + R() * 6);
  }
  const trunkM = mat('#4a3122'), leaf = ['#3f9a3a', '#4daa42', '#368a33'];
  for (let i = 0; i < 22; i++) {
    const x = (R() - 0.5) * 70, z = -9 - R() * 30, s = 0.9 + R() * 1.2;
    if (Math.abs(x) < 3 && z > -14) continue;
    const t = at(new THREE.Group(), x, 0, z, scene);
    at(mesh(cyl(0.16 * s, 0.22 * s, 1.6 * s, 6), trunkM), 0, 0.8 * s, 0, t);
    at(mesh(ico(1.3 * s, 1), mat(leaf[i % 3], { rough: 0.9 })), 0, 2.4 * s, 0, t);
    at(mesh(ico(0.9 * s, 1), mat(leaf[(i + 1) % 3], { rough: 0.9 })), 0.6 * s, 2.0 * s, 0.4 * s, t);
  }
  const cloudM = new THREE.MeshStandardMaterial({ color: '#ffffff', roughness: 1, flatShading: true, emissive: '#ffffff', emissiveIntensity: 0.55, fog: false });
  for (const [x, y, z, s] of [[-26, 22, -70, 1.3], [20, 27, -80, 1.6], [42, 15, -75, 1.0], [-50, 14, -85, 1.2], [5, 34, -95, 1.4]]) {
    const c = at(new THREE.Group(), x, y, z, scene);
    for (let k = 0; k < 6; k++) at(mesh(ico(2.6 + R() * 2, 1), cloudM, { cast: false }), (k - 2.5) * 2.6 * s, Math.sin(k * 1.3) * 1.2, R() * 2, c).scale.setScalar(s);
  }
  const P = makeGuy(); scene.add(P.root);
  rest(P); P.root.rotation.y = -0.18; P.neck.rotation.y = 0.12; P.neck.rotation.z = 0.04;
  wave(P, 0.35, 1, 1);
  P.arms[1].sh.rotation.x = -0.25; P.arms[1].elbow.rotation.z = P.arms[1].s * 0.35;
  P.arms[0].sh.rotation.z = -0.16; P.arms[0].elbow.rotation.x = -0.25;
  P.mouth.scale.set(1, 0.75, 1);
  camera.fov = 30; camera.position.set(0.45, 1.66, 2.85); camera.lookAt(0.02, 1.6, 0); camera.updateProjectionMatrix();
  renderer.toneMappingExposure = 1.08;
  if (q.get('dof') === '1') { bokeh = new BokehPass(scene, camera, { focus: 2.8, aperture: 0.0012, maxblur: 0.006 }); composer.addPass(bokeh); }
} else {
  // soft studio: pale backdrop that curves into the floor
  const lineup = mode === 'lineup';
  scene.background = new THREE.Color('#e4e8ee'); scene.fog = new THREE.Fog('#e4e8ee', 16, 34);
  scene.add(new THREE.HemisphereLight('#ffffff', '#c9ced6', 1.1));
  const key = new THREE.DirectionalLight('#fff6ea', 2.4); key.position.set(-4, 8, 7); key.castShadow = true;
  key.shadow.mapSize.set(4096, 4096); Object.assign(key.shadow.camera, { left: -7, right: 7, top: 5, bottom: -5, near: 1, far: 40 });
  key.shadow.bias = -0.0003; key.shadow.normalBias = 0.015; key.shadow.radius = 6;
  scene.add(key, key.target);
  const rim = new THREE.DirectionalLight('#dfe9ff', 0.9); rim.position.set(4, 5, -6); scene.add(rim);
  const floor = mesh(new THREE.PlaneGeometry(80, 80).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ color: '#e9edf2', roughness: 1 }));
  scene.add(floor);
  if (lineup) {
    const views = [0, -0.72, -Math.PI / 2, Math.PI];
    views.forEach((ry, i) => {
      const P = makeGuy(); scene.add(P.root); rest(P);
      P.root.position.x = (i - 1.5) * 1.55; P.root.rotation.y = ry;
      for (const a of P.arms) { a.sh.rotation.z = a.s * 0.2; a.elbow.rotation.x = -0.1; a.wrist.rotation.y = a.s * 1.2; }
      P.mouth.scale.set(1, 0.7, 1);
    });
    camera.fov = 18; camera.position.set(0, 1.35, 13.0); camera.lookAt(0, 1.15, 0); camera.updateProjectionMatrix();
  } else {
    const P = makeGuy(); scene.add(P.root); rest(P);
    P.root.rotation.y = -0.5; P.neck.rotation.y = 0.18; P.mouth.scale.set(1, 0.72, 1);
    camera.fov = 22; camera.position.set(0.12, 1.86, 2.05); camera.lookAt(0.0, 1.73, 0); camera.updateProjectionMatrix();
  }
}
composer.addPass(new OutputPass());
composer.render();
window.ready = true;
