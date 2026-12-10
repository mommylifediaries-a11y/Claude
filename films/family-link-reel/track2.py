# Re-track a shot from a clean middle frame, both directions (points in raw 540x960 pixels)
import sys, numpy as np, torch, time
from sam2.build_sam import build_sam2_video_predictor
pred=build_sam2_video_predictor('configs/sam2.1/sam2.1_hiera_t.yaml','/tmp/claude-0/s/069041852599/scratchpad/sam/tiny.pt',device='cpu')
Q={1:(19,[(490,600),(440,700),(380,800),(330,870),(150,910),(120,885)],[(480,750),(400,900),(505,530),(480,400),(225,870),(240,935),(200,600),(100,800)]),
   12:(23,[(445,430),(400,520),(370,600),(450,780),(330,760),(500,860)],[(390,370),(500,520),(290,560),(320,710),(150,650),(270,480),(420,320)]),
   18:(14,[(455,470),(410,570),(345,670),(330,740),(500,880)],[(400,385),(290,470),(510,600),(320,830),(110,600),(460,330),(420,770)])}
for k in map(int,sys.argv[1:]):
    fi0,pos,neg=Q[k]; t0=time.time()
    with torch.inference_mode():
        st=pred.init_state(video_path=f'fr{k:02d}')
        pts=np.array(pos+neg,np.float32); lb=np.array([1]*len(pos)+[0]*len(neg),np.int32)
        pred.add_new_points_or_box(st,frame_idx=fi0,obj_id=1,points=pts,labels=lb)
        M={}
        for rev in (False,True):
            for fi,ids,lg in pred.propagate_in_video(st,start_frame_idx=fi0,reverse=rev): M[fi]=(lg[0,0]>0).cpu().numpy()
    arr=np.stack([M[i] for i in sorted(M)]); np.save(f'masks/m{k:02d}.npy',np.packbits(arr,axis=-1))
    print(k,'frames',len(arr),'secs %.0f'%(time.time()-t0),flush=True)
