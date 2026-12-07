// Moolank 1, December 2026: every scene drawn in code (SVG), with its animation.
// A(cls, delay, svg) wraps a part in an animated group; delays are seconds from the start of the shot.
// Animations are plain CSS (anim.css), so the player can pause and seek them with the Web Animations API.
const GOLD="url(#gd)",INK="#2a1a05";
let seed=7;const rnd=()=>(seed=seed*16807%2147483647)/2147483647;
const R=d=>d*Math.PI/180;
const A=(cls,d,inner,st="")=>`<g class="an ${cls}" style="--d:${d}s;${st}">${inner}</g>`;
const DEFS=`<defs>
 <radialGradient id="bg" cx=".5" cy=".36" r=".9"><stop offset="0" stop-color="#2b1f6e"/><stop offset=".45" stop-color="#171046"/><stop offset="1" stop-color="#06061a"/></radialGradient>
 <radialGradient id="cool" cx=".5" cy=".4" r=".9"><stop offset="0" stop-color="#1d2a4e"/><stop offset=".5" stop-color="#121a36"/><stop offset="1" stop-color="#05070f"/></radialGradient>
 <linearGradient id="gd" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff4c4"/><stop offset=".5" stop-color="#f2c14e"/><stop offset="1" stop-color="#b47a1e"/></linearGradient>
 <linearGradient id="gdh" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#b47a1e"/><stop offset=".5" stop-color="#fff0b0"/><stop offset="1" stop-color="#b47a1e"/></linearGradient>
 <linearGradient id="steel" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#d4e2f5"/><stop offset=".5" stop-color="#7d93b8"/><stop offset="1" stop-color="#3d4c6e"/></linearGradient>
 <radialGradient id="glow" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#ffe9a6" stop-opacity=".95"/><stop offset=".4" stop-color="#ffc24a" stop-opacity=".45"/><stop offset="1" stop-color="#ffc24a" stop-opacity="0"/></radialGradient>
 <radialGradient id="greenglow" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#9dffb8" stop-opacity=".9"/><stop offset="1" stop-color="#3ddc84" stop-opacity="0"/></radialGradient>
 <radialGradient id="blueglow" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#bfe4ff" stop-opacity=".9"/><stop offset="1" stop-color="#4aa8ff" stop-opacity="0"/></radialGradient>
 <radialGradient id="pinkglow" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#ff9ab8" stop-opacity=".9"/><stop offset="1" stop-color="#ff4f7b" stop-opacity="0"/></radialGradient>
 <filter id="soft"><feGaussianBlur stdDeviation="6"/></filter>
 <filter id="glw" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
 <clipPath id="up"><rect x="0" y="0" width="540" height="560"/></clipPath>
</defs>`;

/* ---------- backdrop: indigo sky, twinkling star dust, turning number ring ---------- */
function bg(cool){let o=`<rect width="540" height="960" fill="url(#${cool?"cool":"bg"})"/>`;
 let st="",tw="";
 for(let i=0;i<120;i++){const x=rnd()*540,y=rnd()*960,r=rnd()*1.3+.3,c=`<circle cx="${x}" cy="${y}" r="${r}" fill="${rnd()<.3?"#ffd98a":"#fff"}" opacity="${.25+rnd()*.6}"/>`;if(i%6===0)tw+=A("twinkle",-(rnd()*3).toFixed(2),c);else st+=c}
 o+=st+tw;
 let ring=`<g opacity=".16" stroke="#f2c14e" fill="none"><circle cx="270" cy="410" r="250" stroke-width="1.5"/><circle cx="270" cy="410" r="214" stroke-width="1" stroke-dasharray="2 6"/></g>`;
 for(let k=1;k<=9;k++){const a=R(k*40-90);ring+=`<text x="${270+232*Math.cos(a)}" y="${410+232*Math.sin(a)+8}" font-family="Cinzel" font-size="22" text-anchor="middle" fill="#f2c14e" opacity=".22">${k}</text>`}
 o+=`<g class="an ring">${ring}</g>`;
 o+=corner(18,18,1,1)+corner(522,18,-1,1)+corner(18,942,1,-1)+corner(522,942,-1,-1);
 return o}
