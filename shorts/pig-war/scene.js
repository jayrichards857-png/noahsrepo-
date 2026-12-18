// "The Pig War" (San Juan Island, 1859-1872), a vertical low-poly documentary Short.
// Every frame is a pure function of time. Only the narrator's mouth follows the narration; nobody else opens their mouth.
import { THREE, clamp, lerp, range, ease, easeOut, easeInOut, rng, V, mat, mesh, box, cyl, rbox, at, createRenderer } from './engine.js';
import { rest, arm, talk, blink, brows, walk, resetLegs, groundSnap, sit, crouch, neutral, frown, HIP_H } from './blocky.js';
import { make } from './cast.js';
import { makePig, pigRest, pigWalk, pigRoot, pigLook, pigBlink, pigTail, pigEars, pigGround } from './pig.js';
import { buildSets, S, H, SHIPS, CABIN, PATCH, CAMP, REDOUBT, WHARF, FARMHOUSE, PIG_GAP, BLOCK, DESK, MAPPINS, MLL, WATER_Y, makeMusket, makeCannon, makeFlag, TEX, islandH } from './sets.js';
import { initOverlay, updateOverlay, setCaptions, overlayEvents } from './overlay.js';

const FPS = 30, DURATION = 48.6, DISSOLVE = 0.3;
const q = new URLSearchParams(location.search);
const { renderer, scene, camera, composer, camSet } = createRenderer({ ao: q.get('ao') !== '0', fov: 40 });
document.getElementById('stage').prepend(renderer.domElement);
const prevCanvas = document.getElementById('prev'), prevCtx = prevCanvas.getContext('2d');
let AMP = [];
const amp = t => AMP[Math.min(AMP.length - 1, Math.max(0, Math.round(t * FPS)))] || 0;
const mod = (a, n) => ((a % n) + n) % n;
const hsh = (i, k = 0) => { const h = Math.sin(i * 127.1 + k * 311.7 + 0.5) * 43758.5453; return h - Math.floor(h); };

