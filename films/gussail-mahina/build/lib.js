// Drawing helpers for the Astro Avni Kaur reel frames (copied from wafadar-rashi, adapted for months) (background, wheel, arch, props, characters).
const ARCH="M66 840V352C66 292 118 264 178 252C228 242 256 230 270 214C284 230 312 242 362 252C422 264 474 292 474 352V840Z";
const OL="#3b2316",G="#eab54a",SKIN=["#c98b5e","#b97a50","#d9a27a","#a86b43"];
let seed=1;const rnd=()=>(seed=seed*16807%2147483647)/2147483647;
const R=d=>d*Math.PI/180;

/* ---------- background, wheel, arch ---------- */
function bg(){let o=`<rect width="540" height="960" fill="url(#bg)"/><rect width="540" height="960" fill="url(#pinkglow)"/>`;
 for(let i=0;i<34;i++){const r=rnd()*7+2;o+=`<circle cx="${(rnd()*540).toFixed(0)}" cy="${(rnd()*960).toFixed(0)}" r="${r.toFixed(1)}" fill="#ffd9f5" opacity="${(rnd()*.35+.12).toFixed(2)}" ${r>6?'filter="url(#blur3)"':''}/>`}
 for(let i=0;i<40;i++)o+=`<circle cx="${(rnd()*540).toFixed(0)}" cy="${(rnd()*960).toFixed(0)}" r="${(rnd()*1.3+.4).toFixed(1)}" fill="#fff" opacity="${(rnd()*.6+.3).toFixed(2)}"/>`;
 return o}
const SIGNS=["♈","♉","♊","♋","♌","♍","♎","♏","♐","♑","♒","♓"];
function wheel(cx,cy,r,glow=true,signs=true){let o=glow?`<circle cx="${cx}" cy="${cy}" r="${r*1.05}" fill="url(#gold)" opacity=".75"/>`:"";
 o+=`<g fill="none" stroke="#ffd77a" stroke-opacity=".85"><circle cx="${cx}" cy="${cy}" r="${r}" stroke-width="2.5"/><circle cx="${cx}" cy="${cy}" r="${r-34}" stroke-width="1.5"/><circle cx="${cx}" cy="${cy}" r="${r*.52}" stroke-width="1.5"/>`;
 for(let i=0;i<72;i++){const a=R(i*5),l=i%6?6:12;o+=`<line x1="${cx+(r-l)*Math.cos(a)}" y1="${cy+(r-l)*Math.sin(a)}" x2="${cx+r*Math.cos(a)}" y2="${cy+r*Math.sin(a)}" stroke-width="1.4"/>`}
 for(let i=0;i<12;i++){const a=R(i*30);o+=`<line x1="${cx+(r-34)*Math.cos(a)}" y1="${cy+(r-34)*Math.sin(a)}" x2="${cx+r*Math.cos(a)}" y2="${cy+r*Math.sin(a)}" stroke-width="1.2"/>`}
 const p=(k,off)=>Array.from({length:3},(_,i)=>{const a=R(off+i*120);return `${cx+r*.52*Math.cos(a)},${cy+r*.52*Math.sin(a)}`}).join(" ");
 o+=`<polygon points="${p(0,-90)}" stroke-width="1.8"/><polygon points="${p(0,90)}" stroke-width="1.8"/></g>`;
 if(signs)for(let i=0;i<12;i++){const a=R(i*30+15);o+=`<text x="${cx+(r-17)*Math.cos(a)}" y="${cy+(r-17)*Math.sin(a)+7}" font-family="Noto Sans Symbols" font-weight="700" font-size="19" text-anchor="middle" fill="#ffd77a">${SIGNS[i]}&#xFE0E;</text>`}
 return o}
function archFrame(){let o=`<path d="${ARCH}" fill="none" stroke="#7a4a0e" stroke-width="16"/><path d="${ARCH}" fill="none" stroke="url(#goldline)" stroke-width="11"/><path d="${ARCH}" fill="none" stroke="#fff3c2" stroke-width="2" opacity=".8"/>`;
 for(let y=380;y<830;y+=44)o+=`<circle cx="66" cy="${y}" r="3.2" fill="#fff1b8" stroke="#7a4a0e"/><circle cx="474" cy="${y}" r="3.2" fill="#fff1b8" stroke="#7a4a0e"/>`;
 return o}
function medal(g,cx=270,cy=214,r=36){let inner;
 if(g==="heart")inner=heart(cx,cy-9,15,"#ff6f91");
 else if(g==="?")inner=`<text x="${cx}" y="${cy+r*.42}" font-family="Rozha One" font-size="${r*1.25}" text-anchor="middle" fill="#ffd66b">?</text>`;
 else if(g==="chat")inner=`<path d="M${cx-18} ${cy-14}h36a6 6 0 0 1 6 6v18a6 6 0 0 1-6 6h-20l-10 9v-9h-6a6 6 0 0 1-6-6v-18a6 6 0 0 1 6-6z" fill="#ffd66b"/><path d="M${cx-10} ${cy-4}h20M${cx-10} ${cy+4}h12" stroke="#4b1a7a" stroke-width="3"/>`;
 else if(g==="at")inner=`<text x="${cx}" y="${cy+13}" font-family="Poppins" font-weight="700" font-size="36" text-anchor="middle" fill="#ffd66b">@</text>`;
 else inner=`<text x="${cx}" y="${cy+r*.36}" font-family="Noto Sans Symbols" font-weight="700" font-size="${r}" text-anchor="middle" fill="#ffd66b">${g}&#xFE0E;</text>`;
 return `<circle cx="${cx}" cy="${cy}" r="${r+14}" fill="url(#gold)"/><circle cx="${cx}" cy="${cy}" r="${r}" fill="#4b1a7a" stroke="#7a4a0e" stroke-width="9"/><circle cx="${cx}" cy="${cy}" r="${r}" fill="none" stroke="url(#goldline)" stroke-width="6"/><circle cx="${cx}" cy="${cy}" r="${r-8}" fill="none" stroke="#ffd66b" stroke-width="1.2" opacity=".7"/>${inner}`}

