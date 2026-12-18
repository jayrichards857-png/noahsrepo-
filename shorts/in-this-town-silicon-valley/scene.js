// "In this town: Silicon Valley" — a 15 s vertical Roblox-style meme. Every frame is a pure function of t.
import { THREE, clamp, lerp, range, ease, easeOut, rng, V, mat, mesh, box, cyl, at, createRenderer } from './engine.js';
import { makeBlocky, rest, arm, blink, brows, sit, neutral } from './blocky.js';

const DURATION = 15;
const q = new URLSearchParams(location.search);
const { scene, camera, composer, camSet } = createRenderer({ ao: q.get('ao') !== '0', fov: 40 });
const stage = document.getElementById('stage'); stage.prepend(composer.renderer ? composer.renderer.domElement : document.querySelector('canvas'));

const hemi = new THREE.HemisphereLight('#cfe0ff', '#3a3550', 1.2); scene.add(hemi);
const key = new THREE.DirectionalLight('#ffffff', 2.2); key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.bias = -0.0004; key.shadow.normalBias = 0.02;
scene.add(key, key.target); const sc = key.shadow.camera; sc.left = sc.bottom = -14; sc.right = sc.top = 14; sc.far = 80;
const glow = new THREE.PointLight('#9fd0ff', 0, 4); scene.add(glow);

// canvas text textures for signs, the whiteboard and the laptop screen
const tex = (w, h, bg, draw) => { const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'); g.fillStyle = bg; g.fillRect(0, 0, w, h); draw(g); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; };
const txt = (g, s, x, y, size, color, weight = 800, font = 'Rubik') => { g.font = `${weight} ${size}px ${font}, sans-serif`; g.fillStyle = color; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(s, x, y); };
const plane = (w, h, t, emissive = 0) => mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshStandardMaterial({ map: t, roughness: 0.7, emissive: emissive ? '#ffffff' : '#000000', emissiveMap: emissive ? t : null, emissiveIntensity: emissive }), { cast: false });

// ---------- the town: a night street of little houses, a startup billboard, the town sign ----------
const town = new THREE.Group(); scene.add(town);
at(mesh(box(80, 0.2, 80), mat('#3c4a3a')), 0, -0.1, 0, town);                       // grass
at(mesh(box(80, 0.02, 7), mat('#3a3d48')), 0, 0.01, 3, town);                       // road
for (const z of [-1.2, 7.2]) at(mesh(box(80, 0.12, 2.4), mat('#8a8c94')), 0, 0.06, z, town);   // sidewalks
for (let x = -36; x < 36; x += 4) at(mesh(box(1.8, 0.03, 0.18), mat('#e8e2c8', { emissive: '#e8e2c8', ei: 0.15 })), x, 0.03, 3, town);
const R = rng(7), houseCols = ['#b84a3e', '#4a6ab0', '#e0b04a', '#5a9a6a', '#9a5ab0', '#d87a3a'];
for (let i = 0; i < 9; i++) {
  const x = -16 + i * 4.2, h = at(new THREE.Group(), x, 0, -6 - R() * 1.5, town), w = 3.4, d = 3.2, hh = 2.6 + R() * 0.8;
  at(mesh(box(w, hh, d), mat(houseCols[i % 6])), 0, hh / 2, 0, h);
  const roof = at(mesh(new THREE.ConeGeometry(w * 0.78, 1.5, 4), mat('#3a2e2e')), 0, hh + 0.75, 0, h); roof.rotation.y = Math.PI / 4; roof.scale.z = d / w;
  for (const wx of [-0.8, 0.8]) at(mesh(box(0.6, 0.6, 0.05), mat('#ffd98a', { emissive: '#ffcf6a', ei: R() < 0.7 ? 1.4 : 0.1 })), wx, hh * 0.6, d / 2 + 0.03, h);
  at(mesh(box(0.7, 1.3, 0.05), mat('#4a2e1e')), 0, 0.65, d / 2 + 0.03, h);
}
for (const x of [-8, 0, 8, 16]) { at(mesh(cyl(0.06, 0.08, 3.4, 6), mat('#2a2c34')), x, 1.7, -0.3, town); at(mesh(box(0.5, 0.18, 0.3), mat('#fff2c0', { emissive: '#ffe6a0', ei: 2 })), x, 3.4, -0.1, town); }
const bb = tex(1024, 512, '#1b2a6b', g => { txt(g, 'YOUR STARTUP', 512, 150, 96, '#ffffff'); txt(g, 'COULD BE WORTH', 512, 260, 70, '#9fd0ff'); txt(g, '$1,000,000,000', 512, 380, 110, '#ffd84a', 900); });
const board = at(new THREE.Group(), 3.2, 0, -11, town); for (const s of [-1, 1]) at(mesh(cyl(0.12, 0.12, 6, 6), mat('#2a2c34')), 2.4 * s, 3, 0, board);
at(plane(7, 3.5, bb, 0.6), 0, 6.2, 0.1, board);
const sign = tex(1024, 400, '#2f6b3a', g => { g.strokeStyle = '#ffffff'; g.lineWidth = 14; g.strokeRect(20, 20, 984, 360); txt(g, 'WELCOME TO', 512, 120, 72, '#ffffff', 700); txt(g, 'SILICON VALLEY', 512, 250, 120, '#ffffff', 800); txt(g, 'pop. 3 billionaires + you', 512, 340, 44, '#cfe8d0', 500); });
const ts = at(new THREE.Group(), -1.5, 0, -2.6, town); for (const s of [-1, 1]) at(mesh(cyl(0.06, 0.06, 1.6, 6), mat('#6a5a4a')), 1.05 * s, 0.8, 0, ts);
at(plane(2.6, 1.02, sign, 0.25), 0, 1.75, 0.04, ts); ts.rotation.y = 0.25;

