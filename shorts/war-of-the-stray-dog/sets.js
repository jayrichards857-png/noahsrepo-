// Sets for the "War of the Stray Dog" Short (October 1925). One world, several places far apart; each is a group shown per shot.
//   MTN    the Belasitsa ridge on the Greek–Bulgarian border: a meadow at the pass, the path, border stones, the two posts,
//          chestnut and beech forest in autumn colours, firs higher up, the valleys far below
//   TOWN   Petrich, the Bulgarian town below the ridge: a cobbled square, Balkan houses with tiled hip roofs, a bell tower
//   SOFIA  a government office in Sofia at dusk: a desk, the telegraph, the cathedral domes outside
//   PARIS  the League of Nations Council: a horseshoe table with green baize under a chandelier
//   MAPR   a relief map of the southern Balkans on a table (built from real coastline data, with 1925 borders)
//   ARCH   a modern archive room: shelves, a reading table, old newspapers
import { THREE, rng, V, mat, mesh, box, rbox, cyl, at, mergeGeometries, shade } from './engine.js';

export const MTN = V(0, 0, 0), TOWN = V(3000, 0, 0), SOFIA = V(3200, 0, 0), PARIS = V(3400, 0, 0), MAPR = V(3600, 0, 0), ARCH = V(3800, 0, 0);
export const TABLE_Y = 0.9, DESK_Y = 0.78;
const sm = (c, rough = 0.85, extra = {}) => mat(c, { rough, flat: false, ...extra });
const glow = (c, ei = 1.5) => mat(c, { emissive: c, ei, flat: false });
const sstep = (a, b, x) => { const k = Math.min(1, Math.max(0, (x - a) / (b - a))); return k * k * (3 - 2 * k); };

// ---------------- canvas textures ----------------
function canvasTex(w, h, draw, rep = [1, 1]) { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep[0], rep[1]); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; }
const texMat = (t, rough = 0.85, extra = {}) => new THREE.MeshStandardMaterial({ map: t, roughness: rough, ...extra });
const speck = (g, w, h, n, cols, r, smin = 1, smax = 3) => { for (let i = 0; i < n; i++) { g.fillStyle = cols[Math.floor(r() * cols.length)]; const s = smin + r() * (smax - smin); g.fillRect(r() * w, r() * h, s, s); } };
const typed = (g, x, y, w, lines, gap, col, r, size = 9) => { g.fillStyle = col; for (let l = 0; l < lines; l++) { let px = x; const end = x + w * (l === lines - 1 ? 0.5 : 0.95); while (px < end) { const ww = size * (1 + Math.floor(r() * 6)); g.fillRect(px, y + l * gap, Math.min(ww, end - px), size * 0.9); px += ww + size; } } };
export const TEX = {};
let BALK = null;
function makeTextures() {
  const r = rng(1925);
  TEX.stoneWall = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#8f877a'; g.fillRect(0, 0, w, h);
    for (let y = 0; y < h; y += 22) for (let x = -20 + (y / 22 % 2) * 18; x < w; x += 30 + r() * 16) { const v = r(); g.fillStyle = `rgb(${150 + v * 40},${142 + v * 36},${126 + v * 30})`; g.beginPath(); g.roundRect(x + 2, y + 2, 26 + r() * 10, 18, 6); g.fill(); }
    speck(g, w, h, 1500, ['rgba(60,56,50,0.25)', 'rgba(230,225,210,0.2)'], r, 1, 3); }, [2, 1]);
  TEX.plaster = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#ece4d2'; g.fillRect(0, 0, w, h); speck(g, w, h, 1800, ['rgba(160,140,110,0.16)', 'rgba(255,252,240,0.3)', 'rgba(120,110,95,0.1)'], r, 1, 5); }, [2, 2]);
  TEX.cobbles = canvasTex(512, 512, (g, w, h) => { g.fillStyle = '#6a6258'; g.fillRect(0, 0, w, h);
    for (let y = 0; y < h; y += 24) for (let x = -12 + (y / 24 % 2) * 14; x < w; x += 28) { const v = r(); g.fillStyle = `rgb(${128 + v * 40},${120 + v * 36},${106 + v * 32})`; g.beginPath(); g.ellipse(x + 13, y + 12, 12 + r() * 2, 10, r(), 0, 7); g.fill(); g.fillStyle = 'rgba(255,250,235,0.12)'; g.beginPath(); g.ellipse(x + 10, y + 8, 6, 4, 0, 0, 7); g.fill(); }
    speck(g, w, h, 1500, ['rgba(40,36,30,0.25)', 'rgba(200,190,170,0.15)'], r, 1, 3); }, [10, 10]);
  TEX.parquet = canvasTex(512, 512, (g, w, h) => { g.fillStyle = '#6b4a30'; g.fillRect(0, 0, w, h);
    for (let y = 0; y < 16; y++) for (let x = 0; x < 4; x++) { const v = r(); g.fillStyle = `rgb(${110 + v * 36},${74 + v * 24},${44 + v * 16})`; const o = (y % 2) * 64; g.fillRect(((x * 128 + o) % w), y * 32 + 1, 126, 30); if (x * 128 + o + 126 > w) g.fillRect(x * 128 + o - w, y * 32 + 1, 126, 30); }
    speck(g, w, h, 1800, ['rgba(50,30,18,0.3)', 'rgba(150,110,70,0.22)'], r, 1, 3); }, [4, 4]);
  TEX.panel = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#e8dcc0'; g.fillRect(0, 0, w, h); g.strokeStyle = '#c8a860'; g.lineWidth = 4; g.strokeRect(24, 24, w - 48, h - 48); g.strokeStyle = 'rgba(150,120,70,0.5)'; g.lineWidth = 2; g.strokeRect(36, 36, w - 72, h - 72); speck(g, w, h, 600, ['rgba(160,140,100,0.12)'], r, 1, 3); }, [8, 1]);
  TEX.baize = canvasTex(128, 128, (g, w, h) => { g.fillStyle = '#2f5a3a'; g.fillRect(0, 0, w, h); speck(g, w, h, 1500, ['rgba(20,40,26,0.3)', 'rgba(80,130,90,0.2)'], r, 1, 2); }, [6, 2]);
  TEX.wallpaper = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#d8ccae'; g.fillRect(0, 0, w, h); g.fillStyle = 'rgba(150,120,80,0.18)'; for (let y = 0; y < h; y += 32) for (let x = (y / 32 % 2) * 16; x < w; x += 32) { g.beginPath(); g.moveTo(x, y + 6); g.lineTo(x + 6, y); g.lineTo(x + 12, y + 6); g.lineTo(x + 6, y + 12); g.fill(); } speck(g, w, h, 800, ['rgba(120,100,70,0.12)'], r, 1, 3); }, [5, 2]);
  TEX.greyWall = canvasTex(128, 128, (g, w, h) => { g.fillStyle = '#c9c4bb'; g.fillRect(0, 0, w, h); speck(g, w, h, 900, ['rgba(90,86,80,0.08)', 'rgba(255,255,255,0.15)'], r, 1, 3); }, [6, 3]);
  // flags as flown in 1925: Greece (the land flag, a white cross on blue) and Bulgaria (white, green, red)
  TEX.flagGR = canvasTex(180, 120, (g, w, h) => { g.fillStyle = '#1f5fae'; g.fillRect(0, 0, w, h); g.fillStyle = '#ffffff'; g.fillRect(0, h / 2 - 12, w, 24); g.fillRect(w / 2 - 12, 0, 24, h); });
  TEX.flagBG = canvasTex(180, 120, (g, w, h) => { g.fillStyle = '#ffffff'; g.fillRect(0, 0, w, h / 3); g.fillStyle = '#00966e'; g.fillRect(0, h / 3, w, h / 3); g.fillStyle = '#d62612'; g.fillRect(0, 2 * h / 3, w, h / 3); });
  // newspapers (no real mastheads)
  TEX.paper1925 = canvasTex(256, 340, (g, w, h) => { g.fillStyle = '#e8e0c8'; g.fillRect(0, 0, w, h); g.fillStyle = '#1c1c1c'; g.textAlign = 'center'; g.font = 'bold 15px serif'; g.fillText('OCTOBER 23, 1925', w / 2, 20); g.fillRect(10, 26, w - 20, 2);
    g.font = 'bold 34px serif'; g.fillText('BALKAN', w / 2, 62); g.fillText('BORDER CRISIS', w / 2, 98); g.font = 'italic 15px serif'; g.fillText('Greek troops cross into Bulgaria', w / 2, 120); g.fillRect(10, 128, w - 20, 1);
    g.fillStyle = '#8a8478'; g.fillRect(14, 138, 112, 80); typed(g, 136, 140, 106, 6, 13, 'rgba(30,30,30,0.7)', r, 4); typed(g, 14, 230, 228, 8, 13, 'rgba(30,30,30,0.65)', r, 4); }, [1, 1]);
  TEX.paperOld = canvasTex(256, 340, (g, w, h) => { g.fillStyle = '#ddd2b4'; g.fillRect(0, 0, w, h); g.fillStyle = '#2a2620'; g.textAlign = 'center'; g.font = 'bold 30px serif'; g.fillText('LEAGUE', w / 2, 44); g.fillText('ACTS', w / 2, 78); g.fillRect(10, 90, w - 20, 2); typed(g, 14, 104, 106, 14, 13, 'rgba(40,36,30,0.6)', r, 4); typed(g, 136, 104, 106, 14, 13, 'rgba(40,36,30,0.6)', r, 4); speck(g, w, h, 300, ['rgba(140,110,60,0.15)'], r, 2, 8); });
  TEX.telegram = canvasTex(256, 180, (g, w, h) => { g.fillStyle = '#efe6cc'; g.fillRect(0, 0, w, h); g.fillStyle = '#7a3a2a'; g.fillRect(0, 0, w, 22); typed(g, 16, 40, 224, 7, 18, 'rgba(30,30,30,0.75)', r, 5); });
  TEX.typedPage = canvasTex(200, 260, (g, w, h) => { g.fillStyle = '#f2ece0'; g.fillRect(0, 0, w, h); typed(g, 18, 26, 164, 14, 15, 'rgba(30,30,30,0.7)', r, 4); });
  TEX.books = canvasTex(256, 128, (g, w, h) => { g.fillStyle = '#3a2a20'; g.fillRect(0, 0, w, h); let x = 0; const C = ['#7a2a24', '#2a4a6a', '#3a5a3a', '#8a6a3a', '#4a3a5a', '#a89060', '#6a4a2a', '#2a3a3a', '#9a4a2a'];
    while (x < w) { const bw = 8 + r() * 10, bh = 90 + r() * 34; g.fillStyle = C[Math.floor(r() * C.length)]; g.fillRect(x, h - bh, bw - 1, bh); g.fillStyle = 'rgba(240,220,170,0.5)'; g.fillRect(x + 2, h - bh + 14, bw - 5, 3); x += bw; } }, [1, 1]);
  TEX.photo = canvasTex(160, 120, (g, w, h) => { g.fillStyle = '#b8ae98'; g.fillRect(0, 0, w, h); g.fillStyle = '#8a8270'; g.fillRect(0, 70, w, 50); g.fillStyle = '#4a463e'; for (let i = 0; i < 6; i++) { g.fillRect(18 + i * 22, 44, 12, 34); g.fillRect(20 + i * 22, 34, 8, 10); } speck(g, w, h, 500, ['rgba(60,55,45,0.2)', 'rgba(230,220,200,0.2)'], r, 1, 3); });
  // Sofia at dusk through the office window: the domes of the Alexander Nevsky cathedral (finished 1912)
  TEX.sofiaView = canvasTex(512, 512, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#2a3a66'); gr.addColorStop(0.55, '#c87a5a'); gr.addColorStop(0.75, '#f0b070'); gr.addColorStop(1, '#5a4a48'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    g.fillStyle = '#3a2e2e'; g.fillRect(0, 380, w, 132); for (let i = 0; i < 9; i++) g.fillRect(i * 60 - 10, 340 + (i % 3) * 14, 48, 60);
    const dome = (x, y, rr, c) => { g.fillStyle = c; g.beginPath(); g.ellipse(x, y, rr, rr * 1.1, 0, Math.PI, 0); g.fill(); g.fillRect(x - rr * 0.8, y, rr * 1.6, rr * 0.9); g.fillRect(x - 2, y - rr * 1.1 - 22, 4, 22); };
    g.fillStyle = '#4a3a38'; g.fillRect(150, 250, 230, 140); dome(265, 220, 52, '#d8a840'); dome(190, 270, 30, '#c89838'); dome(340, 270, 30, '#c89838'); dome(265, 300, 34, '#5a5a52');
    g.fillStyle = 'rgba(255,220,150,0.8)'; for (let i = 0; i < 24; i++) g.fillRect(r() * w, 360 + r() * 100, 4, 6); });
  TEX.balkMap = canvasTex(700, 640, (g, w, h) => { g.fillStyle = '#e8dcc0'; g.fillRect(0, 0, w, h); const sx = w / BALK.nx, sy = h / BALK.ny; const COL = ['#a9bfc6', '#c8d4e2', '#c4d4a6', '#e2d2b0'];
    for (let j = 0; j < BALK.ny; j++) for (let i = 0; i < BALK.nx; i++) { g.fillStyle = COL[+BALK.grid[j][i]]; g.fillRect(i * sx, h - (j + 1) * sy, sx + 0.6, sy + 0.6); }
    g.strokeStyle = '#5a4a38'; g.lineWidth = 8; g.strokeRect(0, 0, w, h); });
}

