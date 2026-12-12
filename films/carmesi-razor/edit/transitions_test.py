# Short test of the 8 chosen transitions, cut together from the moments they happen.
import numpy as np, subprocess, os, math, wave
from PIL import Image, ImageDraw, ImageFilter
import sfx
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE)
SRC=os.path.join(ROOT,'source','carmesi-reference-1080p.mp4'); FF='/usr/local/bin/ffmpeg'
W,H,FPS=((2160,3840,25) if os.environ.get("HIRES")=="4k" else (1080,1920,25)) if os.environ.get("HIRES") else (540,960,25); SR=48000
CREAM=np.array([245,238,230],float)
def read(a,b):
    p=subprocess.run([FF,'-v','error','-i',SRC,'-vf',f"select='between(n,{a},{b-1})',scale={W}:{H}",'-fps_mode','passthrough','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True,check=True)
    return np.frombuffer(p.stdout,np.uint8).reshape(-1,H,W,3).astype(np.float32)
def ease(p): p=min(1,max(0,p)); return 4*p**3 if p<.5 else 1-(-2*p+2)**3/2
def ease_out(p): p=min(1,max(0,p)); return 1-(1-p)**3
def ease_back(p):
    p=min(1,max(0,p)); c1=1.7; c3=c1+1; return 1+c3*(p-1)**3+c1*(p-1)**2
def toimg(a): return Image.fromarray(np.clip(a,0,255).astype(np.uint8))
def gblur(a,r): return np.asarray(toimg(a).filter(ImageFilter.GaussianBlur(r))).astype(np.float32) if r>.3 else a
def scale_about(a,s,cx,cy):
    im=toimg(a); w,h=int(W*s),int(H*s); im=im.resize((w,h),Image.BILINEAR)
    x0=int(cx*s-cx); y0=int(cy*s-cy)
    out=Image.new('RGB',(W,H)); out.paste(im,(-x0,-y0)); return np.asarray(out).astype(np.float32)
def vblur(a,k):
    k=int(k)
    if k<2: return a
    c=np.cumsum(np.pad(a,((k,k),(0,0),(0,0)),mode='edge'),axis=0)
    return (c[2*k:2*k+H]-c[0:H])/(2*k)
YY,XX=np.mgrid[0:H,0:W].astype(np.float32)
def sparkle_sprite(s):
    S=4; im=Image.new('L',(s*S,s*S),0); d=ImageDraw.Draw(im); c=s*S/2; r=c*.95
    d.polygon([(c+r*math.cos(t)**3,c+r*math.sin(t)**3) for t in np.linspace(0,2*math.pi,64)],fill=255)
    return np.asarray(im.resize((s,s),Image.LANCZOS)).astype(np.float32)/255
SPR={s:sparkle_sprite(s) for s in (24,36,52,70)}

# frozen-frame helpers: outgoing = real before cut, held after; incoming = held first frame before cut, real after
def pair(fr,i,c): return (fr[min(i,c-1)], fr[max(i,c)])

def t_scroll(fr,c):                         # 1. Pinterest feed scroll
    a,b=c-7,c+8
    for i in range(a,b):
        o,n=pair(fr,i,c); p=(i-a)/(b-a-1); pe=ease(p); bump=math.sin(math.pi*p)
        s=1-.10*bump; g=40*bump; hc=H*s; wc=W*s; x0=(W-wc)/2; rad=int(46*bump)
        y_out=(H-hc)/2-pe*(hc+g); y_in=y_out+hc+g
        canvas=Image.new('RGB',(W,H),tuple(CREAM.astype(int)))
        vel=abs(math.cos(math.pi*(p-.5)))*0+ (6*p*(1-p))
        for src,y in ((o,y_out),(n,y_in)):
            card=toimg(vblur(src,22*vel)).resize((int(wc),int(hc)),Image.BILINEAR)
            m=Image.new('L',card.size,0); ImageDraw.Draw(m).rounded_rectangle((0,0,card.width-1,card.height-1),radius=max(rad,1),fill=255)
            canvas.paste(card,(int(x0),int(y)),m)
        fr[i]=np.asarray(canvas).astype(np.float32)
def t_flare(fr,c):                          # 2. sun-flare bloom
    sx,sy=W*.86,H*.12
    d=np.sqrt((XX-sx)**2+(YY-sy)**2)
    glow=np.exp(-(d/(W*.55))**2)[...,None]; core=np.exp(-(d/(W*.12))**2)[...,None]
    streak=(np.exp(-((YY-sy)/18)**2)*np.exp(-((XX-sx)/(W*.7))**2))[...,None]
    ghosts=np.zeros((H,W,1),np.float32)
    for k,(f,r) in enumerate([(.45,70),(.7,40),(1.15,110)]):
        gx,gy=sx+(W/2-sx)*f*2,sy+(H/2-sy)*f*2; ghosts+=(np.exp(-(((XX-gx)**2+(YY-gy)**2)/r**2)**2)*.25)[...,None]
    col=np.array([255,205,140],np.float32)
    for i in range(c-9,c+11):
        o,n=pair(fr,i,c); base=o if i<c else n
        k=math.exp(-((i-c+.5)/4.2)**2)
        L=(glow*.9+core*1.2+streak*.8+ghosts)*k*1.25
        out=255-(255-base)*(1-np.clip(L*col/255,0,1)); out=out+(255-out)*k*.35
        fr[i]=out
def t_focus(fr,c):                          # 3. focus pull
    for i in range(c-8,c+9):
        o,n=pair(fr,i,c); r=26*max(0,1-abs(i-c+.5)/8.5)**1.4
        mix=min(1,max(0,(i-(c-2))/4))
        fr[i]=gblur(o*(1-mix)+n*mix,r)
def t_zoom(fr,c,cx=W*.6,cy=H*.56):          # 4. zoom-through (into the balm jar)
    for i in range(c-6,c+7):
        o,n=pair(fr,i,c)
        if i<c:
            p=(i-(c-6))/6; s=1+2.2*p**2.2; base=o; px,py=cx,cy
        else:
            p=(i-c)/6; s=1+.9*(1-ease_out(p)); base=n; px,py=W/2,H/2
        acc=np.zeros_like(base)
        for j in range(4): acc+=scale_about(base,s*(1+.035*j*(s-1)),px,py)
        fr[i]=acc/4
def t_peel(fr,c):                           # 5. sticker peel (bottom-right corner)
    a,b=c-3,c+14; held=fr[c-1].copy(); s=(XX+YY)/math.sqrt(2); smax=(W+H)/math.sqrt(2)
    back=np.array([250,246,240],np.float32)
    for i in range(a,b):
        _,n=pair(fr,i,c); o=fr[i] if i<c else held
        f=smax-(smax+60)*ease((i-a)/(b-a-1))
        out=np.where((s>f)[...,None],n,o)
        dd=f-s; qx=XX+dd*math.sqrt(2); qy=YY+dd*math.sqrt(2)
        flap=(dd>0)&(qx<W)&(qy<H)
        shade=(.78+.22*np.clip(dd/180,0,1))[...,None]
        # shadow cast beside the fold and under the flap edge
        sh_in=(1-.35*np.exp(-np.clip(s-f,0,None)/35))[...,None]
        out=np.where((s>f)[...,None],out*sh_in,out)
        edge=np.zeros((H,W),np.float32); edge[flap]=1; soft=gblur(np.repeat(edge[...,None],3,2)*255,14)[...,:1]/255
        out=out*(1-.3*soft*(1-edge[...,None]))
        out=np.where(flap[...,None],back*shade,out)
        fr[i]=out
def t_flash(fr,cuts):                       # 6. camera-flash pops
    ks=[.85,.55,.32,.16,.06]
    for c in cuts:
        for j,k in enumerate(ks):
            i=c+j
            if i>=len(fr): break
            sc=1+.05*(1-j/len(ks)); base=scale_about(fr[i],sc,W/2,H/2)
            fr[i]=base+(np.array([255,250,242])-base)*k
def t_board(fr,c):                          # 7. mood-board build
    bgsrc=fr[c-1].copy(); bg=gblur(bgsrc,22)*.7+CREAM*.3
    quads=[(0,0),(W//2,0),(0,H//2),(W//2,H//2)]
    for i in range(c,c+22):
        if i>=len(fr): break
        cur=toimg(fr[i]); canvas=toimg(bg).convert('RGBA')
        for j,(qx,qy) in enumerate(quads):
            t0=c+j*4; 
            if i<t0: continue
            p=(i-t0)/7; s=1.28-.28*ease_back(p); al=min(1,(i-t0+1)/2)
            q=cur.crop((qx,qy,qx+W//2,qy+H//2)); qw,qh=int(q.width*s),int(q.height*s); q=q.resize((qw,qh),Image.BILINEAR)
            cx,cy=qx+W/4,qy+H/4; x,y=int(cx-qw/2),int(cy-qh/2)
            sh=Image.new('RGBA',canvas.size,(0,0,0,0)); ImageDraw.Draw(sh).rectangle((x+6,y+14,x+qw+6,y+qh+14),fill=(60,40,30,int(90*al*(s-1)/.28+30*al)))
            canvas.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
            qa=q.convert('RGBA'); qa.putalpha(int(255*al)); canvas.alpha_composite(qa,(x,y))
        fr[i]=np.asarray(canvas.convert('RGB')).astype(np.float32)
def t_sparkle(fr,c):                        # 8. sparkle sweep
    rng=np.random.default_rng(5); sd=(XX/W+(H-YY)/H)/2
    parts=[(rng.uniform(-.06,.06),rng.uniform(0,1),rng.choice(list(SPR)),rng.uniform(0,6)) for _ in range(34)]
    for i in range(c-9,c+10):
        o,n=pair(fr,i,c); p=(i-(c-9))/18; pos=-.12+1.24*ease(p)
        m=np.clip((pos-sd)/.035+.5,0,1)[...,None]
        out=o*(1-m)+n*m
        band=np.exp(-((sd-pos)/.03)**2)[...,None]; out=out+(255-out)*band*.55*np.array([1,.96,.88])
        for off,u,sz,ph in parts:
            dpos=pos+off-.02; age=(i-(c-9))
            # point on the diagonal line sd=dpos, parameter u along it
            x=(u)*W; y=H-(2*dpos-u)*H
            if not(0<=x<W and 0<=y<H): continue
            spr=SPR[sz]*(.6+.4*math.sin(age*1.3+ph)); hs=sz//2
            x0,y0=int(x)-hs,int(y)-hs
            if x0<0 or y0<0 or x0+sz>W or y0+sz>H: continue
            reg=out[y0:y0+sz,x0:x0+sz]; out[y0:y0+sz,x0:x0+sz]=reg+(255-reg)*spr[...,None]
        fr[i]=out

if __name__=='__main__':
    SEGS=[(151,211,[('scroll',181)]),(227,287,[('flare',257)]),(304,392,[('focus',334),('zoom',362)]),
          (399,459,[('peel',429)]),(795,890,[('flash',[814,824,840,850,869])]),(996,1068,[('board',1026)]),(1269,1340,[('sparkle',1299)])]
    FN={'scroll':t_scroll,'flare':t_flare,'focus':t_focus,'zoom':t_zoom,'peel':t_peel,'flash':t_flash,'board':t_board,'sparkle':t_sparkle}
    # audio
    p=subprocess.run([FF,'-v','error','-i',SRC,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True,check=True)
    AUD=np.frombuffer(p.stdout,np.float32).reshape(-1,2)
    OUT=os.path.join(ROOT,'out'); os.makedirs(OUT,exist_ok=True)
    vid=subprocess.Popen([FF,'-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','19','-preset','medium','-pix_fmt','yuv420p',os.path.join(OUT,'trans_v.mp4')],stdin=subprocess.PIPE)
    voice=[]; fx=np.zeros(int(30*SR)); tpos=0.0
    def put(sig,t,g=1):
        i=int(t*SR); fx[i:i+len(sig)]+=sig[:len(fx)-i]*g
    for a,b,ts in SEGS:
        fr=list(read(a,b)); off=lambda f: tpos+(f-a)/FPS
        def snap(c):   # exact cut = biggest picture change within 4 frames of the planned cut
            k=c-a; rng_=range(max(1,k-4),min(len(fr),k+5))
            return a+max(rng_,key=lambda j:np.abs(fr[j][::8,::8]-fr[j-1][::8,::8]).mean())
        ts=[(n,[snap(x) for x in c] if isinstance(c,list) else snap(c)) for n,c in ts]
        print(a,ts)
        for name,c in ts:
            if name=='flash':
                FN[name](fr,[x-a for x in c]); [put(sfx.shutter(),off(x),.7) for x in c]
            else:
                FN[name](fr,c-a)
                if name=='scroll': put(sfx.swipe(),off(c-7),.5)
                if name=='flare': put(sfx.whoosh(.5),off(c-10),.3); put(sfx.chime(),off(c),.4)
                if name=='focus': put(sfx.whoosh(.6,.01,.06),off(c-8),.35)
                if name=='zoom': put(sfx.whoosh(.35,.03,.4),off(c-6),.4)
                if name=='peel': put(sfx.peel(.6),off(c-3),.45)
                if name=='board': [put(sfx.pop(),off(c+j*4),.45) for j in range(4)]
                if name=='sparkle': put(sfx.twinkle(2093,6),off(c-9),.35); put(sfx.chime(1760),off(c),.25)
        for f in fr: vid.stdin.write(np.clip(f,0,255).astype(np.uint8).tobytes())
        seg=AUD[int(a/FPS*SR):int(b/FPS*SR)].copy(); fl=int(.012*SR); r=np.linspace(0,1,fl)[:,None]; seg[:fl]*=r; seg[-fl:]*=r[::-1]
        voice.append(seg); tpos+=(b-a)/FPS
    vid.stdin.close(); vid.wait()
    v=np.concatenate(voice); mix=v+fx[:len(v),None]; mix=np.clip(mix,-1,1)
    with wave.open(os.path.join(OUT,'trans_a.wav'),'w') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix*32767).astype('<i2').tobytes())
    subprocess.run([FF,'-v','error','-y','-i',os.path.join(OUT,'trans_v.mp4'),'-i',os.path.join(OUT,'trans_a.wav'),'-c:v','copy','-c:a','aac','-b:a','192k','-shortest',os.path.join(HERE,'test-transitions.mp4')],check=True)
    print('done',tpos)
