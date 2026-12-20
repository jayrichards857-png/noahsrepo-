// Builds map.svg.txt: an inset map of eastern Canada (Natural Earth 1:50m via world-atlas), Canada filled, the US faded,
// with a dot at Saint-Louis-de-Blandford, Quebec (about 46.27 N, 72.03 W). Simple conic-like projection centred on 60 W.
const topo = require('topojson-client'); const W = require('./node_modules/world-atlas/countries-50m.json');
const fc = topo.feature(W, W.objects.countries);
const L0 = -78, P0 = 50, w = 560, h = 420, sc = 9.2;   // pixels per degree of latitude
const pr = ([lon, lat]) => { const x = (lon - L0) * Math.cos(lat * Math.PI / 180) * sc, y = -(lat - P0) * sc; return [w / 2 + x, h / 2 + y]; };
const pathOf = geom => { const polys = geom.type === 'Polygon' ? [geom.coordinates] : geom.coordinates; let d = '';
  for (const poly of polys) for (const ring of poly) { const pts = ring.map(pr); if (pts.every(([x, y]) => x < -50 || x > w + 50 || y < -50 || y > h + 50)) continue; d += 'M' + pts.map(p => p.map(v => v.toFixed(1)).join(',')).join('L') + 'Z'; } return d; };
const get = n => fc.features.find(f => f.properties.name === n);
const can = pathOf(get('Canada').geometry), us = pathOf(get('United States of America').geometry);
const [dx, dy] = pr([-72.03, 46.27]), [tx, ty] = pr([-72.55, 46.35]);
const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}"><rect width="${w}" height="${h}" fill="#1c2836"/><path d="${us}" fill="#3a4450" stroke="#5a6470" stroke-width="1"/><path d="${can}" fill="#d8cdb6" stroke="#f6eedf" stroke-width="1.2"/>` +
  `<text x="${w / 2 - 40}" y="${h / 2 - 40}" font-family="Rubik" font-weight="700" font-size="30" letter-spacing="8" fill="#6a5a44" text-anchor="middle">CANADA</text>` +
  `<text x="${dx - 40}" y="${h - 28}" font-family="Rubik" font-weight="500" font-size="20" letter-spacing="4" fill="#b8c2cc" text-anchor="middle">UNITED STATES</text>` +
  `<circle cx="${dx.toFixed(1)}" cy="${dy.toFixed(1)}" r="9" fill="#e0483a" stroke="#f6eedf" stroke-width="3"/><circle cx="${dx.toFixed(1)}" cy="${dy.toFixed(1)}" r="22" fill="none" stroke="#e0483a" stroke-width="2.5" opacity="0.7"/>` +
  `<text x="${(dx + 30).toFixed(1)}" y="${(dy - 26).toFixed(1)}" font-family="Rubik" font-weight="700" font-size="22" letter-spacing="4" fill="#f6eedf">QUEBEC</text></svg>`;
require('fs').writeFileSync('map.svg', svg); console.log('map.svg', svg.length, 'bytes; dot at', dx.toFixed(0), dy.toFixed(0));
