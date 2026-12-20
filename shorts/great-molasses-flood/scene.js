// "The Great Molasses Flood" (Boston, 15 January 1919), a vertical low-poly documentary Short.
// Every frame is a pure function of time. Only the narrator's mouth follows the narration; nobody else opens their mouth.
import { THREE, clamp, lerp, range, ease, easeOut, easeInOut, rng, V, mat, mesh, box, cyl, at, createRenderer } from './engine.js';
import { rest, arm, talk, blink, brows, walk, run, resetLegs, groundSnap, crouch, neutral, frown, HIP_H } from './blocky.js';
import { make } from './cast.js';
import { makeHorse, horsePose, makeWagon } from './horse.js';
import { buildSets, S, H, TANK, TANK_R, TANK_H, NPAN, EL_Y, HOUSE, FIREHOUSE, SHED, setFlood, floodH, makeElCar, makePail, makeBrush, makeShovel, makeBarrel } from './sets.js';
import { initOverlay, updateOverlay, setCaptions, overlayEvents } from './overlay.js';

const FPS = 30, DURATION = 50.6, DISSOLVE = 0.3;
const q = new URLSearchParams(location.search);
const { renderer, scene, camera, composer, camSet } = createRenderer({ ao: q.get('ao') !== '0', fov: 40 });
document.getElementById('stage').prepend(renderer.domElement);
const prevCanvas = document.getElementById('prev'), prevCtx = prevCanvas.getContext('2d');
let AMP = [];
const amp = t => AMP[Math.min(AMP.length - 1, Math.max(0, Math.round(t * FPS)))] || 0;
const mod = (a, n) => ((a % n) + n) % n;
const hsh = (i, k = 0) => { const h = Math.sin(i * 127.1 + k * 311.7 + 0.5) * 43758.5453; return h - Math.floor(h); };

