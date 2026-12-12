# Shot 2 jaw box: thin out the hair. Thick, dark strands are removed; only the fine, light ones stay
# (like natural facial hair on women). Area B (right end) is cleaned fully. Writes 4K patches to jawfix/.
import os,sys,json,subprocess,numpy as np,cv2
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE)
SRC=os.path.join(ROOT,'source','carmesi-original-4k.mp4'); OUT=os.path.join(HERE,'jawfix')
os.makedirs(OUT,exist_ok=True); [os.remove(os.path.join(OUT,f)) for f in os.listdir(OUT)]
FF='/usr/local/bin/ffmpeg'; A,B=19,47; W,H=2160,3840
R=(440,2380,2000,3500); x0,y0,x1,y1=R
DARK=float(os.environ.get('DARK','22'))       # a strand whose darkest point is above this is "thick" -> removed
only=[int(a) for a in sys.argv[1:]]
raw=subprocess.run([FF,'-v','error','-i',SRC,'-vf',f"select='between(n\\,{A}\\,{B})'",'-fps_mode','passthrough','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True,check=True).stdout
fr=np.frombuffer(raw,np.uint8).reshape(-1,H,W,3)
HULL={}
for k,f in enumerate(fr):
    ln=(f[y0:y1,x0:x1].min(2)>200); ys,xs=np.nonzero(ln)
    if len(xs)>3000: HULL[k]=cv2.convexHull(np.stack([xs,ys],1).astype(np.int32))
K21=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(21,21))
BH=[cv2.morphologyEx(cv2.cvtColor(f[y0:y1,x0:x1],cv2.COLOR_RGB2GRAY).astype(np.float32),cv2.MORPH_BLACKHAT,K21) for f in fr]
BHD=[cv2.dilate(b,np.ones((11,11),np.uint8)) for b in BH]
def hull_for(k): return HULL[min(HULL,key=lambda j:abs(j-k))]
KEY=int(os.environ.get('KEY','14'))
def removal(k):
    f=fr[k]; p=f[y0:y1,x0:x1]
    line=(p.min(2)>200).astype(np.uint8)
    inside=np.zeros(line.shape,np.uint8); cv2.fillConvexPoly(inside,hull_for(k),1)
    inside=cv2.erode(inside,np.ones((25,25),np.uint8))
    bh=BH[k]; m=((bh>8)&(inside>0)).astype(np.uint8)
    nl,lab,st,_=cv2.connectedComponentsWithStats(m,8)
    peak=np.zeros(nl); np.maximum.at(peak,lab.ravel(),bh.ravel())
    rm=np.zeros(nl,bool)
    for j in range(1,nl):
        L=max(st[j,2],st[j,3]); cx=st[j,0]+st[j,2]/2; cy=st[j,1]+st[j,3]/2
        inB=(cx+x0)>1560 and (cy+y0)>2600
        rm[j]=(L>=22 and st[j,4]/max(L,1)<14 and peak[j]>DARK) or (inB and L>=18)
    return cv2.dilate(rm[lab].astype(np.uint8),np.ones((9,9),np.uint8)).astype(np.float32)
KM=removal(KEY)
GK=cv2.resize(cv2.cvtColor(fr[KEY][y0:y1,x0:x1],cv2.COLOR_RGB2GRAY),None,fx=.5,fy=.5)
hh,ww=KM.shape; gx,gy=np.meshgrid(np.arange(ww,dtype=np.float32),np.arange(hh,dtype=np.float32))
G=[cv2.resize(cv2.cvtColor(f[y0:y1,x0:x1],cv2.COLOR_RGB2GRAY),None,fx=.5,fy=.5) for f in fr]
MKS={KEY:KM}
def step(src,dst):
    fl=cv2.resize(cv2.calcOpticalFlowFarneback(G[dst],G[src],None,.5,5,31,5,7,1.5,0),(ww,hh))*2
    MKS[dst]=cv2.remap(MKS[src],gx+fl[...,0],gy+fl[...,1],cv2.INTER_LINEAR,borderValue=0)
for k in range(KEY+1,len(fr)): step(k-1,k)
for k in range(KEY-1,-1,-1): step(k+1,k)
for k,f in enumerate(fr):
    n=A+k
    if only and n not in only: continue
    p=f[y0:y1,x0:x1].copy()
    MK=MKS[k]
    line=(p.min(2)>200).astype(np.uint8)
    hull=hull_for(k)
    inside=np.zeros(line.shape,np.uint8); cv2.fillConvexPoly(inside,hull,1)
    inside=cv2.erode(inside,np.ones((25,25),np.uint8))                  # box interior only
    g=cv2.cvtColor(p,cv2.COLOR_RGB2GRAY).astype(np.float32)
    bh=cv2.morphologyEx(g,cv2.MORPH_BLACKHAT,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(21,21)))
    m=((bh>8)&(inside>0)).astype(np.uint8)
    nl,lab,st,_=cv2.connectedComponentsWithStats(m,8)
    bt=np.max([BHD[j] for j in range(max(0,k-3),min(len(fr),k+4))],0)     # same decision across nearby frames -> no flicker
    peak=np.zeros(nl); np.maximum.at(peak,lab.ravel(),np.minimum(bt,bh+40).ravel())
    # area B (right end of the box, below the ear): every strand goes
    bx=(lab>0)&False
    rm=np.zeros(nl,bool)
    for j in range(1,nl):
        L=max(st[j,2],st[j,3]); cx=st[j,0]+st[j,2]/2; cy=st[j,1]+st[j,3]/2
        inB=(cx+x0)>1560 and (cy+y0)>2600
        thin=st[j,4]/max(L,1)<14
        rm[j]= (L>=22 and thin and peak[j]>DARK) or (inB and L>=18)
    inside=np.zeros(line.shape,np.uint8); cv2.fillConvexPoly(inside,hull,1); inside=cv2.erode(inside,np.ones((15,15),np.uint8))
    mm=((MK>.5)&(inside>0)).astype(np.uint8)
    pl=cv2.inpaint(p,cv2.dilate(line,np.ones((7,7),np.uint8))*255,5,cv2.INPAINT_TELEA)
    fix=cv2.inpaint(pl,mm*255,7,cv2.INPAINT_TELEA).astype(np.float32)
    # keep real skin grain on the filled spots
    grain=p.astype(np.float32)-cv2.GaussianBlur(p.astype(np.float32),(0,0),2)
    fix=fix+np.clip(cv2.GaussianBlur(grain,(0,0),.5),-6,6)*.0
    soft=cv2.GaussianBlur(mm.astype(np.float32),(0,0),1.6)[...,None]
    out=fix*soft+p*(1-soft)
    lm=cv2.GaussianBlur(cv2.dilate(line,np.ones((3,3),np.uint8)).astype(np.float32),(0,0),.8)[...,None]
    out=out*(1-lm)+p*lm
    cv2.imwrite(f'{OUT}/{n:04d}.png',cv2.cvtColor(np.clip(out,0,255).astype(np.uint8),cv2.COLOR_RGB2BGR))
json.dump({'region_4k':R,'frames':{str(n):1 for n in range(A,B+1)}},open(f'{OUT}/meta.json','w'))
print('ok')
