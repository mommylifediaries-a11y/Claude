import {bundle} from '@remotion/bundler';import {selectComposition,renderStill,openBrowser} from '@remotion/renderer';import path from 'path';import fs from 'fs';
const out=process.argv[2],ts=process.argv.slice(3).map(Number);fs.mkdirSync(out,{recursive:true});
const b=await bundle({entryPoint:path.resolve('src/index.jsx'),outDir:'/tmp/cbundle'});
const o={chromiumOptions:{gl:'swangle'},browserExecutable:process.env.CHROME||undefined};const br=await openBrowser('chrome',o);
const c=await selectComposition({serveUrl:b,id:'reel',puppeteerInstance:br});
let q=[...ts];await Promise.all([1,2,3].map(async()=>{while(q.length){const t=q.shift();await renderStill({serveUrl:b,composition:c,frame:Math.round(t*30),scale:.4,imageFormat:'jpeg',output:`${out}/${String(t.toFixed(2)).padStart(6,'0')}.jpg`,puppeteerInstance:br,...o})}}));await br.close({silent:true});
