// node strip.mjs OUT.jpg-dir  -> fast tiny frames of the whole reel for checking motion
import {bundle} from '@remotion/bundler';import {selectComposition,renderMedia} from '@remotion/renderer';import path from 'path';
const o={chromiumOptions:{gl:'swangle'}};const b=await bundle({entryPoint:path.resolve('src/index.jsx')});const c=await selectComposition({serveUrl:b,id:'reel',...o});
await renderMedia({serveUrl:b,composition:c,codec:'h264',crf:24,outputLocation:process.argv[2],scale:.5,concurrency:4,muted:true,imageFormat:'jpeg',jpegQuality:85,...o});
