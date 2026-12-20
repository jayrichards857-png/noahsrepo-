// Sets for "The Great Molasses Flood": Commercial Street in Boston's North End, 15 January 1919.
//   x runs along Commercial Street (north-west to south-east), z = 0 is the middle of the street; the harbor side is -z.
//   The Purity Distilling Company's molasses tank (about 50 ft tall and 90 ft across) stands on the harbor side next to the
//   Atlantic Avenue Elevated, with a fire station on a pier (Engine 31), a clapboard house and a freight shed beside it.
//   Brick tenements line the inland side; beyond them a wide city of blocks fills the distance (the North End, downtown
//   with the Custom House Tower, Charlestown across the water with the Bunker Hill Monument), so the street reads as part
//   of a big city.
// The molasses itself is a height field over the street that the scene drives with a front radius and a depth profile.
import { THREE, mat, mesh, box, cyl, at, rng, V, mergeGeometries } from './engine.js';
const sm = (c, rough = 0.85, extra = {}) => mat(c, { rough, flat: false, ...extra });
const hash2 = (i, j) => { const h = Math.sin(i * 127.1 + j * 311.7) * 43758.5453; return h - Math.floor(h); };
function canvasTex(w, h, draw, rep = [1, 1]) { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep[0], rep[1]); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t; }
const texMat = (t, rough = 0.9, extra = {}) => new THREE.MeshStandardMaterial({ map: t, roughness: rough, ...extra });
const rep = (t, x, y) => { const c = t.clone(); c.repeat.set(x, y); c.needsUpdate = true; return c; };
const speck = (g, w, h, n, cols, r, smin = 1, smax = 3) => { for (let i = 0; i < n; i++) { g.fillStyle = cols[Math.floor(r() * cols.length)]; const s = smin + r() * (smax - smin); g.fillRect(r() * w, r() * h, s, s); } };
const G = (geo, x, y, z, ry = 0, s = null) => { const g = geo.clone(); if (s) g.scale(...s); if (ry) g.rotateY(ry); g.translate(x, y, z); return g; };

export const S = {}, H = {};
export const TEX = {};
export const TANK = V(0, 0, -24), TANK_R = 13.7, TANK_H = 15.2, NPAN = 24;
export const EL_Y = 5.6;
export const HOUSE = V(-22, 0, -14.5), FIREHOUSE = V(-37, 0, -17), SHED = V(29, 0, -17.5);
export const XST = [4, 11];                                    // the side street running inland off Commercial Street
export const WATER_Y = -1.3, BULK_Z = -42;

