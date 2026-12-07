// Month version of the template: calendar medallions instead of rashi signs, a gussa meter instead of the loyalty meter.
const GL={12:"FEB",11:"JUL",10:"SEP",9:"JUN",8:"OCT",7:"DEC",6:"JAN",5:"MAY",4:"MAR",3:"NOV",2:"AUG",1:"APR"};
const MH={12:"फरवरी",11:"जुलाई",10:"सितंबर",9:"जून",8:"अक्टूबर",7:"दिसंबर",6:"जनवरी",5:"मई",4:"मार्च",3:"नवंबर",2:"अगस्त",1:"अप्रैल"};
const KUR={12:"#e86a92",11:"#22a39f",10:"#4f7fd9",9:"#f2b632",8:"#7b3fa0",7:"#2e5e8c",6:"#2f8f4e",5:"#ec6b2d",4:"#c62828",3:"#3a1024",2:"#d4a017",1:"#b3122e"};
const AARAV=(r,o)=>P(Object.assign({g:"m",top:r?KUR[r]:"#2f8f4e",skin:SKIN[1],badge:r?GL[r]:null},o));
const RIYA=o=>P(Object.assign({g:"f",top:"#8b1e3f",bot:"#e8b923",trim:"#f2b63f",skin:SKIN[2],sash:"#f2b63f"},o));
const RIYAM=(r,o)=>RIYA(Object.assign({badge:GL[r]},o));

function flame(x,y,s=1,c1="#ff7a1a",c2="#ffd23f",op=1){return `<g transform="translate(${x} ${y}) scale(${s})" opacity="${op}"><path d="M0 0C-22 0-30-18-22-36C-16-50-4-56-6-76C10-64 22-48 20-28C26-34 28-40 27-46C36-30 30 0 0 0Z" fill="${c1}" stroke="${OL}" stroke-width="${2/s}"/><path d="M0-4C-11-4-15-14-10-24C-7-30 0-34-1-44C8-36 13-26 11-16C15-19 16-22 16-26C20-14 15-4 0-4Z" fill="${c2}"/></g>`}
function fireRow(x0,x1,y,s=1,n=7){let o="";for(let i=0;i<n;i++){const x=x0+(x1-x0)*i/(n-1);o+=flame(x,y+(i%2)*6,s*(.8+.4*((i*7)%5)/4))}return o}
function steam(x,y,s=1){return `<g transform="translate(${x} ${y}) scale(${s})">${puffs(0,0)}</g>`}
function vein(x,y,s=1){return `<path transform="translate(${x} ${y}) scale(${s})" d="M-6-6l4 4M6-6l-4 4M-6 6l4-4M6 6l-4-4" stroke="#e53935" stroke-width="3" stroke-linecap="round"/>`}
function qmarks(cx,cy,r,n=5){let o="";for(let i=0;i<n;i++){const a=R(i*360/n-90);o+=`<text x="${cx+r*Math.cos(a)}" y="${cy+r*.45*Math.sin(a)+8}" font-family="Rozha One" font-size="26" text-anchor="middle" fill="#ffd23f" stroke="${OL}" stroke-width="1.5" paint-order="stroke">?</text>`}return o}
function calPage(x,y,w,abbr,num,rot=0){const h=w*1.05;return `<g transform="translate(${x} ${y}) rotate(${rot})"><rect x="${-w/2}" y="${-h/2}" width="${w}" height="${h}" rx="${w*.1}" fill="#fff8e6" stroke="${OL}" stroke-width="2.2"/><path d="M${-w/2} ${-h/2+w*.1}a${w*.1} ${w*.1} 0 0 1 ${w*.1}-${w*.1}h${w*.8}a${w*.1} ${w*.1} 0 0 1 ${w*.1} ${w*.1}v${h*.2}h${-w}z" fill="#d62828" stroke="${OL}" stroke-width="2.2"/><text y="${-h/2+h*.2}" font-family="Poppins" font-weight="700" font-size="${w*.2}" text-anchor="middle" fill="#fff">${abbr}</text>${num?`<text y="${h*.32}" font-family="Rozha One" font-size="${w*.45}" text-anchor="middle" fill="#3b1f10">${num}</text>`:""}</g>`}
const medal0=medal;
medal=function(g,cx=270,cy=214,r=36){
 if(g==="flame"||/^[A-Z]{3}$/.test(g)){const inner=g==="flame"?flame(cx,cy+22,.62):calPage(cx,cy+1,r*1.12,g,"");
  return `<circle cx="${cx}" cy="${cy}" r="${r+14}" fill="url(#gold)"/><circle cx="${cx}" cy="${cy}" r="${r}" fill="#4b1a7a" stroke="#7a4a0e" stroke-width="9"/><circle cx="${cx}" cy="${cy}" r="${r}" fill="none" stroke="url(#goldline)" stroke-width="6"/>${inner}`}
 return medal0(g,cx,cy,r)};
