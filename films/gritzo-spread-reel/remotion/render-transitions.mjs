// node render-transitions.mjs <public dir> <manifest.json> <out.mp4>
import {bundle} from '@remotion/bundler';
import {renderMedia, selectComposition} from '@remotion/renderer';
import fs from 'fs'; import path from 'path';
const [pub, man, out] = process.argv.slice(2);
const props = JSON.parse(fs.readFileSync(man, 'utf8'));
const serveUrl = await bundle({entryPoint: path.resolve('src/index.jsx'), publicDir: path.resolve(pub)});
const browserExecutable = process.env.REMOTION_CHROME || null;
const comp = await selectComposition({serveUrl, id: 'Transitions', inputProps: props, browserExecutable});
await renderMedia({serveUrl, composition: comp, codec: 'h264', crf: 12, outputLocation: out,
  inputProps: props, browserExecutable, concurrency: 4, imageFormat: 'jpeg', jpegQuality: 95,
  chromiumOptions: {gl: process.env.REMOTION_GL || 'swangle'},
  onProgress: ({progress}) => { if (Math.round(progress * 100) % 25 === 0) process.stdout.write(`${Math.round(progress*100)}% `); }});
console.log('\nok', out);
