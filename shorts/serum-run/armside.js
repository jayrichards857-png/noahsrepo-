const { chromium } = require('playwright'); const serve = require('./serve.js');
(async () => { const [t, ...names] = process.argv.slice(2); const srv = await serve(__dirname, 8156);
  const br = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await br.newPage({ viewport: { width: 270, height: 480 } }); await p.goto('http://localhost:8156/index.html?ao=0'); await p.waitForFunction('window.ready === true', null, { timeout: 180000 });
  const r = await p.evaluate(([t, names]) => { window.renderFrame(+t); const D = window.DBG; const V = D.camera.position.constructor; return names.map(n => { const P = D.C[n]; P.root.updateMatrixWorld(true);
    const f = o => o.getWorldPosition(new V()).toArray().map(v => +v.toFixed(2)); return n + ' root ' + f(P.root) + ' sh0 ' + f(P.arms[0].sh) + ' sh1 ' + f(P.arms[1].sh) + ' hand0 ' + P.arms[0].sh.localToWorld(new V(0, -0.6, 0)).toArray().map(v => +v.toFixed(2)) + ' hand1 ' + P.arms[1].sh.localToWorld(new V(0, -0.6, 0)).toArray().map(v => +v.toFixed(2)); }); }, [t, names]);
  console.log(r.join('\n')); await br.close(); srv.close(); })();
