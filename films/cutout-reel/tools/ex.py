import cv2,sys
S=sys.argv[1]
F='family-link-reel/family-link-1080p.mp4';M='sugar-test-reel/raw/couple-1080p.mp4';G='gritzo-spread-reel/gritzo-spread-reel.mp4';I='id-fresh-batter-reel/previews/sfx-only-v45.mp4'
# name: file,time,x0,x1,y1
P=dict(b1=(F,49.55,0,1080,1700),b2=(F,49.8,0,1080,1500),b3=(F,50.05,0,1080,1440),b4=(F,52.4,0,1080,1440),b5=(F,53.3,0,1080,1440),b6=(F,56.05,0,1080,1470),b7=(F,57.05,0,1080,1920),b8=(F,57.4,0,1080,1470),b9=(F,58.3,0,1080,1480),b10=(F,58.9,0,1080,1480),
 f1=(G,1.6,0,1080,1780),f2=(G,3.2,0,1080,1780),f3=(G,4.0,0,1080,1780),
 m1=(M,50.75,0,1080,1850),m2=(M,52.15,0,1080,1850),m3=(M,61.45,0,1080,1850),m4=(M,62.9,0,1080,1850),m5=(M,64.3,0,1080,1850),m6=(M,55.0,0,1080,1850),
 g1=(I,3.85,0,1080,1560),g2=(I,17.3,0,1080,1400),g3=(I,8.85,0,1080,1400))
for n,(f,t,a,b,y1) in P.items():
    c=cv2.VideoCapture(f);best=None
    c.set(cv2.CAP_PROP_POS_MSEC,(t-.07)*1000)
    for k in range(5):
        ok,im=c.read()
        if not ok:break
        g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY)[200:1400];v=cv2.Laplacian(g,cv2.CV_64F).var()
        if best is None or v>best[0]:best=(v,im)
    cv2.imwrite(f'{S}/x/{n}.png',best[1][:y1,a:b]);print(n,round(best[0]))
