// 1-degree land grid for the low-poly globe: 0 sea, 1 other land, 2 South America, 3 North America, 4 Asia, 5 Europe, 6 Africa
// (continents by simple coordinate rules: Panama counts as North America, the Caucasus and Anatolia as Asia, west of the Urals as Europe)
import fs from 'fs'; import { feature } from 'topojson-client'; import { geoContains, geoBounds } from 'd3-geo';
const NM = process.argv[3];
const topo = JSON.parse(fs.readFileSync(NM + '/world-atlas/countries-50m.json'));
const fc = feature(topo, topo.objects.countries);
const feats = fc.features.map(f => ({ f, b: geoBounds(f) }));
const cont = (lon, lat) => {
  if (lat < -60) return 1;
  if (lon < -25) { if (lat < 12.5 && lon > -92 && (lon > -77.3 || lat < 7)) return 2; return 3; }
  if (lon > 110 && lat < -10) return 1; if (lon > 130 && lat < 0 && lon < 155) return 1; if (lon > 160 && lat < 0) return 1;
  const asiaME = lon > 34.5 && lat > 12 && lat < 41.2 && lon < 63; const sinai = lon > 32.3 && lon <= 34.5 && lat > 29.4 && lat < 31.6;
  if (lon >= -20 && lon <= 52 && lat <= 37.5 && lat >= -36 && !asiaME && !sinai && !(lat > 34.8 && lon > 12 && lon < 30)) return 6;
  if (lon < 26) return 5;
  if (lon >= 26 && lon < 45 && lat < 41.2) return 4;          // Anatolia, Levant
  if (lon >= 37 && lon < 52 && lat < 43.5) return 4;          // Caucasus
  if (lon > 60) return 4; if (lon > 52 && lat < 51) return 4;
  if (lat < 12 || asiaME) return 4;
  return 5;
};
const nx = 360, ny = 180, rows = [];
for (let j = 0; j < ny; j++) { let row = ''; const lat = -90 + j + 0.5;
  for (let i = 0; i < nx; i++) { const lon = -180 + i + 0.5; let land = false;
    for (const o of feats) { const [[x0, y0], [x1, y1]] = o.b; if (lat < y0 - 0.5 || lat > y1 + 0.5) continue; if (x0 <= x1 && (lon < x0 - 0.5 || lon > x1 + 0.5)) continue; if (geoContains(o.f, [lon, lat])) { land = true; break; } }
    if (lat < -62) land = true;
    row += land ? cont(lon, lat) : 0; }
  rows.push(row); }
fs.writeFileSync(process.argv[2], JSON.stringify({ nx, ny, rows }));
for (let j = ny - 1; j >= 0; j -= 4) console.log(rows[j].split('').filter((_, i) => i % 2 === 0).join('').replace(/0/g, ' '));
