// One drawing per beat id in ../beats.js. Aarav plays each rashi; Riya reacts.
const S={};
const tag=(x,y,t)=>`<rect x="${x-40}" y="${y-15}" width="80" height="30" rx="15" fill="#fff3d0" stroke="#d9a640" stroke-width="2"/><text x="${x}" y="${y+5}" font-family="Poppins" font-weight="700" font-size="14" text-anchor="middle" fill="#4a2a10">${t}</text>`;
const thumb=(x,y,skin)=>`<g transform="translate(${x} ${y})"><rect x="-9" y="-6" width="18" height="16" rx="5" fill="${skin}" stroke="${OL}" stroke-width="2"/><rect x="-5" y="-22" width="8" height="18" rx="4" fill="${skin}" stroke="${OL}" stroke-width="2"/></g>`;
const cafe=()=>room("#f6d9a8","#e8b77a")+menu(372,330)+lamp(200,215,60)+table(270,690,150)+cup(232,690)+cup(300,690);
const night=()=>{let st="";for(let i=0;i<40;i++)st+=`<circle cx="${60+rnd()*420}" cy="${200+rnd()*420}" r="${rnd()*1.6+.5}" fill="#fff"/>`;return `<rect x="60" y="200" width="420" height="650" fill="#1a1238"/>${st}<rect x="60" y="742" width="420" height="110" fill="#2a1d4a"/>`};

S.c0=()=>{const a=AARAV(1,{badge:null,x:270,y:1330,s:2.3,la:6,ra:150,rb:30,ex:"squint"});
 return room("#3a2350","#2a1840","#2a1d3a")+`<circle cx="270" cy="560" r="230" fill="#e63462" opacity=".12"/>`+scorpion(140,520,2.1,.8)+a.svg+finger(a.rh[0],a.rh[1]-8,0,1.9)};
S.h1=()=>{const a=AARAV(null,{x:150,y:830,s:1.05,ra:28,rb:-6,ex:"look",look:3}),b=RIYA({x:390,y:830,s:1.05,la:28,lb:-6,ex:"smile"});
 return wheel(270,470,210)+heart(270,395,62,"#ff4f7b")+spark(220,360,12)+spark(330,440,9)+spark(270,300,8)+a.svg+b.svg+tag(150,452,"Aarav")+tag(390,452,"Riya")};
S.h2=()=>{const n=RIYA({x:400,y:830,s:1.1,ra:150,rb:20,la:20,lb:-110,ex:"happy"});
 return wheel(240,450,200)+`<text x="240" y="520" font-family="Rozha One" font-size="190" text-anchor="middle" fill="#ffd86b" stroke="#7a4a0e" stroke-width="6" paint-order="stroke">12</text><path d="M230 600q40 40 90 10" fill="none" stroke="#fff3b0" stroke-width="5" stroke-dasharray="8 8"/>`+spark(150,340,14)+spark(330,330,10)+spark(120,560,8)+n.svg};
S.h3=()=>{seed=33;const a=P({g:"m",top:"#f4efe6",pants:"#6d6d7a",hair:"#d8d4ce",bald:true,mus:true,glasses:true,skin:SKIN[1],x:205,y:815,la:14,lb:-4,ra:30,rb:-8,ex:"smile"}),b=RIYA({hair:"#d8d4ce",bun:true,bot:"#8b1e3f",x:335,y:815,la:30,lb:-8,ex:"smile"});
 return outdoor("#ffcf8a","#f5876b")+`<circle cx="270" cy="560" r="60" fill="#ffe9a8" opacity=".9"/>`+tree(420,740,1.1)+`<path d="M${a.lh[0]} ${a.lh[1]}L${a.lh[0]-6} 815" stroke="#6b3f22" stroke-width="6" stroke-linecap="round"/>`+a.svg+b.svg+hearts(6,170,370,340,470)};

S.r12a=()=>{const r=RIYA({x:180,y:812,la:18,lb:-140,ra:18,rb:-140,ex:"love"}),a=AARAV(12,{x:355,y:812,la:68,lb:-20,ex:"happy",look:-3});
 return cafe()+r.svg+a.svg+bouquet(a.lh[0],a.lh[1]+6)+hearts(4,150,260,380,470)};
