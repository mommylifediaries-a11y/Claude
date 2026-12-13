import cv2,numpy as np,json
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import RecordingPen
from scipy.optimize import least_squares
S='/tmp/claude-0/s/682109485492/scratchpad'
im=cv2.imread(S+'/c/frames/0001.png'); g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(np.float32)
x0,y0=200,400; m=(g[y0:620,x0:600]>200).astype(np.uint8)
n,l,st,c=cv2.connectedComponentsWithStats(m)
comps=sorted([i for i in range(1,n) if st[i][4]>300 and st[i][3]>60],key=lambda i:st[i][0])
def pts_img(i,kind):
    ys,xs=np.nonzero(l==i); xs=xs+x0; ys=ys+y0
    # rotate into tilted frame to find extremes along "up" direction
    out=[]
    def ext(sel,up):
        v=ys[sel]*(1 if up else -1)
        k=np.argsort(v)[:6] if up else np.argsort(v)[:6]
        return [xs[sel][k].mean(), ys[sel][k].mean()]
    x_min,x_max=xs.min(),xs.max(); w=x_max-x_min
    if kind=='A':
        out=[ext(np.ones_like(xs,bool),True), ext(xs<x_min+w/3,False), ext(xs>x_max-w/3,False)]
    elif kind=='I':
        out=[ext(np.ones_like(xs,bool),True), ext(np.ones_like(xs,bool),False)]
    else: # R: stem top-left, stem bottom, leg foot
        out=[ext(xs<x_min+w/4,True), ext(xs<x_min+w/4,False), ext(xs>x_max-w/4,False)]
    return out
word='AIRIA'
img=[]
for ch,i in zip(word,comps): img+=pts_img(i,ch)
img=np.array(img); print(img.round(1))
f=TTFont(S+'/fonts/jost400.ttf'); gs=f.getGlyphSet(); cmap=f.getBestCmap(); upm=f['head'].unitsPerEm
def glyph_pts(ch):
    p=RecordingPen(); gs[cmap[ord(ch)]].draw(p)
    P=np.array([pt for op,args in p.value for pt in args])
    adv=gs[cmap[ord(ch)]].width
    xmin,xmax=P[:,0].min(),P[:,0].max(); w=xmax-xmin
    top=lambda sel: P[sel][P[sel][:,1]>=P[sel][:,1].max()-15].mean(0)
    bot=lambda sel: P[sel][P[sel][:,1]<=P[sel][:,1].min()+15].mean(0)
    a=np.ones(len(P),bool)
    if ch=='A': r=[top(a),bot(P[:,0]<xmin+w/3),bot(P[:,0]>xmax-w/3)]
    elif ch=='I': r=[top(a),bot(a)]
    else: r=[top(P[:,0]<xmin+w/4),bot(P[:,0]<xmin+w/4),bot(P[:,0]>xmax-w/4)]
    return np.array(r)/upm, adv/upm
G=[glyph_pts(ch) for ch in word]
capH=f['OS/2'].sCapHeight/upm; print('cap',capH)
def obj(track,sx):
    out=[];x=0
    for (p,adv) in G:
        q=p.copy(); q[:,0]=(q[:,0]+x)*sx; out+=list(q); x+=adv+track
    o=np.array(out); o=np.c_[o,np.zeros(len(o))]; return o/capH  # units: cap height =1
def resid(v):
    rv,tv,fl,track,sx=v[:3],v[3:6],v[6],v[7],v[8]
    K=np.array([[fl,0,360],[0,fl,640],[0,0,1.]])
    pr,_=cv2.projectPoints(obj(track,sx),rv,tv,K,None)
    return (pr.reshape(-1,2)-img).ravel()
best=None
for fl in [700,900,1100,1400]:
  for track in [0.1,0.3]:
    o=obj(track,1.0); K=np.array([[fl,0,360],[0,fl,640],[0,0,1.]])
    ok,rv,tv=cv2.solvePnP(o,img,K,None)
    v0=np.r_[rv.ravel(),tv.ravel(),fl,track,1.0]
    r=least_squares(resid,v0,bounds=([-np.inf]*6+[400,-0.2,0.6],[np.inf]*6+[3000,1.5,1.4]))
    e=np.sqrt(np.mean(r.fun**2))
    if best is None or e<best[0]: best=(e,r.x)
e,v=best; print('rms',e,'f',v[6],'track',v[7],'sx',v[8])
R,_=cv2.Rodrigues(v[:3]); print(R.round(3),v[3:6])
json.dump(dict(rvec=v[:3].tolist(),tvec=v[3:6].tolist(),f=v[6],track=v[7],sx=v[8],capH=capH,
  img=img.tolist(),proj=(resid(v).reshape(-1,2)+img).tolist()),open(S+'/pose.json','w'))
print(resid(v).reshape(-1,2).round(1))
# try homography-only check: fit planar homography between obj xy and img
o=obj(v[7],v[8])[:,:2]
H,_=cv2.findHomography(o,img); pr=cv2.perspectiveTransform(o[None],H)[0]; print('H rms',np.sqrt(np.mean((pr-img)**2)))
for tr in [0.0,0.1,0.2,0.3,0.5,0.7]:
  for sx in [0.6,0.8,1.0]:
    o=obj(tr,sx)[:,:2]; H,_=cv2.findHomography(o,img); pr=cv2.perspectiveTransform(o[None],H)[0]; print(tr,sx,round(float(np.sqrt(np.mean((pr-img)**2))),2))
