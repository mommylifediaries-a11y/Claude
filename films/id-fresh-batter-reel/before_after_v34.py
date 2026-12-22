import subprocess, numpy as np, cv2, sys
sys.path.insert(0,'/tmp/claude-0/s/047986320073/scratchpad/dl/tt')
from test import lift
W,H=2160,3840
NEW="curves=master='0/0 0.08/0.08 0.5/0.53 1/1',eq=saturation=1.03"
SOFA="curves=master='0/0 0.42/0.45 0.8/0.81 1/1',"
LIFT={75.53:1.24,79.13:1.24,83.40:1.24}
shots=[(5.10,5.10,'sync',0.8),(10.67,10.67,'sync',0.8),(16.40,16.40,'sync',0.8),(0.0,0.0,'sync',0.8),(6.93,6.93,'sync',0.8),
       (45.40,72.97,'vo',0.6),(47.00,75.53,'vo',0.6),(48.57,79.13,'vo',0.5),(49.63,83.40,'vo',0.6),
       (51.23,68.40,'sync',0.77),(55.23,85.07,'sync',0.77),(58.50,90.17,'sync',0.8),(65.47,97.13,'sync',0.53)]
def grab(p,t):
    r=subprocess.run(['ffmpeg','-v','error','-ss',f'{t:.3f}','-i',p,'-frames:v','1','-vf',f'scale={W}:{H}','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout
    return np.frombuffer(r,np.uint8).reshape(H,W,3).copy()
for so,sp,kind,d in shots:
    o=grab('phone.mp4',sp+d); m=grab('id-fresh-batter-reel-MASTER-4k.mp4',so+d)
    a=lift(o,LIFT[sp],True) if sp in LIFT else o
    look=(SOFA if kind=='sync' and sp>=90 else '')+NEW
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-i','-','-vf',look,'-f','rawvideo','-pix_fmt','bgr24','-'],input=a.tobytes(),capture_output=True).stdout,np.uint8).reshape(H,W,3)
    lab=lambda im,t: cv2.putText(cv2.resize(im,(720,1280)),t,(20,60),0,1.6,(255,255,255),4)
    cv2.imwrite(f'ba/{so:05.2f}.jpg',np.hstack([lab(o,'ORIGINAL'),lab(m,'NOW (4K)'),lab(a,'FIXED')]),[cv2.IMWRITE_JPEG_QUALITY,88])
    print(so, 'done')
