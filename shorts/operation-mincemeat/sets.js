// Sets for the Operation Mincemeat Short (1943). One world, several places far apart; each is a group shown per shot.
//   OFF     naval intelligence office, London (origin): desk, wall map, filing cabinets, taped window
//   STREET  Whitehall-style London street: stone ministry, sandbags, a double-decker, barrage balloons, the clock tower
//   MAPR    a map room: a blocky relief map of the Mediterranean on a table (built from real coastline data)
//   MAD     a night office in Madrid: lamp, the letter, a copy camera
//   SEA     off Huelva, Spain: open sea, the submarine, a sardine boat, the coast
//   BEACH   a Sicilian beach at dawn: landing craft, hills
//   CEM     the cemetery in Huelva: whitewashed niche walls, cypresses, the grave
import { THREE, rng, V, mat, mesh, box, rbox, cyl, at, mergeGeometries, shade } from './engine.js';

export const OFF = V(0, 0, 0), STREET = V(200, 0, 0), MAPR = V(400, 0, 0), MAD = V(600, 0, 0), SEA = V(1000, 0, 0), BEACH = V(2000, 0, 0), CEM = V(3000, 0, 0);
export const DESK_Y = 0.79, TABLE_Y = 0.92;
const sm = (c, rough = 0.85, extra = {}) => mat(c, { rough, flat: false, ...extra });
const glow = (c, ei = 1.5) => mat(c, { emissive: c, ei, flat: false });

