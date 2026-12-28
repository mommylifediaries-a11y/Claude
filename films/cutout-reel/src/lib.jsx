import React from 'react';
import {staticFile, useCurrentFrame, useVideoConfig, Img} from 'remotion';
import {AR} from './ar.js';
export const INK='#221815', RED='#8f1431', CREAM='#f4ead6';
export const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
export const eo=x=>1-Math.pow(1-cl(x),3), ei=x=>Math.pow(cl(x),3);
export const back=x=>{x=cl(x);const c=1.5;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)};
export const useT=()=>useCurrentFrame()/useVideoConfig().fps;
export const Sc=React.createContext({e:999});
const h=(s)=>{const v=Math.sin(s*127.1)*43758.5453;return v-Math.floor(v)};
const SH='drop-shadow(6px 12px 9px rgba(40,20,10,.34))';
/* v2 motion: every scene has its own way of arriving (IN), living on screen (IDLE) and leaving (OUT) */
const S=Math.sin, D=180/Math.PI;
export const IDLE={
 still:(u,p)=>({r:.8*S(1.2*u+p)}),
 hang:(u,p,{L})=>({piv:'rope',r:cl(48/L*D,2.4,8)*S(2.1*u+p)+.6*S(3.7*u+p)}),
 pin:(u,p)=>({piv:'top',r:6*S(2.4*u+p)}),
 float:(u,p)=>({x:26*S(1.15*u+p),y:22*S(1.5*u+1.7*p),r:4*S(.95*u+p)}),
 lr:(u,p,{x})=>({x:(x<540?1:-1)*44*S(1.6*u),r:(x<540?-1:1)*2.5*S(1.6*u+.6)}),
 breeze:(u,p)=>({piv:'base',r:5*S(1.9*u+p)+1.2*S(4.1*u+p)}),
 beat:(u,p,{x})=>{const f=Math.abs(S(Math.PI*1.9*u+(x<540?0:Math.PI/2)));return {piv:'base',y:-30*f,sy:.94+.08*f,sx:1.04-.05*f,r:(x<540?-3:3)*S(Math.PI*1.9*u)}},
 rock:(u,p)=>({piv:'base',r:6.5*S(1.7*u+p*.4),y:11*S(1.7*u+1.2),x:16*S(.85*u)}),
 tilt:(u,p)=>({ry:26*S(1.4*u+p),r:1.5*S(u+p),y:9*S(1.8*u+p)}),
 turn:(u,p)=>({ry:46*S(1.5*u+p)}),
 heart:(u)=>{const m=(u*1.15)%1,k=1+.085*Math.exp(-((m-.12)**2)/.004)+.05*Math.exp(-((m-.34)**2)/.004);return {sx:k,sy:k}},
 swirl:(u,p,{x,y})=>{const a=.2*S(1.15*u),dx=x-540,dy=y-740;return {x:dx*Math.cos(a)-dy*S(a)-dx,y:dx*S(a)+dy*Math.cos(a)-dy}},
 spin:(u)=>({self:16*u}),
 walk:(u)=>({y:-16*Math.abs(S(6.5*u)),r:5*S(6.5*u)}),
 jig:(u,p)=>({r:3.2*S(24*u+p)}),
 lift:(u)=>{const f=.5-.5*Math.cos(3.6*u);return {y:-64*f,r:3*S(3.6*u)}},
 pump:(u)=>({y:-26*Math.max(0,S(4.4*u)),r:-7*Math.max(0,S(4.4*u))}),
 wind:(u,p)=>({x:20*S(1.7*u+p),y:12*S(2.6*u+p),ry:24*S(2.2*u+p),r:6*S(1.6*u+p)}),
 pan:(u,p,{z})=>({x:(18+16*(z||0))*S(1.25*u-.6)}),
 balloon:(u,p,{age})=>({x:14*S(1.3*u+p),y:16*S(1.7*u+p)-9*age,r:4*S(1.3*u+p+.7)}),
 flap:(u,p)=>({x:74*S(1.3*u+p),y:34*S(2.6*u+p),r:12*S(1.3*u+p+1),sx:.62+.38*Math.abs(Math.cos(8.5*u))}),
 snip:(u)=>({r:11*S(7*u)*Math.max(0,S(1.9*u)),x:22*S(1.9*u)}),
 ring:(u)=>({piv:'top',r:15*S(19*u)*(.55+.45*S(3*u))}),
 scurry:(u)=>({x:-34+34*S(2.3*u),y:-5*Math.abs(S(17*u)),r:2*S(17*u)}),
 sail:(u,p,{age,x})=>({piv:'base',x:-95+age*60,r:6*S(1.9*u),y:12*S(1.9*u+1)}),
 crooked:(u,p,{age})=>({piv:'corner',r:15*(1-Math.exp(-2.2*age)*Math.cos(7*age))}),
 sail0:(u)=>({r:1.6*S(1.3*u),y:12*S(1.3*u+1)}),
 ringer:(u,p,{raw})=>raw>0&&raw<1.1?{r:7*S(46*u),y:-10*Math.abs(S(12*u))}:{x:14*S(1.1*u),y:14*S(1.5*u),r:3*S(u)},
 turn2:(u)=>({ry:32*S(1.7*u)}),
 heart0:(u)=>({piv:'base',sy:1+.03*S(5*u),sx:1-.02*S(5*u)}),
 buzz:(u)=>{const T=u;return T<70.3?{x:5*S(70*u)*(S(5.5*u)>0?1:0),r:1.5*S(60*u)*(S(5.5*u)>0?1:0)}:{x:14*S(1.1*u),y:12*S(1.4*u)}},
 bell:(u)=>u<69.7?{piv:'top',r:17*S(17*u)}:{piv:'top',r:17*S(17*69.7)*Math.exp(-3*(u-69.7))+2*S(1.6*u)},
 float2:(u)=>({x:18*S(1.5*u),y:20*S(1.9*u),r:4*S(1.5*u+.7)}),
 tilt2:(u)=>({r:5*S(1.3*u),ry:14*S(1.7*u)}),
 pour:(u)=>({r:-14-14*S(2.6*u),y:8*S(2.6*u)}),
 spin2:(u)=>({r:24*S(2.2*u),sx:1+.06*S(4*u),sy:1+.06*S(4*u)}),
 sail0:(u)=>({r:1.6*S(1.3*u),y:12*S(1.3*u+1)}),
 ringer:(u,p,{raw})=>raw>0&&raw<1.1?{r:7*S(46*u),y:-10*Math.abs(S(12*u))}:{x:14*S(1.1*u),y:14*S(1.5*u),r:3*S(u)},
 turn2:(u)=>({ry:32*S(1.7*u)}),
 heart0:(u)=>({piv:'base',sy:1+.03*S(5*u),sx:1-.02*S(5*u)}),
 buzz:(u)=>{const T=u;return T<70.3?{x:5*S(70*u)*(S(5.5*u)>0?1:0),r:1.5*S(60*u)*(S(5.5*u)>0?1:0)}:{x:14*S(1.1*u),y:12*S(1.4*u)}},
 bell:(u)=>u<69.7?{piv:'top',r:17*S(17*u)}:{piv:'top',r:17*S(17*69.7)*Math.exp(-3*(u-69.7))+2*S(1.6*u)},
 float2:(u)=>({x:18*S(1.5*u),y:20*S(1.9*u),r:4*S(1.5*u+.7)}),
 tilt2:(u)=>({r:5*S(1.3*u),ry:14*S(1.7*u)}),
 pour:(u)=>({r:-14-14*S(2.6*u),y:8*S(2.6*u)}),
 spin2:(u)=>({r:24*S(2.2*u),sx:1+.06*S(4*u),sy:1+.06*S(4*u)}),
 broom:(u,p,{age})=>({x:215*S(2.9*age),r:-13*Math.cos(2.9*age)}),
};
const bounce=x=>{x=cl(x);const n=7.5625,d=2.75;return x<1/d?n*x*x:x<2/d?n*(x-=1.5/d)*x+.75:x<2.5/d?n*(x-=2.25/d)*x+.9375:n*(x-=2.625/d)*x+.984375};
/* u: 0..1 */
const IN={
 pop:(u)=>({s:Math.max(.001,back(u*1.25))}),
 zoom:(u)=>({s:1+1.7*(1-eo(u)),op:cl(u*3)}),
 fold:(u)=>({rx:-92*(1-back(u)),org:'50% 100%'}),
 circle:(u,{x,y})=>{const q=eo(u);return {tx:(540-x)*(1-q),ty:(1270-y)*(1-q)-150*S(Math.PI*q),s:.25+.75*q,rot:(x<540?1:-1)*70*(1-q)}},
 flip:(u)=>({ry:-105*(1-back(u)),op:cl(u*4)}),
 grow:(u)=>({sy:Math.max(.001,back(u)),org:'50% 100%'}),
 unroll:(u)=>({clip:`inset(-5% -10% ${100*(1-u)}% -10%)`}),
 rise:(u,{y})=>({ty:(1500-y)*(1-eo(u))}),
 slam:(u)=>({s:u<.55?1+.6*(1-ei(u/.55)):1-.05*S((u-.55)/.45*Math.PI),op:cl(u*5)}),
 bloom:(u)=>({s:.55+.45*eo(u),op:cl(u*2.2)}),
 twirl:(u)=>({rot:-210*(1-eo(u)),s:Math.max(.001,eo(u))}),
 drop:(u)=>({ty:-230*(1-bounce(u)),op:cl(u*6)}),
 wind0:(u)=>({tx:-300*(1-eo(u)),ty:-200*(1-eo(u)),rot:-60*(1-eo(u)),op:cl(u*3)}),
 wind0:(u)=>({tx:-300*(1-eo(u)),ty:-200*(1-eo(u)),rot:-60*(1-eo(u)),op:cl(u*3)}),
 lower:(u)=>({ty:-260*(1-back(u)),op:cl(u*5)}),
};
const IND={pop:.34,zoom:.42,fold:.5,circle:.55,flip:.5,grow:.45,rise:.6,slam:.34,bloom:.5,twirl:.55,drop:.62,lower:.55,wind0:.6,unroll:1.5};
const OUT={
 up:(q,{y})=>({ty:-1500*q}), fall:(q,{x})=>({ty:1500*q,rot:(x<540?-40:40)*q}), fold:(q)=>({rx:-92*q,org:'50% 100%'}),
 circle:(q,{x,y})=>({tx:(540-x)*q,ty:(1270-y)*q,s:1-.8*q}), wind:(q,{y})=>({tx:1250*q,ty:-90*q,rot:50*q}), shrink:(q)=>({s:1-q}),
};
const box=({w,hh,n,c,pola})=>hh||w*((n&&AR['p/'+n])||(c&&AR['cut/'+c])||1)/2;
/* on={x,y,hh}: this piece rides on another one and moves with it as one object */
const pose=(P0,T,cx)=>{const {on}=P0,g=on||P0,{x,y,z}=g,H=box(g),t=g.t??cx.s,nm=g.idle||(P0.from==='pop'&&!on?'still':cx.m?.idle)||'still',ph=h(x*.37+y*.11)*6.283;
  const L=Math.max(90,y-462), o=IDLE[nm](T,ph,{x,y,z,L,age:Math.max(0,T-(g.at??t)),raw:T-t}); let {x:dx=0,y:dy=0,r=0,sx=1,sy=1,ry=0}=o;
  for(const q of g.hits||[]){const u=T-q;if(u>0&&u<.6){const a=Math.exp(-7*u)*S(u*30);dx+=(g.hx||0)*a;r+=(g.hr??4)*a;sy*=1-(g.hs??.05)*a}}
  if(g.turnTo&&T>g.turnTo.t)ry+=g.turnTo.deg*eo((T-g.turnTo.t)/.8);
  if(g.fall&&T>g.fall){const u=T-g.fall;dy+=2600*u*u;r+=(x<540?-90:90)*u}
  const pv=g.turnTo?[x+g.w/2,y]:o.piv==='rope'?[x,462]:o.piv==='top'?[x,y-H]:o.piv==='base'?[x,y+H]:o.piv==='corner'?[x-g.w/2,y-H]:[x,y];
  return {self:o.self||0,hang:o.piv==='rope',H,x,y,style:{position:'absolute',left:0,top:0,width:1080,height:1920,transformOrigin:`${pv[0]}px ${pv[1]}px`,transform:`${ry?'perspective(1500px) ':''}translate(${dx}px,${dy}px) rotate(${r}deg) ${ry?`rotateY(${ry}deg) `:''}scale(${sx},${sy})`}}};
