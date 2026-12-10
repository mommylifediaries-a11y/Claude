import sys, os, subprocess, numpy as np, torch, cv2, time
sys.path.insert(0,'/tmp/claude-0/s/069041852599/scratchpad/bv')
from prompts import P
from sam2.build_sam import build_sam2_video_predictor
pred=build_sam2_video_predictor('configs/sam2.1/sam2.1_hiera_t.yaml','/tmp/claude-0/s/069041852599/scratchpad/sam/tiny.pt',device='cpu')
os.makedirs('masks',exist_ok=True)
for k in map(int,sys.argv[1:]):
    (a,b),pos,neg=P[k]; d=f'fr{k:02d}'; os.makedirs(d,exist_ok=True)
    i0,i1=int(round(a*25)),int(round(b*25))
    subprocess.run(['ffmpeg','-loglevel','error','-y','-i','r540.mp4','-vf',f'select=between(n\\,{i0}\\,{i1-1})','-fps_mode','passthrough','-q:v','2',f'{d}/%05d.jpg'])
    t0=time.time()
    with torch.inference_mode():
        st=pred.init_state(video_path=d)
        pts=np.array([(x*1.05,y*1.05) for x,y in pos+neg],np.float32); lb=np.array([1]*len(pos)+[0]*len(neg),np.int32)
        pred.add_new_points_or_box(st,frame_idx=0,obj_id=1,points=pts,labels=lb)
        M={}
        for fi,ids,lg in pred.propagate_in_video(st): M[fi]=(lg[0,0]>0).cpu().numpy()
    arr=np.stack([M[i] for i in sorted(M)]); np.save(f'masks/m{k:02d}.npy',np.packbits(arr,axis=-1)); 
    print(k,'frames',len(arr),'secs %.0f'%(time.time()-t0),flush=True)
