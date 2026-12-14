// The Christmas Truce (Western Front, December 1914): vertical low-poly documentary Short.
// Every frame is a pure function of time. Only the narrator's mouth follows the narration; the soldiers' mouths move
// only when they sing, and then they follow the carol's notes (carols.json, shared with the soundtrack).
import { THREE, clamp, lerp, range, ease, easeOut, easeInOut, rng, V, mat, mesh, box, cyl, at, createRenderer } from './engine.js';
import { makeBlocky, rest, arm, talk, blink, brows, walk, run, resetLegs, neutral, groundSnap, crouch, sit, kneel, HIP_H } from './blocky.js';
import { buildWorld, BZ, GZ, TW, FLOOR, DUCK, STEP, PAR_H, PAR_D, GAP_H, GLADS, BLADS, BFRONT, GFRONT, BPAR, GPAR, FS, groundH, terrain,
  makeRifle, makeBall, makeTin, makeCigarBox, makeSausage, makeChoc, makePhoto, makeCap, makeMatch } from './sets.js';
import { initOverlay, updateOverlay, setCaptions, overlayEvents } from './overlay.js';

const FPS = 30, DURATION = 57.0, DISSOLVE = 0.3;
const q = new URLSearchParams(location.search);
const { renderer, scene, camera, composer, camSet } = createRenderer({ ao: q.get('ao') !== '0', fov: 40 });
document.getElementById('stage').prepend(renderer.domElement);
const prevCanvas = document.getElementById('prev'), prevCtx = prevCanvas.getContext('2d');
let AMP = [], CAROL = null;
const amp = t => AMP[Math.min(AMP.length - 1, Math.max(0, Math.round(t * FPS)))] || 0;

