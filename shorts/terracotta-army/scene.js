// The farmers who found an underground army (Terracotta Army, 1974): vertical low-poly documentary Short.
// Every frame is a pure function of time.
import { THREE, clamp, lerp, range, ease, easeOut, easeInOut, rng, V, mat, mesh, box, at, createRenderer } from './engine.js';
import { makeBlocky, rest, arm, talk, blink, brows, walk, resetLegs, neutral, crouch, kneel } from './blocky.js';
import { buildWorld, FIELD, SHOP, MOUND, PIT, CUT, TEX, makePhone, makeHoe, makeShovel, makeBasket, makeTrowel, makeBrush } from './sets.js';
import { initOverlay, updateOverlay, setCaptions, overlayEvents } from './overlay.js';

const FPS = 30, DURATION = 44.6, DISSOLVE = 0.3;
const q = new URLSearchParams(location.search);
const { renderer, scene, camera, composer, camSet } = createRenderer({ ao: q.get('ao') !== '0', fov: 40 });
renderer.localClippingEnabled = true;
document.getElementById('stage').prepend(renderer.domElement);
const prevCanvas = document.getElementById('prev'), prevCtx = prevCanvas.getContext('2d');

let AMP = [];
const amp = t => AMP[Math.min(AMP.length - 1, Math.max(0, Math.round(t * FPS)))] || 0;
const WX = FIELD.x, WZ = FIELD.z + CUT.wellZ, WB = CUT.wellBottom; // the well