// ---------------- canvas textures ----------------
function canvasTex(w, h, draw, rep = [1, 1]) { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep[0], rep[1]); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; }
const texMat = (t, rough = 0.85, extra = {}) => new THREE.MeshStandardMaterial({ map: t, roughness: rough, ...extra });
const speck = (g, w, h, n, cols, r, smin = 1, smax = 3) => { for (let i = 0; i < n; i++) { g.fillStyle = cols[Math.floor(r() * cols.length)]; const s = smin + r() * (smax - smin); g.fillRect(r() * w, r() * h, s, s); } };
const scribble = (g, x, y, w, lines, gap, col, r, lw = 2) => { g.strokeStyle = col; g.lineWidth = lw; for (let l = 0; l < lines; l++) { g.beginPath(); let px = x; const yy = y + l * gap; g.moveTo(px, yy); const end = x + w * (l === lines - 1 ? 0.55 : 0.92 + r() * 0.08); while (px < end) { px += 4 + r() * 6; g.lineTo(px, yy + (r() - 0.5) * gap * 0.35); } g.stroke(); } };
const typed = (g, x, y, w, lines, gap, col, r, size = 9) => { g.fillStyle = col; for (let l = 0; l < lines; l++) { let px = x; const end = x + w * (l === lines - 1 ? 0.5 : 0.95); while (px < end) { const ww = size * (1 + Math.floor(r() * 6)); g.fillRect(px, y + l * gap, Math.min(ww, end - px), size * 0.9); px += ww + size; } } };
export const TEX = {};
let MED = null;
function makeTextures() {
  const r = rng(43);
  TEX.parquet = canvasTex(512, 512, (g, w, h) => { g.fillStyle = '#6b4a30'; g.fillRect(0, 0, w, h);
    for (let y = 0; y < 16; y++) for (let x = 0; x < 4; x++) { const v = r(); g.fillStyle = `rgb(${96 + v * 34},${64 + v * 22},${40 + v * 14})`; const o = (y % 2) * 64; g.fillRect(((x * 128 + o) % w), y * 32 + 1, 126, 30); if (x * 128 + o + 126 > w) g.fillRect(x * 128 + o - w, y * 32 + 1, 126, 30); }
    speck(g, w, h, 1800, ['rgba(50,30,18,0.35)', 'rgba(140,100,64,0.25)'], r, 1, 3); }, [3, 3]);
  TEX.plaster = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#e3d8bf'; g.fillRect(0, 0, w, h); speck(g, w, h, 1600, ['rgba(160,140,110,0.18)', 'rgba(255,250,235,0.3)'], r, 1, 4); }, [4, 2]);
  TEX.green = canvasTex(256, 128, (g, w, h) => { g.fillStyle = '#3c5446'; g.fillRect(0, 0, w, h); speck(g, w, h, 900, ['rgba(20,36,28,0.3)', 'rgba(90,120,100,0.2)'], r, 1, 3); }, [4, 1]);
  TEX.stone = canvasTex(512, 512, (g, w, h) => { g.fillStyle = '#d6cfbe'; g.fillRect(0, 0, w, h);
    for (let y = 0; y < h; y += 32) { g.fillStyle = 'rgba(120,110,95,0.45)'; g.fillRect(0, y, w, 2); for (let x = (y / 32 % 2) * 48; x < w; x += 96) g.fillRect(x, y, 2, 32); }
    speck(g, w, h, 2500, ['rgba(110,100,86,0.25)', 'rgba(255,252,240,0.35)', 'rgba(70,70,70,0.15)'], r, 1, 4); }, [1, 1]);
  TEX.brick = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#5a4038'; g.fillRect(0, 0, w, h);
    for (let y = 0; y < 16; y++) for (let x = 0; x < 5; x++) { const v = r(); g.fillStyle = `rgb(${120 + v * 30},${72 + v * 18},${58 + v * 12})`; g.fillRect(x * 56 + (y % 2) * 28 - 28, y * 16 + 1, 54, 14); }
    speck(g, w, h, 1200, ['rgba(40,30,26,0.3)', 'rgba(180,140,120,0.2)'], r, 1, 3); }, [1, 1]);
  TEX.asphalt = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#4a4a4c'; g.fillRect(0, 0, w, h); speck(g, w, h, 4000, ['#3e3e40', '#58585a', '#2f2f31', '#646466'], r, 1, 2); }, [4, 60]);
  TEX.slabs = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#a9a69e'; g.fillRect(0, 0, w, h); g.fillStyle = 'rgba(70,68,64,0.6)'; for (let i = 0; i < 4; i++) { g.fillRect(0, i * 64, w, 2); g.fillRect(i * 64, 0, 2, h); } speck(g, w, h, 1500, ['rgba(80,78,74,0.3)', 'rgba(200,198,190,0.3)'], r, 1, 3); }, [2, 60]);
  TEX.window = canvasTex(128, 192, (g, w, h) => { g.fillStyle = '#2a3138'; g.fillRect(0, 0, w, h); g.fillStyle = '#e8e2d2'; g.fillRect(0, 0, w, 8); g.fillRect(0, h - 8, w, 8); g.fillRect(0, 0, 8, h); g.fillRect(w - 8, 0, 8, h); g.fillRect(w / 2 - 3, 0, 6, h); g.fillRect(0, h / 2 - 3, w, 6);
    g.strokeStyle = 'rgba(230,222,196,0.85)'; g.lineWidth = 5; for (const [x0, x1] of [[8, w / 2 - 3], [w / 2 + 3, w - 8]]) for (const [y0, y1] of [[8, h / 2 - 3], [h / 2 + 3, h - 8]]) { g.beginPath(); g.moveTo(x0, y0); g.lineTo(x1, y1); g.moveTo(x1, y0); g.lineTo(x0, y1); g.stroke(); } }, [1, 1]);
  TEX.folder = canvasTex(256, 340, (g, w, h) => { g.fillStyle = '#d2b47c'; g.fillRect(0, 0, w, h); speck(g, w, h, 800, ['rgba(120,90,50,0.2)', 'rgba(250,235,200,0.3)'], r, 1, 3);
    g.fillStyle = '#f3ead4'; g.fillRect(40, 70, 176, 64); g.fillStyle = '#2a2520'; g.font = 'bold 17px monospace'; g.textAlign = 'center'; g.fillText('OPERATION', 128, 96); g.font = 'bold 22px monospace'; g.fillText('MINCEMEAT', 128, 122);
    g.save(); g.translate(128, 230); g.rotate(-0.12); g.strokeStyle = '#b8282a'; g.lineWidth = 5; g.strokeRect(-92, -26, 184, 52); g.fillStyle = '#b8282a'; g.font = 'bold 30px monospace'; g.fillText('MOST SECRET', 0, 11); g.restore(); });
  TEX.idcard = canvasTex(460, 320, (g, w, h) => { g.fillStyle = '#e9dfc6'; g.fillRect(0, 0, w, h); speck(g, w, h, 600, ['rgba(120,100,70,0.15)'], r, 1, 3);
    g.strokeStyle = '#6a5a44'; g.lineWidth = 3; g.strokeRect(10, 10, w - 20, h - 20); g.fillStyle = '#2a2520'; g.textAlign = 'left'; g.font = 'bold 22px serif'; g.fillText('NAVAL IDENTITY CARD', 30, 48);
    g.font = '15px serif'; g.fillText('No. 148228', 330, 48);
    g.fillStyle = '#7a6e5c'; g.fillRect(30, 70, 130, 170); g.fillStyle = '#c9b49a'; g.fillRect(55, 105, 80, 85); g.fillStyle = '#4a3a2c'; g.fillRect(55, 95, 80, 24); g.fillStyle = '#2e3a52'; g.fillRect(40, 190, 110, 50); g.fillStyle = '#20201e'; g.fillRect(78, 140, 8, 8); g.fillRect(104, 140, 8, 8);
    g.fillStyle = '#2a2520'; g.font = '15px serif'; g.fillText('Surname', 185, 90); g.fillText('Other names', 185, 150); g.fillText('Rank', 185, 210);
    g.font = 'bold 26px monospace'; g.fillText('MARTIN', 185, 120); g.fillText('WILLIAM', 185, 180); g.fillText('MAJOR, R.M.', 185, 240);
    g.strokeStyle = '#3a4a6a'; g.lineWidth = 2; g.beginPath(); g.moveTo(185, 285); for (let x = 185; x < 320; x += 8) g.lineTo(x, 280 + Math.sin(x * 0.3) * 6); g.stroke(); });
  TEX.inkstamp = canvasTex(128, 128, (g, w, h) => { g.clearRect(0, 0, w, h); g.strokeStyle = 'rgba(150,30,40,0.85)'; g.lineWidth = 6; g.beginPath(); g.arc(64, 64, 52, 0, 7); g.stroke(); g.lineWidth = 3; g.beginPath(); g.arc(64, 64, 38, 0, 7); g.stroke(); g.fillStyle = 'rgba(150,30,40,0.85)'; g.font = 'bold 15px serif'; g.textAlign = 'center'; g.fillText('ADMIRALTY', 64, 60); g.fillText('1943', 64, 80); });
  TEX.letter = canvasTex(256, 360, (g, w, h) => { g.fillStyle = '#f2ecdc'; g.fillRect(0, 0, w, h); g.fillStyle = '#2a2520'; g.font = 'bold 12px monospace'; g.textAlign = 'center'; g.fillText('PERSONAL AND MOST SECRET', w / 2, 30); typed(g, 26, 60, 204, 16, 16, 'rgba(40,36,32,0.85)', r, 6); scribble(g, 130, 340, 90, 1, 10, '#203050', r, 2); });
  TEX.loveLetter = canvasTex(256, 340, (g, w, h) => { g.fillStyle = '#f4ead8'; g.fillRect(0, 0, w, h); scribble(g, 24, 40, 206, 14, 20, 'rgba(40,50,110,0.85)', r, 2); });
  TEX.bank = canvasTex(256, 340, (g, w, h) => { g.fillStyle = '#efeadf'; g.fillRect(0, 0, w, h); g.fillStyle = '#1f3a2a'; g.font = 'bold 20px serif'; g.textAlign = 'center'; g.fillText('LLOYDS BANK', w / 2, 40); g.fillStyle = '#2a2520'; g.font = '12px serif'; g.fillText('OVERDRAFT  £79 19s 2d', w / 2, 66); typed(g, 26, 92, 204, 11, 16, 'rgba(40,36,32,0.8)', r, 6); });
  TEX.receipt = canvasTex(160, 240, (g, w, h) => { g.fillStyle = '#f5f0e2'; g.fillRect(0, 0, w, h); g.fillStyle = '#2a2520'; g.font = 'bold 13px serif'; g.textAlign = 'center'; g.fillText('JEWELLERS · LONDON', w / 2, 26); g.font = 'italic 12px serif'; g.fillText('one diamond ring', w / 2, 60); typed(g, 18, 84, 124, 6, 16, 'rgba(40,36,32,0.7)', r, 5); g.font = 'bold 14px serif'; g.fillText('£53 0s 6d', w / 2, 214); });
  TEX.photo = canvasTex(180, 240, (g, w, h) => { g.fillStyle = '#f4f1ea'; g.fillRect(0, 0, w, h); const gr = g.createLinearGradient(0, 14, 0, 190); gr.addColorStop(0, '#b9c3c6'); gr.addColorStop(1, '#6f7a78'); g.fillStyle = gr; g.fillRect(12, 12, w - 24, 186);
    g.fillStyle = '#3a3430'; g.fillRect(48, 52, 84, 56); g.fillStyle = '#d7c3ad'; g.fillRect(56, 70, 68, 66); g.fillStyle = '#3a3430'; g.fillRect(48, 60, 14, 80); g.fillRect(118, 60, 14, 80); g.fillStyle = '#1e1e1e'; g.fillRect(72, 92, 7, 7); g.fillRect(101, 92, 7, 7); g.fillStyle = '#8a3a3a'; g.fillRect(80, 116, 20, 5);
    g.fillStyle = '#d7d2cc'; g.fillRect(40, 140, 100, 58); g.fillStyle = '#2a2520'; g.font = 'italic 16px serif'; g.textAlign = 'center'; g.fillText('love, Pam', w / 2, 224); });
  TEX.envelope = canvasTex(256, 160, (g, w, h) => { g.fillStyle = '#eadfca'; g.fillRect(0, 0, w, h); g.strokeStyle = 'rgba(120,100,70,0.5)'; g.lineWidth = 2; g.beginPath(); g.moveTo(0, 0); g.lineTo(w / 2, h * 0.55); g.lineTo(w, 0); g.stroke(); g.fillStyle = '#a02828'; g.beginPath(); g.arc(w / 2, h * 0.55, 12, 0, 7); g.fill(); });
  TEX.clock = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#f3eedf'; g.beginPath(); g.arc(128, 128, 124, 0, 7); g.fill(); g.fillStyle = '#2a2520'; for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2; g.save(); g.translate(128 + Math.sin(a) * 100, 128 - Math.cos(a) * 100); g.rotate(a); g.fillRect(-3, -12, 6, 24); g.restore(); } g.lineCap = 'round'; g.strokeStyle = '#1c1c1c'; g.lineWidth = 8; g.beginPath(); g.moveTo(128, 128); g.lineTo(128 + 52, 128 - 30); g.stroke(); g.lineWidth = 5; g.beginPath(); g.moveTo(128, 128); g.lineTo(128 - 10, 128 - 92); g.stroke(); });
  TEX.headstone = canvasTex(400, 560, (g, w, h) => { g.fillStyle = '#ecebe6'; g.fillRect(0, 0, w, h); speck(g, w, h, 1400, ['rgba(150,150,145,0.2)', 'rgba(255,255,255,0.5)'], r, 1, 4);
    g.fillStyle = '#3a3a3a'; g.textAlign = 'center'; g.fillRect(w / 2 - 5, 40, 10, 70); g.fillRect(w / 2 - 26, 58, 52, 10);
    g.font = 'bold 40px serif'; g.fillText('WILLIAM', w / 2, 168); g.fillText('MARTIN', w / 2, 214); g.font = '18px serif'; g.fillStyle = '#5a5a58'; typed(g, 70, 250, 260, 4, 22, 'rgba(70,70,68,0.55)', r, 6);
    g.fillStyle = '#3a3a3a'; g.font = 'bold 26px serif'; g.fillText('GLYNDWR MICHAEL', w / 2, 400); g.font = 'italic 20px serif'; g.fillText('served as', w / 2, 432); g.font = 'bold 22px serif'; g.fillText('MAJOR WILLIAM MARTIN, RM', w / 2, 464); });
  TEX.sand = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#d9c39a'; g.fillRect(0, 0, w, h); speck(g, w, h, 3500, ['#cdb588', '#e4d0aa', '#bfa67c', '#e9dab9'], r, 1, 3); }, [8, 8]);
  TEX.gravel = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#d8d2c4'; g.fillRect(0, 0, w, h); speck(g, w, h, 4000, ['#c4bcac', '#e8e4da', '#b0a898', '#f0ece4'], r, 1, 4); }, [6, 6]);
  TEX.tiles = canvasTex(256, 256, (g, w, h) => { for (let y = 0; y < 8; y++) for (let x = 0; x < 8; x++) { g.fillStyle = (x + y) % 2 ? '#8a3a28' : '#b8806a'; g.fillRect(x * 32, y * 32, 32, 32); } g.fillStyle = 'rgba(40,20,14,0.5)'; for (let i = 0; i <= 8; i++) { g.fillRect(i * 32 - 1, 0, 2, h); g.fillRect(0, i * 32 - 1, w, 2); } speck(g, w, h, 900, ['rgba(40,20,14,0.2)', 'rgba(255,220,190,0.15)'], r, 1, 3); }, [3, 3]);
  TEX.ochre = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#c9a46a'; g.fillRect(0, 0, w, h); speck(g, w, h, 1600, ['rgba(140,100,50,0.22)', 'rgba(240,210,160,0.25)'], r, 1, 4); }, [3, 2]);
  TEX.panel = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#3a2a1e'; g.fillRect(0, 0, w, h); for (let x = 0; x < w; x += 64) { g.fillStyle = 'rgba(20,12,8,0.6)'; g.fillRect(x, 0, 3, h); g.strokeStyle = 'rgba(90,64,44,0.6)'; g.lineWidth = 3; g.strokeRect(x + 12, 20, 40, h - 40); } speck(g, w, h, 900, ['rgba(20,12,8,0.3)', 'rgba(110,80,56,0.25)'], r, 1, 3); }, [6, 1]);
  TEX.niche = canvasTex(512, 256, (g, w, h) => { g.fillStyle = '#f2f0ea'; g.fillRect(0, 0, w, h); for (let y = 0; y < 4; y++) for (let x = 0; x < 6; x++) { const X = 12 + x * 83, Y = 14 + y * 60; g.fillStyle = '#d4d0c6'; g.fillRect(X, Y, 72, 50); g.fillStyle = ['#e8e4dc', '#dcd6ca', '#efece6', '#cfc9bc'][Math.floor(r() * 4)]; g.fillRect(X + 4, Y + 4, 64, 42); typed(g, X + 12, Y + 14, 48, 2, 10, 'rgba(90,90,90,0.5)', r, 4); if (r() < 0.35) { g.fillStyle = ['#c8384a', '#e0b040', '#ffffff', '#d86aa0'][Math.floor(r() * 4)]; g.fillRect(X + 52, Y + 30, 10, 12); } } }, [3, 1]);
  TEX.newspaper = canvasTex(256, 180, (g, w, h) => { g.fillStyle = '#e6e0cf'; g.fillRect(0, 0, w, h); g.fillStyle = '#1c1c1c'; g.font = 'bold 22px serif'; g.textAlign = 'center'; g.fillText('THE DAILY NEWS', w / 2, 26); g.fillRect(10, 34, w - 20, 2); typed(g, 14, 46, 108, 8, 14, 'rgba(30,30,30,0.7)', r, 5); typed(g, 134, 46, 108, 8, 14, 'rgba(30,30,30,0.7)', r, 5); });
  // the Mediterranean, painted (for the wall map in the office)
  TEX.wallMap = canvasTex(800, 400, (g, w, h) => { g.fillStyle = '#e8dcc0'; g.fillRect(0, 0, w, h); const sx = w / MED.nx, sy = h / MED.ny;
    const COL = ['#9fb6bf', '#d7bf8e', '#c3c58f', '#e0b48a', '#c4d0a2', '#e2cd99', '#d08080', '#d2bea0', '#cdbb98'];
    for (let j = 0; j < MED.ny; j++) for (let i = 0; i < MED.nx; i++) { g.fillStyle = COL[+MED.grid[j][i]]; g.fillRect(i * sx, h - (j + 1) * sy, sx + 0.6, sy + 0.6); }
    g.strokeStyle = 'rgba(60,50,40,0.25)'; g.lineWidth = 1; for (let i = 1; i < 8; i++) { g.beginPath(); g.moveTo(i * w / 8, 0); g.lineTo(i * w / 8, h); g.stroke(); } for (let j = 1; j < 4; j++) { g.beginPath(); g.moveTo(0, j * h / 4); g.lineTo(w, j * h / 4); g.stroke(); }
    g.strokeStyle = '#5a4a38'; g.lineWidth = 8; g.strokeRect(0, 0, w, h); });
}