function corner(x,y,sx,sy){return `<g transform="translate(${x} ${y}) scale(${sx} ${sy})" stroke="url(#gdh)" fill="none" stroke-width="2" opacity=".75"><path d="M0 60V0H60"/><path d="M8 40V8H40" stroke-width="1"/><circle cx="8" cy="8" r="3" fill="#f2c14e"/></g>`}
function spark(x,y,r,c="#fff3c0"){return `<path transform="translate(${x} ${y})" d="M0 ${-r}Q${r*.14} ${-r*.14} ${r} 0Q${r*.14} ${r*.14} 0 ${r}Q${-r*.14} ${r*.14} ${-r} 0Q${-r*.14} ${-r*.14} 0 ${-r}Z" fill="${c}"/>`}
function sparks(n,x0,x1,y0,y1){let o="";for(let i=0;i<n;i++)o+=A("twinkle",-(rnd()*2).toFixed(2),spark(x0+rnd()*(x1-x0),y0+rnd()*(y1-y0),4+rnd()*8));return o}
function rays(cx,cy,r0,r1,n,op=.5,w=6){let o=`<g opacity="${op}">`;for(let i=0;i<n;i++){const a=R(i*360/n);o+=`<path d="M${cx+r0*Math.cos(a-R(w/2))} ${cy+r0*Math.sin(a-R(w/2))}L${cx+r1*Math.cos(a)} ${cy+r1*Math.sin(a)}L${cx+r0*Math.cos(a+R(w/2))} ${cy+r0*Math.sin(a+R(w/2))}Z" fill="url(#gd)"/>`}return o+`</g>`}
const spinRays=(cx,cy,r0,r1,n,op,w)=>`<g class="an rays" style="transform-origin:${cx}px ${cy}px">${rays(cx,cy,r0,r1,n,op,w)}</g>`;
function num(t,x,y,size,fill=GOLD,stroke="#5a3608"){return `<text x="${x}" y="${y}" font-family="Cinzel" font-weight="700" font-size="${size}" text-anchor="middle" fill="${fill}" stroke="${stroke}" stroke-width="${size/40}" paint-order="stroke">${t}</text>`}
function coin(x,y,w=46){return `<ellipse cx="${x}" cy="${y}" rx="${w/2}" ry="${w*.2}" fill="#b47a1e" stroke="#5a3608" stroke-width="2"/><rect x="${x-w/2}" y="${y-8}" width="${w}" height="8" fill="#b47a1e"/><ellipse cx="${x}" cy="${y-8}" rx="${w/2}" ry="${w*.2}" fill="url(#gd)" stroke="#5a3608" stroke-width="2"/><text x="${x}" y="${y-3}" font-family="Mukta" font-weight="800" font-size="${w*.28}" text-anchor="middle" fill="#7a4e0c">₹</text>`}
function person(x,y,s=1,c=GOLD){return `<g transform="translate(${x} ${y}) scale(${s})" fill="${c}"><circle cx="0" cy="-92" r="17"/><path d="M-26 0V-48Q-26 -70 0 -70Q26 -70 26 -48V0Z"/></g>`}
function heartP(x,y,r,fill="#ff5d86",rot=0){const k=r/10;return `<path transform="translate(${x} ${y}) rotate(${rot}) scale(${k})" d="M0 4C-2-2-10-2-10 4C-10 9-3 13 0 17C3 13 10 9 10 4C10-2 2-2 0 4Z" fill="${fill}"/>`}
const diyaAt=(x,y,s=1)=>`<g transform="translate(${x} ${y}) scale(${s})"><circle cy="-22" r="24" fill="url(#glow)"/><path d="M-26-4Q0 20 26-4Z" fill="#c9651c" stroke="#5a3608" stroke-width="2"/></g>`+A("flicker",-(rnd()).toFixed(2),`<path transform="translate(${x} ${y}) scale(${s})" d="M0-6C-8-18 0-30 2-36C6-26 9-18 0-6Z" fill="#ffd36a"/>`);

/* ---------- scenes (visual zone ~ y 190..620); delays in seconds from the shot start ---------- */
const S={};
// Hook 0.0-5.4: dates light up as they are spoken, then the "adds up to 1" tags.
S.hook=()=>{let o=`<rect x="70" y="210" width="400" height="410" rx="22" fill="#120d3a" stroke="url(#gd)" stroke-width="3"/><rect x="70" y="210" width="400" height="58" rx="22" fill="#2a1f6e"/><rect x="70" y="246" width="400" height="22" fill="#2a1f6e"/>
 <text x="270" y="248" font-family="Mukta" font-weight="700" font-size="24" text-anchor="middle" fill="#f6d27a">जन्म तिथि</text>`;
 [130,410].forEach(x=>o+=`<rect x="${x-6}" y="196" width="12" height="30" rx="6" fill="url(#gd)"/>`);
 const hot={1:1.3,10:1.9,19:2.5,28:3.2};
 for(let d=1;d<=31;d++){const c=(d-1)%7,r=Math.floor((d-1)/7),x=110+c*53.3,y=305+r*60;
  o+=A("fade",(0.15+d*0.02).toFixed(2),`<text x="${x}" y="${y}" font-family="Cinzel" font-size="18" text-anchor="middle" fill="#8f86c4">${d}</text>`);
  if(hot[d]!==undefined)o+=A("pop",hot[d],`<circle cx="${x}" cy="${y-8}" r="34" fill="url(#glow)"/><circle cx="${x}" cy="${y-8}" r="23" fill="url(#gd)" stroke="#fff4c4" stroke-width="2"/><text x="${x}" y="${y}" font-family="Cinzel" font-weight="700" font-size="22" text-anchor="middle" fill="${INK}">${d}</text>`)}
 o+=[[135,"10 → 1+0 = 1"],[270,"19 → 1+9 = 10 → 1"],[405,"28 → 2+8 = 10 → 1"]].map(([x,t],i)=>{const w=i?128:104;return A("rise",3.8+i*.35,`<g font-family="Mukta" font-weight="800" text-anchor="middle"><rect x="${x-w/2}" y="570" width="${w}" height="26" rx="13" fill="#c0392b" stroke="#ffd9a0"/><text x="${x}" y="589" fill="#fff4c4" font-size="${i?14:15}">${t}</text></g>`)}).join("");
 return o};
