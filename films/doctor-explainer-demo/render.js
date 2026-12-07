// Renders index.html + film.js to out/frames.mp4 (silent) and out/cues.json.
// Usage: node render.js            full film at 30 fps
//        node render.js stills 2.5,6,30   just those moments to out/still-*.jpg
const {chromium} = require('playwright');
const {spawn} = require('child_process');
const fs = require('fs'), path = require('path');
const FPS = 30, OUT = path.resolve(__dirname, 'out');
(async () => {
  fs.mkdirSync(OUT, {recursive: true});
  const b = await chromium.launch();
  const p = await b.newPage({viewport: {width: 1080, height: 1920}, deviceScaleFactor: 1});
  const errs = [];
  p.on('pageerror', e => errs.push(e.message));
  p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  await p.goto('file://' + path.resolve(__dirname, 'index.html'));
  await p.waitForSelector('body[data-ready="1"]', {timeout: 30000});
  const canvas = await p.$('#c');
  if (process.argv[2] === 'stills') {
    for (const s of process.argv[3].split(',')) {
      await p.evaluate(async t => { await prepare(t); drawFrame(t); }, +s);
      await canvas.screenshot({path: `${OUT}/still-${s}.jpg`, type: 'jpeg', quality: 85});
    }
  } else {
    const dur = await p.evaluate(() => DUR);
    fs.writeFileSync(`${OUT}/cues.json`, JSON.stringify(await p.evaluate(() => cues())));
    const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', String(FPS), '-i', '-',
      '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', `${OUT}/frames.mp4`], {stdio: ['pipe', 'inherit', 'inherit']});
    const n = Math.round(dur * FPS);
    for (let f = 0; f < n; f++) {
      await p.evaluate(async t => { await prepare(t); drawFrame(t); }, f / FPS);
      const buf = await canvas.screenshot({type: 'jpeg', quality: 92});
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
      if (f % 300 === 0) console.log('frame', f, '/', n);
    }
    ff.stdin.end(); await new Promise(r => ff.on('close', r));
  }
  console.log('errors', JSON.stringify(errs));
  await b.close();
})();
