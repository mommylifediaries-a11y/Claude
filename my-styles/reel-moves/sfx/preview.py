"""Builds preview.mp4: each sound plays with its name on screen (1080x1920)."""
import os, wave, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont
from make_sfx import SOUNDS, SR
here = os.path.dirname(os.path.abspath(__file__)); tmp = '/tmp/claude-0/s/069041852599/scratchpad/sfxprev'; os.makedirs(tmp, exist_ok=True)
fp = next(p for p in ['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'] if os.path.exists(p))
big, small = ImageFont.truetype(fp, 110), ImageFont.truetype(fp, 50)
audio = []; lines = []
for i, (name, _) in enumerate(SOUNDS):
    with wave.open(f'{here}/sounds/{name}.wav') as w: x = np.frombuffer(w.readframes(w.getnframes()), np.int16)
    dur = round(max(1.6, len(x) / SR + .6), 2); n = int(dur * SR); seg = np.zeros(n, np.int16); s = int(.3 * SR); seg[s:s + len(x)] = x[:n - s]; audio.append(seg)
    im = Image.new('RGB', (1080, 1920), (18, 18, 24)); d = ImageDraw.Draw(im)
    d.text((540, 820), f'{i+1} / {len(SOUNDS)}', font=small, fill=(255, 120, 80), anchor='mm')
    d.text((540, 960), name.replace('-', ' '), font=big, fill='white', anchor='mm')
    d.text((540, 1100), f'sounds/{name}.wav', font=small, fill=(140, 140, 160), anchor='mm')
    im.save(f'{tmp}/{i:02d}.png'); lines += [f"file '{tmp}/{i:02d}.png'", f'duration {dur}']
lines.append(f"file '{tmp}/{len(SOUNDS)-1:02d}.png'")
open(f'{tmp}/list.txt', 'w').write('\n'.join(lines))
with wave.open(f'{tmp}/a.wav', 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.concatenate(audio).tobytes())
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{tmp}/list.txt', '-i', f'{tmp}/a.wav',
    '-r', '30', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', f'{here}/preview.mp4'], check=True)
print('done')