/* ---------- small props ---------- */
function heart(x,y,r,c="#ff4f7b",rot=0,op=1){const k=r/10;return `<path transform="translate(${x} ${y}) rotate(${rot}) scale(${k})" d="M0 4C-2-2-10-2-10 4C-10 9-3 13 0 17C3 13 10 9 10 4C10-2 2-2 0 4Z" fill="${c}" stroke="${OL}" stroke-width="${2/k}" opacity="${op}"/>`}
function hearts(n,x0,x1,y0,y1,c){let o="";for(let i=0;i<n;i++)o+=heart(x0+rnd()*(x1-x0),y0+rnd()*(y1-y0),7+rnd()*7,c||(rnd()<.5?"#ff4f7b":"#ff8fb1"),rnd()*30-15,.9);return o}
function spark(x,y,r,c="#fff3b0"){return `<path transform="translate(${x} ${y})" d="M0 ${-r}Q${r*.15} ${-r*.15} ${r} 0Q${r*.15} ${r*.15} 0 ${r}Q${-r*.15} ${r*.15} ${-r} 0Q${-r*.15} ${-r*.15} 0 ${-r}Z" fill="${c}"/>`}
function bubble(x,y,w,h,t,tx,ty,fs=20,fill="#fff",col="#3b1f10"){return `<path d="M${x-w/2+12} ${y-h/2}H${x+w/2-12}Q${x+w/2} ${y-h/2} ${x+w/2} ${y-h/2+12}V${y+h/2-12}Q${x+w/2} ${y+h/2} ${x+w/2-12} ${y+h/2}H${x+10}L${tx} ${ty}L${x-6} ${y+h/2}H${x-w/2+12}Q${x-w/2} ${y+h/2} ${x-w/2} ${y+h/2-12}V${y-h/2+12}Q${x-w/2} ${y-h/2} ${x-w/2+12} ${y-h/2}Z" fill="${fill}" stroke="${OL}" stroke-width="2.5"/><text x="${x}" y="${y+fs*.36}" font-family="Hind" font-weight="700" font-size="${fs}" text-anchor="middle" fill="${col}">${t}</text>`}
function cup(x,y,c="#fff"){return `<path d="M${x-9} ${y-18}h18l-2 18h-14z" fill="${c}" stroke="${OL}" stroke-width="2"/><path d="M${x+9} ${y-14}q8 0 7 6t-8 5" fill="none" stroke="${OL}" stroke-width="2"/>`}
function steamUp(x,y){return `<path d="M${x-4} ${y}q-6-8 0-14t0-14M${x+5} ${y}q-6-8 0-14t0-14" fill="none" stroke="#fff" stroke-width="2.5" opacity=".8" stroke-linecap="round"/>`}
function table(x,y,w){return `<rect x="${x-w/2}" y="${y}" width="${w}" height="12" rx="3" fill="#8a5432" stroke="${OL}" stroke-width="2.4"/><rect x="${x-w/2+12}" y="${y+12}" width="9" height="${818-y}" fill="#6b3f22" stroke="${OL}" stroke-width="2"/><rect x="${x+w/2-21}" y="${y+12}" width="9" height="${818-y}" fill="#6b3f22" stroke="${OL}" stroke-width="2"/>`}
function menu(x,y){return `<rect x="${x}" y="${y}" width="96" height="80" rx="4" fill="#2f4f3a" stroke="#6b3f22" stroke-width="6"/><text x="${x+48}" y="${y+24}" font-family="Poppins" font-size="14" font-weight="700" fill="#fff" text-anchor="middle">MENU</text><text font-family="Hind" font-size="12" fill="#f3efe0" text-anchor="middle"><tspan x="${x+48}" y="${y+42}">चाय ₹40</tspan><tspan x="${x+48}" y="${y+57}">समोसा ₹30</tspan><tspan x="${x+48}" y="${y+72}">कॉफी ₹90</tspan></text>`}
function lamp(x,y=250,len=60){return `<line x1="${x}" y1="${y}" x2="${x}" y2="${y+len}" stroke="${OL}" stroke-width="2"/><path d="M${x-22} ${y+len+16}Q${x} ${y+len-12} ${x+22} ${y+len+16}Z" fill="#2b2b3a" stroke="${OL}" stroke-width="2"/><ellipse cx="${x}" cy="${y+len+20}" rx="10" ry="5" fill="#ffe7a0"/><path d="M${x-20} ${y+len+18}L${x-70} ${y+len+180}H${x+70}L${x+20} ${y+len+18}Z" fill="#fff3c0" opacity=".12"/>`}
function win(x,y,w,h,mode="day"){const sky={day:"#9fd6f5",night:"#1d2a5a",storm:"#2a2f4a",dusk:"#f6a96b"}[mode];let o=`<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${sky}" stroke="#f5f0e6" stroke-width="7"/>`;
 if(mode==="night")o+=`<path d="M${x+w*.62} ${y+h*.22}a14 14 0 1 0 12 22a11 11 0 1 1-12-22z" fill="#fff6d0"/>`;
 if(mode==="day")o+=`<ellipse cx="${x+w*.3}" cy="${y+h*.3}" rx="18" ry="8" fill="#fff"/><ellipse cx="${x+w*.7}" cy="${y+h*.65}" rx="14" ry="6" fill="#fff"/>`;
 if(mode==="storm")o+=`<path d="M${x+w*.55} ${y+8}l-14 30h12l-10 30 26-38h-13l9-22z" fill="#ffe14d" stroke="${OL}" stroke-width="1.5"/>`;
 return o+`<line x1="${x+w/2}" y1="${y}" x2="${x+w/2}" y2="${y+h}" stroke="#f5f0e6" stroke-width="5"/><line x1="${x}" y1="${y+h/2}" x2="${x+w}" y2="${y+h/2}" stroke="#f5f0e6" stroke-width="5"/><rect x="${x}" y="${y}" width="${w}" height="${h}" fill="none" stroke="${OL}" stroke-width="2"/>`}
