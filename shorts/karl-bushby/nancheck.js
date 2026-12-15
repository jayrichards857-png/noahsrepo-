// renders frames in order and reports the first frame where any object's transform holds NaN
const { chromium } = require('playwright'); const serve = require('./serve.js');
(async () => {
  const [a, b, step] = process.argv.slice(2).map(Number);
  const srv = await serve(__dirname, 8152);
  const br = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await br.newPage({ viewport: { width: 270, height: 480 } }); p.on('pageerror', e => console.log('ERR', e.message));
  await p.goto('http://localhost:8152/index.html?ao=0');
  await p.waitForFunction('window.ready === true || !!window.initError', null, { timeout: 180000 });
  let hits = 0;
  for (let t = a; t <= b && hits < 8; t += step) {
    const r = await p.evaluate(t => { window.renderFrame(t); const out = []; const sc = window.DBG.camera.parent || null;
      const names = new Map(); for (const [k, P] of Object.entries(window.DBG.C)) names.set(P.root, k); window.DBG.CROWD.forEach((P, i) => names.set(P.root, 'crowd' + i));
      for (const [root, nm] of names) root.traverse(o => { const v = [o.position.x, o.position.y, o.position.z, o.rotation.x, o.rotation.y, o.rotation.z, o.scale.x]; if (v.some(Number.isNaN)) out.push(nm + ':' + (o.name || o.type)); });
      return [...new Set(out)].slice(0, 6); }, t);
    if (r.length) { console.log(t.toFixed(3), r.join(' ')); hits++; }
  }
  console.log('done'); await br.close(); srv.close();
})();
