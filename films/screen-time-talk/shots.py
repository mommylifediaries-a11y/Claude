# Shot list of the user's edit (raw/user-edit-IMG_4096.mp4): cuts from frame differences, transitions (a few cut frames close
# together: whips, flashes) merged; each shot marked 'talk' if a face of a real size is in it (YuNet), else 'insert'
# (phone screens, homework, laptop B-roll). Writes shots.json: [start_frame, end_frame, kind, face_cx, face_cy]
import subprocess, json, numpy as np, cv2
VID = 'raw/user-edit-IMG_4096.mp4'
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', VID, '-vf', 'scale=90:160', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
f = np.frombuffer(raw, np.uint8).reshape(-1, 160, 90, 3).astype(np.float32); N = len(f)
d = np.array([0] + [np.abs(f[i] - f[i - 1]).mean() for i in range(1, N)])
med = np.array([np.median(d[max(1, i - 8):i + 8]) for i in range(N)])
cuts = [i for i in range(1, N) if d[i] > max(12, 3.5 * med[i])]
trans = []                                    # (first cut frame, last cut frame), cut frames within 8 frames merged
for c in cuts:
    if trans and c - trans[-1][1] <= 8: trans[-1][1] = c
    else: trans.append([c, c])
bounds = [0]; 
for a, b in trans: bounds += [a, b + 1] if b > a else [a]
bounds = sorted(set(bounds + [N]))
FD = cv2.FaceDetectorYN.create('tools/yunet.onnx', '', (540, 960), .6, .3, 5000)
def frame(n):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{n / 30:.3f}', '-i', VID, '-frames:v', '1', '-vf', 'scale=540:960',
                        '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
    return np.frombuffer(r, np.uint8).reshape(960, 540, 3)
shots = []
for a, b in zip(bounds[:-1], bounds[1:]):
    if b - a < 12: shots.append([a, b, 'transition', .5, .5]); continue
    faces = []
    for n in (a + (b - a) // 4, (a + b) // 2, a + 3 * (b - a) // 4):
        _, fs = FD.detect(frame(n))
        faces += [x for x in (fs if fs is not None else []) if x[2] > .09 * 540]
    if faces:
        big = max(faces, key=lambda x: x[2] * x[3]); shots.append([a, b, 'talk', float((big[0] + big[2] / 2) / 540), float((big[1] + big[3] / 2) / 960)])
    else: shots.append([a, b, 'insert', .5, .5])
# checked by eye: these 'faces' are on screens (the video on the phone stand, the laptop teacher, the laptop video call)
for s in shots:
    if round(s[0] / 30, 1) in (16.5, 29.7, 43.0): s[2] = 'insert'
json.dump(shots, open('shots.json', 'w'))
for s in shots: print(f'{s[0] / 30:6.2f}-{s[1] / 30:6.2f} {s[2]:10s} face {s[3]:.2f},{s[4]:.2f}')
