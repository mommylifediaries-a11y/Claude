# One constant, smooth skin correction per person (no per-frame stats -> no flicker, no patches)
import sys, subprocess, numpy as np, cv2
src, dst = sys.argv[1], sys.argv[2]
# (dL, da, db) for left person (you) and right person (mummy)
YOU = tuple(map(float, sys.argv[3].split(','))); MUM = tuple(map(float, sys.argv[4].split(',')))
W, H = 1080, 1920
rd = subprocess.Popen(['ffmpeg','-loglevel','error','-i',src,'-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
wr = subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','25','-i','-',
    '-i',src,'-map','0:v','-map','1:a?','-c:v','libx264','-crf','14','-preset','medium','-pix_fmt','yuv420p','-c:a','copy',dst],stdin=subprocess.PIPE)
xs = np.linspace(0,1,W)[None,:]
side = np.clip((xs*W-470)/140,0,1)          # 0 = you (left), 1 = mummy (right), soft blend in the middle
def sm(x): x=np.clip(x,0,1); return x*x*(3-2*x)
while True:
    b = rd.stdout.read(W*H*3)
    if len(b) < W*H*3: break
    f = np.frombuffer(b,np.uint8).reshape(H,W,3)
    small = cv2.GaussianBlur(f,(0,0),6)
    hsv = cv2.cvtColor(small,cv2.COLOR_BGR2HSV).astype(np.float32)
    h,s,v = hsv[...,0],hsv[...,1],hsv[...,2]
    m = sm((22-h)/4)*sm((h-1)/2)*sm((s-30)/20)*sm((210-s)/30)*sm((v-70)/30)
    m[:,:]*= 1.0
    m = cv2.GaussianBlur(m,(0,0),10)
    lab = cv2.cvtColor(f,cv2.COLOR_BGR2LAB).astype(np.float32)
    for i in range(3):
        d = (1-side)*YOU[i] + side*MUM[i]
        lab[...,i] += m*d*(255/100 if i==0 else 1)
    out = cv2.cvtColor(np.clip(lab,0,255).astype(np.uint8),cv2.COLOR_LAB2BGR)
    wr.stdin.write(out.tobytes())
wr.stdin.close(); wr.wait(); print('wrote',dst)
