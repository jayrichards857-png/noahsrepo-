// Interpenetration check for this Short (people, horses, vehicles, props). Renders frames in order and tests every mesh of every visible character
// against every other visible character, every prop, and every set mesh near a character (oriented boxes, separating-axis
// test). Prints overlaps deeper than MIN metres.  node clipcheck2.js t0 t1 step [MIN]
const { chromium } = require('playwright'); const serve = require('./serve.js');
(async () => {
  const [a, b, step, MIN] = [Number(process.argv[2]), Number(process.argv[3]), Number(process.argv[4]), Number(process.argv[5] || 0.02)];
  const port = 8200 + process.pid % 700;
  const srv = await serve(__dirname, port);
  const br = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await br.newPage({ viewport: { width: 270, height: 480 } }); p.on('pageerror', e => console.log('ERR', e.message));
  await p.goto(`http://localhost:${port}/index.html?ao=0&bake=0&cr=1`);
  await p.waitForFunction('window.ready === true || !!window.initError', null, { timeout: 180000 });
  await p.evaluate(() => {
    const D = window.DBG, V3 = D.camera.position.constructor;
    const ents = [];
    for (const [k, P] of Object.entries(D.C)) ents.push({ name: k, root: P.root, char: true });
    for (const [k, o] of Object.entries(D.PROPS)) { const F = []; o.traverse(q => { if (q.name === 'dfig') F.push(q); }); if (F.length) F.forEach((q, i) => ents.push({ name: k + '.' + i, root: q, fig: true, char: true })); else ents.push({ name: k, root: o, mover: true, char: true }); }
    for (const [k, g] of Object.entries(D.S.slots)) ents.push({ name: 'slot_' + k, root: g, mover: true, slot: true });
    for (const [k, r] of Object.entries(D.ANIMALS)) ents.push({ name: k, root: r, char: true });
    const shown = o => { for (let q = o; q; q = q.parent) if (!q.visible) return false; return true; };
    const obb = o => { if (!o.geometry.boundingBox) o.geometry.computeBoundingBox(); const bb = o.geometry.boundingBox; const c = bb.getCenter(new V3()), h = bb.getSize(new V3()).multiplyScalar(0.5);
      const ax = [new V3(), new V3(), new V3()]; o.matrixWorld.extractBasis(ax[0], ax[1], ax[2]); const e = [h.x * ax[0].length(), h.y * ax[1].length(), h.z * ax[2].length()]; ax.forEach(v => v.normalize());
      return { C: c.applyMatrix4(o.matrixWorld), ax, e, label: (o.parent && o.parent.name ? o.parent.name + '/' : '') + (o.name || o.geometry.type.replace('Geometry', '')) + '#' + o.id }; };
    const solid = o => { if (!o.isMesh || o.name === 'dfig' || o.isInstancedMesh || o.userData.noClip || !shown(o)) return false; const mats = Array.isArray(o.material) ? o.material : [o.material]; return !mats.some(m => m.side === 1) && !mats.every(m => m.visible === false || m.transparent && m.opacity < 0.05); };
    const T0 = new V3(), T1 = new V3(), T2 = new V3(), T3 = new V3(); const figO = o => { o.updateWorldMatrix(true, false); const g = o.geometry.userData, w = o.morphTargetInfluences, s = 1 - w.reduce((a, b) => a + b, 0), n = g.cr.length / 12, out = []; const get = (j, v) => { let x = g.cr[j] * s, y = g.cr[j + 1] * s, z = g.cr[j + 2] * s; for (let m = 0; m < w.length; m++) if (w[m]) { const q = g.crm[m]; x += q[j] * w[m]; y += q[j + 1] * w[m]; z += q[j + 2] * w[m]; } return v.set(x, y, z).applyMatrix4(o.matrixWorld); };
      for (let i = 0; i < n; i++) { get(i * 12, T0); get(i * 12 + 3, T1).sub(T0); get(i * 12 + 6, T2).sub(T0); get(i * 12 + 9, T3).sub(T0); const e = [T1.length() / 2, T2.length() / 2, T3.length() / 2]; if (Math.max(...e) < 0.03) continue; out.push({ C: T0.clone().addScaledVector(T1, 0.5).addScaledVector(T2, 0.5).addScaledVector(T3, 0.5), ax: [T1.clone().normalize(), T2.clone().normalize(), T3.clone().normalize()], e, r: Math.hypot(...e), label: 'part' + i }); } return out; };
    const obbs = root => { if (root.name === 'dfig') return figO(root); const out = []; root.updateMatrixWorld(true); root.traverse(o => { if (solid(o)) out.push(obb(o)); }); return out; };
    const sat = (A, B) => { const ra0 = A.r || (A.r = Math.hypot(...A.e)), rb0 = B.r || (B.r = Math.hypot(...B.e)); if (A.C.distanceToSquared(B.C) > (ra0 + rb0) ** 2) return 0; const axes = [...A.ax, ...B.ax]; for (const u of A.ax) for (const v of B.ax) { const c = u.clone().cross(v); if (c.lengthSq() > 1e-6) axes.push(c.normalize()); }
      const d = B.C.clone().sub(A.C); let pen = Infinity; for (const L of axes) { const ra = A.e[0] * Math.abs(A.ax[0].dot(L)) + A.e[1] * Math.abs(A.ax[1].dot(L)) + A.e[2] * Math.abs(A.ax[2].dot(L));
        const rb = B.e[0] * Math.abs(B.ax[0].dot(L)) + B.e[1] * Math.abs(B.ax[1].dot(L)) + B.e[2] * Math.abs(B.ax[2].dot(L)); const q = ra + rb - Math.abs(d.dot(L)); if (q <= 0) return 0; pen = Math.min(pen, q); } return pen; };
    const aabb = o => { let mn = new V3(1e9, 1e9, 1e9), mx = new V3(-1e9, -1e9, -1e9); for (const q of o) for (let i = 0; i < 3; i++) { const r = q.e[0] * Math.abs(q.ax[0].getComponent(i)) + q.e[1] * Math.abs(q.ax[1].getComponent(i)) + q.e[2] * Math.abs(q.ax[2].getComponent(i)); mn.setComponent(i, Math.min(mn.getComponent(i), q.C.getComponent(i) - r)); mx.setComponent(i, Math.max(mx.getComponent(i), q.C.getComponent(i) + r)); } return [mn, mx]; };
    window.__clip = (t, MIN) => { D.renderer.render = () => {}; window.renderFrame(t); const vis = ents.filter(x => shown(x.root));
      const boxes = vis.map(x => { const o = obbs(x.root); const [mn, mx] = aabb(o); return { x, o, mn, mx }; });
      // set meshes near any visible character
      const chars = boxes.filter(B => B.x.char && B.o.length);
      const slotSet = new Set(); for (const g of Object.values(D.S.slots)) g.traverse(o => slotSet.add(o));
      const NEARF = boxes.filter(B => B.x.fig); void NEARF; const movers = boxes.filter(B => (B.x.char || B.x.mover) && B.o.length);
      for (const k of ['root']) { if (!D.S[k].visible) continue; D.S[k].updateMatrixWorld(true); D.S[k].traverse(o => { if (slotSet.has(o) || !solid(o)) return; if (!o.geometry.boundingSphere) o.geometry.computeBoundingSphere();
        const bs = o.geometry.boundingSphere, c = bs.center.clone().applyMatrix4(o.matrixWorld), r = bs.radius * o.matrixWorld.getMaxScaleOnAxis(); if (r > 150) return;
        if (!movers.some(B => c.x > B.mn.x - r && c.x < B.mx.x + r && c.y > B.mn.y - r && c.y < B.mx.y + r && c.z > B.mn.z - r && c.z < B.mx.z + r)) return;
        const q = obb(o); q.label += '@' + [q.C.x, q.C.y, q.C.z].map(v => v.toFixed(2)) + 'e' + q.e.map(v => v.toFixed(2)); const [mn, mx] = aabb([q]); boxes.push({ x: { name: k + ':' + q.label }, o: [q], mn, mx }); }); }
      const M4 = new D.camera.matrixWorld.constructor(), P3 = new V3(), Q = new D.camera.quaternion.constructor(), SC = new V3();
      D.S.root.traverse(o => { if (!o.isInstancedMesh || !o.userData.clipInst || !shown(o)) return; const ci = o.userData.clipInst;
        for (let i = 0; i < o.count; i++) { o.getMatrixAt(i, M4); M4.premultiply(o.matrixWorld); M4.decompose(P3, Q, SC); if (SC.y < 0.5) continue;
          const C = ci.kind === 'drum' ? P3.clone().add(new V3(0, ci.h / 2, 0)) : P3.clone().add(new V3(0, ci.sy / 2, 0)); const e = ci.kind === 'drum' ? [ci.r * 0.86, ci.h / 2, ci.r * 0.86] : [ci.sx / 2, ci.sy / 2, ci.sz / 2];
          if (!movers.some(B => C.x > B.mn.x - 1 && C.x < B.mx.x + 1 && C.y > B.mn.y - 1 && C.y < B.mx.y + 1 && C.z > B.mn.z - 1 && C.z < B.mx.z + 1)) continue;
          const q = { C, ax: [new V3(1, 0, 0), new V3(0, 1, 0), new V3(0, 0, 1)], e, label: ci.kind + '#' + i }; boxes.push({ x: { name: 'inst:' + ci.kind }, o: [q], mn: C.clone().sub(new V3(...e)), mx: C.clone().add(new V3(...e)) }); } });
      const hits = [];
      for (let i = 0; i < boxes.length; i++) for (let j = i + 1; j < boxes.length; j++) { const A = boxes[i], B = boxes[j]; if (!A.x.char && !B.x.char && !A.x.mover && !B.x.mover) continue; if (A.x.mover && B.x.mover && !A.x.char && !B.x.char && !(A.x.slot || B.x.slot)) continue;
        let sep = false; for (let k = 0; k < 3; k++) if (A.mx.getComponent(k) < B.mn.getComponent(k) || B.mx.getComponent(k) < A.mn.getComponent(k)) sep = true; if (sep) continue;
        let worst = 0, wl = ''; for (const qa of A.o) for (const qb of B.o) { const pn = sat(qa, qb); if (pn > worst) { worst = pn; wl = qa.label + ' x ' + qb.label; } }
        if (worst > MIN) hits.push(A.x.name + ' vs ' + B.x.name + ' ' + worst.toFixed(3) + ' (' + wl + ')'); }
      return hits; };
  });
  for (let t = a; t <= b + 1e-9; t += step) { const h = await p.evaluate(([t, m]) => window.__clip(t, m), [t, MIN]); if (h.length) console.log(t.toFixed(2), '|', h.join(' ; ')); }
  console.log('done'); await br.close(); srv.close();
})();