async function init() {
  for (const f of ['600 40px "Cormorant Garamond"', 'italic 600 40px "Cormorant Garamond"', 'italic 500 40px "Cormorant Garamond"', '700 40px "Cormorant Garamond"', '600 40px "Cinzel"', '700 40px "Cinzel"']) await document.fonts.load(f);
  await document.fonts.ready;
  AMP = await (await fetch('amp.json')).json();
  setCaptions(await (await fetch('captions.json')).json());
  initOverlay();

  // ================= LIGHT, SKY, FOG =================
  const hemi = new THREE.HemisphereLight('#ffffff', '#444444', 1); scene.add(hemi);
  const key = new THREE.DirectionalLight('#ffffff', 2); key.castShadow = true;
  key.shadow.mapSize.set(4096, 4096); key.shadow.bias = -0.0003; key.shadow.normalBias = 0.03; key.shadow.radius = 3;
  scene.add(key, key.target);
  const skyMat = new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false,
    uniforms: { top: { value: new THREE.Color('#000') }, mid: { value: new THREE.Color('#000') }, bottom: { value: new THREE.Color('#000') }, sun: { value: V(0, 1, 0) }, sunC: { value: new THREE.Color('#000') } },
    vertexShader: 'varying vec3 vp; void main(){ vp = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }',
    fragmentShader: 'uniform vec3 top; uniform vec3 mid; uniform vec3 bottom; uniform vec3 sun; uniform vec3 sunC; varying vec3 vp; void main(){ float y = vp.y; vec3 c = y > 0.0 ? mix(mid, top, smoothstep(0.0, 0.55, y)) : mix(mid, bottom, smoothstep(0.0, -0.3, y)); float s = max(0.0, dot(normalize(vp), normalize(sun))); c += sunC * (pow(s, 600.0) * 2.5 + pow(s, 12.0) * 0.35); gl_FragColor = vec4(c, 1.0); }' });
  const sky = new THREE.Mesh(new THREE.SphereGeometry(3000, 32, 16), skyMat); sky.renderOrder = -10; sky.frustumCulled = false; sky.userData.noAO = true; scene.add(sky);
  const env = ({ top = '#000', mid = '#000', bottom = '#000', fog = null, hemiC = ['#ffffff', '#444444', 0.5], keyC = ['#ffffff', 2], dir = V(0.4, 1, 0.3), focus = V(0, 0, 0), size = 10, exposure = 1, ao = true, near = 0.08, far = 7000, sunC = '#000' }) => {
    camera.near = near; camera.far = far; camera.updateProjectionMatrix(); sky.scale.setScalar((far * 0.8) / 3000);
    skyMat.uniforms.top.value.set(top); skyMat.uniforms.mid.value.set(mid); skyMat.uniforms.bottom.value.set(bottom); skyMat.uniforms.sun.value.copy(dir).normalize(); skyMat.uniforms.sunC.value.set(sunC);
    if (fog) { if (!scene.fog) scene.fog = new THREE.Fog('#000', 1, 2); scene.fog.color.set(fog[0]); scene.fog.near = fog[1]; scene.fog.far = fog[2]; } else scene.fog = null;
    hemi.color.set(hemiC[0]); hemi.groundColor.set(hemiC[1]); hemi.intensity = hemiC[2];
    key.color.set(keyC[0]); key.intensity = keyC[1]; key.visible = keyC[1] > 0;
    key.target.position.copy(focus); key.position.copy(focus).addScaledVector(dir.clone().normalize(), 400);
    const c = key.shadow.camera; c.left = -size; c.right = size; c.top = size; c.bottom = -size; c.near = 1; c.far = 900; c.updateProjectionMatrix();
    renderer.toneMappingExposure = exposure;
    if (composer.aoPass) composer.aoPass.enabled = ao;
  };
  // looks: a hazy, dry spring day in 1974; the pit in daylight; a warm Qin afternoon; the plain from the air; inside the museum hall
  const SPRING = { top: '#86a9d2', mid: '#efe4cf', bottom: '#c8b28c', fog: ['#e8decd', 180, 2600], hemiC: ['#eef2f6', '#8a7656', 1.0], keyC: ['#ffe8c8', 2.6], dir: V(0.42, 0.66, 0.62), sunC: '#fff0d8' };
  const PITDAY = { top: '#7ea3cf', mid: '#e8e4d8', bottom: '#b8a080', fog: ['#e2dccf', 160, 1800], hemiC: ['#eef2f6', '#7a6248', 1.05], keyC: ['#fff0d8', 2.7], dir: V(0.55, 0.72, 0.42), sunC: '#fff4e0' };
  const QIN = { top: '#7d9cc4', mid: '#f2d2a4', bottom: '#a89070', fog: ['#e8cfa8', 120, 1600], hemiC: ['#f4e6d0', '#6a5640', 0.95], keyC: ['#ffc98e', 2.7], dir: V(-0.55, 0.45, 0.7), exposure: 1.04, sunC: '#ffd090' };
  const PLAIN = { top: '#7d9ccb', mid: '#efd9b6', bottom: '#b49a74', fog: ['#e6d3b4', 600, 5200], hemiC: ['#f0e6d6', '#7a6648', 1.0], keyC: ['#ffd9a8', 2.6], dir: V(-0.35, 0.5, 0.78), sunC: '#ffe0b0' };
  const HALL = { top: '#cfd6dc', mid: '#e6e2da', bottom: '#a89c88', fog: ['#d8d2c6', 60, 420], hemiC: ['#f4f2ec', '#8a7864', 1.35], keyC: ['#fff2dc', 1.7], dir: V(0.2, 1, 0.25), exposure: 1.06, sunC: '#000000' };
  const look = (L, o) => env({ ...L, ...o });

  // ================= WORLD =================
  const W = buildWorld(scene), G = W.G;
  const R0 = rng(4);
  const softTex = () => { const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d'); const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64); gr.addColorStop(0, 'rgba(255,255,255,0.9)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(c); };
  const dustTex = softTex();
  const PUFF = Array.from({ length: 30 }, () => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: dustTex, color: '#d8c4a0', transparent: true, depthWrite: false })); s.userData.noAO = true; scene.add(s); return s; });
  const MOTES = Array.from({ length: 40 }, (_, i) => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: dustTex, color: '#ffd9a0', transparent: true, depthWrite: false, opacity: 0.5 })); s.userData.noAO = true; s.scale.set(0.05, 0.05, 1); scene.add(s); return s; });
  // ghost clip plane: the soldier "assembles" from the feet up
  const ghostClip = new THREE.Plane(V(0, -1, 0), 0); W.ghost.material.clippingPlanes = [ghostClip];
  const sectClip = new THREE.Plane(V(0, 0, -1), FIELD.z); // keeps z <= the section face
  W.shaftFloor.material = W.shaftFloor.material.clone();
  const ghostEdge = at(mesh(new THREE.RingGeometry(0.42, 0.5, 24), mat('#ffe3a0', { emissive: '#ffd27a', ei: 2.5 }), { cast: false }), 0, 0, 0, scene); ghostEdge.rotation.x = -Math.PI / 2; ghostEdge.userData.noAO = true; ghostEdge.material.transparent = true;
  // well-side props that move
  const HOE = makeHoe(), HOE2 = makeHoe(), SHOVEL = makeShovel(), BRUSH = W.digTools.brush, TROWEL = W.digTools.trowel;
  scene.add(HOE, HOE2, SHOVEL);
  const BASKET = makeBasket('#a88450'); scene.add(BASKET);
  const PHONE = makePhone(); scene.add(PHONE);
  const flashM = mat('#ffffff', { emissive: '#ffffff', ei: 3 }); const flash = at(mesh(box(0.03, 0.03, 0.005), flashM, { cast: false }), 0.02, 0.055, -0.009, PHONE);

  // ================= CAST =================
  const NAR = makeBlocky({ skin: '#f1caa6', hair: 'curly', hairColor: '#6b4124', browColor: '#4a2c18', shirt: '#161616', sleeves: 'short', pants: '#33425e', shoes: '#f0f0f0', seed: 11 });
  // the bun guy: hidden among the museum visitors in the last shot
  const BUN = makeBlocky({ seed: 33, skin: '#CF956F', hair: 'bun', hairColor: '#1D1712', browColor: '#1D1712', mustache: 'thin', soulPatch: true, chains: '#cfd3d8', shirt: '#151517', sleeves: 'short', pants: '#34466A', shoes: '#ECECEC' });
  // the well diggers, spring 1974 (generic villagers, not likenesses)
  const FARM = [
    makeBlocky({ seed: 101, skin: '#e0b088', hair: 'short', hairColor: '#15110e', browColor: '#15110e', shirt: '#e6e1d4', sleeves: 'rolled', pants: '#2f3440', shoes: '#1e1e1e' }),
    makeBlocky({ seed: 102, skin: '#d6a47c', hair: 'short', hairColor: '#15110e', browColor: '#15110e', shirt: '#3b5a85', sleeves: 'long', pants: '#2b2f38', shoes: '#1e1e1e', hat: 'softcap', hatColor: '#2f3d5a' }),
    makeBlocky({ seed: 103, skin: '#c99467', hair: 'short', hairColor: '#15110e', browColor: '#15110e', shirt: '#7a7262', sleeves: 'rolled', pants: '#3a3f4a', shoes: '#1e1e1e', hat: 'straw', hatColor: '#d8c08a', bandColor: '#6a5a3a' }),
    makeBlocky({ seed: 104, skin: '#d9a982', hair: 'short', hairColor: '#8a8680', browColor: '#6a6660', shirt: '#7c7650', sleeves: 'long', pants: '#2e2e30', shoes: '#1e1e1e' }),
    makeBlocky({ seed: 105, skin: '#e3b48c', hair: 'short', hairColor: '#15110e', browColor: '#15110e', shirt: '#e2ddd0', jacket: '#2b3446', sleeves: 'long', pants: '#30343c', shoes: '#1e1e1e', hat: 'softcap', hatColor: '#5c6448' }),
  ];
  // archaeologists, mid-1970s
  const ARCH = [
    makeBlocky({ seed: 201, skin: '#e2b28a', hair: 'short', hairColor: '#15110e', browColor: '#15110e', shirt: '#ece8de', sleeves: 'rolled', pants: '#34507a', shoes: '#2a2a2a', hat: 'straw', hatColor: '#d4bc86', bandColor: '#3a4a6a' }),
    makeBlocky({ seed: 202, skin: '#d4a078', hair: 'short', hairColor: '#15110e', browColor: '#15110e', shirt: '#dcd8cc', jacket: '#3a5478', sleeves: 'long', pants: '#2c3444', shoes: '#2a2a2a', hat: 'softcap', hatColor: '#6a6e72', glasses: true }),
    makeBlocky({ seed: 203, skin: '#e8bc96', hair: 'bob', hairColor: '#15110e', browColor: '#15110e', shirt: '#d9d2c0', sleeves: 'long', pants: '#3a3a40', shoes: '#2a2a2a' }),
  ];
  // workers at the Qin workshop, c. 210 BC: undyed hemp, topknots
  const QW = [0, 1, 2, 3].map(i => makeBlocky({ seed: 301 + i, skin: ['#dcab84', '#cf9c72', '#e2b48e', '#c8946a'][i], hair: 'bun', hairColor: '#141210', browColor: '#141210', shirt: ['#b8a888', '#a8946e', '#c2b292', '#9c8a6a'][i], sleeves: i === 3 ? 'rolled' : 'long', pants: ['#6b5a44', '#5a4a38', '#74624a', '#5f503e'][i], shoes: '#2a221c', beard: i === 1 ? '#141210' : null }));
  // museum visitors (today)
  const SKIN = ['#f1caa6', '#eac096', '#e3b58c', '#d9a77c', '#c68e62', '#e8bc92', '#a8714b', '#8d5a3b', '#e0b088', '#f3d1b3'];
  const HAIR = ['short', 'side', 'bob', 'long', 'short', 'bald', 'side', 'bob', 'curly', 'afro'];
  const SHIRT = ['#3d5a80', '#9a8f7a', '#6b4f4f', '#2f4f4f', '#c9c1b0', '#5b6b8c', '#8a3b3b', '#4e6b4e', '#7a6a9a', '#d8d2c4', '#344055', '#a0785a', '#b8863b', '#e0d6c2'];
  const COATS = ['#2f4a3a', '#6a2f2f', '#2c3e5c', '#5a4a3a', '#7a7a70', '#3a3a3a', null, null, null];
  const PANTS = ['#2f3d57', '#3b3b3b', '#4a4238', '#22303f', '#5a4a3a', '#6a6a60'];
  const person = (seed, o = {}) => { const r = rng(seed * 97 + 3); const hair = HAIR[Math.floor(r() * HAIR.length)]; const old = r() < 0.15;
    return makeBlocky({ seed, skin: SKIN[Math.floor(r() * SKIN.length)], hair, hairColor: old ? '#b9b4ac' : (r() < 0.75 ? '#17120f' : '#5a3a22'), shirt: SHIRT[Math.floor(r() * SHIRT.length)], sleeves: 'long', pants: PANTS[Math.floor(r() * PANTS.length)], shoes: r() < 0.5 ? '#2a2a2a' : '#e6e6e6', glasses: r() < 0.2, jacket: COATS[Math.floor(r() * COATS.length)], ...o }); };
  const CAST = []; const add = P => { scene.add(P.root); CAST.push(P); P.root.visible = false; return P; };
  [NAR, BUN, ...FARM, ...ARCH, ...QW].forEach(add);
  const VIS = Array.from({ length: 12 }, (_, i) => add(person(600 + i)));

  // ================= HELPERS =================
  const place = (P, pos, yaw = 0) => { P.root.visible = true; P.root.position.copy(pos); P.root.rotation.set(0, yaw, 0); rest(P); resetLegs(P); P.body.position.z = 0; P.body.rotation.set(0, 0, 0); };
  const placeAt = (P, x, y, z, yaw = 0) => place(P, V(x, y, z), yaw);
  const faceYaw = (from, to) => Math.atan2(to.x - from.x, to.z - from.z);
  const pointArm = (P, i, target) => { P.root.updateMatrixWorld(true); const sh = P.arms[i].sh, local = P.body.worldToLocal(target.clone()).sub(sh.position), d = local.length(); local.normalize(); sh.rotation.set(Math.atan2(-local.z, -local.y), 0, Math.asin(clamp(local.x, -1, 1))); return d; };
  const lookAt = (P, target, k = 1) => { P.root.updateMatrixWorld(true); const l = P.body.worldToLocal(target.clone()); const hp = P.neck.position; P.neck.rotation.y = clamp(Math.atan2(l.x - hp.x, l.z - hp.z), -1.1, 1.1) * k; P.neck.rotation.x = clamp(-Math.atan2(l.y - hp.y - 0.25, Math.hypot(l.x - hp.x, l.z - hp.z)), -0.6, 0.6) * k; };
  const say = (P, t) => talk(P, amp(t));
  const hand = (P, i) => { P.root.updateMatrixWorld(true); return P.hands[i].getWorldPosition(V(0, 0, 0)); };
  const handsMid = P => hand(P, 0).add(hand(P, 1)).multiplyScalar(0.5);
  // hold a tool in a hand: the tool's local +y runs along the forearm, its blade end out past the fist
  const holdIn = (P, i, obj, rot = [0, 0, 0], off = [0, 0, 0]) => { obj.visible = true; if (obj.parent !== P.hands[i]) P.hands[i].add(obj); obj.position.set(...off); obj.rotation.set(...rot); };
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
  const swoop = (K, t, a, b) => path(K, ease(clamp((t - a) / (b - a))));
  const FX = (dx, y, dz) => V(WX + dx, y, WZ + dz); // a point relative to the well
  const puffs = (from, n, t, t0, { spread = 0.6, rise = 0.6, size = 0.5, col = '#d8c4a0', op = 0.5, life = 0.9 } = {}) => {
    for (let i = 0; i < n && i < PUFF.length; i++) { const p = PUFF[i], k = (t - t0) / life - (i % 5) * 0.03; if (k < 0 || k > 1) continue;
      const a = i * 2.39996, r = (0.3 + (i * 0.618) % 1) * spread * easeOut(k); p.visible = true; p.material.color.set(col);
      p.position.set(from.x + Math.cos(a) * r, from.y + rise * k * ((i * 0.37) % 1 + 0.4), from.z + Math.sin(a) * r); const sc = size * (0.6 + k); p.scale.set(sc, sc, 1); p.material.opacity = op * Math.sin(Math.PI * Math.min(1, k * 1.4)) * (1 - k); } };
  const motes = (c, sx, sy, sz, t, op = 0.5) => MOTES.forEach((s, i) => { const r1 = (i * 0.618) % 1, r2 = (i * 0.414) % 1, r3 = (i * 0.732) % 1; s.visible = true;
    s.position.set(c.x + (r1 - 0.5) * sx + Math.sin(t * 0.3 + i) * 0.1, c.y + ((r2 + t * 0.03) % 1 - 0.5) * sy, c.z + (r3 - 0.5) * sz); s.material.opacity = op * (0.4 + 0.6 * Math.abs(Math.sin(t * 0.7 + i))); });
  const SETS = ['field', 'fieldNear', 'cut', 'shaft', 'sect', 'pit', 'hall', 'dig', 'roof210', 'shop', 'tomb'];
  const show = (...names) => { for (const k of SETS) G[k].visible = names.includes(k); };
  const hideFX = () => {
    PUFF.forEach(s => s.visible = false); MOTES.forEach(s => s.visible = false);
    for (const o of [HOE, HOE2, SHOVEL, BASKET, PHONE, BRUSH, TROWEL, W.paintBrush, W.shopTool]) { release(o); o.visible = false; }
    W.ground.visible = true; W.groundCut.visible = false; W.heapFront.visible = true; W.heapBack.visible = true; W.tripod.visible = true; W.wellLip.visible = true; W.wellHead.visible = true; W.shaftFloor.material.clippingPlanes = []; W.bucket.visible = true; W.tools.visible = true; W.mat.visible = true;
    W.finds.forEach(m => { m.visible = false; if (m.parent !== G.fieldNear) G.fieldNear.add(m); }); W.arrowhead.visible = false; W.ghost.visible = false; ghostEdge.visible = false;
    W.cutLights.forEach(l => l.intensity = 0); W.shaftLight.intensity = 0; W.kilnLight.intensity = 0;
    W.groundMat.color.set('#ffffff'); W.cutWell.visible = true; W.cutNoWell.visible = false; W.groundCutNoWell.visible = false; W.hallFloor.visible = false;
    W.clouds.forEach(c => { c.position.x = c.userData.x0 ?? (c.userData.x0 = c.position.x); });
    flash.visible = false;
  };

  // the bucket on its rope: from the tripod pulley down into the well
  const rope = (bucketY) => { const top = 3.1 - 0.18; const L = top - bucketY - 0.3; W.rope.scale.set(1, Math.max(0.01, L), 1); W.rope.position.set(WX, bucketY + 0.3 + L / 2, WZ); W.bucket.position.set(WX, bucketY, WZ); };
  // farmers around the well, shared by the surface shots
  const wellCrew = (t, { pulling = true, shovel = true } = {}) => {
    const F1 = FARM[1], F2 = FARM[2], F3 = FARM[3], F4 = FARM[4];
    // F1 hauls the bucket hand over hand
    place(F1, FX(-0.6, 0, -1.55), faceYaw(FX(-0.6, 0, -1.55), FX(0, 0, 0))); const hp = pulling ? (t * 1.6) % 1 : 0.5;
    arm(F1, 0, -2.4 + Math.sin(hp * Math.PI * 2) * 0.35, 0.12); arm(F1, 1, -2.4 - Math.sin(hp * Math.PI * 2) * 0.35, 0.12); lookAt(F1, FX(0, 2.6, 0)); blink(F1, t, 0.4);
    rope(pulling ? -1.6 + ((t * 0.45) % 1) * 2.1 : 0.45);
    // F2 shovels the spoil back from the rim
    place(F2, FX(1.75, 0, -1.7), -2.3); if (shovel) { const ph = (t * 0.9) % 1, sw = Math.sin(ph * Math.PI * 2); crouch(F2, 0.35 + 0.15 * sw, 0.35 + 0.15 * sw); arm(F2, 0, -0.9 - 0.4 * sw, 0.1); arm(F2, 1, -0.6 - 0.4 * sw, -0.05); holdIn(F2, 0, SHOVEL, [1.3, 0, 0], [0, -0.05, 0.05]); }
    blink(F2, t, 1.1);
    // F3 (older) watches down the hole, hands on knees; F4 stands by with a hoe
    place(F3, FX(-1.1, 0, 0.7), faceYaw(FX(-1.1, 0, 0.7), FX(0, 0, 0))); crouch(F3, 0.25, 0.4); arm(F3, 0, -0.55, 0.15); arm(F3, 1, -0.55, 0.15); F3.neck.rotation.x = 0.35; blink(F3, t, 2.0);
    place(F4, FX(1.6, 0, 0.9), faceYaw(FX(1.6, 0, 0.9), FX(0, 0, -0.2))); arm(F4, 1, -0.35, 0.1); holdIn(F4, 1, HOE2, [0.2, 0, 0], [0, -0.05, 0]); blink(F4, t, 0.7);
  };
  const legSnap = P => ({ by: P.body.position.y, bx: P.body.rotation.x, L: P.legs.map(l => [l.hip.rotation.x, l.hip.rotation.y, l.hip.rotation.z, l.knee.rotation.x, l.hip.position.y]) });
  const blendPose = (P, A, B, k) => { A(); const a = legSnap(P); B(); const b = legSnap(P); P.body.position.y = lerp(a.by, b.by, k); P.body.rotation.x = lerp(a.bx, b.bx, k);
    P.legs.forEach((l, i) => { const p = a.L[i], q = b.L[i]; l.hip.rotation.set(lerp(p[0], q[0], k), lerp(p[1], q[1], k), lerp(p[2], q[2], k)); l.knee.rotation.x = lerp(p[3], q[3], k); l.hip.position.y = lerp(p[4], q[4], k); }); };
  const ANCH = {}; const anchor = (k, v) => { ANCH[k] = v; };
  const narGesture = (t, t0, t1, side = 0, up = 0.85) => { const g = easeOut(range(t, t0, t0 + 0.4)) * (1 - easeInOut(range(t, t1 - 0.4, t1))); arm(NAR, side, -0.35 * g - 0.02, 0.06 + up * g); return g; };

  // ================= SHOTS =================
  // the finds on the mat: where each piece lands, and when
  // the finds on the mat: where each piece lands (mat-local x, z, yaw), and when
  const FIND_SPOTS = [[-0.55, -0.05, 0.05], [0.3, -0.38, 0.08], [0.45, 0.22, 0.3], [0.85, -0.3, 1.4], [0.07, 0.45, -0.06]];
  const FIND_ORDER = [1, 2, 0, 3, 4], FIND_T = [7.7, 8.1, 8.5, 8.9, 9.25];
  const layFinds = (t, skipHead = false) => { const M = W.mat; M.updateMatrixWorld(true); const mp = (dx, dz) => M.localToWorld(V(dx, 0, dz));
    FIND_ORDER.forEach((fi, k) => { const m = W.finds[fi], s = FIND_SPOTS[k], tk = FIND_T[k]; if (t < tk - 0.15 || (skipHead && fi === 0)) return; m.visible = true; const p = mp(s[0], s[1]); const drop = (1 - easeOut(range(t, tk - 0.15, tk))) * 0.18;
      if (fi === 0) { m.position.set(p.x, 0.2 + drop, p.z); m.rotation.set(-1.4, M.rotation.y + s[2], 0.2); } else { m.position.set(p.x, 0.03 + drop, p.z); m.rotation.set(0, M.rotation.y + s[2], 0); } });
    W.arrowhead.visible = t > 9.45; W.arrowhead.position.copy(mp(0.1, -0.1)).setY(0.05); W.arrowhead.rotation.set(Math.PI / 2, 0, 0.6); };
  const SHOTS = [
    // ---- 1. spring 1974: the narrator in a dry field; behind him, farmers digging a well ----
    ['open', 0, 3.75, t => {
      look(SPRING, { focus: FX(1, 0, 3), size: 16 }); show('field', 'fieldNear');
      W.mat.visible = false;
      const CP = FX(3.8, 1.55, 13.2), np = FX(2.6, 0, 6.6);
      place(NAR, np, faceYaw(np, CP) - 0.15); say(NAR, t); blink(NAR, t, 0.3); lookAt(NAR, CP, 0.8);
      const g = narGesture(t, 0.9, 2.95, 0, 0.9); NAR.neck.rotation.y += -0.5 * g * (1 - range(t, 2.6, 3.3)); brows(NAR, 0.4 * g, 0);
      arm(NAR, 1, -0.1, 0.08);
      wellCrew(t);
      path([[0, [WX + 3.8, 1.55, WZ + 13.2], [WX + 2.45, 1.62, WZ + 6.4], 40], [1.9, [WX + 3.4, 1.7, WZ + 12.6], [WX + 1.9, 1.45, WZ + 5.2], 40], [3.75, [WX + 1.4, 2.3, WZ + 10.8], [WX + 0.1, 1.0, WZ + 0.2], 40]], t);
    }],
    // ---- 2. down the well: the hoe strikes something hard; a clay face in the dirt ----
    ['strike', 3.75, 7.45, t => {
      look(SPRING, { focus: FX(0, -2, -1), size: 9, dir: V(0.3, 0.75, 0.9), exposure: 1.06 }); show('field', 'fieldNear', 'shaft', 'sect');
      W.ground.visible = false; W.groundCut.visible = true; W.heapFront.visible = false; W.wellLip.visible = false; W.mat.visible = false; W.tools.visible = false; W.shaftFloor.material.clippingPlanes = [sectClip];
      W.shaftLight.intensity = 20;
      const F0 = FARM[0], fp0 = FX(-0.4, WB, -0.36); place(F0, fp0, faceYaw(fp0, FX(0.16, 0, 0.14)) + 0.35); blink(F0, t, 0.2);
      const head = W.wellHead; head.position.copy(FX(0.16, WB - 0.36 + 0.21 * easeInOut(range(t, 5.2, 6.2)), 0.14)); head.rotation.set(-0.45, 0.2, 0.08);
      // the hoe: raise, strike (4.72), then set it down and brush the soil away by hand
      const lift = easeInOut(range(t, 3.85, 4.5)) * (1 - easeOut(range(t, 4.55, 4.72)));
      // after the strike he settles from the crouch into a kneel, swings the hoe up to rest, and brushes the soil off the face with his other hand
      const kn = easeInOut(range(t, 4.95, 5.4)), sur = easeOut(range(t, 6.1, 6.5));
      blendPose(F0, () => crouch(F0, 0.35, 0.35 - 0.2 * lift), () => kneel(F0, 1), kn);
      F0.body.rotation.x = lerp((0.35 - 0.2 * lift) * 0.35, 0.5 - 0.35 * sur, kn);
      arm(F0, 0, lerp(-0.6 - 2.0 * lift, -0.3, kn), lerp(0.12, 0.1, kn)); holdIn(F0, 0, HOE, [lerp(1.55 - 0.3 * lift, 0.12, kn), 0, 0], [0.12, -0.04, 0]);
      const br = Math.sin((t - 5.2) * 9) * easeInOut(range(t, 5.15, 5.4)) * (1 - range(t, 6.0, 6.25));
      arm(F0, 1, lerp(-0.6 - 2.0 * lift, -1.05 + br * 0.12, kn), lerp(-0.05, 0.25 + br * 0.35, kn));
      lookAt(F0, head.position, 0.9 * kn); F0.neck.rotation.x += 0.4 * (1 - kn); brows(F0, 0.9 * sur, 0);
      // soil over the face, cleared away
      const clear = easeInOut(range(t, 5.2, 6.1)); W.soilCap.position.copy(FX(0.16, WB, 0.1)).add(V(0.2 * clear, -0.12 * clear, -0.05 * clear)); W.soilCap.scale.setScalar(1 - 0.75 * clear); W.soilCap.visible = clear < 0.98;
      puffs(FX(0.16, WB + 0.1, 0.0), 14, t, 4.7, { spread: 0.35, rise: 0.5, size: 0.28, op: 0.6, life: 0.9 });
      // up top: one hauls the rope, one peers down
      const F1 = FARM[1], F3 = FARM[3]; place(F1, FX(-0.7, 0, -1.6), 0.4); const hp = (t * 1.6) % 1; arm(F1, 0, -2.4 + Math.sin(hp * Math.PI * 2) * 0.35, 0.12); arm(F1, 1, -2.4 - Math.sin(hp * Math.PI * 2) * 0.35, 0.12); F1.neck.rotation.x = 0.5; blink(F1, t, 0.4); rope(0.2);
      place(F3, FX(0.9, 0, -1.4), -0.4); crouch(F3, 0.25, 0.4); arm(F3, 0, -0.55, 0.15); arm(F3, 1, -0.55, 0.15); F3.neck.rotation.x = 0.55; blink(F3, t, 2.0); brows(F3, 0.7 * range(t, 4.8, 5.1), 0);
      motes(FX(0, WB + 1.4, -0.5), 1.4, 2.6, 0.8, t, 0.3);
      path([[3.75, [WX + 0.4, -1.1, WZ + 8.4], [WX, -1.0, WZ - 0.4], 40], [4.65, [WX + 0.3, -2.35, WZ + 4.0], [WX - 0.1, -2.55, WZ - 0.4], 40], [6.0, [WX + 0.22, -2.95, WZ + 2.1], [WX + 0.14, -3.42, WZ - 0.1], 40], [7.45, [WX + 0.2, -3.0, WZ + 1.75], [WX + 0.15, -3.45, WZ - 0.1], 38]], t);
    }],
    // ---- 3. the finds, laid out on a mat beside the well ----
    ['finds', 7.45, 9.75, t => {
      const c = W.mat.position.clone().setY(0);
      look(SPRING, { focus: c, size: 7 }); show('field', 'fieldNear');
      layFinds(t);
      // two farmers kneel at the mat, placing the pieces; a third looks on
      const F1 = FARM[1], F3 = FARM[3], F4 = FARM[4];
      const reach = k => Math.max(0, ...FIND_T.map((tk, i) => (i % 2 === k) ? bump(t, tk - 0.1, 0.28) : 0));
      const p1 = c.clone().add(V(-0.85, 0, -0.85)); place(F1, p1, faceYaw(p1, c)); kneel(F1, 1); F1.body.rotation.x = 0.35; F1.neck.rotation.x = 0.45; arm(F1, 0, -0.9 - 0.4 * reach(0), 0.1); arm(F1, 1, -0.7, 0.05); blink(F1, t, 0.4);
      const p3 = c.clone().add(V(0.85, 0, -0.55)); place(F3, p3, faceYaw(p3, c)); kneel(F3, 1); F3.body.rotation.x = 0.3; F3.neck.rotation.x = 0.4; arm(F3, 1, -0.9 - 0.4 * reach(1), 0.1); arm(F3, 0, -0.6, 0.08); blink(F3, t, 1.3);
            path([[7.45, [c.x - 1.75, 2.95, c.z + 4.9], [c.x - 0.15, 0.5, c.z - 0.45], 38], [9.75, [c.x - 1.5, 2.8, c.z + 4.3], [c.x - 0.15, 0.5, c.z - 0.5], 38]], t);
    }],
    // ---- 4. life-sized: the whole soldier, as a golden outline, between two farmers ----
    ['lifesize', 9.75, 11.95, t => {
      const c = W.mat.position.clone().setY(0), gp = c.clone().add(V(0.05, 0, -1.9));
      look(SPRING, { focus: gp, size: 7 }); show('field', 'fieldNear');
      layFinds(t);
      W.ghost.visible = true; W.ghost.position.copy(gp); W.ghost.rotation.y = 0.05;
      const up = easeInOut(range(t, 9.85, 10.65)); ghostClip.constant = up * 2.2; W.ghost.material.opacity = 0.62 * range(t, 9.85, 10.05); W.ghost.material.emissiveIntensity = 0.7 + 0.6 * (1 - range(t, 10.6, 11.2));
      ghostEdge.visible = up > 0.01 && up < 0.99; ghostEdge.position.set(gp.x, up * 2.2, gp.z); ghostEdge.material.opacity = 0.9;
      const F4 = FARM[4], p4 = gp.clone().add(V(1.0, 0, 0.35)); place(F4, p4, faceYaw(p4, gp) + 0.7); lookAt(F4, V(gp.x, 1.7, gp.z), 0.9); brows(F4, 0.6 * range(t, 10.4, 10.8), 0); arm(F4, 1, -0.1, 0.1); blink(F4, t, 0.7);
      const F1 = FARM[1], p1 = gp.clone().add(V(-0.95, 0, 0.2)); place(F1, p1, faceYaw(p1, gp) - 0.7); lookAt(F1, V(gp.x, 1.7, gp.z), 0.9); blink(F1, t, 0.2);
      anchor('gB', gp.clone().setY(0.07)); anchor('gT', gp.clone().setY(1.92)); anchor('gX', gp.clone().add(V(0.5, 1, 0)));
      path([[9.75, [gp.x + 0.4, 1.25, gp.z + 7.2], [gp.x + 0.05, 1.05, gp.z], 40], [11.95, [gp.x + 0.35, 1.2, gp.z + 6.4], [gp.x + 0.05, 1.05, gp.z], 40]], t);
    }],
    // ---- 5. but they had no idea ----
    ['but', 11.95, 14.95, t => {
      look(SPRING, { focus: FX(1, 0, 1), size: 10 }); show('field', 'fieldNear');
      layFinds(t, true);
      const np = FX(1.7, 0, 3.3), CP = FX(3.4, 1.55, 9.3);
      place(NAR, np, faceYaw(np, CP)); say(NAR, t); blink(NAR, t, 0.6); lookAt(NAR, CP, 0.6);
      const up = easeOut(range(t, 11.98, 12.2)) * (1 - easeInOut(range(t, 12.4, 12.65))); arm(NAR, 0, -2.5 * up - 0.02, 0.1 + 0.15 * up);
      const sh = easeOut(range(t, 12.5, 12.85)) * (1 - easeInOut(range(t, 14.2, 14.8))); arm(NAR, 0, -0.55 * sh - 0.02 * (1 - up), 0.06 + 0.55 * sh); arm(NAR, 1, -0.55 * sh, 0.06 + 0.55 * sh);
      if (up > 0.01) arm(NAR, 0, -2.5 * up - 0.02, 0.1 + 0.15 * up);
      brows(NAR, 0.9 * sh, 0); NAR.neck.rotation.z = 0.12 * sh;
      // the farmers turn the head over in their hands, puzzled
      const F1 = FARM[1], F3 = FARM[3], F4 = FARM[4];
      place(F1, FX(-0.9, 0, -1.6), 0.55); const hm = FX(-0.62, 1.12, -1.18);
      pointArm(F1, 0, hm.clone().add(V(-0.16, 0, 0))); pointArm(F1, 1, hm.clone().add(V(0.16, 0, 0))); const head = W.finds[0]; head.visible = true; head.position.copy(handsMid(F1)).add(V(0, -0.05, 0)); head.rotation.set(0, 0.4 + Math.sin(t * 1.4) * 0.5, 0); lookAt(F1, hm); blink(F1, t, 0.3);
      place(F3, FX(0.15, 0, -2.0), -0.2); lookAt(F3, hm); arm(F3, 1, -2.6, 0.3); F3.arms[1].sh.rotation.y = 0.3; blink(F3, t, 1.2); brows(F3, 0.6, 0);
      place(F4, FX(-1.9, 0, -0.9), 1.1); lookAt(F4, hm); arm(F4, 0, -0.4, 0.5); arm(F4, 1, -0.4, 0.5); blink(F4, t, 0.8);
      path([[11.95, [WX + 3.5, 1.55, WZ + 9.6], [WX + 1.35, 1.45, WZ + 2.6], 40], [14.95, [WX + 3.3, 1.55, WZ + 9.0], [WX + 1.25, 1.45, WZ + 2.4], 40]], t);
    }],
    // ---- 6. beneath the earth: the cutaway ----
    ['beneath', 14.95, 18.1, t => {
      look(SPRING, { focus: FX(0, -3, -2), size: 16, dir: V(0.25, 0.55, 1.0), exposure: 1.08 }); show('field', 'fieldNear', 'cut');
      W.ground.visible = false; W.groundCut.visible = true; W.heapFront.visible = false; W.mat.visible = false; W.tools.visible = false;
      W.cutLights.forEach((l, i) => l.intensity = 22 * easeInOut(range(t, 15.1 + i * 0.15, 16.3)));
      const F1 = FARM[1], F3 = FARM[3], F4 = FARM[4];
      place(F1, FX(-0.6, 0, -1.75), 0.1); pointArm(F1, 0, FX(-0.78, 1.1, -1.35)); pointArm(F1, 1, FX(-0.45, 1.1, -1.35)); const head = W.finds[0]; head.visible = true; head.position.copy(handsMid(F1)); head.rotation.set(0, 0.2, 0); blink(F1, t, 0.3);
      place(F3, FX(1.3, 0, -1.6), -0.5); F3.neck.rotation.x = 0.4; place(F4, FX(-1.9, 0, -1.1), 0.7); F4.neck.rotation.x = 0.4;
      motes(FX(0, -4.6, -3), 9, 2.2, 6, t, 0.45);
      path([[14.95, [WX + 0.5, 1.6, WZ + 9.5], [WX, 0.9, WZ - 1.4], 40], [16.4, [WX + 0.4, -0.6, WZ + 14.5], [WX, -2.6, WZ - 1.5], 44], [18.1, [WX + 0.3, -1.6, WZ + 16.5], [WX, -3.4, WZ - 2.0], 46]], t);
    }],
    // ---- 7. archaeologists begin to dig (Pit 1, 1970s) ----
    ['dig', 18.1, 20.15, t => {
      look(PITDAY, { focus: V(-17, -5, W.corrs[4].c), size: 14 }); show('pit', 'dig');
      const c = W.corrs[4].c, A0 = ARCH[0], A1 = ARCH[1], A2 = ARCH[2];
      placeAt(A0, -18.0, PIT.floor, c - 0.05, -2.2); kneel(A0, 1); A0.body.rotation.x = 0.55; A0.neck.rotation.x = 0.5; const br = Math.sin(t * 8);
      arm(A0, 0, -1.15 + br * 0.08, 0.2 + br * 0.22); arm(A0, 1, -0.7, 0.12); holdIn(A0, 0, BRUSH, [Math.PI, 0, 0], [0, -0.02, 0.03]); blink(A0, t, 0.5);
      placeAt(A1, -20.0, PIT.floor, c + 0.85, -1.7); crouch(A1, 0.8, 0.8); const sc = Math.sin(t * 5.5); arm(A1, 0, -1.0 + sc * 0.15, 0.12); arm(A1, 1, -0.8, 0.1); holdIn(A1, 0, TROWEL, [Math.PI * 0.85, 0, 0], [0, -0.03, 0.04]); blink(A1, t, 1.4);
      const from = V(-15.2, PIT.floor, c + 1.0), to = V(-16.8, PIT.floor, c + 0.9); const k = range(t, 18.3, 19.9);
      placeAt(A2, lerp(from.x, to.x, easeInOut(k)), PIT.floor, lerp(from.z, to.z, easeInOut(k)), -Math.PI / 2 - 0.05); walk(A2, (t - 18.3) * 7.5, Math.min(1, Math.min(k, 1 - k) * 6)); arm(A2, 1, -0.5, 0.2);
      holdIn(A2, 1, BASKET, [0, 0, 0], [0, -0.32, 0.1]); BASKET.rotation.x = 0.4; blink(A2, t, 0.9);
      path([[18.1, [-11.0, -0.2, c + 0.3], [-18.8, -4.7, c], 40], [20.15, [-11.9, -0.55, c + 0.55], [-18.9, -4.75, c + 0.1], 40]], t);
    }],
    // ---- 8. thousands of warriors: across the front ranks ----
    ['ranks', 20.15, 22.45, t => {
      look(PITDAY, { focus: V(48, -5, 0), size: 26, dir: V(0.45, 1, 0.18) }); show('pit');
      path([[20.15, [65.5, 3.0, -0.6], [44, -4.3, -0.6], 40], [22.45, [70, 6.5, 2.2], [38, -5, -0.2], 40]], t);
    }],
    // ---- 9. arranged in massive underground formations: up and away ----
    ['aerial', 22.45, 25.5, t => {
      look(PITDAY, { focus: V(0, -5, 0), size: 78 }); show('pit');
      swoop([[0, [70.3, 6.9, 2.4], [37.6, -5, -0.2], 40], [0.5, [82, 22, 22], [16, -5, 0], 42], [1, [100, 46, 50], [2, -6, 0], 44]], t, 22.45, 25.5);
    }],
    // ---- 10. each soldier unique: faces, hair, armour ----
    ['faces', 25.5, 29.2, t => {
      look(PITDAY, { focus: V(48, -5, W.corrs[4].c), size: 8, hemiC: ['#eef2f6', '#7a6248', 1.15] }); show('pit');
      const c = W.corrs[4].c;
      path([[25.5, [53.6, -3.05, c + 1.9], [49.8, -3.3, c + 0.9], 40], [26.8, [52.4, -3.1, c + 0.9], [49.8, -3.3, c + 0.4], 40], [27.95, [52.3, -3.1, c - 0.9], [49.8, -3.3, c - 0.4], 40], [28.35, [51.9, -2.3, c - 1.0], [49.8, -3.15, c - 0.39], 40], [29.2, [52.1, -3.7, c - 0.6], [49.8, -3.95, c - 0.39], 40]], t);
    }],
    // ---- 11. over 2,000 years ago: a Qin workshop, figures being finished and painted ----
    ['workshop', 29.2, 32.2, t => {
      look(QIN, { focus: V(SHOP.x, 0, SHOP.z + 1), size: 16 }); show('shop');
      W.kilnLight.intensity = 16 + Math.sin(t * 17) * 2 + Math.sin(t * 29) * 1.5; W.kilnFlames.forEach((f, k) => { f.scale.y = 1 + Math.sin(t * 13 + k * 2) * 0.25; f.rotation.z = Math.sin(t * 7 + k) * 0.15; });
      const S = SHOP, sx = S.x - 2, sz = S.z - 3;
      const Q0 = QW[0], Q1 = QW[1], Q2 = QW[2], Q3 = QW[3];
      placeAt(Q0, sx - 0.75, 0, sz + 0.35, -2.2); const sw = Math.sin(t * 4.2); arm(Q0, 1, -1.3 + sw * 0.1, 0.25 + sw * 0.15); arm(Q0, 0, -0.9, 0.1); holdIn(Q0, 1, W.shopTool, [Math.PI * 0.8, 0, 0], [0, -0.03, 0.04]); lookAt(Q0, V(sx - 1.6, 1.6, sz - 0.4)); blink(Q0, t, 0.3);
      const pf = W.shopWarriors[4].position; placeAt(Q1, pf.x + 0.72, 0, pf.z + 0.45, -Math.PI / 2 - 0.55); const pb = Math.sin(t * 6); arm(Q1, 0, -1.35 + pb * 0.12, 0.05 + pb * 0.08); arm(Q1, 1, -0.4, 0.1); holdIn(Q1, 0, W.paintBrush, [Math.PI, 0, 0], [0, -0.02, 0.03]); lookAt(Q1, V(pf.x + 0.15, 1.3, pf.z + 0.1)); blink(Q1, t, 1.0);
      const k = range(t, 29.2, 32.2); placeAt(Q2, lerp(S.x - 9.5, S.x - 5.6, k), 0, lerp(S.z + 1.6, S.z + 1.2, k), Math.PI / 2 - 0.1); walk(Q2, (t - 29.2) * 7.2, 1); arm(Q2, 0, -2.7, 0.05); holdIn(Q2, 0, BASKET, [Math.PI, 0, 0], [0, 0.05, 0]); blink(Q2, t, 0.8);
      placeAt(Q3, W.kiln.x - 1.3, 0, W.kiln.z + 3.6, 2.6); crouch(Q3, 0.5, 0.5); arm(Q3, 0, -1.0, 0.1); arm(Q3, 1, -1.0, -0.1); lookAt(Q3, V(W.kiln.x, 0.6, W.kiln.z + 2.2)); blink(Q3, t, 1.6);
      puffs(V(W.kiln.x + 0.8, 4.4, W.kiln.z - 0.8), 12, t, 29.1, { spread: 0.6, rise: 3, size: 1.4, col: '#8a8078', op: 0.35, life: 3.2 });
      path([[29.2, [S.x + 5.2, 1.7, S.z + 9.6], [S.x - 1.4, 1.15, S.z + 1.6], 40], [32.2, [S.x + 4.2, 1.75, S.z + 8.4], [S.x - 1.9, 1.15, S.z + 1.3], 40]], t);
    }],
    // ---- 12. to protect the tomb of China's first emperor (the plain, c. 210 BC) ----
    ['tomb', 32.2, 36.0, t => {
      look(PLAIN, { focus: V(-60, 0, 0), size: 120 }); show('pit', 'roof210', 'tomb');
      anchor('army', V(12, -2, 0)); anchor('mound', V(MOUND.x, 92, MOUND.z));
      swoop([[0, [95, 36, 60], [12, -5, 2], 40], [0.45, [80, 70, 62], [-380, 0, 16], 32], [1, [40, 150, 60], [-1500, 60, 30], 24]], t, 32.2, 36.0);
    }],
    // ---- 13. and for centuries, it stayed buried: the cutaway again, seasons turning above ----
    ['buried', 36.0, 39.75, t => {
      const s = t - 36.0, u = (s / 1.25 + 0.3) % 1; const dn = Math.pow(0.5 - 0.5 * Math.cos(2 * Math.PI * u), 0.6), dl = 0.32 + 0.68 * dn;
      const mix = (a, b, k) => '#' + new THREE.Color(a).lerp(new THREE.Color(b), k).getHexString();
      look(SPRING, { focus: FX(0, -3, -2), size: 16, dir: V(Math.cos(u * Math.PI * 2) * 0.6, 0.5 + 0.3 * dn, 0.9), top: mix('#1c2a4a', '#86a9d2', dl), mid: mix('#3a3a52', '#efe4cf', dl), fog: [mix('#2a2a38', '#e8decd', dl), 180, 2600],
        hemiC: [mix('#6a7aa8', '#eef2f6', dl), '#8a7656', 0.45 + 0.6 * dl], keyC: [mix('#9fb4e8', '#ffe8c8', clamp(dn * 3)), 0.5 + 2.1 * dn], exposure: 1.08, sunC: dn > 0.15 ? '#fff0d8' : '#000000' });
      show('field', 'cut'); W.ground.visible = false; W.groundCut.visible = false; W.groundCutNoWell.visible = true; W.cutWell.visible = false; W.cutNoWell.visible = true;
      const season = (s / 0.9) % 1; W.groundMat.color.set(['#ffffff', '#e8f0d8', '#f4e2c4', '#ffffff'][Math.floor(season * 4)]).lerp(new THREE.Color('#ffffff'), 0.2);
      if (Math.floor(season * 4) === 3) W.groundMat.color.set('#f6f8fc');
      W.cutLights.forEach(l => l.intensity = 18);
      W.clouds.forEach((c, i) => { c.position.x = c.userData.x0 + s * 90; });
      motes(FX(0, -4.6, -3), 9, 2.2, 6, t, 0.4);
      path([[36.0, [WX + 0.2, -1.2, WZ + 15.0], [WX, -3.3, WZ - 2.5], 44], [39.75, [WX + 0.15, -1.9, WZ + 12.5], [WX, -3.5, WZ - 2.8], 44]], t);
    }],
    // ---- 14. waiting to be discovered: the buried soldier's view, up the well, as the hoe comes down ----
    ['found', 39.75, 41.45, t => {
      look(SPRING, { focus: FX(0, 0, 0), size: 6, hemiC: ['#f2e8d8', '#6a5038', 0.55], keyC: ['#ffe8c8', 2.4], dir: V(0.12, 1, 0.18), exposure: 1.1, near: 0.03 }); show('field', 'fieldNear', 'shaft');
      W.shaftLight.intensity = 26; W.soilCap.visible = false; W.wellHead.visible = false;
      const F0 = FARM[0], fp = FX(-0.5, WB, -0.46); place(F0, fp, faceYaw(fp, FX(0.16, 0, 0.14))); blink(F0, t, 0.2);
      const lift = easeInOut(range(t, 39.8, 40.15)) * (1 - easeOut(range(t, 40.2, 40.36)));
      arm(F0, 0, -0.5 - 2.3 * lift, 0.12); arm(F0, 1, -0.5 - 2.3 * lift, -0.05); holdIn(F0, 0, HOE, [1.55 - 0.3 * lift, 0, 0], [0.12, -0.04, 0]); F0.body.rotation.x = 0.25 - 0.2 * lift; F0.neck.rotation.x = 0.5;
      brows(F0, 0.9 * easeOut(range(t, 40.4, 40.7)), 0); talk(F0, 0.55 * easeOut(range(t, 40.45, 40.65)));
      puffs(FX(0.16, WB + 0.12, 0.14), 14, t, 40.36, { spread: 0.4, rise: 0.6, size: 0.3, op: 0.65, life: 0.9 });
      motes(FX(0, WB + 1.4, 0), 1.4, 2.6, 1.4, t, 0.35);
      path([[39.75, [WX + 0.36, WB + 0.08, WZ + 0.34], [WX - 0.25, 0.9, WZ - 0.3], 76], [41.45, [WX + 0.36, WB + 0.12, WZ + 0.34], [WX - 0.2, 1.3, WZ - 0.3], 72]], t);
    }],
    // ---- 15. today: the hall over Pit 1, the narrator at the rail, visitors (and one familiar bun) ----
    ['end', 41.45, DURATION, t => {
      look(HALL, { focus: V(20, -2, 20), size: 40 }); show('pit', 'hall'); W.hallFloor.visible = false;
      // the narrator at the glass rail, turning from the camera to the army
      placeAt(NAR, 20.6, 0.3, 31.8, Math.PI + 0.12); blink(NAR, t, 0.5);
      const g = narGesture(t, 41.7, 43.7, 0, 0.55); NAR.neck.rotation.x = 0.3 * easeInOut(range(t, 42.6, 43.3)); brows(NAR, 0.35 * g, 0); arm(NAR, 1, -0.45, 0.05);
      const spots = [[10.2, 0.1], [12.0, -0.25], [13.6, 0.2], [16.0, 0.0], [18.95, -0.1], [22.6, 0.3], [24.1, 0.1], [25.9, -0.15], [28.0, 0.2], [30.5, 0.05], [7.5, -0.3], [33.0, 0.2]];
      VIS.forEach((P, i) => { const [x, y] = spots[i]; placeAt(P, x, 0.3, 31.8 + (i % 3 === 2 ? 0.55 : 0), Math.PI + y); blink(P, t, i * 0.37); P.neck.rotation.x = 0.3; if (i % 4 === 1) { arm(P, 0, -0.5, 0.15); } if (i % 5 === 3) { arm(P, 1, -0.9, 0.1); P.neck.rotation.y = 0.4; } });
      // the bun guy, at the rail, phone up at the army
      placeAt(BUN, 18.35, 0.3, 32.6, Math.PI - 0.3); blink(BUN, t, 0.9); BUN.neck.rotation.x = 0.1; pointArm(BUN, 1, V(18.15, 2.05, 31.9)); arm(BUN, 0, -0.15, 0.1);
      holdIn(BUN, 1, PHONE, [Math.PI / 2 - 0.2, 0, 0], [0, -0.06, 0.03]); flash.visible = (t > 43.0 && t < 43.08);
      path([[41.45, [21.0, -0.5, 25.4], [20.45, 2.05, 32], 40], [43.0, [21.8, 0.2, 20.5], [19.7, 1.7, 32], 40], [DURATION, [24.5, 4.6, 6.0], [19.2, 1.1, 32], 40]], t);
    }],
  ];
  const bump = (t, c, w) => Math.max(0, 1 - Math.abs(t - c) / w);

  // ================= RENDER =================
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
