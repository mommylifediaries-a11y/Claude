import cv2,numpy as np
S='/tmp/claude-0/s/682109485492/scratchpad'
im=cv2.imread(S+'/c/frames/0001.png'); H,W=im.shape[:2]; f=im.astype(np.float32)
g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY)
poly=np.zeros((H,W),np.uint8); cv2.fillPoly(poly,[np.int32([(188,395),(568,478),(574,660),(190,570)])],1)
hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV)
bright=((g>110)|((hsv[...,1]>120)&(hsv[...,2]>120)))
bl=cv2.dilate((bright&(poly>0)).astype(np.uint8),np.ones((9,9),np.uint8))
blue=(f[...,0]-f[...,2]>12)
panel=((blue|(bl>0))&(poly>0)).astype(np.uint8)
panel=cv2.morphologyEx(panel,cv2.MORPH_CLOSE,np.ones((7,7),np.uint8))
samp=(panel>0)&(cv2.dilate(bl,np.ones((25,25),np.uint8))==0)
col=np.median(f[samp],0)*0.7; print('panel col',col)
yy,xx=np.mgrid[0:H,0:W]
fill=np.ones_like(f)*col; fill*= (1+0.08*((xx-380)/200.0))[...,None]  # gentle gradient
fill+=np.random.default_rng(2).normal(0,1.0,f.shape)
m=cv2.GaussianBlur(panel.astype(np.float32),(0,0),1.5)
# sky glow around the panel: darken a bit
halo=cv2.GaussianBlur(poly.astype(np.float32),(0,0),26)*(g<70)*(1-m)
out=f*(1-m[...,None])+fill*m[...,None]; out=out*(1-0.6*halo[...,None])
cv2.imwrite(S+'/c/plate.png',np.clip(out,0,255).astype(np.uint8)); np.save(S+'/c/platemask.npy',np.clip(np.maximum(m,halo*0.6),0,1).astype(np.float32))
cv2.imwrite(S+'/c/pv.jpg',np.hstack([im[350:700],np.clip(out,0,255).astype(np.uint8)[350:700]]))
