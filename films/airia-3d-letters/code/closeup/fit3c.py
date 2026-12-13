exec(open('fitc.py').read().split("best=None")[0])
fl,sx=1600,0.85
def r2(w): return resid(np.r_[w[:6],fl,w[6],sx])
o=obj(0.3,sx); K=np.array([[fl,0,360],[0,fl,640],[0,0,1.]])
ok,rv,tv=cv2.solvePnP(o,img,K,None)
r=least_squares(r2,np.r_[rv.ravel(),tv.ravel(),0.3]); R,_=cv2.Rodrigues(r.x[:3])
adv=[a for _,a in G]
json.dump(dict(R=R.tolist(),t=r.x[3:6].tolist(),f=fl,track=r.x[6],sx=sx,capH=capH,adv=adv),open(S+'/c/pose.json','w'))
print(np.sqrt(np.mean(r.fun**2)), r.x[6], adv)
