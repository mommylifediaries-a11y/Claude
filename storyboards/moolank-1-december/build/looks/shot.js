const {chromium}=require('playwright');const path=require('path');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:2300,height:1000},deviceScaleFactor:2});
 const errs=[];p.on('pageerror',e=>errs.push(e.message));
 await p.goto('file://'+path.resolve(__dirname,'looks.html'),{waitUntil:'networkidle'});
 await p.waitForSelector('body[data-ready="1"]',{timeout:60000});
 for(const id of ['rangoli','ledger','paper','pop'])await (await p.$('#'+id)).screenshot({path:path.resolve(__dirname,'../../looks/'+id+'.jpg'),type:'jpeg',quality:88});
 console.log('errors',JSON.stringify(errs));await b.close()})();