// ---------------- the mountain border ----------------
// the border follows the crest of the ridge, which runs east–west (x); Bulgaria is to the north (-z), Greece to the south (+z)
export const crestZ = x => (1 - Math.exp(-((x / 40) ** 2))) * (8 * Math.sin(x / 47) + 5 * Math.sin(x / 23 + 1));
export const pathX = z => 1.1 * Math.sin(z / 13);
function rawH(x, z) {
  const dz = Math.abs(z - crestZ(x));
  const crest = 150 * (1 - Math.exp(-((x / 130) ** 2))) + 80 * Math.exp(-(((x - 360) / 120) ** 2)) + 100 * Math.exp(-(((x + 400) / 150) ** 2));
  const F = 0.55 * dz + 0.0007 * dz * dz, m0 = 0.12 + 0.88 * (1 - Math.exp(-((x / 90) ** 2)));
  const drop = F * (1 - (1 - m0) * Math.exp(-((dz / 170) ** 2)));
  const rr = Math.hypot(x, z), na = sstep(25, 160, rr);
  const n = na * (9 * Math.sin(x / 31 + z / 57) + 6 * Math.sin(z / 23 - x / 41 + 2) + 3 * Math.sin(x / 11 + z / 13) + 1.5 * Math.sin(x / 5.3 - z / 7.1)) + (1 - na) * 0.3 * Math.sin(x / 4.1 + z / 5.3);
  return Math.max(crest - drop + n, -255 + 4 * Math.sin(x / 37) * Math.sin(z / 29));
}
// the meadow at the pass is level; the terrain blends out of it
export function groundH(x, z) { const e = Math.hypot(x / 17, z / 32); if (e < 1) return 0; return rawH(x, z) * sstep(1, 1.7, e); }
const BG_HUT = V(-9.8, 0, -16.0), GR_HUT = V(-9.6, 0, 17.6);
export const SENTRY = V(-6.6, 0, -9.6), SENTRY_YAW = 0.6;   // the Bulgarian sentry box; its open front faces the crossing
export const STONES = [-4.6, 4.6, -1.3].map(x => V(x, 0, crestZ(x)));   // the third stands right beside the path

