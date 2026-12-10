# Fit a colour map (Lab, affine) from the short's wide shot to the final reel's wide shot, region by region.
import subprocess, numpy as np, cv2, json, sys
S='/tmp/claude-0/s/069041852599/scratchpad'
def fr(p,t):
    r=subprocess.run(['ffmpeg','-loglevel','error','-ss',str(t),'-i',p,'-frames:v','1','-vf','scale=540:960','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout
    return np.frombuffer(r,np.uint8).reshape(960,540,3)
def regions(f):
    hsv=cv2.cvtColor(cv2.GaussianBlur(f,(0,0),2),cv2.COLOR_BGR2HSV).astype(int); H,Sa,V=hsv[...,0],hsv[...,1],hsv[...,2]
    yy=np.arange(960)[:,None]
    return {'dupatta':(H>=8)&(H<=22)&(Sa>90)&(V>70)&(yy>320),
            'sofa':(H>=80)&(H<=100)&(Sa>80)&(yy>320),
            'wall':(Sa<60)&(V>170)&(yy<320)&(yy>40),
            'white':(Sa<40)&(V>200)&(yy>380),
            'dress':(H>=100)&(H<=125)&(Sa>30)&(Sa<140)&(V>40)&(V<170)&(yy>380),
            'plant':(H>=30)&(H<=60)&(Sa>80)&(yy>700),
            'dark':(V<45)&(yy>320)}
P=[];Q=[]
for ts,tr in ((0.3,0.3),(1.0,1.0),(1.8,2.0)):
    a=fr(sys.argv[1],ts); b=fr(sys.argv[2],tr)
    la=cv2.cvtColor(a,cv2.COLOR_BGR2LAB).astype(float); lb=cv2.cvtColor(b,cv2.COLOR_BGR2LAB).astype(float)
    ra,rb=regions(a),regions(b)
    for k in ra:
        if ra[k].sum()>800 and rb[k].sum()>800:
            for q in (25,50,75):
                P.append(np.percentile(la[ra[k]],q,axis=0)); Q.append(np.percentile(lb[rb[k]],q,axis=0))
P=np.array(P);Q=np.array(Q)
X=np.hstack([P,np.ones((len(P),1))]); M,_,_,_=np.linalg.lstsq(X,Q,rcond=None)
err=np.abs(X@M-Q).mean(0); print('pairs',len(P),'fit error L,a,b',err.round(2))
np.save(S+'/cl/M.npy',M)
