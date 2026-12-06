const {chromium} = require('playwright');
const fs = require('fs');
const D = '/tmp/claude-0/s/277133981846/scratchpad/reel3/';
async function open() {
  const b = await chromium.launch();
  const p = await b.newPage({viewport: {width: 1080, height: 1920}});
  p.on('pageerror', e => console.error('PAGEERR', e.message));
  p.on('console', m => { if (m.type() !== 'log') console.error('CONSOLE', m.text()); });
  await p.setContent(fs.readFileSync(D + 'page.html', 'utf8'), {waitUntil: 'networkidle'});
  await p.evaluate(async () => {
    const fs_ = ["400 60px 'Tiro Devanagari Hindi'", "italic 400 60px 'Tiro Devanagari Hindi'", "500 60px Mukta", "600 60px Mukta", "700 60px Mukta", "600 60px 'Cormorant Garamond'"];
    for (const f of fs_) await document.fonts.load(f, 'देवता कितने हैं Part 2 Śākalya ½ ॐ');
    await document.fonts.ready;
  });
  await p.addScriptTag({path: D + 'data.js'});
  await p.addScriptTag({path: D + 'scene.js'});
  const ok = await p.evaluate(() => [document.fonts.check("400 60px 'Tiro Devanagari Hindi'", 'देव'), document.fonts.check("700 60px Mukta", 'देव'), window.ready]);
  if (!ok.every(Boolean)) throw new Error('fonts/scene not ready ' + ok);
  return {b, p};
}
module.exports = {open, D};
