"""iD Fresh Idly & Dosa Batter reel (v2): her phone rough-cut re-cut word by word to her voice-over.

Usage: WORK=/scratch python3 edit.py PHONE.mp4 VO.mp4 OUT.mp4 [height]   (960 = preview, 3840 = final)
PHONE = her Drive file video-output-E3545E0A-...-1.mp4 (2158x3840, 106 s, her own sync sound on the talking shots)
VO    = her Drive file C0373.mp4 (camera covered, voice-over sound only)

Rules from her v1 notes: never break a line while she speaks (cuts only fall in her pauses), no dead air
(every pause longer than 0.2 s is shortened), fast cuts: each B-roll shot lands on the word that names it.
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
GRADE = 'eq=contrast=1.04:saturation=1.07:gamma=0.98,vignette=PI/6'
KEEP_PAUSE = 0.12          # a pause in the voice-over is shortened to this
VO_GAP = 0.15              # breath between two voice-over sentences

# Pauses in the voice-over (silencedetect -32 dB, 0.18 s), from C0373.mp4.
VO_PAUSES = [(0.13, 1.35), (9.43, 9.86), (14.44, 14.95), (15.99, 16.27), (17.05, 17.77), (20.96, 21.43),
             (22.71, 22.90), (24.47, 24.69), (27.22, 27.92), (29.26, 29.45), (30.88, 31.94), (34.77, 34.99),
             (37.93, 38.43), (45.16, 45.71), (51.40, 51.86), (52.19, 52.57), (55.94, 57.30), (64.17, 64.61),
             (67.00, 67.57), (69.74, 69.96)]

# Voice-over sentences used (start, end in C0373), each with its pictures: (word time in C0373, phone in-point).
# A picture starts on its word and runs until the next picture's word.
VO_BLOCK = [
    ((1.36, 9.43), [(1.36, 35.30),    # "South Indian food..."        she lifts the steamer lid, smiling
                    (2.85, 41.57),    # "...my Udvir absolutely loves" panda idli pulled apart
                    (4.45, 18.83),    # "Isliye main apne kitchen mein" the pack in her hands
                    (6.25, 101.60)]), # "iD Fresh Idli & Dosa Batter hamesha rakhti hoon" the pack
    ((9.86, 18.30), [(9.86, 53.28),   # "It's so convenient"           at the table with the pack
                     (11.75, 22.67),  # "baar baar batter banane ki tension nahi" ladle into the pack
                     (13.00, 24.17),  #                                batter pours off the ladle
                     (14.95, 20.90),  # "Bas pack kholo"               the pack opens
                     (16.27, 26.17)]),# "aur idli aur dosa"            batter into the idli plates
    ((21.43, 27.22), [(21.43, 37.13), # "Aaj main bana rahi hoon"      the steamer opens on the idlis
                      (22.90, 38.63), #                                idlis lifted out
                      (24.05, 28.60), # "Sunflower Idlis"              corn petals
                      (25.35, 31.80), # "Panda Idlis"                  raisin eyes
                      (26.45, 55.17)]),# "& my Rainbow Dosa"           rainbow batter swirled on the tawa
    ((38.43, 45.16), [(38.43, 57.10), (39.75, 47.67), # "Ek hi batter se itni saari varieties" white, green, pink batters
                      (40.95, 60.57), # "mere bachche ka breakfast aur lunch"  the swirl spreads
                      (43.15, 64.97)]),# "...more exciting"            the folded rainbow dosa
    ((45.71, 51.40), [(45.71, 51.43), # "Mujhe iD par isliye trust hai" green batter by the pack
                      (47.55, 63.40), # "batter fresh aur tasty hai"   dosa turned on the tawa
                      (49.15, 46.30), # "ismein koi preservatives"     pink batter by the pack
                      (50.30, 30.37)]),# "...nahi hai"                 fresh white batter in the plates
]
TAIL = [  # after the voice-over block, in her order: (phone in, phone out, 'sync' sound or None)
    (68.40, 72.42, 'sync'),   # her: "taste aur quality har baar consistently achhi rehti hai"
    (72.90, 73.70, None),     # packing montage, quick cuts on the music
    (75.30, 76.20, None),
    (77.90, 78.70, None),
    (79.20, 80.00, None),
    (80.60, 81.40, None),
    (83.50, 84.40, None),
    (85.05, 88.32, 'sync'),   # her: "...mera morning rush bhi easily manage ho gaya"
    (89.30, 90.17, 'sync'),   # on the sofa
    (90.17, 101.21, 'sync'),  # "ek mom ko sabse zyada khushi... tiffin khaali aaye... So moms, do try..."
    (101.43, 103.80, 'sync'), # the pack, end words
]
HEAD = (0.0, 18.83)           # her to camera: "Roz subah tiffin mein kya pack karna hai..."

# transitions only where one part of the story hands over to the next; everything else is a cut on a word
TRANS = {'head>vo': ('smoothleft', 0.3), 'vo>tail0': ('fade', 0.3), 'tail0>tail1': ('smoothleft', 0.27),
         'tail8>tail9': ('fade', 0.33)}
TEXTS = [((95.3, 97.13), ['"Mumma,', 'Bahut', 'Tasty Tha!"'], 0.64),   # beside her head, not over it
         ((101.7, 103.8), ['Try iD Fresh', 'Idly & Dosa Batter'], 0.47)]

snap = lambda x: round(x * FPS) / FPS
tmp = tempfile.mkdtemp(prefix='idf_', dir=os.environ.get('WORK'))


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit('ffmpeg failed:\n' + r.stderr[:1500])


def kept(a, b):
    """parts of [a, b] of the voice-over with each long pause shortened to KEEP_PAUSE"""
    out, cur = [], a
    for s, e in VO_PAUSES:
        if s >= a and e <= b and e - s > KEEP_PAUSE:
            out.append((cur, s + KEEP_PAUSE / 2)); cur = e - KEEP_PAUSE / 2
    out.append((cur, b))
    return out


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


# ---- 1. build the timeline: pictures (phone in, length, part) and sound pieces (file, in, length)
pics, sounds = [], []
pics.append((HEAD[0], HEAD[1] - HEAD[0], 'head')); sounds.append((PHONE, HEAD[0], HEAD[1] - HEAD[0]))
for si, ((a, b), shots) in enumerate(VO_BLOCK):
    segs = kept(a, b)
    def out_t(t, segs=segs):          # time inside this sentence after its pauses are shortened
        acc = 0.0
        for s, e in segs:
            if t <= e: return acc + max(0.0, t - s)
            acc += e - s
        return acc
    total = sum(e - s for s, e in segs) + VO_GAP
    for (s, e) in segs:
        sounds.append((VO, s, e - s))
    sounds.append((None, 0, VO_GAP))
    for k, (w, pin) in enumerate(shots):
        t0 = 0.0 if k == 0 else out_t(w)
        t1 = out_t(shots[k + 1][0]) if k + 1 < len(shots) else total
        pics.append((pin, t1 - t0, 'vo'))
for k, (a, b, snd) in enumerate(TAIL):
    pics.append((a, b - a, f'tail{k}'))
    sounds.append((PHONE if snd else None, a, b - a))

# snap every picture to whole frames, keeping the running total exact
acc, frames = 0.0, []
for pin, ln, part in pics:
    n = round((acc + ln) * FPS) - round(acc * FPS)
    frames.append((snap(pin), n, part)); acc += ln
TOTAL = sum(n for _, n, _ in frames) / FPS

# ---- 2. pictures (a handle after a piece where a transition follows)
pieces = []
for k, (pin, n, part) in enumerate(frames):
    nxt = frames[k + 1][2] if k + 1 < len(frames) else None
    key = f"{'vo' if part == 'vo' else part}>{'vo' if nxt == 'vo' else nxt}"
    tr = TRANS.get(key) if nxt is not None and part != nxt else None
    handle = round(tr[1] * FPS) if tr else 0
    ln = (n + handle) / FPS
    f = f'{tmp}/v{k:03d}.mp4'
    vf, extra = f'scale={W}:{H},fps={FPS},{GRADE}', []
    for (ta, tb), lines, cx in TEXTS:
        if part != "vo" and pin <= ta < pin + n / FPS:
            png = f'{tmp}/t{k}.png'; text_png(lines, png, cx)
            st, en = ta - pin, min(tb, pin + n / FPS) - pin
            extra = ['-loop', '1', '-framerate', str(FPS), '-t', f'{ln:.3f}', '-i', png]
            vf = (f'[0:v]{vf}[b];[1:v]format=rgba,fade=in:st={st:.3f}:d=0.25:alpha=1,'
                  f'fade=out:st={en - 0.25:.3f}:d=0.25:alpha=1[t];[b][t]overlay=0:0')
    run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{pin:.3f}', '-t', f'{ln:.3f}', '-i', PHONE, *extra,
         '-filter_complex' if extra else '-vf', vf, '-frames:v', str(n + handle), '-an', '-c:v', 'libx264',
         '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', f])
    pieces.append((f, n, handle, tr))

inputs, chain = [], ''
for k, (f, n, handle, tr) in enumerate(pieces):
    inputs += ['-i', f]
    chain += f'[{k}:v]settb=AVTB,setpts=PTS-STARTPTS,fps={FPS},settb=1/{FPS},format=yuv420p,setsar=1[i{k}];'
cur, t = '[i0]', pieces[0][1]
for k in range(1, len(pieces)):
    prev_tr = pieces[k - 1][3]
    if prev_tr:
        chain += f'{cur}[i{k}]xfade=transition={prev_tr[0]}:duration={prev_tr[1]}:offset={t / FPS:.4f},settb=1/{FPS}[j{k}];'
    else:
        chain += f'{cur}[i{k}]concat=n=2:v=1:a=0,settb=1/{FPS}[j{k}];'
    cur = f'[j{k}]'; t += pieces[k][1]
run(['ffmpeg', '-v', 'error', '-y', *inputs, '-filter_complex', chain.rstrip(';'), '-map', cur, '-c:v', 'libx264',
     '-preset', 'veryfast', '-crf', '20' if H < 2000 else '16', '-pix_fmt', 'yuv420p', f'{tmp}/pic.mp4'])

# ---- 3. sound: the pieces end to end (short fades so no click), levelled; the piano bed ducked under
afiles = []
for k, (src, a, ln) in enumerate(sounds):
    f = f'{tmp}/a{k:03d}.wav'
    if src is None:
        run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo', '-t', f'{ln:.4f}', f])
    else:
        run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{a:.4f}', '-t', f'{ln:.4f}', '-i', src, '-vn', '-ac', '2',
             '-ar', '48000', '-af', f'highpass=f=80,afade=in:d=0.012,afade=out:st={max(0, ln - 0.012):.4f}:d=0.012', f])
    afiles.append(f)
with open(f'{tmp}/alist.txt', 'w') as fh:
    fh.writelines(f"file '{f}'\n" for f in afiles)
run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{tmp}/alist.txt',
     '-af', 'loudnorm=I=-15:TP=-1.5:LRA=6', '-ar', '48000', f'{tmp}/voice.wav'])
run(['ffmpeg', '-v', 'error', '-y', '-i', f'{tmp}/voice.wav', '-stream_loop', '-1', '-i', MUSIC,
     '-filter_complex',
     f'[1:a]atrim=0:{TOTAL:.3f},volume=0.5,afade=out:st={TOTAL - 2:.3f}:d=2[m];'
     '[m][0:a]sidechaincompress=threshold=0.02:ratio=10:attack=60:release=450[md];'
     '[0:a][md]amix=inputs=2:normalize=0,alimiter=limit=0.89[a]',
     '-map', '[a]', '-t', f'{TOTAL:.3f}', f'{tmp}/mix.wav'])
run(['ffmpeg', '-v', 'error', '-y', '-i', f'{tmp}/pic.mp4', '-i', f'{tmp}/mix.wav', '-map', '0:v', '-map', '1:a',
     '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT])

# cut list for checking: output time, phone in-point, length
t = 0
for pin, n, part in frames:
    print(f'{t / FPS:6.2f}  phone {pin:6.2f}  {n / FPS:4.2f}s  {part}'); t += n
print(OUT, f'{TOTAL:.2f}s')
