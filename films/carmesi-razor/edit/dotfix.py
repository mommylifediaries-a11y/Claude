# Remove the small red cut in front of the ear (shot 14, frames 501-575). Writes 4K patches to dotfix/.
import os,json,subprocess,numpy as np,cv2
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE)
OUT=os.path.join(HERE,'dotfix'); os.makedirs(OUT,exist_ok=True); [os.remove(os.path.join(OUT,f)) for f in os.listdir(OUT)]
A,B=501,575; R=(1150,1500,1750,2100); x0,y0,x1,y1=R
raw=subprocess.run(['/usr/local/bin/ffmpeg','-v','error','-i',os.path.join(ROOT,'source','carmesi-original-4k.mp4'),'-vf',f"select='between(n\\,{A}\\,{B})',crop={x1-x0}:{y1-y0}:{x0}:{y0}",'-fps_mode','passthrough','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True,check=True).stdout
F=np.frombuffer(raw,np.uint8).reshape(-1,y1-y0,x1-x0,3)
for k,f in enumerate(F):
    fi=f.astype(np.int32); red=(fi[...,0]-np.maximum(fi[...,1],fi[...,2])).astype(np.float32)
    y,x=np.unravel_index(np.argmax(cv2.GaussianBlur(red,(0,0),3)),red.shape)
    m=np.zeros(red.shape,np.uint8); cv2.circle(m,(int(x),int(y)),16,1,-1)
    m=((red>np.median(red)+18)&(m>0)).astype(np.uint8)
    m=cv2.dilate(m,np.ones((9,9),np.uint8))
    fix=cv2.inpaint(np.ascontiguousarray(f),m*255,9,cv2.INPAINT_TELEA).astype(np.float32)
    a=cv2.GaussianBlur(m.astype(np.float32),(0,0),2)[...,None]
    out=fix*a+f.astype(np.float32)*(1-a)
    cv2.imwrite(f'{OUT}/{A+k:04d}.png',cv2.cvtColor(np.clip(out,0,255).astype(np.uint8),cv2.COLOR_RGB2BGR))
json.dump({'region_4k':R,'frames':{str(n):1 for n in range(A,B+1)}},open(f'{OUT}/meta.json','w')); print('ok')
