import cv2,sys,numpy as np
S=sys.argv[1];F='family-link-reel/family-link-1080p.mp4';G='gritzo-spread-reel/gritzo-spread-reel.mp4'
def best(f,t):
    c=cv2.VideoCapture(f);c.set(cv2.CAP_PROP_POS_MSEC,(t-.07)*1000);b=None
    for k in range(5):
        ok,im=c.read();im=cv2.resize(im,(1080,1920),interpolation=cv2.INTER_AREA);v=cv2.Laplacian(im[200:1400],cv2.CV_64F).var()
        if b is None or v>b[0]:b=(v,im)
    return b[1]
for n,t,a,b in [('b6',56.05,1420,1540),('b7',57.18,0,0),('b8',57.45,1430,1640),('b9',58.3,1430,1640),('b10',58.9,1430,1640)]:
    im=best(F,t)
    if b:
        hs=cv2.cvtColor(im,cv2.COLOR_BGR2HSV);m=((hs[...,2]>150)&(hs[...,1]<70)).astype(np.uint8)*255
        m[:a]=0;m[b:]=0;m[:,:200]=0;m[:,860:]=0;m=cv2.dilate(m,np.ones((13,13)));im=cv2.inpaint(im,m,7,cv2.INPAINT_TELEA)
    cv2.imwrite(f'{S}/x/{n}.png',im[:1860])
for n,t in [('f1',1.6),('f2',3.2),('f3',4.0),('f4',1.2)]: cv2.imwrite(f'{S}/x/{n}.png',best(G,t)[:1700])
