// Operation Mincemeat (1943): vertical low-poly documentary Short. Every frame is a pure function of time.
import { THREE, clamp, lerp, range, ease, easeOut, easeInOut, rng, V, mat, mesh, box, cyl, at, createRenderer } from './engine.js';
import { makeBlocky, rest, arm, talk, blink, brows, walk, resetLegs, neutral } from './blocky.js';
import { buildWorld, OFF, STREET, MAPR, MAD, SEA, BEACH, CEM, DESK_Y, TABLE_Y, mapPos, mapH, makeBriefcase, makeChain } from './sets.js';
import { initOverlay, updateOverlay, setCaptions, overlayEvents, FLASH } from './overlay.js';

const FPS = 30, DURATION = 43.0, DISSOLVE = 0.3;
const q = new URLSearchParams(location.search);
const { renderer, scene, camera, composer, camSet } = createRenderer({ ao: q.get('ao') !== '0', fov: 40 });
document.getElementById('stage').prepend(renderer.domElement);
const prevCanvas = document.getElementById('prev'), prevCtx = prevCanvas.getContext('2d');
let AMP = [];
const amp = t => AMP[Math.min(AMP.length - 1, Math.max(0, Math.round(t * FPS)))] || 0;

async function init() {
  for (const f of ['600 40px "Cormorant Garamond"', 'italic 600 40px "Cormorant Garamond"', 'italic 500 40px "Cormorant Garamond"', '700 40px "Cormorant Garamond"', '600 40px "Cinzel"', '700 40px "Cinzel"']) await document.fonts.load(f);
  await document.fonts.ready;
  AMP = await (await fetch('amp.json')).json();
  setCaptions(await (await fetch('captions.json')).json());
  const MED = await (await fetch('medmap.json')).json();
  initOverlay();

  // ================= LIGHT, SKY, FOG =================
  const hemi = new THREE.HemisphereLight('#ffffff', '#444444', 1); scene.add(hemi);
  const key = new THREE.DirectionalLight('#ffffff', 2); key.castShadow = true;
  key.shadow.mapSize.set(4096, 4096); key.shadow.bias = -0.0003; key.shadow.normalBias = 0.02; key.shadow.radius = 3;
  scene.add(key, key.target);
  const skyMat = new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false,
    uniforms: { top: { value: new THREE.Color('#000') }, mid: { value: new THREE.Color('#000') }, bottom: { value: new THREE.Color('#000') }, sun: { value: V(0, 1, 0) }, sunC: { value: new THREE.Color('#000') } },
    vertexShader: 'varying vec3 vp; void main(){ vp = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }',
    fragmentShader: 'uniform vec3 top; uniform vec3 mid; uniform vec3 bottom; uniform vec3 sun; uniform vec3 sunC; varying vec3 vp; void main(){ float y = vp.y; vec3 c = y > 0.0 ? mix(mid, top, smoothstep(0.0, 0.55, y)) : mix(mid, bottom, smoothstep(0.0, -0.3, y)); float s = max(0.0, dot(normalize(vp), normalize(sun))); c += sunC * (pow(s, 600.0) * 2.5 + pow(s, 12.0) * 0.35); gl_FragColor = vec4(c, 1.0); }' });
  const sky = new THREE.Mesh(new THREE.SphereGeometry(3000, 32, 16), skyMat); sky.renderOrder = -10; sky.frustumCulled = false; sky.userData.noAO = true; scene.add(sky);
  const env = ({ top = '#000', mid = '#000', bottom = '#000', fog = null, hemiC = ['#ffffff', '#444444', 0.5], keyC = ['#ffffff', 2], dir = V(0.4, 1, 0.3), focus = V(0, 0, 0), size = 10, exposure = 1, ao = true, near = 0.03, far = 7000, sunC = '#000' }) => {
    camera.near = near; camera.far = far; camera.updateProjectionMatrix(); sky.scale.setScalar((far * 0.8) / 3000);
    skyMat.uniforms.top.value.set(top); skyMat.uniforms.mid.value.set(mid); skyMat.uniforms.bottom.value.set(bottom); skyMat.uniforms.sun.value.copy(dir).normalize(); skyMat.uniforms.sunC.value.set(sunC);
    if (fog) { if (!scene.fog) scene.fog = new THREE.Fog('#000', 1, 2); scene.fog.color.set(fog[0]); scene.fog.near = fog[1]; scene.fog.far = fog[2]; } else scene.fog = null;
    hemi.color.set(hemiC[0]); hemi.groundColor.set(hemiC[1]); hemi.intensity = hemiC[2];
    key.color.set(keyC[0]); key.intensity = keyC[1]; key.visible = keyC[1] > 0;
    key.target.position.copy(focus); key.position.copy(focus).addScaledVector(dir.clone().normalize(), 300);
    const c = key.shadow.camera; c.left = -size; c.right = size; c.top = size; c.bottom = -size; c.near = 1; c.far = 700; c.updateProjectionMatrix();
    renderer.toneMappingExposure = exposure;
    if (composer.aoPass) composer.aoPass.enabled = ao;
  };
  const OFFICE = { top: '#cfd5d8', mid: '#dcdcd4', bottom: '#8a8070', hemiC: ['#f2e6d2', '#5a4430', 0.75], keyC: ['#e6edf4', 2.2], dir: V(1, 0.62, 0.18), exposure: 1.12 };
  const STREETL = { top: '#98a2aa', mid: '#ccceca', bottom: '#8a8a86', fog: ['#bfc3c2', 50, 760], hemiC: ['#e2e6ea', '#6a665e', 1.2], keyC: ['#f2f0ea', 1.35], dir: V(-0.35, 1, 0.45), exposure: 1.02 };
  const MAPUK = { top: '#222', mid: '#222', bottom: '#222', hemiC: ['#d8c4a8', '#2a2018', 0.42], keyC: ['#ffe0b0', 2.0], dir: V(0.12, 1, 0.3), exposure: 1.08 };
  const MAPDE = { top: '#1a1c20', mid: '#1a1c20', bottom: '#1a1c20', hemiC: ['#a8b6c8', '#16181c', 0.36], keyC: ['#e2ecf8', 1.8], dir: V(-0.2, 1, 0.35), exposure: 1.06 };
  const MADRID = { top: '#0c1424', mid: '#0c1424', bottom: '#0c1424', hemiC: ['#40507a', '#1a120c', 0.32], keyC: ['#ffc888', 1.5], dir: V(-0.55, 1, 0.15), exposure: 1.1 };
  const SEA_N = { top: '#0a1428', mid: '#24365a', bottom: '#0a1020', fog: ['#1c2a48', 60, 900], hemiC: ['#5a6c9a', '#141c2c', 0.8], keyC: ['#c8d4f0', 1.1], dir: V(1, 0.5, 0.25), sunC: '#000000', exposure: 1.2 };
  const SEA_D = { top: '#3a5a8e', mid: '#f2a676', bottom: '#2a3040', fog: ['#c8957a', 80, 1100], hemiC: ['#e0b8b0', '#3a3a4a', 1.15], keyC: ['#ffb070', 1.9], dir: V(1, 0.22, 0.2), sunC: '#ffc090', exposure: 1.2 };
  const SEA_M = { top: '#5a8cc6', mid: '#e6dcc8', bottom: '#4a6a80', fog: ['#d8d6cc', 140, 1500], hemiC: ['#e8eef4', '#4a5a6a', 1.05], keyC: ['#fff0d8', 2.5], dir: V(0.7, 0.62, -0.3), sunC: '#fff0d8', exposure: 1.0 };
  const SICILY = { top: '#5a7ab4', mid: '#f6bc8c', bottom: '#4a5a60', fog: ['#ecc0a0', 90, 1000], hemiC: ['#f2d4c4', '#4a4a50', 1.15], keyC: ['#ffc88e', 2.7], dir: V(1, 0.3, 0.2), sunC: '#ffd0a0', exposure: 1.14 };
  const HUELVA = { top: '#3a72c4', mid: '#cfe0f0', bottom: '#c8c0b0', fog: ['#e0e8ee', 90, 700], hemiC: ['#eef4ff', '#a89880', 1.05], keyC: ['#fff4e0', 2.8], dir: V(0.55, 0.85, 0.5), sunC: '#fff6e0', exposure: 1.0 };
  const look = (L, o) => env({ ...L, ...o });
  const mixLook = (A, B, k) => { const c = (a, b) => '#' + new THREE.Color(a).lerp(new THREE.Color(b), k).getHexString(); const o = {};
    for (const key of ['top', 'mid', 'bottom', 'sunC']) o[key] = c(A[key] || '#000', B[key] || '#000');
    o.fog = [c(A.fog[0], B.fog[0]), lerp(A.fog[1], B.fog[1], k), lerp(A.fog[2], B.fog[2], k)]; o.hemiC = [c(A.hemiC[0], B.hemiC[0]), c(A.hemiC[1], B.hemiC[1]), lerp(A.hemiC[2], B.hemiC[2], k)];
    o.keyC = [c(A.keyC[0], B.keyC[0]), lerp(A.keyC[1], B.keyC[1], k)]; o.dir = A.dir.clone().lerp(B.dir, k); o.exposure = lerp(A.exposure ?? 1, B.exposure ?? 1, k); return o; };

  // ================= WORLD =================
  const W = buildWorld(scene, MED), G = W.G;
  W.deskChair.position.z = -1.9;
  // the sea: one wave mesh, dense near its centre, moved to whichever coast the shot is on
  const SN = 150, SEAG = new THREE.PlaneGeometry(2, 2, SN, SN); SEAG.rotateX(-Math.PI / 2);
  { const p = SEAG.attributes.position; for (let i = 0; i < p.count; i++) { const f = u => Math.sign(u) * Math.pow(Math.abs(u), 2.2) * 700; p.setX(i, f(p.getX(i))); p.setZ(i, f(p.getZ(i))); } }
  const SEA0 = Float32Array.from(SEAG.attributes.position.array);
  const seaMat = new THREE.MeshStandardMaterial({ color: '#2a4a66', roughness: 0.32, metalness: 0.15, flatShading: true });
  const seaMesh = new THREE.Mesh(SEAG, seaMat); seaMesh.receiveShadow = true; seaMesh.frustumCulled = false; scene.add(seaMesh);
  const wave = (x, z, t) => 0.16 * Math.sin(x * 0.21 + t * 1.3) + 0.11 * Math.sin(z * 0.33 - t * 1.1 + x * 0.05) + 0.05 * Math.sin((x + z) * 0.71 + t * 2.1) + 0.03 * Math.sin(x * 1.3 - z * 0.9 + t * 2.9);
  let seaAmp = () => 1;
  const setSea = (cx, cz, t, col, ampF = () => 1) => { seaMesh.visible = true; seaAmp = ampF; seaMat.color.set(col); const p = SEAG.attributes.position.array;
    for (let i = 0; i < p.length; i += 3) { const x = SEA0[i] + cx, z = SEA0[i + 2] + cz; p[i] = x; p[i + 2] = z; const d = Math.hypot(SEA0[i], SEA0[i + 2]); p[i + 1] = d > 500 ? -0.4 : wave(x, z, t) * ampF(x, z) * (d > 300 ? 1 - (d - 300) / 200 : 1); }
    SEAG.attributes.position.needsUpdate = true; };
  const seaY = (x, z, t) => wave(x, z, t) * seaAmp(x, z);
  const softTex = () => { const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d'); const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64); gr.addColorStop(0, 'rgba(255,255,255,0.9)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(c); };
  const dustTex = softTex();
  const PUFF = Array.from({ length: 36 }, () => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: dustTex, color: '#d8c4a0', transparent: true, depthWrite: false })); s.userData.noAO = true; scene.add(s); return s; });
  const MOTES = Array.from({ length: 40 }, () => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: dustTex, color: '#ffe2b0', transparent: true, depthWrite: false, opacity: 0.5 })); s.userData.noAO = true; s.scale.set(0.02, 0.02, 1); scene.add(s); return s; });
  const BC2 = makeBriefcase(); scene.add(BC2); // the briefcase at sea
  const POINTER = new THREE.Group(); at(mesh(cyl(0.006, 0.009, 0.9, 6), mat('#2a2018', { rough: 0.5 })), 0, -0.45, 0, POINTER); at(mesh(new THREE.SphereGeometry(0.01, 6, 5), mat('#d8d2c0', { rough: 0.4 })), 0, -0.9, 0, POINTER); scene.add(POINTER);
  const RIFLE = () => { const g = new THREE.Group(); at(mesh(box(0.05, 0.9, 0.05), mat('#4a3424', { rough: 0.7 })), 0, 0, 0, g); at(mesh(box(0.025, 0.35, 0.025), mat('#2a2a2a', { rough: 0.5 })), 0, 0.6, 0, g); return g; };

  // ================= CAST =================
  const NAR = makeBlocky({ skin: '#f1caa6', hair: 'curly', hairColor: '#6b4124', browColor: '#4a2c18', shirt: '#161616', sleeves: 'short', pants: '#33425e', shoes: '#f0f0f0', seed: 11 });
  const BUN = makeBlocky({ seed: 33, skin: '#CF956F', hair: 'bun', hairColor: '#1D1712', browColor: '#1D1712', mustache: 'thin', soulPatch: true, chains: '#cfd3d8', shirt: '#151517', sleeves: 'short', pants: '#34466A', shoes: '#ECECEC' });
  // officers, 1943 (composite characters, not portraits)
  const NAVY = makeBlocky({ seed: 51, skin: '#efc8a4', hair: 'side', hairColor: '#2a2018', browColor: '#2a2018', suit: '#1f2638', tie: '#141414', shirt: '#1f2638', sleeves: 'long', pants: '#1f2638', shoes: '#121212' });
  const RAF = makeBlocky({ seed: 52, skin: '#f2cdb0', hair: 'short', hairColor: '#7a5432', browColor: '#5a3a22', mustache: 'thin', suit: '#5f7190', tie: '#1c1c1c', shirt: '#5f7190', sleeves: 'long', pants: '#5f7190', shoes: '#121212' });
  const ARMY = makeBlocky({ seed: 53, skin: '#e8bf9a', hair: 'short', hairColor: '#3a2a1e', browColor: '#3a2a1e', suit: '#7a6a48', tie: '#5a4a30', shirt: '#7a6a48', sleeves: 'long', pants: '#7a6a48', shoes: '#2a1a10' });
  const GER = [0, 1].map(i => makeBlocky({ seed: 61 + i, skin: ['#eecaa8', '#e2b894'][i], hair: 'short', hairColor: ['#5a4a3a', '#2a2420'][i], browColor: '#2a2420', suit: '#5e6354', tie: '#2a2a2a', shirt: '#5e6354', sleeves: 'long', pants: '#5e6354', shoes: '#141414', hat: 'peaked', hatColor: '#5e6354', bandColor: '#2c2e2a', glasses: i === 1 }));
  const AGENT = makeBlocky({ seed: 71, skin: '#ecc4a0', hair: 'side', hairColor: '#2a2420', browColor: '#2a2420', suit: '#45464c', tie: '#6a2a2a', shirt: '#45464c', sleeves: 'long', pants: '#45464c', shoes: '#141414', mustache: 'thin' });
  const FISH = [makeBlocky({ seed: 81, skin: '#c48a60', hair: 'short', hairColor: '#1a1612', browColor: '#1a1612', mustache: true, shirt: '#e6e0d0', sleeves: 'rolled', pants: '#34466a', shoes: '#2a2a2a', hat: 'beret', hatColor: '#1c1c22' }),
    makeBlocky({ seed: 82, skin: '#b88058', hair: 'short', hairColor: '#4a4440', browColor: '#3a3430', shirt: '#4a6a8a', sleeves: 'rolled', pants: '#3a3a3a', shoes: '#2a2a2a', hat: 'beret', hatColor: '#2a2a30' })];
  const CREW = [0, 1].map(i => makeBlocky({ seed: 91 + i, skin: '#e8c0a0', hair: 'short', hairColor: '#2a2420', shirt: '#2a2e36', sleeves: 'long', pants: '#2a2e36', shoes: '#141414', hat: 'peaked', hatColor: '#f0f0ea', bandColor: '#141414' }));
  // the man who became "Major Martin": battledress and an inflated life jacket, face down in the water
  const MARTIN = makeBlocky({ seed: 99, skin: '#e2c2a6', hair: 'side', hairColor: '#3a2a20', browColor: '#3a2a20', shirt: '#7a6a48', tunic: true, sleeves: 'long', pants: '#7a6a48', shoes: '#1a1410', lifejacket: '#d8b034' });
  const SOLD = Array.from({ length: 12 }, (_, i) => makeBlocky({ seed: 120 + i, skin: ['#f0c8a6', '#e4b48c', '#d8a47c', '#f2d0b0', '#c89268', '#e8bc96'][i % 6], hair: 'short', hairColor: '#2a2018', browColor: '#2a2018', shirt: '#7c6c4a', tunic: true, braces: '#a8986a', sleeves: 'long', pants: '#7c6c4a', shoes: '#2a2018', hat: 'brodie', hatColor: '#5c6048', puttees: '#9a8a62' }));
  const RIFLES = SOLD.map(() => { const r = RIFLE(); scene.add(r); return r; });
  // Londoners, 1943
  const PED = [
    makeBlocky({ seed: 201, skin: '#efc6a2', hair: 'short', hairColor: '#2a2018', suit: '#3a3a40', tie: '#5a2a2a', shirt: '#3a3a40', sleeves: 'long', pants: '#3a3a40', shoes: '#141414', hat: 'felt', hatColor: '#2a2a2e', bandColor: '#141414' }),
    makeBlocky({ seed: 202, skin: '#f2d0b2', hair: 'bob', hairColor: '#6a4228', shirt: '#7a3a3a', jacket: '#6a2f2f', sleeves: 'long', pants: '#3a3030', shoes: '#2a1a14', scarf: '#d8c890' }),
    makeBlocky({ seed: 203, skin: '#e8bc96', hair: 'short', hairColor: '#4a3a2a', shirt: '#7a6a48', tunic: true, sleeves: 'long', pants: '#7a6a48', shoes: '#2a1a10', hat: 'softcap', hatColor: '#6a5a3a' }),
    makeBlocky({ seed: 204, skin: '#d8a47c', hair: 'short', hairColor: '#1a1612', suit: '#5a4a3a', tie: '#2a3a5a', shirt: '#5a4a3a', sleeves: 'long', pants: '#4a3e30', shoes: '#141414', hat: 'felt', hatColor: '#5a4a38', bandColor: '#2a1e14' }),
    makeBlocky({ seed: 205, skin: '#f0caa8', hair: 'bob', hairColor: '#b8a080', shirt: '#2f4a6a', jacket: '#2c3e5c', sleeves: 'long', pants: '#2a2a30', shoes: '#141414' }),
    makeBlocky({ seed: 206, skin: '#e0b48c', hair: 'grey', hairColor: '#b9b4ac', browColor: '#8a8680', suit: '#4a4a42', tie: '#1c1c1c', shirt: '#4a4a42', sleeves: 'long', pants: '#3a3a34', shoes: '#141414', hat: 'felt', hatColor: '#1e1e1e', bandColor: '#141414' }),
    makeBlocky({ seed: 207, skin: '#c48a60', hair: 'short', hairColor: '#1a1612', shirt: '#1f2638', suit: '#1f2638', tie: '#111', sleeves: 'long', pants: '#1f2638', shoes: '#141414', hat: 'peaked', hatColor: '#1f2638', bandColor: '#111' }),
  ];
  const CAST = []; const add = P => { scene.add(P.root); CAST.push(P); P.root.visible = false; return P; };
  [NAR, BUN, NAVY, RAF, ARMY, ...GER, AGENT, ...FISH, ...CREW, MARTIN, ...SOLD, ...PED].forEach(add);

  // ================= HELPERS =================
  const place = (P, pos, yaw = 0) => { P.root.visible = true; P.root.position.copy(pos); P.root.rotation.order = 'XYZ'; P.root.rotation.set(0, yaw, 0); rest(P); resetLegs(P); P.body.position.z = 0; P.body.rotation.set(0, 0, 0); };
  const faceYaw = (from, to) => Math.atan2(to.x - from.x, to.z - from.z);
  const pointArm = (P, i, target) => { P.root.updateMatrixWorld(true); const sh = P.arms[i].sh, local = P.body.worldToLocal(target.clone()).sub(sh.position), d = local.length(); local.normalize(); sh.rotation.set(Math.atan2(-local.z, -local.y), 0, Math.asin(clamp(local.x, -1, 1))); return d; };
  const lookAt = (P, target, k = 1) => { P.root.updateMatrixWorld(true); const l = P.body.worldToLocal(target.clone()); const hp = P.neck.position; P.neck.rotation.y = clamp(Math.atan2(l.x - hp.x, l.z - hp.z), -1.1, 1.1) * k; P.neck.rotation.x = clamp(-Math.atan2(l.y - hp.y - 0.25, Math.hypot(l.x - hp.x, l.z - hp.z)), -0.6, 0.6) * k; };
  const say = (P, t) => talk(P, amp(t));
  const hand = (P, i) => { P.root.updateMatrixWorld(true); return P.hands[i].getWorldPosition(V(0, 0, 0)); };
  const shoulder = (P, i) => { P.root.updateMatrixWorld(true); return P.arms[i].sh.getWorldPosition(V(0, 0, 0)); };
  const holdIn = (P, i, obj, rot = [0, 0, 0], off = [0, 0, 0]) => { obj.visible = true; if (obj.parent !== P.hands[i]) P.hands[i].add(obj); obj.position.set(...off); obj.rotation.set(...rot); };
  const release = obj => { if (obj.parent !== scene) scene.add(obj); };
  // lean the torso forward (bisection) until the hand can reach the target, then point the arm at it
  const reach = (P, i, target, L = 0.56, maxLean = 1.0) => {
    const d = a => { P.body.rotation.x = a; return shoulder(P, i).distanceTo(target); };
    if (d(0) <= L) P.body.rotation.x = 0; else if (d(maxLean) > L) P.body.rotation.x = maxLean;
    else { let lo = 0, hi = maxLean; for (let k = 0; k < 20; k++) { const m = (lo + hi) / 2; if (d(m) > L) lo = m; else hi = m; } P.body.rotation.x = hi; }
    P.root.updateMatrixWorld(true); pointArm(P, i, target); return P.body.rotation.x; };
  // a stick held in the fist: aim so the tip hovers over a point (never into it)
  const pointStick = (P, i, point, len) => { const s = shoulder(P, i); const dx = Math.hypot(point.x - s.x, point.z - s.z); let h = 0.05; if (len > dx) h = Math.max(0.05, s.y - point.y - Math.sqrt(len * len - dx * dx)); pointArm(P, i, point.clone().add(V(0, h, 0))); return h; };
  // arm (a) plus a held stick (b) as a two-link chain: the hand sits where both lengths meet, above the shoulder-tip line
  const ik2 = (P, i, tip, a, b) => { const S = shoulder(P, i); const D = tip.clone().sub(S); const u = D.clone().normalize(); const d = clamp(D.length(), Math.abs(a - b) + 0.01, a + b - 0.002);
    const al = Math.acos(clamp((a * a + d * d - b * b) / (2 * a * d), -1, 1)); const up = V(0, 1, 0); const v = up.clone().addScaledVector(u, -up.dot(u)).normalize();
    pointArm(P, i, S.clone().addScaledVector(u, a * Math.cos(al)).addScaledVector(v, a * Math.sin(al))); return hand(P, i); };
  const stickTo = (obj, from, to) => { release(obj); obj.visible = true; obj.position.copy(from); obj.quaternion.setFromUnitVectors(V(0, -1, 0), to.clone().sub(from).normalize()); };
  const cam = (pos, tgt, fov = 40) => camSet(pos, tgt, fov);
  const path = (K, t) => {
    const n = K.length; let i = 0; while (i < n - 2 && t >= K[i + 1][0]) i++;
    const k0 = K[Math.max(0, i - 1)], k1 = K[i], k2 = K[Math.min(n - 1, i + 1)], k3 = K[Math.min(n - 1, i + 2)];
    let u = clamp((t - k1[0]) / (k2[0] - k1[0] || 1)); if (n === 2) u = lerp(u, easeInOut(u), 0.7); else if (i === 0) u = lerp(u, u * u * (2 - u), 0.6); else if (i === n - 2) u = lerp(u, 1 - (1 - u) * (1 - u) * (1 + u), 0.6);
    const cr = (a, b, c, d) => { const u2 = u * u, u3 = u2 * u; return 0.5 * (2 * b + (-a + c) * u + (2 * a - 5 * b + 4 * c - d) * u2 + (-a + 3 * b - 3 * c + d) * u3); };
    const v = j => [0, 1, 2].map(c => cr(k0[j][c], k1[j][c], k2[j][c], k3[j][c]));
    cam(V(...v(1)), V(...v(2)), lerp(k1[3] ?? 40, k2[3] ?? 40, u));
  };
  // a point moving through keyframes [t, Vector3], easing in and out of every key (it stops at each)
  const vpath = (K, t) => { let i = 0; while (i < K.length - 2 && t >= K[i + 1][0]) i++; if (t <= K[0][0]) return K[0][1].clone(); if (t >= K[K.length - 1][0]) return K[K.length - 1][1].clone();
    const u = easeInOut(clamp((t - K[i][0]) / (K[i + 1][0] - K[i][0]))); return K[i][1].clone().lerp(K[i + 1][1], u); };
  const ANCH = {}; const anchor = (k, v) => { ANCH[k] = v; };
  const narGesture = (t, t0, t1, side = 0, up = 0.85) => { const g = easeOut(range(t, t0, t0 + 0.4)) * (1 - easeInOut(range(t, t1 - 0.4, t1))); arm(NAR, side, -0.35 * g - 0.02, 0.06 + up * g); return g; };
  const SETS = ['office', 'street', 'maproom', 'madrid', 'sea', 'beach', 'cem'];
  const show = (...names) => { for (const k of SETS) G[k].visible = names.includes(k); };
  const OFFP = [W.briefcase, W.chain, W.folder, W.idcard, W.photo, W.loveLetter, W.bankLetter, W.receipt, W.env1, W.env2, W.bigEnv, W.wallet, W.stamp, W.inkpad];
  const hideFX = () => {
    PUFF.forEach(s => s.visible = false); MOTES.forEach(s => s.visible = false); seaMesh.visible = false;
    for (const o of [POINTER, BC2, ...RIFLES]) { release(o); o.visible = false; }
    OFFP.forEach(o => o.visible = false); W.ink.visible = false; W.officeLights.forEach(l => l.intensity = 0); W.mapLights.forEach(l => l.intensity = 0); W.madLamp.intensity = 0; W.flashLight.intensity = 0; W.flashBulb.material.emissiveIntensity = 0;
    Object.values(W.pieces).flat().forEach(p => p.visible = false); W.rakes.forEach(r => r.visible = false);
    W.lcas.forEach(l => l.visible = false); W.planes.forEach(p => p.visible = false); W.ships.forEach(s => s.visible = false);
    W.folderCover.rotation.z = 0; W.briefcase.userData.lid.rotation.x = 0; BC2.userData.lid.rotation.x = 0;
  };
  const lay = (o, x, z, yaw = 0, y = DESK_Y + 0.0045) => { o.visible = true; o.position.set(x, y, z); o.rotation.set(0, yaw, 0); };
  const officeBase = () => { W.officeLights[0].intensity = 2.2; W.officeLights[1].intensity = 5.5; };
  const motes = (c, sx, sy, sz, t, op = 0.45) => MOTES.forEach((s, i) => { const r1 = (i * 0.618) % 1, r2 = (i * 0.414) % 1, r3 = (i * 0.732) % 1; s.visible = true;
    s.position.set(c.x + (r1 - 0.5) * sx + Math.sin(t * 0.3 + i) * 0.05, c.y + ((r2 + t * 0.02) % 1 - 0.5) * sy, c.z + (r3 - 0.5) * sz); s.material.opacity = op * (0.4 + 0.6 * Math.abs(Math.sin(t * 0.7 + i))); });

  // ================= SHOTS =================
  // stamp keys (shot 4): the grip point over the ink pad, a dab, then onto the card as "William Martin" is spoken
  const PAD = V(-0.2, DESK_Y + 0.0045, -0.86), CARDP = V(0.04, DESK_Y + 0.0061, -0.66), GRIP = 0.106 * 1.55 + 0.002;
  const STAMPK = [[10.5, PAD.clone().add(V(0.02, 0.26, 0.04))], [12.5, PAD.clone().add(V(0, 0.15, 0))], [12.78, PAD.clone().add(V(0, 0.02 + GRIP, 0))], [12.92, PAD.clone().add(V(0, 0.02 + GRIP, 0))], [13.25, PAD.clone().add(V(0, 0.2, 0))],
    [14.25, CARDP.clone().add(V(0, 0.2, 0))], [14.58, CARDP.clone().add(V(0, GRIP, 0))], [14.74, CARDP.clone().add(V(0, GRIP, 0))], [15.1, CARDP.clone().add(V(0, 0.22, 0))], [15.6, CARDP.clone().add(V(0.06, 0.3, -0.05))]];
  // the letter into the briefcase (shot 5): the case lies with its hinge on the left; the officer lays the letter in,
  // pushes the lid over past upright, and lets it fall shut
  const CASE = V(0.5, DESK_Y + 0.0045, -0.74), ENV_IN = 16.8, ENV_Y = 0.07 * 1.45 + 0.004 + 0.035;
  const ENVK = [[15.55, CASE.clone().add(V(0.05, 0.42, -0.45))], [16.3, CASE.clone().add(V(0.0, 0.2, -0.06))], [ENV_IN, CASE.clone().add(V(0, ENV_Y, 0))]];
  const LID_OPEN = -1.85, LID_PUSH = -0.72;
  const lidA = t => t < 17.2 ? LID_OPEN : t < 17.55 ? lerp(LID_OPEN, LID_PUSH, easeInOut(range(t, 17.2, 17.55))) : t < 17.8 ? lerp(LID_PUSH, 0, Math.pow(range(t, 17.55, 17.8), 2)) : -0.05 * Math.sin(range(t, 17.8, 17.95) * Math.PI);
  const lidEdgeAt = a => { const L = W.briefcase.userData.lid, r = L.rotation.x; L.rotation.x = a; W.briefcase.updateMatrixWorld(true); const p = L.localToWorld(V(0, 0.06, 0.3)); L.rotation.x = r; W.briefcase.updateMatrixWorld(true); return p; };
  // the map moves (shot 9): [lon, lat] from -> to, start, end
  const MOVES = [
    { kind: 'tanks', from: [[5.6, 43.7], [6.4, 44.0]], to: [[8.5, 40.6], [9.4, 40.9]], a: 29.6, b: 30.9, rake: 0, who: 0 },
    { kind: 'tanks', from: [[19.4, 43.3], [20.4, 43.5], [21.2, 43.2]], to: [[21.3, 39.6], [22.3, 39.8], [21.8, 38.9]], a: 30.3, b: 31.7, rake: 1, who: 1 },
  ];
  const surfaceTilt = (o, lon, lat, yaw) => { const e = 0.08; const hx = (mapH(lon + e, lat) - mapH(lon - e, lat)) / (2 * e * 0.079), hz = (mapH(lon, lat + e) - mapH(lon, lat - e)) / (2 * e * 0.1);
    o.rotation.set(0, 0, 0); o.rotateY(yaw); const nrm = V(-hx, 1, hz).normalize(); o.quaternion.premultiply(new THREE.Quaternion().setFromUnitVectors(V(0, 1, 0), nrm)); };

  const SHOTS = [
    // ---- 1. the narrator in a London intelligence office, the briefcase on the desk ----
    ['open', 0, 4.45, t => {
      look(OFFICE, { focus: V(0, 1, -0.5), size: 6, dir: V(0.8, 0.8, 1.0) }); show('office'); officeBase();
      lay(W.briefcase, 0.28, -0.32, 0.12); lay(W.chain, 0.42, -0.14, Math.PI / 2 + 0.25, DESK_Y + 0.004); W.chain.scale.z = 0.75; lay(W.folder, -0.12, -0.64, -0.08, DESK_Y + 0.004); W.folder.visible = true;
      path([[0, [2.33, 1.5, 5.26], [0.86, 1.93, -1.07], 40], [4.45, [2.05, 1.52, 4.3], [0.9, 1.9, -1.0], 40]], t);
      const np = V(1.18, 0, 0.32); place(NAR, np, faceYaw(np, V(1.7, 0, 3.3)) - 0.12);
      say(NAR, t); if (amp(t) < 0.05) neutral(NAR); blink(NAR, t); lookAt(NAR, camera.position, 0.9);
      const g = narGesture(t, 2.25, 4.3, 0, 0.75); if (g > 0.3) NAR.neck.rotation.y -= 0.35 * (g - 0.3);
      arm(NAR, 1, -0.12 + Math.sin(t * 1.3) * 0.03, 0.08);
      motes(V(0.4, 1.6, -0.6), 3, 1.6, 2, t);
    }],
    // ---- 2. Whitehall, 1943: sandbags, a bus, barrage balloons ... and someone reading the paper ----
    ['street', 4.45, 6.95, t => {
      const X = STREET.x; look(STREETL, { focus: V(X, 0, -25), size: 40 }); show('street');
      W.bus.position.set(X + 1.95, 0, lerp(-110, -48, range(t, 4.15, 7.25)));
      const peds = [[0, X - 5.4, -6, 1, 1.25], [1, X - 6.6, -30, -1, 1.15], [2, X + 6.2, -12, 1, 1.3], [3, X + 5.0, -44, 1, 1.2], [4, X + 6.9, -36, -1, 1.1], [5, X - 5.2, -52, -1, 1.2], [6, X - 6.4, -22, 1, 1.3]];
      for (const [i, x, z0, dir, sp] of peds) { const P = PED[i]; const z = z0 + dir * sp * (t - 4.45); place(P, V(x, 0.11, z), dir > 0 ? 0 : Math.PI); walk(P, t * sp * 5.4 + i * 2.3); blink(P, t, i * 0.7); }
      // the bun guy, leaning on a lamp post with a newspaper, peeking over it
      const bp = V(X + 4.05, 0.11, -21.25); place(BUN, bp, -Math.PI / 2 + 0.55); arm(BUN, 0, -1.05, 0.28); arm(BUN, 1, -1.05, 0.28);
      BUN.body.rotation.z = -0.05; BUN.root.updateMatrixWorld(true); const m = hand(BUN, 0).add(hand(BUN, 1)).multiplyScalar(0.5); const fw = V(Math.sin(BUN.root.rotation.y), 0, Math.cos(BUN.root.rotation.y));
      W.newspaper.visible = true; W.newspaper.position.copy(m).addScaledVector(fw, 0.05).add(V(0, 0.1, 0)); W.newspaper.rotation.set(-0.15, BUN.root.rotation.y, 0);
      path([[4.45, [X + 0.6, 1.8, 10.5], [X - 0.8, 3.4, -50], 42], [6.95, [X + 0.3, 2.7, 6.8], [X - 1.0, 7.5, -70], 42]], t);
      lookAt(BUN, camera.position, 0.8); blink(BUN, t, 0.3); brows(BUN, 0.4, 0);
    }],
    // ---- 3. two officers over the file: Operation Mincemeat ----
    ['plan', 6.95, 10.5, t => {
      look(OFFICE, { focus: V(0, 1, -0.5), size: 6 }); show('office'); officeBase();
      lay(W.folder, -0.02, -0.62, 0.05, DESK_Y + 0.004); W.folderCover.rotation.z = Math.PI - 0.015 - 0.2 * (1 - easeOut(range(t, 6.95, 7.6)));
      lay(W.briefcase, 0.34, -0.3, 0.2);
      const np = V(0.02, 0, -1.42); place(NAVY, np, 0); blink(NAVY, t, 0.2); neutral(NAVY);
      const letter = W.folder.localToWorld(V(0.02, 0.03, -0.02)); reach(NAVY, 1, letter.clone().add(V(0.02, 0.03, 0.06)), 0.56, 0.9); reach(NAVY, 0, V(-0.32, DESK_Y + 0.05, -0.78), 0.56, NAVY.body.rotation.x); pointArm(NAVY, 1, letter.clone().add(V(0.02, 0.03, 0.06)));
      lookAt(NAVY, t > 8.5 && t < 9.5 ? V(1.4, 1.7, -0.5) : letter, 1); brows(NAVY, t > 8.4 ? 0.6 : 0, 0);
      const rp = V(1.5, 0, -0.62); place(RAF, rp, -Math.PI / 2 + 0.1); blink(RAF, t, 1.1); neutral(RAF);
      reach(RAF, 0, V(0.94, DESK_Y + 0.05, -0.5), 0.56, 0.5); arm(RAF, 1, -0.25, 0.1, 0.2); lookAt(RAF, t > 8.3 && t < 9.4 ? NAVY.root.position.clone().add(V(0, 1.7, 0)) : letter, 1);
      path([[6.95, [-1.95, 2.02, 2.95], [0.42, 1.0, -0.75], 38], [10.5, [-1.6, 1.92, 2.55], [0.45, 1.0, -0.72], 38]], t);
      motes(V(0.2, 1.4, -0.6), 2.5, 1.4, 2, t);
    }],
    // ---- 4. a fake identity: pocket litter, and the stamp on the identity card ----
    ['ident', 10.5, 15.55, t => {
      look(OFFICE, { focus: V(0, 1, -0.6), size: 4 }); show('office'); officeBase();
      lay(W.idcard, CARDP.x, CARDP.z, 0.06, DESK_Y + 0.0053); W.ink.visible = t > 14.6; W.ink.position.set(0.028, 0.0012, 0.006);
      lay(W.photo, -0.24, -0.5, -0.22); lay(W.loveLetter, -0.42, -0.74, 0.12); lay(W.env1, -0.3, -0.33, -0.08, DESK_Y + 0.002); lay(W.receipt, 0.3, -0.46, 0.3); lay(W.bankLetter, 0.36, -0.78, -0.12, DESK_Y + 0.0105 + 0.0045); lay(W.wallet, 0.12, -0.38, 0.25);
      lay(W.inkpad, PAD.x, PAD.z, 0.1);
      const np = V(0.12, 0, -1.48); place(NAVY, np, 0); blink(NAVY, t, 0.5); neutral(NAVY);
      const g = vpath(STAMPK, t); reach(NAVY, 0, g, 0.56, 1.0); arm(NAVY, 1, -0.2 - NAVY.body.rotation.x * 0.6, 0.12);
      W.stamp.visible = true; W.stamp.position.copy(g); W.stamp.rotation.set(0, 0.1, 0); lookAt(NAVY, CARDP, 1);
      path([[10.5, [0.02, 2.02, -0.2], [0.0, DESK_Y, -0.6], 42], [12.9, [0.03, 1.95, -0.1], [0.01, DESK_Y, -0.62], 40], [15.55, [0.05, 1.62, 0.32], [0.04, DESK_Y, -0.7], 36]], t);
    }],
    // ---- 5. the letter goes into the briefcase; the lid shuts ----
    ['docs', 15.55, 18.65, t => {
      look(OFFICE, { focus: V(0, 1, -0.6), size: 4, dir: V(0.9, 0.85, 0.8) }); show('office'); officeBase();
      lay(W.briefcase, CASE.x, CASE.z, Math.PI / 2, CASE.y); W.briefcase.userData.lid.rotation.x = lidA(t);
      lay(W.chain, CASE.x + 0.26, CASE.z + 0.02, Math.PI / 2 - 0.3, DESK_Y + 0.0045); W.chain.scale.z = 0.5;
      lay(W.folder, -0.48, -0.78, 0.3, DESK_Y + 0.004);
      const np = V(0.695, 0, -1.36); place(NAVY, np, 0); blink(NAVY, t, 0.8); neutral(NAVY);
      const rest = CASE.clone().add(V(0.03, 0.152 + 0.062, -0.06)); // a pat on the shut lid
      let tgt;
      if (t < ENV_IN) tgt = vpath(ENVK, t);
      else if (t < 17.2) tgt = vpath([[ENV_IN, ENVK[2][1]], [17.0, ENVK[2][1].clone().add(V(-0.06, 0.2, -0.04))], [17.2, lidEdgeAt(LID_OPEN)]], t);
      else if (t < 17.55) tgt = lidEdgeAt(lidA(t));
      else tgt = vpath([[17.55, lidEdgeAt(LID_PUSH)], [17.8, rest.clone().add(V(0, 0.12, 0))], [17.95, rest], [18.65, rest]], t);
      reach(NAVY, 0, tgt, 0.56, 1.0); pointStick(NAVY, 1, V(1.0, DESK_Y + 0.06, -0.94), 0.56); lookAt(NAVY, CASE, 1);
      const ep = (t < ENV_IN ? vpath(ENVK, t) : ENVK[2][1].clone()).add(V(0, -0.035, 0)); W.bigEnv.visible = true; W.bigEnv.position.copy(ep); W.bigEnv.rotation.set(0, Math.PI / 2 + 0.04, 0);
      if (t > 17.8) brows(NAVY, 0.3, 0);
      path([[15.55, [1.3, 2.0, 2.05], [0.55, 1.0, -0.8], 36], [18.65, [1.1, 1.85, 1.75], [0.55, 1.0, -0.82], 36]], t);
    }],
    // ---- 6. the fake plan on the map: Greece, not Sicily ----
    ['mapuk', 18.65, 22.4, t => {
      const X = MAPR.x, Z = MAPR.z; look(MAPUK, { focus: V(X, 1, Z), size: 4 }); show('maproom'); W.mapLights.forEach(l => { l.intensity = 3.2; l.color.set('#ffe2b0'); }); W.mapLamps.forEach(b => b.material.color.set('#fff0d0'));
      const F = W.pieces.flags; F[0].visible = true; F[0].position.copy(mapPos(21.9, 37.45)); F[1].visible = true; F[1].position.copy(mapPos(14.1, 37.45)); F[1].scale.setScalar(0.85);
      const ap = V(X + 0.75, 0, Z - 1.45); place(ARMY, ap, -0.05); blink(ARMY, t, 0.4); neutral(ARMY);
      const tgtG = mapPos(22.0, 37.7), tgtS = mapPos(14.2, 37.6); const k = easeInOut(range(t, 21.05, 21.55)); const aim = tgtG.clone().lerp(tgtS, k);
      const tip = aim.clone().add(V(0, 0.03, 0)); reach(ARMY, 0, tip, 0.56 + 1.0 - 0.01, 0.7); const hp = ik2(ARMY, 0, tip, 0.56, 1.0); stickTo(POINTER, hp, tip);
      arm(ARMY, 1, 0.1 - ARMY.body.rotation.x * 0.8, 0.1); lookAt(ARMY, aim, 1);
      const np = V(X + 1.55, 0, Z - 1.5); place(NAVY, np, -0.2); blink(NAVY, t, 1.3); neutral(NAVY); arm(NAVY, 0, 0.2, 0.1); arm(NAVY, 1, 0.2, 0.1); lookAt(NAVY, aim, 0.8);
      anchor('greece', mapPos(21.9, 37.45).add(V(0, 0.09, 0))); anchor('sicily', mapPos(14.1, 37.45).add(V(0, 0.08, 0)));
      path([[18.65, [X + 0.6, 2.5, Z + 2.1], [X + 0.62, TABLE_Y, Z + 0.06], 42], [22.4, [X + 0.66, 2.42, Z + 1.92], [X + 0.64, TABLE_Y, Z + 0.08], 42]], t);
    }],
    // ---- 7. off Huelva, 30 April 1943: from the submarine before dawn to the fishing boat in the morning ----
    ['sea', 22.4, 25.2, t => {
      const X = SEA.x; const kd = easeInOut(range(t, 22.6, 23.6)), km = easeInOut(range(t, 23.6, 24.6));
      const L = t < 23.6 ? mixLook(SEA_N, SEA_D, kd) : mixLook(SEA_D, SEA_M, km); look(L, { focus: V(X - 10, 0, -10), size: 40, far: 4000 }); show('sea');
      W.moon.material.opacity = 1 - kd; W.moon.visible = kd < 1; W.stars.material.opacity = 1 - kd;
      setSea(X, -20, t, '#' + new THREE.Color('#1e3452').lerp(new THREE.Color('#465a78'), kd).lerp(new THREE.Color('#3c6a88'), km).getHexString());
      // the submarine slips away and dives
      const ks = range(t, 22.4, 23.9); W.sub.visible = ks < 1; W.sub.position.set(X - 16 - 40 * easeInOut(ks), lerp(0, -9, easeInOut(range(t, 22.8, 23.9))), -58); W.sub.rotation.set(0, Math.PI - 0.25, 0);
      CREW.forEach((P, i) => { const p = W.sub.localToWorld(V(1.5 + i * 1.2, 4.83, i ? 0.5 : -0.4)); if (p.y < 0.5) return; place(P, p, W.sub.rotation.y - Math.PI / 2); arm(P, 0, -0.1, 0.06); });
      // the body, face down in an inflated life jacket, the briefcase chained beside him
      const by = seaY(X, 0, t); place(MARTIN, V(X + 0.9, by - 0.05, 0), 0); MARTIN.root.rotation.order = 'YXZ'; MARTIN.root.rotation.set(Math.PI / 2 + Math.sin(t * 1.1) * 0.03, -Math.PI / 2 + 0.3, Math.sin(t * 0.8) * 0.05);
      arm(MARTIN, 0, 0.3, 0.35); arm(MARTIN, 1, 0.1, 0.45); MARTIN.eyes.forEach(e => e.scale.y = 0.1);
      BC2.visible = true; BC2.position.set(X + 0.35, seaY(X + 0.35, 0.75, t) - 0.035, 0.75); BC2.rotation.set(Math.sin(t * 1.4) * 0.08, 0.6, Math.sin(t * 1.1) * 0.06);
      // the sardine boat comes in with the morning
      const kb = easeOut(range(t, 23.55, 25.2)); const bx = X - 46 + 37 * kb, bz = -10 + 4.5 * kb; W.fishBoat.visible = t > 23.5; W.fishBoat.position.set(bx, seaY(bx, bz, t) * 0.6 - 0.05, bz); W.fishBoat.rotation.set(Math.sin(t * 1.2) * 0.04, 0.12, Math.sin(t * 1.5) * 0.03);
      if (t > 23.5) { W.fishBoat.updateMatrixWorld(true); const f0 = W.fishBoat.localToWorld(V(1.0, 0.55, 0.45)); place(FISH[0], f0, W.fishBoat.rotation.y + Math.PI / 2 - 0.4); pointArm(FISH[0], 0, V(X + 0.5, by + 0.3, 0)); arm(FISH[0], 1, -0.3, 0.1); lookAt(FISH[0], V(X, by, 0)); brows(FISH[0], range(t, 24.4, 24.8), 0); blink(FISH[0], t);
        const f1 = W.fishBoat.localToWorld(V(-2.7, 0.55, -0.2)); place(FISH[1], f1, W.fishBoat.rotation.y + Math.PI / 2); arm(FISH[1], 0, -0.6, 0.1); arm(FISH[1], 1, -0.5, 0.1); lookAt(FISH[1], V(X, by, 0)); }
      path([[22.4, [X + 3.2, 1.5, 6.2], [X - 15.6, -3.2, -51], 42], [23.5, [X + 3.6, 1.45, 5.4], [X - 18, -3.0, -36], 42], [25.2, [X + 5.3, 1.1, 2.6], [X - 9.6, -1.4, -4.4], 42]], t);
    }],
    // ---- 8. Madrid, May 1943: the letter is photographed ----
    ['madrid', 25.2, 27.85, t => {
      const X = MAD.x; look(MADRID, { focus: V(X, 1, -1), size: 4 }); show('madrid'); W.madLamp.intensity = 3.2;
      const fl = Math.max(0, 1 - Math.abs(t - FLASH - 0.03) / 0.12); W.flashBulb.material.emissiveIntensity = 8 * fl; W.flashLight.intensity = 4.5 * fl;
      const ap = V(X + 0.42, 0, -1.5); place(AGENT, ap, -0.1); blink(AGENT, t, 0.6); neutral(AGENT);
      const btn = V(X + 0.07, DESK_Y + 0.625, -0.86); const press = vpath([[25.2, btn.clone().add(V(0.08, 0.1, -0.05))], [26.3, btn.clone().add(V(0.01, 0.05, 0))], [26.55, btn.clone().add(V(0, 0.012, 0))], [26.75, btn.clone().add(V(0, 0.012, 0))], [27.3, btn.clone().add(V(0.03, 0.08, -0.04))]], t);
      reach(AGENT, 0, press, 0.56, 0.7); arm(AGENT, 1, -0.15, 0.1); lookAt(AGENT, W.madLetter.position, 1);
      path([[25.2, [X - 0.6, 1.66, 1.6], [X + 0.18, 0.98, -1.0], 40], [27.85, [X - 0.4, 1.55, 1.25], [X + 0.15, 0.98, -1.0], 40]], t);
      motes(V(X, 1.3, -0.9), 1.5, 1.0, 1.2, t, 0.35);
    }],
    // ---- 9. German high command: forces shift to Sardinia and Greece ----
    ['mapde', 27.85, 32.65, t => {
      const X = MAPR.x, Z = MAPR.z; look(MAPDE, { focus: V(X, 1, Z), size: 4 }); show('maproom'); W.mapLights.forEach(l => { l.intensity = 2.6; l.color.set('#e8f0ff'); }); W.mapLamps.forEach(b => b.material.color.set('#eef4ff'));
      // two officers, each pushing one group of pieces south with a rake, stepping forward as they push
      let ti = 0;
      for (const M of MOVES) { const kk = range(t, M.a, M.b), k = easeInOut(kk); const n = M.from.length; const lead = V(0, 0, 0); const dirv = V((M.to[0][0] - M.from[0][0]) * 0.079, 0, -(M.to[0][1] - M.from[0][1]) * 0.1).normalize();
        for (let j = 0; j < n; j++) { const lon = lerp(M.from[j][0], M.to[j][0], k), lat = lerp(M.from[j][1], M.to[j][1], k); const p = W.pieces.tanks[ti++];
          const yaw = Math.atan2(-(M.to[j][1] - M.from[j][1]) * 0.1, (M.to[j][0] - M.from[j][0]) * 0.079); p.visible = true; p.position.copy(mapPos(lon, lat)); surfaceTilt(p, lon, lat, -yaw); lead.add(p.position); }
        lead.multiplyScalar(1 / n);
        const R = W.rakes[M.rake], P = GER[M.who]; R.visible = true; const behind = lead.clone().addScaledVector(dirv, -0.075 - (n > 2 ? 0.03 : 0)); const blon = (behind.x - X) / 0.079 + 10, blat = -(behind.z - Z) / 0.1 + 38.3;
        const head = V(behind.x, TABLE_Y + mapH(blon, blat) + 0.002, behind.z), base = head.clone().add(V(0, 0.03, 0));
        place(P, V(head.x + (M.who ? 0.55 : 0.3), 0, head.z - 1.21), 0); blink(P, t, M.who * 0.9); neutral(P);
        if (kk > 0 && kk < 1) walk(P, kk * Math.PI, 0.6);
        P.body.rotation.x = 0.08; P.root.updateMatrixWorld(true); const S = shoulder(P, 0); pointArm(P, 0, S.clone().add(V(0, -0.56 * Math.sin(0.56), 0.56 * Math.cos(0.56)))); const hd = hand(P, 0);
        arm(P, 1, 0.04, 0.1); lookAt(P, head, 1);
        const hv = hd.clone().sub(head); R.position.copy(head); R.rotation.set(0, Math.atan2(hv.x, hv.z), 0);
        const e = Math.atan2(hd.y - base.y, Math.hypot(hv.x, hv.z)), len = hd.distanceTo(base) + 0.16, pole = R.children[1]; pole.scale.set(1, len / 1.6, 1); pole.rotation.set(Math.PI / 2 - e, 0, 0); pole.position.set(0, 0.03 + Math.sin(e) * len / 2, Math.cos(e) * len / 2); }
      // torpedo boats already moved to Greek waters
      [[20.3, 37.6], [20.9, 37.1]].forEach(([lon, lat], j) => { const b = W.pieces.boats[j]; b.visible = true; b.position.copy(mapPos(lon, lat)); surfaceTilt(b, lon, lat, 0.4); });
      anchor('sard', mapPos(9.1, 40.2).add(V(0, 0.03, 0))); anchor('greece2', mapPos(22.0, 39.0).add(V(0, 0.03, 0)));
      path([[27.85, [X + 0.22, 2.72, Z + 2.2], [X + 0.26, TABLE_Y, Z + 0.08], 42], [32.65, [X + 0.46, 2.6, Z + 2.0], [X + 0.44, TABLE_Y, Z + 0.1], 42]], t);
    }],
    // ---- 10. Sicily, 10 July 1943: the ramps go down ----
    ['sicily', 32.65, 35.85, t => {
      const X = BEACH.x; look(SICILY, { focus: V(X, 0, 4), size: 30, dir: V(0.75, 0.38, -0.6) }); show('beach');
      setSea(X, 60, t, '#3e6a80', (x, z) => clamp((z - 1) / 9));
      const seabed = z => (z > 0 ? -0.12 * z : -0.045 * z);
      const runIn = (1 - easeOut(range(t, 32.65, 33.85))) * 4.5; const crafts = [[0, X, 9.5 + runIn, null], [1, X - 9, 6.2, 0], [2, X + 9.5, lerp(26, 13.5, easeOut(range(t, 32.65, 35.85))), null], [3, X - 24, lerp(44, 34, range(t, 32.65, 35.85)), null]];
      for (const [i, x, z, fixed] of crafts) { const C = W.lcas[i]; C.visible = true; C.position.set(x, i < 2 ? 0 : seaY(x, z, t) * 0.5, z); C.rotation.set(i < 2 ? 0 : Math.sin(t * 1.3 + i) * 0.02, 0, 0);
        const R = C.userData.ramp; R.position.y = 0.24; R.rotation.x = i === 1 ? -0.27 : i === 0 ? lerp(Math.PI / 2 - 0.04, -0.27, easeInOut(range(t, 33.95, 34.5))) : Math.PI / 2 - 0.04; }
      // the hero craft: six men wait, then the front pair step out down the ramp
      const rampY = z => (z > 4 ? 0.3 : z > 2.03 ? 0.3 - (4 - z) / 1.97 * 0.54 : seabed(z));
      for (let k = 0; k < 6; k++) { const P = SOLD[k]; const col = k % 2 ? 0.58 : -0.58, row = Math.floor(k / 2); const z0 = 5.0 + row * 1.25; const start = 34.3 + row * 0.45 + (k % 2) * 0.15;
        const s = Math.max(0, t - start) * 1.6; const z = z0 - s + runIn; place(P, V(X + col, rampY(z - runIn), z), Math.PI); if (s > 0) walk(P, s * 5.2 + k * 0.9, Math.min(1, s * 3)); else { arm(P, 0, -0.1 + Math.sin(t * 2 + k) * 0.03, 0.08); }
        blink(P, t, k * 0.4); neutral(P); const r = RIFLES[k]; r.visible = true; P.root.updateMatrixWorld(true); P.body.add(r); r.position.set(0.12, 0.35, -0.2); r.rotation.set(0, 0, 0.45); }
      // the second craft has landed: men walking up the beach
      for (let k = 6; k < 12; k++) { const P = SOLD[k]; const j = k - 6; const z = 2.2 - ((t - 32.65) * 1.3 + j * 1.6); const x = X - 9 + (j % 2 ? 0.55 : -0.55) + (j % 3) * 0.3; place(P, V(x, seabed(z), z), Math.PI - 0.05); walk(P, (t - 32.65) * 6.8 + j * 1.7); blink(P, t, j); neutral(P);
        const r = RIFLES[k]; r.visible = true; P.body.add(r); r.position.set(0.12, 0.35, -0.2); r.rotation.set(0, 0, 0.45); }
      W.planes.forEach((p, i) => { p.visible = true; p.position.set(X - 40 + i * 30, 90 + i * 8, lerp(640, -60, range(t, 31.6 + i * 0.5, 37.2 + i * 0.5))); p.rotation.set(0, 0, 0); });
      W.ships.forEach((s, i) => { s.visible = true; s.position.set(X - 230 + i * 120, -0.5, 420 + (i % 2) * 90); s.rotation.set(0, 0.2 - i * 0.08, 0); });
      // smoke rising far inland
      for (let i = 0; i < 18; i++) { const p = PUFF[i]; p.visible = true; const c = i % 3, k = ((t * 0.08 + i * 0.137) % 1); p.material.color.set('#7a746c'); p.material.opacity = 0.35 * Math.sin(Math.PI * k);
        p.position.set(X - 60 + c * 55 + Math.sin(i) * 4, 6 + k * 40, -140 - c * 30); const sc = 10 + k * 26; p.scale.set(sc, sc, 1); }
      path([[32.65, [X + 4.5, 2.2, -4.5], [X - 0.3, 1.0, 9.0], 42], [35.85, [X + 2.3, 1.35, -0.4], [X - 0.3, 1.05, 7.5], 42]], t);
    }],
    // ---- 11. Huelva today: the grave ----
    ['grave', 35.85, 43.0, t => {
      const X = CEM.x; look(HUELVA, { focus: V(X, 0, -2), size: 9 }); show('cem');
      const np = V(X + 1.08, 0, -2.35); place(NAR, np, faceYaw(np, V(X + 1.4, 0, 3)) - 0.2); say(NAR, t); blink(NAR, t, 0.5);
      if (amp(t) < 0.05) neutral(NAR); arm(NAR, 0, -0.08, 0.07); arm(NAR, 1, -0.08, 0.07);
      const g = narGesture(t, 37.0, 39.6, 0, 0.55);
      path([[35.85, [X + 0.02, 0.74, -2.02], [X - 0.02, 0.66, -3.2], 38], [37.7, [X + 0.45, 1.5, 1.9], [X + 0.55, 1.05, -2.7], 40], [43.0, [X + 1.05, 2.05, 3.7], [X + 0.45, 1.0, -2.6], 40]], t);
      lookAt(NAR, t < 39.9 ? camera.position : W.headstoneFace, 0.9);
      if (t > 39.9) NAR.neck.rotation.x = Math.max(NAR.neck.rotation.x, 0.25);
    }],
  ];

  const applyShot = (sh, t) => {
    CAST.forEach(P => { P.root.visible = false; });
    hideFX();
    sh[3](t);
    if (window.CAM) cam(V(...window.CAM[0]), V(...window.CAM[1]), window.CAM[2] || 40);
    sky.position.copy(camera.position);
  };
  window.renderFrame = tIn => {
    const t = Math.min(tIn, DURATION - 1 / FPS);
    const i = SHOTS.findIndex(s => t >= s[1] && t < s[2]), sh = SHOTS[Math.max(0, i)];
    const prevShot = i > 0 && t < sh[1] + DISSOLVE ? SHOTS[i - 1] : null;
    if (prevShot) { applyShot(prevShot, t); composer.render(); prevCtx.clearRect(0, 0, 1080, 1920); prevCtx.drawImage(renderer.domElement, 0, 0); prevCanvas.style.opacity = 1 - ease(range(t, sh[1], sh[1] + DISSOLVE)); }
    else prevCanvas.style.opacity = 0;
    for (const k in ANCH) delete ANCH[k];
    applyShot(sh, t);
    composer.render();
    camera.updateMatrixWorld(); const PINS = {};
    for (const k in ANCH) { const p = ANCH[k].clone().project(camera); PINS[k] = { x: (p.x + 1) * 540, y: (1 - p.y) * 960, z: p.z }; }
    updateOverlay(t, PINS);
  };
  window.DBG = { W, NAR, BUN, camera, SHOTS };
  window.overlayEvents = overlayEvents;
  window.DURATION = DURATION;
  window.renderFrame(0);
  window.ready = true;
}
init().catch(e => { console.error(e); window.initError = String(e && e.stack || e); });
