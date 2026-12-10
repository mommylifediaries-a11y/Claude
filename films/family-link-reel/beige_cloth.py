import numpy as np, cv2
def sm(x): x=np.clip(x,0,1); return x*x*(3-2*x)
def beige(f, ret_mask=False, soft=False, near=False):
    s=cv2.cvtColor(cv2.GaussianBlur(f,(0,0),1.2),cv2.COLOR_BGR2LAB).astype(np.float32)
    a,b=s[...,1]-128,s[...,2]-128; C=np.hypot(a,b); hue=np.degrees(np.arctan2(b,a)); Ls=s[...,0]*100/255
    fab=sm((C-7)/5)*sm((hue-59)/2.5)*sm((90-hue)/3)*sm((C-10)/4+(85-hue)/4)*sm((84-Ls)/3)*sm((Ls-31)/4)
    skin=(sm((59-hue)/2.5)*sm((C-12)/6)>.5).astype(np.uint8)
    k=max(3,int(f.shape[0]/1920*15))|1
    skin=cv2.morphologyEx(skin,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k)))
    n_,lb_,st_,_=cv2.connectedComponentsWithStats(skin); big=np.zeros_like(skin); minA=3000*(f.shape[0]/1920)**2
    for i in range(1,n_):
        if st_[i,4]>minA: big[lb_==i]=1
    skin=cv2.GaussianBlur(big.astype(np.float32),(0,0),2*f.shape[0]/1920+.5)
    r=f.shape[0]/960
    if soft:   # motion-blurred whip frames: plain soft colour mask, no shapes
        sk=sm((59-hue)/3)*sm((C-12)/6)
        m=fab*(1-sk)*sm((C-5)/4)
        m=cv2.GaussianBlur(m,(0,0),2*r)[...,None]
        return _apply(f,m,ret_mask)
    e=lambda d: cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(max(3,int(d*r))|1,)*2)
    core=(fab>.35).astype(np.uint8)
    core=cv2.morphologyEx(core,cv2.MORPH_OPEN,e(7))           # drop thin lines (painting frames, edges)
    n_,lb_,st_,_=cv2.connectedComponentsWithStats(core); keep=np.zeros_like(core)
    for i in range(1,n_):
        if st_[i,4]>2500*r*r and st_[i,1]>0.06*f.shape[0]: keep[lb_==i]=1                    # only big fabric pieces
    keep=cv2.morphologyEx(keep,cv2.MORPH_CLOSE,e(29))           # fill holes/spots inside the cloth
    ff=keep.copy(); h_,w_=keep.shape; fm=np.zeros((h_+2,w_+2),np.uint8); cv2.floodFill(ff,fm,(0,0),1); keep=keep|(1-ff)
    region=cv2.dilate(keep,e(17)).astype(np.float32)
    m=np.maximum(keep.astype(np.float32), region*fab)*(1-skin)*sm((C-5)/4)   # never tint white sweater or captions
    if near:
        zone=cv2.GaussianBlur(cv2.dilate(keep,e(31)).astype(np.float32),(0,0),6*r)
        sk=sm((59-hue)/3)*sm((C-12)/6)
        m=np.maximum(m, zone*fab*(1-sk)*sm((C-5)/4))
        m=cv2.GaussianBlur(m,(0,0),2*r)[...,None]
        return _apply(f,m,ret_mask)
    m=cv2.GaussianBlur(m,(0,0),1.5*f.shape[0]/1920+.4)[...,None]
    return _apply(f,m,ret_mask)

def _apply(f,m,ret_mask):
    L=cv2.cvtColor(f,cv2.COLOR_BGR2LAB).astype(np.float32)
    l,A,B=L[...,0]*100/255,L[...,1]-128,L[...,2]-128; Cc=np.hypot(A,B); H=np.degrees(np.arctan2(B,A))
    l2=l*0.92+11; C2=np.clip(27+(Cc-35)*0.4,12,36); H2=np.radians(71+(H-66)*0.3)   # brownish beige, not grey
    o=np.dstack([l2*255/100,128+C2*np.cos(H2),128+C2*np.sin(H2)])
    out=L*(1-m)+o*m
    g=cv2.cvtColor(np.clip(out,0,255).astype(np.uint8),cv2.COLOR_LAB2BGR)
    return (g,m[...,0]) if ret_mask else g