function shelf(x,y,w,items=""){let o=`<rect x="${x}" y="${y}" width="${w}" height="9" fill="#8a5432" stroke="${OL}" stroke-width="2"/>`;
 if(items==="books"){const c=["#c0392b","#2e86de","#27ae60","#f1c40f","#8e44ad","#e67e22"];let bx=x+8;c.forEach((k,i)=>{const bh=34+(i%3)*6;o+=`<rect x="${bx}" y="${y-bh}" width="13" height="${bh}" fill="${k}" stroke="${OL}" stroke-width="1.6"/>`;bx+=15})}
 return o}
function plant(x,y,s=1){return `<g transform="translate(${x} ${y}) scale(${s})"><path d="M-14 0h28l-4 30h-20z" fill="#c26b3c" stroke="${OL}" stroke-width="2"/>${[-40,-15,15,40].map(a=>`<ellipse cx="0" cy="-22" rx="7" ry="22" fill="#3f9b62" stroke="${OL}" stroke-width="1.8" transform="rotate(${a} 0 0)"/>`).join("")}</g>`}
function frameP(x,y,w,h,inner=""){return `<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="#fff6e0" stroke="#c9952e" stroke-width="5"/><rect x="${x}" y="${y}" width="${w}" height="${h}" fill="none" stroke="${OL}" stroke-width="1.5"/>${inner}`}
function room(wall,wall2,floor="#9a6a45"){return `<rect x="60" y="200" width="420" height="650" fill="${wall}"/><rect x="60" y="560" width="420" height="190" fill="${wall2}" opacity=".55"/><rect x="60" y="742" width="420" height="110" fill="${floor}"/>${[770,800,830].map(y=>`<line x1="60" y1="${y}" x2="480" y2="${y}" stroke="#0003" stroke-width="1.5"/>`).join("")}<rect x="60" y="736" width="420" height="9" fill="#6b3f22"/>`}
function outdoor(s1,s2,ground="#7cc36b",g2="#5aa457"){return `<defs><linearGradient id="sk${seed}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${s1}"/><stop offset="1" stop-color="${s2}"/></linearGradient></defs><rect x="60" y="200" width="420" height="650" fill="url(#sk${seed})"/><path d="M60 640Q160 590 270 630T480 620V850H60Z" fill="${g2}"/><rect x="60" y="720" width="420" height="130" fill="${ground}"/>`}
function tree(x,y,s=1){return `<g transform="translate(${x} ${y}) scale(${s})"><rect x="-9" y="-120" width="18" height="120" fill="#7a4a2a" stroke="${OL}" stroke-width="2"/><circle cx="0" cy="-150" r="50" fill="#3f9b62" stroke="${OL}" stroke-width="2"/><circle cx="-34" cy="-122" r="30" fill="#4caf6a" stroke="${OL}" stroke-width="2"/><circle cx="34" cy="-125" r="32" fill="#4caf6a" stroke="${OL}" stroke-width="2"/></g>`}
function door(x,y){return `<rect x="${x}" y="${y}" width="80" height="${742-y}" fill="#8a5432" stroke="${OL}" stroke-width="2.4"/><rect x="${x+10}" y="${y+12}" width="60" height="70" fill="none" stroke="#6b3f22" stroke-width="3"/><rect x="${x+10}" y="${y+96}" width="60" height="70" fill="none" stroke="#6b3f22" stroke-width="3"/><circle cx="${x+66}" cy="${y+(742-y)/2+10}" r="5" fill="${G}" stroke="${OL}"/>`}
function sofa(x,y,w,c="#c85a54"){return `<rect x="${x}" y="${y}" width="${w}" height="70" rx="14" fill="${c}" stroke="${OL}" stroke-width="2.4"/><rect x="${x-12}" y="${y+30}" width="26" height="66" rx="10" fill="${c}" stroke="${OL}" stroke-width="2.4"/><rect x="${x+w-14}" y="${y+30}" width="26" height="66" rx="10" fill="${c}" stroke="${OL}" stroke-width="2.4"/><rect x="${x+10}" y="${y+58}" width="${w-20}" height="38" fill="${c}" stroke="${OL}" stroke-width="2.4"/>`}
function bouquet(x,y){return `<path d="M${x-4} ${y}L${x-10} ${y-40}M${x} ${y}L${x} ${y-44}M${x+4} ${y}L${x+12} ${y-38}" stroke="#2f8f4e" stroke-width="3"/>${[[-12,-46,"#ff4f7b"],[0,-52,"#ffcf3d"],[12,-44,"#ff4f7b"],[-5,-36,"#ff8fb1"],[7,-34,"#fff"]].map(([dx,dy,c])=>`<circle cx="${x+dx}" cy="${y+dy}" r="8" fill="${c}" stroke="${OL}" stroke-width="1.6"/>`).join("")}<path d="M${x-12} ${y-22}L${x} ${y+6}L${x+12} ${y-22}Z" fill="#f6e1b5" stroke="${OL}" stroke-width="1.8"/>`}
function gift(x,y,w,c){return `<rect x="${x-w/2}" y="${y-w*.8}" width="${w}" height="${w*.8}" fill="${c}" stroke="${OL}" stroke-width="2"/><rect x="${x-4}" y="${y-w*.8}" width="8" height="${w*.8}" fill="#ffd54a"/><path d="M${x} ${y-w*.8}q-12-14-16-2t16 2q12-14 16-2t-16 2" fill="#ffd54a" stroke="${OL}" stroke-width="1.6"/>`}
function phone(x,y,w=26,h=46,inner=""){return `<rect x="${x-w/2}" y="${y-h/2}" width="${w}" height="${h}" rx="5" fill="#1f2333" stroke="${OL}" stroke-width="2"/><rect x="${x-w/2+3}" y="${y-h/2+5}" width="${w-6}" height="${h-10}" rx="2" fill="#7fd3ff"/>${inner}`}
function thought(x,y,r,inner,tx,ty){return `<circle cx="${tx}" cy="${ty}" r="4" fill="#fff" stroke="${OL}" stroke-width="2"/><circle cx="${(tx+x)/2}" cy="${(ty+y+r)/2}" r="7" fill="#fff" stroke="${OL}" stroke-width="2"/>${[[-r*.6,-r*.2],[r*.6,-r*.2],[0,-r*.55],[-r*.35,r*.35],[r*.35,r*.35]].map(([dx,dy])=>`<circle cx="${x+dx}" cy="${y+dy}" r="${r*.55}" fill="#fff" stroke="${OL}" stroke-width="2"/>`).join("")}<ellipse cx="${x}" cy="${y}" rx="${r*1.05}" ry="${r*.75}" fill="#fff"/>${inner}`}
function butterfly(x,y){return `<g transform="translate(${x} ${y}) rotate(-15)"><ellipse cx="-9" cy="-5" rx="10" ry="8" fill="#ff9f43" stroke="${OL}" stroke-width="1.6"/><ellipse cx="9" cy="-5" rx="10" ry="8" fill="#ff9f43" stroke="${OL}" stroke-width="1.6"/><ellipse cx="-7" cy="7" rx="7" ry="6" fill="#ffd54a" stroke="${OL}" stroke-width="1.6"/><ellipse cx="7" cy="7" rx="7" ry="6" fill="#ffd54a" stroke="${OL}" stroke-width="1.6"/><rect x="-2" y="-10" width="4" height="22" rx="2" fill="${OL}"/></g>`}
function umbrella(x,y,r,c="#e63462"){return `<path d="M${x-r} ${y}A${r} ${r*.8} 0 0 1 ${x+r} ${y}Q${x+r*.75} ${y-10} ${x+r/2} ${y}Q${x+r/4} ${y-10} ${x} ${y}Q${x-r/4} ${y-10} ${x-r/2} ${y}Q${x-r*.75} ${y-10} ${x-r} ${y}Z" fill="${c}" stroke="${OL}" stroke-width="2.4"/><path d="M${x-r/2} ${y}Q${x-r/3} ${y-r*.7} ${x} ${y-r*.8}Q${x+r/3} ${y-r*.7} ${x+r/2} ${y}" fill="none" stroke="#0003" stroke-width="2"/><line x1="${x}" y1="${y-r*.8}" x2="${x}" y2="${y+r*.9}" stroke="${OL}" stroke-width="3"/><path d="M${x} ${y+r*.9}q0 10 -8 10t-8-8" fill="none" stroke="${OL}" stroke-width="3"/>`}
function rain(n=60){let o="";for(let i=0;i<n;i++){const x=60+rnd()*420,y=200+rnd()*600;o+=`<line x1="${x}" y1="${y}" x2="${x-5}" y2="${y+18}" stroke="#b8d8ff" stroke-width="2" opacity=".7"/>`}return o}
function sticky(x,y,c,t,rot=0){return `<g transform="translate(${x} ${y}) rotate(${rot})"><rect x="-38" y="-24" width="76" height="48" fill="${c}" stroke="${OL}" stroke-width="1.6"/><rect x="-10" y="-28" width="20" height="8" fill="#ffffff99"/><text y="6" font-family="Hind" font-weight="700" font-size="13" text-anchor="middle" fill="#3b1f10">${t}</text></g>`}
function clock(x,y,r,h=10,m=0){const ha=R(h*30+m/2-90),ma=R(m*6-90);return `<circle cx="${x}" cy="${y}" r="${r}" fill="#fff" stroke="${OL}" stroke-width="3"/>${[0,3,6,9].map(k=>{const a=R(k*30-90);return `<circle cx="${x+(r-6)*Math.cos(a)}" cy="${y+(r-6)*Math.sin(a)}" r="1.8" fill="${OL}"/>`}).join("")}<line x1="${x}" y1="${y}" x2="${x+r*.5*Math.cos(ha)}" y2="${y+r*.5*Math.sin(ha)}" stroke="${OL}" stroke-width="3" stroke-linecap="round"/><line x1="${x}" y1="${y}" x2="${x+r*.78*Math.cos(ma)}" y2="${y+r*.78*Math.sin(ma)}" stroke="${OL}" stroke-width="2" stroke-linecap="round"/>`}
function progress(x,y,w,p,label){return `<text x="${x}" y="${y-10}" font-family="Hind" font-weight="700" font-size="18" fill="#3b1f10">${label}</text><rect x="${x}" y="${y}" width="${w}" height="24" rx="12" fill="#fff" stroke="${OL}" stroke-width="2.4"/><rect x="${x+3}" y="${y+3}" width="${(w-6)*p}" height="18" rx="9" fill="${p>=1?"#3fbf6a":"#ffb020"}"/><text x="${x+w-8}" y="${y+18}" font-family="Poppins" font-weight="700" font-size="12" text-anchor="end" fill="#3b1f10">${Math.round(p*100)}%</text>`}
function padlock(x,y){return `<path d="M${x-12} ${y-6}v-12a12 12 0 0 1 24 0v12" fill="none" stroke="#8a8a9a" stroke-width="5"/><path d="M${x} ${y+28}C${x-6} ${y+18} ${x-24} ${y+12} ${x-24} ${y}C${x-24} ${y-12} ${x-6} ${y-14} ${x} ${y-4}C${x+6} ${y-14} ${x+24} ${y-12} ${x+24} ${y}C${x+24} ${y+12} ${x+6} ${y+18} ${x} ${y+28}Z" fill="${G}" stroke="${OL}" stroke-width="2.4"/><circle cx="${x}" cy="${y+4}" r="3.5" fill="${OL}"/><rect x="${x-1.5}" y="${y+5}" width="3" height="8" fill="${OL}"/>`}
function puffs(x,y){return [[-22,0,14],[0,-14,17],[22,0,14],[0,6,12]].map(([dx,dy,r])=>`<circle cx="${x+dx}" cy="${y+dy}" r="${r}" fill="#f1f1f1" stroke="${OL}" stroke-width="2" opacity=".95"/>`).join("")}
function bolt(x,y,s=1,c="#ffe14d"){return `<path transform="translate(${x} ${y}) scale(${s})" d="M4-30L-12 4h12L-6 30L16-6H4L12-30Z" fill="${c}" stroke="${OL}" stroke-width="2"/>`}
function bag(x,y,c,label=""){return `<path d="M${x-9} ${y-40}q0-14 9-14t9 14" fill="none" stroke="${OL}" stroke-width="2.4"/><path d="M${x-18} ${y-42}h36l4 46h-44z" fill="${c}" stroke="${OL}" stroke-width="2.4"/>${label?`<text x="${x}" y="${y-12}" font-family="Hind" font-weight="700" font-size="11" text-anchor="middle" fill="#fff">${label}</text>`:""}`}
function tick(x,y,c="#2fae5a"){return `<path d="M${x} ${y}l6 7 12-14" fill="none" stroke="${c}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>`}
function balloon(x,y,c){return `<path d="M${x} ${y+30}q-6 30 4 60" fill="none" stroke="#fff" stroke-width="1.5"/><ellipse cx="${x}" cy="${y}" rx="20" ry="25" fill="${c}" stroke="${OL}" stroke-width="2"/><ellipse cx="${x-7}" cy="${y-9}" rx="5" ry="8" fill="#fff" opacity=".5"/>`}
function teddy(x,y){return `<circle cx="${x-14}" cy="${y-40}" r="8" fill="#b9773c" stroke="${OL}" stroke-width="1.8"/><circle cx="${x+14}" cy="${y-40}" r="8" fill="#b9773c" stroke="${OL}" stroke-width="1.8"/><ellipse cx="${x}" cy="${y-12}" rx="20" ry="16" fill="#b9773c" stroke="${OL}" stroke-width="1.8"/><circle cx="${x}" cy="${y-32}" r="16" fill="#c98b4c" stroke="${OL}" stroke-width="1.8"/><circle cx="${x-5}" cy="${y-34}" r="2" fill="${OL}"/><circle cx="${x+5}" cy="${y-34}" r="2" fill="${OL}"/><ellipse cx="${x}" cy="${y-27}" rx="5" ry="3.5" fill="#f3d2a8"/>`}
function crowd(x0,n,y=742){let o="";for(let i=0;i<n;i++){const x=x0+i*34,h=130+((i*37)%30);o+=`<path d="M${x-18} ${y}v-${h-40}q0-18 18-18t18 18v${h-40}z" fill="#2a1840" opacity=".85"/><circle cx="${x}" cy="${y-h+4}" r="16" fill="#2a1840" opacity=".85"/><circle cx="${x+5}" cy="${y-h+2}" r="2.5" fill="#ff4d4d"/>`}return o}
function infinity(x,y,s=1,c="#ffd66b"){return `<path transform="translate(${x} ${y}) scale(${s})" d="M0 0C-12-18-36-18-36 0S-12 18 0 0S36-18 36 0S12 18 0 0Z" fill="none" stroke="${c}" stroke-width="7" stroke-linecap="round"/>`}

