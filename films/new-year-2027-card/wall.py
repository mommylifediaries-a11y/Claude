from PIL import Image,ImageDraw,ImageFilter
import numpy as np,random
R=random.Random(9);W,H=1500,1800
y,x=np.mgrid[0:H,0:W];d=np.clip(np.hypot((x-W/2)/W*1.25,(y-H*.45)/H*1.25)/.85,0,1)[...,None]
a=np.array([150,14,44])*(1-d)+np.array([58,3,20])*d
im=Image.fromarray(a.astype('uint8')).convert('RGB')
for blur,n,r0,r1,al in[(10,26,30,75,60),(4,40,10,30,75),(1,700,1,3,170)]:
    l=Image.new('RGBA',(W,H),(255,190,90,0));q=ImageDraw.Draw(l)
    for _ in range(n):
        X=R.uniform(0,W);Y=R.uniform(0,H)
        if blur>1 and 330<X<1170 and Y>620:continue
        r=R.uniform(r0,r1);q.ellipse((X-r,Y-r,X+r,Y+r),fill=(255,R.randint(170,225),R.randint(90,150),R.randint(al//3,al)))
    l=l.filter(ImageFilter.GaussianBlur(blur if blur>1 else .6));im.paste(l,(0,0),l)
im.save('wall.png')
