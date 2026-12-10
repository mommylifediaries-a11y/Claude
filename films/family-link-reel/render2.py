import sys, subprocess, numpy as np, cv2, os
sys.path.insert(0,'/tmp/claude-0/s/069041852599/scratchpad/bv')
from beigec import beige, _apply
from prompts import P
src,dst,W,H=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
OFF=[(7.04,8.72),(16.56,18.44),(46.24,99)]      # shots without the cloth
SAM={}
for k,((a,b),_,_) in P.items():
    p=f'masks/m{k:02d}.npy'
    if os.path.exists(p): SAM[k]=(int(round(a*25)),np.unpackbits(np.load(p),axis=-1)[...,:540])
def sam_mask(i):
    for k,(i0,M) in SAM.items():
        if i0<=i<i0+len(M): return M[i-i0]
    return None
rd=subprocess.Popen(['ffmpeg','-loglevel','error','-i',src,'-vf',f'scale={W}:{H}','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
wr=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','25','-i','-','-i',src,'-map','0:v','-map','1:a','-c:v','libx264','-crf','14' if W<1000 else '16','-preset','veryfast','-pix_fmt','yuv420p','-c:a','copy',dst],stdin=subprocess.PIPE)
dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST)
SW,SH=270,480; gx,gy=np.meshgrid(np.arange(SW),np.arange(SH))
prev_g=None; prev_m=None; prev_src=None; i=0
while True:
    b=rd.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    f=np.frombuffer(b,np.uint8).reshape(H,W,3); t=i/25
    g=cv2.cvtColor(cv2.resize(f,(SW,SH),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY)
    sm_=sam_mask(i); i+=1
    if any(a<=t<e for a,e in OFF):
        wr.stdin.write(f.tobytes()); prev_g=g; prev_m=None; continue
    if sm_ is not None:
        m=cv2.resize(sm_.astype(np.float32),(SW,SH),interpolation=cv2.INTER_AREA); src_='sam'
    else:
        _,mm=beige(f,True,soft=True); m=cv2.resize(mm,(SW,SH),interpolation=cv2.INTER_AREA); src_='col'
    cut= prev_g is None or src_!=prev_src or np.abs(g.astype(np.float32)-prev_g).mean()>20
    if prev_m is not None and not cut:
        fl=dis.calc(g,prev_g,None)
        warped=cv2.remap(prev_m,(gx+fl[...,0]).astype(np.float32),(gy+fl[...,1]).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        m=0.35*m+0.65*warped
    prev_m=m; prev_g=g; prev_src=src_
    mm=cv2.GaussianBlur(cv2.resize(m,(W,H),interpolation=cv2.INTER_LINEAR),(0,0),1.2*W/540)
    # close the thin old-colour rim at the cloth's edge: grow 3 px, only onto cloth-coloured (not skin) pixels
    k=int(round(3*W/540))*2+1; grow=cv2.dilate(mm,np.ones((k,k),np.uint8))
    lb=cv2.cvtColor(cv2.GaussianBlur(f,(0,0),1.0*W/540),cv2.COLOR_BGR2LAB).astype(np.float32)
    C=np.hypot(lb[...,1]-128,lb[...,2]-128); hh=np.degrees(np.arctan2(lb[...,2]-128,lb[...,1]-128))
    ok=np.clip((hh-63.5)/1.5,0,1)*np.clip((C-14)/4,0,1)*np.clip((84*2.55-lb[...,0])/8,0,1)
    mm=np.maximum(mm,grow*cv2.GaussianBlur(ok,(0,0),1.0*W/540))
    wr.stdin.write(np.ascontiguousarray(_apply(f,mm[...,None],False)).tobytes())
wr.stdin.close(); wr.wait(); print('frames',i)