S.r12b=()=>{const r=RIYA({x:180,y:812,la:22,lb:-150,ra:22,rb:-150,ex:"annoyed",look:4}),a=AARAV(12,{x:355,y:812,ra:40,rb:-115,ex:"look",look:4});
 return cafe()+r.svg+a.svg+phone(a.rh[0]-4,a.rh[1]-18)+butterfly(430,470)+thought(340,350,46,`<path d="M310 340l22-10-4 24z" fill="#ffcf3d" stroke="${OL}" stroke-width="1.5"/><circle cx="318" cy="342" r="2.5" fill="#c0392b"/><path d="M342 332l18 6-18 6-4-6z" fill="#7fb3ff" stroke="${OL}" stroke-width="1.5"/><text x="365" y="370" font-size="22" font-family="Noto Sans Symbols" fill="#8e44ad">♫</text>`,a.head[0]-6,a.head[1]-40)+bubble(150,440,44,40,"?",165,480,26)};

S.r11a=()=>{const r=RIYA({x:228,y:812,ra:72,rb:-38,ex:"smile"}),a=AARAV(11,{x:318,y:812,la:72,lb:-38,ex:"smile"});
 return room("#cfe8f0","#9fcfdd")+win(110,320,110,120,"day")+plant(420,710,1)+frameP(330,330,80,62,`<circle cx="356" cy="358" r="10" fill="#8b1e3f"/><circle cx="384" cy="358" r="10" fill="#22a39f"/>`)+sofa(110,640,320,"#3c7c8c")+a.svg+r.svg+hearts(5,190,350,360,470)};
S.r11b=()=>{seed=111;const a=AARAV(11,{x:290,y:815,la:150,lb:10,ra:150,rb:10,ex:"laugh",pack:true}),r=RIYA({x:115,y:770,s:.5,ra:160,rb:10,ex:"sad"});
 return outdoor("#7cc7ff","#d6f0ff","#8bc96f","#6aa65a")+`<path d="M60 640L160 470L240 600L330 430L480 650Z" fill="#8a7fb0" stroke="${OL}" stroke-width="2"/><path d="M160 470l-24 40h48zM330 430l-30 50h60z" fill="#fff"/><path d="M90 380L440 340" stroke="#7a4a0e" stroke-width="4"/><path d="M440 340l-18-8 4 16z" fill="#e63462" stroke="${OL}"/><path d="M90 380l-12-10M90 380l-12 8" stroke="#e63462" stroke-width="3"/>`+r.svg+a.svg+bubble(410,410,110,50,"आज़ादी!",360,470,22,"#fff3c4")+`<path d="M190 430q8-8 16 0q8-8 16 0M230 405q6-6 12 0q6-6 12 0" fill="none" stroke="${OL}" stroke-width="2"/>`};

S.r10a=()=>{seed=101;const a=AARAV(10,{x:190,y:815,ra:150,rb:20,ex:"laugh"}),b=P({g:"m",top:"#ec6b2d",skin:SKIN[3],x:350,y:815,la:150,lb:20,ex:"laugh",hair:"#3a2418"});
 const mx=(a.rh[0]+b.lh[0])/2,my=(a.rh[1]+b.lh[1])/2;
 return outdoor("#9fdcff","#e8f7ff")+tree(110,735,.95)+tree(440,735,.8)+a.svg+b.svg+`<circle cx="${mx}" cy="${my}" r="40" fill="url(#warm)"/>`+spark(mx,my-10,20)+spark(mx-30,my+10,10)+spark(mx+30,my+6,10)+`<g transform="translate(270 330)"><path d="M0-38L11-12L40-10L18 8L25 37L0 21L-25 37L-18 8L-40-10L-11-12Z" fill="#ffd54a" stroke="${OL}" stroke-width="2.4"/><text y="8" font-family="Poppins" font-weight="700" font-size="15" text-anchor="middle" fill="#3b1f10">BFF</text></g>`};
