const {chromium}=require('playwright');const [,,bg,out,scale]=process.argv;
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1350},deviceScaleFactor:+scale});
require('fs').writeFileSync(__dirname+'/paper.html',`<style>@font-face{font-family:C;src:url(f/Corm.ttf);font-weight:300 700}
*{margin:0}body{width:1080px;height:1350px;position:relative;background:url(${bg}) 0 0/1080px 1350px;overflow:hidden;color:#FFF0D6;text-align:center}
p{position:absolute;left:0;width:1080px;top:1112px;font:600 42px/1.22 C}</style>
<p>May every day of the new year<br>bring your home more laughter, more light<br>and more time together.</p>`);
await p.goto('file://'+__dirname+'/paper.html');await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:out});await b.close()})()
