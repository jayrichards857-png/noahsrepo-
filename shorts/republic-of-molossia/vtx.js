const { chromium } = require('playwright'); const serve = require('./serve.js');
(async () => {
  const [t, a, b] = JSON.parse(process.argv[2]); const port = 8240 + Math.floor(Math.random() * 30); const srv = await serve(__dirname, port);
  const br = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await br.newPage({ viewport: { width: 270, height: 480 } });
  await p.goto(`http://localhost:${port}/index.html?ao=0`); await p.waitForFunction('window.ready === true || !!window.initError', null, { timeout: 180000 });
  const r = await p.evaluate(([t, a, b]) => { window.renderFrame(t); const D = window.DBG; let root = Object.values(D.S)[0]; while (root.parent) root = root.parent; root.updateMatrixWorld(true);
    let A, B; root.traverse(o => { if (o.id === a) A = o; if (o.id === b) B = o; });
    A.geometry.computeBoundingBox(); const bb = A.geometry.boundingBox, inv = A.matrixWorld.clone().invert(); const pos = B.geometry.attributes.position, v = new A.position.constructor(); let worst = -1e9, n = 0;
    for (let i = 0; i < pos.count; i++) { v.fromBufferAttribute(pos, i).applyMatrix4(B.matrixWorld).applyMatrix4(inv); const d = Math.min(v.x - bb.min.x, bb.max.x - v.x, v.y - bb.min.y, bb.max.y - v.y, v.z - bb.min.z, bb.max.z - v.z); if (d > 0) n++; worst = Math.max(worst, d); }
    return { inside: n, depth: worst.toFixed(4) }; }, [t, a, b]); console.log(JSON.stringify(r)); await br.close(); srv.close(); })();