S.r10b=()=>{const a=AARAV(10,{x:180,y:812,la:4,ra:40,rb:-112,ex:"nervous"}),r=RIYA({x:345,y:812,la:62,lb:-20,ex:"love"});
 return room("#d9d3f0","#b5aedd")+win(320,330,110,100,"night")+lamp(150,215,50)+r.svg+heart(r.lh[0]-2,r.lh[1]-34,30,"#ff4f7b",-8)+a.svg+thumb(a.rh[0],a.rh[1]-14,SKIN[1])+bubble(170,410,110,48,"ठीक है।",185,450,22)};

S.r9a=()=>{seed=91;const r=RIYA({x:170,y:812,la:18,lb:-158,ra:18,rb:-158,ex:"shock"}),a=AARAV(9,{x:345,y:812,la:58,lb:-60,ra:30,rb:-60,ex:"laugh"});
 let conf="";for(let i=0;i<26;i++){const x=80+rnd()*380,y=230+rnd()*260;conf+=`<rect x="${x}" y="${y}" width="6" height="12" fill="${["#ff4f7b","#ffd54a","#4fc3f7","#7ed957"][i%4]}" transform="rotate(${rnd()*180} ${x} ${y})"/>`}
 return room("#ffe0c2","#f3b98a")+door(380,470)+frameP(110,330,70,56)+r.svg+a.svg+gift(a.lh[0]+4,a.lh[1]+8,44,"#4fc3f7")+gift(a.lh[0]+6,a.lh[1]-28,34,"#e86a92")+gift(a.lh[0]+4,a.lh[1]-56,26,"#7ed957")+bouquet(a.rh[0]+6,a.rh[1]+4)+conf+hearts(3,130,240,360,430)};
S.r9b=()=>{const r=RIYA({x:165,y:812,la:120,lb:25,ra:120,rb:25,ex:"shock"}),a=AARAV(9,{x:345,y:812,la:45,lb:-140,ra:45,rb:-140,ex:"angry"});
 return room("#ffe0c2","#f3b98a")+door(380,470)+frameP(110,330,70,56)+r.svg+a.svg+puffs(a.head[0]-34,a.head[1]-70)+puffs(a.head[0]+40,a.head[1]-60)+bolt(255,440,1.1)+`<path d="M230 810l14-12 8 12zM262 812l10-16 12 14zM292 808l16-6-4 12z" fill="#fff" stroke="${OL}" stroke-width="1.6"/>`+bubble(410,380,74,46,"हम्फ!",380,420,20,"#ffd3cf")};

S.r8a=()=>{const r=RIYA({x:205,y:812,ra:32,rb:-6,ex:"smile"}),a=AARAV(8,{x:335,y:812,la:32,lb:-6,ex:"smile"});
 const sc=`<g transform="translate(400 420)"><rect x="-3" y="-50" width="6" height="56" fill="${G}" stroke="${OL}"/><rect x="-36" y="-52" width="72" height="5" fill="${G}" stroke="${OL}"/><path d="M-34-47l-10 26h20zM34-47l-10 26h20z" fill="none" stroke="${OL}" stroke-width="1.4"/><path d="M-46-21h24a12 6 0 0 1-24 0zM22-21h24a12 6 0 0 1-24 0z" fill="${G}" stroke="${OL}"/></g>`;
 return room("#fbe3ec","#f0b9cc")+shelf(350,432,110)+sc+win(100,330,100,110,"day")+plant(115,716,.9)+r.svg+a.svg+hearts(3,220,320,370,430)};
