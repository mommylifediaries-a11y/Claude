# Shot 2 (jaw box): remove the loose, floating strands below/through the ear on the right side.
# Thin dark lines on skin are filled in from the skin around them; the box line, real jaw hair and the head hair stay.
import os,json,subprocess,numpy as np,cv2
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE)
SRC=os.path.join(ROOT,'source','carmesi-original-4k.mp4'); OUT=os.path.join(HERE,'jawfix')
os.makedirs(OUT,exist_ok=True); [os.remove(os.path.join(OUT,f)) for f in os.listdir(OUT)]
FF='/usr/local/bin/ffmpeg'; A,B=19,46; W,H=2160,3840
R=(1560,2600,1960,2960)            # area B: right end of the jaw box, below the ear (4K px)
x0,y0,x1,y1=R
raw=subprocess.run([FF,'-v','error','-i',SRC,'-vf',f"select='between(n\\,{A}\\,{B})'",'-fps_mode','passthrough','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True,check=True).stdout
fr=np.frombuffer(raw,np.uint8).reshape(-1,H,W,3)
for k,f in enumerate(fr):
    n=A+k; p=f[y0:y1,x0:x1].copy()
    g=cv2.cvtColor(p,cv2.COLOR_RGB2GRAY).astype(np.float32)
    bh=cv2.morphologyEx(g,cv2.MORPH_BLACKHAT,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(21,21)))
    bg=cv2.medianBlur(g.astype(np.uint8),31).astype(np.float32)
    line=(p.min(2)>200).astype(np.uint8); white=cv2.dilate(line,np.ones((15,15),np.uint8))   # box line stays
    skin=(bg>62).astype(np.uint8)                                                  # not the dark head-hair mass
    m=((bh>6)&(skin>0)&(white==0)).astype(np.uint8)
    nl,lab,st,_=cv2.connectedComponentsWithStats(m,8); keep=np.zeros(nl,bool)
    for j in range(1,nl): keep[j]=max(st[j,2],st[j,3])>=18                       # strands only, not pores
    m=cv2.dilate(keep[lab].astype(np.uint8),np.ones((5,5),np.uint8))
    pl=cv2.inpaint(p,cv2.dilate(line,np.ones((7,7),np.uint8))*255,5,cv2.INPAINT_TELEA)   # hide the line while filling
    fix=cv2.inpaint(pl,m*255,7,cv2.INPAINT_TELEA)
    soft=cv2.GaussianBlur(m.astype(np.float32),(0,0),1.5)[...,None]
    out=fix*soft+p*(1-soft)
    e=np.zeros(m.shape,np.float32); e[12:-12,12:-12]=1; e=cv2.GaussianBlur(e,(0,0),5)[...,None]
    out=out*e+p*(1-e)
    lm=cv2.GaussianBlur(cv2.dilate(line,np.ones((3,3),np.uint8)).astype(np.float32),(0,0),.8)[...,None]
    out=out*(1-lm)+p*lm                                                            # original box line on top
    cv2.imwrite(f'{OUT}/{n:04d}.png',cv2.cvtColor(np.clip(out,0,255).astype(np.uint8),cv2.COLOR_RGB2BGR))
json.dump({'region_4k':R,'frames':{str(n):1 for n in range(A,B+1)}},open(f'{OUT}/meta.json','w'))
print('ok')
