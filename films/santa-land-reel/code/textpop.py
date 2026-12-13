import numpy as np, cv2, subprocess
S='/tmp/claude-0/s/682109485492/scratchpad'
F=np.load(f'{S}/cut/f1112.npy'); R=20; ref=F[R]; H_,W_=ref.shape[:2]
pm=cv2.imread(f'{S}/cut/plaque_mask.png',0); tm=cv2.imread(f'{S}/cut/txt_mask.png',0)
T=cv2.imread(f'{S}/cut/santaland_text.png',-1).astype(np.float32)
n,lab,st,_=cv2.connectedComponentsWithStats((T[:,:,3]>40).astype(np.uint8))
keep=np.isin(lab,[k for k in range(1,n) if st[k,4]>400]); T[:,:,3]*=cv2.dilate(keep.astype(np.uint8),np.ones((5,5),np.uint8))
x0,y0=378-24,327-24; tw,th=T.shape[1]/4,T.shape[0]/4      # text crop box in ref pixels
# board without its text (ref), for the hole the text leaves
tmd=cv2.dilate(tm,np.ones((27,27),np.uint8))     # fix 4: wider, so no trace of the old letters or their glow is left
_s=cv2.resize(ref,(W_//4,H_//4),interpolation=cv2.INTER_AREA); _m=cv2.resize(tmd,(W_//4,H_//4),interpolation=cv2.INTER_NEAREST)
_f=cv2.inpaint(_s,cv2.dilate(_m,np.ones((3,3),np.uint8)),9,cv2.INPAINT_TELEA)
_f=cv2.GaussianBlur(cv2.resize(_f,(W_,H_),interpolation=cv2.INTER_CUBIC),(0,0),6)
_w=cv2.GaussianBlur(tmd.astype(np.float32)/255,(0,0),4)[:,:,None]
board=np.clip(ref*(1-_w)+_f*_w,0,255).astype(np.uint8)   # plain board colour where the letters were
# track the arch sign from the ref frame to every frame (SIFT + similarity)
sift=cv2.SIFT_create(4000); roi=cv2.dilate(pm,np.ones((61,61),np.uint8))
g=lambda f: cv2.cvtColor(f,cv2.COLOR_BGR2GRAY)
kr,dr=sift.detectAndCompute(g(ref),roi); bf=cv2.BFMatcher()
A=[]
for k in range(len(F)):
    if k==R: A.append(np.float32([[1,0,0],[0,1,0]])); continue
    kk,dk=sift.detectAndCompute(g(F[k]),None)
    ms=[m for m,n2 in bf.knnMatch(dr,dk,k=2) if m.distance<.75*n2.distance]
    M,inl=cv2.estimateAffinePartial2D(np.float32([kr[m.queryIdx].pt for m in ms]),np.float32([kk[m.trainIdx].pt for m in ms]),method=cv2.RANSAC,ransacReprojThreshold=3)
    A.append(M.astype(np.float32)); print(k,len(ms),int(inl.sum()),np.round(M[:,2],1),round(float(np.hypot(*M[0,:2])),3),flush=True)
np.save(f'{S}/cut/arch_track.npy',np.stack(A))
def ss(a,b,x): u=np.clip((x-a)/(b-a),0,1); return u*u*(3-2*u)
out=[]
for k in range(len(F)):
    fr=F[k].astype(np.float32); M=A[k]
    p=ss(3,13,k)-ss(16,26,k)                                     # out, hold, back in
    if p<=1e-4: out.append(F[k]); continue
    # board shows where the text left (fades in as the text lifts)
    bw=cv2.warpAffine(board,M,(W_,H_),flags=cv2.INTER_CUBIC).astype(np.float32)
    hm=cv2.warpAffine(cv2.GaussianBlur(tmd.astype(np.float32)/255,(0,0),2),M,(W_,H_))[:,:,None]*min(1,p*12)
    fr=fr*(1-hm)+bw*hm
    # text: from its place on the board, lifted towards the camera (bigger, lower, leaning back in 3D)
    sc=float(np.hypot(*M[0,:2]))
    c0=np.array([x0+tw/2,y0+th/2]); c=M[:,:2]@c0+M[:,2]
    s_=sc*.25*(1+1.6*p); cx,cy=c[0],c[1]+H_*.06*p      # fix 5: comes straight out of the board, towards the camera
    hw,hh=T.shape[1]/2*s_,T.shape[0]/2*s_; tilt=.22*p          # top edge narrower = leaning back
    src=np.float32([[0,0],[T.shape[1],0],[T.shape[1],T.shape[0]],[0,T.shape[0]]])
    dst=np.float32([[cx-hw*(1-tilt),cy-hh],[cx+hw*(1-tilt),cy-hh],[cx+hw,cy+hh],[cx-hw,cy+hh]])
    Hm=cv2.getPerspectiveTransform(src,dst)
    tw_=cv2.warpPerspective(T,Hm,(W_,H_),flags=cv2.INTER_CUBIC)
    sg=.4+1.4*(1-p)                                            # her fix 3: as it lands, the text softens to match the board's own focus
    tw_=cv2.GaussianBlur(tw_,(0,0),sg)
    a=np.clip(tw_[:,:,3:]/255,0,1)
    # soft shadow it casts, plus a thin gold edge for depth
    sh=cv2.GaussianBlur(a,(0,0),10+30*p)[:,:,None] if a.ndim==2 else cv2.GaussianBlur(a[:,:,0],(0,0),10+30*p)[:,:,None]
    sh=np.roll(sh,int(30*p),0)*.55*p; fr=fr*(1-sh)
    edge=np.clip(cv2.dilate(a[:,:,0],np.ones((7,7),np.uint8))-a[:,:,0],0,1)[:,:,None]
    edge=np.roll(edge,int(6*p),0); fr=fr*(1-edge*.9)+np.float32([60,150,205])*edge*.9
    fr=fr*(1-a)+tw_[:,:,:3]*a
    out.append(np.clip(fr,0,255).astype(np.uint8))
ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W_}x{H_}','-r','25','-i','-','-c:v','ffv1','-pix_fmt','yuv444p',f'{S}/cut/1112_textpop.mkv'],stdin=subprocess.PIPE)
for f in out: ff.stdin.write(f.tobytes())
ff.stdin.close(); ff.wait(); print('ok')
