// Renders every frame in frames.html to ../frames/NN.jpg at 1080x1920.
// Usage: node render.js            (all frames)
//        node render.js f05,f06    (only these)
const {chromium} = require('playwright');
const path = require('path');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({viewport: {width: 1200, height: 1000}, deviceScaleFactor: 2});
  const errs = [];
  p.on('pageerror', e => errs.push(e.message));
  p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  await p.goto('file://' + path.resolve(__dirname, 'frames.html'), {waitUntil: 'networkidle'});
  await p.waitForSelector('body[data-ready="1"]', {timeout: 20000}).catch(() => {});
  const only = process.argv[2];
  const els = await p.$$('.f');
  for (const el of els) {
    const id = await el.getAttribute('id');
    if (only && !only.split(',').includes(id)) continue;
    await el.screenshot({path: path.resolve(__dirname, '../frames/' + id.slice(1) + '.jpg'), type: 'jpeg', quality: 84});
  }
  console.log('frames', els.length, 'errors', JSON.stringify(errs));
  await b.close();
})();
