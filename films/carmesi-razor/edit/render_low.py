# Low-res full reel: leaf-shadow background + transitions 1 (scroll), 4 (zoom-through), 7 (mood board), 8 (sparkle sweep).
import numpy as np, subprocess, os, sys, math, wave
from PIL import Image
from scipy import ndimage as ndi
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE)
sys.path[:0]=[HERE,os.path.join(ROOT,'relight')]
import transitions_test as T, sfx, relight as R
W,H,FPS,SR=T.W,T.H,25,48000
FF='/usr/local/bin/ffmpeg'; SRC=os.path.join(ROOT,'source','carmesi-original-4k.mp4' if W>1080 else 'carmesi-reference-1080p.mp4')
OUTV=os.path.join(HERE,sys.argv[1] if len(sys.argv)>1 else 'carmesi-low-v1.mp4')
MASKS=np.load(os.path.join(ROOT,'out','masks.npy'))
SUN=np.array([1.0,.80,.55],np.float32)
BEAM=VF=LEAF=None; PAD=40                       # leaf / beam lighting no longer used
import json
_SH=json.load(open(os.path.join(ROOT,'storyboard','shots.json')))
GLOW=np.array([1.0,.66,.36],np.float32)        # warm amber practical light
CENTERS={}
for sh in _SH:                                   # one fixed glow position per shot: just above/behind her head
    a_,b_=int(round(sh['in']*FPS)),int(round(sh['out']*FPS))
    m=MASKS[a_:b_].astype(np.float32).mean(0)/255
    ys,xs=np.nonzero(m>.5)
    cx=(xs.mean()/m.shape[1]*W) if len(xs) else W/2; top=(ys.min()/m.shape[0]*H) if len(ys) else H*.3
    CENTERS[sh['n']]=(cx,max(H*.18,top+H*.06))
def shot_of(i): return next((sh['n'] for sh in _SH if sh['in']*FPS-1<=i<sh['out']*FPS-.5),34)
GMAP={}
LIGHT_SHOTS=set()                               # lighting removed (user, Dec 2026)
def _steady(a,b):
    m=(MASKS[a:b+1].astype(np.float32)/255>.3).astype(np.float32)
    m=ndi.median_filter(m,size=(9,1,1),mode='nearest')
    return np.stack([ndi.gaussian_filter(ndi.grey_dilation(x,size=7),6) for x in m])   # keep ~40px clear of her at 540 wide
AWAY={}
for sh in _SH:
    if sh['n'] in LIGHT_SHOTS:
        a_,b_=int(round(sh['in']*FPS)),int(round(sh['out']*FPS))
        for k,x in enumerate(_steady(a_,b_)): AWAY[a_+k]=np.clip(x*1.25,0,1)
def backlight(im,i):
    n=shot_of(i)
    if n not in LIGHT_SHOTS or i not in AWAY: return im
    lum=im.mean(2)
    key=np.clip((.30-lum)/.20,0,1)               # only the dark wall/curtain picks up the light; skin and sweater are brighter
    away=np.asarray(Image.fromarray((AWAY[i]*255).astype(np.uint8)).resize((W,H),Image.BILINEAR)).astype(np.float32)/255
    G=(GMAP[n]*key*(1-away)*(1+.04*math.sin(i/FPS*1.3)))[...,None]
    return np.clip(im*(1+G*1.6*GLOW)+G*.07*GLOW,0,1)
CUTS={'scroll':181,'zoom':361,'board':1025,'sparkle':1298}
WIN={'scroll':(174,189),'zoom':(355,368),'board':(1024,1047),'sparkle':(1289,1308)}
def leaf_light(im,m,t,txt):
    dx=int(PAD+PAD*.8*math.sin(t*.55)); dy=int(PAD+PAD*.5*math.sin(t*.4+1))
    sh=LEAF[dy:dy+H,dx:dx+W]
    L=BEAM*(1-sh*.85)*VF
    bg=im*(1+L[...,None]*2.0*SUN)+L[...,None]*.05*SUN
    person=im                                   # never light her
    out=bg*(1-m[...,None])+person*m[...,None]
    return np.clip(out*(1-txt[...,None])+im*txt[...,None],0,1)
