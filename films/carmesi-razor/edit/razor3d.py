# "3 Razors" shot (frames 1102-1119): lift the three razors out of her hand in 3D, focus on them.
import numpy as np, cv2, math
import captions as CAP
FIRST,LAST=1102,1119
def ease_back(p):
    p=min(1,max(0,p)); c1=1.8; c3=c1+1; return 1+c3*(p-1)**3+c1*(p-1)**2
_SESSION=None
def razor_mask(f,s):
    """hand + the three razors (cut-out model on a crop of her left hand), bottom edge feathered into the wrist"""
    global _SESSION
    from rembg import remove,new_session
    from PIL import Image
    if _SESSION is None: _SESSION=new_session('u2net')
    H,W=f.shape[:2]; x0,y0,x1,y1=0,int(420*s),int(560*s),min(H,int(1500*s))
    crop=Image.fromarray(np.clip(f[y0:y1,x0:x1],0,255).astype(np.uint8))
    m=np.asarray(remove(crop,session=_SESSION,only_mask=True)).astype(np.float32)/255
    fade=np.clip((np.arange(y1-y0)[::-1])/(0.18*(y1-y0)),0,1)[:,None]
    out=np.zeros((H,W),np.float32); out[y0:y1,x0:x1]=m*fade
    return cv2.GaussianBlur(out,(0,0),max(1,1.5*s))
def homography(x0,y0,x1,y1,px,py,sc,rz,ry,lift,s):
    f=1600*s; pts=[]; src=np.float32([[x0,y0],[x1,y0],[x1,y1],[x0,y1]])
    for x,y in src:
        X,Y=(x-px)*sc,(y-py)*sc
        X,Y=X*math.cos(rz)-Y*math.sin(rz),X*math.sin(rz)+Y*math.cos(rz)
        Z=X*math.sin(ry); X=X*math.cos(ry); k=f/(f+Z)
        pts.append([px+X*k,py+Y*k-lift])
    return cv2.getPerspectiveTransform(src,np.float32(pts))
def apply(buf,s):
    """buf: list of frames (float32 0-255) for FIRST..LAST at scale s (1.0 = 1080x1920)"""
    H,W=buf[0].shape[:2]
    # only this shot: stop at the cut into the next shot
    end=len(buf)
    for j in range(len(buf)-1,0,-1):
        if np.abs(buf[j][::8,::8]-buf[j-1][::8,::8]).mean()>40: end=j
    masks=[razor_mask(f,s) for f in buf[:end]]
    u=np.max(masks,0)>.5; ys,xs=np.nonzero(u)
    x0,x1,y0,y1=xs.min(),xs.max(),ys.min(),ys.max(); px,py=(x0+x1)/2,y0+(y1-y0)*.72   # pivot: her fist
    n=len(buf)
    for i,f in enumerate(buf[:end]):
        p=ease_back(i/6); q=min(1,i/6)
        sc=1+.13*p; rz=math.radians(-5*p); ry=math.radians(-20*p)
        lift=((4*math.sin((i-6)*.9)) if i>6 else 0)*s
        Hm=homography(x0,y0,x1,y1,px,py,sc,rz,ry,lift,s)
        m=masks[i]; src=f.astype(np.float32)
        lay=cv2.warpPerspective(src,Hm,(W,H),flags=cv2.INTER_LINEAR)
        al=cv2.warpPerspective(m,Hm,(W,H),flags=cv2.INTER_LINEAR)[...,None]
        # background: soft focus + gentle dim, captions kept sharp
        bg=cv2.GaussianBlur(src,(0,0),max(.1,7*s*q))*(1-.28*q)
        cap=cv2.dilate(CAP.caption_mask(np.clip(src,0,255).astype(np.uint8),s).astype(np.uint8),np.ones((max(3,int(9*s))|1,)*2,np.uint8))
        cap=cv2.GaussianBlur(cap.astype(np.float32),(0,0),max(1,3*s))[...,None]
        # contact shadow
        sh=cv2.GaussianBlur(al[...,0],(0,0),16*s); M=np.float32([[1,0,20*s],[0,1,30*s]]); sh=cv2.warpAffine(sh,M,(W,H))[...,None]
        bg=bg*(1-.45*q*sh)
        out=bg*(1-al)+lay*al
        # shine sweep across the razors
        if 6<=i<=15:
            t=(i-6)/9; yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
            d=(xx-x0)*.7+(yy-y0)*.35; span=(x1-x0)*.7+(y1-y0)*.35
            band=np.exp(-((d-(-.2+1.4*t)*span)/(28*s))**2)[...,None]
            out=out+(255-out)*band*al*.65
        out=out*(1-cap)+src*cap                      # caption always sharp and on top
        buf[i]=np.clip(out,0,255)