// December 5.4-9.9: temple doors swing open on "अवसर", light pours out.
S.dec=()=>{let o=A("fade",1.6,`<circle cx="270" cy="430" r="230" fill="url(#glow)" opacity=".7"/>`+spinRays(270,430,40,320,28,.35,5));
 const arch=`M150 600V380Q150 300 205 280Q250 262 270 225Q290 262 335 280Q390 300 390 380V600Z`;
 o+=`<path d="${arch}" fill="#fff4d0" opacity=".92"/>`+num("2026",270,470,74,"#6a4108","#fff4c4");
 o+=`<clipPath id="archc"><path d="${arch}"/></clipPath><g clip-path="url(#archc)">`
  +A("doorL",1.6,`<rect x="150" y="220" width="120" height="380" fill="#7a4e0c" stroke="#f2c14e" stroke-width="3"/><rect x="168" y="400" width="84" height="170" fill="none" stroke="#f2c14e" stroke-width="2"/><circle cx="256" cy="420" r="6" fill="#f2c14e"/>`)
  +A("doorR",1.6,`<rect x="270" y="220" width="120" height="380" fill="#7a4e0c" stroke="#f2c14e" stroke-width="3"/><rect x="288" y="400" width="84" height="170" fill="none" stroke="#f2c14e" stroke-width="2"/><circle cx="284" cy="420" r="6" fill="#f2c14e"/>`)+`</g>`;
 o+=`<path d="${arch}" fill="none" stroke="url(#gd)" stroke-width="10"/><path d="M110 610H430" stroke="url(#gdh)" stroke-width="8" stroke-linecap="round"/>`;
 o+=A("fade",2.2,sparks(14,110,430,240,600));
 return A("push",0,o)};
// Moolank 1, 9.9-14.9: the big 1, then friendly numbers join it one by one; 8 stays dark.
S.friends=()=>{let o=`<circle cx="270" cy="410" r="150" fill="url(#glow)"/>`+spinRays(270,410,70,175,16,.55,8);
 for(let k=2;k<=9;k++){const a=R((k-2)*45-90),x=270+175*Math.cos(a),y=410+175*Math.sin(a),bad=k===8,d=(1.2+(k-2)*.35).toFixed(2);
  let g=`<circle cx="${x}" cy="${y}" r="29" fill="${bad?"#141a33":"#1b1450"}" stroke="${bad?"#4a5576":"url(#gd)"}" stroke-width="3"/>`+num(k,x,y+12,32,bad?"#5d6a8c":GOLD,bad?"#0b0f1e":"#5a3608");
  if(!bad)o+=A("draw",d,`<line pathLength="1" x1="${270+78*Math.cos(a)}" y1="${410+78*Math.sin(a)}" x2="${x-30*Math.cos(a)}" y2="${y-30*Math.sin(a)}" stroke="url(#gdh)" stroke-width="4" stroke-linecap="round"/>`);
  o+=A("pop",(0.3+(k-2)*.08).toFixed(2),g);
  if(!bad)o+=A("pop",(+d+.35).toFixed(2),`<circle cx="${x+22}" cy="${y-22}" r="10" fill="#2fbf71" stroke="#e8ffe9" stroke-width="2"/><path d="M${x+17} ${y-22}l4 4 7-8" fill="none" stroke="#fff" stroke-width="2.5" stroke-linecap="round"/>`)}
 o+=A("pop",0,`<circle cx="270" cy="410" r="74" fill="#1b1450" stroke="url(#gd)" stroke-width="6"/>`+num("1",270,450,112))+A("pulse",.6,`<circle cx="270" cy="410" r="84" fill="none" stroke="#fff4c4" stroke-width="2" opacity=".6"/>`);
 return o};
// 8 opposes 14.9-20.1: hard cut to cool colours, lightning strike + shake, coins wobble.
S.eight=()=>{let o=A("fromL",0,`<circle cx="150" cy="390" r="120" fill="url(#glow)"/>`+num("1",150,450,170))+A("fromR",0,`<circle cx="390" cy="390" r="110" fill="#6f8bc4" opacity=".18" filter="url(#soft)"/>`+num("8",390,450,170,"url(#steel)","#0b0f1e"));
 o+=A("fade",.3,`<text x="270" y="220" font-family="Cinzel" font-weight="700" font-size="22" text-anchor="middle" fill="#ff8a6a" letter-spacing="3">VS</text>`);
 o+=A("strike",.9,`<path d="M276 250L252 330L282 336L246 440L300 320L268 314L296 250Z" fill="#ff5a3c" stroke="#ffe0c8" stroke-width="2.5" filter="url(#glw)"/>`);
 let c="";for(let i=0;i<5;i++)c+=coin(270+(i%2?6:-6)*(i>2?1.6:1),590-i*13,60);
 o+=A("pop",2.0,A("wobble",2.4,c))+A("pop",2.4,A("blink",2.8,`<g transform="translate(360 540)"><path d="M0-34L32 22H-32Z" fill="#ffcc33" stroke="#5a3608" stroke-width="3" stroke-linejoin="round"/><text y="14" font-family="Mukta" font-weight="800" font-size="34" text-anchor="middle" fill="#5a3608">!</text></g>`));
 return A("shake",.9,o)};
