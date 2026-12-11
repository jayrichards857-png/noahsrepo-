// Map artwork from Natural Earth land outlines (world-atlas): a vintage paper chart of the flight's region and an
// equirectangular texture for the globe. Path positions are simplified for illustration.
import { feature } from './node_modules/topojson-client/src/index.js';
import { THREE } from './engine.js';

let LAND = null;
export async function loadLand() {
  if (LAND) return LAND;
  const topo = await (await fetch('node_modules/world-atlas/land-50m.json')).json();
  LAND = feature(topo, topo.objects.land); return LAND;
}
function eachRing(fn) {
  for (const f of LAND.features) { const g = f.geometry; const polys = g.type === 'Polygon' ? [g.coordinates] : g.coordinates; for (const p of polys) for (const ring of p) fn(ring); }
}

// ---- places (lon, lat) ----
export const PLACES = {
  KL: [101.71, 2.745], BEIJING: [116.58, 40.08], IGARI: [103.585, 6.936], KOTABHARU: [102.29, 6.17], PENANG: [100.27, 5.3],
  LASTRADAR: [97.3, 6.9], SUMATRA: [94.4, 2.0], END: [93.0, -35.0], PERTH: [115.86, -31.95], REUNION: [55.53, -21.13], SAT: [64.5, 0],
};
// flown track known from radar, then the southern route inferred from the satellite data
export const TRACK_RADAR = [PLACES.KL, [102.6, 4.6], PLACES.IGARI, [103.1, 6.75], PLACES.KOTABHARU, [101.3, 5.9], PLACES.PENANG, [98.8, 6.2], PLACES.LASTRADAR];
export const TRACK_SOUTH = [PLACES.LASTRADAR, [95.6, 6.5], [94.6, 4.5], PLACES.SUMATRA, [94.2, -6], [93.9, -14], [93.6, -22], [93.3, -29], PLACES.END];

// great-circle destination for drawing the satellite arcs
function dest([lon, lat], bearing, ang) {
  const r = Math.PI / 180, p1 = lat * r, l1 = lon * r, b = bearing * r, d = ang * r;
  const p2 = Math.asin(Math.sin(p1) * Math.cos(d) + Math.cos(p1) * Math.sin(d) * Math.cos(b));
  const l2 = l1 + Math.atan2(Math.sin(b) * Math.sin(d) * Math.cos(p1), Math.cos(d) - Math.sin(p1) * Math.sin(p2));
  return [l2 / r, p2 / r];
}
function gcDist([lo1, la1], [lo2, la2]) {
  const r = Math.PI / 180; return Math.acos(Math.sin(la1 * r) * Math.sin(la2 * r) + Math.cos(la1 * r) * Math.cos(la2 * r) * Math.cos((lo2 - lo1) * r)) / r;
}
const A1 = gcDist(PLACES.SAT, [96.2, 6.6]), A7 = gcDist(PLACES.SAT, PLACES.END);
export const ARCS = [0, 0.04, 0.16, 0.33, 0.55, 0.92, 1].map(k => A1 + (A7 - A1) * k);
export function arcPoints(ang, b0 = 40, b1 = 140, n = 80) { const out = []; for (let i = 0; i <= n; i++) out.push(dest(PLACES.SAT, b0 + (b1 - b0) * (i / n), ang)); return out; }

// ---- vintage chart ----
export const CHART = { lon0: 52, lon1: 126, lat0: 44, lat1: -42, W: 1680, H: 1960 };
export const chartXY = ([lon, lat]) => [((lon - CHART.lon0) / (CHART.lon1 - CHART.lon0)) * CHART.W, ((CHART.lat0 - lat) / (CHART.lat0 - CHART.lat1)) * CHART.H];

