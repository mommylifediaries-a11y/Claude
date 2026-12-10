import numpy as np, cv2
def sm(x): x=np.clip(x,0,1); return x*x*(3-2*x)
def gate(f, dark_ok=False):
    s=cv2.cvtColor(cv2.GaussianBlur(f,(0,0),1.3*f.shape[0]/960),cv2.COLOR_BGR2LAB).astype(np.float32)
    a,b=s[...,1]-128,s[...,2]-128; C=np.hypot(a,b); hue=np.degrees(np.arctan2(b,a)); Ls=s[...,0]*100/255
    # cloth: orange-brown. skin (hue<63, colour<38) and grey hair (hue>80 or weak colour) stay out
    cloth=np.maximum(sm((hue-63.5)/1.5)*sm((C-14)/4), sm((C-40)/2)*sm((hue-59)/1.5))
    cloth*=sm((79-hue)/2)*sm((84-Ls)/3)*(sm((Ls-10)/4) if dark_ok else sm((Ls-31)/4))
    return cloth
def beige(f, ret_mask=False, soft=False, near=False):
    r=f.shape[0]/960
    g=gate(f)
    if not soft:
        e=lambda d: cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(max(3,int(d*r))|1,)*2)
        core=cv2.morphologyEx((g>.5).astype(np.uint8),cv2.MORPH_OPEN,e(7))
        n_,lb_,st_,_=cv2.connectedComponentsWithStats(core); keep=np.zeros_like(core)
        for i in range(1,n_):
            if st_[i,4]>2500*r*r and st_[i,1]>0.06*f.shape[0]: keep[lb_==i]=1
        zone=cv2.GaussianBlur(cv2.dilate(keep,e(41 if near else 25)).astype(np.float32),(0,0),5*r)
        # folds of the cloth look like skin colour; real skin is a big solid patch, folds are thin streaks
        s=cv2.cvtColor(cv2.GaussianBlur(f,(0,0),1.3*r),cv2.COLOR_BGR2LAB).astype(np.float32)
        a,b=s[...,1]-128,s[...,2]-128; C=np.hypot(a,b); hue=np.degrees(np.arctan2(b,a)); Ls=s[...,0]*100/255
        sk=((hue<63.5)&(C>18)&(Ls>25)).astype(np.uint8)
        sk=cv2.morphologyEx(sk,cv2.MORPH_OPEN,e(11))
        n3,lb3,st3,_=cv2.connectedComponentsWithStats(sk); skb=np.zeros_like(sk)
        for i in range(1,n3):
            if st3[i,4]>1500*r*r: skb[lb3==i]=1
        skin=cv2.GaussianBlur(cv2.dilate(skb,e(5)).astype(np.float32),(0,0),2*r)
        fold=sm((hue-59)/1.5)*sm((C-12)/4)*sm((79-hue)/2)*sm((Ls-10)/4)*(1-skin)
        g=np.maximum(g,gate(f,True))
        g=np.maximum(g,fold)*zone
        solid=np.maximum(keep,(g>.5).astype(np.uint8))
        solid=cv2.morphologyEx(solid,cv2.MORPH_OPEN,e(9))
        inner=cv2.GaussianBlur(cv2.erode(solid,e(9)).astype(np.float32),(0,0),3*r)
        g=np.maximum(g,inner*(1-skin))          # inside of the cloth is changed fully, no pixel-by-pixel switching
        # spots fully surrounded by cloth (shadowed folds) are cloth too; skin/hair always touch something else
        cl=cv2.morphologyEx(keep,cv2.MORPH_CLOSE,e(5))
        ff=cl.copy(); fm=np.zeros((cl.shape[0]+2,cl.shape[1]+2),np.uint8); cv2.floodFill(ff,fm,(0,0),1)
        holes=((1-ff)&(1-cl)).astype(np.uint8)
        n2,lb2,st2,_=cv2.connectedComponentsWithStats(holes); hk=np.zeros_like(holes)
        for i in range(1,n2):
            if st2[i,4]<6000*r*r: hk[lb2==i]=1          # small enclosed spots only
        g=np.maximum(g,cv2.GaussianBlur(cv2.dilate(hk,e(3)).astype(np.float32),(0,0),1.5*r))
    m=cv2.GaussianBlur(g,(0,0),1.0*r)
    return _apply(f,m[...,None],ret_mask)
def _apply(f,m,ret_mask):
    L=cv2.cvtColor(f,cv2.COLOR_BGR2LAB).astype(np.float32)
    l,A,B=L[...,0]*100/255,L[...,1]-128,L[...,2]-128; Cc=np.hypot(A,B); H=np.degrees(np.arctan2(B,A))
    l2=l*0.92+11; C2=np.clip(27+(Cc-35)*0.4,12,36); H2=np.radians(71+(H-66)*0.3)   # brownish beige
    o=np.dstack([l2*255/100,128+C2*np.cos(H2),128+C2*np.sin(H2)])
    m=m*sm((Cc-6)/4)[...,None]          # white captions / sweater never tinted
    out=L*(1-m)+o*m
    g=cv2.cvtColor(np.clip(out,0,255).astype(np.uint8),cv2.COLOR_LAB2BGR)
    return (g,m[...,0]) if ret_mask else g
