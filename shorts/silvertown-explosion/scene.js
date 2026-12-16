// "The Silvertown Explosion" (Friday 19 January 1917, 6:52 pm), a vertical low-poly documentary Short.
// Every frame is a pure function of time. Only the narrator's mouth follows the narration; nobody else opens their mouth.
import { THREE, clamp, lerp, range, ease, easeOut, easeInOut, rng, V, mat, mesh, box, cyl, at, createRenderer } from './engine.js';
import { rest, arm, talk, blink, brows, walk, run, resetLegs, groundSnap, kneel, sit, crouch, neutral, frown, HIP_H } from './blocky.js';
import { make } from './cast.js';
import { buildSets, S, H, MELT, GASHOLDER, POTS, MAPPINS, makeBarrel, makeCrate, makeStretcher, makeEngine } from './sets.js';
import { initOverlay, updateOverlay, setCaptions, overlayEvents } from './overlay.js';

const FPS = 30, DURATION = 47.0, DISSOLVE = 0.3;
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
    NIGHT: { top: '#04060c', mid: '#141a28', bottom: '#0c0c10', fog: ['#121620', 40, 520], hemiC: ['#4a5878', '#18120c', 0.42], keyC: ['#9ab0d8', 0.28], dir: V(-0.3, 0.8, 0.45), exposure: 1.35, stars: 0.1 },
    GLOW: { top: '#0c0810', mid: '#6a2e14', bottom: '#2a140a', fog: ['#3a1e12', 30, 480], hemiC: ['#ff9a5a', '#24120a', 0.7], keyC: ['#ff9440', 1.5], dir: V(0.25, 0.45, -0.9), exposure: 1.2, glowC: '#ff7a2a' },
    DAY: { top: '#7c8ea2', mid: '#d2d0c8', bottom: '#8a8478', fog: ['#c4c0b6', 120, 1000], hemiC: ['#e8e6e4', '#5a5248', 1.1], keyC: ['#fff0dc', 1.45], dir: V(-0.45, 0.55, 0.55), exposure: 1.0 },
    AFTER: { top: '#5e6266', mid: '#b4aa9a', bottom: '#5a544c', fog: ['#a49a8a', 40, 560], hemiC: ['#d8d2c8', '#4a443a', 1.05], keyC: ['#f2e2c8', 0.85], dir: V(0.55, 0.45, 0.35), exposure: 1.02 },
    INDAY: { top: '#000', mid: '#000', bottom: '#000', hemiC: ['#f0e6d6', '#3a2e24', 0.95], keyC: ['#f4f0e8', 0.9], dir: V(0.2, 0.7, -0.6), exposure: 1.05, far: 200 },
    INNIGHT: { top: '#000', mid: '#000', bottom: '#000', hemiC: ['#c8a880', '#1a120c', 0.32], keyC: ['#ffd8a0', 0.0], dir: V(0.2, 0.9, 0.2), exposure: 1.2, far: 200 },
    MAP: { top: '#2a2018', mid: '#3a2c20', bottom: '#2a2018', hemiC: ['#fff2e0', '#6a5a48', 1.15], keyC: ['#fff0d8', 1.3], dir: V(-0.4, 0.8, 0.3), exposure: 1.0, ao: false, near: 0.05, far: 400 },
  };
  const look = (Lp, o) => env({ ...Lp, ...o });

  // ================= WORLD =================
  buildSets(scene);
  let GH = H.sil;
  const useSet = name => { for (const k in S) S[k].visible = k === name; GH = H[name] || (() => 0); };
  const G0 = (x, z) => V(x, GH(x, z), z);
  const softTex = (hard = 0) => { const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d'); const gr = g.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(hard, 'rgba(255,255,255,0.9)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c); };
  const puffTex = (() => { const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d'); const r = rng(5);
    for (let i = 0; i < 9; i++) { const x = 64 + (r() - 0.5) * 50, y = 64 + (r() - 0.5) * 50, rr = 24 + r() * 26; const gr = g.createRadialGradient(x, y, 0, x, y, rr); gr.addColorStop(0, 'rgba(255,255,255,0.75)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, 128, 128); }
    return new THREE.CanvasTexture(c); })();
  const soft = softTex(0.05);
  const fbTex = (() => { const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d'); const r = rng(9);
    for (let i = 0; i < 7; i++) { const x = 64 + (r() - 0.5) * 40, y = 64 + (r() - 0.5) * 40, rr = 22 + r() * 20; const gr = g.createRadialGradient(x, y, 0, x, y, rr); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.72, 'rgba(255,255,255,0.9)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, 128, 128); }
    return new THREE.CanvasTexture(c); })();
  // sprite pools: additive (fire, flashes, sparks) and normal (smoke, dust, steam, water)
  const pool = (n, add, fog = !add) => Array.from({ length: n }, () => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: add ? soft : puffTex, transparent: true, depthWrite: false, fog }));
    if (add) s.material.blending = THREE.AdditiveBlending; s.userData.noAO = true; s.visible = false; scene.add(s); return s; });
  const ADD = pool(160, true), NRM = pool(260, false), FB = pool(70, false, false); FB.forEach(s => { s.material.map = fbTex; s.material.toneMapped = false; }); let ai = 0, ni = 0, fi = 0;
  const spr = (add, p, w, h, col, op, rot = 0) => { const s = add === 2 ? FB[fi++] : add ? ADD[ai++] : NRM[ni++]; if (!s) return; s.visible = true; s.position.copy(p); s.scale.set(w, h, 1); s.material.color.set(col); s.material.opacity = op; s.material.rotation = rot; };
  // debris: instanced chunks with seeded ballistic paths
  const DEB_N = 420, DEB = new THREE.InstancedMesh(new THREE.DodecahedronGeometry(0.5, 0), mat('#4a3a2e', { rough: 0.95 }), DEB_N); DEB.castShadow = true; DEB.frustumCulled = false; scene.add(DEB);
  const SHARD_N = 160, SHARD = new THREE.InstancedMesh(new THREE.PlaneGeometry(0.06, 0.1), new THREE.MeshStandardMaterial({ color: '#cfe0f0', roughness: 0.05, metalness: 0.5, transparent: true, opacity: 0.85, side: THREE.DoubleSide }), SHARD_N); SHARD.frustumCulled = false; SHARD.userData.noAO = true; scene.add(SHARD);
  let di = 0, shi = 0; const dob = new THREE.Object3D();
  const debAdd = (IM, i, p, rot, s) => { dob.position.copy(p); dob.rotation.set(rot.x, rot.y, rot.z); dob.scale.setScalar(s); dob.updateMatrix(); IM.setMatrixAt(i, dob.matrix); };
  // a burst of debris from O at time t0: n pieces, speed range, up bias, size; lands on ground y = floor
  const debris = (O, t, t0, n, seed, { vmin = 8, vmax = 30, up = 0.6, size = 0.5, dir = null, spread = 1, floor = 0, g = 9.8 } = {}) => { const tau = t - t0; if (tau < 0) return;
    for (let k = 0; k < n && di < DEB_N; k++) { const a = hsh(k, seed) * Math.PI * 2, e = Math.asin(clamp(up + (1 - up) * hsh(k, seed + 1) * spread, -1, 1)), sp = lerp(vmin, vmax, hsh(k, seed + 2));
      let v = V(Math.cos(a) * Math.cos(e), Math.sin(e), Math.sin(a) * Math.cos(e)); if (dir) v = v.multiplyScalar(spread).add(dir).normalize(); v.multiplyScalar(sp);
      const tl = (v.y + Math.sqrt(v.y * v.y + 2 * g * Math.max(0, O.y - floor))) / g, tt = Math.min(tau, tl);   // time of landing
      const p = O.clone().addScaledVector(v, tt); p.y = Math.max(floor, O.y + v.y * tt - 0.5 * g * tt * tt);
      const sp2 = hsh(k, seed + 3) * 8; debAdd(DEB, di++, p, V(sp2 * tt, sp2 * 0.7 * tt + k, 0.3 * k), size * (0.4 + hsh(k, seed + 4))); } };
  const shards = (O, t, t0, n, seed, dir, { sp = 6, g = 9.8, floor = 0 } = {}) => { const tau = t - t0; if (tau < 0) return;
    for (let k = 0; k < n && shi < SHARD_N; k++) { const v = dir.clone().add(V((hsh(k, seed) - 0.5) * 1.4, (hsh(k, seed + 1) - 0.3) * 1.0, (hsh(k, seed + 2) - 0.5) * 1.4)).normalize().multiplyScalar(sp * (0.5 + hsh(k, seed + 3)));
      const o = O.clone().add(V((hsh(k, seed + 5) - 0.5) * 1.4, (hsh(k, seed + 6) - 0.5) * 0.9, 0)); const tl = (v.y + Math.sqrt(v.y * v.y + 2 * g * Math.max(0, o.y - floor))) / g, tt = Math.min(tau, tl);
      const p = o.addScaledVector(v, tt); p.y = Math.max(floor + 0.01, p.y - 0.5 * g * tt * tt); debAdd(SHARD, shi++, p, V(tt * 9 + k, tt * 7, k), 0.6 + hsh(k, seed + 4)); } };
  // the fireball and the mushroom cloud as faceted low-poly puffs: unlit hot lumps (instance colour) and lit, sooty smoke balls
  const icoShaded = () => { const g = new THREE.IcosahedronGeometry(1, 1).toNonIndexed(), pos = g.attributes.position, n = pos.count, col = new Float32Array(n * 3);
    for (let f = 0; f < n; f += 3) { const cy = (pos.getY(f) + pos.getY(f + 1) + pos.getY(f + 2)) / 3, v = (0.55 + 0.45 * (cy * 0.5 + 0.5)) * (0.85 + 0.15 * hsh(f, 3)); for (let j = 0; j < 3; j++) col.set([v, v, v], (f + j) * 3); }
    g.setAttribute('color', new THREE.BufferAttribute(col, 3)); return g; };
  const FBI = new THREE.InstancedMesh(icoShaded(), new THREE.MeshBasicMaterial({ vertexColors: true, toneMapped: false, fog: false }), 120); FBI.frustumCulled = false; FBI.userData.noAO = true; FBI.setColorAt(0, new THREE.Color('#fff')); scene.add(FBI);
  const SMK = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1, 1), new THREE.MeshStandardMaterial({ roughness: 1, flatShading: true }), 300); SMK.frustumCulled = false; SMK.setColorAt(0, new THREE.Color('#fff')); scene.add(SMK);
  let fbi = 0, smi = 0; const tmpC = new THREE.Color();
  const lump = (IM, i, p, r, col, rot) => { dob.position.copy(p); dob.rotation.set(rot, rot * 0.7, rot * 0.3); dob.scale.setScalar(Math.max(1e-4, r)); dob.updateMatrix(); IM.setMatrixAt(i, dob.matrix); IM.setColorAt(i, tmpC.set(col)); };
  const fbLump = (p, r, col, rot) => { if (fbi < 120) lump(FBI, fbi++, p, r, col, rot); };
  const smLump = (p, r, col, rot) => { if (smi < 300) lump(SMK, smi++, p, r, col, rot); };
  // a tall column of low-poly smoke lumps rising from P (radius r0 -> r1 over height h), drifting with the wind
  const smokeCol = (P, t, n, h, r0, r1, col, seed, wind = V(0.5, 0, 0.2), rate = 0.05) => { for (let i = 0; i < n; i++) { const u = mod(t * rate * (0.9 + 0.2 * hsh(i, seed)) + i / n, 1);
    const p = P.clone().add(V((hsh(i, seed + 1) - 0.5) * lerp(r0, r1, u) * 1.3, u * h, (hsh(i, seed + 2) - 0.5) * lerp(r0, r1, u) * 1.3)).addScaledVector(wind, u * u * h);
    smLump(p, lerp(r0, r1, u) * (0.5 + 0.3 * hsh(i, seed + 3)) * Math.min(1, u * 8) * (1 - ease(clamp((u - 0.86) / 0.14))), col, hsh(i, seed + 4) * 6 + t * 0.05); } };
  // flames: flickering additive puffs rising from a base (w wide, h tall)
  const flames = (P, w, h, t, n, seed, k = 1) => { if (k <= 0) return; for (let i = 0; i < n; i++) { const u = mod(t * (1.6 + hsh(i, seed) * 0.8) + hsh(i, seed + 1), 1);
    const p = P.clone().add(V((hsh(i, seed + 2) - 0.5) * w * (1 - u * 0.6) + Math.sin(t * 7 + i) * 0.05 * w, u * h * k, (hsh(i, seed + 3) - 0.5) * w * (1 - u * 0.6)));
    const sz = w * (0.55 + 0.4 * hsh(i, seed + 4)) * (1 - u * 0.65) * (0.6 + 0.4 * k); const c = u < 0.3 ? '#ffe0a0' : u < 0.65 ? '#ff9a3a' : '#d8501a';
    spr(true, p, sz, sz * 1.35, c, 0.62 * Math.sin(Math.PI * Math.min(1, u * 1.15)) * k); } };
  // a smoke column: puffs rising from P to height h, spreading, drifting with the wind
  const smoke = (P, t, n, h, spread, col, op, seed, wind = V(1, 0, 0.3), rate = 0.12) => { for (let i = 0; i < n; i++) { const u = mod(t * rate * (0.8 + 0.4 * hsh(i, seed)) + hsh(i, seed + 1), 1);
    const p = P.clone().add(V((hsh(i, seed + 2) - 0.5) * spread * (0.4 + u), u * h, (hsh(i, seed + 3) - 0.5) * spread * (0.4 + u))).addScaledVector(wind, u * u * h * 0.4);
    const sz = spread * (0.5 + 1.4 * u) * (0.7 + 0.5 * hsh(i, seed + 4)); spr(false, p, sz, sz, col, op * Math.min(1, u * 6) * (1 - u * u), hsh(i, seed + 5) * 6 + t * 0.1); } };
  // the explosion: a white core, a fireball that rolls up into a mushroom of smoke, debris
  const boom = (O, t, t0, R, seed, { smokeC = '#3a2a22', lit = '#6a3020', debN = 160, debV = 40, debS = 0.9 } = {}) => { const tau = t - t0; if (tau < 0) return 0;
    // a short white-hot core and a soft glow around it (additive, kept small so it does not wash out)
    const core = easeOut(Math.min(1, tau / 0.1)) * R * 1.5; spr(true, O.clone().add(V(0, R * 0.25, 0)), core, core, '#fff0d0', 0.9 * Math.max(0, 1 - tau / 0.45));
    for (let i = 0; i < 5; i++) { const g = R * (2.2 + i * 0.7) * Math.min(1, 0.3 + tau * 2); spr(true, O.clone().add(V(0, R * (0.4 + tau * 0.25), 0)), g, g, '#ff8a3a', 0.22 * Math.exp(-tau * 0.9)); }
    // the fireball: billowing lumps, hot at the heart and darker at the rim, cooling from yellow through orange to sooty red as they rise
    const ramp = ['#ffeaa0', '#ffb43a', '#ff761c', '#d4421a', '#7a2812', '#341810', '#22140f'], rc = k => { const x = clamp(k) * (ramp.length - 1), j = Math.min(ramp.length - 2, Math.floor(x)); return new THREE.Color(ramp[j]).lerp(new THREE.Color(ramp[j + 1]), x - j); };
    for (let i = 0; i < 40; i++) { const a = hsh(i, seed) * Math.PI * 2, e = (hsh(i, seed + 1) - 0.1) * 1.4, fr = 0.2 + 0.8 * hsh(i, seed + 2), rr = R * (1 - Math.exp(-tau * 5)) * fr;
      const rise = tau * R * (0.25 + 0.2 * hsh(i, seed + 5)) * (1 - Math.exp(-tau * 0.8));
      const p = O.clone().add(V(Math.cos(a) * Math.cos(e) * rr, Math.max(-R * 0.05, Math.sin(e) * rr) + rise + R * 0.2, Math.sin(a) * Math.cos(e) * rr));
      const sz = R * (0.42 + 0.35 * hsh(i, seed + 3)) * (0.6 + Math.min(0.8, tau * 0.6)); const k = clamp(tau * 0.32 + 0.38 * fr + 0.12 * hsh(i, seed + 4) - 0.12);
      fbLump(p, sz * 0.5 * (1 - 0.6 * ease(clamp((tau - 3.0) / 3))), rc(k), hsh(i, seed + 6) * 6 + tau * 0.3); }
    // the column and its mushroom cap of dark smoke, lit orange from below
    const ch = Math.min(1, tau / 4) ** 0.6 * R * 2.6;
    for (let i = 0; i < 52; i++) { const cap = i >= 18; const u = cap ? 1 : i / 18; const a = hsh(i, seed + 7) * Math.PI * 2, rr = cap ? R * (0.5 + 0.9 * hsh(i, seed + 8)) * Math.min(1, 0.4 + tau * 0.4) : R * 0.3 * (0.5 + hsh(i, seed + 8));
      const p = O.clone().add(V(Math.cos(a) * rr, ch * u + (cap ? R * 0.35 * (hsh(i, seed + 9) - 0.3) : 0), Math.sin(a) * rr)); const sz = (cap ? R * 1.3 : R * 0.75) * (0.7 + 0.6 * hsh(i, seed + 10)) * Math.min(1.4, 0.5 + tau * 0.35);
      const grow = ease(clamp((tau - 0.6) / 1.4)); if (grow > 0.01) smLump(p, sz * (cap ? 0.42 : 0.3) * grow, cap ? (i % 3 ? smokeC : lit) : lit, hsh(i, seed + 11) * 6 + tau * 0.15); }
    debris(O, t, t0, debN, seed + 20, { vmin: debV * 0.3, vmax: debV, up: 0.35, size: debS });
    return Math.exp(-tau * 2.2);   // the flash's strength, for lights
  };
  // camera shake: an offset that decays after t0
  const shake = (t, t0, amp, dec = 2.5) => { if (t < t0) return; const k = amp * Math.exp(-(t - t0) * dec); const o = V(Math.sin(t * 61) + Math.sin(t * 37) * 0.5, Math.sin(t * 53 + 1) + Math.sin(t * 29) * 0.5, Math.sin(t * 47 + 2) * 0.6).multiplyScalar(k);
    const tg = camera.userData.tgt.clone().addScaledVector(o, 0.4); camSet(camera.position.clone().add(o), tg, camera.fov); };
  // embers / ash drifting (points)
  const EMB_N = 900, ER = rng(77), embSeed = Array.from({ length: EMB_N }, () => [ER(), ER(), ER(), ER()]);
  const embGeo = new THREE.BufferGeometry(); embGeo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(EMB_N * 3), 3));
  const embMat = new THREE.PointsMaterial({ map: softTex(0.4), size: 0.06, sizeAttenuation: true, transparent: true, depthWrite: false, color: '#ffb060', opacity: 0.9, blending: THREE.AdditiveBlending });
  const EMB = new THREE.Points(embGeo, embMat); EMB.frustumCulled = false; EMB.userData.noAO = true; scene.add(EMB);
  const embers = (t, k = 1, col = '#ffb060', B = 12, size = 0.06, fall = 0.6, add = true) => { EMB.visible = k > 0; if (!k) return; embMat.opacity = 0.9 * k; embMat.size = size; embMat.color.set(col); embMat.blending = add ? THREE.AdditiveBlending : THREE.NormalBlending;
    const c = camera.position, pos = embGeo.attributes.position;
    for (let i = 0; i < EMB_N; i++) { const [a, b, cc, d] = embSeed[i]; const x = a * 400 + t * (0.8 + d), y = b * 400 - t * fall * (0.6 + d) + Math.sin(t * 2 + d * 30) * 0.3, z = cc * 400 + Math.cos(t * 1.3 + d * 20) * 0.3;
      pos.setXYZ(i, c.x + mod(x - c.x, 2 * B) - B, c.y + mod(y - c.y, B) - 0.4 * B, c.z + mod(z - c.z, 2 * B) - B); }
    pos.needsUpdate = true; };
  // lights that the shots move about (fixed count, so no shader recompiles)
  const LIGHTS = Array.from({ length: 6 }, () => { const l = new THREE.PointLight('#ffb466', 0, 12, 1.6); scene.add(l); return l; });
  const FIREL = Array.from({ length: 2 }, () => { const l = new THREE.PointLight('#ff8a3a', 0, 200, 1.2); scene.add(l); return l; });
  // a hose (rebuilt per frame) and its water jet
  const hoseMat = mat('#3a3028', { rough: 0.8 }); let HOSE = null;
  const hose = pts => { if (HOSE) { scene.remove(HOSE); HOSE.geometry.dispose(); } HOSE = mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 40, 0.045, 6, false), hoseMat, { cast: false }); scene.add(HOSE); };
  const jet = (N, dir, t, sp = 16, n = 18) => { for (let i = 0; i < n * 2; i++) { const s = mod(i / (n * 2) + t * 1.7, 1) * 1.2; const p = N.clone().addScaledVector(dir, sp * s); p.y -= 4.9 * s * s; spr(false, p, 0.12 + s * 0.55, 0.12 + s * 0.55, '#dfe6ec', 0.42 * (1 - s / 1.2)); } };

  // ================= CAST =================
  const C = {}; const CAST = [];
  const add = P => { scene.add(P.root); CAST.push(P); P.root.visible = false; return P; };
  for (const k of ['nar', 'chem', 'w1', 'w2', 'w3', 'w4', 'r1', 'r2', 'r3', 'r4', 'r5', 'kid', 'r6', 'mum', 'girl', 'f1', 'f2', 'f3', 'pc', 'nurse', 'hurt']) C[k] = add(make(k));
  C.pat = add(make('r6'));   // the man on the stretcher
  // props
  const PADDLES = Array.from({ length: 3 }, () => { const g = new THREE.Group(); at(mesh(cyl(0.03, 0.03, 1, 6), mat('#7a5a3a', { rough: 0.8 })), 0, 0.5, 0, g); at(mesh(box(0.16, 0.24, 0.03), mat('#6a4a2e', { rough: 0.8 })), 0, 0.02, 0, g); scene.add(g); return g; });
  const CARRY = makeCrate(); CARRY.scale.setScalar(0.72); scene.add(CARRY);
  const STRETCHER = makeStretcher(); scene.add(STRETCHER);
  const ENGINE = makeEngine(); scene.add(ENGINE);
  const SEAT = makeCrate(); scene.add(SEAT);
  const DANGER = mesh(new THREE.RingGeometry(42, 44.5, 72), new THREE.MeshBasicMaterial({ color: '#e0483a', transparent: true, opacity: 0, depthWrite: false, side: THREE.DoubleSide }), { cast: false }); DANGER.rotation.x = -Math.PI / 2; DANGER.userData.noAO = true; scene.add(DANGER);
  const DANGERF = mesh(new THREE.CircleGeometry(42, 72), new THREE.MeshBasicMaterial({ color: '#e0483a', transparent: true, opacity: 0, depthWrite: false }), { cast: false }); DANGERF.rotation.x = -Math.PI / 2; DANGERF.userData.noAO = true; scene.add(DANGERF);
  const PROPS = { CARRY, STRETCHER, ENGINE, SEAT, PAD0: PADDLES[0], PAD1: PADDLES[1], PAD2: PADDLES[2] };

  // ================= HELPERS =================
  let PINOUT = {};
  const project = (key, p) => { camera.updateMatrixWorld(true); const s = p.clone().project(camera); PINOUT[key] = { x: (s.x * 0.5 + 0.5) * 1080, y: (-s.y * 0.5 + 0.5) * 1920, z: s.z, vis: s.z < 1 }; };
  const place = (P, pos, yaw = 0, sc = 1) => { P.root.visible = true; P.root.position.copy(pos); P.root.rotation.order = 'XYZ'; P.root.rotation.set(0, yaw, 0); P.root.scale.setScalar(sc); rest(P); resetLegs(P); P.body.position.z = 0; P.body.rotation.set(0, 0, 0); };
  const faceYaw = (from, to) => Math.atan2(to.x - from.x, to.z - from.z);
  const pointArm = (P, i, target) => { P.root.updateMatrixWorld(true); const sh = P.arms[i].sh, local = P.body.worldToLocal(target.clone()).sub(sh.position), d = local.length(); local.normalize(); sh.rotation.set(Math.atan2(-local.z, -local.y), 0, Math.asin(clamp(local.x, -1, 1))); return d; };
  const lookAt = (P, target, k = 1) => { P.root.updateMatrixWorld(true); const l = P.body.worldToLocal(target.clone()); const hp = P.neck.position; const ry = clamp(Math.atan2(l.x - hp.x, l.z - hp.z), -1.1, 1.1) * k, rx = clamp(-Math.atan2(l.y - hp.y - 0.25, Math.hypot(l.x - hp.x, l.z - hp.z)), -0.6, 0.6) * k; if (Number.isFinite(ry) && Number.isFinite(rx)) P.neck.rotation.set(rx, ry, 0); };
  const say = (P, t) => talk(P, amp(t));       // the narrator only
  const shoulder = (P, i) => { P.root.updateMatrixWorld(true); return P.arms[i].sh.getWorldPosition(V(0, 0, 0)); };
  const handAt = (P, i, L = 0.6) => { P.root.updateMatrixWorld(true); return P.arms[i].sh.localToWorld(V(0, -L, 0)); };
  const cam = (pos, tgt, fov = 40) => { camera.userData.tgt = tgt.clone(); camSet(pos, tgt, fov); };
  const path = (K, t) => {
    const n = K.length; let i = 0; while (i < n - 2 && t >= K[i + 1][0]) i++;
    const k0 = K[Math.max(0, i - 1)], k1 = K[i], k2 = K[Math.min(n - 1, i + 1)], k3 = K[Math.min(n - 1, i + 2)];
    let u = clamp((t - k1[0]) / (k2[0] - k1[0] || 1)); if (n === 2) u = lerp(u, easeInOut(u), 0.7); else if (i === 0) u = lerp(u, u * u * (2 - u), 0.6); else if (i === n - 2) u = lerp(u, 1 - (1 - u) * (1 - u) * (1 + u), 0.6);
    const cr = (a, b, c, d) => { const u2 = u * u, u3 = u2 * u; return 0.5 * (2 * b + (-a + c) * u + (2 * a - 5 * b + 4 * c - d) * u2 + (-a + 3 * b - 3 * c + d) * u3); };
    const v = j => [0, 1, 2].map(c => cr(k0[j][c], k1[j][c], k2[j][c], k3[j][c]));
    cam(V(...v(1)), V(...v(2)), lerp(k1[3] ?? 40, k2[3] ?? 40, u));
  };
  function bumpT(t, c, w) { return Math.max(0, Math.min(1, (1 - Math.abs(t - c) / w) * 1.6)); }
  const STRIDE = k => 2 * HIP_H * Math.sin(0.48 * k);
  // walk along a polyline of [x, z] points at a speed (m/s), starting at t0; returns {p, yaw, d, moving}
  const along = (pts, t, t0, speed) => { const d = Math.max(0, (t - t0) * speed); let acc = 0;
    for (let i = 0; i < pts.length - 1; i++) { const a = V(pts[i][0], 0, pts[i][1]), b = V(pts[i + 1][0], 0, pts[i + 1][1]), l = a.distanceTo(b);
      if (d <= acc + l) { const p = a.lerp(b, (d - acc) / l); return { p, yaw: Math.atan2(b.x - pts[i][0], b.z - pts[i][1]), d, moving: true }; } acc += l; }
    const n = pts.length; return { p: V(pts[n - 1][0], 0, pts[n - 1][1]), yaw: Math.atan2(pts[n - 1][0] - pts[n - 2][0], pts[n - 1][1] - pts[n - 2][1]), d: acc, moving: false }; };
  // the smoothed yaw along a route (turns ease over a short distance instead of snapping)
  const walkRoute = (P, pts, t, t0, speed, { k = 0.8, running = false, sc = 1 } = {}) => { const w = along(pts, t, t0, speed), w2 = along(pts, t + 0.25, t0, speed), w0 = along(pts, t - 0.25, t0, speed);
    const d = w2.p.clone().sub(w0.p); const yaw = d.lengthSq() > 1e-6 ? Math.atan2(d.x, d.z) : w.yaw;
    place(P, V(w.p.x, GH(w.p.x, w.p.z), w.p.z), yaw, sc);
    if (w.moving && t >= t0) { if (running) run(P, (w.d / (1.25 * sc)) * Math.PI, 1); else walk(P, (w.d / (STRIDE(k) * sc)) * Math.PI, k); groundSnap(P, GH(w.p.x, w.p.z)); }
    return w; };
  // stirring a melt pot with a paddle: both hands on the shaft, the blade circling in the melt
  const stir = (P, pot, paddle, t, ph = 0, k = 1) => { P.root.updateMatrixWorld(true);
    const a = t * 1.6 + ph, blade = pot.clone().add(V(Math.cos(a) * 0.35, 1.0, Math.sin(a) * 0.3 + 0.05)); const grip = P.root.localToWorld(V(0.02, 1.22, 0.42 + 0.04 * Math.sin(a)));
    const lerpV = (x, y, kk) => x.clone().lerp(y, kk); const g2 = lerpV(P.root.localToWorld(V(0, 1.0, 0.25)), grip, k);
    pointArm(P, 0, g2.clone().add(V(0, 0.12, 0))); pointArm(P, 1, g2.clone().add(V(0, -0.12, 0)));
    if (paddle) { paddle.visible = k > 0.95; const dir = blade.clone().sub(g2); const len = dir.length() + 0.1; paddle.position.copy(blade); paddle.scale.set(1, len, 1); paddle.quaternion.setFromUnitVectors(V(0, 1, 0), dir.normalize().negate()); }
    P.body.rotation.y = 0.08 * Math.sin(a); P.neck.rotation.x = 0.35; };
  const holdUp = (P, k = 1) => { arm(P, 0, -2.5 * k, 0.5 * k); arm(P, 1, -2.5 * k, 0.5 * k); P.neck.rotation.x = 0.45 * k; };   // arms over the head

  // ================= SHOTS =================
  const hideAll = () => { SEAT.scale.set(1, 1, 1);
    for (const s of [...ADD, ...NRM, ...FB]) s.visible = false; ai = ni = fi = 0; di = 0; shi = 0; fbi = 0; smi = 0; DEB.count = 0; SHARD.count = 0; FBI.count = 0; SMK.count = 0;
    LIGHTS.forEach(l => { l.intensity = 0; l.distance = 12; l.decay = 1.6; }); FIREL.forEach(l => l.intensity = 0); EMB.visible = false;
    for (const o of [...PADDLES, CARRY, STRETCHER, ENGINE, SEAT, DANGER, DANGERF]) o.visible = false; if (HOSE) HOSE.visible = false;
    const U = S.sil.userData; U.setState('intact'); U.glass.emissiveIntensity = 0; U.meltGlass.emissiveIntensity = 0; U.melt.visible = true; U.gate.visible = true;
    U.lamps.forEach(l => l.userData.lens.material.emissiveIntensity = 0); U.heroes.forEach(h => h.userData.parts.forEach(p => { p.obj.visible = true; p.obj.position.copy(p.p0); p.obj.rotation.copy(p.r0); }));
    S.map.userData.rings.forEach(r => r.material.opacity = 0); PINOUT = {};
  };
  const finish = () => { FBI.count = fbi; FBI.instanceMatrix.needsUpdate = true; if (FBI.instanceColor) FBI.instanceColor.needsUpdate = true; SMK.count = smi; SMK.instanceMatrix.needsUpdate = true; if (SMK.instanceColor) SMK.instanceColor.needsUpdate = true; DEB.count = di; DEB.instanceMatrix.needsUpdate = true; SHARD.count = shi; SHARD.instanceMatrix.needsUpdate = true; };
  const nightStreet = (lit = 1) => { const U = S.sil.userData; U.glass.emissiveIntensity = 0.9 * lit; U.lamps.forEach(l => l.userData.lens.material.emissiveIntensity = 2.4 * lit); };
  // the lamps nearest the camera get real point lights
  const lampLights = (k = 1, n = 4) => { const c = camera.position; const ls = S.sil.userData.lamps.slice().sort((a, b) => a.position.distanceTo(c) - b.position.distanceTo(c)).slice(0, n);
    ls.forEach((lp, i) => { const l = LIGHTS[i]; l.position.copy(lp.position).add(V(0, 3.7, 0)); l.color.set('#ffc884'); l.distance = 16; l.decay = 1.5; l.intensity = 14 * k; }); };
  // the blast arriving at the hero houses: windows burst, fronts fall in, roofs and chimneys blown off
  const collapse = (t, tB) => { S.sil.userData.heroes.forEach((h, hi) => { const tau = t - (tB + 0.07 * hi); if (tau < 0) return; h.updateMatrixWorld(true);
    h.userData.parts.forEach((p, pi) => { const o = p.obj, f = o.userData.fall;
      if (p.kind === 'glass') { o.visible = false; shards(h.localToWorld(p.p0.clone()), t, tB + 0.07 * hi, 10, hi * 31 + pi, h.localToWorld(V(0, 0, -1)).sub(h.localToWorld(V(0, 0, 0))).normalize(), { sp: 7 }); return; }
      if (p.kind === 'roof' || p.kind === 'chimney') { const s = 0.85 + 0.3 * hsh(pi, hi), v = V(0, 7.5 * s, -5.5 * s); o.position.set(p.p0.x, p.p0.y + v.y * tau - 4.9 * tau * tau, p.p0.z + v.z * tau); o.rotation.set(p.r0.x - tau * (1.6 + pi * 0.3), p.r0.y + tau * 0.3 * (hsh(pi, hi + 3) - 0.5), p.r0.z + tau * 0.5 * (hsh(pi, hi + 4) - 0.5)); return; }
      const k0 = f === 'upper' ? 0 : 0.22, kk = clamp((tau - k0) / 0.75), g = kk * kk;
      if (f === 'hinge') { o.position.set(p.p0.x, 0.13, p.p0.z); o.rotation.set(-Math.PI / 2 * g, 0, 0); }
      else if (f === 'lintel') { o.position.set(p.p0.x, lerp(p.p0.y, 0.13, g), p.p0.z - 2.9 * easeOut(kk)); o.rotation.set(-Math.PI / 2 * g, 0, 0); }
      else if (f === 'upper') { o.position.set(p.p0.x, lerp(p.p0.y, 0.13, ease(kk)), p.p0.z - 3.2 * easeOut(kk)); o.rotation.set(-Math.PI / 2 * ease(kk), 0, 0); } });
    debris(h.localToWorld(V(0, 2.5, 0.2)), t, tB + 0.07 * hi, 26, 400 + hi * 13, { vmin: 3, vmax: 9, up: 0.3, size: 0.32, dir: h.localToWorld(V(0, 0.3, -1)).sub(h.localToWorld(V(0, 0, 0))).normalize(), spread: 0.8 });
    smoke(h.localToWorld(V(0, 1.0, -1.5)), t, 6, 6, 5, '#7a6656', 0.55 * clamp((tau - 0.25) / 0.6), 600 + hi, V(-0.6, 0, 0.6), 0.25); }); };
  // the fires burning across the wrecked works (night)
  const worksFires = (t, k = 1) => { for (const [x, y, z, w, h, n] of [[4, 0.5, -21, 5, 9, 12], [-14, 1.5, -20, 5, 6, 10], [22, 0.5, -16, 4, 5, 8], [-2, 0.5, -11, 3, 3.5, 6], [12, 0.5, -26, 4, 5, 7], [-24, 1, -28, 3, 4, 6]]) flames(V(x, y, z), w, h * k, t, n, Math.round(x * 7 + z)); };
  const NARPOS = V(-10.2, -0.1, 0.7);

  const SHOTS = [
    // ---- 1. hook: Fort Street at 6:52 pm; the flash at the end of the street, the blast rushes up it ----
    ['hook', 0, 4.0, t => {
      useSet('sil'); const glow = ease(range(t, 1.94, 2.6)); const U = S.sil.userData;
      look(L.NIGHT, { focus: V(0, 0, 40), size: 30 }); if (glow > 0) { const G = L.GLOW; look({ ...L.NIGHT, mid: G.mid, bottom: G.bottom, fog: G.fog, glowC: G.glowC, glowDir: V(0.03, 0.12, -1), hemiC: [G.hemiC[0], G.hemiC[1], lerp(0.42, 0.62, glow)], keyC: [G.keyC[0], 1.3 * glow], dir: V(0.03, 0.3, -1), focus: V(0, 0, 40), size: 40 }); }
      path([[0, [1.4, 1.72, 67], [0.2, 6.2, -20], 36], [4.0, [1.1, 1.66, 62.8], [0.1, 7.4, -20], 36]], t); shake(t, 2.14, 0.22, 1.6);
      nightStreet(t < 2.16 ? 1 : 0); U.lamps.forEach(l => l.userData.lens.material.emissiveIntensity = 2.4); lampLights(1, 4);
      U.melt.visible = t < 1.96; U.meltGlass.emissiveIntensity = 0.0;
      const fl = boom(V(MELT.x, 9, MELT.z), t, 1.94, 17, 11, { smokeC: '#2a1e18', lit: '#5a2a1a', debN: 36, debV: 40, debS: 0.55 });
      FIREL[0].position.set(MELT.x, 30, MELT.z + 10); FIREL[0].distance = 260; FIREL[0].intensity = t > 1.94 ? 2200 * fl + 260 * glow : 0;
      // the dust front races up the street and through the camera
      if (t > 1.98) { const front = 5 + (t - 1.98) * 120; for (let i = 0; i < 18; i++) { const z = Math.min(front, 60) - hsh(i, 3) * 30; if (z < 8) continue; spr(false, V((hsh(i, 4) - 0.5) * 8, 0.3 + hsh(i, 5) * 1.6, z), 3 + hsh(i, 6) * 3, 1.6 + hsh(i, 7) * 1.4, '#5a4436', 0.2 * clamp((t - 2.0) / 0.3) * (1 - clamp((t - 3.0) / 0.9)), hsh(i, 8) * 6); } }
      // slates off the nearer roofs
      for (const [x, z, sd] of [[-6.5, 52, 1], [6.5, 47, 2], [-6.5, 38, 3], [6.5, 58, 4]]) debris(V(x, 7, z), t, 2.1 + z * 0.0015, 10, 700 + sd, { vmin: 2, vmax: 6, up: 0.55, size: 0.18, dir: V(0, 0.5, 1), spread: 0.7 });
      // a man walking home up the pavement; at the blast he ducks with his arms over his head
      const r1 = C.r1, w = walkRoute(r1, [[-3.7, 52.5], [-3.7, 57.5]], Math.min(t, 2.05), 0, 1.15, { k: 0.75 }); r1.root.visible = true;
      if (t > 2.12) { const k = ease(range(t, 2.12, 2.5)); crouch(r1, 0.75 * k, 0.6 * k); holdUp(r1, k); groundSnap(r1, GH(r1.root.position.x, r1.root.position.z)); } else lookAt(r1, V(-3.7, 1.6, 70), 0.3); blink(r1, t, 0.3);
      // a neighbour on her doorstep (east side), turning towards the flash
      place(C.r5, G0(4.1, 46.8), -Math.PI / 2 - 0.4 * ease(range(t, 2.0, 2.5))); blink(C.r5, t, 0.8); if (t > 2.12) { holdUp(C.r5, 0.8 * ease(range(t, 2.12, 2.45))); }
      embers(t, clamp((t - 2.6) / 0.8), '#ffb060', 14, 0.07, 0.4);
    }],
    // ---- 2. the neighbours come out and look up: is it an air raid? ----
    ['sky', 4.0, 6.66, t => {
      useSet('sil'); look(L.GLOW, { focus: V(0, 0, 36), size: 30, glowDir: V(0, 0.25, -1), fog: ['#3a1e12', 30, 450] }); const U = S.sil.userData; U.lamps.forEach(l => l.userData.lens.material.emissiveIntensity = 1.6); lampLights(0.6, 3);
      path([[4.0, [0.9, 0.72, 28.4], [-0.4, 2.3, 38], 44], [6.66, [0.55, 0.78, 29.3], [-0.4, 2.45, 38], 44]], t);
      FIREL[0].position.set(0, 25, -10); FIREL[0].distance = 220; FIREL[0].intensity = 650 + 80 * Math.sin(t * 9);
      const skyPt = V(1, 40, -25);
      place(C.r1, G0(0.4, 36.2), Math.PI); lookAt(C.r1, skyPt, 1); { const k = ease(range(t, 4.35, 4.85)); pointArm(C.r1, 1, C.r1.root.position.clone().add(V(0.2, 1.3, -1).multiplyScalar(4))); const r0 = C.r1.arms[1].sh.rotation.clone(); arm(C.r1, 1, lerp(0, r0.x, k), lerp(0.06, r0.z, k)); C.r1.arms[1].sh.rotation.y = r0.y * k; } blink(C.r1, t, 0.2);
      place(C.r2, G0(-3.95, 40.1), Math.PI - 0.3); lookAt(C.r2, skyPt, 0.9); blink(C.r2, t, 0.5);
      place(C.kid, G0(-3.55, 39.35), Math.PI - 0.15, 0.68); lookAt(C.kid, skyPt, 1); blink(C.kid, t, 1.1);
      { const kp = C.kid.root.position.clone().add(V(0.05, 0.92, 0.05)); pointArm(C.r2, 1, kp); C.r2.arms[1].sh.rotation.x *= 0.9; arm(C.r2, 0, -0.6, 0.06); }
      place(C.r4, G0(3.95, 37.25), -Math.PI / 2 - 0.9); lookAt(C.r4, skyPt, 0.9); arm(C.r4, 0, -1.9, 0.25); arm(C.r4, 1, -1.9, 0.25); blink(C.r4, t, 1.6);   // hands to her face
      place(C.r3, G0(2.3, 41.6), Math.PI + 0.25); lookAt(C.r3, skyPt, 1); blink(C.r3, t, 0.9);
      const w = walkRoute(C.r6, [[-1.2, 45.5], [-1.0, 42.6]], t, 4.0, 1.1, { k: 0.7 }); lookAt(C.r6, skyPt, 0.9 * range(t, 4.6, 5.2)); blink(C.r6, t, 2.0);
      smoke(V(0, 12, -18), t, 14, 60, 22, '#4a2a1c', 0.6, 31, V(0.8, 0, 0.6), 0.05);
      embers(t, 1, '#ffb060', 14, 0.07, 0.35);
    }],
    // ---- 3. not an air raid: from the empty sky down to the wrecked works, burning ----
    ['reveal', 6.66, 9.92, t => {
      useSet('sil'); const U = S.sil.userData; U.setState('ruin'); look(L.GLOW, { focus: V(0, 0, -15), size: 50, glowDir: V(0.1, 0.05, -1), glowC: '#9a4418', stars: 0.08, keyC: ['#ff9440', 0.5], hemiC: ['#ff9a5a', '#24120a', 0.42] });
      const tilt = easeInOut(range(t, 7.75, 8.95)), u = range(t, 6.66, 9.92);
      cam(V(lerp(-3.0, -2.5, u), 1.7, lerp(14.5, 12.8, u)), V(lerp(2, 3, tilt), lerp(30, 4.2, tilt), lerp(-24, -21, tilt)), 44);
      FIREL[0].position.set(4, 9, -17); FIREL[0].distance = 70; FIREL[0].intensity = 160 + 35 * Math.sin(t * 11) + 20 * Math.sin(t * 23);
      worksFires(t); smokeCol(V(4, 2, -21), t, 110, 80, 1.2, 9, '#3a2a22', 41, V(0.5, 0, 0.25), 0.045); smokeCol(V(-14, 2, -20), t, 30, 45, 1, 5, '#3e2c22', 42, V(0.5, 0, 0.25), 0.05);
      embers(t, 1, '#ffb060', 16, 0.08, -0.6); project('ruin', V(4, 4.5, -21));
    }],
    // ---- 4a. the works by day, before: on the Thames at Silvertown ----
    ['aerial', 9.92, 11.25, t => {
      useSet('sil'); look(L.DAY, { focus: V(0, 0, -15), size: 70 });
      path([[9.92, [-72, 44, -112], [8, 12, 0], 40], [11.25, [-64, 41, -106], [8, 12, 0], 40]], t);
      smoke(V(16, 38, -34), t, 10, 30, 3, '#b8b2a8', 0.55, 51, V(1, 0, 0.5), 0.15);
      project('works', V(4, 18, -21)); project('thames', V(-34, -1.5, -118));
    }],
    // ---- 4b. inside the plant: men stirring the melt pots, a crate of TNT carried past ----
    ['floor', 11.25, 13.85, t => {
      useSet('floor'); look(L.INDAY, { focus: V(0, 0, 0), size: 12 }); S.floor.userData.winMat.emissive.set('#c8d4e0'); S.floor.userData.winMat.emissiveIntensity = 1.2;
      path([[11.25, [-7.3, 2.05, 4.1], [0.8, 1.15, -1.2], 40], [13.85, [-6.0, 1.95, 3.7], [1.3, 1.15, -1.2], 40]], t);
      LIGHTS.slice(0, 3).forEach((l, i) => { l.position.set(POTS[i].x, 3.9, 2.2); l.color.set('#ffd8a0'); l.distance = 9; l.intensity = 6; });
      [[C.w1, 0, 0.0], [C.w2, 1, 1.3], [C.w4, 2, 2.6]].forEach(([P, i, ph]) => { place(P, V(POTS[i].x, 0, 0.0), Math.PI); stir(P, POTS[i], PADDLES[i], t, ph); blink(P, t, ph); steamUp(POTS[i], t, i); });
      carry(C.w3, t, [[7.2, 1.75], [-3.5, 1.75]], 11.25, 1.05);
    }],
    // ---- 5. a fire in the melt-pot room: the men run for the stairs, the chemist waves them out ----
    ['fire', 13.85, 16.55, t => {
      useSet('floor'); look(L.INNIGHT, { focus: V(0, 0, 0), size: 12 }); S.floor.userData.winMat.emissive.set('#101828'); S.floor.userData.winMat.emissiveIntensity = 1;
      if (t < 15.35) path([[13.85, [-7.5, 3.3, 4.9], [-0.3, 1.25, -1.0], 48], [15.35, [-7.2, 3.2, 4.65], [-0.1, 1.3, -1.0], 47]], t);   // the burning pot; then a reverse angle on the chemist at the door
      else path([[15.35, [1.0, 2.1, -3.9], [7.0, 1.35, 2.5], 46], [16.55, [1.3, 2.05, -3.6], [7.0, 1.35, 2.5], 44]], t); shake(t, 14.42, 0.03, 1.2);
      LIGHTS.slice(0, 3).forEach((l, i) => { l.position.set(POTS[i].x, 3.9, 2.2); l.color.set('#ffd8a0'); l.distance = 9; l.intensity = 5; });
      const fk = ease(range(t, 14.35, 15.1)); for (const sd of [7, 8]) flames(V(POTS[1].x, 1.05, POTS[1].z), 1.4, 2.6 * fk + 0.4, t + sd, 18, sd, Math.max(0.15, fk) * (t > 14.3 ? 1 : 0));
      FIREL[0].position.set(POTS[1].x, 2.2, POTS[1].z + 0.6); FIREL[0].distance = 18; FIREL[0].intensity = t > 14.3 ? (30 + 10 * Math.sin(t * 17) + 6 * Math.sin(t * 31)) * Math.max(0.2, fk) : 0;
      smoke(V(POTS[1].x, 1.4, POTS[1].z), t, 16, 4.2, 1.6, '#3a3430', 0.7 * clamp((t - 14.0) / 0.6), 61, V(0.4, 0, 0.6), 0.35);
      for (let i = 0; i < 12; i++) spr(false, V(-6 + i * 1.2, 5.3 - 0.1 * (i % 3), -3 + (i % 4) * 2), 3.5, 2.2, '#2a2420', 0.55 * clamp((t - 14.6 - i * 0.05) / 1.2), i);   // smoke under the ceiling
      // the men: stirring, then they turn and run along the room to the door
      const D = [[7.5, 1.7], [7.95, 2.45], [8.9, 2.5]];
      [[C.w1, 0, 0.0, 14.62], [C.w2, 1, 1.3, 14.5], [C.w4, 2, 2.6, 14.7]].forEach(([P, i, ph, tr]) => { const x = POTS[i].x;
        if (t < tr) { place(P, V(x, 0, 0.0), Math.PI); stir(P, POTS[i], PADDLES[i], t, ph); if (t > 14.42) P.neck.rotation.y = 0.5 * (i - 1) * -1; }
        else { const route = [[x, 0.0], [x + 0.25, 1.6], ...D]; const w = walkRoute(P, route, t, tr, 3.3, { running: true }); if (w.p.x > 8.35) P.root.visible = false; lookAt(P, V(8, 1.6, 2.5), 0.3); }
        blink(P, t, ph); });
      place(C.chem, V(6.7, 0, 3.05), -Math.PI / 2 - 0.25); blink(C.chem, t, 0.4); brows(C.chem, 0.5, 0);
      if (t > 14.7) { const wv = Math.sin(t * 9) * 0.35; arm(C.chem, 1, -1.2 + wv, 0.4); arm(C.chem, 0, -0.4, 0.1); lookAt(C.chem, V(0, 1.6, 0.5), 0.8); C.chem.neck.rotation.y += 0.2 * Math.sin(t * 3); }
      else lookAt(C.chem, V(POTS[1].x, 1.5, POTS[1].z), 0.7);
    }],
    // ---- 6. outside: the plant ablaze, firemen at the gate; then about 50 tons of TNT go up ----
    ['boom', 16.55, 20.0, t => {
      useSet('sil'); const U = S.sil.userData; const tb = 18.5; const after = t >= tb;
      look(L.NIGHT, { focus: V(-4, 0, -8), size: 30, mid: '#3a1c12', bottom: '#1a0e08', glowC: '#ff6a20', glowDir: V(0.4, 0.3, -1), fog: ['#24140c', 35, 460], hemiC: ['#c87a4a', '#1a0e08', 0.5], keyC: ['#ff8a40', 0.9], dir: V(0.45, 0.5, -0.8) });
      if (!after) path([[16.55, [-3.0, 1.6, 12.0], [3, 9.5, -20], 46], [18.5, [-2.6, 1.6, 10.8], [3, 10, -20], 46]], t);   // close on the firemen; at the blast, cut wide down Fort Street
      else path([[18.5, [-1.0, 1.65, 26.0], [2.5, 11, -20], 46], [20.0, [-1.3, 1.75, 27.5], [2.5, 15, -20], 48]], t); shake(t, tb + 0.08, 0.35, 1.4);
      nightStreet(after ? 0 : 0.8); U.gate.visible = false; U.melt.visible = !after; U.meltGlass.emissiveIntensity = 1.6 + 0.4 * Math.sin(t * 13);
      lampLights(0.8, 2);
      if (!after) { flames(V(MELT.x, 17.5, MELT.z), 6, 7, t, 18, 13); flames(V(MELT.x + 3, 14, MELT.z + 4), 3, 4, t, 8, 14); smoke(V(MELT.x, 19, MELT.z), t, 18, 40, 9, '#2a1c16', 0.85, 71, V(1, 0, 0.6), 0.1); }
      FIREL[0].position.set(MELT.x, 21, MELT.z + 2); FIREL[0].distance = 140; FIREL[0].intensity = after ? 0 : 380 + 80 * Math.sin(t * 12);
      const fl = boom(V(MELT.x, 8, MELT.z), t, tb, 13, 21, { debN: 150, debV: 40, debS: 0.5 }); FIREL[1].position.set(MELT.x, 20, MELT.z + 14); FIREL[1].distance = 300; FIREL[1].intensity = after ? 3600 * fl + 420 : 0;
      // the fire engine in the road; firemen at the open gate with the hose; one at the pump
      if (!after) { ENGINE.visible = true; ENGINE.position.set(-9.0, -0.1, 0.9); ENGINE.rotation.set(0, Math.PI / 2, 0);
        place(C.f1, V(-0.9, 0, -4.4), Math.PI - 0.15); place(C.f2, V(-1.9, 0, -3.3), Math.PI - 0.3); place(C.f3, V(-8.6, -0.1, -0.65), Math.PI * 0.85);
        const tgt = V(MELT.x - 1, 10, MELT.z + 7); C.f1.root.updateMatrixWorld(true);
        const noz = C.f1.root.localToWorld(V(0.05, 1.28, 0.62)); pointArm(C.f1, 0, noz.clone().add(V(0, 0.05, 0.12))); pointArm(C.f1, 1, noz.clone().add(V(0, -0.06, -0.05)));
        const h2 = C.f2.root.localToWorld(V(0.1, 1.05, 0.5)); pointArm(C.f2, 0, h2); pointArm(C.f2, 1, h2.clone().add(V(0, 0, 0.15)));
        lookAt(C.f1, tgt, 0.7); lookAt(C.f2, tgt, 0.6); arm(C.f3, 0, -0.9, 0.2); arm(C.f3, 1, -0.6, 0.2); lookAt(C.f3, tgt, 0.5); [C.f1, C.f2, C.f3].forEach((P, i) => blink(P, t, i));
        ENGINE.updateMatrixWorld(true); const pump = ENGINE.localToWorld(V(0.8, 1.2, -1.5)); HOSE = HOSE; hose([pump, pump.clone().add(V(0.6, -1.1, -0.5)), V(-5, 0.05, -1.5), V(-2.6, 0.05, -2.8), h2.clone().add(V(-0.2, -0.6, -0.1)), h2, noz.clone().add(V(0, 0, -0.1)), noz]); HOSE.visible = true;
        jet(noz, tgt.clone().sub(noz).normalize().add(V(0, 0.25, 0)).normalize(), t, 15); }
      // the shock front: a wall of dust rolling out from the gate along the ground towards the camera
      if (after) { for (let i = 0; i < 24; i++) { const u = clamp((t - tb - 0.12) / 1.1); const p = V((hsh(i, 1) - 0.5) * 16, 0.4 + hsh(i, 2) * 2.2 * (0.4 + u), lerp(-5, 3.5, easeOut(u) * (0.5 + 0.5 * hsh(i, 9)))); spr(false, p, 4 + 4 * hsh(i, 4), 2.5 + 2.5 * hsh(i, 5), '#4a3226', 0.55 * clamp((t - tb - 0.1) / 0.25), hsh(i, 6) * 6); } }
    }],
    // ---- 7. the blast reaches the houses on the road: windows burst, fronts fall in, roofs fly ----
    ['houses', 20.0, 22.2, t => {
      useSet('sil'); look(L.GLOW, { focus: V(-20, 0, 8), size: 30, glowDir: V(0.6, 0.2, -0.8), keyC: ['#ff9a50', 1.7], dir: V(0.5, 0.35, -0.8) });
      path([[20.0, [-41.5, 2.3, -2.2], [-19.5, 4.2, 7.5], 40], [22.2, [-42.5, 2.6, -3.0], [-20, 4.6, 7.5], 40]], t); shake(t, 20.2, 0.16, 1.5);
      FIREL[0].position.set(0, 18, -18); FIREL[0].distance = 220; FIREL[0].intensity = 1200 + 300 * Math.exp(-(t - 20) * 2);
      collapse(t, 20.18); smokeCol(V(4, 2, -21), t, 110, 80, 1.2, 9, '#3a2a22', 41, V(0.5, 0, 0.25), 0.045); embers(t, 1, '#ffb060', 14, 0.07, -0.4);
    }],
    // ---- 8. a parlour on Fort Street: the window blows in ----
    ['window', 22.2, 23.3, t => {
      useSet('parlour'); look(L.INNIGHT, { focus: V(0, 0, 0), size: 4, hemiC: ['#d8b088', '#1a120c', 0.38] }); const U = S.parlour.userData; const tb = 22.34, tau = t - tb;
      path([[22.2, [1.75, 1.7, 1.85], [-0.9, 1.05, -1.0], 56], [23.3, [1.65, 1.66, 1.7], [-0.9, 1.05, -1.0], 56]], t); shake(t, tb + 0.03, 0.05, 2.5);
      U.outside.color.set(tau < 0 ? '#14141e' : new THREE.Color('#ff8a3a').lerp(new THREE.Color('#5a2a14'), clamp(tau / 0.8)));
      LIGHTS[0].position.set(0.45, 1.3, -0.5); LIGHTS[0].color.set('#ffc070'); LIGHTS[0].distance = 6; LIGHTS[0].intensity = 3.2 * (tau > 0 ? 0.6 + 0.4 * Math.sin(t * 40) : 1);
      LIGHTS[1].position.set(-1.6, 0.4, 0.8); LIGHTS[1].color.set('#ff7a30'); LIGHTS[1].distance = 3; LIGHTS[1].intensity = 1.2;
      FIREL[0].position.set(0, 1.8, -3.2); FIREL[0].distance = 12; FIREL[0].intensity = tau > 0 ? 60 * Math.exp(-tau * 2) + 10 : 0;
      U.panes.forEach(p => p.visible = tau < 0); shards(V(0, 1.6, -2.0), t, tb, 120, 9, V(0, 0.05, 1), { sp: 6 });
      U.curtains.forEach((c, i) => c.rotation.set(tau > 0 ? 0.9 * Math.sin(Math.min(1, tau * 3)) * Math.exp(-tau * 1.2) + 0.15 : 0, 0, 0)); U.nets.forEach((c, i) => c.rotation.set(tau > 0 ? 1.2 * Math.exp(-tau * 1.0) * Math.min(1, tau * 5) : 0, 0, 0));
      U.cups.forEach((c, i) => c.position.y = 0.815 + (tau > 0 ? Math.max(0, Math.sin(Math.min(Math.PI, tau * 9 + i))) * 0.03 : 0));
      // the mother and her daughter at tea; they flinch with their arms over their heads
      const [ca, cb] = U.chairs; for (const [P, ch, yaw] of [[C.mum, ca, Math.PI / 2], [C.girl, cb, -Math.PI / 2]]) { place(P, ch.position.clone().add(V(Math.sin(yaw) * 0.07, 0, Math.cos(yaw) * 0.07)), yaw); sit(P, 0.465); blink(P, t, yaw);
        const k = ease(range(t, tb + 0.08, tb + 0.35)); lookAt(P, V(0, 1.6, -2), 0.4 * (1 - k)); if (k > 0) { holdUp(P, k); P.body.rotation.x = 0.1 * k; } else { arm(P, 0, 0.05, 0.14); arm(P, 1, 0.05, 0.14); } }
      if (tau > 0) for (let i = 0; i < 8; i++) spr(false, V((hsh(i, 1) - 0.5) * 1.6, 1.0 + hsh(i, 2) * 1.2, -1.9 + tau * 2.2 * hsh(i, 3)), 0.9, 0.9, '#6a5a4c', 0.35 * Math.exp(-tau * 1.5), i);
    }],
    // ---- 9. the map: the shock spreads across London; across the river a gasholder blows up ----
    ['map', 23.3, 25.72, t => {
      useSet('map'); look(L.MAP, { focus: V(-3, 0, 0), size: 16 });
      path([[23.3, [-1.6, 17.5, 13.5], [-3.0, 0, -0.6], 40], [25.72, [-2.2, 19.8, 15.2], [-3.2, 0, -0.6], 40]], t);
      S.map.userData.rings.forEach((r, i) => { const u = clamp((t - 23.4 - i * 0.28) / 2.0); const R = 0.3 + 15 * easeOut(u); r.scale.setScalar(R); r.material.opacity = 0.85 * (1 - u) * (u > 0 ? 1 : 0); });
      spr(true, MAPPINS.sil.clone().setY(0.3), 2.4 + Math.sin(t * 9) * 0.2, 2.4, '#ffb060', 0.9 * clamp((t - 23.35) / 0.2));
      { const u = clamp((t - 24.0) / 0.9); if (t > 24.0) spr(true, MAPPINS.green.clone().setY(0.3), 0.6 + 1.6 * easeOut(u), 0.6 + 1.6 * easeOut(u), '#ffd080', 0.95 * (1 - u * 0.6)); }
      for (const k of ['sil', 'city', 'green', 'wool', 'west']) project(k, MAPPINS[k].clone().setY(0.1));
    }],
    // ---- 10. the morning after: the street in ruins; rescuers, a nurse, a constable, firemen damping down ----
    ['after', 25.72, 30.06, t => {
      useSet('sil'); const U = S.sil.userData; U.setState('ruin'); look(L.AFTER, { focus: V(-18, 0, 4), size: 30 });
      { const T0 = V(-10.5, 0, -1.8).addScaledVector(V(-0.987, 0, 0.163).normalize(), 13).addScaledVector(V(-0.163, 0, -0.987), 0.9).setY(0.7); path([[25.72, [-10.9, 2.15, -1.75], T0.toArray(), 46], [30.06, [-10.2, 2.1, -1.85], T0.toArray(), 46]], t); }
      smoke(V(-22, 1, 8.5), t, 10, 14, 4, '#8a8278', 0.5, 91, V(0.6, 0, -0.2), 0.12); smoke(V(-30, 1, 8.0), t, 8, 12, 4, '#7a7268', 0.45, 92, V(0.6, 0, -0.2), 0.13);
      smokeCol(V(4, 2, -21), t, 90, 60, 1.2, 8, '#6a625a', 93, V(0.5, 0, 0.25), 0.04);
      // everything is laid out along the camera's line of sight down the road (s = distance, off = to the right)
      const d = V(-0.987, 0, 0.163).normalize(), rt = V(-d.z, 0, d.x), LP = (s0, off) => V(-10.5, 0, -1.8).addScaledVector(d, s0).addScaledVector(rt, off);
      const yawD = Math.atan2(d.x, d.z), yawC = Math.atan2(-d.x, -d.z);
      // two men carrying a stretcher towards the camera
      const ST = STRETCHER, A = LP(14.2, -0.9), B = LP(8.9, 1.3), m = B.clone().sub(A).normalize(), u = clamp((t - 25.72) / 4.34), sc = A.clone().lerp(B, u); ST.visible = true; ST.position.set(sc.x, 0.76, sc.z); ST.rotation.set(0, Math.atan2(-m.x, -m.z), 0);
      const ph = (A.distanceTo(B) * u / STRIDE(0.6)) * Math.PI, yawM = Math.atan2(m.x, m.z);
      for (const [P, k] of [[C.r1, 1], [C.r3, -1]]) { const bp = sc.clone().addScaledVector(m, 1.78 * k); place(P, G0(bp.x, bp.z), yawM); walk(P, ph + (k < 0 ? Math.PI : 0), 0.6); groundSnap(P, GH(bp.x, bp.z));
        const side = V(-m.z, 0, m.x); for (const i of [0, 1]) { const end = sc.clone().addScaledVector(m, 1.42 * k).addScaledVector(side, i ? 0.3 : -0.3); end.y = 0.77; pointArm(P, i, end); } blink(P, t, k); lookAt(P, sc.clone().addScaledVector(m, 6).setY(1.5), 0.35); }
      { const P = C.pat; P.root.visible = true; rest(P); resetLegs(P); P.root.rotation.order = 'YXZ'; P.root.rotation.set(-Math.PI / 2, Math.atan2(-m.x, -m.z), 0); P.root.scale.setScalar(1); const pp = sc.clone().addScaledVector(m, -0.95); P.root.position.set(pp.x, 0.99, pp.z); P.body.position.z = 0; P.body.rotation.set(0, 0, 0); arm(P, 0, -0.1, 0.12); arm(P, 1, -0.1, 0.12); blink(P, t, 0.7); }
      // a neighbour sits on a crate with his head bandaged; a nurse kneels beside him
      const hp = LP(11.6, 1.95), hy = yawC + 0.35, fwd = V(Math.sin(hy), 0, Math.cos(hy)); SEAT.visible = true; SEAT.scale.set(1, 0.75, 1); SEAT.position.set(hp.x, 0.225, hp.z); SEAT.rotation.set(0, hy, 0);
      const hr = hp.clone().addScaledVector(fwd, 0.14); place(C.hurt, V(hr.x, 0, hr.z), hy); sit(C.hurt, 0.45); arm(C.hurt, 1, 0.0, 0.08); arm(C.hurt, 0, -1.9, 0.3); C.hurt.neck.rotation.x = 0.2; blink(C.hurt, t, 0.2);
      const np = LP(11.4, 2.95); place(C.nurse, V(np.x, 0, np.z), faceYaw(np, hp)); kneel(C.nurse, 1); C.hurt.root.updateMatrixWorld(true); const hs = shoulder(C.hurt, 1); { const out = C.nurse.root.position.clone().setY(hs.y).sub(hs).normalize(); pointArm(C.nurse, 0, hs.clone().addScaledVector(out, 0.06).add(V(0, 0.17, 0))); } arm(C.nurse, 1, -0.6, 0.15); lookAt(C.nurse, C.hurt.head.getWorldPosition(V(0, 0, 0)), 0.8); blink(C.nurse, t, 1.3);
      // a constable directing; firemen with a hose on the smoking ruins; the engine in the road
      const pcp = LP(17.5, -1.0); place(C.pc, V(pcp.x, 0, pcp.z), yawC - 0.5); pointArm(C.pc, 0, LP(13, 3).setY(2.0)); lookAt(C.pc, LP(9, 0).setY(1.6), 0.6); blink(C.pc, t, 0.9);
      const ep = LP(27, 0.9); ENGINE.visible = true; ENGINE.position.set(ep.x, -0.1, ep.z); ENGINE.rotation.set(0, Math.PI / 2, 0);
      const f1p = LP(19.5, -2.3), f2p = LP(20.4, -1.6); place(C.f1, G0(f1p.x, f1p.z), -0.25); place(C.f2, G0(f2p.x, f2p.z), -0.15); C.f1.root.updateMatrixWorld(true); const noz = C.f1.root.localToWorld(V(0.05, 1.25, 0.6)), tgt = V(f1p.x - 1.8, 1.0, 8.5);
      pointArm(C.f1, 0, noz.clone().add(V(0, 0.05, 0.1))); pointArm(C.f1, 1, noz.clone().add(V(0, -0.06, -0.06))); C.f2.root.updateMatrixWorld(true); const h2 = C.f2.root.localToWorld(V(0.1, 1.05, 0.5)); pointArm(C.f2, 0, h2); pointArm(C.f2, 1, h2.clone().add(V(0, 0, 0.15)));
      lookAt(C.f1, tgt, 0.6); lookAt(C.f2, tgt, 0.5); blink(C.f1, t, 0.1); blink(C.f2, t, 1.9);
      ENGINE.updateMatrixWorld(true); const pump = ENGINE.localToWorld(V(0.8, 1.2, -1.5)); const mid = f2p.clone().lerp(pump, 0.5); hose([pump, pump.clone().add(V(0, -1.1, 0.4)), V(mid.x, 0.0, mid.z + 0.4), V(f2p.x - 0.4, 0.0, f2p.z - 0.6), h2.clone().add(V(0, -0.6, -0.3)), h2, noz.clone().add(V(0, 0, -0.1)), noz]); HOSE.visible = true;
      jet(noz, tgt.clone().sub(noz).normalize().add(V(0, 0.3, 0)).normalize(), t, 9, 16);
    }],
    // ---- 11. the narrator in the ruined road: what made it even worse? ----
    ['nar', 30.06, 32.6, t => {
      useSet('sil'); const U = S.sil.userData; U.setState('ruin'); look(L.AFTER, { focus: V(-10, 0, 3), size: 20 });
      path([[30.06, [-9.55, 1.62, -3.3], [-10.15, 1.55, 0.8], 38], [32.6, [-9.65, 1.6, -2.75], [-10.2, 1.55, 0.8], 38]], t);
      place(C.nar, NARPOS.clone(), Math.PI + 0.1); say(C.nar, t); blink(C.nar, t, 0.6); lookAt(C.nar, camera.position, 0.85);
      const op = bumpT(t, 30.9, 0.7), sh = bumpT(t, 31.75, 0.55); arm(C.nar, 0, -0.45 * op - 0.25 * sh - 0.05, 0.06 + 0.5 * op + 0.6 * sh); arm(C.nar, 1, -0.45 * op - 0.25 * sh - 0.05, 0.06 + 0.5 * op + 0.6 * sh); brows(C.nar, 0.6 * sh, 0);
      smoke(V(-22, 1, 8.5), t, 8, 12, 4, '#8a8278', 0.45, 94, V(0.6, 0, -0.2), 0.12); smokeCol(V(4, 2, -21), t, 90, 60, 1.2, 8, '#6a625a', 93, V(0.5, 0, 0.25), 0.04);
    }],
    // ---- 12. 1915: the plant in the middle of a crowded neighbourhood; the danger zone ----
    ['warn', 32.6, 35.8, t => {
      useSet('sil'); look(L.DAY, { focus: V(0, 0, 10), size: 70 });
      path([[32.6, [-64, 104, 104], [4, 0, -12], 38], [35.8, [-58, 96, 96], [4, 0, -14], 38]], t);
      const k = ease(range(t, 33.0, 33.6)); DANGER.visible = DANGERF.visible = k > 0; DANGER.position.set(MELT.x, 0.15, MELT.z); DANGERF.position.set(MELT.x, 0.12, MELT.z);
      DANGER.scale.setScalar(0.6 + 0.4 * easeOut(k)); DANGERF.scale.copy(DANGER.scale); DANGER.material.opacity = 0.85 * k * (0.75 + 0.25 * Math.sin(t * 5)); DANGERF.material.opacity = 0.07 * k;
      smoke(V(16, 38, -34), t, 10, 30, 3, '#b8b2a8', 0.55, 52, V(1, 0, 0.5), 0.15);
      project('tnt', V(MELT.x, 19, MELT.z)); project('homes', V(22, 7, 9));
    }],
    // ---- 13. and it went on: TNT purified here, day after day, 1915-1917 ----
    ['cont', 35.8, 38.22, t => {
      useSet('floor'); look(L.INDAY, { focus: V(0, 0, 0), size: 12 }); S.floor.userData.winMat.emissive.set('#c8d4e0'); S.floor.userData.winMat.emissiveIntensity = 1.2;
      path([[35.8, [6.9, 2.05, 3.9], [-1.5, 1.2, -1.0], 40], [38.22, [6.2, 1.95, 3.6], [-2.0, 1.2, -1.0], 40]], t);
      LIGHTS.slice(0, 3).forEach((l, i) => { l.position.set(POTS[i].x, 3.9, 2.2); l.color.set('#ffd8a0'); l.distance = 9; l.intensity = 6; });
      [[C.w2, 0, 0.6], [C.w4, 1, 1.9], [C.w1, 2, 3.1]].forEach(([P, i, ph]) => { place(P, V(POTS[i].x, 0, 0.0), Math.PI); stir(P, POTS[i], PADDLES[i], t, ph); blink(P, t, ph); steamUp(POTS[i], t, i + 3); });
      carry(C.w3, t, [[-6.8, 1.8], [2.5, 1.8], [3.6, 3.0]], 35.8, 1.0);
    }],
    // ---- 14. it became known as the Silvertown Explosion: rising over the wrecked riverside ----
    ['end', 38.22, 47.0, t => {
      useSet('sil'); const U = S.sil.userData; U.setState('ruin'); look(L.AFTER, { focus: V(0, 0, -15), size: 70, fog: ['#a49a8a', 60, 700] });
      path([[38.22, [-30, 7, 20], [2, 2, -16], 42], [43.6, [-50, 30, 44], [4, 0, -20], 40], [47.0, [-54, 35, 49], [4, 0, -20], 40]], t);
      smokeCol(V(4, 2, -21), t, 100, 70, 1.2, 9, '#6a625a', 93, V(0.5, 0, 0.25), 0.04); smokeCol(V(-17, 2, -21), t, 26, 40, 1, 5, '#787068', 97, V(0.5, 0, 0.25), 0.05);
      smoke(V(-22, 1, 8.5), t, 6, 14, 5, '#8a8278', 0.45, 98, V(0.6, 0, -0.2), 0.1); smoke(GASHOLDER.clone().add(V(0, 4, 0)), t, 10, 50, 20, '#6a6258', 0.4, 99, V(1, 0, 0.5), 0.05);
    }],
  ];
  // steam rising off a melt pot
  function steamUp(pot, t, seed) { for (let i = 0; i < 5; i++) { const u = mod(t * 0.35 + hsh(i, seed), 1); spr(false, pot.clone().add(V((hsh(i, seed + 1) - 0.5) * 0.8, 1.15 + u * 1.7, (hsh(i, seed + 2) - 0.5) * 0.8)), 0.6 + u, 0.6 + u, '#e8e4dc', 0.28 * Math.sin(Math.PI * u)); } }
  // carrying a crate along a route: arms forward and down under it
  function carry(P, t, pts, t0, speed) { const w = walkRoute(P, pts, t, t0, speed, { k: 0.6 }); arm(P, 0, -0.95, 0.18); arm(P, 1, -0.95, 0.18); P.root.updateMatrixWorld(true);
    CARRY.visible = true; CARRY.position.copy(P.root.localToWorld(V(0, 0.98, 0.46))); CARRY.rotation.set(0, P.root.rotation.y, 0); lookAt(P, CARRY.position.clone().add(V(0, 0, 0)), 0.15); blink(P, t, 0.3); return w; }

  const applyShot = (sh, t) => {
    CAST.forEach(P => { P.root.visible = false; P.root.scale.setScalar(1); P.root.rotation.order = 'XYZ'; });
    hideAll();
    sh[3](t);
    // faces: nobody but the narrator smiles or speaks; worry and shock once the fire starts
    const grim = { hook: t > 2.1, sky: true, fire: true, boom: true, window: t > 22.4, after: true }[sh[0]];
    CAST.forEach(P => { if (P === C.nar || !P.root.visible) return; (grim && P !== C.nurse ? frown : neutral)(P); });
    finish();
    if (window.CAM) cam(V(...window.CAM[0]), V(...window.CAM[1]), window.CAM[2] || 40);
    sky.position.copy(camera.position);
  };
  window.renderFrame = tIn => {
    const t = Math.min(tIn, DURATION - 1 / FPS);
    const i = SHOTS.findIndex(s => t >= s[1] && t < s[2]), sh = SHOTS[Math.max(0, i)];
    const hard = ['sky', 'boom', 'houses', 'window', 'map'].includes(sh[0]);   // hard cuts in the blast sequence
    const prevShot = !hard && i > 0 && t < sh[1] + DISSOLVE ? SHOTS[i - 1] : null;
    if (prevShot) { applyShot(prevShot, t); composer.render(); prevCtx.clearRect(0, 0, 1080, 1920); prevCtx.drawImage(renderer.domElement, 0, 0); prevCanvas.style.opacity = 1 - ease(range(t, sh[1], sh[1] + DISSOLVE)); }
    else prevCanvas.style.opacity = 0;
    applyShot(sh, t);
    composer.render();
    updateOverlay(t, PINOUT);
  };
  window.DBG = { S, C, camera, SHOTS, PROPS, CROWD: [] };
  window.overlayEvents = overlayEvents;
  window.DURATION = DURATION;
  window.renderFrame(0);
  window.ready = true;
}
init().catch(e => { console.error(e); window.initError = String(e && e.stack || e); });
