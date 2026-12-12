# Cinematic colour grades + depth (subject separation). f: float32 RGB 0-255. m: person mask 0-1 (same size) or None.
import numpy as np, cv2
def _curve(x,lift,gamma,gain):            # x 0-1
    return np.clip(lift+(gain-lift)*(np.power(np.clip(x,0,1),gamma) if gamma!=1 else x),0,1).astype(np.float32)
def _scurve(x,k):                          # soft film contrast
    return x+k*(x-.5)*(1-np.abs(2*x-1))*1.6 if k else x
def _sat(x,s):
    l=(x*np.array([.299,.587,.114],np.float32)).sum(-1,keepdims=True); return l+(x-l)*s
def _split(x,sh,hi):                       # split-tone: colour into shadows / highlights
    l=(x*np.array([.299,.587,.114],np.float32)).sum(-1,keepdims=True)
    return x+np.array(sh,np.float32)*(1-l)**2+np.array(hi,np.float32)*l**2
LOOKS={
 # name: (lift,gamma,gain, scurve, sat, shadow tint, highlight tint, bg darken, bg blur, vignette)
 'A Warm Film':   (.035,1.02,.985,.22,.92,(-.012,.004,.020),(.030,.012,-.022),.28,1.3,.18),
 'B Moody Cocoa': (.015,1.10,.965,.30,.88,(.010,-.004,-.012),(.026,.010,-.020),.38,1.8,.26),
 'C Soft Golden': (.025,.94,1.0, .14,.98,(.004,.000,-.006),(.040,.020,-.020),.16,1.0,.12),
}
_VIG={}
def _vignette(H,W,vig):
    k=(H,W,vig)
    if k not in _VIG:
        yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
        _VIG[k]=(1-vig*np.clip(((xx-W/2)/(W*.75))**2+((yy-H*.42)/(H*.62))**2,0,1)).astype(np.float32)[...,None]
    return _VIG[k]
_LUT={}
def _tone_lut(look):
    # colour/tone part of the look as a 128-level 3D table (fast on 4K frames)
    if look not in _LUT:
        lift,gamma,gain,k,sat,sh,hi=LOOKS[look][:7]
        v=(np.arange(128,dtype=np.float32)*2+1)/255
        r,g,b=np.meshgrid(v,v,v,indexing='ij'); x=np.stack([r,g,b],-1)
        x=_curve(x,lift,gamma,gain); x=_scurve(x,k); x=_split(x,sh,hi); x=_sat(x,sat)
        _LUT[look]=np.clip(x*255,0,255).astype(np.float32).reshape(-1,3)
    return _LUT[look]
def apply(f,m,look,s=1.0):
    lift,gamma,gain,k,sat,sh,hi,bgd,bgb,vig=LOOKS[look]
    x=(f/255.).astype(np.float32)
    if m is not None:
        mm=cv2.resize(cv2.GaussianBlur(cv2.resize(m.astype(np.float32),(m.shape[1]//4,m.shape[0]//4)),(0,0),3*s),(m.shape[1],m.shape[0]))[...,None]
        if bgb>0:
            sm_=cv2.resize(x,(x.shape[1]//4,x.shape[0]//4),interpolation=cv2.INTER_AREA)
            bl=cv2.resize(cv2.GaussianBlur(sm_,(0,0),bgb*s/2),(x.shape[1],x.shape[0]),interpolation=cv2.INTER_LINEAR); x=x*mm+bl*(1-mm)
    u=np.clip(x*255,0,255).astype(np.uint16)>>1
    x=_tone_lut(look)[(u[...,0].astype(np.int32)<<14)|(u[...,1].astype(np.int32)<<7)|u[...,2]]/255
    x=x*_vignette(x.shape[0],x.shape[1],vig)
    if m is not None: x=x*(1-bgd*(1-mm))            # background a bit darker -> she stands out
    return np.clip(x*255,0,255)
