import React from 'react';
import {AbsoluteFill, Audio, staticFile, continueRender, delayRender, Img} from 'remotion';
import * as L from './lib.jsx';
import {Me} from './me.jsx';
const {P,Pola,Phone,Hand,Draw,Paper,Stamp,Heart,Cross,Tick,Star,Moon,Lipstick,Bottle,Dumbbell,Dress,House,Medal,Trophy,Card,Envelope,Play,Coin,Sun,Steth,Cloud,Bolt,Bell,Crown,Confetti,Pig,On,Rope,Sc,useT,INK,RED}=L;
if(typeof document!=='undefined'){const h=delayRender('fonts');Promise.all([['Playfair','playfair-display-latin-900-normal',{weight:'900'}],['Playfair','playfair-display-latin-800-italic',{weight:'800',style:'italic'}],['Caveat','caveat-latin-700-normal',{weight:'700'}],['Special Elite','special-elite-latin-400-normal',{}],['Anton','anton-latin-400-normal',{}]].map(([n,f,o])=>new FontFace(n,`url(${staticFile('fonts/'+f+'.woff2')})`,o).load().then(x=>document.fonts.add(x)))).then(()=>continueRender(h))}
/* paper sets */
const str=(a,b,w=90,ang=90)=>`repeating-linear-gradient(${ang}deg,${a} 0 ${w}px,${b} ${w}px ${2*w}px)`;
const ging=(a,b,s=120)=>({backgroundColor:a,backgroundImage:`linear-gradient(90deg,${b} 50%,transparent 50%),linear-gradient(${b} 50%,transparent 50%)`,backgroundSize:`${s}px ${s}px`});
const chk=(a,b,s=150)=>({backgroundImage:`repeating-conic-gradient(${a} 0 25%,${b} 0 50%)`,backgroundSize:`${s}px ${s}px`});
const SETS={
 pink:[{background:str('#f3c9cc','#f8dedd')},{background:'#8fb0c4'}],
 green:[{background:'#b9c9a4'},{background:'#f1e6cf'}],
 mauve:[{background:'#cdb4d4'},chk('#f3e8d8','#a884b3')],
 yellow:[ging('#fbeab2','rgba(236,190,80,.42)'),{background:'#d98a7a'}],
 blue:[{background:str('#bcd3e2','#d5e4ec')},{background:'#f0dcc0'}],
 linen:[{background:'#e8d9bd'},chk('#f6ecdb','#c98f86')],
 rose:[ging('#fbe3e4','rgba(224,130,145,.36)'),{background:'#a9bb93'}],
 sage:[{background:str('#ccd8bb','#dce5cf',70)},chk('#f3ead8','#7f9a78')],
 peach:[{background:'#f4cdb0'},{background:str('#f8ead4','#eab795',60)}],
 night:[{background:'#8f9bc4'},{background:'#f0dfc9'}]};
const TORN='polygon(0 5%,5% 3%,11% 6%,18% 2%,26% 5%,33% 3%,41% 7%,49% 3%,57% 5%,66% 1%,74% 5%,82% 3%,90% 6%,96% 2%,100% 4%,100% 100%,0 100%)';
const Set=({n})=>{const [w,f]=SETS[n];return <><AbsoluteFill style={w}/><div style={{position:'absolute',left:0,top:1080,width:1080,height:840,filter:'drop-shadow(0 -7px 6px rgba(50,25,15,.25))'}}><div style={{position:'absolute',inset:0,background:'#fffaf0',clipPath:TORN}}/><div style={{position:'absolute',inset:0,top:20,...f,clipPath:TORN}}/></div><Img src={staticFile('grain.png')} style={{position:'absolute',width:1080,height:1920,mixBlendMode:'multiply',opacity:.06}}/></>};
const LOW='polygon(0 60.5%,5% 58.5%,11% 61.5%,18% 57.5%,26% 60.5%,33% 58.5%,41% 62.5%,49% 58.5%,57% 60.5%,66% 56.5%,74% 60.5%,82% 58.5%,90% 61.5%,96% 57.5%,100% 59.5%,100% 100%,0 100%)';
const Front=({n})=>{const f=SETS[n][1];return <div style={{position:'absolute',left:0,top:1080,width:1080,height:840,zIndex:62,filter:'drop-shadow(0 -6px 6px rgba(50,25,15,.28))'}}><div style={{position:'absolute',inset:0,background:'#fffaf0',clipPath:LOW}}/><div style={{position:'absolute',inset:0,top:20,...f,clipPath:LOW}}/></div>};
const Cap=({n,a,b,s,t2,s2,size=86})=>{const T=useT(),{e}=React.useContext(Sc);const line=(t,txt,st)=>{const k=L.eo((T-t)/.22);return T<t?null:<div style={{opacity:k,transform:`translateY(${(1-k)*22}px)`,whiteSpace:'nowrap',...st}}>{txt}</div>};
 return <div style={{position:'absolute',left:0,right:0,top:228,textAlign:'center',zIndex:50,lineHeight:1.12,color:INK,fontFamily:'Playfair'}}>{line(s,<>{n?<span style={{color:RED}}>{n}. </span>:null}{a}</>,{fontWeight:900,fontSize:size})}{b&&line(t2??s+.25,b,{fontWeight:800,fontStyle:'italic',color:RED,fontSize:s2||size})}</div>};
const Portrait=()=>{const T=useT();const [n,x,y,w]=T<95.53?['b7',564,449,1080]:T<97.5?['b8',610,487,1080]:['b10',545,465,1080],k=300/y,a=T<95.53?93.98:T<97.5?95.53:97.5,q=1-.05*Math.sin(L.cl((T-a)/.22)*Math.PI);return <Img src={staticFile(`me/${n}.png`)} style={{position:'absolute',left:258-x*k,top:130,width:w*k,transformOrigin:'50% 100%',transform:`scaleY(${q}) rotate(${1.5*Math.sin(2*T)}deg)`}}/>};
/* the empty frame: for her own video, not used while her cut-out stands here */
const Frame=()=>{const T=useT();const k=L.back(T/.5);return <div style={{position:'absolute',left:270,top:1000,width:540,height:540,zIndex:60,transform:`scale(${Math.max(.001,k)}) rotate(${(Math.floor(T*4)%2)*.5}deg)`,filter:'drop-shadow(0 12px 14px rgba(40,20,10,.4))'}}>
 <svg viewBox="0 0 540 540" width="540" height="540"><circle cx="270" cy="270" r="268" fill="#fbf4e6"/><circle cx="270" cy="270" r="250" fill="#d9d2c8"/><circle cx="270" cy="270" r="236" fill="none" stroke="#a79d90" strokeWidth="3" strokeDasharray="14 12"/><path d="M244 222 312 262 244 302Z" fill="#a79d90"/><text x="270" y="372" textAnchor="middle" fontFamily="Caveat" fontWeight="700" fontSize="42" fill="#80766a">aapka video yahan</text></svg></div>};
