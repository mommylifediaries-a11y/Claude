import onnxruntime as ort, numpy as np, cv2, subprocess, sys
S='/tmp/claude-0/s/682109485492/scratchpad'
src=sys.argv[1]; out=sys.argv[2]; nfr=int(sys.argv[3])
s=ort.InferenceSession(f'{S}/srm/realesr-general-x4v3.onnx',providers=['CPUExecutionProvider']); nm=s.get_inputs()[0].name
raw=subprocess.run(['ffmpeg','-v','error','-i',src,'-frames:v',str(nfr),'-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
fr=np.frombuffer(raw,np.uint8).reshape(-1,1280,720,3)
ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','25','-i','-','-c:v','libx264','-crf','12','-preset','slow','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
for i,f in enumerate(fr):
    x=(f.astype(np.float32)/255).transpose(2,0,1)[None]
    o=np.clip(s.run(None,{nm:x})[0][0].transpose(1,2,0),0,1)
    o=cv2.resize(o,(1080,1920),interpolation=cv2.INTER_AREA)
    ff.stdin.write((o*255+.5).astype(np.uint8).tobytes()); print(i,flush=True)
ff.stdin.close(); ff.wait()
