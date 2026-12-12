// Spain's ghost airport (Ciudad Real, 2008-2015): vertical low-poly documentary Short. Every frame is a pure function of time.
import { THREE, clamp, lerp, range, ease, easeOut, easeInOut, rng, V, mat, mesh, rbox, box, cyl, at, createRenderer, mergeGeometries } from './engine.js';
import { makeBlocky, rest, arm, talk, blink, brows, walk, resetLegs, frown, neutral, sit } from './blocky.js';
import { makeJet, AXIS_Y } from './plane.js';
import { buildWorld, buildAuction, makeCar, hardHat, suitcase, T, RWY, STAND, ridgeH, canvasTex } from './sets.js';
import { initOverlay, updateOverlay, setCaptions, overlayEvents } from './overlay.js';

const FPS = 30, DURATION = 47.0, DISSOLVE = 0.3;
const q = new URLSearchParams(location.search);
const { renderer, scene, camera, composer, camSet } = createRenderer({ ao: q.get('ao') !== '0', fov: 40 });
document.getElementById('stage').prepend(renderer.domElement);
const prevCanvas = document.getElementById('prev'), prevCtx = prevCanvas.getContext('2d');

let AMP = [];
const amp = t => AMP[Math.min(AMP.length - 1, Math.max(0, Math.round(t * FPS)))] || 0;
const P3 = (o, x, y, z) => V(o.x + x, o.y + y, o.z + z);
const keys = (K, t) => { if (t <= K[0][0]) return K[0][1]; for (let i = 0; i < K.length - 1; i++) { const [a, va] = K[i], [b, vb] = K[i + 1]; if (t < b) return lerp(va, vb, easeInOut((t - a) / (b - a))); } return K[K.length - 1][1]; };

