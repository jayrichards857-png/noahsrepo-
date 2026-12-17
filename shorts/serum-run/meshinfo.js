// node meshinfo.js t id1 id2 ... : prints world bbox and material of meshes by three.js id (after rendering frame t)
const { chromium } = require('playwright'); const serve = require('./serve.js');
(async () => { const [t, ...ids] = process.argv.slice(2).map(Number); const srv = await serve(__dirname, 8199);
  const br = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await br.newPage({ viewport: { width: 270, height: 480 } }); await p.goto('http://localhost:8199/index.html?ao=0');
  await p.waitForFunction('window.ready === true', null, { timeout: 180000 });
  const r = await p.evaluate(([t, ids]) => { window.renderFrame(t); const D = window.DBG; let sc = D.camera; const out = []; const scene = D.S.sil.parent;
    const B = new (D.camera.position.constructor)(); scene.traverse(o => { if (!ids.includes(o.id)) return; o.updateMatrixWorld(true); if (!o.geometry.boundingBox) o.geometry.computeBoundingBox(); const bb = o.geometry.boundingBox.clone().applyMatrix4(o.matrixWorld);
      let owner = ''; for (let q = o; q; q = q.parent) { for (const [k, P] of Object.entries(D.C)) if (P.root === q) owner = k; }
      const hb = o.geometry.parameters || {}; out.push(o.id + ' ' + owner + ' ' + o.type + ' ' + JSON.stringify(hb).slice(0, 80) + ' min ' + bb.min.toArray().map(v => v.toFixed(2)) + ' max ' + bb.max.toArray().map(v => v.toFixed(2)) + ' mat ' + (o.material.color ? '#' + o.material.color.getHexString() : '') + ' tr ' + o.material.transparent + ' op ' + o.material.opacity); }); return out; }, [t, ids]);
  console.log(r.join('\n')); await br.close(); srv.close(); })();
