# Move the burned-in captions down into Instagram's safe area.
# Per frame: find the caption pixels (mint script + white sans) in the top band, fill the background
# behind them (inpaint), work out each pixel's text opacity against that background, and paste the
# same text lower. Typing and fades survive because opacity comes from the original pixels.
import numpy as np, cv2
MINT=np.array([168,216,195],np.float32); WHITE=np.array([250,248,245],np.float32)
def caption_mask(rgb,s):
    """rgb uint8 HxWx3 at scale s (1.0 = 1080x1920). Returns bool mask of caption strokes."""
    H=rgb.shape[0]; band=int(500*s)
    a=rgb[:band].astype(np.int16); r,g,b=a[...,0],a[...,1],a[...,2]
    mint=(g-r>28)&(g>95)&(b>r)
    mx=a.max(2); mn=a.min(2)
    white=(mn>175)&(mx-mn<35)
    # drop big bright blobs (pack, sweater, highlights): text strokes are thin
    k=max(3,int(15*s))|1
    big=cv2.morphologyEx(white.astype(np.uint8),cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k)))>0
    white&=~cv2.dilate(big.astype(np.uint8),np.ones((k,k),np.uint8)).astype(bool)
    m=np.zeros(rgb.shape[:2],bool); m[:band]=mint|white
    return m
def move_captions(rgb,s,dy):
    m=caption_mask(rgb,s)
    if m.sum()<20*s*s: return rgb
    grow=cv2.dilate(m.astype(np.uint8),np.ones((max(3,int(7*s))|1,)*2,np.uint8))
    bg=cv2.inpaint(rgb,grow,max(3,int(6*s)),cv2.INPAINT_TELEA)
    I=rgb.astype(np.float32); B=bg.astype(np.float32)
    best_a=np.zeros(m.shape,np.float32); col=np.zeros_like(I)
    for T in (MINT,WHITE):
        d=T-B; al=np.clip(((I-B)*d).sum(2)/np.maximum((d*d).sum(2),1),0,1)
        err=np.abs(B+al[...,None]*d-I).sum(2)
        pick=(al>best_a)&(err<60)
        best_a=np.where(pick,al,best_a); col[pick]=T
    best_a*=grow>0
    sh=int(round(dy*s))
    A=np.zeros_like(best_a); C=np.zeros_like(col)
    A[sh:]=best_a[:-sh]; C[sh:]=col[:-sh]
    out=B*(1-A[...,None])+C*A[...,None]
    return np.clip(out,0,255).astype(np.uint8)
