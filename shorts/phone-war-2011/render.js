// Render frames (or test stills) of the Short in headless Chromium.
// node render.js stills 1.0 8.8 ...        -> stills/t_<time>.jpg
// node render.js frames <workers> [ao]     -> frames/00001.jpg ...
const { chromium } = require('playwright'); const serve = require('./serve'); const fs = require('fs');
const [mode, ...rest] = process.argv.slice(2);
const PORT = +(process.env.PORT || 8123);
const ARGS = ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'];
async function openPage(browser, ao) {
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  page.on('console', m => { if (m.type() === 'error' || m.type() === 'warning') console.log('[page]', m.text()); });
  page.on('pageerror', e => console.log('[pageerror]', e.message));
  await page.goto(`http://localhost:${PORT}/index.html?ao=${ao}`);
  await page.waitForFunction('window.ready === true || !!window.initError', null, { timeout: 120000 });
  return page;
}
(async () => {
  const srv = await serve(__dirname, PORT);
  if (mode === 'stills') {
    fs.mkdirSync('stills', { recursive: true });
    const browser = await chromium.launch({ args: ARGS });
    const page = await openPage(browser, process.env.AO ?? '1');
    for (const t of rest) {
      await page.evaluate(t => window.renderFrame(t), parseFloat(t));
      await page.screenshot({ path: `stills/t_${t}.jpg`, type: 'jpeg', quality: 85 });
      console.log('still', t);
    }
    await browser.close();
  } else {
    const workers = parseInt(rest[0] || '4'), ao = rest[1] ?? '1';
    fs.mkdirSync('frames', { recursive: true });
    const total = Math.round(48.4 * 30), t0 = Date.now();
    let done = 0;
    await Promise.all(Array.from({ length: workers }, async (_, w) => {
      const browser = await chromium.launch({ args: ARGS });
      const page = await openPage(browser, ao);
      for (let i = w; i < total; i += workers) {
        const file = `frames/${String(i + 1).padStart(5, '0')}.jpg`;
        if (fs.existsSync(file)) { done++; continue; }
        await page.evaluate(t => window.renderFrame(t), i / 30);
        await page.screenshot({ path: file, type: 'jpeg', quality: 93 });
        if (++done % 60 === 0) console.log(`${done}/${total} frames, ${((Date.now() - t0) / 1000 / 60).toFixed(1)} min`);
      }
      await browser.close();
    }));
    console.log('all frames done in', ((Date.now() - t0) / 60000).toFixed(1), 'min');
  }
  srv.close();
})();
