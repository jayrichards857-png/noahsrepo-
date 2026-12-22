// Z-fighting check: finds pairs of visible faces that lie in the same plane, face the same way and overlap (the flicker
// you get when two surfaces are coplanar). Faces come from box, plane, circle and cylinder-cap geometry.
// node zcheck.js t1 t2 ...   (one time per shot is enough; only faces within 120 m of the camera are tested)
const { chromium } = require('playwright'); const serve = require('./serve.js');
(async () => {
  const times = process.argv.slice(2).map(Number);
  const port = 9000 + process.pid % 600;
  const srv = await serve(__dirname, port);
  const br = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await br.newPage({ viewport: { width: 270, height: 480 } }); p.on('pageerror', e => console.log('ERR', e.message));
  await p.goto(`http://localhost:${port}/index.html?ao=0&bake=0`);
  await p.waitForFunction('window.ready === true || !!window.initError', null, { timeout: 180000 });
  await p.evaluate(() => {
    const D = window.DBG, V3 = D.camera.position.constructor;
    const shown = o => { for (let q = o; q; q = q.parent) if (!q.visible) return false; return true; };
    const faces = o => { const g = o.geometry, pr = g.parameters || {}, t = g.type, out = [];
      const add = (c, n, u, v, hu, hv) => out.push({ c, n, u, v, hu, hv });
      if (t === 'BoxGeometry') { const [w, h, d] = [pr.width / 2, pr.height / 2, pr.depth / 2];
        add(V(w, 0, 0), V(1, 0, 0), V(0, 1, 0), V(0, 0, 1), h, d); add(V(-w, 0, 0), V(-1, 0, 0), V(0, 1, 0), V(0, 0, 1), h, d);
        add(V(0, h, 0), V(0, 1, 0), V(1, 0, 0), V(0, 0, 1), w, d); add(V(0, -h, 0), V(0, -1, 0), V(1, 0, 0), V(0, 0, 1), w, d);
        add(V(0, 0, d), V(0, 0, 1), V(1, 0, 0), V(0, 1, 0), w, h); add(V(0, 0, -d), V(0, 0, -1), V(1, 0, 0), V(0, 1, 0), w, h); }
      else if (t === 'PlaneGeometry') add(V(0, 0, 0), V(0, 0, 1), V(1, 0, 0), V(0, 1, 0), pr.width / 2, pr.height / 2);
      else if (t === 'CircleGeometry') add(V(0, 0, 0), V(0, 0, 1), V(1, 0, 0), V(0, 1, 0), pr.radius * 0.7, pr.radius * 0.7);
      else if (t === 'CylinderGeometry' && !pr.openEnded) { const h = pr.height / 2; if (pr.radiusTop > 0.001) add(V(0, h, 0), V(0, 1, 0), V(1, 0, 0), V(0, 0, 1), pr.radiusTop * 0.7, pr.radiusTop * 0.7); if (pr.radiusBottom > 0.001) add(V(0, -h, 0), V(0, -1, 0), V(1, 0, 0), V(0, 0, 1), pr.radiusBottom * 0.7, pr.radiusBottom * 0.7); }
      else return null;
      // geometry may have been rotated/translated after creation (rotateX etc.): those leave parameters unchanged, so compare
      // the bounding box with the parametric one and skip the mesh when they differ (it is checked by eye instead)
      if (!g.boundingBox) g.computeBoundingBox(); const bb = g.boundingBox, sz = bb.getSize(new V3()), ctr = bb.getCenter(new V3());
      let exp = null; if (t === 'BoxGeometry') exp = new V3(pr.width, pr.height, pr.depth); else if (t === 'PlaneGeometry') exp = new V3(pr.width, pr.height, 0); else if (t === 'CylinderGeometry') { const r = Math.max(pr.radiusTop, pr.radiusBottom); exp = new V3(2 * r, pr.height, 2 * r); } else { exp = new V3(2 * pr.radius, 2 * pr.radius, 0); }
      const R = new D.camera.matrixWorld.constructor();
      if (sz.distanceTo(exp) > 0.01 * Math.max(1, exp.length()) || ctr.length() > 0.005) { // try the four common pre-rotations
        const tries = [['x', Math.PI / 2], ['x', -Math.PI / 2], ['z', Math.PI / 2], ['y', Math.PI / 2]]; let ok = null;
        for (const [ax, a] of tries) { const m = ax === 'x' ? R.clone().makeRotationX(a) : ax === 'y' ? R.clone().makeRotationY(a) : R.clone().makeRotationZ(a); const e2 = exp.clone().applyMatrix4(m); e2.set(Math.abs(e2.x), Math.abs(e2.y), Math.abs(e2.z)); if (e2.distanceTo(sz) < 0.01 * Math.max(1, exp.length())) { ok = m; break; } }
        if (!ok) return null; for (const f of out) { f.c.applyMatrix4(ok).add(ctr); f.n.applyMatrix4(ok); f.u.applyMatrix4(ok); f.v.applyMatrix4(ok); } }
      const mw = o.matrixWorld, nm = new D.camera.matrixWorld.constructor().extractRotation(mw), sc = new V3().setFromMatrixScale(mw);
      return out.map(f => { const c = f.c.clone().applyMatrix4(mw); const u = f.u.clone().applyMatrix4(nm), v = f.v.clone().applyMatrix4(nm);
        const su = f.u.clone().multiply(sc).length(), sv = f.v.clone().multiply(sc).length();
        return { c, n: f.n.clone().applyMatrix4(nm).normalize(), u: u.normalize(), v: v.normalize(), hu: f.hu * su, hv: f.hv * sv }; }); };
    function V(x, y, z) { return new V3(x, y, z); }
    const label = o => { const n = []; for (let q = o; q && n.length < 3; q = q.parent) if (q.name) n.push(q.name); return (n.join('<') || '') + ':' + o.geometry.type.replace('Geometry', '') + '#' + o.id + '@' + o.getWorldPosition(new V3()).toArray().map(x => x.toFixed(2)).join(','); };
    window.__z = t => { window.renderFrame(t); D.scene.updateMatrixWorld(true); const cp = D.camera.position; const F = [];
      D.scene.traverse(o => { if (!o.isMesh || o.isInstancedMesh || o.isSprite || !shown(o)) return; const mats = Array.isArray(o.material) ? o.material : [o.material]; if (mats.every(m => !m.visible || (m.transparent && m.opacity < 0.02))) return;
        if (o.getWorldPosition(new V3()).distanceTo(cp) > 120 && !(o.geometry.parameters && (o.geometry.parameters.width > 60 || o.geometry.parameters.depth > 60))) return;
        const fs = faces(o); if (!fs) return; const dbl = mats.some(m => m.side === 2); for (const f of fs) { if (f.hu * f.hv < 1e-5) continue; F.push({ ...f, o, dbl }); if (dbl) F.push({ ...f, n: f.n.clone().negate(), o, dbl }); } });
      const bk = new Map(); const key = (n, d) => [Math.round(n.x * 50), Math.round(n.y * 50), Math.round(n.z * 50), Math.round(d * 500)].join(',');
      for (const f of F) { const d = f.n.dot(f.c); for (const dd of [-1, 0, 1]) { const k = key(f.n, d + dd / 500); if (!bk.has(k)) bk.set(k, []); if (dd === 0) bk.get(k).push(f); } }
      const agg = new Map();
      for (const f of F) { const d = f.n.dot(f.c); for (const dd of [-1, 0, 1]) { const L = bk.get(key(f.n, d + dd / 500)); if (!L) continue; for (const g of L) { if (g === f || g.o === f.o || f.o.id > g.o.id) continue;
        if (f.n.dot(g.n) < 0.999 || Math.abs(g.n.dot(g.c) - d) > 0.002 || f.n.dot(cp.clone().sub(f.c)) <= 0) continue;
        // 2D overlap of two rectangles in the plane (separating axis on u/v of both)
        const ax = [f.u, f.v, g.u, g.v]; let over = Infinity; const dc = g.c.clone().sub(f.c);
        for (const a of ax) { const rf = f.hu * Math.abs(f.u.dot(a)) + f.hv * Math.abs(f.v.dot(a)), rg = g.hu * Math.abs(g.u.dot(a)) + g.hv * Math.abs(g.v.dot(a)); const q = rf + rg - Math.abs(dc.dot(a)); if (q <= 0.002) { over = 0; break; } over = Math.min(over, q); }
        if (over > 0.004) { const mA = Array.isArray(f.o.material) ? f.o.material[2] : f.o.material, mB = Array.isArray(g.o.material) ? g.o.material[2] : g.o.material; const cA = mA.color, cB = mB.color; const same = mA.map === mB.map && Math.hypot(cA.r - cB.r, cA.g - cB.g, cA.b - cB.b) < 0.035; if (!same) { const nm = q => { for (let z = q; z; z = z.parent) if (z.name) return z.name; return '?'; }; const kk = nm(f.o) + ' ' + cA.getHexString() + (mA.map ? '+map' : '') + ' == ' + nm(g.o) + ' ' + cB.getHexString() + (mB.map ? '+map' : ''); const e = agg.get(kk) || { n: 0, over: 0 }; e.n++; if (over > e.over) { e.over = over; e.pt = f.o.getWorldPosition(new V3()).toArray().map(x => x.toFixed(2)).join(',') + ' | ' + g.o.getWorldPosition(new V3()).toArray().map(x => x.toFixed(2)).join(','); e.nn = [f.n.x, f.n.y, f.n.z].map(x => x.toFixed(1)).join(','); } agg.set(kk, e); } } } } }
      return [...agg].map(([k, e]) => k + ' n=' + e.n + ' over=' + e.over.toFixed(3) + ' n(' + e.nn + ') ' + e.pt); };
  });
  for (const t of times) { const h = await p.evaluate(t => window.__z(t), t); console.log('t=' + t, h.length ? '\n  ' + h.join('\n  ') : 'clean'); }
  await br.close(); srv.close();
})();
