import cv2,numpy as np,glob,os,sys,json
S,out=sys.argv[1:3];os.makedirs(out,exist_ok=True)
A={}
for p in sorted(glob.glob(S+'/m/*.png')):
    n=os.path.basename(p)[:-4];im=cv2.imread(p,-1);a=im[...,3].copy()
    k,l,st,c=cv2.connectedComponentsWithStats((a>60).astype(np.uint8));b=1+np.argmax(st[1:,4])
    keep=cv2.dilate((l==b).astype(np.uint8),np.ones((9,9)));a[keep==0]=0
    # soft edge drawn in by a pixel so no old wall colour shows
    a=np.clip((a.astype(np.float32)-70)*255/170,0,255).astype(np.uint8);im[...,3]=a
    ys,xs=np.where(a>40);y0,y1,x0,x1=ys.min(),ys.max(),xs.min(),xs.max();im=im[y0:y1-3,x0:x1+1]
    h,w=im.shape[:2];r=im[25:70,:,3];hx=np.where(r>60)[1].mean()
    cv2.imwrite(f'{out}/{n}.png',im,[cv2.IMWRITE_PNG_COMPRESSION,9]);A[n]=[w,h,int(hx),int(x0==0),int(x1>=1078)]
print(json.dumps(A))