// ---------------- the map table ----------------
// land groups: 0 sea, 1 Iberia, 2 France, 3 Italy (with Sicily and Sardinia), 4 Greece, 5 North Africa, 6 Malta, 7 Turkey, 8 rest of Europe
const LAND_COL = ['#7d9fae', '#d3b98a', '#bfc28c', '#e0b083', '#bdd09c', '#e2c995', '#d07a6e', '#d2bc9c', '#c8b694'];
export const MAPK = { sx: 0.079, sz: 0.1, lon0: 10, lat0: 38.3 }; // metres per degree, map centre
let HF = null; // vertex heights
export function mapPos(lon, lat) { return V(MAPR.x + (lon - MAPK.lon0) * MAPK.sx, TABLE_Y + mapH(lon, lat), MAPR.z - (lat - MAPK.lat0) * MAPK.sz); }
export function mapLL(x, z) { return [(x - MAPR.x) / MAPK.sx + MAPK.lon0, -(z - MAPR.z) / MAPK.sz + MAPK.lat0]; }
export function mapH(lon, lat) { // bilinear height of the relief surface
  const fx = (lon - MED.LON0) / MED.D, fy = (lat - MED.LAT0) / MED.D; const i = Math.max(0, Math.min(MED.nx - 1e-6, fx)), j = Math.max(0, Math.min(MED.ny - 1e-6, fy));
  const i0 = Math.floor(i), j0 = Math.floor(j), u = i - i0, v = j - j0; const H = (a, b) => HF[b * (MED.nx + 1) + a];
  return (H(i0, j0) * (1 - u) + H(i0 + 1, j0) * u) * (1 - v) + (H(i0, j0 + 1) * (1 - u) + H(i0 + 1, j0 + 1) * u) * v;
}
function buildMap(parent) {
  const { nx, ny, grid } = MED; const land = (i, j) => (i >= 0 && j >= 0 && i < nx && j < ny) ? +grid[j][i] : 0;
  // distance (in cells) from the coast, both ways
  const dist = new Float32Array(nx * ny).fill(99); const q = [];
  for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const L = land(i, j) > 0; for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) if ((land(i + a, j + b) > 0) !== L && i + a >= 0 && i + a < nx && j + b >= 0 && j + b < ny) { dist[j * nx + i] = 0; q.push(j * nx + i); break; } }
  for (let k = 0; k < q.length; k++) { const c = q[k], i = c % nx, j = (c - i) / nx; for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const ii = i + a, jj = j + b; if (ii < 0 || jj < 0 || ii >= nx || jj >= ny) continue; const n = jj * nx + ii; if ((land(ii, jj) > 0) === (land(i, j) > 0) && dist[n] > dist[c] + 1) { dist[n] = dist[c] + 1; q.push(n); } } }
  const r = rng(7); const noise = new Float32Array((nx + 1) * (ny + 1)).map(() => r());
  HF = new Float32Array((nx + 1) * (ny + 1));
  for (let j = 0; j <= ny; j++) for (let i = 0; i <= nx; i++) { let n = 0, d = 0, c = 0; for (const [a, b] of [[-1, -1], [0, -1], [-1, 0], [0, 0]]) { const ii = i + a, jj = j + b; if (land(ii, jj) > 0) { n++; d += dist[Math.max(0, Math.min(ny - 1, jj)) * nx + Math.max(0, Math.min(nx - 1, ii))]; } c++; }
    const lf = n / c; const inland = n === 4 ? Math.min(1, d / 4 / 10) : 0; HF[j * (nx + 1) + i] = lf * 0.008 + inland * (0.006 + 0.016 * noise[j * (nx + 1) + i]) * (lf); }
  const pos = [], col = []; const C = new THREE.Color();
  const vtx = (i, j) => { const lon = MED.LON0 + i * MED.D, lat = MED.LAT0 + j * MED.D; return [(lon - MAPK.lon0) * MAPK.sx, HF[j * (nx + 1) + i], -(lat - MAPK.lat0) * MAPK.sz]; };
  for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const L = land(i, j); C.set(LAND_COL[L]);
    if (L === 0) { const d = dist[j * nx + i]; C.offsetHSL(0, 0, Math.max(0, 0.07 - d * 0.012)); } else { C.offsetHSL(0, 0, (r() - 0.5) * 0.03 + Math.min(0.06, dist[j * nx + i] * 0.006)); }
    const a = vtx(i, j), b = vtx(i + 1, j), c = vtx(i + 1, j + 1), d = vtx(i, j + 1);
    for (const p of [a, b, c, a, c, d]) { pos.push(...p); col.push(C.r, C.g, C.b); } }
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); geo.computeVertexNormals();
  const m = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.85, flatShading: true });
  const relief = at(mesh(geo, m), MAPR.x, TABLE_Y, MAPR.z, parent);
  // grid lines (meridians and parallels every 5 degrees), just above the sea
  const lm = new THREE.LineBasicMaterial({ color: '#4d6470', transparent: true, opacity: 0.35 }); const lp = [];
  for (let lon = -10; lon <= 30; lon += 5) lp.push(...mapPos(lon, 30).toArray(), ...mapPos(lon, 46.6).toArray().map((v, k) => v));
  for (let lat = 30; lat <= 46; lat += 5) lp.push(...mapPos(-10, lat).toArray(), ...mapPos(30, lat).toArray());
  const lg = new THREE.BufferGeometry(); const lpa = new Float32Array(lp); for (let k = 1; k < lpa.length; k += 3) lpa[k] = TABLE_Y + 0.0015; lg.setAttribute('position', new THREE.BufferAttribute(lpa, 3)); const lines = new THREE.LineSegments(lg, lm); lines.userData.noAO = true; parent.add(lines);
  return relief;
}

// ---------------- props ----------------
export function makeStamp() { const g = new THREE.Group(); // rubber stamp; origin at the grip, the rubber face 0.11 below
  at(mesh(new THREE.SphereGeometry(0.022, 10, 8), sm('#6a4428', 0.6)), 0, 0, 0, g); at(mesh(cyl(0.009, 0.012, 0.06, 8), sm('#6a4428', 0.6)), 0, -0.04, 0, g);
  at(mesh(rbox(0.07, 0.025, 0.05, 0.006), sm('#5a3a22', 0.6)), 0, -0.082, 0, g); at(mesh(box(0.064, 0.012, 0.044), sm('#3a1a1e', 0.9)), 0, -0.1, 0, g); return g; }
export function makeBriefcase() { const g = new THREE.Group(); const lm = sm('#1c1816', 0.45);
  at(mesh(rbox(0.44, 0.07, 0.32, 0.012), lm), 0, 0.035, 0, g); // base (open box)
  const lid = at(new THREE.Group(), 0, 0.07, -0.16, g); at(mesh(rbox(0.44, 0.035, 0.32, 0.012), lm), 0, 0.017, 0.16, lid); // hinged at the back
  at(mesh(box(0.42, 0.004, 0.3), sm('#4a2e22', 0.8), { cast: false }), 0, 0.0005, 0.16, lid);
  for (const s of [-1, 1]) at(mesh(box(0.03, 0.02, 0.012), sm('#b8a060', 0.3, { metal: 0.7 })), 0.12 * s, 0.01, 0.323, lid);
  const handle = at(mesh(new THREE.TorusGeometry(0.045, 0.009, 6, 12, Math.PI), lm), 0, 0.07, 0.17, g); handle.rotation.x = 0; handle.position.set(0, 0.06, 0.165); handle.rotation.set(Math.PI / 2, 0, 0); handle.rotation.set(0, 0, 0);
  const inner = at(mesh(box(0.41, 0.004, 0.29), sm('#3a241c', 0.85), { cast: false }), 0, 0.068, 0, g);
  g.userData.lid = lid; g.userData.handle = handle; return g; }
export function makeChain(len = 0.6, n = 26) { const geos = []; for (let i = 0; i < n; i++) { const t = new THREE.TorusGeometry(0.008, 0.0028, 4, 8); if (i % 2) t.rotateY(Math.PI / 2); t.translate(0, 0, i * len / n); geos.push(t); } return mesh(mergeGeometries(geos), sm('#b9bcbf', 0.3, { metal: 0.85 }), { cast: false }); }
export function makeEnvelope(big = false) { const w = big ? 0.24 : 0.16, d = big ? 0.15 : 0.1; const m = [sm('#eadfca'), sm('#eadfca'), texMat(TEX.envelope, 0.85), sm('#e2d6bf'), sm('#eadfca'), sm('#eadfca')]; const e = new THREE.Mesh(box(w, 0.004, d), m); e.castShadow = true; e.receiveShadow = true; return e; }
export function makePaper(tex, w, d) { const m = [sm('#eee6d4'), sm('#eee6d4'), texMat(tex, 0.9), sm('#e6dcc8'), sm('#eee6d4'), sm('#eee6d4')]; const p = new THREE.Mesh(box(w, 0.0016, d), m); p.receiveShadow = true; p.castShadow = true; return p; }
export function makeRake() { const g = new THREE.Group(); // a croupier-style map rake; origin at the head, the pole runs along +z
  at(mesh(box(0.16, 0.02, 0.012), sm('#6a4a30', 0.6)), 0, 0.01, 0, g); const p = at(mesh(cyl(0.008, 0.008, 1.6, 6), sm('#7a5636', 0.6)), 0, 0.03, 0.8, g); p.rotation.x = Math.PI / 2 - 0.03; return g; }
export function makeTank(c = '#6c6e66') { const g = new THREE.Group(); const m = sm(c, 0.7);
  at(mesh(rbox(0.065, 0.02, 0.04, 0.004), m), 0, 0.01, 0, g); at(mesh(rbox(0.032, 0.016, 0.028, 0.004), m), -0.004, 0.027, 0, g); const gun = at(mesh(cyl(0.003, 0.003, 0.04, 5), m), 0.03, 0.028, 0, g); gun.rotation.z = Math.PI / 2;
  for (const s of [-1, 1]) at(mesh(box(0.068, 0.012, 0.008), sm(shade(c, -0.12), 0.8)), 0, 0.006, 0.021 * s, g); return g; }
export function makeBoat(c = '#5f6366') { const g = new THREE.Group(); const m = sm(c, 0.6); const s = new THREE.Shape(); s.moveTo(-0.04, -0.012); s.lineTo(0.03, -0.012); s.lineTo(0.05, 0); s.lineTo(0.03, 0.012); s.lineTo(-0.04, 0.012); s.closePath();
  const hull = new THREE.ExtrudeGeometry(s, { depth: 0.014, bevelEnabled: false }); hull.rotateX(Math.PI / 2); hull.translate(0, 0.014, 0); at(mesh(hull, m), 0, 0, 0, g); at(mesh(box(0.018, 0.012, 0.012), m), -0.005, 0.02, 0, g); return g; }
export function makeFlag(c = '#c0392b') { const g = new THREE.Group(); at(mesh(cyl(0.002, 0.002, 0.09, 5), sm('#2a2a2a', 0.5)), 0, 0.045, 0, g); at(mesh(box(0.035, 0.022, 0.002), sm(c, 0.7)), 0.018, 0.078, 0, g); return g; }
function makeLamp(parent, x, y, z, glowC = '#ffe2a8') { const g = at(new THREE.Group(), x, y, z, parent); const brass = sm('#b8954a', 0.35, { metal: 0.6 });
  at(mesh(cyl(0.07, 0.08, 0.02, 14), brass), 0, 0.01, 0, g); at(mesh(cyl(0.008, 0.008, 0.3, 8), brass), 0, 0.17, 0, g);
  const shadeG = at(mesh(new THREE.CylinderGeometry(0.06, 0.06, 0.26, 14, 1, true, 0, Math.PI), dbl(sm('#2f6a4a', 0.3))), 0, 0.33, 0.02, g); shadeG.rotation.set(Math.PI / 2, 0, Math.PI / 2); shadeG.rotation.set(0, 0, Math.PI / 2); shadeG.rotation.x = 0;
  const sh = at(mesh(new THREE.CylinderGeometry(0.065, 0.065, 0.26, 14, 1, true, Math.PI, Math.PI), dbl(sm('#2f6a4a', 0.3))), 0, 0.33, 0.0, g); sh.rotation.z = Math.PI / 2; shadeG.visible = false;
  const bulb = at(mesh(cyl(0.02, 0.02, 0.2, 8), glow(glowC, 2.2), { cast: false }), 0, 0.3, 0, g); bulb.rotation.z = Math.PI / 2; bulb.userData.noAO = true;
  return g; }
