const { chromium } = require('playwright'); const serve = require('./serve');
(async () => {
  const srv = await serve(__dirname, 8150); const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 3000, height: 1560 } });
  await p.goto('http://localhost:8150/sheet.html'); await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(300); await p.screenshot({ path: 'reference-sheet.png' }); await b.close(); srv.close(); console.log('sheet saved');
})();
