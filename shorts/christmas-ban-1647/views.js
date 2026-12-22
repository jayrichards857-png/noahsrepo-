// Renders views of the sets to image files: the picture for the 1652-style pamphlet.
// node views.js      (run once; then python3 prints.py cuts it into a woodcut)
const { chromium } = require('playwright'); const serve = require('./serve.js'); const fs = require('fs');
(async () => { const srv = await serve(__dirname, 8147); const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } }); p.on('pageerror', e => console.log('ERR', e.message)); p.on('console', m => { if (m.type() === 'error') console.log(m.text()); });
  await p.goto('http://localhost:8147/index.html?ao=0'); await p.waitForFunction('window.ready === true || !!window.initError', null, { timeout: 180000 }); console.log(await p.evaluate(() => window.initError || 'ready'));
  for (const [n, f, w, h] of [['xmas', 'print_x_raw.png', 1254, 1200]]) { const d = await p.evaluate(([n, w, h]) => window.renderView(n, w, h), [n, w, h]); fs.writeFileSync(f, Buffer.from(d.split(',')[1], 'base64')); console.log(f); }
  await b.close(); srv.close(); })();