S.r8b=()=>{seed=81;const a=AARAV(8,{x:270,y:812,la:66,lb:-4,ra:66,rb:-4,ex:"dizzy"}),m=P({g:"f",top:"#2f8f4e",bot:"#2f8f4e",trim:"#e8b923",hair:"#d8d4ce",bun:true,skin:SKIN[1],x:108,y:812,s:.85,ra:62,rb:-6,ex:"annoyed",look:3}),r=RIYA({x:432,y:812,s:.85,la:62,lb:-6,ex:"annoyed",look:-3});
 let th="";for(let i=0;i<7;i++)th+=`<ellipse cx="${270+(rnd()-.5)*30}" cy="${640+(rnd()-.5)*120}" rx="${40+rnd()*18}" ry="${16+rnd()*10}" fill="none" stroke="${i%2?"#e63462":"#ffc83d"}" stroke-width="3" transform="rotate(${rnd()*60-30} 270 640)"/>`;
 return room("#fbe3ec","#f0b9cc")+m.svg+r.svg+a.svg+th+bubble(115,420,74,44,"इधर!",120,460,20)+bubble(425,420,74,44,"उधर!",420,460,20)};

S.r7a=()=>{const cur=x=>`<path d="M${x} 200v650h90q-30-200 0-650z" fill="#b3122e" stroke="${OL}" stroke-width="2"/>${[20,45,70].map(d=>`<path d="M${x+d} 210q-10 300 0 630" stroke="#7d0c20" stroke-width="3" fill="none"/>`).join("")}`;
 const r=RIYA({x:200,y:812,ex:"love",ra:20,rb:-140}),a=AARAV(7,{x:318,y:812,crown:true,shades:true,la:66,lb:-36,ra:30,rb:-80,ex:"smile"});
 return `<rect x="60" y="200" width="420" height="650" fill="#7d0c20"/>`+[100,170,240,310,380,440].map(x=>`<rect x="${x}" y="200" width="30" height="650" fill="#f2b632" opacity=".35"/>`).join("")+`<rect x="60" y="742" width="420" height="110" fill="#5a1020"/>`+cur(60)+`<g transform="translate(540 0) scale(-1 1)">${cur(60)}</g><path d="M170 200L120 760H260L210 200Z" fill="#fff6c0" opacity=".15"/><path d="M330 200L280 760H420L370 200Z" fill="#fff6c0" opacity=".15"/>`+a.svg+r.svg+hearts(4,170,300,370,440)+spark(318,452,8)};
S.r7b=()=>{seed=71;const r=RIYA({x:150,y:800,s:.92,ra:20,rb:-150,la:20,lb:-150,ex:"shock",look:3}),a=AARAV(7,{x:275,y:812,s:1.05,crown:true,la:80,lb:4,ra:85,rb:6,ex:"angry",look:3});
 const lion=`<g opacity=".35" transform="translate(300 420) scale(1.5)"><circle r="60" fill="#2a1840"/>${Array.from({length:12},(_,i)=>`<circle cx="${70*Math.cos(R(i*30))}" cy="${70*Math.sin(R(i*30))}" r="26" fill="#2a1840"/>`).join("")}</g>`;
 return outdoor("#f39c6b","#7a4fb0","#4a3a6a","#3a2c58")+lion+crowd(385,3)+r.svg+a.svg+`<path d="M335 350l40-14M337 370l46 0M335 390l40 14" stroke="#fff3b0" stroke-width="4" stroke-linecap="round"/>`+bubble(150,390,130,48,"मैं हूँ ना!",215,440,22,"#fff3c4")};

S.r6a=()=>{const a=AARAV(6,{x:200,y:812,la:18,lb:-140,ra:18,rb:-140,ex:"love"}),r=RIYA({x:345,y:812,ex:"smile",look:-3,la:20,lb:-100});
 return room("#d6ecff","#a9d2f5")+balloon(110,330,"#ff6f91")+balloon(150,310,"#ffd54a")+shelf(330,440,120)+teddy(360,440)+`<rect x="405" y="412" width="26" height="28" fill="#e63462" stroke="${OL}" stroke-width="2"/>`+a.svg+r.svg+hearts(9,140,330,340,470)};
