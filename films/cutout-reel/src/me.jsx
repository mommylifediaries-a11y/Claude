/* Her own photo cut-outs: she stands in the middle of every scene and the story goes round her.
   ME: [w, h, x of the head, height of the head] in the png, so every pose shows the head at the same size and place */
import React from 'react';
import {Img, staticFile} from 'remotion';
import {Sc,useT,eo,back,cl} from './lib.jsx';
import {AR} from './ar.js';
export const ME={b1:[890,1450,413,380],b2:[909,1285,433,333],b3:[963,1235,533,340],b4:[995,1340,443,433],b5:[1080,1364,408,426],b6:[1080,1197,510,418],b7:[1080,1195,564,449],b8:[1080,1210,610,487],b9:[1080,1184,618,457],b10:[1080,1171,545,465],
 f1:[1080,1329,514,426],f2:[1061,1318,570,436],f3:[1053,1326,538,421],g1:[756,1341,359,344],g2:[1056,956,628,385],g3:[1021,1035,417,372],m2:[1080,1490,563,445],m3:[1080,1490,548,445],m4:[1080,1486,554,450],m5:[1080,1494,571,480],m6:[1080,1489,641,450]};
const S=Math.sin;
const IDLE={
 sway:u=>({r:2.6*S(1.5*u)}), nod:u=>({r:1.6*S(2.3*u),y:7*S(4.6*u)}), dance:u=>({r:5*S(Math.PI*1.9*u),y:-22*Math.abs(S(Math.PI*1.9*u)),sy:.97+.04*Math.abs(S(Math.PI*1.9*u))}),
 walk:u=>({r:3.4*S(6.5*u),y:-14*Math.abs(S(6.5*u))}), boat:u=>({r:5*S(1.7*u),y:12*S(1.7*u+1.2)}), float:u=>({x:14*S(1.2*u),y:14*S(1.6*u),r:2*S(u)}),
 lean:u=>({r:-3+3*S(1.1*u)}), peek:u=>({x:34*S(1.6*u),r:4*S(1.6*u)}), busy:u=>({r:2.2*S(5*u)*(S(1.7*u)>0?1:.2)}), calm:u=>({y:5*S(1.5*u),r:1*S(.9*u)}),
};
const IN={ // u 0..1: she gets into the scene in a different way each time
 rise:u=>({y:640*(1-back(u))}), pop:u=>({s:Math.max(.01,back(u))}), fold:u=>({rx:-88*(1-back(u))}), turn:u=>({ry:-88*(1-back(u))}),
 swing:u=>({r:-55*(1-back(u))}), left:u=>({x:-760*(1-eo(u)),r:-9*(1-eo(u))}), right:u=>({x:760*(1-eo(u)),r:9*(1-eo(u))}), drop:u=>({y:-1500*(1-eo(u)),sy:1-.09*S(cl((u-.6)/.4)*Math.PI)}), none:()=>({}),
};
export const Me=({p,x:x0=540,y=985,h=250,idle='sway',from='none',d=.42,path,hat,s0})=>{const T=useT(),u=T-s0;
 let k=0;p.forEach((q,i)=>{if(q[1]!==undefined&&T>=q[1]-1e-6)k=i});const [n,at,fl]=p[k],[w,H,hx,hh]=ME[n],z=h/hh;
 const a={x:0,y:0,r:0,sx:1,sy:1,...IDLE[idle](T)},b={x:0,y:0,r:0,s:1,sy:1,rx:0,ry:0,...IN[from](cl(u/d))};
 const sw=k?cl((T-at)/.22):1,q=1-S(sw*Math.PI)*.07; let px=0,py=0,pr=0;
 for(const m of path||[]){const v=cl((T-m.t)/(m.d||.6)),e=v*v*(3-2*v);px+=(m.x||0)*e;py-=(m.arc||0)*S(Math.PI*v);pr+=(m.r||0)*e+(m.tilt||0)*S(Math.PI*v)}
 const x=x0+px; // the walk moves the picture itself: a moved layer left a stray tile behind in the render
 const [hn]=hat?[hat.n?'p/'+hat.n:null]:[], hu=hat?cl((T-hat.t)/.42):0, hq=hat?(1-back(hu)):0;
 return <div key={u<d+.2||(path&&T>path[0].t-.1)?'w'+Math.round(T*30):'me'} style={{position:'absolute',left:0,top:0,width:1080,height:1920,zIndex:60,transformOrigin:`${x}px 1600px`,
   transform:`${b.rx||b.ry?'perspective(1600px) ':''}translate(${a.x+b.x}px,${a.y+b.y+py}px) rotate(${a.r+b.r+pr}deg) ${b.rx?`rotateX(${b.rx}deg) `:''}${b.ry?`rotateY(${b.ry}deg) `:''}scale(${b.s*(2-q)*a.sx},${b.s*q*a.sy*b.sy})`}}>
  <Img src={staticFile(`me/${n}.png`)} style={{position:'absolute',left:x-(fl?w-hx:hx)*z,top:y,width:w*z,height:H*z,transform:fl?'scaleX(-1)':undefined,filter:(n[0]==='g'?'brightness(1.13) ':'')+'drop-shadow(7px 12px 10px rgba(40,20,10,.38))'}}/>
  {hat&&T>=hat.t&&!(hat.out&&T>hat.out)&&<div style={{position:'absolute',left:x+(hat.dx||0),top:y+(hat.dy||0),width:hat.w,transform:`translate(-50%,-50%) translateY(${-420*hq}px) rotate(${(hat.r||0)+hq*30}deg)`}}>{hn?<Img src={staticFile(hn+'.png')} style={{width:'100%',display:'block',filter:'saturate(1.12) brightness(1.13)'}}/>:hat.el}</div>}
 </div>};