def text_mask(im):
    band=int(H*.25); lum=im[:band].mean(2); mint=(im[:band,:,1]-im[:band,:,0]>.12)&(im[:band,:,1]>.45)
    t=np.zeros((H,W),np.float32); t[:band]=((lum>.62)|mint)
    return np.clip(ndi.gaussian_filter(ndi.grey_dilation(t,size=5),1)*2,0,1)
HOOK=np.zeros((0,1,1,3),np.uint8) if (os.environ.get('RANGE') and int(os.environ['RANGE'].split(',')[0])>=19) else subprocess.run([FF,'-v','error','-i',os.path.join(HERE,'test-hook.mp4'),'-frames:v','19','-vf',f'scale={W}:{H}:flags=lanczos','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True,check=True).stdout
HOOK=HOOK if isinstance(HOOK,np.ndarray) else np.frombuffer(HOOK,np.uint8).reshape(-1,H,W,3)
RANGE=[int(v) for v in os.environ['RANGE'].split(',')] if os.environ.get('RANGE') else None   # render part of the reel (parallel 4K)
_vf=f'scale={W}:{H}' if not RANGE else f"select='between(n\\,{RANGE[0]}\\,{RANGE[1]-1})',scale={W}:{H}"
p=subprocess.Popen([FF,'-v','error','-i',SRC,'-vf',_vf,'-fps_mode','passthrough','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
VOUT=os.path.join(ROOT,'out',f'part_{RANGE[0]:04d}.mp4' if RANGE else 'low_v.mp4')
enc=subprocess.Popen([FF,'-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264',*(['-crf','18','-maxrate','12M','-bufsize','24M','-preset','veryfast'] if W>1080 else ['-crf','23','-preset','fast']),'-pix_fmt','yuv420p',VOUT],stdin=subprocess.PIPE)

# ---- v5 additions: chin grey softened, slow zooms, 3 Razors 3D, myth circle + cross ----
import cv2, json as _json, captions as CAP, razor3d as R3, skin as SK
from PIL import Image as _Im, ImageDraw as _Dr
_CM=_json.load(open(os.path.join(HERE,'chinhair','meta.json'))); _cx0,_cy0,_cx1,_cy1=[int(round(v*W/2160)) for v in _CM['inner_4k']]
def chin(f,i):
    fp=os.path.join(HERE,'chinhair',f'{i:04d}.png')
    if str(i) in _CM['frames'] and os.path.exists(fp):
        pt=np.asarray(_Im.open(fp).convert('RGB').resize((_cx1-_cx0,_cy1-_cy0),_Im.LANCZOS)).astype(np.float32)
        f=f.copy(); f[_cy0:_cy1,_cx0:_cx1]=pt
    return f
_JM=_json.load(open(os.path.join(HERE,'jawfix','meta.json'))); _jx0,_jy0,_jx1,_jy1=[int(round(v*W/2160)) for v in _JM['region_4k']]
def jaw(f,i):
    fp=os.path.join(HERE,'jawfix',f'{i:04d}.png')
    if str(i) in _JM['frames'] and os.path.exists(fp):
        pt=np.asarray(_Im.open(fp).convert('RGB').resize((_jx1-_jx0,_jy1-_jy0),_Im.LANCZOS)).astype(np.float32)
        f=f.copy(); f[_jy0:_jy1,_jx0:_jx1]=pt
    return f

# ---- steady the handheld "Protective Cap" shot (frames 970-1005); captions stay where they are
_SA,_SB=970,1005
def _stab_path():
    r=subprocess.run(['/usr/local/bin/ffmpeg','-v','error','-i',os.path.join(ROOT,'source','carmesi-reference-1080p.mp4'),'-vf',f"select='between(n\\,{_SA}\\,{_SB})',scale=540:960",'-fps_mode','passthrough','-f','rawvideo','-pix_fmt','gray','-'],capture_output=True).stdout
    F=np.frombuffer(r,np.uint8).reshape(-1,960,540).astype(np.float32)[:,300:,:]
    pos=[np.zeros(2)]
    for a,b in zip(F[:-1],F[1:]): pos.append(pos[-1]+np.array(cv2.phaseCorrelate(a,b)[0]))
    pos=np.array(pos); from scipy.ndimage import gaussian_filter1d as g1
    sm=np.stack([g1(pos[:,0],8,mode='nearest'),g1(pos[:,1],8,mode='nearest')],1)
    return (sm-pos)*W/540
_STAB=_stab_path()
def steady(f,i):
    if not (_SA<=i<=_SB): return f
    dx,dy=_STAB[i-_SA]
    st=cv2.warpAffine(f,np.float32([[1,0,dx],[0,1,dy]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
    y=np.arange(H,dtype=np.float32)[:,None,None]/(W/1080)
    a=np.clip((y-390)/50,0,1)                     # text band on top keeps its place, curtain blends, rest is steadied
    return f*(1-a)+st*a

_DM=_json.load(open(os.path.join(HERE,'dotfix','meta.json'))); _dx0,_dy0,_dx1,_dy1=[int(round(v*W/2160)) for v in _DM['region_4k']]
def dot(f,i):                                   # red cut near the ear removed
    fp=os.path.join(HERE,'dotfix',f'{i:04d}.png')
    if str(i) in _DM['frames'] and os.path.exists(fp):
        pt=np.asarray(_Im.open(fp).convert('RGB').resize((_dx1-_dx0,_dy1-_dy0),_Im.LANCZOS)).astype(np.float32)
        f=f.copy(); f[_dy0:_dy1,_dx0:_dx1]=pt
    return f
CLOSE=[(575,617,.47,.47,1.6),(618,660,.52,.60,1.35),(795,813,.50,.42,1.8),(897,935,.50,.38,1.7)]   # punch-in close-ups on the shaving
def _cap_masks():
    out=[]
    for a,b,px,py,z in CLOSE:
        r=subprocess.run(['/usr/local/bin/ffmpeg','-v','error','-i',os.path.join(ROOT,'source','carmesi-reference-1080p.mp4'),'-vf',f"select='between(n\\,{a}\\,{b})',crop=1080:480:0:0",'-fps_mode','passthrough','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
        F=np.frombuffer(r,np.uint8).reshape(-1,480,1080,3).astype(np.int16)
        cm=((F[...,1]>=F[...,0]-8)&(F[...,2]>=F[...,0]-40)&(F.max(3)>70)).any(0).astype(np.uint8)   # every caption letter seen in this shot
        pass
        bw=int(.25*H)
        ov=cv2.resize(cv2.GaussianBlur(cv2.dilate(cm,np.ones((7,7),np.uint8)).astype(np.float32),(0,0),1.5),(W,bw))
        ip=(cv2.resize(cv2.dilate(cm,np.ones((25,25),np.uint8)),(W,bw),interpolation=cv2.INTER_NEAREST)*255).astype(np.uint8)
        out.append((ov[...,None],ip))
    return out
_CAPM=_cap_masks()
for _k in range(len(CLOSE)-1):                       # back-to-back close-ups: each also hides the next shot's caption as it fades in
    if CLOSE[_k+1][0]==CLOSE[_k][1]+1: _CAPM[_k]=(_CAPM[_k][0],np.maximum(_CAPM[_k][1],_CAPM[_k+1][1]))
def closeup(f,i):
    for k,(a,b,px,py,z) in enumerate(CLOSE):
        if a<=i<=b:
            ov,ip=_CAPM[k]; band=ov.shape[0]
            z=z*(1+.04*(i-a)/max(1,b-a)); cx,cy=px*W,py*H
            u8=np.clip(f,0,255).astype(np.uint8); clean=u8.copy()
            clean[:band]=cv2.inpaint(u8[:band],ip,7,cv2.INPAINT_TELEA)          # same caption area every frame -> steady
            zz=cv2.warpAffine(clean.astype(np.float32),np.float32([[z,0,cx-z*cx],[0,z,cy-z*cy]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
            al=ov*np.clip((f[:band].max(2)-80)/80,0,1)[...,None]                 # letters only, never the dark curtain behind them
            zz[:band]=zz[:band]*(1-al)+f[:band]*al                              # captions stay in place, unchanged
            return zz
    return f
import grade as GR
def graded(f,i):
    return GR.apply(f,None,'A Warm Film',W/1080)                      # captions keep their own colour
def _ease(t): t=min(1,max(0,t)); return t*t*(3-2*t)
ZOOMS=[(88,115,.50,.36),(190,256,.50,.36),(710,749,.48,.40),(1176,1221,.50,.33),(1250,1297,.50,.36)]   # gentle slow zooms
def zoom(f,i):
    for a,b,ux,uy in ZOOMS:
        if a<=i<=b:
            z=1+.04*_ease((i-a)/(b-a)); cx,cy=ux*W,uy*H
            M=np.float32([[z,0,cx-z*cx],[0,z,cy-z*cy]])
            return cv2.warpAffine(f,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
    return f
_k=W/1080; CBOX=(150*_k,280*_k,937*_k,396*_k)
def myth(f,i):
    if not (1260<=i<=1297): return f
    fade=1-_ease((i-1294)/3)
    im=_Im.new('RGBA',(W,H),(0,0,0,0)); d=_Dr.Draw(im); x0,y0,x1,y1=CBOX; red=(232,38,52,int(255*fade)); lw=max(3,int(9*_k))
    pc=_ease((i-1260)/6)                                  # circle draws itself
    if pc>0: d.arc((x0,y0,x1,y1),start=200,end=200+360*pc,fill=red,width=lw)
    for (a,b_,p0,p1) in ((1276,1278,(x0+40*_k,y0+30*_k),(x1-40*_k,y1-30*_k)),(1286,1288,(x0+40*_k,y1-30*_k),(x1-40*_k,y0+30*_k))):
        t=_ease((i-a)/(b_-a))
        if t>0: d.line((p0,(p0[0]+(p1[0]-p0[0])*t,p0[1]+(p1[1]-p0[1])*t)),fill=red,width=lw)
    a=np.asarray(im).astype(np.float32); al=a[...,3:]/255
    return f*(1-al)+a[...,:3]*al
RZ=[]
buf=[]; bufname=None; i=RANGE[0] if RANGE else 0
def emit(f): enc.stdin.write(np.clip(f,0,255).astype(np.uint8).tobytes())
while True:
    b=p.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    im=(HOOK[i] if i<len(HOOK) else np.frombuffer(b,np.uint8).reshape(H,W,3)).astype(np.float32)/255
    out=backlight(im,i)
    f=out*255
    f=steady(f,i); f=chin(f,i); f=jaw(f,i); f=dot(f,i); f=closeup(f,i)
    # no skin smoothing (user: it made shots look blurred)
    f=zoom(f,i); f=graded(f,i) if i<1298 else f; f=myth(f,i)          # end card keeps its own colours
    if R3.FIRST<=i<=R3.LAST:
        RZ.append(f)
        if i==R3.LAST:
            R3.apply(RZ,W/1080)
            for x in RZ: emit(x)
        i+=1; continue
    name=next((n for n,(a,b_) in WIN.items() if a<=i<=b_),None)
    if name:
        buf.append(f); bufname=name
        if i==WIN[name][1]:
            a=WIN[name][0]; c=CUTS[name]-a
            {'scroll':T.t_scroll,'zoom':T.t_zoom,'board':T.t_board,'sparkle':T.t_sparkle}[name](buf,c)
            for x in buf: emit(x)
            buf=[]
    else: emit(f)
    i+=1
    if i%200==0: print(i,flush=True)
for x in buf: emit(x)
enc.stdin.close(); enc.wait()
if RANGE: print('part done',i); sys.exit(0)
# audio: original untouched + transition sounds
pa=subprocess.run([FF,'-v','error','-i',SRC,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True,check=True)
aud=np.frombuffer(pa.stdout,np.float32).reshape(-1,2).copy()
fx=np.zeros(len(aud))
def put(sig,t,g):
    k=int(t*SR); fx[k:k+len(sig)]+=sig[:len(fx)-k]*g
def airy(x): return x-sfx.lowpass(x,np.full(len(x),.25))   # keep the sound above the voice range
# transition sounds sit well under the voice (about a fifth of its level)
put(airy(sfx.swipe()),(181-7)/FPS,.12); put(airy(sfx.whoosh(.35,.03,.4)),(361-6)/FPS,.10)
for j in range(4): put(sfx.pop(),(1025+4*j)/FPS,.10)
put(sfx.twinkle(2093,6),(1298-9)/FPS,.10); put(sfx.chime(1760),1298/FPS,.06)
put(airy(sfx.whoosh(.3,.03,.35)),(R3.FIRST-2)/FPS,.09); put(sfx.chime(2093),(R3.FIRST+6)/FPS,.05)   # 3 Razors
# (no ding on the circle: only the wrong-answer sound at this moment, per user)
def wrong(d=.55):
    # quiz-show "wrong answer": two low buzzy notes stepping down
    out=np.zeros(int(d*SR))
    for k,(f0,a,b_) in enumerate(((233,0,.22),(185,.24,.55))):
        n0,n1=int(a*SR),int(b_*SR); t=np.arange(n1-n0)/SR
        x=np.sign(np.sin(2*np.pi*f0*t))*.6+np.sign(np.sin(2*np.pi*f0*1.01*t))*.4
        x=sfx.lowpass(x,np.full(len(x),.18))*np.minimum(1,t/.006)*np.minimum(1,(t[-1]-t)/.03)
        out[n0:n1]+=x
    return out
put(wrong(),51.02,.30)                                                                         # "wrong answer" as the crosses land
# original score (edit/music.py, CC0 / synthesised), tucked under the voice and lifting between phrases
MUS=os.path.join(HERE,'music.wav')
if os.path.exists(MUS):
    with wave.open(MUS) as _w: mu=np.frombuffer(_w.readframes(_w.getnframes()),'<i2').reshape(-1,2).astype(np.float32)/32768
    mu=np.pad(mu,((0,max(0,len(aud)-len(mu))),(0,0)))[:len(aud)]
    v=np.abs(aud).mean(1); hop=480; vv=np.sqrt((np.pad(v,(0,-len(v)%hop)).reshape(-1,hop)**2).mean(1))
    act=np.clip((20*np.log10(vv+1e-6)+38)/10,0,1)                      # 0 = quiet, 1 = she is talking
    sm=np.zeros_like(act); a_=0.0
    for k_,x_ in enumerate(act): a_=x_ if x_>a_ else a_*.93+x_*.07; sm[k_]=a_   # fast duck, slow release
    g=np.repeat(.26-.15*sm,hop)[:len(aud)]
    mix_m=mu*g[:,None]
else: mix_m=0
def mclick():                                                     # a crisp single mouse click
    n=int(.03*SR); t=np.arange(n)/SR; r=np.random.default_rng(3)
    x=r.normal(0,1,n)*np.exp(-t/.0015)+.8*np.sin(2*np.pi*3200*t)*np.exp(-t/.004)+.5*np.sin(2*np.pi*1800*t)*np.exp(-t/.006)
    return x/np.abs(x).max()
for fr_ in (813,823,839,849,868): put(mclick(),fr_/FPS,.35)                    # area montage: click on each body-area word
mix=np.clip(aud+fx[:,None]+mix_m,-1,1)
with wave.open(os.path.join(ROOT,'out','low_a.wav'),'w') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix*32767).astype('<i2').tobytes())
subprocess.run([FF,'-v','error','-y','-i',os.path.join(ROOT,'out','low_v.mp4'),'-i',os.path.join(ROOT,'out','low_a.wav'),'-c:v','copy','-c:a','aac','-b:a','160k','-shortest',OUTV],check=True)
print('done',i)
