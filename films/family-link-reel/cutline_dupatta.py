# stage A (colour map) + dupatta: match its full spread of lightness, colour strength and hue to the final reel
import sys, subprocess, numpy as np, cv2
QM=np.load('/tmp/claude-0/s/069041852599/scratchpad/cl/qmap.npy'); src,dst=sys.argv[1],sys.argv[2]; W,H=1080,1920; sz=W*H*3
sm=lambda x:(lambda c:c*c*(3-2*c))(np.clip(x,0,1))
p=subprocess.Popen(['ffmpeg','-loglevel','error','-i',src,'-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
w=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','25','-i','-','-i',src,'-map','0:v','-map','1:a',
   '-c:v','libx264','-crf','14','-preset','veryfast','-pix_fmt','yuv420p','-c:a','copy',dst],stdin=subprocess.PIPE)
while True:
    b=p.stdout.read(sz)
    if len(b)<sz: break
    f=np.frombuffer(b,np.uint8).reshape(H,W,3)
    hb=cv2.cvtColor(cv2.GaussianBlur(f,(0,0),3),cv2.COLOR_BGR2HSV).astype(np.float32)
    m=sm((hb[...,0]-5)/2)*sm((25-hb[...,0])/2)*sm((hb[...,1]-60)/25)*sm((hb[...,2]-40)/20)
    m[:700]*=0; m=cv2.GaussianBlur(m,(0,0),4)
    lab=cv2.cvtColor(f,cv2.COLOR_BGR2LAB).astype(np.float32)-[0,128,128]
    L=lab[...,0]; C=np.hypot(lab[...,1],lab[...,2]); h=np.degrees(np.arctan2(lab[...,2],lab[...,1]))
    L2=np.interp(L,QM[0,0],QM[0,1]); C2=np.interp(C,QM[1,0],QM[1,1]); h2=np.interp(h,QM[2,0],QM[2,1])
    L2=L+(L2-L)*m; C2=C+(C2-C)*m; h2=h+(h2-h)*m
    out=np.dstack([L2,C2*np.cos(np.radians(h2)),C2*np.sin(np.radians(h2))])+[0,128,128]
    w.stdin.write(cv2.cvtColor(np.clip(out,0,255).astype(np.uint8),cv2.COLOR_LAB2BGR).tobytes())
w.stdin.close(); w.wait()
