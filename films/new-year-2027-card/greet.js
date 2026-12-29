const {chromium}=require('playwright');const [,,bg,out,scale]=process.argv;
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1350},deviceScaleFactor:+scale});
require('fs').writeFileSync(__dirname+'/greet.html',`<style>@font-face{font-family:C;src:url(f/Corm.ttf);font-weight:300 700}
*{margin:0}body{width:1080px;height:1350px;position:relative;background:url(${bg}) 0 0/1080px 1350px;overflow:hidden;color:#FFF0D6;text-align:center}
@font-face{font-family:V;src:url(f/GreatVibes.ttf)}
.h{position:absolute;left:0;width:1080px;text-align:center;font:400 200px/1.3 V;white-space:nowrap;filter:drop-shadow(0 2px 1px #5a1a00) drop-shadow(0 9px 12px #2a0010b0)}
.h span{padding:40px 60px;background:linear-gradient(174deg,#FFF6CF 26%,#FFD978 40%,#D9952B 50%,#FFE9A6 57%,#F3BC4E 70%,#FFF0BC 84%);-webkit-background-clip:text;color:transparent;-webkit-text-stroke:2.5px #FFDB85}
p{position:absolute;left:0;width:1080px;top:946px;font:600 41px/1.24 C}</style>
<div class=h style='top:452px;left:-70px'><span>Happy</span></div><div class=h style='top:636px;left:6px'><span>New Year</span></div><p>May your home be filled with laughter,<br>your heart with peace,<br>and every day of the new year<br>with a reason to smile.</p><p style="top:1180px;font-size:36px;color:#FFD27A">With love and warm wishes</p>`);
await p.goto('file://'+__dirname+'/greet.html');await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:out});await b.close()})()
