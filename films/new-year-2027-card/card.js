const {chromium}=require('playwright');const [,,bg,out,scale]=process.argv;
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1350},deviceScaleFactor:+scale});
require('fs').writeFileSync(__dirname+'/card.html',`<style>
@font-face{font-family:G;src:url(f/Gloock-Regular.ttf)}@font-face{font-family:I;src:url(f/InstrumentSerif-Italic.ttf)}
*{margin:0}body{width:1080px;height:1350px;position:relative;background:url(${bg}) 0 0/1080px 1350px;overflow:hidden;color:#FFF3DC}
h1{position:absolute;top:58px;width:1080px;text-align:center;font:400 118px/1 G;letter-spacing:-2px;white-space:nowrap}
.b{position:absolute;left:78px;bottom:74px;font:400 54px/1.04 I}
</style><h1>Happy New Year</h1><div class=b>The old year ran out of air.<br>Yours is just taking off.</div>`);
await p.goto('file://'+__dirname+'/card.html');await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:out});await b.close()})()
