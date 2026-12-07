// Moolank 1, December 2026 — cinematic reel engine (v2). Everything is drawn in code on one canvas.
// draw(t) is stateless: any moment can be drawn on its own, so the player can seek and the renderer can export frames.
// Hero: ~3200 gold particles that morph between shapes (dates -> 1 -> 2026 -> burst -> 1 -> 1 vs 8 -> ₹ ...).
(function(){
const W=1080,H=1920,CX=540,HY=960;
let S=97;const rnd=()=>(S=S*16807%2147483647)/2147483647;
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
const lerp=(a,b,k)=>a+(b-a)*k;
const eio=k=>k<.5?4*k*k*k:1-Math.pow(-2*k+2,3)/2;
const eout=k=>1-Math.pow(1-k,3);
const eback=k=>{const c=1.7;return 1+(c+1)*Math.pow(k-1,3)+c*Math.pow(k-1,2)};
const win=(t,a,b,fi=.25,fo=.25)=>clamp((t-a)/fi)*clamp((b-t)/fo);

/* ---------------- script timing (seconds in voice/take1.mp3) ---------------- */
// Captions: one phrase on screen at a time, words appear as they are spoken. *word* = gold.
const PHRASES=[
 [["अगर",0.0],["आपका",0.5],["जन्म",0.8],["*1,*",1.29],["*10,*",1.94],["*19*",2.68],["या",3.40],["*28*",3.65],["तारीख",4.57],["को",4.82],["हुआ है",4.92]],
 [["तो",5.45],["*दिसंबर*",5.7],["*2026*",6.59],["आपके",7.81],["लिए",8.02],["कई",8.22],["*अच्छे*",8.42],["*अवसर*",8.66],["लेकर",9.23],["आ सकता है",9.36]],
 [["मूलांक",9.92],["*1*",10.2],["वालों",10.51],["के लिए",10.8],["इस",11.25],["महीने",11.5],["ज़्यादातर",12.65],["*अंकों*",13.0],["का साथ",13.3],["*अनुकूल*",13.72],["रहेगा",14.1]],
 [["हालांकि",14.94],["अंक",15.47],["*8*",15.82],["का",16.08],["*विरोध*",16.25]],
 [["*पैसों*",16.99],["के मामलों में",17.38],["*सावधानी*",18.1],["बरतने",18.71],["का",19.0],["संकेत",19.18],["दे रहा है",19.36]],
];
const PH_END=[5.3,9.6,14.6,16.9,20.2];
const SHOTS=[ // title, title time, title colour
 {t0:0,   t1:5.4, title:"आपकी जन्म तारीख?", at:.15},
 {t0:5.4, t1:9.9, title:"दिसंबर", at:5.6},
 {t0:9.9, t1:14.9,title:"मूलांक 1", at:9.95},
 {t0:14.9,t1:20.3,title:"अंक 8 का विरोध", at:15.3, hot:true},
];
const TOPICS=["करियर","पैसा","परिवार","प्रेम","सेहत","उपाय"];
const FLASH=[[0.05,.9],[4.48,.55],[6.45,.4],[8.66,.6],[9.86,.45],[14.9,.5],[16.25,1]];
const SHAKE=[[16.25,22,.7],[4.5,8,.35],[18.1,10,.35]];
const IGN=[1.29,1.94,2.68,3.65]; // dates light up

/* ---------------- particles and their shapes ---------------- */
const N=3200;
const PR=[];for(let i=0;i<N;i++)PR.push([rnd(),rnd(),rnd(),rnd(),rnd()]);
const ST={};
function sample(draw,n,step=4){
 const c=document.createElement("canvas");c.width=W;c.height=H;const x=c.getContext("2d");x.fillStyle="#fff";x.strokeStyle="#fff";draw(x);
 const d=x.getImageData(0,0,W,H).data,pts=[];
 for(let y=0;y<H;y+=step)for(let xx=0;xx<W;xx+=step)if(d[(y*W+xx)*4+3]>120)pts.push([xx,y]);
 for(let i=pts.length-1;i>0;i--){const j=Math.floor(rnd()*(i+1));[pts[i],pts[j]]=[pts[j],pts[i]]}
 return pts}
function state(pts,opt={}){const pos=new Float32Array(N*2),grp=new Uint8Array(N);
 for(let i=0;i<N;i++){const p=pts[i%pts.length];pos[2*i]=p[0]+(PR[i][3]-.5)*3;pos[2*i+1]=p[1]+(PR[i][4]-.5)*3;grp[i]=p[2]||0}
 return Object.assign({pos,grp,col:opt.col||"gold",alpha:opt.alpha||1},opt)}
const txt=(s,font,x,y)=>c=>{c.font=font;c.textAlign="center";c.textBaseline="middle";c.fillText(s,x,y)};
function build(){
 // scatter: a wide ring around the screen
 ST.scatter=state(Array.from({length:N},()=>{const a=rnd()*6.283,r=900+rnd()*900;return [CX+Math.cos(a)*r,HY+Math.sin(a)*r]}),{alpha:.0});
 // 1 / 10 / 19 / 28 in a 2x2 grid, tagged by date so each can light on its word
 const g=[["1",330,830],["10",750,830],["19",330,1130],["28",750,1130]];
 let all=[];g.forEach(([s,x,y],k)=>{sample(txt(s,"700 250px Cinzel",x,y),0,5).forEach(p=>all.push([p[0],p[1],k]))});
 for(let i=all.length-1;i>0;i--){const j=Math.floor(rnd()*(i+1));[all[i],all[j]]=[all[j],all[i]]}
 ST.dates=state(all);
 ST.one=state(sample(txt("1","700 760px Cinzel",CX,1000)),{gain:.6});
 ST.y2026=state(sample(txt("2026","700 300px Cinzel",CX,1000),0,4));
 ST.burst=state(Array.from({length:N},(_,i)=>{const p=ST.y2026.pos,a=-Math.PI/2+(PR[i][0]-.5)*5.2,r=250+PR[i][1]*700;return [p[2*i]+Math.cos(a)*r,p[2*i+1]+Math.sin(a)*r*0.9-120]}),{alpha:.5});
 ST.oneC=state(sample(txt("1","700 440px Cinzel",CX,990)),{gain:.45});
 const L=sample(txt("1","700 520px Cinzel",300,980)),R=sample(txt("8","700 520px Cinzel",790,980));
 ST.split=state(Array.from({length:N},(_,i)=>i<N*.55?L[i%L.length]:[...R[i%R.length],1]),{gain:.55});
 const ru=sample(txt("₹","800 640px Mukta",CX,1000));
 ST.rupee=state(Array.from({length:N},(_,i)=>[...ru[i%ru.length],i<N*.55?0:1]),{gain:.6});
}
// timeline of shape changes: t start, d duration, spread (stagger), swirl (px)
const TL=[
 {t:-1,st:"scatter"},
 {t:0.05,d:1.0,st:"dates",spread:.5,swirl:160},
 {t:4.45,d:.75,st:"one",spread:.25,swirl:90},
 {t:6.45,d:.85,st:"y2026",spread:.35,swirl:170},
 {t:8.66,d:1.0,st:"burst",spread:.12,swirl:30,ease:eout},
 {t:9.86,d:1.0,st:"oneC",spread:.35,swirl:180},
 {t:14.9,d:.65,st:"split",spread:.25,swirl:100},
 {t:16.95,d:.85,st:"rupee",spread:.3,swirl:140},
];

/* ---------------- sprites and cached layers ---------------- */
const SPR={};
function sprite(r,g,b){const c=document.createElement("canvas");c.width=c.height=48;const x=c.getContext("2d");const gr=x.createRadialGradient(24,24,0,24,24,24);
 gr.addColorStop(0,`rgba(255,255,255,1)`);gr.addColorStop(.18,`rgba(${r},${g},${b},.95)`);gr.addColorStop(.5,`rgba(${r},${g},${b},.25)`);gr.addColorStop(1,`rgba(${r},${g},${b},0)`);x.fillStyle=gr;x.fillRect(0,0,48,48);return c}
let YANTRA,STARS=[],RAYS;
function makeLayers(){
 SPR.gold=sprite(255,190,70);SPR.hot=sprite(255,236,170);SPR.blue=sprite(110,160,255);SPR.red=sprite(255,80,60);
 // yantra (sacred geometry) drawn once
 YANTRA=document.createElement("canvas");YANTRA.width=YANTRA.height=1400;const y=YANTRA.getContext("2d");y.translate(700,700);y.strokeStyle="#f2c14e";y.lineWidth=2.2;
 [660,600,540].forEach(r=>{y.beginPath();y.arc(0,0,r,0,7);y.stroke()});
 for(let i=0;i<16;i++){y.save();y.rotate(i*Math.PI/8);y.beginPath();y.moveTo(0,-540);y.quadraticCurveTo(70,-470,0,-400);y.quadraticCurveTo(-70,-470,0,-540);y.stroke();y.restore()}
 const tri=(s,up,dy)=>{y.beginPath();const k=up?-1:1;y.moveTo(0,dy+k*s);y.lineTo(s*.95,dy-k*s*.55);y.lineTo(-s*.95,dy-k*s*.55);y.closePath();y.stroke()};
 [[380,1,-40],[300,1,-10],[220,1,20],[150,1,40],[390,0,40],[320,0,10],[250,0,-15],[180,0,-35],[110,0,-50]].forEach(a=>tri(...a));
 y.beginPath();y.arc(0,0,12,0,7);y.fillStyle="#f2c14e";y.fill();
 for(let i=0;i<420;i++)STARS.push([rnd()*W,rnd()*H,rnd()*1.8+.4,rnd(),1+Math.floor(rnd()*3)]);
 RAYS=document.createElement("canvas");RAYS.width=RAYS.height=1600;const r=RAYS.getContext("2d");r.translate(800,800);
 for(let i=0;i<36;i++){r.rotate(Math.PI*2/36);const g=r.createLinearGradient(0,0,0,-800);g.addColorStop(0,"rgba(255,214,120,.55)");g.addColorStop(1,"rgba(255,214,120,0)");r.fillStyle=g;r.beginPath();r.moveTo(-6,0);r.lineTo(-(i%2?26:48),-800);r.lineTo(i%2?26:48,-800);r.lineTo(6,0);r.fill()}
}

/* ---------------- drawing ---------------- */
let C;
function stateAt(t){let k=0;for(let i=0;i<TL.length;i++)if(TL[i].t<=t)k=i;return k}
function particles(t){
 const k=stateAt(t),cur=TL[k],prev=TL[Math.max(0,k-1)],A=ST[prev.st],B=ST[cur.st];
 const ease=cur.ease||eio,d=cur.d||1,sp=cur.spread||0,sw=cur.swirl||0;
 C.globalCompositeOperation="lighter";
 const cool=clamp((t-14.9)/.5)*(t<20.4?1:0);
 for(let i=0;i<N;i++){const pr=PR[i];
  let e=k===0?1:clamp((t-cur.t-pr[0]*sp*d)/d);const ee=ease(e);
  const ax=A.pos[2*i],ay=A.pos[2*i+1],bx=B.pos[2*i],by=B.pos[2*i+1];
  let x=lerp(ax,bx,ee),y=lerp(ay,by,ee);
  if(sw&&e>0&&e<1){const dx=bx-ax,dy=by-ay,l=Math.hypot(dx,dy)||1,s=Math.sin(Math.PI*e)*sw*(pr[1]-.5)*2;x+=-dy/l*s;y+=dx/l*s}
  x+=Math.sin(t*(1.1+pr[2]*2)+pr[3]*6.28)*2.6;y+=Math.cos(t*(1.3+pr[1]*2)+pr[4]*6.28)*2.6;
  let a=lerp(A.alpha,B.alpha,ee)*lerp(A.gain||1,B.gain||1,ee);
  let size=5.5+pr[1]*7.5,spr=SPR.gold;
  // dates: dim until spoken, then hot
  const st=e<.5?A:B;
  if(st===ST.dates){const lit=clamp((t-IGN[st.grp[i]])/.25);a*=.28+.72*lit;if(lit>0&&t-IGN[st.grp[i]]<.6&&pr[2]<.5)spr=SPR.hot;size*=1+.5*Math.max(0,1-(t-IGN[st.grp[i]])/.5)*(lit>0)}
  if((st===ST.split||st===ST.rupee)&&st.grp[i]===1)spr=SPR.blue;
  if(st===ST.rupee&&t>18.05&&pr[2]<.35)spr=(Math.sin(t*9)>0?SPR.red:spr);
  if(pr[2]>.96)spr=SPR.hot;
  if(cool>0&&spr===SPR.gold&&st!==ST.split&&st!==ST.rupee&&pr[3]<cool*.4)spr=SPR.blue;
  if(a<=.01)continue;
  C.globalAlpha=a*(.32+.4*Math.sin(t*3+pr[4]*20)**2);
  C.drawImage(spr,x-size,y-size,size*2,size*2)}
 C.globalAlpha=1;C.globalCompositeOperation="source-over"}
function background(t){
 const cool=clamp((t-14.9)/.4);
 const g=C.createRadialGradient(CX,900,50,CX,900,1300);
 g.addColorStop(0,cool?`rgb(${lerp(42,22,cool)},${lerp(28,40,cool)},${lerp(110,90,cool)})`:"#2a1c6e");g.addColorStop(.45,cool?`rgb(${lerp(22,12,cool)},${lerp(14,22,cool)},${lerp(70,52,cool)})`:"#160e46");g.addColorStop(1,"#05040f");
 C.fillStyle=g;C.fillRect(0,0,W,H);
 // drifting nebula
 C.globalCompositeOperation="lighter";
 [[300,600,520,"120,40,160"],[820,1300,600,"200,60,120"],[700,500,420,"40,90,170"],[260,1500,480,"150,90,30"]].forEach(([x,y,r,c],i)=>{
  const xx=x+Math.sin(t*.12+i)*60,yy=y+Math.cos(t*.1+i*2)*50;const n=C.createRadialGradient(xx,yy,0,xx,yy,r);n.addColorStop(0,`rgba(${c},.20)`);n.addColorStop(1,`rgba(${c},0)`);C.fillStyle=n;C.fillRect(xx-r,yy-r,r*2,r*2)});
 // stars with parallax
 for(const [x,y,r,ph,l] of STARS){const yy=(y+t*l*6)%H;C.globalAlpha=.25+.6*Math.abs(Math.sin(t*1.4+ph*9));C.fillStyle=ph<.3?"#ffd98a":"#fff";C.fillRect(x,yy,r,r)}
 C.globalAlpha=1;C.globalCompositeOperation="source-over";
 // turning yantra behind the hero
 C.save();C.translate(CX,1000);C.rotate(t*.06);const sc=.95+.03*Math.sin(t*.5);C.scale(sc,sc);C.globalAlpha=.11+.05*Math.sin(t*.8);C.drawImage(YANTRA,-700,-700);C.restore();C.globalAlpha=1;
 // sun rays behind the hero (December, Moolank 1)
 const ra=win(t,5.6,14.9,.8,.5)*.5+win(t,0,5.4,.5,.3)*.18;
 if(ra>0){C.save();C.globalCompositeOperation="lighter";C.globalAlpha=ra;C.translate(CX,1000);C.rotate(t*.08);C.drawImage(RAYS,-800,-800);C.restore();C.globalAlpha=1;C.globalCompositeOperation="source-over"}
 // core glow
 const cg=C.createRadialGradient(CX,1000,0,CX,1000,520);cg.addColorStop(0,`rgba(255,200,90,${.22+.06*Math.sin(t*2)})`);cg.addColorStop(1,"rgba(255,200,90,0)");
 C.globalCompositeOperation="lighter";C.fillStyle=cg;C.fillRect(0,400,W,1200);C.globalCompositeOperation="source-over";
}
function goldText(s,x,y,size,font="Tiro",col){
 C.font=`${size}px ${font}`;C.textAlign="center";C.textBaseline="alphabetic";
 const g=C.createLinearGradient(0,y-size*.8,0,y+size*.1);
 if(col==="hot"){g.addColorStop(0,"#ffe0d0");g.addColorStop(.55,"#ff7a5a");g.addColorStop(1,"#b8301c")}else{g.addColorStop(0,"#fff6d0");g.addColorStop(.55,"#f4c75a");g.addColorStop(1,"#c48a26")}
 C.lineJoin="round";C.lineWidth=size*.09;C.strokeStyle="#1a0d05";C.strokeText(s,x,y+size*.05);
 C.shadowColor=col==="hot"?"rgba(255,90,60,.7)":"rgba(255,200,90,.6)";C.shadowBlur=30;C.fillStyle=g;C.fillText(s,x,y);C.shadowBlur=0}
function titles(t){
 for(const s of SHOTS){const a=win(t,s.at,s.t1,.35,.25);if(a<=0)continue;
  const k=eback(clamp((t-s.at)/.45));C.save();C.globalAlpha=a;C.translate(CX,520);C.scale(.6+.4*k,.6+.4*k);goldText(s.title,0,0,s.title.length>12?96:120,"Tiro",s.hot?"hot":null);C.restore()}
}
function ui(t){
 // header pill
 C.font="700 34px Mukta";C.textAlign="center";C.textBaseline="middle";
 const hw=C.measureText("✦  मूलांक 1 · दिसंबर 2026  ✦").width+56;
 C.fillStyle="rgba(12,8,36,.65)";C.strokeStyle="#c9973a";C.lineWidth=2.5;rr(CX-hw/2,200,hw,62,31);C.fill();C.stroke();
 C.fillStyle="#f6d27a";C.fillText("✦  मूलांक 1 · दिसंबर 2026  ✦",CX,233);
 // topic tracker: the promise of what is coming
 const tw=152,gap=10,x0=CX-(TOPICS.length*tw+(TOPICS.length-1)*gap)/2,ty=290,intro=clamp((t-5.0)/.6);
 C.font="700 31px Mukta";
 TOPICS.forEach((s,i)=>{const x=x0+i*(tw+gap),pop=eback(clamp((t-5.0-i*.08)/.4));C.save();C.translate(x+tw/2,ty+24);C.scale(.4+.6*pop||.001,.4+.6*pop||.001);C.globalAlpha=Math.max(.0,intro)*.85;
  C.fillStyle="rgba(20,14,50,.7)";C.strokeStyle="rgba(242,193,78,.45)";C.lineWidth=2;rr(-tw/2,-24,tw,48,24);C.fill();C.stroke();C.fillStyle="#bfb4e6";C.fillText(s,0,2);C.restore()});
 if(t>4.9&&t<9.9){const a=win(t,5.0,9.6,.4,.4);C.globalAlpha=a;C.font="700 30px Mukta";C.fillStyle="#ffe3a0";C.fillText("आज जानेंगे ↓ अंत तक देखें",CX,372);C.globalAlpha=1}
}
function rr(x,y,w,h,r){C.beginPath();C.moveTo(x+r,y);C.arcTo(x+w,y,x+w,y+h,r);C.arcTo(x+w,y+h,x,y+h,r);C.arcTo(x,y+h,x,y,r);C.arcTo(x,y,x+w,y,r);C.closePath()}
function captions(t){
 let p=-1;for(let i=0;i<PHRASES.length;i++)if(t>=PHRASES[i][0][1]-.05&&t<PH_END[i]+.25)p=i;if(p<0)return;
 const ws=PHRASES[p].filter(w=>t>=w[1]-.04);if(!ws.length)return;
 const fade=clamp((PH_END[p]+.25-t)/.25);
 const items=PHRASES[p].map(([w,at])=>{const hi=w.startsWith("*");const s=w.replace(/\*/g,"");const f=hi?"800 76px Mukta":"800 64px Mukta";C.font=f;return {s,hi,at,f,w:C.measureText(s).width}});
 const lines=[[]];let lw=0;for(const it of items){if(lw+it.w>900&&lines[lines.length-1].length){lines.push([]);lw=0}lines[lines.length-1].push(it);lw+=it.w+20}
 C.textBaseline="alphabetic";C.textAlign="left";
 lines.forEach((ln,li)=>{const tot=ln.reduce((s,it)=>s+it.w,0)+20*(ln.length-1);let x=CX-tot/2;const y=1470+li*92-(lines.length-1)*46;
  for(const it of ln){const age=t-it.at;if(age>=-.04){const k=eback(clamp(age/.22));C.save();C.globalAlpha=clamp(age/.12+.3)*fade;C.translate(x+it.w/2,y-24);C.scale(.7+.3*k,.7+.3*k);C.font=it.f;C.lineJoin="round";C.lineWidth=14;C.strokeStyle="rgba(8,5,24,.95)";C.strokeText(it.s,-it.w/2,24);
    if(it.hi){const g=C.createLinearGradient(0,-40,0,30);g.addColorStop(0,"#fff4c4");g.addColorStop(.6,"#ffc845");g.addColorStop(1,"#e08a1c");C.fillStyle=g;C.shadowColor="rgba(255,190,60,.8)";C.shadowBlur=24}else C.fillStyle="#fffaf0";
    C.fillText(it.s,-it.w/2,24);C.restore()}
   x+=it.w+20}});
}
function extras(t){
 // hook: "adds up to 1" tags fly into the centre as the dates merge into one big 1
 [[750,830,"1+0"],[330,1130,"1+9"],[750,1130,"2+8"]].forEach(([x,y,s],i)=>{const a=win(t,3.95+i*.12,4.75,.2,.2);if(a<=0)return;const m=eio(clamp((t-4.42)/.33));
  const xx=lerp(x+90,CX,m),yy=lerp(y-130,1000,m);C.save();C.globalAlpha=a;C.font="800 44px Mukta";C.textAlign="center";C.textBaseline="middle";const w=C.measureText(s+" = 1").width+40;
  C.fillStyle="#c0392b";C.strokeStyle="#ffd9a0";C.lineWidth=3;rr(xx-w/2,yy-30,w,60,30);C.fill();C.stroke();C.fillStyle="#fff4c4";C.fillText(s+" = 1",xx,yy+2);C.restore()});
 // shockwave rings
 [[4.5,"255,214,120"],[9.95,"255,214,120"],[16.25,"255,110,80"]].forEach(([at,c])=>{const k=(t-at)/.9;if(k<0||k>1)return;C.strokeStyle=`rgba(${c},${1-k})`;C.lineWidth=14*(1-k)+2;C.beginPath();C.arc(CX,1000,80+k*700,0,7);C.stroke()});
 // Moolank 1: the eight other numbers orbit; beams join the friendly ones, 8 stays dark
 const oa=win(t,10.3,14.95,.5,.3);
 if(oa>0){const rot=t*.12;for(let n=2;n<=9;n++){const ang=-Math.PI/2+(n-2)*Math.PI/4+rot,x=CX+Math.cos(ang)*330,y=980+Math.sin(ang)*255,bad=n===8,ap=eback(clamp((t-10.3-(n-2)*.1)/.4));
  const beam=bad?0:clamp((t-(11.2+(n-2)*.28))/.35);
  if(beam>0){C.save();C.globalCompositeOperation="lighter";C.globalAlpha=oa*(.5+.3*Math.sin(t*6+n));C.strokeStyle="#ffd36a";C.lineWidth=6;C.shadowColor="#ffc845";C.shadowBlur=20;C.beginPath();C.moveTo(CX+Math.cos(ang)*120,990+Math.sin(ang)*150);C.lineTo(lerp(CX+Math.cos(ang)*120,x-Math.cos(ang)*58,beam),lerp(990+Math.sin(ang)*150,y-Math.sin(ang)*58,beam));C.stroke();C.restore()}
  C.save();C.globalAlpha=oa;C.translate(x,y);C.scale(ap,ap);
  C.beginPath();C.arc(0,0,56,0,7);C.fillStyle=bad?"#121628":"#1b1450";C.fill();C.lineWidth=5;C.strokeStyle=bad?"#3e4866":"#f2c14e";C.stroke();
  C.font="700 62px Cinzel";C.textAlign="center";C.textBaseline="middle";C.fillStyle=bad?"#56607e":"#ffd36a";C.fillText(n,0,6);
  if(beam>=1){const pk=eback(clamp((t-(11.55+(n-2)*.28))/.3));C.translate(40,-40);C.scale(pk,pk);C.beginPath();C.arc(0,0,20,0,7);C.fillStyle=t>13.72?"#2fdc7f":"#2fbf71";C.fill();C.strokeStyle="#e8ffe9";C.lineWidth=3;C.stroke();C.beginPath();C.moveTo(-9,0);C.lineTo(-2,7);C.lineTo(10,-7);C.stroke()}
  if(bad&&t>13.72){C.strokeStyle="#ff5a3c";C.lineWidth=7;C.beginPath();C.moveTo(-26,-26);C.lineTo(26,26);C.moveTo(26,-26);C.lineTo(-26,26);C.stroke()}
  C.restore()}}
 // 8 opposes 1: lightning strike between them
 const la=t>=16.2&&t<16.95?1:0;
 if(la){S=1234+Math.floor(t*30);C.save();C.globalCompositeOperation="lighter";C.strokeStyle="#ffefe0";C.shadowColor="#ff5a3c";C.shadowBlur=40;
  for(let b=0;b<2;b++){C.lineWidth=b?4:10;C.globalAlpha=b?1:.5;C.beginPath();let x=560,y=560;C.moveTo(x,y);for(let s=0;s<12;s++){x=545+(rnd()-.5)*120;y+=60;C.lineTo(x,y)}C.stroke()}C.restore()}
 // warning: "सावधान!" stamp on the ₹
 const wa=win(t,18.05,20.3,.01,.3);
 if(wa>0){const k=clamp((t-18.05)/.25),s=lerp(2.6,1,eout(k));C.save();C.globalAlpha=wa*clamp(k*3);C.translate(CX,1300-110);C.rotate(-.08);C.scale(s,s);C.font="800 64px Mukta";C.textAlign="center";C.textBaseline="middle";const w=C.measureText("सावधान!").width+60;
  C.fillStyle="#e0413a";C.strokeStyle="#fff3d0";C.lineWidth=6;rr(-w/2,-50,w,100,18);C.fill();C.stroke();C.fillStyle="#fff";C.fillText("सावधान!",0,4);C.restore();
  const p=(Math.sin(t*8)+1)/2;C.strokeStyle=`rgba(255,80,60,${.35+.35*p})`;C.lineWidth=8;C.beginPath();C.arc(CX,1000,360+p*20,0,7);C.stroke()}
}
function flash(t){let a=0;for(const [at,s] of FLASH){const k=(t-at)/.35;if(k>=0&&k<1)a=Math.max(a,s*(1-k)**2)}
 if(a>0){C.fillStyle=`rgba(255,240,210,${a})`;C.fillRect(0,0,W,H)}}
function vignette(){const g=C.createRadialGradient(CX,900,500,CX,900,1250);g.addColorStop(0,"rgba(0,0,0,0)");g.addColorStop(1,"rgba(0,0,0,.65)");C.fillStyle=g;C.fillRect(0,0,W,H)}
function camera(t){let z=1+.035*clamp(t/20)+.012*Math.sin(t*.7),sx=0,sy=0;
 for(const [at,amp,dur] of SHAKE){const k=(t-at)/dur;if(k>=0&&k<1){const e=amp*(1-k)**2;sx+=Math.sin(t*90)*e;sy+=Math.cos(t*77)*e}}
 // punch-in on the big moments
 [[4.5,.05],[9.9,.04],[16.25,.05]].forEach(([at,p])=>{const k=(t-at)/.6;if(k>=0&&k<1)z+=p*Math.sin(Math.PI*k)});
 C.translate(CX+sx,1000+sy);C.scale(z,z);C.translate(-CX,-1000)}
function draw(t){
 C.setTransform(1,0,0,1,0,0);
 C.save();camera(t);background(t);particles(t);extras(t);C.restore();
 titles(t);vignette();ui(t);captions(t);flash(t);
 // fade from black / to black
 const fb=Math.max(clamp(1-t/.25),clamp((t-(window.REEL_END||20.3)+.4)/.4));if(fb>0){C.fillStyle=`rgba(0,0,0,${fb})`;C.fillRect(0,0,W,H)}
}
window.REEL={W,H,draw,init:async function(canvas){C=canvas.getContext("2d");
 await Promise.all(["700 250px Cinzel","800 64px Mukta","700 30px Mukta","100px Tiro"].map(f=>document.fonts.load(f,"मूलांक 1₹")));
 makeLayers();build();}};
})();
