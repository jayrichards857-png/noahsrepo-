// Camera clearance check: for each time, the distance from the camera to the nearest visible mesh (world bounding box).
// Prints times where the camera is closer than MIN metres to something (or inside it), with the mesh's parent name.
const { chromium } = require('playwright'); const serve = require('./serve.js');
(async () => {
  const [a, b, step, MIN] = [Number(process.argv[2]), Number(process.argv[3]), Number(process.argv[4]), Number(process.argv[5] || 0.35)];
  const srv = await serve(__dirname, 8157);
  const br = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await br.newPage({ viewport: { width: 270, height: 480 } }); p.on('pageerror', e => console.log('ERR', e.message));
  await p.goto('http://localhost:8157/index.html?ao=0');
  await p.waitForFunction('window.ready === true || !!window.initError', null, { timeout: 180000 });
  for (let t = a; t <= b + 1e-9; t += step) {
    const r = await p.evaluate(([t, MIN]) => { window.renderFrame(t); const D = window.DBG, cam = D.camera, V3 = cam.position.constructor, B3 = new V3().constructor;
      const c = cam.position; let best = 1e9, who = ''; const scene = (() => { let o = cam; while (o.parent) o = o.parent; return o; })();
      const root = D.S && Object.values(D.S)[0] && Object.values(D.S)[0].parent || scene;
      const shown = o => { for (let q = o; q; q = q.parent) if (!q.visible) return false; return true; };
      root.updateMatrixWorld(true);
      root.traverse(o => { if (!o.isMesh || !shown(o) || o.userData.noAO) return; const m = Array.isArray(o.material) ? o.material[0] : o.material; if (m && (m.transparent && m.opacity < 0.2)) return;
        if (!o.geometry.boundingBox) o.geometry.computeBoundingBox(); const bb = o.geometry.boundingBox; const mn = new V3(1e9, 1e9, 1e9), mx = new V3(-1e9, -1e9, -1e9);
        for (let i = 0; i < 8; i++) { const v = new V3(i & 1 ? bb.max.x : bb.min.x, i & 2 ? bb.max.y : bb.min.y, i & 4 ? bb.max.z : bb.min.z).applyMatrix4(o.matrixWorld); mn.min(v); mx.max(v); }
        if (mx.x - mn.x > 300 || mx.z - mn.z > 300) return;   // ground, sea and sky planes
        const dx = Math.max(mn.x - c.x, 0, c.x - mx.x), dy = Math.max(mn.y - c.y, 0, c.y - mx.y), dz = Math.max(mn.z - c.z, 0, c.z - mx.z), d = Math.hypot(dx, dy, dz);
        if (d < best) { best = d; let n = ''; for (let q = o; q && !n; q = q.parent) n = q.name; who = (n || o.geometry.type) + ' size ' + [mx.x - mn.x, mx.y - mn.y, mx.z - mn.z].map(v => v.toFixed(2)).join('x') + ' at ' + [mn.x + mx.x, mn.y + mx.y, mn.z + mx.z].map(v => (v / 2).toFixed(2)).join(','); } });
      return best < MIN ? 'cam ' + [c.x, c.y, c.z].map(v => v.toFixed(2)).join(',') + ' nearest ' + best.toFixed(2) + ' ' + who : ''; }, [t, MIN]);
    if (r) console.log(t.toFixed(2), r);
  }
  console.log('done'); await br.close(); srv.close();
})();