// Don't hurry 20.1-23.5: hourglass flips, coins drip like sand, three chips step in.
S.hurry=()=>{let g=`<rect x="185" y="215" width="170" height="16" rx="6" fill="url(#gd)" stroke="#5a3608" stroke-width="2"/><rect x="185" y="535" width="170" height="16" rx="6" fill="url(#gd)" stroke="#5a3608" stroke-width="2"/>
 <path d="M205 231C205 330 262 360 262 383C262 406 205 436 205 535H335C335 436 278 406 278 383C278 360 335 330 335 231Z" fill="rgba(200,220,255,.12)" stroke="#e9f0ff" stroke-width="3"/>
 <path d="M200 231v304M340 231v304" stroke="url(#gd)" stroke-width="7"/><path d="M222 262H318C310 320 278 345 270 370C262 345 230 320 222 262Z" fill="#f2c14e" opacity=".85"/>`
 +coin(250,528,40)+coin(290,528,40)+coin(270,514,40);
 let o=`<circle cx="270" cy="380" r="150" fill="url(#glow)" opacity=".6"/>`+A("flip",0,g,"transform-origin:270px 383px;transform-box:view-box");
 for(let i=0;i<4;i++)o+=A("drip",(0.9+i*.35).toFixed(2),`<circle cx="270" cy="392" r="5" fill="url(#gd)"/>`);
 const ch=["रुकें","सोचें","फिर तय करें"],x=[118,232,378];
 ch.forEach((t,i)=>{const w=t.length>5?128:84;o+=A("pop",(1.2+i*.5).toFixed(2),`<rect x="${x[i]-w/2}" y="575" width="${w}" height="38" rx="19" fill="#1b1450" stroke="url(#gd)" stroke-width="2"/><text x="${x[i]}" y="601" font-family="Mukta" font-weight="700" font-size="20" text-anchor="middle" fill="#ffe3a0">${t}</text>`);if(i<2)o+=A("fade",(1.45+i*.5).toFixed(2),`<text x="${(x[i]+x[i+1])/2+(i?8:0)}" y="601" font-family="Mukta" font-size="18" text-anchor="middle" fill="#f2c14e">›</text>`)});
 return o};
// Career 23.5-27.6: steps build, the figure climbs, briefcase lands with a star.
S.career=()=>{let o=A("fade",1.4,`<circle cx="400" cy="300" r="120" fill="url(#glow)" opacity=".8"/>`);
 for(let i=0;i<5;i++){const x=90+i*68,y=590-i*62;o+=A("rise",(i*.18).toFixed(2),`<rect x="${x}" y="${y}" width="${450-x}" height="62" fill="${i%2?"#2a1f6e":"#231a5e"}"/><path d="M${x} ${y}H${x+68}" stroke="url(#gdh)" stroke-width="6" stroke-linecap="round"/>`)}
 o+=A("drop",1.3,`<g transform="translate(400 300)"><rect x="-44" y="-36" width="88" height="62" rx="9" fill="url(#gd)" stroke="#5a3608" stroke-width="3"/><path d="M-16-36v-12h32v12" fill="none" stroke="#5a3608" stroke-width="5"/><rect x="-44" y="-12" width="88" height="6" fill="#7a4e0c"/><rect x="-8" y="-16" width="16" height="14" rx="3" fill="#fff4c4" stroke="#5a3608" stroke-width="2"/></g>`);
 o+=A("pop",1.8,A("spinS",1.8,spark(400,215,26,"#fff4c4"),"transform-origin:400px 215px;transform-box:view-box"));
 o+=A("climb",.9,person(150,528,.9))+sparks(6,100,460,220,420);
 return o};
// Business 27.6-30.9: customers walk in from both sides, +1 bubbles pop.
S.business=()=>{let o=`<circle cx="270" cy="420" r="160" fill="url(#glow)" opacity=".5"/><rect x="160" y="330" width="220" height="250" fill="#1b1450" stroke="url(#gd)" stroke-width="4"/>`;
 let aw="";for(let i=0;i<6;i++)aw+=`<path d="M${150+i*40} 290H${190+i*40}L${190+i*40} 340Q${170+i*40} 362 ${150+i*40} 340Z" fill="${i%2?"#fff4d0":"#e0413a"}" stroke="#5a3608" stroke-width="2"/>`;
 o+=A("sway",0,aw,"transform-origin:270px 290px;transform-box:view-box");
 o+=`<rect x="140" y="270" width="260" height="24" rx="6" fill="url(#gd)" stroke="#5a3608" stroke-width="2"/><text x="270" y="289" font-family="Mukta" font-weight="800" font-size="18" text-anchor="middle" fill="#5a3608">₹ दुकान</text>`;
 o+=A("glowOn",.4,`<rect x="232" y="460" width="76" height="120" fill="#ffe3a0" opacity=".9"/><rect x="180" y="390" width="40" height="40" fill="#ffe3a0" opacity=".75"/><rect x="320" y="390" width="40" height="40" fill="#ffe3a0" opacity=".75"/>`);
 [[95,590,.85],[135,600,.7],[445,590,.85],[405,600,.7]].forEach(([x,y,s],i)=>{o+=A(i<2?"walkL":"walkR",(0.2+i%2*.4+(i>1?.2:0)).toFixed(2),person(x,y,s));o+=A("pop",(1.2+i*.3).toFixed(2),`<g transform="translate(${x+(i<2?-6:6)} ${y-118*s-10})"><rect x="-22" y="-14" width="44" height="26" rx="13" fill="#2fbf71" stroke="#e8ffe9" stroke-width="2"/><text y="5" font-family="Mukta" font-weight="800" font-size="16" text-anchor="middle" fill="#fff">+1</text></g>`)});
 o+=`<path d="M60 612H480" stroke="url(#gdh)" stroke-width="4"/>`;
 return o};
