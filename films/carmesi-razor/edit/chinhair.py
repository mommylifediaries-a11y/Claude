# Shot 3 chin magnifier: keep the skin exactly as it is (scar untouched) and add natural, fine facial hair
# inside the box only. Hairs follow the skin's small drift and fade with the box. 4K in, patches out.
import os,json,subprocess,numpy as np,cv2
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE)
SRC=os.path.join(ROOT,'source','carmesi-original-4k.mp4'); OUT=os.path.join(HERE,'chinhair'); os.makedirs(OUT,exist_ok=True)
FF='/usr/local/bin/ffmpeg'; A,B=47,88; W,H=2160,3840
BOX=(784,2152,1528,2536); IN=(BOX[0]+14,BOX[1]+14,BOX[2]-14,BOX[3]-14)
x0,y0,x1,y1=IN; w,h=x1-x0,y1-y0
raw=subprocess.run([FF,'-v','error','-i',SRC,'-vf',f"select='between(n\\,{A}\\,{B})'",'-fps_mode','passthrough','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True,check=True).stdout
fr=np.frombuffer(raw,np.uint8).reshape(-1,H,W,3)
# skin drift inside the box
g=[cv2.GaussianBlur(cv2.cvtColor(f[y0:y1,x0:x1],cv2.COLOR_RGB2GRAY),(0,0),3) for f in fr]
pos=[(0.,0.)]
for k in range(1,len(g)):
    fl=cv2.calcOpticalFlowFarneback(g[k-1],g[k],None,.5,4,41,5,7,1.5,0)
    pos.append((pos[-1][0]+float(np.median(fl[...,0])),pos[-1][1]+float(np.median(fl[...,1]))))
# hair layout (fixed on the skin, so it never flickers)
rng=np.random.default_rng(11); S=4   # draw at 4x for smooth thin strands
def strand(cx,cy,ang,L,curl,wid,dark):
    n=12; t=np.linspace(0,1,n)
    xs=cx+np.cos(ang)*L*t+np.cos(ang+np.pi/2)*curl*L*t**2
    ys=cy+np.sin(ang)*L*t+np.sin(ang+np.pi/2)*curl*L*t**2
    return xs,ys,wid,dark
hairs=[]
for _ in range(70):          # soft, light peach fuzz
    hairs.append(strand(rng.uniform(0,w),rng.uniform(0,h),rng.normal(1.75,.5),rng.uniform(12,22),rng.uniform(-.25,.25),1.6,rng.uniform(.16,.26)))
for _ in range(48):          # fine natural hairs, a bit denser on the lower chin
    cy=h*np.clip(rng.beta(2.2,1.6),0.05,.97)
    hairs.append(strand(rng.uniform(.03,.97)*w,cy,rng.normal(1.75,.45),rng.uniform(22,44),rng.uniform(-.35,.35),rng.uniform(2.6,3.6),rng.uniform(.6,.85)))
def layer(dx,dy):
    a=np.zeros((h*S,w*S),np.float32)
    for xs,ys,wid,dark in hairs:
        X=(xs+dx)*S; Y=(ys+dy)*S
        for i in range(len(X)-1):
            tw=max(1,int(round(wid*S*(1-.65*i/(len(X)-1)))))          # tapers to the tip
            cv2.line(a,(int(X[i]),int(Y[i])),(int(X[i+1]),int(Y[i+1])),float(dark),tw,cv2.LINE_AA)
    a=cv2.resize(a,(w,h),interpolation=cv2.INTER_AREA)
    return cv2.GaussianBlur(a,(0,0),.9)
meta={}
for k,f in enumerate(fr):
    n=A+k
    bord=f[BOX[1]:BOX[1]+8,BOX[0]+80:BOX[2]-80].astype(np.float32).mean()
    outs=f[BOX[1]-40:BOX[1]-25,BOX[0]+80:BOX[2]-80].astype(np.float32).mean()
    ab=float(np.clip((bord-outs)/(250-outs)*1.25,0,1))
    if ab<.03: continue
    p=f[y0:y1,x0:x1].astype(np.float32)
    # soften the grey a little (not removed): pull colour/brightness 45% toward the clean skin at the box edges
    L=cv2.cvtColor(p/255,cv2.COLOR_RGB2LAB); low=cv2.GaussianBlur(L,(0,0),45)
    ring=np.zeros((h,w),bool); ring[-40:,:]=True; ring[:,:40]=True; ring[:,-40:]=True
    ref=L[ring].mean(0)
    L[...,0]+=np.maximum(ref[0]-3-low[...,0],0)*.45
    for c in (1,2): L[...,c]+=(ref[c]-low[...,c])*.45
    fixed=cv2.cvtColor(L,cv2.COLOR_LAB2RGB)*255
    mg=np.zeros((h,w),np.float32); mg[10:-10,10:-10]=1; mg=cv2.GaussianBlur(mg,(0,0),6)[...,None]*ab
    p=fixed*mg+p*(1-mg)
    al=layer(*pos[k])[...,None]*ab
    m=np.zeros((h,w),np.float32); m[6:-6,6:-6]=1; m=cv2.GaussianBlur(m,(0,0),3)[...,None]
    col=p*.42+np.array([38,26,20],np.float32)*.58     # hair colour: darker version of the skin under it
    out=p*(1-al*m)+col*(al*m)
    cv2.imwrite(f'{OUT}/{n:04d}.png',cv2.cvtColor(np.clip(out,0,255).astype(np.uint8),cv2.COLOR_RGB2BGR)); meta[n]=round(ab,2)
json.dump({'inner_4k':IN,'frames':meta},open(f'{OUT}/meta.json','w'))
print('frames',min(meta),max(meta),len(meta))
