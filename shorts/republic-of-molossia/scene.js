// "The Republic of Molossia", a vertical low-poly documentary Short about Kevin Baugh's micronation near Dayton, Nevada.
// Every frame is a pure function of time. Only the narrator's mouth follows the narration; nobody else opens their mouth.
import { THREE, clamp, lerp, range, ease, easeOut, easeInOut, rng, V, mesh, box, cyl, at, createRenderer } from './engine.js';
import { rest, arm, talk, blink, brows, walk, resetLegs, groundSnap, sit, neutral, HIP_H } from './blocky.js';
import { make } from './cast.js';
import { buildSets, S, ROAD_Z, BORDER_Z, FLAGPOLE, GOV, CUSTOMS, SIGN, MARKER, MAILBOX, INFO, TRACK_Z, BBQ, OFFICE, BERLIN, FOREST } from './sets.js';
import { makeSUV, makeTrabant, makePassport, makeStamp, makeCoin, makeNote, makeDoughTube, makeEnvelope, makeFlashlight, makePen, makePaper, makeLectern, makeSpatula, makePin, sm } from './props.js';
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

// the war map on the office wall: the overlay's SVG with its arc drawn, the labels set in the page's own typeface
async function wallMapTexture() {
  const src = await (await fetch('warmap.svg')).text();
  const labels = [...src.matchAll(/<text x="([\d.]+)" y="([\d.]+)" font-family="Rubik" font-weight="(\d+)" font-size="(\d+)" letter-spacing="(\d+)" fill="([^"]+)" text-anchor="(\w+)">([^<]*)<\/text>/g)];
  const svg = src.replace('stroke-dashoffset="1"', 'stroke-dashoffset="0"').replace(/<text[^>]*>[^<]*<\/text>/g, '');
  const img = new Image(); img.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg); await img.decode();
  const c = document.createElement('canvas'); c.width = 1920; c.height = 1120; const g = c.getContext('2d'); g.drawImage(img, 0, 0, 1920, 1120); g.scale(2, 2);
  for (const [, x, y, w, sz, ls, fill, anchor, txt] of labels) { g.font = `${w} ${sz}px Rubik`; g.letterSpacing = ls + 'px'; g.fillStyle = fill; g.textAlign = anchor === 'middle' ? 'center' : anchor; g.fillText(txt, +x, +y); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}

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
    DAWN: { top: '#2a4a7a', mid: '#f0b88a', bottom: '#c8a890', fog: ['#e4bc9c', 300, 2600], hemiC: ['#ffe0c8', '#7a6450', 0.9], keyC: ['#ffc890', 2.4], dir: V(0.85, 0.24, 0.35), exposure: 1.08, glowC: '#ffa860', glowDir: V(0.85, 0.1, 0.35), clouds: 0.35, cloudC: '#ffd8b8', cloudS: '#9a7a8a' },
    DAY: { top: '#3a74c4', mid: '#cfe0ee', bottom: '#c8b498', fog: ['#d8dce0', 300, 2800], hemiC: ['#f4f6f8', '#8a7a64', 1.05], keyC: ['#fff2dc', 2.5], dir: V(0.45, 0.85, 0.5), exposure: 1.05, glowC: '#fff8e0', glowDir: V(0.45, 0.7, 0.5), clouds: 0.3, cloudC: '#ffffff', cloudS: '#a2acba' },
    GOLD: { top: '#3a5a8a', mid: '#f0c8a0', bottom: '#d8c8b4', fog: ['#e8c8b0', 200, 2400], hemiC: ['#ffe4d0', '#7a6a60', 0.95], keyC: ['#ffc890', 2.4], dir: V(0.7, 0.3, 0.55), exposure: 1.05, glowC: '#ffb070', glowDir: V(0.7, 0.12, 0.55), clouds: 0.4, cloudC: '#ffe0c0', cloudS: '#9a8a9a' },
    DUSK: { top: '#22365e', mid: '#f0a880', bottom: '#c8b4bc', fog: ['#d8a898', 300, 2800], hemiC: ['#ffd0c0', '#5a5a74', 0.8], keyC: ['#ff9a60', 2.0], dir: V(0.8, 0.14, 0.3), exposure: 1.2, glowC: '#ff9050', glowDir: V(0.8, 0.05, 0.3), clouds: 0.45, cloudC: '#ffc090', cloudS: '#6a5a7a' },
    OFFICE: { top: '#c8ccd0', mid: '#c8ccd0', bottom: '#888', hemiC: ['#fff4e4', '#6a5a48', 1.15], keyC: ['#fff0d8', 0], exposure: 1.2 },
    BERLIN: { top: '#060a18', mid: '#1c2442', bottom: '#0a0c12', fog: ['#141a2a', 40, 460], hemiC: ['#5a6a9a', '#2a2a30', 0.75], keyC: ['#9ab0e0', 0.55], dir: V(-0.3, 0.8, 0.4), exposure: 1.55 },
    FOREST: { top: '#070b14', mid: '#141e2e', bottom: '#06080a', fog: ['#121a26', 10, 80], hemiC: ['#5a6a8e', '#1e221e', 1.0], keyC: ['#9ab0d8', 0.9], dir: V(0.3, 1, 0.4), exposure: 2.0 },
  };
  const look = (Lp, o) => env({ ...Lp, ...o });

  // ================= WORLD =================
  buildSets(scene, { wallTex: await wallMapTexture() });
  const FL = new THREE.SpotLight('#fff4dc', 0, 30, 0.32, 0.45, 1.2); FL.castShadow = true; FL.shadow.mapSize.set(1024, 1024); FL.shadow.bias = -0.0005; scene.add(FL, FL.target);
  const HL = [0, 1].map(() => { const s = new THREE.SpotLight('#fff2d8', 0, 60, 0.42, 0.5, 1.0); scene.add(s, s.target); return s; });
  const PL = [0, 1, 2, 3].map(() => { const p = new THREE.PointLight('#ffb060', 0, 40, 1.4); scene.add(p); return p; });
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
  for (const k of ['nar', 'kevin', 'kevin83', 'sol2', 'g1', 'g2', 'v1', 'v2', 'v3', 'b1', 'b2']) C[k] = add(make(k));
  const SUV = makeSUV('#8a96a0'); scene.add(SUV);
  const TRABANT = makeTrabant('#9ab0b4'); scene.add(TRABANT);
  const PASS = makePassport(); scene.add(PASS); const STAMP = makeStamp(); scene.add(STAMP);
  const ENV = makeEnvelope(); scene.add(ENV); const PEN = makePen(); scene.add(PEN);
  const LECTERN = makeLectern(); scene.add(LECTERN); const SPAT = makeSpatula(); scene.add(SPAT); const TORCH = makeFlashlight(); scene.add(TORCH);
  const PROPS = { SUV, TRABANT, PASS, STAMP, ENV, PEN, LECTERN, SPAT, TORCH };
  // static things on the president's desk: a decree being signed, valora notes and coins, a tube of cookie dough
  const OF = (x, y, z) => V(OFFICE.x + x, OFFICE.y + y, OFFICE.z + z);
  const DESK_Y = 0.76;
  const PAPER = makePaper(); PAPER.position.set(0.3, DESK_Y + 0.0015, -1.1); S.office.add(PAPER);
  const MONEY = new THREE.Group(); MONEY.position.set(0, 0, 0); S.office.add(MONEY);
  // the notes are fanned at slightly different tilts so no two lie in one plane
  [[0.74, -0.8, 0.3, '5', '#4a7a5a', 0.012], [0.8, -0.76, -0.25, '10', '#6a4a8a', -0.016], [0.72, -0.72, 0.85, '1', '#8a5a3a', 0.02]].forEach(([x, z, r, v, c, tilt], i) => { const n = makeNote(v, c); n.position.set(x, DESK_Y + 0.0025 + i * 0.003, z); n.rotation.set(tilt, r, -tilt * 0.5, 'YXZ'); MONEY.add(n); });
  for (let s = 0; s < 3; s++) for (let k = 0; k < 2 + s * 2; k++) { const c = makeCoin(0.016 + 0.002 * (s % 2), s === 1 ? '#c8c8cc' : '#c8a858'); c.position.set(0.68 + s * 0.06, DESK_Y + 0.002 + k * 0.0041, -0.97 + s * 0.02 + (k % 2) * 0.002); c.rotation.y = k; MONEY.add(c); }
  const DOUGH = makeDoughTube(); DOUGH.position.set(0.8, DESK_Y, -1.14); DOUGH.rotation.y = 0.12; MONEY.add(DOUGH);
  const PINS = [makePin('#d22018'), makePin('#2a5aa8')]; PINS[0].position.set(0.592, 0.079, 0.036); PINS[1].position.set(-0.786, -0.115, 0.036); PINS.forEach(p => S.wallMap.add(p));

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
  const along = (pts, t, t0, speed) => { const d = Math.max(0, (t - t0) * speed); return alongD(pts, d); };
  const alongD = (pts, d) => { let acc = 0;
    for (let i = 0; i < pts.length - 1; i++) { const a = V(pts[i][0], 0, pts[i][1]), b = V(pts[i + 1][0], 0, pts[i + 1][1]), l = a.distanceTo(b);
      if (d <= acc + l) { const p = a.lerp(b, (d - acc) / l); return { p, yaw: Math.atan2(b.x - pts[i][0], b.z - pts[i][1]), d, moving: true }; } acc += l; }
    const n = pts.length; return { p: V(pts[n - 1][0], 0, pts[n - 1][1]), yaw: Math.atan2(pts[n - 1][0] - pts[n - 2][0], pts[n - 1][1] - pts[n - 2][1]), d: acc, moving: false }; };
  const pathLen = pts => { let s = 0; for (let i = 0; i < pts.length - 1; i++) s += Math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]); return s; };
  // the height of the walking surface: the yard's gravel, the round pad at the flagpole, the drive, the road, the sand
  const GY = (x, z) => { if (Math.abs(z - ROAD_Z) < 3.5) return 0.041; if (Math.abs(x) < 2.3 && z > 19.99 && z < 24.51) return 0.023; if (Math.hypot(x - FLAGPOLE.x, z - FLAGPOLE.z) < 2.0) return 0.061; if (Math.abs(x) < 26 && z > -14.5 && z < 19.5) return 0.016; return 0.001; };
  const walkRoute = (P, pts, t, t0, speed, { k = 0.8, yaw: yawEnd = null, gy = GY } = {}) => { const w = along(pts, t, t0, speed); const y = gy(w.p.x, w.p.z);
    place(P, V(w.p.x, y, w.p.z), !w.moving && yawEnd !== null ? yawEnd : w.yaw);
    if (w.moving && t >= t0) { walk(P, (w.d / STRIDE(k)) * Math.PI, k); groundSnap(P, y); }
    return w; };
  const stand = (P, x, z, yaw, gy = GY) => place(P, V(x, gy(x, z), z), yaw);
  const idle = (P, t, off = 0) => { arm(P, 0, 0.02 * Math.sin(t * 0.8 + off), 0.06); arm(P, 1, 0.02 * Math.sin(t * 0.7 + off + 1), 0.06); P.body.rotation.y = Math.sin(t * 0.5 + off) * 0.03; blink(P, t, off); };
  const attention = (P, t, off = 0) => { arm(P, 0, 0, 0.03); arm(P, 1, 0, 0.03); blink(P, t, off); };
  const salute = (P, k = 1) => { P.root.updateMatrixWorld(true); const tg = P.root.localToWorld(V(-0.24, 1.70, 0.30)); if (k >= 1) pointArm(P, 0, tg); else { pointArm(P, 0, tg); const r = P.arms[0].sh.rotation; r.x *= k; r.z *= k; } };
  const waveArm = (P, t, i = 1) => arm(P, i, -0.25, 2.45 + 0.35 * Math.sin(t * 9));
  const nar = (P, t, pos, camPos, gest = []) => { place(P, pos, faceYaw(pos, camPos)); say(P, t); blink(P, t, 0.4);
    const op = gest.reduce((m, [c, w]) => Math.max(m, clamp((1 - Math.abs(t - c) / w) * 1.6)), 0); arm(P, 0, -0.5 * op - 0.05, 0.1 + 0.45 * op); arm(P, 1, -0.5 * op - 0.05, 0.1 + 0.45 * op); brows(P, 0.5 * op, 0); };
  const flagWave = (pole, t, k = 1) => pole.userData.flag.userData.wave(t, k);
  // fireworks: a rising trail, then a ball of sparks falling and fading
  const burst = (c, t, t0, col, n = 46, R = 16) => { const u = t - t0; if (u < -0.7 || u > 2.0) return;
    if (u < 0) { const k = (u + 0.7) / 0.7; spr(2, c.clone().add(V(0, -40 * (1 - k), 0)), 1.4, 1.4, '#ffe8c0', 0.9); return; }
    for (let i = 0; i < n; i++) { const th = hsh(i, t0) * Math.PI * 2, ph = Math.acos(2 * hsh(i, t0 + 1) - 1); const dir = V(Math.sin(ph) * Math.cos(th), Math.cos(ph), Math.sin(ph) * Math.sin(th));
      const p = c.clone().addScaledVector(dir, R * (1 - Math.exp(-u * 3))).add(V(0, -3 * u * u, 0)); spr(2, p, 1.5, 1.5, col, clamp(1 - u / 2.0) * 0.95); } };
  const suvY = (x, z, yaw) => { const c = Math.cos(yaw), s2 = Math.sin(yaw); let y = -1; for (const [wx, wz] of [[-0.86, 1.45], [0.86, 1.45], [-0.86, -1.45], [0.86, -1.45]]) for (const e of [-0.13, 0.13]) { const lx = wx + e; y = Math.max(y, GY(x + lx * c + wz * s2, z - lx * s2 + wz * c)); } return y - 0.001; };
  const DESK = OF(0.3, DESK_Y, -0.9);

  // ================= SHOTS =================
  const hideAll = () => {
    for (const s of [...NRM, ...BLOB, ...GLOW]) s.visible = false; ni = bli = gi = 0;
    for (const o of Object.values(PROPS)) o.visible = false; offLights();
    S.pole.userData.hoist(1); flagWave(S.pole, 0, 0); S.gdrPole.userData.hoist(1); S.dePole.userData.hoist(0);
    S.mailbox.userData.setDoor(0); S.mailbox.userData.setFlag(0); PASS.userData.mark.visible = false; PASS.scale.setScalar(1); STAMP.scale.setScalar(1);
    S.loco.position.set(-14, 0.015, TRACK_Z); SUV.userData.wheels.forEach(w => w.rotation.x = 0);
    S.flagL.userData.flag.userData.wave(0, 0.3); S.flagR.userData.flag.userData.wave(0, 0.3);
    PAPER.visible = true; MONEY.visible = true;
    PINOUT = {};
  };

  const POLE = FLAGPOLE;
  const SHOTS = [
    // ---- 1. This man created his own country in the middle of America, (dawn: the president raises the flag) ----
    ['hook', 0, 3.85, t => {
      look(L.DAWN, { focus: V(0, 0, 8), size: 40, near: 0.3, far: 4000 });
      const k = easeInOut(range(t, 0.2, 3.7)); S.pole.userData.hoist(lerp(0.12, 1, k)); flagWave(S.pole, t, 0.45 + 0.55 * k);
      const K = C.kevin, ph = t * 2.6, rp = [0, 1].map(i => V(POLE.x + 0.09, 1.45 + 0.32 * (0.5 + 0.5 * Math.sin(ph + i * Math.PI)), POLE.z + (i ? 0.03 : -0.03)));
      let kx = 0.55; for (let it = 0; it < 3; it++) { place(K, V(POLE.x + kx, GY(POLE.x, POLE.z), POLE.z), -Math.PI / 2); K.body.rotation.x = 0.15; const d = Math.min(...[0, 1].map(i => pointArm(K, i, rp[i]))); kx += 0.67 - d; }   // stand back just enough that the nearer hand closes on the halyard, never into the pole
      lookAt(K, V(POLE.x, 4.5, POLE.z), 0.8); blink(K, t, 1);
      stand(C.g1, -1.05, 10.0, 0); attention(C.g1, t, 2); stand(C.g2, 1.1, 10.05, 0); attention(C.g2, t, 3);
      const u = easeOut(range(t, 0, 3.85)); cam(V(lerp(26, -3.0, u), lerp(34, 2.5, u), lerp(58, 18.6, u)), V(lerp(0, 0.2, u), lerp(1, 3.5, u), lerp(6, 9, u)), 40);
    }],
    // ---- 2. complete with its own president, military, (low angle: a salute under the flag, two guards) ----
    ['mil', 3.85, 5.95, t => {
      look(L.DAWN, { focus: V(0, 0, 9), size: 20 }); flagWave(S.pole, t, 1);
      const K = C.kevin; stand(K, 0, 10.25, 0); salute(K, ease(range(t, 4.0, 4.35))); arm(K, 1, 0, 0.03); blink(K, t, 1); brows(K, 0.1, 0.2);
      const gk = ease(range(t, 5.05, 5.35)); stand(C.g1, -1.15, 9.75, 0); attention(C.g1, t, 2); salute(C.g1, gk); stand(C.g2, 1.15, 9.75, 0); attention(C.g2, t, 3); salute(C.g2, gk);
      const u = easeInOut(range(t, 3.85, 5.95)); cam(V(lerp(1.4, 1.0, u), lerp(0.5, 0.55, u), lerp(14.6, 13.9, u)), V(0, lerp(3.2, 3.5, u), 9.6), 46);
    }],
    // ---- 3. and even a war against another country. (the office: the president points at East Germany on the wall map) ----
    ['war', 5.95, 8.8, t => {
      look(L.OFFICE, { focus: OFFICE, size: 6 }); PL[0].color.set('#ffe8c8'); PL[0].intensity = 9; PL[0].position.copy(OF(0, 2.5, -0.6)); PL[1].color.set('#d8e4f0'); PL[1].intensity = 5; PL[1].position.copy(OF(-2.5, 1.6, 0.4)); PL[2].color.set('#ffe0c0'); PL[2].intensity = 3; PL[2].position.copy(OF(0.8, 1.8, 1.2));
      const K = C.kevin, N = OF(1.3, 0, -1.55); place(K, N, faceYaw(N, OF(0.4, 0, 1.6)) - 0.3); S.wallMap.updateMatrixWorld(true); const pin = PINS[0].getWorldPosition(V(0, 0, 0));
      const pk = ease(range(t, 6.3, 6.7)); if (pk > 0) { pointArm(K, 0, pin); const r = K.arms[0].sh.rotation; r.x *= pk; r.z *= pk; } else arm(K, 0, 0, 0.06); arm(K, 1, 0, 0.06);
      lookAt(K, t < 7.7 ? pin : camera.position, 0.85); blink(K, t, 1); brows(K, t > 7.7 ? 0.35 : 0, t < 7.7 ? 0.4 : 0);
      const u = easeInOut(range(t, 5.95, 8.8)); cam(OF(lerp(0.15, 0.35, u), 1.58, lerp(1.45, 1.0, u)), OF(lerp(0.5, 0.6, u), 1.62, -2.2), 46);
    }],
    // ---- 4. His name is Kevin Baugh, and his country is called the Republic of Molossia. (the narrator at the welcome sign) ----
    ['nar1', 8.8, 13.75, t => {
      look(L.DAY, { focus: V(-2, 0, 20), size: 24 }); flagWave(S.pole, t, 1);
      const u = easeInOut(range(t, 8.8, 13.75)), cp = V(lerp(-5.6, -5.3, u), lerp(1.55, 1.6, u), lerp(28.4, 27.7, u));
      nar(C.nar, t, V(-4.75, GY(-4.75, 22.55), 22.55), cp, [[9.9, 0.8], [12.4, 0.9]]);
      const K = C.kevin; stand(K, -2.2, 18.3, faceYaw(V(-2.2, 0, 18.3), cp)); const wk = range(t, 9.3, 9.6) * (1 - range(t, 11.6, 11.9)); if (wk > 0) { waveArm(K, t); const r = K.arms[1].sh.rotation; r.z *= ease(wk); r.x *= ease(wk); } else arm(K, 1, 0, 0.05); arm(K, 0, 0, 0.05); blink(K, t, 2);
      stand(C.g1, -0.9, 18.9, Math.PI * 0.08); attention(C.g1, t, 2);
      cam(cp, V(-4.6, 1.85, 22.4), 46); lookAt(C.nar, camera.position, 0.9);
    }],
    // ---- 5. Located in the Nevada desert, Molossia looks like an ordinary piece of land. (aerial) ----
    ['aerial', 13.75, 18.25, t => {
      look(L.DAY, { focus: V(0, 0, 4), size: 70, near: 0.5, far: 4000 }); flagWave(S.pole, t, 1);
      S.loco.position.x = -18 + (t - 13.75) * 1.4;
      SUV.visible = true; SUV.position.set(-160 + (t - 13.75) * 16, suvY(-160 + (t - 13.75) * 16, ROAD_Z + 1.7, Math.PI / 2), ROAD_Z + 1.7); SUV.rotation.set(0, Math.PI / 2, 0);
      const u = easeInOut(range(t, 13.75, 18.25)); cam(V(lerp(-78, -56, u), lerp(66, 50, u), lerp(118, 92, u)), V(lerp(2, 0, u), lerp(12, 9, u), lerp(-20, -14, u)), 40);
      project('mol', V(0, 3, 4));
    }],
    // ---- 6. But Kevin runs it like an actual nation. (at his desk, signing a decree) ----
    ['runs', 18.25, 21.0, t => {
      look(L.OFFICE, { focus: OFFICE, size: 6 }); PL[0].color.set('#ffe8c8'); PL[0].intensity = 9; PL[0].position.copy(OF(0, 2.5, -0.6)); PL[1].color.set('#d8e4f0'); PL[1].intensity = 5; PL[1].position.copy(OF(-2.5, 1.6, 0.4)); PL[2].color.set('#ffe0c0'); PL[2].intensity = 3; PL[2].position.copy(OF(-0.8, 1.6, 1.0));
      const K = C.kevin; place(K, OF(0.3, 0, -1.75), 0); sit(K, 0.505); K.body.rotation.x = 0.14;
      const pp = OF(0.3 + 0.04 * Math.sin(t * 7) - 0.03, DESK_Y + 0.075, -1.12 + 0.02 * Math.sin(t * 3.1)); pointArm(K, 0, pp); pointArm(K, 1, OF(0.52, DESK_Y + 0.1, -1.18));
      const h = handAt(K, 0, 0.56); PEN.visible = true; PEN.position.copy(h).add(V(0, -0.07, 0.01)); PEN.rotation.set(0.35, 0, 0.2); lookAt(K, OF(0.3, DESK_Y, -1.1), 0.9); blink(K, t, 1);
      const u = easeInOut(range(t, 18.25, 21.0)); cam(OF(lerp(-1.5, -1.3, u), lerp(1.2, 1.16, u), lerp(1.9, 1.6, u)), OF(0.25, lerp(1.08, 1.04, u), -1.4), 40);
    }],
    // ---- 7. It has its own flag, (the blue, white and green flag against the sky) ----
    ['flag', 21.0, 22.35, t => {
      look(L.DAY, { focus: V(0, 0, 9), size: 20 }); flagWave(S.pole, t, 1.25);
      const u = easeInOut(range(t, 21.0, 22.35)); cam(V(lerp(3.4, 3.0, u), lerp(1.4, 1.6, u), lerp(14.2, 13.6, u)), V(1.0, 6.75, 9.0), lerp(30, 27, u));
    }],
    // ---- 8. currency, (valora notes and coins on the desk, and the cookie dough) ----
    ['money', 22.35, 23.15, t => {
      look(L.OFFICE, { focus: OFFICE, size: 6 }); PL[0].color.set('#ffe8c8'); PL[0].intensity = 9; PL[0].position.copy(OF(0, 2.5, -0.6)); PL[2].color.set('#ffe0c0'); PL[2].intensity = 3; PL[2].position.copy(OF(0.3, 1.6, 0.2));
      const u = easeInOut(range(t, 22.35, 23.15)); cam(OF(lerp(0.76, 0.76, u), lerp(1.52, 1.42, u), lerp(-0.66, -0.7, u)), OF(0.77, DESK_Y, -0.95), 40);
    }],
    // ---- 9. passports, (the customs station: an entry stamp) ----
    ['passport', 23.15, 24.05, t => {
      look(L.DAY, { focus: CUSTOMS, size: 8 });
      const pp = V(2.74, 1.15, 17.3); PASS.visible = true; PASS.position.copy(pp); PASS.rotation.set(0, Math.PI / 2, 0); PASS.updateMatrixWorld(true);
      const hit = 23.5, lift = t < hit ? 0.16 * ease(range(t, 23.2, 23.38)) * (1 - ease(range(t, 23.38, hit))) : 0.16 * ease(range(t, hit + 0.18, hit + 0.38));
      PASS.userData.mark.visible = t >= hit; const mk = PASS.userData.mark.getWorldPosition(V(0, 0, 0));
      STAMP.visible = true; STAMP.position.copy(mk).add(V(0, lift + 0.0005, 0)); STAMP.rotation.set(0, Math.PI / 2, 0); STAMP.scale.setScalar(1.4);
      const K = C.kevin; place(K, V(3.3, 0.1, 17.25), -Math.PI / 2); K.body.rotation.x = 0.26; pointArm(K, 0, STAMP.position.clone().add(V(0, 0.27, 0))); arm(K, 1, -0.3, 0.1); lookAt(K, mk, 0.9); blink(K, t, 2);
      const u = easeInOut(range(t, 23.15, 24.05)); cam(V(lerp(2.02, 2.1, u), lerp(1.4, 1.36, u), lerp(16.45, 16.55, u)), V(2.78, 1.22, 17.3), 40);
    }],
    // ---- 10. government, (Government House) ----
    ['gov', 24.05, 24.75, t => {
      look(L.DAY, { focus: GOV, size: 14 }); flagWave(S.pole, t, 1);
      stand(C.g1, GOV.x + 1.05, GOV.z + 2.85, 0); attention(C.g1, t, 2);
      const u = easeInOut(range(t, 24.05, 24.75)); cam(V(lerp(-6.4, -6.8, u), lerp(1.55, 1.6, u), lerp(12.6, 11.9, u)), V(GOV.x + 0.2, 2.0, GOV.z + 1.5), 44);
    }],
    // ---- 11. and even national holidays. (Founder's Day: the speech, the barbecue, the bunting) ----
    ['holiday', 24.75, 26.85, t => {
      look(L.GOLD, { focus: BBQ.clone().add(V(2, 0, 1)), size: 16 });
      const lp = BBQ.clone().add(V(3.0, 0, -1.0)); LECTERN.visible = true; LECTERN.position.set(lp.x, GY(lp.x, lp.z), lp.z); LECTERN.rotation.set(0, 0, 0);
      const K = C.kevin; stand(K, lp.x, lp.z - 0.62, 0); const g = clamp((1 - Math.abs(t - 25.75) / 0.6) * 1.5); arm(K, 0, -0.7 - 0.9 * g, 0.2 + 0.3 * g); arm(K, 1, -0.7, 0.15); lookAt(K, V(lp.x, 1.5, 13), 0.7); blink(K, t, 1); brows(K, 0.3 * g, 0);
      const crowd = [['v1', 10.3, 12.0], ['v2', 11.65, 12.95], ['v3', 14.8, 12.2]]; crowd.forEach(([k, x, z], i) => { const P = C[k]; stand(P, x, z, faceYaw(V(x, 0, z), lp)); idle(P, t, i); lookAt(P, K.root.position.clone().add(V(0, 1.6, 0)), 0.7); if (t > 26.0) { const c = clamp((t - 26.0) * 3); arm(P, 0, -0.9 * c, 0.5 * c); arm(P, 1, -0.9 * c, 0.5 * c); P.arms[0].sh.rotation.y = 0.5 * c * Math.sin(t * 18); } });
      const G = C.g2; stand(G, BBQ.x - 0.65, BBQ.z + 0.05, Math.PI / 2); pointArm(G, 1, BBQ.clone().add(V(-0.05, 0.86 + 0.04 * Math.sin(t * 5), 0.05))); arm(G, 0, -0.1, 0.06); lookAt(G, BBQ.clone().add(V(0, 0.8, 0)), 0.8); blink(G, t, 3);
      const h = handAt(G, 1, 0.56); SPAT.visible = true; SPAT.position.copy(h); SPAT.quaternion.setFromUnitVectors(V(0, 1, 0), armDir(G, 1).negate());
      for (let i = 0; i < 14; i++) { const u2 = mod(t * 0.45 + hsh(i, 4), 1); spr(0, BBQ.clone().add(V(Math.sin(i + t) * 0.15 * u2, 0.95 + u2 * 2.2, (hsh(i, 5) - 0.5) * 0.3)), 0.4 + u2 * 1.1, 0.4 + u2 * 1.1, '#e8e2dc', 0.35 * (1 - u2)); }
      const u = easeInOut(range(t, 24.75, 26.85)); cam(V(lerp(12.0, 12.4, u), lerp(2.45, 2.35, u), lerp(18.4, 17.8, u)), V(lerp(12.6, 12.8, u), 1.2, 9.6), 44);
    }],
    // ---- 12. But here's where things get even crazier. (the narrator at the border marker, dusk) ----
    ['nar2', 26.85, 29.45, t => {
      look(L.DUSK, { focus: V(4, 0, 20), size: 20 }); flagWave(S.pole, t, 1);
      const u = easeInOut(range(t, 26.85, 29.45)), cp = V(lerp(6.9, 6.6, u), lerp(1.55, 1.6, u), lerp(25.7, 25.3, u));
      nar(C.nar, t, V(4.3, GY(4.3, 22.15), 22.15), cp, [[28.2, 0.8]]);
      cam(cp, V(4.1, 1.45, 22.1), 46); lookAt(C.nar, camera.position, 0.9);
    }],
    // ---- 13. Molossia officially claims to be at war with East Germany, (the office at night: the president studies the map; the map card) ----
    ['warmap', 29.45, 33.3, t => {
      look(L.OFFICE, { focus: OFFICE, size: 6, exposure: 1.0, hemiC: ['#c8d0e8', '#3a3430', 0.6] }); PL[0].color.set('#ffd8a0'); PL[0].intensity = 7; PL[0].position.copy(OF(0, 2.5, -0.6)); PL[1].color.set('#ffd8a0'); PL[1].intensity = 4; PL[1].position.copy(OF(0.3, 1.3, -0.9));
      const K = C.kevin; stand(K, OFFICE.x - 0.55, OFFICE.z - 1.95, Math.PI, () => 0); arm(K, 0, -0.1, 0.06); arm(K, 1, 0, 0.06); K.body.rotation.y = 0.1; lookAt(K, PINS[0].getWorldPosition(V(0, 0, 0)), 0.6); blink(K, t, 2);
      const u = easeInOut(range(t, 29.45, 33.3)); cam(OF(lerp(1.0, 0.85, u), lerp(1.5, 1.55, u), lerp(0.8, 0.4, u)), OF(-0.25, 1.62, -2.3), 46);
    }],
    // ---- 14. a country that stopped existing in 1990. (Berlin, 3 October 1990: the GDR flag comes down, fireworks) ----
    ['berlin', 33.3, 36.35, t => {
      const B = BERLIN; look(L.BERLIN, { focus: B.clone().add(V(0, 0, -10)), size: 30, far: 1500 });
      S.gdrPole.userData.hoist(lerp(1, 0.02, easeInOut(range(t, 33.5, 36.2)))); flagWave(S.gdrPole, t, 0.7); S.dePole.userData.hoist(lerp(0.02, 1, easeInOut(range(t, 33.5, 36.2)))); flagWave(S.dePole, t + 1.3, 0.7);
      TRABANT.visible = true; TRABANT.position.copy(B).add(V(-7.5, 0.04, -9.2)); TRABANT.rotation.set(0, Math.PI / 2, 0);
      const P1 = C.b1, P2 = C.b2; place(P1, B.clone().add(V(0.85, 0.161, -11.85)), Math.PI); idle(P1, t, 1); lookAt(P1, B.clone().add(V(-4, 7, -14)), 0.6);
      place(P2, B.clone().add(V(2.0, 0.161, -11.5)), Math.PI + 0.2); idle(P2, t, 2); const r = clamp((t - 34.0) * 3); arm(P2, 0, -2.3 * r, 0.25 * r); lookAt(P2, B.clone().add(V(10, 30, -60)), 0.7);
      for (const [x, y, z, t0, col] of [[-30, 48, -70, 33.4, '#ff6a4a'], [20, 58, -80, 33.9, '#ffd860'], [45, 44, -60, 34.6, '#80c8ff'], [-10, 62, -90, 35.1, '#ff5ab0'], [30, 52, -75, 35.7, '#ffffff'], [-40, 56, -65, 36.0, '#ffd860']]) burst(B.clone().add(V(x, y, z)), t, t0, col);
      PL[0].color.set('#ffc860'); PL[0].intensity = 14; PL[0].position.copy(B).add(V(-6, 6, -11)); PL[1].color.set('#ffc860'); PL[1].intensity = 10; PL[1].position.copy(B).add(V(8, 6, -11));
      const fl = [33.4, 33.9, 34.6, 35.1, 35.7, 36.0].reduce((m, f) => Math.max(m, t > f ? Math.exp(-(t - f) * 3) : 0), 0); PL[2].color.set('#ffe0c0'); PL[2].intensity = 30 * fl; PL[2].position.copy(B).add(V(0, 30, -40)); PL[2].distance = 120;
      const u = easeInOut(range(t, 33.3, 36.35)); cam(B.clone().add(V(lerp(-1.4, -1.0, u), lerp(1.5, 1.7, u), lerp(6.5, 5.5, u))), B.clone().add(V(0, lerp(4.5, 5.6, u), -14)), 50);
    }],
    // ---- 15. Kevin says the conflict dates back decades. (flashback: West Germany 1983, a night drill in the forest) ----
    ['army', 36.35, 38.75, t => {
      const F = FOREST; look(L.FOREST, { focus: F, size: 20, far: 600 });
      const fy = () => 0.013;
      const K = C.kevin83, w = walkRoute(K, [[F.x + 0.4, F.z - 9], [F.x + 0.4, F.z - 3]], t, 36.35, 0.85, { k: 0.6, gy: fy }); lookAt(K, V(w.p.x - 1, 1.3, w.p.z + 3), 0.5); K.eyes.forEach(e => e.scale.y = 0.35 + 0.2 * Math.sin(t * 1.3) ** 2); arm(K, 0, -0.25, 0.1); arm(K, 1, 0.15, 0.08);
      const S2 = C.sol2, w2 = walkRoute(S2, [[F.x - 0.9, F.z - 10.6], [F.x - 0.9, F.z - 4.6]], t, 36.35, 0.85, { k: 0.6, gy: fy }); const tgt = V(w2.p.x + 0.5 * Math.sin(t * 1.1), 0.2, w2.p.z + 5); pointArm(S2, 0, tgt.clone().add(V(0, 0.9, 0)));
      const h = handAt(S2, 0, 0.5), d = tgt.clone().sub(h).normalize(); TORCH.visible = true; TORCH.position.copy(h); TORCH.quaternion.setFromUnitVectors(V(0, 0, 1), d); FL.intensity = 30; FL.position.copy(h).addScaledVector(d, 0.16); FL.target.position.copy(tgt); FL.target.updateMatrixWorld(); blink(S2, t, 3);
      for (let i = 0; i < 26; i++) { const x = (hsh(i, 1) - 0.5) * 16, z = (hsh(i, 2) - 0.5) * 16; spr(0, V(F.x + x + Math.sin(t * 0.2 + i) * 0.6, 0.5 + hsh(i, 3) * 1.2, F.z - 5 + z), 3.5, 2.0, '#8a96aa', 0.09); }
      const u = easeInOut(range(t, 36.35, 38.75)); cam(V(F.x + lerp(1.7, 1.5, u), lerp(1.45, 1.55, u), F.z + lerp(-2.6, -0.4, u)), V(w.p.x - 0.3, 1.45, w.p.z), 46);
    }],
    // ---- 16. And although Molossia isn't recognized as an independent country by the United States, (posting a letter in the U.S. mail) ----
    ['notrec', 38.75, 43.3, t => {
      look(L.DAY, { focus: V(6, 0, 22), size: 18 }); flagWave(S.pole, t, 1);
      const K = C.kevin, end = V(7.5, 0, MAILBOX.z + 0.87), SPD = 1.4, route = []; for (let i = 0; i <= 16; i++) { const k = i / 16; route.push([(1 - k) ** 2 * 3.9 + 2 * k * (1 - k) * 5.4 + k * k * end.x, (1 - k) ** 2 * 22.9 + 2 * k * (1 - k) * end.z + k * k * end.z]); }   const w = walkRoute(K, route, t, 38.75, SPD, { k: 0.75 }); blink(K, t, 1);
      const tArr = 38.75 + pathLen(route) / SPD, turn = ease(range(t, tArr, tArr + 0.3)); if (!w.moving) K.root.rotation.y = lerp(w.yaw, Math.PI, turn);   // a smooth quarter-plus turn to face the box
      // timeline: door opens once he has turned; the arm comes up, the envelope slides in, the arm lifts clear, the door shuts, the arm drops, the flag goes up
      const slot = MAILBOX.clone().add(V(0, 1.13, 0.3)); const door = ease(range(t, 41.75, 42.0)) * (1 - ease(range(t, 42.72, 42.95))); S.mailbox.userData.setDoor(door); S.mailbox.userData.setFlag(ease(range(t, 43.0, 43.25)));
      ENV.visible = t < 42.95; const ins = ease(range(t, 42.35, 42.6)), ENV_IN = MAILBOX.z + 0.1, yT = 1.17;
      const qWalk = new THREE.Quaternion().setFromEuler(new THREE.Euler(0, K.root.rotation.y, 1.2)), qIn = new THREE.Quaternion().setFromEuler(new THREE.Euler(0, Math.PI / 2, 0));
      if (w.moving) { arm(K, 0, -0.35, 0.08); const h = handAt(K, 0, 0.56); ENV.position.copy(h).add(V(0, -0.02, 0)); ENV.quaternion.copy(qWalk); lookAt(K, slot, 0.4); }
      else {
        const k2 = ease(range(t, 42.0, 42.25)), k2b = ease(range(t, 42.25, 42.35)), k3 = ease(range(t, 42.6, 42.72)), k4 = ease(range(t, 42.95, 43.2));
        K.body.rotation.x = 0.05 * ease(range(t, 42.35, 42.5)) * (1 - ease(range(t, 42.6, 42.7)));
        const r = K.arms[0].sh.rotation; arm(K, 0, -0.35, 0.08); const R0 = [r.x, r.z]; K.root.updateMatrixWorld(true);
        const sh = K.arms[0].sh.getWorldPosition(V(0, 0, 0)), dx = 7.5 - sh.x, dy = yT - sh.y, zTip = sh.z - Math.sqrt(Math.max(0, 0.62 * 0.62 - dx * dx - dy * dy));   // a 0.62 m arm reaching along the slot's axis stops just outside the box
        pointArm(K, 0, V(7.5, yT, zTip)); const R1 = [r.x, r.z]; pointArm(K, 0, V(7.5, sh.y + 0.1, zTip)); const R2 = [r.x, r.z];   // R2: lifted level with the shoulder, above the door's swing
        let rx = lerp(lerp(R0[0], R2[0], k2), R1[0], k2b), rz = lerp(lerp(R0[1], R2[1], k2), R1[1], k2b); rx = lerp(rx, R2[0], k3); rz = lerp(rz, R2[1], k3); rx = lerp(rx, R0[0], k4); rz = lerp(rz, R0[1], k4); r.set(rx, 0, rz);
        const tip = handAt(K, 0, 0.62), inHand = tip.clone().add(V(0, lerp(-0.02, -0.04, k2), 0.02 * k2)), qT = new THREE.Quaternion().setFromEuler(new THREE.Euler(0, K.root.rotation.y, 1.2));
        if (t < 42.35) { ENV.position.copy(k2 > 0 ? inHand : handAt(K, 0, 0.56).add(V(0, -0.02, 0))); ENV.quaternion.slerpQuaternions(qT, qIn, k2); }
        else { const z0 = t < 42.6 ? inHand.z : ENV_IN; ENV.position.set(7.5, yT - 0.04, lerp(z0, ENV_IN, ins)); ENV.quaternion.copy(qIn); }
        lookAt(K, slot, 0.9);
      }
      arm(K, 1, 0, 0.05);
      const u = easeInOut(range(t, 38.75, 43.3)); const u2 = easeInOut(range(t, 40.6, 41.9)); cam(V(lerp(lerp(11.2, 10.8, u), 11.7, u2), lerp(1.45, 1.6, u2), lerp(lerp(27.6, 27.2, u), 22.2, u2)), V(lerp(lerp(6.0, 7.0, u), 7.6, u2), lerp(1.2, 1.1, u2), lerp(lerp(22.8, 23.2, u), 23.55, u2)), 44);
    }],
    // ---- 17. that hasn't stopped Kevin from running his own little nation. (the president gives visitors the tour) ----
    ['tour', 43.3, 46.85, t => {
      look(L.GOLD, { focus: V(-3, 0, 14), size: 18 }); flagWave(S.pole, t, 1);
      S.loco.position.x = -2.9 - (t - 43.3) * 0.9;
      const route = [[1.0, 13.75], [-5.5, 13.75]], K = C.kevin; const w = walkRoute(K, route, t, 43.3, 0.85, { k: 0.6 });
      const g = clamp((1 - Math.abs(t - 45.1) / 0.8) * 1.5); if (g > 0) { pointArm(K, 1, INFO.clone().add(V(0, 1.4, 0))); const r = K.arms[1].sh.rotation; r.x *= g; r.z *= g; } lookAt(K, g > 0.3 ? INFO.clone().add(V(0, 1.4, 0)) : V(w.p.x + 3, 1.6, 13.7), 0.8);
      [['v1', 1.3], ['v2', 2.55], ['v3', 3.75]].forEach(([k, off], i) => { const P = C[k]; const wv = walkRoute(P, [[1.0 + off, 13.75 + (i % 2 ? 0.45 : -0.25)], [-5.5 + off, 13.75 + (i % 2 ? 0.45 : -0.25)]], t, 43.3, 0.85, { k: 0.6 }); lookAt(P, g > 0.3 ? INFO.clone().add(V(0, 1.4, 0)) : K.root.position.clone().add(V(0, 1.6, 0)), 0.7); blink(P, t, i); });
      const u = easeInOut(range(t, 43.3, 46.85)); cam(V(lerp(-4.5, -5.2, u), lerp(1.9, 1.85, u), lerp(6.5, 6.8, u)), V(lerp(0.9, -1.8, u), 1.2, 13.7), 46);
    }],
    // ---- 18. Imagine driving through Nevada and accidentally crossing an international border. (a car turns in through the gate) ----
    ['drive', 46.85, 51.75, t => {
      look(L.GOLD, { focus: V(-4, 0, 24), size: 26 }); flagWave(S.pole, t, 1);
      const turn = []; for (let i = 0; i <= 12; i++) { const k = i / 12, a = V(-9, 0, 29.7), b = V(0, 0, 29.7), c = V(0, 0, 23.5); const p = a.clone().multiplyScalar((1 - k) ** 2).add(b.clone().multiplyScalar(2 * k * (1 - k))).add(c.clone().multiplyScalar(k * k)); turn.push([p.x, p.z]); }
      const pts = [[-42, 29.7], ...turn, [0, 17.8]], Lp = pathLen(pts); const uu = range(t, 46.85, 51.3), d = Lp * (1 - (1 - uu) ** 2);
      const w = alongD(pts, d); SUV.visible = true; SUV.position.set(w.p.x, suvY(w.p.x, w.p.z, w.yaw), w.p.z); SUV.rotation.set(0, w.yaw, 0); SUV.userData.wheels.forEach(wh => wh.rotation.x = d / 0.38);
      const u = easeInOut(range(t, 46.85, 51.75)); const tg = SUV.position.clone().lerp(V(0, 0, 20.5), ease(range(t, 47.2, 50.0))).add(V(0, lerp(1.1, 1.9, ease(range(t, 48.4, 49.6))), 0));   // aim higher as the title comes in, so the car sits below it
      cam(V(lerp(-17.5, -12.5, u), lerp(1.7, 2.3, u), lerp(38.6, 37.6, u)), tg, 40);   // across the highway, far enough back that the car never fills the frame
      const fw = fwdOf(w.yaw), toCam = camera.position.clone().sub(SUV.position).setY(0).normalize(), face = clamp(fw.dot(toCam) * 1.6);   // headlight glow only when the lamps face the camera
      if (face > 0) for (const s of [-1, 1]) spr(2, SUV.position.clone().addScaledVector(fw, 2.4).addScaledVector(latOf(w.yaw), s * 0.66).add(V(0, 0.92, 0)), 0.45, 0.45, '#fff4d8', 0.65 * face);
      const onGravel = clamp((24.4 - w.p.z) / 0.8), sp = clamp((Lp - d) / 6) * onGravel;   // dust only once the tyres leave the asphalt
      if (sp > 0) for (let i = 0; i < 10; i++) { const a = mod(t * 1.6 + hsh(i, 6), 1); spr(0, SUV.position.clone().addScaledVector(fw, -2.6 - a * 3).add(V((hsh(i, 7) - 0.5) * 1.5, 0.2 + a * 0.7, (hsh(i, 8) - 0.5) * 0.6)), 0.8 + a * 1.6, 0.6 + a * 1.2, '#d8c0a0', 0.3 * (1 - a) * sp); }
    }],
    // ---- 19. (title) a crane up over the compound at dusk ----
    ['title', 51.75, 53.6, t => {
      look(L.DUSK, { focus: V(0, 0, 8), size: 60, near: 0.5, far: 4000 }); flagWave(S.pole, t, 1);
      SUV.visible = true; SUV.position.set(0, suvY(0, 17.8, Math.PI), 17.8); SUV.rotation.set(0, Math.PI, 0);
      const K = C.kevin; stand(K, 1.55, 16.6, -Math.PI / 2 - 0.3); waveArm(K, t); arm(K, 0, 0, 0.05); blink(K, t, 1);
      const u = easeInOut(range(t, 51.75, 53.6)); cam(V(lerp(-9, -30, u), lerp(3.2, 34, u), lerp(31, 62, u)), V(0, lerp(1.5, 0, u), lerp(19, 8, u)), 44);
    }],
  ];

  const applyShot = (sh, t) => {
    CAST.forEach(P => { P.root.visible = false; P.root.scale.setScalar(1); P.root.rotation.order = 'XYZ'; P.eyes.forEach(e => e.scale.y = 1); if (P.neck) P.neck.rotation.set(0, 0, 0); });
    hideAll();
    sh[3](t);
    CAST.forEach(P => { if (P === C.nar || !P.root.visible) return; neutral(P); });
    if (window.CAM) cam(V(...window.CAM[0]), V(...window.CAM[1]), window.CAM[2] || 40);
    sky.position.copy(camera.position); skyMat.uniforms.ctime.value = t;
  };
  const DISS = ['aerial', 'warmap', 'army', 'title'];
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
