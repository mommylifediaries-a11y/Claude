import cv2,numpy as np,json,sys,subprocess
S='/tmp/claude-0/s/682109485492/scratchpad'; FPS=25
opt=int(sys.argv[1]); out=sys.argv[2]
st,dur={1:(0.11,0.85),2:(0.13,0.8),3:(0.14,0.55),4:(0.1,0.95)}[opt]
Hs=[np.array(h) for h in json.load(open(S+'/c/H.json'))]
sc=json.load(open(f'{S}/c/r{opt}/sched.json')); last=sc['last']; NR=len(sc['sched'])
plate=cv2.imread(S+'/c/plate2.png').astype(np.float32)/255; hm=np.load(S+'/c/holemask.npy'); LM=np.load(S+'/c/lettermasks.npy')
def ss(a,b,x): u=np.clip((x-a)/(b-a),0,1); return u*u*(3-2*u)
ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','720x1280','-r',str(FPS),'-i','-',
  '-i','/root/.claude/uploads/f33f5746-b107-592b-99e0-9f95cb05f5b6/69c2f7f4-686A1248.mp4','-map','0:v','-map','1:a',
  '-c:v','libx264','-crf','17','-preset','medium','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest',out],stdin=subprocess.PIPE)
halo=np.array([40,9,7],np.float32)/255  # BGR blue edge glow measured on the real letters
for i in range(393):
    t=i/FPS; fr=cv2.imread(f'{S}/c/frames/{i+1:04d}.png').astype(np.float32)/255; H=Hs[i]
    if i>=NR: ff.stdin.write((fr*255).astype(np.uint8).tobytes()); continue
    W=lambda a: cv2.warpPerspective(a,H,(720,1280),flags=cv2.INTER_LINEAR)
    wp=cv2.warpPerspective(plate,H,(720,1280),borderMode=cv2.BORDER_REPLICATE); whm=W(hm)[...,None]
    off=fr*(1-whm)+wp*whm
    M=np.max(np.stack([LM[k]*ss(0.3+k*st+dur-0.04,0.3+k*st+dur+0.12,t) for k in range(5)]),0)
    M=W(M)[...,None]; base=off*(1-M)+fr*M
    acc=None
    for s in range(5):
        r=cv2.imread(f'{S}/c/r{opt}/{i:04d}_{s}.png',cv2.IMREAD_UNCHANGED).astype(np.float32)/255
        r[...,:3]*=r[...,3:]; acc=r if acc is None else acc+r
    acc=cv2.resize(acc/5,(720,1280),interpolation=cv2.INTER_AREA)
    acc=cv2.GaussianBlur(W(acc),(0,0),0.7)
    lop=1-ss(last+0.02,last+0.3,t)
    a=acc[...,3:]*lop; o=base*(1-a)+acc[...,:3]*lop
    face=np.clip(acc[...,:3].min(2)-0.5,0,1)*2*lop  # bright faces only
    gl=(cv2.GaussianBlur(face,(0,0),2.5)*1.0+cv2.GaussianBlur(face,(0,0),8)*0.8)[...,None]*halo*3
    o=o+gl*(1-a)
    ff.stdin.write((np.clip(o,0,1)*255).astype(np.uint8).tobytes())
ff.stdin.close(); ff.wait()