function buildTerrain(parent) {
  const N = 220, geo = new THREE.PlaneGeometry(2, 2, N, N); geo.rotateX(-Math.PI / 2);
  const f = u => Math.sign(u) * (50 * Math.abs(u) + 850 * Math.abs(u) ** 3);
  const p = geo.attributes.position, col = []; const C = new THREE.Color(), r = rng(5);
  for (let i = 0; i < p.count; i++) { const x = f(p.getX(i)), z = f(p.getZ(i)); p.setX(i, x); p.setZ(i, z); p.setY(i, groundH(x, z)); }
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), z = p.getZ(i), y = p.getY(i);
    const sl = Math.hypot(groundH(x + 1, z) - groundH(x - 1, z), groundH(x, z + 1) - groundH(x, z - 1)) / 2;
    const e = Math.hypot(x / 17, z / 32), pd = Math.abs(x - pathX(z));
    if (pd < 0.85 && Math.abs(z) < 140) C.set('#8a6c4a');                                  // the dirt path
    else if (pd < 1.3 && Math.abs(z) < 140) C.set('#8d8350');
    else if (e < 1.6) C.set(r() < 0.5 ? '#94994e' : '#a09c52');                          // autumn meadow grass
    else if (y > 150) C.set(sl > 0.9 ? '#8a8478' : '#a09a64');                           // bare tops: rock and dry grass
    else if (y < -235) C.set(r() < 0.5 ? '#9a9a58' : '#8a8a4c');                         // valley fields
    else C.set(sl > 1.1 ? '#7e7462' : '#6f6a3c');                                        // forest floor
    C.offsetHSL(0, 0, (r() - 0.5) * 0.04);
    col.push(C.r, C.g, C.b);
  }
  geo.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); geo.computeVertexNormals();
  const t = mesh(geo, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.95, flatShading: true }), { cast: false }); parent.add(t);
  return t;
}
function buildForest(parent) {
  const r = rng(77); const broad = [], conif = [];
  const ok = (x, z) => { const e = Math.hypot(x / 17, z / 32); if (e < 1.32) return false; if (Math.abs(x - pathX(z)) < 4.2 && Math.abs(z) < 160) return false; if (Math.sin(x / 37 + 1) * Math.sin(z / 43) > 0.6) return false; return true; };
  for (let i = 0; i < 30000; i++) {
    const u = r() * 2 - 1, v = r() * 2 - 1; const x = Math.sign(u) * Math.abs(u) ** 1.5 * 820, z = Math.sign(v) * Math.abs(v) ** 1.5 * 820;
    if (!ok(x, z)) continue; const y = groundH(x, z); if (y > 178) continue;
    const near = Math.hypot(x, z) < 90; if (!near && r() < 0.35) continue;
    if (y > 95 && r() < 0.75) conif.push([x, y, z, 0.8 + r() * 0.6]); else if (y <= 150) broad.push([x, y, z, 0.75 + r() * 0.6, r()]);
  }
  // a few trees right on the meadow edge, placed by hand for the near shots
  for (const [x, z, s] of [[-15, 9, 1.1], [-17.5, 2, 1.25], [-14.5, -21, 1.0], [15.5, -6, 1.2], [17, 4, 1.0], [-11, 27, 1.15], [13, -25, 1.1], [16.5, 23, 1.0], [-18, -12, 1.2], [19, -15, 1.05]])
    broad.push([x, groundH(x, z), z, s, r()]);
  const AUT = ['#c98a2a', '#b5651d', '#d4a030', '#8a9a3a', '#6f8a36', '#c47a2c', '#a8742a', '#d8b048'];
  const trunkG = cyl(0.16, 0.26, 1, 5); trunkG.translate(0, 0.5, 0);
  const crownG = new THREE.IcosahedronGeometry(1, 0);
  const tm = new THREE.InstancedMesh(trunkG, sm('#5a4232', 0.9), broad.length + conif.length), cm = new THREE.InstancedMesh(crownG, mat('#ffffff', { rough: 0.9 }), broad.length);
  const cone1 = new THREE.ConeGeometry(1, 1, 6); cone1.translate(0, 0.5, 0);
  const fm = new THREE.InstancedMesh(cone1, mat('#ffffff', { rough: 0.9 }), conif.length * 2);
  const M4 = new THREE.Matrix4(), Q = new THREE.Quaternion(), S = new THREE.Vector3(), P = new THREE.Vector3(), E = new THREE.Euler(), Cc = new THREE.Color();
  let k = 0;
  broad.forEach(([x, y, z, s, c], i) => { const h = 3.2 * s; S.set(s, h, s); P.set(x, y - 0.3, z); M4.compose(P, Q.identity(), S); tm.setMatrixAt(k++, M4);
    E.set(r() * 0.5, r() * 6, r() * 0.5); Q.setFromEuler(E); const rr = 2.6 * s; S.set(rr * (1 + r() * 0.2), rr * 0.82, rr * (1 + r() * 0.2)); P.set(x, y + h + rr * 0.45, z); M4.compose(P, Q, S); cm.setMatrixAt(i, M4);
    Cc.set(AUT[Math.floor(c * AUT.length)]); Cc.offsetHSL(0, 0, (r() - 0.5) * 0.06); cm.setColorAt(i, Cc); });
  conif.forEach(([x, y, z, s], i) => { const h = 2.2 * s; S.set(0.7 * s, h, 0.7 * s); P.set(x, y - 0.3, z); M4.compose(P, Q.identity(), S); tm.setMatrixAt(k++, M4);
    for (let j = 0; j < 2; j++) { S.set((2.4 - j * 0.8) * s, (4.5 - j * 1.2) * s, (2.4 - j * 0.8) * s); P.set(x, y + h * 0.6 + j * 2.6 * s, z); M4.compose(P, Q.identity(), S); fm.setMatrixAt(i * 2 + j, M4); Cc.set(j ? '#3a5a3a' : '#2f4a32'); Cc.offsetHSL(0, 0, (r() - 0.5) * 0.04); fm.setColorAt(i * 2 + j, Cc); } });
  for (const im of [tm, cm, fm]) { im.castShadow = true; im.receiveShadow = true; parent.add(im); }
  // grass tufts and fallen leaves around the meadow, rocks on the slopes
  const tuftG = new THREE.ConeGeometry(0.07, 0.28, 4); tuftG.translate(0, 0.12, 0); const tufts = [], leaves = [], rocks = [];
  for (let i = 0; i < 9000; i++) { const x = (r() - 0.5) * 70, z = (r() - 0.5) * 110; const e = Math.hypot(x / 17, z / 32); if (e > 1.9 || Math.abs(x - pathX(z)) < 1.4) continue; (e > 1.1 || r() < 0.55 ? tufts : leaves).push([x, groundH(x, z), z]); }
  for (let i = 0; i < 2600; i++) { const x = (r() - 0.5) * 90, z = (r() - 0.5) * 120; const e = Math.hypot(x / 17, z / 32); if (e < 1.05 || Math.abs(x - pathX(z)) < 1.4) continue; leaves.push([x, groundH(x, z), z]); }
  for (let i = 0; i < 900; i++) { const u = r() * 2 - 1, v = r() * 2 - 1; const x = u * 400, z = v * 400; if (Math.hypot(x / 17, z / 32) < 1.6 || Math.abs(x - pathX(z)) < 3) continue; rocks.push([x, groundH(x, z), z, 0.3 + r() * 1.3]); }
  const ti = new THREE.InstancedMesh(tuftG, mat('#ffffff', { rough: 0.95 }), tufts.length);
  tufts.forEach(([x, y, z], i) => { E.set((r() - 0.5) * 0.3, r() * 3, (r() - 0.5) * 0.3); Q.setFromEuler(E); const s = 0.7 + r() * 0.8; S.set(s, s, s); P.set(x, y, z); M4.compose(P, Q, S); ti.setMatrixAt(i, M4); Cc.set(['#a8a050', '#8f9a48', '#b8a858', '#7a8a40'][Math.floor(r() * 4)]); ti.setColorAt(i, Cc); });
  const leafG = box(0.11, 0.006, 0.07); const li = new THREE.InstancedMesh(leafG, mat('#ffffff', { rough: 0.9 }), leaves.length);
  leaves.forEach(([x, y, z], i) => { E.set(0, r() * 6, 0); Q.setFromEuler(E); S.set(1, 1, 1); P.set(x, y + 0.004, z); M4.compose(P, Q, S); li.setMatrixAt(i, M4); Cc.set(['#c87a2a', '#d8a030', '#a85a24', '#b89040'][Math.floor(r() * 4)]); li.setColorAt(i, Cc); });
  const rockG = new THREE.DodecahedronGeometry(1, 0); const ri = new THREE.InstancedMesh(rockG, sm('#8e8a82', 0.95), rocks.length);
  rocks.forEach(([x, y, z, s], i) => { E.set(r(), r() * 6, r()); Q.setFromEuler(E); S.set(s, s * 0.7, s * 1.1); P.set(x, y - s * 0.25, z); M4.compose(P, Q, S); ri.setMatrixAt(i, M4); });
  ti.receiveShadow = true; li.receiveShadow = true; ri.castShadow = true; ri.receiveShadow = true; parent.add(ti, li, ri);
}
function borderStone(parent, x, z) { const g = at(new THREE.Group(), x, groundH(x, z), z, parent); const m = sm('#e8e4da', 0.8);
  at(mesh(rbox(0.36, 0.7, 0.36, 0.05), m), 0, 0.35, 0, g); const top = at(mesh(new THREE.ConeGeometry(0.255, 0.22, 4), m), 0, 0.81, 0, g); top.rotation.y = Math.PI / 4;
  at(mesh(rbox(0.5, 0.08, 0.5, 0.03), sm('#b8b2a4', 0.9)), 0, 0.03, 0, g);
  for (const s of [-1, 1]) at(mesh(box(0.16, 0.12, 0.012), sm('#3a3a3a', 0.6), { cast: false }), 0, 0.5, 0.181 * s, g);
  return g; }
