import cv2,numpy as np,json,sys,subprocess
S='/tmp/claude-0/s/682109485492/scratchpad'
opt=int(sys.argv[1]); out=sys.argv[2]; dur=float(sys.argv[3]) if len(sys.argv)>3 else 4.5
Hs=[np.array(h) for h in json.load(open(S+'/c/H.json'))]
sc=json.load(open(f'{S}/c/r{opt}/sched.json')); last=sc['last']; P={d['f']:d['power'] for d in sc['sched']}; NR=len(sc['sched'])
plate=cv2.imread(S+'/c/plate.png').astype(np.float32)/255; pm=np.load(S+'/c/platemask.npy').astype(np.float32)
Ton=last+0.12; Tfull=Ton+0.42
ss=lambda a,b,x: np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
nfr=min(393,int(dur*25))
ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','720x1280','-r','25','-i','-',
  '-i','/root/.claude/uploads/f33f5746-b107-592b-99e0-9f95cb05f5b6/69c2f7f4-686A1248.mp4','-map','0:v','-map','1:a','-t',str(nfr/25),
  '-c:v','libx264','-crf','17','-preset','medium','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k',out],stdin=subprocess.PIPE)
tint=np.array([1.0,0.62,0.32],np.float32)  # BGR blue-white
for i in range(nfr):
    t=i/25; fr=cv2.imread(f'{S}/c/frames/{i+1:04d}.png').astype(np.float32)/255; H=Hs[i]
    if i>=NR: ff.stdin.write(fr.mul if False else (fr*255).astype(np.uint8).tobytes()); continue
    # sign-off base
    wp=cv2.warpPerspective(plate,H,(720,1280),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    wm=cv2.warpPerspective(pm,H,(720,1280))[...,None]
    off=fr*(1-wm)+wp*wm
    pw=P.get(i,1.0); wreal=pw if t<Tfull else 1.0
    base=off*(1-wreal)+fr*wreal
    # letters
    acc=None
    for s in range(5):
        r=cv2.imread(f'{S}/c/r{opt}/{i:04d}_{s}.png',cv2.IMREAD_UNCHANGED).astype(np.float32)/255
        r[...,:3]*=r[...,3:]; acc=r if acc is None else acc+r
    acc/=5; acc=cv2.resize(acc,(720,1280),interpolation=cv2.INTER_AREA)
    acc=cv2.warpPerspective(acc,H,(720,1280),flags=cv2.INTER_LINEAR)
    lop=1-ss(Tfull,Tfull+0.35,t)
    a=acc[...,3:]*lop; rgb=acc[...,:3]*lop
    o=base*(1-a)+rgb
    lum=np.clip(acc[...,:3].max(2)-0.8,0,1)*5*lop
    g=(cv2.GaussianBlur(lum,(0,0),5)*0.6+cv2.GaussianBlur(lum,(0,0),22)*0.9)[...,None]*tint
    o=1-(1-o)*(1-np.clip(g,0,1))
    ff.stdin.write((np.clip(o,0,1)*255).astype(np.uint8).tobytes())
ff.stdin.close(); ff.wait()
