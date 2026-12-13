// node probe.js '<json [[t, [cx,cy,cz], [tx,ty,tz], fov, name], ...]>'  -> stills/p_<name>.jpg (camera override)
const { chromium } = require('playwright'); const serve = require('./serve.js'); const fs = require('fs');
(async () => {
  const jobs = JSON.parse(process.argv[2]); fs.mkdirSync('stills', { recursive: true });
  const srv = await serve(__dirname, 8151);
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } }); p.on('pageerror', e => console.log('ERR', e.message)); p.on('console', m => { if (m.type() === 'error') console.log('CONSOLE', m.text().slice(0, 300)); });
  await p.goto('http://localhost:8151/index.html?ao=' + (process.env.AO || '0'));
  await p.waitForFunction('window.ready === true || !!window.initError', null, { timeout: 180000 });
  const ie = await p.evaluate(() => window.initError); if (ie) { console.log('INIT', ie); process.exit(1); }
  for (const [t, c, g, f, name] of jobs) {
    await p.evaluate(([c, g, f]) => { window.CAM = c ? [c, g, f] : null; }, [c, g, f]);
    await p.evaluate(t => window.renderFrame(t), t);
    await p.screenshot({ path: `stills/p_${name}.jpg`, type: 'jpeg', quality: 80 });
  }
  await b.close(); srv.close();
})();