function hut(parent, pos, yaw, { w = 3.6, d = 2.8, h = 2.3, roof = '#9a4e34' } = {}) {
  const g = at(new THREE.Group(), pos.x, groundH(pos.x, pos.z), pos.z, parent); g.rotation.y = yaw;
  at(mesh(box(w, h, d), texMat(TEX.stoneWall, 0.95)), 0, h / 2, 0, g);
  const pitch = 0.58, half = d / 2 + 0.3, slab = half / Math.cos(pitch);
  for (const s of [-1, 1]) { const sl = at(mesh(box(w + 0.6, 0.12, slab), sm(roof, 0.8)), 0, h + Math.tan(pitch) * half / 2 + 0.05, s * half / 2, g); sl.rotation.x = s * pitch; }
  const tri = new THREE.Shape([new THREE.Vector2(-d / 2, 0), new THREE.Vector2(d / 2, 0), new THREE.Vector2(0, Math.tan(pitch) * d / 2)]);
  const tg = new THREE.ExtrudeGeometry(tri, { depth: 0.1, bevelEnabled: false }); tg.rotateY(Math.PI / 2);
  for (const s of [-1, 1]) at(mesh(tg, sm('#6a5038', 0.9)), s * (w / 2) - (s > 0 ? 0.1 : 0), h, 0, g);
  at(mesh(rbox(0.9, 1.85, 0.1, 0.02), sm('#5a3e28', 0.8)), 0.6, 0.93, d / 2 + 0.03, g);                 // door
  at(mesh(rbox(0.7, 0.6, 0.08, 0.02), sm('#2a2a2e', 0.3)), -0.8, 1.35, d / 2 + 0.03, g);              // window
  at(mesh(rbox(0.8, 0.07, 0.14, 0.02), sm('#6a5038', 0.8)), -0.8, 1.02, d / 2 + 0.06, g);
  at(mesh(box(0.45, 1.0, 0.45), texMat(TEX.stoneWall, 0.95)), -w / 2 + 0.6, h + 0.9, -0.4, g);         // chimney
  return g;
}
function sentryBox(parent, pos, yaw) { const g = at(new THREE.Group(), pos.x, 0, pos.z, parent); g.rotation.y = yaw; const m = sm('#7a5a3a', 0.85), m2 = sm('#5a4028', 0.85);
  at(mesh(box(1.1, 2.3, 0.06), m), 0, 1.15, -0.5, g); for (const s of [-1, 1]) at(mesh(box(0.06, 2.3, 1.0), m), s * 0.55, 1.15, 0, g);
  const rf = at(mesh(box(1.3, 0.07, 1.25), m2), 0, 2.38, 0.02, g); rf.rotation.x = -0.12; at(mesh(box(1.1, 0.06, 1.0), m2), 0, 0.03, 0, g); return g; }
function flag(parent, x, z, tex, h = 5.2) { const g = at(new THREE.Group(), x, groundH(x, z), z, parent);
  at(mesh(cyl(0.04, 0.06, h, 8), sm('#d8d4c8', 0.5)), 0, h / 2, 0, g); at(mesh(new THREE.SphereGeometry(0.07, 8, 6), sm('#c8a040', 0.35, { metal: 0.6 })), 0, h + 0.04, 0, g);
  const geo = new THREE.PlaneGeometry(1.35, 0.9, 14, 6); geo.translate(0.675, 0, 0);
  const cloth = at(mesh(geo, new THREE.MeshStandardMaterial({ map: tex, roughness: 0.85, side: THREE.DoubleSide })), 0.04, h - 0.5, 0, g);
  cloth.userData.base = Float32Array.from(geo.attributes.position.array); g.userData.cloth = cloth; return g; }
// wave a flag cloth (wind along +x of the flag's group)
export function waveFlag(F, t, strength = 1) { const c = F.userData.cloth, b = c.userData.base, p = c.geometry.attributes.position;
  for (let i = 0; i < p.count; i++) { const x = b[i * 3], y = b[i * 3 + 1], k = x / 1.35; p.setX(i, x * (1 - 0.06 * k * strength)); p.setY(i, y - 0.08 * k * k * (1.2 - strength)); p.setZ(i, (Math.sin(x * 4.2 - t * 7 + y * 1.5) * 0.1 + Math.sin(x * 7 - t * 11) * 0.03) * k * strength); }
  p.needsUpdate = true; c.geometry.computeVertexNormals(); }
function woodpile(parent, x, z, yaw = 0) { const g = at(new THREE.Group(), x, groundH(x, z), z, parent); g.rotation.y = yaw; const m = sm('#8a6a48', 0.9); const r = rng(Math.round(x * 13));
  for (let y = 0; y < 4; y++) for (let i = 0; i < 6 - y; i++) { const l = at(mesh(cyl(0.11, 0.11, 1.1, 7), m), (i - (5 - y) / 2) * 0.23, 0.11 + y * 0.2, 0, g); l.rotation.x = Math.PI / 2; l.rotation.y = (r() - 0.5) * 0.1; } return g; }
function bench(parent, x, z, yaw = 0) { const g = at(new THREE.Group(), x, groundH(x, z), z, parent); g.rotation.y = yaw; const m = sm('#7a5a3a', 0.85);
  at(mesh(box(1.6, 0.07, 0.36), m), 0, 0.45, 0, g); for (const s of [-1, 1]) at(mesh(box(0.08, 0.45, 0.3), m), s * 0.65, 0.22, 0, g); return g; }
function signpost(parent, x, z, yaw = 0) { const g = at(new THREE.Group(), x, groundH(x, z), z, parent); g.rotation.y = yaw; const m = sm('#6a4a30', 0.85);
  at(mesh(box(0.12, 2.0, 0.12), m), 0, 1.0, 0, g);
  for (const [y, dir, c] of [[1.75, 1, '#e8d8b0'], [1.45, -1, '#e8d8b0']]) { const s = new THREE.Shape([new THREE.Vector2(0, -0.1), new THREE.Vector2(0.6, -0.1), new THREE.Vector2(0.75, 0), new THREE.Vector2(0.6, 0.1), new THREE.Vector2(0, 0.1)]);
    const sg = new THREE.ExtrudeGeometry(s, { depth: 0.03, bevelEnabled: false }); const b = at(mesh(sg, sm(c, 0.8)), 0.06 * dir, y, -0.015, g); if (dir < 0) b.rotation.y = Math.PI; }
  return g; }

// ---------------- Petrich ----------------
function balkanHouse(parent, x, z, yaw, { w = 8, d = 7, h1 = 3, h2 = 2.8, wall = '#ece2cc', upper = '#f2ead8', roof = '#a24a30', seed = 1 } = {}) {
  const g = at(new THREE.Group(), x, 0, z, parent); g.rotation.y = yaw; const r = rng(seed);
  const pm = texMat(TEX.plaster, 0.95); pm.color.set(wall); const um = texMat(TEX.plaster, 0.95); um.color.set(upper);
  at(mesh(box(w, h1, d), pm), 0, h1 / 2, 0, g);
  at(mesh(box(w + 0.2, h2, d + 0.7), um), 0, h1 + h2 / 2, 0.35, g);                                     // upper floor overhangs the street
  const beam = sm('#4a3424', 0.85);
  at(mesh(box(w + 0.3, 0.2, 0.2), beam), 0, h1 + 0.05, d / 2 + 0.72, g);
  for (let i = 0; i <= 4; i++) at(mesh(box(0.14, h2, 0.08), beam), -w / 2 + i * w / 4, h1 + h2 / 2, d / 2 + 0.74, g);
  for (let i = 0; i < 3; i++) for (let k = 0; k < 3; k++) at(mesh(box(0.1, 0.38, 0.5), beam), -w / 2 + 0.8 + i * (w - 1.6) / 2, h1 - 0.22, d / 2 + 0.45 - k * 0.0, g).rotation.x = 0.6; // brackets under the overhang
  const win = (wx, wy, face) => { at(mesh(rbox(0.8, 1.0, 0.08, 0.02), sm('#26282c', 0.3)), wx, wy, face, g); at(mesh(rbox(0.95, 0.1, 0.16, 0.02), sm('#6a4a30', 0.8)), wx, wy - 0.55, face + 0.04, g);
    for (const s of [-1, 1]) at(mesh(rbox(0.42, 1.0, 0.05, 0.02), sm(['#3a5a4a', '#5a3a2a', '#3a4a6a'][seed % 3], 0.8)), wx + s * 0.64, wy, face + 0.04, g); };
  for (let i = 0; i < 3; i++) win(-w / 2 + 1.3 + i * (w - 2.6) / 2, h1 + 1.45, d / 2 + 0.76);
  at(mesh(rbox(1.1, 2.2, 0.12, 0.03), sm('#5a3a24', 0.8)), w / 2 - 1.6, 1.1, d / 2 + 0.02, g);                // door
  win(-w / 2 + 1.6, 1.6, d / 2 + 0.02);
  // hip roof
  const RW = w + 1.4, RD = d + 2.0, RH = 2.2; const cone = new THREE.ConeGeometry(1, RH, 4); cone.rotateY(Math.PI / 4);
  const roofM = at(mesh(cone, mat(roof, { rough: 0.8 })), 0, h1 + h2 + RH / 2, 0.35, g); roofM.scale.set(RW / Math.SQRT2, 1, RD / Math.SQRT2);
  at(mesh(box(RW - 0.2, 0.12, RD - 0.2), sm('#5a3a28', 0.9)), 0, h1 + h2 + 0.04, 0.35, g);
  at(mesh(box(0.5, 1.3, 0.5), pm), w / 4, h1 + h2 + RH * 0.6, -0.5, g);
  return g;
}
function cobbleGround(parent, c, size = 90) { const m = texMat(TEX.cobbles, 0.95); m.map = TEX.cobbles.clone(); m.map.repeat.set(size / 6, size / 6); m.map.needsUpdate = true; const p = new THREE.PlaneGeometry(size, size); p.rotateX(-Math.PI / 2); return at(mesh(p, m, { cast: false }), c.x, 0, c.z, parent); }
function bellTower(parent, x, z) { const g = at(new THREE.Group(), x, 0, z, parent); const sw = texMat(TEX.stoneWall, 0.95);
  at(mesh(box(4, 11, 4), sw), 0, 5.5, 0, g); at(mesh(box(4.3, 0.35, 4.3), sm('#b8ae98', 0.9)), 0, 11.1, 0, g);
  for (let i = 0; i < 4; i++) { const a = at(new THREE.Group(), 0, 0, 0, g); a.rotation.y = i * Math.PI / 2; at(mesh(rbox(1.2, 2.0, 0.2, 0.05), sm('#2a2622', 0.6)), 0, 12.4, 2.0, a); }
  at(mesh(box(4, 3, 4), sw), 0, 12.8, 0, g).scale.set(1, 1, 1); g.children[g.children.length - 1].visible = false;
  for (const [sx, sz] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) at(mesh(box(0.7, 3, 0.7), sw), sx * 1.65, 12.8, sz * 1.65, g);
  at(mesh(box(4.3, 0.35, 4.3), sm('#b8ae98', 0.9)), 0, 14.4, 0, g);
  const roofG = new THREE.ConeGeometry(3.2, 3.2, 4); roofG.rotateY(Math.PI / 4); at(mesh(roofG, mat('#9a4a30', { rough: 0.8 })), 0, 16.2, 0, g);
  at(mesh(box(0.12, 1.2, 0.12), sm('#c8a040', 0.4, { metal: 0.5 })), 0, 18.3, 0, g); at(mesh(box(0.6, 0.1, 0.1), sm('#c8a040', 0.4, { metal: 0.5 })), 0, 18.5, 0, g);
  return g; }
