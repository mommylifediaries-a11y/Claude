import subprocess, numpy as np, cv2, sys
sys.path.insert(0,'/tmp/claude-0/s/069041852599/scratchpad/bv')
from beigec import gate
W,H=270,480
def stream(p):
    pr=subprocess.Popen(['ffmpeg','-loglevel','error','-i',p,'-vf',f'scale={W}:{H}:flags=area','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
    while True:
        b=pr.stdout.read(W*H*3)
        if len(b)<W*H*3: return
        yield np.frombuffer(b,np.uint8).reshape(H,W,3)
OFF=[(7.04,8.24),(16.56,18.44),(46.24,99)]
left=[]; flick=[]; heat=np.zeros((H,W),np.float32); pE=None; pA=None
for i,(a,b) in enumerate(zip(stream('base540.mp4'),stream('beige540.mp4'))):
    t=i/25
    A=a.astype(np.float32); B=b.astype(np.float32)
    # 1) old colour left: original cloth area (wide) where the output still has old orange/brown
    orig=cv2.dilate((gate(a,True)>.3).astype(np.uint8),np.ones((5,5),np.uint8))
    lb=cv2.cvtColor(b,cv2.COLOR_BGR2LAB).astype(np.float32); C=np.hypot(lb[...,1]-128,lb[...,2]-128); h=np.degrees(np.arctan2(lb[...,2]-128,lb[...,1]-128))
    old=(orig>0)&(C>24)&(h<66)&(h>55)
    off=any(x<=t<y for x,y in OFF)
    left.append(0 if off else old.mean()*100)
    # 2) flicker: our change jumps between frames while the picture itself is still
    E=(B-A).mean(2)
    if pE is not None:
        still=np.abs(A-pA).mean(2)<3
        pop=(np.abs(E-pE)>5)&still
        flick.append(pop.mean()*100); heat+=pop
    else: flick.append(0)
    pE=E; pA=A
left=np.array(left); flick=np.array(flick)
np.save('scan_left.npy',left); np.save('scan_flick.npy',flick); np.save('scan_heat.npy',heat)
print('frames',len(left))
print('OLD COLOUR left (% of frame): worst',[(round(i/25,2),round(left[i],2)) for i in np.argsort(-left)[:8]])
print('FLICKER (% of frame):         worst',[(round(i/25,2),round(flick[i],3)) for i in np.argsort(-flick)[:8]])
print('frames with old colour >0.2%%: %d ; frames with flicker >0.05%%: %d'%((left>.2).sum(),(flick>.05).sum()))
