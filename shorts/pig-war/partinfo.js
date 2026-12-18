// prints, for mesh ids at time t, the geometry, size, world centre and which rig part it belongs to
const { chromium } = require('playwright'); const serve = require('./serve.js');
(async () => {
  const t = Number(process.argv[2]), ids = process.argv[3].split(',').map(Number);
  const srv = await serve(__dirname, 8155);
  const br = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await br.newPage({ viewport: { width: 270, height: 480 } });
  await p.goto('http://localhost:8155/index.html?ao=0'); await p.waitForFunction('window.ready === true', null, { timeout: 180000 });
  const r = await p.evaluate(([t, ids]) => { window.renderFrame(t); const D = window.DBG, out = [];
    const rigName = o => { for (const [k, P] of Object.entries(D.C)) { const tag = [['head', P.head], ['neck', P.neck], ['body', P.body], ['arm0', P.arms[0].sh], ['arm1', P.arms[1].sh], ['leg0', P.legs[0].hip], ['leg1', P.legs[1].hip], ['root', P.root]];
        for (let q = o; q; q = q.parent) { const f = tag.find(([, g]) => g === q); if (f) return k + '.' + f[0]; } } return '?'; };
    D.camera.parent; const sc = D.camera.parent || null; const root = Object.values(D.S).find(x => x && x.parent).parent;
    root.traverse(o => { if (!ids.includes(o.id)) return; o.geometry.computeBoundingBox(); const b = o.geometry.boundingBox; const s = b.getSize(new (D.camera.position.constructor)()); const c = b.getCenter(new (D.camera.position.constructor)()).applyMatrix4(o.matrixWorld);
      out.push({ id: o.id, part: rigName(o), geo: o.geometry.type, size: s.toArray().map(v => +v.toFixed(3)), world: c.toArray().map(v => +v.toFixed(3)), color: o.material.color ? '#' + o.material.color.getHexString() : '' }); });
    return out; }, [t, ids]);
  for (const x of r) console.log(JSON.stringify(x)); await br.close(); srv.close();
})();