/* Any piece of the collage */
export const P=(a)=>{const {x,y,w,t=0,from,r=0,to,n,c,flip,gray,on,noExit,out,children,z,sh=true,rail}=a;
  const T=useT(), cx=React.useContext(Sc), {s:s0,e,m={}}=cx; const kind=a.in||(from==='pop'?'pop':m.in||'bloom');
  const there=from!=='pop'&&!a.wait&&t<s0+(m.pre??.4); if(!there&&T<t&&!rail) return null;
  const v={tx:0,ty:0,rot:0,s:1,sx:1,sy:1,rx:0,ry:0,op:1,...(there||rail?{}:IN[kind]((T-t)/(a.d||IND[kind]),a))};
  if(rail){const u=T-t,q=eo(u/.6);v.tx=(rail-x)*(1-q);if(u>0)v.rot=15*Math.exp(-2.6*u)*S(8*u);v.org=`50% 0%`}
  if(to){const k=cl((T-to.t)/(to.d||.5)),q=to.ease==='in'?ei(k):eo(k);v.tx+=(to.x||0)*q;v.ty+=(to.y||0)*q-(to.arc||0)*S(Math.PI*q);v.rot+=(to.r||0)*q;v.s*=1+((to.s??1)-1)*q;if(to.hide&&k>=1)return null}
  if(out&&T>out){const q=ei((T-out)/.28);Object.assign(v,OUT[a.outk||'circle'](q,a));if(q>=1)return null}
  const ox=m.out; if(ox&&!noExit&&T>e-.26){const o=OUT[ox](ei((T-(e-.26))/.26),a);v.tx+=o.tx||0;v.ty+=o.ty||0;v.rot+=o.rot||0;if(o.s!==undefined)v.s*=Math.max(.001,o.s);if(o.rx){v.rx=o.rx;v.org=o.org}}
  const g=pose(a,T,cx), thr=g.hang&&!on; v.rot+=g.self;
  return <div style={{...g.style,zIndex:z}}>{thr&&<div style={{position:'absolute',left:x-1.5,top:462+Math.min(0,v.ty),width:3,height:Math.max(0,y-g.H+10-462+v.ty-Math.min(0,v.ty)),background:'#7a5a44',opacity:v.op}}/>}
   <div style={{position:'absolute',left:x,top:y,width:w,transformOrigin:v.org,opacity:v.op,clipPath:v.clip,transform:`translate(-50%,-50%) translate(${v.tx}px,${v.ty}px) ${v.rx||v.ry?'perspective(1300px) ':''}rotate(${r+v.rot}deg) ${v.rx?`rotateX(${v.rx}deg) `:''}${v.ry?`rotateY(${v.ry}deg) `:''}scale(${(flip?-1:1)*v.s*v.sx},${v.s*v.sy})`,filter:`${gray?'grayscale(1) contrast(1.15) ':''}${sh?SH:''}`||undefined}}>
    {n?<Img src={staticFile(`p/${n}.png`)} style={{width:'100%',display:'block',filter:'saturate(1.12) brightness(1.13)'}}/>:c?<Img src={staticFile(`cut/${c}.png`)} style={{width:'100%',display:'block'}}/>:children}</div></div>};