/* ---------- character ---------- */
function arm(sx,sy,A,B,sleeve,skin,full,bangle){
 const up=full?`<rect x="-8.5" y="-6" width="17" height="80" rx="8" fill="${sleeve}" stroke="${OL}" stroke-width="2.4"/>`:`<rect x="-7.5" y="-4" width="15" height="78" rx="7.5" fill="${skin}" stroke="${OL}" stroke-width="2.4"/><rect x="-9.5" y="-7" width="19" height="32" rx="7" fill="${sleeve}" stroke="${OL}" stroke-width="2.4"/>`;
 const fore=`<g transform="translate(0 70) rotate(${B})">${full?`<rect x="-8" y="-4" width="16" height="58" rx="7" fill="${sleeve}" stroke="${OL}" stroke-width="2.4"/>`:`<rect x="-7" y="-4" width="14" height="66" rx="7" fill="${skin}" stroke="${OL}" stroke-width="2.4"/>`}${bangle?`<path d="M-7 44h14M-7 50h14" stroke="${G}" stroke-width="3.2"/>`:""}<circle cy="64" r="9" fill="${skin}" stroke="${OL}" stroke-width="2.4"/></g>`;
 return `<g transform="translate(${sx} ${sy}) rotate(${A})">${up}${fore}</g>`}