const dbl = m => { m.side = THREE.DoubleSide; return m; };
function sandbags(parent, x0, z0, nx, rows, dir = 'x') { const m = sm('#b3a074', 0.95); const r = rng(Math.round(x0 * 7 + z0)); for (let y = 0; y < rows; y++) for (let i = 0; i < nx; i++) { const o = (y % 2) * 0.3; const b = at(mesh(rbox(0.58, 0.2, 0.32, 0.08), m), 0, 0.1 + y * 0.19, 0, parent); if (dir === 'x') b.position.set(x0 + i * 0.6 + o, 0.1 + y * 0.19, z0); else { b.position.set(x0, 0.1 + y * 0.19, z0 + i * 0.6 + o); b.rotation.y = Math.PI / 2; } b.rotation.y += (r() - 0.5) * 0.08; b.scale.y = 0.9 + r() * 0.2; } }
function pine(parent, x, z, s = 1, y = 0) { const g = at(new THREE.Group(), x, y, z, parent); at(mesh(cyl(0.12 * s, 0.18 * s, 5 * s, 6), sm('#6a4a30')), 0, 2.5 * s, 0, g); const c = at(mesh(new THREE.IcosahedronGeometry(2.4 * s, 0), mat('#3f5a32', { rough: 0.9 })), 0, 5.6 * s, 0, g); c.scale.set(1.3, 0.55, 1.2); return g; }
function cypress(parent, x, z, h = 7) { const g = at(new THREE.Group(), x, 0, z, parent); at(mesh(cyl(0.1, 0.14, 1, 6), sm('#5a4030')), 0, 0.5, 0, g); const c = at(mesh(new THREE.ConeGeometry(0.75, h, 7, 2), mat('#2f4a2e', { rough: 0.9 })), 0, 0.7 + h / 2, 0, g); return g; }

export function makeSub() { // an S-class submarine, ~66 m; origin at the waterline amidships, bow towards +x
  const g = new THREE.Group(); const m = sm('#3a3e42', 0.55), dk = sm('#2a2d30', 0.6);
  const hull = at(mesh(new THREE.CylinderGeometry(2.4, 2.4, 52, 12, 1), m), 0, -0.8, 0, g); hull.rotation.z = Math.PI / 2; hull.scale.set(1, 1, 0.78);
  for (const s of [-1, 1]) { const c = at(mesh(new THREE.ConeGeometry(2.4, 8, 12), m), s * 30, -0.8, 0, g); c.rotation.z = -s * Math.PI / 2; c.scale.set(1, 1, 0.78); }
  at(mesh(rbox(46, 0.5, 2.2, 0.2), dk), 0, 1.45, 0, g); // casing / deck
  const tower = at(mesh(rbox(6.5, 3.2, 2.0, 0.5), m), 2, 3.1, 0, g); at(mesh(rbox(7.2, 0.25, 2.3, 0.1), dk), 2, 4.7, 0, g);
  at(mesh(cyl(0.12, 0.12, 4, 6), dk), 3, 6.5, 0, g); at(mesh(cyl(0.1, 0.1, 3, 6), dk), 1.2, 6, 0, g);
  const gun = at(mesh(cyl(0.18, 0.2, 3, 8), dk), 8, 2.3, 0, g); gun.rotation.z = Math.PI / 2 - 0.15;
  return g; }
export function makeFishBoat() { // a small Andalusian sardine boat, ~7 m; origin at the waterline, bow towards +x
  const g = new THREE.Group(); const s = new THREE.Shape(); s.moveTo(-3.2, 0.9); s.lineTo(-3.0, -0.3); s.quadraticCurveTo(0, -0.7, 2.6, -0.2); s.lineTo(3.6, 1.2); s.lineTo(-3.2, 0.9);
  const hg = new THREE.ExtrudeGeometry(s, { depth: 2.2, bevelEnabled: true, bevelSize: 0.1, bevelThickness: 0.1, bevelSegments: 1 }); hg.translate(0, 0, -1.1);
  const pos = hg.attributes.position; for (let i = 0; i < pos.count; i++) { const x = pos.getX(i), y = pos.getY(i), z = pos.getZ(i); const taper = x > 1 ? 1 - (x - 1) / 2.8 * 0.85 : 1; const bot = y < 0.2 ? 0.6 + (y + 0.7) * 0.4 : 1; pos.setZ(i, z * taper * bot); } hg.computeVertexNormals();
  at(mesh(hg, sm('#f1ede4', 0.6)), 0, 0, 0, g);
  const stripe = at(mesh(box(5.6, 0.18, 2.26), sm('#2f5d8a', 0.6)), -0.2, 0.78, 0, g); stripe.scale.z = 1.0;
  at(mesh(box(6.0, 0.1, 1.9), sm('#8a6a48', 0.8)), -0.1, 0.5, 0, g); // deck boards
  const mast = at(mesh(cyl(0.06, 0.08, 4.2, 6), sm('#7a5a3a')), 0.8, 2.6, 0, g);
  at(mesh(rbox(1.0, 0.9, 1.2, 0.08), sm('#e9e4d8', 0.7)), -1.9, 0.95, 0, g); // small cabin at the stern
  at(mesh(box(1.1, 0.06, 1.3), sm('#a8382c', 0.7)), -1.9, 1.42, 0, g);
  // net heap
  const net = at(mesh(new THREE.IcosahedronGeometry(0.5, 0), sm('#6a5a4a', 0.95)), 1.6, 0.7, 0.3, g); net.scale.set(1.2, 0.4, 0.9);
  g.userData.deck = 0.55; return g; }
export function makeLCA() { // assault landing craft, ~12 m; origin at the waterline, bow (ramp) towards -z
  const g = new THREE.Group(); const m = sm('#6c7462', 0.65), dk = sm('#4e5447', 0.7);
  at(mesh(box(3.1, 0.15, 11), dk), 0, -0.45, 0, g); // bottom
  for (const s of [-1, 1]) at(mesh(box(0.18, 1.75, 11), m), s * 1.55, 0.35, 0, g); // sides
  at(mesh(box(3.1, 1.75, 0.18), m), 0, 0.35, 5.5, g); // stern
  at(mesh(box(2.9, 0.06, 10.6), sm('#6a6458', 0.85)), 0, 0.27, 0.1, g); // deck inside
  for (const s of [-1, 1]) at(mesh(box(0.45, 0.35, 10.8), m), s * 1.36, 1.25, 0.1, g); // gunwale armour
  at(mesh(rbox(1.3, 0.9, 1.0, 0.1), m), 0.6, 1.6, 4.5, g); // coxswain shelter
  const ramp = at(new THREE.Group(), 0, -0.38, -5.5, g); // hinged along the bottom front edge
  at(mesh(box(2.9, 0.12, 2.05), m), 0, 0, -1.02, ramp); for (let k = 0; k < 6; k++) at(mesh(box(2.7, 0.05, 0.06), dk), 0, 0.08, -0.2 - k * 0.32, ramp);
  g.userData.ramp = ramp; return g; }
export function makeBus() { // 1940s London double-decker, ~8 m; origin at the ground, front towards +z
  const g = new THREE.Group(); const red = sm('#a81f1c', 0.5), cream = sm('#e9dfc4', 0.6), glass = sm('#20262c', 0.2), blk = sm('#1a1a1a', 0.8);
  at(mesh(rbox(2.4, 1.9, 8.0, 0.25), red), 0, 1.45, 0, g); at(mesh(rbox(2.38, 1.6, 7.6, 0.35), red), 0, 3.35, -0.15, g); at(mesh(box(2.44, 0.22, 7.9), cream), 0, 2.45, 0, g);
  for (const y of [1.75, 3.45]) for (const s of [-1, 1]) at(mesh(box(0.02, 0.75, y < 2 ? 6.4 : 6.8), glass, { cast: false }), s * 1.205, y, -0.3, g);
  at(mesh(box(2.0, 0.8, 0.02), glass, { cast: false }), 0, 3.45, 3.68, g); at(mesh(box(1.1, 0.7, 0.02), glass, { cast: false }), 0.55, 1.85, 4.01, g);
  at(mesh(box(1.8, 0.28, 0.03), sm('#111', 0.4)), 0, 4.0, 3.67, g); // destination blind
  for (const [x, z] of [[-1.05, 2.6], [1.05, 2.6], [-1.05, -2.4], [1.05, -2.4]]) { const w = at(mesh(cyl(0.5, 0.5, 0.3, 14), blk), x, 0.5, z, g); w.rotation.z = Math.PI / 2; }
  for (const s of [-1, 1]) at(mesh(cyl(0.11, 0.11, 0.06, 10), glow('#ffe8b0', 0.6), { cast: false }), s * 0.85, 0.9, 4.02, g).rotation.x = Math.PI / 2;
  return g; }
function makeTaxi() { const g = new THREE.Group(); const b = sm('#141414', 0.35);
  at(mesh(rbox(1.7, 0.75, 4.2, 0.2), b), 0, 0.75, 0, g); at(mesh(rbox(1.55, 0.7, 2.0, 0.2), b), 0, 1.45, -0.4, g); for (const s of [-1, 1]) at(mesh(box(0.02, 0.45, 1.7), sm('#2a3036', 0.2), { cast: false }), s * 0.78, 1.5, -0.4, g);
  for (const [x, z] of [[-0.8, 1.3], [0.8, 1.3], [-0.8, -1.4], [0.8, -1.4]]) { const w = at(mesh(cyl(0.36, 0.36, 0.22, 12), sm('#101010', 0.8)), x, 0.36, z, g); w.rotation.z = Math.PI / 2; }
  for (const s of [-1, 1]) { const l = at(mesh(cyl(0.12, 0.12, 0.1, 10), sm('#d8d8d0', 0.3, { metal: 0.5 })), s * 0.6, 1.05, 2.1, g); l.rotation.x = Math.PI / 2; }
  return g; }
function balloon(parent, x, y, z, s = 1) { const g = at(new THREE.Group(), x, y, z, parent); const m = sm('#b9bcbe', 0.5);
  const b = at(mesh(new THREE.SphereGeometry(4 * s, 16, 10), m), 0, 0, 0, g); b.scale.set(2.2, 1, 1);
  for (const [ry, rz] of [[0, 1], [Math.PI / 2, 1], [Math.PI, 0]]) { const f = at(mesh(box(2.6 * s, 0.15 * s, 2.4 * s), m), -8 * s, 0, 0, g); f.rotation.x = ry; }
  const line = at(mesh(cyl(0.05, 0.05, y, 4), sm('#555', 0.8), { cast: false }), 0, -y / 2, 0, g); return g; }
