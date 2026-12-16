// Interpenetration check: renders frames in order and tests every mesh of every visible character against every mesh of
// every other visible character and prop (oriented boxes, separating-axis test). Prints overlaps deeper than MIN metres.
const { chromium } = require('playwright'); const serve = require('./serve.js');
(async () => {
  const [a, b, step, MIN] = [Number(process.argv[2]), Number(process.argv[3]), Number(process.argv[4]), Number(process.argv[5] || 0.02)];
  const srv = await serve(__dirname, 8154);
  const br = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await br.newPage({ viewport: { width: 270, height: 480 } }); p.on('pageerror', e => console.log('ERR', e.message));
  await p.goto('http://localhost:8154/index.html?ao=0');
  await p.waitForFunction('window.ready === true || !!window.initError', null, { timeout: 180000 });
  await p.evaluate(() => {
    const D = window.DBG, V3 = D.camera.position.constructor;
    const ents = []; const named = new Set();
    for (const [k, P] of Object.entries(D.C)) { ents.push({ name: k, root: P.root, char: true }); named.add(P.root); }
    D.CROWD.forEach((P, i) => { if (!named.has(P.root)) { ents.push({ name: 'crowd' + i, root: P.root, char: true }); named.add(P.root); } });
    for (const [k, P] of [['k98b', D.k98b], ['k98c', D.k98c]]) if (!named.has(P.root)) ents.push({ name: k, root: P.root, char: true });
    ents.push({ name: 'CART', root: D.CART }, { name: 'TRUCK', root: D.TRUCK }, { name: 'BOAT', root: D.BOAT });
    D.PULKS.forEach((o, i) => ents.push({ name: 'PULK' + i, root: o })); D.FLAGS.forEach((o, i) => ents.push({ name: 'FLAG' + i, root: o, flag: true }));
    const shown = o => { for (let q = o; q; q = q.parent) if (!q.visible) return false; return true; };
    const obbs = root => { const out = []; root.updateMatrixWorld(true); root.traverse(o => { if (!o.isMesh || !shown(o)) return; const mats = Array.isArray(o.material) ? o.material : [o.material]; if (mats.every(m => m.visible === false || m.transparent && m.opacity < 0.05)) return;
      if (!o.geometry.boundingBox) o.geometry.computeBoundingBox(); const bb = o.geometry.boundingBox; const c = bb.getCenter(new V3()), h = bb.getSize(new V3()).multiplyScalar(0.5);
      const ax = [new V3(), new V3(), new V3()]; o.matrixWorld.extractBasis(ax[0], ax[1], ax[2]); const e = [h.x * ax[0].length(), h.y * ax[1].length(), h.z * ax[2].length()]; ax.forEach(v => v.normalize());
      out.push({ C: c.applyMatrix4(o.matrixWorld), ax, e, label: (o.parent && o.parent.name ? o.parent.name + '/' : '') + (o.name || o.geometry.type.replace('Geometry', '')) + '#' + o.id }); }); return out; };
    const sat = (A, B) => { const axes = [...A.ax, ...B.ax]; for (const u of A.ax) for (const v of B.ax) { const c = u.clone().cross(v); if (c.lengthSq() > 1e-6) axes.push(c.normalize()); }
      const d = B.C.clone().sub(A.C); let pen = Infinity; for (const L of axes) { const ra = A.e[0] * Math.abs(A.ax[0].dot(L)) + A.e[1] * Math.abs(A.ax[1].dot(L)) + A.e[2] * Math.abs(A.ax[2].dot(L));
        const rb = B.e[0] * Math.abs(B.ax[0].dot(L)) + B.e[1] * Math.abs(B.ax[1].dot(L)) + B.e[2] * Math.abs(B.ax[2].dot(L)); const q = ra + rb - Math.abs(d.dot(L)); if (q <= 0) return 0; pen = Math.min(pen, q); } return pen; };
    window.__clip = (t, MIN) => { window.renderFrame(t); const vis = ents.filter(x => shown(x.root)); const B3 = window.__B3 || (window.__B3 = D.camera.position.constructor);
      const boxes = vis.map(x => { const o = obbs(x.root); let mn = new V3(1e9, 1e9, 1e9), mx = new V3(-1e9, -1e9, -1e9); for (const q of o) for (let i = 0; i < 3; i++) { const r = q.e[0] * Math.abs(q.ax[0].getComponent(i)) + q.e[1] * Math.abs(q.ax[1].getComponent(i)) + q.e[2] * Math.abs(q.ax[2].getComponent(i)); mn.setComponent(i, Math.min(mn.getComponent(i), q.C.getComponent(i) - r)); mx.setComponent(i, Math.max(mx.getComponent(i), q.C.getComponent(i) + r)); } return { x, o, mn, mx }; });
      const hits = [];
      for (let i = 0; i < boxes.length; i++) for (let j = i + 1; j < boxes.length; j++) { const A = boxes[i], B = boxes[j]; if (!A.x.char && !B.x.char) continue;
        let sep = false; for (let k = 0; k < 3; k++) if (A.mx.getComponent(k) < B.mn.getComponent(k) || B.mx.getComponent(k) < A.mn.getComponent(k)) sep = true; if (sep) continue;
        let worst = 0, wl = ''; for (const qa of A.o) for (const qb of B.o) { const pn = sat(qa, qb); if (pn > worst) { worst = pn; wl = qa.label + ' x ' + qb.label; } }
        if (worst > MIN) hits.push(A.x.name + ' vs ' + B.x.name + ' ' + worst.toFixed(3) + ' (' + wl + ')'); }
      return hits; };
  });
  for (let t = a; t <= b + 1e-9; t += step) { const h = await p.evaluate(([t, m]) => window.__clip(t, m), [t, MIN]); if (h.length) console.log(t.toFixed(2), '|', h.join(' ; ')); }
  console.log('done'); await br.close(); srv.close();
})();
