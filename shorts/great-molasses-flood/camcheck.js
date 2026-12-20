// prints camera positions that fall inside the El deck box
const { chromium } = require('playwright'); const serve = require('./serve.js');
(async () => { const port = 8240; const srv = await serve(__dirname, port); const br = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await br.newPage({ viewport: { width: 270, height: 480 } }); p.on('pageerror', e => console.log('ERR', e.message)); await p.goto(`http://localhost:${port}/index.html?ao=0`); await p.waitForFunction('window.ready === true || !!window.initError', null, { timeout: 180000 });
  const r = await p.evaluate(() => { const out = []; for (let f = 0; f < 1518; f++) { const t = f / 30; window.renderFrame(t); const c = window.DBG.camera.position; if (c.y > 5.3 && c.y < 7.0 && Math.abs(c.z) < 3.5 && Math.abs(c.x) < 120) out.push(t.toFixed(2) + ' ' + c.toArray().map(v => v.toFixed(2)).join(',')); } return out; });
  console.log(r.join('\n') || 'camera never inside the El deck'); await br.close(); srv.close(); })();
