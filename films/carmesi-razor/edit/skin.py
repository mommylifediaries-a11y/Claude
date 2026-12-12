# Gentle skin smoothing: softens pores on skin only; eyes, brows, lips, hair, captions and the jaw/chin boxes untouched.
import numpy as np, cv2
def skin_mask(f,s):
    u8=np.clip(f,0,255).astype(np.uint8); ycc=cv2.cvtColor(u8,cv2.COLOR_RGB2YCrCb)
    Y,Cr,Cb=ycc[...,0].astype(np.float32),ycc[...,1].astype(np.float32),ycc[...,2].astype(np.float32)
    m=((Cr>133)&(Cr<172)&(Cb>80)&(Cb<128)&(Y>55)).astype(np.uint8)
    k=max(3,int(9*s))|1
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((k,k),np.uint8))
    # keep dark features (brows, lashes, hair strands, nostrils) out of the mask
    g=cv2.cvtColor(u8,cv2.COLOR_RGB2GRAY).astype(np.float32)
    bh=cv2.morphologyEx(g,cv2.MORPH_BLACKHAT,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(max(5,int(15*s))|1,)*2))
    feat=cv2.dilate((bh>28).astype(np.uint8),np.ones((3,3),np.uint8))
    m=m*(1-feat)
    return cv2.GaussianBlur(m.astype(np.float32),(0,0),max(1,3*s))
_PREV=None
def smooth(f,s,strength=.65,keep=None):
    if s>1.2:                     # 4K: work at 1080 and add back the pore-softening only (fast)
        sm=cv2.resize(f,(f.shape[1]//2,f.shape[0]//2),interpolation=cv2.INTER_AREA)
        d=smooth(sm,s/2,strength,None)-sm
        return f+cv2.resize(d,(f.shape[1],f.shape[0]),interpolation=cv2.INTER_CUBIC)
    """f float32 0-255 RGB at scale s (1.0=1080 wide). keep: optional float mask (1 = leave untouched)."""
    u8=np.clip(f,0,255).astype(np.uint8)
    d=max(5,int(11*s))|1
    sm=cv2.bilateralFilter(u8,d,22,6*s+2).astype(np.float32)
    sm=cv2.bilateralFilter(np.clip(sm,0,255).astype(np.uint8),d,16,6*s+2).astype(np.float32)
    fine=f-cv2.GaussianBlur(f,(0,0),max(.6,1.0*s))            # keep the finest texture so skin still looks real
    out=sm+.35*fine
    global _PREV
    m=skin_mask(f,s)
    if _PREV is not None and _PREV.shape==m.shape and np.abs(_PREV-m).mean()<.08: m=.75*_PREV+.25*m   # steady from frame to frame
    _PREV=m; m=m*strength
    if keep is not None: m=m*(1-keep)
    return f*(1-m[...,None])+out*m[...,None]
