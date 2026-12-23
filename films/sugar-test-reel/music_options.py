"""Six music options for the SugarFit reel (Mixkit free licence), 15 s of each, with a dot that pulses on every beat
librosa found - so she can hear the track and see its beat. Run: python music_options.py music-options.mp4"""
import sys, json, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
W, H, FPS, SEG = 1080, 1920, 30, 15.0
TR = [('a-motivating-mornings', 'A  Motivating Mornings'), ('b-happy-times', 'B  Happy Times'), ('c-pop-track-03', 'C  Pop Track 03'),
      ('d-close-up', 'D  Close Up'), ('e-lofi-04', 'E  Lo-Fi 04'), ('f-traveling-along', 'F  Traveling Along')]
F1 = ImageFont.truetype('../screen-time-talk/fonts/GoogleSans-700.ttf', 88); F2 = ImageFont.truetype('../screen-time-talk/fonts/GoogleSans-700.ttf', 48)
LP, BG = (126, 82, 228), (250, 247, 255)
vid = 'out/music-options-v.mp4'
wr = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                       '-c:v', 'libx264', '-crf', '22', '-pix_fmt', 'yuv420p', vid], stdin=subprocess.PIPE)
ins, fc, starts = [], '', []
for j, (nm, title) in enumerate(TR):
    bt = json.load(open(f'music/{nm}.beats.json')); bars = np.array(bt['bars']); st = float(bars[bars >= 15][0]); starts.append(st)
    beats = np.array(bt['beats']); base = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(base)
    d.text((W / 2, H * .4), title, font=F1, fill=LP, anchor='mm'); d.text((W / 2, H * .47), f"{bt['bpm']:.0f} BPM", font=F2, fill=(90, 80, 110), anchor='mm')
    b0 = np.asarray(base)
    for i in range(int(SEG * FPS)):
        t = st + i / FPS; k = np.min(np.abs(t - beats)) if len(beats) else 1
        f = b0.copy(); r = int(30 + 40 * max(0, 1 - k / .12))
        cv2.circle(f, (W // 2, int(H * .58)), r, LP, -1, cv2.LINE_AA); wr.stdin.write(f.tobytes())
    ins += ['-ss', str(st), '-t', str(SEG), '-i', f'music/{nm}.mp3']
    fc += f'[{j + 1}:a]afade=t=in:d=0.3,afade=t=out:st={SEG - .6:.2f}:d=0.6[m{j}];'
wr.stdin.close(); wr.wait()
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', vid] + ins + ['-filter_complex', fc + ''.join(f'[m{j}]' for j in range(len(TR))) + f'concat=n={len(TR)}:v=0:a=1[a]',
                '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', sys.argv[1]], check=True)
print('wrote', sys.argv[1], starts)
