// Export frames: node render.js <from> <to> <fps> <outdir>   (or: node render.js stills t1,t2,... outdir)
const {chromium}=require('playwright');const path=require('path');const fs=require('fs');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
 const errs=[];p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>{if(m.type()==='error')errs.push(m.text())});
 await p.goto('file://'+path.resolve(__dirname,'ledger.html'),{waitUntil:'networkidle'});
 await p.waitForSelector('body[data-ready="1"]',{timeout:30000});
 const grab=async(t,file)=>{const d=await p.evaluate(t=>{REEL.draw(t);return document.getElementById('c').toDataURL('image/jpeg',.92)},t);fs.writeFileSync(file,Buffer.from(d.split(',')[1],'base64'))};
 if(process.argv[2]==='cues'){fs.writeFileSync(process.argv[3],JSON.stringify(await p.evaluate(()=>REEL.cues())))}
 else if(process.argv[2]==='stills'){const out=process.argv[4];fs.mkdirSync(out,{recursive:true});for(const t of process.argv[3].split(','))await grab(+t,path.join(out,'t'+t+'.jpg'))}
 else{const [a,z,fps,out]=[+process.argv[2],+process.argv[3],+process.argv[4],process.argv[5]];fs.mkdirSync(out,{recursive:true});let n=0;
  for(let f=Math.round(a*fps);f<Math.round(z*fps);f++){await grab(f/fps,path.join(out,'f'+String(f).padStart(5,'0')+'.jpg'));n++}console.log('frames',n)}
 console.log('errors',JSON.stringify(errs));await b.close()})();
