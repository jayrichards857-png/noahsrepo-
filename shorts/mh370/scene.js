// MH370 (8 March 2014): vertical low-poly documentary Short. Every frame is a pure function of time.
import { THREE, clamp, lerp, range, ease, easeOut, easeInOut, rng, V, mat, mesh, rbox, box, cyl, at, createRenderer } from './engine.js';
import { makeBlocky, rest, arm, talk, blink, brows, walk, groundSnap, resetLegs, frown, neutral, sit, kneel } from './blocky.js';
import { makeJet, AXIS_Y, glowSprite } from './plane.js';
import { loadLand, makeChart, PLACES, TRACK_SOUTH, chartXY, lonLatToVec } from './geo.js';
import { buildTerminal, buildArrivals, buildATC, buildPress, buildMapRoom, buildCabin, CAB } from './interiors.js';
import { buildRunway, buildSky, buildOcean, SEA, seaH, float, makeShip, buildSpace, buildUnder, buildBeach } from './outdoor.js';
import { initOverlay, updateOverlay, setCaptions, overlayEvents, PINGS } from './overlay.js';

const FPS = 30, DURATION = 70.4, DISSOLVE = 0.3;
const q = new URLSearchParams(location.search);
const { renderer, scene, camera, composer, camSet } = createRenderer({ ao: q.get('ao') !== '0', fov: 40 });
document.getElementById('stage').prepend(renderer.domElement);
const prevCanvas = document.getElementById('prev'), prevCtx = prevCanvas.getContext('2d');

let AMP = [];
const amp = t => AMP[Math.min(AMP.length - 1, Math.max(0, Math.round(t * FPS)))] || 0;
const P3 = (o, x, y, z) => V(o.x + x, o.y + y, o.z + z);
const keys = (K, t) => { // [[t, v]] eased
  if (t <= K[0][0]) return K[0][1];
  for (let i = 0; i < K.length - 1; i++) { const [a, va] = K[i], [b, vb] = K[i + 1]; if (t < b) return lerp(va, vb, easeInOut((t - a) / (b - a))); }
  return K[K.length - 1][1];
};

