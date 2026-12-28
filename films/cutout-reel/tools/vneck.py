import cv2,numpy as np
V={'b6':((232,405),(303,491),(356,405),428),'b8':((240,412),(308,502),(362,412),430),'b9':((232,398),(290,470),(336,398),424),'b10':((240,398),(304,470),(348,398),424)}
rng=np.random.default_rng(1)
for n,(a,t,b,y) in V.items():
    p=f'public/me/{n}.png';im=cv2.imread(p,-1);k=1080/560;c=im[...,:3].astype(np.float32);H,W=c.shape[:2]
    pts=np.array([a,t,b],float)*k; y0=int(y*k); yT=int(t[1]*k)+16
    poly=np.zeros((H,W),np.uint8);cv2.fillPoly(poly,[pts.astype(np.int32)],255);ins=cv2.GaussianBlur(poly,(0,0),1.6).astype(np.float32)[...,None]/255
    hs=cv2.cvtColor(im[...,:3],cv2.COLOR_BGR2HSV);skin=((hs[...,0]<28)|(hs[...,0]>165)|(hs[...,1]<60))
    fab=np.roll(c,-190,0)
    ref=(poly>0)&(np.arange(H)[:,None]>y0-34)&(np.arange(H)[:,None]<y0-6)&skin; col=np.median(c[ref],0)
    sk=np.ones_like(c)*col; g=np.clip((np.arange(H)-y0)/(yT-y0),0,1)[:,None,None]; sk=sk*(1-.10*g)+rng.normal(0,2,(H,W,1))
    # cloth outside the V, wherever stray skin colour is left in the band; skin inside
    zone=np.zeros((H,W),np.float32);x0,x1=int((a[0]-28)*k),int((b[0]+28)*k);zone[y0:yT+20,x0:x1]=1;zone=cv2.GaussianBlur(zone,(0,0),5)[...,None]
    stray=cv2.GaussianBlur(cv2.dilate((skin&(poly==0)).astype(np.uint8)*255,np.ones((9,9))),(0,0),2).astype(np.float32)[...,None]/255
    out=(c*(1-stray)+fab*stray)*(1-ins)+sk*ins
    im[...,:3]=np.clip(c*(1-zone)+out*zone,0,255);cv2.imwrite(p,im,[cv2.IMWRITE_PNG_COMPRESSION,9])
