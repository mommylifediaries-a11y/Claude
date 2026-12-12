import json,subprocess,numpy as np,os
from PIL import Image
D='edit/chinhair'; m=json.load(open(f'{D}/meta.json')); x0,y0,x1,y1=m['inner_4k']
FF='/usr/local/bin/ffmpeg'; A,B=47,87
raw=subprocess.run([FF,'-v','error','-i','source/carmesi-original-4k.mp4','-vf',f"select='between(n\\,{A}\\,{B})'",'-fps_mode','passthrough','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True,check=True).stdout
fr=np.frombuffer(raw,np.uint8).reshape(-1,3840,2160,3)
p=subprocess.Popen([FF,'-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','25','-i','-','-ss',str(A/25),'-t',str((B-A+1)/25),'-i','source/carmesi-reference-1080p.mp4','-map','0:v','-map','1:a','-c:v','libx264','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-shortest','edit/test-chin-hair.mp4'],stdin=subprocess.PIPE)
for k,f in enumerate(fr):
    im=Image.fromarray(f); n=A+k
    if os.path.exists(f'{D}/{n:04d}.png'): im.paste(Image.open(f'{D}/{n:04d}.png'),(x0,y0))
    p.stdin.write(np.asarray(im.resize((1080,1920),Image.LANCZOS)).tobytes())
p.stdin.close(); p.wait(); print('ok')
