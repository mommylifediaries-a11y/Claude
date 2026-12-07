// Moolank 1, December 2026 — "bahi-khata" ledger reel. Everything is drawn in code on one 1080x1920 canvas.
// draw(t) is stateless: every element is a function of time, so any frame can be drawn on its own.
// Handwriting: each word is revealed left to right like a pen stroke, then its shirorekha (top line) is drawn across.
(function(){
const W=1080,H=1920,TAU=Math.PI*2;
let S=7;const rnd=()=>(S=S*16807%2147483647)/2147483647;
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),lerp=(a,b,k)=>a+(b-a)*k;
const sstep=k=>k*k*(3-2*k),eio=k=>k<.5?4*k*k*k:1-Math.pow(-2*k+2,3)/2,eout=k=>1-Math.pow(1-k,3);
const INK="#1b2766",KUM="#b81c16",GRN="#1d6e35",ORG="#b8501a";
const PX=68,PY=160,PW=944,PH=1640;           // the page, in world pixels
const Y=n=>460+n*80;                           // baseline of ruled row n
const END=66.8;

/* ======================= the script, as things on pages ======================= */
// text: [s, x, y, size, t0, t1, opts]  opts: c colour, b bold, al 'c' centre / 'r' right
// path: d (svg), t0, t1, opts: c, lw
const T=(s,x,y,size,t0,t1,o={})=>({k:"text",s,x,y,size,t0,t1,...o});
const P=(d,t0,t1,o={})=>({k:"path",d,t0,t1,...o});
const tick=(x,y,t0,t1)=>P(`M${x} ${y}l14 16 30-38`,t0,t1,{c:GRN,lw:7});
const under=(x1,x2,y,t0,t1,c=KUM,lw=5)=>P(`M${x1} ${y}Q${(x1+x2)/2} ${y+10} ${x2} ${y-4}`,t0,t1,{c,lw});
const G2=(x,y)=>[540+(x-270)*2.4,720+(y-372)*2.4];
const ganesh=["M245 312L270 272L295 312Z","M238 318Q270 304 302 318","M240 330Q234 360 250 382Q258 392 262 404Q266 430 254 446Q240 462 226 452Q218 444 228 436","M300 330Q306 360 290 382Q282 392 278 402","M240 328Q196 300 178 336Q164 370 192 400Q210 418 238 400","M300 328Q344 300 362 336Q376 370 348 400Q330 418 302 400","M282 412Q300 410 306 396"]
 .map(d=>d.replace(/(-?\d+\.?\d*) (-?\d+\.?\d*)/g,(m,a,b)=>{const p=G2(+a,+b);return p[0].toFixed(1)+" "+p[1].toFixed(1)})).join("");

const PAGES=[
 { // page 1: the dates, Moolank 1, December's account, friends and the enemy
  printed:"plain",num:1,
  pre:[T("॥ श्री गणेशाय नमः ॥",540,300,54,-1,-1,{c:KUM,b:1,al:"c"}),T("शुभ",150,380,44,-1,-1,{c:KUM}),T("लाभ",930,380,44,-1,-1,{c:KUM,al:"r"})],
  items:[
   T("जन्म तिथि :",200,Y(0),52,.55,1.15),
   T("1",200,Y(1)+10,96,1.29,1.47,{b:1}),T("·",275,Y(1)+10,96,1.5,1.56,{b:1}),
   T("10",330,Y(1)+10,96,1.94,2.2,{b:1}),T("·",455,Y(1)+10,96,2.24,2.3,{b:1}),
   T("19",510,Y(1)+10,96,2.68,2.95,{b:1}),T("·",635,Y(1)+10,96,3.0,3.06,{b:1}),
   T("28",690,Y(1)+10,96,3.65,3.95,{b:1}),
   T("1+0=1,  1+9=10→1,  2+8=10→1",200,Y(2)+10,40,3.98,4.6,{c:"#3a4580"}),
   T("∴ मूलांक =",200,Y(3)+20,58,4.62,5.2,{b:1}),
   T("1",560,Y(3)+28,110,5.22,5.42,{b:1,c:KUM}),
   P("M640 648C600 604 516 634 518 694C520 752 596 774 636 742C668 714 660 664 612 640",5.42,5.75,{c:KUM,lw:6}),
   T("दिसंबर 2026 का हिसाब",540,Y(5),66,5.75,7.65,{b:1,al:"c"}),
   under(250,830,Y(5)+22,7.68,8.05,INK,5),
   {k:"sticky",x:760,y:1010,rot:-5,t:8.6},
   T("अवसर ही अवसर!",760,1032,46,8.78,9.75,{b:1,al:"c",c:"#5a2a00"}),
   T("मित्र अंक :",200,Y(8),54,9.95,10.55),
   ...[2,3,4,5,6,7,9].map((n,i)=>T(String(n),200+i*86,Y(9)+10,70,11.15+i*.26,11.3+i*.26,{b:1})),
   P([2,3,4,5,6,7,9].map((n,i)=>`M${204+i*86} ${Y(9)+34}l12 13 24-30`).join(""),12.95,13.6,{c:GRN,lw:6}),
   T("अनुकूल",820,Y(9)+6,56,13.72,14.3,{c:GRN,b:1}),
   under(820,1000,Y(9)+26,14.3,14.55,GRN,4),
   T("विरोधी अंक :",200,Y(10)+40,54,14.94,15.7,{c:KUM}),
   T("8",560,Y(10)+52,110,15.82,16.08,{b:1}),
   P("M588 1205C530 1205 520 1290 560 1312C610 1336 660 1290 640 1236C628 1208 600 1198 580 1206M540 1220L650 1320",16.22,16.62,{c:KUM,lw:7}),
  ]},
 { // page 2: money, careful
  printed:"cols",num:2,
  pre:[T("विवरण",200,410,40,-1,-1,{c:KUM,o:.55}),T("जमा",670,410,40,-1,-1,{c:KUM,o:.55}),T("खर्च",850,410,40,-1,-1,{c:KUM,o:.55})],
  items:[
   T("पैसा : सावधान!",540,300,70,17.05,18.0,{b:1,c:KUM,al:"c"}),
   under(330,760,322,18.0,18.25,KUM,5),under(345,745,334,18.25,18.45,KUM,4),
   {k:"coins",x:280,y:1560,t:17.3},
   T("नया सौदा",200,Y(0)+40,52,18.5,18.95),T("? ? ?",850,Y(0)+40,52,18.98,19.25,{c:KUM,b:1}),
   T("उधार",200,Y(1)+40,52,19.3,19.6),T("रुकें",850,Y(1)+40,52,19.62,19.95,{c:KUM,b:1}),
   T("फ़ैसले जल्दबाज़ी",540,Y(4)+30,72,20.2,21.35,{b:1,al:"c"}),
   T("में नहीं!",540,Y(5)+50,72,21.4,22.05,{b:1,al:"c",c:KUM}),
   under(290,800,Y(5)+76,22.1,22.35,KUM,6),under(310,780,Y(5)+90,22.35,22.55,KUM,4),
   {k:"stamp",s:"सावधान",x:690,y:1240,rot:-12,t:22.7,c:KUM},
  ]},
 { // page 3: career and business
  printed:"plain",num:3,
  pre:[T("अक्टू.",250,1540,34,-1,-1,{c:"#3a4580"}),T("नवं.",470,1540,34,-1,-1,{c:"#3a4580"}),T("दिसं.",690,1540,34,-1,-1,{c:KUM,b:1})],
  items:[
   T("करियर और व्यापार",540,300,68,23.5,24.9,{b:1,al:"c"}),under(270,810,326,24.9,25.2,INK,5),
   T("नौकरी",200,Y(0)+30,54,25.24,25.65),T("नई ज़िम्मेदारियाँ",430,Y(0)+30,54,25.75,27.0),tick(930,Y(0)+10,27.05,27.3),
   T("व्यापार",200,Y(1)+30,54,27.67,28.1),T("नए ग्राहक",430,Y(1)+30,54,28.2,29.4),tick(930,Y(1)+10,29.5,29.75),
   T("Media",200,Y(2)+30,54,30.94,31.4),T("/ marketing",200,Y(3)+20,40,31.45,32.3,{c:"#3a4580"}),T("समय अच्छा",430,Y(2)+30,54,32.6,33.75),tick(930,Y(2)+10,33.8,34.0),
   P("M210 1500H860M210 1500V1150M200 1165l10-18 10 18M846 1490l18 10-18 10",34.05,34.35,{c:INK,lw:4}),
   P("M240 1440C300 1430 330 1400 380 1410S450 1400 480 1350S560 1300 620 1260S700 1200 760 1170M736 1160l28 8-12 26",34.35,34.98,{c:GRN,lw:6}),
   T("पैसा",200,Y(5)+10,54,35.05,35.4),T("सुधार",430,Y(5)+10,54,35.5,36.3),P(`M950 ${Y(5)+14}V${Y(5)-40}M932 ${Y(5)-22}l18-20 18 20`,36.35,36.6,{c:GRN,lw:6}),
   T("यात्रा",200,Y(6)+10,54,36.75,37.15),T("नई यात्राएँ",430,Y(6)+10,54,37.25,38.3),tick(930,Y(6)-10,38.35,38.55),
   T("बदलाव",200,Y(7)+10,54,38.6,39.0),T("पुराने कामों में",430,Y(7)+10,54,39.05,39.95),tick(930,Y(7)-10,39.98,40.15),
   {k:"circle",x:860,y:1240,t:34.9},
   T("बढ़त!",860,1258,52,34.55,34.98,{b:1,c:KUM,al:"c"}),
  ]},
 { // page 4: family, love, marriage, health, routine
  printed:"plain",num:4,pre:[],
  items:[
   T("घर, प्रेम और सेहत",540,300,66,40.7,41.5,{b:1,al:"c"}),under(280,800,326,41.5,41.55,INK,5),
   T("परिवार",200,Y(0)+30,54,41.55,41.95),T("खुशियाँ",430,Y(0)+30,54,42.0,42.45),tick(930,Y(0)+10,42.5,42.75),
   T("प्रेम",200,Y(1)+30,54,42.84,43.2),T("romance",430,Y(1)+30,58,43.95,44.85,{c:KUM}),
   P(`M950 ${Y(1)+28}C905 ${Y(1)-8} 905 ${Y(1)-44} 930 ${Y(1)-44}C944 ${Y(1)-44} 950 ${Y(1)-30} 950 ${Y(1)-26}C950 ${Y(1)-30} 956 ${Y(1)-44} 970 ${Y(1)-44}C995 ${Y(1)-44} 995 ${Y(1)-8} 950 ${Y(1)+28}Z`,44.9,45.45,{c:KUM,lw:6}),
   T("विवाह",200,Y(2)+30,54,46.01,46.45),T("अच्छी खबर",430,Y(2)+30,54,47.25,48.3),tick(930,Y(2)+10,48.35,48.6),
   T("सेहत : ध्यान दें!",200,Y(4)+30,58,49.3,50.6,{b:1,c:ORG}),
   P(`M200 ${Y(4)+52}q25 -14 50 0t50 0t50 0t50 0t50 0t50 0t50 0t50 0`,50.6,50.95,{c:ORG,lw:5}),
   T("पाचन",240,Y(5)+40,56,51.0,51.6),T("नर्वस सिस्टम",240,Y(6)+40,56,52.2,53.55),
   P(`M600 ${Y(5)-10}q20 0 20 30v30q0 20 18 22q-18 2 -18 22v30q0 30 -20 30`,53.6,53.85,{c:ORG,lw:5}),
   T("नज़रअंदाज़",660,Y(5)+56,48,53.9,54.45,{c:KUM,b:1}),T("न करें",680,Y(6)+46,48,54.48,54.9,{c:KUM,b:1}),
   T("दिनचर्या नियमित",200,Y(8)+30,58,55.05,56.3,{b:1}),tick(800,Y(8)+8,56.35,56.6),
  ]},
 { // page 5: the remedy and the ask
  printed:"plain",num:5,pre:[],
  items:[
   {k:"diya",x:190,y:1640,t:56.9},
   T("॥ उपाय ॥",540,300,76,57.1,57.9,{b:1,c:KUM,al:"c"}),
   P(ganesh,57.95,59.65,{c:INK,lw:6.5}),
   P("M530 529v34M548 529v34",59.68,59.8,{c:KUM,lw:6}),
   {k:"thumb",x:540,y:577,t:59.85},
   T("प्रतिदिन गणेश पूजा",540,1060,62,59.95,60.62,{b:1,c:KUM,al:"c"}),under(290,790,1084,60.62,60.85,KUM,5),
   T("मूलांक 1 वालों,",540,1230,54,60.7,61.6,{al:"c"}),
   T("क्या आप तैयार हैं?",540,1320,62,61.97,63.3,{b:1,al:"c"}),
   T("Comment : जय गणेश",540,1480,74,63.85,65.3,{b:1,c:KUM,al:"c"}),
   P("M880 1530C960 1560 1010 1500 1020 1420M994 1436l26 -20 12 30",65.3,65.7,{c:KUM,lw:7}),
  ]},
];
const FLIPS=[16.95,23.35,40.2,56.75],FLIPD=.6;
const COVER=[.25,.95];          // cover opens
const SHAKES=[[16.3,7,.4],[22.7,12,.35],[17.4,4,.3]];
const pageAt=t=>{let p=0;FLIPS.forEach((f,i)=>{if(t>=f+FLIPD)p=i+1});return p};

/* ======================= preparation ======================= */
let C,svgNS="http://www.w3.org/2000/svg",SVG;
const NOISE=[];
function noiseCanvas(w,h,a){const c=document.createElement("canvas");c.width=w;c.height=h;const x=c.getContext("2d"),d=x.createImageData(w,h);
 for(let i=0;i<w*h;i++){const v=rnd()*255;d.data[4*i]=d.data[4*i+1]=d.data[4*i+2]=v;d.data[4*i+3]=a}x.putImageData(d,0,0);return c}
function inkTex(){const c=document.createElement("canvas");c.width=c.height=256;const x=c.getContext("2d");
 for(let i=0;i<2600;i++){x.fillStyle=rnd()<.5?"rgba(255,255,255,.22)":"rgba(0,0,20,.25)";x.fillRect(rnd()*256,rnd()*256,1+rnd()*2,1+rnd()*2)}return c}
let INKT;
function prepText(it){
 const font=`${it.b?700:400} ${it.size}px Kalam`;const m=document.createElement("canvas").getContext("2d");m.font=font;
 const w=Math.ceil(m.measureText(it.s).width)+24,h=Math.ceil(it.size*1.7),base=Math.round(it.size*1.2);
 const ink=document.createElement("canvas");ink.width=w;ink.height=h;const x=ink.getContext("2d");
 x.font=font;x.textBaseline="alphabetic";x.fillStyle=it.c||INK;
 x.shadowColor=it.c||INK;x.shadowBlur=1.6;x.fillText(it.s,12,base);x.shadowBlur=0;
 x.globalCompositeOperation="source-atop";x.fillStyle=x.createPattern(INKT,"repeat");x.fillRect(0,0,w,h);
 const d=x.getImageData(0,0,w,h).data,A=(xx,yy)=>d[(yy*w+xx)*4+3];
 const colMin=new Int16Array(w).fill(-1),colMax=new Int16Array(w).fill(-1);
 for(let xx=0;xx<w;xx++)for(let yy=0;yy<h;yy++)if(A(xx,yy)>70){if(colMin[xx]<0)colMin[xx]=yy;colMax[xx]=yy}
 // words and their shirorekha (the headline joining Devanagari letters)
 const words=[];let pos=0;const parts=it.s.split(" ");
 parts.forEach((p,i)=>{const pre=it.s.slice(0,pos);const x0=12+m.measureText(pre).width,x1=12+m.measureText(pre+p).width;if(p.length)words.push({x0:Math.floor(x0),x1:Math.ceil(x1)+2,dev:/[ऀ-ॿ]/.test(p)});pos+=p.length+1});
 const head=document.createElement("canvas");head.width=w;head.height=h;const hx=head.getContext("2d");
 const body=document.createElement("canvas");body.width=w;body.height=h;const bx=body.getContext("2d");bx.drawImage(ink,0,0);
 for(const wd of words){wd.hy=-1;if(!wd.dev)continue;
  let top=h,bot=0;for(let xx=wd.x0;xx<wd.x1&&xx<w;xx++)if(colMin[xx]>=0){top=Math.min(top,colMin[xx]);bot=Math.max(bot,colMax[xx])}
  let best=-1,by=-1;for(let yy=top;yy<top+(bot-top)*.5;yy++){let n=0;for(let xx=wd.x0;xx<wd.x1;xx++)if(A(xx,yy)>70)n++;if(n>best){best=n;by=yy}}
  if(best<(wd.x1-wd.x0)*.45)continue;
  const b=Math.max(2,Math.round(it.size*.05));wd.hy=by;
  hx.drawImage(ink,wd.x0,by-b,wd.x1-wd.x0,2*b+1,wd.x0,by-b,wd.x1-wd.x0,2*b+1);
  bx.clearRect(wd.x0,by-b,wd.x1-wd.x0,2*b+1)}
 // schedule: body of each word, then its headline (fast), with a pen lift between words
 let units=0;words.forEach(wd=>{units+=(wd.x1-wd.x0)+(wd.hy>=0?(wd.x1-wd.x0)*.3:0)});
 const lifts=Math.max(0,words.length-1)*.06,D=Math.max(.05,it.t1-it.t0-lifts);
 let tt=it.t0;words.forEach(wd=>{const bw=wd.x1-wd.x0;wd.tb0=tt;tt+=bw/units*D;wd.tb1=tt;wd.th0=tt;if(wd.hy>=0)tt+=bw*.3/units*D;wd.th1=tt;tt+=.06});
 const ox=it.al==="c"?it.x-w/2:it.al==="r"?it.x-w:it.x-12;
 Object.assign(it,{ink,body,head,words,colMin,colMax,w,h,ox,oy:it.y-base,jr:(rnd()-.5)*.012});
 it.words.forEach(wd=>{wd.dy=(rnd()-.5)*3;wd.rot=(rnd()-.5)*.018});
}
function prepPath(it){
 const subs=it.d.match(/M[^M]*/g),pts=[];
 subs.forEach(sd=>{const p=document.createElementNS(svgNS,"path");p.setAttribute("d",sd);SVG.appendChild(p);const L=p.getTotalLength();const a=[];
  for(let s=0;s<=L;s+=3){const q=p.getPointAtLength(s);a.push([q.x,q.y])}const q=p.getPointAtLength(L);a.push([q.x,q.y]);pts.push({a,L})});
 const tot=pts.reduce((s,p)=>s+p.L,0),lifts=(pts.length-1)*.05,D=Math.max(.05,it.t1-it.t0-lifts);let tt=it.t0;
 pts.forEach(p=>{p.t0=tt;tt+=p.L/tot*D;p.t1=tt;tt+=.05});it.subs=pts}
function prepStamp(it){const c=document.createElement("canvas");c.width=460;c.height=200;const x=c.getContext("2d");x.strokeStyle=x.fillStyle=it.c;
 x.lineWidth=10;x.beginPath();x.roundRect(14,14,432,172,16);x.stroke();x.lineWidth=4;x.beginPath();x.roundRect(30,30,400,140,10);x.stroke();
 x.font="800 92px Mukta";x.textAlign="center";x.textBaseline="middle";x.fillText(it.s,230,104);
 x.globalCompositeOperation="destination-out";for(let i=0;i<2600;i++){x.globalAlpha=rnd()*.9;x.fillRect(rnd()*460,rnd()*200,1+rnd()*3,1+rnd()*2)}
 it.img=c}
function paper(p){const c=document.createElement("canvas");c.width=W;c.height=H;const x=c.getContext("2d");
 x.fillStyle="#f2e4c0";x.fillRect(PX,PY,PW,PH);
 for(let i=0;i<26000;i++){x.fillStyle=`rgba(${rnd()<.5?"150,110,40":"255,250,235"},${rnd()*.09})`;x.fillRect(PX+rnd()*PW,PY+rnd()*PH,1+rnd()*2.5,1+rnd()*2.5)}
 for(let i=0;i<260;i++){x.strokeStyle=`rgba(140,100,40,${rnd()*.08})`;x.lineWidth=.8;const a=PX+rnd()*PW,b=PY+rnd()*PH;x.beginPath();x.moveTo(a,b);x.lineTo(a+(rnd()-.5)*30,b+(rnd()-.5)*30);x.stroke()}
 const e=x.createRadialGradient(540,960,420,540,960,1150);e.addColorStop(0,"rgba(0,0,0,0)");e.addColorStop(1,"rgba(130,80,15,.32)");x.fillStyle=e;x.fillRect(PX,PY,PW,PH);
 const tg=x.createLinearGradient(0,PY,0,PY+90);tg.addColorStop(0,"rgba(90,50,10,.28)");tg.addColorStop(1,"rgba(90,50,10,0)");x.fillStyle=tg;x.fillRect(PX,PY,PW,90);
 x.strokeStyle="rgba(60,90,170,.33)";x.lineWidth=2;for(let n=0;n<17;n++){const y=Y(n)+16;x.beginPath();x.moveTo(PX,y);x.lineTo(PX+PW,y);x.stroke()}
 x.strokeStyle="rgba(200,30,30,.55)";x.lineWidth=3;[180].forEach(xx=>{x.beginPath();x.moveTo(xx,PY);x.lineTo(xx,PY+PH);x.stroke()});
 if(p.printed==="cols"){x.strokeStyle="rgba(200,30,30,.5)";[640,820].forEach(xx=>{x.beginPath();x.moveTo(xx,370);x.lineTo(xx,1500);x.stroke()});x.beginPath();x.moveTo(PX,428);x.lineTo(PX+PW,428);x.stroke()}
 x.font="400 30px Kalam";x.fillStyle="rgba(184,28,22,.7)";x.textAlign="right";x.fillText("पृष्ठ "+p.num,980,214);x.textAlign="left";x.fillText("मूलांक 1 · दिसंबर 2026",200,214);
 // a little coffee-ring stain on some pages
 if(p.num===2||p.num===4){x.strokeStyle="rgba(140,90,30,.18)";x.lineWidth=9;x.beginPath();x.arc(p.num===2?860:220,p.num===2?1650:1620,70,.4,5.9);x.stroke()}
 return c}
function desk(){const c=document.createElement("canvas");c.width=W;c.height=H;const x=c.getContext("2d");
 const g=x.createLinearGradient(0,0,W,H);g.addColorStop(0,"#5b3519");g.addColorStop(1,"#2e180a");x.fillStyle=g;x.fillRect(0,0,W,H);
 for(let i=0;i<260;i++){x.strokeStyle=`rgba(${rnd()<.5?"20,10,3":"130,80,40"},${.08+rnd()*.14})`;x.lineWidth=1+rnd()*3;const y=rnd()*H;x.beginPath();x.moveTo(0,y);x.bezierCurveTo(360,y+(rnd()-.5)*50,720,y+(rnd()-.5)*50,W,y+(rnd()-.5)*40);x.stroke()}
 // the ledger's red cloth back cover and the stacked page edges
 x.fillStyle="rgba(0,0,0,.45)";x.filter="blur(14px)";x.fillRect(46,150,1010,1710);x.filter="none";
 x.fillStyle="#7e1010";x.fillRect(36,132,1008,1700);
 for(let i=0;i<9000;i++){x.fillStyle=`rgba(${rnd()<.5?"50,0,0":"190,40,40"},.2)`;x.fillRect(36+rnd()*1008,132+rnd()*1700,1.5,1.5)}
 for(let k=0;k<7;k++){x.fillStyle=k%2?"#e6d4a8":"#d9c494";x.fillRect(PX-2+k*.6,PY+PH+2+k*3,PW+4-k*1.2,3)}
 // red thread binding along the top
 x.strokeStyle="#c0392b";x.lineWidth=7;for(let xx=100;xx<1000;xx+=80){x.beginPath();x.moveTo(xx,146);x.lineTo(xx+26,176);x.stroke()}
 return c}
function coverCanvas(){const c=document.createElement("canvas");c.width=W;c.height=H;const x=c.getContext("2d");
 x.fillStyle="#8e1414";x.fillRect(36,132,1008,1700);
 for(let i=0;i<14000;i++){x.fillStyle=`rgba(${rnd()<.5?"50,0,0":"200,50,50"},.2)`;x.fillRect(36+rnd()*1008,132+rnd()*1700,1.5,1.5)}
 x.strokeStyle="#d9a640";x.lineWidth=6;x.strokeRect(86,182,908,1600);x.lineWidth=2;x.strokeRect(104,200,872,1564);
 const gold=(s,y,size,font="Kalam",b=700)=>{x.font=`${b} ${size}px ${font}`;x.textAlign="center";x.textBaseline="middle";const g=x.createLinearGradient(0,y-size/2,0,y+size/2);g.addColorStop(0,"#fff0b8");g.addColorStop(.6,"#e0a83c");g.addColorStop(1,"#a8701c");
  x.fillStyle="rgba(40,0,0,.6)";x.fillText(s,543,y+4);x.fillStyle=g;x.fillText(s,540,y)};
 gold("॥ शुभ लाभ ॥",420,70);gold("बही-खाता",820,150);gold("मूलांक 1",1060,96);gold("दिसंबर 2026",1200,80);
 x.save();x.translate(540,600);x.strokeStyle="#e0a83c";x.lineWidth=12;x.lineCap="round";x.beginPath();x.moveTo(-50,-50);x.lineTo(-50,0);x.lineTo(50,0);x.lineTo(50,50);x.moveTo(50,-50);x.lineTo(0,-50);x.lineTo(0,50);x.lineTo(-50,50);x.moveTo(-50,-50);x.lineTo(-70,-50);x.moveTo(50,50);x.lineTo(70,50);x.moveTo(50,-50);x.lineTo(50,-70);x.moveTo(-50,50);x.lineTo(-50,70);x.stroke();x.restore();
 return c}
let DESK,PAPERS=[],COVERC,GRAIN=[],DUST=[],PAGEBUF;

/* ======================= drawing ======================= */
function drawText(x,it,t){if(it.t0<0){x.save();x.globalAlpha=it.o||1;x.drawImage(it.ink,it.ox,it.oy);x.restore();return}
 if(t<it.t0)return;
 for(const wd of it.words){if(t<wd.tb0)break;
  x.save();x.translate(it.ox+wd.x0,it.oy+wd.dy);x.rotate(wd.rot);
  const fb=wd.x0+(wd.x1-wd.x0)*clamp((t-wd.tb0)/(wd.tb1-wd.tb0)),ww=Math.max(0,Math.ceil(fb-wd.x0));
  if(ww>0)x.drawImage(it.body,wd.x0,0,ww,it.h,0,0,ww,it.h);
  if(wd.hy>=0&&t>wd.th0){const fh=(wd.x1-wd.x0)*clamp((t-wd.th0)/(wd.th1-wd.th0));if(fh>0)x.drawImage(it.head,wd.x0,0,Math.ceil(fh),it.h,0,0,Math.ceil(fh),it.h)}
  x.restore()}}
function penText(it,t){ // where the pen tip is while this text is being written
 for(const wd of it.words){
  if(t<wd.tb1){const fb=wd.x0+(wd.x1-wd.x0)*clamp((t-wd.tb0)/(wd.tb1-wd.tb0)),cx=Math.min(it.w-1,Math.max(0,Math.round(fb)));
   let a=it.colMin[cx],b=it.colMax[cx];if(a<0){a=b=Math.round(it.h*.55)}
   const y=lerp(a,b,.5+.5*Math.sin(fb*.32));return [it.ox+fb,it.oy+y+wd.dy,0]}
  if(wd.hy>=0&&t<wd.th1){const fh=wd.x0+(wd.x1-wd.x0)*clamp((t-wd.th0)/(wd.th1-wd.th0));return [it.ox+fh,it.oy+wd.hy+wd.dy,0]}}
 const l=it.words[it.words.length-1];return [it.ox+l.x1,it.oy+it.h*.55,.6]}
function drawPath(x,it,t){if(t<it.t0)return;x.save();x.strokeStyle=it.c;x.lineWidth=it.lw;x.lineCap="round";x.lineJoin="round";x.globalAlpha=.93;
 for(const s of it.subs){if(t<s.t0)break;const k=clamp((t-s.t0)/(s.t1-s.t0)),n=Math.max(1,Math.floor(k*(s.a.length-1)));
  x.beginPath();x.moveTo(s.a[0][0],s.a[0][1]);for(let i=1;i<=n;i++)x.lineTo(s.a[i][0],s.a[i][1]);x.stroke()}x.restore()}
function penPath(it,t){for(const s of it.subs){if(t<s.t1){if(t<s.t0)return [s.a[0][0],s.a[0][1],.5];const k=clamp((t-s.t0)/(s.t1-s.t0)),i=Math.min(s.a.length-1,Math.floor(k*(s.a.length-1)));return [s.a[i][0],s.a[i][1],0]}}
 const s=it.subs[it.subs.length-1],q=s.a[s.a.length-1];return [q[0],q[1],.6]}
function drawThing(x,it,t){
 if(it.k==="text")return drawText(x,it,t);
 if(it.k==="path")return drawPath(x,it,t);
 if(t<it.t)return;const age=t-it.t;
 if(it.k==="sticky"){const k=eout(clamp(age/.22)),s=lerp(1.35,1,k);x.save();x.translate(it.x,it.y);x.rotate((it.rot+(1-k)*8)*Math.PI/180);x.scale(s,s);x.globalAlpha=clamp(age/.08);
  x.fillStyle="rgba(0,0,0,.25)";x.filter="blur(10px)";x.fillRect(-150,-62,310,150);x.filter="none";
  const g=x.createLinearGradient(0,-80,0,80);g.addColorStop(0,"#fff6a0");g.addColorStop(1,"#f4dc5a");x.fillStyle=g;x.fillRect(-160,-80,320,160);x.fillStyle="rgba(200,170,40,.35)";x.fillRect(-160,-80,320,26);x.restore()}
 if(it.k==="stamp"){const k=clamp(age/.16),s=lerp(1.6,1,eout(k));x.save();x.translate(it.x,it.y);x.rotate(it.rot*Math.PI/180);x.scale(s,s);x.globalAlpha=.86*clamp(age/.1);x.drawImage(it.img,-230,-100);x.restore()}
 if(it.k==="coins"){for(let i=0;i<6;i++){const tt=age-i*.09;if(tt<0)continue;const fall=clamp(tt/.35),bounce=tt>.35?Math.abs(Math.sin((tt-.35)*14))*Math.exp(-(tt-.35)*7)*30:0;
   const cx=it.x+(i%3)*60-45+(i>2?90:0),cy=lerp(it.y-700,it.y-(i>2?0:(i)*10),eio(fall))-bounce,sp=Math.cos(tt*20)*Math.exp(-tt*2);
   x.save();x.translate(cx,cy);x.scale(1.5,1.5);x.fillStyle="rgba(0,0,0,.25)";x.beginPath();x.ellipse(8,12,40,16,0,0,TAU);x.fill();x.fillStyle="#8a6a1e";x.beginPath();x.ellipse(0,5,40,Math.abs(16*Math.max(.3,1-Math.abs(sp)*.6)),0,0,TAU);x.fill();
   x.fillStyle="#e0b84c";x.beginPath();x.ellipse(0,0,40,Math.abs(16*Math.max(.3,1-Math.abs(sp)*.6)),0,0,TAU);x.fill();x.fillStyle="#b28a2a";x.font="800 20px Mukta";x.textAlign="center";x.fillText("₹",0,7);x.restore()}}
 if(it.k==="circle"){x.save();x.strokeStyle=KUM;x.lineWidth=6;x.globalAlpha=.9;const k=clamp(age/.3);x.beginPath();x.ellipse(it.x,it.y,120,62,-.12,-1.2,-1.2+k*TAU*1.05);x.stroke();x.restore()}
 if(it.k==="thumb"){const k=clamp(age/.25);x.save();x.translate(it.x,it.y);x.globalAlpha=.75*k;x.fillStyle="#d3241a";x.beginPath();x.ellipse(0,0,26,36,0,0,TAU);x.fill();
   x.globalCompositeOperation="destination-out";x.strokeStyle="rgba(0,0,0,.55)";x.lineWidth=2;for(let r=4;r<36;r+=5){x.beginPath();x.ellipse(0,3,r*.72,r,0,0,TAU);x.stroke()}x.restore()}
 if(it.k==="diya"){x.save();x.translate(it.x,it.y);const f=.85+.15*Math.sin(t*23)*Math.sin(t*7.3);
   const gl=x.createRadialGradient(0,-60,0,0,-60,260);gl.addColorStop(0,`rgba(255,200,90,${.55*f})`);gl.addColorStop(1,"rgba(255,170,60,0)");x.fillStyle=gl;x.fillRect(-260,-320,520,520);
   x.fillStyle="rgba(0,0,0,.3)";x.beginPath();x.ellipse(10,40,95,26,0,0,TAU);x.fill();
   x.fillStyle="#8a3a12";x.beginPath();x.moveTo(-90,0);x.quadraticCurveTo(0,90,90,0);x.quadraticCurveTo(0,30,-90,0);x.fill();x.fillStyle="#c25e22";x.beginPath();x.ellipse(0,0,90,22,0,0,TAU);x.fill();x.fillStyle="#5a2a08";x.beginPath();x.ellipse(0,0,74,15,0,0,TAU);x.fill();
   x.save();x.translate(30,-6);x.scale(1+.06*Math.sin(t*31),f);x.fillStyle="#ffd36a";x.beginPath();x.moveTo(0,0);x.bezierCurveTo(-22,-30,-4,-70,4,-90);x.bezierCurveTo(14,-60,24,-30,0,0);x.fill();x.fillStyle="#fff4d0";x.beginPath();x.moveTo(0,-4);x.bezierCurveTo(-9,-22,-2,-40,3,-52);x.bezierCurveTo(8,-36,12,-20,0,-4);x.fill();x.restore();x.restore()}
}
function drawPage(x,i,t){x.drawImage(PAPERS[i],0,0);const p=PAGES[i];p.pre.forEach(it=>drawText(x,it,t));p.items.forEach(it=>drawThing(x,it,t))}

/* ---------- pen: follows the active writing, lifts between strokes, rests when idle ---------- */
let STROKES=[];
function penAt(t){const pg=pageAt(t);let prev=null,next=null;
 for(const s of STROKES){if(s.pg!==pg)continue;if(t>=s.t0&&t<=s.t1){return s.k==="text"?penText(s,t):penPath(s,t)}if(s.t1<t)prev=s;if(s.t0>t&&!next)next=s}
 const rest=[960,1560,1];
 const pe=prev?(prev.k==="text"?penText(prev,prev.t1):penPath(prev,prev.t1)):rest,ps=next?(next.k==="text"?penText(next,next.t0+.001):penPath(next,next.t0+.001)):rest;
 const a=prev?prev.t1:t-5,b=next?next.t0:t+5;
 if(b-a<1.3){const k=sstep(clamp((t-a)/(b-a)));return [lerp(pe[0],ps[0],k),lerp(pe[1],ps[1],k),Math.sin(Math.PI*k)*.9+.1]}
 const k1=sstep(clamp((t-a)/.5)),k2=sstep(clamp((t-(b-.5))/.5));
 if(t<b-.5)return [lerp(pe[0],rest[0],k1),lerp(pe[1],rest[1],k1),lerp(.4,1,k1)];
 return [lerp(rest[0],ps[0],k2),lerp(rest[1],ps[1],k2),lerp(1,.4,k2)]}
function drawPen(x,p,t){const [px,py,lift]=p,L=.25+.75*clamp(lift);const jx=(1-L)*Math.sin(t*61)*.8,jy=(1-L)*Math.cos(t*53)*.8;
 const dir=Math.atan2(.84,.54);x.save();
 // shadow on the paper, further away when the pen is lifted
 x.save();x.translate(px+14+L*30,py+20+L*36);x.rotate(dir);x.fillStyle="rgba(30,15,0,.28)";x.filter="blur(9px)";x.beginPath();x.moveTo(0,0);x.lineTo(80,-14);x.lineTo(640,-20);x.lineTo(640,20);x.lineTo(80,14);x.closePath();x.fill();x.filter="none";x.restore();
 x.translate(px+jx,py+jy-L*10);x.rotate(dir);x.scale(1+L*.03,1+L*.03);
 const nib=x.createLinearGradient(0,-16,0,16);nib.addColorStop(0,"#fff1b8");nib.addColorStop(.5,"#d7a23c");nib.addColorStop(1,"#8a5c12");
 x.fillStyle=nib;x.beginPath();x.moveTo(0,0);x.quadraticCurveTo(40,-16,86,-17);x.lineTo(86,17);x.quadraticCurveTo(40,16,0,0);x.fill();
 x.strokeStyle="#5a3a08";x.lineWidth=2;x.beginPath();x.moveTo(6,0);x.lineTo(56,0);x.stroke();x.fillStyle="#5a3a08";x.beginPath();x.arc(58,0,4,0,TAU);x.fill();
 const sec=x.createLinearGradient(0,-19,0,19);sec.addColorStop(0,"#5a5a5a");sec.addColorStop(.35,"#1a1a1a");sec.addColorStop(1,"#000");x.fillStyle=sec;x.beginPath();x.roundRect(84,-19,90,38,6);x.fill();
 x.fillStyle=nib;x.fillRect(172,-21,14,42);
 const bar=x.createLinearGradient(0,-22,0,22);bar.addColorStop(0,"#b0404a");bar.addColorStop(.25,"#6a0e18");bar.addColorStop(.7,"#3a050c");bar.addColorStop(1,"#1a0005");x.fillStyle=bar;x.beginPath();x.roundRect(186,-22,470,44,18);x.fill();
 x.fillStyle="rgba(255,255,255,.35)";x.fillRect(200,-15,440,5);x.fillStyle=nib;x.fillRect(560,-23,12,46);
 x.restore()}

/* ---------- camera: follows the pen while writing, pulls out for page turns ---------- */
function rawCam(t){
 if(t<1.1)return [540,960,1.0];
 for(const f of FLIPS)if(t>f-.35&&t<f+FLIPD+.15)return [540,980,1.0];
 for(const s of STAMPS)if(t>s-.2&&t<s+.8)return [540,1000,1.08];
 if(t>65.7)return [540,980,1.0];
 const p=penAt(t),pg=pageAt(t);let z=1.38;
 for(const s of STROKES)if(s.pg===pg&&t>=s.t0-.4&&t<=s.t1+.4){if(s.k==="text")z=s.size>=90?1.25:s.size>=64?1.22:1.38;else z=s===GANESH_IT?1.12:1.3;break}
 return [p[0]-70,p[1]+40,z]}
let STAMPS=[],GANESH_IT;
function camera(t){let cx=0,cy=0,cz=0,ws=0;for(let i=0;i<12;i++){const tt=t-i*.06,w=1-i/13,r=rawCam(tt);cx+=r[0]*w;cy+=r[1]*w;cz+=r[2]*w;ws+=w}
 cx/=ws;cy/=ws;cz/=ws;const hw=W/2/cz,hh=H/2/cz;cx=clamp(cx,hw,W-hw);cy=clamp(cy,hh,H-hh);
 let sx=Math.sin(t*.7)*4+Math.sin(t*1.9)*2,sy=Math.cos(t*.6)*4+Math.cos(t*1.7)*2,rot=Math.sin(t*.45)*.003;
 for(const [at,amp,d] of SHAKES){const k=(t-at)/d;if(k>=0&&k<1){const e=amp*(1-k)**2;sx+=Math.sin(t*95)*e;sy+=Math.cos(t*83)*e}}
 C.translate(W/2+sx,H/2+sy);C.rotate(rot);C.scale(cz,cz);C.translate(-cx,-cy)}

function draw(t){
 C.setTransform(1,0,0,1,0,0);C.fillStyle="#1a0d05";C.fillRect(0,0,W,H);
 C.save();camera(t);C.drawImage(DESK,0,0);
 const pg=pageAt(t);
 const flipI=FLIPS.findIndex(f=>t>=f&&t<f+FLIPD);
 if(flipI>=0){ // the next page is underneath; the current page swings up around the binding
  drawPage(C,flipI+1,t);
  const k=eio((t-FLIPS[flipI])/FLIPD),ang=k*Math.PI,cs=Math.cos(ang);
  C.fillStyle=`rgba(0,0,0,${.35*Math.sin(ang)})`;C.fillRect(PX,PY,PW,PH*Math.max(.15,Math.abs(cs))*1.1);
  PAGEBUF.getContext("2d").clearRect(0,0,W,H);
  if(cs>0)drawPage(PAGEBUF.getContext("2d"),flipI,t);else PAGEBUF.getContext("2d").drawImage(PAPERS[flipI+1],0,0);
  C.save();C.translate(0,PY);C.scale(1,cs);C.translate(0,-PY);
  C.drawImage(PAGEBUF,PX,PY,PW,PH,PX,PY,PW,PH);
  const sh=C.createLinearGradient(0,PY,0,PY+PH);sh.addColorStop(0,`rgba(0,0,0,${.05+.35*(1-Math.abs(cs))})`);sh.addColorStop(1,`rgba(255,240,200,${.15*(1-Math.abs(cs))})`);C.fillStyle=sh;C.fillRect(PX,PY,PW,PH);
  C.restore()}
 else drawPage(C,pg,t);
 // cover opens at the start
 if(t<COVER[1]){const k=eio(clamp((t-COVER[0])/(COVER[1]-COVER[0]))),cs=Math.cos(k*Math.PI);
  C.fillStyle=`rgba(0,0,0,${.4*Math.sin(k*Math.PI)})`;C.fillRect(PX,PY,PW,PH);
  if(cs>0){C.save();C.translate(0,132);C.scale(1,cs);C.translate(0,-132);C.drawImage(COVERC,0,0);C.fillStyle=`rgba(0,0,0,${.4*(1-cs)})`;C.fillRect(36,132,1008,1700);C.restore()}}
 if(t>1.0&&!(flipI>=0))drawPen(C,penAt(t),t);
 C.restore();
 // warm lamp light from the top left, dust in the light, vignette, grain
 C.globalCompositeOperation="soft-light";const lg=C.createRadialGradient(240+Math.sin(t*.3)*20,300,50,300,500,1500);lg.addColorStop(0,"rgba(255,220,150,.55)");lg.addColorStop(1,"rgba(0,0,0,.35)");C.fillStyle=lg;C.fillRect(0,0,W,H);C.globalCompositeOperation="source-over";
 C.globalCompositeOperation="lighter";for(const d of DUST){const x=(d[0]+t*d[2]*14)%W,y=(d[1]+Math.sin(t*.4+d[3]*6)*30+t*d[2]*8)%H,beam=clamp(1-Math.abs((x*.7-y*.45)-60)/420);if(beam<=0)continue;C.fillStyle=`rgba(255,235,200,${.35*beam*d[3]})`;C.beginPath();C.arc(x,y,d[4],0,TAU);C.fill()}C.globalCompositeOperation="source-over";
 const v=C.createRadialGradient(540,900,520,540,960,1250);v.addColorStop(0,"rgba(0,0,0,0)");v.addColorStop(1,"rgba(10,4,0,.62)");C.fillStyle=v;C.fillRect(0,0,W,H);
 C.globalAlpha=.07;C.drawImage(GRAIN[Math.floor(t*24)%GRAIN.length],0,0,W,H);C.globalAlpha=1;
 const fb=Math.max(clamp(1-t/.3),clamp((t-END+.6)/.6));if(fb>0){C.fillStyle=`rgba(0,0,0,${fb})`;C.fillRect(0,0,W,H)}}

/* ---------- sound cues for sound.py ---------- */
function cues(){const out={write:[],flip:FLIPS.map(f=>f),cover:COVER[0],stamp:[],coins:[],sticky:[],thumb:[],end:END};
 PAGES.forEach(p=>p.items.forEach(it=>{if(it.k==="text")it.words.forEach(w=>{out.write.push([w.tb0,w.tb1,it.size]);if(w.hy>=0)out.write.push([w.th0,w.th1,it.size*.7])});
  if(it.k==="path")it.subs.forEach(s=>out.write.push([s.t0,s.t1,40]));if(it.k==="stamp")out.stamp.push(it.t);if(it.k==="coins")out.coins.push(it.t);if(it.k==="sticky")out.sticky.push(it.t);if(it.k==="thumb")out.thumb.push(it.t)}));
 return out}

window.REEL={W,H,END,draw,cues,init:async function(canvas){C=canvas.getContext("2d");
 await Promise.all(["400 52px Kalam","700 52px Kalam","800 92px Mukta"].map(f=>document.fonts.load(f,"मूलांक 1 ₹")));
 SVG=document.createElementNS(svgNS,"svg");SVG.setAttribute("style","position:absolute;width:0;height:0;visibility:hidden");document.body.appendChild(SVG);
 INKT=inkTex();
 PAGES.forEach((p,pi)=>{p.pre.forEach(prepText);p.items.forEach(it=>{if(it.k==="text")prepText(it);if(it.k==="path")prepPath(it);if(it.k==="stamp"){prepStamp(it);STAMPS.push(it.t)}
   if(it.k==="text"||it.k==="path"){it.pg=pi;STROKES.push(it)}})});
 GANESH_IT=PAGES[4].items.find(it=>it.k==="path"&&it.d===ganesh);
 STROKES.sort((a,b)=>a.t0-b.t0);
 DESK=desk();COVERC=coverCanvas();PAPERS=PAGES.map(paper);
 PAGEBUF=document.createElement("canvas");PAGEBUF.width=W;PAGEBUF.height=H;
 for(let i=0;i<4;i++)GRAIN.push(noiseCanvas(270,480,255));
 for(let i=0;i<90;i++)DUST.push([rnd()*W,rnd()*H,.3+rnd(),rnd(),1+rnd()*2.5]);
}};
})();