function monthWheel(cx,cy,r){let o=wheel(cx,cy,r,true,false);const order=[1,2,3,4,5,6,7,8,9,10,11,12];
 ["JAN","FEB","MAR","APR","MAY","JUN","JUL","AUG","SEP","OCT","NOV","DEC"].forEach((m,i)=>{const a=R(i*30-75);o+=`<text x="${cx+(r-17)*Math.cos(a)}" y="${cy+(r-17)*Math.sin(a)+4}" font-family="Poppins" font-weight="700" font-size="11" text-anchor="middle" fill="#ffd77a" transform="rotate(${i*30+15} ${cx+(r-17)*Math.cos(a)} ${cy+(r-17)*Math.sin(a)})">${m}</text>`});return o}
// left rail: month medallions, rank 12 at the top to 1 at the bottom; right rail: gussa meter
function rails(from,cur,glowQ){let o="";
 o+=`<text x="33" y="272" font-family="Poppins" font-weight="700" font-size="11" text-anchor="middle" fill="#ffd77a">12</text>`;
 for(let i=0;i<12;i++){const rk=12-i,y=292+i*47.5,on=from&&rk>=from,c=rk===cur,q=glowQ&&glowQ.includes(rk);const r=c?18:14;
  if(c||q)o+=`<circle cx="33" cy="${y}" r="${r+12}" fill="url(#gold)"/>`;
  o+=on?`<circle cx="33" cy="${y}" r="${r}" fill="#4b1a7a" stroke="url(#goldline)" stroke-width="${c?4:3}"/><text x="33" y="${y+(c?4:3.5)}" font-family="Poppins" font-weight="700" font-size="${c?11:9}" text-anchor="middle" fill="#ffd66b">${GL[rk]}</text>`
       :`<circle cx="33" cy="${y}" r="${r}" fill="#2a0b4a" stroke="${q?"#ffd77a":"#8a6ab0"}" stroke-width="2" stroke-dasharray="${q?"":"3 3"}"/><text x="33" y="${y+5}" font-family="Poppins" font-weight="700" font-size="13" text-anchor="middle" fill="${q?"#ffd77a":"#b9a3d6"}">?</text>`;
 }
 const n=from?13-from:0,fill=n/12,top=300,h=500;
 o+=`<defs><linearGradient id="mt" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#ffd23f"/><stop offset=".5" stop-color="#ff7a1a"/><stop offset="1" stop-color="#e3261b"/></linearGradient></defs>`;
 o+=`<rect x="496" y="${top}" width="22" height="${h}" rx="11" fill="#2a0b4a" stroke="url(#goldline)" stroke-width="3"/>`;
 if(n)o+=`<rect x="499" y="${top+h-3-(h-6)*fill}" width="16" height="${(h-6)*fill}" rx="8" fill="url(#mt)"/>`;
 for(let k=1;k<12;k++)o+=`<line x1="499" x2="505" y1="${top+h-h*k/12}" y2="${top+h-h*k/12}" stroke="#ffd77a" stroke-width="1.2" opacity=".7"/>`;
 o+=`<text transform="translate(511 ${top+h/2}) rotate(-90)" font-family="Hind" font-weight="700" font-size="13" text-anchor="middle" fill="#fff" opacity=".95">गुस्सा मीटर</text>`;
 o+=flame(507,280,.36)+`<text x="507" y="826" font-family="Poppins" font-weight="700" font-size="12" text-anchor="middle" fill="#ffd77a">${n}/12</text>`;
 return o}