function planeTree(parent, x, z, s = 1, cols = ['#c8a040', '#a8a040', '#b8862e']) { const g = at(new THREE.Group(), x, 0, z, parent); const r = rng(Math.round(x * 31 + z));
  at(mesh(cyl(0.35 * s, 0.5 * s, 4.5 * s, 8), sm('#8a7a62', 0.9)), 0, 2.25 * s, 0, g);
  for (let i = 0; i < 6; i++) { const c = at(mesh(new THREE.IcosahedronGeometry((2.0 + r()) * s, 0), mat(cols[i % cols.length], { rough: 0.9 })), (r() - 0.5) * 4 * s, (5.5 + r() * 2.2) * s, (r() - 0.5) * 4 * s, g); c.rotation.set(r(), r(), r()); c.scale.y = 0.8; }
  return g; }
function fountain(parent, x, z, yaw = 0) { const g = at(new THREE.Group(), x, 0, z, parent); g.rotation.y = yaw; const sw = texMat(TEX.stoneWall, 0.9);
  at(mesh(box(2.0, 2.4, 0.6), sw), 0, 1.2, 0, g); const arch = at(mesh(cyl(0.6, 0.6, 0.62, 12, 1), sm('#d8d0bc', 0.8)), 0, 2.3, 0, g); arch.rotation.x = Math.PI / 2; arch.scale.y = 1;
  at(mesh(box(1.6, 0.5, 0.7), sm('#c8c0aa', 0.85)), 0, 0.25, 0.6, g); at(mesh(box(1.4, 0.06, 0.5), sm('#5a7a8a', 0.2)), 0, 0.47, 0.6, g);
  at(mesh(cyl(0.03, 0.03, 0.25, 6), sm('#9a8a60', 0.4, { metal: 0.6 })), 0, 1.2, 0.38, g).rotation.x = Math.PI / 2; return g; }
function cart(parent, x, z, yaw = 0) { const g = at(new THREE.Group(), x, 0, z, parent); g.rotation.y = yaw; const m = sm('#7a5a3a', 0.85);
  at(mesh(box(1.4, 0.5, 2.2), m), 0, 0.95, 0, g); for (const s of [-1, 1]) { const w = at(mesh(cyl(0.6, 0.6, 0.1, 12), sm('#4a3424', 0.85)), s * 0.78, 0.6, 0, g); w.rotation.z = Math.PI / 2; }
  for (const s of [-1, 1]) { const sh = at(mesh(box(0.08, 0.08, 1.6), m), s * 0.4, 0.75, 1.8, g); sh.rotation.x = 0.35; } return g; }
function sacks(parent, x, z, n = 5, yaw = 0) { const g = at(new THREE.Group(), x, 0, z, parent); g.rotation.y = yaw; const m = sm('#b8a47a', 0.95); const r = rng(n * 7 + Math.round(x));
  for (let i = 0; i < n; i++) { const s = at(mesh(rbox(0.7, 0.36, 0.45, 0.12), m), (i % 3 - 1) * 0.72, 0.18 + Math.floor(i / 3) * 0.34, 0, g); s.rotation.y = (r() - 0.5) * 0.2; } return g; }
function lowWall(parent, x, z, len, yaw = 0, h = 1.0) { const g = at(new THREE.Group(), x, 0, z, parent); g.rotation.y = yaw; const m = texMat(TEX.stoneWall, 0.95);
  const wg = box(len, h, 0.6); const uv = wg.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setX(i, uv.getX(i) * len / 3);
  at(mesh(wg, m), 0, h / 2, 0, g); at(mesh(box(len + 0.1, 0.1, 0.7), sm('#b0a690', 0.9)), 0, h + 0.05, 0, g); return g; }

// ---------------- rooms ----------------
function room(parent, c, { w, d, h, floor, wall, ceil = '#efe8da' }) { const g = at(new THREE.Group(), c.x, 0, c.z, parent);
  const fl = new THREE.PlaneGeometry(w, d); fl.rotateX(-Math.PI / 2); at(mesh(fl, floor, { cast: false }), 0, 0, 0, g);
  const cl = new THREE.PlaneGeometry(w, d); cl.rotateX(Math.PI / 2); at(mesh(cl, sm(ceil, 0.95), { cast: false }), 0, h, 0, g);
  const wb = new THREE.PlaneGeometry(w, h); at(mesh(wb, wall, { cast: false }), 0, h / 2, -d / 2, g);
  const wf = new THREE.PlaneGeometry(w, h); wf.rotateY(Math.PI); at(mesh(wf, wall, { cast: false }), 0, h / 2, d / 2, g);
  const wl = new THREE.PlaneGeometry(d, h); wl.rotateY(Math.PI / 2); at(mesh(wl, wall, { cast: false }), -w / 2, h / 2, 0, g);
  const wr = new THREE.PlaneGeometry(d, h); wr.rotateY(-Math.PI / 2); at(mesh(wr, wall, { cast: false }), w / 2, h / 2, 0, g);
  return g; }
function table(parent, x, z, w, d, h = DESK_Y, top = '#6a4a30', yaw = 0, cloth = null) { const g = at(new THREE.Group(), x, 0, z, parent); g.rotation.y = yaw; const m = sm(top, 0.6);
  at(mesh(box(w, 0.05, d), cloth || m), 0, h - 0.025, 0, g); for (const [sx, sz] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) at(mesh(box(0.07, h - 0.05, 0.07), sm(shade(top, -0.05), 0.6)), sx * (w / 2 - 0.08), (h - 0.05) / 2, sz * (d / 2 - 0.08), g);
  return g; }
function chair(parent, x, z, yaw = 0, seatC = '#6a4a30', seat = 0.46) { const g = at(new THREE.Group(), x, 0, z, parent); g.rotation.y = yaw; const m = sm('#4a3020', 0.6);
  at(mesh(rbox(0.48, 0.07, 0.46, 0.02), sm(seatC, 0.8)), 0, seat - 0.035, 0, g); for (const [sx, sz] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) at(mesh(box(0.05, seat - 0.07, 0.05), m), sx * 0.2, (seat - 0.07) / 2, sz * 0.19, g);
  at(mesh(rbox(0.48, 0.55, 0.06, 0.02), m), 0, seat + 0.3, -0.21, g); return g; }