function handAt(sx,sy,A,B){const ex=sx-70*Math.sin(R(A)),ey=sy+70*Math.cos(R(A));return [ex-64*Math.sin(R(A+B)),ey+64*Math.cos(R(A+B))]}
function face(o,f){const L=o.look||0,e=o.ex;let s="";
 const brow={calm:`M${-15+L} -305Q${-9+L} -308 ${-3+L} -305M${3+L} -305Q${9+L} -308 ${15+L} -305`,angry:`M-16 -310L-3 -302M16 -310L3 -302`,sad:`M-15 -302L-4 -308M15 -302L4 -308`,up:`M-15 -310Q-9 -315 -3 -310M3 -310Q9 -315 15 -310`,smug:`M-15 -306Q-9 -308 -3 -305M3 -309Q9 -315 15 -311`,squint:`M-16 -306L-3 -301M16 -306L3 -301`};
 const lid=(dx)=>`<path d="M${dx-6+L} -294Q${dx+L} -298 ${dx+6+L} -294" fill="none" stroke="${OL}" stroke-width="2.4" stroke-linecap="round"/><circle cx="${dx+L*.6}" cy="-292" r="2.3" fill="${OL}"/>`;
 const closed=(dx)=>`<path d="M${dx-6} -292Q${dx} -299 ${dx+6} -292" fill="none" stroke="${OL}" stroke-width="2.6" stroke-linecap="round"/>`;
 const open=(dx,r=5)=>`<ellipse cx="${dx}" cy="-293" rx="${r}" ry="${r*.85}" fill="#fff" stroke="${OL}" stroke-width="1.8"/><circle cx="${dx+L}" cy="-293" r="2.6" fill="${OL}"/>`;
 const slit=(dx)=>`<path d="M${dx-7} -293H${dx+7}" stroke="${OL}" stroke-width="2.6" stroke-linecap="round"/><circle cx="${dx+L*.5}" cy="-293.5" r="1.8" fill="${OL}"/>`;
 const mouth={smile:`<path d="M-7 -279Q0 -272 7 -279" fill="none" stroke="${OL}" stroke-width="2.4" stroke-linecap="round"/>`,
  open:`<path d="M-8 -281Q0 -268 8 -281Z" fill="#8a2323" stroke="${OL}" stroke-width="2"/>`,
  big:`<path d="M-11 -283Q0 -263 11 -283Z" fill="#8a2323" stroke="${OL}" stroke-width="2"/><path d="M-9 -282H9" stroke="#fff" stroke-width="3"/>`,
  frown:`<path d="M-6 -275Q0 -281 6 -275" fill="none" stroke="${OL}" stroke-width="2.4" stroke-linecap="round"/>`,
  flat:`<path d="M-5 -277H5" stroke="${OL}" stroke-width="2.4" stroke-linecap="round"/>`,
  o:`<ellipse cx="0" cy="-277" rx="4" ry="5" fill="#6a1515" stroke="${OL}" stroke-width="1.6"/>`,
  smirk:`<path d="M-6 -277Q3 -274 9 -282" fill="none" stroke="${OL}" stroke-width="2.4" stroke-linecap="round"/>`,
  wavy:`<path d="M-8 -277q2-3 4 0t4 0t4 0t4 0" fill="none" stroke="${OL}" stroke-width="2" stroke-linecap="round"/>`,
  grit:`<rect x="-9" y="-283" width="18" height="9" rx="3" fill="#fff" stroke="${OL}" stroke-width="2"/><path d="M-9 -278.5H9M-3 -283V-274M3 -283V-274" stroke="${OL}" stroke-width="1.2"/>`};
 const blush=`<ellipse cx="-15" cy="-283" rx="5" ry="3" fill="#e5737a" opacity=".55"/><ellipse cx="15" cy="-283" rx="5" ry="3" fill="#e5737a" opacity=".55"/>`;
 const B=k=>`<path d="${brow[k]}" fill="none" stroke="${OL}" stroke-width="2.4" stroke-linecap="round"/>`;
 switch(e){
  case"smile":s=B("calm")+closed(-9)+closed(9)+mouth.smile+blush;break;
  case"happy":s=B("calm")+closed(-9)+closed(9)+mouth.open+blush;break;
  case"laugh":s=B("up")+closed(-9)+closed(9)+mouth.big+blush;break;
  case"calm":s=B("calm")+lid(-9)+lid(9)+mouth.smile;break;
  case"neutral":s=B("calm")+lid(-9)+lid(9)+mouth.flat;break;
  case"look":s=B("calm")+open(-9)+open(9)+mouth.smile;break;
  case"annoyed":s=B("angry")+lid(-9)+lid(9)+mouth.frown;break;
  case"angry":s=`<ellipse cx="0" cy="-292" rx="24" ry="30" fill="#e53935" opacity=".35"/>`+B("angry")+open(-9,4.2)+open(9,4.2)+mouth.grit;break;
  case"sad":s=B("sad")+lid(-9)+lid(9)+mouth.frown+`<path d="M-10 -286q-3 7 0 9t3-5z" fill="#7fc8ff"/>`;break;
  case"shock":s=B("up")+open(-9,6)+open(9,6)+mouth.o;break;
  case"love":s=B("up")+heart(-9,-300,6,"#ff3d6e")+heart(9,-300,6,"#ff3d6e")+mouth.open+blush;break;
  case"smug":s=B("smug")+lid(-9)+lid(9)+mouth.smirk;break;
  case"squint":s=B("squint")+slit(-9)+slit(9)+mouth.smirk;break;
  case"nervous":s=B("sad")+open(-9,5)+open(9,5)+mouth.wavy+`<path d="M24 -318q-6 9 0 12t6-5z" fill="#7fc8ff" stroke="${OL}" stroke-width="1.2"/>`;break;
  case"pout":s=B("angry")+lid(-9)+lid(9)+`<ellipse cx="-14" cy="-282" rx="8" ry="7" fill="#e5737a" opacity=".55"/><ellipse cx="14" cy="-282" rx="8" ry="7" fill="#e5737a" opacity=".55"/><ellipse cx="0" cy="-277" rx="3.5" ry="2.6" fill="none" stroke="${OL}" stroke-width="2"/>`;break;
  case"shout":s=`<ellipse cx="0" cy="-292" rx="24" ry="30" fill="#e53935" opacity=".3"/>`+B("angry")+slit(-9)+slit(9)+`<path d="M-12 -284Q0 -258 12 -284Z" fill="#8a2323" stroke="${OL}" stroke-width="2"/><path d="M-6 -268Q0 -262 6 -268" fill="#ff7a7a"/>`;break;
  case"cry":s=B("sad")+closed(-9)+closed(9)+`<path d="M-9 -278Q0 -268 9 -278Z" fill="#8a2323" stroke="${OL}" stroke-width="2"/><path d="M-12 -289q-6 14-2 30M12 -289q6 14 2 30" fill="none" stroke="#7fc8ff" stroke-width="4" stroke-linecap="round"/>`;break;
  case"sweet":s=B("angry")+closed(-9)+closed(9)+mouth.smile+blush+`<path d="M14 -322l6 6m0-6l-6 6M18 -326v14M11 -319h14" stroke="#e53935" stroke-width="2.6" stroke-linecap="round"/>`;break;
  case"fake":s=B("angry")+lid(-9)+lid(9)+`<path d="M-9 -280Q0 -272 9 -280" fill="#fff" stroke="${OL}" stroke-width="2"/>`;break;
  case"dizzy":s=B("up")+[-9,9].map(dx=>`<path d="M${dx} -293m-5 0a5 5 0 1 0 5-5a3.5 3.5 0 1 0 3 3.5" fill="none" stroke="${OL}" stroke-width="1.8"/>`).join("")+mouth.wavy+`<path d="M24 -318q-6 9 0 12t6-5z" fill="#7fc8ff" stroke="${OL}" stroke-width="1.2"/>`;break;
 }
 s+=`<path d="M1 -291Q3.5 -285 -1 -284" fill="none" stroke="${OL}" stroke-width="1.8" stroke-linecap="round"/>`;
 if(f)s+=`<circle cx="0" cy="-309" r="2.6" fill="#d62828"/>`;
 if(o.glasses)s+=`<circle cx="-9" cy="-293" r="8.5" fill="#ffffff22" stroke="${OL}" stroke-width="2.2"/><circle cx="9" cy="-293" r="8.5" fill="#ffffff22" stroke="${OL}" stroke-width="2.2"/><path d="M-0.5 -294h1" stroke="${OL}" stroke-width="2.2"/>`;
 if(o.shades)s+=`<path d="M-19 -299H19V-293Q17 -284 9 -285Q2 -286 1 -294H-1Q-2 -286 -9 -285Q-17 -284 -19 -293Z" fill="#141420" stroke="${OL}" stroke-width="1.6"/>`;
 if(o.mus)s+=`<path d="M-10 -283Q0 -290 10 -283Q0 -280 -10 -283Z" fill="${o.hair||"#2b1a12"}" stroke="${OL}" stroke-width="1.2"/>`;
 return s}
