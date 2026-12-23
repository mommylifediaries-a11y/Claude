"""Her ask (23 Dec): a confetti sound with real 'zor' on 'Done! 2027 resolution decided' - six sound options found online
(Mixkit free licence; Freesound CC0), each on the same moment of the reel. Run: python sfx_options.py sfx-options-2027.mp4
Sources: confetti-pop = freesound.org/s/458398 (CC0), sparkle-burst = freesound.org/s/880771 (CC0); the rest mixkit.co sound effects."""
import sys, subprocess
from PIL import Image, ImageDraw, ImageFont
A, B = 82.75, 86.0                     # source seconds: 'Done!' 83.16, '2027' 83.76 (page flips), 'decided' 85.22 (tick)
OFF = A - 80.10                        # the same moment inside part 6
OPTS = [('A  confetti pop + sparkle', [('confetti-pop', 83.74, 1.), ('sparkle-burst', 83.78, 1.6)]),
        ('B  confetti pop + crowd cheer', [('confetti-pop', 83.74, 1.), ('crowd-cheer-happy', 83.8, .3)]),
        ('C  party horn + confetti pop', [('party-horn', 83.72, .45), ('confetti-pop', 83.74, .9)]),
        ('D  confetti pop + win chimes on "decided"', [('confetti-pop', 83.74, 1.), ('win-chimes', 85.18, .45)]),
        ('E  firework + cheer', [('firework-clear', 83.70, .45), ('crowd-cheer-bonus', 83.9, .28)]),
        ('F  sparkle sweep + bell on "decided"', [('sparkle-sweep', 83.25, .45), ('confetti-pop', 83.74, .8), ('achievement-bell', 85.2, .45)])]
FO = ImageFont.truetype('../screen-time-talk/fonts/GoogleSans-700.ttf', 50)
def label(txt, path):
    im = Image.new('RGBA', (1080, 1920)); d = ImageDraw.Draw(im)
    d.text((540, 1920 * .955), txt, font=FO, fill=(255, 255, 255), anchor='mm', stroke_width=5, stroke_fill=(60, 30, 90)); im.save(path)
outs = []
for n, (txt, sfx) in enumerate(OPTS):
    lab = f'out/sfxo{n}.png'; label(txt, lab); ins = ['-ss', str(OFF), '-t', str(B - A), '-i', 'sugarfit-v14-part6.mp4', '-i', lab]; fc = ''; mix = '[0:a]'
    for j, (nm, tt, v) in enumerate(sfx):
        ins += ['-i', f'sfx/{nm}.mp3']; ms = int((tt - A) * 1000)
        fc += f'[{j + 2}:a]adelay={ms}|{ms},volume={v}[s{j}];'; mix += f'[s{j}]'
    out = f'out/sfxo{n}.mp4'; outs.append(f'sfxo{n}.mp4')
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y'] + ins + ['-filter_complex', f'[0:v][1:v]overlay[v];{fc}{mix}amix=inputs={len(sfx) + 1}:normalize=0:duration=first,alimiter=limit=.95[a]',
                    '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-crf', '21', '-c:a', 'aac', '-ar', '44100', '-b:a', '192k', out], check=True)
open('out/sfxo.txt', 'w').write(''.join(f"file '{p}'\n" for p in outs))
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', 'out/sfxo.txt', '-c', 'copy', sys.argv[1]], check=True)
print('wrote', sys.argv[1])