function lamp(parent, x, y, z, shadeC = '#2f5a3a') { const g = at(new THREE.Group(), x, y, z, parent); const brass = sm('#b8954a', 0.35, { metal: 0.6 });
  at(mesh(cyl(0.08, 0.1, 0.03, 12), brass), 0, 0.015, 0, g); at(mesh(cyl(0.012, 0.012, 0.36, 6), brass), 0, 0.2, 0, g);
  const s = at(mesh(cyl(0.05, 0.15, 0.12, 12, 1), sm(shadeC, 0.5)), 0, 0.39, 0, g); s.material.side = THREE.DoubleSide;
  const bulb = at(mesh(new THREE.SphereGeometry(0.035, 8, 6), glow('#ffe2a8', 2.5), { cast: false }), 0, 0.36, 0, g);
  const L = new THREE.PointLight('#ffd8a0', 0, 6, 1.6); at(L, 0, 0.3, 0, g); g.userData.light = L; return g; }
export function makePaper(tex, w, d) { const m = [sm('#eee6d4'), sm('#eee6d4'), texMat(tex, 0.9), sm('#e6dcc8'), sm('#eee6d4'), sm('#eee6d4')]; const p = new THREE.Mesh(box(w, 0.002, d), m); p.receiveShadow = true; p.castShadow = true; return p; }
export function makeRifle() { const g = new THREE.Group(); // origin at the butt, barrel along +y; 1.25 m long
  at(mesh(rbox(0.06, 0.32, 0.045, 0.015), sm('#5a3e28', 0.7)), 0, 0.16, 0, g); at(mesh(box(0.04, 0.62, 0.04), sm('#5a3e28', 0.7)), 0, 0.62, 0, g);
  at(mesh(cyl(0.012, 0.012, 0.5, 6), sm('#2a2a2c', 0.4, { metal: 0.6 })), 0, 1.0, 0.012, g); at(mesh(box(0.025, 0.06, 0.05), sm('#2a2a2c', 0.4, { metal: 0.6 })), 0, 0.42, 0.03, g);
  return g; }
function telegraph(parent, x, y, z, yaw = 0) { const g = at(new THREE.Group(), x, y, z, parent); g.rotation.y = yaw; const brass = sm('#c8a050', 0.3, { metal: 0.7 }), wood = sm('#5a3a24', 0.6);
  at(mesh(rbox(0.3, 0.035, 0.16, 0.01), wood), 0, 0.0175, 0, g);
  const lever = at(new THREE.Group(), 0, 0.06, -0.05, g); at(mesh(box(0.025, 0.02, 0.2), brass), 0, 0, 0.08, lever); at(mesh(cyl(0.03, 0.03, 0.02, 10), sm('#1a1a1a', 0.4)), 0, 0.02, 0.17, lever);
  at(mesh(box(0.03, 0.04, 0.03), brass), 0, 0.04, -0.05, g);
  // the sounder: two coils and an armature on a base
  at(mesh(rbox(0.22, 0.03, 0.16, 0.01), wood), 0.32, 0.015, 0, g); for (const s of [-1, 1]) at(mesh(cyl(0.025, 0.025, 0.08, 10), sm('#3a2418', 0.5)), 0.28 + s * 0.04, 0.07, 0.02, g);
  at(mesh(box(0.16, 0.012, 0.025), brass), 0.32, 0.12, 0.02, g);
  g.userData.lever = lever; return g; }
function chandelier(parent, x, y, z) { const g = at(new THREE.Group(), x, y, z, parent); const gold = sm('#c8a040', 0.3, { metal: 0.7 });
  at(mesh(cyl(0.015, 0.015, 1.0, 6), gold), 0, 0.5, 0, g); const ring = at(mesh(new THREE.TorusGeometry(0.6, 0.03, 6, 20), gold), 0, 0, 0, g); ring.rotation.x = Math.PI / 2;
  for (let i = 0; i < 10; i++) { const a = (i / 10) * Math.PI * 2; at(mesh(new THREE.SphereGeometry(0.05, 8, 6), glow('#fff0c8', 2.0), { cast: false }), Math.cos(a) * 0.6, 0.1, Math.sin(a) * 0.6, g); }
  at(mesh(new THREE.SphereGeometry(0.16, 10, 8), gold), 0, -0.1, 0, g); return g; }
function windowDrapes(parent, x, z, yaw, w = 1.6, h = 3.2, y0 = 0.9) { const g = at(new THREE.Group(), x, 0, z, parent); g.rotation.y = yaw;
  at(mesh(box(w, h, 0.02), mat('#fff4dc', { emissive: '#fff2d8', ei: 1.1, flat: false }), { cast: false }), 0, y0 + h / 2, 0, g);
  at(mesh(box(w + 0.16, 0.1, 0.1), sm('#e8dcc0', 0.6)), 0, y0 + h + 0.05, 0.05, g); at(mesh(box(w + 0.16, 0.1, 0.1), sm('#e8dcc0', 0.6)), 0, y0 - 0.05, 0.05, g);
  at(mesh(box(0.06, h, 0.06), sm('#e8dcc0', 0.6)), 0, y0 + h / 2, 0.03, g); at(mesh(box(w, 0.06, 0.06), sm('#e8dcc0', 0.6)), 0, y0 + h * 0.62, 0.03, g);
  for (const s of [-1, 1]) at(mesh(rbox(0.55, h + 0.6, 0.16, 0.06), sm('#8a2a2a', 0.9)), s * (w / 2 + 0.25), y0 + h / 2 + 0.15, 0.12, g);
  return g; }

// ---------------- the map table ----------------
// land groups: 0 sea, 1 Greece, 2 Bulgaria, 3 other land (Yugoslavia, Albania, Romania with Southern Dobruja, Turkey)
const LAND_COL = ['#5f8fb2', '#e6c890', '#a8c684', '#d2cbbb'];
export const MAPK = { sx: 0.155, sz: 0.2, lon0: 24.3, lat0: 39.7 };
let HF = null;
export function mapPos(lon, lat) { return V(MAPR.x + (lon - MAPK.lon0) * MAPK.sx, TABLE_Y + mapH(lon, lat), MAPR.z - (lat - MAPK.lat0) * MAPK.sz); }
export function mapH(lon, lat) { const fx = (lon - BALK.LON0) / BALK.D, fy = (lat - BALK.LAT0) / BALK.D; const i = Math.max(0, Math.min(BALK.nx - 1e-6, fx)), j = Math.max(0, Math.min(BALK.ny - 1e-6, fy));
  const i0 = Math.floor(i), j0 = Math.floor(j), u = i - i0, v = j - j0; const H = (a, b) => HF[b * (BALK.nx + 1) + a];
  return (H(i0, j0) * (1 - u) + H(i0 + 1, j0) * u) * (1 - v) + (H(i0, j0 + 1) * (1 - u) + H(i0 + 1, j0 + 1) * u) * v; }
