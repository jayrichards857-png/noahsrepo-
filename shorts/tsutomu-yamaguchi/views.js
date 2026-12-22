// Renders views of the sets to image files: what is seen through the windows, and the two archive-style prints.
// node views.js      (run once; then python3 prints.py turns the prints sepia)
const { chromium } = require('playwright'); const serve = require('./serve.js'); const fs = require('fs');
(async () => { const srv = await serve(__dirname, 8147); const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } }); p.on('pageerror', e => console.log('ERR', e.message)); p.on('console', m => { if (m.type() === 'error') console.log(m.text()); });
  await p.goto('http://localhost:8147/index.html?ao=0'); await p.waitForFunction('window.ready === true || !!window.initError', null, { timeout: 180000 }); console.log(await p.evaluate(() => window.initError || 'ready'));
  for (const [n, f, w, h] of [['naga', 'view_naga.jpg', 1600, 900], ['smoke', 'view_smoke.jpg', 1600, 900], ['modern', 'view_modern.jpg', 1600, 900], ['ph', 'print_h_raw.jpg', 816, 960], ['pn', 'print_n_raw.jpg', 816, 960]]) { const d = await p.evaluate(([n, w, h]) => window.renderView(n, w, h), [n, w, h]); fs.writeFileSync(f, Buffer.from(d.split(',')[1], 'base64')); console.log(f); }
  await b.close(); srv.close(); })();