async function init() {
  for (const f of ['500 40px Rubik', '700 40px Rubik', '600 40px Rubik', '700 40px "Playfair Display"', '800 40px "Playfair Display"', 'italic 600 40px "Playfair Display"', 'italic 700 40px "Playfair Display"']) await document.fonts.load(f);
  await document.fonts.ready;
  AMP = await (await fetch('amp.json')).json();
  setCaptions(await (await fetch('captions.json')).json());
  initOverlay();

  // ================= LIGHT, SKY, FOG =================
  const hemi = new THREE.HemisphereLight('#ffffff', '#444444', 1); scene.add(hemi);
  const key = new THREE.DirectionalLight('#ffffff', 2); key.castShadow = true;
  key.shadow.mapSize.set(4096, 4096); key.shadow.bias = -0.0003; key.shadow.normalBias = 0.02; key.shadow.radius = 3;
  scene.add(key, key.target);
  const skyMat = new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false,
    uniforms: { top: { value: new THREE.Color('#000') }, mid: { value: new THREE.Color('#000') }, bottom: { value: new THREE.Color('#000') }, glowDir: { value: V(0, 0, -1) }, glowC: { value: new THREE.Color('#000') }, stars: { value: 0 }, clouds: { value: 0 }, cloudC: { value: new THREE.Color('#fff') }, cloudS: { value: new THREE.Color('#999') }, ctime: { value: 0 } },
    vertexShader: 'varying vec3 vp; void main(){ vp = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }',
    fragmentShader: `uniform vec3 top; uniform vec3 mid; uniform vec3 bottom; uniform vec3 glowDir; uniform vec3 glowC; uniform float stars; uniform float clouds; uniform vec3 cloudC; uniform vec3 cloudS; uniform float ctime; varying vec3 vp;
      float h2(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
      float n2(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h2(i), h2(i + vec2(1.0, 0.0)), f.x), mix(h2(i + vec2(0.0, 1.0)), h2(i + vec2(1.0, 1.0)), f.x), f.y); }
      float fbm(vec2 p){ float s = 0.0, a = 0.5; for (int i = 0; i < 5; i++) { s += a * n2(p); p = p * 2.03 + vec2(1.7, 9.2); a *= 0.5; } return s; }
      float h(vec3 p){ return fract(sin(dot(p, vec3(12.9898, 78.233, 45.164))) * 43758.5453); }
      void main(){ float y = vp.y; vec3 c = y > 0.0 ? mix(mid, top, smoothstep(0.0, 0.55, y)) : mix(mid, bottom, smoothstep(0.0, -0.3, y));
        float s = max(0.0, dot(normalize(vp), normalize(glowDir))); c += glowC * (pow(s, 3.0) * 0.9 + pow(s, 14.0) * 0.6) * smoothstep(-0.1, 0.25, y + 0.15);
        if (stars > 0.0) { vec3 q = floor(vp * 420.0); float r = h(q); c += vec3(0.85, 0.9, 1.0) * stars * step(0.996, r) * (0.5 + 0.5 * h(q + 1.7)) * smoothstep(0.05, 0.4, y); }
        if (clouds > 0.0 && y > 0.0) {   // drifting cumulus on a far-away plane; lit on the side facing the sun
          vec2 uv = vp.xz / (y + 0.08) * 0.75 + vec2(ctime * 0.004, ctime * 0.0015); float d = fbm(uv) * 0.8 + fbm(uv * 0.35 + 3.1) * 0.35;
          float th = 0.86 - 0.4 * clouds, cov = smoothstep(th, th + 0.07, d) * smoothstep(0.0, 0.1, y);
          vec2 sd = normalize(glowDir.xz + vec2(1e-4)); float lit = clamp(0.62 + (fbm(uv - sd * 0.1) - fbm(uv + sd * 0.1)) * 3.5 + (d - th) * 1.6, 0.0, 1.0);
          vec3 cc = mix(cloudS, cloudC, lit); cc = mix(cc, mid, smoothstep(0.2, 0.0, y) * 0.45);   // hazier toward the horizon
          c = mix(c, cc, cov); }
        gl_FragColor = vec4(c, 1.0); }` });
  const sky = new THREE.Mesh(new THREE.SphereGeometry(3000, 32, 16), skyMat); sky.renderOrder = -10; sky.frustumCulled = false; sky.userData.noAO = true; scene.add(sky);
  const env = ({ top = '#000', mid = '#000', bottom = '#000', fog = null, hemiC = ['#ffffff', '#444444', 0.5], keyC = ['#ffffff', 2], dir = V(0.4, 1, 0.3), focus = V(0, 0, 0), size = 30, exposure = 1, ao = true, near = 0.05, far = 3000, glowC = '#000', glowDir = V(0, 0.1, -1), stars = 0, clouds = 0, cloudC = '#ffffff', cloudS = '#a0aab8' }) => {
    camera.near = near; camera.far = far; camera.updateProjectionMatrix(); sky.scale.setScalar((far * 0.8) / 3000);
    skyMat.uniforms.top.value.set(top); skyMat.uniforms.mid.value.set(mid); skyMat.uniforms.bottom.value.set(bottom); skyMat.uniforms.glowDir.value.copy(glowDir).normalize(); skyMat.uniforms.glowC.value.set(glowC); skyMat.uniforms.stars.value = stars; skyMat.uniforms.clouds.value = clouds; skyMat.uniforms.cloudC.value.set(cloudC); skyMat.uniforms.cloudS.value.set(cloudS);
    if (fog) { if (!scene.fog) scene.fog = new THREE.Fog('#000', 1, 2); scene.fog.color.set(fog[0]); scene.fog.near = fog[1]; scene.fog.far = fog[2]; } else scene.fog = null;
    hemi.color.set(hemiC[0]); hemi.groundColor.set(hemiC[1]); hemi.intensity = hemiC[2];
    key.color.set(keyC[0]); key.intensity = keyC[1]; key.visible = keyC[1] > 0;
    key.target.position.copy(focus); key.position.copy(focus).addScaledVector(dir.clone().normalize(), 300);
    const c = key.shadow.camera; c.left = -size; c.right = size; c.top = size; c.bottom = -size; c.near = 1; c.far = 700; c.updateProjectionMatrix();
    renderer.toneMappingExposure = exposure;
    if (composer.aoPass) composer.aoPass.enabled = ao;
  };
  const L = {
    MORN: { top: '#4276b4', mid: '#c4d6e4', bottom: '#9aa8a0', fog: ['#c8d4dc', 60, 900], hemiC: ['#eaf0f6', '#6a6a50', 0.95], keyC: ['#ffe4c0', 2.1], dir: V(0.75, 0.42, 0.5), exposure: 1.15, glowC: '#ffd8a0', glowDir: V(0.75, 0.2, 0.5), clouds: 0.55, cloudC: '#fff6ea', cloudS: '#a6b2c2' },
    DAY: { top: '#3466aa', mid: '#b4cce2', bottom: '#8a9aa0', fog: ['#c4d2de', 80, 1100], hemiC: ['#eef2f8', '#6a6a50', 1.0], keyC: ['#fff0d8', 2.3], dir: V(-0.5, 0.75, 0.45), exposure: 1.08, clouds: 0.5, cloudC: '#ffffff', cloudS: '#a2b0c2', glowDir: V(-0.5, 0.5, 0.45) },
    HAZE: { top: '#5a7896', mid: '#bcc6ce', bottom: '#8a9094', fog: ['#b8c0c6', 50, 700], hemiC: ['#e4e8ec', '#5a5a50', 1.0], keyC: ['#fff0dc', 1.3], dir: V(-0.4, 0.6, 0.5), exposure: 1.1, clouds: 0.72, cloudC: '#e6eaee', cloudS: '#8c96a0', glowDir: V(-0.4, 0.4, 0.5) },
    GOLD: { top: '#3a5a8a', mid: '#f0c08a', bottom: '#8a7a70', fog: ['#e0b890', 60, 900], hemiC: ['#ffd8b0', '#5a5048', 0.75], keyC: ['#ffb070', 2.4], dir: V(-0.5, 0.3, -0.8), exposure: 1.1, glowC: '#ffa050', glowDir: V(-0.5, 0.08, -0.8), clouds: 0.5, cloudC: '#ffcf9a', cloudS: '#8a6c7c' },
    STUDY: { top: '#000', mid: '#000', bottom: '#000', hemiC: ['#e8dcc8', '#3a2a1e', 0.7], keyC: ['#fff2dc', 2.0], dir: V(1, 0.55, 0.25), exposure: 1.05, far: 200 },
    MAP: { top: '#2a2018', mid: '#3a2c20', bottom: '#2a2018', hemiC: ['#fff2e0', '#6a5a48', 1.15], keyC: ['#fff0d8', 1.3], dir: V(-0.4, 0.8, 0.3), exposure: 1.0, ao: false, near: 0.5, far: 1600 },
  };
  const look = (Lp, o) => env({ ...Lp, ...o });

  // ================= WORLD =================
  buildSets(scene);
  let GH = H.island;
  const useSet = name => { for (const k in S) S[k].visible = k === name; GH = H[name] || (() => 0); };
  const softTex = (hard = 0) => { const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d'); const gr = g.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(hard, 'rgba(255,255,255,0.9)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c); };
  const puffTex = (() => { const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d'); const r = rng(5);
    for (let i = 0; i < 9; i++) { const x = 64 + (r() - 0.5) * 50, y = 64 + (r() - 0.5) * 50, rr = 24 + r() * 26; const gr = g.createRadialGradient(x, y, 0, x, y, rr); gr.addColorStop(0, 'rgba(255,255,255,0.75)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, 128, 128); }
    return new THREE.CanvasTexture(c); })();
  const streakTex = (() => { const c = document.createElement('canvas'); c.width = 256; c.height = 64; const g = c.getContext('2d'); const gr = g.createLinearGradient(0, 0, 256, 0); gr.addColorStop(0, 'rgba(255,255,255,0)'); gr.addColorStop(0.5, 'rgba(255,255,255,0.8)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr;
    for (let i = 0; i < 6; i++) { g.globalAlpha = 0.3 + 0.12 * i; g.fillRect(0, 10 + i * 8, 256, 3 + (i % 2) * 3); } return new THREE.CanvasTexture(c); })();
  const soft = softTex(0.05);
  const pool = (n, add, map = add ? soft : puffTex) => Array.from({ length: n }, () => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map, transparent: true, depthWrite: false, fog: !add }));
    if (add) s.material.blending = THREE.AdditiveBlending; s.userData.noAO = true; s.visible = false; scene.add(s); return s; });
  const ADD = pool(120, true), NRM = pool(320, false), STK = pool(140, false, streakTex); let ai = 0, ni = 0, sti = 0;
  const spr = (add, p, w, h, col, op, rot = 0) => { const s = add === 2 ? STK[sti++] : add ? ADD[ai++] : NRM[ni++]; if (!s) return; s.visible = true; s.position.copy(p); s.scale.set(w, h, 1); s.material.color.set(col); s.material.opacity = op; s.material.rotation = rot; };
  const smoke = (P, t, n, h, spread, col, op, seed, wind = V(1, 0, 0.3), rate = 0.12) => { for (let i = 0; i < n; i++) { const u = mod(t * rate * (0.8 + 0.4 * hsh(i, seed)) + hsh(i, seed + 1), 1);
    const p = P.clone().add(V((hsh(i, seed + 2) - 0.5) * spread * (0.4 + u), u * h, (hsh(i, seed + 3) - 0.5) * spread * (0.4 + u))).addScaledVector(wind, u * u * h * 0.4);
    const sz = spread * (0.5 + 1.4 * u) * (0.7 + 0.5 * hsh(i, seed + 4)); spr(false, p, sz, sz, col, op * Math.min(1, u * 6) * (1 - u * u), hsh(i, seed + 5) * 6 + t * 0.1); } };
  // birds: a pool of small blocky gulls/crows, each a body and two flapping wings
  const BIRDS = Array.from({ length: 24 }, (_, i) => { const g = new THREE.Group(), m = mat(i % 3 ? '#2a2826' : '#e8e6e0', { flat: false });
    at(mesh(rbox(0.09, 0.08, 0.26, 0.03), m, { cast: false }), 0, 0, 0, g); at(mesh(rbox(0.07, 0.06, 0.07, 0.02), m, { cast: false }), 0, 0.03, 0.14, g); at(mesh(box(0.02, 0.015, 0.05), mat('#c8902a'), { cast: false }), 0, 0.02, 0.19, g);
    const wings = [-1, 1].map(s => { const w = at(new THREE.Group(), 0.04 * s, 0.02, 0, g); at(mesh(box(0.22, 0.012, 0.11), m, { cast: false }), 0.11 * s, 0, 0, w); return w; });
    g.userData = { wings }; g.visible = false; g.traverse(o => { o.userData.noClip = true; }); scene.add(g); return g; });
  let bi = 0;
  const bird = (p, yaw, flap, sc = 1, pitch = 0, fold = 0) => { const b = BIRDS[bi++]; if (!b) return; b.visible = true; b.position.copy(p); b.rotation.set(pitch, yaw, 0, 'YXZ'); b.scale.setScalar(sc);
    b.userData.wings.forEach((w, i) => { const s = i ? 1 : -1; w.rotation.z = s * (fold ? -0.1 : Math.sin(flap) * 0.9); w.scale.x = fold ? 0.45 : 1; }); };

  // ================= CAST =================
  const C = {}; const CAST = [];
  const add = P => { scene.add(P.root); CAST.push(P); P.root.visible = false; return P; };
  const KEYS = ['nar', 'cutlar', 'griffin', 'pickett', 'us1', 'us2', 'us3', 'us4', 'us5', 'us6', 'us7', 'us8', 'usOff', 'rm1', 'rm2', 'rm3', 'rm4', 'rmOff', 'sea1', 'sea2', 'sea3', 'rnOff', 'kaiser'];
  for (const k of KEYS) C[k] = add(make(k));
  const SOLDIERS = ['us1', 'us2', 'us3', 'us4', 'us5', 'us6', 'us7', 'us8', 'rm1', 'rm2', 'rm3', 'rm4'];
  // each soldier's rifle-musket hangs from his right hand (arm 0), carried upright in front of the shoulder
  const MUSK = {}; for (const k of SOLDIERS) { const m = makeMusket(); m.position.set(0, -0.66, 0.19); C[k].arms[0].sh.add(m); MUSK[k] = m; }
  const PIG = makePig(); scene.add(PIG.root); PIG.root.visible = false;
  // props
  const RIFLE = makeMusket(); scene.add(RIFLE);                                   // Cutlar's rifle
  const STAFF = new THREE.Group(); { at(mesh(cyl(0.025, 0.025, 3.0, 6), mat('#6a4a2e', { flat: false })), 0, 1.5, 0, STAFF); at(mesh(new THREE.ConeGeometry(0.05, 0.14, 6), mat('#c9a640', { metal: 0.7, rough: 0.3 })), 0, 3.06, 0, STAFF); STAFF.userData.flag = at(makeFlag(TEX.us, 1.35, 0.8), 0.03, 2.55, 0, STAFF); }
  C.us1.arms[0].sh.add(STAFF); STAFF.position.set(0, -0.9, 0.2); STAFF.visible = false;
  const SHOVELS = Array.from({ length: 3 }, () => { const g = new THREE.Group(); at(mesh(cyl(0.02, 0.02, 1.1, 6), mat('#7a5a3a', { flat: false })), 0, 0.55, 0, g); at(mesh(box(0.2, 0.26, 0.02), mat('#5a5a58', { metal: 0.5, rough: 0.4 })), 0, -0.1, 0, g); scene.add(g); return g; });
  const FIELD = [0, 1, 2].map(() => { const c = makeCannon('field'); scene.add(c); return c; });
  const MARKER = new THREE.Group(); { const w = mat('#7a5e40', { flat: false });
    at(mesh(box(0.08, 0.7, 0.06), w), 0, 0.35, 0, MARKER); const top = at(mesh(box(0.46, 0.3, 0.05), w), 0, 0.62, 0.01, MARKER);
    const c = document.createElement('canvas'); c.width = 256; c.height = 160; const g = c.getContext('2d'); g.fillStyle = '#8a6a48'; g.fillRect(0, 0, 256, 160); g.fillStyle = '#2a1a10'; g.textAlign = 'center'; g.font = '700 46px "Playfair Display"'; g.fillText('THE PIG', 128, 64); g.font = 'italic 600 40px "Playfair Display"'; g.fillText('1859', 128, 120);
    const tx = new THREE.CanvasTexture(c); tx.colorSpace = THREE.SRGBColorSpace; at(mesh(new THREE.PlaneGeometry(0.44, 0.28), new THREE.MeshStandardMaterial({ map: tx, roughness: 0.9 }), { cast: false }), 0, 0.62, 0.037, MARKER);
    at(mesh(new THREE.IcosahedronGeometry(0.06, 0), mat('#b8946a')), 0.12, 0.8, 0.01, MARKER).scale.set(1.3, 1, 1);
    for (let i = 0; i < 5; i++) { const fl = at(mesh(new THREE.IcosahedronGeometry(0.05, 0), mat(i % 2 ? '#e8d8f0' : '#f4f0e4')), -0.2 + i * 0.1, 0.04, 0.12 + (i % 2) * 0.05, MARKER); }
    scene.add(MARKER); }
  const PROPS = { RIFLE, SHOVEL0: SHOVELS[0], SHOVEL1: SHOVELS[1], SHOVEL2: SHOVELS[2], FIELD0: FIELD[0], FIELD1: FIELD[1], FIELD2: FIELD[2], MARKER };

  // ================= HELPERS =================
  let PINOUT = {};
  const project = (key, p) => { camera.updateMatrixWorld(true); const s = p.clone().project(camera); PINOUT[key] = { x: (s.x * 0.5 + 0.5) * 1080, y: (-s.y * 0.5 + 0.5) * 1920, z: s.z, vis: s.z < 1 && Math.abs(s.x) < 1.05 && Math.abs(s.y) < 1.05 }; };
  const place = (P, pos, yaw = 0, sc = 1) => { P.root.visible = true; for (const l of P.legs) l.hip.visible = true; for (const a of P.arms) a.sh.visible = true; P.root.position.copy(pos); P.root.rotation.order = 'XYZ'; P.root.rotation.set(0, yaw, 0); P.root.scale.setScalar(sc); rest(P); resetLegs(P); P.body.position.z = 0; P.body.rotation.set(0, 0, 0); for (const l of P.legs) l.hip.rotation.z = 0; };
  const faceYaw = (from, to) => Math.atan2(to.x - from.x, to.z - from.z);
  const pointArm = (P, i, target) => { P.root.updateMatrixWorld(true); const sh = P.arms[i].sh, local = P.body.worldToLocal(target.clone()).sub(sh.position), d = local.length(); local.normalize(); sh.rotation.set(Math.atan2(-local.z, -local.y), 0, Math.asin(clamp(local.x, -1, 1))); return d; };
  const lookAt = (P, target, k = 1) => { P.root.updateMatrixWorld(true); const l = P.body.worldToLocal(target.clone()); const hp = P.neck.position; const ry = clamp(Math.atan2(l.x - hp.x, l.z - hp.z), -1.1, 1.1) * k, rx = clamp(-Math.atan2(l.y - hp.y - 0.25, Math.hypot(l.x - hp.x, l.z - hp.z)), -0.6, 0.6) * k; if (Number.isFinite(ry) && Number.isFinite(rx)) P.neck.rotation.set(rx, ry, 0); };
  const say = (P, t) => talk(P, amp(t));
  const handAt = (P, i, Lh = 0.54) => { P.root.updateMatrixWorld(true); return P.arms[i].sh.localToWorld(V(0, -Lh, 0)); };
  const cam = (pos, tgt, fov = 40) => { camera.userData.tgt = tgt.clone(); camSet(pos, tgt, fov); };
  const path = (K, t) => {
    const n = K.length; let i = 0; while (i < n - 2 && t >= K[i + 1][0]) i++;
    const k0 = K[Math.max(0, i - 1)], k1 = K[i], k2 = K[Math.min(n - 1, i + 1)], k3 = K[Math.min(n - 1, i + 2)];
    let u = clamp((t - k1[0]) / (k2[0] - k1[0] || 1)); if (n === 2) u = lerp(u, easeInOut(u), 0.7); else if (i === 0) u = lerp(u, u * u * (2 - u), 0.6); else if (i === n - 2) u = lerp(u, 1 - (1 - u) * (1 - u) * (1 + u), 0.6);
    const cr = (a, b, c, d) => { const u2 = u * u, u3 = u2 * u; return 0.5 * (2 * b + (-a + c) * u + (2 * a - 5 * b + 4 * c - d) * u2 + (-a + 3 * b - 3 * c + d) * u3); };
    const v = j => [0, 1, 2].map(c => cr(k0[j][c], k1[j][c], k2[j][c], k3[j][c]));
    cam(V(...v(1)), V(...v(2)), lerp(k1[3] ?? 40, k2[3] ?? 40, u));
  };
  const bumpT = (t, c, w) => Math.max(0, Math.min(1, (1 - Math.abs(t - c) / w) * 1.6));
  const STRIDE = k => 2 * HIP_H * Math.sin(0.48 * k);
  const along = (pts, t, t0, speed) => { const d = Math.max(0, (t - t0) * speed); let acc = 0;
    for (let i = 0; i < pts.length - 1; i++) { const a = V(pts[i][0], 0, pts[i][1]), b = V(pts[i + 1][0], 0, pts[i + 1][1]), l = a.distanceTo(b);
      if (d <= acc + l) { const p = a.lerp(b, (d - acc) / l); return { p, yaw: Math.atan2(b.x - pts[i][0], b.z - pts[i][1]), d, moving: true }; } acc += l; }
    const n = pts.length; return { p: V(pts[n - 1][0], 0, pts[n - 1][1]), yaw: Math.atan2(pts[n - 1][0] - pts[n - 2][0], pts[n - 1][1] - pts[n - 2][1]), d: acc, moving: false }; };
  const walkRoute = (P, pts, t, t0, speed, { k = 0.8, sc = 1, yaw: yawEnd = null } = {}) => { const w = along(pts, t, t0, speed), w2 = along(pts, t + 0.25, t0, speed), w0 = along(pts, t - 0.25, t0, speed);
    const d = w2.p.clone().sub(w0.p); let yaw = d.lengthSq() > 1e-6 ? Math.atan2(d.x, d.z) : w.yaw; if (!w.moving && yawEnd !== null) yaw = yawEnd;
    place(P, V(w.p.x, GH(w.p.x, w.p.z), w.p.z), yaw, sc);
    if (w.moving && t >= t0) { walk(P, (w.d / (STRIDE(k) * sc)) * Math.PI, k); groundSnap(P, GH(w.p.x, w.p.z)); }
    return w; };
  // a long gun held in both hands: the arms aim at two grip points, then the gun is laid through where the gloves really are
  const holdGun = (P, gun, g0, g1, butt = 0.3) => { pointArm(P, 0, g0); pointArm(P, 1, g1); const h0 = handAt(P, 0), h1 = handAt(P, 1); const ax = h1.clone().sub(h0).normalize();
    gun.visible = true; gun.position.copy(h0).addScaledVector(ax, -butt - 0.05); gun.quaternion.setFromUnitVectors(V(0, 1, 0), ax); return { muzzle: gun.position.clone().addScaledVector(ax, 1.62), ax }; };
  const latOf = yaw => V(Math.cos(yaw), 0, -Math.sin(yaw)), fwdOf = yaw => V(Math.sin(yaw), 0, Math.cos(yaw));
  const body = (P, x, y, z) => { P.root.updateMatrixWorld(true); return P.root.localToWorld(V(x, y, z)); };
  // a soldier at attention / at ease: arms down, the musket upright at the right side
  const stand = (P, t, off = 0, k = 0.3) => { arm(P, 0, 0, 0.05); arm(P, 1, 0.02 * Math.sin(t * 0.7 + off), 0.06); P.body.rotation.y = Math.sin(t * 0.5 + off) * 0.02 * k; blink(P, t, off); };
  const march = (P, t, pts, t0, speed, off = 0) => { const w = walkRoute(P, pts, t, t0, speed, { k: 0.75 }); P.arms[0].sh.rotation.set(0, 0, 0.05); return w; };
  const waveFlags = (list, t) => list.forEach((f, i) => f && f.userData.wave && f.userData.wave(t + i * 1.7));
  const waterAnim = (w, t) => { if (w && w.userData.tex) w.userData.tex.offset.set(t * 0.006, t * 0.011); };

  // ================= SHOTS =================
  const hideAll = () => {
    for (const s of [...ADD, ...NRM, ...STK]) s.visible = false; ai = ni = sti = 0; bi = 0; BIRDS.forEach(b => b.visible = false);
    for (const o of Object.values(PROPS)) o.visible = false; STAFF.visible = false; for (const k in MUSK) MUSK[k].visible = true;
    PIG.root.visible = false; SHIPS.forEach(s => s.visible = false);
    const M = S.map.userData; M.haro.geometry.setDrawRange(0, 0); M.rosario.geometry.setDrawRange(0, 0); M.islM.emissive.set('#000000'); M.islM.color.set('#d9c9a4');
    S.study.userData.sealMark.visible = false;
    PINOUT = {};
  };
  // the pig rooting in the gap it has dug in the potato rows
  const PIGP = PIG_GAP[0].clone().add(PIG_GAP[1]).multiplyScalar(0.5), PIGYAW = Math.atan2(PIG_GAP[1].x - PIG_GAP[0].x, PIG_GAP[1].z - PIG_GAP[0].z);
  const pigRooting = (t, k = 1) => { PIG.root.visible = true; pigRest(PIG); PIG.root.position.set(PIGP.x, 0, PIGP.z); PIG.root.rotation.set(0, PIGYAW + Math.sin(t * 0.6) * 0.08, 0); pigRoot(PIG, t, k); pigEars(PIG, t); pigTail(PIG, t); pigBlink(PIG, t); pigGround(PIG, GH(PIGP.x, PIGP.z)); };
  const shipsInBay = t => { const pos = [[-38, -240, 1.25], [14, -278, 1.05], [68, -252, 1.32]]; SHIPS.forEach((s, i) => { s.visible = true; s.position.set(pos[i][0], WATER_Y + Math.sin(t * 0.7 + i) * 0.08, pos[i][1]); s.rotation.set(Math.sin(t * 0.5 + i * 2) * 0.006, pos[i][2], Math.sin(t * 0.6 + i) * 0.012); s.userData.flag.userData.wave(t + i); });
    SHIPS.forEach((s, i) => { s.updateMatrixWorld(true); smoke(s.localToWorld(s.userData.funnelTop.clone()), t, 10, 14, 4, '#8a8a88', 0.32, 40 + i, V(-1, 0, 0.2), 0.05); }); };
  const cutlarHome = V(-3.1, 0, 1.0);
  // the redoubt's field guns: two in place behind the south parapet, the third hauled into the gap between them (k: 0..1)
  const gunsAt = (R0, k) => FIELD.forEach((c, i) => { c.visible = true; const p = R0.clone().add(i === 2 ? V(0, 0, -1.0 - 3.2 * k) : V(i ? 4.6 : -4.6, 0, -4.2)); c.position.set(p.x, GH(p.x, p.z), p.z); c.rotation.set(0, i === 2 ? Math.PI : Math.atan2(i ? 4.6 : -4.6, -4.2), 0); });   // each gun looks out through its embrasure
  const SHOTS = [
    // ---- 1. hook: San Juan Island, 1859. A black boar roots in a potato patch ----
    ['hook', 0, 2.95, t => {
      useSet('island'); look(L.MORN, { focus: V(2, 0, 3), size: 14 });
      pigRooting(t);
      const f = fwdOf(PIGYAW), r = latOf(PIGYAW), P0 = PIGP.clone(); const u = range(t, 0, 2.95);
      cam(P0.clone().addScaledVector(f, lerp(3.4, 2.7, ease(u))).addScaledVector(r, lerp(1.3, 0.9, u)).setY(lerp(1.35, 1.15, u)), P0.clone().addScaledVector(f, 0.1).setY(0.32), 34);
      waveFlags(S.island.userData.flags, t);
    }],
    // ---- 2. the stakes: the US Army camp on the ridge, a British frigate in Griffin Bay ----
    ['standoff', 2.95, 5.35, t => {
      useSet('island'); look(L.HAZE, { focus: V(18, 0, -40), size: 40 });
      shipsInBay(t); waveFlags(S.island.userData.flags, t); waterAnim(S.island.userData.water, t);
      path([[2.95, [37, 3.4, -12.5], [20, 4, -140], 40], [5.35, [36.2, 3.1, -14.5], [20, 4, -140], 40]], t);
      const fl = S.island.userData.flags[1]; fl.updateMatrixWorld(true); project('usflag', fl.localToWorld(V(1.4, 0.4, 0))); project('ship', SHIPS[0].localToWorld(V(0, 45, 0)));
      // sentries by the flagstaff
      [[C.us2, 30.4, -25.2], [C.us3, 34.1, -25.6]].forEach(([P, x, z], i) => { place(P, V(x, GH(x, z), z), Math.PI + 0.2); stand(P, t, i); });
    }],
    // ---- 3. the farm, 15 June 1859: Lyman Cutlar comes out of his cabin and sees the pig in his potatoes ----
    ['farm', 5.35, 9.45, t => {
      useSet('island'); look(L.MORN, { focus: V(0, 0, 1), size: 16 });
      pigRooting(t); waveFlags(S.island.userData.flags, t);
      const w = walkRoute(C.cutlar, [[-4.3, 0.2], [-3.8, 0.55], [cutlarHome.x, cutlarHome.z]], t, 5.75, 1.05, { yaw: faceYaw(cutlarHome, PIGP) });
      const P = C.cutlar; const lf = fwdOf(P.root.rotation.y), lr = latOf(P.root.rotation.y);
      // carrying the rifle across his body (low port)
      holdGun(P, RIFLE, body(P, -0.14, 0.92, 0.32), body(P, 0.2, 1.18, 0.4), 0.25);
      const seen = range(t, 7.4, 7.9); lookAt(P, PIGP.clone().setY(0.5), seen); brows(P, 0, range(t, 8.3, 8.9)); blink(P, t, 0.4);
      path([[5.35, [4.6, 1.55, 4.3], [-3.4, 0.9, 0.7], 38], [7.4, [4.2, 1.5, 3.6], [-3.3, 1.1, 0.8], 34], [9.45, [3.4, 1.45, 2.5], [-3.2, 1.35, 0.9], 30]], t);
    }],
    // ---- 4. "Angry, he shot it": the rifle comes up, a puff of smoke, birds burst from the firs (the pig is not shown) ----
    ['shot', 9.45, 11.1, t => {
      useSet('island'); look(L.MORN, { focus: V(-3, 0, 1), size: 14 });
      const up = easeInOut(range(t, 9.6, 10.1)), kick = t > 10.26 ? Math.exp(-(t - 10.26) * 9) : 0;
      // a rifleman's stance: as the rifle comes up he turns side-on, left shoulder toward the pig, and twists back into the aim
      const P = C.cutlar, yaw = faceYaw(cutlarHome, PIGP); place(P, cutlarHome.clone().setY(GH(cutlarHome.x, cutlarHome.z)), yaw - 1.25 * up);
      P.body.rotation.x = -0.05 * up - 0.06 * kick; P.body.rotation.y = 0.2 * up; P.root.updateMatrixWorld(true);
      // the aim line starts at his right shoulder pocket, a little up and in (where the butt sits), and runs straight to the pig;
      // each straight arm (0.54 m to the glove) meets the line ahead of its shoulder: the right hand at the wrist of the stock,
      // the left hand further out under the fore-end
      const S0 = P.arms[0].sh.getWorldPosition(V(0, 0, 0)), S1 = P.arms[1].sh.getWorldPosition(V(0, 0, 0));
      const Q = S0.clone().lerp(S1, 0.15).add(V(0, 0.07, 0)), d = PIGP.clone().setY(GH(PIGP.x, PIGP.z) + 0.3).sub(Q).normalize();
      const onLine = (S, far) => { const w = Q.clone().sub(S), b = w.dot(d), disc = b * b - (w.lengthSq() - 0.54 * 0.54), r = Math.sqrt(Math.max(0, disc)); return Q.clone().addScaledVector(d, far ? -b + r : -b - r); };
      const g0 = body(P, -0.14, 0.92, 0.32).lerp(onLine(S0, true), up), g1 = body(P, 0.2, 1.18, 0.4).lerp(onLine(S1, true), up);
      const { muzzle, ax } = holdGun(P, RIFLE, g0, g1, 0.25); lookAt(P, PIGP.clone().setY(0.4), 1); brows(P, 0, 1); frown(P);
      if (t > 10.26) { const k = range(t, 10.26, 11.1); for (let i = 0; i < 9; i++) { const u = (i + 1) / 9; const p = muzzle.clone().addScaledVector(ax, 0.2 + u * 1.4 * (0.3 + k)).add(V(0, k * 0.5 * u + 0.05, 0)); const sz = (0.25 + u * 0.6) * (0.5 + k * 1.4); spr(false, p, sz, sz, '#eeeae2', 0.75 * (1 - k * 0.7) * (1 - u * 0.4), i); }
        const fk = Math.exp(-(t - 10.26) * 30); if (fk > 0.02) spr(true, muzzle.clone().addScaledVector(ax, 0.1), 0.7 * fk + 0.2, 0.7 * fk + 0.2, '#ffd890', fk); }
      // birds scattering out of the firs behind him
      const rt = latOf(yaw).negate(), fw = fwdOf(yaw), src = cutlarHome.clone().addScaledVector(rt, -14).addScaledVector(fw, -2);
      if (t > 10.32) { const R = rng(4); for (let i = 0; i < 16; i++) { const u = t - 10.32 - R() * 0.12; const a = R() * Math.PI * 2, sp = 2.5 + R() * 2.5; if (u < 0) continue;
        const p = V(src.x + Math.cos(a) * (1 + sp * u), 4 + R() * 3 + u * (3 + R() * 2), src.z + Math.sin(a) * (1 + sp * u)); bird(p, Math.atan2(Math.cos(a), Math.sin(a)), t * 28 + i, 1.4); } }
      const c0 = cutlarHome.clone().addScaledVector(fw, 2.0).addScaledVector(rt, 6.4).setY(1.5), c1 = cutlarHome.clone().addScaledVector(fw, 1.9).addScaledVector(rt, 5.9).setY(1.45), tg = cutlarHome.clone().addScaledVector(fw, 0.8).setY(1.1);
      path([[9.45, c0.toArray(), tg.toArray(), 40], [11.1, c1.toArray(), tg.toArray(), 40]], t);
    }],
    // ---- 5. the pig belonged to the Hudson's Bay Company: the company's sign, its farm, its flag; its manager sets off ----
    ['hbc', 11.1, 13.0, t => {
      useSet('island'); look(L.DAY, { focus: V(18, 0, 18), size: 30 }); waveFlags(S.island.userData.flags, t);
      path([[11.1, [2.9, 1.5, 6.7], [18, 2.2, 21], 38], [13.0, [3.6, 1.6, 7.1], [19, 2.4, 22], 38]], t);
      walkRoute(C.griffin, [[20.5, 19.5], [14.5, 14.0]], t, 10.5, 0.95);
      blink(C.griffin, t, 0.3);
    }],
    // ---- 6. the argument: Griffin, the company's man, confronts Cutlar outside the cabin ----
    ['argue', 13.0, 15.0, t => {
      useSet('island'); look(L.DAY, { focus: V(-1, 0, -2), size: 14 }); waveFlags(S.island.userData.flags, t);
      const A = V(-0.95, 0, -2.25), B = V(0.25, 0, -2.0);
      place(C.cutlar, A.clone().setY(GH(A.x, A.z)), faceYaw(A, B)); place(C.griffin, B.clone().setY(GH(B.x, B.z)), faceYaw(B, A));
      lookAt(C.cutlar, body(C.griffin, 0, 1.6, 0), 1); lookAt(C.griffin, body(C.cutlar, 0, 1.6, 0), 1); blink(C.cutlar, t, 0.2); blink(C.griffin, t, 1.3);
      // Griffin points at the patch, then holds out his hand (pay up); Cutlar folds his arms
      const pt = bumpT(t, 13.5, 0.55), dem = range(t, 13.9, 14.3); pointArm(C.griffin, 1, body(C.griffin, 0.9, 1.45, 0.6).lerp(V(2, 1.0, 2.5), 0.4)); if (pt < 0.01) arm(C.griffin, 1, -0.2, 0.15);
      if (dem > 0) arm(C.griffin, 0, -1.1 * dem, 0.12); brows(C.griffin, 0.3, 0.6); frown(C.griffin);
      pointArm(C.cutlar, 0, body(C.cutlar, 0.05, 1.15, 0.33)); pointArm(C.cutlar, 1, body(C.cutlar, -0.05, 1.2, 0.36)); brows(C.cutlar, 0, 0.8); frown(C.cutlar);
      RIFLE.visible = true; RIFLE.position.set(-7.0, 0, -0.82); RIFLE.rotation.set(-0.12, 0, 0);
      path([[13.0, [-0.45, 1.65, -8.8], [-0.35, 1.3, -2.1], 38], [15.0, [-0.35, 1.65, -8.0], [-0.35, 1.35, -2.1], 38]], t);
    }],
    // ---- 7. the map: Vancouver Island (British) and Washington Territory (American); the two claimed lines ----
    ['map', 15.0, 21.6, t => {
      useSet('map'); look(L.MAP, { focus: V(0, 0, 0), size: 160 });
      const M = S.map.userData, u = range(t, 15.0, 21.6);
      path([[15.0, [-12, 205, 34], [-12, 0, -4], 40], [17.4, [-8, 170, 30], [-8, 0, -3], 40], [21.6, [-4, 140, 26], [-4, 0, -2], 40]], t);
      const hk = easeInOut(range(t, 18.6, 19.8)), rk = easeInOut(range(t, 19.5, 20.7));
      M.haro.geometry.setDrawRange(0, Math.floor(M.haroIdx * hk / 3) * 3); M.rosario.geometry.setDrawRange(0, Math.floor(M.rosIdx * rk / 3) * 3);
      const pulse = t > 16.8 ? 0.5 + 0.5 * Math.sin((t - 16.8) * 5) : 0; M.islM.emissive.set('#7a3a1a'); M.islM.emissiveIntensity = 0.35 * pulse * range(t, 16.8, 17.2);
      for (const k of ['vanisle', 'wash', 'sanjuan', 'haro', 'rosario']) project(k, MAPPINS[k]);
    }],
    // ---- 8. 27 July 1859: Captain Pickett's company of the 9th Infantry comes ashore and marches up from the company wharf ----
    ['landing', 21.6, 23.5, t => {
      useSet('island'); look(L.DAY, { focus: V(12, 0, -34), size: 24 }); waveFlags(S.island.userData.flags, t); waterAnim(S.island.userData.water, t);
      shipsInBay(t); SHIPS.forEach((s, i) => { if (i) s.visible = false; });
      const col = [['pickett', 0, 0], ['us1', -0.6, -1.6], ['us2', 0.6, -1.6], ['us3', -0.6, -3.0], ['us4', 0.6, -3.0], ['us5', -0.6, -4.4], ['us6', 0.6, -4.4], ['us7', -0.6, -5.8], ['us8', 0.6, -5.8]];
      const x0 = WHARF.x - 1.0, z0 = WHARF.z + 10.7;
      col.forEach(([k, dx, dz], i) => { const P = C[k]; march(P, t, [[x0 + dx, z0 + dz - 4], [x0 + dx, z0 + dz + 10]], 20.3, 1.25, i); blink(P, t, i * 0.7); lookAt(P, body(P, 0, 1.6, 3), 0.3); });
      STAFF.visible = true; MUSK.us1.visible = false; STAFF.userData.flag.userData.wave(t); C.us1.arms[0].sh.rotation.set(-0.15, 0, 0.05);
      path([[21.6, [x0 + 3.2, 1.0, z0 + 10.5], [x0 - 0.5, 1.2, z0 - 4], 38], [23.5, [x0 + 2.9, 1.05, z0 + 11.8], [x0 - 0.5, 1.3, z0 - 2], 38]], t);
      const ground = GH(x0 + 3.2, z0 + 10.5); camera.position.y += ground; camera.lookAt(camera.userData.tgt.clone().setY(camera.userData.tgt.y + ground - 0.4)); camera.updateMatrixWorld(true);
    }],
    // ---- 9. British warships: Captain Hornby's steam frigates lie in Griffin Bay ----
    ['ships', 23.5, 25.95, t => {
      useSet('island'); look(L.HAZE, { focus: V(20, 0, -120), size: 90 }); waterAnim(S.island.userData.water, t); waveFlags(S.island.userData.flags, t);
      shipsInBay(t);
      path([[23.5, [-6, 1.2, -45], [12, 10, -255], 48], [25.95, [2, 1.35, -47], [14, 11, -255], 46]], t);
      // gulls over the water
      for (let i = 0; i < 6; i++) { const a = t * (0.4 + i * 0.05) + i * 1.3; bird(V(6 + Math.cos(a) * (14 + i * 3), 9 + i * 1.1 + Math.sin(a * 2) * 0.4, -110 + Math.sin(a) * 12), a + Math.PI / 2, t * 9 + i * 2, 2.2); }
    }],
    // ---- 10. for months both sides prepared: US soldiers dig the redoubt on the ridge and haul up the guns ----
    ['redoubt', 25.95, 28.65, t => {
      useSet('island'); look(L.DAY, { focus: REDOUBT, size: 20 }); waveFlags(S.island.userData.flags, t); waterAnim(S.island.userData.water, t);
      const R0 = REDOUBT.clone().setY(GH(REDOUBT.x, REDOUBT.z)), spoil = R0.clone().add(V(-4.5, 0, 1.5));
      // three men shovelling earth onto the spoil heap
      [['us3', -1.8, 0.15], ['us4', 1.35, -1.45], ['us5', 0.75, 1.75]].forEach(([k, dx, dz], i) => { const P = C[k], p = spoil.clone().add(V(dx, 0, dz)); place(P, V(p.x, GH(p.x, p.z), p.z), faceYaw(p, spoil)); MUSK[k].visible = false;
        const ph = (t * 1.25 + i * 0.37) % 1, dig = ph < 0.5 ? ease(ph * 2) : 1 - ease((ph - 0.5) * 2); crouch(P, 0.35 + 0.35 * dig, 0.25 + 0.35 * dig); groundSnap(P, GH(p.x, p.z));
        const f = fwdOf(P.root.rotation.y); const blade = p.clone().addScaledVector(f, 0.75 + 0.15 * dig).setY(GH(p.x, p.z) + 0.25 + 0.55 * (1 - dig));
        const top = blade.clone().addScaledVector(f, -0.42).add(V(0, 0.75, 0)); pointArm(P, 0, top); pointArm(P, 1, top.clone().lerp(blade, 0.45));
        const h0 = handAt(P, 0), h1 = handAt(P, 1), ax = h0.clone().sub(h1).normalize(); const S0 = SHOVELS[i]; S0.visible = true; S0.position.copy(h0).addScaledVector(ax, 0.06 - 1.1); S0.quaternion.setFromUnitVectors(V(0, 1, 0), ax); blink(P, t, i); });
      // two field guns in place behind the parapet; a third hauled up by its crew
      gunsAt(R0, easeInOut(range(t, 25.95, 28.65)));
      const g2 = FIELD[2]; g2.updateMatrixWorld(true);
      [['us6', -0.56], ['us7', 0.56]].forEach(([k, dx], i) => { const P = C[k]; MUSK[k].visible = false; const p = g2.localToWorld(V(dx, 0, -2.55)); const pushing = t < 28.2;
        place(P, V(p.x, GH(p.x, p.z), p.z), g2.rotation.y); if (pushing) { walk(P, (t - 25.95) * 4.2 + i * Math.PI, 0.45); groundSnap(P, GH(p.x, p.z)); } P.body.rotation.x = 0.3;
        const trail = g2.localToWorld(V(dx * 0.35, 0.36, -2.0)); pointArm(P, 0, trail); pointArm(P, 1, trail.clone().add(V(0, 0.08, 0))); blink(P, t, i + 2); });
      place(C.pickett, R0.clone().add(V(4.6, 0, 3.0)).setY(GH(R0.x + 4.6, R0.z + 3)), faceYaw(V(4.6, 0, 3), V(-1, 0, -1))); arm(C.pickett, 0, 0.15, 0.25); arm(C.pickett, 1, 0.15, 0.25); lookAt(C.pickett, spoil.clone().setY(R0.y + 0.6), 0.8); blink(C.pickett, t, 1.1);
      path([[25.95, [R0.x + 8.5, R0.y + 5.0, R0.z + 8.0], [R0.x - 1.8, R0.y + 0.3, R0.z - 1.5], 40], [28.65, [R0.x + 7.2, R0.y + 4.2, R0.z + 8.6], [R0.x - 2.0, R0.y + 0.4, R0.z - 1.2], 40]], t);
    }],
    // ---- 11. a war between two nations: on a British frigate's deck, Royal Marines and seamen stand by the guns ----
    ['deck', 28.65, 31.45, t => {
      useSet('deck'); look(L.HAZE, { focus: V(0, 0, 0), size: 20 }); const U = S.deck.userData; waterAnim(U.water, t); U.flag.userData.wave(t); U.ship2.userData.flag.userData.wave(t + 3);
      U.ship2.updateMatrixWorld(true); smoke(U.ship2.localToWorld(U.ship2.userData.funnelTop.clone()), t, 10, 14, 4, '#8a8a88', 0.3, 77, V(-1, 0, 0.2), 0.05);
      ['rm1', 'rm2', 'rm3', 'rm4'].forEach((k, i) => { const P = C[k]; place(P, V(0.6, 0, -6.4 + i * 1.25), -Math.PI / 2); stand(P, t, i * 1.3); lookAt(P, V(-10, 1.6, -6.4 + i * 1.25), 0.4); });
      [['sea1', 3.0, -6.0], ['sea2', 3.0, -2.0], ['sea3', 1.15, 2.0]].forEach(([k, x, z], i) => { const P = C[k]; place(P, V(x, 0, z), i === 2 ? Math.PI / 2 : Math.PI / 2 + 0.6 * (i ? -1 : 1)); arm(P, 0, -0.15, 0.08); arm(P, 1, -0.15, 0.08); lookAt(P, V(30, 1.5, z), 0.5); blink(P, t, i * 0.8); });
      place(C.rnOff, V(2.95, 0, 6.0), Math.PI / 2 + 0.2); arm(C.rnOff, 0, 0.32, 0.12); arm(C.rnOff, 1, 0.32, 0.12); lookAt(C.rnOff, V(60, 3, 0), 0.8); blink(C.rnOff, t, 0.5);
      path([[28.65, [-3.1, 1.8, 0.6], [1.0, 1.35, -3.2], 40], [31.45, [-3.0, 1.7, -1.6], [1.0, 1.35, -4.0], 40]], t);
    }],
    // ---- 12. "Not a single shot was fired": along the barrel of a gun in the redoubt; a bird lands on the muzzle ----
    ['cannon', 31.45, 35.2, t => {
      useSet('island'); look(L.DAY, { focus: REDOUBT, size: 20 }); waveFlags(S.island.userData.flags, t); waterAnim(S.island.userData.water, t); shipsInBay(t);
      const R0 = REDOUBT.clone().setY(GH(REDOUBT.x, REDOUBT.z));
      gunsAt(R0, 1); const g = FIELD[1]; g.updateMatrixWorld(true); const mz = g.localToWorld(g.userData.muzzle.clone()), br = g.localToWorld(V(0, 0.86, -0.5));
      const u = easeInOut(range(t, 31.45, 35.2));
      const ds = V(14, 0, -278).sub(mz).setY(0).normalize();   // from the muzzle toward the frigates: the camera looks past the gun at them
      cam(mz.clone().addScaledVector(ds, -lerp(4.3, 3.5, u)).add(V(0, lerp(1.45, 1.3, u), 0)), mz.clone().addScaledVector(ds, 3).add(V(0, 0.6, 0)), 42);
      // the bird glides in and lands on the muzzle, then folds its wings and looks around
      const land = 34.15, perch = mz.clone().add(V(0, 0.14, 0.05));
      if (t > 32.9) { const k = range(t, 32.9, land), e = easeOut(k); const p = perch.clone().add(V(2.4 * (1 - e), 1.8 * (1 - e) * (1 - e) + 0.1 * Math.sin(k * Math.PI), -3 * (1 - e)));
        bird(p, t < land ? Math.atan2(-2.4, 3) + Math.PI : Math.PI * 0.2 + Math.sin(t * 2) * 0.4, t < land ? t * 26 : 0, 0.5, t < land ? -0.2 * (1 - k) : 0, t >= land + 0.15 ? 1 : 0); }
      // two men at ease by the guns, in the background
      [['us4', -6.4, -1.8], ['us7', 6.6, -1.6]].forEach(([k, dx, dz], i) => { const P = C[k], p = R0.clone().add(V(dx, 0, dz)); place(P, V(p.x, GH(p.x, p.z), p.z), Math.PI + 0.3 - i * 0.6); stand(P, t, i); });
    }],
    // ---- 13. the dispute settled peacefully: joint occupation. At English Camp a US officer and a Royal Marines officer shake hands ----
    ['peace', 35.2, 39.0, t => {
      useSet('garrison'); look(L.DAY, { focus: V(0, 0, -2), size: 20 }); const U = S.garrison.userData; waveFlags([U.flag], t); waterAnim(U.water, t);
      const meet = 36.6, A = V(-0.38, 0, 0.2), B = V(0.38, 0, 0.2);
      walkRoute(C.rmOff, [[-2.6, 0.2], [A.x, A.z]], t, 35.2, 0.95, { yaw: Math.PI / 2 }); walkRoute(C.usOff, [[2.8, 0.2], [B.x, B.z]], t, 35.2, 1.0, { yaw: -Math.PI / 2 });
      const k = range(t, meet - 0.1, meet + 0.4), pump = t > meet + 0.4 && t < 38.2 ? Math.sin((t - meet) * 13) * 0.035 : 0;
      if (k > 0) { for (const P of [C.rmOff, C.usOff]) { const hp = V(P === C.rmOff ? -0.1 : 0.1, 1.1 + pump, 0.2); const h0 = handAt(P, 0); P.arms[0].sh.rotation.set(0, 0, 0); pointArm(P, 0, hp); const ex = P.arms[0].sh.rotation.clone(); P.arms[0].sh.rotation.set(lerp(-0.0, ex.x, ease(k)), 0, lerp(0.06 * P.arms[0].s, ex.z, ease(k))); } }
      lookAt(C.rmOff, body(C.usOff, 0, 1.65, 0), 0.9); lookAt(C.usOff, body(C.rmOff, 0, 1.65, 0), 0.9); blink(C.rmOff, t, 0.2); blink(C.usOff, t, 1.1);
      ['rm1', 'rm2', 'rm3'].forEach((kk, i) => { const P = C[kk]; place(P, V(-5.2 + i * 1.3, 0, -3.2), 0); stand(P, t, i); lookAt(P, V(0, 1.5, 0.2), 0.5); });
      path([[35.2, [1.3, 1.75, 8.4], [0, 1.5, -0.4], 38], [39.0, [0.7, 1.7, 7.2], [0, 1.5, -0.2], 36]], t);
    }],
    // ---- 14. Berlin, 21 October 1872: Kaiser Wilhelm I signs the arbitration award ----
    ['kaiser', 39.0, 41.3, t => {
      useSet('study'); look(L.STUDY, { focus: V(0, 0.9, 0), size: 6 });
      const P = C.kaiser, seat = V(DESK.x, 0, DESK.z - 0.9); place(P, seat, 0); sit(P, 0.55); P.body.rotation.x = 0.24;
      const docP = V(DESK.x + 0.05, 0.96, DESK.z - 0.22), wr = 0.05; const sg = range(t, 39.4, 40.9), wob = Math.sin(t * 19) * 0.012 * (sg > 0 && sg < 1 ? 1 : 0);
      const pen = docP.clone().add(V(-0.12 + 0.24 * sg + wob, 0.07 + (sg > 0 && sg < 1 ? 0 : 0.05), Math.sin(t * 13) * wr * 0.3 * (sg > 0 && sg < 1 ? 1 : 0)));
      pointArm(P, 0, pen); pointArm(P, 1, docP.clone().add(V(0.32, 0.08, 0.05))); lookAt(P, docP, 0.55); blink(P, t, 0.4); brows(P, 0.1, 0);
      const Q = S.study.userData.quill; Q.parent.updateMatrixWorld(true); const h = handAt(P, 0, 0.6); Q.position.copy(Q.parent.worldToLocal(h.clone())); Q.rotation.set(0.5, 0, -0.4);
      path([[39.0, [1.6, 1.4, 1.8], [-0.05, 1.35, -0.8], 38], [41.3, [1.3, 1.38, 1.5], [-0.05, 1.35, -0.8], 36]], t);
    }],
    // ---- 15. the award: the Haro line becomes the border; San Juan Island goes to the United States ----
    ['award', 41.3, 43.2, t => {
      useSet('map'); look(L.MAP, { focus: V(0, 0, 0), size: 160 });
      const M = S.map.userData; M.haro.geometry.setDrawRange(0, M.haroIdx); M.rosario.geometry.setDrawRange(0, Math.floor(M.rosIdx * (1 - range(t, 41.4, 41.9)) / 3) * 3);
      const k = range(t, 41.6, 42.3); M.islM.color.set('#d9c9a4').lerp(new THREE.Color('#7a9ad8'), k); M.islM.emissive.set('#2a4aa0'); M.islM.emissiveIntensity = 0.3 * k;
      path([[41.3, [-4, 100, 20], [-4, 0, 1], 40], [43.2, [-4, 84, 17], [-4, 0, 1], 40]], t);
      project('sanjuan2', MAPPINS.sanjuan);
    }],
    // ---- 16. the narrator at the potato patch: "the only casualty of the entire Pig War?" ----
    ['nar', 43.2, 45.8, t => {
      useSet('island'); look(L.GOLD, { focus: V(1, 0, -1), size: 14 }); waveFlags(S.island.userData.flags, t);
      const N = V(1.9, 0, -2.35); place(C.nar, N, Math.PI + 0.12); say(C.nar, t); blink(C.nar, t, 0.6); lookAt(C.nar, camera.position, 0.85);
      const op = bumpT(t, 44.0, 0.8), sh = bumpT(t, 45.0, 0.5); arm(C.nar, 0, -0.45 * op - 0.25 * sh - 0.05, 0.06 + 0.5 * op + 0.6 * sh); arm(C.nar, 1, -0.4 * op - 0.25 * sh - 0.05, 0.06 + 0.45 * op + 0.6 * sh); brows(C.nar, 0.5 * sh, 0);
      path([[43.2, [2.3, 1.6, -7.4], [1.9, 1.3, -2.3], 40], [45.8, [2.2, 1.55, -6.6], [1.9, 1.35, -2.3], 40]], t);
    }],
    // ---- 17. the end: a little marker in the potato patch at sunset ----
    ['end', 45.8, 48.6, t => {
      useSet('island'); look(L.GOLD, { focus: V(2, 0, 3), size: 14 }); waveFlags(S.island.userData.flags, t);
      MARKER.visible = true; MARKER.position.set(PIGP.x, GH(PIGP.x, PIGP.z), PIGP.z); MARKER.rotation.set(0, -0.5, 0);
      const f = V(Math.sin(-0.5), 0, Math.cos(-0.5)); const u = range(t, 45.8, 48.6);
      cam(MARKER.position.clone().addScaledVector(f, lerp(3.6, 2.8, easeOut(u))).add(V(0.3, lerp(0.95, 1.0, u), 0)), MARKER.position.clone().add(V(0, 1.15, 0)), 36);
    }],
  ];

  const applyShot = (sh, t) => {
    CAST.forEach(P => { P.root.visible = false; P.root.scale.setScalar(1); P.root.rotation.order = 'XYZ'; });
    hideAll();
    sh[3](t);
    // faces: nobody but the narrator speaks; the argument is angry, the handshake friendly, the soldiers stern
    const name = sh[0], happy = { peace: [C.rmOff, C.usOff], hbc: [] }[name] || [];
    CAST.forEach(P => { if (P === C.nar || !P.root.visible) return; if (happy.includes(P)) return; if (name === 'argue' || name === 'shot') return; neutral(P); });
    if (window.CAM) cam(V(...window.CAM[0]), V(...window.CAM[1]), window.CAM[2] || 40);
    sky.position.copy(camera.position); skyMat.uniforms.ctime.value = t;
  };
  window.renderFrame = tIn => {
    const t = Math.min(tIn, DURATION - 1 / FPS);
    const i = SHOTS.findIndex(s => t >= s[1] && t < s[2]), sh = SHOTS[Math.max(0, i)];
    const hard = ['shot', 'map', 'landing', 'ships', 'award'].includes(sh[0]);
    const prevShot = !hard && i > 0 && t < sh[1] + DISSOLVE ? SHOTS[i - 1] : null;
    if (prevShot) { applyShot(prevShot, t); composer.render(); prevCtx.clearRect(0, 0, 1080, 1920); prevCtx.drawImage(renderer.domElement, 0, 0); prevCanvas.style.opacity = 1 - ease(range(t, sh[1], sh[1] + DISSOLVE)); }
    else prevCanvas.style.opacity = 0;
    applyShot(sh, t);
    composer.render();
    updateOverlay(t, PINOUT);
  };
  window.overlayEvents = overlayEvents;
  window.DBG = { S, C, camera, SHOTS, PROPS, ANIMALS: { pig: PIG.root } };
  window.DURATION = DURATION;
  window.renderFrame(0);
  window.ready = true;
}
init().catch(e => { console.error(e); window.initError = String(e && e.stack || e); });
