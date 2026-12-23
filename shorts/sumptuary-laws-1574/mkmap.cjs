const fs=require('fs'),T=require('../s6tools/node_modules/topojson-client'),W=JSON.parse(fs.readFileSync('../s6tools/node_modules/world-atlas/countries-50m.json'));
const f=T.feature(W,W.objects.countries).features,out=[];const [x0,x1,y0,y1]=[-13,24,36,62];
for(const c of f){const P=c.geometry.type==='Polygon'?[c.geometry.coordinates]:c.geometry.coordinates;for(const p of P){const r=p[0];if(!r.some(([x,y])=>x>x0&&x<x1&&y>y0&&y<y1))continue;out.push({n:c.properties.name,r:r.map(([x,y])=>[+x.toFixed(2),+y.toFixed(2)])});}}
fs.writeFileSync('map.json',JSON.stringify(out));console.log(out.length,fs.statSync('map.json').size);