// ---------- the tiny office: one desk, one laptop, one whiteboard with the worst idea in the valley ----------
const office = new THREE.Group(); scene.add(office); office.position.set(100, 0, 0);
at(mesh(box(4.2, 0.1, 4), mat('#8a6a4a')), 0, -0.05, 0, office);
at(mesh(box(4.2, 3, 0.1), mat('#d8dde6')), 0, 1.5, -1.6, office); at(mesh(box(0.1, 3, 4), mat('#c8ced8')), -2.1, 1.5, 0.4, office); at(mesh(box(0.1, 3, 4), mat('#c8ced8')), 2.1, 1.5, 0.4, office);
const desk = at(new THREE.Group(), 0, 0, 0.35, office); at(mesh(box(1.5, 0.06, 0.7), mat('#f0f0f0')), 0, 0.56, 0, desk);
for (const sx of [-0.68, 0.68]) for (const sz of [-0.3, 0.3]) at(mesh(box(0.05, 0.56, 0.05), mat('#3a3a3a')), sx, 0.28, sz, desk);
const lap = at(new THREE.Group(), 0, 0.59, 0.02, desk); at(mesh(box(0.5, 0.025, 0.34), mat('#b8bcc4', { metal: 0.5, rough: 0.35 })), 0, 0.012, 0, lap);
const scr = tex(512, 320, '#0f1a2e', g => { txt(g, 'TOASTR', 256, 110, 70, '#ff7a4a', 900); txt(g, 'Tinder for toasters', 256, 190, 34, '#ffffff', 500); txt(g, 'users: 0', 256, 260, 32, '#7a8aa8', 500); });
const lid = at(new THREE.Group(), 0, 0.025, 0.17, lap); lid.rotation.x = 0.2; at(mesh(box(0.5, 0.33, 0.02), mat('#b8bcc4', { metal: 0.5, rough: 0.35 })), 0, 0.165, 0.012, lid);
const scrM = at(plane(0.46, 0.29, scr, 0.9), 0, 0.165, -0.002, lid); scrM.rotation.y = Math.PI;
const chair = at(new THREE.Group(), 0, 0, -0.55, office); at(mesh(box(0.5, 0.06, 0.45), mat('#2a2a30')), 0, 0.27, 0, chair); at(mesh(cyl(0.03, 0.03, 0.27, 6), mat('#555')), 0, 0.135, 0, chair);
at(mesh(box(0.5, 0.55, 0.06), mat('#2a2a30')), 0, 0.58, -0.22, chair);
const wb = tex(1024, 640, '#fbfbf6', g => { txt(g, 'STARTUP IDEA:', 512, 90, 64, '#2a4ab8', 800, 'Special Elite');
  txt(g, 'TINDER FOR TOASTERS', 512, 210, 78, '#d8382e', 900); txt(g, 'customers: 0', 300, 360, 56, '#2a2a2a', 500, 'Special Elite'); txt(g, 'revenue: $0', 300, 450, 56, '#2a2a2a', 500, 'Special Elite');
  g.strokeStyle = '#2a8a3a'; g.lineWidth = 8; g.beginPath(); g.moveTo(640, 520); g.lineTo(980, 520); g.stroke(); g.beginPath(); g.moveTo(640, 300); g.lineTo(640, 520); g.stroke(); txt(g, 'growth', 810, 570, 40, '#2a8a3a', 500, 'Special Elite');
  g.strokeStyle = '#d8382e'; g.lineWidth = 10; g.beginPath(); g.moveTo(650, 512); g.lineTo(970, 512); g.stroke(); });