function P(o){
 const d=Object.assign({s:1,g:"f",top:"#8b1e3f",bot:"#e8b923",skin:SKIN[0],hair:"#2b1a12",la:8,lb:0,ra:8,rb:0,ex:"calm",trim:"#f2b63f",pants:"#23284a"},o);
 const f=d.g==="f",sx=f?27:32,sy=-246;let s="";
 if(d.pack)s+=`<rect x="-44" y="-252" width="88" height="96" rx="16" fill="#a0522d" stroke="${OL}" stroke-width="2.4"/>`;
 if(f)s+=`<path d="M-27 -298C-35 -262 -31 -236 -24 -226L24 -226C31 -236 35 -262 27 -298Z" fill="${d.hair}" stroke="${OL}" stroke-width="2.4"/>`;
 if(f){
  const dk="#0000002a";
  s+=`<path d="M-25 -180L25 -180L64 -10Q0 2 -64 -10Z" fill="${d.bot}" stroke="${OL}" stroke-width="2.4"/><path d="M-10 -172L-26 -26M10 -172L26 -26M0 -172V-20" stroke="${dk}" stroke-width="3"/><path d="M-64 -10Q0 2 64 -10L60 -28Q0 -16 -60 -28Z" fill="${d.trim}" stroke="${OL}" stroke-width="2.2"/>${[-48,-32,-16,0,16,32,48].map(x=>`<circle cx="${x}" cy="${-15+Math.abs(x)*.03}" r="2.2" fill="#8a2323"/>`).join("")}<ellipse cx="-16" cy="-3" rx="11" ry="5" fill="#5a3a28" stroke="${OL}" stroke-width="1.6"/><ellipse cx="16" cy="-3" rx="11" ry="5" fill="#5a3a28" stroke="${OL}" stroke-width="1.6"/>`;
  s+=`<path d="M-29 -252Q-31 -246 -29 -238L-24 -177L24 -177L29 -238Q31 -246 29 -252Q15 -258 0 -258Q-15 -258 -29 -252Z" fill="${d.top}" stroke="${OL}" stroke-width="2.4"/><path d="M-26 -182H26V-172H-26Z" fill="${d.trim}" stroke="${OL}" stroke-width="2"/><path d="M-11 -257L0 -241L11 -257Z" fill="${d.skin}" stroke="${OL}" stroke-width="2"/><path d="M-10 -255Q0 -237 10 -255" fill="none" stroke="${G}" stroke-width="3"/>`;
  if(d.sash)s+=`<path d="M-30 -250L-18 -256L27 -186L16 -176Z" fill="${d.sash}" stroke="${OL}" stroke-width="2"/>`;
 }else{
  s+=`<path d="M-26 -98L-24 -6L-4 -6L-1 -98ZM1 -98L4 -6L24 -6L26 -98Z" fill="${d.pants}" stroke="${OL}" stroke-width="2.4"/><ellipse cx="-15" cy="-4" rx="13" ry="6" fill="#2a1a12"/><ellipse cx="15" cy="-4" rx="13" ry="6" fill="#2a1a12"/>`;
  s+=`<path d="M-33 -254Q-35 -246 -34 -236L-40 -94L40 -94L34 -236Q35 -246 33 -254Q17 -260 0 -260Q-17 -260 -33 -254Z" fill="${d.top}" stroke="${OL}" stroke-width="2.4"/><path d="M-9 -259V-250Q0 -247 9 -250V-259" fill="${d.top}" stroke="${OL}" stroke-width="2"/><path d="M0 -250V-206M-34 -118L-37 -95M34 -118L37 -95" stroke="${OL}" stroke-width="2"/>${[-240,-228,-216].map(y=>`<circle cx="3.5" cy="${y}" r="1.8" fill="${OL}"/>`).join("")}`;
 }
 s+=`<rect x="-7" y="-268" width="14" height="20" fill="${d.skin}" stroke="${OL}" stroke-width="2"/>`;
 s+=`<ellipse cx="-24" cy="-290" rx="4.5" ry="7" fill="${d.skin}" stroke="${OL}" stroke-width="2"/><ellipse cx="24" cy="-290" rx="4.5" ry="7" fill="${d.skin}" stroke="${OL}" stroke-width="2"/>`;
 if(d.bun)s+=`<circle cx="0" cy="-330" r="11" fill="${d.hair}" stroke="${OL}" stroke-width="2.2"/>`;
 s+=`<ellipse cx="0" cy="-292" rx="24" ry="30" fill="${d.skin}" stroke="${OL}" stroke-width="2.4"/>`;
 s+=face(d,f);
 if(f)s+=`<path d="M-26 -288C-31 -334 31 -334 26 -288C22 -306 10 -316 0 -317C-10 -316 -22 -306 -26 -288Z" fill="${d.hair}" stroke="${OL}" stroke-width="2.4"/><path d="M0 -330V-318" stroke="#ffffff40" stroke-width="1.5"/><circle cx="-24" cy="-279" r="3.6" fill="${G}" stroke="${OL}" stroke-width="1.2"/><circle cx="24" cy="-279" r="3.6" fill="${G}" stroke="${OL}" stroke-width="1.2"/>`;
 else if(d.bald)s+=`<path d="M-25 -290C-26 -304 -22 -312 -17 -315L-15 -298ZM25 -290C26 -304 22 -312 17 -315L15 -298Z" fill="${d.hair}" stroke="${OL}" stroke-width="2"/>`;
 else s+=`<path d="M-25 -290C-29 -336 29 -338 25 -290C24 -303 18 -312 9 -315C1 -309 -15 -310 -25 -290Z" fill="${d.hair}" stroke="${OL}" stroke-width="2.4"/>`;
 if(d.crown)s+=`<path d="M-20 -318L-22 -344L-10 -332L0 -350L10 -332L22 -344L20 -318Z" fill="${G}" stroke="${OL}" stroke-width="2.2"/><circle cx="0" cy="-330" r="3" fill="#d62828"/>`;
 if(d.badge)s+=`<circle cx="-17" cy="-222" r="10" fill="#4b1a7a" stroke="${G}" stroke-width="2.6"/><text x="-17" y="-219.5" font-family="Poppins" font-weight="700" font-size="7" text-anchor="middle" fill="#ffd66b">${d.badge}</text>`;
 s+=arm(-sx,sy,d.la,d.lb,d.top,d.skin,!f,f)+arm(sx,sy,-d.ra,-d.rb,d.top,d.skin,!f,f);
 const W=([hx,hy])=>[d.x+hx*d.s,d.y+hy*d.s];
 return {svg:`<g transform="translate(${d.x} ${d.y}) scale(${d.s})">${s}</g>`,lh:W(handAt(-sx,sy,d.la,d.lb)),rh:W(handAt(sx,sy,-d.ra,-d.rb)),head:[d.x,d.y-292*d.s]};
}

