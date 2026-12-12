// The man who built his own castle (Mynyddislwyn, south Wales, 2019-2024): vertical low-poly documentary Short.
// Every frame is a pure function of time.
import { THREE, clamp, lerp, range, ease, easeOut, easeInOut, rng, V, mat, mesh, rbox, box, cyl, at, createRenderer, mergeGeometries } from './engine.js';
import { makeBlocky, rest, arm, talk, blink, brows, walk, resetLegs, frown, neutral, sit, crouch } from './blocky.js';
import { buildWorld, makeWheelbarrow, makeCar, makeDigger, hardHat, makeNotice, makeClipboard, makePhone, oneStone, makeSheep, groundH, TRACK, CASTLE, VALLEY_Z } from './sets.js';
import { initOverlay, updateOverlay, setCaptions, overlayEvents, WIPE } from './overlay.js';

const FPS = 30, DURATION = 52.0, DISSOLVE = 0.3;
const q = new URLSearchParams(location.search);
const { renderer, scene, camera, composer, camSet } = createRenderer({ ao: q.get('ao') !== '0', fov: 40 });
document.getElementById('stage').prepend(renderer.domElement);
const prevCanvas = document.getElementById('prev'), prevCtx = prevCanvas.getContext('2d');

let AMP = [];
const amp = t => AMP[Math.min(AMP.length - 1, Math.max(0, Math.round(t * FPS)))] || 0;
const keys = (K, t) => { if (t <= K[0][0]) return K[0][1]; for (let i = 0; i < K.length - 1; i++) { const [a, va] = K[i], [b, vb] = K[i + 1]; if (t < b) return lerp(va, vb, easeInOut((t - a) / (b - a))); } return K[K.length - 1][1]; };
const gH = (x, z) => groundH(x, z);
const G3 = (x, y, z) => V(x, gH(x, z) + y, z); // a point y metres above the ground
const CH = 0.17;
// height of the top of the last finished course of a wall at build progress p
const wallTop = (p, ord0 = 0, ord1 = 0.74, total = 3.25) => Math.max(0, Math.floor(((p - ord0 - 0.012) / (ord1 - ord0)) * total / CH - 0.5) + 1) * CH;

