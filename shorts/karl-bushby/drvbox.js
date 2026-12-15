// prints every driver mesh's bounding box in TRUCK-local coordinates at time t
const { chromium } = require('playwright'); const serve = require('./serve.js');
(async () => { const t = Number(process.argv[2] || 21.9); const srv = await serve(__dirname, 8155);
  const br = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await br.newPage({ viewport: { width: 270, height: 480 } }); p.on('pageerror', e => console.log('ERR', e.message));
  await p.goto('http://localhost:8155/index.html?ao=0'); await p.waitForFunction('window.ready === true || !!window.initError', null, { timeout: 180000 });
  const out = await p.evaluate(t => { window.renderFrame(t); const D = window.DBG, T = D.TRUCK, V3 = D.camera.position.constructor; T.updateMatrixWorld(true);
    const inv = T.matrixWorld.clone().invert(); const res = [];
    D.C.driver.root.traverse(o => { if (!o.isMesh || !o.visible) return; if (!o.geometry.boundingBox) o.geometry.computeBoundingBox(); const bb = o.geometry.boundingBox;
      const mn = new V3(1e9, 1e9, 1e9), mx = new V3(-1e9, -1e9, -1e9);
      for (let i = 0; i < 8; i++) { const v = new V3(i & 1 ? bb.max.x : bb.min.x, i & 2 ? bb.max.y : bb.min.y, i & 4 ? bb.max.z : bb.min.z).applyMatrix4(o.matrixWorld).applyMatrix4(inv); mn.min(v); mx.max(v); }
      let n = o.name || ''; for (let q = o.parent; q && !n; q = q.parent) n = q.name || ''; res.push((n || o.geometry.type) + ' y ' + mn.y.toFixed(3) + '..' + mx.y.toFixed(3) + ' z ' + mn.z.toFixed(3) + '..' + mx.z.toFixed(3) + ' x ' + mn.x.toFixed(3) + '..' + mx.x.toFixed(3)); });
    return res; }, t);
  console.log(out.join('\n')); await br.close(); srv.close(); })();
