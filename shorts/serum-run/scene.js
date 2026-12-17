// "The Serum Run" (Alaska, 27 January - 2 February 1925), a vertical low-poly documentary Short.
// Every frame is a pure function of time. Only the narrator's mouth follows the narration; nobody else opens their mouth.
import { THREE, clamp, lerp, range, ease, easeOut, easeInOut, rng, V, mat, mesh, box, cyl, at, createRenderer } from './engine.js';
import { rest, arm, talk, blink, brows, walk, run, resetLegs, groundSnap, kneel, sit, crouch, neutral, frown, HIP_H } from './blocky.js';
import { make, DOGS } from './cast.js';
import { makeHusky, dogRest, dogBlink, dogPant, dogLook, dogWag, dogEars, dogStand, dogSit, dogLie, dogRun, dogTrot, dogGround } from './husky.js';
import { buildSets, S, H, HOSP, BED, STATUE, MAPPINS, trailH, makeSled, makePackage, makeSyringe } from './sets.js';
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
    uniforms: { top: { value: new THREE.Color('#000') }, mid: { value: new THREE.Color('#000') }, bottom: { value: new THREE.Color('#000') }, glowDir: { value: V(0, 0, -1) }, glowC: { value: new THREE.Color('#000') }, stars: { value: 0 } },
    vertexShader: 'varying vec3 vp; void main(){ vp = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }',
    fragmentShader: `uniform vec3 top; uniform vec3 mid; uniform vec3 bottom; uniform vec3 glowDir; uniform vec3 glowC; uniform float stars; varying vec3 vp;
      float h(vec3 p){ return fract(sin(dot(p, vec3(12.9898, 78.233, 45.164))) * 43758.5453); }
      void main(){ float y = vp.y; vec3 c = y > 0.0 ? mix(mid, top, smoothstep(0.0, 0.55, y)) : mix(mid, bottom, smoothstep(0.0, -0.3, y));
        float s = max(0.0, dot(normalize(vp), normalize(glowDir))); c += glowC * (pow(s, 3.0) * 0.9 + pow(s, 14.0) * 0.6) * smoothstep(-0.1, 0.25, y + 0.15);
        if (stars > 0.0) { vec3 q = floor(vp * 420.0); float r = h(q); c += vec3(0.85, 0.9, 1.0) * stars * step(0.996, r) * (0.5 + 0.5 * h(q + 1.7)) * smoothstep(0.05, 0.4, y); }
        gl_FragColor = vec4(c, 1.0); }` });
  const sky = new THREE.Mesh(new THREE.SphereGeometry(3000, 32, 16), skyMat); sky.renderOrder = -10; sky.frustumCulled = false; sky.userData.noAO = true; scene.add(sky);
  const env = ({ top = '#000', mid = '#000', bottom = '#000', fog = null, hemiC = ['#ffffff', '#444444', 0.5], keyC = ['#ffffff', 2], dir = V(0.4, 1, 0.3), focus = V(0, 0, 0), size = 30, exposure = 1, ao = true, near = 0.05, far = 3000, glowC = '#000', glowDir = V(0, 0.1, -1), stars = 0 }) => {
    camera.near = near; camera.far = far; camera.updateProjectionMatrix(); sky.scale.setScalar((far * 0.8) / 3000);
    skyMat.uniforms.top.value.set(top); skyMat.uniforms.mid.value.set(mid); skyMat.uniforms.bottom.value.set(bottom); skyMat.uniforms.glowDir.value.copy(glowDir).normalize(); skyMat.uniforms.glowC.value.set(glowC); skyMat.uniforms.stars.value = stars;
    if (fog) { if (!scene.fog) scene.fog = new THREE.Fog('#000', 1, 2); scene.fog.color.set(fog[0]); scene.fog.near = fog[1]; scene.fog.far = fog[2]; } else scene.fog = null;
    hemi.color.set(hemiC[0]); hemi.groundColor.set(hemiC[1]); hemi.intensity = hemiC[2];
    key.color.set(keyC[0]); key.intensity = keyC[1]; key.visible = keyC[1] > 0;
    key.target.position.copy(focus); key.position.copy(focus).addScaledVector(dir.clone().normalize(), 300);
    const c = key.shadow.camera; c.left = -size; c.right = size; c.top = size; c.bottom = -size; c.near = 1; c.far = 700; c.updateProjectionMatrix();
    renderer.toneMappingExposure = exposure;
    if (composer.aoPass) composer.aoPass.enabled = ao;
  };
  const L = {
    NIGHT: { top: '#04060c', mid: '#18203a', bottom: '#0c1018', fog: ['#182036', 30, 300], hemiC: ['#5a6a98', '#1a1c26', 0.55], keyC: ['#a8bce0', 0.35], dir: V(-0.3, 0.8, 0.45), exposure: 1.3, stars: 0.12 },
    STORM: { top: '#121824', mid: '#2a3448', bottom: '#1a2030', fog: ['#28324a', 6, 60], hemiC: ['#7080a8', '#20242c', 0.7], keyC: ['#a8bce0', 0.15], dir: V(-0.3, 0.8, 0.45), exposure: 1.3 },
    BLIZ: { top: '#7c8898', mid: '#aab4c2', bottom: '#9aa4b2', fog: ['#a6b0be', 8, 95], hemiC: ['#dce4ee', '#606878', 1.0], keyC: ['#e8eef8', 0.35], dir: V(-0.4, 0.8, 0.3), exposure: 1.0 },
    DUSK: { top: '#1c2a48', mid: '#6a7aa0', bottom: '#4a5470', fog: ['#5a6a8c', 30, 260], hemiC: ['#90a0c8', '#2a2e3a', 0.75], keyC: ['#c8b0c8', 0.35], dir: V(0.7, 0.25, -0.3), exposure: 1.2, glowC: '#a06a6a', glowDir: V(1, 0.05, -0.4) },
    DAWN: { top: '#0a1020', mid: '#2e3c5c', bottom: '#141a28', fog: ['#2a3654', 30, 320], hemiC: ['#7888b4', '#22242e', 0.6], keyC: ['#b0c0e0', 0.25], dir: V(0.6, 0.6, -0.3), exposure: 1.3, glowC: '#7a4a4a', glowDir: V(1, 0.05, 0.2) },
    GALE: { top: '#7a889c', mid: '#bcc6d2', bottom: '#a8b2be', fog: ['#b4bfcc', 20, 260], hemiC: ['#e4eaf2', '#6a7080', 1.0], keyC: ['#fff4e4', 0.8], dir: V(-0.5, 0.45, 0.4), exposure: 0.95 },
    DAY: { top: '#5a78a0', mid: '#c4d0de', bottom: '#a0acb8', fog: ['#c6d0dc', 60, 700], hemiC: ['#e8eef6', '#6a7080', 1.0], keyC: ['#fff0dc', 1.5], dir: V(-0.6, 0.4, 0.45), exposure: 0.92 },
    SUNRISE: { top: '#2e4a78', mid: '#e8b888', bottom: '#8a8898', fog: ['#d8b8a4', 70, 900], hemiC: ['#ffd8b8', '#5a6078', 0.8], keyC: ['#ffb070', 2.0], dir: V(0.85, 0.16, -0.3), exposure: 0.95, glowC: '#ff9a50', glowDir: V(0.85, 0.06, -0.3) },
    PARK: { top: '#8a96a6', mid: '#d2d4d2', bottom: '#8a8a84', fog: ['#c4c6c4', 60, 800], hemiC: ['#e8e8e4', '#5a5a52', 1.0], keyC: ['#fff2e0', 1.0], dir: V(-0.4, 0.55, 0.6), exposure: 1.0 },
    INNIGHT: { top: '#000', mid: '#000', bottom: '#000', hemiC: ['#c8a880', '#1a120c', 0.4], keyC: ['#ffd8a0', 0.0], dir: V(0.2, 0.9, 0.2), exposure: 1.2, far: 200 },
    INMORN: { top: '#000', mid: '#000', bottom: '#000', hemiC: ['#f4e8d6', '#3a2e24', 0.95], keyC: ['#ffe8c8', 0.0], dir: V(0.2, 0.7, -0.6), exposure: 1.05, far: 200 },
    MAP: { top: '#2a2018', mid: '#3a2c20', bottom: '#2a2018', hemiC: ['#fff2e0', '#6a5a48', 1.15], keyC: ['#fff0d8', 1.3], dir: V(-0.4, 0.8, 0.3), exposure: 1.0, ao: false, near: 0.5, far: 1200 },
  };
  const look = (Lp, o) => env({ ...Lp, ...o });

  // ================= WORLD =================
  buildSets(scene);
  let GH = H.nome;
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
  // falling and blowing snow: points around the camera, carried by the wind
  const SN = 3200, SR = rng(77), snSeed = Array.from({ length: SN }, () => [SR(), SR(), SR(), SR()]);
  const snGeo = new THREE.BufferGeometry(); snGeo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(SN * 3), 3));
  const snMat = new THREE.PointsMaterial({ map: softTex(0.35), size: 0.05, sizeAttenuation: true, transparent: true, depthWrite: false, color: '#ffffff', opacity: 0.9 });
  const SNOW = new THREE.Points(snGeo, snMat); SNOW.frustumCulled = false; SNOW.userData.noAO = true; scene.add(SNOW);
  const snow = (t, { k = 1, wind = V(0.6, 0, 0.2), fall = 0.9, size = 0.05, B = 14, col = '#ffffff', n = SN } = {}) => { SNOW.visible = k > 0; if (!k) return; snMat.opacity = 0.9 * k; snMat.size = size; snMat.color.set(col);
    const c = camera.position, pos = snGeo.attributes.position; snGeo.setDrawRange(0, n);
    for (let i = 0; i < n; i++) { const [a, b, cc, d] = snSeed[i]; const x = a * 400 + t * wind.x * (0.8 + 0.4 * d) + Math.sin(t * 1.7 + d * 30) * 0.25, y = b * 400 - t * fall * (0.6 + 0.8 * d) + Math.sin(t * 2.3 + d * 17) * 0.15, z = cc * 400 + t * wind.z * (0.8 + 0.4 * d) + Math.cos(t * 1.3 + d * 20) * 0.25;
      pos.setXYZ(i, c.x + mod(x - c.x, 2 * B) - B, c.y + mod(y - c.y, 1.2 * B) - 0.6 * B, c.z + mod(z - c.z, 2 * B) - B); }
    pos.needsUpdate = true; };
  // drifting ground snow (spindrift): thousands of tiny grains blown low along the surface. They are points, not flat
  // streaks, so a grain is simply in front of or behind a dog's leg: nothing slices through anything.
  const SDN = 6000, SDR = rng(91), sdSeed = Array.from({ length: SDN }, () => [SDR(), SDR(), SDR(), SDR(), SDR()]);
  const sdGeo = new THREE.BufferGeometry(); sdGeo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(SDN * 3), 3));
  const sdMat = new THREE.PointsMaterial({ map: softTex(0.35), size: 0.03, sizeAttenuation: true, transparent: true, depthWrite: false, color: '#f4f8ff', opacity: 0.6 });
  const SPIN = new THREE.Points(sdGeo, sdMat); SPIN.frustumCulled = false; SPIN.userData.noAO = true; SPIN.visible = false; scene.add(SPIN);
  const drift = (t, center, n, wind, op = 0.35, R = 18, seed = 3) => { const wd = wind.clone().normalize(), sp = wind.length(), m = Math.min(SDN, n * 200);
    SPIN.visible = true; sdMat.opacity = Math.min(0.85, op * 1.6); sdGeo.setDrawRange(0, m); const pos = sdGeo.attributes.position;
    for (let i = 0; i < m; i++) { const [a, b, c, d, e] = sdSeed[(i + seed * 997) % SDN]; const u = mod(t * sp / (2 * R) * (0.7 + 0.6 * a) + b, 1), lat = (c - 0.5) * 2 * R;
      const p = center.clone().addScaledVector(wd, (u - 0.5) * 2 * R).add(V(-wd.z * lat, 0, wd.x * lat));
      const y = GH(p.x, p.z) + 0.02 + d * d * 0.55 + Math.sin(t * 6 + e * 40) * 0.03 * d;      // most of it hugs the snow
      pos.setXYZ(i, p.x, y, p.z); }
    pos.needsUpdate = true; };
  const LIGHTS = Array.from({ length: 6 }, () => { const l = new THREE.PointLight('#ffb466', 0, 12, 1.6); scene.add(l); return l; });
  // harness lines: a pool of thin boxes stretched between two points
  const ropeM = mat('#2a2420', { rough: 0.8 }), ROPES = Array.from({ length: 140 }, () => { const m = mesh(box(1, 1, 1), ropeM, { cast: false }); m.visible = false; m.userData.noClip = true; scene.add(m); return m; }); let ri = 0;
  const rope = (a, b, r = 0.014) => { const m = ROPES[ri++]; if (!m) return; const d = b.clone().sub(a), l = d.length(); if (l < 1e-4) { m.visible = false; return; } m.visible = true; m.position.copy(a).addScaledVector(d, 0.5); m.scale.set(r, r, l); m.quaternion.setFromUnitVectors(V(0, 0, 1), d.normalize()); };

  // ================= CAST =================
  const C = {}; const CAST = [];
  const add = P => { scene.add(P.root); CAST.push(P); P.root.visible = false; return P; };
  for (const k of ['nar', 'doc', 'nurse', 'mumOut', 'mumIn', 'kidOut', 'kidIn', 'agent', 't1', 't2', 't3', 'p1', 'p2', 'p3', 'p4', 'p5', 'p6', 'kidNY', 'handler']) C[k] = add(make(k));
  // six sled teams: seven dogs (a leader, then three pairs), a sled and a driver
  const DOGS_ALL = [];
  const team = (musherKey, coats, scales) => { const dogs = coats.map((k, i) => { const D = makeHusky(DOGS[k]); D.root.scale.setScalar(scales ? scales[i] : 0.92); D.root.visible = false; scene.add(D.root); DOGS_ALL.push(D); return D; });
    const sled = makeSled(); sled.visible = false; scene.add(sled); return { dogs, sled, M: add(make(musherKey)) }; };
  const TEAMS = [
    team('seppala', ['togo', 'grey', 'wolf', 'red', 'dgrey', 'cream', 'black'], [0.84, 0.92, 0.94, 0.9, 0.95, 0.92, 0.96]),
    team('kaasen', ['balto', 'black', 'grey', 'dgrey', 'wolf', 'red', 'cream'], [1.0, 0.94, 0.92, 0.95, 0.94, 0.92, 0.95]),
    team('shannon', ['wolf', 'cream', 'black', 'grey', 'red', 'dgrey', 'grey']),
    team('m4', ['grey', 'red', 'cream', 'wolf', 'black', 'grey', 'dgrey']),
    team('m5', ['black', 'wolf', 'grey', 'cream', 'dgrey', 'red', 'wolf']),
    team('m6', ['red', 'dgrey', 'wolf', 'black', 'cream', 'grey', 'black']),
  ];
  const [TOGO_T, BALTO_T, SHAN_T] = TEAMS;
  const BALTO2 = makeHusky(DOGS.balto); scene.add(BALTO2.root); BALTO2.root.visible = false; DOGS_ALL.push(BALTO2);   // Balto in New York
  // props
  const PKG = makePackage(); scene.add(PKG);
  const SYR = makeSyringe(); scene.add(SYR);
  const VIAL = mesh(cyl(0.025, 0.025, 0.08, 8), mat('#c8a870', { rough: 0.15 })); scene.add(VIAL);
  const PCAM = new THREE.Group(); { const m = mat('#1a1816', { rough: 0.5 }); at(mesh(box(0.25, 0.25, 0.3), m), 0, 1.45, 0, PCAM); at(mesh(cyl(0.06, 0.06, 0.12, 10), m), 0, 1.45, 0.2, PCAM).rotation.x = Math.PI / 2; for (const a of [0, 2.1, 4.2]) { const l = at(mesh(cyl(0.015, 0.015, 1.4, 5), mat('#4a3a2a')), Math.sin(a) * 0.18, 0.66, Math.cos(a) * 0.18, PCAM); l.rotation.set(Math.cos(a) * 0.14, 0, -Math.sin(a) * 0.14); } } scene.add(PCAM);
  const PROPS = { PKG, SYR, VIAL, PCAM };

  // ================= HELPERS =================
  let PINOUT = {};
  const project = (key, p) => { camera.updateMatrixWorld(true); const s = p.clone().project(camera); PINOUT[key] = { x: (s.x * 0.5 + 0.5) * 1080, y: (-s.y * 0.5 + 0.5) * 1920, z: s.z, vis: s.z < 1 }; };
  const place = (P, pos, yaw = 0, sc = 1) => { P.root.visible = true; for (const l of P.legs) l.hip.visible = true; for (const a of P.arms) a.sh.visible = true; P.root.position.copy(pos); P.root.rotation.order = 'XYZ'; P.root.rotation.set(0, yaw, 0); P.root.scale.setScalar(sc); rest(P); resetLegs(P); P.body.position.z = 0; P.body.rotation.set(0, 0, 0); for (const l of P.legs) l.hip.rotation.z = 0; };
  const faceYaw = (from, to) => Math.atan2(to.x - from.x, to.z - from.z);
  const pointArm = (P, i, target) => { P.root.updateMatrixWorld(true); const sh = P.arms[i].sh, local = P.body.worldToLocal(target.clone()).sub(sh.position), d = local.length(); local.normalize(); sh.rotation.set(Math.atan2(-local.z, -local.y), 0, Math.asin(clamp(local.x, -1, 1))); return d; };
  const lookAt = (P, target, k = 1) => { P.root.updateMatrixWorld(true); const l = P.body.worldToLocal(target.clone()); const hp = P.neck.position; const ry = clamp(Math.atan2(l.x - hp.x, l.z - hp.z), -1.1, 1.1) * k, rx = clamp(-Math.atan2(l.y - hp.y - 0.25, Math.hypot(l.x - hp.x, l.z - hp.z)), -0.6, 0.6) * k; if (Number.isFinite(ry) && Number.isFinite(rx)) P.neck.rotation.set(rx, ry, 0); };
  const say = (P, t) => talk(P, amp(t));
  const handAt = (P, i, Lh = 0.6) => { P.root.updateMatrixWorld(true); return P.arms[i].sh.localToWorld(V(0, -Lh, 0)); };
  // the serum parcel held by its two ends: the arms are straight, so hang the parcel between where the gloves really are
  const latOf = yaw => V(Math.cos(yaw), 0, -Math.sin(yaw));
  const fitPkg = (h0, h1) => { const d = h1.clone().sub(h0), len = d.length(); PKG.visible = true; PKG.position.copy(h0).add(h1).multiplyScalar(0.5);
    PKG.quaternion.setFromUnitVectors(V(1, 0, 0), d.normalize()); PKG.scale.set(clamp((len - 0.16) / 0.5, 0.8, 1.2), 1, 1); return PKG.position.clone(); };
  const holdEnds = (P, c, ax, sh = null) => { const o = sh || V(); pointArm(P, 0, c.clone().addScaledVector(ax, -0.36).add(o)); pointArm(P, 1, c.clone().addScaledVector(ax, 0.36).add(o));   // arm 0 is on the -x side
    const h0 = handAt(P, 0, 0.54), h1 = handAt(P, 1, 0.54); if (h0.clone().sub(h1).dot(ax) > 0) fitPkg(h1, h0); else fitPkg(h0, h1); PKG.position.sub(o); return PKG.position.clone(); };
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
  const walkRoute = (P, pts, t, t0, speed, { k = 0.8, sc = 1 } = {}) => { const w = along(pts, t, t0, speed), w2 = along(pts, t + 0.25, t0, speed), w0 = along(pts, t - 0.25, t0, speed);
    const d = w2.p.clone().sub(w0.p); const yaw = d.lengthSq() > 1e-6 ? Math.atan2(d.x, d.z) : w.yaw;
    place(P, V(w.p.x, GH(w.p.x, w.p.z), w.p.z), yaw, sc);
    if (w.moving && t >= t0) { walk(P, (w.d / (STRIDE(k) * sc)) * Math.PI, k); groundSnap(P, GH(w.p.x, w.p.z)); }
    return w; };
  // standing on the sled runners: feet apart (one on each runner), hands on the handlebar, leaning in
  const RUNNER_SPREAD = 0.215;
  const onRunners = (P, sled, lean = 0.12) => { sled.updateMatrixWorld(true); const st = sled.localToWorld(sled.userData.stand.clone()); place(P, st, sled.rotation.y);
    for (const l of P.legs) l.hip.rotation.z = RUNNER_SPREAD * (l.s > 0 ? 1 : -1) * -1; P.body.rotation.x = lean; P.root.updateMatrixWorld(true);
    pointArm(P, 0, sled.localToWorld(sled.userData.bar[1].clone())); pointArm(P, 1, sled.localToWorld(sled.userData.bar[0].clone())); };
  // a team along a straight heading from origin O at yaw: the sled's centre at distance s. running: gait strength 0..1
  const ROWS = [7.55, 5.9, 4.25, 2.6], PAIR = 0.34;
  const poseTeam = (T, O, yaw, s, t, { gait = 1, trot = false, stand = false, seed = 0, dogsOn = true, sledOn = true, musher = true, lean = 0.12, ph = 0 } = {}) => {
    const fwd = V(Math.sin(yaw), 0, Math.cos(yaw)), rt = V(-fwd.z, 0, fwd.x); const at2 = (d, off = 0) => O.clone().addScaledVector(fwd, d).addScaledVector(rt, off);
    const sp = at2(s); T.sled.visible = sledOn; T.sled.position.set(sp.x, GH(sp.x, sp.z) + (gait > 0.1 && !stand ? Math.abs(Math.sin(s * 3.1)) * 0.012 : 0), sp.z); T.sled.rotation.set(0, yaw, 0);
    if (musher && sledOn) onRunners(T.M, T.sled, lean);
    const phase = (s / 1.45) * Math.PI * 2 + ph;
    const gl = []; T.sled.updateMatrixWorld(true); gl.push(T.sled.localToWorld(V(0, 0.42, 1.12)));
    T.dogs.forEach((D, i) => { D.root.visible = dogsOn; if (!dogsOn) return; const row = i === 0 ? 0 : 1 + Math.floor((i - 1) / 2), off = i === 0 ? 0 : (i % 2 ? -PAIR : PAIR);
      const d = s + ROWS[row], p = at2(d, off); const sc = D.root.scale.x; dogRest(D); D.root.position.set(p.x, 0, p.z); D.root.rotation.set(0, yaw, 0);
      if (stand) { dogStand(D, t, i * 1.7 + seed); dogBlink(D, t, i * 0.9 + seed); dogPant(D, t + i, 0.5 + 0.5 * hsh(i, seed)); }
      else if (trot) { dogTrot(D, phase + i * 0.7, gait); dogEars(D, 0.5); dogBlink(D, t, i); }
      else { dogRun(D, phase + hsh(i, seed) * 2.0, gait); dogEars(D, 0.35 * gait); dogPant(D, t + i * 0.3, 0.6 * gait); dogBlink(D, t, i); }
      dogGround(D, GH(p.x, p.z)); D.root.scale.setScalar(sc); });
    if (!dogsOn) return;
    // gangline down the middle, tug lines back to it from each harness, neck lines forward from each collar
    for (let r = 3; r >= 0; r--) { const p = at2(s + ROWS[r] - (r === 0 ? 0.62 : 0.75)); p.y = GH(p.x, p.z) + 0.46; gl.push(p); }
    for (let k = 0; k < gl.length - 1; k++) rope(gl[k], gl[k + 1]);
    T.dogs.forEach((D, i) => { const row = i === 0 ? 0 : 1 + Math.floor((i - 1) / 2); D.root.updateMatrixWorld(true); const tg = D.tug.getWorldPosition(V()); rope(tg, gl[4 - row]);
      if (i > 0 && row > 0) { const c = D.collar.getWorldPosition(V()); const a = at2(s + ROWS[row] + 0.45); a.y = c.y; rope(c, a, 0.01); } });
  };
  // breath in the cold: little puffs at a dog's muzzle or a person's mouth
  const breath = (p, t, seed, op = 0.22, dir = V(0, 0.2, 0.3)) => { for (let i = 0; i < 3; i++) { const u = mod(t * 0.9 + i / 3 + hsh(seed, 1), 1); spr(false, p.clone().addScaledVector(dir, u * 1.2).add(V(0, u * 0.15, 0)), 0.12 + u * 0.4, 0.12 + u * 0.4, '#f4f6fa', op * Math.sin(Math.PI * u) * (hsh(seed, 2) > 0.2 ? 1 : 0.5)); } };
  const dogBreath = (D, t, seed, op = 0.2) => { D.root.updateMatrixWorld(true); const m = D.head.localToWorld(V(0, -0.03, 0.38)); const f = D.head.localToWorld(V(0, -0.03, 0.9)).sub(m).normalize(); breath(m, t, seed, op, f.multiplyScalar(0.6)); };
  const hideTeams = () => { for (const T of TEAMS) { T.sled.visible = false; T.dogs.forEach(D => D.root.visible = false); T.sled.userData.pkg.visible = true; } BALTO2.root.visible = false; };
  const lampLights = (lamps, k = 1, n = 4, inten = 10, dist = 14) => { const c = camera.position; lamps.slice().sort((a, b) => a.position.distanceTo(c) - b.position.distanceTo(c)).slice(0, n).forEach((lp, i) => { const l = LIGHTS[i]; lp.updateMatrixWorld(true); l.position.copy(lp.localToWorld(V(0, 2.5, 0.3))); l.color.set('#ffc884'); l.distance = dist; l.decay = 1.5; l.intensity = inten * k; }); };
  const nomeNight = (k = 1) => { const U = S.nome.userData; U.glass.emissiveIntensity = 1.1 * k; U.lampM.emissiveIntensity = 2.4 * k; };

  // ================= SHOTS =================
  const hideAll = () => {
    for (const s of [...ADD, ...NRM, ...STK]) s.visible = false; ai = ni = sti = 0; ri = 0; ROPES.forEach(r => r.visible = false);
    LIGHTS.forEach(l => { l.intensity = 0; l.distance = 12; l.decay = 1.6; }); SNOW.visible = false;
    for (const o of [PKG, SYR, VIAL, PCAM]) o.visible = false; PKG.scale.set(1, 1, 1); SPIN.visible = false; hideTeams();
    const U = S.nome.userData; U.glass.emissiveIntensity = 0; U.lampM.emissiveIntensity = 0;
    const M = S.map.userData; M.route.geometry.setDrawRange(0, 0); M.relays.forEach(r => r.visible = false); M.train.visible = true; M.route.visible = true;
    S.trail.userData.trees.visible = true; S.ward.userData.blanket.position.set(BED.x, 0.6, BED.z + 0.35); S.ward.userData.blanket.scale.set(1, 1, 1);
    PINOUT = {};
  };
  // the street team's run into Nome: the sled's distance along Front Street (x) eases to a stop at tStop
  const arriveS = (t, sStop, tStop, v = 5, dec = 1.4) => { const u = tStop - t; if (u <= 0) return sStop; return sStop - (u > dec ? v * (u - dec / 2) : v * u * u / (2 * dec)); };
  const NOME_STOP = 2.2, NOME_T = 34.7;   // the sled stops with its centre at x = 2.2

  const SHOTS = [
    // ---- 1. hook: Nome at night, January 1925; a mother hurries her sick child to the hospital through the snow ----
    ['hook', 0, 3.3, t => {
      useSet('nome'); look(L.NIGHT, { focus: V(4, 0, 3), size: 22 }); nomeNight(1); lampLights(S.nome.userData.lamps, 1, 4, 9);
      path([[0, [8.0, 1.7, -1.6], [1.6, 0.95, 1.8], 46], [3.3, [7.5, 1.6, -1.3], [2.4, 0.95, 2.2], 44]], t);
      const w = walkRoute(C.mumOut, [[0.4, 0.7], [2.5, 1.9], [3.7, 3.0]], t, 0, 1.0, { k: 0.72 });
      // she holds his hand: he walks half a step ahead on her left (clear of her, seen from the camera); he walks beside her at the distance that puts his mitten against hers
      C.mumOut.root.updateMatrixWorld(true); pointArm(C.mumOut, 0, C.mumOut.root.localToWorld(V(-0.6, 0.74, 0.42))); const G = handAt(C.mumOut, 0, 0.54);
      const side = latOf(C.mumOut.root.rotation.y).negate(); let kp = C.mumOut.root.localToWorld(V(-0.95, 0, 0.42)); kp.y = 0;
      for (let it = 0; it < 3; it++) { place(C.kidOut, kp, C.mumOut.root.rotation.y, 0.64); C.kidOut.root.updateMatrixWorld(true); const S = C.kidOut.arms[1].sh.getWorldPosition(V());
        const dh = Math.hypot(G.x - S.x, G.z - S.z), dy = G.y - S.y, want = Math.sqrt(Math.max(0.01, 0.52 ** 2 - dy * dy)); kp.addScaledVector(side, want - dh); }
      place(C.kidOut, kp, C.mumOut.root.rotation.y, 0.64); if (w.moving) { walk(C.kidOut, (w.d / (STRIDE(0.8) * 0.64)) * Math.PI + 1.2, 0.8); groundSnap(C.kidOut, 0); }
      const cough = bumpT(t, 1.55, 0.22) + bumpT(t, 2.55, 0.2); C.kidOut.body.rotation.x = 0.35 * cough; C.kidOut.neck.rotation.x = 0.3 * cough;
      pointArm(C.kidOut, 1, G);
      lookAt(C.mumOut, kp.clone().add(V(0, 0.8, 0)), t > 1.3 && t < 2.8 ? 0.7 : 0.2); blink(C.mumOut, t, 0.4); blink(C.kidOut, t, 1.2);
      breath(C.mumOut.root.localToWorld(V(0, 1.62, 0.3)), t, 1, 0.16, C.mumOut.root.localToWorld(V(0, 0, 1)).sub(C.mumOut.root.position).setY(0.15).multiplyScalar(0.4));
      snow(t, { k: 1, wind: V(0.8, 0, 0.3), fall: 0.8, size: 0.045, B: 12 });
      smoke(V(-18, 9, 24), t, 6, 10, 2, '#8a92a8', 0.3, 11, V(1, 0, 0.2), 0.1);
    }],
    // ---- 2. the ward: the child in bed, the doctor at the cabinet with the old serum ----
    ['ward', 3.3, 5.7, t => {
      useSet('ward'); look(L.INNIGHT, { focus: V(0, 0, 0), size: 6 }); const U = S.ward.userData; U.winMat.color.set('#1a2440'); U.chair.position.set(0, 0, -0.45); U.chair.rotation.y = Math.PI / 2; U.winMat.emissive.set('#1a2a4a'); U.winMat.emissiveIntensity = 0.8; U.lampGlass.material.emissiveIntensity = 1.6;
      LIGHTS[0].position.set(0.3, 1.5, -1.7); LIGHTS[0].color.set('#ffc070'); LIGHTS[0].distance = 9; LIGHTS[0].intensity = 7; LIGHTS[1].position.set(2.7, 0.6, 1.9); LIGHTS[1].color.set('#ff8a40'); LIGHTS[1].distance = 4; LIGHTS[1].intensity = 2;
      path([[3.3, [0.1, 2.0, 1.6], [-1.2, 0.75, -1.3], 50], [5.7, [-0.2, 1.9, 1.2], [-1.25, 0.75, -1.35], 50]], t);
      // the child lies under the blanket, head on the pillow; the mother sits beside the bed
      lieInBed(C.kidIn, t); blink(C.kidIn, t * 0.4, 0.3); U.blanket.position.set(BED.x, 0.68, BED.z + 0.33); U.blanket.scale.set(1, 2.7, 1.0);
      place(C.mumIn, V(U.chair.position.x - 0.08, 0, U.chair.position.z), -Math.PI / 2); sit(C.mumIn, 0.58); C.mumIn.body.rotation.x = 0.12;
      C.kidIn.root.updateMatrixWorld(true); const kh = C.kidIn.root.localToWorld(V(0.3, 0.95, 0.1)); pointArm(C.mumIn, 0, kh.clone().add(V(0, 0.08, 0))); arm(C.mumIn, 1, -0.5, 0.1); lookAt(C.mumIn, C.kidIn.root.localToWorld(V(0, 1.5, 0)), 0.8); blink(C.mumIn, t, 0.8);
      // the doctor holds up a vial of the old antitoxin, looks at it, shakes his head
      const dp = V(-2.3, 0, -1.55); place(C.doc, dp, 0.55); const raise = ease(range(t, 3.5, 4.0)); arm(C.doc, 1, -1.35 * raise - 0.05, 0.15); arm(C.doc, 0, -0.3 * raise, 0.1);
      const vh = handAt(C.doc, 1, 0.62); VIAL.visible = true; VIAL.position.copy(vh); VIAL.rotation.set(0, 0, 0);
      lookAt(C.doc, vh, 0.9 * raise); if (t > 4.6) C.doc.neck.rotation.y += Math.sin((t - 4.6) * 9) * 0.18 * (1 - range(t, 5.2, 5.6)); blink(C.doc, t, 0.2);
      place(C.nurse, V(1.12, 0, -1.78), -Math.PI / 2 + 0.3); arm(C.nurse, 0, -0.55, 0.2); arm(C.nurse, 1, -0.55, 0.2); lookAt(C.nurse, C.kidIn.root.localToWorld(V(0, 1.5, 0)), 0.7); blink(C.nurse, t, 1.4);
    }],
    // ---- 3. the map: Nome, and the only serum, far away in Anchorage; the train to Nenana and 674 miles of trail ----
    ['map', 5.7, 9.4, t => {
      useSet('map'); look(L.MAP, { focus: V(0, 0, 5), size: 90 }); const M = S.map.userData;
      path([[5.7, [-36, 34, 16], [-40, 0, -9], 42], [6.9, [-24, 80, 64], [-14, 0, 0], 42], [9.4, [-4, 150, 128], [-2, 0, 6], 40]], t);
      M.train.visible = t > 6.7; const k = ease(range(t, 7.5, 9.1)); M.route.geometry.setDrawRange(0, Math.floor(k * M.routeIdx / 3) * 3);
      for (const kk of ['nome', 'anch', 'nenana', 'mid']) project(kk, MAPPINS[kk].clone().setY(0.4));
    }],
    // ---- 4. the storms: a team pushes into a blizzard along the telegraph line ----
    ['storm', 9.4, 13.2, t => {
      useSet('trail'); look(L.BLIZ, { focus: V(0, 0, 0), size: 30 });
      path([[9.4, [2.6, 1.05, 2.7], [-12, 1.0, -0.5], 46], [13.2, [1.6, 1.15, 2.4], [-10, 1.0, -0.4], 46]], t);
      const T = TEAMS[3]; poseTeam(T, V(-21, 0, -0.2), Math.PI / 2, (t - 9.4) * 2.3, t, { trot: true, gait: 0.9, lean: 0.32, seed: 3 });
      T.dogs.forEach((D, i) => { D.neck.rotation.x = 0.35; dogEars(D, 0.8); }); lookAt(T.M, T.M.root.localToWorld(V(0, 1.2, 3)), 1); T.M.neck.rotation.x = 0.4;
      snow(t, { k: 1, wind: V(-11, 0, 1.5), fall: 2.2, size: 0.06, B: 12 }); drift(t, camera.position.clone().add(V(-8, 0, 0)), 30, V(-10, 0, 1.5), 0.45, 14, 5);
      const rh = S.trail.userData.roadhouse; S.trail.userData.rhWin.emissiveIntensity = 1.2; LIGHTS[0].position.copy(rh.position).add(V(0, 1.7, 4)); LIGHTS[0].intensity = 4; LIGHTS[0].distance = 10;
    }],
    // ---- 5. the dogs: a harnessed team waits at a roadhouse at dusk, breath steaming; the leader looks up ----
    ['dogs', 13.2, 15.6, t => {
      useSet('trail'); look(L.DUSK, { focus: V(-4, 0, -5), size: 14 }); const rh = S.trail.userData.roadhouse; S.trail.userData.rhWin.emissiveIntensity = 0.75;
      path([[13.2, [1.05, 0.52, -2.4], [-1.0, 0.58, -5.0], 40], [15.6, [0.4, 0.78, -1.5], [-3.6, 0.62, -5.0], 42]], t);
      const T = TEAMS[4]; poseTeam(T, V(-10.4, 0, -5.0), Math.PI / 2, 0, t, { stand: true, seed: 5 }); T.dogs.forEach((D, i) => dogBreath(D, t, i + 20, 0.18));
      const lead = T.dogs[0], up = ease(range(t, 14.3, 14.7)); lead.neck.rotation.x = -0.1 - 0.25 * up; dogLook(lead, -0.5 * up, 0, 0.0); dogPant(lead, t, 0.3 + 0.7 * (1 - up));
      lookAt(T.M, lead.root.position.clone().add(V(0, 0.6, 0)), 0.6); blink(T.M, t, 0.5);
      LIGHTS[0].position.copy(rh.position).add(V(0, 1.7, 4.0)); LIGHTS[0].color.set('#ffb860'); LIGHTS[0].intensity = 9; LIGHTS[0].distance = 14;
      snow(t, { k: 0.6, wind: V(1.5, 0, 0.4), fall: 0.7, size: 0.035, B: 9 });
      smoke(rh.position.clone().add(V(2.6, 5.2, -1)), t, 6, 6, 1.2, '#8a8aa0', 0.3, 33, V(1, 0, 0.3), 0.12);
    }],
    // ---- 6. Nenana, 27 January 1925, 9 pm: the serum comes off the train; Bill Shannon's team takes it ----
    ['nenana', 15.6, 19.1, t => {
      useSet('nenana'); look(L.NIGHT, { focus: V(2, 0, -2), size: 20, fog: ['#182036', 30, 260] }); const U = S.nenana.userData; lampLights(U.lamps, 1, 3, 12, 16);
      path([[15.6, [15.8, 1.55, 4.3], [2.4, 1.05, -1.3], 44], [19.1, [15.2, 1.5, 3.9], [3.6, 1.0, -1.0], 44]], t);
      const T = SHAN_T, O = V(3.9, 0, 0.6), go = t > 18.3 ? 0.5 * 2.2 * (t - 18.3) ** 2 : 0;
      poseTeam(T, O, Math.PI / 2, go, t, t < 18.3 ? { stand: true, seed: 2 } : { gait: clamp((t - 18.3) * 1.5), seed: 2 });
      T.sled.userData.pkg.visible = t > 17.7;
      // the agent carries the parcel from the baggage car and lays it lengthwise in Shannon's sled; Shannon watches from the runners
      T.sled.updateMatrixWorld(true); const slot = T.sled.userData.pkg.getWorldPosition(V()), AG = V(slot.x, 0, -0.05), agYaw = Math.atan2(0.1, 0.85);
      const ag = walkRoute(C.agent, [[2.9, -1.6], [AG.x - 0.1, -0.9], [AG.x, AG.z]], t, 15.6, 1.1, { k: 0.65 });
      if (!ag.moving) place(C.agent, AG, agYaw);
      const lay = ease(range(t, 17.15, 17.7)), bend = 0.55 * ease(range(t, 17.05, 17.55)) * (1 - ease(range(t, 17.8, 18.2)));
      C.agent.body.rotation.x = bend; C.agent.root.updateMatrixWorld(true);
      const c0 = C.agent.root.localToWorld(V(0, 1.0, 0.42)), ax = latOf(C.agent.root.rotation.y).lerp(V(1, 0, 0), lay).normalize();
      if (t < 17.7) { const pc = c0.clone().lerp(slot, lay); holdEnds(C.agent, pc, ax); if (lay > 0) { PKG.position.lerp(slot, lay ** 3); PKG.scale.x = lerp(PKG.scale.x, 1, lay ** 3); } }
      else { const back = ease(range(t, 17.7, 18.1)); arm(C.agent, 0, -0.9 * (1 - back) - 0.1, 0.1); arm(C.agent, 1, -0.9 * (1 - back) - 0.1, 0.1); }
      lookAt(C.agent, t < 17.8 ? slot : T.M.root.localToWorld(V(0, 1.6, 0)), 0.7); blink(C.agent, t, 0.6);
      lookAt(T.M, t < 17.8 ? (PKG.visible ? PKG.position : slot) : T.dogs[0].root.position.clone().add(V(0, 0.6, 0)), 0.6);
      T.dogs.forEach((D, i) => dogBreath(D, t, i + 40, 0.16));
      smoke(U.train.localToWorld(V(17.4, 4.4, 0)), t, 10, 9, 1.4, '#b8bccc', 0.45, 21, V(-0.6, 0, 0.4), 0.16);
      smoke(U.train.localToWorld(V(12, 0.8, 1.6)), t, 6, 2.2, 1.2, '#dfe2ea', 0.35, 22, V(-0.3, 0, 1.2), 0.25);
      snow(t, { k: 0.5, wind: V(0.6, 0, 0.3), fall: 0.6, size: 0.035, B: 10 });
    }],
    // ---- 7. the relay: twenty teams, Nenana to Nome ----
    ['relay', 19.1, 23.2, t => {
      useSet('map'); look(L.MAP, { focus: V(0, 0, 0), size: 90 }); const M = S.map.userData; M.train.visible = true;
      path([[19.1, [6, 110, 84], [0, 0, -1], 40], [23.2, [-6, 96, 70], [-4, 0, -2], 40]], t);
      const k = ease(range(t, 19.4, 22.4)); M.route.geometry.setDrawRange(0, Math.floor(k * M.routeIdx / 3) * 3);
      M.relays.forEach((r, i) => { const a = clamp((k * 19 - i) * 3 + 1); r.visible = a > 0; r.scale.setScalar(0.3 + 0.7 * easeOut(a)); });
      for (const kk of ['nome', 'nenana', 'shak']) project(kk + '2', MAPPINS[kk].clone().setY(0.4));
    }],
    // ---- 8. Togo leads Seppala's team over the sea ice, 31 January ----
    ['togo', 23.2, 25.1, t => {
      useSet('ice'); look(L.GALE, { focus: V(0, 0, 0), size: 22 });
      const s = -12 + (t - 23.2) * 4.6; const T = TOGO_T; poseTeam(T, V(0, 0, 0), Math.PI / 2, s, t, { gait: 1, seed: 7, lean: 0.2 });
      const lead = T.dogs[0]; dogEars(lead, 0.4); dogPant(lead, t, 0.5);
      const lx = s + ROWS[0], u = range(t, 23.2, 25.1); cam(V(lx + lerp(2.5, 2.1, u), lerp(0.6, 0.72, u), lerp(1.55, 1.75, u)), V(lx + lerp(0.35, -0.6, u), 0.52, 0.0), 40);
      snow(t, { k: 0.8, wind: V(-7, 0, 3), fall: 1.3, size: 0.04, B: 9 }); drift(t, camera.position.clone().add(V(-4, 0, -2)), 26, V(-7, 0, 3), 0.4, 10, 8);
      T.dogs.forEach((D, i) => dogBreath(D, t, i + 60, 0.14));
    }],
    // ---- 9. the crossing: high above Norton Sound, a tiny team in a gale over the ice ----
    ['ice', 25.1, 28.4, t => {
      useSet('ice'); look(L.GALE, { focus: V(10, 0, 0), size: 40, fog: ['#b4bfcc', 40, 420] });
      const s = -12 + (t - 23.2) * 4.6; const T = TOGO_T; poseTeam(T, V(0, 0, 0), Math.PI / 2, s, t, { gait: 1, seed: 7, lean: 0.2 });
      cam(V(s - 6 + (t - 25.1) * 2.5, 9 + (t - 25.1) * 3.0, 15 + (t - 25.1) * 2.5), V(s + 5, 0, -3), 42);
      drift(t, V(s + 6, 0, 0), 60, V(-8, 0, 4), 0.5, 40, 9); snow(t, { k: 0.5, wind: V(-7, 0, 3), fall: 1.3, size: 0.08, B: 30 });
    }],
    // ---- 10. the final stretch: Balto leads Kaasen's team out of Bluff into a night blizzard ----
    ['balto', 28.4, 31.8, t => {
      useSet('trail'); look(L.STORM, { focus: V(0, 0, 0), size: 18 }); S.trail.userData.trees.visible = false;
      const s = -18 + (t - 28.4) * 4.2; const T = BALTO_T; poseTeam(T, V(0, 0, 0), Math.PI / 2, s, t, { gait: 1, seed: 9, lean: 0.25 });
      const lx = s + ROWS[0]; const u = range(t, 28.4, 31.8);
      cam(V(lx + lerp(3.4, 2.4, u), lerp(0.62, 0.9, u), lerp(-1.5, -2.2, u)), V(lx - lerp(1.0, 3.5, u), 0.55, 0.1), 40);
      LIGHTS[0].position.set(lx + 1.5, 2.2, -2.5); LIGHTS[0].color.set('#9ab0d8'); LIGHTS[0].intensity = 5; LIGHTS[0].distance = 12;
      snow(t, { k: 1, wind: V(-12, 0, -2.5), fall: 2.4, size: 0.05, B: 10 }); drift(t, camera.position.clone().add(V(-4, 0, 1)), 16, V(-11, 0, -2), 0.22, 10, 10);
      T.dogs.forEach((D, i) => dogBreath(D, t, i + 80, 0.14));
    }],
    // ---- 11. Nome, 5:30 am, 2 February: the team comes down Front Street ----
    ['arrive', 31.8, 35.4, t => {
      useSet('nome'); look(L.DAWN, { focus: V(3, 0, 1), size: 24 }); nomeNight(0.9); lampLights(S.nome.userData.lamps, 1, 4, 8);
      const s = arriveS(t, NOME_STOP, NOME_T); const T = BALTO_T; const moving = t < NOME_T;
      poseTeam(T, V(0, 0, -0.4), Math.PI / 2, s, t, moving ? { gait: clamp((NOME_T - t) * 1.2, 0.25, 1), seed: 9, lean: 0.22 } : { stand: true, seed: 9 });
      path([[31.8, [13.8, 1.05, 2.6], [-6, 1.0, -0.6], 44], [35.4, [13.4, 1.15, 2.4], [4, 0.9, -0.4], 44]], t);
      // townsfolk come out of the hospital and stores
      for (const [P, pts, t0, sp] of [[C.t1, [[9.2, 4.9], [8.6, 2.8]], 33.4, 1.2], [C.t2, [[4.6, 4.9], [4.9, 2.6]], 33.9, 1.1], [C.t3, [[-2.8, 4.9], [-1.8, 3.0]], 33.1, 1.0]]) { walkRoute(P, pts, t, t0, sp, { k: 0.7 }); lookAt(P, T.dogs[0].root.position.clone().add(V(0, 0.8, 0)), 0.8); blink(P, t, 0.3); }
      snow(t, { k: 0.55, wind: V(1.2, 0, 0.3), fall: 0.7, size: 0.035, B: 10 });
      T.dogs.forEach((D, i) => dogBreath(D, t, i + 100, 0.16));
    }],
    // ---- 12. the serum handed to Dr Welch; Balto in the foreground, panting ----
    ['handoff', 35.4, 37.7, t => {
      useSet('nome'); look(L.DAWN, { focus: V(4, 0, 1), size: 18 }); nomeNight(0.9); lampLights(S.nome.userData.lamps, 1, 4, 8);
      const T = BALTO_T; poseTeam(T, V(0, 0, -0.4), Math.PI / 2, NOME_STOP, t, { stand: true, seed: 9, musher: false });
      T.sled.userData.pkg.visible = false; const lead = T.dogs[0]; dogPant(lead, t, 1); lead.neck.rotation.x = -0.05; dogLook(lead, 0.35, 0, 0);
      // Kaasen beside the sled holds out the package; the doctor takes it
      const kp = V(2.6, 0, 0.55), dp = V(2.75, 0, 1.55); place(T.M, kp, 0.1); place(C.doc, dp, Math.PI + 0.12);
      const g = ease(range(t, 35.6, 36.2)), dk = ease(range(t, 36.0, 36.5)), relK = ease(range(t, 36.75, 36.95)), relD = ease(range(t, 36.95, 37.25));
      T.M.root.updateMatrixWorld(true); C.doc.root.updateMatrixWorld(true);
      const kAx = latOf(0.1), kFwd = V(Math.sin(0.1), 0, Math.cos(0.1)), dAx = latOf(C.doc.root.rotation.y), docFwd = V(Math.sin(C.doc.root.rotation.y), 0, Math.cos(C.doc.root.rotation.y));
      const mid = kp.clone().lerp(dp, 0.5).add(V(0, 1.0, 0)), want = T.M.root.localToWorld(V(0, 1.0, 0.36)).lerp(mid, g);
      // Kaasen holds it out by the end caps; the doctor takes the end caps beside his hands; Kaasen lets go; the doctor carries it
      let pp = holdEnds(T.M, want, kAx, kFwd.clone().multiplyScalar(-0.13));
      if (relK > 0) for (const i of [0, 1]) arm(T.M, i, lerp(T.M.arms[i].sh.rotation.x, -0.1, relK), 0.08);
      if (relD <= 0) { const e = 0.25 * PKG.scale.x + 0.08; if (dk > 0.01) for (const [i, sg] of [[0, -1], [1, 1]]) pointArm(C.doc, i, pp.clone().addScaledVector(dAx, e * sg).addScaledVector(docFwd, -0.13).lerp(C.doc.root.localToWorld(V(0.3 * sg, 0.8, 0.2)), 1 - dk)); }
      else { const own = holdEnds(C.doc, mid, dAx); pp = pp.clone().lerp(own, relD); PKG.position.copy(pp); }
      lookAt(T.M, C.doc.root.localToWorld(V(0, 1.6, 0)), 0.7); lookAt(C.doc, pp, 0.6); blink(C.doc, t, 0.4); blink(T.M, t, 1.1);
      walkRoute(C.nurse, [[5.6, 5.0], [4.4, 2.7]], t, 35.6, 0.9, { k: 0.6 }); lookAt(C.nurse, pp, 0.7);
      for (const [P, x, z, y] of [[C.t1, 8.6, 2.8, -2.2], [C.t2, 5.4, 2.3, -2.6], [C.t3, -1.8, 3.0, 2.6]]) { place(P, V(x, 0, z), y); lookAt(P, pp, 0.6); blink(P, t, x); }
      path([[35.4, [12.2, 1.95, -2.4], [3.2, 1.15, 1.0], 42], [37.7, [11.6, 1.9, -2.2], [3.0, 1.15, 1.05], 42]], t);
      snow(t, { k: 0.45, wind: V(1.2, 0, 0.3), fall: 0.7, size: 0.035, B: 9 }); dogBreath(lead, t, 120, 0.24);
    }],
    // ---- 13. the mission was a success: morning in the ward, the child sitting up ----
    ['cured', 37.7, 39.8, t => {
      useSet('ward'); look(L.INMORN, { focus: V(0, 0, 0), size: 6 }); const U = S.ward.userData; U.winMat.color.set('#ffd8a0'); U.chair.position.set(0.85, 0, 0.15); U.chair.rotation.y = Math.PI / 2 + 0.45; U.winMat.emissive.set('#ffd0a0'); U.winMat.emissiveIntensity = 1.4; U.lampGlass.material.emissiveIntensity = 0;
      LIGHTS[0].position.set(1.3, 1.9, -2.2); LIGHTS[0].color.set('#ffd8a8'); LIGHTS[0].distance = 8; LIGHTS[0].intensity = 9;
      path([[37.7, [0.1, 1.5, 1.7], [-1.15, 0.95, -1.25], 48], [39.8, [-0.2, 1.45, 1.3], [-1.15, 0.95, -1.3], 48]], t);
      sitInBed(C.kidIn, t); blink(C.kidIn, t, 0.5); lookAt(C.kidIn, V(-0.2, 1.7, 0.2), 0.6);
      place(C.mumIn, V(-0.05, 0, -0.2), -Math.PI / 2 - 0.5); C.kidIn.root.updateMatrixWorld(true); pointArm(C.mumIn, 0, C.kidIn.neck.localToWorld(V(-0.33, -0.02, 0)).add(V(0, 0.05, 0))); arm(C.mumIn, 1, -0.2, 0.08); lookAt(C.mumIn, C.kidIn.root.localToWorld(V(0, 1.4, 0)), 0.9); blink(C.mumIn, t, 0.2);
      place(C.doc, V(-2.15, 0, -1.25), Math.PI / 2 - 0.35); arm(C.doc, 1, -0.75, 0.05); SYR.visible = true; SYR.position.copy(handAt(C.doc, 1, 0.62)); SYR.rotation.set(0.5, 0, 0.9); lookAt(C.doc, C.kidIn.root.localToWorld(V(0, 1.5, 0)), 0.8); blink(C.doc, t, 1.0);
      place(C.nurse, V(1.1, 0, -1.78), -Math.PI / 2 + 0.3); arm(C.nurse, 0, -0.4, 0.15); arm(C.nurse, 1, -0.4, 0.15); lookAt(C.nurse, C.kidIn.root.localToWorld(V(0, 1.5, 0)), 0.7); blink(C.nurse, t, 1.7);
    }],
    // ---- 14. New York, 17 December 1925: Balto's statue in Central Park; Balto himself is there ----
    ['statue', 39.8, 42.4, t => {
      useSet('park'); look(L.PARK, { focus: V(0, 0, 2), size: 18 });
      path([[39.8, [1.6, 2.6, 8.2], [0.2, 1.85, -1.5], 36], [42.4, [1.3, 2.45, 7.0], [0.2, 1.9, -1.5], 36]], t);
      const crowd = [[C.p1, -2.2, 2.7], [C.p2, -1.3, 3.4], [C.p3, 2.5, 3.0], [C.p5, -3.0, 3.6], [C.p6, 2.0, 4.4], [C.kidNY, -0.2, 3.35]];
      crowd.forEach(([P, x, z], i) => { place(P, V(x, 0, z), faceYaw(V(x, 0, z), STATUE), P === C.kidNY ? 0.7 : 1); lookAt(P, STATUE.clone().add(V(0, 1.8, 0)), 0.8); blink(P, t, i * 0.7); });
      const clap = t > 40.4 && t < 41.6; if (clap) for (const P of [C.p1, C.p3, C.p6]) { const c = Math.sin((t - 40.4) * 22) * 0.5 + 0.5; P.root.updateMatrixWorld(true); const h = P.root.localToWorld(V(0, 1.25, 0.36)); pointArm(P, 0, h.clone().add(V(0.08 + 0.06 * c, 0, 0))); pointArm(P, 1, h.clone().add(V(-0.08 - 0.06 * c, 0, 0))); }
      // Balto sits by his handler at the foot of the rock
      place(C.handler, V(1.55, 0, 1.25), -0.5); arm(C.handler, 0, -0.35, 0.18); lookAt(C.handler, V(1.3, 0.5, 1.9), 0.6); blink(C.handler, t, 0.9);
      BALTO2.root.visible = true; dogRest(BALTO2); BALTO2.root.position.set(1.05, 0, 1.85); BALTO2.root.rotation.set(0, 0.5, 0); dogSit(BALTO2, 1); dogPant(BALTO2, t, 0.8); dogBlink(BALTO2, t, 0.3); dogGround(BALTO2, 0);
      BALTO2.root.updateMatrixWorld(true); rope(handAt(C.handler, 0, 0.62), BALTO2.collar.getWorldPosition(V()), 0.01);
      // a press photographer's flash
      PCAM.visible = true; PCAM.position.set(3.2, 0, 2.2); PCAM.rotation.y = faceYaw(V(3.2, 0, 2.2), STATUE); place(C.p4, V(3.55, 0, 2.75), PCAM.rotation.y); C.p4.root.updateMatrixWorld(true); PCAM.updateMatrixWorld(true); pointArm(C.p4, 0, PCAM.localToWorld(V(-0.16, 1.45, -0.05))); pointArm(C.p4, 1, PCAM.localToWorld(V(0.16, 1.6, -0.1)));
      for (const [ft, s2] of [[40.62, 1], [41.75, 0.8]]) if (t > ft && t < ft + 0.25) { const k = Math.exp(-(t - ft) * 14) * s2; spr(true, PCAM.localToWorld(V(0, 1.75, 0)), 1.2 + k, 1.2 + k, '#fff8e8', 0.9 * k); }
    }],
    // ---- 15. the narrator on Front Street, Nome: behind the story were dozens of dogs and drivers ----
    ['nar', 42.4, 45.2, t => {
      useSet('nome'); look(L.DAY, { focus: V(0, 0, 0), size: 20 });
      path([[42.4, [6.4, 1.55, 3.3], [-1.0, 1.2, 0.5], 42], [45.2, [5.6, 1.55, 2.95], [-1.0, 1.25, 0.6], 42]], t);
      place(C.nar, V(0, 0, 1.0), faceYaw(V(0, 0, 1.0), V(6, 0, 3.2))); say(C.nar, t); blink(C.nar, t, 0.6); lookAt(C.nar, camera.position, 0.85);
      const op = bumpT(t, 43.2, 0.8), sh = bumpT(t, 44.5, 0.6); arm(C.nar, 0, -0.45 * op - 0.25 * sh - 0.05, 0.06 + 0.5 * op + 0.6 * sh); arm(C.nar, 1, -0.4 * op - 0.25 * sh - 0.05, 0.06 + 0.45 * op + 0.6 * sh); brows(C.nar, 0.5 * sh, 0);
      // two teams resting in the street behind him
      poseTeam(TOGO_T, V(-13, 0, -1.4), Math.PI / 2, 0, t, { stand: true, seed: 7 }); poseTeam(BALTO_T, V(-15, 0, 3.0), Math.PI / 2 + 0.04, 0, t, { stand: true, seed: 9 });
      BALTO_T.dogs.forEach((D, i) => { if (i % 3 === 1) { dogRest(D); dogLie(D, 1); dogGround(D, 0); } });
      lookAt(TOGO_T.M, C.nar.root.position.clone().add(V(0, 1.5, 0)), 0.4);
      snow(t, { k: 0.25, wind: V(0.8, 0, 0.3), fall: 0.5, size: 0.03, B: 8 });
    }],
    // ---- 16. sunrise on the trail: team after team, strung out along the route ----
    ['finale', 45.2, 48.6, t => {
      useSet('trail'); look(L.SUNRISE, { focus: V(20, 0, 0), size: 60 });
      TEAMS.forEach((T, i) => poseTeam(T, V(-30, 0, (i % 2 ? 0.4 : -0.4)), Math.PI / 2, (t - 45.2) * 4.1 + i * 15, t, { gait: 1, seed: 11 + i, lean: 0.18, ph: i * 1.3 }));
      // the camera runs ahead of the leading team, looking back down the trail at the others strung out behind it
      const u = t - 45.2, c5 = -30 + u * 4.1 + 75; cam(V(c5 + 11 - u * 0.5, 0.95 + u * 0.12, 3.0 + u * 0.15), V(c5 + 1.5, 0.8, -0.3), 38);
      snow(t, { k: 0.3, wind: V(1, 0, 0.2), fall: 0.4, size: 0.035, B: 10, col: '#ffe8d0' });
    }],
  ];
  // the child lying in bed: on his back, head on the pillow; the blanket over him to the chest
  function lieInBed(P, t) { place(P, V(BED.x, 0.715, BED.z + 0.42), 0, 0.62); P.root.rotation.set(-Math.PI / 2 + 0.16, 0, 0); arm(P, 0, 0, 0.12); arm(P, 1, 0, 0.12);
    P.neck.rotation.x = -0.15; for (const l of P.legs) l.hip.visible = false; for (const a of P.arms) a.sh.visible = false; P.root.updateMatrixWorld(true); }
  function sitInBed(P, t) { place(P, V(BED.x, 0.57, BED.z - 0.42), 0, 0.62); sit(P, 0.0); P.body.rotation.x = -0.12; arm(P, 0, -0.35, 0.12); arm(P, 1, -0.35, 0.12);
    const B = S.ward.userData.blanket; B.position.set(BED.x, 0.62, BED.z + 0.38); B.scale.set(1, 1.6, 0.9); }

  const applyShot = (sh, t) => {
    CAST.forEach(P => { P.root.visible = false; P.root.scale.setScalar(1); P.root.rotation.order = 'XYZ'; });
    hideAll();
    sh[3](t);
    // faces: nobody but the narrator speaks. Worry in the sick town and in the storm; relief (a smile) once the serum is in
    const name = sh[0], happy = { cured: [C.mumIn, C.kidIn, C.nurse], statue: [C.p2, C.kidNY, C.p6, C.handler], handoff: [C.t2] }[name] || [], grim = ['hook', 'ward', 'storm'].includes(name);
    CAST.forEach(P => { if (P === C.nar || !P.root.visible) return; if (happy.includes(P)) return; (grim && P !== C.nurse ? frown : neutral)(P); });
    if (window.CAM) cam(V(...window.CAM[0]), V(...window.CAM[1]), window.CAM[2] || 40);
    sky.position.copy(camera.position);
  };
  window.renderFrame = tIn => {
    const t = Math.min(tIn, DURATION - 1 / FPS);
    const i = SHOTS.findIndex(s => t >= s[1] && t < s[2]), sh = SHOTS[Math.max(0, i)];
    const hard = ['map', 'storm', 'relay', 'togo'].includes(sh[0]);
    const prevShot = !hard && i > 0 && t < sh[1] + DISSOLVE ? SHOTS[i - 1] : null;
    if (prevShot) { applyShot(prevShot, t); composer.render(); prevCtx.clearRect(0, 0, 1080, 1920); prevCtx.drawImage(renderer.domElement, 0, 0); prevCanvas.style.opacity = 1 - ease(range(t, sh[1], sh[1] + DISSOLVE)); }
    else prevCanvas.style.opacity = 0;
    applyShot(sh, t);
    composer.render();
    updateOverlay(t, PINOUT);
  };
  window.overlayEvents = overlayEvents;
  window.DBG = { S, C, camera, SHOTS, PROPS, DOGS: DOGS_ALL, TEAMS, CROWD: [] };
  window.DURATION = DURATION;
  window.renderFrame(0);
  window.ready = true;
}
init().catch(e => { console.error(e); window.initError = String(e && e.stack || e); });
