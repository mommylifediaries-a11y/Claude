# Pinterest-style stickers + SFX on top of the untouched Carmesi reel (test: first 12 s).
import numpy as np, math, os, sys, subprocess, wave
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE)
W,H,FPS=1080,1920,25
T_END=float(sys.argv[1]) if len(sys.argv)>1 else 12.0
OUT=os.path.join(ROOT,'out'); FR=os.path.join(OUT,'ov'); os.makedirs(FR,exist_ok=True)
PINK=(244,168,186); BLUSH=(250,210,218); MINT=(164,216,192); CREAM=(255,250,242); BROWN=(110,62,52)
SS=3
def canvas(w,h): return Image.new('RGBA',(w*SS,h*SS),(0,0,0,0))
def finish(im,border=6,shadow=True):
    """white sticker border + soft shadow, then downsample"""
    a=im.split()[3]
    if border:
        b=a.filter(ImageFilter.MaxFilter(border*SS*2+1))
        base=Image.new('RGBA',im.size,CREAM+(0,)); base.putalpha(b)
        base.alpha_composite(im); im=base
    pad=30*SS; big=Image.new('RGBA',(im.width+2*pad,im.height+2*pad),(0,0,0,0))
    if shadow:
        sh=Image.new('RGBA',big.size,(0,0,0,0)); m=Image.new('L',big.size,0); m.paste(im.split()[3],(pad,pad+5*SS))
        sh.putalpha(m.filter(ImageFilter.GaussianBlur(7*SS)).point(lambda v:int(v*.35))); big.alpha_composite(sh)
    big.alpha_composite(im,(pad,pad))
    return big.resize((big.width//SS,big.height//SS),Image.LANCZOS)
def sparkle(size,col=CREAM,border=0):
    s=size; im=canvas(s,s); d=ImageDraw.Draw(im); c=s*SS/2; r=c*.95; k=.16
    pts=[]
    for i in range(64):
        a=i/64*2*math.pi; x=math.cos(a); y=math.sin(a)
        rr=r*(abs(x)**(2/3)+abs(y)**(2/3))**-1.5 if False else None
        # astroid shape: x=cos^3, y=sin^3
        pts.append((c+r*math.cos(a)**3*(1-k)+r*k*math.cos(a)*0, c+r*math.sin(a)**3))
    d.polygon(pts,fill=col+(255,))
    return finish(im,border,shadow=True)
def heart(size,col=PINK,outline=False):
    s=size; im=canvas(s,s); d=ImageDraw.Draw(im); pts=[]
    for i in range(200):
        t=i/200*2*math.pi; x=16*math.sin(t)**3; y=13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t)
        pts.append((s*SS/2+x*s*SS/36, s*SS/2.2-y*s*SS/36))
    if outline: d.line(pts+[pts[0]],fill=col+(255,),width=int(s*SS*.07),joint='curve')
    else: d.polygon(pts,fill=col+(255,))
    return finish(im,0 if outline else 7)
def bow(size,col=PINK):
    s=size; im=canvas(s,int(s*.8)); d=ImageDraw.Draw(im); u=s*SS
    cx,cy=u/2,u*.32
    for sgn in (-1,1):
        d.ellipse((cx+sgn*u*.05-(u*.42 if sgn<0 else 0), cy-u*.2, cx+sgn*u*.05+(u*.42 if sgn>0 else 0), cy+u*.2),fill=col+(255,))
        d.polygon([(cx,cy),(cx+sgn*u*.28,cy+u*.42),(cx+sgn*u*.13,cy+u*.46),(cx+sgn*u*.02,cy+u*.1)],fill=col+(255,))
    d.ellipse((cx-u*.08,cy-u*.09,cx+u*.08,cy+u*.09),fill=tuple(max(0,v-25) for v in col)+(255,))
    for sgn in (-1,1):  # loop shading
        d.arc((cx+sgn*u*.12-u*.12,cy-u*.1,cx+sgn*u*.12+u*.12,cy+u*.1),0,360,fill=tuple(max(0,v-18) for v in col)+(255,),width=int(u*.015))
    return finish(im,7)
def scribble_text(txt,size,col=CREAM,rot=0):
    f=ImageFont.truetype(os.path.join(HERE,'fonts','Caveat.ttf'),size*SS)
    try: f.set_variation_by_axes([700])
    except Exception: pass
    tmp=ImageDraw.Draw(Image.new('RGBA',(1,1))); bb=tmp.textbbox((0,0),txt,font=f)
    im=Image.new('RGBA',(bb[2]-bb[0]+20*SS,bb[3]-bb[1]+20*SS),(0,0,0,0)); ImageDraw.Draw(im).text((10*SS-bb[0],10*SS-bb[1]),txt,font=f,fill=col+(255,))
    return finish(im,0).rotate(rot,expand=True,resample=Image.BICUBIC)
def pill(txt,size,fg=BROWN,bg=BLUSH,rot=0):
    f=ImageFont.truetype(os.path.join(HERE,'fonts','Caveat.ttf'),size*SS)
    try: f.set_variation_by_axes([700])
    except Exception: pass
    tmp=ImageDraw.Draw(Image.new('RGBA',(1,1))); bb=tmp.textbbox((0,0),txt,font=f)
    w,h=bb[2]-bb[0]+50*SS,bb[3]-bb[1]+34*SS; im=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle((0,0,w,h),radius=h//2,fill=bg+(255,)); d.text((25*SS-bb[0],17*SS-bb[1]),txt,font=f,fill=fg+(255,))
    return finish(im,6).rotate(rot,expand=True,resample=Image.BICUBIC)
def arrow_pts(p0,p1,bend):
    (x0,y0),(x1,y1)=p0,p1; mx,my=(x0+x1)/2,(y0+y1)/2; nx,ny=-(y1-y0),(x1-x0)
    cx,cy=mx+nx*bend,my+ny*bend
    return [((1-t)**2*x0+2*(1-t)*t*cx+t*t*x1,(1-t)**2*y0+2*(1-t)*t*cy+t*t*y1) for t in np.linspace(0,1,60)]

# ---------- timeline (seconds, positions in 1080x1920) ----------
E=[]
def add(sprite,t0,t1,x,y,anim='pop',rot=0,wig=0): E.append(dict(s=sprite,t0=t0,t1=t1,x=x,y=y,anim=anim,rot=rot,wig=wig))
q=scribble_text('?',150,CREAM,-12); q2=scribble_text('?',110,PINK,14)
add(q,0.08,0.74,820,560,wig=4); add(q2,0.22,0.74,930,420,wig=5)
add(sparkle(90),0.95,1.86,940,1230,'twinkle'); add(sparkle(60),1.1,1.86,215,1640,'twinkle'); add(sparkle(40,MINT),1.2,1.86,990,1370,'twinkle')
add(sparkle(80),2.0,3.48,830,1050,'twinkle'); add(sparkle(50),2.15,3.48,350,1300,'twinkle'); add(heart(56,PINK,True),2.3,3.48,300,1020,'pop',-10)
add(bow(130),3.62,4.58,120,290,'pop',-8,3); add(heart(70),3.78,4.58,930,300,'pop',12,4); add(sparkle(44),3.9,4.58,980,420,'twinkle')
add(sparkle(70),4.66,7.2,500,1185,'twinkle'); add(heart(50),4.8,7.2,70,1190,'pop',-14,3); add(pill('POV: at-home glow',40,rot=4),5.0,7.2,800,1080,'pop',0,2)
add(pill('my fave ♡'.replace('♡',''),44,rot=-5),9.25,10.24,820,880,'pop',0,2); E.append(dict(arrow=((800,960),(640,1180),-.35),t0=9.4,t1=10.24))
add(heart(46),9.6,10.24,250,1020,'float'); add(heart(34,BLUSH),9.75,10.24,320,1100,'float'); add(heart(40),9.9,10.24,200,1150,'float')
for i,(x,y,s) in enumerate([(240,640,90),(850,600,70),(900,1350,95),(190,1380,60),(560,470,50),(960,960,45),(120,980,40)]):
    add(sparkle(s, MINT if i%3==2 else CREAM),10.42+i*0.04,11.9,x,y,'twinkle')
add(pill('new in my routine',42,rot=-4),10.9,11.9,300,1560,'pop',0,2)

def ease_back(p):
    c1=1.9; c3=c1+1; return 1+c3*(p-1)**3+c1*(p-1)**2
def frame(t):
    cv=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(cv)
    for e in E:
        if not(e['t0']<=t<e['t1']): continue
        age=t-e['t0']; left=e['t1']-t; fade=min(1,left/0.12)
        if 'arrow' in e:
            p0,p1,b=e['arrow']; pts=arrow_pts(p0,p1,b); n=max(2,int(len(pts)*min(1,age/0.35)))
            d.line(pts[:n],fill=CREAM+(int(255*fade),),width=7,joint='curve')
            if n==len(pts):
                (xa,ya),(xb,yb)=pts[-6],pts[-1]; a=math.atan2(yb-ya,xb-xa)
                for da in (2.6,-2.6): d.line([(xb,yb),(xb+38*math.cos(a+da),yb+38*math.sin(a+da))],fill=CREAM+(int(255*fade),),width=7)
            continue
        sp=e['s']; sc=1; rot=e['rot']; y=e['y']; x=e['x']
        if e['anim'] in('pop','float'): sc=ease_back(min(1,age/0.22)) if age<0.22 else 1
        if e['anim']=='twinkle':
            sc=(ease_back(min(1,age/0.2)) if age<0.2 else 1)*(0.85+0.15*math.sin(age*9+e['x']))
            rot=age*40
        if e['anim']=='float': y-=age*160; x+=10*math.sin(age*6)
        if e['wig']: rot+=e['wig']*math.sin(age*10)
        if sc<=0.02: continue
        im=sp.resize((max(1,int(sp.width*sc)),max(1,int(sp.height*sc))),Image.BICUBIC).rotate(rot,expand=True,resample=Image.BICUBIC)
        if fade<1: im.putalpha(im.split()[3].point(lambda v:int(v*fade)))
        cv.alpha_composite(im,(int(x-im.width/2),int(y-im.height/2)))
    return cv
N=int(T_END*FPS)
for i in range(N): frame(i/FPS).save(os.path.join(FR,f'{i:04d}.png'),compress_level=1)

# ---------- SFX (synthesised) ----------
SR=48000; trk=np.zeros(int((T_END+1)*SR))
def put(sig,t,g=1.0):
    i=int(t*SR); trk[i:i+len(sig)]+=sig[:len(trk)-i]*g
def env(n,a=0.003,dcy=0.1):
    t=np.arange(n)/SR; return np.minimum(1,t/a)*np.exp(-t/dcy)
def pop():
    n=int(.12*SR); t=np.arange(n)/SR; f=900*np.exp(-t*30)+260
    return np.sin(2*np.pi*np.cumsum(f)/SR)*env(n,.001,.035)
def twinkle(base=1760,notes=5):
    out=np.zeros(int(.9*SR))
    for k in range(notes):
        f=base*2**([0,4,7,12,16,19][k%6]/12); n=int(.5*SR); t=np.arange(n)/SR
        s=(np.sin(2*np.pi*f*t)+.3*np.sin(2*np.pi*f*2.01*t))*env(n,.002,.12); i=int(k*.06*SR); out[i:i+n]+=s
    return out/notes*1.6
def whoosh(d=.45):
    n=int(d*SR); x=np.random.default_rng(3).normal(0,1,n); t=np.linspace(0,1,n)
    y=np.zeros(n); a=0
    for i in range(n): c=.02+.25*t[i]; a+=c*(x[i]-a); y[i]=a
    return y*np.sin(np.pi*t)**2*3
def shutter():
    n=int(.09*SR); x=np.random.default_rng(5).normal(0,1,n); e=np.zeros(n); e[:int(.012*SR)]=1; e[int(.05*SR):int(.062*SR)]=.8
    return x*e*.5
def chime(f=1318.5):
    n=int(1.2*SR); t=np.arange(n)/SR
    return (np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*2.76*t)+.25*np.sin(2*np.pi*f*5.4*t))*env(n,.002,.35)*.6
put(pop(),0.08,.5); put(pop(),0.22,.4)
put(twinkle(2093),0.95,.35); put(twinkle(1760,4),2.0,.3)
put(pop(),3.62,.5); put(pop(),3.78,.4)
put(shutter(),4.62,.6); put(pop(),5.0,.4)
put(pop(),9.25,.45); put(twinkle(2349,3),9.6,.25)
put(whoosh(),10.05,.35); put(chime(),10.42,.45); put(twinkle(2637,6),10.5,.3); put(pop(),10.9,.4)
trk=trk[:int(T_END*SR)]; trk=np.clip(trk,-1,1)
with wave.open(os.path.join(OUT,'sfx.wav'),'w') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((trk*32767*.8).astype('<i2').tobytes())
print('frames',N)
