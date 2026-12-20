// "The Great Maple Syrup Heist" (Quebec, 2011-2012), a vertical low-poly documentary Short.
// Every frame is a pure function of time. Only the narrator's mouth follows the narration; nobody else opens their mouth.
import { THREE, clamp, lerp, range, ease, easeOut, easeInOut, rng, V, mat, mesh, box, cyl, at, createRenderer } from './engine.js';
import { rest, arm, talk, blink, brows, walk, run, resetLegs, groundSnap, crouch, kneel, sit, neutral, frown, HIP_H } from './blocky.js';
import { make } from './cast.js';
import { buildSets, S, WH, DOORS, BLOCKS, PX, NT, ROAD_Z, GROUND_Y, SHACK, GROVE, SLOTS, slotPos, DRUM_OFF } from './sets.js';
import { makeForklift, makeBoxTruck, makeCruiser, makeDrum, makeBottle, makeClipboard, makeFlashlight, tube, sm, DR, PAL_H, TIER } from './props.js';
import { initOverlay, updateOverlay, setCaptions, overlayEvents } from './overlay.js';

const FPS = 30, DURATION = 53.6, DISSOLVE = 0.35;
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
  key.shadow.mapSize.set(4096, 4096); key.shadow.bias = -0.0003; key.shadow.normalBias = 0.03; key.shadow.radius = 3;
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
  const sky = new THREE.Mesh(new THREE.SphereGeometry(3000, 32, 16), skyMat); sky.renderOrder = -10; sky.frustumCulled = false; sky.userData.noAO = true; sky.userData.noClip = true; scene.add(sky);
  const env = ({ top = '#000', mid = '#000', bottom = '#000', fog = null, hemiC = ['#ffffff', '#444444', 0.5], keyC = ['#ffffff', 2], dir = V(0.4, 1, 0.3), focus = V(0, 0, 0), size = 30, exposure = 1, ao = true, near = 0.1, far = 3000, glowC = '#000', glowDir = V(0, 0.1, -1), clouds = 0, cloudC = '#ffffff', cloudS = '#a0aab8' }) => {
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
  const L = {
    IN_NIGHT: { top: '#0a0e16', mid: '#101620', bottom: '#080a0e', fog: ['#0c1016', 16, 80], hemiC: ['#6a7a9a', '#1e2026', 0.8], keyC: ['#9ab0d8', 0.7], dir: V(0.25, 1, 0.35), exposure: 1.8 },
    IN_DAY: { top: '#c8ccd0', mid: '#c8ccd0', bottom: '#888', fog: ['#b4b2ac', 30, 130], hemiC: ['#f4f6f8', '#8a8884', 1.15], keyC: ['#fff6ea', 1.7], dir: V(0.22, 1, 0.38), exposure: 1.25 },
    SHACK: { top: '#0a0e16', mid: '#101620', bottom: '#080a0e', hemiC: ['#ffcf98', '#2a2018', 0.5], keyC: ['#ffd8a0', 1.1], dir: V(0.15, 1, 0.3), exposure: 1.45 },
    OUT_NIGHT: { top: '#060a14', mid: '#1a2638', bottom: '#0c1016', fog: ['#182230', 25, 240], hemiC: ['#5a6e94', '#262a34', 0.75], keyC: ['#a8bce0', 0.75], dir: V(-0.3, 0.8, 0.45), exposure: 1.45 },
    DAY_SNOW: { top: '#3f78c0', mid: '#c8dcec', bottom: '#e0e8f0', fog: ['#d4e0ec', 250, 2600], hemiC: ['#e0ecf8', '#8a94a4', 0.95], keyC: ['#fff2dc', 2.1], dir: V(0.55, 0.45, 0.6), exposure: 1.0, glowC: '#fff0d0', glowDir: V(0.55, 0.3, 0.6), clouds: 0.35, cloudC: '#ffffff', cloudS: '#a8b4c4' },
    SUMMER: { top: '#3a74c0', mid: '#cfe0ec', bottom: '#8a9a7a', fog: ['#c8d8e4', 250, 2400], hemiC: ['#f0f4f8', '#6a7458', 1.15], keyC: ['#fff4e0', 2.3], dir: V(0.4, 0.8, 0.5), exposure: 1.12, glowC: '#fff8e0', glowDir: V(0.4, 0.6, 0.5), clouds: 0.45, cloudC: '#ffffff', cloudS: '#a2acba' },
    GOLDEN: { top: '#3a5a8a', mid: '#f0c8a0', bottom: '#d8d0d4', fog: ['#e8c8b0', 120, 1800], hemiC: ['#ffe4d0', '#7a7a90', 0.9], keyC: ['#ffc890', 2.3], dir: V(0.7, 0.28, 0.55), exposure: 1.05, glowC: '#ffb070', glowDir: V(0.7, 0.12, 0.55), clouds: 0.4, cloudC: '#ffe0c0', cloudS: '#9a8a9a' },
    DUSK: { top: '#22365e', mid: '#f0a880', bottom: '#c8b4bc', fog: ['#d8a898', 300, 2800], hemiC: ['#ffd0c0', '#5a5a74', 0.75], keyC: ['#ff9a60', 2.0], dir: V(0.8, 0.14, 0.3), exposure: 1.2, glowC: '#ff9050', glowDir: V(0.8, 0.05, 0.3), clouds: 0.45, cloudC: '#ffc090', cloudS: '#6a5a7a' },
  };
  const look = (Lp, o) => env({ ...Lp, ...o });

  // ================= WORLD =================
  buildSets(scene);
  // extra lights, all off unless a shot turns them on
  const FL = new THREE.SpotLight('#fff4dc', 0, 30, 0.32, 0.45, 1.2); FL.castShadow = true; FL.shadow.mapSize.set(1024, 1024); FL.shadow.bias = -0.0005; scene.add(FL, FL.target);
  const HL = [0, 1].map(() => { const s = new THREE.SpotLight('#fff2d8', 0, 90, 0.42, 0.5, 1.0); scene.add(s, s.target); return s; });
  const PL = [0, 1, 2, 3].map(() => { const p = new THREE.PointLight('#ffb060', 0, 40, 1.4); scene.add(p); return p; });
  const offLights = () => { FL.intensity = 0; HL.forEach(h => h.intensity = 0); PL.forEach(p => p.intensity = 0); };
  // sprites: puffs (normal blending) for snow, steam, splashes and dust
  const softTex = (hard = 0) => { const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d'); const gr = g.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(hard, 'rgba(255,255,255,0.9)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c); };
  const puffTex = (() => { const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d'); const r = rng(5);
    for (let i = 0; i < 9; i++) { const x = 64 + (r() - 0.5) * 50, y = 64 + (r() - 0.5) * 50, rr = 24 + r() * 26; const gr = g.createRadialGradient(x, y, 0, x, y, rr); gr.addColorStop(0, 'rgba(255,255,255,0.75)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, 128, 128); }
    return new THREE.CanvasTexture(c); })();
  const pool = (n, add, map) => Array.from({ length: n }, () => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map, transparent: true, depthWrite: false, fog: !add }));
    if (add) s.material.blending = THREE.AdditiveBlending; s.userData.noAO = true; s.userData.noClip = true; s.visible = false; scene.add(s); return s; });
  const NRM = pool(500, false, puffTex), BLOB = pool(500, false, softTex(0.45)), GLOW = pool(40, true, softTex(0.1)); let ni = 0, bli = 0, gi = 0;
  const spr = (kind, p, w, h, col, op, rot = 0) => { const s = kind === 2 ? GLOW[gi++] : kind ? BLOB[bli++] : NRM[ni++]; if (!s) return; s.visible = true; s.position.copy(p); s.scale.set(w, h, 1); s.material.color.set(col); s.material.opacity = op; s.material.rotation = rot; };
  // falling snow in a box around a centre
  const snowfall = (t, c, n = 260, rx = 14, ry = 9, rz = 14, size = 0.07, op = 0.85) => { for (let i = 0; i < n; i++) { const v = 0.9 + hsh(i, 3) * 0.6; const y = ry - mod(t * v + hsh(i, 2) * ry, ry);
    spr(1, V(c.x + (hsh(i, 1) - 0.5) * 2 * rx + Math.sin(t * 0.7 + i) * 0.4, c.y + y - 0.2, c.z + (hsh(i, 4) - 0.5) * 2 * rz + Math.cos(t * 0.6 + i) * 0.3), size, size, '#ffffff', op); } };

  // ================= CAST AND PROPS =================
  const C = {}; const CAST = [];
  const add = P => { scene.add(P.root); CAST.push(P); P.root.visible = false; return P; };
  for (const k of ['nar', 't1', 't2', 't3', 'insp', 'cop1', 'cop2']) C[k] = add(make(k));
  const FORK = makeForklift(); scene.add(FORK);
  const TRUCK = makeBoxTruck(), TRUCK2 = makeBoxTruck({ cab: '#8a1e1e', boxC: '#d8d4cc' }); scene.add(TRUCK, TRUCK2);
  const COPS = [makeCruiser(), makeCruiser()]; COPS.forEach(c => scene.add(c));
  const LOOSE = [0, 1, 2].map(() => { const d = makeDrum({ open: true }); scene.add(d); return d; });   // drums off their pallets (shack, yard)
    const BOTTLES = [0, 1, 2].map(i => { const b = makeBottle(); scene.add(b); return b; });
  const CRATE = (() => { const g = new THREE.Group(); at(mesh(box(0.8, 0.6, 0.6), sm('#b49468', 0.85)), 0, 0.3, 0, g); for (const y of [0.1, 0.5]) at(mesh(box(0.81, 0.06, 0.61), sm('#9a7c54', 0.85)), 0, y, 0, g); scene.add(g); return g; })();
  const CLIP = makeClipboard(); scene.add(CLIP);
  const TORCH = makeFlashlight(); scene.add(TORCH);
  const TAPE = at(mesh(box(4.6, 0.06, 0.01), sm('#e8c820', 0.5)), 0, 0, 0, scene);
  const HOSES = new THREE.Group(); scene.add(HOSES);
  const syrupFlow = (() => { const c = document.createElement('canvas'); c.width = 64; c.height = 8; const g = c.getContext('2d'); for (let x = 0; x < 64; x++) { const v = 0.5 + 0.5 * Math.sin(x / 64 * Math.PI * 4); g.fillStyle = `rgb(${150 + v * 60},${80 + v * 40},${20 + v * 10})`; g.fillRect(x, 0, 1, 8); } const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; return t; })();
  const SYRUP_HOSE = new THREE.MeshStandardMaterial({ map: syrupFlow, roughness: 0.25, emissive: '#5a2a06', emissiveIntensity: 0.5 });
  const GREEN_HOSE = sm('#2a6a2a', 0.5), BLACK_HOSE = sm('#1a1a1c', 0.6);
  const STREAM = new THREE.MeshStandardMaterial({ color: '#cfe6f4', roughness: 0.1, emissive: '#6a8aa0', emissiveIntensity: 0.4 });
  const PROPS = { FORK, TRUCK, TRUCK2, COP0: COPS[0], COP1: COPS[1], LOOSE0: LOOSE[0], LOOSE1: LOOSE[1], LOOSE2: LOOSE[2], CRATE, CLIP, TORCH };

  // ================= HELPERS =================
  let PINOUT = {};
  const project = (key, p) => { camera.updateMatrixWorld(true); const s = p.clone().project(camera); PINOUT[key] = { x: (s.x * 0.5 + 0.5) * 1080, y: (-s.y * 0.5 + 0.5) * 1920, z: s.z, vis: s.z < 1 && Math.abs(s.x) < 1.05 && Math.abs(s.y) < 1.05 }; };
  const place = (P, pos, yaw = 0, sc = 1) => { P.root.visible = true; for (const l of P.legs) l.hip.visible = true; for (const a of P.arms) a.sh.visible = true; P.root.position.copy(pos); P.root.rotation.order = 'XYZ'; P.root.rotation.set(0, yaw, 0); P.root.scale.setScalar(sc); rest(P); resetLegs(P); P.body.position.z = 0; P.body.position.x = 0; };
  const faceYaw = (from, to) => Math.atan2(to.x - from.x, to.z - from.z);
  const pointArm = (P, i, target) => { P.root.updateMatrixWorld(true); const sh = P.arms[i].sh, local = P.body.worldToLocal(target.clone()).sub(sh.position), d = local.length(); local.normalize(); sh.rotation.set(Math.atan2(-local.z, -local.y), 0, Math.asin(clamp(local.x, -1, 1))); return d; };
  const lookAt = (P, target, k = 1) => { P.root.updateMatrixWorld(true); const l = P.body.worldToLocal(target.clone()); const hp = P.neck.position; const ry = clamp(Math.atan2(l.x - hp.x, l.z - hp.z), -1.1, 1.1) * k, rx = clamp(-Math.atan2(l.y - hp.y - 0.25, Math.hypot(l.x - hp.x, l.z - hp.z)), -0.6, 0.6) * k; if (Number.isFinite(ry)) P.neck.rotation.set(rx, ry, 0); };
  const say = (P, t) => talk(P, amp(t));
  const handAt = (P, i, Lh = 0.54) => { P.root.updateMatrixWorld(true); return P.arms[i].sh.localToWorld(V(0, -Lh, 0)); };
  const armDir = (P, i) => { P.root.updateMatrixWorld(true); const a = P.arms[i].sh.localToWorld(V(0, 0, 0)), b = P.arms[i].sh.localToWorld(V(0, -1, 0)); return b.sub(a).normalize(); };
  const cam = (pos, tgt, fov = 40) => { camera.userData.tgt = tgt.clone(); camSet(pos, tgt, fov); };
  const STRIDE = k => 2 * HIP_H * Math.sin(0.48 * k);
  const latOf = yaw => V(Math.cos(yaw), 0, -Math.sin(yaw)), fwdOf = yaw => V(Math.sin(yaw), 0, Math.cos(yaw));
  const along = (pts, t, t0, speed) => { const d = Math.max(0, (t - t0) * speed); let acc = 0;
    for (let i = 0; i < pts.length - 1; i++) { const a = V(pts[i][0], 0, pts[i][1]), b = V(pts[i + 1][0], 0, pts[i + 1][1]), l = a.distanceTo(b);
      if (d <= acc + l) { const p = a.lerp(b, (d - acc) / l); return { p, yaw: Math.atan2(b.x - pts[i][0], b.z - pts[i][1]), d, moving: true }; } acc += l; }
    const n = pts.length; return { p: V(pts[n - 1][0], 0, pts[n - 1][1]), yaw: Math.atan2(pts[n - 1][0] - pts[n - 2][0], pts[n - 1][1] - pts[n - 2][1]), d: acc, moving: false }; };
  const walkRoute = (P, pts, t, t0, speed, { k = 0.8, y = 0, yaw: yawEnd = null, gait = walk } = {}) => { const w = along(pts, t, t0, speed);
    place(P, V(w.p.x, y, w.p.z), !w.moving && yawEnd !== null ? yawEnd : w.yaw);
    if (w.moving && t >= t0) { gait(P, (w.d / STRIDE(k)) * Math.PI, k); groundSnap(P, y); }
    return w; };
  const idle = (P, t, off = 0) => { arm(P, 0, 0.02 * Math.sin(t * 0.8 + off), 0.06); arm(P, 1, 0.02 * Math.sin(t * 0.7 + off + 1), 0.06); P.body.rotation.y = Math.sin(t * 0.5 + off) * 0.03; blink(P, t, off); };
  // the forklift at pos (floor level) heading yaw with the forks at fork-top height lift; a driver seated on it
  const drive = (P, pos, yaw, lift, t, roll = 0) => { FORK.visible = true; FORK.position.copy(pos); FORK.rotation.set(0, yaw, 0); FORK.userData.set(Math.max(0, lift - 0.05)); FORK.updateMatrixWorld(true);
    if (P) { place(P, FORK.localToWorld(V(0, 0.94, -0.42)), yaw); sit(P, 0.42); P.body.rotation.x = 0.16; P.root.updateMatrixWorld(true);
      const w = FORK.localToWorld(FORK.userData.wheel.clone()); pointArm(P, 0, w.clone().addScaledVector(latOf(yaw), 0.12)); pointArm(P, 1, w.clone().addScaledVector(latOf(yaw), -0.12)); blink(P, t, 2); }
    return FORK; };
  // where the pallet on the forks sits (its base centre), in world space
  const forkLoad = () => { FORK.updateMatrixWorld(true); const p = FORK.localToWorld(FORK.userData.loadAt.clone()); p.y = FORK.position.y + FORK.userData.palBase(); return p; };
  // a hero slot's pallet-and-drums group carried on the forks
  const carry = (G, yaw) => { const p = forkLoad(); G.position.copy(p); G.rotation.set(0, yaw, 0); };
  const holdTorch = (P, i, target, on = 1) => { pointArm(P, i, target); const h = handAt(P, i, 0.5), d = target.clone().sub(h).normalize(); TORCH.visible = true; TORCH.position.copy(h); TORCH.quaternion.setFromUnitVectors(V(0, 0, 1), d);
    FL.intensity = 26 * on; FL.position.copy(h).addScaledVector(d, 0.16); FL.target.position.copy(target); FL.target.updateMatrixWorld(); };
  const setHoses = list => { HOSES.children.forEach(m => m.geometry.dispose()); HOSES.clear(); list.forEach(([pts, r, m]) => { const tb = tube(pts, r, m, 32); tb.castShadow = true; tb.userData.noClip = true; HOSES.add(tb); }); };
  // seasons: 0 = deep winter, 1 = summer (the time-lapse)
  const WHITE = new THREE.Color('#ffffff');
  const season = k => {
    S.snowM.color.copy(WHITE).lerp(new THREE.Color('#7e9a56'), k); S.fieldM.color.copy(WHITE).lerp(new THREE.Color('#b0a070'), k);
    S.roofM.color.set('#f0f3f6').lerp(new THREE.Color('#9aa2aa'), k);
    S.heaps.forEach(h => { h.visible = k < 0.85; h.scale.y = h.userData.sy = (h.userData.sy0 ??= h.scale.y) * (1 - k * 0.9); });
    S.crowns.visible = k > 0.02; if (S.crowns.visible) { const m = new THREE.Matrix4(), p = V(0, 0, 0), qq = new THREE.Quaternion(), s = V(0, 0, 0); S.nearMats.forEach((M, i) => { M.decompose(p, qq, s); const g = clamp((k - 0.25 - hsh(i, 9) * 0.2) / 0.5); m.compose(p, qq, s.clone().multiplyScalar(Math.max(0.001, ease(g)))); S.crowns.setMatrixAt(i, m); }); S.crowns.instanceMatrix.needsUpdate = true; }
    S.spruce.material.color.copy(WHITE).lerp(new THREE.Color('#9ab890'), k);
  };
  // the barrel crowd: put every drum back, or make some vanish (k per drum from a function)
  let crowdDirty = false;
  const crowdReset = () => { if (!crowdDirty) return; S.drumMats.forEach((M, i) => S.drums.setMatrixAt(i, M)); S.drums.instanceMatrix.needsUpdate = true; crowdDirty = false; };
  const crowdVanish = f => { const m = new THREE.Matrix4(), p = V(0, 0, 0), qq = new THREE.Quaternion(), s = V(0, 0, 0);
    S.drumMats.forEach((M, i) => { const k = f(S.drumInfo[i], i); if (k <= 0) { S.drums.setMatrixAt(i, M); return; } M.decompose(p, qq, s); m.compose(p, qq, s.multiplyScalar(Math.max(0.0001, 1 - k))); S.drums.setMatrixAt(i, m); });
    S.drums.instanceMatrix.needsUpdate = true; crowdDirty = true; };
  const slotsHome = () => { for (const g of Object.values(S.slots)) { g.position.copy(g.userData.home); g.rotation.set(0, 0, 0); g.visible = true; g.userData.drums.forEach((d, k) => { d.position.set(DRUM_OFF[k][0], PAL_H, DRUM_OFF[k][1]); d.rotation.set(0, 0, 0); d.visible = true; }); } };

  // ================= SHOTS =================
  const hideAll = () => {
    for (const s of [...NRM, ...BLOB, ...GLOW]) s.visible = false; ni = bli = gi = 0;
    for (const o of Object.values(PROPS)) o.visible = false; TAPE.visible = false; BOTTLES.forEach(b => b.visible = false); setHoses([]);
    S.wh.visible = true; S.shack.visible = true; S['roof-1'].visible = S.roof1.visible = true; slotsHome(); crowdReset(); season(0); offLights();
    S.lampM.emissiveIntensity = 0; S.packM.emissiveIntensity = 0; S.doors.forEach(d => d.userData.set(0));
    TRUCK.userData.setDoor(0); TRUCK2.userData.setDoor(0); [TRUCK, TRUCK2].forEach(T => T.userData.wheels.forEach(w => w.rotation.x = 0));
    S.shackDrums.forEach((d, i) => { d.visible = true; d.position.set(i % 2 ? -2.42 : -3.1, S.shackFloor, i < 2 ? -1.0 : -0.32); }); COPS.forEach(c => c.userData.flash(0));
    LOOSE.forEach(d => { d.userData.lid.visible = true; d.userData.liquid.visible = false; d.rotation.set(0, 0, 0); });
    PINOUT = {};
  };
  const lampsOn = (k = 1) => { S.lampM.emissiveIntensity = 2.2 * k; };
  const AISLE = 4.0;
  // the narrator's spot in the sugar bush: beside a tapped maple, with a clear line to the camera
  const NAR2 = (() => { let best = null; for (const [tx, tz] of S.grove) { const T = V(tx, 0, tz), n = GROVE.clone().sub(T).setY(0).normalize(), lat = V(n.z, 0, -n.x);
      const N = T.clone().addScaledVector(n, 2.6).addScaledVector(lat, 1.0), cp = N.clone().addScaledVector(n, 3.3).addScaledVector(lat, -0.2);
      let clear = Infinity; for (const [ox, oz] of S.grove) { if (ox === tx && oz === tz) continue; const O = V(ox, 0, oz), ab = cp.clone().sub(N), k = clamp(O.clone().sub(N).dot(ab) / ab.lengthSq()); clear = Math.min(clear, O.distanceTo(N.clone().addScaledVector(ab, k))); }
      if (!best || clear > best.clear) best = { N: V(N.x, GROUND_Y, N.z), cp: V(cp.x, GROUND_Y + 1.55, cp.z), yaw: faceYaw(N, cp), clear }; }
    return best; })();   // the aisle between blocks 3 and 4 (clear from z 2.39 to 5.61)

  const SHOTS = [
    // ---- 1. People were stealing millions of dollars worth of maple syrup from Canada. (inside the reserve at night) ----
    ['hook', 0, 3.25, t => {
      look(L.IN_NIGHT, { focus: V(0, 0, 4), size: 30 }); lampsOn(0.3);
      // the forklift comes down the aisle with a pallet of drums; a thief walks ahead with a flashlight
      const fx = lerp(-6.5, -2.6, t / 3.25); drive(C.t2, V(fx, 0, AISLE + 0.35), Math.PI / 2, 0.32, t); const G = S.slots.open; carry(G, Math.PI / 2);
      const w = walkRoute(C.t1, [[-3.2, AISLE - 0.85], [2.5, AISLE - 0.85]], t, -1.2, 1.15); lookAt(C.t1, V(4, 2.4, 1.5), 0.7);
      holdTorch(C.t1, 1, V(w.p.x + 4 + Math.sin(t * 1.3) * 0.8, 1.6 + Math.sin(t * 0.9) * 0.9, 2.3));
      const u = easeInOut(range(t, 0, 3.25)); cam(V(lerp(3.8, 3.3, u), 1.05, AISLE + 0.4), V(lerp(-2, -1.6, u), 1.55, AISLE - 0.05), 52);
    }],
    // ---- 2. But the craziest part? (in the shack: the syrup siphoned out of a drum) ----
    ['siphon', 3.25, 5.85, t => {
      look(L.SHACK, { focus: SHACK, size: 8 }); PL[0].color.set('#ffc070'); PL[0].intensity = 14; PL[0].position.copy(SHACK).add(V(-1.6, 2.2, 0.6));
      const D = LOOSE[0], dp = SHACK.clone().add(V(-0.9, S.shackFloor, 0.5)); D.visible = true; D.position.copy(dp); D.userData.lid.visible = false; D.userData.liquid.visible = true; D.userData.setLevel(lerp(0.86, 0.5, range(t, 3.25, 5.85)), '#7a3e0c');
      // the hose: from the bottom of the drum, over the rim, down to the pump and up into the tank's fill port
      const tp = S.shackTank.position.clone().add(SHACK).add(V(0.4, 1.81, 0)), pump = S.pump.position.clone().add(SHACK).add(V(-0.18, 0.2, 0));
      const top = dp.clone().add(V(0, 0.95, 0));
      setHoses([[[dp.clone().add(V(0.05, 0.12, 0.05)), dp.clone().add(V(0.12, 0.7, 0.05)), top.clone().add(V(0.22, 0.1, 0)), dp.clone().add(V(0.5, 0.9, -0.1)), dp.clone().add(V(0.9, 0.12, -0.3)), pump], 0.03, SYRUP_HOSE], [[pump.clone().add(V(0.36, 0, 0)), pump.clone().add(V(0.5, 0.6, -0.4)), tp.clone().add(V(0.1, 0.3, 0.1)), tp.clone().add(V(0, 0.05, 0))], 0.03, SYRUP_HOSE]]);
      syrupFlow.offset.x = -t * 2.2;
      const P = C.t2, N = dp.clone().add(V(-0.75, 0, 0.55)); place(P, V(N.x, S.shackFloor + SHACK.y, N.z), faceYaw(N, dp)); crouch(P, 0.55, 0.4); groundSnap(P, S.shackFloor + SHACK.y); pointArm(P, 1, top.clone().add(V(0.15, 0.06, 0.05))); arm(P, 0, -0.5, 0.1); lookAt(P, top, 0.8); blink(P, t, 1);
      const u = easeInOut(range(t, 3.25, 5.85)); cam(dp.clone().add(V(lerp(1.35, 1.1, u), lerp(1.75, 1.6, u), lerp(1.55, 1.35, u))), dp.clone().add(V(0.0, 0.7, -0.1)), 50);
    }],
    // ---- 3. They were replacing it with water. ----
    ['water', 5.85, 8.15, t => {
      look(L.SHACK, { focus: SHACK, size: 8 }); PL[0].color.set('#ffc070'); PL[0].intensity = 14; PL[0].position.copy(SHACK).add(V(-1.6, 2.2, 0.6));
      const D = LOOSE[0], dp = SHACK.clone().add(V(-0.9, S.shackFloor, 0.5)); D.visible = true; D.position.copy(dp); D.userData.lid.visible = false; D.userData.liquid.visible = true;
      const lv = lerp(0.08, 0.7, range(t, 5.9, 8.1)); D.userData.setLevel(lv, '#9cb8c4');
      // a garden hose held over the drum, a clear stream pouring in
      const P = C.t1, N = dp.clone().add(V(0.15, 0, -0.75)); place(P, V(N.x, S.shackFloor + SHACK.y, N.z), faceYaw(N, dp)); const noz = dp.clone().add(V(0.08, 1.2, 0.12)); pointArm(P, 1, noz); arm(P, 0, -0.3, 0.12); lookAt(P, dp.clone().add(V(0, 0.8, 0)), 0.9); blink(P, t, 2); idle;
      const h = handAt(P, 1); setHoses([[[V(h.x + 1.9, S.shackFloor + SHACK.y + 0.03, h.z - 0.4), V(h.x + 0.8, S.shackFloor + SHACK.y + 0.03, h.z - 0.3), V(h.x + 0.3, h.y - 0.4, h.z + 0.2), h, noz], 0.022, GREEN_HOSE]]);
      const surf = dp.y + 0.03 + 0.8 * lv; const st = mesh(new THREE.CylinderGeometry(0.008, 0.012, noz.y - surf, 8, 1, true), STREAM, { cast: false }); st.position.set(noz.x, (noz.y + surf) / 2, noz.z); st.userData.noClip = true; HOSES.add(st);
      for (let i = 0; i < 18; i++) { const u = mod(t * 2.5 + hsh(i, 5), 1); spr(1, V(noz.x + (hsh(i, 6) - 0.5) * 0.22 * u, surf + u * 0.12 - u * u * 0.1, noz.z + (hsh(i, 7) - 0.5) * 0.22 * u), 0.05, 0.05, '#e8f4fa', 0.8 * (1 - u)); }
      const u = easeInOut(range(t, 5.85, 8.15)); cam(dp.clone().add(V(lerp(0.9, 0.75, u), lerp(1.75, 1.65, u), lerp(1.6, 1.4, u))), dp.clone().add(V(0.0, 0.85, -0.2)), 50);
    }],
    // ---- 4. It sounds ridiculous, but this actually happened. (the narrator in the reserve) ----
    ['nar1', 8.15, 11.45, t => {
      look(L.IN_DAY, { focus: V(0, 0, 4), size: 30 }); lampsOn();
      const N = V(-6.2, 0, AISLE + 0.1); place(C.nar, N, -Math.PI / 2 + 0.55); say(C.nar, t); blink(C.nar, t, 0.4);
      const op = Math.max(0, Math.min(1, (1 - Math.abs(t - 9.0) / 0.8) * 1.6)); arm(C.nar, 0, -0.5 * op - 0.05, 0.1 + 0.45 * op); arm(C.nar, 1, -0.5 * op - 0.05, 0.1 + 0.45 * op); brows(C.nar, 0.5 * op, 0);
      const u = easeInOut(range(t, 8.15, 11.45)); cam(V(lerp(-9.3, -9.0, u), lerp(1.35, 1.45, u), AISLE + lerp(-0.5, -0.35, u)), N.clone().add(V(0, 1.55, 0)), 46); lookAt(C.nar, camera.position, 0.9);
    }],
    // ---- 5. In 2011, a massive maple syrup reserve in Quebec... (aerial: the warehouse in the snow) ----
    ['aerial', 11.45, 14.25, t => {
      look(L.DAY_SNOW, { focus: V(0, 0, 10), size: 90, near: 0.5, far: 4000 });
      TRUCK.visible = true; TRUCK.position.set(-26, 0, 33); TRUCK.rotation.set(0, 0.3, 0); TRUCK2.visible = true; TRUCK2.position.set(30, 0, 36); TRUCK2.rotation.set(0, -1.4, 0);
      const u = easeInOut(range(t, 11.45, 14.25)); cam(V(lerp(150, 110, u), lerp(95, 70, u), lerp(190, 150, u)), V(lerp(-6, -2, u), lerp(26, 22, u), lerp(-6, 2, u)), 40);
      project('wh', V(0, 11, 0));
    }],
    // ---- 6. ...became the target of a secret theft. (the reserve inside: rows of drums as far as you can see) ----
    ['reserve', 14.25, 17.4, t => {
      look(L.IN_DAY, { focus: V(0, 0, 0), size: 34 }); lampsOn();
      const u = easeInOut(range(t, 14.25, 17.4)); cam(V(lerp(27, 21, u), lerp(6.6, 7.0, u), AISLE - 0.1), V(lerp(-6, -12, u), lerp(2.6, 2.3, u), AISLE - 0.4), 52);
    }],
    // ---- 7. The thieves found a way to siphon syrup out of enormous barrels (night: loading a truck at the dock door) ----
    ['load', 17.4, 19.75, t => {
      look(L.OUT_NIGHT, { focus: V(0, 0, 24), size: 20 }); S.packM.emissiveIntensity = 3; S.doors[1].userData.set(1); lampsOn(0.25);
      PL[0].color.set('#ffb060'); PL[0].intensity = 16; PL[0].position.set(0, 5.2, 20.4); PL[1].color.set('#ffb060'); PL[1].intensity = 10; PL[1].position.set(-16, 5.2, 20.4);
      TRUCK.visible = true; TRUCK.position.set(0, 0, 29.6); TRUCK.rotation.set(0, 0, 0); TRUCK.userData.setDoor(1);
      const k = easeInOut(range(t, 17.4, 19.6)); const fz = lerp(21.9, 24.87, k), lift = lerp(0.35, 1.29, easeInOut(range(t, 17.5, 19.0)));
      drive(C.t2, V(0, 0, fz), 0, lift, t); carry(S.slots.ret, 0);
      const P = C.t1, N = V(-2.15, 0, 25.6); place(P, N, faceYaw(N, V(0, 0, 24))); idle(P, t, 1); holdTorch(P, 1, forkLoad().add(V(0, 0.6, 0.4)), 0.6); lookAt(P, forkLoad().add(V(0, 0.8, 0)), 0.9);
      snowfall(t, V(1, 0, 24), 300, 12, 9, 10, 0.06);
      const u = easeInOut(range(t, 17.4, 19.75)); cam(V(lerp(7.6, 7.0, u), lerp(2.1, 2.3, u), lerp(21.4, 22.0, u)), V(-0.4, 1.4, lerp(24.6, 25.4, u)), 46);
    }],
    // ---- 8. ...and replace it with water (the shack: one drum drained into the tank, another refilled from a hose) ----
    ['shack', 19.75, 22.4, t => {
      look(L.SHACK, { focus: SHACK, size: 8 }); PL[0].color.set('#ffc070'); PL[0].intensity = 16; PL[0].position.copy(SHACK).add(V(-1.6, 2.2, 0.6)); PL[1].color.set('#ffc070'); PL[1].intensity = 10; PL[1].position.copy(SHACK).add(V(1.4, 2.2, 0.6));
      const fy = S.shackFloor + SHACK.y;
      const A = LOOSE[0], ap = SHACK.clone().add(V(-0.9, S.shackFloor, 0.5)); A.visible = true; A.position.copy(ap); A.userData.lid.visible = false; A.userData.liquid.visible = true; A.userData.setLevel(lerp(0.6, 0.25, range(t, 19.75, 22.4)), '#7a3e0c');
      const B = LOOSE[1], bp = SHACK.clone().add(V(1.5, S.shackFloor, 0.95)); B.visible = true; B.position.copy(bp); B.userData.lid.visible = false; B.userData.liquid.visible = true; const lv = lerp(0.3, 0.62, range(t, 19.75, 22.4)); B.userData.setLevel(lv, '#9cb8c4');
      const tp = S.shackTank.position.clone().add(SHACK).add(V(0.4, 1.81, 0)), pump = S.pump.position.clone().add(SHACK).add(V(-0.18, 0.2, 0)); const top = ap.clone().add(V(0, 0.95, 0));
      syrupFlow.offset.x = -t * 2.2;
      const P = C.t1, N = bp.clone().add(V(0.35, 0, -0.7)); place(P, V(N.x, fy, N.z), faceYaw(N, bp)); const noz = bp.clone().add(V(0.06, 1.2, 0.1)); pointArm(P, 1, noz); arm(P, 0, -0.25, 0.1); lookAt(P, bp.clone().add(V(0, 0.8, 0)), 0.8); blink(P, t, 1);
      const h = handAt(P, 1);
      setHoses([[[ap.clone().add(V(0.05, 0.12, 0.05)), ap.clone().add(V(0.12, 0.7, 0.05)), top.clone().add(V(0.22, 0.1, 0)), ap.clone().add(V(0.5, 0.9, -0.1)), ap.clone().add(V(0.9, 0.12, -0.3)), pump], 0.03, SYRUP_HOSE], [[pump.clone().add(V(0.36, 0, 0)), pump.clone().add(V(0.5, 0.6, -0.4)), tp.clone().add(V(0.1, 0.3, 0.1)), tp.clone().add(V(0, 0.05, 0))], 0.03, SYRUP_HOSE],
        [[V(SHACK.x + 3.3, fy + 0.03, SHACK.z - 1.3), V(h.x + 0.45, fy + 0.03, h.z - 0.5), V(h.x + 0.2, h.y - 0.45, h.z + 0.15), h, noz], 0.022, GREEN_HOSE]]);
      const surf = bp.y + 0.03 + 0.8 * lv; const st = mesh(new THREE.CylinderGeometry(0.008, 0.012, noz.y - surf, 8, 1, true), STREAM, { cast: false }); st.position.set(noz.x, (noz.y + surf) / 2, noz.z); st.userData.noClip = true; HOSES.add(st);
      const Q = C.t2, NQ = ap.clone().add(V(0.35, 0, -0.75)); place(Q, V(NQ.x, fy, NQ.z), faceYaw(NQ, pump)); pointArm(Q, 1, pump.clone().add(V(-0.05, 0.25, 0.1))); arm(Q, 0, -0.2, 0.1); lookAt(Q, tp, 0.6); blink(Q, t, 3);
      const u = easeInOut(range(t, 19.75, 22.4)); cam(SHACK.clone().add(V(lerp(3.05, 2.85, u), lerp(2.55, 2.45, u), 2.25)), SHACK.clone().add(V(lerp(-0.4, -0.7, u), 0.55, lerp(-0.5, -0.6, u))), 64);
    }],
    // ---- 9. ...making it look like nothing was missing. (back in the reserve: the pallet slid into the gap at the top) ----
    ['return', 22.4, 24.7, t => {
      look(L.IN_NIGHT, { focus: V(6, 0, 8), size: 24 }); lampsOn(0.6);
      const G = S.slots.ret, home = G.userData.home; const fzEnd = home.z + 1.6, k = easeInOut(range(t, 22.4, 23.9)), back = easeInOut(range(t, 24.05, 24.7));
      const fz = lerp(fzEnd + 1.3, fzEnd, k) + back * 0.9, lift = home.y + 0.115 - (t > 23.9 ? 0.04 * ease(range(t, 23.9, 24.05)) : 0);
      drive(C.t2, V(home.x, 0, fz), Math.PI, lift, t); if (t < 23.98) carry(G, Math.PI); else { G.position.copy(home); G.rotation.set(0, 0, 0); }
      const P = C.t1, N = V(home.x - 2.2, 0, fzEnd + 0.8); place(P, N, faceYaw(N, home)); idle(P, t, 2); holdTorch(P, 1, home.clone().add(V(0, 0.6, 0)), 0.8); lookAt(P, home.clone().add(V(0, 0.6, 0)), 0.9);
      const u = easeInOut(range(t, 22.4, 24.7)); cam(V(lerp(home.x + 6.8, home.x + 6.2, u), lerp(2.3, 2.6, u), lerp(home.z + 2.6, home.z + 2.3, u)), V(home.x - 0.4, lerp(2.9, 3.3, u), home.z + 1.3), 50);
    }],
    // ---- 10. But they weren't stealing just a few bottles. ----
    ['bottles', 24.7, 26.5, t => {
      look(L.IN_DAY, { focus: V(4, 0, 12), size: 30 }); lampsOn();
      const cp = V(4.2, 0, 12.2); CRATE.visible = true; CRATE.position.copy(cp); CRATE.rotation.set(0, 0.2, 0);
      BOTTLES.forEach((b, i) => { b.visible = true; b.position.copy(cp).add(V(-0.18 + i * 0.18, 0.6, 0.06 * (i % 2))); b.rotation.set(0, i, 0); });
      const u = easeInOut(range(t, 24.7, 26.5)); cam(cp.clone().add(V(lerp(0.15, 1.4, u), lerp(0.78, 3.4, u), lerp(0.75, 4.4, u))), cp.clone().add(V(lerp(0, -1.6, u), lerp(0.7, 2.4, u), lerp(0, -4, u))), lerp(36, 50, u));
    }],
    // ---- 11. They were taking thousands of tons of syrup worth millions of dollars. (night: trucks on the highway) ----
    ['trucks', 26.5, 31.15, t => {
      look(L.OUT_NIGHT, { focus: V(-260, 0, ROAD_Z), size: 40, fog: ['#182230', 30, 320] });
      const x1 = -330 + (t - 26.5) * 17, x2 = x1 - 22;
      [[TRUCK, x1], [TRUCK2, x2]].forEach(([T, x], i) => { T.visible = true; T.position.set(x, -0.04, ROAD_Z - 2.6); T.rotation.set(0, Math.PI / 2, 0); T.userData.wheels.forEach(w => w.rotation.x = (t * 17) / 0.48);
        const hl = HL[i]; hl.intensity = 40; hl.position.set(x + 4.6, 1.2, ROAD_Z - 2.6); hl.target.position.set(x + 30, 0, ROAD_Z - 2.6); hl.target.updateMatrixWorld();
        for (const s of [-1, 1]) spr(2, V(x + 4.45, 1.15, ROAD_Z - 2.6 + s * 0.82), 0.7, 0.7, '#fff4d8', 0.9); for (const s of [-1, 1]) spr(2, V(x - 3.95, 1.0, ROAD_Z - 2.6 + s * 1.05), 0.4, 0.4, '#ff3020', 0.7); });
      snowfall(t, V(x1 - 6, 0, ROAD_Z), 320, 18, 9, 12, 0.08);
      const u = easeInOut(range(t, 26.5, 31.15)); cam(V(x1 + lerp(18, 4, u), lerp(1.8, 3.4, u), ROAD_Z + lerp(7.0, 8.6, u)), V(x1 + lerp(-6, -9, u), 1.7, ROAD_Z - 2.6), 50);
    }],
    // ---- 12. For months, the operation went unnoticed. (the warehouse from the yard, winter to summer) ----
    ['months', 31.15, 33.8, t => {
      const k = easeInOut(range(t, 31.3, 33.6)); look(k < 0.5 ? L.DAY_SNOW : L.SUMMER, { focus: V(0, 0, 20), size: 60, near: 0.3 }); season(k);
      key.position.copy(V(0, 0, 20)).addScaledVector(V(Math.cos(t * 2.2) * 0.7, 0.5 + 0.3 * k, Math.sin(t * 2.2) * 0.7 + 0.2).normalize(), 400);   // the sun wheeling over, day after day
      TRUCK.visible = Math.floor(t * 3) % 3 !== 0; TRUCK.position.set(-12 + (Math.floor(t * 3) % 2) * 22, 0, 30); TRUCK.rotation.set(0, Math.PI, 0);
      const u = easeInOut(range(t, 31.15, 33.8)); cam(V(lerp(30, 24, u), lerp(17, 15, u), lerp(66, 62, u)), V(-2, 3, lerp(4, 6, u)), 44);
    }],
    // ---- 13. Then, investigators discovered what was happening, (July 2012: the inspector climbs the stack and a drum tips) ----
    ['inspect', 33.8, 37.0, t => {
      look(L.IN_DAY, { focus: V(-10, 0, 2), size: 24 }); lampsOn();
      const top = 4 * TIER + PAL_H + DR.h + 0.004;   // standing on the drum lids of the top tier
      const G = S.slots.climb, base = G.userData.home; const tipD = G.userData.drums[3];   // the front drum nearest the aisle
      // he walks along the tops from x -13.6 towards -10.3 and steps onto the tipping drum at 35.3
      const P = C.insp; const xs = lerp(-12.4, -10.05, ease(range(t, 33.8, 35.3)));
      const onTip = t > 35.25; const tip = onTip ? Math.sin(Math.min(1, (t - 35.25) / 0.3) * Math.PI / 2) * 0.22 * (1 - 0.55 * ease(range(t, 36.0, 36.9))) : 0;
      tipD.rotation.set(0, 0, 0); tipD.position.set(DRUM_OFF[3][0], PAL_H, DRUM_OFF[3][1]);
      if (tip > 0) { // pivot about the drum's bottom edge on the aisle side (+z)
        const piv = V(DRUM_OFF[3][0], PAL_H, DRUM_OFF[3][1] + DR.r); tipD.rotation.x = tip; const off = V(0, 0, -DR.r).applyAxisAngle(V(1, 0, 0), tip); tipD.position.copy(piv).add(off); }
      const pz = base.z + 0.18;
      if (!onTip) { place(P, V(xs, top, pz), Math.PI / 2); neutral(P); if (t < 35.3) walk(P, ((xs + 12.4) / STRIDE(0.55)) * Math.PI, 0.55); groundSnap(P, top); lookAt(P, V(xs + 2, top - 1, pz + 2), 0.5); arm(P, 0, 0.05, 0.25); }
      else { const tipTop = V(base.x + DRUM_OFF[3][0], top, base.z + DRUM_OFF[3][1]); place(P, V(-10.05, top + Math.sin(tip) * 0.62, pz), Math.PI / 2 + 0.4 * Math.sin(t * 7) * tip / 0.22); P.root.rotation.z = -tip * 0.6; P.root.rotation.order = 'YXZ';
        const fl = tip / 0.22; arm(P, 0, -1.2 * fl + Math.sin(t * 11) * 0.5 * fl, 1.3 * fl); arm(P, 1, -0.6 * fl - Math.sin(t * 11) * 0.5 * fl, 1.4 * fl); brows(P, 0.9 * fl, 0); frown(P); lookAt(P, tipTop, 0.8); }
      blink(P, t, 1); P.root.updateMatrixWorld(true);
      CLIP.visible = !onTip; if (CLIP.visible) { const h = handAt(P, 0, 0.6); CLIP.position.copy(h).addScaledVector(fwdOf(P.root.rotation.y), 0.09).add(V(0, -0.1, 0)); CLIP.rotation.set(0, P.root.rotation.y, 0); }
      const u = easeInOut(range(t, 33.8, 37.0)); cam(V(lerp(-6.4, -7.2, u), lerp(3.1, 3.4, u), 4.9), V(lerp(-11.6, -10.3, u), top + 0.5, base.z), 52);
    }],
    // ---- 14. ...uncovering one of the strangest thefts in Canadian history. (summer: police at the warehouse, an empty drum) ----
    ['police', 37.0, 40.35, t => {
      look(L.SUMMER, { focus: V(0, 0, 26), size: 24 }); season(1); S.doors[1].userData.set(1); S.doors[0].userData.set(0.4); lampsOn(1);
      COPS[0].visible = true; COPS[0].position.set(3.4, 0, 21.0); COPS[0].rotation.set(0, Math.PI / 2, 0); COPS[1].visible = true; COPS[1].position.set(-6.5, 0, 25.5); COPS[1].rotation.set(0, 2.3, 0);
      const a = COPS[0].userData.flash(t), b = COPS[1].userData.flash(t + 0.13); PL[0].color.set(a ? '#ff2a2a' : '#3a5aff'); PL[0].intensity = 6; PL[0].position.set(3.4, 2.4, 21.0);
      TAPE.visible = true; TAPE.position.set(0, 1.0, 19.6);
      const D = LOOSE[2], dp = V(1.6, 0, 23.0); D.visible = true; D.position.copy(dp); D.userData.lid.visible = false; D.userData.liquid.visible = true; D.userData.setLevel(0.02, '#5a5650');
      const I = C.insp, NI = V(2.45, 0, 23.3); place(I, NI, faceYaw(NI, dp)); pointArm(I, 1, dp.clone().add(V(0, 0.85, 0))); arm(I, 0, -0.2, 0.1); lookAt(I, V(0.6, 1.5, 27.5), 0.6); blink(I, t, 1);
      CLIP.visible = true; CLIP.position.copy(handAt(I, 0, 0.6)).addScaledVector(fwdOf(I.root.rotation.y), 0.09).add(V(0, -0.1, 0)); CLIP.rotation.set(0, I.root.rotation.y, 0);
      const O = C.cop1, NO = V(1.6, 0, 22.25); place(O, NO, faceYaw(NO, dp)); crouch(O, 0.35, 0.5); groundSnap(O, 0); lookAt(O, dp.clone().add(V(0, 0.2, 0)), 1); arm(O, 0, -0.3, 0.1); arm(O, 1, -0.3, 0.1); blink(O, t, 2);
      const O2 = C.cop2, NO2 = V(-0.6, 0, 22.9); place(O2, NO2, faceYaw(NO2, V(1.0, 0, 27))); idle(O2, t, 3); lookAt(O2, I.root.position.clone().add(V(0, 1.6, 0)), 0.8);
      const u = easeInOut(range(t, 37.0, 40.35)); cam(V(lerp(0.5, 0.8, u), lerp(2.0, 2.1, u), lerp(28.6, 28.0, u)), V(lerp(1.5, 1.7, u), 1.05, 22.8), 50);
    }],
    // ---- 15. By the time it was over, around 3,000 tons of maple syrup had disappeared. (from the roof beams: the drums vanish) ----
    ['gone', 40.35, 45.4, t => {
      look(L.IN_DAY, { focus: V(0, 0, 0), size: 36 }); lampsOn(); S['roof-1'].visible = S.roof1.visible = false;
      const t0 = 40.9; crowdVanish((d, i) => { if (hsh(i, 21) > 0.68) return 0; const dly = Math.hypot(d.x + 26, d.z - 12) / 46 * 2.6 + hsh(i, 22) * 0.5; return clamp((t - t0 - dly) / 0.35); });
      for (const g of Object.values(S.slots)) g.userData.drums.forEach((dd, k) => { const dk = clamp((t - t0 - (Math.hypot(g.position.x + 26, g.position.z - 12) / 46 * 2.6)) / 0.35); dd.visible = !(k % 3 !== 2 && dk >= 1); dd.scale.setScalar(k % 3 !== 2 ? 1 - dk * 0.999 : 1); });
      const u = easeInOut(range(t, 40.35, 45.4)); cam(V(lerp(26, 20, u), lerp(30, 27, u), lerp(30, 27, u)), V(lerp(-3, -6, u), 0, lerp(-2, -4, u)), 46);
    }],
    // ---- 16. And just like that, Canada had experienced (the narrator in a sugar bush, sap buckets on the maples) ----
    ['nar2', 45.4, 48.1, t => {
      look(L.GOLDEN, { focus: GROVE, size: 30, near: 0.2 });
      const { N, cp, yaw } = NAR2; place(C.nar, N, yaw); say(C.nar, t); blink(C.nar, t, 0.9);
      const op = Math.max(0, Math.min(1, (1 - Math.abs(t - 46.3) / 0.9) * 1.6)); arm(C.nar, 0, -0.35 * op - 0.05, 0.08 + 0.55 * op); arm(C.nar, 1, -0.35 * op - 0.05, 0.08 + 0.55 * op); brows(C.nar, 0.4 * op, 0);
      const u = easeInOut(range(t, 45.4, 48.1)); cam(cp.clone().add(V(0, lerp(0, 0.08, u), 0)).lerp(N.clone().add(V(0, 1.55, 0)), lerp(0, 0.12, u)), N.clone().add(V(0, 1.45, 0)), 46); lookAt(C.nar, camera.position, 0.9);
      for (let i = 0; i < 40; i++) { const y = 6 - mod(t * 0.35 + hsh(i, 2) * 6, 6); spr(1, N.clone().add(V((hsh(i, 1) - 0.5) * 10, y, (hsh(i, 3) - 0.5) * 8 - 1)), 0.05, 0.05, '#ffffff', 0.7); }
    }],
    // ---- 17. ...one of its sweetest and most ridiculous criminal schemes. (aerial at dusk) ----
    ['title', 48.1, 53.6, t => {
      look(L.DUSK, { focus: V(0, 0, 0), size: 110, near: 0.5, far: 4000 }); S.packM.emissiveIntensity = 3;
      TRUCK.visible = true; TRUCK.position.set(-26, 0, 33); TRUCK.rotation.set(0, 0.3, 0);
      const u = easeInOut(range(t, 48.1, 53.6)); cam(V(lerp(-90, -150, u), lerp(42, 120, u), lerp(110, 210, u)), V(lerp(-2, 20, u), 0, lerp(0, -30, u)), 42);
    }],
  ];

  const applyShot = (sh, t) => {
    CAST.forEach(P => { P.root.visible = false; P.root.scale.setScalar(1); P.root.rotation.order = 'XYZ'; });
    hideAll();
    sh[3](t);
    CAST.forEach(P => { if (P === C.nar || !P.root.visible) return; if (sh[0] !== 'inspect') neutral(P); });
    if (window.CAM) cam(V(...window.CAM[0]), V(...window.CAM[1]), window.CAM[2] || 40);
    sky.position.copy(camera.position); skyMat.uniforms.ctime.value = t;
  };
  const DISS = ['aerial', 'months', 'nar2', 'title'];
  window.renderFrame = tIn => {
    const t = Math.min(tIn, DURATION - 1 / FPS);
    const i = SHOTS.findIndex(s => t >= s[1] && t < s[2]), sh = SHOTS[Math.max(0, i)];
    const prevShot = DISS.includes(sh[0]) && i > 0 && t < sh[1] + DISSOLVE ? SHOTS[i - 1] : null;
    if (prevShot) { applyShot(prevShot, t); composer.render(); prevCtx.clearRect(0, 0, 1080, 1920); prevCtx.drawImage(renderer.domElement, 0, 0); prevCanvas.style.opacity = 1 - ease(range(t, sh[1], sh[1] + DISSOLVE)); }
    else prevCanvas.style.opacity = 0;
    applyShot(sh, t);
    composer.render();
    updateOverlay(t, PINOUT);
  };
  window.overlayEvents = overlayEvents;
  window.DBG = { S, C, camera, SHOTS, PROPS, ANIMALS: {}, scene };
  window.DURATION = DURATION;
  window.renderFrame(0);
  window.ready = true;
}
init().catch(e => { console.error(e); window.initError = String(e && e.stack || e); });
