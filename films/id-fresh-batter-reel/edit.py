"""iD Fresh Idly & Dosa Batter reel: cuts her phone rough-cut to her voice-over and the script.

Usage: python3 edit.py PHONE.mp4 VO.mov OUT.mp4 [height]   (height 960 = preview, 3840 = final)
PHONE = her Drive file video-output-E3545E0A-...-1.mp4 (2158x3840, 106 s, sync sound on the talking shots)
VO    = her Drive file C0373.mp4 (camera covered, voice-over sound only)
"""
import os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont

PHONE, VO, OUT = sys.argv[1:4]
H = int(sys.argv[4]) if len(sys.argv) > 4 else 960
W = H * 9 // 16
FPS = 30
HERE = os.path.dirname(os.path.abspath(__file__))
MUSIC = os.path.join(HERE, '..', 'gritzo-spread-reel', 'assets', 'music', 'bed.m4a')
FONT = os.path.join(HERE, 'fonts', 'DMSerifDisplay-Regular.ttf')

# Each part: (audio: 'sync' = phone's own sound, or (vo_in, vo_out)), [picture pieces (phone_in, phone_out)]
# A part with VO gets pictures whose total length equals the VO piece.
PARTS = [
    ('sync', [(0.0, 18.0)]),                                            # S1 her to camera: tiffin problem
    ((0.0, 9.35), [(35.2, 37.13), (41.57, 43.87), (18.83, 20.9), (101.43, 104.48)]),  # S2 Udvir loves / pack
    ((9.85, 17.1), [(20.9, 22.67), (22.67, 24.17), (24.17, 26.17), (26.17, 28.15)]),  # S3 open, pour
    ((21.40, 27.25), [(28.6, 30.37), (30.37, 31.8), (31.8, 34.45)]),   # S4 sunflower, panda
    ((38.43, 45.2), [(37.13, 38.63), (47.67, 49.67), (55.17, 58.44)]), # S4 varieties, rainbow batter
    ((45.7, 51.4), [(60.57, 63.4), (64.97, 67.84)]),                    # S5 trust, rainbow dosa
    ('sync', [(68.33, 72.5)]),                                          # S5 her: taste and quality
    ((57.3, 62.72), [(75.0, 77.48), (79.07, 80.27), (83.33, 85.07)]),   # S6 morning rush, packing
    ('sync', [(88.47, 101.43)]),                                        # S6 sofa, empty tiffin, CTA
    ('sync', [(101.43, 105.0)]),                                        # pack shot end
]
# transition into part i (0.0 = plain cut): xfade name, seconds
TRANS = {1: ('fadewhite', 0.4), 2: ('smoothleft', 0.35), 3: ('hblur', 0.35), 4: ('fade', 0.4),
         5: ('smoothleft', 0.35), 6: ('fade', 0.35), 7: ('smoothup', 0.4), 8: ('fadewhite', 0.4),
         9: ('fade', 0.5)}
# words on screen: (start in phone time of that piece, end, lines)
TEXTS = [((95.3, 97.13), ['"Mumma,', 'Bahut', 'Tasty Tha!"'], 0.67),   # beside her head, not over it
         ((101.9, 105.0), ['Try iD Fresh', 'Idly & Dosa Batter'], 0.47)]

snap = lambda x: round(x * FPS) / FPS
PARTS = [(aud if aud == 'sync' else (snap(aud[0]), snap(aud[0]) + sum(snap(b) - snap(a) for a, b in pics)),
          [(snap(a), snap(b)) for a, b in pics]) for aud, pics in PARTS]
TRANS = {k: (n, snap(d)) for k, (n, d) in TRANS.items()}
tmp = tempfile.mkdtemp(prefix='idf_', dir=os.environ.get('WORK', None))
GRADE = 'eq=contrast=1.04:saturation=1.07:gamma=0.98,vignette=PI/6'

def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit('ffmpeg failed:\n' + r.stderr[:1500])

def text_png(lines, path, cx):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    size = int(H * 0.05)
    f = ImageFont.truetype(FONT, size)
    y = int(H * 0.16)
    for ln in lines:
        w = d.textlength(ln, font=f)
        x = W * cx - w / 2
        for o in range(1, 4):
            d.text((x + o, y + o), ln, font=f, fill=(40, 25, 10, 90))
        d.text((x, y), ln, font=f, fill=(255, 244, 226, 255))
        y += int(size * 1.15)
    im.save(path)

