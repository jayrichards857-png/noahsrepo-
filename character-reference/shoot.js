// node shoot.js <mode> <w> <h> <out.png>
const { chromium } = require('playwright'); const serve = require('./serve');
const [mode, w, h, out] = process.argv.slice(2);
(async () => {
  const srv = await serve(__dirname, +(process.env.PORT || 8124));
  const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage({ viewport: { width: +w, height: +h } });
  page.on('console', m => { if (m.type() === 'error') console.log('[page]', m.text()); });
  page.on('pageerror', e => console.log('[pageerror]', e.message));
  await page.goto(`http://localhost:${process.env.PORT || 8124}/index.html?mode=${mode}&w=${w}&h=${h}&${process.env.EXTRA || ''}`);
  await page.waitForFunction('window.ready === true', null, { timeout: 300000 });
  await page.screenshot({ path: out });
  await browser.close(); srv.close(); console.log('saved', out);
})();