at(plane(1.9, 1.19, wb, 0.15), 0.55, 1.75, -1.54, office);
const note = tex(256, 256, '#ffe45a', g => { txt(g, 'PIVOT', 128, 100, 56, '#333', 900, 'Special Elite'); txt(g, 'to AI?', 128, 170, 44, '#333', 500, 'Special Elite'); });
at(plane(0.28, 0.28, note, 0.1), -1.1, 1.45, -1.54, office).rotation.z = 0.1;

// confetti for the celebration (deterministic, a function of t only)
const CONF = Array.from({ length: 70 }, (_, i) => { const m = mesh(new THREE.PlaneGeometry(0.05, 0.08), new THREE.MeshBasicMaterial({ color: ['#ff4a6a', '#4ad0ff', '#ffd84a', '#6aff8a', '#c07aff'][i % 5], side: THREE.DoubleSide }), { cast: false }); scene.add(m); m.visible = false; return m; });

// ---------- the founder: fleece vest over a blue shirt, of course ----------
const F = makeBlocky({ seed: 77, skin: '#f0c8a0', hair: 'short', hairColor: '#4a3020', shirt: '#7aa6d8', vest: '#2a3448', sleeves: 'long', pants: '#c8b48a', shoes: '#f4f4f4' });
scene.add(F.root);
const pointArm = (P, i, target) => { P.root.updateMatrixWorld(true); const sh = P.arms[i].sh, l = P.body.worldToLocal(target.clone()).sub(sh.position); l.normalize(); sh.rotation.set(Math.atan2(-l.z, -l.y), 0, Math.asin(clamp(l.x, -1, 1))); };
const lookAt = (P, target, k = 1) => { P.root.updateMatrixWorld(true); const l = P.body.worldToLocal(target.clone()), hp = P.neck.position; P.neck.rotation.set(clamp(-Math.atan2(l.y - hp.y - 0.25, Math.hypot(l.x - hp.x, l.z - hp.z)), -0.6, 0.6) * k, clamp(Math.atan2(l.x - hp.x, l.z - hp.z), -1.1, 1.1) * k, 0); };
const smile = (P, k = 1) => { neutral(P); P.smile.scale.set(0.95, 0.3 + 0.3 * k, 0.6); };
const light = (top, keyC, ki, dir, hemiK, exp) => { scene.background = new THREE.Color(top); hemi.intensity = hemiK; key.color.set(keyC); key.intensity = ki; key.position.copy(dir).multiplyScalar(30); key.target.position.set(0, 0, 0); composer.renderer && (composer.renderer.toneMappingExposure = exp); };