async function init() {
  for (const f of ['500 40px Rubik', '700 40px Rubik', '700 40px "Playfair Display"', '800 40px "Playfair Display"', 'italic 600 40px "Playfair Display"', 'italic 700 40px "Playfair Display"']) await document.fonts.load(f);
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
    uniforms: { top: { value: new THREE.Color('#000') }, mid: { value: new THREE.Color('#000') }, bottom: { value: new THREE.Color('#000') }, glowDir: { value: V(0, 0, -1) }, glowC: { value: new THREE.Color('#000') }, clouds: { value: 0 }, cloudC: { value: new THREE.Color('#fff') }, cloudS: { value: new THREE.Color('#999') }, ctime: { value: 0 } },
    vertexShader: 'varying vec3 vp; void main(){ vp = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }',
    fragmentShader: `uniform vec3 top; uniform vec3 mid; uniform vec3 bottom; uniform vec3 glowDir; uniform vec3 glowC; uniform float clouds; uniform vec3 cloudC; uniform vec3 cloudS; uniform float ctime; varying vec3 vp;
      float h2(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
      float n2(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h2(i), h2(i + vec2(1.0, 0.0)), f.x), mix(h2(i + vec2(0.0, 1.0)), h2(i + vec2(1.0, 1.0)), f.x), f.y); }
      float fbm(vec2 p){ float s = 0.0, a = 0.5; for (int i = 0; i < 5; i++) { s += a * n2(p); p = p * 2.03 + vec2(1.7, 9.2); a *= 0.5; } return s; }
      void main(){ float y = vp.y; vec3 c = y > 0.0 ? mix(mid, top, smoothstep(0.0, 0.55, y)) : mix(mid, bottom, smoothstep(0.0, -0.3, y));
        float s = max(0.0, dot(normalize(vp), normalize(glowDir))); c += glowC * (pow(s, 3.0) * 0.9 + pow(s, 14.0) * 0.6) * smoothstep(-0.1, 0.25, y + 0.15);
        if (clouds > 0.0 && y > 0.0) { vec2 uv = vp.xz / (y + 0.08) * 0.75 + vec2(ctime * 0.004, ctime * 0.0015); float d = fbm(uv) * 0.8 + fbm(uv * 0.35 + 3.1) * 0.35;
          float th = 0.86 - 0.4 * clouds, cov = smoothstep(th, th + 0.07, d) * smoothstep(0.0, 0.1, y);
          vec2 sd = normalize(glowDir.xz + vec2(1e-4)); float lit = clamp(0.62 + (fbm(uv - sd * 0.1) - fbm(uv + sd * 0.1)) * 3.5 + (d - th) * 1.6, 0.0, 1.0);
          vec3 cc = mix(cloudS, cloudC, lit); cc = mix(cc, mid, smoothstep(0.2, 0.0, y) * 0.45); c = mix(c, cc, cov); }
        gl_FragColor = vec4(c, 1.0); }` });
  const sky = new THREE.Mesh(new THREE.SphereGeometry(3000, 32, 16), skyMat); sky.renderOrder = -10; sky.frustumCulled = false; sky.userData.noAO = true; scene.add(sky);
  const env = ({ top = '#000', mid = '#000', bottom = '#000', fog = null, hemiC = ['#ffffff', '#444444', 0.5], keyC = ['#ffffff', 2], dir = V(0.4, 1, 0.3), focus = V(0, 0, 0), size = 30, exposure = 1, ao = true, near = 0.05, far = 3000, glowC = '#000', glowDir = V(0, 0.1, -1), clouds = 0, cloudC = '#ffffff', cloudS = '#a0aab8' }) => {
    camera.near = near; camera.far = far; camera.updateProjectionMatrix(); sky.scale.setScalar((far * 0.8) / 3000);
    skyMat.uniforms.top.value.set(top); skyMat.uniforms.mid.value.set(mid); skyMat.uniforms.bottom.value.set(bottom); skyMat.uniforms.glowDir.value.copy(glowDir).normalize(); skyMat.uniforms.glowC.value.set(glowC); skyMat.uniforms.clouds.value = clouds; skyMat.uniforms.cloudC.value.set(cloudC); skyMat.uniforms.cloudS.value.set(cloudS);
    if (fog) { if (!scene.fog) scene.fog = new THREE.Fog('#000', 1, 2); scene.fog.color.set(fog[0]); scene.fog.near = fog[1]; scene.fog.far = fog[2]; } else scene.fog = null;
    hemi.color.set(hemiC[0]); hemi.groundColor.set(hemiC[1]); hemi.intensity = hemiC[2];
    key.color.set(keyC[0]); key.intensity = keyC[1]; key.visible = keyC[1] > 0;
    key.target.position.copy(focus); key.position.copy(focus).addScaledVector(dir.clone().normalize(), 400);
    const c = key.shadow.camera; c.left = -size; c.right = size; c.top = size; c.bottom = -size; c.near = 1; c.far = 900; c.updateProjectionMatrix();
    renderer.toneMappingExposure = exposure;
    if (composer.aoPass) composer.aoPass.enabled = ao;
  };
  // a clear, cold January noon (the thermometer had climbed to about 40°F), a hazier afternoon, dusk, and a grey morning weeks later
  const SUN = V(0.78, 0.5, 0.3);
  const L = {
    NOON: { top: '#4a7cb4', mid: '#c6d2dc', bottom: '#8a9096', fog: ['#c2ccd4', 90, 1500], hemiC: ['#e8eef4', '#6a6458', 1.25], keyC: ['#fff0dc', 2.5], dir: SUN, exposure: 1.45, glowC: '#ffe8c0', glowDir: V(0.78, 0.25, 0.3), clouds: 0.5, cloudC: '#fffaf0', cloudS: '#a2acba' },
    AFTER: { top: '#5a7898', mid: '#d8c8b4', bottom: '#8a8076', fog: ['#cbbcaa', 70, 1100], hemiC: ['#f0e4d4', '#6a5e54', 1.2], keyC: ['#ffd2a0', 2.2], dir: V(0.75, 0.3, 0.3), exposure: 1.45, glowC: '#ffc890', glowDir: V(0.75, 0.15, 0.5), clouds: 0.62, cloudC: '#ffe6c8', cloudS: '#9a8c8e' },
    DUSK: { top: '#3a527a', mid: '#e8b88a', bottom: '#7a6a62', fog: ['#d8ae88', 70, 1300], hemiC: ['#ffd8b8', '#4a4040', 0.75], keyC: ['#ffa868', 2.4], dir: V(0.85, 0.16, 0.25), exposure: 1.35, glowC: '#ff9a50', glowDir: V(0.85, 0.06, 0.35), clouds: 0.5, cloudC: '#ffc890', cloudS: '#7a5c6c' },
    PAST: { top: '#6a88a6', mid: '#ccd0cc', bottom: '#8a8a86', fog: ['#c8c8c0', 70, 1100], hemiC: ['#ece8e0', '#6a6458', 1.25], keyC: ['#fff0d8', 2.0], dir: V(0.7, 0.55, 0.45), exposure: 1.4, clouds: 0.65, cloudC: '#f4f0e8', cloudS: '#9a9a9a', glowDir: V(0.4, 0.4, 0.75) },
    GREY: { top: '#7a8898', mid: '#c4c8cc', bottom: '#8a8a8a', fog: ['#bcc2c6', 60, 900], hemiC: ['#e4e8ec', '#6a6a64', 1.45], keyC: ['#f4f0ea', 1.2], dir: V(0.5, 0.7, 0.4), exposure: 1.4, clouds: 0.85, cloudC: '#e4e6e8', cloudS: '#8a9098', glowDir: V(0.3, 0.5, 0.6) },
  };
  const look = (Lp, o) => env({ ...Lp, ...o });

  // ================= WORLD =================
  buildSets(scene);
  const U = S.street.userData; let GH = H.street;
  { // a dim sky for the molasses to reflect: blue-grey overhead, dark warm at the horizon, near black below
    const es = new THREE.Scene(), eg = new THREE.SphereGeometry(10, 32, 16), col = []; const top = new THREE.Color('#7a8696'), hor = new THREE.Color('#3a302a'), bot = new THREE.Color('#0e0a08');
    for (let i = 0; i < eg.attributes.position.count; i++) { const y = eg.attributes.position.getY(i) / 10, c = y > 0 ? hor.clone().lerp(top, Math.min(1, y * 1.6)) : hor.clone().lerp(bot, Math.min(1, -y * 3)); col.push(c.r, c.g, c.b); }
    eg.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); es.add(new THREE.Mesh(eg, new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.BackSide })));
    const pm = new THREE.PMREMGenerator(renderer); U.flood.material.envMap = pm.fromScene(es, 0.02).texture; U.flood.material.envMapIntensity = 0.55; }
  // sprite pools: soft additive glow, puffs (normal) for dust, spray and splashes
  const softTex = (hard = 0) => { const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d'); const gr = g.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(hard, 'rgba(255,255,255,0.9)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c); };
  const puffTex = (() => { const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d'); const r = rng(5);
    for (let i = 0; i < 9; i++) { const x = 64 + (r() - 0.5) * 50, y = 64 + (r() - 0.5) * 50, rr = 24 + r() * 26; const gr = g.createRadialGradient(x, y, 0, x, y, rr); gr.addColorStop(0, 'rgba(255,255,255,0.75)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, 128, 128); }
    return new THREE.CanvasTexture(c); })();
  const blobTex = softTex(0.55);
  const pool = (n, add, map) => Array.from({ length: n }, () => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map, transparent: true, depthWrite: false, fog: !add }));
    if (add) s.material.blending = THREE.AdditiveBlending; s.userData.noAO = true; s.visible = false; scene.add(s); return s; });
  const NRM = pool(360, false, puffTex), BLOB = pool(260, false, blobTex); let ni = 0, bli = 0;
  const spr = (kind, p, w, h, col, op, rot = 0) => { const s = kind ? BLOB[bli++] : NRM[ni++]; if (!s) return; s.visible = true; s.position.copy(p); s.scale.set(w, h, 1); s.material.color.set(col); s.material.opacity = op; s.material.rotation = rot; };
  // gulls over the harbor
  const BIRDS = Array.from({ length: 10 }, (_, i) => { const g = new THREE.Group(), m = mat('#e8e6e0', { flat: false });
    at(mesh(box(0.09, 0.08, 0.26), m, { cast: false }), 0, 0, 0, g); const wings = [-1, 1].map(s => { const w = at(new THREE.Group(), 0.04 * s, 0.02, 0, g); at(mesh(box(0.3, 0.012, 0.11), m, { cast: false }), 0.15 * s, 0, 0, w); return w; });
    g.userData = { wings }; g.visible = false; g.traverse(o => { o.userData.noClip = true; }); scene.add(g); return g; });
  let bi = 0;
  const bird = (p, yaw, flap, sc = 1) => { const b = BIRDS[bi++]; if (!b) return; b.visible = true; b.position.copy(p); b.rotation.set(0, yaw, 0); b.scale.setScalar(sc); b.userData.wings.forEach((w, i) => { w.rotation.z = (i ? 1 : -1) * Math.sin(flap) * 0.7; }); };
  const gulls = (t, c, n = 5, r = 30, h = 22) => { for (let i = 0; i < n; i++) { const a = t * (0.12 + 0.03 * i) + i * 1.3; bird(c.clone().add(V(Math.cos(a) * (r + i * 3), h + Math.sin(t * 0.5 + i) * 2 + i, Math.sin(a) * (r + i * 3))), -a, t * 5 + i, 2.2); } };

  // ================= CAST =================
  const C = {}; const CAST = [];
  const add = P => { scene.add(P.root); CAST.push(P); P.root.visible = false; return P; };
  const KEYS = ['nar', 'walker', 'w1', 'w2', 'w3', 'w4', 'w5', 'wom1', 'wom2', 'gent', 'teamster', 'trap', 's1', 's2', 's3', 'f1', 'f2', 'pail', 'kidp', 'p1', 'p2', 'alarm', 'boss', 'c1', 'c2', 'c3'];
  for (const k of KEYS) C[k] = add(make(k));
  const HORSE = makeHorse(), HORSE2 = makeHorse({ coat: '#3a2a1e', mane: '#121010' }); scene.add(HORSE, HORSE2);
  const WAGON = makeWagon(), WAGON2 = makeWagon({ wood: '#5a4a3a' }); scene.add(WAGON, WAGON2);
  const ELCARS = [makeElCar(), makeElCar()]; ELCARS.forEach(c => { scene.add(c); c.traverse(m => m.userData.noClip = true); });
  const PAILS = [makePail(), makePail()]; PAILS.forEach(p => scene.add(p));
  const BRUSHES = [makeBrush(), makeBrush()]; BRUSHES.forEach(b => scene.add(b));
  const SHOVELS = [makeShovel(), makeShovel(), makeShovel()]; SHOVELS.forEach(s => scene.add(s));
  // the hanging painters' stage: a plank on two ropes from the tank rim
  const STAGE = new THREE.Group(); { at(mesh(box(3.2, 0.08, 0.5), mat('#8a6a44', { flat: false })), 0, -0.04, 0, STAGE); for (const s of [-1.45, 1.45]) at(mesh(cyl(0.015, 0.015, 11, 4), mat('#b8a888')), s, 5.5, 0.0, STAGE); scene.add(STAGE); }
  // a fire hose: a line from a hydrant, with the nozzle in the fireman's hands
  const HOSE = new THREE.Group(); { const hm = mat('#7a6a50', { flat: false }); HOSE.userData.m = hm; scene.add(HOSE); }
  const ROPE = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, 1, 5), mat('#c8b890', { flat: false })); scene.add(ROPE); ROPE.userData.noClip = true;
  // rivets shot from the seam
  const RIVETS = Array.from({ length: 40 }, () => { const m = mesh(new THREE.SphereGeometry(0.05, 6, 4), mat('#2a2622', { rough: 0.4, metal: 0.7, flat: false }), { cast: false }); m.userData.noClip = true; m.visible = false; scene.add(m); return m; });
  // a paint overlay strip over one panel (the brown going on over the grey)
  const PAINT = (() => { const dT = Math.PI * 2 / NPAN; const g = new THREE.CylinderGeometry(TANK_R + 0.012, TANK_R + 0.012, 1, 6, 1, true, -dT / 2, dT); g.translate(0, 0.5, 0); const m = mesh(g, U.brown, { cast: false }); m.userData.noClip = true; scene.add(m); return m; })();
  const PROPS = { WAGON, WAGON2, PAIL0: PAILS[0], PAIL1: PAILS[1], BRUSH0: BRUSHES[0], BRUSH1: BRUSHES[1], SHOVEL0: SHOVELS[0], SHOVEL1: SHOVELS[1], SHOVEL2: SHOVELS[2], STAGE };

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
  const camL = (p0, p1, t0, t1, fov0, fov1, t, k = easeInOut) => { const u = k(range(t, t0, t1)); cam(p0[0].clone().lerp(p1[0], u), p0[1].clone().lerp(p1[1], u), lerp(fov0, fov1, u)); return u; };
  const shake = (t, a) => V(Math.sin(t * 61) * a, Math.sin(t * 47 + 1) * a, Math.sin(t * 53 + 2) * a);
  const bumpT = (t, c, w) => Math.max(0, Math.min(1, (1 - Math.abs(t - c) / w) * 1.6));
  const STRIDE = k => 2 * HIP_H * Math.sin(0.48 * k);
  const latOf = yaw => V(Math.cos(yaw), 0, -Math.sin(yaw)), fwdOf = yaw => V(Math.sin(yaw), 0, Math.cos(yaw));
  const along = (pts, t, t0, speed) => { const d = Math.max(0, (t - t0) * speed); let acc = 0;
    for (let i = 0; i < pts.length - 1; i++) { const a = V(pts[i][0], 0, pts[i][1]), b = V(pts[i + 1][0], 0, pts[i + 1][1]), l = a.distanceTo(b);
      if (d <= acc + l) { const p = a.lerp(b, (d - acc) / l); return { p, yaw: Math.atan2(b.x - pts[i][0], b.z - pts[i][1]), d, moving: true }; } acc += l; }
    const n = pts.length; return { p: V(pts[n - 1][0], 0, pts[n - 1][1]), yaw: Math.atan2(pts[n - 1][0] - pts[n - 2][0], pts[n - 1][1] - pts[n - 2][1]), d: acc, moving: false }; };
  const walkRoute = (P, pts, t, t0, speed, { k = 0.8, yaw: yawEnd = null, gait = walk } = {}) => { const w = along(pts, t, t0, speed);
    place(P, V(w.p.x, GH(w.p.x, w.p.z), w.p.z), !w.moving && yawEnd !== null ? yawEnd : w.yaw);
    if (w.moving && t >= t0) { gait(P, (w.d / STRIDE(k)) * Math.PI, k); groundSnap(P, GH(w.p.x, w.p.z)); }
    return w; };
  const idle = (P, t, off = 0) => { arm(P, 0, 0.02 * Math.sin(t * 0.8 + off), 0.06); arm(P, 1, 0.02 * Math.sin(t * 0.7 + off + 1), 0.06); P.body.rotation.y = Math.sin(t * 0.5 + off) * 0.03; blink(P, t, off); };
  // the El: two cars running on the inland track
  const elTrain = (x0, dir = 1) => ELCARS.forEach((c, i) => { c.visible = true; c.position.set(x0 - dir * i * 14.4, EL_Y + 1.16, 1.6); c.rotation.set(0, Math.PI / 2, 0); });
  // a horse in harness in front of a wagon (wagon centre w, heading yaw), walking at phase
  const team = (H, W, w, yaw, phase, k, t, struggle = 0) => { W.visible = true; W.position.copy(w); W.rotation.set(0, yaw, 0); W.userData.wheels.forEach((wh, i) => wh.rotation.x = -phase * (i < 2 ? 0.5 : 0.35));
    H.visible = true; H.position.copy(w).addScaledVector(fwdOf(yaw), 2.85); H.rotation.set(0, yaw, 0); horsePose(H, { phase, k, struggle, t }); };
  // ---- the disaster as a function of tau (seconds after the tank burst; < 0 = still standing) ----
  const tauHit = d => (d <= TANK_R ? 0 : -2.8 * Math.log(1 - (d - TANK_R) / 48));
  const DIRS = { house: V(-0.92, 0, 0.25).normalize(), fire: V(-0.35, 0, -0.94).normalize(), shed: V(0.9, 0, 0.2).normalize() };
  const linLevel = tau => 2.6 + 10.6 * Math.exp(-Math.max(0, tau) / 0.85);
  const world = (tau, { paint = 'brown', leak = false } = {}) => {
    // the tank: front panels peel outward like petals, the harbor-side ones fall flat, the sides lean; the roof drops into it
    const dT = Math.PI * 2 / NPAN;
    U.panels.forEach((p, k) => { p.rotation.order = 'YXZ'; const a = Math.atan2(Math.sin(p.userData.a), Math.cos(p.userData.a)), aa = Math.abs(a);
      const t0 = -0.05 + aa * 0.06 + hsh(k, 3) * 0.08, u = tau <= t0 ? 0 : easeOut(clamp((tau - t0) / 0.55));
      const tgt = aa < 0.95 ? 0.66 + 0.06 * hsh(k, 1) : aa > 2.2 ? 1.3 + 0.08 * hsh(k, 2) : 0.18 + 0.1 * hsh(k, 4);
      p.rotation.x = tgt * u; p.rotation.z = (hsh(k, 7) - 0.5) * 0.12 * u; p.userData.mesh.material = paint === 'grey' ? U.grey : U.brown; });
    const burst = tau > 0;
    U.roof.position.y = burst ? Math.max(linLevel(tau) + 0.25, TANK_H - 26 * Math.max(0, tau - 0.15) ** 2) : TANK_H; U.roof.rotation.set(burst ? 0.12 * clamp(tau * 2) : 0, 0, burst ? -0.06 * clamp(tau * 2) : 0);
    U.ring.visible = !burst; U.ladder.visible = !burst; U.leak.visible = leak && !burst;
    // buildings shoved off their foundations once the front reaches them
    const shove = (b, dir, dHit, dist, tilt) => { const u = tau > dHit ? 1 - Math.exp(-(tau - dHit) / 0.55) : 0; const base = b === U.house ? HOUSE : b === U.fire ? FIREHOUSE : SHED;
      b.position.copy(base).addScaledVector(dir, dist * u); const bd = b.userData.body; bd.rotation.set(-dir.z * tilt * u, 0, dir.x * tilt * u); };
    shove(U.house, DIRS.house, tauHit(23.2), 4.6, 0.1); shove(U.fire, DIRS.fire, tauHit(35.0), 3.2, 0.07); shove(U.shed, DIRS.shed, tauHit(23.9), 2.6, 0.05);
    // the elevated: the two columns at x = 12 are pushed over and the deck above them bends with them
    const al = 0.24 * ease(clamp((tau - tauHit(24.3)) / 0.45));
    U.cols.forEach(c => { c.rotation.set(c.userData.x === 12 ? al : 0, 0, 0); });
    const top = x => (x === 12 ? V(12, EL_Y - 5.6 * (1 - Math.cos(al)), 5.6 * Math.sin(al)) : V(x, EL_Y, 0));
    U.segs.forEach(sg => { const x0 = sg.userData.x, A = top(x0), B = top(x0 + 12); sg.position.copy(A); const d = B.clone().sub(A); sg.quaternion.setFromUnitVectors(V(1, 0, 0), d.clone().normalize()); sg.scale.set(d.length() / 12, 1, 1); });
  };
  const floodState = { tau: -1 };
  const flood = (tau, t, o = {}) => { floodState.tau = tau; floodState.mode = o.mode || 'flow'; floodState.calm = o.calm || 0; if (tau <= 0 && floodState.mode !== 'residue') { U.flood.visible = false; return; } setFlood(U.flood, floodState, t); };
  const fH = (x, z) => floodH(floodState, x, z);
  // brown spray along the wave front (seen from a camera), and lumps tumbling in the crest
  const spray = (tau, t, focus, n = 40, rad = 30) => { if (tau <= 0) return; const R = TANK_R + 48 * (1 - Math.exp(-tau / 2.8)), hc = (0.8 + 7.8 * Math.exp(-(R - 14) / 30) * Math.min(1, 0.25 + tau / 0.45)) * Math.exp(-Math.max(0, tau - 3.5) / 1.4);
    const a0 = Math.atan2(focus.x - TANK.x, focus.z - TANK.z);
    for (let i = 0; i < n; i++) { const a = a0 + (hsh(i, 9) - 0.5) * rad / R * 2, u = mod(t * 1.6 + hsh(i, 4), 1); const p = V(TANK.x + Math.sin(a) * (R - 0.6 - u * 1.5), hc * (0.75 + 0.35 * u) + u * u * 1.2, TANK.z + Math.cos(a) * (R - 0.6 - u * 1.5));
      if (p.z > 7.4 && !(p.x > 4 && p.x < 11)) continue; const s = 0.5 + hsh(i, 5) * 0.9; spr(1, p, s, s * 0.8, i % 3 ? '#4a2008' : '#6a3410', 0.9 * (1 - u * u)); } };
  const debris = (t, list) => { list.forEach(([x, z, i, ry], k) => { const d = U.debris[i]; d.visible = true; const h = fH(x, z) - 0.22 + Math.sin(t * 1.3 + k) * 0.03; d.position.set(x, h, z); d.rotation.set(i % 3 === 0 ? Math.PI / 2 : Math.sin(t + k) * 0.05, ry, Math.sin(t * 0.9 + k) * 0.05); }); };

  // ================= SHOTS =================
  const hideAll = () => {
    for (const s of [...NRM, ...BLOB]) s.visible = false; ni = bli = 0; bi = 0; BIRDS.forEach(b => b.visible = false);
    for (const o of Object.values(PROPS)) o.visible = false; HORSE.visible = HORSE2.visible = false; ELCARS.forEach(c => c.visible = false);
    RIVETS.forEach(r => r.visible = false); PAINT.visible = false; ROPE.visible = false; HOSE.visible = false; HOSE.clear();
    U.debris.forEach(d => d.visible = false); U.sand.forEach(s => s.visible = false); U.flood.visible = false;
    U.water.material.color.set('#6a7c84'); U.water.material.map.offset.set(0, 0);
    PINOUT = {};
  };
  // the walker's route along the inland sidewalk, heading north-west (−x) towards the tank
  const WALK = [[34, 6.95], [-40, 6.95]];
  const SHOTS = [
    // ---- 1. Imagine walking down the street… (Commercial Street, the tank ahead on the harbor side) ----
    ['walk', 0, 2.5, t => {
      look(L.NOON, { focus: V(26, 0, 0), size: 26 }); world(-1); gulls(t, V(0, 0, -50));
      const w = walkRoute(C.walker, WALK, t, -2, 1.35); idle(C.walker, t); walk(C.walker, (w.d / STRIDE(0.8)) * Math.PI, 0.8); groundSnap(C.walker, 0.15); blink(C.walker, t);
      walkRoute(C.wom1, [[16, 5.95], [40, 5.95]], t, -3, 1.1); walkRoute(C.w2, [[10, -6.6], [-20, -6.6]], t, -1, 1.25);
      elTrain(-30 + t * 9);
      const p = w.p; cam(V(p.x + 4.6, 2.0, 5.3), V(p.x - 5, 1.25, 7.9), 44);
    }],
    // ---- 2. …a giant wave of molasses comes rushing toward you ----
    ['wave', 2.5, 5.8, t => {
      look(L.NOON, { focus: V(24, 0, 2), size: 26 });
      const tau = lerp(1.0, 2.55, range(t, 2.5, 5.8)); world(tau); flood(tau, t);
      // he hears it, turns, and runs back the way he came
      const x0 = 30.4, P = C.walker, turn = easeInOut(range(t, 2.65, 3.25)), runD = Math.max(0, t - 3.25) * 4.2;
      place(P, V(x0 + runD, 0.15, 6.95), lerp(-Math.PI / 2, Math.PI / 2 - 0.05, turn) + (turn < 1 && turn > 0 ? 0 : 0));
      if (t < 2.65) { walk(P, ((x0 - 30.4 + (2.65 - t) * 1.35) / STRIDE(0.8)) * Math.PI, 0.8); groundSnap(P, 0.15); }
      else if (t < 3.25) { lookAt(P, V(10, 3, -10), 0.8 * (1 - turn)); brows(P, 0.8, 0); }
      else { run(P, (runD / STRIDE(1)) * Math.PI, 1); groundSnap(P, 0.15); lookAt(P, V(x0 + runD - 6, 2.5, 4), 0.35); brows(P, 0.8, 0); }
      blink(P, t);
      spray(tau, t, V(28, 0, 4), 46, 26);
      const cx = x0 + Math.max(0, t - 3.0) * 3.4;
      cam(V(cx + 6.6, 1.15, 5.2).add(shake(t, 0.03 * range(t, 3.5, 5.8))), V(cx - 5, 2.4, 6.7), 50);
    }],
    // ---- 3. This actually happened in Boston (aerial over the harbor: the North End, downtown, the tank) ----
    ['boston', 5.8, 8.3, t => {
      look(L.NOON, { focus: V(0, 0, -10), size: 120, fog: ['#c2ccd4', 400, 2600], far: 4000, near: 0.5 }); world(-1); gulls(t, V(40, 0, -120), 6, 40, 60);
      elTrain(-60 + (t - 5.8) * 9);
      const u = easeInOut(range(t, 5.8, 8.3)); cam(V(lerp(150, 120, u), lerp(140, 115, u), lerp(-300, -250, u)), V(lerp(40, 30, u), 0, lerp(60, 40, u)), 42);
      project('tank', TANK.clone().add(V(0, TANK_H + 3, 0))); project('ch', V(560, 150, 420));
    }],
    // ---- 4. …and the disaster changed the city forever (the narrator, the tank behind him) ----
    ['nar1', 8.3, 10.35, t => {
      look(L.NOON, { focus: V(14, 0, -6), size: 18 }); world(-1);
      const N = V(15.4, 0.15, -6.5); place(C.nar, N, faceYaw(N, V(21, 0, -2.5)) + 0.1); say(C.nar, t); blink(C.nar, t, 0.4);
      const u = range(t, 8.3, 10.35); cam(V(lerp(20.4, 19.9, u), 1.6, lerp(-2.7, -3.1, u)), N.clone().add(V(0, 1.45, 0)), 38); lookAt(C.nar, camera.position, 0.9);
      const op = bumpT(t, 9.1, 0.7); arm(C.nar, 1, -0.5 * op - 0.05, 0.08 + 0.4 * op); arm(C.nar, 0, -0.1 * op, 0.07); brows(C.nar, 0.25 * op, 0);
      walkRoute(C.w3, [[2, -6.7], [24, -6.7]], t, 7.0, 1.2); elTrain(40 - (t - 8.3) * 9, -1);
    }],
    // ---- 5. On January 15th, 1919 (lunchtime on Commercial Street) ----
    ['date', 10.35, 12.75, t => {
      look(L.NOON, { focus: V(-16, 0, 0), size: 24 }); world(-1); gulls(t, V(0, 0, -40));
      const wx = 9 - (t - 10.35) * 1.5; team(HORSE, WAGON, V(wx, 0, -4.25), -Math.PI / 2, (t - 10.35) * 1.5 / STRIDE(0.9) * Math.PI * 0.8, 0.8, t);
      walkRoute(C.teamster, [[wx - 2.2, -5.2], [wx - 20, -5.2]], t, 10.35, 1.5);
      place(C.w1, V(-3.6, 0.15, -6.6), 1.2); idle(C.w1, t, 1); place(C.w4, V(-2.3, 0.15, -6.3), -1.9); idle(C.w4, t, 2); lookAt(C.w1, V(-2.3, 1.6, -6.3)); lookAt(C.w4, V(-3.6, 1.6, -6.6));
      walkRoute(C.wom2, [[-8, -6.8], [12, -6.8]], t, 9.3, 1.1); walkRoute(C.gent, [[14, 6.4], [-10, 6.4]], t, 9.4, 1.3);
      elTrain(-6 + (t - 10.35) * 10);
      const u = easeInOut(range(t, 10.35, 12.75)); cam(V(lerp(8.2, 6.4, u), lerp(1.55, 1.7, u), 6.9), V(lerp(2, 1, u), lerp(6.8, 7.4, u), -20), 50);
    }],
    // ---- 6. …a massive storage tank holding millions of gallons of molasses ----
    ['tank', 12.75, 16.0, t => {
      look(L.NOON, { focus: TANK.clone(), size: 24 }); world(-1); gulls(t, V(0, 0, -30), 5, 24, 26);
      place(C.w5, V(5.2, 0, -8.6), -2.9); idle(C.w5, t, 3); lookAt(C.w5, V(0, 14, -24), 0.8);
      const u = easeInOut(range(t, 12.75, 16.0)); cam(V(lerp(7.6, 5.0, u), lerp(1.1, 1.5, u), lerp(4.6, 5.0, u)), V(lerp(1.5, 0, u), lerp(8.4, 8.0, u), TANK.z), lerp(56, 54, u));
    }],
    // ---- 7. …suddenly burst (rivets fly, the seam splits, the steel peels open) ----
    ['burst', 16.0, 17.6, t => {
      look(L.NOON, { focus: TANK.clone().add(V(0, 0, 10)), size: 22 });
      const tau = (t - 16.62) * 0.55; world(tau); flood(tau, t);
      // rivets popping out along the seam at the front of the tank, faster and faster
      RIVETS.forEach((rv, i) => { const tp = 16.05 + 0.55 * Math.sqrt(hsh(i, 11)) ; if (t < tp) return; const dt = t - tp, y0 = 2.0 + hsh(i, 12) * 9.5;
        const v = V((hsh(i, 13) - 0.5) * 5, 2 + hsh(i, 14) * 3, 9 + hsh(i, 15) * 6); const p = V(0, y0, TANK.z + TANK_R + 0.05).addScaledVector(v, dt).add(V(0, -4.9 * dt * dt, 0)); if (dt > 1.2) return; rv.visible = true; rv.position.copy(p); });
      // jets of molasses squirting from the seam
      for (let i = 0; i < 30; i++) { const tp = 16.2 + hsh(i, 21) * 0.4; if (t < tp || tau > 0.15) continue; const u = mod((t - tp) * 2.2 + hsh(i, 22), 1), y0 = 1.5 + hsh(i, 23) * 10;
        spr(1, V((hsh(i, 24) - 0.5) * 0.4, y0 - u * u * 1.5, TANK.z + TANK_R + 0.2 + u * 2.4), 0.35 + u * 0.5, 0.3 + u * 0.4, '#3a1806', 0.95 * (1 - u)); }
      spray(tau, t, V(2, 0, 0), 40, 24);
      const u = easeIn2(range(t, 16.55, 17.6)), sh = 0.06 * range(t, 16.0, 16.6) + 0.18 * Math.exp(-Math.max(0, t - 16.65) * 3) * (t > 16.62 ? 1 : 0);
      const pb = easeOut(range(t, 16.5, 17.0)), dr = range(t, 17.0, 17.6);
      const cy = lerp(2.0, 10.5, pb), zk = easeInOut(Math.min(1, Math.max(0, (cy - 7.3) / 3.2)));   // stay outside the El deck (y 5.6-6.75, |z| < 3.2) until above it
      cam(V(lerp(7.2, 22, pb) + dr * 1.2, cy + dr * 0.8, lerp(-4.2, -0.8, zk) + dr * 0.8).add(shake(t, sh)), V(lerp(0.4, 1.0, pb), lerp(7.6, 3.5, pb), lerp(TANK.z + TANK_R, TANK.z + 6, pb)).add(shake(t + 3, sh * 0.5)), lerp(58, 54, pb));
    }],
    // ---- 8. A huge wave of sticky molasses rushed through the streets (from a rooftop across the street) ----
    ['flood', 17.6, 21.1, t => {
      look(L.NOON, { focus: V(0, 0, -6), size: 44 });
      const tau = 0.35 + (t - 17.6) * 0.45; world(tau); flood(tau, t); spray(tau, t, V(18, 0, 6), 60, 60); spray(tau, t, V(-18, 0, 6), 40, 40);
      walkRoute(C.w2, [[24, -6.5], [40, -6.5]], t, 17.6, 3.6, { gait: run, k: 1 }); walkRoute(C.wom2, [[30, 6.5], [46, 6.5]], t, 17.9, 3.0, { gait: run, k: 1 });
      const u = easeInOut(range(t, 17.6, 21.1)); cam(V(lerp(42, 38, u), lerp(34, 31, u), 7.0), V(lerp(2, -2, u), 0, lerp(-14, -11, u)), 48);
    }],
    // ---- 9a. …knocking buildings off their foundations (the house and the fire station) ----
    ['smashA', 21.1, 23.2, t => {
      look(L.NOON, { focus: V(-26, 0, -12), size: 26 });
      const tau = 0.3 + (t - 21.1) * 0.75; world(tau); flood(tau, t); spray(tau, t, V(-28, 0, -10), 40, 30);
      // dust and splinters where the house is shoved
      const hu = tau - tauHit(23.2); if (hu > 0) for (let i = 0; i < 26; i++) { const u = mod(hu * 0.8 + hsh(i, 31), 1); spr(0, HOUSE.clone().add(V(-2 + (hsh(i, 32) - 0.5) * 8, 1 + u * 7, 4.5 + (hsh(i, 33) - 0.5) * 4)), 2 + u * 3, 2 + u * 3, '#a89a86', 0.45 * (1 - u) * clamp(hu * 2)); }
      const u = easeInOut(range(t, 21.1, 23.2)); cam(V(lerp(-9, -11.5, u), lerp(9.5, 9.0, u), -4.4).add(shake(t, 0.03)), V(lerp(-25, -29, u), 2.0, lerp(-14, -16, u)), 52);
    }],
    // ---- 9b. …and sweeping away everything in its path (the El bends, a wagon is carried off) ----
    ['smashB', 23.2, 25.3, t => {
      look(L.NOON, { focus: V(14, 0, 0), size: 26 });
      const tau = 0.3 + (t - 23.2) * 0.6; world(tau); flood(tau, t); spray(tau, t, V(16, 0, 2), 46, 30);
      // a wagon parked under the El is lifted and carried towards the far side of the street
      const wu = clamp((tau - tauHit(24.6)) / 1.0), wd = easeOut(wu) * 6.6, dir = V(0.58, 0, 0.81);
      WAGON2.visible = true; WAGON2.position.set(16.5 + dir.x * wd, Math.max(0, fH(16.5 + dir.x * wd, -4.3 + dir.z * wd) - 0.9) * 0.5 + Math.sin(t * 3) * 0.05 * wu, -4.3 + dir.z * wd); WAGON2.rotation.set(0.08 * wu, -Math.PI / 2 - 0.45 * wu, 0.12 * wu * Math.sin(t * 2));
      // splinters, and sparks of steel where the girders tear
      const ah = tau - tauHit(24.3); if (ah > 0) for (let i = 0; i < 18; i++) { const u = mod(ah * 1.2 + hsh(i, 41), 1); spr(0, V(12 + (hsh(i, 42) - 0.5) * 4, EL_Y + 0.5 + u * 2.5, (hsh(i, 43) - 0.3) * 6), 1.5 + u * 2, 1.5 + u * 2, '#9a9286', 0.4 * (1 - u)); }
      const u = easeInOut(range(t, 23.2, 25.3)); cam(V(lerp(37, 35, u), lerp(15, 14, u), 7.0).add(shake(t, 0.03)), V(lerp(13, 15, u), lerp(1.5, 1.2, u), lerp(-3, -2, u)), 50);
    }],
    // ---- 10. People were trapped ----
    ['trapped', 25.3, 26.6, t => {
      look(L.AFTER, { focus: V(18, 0, 4), size: 14 });
      const tau = 6.5 + (t - 25.3) * 0.4; world(tau); flood(tau, t, { calm: 0.7 });
      debris(t, [[21.5, 1.2, 0, 0.4], [14.8, 2.4, 1, 1.2], [23, 4.6, 2, -0.6], [12.6, 4.8, 3, 0]]);
      const P = C.trap, N = V(17.6, 0, 4.4); place(P, N, faceYaw(N, V(22, 0, 1.6)));
      const s = Math.sin(t * 4.2), s2 = Math.sin(t * 3.1 + 1); arm(P, 0, -2.3 - 0.3 * s, 0.35 + 0.15 * s2); arm(P, 1, -1.6 + 0.4 * s2, 0.5 - 0.2 * s); P.body.rotation.set(0.05 + 0.04 * s, 0.08 * s2, 0.05 * s); P.root.position.y = 0.02 + 0.05 * Math.sin(t * 2.4);
      brows(P, 0.9, 0); blink(P, t); lookAt(P, V(24, 1.5, 0), 0.7);
      const u = easeInOut(range(t, 25.3, 26.6)); cam(V(lerp(21.4, 21.0, u), lerp(1.9, 1.75, u), lerp(1.3, 1.6, u)), V(17.6, 1.2, 4.4), 40);
    }],
    // ---- 11. …horses struggled to escape ----
    ['horses', 26.6, 28.2, t => {
      look(L.AFTER, { focus: V(-18, 0, 1), size: 14 });
      const tau = 6.9 + (t - 26.6) * 0.4; world(tau); flood(tau, t, { calm: 0.65 });
      const w = V(-20.4, -0.25, 1.0); team(HORSE, WAGON, w, Math.PI / 2, 0, 0, t, 1); HORSE.position.y = -0.18 + 0.1 * Math.sin(t * 3.5); HORSE.position.x += 0.35; WAGON.rotation.z = 0;
      debris(t, [[-14.5, 3.6, 4, 0.8], [-22, -2.6, 5, 0.2], [-16, -3.4, 6, 0]]);
      for (let i = 0; i < 14; i++) { const u = mod(t * 1.8 + hsh(i, 51), 1); spr(1, V(-17.0 + (hsh(i, 52) - 0.5) * 1.6, fH(-17, 1) + u * 0.6, 1.0 + (hsh(i, 53) - 0.5) * 1.2), 0.25 + u * 0.2, 0.2, '#4a2008', 0.8 * (1 - u)); }
      const u = easeInOut(range(t, 26.6, 28.2)); cam(V(lerp(-12.6, -13.2, u), lerp(2.3, 2.1, u), lerp(5.6, 5.8, u)), V(-17.2, 1.5, 1.0), 42);
    }],
    // ---- 12. …and rescue crews had trouble moving through the thick mess ----
    ['rescue', 28.2, 31.25, t => {
      look(L.AFTER, { focus: V(22, 0, 3), size: 18 });
      const tau = 7.4 + (t - 28.2) * 0.4; world(tau); flood(tau, t, { calm: 0.8 });
      debris(t, [[27, -1.2, 7, 0.4], [14.5, -1.0, 8, 1.4], [31, 4.4, 9, 0.2]]);
      // sailors and firemen wade in, high-stepping and slow; the first reaches out to the trapped man
      const wade = (P, pts, t0, sp, off) => { const w = walkRoute(P, pts, t, t0, sp, { k: 1.0 }); P.root.position.y = 0.1; P.body.rotation.x = 0.12; arm(P, 0, -0.5 + 0.15 * Math.sin(t * 2 + off), 0.45); arm(P, 1, -0.5 + 0.15 * Math.sin(t * 2.2 + off), 0.45); blink(P, t, off); brows(P, 0.4, 0); return w; };
      wade(C.s1, [[22.4, 4.5], [19.2, 4.4]], 28.2, 0.6, 0); wade(C.s2, [[24.0, 1.6], [21.0, 1.9]], 28.2, 0.55, 1); wade(C.f1, [[25.4, 4.0], [23.0, 4.1]], 28.3, 0.5, 2); wade(C.s3, [[26.6, 1.0], [24.2, 1.2]], 28.4, 0.45, 3);
      const P = C.trap, N = V(17.6, 0, 4.4); place(P, N, faceYaw(N, C.s1.root.position)); P.root.position.y = 0.02; arm(P, 0, -1.5, 0.15); arm(P, 1, -1.5 + 0.2 * Math.sin(t * 3), 0.25); brows(P, 0.7, 0); blink(P, t);
      const h0 = handAt(C.s1, 1), h1 = handAt(P, 0); if (h0.distanceTo(h1) < 3.4) { ROPE.visible = true; ROPE.position.copy(h0).lerp(h1, 0.5); ROPE.scale.set(1, h0.distanceTo(h1), 1); ROPE.quaternion.setFromUnitVectors(V(0, 1, 0), h1.clone().sub(h0).normalize()); }
      const u = easeInOut(range(t, 28.2, 31.25)); cam(V(lerp(13.0, 13.4, u), lerp(2.0, 1.9, u), 7.0), V(lerp(19.0, 19.4, u), 1.2, 3.6), 50);
    }],
    // ---- 13. But here's what made it even worse (the narrator at the edge of the flood, dusk) ----
    ['nar2', 31.25, 33.3, t => {
      look(L.DUSK, { focus: V(60, 0, 0), size: 18 });
      world(9); flood(9, t, { calm: 0.9 });
      const N = V(65.2, 0, -1.6); place(C.nar, N, faceYaw(N, V(70, 0, 1.8)) - 0.05); say(C.nar, t); blink(C.nar, t, 0.9);
      const u = range(t, 31.25, 33.3); cam(V(lerp(69.6, 69.2, u), 1.62, lerp(1.6, 1.3, u)), N.clone().add(V(0, 1.45, 0)), 38); lookAt(C.nar, camera.position, 0.9);
      const op = bumpT(t, 32.2, 0.8); arm(C.nar, 0, -0.45 * op - 0.05, 0.08 + 0.3 * op); arm(C.nar, 1, -0.4 * op - 0.05, 0.08 + 0.3 * op); brows(C.nar, 0, 0.4 * op); frown(C.nar); say(C.nar, t);
    }],
    // ---- 14. The disaster could have been prevented. The tank had shown signs of leaking (1915–18: neighbors fill pails) ----
    ['leak', 33.3, 37.3, t => {
      look(L.PAST, { focus: V(0, 0, -10), size: 12 }); world(-1, { paint: 'grey', leak: true });
      const P = C.pail, N = V(-1.0, 0, -9.05); place(P, N, faceYaw(N, V(-0.3, 0, -9.95))); crouch(P, 0.75); idle(P, t, 1); groundSnap(P, 0); P.root.updateMatrixWorld(true);
      PAILS[0].visible = true; PAILS[0].position.set(-0.38, 0.5, -9.95); PAILS[0].userData.fill.position.y = 0.03 + 0.16 * range(t, 33.3, 37.3);
      pointArm(P, 0, V(-0.32, 0.92, -9.83)); pointArm(P, 1, V(-0.5, 0.92, -9.77));
      const K = C.kidp, NK = V(1.0, 0, -9.0); place(K, NK, faceYaw(NK, V(0.3, 0, -9.95))); idle(K, t, 2); PAILS[1].visible = true; PAILS[1].position.set(0.42, 0.5, -9.95); PAILS[1].userData.fill.position.y = 0.05 + 0.12 * range(t, 33.3, 37.3); lookAt(K, V(0.5, 2.5, -10.3));
      // drips running down the seam and falling into the pails
      for (let i = 0; i < 16; i++) { const px = i % 2 ? -0.38 : 0.42, pz = -9.95, u = mod(t * 1.3 + hsh(i, 61), 1);
        spr(1, V(px + 0.03, lerp(2.6, 0.75, u * u), lerp(-10.32, pz, u * u * 0.6)), 0.07, 0.12, '#3a1806', 0.95); }
      const u = easeInOut(range(t, 33.3, 37.3)); cam(V(lerp(0.3, 0.0, u), lerp(1.4, 1.55, u), lerp(-3.6, -4.1, u)), V(lerp(0.1, 0.0, u), lerp(1.15, 1.5, u), -10.3), 56);
    }],
    // ---- 15. …but serious problems… had not been properly addressed (painting it brown; the alarm waved off) ----
    ['paint', 37.3, 41.75, t => {
      look(L.PAST, { focus: V(2, 0, -9), size: 14 }); world(-1, { paint: 'grey', leak: true });
      // the painters' stage hangs from the rim in front of panel 1; the brown climbs down it as they work
      const dT = Math.PI * 2 / NPAN, a = dT * 1.5, n = V(Math.sin(a), 0, Math.cos(a)), tg = V(Math.cos(a), 0, -Math.sin(a));
      const PY = 4.2; STAGE.visible = true; STAGE.position.copy(TANK).addScaledVector(n, TANK_R + 0.56).add(V(0, PY, 0)); STAGE.rotation.set(0, a, 0);
      PAINT.visible = true; PAINT.position.copy(TANK).add(V(0, lerp(9.2, 5.6, range(t, 37.3, 41.75)), 0)); PAINT.rotation.y = a; PAINT.scale.set(1, TANK_H - PAINT.position.y, 1);
      [C.p1, C.p2].forEach((P, i) => { const pos = STAGE.position.clone().addScaledVector(tg, i ? 0.8 : -0.7).add(V(0, 0, 0)); place(P, pos, a + Math.PI); P.root.updateMatrixWorld(true);
        const s = Math.sin(t * 3.2 + i * 1.7), bt = TANK.clone().addScaledVector(n, TANK_R + 0.06).addScaledVector(tg, (i ? 0.8 : -0.7) + 0.2 * s).add(V(0, PY + 1.5 + 0.35 * s, 0));
        const B = BRUSHES[i]; B.visible = true; pointArm(P, 0, bt.clone().addScaledVector(n, 0.45).add(V(0, -0.45, 0))); const h = handAt(P, 0); const ax = bt.clone().sub(h).normalize(); B.position.copy(h).addScaledVector(ax, -0.3); B.quaternion.setFromUnitVectors(V(0, 1, 0), ax); B.scale.setScalar(0.85);
        arm(P, 1, 0.05, 0.08); blink(P, t, i); lookAt(P, bt, 0.8); });
      // on the ground: a worker points out the leaks; the manager shrugs it off
      const A = C.alarm, NA = V(3.6, 0, -8.6), B = C.boss, NB = V(5.4, 0, -8.05);
      place(A, NA, faceYaw(NA, NB)); place(B, NB, faceYaw(NB, NA)); blink(A, t, 1); blink(B, t, 2);
      const pt = easeInOut(range(t, 37.6, 38.1)) * (1 - easeInOut(range(t, 40.4, 40.9))); A.root.rotation.y = faceYaw(NA, NB) - 1.0 * pt; arm(A, 0, -1.9 * pt, 0.25 * pt); lookAt(A, pt > 0.5 ? V(1.5, 3.4, -10.3) : B.root.position.clone().add(V(0, 1.6, 0)), 0.8); brows(A, 0.6 * pt, 0);
      const sh = bumpT(t, 39.3, 0.6), wv = range(t, 39.9, 41.4); arm(B, 0, -0.6 * sh - 0.4 * Math.sin(range(t, 39.9, 41.4) * Math.PI) , 0.45 * sh + 0.5 * Math.sin(wv * Math.PI) * (1 + 0.3 * Math.sin(t * 9))); arm(B, 1, -0.6 * sh, 0.45 * sh); B.body.rotation.y = 0.2 * Math.sin(wv * Math.PI); lookAt(B, A.root.position.clone().add(V(0, 1.6, 0)), 0.7);
      const u = easeInOut(range(t, 37.3, 41.75)); cam(V(lerp(13.0, 12.0, u), lerp(2.4, 2.8, u), lerp(-0.6, -1.2, u)), V(lerp(3.4, 3.8, u), lerp(3.9, 3.5, u), lerp(-9.4, -9.2, u)), 50);
    }],
    // ---- 16. The cleanup took weeks, and the neighborhood was left badly damaged (salt water and sand) ----
    ['cleanup', 41.75, 45.85, t => {
      look(L.GREY, { focus: V(10, 0, -2), size: 24 }); world(12); flood(0, t, { mode: 'residue' });
      U.water.material.color.set('#6a5444');
      // firemen hose the street with salt water from the harbor
      const F = C.f2, NF = V(18.6, 0, -3.0), fy = faceYaw(NF, V(23, 0, -0.6)); place(F, NF, fy); const fd = fwdOf(fy), noz = NF.clone().addScaledVector(fd, 0.5).addScaledVector(latOf(fy), -0.1).add(V(0, 1.15, 0));
      pointArm(F, 0, noz.clone().addScaledVector(fd, 0.12)); pointArm(F, 1, noz.clone().addScaledVector(fd, -0.25).add(V(0, -0.05, 0))); blink(F, t);
      for (let i = 0; i < 60; i++) { const u = mod(t * 1.4 + hsh(i, 71), 1), d = fd; const p = noz.clone().addScaledVector(d, u * 7).add(V((hsh(i, 72) - 0.5) * u * 0.8, u * 1.2 - u * u * 2.2, (hsh(i, 73) - 0.5) * u * 0.8)); spr(0, p, 0.3 + u * 0.9, 0.3 + u * 0.9, '#e8eef0', 0.55 * (1 - u * 0.7)); }
      const hz = []; for (let k = 0; k <= 14; k++) { const u = k / 14; hz.push(V(lerp(noz.x, 21.5, u) + Math.sin(u * 6) * 0.3, 0.04 + (u < 0.08 ? (0.08 - u) * 12 : 0), lerp(noz.z, -7.2, u))); }
      HOSE.visible = true; HOSE.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(hz), 24, 0.05, 5), HOSE.userData.m));
      // workers shovel sand onto what is left
      const shovelers = [[C.c1, V(15.0, 0, 2.4), 2.6, 0], [C.c2, V(17.6, 0, 0.6), -2.4, 1.6], [C.c3, V(12.9, 0, 2.2), 3.4, 3.1]];
      shovelers.forEach(([P, N, yaw, off], i) => { place(P, N, yaw); const s = 0.5 + 0.5 * Math.sin(t * 2.4 + off); P.body.rotation.x = 0.35 + 0.25 * s; P.root.updateMatrixWorld(true);
        const f = fwdOf(yaw), bl = N.clone().addScaledVector(f, 0.85 + 0.15 * s).add(V(0, 0.1 + 0.3 * (1 - s), 0)); const top = bl.clone().addScaledVector(f, -0.75).add(V(0, 0.75, 0));
        pointArm(P, 0, top.clone().lerp(bl, 0.12)); pointArm(P, 1, top.clone().lerp(bl, 0.55)); const h0 = handAt(P, 0), h1 = handAt(P, 1); const ax = h1.clone().sub(h0).normalize();
        const S0 = SHOVELS[i]; S0.visible = true; S0.position.copy(h0).addScaledVector(ax, 0.06 - 1.1 + 0.06); S0.quaternion.setFromUnitVectors(V(0, -1, 0), ax.clone().negate()); S0.position.copy(h0).addScaledVector(ax, -0.1); S0.quaternion.setFromUnitVectors(V(0, 1, 0), ax.clone().negate());
        blink(P, t, off); });
      [[14.4, 4.4], [19.6, 2.2], [11.0, 5.2], [21.5, -1.0]].forEach(([x, z], i) => { const s = U.sand[i]; s.visible = true; s.position.set(x, 0.4, z); });
      const u = easeInOut(range(t, 41.75, 45.85)); cam(V(lerp(16.6, 16.0, u), lerp(1.9, 2.2, u), lerp(-7.4, -7.8, u)), V(lerp(15, 14.6, u), lerp(1.3, 1.6, u), 3.0), 50);
    }],
    // ---- 17. Today, it's remembered as the Great Molasses Flood of Boston (aerial at dusk) ----
    ['title', 45.85, 50.6, t => {
      look(L.DUSK, { focus: V(0, 0, -10), size: 120, fog: ['#d8ae88', 400, 2600], far: 4000, near: 0.5 }); world(12); flood(0, t, { mode: 'residue' }); gulls(t, V(30, 0, -100), 6, 40, 50);
      U.water.material.color.set('#7a6a60');
      const u = easeInOut(range(t, 45.85, 50.6)); cam(V(lerp(-60, -40, u), lerp(70, 140, u), lerp(-150, -240, u)), V(lerp(10, 40, u), 0, lerp(-10, 40, u)), 44);
    }],
  ];
  function easeIn2(k) { return k * k; }

  const applyShot = (sh, t) => {
    CAST.forEach(P => { P.root.visible = false; P.root.scale.setScalar(1); P.root.rotation.order = 'XYZ'; });
    hideAll();
    sh[3](t);
    CAST.forEach(P => { if (P === C.nar || !P.root.visible) return; neutral(P); if (['wave', 'trapped', 'rescue', 'horses'].includes(sh[0])) frown(P); });
    if (window.CAM) cam(V(...window.CAM[0]), V(...window.CAM[1]), window.CAM[2] || 40);
    sky.position.copy(camera.position); skyMat.uniforms.ctime.value = t;
  };
  window.renderFrame = tIn => {
    const t = Math.min(tIn, DURATION - 1 / FPS);
    const i = SHOTS.findIndex(s => t >= s[1] && t < s[2]), sh = SHOTS[Math.max(0, i)];
    const hard = ['wave', 'burst', 'flood', 'smashA', 'smashB', 'trapped', 'leak'].includes(sh[0]);
    const prevShot = !hard && i > 0 && t < sh[1] + DISSOLVE ? SHOTS[i - 1] : null;
    if (prevShot) { applyShot(prevShot, t); composer.render(); prevCtx.clearRect(0, 0, 1080, 1920); prevCtx.drawImage(renderer.domElement, 0, 0); prevCanvas.style.opacity = 1 - ease(range(t, sh[1], sh[1] + DISSOLVE)); }
    else prevCanvas.style.opacity = 0;
    applyShot(sh, t);
    composer.render();
    updateOverlay(t, PINOUT);
  };
  window.overlayEvents = overlayEvents;
  window.DBG = { S, C, camera, SHOTS, PROPS, ANIMALS: { horse: HORSE, horse2: HORSE2 } };
  window.DURATION = DURATION;
  window.renderFrame(0);
  window.ready = true;
}
init().catch(e => { console.error(e); window.initError = String(e && e.stack || e); });