S.r6b=()=>{const r=RIYA({x:180,y:812,ex:"happy",ra:20,rb:-120}),a=AARAV(6,{x:350,y:812,la:58,lb:-48,ra:40,rb:-80,ex:"smile"});
 const tx=a.lh[0]-6,ty=a.lh[1]-2;
 return room("#d6ecff","#a9d2f5")+shelf(320,430,130)+`<rect x="335" y="390" width="34" height="40" rx="5" fill="#c0c7d0" stroke="${OL}" stroke-width="2"/><rect x="335" y="402" width="34" height="4" fill="${OL}"/><path d="M385 430v-30q20-10 40 0v30z" fill="#e63462" stroke="${OL}" stroke-width="2"/>`+sofa(90,630,200,"#5d8fc9")+r.svg+a.svg+`<rect x="${tx-34}" y="${ty-4}" width="68" height="8" rx="3" fill="#c9952e" stroke="${OL}" stroke-width="2"/>`+cup(tx-12,ty-4)+heart(tx+16,ty-20,8,"#e8a35a")+`<path d="M${tx-16} ${ty-26}q-8-10 0-18q8 8 0 18" fill="#fff" opacity=".7"/>`+hearts(3,200,320,370,430)};

S.r5a=()=>{const a=AARAV(5,{x:190,y:812,glasses:true,la:30,lb:-95,ra:30,rb:-95,ex:"calm"}),r=RIYA({x:355,y:812,ex:"shock",la:30,lb:-110});
 const bx=(a.lh[0]+a.rh[0])/2,by=(a.lh[1]+a.rh[1])/2;
 return room("#fdf3d6","#f0d79a")+sticky(130,370,"#ffe066","चाय: कम चीनी",-4)+sticky(225,345,"#ffb3c7","17 मार्च",5)+sticky(320,375,"#9fe0ff","गुलाब पसंद",-3)+sticky(405,345,"#c6f5a0","नींद: 11 बजे",4)+`<text x="270" y="430" font-family="Hind" font-weight="700" font-size="16" text-anchor="middle" fill="#8b1e3f">— Riya के बारे में —</text>`+plant(430,716,.85)+a.svg+r.svg+`<path d="M${bx-30} ${by-8}h60v30h-60z" fill="#fff" stroke="${OL}" stroke-width="2"/><path d="M${bx} ${by-8}v30" stroke="${OL}" stroke-width="2"/><path d="M${bx-22} ${by}h16M${bx-22} ${by+8}h14M${bx+6} ${by}h16" stroke="#8aa" stroke-width="2"/>`+cup(r.lh[0],r.lh[1]+4)};
S.r5b=()=>{seed=51;const r=RIYA({x:320,y:815,ex:"sad"}),a=AARAV(5,{x:200,y:815,glasses:true,ra:150,rb:-30,la:12,ex:"calm",look:3});
 return outdoor("#1d2a5a","#3b3f7a","#3a4a6a","#2e3a58")+`<rect x="420" y="380" width="8" height="360" fill="#555"/><circle cx="424" cy="380" r="14" fill="#ffe7a0"/><path d="M424 390L360 740H488Z" fill="#ffe7a0" opacity=".15"/>`+rain(80)+`<ellipse cx="270" cy="815" rx="150" ry="12" fill="#7fa6d8" opacity=".5"/>`+r.svg+a.svg+umbrella(a.rh[0]+20,a.rh[1]-20,110,"#e63462")};

S.r4a=()=>{const r=RIYA({x:170,y:812,ex:"love",la:20,lb:-140,ra:20,rb:-140}),a=AARAV(4,{x:340,y:770,glasses:true,ra:40,rb:-112,la:30,lb:-80,ex:"neutral",look:-3});
 return room("#e5e8ec","#c4cad2")+shelf(100,440,120,"books")+a.svg+`<rect x="250" y="660" width="200" height="16" rx="3" fill="#8a5432" stroke="${OL}" stroke-width="2.4"/><rect x="262" y="676" width="176" height="142" fill="#7a4a2a" stroke="${OL}" stroke-width="2.4"/><path d="M262 720h176M262 770h176" stroke="${OL}" stroke-width="2"/><path d="M300 660l10-46h70l10 46z" fill="#3a3f55" stroke="${OL}" stroke-width="2.2"/>`+thumb(a.rh[0],a.rh[1]-14,SKIN[1])+r.svg+bubble(170,390,140,48,"आई लव यू!",185,430,22,"#ffd3e0")+bubble(395,440,90,46,"हम्म।",375,480,22)};
