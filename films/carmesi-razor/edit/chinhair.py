# Shot 3 chin magnifier: skin kept as it is (scar too), grey softened a little, and REAL hair strands
# copied from her own jaw shot (frame 35) are placed on the chin, so the hair looks like her own.
import os,json,subprocess,numpy as np,cv2
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE)
SRC=os.path.join(ROOT,'source','carmesi-original-4k.mp4'); OUT=os.path.join(HERE,'chinhair')
os.makedirs(OUT,exist_ok=True); [os.remove(os.path.join(OUT,f)) for f in os.listdir(OUT)]
FF='/usr/local/bin/ffmpeg'; A,B=47,88; W,H=2160,3840
BOX=(784,2152,1528,2536); IN=(BOX[0]+14,BOX[1]+14,BOX[2]-14,BOX[3]-14)
x0,y0,x1,y1=IN; w,h=x1-x0,y1-y0
def grab(sel):
    r=subprocess.run([FF,'-v','error','-i',SRC,'-vf',f"select='{sel}'",'-fps_mode','passthrough','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True,check=True).stdout
    return np.frombuffer(r,np.uint8).reshape(-1,H,W,3)
# ---- 1. cut real hairs out of the jaw shot ----
jaw=grab('eq(n\\,35)')[0].astype(np.float32)
jx0,jy0,jx1,jy1=560,2600,1800,3360
c=jaw[jy0:jy1,jx0:jx1]; g=cv2.cvtColor(c.astype(np.uint8),cv2.COLOR_RGB2GRAY).astype(np.float32)
bh=cv2.morphologyEx(g,cv2.MORPH_BLACKHAT,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(17,17)))
white=cv2.dilate((c.min(2)>215).astype(np.uint8),np.ones((31,31),np.uint8))
hb=((bh>12)&(white==0)).astype(np.uint8); hb[580:]=0
n,lab,st,_=cv2.connectedComponentsWithStats(hb,8)
skin=cv2.medianBlur(c.astype(np.uint8),21).astype(np.float32)
ratio=np.clip(c/np.maximum(skin,1),0.2,1.0)            # how much each hair darkens the skin
alpha_all=np.clip(bh/28,0,1)
strands=[]
for j in range(1,n):
    bx,by,bw,bhh,ar=st[j]
    if max(bw,bhh)<26 or ar<18 or ar>0.35*bw*bhh+20: continue
    pad=5; sx,sy=max(bx-pad,0),max(by-pad,0); ex,ey=bx+bw+pad,by+bhh+pad
    m=cv2.dilate((lab[sy:ey,sx:ex]==j).astype(np.uint8),np.ones((3,3),np.uint8)).astype(np.float32)
    m=cv2.GaussianBlur(m,(0,0),1.0)*np.clip(alpha_all[sy:ey,sx:ex]*1.6,0,1)
    strands.append((ratio[sy:ey,sx:ex].copy(),m))
print('real strands',len(strands))
# ---- 2. lay them out on the chin (fixed on the skin; same every frame) ----
rng=np.random.default_rng(5)
SC=1.7                                   # the chin box is magnified, so hair looks a bit bigger there
place=[]
for k in range(30):
    r,m=strands[k%len(strands)]
    ang=rng.uniform(-35,35)+(180 if rng.random()<.5 else 0); s=SC*rng.uniform(.85,1.15)
    cx=rng.uniform(.05,.95)*w; cy=h*np.clip(rng.beta(2.0,1.7),.06,.95)
    hh,ww=m.shape; M=cv2.getRotationMatrix2D((ww/2,hh/2),ang,s)
    cos,sin=abs(M[0,0]),abs(M[0,1]); nw,nh=int(hh*sin+ww*cos)+2,int(hh*cos+ww*sin)+2
    M[0,2]+=nw/2-ww/2; M[1,2]+=nh/2-hh/2
    rr=cv2.warpAffine(r,M,(nw,nh),flags=cv2.INTER_CUBIC,borderValue=(1,1,1))
    mm=cv2.warpAffine(m,M,(nw,nh),flags=cv2.INTER_LINEAR)
    place.append((cx-nw/2,cy-nh/2,rr,mm*rng.uniform(.75,1.0)))
def hair_ratio(dx,dy):
    R=np.ones((h,w,3),np.float32)
    for px,py,rr,mm in place:
        X,Y=int(round(px+dx)),int(round(py+dy)); hh,ww=mm.shape
        a0,b0=max(X,0),max(Y,0); a1,b1=min(X+ww,w),min(Y+hh,h)
        if a1<=a0 or b1<=b0: continue
        sr=rr[b0-Y:b1-Y,a0-X:a1-X]; sm=mm[b0-Y:b1-Y,a0-X:a1-X][...,None]
        R[b0:b1,a0:a1]=np.minimum(R[b0:b1,a0:a1], 1-(1-sr)*sm)
    return R
# ---- 3. apply per frame ----
fr=grab(f'between(n\\,{A}\\,{B})')
gg=[cv2.GaussianBlur(cv2.cvtColor(f[y0:y1,x0:x1],cv2.COLOR_RGB2GRAY),(0,0),3) for f in fr]
pos=[(0.,0.)]
for k in range(1,len(gg)):
    fl=cv2.calcOpticalFlowFarneback(gg[k-1],gg[k],None,.5,4,41,5,7,1.5,0)
    pos.append((pos[-1][0]+float(np.median(fl[...,0])),pos[-1][1]+float(np.median(fl[...,1]))))
edge=np.zeros((h,w),np.float32); edge[8:-8,8:-8]=1; edge=cv2.GaussianBlur(edge,(0,0),4)[...,None]
meta={}
for k,f in enumerate(fr):
    n_=A+k
    bord=f[BOX[1]:BOX[1]+8,BOX[0]+80:BOX[2]-80].astype(np.float32).mean()
    outs=f[BOX[1]-40:BOX[1]-25,BOX[0]+80:BOX[2]-80].astype(np.float32).mean()
    ab=float(np.clip((bord-outs)/(250-outs)*1.25,0,1))
    if ab<.03: continue
    p=f[y0:y1,x0:x1].astype(np.float32)
    # soften the grey a little (not removed)
    L=cv2.cvtColor(p/255,cv2.COLOR_RGB2LAB); low=cv2.GaussianBlur(L,(0,0),45)
    ring=np.zeros((h,w),bool); ring[-40:,:]=True; ring[:,:40]=True; ring[:,-40:]=True; ref=L[ring].mean(0)
    L[...,0]+=np.maximum(ref[0]-3-low[...,0],0)*.45
    for ch in (1,2): L[...,ch]+=(ref[ch]-low[...,ch])*.45
    q=cv2.cvtColor(L,cv2.COLOR_LAB2RGB)*255
    # (no added hair: user asked for the grey softening only)
    a=edge*ab
    out=q*a+p*(1-a)
    cv2.imwrite(f'{OUT}/{n_:04d}.png',cv2.cvtColor(np.clip(out,0,255).astype(np.uint8),cv2.COLOR_RGB2BGR)); meta[n_]=round(ab,2)
json.dump({'inner_4k':IN,'frames':meta},open(f'{OUT}/meta.json','w'))
print('frames',min(meta),max(meta),len(meta))
