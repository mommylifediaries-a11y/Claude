"""sample: 6 cut-out / 3D transitions on her cut at 24.60 (her -> Gagan), labelled, with sound"""
import sys, subprocess, glob, numpy as np, cv2
sys.path.insert(0, '.'); import edit, transfx
C, A, B = 24.60, 23.95, 25.25
edit.TRANS.pop(C, None)
rd = edit.src_frames('raw/couple-1080p.mp4', A); frames = []
for i in range(int((B - A) * 30)):
    t = A + i / 30; img = np.frombuffer(rd.stdout.read(edit.W * edit.H * 3), np.uint8).reshape(edit.H, edit.W, 3).copy()
    frames.append((t, np.clip(edit.frame(img, t), 0, 255).astype(np.uint8)))
OPTS = [('M1 camera roll', 'roll', 'whoosh'), ('M2 whip up (tilt)', 'tilt', 'whoosh-short'), ('M3 dolly zoom (vertigo)', 'vertigo', 'whoosh'),
        ('M4 camera arcs round (parallax)', 'parallax', 'whoosh'), ('M5 camera leans in', 'lean', 'whoosh-short'), ('M6 camera slides sideways', 'truck', 'whoosh')]
wr = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '540x960', '-r', '30', '-i', '-',
                       '-c:v', 'libx264', '-crf', '20', '-pix_fmt', 'yuv420p', 'out/cm-v.mp4'], stdin=subprocess.PIPE)
for lab, kind, _ in OPTS:
    st = {}
    for t, f in frames:
        o = cv2.resize(transfx.applycam(kind, f.copy(), round(t - C, 4), st, edit.person_mask), (540, 960))
        cv2.rectangle(o, (0, 0), (540, 54), (255, 255, 255), -1)
        cv2.putText(o, lab, (14, 38), cv2.FONT_HERSHEY_SIMPLEX, .95, (120, 60, 90), 2, cv2.LINE_AA)
        wr.stdin.write(o.tobytes())
wr.stdin.close(); wr.wait()
FX = glob.glob('/root/.claude/plugins/**/media-use/audio/assets/sfx', recursive=True)[0]
D = B - A; ins = []; fc = ''; mix = ''
for j, (_, _, s) in enumerate(OPTS):
    ins += ['-ss', str(A), '-t', str(D), '-i', 'raw/couple-1080p.mp4', '-i', f'{FX}/{s}.mp3']
    ms = int((j * D + (C - A) - .05) * 1000); fc += f'[{2*j+1}:a]adelay={ms}|{ms},volume=.3[s{j}];'; mix += f'[s{j}]'
fc = ''.join(f'[{2*j}:a]' for j in range(len(OPTS))) + f'concat=n={len(OPTS)}:v=0:a=1[v];' + fc + f'[v]{mix}amix=inputs={len(OPTS)+1}:normalize=0[a]'
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', *ins, '-i', 'out/cm-v.mp4', '-filter_complex', fc,
                '-map', f'{2*len(OPTS)}:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-shortest', 'camera-moves-sample.mp4'], check=True)
print('ok')
