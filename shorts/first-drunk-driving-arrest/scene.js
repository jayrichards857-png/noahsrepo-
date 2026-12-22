// "George Smith, 1897": a vertical low-poly documentary Short about the first recorded drunk-driving arrest.
// Every frame is a pure function of time. Only the narrator's mouth follows the narration; nobody else opens their mouth.
import { THREE, clamp, lerp, range, ease, easeOut, easeInOut, rng, V, mesh, box, cyl, at, rbox, mat, createRenderer } from './engine.js';
import { rest, arm, talk, blink, brows, walk, resetLegs, groundSnap, sit, neutral, frown, HIP_H } from './blocky.js';
import { make } from './cast.js';
import { buildSets, S, KERB, WALL, PAVE, Z165, COURT, CT, LAMPS, lightWindows } from './sets.js';
import { makeBersey, makeHansom, makeGrowler, makeOmnibus, makeDray, BERSEY, LAMPGLASS } from './vehicles.js';
import { initOverlay, updateOverlay, setCaptions, overlayEvents, NEWS } from './overlay.js';

const FPS = 30, DURATION = 42.8, DISSOLVE = 0.35, HIT = 16.06;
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
    NIGHT: { top: '#0a1224', mid: '#26324a', bottom: '#0c1018', fog: ['#1c2638', 6, 105], hemiC: ['#7c98d0', '#2a2a34', 0.85], keyC: ['#a8c4f8', 1.0], dir: V(0.55, 0.9, 0.35), exposure: 1.5, glowC: '#2a3a58', glowDir: V(0.3, 0.3, -1), clouds: 0.5, cloudC: '#3a4a68', cloudS: '#141c2c' },
    DAY: { top: '#4f8ac8', mid: '#e6e4da', bottom: '#b8b0a0', fog: ['#d8d2c2', 26, 330], hemiC: ['#f4f4f0', '#a08e78', 1.75], keyC: ['#ffeccc', 3.2], dir: V(0.16, 0.9, 0.9), exposure: 1.42, glowC: '#fff0d0', glowDir: V(0.42, 0.5, 0.75), clouds: 0.55, cloudC: '#fffdf6', cloudS: '#b8bcc4' },
    DUSK: { top: '#33466e', mid: '#f0b48a', bottom: '#a08a80', fog: ['#c89c84', 24, 300], hemiC: ['#e8c8c0', '#5e5460', 0.95], keyC: ['#ffa868', 1.7], dir: V(-0.5, 0.42, -0.6), exposure: 1.15, glowC: '#ff9c58', glowDir: V(-0.3, 0.08, -1), clouds: 0.5, cloudC: '#ffc49a', cloudS: '#7a6680' },
    COURT: { top: '#c8ccd0', mid: '#c8ccd0', bottom: '#888', hemiC: ['#f6f0e4', '#6a5644', 0.95], keyC: ['#fff2dc', 1.5], dir: V(0.75, 0.75, 0.35), exposure: 1.12 },
  };
  const look = (Lp, o) => env({ ...Lp, ...o });

  // ================= WORLD =================
  buildSets(scene);
  const FL = new THREE.SpotLight('#fff0c8', 0, 14, 0.24, 0.55, 1.1); FL.castShadow = false; scene.add(FL, FL.target);
  const HL = [0, 1].map(() => { const s = new THREE.SpotLight('#ffcf86', 0, 20, 0.62, 1.0, 1.25); scene.add(s, s.target); return s; });
  const PL = [0, 1, 2, 3, 4, 5].map(() => { const p = new THREE.PointLight('#ffc478', 0, 20, 1.5); scene.add(p); return p; });
  const offLights = () => { FL.intensity = 0; HL.forEach(h => h.intensity = 0); PL.forEach(p => p.intensity = 0); };
  const softTex = (hard = 0) => { const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d'); const gr = g.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(hard, 'rgba(255,255,255,0.9)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c); };
  const puffTex = (() => { const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d'); const r = rng(5);
    for (let i = 0; i < 9; i++) { const x = 64 + (r() - 0.5) * 50, y = 64 + (r() - 0.5) * 50, rr = 24 + r() * 26; const gr = g.createRadialGradient(x, y, 0, x, y, rr); gr.addColorStop(0, 'rgba(255,255,255,0.75)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, 128, 128); }
    return new THREE.CanvasTexture(c); })();
  const pool = (n, add, map) => Array.from({ length: n }, () => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map, transparent: true, depthWrite: false, fog: !add }));
    if (add) s.material.blending = THREE.AdditiveBlending; s.userData.noAO = true; s.userData.noClip = true; s.visible = false; scene.add(s); return s; });
  const NRM = pool(300, false, puffTex), BLOB = pool(300, false, softTex(0.45)), GLOW = pool(700, true, softTex(0.1)); let ni = 0, bli = 0, gi = 0;
  const spr = (kind, p, w, h, col, op, rot = 0) => { const s = kind === 2 ? GLOW[gi++] : kind ? BLOB[bli++] : NRM[ni++]; if (!s) return; s.visible = true; s.position.copy(p); s.scale.set(w, h, 1); s.material.color.set(col); s.material.opacity = op; s.material.rotation = rot; };
  // ================= CAST AND PROPS =================
  const C = {}; const CAST = [];
  const add = P => { scene.add(P.root); CAST.push(P); P.root.visible = false; return P; };
  const PEDS = Array.from({ length: 26 }, (_, i) => 'p' + i);
  for (const k of ['nar', 'smith', 'smithN', 'smithC', 'pc', 'pc2', 'mag', 'clerk', 'd1', 'd2', 'd3', 'd4', 'd5', 'e2', 'e3', 'boy', 'flora', 'sweep', ...PEDS]) C[k] = add(make(k));
  const VEH = { CAB: makeBersey(), CAB2: makeBersey(), CAB3: makeBersey(), HANSOM1: makeHansom({ coat: '#5a3420' }), HANSOM2: makeHansom({ body: '#23302a', trim: '#a8762a', coat: '#8a6a4c' }), GROWLER: makeGrowler(), OMNIBUS: makeOmnibus(), DRAY: makeDray() };
  const DRIVER = { CAB2: 'e2', CAB3: 'e3', HANSOM1: 'd1', HANSOM2: 'd2', GROWLER: 'd3', OMNIBUS: 'd4', DRAY: 'd5' };
  const CAB = VEH.CAB;
  // a bull's-eye lantern: a japanned cylinder with a lens in front and a ring handle
  const LANTERN = new THREE.Group(); { const k = mat('#1a1a1c', { rough: 0.4, flat: false, metal: 0.4 }); at(mesh(cyl(0.05, 0.055, 0.15, 12), k), 0, 0, 0, LANTERN); at(mesh(cyl(0.03, 0.05, 0.04, 12), k), 0, 0.095, 0, LANTERN); const l = cyl(0.042, 0.042, 0.05, 14); l.rotateX(Math.PI / 2); at(mesh(l, mat('#c9a24a', { rough: 0.3, flat: false, metal: 0.7 })), 0, 0.01, 0.06, LANTERN); const g = cyl(0.034, 0.034, 0.01, 14); g.rotateX(Math.PI / 2); at(mesh(g, mat('#fff4d8', { rough: 0.2, flat: false, emissive: '#ffe6ac', ei: 2.2 })), 0, 0.01, 0.091, LANTERN); }
  scene.add(LANTERN);
  const PAPERS = new THREE.Group(); { const c = document.createElement('canvas'); c.width = 128; c.height = 170; const g = c.getContext('2d'); g.fillStyle = '#ece2c8'; g.fillRect(0, 0, 128, 170); g.fillStyle = '#2a2018'; g.fillRect(12, 10, 104, 14); g.font = '9px serif'; for (let y = 34; y < 160; y += 7) for (const x of [12, 68]) g.fillRect(x, y, 46 - (y * 7) % 13, 2.4); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; const m = new THREE.MeshStandardMaterial({ map: t, roughness: 0.95 }); at(mesh(box(0.3, 0.4, 0.012), m), 0, 0, 0, PAPERS); }
  scene.add(PAPERS);
  const PEN = new THREE.Group(); at(mesh(cyl(0.006, 0.004, 0.2, 6), mat('#2a1a10', { rough: 0.5, flat: false })), 0, 0.1, 0, PEN); scene.add(PEN);
  const PROPS = { ...VEH, LANTERN, PAPERS, PEN }; for (const v of Object.values(VEH)) scene.add(v);
  // pigeons
  const BIRDS = Array.from({ length: 9 }, (_, i) => { const g = new THREE.Group(), m = mat(['#7a7e88', '#9aa0a8', '#5a5e68'][i % 3], { rough: 0.9, flat: false }); const b = mesh(new THREE.SphereGeometry(0.09, 8, 6), m); b.scale.set(0.8, 0.8, 1.9); g.add(b); g.userData.w = [-1, 1].map(s => { const p = new THREE.Group(); const w = mesh(box(0.3, 0.012, 0.15), m); w.position.x = s * 0.17; p.add(w); g.add(p); return p; }); g.traverse(o => { o.userData.noClip = true; }); scene.add(g); return g; });
  // window glass thrown out by the crash
  const NSH = 150, shGeo = new THREE.BufferGeometry(); shGeo.setAttribute('position', new THREE.Float32BufferAttribute([-0.09, -0.05, 0, 0.1, -0.03, 0, 0.0, 0.1, 0], 3)); shGeo.computeVertexNormals();
  const SHARDS = new THREE.InstancedMesh(shGeo, new THREE.MeshStandardMaterial({ color: '#dceaf0', roughness: 0.05, metalness: 0.3, transparent: true, opacity: 0.72, side: THREE.DoubleSide, emissive: '#9ab8c8', emissiveIntensity: 0.15 }), NSH); SHARDS.frustumCulled = false; SHARDS.userData.noClip = true; scene.add(SHARDS);

  // ================= HELPERS =================
  let PINOUT = {};
  const project = (key, p) => { camera.updateMatrixWorld(true); const s = p.clone().project(camera); PINOUT[key] = { x: (s.x * 0.5 + 0.5) * 1080, y: (-s.y * 0.5 + 0.5) * 1920, z: s.z, vis: s.z < 1 && Math.abs(s.x) < 1.05 && Math.abs(s.y) < 1.05 }; };
  const place = (P, pos, yaw = 0, sc = 1) => { P.root.visible = true; for (const l of P.legs) l.hip.visible = true; for (const a of P.arms) a.sh.visible = true; P.root.position.copy(pos); P.root.rotation.order = 'XYZ'; P.root.rotation.set(0, yaw, 0); P.root.scale.setScalar(sc); rest(P); resetLegs(P); P.body.position.z = 0; P.body.position.x = 0; P.body.rotation.set(0, 0, 0); if (P.seatBlock) P.seatBlock.visible = false; };
  const faceYaw = (from, to) => Math.atan2(to.x - from.x, to.z - from.z);
  const pointArm = (P, i, target) => { P.root.updateMatrixWorld(true); const sh = P.arms[i].sh, local = P.body.worldToLocal(target.clone()).sub(sh.position), d = local.length(); local.normalize(); sh.rotation.set(Math.atan2(-local.z, -local.y), 0, Math.asin(clamp(local.x, -1, 1))); return d; };
  const lookAt = (P, target, k = 1) => { P.root.updateMatrixWorld(true); const l = P.body.worldToLocal(target.clone()); const hp = P.neck.position; const ry = clamp(Math.atan2(l.x - hp.x, l.z - hp.z), -1.1, 1.1) * k, rx = clamp(-Math.atan2(l.y - hp.y - 0.25, Math.hypot(l.x - hp.x, l.z - hp.z)), -0.6, 0.6) * k; if (Number.isFinite(ry)) P.neck.rotation.set(rx, ry, 0); };
  const say = (P, t) => talk(P, amp(t));
  const handAt = (P, i, Lh = 0.54) => { P.root.updateMatrixWorld(true); return P.arms[i].sh.localToWorld(V(0, -Lh, 0)); };
  const armDir = (P, i) => { P.root.updateMatrixWorld(true); const a = P.arms[i].sh.localToWorld(V(0, 0, 0)), b = P.arms[i].sh.localToWorld(V(0, -1, 0)); return b.sub(a).normalize(); };
  const cam = (pos, tgt, fov = 40) => { camera.userData.tgt = tgt.clone(); camSet(pos, tgt, fov); };
  const STRIDE = k => 2 * HIP_H * Math.sin(0.48 * k);
  const latOf = yaw => V(Math.cos(yaw), 0, -Math.sin(yaw)), fwdOf = yaw => V(Math.sin(yaw), 0, Math.cos(yaw));
  const nar = (P, t, pos, camPos, gest = []) => { place(P, pos, faceYaw(pos, camPos)); say(P, t); blink(P, t, 0.4);
    const op = gest.reduce((m, [c, w]) => Math.max(m, clamp((1 - Math.abs(t - c) / w) * 1.6)), 0); arm(P, 0, -0.5 * op - 0.05, 0.1 + 0.45 * op); arm(P, 1, -0.5 * op - 0.05, 0.1 + 0.45 * op); brows(P, 0.5 * op, 0); };
  const stand = (P, x, z, yaw, y = PAVE) => place(P, V(x, y, z), yaw);
  const idle = (P, t, off = 0) => { arm(P, 0, 0.03 * Math.sin(t * 0.8 + off), 0.06); arm(P, 1, 0.03 * Math.sin(t * 0.7 + off + 1), 0.06); P.body.rotation.y = Math.sin(t * 0.5 + off) * 0.04; blink(P, t, off); };
  const stroll = (P, x, z, dir, d, { k = 0.8, y = PAVE, yaw = dir > 0 ? 0 : Math.PI } = {}) => { place(P, V(x, y, z), yaw); walk(P, d / STRIDE(k) * Math.PI, k); groundSnap(P, y); };
  // seat a character on a vehicle: feet on the boards, tilting with it
  const seatOn = (P, veh, i = 0, t = 0, hands = null) => { const s = veh.userData.seats[i]; veh.updateMatrixWorld(true); place(P, veh.localToWorld(s.p.clone()), 0); P.root.quaternion.copy(veh.quaternion); sit(P, s.s); if (hands) hands.forEach((h, j) => pointArm(P, j, veh.localToWorld(h.clone()))); else { arm(P, 0, -0.78, -0.06); arm(P, 1, -0.78, -0.06); } blink(P, t, i + hsh(i, 3) * 3); };
  const drive = (name, x, z, dir, d, t, { gy = 0 } = {}) => { const v = VEH[name], U = v.userData; v.visible = true; v.position.set(x, gy, z); v.rotation.set(0, dir > 0 ? 0 : Math.PI, 0); U.roll(d); if (U.trot) U.trot(d, t); if (U.steer) U.steer(0);
    const P = C[DRIVER[name]]; if (P) { seatOn(P, v, 0, t, U.hands || RIM()); P.neck.rotation.y = 0.25 * Math.sin(t * 0.6 + z * 0.1); }
    if (name === 'OMNIBUS') [['p16', 1], ['p17', 4], ['p8', 5]].forEach(([k, i], j) => { seatOn(C[k], v, i, t); C[k].neck.rotation.y = 0.5 * Math.sin(t * 0.7 + j * 2); }); return v; };
  const RIM = (a = 0) => [-1, 1].map(s => BERSEY.wheel.clone().add(V(s * 0.17 * Math.cos(a), s * 0.17 * Math.sin(a) * 0.52, s * 0.17 * Math.sin(a) * 0.85)));
  // the crowd: walkers keep to four lanes (two per pavement), all at the same pace within a lane, so nobody meets
  const LANE = { ei: [5.77, -1], eo: [6.92, 1], wi: [-5.77, 1], wo: [-6.92, -1] };
  const crowd = (t, t0, list) => list.forEach(([k, lane, z], i) => { const [x, dir] = LANE[lane], P = C[k], v = lane[1] === 'i' ? 1.2 : 1.05, d = (t - t0) * v + hsh(i, 9) * 2, kk = P.o.skirt ? 0.42 : 0.72; stroll(P, x, z + dir * (t - t0) * v, dir, d, { k: kk }); blink(P, t, i * 0.7); P.neck.rotation.y = 0.3 * Math.sin(t * 0.8 + i * 1.7); });
  const shoppers = (t, list) => list.forEach(([k, side, z, a = 0], i) => { stand(C[k], side * 7.74, z, side * Math.PI / 2 + a); idle(C[k], t, i * 1.3); C[k].neck.rotation.y = 0.25 * Math.sin(t * 0.9 + i); });
  const smoke = (t, z0, z1, n = 16, col = '#8a8680', op = 0.2) => { let c = 0; for (let i = 0; i < S.chimneys.length && c < n; i += 3) { const p = S.chimneys[i]; if (p.z < z0 || p.z > z1) continue; c++; for (let j = 0; j < 7; j++) { const u = mod(t * 0.16 + j / 7 + hsh(i, 1), 1); spr(0, p.clone().add(V(u * 5 + Math.sin(u * 5 + i) * 0.4, u * 5.5, -u * 1.5)), 1.0 + u * 4.2, 1.0 + u * 4.2, col, op * Math.sin(Math.PI * Math.min(1, u * 1.15 + 0.05)) , i + u); } } };
  const birds = (t, c, R = 7) => BIRDS.forEach((b, i) => { const w = 0.55 + 0.1 * hsh(i, 2), a = t * w + i * 0.5 + hsh(i, 4), r = R + 2.5 * hsh(i, 5); b.visible = true; b.position.set(c.x + Math.cos(a) * r, c.y + Math.sin(t * 1.3 + i) * 0.7 + 2 * hsh(i, 6), c.z + Math.sin(a) * r); b.rotation.set(0, -a, 0); const f = Math.sin(t * 17 + i * 2) * 0.75; b.userData.w[0].rotation.z = -f; b.userData.w[1].rotation.z = f; });
  // night: lit lamps with halos, the six nearest really light the street; drifting mist
  const lampsOn = (focus, k = 1, far = 120, night = true) => { S.lampGlass.emissiveIntensity = 2.6 * k; const near = LAMPS.map(([x, z]) => ({ x, z, d: Math.hypot(x - focus.x, z - focus.z) })).sort((a, b) => a.d - b.d);
    near.slice(0, 6).forEach((l, i) => { PL[i].color.set('#ffc07a'); PL[i].intensity = 19 * k; PL[i].distance = 22; PL[i].decay = 1.5; PL[i].position.set(l.x * 0.97, 3.45, l.z); });
    for (const l of near) if (l.d < far) { const p = V(l.x, 3.55, l.z); spr(2, p, 1.1, 1.1, '#ffd89a', 0.55 * k); spr(2, p, 5.2, 5.2, '#ffa850', 0.16 * k); } };
  const mist = (t, c, n = 26, op = 0.10, R = 26) => { for (let i = 0; i < n; i++) { const x = mod(hsh(i, 1) * 30 + t * (0.35 + 0.3 * hsh(i, 2)), 30) - 15, z = c.z - R * 1.4 + hsh(i, 3) * R * 1.2; spr(0, V(x, 0.7 + hsh(i, 4) * 1.8, z), 9 + hsh(i, 5) * 6, 3 + hsh(i, 6) * 2, '#8a9ab8', op * (0.5 + 0.5 * hsh(i, 7)) * Math.min(1, (15 - Math.abs(x)) / 4)); } };
  const cabLamps = (k = 1, h = 1) => { const U = CAB.userData; CAB.updateMatrixWorld(true); LAMPGLASS.emissiveIntensity = 3.0 * k; const f = CAB.localToWorld(V(0, 0, 1)).sub(CAB.localToWorld(V(0, 0, 0))), toCam = camera.position.clone().sub(CAB.position).normalize(), face = clamp(f.dot(toCam) * 1.6);
    U.lamps.forEach((l, i) => { const p = CAB.localToWorld(l.clone()); HL[i].position.copy(p); HL[i].target.position.copy(CAB.localToWorld(l.clone().add(V(0, -1.2, 4.6)))); HL[i].target.updateMatrixWorld(); HL[i].intensity = 15 * k; if (face > 0) { spr(2, p, 0.5, 0.5, '#fff0c8', 0.7 * face * k * h); spr(2, p, 1.5, 1.5, '#ffc878', 0.13 * face * k * h); } });
    U.sides.forEach(l => { const p = CAB.localToWorld(l.clone()); if (face > 0.05) spr(2, p, 0.6, 0.6, '#ffd898', 0.4 * face * k); }); };

  // ---- the drunken drive: one continuous path from t = 0 to the impact at HIT, 4.3 m/s ----
  const DS = 0.05, SPD = 4.3, END_YAW = -1.35, TURN = 4.6, REST_X = -(WALL - 0.14) + 1.62;
  const theta = s => s < 0 ? 0.15 * Math.sin(0.55 * s) * clamp((s + 90) / 20) : lerp(0, END_YAW, ease(clamp(s / TURN)));
  const PATH = []; { let x = 1.35, z = 0; const back = []; for (let s = -DS; s > -80; s -= DS) { const th = theta(s); x -= Math.sin(th) * DS; z -= Math.cos(th) * DS; back.push([s, x, z, th]); } PATH.push(...back.reverse()); x = 1.35; z = 0; for (let s = 0; s < 20; s += DS) { const th = theta(s); PATH.push([s, x, z, th]); x += Math.sin(th) * DS; z += Math.cos(th) * DS; } }
  const hitI = PATH.findIndex(p => p[1] <= REST_X), S_HIT = PATH[hitI][0], Z_OFF = Z165 - 0.75 - PATH[hitI][2];
  const pathAt = s => { const f = clamp((s - PATH[0][0]) / DS, 0, PATH.length - 1.001), i = Math.floor(f), k = f - i, a = PATH[i], b = PATH[i + 1]; return { x: lerp(a[1], b[1], k), z: lerp(a[2], b[2], k) + Z_OFF, yaw: lerp(a[3], b[3], k) }; };
  const KH = PAVE + 0.007;
  const wheelY = (x, r, sn) => { const dx = (-x - KERB) / Math.max(0.3, sn); if (dx >= 0) return KH; const reach = Math.sqrt(r * r - (r - KH) ** 2); return dx > -reach ? KH - r + Math.sqrt(r * r - dx * dx) : 0; };
  const drunkS = t => t < HIT ? S_HIT - SPD * (HIT - t) : S_HIT - 0.07 * (1 - Math.exp(-(t - HIT) * 7));
  const poseCab = (t, P = C.smithN) => { const s = drunkS(t), p = pathAt(s), sn = Math.abs(Math.sin(p.yaw)), c = Math.cos(p.yaw), n = Math.sin(p.yaw); CAB.visible = true; CAB.rotation.order = 'YXZ';
    const h = [[-0.68, 1.05, 0.42], [0.68, 1.05, 0.42], [-0.74, -1.0, 0.5], [0.74, -1.0, 0.5]].map(([lx, lz, r]) => wheelY(p.x + lx * c + lz * n, r, sn));
    const fr = (h[0] + h[1]) / 2, re = (h[2] + h[3]) / 2, le = (h[1] + h[3]) / 2, ri = (h[0] + h[2]) / 2; const pit = Math.atan2(re - fr, 2.05), rol = Math.atan2(le - ri, 1.42); let y = (fr * 1.0 + re * 1.05) / 2.05;
    const fit = [[-0.68, 1.05], [0.68, 1.05], [-0.74, -1.0], [0.74, -1.0]].map(([lx, lz], i) => h[i] - (y - Math.sin(pit) * lz + Math.sin(rol) * lx)); y += Math.max(0, ...fit);
    const after = Math.max(0, t - HIT), rock = after > 0 ? Math.exp(-after * 3.2) * Math.sin(after * 17) : 0;
    CAB.position.set(p.x, y + Math.abs(rock) * 0.038 + (after > 0 ? 0 : 0.0092 * Math.abs(Math.sin(t * 6))), p.z); CAB.rotation.set(pit + (after > 0 ? -Math.abs(rock) * 0.035 : 0), p.yaw, rol + (after > 0 ? 0 : 0.012 * Math.sin(t * 6)));
    const st = Math.atan(2.05 * (pathAt(s + 0.3).yaw - pathAt(s - 0.3).yaw) / 0.6); const steer = t < HIT ? clamp(st, -0.5, 0.5) : -0.12; CAB.userData.steer(steer); CAB.userData.roll(s);
    if (P) { seatOn(P, CAB, 0, t, RIM(-steer * 1.6)); const lur = after > 0 ? 0.29 * Math.exp(-after * 2.2) * Math.min(1, after * 14) + 0.1 * Math.min(1, after * 3) : 0; P.body.rotation.x = 0.05 + lur; P.body.rotation.z = (after > 0 ? 0.05 : 0.10) * Math.sin(t * 1.9 + 0.6); RIM(-steer * 1.6).forEach((hh, j) => pointArm(P, j, CAB.localToWorld(hh)));
      P.neck.rotation.set(0.12 + 0.12 * Math.sin(t * 1.3) + lur * 0.5, 0.22 * Math.sin(t * 1.1), 0.2 * Math.sin(t * 1.7 + 1)); P.eyes.forEach((e, i) => { e.scale.y = Math.min(e.scale.y, after > 0 && after < 1.2 ? 1.15 : 0.42 + 0.12 * Math.sin(t * 2 + i)); }); brows(P, after > 0 ? 0.9 : 0.25, -0.5); }
    return p; };
  const CRASH = pathAt(S_HIT);
  // the shop window: whole until HIT, then teeth of glass in the frame, shards on the ground, the display knocked over
  const GOODS = S.shop165.goods.children.slice(1).map(o => ({ o, p: o.position.clone() })); const _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _e = new THREE.Euler();
  const wreck = t => { const a = Math.max(0, t - HIT), broken = t >= HIT - 0.045; S.shop165.glaz.visible = !broken; S.broken.visible = broken; SHARDS.visible = broken;
    GOODS.forEach(({ o, p }, i) => { if (!broken) { o.position.copy(p); o.rotation.set(0, 0, 0); return; } const tf = 0.5 + 0.15 * hsh(i, 1), u = Math.min(a, tf) / tf, y1 = PAVE + 0.16; o.position.set(p.x + (hsh(i, 2) - 0.5) * 0.35 * u, lerp(p.y, y1, u) + Math.sin(Math.PI * u) * 0.45, lerp(p.z, -1.25 - 0.9 * hsh(i, 3), u)); o.rotation.set(-1.57 * u, hsh(i, 4) * 2 * u, 0); });
    if (broken) { for (let i = 0; i < NSH; i++) { const vx = (hsh(i, 1) < 0.72 ? 1 : -0.5) * (0.6 + 2.6 * hsh(i, 2)), vy = 0.4 + 2.6 * hsh(i, 3), vz = (hsh(i, 4) - 0.5) * 3.6, y0 = 0.9 + 2.2 * hsh(i, 5), G = 9.8, gnd = PAVE + 0.012 + 0.01 * hsh(i, 6); const tf = (vy + Math.sqrt(vy * vy + 2 * G * (y0 - gnd))) / G, u = Math.min(a, tf);
        const x = -WALL + vx * u, z = Z165 - 0.6 + (hsh(i, 7) - 0.5) * 4.6 + vz * u * 0.5, y = a < tf ? y0 + vy * u - G * u * u / 2 : gnd; const sp = a < tf ? u * (6 + 9 * hsh(i, 8)) : 0; _e.set(a < tf ? sp : -Math.PI / 2, a < tf ? sp * 0.7 : 0, hsh(i, 9) * 6); _q.setFromEuler(_e); const sc = 0.45 + 1.1 * hsh(i, 10); _m.compose(V(x, y, z), _q, V(sc, sc, sc)); SHARDS.setMatrixAt(i, _m); } SHARDS.instanceMatrix.needsUpdate = true;
      if (a < 2.6) for (let i = 0; i < 26; i++) { const u = clamp(a / (1.3 + hsh(i, 11))), r = 0.5 + 2.6 * easeOut(u); spr(0, V(-WALL + 0.35 + hsh(i, 12) * r, 0.4 + hsh(i, 13) * 1.8 + u * 0.7, Z165 - 0.6 + (hsh(i, 14) - 0.5) * 3.2 * (0.6 + u)), 0.7 + 2.1 * u, 0.7 + 2.1 * u, '#a4988a', 0.19 * (1 - u) * Math.min(1, a * 12), i); } } };
  const night = (focus, o = {}) => { look(L.NIGHT, { focus, size: 22, near: 0.1, far: 700, ...o }); S.street.visible = true; S.awnings.visible = false; S.barrow.visible = false; lightWindows(1); lampsOn(focus); };
  const day = (focus, o = {}) => { look(L.DAY, { focus, size: 34, near: 0.15, far: 900, ...o }); S.street.visible = true; S.awnings.visible = true; S.barrow.visible = true; lightWindows(0); S.lampGlass.emissiveIntensity = 0; };
  const seller = t => { stand(C.flora, 4.78, -4.0, -Math.PI / 2 + 0.15); idle(C.flora, t, 2); arm(C.flora, 0, -0.75 + 0.25 * Math.sin(t * 2.1), 0.1); C.flora.neck.rotation.y = 0.45 * Math.sin(t * 0.8); stand(C.sweep, -4.78, -1.8, Math.PI / 2 + 0.2); idle(C.sweep, t, 1); };
  const court = (o = {}) => { S.court.visible = true; look(L.COURT, { focus: COURT, size: 9, far: 60, ...o }); PL[0].color.set('#ffe0b0'); PL[1].color.set('#ffe0b0'); PL[0].position.set(COURT.x - 2.6, 4.2, 0.4); PL[1].position.set(COURT.x + 2.6, 4.2, 0.4); PL[0].intensity = PL[1].intensity = 14; PL[2].color.set('#dce8f4'); PL[2].position.set(COURT.x + 6, 4, 0); PL[2].intensity = 16; PL[3].color.set('#ffe8cc'); PL[3].position.set(COURT.x, 3.8, -2.4); PL[3].intensity = 8; };
  const CO = (x, y, z) => V(COURT.x + x, y, COURT.z + z);
  const courtroom = t => {
    const M = C.mag; place(M, CO(0, 0.9, -4.5), 0); sit(M, 0.562); arm(M, 0, -0.9, -0.12); arm(M, 1, -0.9, -0.12); blink(M, t, 0.3);
    place(C.clerk, CO(-1.9, 0, -2.78), 0); sit(C.clerk, 0.455); blink(C.clerk, t, 1.4); pointArm(C.clerk, 0, CO(-1.88 + 0.05 * Math.sin(t * 7), 0.94, -2.3)); pointArm(C.clerk, 1, CO(-1.62, 0.94, -2.28)); C.clerk.neck.rotation.x = 0.4;
    place(C.pc, CO(-3.35, 0.323, -0.95), Math.PI / 2); arm(C.pc, 0, 0, 0.05); arm(C.pc, 1, 0, 0.05); blink(C.pc, t, 2);
    place(C.pc2, CO(1.8, 0.001, 1.45), Math.PI); arm(C.pc2, 0, 0, 0.05); arm(C.pc2, 1, 0, 0.05); blink(C.pc2, t, 0.9);
    [['p1', -3.1, 3.5], ['p0', -1.75, 3.5], ['p9', 0.95, 3.5], ['p6', 2.4, 3.5], ['p5', -2.5, 4.8], ['p11', -0.7, 4.8], ['p2', 0.75, 4.8], ['p13', 3.4, 4.8]].forEach(([k, x, z], i) => { const P = C[k]; place(P, CO(x, 0, z - 0.02), Math.PI); sit(P, 0.482); arm(P, 0, -0.75, -0.08); arm(P, 1, -0.75, -0.08); blink(P, t, i * 0.8); P.neck.rotation.y = 0.12 * Math.sin(t * 0.7 + i); });
  };
  const smithDock = t => { const M = C.smithC; place(M, CO(0, 0.323, 1.14), Math.PI); [0, 1].forEach(i => pointArm(M, i, CO(i ? -0.33 : 0.33, 1.335, 0.68))); blink(M, t, 0.6); return M; };

  // ================= SHOTS =================
  const hideAll = () => {
    for (const s of [...NRM, ...BLOB, ...GLOW]) s.visible = false; ni = bli = gi = 0;
    for (const o of Object.values(PROPS)) o.visible = false; BIRDS.forEach(b => b.visible = false); offLights(); LAMPGLASS.emissiveIntensity = 0.12;
    S.street.visible = false; S.court.visible = false; SHARDS.visible = false; S.shop165.glaz.visible = true; S.broken.visible = false; GOODS.forEach(({ o, p }) => { o.position.copy(p); o.rotation.set(0, 0, 0); }); CAB.rotation.order = 'XYZ';
    PINOUT = {};
  };
  const shake = (t, k = 1) => { const a = t - HIT; if (a < 0) return V(0, 0, 0); const e = Math.exp(-a * 5) * 0.14 * k; return V(Math.sin(a * 71) * e, Math.sin(a * 83 + 1) * e, Math.sin(a * 59 + 2) * e); };
  const TR = 3.3;   // horse traffic, m/s
  const SHOTS = [
    // ---- 1. In 1897, a taxi driver made history (midnight, New Bond Street: a cab weaves out of the mist) ----
    ['hook', 0, 3.45, t => {
      const p = pathAt(drunkS(t)); night(V(0, 0, p.z + 2)); poseCab(t);
      const u = easeInOut(range(t, 0, 3.45)); cam(V(p.x + lerp(-3.2, -2.0, u), lerp(1.5, 1.25, u), p.z + lerp(16, 8.4, u)), V(p.x + lerp(-0.7, 0.05, u), lerp(3.1, 2.75, u), p.z), 46);
      cabLamps(); mist(t, V(0, 0, p.z + 3));
    }],
    // ---- 2. after crashing his cab while intoxicated. (alongside: the driver sways on his box) ----
    ['sway', 3.45, 6.15, t => {
      const p = pathAt(drunkS(t)); night(V(0, 0, p.z)); poseCab(t);
      const u = easeInOut(range(t, 3.45, 6.15)); cam(V(p.x * 0.6 - lerp(2.5, 1.9, u), lerp(2.35, 2.6, u), p.z + lerp(4.5, 3.35, u)), V(p.x * 0.6 + 0.62, 2.12, p.z + 0.2), 40); cabLamps(0.8, 0.5); mist(t, V(0, 0, p.z - 3), 20, 0.08);
    }],
    // ---- 3. His name was George Smith, (daylight: beside his new cab, a touch of the hat) ----
    ['george', 6.15, 8.35, t => {
      day(V(4, 0, 9)); const v = CAB; v.visible = true; v.position.set(3.2, 0, 10.6); v.rotation.set(0, 0, 0); v.userData.steer(0); v.userData.roll(0);
      const M = C.smith, u = easeInOut(range(t, 6.15, 8.35)), cp = V(lerp(3.4, 3.9, u), lerp(1.75, 1.72, u), lerp(17.4, 16.3, u)); stand(M, 5.0, 12.9, faceYaw(V(5.0, 0, 12.9), cp)); idle(M, t, 0.4);
      const hk = ease(range(t, 6.75, 7.05)) * (1 - ease(range(t, 7.6, 7.95))); if (hk > 0) { const tg = M.root.localToWorld(V(-0.33, 1.83, 0.24)); pointArm(M, 0, tg); const r = M.arms[0].sh.rotation; r.x *= hk; r.z = lerp(-0.06, r.z, hk); M.neck.rotation.x = 0.1 * hk; }
      brows(M, 0.35 * hk, 0); drive('HANSOM2', -2.2, 9 - (t - 6.15) * TR, -1, t * TR, t); crowd(t, 6.15, [['p1', 'eo', -2], ['p0', 'eo', -6.5], ['p4', 'eo', 5.4], ['p5', 'wi', -4], ['p11', 'wi', -9], ['p2', 'wo', 2], ['p13', 'wo', -7], ['p10', 'ei', -9]]);
      shoppers(t, [['p7', 1, 8.6, 0.3]]); cam(cp, V(lerp(4.62, 4.86, u), lerp(1.62, 1.66, u), 12.2), 42);
    }],
    // ---- 4. and he was driving through London in one of the world's earliest electric taxis. (the street, full of life) ----
    ['city', 8.35, 12.4, t => {
      const e = t - 8.35; day(V(0, 0, 4), { size: 46 }); const zc = -7.5 + e * TR; const v = CAB; v.visible = true; v.position.set(2.2, 0, zc); v.rotation.set(0, 0, 0); v.userData.steer(0.03 * Math.sin(t * 2)); v.userData.roll(e * TR); seatOn(C.smith, v, 0, t, RIM());
      drive('OMNIBUS', -2.2, 9.5 - e * TR, -1, e * TR, t); drive('HANSOM1', -2.2, -21 - e * TR, -1, e * TR + 1, t); drive('GROWLER', 2.2, -18 + e * TR, 1, e * TR + 2, t); drive('HANSOM2', 2.2, -29.5 + e * TR, 1, e * TR + 0.6, t); drive('DRAY', -2.2, -8 - e * TR, -1, e * TR + 1.7, t);
      crowd(t, 8.35, [['p0', 'wi', 3], ['p1', 'wi', 7.4], ['p2', 'wi', -6], ['p3', 'wi', -14], ['p4', 'wo', 12.5], ['p5', 'wo', 5], ['p6', 'wo', -3], ['p7', 'ei', 13], ['p9', 'ei', 6.8], ['p10', 'ei', -2], ['p11', 'ei', -11], ['p12', 'eo', 1], ['p13', 'eo', 5.2], ['p14', 'eo', -8], ['p15', 'eo', -17], ['p18', 'wo', 9], ['p19', 'wo', -11], ['p20', 'ei', 2.6], ['p21', 'ei', -6.4], ['p22', 'eo', -3.5], ['p23', 'eo', -12.5], ['p24', 'wi', -1.4], ['p25', 'wi', -10]]);
      shoppers(t, [['boy', -1, 9.5]]); seller(t); smoke(t, -80, 10); birds(t, V(-1, 9.5, -8));
      const u = easeInOut(range(t, 8.35, 12.4)); cam(V(lerp(-1.2, 0.2, u), lerp(9.6, 4.3, u), lerp(23.5, 18.2, u)), V(lerp(-0.2, 0.9, u), lerp(2.6, 2.3, u), lerp(-3, 1, u)), 46);
    }],
    // ---- 5. On September 10th, his cab suddenly swerved (from the rooftops, the lamps running off into the fog) ----
    ['night', 12.4, 14.95, t => {
      night(V(0, 0, -6), { size: 30 }); poseCab(t); const u = easeInOut(range(t, 12.4, 14.95)); cam(V(lerp(-3.6, -2.4, u), lerp(12.5, 9.2, u), lerp(15, 12.4, u)), V(lerp(0.4, -1.2, u), lerp(2.4, 0.9, u), lerp(-14, -5, u)), 46); cabLamps(); mist(t, V(0, 0, 0), 26, 0.12);
    }],
    // ---- 6. across the road and crashed into a building on New Bond Street. ----
    ['crash', 14.95, 18.85, t => {
      night(V(-4, 0, 0)); poseCab(t); wreck(t); const u = ease(range(t, 14.95, 16.1)), w = easeInOut(range(t, 16.3, 18.85)), cp = V(lerp(3.9, -0.6, 0.35 * u + 0.65 * w), lerp(1.5, 1.75, w), lerp(9.6, 9.0, w)); cam(cp.add(shake(t)), V(lerp(-1.6, -6.7, u), lerp(1.7, 1.85, w), lerp(-0.6, 1.6, u)).add(shake(t, 0.6)), lerp(46, 40, w)); cabLamps(t < HIT ? 1 : 0.35 + 0.65 * (hsh(Math.floor(t * 16), 3) > 0.45 || t > 17.4 ? 1 : 0)); mist(t, V(-2, 0, 2), 14, 0.06);
    }],
    // ---- 7. A police officer stopped him and discovered he was intoxicated. ----
    ['police', 18.85, 22.7, t => {
      night(V(-5, 0, 4)); poseCab(t, null); wreck(t); cabLamps(0.55);
      const M = C.smithN, P = C.pc, sx = -5.95, sz = 3.75; stand(M, sx, sz, 0.12); const sw = Math.sin(t * 1.9); M.body.rotation.z = 0.085 * sw; M.body.rotation.x = 0.06 + 0.04 * Math.sin(t * 1.3); arm(M, 0, 0.15 * Math.sin(t * 1.6), 0.18 + 0.1 * sw); arm(M, 1, -0.12 * Math.sin(t * 1.4), 0.2 - 0.1 * sw); M.neck.rotation.set(0.1, 0.15 * Math.sin(t), -0.15 * sw); blink(M, t, 0.2); M.eyes.forEach(e => e.scale.y = Math.min(e.scale.y, 0.45)); brows(M, 0.4, -0.6);
      const z1 = sz + 1.42, spd = 1.75, tw = 20.0, zp = t < tw ? z1 + (tw - t) * spd * 1 : z1; if (t < tw) stroll(P, sx, zp, -1, (t - 18) * spd, { k: 0.85 }); else stand(P, sx, z1, Math.PI); blink(P, t, 1.2); brows(P, 0, 0.5);
      const halt = ease(range(t, 19.45, 19.75)) * (1 - ease(range(t, 20.35, 20.65))); if (halt > 0) arm(P, 0, lerp(P.arms[0].sh.rotation.x, -1.5, halt), 0.1); else if (t >= tw) arm(P, 0, 0, 0.08);
      const lk = ease(range(t, 20.2, 20.6)); arm(P, 1, lerp(t < tw ? P.arms[1].sh.rotation.x * 0.3 : 0, -1.42, lk), 0.08); const gr = ease(range(t, 20.65, 20.9)) * (1 - ease(range(t, 21.7, 22.1))); if (gr > 0) { const tg = M.root.localToWorld(V(-0.18, 1.72, 0.42)); const r0 = M.arms[0].sh.rotation.clone(); pointArm(M, 0, tg); const r = M.arms[0].sh.rotation; r.x = lerp(r0.x, r.x, gr); r.z = lerp(r0.z, r.z, gr); }
      { const h = handAt(P, 1, 0.66), dir = armDir(P, 1); LANTERN.visible = true; LANTERN.position.copy(h).add(V(0, 0, 0)); LANTERN.rotation.set(0, Math.PI, 0); if (lk < 1) { const hang = handAt(P, 1, 0.72); LANTERN.position.lerpVectors(hang, h, lk); } const lp = LANTERN.localToWorld(V(0, 0.01, 0.13)); FL.position.copy(lp); const face = M.root.localToWorld(V(0, 1.62, 0.2)); FL.target.position.lerpVectors(lp.clone().add(V(0, -0.8, -2)), face, lk); FL.target.updateMatrixWorld(); FL.intensity = 5 - 2.7 * lk; spr(2, lp, 0.36, 0.36, '#fff0c8', 0.6); spr(2, lp, 1.0, 1.0, '#ffd080', 0.2); void dir; }
      const u = easeInOut(range(t, 18.85, 22.7)); cam(V(lerp(1.2, 0.3, u), lerp(1.85, 1.75, u), lerp(8.6, 7.2, u)), V(-5.95, lerp(1.5, 1.52, u), lerp(4.6, 4.42, u)), lerp(46, 39, u)); lookAt(P, M.root.localToWorld(V(0, 1.6, 0)), 0.8); mist(t, V(-4, 0, 4), 10, 0.05);
    }],
    // ---- 8. Smith admitted what happened, pleaded guilty (the police court: the dock, seen from the bench) ----
    ['plea', 22.7, 25.05, t => {
      court(); courtroom(t); const M = smithDock(t); const nod = 0.42 * ease(range(t, 24.3, 24.55)) * (1 - 0.35 * ease(range(t, 24.7, 25.0))), ad = Math.sin(Math.PI * range(t, 23.0, 23.6)) * 0.22; lookAt(M, CO(0, 2.4, -4.3), 0.7); M.neck.rotation.x += nod + ad; brows(M, 0.5, -0.8);
      const u = easeInOut(range(t, 22.7, 25.05)); cam(CO(lerp(2.0, 1.25, u), lerp(2.2, 1.95, u), lerp(-2.6, -1.95, u)), CO(lerp(-0.3, 0, u), lerp(1.45, 1.55, u), 1.3), 44); [['p1'], ['p0'], ['p9'], ['p6']].forEach(([k]) => lookAt(C[k], CO(0, 1.8, 1.1), 0.7)); lookAt(C.pc, CO(0, 1.8, 1.1), 0.8); lookAt(C.pc2, CO(0, 2.2, -4), 0.7);
    }],
    // ---- 9. in court, and was fined 20 shillings. (over his shoulder, up at the magistrate) ----
    ['fine', 25.05, 27.7, t => {
      court(); courtroom(t); const M = smithDock(t), J = C.mag; lookAt(M, CO(0, 2.4, -4.3), 0.8); lookAt(J, CO(0, 1.7, 1.1), 0.9); brows(J, 0, 0.6);
      const pk = ease(range(t, 25.7, 25.98)) * (1 - ease(range(t, 26.75, 27.05))); pointArm(J, 0, CO(-0.3, 2.17, -3.92)); { const r = J.arms[0].sh.rotation, a = r.clone(); r.set(lerp(a.x, -1.72 + 0.09 * Math.sin((t - 25.98) * 11) * (t > 25.98 ? 1 : 0), pk), 0, lerp(a.z, -0.1, pk)); } pointArm(J, 1, CO(0.42, 2.17, -3.92));
      const u = easeInOut(range(t, 25.05, 27.7)); cam(CO(-0.72, lerp(2.3, 2.36, u), lerp(3.1, 2.35, u)), CO(lerp(0.0, 0.05, u), lerp(2.3, 2.42, u), -4.3), lerp(44, 29, u)); lookAt(C.pc, CO(0, 2.2, -4.3), 0.8);
    }],
    // ---- 10. But here's what made this incident historic. (the narrator, on the pavement) ----
    ['nar', 27.7, 30.35, t => {
      const e = t - 27.7; day(V(4, 0, 4)); const u = easeInOut(range(t, 27.7, 30.35)), cp = V(lerp(3.95, 4.15, u), lerp(1.6, 1.62, u), lerp(13.5, 12.6, u)); nar(C.nar, t, V(5.0, PAVE, 9.0), cp, [[28.2, 0.55], [29.35, 0.7]]);
      drive('OMNIBUS', -2.2, 0 - e * TR, -1, e * TR, t); drive('HANSOM1', 2.2, -17 + e * TR, 1, e * TR, t); drive('GROWLER', -2.2, 14.5 - e * TR, -1, e * TR + 1, t); { const v = CAB; v.visible = true; v.position.set(2.2, 0, -8.5 + e * TR); v.rotation.set(0, 0, 0); v.userData.steer(0); v.userData.roll(e * TR); seatOn(C.e2, v, 0, t, RIM()); }
      crowd(t, 27.7, [['p0', 'eo', -1.5], ['p3', 'eo', 4.9], ['p6', 'eo', -8], ['p15', 'eo', -13], ['p7', 'ei', -1.5], ['p9', 'ei', -8], ['p5', 'wi', 0], ['p11', 'wi', -7], ['p12', 'wo', 5], ['p13', 'wo', -4], ['p2', 'wo', -12], ['p18', 'eo', -4.8], ['p19', 'ei', -12], ['p20', 'wi', 4.5], ['p21', 'wi', -3.6], ['p22', 'ei', -16], ['p23', 'eo', -17]]); shoppers(t, [['p10', 1, 3.6, 0.35], ['p4', 1, 2.35, -0.35]]); seller(t); smoke(t, -80, 0); birds(t, V(-3, 9, -9), 5); cam(cp, V(4.86, 1.72, 9.0), 42); lookAt(C.nar, camera.position, 0.9);
    }],
    // ---- 11. George Smith became the first person recorded as being arrested and prosecuted for drunk driving, ----
    ['first', 30.35, 36.25, t => {
      const e = t - 30.35, z = 5.6 + e * 0.82; night(V(-5, 0, z)); poseCab(20, null); wreck(20); cabLamps(0.5); const M = C.smithN, P = C.pc, ds = e * 0.82;
      stroll(M, -7.2, z, 1, ds, { k: 0.5 }); M.body.rotation.z = 0.045 * Math.sin(t * 2.4); M.body.rotation.x = 0.1; M.neck.rotation.set(0.32, 0.12 * Math.sin(t), 0.1 * Math.sin(t * 2.4)); M.eyes.forEach(q2 => q2.scale.y = 0.4); arm(M, 1, 0, 0.02); arm(M, 0, 0.12 * Math.sin(t * 2), 0.12);
      M.root.updateMatrixWorld(true); const slv = M.arms[1].sh.localToWorld(V(0.115, -0.33, 0.02)); let px = -5.77; stroll(P, px, z + 0.05, 1, ds, { k: 0.5 }); for (let it = 0; it < 4; it++) { const d = pointArm(P, 0, slv); px += (0.65 - d) * 1.05; P.root.position.x = px; } pointArm(P, 0, slv); arm(P, 1, -0.2, 0.06); blink(P, t, 1);
      { LANTERN.visible = true; LANTERN.position.copy(handAt(P, 1, 0.72)); LANTERN.rotation.set(0, 0, 0); const lp = LANTERN.localToWorld(V(0, 0.01, 0.13)); FL.position.copy(lp); FL.target.position.copy(lp).add(V(-0.1, -0.5, 2)); FL.target.updateMatrixWorld(); FL.intensity = 14; spr(2, lp, 0.36, 0.36, '#fff0c8', 0.55); spr(2, lp, 1.0, 1.0, '#ffd080', 0.18); }
      const u = range(t, 30.35, 36.25); cam(V(lerp(-6.3, -6.4, u), lerp(1.6, 1.75, u), z + lerp(5.3, 5.8, u)), V(-6.44, lerp(1.5, 1.62, u), z - 0.6), 46); mist(t, V(-3, 0, z), 14, 0.07);
    }],
    // ---- 12. and this happened just weeks after electric taxis first appeared on London's streets. (a string of Hummingbirds) ----
    ['weeks', 36.25, 41.0, t => {
      const e = t - 36.25; day(V(0, 0, 0), { size: 40 }); [['CAB', 'smith', -7.5], ['CAB2', 'e2', -14.5], ['CAB3', 'e3', -21.5]].forEach(([n, k, z0], i) => { const v = VEH[n]; v.visible = true; v.position.set(2.2, 0, z0 + e * TR); v.rotation.set(0, 0, 0); v.userData.steer(0.04 * Math.sin(t * 1.7 + i)); v.userData.roll(e * TR + i); seatOn(C[k], v, 0, t, RIM(0.1 * Math.sin(t * 1.7 + i))); C[k].neck.rotation.y = 0.2 * Math.sin(t * 0.9 + i); });
      drive('HANSOM1', -2.2, 6.5 - e * TR, -1, e * TR, t); drive('OMNIBUS', -2.2, 19 - e * TR, -1, e * TR + 1, t); drive('DRAY', 2.2, -34 + e * TR, 1, e * TR, t); drive('GROWLER', -2.2, -6 - e * TR, -1, e * TR + 2, t);
      crowd(t, 36.25, [['p1', 'ei', 9], ['p2', 'ei', -4], ['p3', 'ei', -10], ['p5', 'eo', -3], ['p6', 'eo', -9], ['p7', 'eo', -14.5], ['p9', 'wi', -3], ['p10', 'wi', 1], ['p11', 'wi', -9], ['p12', 'wi', -14], ['p13', 'wo', 8], ['p14', 'wo', 2.5], ['p15', 'wo', -6], ['p18', 'ei', 2.4], ['p19', 'ei', -15], ['p20', 'eo', 1.6], ['p21', 'eo', -19], ['p22', 'wi', -5.8], ['p23', 'wo', -1.6], ['p24', 'wo', -11]]); seller(t);
      // people at the kerb stop to stare; the newspaper boy holds up his paper
      [['boy', 4.8, 4.4, -1.35], ['p0', 4.8, 6.1, -1.7], ['p4', 4.8, -1.6, -1.35]].forEach(([k, x, z, y], i) => { stand(C[k], x, z, y); idle(C[k], t, i); lookAt(C[k], VEH[['CAB', 'CAB', 'CAB2'][i]].localToWorld(V(0, 2.1, 0.6)), 0.8); }); { const B = C.boy, up = ease(range(t, 37.0, 37.4)); arm(B, 0, -0.2, 0.06 + 2.75 * up + 0.12 * Math.sin(t * 7) * up); PAPERS.visible = true; PAPERS.position.copy(handAt(B, 0, 0.8)); PAPERS.rotation.set(0, -1.35, 0); }
      smoke(t, -80, 6); birds(t, V(-2, 9.5, -6));
      const u = easeInOut(range(t, 36.25, 41.0)); cam(V(lerp(-0.1, -0.35, u), lerp(1.15, 2.6, u), lerp(9.0, 15.8, u)), V(lerp(1.9, 1.6, u), lerp(1.9, 2.4, u), lerp(-4, 3, u)), 46);
    }],
    // ---- 13. (end card: dusk, a rise over the rooftops) ----
    ['end', 41.0, 42.8, t => {
      const e = t - 41.0; look(L.DUSK, { focus: V(0, 0, 0), size: 50, near: 0.3, far: 900 }); S.street.visible = true; S.awnings.visible = false; S.barrow.visible = false; lightWindows(0.75); lampsOn(V(0, 0, 4), 0.7, 130); LAMPGLASS.emissiveIntensity = 2;
      { const v = CAB; v.visible = true; v.position.set(2.2, 0, 1 + e * TR); v.rotation.set(0, 0, 0); v.userData.steer(0); v.userData.roll(e * TR); seatOn(C.smith, v, 0, t, RIM()); } drive('HANSOM1', -2.2, 4 - e * TR, -1, e * TR, t); drive('GROWLER', 2.2, -11 + e * TR, 1, e * TR, t); drive('OMNIBUS', -2.2, -10 - e * TR, -1, e * TR, t);
      crowd(t, 41.0, [['p0', 'wi', -2], ['p1', 'wi', 4], ['p2', 'wo', -5], ['p3', 'wo', 2], ['p5', 'ei', 3], ['p6', 'ei', -6], ['p7', 'eo', 0], ['p9', 'eo', -9], ['p12', 'wi', -12], ['p13', 'ei', -13], ['p18', 'ei', -1.8], ['p19', 'eo', 4.4], ['p20', 'eo', -4.6], ['p21', 'wo', -10], ['p22', 'wi', -7], ['p23', 'wo', 7], ['p24', 'ei', 7.5], ['p25', 'eo', -14]]); smoke(t, -90, 10, 18, '#8a7a7c', 0.24);
      const u = easeInOut(range(t, 40.4, 43.2)); cam(V(lerp(-1, -3.2, u), lerp(7, 24, u), lerp(20, 34, u)), V(0, lerp(3, 4, u), lerp(0, -22, u)), 46);
    }],
  ];

  const applyShot = (sh, t) => {
    CAST.forEach(P => { P.root.visible = false; P.root.scale.setScalar(1); P.root.rotation.order = 'XYZ'; P.eyes.forEach(e => e.scale.y = 1); if (P.neck) P.neck.rotation.set(0, 0, 0); });
    hideAll(); sh[3](t);
    CAST.forEach(P => { if (P === C.nar || !P.root.visible) return; neutral(P); if (P === C.smithC || (P === C.smithN && t > HIT)) frown(P); });
    if (window.CAM) cam(V(...window.CAM[0]), V(...window.CAM[1]), window.CAM[2] || 40);
    sky.position.copy(camera.position); skyMat.uniforms.ctime.value = t;
  };
  const DISS = ['george', 'night', 'plea', 'nar', 'weeks', 'end'];
  window.renderFrame = tIn => {
    const t = Math.min(tIn, DURATION - 1 / FPS);
    const i = SHOTS.findIndex(s => t >= s[1] && t < s[2]), sh = SHOTS[Math.max(0, i)];
    const prevShot = DISS.includes(sh[0]) && i > 0 && t < sh[1] + DISSOLVE ? SHOTS[i - 1] : null;
    if (prevShot) { applyShot(prevShot, t); composer.render(); prevCtx.clearRect(0, 0, 1080, 1920); prevCtx.drawImage(renderer.domElement, 0, 0); prevCanvas.style.opacity = 1 - ease(range(t, sh[1], sh[1] + DISSOLVE)); }
    else prevCanvas.style.opacity = 0;
    applyShot(sh, t);
    composer.render();
    updateOverlay(t, PINOUT); { const k = ease(range(t, NEWS[0], NEWS[0] + 0.5)) * (1 - ease(range(t, NEWS[1] - 0.35, NEWS[1]))); renderer.domElement.style.filter = k > 0.01 ? `blur(${(5 * k).toFixed(2)}px) brightness(${(1 - 0.35 * k).toFixed(3)})` : ''; renderer.domElement.style.transform = k > 0.01 ? `scale(${1 + 0.025 * k})` : ''; }
  };
  window.overlayEvents = overlayEvents;
  window.DBG = { S, C, camera, SHOTS, PROPS, ANIMALS: {}, scene, renderer, info: { S_HIT, CRASH, swerve: HIT - S_HIT / SPD } };
  window.DURATION = DURATION;
  window.renderFrame(0);
  window.ready = true;
}
init().catch(e => { console.error(e); window.initError = String(e && e.stack || e); });
