const {open, D} = require('./boot');
const {spawn} = require('child_process');
(async () => {
  const [a, b, out] = [Number(process.argv[2]), Number(process.argv[3]), process.argv[4]];
  const {b: br, p} = await open();
  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', '30', '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', out], {stdio: ['pipe', 'inherit', 'inherit']});
  for (let f = a; f < b; f++) {
    const u = await p.evaluate(t => { draw(t); return document.getElementById('c').toDataURL('image/jpeg', .96); }, f / 30);
    const buf = Buffer.from(u.slice(23), 'base64');
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if (f % 300 === 0) console.log(out, f);
  }
  ff.stdin.end(); await new Promise(r => ff.on('close', r)); await br.close();
})().catch(e => { console.error(e); process.exit(1); });
