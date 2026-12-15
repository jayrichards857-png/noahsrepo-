// "The 28-Year Walk Home": Karl Bushby's Goliath Expedition (1998-2026), a vertical low-poly documentary Short.
// Every frame is a pure function of time. Only the narrator's mouth follows the narration; nobody else ever opens
// their mouth (smiles and laughs are closed-mouth). Karl ages across the video: the young photo is the 1998 look,
// the older photo the 2026 look, and the looks in between are interpolated (cast.js).
import { THREE, clamp, lerp, range, ease, easeOut, easeInOut, rng, V, mat, mesh, box, cyl, at, createRenderer } from './engine.js';
import { rest, arm, talk, blink, brows, walk, run, resetLegs, groundSnap, kneel, sit, HIP_H } from './blocky.js';
import { make, crowd } from './cast.js';
import { buildSets, S, H, MUMDOOR, FACADE, trailX, waveH, ll, GR, CLIFF_X, makeCart, poseCart, addBackpack, addHarness, makePickup, makeBoat, makePulk, makeHandFlag } from './sets.js';
import { initOverlay, updateOverlay, setCaptions, overlayEvents } from './overlay.js';

const FPS = 30, DURATION = 71.0, DISSOLVE = 0.3;
const q = new URLSearchParams(location.search);
const { renderer, scene, camera, composer, camSet } = createRenderer({ ao: q.get('ao') !== '0', fov: 40 });
document.getElementById('stage').prepend(renderer.domElement);
const prevCanvas = document.getElementById('prev'), prevCtx = prevCanvas.getContext('2d');
let AMP = [];
const amp = t => AMP[Math.min(AMP.length - 1, Math.max(0, Math.round(t * FPS)))] || 0;