/* ---------- v2 additions ---------- */
// left rail: rank medallions 12 (top) to 1 (bottom); right rail: loyalty meter
function rails(from,cur,glowQ){let o="";
 o+=`<text x="33" y="272" font-family="Poppins" font-weight="700" font-size="11" text-anchor="middle" fill="#ffd77a">12</text>`;
 for(let i=0;i<12;i++){const rk=12-i,y=292+i*47.5,on=from&&rk>=from,c=rk===cur,q=glowQ&&glowQ.includes(rk);const r=c?18:14;
  if(c||q)o+=`<circle cx="33" cy="${y}" r="${r+12}" fill="url(#gold)"/>`;
  o+=on?`<circle cx="33" cy="${y}" r="${r}" fill="#4b1a7a" stroke="url(#goldline)" stroke-width="${c?4:3}"/><text x="33" y="${y+r*.42}" font-family="Noto Sans Symbols" font-weight="700" font-size="${r*1.05}" text-anchor="middle" fill="#ffd66b">${GL[rk]}&#xFE0E;</text>`
       :`<circle cx="33" cy="${y}" r="${r}" fill="#2a0b4a" stroke="${q?"#ffd77a":"#8a6ab0"}" stroke-width="2" stroke-dasharray="${q?"":"3 3"}"/><text x="33" y="${y+5}" font-family="Poppins" font-weight="700" font-size="13" text-anchor="middle" fill="${q?"#ffd77a":"#b9a3d6"}">?</text>`;
 }
 const n=from?13-from:0,fill=n/12,top=300,h=500;
 o+=`<defs><linearGradient id="mt" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#e63462"/><stop offset="1" stop-color="#ff8fb1"/></linearGradient></defs>`;
 o+=`<rect x="496" y="${top}" width="22" height="${h}" rx="11" fill="#2a0b4a" stroke="url(#goldline)" stroke-width="3"/>`;
 if(n)o+=`<rect x="499" y="${top+h-3-(h-6)*fill}" width="16" height="${(h-6)*fill}" rx="8" fill="url(#mt)"/>`;
 for(let k=1;k<12;k++)o+=`<line x1="499" x2="505" y1="${top+h-h*k/12}" y2="${top+h-h*k/12}" stroke="#ffd77a" stroke-width="1.2" opacity=".7"/>`;
 o+=`<text transform="translate(511 ${top+h/2}) rotate(-90)" font-family="Hind" font-weight="700" font-size="13" text-anchor="middle" fill="#fff" opacity=".95">वफादारी</text>`;
 o+=heart(507,262,13,"#ff4f7b")+`<text x="507" y="826" font-family="Poppins" font-weight="700" font-size="12" text-anchor="middle" fill="#ffd77a">${n}/12</text>`;
 return o}