export function landAt(lon, lat) { const i = Math.floor((lon - BALK.LON0) / BALK.D), j = Math.floor((lat - BALK.LAT0) / BALK.D); return (i >= 0 && j >= 0 && i < BALK.nx && j < BALK.ny) ? +BALK.grid[j][i] : 0; }
function buildMap(parent) {
  const { nx, ny, grid } = BALK; const land = (i, j) => (i >= 0 && j >= 0 && i < nx && j < ny) ? +grid[j][i] : 0;
  const dist = new Float32Array(nx * ny).fill(99); const q = [];
  for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const L = land(i, j) > 0; for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) if ((land(i + a, j + b) > 0) !== L && i + a >= 0 && i + a < nx && j + b >= 0 && j + b < ny) { dist[j * nx + i] = 0; q.push(j * nx + i); break; } }
  for (let k = 0; k < q.length; k++) { const c = q[k], i = c % nx, j = (c - i) / nx; for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const ii = i + a, jj = j + b; if (ii < 0 || jj < 0 || ii >= nx || jj >= ny) continue; const n = jj * nx + ii; if ((land(ii, jj) > 0) === (land(i, j) > 0) && dist[n] > dist[c] + 1) { dist[n] = dist[c] + 1; q.push(n); } } }
  const r = rng(7); const noise = new Float32Array((nx + 1) * (ny + 1)).map(() => r());
  HF = new Float32Array((nx + 1) * (ny + 1));
  for (let j = 0; j <= ny; j++) for (let i = 0; i <= nx; i++) { let n = 0, d = 0, c = 0; for (const [a, b] of [[-1, -1], [0, -1], [-1, 0], [0, 0]]) { const ii = i + a, jj = j + b; if (land(ii, jj) > 0) { n++; d += dist[Math.max(0, Math.min(ny - 1, jj)) * nx + Math.max(0, Math.min(nx - 1, ii))]; } c++; }
    const lf = n / c; const inland = n === 4 ? Math.min(1, d / 4 / 12) : 0; HF[j * (nx + 1) + i] = lf * 0.008 + inland * (0.006 + 0.014 * noise[j * (nx + 1) + i]) * lf; }
  const pos = [], col = []; const C = new THREE.Color();
  const vtx = (i, j) => { const lon = BALK.LON0 + i * BALK.D, lat = BALK.LAT0 + j * BALK.D; return [(lon - MAPK.lon0) * MAPK.sx, HF[j * (nx + 1) + i], -(lat - MAPK.lat0) * MAPK.sz]; };
  for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const L = land(i, j); C.set(LAND_COL[L]);
    if (L === 0) { const d = dist[j * nx + i]; C.offsetHSL(0, 0, Math.max(0, 0.07 - d * 0.01)); } else { C.offsetHSL(0, 0, (r() - 0.5) * 0.03 + Math.min(0.05, dist[j * nx + i] * 0.004)); }
    // darker edge cells along the Greek–Bulgarian border
    if (L > 0) for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const n = land(i + a, j + b); if ((L === 1 && n === 2) || (L === 2 && n === 1)) { C.offsetHSL(0, 0.05, -0.16); break; } }
    const a = vtx(i, j), b = vtx(i + 1, j), c = vtx(i + 1, j + 1), d = vtx(i, j + 1);
    for (const p of [a, b, c, a, c, d]) { pos.push(...p); col.push(C.r, C.g, C.b); } }
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); geo.computeVertexNormals();
  const relief = at(mesh(geo, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.85, flatShading: true })), MAPR.x, TABLE_Y, MAPR.z, parent);
  const lm = new THREE.LineBasicMaterial({ color: '#4d6470', transparent: true, opacity: 0.3 }); const lp = [];
  for (let lon = 20; lon <= 29; lon += 2) lp.push(...mapPos(lon, 34.8).toArray(), ...mapPos(lon, 44.6).toArray());
  for (let lat = 36; lat <= 44; lat += 2) lp.push(...mapPos(19, lat).toArray(), ...mapPos(29.6, lat).toArray());
  const lg = new THREE.BufferGeometry(); const lpa = new Float32Array(lp); for (let k = 1; k < lpa.length; k += 3) lpa[k] = TABLE_Y + 0.0015; lg.setAttribute('position', new THREE.BufferAttribute(lpa, 3)); const lines = new THREE.LineSegments(lg, lm); lines.userData.noAO = true; parent.add(lines);
  return relief;
}
// an arrow that grows along a path of map points (Greek troops crossing the border)
export function makeArrow(color = '#c0392b') { const m = mat(color, { rough: 0.6, flat: false }); const g = new THREE.Group(); const body = at(mesh(box(1, 0.006, 1), m), 0, 0, 0, g); const head = new THREE.Shape([new THREE.Vector2(-0.04, 0), new THREE.Vector2(0.04, 0), new THREE.Vector2(0, 0.07)]);
  const hg = new THREE.ExtrudeGeometry(head, { depth: 0.006, bevelEnabled: false }); hg.rotateX(Math.PI / 2); const hd = at(mesh(hg, m), 0, 0.006, 0, g); g.userData = { body, head: hd }; return g; }

