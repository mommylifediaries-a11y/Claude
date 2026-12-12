# Preview of 9 candidate effects, each numbered on screen. 540x960, original voice + soft SFX.
import os,sys,math,subprocess,numpy as np,cv2
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import captions as CAP, sfx
from razor3d import homography, ease_back
from PIL import Image,ImageDraw,ImageFont
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE)
SRC=os.path.join(ROOT,'source','carmesi-reference-1080p.mp4'); FF='/usr/local/bin/ffmpeg'
W,H,FPS,SR,s=540,960,25,48000,0.5
raw=subprocess.run([FF,'-v','error','-i',SRC,'-vf',f'scale={W}:{H}','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True,check=True).stdout
V=np.frombuffer(raw,np.uint8).reshape(-1,H,W,3)
aud=np.frombuffer(subprocess.run([FF,'-v','error','-i',SRC,'-vn','-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,2)
_S=None
def seg_mask(f,box):
    global _S
    from rembg import remove,new_session
    if _S is None: _S=new_session('u2net')
    x0,y0,x1,y1=box; m=np.asarray(remove(Image.fromarray(f[y0:y1,x0:x1]),session=_S,only_mask=True)).astype(np.float32)/255
    out=np.zeros((H,W),np.float32); out[y0:y1,x0:x1]=m
    # soften crop edges so nothing is cut hard
    e=np.zeros((H,W),np.float32); e[y0+6:y1-6,x0+6:x1-6]=1; e=cv2.GaussianBlur(e,(0,0),6)
    out=cv2.morphologyEx((out>.4).astype(np.uint8),cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(17,17))).astype(np.float32)
    return cv2.GaussianBlur(out*e,(0,0),1.2)
def capm(f):
    c=cv2.dilate(CAP.caption_mask(f,s).astype(np.uint8),np.ones((5,5),np.uint8)).astype(np.float32)
    return cv2.GaussianBlur(c,(0,0),1.5)[...,None]
def zoom_keep_caps(f,z,cx,cy,dx=0,dy=0):
    """zoom the picture, keep captions exactly where they are (no ghosting)"""
    c=capm(f); fi=f.copy()
    if c.max()>0: fi=cv2.inpaint(f,(c[...,0]>.05).astype(np.uint8)*255,5,cv2.INPAINT_TELEA)
    M=np.float32([[z,0,cx-z*cx+dx],[0,z,cy-z*cy+dy]])
    zz=cv2.warpAffine(fi,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT).astype(np.float32)
    return zz*(1-c)+f.astype(np.float32)*c
def ease(t): t=min(1,max(0,t)); return t*t*(3-2*t)
def cut_in(a,b):
    d=[np.abs(V[i].astype(int)[::6,::6]-V[i-1].astype(int)[::6,::6]).mean() for i in range(a+1,b+1)]
    return a+1+int(np.argmax(d))
sfxbuf={}
def put(sig,frame,g):
    sfxbuf.setdefault('l',[]).append((sig,frame,g))
def airy(x): return x-sfx.lowpass(x,np.full(len(x),.25))
# ---------- effects ----------
def slow_zoom(a,b,cx,cy,z1=1.07):
    out=[]
    for i in range(a,b+1):
        t=(i-a)/max(1,b-a); out.append(zoom_keep_caps(V[i],1+(z1-1)*ease(t),cx,cy))
    return out
def pop3d(a,b,box,ry_deg=-16,rz_deg=-4,sc_up=.12,shine=True):
    masks=[seg_mask(V[i],box) for i in range(a,b+1)]
    u=np.max(masks,0)>.5; ys,xs=np.nonzero(u)
    x0,x1,y0,y1=xs.min(),xs.max(),ys.min(),ys.max(); px,py=(x0+x1)/2,y0+(y1-y0)*.75
    n=b-a+1; out=[]
    for k in range(n):
        i=a+k
        p=ease_back(k/6)*(1-ease((k-(n-7))/6))      # come forward, hold, go back
        q=min(1,k/6)*(1-ease((k-(n-7))/6))
        Hm=homography(x0,y0,x1,y1,px,py,1+sc_up*p,math.radians(rz_deg*p),math.radians(ry_deg*p),0,s)
        src=V[i].astype(np.float32); m=masks[k]
        lay=cv2.warpPerspective(src,Hm,(W,H)); al=cv2.warpPerspective(m,Hm,(W,H))[...,None]
        hole=cv2.dilate((m>.3).astype(np.uint8),np.ones((9,9),np.uint8))
        clean=cv2.inpaint(np.clip(src,0,255).astype(np.uint8),hole*255,4,cv2.INPAINT_TELEA).astype(np.float32) if q>0 else src
        hb=cv2.GaussianBlur(hole.astype(np.float32),(0,0),3)[...,None]*q
        base=clean*hb+src*(1-hb)
        bg=cv2.GaussianBlur(base,(0,0),max(.1,3.5*q))*(1-.2*q)
        sh=cv2.warpAffine(cv2.GaussianBlur(al[...,0],(0,0),8),np.float32([[1,0,10],[0,1,15]]),(W,H))[...,None]
        o=bg*(1-.4*q*sh); o=o*(1-al)+lay*al
        if shine and 5<=k<=14:
            t=(k-5)/9; yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
            d=(xx-x0)*.7+(yy-y0)*.35; span=(x1-x0)*.7+(y1-y0)*.35
            o=o+(255-o)*np.exp(-((d-(-.2+1.4*t)*span)/14)**2)[...,None]*al*.6
        c=capm(V[i]); o=o*(1-c)+src*c
        out.append(o)
    put(airy(sfx.whoosh(.3,.03,.35)),a,.09); put(sfx.chime(2093),a+6,.05)
    return out
def jar_glow_zoom(a,b,cx,cy):
    out=slow_zoom(a,b,cx,cy,1.10); yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    g=np.exp(-(((xx-cx)/60)**2+((yy-cy)/50)**2))[...,None]
    res=[]
    for k,o in enumerate(out):
        t=ease(k/10)*(1-ease((k-(len(out)-8))/8))
        o=o+(np.array([235,255,215],np.float32)-o)*g*.22*t
        c=capm(V[a+k]); res.append(o*(1-c)+V[a+k].astype(np.float32)*c)
    put(sfx.twinkle(2349,3),a+4,.04)
    return res
def swipe_down(cut,n=5):
    out=[]
    for k in range(-n,n+1):
        t=(k+n)/(2*n); e=ease(t)
        A_=V[cut-1].astype(np.float32) if k<0 else V[cut+k].astype(np.float32)
        Bf=V[cut].astype(np.float32) if k<0 else None
        A_=V[cut+k].astype(np.float32) if k<0 else A_
        if k<0: A_=V[cut+k].astype(np.float32)
        off=e*H
        if k<0:   # outgoing moves down, incoming comes from top
            o=np.roll(V[cut+k].astype(np.float32),int(off),0); inc=np.roll(V[cut].astype(np.float32),int(off-H),0)
            o[:int(off)]=inc[:int(off)]
        else:
            o=np.roll(V[cut-1].astype(np.float32),int(off),0); inc=np.roll(V[cut+k].astype(np.float32),int(off-H),0)
            o[:int(off)]=inc[:int(off)]
        blur=int(2+40*math.sin(math.pi*t)); kern=np.zeros((blur,1),np.float32); kern[:]=1/blur
        out.append(cv2.filter2D(o,-1,kern))
    put(airy(sfx.whoosh(.4,.02,.3)),cut-n,.10)
    return out
def punch(a,b,at,cx,cy):
    out=[]
    for i in range(a,b+1):
        k=i-at; z=1+.06*math.exp(-max(0,k)/3.0) if k>=0 else 1+.06*ease((k+3)/3)*(k>-3)
        out.append(zoom_keep_caps(V[i],z,cx,cy))
    put(sfx.shutter(),at,.10)
    return out
def zoom_jump(a,b,jc,cx,cy):
    out=[]
    for i in range(a,b+1):
        t=(i-a)/(b-a); z=1+.06*ease(t)
        if jc<=i<jc+6: z+=.05*(1-ease((i-jc)/6))      # smooth the jump cut with a soft settle
        out.append(zoom_keep_caps(V[i],z,cx,cy))
    return out
# ---------- build ----------
S2=2  # tile coords (270x480) -> 540 scale
c13=cut_in(495,507); c31=cut_in(1192,1204)
plan=[
 (1,'Slow zoom-in',      82,118, lambda: slow_zoom(88,115,125*S2,170*S2),88),
 (2,'3D product tilt',   330,364,lambda: pop3d(334,361,(55*S2,150*S2,225*S2,450*S2)),334),
 (3,'Jar zoom + glow',   375,430,lambda: jar_glow_zoom(379,428,120*S2,245*S2),379),
 (4,'Swipe with stroke', c13-14,c13+14,lambda: swipe_down(c13),c13-5),
 (5,'Blade 3D macro',    615,664,lambda: pop3d(619,661,(35*S2,170*S2,210*S2,455*S2),ry_deg=18,rz_deg=4),619),
 (6,'Slow zoom-in',      706,752,lambda: slow_zoom(710,749,130*S2,190*S2),710),
 (7,'Cap click punch',   966,1008,lambda: punch(970,1005,986,110*S2,240*S2),970),
 (8,'3D pack tilt',      1068,1101,lambda: pop3d(1073,1100,(45*S2,75*S2,210*S2,390*S2),ry_deg=-14,rz_deg=3,sc_up=.10),1073),
 (9,'Zoom + smooth jump',1172,1224,lambda: zoom_jump(1176,1221,c31,135*S2,150*S2),1176),
]
font=ImageFont.truetype(os.path.join(ROOT,'looks','fonts','Jost.ttf'),64); font2=ImageFont.truetype(os.path.join(ROOT,'looks','fonts','Jost.ttf'),22)
enc=subprocess.Popen([FF,'-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','25','-i','-','-c:v','libx264','-crf','20','-pix_fmt','yuv420p',os.path.join(HERE,'v_tmp.mp4')],stdin=subprocess.PIPE)
A_out=[]; sfx_all=[]; tcur=0
for num,name,a,b,fn,fx0 in plan:
    sfxbuf.clear(); fx=fn(); L=len(fx)
    st=fx0 if num!=4 else a+9
    if num==4: st=c13-5
    for i in range(a,b+1):
        f=fx[i-st] if st<=i<st+L else V[i].astype(np.float32)
        im=Image.fromarray(np.clip(f,0,255).astype(np.uint8)); d=ImageDraw.Draw(im)
        d.text((24,720),str(num),font=font,fill=(255,235,90),stroke_width=3,stroke_fill=(0,0,0))
        d.text((26,795),name,font=font2,fill=(255,235,90),stroke_width=2,stroke_fill=(0,0,0))
        enc.stdin.write(np.asarray(im).tobytes())
    A_out.append(aud[int(a/FPS*SR):int((b+1)/FPS*SR)].copy())
    for sig,fr,g in sfxbuf.get('l',[]): sfx_all.append((sig,tcur+(fr-a)/FPS,g))
    tcur+=(b-a+1)/FPS
    print('done',num,flush=True)
enc.stdin.close(); enc.wait()
mix=np.concatenate(A_out)
for sig,t,g in sfx_all:
    i0=int(t*SR); x=np.asarray(sig,np.float32); x=x if x.ndim==2 else np.stack([x,x],1)
    n=min(len(x),len(mix)-i0); mix[i0:i0+n]+=x[:n]*g
subprocess.run([FF,'-v','error','-y','-i',os.path.join(HERE,'v_tmp.mp4'),'-f','f32le','-ar',str(SR),'-ac','2','-i','-','-c:v','copy','-c:a','aac','-b:a','160k','-shortest',os.path.join(HERE,'test-9-effects.mp4')],input=np.clip(mix,-1,1).astype(np.float32).tobytes(),check=True)
os.remove(os.path.join(HERE,'v_tmp.mp4')); print('ok')
