import sys, subprocess, numpy as np, cv2
M=np.load('/tmp/claude-0/s/069041852599/scratchpad/cl/M.npy'); src,dst=sys.argv[1],sys.argv[2]; W,H=1080,1920; sz=W*H*3
sm=lambda x:(lambda c:c*c*(3-2*c))(np.clip(x,0,1))
p=subprocess.Popen(['ffmpeg','-loglevel','error','-i',src,'-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
w=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','25','-i','-','-i',src,'-map','0:v','-map','1:a',
   '-c:v','libx264','-crf','14','-preset','veryfast','-pix_fmt','yuv420p','-c:a','copy',dst],stdin=subprocess.PIPE)
while True:
    b=p.stdout.read(sz)
    if len(b)<sz: break
    f=np.frombuffer(b,np.uint8).reshape(H,W,3)
    hb=cv2.cvtColor(cv2.GaussianBlur(f,(0,0),12),cv2.COLOR_BGR2HSV).astype(np.float32); Hh,Ss=hb[...,0],hb[...,1]
    mo=sm((Hh-8)/2)*sm((23-Hh)/3)*sm((Ss-85)/30)           # dupatta / suit
    mt=sm((Hh-78)/3)*sm((102-Hh)/3)*sm((Ss-70)/30)          # teal sofa
    lab=cv2.cvtColor(f,cv2.COLOR_BGR2LAB).astype(np.float32)
    L=lab[...,:1]/255; X=np.concatenate([L,L**2,L**3,lab[...,1:],np.ones_like(L)],2)
    out=X@M.astype(np.float32)
    out[...,2]+=float(sys.argv[3])*mo + float(sys.argv[4])*mt
    out[...,1]+=float(sys.argv[5])*mt
    out=np.clip(out,0,255).astype(np.uint8)
    w.stdin.write(cv2.cvtColor(out,cv2.COLOR_LAB2BGR).tobytes())
w.stdin.close(); w.wait()