const img=(n)=><Img src={staticFile(n)} style={{width:'100%',height:'100%',objectFit:'cover',display:'block'}}/>;
const Grid=({del})=>{const T=useT();return <div style={{display:'grid',gridTemplateColumns:'repeat(3,1fr)',gap:6,padding:'54px 8px 0'}}>{[...Array(15)].map((_,i)=>{const bad=[1,3,5,6,8,10,13].indexOf(i),t=del+bad*.16;return <div key={i} style={{aspectRatio:'1',position:'relative',overflow:'hidden',background:['#b7cfd9','#e3b9b0','#e8d08d','#b9c9a4','#cbb3d2'][i%5],transform:bad>=0&&T>t?`scale(${1-L.ei((T-t)/.3)})`:undefined}}>{i%2?img(`face/f${[0,1,2,3,5,6,8][(i>>1)%7]}.jpg`):<Img src={staticFile(['p/croissant.png','cut/pinch.png','p/concrete_cat_statue.png','p/potted_plant_02.png','cut/polahand.png','p/rubber_duck_toy.png','cut/leafhand.png','p/strawberry_chocolate_cake.png'][i>>1])} style={{position:'absolute',left:'12%',top:'12%',width:'76%',height:'76%',objectFit:'contain'}}/>}</div>})}</div>};
const Icon=({c,g,s=120})=><div style={{width:s,height:s,borderRadius:s*.24,background:c,display:'flex',alignItems:'center',justifyContent:'center',fontSize:s*.6,fontFamily:'Anton',color:'#fff',lineHeight:1}}>{g}</div>;
const Prof=({f,name,c,bad,t})=>{const T=useT();return <div style={{display:'flex',alignItems:'center',gap:14,padding:'11px 10px',fontFamily:'Special Elite',fontSize:19,opacity:T>t+.5?.35:1}}><div style={{width:44,height:44,borderRadius:40,background:c,flex:'none'}}/><div style={{flex:1}}>{name}</div><div style={{background:T>t?'#ddd':'#3d7fd1',color:T>t?'#666':'#fff',borderRadius:9,padding:'8px 10px 4px',fontSize:16}}>{T>t?'Unfollow':'Following'}</div></div>};
const Check=({items,font})=><Paper h={70+items.length*48+20} lines font={font||32}>{items.map((x,i)=><div key={i}>{x}</div>)}</Paper>;