// Media 30.9-35.0: megaphone pulses, view counter climbs, hearts float up.
S.media=()=>{let o=`<circle cx="270" cy="420" r="170" fill="url(#glow)" opacity=".45"/>`;
 o+=`<g transform="translate(155 430) rotate(-14)">`+A("pop",0,`<path d="M-60-22H-20L50-62V62L-20 22H-60Z" fill="url(#gd)" stroke="#5a3608" stroke-width="3" stroke-linejoin="round"/><rect x="-80" y="-20" width="22" height="40" rx="6" fill="#b47a1e" stroke="#5a3608" stroke-width="3"/><path d="M-40 22l10 46h22l-8-40" fill="#b47a1e" stroke="#5a3608" stroke-width="3"/>`)
  +[30,52,74].map((r,i)=>A("wave",(0.4+i*.25).toFixed(2),`<path d="M${50+r} -${r*.8}Q${70+r} 0 ${50+r} ${r*.8}" fill="none" stroke="#fff4c4" stroke-width="4" stroke-linecap="round"/>`)).join("")+`</g>`;
 o+=A("rise",.3,`<g transform="translate(375 420)"><rect x="-70" y="-135" width="140" height="270" rx="20" fill="#0d0a26" stroke="url(#gd)" stroke-width="5"/><rect x="-58" y="-112" width="116" height="200" rx="8" fill="#2a1f6e"/><circle r="30" cy="-20" fill="#fff4c4"/><path d="M-9-36L17-20L-9-4Z" fill="#2a1f6e"/>
 <text y="52" font-family="Mukta" font-weight="800" font-size="20" text-anchor="middle" fill="#ffe3a0"><tspan class="count" data-to="1.2">1.2</tspan>M views</text><path d="M-30 70h60" stroke="#f2c14e" stroke-width="3"/><circle cy="112" r="8" fill="none" stroke="#f2c14e" stroke-width="2"/></g>`);
 o+=[[445,300,18,"#ff5d86"],[470,250,12,"#ff8fb1"],[420,240,10,"#ff5d86"],[455,330,9,"#ff8fb1"]].map(([x,y,r,c],i)=>A("float",(0.8+i*.45).toFixed(2),heartP(x,y,r,c))).join("")+sparks(5,90,480,220,600);
 return o};
// New chances 35.0-40.6: three medallions pop in on their words.
S.chances=()=>{let o="";const it=[[270,280,"पैसों में सुधार",.2,`<text x="270" y="300" font-family="Mukta" font-weight="800" font-size="52" text-anchor="middle" fill="${INK}">₹</text>`+A("up",.7,`<path d="M298 300V256M286 268l12-14 12 14" stroke="#1f8a4c" stroke-width="6" fill="none" stroke-linecap="round" stroke-linejoin="round"/>`)],
 [150,470,"नई यात्राएँ",1.9,`<path d="M118 488Q140 440 186 452" stroke="#7a4e0c" stroke-width="3" stroke-dasharray="4 5" fill="none"/>`+A("fly",2.3,`<g transform="translate(160 462) rotate(-30)"><path d="M-26 0Q-26-5-20-5H20Q30 0 20 5H-20Q-26 5-26 0Z" fill="${INK}"/><path d="M-2-4L-14-24H-6L10-4ZM-2 4L-14 24H-6L10 4ZM-22-4L-28-14H-24L-16-4Z" fill="${INK}"/></g>`)],
 [390,470,"बदलाव",3.4,A("spin",3.6,`<g fill="none" stroke="${INK}" stroke-width="7" stroke-linecap="round"><path d="M362 460A30 30 0 0 1 414 448"/><path d="M418 482A30 30 0 0 1 366 494"/></g><path d="M406 434l12 16-20 2zM374 508l-12-16 20-2z" fill="${INK}"/>`,"transform-origin:390px 471px;transform-box:view-box")]];
 o+=A("fade",.2,`<path d="M270 280L150 470L390 470Z" fill="none" stroke="#f2c14e" stroke-width="2" stroke-dasharray="3 7" opacity=".6"/>`);
 it.forEach(([x,y,t,d,ic])=>{o+=A("pop",d,`<circle cx="${x}" cy="${y}" r="96" fill="url(#glow)" opacity=".7"/><circle cx="${x}" cy="${y}" r="62" fill="url(#gd)" stroke="#fff4c4" stroke-width="3"/><circle cx="${x}" cy="${y}" r="54" fill="none" stroke="#7a4e0c" stroke-width="1.5" stroke-dasharray="3 4"/>`+ic+`<rect x="${x-74}" y="${y+72}" width="148" height="34" rx="17" fill="#1b1450" stroke="url(#gd)" stroke-width="2"/><text x="${x}" y="${y+96}" font-family="Mukta" font-weight="700" font-size="19" text-anchor="middle" fill="#ffe3a0">${t}</text>`)});
 return o};
// Family 40.6-42.8: windows warm up, toran swings, diya flickers, family steps in.
S.family=()=>{let o=A("fade",.4,`<circle cx="270" cy="420" r="190" fill="url(#glow)" opacity=".55"/>`);
 o+=`<path d="M120 380L270 260L420 380" fill="#2a1f6e" stroke="url(#gd)" stroke-width="6" stroke-linejoin="round"/><rect x="140" y="378" width="260" height="210" fill="#1b1450" stroke="url(#gd)" stroke-width="4"/>`;
 o+=A("glowOn",.3,`<rect x="165" y="410" width="60" height="56" fill="#ffd36a"/><rect x="315" y="410" width="60" height="56" fill="#ffd36a"/><path d="M240 588V500Q240 476 270 476Q300 476 300 500V588Z" fill="#ffb84a" opacity=".85"/>`)+`<path d="M195 410v56M165 438h60M345 410v56M315 438h60" stroke="#7a4e0c" stroke-width="3"/>`;
 let t="";for(let i=0;i<9;i++)t+=`<circle cx="${168+i*26}" cy="${388+Math.sin(i/8*Math.PI)*12}" r="7" fill="${i%2?"#ff9f1c":"#ffd23f"}"/>`;
 o+=A("sway",0,t,"transform-origin:270px 384px;transform-box:view-box")+diyaAt(270,586);
 o+=A("walkL",.1,person(100,612,1.05)+person(158,612,.72))+A("walkR",.1,person(440,612,1.1)+person(382,612,.6));
 o+=`<path d="M60 614H480" stroke="url(#gdh)" stroke-width="4"/>`;
 return o};
