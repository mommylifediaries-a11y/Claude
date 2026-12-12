# Cinematic colour grades + depth (subject separation). f: float32 RGB 0-255. m: person mask 0-1 (same size) or None.
import numpy as np, cv2
def _curve(x,lift,gamma,gain):            # x 0-1
    return np.clip(lift+(gain-lift)*np.power(np.clip(x,0,1),gamma),0,1)
def _scurve(x,k):                          # soft film contrast
    return x+k*(x-.5)*(1-np.abs(2*x-1))*1.6 if k else x
def _sat(x,s):
    l=(x*np.array([.299,.587,.114])).sum(2,keepdims=True); return l+(x-l)*s
def _split(x,sh,hi):                       # split-tone: colour into shadows / highlights
    l=(x*np.array([.299,.587,.114])).sum(2,keepdims=True)
    return x+np.array(sh)*(1-l)**2+np.array(hi)*l**2
LOOKS={
 # name: (lift,gamma,gain, scurve, sat, shadow tint, highlight tint, bg darken, bg blur, vignette)
 'A Warm Film':   (.035,1.02,.985,.22,.92,(-.012,.004,.020),(.030,.012,-.022),.22,1.2,.18),
 'B Moody Cocoa': (.015,1.10,.965,.30,.88,(.010,-.004,-.012),(.026,.010,-.020),.38,1.8,.26),
 'C Soft Golden': (.025,.94,1.0, .14,.98,(.004,.000,-.006),(.040,.020,-.020),.16,1.0,.12),
}
def apply(f,m,look,s=1.0):
    lift,gamma,gain,k,sat,sh,hi,bgd,bgb,vig=LOOKS[look]
    x=f/255.
    if m is not None:
        mm=cv2.GaussianBlur(m.astype(np.float32),(0,0),12*s)[...,None]
        if bgb>0:
            bl=cv2.GaussianBlur(x,(0,0),bgb*2*s); x=x*mm+bl*(1-mm)
    x=_curve(x,lift,gamma,gain); x=_scurve(x,k); x=_split(x,sh,hi); x=_sat(x,sat)
    H,W=x.shape[:2]; yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    v=1-vig*np.clip(((xx-W/2)/(W*.75))**2+((yy-H*.42)/(H*.62))**2,0,1)
    x=x*v[...,None]
    if m is not None: x=x*(1-bgd*(1-mm))            # background a bit darker -> she stands out
    return np.clip(x*255,0,255)
