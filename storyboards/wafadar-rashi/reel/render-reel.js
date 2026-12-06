// Renders player.html to a silent 1080x1920 30fps video and writes the sound-cue timeline.
// Usage: node render-reel.js            -> out/video.mp4 + out/timeline.json
//        node render-reel.js 12 20      -> only 12s..20s (preview)
const {chromium} = require('playwright');
const path = require('path');
const fs = require('fs');
const {spawn, execFileSync} = require('child_process');
const FPS = 30, WORKERS = 4;
const OUT = path.resolve(__dirname, 'out');
fs.mkdirSync(OUT, {recursive: true});

async function openPage(browser) {
  const p = await browser.newPage({viewport: {width: 540, height: 960}, deviceScaleFactor: 2});
  const errs = [];
  p.on('pageerror', e => errs.push(e.message));
  await p.goto('file://' + path.resolve(__dirname, 'player.html'), {waitUntil: 'networkidle'});
  await p.waitForSelector('body[data-ready="1"]', {timeout: 30000});
  p._errs = errs;
  return p;
}

(async () => {
  const browser = await chromium.launch();
  const p0 = await openPage(browser);
  const tl = await p0.evaluate(() => ({dur: DUR, events: EVENTS, silent: SILENT, reel: REEL,
    beats: BB.map(x => ({id: x.b.id, t0: x.t0, t1: x.t1, tr: x.tr}))}));
  fs.writeFileSync(path.join(OUT, 'timeline.json'), JSON.stringify(tl, null, 1));
  const a = process.argv[2] ? +process.argv[2] : 0;
  const b = process.argv[3] ? +process.argv[3] : tl.dur;
  const n = Math.round((b - a) * FPS);
  const per = Math.ceil(n / WORKERS);
  const pages = [p0];
  for (let k = 1; k < WORKERS; k++) pages.push(await openPage(browser));
  const t0 = Date.now();
  await Promise.all(pages.map(async (p, k) => {
    const from = k * per, to = Math.min(n, from + per);
    const seg = path.join(OUT, `seg${k}.mp4`);
    const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-',
      '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', '-r', String(FPS), seg], {stdio: ['pipe', 'inherit', 'inherit']});
    for (let f = from; f < to; f++) {
      await p.evaluate(t => renderAt(t), a + f / FPS);
      const buf = await p.screenshot({type: 'jpeg', quality: 92});
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
      if (k === 0 && f % 150 === 0) console.log(`worker0 ${f - from}/${to - from}  ${((Date.now() - t0) / 1000).toFixed(0)}s`);
    }
    ff.stdin.end();
    await new Promise(r => ff.on('close', r));
  }));
  const list = path.join(OUT, 'segs.txt');
  fs.writeFileSync(list, pages.map((_, k) => `file 'seg${k}.mp4'`).join('\n'));
  execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', list, '-c', 'copy', path.join(OUT, 'video.mp4')]);
  pages.forEach((p, k) => p._errs.length && console.log('errors', k, p._errs));
  console.log('frames', n, 'time', ((Date.now() - t0) / 1000).toFixed(0) + 's');
  await browser.close();
})();