// Love 42.8-46.0: two hearts drift together on "romance", petals fall.
S.love=()=>{let o=A("fade",0,`<circle cx="270" cy="420" r="190" fill="url(#pinkglow)" opacity=".55"/>`);
 o+=`<g filter="url(#glw)">`+A("meetL",0,A("beat",1.6,heartP(215,330,90,"url(#gd)",-12)))+A("meetR",0,A("beat",1.6,heartP(325,350,86,"#ff5d86",12)))+`</g>`;
 for(let i=0;i<16;i++){const x=90+rnd()*360,y=190+rnd()*120;o+=A("petal",-(rnd()*4).toFixed(2),`<ellipse cx="${x}" cy="${y}" rx="7" ry="4" fill="${rnd()<.5?"#ff8fb1":"#ffd36a"}" opacity=".9"/>`)}
 o+=sparks(6,110,430,230,560);
 return o};
// Marriage 46.0-49.3: garland swings in, rings slide together and click.
S.marriage=()=>{let o=A("fade",.6,`<circle cx="270" cy="430" r="180" fill="url(#glow)" opacity=".55"/>`);
 let g="";for(let i=0;i<=22;i++){const t=i/22,x=90+t*360,y=230+Math.sin(t*Math.PI)*120;g+=`<circle cx="${x}" cy="${y}" r="13" fill="${i%2?"#ff9f1c":"#ffc93c"}" stroke="#b35400" stroke-width="1.5"/>`}
 o+=A("dropIn",0,A("sway",.8,g+`<path d="M90 230v120M450 230v120" stroke="#ff9f1c" stroke-width="6" stroke-dasharray="2 10" stroke-linecap="round"/>`,"transform-origin:270px 200px;transform-box:view-box"));
 o+=A("meetL",.2,`<circle cx="232" cy="470" r="62" fill="none" stroke="url(#gd)" stroke-width="18"/><circle cx="232" cy="470" r="71" fill="none" stroke="#5a3608" stroke-width="2"/><circle cx="232" cy="470" r="53" fill="none" stroke="#5a3608" stroke-width="2"/>`)
  +A("meetR",.2,`<circle cx="308" cy="470" r="62" fill="none" stroke="url(#gdh)" stroke-width="18"/><circle cx="308" cy="470" r="71" fill="none" stroke="#5a3608" stroke-width="2"/><circle cx="308" cy="470" r="53" fill="none" stroke="#5a3608" stroke-width="2"/><path d="M308 392l14-18h-28z" fill="#e8f6ff" stroke="#fff" stroke-width="2"/>`);
 o+=A("pop",1.5,spark(330,380,16))+A("fade",1.5,sparks(5,110,430,330,600));
 return o};
// Health 49.3-55.0: body draws in; stomach glows on "पाचन", nerves light up on "नर्वस".
S.health=()=>{let o=`<circle cx="270" cy="400" r="190" fill="#4a7bd8" opacity=".12" filter="url(#soft)"/>`;
 const body=`M270 220a40 40 0 1 1 -0.1 0ZM270 300C215 300 190 320 186 360L176 470Q172 490 188 492Q200 492 204 470L214 390V600H256V480H284V600H326V390L336 470Q340 492 352 492Q368 490 364 470L354 360C350 320 325 300 270 300Z`;
 o+=A("draw",0,`<path pathLength="1" d="${body}" fill="#120d3a" stroke="url(#gd)" stroke-width="4" stroke-linejoin="round"/>`);
 o+=A("fade",1.4,A("pulse",1.8,`<ellipse cx="262" cy="410" rx="44" ry="34" fill="url(#greenglow)"/>`)+`<path d="M246 392Q290 384 288 412Q286 436 250 430Q236 426 244 412" fill="none" stroke="#c9ffd9" stroke-width="5" stroke-linecap="round"/><g font-family="Mukta" font-weight="700" font-size="18"><path d="M300 412H392" stroke="#9dffb8" stroke-width="2"/><rect x="392" y="398" width="72" height="28" rx="14" fill="#1b1450" stroke="#9dffb8"/><text x="428" y="418" text-anchor="middle" fill="#c9ffd9">पाचन</text></g>`);
 o+=A("draw",2.3,`<g stroke="#7ec8ff" stroke-width="2.5" fill="none" filter="url(#glw)" stroke-linecap="round">${["M270 250V470","M270 330L226 360L204 460","M270 330L314 360L336 460","M270 470L240 520L235 590","M270 470L300 520L305 590","M270 380L240 395","M270 380L300 395"].map(d=>`<path pathLength="1" d="${d}"/>`).join("")}</g>`);
 o+=A("fade",2.3,A("pulse",2.6,`<circle cx="270" cy="250" r="26" fill="url(#blueglow)"/>`)+`<g font-family="Mukta" font-weight="700" font-size="18"><path d="M240 250H148" stroke="#7ec8ff" stroke-width="2"/><rect x="70" y="236" width="80" height="28" rx="14" fill="#1b1450" stroke="#7ec8ff"/><text x="110" y="256" text-anchor="middle" fill="#cfe9ff">नर्व्स</text></g>`);
 return o};