/* a group rider for loose text */
export const On=({g,z,children})=>{const T=useT(),cx=React.useContext(Sc);return <div style={{...pose({on:g},T,cx).style,zIndex:z}}>{children}</div>};
export const Rope=()=><svg width="1080" height="1920" style={{position:'absolute',left:0,top:0,zIndex:0}}><path d="M-10 462H1090" stroke="#6b4a30" strokeWidth="7"/></svg>;
export const Pola=({f,src,label,c,children})=><div style={{background:'#fbf6ea',padding:'5% 5% 0',boxSizing:'border-box'}}>
  <div style={{aspectRatio:'1/1.02',overflow:'hidden',background:c||'#ccc',position:'relative'}}>{f!==undefined?<Img src={staticFile(`face/f${f}.jpg`)} style={{width:'100%',display:'block'}}/>:src?<Img src={staticFile(src)} style={{width:'100%',height:'100%',objectFit:'cover'}}/>:children}</div>
  <div style={{fontFamily:'Caveat',fontWeight:700,fontSize:38,textAlign:'center',color:RED,height:58,lineHeight:'56px',whiteSpace:'nowrap'}}>{label}</div></div>;
export const Phone=({children,bg='#fff'})=><div style={{background:'#17151a',borderRadius:44,padding:14,aspectRatio:'1/1.95',boxSizing:'border-box'}}><div style={{background:bg,borderRadius:32,height:'100%',overflow:'hidden',position:'relative'}}><div style={{position:'absolute',left:'32%',top:12,width:'36%',height:24,borderRadius:14,background:'#17151a',zIndex:3}}/>{children}</div></div>;
export const Hand=({children,x,y,size=54,r=-6,t,c=RED})=>{const T=useT(),{e}=React.useContext(Sc);if(T<t)return null;const n=String(children),k=Math.ceil(cl((T-t)/.35)*n.length);
  return <div style={{position:'absolute',left:x,top:y,transform:`rotate(${r}deg)`,fontFamily:'Caveat',fontWeight:700,fontSize:size,color:c,whiteSpace:'nowrap'}}>{n.slice(0,k)}</div>};
