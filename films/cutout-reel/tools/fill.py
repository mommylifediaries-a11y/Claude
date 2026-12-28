import cv2,sys,numpy as np
sys.argv=[sys.argv[0],sys.argv[1]];S=sys.argv[1]
src=open(S+'/ex2.py').read().split("for n,t,a,b in")[0];sys.path.insert(0,S);exec(src)
for n,t,a,b in [('b6',56.05,1420,1540),('b8',57.45,1430,1640),('b9',58.3,1430,1640),('b10',58.9,1430,1640)]:
    im=best(F,t);hs=cv2.cvtColor(im,cv2.COLOR_BGR2HSV);m=((hs[...,2]>135)&(hs[...,1]<85)).astype(np.uint8)*255
    m[:a]=0;m[b:]=0;m[:,:200]=0;m[:,860:]=0
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3)));m=cv2.dilate(m,np.ones((19,19)))
    ip=cv2.inpaint(im,m,5,cv2.INPAINT_NS);sh=230 if b>1600 else 150
    fab=np.roll(im,-sh,0).astype(np.float32)
    # match the cloth's light to the cloth just around the text
    ih=cv2.cvtColor(cv2.GaussianBlur(ip,(0,0),6),cv2.COLOR_BGR2HSV);skin=(ih[...,0]<30)|(ih[...,0]>160)
    around=(cv2.dilate(m,np.ones((61,61)))>0)&(m==0)&~skin
    fab*=im[around].mean(0)/np.maximum(fab[around].mean(0),1)
    out=np.where(skin[...,None],ip,np.clip(fab,0,255)).astype(np.float32)
    w=cv2.GaussianBlur(m,(0,0),3).astype(np.float32)[...,None]/255;w=np.clip(w*1.6,0,1)
    im=(im*(1-w)+out*w).astype(np.uint8);cv2.imwrite(f'{S}/x/{n}.png',im[:1860])
    al=cv2.imread(f'{S}/m/{n}.png',-1);al[...,:3]=im[:al.shape[0]];cv2.imwrite(f'{S}/m/{n}.png',al)
