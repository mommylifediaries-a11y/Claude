// Check the player: node snap.js out.jpg t1 t2 ...  -> contact sheet of those moments, plus timing report
const {chromium} = require('playwright');
const path = require('path');
const {execFileSync} = require('child_process');
(async () => {
  const [out, ...ts] = process.argv.slice(2);
  const b = await chromium.launch();
  const p = await b.newPage({viewport: {width: 540, height: 960}, deviceScaleFactor: 1});
  const errs = [];
  p.on('pageerror', e => errs.push(e.message));
  p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  await p.goto('file://' + path.resolve(__dirname, 'player.html'), {waitUntil: 'networkidle'});
  await p.waitForSelector('body[data-ready="1"]', {timeout: 30000});
  const info = await p.evaluate(() => ({dur: DUR, mism: MISMATCH, left: WORDS_LEFT,
    beats: BB.map(x => [x.b.id, +x.t0.toFixed(2), x.tr])}));
  console.log(JSON.stringify(info));
  console.log('errors', JSON.stringify(errs));
  const files = [];
  for (const [k, t] of ts.entries()) {
    await p.evaluate(t => renderAt(t), +t);
    const f = `/tmp/claude-0/s/257683006003/scratchpad/snap_${k}.jpg`;
    await p.screenshot({path: f, type: 'jpeg', quality: 80});
    files.push(f);
  }
  await b.close();
  if (files.length) execFileSync('ffmpeg', ['-y', '-loglevel', 'error', ...files.flatMap(f => ['-i', f]),
    '-filter_complex', `${files.map((_, i) => `[${i}]scale=270:480[v${i}]`).join(';')};${files.map((_, i) => `[v${i}]`).join('')}hstack=inputs=${files.length}`, out]);
})();
