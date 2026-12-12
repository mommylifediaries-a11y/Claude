# Person mask for every frame (270x480), saved as one .npy for the relight pass.
import numpy as np, subprocess, sys, os, time
from rembg import remove, new_session
from PIL import Image
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC=os.path.join(ROOT,'source','carmesi-reference-1080p.mp4'); OUT=os.path.join(ROOT,'out','masks.npy')
w,h=270,480
p=subprocess.Popen(['/usr/local/bin/ffmpeg','-v','error','-i',SRC,'-vf',f'scale={w*2}:{h*2}','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
s=new_session('u2net_human_seg'); masks=[]; t0=time.time()
lim=int(sys.argv[1]) if len(sys.argv)>1 else 10**9
while len(masks)<lim:
    b=p.stdout.read(w*2*h*2*3)
    if len(b)<w*2*h*2*3: break
    im=Image.frombuffer('RGB',(w*2,h*2),b)
    m=remove(im,session=s,only_mask=True).resize((w,h),Image.BILINEAR)
    masks.append(np.asarray(m,np.uint8))
    if len(masks)%100==0: print(len(masks),round(time.time()-t0),flush=True)
np.save(OUT,np.stack(masks)); print('done',len(masks),round(time.time()-t0))
