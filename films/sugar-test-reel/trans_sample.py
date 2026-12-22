"""sample: the 6 transitions on her cut at 24.60 (her -> Gagan, 'Seriously?'), one after another, labelled, with sound"""
import sys, subprocess, glob, numpy as np, cv2
sys.path.insert(0, '.'); import edit, transfx
C, A, B = 24.60, 23.95, 25.35
edit.TRANS.pop(C, None)
rd = edit.src_frames('raw/couple-1080p.mp4', A); frames = []
for i in range(int((B - A) * 30)):
    t = A + i / 30; img = np.frombuffer(rd.stdout.read(edit.W * edit.H * 3), np.uint8).reshape(edit.H, edit.W, 3).copy()
    frames.append((t, np.clip(edit.frame(img, t), 0, 255).astype(np.uint8)))
OPTS = [('1 hard cut + punch-in', 'punch', 'impact-bass-1', .35), ('2 fast whip', 'whip', 'whoosh-short', .35),
        ('3 zoom-blur push', 'zoomblur', 'whoosh', .3), ('4 big word wipe', 'word', 'whoosh', .35),
        ('5 into a phone screen', 'phone', 'click', .4), ('6 lights down, spotlight', 'spot', 'impact-bass-2', .35)]
wr = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '540x960', '-r', '30', '-i', '-',
                       '-c:v', 'libx264', '-crf', '20', '-pix_fmt', 'yuv420p', 'out/tr-v.mp4'], stdin=subprocess.PIPE)
for lab, kind, _, _ in OPTS:
    st = {}
    for t, f in frames:
        o = cv2.resize(transfx.apply(kind, f.copy(), round(t - C, 4), st), (540, 960))
        cv2.rectangle(o, (0, 0), (540, 54), (255, 255, 255), -1)
        cv2.putText(o, lab, (14, 38), cv2.FONT_HERSHEY_SIMPLEX, .95, (120, 60, 90), 2, cv2.LINE_AA)
        wr.stdin.write(o.tobytes())
wr.stdin.close(); wr.wait()
FX = glob.glob('/root/.claude/plugins/**/media-use/audio/assets/sfx', recursive=True)[0]
D = B - A; ins = []; fc = ''; mix = ''
for j, (_, _, s, v) in enumerate(OPTS):
    ins += ['-ss', str(A), '-t', str(D), '-i', 'raw/couple-1080p.mp4', '-i', f'{FX}/{s}.mp3']
    ms = int((j * D + (C - A) - (.12 if s.startswith('whoosh') else 0)) * 1000)
    fc += f'[{2*j+1}:a]adelay={ms}|{ms},volume={v}[s{j}];'
    mix += f'[s{j}]'
cat = ''.join(f'[{2*j}:a]' for j in range(len(OPTS))) + f'concat=n={len(OPTS)}:v=0:a=1[v];'
fc = cat + fc + f'[v]{mix}amix=inputs={len(OPTS)+1}:normalize=0[a]'
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', *ins, '-i', 'out/tr-v.mp4', '-filter_complex', fc,
                '-map', f'{2*len(OPTS)}:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-shortest', 'transitions-sample.mp4'], check=True)
print('ok')