const SHOTS = [
  // 1. "In this town, everybody wants to become a billionaire": the founder on the sidewalk under the billboard, night
  [0, 4.0, t => { town.visible = true; office.visible = false; light('#1c2550', '#c8d4ff', 2.0, V(-0.3, 0.8, 1.0), 1.6, 1.12); key.target.position.set(0, 0, 0);
    rest(F); F.root.position.set(0.6, 0.12, -1.2); F.root.rotation.set(0, 0.0, 0); smile(F, 0.6); blink(F, t);
    arm(F, 0, 0.03 * Math.sin(t * 1.6), 0.06); arm(F, 1, -0.03 * Math.sin(t * 1.6), 0.06); F.body.rotation.y = 0.05 * Math.sin(t * 0.9);
    const u = ease(range(t, 0, 4)); camSet(V(lerp(0.9, 0.75, u), lerp(1.55, 1.5, u), lerp(4.6, 3.6, u)), V(0.35, 2.0, -3), 46); }],
  // 2. "Everybody's pitching investors...": in his tiny office he types away at Tinder for toasters
  [4.0, 8.6, t => { town.visible = false; office.visible = true; light('#20242c', '#fff2e0', 1.8, V(0.5, 1, 0.8), 1.1, 1.05);
    key.target.position.set(100, 0, 0); key.position.set(115, 30, 24);
    rest(F); F.root.position.set(100, 0, -0.42); F.root.rotation.set(0, 0, 0); sit(F, 0.29); F.body.rotation.x = 0.12; smile(F, 0.4); blink(F, t, 0.3);
    for (const i of [0, 1]) { const tap = Math.max(0, Math.sin(t * 22 + i * 2.1)) * 0.03; pointArm(F, i, V(100 + (i ? 0.12 : -0.12), 0.64 + tap, 0.28)); }
    lookAt(F, V(100, 0.7, 0.4), 0.8); glow.position.set(100, 0.85, 0.2); glow.intensity = 0.4;
    const u = ease(range(t, 4.0, 8.6)); camSet(V(100 + lerp(0.6, 0.45, u), lerp(1.4, 1.3, u), lerp(2.9, 2.4, u)), V(100.05, 1.05, -0.7), 40); }],
  // 3. "But this guy? He's still pre-revenue.": he looks up at us... then leaps up and celebrates anyway (customers: 0)
  [8.6, 11.85, t => { town.visible = false; office.visible = true; light('#20242c', '#fff2e0', 1.8, V(0.5, 1, 0.8), 1.15, 1.05); key.target.position.set(100, 0, 0); key.position.set(115, 30, 24);
    const cel = t > 10.35, k = range(t, 10.35, 10.6);
    rest(F); F.root.rotation.set(0, 0, 0); blink(F, t, 0.7); chair.position.z = cel ? -0.95 : -0.55;
    if (!cel) { F.root.position.set(100, 0, -0.42); sit(F, 0.29); for (const i of [0, 1]) pointArm(F, i, V(100 + (i ? 0.12 : -0.12), 0.64, 0.28)); lookAt(F, camera.position, ease(range(t, 8.75, 9.1))); smile(F, 0.5); brows(F, 0.6 * range(t, 9.2, 9.5), 0); }
    else { const hop = Math.abs(Math.sin((t - 10.35) * 9)) * 0.28 * k; F.root.position.set(100, hop, -0.3); F.root.rotation.y = 0;
      const wv = Math.sin((t - 10.35) * 18) * 0.25; arm(F, 0, -2.9 + wv, 0.35); arm(F, 1, -2.9 - wv, 0.35); lookAt(F, camera.position, 0.9); F.open.visible = true; F.smile.visible = false; brows(F, 1, 0);
      CONF.forEach((m, i) => { const r = rng(i * 13 + 5), x0 = (r() - 0.5) * 2.4, z0 = (r() - 0.5) * 1.6, dl = r() * 0.3, u = t - 10.4 - dl; if (u < 0) { m.visible = false; return; }
        m.visible = true; m.position.set(100 + x0 + Math.sin(u * 3 + i) * 0.12, 2.5 - u * (0.8 + r() * 0.5), z0); m.rotation.set(u * 5 + i, u * 4, i); }); }
    const u = ease(range(t, 8.6, 11.85)); camSet(V(100 + lerp(0.45, 0.35, u), lerp(1.3, 1.35, u), lerp(2.4, 2.9, u)), V(100.0, 1.15, -0.6), 40); }],
  // 4. end card: he points at the viewer. "Play Silicon Valley on Roblox!"
  [11.85, 15, t => { town.visible = true; office.visible = false; light('#1c2550', '#c8d4ff', 2.0, V(-0.3, 0.8, 1.0), 1.6, 1.12); key.target.position.set(0, 0, 0);
    rest(F); F.root.position.set(0.6, 0.12, -1.2); F.root.rotation.set(0, 0.05, 0); smile(F, 1); blink(F, t, 0.2);
    const p = easeOut(range(t, 11.9, 12.2)), cp = V(0.75, 1.55, 3.4); F.root.updateMatrixWorld(true); pointArm(F, 0, cp.clone()); F.arms[0].sh.rotation.x *= p; F.arms[0].sh.rotation.z *= p; arm(F, 1, 0, 0.06);
    lookAt(F, cp, 0.9); brows(F, 0.4, 0);
    camSet(V(0.75, 1.55, lerp(3.6, 3.3, ease(range(t, 11.85, 15)))), V(0.65, 1.95, -1.2), 40); }],
];
window.renderFrame = tIn => {
  const t = Math.min(tIn, DURATION - 1 / 30); const sh = SHOTS.find(s => t >= s[0] && t < s[1]) || SHOTS[SHOTS.length - 1];
  CONF.forEach(m => m.visible = false); chair.position.z = -0.55; board.visible = t < 11.85; glow.intensity = 0; F.open && (F.open.visible = false); F.neck.rotation.set(0, 0, 0); F.body.rotation.set(0, 0, 0); F.body.position.y = 0.74; F.root.position.y = 0;
  sh[2](t); window.updateOverlay && window.updateOverlay(t); composer.render();
};
(async () => { await document.fonts.ready; window.renderFrame(0); window.ready = true; })();
