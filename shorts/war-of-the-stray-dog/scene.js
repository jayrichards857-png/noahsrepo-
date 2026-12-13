// The War of the Stray Dog (Greece and Bulgaria, October 1925): vertical low-poly documentary Short.
// Every frame is a pure function of time.
import { THREE, clamp, lerp, range, ease, easeOut, easeInOut, rng, V, mat, mesh, box, cyl, at, createRenderer } from './engine.js';
import { makeBlocky, rest, arm, talk, blink, brows, walk, run, resetLegs, neutral, groundSnap, crouch, sit } from './blocky.js';
import { makeDog, dogRest, dogWag, dogBlink, dogPant, dogBark, dogLook, dogEars, dogSit, dogTrot, dogRun, dogGround } from './dog.js';
import { buildWorld, MTN, TOWN, SOFIA, PARIS, MAPR, ARCH, DESK_Y, TABLE_Y, groundH, pathX, crestZ, STONES, SENTRY, SENTRY_YAW, waveFlag, mapPos, makePaper, makeRifle, TEX } from './sets.js';
import { initOverlay, updateOverlay, setCaptions, overlayEvents, FLASHES } from './overlay.js';

const FPS = 30, DURATION = 56.0, DISSOLVE = 0.3;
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
  const BALK = await (await fetch('balkmap.json')).json();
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
  const MORNING = { top: '#5f92cc', mid: '#f0dcc2', bottom: '#8a8a70', fog: ['#d6d2c4', 70, 1100], hemiC: ['#eef0f4', '#5a5438', 1.05], keyC: ['#ffe4bc', 2.6], dir: V(0.75, 0.5, 0.45), sunC: '#ffe0b0', exposure: 1.04 };
  const AFTERNOON = { top: '#5a8ccc', mid: '#e6dcc8', bottom: '#8a8a70', fog: ['#d8d4c4', 80, 1200], hemiC: ['#eef0f4', '#5a5438', 1.0], keyC: ['#fff0d6', 2.7], dir: V(-0.45, 0.78, 0.42), sunC: '#fff0d0', exposure: 1.02 };
  const TOWNL = { top: '#5a86c4', mid: '#f2d4ae', bottom: '#8a7a68', fog: ['#e8d4b8', 60, 420], hemiC: ['#f0e6d8', '#6a5a44', 1.0], keyC: ['#ffd8a4', 2.7], dir: V(-0.75, 0.52, 0.45), sunC: '#ffd8a8', exposure: 1.04 };
  const MAPL = { top: '#141008', mid: '#141008', bottom: '#141008', hemiC: ['#c8b498', '#1a140e', 0.4], keyC: ['#ffe0b0', 1.5], dir: V(0.15, 1, 0.3), exposure: 1.1 };
  const SOFIAL = { top: '#1a1410', mid: '#1a1410', bottom: '#1a1410', hemiC: ['#8a8aa8', '#2a1e16', 0.5], keyC: ['#ffc898', 0.55], dir: V(0.2, 0.6, -1), exposure: 1.12 };
  const PARISL = { top: '#e8e0d0', mid: '#e8e0d0', bottom: '#8a7a60', hemiC: ['#fff6e8', '#6a5a44', 0.95], keyC: ['#fff2dc', 2.4], dir: V(-1, 0.55, 0.15), exposure: 1.04 };
  const DUSK = { top: '#34446e', mid: '#f0905a', bottom: '#5a4a48', fog: ['#c88a6a', 60, 900], hemiC: ['#c8a8b0', '#3a3028', 0.85], keyC: ['#ffa864', 2.3], dir: V(-0.9, 0.2, 0.25), sunC: '#ffb070', exposure: 1.08 };
  const ARCHL = { top: '#d8dce0', mid: '#d8dce0', bottom: '#6a6460', hemiC: ['#eef2f8', '#5a5048', 0.95], keyC: ['#f4f8ff', 1.4], dir: V(-1, 0.5, 0.35), exposure: 1.06 };
  const GOLDEN = { top: '#4a6aa8', mid: '#f6b07a', bottom: '#6a5a48', fog: ['#e0a882', 80, 1300], hemiC: ['#f0d0c0', '#4a4030', 1.0], keyC: ['#ffb878', 2.5], dir: V(-0.8, 0.3, 0.5), sunC: '#ffc890', exposure: 1.06 };
  const look = (L, o) => env({ ...L, ...o });

  // ================= WORLD =================
  const W = buildWorld(scene, BALK), G = W.G;
  const softTex = () => { const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d'); const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64); gr.addColorStop(0, 'rgba(255,255,255,0.9)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(c); };
  const dustTex = softTex();
  const sprite = (c, op = 1) => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: dustTex, color: c, transparent: true, depthWrite: false, opacity: op })); s.userData.noAO = true; scene.add(s); return s; };
  const PUFF = Array.from({ length: 40 }, () => sprite('#d8c4a0'));
  const MIST = Array.from({ length: 24 }, () => sprite('#f4eee6', 0.5));
  const MOTES = Array.from({ length: 36 }, () => { const s = sprite('#ffe2b0', 0.5); s.scale.set(0.02, 0.02, 1); return s; });
  const FLASH = sprite('#ffd890', 1); FLASH.material.blending = THREE.AdditiveBlending;
  const flashLight = new THREE.PointLight('#ffc070', 0, 12, 1.5); scene.add(flashLight);
  // birds: a body and two flapping wings
  const BIRDS = Array.from({ length: 16 }, (_, i) => { const g = new THREE.Group(); const m = mat('#2a2622', { rough: 0.8 });
    at(mesh(box(0.08, 0.06, 0.24), m, { cast: false }), 0, 0, 0, g); const wings = [-1, 1].map(s => { const w = at(new THREE.Group(), 0.03 * s, 0.01, 0, g); at(mesh(box(0.28, 0.012, 0.11), m, { cast: false }), 0.14 * s, 0, 0, w); return w; });
    g.userData.wings = wings; scene.add(g); return g; });
  const flapBirds = (t, list) => list.forEach(([b, p, yaw, ph]) => { b.visible = true; b.position.copy(p); b.rotation.set(0, yaw, 0); const f = Math.sin(t * 16 + ph) * 0.7; b.userData.wings[0].rotation.z = -f; b.userData.wings[1].rotation.z = f; });

  // ================= CAST =================
  const NAR = makeBlocky({ skin: '#f1caa6', hair: 'curly', hairColor: '#6b4124', browColor: '#4a2c18', shirt: '#231b17', sleeves: 'short', pants: '#2c3650', shoes: '#f0f0f0', seed: 11 });
  const BUN = makeBlocky({ seed: 33, skin: '#CF956F', hair: 'bun', hairColor: '#1D1712', browColor: '#1D1712', mustache: 'thin', soulPatch: true, chains: '#cfd3d8', shirt: '#151517', sleeves: 'short', pants: '#34466A', shoes: '#ECECEC' });
  const DOG = makeDog({ coat: '#c8955a', chest: '#f2e6cc', dark: '#7a4e2a' });
  // soldiers of 1925 (composite characters, not portraits; no insignia)
  const GSK = ['#e8bc96', '#d8a47c', '#f0c8a6', '#c89268', '#e4b48c', '#d49a72'];
  const greek = (seed, o = {}) => makeBlocky({ seed, skin: GSK[seed % 6], hair: 'short', hairColor: '#1e1814', browColor: '#1e1814', shirt: '#8a7a52', tunic: true, sleeves: 'long', pants: '#8a7a52', shoes: '#3a2a1c', puttees: '#7a6c4a', hat: 'kepi', hatColor: '#7e6e4a', bandColor: '#5e5038', mustache: seed % 3 === 0, ...o });
  const GSOL = greek(300);                                   // the soldier who ran after his dog
  const GCOL = Array.from({ length: 12 }, (_, i) => greek(310 + i));
  const GOFF = greek(330, { sam: true, mustache: true, hatColor: '#6e5e3e', bandColor: '#3a2e20', shoes: '#2a1a10', puttees: '#3a2a1c' });
  const BSK = ['#ecc4a0', '#e0b48e', '#f2cfae', '#d8aa84'];
  const bulgar = (seed, o = {}) => makeBlocky({ seed, skin: BSK[seed % 4], hair: 'short', hairColor: '#2a2018', browColor: '#2a2018', shirt: '#6a7062', tunic: true, sleeves: 'long', pants: '#5e6458', shoes: '#1e1a16', hat: 'peaked', hatColor: '#5e6658', bandColor: '#3e4438', mustache: seed % 2 === 0, ...o });
  const BSEN = bulgar(400);
  const BDEF = [bulgar(401), bulgar(402, { mustache: true }), bulgar(403)];
  const TOWNS = [makeBlocky({ seed: 451, skin: '#e2b48c', hair: 'short', hairColor: '#2a2018', shirt: '#e8e0cc', vest: '#3a2a20', sleeves: 'long', pants: '#3a3430', shoes: '#2a1e16', hat: 'softcap', hatColor: '#3a3430', mustache: true }),
    makeBlocky({ seed: 452, skin: '#ecc4a0', hair: 'bob', hairColor: '#2a2018', shirt: '#6a3a3a', sleeves: 'long', pants: '#3a2e2a', shoes: '#2a1e16', scarf: '#8a3a2e', skirt: '#2e2a30' }),
    makeBlocky({ seed: 453, skin: '#d8a882', hair: 'grey', hairColor: '#b9b4ac', browColor: '#8a8680', shirt: '#d8d0bc', vest: '#4a3a2a', sleeves: 'long', pants: '#4a4038', shoes: '#2a1e16', mustache: 'wide' })];
  // Sofia and Paris (generic officials and delegates)
  const DIPL = makeBlocky({ seed: 501, skin: '#eec8a6', hair: 'side', hairColor: '#2a2420', browColor: '#2a2420', suit: '#2a2c34', tie: '#5a2a2a', shirt: '#2a2c34', sleeves: 'long', pants: '#2a2c34', shoes: '#121212', mustache: true });
  const OPER = makeBlocky({ seed: 502, skin: '#e6ba94', hair: 'short', hairColor: '#3a2a1e', browColor: '#3a2a1e', shirt: '#e8e2d2', vest: '#3a3a3e', sleeves: 'long', pants: '#3a3a3e', shoes: '#141414', glasses: true });
  const DELS = [
    makeBlocky({ seed: 601, skin: '#efc8a4', hair: 'grey', hairColor: '#c8c4bc', browColor: '#9a968e', suit: '#24262e', tie: '#1c1c1c', shirt: '#24262e', sleeves: 'long', pants: '#24262e', shoes: '#121212', mustache: true }),  // the chair
    makeBlocky({ seed: 602, skin: '#f2d0b0', hair: 'side', hairColor: '#7a5a3a', suit: '#3a3a40', tie: '#2a3a5a', shirt: '#3a3a40', sleeves: 'long', pants: '#3a3a40', shoes: '#121212', glasses: true }),
    makeBlocky({ seed: 603, skin: '#e8c09a', hair: 'bald', hairColor: '#6a5a4a', suit: '#2c2e36', tie: '#5a2a2a', shirt: '#2c2e36', sleeves: 'long', pants: '#2c2e36', shoes: '#121212', beard: '#5a4a3a' }),
    makeBlocky({ seed: 604, skin: '#e0b48c', hair: 'short', hairColor: '#1a1612', suit: '#30323a', tie: '#1c1c1c', shirt: '#30323a', sleeves: 'long', pants: '#30323a', shoes: '#121212', mustache: true }),   // Greek delegate
    makeBlocky({ seed: 605, skin: '#ecc4a0', hair: 'side', hairColor: '#2a2018', suit: '#3a342e', tie: '#3a4a2a', shirt: '#3a342e', sleeves: 'long', pants: '#3a342e', shoes: '#121212' }),                   // Bulgarian delegate
    makeBlocky({ seed: 606, skin: '#d8ae86', hair: 'short', hairColor: '#1a1612', suit: '#26282e', tie: '#4a2a3a', shirt: '#26282e', sleeves: 'long', pants: '#26282e', shoes: '#121212', glasses: true }),
    makeBlocky({ seed: 607, skin: '#c48e66', hair: 'grey', hairColor: '#a8a49c', suit: '#34363e', tie: '#1c1c1c', shirt: '#34363e', sleeves: 'long', pants: '#34363e', shoes: '#121212', mustache: 'thin' })];
  const CAST = []; const add = P => { scene.add(P.root); CAST.push(P); P.root.visible = false; return P; };
  [NAR, BUN, GSOL, ...GCOL, GOFF, BSEN, ...BDEF, ...TOWNS, DIPL, OPER, ...DELS].forEach(add);
  scene.add(DOG.root);
  // props
  const RIFLE_N = 20; const RIFLES = Array.from({ length: RIFLE_N }, () => { const r = makeRifle(); scene.add(r); return r; });
  const NEWS = makePaper(TEX.paper1925, 0.42, 0.56); scene.add(NEWS);
  const BUNPAPER = makePaper(TEX.paperOld, 0.36, 0.48); scene.add(BUNPAPER);
  const DPAPER = makePaper(TEX.telegram, 0.21, 0.28); scene.add(DPAPER);
  const RES = makePaper(TEX.typedPage, 0.21, 0.28); scene.add(RES);

  // ================= HELPERS =================
  const place = (P, pos, yaw = 0) => { P.root.visible = true; P.root.position.copy(pos); P.root.rotation.order = 'XYZ'; P.root.rotation.set(0, yaw, 0); rest(P); resetLegs(P); P.body.position.z = 0; P.body.rotation.set(0, 0, 0); };
  const placeDog = (pos, yaw = 0) => { DOG.root.visible = true; DOG.root.position.copy(pos); DOG.root.rotation.set(0, yaw, 0); dogRest(DOG); };
  const faceYaw = (from, to) => Math.atan2(to.x - from.x, to.z - from.z);
  const pointArm = (P, i, target) => { P.root.updateMatrixWorld(true); const sh = P.arms[i].sh, local = P.body.worldToLocal(target.clone()).sub(sh.position), d = local.length(); local.normalize(); sh.rotation.set(Math.atan2(-local.z, -local.y), 0, Math.asin(clamp(local.x, -1, 1))); return d; };
  const lookAt = (P, target, k = 1) => { P.root.updateMatrixWorld(true); const l = P.body.worldToLocal(target.clone()); const hp = P.neck.position; P.neck.rotation.y = clamp(Math.atan2(l.x - hp.x, l.z - hp.z), -1.1, 1.1) * k; P.neck.rotation.x = clamp(-Math.atan2(l.y - hp.y - 0.25, Math.hypot(l.x - hp.x, l.z - hp.z)), -0.6, 0.6) * k; };
  const say = (P, t) => talk(P, amp(t));
  const hand = (P, i) => { P.root.updateMatrixWorld(true); return P.hands[i].getWorldPosition(V(0, 0, 0)); };
  const shoulder = (P, i) => { P.root.updateMatrixWorld(true); return P.arms[i].sh.getWorldPosition(V(0, 0, 0)); };
  const release = obj => { if (obj.parent !== scene) scene.add(obj); };
  const cam = (pos, tgt, fov = 40) => camSet(pos, tgt, fov);
  const path = (K, t) => {
    const n = K.length; let i = 0; while (i < n - 2 && t >= K[i + 1][0]) i++;
    const k0 = K[Math.max(0, i - 1)], k1 = K[i], k2 = K[Math.min(n - 1, i + 1)], k3 = K[Math.min(n - 1, i + 2)];
    let u = clamp((t - k1[0]) / (k2[0] - k1[0] || 1)); if (n === 2) u = lerp(u, easeInOut(u), 0.7); else if (i === 0) u = lerp(u, u * u * (2 - u), 0.6); else if (i === n - 2) u = lerp(u, 1 - (1 - u) * (1 - u) * (1 + u), 0.6);
    const cr = (a, b, c, d) => { const u2 = u * u, u3 = u2 * u; return 0.5 * (2 * b + (-a + c) * u + (2 * a - 5 * b + 4 * c - d) * u2 + (-a + 3 * b - 3 * c + d) * u3); };
    const v = j => [0, 1, 2].map(c => cr(k0[j][c], k1[j][c], k2[j][c], k3[j][c]));
    cam(V(...v(1)), V(...v(2)), lerp(k1[3] ?? 40, k2[3] ?? 40, u));
  };
  const vpath = (K, t) => { let i = 0; while (i < K.length - 2 && t >= K[i + 1][0]) i++; if (t <= K[0][0]) return K[0][1].clone(); if (t >= K[K.length - 1][0]) return K[K.length - 1][1].clone();
    const u = easeInOut(clamp((t - K[i][0]) / (K[i + 1][0] - K[i][0]))); return K[i][1].clone().lerp(K[i + 1][1], u); };
  const ANCH = {}; const anchor = (k, v) => { ANCH[k] = v; };
  const SETS = ['mtn', 'posts', 'today', 'town', 'sofia', 'paris', 'mapr', 'arch'];
  const show = (...names) => { for (const k of SETS) G[k].visible = names.includes(k); };
  const hideFX = () => {
    [...PUFF, ...MIST, ...MOTES, FLASH, ...BIRDS].forEach(s => s.visible = false); flashLight.intensity = 0;
    for (const o of [...RIFLES, NEWS, BUNPAPER, DPAPER, RES]) { release(o); o.visible = false; }
    DOG.root.visible = false; W.arrow.visible = false;
    W.sofiaLamp.userData.light.intensity = 0; W.archLamp.userData.light.intensity = 0; W.sofiaLight.intensity = 0; W.parisFill.intensity = 0; W.archLight.intensity = 0; W.mapLight.intensity = 0;
  };
  const motes = (c, sx, sy, sz, t, op = 0.45) => MOTES.forEach((s, i) => { const r1 = (i * 0.618) % 1, r2 = (i * 0.414) % 1, r3 = (i * 0.732) % 1; s.visible = true;
    s.position.set(c.x + (r1 - 0.5) * sx + Math.sin(t * 0.3 + i) * 0.05, c.y + ((r2 + t * 0.02) % 1 - 0.5) * sy, c.z + (r3 - 0.5) * sz); s.material.opacity = op * (0.4 + 0.6 * Math.abs(Math.sin(t * 0.7 + i))); });
  const G0 = (x, z) => V(x, groundH(x, z), z);
  const flags = t => { waveFlag(W.flagBG, t, 1); waveFlag(W.flagGR, t + 1.3, 0.9); };
  // rifles: slung across the back, or held with both hands along a line (hands land exactly on the stock)
  let rifleI = 0; const nextRifle = () => { const r = RIFLES[rifleI++ % RIFLE_N]; r.visible = true; return r; };
  const sling = P => { const r = nextRifle(); P.body.add(r); r.position.set(0.3, -0.02, -0.2); r.rotation.set(0, 0, 0.5); return r; };
  const onLine = (S, B, d, L, far) => { const w = B.clone().sub(S), b = d.dot(w), c = w.lengthSq() - L * L, disc = b * b - c; if (disc < 0) return B.clone().addScaledVector(d, -b); return B.clone().addScaledVector(d, -b + (far ? 1 : -1) * Math.sqrt(disc)); };
  const holdRifle = (P, B, d, farR = true, farL = true) => { const r = nextRifle(); release(r); r.position.copy(B); r.quaternion.setFromUnitVectors(V(0, 1, 0), d);
    const hr = onLine(shoulder(P, 0), B, d, 0.56, farR), hl = onLine(shoulder(P, 1), B, d, 0.56, farL); pointArm(P, 0, hr); pointArm(P, 1, hl); return r; };
  // port arms: the rifle diagonal across the chest (body-local butt and direction)
  const portLine = P => { P.root.updateMatrixWorld(true); const B = P.body.localToWorld(V(-0.2, 0.05, 0.3)); const d = V(0.55, 1.0, 0.1).normalize().transformDirection(P.body.matrixWorld); return [B, d]; };
  const portArms = P => { const [B, d] = portLine(P); return holdRifle(P, B, d, false, true); };
  // aiming: butt in front of the right shoulder, pointing at the target; k blends from port arms
  // the right hand never lets go: it swings on its arm's sphere from its port-arms grip to its aiming grip, and the rifle follows it
  const aim = (P, target, k = 1) => { const [B0, d0] = portLine(P); const Sr = shoulder(P, 0); const fwd = V(Math.sin(P.root.rotation.y), 0, Math.cos(P.root.rotation.y));
    const B1 = Sr.clone().addScaledVector(fwd, 0.12).add(V(0, -0.06, 0)); const d1 = target.clone().sub(B1).normalize();
    if (k <= 0) return holdRifle(P, B0, d0, false, true); if (k >= 1) return holdRifle(P, B1, d1, true, true);
    const H0 = onLine(Sr, B0, d0, 0.56, false), H1 = onLine(Sr, B1, d1, 0.56, true);
    const u = lerp(H0.clone().sub(B0).dot(d0), H1.clone().sub(B1).dot(d1), k);
    const H = Sr.clone().add(H0.clone().sub(Sr).normalize().lerp(H1.clone().sub(Sr).normalize(), k).setLength(0.56));
    const d = d0.clone().lerp(d1, k).normalize(), B = H.clone().addScaledVector(d, -u);
    const r = nextRifle(); release(r); r.position.copy(B); r.quaternion.setFromUnitVectors(V(0, 1, 0), d);
    pointArm(P, 0, H); pointArm(P, 1, onLine(shoulder(P, 1), B, d, 0.56, true)); return r; };
  // a rifle stood upright on its butt beside the right foot, the right hand on it
  const orderArms = P => { P.root.updateMatrixWorld(true); const B = P.body.localToWorld(V(-0.52, 0, 0.1)); B.y = P.root.position.y + 0.005; const r = nextRifle(); release(r); r.position.copy(B); r.quaternion.identity();
    pointArm(P, 0, onLine(shoulder(P, 0), B, V(0, 1, 0), 0.56, true)); return r; };
  // point an arm, blended with the resting pose by k
  const pointArmK = (P, i, target, k) => { pointArm(P, i, target); const a = P.arms[i].sh.rotation; a.set(a.x * k, 0, lerp(0.06 * P.arms[i].s, a.z, k)); };
  // lean the torso forward (bisection) until both hands can reach their targets, then point the arms at them
  const reach = (P, tR, tL, maxLean = 1.0) => { const d = a => { P.body.rotation.x = a; return Math.max(tR ? shoulder(P, 0).distanceTo(tR) : 0, tL ? shoulder(P, 1).distanceTo(tL) : 0); };
    if (d(0) <= 0.56) P.body.rotation.x = 0; else if (d(maxLean) > 0.56) P.body.rotation.x = maxLean; else { let lo = 0, hi = maxLean; for (let k = 0; k < 20; k++) { const m = (lo + hi) / 2; if (d(m) > 0.56) lo = m; else hi = m; } P.body.rotation.x = hi; }
    P.root.updateMatrixWorld(true); if (tR) pointArm(P, 0, tR); if (tL) pointArm(P, 1, tL); };
  // the point on a segment from the shoulder towards p at exactly arm's length (so a hand stops on a surface, never inside it)
  const armTip = (P, i, p) => { const S = shoulder(P, i); return S.clone().add(p.clone().sub(S).setLength(0.56)); };

  // ================= SHOTS =================
  const D = DOG;
  // a bark: the jaw snaps open and the head jerks up a little (added on top of whatever pose the dog is in)
  const barkK = k => { if (k <= 0) return; D.jaw.rotation.x = Math.max(D.jaw.rotation.x, 0.55 * k); D.tongue.visible = false; D.head.rotation.x -= 0.12 * k; };
  // the chase: the dog lopes north along the path, the soldier runs after it (positions along z, x follows the path)
  const F0 = FLASHES[0];   // the first shot
  const DOGZ = t => lerp(19.5, -3.2, range(t, 7.05, F0 + 0.03));
  const SOLZ = t => t < F0 ? lerp(21.4, -1.6, range(t, 7.05, F0)) : -1.6 - 0.5 * easeOut(range(t, F0, F0 + 0.58));
  const SHOTS = [
    // ---- 1. hook: the narrator and the dog at a border stone, today ----
    ['hook', 0, 5.0, t => {
      look(MORNING, { focus: V(-4.4, 0, 1), size: 12 }); show('mtn', 'today');
      const np = V(-3.95, 0, 1.05); place(NAR, np, 0.12); say(NAR, t); blink(NAR, t, 0.3);
      const dp = V(-5.0, 0, 1.3); placeDog(dp, 0.35); dogSit(D); dogWag(D, t, 1); dogBlink(D, t); dogPant(D, t, t < 0.4 || t > 3.0 ? 1 : 0.2); barkK(bumpT(t, 4.82, 0.1));
      DOG.root.updateMatrixWorld(true); const head = DOG.head.getWorldPosition(V(0, 0, 0));
      const g = easeOut(range(t, 0.15, 0.55)) * (1 - easeInOut(range(t, 1.45, 1.85)));
      const o = easeOut(range(t, 1.9, 2.3)) * (1 - easeInOut(range(t, 3.4, 3.8)));
      if (g > 0) pointArmK(NAR, 0, head.clone().add(V(0.05, 0.15, 0)), g); else arm(NAR, 0, -0.2 * o - 0.05, 0.06 + 0.55 * o);
      arm(NAR, 1, -0.2 * o - 0.05, 0.06 + 0.55 * o);
      brows(NAR, bumpT(t, 2.9, 0.5), 0);
      lookAt(NAR, t > 0.25 && t < 1.2 ? head : camera.position, 0.85);
      dogLook(D, t > 0.35 && t < 1.6 ? 0.55 : 0, t > 0.35 && t < 1.6 ? -0.25 : 0, t > 2.4 && t < 3.6 ? 0.3 * Math.sin(range(t, 2.4, 3.6) * Math.PI) : 0);
      path([[0, [-4.45, 1.95, 6.6], [-4.45, 1.78, 1.0], 40], [5.0, [-4.45, 1.9, 5.7], [-4.45, 1.74, 1.0], 40]], t);
    }],
    // ---- 2. the Belasitsa ridge from above; back to 1925 ----
    ['aerial', 5.0, 7.05, t => {
      look(MORNING, { focus: V(0, 0, 0), size: 60, far: 7000 }); show('mtn', 'posts'); flags(t);
      MIST.forEach((s, i) => { s.visible = true; const a = i * 2.4; s.position.set(Math.cos(a) * (120 + (i % 5) * 40) + 30, -200 + (i % 4) * 14 + Math.sin(t * 0.2 + i) * 2, Math.sin(a) * 120 + (i % 2 ? 260 : -260)); const sc = 90 + (i % 3) * 40; s.scale.set(sc, sc * 0.35, 1); s.material.opacity = 0.42; });
      flapBirds(t, [0, 1, 2].map(i => [BIRDS[i], V(-20 + i * 3 + t * 6, 46 + i * 1.5, 60 - i * 2), Math.PI / 2, i]));
      path([[5.0, [24, 52, 112], [0, 6, -20], 40], [7.05, [16, 34, 78], [0, 4, -18], 40]], t);
    }],
    // ---- 3. the chase: the dog runs for the border, its owner runs after it ----
    ['chase', 7.05, 11.7, t => {
      look(MORNING, { focus: V(0, 0, (DOGZ(t) + SOLZ(t)) / 2), size: 16 }); show('mtn', 'posts'); flags(t);
      const dz = DOGZ(t), sz = SOLZ(t);
      placeDog(G0(pathX(dz) - 0.25, dz), Math.PI); dogRun(D, t * 15.5, 0.9); dogWag(D, t, 0.4, 8); dogGround(D, 0);
      DOG.root.position.y += Math.max(0, Math.sin(t * 31 + 0.6)) * 0.05; dogLook(D, Math.sin(t * 1.3) > 0.6 ? -0.6 : 0, 0, 0); dogPant(D, t, 0.8);
      place(GSOL, G0(pathX(sz) + 0.25, sz), Math.PI); run(GSOL, t * 9.6, 1); sling(GSOL); groundSnap(GSOL, 0); GSOL.root.position.y += Math.max(0, Math.sin(t * 19.2)) * 0.04;
      // he calls out and reaches after the dog now and then
      const call = Math.max(bumpT(t, 8.6, 0.5), bumpT(t, 10.3, 0.5)); if (call > 0) { arm(GSOL, 1, -1.5 * call - 0.2 * (1 - call), 0.12); talk(GSOL, 0.6 * call); }
      lookAt(GSOL, V(DOG.root.position.x, 0.5, dz), 0.6); blink(GSOL, t);
      const mz = (dz + sz) / 2;
      cam(V(pathX(dz) + 1.0, 1.0 + 0.08 * range(t, 7.05, 11.7), dz - 6.0), V(pathX(sz) - 0.2, 0.75, sz + 0.5), 40);
    }],
    // ---- 4. across the border; the Bulgarian sentry shouts, then fires ----
    ['shots', 11.7, 17.1, t => {
      look(MORNING, { focus: V(-2, 0, -3), size: 16 }); show('mtn', 'posts'); flags(t);
      const dz = DOGZ(t), sz = SOLZ(t);
      // the dog: running until the shots; it flinches and cowers, turns round and scurries back to its owner
      if (t < F0) { placeDog(G0(pathX(dz) - 0.25, dz), Math.PI); dogRun(D, t * 15.5, 0.9); dogGround(D, 0); DOG.root.position.y += Math.max(0, Math.sin(t * 31 + 0.6)) * 0.05; dogPant(D, t, 0.8); }
      else {
        const stop = ease(range(t, F0, F0 + 0.18)) * (1 - ease(range(t, F0 + 0.32, F0 + 0.48))), turn = easeInOut(range(t, F0 + 0.28, F0 + 0.58)), back = easeInOut(range(t, F0 + 0.5, F0 + 1.1)), settle = ease(range(t, F0 + 1.05, F0 + 1.4));
        const z = lerp(-3.2, -2.3, back), x = lerp(pathX(-3.2) - 0.25, pathX(-2.3) - 0.62, back);
        placeDog(G0(x, z), lerp(Math.PI - 0.25 * ease(range(t, F0, F0 + 0.18)), 2 * Math.PI + 0.35, turn));
        const cow = 0.5 * Math.max(stop, settle);
        if (t > F0 + 0.5 && t < F0 + 1.1) dogRun(D, (t - F0 - 0.5) * 15.5, 0.8 * Math.sin(Math.PI * back)); else { dogSit(D, cow); D.body.position.y -= 0.2 * cow; }
        dogGround(D, 0); dogEars(D, -0.3, 0.4); dogLook(D, t < F0 + 0.58 ? -0.5 * stop : 0.4 * settle, 0, 0);
      }
      dogWag(D, t, t < F0 ? 0.4 : 0, 8);
      // the soldier: running; slows when the sentry shouts; ducks at the shots
      place(GSOL, G0(pathX(sz) + 0.25, sz), Math.PI); sling(GSOL); blink(GSOL, t);
      const slow = 1 - 0.5 * range(t, 14.2, F0);
      if (t < F0) { run(GSOL, t * 9.6, slow); groundSnap(GSOL, 0); }
      else { const dk = easeOut(range(t, F0, F0 + 0.33)); crouch(GSOL, 0.9 * dk, 0.45 * dk); arm(GSOL, 0, -2.4 * dk, 0.25); arm(GSOL, 1, -2.4 * dk, 0.25); groundSnap(GSOL, 0); brows(GSOL, 0.8, 0); talk(GSOL, 0.5 * dk); }
      // the sentry has stepped out of his box towards the crossing
      const sp = V(SENTRY.x + Math.sin(SENTRY_YAW) * 3.4, 0, SENTRY.z + Math.cos(SENTRY_YAW) * 3.4); const tz = Math.min(sz, -0.2); const target = V(pathX(tz) + 0.25, 1.1, tz);
      const shout = bumpT(t, 14.1, 0.35), up = ease(range(t, 14.6, 15.15)), ready = ease(range(t, 13.4, 13.9));
      const kick = Math.max(bumpT(t, FLASHES[0] + 0.03, 0.08), bumpT(t, FLASHES[1] + 0.03, 0.08));
      place(BSEN, sp, faceYaw(sp, target) - 0.95 * up - kick * 0.04); blink(BSEN, t, 1.1);
      if (t < 13.4) orderArms(BSEN); else { aim(BSEN, target, up * 1); if (shout > 0 && up === 0) arm(BSEN, 1, -2.0 * shout, 0.3); }
      if (t >= 13.4 && ready < 1 && up === 0) { /* bringing the rifle up to port arms */ }
      talk(BSEN, shout * 0.9); if (shout <= 0.07) neutral(BSEN); brows(BSEN, 0.3 * shout, 0.7 * up);
      lookAt(BSEN, target, 0.95);
      // muzzle flashes, smoke, and the birds lifting off the trees
      for (const f of FLASHES) { const k = Math.max(0, 1 - Math.abs(t - f - 0.02) / 0.05); if (k > 0) { const R = RIFLES[(rifleI - 1 + RIFLE_N) % RIFLE_N]; R.updateMatrixWorld(true); const tip = R.localToWorld(V(0, 1.3, 0.01)); FLASH.visible = true; FLASH.position.copy(tip); FLASH.scale.set(0.55 * k, 0.55 * k, 1); flashLight.position.copy(tip); flashLight.intensity = 9 * k; } }
      if (t > F0) { const R = RIFLES[(rifleI - 1 + RIFLE_N) % RIFLE_N]; R.updateMatrixWorld(true); const tip = R.localToWorld(V(0, 1.3, 0));
        for (let i = 0; i < 8; i++) { const f = FLASHES[i < 4 ? 0 : 1], a = t - f - (i % 4) * 0.05; if (a < 0) continue; const p = PUFF[i]; p.visible = true; p.material.color.set('#d4d0c8'); p.material.opacity = 0.32 * Math.exp(-a * 1.1);
          p.position.copy(tip).add(V(0.3 * a + (i % 4) * 0.05, 0.25 * a, 0.4 * a)); const s = 0.3 + a * 1.4; p.scale.set(s, s, 1); } }
      if (t > F0 + 0.03) { const a = t - F0 - 0.03; flapBirds(t, BIRDS.slice(0, 12).map((b, i) => [b, V(-18 - (i % 4) * 4 + a * (2 + i % 3), 9 + (i % 3) * 2 + a * (3 + (i % 4) * 0.6), -16 - (i * 1.7) % 9 - a * 2), -0.6 + (i % 5) * 0.2, i])); }
      if (t < 13.85) { const u = easeInOut(range(t, 11.7, 13.85)); cam(V(-1.15, 0.5, -4.0 + 0.3 * u), V(0.1, 0.55, lerp(5.2, 1.4, u)), 46); }
      else if (t < 15.42) { const u = easeInOut(range(t, 13.85, 15.42)); cam(V(-3.76 - 0.1 * u, 1.45, -3.23 - 0.35 * u), V(-4.56, 1.22, -6.63), 40); }
      else { const u = easeOut(range(t, 15.42, 17.1)); cam(V(1.3 - 0.1 * u, 1.3 + 0.05 * u, 1.2 - 0.3 * u), V(-2.6, 1.0 + 0.1 * u, -5.8), 42); }
    }],
    // ---- 5. the map: a border incident becomes an international crisis ----
    ['map', 17.1, 21.4, t => {
      const C = MAPR; look(MAPL, { focus: V(C.x, TABLE_Y, C.z), size: 3, near: 0.01, far: 60 }); show('mapr'); W.mapLight.intensity = 4.5;
      const pet = mapPos(23.21, 41.40); anchor('petrich', pet.clone().add(V(0, 0.01, 0))); anchor('greece', mapPos(22.2, 39.6)); anchor('bulgaria', mapPos(25.1, 42.75));
      // the Greek advance: an arrow growing north across the border towards Petrich
      const k = ease(range(t, 20.0, 21.2));
      if (k > 0) { const A = mapPos(23.62, 40.92), B = mapPos(23.24, 41.36); const Ar = W.arrow; Ar.visible = true; const d = B.clone().sub(A); const len = d.length() * k; const yaw = Math.atan2(d.x, d.z);
        Ar.position.copy(A).addScaledVector(d.normalize(), len / 2); Ar.position.y = TABLE_Y + 0.03; Ar.rotation.set(0, yaw, 0); Ar.userData.body.scale.set(0.016, 1, Math.max(0.001, len - 0.012));
        Ar.userData.head.position.set(0, 0.006, len / 2 - 0.016); Ar.userData.head.rotation.set(0, Math.PI, 0); Ar.userData.head.scale.setScalar(0.42 * clamp(k * 3)); }
      path([[17.1, [pet.x + 0.02, TABLE_Y + 0.42, pet.z + 0.32], [pet.x, TABLE_Y, pet.z + 0.02], 40], [19.2, [C.x + 0.05, TABLE_Y + 1.6, C.z + 1.45], [C.x - 0.05, TABLE_Y, C.z + 0.02], 40], [21.4, [pet.x + 0.06, TABLE_Y + 0.62, pet.z + 0.66], [pet.x + 0.03, TABLE_Y, pet.z + 0.16], 40]], t);
    }],
    // ---- 6. Greek troops march over the pass into Bulgaria ----
    ['march', 21.4, 26.95, t => {
      look(AFTERNOON, { focus: V(0, 0, 0), size: 18 }); show('mtn', 'posts'); flags(t);
      const lead = lerp(7.5, 1.0, range(t, 21.4, 26.95));   // 1.17 m/s: matches the stride, so the boots do not slide
      const off = G0(pathX(lead - 1.6) - 0.1, lead - 1.6); place(GOFF, off, Math.PI); walk(GOFF, t * 5.93, 0.9); blink(GOFF, t);
      const pt = bumpT(t, 22.6, 1.0); if (pt > 0) { arm(GOFF, 1, -1.6 * pt + 0.4 * (1 - pt) * Math.sin(t * 5.6), 0.1); }
      lookAt(GOFF, V(0, 1.6, -20), 0.5);
      GCOL.forEach((P, i) => { const row = Math.floor(i / 2), side = i % 2 ? 1 : -1; const z = lead + row * 1.55; place(P, G0(pathX(z) + side * 0.5, z), Math.PI); walk(P, t * 5.93, 0.9); sling(P); blink(P, t, i * 0.37); });
      // dust kicked up by the boots
      for (let i = 0; i < 16; i++) { const p = PUFF[i]; const row = i % 6, a = ((t * 0.9 + i * 0.37) % 1); p.visible = true; p.material.color.set('#c8b48c'); p.material.opacity = 0.18 * Math.sin(Math.PI * a); const z = lead + row * 1.55 + 0.4; p.position.set(pathX(z) + (i % 2 ? 0.5 : -0.5), 0.12 + a * 0.4, z + a * 0.3); const s = 0.4 + a * 0.6; p.scale.set(s, s * 0.6, 1); }
      path([[21.4, [1.9, 0.6, -10.2], [-0.2, 1.3, 6.0], 40], [26.95, [2.7, 0.9, -8.6], [-0.4, 1.4, 2.0], 40]], t);
    }],
    // ---- 7. Petrich: soldiers and townspeople hold their ground ----
    ['petrich', 26.95, 29.7, t => {
      const T = TOWN; look(TOWNL, { focus: V(T.x - 2, 0, T.z + 2), size: 22 }); show('town');
      const st = ease(range(t, 27.3, 28.2));   // the sergeant steps up to the wall
      BDEF.forEach((P, i) => { const p = V(T.x - 4.7 + i * 1.3, 0, T.z + 5.85 + (i === 1 ? 0.3 * st : 0)); place(P, p, 0.12 - i * 0.12); if (i === 1) walk(P, st * Math.PI * 2, 0.45 * Math.sin(st * Math.PI));
        portArms(P); blink(P, t, i * 0.5); lookAt(P, V(T.x - 1, 1.6, T.z + 40), 0.6); brows(P, 0, 0.4); neutral(P); });
      const tw = [[T.x - 3.8, T.z + 0.9, 0.1], [T.x - 3.3, T.z - 0.4, -0.2], [T.x - 4.5, T.z + 0.24, 0.2]];
      TOWNS.forEach((P, i) => { const [x, z, yaw] = tw[i]; place(P, V(x, 0, z), yaw); blink(P, t, i * 0.7); lookAt(P, V(T.x - 3, 1.5, T.z + 6), 0.7); neutral(P); });
      // the bun guy, half hidden by the plane tree, peeking over his newspaper
      const bp = V(T.x - 5.85, 0, T.z + 1.63); place(BUN, bp, faceYaw(bp, V(T.x + 5.2, 0, T.z + 12.5))); blink(BUN, t, 0.2); lookAt(BUN, camera.position, 0.8);
      BUN.root.updateMatrixWorld(true); pointArm(BUN, 0, BUN.body.localToWorld(V(-0.2, 0.52, 0.519))); pointArm(BUN, 1, BUN.body.localToWorld(V(0.2, 0.52, 0.519)));
      { const pp = BUN.body.localToWorld(V(0, 0.56, 0.545)); BUNPAPER.visible = true; BUNPAPER.position.copy(pp); BUNPAPER.rotation.set(-Math.PI / 2 + 0.12, BUN.root.rotation.y, 0, 'YXZ'); }
      path([[26.95, [T.x - 1.7, 2.05, T.z + 11.4], [T.x - 3.5, 1.38, T.z + 5.9], 44], [29.7, [T.x - 1.95, 1.95, T.z + 10.5], [T.x - 3.5, 1.4, T.z + 5.9], 42]], t);
    }],
    // ---- 8. Sofia: Bulgaria appeals to the League of Nations ----
    ['sofia', 29.7, 33.3, t => {
      const C = SOFIA; look(SOFIAL, { focus: V(C.x, 1, C.z), size: 5, far: 200 }); show('sofia'); W.sofiaLamp.userData.light.intensity = 3.2; W.sofiaLight.intensity = 12;
      waveFlag(W.flagSofia, t, 0.08);
      // the operator taps the key: a short burst of dots and dashes
      const op = V(C.x + 1.68, 0, C.z - 1.85); place(OPER, op, 0); sit(OPER, 0.46); blink(OPER, t, 0.4);
      const morse = [0, 0.12, 0.3, 0.38, 0.62, 0.7, 0.78, 1.02, 1.3, 1.38, 1.56, 1.74, 1.82, 2.1, 2.18, 2.42, 2.66, 2.74, 2.98, 3.06]; const tt = (t - 29.9) % 3.3;
      const down = morse.some((m, i) => tt >= m && tt < m + (i % 3 === 1 ? 0.16 : 0.06)) ? 1 : 0;
      W.telegraph.userData.lever.rotation.x = 0.06 * down;
      W.telegraph.updateMatrixWorld(true); const knob = W.telegraph.userData.lever.localToWorld(V(0, 0.05, 0.17));
      reach(OPER, knob.clone().add(V(0, 0.07 - 0.008 * down, 0)), null, 0.6); OPER.arms[1].sh.rotation.set(-0.55, 0, 0.12); lookAt(OPER, knob, 0.8);
      W.tape.position.x = C.x + 1.25 + ((t * 0.04) % 0.1);
      const dp = V(C.x + 0.45, 0, C.z - 1.45); place(DIPL, dp, 0.7); blink(DIPL, t, 0.8);
      const ph = DIPL.body.localToWorld(V(-0.22, 0.42, 0.44)); pointArm(DIPL, 0, ph); DPAPER.visible = true; release(DPAPER); DPAPER.position.copy(hand(DIPL, 0)).add(V(0, 0.08, 0)); DPAPER.rotation.set(-1.0, DIPL.root.rotation.y, 0, 'YXZ');
      arm(DIPL, 1, -0.05, 0.08); say(DIPL, t + 0.0); talk(DIPL, amp(t) * 0.6);
      lookAt(DIPL, t < 32.3 ? DPAPER.position : OPER.head.getWorldPosition(V(0, 0, 0)).add(V(0, 0.2, 0)), 0.8);
      path([[29.7, [C.x + 0.9, 1.6, C.z + 2.85], [C.x + 0.95, 1.12, C.z - 1.35], 46], [33.3, [C.x + 0.95, 1.55, C.z + 2.4], [C.x + 0.98, 1.1, C.z - 1.35], 44]], t);
    }],
    // ---- 9. Paris: the League Council orders Greece to withdraw ----
    ['paris', 33.3, 35.65, t => {
      const C = PARIS; look(PARISL, { focus: V(C.x, 1, C.z - 1), size: 9, far: 200 }); show('paris'); W.parisFill.intensity = 14;
      W.councilSeats.forEach((s, i) => { const P = DELS[i]; const fwd = V(Math.sin(s.yaw), 0, Math.cos(s.yaw)); const p = V(s.x, 0, s.z).addScaledVector(fwd, 0.08); place(P, p, s.yaw); blink(P, t, i * 0.6);
        if (i === 1) { // the chair stands to read the resolution
          s.chair.position.z = s.z - 0.45; const pp = V(s.x, 0, s.z + 0.05); P.root.position.copy(pp); P.root.updateMatrixWorld(true);
          pointArm(P, 0, P.body.localToWorld(V(-0.12, 0.28, 0.38))); pointArm(P, 1, P.body.localToWorld(V(0.12, 0.28, 0.38)));
          RES.visible = true; release(RES); RES.position.copy(P.body.localToWorld(V(0, 0.36, 0.44))); RES.rotation.set(-1.05, 0, 0, 'YXZ');
          say(P, t); lookAt(P, t < 34.3 ? RES.position : V(C.x, 1.3, C.z + 3), 0.8);
        } else { s.chair.position.set(s.x, 0, s.z); sit(P, 0.46); arm(P, 0, -0.9, 0.08); arm(P, 1, -0.9, 0.08); P.body.rotation.x = 0.06; lookAt(P, V(C.x, 1.75, C.z - 4.0), 0.8); neutral(P); }
        if (i === 3) brows(P, 0, 0.5); if (i === 4) { brows(P, 0.6, 0); const nod = bumpT(t, 35.1, 0.3); P.neck.rotation.x += 0.2 * nod; } });
      path([[33.3, [C.x + 0.15, 1.8, C.z + 4.9], [C.x, 1.35, C.z - 3.6], 46], [35.65, [C.x + 0.1, 1.75, C.z + 3.9], [C.x, 1.4, C.z - 3.6], 40]], t);
    }],
    // ---- 10. the Greek troops walk back over the border ----
    ['withdraw', 35.65, 37.3, t => {
      look(DUSK, { focus: V(0, 0, 0), size: 18 }); show('mtn', 'posts'); flags(t);
      const lead = lerp(-2.0, -0.6, range(t, 35.65, 37.3));
      GCOL.slice(0, 10).forEach((P, i) => { const row = Math.floor(i / 2), side = i % 2 ? 1 : -1; const z = lead + row * 1.55; place(P, G0(pathX(z) + side * 0.5, z), 0); walk(P, t * 5.2 + 0.4, 0.75); sling(P); });
      const sp = V(-2.6, 0, -5.0); place(BSEN, sp, faceYaw(sp, V(0, 0, 4))); orderArms(BSEN); blink(BSEN, t, 0.3); lookAt(BSEN, V(0, 1.4, 4), 0.6);
      path([[35.65, [1.4, 1.4, 12.8], [-0.2, 1.2, 2.5], 40], [37.3, [1.1, 1.5, 12.0], [-0.3, 1.25, 2.0], 40]], t);
    }],
    // ---- 11. the archive today: did the dog really start it? ----
    ['archive', 37.3, 43.35, t => {
      const C = ARCH; look(ARCHL, { focus: V(C.x, 1, C.z), size: 5, far: 200 }); show('arch'); W.archLamp.userData.light.intensity = 2.2; W.archLight.intensity = 5;
      const np = V(C.x + 0.05, 0, C.z - 1.55); place(NAR, np, 0); say(NAR, t); blink(NAR, t, 0.9);
      // he holds the 1925 front page up to the camera, then lays it on the table
      const down = easeInOut(range(t, 39.45, 40.35));
      NAR.root.updateMatrixWorld(true);
      const up0 = NAR.body.localToWorld(V(0, 0.3, 0.449)), flat = V(C.x + 0.07, DESK_Y + 0.0015, C.z - 0.82);
      const pc = up0.clone().lerp(flat, down); pc.y += Math.sin(down * Math.PI) * 0.06;
      NEWS.visible = true; NEWS.position.copy(pc); NEWS.rotation.set(Math.PI / 2 * (1 - down), 0, 0);
      // after laying it down: the hands lift off the paper, then he straightens up and the arms drop to his sides (no snap)
      const lift = easeInOut(range(t, 40.35, 40.6)), slide = easeInOut(range(t, 40.45, 40.95)), rel = easeInOut(range(t, 40.85, 41.35));
      if (t < 41.35) { const e = 0.21 + 0.005; const back = V(0, 0.012, -0.012).multiplyScalar(1 - down).add(V(0, 0.045 * down + 0.12 * lift, 0));
        const tR = pc.clone().add(V(-e, 0, 0)).add(back), tL = pc.clone().add(V(e, 0, 0)).add(back);
        for (const q of [tR, tL]) q.z = lerp(q.z, C.z - 1.3, slide);   // draw the hands back behind the desk's near edge before they drop
        reach(NAR, tR, tL, 0.9);
        // the arms are boxes: lift the targets until the lowest corner of either arm clears the desk top (hands rest on the paper, never in the desk)
        for (let it = 0; it < 4; it++) { const lo = Math.min(...NAR.arms.map(a => new THREE.Box3().setFromObject(a.sh).min.y)); const dy = DESK_Y + 0.008 - lo; if (dy <= 0.001) break; tR.y += dy; tL.y += dy; reach(NAR, tR, tL, 0.9); }
        if (rel > 0) { NAR.body.rotation.x *= 1 - rel; for (const a of NAR.arms) a.sh.rotation.set(lerp(a.sh.rotation.x, -0.05, rel), 0, lerp(a.sh.rotation.z, 0.06 * a.s, rel)); } }
      else { const sh = easeInOut(range(t, 41.35, 41.8)) * (1 - easeInOut(range(t, 42.7, 43.3))); arm(NAR, 0, -0.35 * sh - 0.05, 0.06 + 0.5 * sh); arm(NAR, 1, -0.35 * sh - 0.05, 0.06 + 0.5 * sh); NAR.neck.rotation.z = 0.12 * sh; brows(NAR, 0.8 * sh, 0);
        NAR.body.rotation.x = 0.0; }
      lookAt(NAR, camera.position, 0.85); if (t > 39.4 && t < 40.4) NAR.neck.rotation.x = Math.max(NAR.neck.rotation.x, 0.3 * Math.sin(range(t, 39.4, 40.4) * Math.PI));
      const dp = V(C.x + 1.45, 0, C.z + 0.15); placeDog(dp, -0.5); dogSit(D); dogBlink(D, t); dogWag(D, t, 0.6, 7);
      const tilt = bumpT(t, 41.6, 0.7); dogLook(D, -0.2, 0, 0.35 * tilt); dogEars(D, 0.5 * tilt, 0); dogPant(D, t, tilt > 0.2 ? 0 : 1); barkK(bumpT(t, 42.45, 0.1));
      path([[37.3, [C.x + 0.3, 1.58, C.z + 2.85], [C.x + 0.15, 1.2, C.z - 1.2], 40], [43.35, [C.x + 0.35, 1.5, C.z + 2.2], [C.x + 0.2, 1.15, C.z - 1.2], 40]], t);
    }],
    // ---- 12. today: the narrator and the dog walk the old border ----
    ['today1', 43.35, 49.0, t => {
      look(GOLDEN, { focus: V(0, 0, 0), size: 14, dir: V(-0.8, 0.45, 0.55), exposure: 1.14 }); show('mtn', 'today');
      const z = lerp(-3.6, 1.8, range(t, 43.35, 49.0)); const np = G0(pathX(z) + 0.15, z); place(NAR, np, 0); walk(NAR, (t - 43.35) * 5.4, 0.75); say(NAR, t); blink(NAR, t, 0.2);
      const g = bumpT(t, 46.3, 0.9); if (g > 0) arm(NAR, 1, -0.4 * g - 0.05, 0.06 + 0.7 * g);
      lookAt(NAR, camera.position, 0.8);
      const dz = z + 0.15; placeDog(G0(pathX(dz) - 0.6, dz), 0); dogTrot(D, (t - 43.35) * 10.5, 0.9); dogGround(D, 0); dogWag(D, t, 0.8, 9); dogPant(D, t, 1); dogBlink(D, t, 0.4);
      dogLook(D, Math.sin(t * 0.7) > 0.5 ? 0.6 : 0, -0.15, 0);
      cam(V(np.x - 0.1, 1.65, z + 5.0), V(np.x - 0.35, 1.05, z), 40);
    }],
    // ---- 13. they stop at the border stone; the camera rises over the pass ----
    ['today2', 49.0, 56.0, t => {
      look(GOLDEN, { focus: V(0, 0, 2), size: 18, dir: V(-0.8, 0.45, 0.55), exposure: 1.14 }); show('mtn', 'today');
      // he stops on the Greek side of the old border, finishes the story to camera, then waves goodbye; the camera pulls back and up
      const z = lerp(1.8, 2.55, easeOut(range(t, 49.0, 49.9))); const np = G0(pathX(z) + 0.15, z); place(NAR, np, 0);
      if (t < 49.9) walk(NAR, (t - 43.35) * 5.4, 0.75 * (1 - range(t, 49.0, 49.9))); say(NAR, t); blink(NAR, t, 0.6);
      const sp = bumpT(t, 52.3, 0.8), wave = easeOut(range(t, 53.55, 53.9)) * (1 - easeInOut(range(t, 55.0, 55.5)));
      arm(NAR, 1, -0.35 * sp - 0.05, 0.06 + 0.75 * sp);
      if (wave > 0) arm(NAR, 0, -0.25 * wave, 0.06 + (2.45 + 0.28 * Math.sin((t - 53.55) * 9) * Math.min(1, wave * 1.5)) * wave); else arm(NAR, 0, -0.35 * sp - 0.05, 0.06 + 0.75 * sp);
      if (t > 53.3) { NAR.smile.visible = true; NAR.open.visible = false; }
      lookAt(NAR, camera.position, 0.7);
      const dp = G0(pathX(z + 0.15) - 0.6, z + 0.15); placeDog(dp, lerp(0, 0.25, ease(range(t, 49.8, 51.0))));
      if (t < 49.9) { dogTrot(D, (t - 43.35) * 10.5, 0.9 * (1 - range(t, 49.0, 49.9))); } else dogSit(D, ease(range(t, 49.9, 50.5)));
      dogGround(D, 0); dogWag(D, t, 0.7 + 0.3 * wave, 8); dogPant(D, t, 1); barkK(Math.max(bumpT(t, 54.25, 0.09), bumpT(t, 54.5, 0.09))); dogBlink(D, t, 0.4); dogLook(D, t > 50.6 && t < 52.4 ? 0.5 : 0, t > 50.6 && t < 52.4 ? 0.3 : 0, 0);
      flapBirds(t, [0, 1, 2, 3].map(i => [BIRDS[i], V(-14 + (t - 49) * 4.5 + i * 2.2, 9 + i * 0.8 + (t - 49) * 0.6, -14 - i * 1.5), Math.PI / 2, i * 1.3]));
      const n0 = G0(pathX(1.8) + 0.15, 1.8), NF = G0(pathX(2.55) + 0.15, 2.55);
      path([[49.0, [n0.x - 0.1, 1.65, 6.8], [n0.x - 0.35, 1.05, 1.8], 40], [51.6, [NF.x + 0.4, 1.9, NF.z + 6.4], [NF.x - 0.3, 1.1, NF.z], 40],
        [53.6, [NF.x + 0.9, 3.0, NF.z + 9.6], [NF.x - 0.45, 1.6, NF.z - 1.0], 40], [56.0, [NF.x + 1.2, 4.6, NF.z + 12.5], [NF.x - 0.6, 2.6, NF.z - 2.0], 40]], t);
    }],
  ];
  function bumpT(t, c, w) { return Math.max(0, Math.min(1, (1 - Math.abs(t - c) / w) * 1.6)); }

  const applyShot = (sh, t) => {
    CAST.forEach(P => { P.root.visible = false; });
    hideFX(); rifleI = 0;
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
  window.DBG = { W, NAR, DOG, camera, SHOTS };
  window.overlayEvents = overlayEvents;
  window.DURATION = DURATION;
  window.renderFrame(0);
  window.ready = true;
}
init().catch(e => { console.error(e); window.initError = String(e && e.stack || e); });