export const SC=[
{s:0,me:{p:[['b6'],['b8',2.1]],y:1000,from:'rise',idle:'nod'},m:{in:'lower',idle:'hang',pre:1.3},set:'pink',a:'27 things you must do',b:'before 2027',t2:1.63,size:82,s2:100,k:<><Rope/>
 <P x={290} y={665} w={270} t={0.05} hh={157} r={-7}><Pola f={2} label="2026"/></P>
 <P x={785} y={655} w={270} t={0.47} hh={157} r={6}><Pola f={8} label="me, soon"/></P>
 <P x={140} y={1050} w={240} t={0.94} r={-6} n="alarm_clock_01"/>
 <P x={935} y={1050} w={270} t={1.17} r={8} n="Camera_01"/>
 <P x={150} y={1390} w={230} t={1.48} idle='breeze' r={-8} n="potted_plant_02"/>
 <P x={540} y={890} w={330} t={2.1} from="pop" r={-4}><Stamp s={112}>2027</Stamp></P>
 <P x={935} y={1390} w={220} t={2.35} in='bloom' idle='rock' r={8} n="suitcase"/></>},
{s:3.15,me:{p:[['b2'],['b3',5.3],['b5',6.58]],idle:'sway'},m:{in:'flip',idle:'tilt',pre:1.5},set:'blue',n:1,a:'Clean up your',b:'camera roll',t2:4.53,k:<>
 <P x={540} y={795} w={330} t={3.2} r={-3} z={2}><Phone><Grid del={5.3}/></Phone></P>
 <P x={170} y={690} w={280} t={4.5} idle='pin' r={-9} n="Camera_01"/>
 <P x={900} y={1060} w={270} t={5.1} in='drop' idle='still' hits={[5.85,6.1,6.4,6.65,7.13]} hr={5} r={5} n="bin" z={5}/>
 {[[1,5.3],[3,5.55],[5,5.84],[2,6.1],[6,6.58]].map(([f,t],i)=><P key={i} x={640} y={620+i*40} w={150} t={t} from="pop" r={-10+i*9} z={4} noExit to={{t:t+.12,x:245+i*4,y:370-i*40,r:160,arc:130,d:.42,s:.45,hide:1}}><Pola f={f} label=""/></P>)}
 <P x={150} y={1330} w={200} t={5.62} in='slam' idle='jig' r={-8}><Cross/></P></>},
{s:7.25,me:{p:[['b6'],['b5',8.27],['b4',9.79]],from:'turn',idle:'calm'},m:{in:'zoom',idle:'turn',out:'shrink',pre:2},set:'rose',n:2,a:'Finally, get that',b:'haircut',t2:8.27,s2:110,k:<>
 <P x={260} y={790} w={320} t={7.3} r={-3} n="BarberShopChair_01"/>
 <P x={800} y={705} w={310} t={7.85} idle='pin' r={3} n="ornate_mirror_01"/>
 <P x={800} y={715} w={205} t={7.95} wait on={{x:800,y:705,w:310,n:'ornate_mirror_01',idle:'pin'}} r={3} sh={false}><div style={{height:330,borderRadius:'100px 100px 0 0',overflow:'hidden'}}>{img('face/f6.jpg')}</div></P>
 <P x={850} y={1290} w={290} t={8.27} wait in='twirl' idle='snip' r={118} c="scissors" gray z={64}/>
 <P x={150} y={1330} w={210} t={9.08} in='unroll' d={.4} idle='breeze' r={-7}><Paper h={210} font={30}>salon<br/>kal<br/>5 PM</Paper></P>
 <P x={935} y={1330} w={190} t={9.79} idle='heart' from="pop" r={8}><Heart/></P></>},
{s:10.55,me:{p:[['m2'],['m6',12.0],['m5',12.99]],from:'left',idle:'busy'},m:{in:'drop',idle:'still',pre:1.6},set:'sage',n:3,a:'Deep clean',b:'your entire room',t2:11.26,k:<>
 <P x={560} y={820} w={620} t={10.6} hits={[11.3,12.4,13.4]} hr={1.5} r={0} n="sofa_02"/>
 <P x={545} y={745} w={400} t={10.6} idle='broom' n="plastic_broom" z={3}/>
 <P x={150} y={1040} w={165} t={11.55} idle='walk' r={-6} n="all_purpose_cleaner"/>
 <P x={930} y={1060} w={270} t={11.99} in='grow' idle='breeze' r={5} n="potted_plant_02"/>
 <P x={450} y={800} w={210} t={12.69} in='circle' idle='rock' r={-9} n="pillow" z={4}/>
 <P x={715} y={560} w={260} t={12.99} in='bloom' idle='pin' r={3} n="fancy_picture_frame_01"/>
 <P x={150} y={1370} w={220} t={12.54} in='rise' idle='rock' r={-5} n="wooden_bucket_01"/></>},
{s:13.58,me:{p:[['m3'],['m6',15.0],['m5',15.73]],from:'pop',idle:'peek'},m:{in:'circle',idle:'jig',out:'fall',pre:2},set:'mauve',n:4,a:'Throw away expired',b:'makeup & skincare',t2:14.64,size:80,k:<>
 <P x={540} y={860} w={330} t={13.64} idle='still' hits={[15.4,15.65]} hr={7} hs={.09} r={0} n="bin" z={5}/>
 <P x={180} y={700} w={420} t={14.2} in='zoom' idle='float' r={-8} c="palette"/>
 <P x={860} y={690} w={250} t={14.64} idle='float' r={8} c="polish" z={3} to={{t:15.0,x:-300,y:130,r:-120,arc:150,s:.4,hide:1}}/>
 <P x={160} y={1060} w={110} t={14.75} idle='float' r={-16} z={3} to={{t:15.2,x:400,y:-240,r:200,arc:330,s:.5,hide:1}}><Lipstick/></P>
 <P x={890} y={1040} w={170} t={15.21} idle='rock' r={9}><Bottle/></P>
 <P x={105} y={1360} w={140} t={15.5} idle='rock' r={-8}><Bottle c="#a9c3a0" l="SERUM"/></P>
 <P x={820} y={640} w={390} t={15.73} in='slam' from="pop" r={-12} z={6}><Stamp s={70}>EXPIRED</Stamp></P></>},
{s:16.38,me:{p:[['g2'],['g2',17.09,1],['g2',17.56],['g2',18.12,1]],from:'fold',idle:'dance'},m:{in:'grow',idle:'beat',pre:1.25},set:'yellow',n:5,a:'Pick up a new hobby',b:'learn a new skill',t2:17.56,size:80,k:<>
 <P x={250} y={740} w={230} t={16.44} r={-14} n="Ukulele_01"/>
 <P x={740} y={660} w={460} t={17.09} r={5} c="paints"/>
 <P x={650} y={900} w={400} t={17.56} in='flip' r={-3} n="chess_set"/>
 <P x={150} y={1200} w={190} t={17.93} in='drop' r={-9} n="ball"/>
 <P x={940} y={1230} w={240} t={18.12} in='pop' r={7} n="boombox"/></>},
{s:18.62,me:{p:[['g1'],['g1',20.0,1]],x:470,idle:'walk',path:[{t:19.9,x:150,d:1.1}]},m:{in:'drop',idle:'walk',out:'shrink',pre:1.5},set:'green',n:6,a:'Create a realistic',b:'fitness routine',t2:19.63,k:<>
 <P x={300} y={760} w={440} t={18.68} idle='walk' r={-6} c="sneakers"/>
 <P x={790} y={730} w={330} t={19.1} wait in='unroll' d={.7} idle='still' r={4}><Paper h={400} lines font={34}>Mon  walk<br/>Tue  weights<br/>Wed  rest<br/>Thu  yoga<br/>Fri  walk<br/>Sat  dance</Paper></P>
 {[0,1,2,3].map(i=><P key={i} x={925} y={575+i*54+(i>1?0:0)} w={40} t={20.0+i*.13} on={{x:790,y:730,w:330,hh:200,idle:'still'}} from="pop" r={0} z={4} sh={false}><Tick/></P>)}
 <P x={330} y={960} w={380} t={19.63} in='rise' idle='lift' r={8} z={3} sway={3}><Dumbbell/></P>
 <P x={150} y={1340} w={220} t={20.04} in='twirl' idle='pin' r={-6} n="pocket_watch"/>
 <P x={935} y={1330} w={190} t={20.63} in='circle' idle='rock' r={8} n="lemon"/></>},
{s:21.26,me:{p:[['f2'],['f3',23.12],['f1',23.94]],from:'rise',d:.6,idle:'boat'},m:{in:'bloom',idle:'float',pre:1.3},set:'night',n:7,a:'Fix your messy',b:'sleep schedule',t2:22.22,k:<>
 <P x={530} y={800} w={680} t={21.32} idle='sail0' r={0} n="vintage_day_bed"/>
 <P x={850} y={560} w={190} t={21.81} wait in='rise' d={1.6} idle='float' r={6}><Moon/></P>
 <P x={230} y={610} w={260} t={22.22} in='bloom' idle='ringer' r={-8} n="alarm_clock_01" sway={9}/>
 <P x={400} y={740} w={180} t={22.53} in='bloom' r={14} n="pillow"/>
 <P x={150} y={1200} w={190} t={23.12} in='flip' r={-7}><Phone bg="#1d2338"><div style={{paddingTop:90,textAlign:'center',color:'#fff',fontFamily:'Anton',fontSize:48}}>3:42<br/>AM</div></Phone></P>
 <P x={150} y={1290} w={110} t={23.94} on={{x:150,y:1200,w:190}} from="pop" r={0} z={4}><Cross/></P>
 <Hand x={600} y={880} t={24.19} size={62} r={-5}>main bhi, isi month!</Hand></>},
{s:25.08,me:{p:[['m6'],['m4',26.33],['m5',27.3]],from:'swing',idle:'nod'},m:{in:'pop',idle:'float',pre:3},set:'peach',n:8,a:'Donate things',b:'you don’t need',t2:26.33,k:<>
 <P x={540} y={870} w={440} t={25.14} idle='still' hits={[26.0,26.37,26.75,27.12]} hr={0} hs={.1} r={0} n="cardboard_box_01" z={5}/>
 {[['rubber_duck_toy',190,650,220,25.58],['boombox',850,680,320,25.95],['pillow',400,560,240,26.33],['book_encyclopedia_set_01',680,540,200,26.7]].map(([n,x,y,w,t],i)=><P key={i} x={x} y={y} w={w} t={t} r={i%2?8:-8} n={n} z={4} to={{t:t+.42,x:540-x,y:810-y,arc:130,s:.45,d:.42,hide:1}}/>)}
 <P x={150} y={1200} w={180} t={26.92} idle='breeze' r={-8}><Dress/></P>
 <P x={540} y={900} w={150} t={27.3} on={{x:540,y:870,w:440}} from="pop" r={-4} z={7}><Heart/></P>
 <P x={930} y={1200} w={210} t={27.1} idle='float' r={8} n="gamepad"/></>},
{s:27.75,me:{p:[['b7'],['b9',28.88],['b10',29.72]],y:1010,from:'rise',idle:'calm'},m:{in:'zoom',idle:'pin',pre:.1,out:null},set:'pink',n:9,a:'Create your 2027',b:'vision board',t2:29.33,k:<>
 <P x={540} y={720} w={840} t={27.8} idle='still' r={0}><div style={{height:500,background:'#c99a66',border:'18px solid #7d5232',boxSizing:'border-box',backgroundImage:'radial-gradient(#0002 2px,transparent 3px)',backgroundSize:'22px 18px'}}/></P>
 <P x={260} y={650} w={190} t={28.17} hh={115} r={-7} z={2}><Pola src="cut/polahand.png" label="travel"/></P>
 <P x={530} y={620} w={190} t={28.43} hh={115} r={4} z={2}><Pola f={8} label="happy me"/></P>
 <P x={810} y={660} w={190} t={28.88} hh={115} r={-4} z={2}><Pola c="#f3d6cb" label="my home"><div style={{padding:16}}><House/></div></Pola></P>
 <P x={390} y={850} w={180} t={29.33} hh={110} r={6} z={2}><Pola c="#cfe0ea" label="dream job"><div style={{padding:'16px 30px'}}><Trophy/></div></Pola></P>
 <P x={680} y={860} w={180} t={29.6} hh={110} r={-6} z={2}><Pola c="#d8e4c7" label="fit"><div style={{padding:'50px 10px'}}><Dumbbell/></div></Pola></P>
 <Draw t={29.72} dur={.35} z={3} w={6} d="M260 556 530 526 810 566 680 770 390 762Z"/>
 <P x={145} y={1290} w={220} t={29.0} in='rise' idle='rock' r={-6} n="stationery_supplies"/></>},
{s:30.2,me:{p:[['f1'],['f2',31.2],['f3',32.45]],from:'right',idle:'lean',hat:{n:'fishermans_hat',t:32.84,w:330,dy:8,r:-7}},m:{in:'fold',idle:'still',out:'fold',pre:0.9},set:'rose',n:10,a:'Take yourself on',b:'a solo date',t2:31.2,k:<>
 <P x={350} y={790} w={440} t={30.26} r={-2} n="outdoor_table_chair_set_01"/>
 <P x={330} y={655} w={210} t={31.2} in='drop' idle='rock' r={3} n="tea_set_01" z={3}/>
 <P x={800} y={610} w={220} t={31.45} in='twirl' idle='spin' r={8} c="pinch" out={32.35} outk='shrink'/>
 <P x={810} y={880} w={270} t={31.02} idle='rock' r={-6} n="croissant" out={32.42}/>
 <P x={790} y={760} w={330} t={32.45} idle='rock' r={5} n="suitcase" z={3}/>
 <P x={150} y={1230} w={210} t={32.6} in='flip' idle='wind' r={-9}><Pola src="cut/polahand.png" label="small trip"/></P>
 <P x={935} y={1260} w={220} t={33.04} in='pop' idle='pump' r={8} n="vintage_binocular"/></>},
{s:33.4,me:{p:[['b1'],['m4',33.98],['g1',34.58],['f2',35.24],['b4',35.88]],y:1005,from:'pop',idle:'calm'},m:{in:'fold',idle:'pin',pre:.5},set:'linen',n:11,a:'Organize your wardrobe',b:'plan every outfit',t2:34.98,size:74,s2:88,k:<>
 <Draw t={33.45} dur={.3} c="#6b4a30" w={16} d="M90 540H990"/>
 {['#c2264a','#2f6d74','#e6b542','#8e6aa3','#d9796a'].map((c,i)=><P key={i} x={190+i*175} y={690} w={175} t={33.6+[0,.3,.52,.98,1.14][i]} rail={120+i*34} hh={144} r={0} sway={4}><Dress c={c}/></P>)}
 {['Mon','Tue','Wed','Thu','Fri'].map((d,i)=><P key={d} x={190+i*175} y={905} w={120} t={35.24+i*.16} from="pop" r={i%2?4:-4} sh={false}><div style={{fontFamily:'Caveat',fontWeight:700,fontSize:60,color:RED,textAlign:'center'}}>{d}</div></P>)}
 <P x={145} y={1220} w={230} t={34.58} idle='walk' r={-6} c="sneakers"/>
 <P x={935} y={1220} w={240} t={35.0} in='flip' idle='tilt' r={7} n="round_spectacles"/></>},
{s:36.44,me:{p:[['b6'],['b4',37.46]],y:1000,from:'fold',idle:'float'},m:{in:'grow',idle:'breeze',out:'shrink',pre:1.1},set:'yellow',n:12,a:'List 10 things you’re',b:'grateful for',t2:38.14,size:82,k:<>
 <P x={520} y={740} w={430} t={36.5} wait in='unroll' idle='still' r={-3}><Check font={34} items={['1. maa ka khana','2. mere dost','3. chai','4. good health','5. my home','6. Sunday naps','7. music','8. family','9. my work','10. me!'].slice(0,10)}/></P>
 <P x={850} y={690} w={230} t={37.15} in='pop' idle='heart' r={8}><Heart/></P>
 <P x={150} y={1090} w={230} t={37.8} in='drop' idle='rock' r={-8} n="tea_set_01"/>
 <P x={930} y={1160} w={220} t={38.14} in='grow' idle='breeze' r={6} n="potted_plant_01"/>
 <P x={165} y={620} w={170} t={37.46} in='twirl' idle='spin' r={-8}><Sun/></P></>},
{s:38.92,me:{p:[['b7'],['b8',40.3]],y:1020,from:'rise',idle:'nod',hat:{t:40.3,w:190,dy:-34,r:-5,el:<Crown/>}},m:{in:'circle',idle:'tilt',pre:0.05},set:'blue',n:13,a:'Write down all your',b:'achievements',t2:39.97,k:<>
 <P x={540} y={740} w={360} t={39.0} idle='turn2' r={0}><Trophy/></P>
 <P x={230} y={690} w={210} t={39.3} idle='pin' r={-8}><Medal/></P>
 <P x={850} y={690} w={210} t={39.6} idle='pin' r={8}><Medal l="★"/></P>
 <P x={150} y={1190} w={210} t={38.92} idle='rock' r={-7} n="stationery_supplies"/>
 <P x={250} y={1065} w={80} t={40.98} in='twirl' idle='spin' from="pop" r={-10}><Star/></P>
 <P x={780} y={930} w={70} t={41.34} in='twirl' idle='spin' from="pop" r={9}><Star/></P>
 <P x={900} y={1090} w={50} t={41.6} in='twirl' idle='spin' from="pop" r={0}><Star/></P>
 <Hand x={60} y={925} t={41.0} size={56} r={-3}>chhoti jeet bhi!</Hand></>},
{s:41.96,me:{p:[['m3'],['m6',43.37],['m2',44.7]],y:1010,from:'left',idle:'peek'},m:{in:'bloom',idle:'lr',pre:2},set:'mauve',n:14,a:'Unfollow accounts with',b:'negative vibes',t2:44.7,size:76,s2:92,k:<>
 <P x={540} y={810} w={345} t={42.02} idle='still' hits={[42.47,42.75,43.09,43.37,43.86,44.16]} hx={26} hr={2} hs={0} r={-2}><Phone><div style={{paddingTop:62}}>{[['drama.daily','#8d5a63',42.47],['hate.club','#4b5063',42.75],['fake.life','#9b8a5b',43.09],['compare.me','#6c7f6a',43.37],['gossip.247','#85618f',43.86],['nazar.lagi','#7a6a5a',44.16]].map(([n,c,t])=><Prof key={n} name={n} c={c} t={t}/>)}</div></Phone></P>
 <P x={190} y={640} w={290} t={44.4} r={-4}><Cloud/></P>
 <P x={200} y={790} w={90} t={44.7} on={{x:190,y:640,w:290,idle:'lr'}} from="pop" r={4}><Bolt/></P>
 <P x={890} y={680} w={250} t={45.0} in='slam' idle='still' from="pop" r={10}><Cross/></P>
 <P x={940} y={1190} w={220} t={43.86} in='rise' idle='scurry' r={6} n="street_rat"/>
 <P x={150} y={1240} w={210} t={43.37} in='drop' idle='jig' r={-6} n="bin"/></>},
{s:45.56,me:{p:[['b2'],['b10',47.05]],y:1000,from:'turn',idle:'sway'},m:{in:'circle',idle:'rock',out:'shrink',pre:1.8},set:'sage',n:15,a:'Create your 2027',b:'bucket list',t2:47.05,s2:104,k:<>
 <P x={320} y={810} w={320} t={45.62} idle='rock' hits={[46.3,46.7,47.0]} hs={.07} r={-3} n="wooden_bucket_01" z={5}/>
 {[['ship_pinnace',46.01],['suitcase',46.4],['Ukulele_01',46.7]].map(([n,t],i)=><P key={n} x={250+i*75} y={665} w={[180,130,70][i]} t={t} wait on={{x:320,y:810,w:320,n:'wooden_bucket_01',idle:'rock'}} r={-14+i*13} n={n} z={3}/>)}
 <P x={780} y={760} w={350} t={46.27} wait in='unroll' d={.8} idle='breeze' hh={195} r={4}><Paper h={390} lines font={33}>see the sea<br/>learn to swim<br/>solo trip<br/>meet the sunrise<br/>dance class</Paper></P>
 {[0,1,2].map(i=><P key={i} x={930} y={600+i*48} w={40} t={47.05+i*.17} on={{x:780,y:760,w:350,hh:195,idle:'breeze'}} from="pop" z={6} sh={false}><Tick/></P>)}
 <P x={150} y={1240} w={210} t={47.2} idle='pin' r={-7} c="polacam"/>
 <P x={935} y={1240} w={220} t={46.9} idle='float' r={6} n="vintage_binocular"/></>},
{s:47.88,me:{p:[['b3'],['b3',48.75,1],['b4',50.03]],from:'swing',idle:'busy'},m:{in:'flip',idle:'tilt',pre:1.4},set:'peach',n:16,a:'Cancel subscriptions',b:'you don’t even use',t2:49.21,size:82,k:<>
 <P x={300} y={620} w={380} t={47.94} fall={49.75} r={-8}><Card/></P>
 <P x={770} y={650} w={380} t={48.34} wait fall={50.0} r={6}><Card c="#e59c8d" a="GYM APP" b="₹999 / month"/></P>
 <P x={520} y={840} w={380} t={48.75} wait fall={50.22} r={-3} z={2}><Card c="#94bcb4" a="MUSIC PRO" b="₹119 / month"/></P>
 <P x={300} y={630} w={170} t={49.41} on={{x:300,y:620,w:380,idle:'tilt',fall:49.75}} noExit from="pop" z={5}><Cross/></P>
 <P x={770} y={650} w={170} t={49.74} on={{x:770,y:650,w:380,idle:'tilt',fall:50.0}} from="pop" z={5}><Cross/></P>
 <P x={520} y={840} w={170} t={50.03} on={{x:520,y:840,w:380,idle:'tilt',fall:50.22}} from="pop" z={5}><Cross/></P>
 <P x={930} y={1070} w={260} t={49.0} in='zoom' idle='snip' r={-30} c="scissors" gray flip sway={8}/>
 <P x={150} y={1190} w={220} t={49.21} in='pop' idle='beat' r={-6}><Pig/></P></>},
{s:50.36,me:{p:[['b7'],['b9',51.6],['b10',52.82]],y:1010,from:'pop',idle:'nod'},m:{in:'zoom',idle:'pan',pre:1.0},set:'pink',n:17,a:'Finally, start that',b:'YouTube channel',t2:51.6,k:<>
 <P x={540} y={740} w={560} t={50.42} r={-1} n="Television_01"/>
 <P x={485} y={748} w={330} t={51.6} on={{x:540,y:740,w:560,idle:'pan'}} from="pop" z={3} sh={false}><div style={{height:225,borderRadius:26,overflow:'hidden',background:'#cfd8cf'}}><Img src={staticFile('cut/f8.png')} style={{height:220,display:'block',margin:'8px auto 0'}}/></div></P>
 <P x={375} y={835} w={90} t={51.96} on={{x:540,y:740,w:560,idle:'pan'}} from="pop" z={4}><Play/></P>
 <P x={170} y={1000} w={270} t={51.14} r={-5} n="vintage_video_camera" z={4}/>
 <P x={920} y={990} w={250} t={52.34} r={9} n="Megaphone_01" z={4}/>
 <P x={870} y={600} w={270} t={52.82} in='flip' r={6} z={5}><div style={{background:'#d8232a',color:'#fff',fontFamily:'Anton',fontSize:44,textAlign:'center',borderRadius:14,padding:'8px 0'}}>SUBSCRIBE</div></P>
 <P x={930} y={1370} w={180} t={53.17} in='grow' idle='pump' r={5} c="thumbs"/></>},
{s:53.48,me:{p:[['g3'],['g3',54.8,1],['g2',55.32]],y:1010,from:'rise',idle:'peek'},m:{in:'bloom',idle:'still',out:'fall',pre:.9},set:'linen',n:18,a:'Delete unnecessary',b:'apps',t2:54.56,s2:94,k:<>
 <P x={540} y={790} w={340} t={53.54} in='bloom' r={2}><Phone bg="#c9d9e6"/></P>
 {[['#e4573d','♫'],['#3d7fd1','f'],['#4c9a62','$'],['#8e5fb0','★'],['#e6a532','%'],['#d2487e','♥'],['#38a3a5','@'],['#444a5c','?'],['#b3172f','!']].map(([c,g],i)=>{const x=440+(i%3)*100,y=580+Math.floor(i/3)*125,go=[0,2,3,5,7,8].indexOf(i);return <P key={i} x={x} y={y} w={80} t={53.65+i*.03} idle={go>=0?'jig':'still'} from="pop" r={0} z={3} sway={go>=0?14:0} sh={false} to={go>=0?{t:54.56+go*.13,x:(x<540?-1:1)*(300+go*20),y:460,r:220,arc:260,d:.55,hide:1}:undefined}><Icon s={80} c={c} g={g}/></P>})}
 <P x={150} y={1050} w={240} t={53.93} hits={[55.0,55.3]} hr={6} r={-5} n="bin"/>
 <P x={930} y={1050} w={240} t={54.2} hits={[55.15,55.4]} hr={5} r={5} n="trashbag"/>
 <P x={880} y={600} w={190} t={55.32} from="pop" r={6}><Tick/></P></>},
{s:55.72,me:{p:[['m6'],['m2',56.2],['m5',57.0]],from:'fold',idle:'calm'},m:{in:'fold',idle:'pin',pre:1.3},set:'green',n:19,a:'Get a complete',b:'health checkup',t2:56.55,k:<>
 <P x={320} y={730} w={330} t={55.78} in='twirl' idle='pin' r={-6}><Steth/></P>
 <P x={740} y={740} w={340} t={56.03} idle='breeze' r={4} n="clipboard"/>
 <P x={740} y={775} w={270} t={56.2} wait in='unroll' d={.4} on={{x:740,y:740,w:340,n:'clipboard',idle:'breeze'}} r={4} z={3} sh={false}><Paper h={330} lines font={32}>blood test<br/>eyes<br/>teeth<br/>vitamin D<br/>BP</Paper></P>
 {[0,1,2,3,4].map(i=><P key={i} x={835} y={660+i*48} w={36} t={56.55+i*.15} on={{x:740,y:740,w:340,n:'clipboard',idle:'breeze'}} from="pop" z={5} sh={false}><Tick/></P>)}
 <P x={150} y={1200} w={240} t={56.55} in='drop' idle='jig' r={-5} n="medical_box"/>
 <P x={930} y={1180} w={170} t={56.94} in='slam' idle='still' r={5} n="vintage_microscope"/></>},
{s:57.6,me:{p:[['b6'],['b9',58.4],['b10',59.3]],y:1010,from:'turn',idle:'nod'},m:{in:'slam',idle:'still',pre:0.8},set:'yellow',n:20,a:'Decide your',b:'non-negotiables',t2:58.27,k:<>
 <P x={540} y={790} w={400} t={57.71} r={0} n="standing_chalkboard_01"/>
 {['8 hrs sleep','me time','no toxic log','my peace'].map((x,i)=><Hand key={i} x={445} y={620+i*62} t={58.4+i*.3} size={48} r={-2} c="#f7f0e0">{x}</Hand>)}
 <P x={180} y={700} w={270} t={58.27} r={-5} n="lion_head"/>
 <P x={905} y={700} w={250} t={58.9} idle='pump' r={6} c="thumbs"/>
 <P x={930} y={1160} w={220} t={59.55} r={5} n="book_encyclopedia_set_01"/>
 <P x={150} y={1180} w={200} t={59.31} idle='pin' r={-6} n="pocket_watch"/></>},
{s:60.3,me:{p:[['m4'],['m6',61.92],['m5',63.79]],from:'turn',idle:'sway'},m:{in:'grow',idle:'still',out:'shrink',pre:5},set:'blue',n:21,a:'Set one',b:'financial goal',t2:60.76,k:<>
 <P x={540} y={810} w={440} t={60.36} hits={[61.31,61.65,61.92,62.19,63.01,63.52]} hr={2} hs={.12} r={0} z={3}><Pig/></P>
 {[60.76,61.1,61.37,61.64,62.46,62.97].map((t,i)=><P key={i} x={515+i*10} y={530} w={90} t={t} from="pop" r={i*30} z={2} noExit to={{t:t+.3,y:170,d:.25,ease:'in',hide:1}}><Coin/></P>)}
 <P x={190} y={690} w={300} t={63.79} wait idle='heart0' r={-4}><House/></P>
 <P x={890} y={680} w={290} t={64.18} wait idle='still' r={4}><svg viewBox="0 0 220 180" style={{width:'100%'}}><path d="M10 10V170H214" fill="none" stroke={INK} strokeWidth="7"/>{[50,80,66,118].map((v,i)=><rect key={i} x={28+i*46} y={168-v} width="32" height={v} fill={['#d9796a','#e6b542','#8e6aa3','#4c9a62'][i]}/>)}<path d="M30 104 76 76 120 88 196 22M172 20 198 20 194 46" fill="none" stroke="#b3172f" strokeWidth="8"/></svg></P>
 <P x={150} y={1130} w={250} t={62.86} in='rise' idle='rock' r={-6} n="treasure_chest"/>
 <P x={930} y={1130} w={240} t={64.87} in='drop' idle='walk' r={6} n="suitcase"/></>},
{s:65.46,me:{p:[['b2'],['b5',66.49],['b8',67.31]],y:1000,from:'right',idle:'busy'},m:{in:'zoom',idle:'lr',pre:.8},set:'mauve',n:22,a:'Want to create content?',b:'Take it seriously',t2:67.31,size:78,k:<>
 <P x={270} y={740} w={330} t={65.52} r={-5} n="vintage_video_camera"/>
 <P x={730} y={790} w={460} t={66.17} r={2} n="classic_laptop"/>
 <P x={900} y={620} w={190} t={66.49} in='grow' idle='breeze' r={10} n="desk_lamp_arm_01"/>
 <P x={145} y={1140} w={230} t={67.31} in='circle' idle='pump' r={-6} n="Megaphone_01"/>
 <P x={930} y={1160} w={250} t={67.62} in='unroll' d={.5} idle='breeze' hh={115} r={6}><Paper h={230} lines font={29}>1. script<br/>2. shoot<br/>3. edit</Paper></P>
 <P x={500} y={590} w={170} t={67.68} idle='heart' from="pop" r={-10}><Play/></P></>},
{s:68.4,me:{p:[['f1'],['f3',69.68],['f2',70.76]],from:'pop',idle:'calm'},m:{in:'bloom',idle:'float',pre:.4},set:'peach',n:23,a:'Turn off notifications',b:'protect your peace',t2:70.76,size:80,k:<>
 <P x={300} y={770} w={295} t={68.46} idle='buzz' r={-5}><Phone bg="#b6c7a3"><div style={{padding:'70px 12px'}}>{[0,1,2,3,4].map(i=><div key={i} style={{background:'#fff',borderRadius:14,height:58,marginBottom:12,display:'flex',alignItems:'center',gap:10,padding:'0 12px'}}><div style={{width:38,height:38,borderRadius:10,background:['#e4573d','#3d7fd1','#4c9a62','#8e5fb0','#e6a532'][i]}}/><div style={{flex:1}}><div style={{height:9,background:'#bbb',borderRadius:4,width:'80%'}}/><div style={{height:9,background:'#ddd',borderRadius:4,marginTop:8,width:'55%'}}/></div></div>)}</div></Phone></P>
 <P x={740} y={690} w={280} t={68.73} idle='bell' r={6} sway={14}><Bell/></P>
 <P x={740} y={690} w={290} t={69.68} in='slam'  from="pop" z={4}><Cross/></P>
 <P x={300} y={740} w={210} t={70.3} in='slam' on={{x:300,y:770,w:295,idle:'buzz'}} from="pop" z={4}><Cross/></P>
 <P x={920} y={1080} w={250} t={70.76} in='grow' idle='breeze' r={5} n="potted_plant_02"/>
 <P x={150} y={1160} w={200} t={71.19} r={-5} n="tea_set_01"/>
 <P x={650} y={930} w={230} t={71.45} idle='flap' r={-10} c="butterfly" sway={9}/></>},
{s:71.9,me:{p:[['m6'],['m4',73.07]],y:1000,from:'left',idle:'float'},m:{in:'wind0',idle:'wind',out:'wind',pre:1.4},set:'rose',n:24,a:'Write a letter to',b:'your future self',t2:72.86,k:<>
 <P x={540} y={680} w={420} t={71.96} wait in='unroll' d={.8} idle='float2' r={-3} z={2}><Paper h={330} lines font={34}>Dear future me,<br/>I hope you are<br/>happy. You did it!<br/>love, me</Paper></P>
 <P x={540} y={850} w={480} t={72.35} wait in='flip' idle='float2' r={2} z={3}><Envelope/></P>
 <P x={185} y={700} w={230} t={72.7} in='twirl' r={-9}><Pola f={3} label="2026"/></P>
 <P x={895} y={700} w={230} t={73.07} in='twirl' r={8}><Pola f={8} label="future me"/></P>
 <P x={150} y={1190} w={210} t={73.2} in='bloom' idle='rock' r={-6} n="stationery_supplies"/>
 <P x={935} y={1200} w={190} t={73.44} idle='heart' from="pop" r={6}><Heart/></P></>},
{s:73.84,me:{p:[['f3'],['f1',74.62],['f2',75.23]],from:'rise',d:.7,idle:'sway'},m:{in:'bloom',idle:'swirl',pre:1.3},set:'yellow',n:25,a:'Build a morning routine',b:'you can stick to',t2:75.23,size:78,k:<>
 <P x={540} y={720} w={430} t={73.9} wait in='rise' d={.9} idle='spin' r={0} sway={6}><Sun/></P>
 <P x={210} y={760} w={290} t={74.29} r={-6} n="alarm_clock_01"/>
 <P x={840} y={630} w={270} t={74.62} r={7} n="tea_set_01"/>
 <P x={840} y={860} w={280} t={75.01} r={-5} n="croissant"/>
 <P x={150} y={1170} w={210} t={75.39} in='circle' idle='walk' r={-6} c="sneakers"/>
 <P x={930} y={1190} w={240} t={75.55} in='drop' idle='pour' r={5} n="watering_can_metal_01"/>
 <P x={540} y={730} w={190} t={75.99} in='slam'  from="pop" z={5} r={-4}><Tick/></P></>},
{s:76.54,me:{p:[['m2'],['m3',78.0],['m5',79.0]],x:300,idle:'lean',path:[{t:78.26,x:470,arc:130,tilt:10,d:.8}]},m:{in:'fold',idle:'rock',pre:3},set:'green',n:26,a:'Step out of your',b:'comfort zone',t2:77.5,k:<>
 <P x={260} y={710} w={320} t={76.6} r={-2} n="ArmChair_01"/>
 <P x={815} y={690} w={290} t={77.5} idle='still' turnTo={{t:78.26,deg:58}} r={0} n="large_castle_door"/>
 <P x={280} y={860} w={210} t={77.06} idle='walk' r={-6} c="sneakers" z={4} to={{t:78.26,x:270,y:-20,arc:70,r:8,d:.7}}/>
 <P x={145} y={1190} w={220} t={78.96} in='circle' r={-6} n="suitcase"/>
 <P x={935} y={1190} w={210} t={79.46} in='grow' idle='breeze' r={6} n="ceramic_vase_01"/>
 <P x={540} y={590} w={200} t={80.08} in='bloom' idle='flap' r={9} c="butterfly" sway={10}/>
 <Hand x={60} y={985} t={80.56} size={62} r={-4}>darr ke aage jeet hai</Hand></>},
{s:81.24,me:{p:[['b6'],['b4',82.57]],y:1000,from:'fold',idle:'float'},m:{in:'rise',idle:'balloon',out:'shrink',pre:2.2},set:'pink',n:27,a:'Most important',b:'forgive yourself',t2:82.57,k:<>
 <P x={540} y={740} w={520} t={81.3} in='pop' idle='heart' r={0} sway={2}><Heart/></P>
 <P x={540} y={750} w={280} t={82.57} on={{x:540,y:740,w:520,idle:'heart'}} from="pop" r={-4} z={4}><Pola f={2} label="it's okay"/></P>
 <P x={165} y={735} w={205} t={82.0} r={-6} n="potted_plant_01"/>
 <P x={920} y={690} w={230} t={82.3} in='bloom' idle='flap' r={8} c="butterfly" sway={9}/>
 <P x={150} y={1190} w={200} t={83.08} r={-7} c="leafhand"/>
 <P x={935} y={1190} w={210} t={83.3} r={6} n="potted_plant_02"/></>},
{s:83.9,me:{p:[['b3'],['b5',85.9],['b7',87.2]],y:1020,from:'swing',idle:'boat'},m:{in:'drop',idle:'crooked',pre:3.2},set:'linen',a:'Saal perfect ho,',b:'zaroori nahi',t2:87.2,s2:100,k:<>
 <P x={540} y={740} w={420} t={83.98} in='flip' idle='tilt2' hh={270} r={-3}><div style={{background:'#fbf6ea',padding:18}}><div style={{background:'#b3172f',color:'#fff',fontFamily:'Anton',fontSize:58,textAlign:'center'}}>2026</div><div style={{display:'grid',gridTemplateColumns:'repeat(5,1fr)',gap:8,marginTop:12}}>{[...Array(20)].map((_,i)=><div key={i} style={{aspectRatio:'1',background:'#eadfca',fontFamily:'Special Elite',fontSize:30,textAlign:'center',paddingTop:14,boxSizing:'border-box'}}>{i+1}</div>)}</div></div></P>
 <P x={440} y={760} w={110} t={84.8} on={{x:540,y:740,w:420,idle:'tilt2'}} from="pop" z={4}><Cross/></P>
 <P x={620} y={690} w={110} t={85.42} on={{x:540,y:740,w:420,idle:'tilt2'}} from="pop" z={4}><Tick/></P>
 <P x={560} y={840} w={110} t={85.9} on={{x:540,y:740,w:420,idle:'tilt2'}} from="pop" z={4}><Cross/></P>
 <P x={175} y={690} w={250} t={84.32} idle='rock' r={-6} n="marble_bust_01"/>
 <P x={910} y={690} w={250} t={85.9} in='bloom' wait idle='crooked' r={14} n="standing_picture_frame_01"/>
 <P x={150} y={1190} w={210} t={86.9} in='circle' idle='rock' r={-12} n="tea_set_01"/>
 <P x={930} y={1190} w={200} t={87.56} idle='heart' from="pop" r={6}><Heart/></P></>},
{s:88.24,me:{p:[['g2'],['g2',90.3,1],['g3',91.63],['g2',92.52]],idle:'boat',from:'rise'},m:{in:'rise',idle:'float',pre:1.9},set:'blue',a:'Karo jo tum karna chahte ho',b:'start fresh',t2:92.52,size:70,s2:112,k:<>
 <P x={250} y={640} w={270} t={88.3} r={-8} n="suitcase" out={92.2}/>
 <P x={540} y={680} w={330} t={89.1} idle='sail' r={3} n="ship_pinnace" out={92.25}/>
 <P x={850} y={630} w={330} t={89.74} wait in='bloom' idle='float' r={8} c="paints" out={92.3}/>
 <P x={230} y={890} w={270} t={90.3} in='twirl' idle='float' r={-6} n="Camera_01" out={92.3}/>
 <P x={850} y={880} w={140} t={90.62} in='zoom' idle='float' r={12} n="Ukulele_01" out={92.35}/>
 <P x={150} y={1200} w={200} t={91.08} in='flip' r={-6} c="polacam"/>
 <P x={935} y={1200} w={220} t={91.63} in='pop' r={6} n="strawberry_chocolate_cake"/>
 <P x={540} y={760} w={450} t={92.52} in='flip' idle='still' r={-2} z={3}><div style={{background:'#fbf6ea',padding:18}}><div style={{background:'#2f6d74',color:'#fff',fontFamily:'Anton',fontSize:58,textAlign:'center'}}>JANUARY</div><div style={{fontFamily:'Playfair',fontWeight:900,fontSize:230,textAlign:'center',lineHeight:1.15,color:INK}}>1</div></div></P>
 <P x={860} y={650} w={180} t={93.11} idle='spin2' from="pop" r={8} z={4}><Star/></P>
 <P x={230} y={680} w={150} t={93.4} idle='spin2' from="pop" r={-8} z={4}><Star/></P></>},
{s:93.92,m:{in:'lower',idle:'hang',pre:1.6},set:'rose',a:'New year, new mindset',b:'better you in 2027',t2:95.53,size:78,s2:90,k:<><Rope/>
 <P x={540} y={960} w={600} t={93.98} hh={430} r={0} z={2}><div style={{height:860,padding:42,boxSizing:'border-box',background:'linear-gradient(135deg,#f3d488,#b98227 30%,#f6e1a0 50%,#a87420 75%,#eec867)'}}><div style={{height:'100%',overflow:'hidden',position:'relative',background:str('#bcd3e2','#d5e4ec',60)}}><Portrait/></div></div></P>
 <P x={548} y={702} w={215} t={96.37} in='drop' on={{x:540,y:960,w:600,hh:430,idle:'hang'}} from="pop" r={-5} z={4}><Crown/></P>
 <P x={175} y={700} w={260} t={94.9} in='grow' idle='breeze' r={-7} n="potted_plant_02"/>
 <P x={900} y={650} w={230} t={95.34} in='bloom' idle='flap' r={8} c="butterfly" sway={9}/>
 <P x={150} y={1130} w={210} t={96.37} in='circle' idle='pump' r={-6} n="Camera_01"/>
 <P x={935} y={1130} w={200} t={96.82} in='drop' idle='rock' r={6} n="ceramic_vase_01"/>
 <P x={150} y={1420} w={160} t={98.94} idle='heart' from="pop" r={-6}><Heart/></P>
 <P x={930} y={1420} w={170} t={99.2} idle='spin2' from="pop" r={6}><Star/></P>
 <div style={{position:'absolute',inset:0,zIndex:0}}><Confetti t={97.5}/></div></>},
];
export const Reel=()=>{const T=useT();let i=SC.length-1;while(i>0&&T<SC[i].s-1e-6)i--;const c=SC[i],e=SC[i+1]?.s??999;
 return <AbsoluteFill style={{overflow:'hidden',background:'#eee'}}><Set n={c.set}/><Sc.Provider key={i} value={{e,s:c.s,m:c.m}}>{c.k}<Cap {...{...c,set:undefined}}/>{c.me&&<><Me key={'me'+i} {...c.me} s0={c.s}/><Front n={c.set}/></>}</Sc.Provider><Audio src={staticFile('mix.m4a')}/></AbsoluteFill>};
