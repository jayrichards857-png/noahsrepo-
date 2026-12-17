// node face.js t who idx dist name : render a close-up of a character's face (from straight in front)
const { chromium } = require('playwright'); const serve = require('./serve.js');
(async () => {
  const [t, who, idx, dist, name] = process.argv.slice(2);
  const srv = await serve(__dirname, 8152);
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } }); p.on('pageerror', e => console.log('ERR', e.message));
  await p.goto('http://localhost:8152/index.html?ao=0'); await p.waitForFunction('window.ready === true');
  await p.evaluate(([t, who, idx, dist]) => { window.CAM = null; window.renderFrame(+t); const D = window.DBG; const P = idx === '-' ? D[who] : D[who][+idx];
    P.head.updateMatrixWorld(true); const h = P.head.localToWorld(P.head.position.clone().set(0, 0.25, 0)); const f = P.head.localToWorld(P.head.position.clone().set(0, 0.25, 1)).sub(h).normalize();
    window.CAM = [[h.x + f.x * +dist, h.y + f.y * +dist + 0.1, h.z + f.z * +dist], [h.x, h.y, h.z], 30]; window.renderFrame(+t); }, [t, who, idx, dist]);
  await p.screenshot({ path: `stills/p_${name}.jpg`, type: 'jpeg', quality: 80 }); await b.close(); srv.close();
})();