function lampPost(parent, x, z) { const g = at(new THREE.Group(), x, 0, z, parent); const b = sm('#1e1f1e', 0.6);
  at(mesh(cyl(0.09, 0.13, 4.6, 8), b), 0, 2.3, 0, g); at(mesh(cyl(0.135, 0.135, 0.5, 8), sm('#f0ece0', 0.6)), 0, 0.75, 0, g); // white band for the blackout
  at(mesh(cyl(0.18, 0.12, 0.45, 6), b), 0, 4.75, 0, g); at(mesh(cyl(0.22, 0.22, 0.05, 6), b), 0, 5.0, 0, g); return g; }

// ---------------- world ----------------
export function buildWorld(scene, med) {
  MED = med; makeTextures();
  const W = { G: {} };
  const grp = name => { const g = new THREE.Group(); scene.add(g); W.G[name] = g; return g; };

  // ================= OFFICE =================
  { const G = grp('office'), o = OFF;
    at(mesh(box(7.4, 0.1, 6.6), texMat(TEX.parquet, 0.7)), 0, -0.05, 0, G);
    at(mesh(box(7.4, 0.1, 6.6), sm('#e9e2d0', 0.95), { cast: false }), 0, 3.45, 0, G);
    const plaster = texMat(TEX.plaster, 0.95), dado = texMat(TEX.green, 0.8), rail = sm('#5a3e28', 0.6);
    // back wall with a door opening at x = -2.55
    at(mesh(box(5.6, 3.4, 0.12), plaster), 0.9, 1.7, -3.26, G); at(mesh(box(0.84, 3.4, 0.12), plaster), -3.28, 1.7, -3.26, G); at(mesh(box(1.0, 1.2, 0.12), plaster), -2.55, 2.8, -3.26, G);
    at(mesh(box(5.6, 1.1, 0.03), dado), 0.9, 0.55, -3.19, G); at(mesh(box(0.84, 1.1, 0.03), dado), -3.28, 0.55, -3.19, G);
    at(mesh(box(5.6, 0.06, 0.05), rail), 0.9, 1.12, -3.18, G); at(mesh(box(0.84, 0.06, 0.05), rail), -3.28, 1.12, -3.18, G);
    // the door: dark wood, a frosted glass panel lit from the corridor
    const door = at(new THREE.Group(), -2.55, 0, -3.27, G); at(mesh(box(1.0, 2.2, 0.06), sm('#4a3020', 0.6)), 0, 1.1, 0, door); const fg = at(mesh(box(0.56, 0.7, 0.07), mat('#e8dcc0', { emissive: '#f4e4c0', ei: 0.55, flat: false }), { cast: false }), 0, 1.6, 0, door); fg.userData.noAO = true;
    at(mesh(cyl(0.025, 0.025, 0.04, 8), sm('#b8954a', 0.3, { metal: 0.7 })), 0.38, 1.05, 0.05, door).rotation.x = Math.PI / 2;
    for (const s of [-1, 1]) at(mesh(box(0.08, 2.28, 0.1), sm('#3e2818', 0.6)), -2.55 + s * 0.54, 1.14, -3.2, G); at(mesh(box(1.16, 0.08, 0.1), sm('#3e2818', 0.6)), -2.55, 2.24, -3.2, G);
    // left wall
    at(mesh(box(0.12, 3.4, 6.6), plaster), -3.76, 1.7, 0, G); at(mesh(box(0.03, 1.1, 6.6), dado), -3.69, 0.55, 0, G); at(mesh(box(0.05, 0.06, 6.6), rail), -3.68, 1.12, 0, G);
    // right wall with a taped window (z -1.7 .. -0.3, y 0.95 .. 2.65)
    at(mesh(box(0.12, 3.4, 1.5), plaster), 3.76, 1.7, -2.45, G); at(mesh(box(0.12, 3.4, 3.6), plaster), 3.76, 1.7, 1.5, G);
    at(mesh(box(0.12, 0.95, 1.4), plaster), 3.76, 0.475, -1.0, G); at(mesh(box(0.12, 0.75, 1.4), plaster), 3.76, 3.025, -1.0, G);
    at(mesh(box(0.03, 0.95, 6.6), dado), 3.69, 0.475, 0, G);
    const win = at(new THREE.Group(), 3.74, 1.8, -1.0, G); const wf = sm('#efe9dc', 0.6);
    for (const s of [-1, 1]) { at(mesh(box(0.1, 1.76, 0.08), wf), 0, 0, s * 0.7, win); at(mesh(box(0.1, 0.08, 1.48), wf), 0, s * 0.86, 0, win); }
    at(mesh(box(0.06, 1.7, 0.05), wf), 0, 0, 0, win); at(mesh(box(0.06, 0.05, 1.4), wf), 0, 0, 0, win); at(mesh(box(0.25, 0.05, 1.6), wf), -0.08, -0.9, 0, win);
    const tape = sm('#e8dcb8', 0.9); for (const zc of [-0.35, 0.35]) for (const yc of [-0.43, 0.43]) for (const s of [-1, 1]) { const t = at(mesh(box(0.012, 0.92, 0.035), tape, { cast: false }), -0.01, yc, zc, win); t.rotation.x = s * Math.atan2(0.66, 0.82); }
    const glass = at(mesh(box(0.01, 1.7, 1.4), new THREE.MeshStandardMaterial({ color: '#c9d4dc', roughness: 0.1, transparent: true, opacity: 0.18 }), { cast: false, receive: false }), 0.02, 0, 0, win); glass.userData.noAO = true;
    const curtain = sm('#2a2626', 0.95); for (const s of [-1, 1]) { const c = at(mesh(box(0.08, 2.2, 0.35), curtain), -0.14, 0.1, s * 0.92, win); }
    const out = at(mesh(new THREE.PlaneGeometry(14, 8), new THREE.MeshBasicMaterial({ map: canvasTex(512, 300, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#c8d0d6'); gr.addColorStop(1, '#dfe1dc'); g.fillStyle = gr; g.fillRect(0, 0, w, h); g.fillStyle = '#9ea4a6'; for (let x = 0; x < w; x += 46) { const hh = 90 + ((x * 37) % 70); g.fillRect(x, h - hh, 44, hh); } g.fillStyle = '#8c9294'; g.fillRect(0, h - 70, w, 70); }), fog: false })), 8, 1.6, -1.0, G); out.rotation.y = -Math.PI / 2; out.userData.noAO = true;
    // the wall map, framed
    at(mesh(box(2.7, 1.45, 0.04), sm('#4a3426', 0.6)), 0.9, 2.05, -3.18, G); const wm = at(mesh(new THREE.PlaneGeometry(2.6, 1.35), texMat(TEX.wallMap, 0.9)), 0.9, 2.05, -3.155, G);
    for (const [lo, la, c] of [[14.2, 37.4, '#c0392b'], [22.2, 37.6, '#1f3a6a'], [9.0, 40.1, '#1f3a6a']]) { const px = 0.9 + ((lo + 10) / 40 - 0.5) * 2.6, py = 2.05 + ((la - 30) / 16.6 - 0.5) * 1.35; at(mesh(new THREE.SphereGeometry(0.018, 8, 6), sm(c, 0.4)), px, py, -3.13, G); }
    // clock
    const ck = at(mesh(cyl(0.22, 0.22, 0.05, 24), [sm('#3a2a1c', 0.5), texMat(TEX.clock, 0.6), sm('#3a2a1c', 0.5)]), 2.85, 2.6, -3.18, G); ck.rotation.x = Math.PI / 2;
    // filing cabinets on the left wall
    const fc = sm('#59614f', 0.5, { metal: 0.3 }); W.cabinets = [];
    for (const [k, z] of [[0, -2.55], [1, -1.92], [2, -1.29]]) { const c = at(new THREE.Group(), -3.35, 0, z, G); c.rotation.y = Math.PI / 2; at(mesh(rbox(0.52, 1.36, 0.62, 0.02), fc), 0, 0.68, 0, c);
      for (let d = 0; d < 4; d++) { at(mesh(box(0.46, 0.29, 0.02), sm(shade('#59614f', 0.03), 0.5, { metal: 0.3 })), 0, 0.2 + d * 0.32, 0.31, c); at(mesh(box(0.12, 0.02, 0.03), sm('#c0b08a', 0.3, { metal: 0.7 })), 0, 0.27 + d * 0.32, 0.33, c); at(mesh(box(0.08, 0.04, 0.005), sm('#efe6cf', 0.8)), 0, 0.31 + d * 0.32, 0.325, c); } W.cabinets.push(c); }
    // coat stand with a naval cap and a trench coat
    const cs = at(new THREE.Group(), -3.05, 0, 1.4, G); const wd = sm('#4a3020', 0.6);
    at(mesh(cyl(0.035, 0.04, 1.85, 8), wd), 0, 0.93, 0, cs); for (let k = 0; k < 4; k++) { const f = at(mesh(box(0.5, 0.04, 0.06), wd), 0, 0.03, 0, cs); f.rotation.y = k * Math.PI / 4; }
    for (let k = 0; k < 4; k++) { const h = at(mesh(cyl(0.012, 0.012, 0.16, 6), wd), Math.cos(k * 1.57) * 0.08, 1.74, Math.sin(k * 1.57) * 0.08, cs); h.rotation.set(Math.sin(k * 1.57) * 0.8, 0, -Math.cos(k * 1.57) * 0.8); }
    const coat = at(mesh(rbox(0.46, 1.05, 0.22, 0.06), sm('#8a7656', 0.9)), 0.05, 1.18, 0.12, cs); coat.rotation.x = 0.04;
    const cap = at(new THREE.Group(), 0, 1.9, -0.02, cs); at(mesh(cyl(0.16, 0.14, 0.05, 16), sm('#1d2433', 0.8)), 0, 0.05, 0, cap); at(mesh(cyl(0.135, 0.135, 0.06, 16), sm('#111', 0.8)), 0, 0.0, 0, cap); at(mesh(box(0.04, 0.035, 0.01), sm('#c9a640', 0.3, { metal: 0.6 })), 0, 0.02, 0.137, cap);
    // the desk (front faces +z), top surface at DESK_Y
    const dk = sm('#4e3220', 0.55), dk2 = sm('#3f2818', 0.6);
    at(mesh(rbox(2.0, 0.05, 1.0, 0.012), dk), 0, DESK_Y - 0.025, -0.6, G);
    at(mesh(box(1.62, 0.006, 0.72), sm('#2f4a38', 0.75)), 0, DESK_Y + 0.001, -0.62, G);
    for (const s of [-1, 1]) { at(mesh(box(0.5, DESK_Y - 0.05, 0.92), dk2), s * 0.72, (DESK_Y - 0.05) / 2, -0.62, G); for (let d = 0; d < 3; d++) { at(mesh(box(0.44, 0.2, 0.02), dk), s * 0.72, 0.15 + d * 0.23, -0.15, G); at(mesh(box(0.1, 0.02, 0.03), sm('#b8954a', 0.3, { metal: 0.7 })), s * 0.72, 0.2 + d * 0.23, -0.13, G); } }
    at(mesh(box(0.94, 0.5, 0.03), dk2), 0, 0.45, -0.18, G);
    // desk chair (behind) and a visitor's chair
    const chair = (x, z, yaw) => { const c = at(new THREE.Group(), x, 0, z, G); c.rotation.y = yaw; at(mesh(rbox(0.5, 0.06, 0.48, 0.02), sm('#5a3a24', 0.6)), 0, 0.47, 0, c); at(mesh(rbox(0.5, 0.55, 0.05, 0.02), sm('#5a3a24', 0.6)), 0, 0.78, -0.22, c);
      for (const [a, b] of [[-0.21, -0.2], [0.21, -0.2], [-0.21, 0.2], [0.21, 0.2]]) at(mesh(box(0.045, 0.45, 0.045), dk2), a, 0.225, b, c); return c; };
    W.deskChair = chair(0, -1.55, 0); chair(-1.75, 0.35, 2.4);
    // on the desk: lamp, telephone, typewriter, trays, blotter, pen
    makeLamp(G, -0.72, DESK_Y, -0.9); W.lampPos = V(-0.72, DESK_Y + 0.3, -0.9);
    const ph = at(new THREE.Group(), 0.75, DESK_Y, -0.92, G); const bk = sm('#141414', 0.3); at(mesh(rbox(0.2, 0.08, 0.22, 0.03), bk), 0, 0.04, 0, ph); const hs = at(mesh(rbox(0.24, 0.04, 0.05, 0.02), bk), 0, 0.11, 0, ph); at(mesh(cyl(0.05, 0.05, 0.012, 14), sm('#d8d2c0', 0.5)), 0, 0.085, 0.07, ph).rotation.x = 0.3;
    const tw = at(new THREE.Group(), -0.62, DESK_Y, -0.38, G); tw.rotation.y = 0.18; at(mesh(rbox(0.34, 0.1, 0.3, 0.03), bk), 0, 0.05, 0, tw); at(mesh(rbox(0.3, 0.06, 0.12, 0.02), bk), 0, 0.12, -0.12, tw); const pl = at(mesh(cyl(0.025, 0.025, 0.4, 10), sm('#222', 0.4)), 0, 0.15, -0.14, tw); pl.rotation.z = Math.PI / 2;
    for (let k = 0; k < 4; k++) for (let c = 0; c < 9; c++) at(mesh(cyl(0.008, 0.008, 0.006, 8), sm('#d8d0b8', 0.5), { cast: false }), -0.13 + c * 0.032 + (k % 2) * 0.016, 0.105 - k * 0.012, 0.04 + k * 0.03, tw);
    at(mesh(box(0.22, 0.0015, 0.14), sm('#f2ecdc', 0.9), { cast: false }), 0, 0.17, -0.2, tw).rotation.x = -0.5;
    
    at(mesh(box(0.42, 0.01, 0.3), sm('#7a2a2a', 0.85)), 0.32, DESK_Y + 0.005, -0.92, G);
    // props that move or are posed by shot
    W.folder = at(new THREE.Group(), 0.05, DESK_Y + 0.004, -0.55, G); { const back = at(mesh(box(0.25, 0.004, 0.33), sm('#c9aa72', 0.85)), 0, 0, 0, W.folder); const pages = at(mesh(box(0.23, 0.012, 0.31), sm('#f2ecdc', 0.9)), 0, 0.008, 0, W.folder);
      const cov = at(new THREE.Group(), -0.125, 0.016, 0, W.folder); at(mesh(box(0.25, 0.004, 0.33), [sm('#c9aa72'), sm('#c9aa72'), texMat(TEX.folder, 0.85), sm('#c9aa72'), sm('#c9aa72'), sm('#c9aa72')]), 0.125, 0, 0, cov); W.folderCover = cov;
      const pg = at(makePaper(TEX.letter, 0.21, 0.29), 0, 0.0152, 0, W.folder); }
    W.briefcase = makeBriefcase(); G.add(W.briefcase); W.chain = makeChain(0.7); W.briefcase.add(W.chain); W.chain.position.set(0.05, 0.05, 0.2); W.chain.rotation.set(0.25, 0.6, 0);
    W.idcard = at(makePaper(TEX.idcard, 0.115, 0.08), 0, 0, 0, G); W.ink = at(mesh(new THREE.PlaneGeometry(0.06, 0.06), new THREE.MeshBasicMaterial({ map: TEX.inkstamp, transparent: true, depthWrite: false, fog: false })), 0, 0.0012, 0, W.idcard); W.ink.rotation.x = -Math.PI / 2; W.ink.userData.noAO = true;
    W.photo = at(makePaper(TEX.photo, 0.07, 0.095), 0, 0, 0, G); W.loveLetter = at(makePaper(TEX.loveLetter, 0.15, 0.2), 0, 0, 0, G); W.bankLetter = at(makePaper(TEX.bank, 0.15, 0.2), 0, 0, 0, G); W.receipt = at(makePaper(TEX.receipt, 0.08, 0.12), 0, 0, 0, G);
    W.env1 = makeEnvelope(); G.add(W.env1); W.env2 = makeEnvelope(); G.add(W.env2); W.bigEnv = makeEnvelope(true); G.add(W.bigEnv);
    W.wallet = at(new THREE.Group(), 0, 0, 0, G); at(mesh(rbox(0.1, 0.012, 0.085, 0.004), sm('#4a2c1c', 0.6)), 0, 0.006, 0, W.wallet);
    W.stamp = makeStamp(); G.add(W.stamp); W.inkpad = at(new THREE.Group(), 0, 0, 0, G); at(mesh(rbox(0.1, 0.018, 0.07, 0.004), sm('#2a2a2e', 0.4, { metal: 0.4 })), 0, 0.009, 0, W.inkpad); at(mesh(box(0.084, 0.004, 0.054), sm('#5a1a20', 0.9)), 0, 0.018, 0, W.inkpad);
    // props are sized up to suit the blocky hands
    for (const o of [W.idcard, W.photo, W.loveLetter, W.bankLetter, W.receipt, W.env1, W.env2, W.wallet, W.inkpad]) o.scale.set(1.6, 1, 1.6);
    W.stamp.scale.setScalar(1.55); W.briefcase.scale.setScalar(1.45); W.bigEnv.scale.set(1.45, 1, 1.45); W.folder.scale.set(1.35, 1, 1.35); W.chain.scale.set(1.4, 1.4, 1);
    W.officeLights = [new THREE.PointLight('#ffd9a0', 0, 5, 1.5), new THREE.PointLight('#ffe8c8', 0, 9, 1.4)]; W.officeLights[0].position.copy(W.lampPos).add(V(0, -0.02, 0.06)); W.officeLights[1].position.set(-0.5, 2.7, -0.7); G.add(...W.officeLights);
    const pend = at(new THREE.Group(), -0.5, 3.4, -0.7, G); at(mesh(cyl(0.006, 0.006, 0.6, 4), sm('#222')), 0, -0.3, 0, pend); at(mesh(new THREE.CylinderGeometry(0.06, 0.26, 0.16, 16, 1, true), dbl(sm('#2a3a30', 0.4)), { cast: false }), 0, -0.66, 0, pend); const pb = at(mesh(new THREE.SphereGeometry(0.05, 10, 8), glow('#fff0d0', 2.5), { cast: false }), 0, -0.72, 0, pend); pb.userData.noAO = true;
  }

  // ================= STREET =================
  { const G = grp('street'), X = STREET.x;
    at(mesh(box(8, 0.1, 900), texMat(TEX.asphalt, 0.9)), X, -0.05, -400, G);
    for (const s of [-1, 1]) { const pv = texMat(TEX.slabs, 0.9); at(mesh(box(4, 0.16, 900), pv), X + s * 6, 0.03, -400, G);
      // kerbs painted in blackout stripes
      const kb = mergeGeometries(Array.from({ length: 300 }, (_, i) => { const b = box(0.2, 0.16, 0.48); b.translate(0, 0, 50 - i - 0.25); return b; }).filter((_, i) => i % 2 === 0));
      at(mesh(kb, sm('#f0ece0', 0.8)), X + s * 4.1, 0.08, 0, G); const kb2 = mergeGeometries(Array.from({ length: 300 }, (_, i) => { const b = box(0.2, 0.16, 0.48); b.translate(0, 0, 50 - i - 0.75); return b; }).filter((_, i) => i % 2 === 0)); at(mesh(kb2, sm('#202020', 0.8)), X + s * 4.1, 0.08, 0, G); }
    // the ministry on the left: Portland stone, taped windows, columns and sandbags at the door
    const stone = texMat(TEX.stone, 0.9); TEX.stone.repeat.set(1, 1);
    at(mesh(box(12, 18, 300), stone), X - 14, 9, -130, G);
    const winM = texMat(TEX.window, 0.5); const wg = [];
    for (let fl = 0; fl < 4; fl++) for (let k = 0; k < 60; k++) { const z = 10 - k * 4.6; if (fl === 0 && z > -14 && z < -2) continue; const b = box(0.06, 2.0, 1.3); b.translate(X - 7.97, 2.4 + fl * 4.1, z); wg.push(b); }
    at(mesh(mergeGeometries(wg), winM, { cast: false }), 0, 0, 0, G);
    const cg = []; for (let k = 0; k < 4; k++) { const c = new THREE.CylinderGeometry(0.42, 0.48, 9, 10); c.translate(X - 7.5, 4.5, -3 - k * 3); cg.push(c); } at(mesh(mergeGeometries(cg), stone), 0, 0, 0, G);
    at(mesh(box(1.6, 1.2, 12.2), stone), X - 7.7, 9.6, -7.5, G); at(mesh(box(0.2, 3.2, 2.2), sm('#2a2420', 0.6)), X - 7.9, 1.6, -7.5, G);
    for (let fl = 0; fl < 4; fl++) at(mesh(box(0.4, 0.3, 300), stone), X - 7.8, 4.25 + fl * 4.1, -130, G);
    sandbags(G, X - 7.2, -9.4, 1, 6, 'z'); sandbags(G, X - 7.2, -4.8, 1, 6, 'z'); sandbags(G, X - 6.9, -10.2, 4, 6, 'z'); sandbags(G, X - 6.9, -6.0, 2, 6, 'z');
    // shops and houses on the right
    const r = rng(9); const bm = texMat(TEX.brick, 0.9); TEX.brick.repeat.set(3, 3);
    for (let k = 0; k < 18; k++) { const z = 14 - k * 11, h = 12 + r() * 6; at(mesh(box(10, h, 10.6), k % 3 === 1 ? stone : bm), X + 13, h / 2, z, G);
      const wins = []; for (let fl = 1; fl < 3; fl++) for (const dz of [-3, 0, 3]) { const b = box(0.06, 1.8, 1.2); b.translate(X + 7.97, 1.5 + fl * 3.7, z + dz); wins.push(b); } at(mesh(mergeGeometries(wins), winM, { cast: false }), 0, 0, 0, G);
      at(mesh(box(0.1, 2.4, 8), sm('#2b3338', 0.2), { cast: false }), X + 7.96, 1.6, z, G); const aw = at(mesh(box(1.4, 0.08, 8.6), sm(['#2f5a3a', '#7a2a2a', '#2a3a5a', '#6a5a2a'][k % 4], 0.8)), X + 7.4, 3.2, z, G); aw.rotation.z = -0.35;
      at(mesh(box(0.06, 0.5, 6), sm('#1c1c1c', 0.5)), X + 7.96, 3.7, z, G); }
    for (let k = 0; k < 10; k++) { lampPost(G, X - 3.6, 6 - k * 18); lampPost(G, X + 3.6, -3 - k * 18); }
    W.lampPostBun = V(X + 3.6, 0, -21);
    // pillar box
    const pb = at(new THREE.Group(), X + 4.7, 0, -6, G); at(mesh(cyl(0.3, 0.3, 1.4, 14), sm('#b0221c', 0.45)), 0, 0.7, 0, pb); at(mesh(new THREE.SphereGeometry(0.32, 14, 6, 0, Math.PI * 2, 0, Math.PI / 2), sm('#b0221c', 0.45)), 0, 1.4, 0, pb); at(mesh(box(0.22, 0.05, 0.05), sm('#111')), 0, 1.15, 0.29, pb);
    // the clock tower, far down the street
    const tw = at(new THREE.Group(), X - 1, 0, -560, G); const tm = sm('#c8b88e', 0.9);
    at(mesh(box(12, 60, 12), tm), 0, 30, 0, tw); at(mesh(box(13, 14, 13), tm), 0, 67, 0, tw); for (const [rx, rz] of [[0, 6.6], [6.6, 0]]) { const f = at(mesh(cyl(4.4, 4.4, 0.3, 20), sm('#efe8d6', 0.6)), rx, 67, rz, tw); f.rotation.set(rz ? Math.PI / 2 : 0, 0, rx ? Math.PI / 2 : 0); }
    at(mesh(box(11, 10, 11), tm), 0, 79, 0, tw); const sp = at(mesh(new THREE.ConeGeometry(7.5, 20, 4), sm('#5a5a50', 0.7)), 0, 94, 0, tw); sp.rotation.y = Math.PI / 4;
    for (let k = 0; k < 3; k++) at(mesh(box(30, 22, 10), tm), -24 + k * 0, 11, -10 - k * 20, tw);
    // barrage balloons
    W.balloons = [balloon(G, X - 30, 120, -260, 1.6), balloon(G, X + 60, 150, -420, 2), balloon(G, X + 10, 95, -150, 1.3), balloon(G, X - 90, 140, -380, 1.8)];
    W.bus = makeBus(); G.add(W.bus); const taxi = makeTaxi(); taxi.position.set(X + 2.9, 0, -36); G.add(taxi); const taxi2 = makeTaxi(); taxi2.position.set(X - 2.2, 0, -48); taxi2.rotation.y = Math.PI; G.add(taxi2);
    W.newspaper = at(new THREE.Group(), 0, 0, 0, G); { const p = at(mesh(box(0.5, 0.36, 0.006), [sm('#e6e0cf'), sm('#e6e0cf'), sm('#e6e0cf'), sm('#e6e0cf'), texMat(TEX.newspaper, 0.9), texMat(TEX.newspaper, 0.9)]), 0, 0, 0, W.newspaper); }
  }

  // ================= MAP ROOM =================
  { const G = grp('maproom'), X = MAPR.x, Z = MAPR.z;
    at(mesh(box(12, 0.1, 10), texMat(TEX.parquet, 0.7)), X, -0.05, Z, G);
    const pan = texMat(TEX.panel, 0.7); for (const [x, z, w, d] of [[0, -4.5, 12, 0.2], [-6, 0, 0.2, 10], [6, 0, 0.2, 10]]) at(mesh(box(w, 4.2, d), pan), X + x, 2.1, Z + z, G);
    at(mesh(box(12, 0.1, 10), sm('#2a2420', 0.9), { cast: false }), X, 4.2, Z, G);
    // the table: a heavy frame and legs around the relief
    const wd = sm('#4a3020', 0.55); const w = 3.16, d = 1.66;
    at(mesh(box(w + 0.02, 0.06, d + 0.02), sm('#7d9fae', 0.9)), X, TABLE_Y - 0.03, Z, G);
    for (const s of [-1, 1]) { at(mesh(rbox(w + 0.32, 0.12, 0.14, 0.02), wd), X, TABLE_Y - 0.03, Z + s * (d / 2 + 0.07), G); at(mesh(rbox(0.14, 0.12, d + 0.04, 0.02), wd), X + s * (w / 2 + 0.07), TABLE_Y - 0.03, Z, G); }
    for (const [a, b] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) at(mesh(box(0.12, TABLE_Y - 0.09, 0.12), wd), X + a * (w / 2), (TABLE_Y - 0.09) / 2, Z + b * (d / 2), G);
    at(mesh(box(w - 0.1, 0.5, d - 0.1), sm('#3a2618', 0.7)), X, 0.45, Z, G);
    W.relief = buildMap(G);
    // pendant lamps over the table
    W.mapLamps = []; for (const dx of [-1.0, 0, 1.0]) { const p = at(new THREE.Group(), X + dx, 4.15, Z, G); at(mesh(cyl(0.006, 0.006, 1.6, 4), sm('#222'), { cast: false }), 0, -0.8, 0, p); at(mesh(new THREE.CylinderGeometry(0.08, 0.32, 0.2, 16, 1, true), dbl(sm('#25402e', 0.4)), { cast: false }), 0, -1.68, 0, p); const b = at(mesh(new THREE.SphereGeometry(0.055, 10, 8), glow('#fff0d0', 2.5), { cast: false }), 0, -1.74, 0, p); b.userData.noAO = true; W.mapLamps.push(b); }
    W.mapLights = [-1.0, 0, 1.0].map(dx => { const l = new THREE.PointLight('#ffe2b0', 0, 6, 1.3); l.position.set(X + dx, 2.3, Z); G.add(l); return l; });
    // wall charts in the dark
    for (const [x, ww] of [[-3.4, 2.2], [3.4, 2.2]]) { at(mesh(box(ww + 0.1, 1.5, 0.04), sm('#2a1c12', 0.6)), X + x, 2.2, Z - 4.37, G); at(mesh(new THREE.PlaneGeometry(ww, 1.4), texMat(TEX.wallMap, 0.9)), X + x, 2.2, Z - 4.345, G); }
    W.pieces = { tanks: Array.from({ length: 7 }, () => { const t = makeTank(); G.add(t); return t; }), boats: Array.from({ length: 4 }, () => { const b = makeBoat(); G.add(b); return b; }), flags: Array.from({ length: 4 }, (_, i) => { const f = makeFlag(i < 2 ? '#c0392b' : '#1f3a6a'); G.add(f); return f; }) };
    W.rakes = [makeRake(), makeRake(), makeRake()]; W.rakes.forEach(r => G.add(r));
  }

  // ================= MADRID =================
  { const G = grp('madrid'), X = MAD.x;
    at(mesh(box(6, 0.1, 6), texMat(TEX.tiles, 0.6)), X, -0.05, 0, G);
    const oc = texMat(TEX.ochre, 0.95); at(mesh(box(6, 3.6, 0.15), oc), X, 1.8, -2.6, G); at(mesh(box(0.15, 3.6, 6), oc), X - 2.6, 1.8, 0, G);
    at(mesh(box(6, 0.12, 0.06), sm('#4a3020', 0.6)), X, 0.12, -2.5, G);
    // an arched window with an iron grille, night outside
    const wnd = at(new THREE.Group(), X + 0.9, 1.0, -2.52, G); at(mesh(box(1.1, 1.5, 0.04), mat('#1a2a44', { emissive: '#14213a', ei: 0.6 }), { cast: false }), 0, 0.75, 0, wnd); const arch = at(mesh(new THREE.CircleGeometry(0.55, 16, 0, Math.PI), mat('#1a2a44', { emissive: '#14213a', ei: 0.6 })), 0, 1.5, 0.021, wnd);
    const iron = sm('#1a1a1a', 0.5); for (let k = -2; k <= 2; k++) at(mesh(box(0.025, 1.9, 0.025), iron), k * 0.2, 0.95, 0.06, wnd); for (const y of [0.3, 0.9, 1.5]) at(mesh(box(1.1, 0.025, 0.025), iron), 0, y, 0.06, wnd);
    // desk, lamp, papers
    const dk = sm('#3a2416', 0.5); at(mesh(rbox(1.5, 0.05, 0.85, 0.01), dk), X, DESK_Y - 0.025, -0.9, G); for (const s of [-1, 1]) at(mesh(box(0.42, DESK_Y - 0.05, 0.8), sm('#2e1c10', 0.6)), X + s * 0.52, (DESK_Y - 0.05) / 2, -0.9, G);
    const lamp = at(new THREE.Group(), X - 0.5, DESK_Y, -1.12, G); const brass = sm('#a8854a', 0.35, { metal: 0.6 }); at(mesh(cyl(0.08, 0.09, 0.02, 14), brass), 0, 0.01, 0, lamp); const arm = at(mesh(cyl(0.008, 0.008, 0.45, 6), brass), 0.05, 0.22, 0.04, lamp); arm.rotation.z = -0.25;
    at(mesh(new THREE.ConeGeometry(0.12, 0.14, 14, 1, true), dbl(sm('#2a3a2a', 0.4))), 0.13, 0.46, 0.08, lamp).rotation.z = -0.4; const bl = at(mesh(new THREE.SphereGeometry(0.035, 8, 6), glow('#ffe0a0', 2.5), { cast: false }), 0.14, 0.42, 0.08, lamp); bl.userData.noAO = true;
    W.madLamp = new THREE.PointLight('#ffcf8a', 0, 5, 1.4); W.madLamp.position.set(X - 0.35, DESK_Y + 0.35, -1.0); G.add(W.madLamp);
    W.madLetter = at(makePaper(TEX.letter, 0.21, 0.29), X + 0.02, DESK_Y + 0.001, -0.85, G); W.madLetter.rotation.y = 0.06;
    const env = makeEnvelope(true); env.position.set(X + 0.36, DESK_Y + 0.003, -0.72); env.rotation.y = -0.4; G.add(env);
    // copy stand with a camera pointing down
    const cs = at(new THREE.Group(), X + 0.02, DESK_Y, -1.24, G); at(mesh(box(0.06, 0.02, 0.06), sm('#222')), 0, 0.01, 0, cs); at(mesh(cyl(0.012, 0.012, 0.7, 8), sm('#9a9a9a', 0.3, { metal: 0.8 })), 0, 0.36, 0, cs);
    at(mesh(box(0.05, 0.03, 0.24), sm('#222', 0.4)), 0, 0.58, 0.12, cs); const cam = at(new THREE.Group(), 0, 0.58, 0.38, cs); at(mesh(rbox(0.14, 0.07, 0.09, 0.01), sm('#161616', 0.35)), 0, 0, 0, cam); at(mesh(cyl(0.025, 0.028, 0.06, 12), sm('#2a2a2a', 0.3, { metal: 0.5 })), 0, -0.06, 0, cam);
    at(mesh(cyl(0.008, 0.008, 0.02, 8), sm('#c0c0c0', 0.3, { metal: 0.8 })), 0.05, 0.04, 0, cam);
    W.flashBulb = at(mesh(new THREE.SphereGeometry(0.028, 10, 8), mat('#ffffff', { emissive: '#ffffff', ei: 0 }), { cast: false }), 0.1, 0.02, 0, cam); W.flashBulb.userData.noAO = true; at(mesh(new THREE.CylinderGeometry(0.06, 0.02, 0.04, 12, 1, true), dbl(sm('#d0d0d0', 0.2, { metal: 0.9 }))), 0.1, 0.02, 0, cam).rotation.z = Math.PI / 2;
    W.flashLight = new THREE.PointLight('#f4f8ff', 0, 4, 1.2); W.flashLight.position.set(X + 0.12, DESK_Y + 0.6, -0.86); G.add(W.flashLight);
    // bookcase
    const bc = at(new THREE.Group(), X - 2.3, 0, -1.8, G); bc.rotation.y = Math.PI / 2; at(mesh(box(1.2, 2.2, 0.4), sm('#2e1c10', 0.6)), 0, 1.1, 0, bc); const r = rng(3);
    for (let s = 0; s < 4; s++) for (let b = 0; b < 12; b++) at(mesh(box(0.07, 0.3 + r() * 0.08, 0.28), sm(['#5a2a22', '#2a3a4a', '#4a4a2a', '#6a5030'][Math.floor(r() * 4)], 0.8)), -0.5 + b * 0.085, 0.35 + s * 0.5, 0.05, bc);
  }

  // ================= SEA (off Huelva) =================
  { const G = grp('sea'), X = SEA.x;
    // the coast to the north (-z): low dunes, pines, a white town, hills
    const coast = at(new THREE.Group(), X, 0, -330, G);
    at(mesh(box(2400, 3, 60), sm('#d8c49a', 0.95)), 0, -0.6, 0, coast); at(mesh(box(2400, 8, 200), sm('#8a8a5a', 0.95)), 0, 0, -120, coast);
    const r = rng(12); for (let k = 0; k < 90; k++) pine(coast, -600 + r() * 1200, -40 - r() * 60, 1.6 + r(), 2);
    for (let k = 0; k < 40; k++) { const h = 6 + r() * 8; at(mesh(box(10 + r() * 10, h, 10 + r() * 8), sm(['#f2efe6', '#ebe4d4', '#f6f2ea'][k % 3], 0.9)), 160 + r() * 260, h / 2 + 2, -60 - r() * 70, coast); }
    for (let k = 0; k < 6; k++) { const hl = at(mesh(new THREE.IcosahedronGeometry(120 + r() * 80, 1), sm('#7a7650', 0.95)), -800 + k * 320, -30, -420 - r() * 100, coast); hl.scale.set(2.2, 0.4, 1); }
    W.sub = makeSub(); G.add(W.sub); W.fishBoat = makeFishBoat(); G.add(W.fishBoat);
    W.moon = at(mesh(new THREE.SphereGeometry(18, 16, 12), mat('#f4f0e0', { emissive: '#f4f0e0', ei: 1.6 }), { cast: false }), X + 300, 260, -900, G); W.moon.userData.noAO = true; W.moon.material = W.moon.material.clone(); W.moon.material.transparent = true;
    const sp = []; const r2 = rng(77); for (let k = 0; k < 500; k++) { const a = r2() * Math.PI * 2, e = 0.12 + r2() * 1.3; sp.push(X + Math.cos(a) * Math.cos(e) * 2500, Math.sin(e) * 2500, Math.sin(a) * Math.cos(e) * 2500); }
    const sg = new THREE.BufferGeometry(); sg.setAttribute('position', new THREE.Float32BufferAttribute(sp, 3)); W.stars = new THREE.Points(sg, new THREE.PointsMaterial({ color: '#ffffff', size: 2.2, sizeAttenuation: false, transparent: true, fog: false })); W.stars.userData.noAO = true; G.add(W.stars);
  }

  // ================= BEACH (Sicily, 10 July 1943) =================
  { const G = grp('beach'), X = BEACH.x;
    // ground: seabed rising to the beach (shoreline at z = 0), dunes, then hills inland (-z)
    const gg = new THREE.PlaneGeometry(400, 400, 100, 100); gg.rotateX(-Math.PI / 2); const p = gg.attributes.position; const r = rng(21);
    for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i); let y = z > 0 ? -0.12 * z : -0.045 * z; if (z < -14) y = 0.63 + (-14 - z) * 0.02 + Math.max(0, Math.sin(x * 0.07) * 0.6 + Math.sin(x * 0.19 + 1) * 0.3) * Math.min(1, (-14 - z) / 6); y = Math.max(y, -6); p.setY(i, y + (r() - 0.5) * (z < 0 ? 0.08 : 0.02)); }
    gg.computeVertexNormals(); W.beachGround = at(mesh(gg, texMat(TEX.sand, 0.95)), X, 0, 0, G); TEX.sand.repeat.set(40, 40);
    for (let k = 0; k < 9; k++) { const hl = at(mesh(new THREE.IcosahedronGeometry(60 + r() * 50, 1), sm(['#b49a64', '#a89060', '#9c8a58'][k % 3], 0.95)), X - 300 + k * 80, -20, -170 - r() * 80, G); hl.scale.set(1.4, 0.45 + r() * 0.2, 1); }
    for (let k = 0; k < 30; k++) { const sh = at(mesh(new THREE.IcosahedronGeometry(1 + r() * 1.5, 0), sm('#6a7a44', 0.95)), X - 80 + r() * 160, 0.9, -16 - r() * 30, G); sh.scale.y = 0.5; }
    for (let k = 0; k < 6; k++) { const h = 4 + r() * 3; at(mesh(box(6 + r() * 4, h, 6), sm('#e2d2b0', 0.9)), X + 30 + k * 9, 2 + h / 2, -46 - r() * 10, G); }
    W.lcas = [makeLCA(), makeLCA(), makeLCA(), makeLCA()]; W.lcas.forEach(l => G.add(l));
    W.ships = []; for (let k = 0; k < 5; k++) { const s = at(new THREE.Group(), 0, 0, 0, G); const m = sm('#5a6068', 0.7); at(mesh(box(60, 6, 8), m), 0, 1, 0, s); at(mesh(box(14, 8, 6), m), 6, 8, 0, s); at(mesh(cyl(1.2, 1.4, 6, 8), m), -4, 9, 0, s); W.ships.push(s); }
    W.planes = []; for (let k = 0; k < 3; k++) { const pl = at(new THREE.Group(), 0, 0, 0, G); const m = sm('#4a5040', 0.6); const fu = at(mesh(cyl(0.9, 0.6, 18, 8), m), 0, 0, 0, pl); fu.rotation.x = Math.PI / 2; at(mesh(box(28, 0.3, 3.2), m), 0, 0, -1, pl); at(mesh(box(9, 0.3, 2), m), 0, 0.5, 8, pl); at(mesh(box(0.3, 3, 2.2), m), 0, 1.8, 8.2, pl); W.planes.push(pl); }
  }

  // ================= CEMETERY (Huelva) =================
  { const G = grp('cem'), X = CEM.x;
    at(mesh(box(60, 0.1, 60), texMat(TEX.gravel, 0.95)), X, -0.05, 0, G); TEX.gravel.repeat.set(16, 16);
    const path = at(mesh(box(2.2, 0.04, 40), sm('#e8e2d4', 0.8)), X - 2.4, 0.02, 0, G);
    const nm = texMat(TEX.niche, 0.8); TEX.niche.repeat.set(1, 1);
    for (const [x, z, ry, len] of [[0, -7, 0, 24], [-12, 2, Math.PI / 2, 20], [12, 2, -Math.PI / 2, 20]]) { const wl = at(new THREE.Group(), X + x, 0, z, G); wl.rotation.y = ry; at(mesh(box(len, 3.4, 1.2), sm('#f4f2ec', 0.9)), 0, 1.7, 0, wl);
      for (let k = 0; k < len / 6; k++) at(mesh(new THREE.PlaneGeometry(5.6, 2.8), nm), -len / 2 + 3 + k * 6, 1.65, 0.61, wl); at(mesh(box(len + 0.2, 0.2, 1.4), sm('#c9b89a', 0.8)), 0, 3.45, 0, wl); }
    for (const [x, z] of [[-6, -4.5], [6.5, -4.5], [-9.5, 4], [9, 6], [-6, 9], [4.5, 10]]) cypress(G, X + x, z, 6 + (x * 7 % 3));
    // the grave: a white marble kerb, gravel, a headstone at the head (back)
    const marble = sm('#f1f0ec', 0.35); W.grave = at(new THREE.Group(), X, 0, -2.2, G);
    at(mesh(box(1.1, 0.14, 2.1), marble), 0, 0.07, 0, W.grave); at(mesh(box(0.86, 0.15, 1.86), sm('#d6d0c4', 0.95)), 0, 0.08, 0, W.grave);
    const hs = at(mesh(rbox(0.8, 1.05, 0.12, 0.02), [marble, marble, marble, marble, texMat(TEX.headstone, 0.4), marble]), 0, 0.6, -1.0, W.grave);
    W.headstoneFace = V(X, 0.62, -2.2 - 1.0 + 0.07);
    const wreath = at(mesh(new THREE.TorusGeometry(0.16, 0.05, 6, 14), sm('#b0222a', 0.7)), 0.24, 0.24, -0.88, W.grave); wreath.rotation.x = -0.25; at(mesh(new THREE.CircleGeometry(0.03, 8), sm('#1a1a1a', 0.6)), 0.24, 0.24, -0.82, W.grave).rotation.x = -0.25;
    const vase = at(mesh(cyl(0.06, 0.05, 0.18, 10), sm('#d8d0c0', 0.4)), -0.25, 0.24, -0.7, W.grave); for (let k = 0; k < 5; k++) at(mesh(new THREE.SphereGeometry(0.035, 6, 5), sm(['#f2e2a0', '#ffffff', '#e8c040'][k % 3], 0.7)), -0.25 + Math.cos(k * 1.3) * 0.05, 0.38 + (k % 2) * 0.04, -0.7 + Math.sin(k * 1.3) * 0.05, W.grave);
    // neighbouring graves
    for (const [x, z] of [[-2.2, 1.2], [2.0, -2.0], [2.0, 1.4], [4.3, -2.1], [-4.4, -2.2], [-4.4, 1.3], [4.2, 1.3]]) { const g = at(new THREE.Group(), X + x, 0, z - 1.0, G); at(mesh(box(1.0, 0.2, 2.0), marble), 0, 0.1, 0, g); at(mesh(rbox(0.75, 0.75, 0.1, 0.02), sm('#e6e3dc', 0.45)), 0, 0.5, -0.95, g); at(mesh(box(0.06, 0.32, 0.03), sm('#9a9a96', 0.5)), 0, 0.72, -0.89, g); }
  }
  return W;
}
