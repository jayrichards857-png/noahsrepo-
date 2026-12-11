// The Great Emu War (1932): vertical low-poly Short. Every frame is a pure function of time.
import { THREE, clamp, lerp, range, ease, easeOut, easeInOut, rng, V, lerpV, mat, mesh, rbox, box, cyl, at, skyDome, createRenderer } from './engine.js';
import { makeBlocky, rest, arm, talk, blink, brows, walk, groundSnap, resetLegs, frown, neutral } from './blocky.js';
import { makeHerd, beginHerd, addEmu, endHerd } from './emu.js';
import { buildFarm, FIELD, FENCE_Z, BREAK, DAM, TREES } from './farm.js';
import { makeTruck, TRAY_Y, makeLewis, makeBinoculars, makeMug, makeOffice } from './props.js';
import { updateOverlay, setCaptions, overlayEvents } from './overlay.js';

const FPS = 30, DURATION = 47.8, DISSOLVE = 0.28;
const q = new URLSearchParams(location.search);
const { renderer, scene, camera, composer, camSet } = createRenderer({ ao: q.get('ao') !== '0', fov: 40 });
document.getElementById('stage').prepend(renderer.domElement);
renderer.toneMappingExposure = 1.02;
const prevCanvas = document.getElementById('prev'), prevCtx = prevCanvas.getContext('2d');

let AMP = [], W = null;
const amp = t => AMP[Math.min(AMP.length - 1, Math.max(0, Math.round(t * FPS)))] || 0;
const bump = (t, c, w) => Math.max(0, 1 - Math.abs(t - c) / w);
const smoothKeys = (keys, t) => { // [[time, value]] -> smoothly eased value
  if (t <= keys[0][0]) return keys[0][1];
  for (let i = 0; i < keys.length - 1; i++) { const [a, va] = keys[i], [b, vb] = keys[i + 1]; if (t < b) return lerp(va, vb, easeInOut((t - a) / (b - a))); }
  return keys[keys.length - 1][1];
};