// Routine 55.0-57.1: sun rises, clock hands sweep round, habit icons pop.
S.routine=()=>{let o=`<g clip-path="url(#up)">`+A("sunrise",0,`<path d="M60 560A210 210 0 0 1 480 560Z" fill="url(#glow)" opacity=".8"/>`+spinRays(270,560,150,330,22,.35,4)+`<circle cx="270" cy="560" r="130" fill="#ffcf5a" opacity=".55"/>`)+`</g>`;
 o+=`<rect x="60" y="560" width="420" height="60" fill="#140f40"/><path d="M60 560H480" stroke="url(#gdh)" stroke-width="4"/>`;
 let c=`<circle cx="270" cy="410" r="96" fill="#fff8e4" stroke="url(#gd)" stroke-width="10"/>`;
 for(let k=0;k<12;k++){const a=R(k*30);c+=`<line x1="${270+76*Math.cos(a)}" y1="${410+76*Math.sin(a)}" x2="${270+(k%3?70:62)*Math.cos(a)}" y2="${410+(k%3?70:62)*Math.sin(a)}" stroke="#5a3608" stroke-width="${k%3?2:4}"/>`}
 o+=A("pop",0,c+A("sweep",.3,`<path d="M270 410V350" stroke="#5a3608" stroke-width="5" stroke-linecap="round"/>`,"transform-origin:270px 410px;transform-box:view-box")+A("sweepH",.3,`<path d="M270 410V474" stroke="#5a3608" stroke-width="7" stroke-linecap="round"/>`,"transform-origin:270px 410px;transform-box:view-box")+`<circle cx="270" cy="410" r="7" fill="#c0392b"/>`);
 const ic=(x,y,inner,t)=>`<circle cx="${x}" cy="${y}" r="30" fill="#1b1450" stroke="url(#gd)" stroke-width="3"/>${inner}<text x="${x}" y="${y+50}" font-family="Mukta" font-weight="700" font-size="16" text-anchor="middle" fill="#ffe3a0">${t}</text>`;
 o+=A("pop",.4,ic(105,300,`<path d="M95 286h20l-3 28h-14z" fill="#7ec8ff" stroke="#e9f6ff" stroke-width="2"/>`,"पानी"));
 o+=A("pop",.7,ic(435,300,`<g fill="#ffe3a0"><circle cx="438" cy="284" r="5"/><path d="M436 292l-6 12 6 2 4 12h5l-4-14 6-4 4 6 3-2-6-10z"/></g>`,"सैर"));
 o+=A("pop",1.0,ic(105,450,`<path d="M114 438A14 14 0 1 0 116 464A18 18 0 0 1 114 438Z" fill="#ffe3a0"/>`,"नींद"));
 o+=A("pop",1.3,ic(435,450,`<path d="M424 458q11-26 22 0z" fill="#ffd36a"/><path d="M420 462h30" stroke="#ffe3a0" stroke-width="3"/>`,"सुबह"));
 return o};
// Upay 57.1-60.7: lotus mandala turns, Ganesh glows in, diyas flicker, mantra fades up.
S.upay=()=>{let o=A("fade",0,`<circle cx="270" cy="400" r="210" fill="url(#glow)" opacity=".65"/>`);
 let m="";for(let i=0;i<16;i++)m+=`<path transform="rotate(${i*22.5})" d="M0-150Q22-120 0-92Q-22-120 0-150Z" fill="none" stroke="#f2c14e" stroke-width="2" opacity=".75"/>`;
 for(let i=0;i<8;i++)m+=`<path transform="rotate(${i*45+22.5})" d="M0-178Q34-140 0-104Q-34-140 0-178Z" fill="#f2c14e" opacity=".14"/>`;
 o+=`<g transform="translate(270 400)">`+A("pop",0,A("spinSlow",0,m,"transform-origin:0px 0px;transform-box:view-box"))+`<circle r="128" fill="#130e3c" stroke="url(#gd)" stroke-width="4"/><circle r="118" fill="none" stroke="#f2c14e" stroke-width="1" stroke-dasharray="3 5"/></g>`;
 o+=A("glowIn",.4,`<g fill="none" stroke="url(#gd)" stroke-width="6" stroke-linecap="round" stroke-linejoin="round" filter="url(#glw)">
  <path d="M245 312L270 272L295 312Z" fill="#f2c14e" stroke-width="3"/><circle cx="270" cy="270" r="5" fill="#fff4c4" stroke="none"/>
  <path d="M238 318Q270 304 302 318"/>
  <path d="M240 330Q234 360 250 382Q258 392 262 404Q266 430 254 446Q240 462 226 452Q218 444 228 436"/>
  <path d="M300 330Q306 360 290 382Q282 392 278 402"/>
  <path d="M240 328Q196 300 178 336Q164 370 192 400Q210 418 238 400"/>
  <path d="M300 328Q344 300 362 336Q376 370 348 400Q330 418 302 400"/>
  <path d="M282 412Q300 410 306 396" stroke-width="4"/>
 </g><path d="M266 330v14M274 330v14" stroke="#e0413a" stroke-width="3" stroke-linecap="round"/><circle cx="270" cy="350" r="3" fill="#e0413a"/><path d="M250 360q6-6 12 0M278 360q6-6 12 0" stroke="#fff4c4" stroke-width="3" fill="none" stroke-linecap="round"/>`);
 o+=diyaAt(130,586)+diyaAt(410,586);
 let p=`<ellipse cx="270" cy="590" rx="74" ry="14" fill="url(#gd)" stroke="#5a3608" stroke-width="2"/>`;
 [[240,580],[270,572],[300,580],[255,566],[285,566]].forEach(([x,y])=>p+=`<path d="M${x-12} ${y}Q${x-12} ${y-14} ${x} ${y-22}Q${x+12} ${y-14} ${x+12} ${y}Z" fill="#fff1cf" stroke="#c98a2a" stroke-width="1.6"/>`);
 o+=A("rise",.8,p)+A("fade",1.4,`<text x="270" y="232" font-family="Tiro" font-size="22" text-anchor="middle" fill="#ffe3a0">ॐ गं गणपतये नमः</text>`);
 return A("push",0,o)};