// ---------------- the world ----------------
export function buildWorld(scene, balk) {
  BALK = balk; makeTextures();
  const G = {}; for (const k of ['mtn', 'posts', 'today', 'town', 'sofia', 'paris', 'mapr', 'arch']) { G[k] = new THREE.Group(); scene.add(G[k]); }
  const W = { G };
  // ---- the border ----
  W.terrain = buildTerrain(G.mtn); buildForest(G.mtn);
  W.stones = STONES.map(s => borderStone(G.mtn, s.x, s.z));
  for (const x of [-40, -75, -110, 38, 72, 105]) borderStone(G.mtn, x, crestZ(x));
  W.bgHut = hut(G.posts, BG_HUT, Math.PI / 2 + 0.15); W.grHut = hut(G.posts, GR_HUT, Math.PI / 2 - 0.1, { roof: '#a2583a' });
  W.sentryBox = sentryBox(G.posts, SENTRY, SENTRY_YAW);
  W.flagBG = flag(G.posts, -7.3, -13.2, TEX.flagBG); W.flagGR = flag(G.posts, -7.0, 15.0, TEX.flagGR);
  woodpile(G.posts, -12.4, -13.4, 0.1); woodpile(G.posts, -12.2, 15.2, -0.2); bench(G.posts, -7.6, -17.4, Math.PI / 2 + 0.15); bench(G.posts, -7.4, 19.2, Math.PI / 2);
  W.sign = signpost(G.today, -2.3, 4.6, 0.3); bench(G.today, -6.5, 7.5, 0.4);
  // ---- Petrich ----
  const T = TOWN; cobbleGround(G.town, T);
  [[-9, -13, 0, { seed: 1 }], [0.5, -13.5, 0, { seed: 2, wall: '#e8d8b8', w: 8.5 }], [9.5, -13, 0, { seed: 3, upper: '#f0e0c8' }], [-15.5, -3.5, Math.PI / 2, { seed: 4, w: 7 }],
   [-15.5, 5.5, Math.PI / 2, { seed: 5, wall: '#e6dcc6', w: 7.5 }], [15.5, -4, -Math.PI / 2, { seed: 6, w: 7 }], [15.5, 5, -Math.PI / 2, { seed: 7, upper: '#efe4cc', w: 7.5 }],
   [-9, 22, Math.PI, { seed: 8 }], [10, 22, Math.PI, { seed: 9, wall: '#e8d8b8' }]].forEach(([x, z, yaw, o]) => balkanHouse(G.town, T.x + x, T.z + z, yaw, o));
  bellTower(G.town, T.x + 4, T.z - 25); planeTree(G.town, T.x - 7.5, T.z + 1.5, 1.05); fountain(G.town, T.x + 5.2, T.z - 9.0, 0);
  W.townWall = lowWall(G.town, T.x - 2.5, T.z + 7, 9, 0, 0.82); cart(G.town, T.x + 4.4, T.z + 7.6, 0.3); sacks(G.town, T.x - 8.0, T.z + 7.4, 5, 0.05);
  // the mountains south of the town (Belasitsa) as a backdrop
  for (const [x, z, s, h] of [[-120, 260, 150, 120], [40, 300, 190, 150], [200, 250, 140, 110], [-280, 300, 170, 130]]) { const c = at(mesh(new THREE.ConeGeometry(s, h, 7), mat('#6a7a4a', { rough: 0.95 })), T.x + x, h / 2 - 10, T.z + z, G.town); c.scale.z = 0.6; }
  // ---- Sofia office ----
  { const C = SOFIA; const wp = texMat(TEX.wallpaper, 0.95); room(G.sofia, C, { w: 7, d: 6, h: 3.8, floor: texMat(TEX.parquet, 0.7), wall: wp });
    const win = at(mesh(new THREE.PlaneGeometry(1.7, 2.5), mat('#ffffff', { flat: false, emissive: '#ffffff', ei: 0.85 })), C.x + 1.2, 2.15, C.z - 2.98, G.sofia); win.material.map = TEX.sofiaView; win.material.emissiveMap = TEX.sofiaView; win.castShadow = false;
    at(mesh(box(1.9, 0.12, 0.14), sm('#e8dcc0', 0.6)), C.x + 1.2, 3.45, C.z - 2.93, G.sofia); at(mesh(box(1.9, 0.12, 0.2), sm('#e8dcc0', 0.6)), C.x + 1.2, 0.86, C.z - 2.9, G.sofia);
    at(mesh(box(0.06, 2.5, 0.06), sm('#e8dcc0', 0.6)), C.x + 1.2, 2.15, C.z - 2.94, G.sofia);
    for (const s of [-1, 1]) at(mesh(rbox(0.5, 3.2, 0.14, 0.05), sm('#5a2a2a', 0.9)), C.x + 1.2 + s * 1.15, 2.0, C.z - 2.85, G.sofia);
    at(mesh(box(7, 0.9, 0.04), sm('#4a3424', 0.7)), C.x, 0.45, C.z - 2.97, G.sofia);
    W.sofiaDesk = table(G.sofia, C.x - 1.05, C.z - 0.9, 1.6, 0.85, DESK_Y, '#4a3020');
    W.teleTable = table(G.sofia, C.x + 1.5, C.z - 1.05, 1.1, 0.7, 0.74, '#5a3a24');
    W.telegraph = telegraph(G.sofia, C.x + 1.42, 0.74, C.z - 1.12, Math.PI);
    W.sofiaLamp = lamp(G.sofia, C.x - 1.6, DESK_Y, C.z - 1.1);
    W.opChair = chair(G.sofia, C.x + 1.68, C.z - 1.85, 0, '#5a3a2a');
    const bm = at(mesh(new THREE.PlaneGeometry(1.4, 1.28), texMat(TEX.balkMap, 0.9), { cast: false }), C.x - 3.48, 1.9, C.z - 0.6, G.sofia); bm.rotation.y = Math.PI / 2;
    W.flagSofia = flag(G.sofia, C.x - 0.2, C.z - 2.55, TEX.flagBG, 2.4);
    for (const [x, z, tex, yaw] of [[-0.85, -0.85, TEX.telegram, 0.1], [-1.3, -0.7, TEX.typedPage, -0.2]]) { const p = makePaper(tex, 0.22, 0.28); p.position.set(C.x + x, DESK_Y + 0.002, C.z + z); p.rotation.y = yaw; G.sofia.add(p); }
    W.tape = makePaper(TEX.typedPage, 0.6, 0.03); W.tape.position.set(C.x + 1.25, 0.742, C.z - 0.86); G.sofia.add(W.tape);
    W.sofiaLight = new THREE.PointLight('#ffd0a0', 0, 9, 1.4); W.sofiaLight.position.set(C.x + 0.6, 2.5, C.z + 1.2); G.sofia.add(W.sofiaLight);
  }
  // ---- the League Council, Paris ----
  { const C = PARIS; const pm = texMat(TEX.panel, 0.8); room(G.paris, C, { w: 16, d: 13, h: 6.2, floor: texMat(TEX.parquet, 0.6), wall: pm, ceil: '#f2ead8' });
    for (const z of [-3.5, 0.5, 4.5]) windowDrapes(G.paris, C.x - 7.97, C.z + z, Math.PI / 2, 1.7, 3.4, 1.0);
    const bz = texMat(TEX.baize, 0.95), wood = '#4a2e1e';
    W.councilTables = [table(G.paris, C.x, C.z - 3.0, 7.4, 1.0, DESK_Y, wood, 0, bz), table(G.paris, C.x - 3.2, C.z - 0.1, 0.9, 4.8, DESK_Y, wood, 0, bz), table(G.paris, C.x + 3.2, C.z - 0.1, 0.9, 4.8, DESK_Y, wood, 0, bz)];
    for (const [x, z] of [[0, -3.0], [-3.2, -0.1], [3.2, -0.1]]) { const skirt = at(mesh(box(x ? 0.92 : 7.42, 0.55, x ? 4.82 : 1.02), sm('#2a4a32', 0.95)), C.x + x, DESK_Y - 0.33, C.z + z, G.paris); skirt.scale.set(1, 1, 1); }
    W.councilSeats = [[-1.6, -4.15, 0], [0, -4.15, 0], [1.6, -4.15, 0], [-4.15, -1.3, Math.PI / 2], [-4.15, 1.0, Math.PI / 2], [4.15, -1.3, -Math.PI / 2], [4.15, 1.0, -Math.PI / 2]].map(([x, z, yaw]) => ({ x: C.x + x, z: C.z + z, yaw, chair: chair(G.paris, C.x + x, C.z + z, yaw, '#8a2a2a') }));
    W.chandelier = chandelier(G.paris, C.x, 4.9, C.z - 0.8);
    for (const [x, z, yaw] of [[-2.0, -2.85, 0], [0.3, -2.9, 0.15], [1.8, -2.8, -0.1], [-3.15, -1.0, 1.4], [-3.2, 1.2, 1.6], [3.2, -1.1, -1.5], [3.15, 0.9, -1.7]]) { const p = makePaper(TEX.typedPage, 0.21, 0.28); p.position.set(C.x + x, DESK_Y + 0.002, C.z + z); p.rotation.y = yaw; G.paris.add(p); }
    for (const [x, z] of [[-1.0, -2.75], [1.0, -2.75], [-3.0, 0.1], [3.0, 0.1]]) { at(mesh(cyl(0.05, 0.07, 0.24, 10), mat('#d8e8ee', { rough: 0.05, metal: 0.1, flat: false, opacity: 0.55 })), C.x + x, DESK_Y + 0.12, C.z + z, G.paris); }
    const frame = (x, y, z, w, h, yaw) => { const g = at(new THREE.Group(), x, y, z, G.paris); g.rotation.y = yaw; at(mesh(box(w + 0.2, h + 0.2, 0.06), sm('#c8a040', 0.35, { metal: 0.6 })), 0, 0, 0, g); at(mesh(box(w, h, 0.07), sm('#5a5040', 0.8)), 0, 0, 0.005, g); };
    frame(C.x, 3.4, C.z - 6.45, 3.0, 2.0, 0); frame(C.x + 7.95, 3.4, C.z - 1.0, 2.2, 1.6, -Math.PI / 2);
    W.parisFill = new THREE.PointLight('#fff0d8', 0, 22, 1.2); W.parisFill.position.set(C.x, 4.5, C.z + 1); G.paris.add(W.parisFill);
  }
  // ---- the map table ----
  { const C = MAPR; const rel = buildMap(G.mapr); at(mesh(box(1.84, 0.06, 2.1), sm('#3a2a1e', 0.6)), C.x - 0.13, TABLE_Y - 0.034, C.z + 0.02, G.mapr);
    for (const [sx, sz] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) at(mesh(box(0.08, TABLE_Y - 0.06, 0.08), sm('#2a1e14', 0.6)), C.x - 0.13 + sx * 0.84, (TABLE_Y - 0.06) / 2, C.z + 0.02 + sz * 0.98, G.mapr);
    const fl = new THREE.PlaneGeometry(14, 14); fl.rotateX(-Math.PI / 2); at(mesh(fl, texMat(TEX.parquet, 0.7), { cast: false }), C.x, 0, C.z, G.mapr);
    W.mapLight = new THREE.SpotLight('#ffe2b8', 0, 9, 0.7, 0.6, 1.2); W.mapLight.position.set(C.x - 0.1, 3.1, C.z + 0.3); W.mapLight.target.position.set(C.x - 0.1, TABLE_Y, C.z); G.mapr.add(W.mapLight, W.mapLight.target);
    W.arrow = makeArrow(); G.mapr.add(W.arrow);
  }
  // ---- the archive ----
  { const C = ARCH; room(G.arch, C, { w: 8, d: 7, h: 3.4, floor: texMat(TEX.parquet, 0.6), wall: texMat(TEX.greyWall, 0.95), ceil: '#f0eee8' });
    for (const x of [-2.4, -0.8, 0.8, 2.4]) { const sh = at(new THREE.Group(), C.x + x, 0, C.z - 3.25, G.arch); at(mesh(box(1.55, 2.6, 0.4), sm('#5a4030', 0.7)), 0, 1.3, 0, sh);
      for (let k = 0; k < 4; k++) { const bk = at(mesh(new THREE.PlaneGeometry(1.4, 0.5), texMat(TEX.books, 0.85), { cast: false }), 0, 0.42 + k * 0.6, 0.205, sh); if (k % 2) bk.scale.x = -1; } }
    W.archTable = table(G.arch, C.x, C.z - 0.6, 2.0, 1.0, DESK_Y, '#7a5a3a');
    W.archLamp = lamp(G.arch, C.x - 0.75, DESK_Y, C.z - 0.85, '#2a3a4a');
    for (const [x, z, tex, yaw, y] of [[0.35, -0.55, TEX.paperOld, 0.2, 0], [0.55, -0.8, TEX.typedPage, -0.3, 0.002], [-0.3, -0.4, TEX.photo, 0.1, 0]]) { const p = makePaper(tex, tex === TEX.photo ? 0.2 : 0.26, tex === TEX.photo ? 0.15 : 0.34); p.position.set(C.x + x, DESK_Y + 0.002 + y, C.z + z); p.rotation.y = yaw; G.arch.add(p); }
    const rug = new THREE.PlaneGeometry(3.2, 2.2); rug.rotateX(-Math.PI / 2); at(mesh(rug, sm('#7a3a2a', 0.95), { cast: false }), C.x + 0.4, 0.004, C.z + 0.9, G.arch);
    const ph = at(new THREE.Group(), C.x + 3.97, 1.8, C.z - 0.5, G.arch); ph.rotation.y = -Math.PI / 2; at(mesh(box(1.0, 0.75, 0.04), sm('#2a2018', 0.6)), 0, 0, 0, ph); at(mesh(new THREE.PlaneGeometry(0.86, 0.62), texMat(TEX.photo, 0.9), { cast: false }), 0, 0, 0.025, ph);
    W.archWin = at(mesh(box(1.6, 1.8, 0.04), mat('#eef4ff', { emissive: '#e8f0ff', ei: 1.0, flat: false }), { cast: false }), C.x - 3.98, 1.75, C.z + 0.6, G.arch); W.archWin.rotation.y = Math.PI / 2;
    W.archLight = new THREE.PointLight('#ffe8c8', 0, 10, 1.3); W.archLight.position.set(C.x, 2.8, C.z + 0.8); G.arch.add(W.archLight);
  }
  return W;
}
