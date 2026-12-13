import cv2,numpy as np
S='/tmp/claude-0/s/682109485492/scratchpad'
im=cv2.imread(S+'/c/frames/0001.png'); g=im.mean(2)
x0,y0=200,400; sub=(g[y0:620,x0:600]>200).astype(np.uint8)
n,l,st,c=cv2.connectedComponentsWithStats(sub)
ids=sorted([i for i in range(1,n) if st[i][3]>70],key=lambda i:st[i][0])
masks=[]
for i in ids:
    m=np.zeros(g.shape,np.uint8); m[y0:620,x0:600][l==i]=1; masks.append(m)
allm=np.maximum.reduce(masks)
hole=cv2.dilate(allm,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(29,29)))
out=cv2.inpaint(im,hole*255,12,cv2.INPAINT_TELEA)
# smooth the filled area so no streaks
bl=cv2.GaussianBlur(out,(0,0),5); w=cv2.GaussianBlur(hole.astype(np.float32),(0,0),2)[...,None]
out=(out*(1-w)+bl*w); out=out+np.random.default_rng(3).normal(0,1.2,out.shape)*w
cv2.imwrite(S+'/c/plate2.png',np.clip(out,0,255).astype(np.uint8))
soft=[cv2.GaussianBlur(cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(17,17))).astype(np.float32),(0,0),3) for m in masks]
np.save(S+'/c/lettermasks.npy',np.clip(np.stack(soft)*1.3,0,1).astype(np.float32))
cv2.imwrite(S+'/c/pv2.jpg',np.hstack([im[380:660,150:650],np.clip(out,0,255).astype(np.uint8)[380:660,150:650]]))
np.save(S+'/c/holemask.npy',cv2.GaussianBlur(cv2.dilate(hole,np.ones((5,5),np.uint8)).astype(np.float32),(0,0),3))
