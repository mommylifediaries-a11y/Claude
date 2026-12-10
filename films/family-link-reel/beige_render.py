import sys, subprocess, numpy as np, cv2
sys.path.insert(0,'/tmp/claude-0/s/069041852599/scratchpad/bv')
from beigec import beige, _apply
src,dst,W,H=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
WHIP=[(2.56,3.04),(8.72,9.12),(11.16,11.56)]   # whip transitions only
OFF=[(7.04,8.24),(16.56,18.44),(46.24,99)]      # shots without Mummy ji
rd=subprocess.Popen(['ffmpeg','-loglevel','error','-i',src,'-vf',f'scale={W}:{H}','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
wr=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','25','-i','-','-i',src,'-map','0:v','-map','1:a','-c:v','libx264','-crf','14','-preset','veryfast','-pix_fmt','yuv420p','-c:a','copy',dst],stdin=subprocess.PIPE)
dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST)
SW,SH=270,480
prev_g=None; prev_m=None; i=0
while True:
    b=rd.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    f=np.frombuffer(b,np.uint8).reshape(H,W,3); t=i/25; i+=1
    g=cv2.cvtColor(cv2.resize(f,(SW,SH),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY)
    if any(a<=t<e for a,e in OFF):
        wr.stdin.write(f.tobytes()); prev_g=g; prev_m=None; continue
    lv=cv2.Laplacian(g,cv2.CV_32F).var(); whip=lv<450 and any(a<=t<e for a,e in WHIP); fb=lv<700 and not whip
    _,m=beige(f,True,soft=whip,near=fb)
    ms=cv2.resize(m,(SW,SH),interpolation=cv2.INTER_AREA)
    cut= prev_g is None or np.abs(g.astype(np.float32)-prev_g).mean()>20 or whip
    if prev_m is not None and not cut:
        fl=dis.calc(g,prev_g,None)                       # where each pixel was in the previous frame
        gx,gy=np.meshgrid(np.arange(SW),np.arange(SH))
        warped=cv2.remap(prev_m,(gx+fl[...,0]).astype(np.float32),(gy+fl[...,1]).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        ms=0.2*ms+0.8*warped                            # steady the mask over time, following motion
    prev_m=ms; prev_g=g
    mm=cv2.resize(ms,(W,H),interpolation=cv2.INTER_LINEAR)
    wr.stdin.write(np.ascontiguousarray(_apply(f,mm[...,None],False)).tobytes())
wr.stdin.close(); wr.wait(); print('frames',i)
