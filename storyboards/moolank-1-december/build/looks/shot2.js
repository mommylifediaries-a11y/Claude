const {chromium}=require('playwright');const path=require('path');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1720,height:1960},deviceScaleFactor:2});
 const errs=[];p.on('pageerror',e=>errs.push(e.message));
 await p.goto('file://'+path.resolve(__dirname,'looks2.html'),{waitUntil:'networkidle'});
 await p.waitForSelector('body[data-ready="1"]',{timeout:60000});
 for(const id of ['r1','r2','r3','l1','l2','l3'])await (await p.$('#'+id)).screenshot({path:path.resolve(__dirname,'../../looks/'+(id[0]=='r'?'rangoli-':'ledger-')+id[1]+'.jpg'),type:'jpeg',quality:88});
 console.log('errors',JSON.stringify(errs));await b.close()})();