async function init() {
  for (const f of ['600 40px "Cormorant Garamond"', 'italic 600 40px "Cormorant Garamond"', 'italic 500 40px "Cormorant Garamond"', '700 40px "Cormorant Garamond"', '600 40px "Cinzel"', '700 40px "Cinzel"']) await document.fonts.load(f);
  await document.fonts.ready;
  AMP = await (await fetch('amp.json')).json();
  CAROL = await (await fetch('carols.json')).json();
  setCaptions(await (await fetch('captions.json')).json());
  initOverlay();

  // ================= LIGHT, SKY, FOG =================
  const hemi = new THREE.HemisphereLight('#ffffff', '#444444', 1); scene.add(hemi);
  const key = new THREE.DirectionalLight('#ffffff', 2); key.castShadow = true;
  key.shadow.mapSize.set(4096, 4096); key.shadow.bias = -0.0003; key.shadow.normalBias = 0.02; key.shadow.radius = 3;
  scene.add(key, key.target);
  const skyMat = new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false,
    uniforms: { top: { value: new THREE.Color('#000') }, mid: { value: new THREE.Color('#000') }, bottom: { value: new THREE.Color('#000') }, sun: { value: V(0, 1, 0) }, sunC: { value: new THREE.Color('#000') }, stars: { value: 0 } },
    vertexShader: 'varying vec3 vp; void main(){ vp = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }',
    fragmentShader: `uniform vec3 top; uniform vec3 mid; uniform vec3 bottom; uniform vec3 sun; uniform vec3 sunC; uniform float stars; varying vec3 vp;
      float h(vec3 p){ return fract(sin(dot(p, vec3(12.9898, 78.233, 45.164))) * 43758.5453); }
      void main(){ float y = vp.y; vec3 c = y > 0.0 ? mix(mid, top, smoothstep(0.0, 0.55, y)) : mix(mid, bottom, smoothstep(0.0, -0.3, y));
        float s = max(0.0, dot(normalize(vp), normalize(sun))); c += sunC * (pow(s, 600.0) * 2.5 + pow(s, 12.0) * 0.35);
        if (stars > 0.0 && y > 0.05) { vec3 q = floor(vp * 420.0); float r = h(q); c += vec3(0.85, 0.9, 1.0) * stars * step(0.9965, r) * (0.5 + 0.5 * h(q + 1.7)) * smoothstep(0.05, 0.3, y); }
        gl_FragColor = vec4(c, 1.0); }` });
  const sky = new THREE.Mesh(new THREE.SphereGeometry(3000, 32, 16), skyMat); sky.renderOrder = -10; sky.frustumCulled = false; sky.userData.noAO = true; scene.add(sky);
  const env = ({ top = '#000', mid = '#000', bottom = '#000', fog = null, hemiC = ['#ffffff', '#444444', 0.5], keyC = ['#ffffff', 2], dir = V(0.4, 1, 0.3), focus = V(0, 0, 0), size = 10, exposure = 1, ao = true, near = 0.03, far = 3000, sunC = '#000', stars = 0 }) => {
    camera.near = near; camera.far = far; camera.updateProjectionMatrix(); sky.scale.setScalar((far * 0.8) / 3000);
    skyMat.uniforms.top.value.set(top); skyMat.uniforms.mid.value.set(mid); skyMat.uniforms.bottom.value.set(bottom); skyMat.uniforms.sun.value.copy(dir).normalize(); skyMat.uniforms.sunC.value.set(sunC); skyMat.uniforms.stars.value = stars;
    if (fog) { if (!scene.fog) scene.fog = new THREE.Fog('#000', 1, 2); scene.fog.color.set(fog[0]); scene.fog.near = fog[1]; scene.fog.far = fog[2]; } else scene.fog = null;
    hemi.color.set(hemiC[0]); hemi.groundColor.set(hemiC[1]); hemi.intensity = hemiC[2];
    key.color.set(keyC[0]); key.intensity = keyC[1]; key.visible = keyC[1] > 0;
    key.target.position.copy(focus); key.position.copy(focus).addScaledVector(dir.clone().normalize(), 300);
    const c = key.shadow.camera; c.left = -size; c.right = size; c.top = size; c.bottom = -size; c.near = 1; c.far = 700; c.updateProjectionMatrix();
    renderer.toneMappingExposure = exposure;
    if (composer.aoPass) composer.aoPass.enabled = ao;
  };
  const EVE = { top: '#141c34', mid: '#46587e', bottom: '#2a3040', fog: ['#4a5a7c', 22, 240], hemiC: ['#9fb2d6', '#363846', 0.8], keyC: ['#b0c2e6', 0.85], dir: V(-0.35, 0.55, -0.75), exposure: 1.18, stars: 0.4 };
  const GREY = { top: '#8590a0', mid: '#c4c8cc', bottom: '#7a7a74', fog: ['#b8bec4', 35, 380], hemiC: ['#e4e8ee', '#5a5650', 1.15], keyC: ['#eef0f4', 1.25], dir: V(0.3, 0.9, 0.25), exposure: 1.0 };
  const NIGHT = { top: '#060a16', mid: '#16203a', bottom: '#0e121a', fog: ['#182032', 18, 150], hemiC: ['#5a6e9e', '#18181f', 0.45], keyC: ['#9ab0e0', 0.75], dir: V(0.45, 0.75, -0.45), exposure: 1.3, stars: 1 };
  const FROST = { top: '#7a9cc6', mid: '#f0d8c4', bottom: '#9a9a96', fog: ['#e6dcd4', 16, 200], hemiC: ['#eef0f6', '#6a6458', 1.0], keyC: ['#ffd6ae', 2.2], dir: V(0.65, 0.3, -0.45), sunC: '#ffd0a0', exposure: 1.05 };
  const NOON = { top: '#6890c6', mid: '#dfe4ea', bottom: '#9a9a96', fog: ['#dfe4ea', 45, 360], hemiC: ['#f0f4fa', '#6a6458', 1.05], keyC: ['#fff2e0', 2.4], dir: V(-0.45, 0.5, 0.6), sunC: '#fff0d8', exposure: 1.03 };
  const DAWN = { top: '#56606f', mid: '#a6a8ae', bottom: '#686866', fog: ['#9a9ea4', 16, 160], hemiC: ['#c8ccd4', '#4a4a48', 1.05], keyC: ['#d8dce4', 0.7], dir: V(0.2, 0.7, 0.4), exposure: 1.02 };
  const DUSK = { top: '#1a2646', mid: '#6a6c8e', bottom: '#3a3a48', fog: ['#5c6282', 28, 330], hemiC: ['#a8b8d8', '#3a3a48', 0.85], keyC: ['#c4cceb', 0.9], dir: V(-0.5, 0.35, -0.6), sunC: '#d8a890', exposure: 1.12, stars: 0.25 };
  const look = (L, o) => env({ ...L, ...o });

  // ================= WORLD =================
  const W = buildWorld(scene), G = W.G;
  const softTex = (hard = 0) => { const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d'); const gr = g.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(hard, 'rgba(255,255,255,0.9)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c); };
  const soft = softTex(0.05), dot = softTex(0.45);
  const sprite = (c, op = 1, add = false) => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: soft, color: c, transparent: true, depthWrite: false, opacity: op, fog: !add })); if (add) s.material.blending = THREE.AdditiveBlending; s.userData.noAO = true; scene.add(s); return s; };
  // snow: points around the camera, fixed in the world as they fall
  const SNOW_N = 2400, SR = rng(77), snowSeed = Array.from({ length: SNOW_N }, () => [SR(), SR(), SR(), SR()]);
  const snowGeo = new THREE.BufferGeometry(); snowGeo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(SNOW_N * 3), 3));
  const snowMat = new THREE.PointsMaterial({ map: dot, size: 0.035, sizeAttenuation: true, transparent: true, depthWrite: false, color: '#ffffff', opacity: 0.9 });
  const SNOW = new THREE.Points(snowGeo, snowMat); SNOW.frustumCulled = false; SNOW.userData.noAO = true; scene.add(SNOW);
  const mod = (a, n) => ((a % n) + n) % n;
  const snow = (t, k = 1, B = 12, size = 0.035) => { SNOW.visible = k > 0; if (!k) return; snowMat.opacity = 0.9 * k; snowMat.size = size; const c = camera.position, pos = snowGeo.attributes.position;
    for (let i = 0; i < SNOW_N; i++) { const [a, b, cc, d] = snowSeed[i];
      const x = a * 400 + Math.sin(t * 0.7 + d * 30) * 0.25 + t * 0.25, y = b * 400 - t * (0.55 + 0.4 * d), z = cc * 400 + Math.cos(t * 0.5 + d * 20) * 0.25;
      let px = c.x + mod(x - c.x, 2 * B) - B, py = c.y + mod(y - c.y, 1.4 * B) - 0.7 * B, pz = c.z + mod(z - c.z, 2 * B) - B;
      if (Math.hypot(px - c.x, py - c.y, pz - c.z) < 0.9) py += 1.8 * B;   // none right in front of the lens
      pos.setXYZ(i, px, py, pz); }
    pos.needsUpdate = true; };
  const SMOKE = Array.from({ length: 60 }, () => sprite('#6a6a66', 0.5));
  const smokeCol = (t, list) => { let i = 0; for (const [x, z, h, sc, col] of list) for (let k = 0; k < 6 && i < SMOKE.length; k++, i++) { const s = SMOKE[i], u = mod(t * 0.08 + k / 6 + x * 0.013, 1);
    s.visible = true; s.material.color.set(col || '#6a6a66'); s.position.set(x + Math.sin(u * 4 + x) * sc * 0.3 + u * sc * 1.2, terrain(x, z) + u * h, z); const w = sc * (0.5 + 1.4 * u); s.scale.set(w, w, 1); s.material.opacity = 0.55 * Math.sin(Math.PI * u) * (1 - u * 0.3); } };
  const MIST = Array.from({ length: 24 }, () => sprite('#f4eee6', 0.35));
  const mist = (t, c, op = 0.3, col = '#f2ece6') => MIST.forEach((s, i) => { const r1 = (i * 0.618) % 1, r2 = (i * 0.414) % 1; s.visible = true; s.material.color.set(col);
    s.position.set(c.x + (r1 - 0.5) * 40 + Math.sin(t * 0.1 + i) * 1.5, 0.6 + r2 * 0.8, c.z + (r2 - 0.5) * 30); s.scale.set(9, 2.6, 1); s.material.opacity = op * clamp((s.position.distanceTo(camera.position) - 3) / 6); });   // fade out near the camera, so no sheet of mist pops on or off as we pass it
  // candle glows (one per candle on every tree), flare, distant gun flashes, breath puffs
  const TREES = [W.crateTree, ...W.parTrees, W.leftTree];
  const GLOW = []; TREES.forEach(tr => tr.userData.candles.forEach(c => { const s = sprite('#ffb85a', 0.9, true); s.scale.set(0.16, 0.16, 1); s.visible = false; c.glow = s; GLOW.push(s); }));
  const LIGHTS = Array.from({ length: 5 }, () => { const l = new THREE.PointLight('#ffb466', 0, 6, 1.6); scene.add(l); return l; });
  const FLARE = sprite('#fff4d8', 1, true), FLAREH = sprite('#ffe8b0', 0.5, true);
  const GUNF = Array.from({ length: 6 }, () => sprite('#ffcf8a', 1, true));
  const PUFF = Array.from({ length: 10 }, () => sprite('#f6f8fa', 0.4));

  // ================= CAST =================
  // composite characters, not portraits of real people; British in 1914 khaki with soft-topped service caps, Germans in
  // field grey with cloth-covered spiked helmets or round field caps (no steel helmets yet: those came in 1915-16)
  const NAR = makeBlocky({ skin: '#f1caa6', hair: 'curly', hairColor: '#6b4124', browColor: '#4a2c18', shirt: '#231b17', sleeves: 'short', pants: '#2c3650', shoes: '#f0f0f0', seed: 11 });
  const BUN = makeBlocky({ seed: 33, skin: '#CF956F', hair: 'bun', hairColor: '#1D1712', browColor: '#1D1712', mustache: 'thin', soulPatch: true, chains: '#cfd3d8', shirt: '#151517', sleeves: 'short', pants: '#34466A', shoes: '#ECECEC' });
  const SK = ['#ecc4a0', '#e0b48e', '#f2cfae', '#d8aa84', '#e8bc96', '#f0c8a6'];
  const brit = (seed, o = {}) => makeBlocky({ seed, skin: SK[seed % 6], hair: 'short', hairColor: ['#3a2a1e', '#6a4a2a', '#2a2018', '#8a6a3a'][seed % 4], shirt: '#7d6b47', tunic: true, sleeves: 'long', pants: '#7a6844', shoes: '#3e2a1c',
    puttees: '#6a5a3c', hat: 'sdcap', hatColor: '#7a6844', bandColor: '#6e5e3e', visor: '#3a2618', belt: '#9a8a62', buckle: '#b8963c', buttons: '#b8963c', pouches: '#8a7a54', mustache: seed % 3 === 0, ...o });
  const germ = (seed, o = {}) => makeBlocky({ seed, skin: SK[(seed + 2) % 6], hair: 'short', hairColor: ['#5a3a22', '#2a2018', '#a07a4a', '#3a2a1e'][seed % 4], shirt: '#76786a', tunic: true, sleeves: 'long', pants: '#5c5e54', shoes: '#1c1814',
    puttees: '#1c1814', hat: seed % 2 ? 'pickel' : 'mutze', hatColor: seed % 2 ? '#8a8a74' : '#6e7062', bandColor: '#9a2a24', visor: '#1c1814', belt: '#1c1814', buckle: '#9a9a90', buttons: '#9a9a90', pouches: '#1c1814', mustache: seed % 2 === 0, ...o });
  const BS = brit(101, { mustache: true, hairColor: '#6a4a2a' });        // the British sentry who hears the carols and walks out
  const GS = germ(200, { mustache: false, hairColor: '#a07a4a' });      // the German who lights the tree, sings first and walks out
  const BR = [102, 103, 104, 105, 106, 107, 108, 109].map(s => brit(s));
  const GE = [201, 202, 203, 204, 205, 206, 207, 208].map(s => germ(s));
  const CAST = []; const add = P => { scene.add(P.root); CAST.push(P); P.root.visible = false; return P; };
  [NAR, BUN, BS, GS, ...BR, ...GE].forEach(add);
  // props
  const RIFLES = [...Array.from({ length: 8 }, () => makeRifle('smle')), ...Array.from({ length: 8 }, () => makeRifle('g98'))]; RIFLES.forEach(r => scene.add(r));
  const BALL = makeBall(), TIN = makeTin(), CIGAR = makeCigarBox(), SAUS = makeSausage(), CHOC = makeChoc(), PHOTO = makePhoto(), MATCH = makeMatch(), MATCH2 = makeMatch();
  const CAPS = [makeCap('#7a6844'), makeCap('#7a6844'), makeCap('#6e7062', true), makeCap('#6e7062', true)];
  const MUG = at(mesh(cyl(0.04, 0.035, 0.09, 8), mat('#5a5a52', { rough: 0.5, metal: 0.5, flat: false })), 0, 0, 0);
  const PROPS = [BALL, TIN, CIGAR, SAUS, CHOC, PHOTO, MATCH, MATCH2, ...CAPS, MUG]; PROPS.forEach(p => scene.add(p));

  // ================= HELPERS =================
  // snapshot every joint of a character, and blend the current pose towards a snapshot (for smooth hand-offs between pose rules)
  const grab = P => { const o = []; P.root.traverse(nd => o.push([nd, nd.position.clone(), nd.rotation.clone()])); return o; };
  const blendTo = (g, k) => g.forEach(([nd, p, r]) => { nd.position.lerp(p, k); nd.rotation.set(lerp(nd.rotation.x, r.x, k), lerp(nd.rotation.y, r.y, k), lerp(nd.rotation.z, r.z, k)); });
  const place = (P, pos, yaw = 0) => { P.root.visible = true; P.root.position.copy(pos); P.root.rotation.order = 'XYZ'; P.root.rotation.set(0, yaw, 0); rest(P); resetLegs(P); P.body.position.z = 0; P.body.rotation.set(0, 0, 0); };
  const faceYaw = (from, to) => Math.atan2(to.x - from.x, to.z - from.z);
  const pointArm = (P, i, target) => { P.root.updateMatrixWorld(true); const sh = P.arms[i].sh, local = P.body.worldToLocal(target.clone()).sub(sh.position), d = local.length(); local.normalize(); sh.rotation.set(Math.atan2(-local.z, -local.y), 0, Math.asin(clamp(local.x, -1, 1))); return d; };
  const lookAt = (P, target, k = 1) => { P.root.updateMatrixWorld(true); const l = P.body.worldToLocal(target.clone()); const hp = P.neck.position; P.neck.rotation.y = clamp(Math.atan2(l.x - hp.x, l.z - hp.z), -1.1, 1.1) * k; P.neck.rotation.x = clamp(-Math.atan2(l.y - hp.y - 0.25, Math.hypot(l.x - hp.x, l.z - hp.z)), -0.6, 0.6) * k; };
  const say = (P, t) => talk(P, amp(t));       // the narrator only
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
  const keys = (K, t, f = easeInOut) => { let i = 0; while (i < K.length - 2 && t >= K[i + 1][0]) i++; if (t <= K[0][0]) return K[0].slice(1); if (t >= K[K.length - 1][0]) return K[K.length - 1].slice(1);
    const u = f(clamp((t - K[i][0]) / (K[i + 1][0] - K[i][0]))); return K[i].slice(1).map((v, j) => lerp(v, K[i + 1][j + 1], u)); };
  const G0 = (x, z) => V(x, groundH(x, z), z);
  const onLine = (S, B, d, L, far) => { const w = B.clone().sub(S), b = d.dot(w), c = w.lengthSq() - L * L, disc = b * b - c; if (disc < 0) return B.clone().addScaledVector(d, -b); return B.clone().addScaledVector(d, -b + (far ? 1 : -1) * Math.sqrt(disc)); };
  const armTip = (P, i, p) => { const S = shoulder(P, i); return S.clone().add(p.clone().sub(S).setLength(0.56)); };
  const reach = (P, tR, tL, maxLean = 1.0) => { const d = a => { P.body.rotation.x = a; return Math.max(tR ? shoulder(P, 0).distanceTo(tR) : 0, tL ? shoulder(P, 1).distanceTo(tL) : 0); };
    if (d(0) <= 0.56) P.body.rotation.x = 0; else if (d(maxLean) > 0.56) P.body.rotation.x = maxLean; else { let lo = 0, hi = maxLean; for (let k = 0; k < 20; k++) { const m = (lo + hi) / 2; if (d(m) > 0.56) lo = m; else hi = m; } P.body.rotation.x = hi; }
    P.root.updateMatrixWorld(true); if (tR) pointArm(P, 0, tR); if (tL) pointArm(P, 1, tL); };
  // an object held in a hand: just in front of the palm, along the arm
  const holdAt = (P, i, obj, off = 0.06) => { P.root.updateMatrixWorld(true); const sh = P.arms[i].sh; const p = sh.localToWorld(V(0, -0.56 - off, 0.02)); obj.visible = true; release(obj); obj.position.copy(p); const qq = new THREE.Quaternion(); sh.getWorldQuaternion(qq); obj.quaternion.copy(qq); return p; };
  // rifles leaning on a wall or held at the side
  let rifleI = 0; const nextRifle = kind => { let r; do { r = RIFLES[rifleI++ % RIFLES.length]; } while ((kind === 'g98') !== (RIFLES.indexOf(r) >= 8)); r.visible = true; release(r); return r; };
  const leanRifle = (kind, base, top) => { const r = nextRifle(kind); r.position.copy(base); r.quaternion.setFromUnitVectors(V(0, 1, 0), top.clone().sub(base).normalize()); return r; };
  const sling = (P, kind) => { const r = nextRifle(kind); P.body.add(r); r.position.set(0.3, -0.02, -0.2); r.rotation.set(0, 0, 0.5); return r; };
  function bumpT(t, c, w) { return Math.max(0, Math.min(1, (1 - Math.abs(t - c) / w) * 1.6)); }

  // ---- legs: two-bone IK in the leg's own plane (the foot is placed straight ahead of / below its hip) ----
  const L1 = 0.31, L2 = 0.43;
  const legIK = (P, i, F) => { P.root.updateMatrixWorld(true); const l = P.legs[i]; const f = P.root.worldToLocal(F.clone());
    const dy = f.y - l.hip.position.y, dz = f.z - l.hip.position.z; let d = Math.hypot(dy, dz); d = clamp(d, 0.2, L1 + L2 - 0.0005);
    const cb = clamp((d * d - L1 * L1 - L2 * L2) / (2 * L1 * L2), -1, 1), beta = Math.acos(cb);
    const alpha = Math.atan2(-dz, -dy), gam = Math.asin(clamp(L2 * Math.sin(beta) / d, -1, 1));
    l.hip.rotation.set(alpha - gam, 0, 0); l.knee.rotation.set(beta, 0, 0); };
  // ---- singing: the mouth opens on each syllable of the carol (never on the narration) ----
  const sing = (P, part, t, k = 1, from = -1) => { const N = CAROL[part]; let op = 0, nar = 1;
    for (const n of N) { if (n.t0 < from) continue; if (t >= n.t0 - 0.04 && t < n.t1) { const att = clamp((t - n.t0 + 0.04) / 0.09), rel = n.first ? 1 : 1; const end = N.find(m => m.t0 > n.t0 && m.first); const sylEnd = end ? end.t0 : n.t1;
        op = n.open * att * (1 - clamp((t - (sylEnd - 0.07)) / 0.07)); nar = n.v === 'o' || n.v === 'u' ? 0.62 : n.v === 'i' ? 1.15 : 1; break; } }
    op *= k; const open = op > 0.05; P.smile.visible = !open; P.open.visible = open; P.open.scale.set((1 - op * 0.15) * nar, 0.35 + op * 1.2, 1); if (open) brows(P, 0.4 * op, 0); };
  const laugh = (P, t, k = 1, ph = 0) => { if (k <= 0) return; P.smile.visible = true; P.open.visible = false; P.smile.scale.set(1 + 0.2 * k, 0.75 + 0.3 * k, 0.6); for (const e of P.eyes) e.scale.y = Math.min(e.scale.y, 1 - 0.55 * k);
    P.body.position.y += 0.012 * k * Math.abs(Math.sin(t * 13 + ph)); P.neck.rotation.x -= 0.12 * k; brows(P, 0.5 * k, 0); };
  // walking along a straight line with the feet planted (phase from the distance travelled)
  const STRIDE = k => 2 * HIP_H * Math.sin(0.48 * k);   // distance per half cycle
  const walkLine = (P, a, b, t, t0, t1, k = 0.85, yaw = null) => { const u = range(t, t0, t1), p = a.clone().lerp(b, u); p.y = groundH(p.x, p.z);
    place(P, p, yaw ?? faceYaw(a, b)); const d = a.distanceTo(b) * u; if (u > 0 && u < 1) walk(P, (d / STRIDE(k)) * Math.PI, k); return p; };
  // ---- climbing out over the parapet by the ladder ----
  // side 'G' faces +z, 'B' faces -z. w = distance from the front wall into the trench (negative = out over the parapet).
  const CLIMB_HIP = [[0, 0.5, STEP + HIP_H], [0.3, 0.5, STEP + HIP_H], [0.62, 0.44, -0.6 + 0.72], [0.95, 0.38, -0.3 + 0.72], [1.25, 0.3, 0.0 + 0.71], [1.58, -0.2, 0.9], [1.9, -0.5, GAP_H + 0.015 + HIP_H]];
  const climbPose = (P, side, li, u) => {
    const face = side === 'G' ? 1 : -1, wall = side === 'G' ? GFRONT : BFRONT, lad = (side === 'G' ? W.gLadders : W.bLadders)[li], lx = lad.base.x;
    const Z = w => wall - face * w;
    const rung = k => { const p = lad.base.clone().addScaledVector(lad.dir, 0.3 * k); return [face * (wall - p.z) + 0.06, p.y + 0.022]; };   // [w, y] where a sole rests on rung k
    const STEPP = [0.5, STEP], TOP0 = [-0.35, GAP_H + 0.015], TOP1 = [-0.62, GAP_H + 0.015];
    const footK = [[[0, STEPP], [0.3, rung(1)], [0.75, rung(1)], [0.95, rung(3)], [1.3, rung(3)], [1.55, TOP0]], [[0.45, STEPP], [0.62, rung(2)], [1.05, rung(2)], [1.22, rung(4)], [1.6, rung(4)], [1.85, TOP1]]];
    const foot = K => { let i = 0; while (i < K.length - 1 && u >= K[i + 1][0]) i++; if (i >= K.length - 1 || u <= K[0][0]) return K[Math.min(i, K.length - 1)][1].slice();
      const [ta, A] = K[i], [tb, B] = K[i + 1]; if (A[0] === B[0] && A[1] === B[1]) return A.slice(); const k = easeInOut(clamp((u - ta) / (tb - ta))), s = Math.sin(Math.PI * k);
      return [lerp(A[0], B[0], k) + 0.14 * s, lerp(A[1], B[1], k) + 0.12 * s]; };
    const [hw, hy] = keys(CLIMB_HIP, u);
    place(P, V(lx, hy - HIP_H, Z(hw)), side === 'G' ? 0 : Math.PI);
    P.body.rotation.x = 0.25 * (1 - range(u, 1.3, 1.9));
    footK.forEach((K, i) => { const [fw, fy] = foot(K); legIK(P, i, V(lx + (i ? 0.14 : -0.14) * face, fy, Z(fw))); });
    // hands slide up the outer sides of the rails while they can reach, then swing free for balance
    const grip = 1 - range(u, 0.9, 1.15);
    P.arms.forEach((a, i) => { const s = i ? 1 : -1; const rb = lad.base.clone().add(V(s * face * 0.3, 0, 0)); const S = shoulder(P, i);
      // the grip never goes past the top of the rails, and never above the shoulder (no hands floating by the head)
      let hp = onLine(S, rb, lad.dir, 0.56, true); const sFar = hp.clone().sub(rb).dot(lad.dir), sCap = Math.min(1.42, (S.y + 0.02 - rb.y) / lad.dir.y);
      if (sFar > sCap) hp = rb.clone().addScaledVector(lad.dir, Math.max(0, sCap));
      const g = Math.min(grip, 1 - range(S.distanceTo(hp), 0.6, 0.78));
      if (g > 0) { pointArm(P, i, hp); const r0 = a.sh.rotation.clone(); a.sh.rotation.set(lerp(-0.45, r0.x, g), 0, lerp(0.35 * a.s, r0.z, g)); }
      else arm(P, i, -0.45 + 0.25 * range(u, 1.6, 2.1), 0.35 - 0.25 * range(u, 1.6, 2.1)); });
    P.neck.rotation.x = -0.25 * (1 - range(u, 1.2, 1.8));
    return V(lx, hy - HIP_H, Z(hw));
  };
  // hold a tool (a match) so that its tip reaches a point: aim the arm, see where the tip lands, correct, repeat
  const aimTool = (P, i, obj, target, maxLean = 0.9, iters = 4) => { const aim = target.clone(), tip = obj.userData.flame;
    for (let k = 0; k < iters; k++) { reach(P, i === 0 ? aim : null, i === 1 ? aim : null, maxLean); holdAt(P, i, obj, 0.0); obj.updateMatrixWorld(true); aim.add(target.clone().sub(tip.getWorldPosition(V(0, 0, 0)))); } };
  const lantern = t => { W.gLanternGlass.material.emissiveIntensity = 1.4; LIGHTS[3].position.copy(W.gLantern.position).add(V(0, -0.05, 0.25)); LIGHTS[3].intensity = 0.7 * (1 + 0.04 * Math.sin(t * 13)); LIGHTS[3].distance = 4; LIGHTS[3].color.set('#ffc070'); };
  const CLIMB_T = 1.9;
  // after the climb: walk off the parapet into no man's land (the step down from the gap is spread over the stride)
  const walkOut = (P, side, li, t, t0, dist, k = 0.8) => { const face = side === 'G' ? 1 : -1, wall = side === 'G' ? GFRONT : BFRONT, lx = (side === 'G' ? GLADS : BLADS)[li];
    const w0 = -0.5, d = Math.max(0, (t - t0) * 1.05), w = w0 - Math.min(dist, d), z = wall - face * w;
    const y = w > -PAR_D + 0.05 ? GAP_H + 0.015 : lerp(GAP_H + 0.015, terrain(lx, z), range(-w, PAR_D - 0.05, PAR_D + 0.45));
    place(P, V(lx, y, z), side === 'G' ? 0 : Math.PI); if (d > 0 && d < dist) walk(P, (d / STRIDE(k)) * Math.PI, k); return P.root.position.clone(); };
  // trench life poses
  const warmHands = (P, coal) => { const S = [shoulder(P, 0), shoulder(P, 1)]; [0, 1].forEach(i => pointArm(P, i, armTip(P, i, coal.clone().add(V(0, 0.32, 0)).add(V((i ? 0.09 : -0.09), 0, 0).applyAxisAngle(V(0, 1, 0), P.root.rotation.y))))); };
  const hunch = (P, t, k = 1, ph = 0) => { P.body.rotation.x += 0.1 * k; P.neck.rotation.x += 0.15 * k; arm(P, 0, -0.15 * k, 0.02); arm(P, 1, -0.15 * k, 0.02); P.body.rotation.z = 0.012 * k * Math.sin(t * 37 + ph); };
  const stamp = (P, t, ph = 0) => { const s = Math.sin(t * 7 + ph); P.legs.forEach((l, i) => { const b = Math.max(0, i ? s : -s); l.hip.rotation.x = -0.35 * b; l.knee.rotation.x = 0.7 * b; }); P.body.position.y = HIP_H + 0.01 * Math.abs(s); };
  const blowHands = (P, t, k = 1) => { P.root.updateMatrixWorld(true); const m = P.head.localToWorld(V(0, 0.13, 0.2)), f = V(Math.sin(P.root.rotation.y), 0, Math.cos(P.root.rotation.y)), r = V(f.z, 0, -f.x);
    [0, 1].forEach(i => { const tg = m.clone().addScaledVector(f, 0.24).addScaledVector(r, (i ? -1 : 1) * 0.1).add(V(0, -0.04, 0)); pointArm(P, i, armTip(P, i, tg)); const a = P.arms[i].sh.rotation; a.x *= k; a.z = lerp(0.06 * P.arms[i].s, a.z, k); }); return m.addScaledVector(f, 0.12); };
  const puffAt = (s, p, t, t0, i = 0) => { const u = mod(t - t0, 2.2) / 2.2; s.visible = u < 0.5; if (!s.visible) return; s.position.copy(p).add(V(0, 0.05 * u, 0)); const w = 0.08 + 0.35 * u; s.scale.set(w, w, 1); s.material.opacity = 0.35 * Math.sin(Math.PI * u / 0.5); };

  // candles: light trees (all candles, or k in 0..1 = how many, in order), with flicker and glow
  const lightTree = (tr, k, t, glowScale = 1) => { const cs = tr.userData.candles; tr.updateMatrixWorld(true);
    cs.forEach((c, i) => { const on = k >= (i + 1) / cs.length - 1e-6; c.flame.visible = on; c.glow.visible = on; if (!on) return; const fl = 1 + 0.18 * Math.sin(t * 23 + i * 3.1) + 0.1 * Math.sin(t * 37 + i);
      c.flame.scale.set(1, fl, 1); const p = tr.localToWorld(c.p.clone().add(V(0, 0.02, 0))); c.glow.position.copy(p); const g = 0.035 * glowScale * (0.9 + 0.1 * fl) * Math.pow(p.distanceTo(camera.position), 0.7); c.glow.scale.set(g, g, 1); }); };
  const treeLight = (l, tr, k, t, I = 1.6) => { tr.updateMatrixWorld(true); const c = tr.localToWorld(V(0, tr.userData.top * 0.6, 0)); l.position.copy(c).addScaledVector(camera.position.clone().sub(c).setY(0).normalize(), 0.4); l.intensity = I * k * (1 + 0.06 * Math.sin(t * 19) + 0.04 * Math.sin(t * 31)); };
  const flare = (t, t0, x, z, h = 26) => { const u = t - t0; if (u < 0 || u > 4) return; const y = h * Math.sin(Math.min(1, u / 1.4) * Math.PI / 2) - Math.max(0, u - 1.4) * 1.2; FLARE.visible = FLAREH.visible = true;
    FLARE.position.set(x + u * 1.5, y, z); FLAREH.position.copy(FLARE.position); const b = u < 1.3 ? 0.4 : 1 * (1 - range(u, 3.3, 4)); FLARE.scale.set(1.2 * b + 0.3, 1.2 * b + 0.3, 1); FLAREH.scale.set(14 * b, 14 * b, 1); FLAREH.material.opacity = 0.35 * b; FLARE.material.opacity = 0.4 + 0.6 * b; return b; };
  const gunFlashes = (t, list) => list.forEach(([tt, x, z], i) => { const s = GUNF[i % GUNF.length], u = t - tt; if (u < 0 || u > 0.35) return; s.visible = true; s.position.set(x, 3 + i % 3, z); const k = 1 - u / 0.35; s.scale.set(40 * k, 20 * k, 1); s.material.opacity = 0.8 * k; });

  // ---- football: the ball's path is a list of segments; feet meet it at every touch ----
  const BALL_R = 0.11;
  const ballPath = (segs, t) => { // segs: [t0, t1, A, B, kind ('roll' | 'air' | 'rest'), height]
    let dist = 0, p = segs[0][2].clone(), dir = V(0, 0, 1);
    for (const [t0, t1, A, B, kind, h] of segs) { const L = A.distanceTo(B); if (t < t0) break; const u0 = clamp((t - t0) / (t1 - t0)); const u = kind === 'roll' ? 1 - (1 - u0) * (1 - u0) * 0.65 - 0.35 * (1 - u0) * 0 : u0;
      const uu = kind === 'roll' ? (1 - Math.pow(1 - u0, 1.7)) : u0; p = A.clone().lerp(B, uu); if (kind === 'air') p.y += 4 * h * uu * (1 - uu); if (L > 0) dir = B.clone().sub(A).normalize(); dist += L * uu; }
    BALL.visible = true; BALL.position.set(p.x, groundH(p.x, p.z) + BALL_R + Math.max(0, p.y), p.z); const axis = V(dir.z, 0, -dir.x); BALL.quaternion.setFromAxisAngle(axis.lengthSq() ? axis.normalize() : V(1, 0, 0), dist / BALL_R); return BALL.position.clone(); };
  // the kicking leg swings back, then through the ball at tk (the foot is lowest, straight under the hip, at contact)
  const kickLeg = (P, i, t, tk) => { const u = t - tk, l = P.legs[i]; let a = 0, kn = 0;
    if (u > -0.35 && u <= -0.12) { const k = easeInOut((u + 0.35) / 0.23); a = 0.75 * k; kn = 1.0 * k; }
    else if (u > -0.12 && u <= 0) { const k = (u + 0.12) / 0.12; a = 0.75 * (1 - k * k); kn = 1.0 * (1 - k); }
    else if (u > 0 && u <= 0.2) { const k = easeOut(u / 0.2); a = -0.9 * k; }
    else if (u > 0.2 && u < 0.55) a = -0.9 * (1 - easeInOut((u - 0.2) / 0.35));
    l.hip.rotation.x = a; l.knee.rotation.x = kn; P.arms[i ? 0 : 1].sh.rotation.x = -a * 0.6; P.arms[i].sh.rotation.z = (0.06 + 0.3 * Math.min(1, Math.abs(a))) * P.arms[i].s; P.body.rotation.x = 0.12 * Math.max(0, -a); };
  const footFront = (P, i) => { P.root.updateMatrixWorld(true); return P.legs[i].knee.localToWorld(V(0, -0.33, 0.2)); };

  // ================= SHOTS =================
  const nar0 = G0(0.55, -7.4);
  const parTree = i => W.parTrees[i];
  const hideAll = () => {
    [...SMOKE, ...MIST, ...GLOW, FLARE, FLAREH, ...GUNF, ...PUFF].forEach(s => s.visible = false); LIGHTS.forEach(l => l.intensity = 0);
    for (const o of [...RIFLES, ...PROPS]) { release(o); o.visible = false; }
    TREES.forEach(tr => tr.userData.candles.forEach(c => { c.flame.visible = false; })); W.leftTree.visible = false; W.crateTree.visible = true; W.parTrees.forEach(p => p.visible = true);
    W.braziers.forEach(b => b.userData.coal.material.emissiveIntensity = 1.6); W.gLanternGlass.material.emissiveIntensity = 0; SNOW.visible = false;
  };
  // British trench furniture: rifles leaning on the back wall
  const britRifles = () => { for (const x of [-7.4, -7.1, -0.6, -0.35, 7.6]) leanRifle('smle', V(x, DUCK, BZ + TW - 0.32), V(x + 0.05, DUCK + 1.1, BZ + TW - 0.02)); };
  const germRifles = () => { for (const x of [-6.8, -6.5, 2.2, 2.45, 6.3]) leanRifle('g98', V(x, DUCK, GZ - TW + 0.32), V(x + 0.05, DUCK + 1.1, GZ - TW + 0.02)); };

  const SHOTS = [
    // ---- 1. the hook: the narrator in no man's land on Christmas Eve; candles light up on the German parapet behind him ----
    ['hook', 0, 5.55, t => {
      path([[0, [0.15, 1.7, -1.0], [0.15, 1.85, -8.6], 40], [5.55, [0.15, 1.68, -1.45], [0.15, 1.82, -8.6], 40]], t);
      look(EVE, { focus: V(0, 0, -9), size: 14, dir: V(0.3, 0.5, 0.8) }); snow(t, 0.8);
      place(NAR, G0(0.15, -5.0), 0); say(NAR, t); blink(NAR, t, 0.4); lookAt(NAR, camera.position, 0.85);
      // arms open on "celebrating Christmas", then a hand out back towards the German line on "the enemy"
      const open = bumpT(t, 3.5, 0.9), back = ease(range(t, 4.1, 4.45)) * (1 - ease(range(t, 5.15, 5.5)));
      arm(NAR, 1, -0.35 * open - 0.05, 0.06 + 0.6 * open);
      arm(NAR, 0, lerp(-0.35 * open - 0.05, 0.55, back), lerp(0.06 + 0.6 * open, 1.15, back));
      NAR.neck.rotation.y -= 0.35 * back;
      // the candles on the nearest parapet trees come on one by one
      lightTree(parTree(0), range(t, 2.95, 3.7), t); lightTree(parTree(1), range(t, 3.25, 4.0), t);
      for (let i = 2; i < 12; i++) lightTree(parTree(i), range(t, 3.4 + i * 0.08, 3.9 + i * 0.08), t);
      treeLight(LIGHTS[0], parTree(0), range(t, 2.95, 3.7), t, 1.2); treeLight(LIGHTS[1], parTree(1), range(t, 3.25, 4.0), t, 1.2);
      // a German on the fire-step rises from a crouch on "enemy" and waves
      const up = ease(range(t, 4.3, 4.75)); place(GE[0], V(-1.35, STEP, GFRONT - 0.42), 0.15); kneel(GE[0], 1 - up); GE[0].body.rotation.x = 0.5 * (1 - up);
      const wv = range(t, 4.75, 5.55); if (wv > 0) { const k = ease(Math.min(1, wv * 3)); arm(GE[0], 0, -0.2, 0.06 + 2.4 * k + 0.25 * Math.sin((t - 4.75) * 10) * k); }
      blink(GE[0], t, 1.1); lookAt(GE[0], NAR.root.position.clone().add(V(0, 1.5, 0)), 0.6);
      flare(t, 0.7, -38, -60, 30);
      smokeCol(t, [[-60, -120, 28, 7, '#4a4e5a'], [45, -140, 30, 8, '#4a4e5a']]);
    }],
    // ---- 2. December 1914: the Western Front from the air ----
    ['aerial', 5.55, 11.05, t => {
      path([[5.55, [48, 16, 40], [30, 0, -10], 40], [11.05, [40, 9, 27], [27, -0.5, -17], 40]], t);
      look(GREY, { focus: V(0, 0, 0), size: 40 }); snow(t, 0.7, 16, 0.06);
      smokeCol(t, [[-40, -95, 30, 8], [25, -130, 40, 10], [70, -80, 26, 7], [-90, -150, 45, 12], [110, -170, 38, 10]]);
      gunFlashes(t, [[9.85, -70, -260], [10.05, 30, -300], [10.3, 110, -240], [10.55, -20, -330]]);
      const wx = 33 + (t - 5.55) * 0.55; place(BR[0], V(wx, DUCK, BZ + 0.3), Math.PI / 2); walk(BR[0], (t - 5.55) / STRIDE(0.8) * 0.55 * Math.PI, 0.8);
      place(BR[1], V(37, STEP, BFRONT + 0.4), Math.PI); place(BR[2], V(41.5, STEP, BFRONT + 0.4), Math.PI); place(BR[3], V(39.2, DUCK, BZ + 0.35), -Math.PI / 2); place(GE[1], V(31, STEP, GFRONT - 0.4), 0); place(GE[2], V(26, STEP, GFRONT - 0.4), 0);
    }],
    // ---- 3. freezing trenches: looking down the British trench ----
    ['trench', 11.05, 14.85, t => {
      path([[11.05, [-7.0, 1.9, 15.25], [0.5, -1.0, 15.1], 40], [14.85, [-6.0, 1.75, 15.25], [1.0, -1.0, 15.1], 40]], t);
      look(GREY, { focus: V(-2, 0, BZ), size: 10, exposure: 0.98 }); snow(t, 0.5, 8);
      britRifles();
      const c0 = W.braziers[0].position, coal = c0.clone().add(V(0, 0.6, 0));
      LIGHTS[0].position.copy(coal).add(V(0, 0.3, -0.2)); LIGHTS[0].intensity = 1.6 * (1 + 0.1 * Math.sin(t * 17)); LIGHTS[0].color.set('#ff9a50'); LIGHTS[0].distance = 4;
      place(BR[2], V(c0.x, DUCK, BZ + 0.0), 0); warmHands(BR[2], coal); BR[2].neck.rotation.x = 0.3; blink(BR[2], t, 0.2);
      place(BR[3], V(c0.x + 0.55, DUCK, BZ + 0.35), -Math.PI / 2 - 0.2); warmHands(BR[3], coal); BR[3].neck.rotation.x = 0.2; blink(BR[3], t, 1.4);
      place(BR[4], V(-1.4, DUCK, BFRONT + FS - 0.1), 0.35); sit(BR[4], STEP - DUCK); const m = blowHands(BR[4], t); blink(BR[4], t, 0.7); puffAt(PUFF[0], m, t, 11.2); puffAt(PUFF[1], m, t, 12.3);
      place(BR[5], V(0.3, DUCK, BZ + 0.36), -Math.PI / 2 + 0.3); stamp(BR[5], t, 0.5); hunch(BR[5], t, 1, 2); blink(BR[5], t, 2.1);
      place(BS, V(2.0, STEP, BFRONT + 0.36), Math.PI); lookAt(BS, V(2.0, 1.2, GFRONT), 0.6); blink(BS, t, 0.9); leanRifle('smle', V(2.38, STEP + 0.02, BFRONT + 0.2), V(2.35, PAR_H + 0.08, BFRONT - 0.25));
      place(BR[6], V(3.4, DUCK, BZ + 0.3), -Math.PI / 2 - 0.3); hunch(BR[6], t, 1, 4); arm(BR[6], 1, -0.95, 0.12); holdAt(BR[6], 1, MUG, 0.02); blink(BR[6], t, 1.7);
      puffAt(PUFF[2], BR[3].head.localToWorld(V(0, 0.13, 0.25)), t, 11.7);
    }],
    // ---- 4. facing each other: up beside the sentry and over the parapet to the German line ----
    ['over', 14.85, 17.6, t => {
      path([[14.85, [2.45, 1.05, 17.6], [1.5, 0.6, GFRONT], 26], [17.6, [2.4, 1.0, 16.9], [1.4, 0.6, GFRONT], 22]], t);
      look(GREY, { focus: V(0, 0, 0), size: 20 }); snow(t, 0.5, 10);
      place(BS, V(2.0, STEP, BFRONT + 0.36), Math.PI); lookAt(BS, V(1.0, 1.0, GFRONT), 0.8); blink(BS, t, 0.9); leanRifle('smle', V(2.38, STEP + 0.02, BFRONT + 0.2), V(2.35, PAR_H + 0.08, BFRONT - 0.25));
      place(BR[5], V(0.3, DUCK, BZ + 0.36), -Math.PI / 2 + 0.3); hunch(BR[5], t, 1, 2);
      place(GE[1], V(1.0, STEP, GFRONT - 0.4), 0); lookAt(GE[1], V(2.0, 1.0, BFRONT), 0.8); place(GE[2], V(-3.5, STEP, GFRONT - 0.4), 0.1);
    }],
    // ---- 5. Christmas Eve: a German lights the candles on a little tree in his trench ----
    ['eve', 17.6, 20.95, t => {
      path([[17.6, [-1.95, -0.22, -14.98], [1.1, -0.42, -15.22], 40], [20.95, [-1.55, -0.28, -15.0], [1.1, -0.38, -15.22], 40]], t);
      look(NIGHT, { focus: V(0, 0, GZ), size: 8 }); snow(t, 0.6, 7, 0.028);
      germRifles(); lantern(t);
      const tr = W.crateTree; tr.updateMatrixWorld(true); const cs = tr.userData.candles, tp = tr.position, T0 = 17.9, DT = 0.3, n = cs.length;
      place(GS, V(tp.x + 0.52, DUCK, tp.z + 0.05), -Math.PI / 2); kneel(GS, 1 - ease(range(t, T0 + n * DT + 0.1, T0 + n * DT + 0.6))); blink(GS, t, 0.3);
      // he lights them one by one with a match held in his left hand (the one nearer us)
      const order = cs.map((c, i) => [i, tr.localToWorld(c.p.clone())]).sort((a, b) => Math.atan2(a[1].z - tp.z, a[1].x - tp.x) - Math.atan2(b[1].z - tp.z, b[1].x - tp.x));
      const kf = (t - T0) / DT, k = clamp(Math.floor(kf), 0, n - 1), frac = clamp(kf - Math.floor(kf));
      const lit = new Set(order.filter((o, i) => t >= T0 + i * DT + 0.12).map(o => o[0]));
      const done = t > T0 + n * DT, start = t < T0;
      let wick = order[0][1].clone().add(V(0, 0.035, 0)).add(V(0.05, -0.115, 0.05).multiplyScalar(1 - ease(range(t, T0 - 0.35, T0))));
      if (!start && !done) { const a = order[k][1], b = order[Math.min(n - 1, k + 1)][1]; wick = a.clone().lerp(b, easeInOut(clamp((frac - 0.5) / 0.5))).add(V(0, 0.035 + 0.06 * Math.sin(Math.PI * clamp((frac - 0.5) / 0.5)), 0)); }
      if (!done) { aimTool(GS, 1, MATCH, wick, 0.7); MATCH.userData.flame.visible = true; MATCH.userData.flame.scale.setScalar(1 + 0.2 * Math.sin(t * 29));
        LIGHTS[1].position.copy(wick); LIGHTS[1].intensity = 0.6; LIGHTS[1].distance = 2; LIGHTS[1].color.set('#ffc070'); }
      else { const sh = ease(range(t, T0 + n * DT, T0 + n * DT + 0.4)); arm(GS, 1, lerp(-0.6, 0.05, sh), 0.1); GS.body.rotation.x = 0.1 * (1 - sh); laugh(GS, t, 0.55 * sh); }
      cs.forEach((c, i) => { c.flame.visible = lit.has(i); });
      lightTree(tr, 0, t); cs.forEach((c, i) => { if (!lit.has(i)) return; c.flame.visible = true; c.glow.visible = true; const p = tr.localToWorld(c.p.clone().add(V(0, 0.02, 0))); c.glow.position.copy(p); const fl = 1 + 0.18 * Math.sin(t * 23 + i * 3.1); c.flame.scale.set(1, fl, 1); c.glow.scale.set(0.14 * fl, 0.14 * fl, 1); });
      treeLight(LIGHTS[0], tr, 0.2 + 0.8 * lit.size / n, t, 1.8); LIGHTS[0].color.set('#ffb060'); LIGHTS[0].distance = 5;
      lookAt(GS, (done ? tp.clone().add(V(0, 0.35, 0)) : wick), 0.9); if (!done) GS.neck.rotation.x *= 0.3;
      // ease out of the lighting pose instead of snapping: rebuild the pose he finished in and blend from it
      const tDone = T0 + n * DT;
      if (done && t < tDone + 0.45) { const cur = grab(GS);
        place(GS, V(tp.x + 0.52, DUCK, tp.z + 0.05), -Math.PI / 2); kneel(GS, 1 - ease(range(t, tDone + 0.1, tDone + 0.6)));
        const last = order[n - 1][1].clone().add(V(0, 0.035, 0)); aimTool(GS, 1, MATCH, last, 0.7); lookAt(GS, last, 0.9); GS.neck.rotation.x *= 0.3;
        blendTo(cur, ease(range(t, tDone, tDone + 0.45))); }
      if (done) { holdAt(GS, 1, MATCH, 0.0); MATCH.userData.flame.visible = false; }
      place(GE[3], V(1.95, DUCK, tp.z + 0.15), -Math.PI / 2 - 0.2); lookAt(GE[3], tp.clone().add(V(0, 0.5, 0)), 0.8); blink(GE[3], t, 1.2); laugh(GE[3], t, 0.4 * ease(range(t, 20.3, 20.7)));
      for (let i = 0; i < 6; i++) lightTree(parTree(i), 1, t);
    }],
    // ---- 6. one starts to sing; the others gather round and join in; we rise over them ----
    ['sing', 20.95, 24.4, t => {
      // pull back along the trench and rise above the heads, so the singers stack up in depth (nobody walks through the camera)
      path([[20.95, [-1.5, 0.1, -14.8], [1.2, 0.0, -15.2], 40], [22.6, [-2.0, 0.75, -14.85], [1.4, -0.15, -15.15], 40], [24.4, [-2.9, 1.45, -14.95], [1.9, -0.35, -15.1], 42]], t);
      look(NIGHT, { focus: V(0, 0, GZ), size: 8 }); snow(t, 0.6, 7, 0.028);
      germRifles(); lantern(t);
      const tr = W.crateTree, tp = tr.position; lightTree(tr, 1, t); treeLight(LIGHTS[0], tr, 1, t, 1.9); LIGHTS[0].color.set('#ffb060'); LIGHTS[0].distance = 5;
      for (let i = 0; i < 12; i++) lightTree(parTree(i), 1, t);
      const lift = ease(range(t, 22.3, 23.2)), sky = V(-0.8, 2.6, -13.6);
      place(GS, V(tp.x + 0.52, DUCK, tp.z + 0.05), -Math.PI / 2 + 0.5 * lift); sing(GS, 'de', t); lookAt(GS, tp.clone().add(V(-0.6, 0.9, 0.3)).lerp(sky, lift), 0.7); blink(GS, t, 0.3); arm(GS, 0, -0.15, 0.08); arm(GS, 1, -0.15, 0.08);
      const join = CAROL.de_join, ctr = tp.clone().add(V(0, 0.6, 0));
      const spots = [[GE[3], V(1.95, DUCK, tp.z + 0.15), null, 0, 0], [GE[5], V(1.75, DUCK, tp.z - 0.35), V(4.6, DUCK, tp.z - 0.32), 21.0, 22.45],
        [GE[4], V(2.55, DUCK, tp.z + 0.1), V(5.4, DUCK, tp.z + 0.1), 21.0, 22.5], [GE[6], V(3.3, STEP, GFRONT - 0.32), V(5.4, STEP, GFRONT - 0.32), 21.2, 22.4]];
      spots.forEach(([P, to, from, t0, t1], i) => { if (from) walkLine(P, from, to, t, t0, t1, 0.8); else place(P, to, 0);
        if (t >= t1) P.root.rotation.y = faceYaw(P.root.position, ctr); lookAt(P, ctr.clone().lerp(sky, lift), 0.7); blink(P, t, 0.4 * i + 0.2);
        if (t > join) sing(P, 'de', t, 0.85, join); });
    }],
    // ---- 7. the British sentry hears it; we rise to see the men in the trench behind him look up, then sing back ----
    ['hear', 24.4, 27.25, t => {
      path([[24.4, [2.35, 0.88, 12.5], [2.0, 0.72, 14.6], 36], [25.85, [2.3, 0.9, 12.62], [2.0, 0.72, 14.6], 36], [27.25, [1.9, 3.3, 11.2], [1.9, -0.4, 15.2], 44]], t);
      look(NIGHT, { focus: V(0, 0, BZ), size: 10, dir: V(-0.3, 0.6, -0.75) }); snow(t, 0.55, 8, 0.03);
      britRifles(); W.braziers.forEach(b => b.userData.coal.material.emissiveIntensity = 1.2);
      const c0 = W.braziers[0].position; LIGHTS[0].position.copy(c0).add(V(0, 0.9, 0)); LIGHTS[0].intensity = 1.2; LIGHTS[0].color.set('#ff9a50'); LIGHTS[0].distance = 4;
      place(BS, V(2.0, STEP, BFRONT + 0.36), Math.PI); blink(BS, t, 0.9);
      const hear = ease(range(t, 24.6, 25.0)), turn = ease(range(t, 25.1, 25.5)) * (1 - ease(range(t, 25.6, 25.95)));
      lookAt(BS, V(1.6, 0.9, GFRONT), 1); BS.neck.rotation.y += 0.45 * turn; BS.neck.rotation.x -= 0.08 * hear; brows(BS, 0.9 * hear, 0);
      if (t > CAROL.en[0].t0) sing(BS, 'en', t, 1);
      leanRifle('smle', V(2.38, STEP + 0.02, BFRONT + 0.2), V(2.35, PAR_H + 0.08, BFRONT - 0.25));
      LIGHTS[1].position.set(1.6, -0.15, 15.2); LIGHTS[1].intensity = 1.1; LIGHTS[1].distance = 3.5; LIGHTS[1].color.set('#ffa860');
      const men = [[BR[2], V(0.85, DUCK, BZ + 0.4), 3.0], [BR[4], V(2.85, DUCK, BZ + 0.36), 3.4], [BR[5], V(1.5, DUCK, BZ + 0.62), 3.2]];
      men.forEach(([P, p, yaw], i) => { place(P, p, yaw); blink(P, t, 0.5 + i * 0.7); const up = ease(range(t, 25.9 + i * 0.12, 26.3 + i * 0.12)); lookAt(P, V(1.6, lerp(-0.6, 1.6, up), 13.2), 0.95); brows(P, 0.8 * up, 0);
        if (t > CAROL.en[0].t0) sing(P, 'en', t, 0.9); });
      for (let i = 0; i < 12; i++) lightTree(parTree(i), 1, t);
    }],
    // ---- 9. behind them, rising over the parapet: candles all along the German line ----
    ['back', 27.25, 28.25, t => {
      path([[27.25, [2.31, 1.13, 17.65], [0.92, 0.55, GFRONT], 26], [28.25, [2.27, 1.08, 17.25], [0.85, 0.55, GFRONT], 24]], t);
      LIGHTS[1].position.set(1.3, 0.55, 15.0); LIGHTS[1].intensity = 0.45; LIGHTS[1].distance = 2.5; LIGHTS[1].color.set('#ffa860');
      look(NIGHT, { focus: V(0, 0, BZ), size: 10 }); snow(t, 0.5, 8, 0.03);
      place(BS, V(2.0, STEP, BFRONT + 0.36), Math.PI); lookAt(BS, V(1.2, 0.9, GFRONT), 0.9); sing(BS, 'en', t, 1); blink(BS, t, 0.9);
      leanRifle('smle', V(2.38, STEP + 0.02, BFRONT + 0.2), V(2.35, PAR_H + 0.08, BFRONT - 0.25));
      place(BR[2], V(1.05, DUCK, BZ + 0.42), 3.0); place(BR[4], V(3.05, DUCK, BZ + 0.36), 3.4); [BR[2], BR[4]].forEach(P => { lookAt(P, V(1.4, 1.4, 13.5), 0.9); sing(P, 'en', t, 0.9); });
      for (let i = 0; i < 12; i++) lightTree(parTree(i), 1, t);
    }],
    // ---- 8. Christmas morning: the German climbs out ----
    ['climbG', 28.25, 30.15, t => {
      path([[28.25, [GLADS[0] + 0.25, 0.55, GPAR + 4.6], [GLADS[0], 0.45, GFRONT], 40], [30.15, [GLADS[0] + 0.15, 0.7, GPAR + 4.1], [GLADS[0], 0.75, GFRONT], 40]], t);
      look(FROST, { focus: V(0, 0, GZ), size: 12 }); mist(t, V(0, 0, -8), 0.22);
      const u = t - 28.3; climbPose(GS, 'G', 0, u); blink(GS, t, 0.3); if (u > 1.7) { arm(GS, 0, -0.5, 0.3); arm(GS, 1, -0.5, 0.3); }
      // others watch from the fire-step
      place(GE[3], V(-1.9, STEP, GFRONT - 0.4), 0.2); lookAt(GE[3], GS.root.position.clone().add(V(0, 1.6, 0)), 0.7); blink(GE[3], t, 0.8);
      place(GE[5], V(0.6, STEP, GFRONT - 0.42), -0.25); lookAt(GE[5], GS.root.position.clone().add(V(0, 1.6, 0)), 0.7);
      W.parTrees.forEach(p => p.visible = true);
    }],
    // ---- 9. a British soldier climbs out to meet him; heads peek over the parapet ----
    ['climbB', 30.15, 31.65, t => {
      path([[30.15, [BLADS[0] + 0.35, 0.6, BPAR - 4.5], [BLADS[0], 0.5, BFRONT], 40], [31.65, [BLADS[0] + 0.25, 0.72, BPAR - 4.0], [BLADS[0], 0.75, BFRONT], 40]], t);
      look(FROST, { focus: V(0, 0, BZ), size: 12 }); mist(t, V(0, 0, 10), 0.2);
      climbPose(BS, 'B', 0, t - 30.15 + 0.2); blink(BS, t, 0.9); if (t - 30.15 + 0.2 > 1.75) { arm(BS, 0, -0.45, 0.3); arm(BS, 1, -0.45, 0.3); }
      [[BR[2], 2.2], [BR[3], -1.5], [BR[4], -3.1]].forEach(([P, x], i) => { place(P, V(x, STEP, BFRONT + 0.4), Math.PI); lookAt(P, BS.root.position.clone().add(V(0, 1.6, -3)), 0.7); brows(P, 0.9, 0); blink(P, t, i); });
    }],
    // ---- 10. they meet in the middle; more walk out behind them ----
    ['meet', 31.65, 33.3, t => {
      path([[31.65, [-1.25, 2.0, -6.5], [0.2, 1.0, 1.2], 38], [33.3, [-1.05, 1.9, -5.7], [0.15, 1.05, 0.8], 38]], t);
      look(FROST, { focus: V(0, 0, 0), size: 20 }); mist(t, V(0, 0, 2), 0.18);
      const meet = 33.15;
      walkLine(GS, V(-0.3, 0, -3.4), V(-0.05, 0, -0.42), t, 31.65, meet, 0.75); walkLine(BS, V(0.45, 0, 3.3), V(0.08, 0, 0.42), t, 31.65, meet, 0.75);
      for (const P of [GS, BS]) { lookAt(P, (P === GS ? BS : GS).root.position.clone().add(V(0, 1.6, 0)), 0.8); blink(P, t, P === GS ? 0.3 : 0.9); laugh(P, t, 0.4 * range(t, 32.6, 33.2)); }
      walkLine(BR[2], V(3.6, 0, 9.5), V(1.9, 0, 4.6), t, 31.0, 34.5, 0.8); walkLine(BR[3], V(-3.2, 0, 10.5), V(-1.9, 0, 5.8), t, 31.0, 34.5, 0.8);
      walkLine(GE[5], V(-3.9, 0, -8.6), V(-2.6, 0, -4.4), t, 31.0, 34.6, 0.8); walkLine(GE[3], V(3.4, 0, -9.0), V(2.4, 0, -4.9), t, 31.3, 34.8, 0.8);
      [BR[2], BR[3], GE[5], GE[3]].forEach((P, i) => blink(P, t, i * 0.7));
    }],
    // ---- 11. they shake hands and swap gifts ----
    ['shake', 33.3, 35.8, t => {
      path([[33.3, [3.4, 1.5, 0.15], [0.0, 1.15, -0.02], 44], [35.8, [3.15, 1.45, -0.15], [0.0, 1.15, 0.0], 42]], t);
      look(FROST, { focus: V(0, 0, 0), size: 10 }); mist(t, V(0, 0, 0), 0.15);
      place(GS, G0(-0.05, -0.42), 0); place(BS, G0(0.08, 0.42), Math.PI);
      blink(GS, t, 0.3); blink(BS, t, 0.9);
      // handshake: right hands meet between them, palms side by side; pump twice
      const sh = ease(range(t, 33.35, 33.6)) * (1 - ease(range(t, 34.35, 34.6))), pump = 0.035 * Math.sin((t - 33.6) * 14) * (t > 33.6 && t < 34.35 ? 1 : 0);
      const H = V(0.02, 1.08 + pump, 0);
      if (sh > 0) { pointArm(GS, 0, armTip(GS, 0, H.clone().add(V(-0.085, 0, 0)))); pointArm(BS, 0, armTip(BS, 0, H.clone().add(V(0.085, 0, 0))));
        for (const P of [GS, BS]) { const a = P.arms[0].sh.rotation; a.x *= sh; a.z = lerp(0.06 * P.arms[0].s, a.z, sh); } }
      // the British soldier gives him a brass tin of tobacco
      const X1 = 35.0, P1 = V(0.0, 1.0, 0.0);
      if (t > 34.45) { const g1 = ease(range(t, 34.55, 34.85)) * (1 - ease(range(t, 35.3, 35.6))), g2 = ease(range(t, 34.7, 34.95)) * (1 - ease(range(t, 35.3, 35.6)));
        pointArm(BS, 1, armTip(BS, 1, P1.clone().add(V(0, 0, 0.07)))); const a = BS.arms[1].sh.rotation; a.set(lerp(-0.05, a.x, g1), 0, lerp(0.06 * BS.arms[1].s, a.z, g1));
        pointArm(GS, 1, armTip(GS, 1, P1.clone().add(V(0, 0, -0.07)))); const b = GS.arms[1].sh.rotation; b.set(lerp(-0.05, b.x, g2), 0, lerp(0.06 * GS.arms[1].s, b.z, g2));
        if (t < X1) holdAt(BS, 1, TIN, 0.05); else { if (t >= 35.45) arm(GS, 1, lerp(-0.05, -0.75, ease(range(t, 35.45, 35.7))), 0.15); holdAt(GS, 1, TIN, 0.05); } }
      for (const P of [GS, BS]) { lookAt(P, (P === GS ? BS : GS).root.position.clone().add(V(0, 1.6, 0)), 0.85); laugh(P, t, 0.5 + 0.5 * bumpT(t, 35.3, 0.5), P === GS ? 0 : 1.3); }
      place(BR[2], G0(-2.6, 2.6), -2.3); place(GE[5], G0(-3.2, 1.9), 0.9); lookAt(BR[2], GE[5].root.position.clone().add(V(0, 1.6, 0)), 0.8); lookAt(GE[5], BR[2].root.position.clone().add(V(0, 1.6, 0)), 0.8); laugh(BR[2], t, 0.6); laugh(GE[5], t, 0.6, 1);
      W.leftTree.visible = true; W.leftTree.position.copy(G0(-0.7, -1.2)); W.leftTree.rotation.set(0, 0.6, 0); lightTree(W.leftTree, 1, t);
      place(GE[3], G0(-2.2, -2.6), 0.6); place(BR[3], G0(-1.7, -1.8), 2.4); laugh(GE[3], t, 0.5); laugh(BR[3], t, 0.5, 2);
    }],
    // ---- 12. sharing food and talking like old friends ----
    ['food', 35.8, 38.6, t => {
      const C = V(-3.4, 0, 1.2);
      path([[35.8, [C.x + 0.5, 1.85, C.z + 4.6], [C.x, 1.0, C.z - 0.1], 42], [38.6, [C.x + 0.3, 1.75, C.z + 4.1], [C.x, 1.05, C.z - 0.1], 40]], t);
      look(FROST, { focus: C, size: 10 }); mist(t, C, 0.15);
      const A = BR[0], B = GE[2], Cc = BR[1], D = GE[4], at2 = (dx, dz) => G0(C.x + dx, C.z + dz);
      place(A, at2(-0.6, 0.2), Math.PI / 2 - 0.55); place(B, at2(0.6, 0.2), -Math.PI / 2 + 0.55);
      place(Cc, at2(-0.32, -0.52), 0.3); place(D, at2(0.34, -0.55), -0.3);
      [A, B, Cc, D].forEach((P, i) => { blink(P, t, i * 0.6); });
      // the German (B) hands a sausage to A; the Briton at the back (Cc) gives chocolate to D
      const mid = (P, Q) => P.root.position.clone().lerp(Q.root.position, 0.5).add(V(0, 1.0, 0));
      const hand2 = (P, Q, iP, iQ, obj, t0, tx, t1, keepArm) => { const m = mid(P, Q), d = Q.root.position.clone().sub(P.root.position).setY(0).normalize();
        const kP = ease(range(t, t0, t0 + 0.3)) * (1 - ease(range(t, tx, tx + 0.3))), kQ = ease(range(t, t0 + 0.15, t0 + 0.45)) * (1 - ease(range(t, t1, t1 + 0.3)));
        if (kP > 0) { pointArm(P, iP, armTip(P, iP, m.clone().addScaledVector(d, -0.07))); const a = P.arms[iP].sh.rotation; a.set(a.x * kP, 0, lerp(0.06 * P.arms[iP].s, a.z, kP)); }
        if (kQ > 0) { pointArm(Q, iQ, armTip(Q, iQ, m.clone().addScaledVector(d, 0.07))); const a = Q.arms[iQ].sh.rotation; a.set(a.x * kQ, 0, lerp(0.06 * Q.arms[iQ].s, a.z, kQ)); }
        if (t >= t1 + 0.3) arm(Q, iQ, keepArm, 0.12);
        if (t < tx) { if (t >= t0 - 0.4) holdAt(P, iP, obj, 0.02); } else holdAt(Q, iQ, obj, 0.02); };
      hand2(B, A, 1, 0, SAUS, 35.95, 36.45, 36.8, -0.6);
      hand2(Cc, D, 0, 1, CHOC, 36.6, 37.05, 37.4, -0.55);
      // talking: heads turn from one to another; then a big laugh (smiles and shaking shoulders, no lip movement)
      // the two at the front only look at each other, so their faces stay towards the camera
      [A, B, Cc, D].forEach((P, i) => { const others = P === A ? [B] : P === B ? [A] : [A, B, Cc, D].filter(Q => Q !== P); const tgt = others[Math.floor((t - 35.8) * 0.9 + i * 0.37) % others.length]; lookAt(P, tgt.root.position.clone().add(V(0, 1.6, 0)), 0.75);
        laugh(P, t, 0.35 + 0.65 * ease(range(t, 37.75, 38.0)), i * 0.9); });
      const pat = ease(range(t, 37.8, 38.05)); if (pat > 0) { const top = shoulder(A, 1).add(V(0, 0.12, 0)); pointArm(B, 0, armTip(B, 0, top)); const a = B.arms[0].sh.rotation; a.set(a.x * pat, 0, lerp(0.06 * B.arms[0].s, a.z, pat)); }
      place(GE[6], G0(C.x - 2.2, C.z - 2.6), 0.5); place(BR[5], G0(C.x - 1.5, C.z - 2.2), 2.6); laugh(GE[6], t, 0.6); laugh(BR[5], t, 0.6, 1.5);
    }],
    // ---- 13. some even played football: a kick, close on the boots ----
    ['kick', 38.6, 40.6, t => {
      const B0 = V(-0.8, 0, 3.2), B1 = V(-1.3, 0, -1.6), tk = 39.32, tr = 40.12;
      path([[38.6, [-2.95, 1.7, -6.3], [-0.7, 0.55, 1.2], 40], [40.6, [-2.85, 1.6, -5.9], [-0.85, 0.45, 0.4], 40]], t);
      look(NOON, { focus: V(-1, 0, 1), size: 8 });
      const p = ballPath([[0, tk, B0, B0, 'rest', 0], [tk, tr, B0, B1, 'roll', 0], [tr, 99, B1, B1, 'rest', 0]], t);
      // the kicker: a short run-up, then the right boot goes through the ball
      const K = BR[0], kp = V(B0.x - 0.14, 0, B0.z + 0.21), start = kp.clone().add(V(0.15, 0, 1.6));
      if (t < tk - 0.35) walkLine(K, start, kp, t, 38.6, tk - 0.35, 0.95, Math.PI); else { place(K, G0(kp.x, kp.z), Math.PI); kickLeg(K, 0, t, tk); }
      blink(K, t, 0.3); lookAt(K, p.clone().add(V(0, 0.3, 0)), 0.7); laugh(K, t, 0.5);
      // the German traps it under his sole
      const R = GE[2], rp = V(B1.x + 0.14, 0, B1.z - 0.25); place(R, G0(rp.x, rp.z), 0); lookAt(R, p, 0.8); blink(R, t, 0.6); laugh(R, t, 0.4, 1);
      const trap = ease(range(t, tr - 0.3, tr)); if (trap > 0) legIK(R, 0, V(B1.x, groundH(B1.x, B1.z) + 2 * BALL_R * trap + 0.01, lerp(rp.z, B1.z - 0.03, trap)));
      place(GE[4], G0(0.9, -2.6), -0.4); lookAt(GE[4], p, 0.7); place(BR[1], G0(-2.6, 0.4), 1.6); lookAt(BR[1], p, 0.7); laugh(BR[1], t, 0.5);
    }],
    // ---- 14. a run at goal, a shot between the caps, the keeper goes the wrong way ----
    ['match', 40.6, 42.6, t => {
      path([[40.6, [0.95, 1.7, 12.8], [-0.3, 0.6, 3.5], 40], [42.6, [0.8, 1.6, 12.0], [-0.1, 0.7, 5.5], 38]], t);
      look(NOON, { focus: V(0, 0, 5), size: 12 });
      CAPS[0].visible = true; CAPS[0].position.copy(G0(-0.95, 7.4)); CAPS[1].visible = true; CAPS[1].position.copy(G0(0.95, 7.4)); CAPS[1].rotation.y = 0.6;
      const D = GE[2], GK = BR[1], ts = 41.85, tg = 42.2;
      // the runner: towards the goal (+z), slowing to plant his foot for the shot
      const zD = tt => 2.0 + 2.2 * (1 - Math.pow(1 - clamp((tt - 40.6) / (ts - 40.6)), 1.6)), dz = zD(t), dx = 0.3;
      place(D, G0(dx, dz), 0);
      if (t < ts - 0.35) { run(D, (dz - 2.0) / 1.3 * Math.PI * 2, 0.75); groundSnap(D, groundH(dx, dz)); } else kickLeg(D, 0, t, ts);
      blink(D, t, 1.1);
      const bx = dx - 0.14, bz0 = zD(ts) + 0.21;
      let bp;
      if (t < ts) { const k = ((dz - 2.0) / 0.8) % 1; bp = G0(bx, Math.min(bz0, dz + 0.3 + 0.18 * Math.sin(Math.PI * k))).add(V(0, BALL_R, 0)); BALL.visible = true; BALL.position.copy(bp); BALL.rotation.set(dz / BALL_R, 0, 0); }
      else bp = ballPath([[ts, tg, V(bx, 0, bz0), V(0.55, 0, 7.4), 'air', 0.35], [tg, 42.6, V(0.55, 0, 7.4), V(0.7, 0, 8.6), 'roll', 0]], t);
      lookAt(D, bp, 0.6);
      // the keeper dives the wrong way
      const dive = ease(range(t, 41.95, 42.3)); place(GK, G0(-0.3 - 0.45 * dive, 7.05), Math.PI); GK.body.rotation.z = -0.7 * dive; GK.root.position.y -= 0.25 * dive;
      arm(GK, 0, -0.2, 0.3 + 1.6 * dive); arm(GK, 1, -0.2, 0.3 + 0.6 * dive); lookAt(GK, bp, 0.8); blink(GK, t, 0.2);
      const cel = ease(range(t, 42.25, 42.45)); if (cel > 0) { arm(D, 0, -0.1, 0.06 + 2.6 * cel); arm(D, 1, -0.1, 0.06 + 2.6 * cel); laugh(D, t, cel); }
      // the crowd behind: British and Germans together, and the guy with the bun
      [[BR[5], -1.8, 1.4, 0.4], [GE[6], -1.2, -0.2, 0.3], [BUN, 1.55, 0.9, -0.5], [GE[7], 2.15, 2.6, -0.4], [BR[6], -2.3, 3.0, 0.6], [GE[1], 1.0, -0.8, -0.2], [BR[7], 2.2, 0.2, -0.6], [GE[0], -1.5, 2.2, 0.5]].forEach(([P, x, z, yaw], i) => {
        place(P, G0(x, z), yaw); lookAt(P, bp, 0.7); blink(P, t, i * 0.4); laugh(P, t, 0.4 + 0.6 * cel, i); if (cel > 0 && P !== BUN) arm(P, 0, -0.2, 0.06 + 2.3 * cel); });
      laugh(GK, t, 0.6 * range(t, 42.35, 42.6));
    }],
    // ---- 15. for a brief moment the war seemed to disappear: rising over the game ----
    ['wide', 42.6, 44.65, t => {
      path([[42.6, [-3.6, 2.2, -4.6], [0, 0.8, 3.2], 42], [44.65, [-7.5, 9.5, -12], [0, 0.4, 3.4], 44]], t);
      look(NOON, { focus: V(0, 0, 2), size: 22 }); snow(t, 0.55 * range(t, 42.6, 43.4), 12, 0.04);
      const players = [GE[2], GE[4], GE[6], GE[1], BR[0], BR[1], BR[5], BR[6]];
      players.forEach((P, i) => { const a = i * 0.8 + t * (0.6 + 0.1 * (i % 3)), r = 1.6 + (i % 4) * 0.9, c = V(Math.cos(a) * r * 1.3, 0, 3 + Math.sin(a) * r);
        const v = V(-Math.sin(a), 0, Math.cos(a)); place(P, G0(c.x, c.z), Math.atan2(v.x * 1.3, v.z)); run(P, t * 9 + i, 0.7); groundSnap(P, groundH(c.x, c.z)); });
      const bp = V(Math.sin(t * 1.3) * 2.4, 0, 3 + Math.cos(t * 0.9) * 1.6); BALL.visible = true; BALL.position.copy(G0(bp.x, bp.z)).add(V(0, BALL_R, 0)); BALL.rotation.set(t * 9, 0, t * 4);
      CAPS.forEach((c, i) => { c.visible = true; c.position.copy(G0([-0.95, 0.95, -0.95, 0.95][i], i < 2 ? 7.4 : -1.4)); });
      const ring = [BR[2], BR[3], BR[4], GE[3], GE[5], GE[7], BS, GS];
      ring.forEach((P, i) => { const a = -1.2 + i * 0.32, c = i < 4 ? V(-5.2 + i * 0.3, 0, -1 + i * 2.2) : V(5.0 - (i - 4) * 0.2, 0, -1 + (i - 4) * 2.4); place(P, G0(c.x, c.z), c.x < 0 ? Math.PI / 2 : -Math.PI / 2); lookAt(P, BALL.position, 0.6); laugh(P, t, 0.5, i); });
      W.leftTree.visible = true; W.leftTree.position.copy(G0(-0.7, -1.2)); W.leftTree.rotation.set(0, 0.6, 0); lightTree(W.leftTree, 1, t);
    }],
    // ---- 16. the next day: back to the trenches ----
    ['return', 44.65, 47.65, t => {
      path([[44.65, [-2.5, 0.75, 0.9], [-0.1, 0.6, -2.8], 40], [47.65, [-2.3, 1.0, 1.6], [0.0, 0.85, -4.2], 40]], t);
      look(DAWN, { focus: V(0, 0, 0), size: 18 }); mist(t, V(0, 0, 0), 0.3, '#d8dce2');
      W.leftTree.visible = true; W.leftTree.position.copy(G0(-0.7, -1.2)); W.leftTree.rotation.set(0.0, 0.6, 0.12);
      BALL.visible = true; BALL.position.copy(G0(0.35, -1.6)).add(V(0, BALL_R - 0.05, 0)); BALL.rotation.set(0.4, 0.2, 0);
      // British walk away towards their line; Germans towards theirs; one German turns and waves
      [[BS, 0.4, 3.0], [BR[2], -1.6, 3.8], [BR[3], 1.8, 4.6]].forEach(([P, x, z0], i) => walkLine(P, V(x, 0, z0), V(x + 0.2, 0, z0 + 5), t, 44.65, 47.65 + i * 0.2, 0.8));
      [[GS, -0.2, -4.6], [GE[3], 1.4, -5.5], [GE[5], -1.9, -6.4]].forEach(([P, x, z0], i) => walkLine(P, V(x, 0, z0), V(x - 0.1, 0, z0 - 5), t, 44.65, 47.65 + i * 0.25, 0.8));
      const wv = ease(range(t, 45.3, 45.6)) * (1 - ease(range(t, 46.4, 46.7)));
      if (wv > 0) { const p = GS.root.position.clone(); place(GS, p, lerp(Math.PI, 0.2, wv) + (wv > 0.99 ? 0 : 0)); GS.root.rotation.y = lerp(Math.PI, Math.PI * 2 - 0.25, wv); arm(GS, 0, -0.2, 0.06 + 2.5 * wv + 0.25 * Math.sin((t - 45.6) * 10) * wv); }
      // the war comes back: a flare goes up, guns flash on the horizon
      const fb = flare(t, 45.95, 18, -40, 24); gunFlashes(t, [[46.3, -60, -260], [46.5, 40, -280], [46.9, 120, 230], [47.2, -110, 250]]);
      smokeCol(t, [[-40, -95, 30, 8], [25, -130, 40, 10], [70, 80, 26, 7]]);
      
    }],
    // ---- 17. the narrator by the tree left in the snow; the camera rises over the battlefield ----
    ['end', 47.65, 57.0, t => {
      path([[47.65, [0.35, 1.45, 3.1], [0.0, 1.2, -1.0], 40], [49.6, [0.45, 1.6, 4.2], [0.0, 1.1, -1.0], 40], [53.0, [2.4, 6.5, 16], [0.0, 0.4, -2.5], 42], [57.0, [4.0, 15, 34], [0.0, 0.0, -4.0], 44]], t);
      look(DUSK, { focus: V(0, 0, 0), size: 26 }); snow(t, 0.75, 12, 0.04);
      W.leftTree.visible = true; W.leftTree.position.copy(G0(-0.7, -1.2)); W.leftTree.rotation.set(0.0, 0.6, 0.12);
      BALL.visible = true; BALL.position.copy(G0(0.35, -1.6)).add(V(0, BALL_R - 0.05, 0)); BALL.rotation.set(0.4, 0.2, 0);
      const np = G0(0.15, -0.55); place(NAR, np, 0.15); say(NAR, t); blink(NAR, t, 0.6); lookAt(NAR, camera.position, 0.75);
      const g = bumpT(t, 48.3, 0.8); arm(NAR, 1, -0.3 * g - 0.05, 0.06 + 0.55 * g); NAR.neck.rotation.y += -0.5 * g;
      const s2 = bumpT(t, 50.0, 0.9); arm(NAR, 0, -0.35 * s2 - 0.05, 0.06 + 0.6 * s2);
      for (let i = 0; i < 12; i++) lightTree(parTree(i), 1, t, 2.0);
      gunFlashes(t, [[51.0, -80, -280], [52.6, 60, 300], [54.2, -20, -320]]);
      smokeCol(t, [[-50, -110, 30, 9, '#4a4e5a'], [40, -130, 36, 10, '#4a4e5a'], [80, 90, 30, 8, '#4a4e5a']]);
    }],
  ];

  const applyShot = (sh, t) => {
    CAST.forEach(P => { P.root.visible = false; });
    hideAll(); rifleI = 0;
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
    applyShot(sh, t);
    composer.render();
    updateOverlay(t, {});
  };
  window.DBG = { W, NAR, BS, GS, BR, GE, BALL, camera, SHOTS, TIN, SAUS, CHOC, MATCH, MATCH2 };
  window.overlayEvents = overlayEvents;
  window.DURATION = DURATION;
  window.renderFrame(0);
  window.ready = true;
}
init().catch(e => { console.error(e); window.initError = String(e && e.stack || e); });
