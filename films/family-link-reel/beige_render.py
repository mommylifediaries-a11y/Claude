import sys, subprocess, numpy as np, cv2
sys.path.insert(0,'/tmp/claude-0/s/069041852599/scratchpad/bv')
from beigec import beige
src,dst,W,H=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
WHIP=[(2.56,3.04),(8.72,9.12),(11.16,11.56)]   # whip transitions only
OFF=[(7.04,8.24),(16.56,18.44),(46.24,99)]          # shots without Mummy ji (B-roll, your solo ending)
rd=subprocess.Popen(['ffmpeg','-loglevel','error','-i',src,'-vf',f'scale={W}:{H}','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
wr=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','25','-i','-','-i',src,'-map','0:v','-map','1:a','-c:v','libx264','-crf','18','-preset','veryfast','-pix_fmt','yuv420p','-c:a','copy',dst],stdin=subprocess.PIPE)
i=0
while True:
    b=rd.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    f=np.frombuffer(b,np.uint8).reshape(H,W,3); t=i/25
    g=cv2.cvtColor(cv2.resize(f,(270,480),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY)
    lv=cv2.Laplacian(g,cv2.CV_32F).var(); whip=lv<450 and any(a<=t<e for a,e in WHIP); fb=lv<700 and not whip
    out=f if any(a<=t<e for a,e in OFF) else beige(f,soft=whip,near=fb)
    wr.stdin.write(np.ascontiguousarray(out).tobytes()); i+=1
wr.stdin.close(); wr.wait(); print('frames',i)