export const Draw=({d,t,dur=.5,c='#b3172f',w=9,x=0,y=0,z,fill})=>{const T=useT(),{e}=React.useContext(Sc);if(T<t)return null;return <svg width="1080" height="1920" style={{position:'absolute',left:x,top:y,zIndex:z,overflow:'visible'}}><path d={d} pathLength="1" fill={fill||'none'} stroke={c} strokeWidth={w} strokeLinecap="round" strokeLinejoin="round" strokeDasharray="1" strokeDashoffset={1-eo((T-t)/dur)}/></svg>};
export const Paper=({w,h:H,c='#fbf6ea',lines,children,font=34})=><div style={{background:c,width:'100%',height:H,boxSizing:'border-box',padding:'22px 26px',backgroundImage:lines?'repeating-linear-gradient(transparent 0 46px,rgba(70,100,150,.25) 46px 48px)':undefined,fontFamily:'Special Elite',fontSize:font,color:INK,lineHeight:'48px',clipPath:'polygon(0 1%,8% 0,20% 1.2%,40% 0,63% 1%,82% 0,100% 1%,99% 30%,100% 62%,99.2% 99%,80% 100%,58% 98.8%,33% 100%,12% 99%,0 100%,1% 55%)'}}>{children}</div>;
export const Stamp=({children,c='#b3172f',s=70})=><div style={{border:`8px solid ${c}`,color:c,fontFamily:'Anton',fontSize:s,padding:'4px 24px',textAlign:'center',whiteSpace:'nowrap',lineHeight:1.25,letterSpacing:3}}>{children}</div>;
export const Svg=({v,children})=><svg viewBox={v} style={{width:'100%',display:'block',overflow:'visible'}}>{children}</svg>;
export const Heart=({c='#c2264a'})=><Svg v="0 0 100 92"><path d="M50 90C10 58 0 40 3 24 8 2 38-3 50 20 62-3 92 2 97 24 100 40 90 58 50 90Z" fill={c}/><path d="M18 24C22 14 32 13 36 17" stroke="#fff8" strokeWidth="6" fill="none" strokeLinecap="round"/></Svg>;
export const Cross=({c='#b3172f'})=><Svg v="0 0 100 100"><path d="M12 14 88 88M86 10 14 90" stroke={c} strokeWidth="15" strokeLinecap="round"/></Svg>;
export const Tick=({c='#3f7d4d'})=><Svg v="0 0 100 80"><path d="M8 42 36 70 92 8" stroke={c} strokeWidth="15" fill="none" strokeLinecap="round" strokeLinejoin="round"/></Svg>;
export const Star=({c='#e2b33c'})=><Svg v="0 0 100 100"><path d="M50 3 63 37 98 38 70 60 80 95 50 74 20 95 30 60 2 38 37 37Z" fill={c}/></Svg>;
export const Moon=()=><Svg v="0 0 100 100"><path d="M66 6A46 46 0 1 0 94 70 40 40 0 0 1 66 6Z" fill="#f3d98a"/><circle cx="30" cy="52" r="6" fill="#dcbf6b"/><circle cx="45" cy="76" r="4" fill="#dcbf6b"/></Svg>;
export const Lipstick=({c='#c2264a'})=><Svg v="0 0 60 170"><path d="M16 62V24L42 6V62Z" fill={c}/><path d="M34 12 42 6V62H34Z" fill="#0002"/><rect x="12" y="60" width="34" height="32" fill="#d9b45c"/><rect x="6" y="90" width="46" height="78" fill="#241c22"/><rect x="12" y="90" width="7" height="78" fill="#fff3"/></Svg>;
export const Bottle=({c='#e8a7a0',l='CREAM'})=><Svg v="0 0 90 170"><rect x="30" y="4" width="30" height="34" fill="#3a2a2a"/><path d="M12 58Q12 38 32 38H58Q78 38 78 58V160Q78 168 70 168H20Q12 168 12 160Z" fill={c}/><rect x="12" y="84" width="66" height="50" fill="#fbf6ea"/><text x="45" y="115" fontFamily="Special Elite" fontSize="16" textAnchor="middle">{l}</text><rect x="19" y="48" width="8" height="112" fill="#fff5"/></Svg>;
export const Dumbbell=()=><Svg v="0 0 220 90"><rect x="60" y="36" width="100" height="18" fill="#a9abb0"/><rect x="60" y="38" width="100" height="5" fill="#fff8"/>{[[8,18,54],[30,6,78],[162,6,78],[190,18,54]].map(([x,y,H],i)=><g key={i}><rect x={x} y={y} width="22" height={H} rx="5" fill="#2b2930"/><rect x={x+4} y={y+4} width="5" height={H-8} fill="#fff3"/></g>)}</Svg>;
export const Dress=({c='#c2264a',p='#fff5'})=><Svg v="0 0 140 230"><path d="M70 6Q82 6 78 18L70 26M26 46 70 24 114 46Z" fill="none" stroke="#5b432f" strokeWidth="5"/><path d="M42 40 58 36 70 58 82 36 98 40 94 98 134 220Q70 238 6 220L46 98Z" fill={c}/>{[...Array(14)].map((_,i)=><circle key={i} cx={36+(i*37)%72} cy={110+(i*29)%96} r="5" fill={p}/>)}<rect x="46" y="94" width="48" height="9" fill="#0003"/></Svg>;
export const House=()=><Svg v="0 0 220 200"><rect x="152" y="22" width="24" height="50" fill="#8f3b35"/><path d="M6 96 110 10 214 96Z" fill="#b3453e"/><rect x="28" y="94" width="164" height="102" fill="#f1dfbd"/><rect x="92" y="128" width="38" height="68" fill="#2f6d74"/><circle cx="123" cy="164" r="3" fill="#f3d98a"/>{[46,146].map(x=><g key={x}><rect x={x} y="118" width="32" height="34" fill="#9fc6cf"/><path d={`M${x+16} 118v34M${x} 135h32`} stroke="#fff" strokeWidth="4"/></g>)}</Svg>;
export const Medal=({l='1'})=><Svg v="0 0 120 200"><path d="M22 0H54L74 92H46Z" fill="#b3172f"/><path d="M98 0H66L46 92H74Z" fill="#e8dcc2"/><circle cx="60" cy="136" r="52" fill="#d9a63a"/><circle cx="60" cy="136" r="41" fill="#f0c860"/><text x="60" y="156" fontFamily="Playfair" fontWeight="900" fontSize="56" textAnchor="middle" fill="#8a5d12">{l}</text></Svg>;
export const Trophy=()=><Svg v="0 0 200 220"><path d="M44 30H10Q8 92 66 100M156 30H190Q192 92 134 100" fill="none" stroke="#c8932c" strokeWidth="13"/><path d="M42 12H158Q160 118 112 132V164H88V132Q40 118 42 12Z" fill="#e6b542"/><path d="M58 18Q58 92 88 116" stroke="#fff9" strokeWidth="9" fill="none"/><rect x="64" y="162" width="72" height="16" fill="#c8932c"/><rect x="48" y="178" width="104" height="38" fill="#3b2a20"/></Svg>;
export const Card=({c='#b9a3d6',a='STREAM+',b='₹499 / month'})=><div style={{background:c,borderRadius:16,aspectRatio:'1.6',padding:22,boxSizing:'border-box',fontFamily:'Special Elite',color:INK,fontSize:27}}><div style={{fontFamily:'Anton',fontSize:42}}>{a}</div><div style={{width:56,height:36,background:'#e2c26c',borderRadius:6,margin:'14px 0'}}/>{b}</div>;
export const Envelope=()=><Svg v="0 0 300 200"><rect width="300" height="200" fill="#f7eeda"/><path d="M0 0 150 118 300 0" fill="#eadbbd" stroke="#cdb98f" strokeWidth="3"/>{[...Array(15)].map((_,i)=><rect key={i} x={i*20} y="188" width="10" height="12" fill={i%2?'#b3172f':'#33588c'}/>)}<circle cx="150" cy="112" r="24" fill="#b3172f"/><path d="M150 126c-14-10-15-15-13-20 3-6 10-6 13 0 3-6 10-6 13 0 2 5 1 10-13 20z" fill="#f7eeda"/></Svg>;
export const Play=()=><Svg v="0 0 160 112"><rect width="160" height="112" rx="26" fill="#d8232a"/><path d="M64 32 110 56 64 80Z" fill="#fff"/></Svg>;
export const Coin=()=><Svg v="0 0 80 80"><circle cx="40" cy="40" r="38" fill="#c8932c"/><circle cx="40" cy="38" r="33" fill="#f0c860"/><text x="40" y="54" fontSize="44" fontFamily="Playfair" fontWeight="900" textAnchor="middle" fill="#8a5d12">₹</text></Svg>;
export const Sun=()=><Svg v="0 0 200 200">{[...Array(12)].map((_,i)=><path key={i} d="M92 40 100 4 108 40Z" fill="#e89a3c" transform={`rotate(${i*30} 100 100)`}/>)}<circle cx="100" cy="100" r="56" fill="#f3b94a"/></Svg>;
export const Steth=()=><Svg v="0 0 200 240"><path d="M40 10V80Q40 124 80 124T120 80V10M80 124V170Q80 222 124 222T166 176V150" fill="none" stroke="#2f3b4a" strokeWidth="13" strokeLinecap="round"/><circle cx="166" cy="130" r="26" fill="#9aa3ad"/><circle cx="166" cy="130" r="16" fill="#e3e7ea"/><circle cx="40" cy="8" r="9" fill="#111"/><circle cx="120" cy="8" r="9" fill="#111"/></Svg>;
export const Cloud=({c='#5d6170'})=><Svg v="0 0 240 140"><path d="M50 120Q6 118 10 82 14 52 48 56 54 14 100 14 140 14 150 50 196 36 212 74 226 116 186 120Z" fill={c}/></Svg>;
export const Bolt=()=><Svg v="0 0 60 110"><path d="M34 0 4 62H26L16 110 56 40H32Z" fill="#f0c33c"/></Svg>;
export const Bell=()=><Svg v="0 0 120 140"><path d="M60 8Q98 14 98 62 98 96 114 108H6Q22 96 22 62 22 14 60 8Z" fill="#e6b542"/><circle cx="60" cy="122" r="14" fill="#b07d1f"/><path d="M36 40Q40 26 52 22" stroke="#fff9" strokeWidth="8" fill="none" strokeLinecap="round"/></Svg>;
export const Crown=()=><Svg v="0 0 220 130"><path d="M14 112 4 34 58 74 110 6 162 74 216 34 206 112Z" fill="#e6b542"/><rect x="12" y="106" width="196" height="22" fill="#c8932c"/>{[4,110,216].map((x,i)=><circle key={i} cx={x} cy={i===1?8:32} r="10" fill="#c2264a"/>)}</Svg>;
export const Confetti=({t})=>{const T=useT();if(T<t)return null;const C=['#c2264a','#e6b542','#2f6d74','#f4ead6','#d98ca0'];return <>{[...Array(60)].map((_,i)=>{const u=T-t-h(i)*.5;if(u<0)return null;const y=-60+u*(330+h(i+9)*420);return <div key={i} style={{position:'absolute',left:h(i+3)*1080+Math.sin(u*3+i)*30,top:y,width:16+h(i)*14,height:12,background:C[i%5],transform:`rotate(${u*220+i*40}deg)`}}/>})}</>};
export const Pig=()=><Svg v="0 0 260 200"><path d="M74 150V188H102V160M170 160V188H198V146" fill="#d9808f" stroke="#d9808f" strokeWidth="8" strokeLinejoin="round"/><path d="M226 84q26-2 20-24t-18 0" fill="none" stroke="#d9808f" strokeWidth="8" strokeLinecap="round"/><ellipse cx="138" cy="102" rx="98" ry="70" fill="#f0a3ae"/><path d="M66 60 58 18 98 40Z" fill="#d9808f"/><rect x="22" y="88" width="42" height="46" rx="16" fill="#e58d9b"/><circle cx="36" cy="104" r="4" fill="#8e3f4c"/><circle cx="36" cy="119" r="4" fill="#8e3f4c"/><circle cx="80" cy="84" r="7" fill="#221815"/><rect x="122" y="37" width="52" height="9" rx="4" fill="#8e3f4c"/><path d="M178 56Q212 74 214 102" stroke="#fff8" strokeWidth="9" fill="none" strokeLinecap="round"/></Svg>;
