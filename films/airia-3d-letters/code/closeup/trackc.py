import cv2,numpy as np,glob,json
S='/tmp/claude-0/s/682109485492/scratchpad'
fs=sorted(glob.glob(S+'/c/frames/*.png'))
sift=cv2.SIFT_create(4000)
def kp(i):
    g=cv2.cvtColor(cv2.imread(fs[i]),cv2.COLOR_BGR2GRAY)
    m=np.zeros_like(g); m[0:900,:]=255
    return sift.detectAndCompute(g,m)
k0,d0=kp(0); bf=cv2.BFMatcher()
Hs=[];prev=np.eye(3)
for i in range(len(fs)):
    k,d=kp(i); ms=bf.knnMatch(d0,d,k=2)
    good=[a for a,b in ms if a.distance<0.75*b.distance]
    p0=np.float32([k0[a.queryIdx].pt for a in good]); p1=np.float32([k[a.trainIdx].pt for a in good])
    H,inl=cv2.findHomography(p0,p1,cv2.RANSAC,2.0)
    Hs.append(H.tolist())
    if i%50==0: print(i,len(good),int(inl.sum()),flush=True)
json.dump(Hs,open(S+'/c/H.json','w'))
