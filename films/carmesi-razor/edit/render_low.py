# Low-res full reel: leaf-shadow background + transitions 1 (scroll), 4 (zoom-through), 7 (mood board), 8 (sparkle sweep).
import numpy as np, subprocess, os, sys, math, wave
from PIL import Image
from scipy import ndimage as ndi
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE)
sys.path[:0]=[HERE,os.path.join(ROOT,'relight')]
import transitions_test as T, sfx, relight as R
W,H,FPS,SR=T.W,T.H,25,48000
FF='/usr/local/bin/ffmpeg'; SRC=os.path.join(ROOT,'source','carmesi-reference-1080p.mp4')
OUTV=os.path.join(HERE,sys.argv[1] if len(sys.argv)>1 else 'carmesi-low-v1.mp4')
MASKS=np.load(os.path.join(ROOT,'out','masks.npy'))
SUN=np.array([1.0,.80,.55],np.float32)
BEAM=(R.beam(H,W)*.9+.25).astype(np.float32); VF=R.vfall(H,W).astype(np.float32)
PAD=40; LEAF=R.leaves(H+2*PAD,W+2*PAD).astype(np.float32)
import json
_SH=json.load(open(os.path.join(ROOT,'storyboard','shots.json')))
GLOW=np.array([1.0,.66,.36],np.float32)        # warm amber practical light
YY,XX=np.mgrid[0:H,0:W].astype(np.float32)
CENTERS={}
for sh in _SH:                                   # one fixed glow position per shot: just above/behind her head
    a_,b_=int(round(sh['in']*FPS)),int(round(sh['out']*FPS))
    m=MASKS[a_:b_].astype(np.float32).mean(0)/255
    ys,xs=np.nonzero(m>.5)
    cx=(xs.mean()/m.shape[1]*W) if len(xs) else W/2; top=(ys.min()/m.shape[0]*H) if len(ys) else H*.3
    CENTERS[sh['n']]=(cx,max(H*.18,top+H*.06))
def shot_of(i): return next((sh['n'] for sh in _SH if sh['in']*FPS-1<=i<sh['out']*FPS-.5),34)
GMAP={n:np.exp(-(((XX-cx)/(W*.62))**2+((YY-cy)/(H*.33))**2)*1.3) for n,(cx,cy) in CENTERS.items()}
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
HOOK=subprocess.run([FF,'-v','error','-i',os.path.join(HERE,'test-hook.mp4'),'-frames:v','19','-vf',f'scale={W}:{H}','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True,check=True).stdout
HOOK=np.frombuffer(HOOK,np.uint8).reshape(-1,H,W,3)
p=subprocess.Popen([FF,'-v','error','-i',SRC,'-vf',f'scale={W}:{H}','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
enc=subprocess.Popen([FF,'-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','23','-preset','fast','-pix_fmt','yuv420p',os.path.join(ROOT,'out','low_v.mp4')],stdin=subprocess.PIPE)
buf=[]; bufname=None; i=0
def emit(f): enc.stdin.write(np.clip(f,0,255).astype(np.uint8).tobytes())
while True:
    b=p.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    im=(HOOK[i] if i<len(HOOK) else np.frombuffer(b,np.uint8).reshape(H,W,3)).astype(np.float32)/255
    out=backlight(im,i)
    f=out*255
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
mix=np.clip(aud+fx[:,None],-1,1)
with wave.open(os.path.join(ROOT,'out','low_a.wav'),'w') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix*32767).astype('<i2').tobytes())
subprocess.run([FF,'-v','error','-y','-i',os.path.join(ROOT,'out','low_v.mp4'),'-i',os.path.join(ROOT,'out','low_a.wav'),'-c:v','copy','-c:a','aac','-b:a','160k','-shortest',OUTV],check=True)
print('done',i)
