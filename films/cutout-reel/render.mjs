// node render.mjs OUT scale crf [part 0/1/2]
import {bundle} from '@remotion/bundler';import {selectComposition,renderMedia} from '@remotion/renderer';import path from 'path';
const [,,out,scale='0.5',crf='23',conc='4',from,to]=process.argv;const b=await bundle({entryPoint:path.resolve('src/index.jsx')});const o={chromiumOptions:{gl:'swangle'}};
const c=await selectComposition({serveUrl:b,id:'reel',...o});let l=0;
await renderMedia({serveUrl:b,composition:c,...(from?{frameRange:[+from,+to]}:{}),codec:'h264',crf:+crf,outputLocation:out,scale:+scale,concurrency:+conc,audioBitrate:'192k',pixelFormat:'yuv420p',imageFormat:'jpeg',jpegQuality:92,...o,onProgress:({progress})=>{if(progress-l>.1){l=progress;console.log(new Date().toISOString().slice(11,19),Math.round(progress*100)+'%')}}});console.log('done');