export function makeChart() {
  const base = document.createElement('canvas'); base.width = CHART.W; base.height = CHART.H; const g = base.getContext('2d');
  // paper
  g.fillStyle = '#e9dcc0'; g.fillRect(0, 0, CHART.W, CHART.H);
  const R = (() => { let s = 7; return () => (s = (s * 16807) % 2147483647) / 2147483647; })();
  for (let i = 0; i < 9000; i++) { g.fillStyle = `rgba(${120 + R() * 60},${90 + R() * 40},${50 + R() * 30},${R() * 0.06})`; g.fillRect(R() * CHART.W, R() * CHART.H, 1 + R() * 3, 1 + R() * 3); }
  const vg = g.createRadialGradient(CHART.W / 2, CHART.H / 2, CHART.H * 0.3, CHART.W / 2, CHART.H / 2, CHART.H * 0.75); vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, 'rgba(110,70,30,0.28)'); g.fillStyle = vg; g.fillRect(0, 0, CHART.W, CHART.H);
  // sea tint
  g.fillStyle = 'rgba(120,150,160,0.13)'; g.fillRect(0, 0, CHART.W, CHART.H);
  // graticule
  g.strokeStyle = 'rgba(110,80,50,0.28)'; g.lineWidth = 1.2;
  for (let lon = 60; lon <= 120; lon += 10) { const [x] = chartXY([lon, 0]); g.beginPath(); g.moveTo(x, 0); g.lineTo(x, CHART.H); g.stroke(); }
  for (let lat = 40; lat >= -40; lat -= 10) { const [, y] = chartXY([0, lat]); g.beginPath(); g.moveTo(0, y); g.lineTo(CHART.W, y); g.stroke(); }
  g.fillStyle = 'rgba(90,65,40,0.6)'; g.font = 'italic 22px "Cormorant Garamond"';
  for (let lon = 60; lon <= 120; lon += 10) { const [x] = chartXY([lon, 0]); g.fillText(lon + '°E', x + 6, CHART.H - 14); }
  for (let lat = 40; lat >= -40; lat -= 10) { const [, y] = chartXY([0, lat]); g.fillText(Math.abs(lat) + '°' + (lat > 0 ? 'N' : lat < 0 ? 'S' : ''), 10, y - 6); }
  // coast water-lining, then land
  const path = () => { g.beginPath(); eachRing(ring => { ring.forEach((p, i) => { const [x, y] = chartXY(p); i ? g.lineTo(x, y) : g.moveTo(x, y); }); g.closePath(); }); };
  g.lineJoin = 'round';
  for (const [w, a] of [[26, 0.05], [18, 0.07], [11, 0.1], [6, 0.14]]) { path(); g.strokeStyle = `rgba(70,95,105,${a})`; g.lineWidth = w; g.stroke(); }
  path(); g.fillStyle = '#d8c497'; g.fill('evenodd');
  // hatching inside the land
  g.save(); path(); g.clip('evenodd'); g.strokeStyle = 'rgba(120,90,50,0.14)'; g.lineWidth = 1.5;
  for (let k = -CHART.H; k < CHART.W; k += 9) { g.beginPath(); g.moveTo(k, 0); g.lineTo(k + CHART.H, CHART.H); g.stroke(); }
  g.restore();
  path(); g.strokeStyle = '#5b4126'; g.lineWidth = 2.2; g.stroke();
  // labels
  const label = (txt, lon, lat, size = 30, style = '600', color = 'rgba(70,50,30,0.85)', spacing = 6) => {
    const [x, y] = chartXY([lon, lat]); g.save(); g.font = `${style} ${size}px "Cormorant Garamond"`; g.fillStyle = color; g.textAlign = 'center';
    g.letterSpacing = spacing + 'px'; g.fillText(txt, x, y); g.restore();
  };
  label('I N D I A N   O C E A N', 76, -12, 46, 'italic 600', 'rgba(55,80,95,0.75)', 4);
  label('SOUTH CHINA SEA', 113.5, 12.5, 24, 'italic 600', 'rgba(55,80,95,0.75)', 3);
  label('BAY OF BENGAL', 89, 14.5, 24, 'italic 600', 'rgba(55,80,95,0.75)', 3);
  label('CHINA', 104, 33, 40); label('INDIA', 78, 21, 36); label('AUSTRALIA', 122, -25, 36);
  label('MALAYSIA', 108.5, 1.0, 22); label('INDONESIA', 113, -4.5, 24); label('THAILAND', 101, 15.5, 22);
  const town = (txt, p, dx = 14, dy = -12, align = 'left') => { const [x, y] = chartXY(p); g.fillStyle = '#3d2a18'; g.beginPath(); g.arc(x, y, 6, 0, 7); g.fill(); g.font = '600 26px "Cormorant Garamond"'; g.textAlign = align; g.fillText(txt, x + dx, y + dy); };
  town('Kuala Lumpur', PLACES.KL, 14, 22); town('Beijing', PLACES.BEIJING); town('Perth', PLACES.PERTH, -14, -12, 'right'); town('Réunion', PLACES.REUNION, 12, 26);
  // compass rose
  { const cx = 1440, cy = 1650, r = 95; g.save(); g.translate(cx, cy); g.strokeStyle = 'rgba(80,55,30,0.7)'; g.fillStyle = 'rgba(80,55,30,0.75)'; g.lineWidth = 2;
    g.beginPath(); g.arc(0, 0, r, 0, 7); g.stroke(); g.beginPath(); g.arc(0, 0, r * 0.82, 0, 7); g.stroke();
    for (let k = 0; k < 8; k++) { g.save(); g.rotate(k * Math.PI / 4); const L = k % 2 ? r * 0.55 : r * 0.95; g.beginPath(); g.moveTo(0, -L); g.lineTo(9, 0); g.lineTo(-9, 0); g.closePath(); k % 2 ? g.stroke() : g.fill(); g.restore(); }
    g.font = '700 30px "Cormorant Garamond"'; g.textAlign = 'center'; g.fillText('N', 0, -r - 12); g.restore(); }
  // cartouche
  { g.save(); g.fillStyle = 'rgba(240,230,205,0.92)'; g.strokeStyle = 'rgba(80,55,30,0.8)'; g.lineWidth = 2; const x = 70, y = 1720, w = 520, h = 150;
    g.fillRect(x, y, w, h); g.strokeRect(x, y, w, h); g.strokeRect(x + 7, y + 7, w - 14, h - 14);
    g.fillStyle = '#3a2716'; g.textAlign = 'center'; g.font = '700 40px "Playfair Display"'; g.fillText('FLIGHT MH370', x + w / 2, y + 62);
    g.font = 'italic 600 28px "Cormorant Garamond"'; g.fillText('8 March 2014 · Kuala Lumpur — Beijing', x + w / 2, y + 108); g.restore(); }

  const c = document.createElement('canvas'); c.width = CHART.W; c.height = CHART.H; const cg = c.getContext('2d');
  const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
  const polyLen = pts => { let L = 0; for (let i = 1; i < pts.length; i++) L += Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); return L; };
  const strokePart = (pts, k, dash) => { // draw the first k (0..1) of a polyline
    const P = pts.map(chartXY), total = polyLen(P); let left = total * k; cg.beginPath(); cg.moveTo(...P[0]);
    for (let i = 1; i < P.length && left > 0; i++) { const d = Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]); const f = Math.min(1, left / d); cg.lineTo(P[i - 1][0] + (P[i][0] - P[i - 1][0]) * f, P[i - 1][1] + (P[i][1] - P[i - 1][1]) * f); left -= d; }
    cg.setLineDash(dash || []); cg.stroke(); cg.setLineDash([]);
  };
  // draw state: { planned, radar, south, arcs (0..7), zone, question }
  let last = '';
  const draw = s => {
    const key = JSON.stringify(s); if (key === last) return; last = key;
    cg.drawImage(base, 0, 0);
    cg.lineCap = 'round'; cg.lineJoin = 'round';
    if (s.planned > 0) { cg.strokeStyle = 'rgba(60,45,30,0.55)'; cg.lineWidth = 4; strokePart([PLACES.KL, [107, 15], [112, 28], PLACES.BEIJING], s.planned, [14, 12]);
      if (s.planned > 0.98) { cg.font = 'italic 600 26px "Cormorant Garamond"'; cg.fillStyle = 'rgba(60,45,30,0.75)'; cg.fillText('planned route', ...chartXY([109.5, 22])); } }
    if (s.arcs > 0) { for (let i = 0; i < Math.min(7, Math.ceil(s.arcs)); i++) { const a = Math.min(1, s.arcs - i); cg.strokeStyle = `rgba(40,70,90,${0.5 * a})`; cg.lineWidth = i === 6 ? 4 : 2.5; strokePart(arcPoints(ARCS[i], 55, 150), 1, [6, 9]); } }
    if (s.zone > 0) { cg.fillStyle = `rgba(165,42,46,${0.16 * s.zone})`; cg.beginPath(); const a7 = ARCS[6]; const inner = arcPoints(a7 - 1.3, 118, 142, 30), outer = arcPoints(a7 + 1.3, 118, 142, 30).reverse(); [...inner, ...outer].forEach((p, i) => { const [x, y] = chartXY(p); i ? cg.lineTo(x, y) : cg.moveTo(x, y); }); cg.closePath(); cg.fill(); }
    cg.strokeStyle = '#a52a2e'; cg.lineWidth = 6;
    if (s.radar > 0) strokePart(TRACK_RADAR, s.radar);
    if (s.south > 0) { cg.lineWidth = 5; strokePart(TRACK_SOUTH, s.south, [16, 12]); }
    if (s.question > 0) { const [x, y] = chartXY(PLACES.END); cg.globalAlpha = s.question; cg.fillStyle = '#a52a2e'; cg.font = '800 96px "Playfair Display"'; cg.textAlign = 'center'; cg.fillText('?', x + 52, y + 30); cg.globalAlpha = 1; cg.textAlign = 'left'; }
    tex.needsUpdate = true;
  };
  draw({ planned: 0, radar: 0, south: 0, arcs: 0, zone: 0, question: 0 });
  return { tex, draw };
}