# 1. picture pieces, each with a handle after its out point for the transition into the next
pieces = []  # (file, length)
flat = [(pi, a, b) for pi, (_, pics) in enumerate(PARTS) for (a, b) in pics]
for k, (pi, a, b) in enumerate(flat):
    nxt_part = flat[k + 1][0] if k + 1 < len(flat) else None
    handle = TRANS.get(nxt_part, (None, 0))[1] if nxt_part is not None and nxt_part != pi else 0
    f = f'{tmp}/v{k:02d}.mp4'
    vf = f'scale={W}:{H},fps={FPS},{GRADE}'
    extra = []
    for (ta, tb), lines, cx in TEXTS:
        if a <= ta < b:
            png = f'{tmp}/t{k}.png'; text_png(lines, png, cx)
            st, en = ta - a, tb - a
            extra = ['-loop', '1', '-framerate', str(FPS), '-t', f'{b - a + handle:.3f}', '-i', png]
            vf = (f'[0:v]{vf}[b];[1:v]format=rgba,fade=in:st={st}:d=0.25:alpha=1,'
                  f'fade=out:st={en-0.25}:d=0.25:alpha=1[t];[b][t]overlay=0:0:enable=\'between(t,{st},{en})\'')
    run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{a:.3f}', '-t', f'{b - a + handle:.3f}', '-i', PHONE, *extra,
         '-filter_complex' if extra else '-vf', vf, '-t', f'{b - a + handle:.3f}', '-an', '-c:v', 'libx264', '-preset', 'veryfast',
         '-crf', '18', '-pix_fmt', 'yuv420p', f])
    pieces.append((f, b - a, handle, pi))

# 2. join: plain cuts inside a part, xfade between parts (uses the handle, so timing is unchanged)
inputs, chain, t = [], '', 0.0
for k, (f, ln, handle, pi) in enumerate(pieces):
    inputs += ['-i', f]
for k in range(len(pieces)):
    chain += f'[{k}:v]settb=AVTB,setpts=PTS-STARTPTS,fps={FPS},settb=1/30,format=yuv420p,setsar=1[i{k}];'
cur = '[i0]'
t = pieces[0][1]
for k in range(1, len(pieces)):
    f, ln, handle, pi = pieces[k]
    prev_handle = pieces[k - 1][2]
    out = f'[j{k}]'
    if prev_handle:
        name, d = TRANS[pi]
        chain += f'{cur}[i{k}]xfade=transition={name}:duration={d}:offset={t:.3f},settb=1/30{out};'
    else:
        chain += f'{cur}[i{k}]concat=n=2:v=1:a=0,settb=1/30{out};'
    cur = out
    t += ln
total = t
chain = chain.rstrip(';')
run(['ffmpeg', '-v', 'error', '-y', *inputs, '-filter_complex', chain, '-map', cur, '-c:v', 'libx264',
     '-preset', 'veryfast', '-crf', '20' if H < 2000 else '16', '-pix_fmt', 'yuv420p', f'{tmp}/pic.mp4'])

# 3. sound: her voice pieces on the same timeline, levelled, plus the soft piano bed ducked under
afiles, t = [], 0.0
for pi, (aud, pics) in enumerate(PARTS):
    ln = sum(b - a for a, b in pics)
    f = f'{tmp}/a{pi:02d}.wav'
    if aud == 'sync':
        src, a0 = PHONE, pics[0][0]
    else:
        src, a0 = VO, aud[0]
    run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{a0:.3f}', '-i', src, '-t', f'{ln:.3f}', '-vn', '-ac', '2',
         '-ar', '48000', '-af', 'highpass=f=80,loudnorm=I=-16:TP=-1.5:LRA=7,afade=in:d=0.03,'
         f'afade=out:st={ln-0.06:.3f}:d=0.06', f])
    afiles.append(f)
    t += ln
cl = ''.join(f'[{i}:a]' for i in range(len(afiles)))
run(['ffmpeg', '-v', 'error', '-y', *sum((['-i', f] for f in afiles), []),
     '-filter_complex', f'{cl}concat=n={len(afiles)}:v=0:a=1[a]', '-map', '[a]', f'{tmp}/voice.wav'])
run(['ffmpeg', '-v', 'error', '-y', '-i', f'{tmp}/voice.wav', '-stream_loop', '-1', '-i', MUSIC,
     '-filter_complex',
     f'[1:a]atrim=0:{total:.3f},volume=0.5,afade=out:st={total-2:.3f}:d=2[m];'
     '[m][0:a]sidechaincompress=threshold=0.02:ratio=10:attack=60:release=450[md];'
     '[0:a][md]amix=inputs=2:normalize=0,alimiter=limit=0.89[a]',
     '-map', '[a]', '-t', f'{total:.3f}', f'{tmp}/mix.wav'])

run(['ffmpeg', '-v', 'error', '-y', '-i', f'{tmp}/pic.mp4', '-i', f'{tmp}/mix.wav', '-map', '0:v', '-map', '1:a',
     '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT])
print(OUT, f'{total:.2f}s')
