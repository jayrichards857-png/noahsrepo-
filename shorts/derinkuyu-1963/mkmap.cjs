// coastlines and borders round Turkey for the map shot (public-domain Natural Earth data, from the world-atlas package)
const t = require('./geo/topojson-client-3.1.0/package/dist/topojson-client.js'), w = JSON.parse(require('fs').readFileSync('geo/world-atlas-2.0.2/package/countries-50m.json'));
const f = t.feature(w, w.objects.countries).features, B = [22, 32, 49, 45], out = [];
for (const c of f) { const P = c.geometry.type === 'Polygon' ? [c.geometry.coordinates] : c.geometry.coordinates; for (const poly of P) { const r = poly[0]; if (!r.some(([x, y]) => x > B[0] && x < B[2] && y > B[1] && y < B[3])) continue; out.push({ n: c.properties.name, p: r.map(([x, y]) => [+Math.min(70, Math.max(5, x)).toFixed(2), +Math.min(60, Math.max(20, y)).toFixed(2)]).filter((q, i, a) => !i || q[0] !== a[i - 1][0] || q[1] !== a[i - 1][1]) }); } }
require('fs').writeFileSync('land.json', JSON.stringify(out)); console.log(out.length, out.filter(o => o.n === 'Turkey').map(o => o.p.length));