// ---- globe texture ----
export function makeGlobeTex() {
  const W = 2048, H = 1024, c = document.createElement('canvas'); c.width = W; c.height = H; const g = c.getContext('2d');
  const gr = g.createLinearGradient(0, 0, 0, H); gr.addColorStop(0, '#1c3f57'); gr.addColorStop(0.5, '#215573'); gr.addColorStop(1, '#1c3f57'); g.fillStyle = gr; g.fillRect(0, 0, W, H);
  const xy = ([lon, lat]) => [((lon + 180) / 360) * W, ((90 - lat) / 180) * H];
  const lc = document.createElement('canvas'); lc.width = W; lc.height = H; const lg = lc.getContext('2d');
  lg.beginPath(); eachRing(ring => { let px = null; ring.forEach((p, i) => { const [x, y] = xy(p); if (i && Math.abs(x - px) > W / 2) lg.moveTo(x, y); else i ? lg.lineTo(x, y) : lg.moveTo(x, y); px = x; }); lg.closePath(); });
  lg.fillStyle = '#8a9a62'; lg.fill('evenodd');
  // drier interiors and ice caps, on the land only
  const tint = lg.createLinearGradient(0, 0, 0, H); tint.addColorStop(0.0, 'rgba(255,255,255,0.85)'); tint.addColorStop(0.08, 'rgba(255,255,255,0)'); tint.addColorStop(0.33, 'rgba(210,180,120,0.0)'); tint.addColorStop(0.4, 'rgba(210,180,120,0.35)'); tint.addColorStop(0.47, 'rgba(210,180,120,0)'); tint.addColorStop(0.62, 'rgba(210,180,120,0.3)'); tint.addColorStop(0.7, 'rgba(210,180,120,0)'); tint.addColorStop(0.93, 'rgba(255,255,255,0)'); tint.addColorStop(1, 'rgba(255,255,255,0.9)');
  lg.globalCompositeOperation = 'source-atop'; lg.fillStyle = tint; lg.fillRect(0, 0, W, H); lg.globalCompositeOperation = 'source-over';
  lg.strokeStyle = 'rgba(40,50,30,0.5)'; lg.lineWidth = 1.5; lg.stroke();
  g.drawImage(lc, 0, 0);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}
// matches THREE.SphereGeometry's default UV layout (u = 0 at longitude -180)
export const lonLatToVec = (lon, lat, r) => { const f = (lon + 180) * Math.PI / 180, b = lat * Math.PI / 180; return new THREE.Vector3(-Math.cos(f) * Math.cos(b) * r, Math.sin(b) * r, Math.sin(f) * Math.cos(b) * r); };
