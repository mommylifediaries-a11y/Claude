import cv2,numpy as np
S='/tmp/claude-0/s/682109485492/scratchpad'
im=cv2.imread(S+'/frames/0001.png').astype(np.float32); H,W=im.shape[:2]
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
cx,cy,ax,ay=335,360,260,215
d=np.sqrt(((xx-cx)/ax)**2+((yy-cy)/ay)**2)
B,G,R=im[...,0],im[...,1],im[...,2]
sky=((B-R>18)|(im.max(2)<45)).astype(np.uint8)
sky[560:]=0
# fill letters/subline inside sky: close + fill holes
sky[525:,:300]=0; sky[560:,300:]=0
poly=np.zeros_like(sky); cv2.fillPoly(poly,[np.int32([(218,296),(434,356),(438,502),(224,442)])],1)
poly=cv2.dilate(poly,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(15,15)))
skyc=sky|poly
skyc=cv2.morphologyEx(skyc,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)))
# fit quadratic sky outside halo
sel=(sky>0)&(d>1.25)&(yy<620)
X=np.c_[np.ones(sel.sum()),xx[sel],yy[sel],xx[sel]**2,yy[sel]**2,xx[sel]*yy[sel]]
A=np.c_[np.ones(H*W),xx.ravel(),yy.ravel(),xx.ravel()**2,yy.ravel()**2,(xx*yy).ravel()]
fit=np.stack([(A@np.linalg.lstsq(X,im[...,c][sel],rcond=None)[0]).reshape(H,W) for c in range(3)],-1)
m=np.clip((1.35-d)/0.35,0,1)**1.5*skyc.astype(np.float32)
m=cv2.GaussianBlur(m,(0,0),4)
noise=np.random.default_rng(1).normal(0,1.2,im.shape).astype(np.float32)
plate=im*(1-m[...,None])+(fit+noise)*m[...,None]
# building pixels inside halo: take off some blue light
bl=np.clip((1.3-d)/0.4,0,1)*(1-skyc)
bl=cv2.GaussianBlur(bl.astype(np.float32),(0,0),6)
grey=plate.mean(2,keepdims=True)
plate=plate*(1-0.8*bl[...,None])+(grey*0.6)*(0.8*bl[...,None])
cv2.imwrite(S+'/plate.png',np.clip(plate,0,255).astype(np.uint8))
np.save(S+'/platemask.npy',np.clip(np.maximum(m,bl*0.5),0,1))
cv2.imwrite(S+'/b/plate_view.jpg',np.hstack([im[:700],plate[:700]]).astype(np.uint8))
