# Her fix 2 (train part): B6 "Santa driving" is a tiny file (566x318). Its centre strip, which fills the upright frame,
# (filmed upright, 318x566) is sharpened 4x with Real-ESRGAN (free, local) instead of being stretched 6x.
import onnxruntime as ort, numpy as np, cv2, subprocess, sys
S, src, out = sys.argv[1:4]
s = ort.InferenceSession(f'{S}/srm/realesr-general-x4v3.onnx', providers=['CPUExecutionProvider']); nm = s.get_inputs()[0].name
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-t', '2.0', '-vf', 'fps=25,scale=318:566,setsar=1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, 566, 318, 3)
ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1080x1920', '-r', '25', '-i', '-', '-c:v', 'libx264', '-crf', '10', '-preset', 'slow', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
for f in fr:
    o = np.clip(s.run(None, {nm: (f.astype(np.float32) / 255).transpose(2, 0, 1)[None]})[0][0].transpose(1, 2, 0), 0, 1)
    ff.stdin.write((cv2.resize(o, (1080, 1920), interpolation=cv2.INTER_CUBIC) * 255 + .5).astype(np.uint8).tobytes())
ff.stdin.close(); ff.wait(); print('frames', len(fr))
