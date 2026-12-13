// rasterise the central/western Mediterranean into a grid of country groups for the blocky map table
import fs from 'fs'; import { feature } from 'topojson-client'; import { geoContains, geoBounds } from 'd3-geo';
const topo = JSON.parse(fs.readFileSync('node_modules/world-atlas/countries-50m.json'));
const fc = feature(topo, topo.objects.countries);
const G = { 724: 1, 620: 1, 250: 2, 492: 2, 380: 3, 674: 3, 336: 3, 300: 4, 788: 5, 12: 5, 434: 5, 504: 5, 818: 5, 470: 6, 792: 7, 196: 7 }; // 1 Iberia, 2 France, 3 Italy, 4 Greece, 5 N Africa, 6 Malta, 7 Turkey/Cyprus, 8 other Europe
const LON0 = -10, LON1 = 30, LAT0 = 30, LAT1 = 46.6, D = 0.2;
const nx = Math.round((LON1 - LON0) / D), ny = Math.round((LAT1 - LAT0) / D);
const feats = fc.features.map(f => ({ f, g: G[+f.id] || 8, b: geoBounds(f) })).filter(o => o.b[1][0] > LON0 - 1 && o.b[0][0] < LON1 + 1 && o.b[1][1] > LAT0 - 1 && o.b[0][1] < LAT1 + 1);
const grid = [];
for (let j = 0; j < ny; j++) { let row = ''; const lat = LAT0 + (j + 0.5) * D;
  for (let i = 0; i < nx; i++) { const lon = LON0 + (i + 0.5) * D; let v = 0;
    for (const o of feats) { if (lon < o.b[0][0] - 0.01 || lon > o.b[1][0] + 0.01 || lat < o.b[0][1] - 0.01 || lat > o.b[1][1] + 0.01) continue; if (geoContains(o.f, [lon, lat])) { v = o.g; break; } }
    row += v; }
  grid.push(row); }
fs.writeFileSync(process.argv[2], JSON.stringify({ LON0, LON1, LAT0, LAT1, D, nx, ny, grid }));
console.log(nx, ny, feats.length);
for (let j = ny - 1; j >= 0; j -= 3) console.log(grid[j].split('').filter((_, i) => i % 2 === 0).join('').replace(/0/g, '.'));
