const {chromium}=require('playwright'); const fs=require('fs');
const [opt,mode]=[+process.argv[2],process.argv[3]||'all'];
const S='/tmp/claude-0/s/682109485492/scratchpad';
function power(t,last){const a=last+0.12; const seq=[[0,0.07,1],[0.07,0.15,0.1],[0.15,0.2,0.9],[0.2,0.27,0.2]];
  if(t<a) return 0; const d=t-a; for(const [s,e,v] of seq) if(d>=s&&d<e) return v; return Math.min(1,0.4+(d-0.27)/0.15*0.6);}
(async()=>{
 const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const p=await b.newPage(); p.on('console',m=>console.log('page:',m.text())); p.on('pageerror',e=>console.log('err',e.message));
 await p.goto('http://localhost:8765/web2/index.html'); await p.waitForFunction('window.ready===true',null,{timeout:60000});
 const tm=await p.evaluate(o=>timing(o),opt);
 const dir=`${S}/c/r${opt}`; fs.mkdirSync(dir,{recursive:true});
 const FPS=25, SUB=5, N=Math.round((tm.last+0.9)*FPS); const sched=[];
 const frames= mode==='test'?[Math.round((tm.last+0.05)*FPS)]:[...Array(N).keys()];
 for(const f of frames){ const t=f/FPS; const pw=power(t,tm.last); sched.push({f,t,power:pw});
   for(let s=0;s<SUB;s++){ const ts=t+(s/SUB-0.5)/FPS*0.8;
     const url=await p.evaluate(([o,ts,pw])=>render(o,ts,pw),[opt,ts,pw]);
     fs.writeFileSync(`${dir}/${String(f).padStart(4,'0')}_${s}.png`,Buffer.from(url.split(',')[1],'base64'));}
 }
 fs.writeFileSync(`${dir}/sched.json`,JSON.stringify({last:tm.last,sched}));
 await b.close();
})();
