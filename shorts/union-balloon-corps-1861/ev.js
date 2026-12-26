const { chromium } = require('playwright'); const serve = require('./serve.js'); const fs = require('fs');
(async () => {
  const srv = await serve(__dirname, 8145);
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.goto('http://localhost:8145/index.html?ao=0');
  for (let i = 0; i < 90; i++) { const r = await p.evaluate(() => [window.ready, window.initError]); if (r[0] || r[1]) break; await p.waitForTimeout(1000); }
  const ev = await p.evaluate(() => window.overlayEvents());
  fs.writeFileSync('events.json', JSON.stringify(ev)); fs.writeFileSync('morse.json', JSON.stringify(await p.evaluate(() => window.MORSE))); console.log(ev.length, 'events');
  await b.close(); srv.close();
})();
