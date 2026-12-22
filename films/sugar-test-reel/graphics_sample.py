"""short sample of the graphics + bottom captions (her note 22 Dec), no full render"""
import sys, subprocess, numpy as np
import edit
SEGS = [(19.3, 29.7), (47.4, 52.6), (80.0, 86.0)]   # longer pieces so it is easy to follow
p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{edit.W}x{edit.H}', '-r', '30', '-i', '-',
                      '-c:v', 'libx264', '-crf', '20', '-pix_fmt', 'yuv420p', 'out/gs-v.mp4'], stdin=subprocess.PIPE)
for a, b in SEGS:
    rd = edit.src_frames('raw/couple-1080p.mp4', a)
    for i in range(int((b - a) * 30)):
        img = np.frombuffer(rd.stdout.read(edit.W * edit.H * 3), np.uint8).reshape(edit.H, edit.W, 3).copy()
        p.stdin.write(edit.frame(img, a + i / 30).tobytes())
    rd.kill()
p.stdin.close(); p.wait()
fl = ';'.join(f'[0:a]atrim={a}:{a + int((b - a) * 30) / 30},asetpts=PTS-STARTPTS[a{i}]' for i, (a, b) in enumerate(SEGS))
fl += ';' + ''.join(f'[a{i}]' for i in range(len(SEGS))) + f'concat=n={len(SEGS)}:v=0:a=1[a]'
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', 'raw/couple-1080p.mp4', '-i', 'out/gs-v.mp4', '-filter_complex', fl,
                '-map', '1:v', '-map', '[a]', '-c:v', 'libx264', '-crf', '26', '-vf', 'scale=540:-2', '-c:a', 'aac', '-shortest', 'graphics-sample.mp4'], check=True)
