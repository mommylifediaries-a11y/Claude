const {open, D} = require('./boot');
(async () => {
  const ts = process.argv.slice(2).map(Number);
  const {b, p} = await open();
  fs = require('fs'); fs.mkdirSync(D + 'st', {recursive: true});
  for (const t of ts) {
    const u = await p.evaluate(t => { draw(t); return document.getElementById('c').toDataURL('image/jpeg', .9); }, t);
    fs.writeFileSync(D + `st/${t.toFixed(2)}.jpg`, Buffer.from(u.split(',')[1], 'base64'));
  }
  await b.close(); console.log('ok', ts.length);
})().catch(e => { console.error(e); process.exit(1); });