async function init() {
  await document.fonts.load('40px "Special Elite"'); await document.fonts.load('40px "Black Ops One"'); await document.fonts.ready;
  AMP = await (await fetch('amp.json')).json();
  setCaptions(await (await fetch('captions.json')).json());

  // ================= LIGHT & SKY =================
  const hemi = new THREE.HemisphereLight('#d2e2f4', '#a06c46', 0.95); scene.add(hemi);
  const sun = new THREE.DirectionalLight('#ffd7a8', 3.1); sun.castShadow = true;
  sun.shadow.mapSize.set(4096, 4096); sun.shadow.bias = -0.0003; sun.shadow.normalBias = 0.025; sun.shadow.radius = 3;
  scene.add(sun, sun.target);
  const SUN_DIR = V(-0.82, 0.36, 0.45).normalize();
  const setSun = (focus, size, dir = SUN_DIR) => {
    sun.target.position.copy(focus); sun.position.copy(focus).addScaledVector(dir, 90);
    const c = sun.shadow.camera; c.left = -size; c.right = size; c.top = size; c.bottom = -size; c.near = 1; c.far = 220; c.updateProjectionMatrix();
  };
  const sky = skyDome('#5f93d2', '#f8d3a2', 360); scene.add(sky);
  scene.fog = new THREE.Fog('#f0d2ab', 90, 340);
  const glowC = document.createElement('canvas'); glowC.width = glowC.height = 256;
  { const g = glowC.getContext('2d'), gr = g.createRadialGradient(128, 128, 0, 128, 128, 128); gr.addColorStop(0, 'rgba(255,250,225,1)'); gr.addColorStop(0.12, 'rgba(255,236,190,0.9)'); gr.addColorStop(0.4, 'rgba(255,200,140,0.25)'); gr.addColorStop(1, 'rgba(255,190,130,0)'); g.fillStyle = gr; g.fillRect(0, 0, 256, 256); }
  const glow = new THREE.Sprite(new THREE.SpriteMaterial({ map: new THREE.CanvasTexture(glowC), depthWrite: false, fog: false, transparent: true }));
  glow.scale.set(90, 90, 1); glow.userData.noAO = true; scene.add(glow);
  const clouds = new THREE.Group(); scene.add(clouds);
  { const R = rng(77), cm = mat('#fff7ee', { rough: 1 });
    for (let i = 0; i < 14; i++) { const a = R() * Math.PI * 2, d = 230 + R() * 60, c = at(new THREE.Group(), Math.cos(a) * d, 45 + R() * 35, Math.sin(a) * d, clouds);
      for (let k = 0; k < 5; k++) { const b = at(mesh(new THREE.IcosahedronGeometry(6 + R() * 6, 0), cm, { cast: false, receive: false }), (R() - 0.5) * 22, R() * 4, (R() - 0.5) * 10, c); b.scale.y = 0.55; } } }

  // ================= SETS, CAST, PROPS =================
  const F = buildFarm(scene), OF = makeOffice(scene);
  OF.drawPaper(false); let paperStamped = false;
  const herd = makeHerd(scene, 280);
  const KH = '#7f7652', PUT = '#6a6243';
  const NAR = makeBlocky({ skin: '#f1caa6', hair: 'curly', hairColor: '#6b4124', browColor: '#4a2c18', shirt: '#161616', sleeves: 'short', pants: '#33425e', shoes: '#f0f0f0', seed: 11 });
  const F1 = makeBlocky({ skin: '#e8b892', hair: 'short', hairColor: '#5a4030', shirt: '#c9d8e4', sleeves: 'rolled', pants: '#6b5640', shoes: '#3b2a1e', braces: '#5b3a22', hat: 'felt', hatColor: '#7a6448', mustache: true, seed: 21 });
  const F2 = makeBlocky({ skin: '#f0c6a0', hair: 'side', hairColor: '#2e241c', shirt: '#ebe4d2', sleeves: 'rolled', pants: '#4f5a3e', shoes: '#3b2a1e', vest: '#5a4a3a', hat: 'felt', hatColor: '#5a4a38', seed: 22 });
  const F3 = makeBlocky({ skin: '#dba882', hair: 'grey', hairColor: '#bdb8ae', shirt: '#8fa7bd', sleeves: 'long', pants: '#5e4b38', shoes: '#2e2018', braces: '#3a2a1e', hat: 'felt', hatColor: '#8a7a60', mustache: 'wide', seed: 23 });
  const MIN = makeBlocky({ skin: '#efc8a6', hair: 'grey', hairColor: '#cbc6be', suit: '#2c2f36', shirt: '#2c2f36', tie: '#7a1f24', sleeves: 'long', pants: '#2c2f36', shoes: '#151515', mustache: 'wide', seed: 31 });
  const S1 = makeBlocky({ skin: '#eec29d', hair: 'short', hairColor: '#3a2a1e', shirt: KH, tunic: true, sam: true, sleeves: 'long', pants: KH, puttees: PUT, shoes: '#4a2e1a', hat: 'slouch', hatColor: '#8a7d58', bandColor: '#6c6446', mustache: true, seed: 41 });
  const S2 = makeBlocky({ skin: '#f0c49e', hair: 'short', hairColor: '#4a3524', shirt: KH, tunic: true, sleeves: 'long', pants: KH, puttees: PUT, shoes: '#4a2e1a', hat: 'slouch', hatColor: '#8a7d58', bandColor: '#6c6446', seed: 42 });
  const S3 = makeBlocky({ skin: '#e2b089', hair: 'short', hairColor: '#2a2018', shirt: KH, tunic: true, sleeves: 'long', pants: KH, puttees: PUT, shoes: '#4a2e1a', hat: 'slouch', hatColor: '#8a7d58', bandColor: '#6c6446', seed: 43 });
  const CAST = [NAR, F1, F2, F3, MIN, S1, S2, S3];
  CAST.forEach(P => scene.add(P.root));
  const truck = makeTruck(); scene.add(truck.T);
  const gun = makeLewis(); scene.add(gun.G);
  const pole = mesh(cyl(0.035, 0.04, 1, 8), mat('#2b2e30', { rough: 0.5, metal: 0.5 })); scene.add(pole);
  const bino = makeBinoculars(); scene.add(bino);
  const mug = makeMug(); scene.add(mug);
  const ammo = mesh(rbox(0.58, 0.26, 0.32, 0.02), mat('#5a6147', { rough: 0.7 })); scene.add(ammo);
  // dust puffs and spent cases
  const dustTex = (() => { const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d'), gr = g.createRadialGradient(64, 64, 0, 64, 64, 64); gr.addColorStop(0, 'rgba(255,255,255,0.9)'); gr.addColorStop(0.5, 'rgba(255,255,255,0.35)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(c); })();
  const DUST = Array.from({ length: 140 }, () => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: dustTex, color: '#cfa27a', transparent: true, depthWrite: false })); s.userData.noAO = true; scene.add(s); return s; });
  let dustN = 0;
  const dust = (x, y, z, size, alpha, color = '#cfa27a') => { if (dustN >= DUST.length) return; const s = DUST[dustN++]; s.visible = true; s.position.set(x, y, z); s.scale.set(size, size, 1); s.material.opacity = alpha; s.material.color.set(color); };
  const CASES = Array.from({ length: 24 }, () => { const m = mesh(cyl(0.006, 0.006, 0.05, 6), mat('#c9a03e', { rough: 0.3, metal: 0.8 }), { cast: false }); scene.add(m); return m; });

  // ================= HELPERS =================
  const place = (P, parent, x, y, z, ry) => { if (P.root.parent !== parent) parent.add(P.root); P.root.visible = true; P.root.position.set(x, y, z); P.root.rotation.set(0, ry, 0); rest(P); resetLegs(P); };
  const hatHome = P => { if (!P.hat) return; if (P.hat.parent !== P.head) P.head.add(P.hat); P.hat.position.set(0, 0.41, 0); P.hat.rotation.set(0, 0, 0); P.hat.scale.set(1, 1, 1); };
  const hatInHand = (P, i, rel) => { const h = P.hands[i]; if (P.hat.parent !== h) h.add(P.hat); P.hat.position.copy(rel.p); P.hat.quaternion.copy(rel.q); };
  const HAT_CHEST = { p: V(0.0, -0.06, 0.2), q: new THREE.Quaternion().setFromEuler(new THREE.Euler(-1.75, 0, 0)) };
  const ARMKEYS = (P, keys, t) => { // keys: [time, [rx, rz], [lx, lz]] eased between
    let i = 0; while (i + 1 < keys.length && keys[i + 1][0] <= t) i++;
    const a = keys[i], b = keys[Math.min(i + 1, keys.length - 1)], k = b === a ? 0 : easeInOut(range(t, a[0], Math.min(b[0], a[0] + 0.38)));
    const prev = i > 0 ? keys[i - 1] : a, kk = i > 0 ? easeInOut(range(t, a[0], a[0] + 0.38)) : 1;
    const lerp2 = (u, v, s) => [lerp(u[0], v[0], s), lerp(u[1], v[1], s)];
    const r = lerp2(prev[1], a[1], kk), l = lerp2(prev[2], a[2], kk);
    arm(P, 0, r[0], r[1]); arm(P, 1, l[0], l[1]);
  };
  const lookYaw = (P, want, k = 1) => { let d = want - P.root.rotation.y; d = Math.atan2(Math.sin(d), Math.cos(d)); P.neck.rotation.y = clamp(d, -1.0, 1.0) * k; };
  const yawTo = (x, z, tx, tz) => Math.atan2(tx - x, tz - z);
  const gait = (dist, run) => (Math.PI * dist) / (0.25 + 0.85 * run);
  const _v = V(0, 0, 0), _q = new THREE.Quaternion();
  const worldPos = o => { o.updateWorldMatrix(true, false); return o.getWorldPosition(new THREE.Vector3()); };

  // ---------- wheat bends around emus (and the camera), and stays flattened along the crop raiders' paths ----------
  const WH = F.wheat, cell = new Map(), key = (x, z) => `${Math.floor(x)},${Math.floor(z)}`;
  WH.pts.forEach(([x, z], i) => { const k = key(x, z); if (!cell.has(k)) cell.set(k, []); cell.get(k).push(i); });
  const near = (x, z, r, fn) => { for (let ix = Math.floor(x - r); ix <= Math.floor(x + r); ix++) for (let iz = Math.floor(z - r); iz <= Math.floor(z + r); iz++) { const l = cell.get(`${ix},${iz}`); if (l) l.forEach(fn); } };
  const CROP = Array.from({ length: 7 }, (_, i) => ({ x0: [-4.2, -2.4, -0.6, 1.2, -3.3, -1.4, 0.6][i], z0: [-31, -32.2, -30.6, -31.8, -33.6, -34.0, -33.2][i] }));
  const cropPos = (i, t) => { const c = CROP[i]; return [c.x0 + 0.35 * Math.sin(t * 0.5 + i), c.z0 + 0.95 * (t - 12)]; };
  const flatT = new Map(), flatDir = new Map();
  for (let t = 12; t <= 47.8; t += 0.05) CROP.forEach((_, i) => { const [x, z] = cropPos(i, Math.min(t, 18.85)); if (t > 18.9) return; near(x, z, 0.6, j => { const [px, pz] = WH.pts[j]; if (!flatT.has(j) && Math.hypot(px - x, pz - z) < 0.42) { flatT.set(j, t); flatDir.set(j, 0); } }); });
  const touched = new Set();
  const benders = [];
  function updateWheat(t) {
    const bend = new Map();
    for (const [j, ft] of flatT) if (t >= ft) bend.set(j, [1.25 * easeOut(range(t, ft, ft + 0.25)), flatDir.get(j) + Math.sin(j) * 0.6]);
    for (const b of benders) near(b.x, b.z, b.r + 0.3, j => {
      const [px, pz] = WH.pts[j], dx = px - b.x, dz = pz - b.z, d = Math.hypot(dx, dz);
      if (d < b.r) { const a = (1 - d / b.r) * b.k, dir = Math.atan2(dx, dz); const cur = bend.get(j); if (!cur || cur[0] < a) bend.set(j, [a, dir]); }
    });
    for (const j of touched) if (!bend.has(j)) { WH.set(j); touched.delete(j); }
    for (const [j, [a, dir]] of bend) { WH.set(j, a, dir); touched.add(j); }
    WH.im.instanceMatrix.needsUpdate = true;
  }
  // emus register themselves as wheat benders when they stand in the paddock
  const emu = s => { addEmu(herd, s); if (s.z < FIELD.z1 + 0.6 && s.z > FIELD.z0) benders.push({ x: s.x, z: s.z, r: 0.75 * (s.scale ?? 1) + 0.25 * (s.crouch ?? 0), k: 1.1 }); };

  // ---------- fence break physics ----------
  const B = F.brk;
  const e0z = t => t <= 19.53 ? -2.95 - 1.8 * (t - 18.85) : t <= 19.78 ? -4.174 - 0.8 * (t - 19.53) : -4.374 - 2.2 * (t - 19.78) - 0.6 * (t - 19.78) ** 2;
  const CHEST = 0.42, SNAP = 19.78;
  const postTilt = (t, i) => {
    if (i === 2) return 0;
    const push = range(t, 19.53, SNAP), after = t - SNAP;
    if (i === 0) return t < SNAP ? 0.05 * push : 0.025 + 0.025 * Math.exp(-5 * after) * Math.cos(16 * after);
    return t < SNAP ? 0.2 * push : 0.12 + 0.08 * Math.exp(-5 * after) * Math.cos(15 * after);
  };
  const postX = [BREAK.a, BREAK.b, BREAK.c];
  const attach = (i, y, t) => { const th = postTilt(t, i); return V(postX[i], y * Math.cos(th), FENCE_Z - y * Math.sin(th)); };
  function updateFence(t) {
    B.posts.forEach((p, i) => { p.rotation.x = -postTilt(t, i); });
    const chestZ = tt => Math.min(FENCE_Z, e0z(tt) - CHEST);
    B.wires.forEach(w => {
      const A = attach(0, w.y, t), Bp = attach(1, w.y, t), C = attach(2, w.y, t);
      B.draw(w.far, [Bp, C]);
      if (t < SNAP) {
        const P = V(19.55, w.y - (w.y > 0.9 ? 0.02 : 0), t >= 19.4 ? chestZ(t) - (w.y < 0.5 ? 0.06 : 0) : FENCE_Z);
        B.draw(w.left, [A, P, Bp]); B.draw(w.right, []);
      } else {
        const tau = t - SNAP, Ps = V(19.55, w.y, chestZ(SNAP));
        const piece = (from, toward, sgn) => {
          const L = 0.38 + 0.62 * Math.exp(-8 * tau) * Math.cos(10 * tau) ** 2;
          const end = from.clone().lerp(toward, L); end.y -= 0.32 * (1 - Math.exp(-4 * tau)) * (0.4 + w.y);
          const pts = [];
          for (let k = 0; k <= 5; k++) { const u = k / 5, p = from.clone().lerp(end, u); p.y -= Math.sin(Math.PI * u) * 0.06; p.z -= Math.sin(Math.PI * u * 1.5) * 0.1 * (1 - Math.exp(-6 * tau)) * sgn; pts.push(p); }
          return pts;
        };
        B.draw(w.left, piece(A, Ps, 1)); B.draw(w.right, piece(Bp, Ps, -1));
      }
    });
  }

  // ---------- poses ----------
  const prone = (P, x, z, yaw) => {
    place(P, scene, x, 0, z, 0); P.root.rotation.set(Math.PI / 2 - 0.26, yaw, 0, 'YXZ');
    arm(P, 0, -2.82, -0.22); arm(P, 1, -2.7, -0.05);
    P.neck.rotation.x = -1.1;
    for (const l of P.legs) l.hip.rotation.set(0.04, 0, 0);
    P.legs[0].hip.rotation.z = -0.06; P.legs[1].hip.rotation.z = 0.06;
    groundSnap(P, 0);
  };
  const sit = (P, parent, x, y, z, ry) => {
    place(P, parent, x, y, z, ry);
    for (const l of P.legs) l.hip.rotation.set(-Math.PI / 2, 0, 0);
    arm(P, 0, -0.42, 0.06); arm(P, 1, -0.42, 0.06);
    P.root.updateMatrixWorld(true);
    const bb = new THREE.Box3().setFromObject(P.root, true); P.root.position.y += (parent.localToWorld(V(0, y, 0)).y) - bb.min.y;
  };
  const placeGunAtHand = (P, i, yaw, pitch = 0, roll = 0) => { // pistol grip in the hand
    const h = worldPos(P.hands[i]);
    gun.G.visible = true; gun.G.position.copy(h); gun.G.rotation.set(pitch, yaw, roll, 'YXZ');
    return h;
  };
  const restBipod = () => { gun.G.updateMatrixWorld(true); const p = gun.bip.getWorldPosition(new THREE.Vector3()); gun.setBipod(Math.max(0.05, p.y / (Math.cos(0.35) * Math.cos(0.32)))); };

  // minister's stamp: find the arm angle at which the stamp's rubber meets the paper, and put the paper there
  const LEAN = 0.28, PAPER_Y = 0.822;
  OF.O.add(MIN.root); MIN.hands[0].add(OF.stamp);
  const minPose = (lean, th) => { MIN.root.position.set(0, 0, -1.9); MIN.root.rotation.set(0, 0, 0); rest(MIN); MIN.body.rotation.x = lean; arm(MIN, 0, -th, -0.05); OF.stamp.rotation.set(th - lean, 0, 0); MIN.root.updateMatrixWorld(true); };
  const stampBottom = () => { OF.stamp.updateMatrixWorld(true); return OF.stamp.localToWorld(V(0, -0.1075, 0)); };
  let lo = 0.55, hi = 1.55;
  for (let i = 0; i < 40; i++) { const m = (lo + hi) / 2; minPose(LEAN, m); if (stampBottom().y > PAPER_Y) hi = m; else lo = m; }
  const TH_C = (lo + hi) / 2; minPose(LEAN, TH_C);
  { const sb = stampBottom(); OF.paper.position.set(sb.x, 0.82, sb.z); console.log('stamp', TH_C.toFixed(3), sb.x.toFixed(3), sb.y.toFixed(3), sb.z.toFixed(3)); }
  // farmer taking his hat off: when the hand reaches the brim, the hat is handed over to the hand
  const HAT_T = 21.3;
  const f2Attack = t => {
    const up = easeInOut(range(t, 20.95, HAT_T)), down = easeInOut(range(t, HAT_T + 0.05, 21.85));
    arm(F2, 0, lerp(lerp(-0.05, -2.75, up), -1.2, down), lerp(lerp(0.06, -0.38, up), -0.15, down));
    F2.neck.rotation.x = 0.12 * down;
  };
  place(F2, scene, 16.9, 0, -2.35, Math.PI - 0.15); f2Attack(HAT_T); hatHome(F2); F2.root.updateMatrixWorld(true);
  const HAT_REL = (() => { const hw = F2.hat.matrixWorld.clone(), inv = F2.hands[0].matrixWorld.clone().invert(); const m = inv.multiply(hw); const p = V(0, 0, 0), qq = new THREE.Quaternion(), s = V(0, 0, 0); m.decompose(p, qq, s); return { p, q: qq }; })();

  // ---------- herd for the migration ----------
  const HERD = [];
  { const R = rng(5);
    for (let l = 0; l < 20; l++) { const z = -11.2 - l * 1.62, v = 6.1 + ((l * 37) % 10) / 10 * 1.3;
      for (let j = 0; j < 11; j++) HERD.push({ z, v, x0: 116 + j * 3.2 + ((l * 13 + j * 7) % 10) / 10 * 1.1 + (l % 3) * 0.9 + l * 0.35, ph: R() * 6, sc: 0.93 + R() * 0.14 }); } }
  const herdState = (h, t, i) => { const d = h.v * (t - 10.65); return { x: h.x0 - d, z: h.z + 0.18 * Math.sin(t * 1.9 + i), yaw: -Math.PI / 2 + 0.05 * Math.cos(t * 1.9 + i), run: 0.95, phase: gait(d, 0.95) + h.ph, scale: h.sc }; };
  // emus on the far bank of the dam: each one runs away from the gun and from the water, so the mob fans out.
  // Candidates are kept only if their path never enters the water, a tree, the soldiers or another emu's path.
  const G_POS = V(19.5, 0, 11), G_YAW = Math.atan2(DAM.x - 19.5, DAM.z - 11) - 0.08;
  const G_F = V(Math.sin(G_YAW), 0, Math.cos(G_YAW)), G_R = V(-Math.cos(G_YAW), 0, Math.sin(G_YAW));
  const damRun = (e, t) => { const tau = t - (31.2 + e.delay); return tau <= 0 ? 0 : tau < 0.45 ? e.v * tau * tau / 0.9 : e.v * 0.225 + e.v * (tau - 0.45); };
  const damXZ = (e, t) => { const d = damRun(e, t); return [e.x + e.out.x * d, e.z + e.out.z * d]; };
  const DAMEMUS = [];
  { const R = rng(9), a0 = Math.atan2(G_POS.x - DAM.x, G_POS.z - DAM.z);
    const FIRECAM = G_POS.clone().addScaledVector(G_F, 6).addScaledVector(G_R, -2.2);
    const keepOut = [[FIRECAM.x, FIRECAM.z, 2.4], [G_POS.x, G_POS.z, 2.8], [G_POS.x + G_F.x * 1.6, G_POS.z + G_F.z * 1.6, 2.8], [G_POS.x - 1.2, G_POS.z + 0.35, 2.6], ...TREES.map(([x, z, sc]) => [x, z, 1.1 * sc + 0.9])];
    for (let tries = 0; DAMEMUS.length < 24 && tries < 8000; tries++) {
      const a = a0 + Math.PI + (R() - 0.5) * 1.9, r = DAM.r + 0.6 + R() * 3.4, x = DAM.x + Math.sin(a) * r, z = DAM.z + Math.cos(a) * r;
      const out = V(x - G_POS.x, 0, z - G_POS.z).normalize().add(V(x - DAM.x, 0, z - DAM.z).normalize().multiplyScalar(1.3)).normalize();
      const e = { x, z, drink: r < DAM.r + 1.5, out, v: 8 + R() * 2.5, delay: 0.05 + R() * 0.3, ph: R() * 6, sc: 0.93 + R() * 0.14, look: R() - 0.5 };
      let ok = true;
      for (let t = 30; t <= 34.4 && ok; t += 0.05) {
        const [px, pz] = damXZ(e, t);
        if (t > 31.2 && Math.hypot(px - DAM.x, pz - DAM.z) < Math.min(r, DAM.r + 0.9) - 0.05) ok = false;
        for (const [kx, kz, kr] of keepOut) if (Math.hypot(px - kx, pz - kz) < kr) ok = false;
        for (const o of DAMEMUS) { const [ox, oz] = damXZ(o, t); if (Math.hypot(px - ox, pz - oz) < 1.45) { ok = false; break; } }
      }
      if (ok) DAMEMUS.push(e);
    }
    console.log('dam emus', DAMEMUS.length); }
  const damState = (e, t, i) => {
    const t0 = 31.2 + e.delay, run = clamp((t - t0) / 0.45), dist = damRun(e, t);
    const x = e.x + e.out.x * dist, z = e.z + e.out.z * dist;
    const idleYaw = e.drink ? yawTo(e.x, e.z, DAM.x, DAM.z) : yawTo(e.x, e.z, DAM.x, DAM.z) + Math.PI * 0.5 + e.look * 2;
    const runYaw = Math.atan2(e.out.x, e.out.z);
    let dy = runYaw - idleYaw; dy = Math.atan2(Math.sin(dy), Math.cos(dy));
    const alert = t > 30.45 + e.delay * 0.5 ? easeOut(range(t, 30.45 + e.delay * 0.5, 30.75 + e.delay * 0.5)) : 0;
    const peck = (1 - alert) * (e.drink ? 0.85 + 0.15 * Math.sin(t * 2 + i) : Math.max(0, Math.sin(t * 1.7 + i * 1.3)) ** 2);
    return { x, z, yaw: idleYaw + dy * easeOut(range(t, t0 - 0.05, t0 + 0.3)), run: run * 0.95, step: run > 0 ? 1 : 0, phase: gait(dist, 0.95) + e.ph, peck, alert: alert * (1 - run), headYaw: alert * (1 - run) * e.look, scale: e.sc };
  };
  // chase: three groups running ahead of the truck, each moving as one
  const truckPath = t => { const u = t - 34.15; return { x: 72 + 8.2 * u, z: 12 + 2.2 * Math.sin(0.9 * u), dx: 8.2, dz: 2.2 * 0.9 * Math.cos(0.9 * u), d: 8.2 * u }; };
  const GROUPS = [-0.22, 0.04, 0.3].map((a, g) => {
    const R = rng(30 + g), m = [];
    for (let tries = 0; m.length < 6 && tries < 500; tries++) { const ox = (R() - 0.5) * 4, oz = (R() - 0.5) * 4; if (m.some(e => Math.hypot(e[0] - ox, e[1] - oz) < 1.4)) continue; m.push([ox, oz, R() * 6, 0.93 + R() * 0.12]); }
    return { a, x: 80 + 4 * g, z: 12 + 3.6 * (g - 1), m, v: 9.2 + g * 0.3 };
  });

  // ================= SHOTS =================
  const hideAll = () => {
    CAST.forEach(P => { P.root.visible = false; });
    for (const o of [truck.T, gun.G, pole, bino, mug, ammo]) o.visible = false;
    gun.flash.visible = false; gun.light.intensity = 0; gun.setBipod(0.6);
    DUST.forEach(s => { s.visible = false; }); dustN = 0;
    CASES.forEach(c => { c.visible = false; });
    benders.length = 0; beginHerd(herd);
  };
  const setFarm = on => { F.farm.visible = on; OF.O.visible = !on; sky.visible = on; glow.visible = on; clouds.visible = on; hemi.intensity = on ? 0.95 : 0.42; OF.bulb.intensity = on ? 0 : 7; };
  const cam = (pos, tgt, fov = 40) => ({ pos, tgt, fov });
  const path = (keys, t) => { // [[t, pos, tgt, fov]] -> smooth camera
    if (t <= keys[0][0]) return cam(keys[0][1].clone(), keys[0][2].clone(), keys[0][3]);
    let i = 0; while (i < keys.length - 2 && t > keys[i + 1][0]) i++;
    const a = keys[i], b = keys[i + 1], f = clamp((t - a[0]) / (b[0] - a[0]));
    const p0 = keys[Math.max(0, i - 1)], p3 = keys[Math.min(keys.length - 1, i + 2)];
    const k = keys.length === 2 ? easeInOut(f) : i === 0 ? f * f * (2 - f) : i === keys.length - 2 ? f * (1 + f - f * f) : f;
    const cr = (j) => { const c = new THREE.CatmullRomCurve3([p0[j], a[j], b[j], p3[j]], false, 'catmullrom', 0.5); return c.getPoint((1 + k) / 3); };
    const pos = keys.length === 2 ? lerpV(a[1], b[1], k) : cr(1), tgt = keys.length === 2 ? lerpV(a[2], b[2], k) : cr(2);
    return cam(pos, tgt, lerp(a[3], b[3], k));
  };
  // narrator gestures: [time, [right arm x, z], [left arm x, z]]
  const NK_IN = [[0, [-0.12, 0.08], [-0.12, 0.08]], [0.3, [-0.75, 0.22], [-0.2, 0.1]], [1.1, [-1.3, 0.02], [-0.25, 0.1]], [1.75, [-0.55, 0.95], [-0.55, 0.95]],
    [2.6, [-0.2, 0.1], [0.55, 0.5]], [4.1, [-0.1, 0.08], [-0.1, 0.1]], [5.5, [-0.55, 0.3], [-0.15, 0.1]], [6.5, [-0.5, 0.52], [-0.5, 0.52]], [7.95, [-0.15, 0.1], [-0.15, 0.1]]];
  const NK_OUT = [[41.75, [-0.15, 0.1], [-0.15, 0.1]], [41.95, [-0.62, 0.32], [-0.62, 0.32]], [43.05, [-0.12, 0.08], [-0.45, 0.92]], [44.25, [-0.5, 0.5], [-0.5, 0.5]],
    [45.45, [-0.95, 0.15], [-0.2, 0.1]], [46.3, [-0.62, 0.78], [-0.62, 0.78]], [47.6, [-0.62, 0.78], [-0.62, 0.78]]];
  const narrator = (t, keys) => {
    place(NAR, scene, 0, 0, -1.2, 0); ARMKEYS(NAR, keys, t);
    const a = amp(t); talk(NAR, a); blink(NAR, t, 0.4);
    NAR.body.rotation.z = Math.sin(t * 1.1) * 0.015; NAR.body.rotation.x = 0.03 * a; NAR.body.position.y += 0.006 * a;
    NAR.neck.rotation.x = Math.sin(t * 7.3) * 0.035 * a; NAR.neck.rotation.z = Math.sin(t * 0.9) * 0.05;
  };
  const spots = (seed, n, gen, minD = 1.6) => { const r = rng(seed), out = []; for (let k = 0; out.length < n && k < 4000; k++) { const p = gen(r); if (!p || out.some(o => Math.hypot(o.x - p.x, o.z - p.z) < minD)) continue; out.push(p); } return out; };
  const INTRO_EMUS = spots(12, 14, r => { const x = (r() - 0.5) * 12.5, z = -8.6 - r() * 9; if (Math.abs(x) < 1.4 && z > -11.5) return null; return { x, z, tp: 2.72 + r() * 0.7, ph: r() * 6, j: r() - 0.5, sc: 0.95 + r() * 0.1 }; });
  const OUTRO_EMUS = spots(66, 26, r => { const x = (r() - 0.5) * 17, z = -6.6 - r() * 11; if (Math.abs(x) < 1.6 && z > -9.5) return null; return { x, z, ph: r() * 6, j: r() - 0.5, sc: 0.94 + r() * 0.12 }; });
  const buddy = (t, s) => emu({ x: 1.6, z: -1.55, yaw: 0, scale: 1.02, ...s });

  const SHOTS = [
    ['intro', 0, 8.3, t => {
      setFarm(true); setSun(V(0, 0, -4), 18); narrator(t, NK_IN);
      const look = smoothKeys([[4.3, 0], [4.65, 0.62], [6.15, 0.62], [6.5, 0]], t);
      NAR.neck.rotation.y = look + Math.sin(t * 0.8) * 0.05;
      brows(NAR, smoothKeys([[4.4, 0], [4.7, 0.8], [6.2, 0.3], [6.6, 1], [7.9, 0.2]], t));
      NAR.neck.rotation.z += smoothKeys([[6.5, 0], [6.8, 0.14], [7.9, 0.0]], t);
      // emus rising out of the wheat on "giant birds"
      for (const { x, z, tp, ph, j, sc } of INTRO_EMUS) {
        const up = easeOut(range(t, tp, tp + 0.34));
        emu({ x, z, yaw: yawTo(x, z, 0.5, 4) + j * 0.6, crouch: 1 - up, alert: bump(t, tp + 0.4, 0.4) * 0.6, headYaw: up * Math.sin(t * 1.3 + ph) * 0.5, phase: ph, scale: sc });
      }
      // a curious emu walks up beside the narrator
      if (t > 4.2) {
        const k = range(t, 4.3, 5.15), x = lerp(3.8, 1.6, easeOut(k)), turn = easeInOut(range(t, 5.1, 5.65));
        buddy(t, { x, yaw: lerp(-Math.PI / 2, -0.1, turn), run: 0.4 * (1 - k) + 0.12 * Math.sin(Math.PI * turn), step: k < 1 || (turn > 0 && turn < 1) ? 1 : 0, phase: gait(3.8 - x, 0.4) + turn * 3,
          alert: smoothKeys([[5.5, 0], [5.75, 1], [6.4, 0.6]], t), scale: 1.02 + 0.05 * bump(t, 5.75, 0.3), headYaw: smoothKeys([[5.6, 0], [5.9, 0.25], [6.6, -0.35], [7.6, 0.2]], t) });
      }
      return path([[0, V(0.55, 1.5, 4.4), V(0, 1.42, -1.2), 40], [3.6, V(0.3, 1.52, 3.4), V(0.05, 1.42, -1.2), 40], [5.2, V(1.1, 1.42, 4.9), V(0.8, 1.28, -1.3), 40], [8.3, V(0.8, 1.48, 4.0), V(0.5, 1.38, -1.25), 40]], t);
    }],
    ['est', 8.3, 10.65, t => {
      setFarm(true); setSun(V(-14, 0, 4), 40); farmerOnVeranda(t);
      return path([[8.3, V(-4, 9.5, -15.5), V(-17, 1.6, 14), 40], [10.9, V(-8.5, 4.4, -8.6), V(-19, 2.2, 13.5), 40]], t);
    }],
    ['herd1', 10.65, 12.75, t => {
      setFarm(true); setSun(V(108, 0, -26), 40); herdFrame(t);
      return path([[10.65, V(99.5, 0.42, -8.0), V(113, 1.0, -16.5), 38], [13, V(99, 0.48, -8.3), V(108, 1.05, -15.5), 38]], t);
    }],
    ['herd2', 12.75, 15.25, t => {
      setFarm(true); setSun(V(92, 0, -26), 62); herdFrame(t);
      return path([[12.75, V(66, 31, 9), V(99, 0, -27), 40], [15.5, V(63, 27, 6), V(93, 0, -26), 40]], t);
    }],
    ['farmer', 15.25, 17.15, t => {
      setFarm(true); setSun(V(-20, 0, 12), 12, V(-0.5, 0.45, -0.74).normalize()); farmerOnVeranda(t);
      return path([[15.25, V(-19.15, 1.95, 7.9), V(-20, 1.9, 12), 36], [17.4, V(-19.3, 1.97, 8.5), V(-20, 1.93, 12), 35]], t);
    }],
    ['crops', 17.15, 18.85, t => {
      setFarm(true); setSun(V(-2, 0, -22), 14);
      CROP.forEach((c, i) => { const [x, z] = cropPos(i, t); const pk = Math.max(0, Math.sin(t * 2.3 + i * 1.7)) ** 3; emu({ x, z, yaw: 0.25 * Math.cos(t * 0.5 + i) * 0.5, run: 0.22, step: 1, phase: gait(0.95 * (t - 12), 0.22) + i, peck: pk, scale: 0.95 + (i % 3) * 0.04 }); });
      return path([[17.15, V(0.4, 1.75, -18.6), V(-1.4, 0.9, -27), 38], [19.1, V(0.3, 1.72, -19.1), V(-1.4, 0.9, -26.6), 38]], t);
    }],
    ['fence', 18.85, 20.55, t => {
      setFarm(true); setSun(V(20, 0, -4), 12);
      const z0 = e0z(t), pushing = t > 19.4 && t < SNAP + 0.1;
      [[19.55, 0], [20.15, 1.6], [18.9, 3.0], [20.7, 4.6], [19.3, 5.9], [21.3, 7.1]].forEach(([x, dz], i) => {
        const z = z0 + dz; emu({ x, z, yaw: Math.PI, run: i === 0 && pushing ? 0.25 : 0.4, step: 1, phase: gait(-z, 0.4) + i * 1.3, peck: i === 0 && pushing ? 0.25 : 0, scale: [1.04, 0.98, 1.0, 0.95, 1.0, 0.97][i] });
      });
      return path([[18.85, V(25.6, 1.2, -0.9), V(20.2, 0.9, -4.5), 38], [20.8, V(25.1, 1.15, -1.1), V(20.1, 0.9, -4.6), 38]], t);
    }],
    ['attack', 20.55, 22.15, t => {
      setFarm(true); setSun(V(16, 0, -1), 16);
      place(F1, scene, 14.7, 0, 0.1, yawTo(14.7, 0.1, 13.2, 3.0)); hatHome(F1); arm(F1, 0, 0.12, 0.5); arm(F1, 1, 0.12, 0.5); blink(F1, t, 1); brows(F1, 0.2, 0.6); frown(F1);
      F1.neck.rotation.y = Math.sin(t * 1.4) * 0.25; // slow head shake
      place(F2, scene, 16.9, 0, -2.35, Math.PI - 0.15); f2Attack(t); if (t < HAT_T) hatHome(F2); else hatInHand(F2, 0, HAT_REL); blink(F2, t, 2); brows(F2, 0.8); frown(F2);
      place(F3, scene, 16.3, 0, 0.9, yawTo(16.3, 0.9, 14.4, 3.6)); hatHome(F3); arm(F3, 1, -0.3, 0.1); arm(F3, 0, -0.25, 0.1); blink(F3, t, 0.3); brows(F3, 0.5); frown(F3); F3.neck.rotation.x = 0.15;
      [[13.4, 2.6], [11.9, 3.9], [14.1, 4.9], [12.2, 6.4], [10.4, 5.2]].forEach(([x, z], i) => { const d = 0.35 * (t - 20.55); emu({ x: x - d, z, yaw: -Math.PI / 2 + 0.4 * Math.sin(i * 2.1), run: 0.12, step: 1, phase: gait(d, 0.12) + i, peck: Math.max(0, Math.sin(t * 2 + i * 1.9)) ** 2, scale: 0.97 + (i % 3) * 0.03 }); });
      return path([[20.55, V(18.75, 1.5, -5.0), V(15.9, 1.3, -1.1), 38], [22.4, V(18.5, 1.45, -4.7), V(15.9, 1.3, -1.0), 38]], t);
    }],
    ['office', 22.15, 24.3, t => {
      setFarm(false); setSun(V(0, 0.5, -0.8), 6, V(0.15, 0.55, -1).normalize());
      officeFrame(t);
      return path([[22.15, V(0.2, 2.1, 3.1), V(0, 1.22, -1.7), 40], [24.6, V(0.12, 1.98, 2.5), V(0, 1.22, -1.7), 40]], t);
    }],
    ['stamp', 24.3, 26.3, t => {
      setFarm(false); setSun(V(0, 0.5, -0.8), 6, V(0.15, 0.55, -1).normalize());
      officeFrame(t); const p = OF.paper.position;
      return path([[24.3, V(p.x - 0.3, 1.6, p.z + 1.25), V(p.x + 0.03, 1.02, p.z - 0.2), 40], [26.5, V(p.x - 0.26, 1.55, p.z + 1.1), V(p.x + 0.03, 1.0, p.z - 0.2), 40]], t);
    }],
    ['arrive', 26.3, 28.4, t => {
      setFarm(true); setSun(V(-8, 0, 0), 15);
      const k = range(t, 26.3, 28.1), x = -6 - 10 * (1 - k) * (1 - k);
      truckAt(x, 0, 0, x / 0.45); const stop = t - 28.1;
      truck.body.rotation.z = t < 28.1 ? -0.018 : -0.018 * Math.exp(-6 * stop) * Math.cos(14 * stop);
      const lean = t < 28.1 ? 0.03 : 0.13 * Math.exp(-5 * stop) * Math.sin(12 * stop + 0.3) + 0.0;
      troops(t, lean);
      return path([[26.3, V(1.6, 0.75, 4.2), V(-8, 1.5, 0), 40], [28.6, V(1.2, 0.8, 4.0), V(-5.5, 1.6, 0), 40]], t);
    }],
    ['ambush', 28.4, 31.1, t => {
      setFarm(true); setSun(V(26, 0, 19), 22); damFrame(t);
      const P = (f, r, y) => G_POS.clone().addScaledVector(G_F, f).addScaledVector(G_R, r).setY(y);
      return path([[28.4, P(-7.0, -0.75, 2.7), P(22, 0.1, -1.8), 32], [31.3, P(-5.6, -0.5, 2.4), P(22, 0.2, -2.6), 31]], t);
    }],
    ['fire', 31.1, 32.55, t => {
      setFarm(true); setSun(V(22, 0, 15), 15); damFrame(t);
      const P = (f, r, y) => G_POS.clone().addScaledVector(G_F, f).addScaledVector(G_R, r).setY(y);
      const firing = (t >= 31.15 && t < 31.75) || (t >= 31.85 && t < 32.27), sh = firing ? V(Math.sin(t * 97), Math.sin(t * 131), 0).multiplyScalar(0.012) : V(0, 0, 0);
      const c = path([[31.1, P(6, -2.2, 0.5), P(2.3, 0, 0.5), 38], [32.8, P(5.6, -2.1, 0.5), P(2.3, 0, 0.5), 37]], t); c.pos.add(sh); return c;
    }],
    ['scatter', 32.55, 34.15, t => {
      setFarm(true); setSun(V(30, 0, 24), 40); damFrame(t);
      const P = (f, r, y) => G_POS.clone().addScaledVector(G_F, f).addScaledVector(G_R, r).setY(y);
      return path([[32.55, P(-8, 0.5, 13), P(28, 0, -1), 46], [34.4, P(-9, 0.5, 15), P(30, 0, -1), 46]], t);
    }],
    ['chase1', 34.15, 35.9, t => {
      setFarm(true); const T = chaseFrame(t); setSun(V(T.x + 8, 0, T.z), 30);
      const p = V(T.x, 0, T.z), fw = V(T.dx, 0, T.dz).normalize(), sd = V(-fw.z, 0, fw.x);
      return cam(p.clone().addScaledVector(fw, -8.6).addScaledVector(sd, 2.4).setY(5.6), p.clone().addScaledVector(fw, 16).setY(0.2), 42);
    }],
    ['chase2', 35.9, 37.45, t => {
      setFarm(true); const T = chaseFrame(t); setSun(V(T.x + 10, 0, T.z), 42);
      const p = V(T.x, 0, T.z); return cam(p.clone().add(V(-7, 42, 0.6)), p.clone().add(V(11, 0, 0)), 46);
    }],
    ['pack', 37.45, 39.65, t => {
      setFarm(true); setSun(V(-3, 0, 0), 14);
      truckAt(-4, -0.4, Math.PI, 0); seated();
      // the Major looks over the paddock, shakes his head, then walks to the cab
      const walkK = range(t, 38.62, 39.65), x = lerp(-0.7, -3.3, easeInOut(walkK));
      const ry = smoothKeys([[38.45, Math.PI], [38.78, Math.PI * 1.5]], t);
      place(S1, scene, x, 0, 1.55, ry); hatHome(S1);
      if (walkK > 0 && walkK < 1) walk(S1, ((x + 0.7) / -0.68) * Math.PI, 0.9);
      S1.neck.rotation.y = t < 38.6 ? Math.sin((t - 37.45) * 7.5) * 0.32 * bump(t, 38.05, 0.6) : 0; brows(S1, 0, 0.5); blink(S1, t); frown(S1);
      bino.visible = true; S1.body.add(bino); bino.position.set(0, 0.42, 0.2); bino.rotation.set(0, 0, 0);
      return path([[37.45, V(1.6, 1.58, -2.2), V(-1.0, 1.38, 1.6), 40], [38.6, V(1.5, 1.57, -2.1), V(-1.1, 1.37, 1.6), 40], [39.9, V(1.7, 1.62, -2.0), V(-2.2, 1.35, 1.2), 40]], t);
    }],
    ['leave', 39.65, 41.75, t => {
      setFarm(true); setSun(V(-14, 0, -1), 30);
      const u = t - 39.65, x = -4 - 2.4 * u * u; truckAt(x, -0.4, Math.PI, (-4 - x) / 0.45); seated();
      for (let i = 0; i < 9; i++) { const ex = -11 + i * 2.6 + (i % 2) * 0.6, ez = -6.3 - (i % 3) * 0.9; emu({ x: ex, z: ez, yaw: Math.PI + 0.3, headYaw: clamp((x - ex) * 0.05, -0.9, 0.9), alert: 0.8, phase: i, scale: 0.95 + (i % 3) * 0.04 }); }
      return path([[39.65, V(-1.5, 1.6, 11.5), V(-4.0, 1.1, -1.5), 36], [42, V(-1.8, 1.6, 11.2), V(-6.5, 1.1, -1.5), 36]], t);
    }],
    ['outro', 41.75, 99, t => {
      setFarm(true); setSun(V(0, 0, -5), 22); narrator(t, NK_OUT);
      NAR.neck.rotation.y = smoothKeys([[42.9, 0], [43.2, 0.5], [44.1, 0.5], [44.4, 0]], t) + Math.sin(t * 0.8) * 0.05;
      brows(NAR, smoothKeys([[41.8, 0.3], [43.3, 0.9], [44.3, 0.4], [45.4, 0.9], [46.4, 0.2]], t));
      buddy(t, { alert: smoothKeys([[43.4, 0], [43.75, 1], [46.6, 1], [47, 0.4]], t), scale: 1.02 + 0.06 * easeOut(range(t, 43.6, 43.9)) * (1 - range(t, 46.6, 47.2) * 0.5), headYaw: smoothKeys([[42, 0.2], [43.3, -0.45], [44.2, 0], [46.8, 0], [47.1, -0.3]], t), headTilt: 0.25 * bump(t, 47.05, 0.3) });
      for (const { x, z, ph, j, sc } of OUTRO_EMUS) emu({ x, z, yaw: yawTo(x, z, 0.4, 4) + j * 0.5, alert: 0.6 + 0.4 * Math.sin(t + ph), headYaw: Math.sin(t * 0.9 + ph) * 0.35 * (t < 43.7 ? 1 : 0.3), phase: ph, scale: sc });
      [[-3.6, -1.8], [-5.0, 0.4], [-6.4, -1.0], [-4.4, 1.9]].forEach(([x, z], i) => emu({ x, z, yaw: 1.2 + i * 0.3, alert: 0.7, headYaw: 0.4 * Math.sin(t + i), phase: i, scale: 0.97 + i * 0.02 }));
      return path([[41.75, V(0.8, 1.48, 5.6), V(0.8, 1.25, -1.3), 40], [44.6, V(0.95, 1.5, 6.0), V(0.8, 1.25, -1.3), 40], [47.9, V(1.3, 4.4, 9.8), V(0.45, 1.05, -3.2), 40]], t);
    }],
  ];

  // ---------- shared shot pieces ----------
  function farmerOnVeranda(t) {
    place(F1, scene, -20.0, 0.56, 11.95, Math.PI); hatHome(F1);
    const notice = easeInOut(range(t, 15.85, 16.35));
    const ax = lerp(-1.2, -0.95, notice) + 0.03 * Math.sin(t * 2.1);
    arm(F1, 0, ax, -0.28); arm(F1, 1, -0.1, 0.08);
    mug.visible = true; F1.hands[0].add(mug); mug.position.set(0.0, -0.05, 0.16); mug.rotation.set(-ax + 0.35 * easeOut(range(t, 16.2, 16.5)), 0, 0);
    blink(F1, t, 0.7); brows(F1, notice * 1.1);
    for (const e of F1.eyes) e.scale.multiplyScalar(1 + 0.3 * easeOut(range(t, 16.2, 16.45)));
    F1.neck.rotation.x = -0.12 * notice; F1.body.rotation.x = -0.05 * notice;
    if (t > 16.3) { F1.smile.visible = false; F1.open.visible = true; F1.open.scale.set(0.7, 0.9 + 0.1 * Math.sin(t * 3), 1); }
  }
  function herdFrame(t) {
    HERD.forEach((h, i) => { const s = herdState(h, t, i); if (s.x < 40 || s.x > 190) return; emu(s);
      if (i % 3 === 0) dust(s.x + 1.4, 0.4, s.z + 0.2, 2.2 + (i % 5) * 0.2, 0.22); });
  }
  function officeFrame(t) {
    OF.O.add(MIN.root); MIN.root.visible = true;
    const lean = LEAN * easeInOut(range(t, 24.35, 25.1)) * (1 - 0.6 * easeInOut(range(t, 25.95, 26.4)));
    const th = t < 25.42 ? lerp(0.25, 1.95, easeInOut(range(t, 24.35, 25.15))) : t < 25.62 ? lerp(1.95, TH_C, Math.pow(range(t, 25.42, 25.62), 2.2)) : t < 25.92 ? TH_C : lerp(TH_C, 1.3, easeOut(range(t, 25.92, 26.3)));
    minPose(lean, th); arm(MIN, 1, -0.15, 0.08); neutral(MIN);
    MIN.neck.rotation.x = 0.1 + 0.06 * Math.sin(t * 9) * bump(t, 23.8, 0.35) + 0.12 * easeInOut(range(t, 24.4, 25.0));
    brows(MIN, smoothKeys([[22.2, 0], [23, 0.6], [24.3, -0.2], [25.7, 0.4]], t), smoothKeys([[22.2, 0.4], [24.2, 0.6], [25.5, 0]], t)); blink(MIN, t, 0.3);
    if ((t >= 25.62) !== paperStamped) { paperStamped = t >= 25.62; OF.drawPaper(paperStamped); }
    place(F2, OF.O, -0.8, 0, 0.1, Math.PI); hatInHand(F2, 0, HAT_CHEST); arm(F2, 1, -0.1, 0.08);
    const g = smoothKeys([[22.4, 0], [22.7, 1], [23.5, 1], [23.9, 0]], t);
    arm(F2, 0, lerp(-0.85, -1.25, g) + 0.12 * Math.sin(t * 6) * g, -0.12);
    F2.smile.visible = false; F2.open.visible = true; F2.open.scale.set(0.8, g > 0 ? 0.35 + 0.5 * Math.abs(Math.sin(t * 9)) * g : 0.3, 1); blink(F2, t, 1.1); brows(F2, 0.6 * g + 0.2);
    place(F3, OF.O, 0.82, 0, 0.15, Math.PI + 0.12); frown(F3); hatInHand(F3, 0, HAT_CHEST); arm(F3, 0, -0.85, -0.12); arm(F3, 1, -0.85, -0.12); blink(F3, t, 2.2); brows(F3, 0.4);
    F3.neck.rotation.y = 0.25 * smoothKeys([[22.4, 0], [22.8, 1], [24.2, 1], [24.6, 0]], t);
  }
  function truckAt(x, z, ry, spin) {
    truck.T.visible = true; truck.T.position.set(x, 0, z); truck.T.rotation.set(0, ry, 0);
    truck.body.position.set(0, 0, 0); truck.body.rotation.set(0, 0, 0);
    truck.wheels.forEach(w => { w.rotation.set(0, 0, -spin); });
  }
  function troops(t, lean) {
    place(S1, truck.body, -0.3, TRAY_Y, 0.42, Math.PI / 2); hatHome(S1); S1.body.rotation.x = lean; blink(S1, t); bino.visible = true; S1.body.add(bino); bino.position.set(0, 0.42, 0.2); bino.rotation.set(0, 0, 0);
    S1.neck.rotation.y = 0.3 * Math.sin(t * 0.7);
    place(S2, truck.body, -1.05, TRAY_Y, -0.45, Math.PI / 2); hatHome(S2); S2.body.rotation.x = lean; arm(S2, 0, 0, 0.2); blink(S2, t, 1.2);
    { truck.body.add(gun.G); const h = truck.body.worldToLocal(worldPos(S2.hands[0])); // gun stood upright beside him, butt on the floor
      gun.G.visible = true; gun.G.position.set(h.x, TRAY_Y + 0.53, h.z + 0.135); gun.G.rotation.set(-Math.PI / 2, Math.PI / 2, 0, 'YXZ'); gun.setBipod(0.25); }
    place(S3, truck.body, -2.05, TRAY_Y, 0.38, Math.PI / 2); hatHome(S3); S3.body.rotation.x = lean; arm(S3, 0, -0.62, 0.0); arm(S3, 1, -0.62, 0.0); blink(S3, t, 2.1);
    S3.root.updateMatrixWorld(true);
    { const a = worldPos(S3.hands[0]), b = worldPos(S3.hands[1]); ammo.visible = true; ammo.position.copy(a).add(b).multiplyScalar(0.5); ammo.rotation.set(0, Math.PI / 2, 0); ammo.position.y -= 0.02; }
  }
  function seated() {
    sit(S2, truck.body, -0.9, TRAY_Y, 0.66, Math.PI); hatHome(S2); blink(S2, 0); frown(S2); brows(S2, 0.3);
    sit(S3, truck.body, -2.1, TRAY_Y, -0.66, 0); hatHome(S3); blink(S3, 0); frown(S3); brows(S3, 0.3);
    // the gun lies on its side on the tray floor
    truck.body.add(gun.G); gun.G.visible = true; gun.G.position.set(-0.1, TRAY_Y + 0.3, -0.12); gun.G.rotation.set(0, 0, Math.PI / 2); gun.setBipod(0.3);
    gun.G.updateMatrixWorld(true); const bb = new THREE.Box3().setFromObject(gun.G, true); const floorY = truck.body.localToWorld(V(0, TRAY_Y, 0)).y; gun.G.position.y += floorY - bb.min.y;
  }
  function damFrame(t) {
    if (gun.G.parent !== scene) scene.add(gun.G);
    prone(S2, G_POS.x, G_POS.z, G_YAW); hatHome(S2); blink(S2, t, 0.6); brows(S2, 0, 1); S2.smile.visible = false; S2.open.visible = true; S2.open.scale.set(0.9, 0.4, 1);
    const shots = []; for (let s = 31.15; s < 31.75; s += 1 / 9.5) shots.push(s); for (let s = 31.85; s < 32.27; s += 1 / 9.5) shots.push(s);
    const firing = shots.some(s => t >= s && t < s + 0.034);
    // the jam: he smacks the pan with his left hand
    if (t > 32.28 && t < 32.62) { const k = bump(t, 32.45, 0.17); arm(S2, 1, lerp(-2.7, -2.25, k), lerp(-0.05, -0.55, k)); }
    S2.root.updateMatrixWorld(true);
    const h = placeGunAtHand(S2, 0, G_YAW, 0.04);
    if (firing) { gun.flash.visible = true; gun.light.intensity = 3; gun.flash.rotation.z = t * 37; gun.flash.scale.setScalar(0.85 + 0.3 * Math.abs(Math.sin(t * 61)));
      gun.G.position.addScaledVector(V(Math.sin(G_YAW), 0, Math.cos(G_YAW)), -0.012); }
    restBipod();
    // spent cases spill out and come to rest on the ground
    const right = V(-Math.cos(G_YAW), 0, Math.sin(G_YAW)), fwd = V(Math.sin(G_YAW), 0, Math.cos(G_YAW));
    shots.forEach((s, i) => { if (t < s || i >= CASES.length) return; const tau = t - s, c = CASES[i], p0 = h.clone().addScaledVector(fwd, 0.08).add(V(0, 0.06, 0));
      const vx = 1.3 + (i % 3) * 0.2, vy = 1.4 + (i % 2) * 0.3; let y = p0.y + vy * tau - 4.9 * tau * tau; const tl = (vy + Math.sqrt(vy * vy + 19.6 * (p0.y - 0.006))) / 9.8; const tt = Math.min(tau, tl);
      c.visible = true; c.position.copy(p0).addScaledVector(right, vx * tt).addScaledVector(fwd, -0.3 * tt); c.position.y = tau < tl ? y : 0.006;
      c.rotation.set(tau < tl ? tau * 25 : Math.PI / 2, i, tau < tl ? tau * 17 : 0); });
    // the Major watches through binoculars
    place(S1, scene, G_POS.x - 1.2, 0, G_POS.z + 0.35, G_YAW - 0.12); hatHome(S1); arm(S1, 0, -2.35, -0.42); arm(S1, 1, -2.35, -0.42); blink(S1, t, 2);
    S1.neck.rotation.x = -0.05; bino.visible = true; S1.body.add(bino); bino.position.set(0, 0.86, 0.3); bino.rotation.set(0, 0, 0);
    if (t > 31.2) { brows(S1, 1); frown(S1); }
    DAMEMUS.forEach((e, i) => { const s = damState(e, t, i); emu(s); if (s.run > 0.3 && i % 2 === 0) dust(s.x - Math.sin(s.yaw) * 1.1, 0.35, s.z - Math.cos(s.yaw) * 1.1, 1.6, 0.25 * s.run); });
    // bullets kicking up dirt — never where an emu is
    shots.forEach((s, i) => { if (t < s || t > s + 0.7) return; const e = DAMEMUS[(i * 7) % DAMEMUS.length], st = damState(e, s, 0), a = i * 2.4; const k = (t - s) / 0.7;
      dust(st.x + Math.cos(a) * 1.8, 0.2 + k * 0.5, st.z + Math.sin(a) * 1.8, 0.6 + k * 1.6, 0.6 * (1 - k), '#b9764a'); });
    return { pos: S2.root.position.clone(), yaw: G_YAW, hand: h };
  }
  function chaseFrame(t) {
    const P = truckPath(t), yaw = Math.atan2(-P.dz, P.dx);
    truckAt(P.x, P.z, yaw, P.d / 0.45);
    truck.body.rotation.x = 0.035 * Math.sin(t * 6.1 + 1); truck.body.rotation.z = 0.03 * Math.sin(t * 7.3) + 0.018 * Math.sin(t * 11.7); truck.body.position.y = 0.035 * Math.abs(Math.sin(t * 8.3));
    // gunner on a pole mount behind the cab, struggling to aim
    place(S2, truck.body, -0.62, TRAY_Y, 0.0, Math.PI / 2); hatHome(S2); S2.body.rotation.z = -truck.body.rotation.x * 0.8; blink(S2, t);
    arm(S2, 0, -1.41, 0.02); arm(S2, 1, -1.2, -0.25); brows(S2, 0.6, 0.6);
    S2.root.updateMatrixWorld(true);
    if (gun.G.parent !== scene) scene.add(gun.G);
    const sway = 0.14 * Math.sin(t * 3.1) + 0.06 * Math.sin(t * 7.7);
    placeGunAtHand(S2, 0, yaw + Math.PI / 2 + sway, 0.03 * Math.sin(t * 5)); gun.setBipod(0.001);
    { gun.G.updateMatrixWorld(true); const top = gun.G.localToWorld(V(0, -0.05, 0.12)), floor = truck.body.localToWorld(V(0, TRAY_Y, 0)); pole.visible = true; pole.position.set(top.x, (top.y + floor.y) / 2, top.z); pole.scale.set(1, top.y - floor.y, 1); pole.rotation.set(0, 0, 0); }
    const rounds = []; for (let s = 34.55; s < 34.95; s += 1 / 9.5) rounds.push(s); for (let s = 35.45; s < 35.75; s += 1 / 9.5) rounds.push(s);
    const firing = (t >= 34.55 && t < 34.95) || (t >= 35.45 && t < 35.75);
    if (rounds.some(s => t >= s && t < s + 0.034)) { gun.flash.visible = true; gun.light.intensity = 3; gun.flash.rotation.z = t * 37; }
    place(S3, truck.body, -1.95, TRAY_Y, 0.42, Math.PI / 2); hatHome(S3); arm(S3, 0, -0.3, 0.55 + 0.1 * Math.sin(t * 6)); arm(S3, 1, -0.3, 0.55 + 0.1 * Math.sin(t * 6 + 2)); S3.body.rotation.z = -truck.body.rotation.x * 1.2; blink(S3, t, 1);
    // dust thrown up by the wheels
    for (let k = 1; k <= 12; k++) { const Q = truckPath(t - k * 0.09); dust(Q.x - 2.0, 0.3 + k * 0.05, Q.z + (k % 2 ? 0.9 : -0.9), 1.2 + k * 0.28, 0.32 * (1 - k / 13)); }
    const u = t - 34.15;
    GROUPS.forEach((g, gi) => {
      const dir = V(Math.cos(g.a), 0, Math.sin(g.a)), perp = V(-dir.z, 0, dir.x), zig = 1.2 * Math.sin(u * 2.2 + gi * 2), dzig = 1.2 * 2.2 * Math.cos(u * 2.2 + gi * 2);
      const vel = dir.clone().multiplyScalar(g.v).addScaledVector(perp, dzig), yawE = Math.atan2(vel.x, vel.z);
      g.m.forEach(([ox, oz, ph, sc], i) => {
        const x = g.x + dir.x * g.v * u + perp.x * zig + ox, z = g.z + dir.z * g.v * u + perp.z * zig + oz;
        emu({ x, z, yaw: yawE, run: 1, step: 1, phase: gait(g.v * u, 1) + ph, scale: sc });
        if (i % 2 === 0) dust(x - Math.sin(yawE) * 1.2, 0.35, z - Math.cos(yawE) * 1.2, 1.5, 0.22);
      });
      if (firing) { const k = (t * 7) % 1; dust(g.x + dir.x * g.v * u - 3.5 + gi, 0.3 + k * 0.4, g.z + dir.z * g.v * u + 3 - gi * 2.5, 0.5 + k, 0.5 * (1 - k), '#b9764a'); }
    });
    return P;
  }

  // ================= FRAME =================
  function applyShot(sh, t) {
    hideAll();
    const c = sh[3](t);
    endHerd(herd); updateWheat(t); updateFence(t);
    F.wheat.uTime.value = t; F.windmill.rotation.z = -t * 2.4;
    glow.position.copy(SUN_DIR).multiplyScalar(330); glow.position.y = 40;
    camSet(c.pos, c.tgt, c.fov);
    camera.updateMatrixWorld();
  }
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
  window.overlayEvents = overlayEvents;
  window.DURATION = DURATION;
  window.renderFrame(0);
  window.ready = true;
}
init().catch(e => { console.error(e); window.initError = String(e && e.stack || e); });