S.r4b=()=>{const r=RIYA({x:170,y:812,ex:"smile",la:22,lb:-150}),a=AARAV(4,{x:345,y:812,glasses:true,la:10,ra:10,ex:"calm",look:-2});
 return room("#e5e8ec","#c4cad2")+win(95,340,90,96,"night")+clock(235,380,24,11,0)+`<rect x="310" y="330" width="130" height="122" fill="#fff" stroke="${OL}" stroke-width="2.4"/><text x="375" y="352" font-family="Hind" font-weight="700" font-size="15" text-anchor="middle" fill="#3b1f10">Riya के काम</text>`+["दवाई","राशन","बिल"].map((t,i)=>`<text x="352" y="${380+i*24}" font-family="Hind" font-weight="600" font-size="15" fill="#3b1f10">${t}</text>`+tick(328,372+i*24)).join("")+a.svg+bag(a.lh[0],a.lh[1]+40,"#c0392b","राशन")+bag(a.rh[0],a.rh[1]+40,"#2e86de","दवाई")+r.svg+hearts(4,150,250,380,450)};

S.mid=()=>{const r=RIYA({x:395,y:830,s:1.05,ra:125,rb:-45,la:20,lb:-110,ex:"happy",look:-3});
 const btn=(y,t,c,icon)=>`<rect x="78" y="${y-28}" width="170" height="56" rx="28" fill="${c}" stroke="#fff" stroke-width="3"/>${icon}<text x="178" y="${y+8}" font-family="Poppins" font-weight="700" font-size="22" text-anchor="middle" fill="#fff">${t}</text>`;
 return wheel(270,470,205,true,false)+btn(400,"Follow","#3897f0",`<path d="M108 392a8 8 0 1 1 0.1 0zM96 414q12-14 24 0" fill="#fff"/>`)+btn(480,"Save","#2a1236",`<path d="M100 466h18v28l-9-7-9 7z" fill="#ffd66b"/>`)+`<g transform="translate(232 428) rotate(-20)"><path d="M0 0v-26a6 6 0 0 1 12 0v18l14 2q8 2 6 10l-4 16H4z" fill="#fff" stroke="${OL}" stroke-width="2.4"/></g>`+spark(260,380,10)+r.svg+phone(r.rh[0]+4,r.rh[1]-30,40,70,`<path d="M${r.rh[0]-6} ${r.rh[1]-40}l10 0 0 22-5-4-5 4z" fill="#3897f0"/>`)};

S.r3a=()=>{const m=P({g:"f",top:"#e8b923",bot:"#c62828",trim:"#e8b923",hair:"#d8d4ce",bun:true,skin:SKIN[1],x:112,y:812,s:.88,la:20,lb:-140,ra:20,rb:-140,ex:"smile"}),a=AARAV(3,{x:232,y:812,ex:"smile",ra:62,rb:-30}),r=RIYA({x:330,y:812,ex:"happy",ra:30,rb:-10}),k=P({g:"f",top:"#ff8fb1",bot:"#ffd54a",trim:"#ff8fb1",skin:SKIN[1],x:425,y:812,s:.55,la:60,lb:-10,ex:"laugh"});
 return room("#ffe3cc","#f5c09a")+frameP(200,320,140,92,`${[230,262,294].map((x,i)=>`<circle cx="${x}" cy="355" r="11" fill="${SKIN[i%3]}" stroke="${OL}" stroke-width="1.4"/>`).join("")}<circle cx="322" cy="358" r="10" fill="${SKIN[2]}" stroke="${OL}" stroke-width="1.4"/>`+heart(322,332,10,"#ff4f7b"))+m.svg+r.svg+a.svg+k.svg+bubble(142,450,120,46,"अपनी ही है!",128,490,19)};
