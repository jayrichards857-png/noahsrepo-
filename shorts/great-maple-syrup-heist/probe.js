const { chromium } = require('playwright'); const serve = require('./serve.js');
(async () => {
  const qs = JSON.parse(process.argv[2]); const port = 8200 + Math.floor(Math.random() * 30); const srv = await serve(__dirname, port);
  const br = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await br.newPage({ viewport: { width: 270, height: 480 } }); p.on('pageerror', e => console.log('ERR', e.message));
  await p.goto(`http://localhost:${port}/index.html?ao=0`); await p.waitForFunction('window.ready === true || !!window.initError', null, { timeout: 180000 });
  for (const [t, ids] of qs) { const r = await p.evaluate(([t, ids]) => { window.renderFrame(t); const D = window.DBG, sc = D.camera.parent || D.scene; const out = [];
    let root = Object.values(D.S)[0]; while (root.parent) root = root.parent;
    root.updateMatrixWorld(true);
    root.traverse(o => { if (!ids.includes(o.id)) return; o.geometry.computeBoundingBox(); const b = o.geometry.boundingBox.clone().applyMatrix4(o.matrixWorld); const ch = []; for (let q = o; q; q = q.parent) ch.push(q.name || q.type); out.push(o.id + ' ' + ch.slice(0, 5).join('<') + ' min ' + b.min.toArray().map(v => v.toFixed(2)) + ' max ' + b.max.toArray().map(v => v.toFixed(2))); }); return out; }, [t, ids]); console.log('t=' + t); r.forEach(l => console.log('  ' + l)); }
  await br.close(); srv.close();
})();