async function init() {
  for (const f of ['500 40px Rubik', '700 40px Rubik', '800 40px Rubik', '900 40px Rubik', '700 40px "Playfair Display"', '800 40px "Playfair Display"', 'italic 600 40px "Playfair Display"', 'italic 700 40px "Playfair Display"']) await document.fonts.load(f);
  await document.fonts.ready;
  AMP = await (await fetch('amp.json')).json();
  setCaptions(await (await fetch('captions.json')).json());
  const MASK = await (await fetch('globe.json')).json();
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
        if (stars > 0.0) { vec3 q = floor(vp * 420.0); float r = h(q); c += vec3(0.85, 0.9, 1.0) * stars * step(0.996, r) * (0.5 + 0.5 * h(q + 1.7)) * smoothstep(-0.2, 0.3, y + stars * 1.0); }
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
  const L = {
    HULL: { top: '#7f9fc4', mid: '#dfe5ea', bottom: '#8a8884', fog: ['#d6dde4', 35, 230], hemiC: ['#eef2f8', '#6a6258', 1.15], keyC: ['#fff0dc', 1.7], dir: V(0.45, 0.75, 0.5), sunC: '#fff0d8', exposure: 1.02 },
    NOV: { top: '#8a9cb4', mid: '#e2e4e4', bottom: '#8a8884', fog: ['#d8dcde', 30, 220], hemiC: ['#f0f2f6', '#6a6258', 1.2], keyC: ['#ffe8cc', 1.45], dir: V(-0.5, 0.6, 0.55), sunC: '#ffe8c8', exposure: 1.03 },
    DUSK: { top: '#16203e', mid: '#7a6c8c', bottom: '#2c2a36', fog: ['#4e5070', 25, 180], hemiC: ['#9aaad0', '#3a3440', 0.7], keyC: ['#ffc890', 0.55], dir: V(-0.6, 0.22, -0.5), sunC: '#ff9a60', exposure: 1.12, stars: 0.12 },
    PATA: { top: '#3f76bc', mid: '#c8dcea', bottom: '#8a8a7a', fog: ['#c4d6e4', 140, 1500], hemiC: ['#e8f0f8', '#7a6a50', 1.0], keyC: ['#fff0d8', 2.35], dir: V(0.55, 0.55, 0.35), sunC: '#fff2dc', exposure: 1.0 },
    GREY: { top: '#6a7a8c', mid: '#c4cad0', bottom: '#7a7a72', fog: ['#b8c0c6', 60, 700], hemiC: ['#dce2e8', '#6a6450', 1.1], keyC: ['#f0f0f0', 1.0], dir: V(0.3, 0.8, 0.4), exposure: 1.02 },
    STORM: { top: '#363c46', mid: '#646a74', bottom: '#4a4a46', fog: ['#585e68', 12, 150], hemiC: ['#9aa4ae', '#3a3a36', 0.95], keyC: ['#aab4bc', 0.75], dir: V(-0.35, 0.8, -0.5), exposure: 1.14 },
    JUNGLE: { top: '#86a886', mid: '#c0cca4', bottom: '#4a5a3a', fog: ['#6a8a5e', 18, 150], hemiC: ['#c8e0b0', '#2a3a1a', 0.85], keyC: ['#fff0c0', 1.7], dir: V(0.35, 0.9, 0.15), exposure: 1.08 },
    DESERT: { top: '#3874c4', mid: '#ead8bc', bottom: '#b08a60', fog: ['#e8d8c0', 160, 1300], hemiC: ['#fff4e0', '#a07850', 1.0], keyC: ['#fff0d0', 2.6], dir: V(-0.35, 0.7, 0.45), sunC: '#fff4dc', exposure: 0.98 },
    ICE: { top: '#6e839c', mid: '#d4dce4', bottom: '#b8c4d0', fog: ['#ccd6e0', 25, 360], hemiC: ['#eef4fa', '#8a96a4', 1.25], keyC: ['#f4f6fa', 0.95], dir: V(0.5, 0.35, 0.45), exposure: 0.98 },
    CASPIAN: { top: '#3d80c6', mid: '#d6e6ee', bottom: '#6a8a9a', fog: ['#cfe0ea', 90, 1600], hemiC: ['#eef6fc', '#4a6a7a', 1.0], keyC: ['#fff2dc', 2.2], dir: V(0.45, 0.6, 0.5), sunC: '#fff4e0', exposure: 1.0 },
    CHANNEL: { top: '#5c80a6', mid: '#d4dce2', bottom: '#5a6a74', fog: ['#c8d2da', 400, 6500], hemiC: ['#e8eef4', '#4a5a64', 1.05], keyC: ['#fff0dc', 1.9], dir: V(0.25, 0.5, 0.75), sunC: '#fff0dc', exposure: 1.0 },
    FRANCE: { top: '#4f86c0', mid: '#dae6ee', bottom: '#6a8a5a', fog: ['#d2dee8', 220, 3400], hemiC: ['#eef4fa', '#6a7a4a', 1.0], keyC: ['#fff2dc', 2.2], dir: V(-0.4, 0.6, 0.55), sunC: '#fff2dc', exposure: 1.0 },
    SPACE: { top: '#04060e', mid: '#0a1630', bottom: '#04060e', fog: null, hemiC: ['#9ab8e8', '#141a28', 0.55], keyC: ['#fff4e4', 2.5], exposure: 1.0, stars: 1.2, near: 0.1, far: 400, ao: false },
  };
  const look = (Lp, o) => env({ ...Lp, ...o });

  // ================= WORLD =================
  buildSets(scene, MASK);
  let GH = H.street;
  const useSet = name => { for (const k in S) S[k].visible = k === name; GH = { street: H.street, pata: H.pata, jungle: H.jungle, desert: H.desert, ice: H.ice, sea: H.beach, france: H.france, globe: () => 0 }[name]; };
  const G0 = (x, z) => V(x, GH(x, z), z);
  const softTex = (hard = 0) => { const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d'); const gr = g.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(hard, 'rgba(255,255,255,0.9)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c); };
  const soft = softTex(0.05), dot = softTex(0.45);
  const sprite = (c, op = 1, add = false) => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: soft, color: c, transparent: true, depthWrite: false, opacity: op, fog: !add })); if (add) s.material.blending = THREE.AdditiveBlending; s.userData.noAO = true; scene.add(s); return s; };
  const mod = (a, n) => ((a % n) + n) % n;
  // rain: streaks around the camera, slanted by the wind
  const RAIN_N = 2600, RR = rng(99), rainSeed = Array.from({ length: RAIN_N }, () => [RR(), RR(), RR(), RR()]);
  const rainGeo = new THREE.BufferGeometry(); rainGeo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(RAIN_N * 6), 3));
  const RAIN = new THREE.LineSegments(rainGeo, new THREE.LineBasicMaterial({ color: '#d4dce4', transparent: true, opacity: 0.5, fog: false })); RAIN.frustumCulled = false; RAIN.userData.noAO = true; scene.add(RAIN);
  const rain = (t, k = 1, wind = V(2.5, 0, 1.0)) => { RAIN.visible = k > 0; if (!k) return; RAIN.material.opacity = 0.5 * k; const c = camera.position, p = rainGeo.attributes.position, B = 9, vy = 11, dl = 0.045;
    for (let i = 0; i < RAIN_N; i++) { const [a, b, cc, d] = rainSeed[i]; const x = a * 400 + wind.x * t, y = b * 400 - vy * t * (0.85 + 0.3 * d), z = cc * 400 + wind.z * t;
      const px = c.x + mod(x - c.x, 2 * B) - B, py = c.y + mod(y - c.y, 1.4 * B) - 0.7 * B, pz = c.z + mod(z - c.z, 2 * B) - B;
      p.setXYZ(i * 2, px, py, pz); p.setXYZ(i * 2 + 1, px - wind.x * dl, py + vy * dl, pz - wind.z * dl); }
    p.needsUpdate = true; };
  // blowing snow (points)
  const SNOW_N = 2600, SR = rng(77), snowSeed = Array.from({ length: SNOW_N }, () => [SR(), SR(), SR(), SR()]);
  const snowGeo = new THREE.BufferGeometry(); snowGeo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(SNOW_N * 3), 3));
  const snowMat = new THREE.PointsMaterial({ map: dot, size: 0.04, sizeAttenuation: true, transparent: true, depthWrite: false, color: '#ffffff', opacity: 0.9 });
  const SNOW = new THREE.Points(snowGeo, snowMat); SNOW.frustumCulled = false; SNOW.userData.noAO = true; scene.add(SNOW);
  const snow = (t, k = 1, wind = 3, B = 10, size = 0.04) => { SNOW.visible = k > 0; if (!k) return; snowMat.opacity = 0.9 * k; snowMat.size = size; const c = camera.position, pos = snowGeo.attributes.position;
    for (let i = 0; i < SNOW_N; i++) { const [a, b, cc, d] = snowSeed[i]; const x = a * 400 + t * wind * (0.7 + 0.6 * d), y = b * 400 - t * (0.4 + 0.3 * d) + Math.sin(t * 2 + d * 30) * 0.2, z = cc * 400 + Math.cos(t * 1.3 + d * 20) * 0.3;
      let px = c.x + mod(x - c.x, 2 * B) - B, py = c.y + mod(y - c.y, B) - 0.5 * B, pz = c.z + mod(z - c.z, 2 * B) - B;
      if (Math.hypot(px - c.x, py - c.y, pz - c.z) < 0.8) py += B; pos.setXYZ(i, px, py, pz); }
    pos.needsUpdate = true; };
  const MIST = Array.from({ length: 20 }, () => sprite('#e8f0e0', 0.3));
  const mist = (t, c, op = 0.3, col = '#e8f0e0', spread = 30, h0 = 0.4) => MIST.forEach((s, i) => { const r1 = (i * 0.618) % 1, r2 = (i * 0.414) % 1; s.visible = true; s.material.color.set(col);
    s.position.set(c.x + (r1 - 0.5) * spread + Math.sin(t * 0.1 + i) * 1.2, c.y + h0 + r2 * 1.2, c.z + (r2 - 0.5) * spread); s.scale.set(8, 2.6, 1); s.material.opacity = op * clamp((s.position.distanceTo(camera.position) - 3) / 6); });
  const SPLASH = Array.from({ length: 16 }, () => sprite('#ffffff', 0.6));
  const LIGHTS = Array.from({ length: 4 }, () => { const l = new THREE.PointLight('#ffb466', 0, 8, 1.6); scene.add(l); return l; });

  // ================= CAST =================
  const C = {}; const CAST = [];
  const add = P => { scene.add(P.root); CAST.push(P); P.root.visible = false; return P; };
  for (const k of ['nar', 'k98', 'k06w', 'k06', 'k13', 'k19', 'k24', 'k26', 'k26s', 'ice2', 'swim2', 'mum', 'driver']) C[k] = add(make(k));
  const k98b = add(make('k98')), k98c = add(make('k98'));          // young Karl with a backpack (jungle), and pulling the cart (duplicate rigs keep the gear fixed)
  addHarness(C.k98); addHarness(C.k06); addHarness(C.ice2); addBackpack(k98b, '#4a5a3a');
  [C.k06w, C.k13, C.k19, C.k26].forEach(P => addBackpack(P, '#3c4a5a')); addHarness(k98c);
  const CROWD = Array.from({ length: 22 }, (_, i) => add(crowd(i)));
  // props
  const CART = makeCart(); scene.add(CART);
  const TRUCK = makePickup('#d8d4cc'); scene.add(TRUCK);
  const BOAT = makeBoat(); scene.add(BOAT);
  const PULKS = [makePulk('#c23a2b'), makePulk('#2d5f8c')]; PULKS.forEach(p => scene.add(p));
  const FLAGS = Array.from({ length: 10 }, () => { const f = makeHandFlag(); scene.add(f); return f; });
  const TRACES = Array.from({ length: 4 }, () => { const m = mesh(cyl(0.012, 0.012, 1, 5), mat('#1c1c1c', { rough: 0.7 }), { cast: false }); scene.add(m); return m; });
  // the cab interior: a seat back and a steering wheel (the windows are see-through)
  at(mesh(new THREE.BoxGeometry(1.5, 0.62, 0.12), mat('#2a2a2c', { rough: 0.8 })), 0, 1.2, 1.55, TRUCK);
  const wheelR = at(mesh(new THREE.TorusGeometry(0.15, 0.022, 5, 14), mat('#1a1a1a', { rough: 0.6 })), 0.42, 1.3, 2.5, TRUCK); wheelR.rotation.x = -0.6;
  TRUCK.scale.setScalar(1.35);
  // the plane crossed out over the globe
  const PLANE = new THREE.Group(); { const w = mat('#f4f4f2', { rough: 0.4 }), b = mat('#e8742a', { rough: 0.5 });
    at(mesh(cyl(0.05, 0.05, 0.55, 8), w), 0, 0, 0, PLANE).rotation.x = Math.PI / 2; at(mesh(new THREE.ConeGeometry(0.05, 0.12, 8), w), 0, 0, 0.33, PLANE).rotation.x = Math.PI / 2;
    at(mesh(box(0.62, 0.012, 0.12), w), 0, 0, 0.02, PLANE); at(mesh(box(0.22, 0.01, 0.06), w), 0, 0, -0.24, PLANE); at(mesh(box(0.01, 0.1, 0.07), b), 0, 0.05, -0.25, PLANE); }
  scene.add(PLANE);
  // wipe objects for the ageing montage (a big foreground post that slides across the lens)
  const WIPE = mesh(new THREE.BoxGeometry(0.46, 4, 0.3), new THREE.MeshStandardMaterial({ color: '#4a3a2c', roughness: 0.9 }), { cast: false }); scene.add(WIPE); WIPE.userData.noAO = true;

  // ================= GLOBE: route, chord, pins =================
  const WAY = [[-70.9, -53.15], [-72.9, -41.5], [-70.6, -33.4], [-70.4, -23.6], [-77.0, -12.0], [-78.5, -0.2], [-74.1, 4.7], [-77.5, 8.0], [-79.5, 9.0], [-84.0, 10.0], [-90.5, 14.6], [-99.1, 19.4],
    [-111, 31], [-117, 40], [-122.3, 47.6], [-127, 54], [-135, 61], [-147.7, 64.8], [-165.4, 64.5], [-168.0, 65.6], [-169.8, 66.15], [-177.5, 64.7], [166.4, 68.05], [129.7, 62.0], [107.6, 51.8], [106.9, 47.9],
    [100, 42.5], [87.6, 43.8], [76.9, 43.2], [62, 44], [51.2, 43.65], [49.9, 40.4], [44.8, 41.7], [32.9, 39.9], [29.0, 41.0], [23.3, 42.7], [20.5, 44.8], [19.0, 47.5], [16.4, 48.2], [11.6, 48.1], [7.75, 48.6], [2.35, 48.86], [1.58, 50.87], [1.3, 51.12], [-0.12, 51.5], [-0.34, 53.74]];
  const RR_ = GR * 1.02, slerpLL = (a, b, n) => { const A = ll(a[0], a[1], 1), B = ll(b[0], b[1], 1), om = Math.acos(clamp(A.dot(B), -1, 1)), out = [];
    for (let k = 0; k < n; k++) { const u = k / n; out.push(om < 1e-4 ? A.clone() : A.clone().multiplyScalar(Math.sin((1 - u) * om) / Math.sin(om)).add(B.clone().multiplyScalar(Math.sin(u * om) / Math.sin(om)))); } return out; };
  const routePts = []; for (let i = 0; i < WAY.length - 1; i++) { const a = WAY[i], b = WAY[i + 1], n = Math.max(2, Math.ceil(Math.acos(clamp(ll(a[0], a[1], 1).dot(ll(b[0], b[1], 1)), -1, 1)) * 180 / Math.PI)); routePts.push(...slerpLL(a, b, n)); }
  routePts.push(ll(...WAY[WAY.length - 1], 1)); routePts.forEach(p => p.setLength(RR_));
  const routeCurve = new THREE.CatmullRomCurve3(routePts, false, 'centripetal'); const RSEG = routePts.length * 3, RRAD = 6;
  const routeGeo = new THREE.TubeGeometry(routeCurve, RSEG, 0.032, RRAD, false);
  const ROUTE = mesh(routeGeo, new THREE.MeshStandardMaterial({ color: '#f6c445', emissive: new THREE.Color('#f08a24'), emissiveIntensity: 0.9, roughness: 0.4 }), { cast: false }); S.globe.add(ROUTE);
  const routeLen = routeCurve.getLength();
  // fraction of the route at each waypoint (by arc length), for timing the reveal
  const wayFrac = (() => { const lens = routeCurve.getLengths(RSEG), f = []; let j = 0; for (let i = 0; i < WAY.length; i++) { const P = ll(...WAY[i], RR_); let best = 0, bd = 1e9; for (let k = 0; k <= RSEG; k++) { const d = routeCurve.getPointAt(k / RSEG).distanceTo(P); if (d < bd) { bd = d; best = k / RSEG; } } f.push(best); } return f; })();
  const headLL = k => { const p = routeCurve.getPointAt(Math.min(0.9999, clamp(k))), r = p.length(); let lon = Math.atan2(p.x, p.z) * 180 / Math.PI; const lat = Math.asin(p.y / r) * 180 / Math.PI;
    if (k > wayFrac[20] && lon > -20) lon -= 360; return [lon, lat]; };
  const showRoute = k => { k = clamp(k); ROUTE.visible = k > 0; routeGeo.setDrawRange(0, Math.floor(k * RSEG) * RRAD * 6); HEAD.visible = k > 0 && k < 1; HEADG.visible = HEAD.visible; if (k > 0) { const p = routeCurve.getPointAt(Math.min(0.9999, k)); HEAD.position.copy(p); HEADG.position.copy(p); } };
  const HEAD = mesh(new THREE.SphereGeometry(0.075, 12, 8), new THREE.MeshBasicMaterial({ color: '#fff4d0' }), { cast: false }); S.globe.add(HEAD);
  const HEADG = new THREE.Sprite(new THREE.SpriteMaterial({ map: soft, color: '#f6c445', transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })); HEADG.scale.set(0.6, 0.6, 1); HEADG.userData.noAO = true; S.globe.add(HEADG);
  // dashed arcs (the shortcut, the blocked routes, the sea crossing)
  const dashArc = (pts, col, r = 0.022, on = 0.12, off = 0.08) => { const g = new THREE.Group(); const curve = new THREE.CatmullRomCurve3(pts), Lc = curve.getLength(); let s = 0; const m = new THREE.MeshStandardMaterial({ color: col, emissive: new THREE.Color(col), emissiveIntensity: 0.7 });
    while (s < Lc) { const a = s / Lc, b = Math.min(1, (s + on) / Lc); const seg = []; for (let k = 0; k <= 3; k++) seg.push(curve.getPointAt(a + (b - a) * k / 3)); g.add(mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(seg), 3, r, 5, false), m, { cast: false })); s += on + off; }
    g.userData.n = g.children.length; S.globe.add(g); return g; };
  const reveal = (g, k) => { g.visible = k > 0; g.children.forEach((c, i) => c.visible = i < Math.ceil(k * g.userData.n)); };
  const arcPts = (a, b, alt = 1.0, n = 60) => slerpLL(a, b, n).map((p, i) => p.setLength(GR * (1.02 + alt * Math.sin(Math.PI * i / (n - 1)) * 0.12)));
  const SHORT = dashArc([...arcPts([-70.9, -53.15], [-0.34, 53.74], 1.3, 80), ll(-0.34, 53.74, GR * 1.02)], '#fff4d0', 0.026, 0.18, 0.12);
  const lineLL = (list, alt = 1.02) => { const out = []; for (let i = 0; i < list.length - 1; i++) out.push(...slerpLL(list[i], list[i + 1], 12)); out.push(ll(...list[list.length - 1], 1)); return out.map(p => p.setLength(GR * alt)); };
  const NORTHR = dashArc(lineLL([[51.2, 43.65], [53.0, 46.8], [51.9, 47.1], [48.0, 46.35], [47.5, 43.0], [49.6, 40.6]]), '#e8452e', 0.02, 0.07, 0.05);
  const SOUTHR = dashArc(lineLL([[51.2, 43.65], [53.0, 40.0], [55.0, 37.6], [53.0, 36.7], [49.0, 37.5], [48.8, 38.5], [49.6, 40.4]]), '#e8452e', 0.02, 0.07, 0.05);
  const SEAR = dashArc(lineLL([[51.2, 43.65], [50.4, 42.2], [49.9, 40.4]], 1.025), '#f6c445', 0.026, 0.08, 0.05);
  const PINS = { pa: ll(-70.9, -53.15, RR_), hull: ll(-0.34, 53.74, RR_), ru: ll(47.4, 46.9, RR_), ir: ll(54.2, 36.4, RR_), kz: ll(55.5, 44.8, RR_), az: ll(47.6, 40.4, RR_),
    sa: ll(-60, -12, RR_), na: ll(-100, 48, RR_), as: ll(95, 47, RR_), eu: ll(14, 49, RR_) };
  const pinMarks = {}; for (const k of ['pa', 'hull']) { const m = mesh(new THREE.SphereGeometry(0.07, 10, 8), new THREE.MeshBasicMaterial({ color: '#f08a24' }), { cast: false }); m.position.copy(PINS[k]); S.globe.add(m); pinMarks[k] = m; }
  let PINOUT = {};
  const project = (key, p) => { const v = p.clone(); camera.updateMatrixWorld(true); S.globe.updateMatrixWorld(true); if (S.globe.visible) v.applyMatrix4(S.globe.matrixWorld); const facing = v.clone().normalize().dot(camera.position.clone().sub(v).normalize()) > 0.12;
    const s = v.clone().project(camera); PINOUT[key] = { x: (s.x * 0.5 + 0.5) * 1080, y: (-s.y * 0.5 + 0.5) * 1920, z: s.z, vis: facing }; };
  // globe camera: orbit at (lon, lat, distance), looking at the centre (optionally a little off-centre)
  const globeCam = (lon, lat, d, fov = 40, off = V(0, 0, 0)) => { const p = ll(lon, lat, d); cam(p, off, fov); const lt = camera.position.clone().normalize().applyAxisAngle(V(0, 1, 0), 0.55).add(V(0, 0.35, 0));
    look(L.SPACE, { dir: lt }); };

  // ================= HELPERS =================
  const grab = P => { const o = []; P.root.traverse(nd => o.push([nd, nd.position.clone(), nd.rotation.clone()])); return o; };
  const blendTo = (g, k) => g.forEach(([nd, p, r]) => { nd.position.lerp(p, k); nd.rotation.set(lerp(nd.rotation.x, r.x, k), lerp(nd.rotation.y, r.y, k), lerp(nd.rotation.z, r.z, k)); });
  const place = (P, pos, yaw = 0, sc = 1) => { P.root.visible = true; P.root.position.copy(pos); P.root.rotation.order = 'XYZ'; P.root.rotation.set(0, yaw, 0); P.root.scale.setScalar(sc); rest(P); resetLegs(P); P.body.position.z = 0; P.body.rotation.set(0, 0, 0); };
  const faceYaw = (from, to) => Math.atan2(to.x - from.x, to.z - from.z);
  const pointArm = (P, i, target) => { P.root.updateMatrixWorld(true); const sh = P.arms[i].sh, local = P.body.worldToLocal(target.clone()).sub(sh.position), d = local.length(); local.normalize(); sh.rotation.set(Math.atan2(-local.z, -local.y), 0, Math.asin(clamp(local.x, -1, 1))); return d; };
  const lookAt = (P, target, k = 1) => { P.root.updateMatrixWorld(true); const l = P.body.worldToLocal(target.clone()); const hp = P.neck.position; const ry = clamp(Math.atan2(l.x - hp.x, l.z - hp.z), -1.1, 1.1) * k, rx = clamp(-Math.atan2(l.y - hp.y - 0.25, Math.hypot(l.x - hp.x, l.z - hp.z)), -0.6, 0.6) * k; if (Number.isFinite(ry) && Number.isFinite(rx)) { P.neck.rotation.y = ry; P.neck.rotation.x = rx; } };
  const say = (P, t) => talk(P, amp(t));       // the narrator only
  const shoulder = (P, i) => { P.root.updateMatrixWorld(true); return P.arms[i].sh.getWorldPosition(V(0, 0, 0)); };
  const cam = (pos, tgt, fov = 40) => { camera.userData.tgt = tgt.clone(); camSet(pos, tgt, fov); };
  const path = (K, t) => {
    const n = K.length; let i = 0; while (i < n - 2 && t >= K[i + 1][0]) i++;
    const k0 = K[Math.max(0, i - 1)], k1 = K[i], k2 = K[Math.min(n - 1, i + 1)], k3 = K[Math.min(n - 1, i + 2)];
    let u = clamp((t - k1[0]) / (k2[0] - k1[0] || 1)); if (n === 2) u = lerp(u, easeInOut(u), 0.7); else if (i === 0) u = lerp(u, u * u * (2 - u), 0.6); else if (i === n - 2) u = lerp(u, 1 - (1 - u) * (1 - u) * (1 + u), 0.6);
    const cr = (a, b, c, d) => { const u2 = u * u, u3 = u2 * u; return 0.5 * (2 * b + (-a + c) * u + (2 * a - 5 * b + 4 * c - d) * u2 + (-a + 3 * b - 3 * c + d) * u3); };
    const v = j => [0, 1, 2].map(c => cr(k0[j][c], k1[j][c], k2[j][c], k3[j][c]));
    cam(V(...v(1)), V(...v(2)), lerp(k1[3] ?? 40, k2[3] ?? 40, u));
  };
  const pathG = (K, t, floor = -1e9) => { path(K, t); const c = camera.position, tg = camera.userData.tgt;
    if (!tg) return; const gc = Math.max(GH(c.x, c.z), floor), gt = Math.max(GH(tg.x, tg.z), floor); c.y += gc; const T = tg.clone(); T.y += gt; cam(c.clone(), T, camera.fov); };
  const keys = (K, t, f = easeInOut) => { let i = 0; while (i < K.length - 2 && t >= K[i + 1][0]) i++; if (t <= K[0][0]) return K[0].slice(1); if (t >= K[K.length - 1][0]) return K[K.length - 1].slice(1);
    const u = f(clamp((t - K[i][0]) / (K[i + 1][0] - K[i][0]))); return K[i].slice(1).map((v, j) => lerp(v, K[i + 1][j + 1], u)); };
  function bumpT(t, c, w) { return Math.max(0, Math.min(1, (1 - Math.abs(t - c) / w) * 1.6)); }
  const laugh = (P, t, k = 1, ph = 0) => { if (k <= 0) return; P.smile.visible = true; P.open.visible = false; P.smile.scale.set(1 + 0.2 * k, 0.75 + 0.3 * k, 0.6); for (const e of P.eyes) e.scale.y = Math.min(e.scale.y, 1 - 0.55 * k);
    P.body.position.y += 0.012 * k * Math.abs(Math.sin(t * 11 + ph)); brows(P, 0.5 * k, 0); };
  const STRIDE = k => 2 * HIP_H * Math.sin(0.48 * k);
  // walk along a polyline of [x, z] points at a speed (m/s), starting at t0; returns {p, yaw, d, moving}
  const along = (pts, t, t0, speed) => { const d = Math.max(0, (t - t0) * speed); let acc = 0;
    for (let i = 0; i < pts.length - 1; i++) { const a = V(pts[i][0], 0, pts[i][1]), b = V(pts[i + 1][0], 0, pts[i + 1][1]), l = a.distanceTo(b);
      if (d <= acc + l) { const p = a.lerp(b, (d - acc) / l); return { p, yaw: Math.atan2(b.x - pts[i][0], b.z - pts[i][1]), d, moving: true }; } acc += l; }
    const n = pts.length; return { p: V(pts[n - 1][0], 0, pts[n - 1][1]), yaw: Math.atan2(pts[n - 1][0] - pts[n - 2][0], pts[n - 1][1] - pts[n - 2][1]), d: acc, moving: false }; };
  // walker: places P at distance d along a straight line from A in direction yaw, feet planted (phase from distance)
  const walker = (P, A, yaw, d, k = 0.8, sc = 1, lean = 0) => { const f = V(Math.sin(yaw), 0, Math.cos(yaw)), p = A.clone().addScaledVector(f, d); p.y = GH(p.x, p.z);
    place(P, p, yaw, sc); if (d > 0 && k > 0.02) walk(P, (d / (STRIDE(Math.max(k, 0.5)) * sc)) * Math.PI, k); P.body.rotation.x = lean; return p; };
  const hitch = P => { P.root.updateMatrixWorld(true); return P.body.localToWorld(V(0, 0.07, -0.21)); };
  const pullCart = (P, dist) => poseCart(CART, hitch(P), P.root.rotation.y, GH, dist);
  const rope = (m, A, B) => { const D = B.clone().sub(A), l = D.length(); m.visible = true; m.position.copy(A).addScaledVector(D, 0.5); m.scale.set(1, l, 1); m.quaternion.setFromUnitVectors(V(0, 1, 0), D.normalize()); };
  // swimming front crawl: the body lies face down along yaw at the surface; arms windmill, legs flutter, head turns to breathe
  const swim = (P, x, z, yaw, t, ph = 0, rate = 1.1) => { P.root.visible = true; rest(P); resetLegs(P); P.body.position.z = 0; P.body.rotation.set(0, 0, 0); P.root.scale.setScalar(1);
    P.root.rotation.order = 'YXZ'; P.root.rotation.set(Math.PI / 2 - 0.08, yaw, 0); const f = V(Math.sin(yaw), 0, Math.cos(yaw));
    const y = waveH(x, z, t) * 0.6 - 0.18; P.root.position.set(x, y, z).addScaledVector(f, -0.0);
    const a = (t * rate + ph) * Math.PI * 2; P.arms[0].sh.rotation.set(a, 0, -0.08); P.arms[1].sh.rotation.set(a + Math.PI, 0, 0.08);
    P.legs.forEach((l, i) => { l.hip.rotation.x = 0.22 * Math.sin(a * 3 + i * Math.PI); l.knee.rotation.x = 0.15 + 0.1 * Math.sin(a * 3 + i * Math.PI + 0.6); });
    const br = Math.max(0, Math.sin(a / 2)); P.neck.rotation.y = 0.9 * Math.pow(br, 3); P.body.rotation.y = 0.18 * Math.sin(a); return P.root.position; };
  const splashAt = (i, p, t, ph) => { const s = SPLASH[i]; const u = mod(t * 2.2 + ph, 1); s.visible = true; s.position.set(p.x, 0.08 + u * 0.25, p.z); const w = 0.25 + u * 0.45; s.scale.set(w, w * 0.6, 1); s.material.opacity = 0.55 * (1 - u); };
  const cheer = (P, t, ph, k = 1) => { const w = Math.sin(t * 7 + ph); arm(P, 0, -0.2, 0.06 + (2.3 + 0.35 * w) * k); if (ph % 2 > 1) arm(P, 1, -0.2, 0.06 + (2.1 - 0.35 * w) * k); P.body.position.y += 0.02 * Math.abs(Math.sin(t * 6 + ph)) * k; laugh(P, t, 0.7 * k, ph); };
  const holdFlag = (P, i, f) => { P.root.updateMatrixWorld(true); const sh = P.arms[i].sh; const p = sh.localToWorld(V(0, -0.6, 0.05)); f.visible = true; f.position.copy(p); const qq = new THREE.Quaternion(); sh.getWorldQuaternion(qq); f.quaternion.copy(qq); f.rotateX(Math.PI); f.translateY(-0.18); };

  // ================= SHOTS =================
  const hideAll = () => {
    for (const s of [...MIST, ...SPLASH]) s.visible = false; LIGHTS.forEach(l => l.intensity = 0); RAIN.visible = false; SNOW.visible = false;
    for (const o of [CART, TRUCK, BOAT, ...PULKS, ...FLAGS, ...TRACES, PLANE, WIPE]) o.visible = false;
    S.street.userData.glass.emissiveIntensity = 0; S.street.userData.party.visible = false; S.street.userData.lamps.forEach(l => l.userData.lens.material.emissiveIntensity = 0);
    S.street.userData.mum.userData.door.rotation.y = 0; S.sea.userData.beach.visible = true; S.sea.userData.cliffs.visible = false;
    showRoute(0); [SHORT, NORTHR, SOUTHR, SEAR].forEach(g => g.visible = false); Object.values(pinMarks).forEach(m => m.visible = false); S.globe.userData.light({}); S.globe.rotation.set(0, 0, 0);
    PINOUT = {};
  };
  // Karl's young look outside the narrator's street: pulling the cart, with distance d for the wheels
  const NARPOS = V(-0.45, 0, -3.7);

  // the doorstep, 2 November 2026 (shared by the door and hug shots)
  const doorAction = t => {
    useSet('street'); look(L.NOV, { focus: V(-1, 0, -3), size: 14 }); S.street.userData.party.visible = true;
    const K = C.k26, M = C.mum, door = S.street.userData.mum.userData.door, MS = 0.8;
    door.rotation.y = 1.65 * easeInOut(range(t, 51.55, 52.25));
    // mum: out of the hall, onto the step, down to the pavement
    const mz = t < 52.2 ? -6.35 : lerp(-6.35, -4.78, easeInOut(range(t, 52.2, 52.95))), mz2 = t < 53.0 ? mz : lerp(-4.78, -4.25, easeInOut(range(t, 53.0, 53.45)));
    const mzF = mz2, my = GH(MUMDOOR.x, mzF); place(M, V(MUMDOOR.x, my, mzF), 0, MS);
    const mWalk = (t > 52.2 && t < 53.45); if (mWalk) walk(M, ((mzF + 6.35) / (STRIDE(0.6) * MS)) * Math.PI, 0.6);
    blink(M, t, 0.7);
    // Karl: along the pavement from the right, then turning in to the door
    const route = [[2.6, -3.45], [-0.9, -3.45], [-1.4, -3.78]], w = along(route, t, 50.55, 1.25), dTot = 3.5 + Math.hypot(0.5, 0.33);
    const yawK = w.moving ? (w.d < 3.2 ? -Math.PI / 2 : lerp(-Math.PI / 2, -Math.PI, ease(range(w.d, 3.2, dTot)))) : -Math.PI;
    place(K, V(w.p.x, GH(w.p.x, w.p.z), w.p.z), yawK); if (w.moving) walk(K, (w.d / STRIDE(0.8)) * Math.PI, 0.8 * clamp((dTot - w.d) / 0.6));
    blink(K, t, 0.2); lookAt(M, K.head.getWorldPosition(V(0, 0, 0)), 0.8);
    // the hug: Karl's arms over her shoulders, hers round his waist (worked out so that nothing passes through anything)
    const opn = ease(range(t, 53.7, 54.05)), cls = ease(range(t, 54.05, 54.5)), mk = ease(range(t, 54.0, 54.4)), hug = cls;
    if (opn > 0) { K.root.updateMatrixWorld(true);
      for (const i of [0, 1]) { const s = i ? 1 : -1, r0 = K.arms[i].sh.rotation.clone();
        pointArm(K, i, K.root.localToWorld(V(0.95 * s, 1.5, 0.35))); const ro = K.arms[i].sh.rotation.clone();
        const tg = K.root.localToWorld(V(0.3 * s, 1.31, 0.66)); pointArm(K, i, shoulder(K, i).add(tg.clone().sub(shoulder(K, i)).setLength(0.56))); const rh = K.arms[i].sh.rotation.clone();
        const ax = lerp(r0.x, ro.x, opn), ay = lerp(r0.y, ro.y, opn), az = lerp(r0.z, ro.z, opn); K.arms[i].sh.rotation.set(lerp(ax, rh.x, cls), lerp(ay, rh.y, cls), lerp(az, rh.z, cls)); } }
    if (mk > 0) { K.root.updateMatrixWorld(true);
      for (const i of [0, 1]) { const s = i ? -1 : 1; const tg = K.root.localToWorld(V(0.45 * s, 0.92, -0.02)); const r0 = M.arms[i].sh.rotation.clone(); pointArm(M, i, tg); const r1 = M.arms[i].sh.rotation.clone(); M.arms[i].sh.rotation.set(lerp(r0.x, r1.x, mk), lerp(r0.y, r1.y, mk), lerp(r0.z, r1.z, mk)); } }
    if (hug > 0) { // once they're holding each other the laugh settles: the bounce fades and both close their eyes, smiling
      const td = ease(range(t, 54.6, 55.15)); laugh(K, t, 0.8 * hug * (1 - 0.7 * td)); laugh(M, t, 0.9 * hug * (1 - 0.7 * td), 1);
      for (const P of [K, M]) for (const e of P.eyes) e.scale.y = Math.min(e.scale.y, lerp(1, 0.12, td));
      K.neck.rotation.x = 0.12 * hug; M.neck.rotation.x = -0.25 * hug; M.neck.rotation.y = 0; }
    else { lookAt(K, M.head.getWorldPosition(V(0, 0, 0)).add(V(0, 0.2, 0)), 0.6 * range(t, 52.6, 53.2)); laugh(K, t, 0.5 * range(t, 52.4, 53.0)); }
    // the crowd: neighbours and well-wishers along the street, cheering
    const spots = [[-3.3, -3.95, 0.5], [-5.1, -3.75, 0.6], [-3.4, -2.2, 0.8], [-5.1, -1.95, 0.9], [-6.9, -2.3, 1.0], [-5.5, -0.1, 1.1], [-8.4, -3.9, 0.6], [-3.8, -0.5, 0.9], [-7.6, -0.6, 1.0], [-9.2, -2.2, 0.9],
      [5.0, -1.9, -0.9], [3.2, -1.8, -0.8], [4.1, -3.6, -0.7], [5.9, -3.75, -0.5], [7.8, -2.3, -0.9], [6.6, -0.5, -0.9], [4.9, -0.1, -1.0], [8.8, -3.9, -0.6], [3.1, -0.1, -0.9], [6.8, 1.2, -1.0], [9.6, -0.6, -1.0], [-2.1, -0.9, 0.7]];
    const kp = K.root.position;
    spots.forEach(([x, z, yaw], i) => { const P = CROWD[i % CROWD.length]; place(P, G0(x, z), yaw + 0.25 * Math.sin(i)); lookAt(P, kp.clone().add(V(0, 1.4, 0)), 0.7); blink(P, t, i * 0.37);
      const ck = 0.55 + 0.45 * range(t, 53.95, 54.45); cheer(P, t, i * 1.37, ck); if (i % 3 === 0 && i < 30) holdFlag(P, 0, FLAGS[(i / 3) | 0]); });
  };

  const SHOTS = [
    // ---- 1. hook: the narrator outside a front door on a terraced street ----
    ['hook', 0, 5.55, t => {
      useSet('street'); look(L.HULL, { focus: V(0, 0, -4), size: 14 });
      path([[0, [0.35, 1.55, 1.5], [-0.75, 1.92, -3.7], 40], [5.55, [0.15, 1.6, 0.55], [-0.75, 1.88, -3.7], 40]], t);
      place(C.nar, G0(NARPOS.x, NARPOS.z), 0.12); say(C.nar, t); blink(C.nar, t, 0.4); lookAt(C.nar, camera.position, 0.85);
      // 'Imagine': both hands open; 'home': a thumb over his shoulder at the door; '28 years': both hands up
      const op = bumpT(t, 0.55, 0.7), hm = bumpT(t, 1.45, 0.7), yr = bumpT(t, 4.65, 0.8);
      arm(C.nar, 0, -0.35 * op - 0.05 - 0.5 * yr, 0.06 + 0.55 * op + 0.35 * yr);
      arm(C.nar, 1, lerp(-0.35 * op - 0.05 - 0.5 * yr, 0.25, hm), lerp(0.06 + 0.55 * op + 0.35 * yr, 1.0, hm)); C.nar.neck.rotation.y += 0.25 * hm;
    }],
    // ---- 2. the world: no planes, no shortcuts; one route on foot from Punta Arenas to Hull ----
    ['world', 5.55, 12.4, t => {
      useSet('globe');
      const head = clamp((t - 8.95) / 2.45), hk = easeInOut(head);
      // follow the head of the route as it draws: up the Americas, west over the Bering Strait, across Asia to Europe
      // (headLL unwraps the longitude past -180 so the camera keeps turning the same way the route goes)
      const tk = hk; let sl = 0, sb = 0; for (let q = 0; q < 8; q++) { const [a, b] = headLL(clamp(tk - 0.04 + q * 0.01)); sl += a / 8; sb += b / 8; }
      const w = ease(range(tk, 0, 0.12)), lon = lerp(-62, sl, w), lat = lerp(-18, sb - 4, w);
      const d = 15.5 + 3.5 * Math.sin(Math.PI * tk);
      const preLon = lerp(-75, -62, range(t, 5.55, 8.9)), preLat = lerp(-5, -18, range(t, 5.55, 8.9));
      globeCam(t < 8.95 ? preLon : lon, t < 8.95 ? preLat : lat, t < 8.95 ? lerp(19, 15.5, ease(range(t, 5.55, 8.9))) : d, 40);
      // the plane flies off along a great circle, gets crossed out
      const pu = range(t, 5.6, 7.0); if (t < 6.95) { const A = ll(-70.6, -33.4, 1), B = ll(-0.1, 51.5, 1); const pts = slerpLL([-70.6, -33.4], [-0.1, 51.5], 50); const i = Math.min(48, Math.floor(pu * 48)); const p = pts[i].clone().lerp(pts[i + 1], pu * 48 - i).setLength(GR * 1.13), n = pts[i + 1].clone().setLength(GR * 1.13);
        PLANE.visible = true; PLANE.position.copy(p); PLANE.up.copy(p.clone().normalize()); PLANE.lookAt(n); PLANE.scale.setScalar(1.4 * (1 - range(t, 6.6, 6.95))); project('plane', p); }
      reveal(SHORT, range(t, 6.7, 7.05) * (1 - range(t, 7.7, 8.0))); project('short', arcPts([-70.9, -53.15], [-0.34, 53.74], 1.3, 80)[30]);
      showRoute(t < 8.95 ? 0.0001 : hk); pinMarks.pa.visible = true; pinMarks.hull.visible = t > 11.35;
      project('pa', PINS.pa); project('hull', PINS.hull);
    }],
    // ---- 3. Punta Arenas, 1 November 1998: Karl sets off with his cart ----
    ['punta', 12.4, 18.4, t => {
      useSet('pata'); look(L.PATA, { focus: V(3, 0, 0), size: 16 });
      const t0 = 15.1, d = Math.max(0, (t - t0) * 1.15), A = V(4.3, 0, 3.4), P = C.k98;
      const p = walker(P, A, Math.PI, d, 0.8, 1, 0.08 * range(t, t0, t0 + 0.5)); blink(P, t, 0.3);
      if (t < t0) { lookAt(P, V(4.3, 1.4, -30), 0.5); const adj = bumpT(t, 13.9, 0.6); arm(P, 0, -0.45 * adj, 0.25 * adj); arm(P, 1, -0.45 * adj, 0.25 * adj); }
      pullCart(P, d);
      pathG([[12.4, [2.9, 1.45, -2.2], [4.45, 1.6, 3.4], 36], [15.1, [2.8, 1.5, -2.9], [4.4, 1.6, 2.9], 36], [18.4, [2.7, 1.5, -6.4], [4.4, 1.55, -0.4], 36]], t);
    }],
    // ---- 4. no transport: a pickup stops to offer a lift; he waves it on ----
    ['goal', 18.4, 23.85, t => {
      useSet('pata'); look(L.PATA, { focus: V(3, 0, -122), size: 18 });
      const P = C.k98, ts = 21.15, tr = 22.95, sp = 1.15, z0 = -118;
      // walk, stop beside the truck, walk on
      const d = (Math.min(t, ts) - 18.4) * sp + Math.max(0, t - tr) * sp * range(t, tr, tr + 0.4);
      const zK = z0 - d; const p = walker(P, V(4.3, 0, z0), Math.PI, d, 0.8 * (t < ts || t > tr ? 1 : 0)); if (t >= ts && t <= tr) { place(P, p, Math.PI); }
      pullCart(P, d); blink(P, t, 0.8);
      // the truck: from behind at speed, braking to a stop alongside, then off again
      // (the passenger window stops right beside him; the seat is 1.85 x 1.35 m ahead of the rear axle)
      const zKs = z0 - (ts - 18.4) * sp, zStop = zKs + 1.85 * 1.35 - 0.2, vt = 13, Tb = 1.5, tS = 21.3; let zt;
      if (t < tS) { const u = tS - t; zt = u <= Tb ? zStop + 0.5 * (vt / Tb) * u * u : zStop + 0.5 * vt * Tb + vt * (u - Tb); } else if (t < 22.75) zt = zStop; else { const u = t - 22.75; zt = zStop - 2.4 * u * u; }
      TRUCK.visible = true; TRUCK.position.set(1.9, GH(1.9, zt), zt); TRUCK.rotation.set(0, Math.PI, 0); TRUCK.userData.wheels.forEach(w => w.rotation.x = -zt / 0.54);
      const DR = C.driver; TRUCK.updateMatrixWorld(true); const seat = TRUCK.localToWorld(TRUCK.userData.seat.clone()); place(DR, seat.clone().add(V(0, -0.58, 0)), Math.PI); sit(DR, 0.46);
      const lean = ease(range(t, 21.35, 21.65)) * (1 - ease(range(t, 22.5, 22.8))); DR.body.rotation.z = 0.22 * lean; DR.root.position.x += 0.1 * lean; lookAt(DR, P.head.getWorldPosition(V(0, 0, 0)), 0.9 * lean + 0.1);
      arm(DR, 1, -1.0, 0.1); arm(DR, 0, -1.0 - 0.3 * lean, 0.1 + 0.45 * lean); blink(DR, t, 1.2);
      // Karl: turns to the cab, shakes his head, waves it on
      if (t >= ts - 0.1) { const tn = ease(range(t, ts, ts + 0.35)) * (1 - ease(range(t, tr - 0.2, tr + 0.2))); P.body.rotation.y = 0.25 * tn; lookAt(P, DR.head.getWorldPosition(V(0, 0, 0)), 0.95 * tn);
        const sh = range(t, 21.55, 22.15); if (sh > 0 && sh < 1) P.neck.rotation.y += 0.28 * Math.sin(sh * Math.PI * 4);
        const wv = bumpT(t, 22.45, 0.45); arm(P, 1, -1.0 * wv, 0.06 + 0.25 * wv); laugh(P, t, 0.4 * tn); }
      pathG([[18.4, [8.6, 1.5, -125.2], [4.6, 1.35, -119.0], 38], [21.2, [9.5, 1.55, -122.3], [3.4, 1.45, -121.3], 36], [23.85, [9.4, 1.55, -123.2], [3.0, 1.4, -122.0], 36]], t);
    }],
    // ---- 5. almost impossible: wind and rain on a long climb ----
    ['storm', 23.85, 27.45, t => {
      useSet('pata'); look(L.STORM, { focus: V(3, 0, -470), size: 14 });
      const P = C.k98, d = (t - 23.85) * 0.75, z0 = -462; const p = walker(P, V(4.1, 0, z0), Math.PI, d, 0.62, 1, 0.26); pullCart(P, d); blink(P, t, 1.1);
      P.neck.rotation.x = 0.25; P.neck.rotation.y = -0.12; arm(P, 0, P.arms[0].sh.rotation.x * 0.6 + 0.15, 0.12); arm(P, 1, P.arms[1].sh.rotation.x * 0.6 + 0.15, 0.12);
      rain(t, 1, V(3.5, 0, 1.5));
      // lightning on 'impossible'
      const fl = Math.max(0, 1 - Math.abs(t - 26.15) / 0.1) + 0.5 * Math.max(0, 1 - Math.abs(t - 26.38) / 0.07); LIGHTS[0].position.set(-30, 60, z0 - 80); LIGHTS[0].distance = 0; LIGHTS[0].decay = 0; LIGHTS[0].color.set('#dfe6ff'); LIGHTS[0].intensity = 6 * fl;
      pathG([[23.85, [2.0, 1.0, z0 - 5.0], [4.1, 1.45, z0 - 0.3], 38], [27.45, [1.6, 1.1, z0 - 7.6], [4.1, 1.5, z0 - 2.7], 36]], t);
    }],
    // ---- 6. dangerous jungles: the Darien Gap ----
    ['jungle', 27.45, 29.0, t => {
      useSet('jungle'); look(L.JUNGLE, { focus: V(0, 0, -6), size: 14 });
      const P = k98b, d = (t - 27.45) * 1.0, z = 2 - d, x = trailX(z); place(P, G0(x, z), Math.atan2(trailX(z - 0.5) - trailX(z + 0.5), -1)); walk(P, (d / STRIDE(0.75)) * Math.PI, 0.75); blink(P, t, 0.5);
      P.neck.rotation.y = 0.3 * Math.sin(t * 1.3); P.neck.rotation.x = 0.1; mist(t, V(x, GH(x, z), z - 6), 0.04, '#d8e8c8', 24, 0.3);
      path([[27.45, [trailX(-3.2) + 0.9, 1.0, -3.2], [x, 1.05, 2.0 - 0.0], 40], [29.0, [trailX(-4.6) + 0.7, 0.95, -4.6], [trailX(0.4), 1.05, 0.4], 40]], t);
    }],
    // ---- 7. endless deserts: Mexico ----
    ['desert', 29.0, 30.55, t => {
      useSet('desert'); look(L.DESERT, { focus: V(0, 0, 4), size: 16 });
      const P = C.k98, d = (t - 29.0) * 1.15; const p = walker(P, V(-1.0, 0, 4.3), Math.PI / 2, d, 0.8); pullCart(P, d); blink(P, t, 0.2);
      pathG([[29.0, [3.2, 1.35, 9.0], [-0.6, 1.3, 3.8], 38], [30.55, [4.4, 1.4, 8.8], [0.8, 1.3, 3.9], 38]], t);
    }],
    // ---- 8. the frozen Bering Strait, March 2006 ----
    ['bering', 30.55, 34.3, t => {
      useSet('ice'); look(L.ICE, { focus: V(0, 0, 0), size: 16 });
      const d = (t - 30.55) * 0.9, A = C.k06, B = C.ice2;
      const pa = walker(A, V(2.0, 0, 0.0), -Math.PI / 2, d, 0.62, 1, 0.22), pb = walker(B, V(4.2, 0, 1.25), -Math.PI / 2, d, 0.62, 1, 0.22);
      [A, B].forEach((P, i) => { blink(P, t, i); P.neck.rotation.x = 0.15; arm(P, 0, P.arms[0].sh.rotation.x * 0.7, 0.14); arm(P, 1, P.arms[1].sh.rotation.x * 0.7, 0.14);
        const pk = PULKS[i], h = hitch(P), f = V(-1, 0, 0), sp = h.clone().addScaledVector(f, -2.1); sp.y = GH(sp.x, sp.z); pk.visible = true; pk.position.copy(sp); pk.rotation.set(0, -Math.PI / 2, 0);
        pk.updateMatrixWorld(true); const fr = pk.localToWorld(pk.userData.front.clone());
        P.root.updateMatrixWorld(true); for (const s of [-1, 1]) rope(TRACES[i * 2 + (s > 0 ? 1 : 0)], P.body.localToWorld(V(0.12 * s, 0.07, -0.17)), fr.clone().add(V(0, 0, 0.2 * s))); });
      snow(t, 1, 5.5, 10, 0.045);
      pathG([[30.55, [-5.5, 1.55, 2.4], [2.5, 0.95, 0.4], 38], [34.3, [-6.6, 1.6, 2.2], [-0.5, 0.95, 0.4], 38]], t);
    }],
    // ---- 9. land routes blocked: Russia and Iran closed; the way across the Caspian ----
    ['blocked', 34.3, 36.4, t => {
      useSet('globe'); globeCam(lerp(48, 51, range(t, 34.3, 36.4)), lerp(36, 39, range(t, 34.3, 36.4)), lerp(13.8, 12.8, ease(range(t, 34.3, 36.4))), 40, V(0.6, 0.9, 0.5));
      showRoute(wayFrac[30]); reveal(NORTHR, range(t, 34.4, 34.95)); reveal(SOUTHR, range(t, 34.55, 35.15)); reveal(SEAR, range(t, 35.75, 36.3));
      for (const k of ['ru', 'ir', 'kz', 'az']) project(k, PINS[k]);
    }],
    // ---- 10. something unbelievable: on the Kazakh shore he pulls his goggles down and wades in ----
    ['shore', 36.4, 38.65, t => {
      useSet('sea'); look(L.CASPIAN, { focus: V(0, 0, 20), size: 14 }); S.sea.userData.update(t, 0, 16, 0.6);
      const P = C.k24, Q = C.swim2, tw = 37.55;
      [[P, 0.0, 0], [Q, 1.1, 0.35]].forEach(([X, x, ph]) => { const d = Math.max(0, (t - tw - ph * 0.3) * 0.8), z = 21.6 - d; place(X, V(x, Math.max(GH(x, z), -0.5), z), Math.PI); if (d > 0) walk(X, (d / STRIDE(0.7)) * Math.PI, 0.7); blink(X, t, x);
        const gk = X === P ? ease(range(t, 37.0, 37.35)) : 1; X.gog.position.y = lerp(X.gogY.up, X.gogY.down, gk);
        if (X === P) { const up = ease(range(t, 36.75, 37.0)) * (1 - ease(range(t, 37.4, 37.7))); if (up > 0) for (const i of [0, 1]) { X.root.updateMatrixWorld(true); const tg = X.head.localToWorld(V((i ? 1 : -1) * 0.24, lerp(X.gogY.up, X.gogY.down, gk), 0.4)); const r0 = X.arms[i].sh.rotation.clone(); pointArm(X, i, tg); const r1 = X.arms[i].sh.rotation.clone(); X.arms[i].sh.rotation.set(lerp(r0.x, r1.x, up), 0, lerp(r0.z, r1.z, up)); } } });
      BOAT.visible = true; BOAT.position.set(-3, waveH(-3, -12, t) * 0.4, -12); BOAT.rotation.set(0.01 * Math.sin(t), 0.9, 0.015 * Math.sin(t * 1.3));
      pathG([[36.4, [3.6, 1.4, 15.6], [0.8, 1.1, 21.3], 38], [38.65, [3.2, 1.55, 14.4], [0.6, 0.9, 20.4], 38]], t, 0);
    }],
    // ---- 11. 31 days swimming the Caspian Sea, 2024 ----
    ['caspian', 38.65, 43.25, t => {
      useSet('sea'); look(L.CASPIAN, { focus: V(0, 0, -6), size: 16 }); S.sea.userData.beach.visible = false;
      const zz = -(t - 38.65) * 0.7; S.sea.userData.update(t, 0, zz - 6);
      const pa = swim(C.k24, 0, zz, Math.PI, t, 0), pb = swim(C.swim2, 1.6, zz + 0.9, Math.PI, t, 0.4);
      splashAt(0, pa.clone().add(V(-0.4, 0, -1.2)), t, 0); splashAt(1, pa.clone().add(V(0.4, 0, -1.2)), t, 0.5); splashAt(2, pb.clone().add(V(-0.4, 0, -1.2)), t, 0.2); splashAt(3, pb.clone().add(V(0.4, 0, -1.2)), t, 0.7);
      BOAT.visible = true; BOAT.position.set(-13, waveH(-13, zz - 20, t) * 0.4, zz - 20); BOAT.rotation.set(0.01 * Math.sin(t), Math.PI, 0.015 * Math.sin(t * 1.3));
      path([[38.65, [4.6, 2.2, 3.8], [0.8, 0.3, -1.0], 38], [40.8, [5.0, 2.5, 4.2], [0.8, 0.2, -1.2], 38], [43.25, [7.0, 11.0, 8.0], [-0.5, -0.4, -2.5], 42]].map(k => [k[0], [k[1][0], k[1][1], k[1][2] + zz], [k[2][0], k[2][1], k[2][2] + zz], k[3]]), t);
    }],
    // ---- 12. nearly three decades: he ages as he walks (each wipe of a foreground post moves him on in years) ----
    ['decades', 43.25, 47.85, t => {
      const W = [44.05, 44.85, 45.65, 46.45], seg = W.filter(w => t >= w).length;
      const U = [ // [set, light, Karl, start point, yaw, camera side offset, wipe colour]
        ['pata', L.PATA, k98c, V(4.3, 0, -200), Math.PI, V(3.4, 1.15, 0), '#6a5a44'],
        ['ice', L.ICE, C.k06w, V(-4, 0, 0.2), Math.PI / 2, V(0, 1.15, 3.4), '#d6e4ee'],
        ['desert', L.DESERT, C.k13, V(-4, 0, 4.3), Math.PI / 2, V(0, 1.15, 3.4), '#4a7a3a'],
        ['pata', L.GREY, C.k19, V(4.3, 0, -60), Math.PI, V(3.4, 1.15, 0), '#5a5044'],
        ['france', L.FRANCE, C.k26, V(CLIFF_X - 3.4, 0, 0.95), Math.PI / 2, V(0, 1.15, 3.4), '#5a5044'],
      ][seg];
      const [sname, Lp, P, A, yaw] = U; useSet(sname); look(Lp, { focus: A, size: 14 });
      const t0 = [43.25, ...W][seg], spd = 1.2, d = seg < 4 ? (t - t0 + 0.4) * spd : (Math.min(t, 47.25) - t0 + 0.4) * spd;
      const stopping = seg === 4 ? range(t, 46.95, 47.25) : 0;
      const p = walker(P, A, yaw, d, 0.8 * (1 - stopping)); blink(P, t, seg); if (P === k98c) pullCart(P, d);
      const f = V(Math.sin(yaw), 0, Math.cos(yaw)), side = U[5];
      const sd = V(side.x, 0, side.z).normalize(), orbit = (a, r, h) => p.clone().add(V(0, h, 0)).addScaledVector(f, Math.cos(a) * r).addScaledVector(sd, Math.sin(a) * r);
      const a0 = 62 * Math.PI / 180, tg0 = p.clone().add(V(0, 1.3, 0)).addScaledVector(f, 0.1);
      if (seg < 4) cam(orbit(a0, 5.0, 1.45), tg0, 38);
      else { const u = easeInOut(range(t, 46.9, 47.85)); const a1 = Math.atan2(-0.3, -3.6) + 2 * Math.PI;
        cam(orbit(lerp(a0, a1, u), 5.0, lerp(1.45, 2.4, u)), p.clone().add(V(0, lerp(1.3, 1.25, u), 0)), lerp(38, 40, u)); if (u > 0.3) lookAt(P, p.clone().add(V(20, 0.6, 0)), 0.6 * range(t, 47.1, 47.6)); }
      // the wipe: a foreground post slides across the lens; it covers the frame at the cut
      const wi = W.findIndex(w => Math.abs(t - w) < 0.18); if (wi >= 0) { const u = (t - W[wi]) / 0.18; WIPE.visible = true; WIPE.material.color.set(t < W[wi] ? U[6] : U[6]);
        const camR = V(1, 0, 0).applyQuaternion(camera.quaternion), camF = V(0, 0, -1).applyQuaternion(camera.quaternion); WIPE.position.copy(camera.position).addScaledVector(camF, 0.5).addScaledVector(camR, -u * 0.42); WIPE.quaternion.copy(camera.quaternion); }
    }],
    // ---- 13. one final challenge: swimming the English Channel towards the white cliffs ----
    ['channel', 47.85, 50.55, t => {
      useSet('sea'); look(L.CHANNEL, { focus: V(0, 0, -4), size: 16 }); S.sea.userData.beach.visible = false; S.sea.userData.cliffs.visible = true;
      const zz = -(t - 47.85) * 0.7; S.sea.userData.update(t, 0, zz - 6, 1.2);
      const pa = swim(C.k26s, 0, zz, Math.PI, t, 0.2); splashAt(0, pa.clone().add(V(-0.4, 0, -1.2)), t, 0); splashAt(1, pa.clone().add(V(0.4, 0, -1.2)), t, 0.5);
      BOAT.visible = true; BOAT.position.set(-4.5, waveH(-4.5, zz - 30, t) * 0.5, zz - 30); BOAT.rotation.set(0.012 * Math.sin(t), Math.PI, 0.02 * Math.sin(t * 1.3));
      path([[47.85, [0.9, 1.1, 6.0], [0.0, 0.2, -0.5], 38], [50.55, [0.85, 1.15, 6.0 - 1.9], [0.0, 0.2, -0.5 - 1.9], 38]], t);
    }],
    // ---- 14. Hull, 2 November 2026: his mother at her front door ----
    ['door', 50.55, 54.15, t => {
      doorAction(t);
      path([[50.55, [1.5, 2.5, 4.4], [-1.0, 1.05, -4.2], 44], [52.9, [2.4, 1.75, -1.6], [-1.0, 1.2, -4.05], 39], [54.15, [2.5, 1.65, -2.7], [-1.3, 1.2, -4.05], 37]], t);
    }],
    // ---- 14b. the hug, seen from inside her hall through the open front door: his face over her head ----
    ['hug', 54.15, 56.0, t => {
      doorAction(t);
      path([[54.15, [-1.4, 1.62, -7.95], [-1.4, 1.45, -3.85], 40], [56.3, [-1.4, 1.66, -7.15], [-1.4, 1.48, -3.85], 35.5]], t);   // a slow push-in that's still moving at the cut
    }],
    // ---- 15. 31,000 miles, four continents, 28 years ----
    ['stats', 56.0, 64.7, t => {
      useSet('globe'); const u = range(t, 56.0, 64.7);
      globeCam(lerp(-95, 40, easeInOut(u)), lerp(18, 40, easeInOut(u)), lerp(19.5, 17.0, ease(u)), 40);
      showRoute(1); pinMarks.pa.visible = pinMarks.hull.visible = true;
      const lit = { 2: ease(range(t, 59.05, 59.35)), 3: ease(range(t, 59.3, 59.6)), 4: ease(range(t, 59.55, 59.85)), 5: ease(range(t, 59.8, 60.1)) }; const fade = 1 - 0.5 * range(t, 61.0, 62.5); for (const k in lit) lit[k] *= fade; S.globe.userData.light(lit);
      for (const k of ['sa', 'na', 'as', 'eu', 'pa', 'hull']) project(k, PINS[k]);
    }],
    // ---- 16. home: the narrator on the street at dusk; the camera rises over the rooftops ----
    ['end', 64.7, 71.0, t => {
      useSet('street'); look(L.DUSK, { focus: V(0, 0, -3), size: 16 }); S.street.userData.party.visible = true;
      S.street.userData.glass.emissiveIntensity = 1.1; S.street.userData.lamps.forEach(l => l.userData.lens.material.emissiveIntensity = 2.2);
      LIGHTS.forEach((l, i) => { const lp = S.street.userData.lamps[[4, 5, 6, 7][i]]; if (!lp) return; lp.updateMatrixWorld(true); l.position.copy(lp.userData.lens.getWorldPosition(V(0, 0, 0))).add(V(0, -0.3, 0)); l.color.set('#ffc890'); l.distance = 14; l.decay = 1.4; l.intensity = 9; });
      // the camera first, so the narrator looks at where it is this frame (not where it was on the last frame rendered)
      path([[64.7, [1.0, 1.6, 2.7], [0.2, 1.75, -3.35], 40], [67.3, [1.1, 1.65, 3.4], [0.1, 1.8, -3.5], 40], [71.0, [1.5, 8.6, 3.4], [-0.4, 3.2, -6.0], 46]], t);
      place(C.nar, G0(0.35, -3.35), -0.05); say(C.nar, t); blink(C.nar, t, 0.6); lookAt(C.nar, camera.position, 0.8 * (1 - range(t, 67.4, 68.2)));
      const g = bumpT(t, 66.9, 0.7); arm(C.nar, 1, -0.3 * g - 0.05, 0.06 + 0.9 * g); C.nar.neck.rotation.y += 0.45 * g;
    }],
  ];

  const applyShot = (sh, t) => {
    CAST.forEach(P => { P.root.visible = false; P.root.scale.setScalar(1); });
    hideAll();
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
    updateOverlay(t, PINOUT);
  };
  window.DBG = { S, C, CROWD, camera, SHOTS, CART, TRUCK, BOAT, k98b, k98c, PULKS, FLAGS };
  window.overlayEvents = overlayEvents;
  window.DURATION = DURATION;
  window.renderFrame(0);
  window.ready = true;
}
init().catch(e => { console.error(e); window.initError = String(e && e.stack || e); });