S.r3b=()=>{const a=AARAV(3,{x:240,y:812,ex:"smile",ra:72,rb:-40,la:30,lb:-60}),r=RIYA({x:316,y:812,ex:"calm",la:72,lb:-40,look:-3});
 return room("#2f2f52","#232340","#5a4a5e")+win(110,340,110,110,"storm")+win(335,340,90,110,"storm")+`<circle cx="278" cy="600" r="200" fill="url(#warm)"/>`+r.svg+a.svg+heart(278,420,22,"#ff4f7b")};

S.r2a=()=>{const a=AARAV(2,{x:190,y:812,la:22,lb:-150,ra:22,rb:-150,ex:"smug"}),r=RIYA({x:350,y:812,la:62,lb:-22,ex:"calm",look:-3});
 return room("#eef0d8","#d4d8a8")+progress(110,350,220,.3,"भरोसा लोड हो रहा है…")+clock(410,360,26,4,40)+plant(430,716,.85)+a.svg+r.svg+bouquet(r.lh[0],r.lh[1]+6)};
S.r2b=()=>{const a=AARAV(2,{x:225,y:812,ra:64,rb:-58,ex:"smile"}),r=RIYA({x:322,y:812,la:30,lb:-14,ex:"happy"});
 return room("#eef0d8","#d4d8a8")+progress(110,360,220,1,"भरोसा पूरा!")+plant(430,716,.85)+r.svg+a.svg+`<path d="M${a.rh[0]} ${a.rh[1]}q20 30 ${r.lh[0]-a.rh[0]} ${r.lh[1]-a.rh[1]}" fill="none" stroke="#d62828" stroke-width="4"/>`+padlock(405,450)+hearts(3,200,320,400,460)};

S.r1pre=()=>{let st="";for(let i=0;i<30;i++)st+=`<circle cx="${rnd()*540}" cy="${rnd()*960}" r="${rnd()*1.2+.3}" fill="#fff" opacity=".4"/>`;
 const ecg="M70 480H200L214 450L230 540L248 400L264 500L276 480H470";
 return `<rect width="540" height="960" fill="#0b0614"/>${st}<path d="${ecg}" fill="none" stroke="#ffcb52" stroke-width="10" opacity=".35" filter="url(#blur8)"/><path d="${ecg}" fill="none" stroke="#ffe08a" stroke-width="4" stroke-linejoin="round"/>`+heart(470,468,10,"#e63462")};
S.r1a=()=>{const a=AARAV(1,{x:270,y:830,s:1.12,crown:true,la:38,lb:-82,ra:38,rb:-82,ex:"smug"});
 return wheel(270,400,215)+`<circle cx="270" cy="370" r="90" fill="url(#gold)"/>`+medal("♏",270,300,62)+spark(170,250,14)+spark(380,270,12)+spark(330,520,9)+a.svg};
S.r1b=()=>{seed=12;const r=RIYA({x:205,y:812,ra:30,rb:-8,ex:"love"}),a=AARAV(1,{x:335,y:812,la:30,lb:-8,ex:"love"});
 return night()+heart(270,370,120,"#d62850",0,.9)+`<g transform="translate(115 360)"><path d="M0 4C-2-2-10-2-10 4C-10 9-3 13 0 17Z" transform="scale(3)" fill="#ff8fb1" stroke="${OL}" stroke-width=".7"/><path d="M-34-14L14 50M14-14L-34 50" stroke="#ff3d3d" stroke-width="7" stroke-linecap="round"/></g>`+infinity(415,380,1.1)+r.svg+a.svg};
S.r1c=()=>{const a=AARAV(1,{x:190,y:900,s:1.35,ra:60,rb:-6,la:30,lb:-120,ex:"squint",look:3}),r=RIYA({x:425,y:825,s:.86,la:20,lb:-150,ra:20,rb:-150,ex:"nervous",look:-3});
 return room("#3a2350","#2a1840","#2a1d3a")+scorpion(160,520,1.9)+r.svg+a.svg+finger(a.rh[0]+4,a.rh[1]-2,-58,1.2)+bubble(380,360,130,50,"धोखा? ✗",360,410,24,"#ffd3cf","#b4321c")};