function scorpion(x,y,s,op=.72){return `<g transform="translate(${x} ${y}) scale(${s})" fill="#140a22" stroke="#140a22" opacity="${op}"><ellipse rx="34" ry="19"/>${[[30,-6,11],[46,-24,10],[54,-46,10],[50,-68,9],[37,-84,8],[20,-90,7]].map(([a,b,r])=>`<circle cx="${a}" cy="${b}" r="${r}"/>`).join("")}<path d="M14 -92L-4 -80L12 -78Z"/><path d="M-28 -6L-56 -26M-26 6L-54 22" stroke-width="7" fill="none"/><path d="M-56 -26q-14 -16 -26 -6q10 2 14 10q-12 4 -16 14q16 4 28 -18Z"/><path d="M-54 22q-14 16 -26 6q10 -2 14 -10q-12 -4 -16 -14q16 -4 28 18Z"/>${[-14,0,14].map(a=>`<path d="M${a} 14l-8 16M${a} -14l-8 -16" stroke-width="4" fill="none"/>`).join("")}</g>`}
function finger(x,y,ang,s=1,skin=SKIN[1]){return `<g transform="translate(${x} ${y}) rotate(${ang}) scale(${s})"><rect x="-4.5" y="-30" width="9" height="28" rx="4.5" fill="${skin}" stroke="${OL}" stroke-width="2"/></g>`}
