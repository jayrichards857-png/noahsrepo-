// rasterise the southern Balkans into a grid for the blocky map table: 1 Greece, 2 Bulgaria, 3 other land, 0 sea.
// Borders as in 1925: Southern Dobruja (north-east of the Tutrakan–Ekrene line) belonged to Romania from 1913 to 1940.
import fs from 'fs'; import { feature } from 'topojson-client'; import { geoContains, geoBounds } from 'd3-geo';
const topo = JSON.parse(fs.readFileSync('node_modules/world-atlas/countries-50m.json'));
const fc = feature(topo, topo.objects.countries);
const G = { 300: 1, 100: 2 };
const LON0 = 19, LON1 = 29.6, LAT0 = 34.8, LAT1 = 44.6, D = 0.1;
const nx = Math.round((LON1 - LON0) / D), ny = Math.round((LAT1 - LAT0) / D);
const feats = fc.features.map(f => ({ f, g: G[+f.id] || 3, b: geoBounds(f) })).filter(o => o.b[1][0] > LON0 - 1 && o.b[0][0] < LON1 + 1 && o.b[1][1] > LAT0 - 1 && o.b[0][1] < LAT1 + 1);
// Tutrakan (26.62E, 44.05N) to the coast just south of Ekrene (28.05E, 43.33N)
const dobruja = (lon, lat) => { const a = [26.62, 44.05], b = [28.05, 43.33]; return (b[0] - a[0]) * (lat - a[1]) - (b[1] - a[1]) * (lon - a[0]) > 0; };
const grid = [];
for (let j = 0; j < ny; j++) { let row = ''; const lat = LAT0 + (j + 0.5) * D;
  for (let i = 0; i < nx; i++) { const lon = LON0 + (i + 0.5) * D; let v = 0;
    for (const o of feats) { if (lon < o.b[0][0] - 0.01 || lon > o.b[1][0] + 0.01 || lat < o.b[0][1] - 0.01 || lat > o.b[1][1] + 0.01) continue; if (geoContains(o.f, [lon, lat])) { v = o.g; break; } }
    if (v === 2 && dobruja(lon, lat)) v = 3;
    row += v; }
  grid.push(row); }
fs.writeFileSync(process.argv[2], JSON.stringify({ LON0, LON1, LAT0, LAT1, D, nx, ny, grid }));
console.log(nx, ny, feats.length);
for (let j = ny - 1; j >= 0; j -= 3) console.log(grid[j].split('').filter((_, i) => i % 2 === 0).join('').replace(/0/g, '.'));
