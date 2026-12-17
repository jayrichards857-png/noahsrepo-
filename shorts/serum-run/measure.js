// prints camera, a character's position/scale and its screen-space bounding box at time t
const { chromium } = require('playwright'); const serve = require('./serve.js');
(async () => {
  const [t, who] = [Number(process.argv[2]), process.argv[3]];
  const srv = await serve(__dirname, 8153);
  const br = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await br.newPage({ viewport: { width: 270, height: 480 } }); p.on('pageerror', e => console.log('ERR', e.message));
  await p.goto('http://localhost:8153/index.html?ao=0');
  await p.waitForFunction('window.ready === true || !!window.initError', null, { timeout: 180000 });
  const r = await p.evaluate(([t, who]) => { window.renderFrame(t); const D = window.DBG, P0 = D.C[who] || D[who], P = P0.root ? P0 : { root: P0 }, cam = D.camera; const THREE_V = cam.position.constructor;
    P.root.updateMatrixWorld(true); let mn = [9, 9], mx = [-9, -9], ymin = 1e9, ymax = -1e9;
    P.root.traverse(o => { if (!o.isMesh || !o.visible) return; o.geometry.computeBoundingBox(); const b = o.geometry.boundingBox;
      for (const x of [b.min.x, b.max.x]) for (const y of [b.min.y, b.max.y]) for (const z of [b.min.z, b.max.z]) { const v = new THREE_V(x, y, z).applyMatrix4(o.matrixWorld); ymin = Math.min(ymin, v.y); ymax = Math.max(ymax, v.y); v.project(cam); mn = [Math.min(mn[0], v.x), Math.min(mn[1], v.y)]; mx = [Math.max(mx[0], v.x), Math.max(mx[1], v.y)]; } });
    const f = a => a.map(v => +v.toFixed(2));
    return { cam: f(cam.position.toArray()), fov: cam.fov, aspect: +cam.aspect.toFixed(3), root: f(P.root.position.toArray()), scale: P.root.scale.x, worldY: [+ymin.toFixed(2), +ymax.toFixed(2)],
      screenTopPct: +((1 - (mx[1] * 0.5 + 0.5)) * 100).toFixed(1), screenBottomPct: +((1 - (mn[1] * 0.5 + 0.5)) * 100).toFixed(1), xPct: [+((mn[0] * 0.5 + 0.5) * 100).toFixed(1), +((mx[0] * 0.5 + 0.5) * 100).toFixed(1)] }; }, [t, who]);
  console.log(JSON.stringify(r)); await br.close(); srv.close();
})();