async function init() {
  for (const f of ['600 40px "Cormorant Garamond"', 'italic 600 40px "Cormorant Garamond"', 'italic 500 40px "Cormorant Garamond"', '500 40px "Cormorant Garamond"', '700 40px "Playfair Display"', '800 40px "Playfair Display"']) await document.fonts.load(f);
  await document.fonts.ready;
  AMP = await (await fetch('amp.json')).json();
  setCaptions(await (await fetch('captions.json')).json());
  initOverlay();
  await loadLand();

  // ================= LIGHT, SKY, FOG =================
  const hemi = new THREE.HemisphereLight('#ffffff', '#444444', 1); scene.add(hemi);
  const key = new THREE.DirectionalLight('#ffffff', 2); key.castShadow = true;
  key.shadow.mapSize.set(4096, 4096); key.shadow.bias = -0.0003; key.shadow.normalBias = 0.03; key.shadow.radius = 3;
  scene.add(key, key.target);
  const skyMat = new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false,
    uniforms: { top: { value: new THREE.Color('#000') }, mid: { value: new THREE.Color('#000') }, bottom: { value: new THREE.Color('#000') } },
    vertexShader: 'varying vec3 vp; void main(){ vp = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }',
    fragmentShader: 'uniform vec3 top; uniform vec3 mid; uniform vec3 bottom; varying vec3 vp; void main(){ float y = vp.y; vec3 c = y > 0.0 ? mix(mid, top, smoothstep(0.0, 0.6, y)) : mix(mid, bottom, smoothstep(0.0, -0.3, y)); gl_FragColor = vec4(c, 1.0); }' });
  const sky = new THREE.Mesh(new THREE.SphereGeometry(3000, 32, 16), skyMat); sky.renderOrder = -10; sky.frustumCulled = false; scene.add(sky);
  const env = ({ top = '#000', mid = '#000', bottom = '#000', fog = null, hemiC = ['#ffffff', '#444444', 0.5], keyC = ['#ffffff', 2], dir = V(0.4, 1, 0.3), focus = V(0, 0, 0), size = 10, exposure = 1, ao = true, near = 0.05, far = 400 }) => {
    camera.near = near; camera.far = far; camera.updateProjectionMatrix(); sky.scale.setScalar((far * 0.8) / 3000);
    skyMat.uniforms.top.value.set(top); skyMat.uniforms.mid.value.set(mid); skyMat.uniforms.bottom.value.set(bottom);
    if (fog) { if (!scene.fog) scene.fog = new THREE.Fog('#000', 1, 2); scene.fog.color.set(fog[0]); scene.fog.near = fog[1]; scene.fog.far = fog[2]; } else scene.fog = null;
    hemi.color.set(hemiC[0]); hemi.groundColor.set(hemiC[1]); hemi.intensity = hemiC[2];
    key.color.set(keyC[0]); key.intensity = keyC[1]; key.visible = keyC[1] > 0;
    key.target.position.copy(focus); key.position.copy(focus).addScaledVector(dir.clone().normalize(), 120);
    const c = key.shadow.camera; c.left = -size; c.right = size; c.top = size; c.bottom = -size; c.near = 1; c.far = 260; c.updateProjectionMatrix();
    renderer.toneMappingExposure = exposure;
    if (composer.aoPass) composer.aoPass.enabled = ao;
  };

  // ================= SETS =================
  const SETS = {};
  const mkSet = (name, pos) => { const g = new THREE.Group(); g.position.copy(pos); g.visible = false; scene.add(g); SETS[name] = g; return g; };
  const O = { term: V(0, 0, 0), arr: V(0, 0, 400), atc: V(0, 0, -2000), press: V(300, 0, -2000), map: V(600, 0, -2000), cabin: V(-2000, 0, 0), run: V(2000, 0, 0), sky: V(0, 3000, 20000), space: V(0, 0, 9000), sea: V(5000, 0, 5000), under: V(5000, 0, 9000), beach: V(8000, 0, 5000) };
  const TM = buildTerminal(mkSet('term', O.term));
  const AR = buildArrivals(mkSet('arr', O.arr));
  const AT = await buildATC(mkSet('atc', O.atc));
  const PR = buildPress(mkSet('press', O.press));
  const chart = makeChart();
  const MP = buildMapRoom(mkSet('map', O.map), chart);
  const CB = buildCabin(mkSet('cabin', O.cabin));
  buildRunway(mkSet('run', O.run));
  const SK = buildSky(mkSet('sky', O.sky));
  const SP = buildSpace(mkSet('space', O.space));
  const SEAS = mkSet('sea', O.sea);
  const UN = buildUnder(mkSet('under', O.under));
  const BE = buildBeach(mkSet('beach', O.beach));
  const ocean = buildOcean(scene);
  const navy = makeShip('navy'); scene.add(navy); navy.visible = false;
  const survey = makeShip('survey'); scene.add(survey); survey.visible = false;
  // aircraft: one 777 per set it appears in, plus a grey patrol jet
  const jetT = makeJet(); SETS.term.add(jetT.G);
  const jetR = makeJet(); const pivotR = at(new THREE.Group(), 0, 0, 0, SETS.run); pivotR.add(jetR.G); jetR.G.position.set(0, 0, 2.2);
  const jetS = makeJet(); SETS.sky.add(jetS.G); jetS.setGear(0);
  const p8 = makeJet({ L: 0.6, color: '#8f979e', belly: '#7d858c', stripes: false, reg: '', windows: false, patrol: true }); scene.add(p8.G); p8.G.visible = false; p8.setGear(0);
  const runLight = at(new THREE.PointLight('#fff1d6', 0, 120, 1.4), 0, 6, 0, SETS.run);
  const termFlood = [at(new THREE.PointLight('#ffe6c0', 0, 260, 1.2), -60, -7 + 30, -130, SETS.term), at(new THREE.PointLight('#ffe6c0', 0, 260, 1.2), 60, -7 + 30, -130, SETS.term)];
  const hallLights = [at(new THREE.PointLight('#ffd7a0', 0, 30, 1.6), -2, 7.5, 2, SETS.term), at(new THREE.PointLight('#ffd7a0', 0, 30, 1.6), 46, 7.5, 3, SETS.term)];
  const cabinLights = [at(new THREE.PointLight('#ffd6a0', 0, 16, 1.6), -2.2, 2.6, 1, SETS.cabin), at(new THREE.PointLight('#ffd6a0', 0, 16, 1.6), 2.2, 2.6, 4, SETS.cabin), at(new THREE.PointLight('#a99bff', 0, 18, 1.6), 0, 2.9, 7, SETS.cabin)];
  const readLights = [at(new THREE.SpotLight('#fff0cc', 0, 3.5, 0.45, 0.6, 1.5), 3.2, 2.2, 1.2, SETS.cabin), at(new THREE.SpotLight('#fff0cc', 0, 3.5, 0.45, 0.6, 1.5), -4.3, 2.2, 3.5, SETS.cabin)];
  readLights.forEach(l => { at(l.target, l.position.x, 0.8, l.position.z - 0.3, SETS.cabin); });
  const atcFill = at(new THREE.PointLight('#5fa0ff', 0, 30, 1.5), 0, 3.8, 0, SETS.atc);
  const mapLamp = at(new THREE.PointLight('#ffd9a0', 0, 9, 1.6), -1.4, 1.9, -1.35, SETS.map);
  const pressKey = at(new THREE.SpotLight('#fff4e2', 0, 20, 0.7, 0.5, 1.2), 0, 5.5, 4, SETS.press); at(pressKey.target, 2.3, 1.5, -1.6, SETS.press);
  const arrFill = at(new THREE.PointLight('#e8f0ff', 0, 40, 1.2), 0, 6.5, 2, SETS.arr);
  const subLight = at(new THREE.PointLight('#bfefff', 0, 30, 1.6), 0, 0, 0, SETS.under);
  const narFill = new THREE.PointLight('#ffd8b0', 0, 9, 1.6); scene.add(narFill); const narFillReset = () => { narFill.intensity = 0; narFill.distance = 9; };

  // ================= CAST =================
  const NAR = makeBlocky({ skin: '#bf8659', hair: 'afro', hairColor: '#22170f', browColor: '#1a110b', shirt: '#161616', sleeves: 'short', pants: '#262c3f', shoes: '#ececec', seed: 7 });
  const SKIN = ['#f1caa6', '#eac096', '#e3b58c', '#f3d1b3', '#d9a77c', '#c68e62', '#e8bc92', '#a8714b'];
  const HAIR = ['short', 'side', 'bob', 'long', 'short', 'bald', 'side', 'bob', 'curly'];
  const SHIRT = ['#3d5a80', '#9a8f7a', '#6b4f4f', '#2f4f4f', '#c9c1b0', '#5b6b8c', '#8a3b3b', '#4e6b4e', '#7a6a9a', '#d8d2c4', '#344055', '#a0785a'];
  const PANTS = ['#2f3d57', '#3b3b3b', '#4a4238', '#22303f', '#5a4a3a'];
  const person = (seed, o = {}) => { const r = rng(seed * 97 + 3); const hair = HAIR[Math.floor(r() * HAIR.length)]; const old = r() < 0.18;
    return makeBlocky({ seed, skin: SKIN[Math.floor(r() * SKIN.length)], hair, hairColor: old ? '#b9b4ac' : (r() < 0.85 ? '#17120f' : '#3a2a1e'), shirt: SHIRT[Math.floor(r() * SHIRT.length)], sleeves: r() < 0.5 ? 'long' : 'short', pants: PANTS[Math.floor(r() * PANTS.length)], shoes: r() < 0.5 ? '#2a2a2a' : '#e6e6e6', glasses: r() < 0.22, ...o }); };
  const CAST = [NAR];
  const add = P => { scene.add(P.root); CAST.push(P); P.root.visible = false; return P; };
  add(NAR);
  // cabin passengers (rows 0-6) — a fixed seating plan
  const PAX = [], R0 = rng(2014);
  for (const s of CB.seatPos) { if (s.r > 6) continue; if (R0() < 0.24 && !(s.r === 1 && s.block === 0)) continue; const P = add(person(100 + PAX.length)); P.seat = s; P.pose = Math.floor(R0() * 4); PAX.push(P); }
  const MOM = PAX.find(P => P.seat.r === 1 && P.seat.block === 0 && P.seat.k === 1), KID = add(person(400, { hair: 'side', shirt: '#e0a43a', pants: '#3a4a6a' })); KID.root.scale.setScalar(0.72);
  const momSeat = PAX.find(P => P.seat.r === 1 && P.seat.block === 0 && P.seat.k === 0); if (momSeat) { momSeat.isKidSeat = true; momSeat.root.visible = false; }
  const STEW = add(makeBlocky({ skin: '#d9a77c', hair: 'short', hairColor: '#141010', shirt: '#1f2d55', suit: '#1f2d55', tie: '#a52a2e', sleeves: 'long', pants: '#1f2d55', shoes: '#151515', seed: 501 }));
  const blanket = mesh(rbox(0.58, 0.16, 0.42, 0.05), mat('#6a5aa0', { rough: 0.95 })); scene.add(blanket);
  // air traffic controllers
  const CTRL = [0, 1, 2, 3, 4, 5].map(i => add(makeBlocky({ seed: 600 + i, skin: SKIN[(i * 3) % SKIN.length], hair: ['short', 'bob', 'side', 'short', 'long', 'bald'][i], hairColor: '#17120f', shirt: ['#dfe7ef', '#e9e4da', '#cfdbe8', '#f0efe9', '#dfe7ef', '#d6dde6'][i], sleeves: 'long', pants: '#2c3340', shoes: '#1d1d1d', headset: true, glasses: i === 2 })));
  const SUP = add(makeBlocky({ seed: 650, skin: '#e3b58c', hair: 'side', hairColor: '#1b1512', shirt: '#e8ecf0', tie: '#1f2d55', suit: null, sleeves: 'long', pants: '#2a2f3a', shoes: '#151515', glasses: true }));
  // press briefing
  const OFF = add(makeBlocky({ seed: 700, skin: '#d9a77c', hair: 'grey', hairColor: '#b8b3ab', suit: '#262a33', shirt: '#262a33', tie: '#7a1f24', sleeves: 'long', pants: '#262a33', shoes: '#111', glasses: true }));
  const OFF2 = add(makeBlocky({ seed: 701, skin: '#c68e62', hair: 'short', hairColor: '#141010', suit: '#2f3440', shirt: '#2f3440', tie: '#1f2d55', sleeves: 'long', pants: '#2f3440', shoes: '#111' }));
  const OFF3 = add(makeBlocky({ seed: 702, skin: '#e3b58c', hair: 'bob', hairColor: '#141010', suit: '#3a2f3a', shirt: '#3a2f3a', sleeves: 'long', pants: '#3a2f3a', shoes: '#111' }));
  const REP = [0, 1, 2, 3, 4, 5].map(i => add(person(720 + i)));
  const camBox = REP.map(() => { const g = new THREE.Group(); at(mesh(rbox(0.26, 0.18, 0.16, 0.03), mat('#1b1b1d', { rough: 0.4 })), 0, 0, 0, g); at(mesh(cyl(0.06, 0.07, 0.14, 12), mat('#111', { rough: 0.3 })), 0, 0, 0.13, g).rotation.x = Math.PI / 2; scene.add(g); return g; });
  // families in Beijing
  const FAM = [
    makeBlocky({ seed: 801, skin: '#eac096', hair: 'grey', hairColor: '#c2bdb5', shirt: '#4a5568', sleeves: 'long', pants: '#3b3b3b', shoes: '#2a2a2a' }),
    makeBlocky({ seed: 802, skin: '#f1caa6', hair: 'bob', hairColor: '#b4afa7', shirt: '#7a5a6a', sleeves: 'long', pants: '#3a3a44', shoes: '#2a2a2a' }),
    makeBlocky({ seed: 803, skin: '#e3b58c', hair: 'long', hairColor: '#17120f', shirt: '#c9c1b0', jacket: '#5b6b8c', sleeves: 'long', pants: '#22303f', shoes: '#e6e6e6' }),
    makeBlocky({ seed: 804, skin: '#eac096', hair: 'short', hairColor: '#17120f', shirt: '#2f4f4f', sleeves: 'long', pants: '#3b3b3b', shoes: '#2a2a2a', glasses: true }),
    makeBlocky({ seed: 805, skin: '#f3d1b3', hair: 'side', hairColor: '#17120f', shirt: '#8a3b3b', sleeves: 'short', pants: '#2f3d57', shoes: '#e6e6e6' }),
    makeBlocky({ seed: 806, skin: '#e8bc92', hair: 'bob', hairColor: '#17120f', shirt: '#d8d2c4', jacket: '#6b4f4f', sleeves: 'long', pants: '#4a4238', shoes: '#2a2a2a' }),
    makeBlocky({ seed: 807, skin: '#d9a77c', hair: 'short', hairColor: '#17120f', shirt: '#344055', sleeves: 'long', pants: '#2a2a2a', shoes: '#2a2a2a' }),
    makeBlocky({ seed: 808, skin: '#f1caa6', hair: 'long', hairColor: '#2a1d14', shirt: '#a0785a', sleeves: 'long', pants: '#3a3a44', shoes: '#2a2a2a' }),
  ].map(add);
  const phone = mesh(rbox(0.09, 0.16, 0.02, 0.01), mat('#141414', { rough: 0.3 })); scene.add(phone);
  const phoneScr = at(mesh(new THREE.PlaneGeometry(0.075, 0.14), mat('#9fc4ff', { emissive: '#9fc4ff', ei: 1.2 }), { cast: false }), 0, 0, 0.011, phone);
  // ship crew, beach workers
  const CREW = [0, 1].map(i => add(makeBlocky({ seed: 900 + i, skin: ['#e3b58c', '#c68e62'][i], hair: 'short', hairColor: '#17120f', shirt: '#2a2a2a', jacket: '#e2632b', sleeves: 'long', pants: '#2a2f3a', shoes: '#2a2a2a' })));
  const WRK = [0, 1].map(i => add(makeBlocky({ seed: 950 + i, skin: ['#a8714b', '#c68e62'][i], hair: ['short', 'bald'][i], hairColor: '#17120f', shirt: ['#3d5a80', '#d8d2c4'][i], sleeves: 'short', pants: ['#3b3b3b', '#4a4238'][i], shoes: '#2a2a2a', hivis: '#d6f03a' })));

  // ================= HELPERS =================
  const show = (...names) => { for (const k in SETS) SETS[k].visible = names.includes(k); ocean.visible = false; navy.visible = survey.visible = p8.G.visible = false; };
  const place = (P, pos, yaw = 0) => { if (P.root.parent !== scene) scene.add(P.root); P.root.visible = true; P.root.position.copy(pos); P.root.rotation.set(0, yaw, 0); rest(P); resetLegs(P); P.body.position.z = 0; };
  const _m = new THREE.Matrix4(), _v = V(0, 0, 0);
  // point arm i of P at a world-space target (direction only). Returns the shoulder-to-target distance.
  const pointArm = (P, i, target) => {
    P.root.updateMatrixWorld(true);
    const sh = P.arms[i].sh, local = P.body.worldToLocal(target.clone()).sub(sh.position), d = local.length(); local.normalize();
    const zs = Math.asin(clamp(local.x, -1, 1)), x = Math.atan2(-local.z, -local.y);
    sh.rotation.set(x, 0, zs);
    return d;
  };
  const lookAt = (P, target, k = 1) => { // turn the head toward a world point (yaw and a little pitch)
    P.root.updateMatrixWorld(true); const l = P.body.worldToLocal(target.clone()); const hp = P.neck.position;
    P.neck.rotation.y = clamp(Math.atan2(l.x - hp.x, l.z - hp.z), -1.1, 1.1) * k;
    P.neck.rotation.x = clamp(-Math.atan2(l.y - hp.y - 0.25, Math.hypot(l.x - hp.x, l.z - hp.z)), -0.5, 0.5) * k;
  };
  const say = (P, t, sad = false) => { const a = amp(t); talk(P, a); if (a <= 0.06 && sad) neutral(P); };
  const walkTo = (P, from, to, t0, t1, t, speedPhase = 1) => { // walk along a straight line, eased at both ends
    const k = clamp((t - t0) / (t1 - t0)), d = from.distanceTo(to), s = d * (k < 0.15 ? (k * k) / 0.3 : k > 0.85 ? 1 - ((1 - k) * (1 - k)) / 0.3 : (k - 0.075) / 0.85) ;
    const dir = to.clone().sub(from).normalize(); const pos = from.clone().addScaledVector(dir, clamp(s, 0, d));
    P.root.position.copy(pos); P.root.rotation.y = Math.atan2(dir.x, dir.z);
    const moving = k > 0 && k < 1; if (moving) walk(P, (s / 0.62) * Math.PI * speedPhase, Math.min(1, Math.min(k, 1 - k) * 8)); return pos;
  };
  const cam = (pos, tgt, fov = 40) => camSet(pos, tgt, fov);
  const path = (K, t, o) => { // K: [[t, [pos], [tgt], fov]] in set-local coords; smooth Catmull-Rom over the keys
    const n = K.length; let i = 0; while (i < n - 2 && t >= K[i + 1][0]) i++;
    const k0 = K[Math.max(0, i - 1)], k1 = K[i], k2 = K[Math.min(n - 1, i + 1)], k3 = K[Math.min(n - 1, i + 2)];
    let u = clamp((t - k1[0]) / (k2[0] - k1[0] || 1)); if (n === 2) u = lerp(u, easeInOut(u), 0.7); else if (i === 0) u = lerp(u, u * u * (2 - u), 0.6) ; else if (i === n - 2) u = lerp(u, 1 - (1 - u) * (1 - u) * (1 + u) , 0.6);
    const cr = (a, b, c, d) => { const u2 = u * u, u3 = u2 * u; return 0.5 * (2 * b + (-a + c) * u + (2 * a - 5 * b + 4 * c - d) * u2 + (-a + 3 * b - 3 * c + d) * u3); };
    const v = j => [0, 1, 2].map(c => cr(k0[j][c], k1[j][c], k2[j][c], k3[j][c]));
    const p = v(1), g = v(2), f = lerp(k1[3] ?? 40, k2[3] ?? 40, u);
    cam(P3(o, ...p), P3(o, ...g), f);
  };
  const dustTex = (() => { const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d'), gr = g.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, 'rgba(255,255,255,0.9)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c); })();
  const SPRAY = Array.from({ length: 60 }, () => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: dustTex, color: '#e9f2f5', transparent: true, depthWrite: false })); s.userData.noAO = true; s.visible = false; scene.add(s); return s; });
  const hideFX = () => { SPRAY.forEach(s => s.visible = false); blanket.visible = false; phone.visible = false; camBox.forEach(c => c.visible = false); };

  // ================= SHOTS =================
  const sat = PINGS; const SATCAM = window.SATCAM || [60, -14, 225, 82, -12, 30];
  const SHOTS = [
    // ---- 1. KLIA terminal at night: the narrator by the glass, MH370 taxiing outside ----
    ['terminal', 0, 4.9, t => {
      show('term'); const o = O.term;
      env({ top: '#0a1124', mid: '#1c2338', bottom: '#0b0d12', hemiC: ['#5a5060', '#2a2018', 0.6], keyC: ['#ffd9a8', 2.1], dir: V(0.35, 1, 0.9), focus: P3(o, -1, 0, -3), size: 7, exposure: 1.08, far: 1500 });
      hallLights[0].intensity = 22; termFlood.forEach(l => l.intensity = 2600);
      place(NAR, P3(o, -0.75, 0, -3.1), 0.24); say(NAR, t); blink(NAR, t, 0.2); arm(NAR, 1, -0.15, 0.1); arm(NAR, 0, 0.05, 0.08);
      NAR.neck.rotation.y = -0.18 + 0.04 * Math.sin(t * 0.9);
      const x = -42 + 6 * t; jetT.G.position.set(x, TM.AP, -175); jetT.G.rotation.set(0, Math.PI / 2, 0); jetT.setGear(1); jetT.setLights(t, { windows: 0.7, landing: 0 });
      path([[0, [0.15, 2.5, 3.7], [-0.6, 1.9, -6], 42], [4.9, [-0.05, 2.4, 2.9], [-0.65, 1.85, -6], 41]], t, o);
    }],
    // ---- 2. takeoff from runway 32R ----
    ['takeoff', 4.9, 8.55, t => {
      show('run'); const o = O.run, s = t - 4.9;
      const z = -120 + 60 * s + 1.6 * s * s, rot = easeInOut(range(s, 1.05, 2.4)) * 0.16, lift = Math.max(0, s - 2.0);
      pivotR.position.set(0, lift * lift * 2.2 + lift * 3.0, z); pivotR.rotation.set(-rot, 0, 0);
      jetR.setGear(1 - easeInOut(range(s, 2.9, 3.6))); jetR.setLights(t, { landing: 1, windows: 0.35 });
      runLight.position.set(0, 8 + pivotR.position.y, z + 30); runLight.intensity = 1600;
      env({ top: '#060b18', mid: '#1d2a44', bottom: '#05070a', fog: ['#141e32', 160, 1400], hemiC: ['#4a5a7a', '#0a0c10', 0.6], keyC: ['#9fb4e8', 0.9], dir: V(-0.4, 0.8, -0.3), focus: P3(o, 0, 0, z), size: 60, exposure: 1.18, near: 0.5, far: 3000 });
      const P = P3(o, 0, AXIS_Y + pivotR.position.y, z + 4);
      const cp = P3(o, -85, 3.2, 255), w = range(s, 0, 3.65);
      cam(cp, P.clone().add(V(0, lerp(1, 6, w), lerp(-4, 8, w))), lerp(14, 30, easeInOut(w)));
    }],
    // ---- 3. cabin: dolly along the aisle, 239 people on board ----
    ['cabin1', 8.55, 11.9, t => {
      show('cabin'); const o = O.cabin; cabinSetup(t, o, 0);
      path([[8.55, [-2.1, 2.15, CB.z0 - 2.2], [-1.6, 0.95, CB.z0 + 6], 48], [11.9, [-2.1, 2.05, CB.z0 - 0.4], [-1.4, 0.9, CB.z0 + 7], 48]], t, o);
    }],
    // ---- 4. cabin: a steward brings a blanket; a child sleeps — an ordinary night flight ----
    ['cabin2', 11.9, 15.15, t => {
      show('cabin'); const o = O.cabin; cabinSetup(t, o, 1);
      path([[11.9, [2.4, 1.65, CB.z0 - 2.0], [1.9, 1.15, CB.z0 + 5], 44], [15.15, [2.3, 1.6, CB.z0 - 1.2], [1.8, 1.2, CB.z0 + 5], 42]], t, o);
    }],
    // ---- 5. cruise above the clouds ----
    ['cruise', 15.15, 18.45, t => {
      show('sky'); const o = O.sky, s = t - 15.15, z = -300 + 230 * s;
      jetS.G.position.set(0, 0, z); jetS.G.rotation.set(0, 0, 0.02 * Math.sin(s * 0.8)); jetS.setLights(t, { windows: 0.55 });
      env({ top: '#03060f', mid: '#1b2a48', bottom: '#2a3a58', fog: ['#22324f', 900, 5200], hemiC: ['#506a9a', '#1a2030', 0.55], keyC: ['#cfdcff', 1.5], dir: V(-0.45, 0.6, -0.65), focus: P3(o, 0, 0, z), size: 45, exposure: 1.2, near: 1, far: 8000 });
      const a = lerp(-0.95, -0.55, easeInOut(range(s, 0, 3.3)));
      cam(P3(o, Math.sin(a) * 200, 26 + 6 * s / 3.3, z + Math.cos(a) * 200 + 10), P3(o, 0, 0, z + 6), 32);
    }],
    // ---- 6. the radar return disappears ----
    ['radar', 18.45, 21.6, t => {
      show('atc'); const o = O.atc; atcSetup(t, o);
      AT.radar.userData.draw(t - 19.3, 0);
      const c = AT.consoles[5], mon = P3(o, c.x, 0.79 + 0.82, c.z - 0.42 + 0.07);
      path([[18.45, [c.x + 0.75, 1.92, c.z + 1.75], [c.x - 0.05, 1.55, c.z - 0.4], 40], [21.6, [c.x + 0.32, 1.78, c.z + 0.95], [c.x - 0.02, 1.6, c.z - 0.4], 40]], t, o);
    }],
    // ---- 7. a controller calls MH370; no answer ----
    ['atc1', 21.6, 24.3, t => {
      show('atc'); const o = O.atc; atcSetup(t, o); AT.radar.userData.draw(t - 19.3, 0);
      const c = AT.consoles[5];
      path([[21.6, [c.x + 1.95, 1.58, c.z - 0.22], [c.x - 0.15, 1.2, c.z + 0.72], 42], [24.3, [c.x + 1.85, 1.55, c.z - 0.12], [c.x - 0.15, 1.22, c.z + 0.72], 40]], t, o);
    }],
    // ---- 8. wide control room; the narrator ----
    ['atc2', 24.3, 28.55, t => {
      show('atc'); const o = O.atc; atcSetup(t, o); AT.radar.userData.draw(t - 19.3, 0);
      place(NAR, P3(o, 0.7, 0, 5.2), 0.05); narFill.color.set('#ffd8b0'); narFill.position.copy(P3(o, 0.3, 2.3, 7.2)); narFill.intensity = 8; say(NAR, t); blink(NAR, t, 0.7); arm(NAR, 0, -0.12, 0.08); arm(NAR, 1, 0.05, 0.08); NAR.neck.rotation.y = -0.12;
      path([[24.3, [0.3, 1.75, 8.8], [0.6, 1.45, 3.0], 44], [28.55, [0.1, 1.8, 9.5], [0.55, 1.4, 2.0], 44]], t, o);
    }],
    // ---- 9. no distress call: push-to-talk, and nothing comes back ----
    ['radio', 28.55, 31.0, t => {
      show('atc'); const o = O.atc; atcSetup(t, o, true); AT.radar.userData.draw(t - 19.3, 0);
      const c = AT.consoles[5], p = c.panel.getWorldPosition(V(0, 0, 0));
      const kk = ease(range(t, 28.55, 31)); cam(V(p.x + lerp(0.85, 0.72, kk), p.y + lerp(0.58, 0.52, kk), p.z - lerp(0.45, 0.38, kk)), V(p.x - 0.45, p.y + 0.2, p.z + 0.35), 42);
    }],
    // ---- 10. press briefing: no clear explanation ----
    ['press', 31.0, 34.25, t => {
      show('press'); const o = O.press;
      env({ top: '#000', mid: '#000', bottom: '#000', hemiC: ['#8a8a9a', '#2a2420', 0.55], keyC: ['#fff2e0', 1.6], dir: V(0.2, 1, 0.8), focus: P3(o, 1.5, 0, -1.5), size: 8, exposure: 1.05 });
      pressKey.intensity = 260;
      place(OFF, P3(o, 2.3, 0.35, -1.95), 0); OFF.neck.rotation.y = Math.sin(t * 0.7) * 0.25; blink(OFF, t, 0.3); talk(OFF, Math.max(0, Math.sin(t * 13) * Math.sin(t * 3.1)) * 0.8); arm(OFF, 0, -0.35, 0.05); arm(OFF, 1, -0.35, 0.05); neutral(OFF); if (Math.sin(t * 13) * Math.sin(t * 3.1) > 0.15) talk(OFF, 0.5);
      for (const [P, x] of [[OFF2, -0.6], [OFF3, 0.9]]) { place(P, P3(o, x, 0.35, -3.45), 0); sit(P, 0.46); arm(P, 0, -0.75, 0.04); arm(P, 1, -0.75, 0.04); neutral(P); blink(P, t, x); }
      const RP = [[-0.6, 1.6], [0.9, 2.1], [2.6, 1.9], [3.9, 2.6], [-1.6, 2.9], [1.8, 3.4]];
      REP.forEach((P, i) => { const [x, z] = RP[i]; place(P, P3(o, x, 0, z), Math.PI + (x - 2.3) * 0.08); lookAt(P, P3(o, 2.3, 1.8, -1.9)); });
      const FL = [31.25, 31.7, 32.05, 32.5, 32.95, 33.3, 33.75, 34.05]; let fl = 0;
      [0, 2, 3, 5].forEach((i, j) => { const P = REP[i]; arm(P, 0, -1.45, 0.02); arm(P, 1, -1.45, 0.02); const c = camBox[i]; c.visible = true; P.root.updateMatrixWorld(true); c.position.copy(P.hands[0].getWorldPosition(V(0, 0, 0)).add(P.hands[1].getWorldPosition(V(0, 0, 0))).multiplyScalar(0.5)); c.position.y += 0.05; c.rotation.set(0, P.root.rotation.y, 0); });
      PR.flashes.forEach((f, j) => { const ti = FL.find(x => t >= x && t < x + 0.09 && FL.indexOf(x) % PR.flashes.length === j); f.visible = !!ti; if (ti) { const i = [0, 2, 3, 5][j % 4]; f.position.copy(camBox[i].position).add(V(0, 0.12, 0)); f.position.sub(SETS.press.position); fl = 1; } });
      PR.flashLight.intensity = fl ? 90 : 0;
      path([[31.0, [1.0, 2.65, 6.2], [2.1, 1.65, -2.0], 32], [34.25, [1.3, 2.6, 5.6], [2.15, 1.72, -2.0], 30]], t, o);
    }],
    // ---- 11. Beijing arrivals: families wait ----
    ['families', 34.25, 37.1, t => {
      show('arr'); const o = O.arr;
      env({ top: '#000', mid: '#000', bottom: '#000', hemiC: ['#dfe6f0', '#6a6660', 0.8], keyC: ['#f4f6ff', 1.2], dir: V(-0.3, 1, -0.4), focus: P3(o, -1, 0, 3), size: 10, exposure: 1.0 });
      arrFill.intensity = 120;
      AR.arr.userData.draw(Math.floor(t * 1.6) % 2 ? 1 : 0.15);
      const seats = AR.seats; // index: rows z 1.0 / 3.2 / 5.4, two benches each, 4 seats
      const plan = [[0, 7], [1, 6], [2, 0], [3, 15], [4, 14], [5, 8], [6, 22], [7, 16]];
      plan.forEach(([fi, si]) => { const P = FAM[fi], sp = seats[si]; place(P, P3(o, sp.x, 0, sp.z - 0.06), Math.PI); sit(P, 0.29); blink(P, t, fi * 0.7); arm(P, 0, -0.42, 0.02); arm(P, 1, -0.42, 0.02); frown(P); P.neck.rotation.x = 0.06; });
      // a few poses: one looks at the board behind her, one checks a phone, two lean on each other
      lookAt(FAM[2], P3(o, 0, 4.6, 11.5), 0.8); FAM[2].neck.rotation.x = -0.2;
      arm(FAM[3], 0, -1.15, 0.12); arm(FAM[3], 1, -1.05, -0.1); FAM[3].neck.rotation.x = 0.4; phone.visible = true; FAM[3].root.updateMatrixWorld(true); phone.position.copy(FAM[3].hands[0].getWorldPosition(V(0, 0, 0)).add(FAM[3].hands[1].getWorldPosition(V(0, 0, 0))).multiplyScalar(0.5)); phone.position.y += 0.02; phone.rotation.set(-1.0, Math.PI, 0);
      FAM[0].body.rotation.z = 0.05; FAM[1].body.rotation.z = -0.05;
      place(NAR, P3(o, -1.55, 0, -0.4), Math.PI + 0.05); say(NAR, t, true); blink(NAR, t, 0.5); arm(NAR, 0, -0.08, 0.06); arm(NAR, 1, -0.08, 0.06); brows(NAR, 0.3, -0.2);
      path([[34.25, [-0.9, 2.15, -10], [-1.1, 1.45, 4], 40], [37.1, [-0.95, 2.1, -9.0], [-1.1, 1.45, 4], 40]], t, o);
    }],
    // ---- 12. the search begins: a navy ship and a patrol aircraft at dawn ----
    ['searchsea', 37.1, 39.75, t => {
      show('sea'); const o = O.sea; SEA.amp = 0.55; SEA.chop = 0.8; SEA.dir = 0.4;
      env({ top: '#33507a', mid: '#e8a878', bottom: '#2a3d52', fog: ['#c79a80', 200, 1500], hemiC: ['#c8b8c0', '#243848', 0.75], keyC: ['#ffc48a', 2.6], dir: V(-0.85, 0.22, 0.45), focus: P3(o, 0, 0, 20), size: 60, exposure: 1.0, near: 0.3, far: 3000 });
      const s = t - 37.1, zS = 5 * s;
      float(navy, o.x + 0, o.z + zS, 0, t, 70, 13, 0.2); navy.visible = true; survey.visible = false;
      { const u = -90 + 70 * s; p8.G.position.set(o.x + 132 + u * 0.85, 60, o.z - 207 + u * 0.527); p8.G.rotation.set(0, 1.016, 0.04); p8.G.visible = true; } p8.setLights(t);
      ocean.visible = true; ocean.userData.update(camera.position.x, camera.position.z, t, { color: '#2b5a6e', foam: '#f2e6da' });
      path([[37.1, [-92, 10, 152], [2, 9, 4], 30], [39.75, [-86, 10.5, 146], [2, 9.5, 12], 30]], t, o);
      ocean.userData.update(camera.position.x, camera.position.z, t, { color: '#2b5a6e', foam: '#f2e6da' });
    }],
    // ---- 13. space: the satellite's hourly pings ----
    ['satellite', 39.75, 42.9, t => {
      show('space'); const o = O.space;
      env({ top: '#000', mid: '#000', bottom: '#000', hemiC: ['#223', '#000', 0.12], keyC: ['#fff6e6', 3.0], dir: V(-0.09, 0.3, -0.98), focus: o.clone(), size: 80, exposure: 1.05, ao: false, near: 0.5, far: 6000 });
      const sp = SP.satPos, earthPt = lonLatToVec(93, -25, SP.R);
      SP.pings.forEach((s, i) => { const k = range(t, PINGS[i], PINGS[i] + 0.9); s.visible = k > 0 && k < 1; const p = sp.clone().lerp(earthPt, easeOut(k) * 0.8); s.position.copy(p); const sc = 3 + 22 * easeOut(k); s.scale.set(sc, sc, 1); s.material.opacity = (1 - k) * 0.55; });
      SP.arcs.forEach((a, i) => { a.material.opacity = 0.95 * easeOut(range(t, PINGS[i] + 0.35, PINGS[i] + 0.7)); });
      const k = easeInOut(range(t, 39.75, 42.9));
      const camP = lonLatToVec(lerp(SATCAM[0], SATCAM[0] + 2, k), lerp(SATCAM[1], SATCAM[1] - 2, k), lerp(SATCAM[2], SATCAM[2] - 12, k));
      const tg = lonLatToVec(SATCAM[3], SATCAM[4], SATCAM[5]);
      cam(P3(o, camP.x, camP.y, camP.z), P3(o, tg.x, tg.y, tg.z), 46);
    }],
    // ---- 14. the map: far off course, toward the southern Indian Ocean ----
    ['map', 42.9, 46.65, t => {
      show('map'); const o = O.map;
      env({ top: '#000', mid: '#000', bottom: '#000', hemiC: ['#c8b8a0', '#3a2a20', 0.6], keyC: ['#ffe2b8', 1.7], dir: V(-0.4, 1, 0.2), focus: P3(o, 0, 0.8, 0), size: 4, exposure: 1.02 });
      mapLamp.intensity = 14;
      chart.draw({ planned: 1, radar: 1, south: Math.round(easeInOut(range(t, 43.25, 45.7)) * 200) / 200, arcs: Math.round(range(t, 43.6, 45.4) * 7 * 20) / 20, zone: Math.round(range(t, 45.6, 46.1) * 20) / 20, question: Math.round(range(t, 45.9, 46.3) * 20) / 20 });
      place(NAR, P3(o, -0.35, 0, -MP.D / 2 - 0.62), 0.1); say(NAR, t); blink(NAR, t, 0.9);
      const k = easeInOut(range(t, 43.25, 45.7)), tip = southTip(k);
      pointArm(NAR, 0, P3(o, ...tip)); arm(NAR, 1, 0.04, 0.07); lookAt(NAR, P3(o, ...tip), 0.6); NAR.body.rotation.x = 0.08;
      path([[42.9, [0.05, 2.75, 0.95], [-0.05, 0.82, -0.15], 42], [44.6, [0.12, 2.45, 2.0], [-0.02, 0.95, -0.5], 41], [46.65, [0.2, 2.05, 3.3], [0, 1.2, -0.9], 40]], t, o);
    }],
    // ---- 15. years of searching: a survey ship in the Southern Ocean swell ----
    ['storm', 46.65, 48.9, t => {
      show('sea'); const o = O.sea; SEA.amp = 2.1; SEA.chop = 1.5; SEA.dir = -0.2;
      env({ top: '#3c4652', mid: '#6f7a84', bottom: '#2a3440', fog: ['#69757f', 90, 650], hemiC: ['#8a96a2', '#1a2630', 0.75], keyC: ['#d6dee6', 1.0], dir: V(0.3, 0.8, -0.4), focus: P3(o, 300, 0, 0), size: 50, exposure: 0.95, near: 0.3, far: 2500 });
      navy.visible = false; survey.visible = true;
      const s = t - 46.65, x = o.x + 300, z = o.z + 3.5 * s;
      const { bow } = float(survey, x, z, 0.15, t, 64, 13, 0.4);
      // crew on the starboard bridge wing ride with the ship
      CREW.forEach((P, i) => { if (P.root.parent !== survey) survey.add(P.root); P.root.visible = true; rest(P); resetLegs(P); P.root.position.set(-(13 * 0.35 + 0.8 + i * 1.1), 9.725, 14 + 5.5); P.root.rotation.set(0, -Math.PI / 2 + 0.3, 0); blink(P, t, i); });
      arm(CREW[0], 1, -1.3, 0.1); arm(CREW[1], 0, -0.2, 0.05);
      // bow spray when the bow buries into a swell
      const bp = survey.localToWorld(V(0, 3, 30)); const sk = clamp(-(bow - seaH(x, z, t)) / 1.5);
      SPRAY.forEach((p, i) => { const r = (i * 0.618) % 1, life = (t * 1.3 + r) % 1; p.visible = sk > 0.1; p.position.set(bp.x + (r - 0.5) * 12, bp.y + life * 6 * sk, bp.z + 2 + life * 6); const sc = 2 + life * 5; p.scale.set(sc, sc, 1); p.material.opacity = 0.55 * (1 - life) * sk; });
      ocean.visible = true;
      const a = lerp(2.25, 2.0, range(t, 46.65, 48.9));
      cam(V(x + Math.sin(a) * 150, 30, z + Math.cos(a) * 150), V(x, 6, z + 4), 34);
      ocean.userData.update(camera.position.x, camera.position.z, t, { color: '#20384a', foam: '#c9d4da', foamAt: 1.55 });
    }],
    // ---- 16. towed sonar over the seabed ----
    ['sonar', 48.9, 50.7, t => {
      show('under'); const o = O.under, s = t - 48.9;
      env({ top: '#04202c', mid: '#06303f', bottom: '#020c12', fog: ['#052a38', 6, 85], hemiC: ['#6fb0c8', '#0a2028', 1.3], keyC: ['#9fd8e8', 0.9], dir: V(0.2, 1, 0.1), focus: P3(o, 0, -60, 0), size: 40, exposure: 1.2 });
      const z = -10 + 2.4 * s, fy = UN.floorH(o.x + 0, o.z + z) + 9;
      UN.fish.position.set(0, fy - o.y, z); UN.fish.rotation.set(0.04 * Math.sin(t), 0, 0.03 * Math.sin(t * 0.7));
      UN.cable.position.set(0, (fy + 30) / 2, z - 14); UN.cable.scale.set(1, Math.hypot(30 - fy, 14), 1); UN.cable.rotation.set(Math.atan2(14, 30 - fy), 0, 0);
      UN.beams.forEach(b => { b.material.opacity = 0.07 + 0.05 * Math.sin(t * 9); });
      updateSwath(z);
      subLight.position.set(0, fy + 2, z + 3); subLight.intensity = 60;
      UN.shafts.forEach(sh => sh.visible = false); UN.ring.material.opacity = 0; UN.snow.position.set(0, 0, 0);
      path([[48.9, [10, fy + 3, z - 12], [0, fy - 1.5, z + 2], 44], [50.7, [9, fy + 2.6, z - 10.5], [0, fy - 1.6, z + 2.5], 44]], t, V(0, 0, 0).add(o).setY(0));
    }],
    // ---- 17. Réunion, July 2015: debris on the beach ----
    ['beach', 50.7, 53.9, t => {
      show('beach'); const o = O.beach; SEA.amp = 0.32; SEA.chop = 0.6; SEA.dir = Math.PI / 2 + 0.15;
      env({ top: '#6f9fd0', mid: '#e8e2cf', bottom: '#2f5868', fog: ['#c9d6dc', 160, 900], hemiC: ['#cfe0f0', '#4a4a3a', 0.85], keyC: ['#ffe8c4', 2.8], dir: V(0.55, 0.75, -0.45), focus: P3(o, 2, 0, 42), size: 14, exposure: 1.02, near: 0.1, far: 2500 });
      beachSetup(t, o);
      const w0 = P3(o, 8.8, 0, 43.4), w1 = P3(o, 3.4, 0, 42.6);
      place(WRK[0], w0); const p0 = walkTo(WRK[0], w0, w1, 50.7, 53.0, t, 0.75); groundSnap(WRK[0], BE.H(p0.x - o.x, p0.z - o.z) + o.y);
      if (t > 53.0) { arm(WRK[0], 0, -1.2, 0.15); lookAt(WRK[0], P3(o, 1.0, 0.2, 42.0)); WRK[0].neck.rotation.x = 0.35; }
      const q0 = P3(o, 10.6, 0, 44.3), q1 = P3(o, 4.4, 0, 43.6);
      place(WRK[1], q0); const p1 = walkTo(WRK[1], q0, q1, 51.0, 53.6, t, 0.75); groundSnap(WRK[1], BE.H(p1.x - o.x, p1.z - o.z) + o.y);
      blink(WRK[0], t, 0.2); blink(WRK[1], t, 0.9);
      path([[50.7, [-5.8, 1.3, 41.7], [4, 0.6, 42.6], 42], [53.9, [-4.9, 1.2, 41.8], [4, 0.6, 42.5], 40]], t, o);
      ocean.visible = true; ocean.userData.update(camera.position.x, camera.position.z, t, { color: '#2f6f80', foam: '#f4f6f4', foamAt: 0.6 });
    }],
    // ---- 18. the flaperon, with the narrator ----
    ['flaperon', 53.9, 56.6, t => {
      show('beach'); const o = O.beach; SEA.amp = 0.32; SEA.chop = 0.6; SEA.dir = Math.PI / 2 + 0.15;
      env({ top: '#6f9fd0', mid: '#e8e2cf', bottom: '#2f5868', fog: ['#c9d6dc', 160, 900], hemiC: ['#cfe0f0', '#4a4a3a', 0.85], keyC: ['#ffe8c4', 2.8], dir: V(0.55, 0.75, -0.45), focus: P3(o, 1, 0, 41.5), size: 6, exposure: 1.02, near: 0.1, far: 2500 });
      beachSetup(t, o);
      place(NAR, P3(o, 0.2, 0, 40.6), 0.1); kneel(NAR, 1); NAR.root.updateMatrixWorld(true); groundSnap(NAR, BE.H(0.2, 40.6) + o.y);
      say(NAR, t); blink(NAR, t, 0.3);
      const look = t < 55.2 ? P3(o, 1.0, 0.1, 42.0) : camera.position.clone(); lookAt(NAR, look, 0.9); if (t < 55.2) NAR.neck.rotation.x = 0.35;
      arm(NAR, 0, -0.1, 0.06); arm(NAR, 1, -0.1, 0.06);
      WRK.forEach(P => P.root.visible = false);
      path([[53.9, [0.95, 1.35, 48.4], [0.85, 0.34, 41.5], 36], [56.6, [0.92, 1.3, 47.6], [0.85, 0.36, 41.5], 35]], t, o);
      ocean.visible = true; ocean.userData.update(camera.position.x, camera.position.z, t, { color: '#2f6f80', foam: '#f4f6f4', foamAt: 0.6 });
    }],
    // ---- 19. the main wreckage remained missing: down into the dark ----
    ['deep', 56.6, 59.35, t => {
      show('under'); const o = O.under, k = easeInOut(range(t, 56.6, 59.35));
      const fyD = UN.floorH(24, 6), depth = lerp(-5, fyD + 7, k), fogC = new THREE.Color('#1d6478').lerp(new THREE.Color('#05202a'), k);
      env({ top: '#2a7f95', mid: '#0b3c4c', bottom: '#020c12', fog: ['#' + fogC.getHexString(), 4, lerp(110, 80, k)], hemiC: ['#6fb3c8', '#0a1e26', lerp(1.1, 0.8, k)], keyC: ['#bfeaf5', lerp(1.3, 0.55, k)], dir: V(0.1, 1, 0.2), focus: P3(o, 24, -60, 0), size: 40, exposure: 1.15 });
      UN.snow.position.set(24, 0, 0); UN.snow.rotation.y = t * 0.02;
      SEA.amp = 0.7; SEA.chop = 1; ocean.visible = true;
      UN.fish.position.set(9999, 0, 0); UN.cable.position.set(9999, 0, 0); updateSwath(null); subLight.intensity = 0;
      UN.shafts.forEach((sh, i) => { sh.visible = true; sh.position.set(24 + ((i * 7) % 30) - 15, -22, ((i * 11) % 30) - 15); sh.material.opacity = 0.18 * (1 - k * 0.8); });
      const rk = range(t, 58.1, 59.35); UN.ring.position.set(24, UN.floorH(24, 10) + 0.3, 10); UN.ring.scale.setScalar(2 + 60 * easeOut(rk)); UN.ring.material.opacity = 0.6 * (1 - rk) * (rk > 0 ? 1 : 0);
      cam(P3(o, 24, depth, -10 + 4 * k), P3(o, 24, depth - lerp(9, 6, k), lerp(14, 12, k)), 46);
      subLight.position.copy(camera.position).add(V(0, -2, 3)).sub(SETS.under.position); subLight.intensity = 90 * k; subLight.distance = 32;
      ocean.userData.update(camera.position.x, camera.position.z, t, { color: '#2a6a7a', foam: '#cfe6ee' });
    }],
    // ---- 20. the memorial wall at KLIA, today ----
    ['memorial', 59.35, 64.35, t => {
      show('term'); const o = O.term;
      env({ top: '#0a1124', mid: '#1c2338', bottom: '#0b0d12', hemiC: ['#4a4048', '#1a140e', 0.42], keyC: ['#ffd9a8', 1.35], dir: V(-0.3, 1, 0.8), focus: P3(o, 46, 0, 0), size: 6, exposure: 1.06 });
      hallLights[1].intensity = 10; termFlood.forEach(l => l.intensity = 0);
      TM.candles.forEach(c => { const fk = 0.85 + 0.15 * Math.sin(t * 13 + c.ph) * Math.sin(t * 7.3 + c.ph * 2); c.f.material.opacity = fk; c.f.scale.setScalar(0.32 * fk); });
      TM.candleLight.intensity = 6 * (0.9 + 0.1 * Math.sin(t * 11));
      place(NAR, P3(o, 46.2, 0, 0.05), -0.08); say(NAR, t, true); blink(NAR, t, 0.4); arm(NAR, 0, -0.06, 0.06); arm(NAR, 1, -0.06, 0.06); brows(NAR, 0.25, -0.15);
      jetT.G.position.set(9999, 0, 0);
      path([[59.35, [46.7, 1.65, 7.4], [46.2, 1.95, -1], 40], [64.35, [46.5, 1.62, 6.2], [46.2, 1.9, -1], 38]], t, o);
    }],
    // ---- 21. dusk on the shore; the question; end card ----
    ['outro', 64.35, 99, t => {
      show('beach'); const o = O.beach; SEA.amp = 0.4; SEA.chop = 0.6; SEA.dir = Math.PI / 2 + 0.15;
      env({ top: '#1d2a4a', mid: '#f0a070', bottom: '#2a3550', fog: ['#c08a78', 140, 900], hemiC: ['#e0b8b0', '#3a3430', 1.05], keyC: ['#ffb27a', 2.2], dir: V(-0.3, 0.25, -0.95), focus: P3(o, -6, 0, 41), size: 10, exposure: 1.08, near: 0.1, far: 2500 });
      narFill.color.set('#ffd2a8'); narFill.position.copy(P3(o, -5.2, 2.3, 44.6)); narFill.intensity = 9;
      beachSetup(t, o); BE.flaperon.visible = false; WRK.forEach(P => P.root.visible = false);
      const turn = easeInOut(range(t, 64.45, 65.2));
      place(NAR, P3(o, -6, 0, 41.9), lerp(Math.PI, Math.PI * 2 - 0.25, turn)); groundSnap(NAR, BE.H(-6, 41.9) + o.y);
      say(NAR, t); blink(NAR, t, 0.6); arm(NAR, 0, -0.05, 0.06); arm(NAR, 1, -0.05, 0.06);
      path([[64.35, [-5.6, 1.55, 46.4], [-6.0, 1.45, 38], 40], [66.4, [-5.5, 1.6, 45.8], [-6.0, 1.5, 39], 40], [70.4, [-4.0, 6.5, 51.5], [-7, 1.0, 30], 44]], t, o);
      ocean.visible = true; ocean.userData.update(camera.position.x, camera.position.z, t, { color: '#3d4f6a', foam: '#f6dccb', foamAt: 0.6 });
    }],
  ];

  // ---------- per-set helpers used by several shots ----------
  function cabinSetup(t, o, variant) {
    env({ top: '#000', mid: '#000', bottom: '#000', hemiC: ['#a49cc8', '#3a3040', 0.95], keyC: ['#ffe0b8', 0.9], dir: V(0.2, 1, -0.3), focus: P3(o, 0, 0, CB.z0 + 4), size: 9, exposure: 1.15 });
    cabinLights.forEach((l, i) => l.intensity = [14, 14, 8][i]); narFill.color.set('#ffe2c0'); narFill.position.copy(P3(o, 0, 2.3, CB.z0 - 1.2)); narFill.intensity = 12; narFill.distance = 14; readLights.forEach(l => l.intensity = 12);
    PAX.forEach((P, i) => {
      if (P.isKidSeat) return;
      const s = P.seat; place(P, P3(o, s.x, 0, s.z - 0.02), Math.PI); sit(P, CAB.seatTop);
      arm(P, 0, -0.28, 0.0); arm(P, 1, -0.28, 0.0); blink(P, t, i * 0.37);
      if (P.pose === 0) { for (const e of P.eyes) e.scale.y = 0.12; P.neck.rotation.x = 0.18; P.neck.rotation.z = 0.12 * (i % 2 ? 1 : -1); neutral(P); } // asleep
      else if (P.pose === 1) { arm(P, 0, -0.95, 0.0); P.neck.rotation.x = 0.32; } // reading something in the right hand
      else if (P.pose === 2) { P.neck.rotation.y = 0.3 * Math.sin(t * 0.4 + i); }
    });
    // mother and child (child asleep against her arm)
    if (MOM && momSeat) { const s = momSeat.seat; place(KID, P3(o, s.x, 0, s.z - 0.02), Math.PI); sit(KID, CAB.seatTop / 0.72 * 0.72); KID.root.scale.setScalar(0.72); arm(KID, 0, -0.3, 0); arm(KID, 1, -0.3, 0); for (const e of KID.eyes) e.scale.y = 0.12; neutral(KID); KID.neck.rotation.z = -0.28; KID.body.rotation.z = -0.1; }
    // the steward walks up the aisle carrying a blanket (cabin2 only)
    if (variant === 1) {
      const a = P3(o, 2.15, 0, CB.z0 + 6.8), b = P3(o, 2.15, 0, CB.z0 + 2.9);
      walkTo(STEW, a, b, 11.9, 15.0, t); STEW.root.visible = true; blink(STEW, t, 0.2);
      arm(STEW, 0, -0.95, 0.0); arm(STEW, 1, -0.95, 0.0); STEW.root.updateMatrixWorld(true);
      blanket.visible = true; blanket.position.copy(STEW.hands[0].getWorldPosition(V(0, 0, 0)).add(STEW.hands[1].getWorldPosition(V(0, 0, 0))).multiplyScalar(0.5)); blanket.position.y += 0.02; blanket.rotation.set(0, STEW.root.rotation.y, 0);
      lookAt(STEW, P3(o, 1.1, 0.9, CB.z0 + 1.1), 0.5);
    }
  }
  function atcSetup(t, o, radio = false) {
    env({ top: '#000', mid: '#000', bottom: '#000', hemiC: ['#3a5a80', '#0a0c10', 0.62], keyC: ['#9fc0ff', 0.6], dir: V(0.2, 1, 0.4), focus: P3(o, 0, 0, 0), size: 12, exposure: 1.18 });
    atcFill.intensity = 48; AT.consoles.forEach(c => c.glow.intensity = 3.0);
    const seatOf = [0, 1, 2, 3, 5, 6];
    CTRL.forEach((P, j) => {
      const c = AT.consoles[seatOf[j]]; place(P, P3(o, c.x - 0.2, 0, c.z + 0.8), Math.PI); sit(P, 0.3); blink(P, t, j * 0.9);
      arm(P, 0, -0.9, 0.0); arm(P, 1, -0.9, 0.0); P.neck.rotation.x = -0.05;
      AT.chairs[seatOf[j]].visible = true;
    });
    // the MH370 sector controller at console 5 (CTRL[4]) leans in and keys the radio
    const P = CTRL[4], c = AT.consoles[5];
    const press = t > 21.9 && t < 23.6 ? 1 : (t > 28.75 && t < 29.95 ? 1 : 0);
    const lean = 0.1 + 0.03 * easeInOut(range(t, 21.6, 22.2));
    P.body.rotation.x = lean;
    const ptt = c.ptt.getWorldPosition(V(0, 0, 0)).add(V(0, 0.02 + (press ? 0 : 0.05), 0));
    const d = pointArm(P, 0, ptt);
    lookAt(P, P3(o, c.x, 1.55, c.z - 0.4), 0.7);
    c.tx.material.emissiveIntensity = press ? 2.4 : 0; c.rx.material.emissiveIntensity = 0;
    c.meter.forEach((m, k) => { m.material.emissiveIntensity = press && k < 3 + 3 * Math.abs(Math.sin(t * 17 + k)) ? 1.5 : 0; });
    if (t >= 21.6 && t < 28.55) { place(SUP, P3(o, c.x + 0.55, 0, c.z + 1.75), Math.PI + 0.25); blink(SUP, t, 0.5); lookAt(SUP, P3(o, c.x, 1.6, c.z - 0.4), 0.8); SUP.body.rotation.x = 0.12; arm(SUP, 0, -0.25, 0.05); arm(SUP, 1, -0.25, 0.05); frown(SUP); }
    P.talkAmp = press ? Math.max(0, Math.sin(t * 11) * Math.sin(t * 2.7)) : 0; talk(P, P.talkAmp * 0.6);
    DBG.reach = d;
  }
  function beachSetup(t, o) {
    // the flaperon lies on the wet pebbles just above the waterline
    const fx = 1.0, fz = 42.0, yaw = 1.0;
    BE.flaperon.visible = true; BE.flaperon.position.set(fx, BE.H(fx, fz) - BE.flaperon.userData.bottom - 0.03, fz); BE.flaperon.rotation.set(-Math.atan(0.045), yaw, 0);
    // swash: three foam sheets running up the slope and draining back, offset in time
    BE.swash.forEach((m, i) => { const ph = ((t * 0.16 + i / 3) % 1), up = Math.sin(ph * Math.PI); m.position.set(0, 0, 0); const zz = 38.2 + up * 3.4; m.position.set(0, 0, zz); const p = m.geometry.attributes.position; for (let j = 0; j < p.count; j++) { const x = p.getX(j), z = p.getZ(j); p.setY(j, BE.H(x, zz + z) + 0.025); } p.needsUpdate = true; m.material.opacity = 0.75 * Math.sin(ph * Math.PI) ** 0.6; });
    { const zz = 36.5; const p = BE.waterSheet.geometry.attributes.position; BE.waterSheet.position.set(0, 0, zz); for (let j = 0; j < p.count; j++) { const x = p.getX(j), z = p.getZ(j); p.setY(j, Math.max(BE.H(x, zz + z) + 0.012, Math.min(0.05, seaH(o.x + x, o.z + zz + z, t)))); } p.needsUpdate = true; }
  }
  // the dashed southern track on the table: world position of its drawing tip
  const southTip = k => {
    const pts = TRACK_SOUTH.map(chartXY); let L = 0; const seg = []; for (let i = 1; i < pts.length; i++) { const d = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); seg.push(d); L += d; }
    let left = L * Math.max(0.02, k), i = 0; while (i < seg.length - 1 && left > seg[i]) { left -= seg[i]; i++; }
    const f = Math.min(1, left / seg[i]), x = lerp(pts[i][0], pts[i + 1][0], f), y = lerp(pts[i][1], pts[i + 1][1], f);
    return [(x / 1680) * MP.W - MP.W / 2, MP.TH + 0.02, (y / 1960) * MP.D - MP.D / 2];
  };
  // sonar swath: a strip that hugs the seabed behind the towfish
  const swathGeo = new THREE.PlaneGeometry(1, 1, 30, 40), swathMesh = new THREE.Mesh(swathGeo, new THREE.MeshBasicMaterial({ color: '#6fd4e4', transparent: true, opacity: 0.16, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide }));
  swathMesh.userData.noAO = true; SETS.under.add(swathMesh); swathMesh.frustumCulled = false;
  function updateSwath(z) {
    swathMesh.visible = z !== null; if (z === null) return;
    const p = swathGeo.attributes.position, o = O.under;
    for (let j = 0; j < p.count; j++) { const u = (j % 31) / 30, v = Math.floor(j / 31) / 40; const x = (u - 0.5) * 120, zz = z - 2 - v * 60; p.setXYZ(j, x, UN.floorH(o.x + x, o.z + zz) - o.y + 0.25, zz); }
    p.needsUpdate = true;
  }

  // ================= RENDER =================
  const applyShot = (sh, t) => {
    CAST.forEach(P => { P.root.visible = false; if (P.root.parent !== scene) scene.add(P.root); });
    hideFX(); AT.chairs.forEach(c => c.visible = true);
    hallLights.forEach(l => l.intensity = 0); termFlood.forEach(l => l.intensity = 0); runLight.intensity = 0; cabinLights.forEach(l => l.intensity = 0); readLights.forEach(l => l.intensity = 0); atcFill.intensity = 0; mapLamp.intensity = 0; pressKey.intensity = 0; arrFill.intensity = 0; subLight.intensity = 0; subLight.distance = 30; PR.flashLight.intensity = 0; narFillReset();
    sh[3](t);
    sky.position.copy(camera.position);
  };
  const DBG = {};
  window.renderFrame = tIn => {
    const t = Math.min(tIn, DURATION - 1 / FPS);
    const i = SHOTS.findIndex(s => t >= s[1] && t < s[2]), sh = SHOTS[Math.max(0, i)];
    const prevShot = i > 0 && t < sh[1] + DISSOLVE ? SHOTS[i - 1] : null;
    if (prevShot) { applyShot(prevShot, t); composer.render(); prevCtx.clearRect(0, 0, 1080, 1920); prevCtx.drawImage(renderer.domElement, 0, 0); prevCanvas.style.opacity = 1 - ease(range(t, sh[1], sh[1] + DISSOLVE)); }
    else prevCanvas.style.opacity = 0;
    applyShot(sh, t);
    composer.render();
    updateOverlay(t);
  };
  window.DBG = Object.assign(DBG, { SP, key, NAR, jetR, pivotR, camera, CTRL, AT, MP, BE, O, SHOTS, PAX, STEW, FAM, pointArm });
  window.overlayEvents = overlayEvents;
  window.DURATION = DURATION;
  window.renderFrame(0);
  window.ready = true;
}
init().catch(e => { console.error(e); window.initError = String(e && e.stack || e); });