S.c1=()=>{let o=wheel(270,450,215,true,false);const order=[12,11,10,9,8,7,6,5,4,3,2,1];
 order.forEach((rk,i)=>{const a=R(-90+i*30),x=270+190*Math.cos(a),y=450+190*Math.sin(a);o+=`<circle cx="${x}" cy="${y}" r="27" fill="#4b1a7a" stroke="url(#goldline)" stroke-width="5"/><text x="${x}" y="${y+9}" font-family="Noto Sans Symbols" font-weight="700" font-size="24" text-anchor="middle" fill="#ffd66b">${GL[rk]}&#xFE0E;</text><circle cx="${x+20}" cy="${y-20}" r="11" fill="#ffc83d" stroke="#7a4a0e" stroke-width="2"/><text x="${x+20}" y="${y-15.5}" font-family="Poppins" font-weight="700" font-size="11" text-anchor="middle" fill="#3b1f10">${rk}</text>`});
 return o+`<text x="270" y="510" font-family="Rozha One" font-size="160" text-anchor="middle" fill="#ffd86b" stroke="#7a4a0e" stroke-width="6" paint-order="stroke">?</text>`+spark(200,380,10)+spark(340,400,12)};
S.c2=()=>{const r=RIYA({x:190,y:812,ra:150,rb:-18,ex:"happy"}),a=AARAV(null,{top:"#f4efe6",x:350,y:812,ex:"laugh",la:20,lb:-150});
 return room("#f6d9a8","#e8b77a")+menu(100,330)+lamp(330,215,60)+table(270,690,150)+cup(240,690)+cup(304,690)+r.svg+a.svg+phone(r.rh[0]+6,r.rh[1]-40,58,96,`<text x="${r.rh[0]+6}" y="${r.rh[1]-28}" font-family="Poppins" font-weight="700" font-size="40" text-anchor="middle" fill="#7b3fa0">@</text>`)+bubble(335,370,130,46,"@Aarav",305,410,20,"#fff3c4","#7b3fa0")+hearts(6,240,440,390,480)};
S.c3=()=>{const r=RIYA({x:175,y:840,s:.78,ex:"laugh",ra:150,rb:10}),a=AARAV(null,{top:"#f4efe6",x:370,y:840,s:.78,ex:"laugh",la:20,lb:-150});
 const cm=[["neha.k","#ff8fb1","मेरा वाला #12 मिथुन"],["rahul_07","#7fb3ff","#1 वृश्चिक, saved!"],["pooja.s","#7ed957","कर्क वाले best हैं"],["amit_k","#ffcf3d","मकर = silent lover"]];
 return room("#e9e0ff","#c9b8f0")+`<rect x="88" y="290" width="364" height="318" rx="18" fill="#fff" stroke="${OL}" stroke-width="2.4"/><text x="108" y="322" font-family="Poppins" font-weight="700" font-size="16" fill="#2a1236">Comments</text><path d="M418 304h16v24l-8-6-8 6z" fill="#ffc83d" stroke="${OL}" stroke-width="1.6"/>`+cm.map(([u,c,t],i)=>{const y=362+i*62;return `<circle cx="120" cy="${y}" r="17" fill="${c}" stroke="${OL}" stroke-width="1.6"/><text x="146" y="${y-6}" font-family="Poppins" font-weight="700" font-size="12" fill="#6a557a">${u}</text><text x="146" y="${y+15}" font-family="Hind" font-weight="600" font-size="17" fill="#2a1236">${t}</text>${heart(426,y-6,6,"#ff4f7b")}`}).join("")+r.svg+a.svg};

function COVER(){const r=RIYA({x:175,y:930,s:1.05,ra:28,rb:-6,ex:"love"}),a=AARAV(null,{x:365,y:930,s:1.05,la:28,lb:-6,ex:"smug",look:-3});
 return wheel(270,470,225)+`<circle cx="270" cy="470" r="110" fill="url(#gold)"/>`+medal("?",270,470,78)+spark(150,330,16)+spark(400,360,12)+spark(420,600,10)+a.svg+r.svg+hearts(4,180,360,560,640)}