async function init() {
  for (const f of ['600 40px "Cormorant Garamond"', 'italic 600 40px "Cormorant Garamond"', 'italic 500 40px "Cormorant Garamond"', '500 40px "Cormorant Garamond"', '700 40px "Playfair Display"', '800 40px "Playfair Display"']) await document.fonts.load(f);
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
    uniforms: { top: { value: new THREE.Color('#000') }, mid: { value: new THREE.Color('#000') }, bottom: { value: new THREE.Color('#000') }, sun: { value: V(0, 1, 0) }, sunC: { value: new THREE.Color('#000') } },
    vertexShader: 'varying vec3 vp; void main(){ vp = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }',
    fragmentShader: 'uniform vec3 top; uniform vec3 mid; uniform vec3 bottom; uniform vec3 sun; uniform vec3 sunC; varying vec3 vp; void main(){ float y = vp.y; vec3 c = y > 0.0 ? mix(mid, top, smoothstep(0.0, 0.55, y)) : mix(mid, bottom, smoothstep(0.0, -0.3, y)); float s = max(0.0, dot(normalize(vp), normalize(sun))); c += sunC * (pow(s, 600.0) * 2.5 + pow(s, 12.0) * 0.35); gl_FragColor = vec4(c, 1.0); }' });
  const sky = new THREE.Mesh(new THREE.SphereGeometry(3000, 32, 16), skyMat); sky.renderOrder = -10; sky.frustumCulled = false; scene.add(sky);
  const env = ({ top = '#000', mid = '#000', bottom = '#000', fog = null, hemiC = ['#ffffff', '#444444', 0.5], keyC = ['#ffffff', 2], dir = V(0.4, 1, 0.3), focus = V(0, 0, 0), size = 10, exposure = 1, ao = true, near = 0.1, far = 400, sunC = '#000' }) => {
    camera.near = near; camera.far = far; camera.updateProjectionMatrix(); sky.scale.setScalar((far * 0.8) / 3000);
    skyMat.uniforms.top.value.set(top); skyMat.uniforms.mid.value.set(mid); skyMat.uniforms.bottom.value.set(bottom); skyMat.uniforms.sun.value.copy(dir).normalize(); skyMat.uniforms.sunC.value.set(sunC);
    if (fog) { if (!scene.fog) scene.fog = new THREE.Fog('#000', 1, 2); scene.fog.color.set(fog[0]); scene.fog.near = fog[1]; scene.fog.far = fog[2]; } else scene.fog = null;
    hemi.color.set(hemiC[0]); hemi.groundColor.set(hemiC[1]); hemi.intensity = hemiC[2];
    key.color.set(keyC[0]); key.intensity = keyC[1]; key.visible = keyC[1] > 0;
    key.target.position.copy(focus); key.position.copy(focus).addScaledVector(dir.clone().normalize(), 300);
    const c = key.shadow.camera; c.left = -size; c.right = size; c.top = size; c.bottom = -size; c.near = 1; c.far = 700; c.updateProjectionMatrix();
    renderer.toneMappingExposure = exposure;
    if (composer.aoPass) composer.aoPass.enabled = ao;
  };
  // the looks: a warm, dusty La Mancha day, golden hour and dusk
  const SUN = V(-0.55, 0.62, 0.56);
  const DAY = { top: '#86a7c2', mid: '#eadcbf', bottom: '#b9a57c', fog: ['#e3d3b2', 900, 8000], hemiC: ['#efe6d6', '#8a6c48', 0.95], keyC: ['#ffe3b6', 2.7], dir: SUN, exposure: 1.0, near: 0.5, far: 9000, sunC: '#fff2d8' };
  const day = o => env({ ...DAY, ...o });

  // ================= SETS =================
  const SETS = {};
  const mkSet = (name, pos) => { const g = new THREE.Group(); g.position.copy(pos); g.visible = false; scene.add(g); SETS[name] = g; return g; };
  const O = { world: V(0, 0, 0), auct: V(0, 0, -12000) };
  const W = buildWorld(mkSet('world', O.world));
  const AU = buildAuction(mkSet('auct', O.auct));
  const jetA = makeJet({ reg: '', stripes: true }); jetA.G.scale.setScalar(0.62); jetA.G.rotation.order = 'YXZ'; SETS.world.add(jetA.G);
  const jetB = makeJet({ reg: '', stripes: true }); jetB.G.scale.setScalar(0.62); SETS.world.add(jetB.G);
  const car = makeCar('#a8473a'); SETS.world.add(car.g);
  // Spanish flags for opening day
  const flagTex = canvasTex(256, 170, (g, w, h) => { g.fillStyle = '#ad1519'; g.fillRect(0, 0, w, h); g.fillStyle = '#f1bf00'; g.fillRect(0, h * 0.25, w, h * 0.5); });
  const FLAGS = [-15, -9, 9, 15].map(x => { const g = at(new THREE.Group(), x, 0, 29.6, SETS.world); at(mesh(cyl(0.06, 0.08, 8, 8), mat('#d8d8d4', { rough: 0.3, metal: 0.6 })), 0, 4, 0, g);
    const fg = new THREE.PlaneGeometry(2.4, 1.6, 14, 8); fg.translate(1.2, 0, 0); const fm = new THREE.MeshStandardMaterial({ map: flagTex, roughness: 0.85, side: THREE.DoubleSide });
    const f = at(mesh(fg, fm), 0.05, 7.1, 0, g); f.userData.base = fg.attributes.position.array.slice(); return { g, f }; });
  const waveFlags = t => FLAGS.forEach(({ f }, k) => { const p = f.geometry.attributes.position, b = f.userData.base; for (let i = 0; i < p.count; i++) { const x = b[i * 3], y = b[i * 3 + 1]; p.setZ(i, Math.sin(x * 2.2 - t * 6 + k) * 0.16 * (x / 2.4)); p.setY(i, y - (x / 2.4) * 0.12); } p.needsUpdate = true; f.geometry.computeVertexNormals(); });
  // ribbon (two halves hinged at the stanchions) and the stanchions
  const ribM = mat('#c0262c', { rough: 0.5 });
  const RIB = [-1, 1].map(s => { const g = at(new THREE.Group(), s * 2.5, 1.02, 26.6, SETS.world); at(mesh(box(2.5, 0.09, 0.012), ribM), -s * 1.25, 0, 0, g); return g; });
  const bow = at(new THREE.Group(), 0, 1.02, 26.6, SETS.world); for (const s of [-1, 1]) { const l = at(mesh(new THREE.TorusGeometry(0.09, 0.03, 6, 12), ribM), s * 0.1, 0, 0, bow); l.scale.y = 0.6; }
  const STAN = [-1, 1].map(s => { const g = at(new THREE.Group(), s * 2.5, 0, 26.6, SETS.world); const gold = mat('#c9a640', { rough: 0.3, metal: 0.7 }); at(mesh(cyl(0.035, 0.035, 1.0, 8), gold), 0, 0.5, 0, g); at(mesh(cyl(0.18, 0.2, 0.05, 12), gold), 0, 0.025, 0, g); at(mesh(new THREE.SphereGeometry(0.06, 10, 8), gold), 0, 1.04, 0, g); return g; });
  const scissors = new THREE.Group(); { const gold = mat('#d2ae48', { rough: 0.3, metal: 0.75 }), blade = mat('#d8dadc', { rough: 0.2, metal: 0.8 }); for (const s of [-1, 1]) { const h = at(new THREE.Group(), 0, 0, 0, scissors); h.userData.s = s; at(mesh(new THREE.TorusGeometry(0.05, 0.012, 6, 12), gold), s * 0.04, -0.02, 0, h); at(mesh(box(0.025, 0.012, 0.32), blade), 0, 0, 0.2, h); } scene.add(scissors); }
  // confetti, tumbleweed, dust motes, chain + padlock + sign
  const CONF = new THREE.InstancedMesh(new THREE.PlaneGeometry(0.07, 0.045), new THREE.MeshStandardMaterial({ side: THREE.DoubleSide, roughness: 0.6 }), 220); CONF.castShadow = false; CONF.frustumCulled = false; scene.add(CONF);
  { const c = new THREE.Color(), R = rng(9); for (let i = 0; i < 220; i++) { c.set(['#c0262c', '#f1bf00', '#f4ecdc', '#e8a33a'][Math.floor(R() * 4)]); CONF.setColorAt(i, c); } }
  const tumble = new THREE.Group(); { const R = rng(12), geos = []; for (let i = 0; i < 70; i++) { const g = new THREE.CylinderGeometry(0.012, 0.012, 0.35 + R() * 0.3, 4); g.rotateX(R() * 3); g.rotateZ(R() * 3); const d = V(R() - 0.5, R() - 0.5, R() - 0.5).normalize().multiplyScalar(0.12 + R() * 0.28); g.translate(d.x, d.y, d.z); geos.push(g); } at(mesh(mergeGeometries(geos), mat('#8a6a40', { rough: 1 })), 0, 0, 0, tumble); scene.add(tumble); }
  const dustTex = (() => { const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d'), gr = g.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, 'rgba(255,255,255,0.9)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c); })();
  const MOTES = Array.from({ length: 70 }, () => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: dustTex, color: '#fff1d6', transparent: true, depthWrite: false, opacity: 0.5 })); s.userData.noAO = true; s.visible = false; scene.add(s); return s; });
  const PUFF = Array.from({ length: 24 }, () => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: dustTex, color: '#c8a77a', transparent: true, depthWrite: false })); s.userData.noAO = true; s.visible = false; scene.add(s); return s; });
  const chain = new THREE.Group(); { const steelM = mat('#8d9196', { rough: 0.35, metal: 0.8 }); for (let i = 0; i < 26; i++) { const a = (i / 26) * Math.PI * 2; const l = at(mesh(new THREE.TorusGeometry(0.028, 0.008, 5, 10), steelM), Math.cos(a) * 0.5, 1.12 + Math.sin(a * 2) * 0.03, Math.sin(a) * 0.09, chain); l.rotation.y = -a + Math.PI / 2; l.rotation.x = i % 2 ? Math.PI / 2 : 0; }
    for (let i = 0; i < 4; i++) { const l = at(mesh(new THREE.TorusGeometry(0.028, 0.008, 5, 10), steelM), 0.04, 1.04 - i * 0.045, 0.1, chain); l.rotation.y = i % 2 ? Math.PI / 2 : 0; } }
  const padlock = at(new THREE.Group(), 0.04, 0.83, 0.1, chain); at(mesh(rbox(0.09, 0.1, 0.04, 0.012), mat('#b8963c', { rough: 0.3, metal: 0.8 })), 0, 0, 0, padlock); const shackle = at(mesh(new THREE.TorusGeometry(0.03, 0.008, 6, 12, Math.PI), mat('#c9ccd0', { rough: 0.3, metal: 0.8 })), 0, 0.05, 0, padlock);
  const signTex = canvasTex(320, 160, (g, w, h) => { g.fillStyle = '#f7f1e3'; g.fillRect(0, 0, w, h); g.strokeStyle = '#a3262a'; g.lineWidth = 10; g.strokeRect(6, 6, w - 12, h - 12); g.fillStyle = '#a3262a'; g.font = '800 70px "Playfair Display"'; g.textAlign = 'center'; g.fillText('CERRADO', w / 2, 102); });
  const closedSign = at(new THREE.Group(), 0, 1.08, 0.1, chain); at(mesh(new THREE.PlaneGeometry(0.56, 0.28), new THREE.MeshStandardMaterial({ map: signTex, roughness: 0.7, side: THREE.DoubleSide }), { cast: false }), 0, -0.3, 0.01, closedSign);
  for (const s of [-1, 1]) { const st = at(mesh(cyl(0.004, 0.004, 0.2, 3), mat('#333'), { cast: false }), s * 0.18, -0.1, 0.01, closedSign); st.rotation.z = s * 0.9; }
  chain.position.set(0, 0, T.z1 + 3.18); SETS.world.add(chain);

  // ================= CAST =================
  const NAR = makeBlocky({ skin: '#f1caa6', hair: 'curly', hairColor: '#6b4124', browColor: '#4a2c18', shirt: '#161616', sleeves: 'short', pants: '#33425e', shoes: '#f0f0f0', seed: 11 });
  const SKIN = ['#f1caa6', '#eac096', '#e3b58c', '#f3d1b3', '#d9a77c', '#c68e62', '#e8bc92', '#a8714b', '#8d5a3b'];
  const HAIR = ['short', 'side', 'bob', 'long', 'short', 'bald', 'side', 'bob', 'curly', 'afro'];
  const SHIRT = ['#3d5a80', '#9a8f7a', '#6b4f4f', '#2f4f4f', '#c9c1b0', '#5b6b8c', '#8a3b3b', '#4e6b4e', '#7a6a9a', '#d8d2c4', '#344055', '#a0785a', '#b8863b', '#e0d6c2'];
  const PANTS = ['#2f3d57', '#3b3b3b', '#4a4238', '#22303f', '#5a4a3a', '#6a6a60'];
  const person = (seed, o = {}) => { const r = rng(seed * 97 + 3); const hair = HAIR[Math.floor(r() * HAIR.length)]; const old = r() < 0.16;
    return makeBlocky({ seed, skin: SKIN[Math.floor(r() * SKIN.length)], hair, hairColor: old ? '#b9b4ac' : (r() < 0.8 ? '#17120f' : '#5a3a22'), shirt: SHIRT[Math.floor(r() * SHIRT.length)], sleeves: r() < 0.5 ? 'long' : 'short', pants: PANTS[Math.floor(r() * PANTS.length)], shoes: r() < 0.5 ? '#2a2a2a' : '#e6e6e6', glasses: r() < 0.2, jacket: r() < 0.25 ? SHIRT[Math.floor(r() * SHIRT.length)] : null, ...o }); };
  const CAST = [];
  const add = P => { scene.add(P.root); CAST.push(P); P.root.visible = false; return P; };
  add(NAR);
  const CROWD = Array.from({ length: 26 }, (_, i) => add(person(200 + i)));
  const CASES = CROWD.map((P, i) => { const s = suitcase(['#2b3a55', '#8a2f2f', '#3b3b3b', '#c9a640', '#4e6b4e', '#5a4a6a', '#1f1f1f'][i % 7]); P.hands[1].add(s); s.visible = false; return s; });
  const WORK = [0, 1, 2, 3, 4, 5].map(i => { const P = add(makeBlocky({ seed: 300 + i, skin: SKIN[(i * 4 + 1) % SKIN.length], hair: ['short', 'bald', 'short', 'side', 'short', 'bald'][i], hairColor: '#17120f', shirt: ['#3d5a80', '#d8d2c4', '#2f4f4f', '#6b4f4f', '#4e6b4e', '#9a8f7a'][i], sleeves: 'long', pants: ['#3b3b3b', '#4a4238', '#22303f', '#3b3b3b', '#4a4238', '#22303f'][i], shoes: '#3a2a1e', hivis: i % 2 ? '#e8742a' : '#d6f03a' })); P.head.add(hardHat(i % 3 ? '#f2c230' : '#f4f1ea')); return P; });
  const OFFI = [
    makeBlocky({ seed: 401, skin: '#e3b58c', hair: 'grey', hairColor: '#b9b4ac', suit: '#262a33', shirt: '#262a33', tie: '#a3262a', sleeves: 'long', pants: '#262a33', shoes: '#111', glasses: true }),
    makeBlocky({ seed: 402, skin: '#f1caa6', hair: 'bob', hairColor: '#2a1d14', suit: '#3a2f3a', shirt: '#3a2f3a', sleeves: 'long', pants: '#3a2f3a', shoes: '#111' }),
    makeBlocky({ seed: 403, skin: '#d9a77c', hair: 'short', hairColor: '#141010', suit: '#2f3440', shirt: '#2f3440', tie: '#1f2d55', sleeves: 'long', pants: '#2f3440', shoes: '#111', mustache: true }),
  ].map(add);
  const AGENTS = [0, 1, 2].map(i => add(makeBlocky({ seed: 450 + i, skin: ['#e8bc92', '#c68e62', '#f3d1b3'][i], hair: ['bob', 'short', 'long'][i], hairColor: '#17120f', shirt: '#2a3a5c', uniform: '#2a3a5c', sleeves: 'long', pants: '#2a3a5c', shoes: '#151515' })));
  const BIDDER = add(makeBlocky({ seed: 480, skin: '#d9a77c', hair: 'short', hairColor: '#17120f', shirt: '#5b6b8c', jacket: '#344055', sleeves: 'long', pants: '#3b3b3b', shoes: '#2a2a2a' }));
  const AUC = add(makeBlocky({ seed: 470, skin: '#eac096', hair: 'grey', hairColor: '#c2bdb5', suit: '#3b2e26', shirt: '#3b2e26', tie: '#7a1f24', sleeves: 'long', pants: '#3b2e26', shoes: '#111', glasses: true, mustache: 'wide' }));

  // ================= HELPERS =================
  const show = (...names) => { for (const k in SETS) SETS[k].visible = names.includes(k); };
  const place = (P, pos, yaw = 0) => { if (P.root.parent !== scene) scene.add(P.root); P.root.visible = true; P.root.position.copy(pos); P.root.rotation.set(0, yaw, 0); rest(P); resetLegs(P); P.body.position.z = 0; };
  const pointArm = (P, i, target) => { P.root.updateMatrixWorld(true); const sh = P.arms[i].sh, local = P.body.worldToLocal(target.clone()).sub(sh.position), d = local.length(); local.normalize(); sh.rotation.set(Math.atan2(-local.z, -local.y), 0, Math.asin(clamp(local.x, -1, 1))); return d; };
  const lookAt = (P, target, k = 1) => { P.root.updateMatrixWorld(true); const l = P.body.worldToLocal(target.clone()); const hp = P.neck.position; P.neck.rotation.y = clamp(Math.atan2(l.x - hp.x, l.z - hp.z), -1.1, 1.1) * k; P.neck.rotation.x = clamp(-Math.atan2(l.y - hp.y - 0.25, Math.hypot(l.x - hp.x, l.z - hp.z)), -0.5, 0.5) * k; };
  const say = (P, t) => talk(P, amp(t));
  const clap = (P, t, k = 1, ph = 0) => { const c = Math.max(0, Math.sin(t * 15 + ph)); arm(P, 0, -1.2 * k, (0.2 - 0.32 * c) * k); arm(P, 1, -1.2 * k, (0.2 - 0.32 * c) * k); };
  // walk a polyline (points carry their own height, e.g. up the airstairs); s = metres walked
  const walkPath = (P, pts, s) => {
    let i = 0, left = Math.max(0, s); while (i < pts.length - 2 && left > pts[i].distanceTo(pts[i + 1])) { left -= pts[i].distanceTo(pts[i + 1]); i++; }
    const a = pts[i], b = pts[i + 1], d = a.distanceTo(b), k = clamp(left / d), pos = a.clone().lerp(b, k);
    P.root.position.copy(pos); P.root.rotation.y = Math.atan2(b.x - a.x, b.z - a.z);
    const total = pts.reduce((acc, p, j) => (j ? acc + p.distanceTo(pts[j - 1]) : 0), 0);
    if (s > 0 && s < total) walk(P, (s / 0.62) * Math.PI, Math.min(1, s * 2, (total - s) * 2)); return s >= total;
  };
  const cam = (pos, tgt, fov = 40) => camSet(pos, tgt, fov);
  const path = (K, t, o) => {
    const n = K.length; let i = 0; while (i < n - 2 && t >= K[i + 1][0]) i++;
    const k0 = K[Math.max(0, i - 1)], k1 = K[i], k2 = K[Math.min(n - 1, i + 1)], k3 = K[Math.min(n - 1, i + 2)];
    let u = clamp((t - k1[0]) / (k2[0] - k1[0] || 1)); if (n === 2) u = lerp(u, easeInOut(u), 0.7); else if (i === 0) u = lerp(u, u * u * (2 - u), 0.6); else if (i === n - 2) u = lerp(u, 1 - (1 - u) * (1 - u) * (1 + u), 0.6);
    const cr = (a, b, c, d) => { const u2 = u * u, u3 = u2 * u; return 0.5 * (2 * b + (-a + c) * u + (2 * a - 5 * b + 4 * c - d) * u2 + (-a + 3 * b - 3 * c + d) * u3); };
    const v = j => [0, 1, 2].map(c => cr(k0[j][c], k1[j][c], k2[j][c], k3[j][c]));
    cam(P3(o, ...v(1)), P3(o, ...v(2)), lerp(k1[3] ?? 40, k2[3] ?? 40, u));
  };
  const hideFX = () => { CONF.visible = false; tumble.visible = false; MOTES.forEach(s => s.visible = false); PUFF.forEach(s => s.visible = false); scissors.visible = false; chain.visible = false; car.g.visible = false; jetA.G.visible = false; jetB.G.visible = false;
    RIB.forEach(r => r.visible = false); bow.visible = false; STAN.forEach(s => s.visible = false); FLAGS.forEach(f => f.g.visible = false); CASES.forEach(c => c.visible = false);
    W.cons.visible = false; W.built.visible = true; W.paving.visible = true; W.closedSigns.visible = true; W.stairs.visible = false; W.boardScreen.material.map = W.board;
    W.lightBanks.forEach(b => { b.lm.emissiveIntensity = 1.6; b.pl.intensity = 0; });
    if (AU.paddle.parent !== SETS.auct) SETS.auct.add(AU.paddle); if (AU.gavel.parent !== SETS.auct) SETS.auct.add(AU.gavel); AU.paddle.visible = false; AU.gavel.visible = false; AU.lamp.intensity = 0; };
  const lights = (k, pl = 0) => W.lightBanks.forEach(b => { b.lm.emissiveIntensity = 1.6 * k; b.pl.intensity = pl * k; });
  const parkJet = (J, x, z, yaw = 0) => { J.G.visible = true; J.G.position.set(x, 0, z); J.G.rotation.set(0, yaw, 0); J.setGear(1); J.setLights(0, { windows: 0 }); };
  const STAND_DOOR = V(STAND.x + 3.11 * 0.62, (AXIS_Y + 0.2 - 0.95) * 0.62, STAND.z + 22.4 * 0.62);
  const stairsAt = () => { W.stairs.visible = true; W.stairs.position.set(STAND_DOOR.x + 0.6 + 2.2, 0, STAND_DOOR.z); W.stairs.rotation.set(0, Math.PI / 2, 0); W.stairs.scale.set(1, STAND_DOOR.y / 3.08, 1); };
  // dream crowd: lanes through the check-in hall (x from -62 to -10)
  const LANES = []; { const R = rng(31); const zs = [1.6, 3.2, 4.8, 6.4, 8.2, 10.0, 11.8, 16.6, 18.4];
    for (let i = 0; i < 20; i++) { const lane = zs[i % zs.length], dir = (i % zs.length) % 2 ? 1 : -1; LANES.push({ z: lane + (R() - 0.5) * 0.3, dir, v: 1.15 + R() * 0.35, x0: -60 + ((i * 13.7) % 46) + Math.floor(i / zs.length) * 5, ph: R() * 6 }); } }
  const QUEUE = [[-33.7, 0.4], [-33.6, 1.5], [-33.8, 2.6], [-27.9, 0.5], [-28.0, 1.6], [-22.1, 0.4]];

  // ================= SHOTS =================
  const SHOTS = [
    // ---- 1. 2007: the airport rises on the La Mancha plain ----
    ['build', 0, 3.0, t => {
      show('world'); W.cons.visible = true; W.built.visible = false; W.paving.visible = false;
      day({ focus: V(0, 0, 10), size: 170 });
      W.cranes[0].set(0.9 + 0.12 * t, 30 - 2 * t, 18 + 2 * Math.sin(t)); W.cranes[1].set(2.5 - 0.09 * t, 22 + 1.5 * t, 26);
      const tr = W.trucks[0]; tr.g.position.set(-150 + 9 * t, 0, 66); tr.g.rotation.y = Math.PI / 2;
      const mx = W.trucks[1]; mx.g.position.set(-24, 0, 30); mx.g.rotation.y = 0.2; mx.drum.rotation.z = t * 2.2;
      W.sparks.forEach((s, i) => { const f = Math.sin(t * 37 + i * 2.1) * Math.sin(t * 23 + i); s.visible = f > 0.2; s.material.opacity = f; });
      PUFF.forEach((p, i) => { const life = ((t * 0.7 + i / PUFF.length) % 1); p.visible = true; p.position.set(tr.g.position.x - 4 - life * 6, 0.8 + life * 3, 66 + (i % 3 - 1) * 1.2); const sc = 2 + life * 5; p.scale.set(sc, sc, 1); p.material.opacity = 0.35 * (1 - life); });
      const WK = [[-70, 0.5, 4, 1.2], [-58, 0.5, -12, -1.0], [-30, 0.5, 8, 0.8], [-140, 0, 58, 0.6], [-126, 0, 49, -0.7], [-10, 0, 34, 1.0]];
      WORK.forEach((P, i) => { const [x, y, z, d] = WK[i]; place(P, V(x + d * 1.1 * t, y, z), d > 0 ? Math.PI / 2 : -Math.PI / 2); walk(P, t * 6 + i, 1); });
      path([[0, [-205, 62, 235], [-10, 12, 0], 34], [3.0, [-150, 46, 172], [-6, 10, 0], 34]], t, O.world);
    }],
    // ---- 2. the plan: a terminal full of travellers ----
    ['dream', 3.0, 6.2, t => {
      show('world'); day({ focus: V(-30, 0, 4), size: 60, exposure: 0.98, hemiC: ['#f4ead8', '#9a7a52', 0.9] });
      lights(1, 140); parkJet(jetA, -54, -72); parkJet(jetB, 26, -72); W.closedSigns.visible = false;
      LANES.forEach((L, i) => { const P = CROWD[i], s = L.v * (t - 3.0) + 2; place(P, V(L.x0 + L.dir * s, 0, L.z), L.dir > 0 ? Math.PI / 2 : -Math.PI / 2); walk(P, (s / 0.62) * Math.PI + L.ph, 1); blink(P, t, i); if (i % 3 !== 2) { CASES[i].visible = true; arm(P, 1, 0.32, 0.14); } });
      QUEUE.forEach(([x, z], j) => { const P = CROWD[20 + j]; place(P, V(x, 0, z), Math.PI + (j % 2 ? 0.1 : -0.1)); blink(P, t, j * 0.7); P.neck.rotation.y = Math.sin(t * 0.8 + j) * 0.2; CASES[20 + j].visible = true; arm(P, 1, 0.1, 0.12); });
      [[-34.8, 0], [-29.0, 1], [-23.2, 2]].forEach(([x, k]) => { const P = AGENTS[k]; place(P, V(x, 0, -3.05), 0); blink(P, t, k); P.neck.rotation.y = Math.sin(t + k) * 0.15; arm(P, 0, -0.5, 0.06); talk(P, Math.max(0, Math.sin(t * 9 + k * 2)) * 0.5); });
      path([[3.0, [-12, 1.7, 15], [-32, 3.0, 0], 40], [6.2, [-15, 1.68, 13.6], [-33, 2.9, -0.3], 40]], t, O.world);
    }],
    // ---- 3. reality: nobody came ----
    ['empty', 6.2, 8.45, t => {
      show('world'); day({ focus: V(-25, 0, 6), size: 50, exposure: 1.02, hemiC: ['#dfe2e4', '#7a6a58', 0.85], keyC: ['#ffe8c4', 2.3] });
      lights(0); W.boardScreen.material.map = W.boardEmpty;
      place(NAR, V(-24, 0, 7), 0.25); say(NAR, t); blink(NAR, t, 0.4);
      NAR.neck.rotation.y = keys([[6.2, 0.55], [6.75, -0.6], [7.25, 0.05]], t);
      const sh = easeOut(range(t, 7.3, 7.6)) * (1 - 0.3 * range(t, 8.1, 8.45));
      arm(NAR, 0, -0.35 * sh, 0.06 + 0.55 * sh); arm(NAR, 1, -0.35 * sh, 0.06 + 0.55 * sh); brows(NAR, 0.9 * sh, 0);
      MOTES.forEach((m, i) => { const r = (i * 0.618) % 1, r2 = (i * 0.371) % 1; m.visible = true; m.position.set(-34 + r * 22, 0.5 + ((r2 * 5 + t * 0.12) % 5), 2 + ((i * 0.917) % 1) * 12); const sc = 0.025 + r2 * 0.03; m.scale.set(sc, sc, 1); m.material.opacity = 0.2; });
      path([[6.2, [-20.6, 1.65, 10.6], [-24, 1.25, 7], 42], [8.45, [-15.5, 3.9, 15.6], [-24, 1.6, 6.5], 42]], t, O.world);
    }],
    // ---- 4. December 2008: the finished airport on the plain, seen from the windmills ----
    ['aerial', 8.45, 11.05, t => {
      show('world'); day({ focus: V(-60, 30, 1500), size: 220 });
      parkJet(jetA, STAND.x, STAND.z); stairsAt();
      W.mills.forEach((m, i) => { m.sails.rotation.z = t * 0.9 + i; });
      const C = window.AERIAL || [-55, 56, 1946, -10, -44, 0, 16];
      path([[8.45, [C[0], C[1], C[2]], [C[3], C[4], C[5]], C[6]], [11.05, [C[0] + 2, C[1] - 2, C[2] - 25], [C[3], C[4], C[5]], C[6]]], t, O.world);
    }],
    // ---- 5. opening day: the ribbon ----
    ['ribbon', 11.05, 14.1, t => {
      show('world'); day({ focus: V(0, 0, 27), size: 25 });
      FLAGS.forEach(f => f.g.visible = true); waveFlags(t);
      STAN.forEach(s => s.visible = true);
      const cut = 11.24, kk = range(t, cut, cut + 0.7);
      RIB.forEach((r, j) => { r.visible = true; const s = j ? 1 : -1; r.rotation.set(0, 0, t < cut ? 0 : s * -(1.25 * easeOut(kk) - 0.12 * Math.sin(kk * 9) * (1 - kk)) * -1); });
      bow.visible = t < cut;
      // officials behind the ribbon; the one in the middle cuts it
      const OP = [[-1.45, 25.75, 0.15], [0.15, 25.85, 0], [1.65, 25.75, -0.15]];
      OFFI.forEach((P, i) => { const [x, z, yaw] = OP[i]; place(P, V(x, 0, z), yaw); blink(P, t, i); });
      const M = OFFI[1]; M.neck.rotation.x = t < cut + 0.3 ? 0.25 : 0;
      arm(M, 0, -1.05, 0.02); arm(M, 1, -0.55, -0.12); M.body.rotation.x = 0.06;
      M.root.updateMatrixWorld(true); scissors.visible = true; scissors.position.copy(M.hands[0].getWorldPosition(V(0, 0, 0))); scissors.rotation.set(0.25, 0, 0);
      const open = t < cut - 0.35 ? 0.35 : t < cut ? 0.35 * (1 - easeOut(range(t, cut - 0.12, cut))) : 0.05;
      scissors.children.forEach(h => { h.rotation.y = h.userData.s * open; });
      if (t > cut + 0.4) { clap(OFFI[0], t, easeOut(range(t, cut + 0.4, cut + 0.7)), 1); clap(OFFI[2], t, easeOut(range(t, cut + 0.5, cut + 0.8)), 2); }
      // crowd on both sides of the press gap
      const CP = [[-2.2, 29.3], [-3.3, 28.8], [-5.0, 29.3], [-6.3, 28.8], [-3.2, 30.4], [-4.7, 30.6], [2.3, 29.4], [3.4, 28.8], [5.2, 29.2], [3.4, 30.5], [4.9, 30.7], [6.4, 29.0]];
      CP.forEach(([x, z], i) => { const P = CROWD[i]; place(P, V(x, 0, z), Math.PI - x * 0.06); blink(P, t, i * 0.37); lookAt(P, V(0, 1.2, 26.4), 0.7); if (t > cut + 0.15) clap(P, t, easeOut(range(t, cut + 0.15 + (i % 4) * 0.06, cut + 0.45 + (i % 4) * 0.06)), i * 1.3); });
      // confetti
      const tc = 12.42; CONF.visible = t > tc; if (CONF.visible) { const m4 = new THREE.Matrix4(), qq = new THREE.Quaternion(), e = new THREE.Euler(); const s = t - tc;
        for (let i = 0; i < 220; i++) { const r1 = (i * 0.6180339) % 1, r2 = (i * 0.4142135) % 1, r3 = (i * 0.7320508) % 1; const up = Math.max(0, 1 - s / 0.35);
          const x = (r1 - 0.5) * 9 + Math.sin(s * 2 + i) * 0.25, z = 25.2 + r2 * 5.5, y = 3.6 + r3 * 2.2 + up * 1.2 * (1 - up) - s * (0.75 + r3 * 0.35);
          e.set(s * (4 + r1 * 5), s * (3 + r2 * 4), r3 * 6); qq.setFromEuler(e); m4.compose(V(x, Math.max(0.02, y), z), qq, V(1, 1, 1)); CONF.setMatrixAt(i, m4); } CONF.instanceMatrix.needsUpdate = true; }
      path([[11.05, [0.6, 2.3, 42], [0, 1.15, 26], 36], [14.1, [0.45, 2.15, 39.5], [0, 1.2, 26], 36]], t, O.world);
    }],
    // ---- 6. a 4 km runway ----
    ['runway', 14.1, 16.1, t => {
      show('world'); const s = t - 14.1, x = RWY.x0 - 60 + 135 * s + 6 * s * s;
      day({ focus: V(x + 300, 0, RWY.z), size: 420 });
      cam(V(x, 8 + 4.5 * s, RWY.z + 9 - 1.5 * s), V(x + 520, 0, RWY.z + 2), 46);
    }],
    // ---- 7. a terminal for millions ----
    ['hall', 16.1, 19.25, t => {
      show('world'); day({ focus: V(30, 0, 0), size: 95, exposure: 1.06, hemiC: ['#efe6d6', '#8a6c48', 1.0] });
      lights(0.6, 120); parkJet(jetA, STAND.x, STAND.z);
      const s = t - 16.1;
      [[0, 52, 6, -1], [1, 46, 6.8, -1]].forEach(([k, x0, z, d]) => { const P = CROWD[k]; place(P, V(x0 + d * 1.2 * s, 0, z), -Math.PI / 2); walk(P, s * 1.2 / 0.62 * Math.PI, 1); CASES[k].visible = true; arm(P, 1, 0.3, 0.14); });
      place(AGENTS[0], V(-28.7, 0, -3.05), 0); blink(AGENTS[0], t);
      path([[16.1, [104, 11.8, 18.5], [-20, 2.4, -6], 40], [19.25, [95, 8.6, 18], [-26, 2.2, -7], 40]], t, O.world);
    }],
    // ---- 8. "But there was one problem." ----
    ['narr1', 19.25, 21.3, t => {
      show('world'); day({ focus: V(-30, 0, -18), size: 22, exposure: 1.04 });
      lights(0); parkJet(jetA, STAND.x, STAND.z); stairsAt();
      place(NAR, V(-30, 0, -20.2), 0.08); say(NAR, t); blink(NAR, t, 0.2);
      const up = easeOut(range(t, 19.8, 20.08)) * (1 - easeInOut(range(t, 20.85, 21.25)));
      arm(NAR, 0, lerp(0.02, -2.75, up), lerp(0.06, 0.32, up)); arm(NAR, 1, -0.06, 0.07);
      brows(NAR, up * 0.8, 0); if (t > 20.3 && amp(t) < 0.06) frown(NAR);
      NAR.neck.rotation.z = up * -0.06;
      path([[19.25, [-29.2, 1.72, -15.3], [-30, 1.4, -20.2], 42], [21.3, [-29.4, 1.68, -16.2], [-30, 1.45, -20.2], 42]], t, O.world);
    }],
    // ---- 9. almost nobody wanted to fly there ----
    ['desk', 21.3, 23.55, t => {
      show('world'); day({ focus: V(-29, 0, -2), size: 18, exposure: 1.02 });
      lights(0);
      const A = AGENTS[0]; place(A, V(-28.7, 0, -2.85), 0); A.body.rotation.x = 0.28; arm(A, 0, -1.25, -0.08); arm(A, 1, -1.25, -0.08);
      blink(A, t * 0.6, 0.5); A.neck.rotation.z = 0.2 + Math.sin(t * 0.6) * 0.03; A.neck.rotation.x = -0.18;
      const yawn = range(t, 22.25, 22.5) * (1 - range(t, 22.95, 23.2)); talk(A, yawn * 0.95); if (yawn > 0.2) for (const e of A.eyes) e.scale.y = 0.25;
      path([[21.3, [-31.8, 1.95, 2.6], [-28.6, 1.0, -2.4], 36], [23.55, [-31.2, 1.9, 2.1], [-28.6, 1.02, -2.4], 36]], t, O.world);
    }],
    // ---- 10. 2009-2011: a handful of passengers on a vast apron ----
    ['apron', 23.55, 28.35, t => {
      show('world'); day({ focus: V(105, 0, -60), size: 70 });
      parkJet(jetA, STAND.x, STAND.z); stairsAt();
      const foot = V(W.stairs.position.x + 2.6, 0, STAND_DOOR.z), top = V(W.stairs.position.x - 1.7, STAND_DOOR.y, STAND_DOOR.z), door = V(STAND_DOOR.x - 0.6, STAND_DOOR.y, STAND_DOOR.z);
      [[10, -7.5], [11, -4.0], [12, -1.0], [13, 1.8], [14, 4.4]].forEach(([k, s0], j) => {
        const P = CROWD[k]; const start = V(foot.x + 6 + j * 0.8, 0, foot.z + 26 + j * 2.5);
        const s = s0 + 1.35 * (t - 23.55) + 14; place(P, start, 0); CASES[k].visible = j % 2 === 0;
        const done = walkPath(P, [start, foot, top, door], s); if (done) P.root.visible = false; blink(P, t, j);
        if (CASES[k].visible) arm(P, 1, 0.3, 0.14);
      });
      path([[23.55, [140, 2.3, -36], [113, 2.6, -74], 46], [28.35, [136, 2.1, -41], [112, 2.6, -75], 46]], t, O.world);
    }],
    // ---- 11. airlines began leaving ----
    ['leave', 28.35, 29.5, t => {
      show('world'); const s = t - 28.35 + 0.5, x = -120 + 72 * s;
      day({ focus: V(x, 0, RWY.z), size: 80 });
      const rot = easeInOut(range(s, 0, 0.7)) * 0.17, lift = Math.max(0, s - 0.45);
      jetA.G.visible = true; jetA.G.position.set(x, lift * lift * 5 + lift * 3.5, RWY.z); jetA.G.rotation.set(-rot, Math.PI / 2, 0); jetA.setGear(1); jetA.setLights(t, { landing: 1, windows: 0 });
      cam(V(x - 70, 1.5, RWY.z + 64), V(x + 6, 3 + lift * 3, RWY.z), 32);
    }],
    // ---- 12. April 2012: chained shut, lights off ----
    ['close', 29.5, 33.05, t => {
      show('world');
      env({ top: '#3f4a6a', mid: '#e7a067', bottom: '#4a3628', fog: ['#c48a62', 300, 4500], hemiC: ['#9a8aa8', '#3a2a20', 0.42], keyC: ['#ff9d5a', 1.9], dir: V(-0.85, 0.2, 0.5), focus: V(0, 0, 26), size: 20, exposure: 1.05, near: 0.1, far: 9000, sunC: '#ffb070' });
      const offs = [31.94, 32.36, 32.08, 32.22];
      let nOn = 0; W.lightBanks.forEach((b, i) => { const on = t < offs[i] ? 1 : 0; nOn += on; b.lm.emissiveIntensity = 1.8 * on; b.pl.intensity = 700 * on; }); hemi.intensity = 0.25 + 0.25 * nOn / 4;
      chain.visible = true; const tl = 30.95; shackle.position.y = t < tl ? 0.075 : 0.05;
      closedSign.rotation.x = t < tl ? 0.15 : Math.sin((t - tl) * 7) * 0.22 * Math.exp(-(t - tl) * 1.4);
      const P = WORK[0];
      if (t < 31.45) { place(P, V(0.62, 0, 25.72), Math.PI + 0.9); P.root.updateMatrixWorld(true); const lk = padlock.getWorldPosition(V(0, 0, 0)); const wob = Math.sin(t * 9) * 0.03; pointArm(P, 0, lk.clone().add(V(0.05, 0.12 + wob, 0))); pointArm(P, 1, lk.clone().add(V(-0.1, 0.18 - wob, 0))); lookAt(P, lk, 0.8); P.body.rotation.x = 0.12; }
      else { const from = V(0.62, 0, 25.72), to = V(7, 0, 27.2); place(P, from, Math.PI + 0.9); walkTo(P, from, to, 31.6, 33.6, t); if (t < 31.6) { P.root.rotation.y = Math.PI + 0.9 + easeInOut(range(t, 31.45, 31.6)) * 0.85; } }
      blink(P, t);
      path([[29.5, [-0.9, 1.2, 30.2], [0.15, 0.85, 25.2], 36], [33.05, [-0.6, 1.15, 29.0], [0.15, 0.85, 25.2], 36]], t, O.world);
    }],
    // ---- 13. "But here's the craziest part." ----
    ['crazy', 33.05, 35.0, t => {
      show('world');
      env({ top: '#36405e', mid: '#d98f5d', bottom: '#4a3628', fog: ['#b88060', 300, 4500], hemiC: ['#9a8aa8', '#3a2a20', 0.6], keyC: ['#ff9a55', 1.8], dir: V(-0.85, 0.18, 0.5), focus: V(-6, 0, 28), size: 16, exposure: 1.08, near: 0.1, far: 9000, sunC: '#ffb070' });
      lights(0); chain.visible = true; closedSign.rotation.x = 0;
      place(NAR, V(-6, 0, 28.7), 0.06); say(NAR, t); blink(NAR, t, 0.6);
      const lean = easeInOut(range(t, 33.45, 33.8)); NAR.body.rotation.x = 0.13 * lean; brows(NAR, 0.95 * lean, 0);
      arm(NAR, 0, -0.55 * lean, 0.22 * lean + 0.06); arm(NAR, 1, -0.55 * lean, 0.22 * lean + 0.06);
      tumble.visible = true; const tx = -15 + 8.5 * (t - 33.05); tumble.position.set(tx, 0.4 + Math.abs(Math.sin(tx * 1.3)) * 0.12, 25.6); tumble.rotation.set(0, 0, -tx / 0.4);
      path([[33.05, [-5.35, 1.6, 32.7], [-6, 1.48, 28.7], 40], [35.0, [-5.7, 1.56, 31.9], [-6, 1.5, 28.7], 40]], t, O.world);
    }],
    // ---- 14. July 2015: the court auction ----
    ['auction', 35.0, 38.2, t => {
      show('auct'); const o = O.auct;
      env({ hemiC: ['#efe2cc', '#5a3a24', 0.8], keyC: ['#ffe2b0', 2.0], dir: V(-1, 0.5, 0.2), focus: P3(o, 0, 0, -1), size: 10, exposure: 1.06 });
      AU.lamp.intensity = 40; auctionCast(t, o);
      path([[35.0, [-2.1, 1.55, -0.54], [-3.33, 1.5, -3.92], 36], [36.6, [-0.9, 2.3, 2.2], [-1.2, 1.45, -4.0], 40], [38.2, [1.6, 2.3, 4.6], [-0.4, 1.4, -3.8], 40]], t, o);
    }],
    // ---- 15. the only bid: 10,000 euros ----
    ['gavel', 38.2, 40.65, t => {
      show('auct'); const o = O.auct;
      env({ hemiC: ['#efe2cc', '#5a3a24', 0.8], keyC: ['#ffe2b0', 2.0], dir: V(-1, 0.5, 0.2), focus: P3(o, 0, 0, -3), size: 7, exposure: 1.06 });
      AU.lamp.intensity = 40; auctionCast(t, o);
      path([[38.2, [0.2, 1.9, 1.8], [1.2, 1.8, -1.7], 44], [38.85, [0.25, 1.88, 1.5], [1.2, 1.85, -1.7], 44], [39.3, [0.55, 1.7, 0.0], [-0.05, 1.62, -4.9], 38], [40.65, [0.5, 1.68, -0.5], [-0.05, 1.62, -4.9], 35]], t, o);
    }],
    // ---- 16. built for millions, worth less than some cars ----
    ['car', 40.65, DURATION, t => {
      show('world');
      env({ top: '#7896b8', mid: '#f0c07c', bottom: '#8a6a48', fog: ['#e6b67c', 700, 7000], hemiC: ['#f0dcc0', '#7a5a3a', 0.9], keyC: ['#ffc27a', 2.6], dir: V(-0.72, 0.3, 0.62), focus: V(-20, 0, 72), size: t < 42.6 ? 160 : 14, exposure: 1.02, near: 0.3, far: 9000, sunC: '#ffd090' });
      lights(0); chain.visible = true;
      car.g.visible = true; car.g.position.set(-22.4, 0, 73.6); car.g.rotation.set(0, 0.12, 0);
      place(NAR, V(-20.3, 0, 74.6), 0.22); say(NAR, t); blink(NAR, t, 0.8);
      const pt = easeOut(range(t, 41.0, 41.4)) * (1 - easeInOut(range(t, 42.2, 42.6)));
      const pc = easeOut(range(t, 43.35, 43.7));
      NAR.root.updateMatrixWorld(true);
      if (pt > 0.01) { pointArm(NAR, 1, V(-14, 6, 10)); const a = NAR.arms[1].sh.rotation; a.x *= pt; a.z = lerp(0.06, a.z, pt); lookAt(NAR, V(-10, 6, 10), 0.6 * pt); } else arm(NAR, 1, -0.05, 0.07);
      if (pc > 0.01) { pointArm(NAR, 0, V(-21.7, 1.25, 75.3)); const a = NAR.arms[0].sh.rotation; a.x *= pc; a.z = lerp(0.06, a.z, pc); NAR.neck.rotation.y = lerp(NAR.neck.rotation.y, -0.35, pc * (1 - range(t, 44.4, 44.9))); } else arm(NAR, 0, -0.05, 0.07);
      brows(NAR, 0.5 * pc, 0);
      // one eased swoop from the sky down to the car (lands at rest at 44.9), then a slow drift
      const SW = 44.9;
      if (t < SW) path([[0, [-120, 92, 300], [-15, 5, 25], 40], [0.5, [-46, 22, 132], [-20, 2, 58], 40], [1, [-17.0, 1.75, 84.0], [-21.0, 1.25, 74.4], 40]], ease(clamp((t - 40.65) / (SW - 40.65))), O.world);
      else path([[SW, [-17.0, 1.75, 84.0], [-21.0, 1.25, 74.4], 40], [DURATION, [-16.8, 1.78, 84.8], [-21.0, 1.28, 74.4], 40]], t, O.world);
    }],
  ];
  function auctionCast(t, o) {
    // auctioneer with the gavel; bidders on the chairs; one raises paddle 7
    const A = AUC; place(A, P3(o, 0, 0.3, -4.88), 0); blink(A, t, 0.3);
    AU.gavel.visible = true; if (AU.gavel.parent !== A.hands[0]) A.hands[0].add(AU.gavel); AU.gavel.position.set(0, -0.02, 0.02); AU.gavel.rotation.set(0, Math.PI, 0);
    const g = keys([[35, 0.75], [38.95, 0.75], [39.35, 2.05], [39.58, 2.1], [39.72, 1.0], [39.84, 1.16], [40.0, 1.02]], t);
    arm(A, 0, -g, 0.02); arm(A, 1, -0.45, 0.1); A.body.rotation.x = 0.05 + (t > 39.6 && t < 39.9 ? 0.04 : 0);
    talk(A, t > 37.0 && t < 39.6 ? Math.max(0, Math.sin(t * 12) * Math.sin(t * 3.3)) * 0.8 : 0);
    lookAt(A, P3(o, 1.65, 1.2, -1.6), 0.5 * range(t, 38.6, 38.9));
    const BID = [[2, 0], [5, 0], [1, 1], [6, 1], [0, 2]];
    BID.forEach(([c, r], i) => { const P = i === 1 ? BIDDER : CROWD[16 + i], x = -3.85 + c * 1.1, z = -1.6 + r * 1.3; place(P, P3(o, x, 0, z - 0.05), Math.PI); sit(P, 0.5); blink(P, t, i * 0.6); arm(P, 0, -0.45, 0.02); arm(P, 1, -0.45, 0.02); lookAt(P, P3(o, 0, 1.6, -4.9), 0.8); });
    const B = BIDDER, up = easeOut(range(t, 38.62, 38.9)) * (1 - easeInOut(range(t, 40.1, 40.5)));
    AU.paddle.visible = true; if (AU.paddle.parent !== B.hands[1]) B.hands[1].add(AU.paddle); AU.paddle.position.set(0, -0.04, 0.03); AU.paddle.rotation.set(Math.PI, 0, 0);
    arm(B, 1, lerp(-0.45, -2.8, up), lerp(0.02, 0.12, up));
  }
  function walkTo(P, from, to, t0, t1, t) {
    const k = clamp((t - t0) / (t1 - t0)), d = from.distanceTo(to), s = d * (k < 0.15 ? (k * k) / 0.3 : k > 0.85 ? 1 - ((1 - k) * (1 - k)) / 0.3 : (k - 0.075) / 0.85);
    const dir = to.clone().sub(from).normalize(); P.root.position.copy(from.clone().addScaledVector(dir, clamp(s, 0, d))); if (k > 0) P.root.rotation.y = Math.atan2(dir.x, dir.z);
    if (k > 0 && k < 1) walk(P, (s / 0.62) * Math.PI, Math.min(1, Math.min(k, 1 - k) * 8));
  }

  // ================= RENDER =================
  const applyShot = (sh, t) => {
    CAST.forEach(P => { P.root.visible = false; if (P.root.parent !== scene) scene.add(P.root); });
    hideFX();
    sh[3](t);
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
    updateOverlay(t);
  };
  window.DBG = { W, AU, NAR, camera, SHOTS, jetA, CROWD, STAND_DOOR, ridgeH };
  window.overlayEvents = overlayEvents;
  window.DURATION = DURATION;
  window.renderFrame(0);
  window.ready = true;
}
init().catch(e => { console.error(e); window.initError = String(e && e.stack || e); });