// CTA 60.7-65.8: "जय गणेश" comments stack in one by one, arrow bounces to the comment button.
S.cta=()=>{let o=A("pop",0,`<rect x="66" y="210" width="360" height="390" rx="22" fill="#f8f3ff"/><text x="92" y="250" font-family="Mukta" font-weight="800" font-size="20" fill="#24183f">Comments</text><path d="M66 266H426" stroke="#e3dcf0"/>`);
 const cm=[["meera_.k","जय गणेश","#ff8a5b"],["rohit1028","जय गणेश, मूलांक 1 वाला","#5b8cff"],["anu_19","जय गणेश","#2fbf71"],["dev.10","जय गणेश, तैयार हैं!","#c06bff"],["sana_01","जय गणेश","#ffb31a"]];
 cm.forEach(([u,t,c],i)=>{const y=300+i*60;o+=A("rise",(0.5+i*.55).toFixed(2),`<circle cx="98" cy="${y}" r="16" fill="${c}"/><text x="124" y="${y-6}" font-family="Mukta" font-size="13" fill="#7a6f8f">${u}</text><text x="124" y="${y+16}" font-family="Mukta" font-weight="700" font-size="19" fill="#24183f">${t}</text>`+A("beat",(0.9+i*.55).toFixed(2),heartP(400,y-6,10,"#ff4f7b")))});
 o+=A("fade",2.6,A("bob",2.6,`<path d="M440 470Q480 470 486 530" fill="none" stroke="url(#gd)" stroke-width="6" stroke-linecap="round"/><path d="M472 522l14 18 12-20z" fill="#f2c14e"/>`)+A("pulse",2.6,`<g transform="translate(496 572)"><circle r="22" fill="#1b1450" stroke="url(#gd)" stroke-width="3"/><path d="M-10-8h20v14h-12l-6 6v-6h-2z" fill="#fff4c4"/></g>`));
 return o};
const COVER=()=>{let o=`<circle cx="270" cy="440" r="220" fill="url(#glow)"/>`+spinRays(270,440,90,300,24,.45,6)+`<circle cx="270" cy="440" r="118" fill="#1b1450" stroke="url(#gd)" stroke-width="8"/>`+num("1",270,500,170);
 [1,10,19,28].forEach((d,i)=>{const a=R(i*90-45),x=270+180*Math.cos(a),y=440+180*Math.sin(a);o+=A("pop",(i*.15).toFixed(2),`<circle cx="${x}" cy="${y}" r="34" fill="url(#gd)" stroke="#fff4c4" stroke-width="3"/>`+num(d,x,y+10,28,INK,"none"))});
 return o};

/* ---------- one whole frame: backdrop + scene + overlay text ---------- */
const capHTML=c=>c.replace(/\[([^\]]+)\]/g,"<mark>$1</mark>").replace(/\{([^}]+)\}/g,"<em>$1</em>");
function frameHTML(b,i){seed=11+i*13;
 const svg=`<svg viewBox="0 0 540 960" width="540" height="960">${DEFS}${bg(b.id==="eight"||b.id==="health")}${S[b.id]()}</svg>`;
 const lat=/^[A-Za-z]/.test(b.title);
 let ov=`<div class="tag">✦ मूलांक 1 · दिसंबर 2026 ✦</div><div class="title an titleIn${lat?" lat":""}">${b.title}</div>`;
 if(b.stk)ov+=`<div class="stk an stamp" style="--d:${b.id==="eight"?1.2:3.4}s;left:${b.id==="eight"?140:400}px;top:${b.id==="eight"?250:560}px">${b.stk}</div>`;
 ov+=`<div class="cap"><div>${capHTML(b.cap)}</div></div>`;
 return svg+ov}
function coverHTML(){seed=3;return `<svg viewBox="0 0 540 960" width="540" height="960">${DEFS}${bg()}${COVER()}</svg><div class="tag">✦ अंक ज्योतिष ✦</div><div class="title" style="top:92px;font-size:64px">मूलांक 1</div><div class="title" style="top:170px;font-size:40px">दिसंबर 2026</div>
 <div class="cap" style="top:680px;font-size:26px"><div>जन्म <mark>1, 10, 19, 28</mark> तारीख?<br>यह आपके लिए है!</div></div>`}