async function init() {
  for (const f of ['600 40px "Cormorant Garamond"', 'italic 600 40px "Cormorant Garamond"', 'italic 500 40px "Cormorant Garamond"', '700 40px "Playfair Display"', '800 40px "Playfair Display"', '700 40px "Cinzel"', '900 40px "Cinzel"', '600 40px "Cinzel"']) await document.fonts.load(f);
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
  const env = ({ top = '#000', mid = '#000', bottom = '#000', fog = null, hemiC = ['#ffffff', '#444444', 0.5], keyC = ['#ffffff', 2], dir = V(0.4, 1, 0.3), focus = V(0, 0, 0), size = 10, exposure = 1, ao = true, near = 0.15, far = 6000, sunC = '#000' }) => {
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
  // the looks: a misty Welsh morning, an ordinary bright day, golden hour, overcast, dusk
  const MORN = { top: '#7d9fc6', mid: '#efdcc2', bottom: '#a9b49a', fog: ['#e2dccf', 80, 1400], hemiC: ['#e9eef2', '#5f6a48', 0.95], keyC: ['#ffd9a8', 2.4], dir: V(0.75, 0.3, 0.5), sunC: '#ffe6c0' };
  const DAY = { top: '#6f9bcc', mid: '#dbe7ef', bottom: '#98a787', fog: ['#cbd8e2', 300, 4200], hemiC: ['#e6eef6', '#5f6a48', 0.95], keyC: ['#fff0d6', 2.6], dir: V(0.45, 0.75, 0.55), sunC: '#fff4e0' };
  const GOLD = { top: '#5876a6', mid: '#f3c288', bottom: '#8a8a62', fog: ['#e9c39a', 260, 3600], hemiC: ['#f2dcc0', '#5a5038', 0.85], keyC: ['#ffb86e', 2.6], dir: V(-0.78, 0.26, 0.5), exposure: 1.02, sunC: '#ffc880' };
  const GREY = { top: '#7d8893', mid: '#c3c9cd', bottom: '#8a9080', fog: ['#b8c0c6', 140, 2200], hemiC: ['#dfe4e8', '#5a6050', 1.35], keyC: ['#eef2f5', 0.7], dir: V(0.3, 0.9, 0.3), exposure: 1.05, sunC: '#000000' };
  const DUSK = { top: '#2c3a6a', mid: '#f0a06a', bottom: '#5a4a40', fog: ['#c08a72', 260, 3200], hemiC: ['#a8aed8', '#4a3a30', 1.05], keyC: ['#ff9a5a', 2.3], dir: V(-0.62, 0.16, 0.77), exposure: 1.22, sunC: '#ffb070' };
  const look = (L, o) => env({ ...L, ...o });

  // ================= WORLD AND PROPS =================
  const W = buildWorld(scene), CS = W.castle;
  const R0 = rng(4);
  const softTex = (blobs = 1) => { const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d'); const r = rng(blobs * 11);
    for (let i = 0; i < blobs; i++) { const x = blobs > 1 ? 24 + r() * 80 : 64, y = blobs > 1 ? 40 + r() * 48 : 64, rr = blobs > 1 ? 22 + r() * 26 : 64; const gr = g.createRadialGradient(x, y, 0, x, y, rr); gr.addColorStop(0, `rgba(255,255,255,${blobs > 1 ? 0.5 : 0.9})`); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, 128, 128); }
    const t = new THREE.CanvasTexture(c); return t; };
  const dustTex = softTex(1), mistTex = softTex(9);
  // valley mist banks (aerial shots) and low ground mist (close shots)
  const VMIST = Array.from({ length: 14 }, (_, i) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: mistTex, color: '#f4efe6', transparent: true, opacity: 0.55, depthWrite: false })); m.rotation.x = -Math.PI / 2;
    const x = -500 + (i * 397) % 1000, z = 330 + ((i * 131) % 260); m.position.set(x, gH(x, z) + 14 + (i % 4) * 6, z); m.scale.set(320 + (i % 5) * 60, 200 + (i % 3) * 50, 1); m.userData.noAO = true; m.renderOrder = 2; scene.add(m); return m; });
  const GMIST = Array.from({ length: 16 }, (_, i) => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: mistTex, color: '#f1ede4', transparent: true, depthWrite: false, opacity: 0.35 })); s.userData.noAO = true; scene.add(s); return s; });
  const PUFF = Array.from({ length: 30 }, () => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: dustTex, color: '#cfc6b4', transparent: true, depthWrite: false })); s.userData.noAO = true; scene.add(s); return s; });
  const barrow = makeWheelbarrow(); scene.add(barrow);
  { const RR = rng(41); for (let i = 0; i < 7; i++) { const s = oneStone(RR); s.scale.multiplyScalar(0.7); s.position.set((RR() - 0.5) * 0.4, 0.5 + RR() * 0.12, 0.05 + (RR() - 0.5) * 0.5); s.rotation.set(RR(), RR() * 3, RR()); barrow.add(s); } }
  const HELD = [0, 1, 2].map(i => { const s = oneStone(rng(60 + i)); s.scale.set(0.4, 0.17, 0.3); scene.add(s); return s; });
  const GROUNDSTONES = new THREE.Group(); { const RR = rng(66); for (let i = 0; i < 10; i++) { const s = oneStone(RR); s.position.set((RR() - 0.5) * 2.2, 0.07, (RR() - 0.5) * 1.6); s.rotation.y = RR() * 3; GROUNDSTONES.add(s); } scene.add(GROUNDSTONES); }
  const car = makeCar('#eceae4'); scene.add(car.g);
  const notice = makeNotice(); scene.add(notice.g);
  const ties = new THREE.Group(); for (const y of [1.21, 0.89]) at(mesh(box(0.15, 0.014, 0.14), mat('#111', { rough: 0.5 })), 0, y, 0, ties); notice.g.add(ties);
  const clip = makeClipboard(); scene.add(clip);
  const logBench = at(mesh(cyl(0.2, 0.22, 1.6, 9), mat('#6b4f35', { rough: 0.9 })), 0, 0, 0, scene); logBench.rotation.z = Math.PI / 2;
  const extraSheep = makeSheep(rng(91)); scene.add(extraSheep);
  const digger = makeDigger(); scene.add(digger);
  // raven
  const raven = new THREE.Group(); { const bm = mat('#141416', { rough: 0.6 }); at(mesh(rbox(0.16, 0.14, 0.42, 0.05), bm), 0, 0, 0, raven); at(mesh(rbox(0.12, 0.12, 0.14, 0.04), bm), 0, 0.04, 0.25, raven); at(mesh(box(0.04, 0.04, 0.12), mat('#2a2a2a')), 0, 0.02, 0.36, raven); at(mesh(box(0.14, 0.03, 0.18), bm), 0, 0, -0.28, raven);
    raven.userData.wings = [-1, 1].map(s => { const w = at(new THREE.Group(), s * 0.07, 0.04, 0, raven); at(mesh(box(0.48, 0.02, 0.22), bm), s * 0.24, 0, 0, w); return w; }); scene.add(raven); }
  // fire in the courtyard pit (dusk)
  const fire = at(new THREE.Group(), 1.2, 0, -0.8, CS.G); const flameM = mat('#ffb347', { emissive: '#ff8a1e', ei: 2.2 }), flameM2 = mat('#ffe08a', { emissive: '#ffd060', ei: 2.6 });
  const FL = [0, 1, 2, 3, 4].map(k => at(mesh(new THREE.ConeGeometry(0.16 - k * 0.02, 0.55 - k * 0.05, 5), k % 2 ? flameM2 : flameM, { cast: false }), Math.cos(k * 1.3) * 0.12, 0.3, Math.sin(k * 1.3) * 0.12, fire));
  const fireLight = new THREE.PointLight('#ff9a40', 0, 14, 1.6); fireLight.position.set(0, 0.8, 0); fire.add(fireLight);
  // phones with camera flashes, for the visitors
  const flashM = mat('#ffffff', { emissive: '#ffffff', ei: 3 });
  const PHONES = Array.from({ length: 7 }, () => { const p = makePhone(); const f = at(mesh(box(0.03, 0.03, 0.005), flashM, { cast: false }), 0.02, 0.055, -0.009, p); p.userData.flash = f; scene.add(p); return p; });

  // ================= CAST =================
  const NAR = makeBlocky({ skin: '#f1caa6', hair: 'curly', hairColor: '#6b4124', browColor: '#4a2c18', shirt: '#161616', sleeves: 'short', pants: '#33425e', shoes: '#f0f0f0', seed: 11 });
  // the builder: a generic stand-in for Mikey Allen, not a likeness
  const MIK = makeBlocky({ seed: 21, skin: '#e7bb93', hair: 'short', hairColor: '#4a3322', browColor: '#3a2618', beard: '#4a3322', shirt: '#59613f', sleeves: 'long', pants: '#4b4a44', shoes: '#3b2b1f', gloves: '#7a6448' });
  // the bun guy, hidden in the background of the crowd shot
  const BUN = makeBlocky({ seed: 33, skin: '#CF956F', hair: 'bun', hairColor: '#1D1712', browColor: '#1D1712', mustache: 'thin', soulPatch: true, chains: '#cfd3d8', shirt: '#151517', sleeves: 'short', pants: '#34466A', shoes: '#ECECEC' });
  const OFF = makeBlocky({ seed: 51, skin: '#d9a77c', hair: 'short', hairColor: '#17120f', shirt: '#2a3550', jacket: '#1f2a44', sleeves: 'long', pants: '#2a2f3a', shoes: '#151515', hivis: '#d6f03a', lanyard: '#2a5fae', glasses: true });
  const SKIN = ['#f1caa6', '#eac096', '#e3b58c', '#f3d1b3', '#d9a77c', '#c68e62', '#e8bc92', '#a8714b', '#8d5a3b'];
  const HAIR = ['short', 'side', 'bob', 'long', 'short', 'bald', 'side', 'bob', 'curly', 'afro'];
  const SHIRT = ['#3d5a80', '#9a8f7a', '#6b4f4f', '#2f4f4f', '#c9c1b0', '#5b6b8c', '#8a3b3b', '#4e6b4e', '#7a6a9a', '#d8d2c4', '#344055', '#a0785a', '#b8863b', '#e0d6c2'];
  const COATS = ['#2f4a3a', '#6a2f2f', '#2c3e5c', '#5a4a3a', '#7a7a70', '#3a3a3a', '#8a6a3a', null, null, null];
  const PANTS = ['#2f3d57', '#3b3b3b', '#4a4238', '#22303f', '#5a4a3a', '#6a6a60'];
  const person = (seed, o = {}) => { const r = rng(seed * 97 + 3); const hair = HAIR[Math.floor(r() * HAIR.length)]; const old = r() < 0.18;
    return makeBlocky({ seed, skin: SKIN[Math.floor(r() * SKIN.length)], hair, hairColor: old ? '#b9b4ac' : (r() < 0.75 ? '#17120f' : '#5a3a22'), shirt: SHIRT[Math.floor(r() * SHIRT.length)], sleeves: 'long', pants: PANTS[Math.floor(r() * PANTS.length)], shoes: r() < 0.5 ? '#2a2a2a' : '#e6e6e6', glasses: r() < 0.2, jacket: COATS[Math.floor(r() * COATS.length)], beanie: r() < 0.15 ? ['#a3262a', '#2f4a6a', '#5a6a3a'][Math.floor(r() * 3)] : null, ...o }); };
  const CAST = [];
  const add = P => { scene.add(P.root); CAST.push(P); P.root.visible = false; return P; };
  [NAR, MIK, BUN, OFF].forEach(add);
  const CROWD = Array.from({ length: 16 }, (_, i) => add(person(500 + i)));
  // the construction crew he never had: ghosts
  const ghostM = new THREE.MeshStandardMaterial({ color: '#d6e6ff', emissive: '#9fc0ff', emissiveIntensity: 0.45, transparent: true, opacity: 0.5, depthWrite: false, roughness: 0.6 });
  const CREW = [0, 1, 2].map(i => { const P = add(makeBlocky({ seed: 700 + i, hair: 'short', sleeves: 'long', hivis: '#ffffff' })); P.head.add(hardHat()); return P; });
  const ghostify = g => g.traverse(o => { if (o.isMesh) { o.material = ghostM; o.castShadow = false; o.userData.noAO = true; } });
  CREW.forEach(P => ghostify(P.root)); ghostify(digger);
  const shovel = new THREE.Group(); at(mesh(box(0.04, 1.1, 0.04), ghostM), 0, 0.55, 0, shovel); at(mesh(box(0.22, 0.28, 0.02), ghostM), 0, -0.05, 0, shovel); scene.add(shovel);
  const plans = at(mesh(box(0.42, 0.3, 0.01), ghostM), 0, 0, 0, scene);

  // ================= HELPERS =================
  const place = (P, pos, yaw = 0) => { P.root.visible = true; P.root.position.copy(pos); P.root.rotation.set(0, yaw, 0); rest(P); resetLegs(P); P.body.position.z = 0; };
  const placeG = (P, x, z, yaw = 0) => place(P, V(x, gH(x, z), z), yaw);
  const pointArm = (P, i, target) => { P.root.updateMatrixWorld(true); const sh = P.arms[i].sh, local = P.body.worldToLocal(target.clone()).sub(sh.position), d = local.length(); local.normalize(); sh.rotation.set(Math.atan2(-local.z, -local.y), 0, Math.asin(clamp(local.x, -1, 1))); return d; };
  const lookAt = (P, target, k = 1) => { P.root.updateMatrixWorld(true); const l = P.body.worldToLocal(target.clone()); const hp = P.neck.position; P.neck.rotation.y = clamp(Math.atan2(l.x - hp.x, l.z - hp.z), -1.1, 1.1) * k; P.neck.rotation.x = clamp(-Math.atan2(l.y - hp.y - 0.25, Math.hypot(l.x - hp.x, l.z - hp.z)), -0.5, 0.5) * k; };
  const say = (P, t) => talk(P, amp(t));
  const handsMid = P => { P.root.updateMatrixWorld(true); return P.hands[0].getWorldPosition(V(0, 0, 0)).add(P.hands[1].getWorldPosition(V(0, 0, 0))).multiplyScalar(0.5); };
  // hold a stone in both hands at `pos` (arms aim at its sides), and put the stone between the hands
  const holdStone = (P, stone, pos, yawS = null) => {
    const yaw = P.root.rotation.y, lx = V(Math.cos(yaw), 0, -Math.sin(yaw));
    pointArm(P, 0, pos.clone().addScaledVector(lx, -0.2)); pointArm(P, 1, pos.clone().addScaledVector(lx, 0.2));
    const m = handsMid(P); stone.visible = true; stone.position.copy(m).add(V(0, -0.03, 0)); stone.rotation.set(0, yawS ?? yaw, 0); return m;
  };
  const cam = (pos, tgt, fov = 40) => camSet(pos, tgt, fov);
  const path = (K, t) => {
    const n = K.length; let i = 0; while (i < n - 2 && t >= K[i + 1][0]) i++;
    const k0 = K[Math.max(0, i - 1)], k1 = K[i], k2 = K[Math.min(n - 1, i + 1)], k3 = K[Math.min(n - 1, i + 2)];
    let u = clamp((t - k1[0]) / (k2[0] - k1[0] || 1)); if (n === 2) u = lerp(u, easeInOut(u), 0.7); else if (i === 0) u = lerp(u, u * u * (2 - u), 0.6); else if (i === n - 2) u = lerp(u, 1 - (1 - u) * (1 - u) * (1 + u), 0.6);
    const cr = (a, b, c, d) => { const u2 = u * u, u3 = u2 * u; return 0.5 * (2 * b + (-a + c) * u + (2 * a - 5 * b + 4 * c - d) * u2 + (-a + 3 * b - 3 * c + d) * u3); };
    const v = j => [0, 1, 2].map(c => cr(k0[j][c], k1[j][c], k2[j][c], k3[j][c]));
    cam(V(...v(1)), V(...v(2)), lerp(k1[3] ?? 40, k2[3] ?? 40, u));
  };
  // one eased move along keys at 0..1, driven by a virtual parameter (no jerk at the ends)
  const swoop = (K, t, a, b) => path(K, ease(clamp((t - a) / (b - a))));
  function walkTo(P, from, to, t0, t1, t) {
    const k = clamp((t - t0) / (t1 - t0)), d = from.distanceTo(to), s = d * (k < 0.15 ? (k * k) / 0.3 : k > 0.85 ? 1 - ((1 - k) * (1 - k)) / 0.3 : (k - 0.075) / 0.85);
    const dir = to.clone().sub(from).normalize(); P.root.position.copy(from.clone().addScaledVector(dir, clamp(s, 0, d))); P.root.position.y = gH(P.root.position.x, P.root.position.z); if (k > 0) P.root.rotation.y = Math.atan2(dir.x, dir.z);
    if (k > 0 && k < 1) walk(P, (s / 0.62) * Math.PI, Math.min(1, Math.min(k, 1 - k) * 8));
  }
  const puffs = (from, n, t, t0, { spread = 1, rise = 1.5, size = 1.2, col = '#cfc6b4', op = 0.45, life = 0.9 } = {}) => {
    for (let i = 0; i < n && i < PUFF.length; i++) { const p = PUFF[i], k = (t - t0) / life - (i % 5) * 0.03; if (k < 0 || k > 1) continue;
      const a = i * 2.39996, r = (0.3 + (i * 0.618) % 1) * spread * easeOut(k); p.visible = true; p.material.color.set(col);
      p.position.set(from.x + Math.cos(a) * r, from.y + rise * k * ((i * 0.37) % 1 + 0.4), from.z + Math.sin(a) * r); const sc = size * (0.6 + k); p.scale.set(sc, sc, 1); p.material.opacity = op * Math.sin(Math.PI * Math.min(1, k * 1.4)) * (1 - k); }
  };
  const groundMist = (cx, cz, t, op = 0.3, spread = 14) => GMIST.forEach((s, i) => { const r = (i * 0.618) % 1, r2 = (i * 0.414) % 1; s.visible = true; const x = cx + (r - 0.5) * spread * 2 + t * 0.35, z = cz + (r2 - 0.5) * spread; s.position.set(x, gH(x, z) + 0.6 + r2 * 0.8, z); const sc = 5 + r * 5; s.scale.set(sc * 1.6, sc * 0.5, 1); s.material.opacity = op * (0.6 + 0.4 * r2); });
  const hideFX = () => {
    VMIST.forEach(m => m.visible = false); GMIST.forEach(s => s.visible = false); PUFF.forEach(s => s.visible = false); HELD.forEach(s => s.visible = false);
    barrow.visible = false; GROUNDSTONES.visible = false; car.g.visible = false; notice.g.visible = false; ties.visible = false; clip.visible = false; logBench.visible = false; extraSheep.visible = false; digger.visible = false; shovel.visible = false; plans.visible = false;
    raven.visible = false; fire.visible = false; fireLight.intensity = 0; PHONES.forEach(p => { p.visible = false; if (p.parent !== scene) scene.add(p); });
    if (clip.parent !== scene) scene.add(clip);
    CS.dream.visible = false; CS.dream.scale.set(1, 1, 1); CS.dream.position.set(0, 0, 0); CS.setProgress(1); W.heap.visible = true; W.winMat.emissiveIntensity = 0;
    W.clouds.forEach(c => { c.position.x = c.userData.x0 ?? (c.userData.x0 = c.position.x); });
    W.sheep.forEach((s, i) => { s.userData.head.rotation.x = 0.35 + Math.sin(i * 1.7) * 0.15; });
    ghostM.opacity = 0.5;
  };
  const dreamOp = k => { CS.dream.visible = k > 0.001; CS.dream.userData.dEdge.opacity = 0.95 * k; CS.dream.userData.dFace.opacity = 0.035 * k; };
  const grazing = t => W.sheep.forEach((s, i) => { s.userData.head.rotation.x = 0.45 + Math.sin(t * 1.3 + i * 1.7) * 0.18; });

  // ================= SHOTS =================
  const SHOTS = [
    // ---- 1. a castle on a Welsh hillside; the narrator in front of it ----
    ['reveal', 0, 2.72, t => {
      look(MORN, { focus: V(0, 0, 4), size: 24 });
      grazing(t);
      placeG(NAR, 1.7, 8.6, 0.32); say(NAR, t); blink(NAR, t, 0.3);
      const op = easeOut(range(t, 0.95, 1.35)) * (1 - 0.35 * range(t, 2.2, 2.7));
      arm(NAR, 0, -0.35 * op - 0.02, 0.06 + 0.85 * op); arm(NAR, 1, -0.35 * op - 0.02, 0.06 + 0.85 * op); brows(NAR, 0.6 * op, 0);
      NAR.neck.rotation.y = keys([[0, 0.05], [1.0, 0.0], [1.6, 0.25]], t);
      path([[0, [3.1, 1.66, 11.9], [1.7, 1.52, 8.6], 40], [1.35, [7.5, 3.5, 18.0], [0.5, 2.0, 4.0], 42], [2.72, [22, 13, 34], [-0.5, 1.5, 0], 46]], t);
    }],
    // ---- 2. two hands set a stone ----
    ['hands', 2.72, 4.0, t => {
      look(DAY, { focus: V(-2, 1, 4), size: 6 }); const p = 0.3; CS.setProgress(p); W.heap.visible = false;
      placeG(MIK, -2.0, 3.95, 0); blink(MIK, t, 0.2); MIK.body.rotation.x = 0.12; lookAt(MIK, V(-2, 1.2, 4.7), 0.6);
      const top = wallTop(p), land = 3.3, k = easeInOut(range(t, 2.72, land));
      const tgt = V(-2.0, top + 0.085 + 0.34 * (1 - k) + (t > land ? -0.012 * Math.sin(Math.min(1, (t - land) / 0.12) * Math.PI) : 0), 4.68 - 0.08 * (1 - k));
      holdStone(MIK, HELD[0], tgt); HELD[0].position.copy(tgt); HELD[0].rotation.set(0, 0.03, 0);
      if (t > 3.55) { const pr = Math.sin(clamp((t - 3.55) / 0.35) * Math.PI) * 0.015; MIK.arms.forEach(a => a.sh.rotation.x -= pr * 2); }
      path([[2.72, [-1.0, 1.5, 6.7], [-1.95, 1.5, 4.4], 40], [4.0, [-1.05, 1.5, 6.45], [-1.95, 1.52, 4.4], 40]], t);
    }],
    // ---- 3. Mikey Allen, 2019, on the empty hillside ----
    ['mikey', 4.0, 6.45, t => {
      look(DAY, { focus: V(0, 0, 8), size: 22 }); CS.setProgress(0); W.heap.visible = false; grazing(t);
      placeG(MIK, -0.4, 12.4, 0.3); blink(MIK, t, 0.6);
      MIK.neck.rotation.y = keys([[4.0, 0.6], [4.9, -0.45], [5.6, -0.2], [6.2, 0.9]], t); MIK.root.rotation.y = 0.3 + 0.5 * easeInOut(range(t, 5.9, 6.45));
      const hips = easeOut(range(t, 4.5, 4.9)); arm(MIK, 0, 0.25 * hips, 0.06 + 0.55 * hips, 0); arm(MIK, 1, 0.25 * hips, 0.06 + 0.55 * hips, 0);
      path([[4.0, [-1.2, 1.55, 18.6], [-0.3, 1.35, 11.6], 40], [6.45, [-1.1, 1.58, 17.2], [-0.3, 1.4, 11.6], 40]], t);
    }],
    // ---- 4. the dream: a castle in golden light where there is only grass ----
    ['dream', 6.45, 8.0, t => {
      look(DAY, { focus: V(0, 0, 6), size: 22 }); CS.setProgress(0); W.heap.visible = false; grazing(t);
      placeG(MIK, -0.4, 12.4, Math.PI); blink(MIK, t, 0.1); MIK.neck.rotation.x = -0.08;
      const k = easeOut(range(t, 6.9, 7.55)); dreamOp(Math.min(1, range(t, 6.85, 7.05) * 1.5)); CS.dream.scale.set(1, Math.max(0.001, k), 1);
      path([[6.45, [0.4, 2.2, 18.5], [-1.6, 2.0, 0], 46], [8.0, [0.3, 2.35, 17.8], [-1.6, 2.2, 0], 46]], t);
    }],
    // ---- 5. the Welsh countryside: the valley, the village, the hill ----
    ['wales', 8.0, 11.6, t => {
      look(MORN, { fog: ['#e6e0d4', 200, 2600], focus: V(0, 0, 40), size: 120, near: 0.8 });
      CS.setProgress(0); W.heap.visible = false; dreamOp(1); grazing(t);
      swoop([[0, [-90, -95, 600], [0, -40, 150], 48], [0.5, [-30, 8, 210], [0, -3, 30], 46], [1, [16, 16, 52], [0, 1.5, 0], 42]], t, 8.0, 11.6);
    }],
    // ---- 6. no construction crew ----
    ['crew', 11.6, 13.2, t => {
      look(DAY, { focus: V(0, 0, 5), size: 16 }); const p = 0.04; CS.setProgress(p); W.heap.visible = false;
      barrow.visible = true; barrow.position.set(1.0, gH(1, 10), 10.0); barrow.rotation.set(0, Math.PI, 0);
      placeG(MIK, 1.0, 11.05, Math.PI); blink(MIK, t); arm(MIK, 0, -0.32, 0.2); arm(MIK, 1, -0.32, 0.2); MIK.neck.rotation.y = keys([[11.6, 0.0], [12.3, -0.45], [12.9, 0.35]], t);
      const gone = 12.62, gk = range(t, gone - 0.05, gone + 0.18);
      ghostM.opacity = 0.5 * (1 - gk);
      if (gk < 1) {
        const sq = 1 - 0.3 * gk;
        placeG(CREW[0], 3.2, 6.6, -2.4); CREW[0].body.rotation.x = 0.3; arm(CREW[0], 0, -0.9, 0.1); arm(CREW[0], 1, -0.7, -0.1); shovel.visible = true; CREW[0].root.updateMatrixWorld(true); shovel.position.copy(CREW[0].hands[0].getWorldPosition(V(0, 0, 0))).add(V(0, -0.6, 0)); shovel.rotation.set(0.3, -2.4, 0.2);
        placeG(CREW[1], -2.8, 7.0, 2.6); arm(CREW[1], 0, -1.1, 0.1); arm(CREW[1], 1, -1.1, 0.1); plans.visible = true; CREW[1].root.updateMatrixWorld(true); plans.position.copy(handsMid(CREW[1])).add(V(0, 0.08, 0)); plans.rotation.set(-0.6, 2.6, 0);
        placeG(CREW[2], 5.4, 1.2, -1.2); arm(CREW[2], 0, -0.4, 0.3); CREW[2].neck.rotation.y = 0.4;
        digger.visible = true; digger.position.set(-5.6, 0, 1.6); digger.rotation.set(0, 0.7, 0);
        for (const P of CREW) { P.root.scale.set(1, sq, 1); blink(P, t); }
        digger.scale.set(1, sq, 1);
      }
      for (const P of CREW) if (gk >= 1) P.root.visible = false; else P.root.visible = true;
      puffs(V(0.5, 0.6, 4.5), 30, t, gone, { spread: 6, rise: 1.6, size: 2.2, col: '#e8eef8', op: 0.5, life: 0.8 });
      path([[11.6, [8, 4.5, 20], [-0.5, 1.0, 5.5], 48], [13.2, [7.6, 4.3, 19.2], [-0.5, 1.0, 5.4], 48]], t);
    }],
    // ---- 7. collecting stones from the hillside ----
    ['collect', 13.2, 15.1, t => {
      look(DAY, { focus: V(-24, 0, -19), size: 10 }); CS.setProgress(0.12);
      const bx = -18.5, bz = -16.6; GROUNDSTONES.visible = true; GROUNDSTONES.position.set(-21.4, gH(-21.4, -18.4), -18.4); barrow.visible = true; barrow.position.set(bx, gH(bx, bz), bz); barrow.rotation.set(0, 2.2, 0);
      const mx = -19.8, mz = -17.2; placeG(MIK, mx, mz, -0.35); blink(MIK, t, 0.5);
      const stoneG = G3(mx - 0.19, 0.1, mz + 0.52);
      if (t < 14.3) {
        const up = easeInOut(range(t, 13.7, 14.25)); crouch(MIK, 1 - up * 0.9, 1.05 - 0.8 * up);
        const hp = stoneG.clone().lerp(G3(mx - 0.08, 1.05, mz + 0.42), up); holdStone(MIK, HELD[0], hp); HELD[0].position.copy(hp); lookAt(MIK, hp, 0.8);
      } else {
        MIK.root.rotation.y = -0.35 + 1.15 * easeInOut(range(t, 14.3, 14.62)); crouch(MIK, 0.1, 0.2 + 0.1 * range(t, 14.3, 14.62));
        const tray = G3(bx, 0.62, bz);
        if (t < 14.62) { const hp = holdStone(MIK, HELD[0], G3(mx + 0.2, 1.05, mz + 0.5).lerp(tray, easeInOut(range(t, 14.3, 14.62)) * 0.6)); HELD[0].position.copy(handsMid(MIK)); }
        else { const k = clamp((t - 14.62) / 0.18); HELD[0].visible = true; const from = G3(mx + 0.45, 0.98, mz + 0.35).lerp(tray, 0.6); HELD[0].position.copy(from.clone().lerp(tray, k)); HELD[0].position.y = lerp(from.y, tray.y, k * k); HELD[0].rotation.set(k * 0.6, 0.4, k * 0.3);
          arm(MIK, 0, -0.7 * (1 - range(t, 14.75, 15.1)), 0.1); arm(MIK, 1, -0.7 * (1 - range(t, 14.75, 15.1)), 0.1); }
        lookAt(MIK, tray, 0.7);
      }
      path([[13.2, [-14.8, 1.6, -12.2], [-19.8, 0.6, -17.0], 44], [15.1, [-15.2, 1.65, -12.0], [-19.7, 0.62, -17.0], 44]], t);
    }],
    // ---- 8. carefully putting them together ----
    ['wall', 15.1, 17.5, t => {
      look(DAY, { focus: V(-8, 0, -1), size: 8 }); const p = 0.17; CS.setProgress(p);
      placeG(MIK, -7.95, -1.0, Math.PI / 2); blink(MIK, t, 0.9); MIK.body.rotation.x = 0.55;
      const top = wallTop(p, 0.02, 0.76), land = 16.35, k = easeInOut(range(t, 15.25, land));
      const wig = t > land && t < 16.9 ? Math.sin((t - land) * 22) * 0.05 * (1 - range(t, land, 16.9)) : 0;
      const tgt = V(-7.32, top + 0.085 + 0.32 * (1 - k), -1.0 + 0.05 * (1 - k));
      if (t < 16.85) { holdStone(MIK, HELD[0], tgt); }
      else { const tap = Math.max(0, Math.sin(((t - 16.95) / 0.16) * Math.PI)) * (t > 16.95 && t < 17.4 ? 1 : 0); pointArm(MIK, 0, tgt.clone().add(V(0, 0.15 + 0.08 * tap, -0.05))); arm(MIK, 1, -0.6, 0.15); }
      HELD[0].visible = true; HELD[0].position.copy(tgt); HELD[0].rotation.set(0, Math.PI / 2 + wig, 0);
      lookAt(MIK, tgt, 0.9);
      path([[15.1, [-3.4, 2.05, -5.0], [-7.7, 0.95, -0.9], 44], [17.5, [-3.2, 2.0, -4.6], [-7.7, 0.95, -0.9], 44]], t);
    }],
    // ---- 9. day after day: a time-lapse of the build, 2019-2022 ----
    ['timelapse', 17.5, 20.35, t => {
      // smooth day/night: nights stay dusky blue (never black) and fade over ~0.3 s, so the cycle reads as a time-lapse, not a strobe
      const s = t - 17.5, u = (s / 0.71 + 0.2) % 1, a = lerp(-0.4, Math.PI + 0.4, u), sunUp = Math.sin(a);
      const dn = Math.pow(0.5 - 0.5 * Math.cos(2 * Math.PI * u), 0.6), dl = 0.3 + 0.7 * dn;
      const dir = V(Math.cos(a), Math.max(0.12, sunUp), 0.45), warm = clamp(1 - dn * 1.6);
      const mix = (c1, c2, k) => '#' + new THREE.Color(c1).lerp(new THREE.Color(c2), k).getHexString();
      env({ top: mix('#0d1430', '#6f9bcc', dl), mid: mix(mix('#1a2140', '#dbe7ef', dl), '#f0a070', warm * dl), bottom: mix('#101418', '#98a787', dl), fog: [mix('#1a2030', '#cbd8e2', dl), 300, 4200],
        hemiC: [mix('#3a4a78', '#e6eef6', dl), '#3a4030', 0.4 + 0.55 * dl], keyC: [mix('#9fb4e8', mix('#ffb070', '#fff0d6', 1 - warm), clamp(dn * 3)), 0.55 + 2.05 * dn], dir, focus: V(0, 0, 0), size: 22, exposure: 1.05, sunC: dn > 0.12 ? '#fff0d0' : '#000000' });
      W.clouds.forEach(c => { c.position.x = c.userData.x0 + s * 160; });
      const p = lerp(0.17, 0.66, easeInOut(range(t, 17.5, 20.35))); CS.setProgress(p);
      W.winMat.emissiveIntensity = 1.4 * (1 - dn);
      if (dn > 0.3) { const SP = [[-8.3, -1, Math.PI / 2], [3, 6.2, Math.PI], [7.9, 1.5, -Math.PI / 2], [-3.5, -6.1, 0], [-7.2, 7.6, Math.PI * 0.8], [5.2, -6.8, 0.3], [0.8, 3.6, 0], [-4.8, 6.1, Math.PI]];
        const sp = SP[Math.floor(s * 7) % SP.length]; placeG(MIK, sp[0], sp[1], sp[2]); MIK.body.rotation.x = 0.35; arm(MIK, 0, -1.0, 0.1); arm(MIK, 1, -1.1, 0.12); }
      barrow.visible = true; const bi = Math.floor(s / 0.71); barrow.position.set([9, 4, -9.5, 2][bi % 4], 0, [7, 8.2, 2, -7.5][bi % 4]); barrow.rotation.set(0, bi * 1.7, 0);
      path([[17.5, [17, 11, 22], [-0.5, 1.0, 0], 48], [20.35, [16.4, 10.4, 21], [-0.5, 1.1, 0], 48]], t);
    }, null],
    // ---- 10. before and after: 2019 -> 2023 ----
    ['transform', 20.35, 23.0, t => { transformState(t, false); }, t => {
      if (t < WIPE[0] - 0.02) return false;
      applyShot([0, 0, 0, tt => transformState(tt, true)], t); composer.render();
      const x = Math.round(1080 * easeInOut(range(t, WIPE[0], WIPE[1])));
      prevCtx.clearRect(0, 0, 1080, 1920); if (x > 0) prevCtx.drawImage(renderer.domElement, 0, 0, x, 1920, 0, 0, x, 1920); prevCanvas.style.opacity = 1; return true;
    }],
    // ---- 11. a castle straight out of medieval times ----
    ['medieval', 23.0, 25.6, t => {
      look(MORN, { fog: ['#e2ddd2', 30, 900], focus: V(-6, 0, 4), size: 14 }); groundMist(-5, 9, t, 0.32, 12); grazing(t);
      raven.visible = true; const rk = range(t, 23.4, 25.4); raven.position.set(lerp(4.5, -16, rk), lerp(7.4, 6.4, rk) + Math.sin(t * 5) * 0.08, lerp(6.5, 1.5, rk)); raven.rotation.set(0, -Math.PI / 2 - 0.24, Math.sin(t * 3) * 0.1);
      raven.userData.wings.forEach((w, i) => { w.rotation.z = (i ? 1 : -1) * Math.sin(t * 16) * 0.75; });
      path([[23.0, [-2.6, 0.42, 12.6], [-6.4, 2.6, 5.0], 44], [25.6, [-3.0, 0.5, 11.4], [-7.0, 4.8, 5.0], 44]], t);
    }],
    // ---- 12. he carefully built its walls ----
    ['build2', 25.6, 27.75, t => {
      look(DAY, { focus: V(-1, 0, 6), size: 10 }); const p = 0.4; CS.setProgress(p);
      placeG(MIK, -4.2, 5.8, Math.PI); blink(MIK, t, 0.4);
      const top = wallTop(p), land = 26.95, k = easeInOut(range(t, 25.6, land));
      const tgt = V(-4.2, top + 0.085 + 0.3 * (1 - k), 5.33 + 0.12 * (1 - k));
      if (t < 27.25) holdStone(MIK, HELD[0], tgt); else { arm(MIK, 0, -2.2, 0.12); arm(MIK, 1, -0.3, 0.1); }
      HELD[0].visible = true; HELD[0].position.copy(tgt); HELD[0].rotation.set(0, 0.04, 0); lookAt(MIK, tgt, 0.8);
      path([[25.6, [-10.0, 1.7, 9.8], [-4.2, 1.6, 5.6], 40], [27.75, [-8.8, 1.75, 9.2], [-4.2, 1.65, 5.6], 40]], t);
    }],
    // ---- 13. added towers ----
    ['tower', 27.75, 28.75, t => {
      look(DAY, { focus: V(-7, 0, 5), size: 10 }); CS.setProgress(lerp(0.62, 1.0, easeOut(range(t, 27.75, 28.6))));
      path([[27.75, [-1.8, 1.1, 11.2], [-7, 1.8, 5], 46], [28.75, [-2.1, 1.0, 11.6], [-7, 4.6, 5], 46]], t);
    }],
    // ---- 14. and watched his dream become reality ----
    ['reality', 28.75, 31.5, t => {
      look(GOLD, { focus: V(0, 0, 6), size: 20 }); grazing(t);
      logBench.visible = true; logBench.position.set(3.2, gH(3.2, 15.4) + 0.2, 15.4); logBench.rotation.set(0, 0, Math.PI / 2);
      placeG(MIK, 3.2, 15.4, Math.PI); sit(MIK, 0.38); MIK.root.position.y = gH(3.2, 15.4); arm(MIK, 0, -0.6, 0.1); arm(MIK, 1, -0.6, 0.1); MIK.neck.rotation.x = -0.05; blink(MIK, t, 0.5);
      const al = easeInOut(range(t, 29.0, 30.4)); dreamOp(Math.min(range(t, 28.9, 29.3), 1 - range(t, 30.45, 31.25))); CS.dream.scale.setScalar(lerp(1.06, 1.0, al)); CS.dream.position.y = lerp(0.6, 0, al);
      path([[28.75, [5.6, 1.6, 19.9], [-0.5, 2.0, 2.0], 44], [31.5, [5.2, 1.7, 19.1], [-0.5, 2.1, 2.0], 44]], t);
    }],
    // ---- 15. "But building a castle wasn't as simple as he expected." ----
    ['but', 31.5, 35.2, t => {
      look(GREY, { focus: V(-2, 0, 8), size: 12 });
      placeG(NAR, -2.4, 9.6, 0.12); say(NAR, t); blink(NAR, t, 0.7);
      const fin = easeOut(range(t, 31.85, 32.1)) * (1 - easeInOut(range(t, 32.9, 33.25)));
      arm(NAR, 0, lerp(-0.02, -2.7, fin), lerp(0.06, 0.3, fin));
      const sh = easeOut(range(t, 33.45, 33.75)) * (1 - 0.4 * range(t, 34.6, 35.2));
      arm(NAR, 1, -0.4 * sh - 0.02, 0.06 + 0.6 * sh); if (fin < 0.05) arm(NAR, 0, -0.4 * sh - 0.02, 0.06 + 0.6 * sh);
      brows(NAR, 0.9 * Math.max(sh, fin), 0); NAR.neck.rotation.y = t > 34.2 ? Math.sin((t - 34.2) * 9) * 0.16 * (1 - range(t, 34.6, 35.1)) : 0;
      if (t > 34.4 && amp(t) < 0.06) frown(NAR);
      path([[31.5, [-1.72, 1.66, 13.5], [-2.4, 1.42, 9.6], 40], [35.2, [-1.78, 1.64, 13.0], [-2.4, 1.44, 9.6], 40]], t);
    }],
    // ---- 16. the council arrives ----
    ['car', 35.2, 37.4, t => {
      look(GREY, { focus: V(6, 0, 22), size: 28 });
      const pts = [V(18, 0, 46), V(6, 0, 24), V(4.8, 0, 17.5)], L1 = pts[0].distanceTo(pts[1]), L2 = pts[1].distanceTo(pts[2]);
      const sArc = (L1 + L2) * easeOut(range(t, 35.2, 37.0) * 0.98 + 0.02 * range(t, 35.2, 37.0)), seg = sArc < L1 ? 0 : 1, kk = seg ? (sArc - L1) / L2 : sArc / L1;
      const a = pts[seg], b = pts[seg + 1], pos = a.clone().lerp(b, clamp(kk)); pos.y = gH(pos.x, pos.z) - 0.06;
      car.g.visible = true; car.g.position.copy(pos); car.g.rotation.set(0, Math.atan2(b.x - a.x, b.z - a.z), 0); car.wheels.forEach(w => { w.rotation.x = -sArc / 0.33; });
      puffs(pos.clone().add(V(0, 0.2, 0)), 18, t, 35.2, { spread: 2.2, rise: 1.0, size: 1.8, col: '#a8a090', op: 0.35 * (1 - range(t, 36.6, 37.2)), life: 1.4 });
      placeG(MIK, 0.5, 7.0, 0.5); blink(MIK, t); lookAt(MIK, pos, 0.8 * range(t, 35.6, 36.2));
      notice.g.visible = true; notice.g.position.set(4.3, gH(4.3, 12.2), 12.2); notice.g.rotation.set(0, 0.6, 0); notice.sheet.visible = false;
      const tgt = pos.clone().add(V(-0.5, 0.9, -3)).lerp(V(3.0, 1.2, 13.5), range(t, 36.4, 37.4) * 0.5);
      path([[35.2, [-2.0, 5.0, 9.8], tgt.toArray(), 44], [37.4, [-1.6, 4.7, 9.6], tgt.toArray(), 44]], t);
    }],
    // ---- 17. a planning notice on the post ----
    ['notice', 37.4, 40.4, t => {
      look(GREY, { focus: V(3, 0, 11), size: 14 });
      car.g.visible = true; car.g.position.set(4.8, gH(4.8, 17.5) - 0.06, 17.5); car.g.rotation.set(0, Math.atan2(4.8 - 6, 17.5 - 24), 0); car.door.rotation.y = -1.1;
      const NY = 0.6, nx = Math.sin(NY), nz = Math.cos(NY);
      notice.g.visible = true; notice.g.position.set(4.3, gH(4.3, 12.2), 12.2); notice.g.rotation.set(0, NY, 0); notice.sheet.visible = true; ties.visible = t > 38.46;
      const back = easeInOut(range(t, 39.0, 39.7)), dd = 0.62 + 0.55 * back;
      placeG(OFF, 4.3 + nx * dd, 12.2 + nz * dd, Math.PI + NY); blink(OFF, t, 0.2); neutral(OFF);
      OFF.root.updateMatrixWorld(true);
      if (t < 38.9) { pointArm(OFF, 0, V(4.3 + nx * 0.08 - nz * 0.05, gH(4.3, 12.2) + 1.12, 12.2 + nz * 0.08 + nx * 0.05)); lookAt(OFF, V(4.3, 1.1, 12.2), 0.9); }
      else { arm(OFF, 0, -0.9 * back, 0.1); OFF.neck.rotation.x = 0.35 * back; }
      arm(OFF, 1, lerp(-0.3, -1.0, back), 0.12); OFF.hands[1].add(clip); clip.visible = true; clip.position.set(0, -0.08, 0.1); clip.rotation.set(lerp(-1.2, -0.7, back), 0, 0);
      placeG(MIK, 6.6, 14.6, Math.PI + 0.9); blink(MIK, t, 0.6); lookAt(MIK, V(4.6, 1.5, 12.7), 0.85); arm(MIK, 0, -0.85, -0.3); arm(MIK, 1, -0.85, -0.3);
      path([[37.4, [1.6, 1.5, 11.6], [4.6, 1.3, 12.6], 42], [40.4, [1.35, 1.52, 11.45], [4.6, 1.32, 12.6], 42]], t);
    }],
    // ---- 18. a major controversy: thousands of visitors (and one man with a bun) ----
    ['crowd', 40.4, 45.1, t => {
      look(DAY, { focus: V(1, 0, 6), size: 26 }); grazing(t);
      const SPOTS = [[-1.6, 9.6, Math.PI + 0.2], [-0.4, 10.4, Math.PI - 0.1], [1.2, 9.4, Math.PI - 0.3], [2.8, 10.6, Math.PI - 0.4], [-3.2, 11.2, Math.PI + 0.4], [0.6, 12.0, Math.PI], [4.4, 9.0, -Math.PI / 2 - 0.4], [-4.8, 8.6, Math.PI / 2 + 0.5],
        [-2.2, 13.4, Math.PI + 0.1], [2.4, 13.0, Math.PI - 0.2], [5.6, 11.8, Math.PI - 0.6], [-5.8, 12.2, Math.PI + 0.6], [1.0, 7.3, Math.PI], [-0.6, 7.6, 0.4], [7.8, 6.6, -Math.PI / 2], [-8.4, 9.6, Math.PI * 0.75]];
      const phoneOf = { 1: 0, 3: 1, 5: 2, 8: 3, 10: 4, 11: 5 };
      CROWD.forEach((P, i) => { const [x, z, y] = SPOTS[i]; placeG(P, x, z, y); blink(P, t, i * 0.37); P.neck.rotation.y = Math.sin(t * 0.7 + i) * 0.25;
        if (phoneOf[i] !== undefined) { const ph = PHONES[phoneOf[i]]; arm(P, 1, -1.75, 0.05); P.hands[1].add(ph); ph.visible = true; ph.position.set(0, -0.12, 0.06); ph.rotation.set(Math.PI / 2 - 0.1, Math.PI, 0); P.neck.rotation.x = -0.12; const ft = 41 + ((i * 0.73) % 1) * 3.5; ph.userData.flash.visible = t > ft && t < ft + 0.06; }
        if (i === 12 || i === 13) { say(P, Math.max(0, Math.sin(t * 9 + i)) * 0.6); arm(P, 0, -0.5 + Math.sin(t * 2 + i) * 0.2, 0.15); }
      });
      placeG(MIK, 0.2, 6.6, 0.15); blink(MIK, t); talk(MIK, Math.max(0, Math.sin(t * 8)) * 0.5); arm(MIK, 0, -0.6 + Math.sin(t * 2.2) * 0.25, 0.3); arm(MIK, 1, -0.3, 0.2);
      // the bun guy, at the back on the right, taking a selfie with the castle
      placeG(BUN, 12.4, -2.6, -0.9); blink(BUN, t, 1.3); arm(BUN, 0, -2.0, 0.25); const bp = PHONES[6]; BUN.hands[0].add(bp); bp.visible = true; bp.position.set(0, -0.12, 0.06); bp.rotation.set(Math.PI / 2 - 0.2, 0, 0); bp.userData.flash.visible = false; BUN.neck.rotation.x = -0.1; BUN.neck.rotation.y = -0.3;
      arm(BUN, 1, -0.2, 0.85 * Math.max(0, Math.sin(t * 1.6)));
      path([[40.4, [-6, 5.5, 31], [3.5, 1.5, 3], 48], [45.1, [-5.4, 5.2, 29.8], [3.4, 1.5, 3], 48]], t);
    }],
    // ---- 19. dusk: one man wanted to build his very own castle ----
    ['end', 45.1, DURATION, t => {
      look(DUSK, { focus: V(1, 0, 5), size: 22 });
      fire.visible = true; fireLight.intensity = 9 + Math.sin(t * 17) * 1.5 + Math.sin(t * 29) * 1.0; FL.forEach((f, k) => { f.scale.y = 1 + Math.sin(t * 13 + k * 2) * 0.25; f.rotation.z = Math.sin(t * 7 + k) * 0.15; });
      W.winMat.emissiveIntensity = 1.6 * range(t, 45.6, 48.2);
      placeG(NAR, 2.6, 10.3, -0.28); say(NAR, t); blink(NAR, t, 0.5);
      const g = easeOut(range(t, 47.9, 48.5)) * (1 - 0.5 * range(t, 49.6, 50.4));
      arm(NAR, 0, -0.3 * g - 0.02, 0.06 + 0.8 * g); arm(NAR, 1, -0.3 * g - 0.02, 0.06 + 0.8 * g); NAR.neck.rotation.y = -0.35 * easeInOut(range(t, 46.0, 46.6)) * (1 - easeInOut(range(t, 47.0, 47.6)));
      brows(NAR, 0.5 * g, 0);
      placeG(MIK, 2.2, -1.1, -0.9); MIK.neck.rotation.x = 0.2; arm(MIK, 0, -0.6, 0.1); arm(MIK, 1, -0.6, 0.1);
      path([[45.1, [3.7, 1.64, 13.7], [2.6, 1.5, 10.3], 40], [47.4, [5.2, 2.2, 16.6], [1.6, 1.8, 8.4], 42], [49.4, [12.5, 8.2, 33.5], [0, 2.4, 0], 46], [DURATION, [14.8, 10.6, 41.5], [0, 2.8, 0], 46]], t);
    }],
  ];
  // the before/after pair: false = 2019 (empty hillside), true = 2023 (finished castle)
  function transformState(t, after) {
    look(DAY, { focus: V(0, 0, 4), size: 24 }); grazing(t);
    CS.setProgress(after ? 1 : 0); W.heap.visible = after;
    if (!after) { extraSheep.visible = true; extraSheep.position.set(-2.5, gH(-2.5, 1.5), 1.5); extraSheep.rotation.y = 0.8; extraSheep.userData.head.rotation.x = 0.5 + Math.sin(t * 1.4) * 0.2; }
    placeG(MIK, 2.4, 11.0, after ? 0.15 : Math.PI + 0.2); blink(MIK, t);
    if (after) { arm(MIK, 0, -0.1, 0.5); arm(MIK, 1, -0.1, 0.5); } else { arm(MIK, 0, 0.2, 0.55); arm(MIK, 1, 0.2, 0.55); }
    path([[20.35, [15, 12, 30], [0, 1.2, 0], 48], [23.0, [13.8, 11, 27.6], [0, 1.3, 0], 48]], t);
  }

  // ================= RENDER =================
  const applyShot = (sh, t) => {
    CAST.forEach(P => { P.root.visible = false; P.root.scale.set(1, 1, 1); });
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
    else if (!(sh[4] && sh[4](t))) prevCanvas.style.opacity = 0;
    applyShot(sh, t);
    composer.render();
    updateOverlay(t);
  };
  window.DBG = { W, CS, NAR, MIK, BUN, camera, SHOTS, groundH, wallTop };
  window.overlayEvents = overlayEvents;
  window.DURATION = DURATION;
  window.renderFrame(0);
  window.ready = true;
}
init().catch(e => { console.error(e); window.initError = String(e && e.stack || e); });
