// Renders views of the sets to image files: two police-style portraits and the homecoming photograph.
// node views.js      (run once; then python3 prints.py tones them)
const { chromium } = require('playwright'); const serve = require('./serve.js'); const fs = require('fs');
(async () => { const srv = await serve(__dirname, 8147); const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } }); p.on('pageerror', e => console.log('ERR', e.message)); p.on('console', m => { if (m.type() === 'error') console.log(m.text()); });
  await p.goto('http://localhost:8147/index.html?ao=0'); await p.waitForFunction('window.ready === true || !!window.initError', null, { timeout: 180000 }); console.log(await p.evaluate(() => window.initError || 'ready'));
  for (const [n, f, w, h] of [['mug0', 'mug0_raw.png', 732, 1000], ['mug1', 'mug1_raw.png', 732, 1000], ['album', 'album_raw.png', 1160, 1160]]) { const d = await p.evaluate(([n, w, h]) => window.renderView(n, w, h), [n, w, h]); fs.writeFileSync(f, Buffer.from(d.split(',')[1], 'base64')); console.log(f); }
  await b.close(); srv.close(); })();
