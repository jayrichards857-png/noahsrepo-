// Builds the two map cards (Natural Earth 1:50m via world-atlas):
//  usmap.svg  - the United States, Nevada outlined (hand-traced state line), a dot at Molossia near Dayton (39.32 N, 119.54 W)
//  warmap.svg - the North Atlantic from Nevada to Europe: the US, Germany today, and the former East Germany (GDR, 1949-1990,
//               approximate hand-traced outline) in red, joined by an arc (id warArc, pathLength 1, drawn on by the overlay)
const topo = require('topojson-client'); const W = require('./node_modules/world-atlas/countries-50m.json'); const fs = require('fs');
const fc = topo.feature(W, W.objects.countries); const get = n => fc.features.find(f => f.properties.name === n);
function mk(L0, P0, w, h, sc) {
  const pr = ([lon, lat]) => [w / 2 + (lon - L0) * Math.cos(lat * Math.PI / 180) * sc, h / 2 - (lat - P0) * sc];
  const path = (geom) => { const polys = geom.type === 'Polygon' ? [geom.coordinates] : geom.type === 'MultiPolygon' ? geom.coordinates : [[geom]]; let d = '';
    for (const poly of polys) for (const ring of poly) { const pts = ring.map(pr); if (pts.every(([x, y]) => x < -80 || x > w + 80 || y < -80 || y > h + 80)) continue; const xs = pts.map(p => p[0]); if (Math.max(...xs) - Math.min(...xs) > w * 0.9) continue; d += 'M' + pts.map(p => p.map(v => v.toFixed(1)).join(',')).join('L') + 'Z'; } return d; };
  return { pr, path };
}
const NEVADA = [[-120.0, 42.0], [-114.04, 42.0], [-114.04, 36.2], [-114.63, 35.0], [-120.0, 39.0], [-120.0, 42.0]];
const GDR = [[10.9, 54.0], [11.5, 54.1], [12.3, 54.5], [13.4, 54.6], [14.2, 53.9], [14.4, 53.3], [14.1, 52.8], [14.7, 52.1], [14.6, 51.6], [15.0, 51.1], [14.8, 50.9], [14.3, 51.0], [13.6, 50.7], [12.9, 50.4], [12.2, 50.3], [12.0, 50.6], [11.6, 50.4], [11.2, 50.4], [10.6, 50.3], [10.1, 50.6], [10.0, 51.0], [10.2, 51.4], [10.6, 51.6], [10.7, 52.0], [10.95, 52.2], [11.0, 52.6], [10.8, 53.0], [10.6, 53.4], [10.9, 54.0]];
const MOL = [-119.54, 39.32];
const T = (x, y, s, txt, o = {}) => `<text x="${x.toFixed(1)}" y="${y.toFixed(1)}" font-family="Rubik" font-weight="${o.wt || 700}" font-size="${s}" letter-spacing="${o.ls ?? 5}" fill="${o.fill || '#f6eedf'}" text-anchor="${o.anchor || 'middle'}">${txt}</text>`;
const dot = ([x, y], r = 9) => `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${r}" fill="#e0483a" stroke="#f6eedf" stroke-width="3"/><circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${r * 2.4}" fill="none" stroke="#e0483a" stroke-width="2.5" opacity="0.7"/>`;
{ // US
  const w = 560, h = 420, { pr, path } = mk(-104, 39.5, w, h, 11.5);
  const us = path(get('United States of America').geometry), can = path(get('Canada').geometry), mex = path(get('Mexico').geometry);
  const nv = 'M' + NEVADA.map(pr).map(p => p.map(v => v.toFixed(1)).join(',')).join('L') + 'Z'; const m = pr(MOL), c = pr([-117.0, 39.6]);
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}"><rect width="${w}" height="${h}" fill="#1c2836"/>` +
    `<path d="${can}" fill="#3a4450" stroke="#5a6470"/><path d="${mex}" fill="#3a4450" stroke="#5a6470"/><path d="${us}" fill="#d8cdb6" stroke="#f6eedf" stroke-width="1.2"/>` +
    `<path d="${nv}" fill="#e8b48a" stroke="#a0502e" stroke-width="2.5"/>` + T(w / 2 + 110, h / 2 + 40, 30, 'UNITED STATES', { fill: '#6a5a44', ls: 8 }) +
    T(c[0] + 8, c[1] + 40, 16, 'NEVADA', { fill: '#7a3e22', ls: 3 }) + dot(m, 8) + T(m[0] - 8, m[1] - 34, 21, 'MOLOSSIA', { anchor: 'start', ls: 4 }) + '</svg>';
  fs.writeFileSync('usmap.svg', svg); console.log('usmap.svg', svg.length);
}
{ // the North Atlantic
  const w = 960, h = 560, { pr, path } = mk(-52, 47, w, h, 7.6);
  let land = ''; for (const f of fc.features) { if (['United States of America', 'Germany'].includes(f.properties.name)) continue; land += path(f.geometry); }
  const us = path(get('United States of America').geometry), de = path(get('Germany').geometry);
  const gdr = 'M' + GDR.map(pr).map(p => p.map(v => v.toFixed(1)).join(',')).join('L') + 'Z';
  const a = pr(MOL), b = pr([12.4, 52.3]); const mx = (a[0] + b[0]) / 2, my = Math.min(a[1], b[1]) - 230;
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}"><rect width="${w}" height="${h}" fill="#1c2836"/>` +
    `<path d="${land}" fill="#3a4450" stroke="#4a5462" stroke-width="0.8"/><path d="${us}" fill="#d8cdb6" stroke="#f6eedf" stroke-width="1.2"/><path d="${de}" fill="#8a8478" stroke="#b8b0a0"/>` +
    `<path d="${gdr}" fill="#d0402e" stroke="#f6eedf" stroke-width="2"/>` +
    `<path id="warArc" d="M${a[0].toFixed(1)},${a[1].toFixed(1)} Q${mx.toFixed(1)},${my.toFixed(1)} ${b[0].toFixed(1)},${b[1].toFixed(1)}" fill="none" stroke="#ff6a52" stroke-width="5" stroke-linecap="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/>` +
    dot(a, 9) + dot(b, 5) + T(a[0] + 24, a[1] + 54, 24, 'MOLOSSIA', { anchor: 'start' }) + T(b[0] - 10, b[1] + 64, 24, 'EAST GERMANY') + T(b[0] - 10, b[1] + 92, 18, '1949 – 1990', { wt: 500, fill: '#b8c2cc', ls: 3 }) +
    T(w * 0.44, h * 0.62, 22, 'ATLANTIC OCEAN', { wt: 500, fill: '#5a6a7a', ls: 8 }) + '</svg>';
  fs.writeFileSync('warmap.svg', svg); console.log('warmap.svg', svg.length, 'molossia', a.map(Math.round), 'gdr', b.map(Math.round));
}