function makeTextures() {
  const r = rng(1919);
  const brick = (base, rgb) => (g, w, h) => { g.fillStyle = base; g.fillRect(0, 0, w, h);
    for (let y = 0; y < h; y += 8) for (let x = -8 + (y / 8 % 2) * 8; x < w; x += 16) { const v = r(); g.fillStyle = `rgb(${rgb[0] + v * 30},${rgb[1] + v * 18},${rgb[2] + v * 14})`; g.fillRect(x + 1, y + 1, 14, 6); }
    speck(g, w, h, 500, ['rgba(30,20,14,0.25)', 'rgba(230,210,190,0.08)'], r, 1, 3); };
  TEX.brick = canvasTex(256, 256, brick('#5a3a2e', [128, 64, 46]), [2, 2]);
  // an upper-floor facade bay: brick, one tall sash window with a stone lintel and sill; repeats per bay and storey
  const bay = (base, rgb, win, trim) => canvasTex(192, 204, (g, w, h) => { brick(base, rgb)(g, w, h);
    g.fillStyle = trim; g.fillRect(58, 28, 76, 12); g.fillRect(54, 160, 84, 10);
    g.fillStyle = '#1e1a18'; g.fillRect(64, 40, 64, 120); g.fillStyle = win; g.fillRect(68, 44, 56, 54); g.fillRect(68, 102, 56, 54);
    g.fillStyle = 'rgba(255,240,210,0.12)'; g.fillRect(68, 44, 22, 54); g.fillStyle = '#e8e0d0'; g.fillRect(68, 97, 56, 5); g.fillRect(94, 44, 4, 112);
    if (r() < 2) { g.fillStyle = 'rgba(230,220,200,0.55)'; g.fillRect(70, 46, 14, 50); g.fillRect(108, 46, 14, 50); } });
  TEX.bayA = bay('#5a3a2e', [128, 64, 46], '#3a4652', '#c8bca4');
  TEX.bayB = bay('#4a3428', [104, 58, 40], '#34404a', '#b8ac94');
  TEX.bayC = bay('#6a5040', [150, 104, 80], '#3a4250', '#d8ccb4');
  // ground-floor shopfronts: a sign band, two big display windows and a door
  const SIGNS = ['GROCERY', 'MEATS', 'BAKERY', 'SALOON', 'TAILOR', 'HARDWARE', 'FRUIT', 'COFFEE', 'SHOES', 'DRY GOODS'];
  TEX.shops = SIGNS.map((s, i) => canvasTex(384, 192, (g, w, h) => { const cols = ['#2a3a2e', '#3a2a22', '#22303a', '#3a3422', '#3a2230'];
    g.fillStyle = cols[i % 5]; g.fillRect(0, 0, w, h); g.fillStyle = '#1a1612'; g.fillRect(0, 0, w, 44);
    g.font = '700 30px "Playfair Display"'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#e8d8a8'; g.fillText(s, w / 2, 24);
    g.fillStyle = '#1a1612'; for (const x0 of [16, 236]) { g.fillRect(x0, 60, 132, 110); g.fillStyle = '#4a5662'; g.fillRect(x0 + 6, 66, 120, 98); g.fillStyle = 'rgba(255,236,200,0.18)'; g.fillRect(x0 + 6, 66, 40, 98); g.fillStyle = '#1a1612'; }
    g.fillStyle = '#20160e'; g.fillRect(162, 60, 60, 132); g.fillStyle = '#3a4652'; g.fillRect(170, 68, 44, 50); }));
  TEX.setts = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#34322e'; g.fillRect(0, 0, w, h);
    for (let y = 0; y < h; y += 16) for (let x = (y / 16 % 2) * 12; x < w; x += 24) { const v = r(); g.fillStyle = `rgb(${86 + v * 30},${82 + v * 26},${76 + v * 24})`; g.fillRect(x + 1.5, y + 1.5, 21, 13); }
    speck(g, w, h, 900, ['rgba(20,18,16,0.3)', 'rgba(200,190,180,0.08)'], r, 1, 2); }, [60, 4]);
  TEX.walk = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#5a3e32'; g.fillRect(0, 0, w, h);
    for (let y = 0; y < h; y += 16) for (let x = (y / 16 % 2) * 16; x < w; x += 32) { const v = r(); g.fillStyle = `rgb(${120 + v * 24},${78 + v * 18},${60 + v * 14})`; g.fillRect(x + 1, y + 1, 30, 14); }
    speck(g, w, h, 600, ['rgba(30,20,14,0.25)'], r, 1, 2); }, [60, 1]);
  TEX.dirt = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#5e5446'; g.fillRect(0, 0, w, h); speck(g, w, h, 4000, ['rgba(40,34,26,0.35)', 'rgba(140,128,108,0.25)', 'rgba(90,80,64,0.4)'], r, 1, 4); }, [24, 10]);
  TEX.clap = canvasTex(128, 128, (g, w, h) => { for (let y = 0; y < h; y += 8) { const v = r(); g.fillStyle = `rgb(${200 + v * 20},${196 + v * 20},${184 + v * 18})`; g.fillRect(0, y, w, 8); g.fillStyle = 'rgba(0,0,0,0.28)'; g.fillRect(0, y + 7, w, 1); } }, [3, 3]);
  TEX.corr = canvasTex(64, 64, (g, w, h) => { for (let x = 0; x < w; x++) { const v = 0.5 + 0.5 * Math.sin(x / w * Math.PI * 8); g.fillStyle = `rgb(${70 + v * 40},${72 + v * 40},${74 + v * 38})`; g.fillRect(x, 0, 1, h); } speck(g, w, h, 120, ['rgba(110,60,30,0.35)'], r, 1, 4); }, [8, 2]);
  TEX.planks = canvasTex(256, 256, (g, w, h) => { for (let x = 0; x < w; x += 32) { const v = r(); g.fillStyle = `rgb(${96 + v * 30},${76 + v * 22},${56 + v * 14})`; g.fillRect(x, 0, 31, h); g.fillStyle = 'rgba(20,14,8,0.5)'; g.fillRect(x + 31, 0, 1, h); } speck(g, w, h, 500, ['rgba(30,20,12,0.25)'], r, 1, 3); }, [8, 8]);
  // the tank's steel: courses of plates with lap seams and rows of rivets (light, tinted by the paint colour)
  TEX.plate = canvasTex(256, 512, (g, w, h) => { g.fillStyle = '#d8d6d2'; g.fillRect(0, 0, w, h);
    const course = h / 7; for (let k = 0; k < 7; k++) { const y = k * course; g.fillStyle = 'rgba(0,0,0,0.25)'; g.fillRect(0, y, w, 3); g.fillStyle = 'rgba(255,255,255,0.2)'; g.fillRect(0, y + 3, w, 2);
      for (let x = 4; x < w; x += 9) { g.fillStyle = 'rgba(40,36,32,0.55)'; g.beginPath(); g.arc(x, y + 9, 2.2, 0, 7); g.fill(); g.beginPath(); g.arc(x + 4, y + 16, 2.2, 0, 7); g.fill(); }
      const vx = (k % 2 ? 0.25 : 0.75) * w; g.fillStyle = 'rgba(0,0,0,0.22)'; g.fillRect(vx, y, 3, course); for (let yy = y + 12; yy < y + course - 4; yy += 9) { g.fillStyle = 'rgba(40,36,32,0.5)'; g.beginPath(); g.arc(vx - 6, yy, 2, 0, 7); g.fill(); g.beginPath(); g.arc(vx + 9, yy + 4, 2, 0, 7); g.fill(); } }
    speck(g, w, h, 700, ['rgba(80,60,40,0.12)', 'rgba(255,255,255,0.08)'], r, 1, 4); }, [1, 1]);
  // leak streaks: dark runs down from the seams (alpha)
  TEX.leak = canvasTex(1024, 512, (g, w, h) => { g.clearRect(0, 0, w, h);
    for (let i = 0; i < 70; i++) { const x = r() * w, y0 = Math.floor(r() * 7) * h / 7 + 8, len = 30 + r() * 220, wd = 2 + r() * 7; const gr = g.createLinearGradient(0, y0, 0, y0 + len); gr.addColorStop(0, 'rgba(40,18,6,0.95)'); gr.addColorStop(1, 'rgba(40,18,6,0)'); g.fillStyle = gr; g.fillRect(x, y0, wd, len); g.beginPath(); g.arc(x + wd / 2, y0 + len * 0.8, wd * 0.7, 0, 7); g.fill(); } }, [1, 1]);
  TEX.sign31 = canvasTex(512, 96, (g, w, h) => { g.fillStyle = '#ece4cc'; g.fillRect(0, 0, w, h); g.strokeStyle = '#3a2a22'; g.lineWidth = 5; g.strokeRect(6, 6, w - 12, h - 12); g.font = '700 50px "Playfair Display"'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#5a1a14'; g.fillText('ENGINE  31', w / 2, h / 2 + 3); });
  TEX.water = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#7a8a90'; g.fillRect(0, 0, w, h); for (let i = 0; i < 260; i++) { g.fillStyle = r() < 0.5 ? 'rgba(255,255,255,0.18)' : 'rgba(20,40,50,0.2)'; g.fillRect(r() * w, r() * h, 10 + r() * 30, 1.5); } }, [80, 80]);
}

// ================= PROPS =================
export function makeLamp() { const g = new THREE.Group(), m = sm('#1e2224', 0.5, { metal: 0.4 });
  at(mesh(cyl(0.07, 0.11, 3.6, 8), m), 0, 1.8, 0, g); at(mesh(cyl(0.16, 0.16, 0.3, 8), m), 0, 0.15, 0, g);
  at(mesh(box(0.34, 0.06, 0.34), m), 0, 3.62, 0, g); at(mesh(box(0.28, 0.4, 0.28), sm('#e8e0c8', 0.3, { emissive: '#3a3020', ei: 0.4 })), 0, 3.85, 0, g); at(mesh(new THREE.ConeGeometry(0.26, 0.2, 4), m), 0, 4.15, 0, g).rotation.y = Math.PI / 4;
  return g; }
export function makeBarrel() { const g = new THREE.Group(); at(mesh(cyl(0.3, 0.3, 0.82, 12), sm('#7a5434', 0.85)), 0, 0.41, 0, g); for (const y of [0.12, 0.7]) at(mesh(cyl(0.31, 0.31, 0.05, 12), sm('#2a2622', 0.5, { metal: 0.5 })), 0, y, 0, g); return g; }
export function makePail() { const g = new THREE.Group(); at(mesh(cyl(0.13, 0.1, 0.24, 10, 1, true), Object.assign(sm('#8a8a86', 0.4, { metal: 0.6 }), { side: THREE.DoubleSide })), 0, 0.12, 0, g); at(mesh(cyl(0.1, 0.1, 0.01, 10), sm('#8a8a86', 0.4, { metal: 0.6 })), 0, 0.005, 0, g);
  const fill = at(mesh(cyl(0.122, 0.122, 0.01, 10), sm('#2a1206', 0.15)), 0, 0.05, 0, g); fill.userData.noClip = true; g.userData.fill = fill; return g; }
export function makeBrush() { const g = new THREE.Group(); at(mesh(cyl(0.018, 0.018, 1.0, 6), sm('#8a6a44')), 0, 0.5, 0, g); at(mesh(box(0.16, 0.12, 0.06), sm('#3a2a1e')), 0, 1.04, 0, g); at(mesh(box(0.15, 0.06, 0.05), sm('#4a2a16', 0.6)), 0, 1.12, 0, g); return g; }
export function makeShovel() { const g = new THREE.Group(); at(mesh(cyl(0.02, 0.02, 1.1, 6), sm('#7a5a3a')), 0, 0.55, 0, g); at(mesh(box(0.22, 0.28, 0.025), sm('#5a5a58', 0.4, { metal: 0.5 })), 0, -0.12, 0, g); return g; }
// an El car of 1919: a long wooden-bodied car with a clerestory roof, windows and end doors (body 14 m long)
export function makeElCar() { const g = new THREE.Group(), body = sm('#5a3420', 0.7), trim = sm('#c9a640', 0.4, { metal: 0.6 }), dk = sm('#1a1614', 0.6), glass = sm('#2a3440', 0.2);
  at(mesh(box(2.6, 2.4, 14), body), 0, 1.7, 0, g); at(mesh(box(2.4, 0.35, 13.6), sm('#2a2622', 0.7)), 0, 3.08, 0, g); at(mesh(box(1.4, 0.4, 12.8), sm('#2a2622', 0.7)), 0, 3.42, 0, g);
  for (let k = -5; k <= 5; k++) for (const s of [-1, 1]) at(mesh(box(0.02, 0.8, 0.8), glass), s * 1.31, 2.15, k * 1.15, g);
  for (const s of [-1, 1]) { at(mesh(box(2.62, 0.06, 14.02), trim), 0, 1.65, 0, g); at(mesh(box(2.2, 0.6, 0.6), dk), 0, 0.3, s * 5, g); }
  return g; }
// a moored ship: hull, deck, masts with yards and an optional funnel (len metres)
export function makeShip(len = 50, o = {}) { const g = new THREE.Group(), hull = sm(o.hull || '#1e1e22', 0.7), w = len * 0.17;
  const hs = new THREE.Shape(); hs.moveTo(-w / 2, 0); hs.lineTo(w / 2, 0); hs.lineTo(w / 2 * 0.86, -len * 0.08); hs.lineTo(-w / 2 * 0.86, -len * 0.08); hs.closePath();
  const hg = new THREE.ExtrudeGeometry(hs, { depth: len * 0.84, bevelEnabled: false }); hg.translate(0, 0, -len * 0.42); at(mesh(hg, hull), 0, len * 0.06, 0, g);
  const bow = new THREE.ConeGeometry(w / 2, len * 0.16, 4, 1); bow.rotateX(Math.PI / 2); bow.rotateZ(Math.PI / 4); bow.scale(1, 0.7, 1); at(mesh(bow, hull), 0, len * 0.03, len * 0.5, g);
  at(mesh(box(w * 0.94, 0.1, len * 0.84), sm('#8a7458', 0.9)), 0, len * 0.062, 0, g);
  at(mesh(box(w * 0.5, len * 0.04, len * 0.16), sm(o.house || '#e8e2d4', 0.7)), 0, len * 0.08, -len * 0.1, g);
  const masts = o.masts ?? 3; for (let i = 0; i < masts; i++) { const z = len * (0.3 - i * 0.28), mh = len * 0.55; at(mesh(cyl(0.18, 0.28, mh, 6), sm('#6a4a2e')), 0, len * 0.06 + mh / 2, z, g);
    if (o.yards !== false) for (let k = 0; k < 3; k++) at(mesh(cyl(0.1, 0.1, w * (1.4 - k * 0.3), 5), sm('#6a4a2e')), 0, len * 0.06 + mh * (0.45 + k * 0.17), z, g).rotation.z = Math.PI / 2; }
  if (o.funnel) at(mesh(cyl(w * 0.12, w * 0.12, len * 0.14, 10), sm(o.funnel, 0.6)), 0, len * 0.15, -len * 0.05, g);
  g.traverse(m => { if (m.isMesh) m.castShadow = false; });
  return g; }

// ================= CITY MATERIAL: windows from world position (for the instanced far city) =================
function cityMat() { const m = new THREE.MeshStandardMaterial({ roughness: 0.92, color: '#ffffff' });
  m.onBeforeCompile = sh => {
    sh.vertexShader = 'varying vec3 vWP; varying vec3 vWN;\n' + sh.vertexShader.replace('#include <project_vertex>', `#include <project_vertex>
      vec4 wq = vec4(transformed, 1.0); vec3 wn = objectNormal;
      #ifdef USE_INSTANCING
        wq = instanceMatrix * wq; wn = mat3(instanceMatrix) * wn;
      #endif
      vWP = (modelMatrix * wq).xyz; vWN = normalize(mat3(modelMatrix) * wn);`);
    sh.fragmentShader = 'varying vec3 vWP; varying vec3 vWN;\n' + sh.fragmentShader.replace('#include <color_fragment>', `#include <color_fragment>
      if (abs(vWN.y) < 0.5) { float u = abs(vWN.x) > 0.5 ? vWP.z : vWP.x; float fu = fract(u / 2.7), fv = fract(vWP.y / 3.3);
        float w = step(0.32, fu) * step(fu, 0.68) * step(0.28, fv) * step(fv, 0.82) * step(3.0, vWP.y);
        float hh = fract(sin(dot(floor(vec2(u / 2.7, vWP.y / 3.3)), vec2(12.9898, 78.233))) * 43758.5453);
        diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.10, 0.12, 0.14) + hh * 0.12, w * 0.85);
        diffuseColor.rgb *= 0.92 + 0.08 * step(0.92, fract(vWP.y / 3.3)); }
      else diffuseColor.rgb *= 0.55;`);
  };
  return m; }

// ================= THE MOLASSES =================
// height field over x in [-70, 70], z in [-46, 23] (0.5 m cells). setFlood(state) sets heights from a profile.
const FX0 = -70, FX1 = 70, FZ0 = -46, FZ1 = 23, CELL = 0.5;
function buildFlood(g) {
  const nx = Math.round((FX1 - FX0) / CELL), nz = Math.round((FZ1 - FZ0) / CELL);
  const geo = new THREE.PlaneGeometry(FX1 - FX0, FZ1 - FZ0, nx, nz); geo.rotateX(-Math.PI / 2); geo.translate((FX0 + FX1) / 2, 0, (FZ0 + FZ1) / 2);
  const m = new THREE.MeshStandardMaterial({ color: '#341608', roughness: 0.34, metalness: 0.0, emissive: new THREE.Color('#0e0400'), emissiveIntensity: 1 });
  const fl = mesh(geo, m, { cast: false, receive: true }); fl.userData.noClip = true; fl.frustumCulled = false; g.add(fl);
  const pos = geo.attributes.position, n = pos.count, X = new Float32Array(n), Z = new Float32Array(n), D = new Float32Array(n), A = new Float32Array(n), MASK = new Float32Array(n);
  for (let i = 0; i < n; i++) { const x = pos.getX(i), z = pos.getZ(i); X[i] = x; Z[i] = z; const dx = x - TANK.x, dz = z - TANK.z; D[i] = Math.hypot(dx, dz); A[i] = Math.atan2(dx, dz);
    // where the molasses can go: everything but the inland blocks; it thins out up the side street and pours over the bulkhead
    let k = 1; if (z > 7.4) { const inX = x > XST[0] + 0.3 && x < XST[1] - 0.3; k = inX ? 1 - Math.min(1, Math.max(0, (z - 12) / 10)) : 0; }
    if (z < BULK_Z + 1) k *= Math.max(0, (z - (BULK_Z - 3)) / 4);
    k *= Math.min(1, Math.max(0, (FX1 - Math.abs(x)) / 6)); MASK[i] = k; }
  fl.userData.F = { pos, n, X, Z, D, A, MASK };
  return fl; }
// state: { tau, mode: 'flow' | 'residue', calm }
export function setFlood(fl, st, t) {
  const { pos, n, X, Z, D, A, MASK } = fl.userData.F, tau = st.tau;
  fl.visible = true;
  if (st.mode === 'residue') { for (let i = 0; i < n; i++) { const nz = Math.sin(X[i] * 0.37 + Z[i] * 0.21) * Math.sin(X[i] * 0.13 - Z[i] * 0.41) + 0.4 * Math.sin(X[i] * 1.1 + Z[i] * 0.7);
      const walk = Z[i] > 5.4 && Z[i] < 7.7 ? 0.15 : 0, h = MASK[i] > 0.5 && D[i] > TANK_R + 1 && nz > -0.1 && D[i] < 52 ? walk + 0.03 + 0.02 * nz : -0.4; pos.setY(i, h); }
    pos.needsUpdate = true; fl.geometry.computeVertexNormals(); return; }
  const R0 = TANK_R, R = R0 + 48 * (1 - Math.exp(-Math.max(0, tau) / 2.8)), RMAX = R0 + 48;
  const lin = 2.6 + 10.6 * Math.exp(-Math.max(0, tau) / 0.85);                     // level inside the burst tank
  const P = 1.25 + 2.3 * Math.exp(-Math.max(0, tau) / 2.0);                           // depth behind the crest
  const hc = 0.8 + 7.8 * Math.exp(-(R - 14) / 30) * Math.min(1, 0.25 + Math.max(0, tau) / 0.45), crestK = Math.exp(-Math.max(0, tau - 3.5) / 1.4);
  const calm = st.calm || 0, NOSE = 1.2 + 1.2 * crestK;
  for (let i = 0; i < n; i++) { const d = D[i]; let h;
    if (tau <= 0) h = -0.5;
    else if (d < R0) h = lin;
    else if (d <= R) { const base = lin + (P * (1 - 0.45 * Math.min(1, (d - R0) / (RMAX - R0))) - lin) * Math.min(1, (d - R0) / 10) ** 0.7;
      h = base + Math.max(0, hc - base) * Math.exp(-(R - d) / 3.2) * crestK; }
    else if (d < R + NOSE) { const e = 1 - (d - R) / NOSE; const base = P * (1 - 0.45 * Math.min(1, (d - R0) / (RMAX - R0))); h = (base + Math.max(0, hc - base) * crestK) * Math.sin(e * Math.PI / 2) ** 0.6 - 0.05; }
    else h = -0.5;
    if (h > 0) { // ripples and lumps: bigger while it flows, slow and lazy once it settles
      const flow = 1 - calm, nearF = Math.exp(-Math.abs(R - d) / 4) * crestK; h += (0.18 * flow + 0.03) * Math.sin(d * 0.9 - t * (6 * flow + 0.6) + A[i] * 3) * Math.min(1, h) + 0.12 * flow * Math.sin(A[i] * 17 + d * 0.3 + t) * Math.min(1, h)
        + nearF * flow * (0.45 * Math.sin(A[i] * 41 + d * 1.3 - t * 5) + 0.3 * Math.sin(A[i] * 67 - t * 7 + d * 0.5)) * Math.min(1, h / 2);
      h = h * MASK[i] - (1 - MASK[i]) * 0.6; }
    pos.setY(i, h); }
  pos.needsUpdate = true; fl.geometry.computeVertexNormals();
}
// the molasses depth at a point (for floating debris and wading people): same profile as setFlood, without ripples
export function floodH(st, x, z) { const d = Math.hypot(x - TANK.x, z - TANK.z), tau = st.tau, R0 = TANK_R, R = R0 + 48 * (1 - Math.exp(-Math.max(0, tau) / 2.8)), RMAX = R0 + 48;
  if (st.mode === 'residue' || tau <= 0 || d > R) return 0; const lin = 2.6 + 10.6 * Math.exp(-tau / 0.85), P = 1.25 + 2.3 * Math.exp(-tau / 2.0); if (d < R0) return lin;
  return lin + (P * (1 - 0.45 * Math.min(1, (d - R0) / (RMAX - R0))) - lin) * Math.min(1, (d - R0) / 10) ** 0.7; }

// ================= THE STREET =================
function buildStreet(scene) {
  const g = new THREE.Group(); scene.add(g); S.street = g; const U = g.userData; const r = rng(115);
  // ground: the setts of Commercial Street, brick sidewalks, the cinder lots of the harbor side, the wharf
  at(mesh(new THREE.PlaneGeometry(240, 11).rotateX(-Math.PI / 2), texMat(rep(TEX.setts, 80, 4), 0.95), { cast: false }), 0, 0, 0, g);
  for (const s of [-1, 1]) { at(mesh(box(240, 0.15, 2.1), texMat(rep(TEX.walk, 120, 1), 0.92)), 0, 0.075, s * 6.55, g); at(mesh(box(240, 0.16, 0.14), sm('#8a8478', 0.9)), 0, 0.08, s * 5.55, g); }
  at(mesh(new THREE.PlaneGeometry(240, 34.6).rotateX(-Math.PI / 2), texMat(rep(TEX.dirt, 40, 6), 0.97), { cast: false }), 0, -0.01, -24.9, g);  // harbor-side lots
  at(mesh(new THREE.PlaneGeometry(3000, 1500).rotateX(-Math.PI / 2), sm('#4a4640', 0.97), { cast: false }), 0, -0.02, 757, g);              // inland, under the city
  at(mesh(new THREE.PlaneGeometry(7, 20).rotateX(-Math.PI / 2), texMat(rep(TEX.setts, 3, 8), 0.95), { cast: false }), (XST[0] + XST[1]) / 2, 0.003, 17.5, g);
  // streetcar rails down the middle
  for (const z of [-1.9, -0.5, 0.5, 1.9]) at(mesh(box(240, 0.03, 0.08), sm('#6a6660', 0.4, { metal: 0.7 }), { cast: false }), 0, 0.015, z, g);
  // the bulkhead and the water
  at(mesh(box(240, 1.4, 0.8), sm('#6a645a', 0.9)), 0, -0.7, BULK_Z, g);
  const wtex = TEX.water; const water = at(mesh(new THREE.PlaneGeometry(4000, 3000).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ map: wtex, color: '#6a7c84', roughness: 0.3, metalness: 0.15 }), { cast: false }), 0, WATER_Y, BULK_Z - 1500, g);
  water.userData.noClip = true; U.water = water;
  // a pier running out past the fire station, on pilings
  { const pm = texMat(rep(TEX.planks, 4, 8), 0.9); at(mesh(box(16, 0.3, 26), pm), -40, -0.15, BULK_Z - 13, g);
    const pil = []; for (let x = -47; x <= -33; x += 3.5) for (let z = BULK_Z - 1; z >= BULK_Z - 26; z -= 3.2) pil.push(G(cyl(0.18, 0.18, 2.2, 6), x, -1.2, z)); at(mesh(mergeGeometries(pil), sm('#3a2e22')), 0, 0, 0, g); }
  // ---- the Atlantic Avenue Elevated: steel columns at 12 m on both sides of the street, a girder deck with two tracks ----
  const steel = sm('#3e3c38', 0.6, { metal: 0.5 }), steelD = sm('#2e2c2a', 0.65, { metal: 0.5 });
  U.cols = []; U.segs = [];
  for (let x = -120; x <= 120; x += 12) for (const s of [-1, 1]) { const c = new THREE.Group(); c.position.set(x, 0, s * 2.9); g.add(c);
    at(mesh(box(0.42, EL_Y, 0.42), steel), 0, EL_Y / 2, 0, c); at(mesh(box(0.8, 0.25, 0.8), steelD), 0, 0.12, 0, c);
    const br = at(mesh(box(0.2, 1.4, 0.2), steel), 0, EL_Y - 0.7, -s * 0.5, c); br.rotation.x = s * 0.6; c.userData.x = x; c.userData.s = s; U.cols.push(c); }
  for (let x = -120; x < 120; x += 12) { const seg = new THREE.Group(); seg.position.set(x, EL_Y, 0); g.add(seg); const L = 12;
    for (const s of [-1, 1]) { at(mesh(box(L, 0.9, 0.3), steel), L / 2, 0.45, s * 2.9, seg); at(mesh(box(L, 0.7, 0.24), steelD), L / 2, 0.35, s * 1.0, seg); }
    for (let k = 0; k < 4; k++) at(mesh(box(0.3, 0.6, 6.0), steelD), 1.5 + k * 3, 0.3, 0, seg);
    at(mesh(box(L, 0.16, 6.4), sm('#4a3a2a', 0.9)), L / 2, 0.98, 0, seg);
    for (const z of [-2.15, -1.05, 1.05, 2.15]) at(mesh(box(L, 0.1, 0.08), sm('#6a6660', 0.4, { metal: 0.7 })), L / 2, 1.11, z, seg);
    seg.userData.x = x; U.segs.push(seg); }
  // ---- the inland side: a row of four- and five-storey brick tenements with shops below ----
  const bays = [TEX.bayA, TEX.bayB, TEX.bayC];
  U.inland = [];
  for (let x = -122; x < 122;) { if (x >= XST[0] - 0.01 && x < XST[1]) { x = XST[1]; continue; }
    let w = 6 + Math.floor(r() * 4) * 1.5; if (x < XST[0] && x + w > XST[0]) w = XST[0] - x; const fl = 4 + Math.floor(r() * 2), hgt = 3.3 + fl * 3.3, d = 14, k = Math.floor(r() * 3);
    const b = new THREE.Group(); b.position.set(x + w / 2, 0, 7.6); g.add(b);
    const tint = new THREE.Color().setHSL(0.03 + r() * 0.03, 0.35, 0.92 + r() * 0.08);
    at(mesh(box(w, hgt, d), texMat(rep(TEX.brick, w / 3, hgt / 3), 0.92, { color: tint })), 0, hgt / 2, d / 2 + 0.02, b);
    const up = at(mesh(new THREE.PlaneGeometry(w - 0.1, hgt - 3.3), texMat(rep(bays[k], Math.max(1, Math.round(w / 2.6)), fl), 0.85, { color: tint }), { cast: false }), 0, 3.3 + (hgt - 3.3) / 2, -0.02, b); up.rotation.y = Math.PI;
    const shop = at(mesh(new THREE.PlaneGeometry(w - 0.3, 3.3), texMat(TEX.shops[Math.floor(r() * TEX.shops.length)], 0.7), { cast: false }), 0, 1.65, -0.03, b); shop.rotation.y = Math.PI;
    at(mesh(box(w + 0.1, 0.5, 0.5), sm('#3a2e26', 0.8)), 0, hgt + 0.1, 0.15, b); at(mesh(box(w, 0.25, 0.25), sm('#c8bca4', 0.85)), 0, 3.35, -0.05, b);
    if (r() < 0.55) { const aw = at(mesh(box(w - 0.6, 0.06, 1.5), sm(['#7a2a24', '#2a4a3a', '#5a4a2a'][Math.floor(r() * 3)], 0.9)), 0, 2.85, -0.75, b); aw.rotation.x = -0.32; }
    for (let c = 0; c < 2; c++) at(mesh(box(0.6, 1.2, 0.8), texMat(TEX.brick, 0.9)), (c - 0.5) * w * 0.6, hgt + 0.6, 4 + c * 5, b);
    U.inland.push(b); x += w; }
  // side-street return walls so the gap reads as a street
  // ---- the harbor side: the clapboard house, the Engine 31 fire station, the freight shed ----
  const clap = c => texMat(TEX.clap, 0.85, { color: new THREE.Color(c) });
  { const h = new THREE.Group(); h.position.copy(HOUSE); g.add(h); U.house = h; const body = at(new THREE.Group(), 0, 0, 0, h); h.userData.body = body;
    at(mesh(box(7, 9, 9), clap('#c8bfa8')), 0, 4.5, 0, body); const rf = new THREE.Shape([new THREE.Vector2(-4.7, 0), new THREE.Vector2(4.7, 0), new THREE.Vector2(0, 2.6)]);
    const rg = new THREE.ExtrudeGeometry(rf, { depth: 7.2, bevelEnabled: false }); rg.rotateY(Math.PI / 2); rg.translate(-3.6, 9, 0); at(mesh(rg, sm('#3a3430', 0.85)), 0, 0, 0, body);
    for (const y of [1.6, 4.6, 7.4]) for (const x of [-2, 0.2, 2.2]) { at(mesh(box(0.9, 1.3, 0.06), sm('#2a3440', 0.25)), x, y, 4.52, body); at(mesh(box(1.1, 1.5, 0.04), sm('#efe8d8', 0.7)), x, y, 4.5, body); }
    at(mesh(box(1, 2.1, 0.08), sm('#3a2a22', 0.6)), -2.8, 1.05, 4.53, body); at(mesh(box(7.3, 0.5, 9.3), sm('#6a645a', 0.9)), 0, 0.25, 0, h); }
  { const f = new THREE.Group(); f.position.copy(FIREHOUSE); g.add(f); U.fire = f; const body = at(new THREE.Group(), 0, 0, 0, f); f.userData.body = body;
    at(mesh(box(9, 7.6, 12), clap('#8a3a2a')), 0, 3.8, 0, body); at(mesh(box(9.4, 0.4, 12.4), sm('#e8e0cc', 0.8)), 0, 7.7, 0, body);
    at(mesh(box(3.2, 4.2, 3.2), clap('#8a3a2a')), -2.6, 9.9, -3, body); at(mesh(new THREE.ConeGeometry(2.6, 2, 4), sm('#3a3430', 0.85)), -2.6, 13, -3, body).rotation.y = Math.PI / 4;
    for (const x of [-2.2, 2.2]) at(mesh(box(3.2, 3.6, 0.08), sm('#5a2a1e', 0.7)), x, 1.8, 6.03, body);
    at(mesh(new THREE.PlaneGeometry(5, 0.95), texMat(TEX.sign31, 0.7), { cast: false }), 0, 4.4, 6.05, body);
    for (const x of [-3, 0, 3]) { at(mesh(box(1.0, 1.4, 0.06), sm('#2a3440', 0.25)), x, 5.8, 6.04, body); }
    at(mesh(box(9.3, 0.5, 12.3), sm('#6a645a', 0.9)), 0, 0.25, 0, f); }
  { const s = new THREE.Group(); s.position.copy(SHED); g.add(s); U.shed = s; const body = at(new THREE.Group(), 0, 0, 0, s); s.userData.body = body;
    at(mesh(box(16, 4.6, 10), texMat(rep(TEX.corr, 10, 2), 0.7)), 0, 2.3, 0, body); at(mesh(box(16.6, 0.3, 10.6), sm('#4a4844', 0.7, { metal: 0.3 })), 0, 4.75, 0, body);
    for (const x of [-4.5, 0, 4.5]) at(mesh(box(3, 3.6, 0.08), sm('#5a3a26', 0.8)), x, 1.8, 5.03, body); }
  // ---- the tank: 24 curved steel panels (each can peel away), a shallow conical roof, a ladder and the pipe to the pier ----
  { const tk = new THREE.Group(); tk.position.copy(TANK); g.add(tk); U.tank = tk; const dT = Math.PI * 2 / NPAN;
    U.grey = texMat(TEX.plate, 0.7, { color: new THREE.Color('#8e8c86'), metalness: 0.25 }); U.brown = texMat(TEX.plate, 0.6, { color: new THREE.Color('#6a4630'), metalness: 0.2 });
    U.panels = [];
    for (let k = 0; k < NPAN; k++) { const p = new THREE.Group(); p.rotation.y = k * dT + dT / 2; p.position.set(Math.sin(p.rotation.y) * TANK_R, 0, Math.cos(p.rotation.y) * TANK_R); tk.add(p);
      const pg = new THREE.CylinderGeometry(TANK_R, TANK_R, TANK_H, 3, 1, true, -dT / 2, dT); pg.translate(0, TANK_H / 2, -TANK_R);
      const uv = pg.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setX(i, uv.getX(i) * 1.0);
      const pm = at(mesh(pg, U.brown), 0, 0, 0, p); pm.material = U.brown; p.userData.mesh = pm;
      const inner = at(mesh(pg.clone(), Object.assign(sm('#2a1a10', 0.6), { side: THREE.BackSide })), 0, 0, 0, p); inner.userData.noClip = true;
      p.userData.a = p.rotation.y; U.panels.push(p); }
    const roof = at(new THREE.Group(), 0, TANK_H, 0, tk); at(mesh(new THREE.ConeGeometry(TANK_R + 0.25, 2.2, 48, 1, true), sm('#5a5450', 0.7, { metal: 0.2 })), 0, 1.1, 0, roof).material.side = THREE.DoubleSide;
    at(mesh(cyl(0.9, 0.9, 0.6, 10), sm('#4a4440', 0.7)), 0, 2.4, 0, roof); U.roof = roof;
    const ring = at(mesh(new THREE.TorusGeometry(TANK_R + 0.06, 0.1, 4, 64), sm('#3a3632', 0.6, { metal: 0.4 })), 0, TANK_H, 0, tk); ring.rotation.x = Math.PI / 2; U.ring = ring;
    const base = at(mesh(cyl(TANK_R + 0.5, TANK_R + 0.7, 0.5, 48), sm('#7a7468', 0.9)), 0, 0.25, 0, tk); U.base = base;
    // the leaking streaks (alpha overlay) and the paint overlay strip used while it is painted
    const lk = at(mesh(new THREE.CylinderGeometry(TANK_R + 0.03, TANK_R + 0.03, TANK_H, 64, 1, true), new THREE.MeshStandardMaterial({ map: TEX.leak, transparent: true, roughness: 0.3, depthWrite: false }), { cast: false }), 0, TANK_H / 2, 0, tk);
    lk.userData.noClip = true; lk.visible = false; U.leak = lk;
    const lad = new THREE.Group(); const la = Math.PI * 0.32; lad.position.set(Math.sin(la) * (TANK_R + 0.35), 0, Math.cos(la) * (TANK_R + 0.35)); lad.rotation.y = la; tk.add(lad);
    for (const s of [-0.25, 0.25]) at(mesh(box(0.06, TANK_H + 1, 0.06), sm('#2a2826', 0.5, { metal: 0.5 })), s, (TANK_H + 1) / 2, 0, lad);
    for (let y = 0.3; y < TANK_H + 1; y += 0.35) at(mesh(box(0.5, 0.04, 0.04), sm('#2a2826', 0.5, { metal: 0.5 })), 0, y, 0, lad); U.ladder = lad;
  }
  // a fence along the harbor-side lot, lamps on both sidewalks
  for (let x = -116; x <= 116; x += 16) for (const s of [-1, 1]) { if (s < 0 && Math.abs(x) < 16) continue; if (s < 0 && x === 28 || s > 0 && x === 28) continue; const l = makeLamp(); l.position.set(x + (s > 0 ? 8 : 0), 0.15, s * 6.9); g.add(l); }
  // ---- the wider city ----
  { const inst = [], cols = [];
    const add = (x, z, w, d, h, c) => { inst.push([x, z, w, d, h]); cols.push(c); };
    const pal = ['#7a4a38', '#6a4234', '#8a5a44', '#5a3a2e', '#8a7a66', '#9a8a72', '#6a5a4a', '#7a6a5a'];
    // the North End and downtown: blocks of four to six storeys inland, taller towards downtown (+x)
    for (let bx = -480; bx < 900; bx += 34) for (let bz = 26; bz < 700; bz += 30) { const cx = bx + (hash2(bx, bz) - 0.5) * 6, cz = bz + (hash2(bz, bx) - 0.5) * 4;
      const down = Math.max(0, Math.min(1, (cx - 200) / 400)) * Math.max(0, Math.min(1, (cz - 60) / 200));
      for (let i = 0; i < 3; i++) for (let j = 0; j < 2; j++) { const hh = hash2(cx + i * 7, cz + j * 13); if (hh < 0.06) continue;
        const h = 10 + hh * 9 + down * (8 + hash2(cx * 3, cz) * 40) + (hash2(cx + i, cz - j) > 0.97 ? 14 : 0);
        add(cx + (i - 1) * 9.6, cz + (j - 0.5) * 11, 9.4, 10.6, h, pal[Math.floor(hash2(cx - i, cz + j) * pal.length)]); } }
    // along the waterfront to either side of the detailed street: warehouses and wharf buildings
    for (let x = -480; x < 900; x += 22) { if (Math.abs(x) < 130) continue; const hh = hash2(x, 5); add(x, -20 + hh * 6, 18, 20, 8 + hh * 10, pal[(x / 22 | 0) & 7 & 7]); add(x + 4, 13, 18, 12, 12 + hash2(x, 9) * 8, pal[((x / 22 | 0) + 3) & 7]); }
    // Charlestown across the water, and East Boston
    for (let x = -700; x < 200; x += 26) for (let z = -560; z > -900; z -= 26) { const hh = hash2(x, z); if (hh < 0.1) continue; add(x, z, 20, 20, 7 + hh * 10 + Math.max(0, (-z - 700) / 30), pal[Math.floor(hash2(z, x) * 8)]); }
    for (let x = 420; x < 1100; x += 26) for (let z = -220; z > -800; z -= 26) { const hh = hash2(x, z); if (hh < 0.1) continue; add(x, z, 20, 20, 6 + hh * 10, pal[Math.floor(hash2(z, x) * 8)]); }
    const geo = new THREE.BoxGeometry(1, 1, 1); geo.translate(0, 0.5, 0);
    const im = new THREE.InstancedMesh(geo, cityMat(), inst.length), o = new THREE.Object3D(), c = new THREE.Color();
    inst.forEach(([x, z, w, d, h], i) => { o.position.set(x, 0, z); o.scale.set(w, h, d); o.updateMatrix(); im.setMatrixAt(i, o.matrix); im.setColorAt(i, c.set(cols[i])); });
    im.castShadow = false; im.receiveShadow = true; im.userData.noClip = true; g.add(im); U.city = im;
    // land under Charlestown and East Boston
    at(mesh(new THREE.PlaneGeometry(1200, 500).rotateX(-Math.PI / 2), sm('#4a4640', 0.97), { cast: false }), -250, -0.05, -790, g);
    at(mesh(new THREE.PlaneGeometry(800, 700).rotateX(-Math.PI / 2), sm('#4a4640', 0.97), { cast: false }), 760, -0.05, -560, g);
    // landmarks: the Custom House Tower (finished 1915), the Old North Church steeple, the Bunker Hill Monument, more steeples
    const stone = sm('#c8c0b0', 0.85), lm = new THREE.Group(); g.add(lm); lm.userData.noClip = true;
    { const ch = at(new THREE.Group(), 560, 0, 420, lm); at(mesh(box(40, 22, 40), stone), 0, 11, 0, ch); at(mesh(box(18, 100, 18), stone), 0, 72, 0, ch); at(mesh(box(20, 6, 20), stone), 0, 120, 0, ch);
      for (const ry of [0, Math.PI / 2, Math.PI, -Math.PI / 2]) { const cf = at(mesh(cyl(3.2, 3.2, 0.3, 16), sm('#f0ead8', 0.6)), Math.sin(ry) * 10.2, 116, Math.cos(ry) * 10.2, ch); cf.rotation.x = Math.PI / 2; cf.rotation.z = ry; }
      at(mesh(new THREE.ConeGeometry(13, 20, 4), sm('#5a7a6a', 0.7)), 0, 133, 0, ch).rotation.y = Math.PI / 4; }
    const steeple = (x, z, h, sp) => { const s = at(new THREE.Group(), x, 0, z, lm); at(mesh(box(7, h, 7), sm('#7a4a38', 0.9)), 0, h / 2, 0, s); at(mesh(box(5, 6, 5), sm('#e8e2d4', 0.8)), 0, h + 3, 0, s); at(mesh(new THREE.ConeGeometry(3, sp, 8), sm('#e8e2d4', 0.8)), 0, h + 6 + sp / 2, 0, s); };
    steeple(-70, 190, 26, 26); steeple(180, 260, 22, 18); steeple(-260, 330, 20, 16); steeple(330, 150, 24, 20); steeple(-120, -640, 22, 18);
    { const bh = at(new THREE.Group(), -300, 0, -760, lm); at(mesh(cyl(40, 70, 22, 16), sm('#5a5a46', 0.95)), 0, 11, 0, bh); at(mesh(cyl(4, 5.6, 67, 4), stone), 0, 22 + 33.5, 0, bh).rotation.y = Math.PI / 4; at(mesh(new THREE.ConeGeometry(2.9, 4, 4), stone), 0, 22 + 69, 0, bh).rotation.y = Math.PI / 4; }
    // ships along the wharves and in the harbor
    const ships = [[70, -60, 62, { masts: 3, hull: '#1a1a1e' }], [-90, -58, 40, { masts: 2, hull: '#3a2e26' }], [180, -64, 70, { masts: 1, funnel: '#2a2a2a', yards: false, hull: '#2a2e36' }], [-220, -70, 55, { masts: 2, funnel: '#a8402a', yards: false }], [320, -140, 80, { masts: 2, funnel: '#2a2a2a', yards: false, hull: '#3a3a3e' }], [-60, -260, 45, { masts: 3 }]];
    U.ships = ships.map(([x, z, L, o], i) => { const s = makeShip(L, o); s.position.set(x, WATER_Y, z); s.rotation.y = i === 5 ? 0.8 : Math.PI / 2 + (i % 2 ? Math.PI : 0); g.add(s); s.traverse(m => m.userData.noClip = true); return s; });
  }
  // ---- debris and the wreck (shown after the flood) ----
  U.flood = buildFlood(g);
  U.debris = []; for (let i = 0; i < 14; i++) { const d = i % 3 === 0 ? makeBarrel() : mesh(box(2.4 + (i % 4) * 0.6, 0.14, 0.3), sm('#5a4a36', 0.9)); d.traverse(m => m.userData.noClip = true); g.add(d); d.visible = false; U.debris.push(d); }
  U.sand = []; for (let i = 0; i < 6; i++) { const s = mesh(new THREE.ConeGeometry(1.2 + (i % 3) * 0.3, 0.8, 9), sm('#b8a07a', 0.97)); s.visible = false; g.add(s); U.sand.push(s); }
  H.street = (x, z) => (Math.abs(z) > 5.55 && Math.abs(z) < 7.6 ? 0.15 : 0);
}

export function buildSets(scene) { makeTextures(); buildStreet(scene); }
