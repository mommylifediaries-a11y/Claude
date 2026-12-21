"""iD Fresh Idly & Dosa Batter reel (v3): her compiled phone reel, her shot order, her voice-over laid on it word by word.

Usage: WORK=/scratch python3 edit.py PHONE.mp4 VO.mp4 OUT.mp4 [height]   (960 = preview, 3840 = final)
PHONE = her Drive file video-output-E3545E0A-...-1.mp4 (2158x3840, 106 s, her own sync sound on the talking shots)
VO    = her Drive file C0373.mp4 (camera covered, voice-over sound only)

Her rules (v1, v2 notes): keep her shot order (the idli process and the dosa process run as she built them), only
shortened into fast cuts; never break a line while she speaks (cuts in the voice only fall in her pauses); no dead air;
no music; where her reel has no shot for a line, ask her (a placeholder card marks the spot until she sends one).
"""
import os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont

PHONE, VO, OUT = sys.argv[1:4]
UDVIR = os.environ.get('UDVIR')   # her clip C0249.mov: Udvir eating dosa at the table (2.7 s, 100 fps)
H = int(sys.argv[4]) if len(sys.argv) > 4 else 960
W = H * 9 // 16
FPS = 30
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, 'fonts', 'DMSerifDisplay-Regular.ttf')
GRADE = 'eq=contrast=1.04:saturation=1.07:gamma=0.98,vignette=PI/6'
KEEP_PAUSE = 0.12          # a pause inside a voice-over sentence is shortened to this
VO_GAP = 0.12              # breath between two voice-over sentences

# Pauses in the voice-over (silencedetect -32 dB, 0.18 s), from C0373.mp4.
VO_PAUSES = [(0.13, 1.35), (9.43, 9.86), (14.44, 14.95), (15.99, 16.27), (17.05, 17.77), (20.96, 21.43),
             (22.71, 22.90), (24.47, 24.69), (27.22, 27.92), (29.26, 29.45), (30.88, 31.94), (34.77, 34.99),
             (37.93, 38.43), (45.16, 45.71), (51.40, 51.86), (52.19, 52.57), (55.94, 57.30), (64.17, 64.61),
             (67.00, 67.57), (69.74, 69.96)]

# The reel, in her order. ('sync', in, out): her own shot and sound. ('vo', (start, end in C0373), shots):
# a voice-over sentence over her shots, each shot (word time in C0373, phone in-point) starting on its word.
# A phone in-point of None is the placeholder card for a shot she will send.
SEQ = [
    ('sync', 0.0, 18.83),                    # her to camera: "Roz subah tiffin mein kya pack karna hai..."
    ('vo', (1.36, 9.43), [(1.36, None),      # "South Indian food is one thing my Udvir absolutely loves"  her Udvir clip
                          (4.45, 18.83),     # "Isliye main apne kitchen mein"  the pack in her hands
                          (6.52, 103.05)]),  # "iD Fresh Idli & Dosa Batter hamesha rakhti hoon"  the pack
    ('vo', (9.86, 18.30), [(9.86, 20.95),    # "It's so convenient..."           the pack opens
                           (11.55, 22.70),   # "...baar baar batter banane ki"  ladle into the pack
                           (13.00, 24.20),   # "...tension nahi rehti"           batter pours off the ladle
                           (15.32, 26.18)]), # "Bas pack kholo aur idli aur dosa" batter into the idli plates
    # idli process, fast cuts in her order
    ('vo', (21.43, 27.22), [(21.43, 28.65),  # "Aaj main bana rahi hoon"        corn petals
                            (22.20, 30.40),  #                                 corn on the second idli
                            (22.90, 32.10),  # "mere special"                   raisin eyes
                            (23.55, 35.25),  #                                 lid off the steamer
                            (24.05, 37.15),  # "Sunflower Idlis"                the steamed idlis
                            (25.35, 38.70),  # "Panda Idlis"                    lifted out
                            (25.95, 41.60),  #                                 panda idli pulled apart
                            (26.45, 43.90)]),# "& my Rainbow Dosa"              dosa process starts: beet batter
    # dosa process, fast cuts in her order
    ('vo', (38.43, 45.16), [(38.43, 46.35),  # "Ek hi batter se"                pink batter by the pack
                            (39.10, 47.70),  # "itni saari varieties"           white, green, pink
                            (39.85, 51.45),  # "aur mere bachche ka"            green batter
                            (40.60, 53.45),  #                                 she pours at the table
                            (41.30, 55.20),  # "regular breakfast aur lunch"    rainbow swirl on the tawa
                            (42.70, 60.60),  # "ban jaate hain"                 the swirl spreads
                            (43.50, 63.45),  # "more"                           turned
                            (44.10, 64.97)]),# "exciting"                       the folded rainbow dosa
    # packing, with her trust line under it (her pick)
    ('vo', (45.71, 51.40), [(45.71, 72.55),  # "Mujhe iD par isliye trust hai"  packing the tiffin
                            (46.55, 75.05),  # "kyunki iska batter"            idlis in the box
                            (47.45, 77.70),  # "fresh aur tasty hai"            chutney
                            (48.35, 79.10),  #                                 tomato chutney
                            (49.15, 80.30),  # "ismein koi preservatives"       the packed box
                            (50.30, 83.35)]),# "nahi hai"                       dosa into the yellow box
    ('sync', 68.40, 72.42),                  # her: "aur taste aur quality har baar consistently achhi rehti hai"
    ('sync', 85.05, 88.32),                  # her: "...mera morning rush bhi easily manage ho gaya"
    ('sync', 89.30, 101.21),                 # sofa: "ek mom ko sabse zyada khushi... So moms, do try..."
    ('sync', 101.43, 103.00),                # the pack, end words
]
TRANS = {}                 # her v3 note: fast cuts; no added transitions
TEXTS = [((95.3, 97.13), ['"Mumma,', 'Bahut', 'Tasty Tha!"'], 0.64),   # beside her head, not over it
         ((101.55, 103.0), ['Try iD Fresh', 'Idly & Dosa Batter'], 0.47)]
PLACEHOLDER = ['Udvir Ka Shot', 'Yahan Aayega']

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


def text_png(lines, path, cx, bg=None, cy=0.16):
    im = Image.new('RGBA', (W, H), bg or (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    size = int(H * 0.05)
    f = ImageFont.truetype(FONT, size)
    y = int(H * cy)
    for ln in lines:
        w = d.textlength(ln, font=f)
        x = W * cx - w / 2
        for o in range(1, 4):
            d.text((x + o, y + o), ln, font=f, fill=(40, 25, 10, 90))
        d.text((x, y), ln, font=f, fill=(255, 244, 226, 255))
        y += int(size * 1.15)
    im.save(path)


# ---- 1. the timeline: pictures (phone in-point or None, length, kind) and sound pieces (file, in, length)
pics, sounds = [], []
for item in SEQ:
    if item[0] == 'sync':
        _, a, b = item
        pics.append((a, b - a, 'sync')); sounds.append((PHONE, a, b - a))
        continue
    _, (a, b), shots = item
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

acc, frames = 0.0, []          # snap to whole frames, keeping the running total exact
for pin, ln, kind in pics:
    n = round((acc + ln) * FPS) - round(acc * FPS)
    frames.append((None if pin is None else snap(pin), n, kind)); acc += ln
TOTAL = sum(n for _, n, _ in frames) / FPS

# ---- 2. pictures, joined with plain cuts
pieces = []
for k, (pin, n, kind) in enumerate(frames):
    f = f'{tmp}/v{k:03d}.mp4'
    if pin is None and UDVIR:      # her clip, slowed just enough to fill the line (shot at 100 fps)
        run(['ffmpeg', '-v', 'error', '-y', '-i', UDVIR, '-vf', f'scale={W}:{H},setpts=PTS*{n / FPS / 2.70:.4f},'
             f'fps={FPS},{GRADE}', '-frames:v', str(n), '-an', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18',
             '-pix_fmt', 'yuv420p', f])
        pieces.append(f); continue
    if pin is None:
        png = f'{tmp}/ph{k}.png'; text_png(PLACEHOLDER, png, 0.5, bg=(46, 38, 32, 255), cy=0.45)
        run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-framerate', str(FPS), '-i', png, '-frames:v', str(n),
             '-vf', f'scale={W}:{H},format=yuv420p', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', f])
        pieces.append(f); continue
    ln = n / FPS
    vf, extra = f'scale={W}:{H},fps={FPS},{GRADE}', []
    for (ta, tb), lines, cx in TEXTS:
        if kind == 'sync' and pin <= ta < pin + ln:
            png = f'{tmp}/t{k}.png'; text_png(lines, png, cx)
            st, en = ta - pin, min(tb, pin + ln) - pin
            extra = ['-loop', '1', '-framerate', str(FPS), '-t', f'{ln:.3f}', '-i', png]
            vf = (f'[0:v]{vf}[b];[1:v]format=rgba,fade=in:st={st:.3f}:d=0.2:alpha=1,'
                  f'fade=out:st={en - 0.2:.3f}:d=0.2:alpha=1[t];[b][t]overlay=0:0')
    run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{pin:.3f}', '-t', f'{ln + 0.1:.3f}', '-i', PHONE, *extra,
         '-filter_complex' if extra else '-vf', vf, '-frames:v', str(n), '-an', '-c:v', 'libx264',
         '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', f])
    pieces.append(f)

inputs, chain = [], ''
for k, f in enumerate(pieces):
    inputs += ['-i', f]
    chain += f'[{k}:v]settb=AVTB,setpts=PTS-STARTPTS,fps={FPS},format=yuv420p,setsar=1[i{k}];'
chain += ''.join(f'[i{k}]' for k in range(len(pieces))) + f'concat=n={len(pieces)}:v=1:a=0[v]'
run(['ffmpeg', '-v', 'error', '-y', *inputs, '-filter_complex', chain, '-map', '[v]', '-c:v', 'libx264',
     '-preset', 'veryfast', '-crf', '20' if H < 2000 else '16', '-pix_fmt', 'yuv420p', f'{tmp}/pic.mp4'])

# ---- 3. sound: her voice only (no music), pieces end to end with tiny fades so no click, levelled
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
     '-af', 'loudnorm=I=-15:TP=-1.5:LRA=6,alimiter=limit=0.89', '-ar', '48000', f'{tmp}/voice.wav'])
run(['ffmpeg', '-v', 'error', '-y', '-i', f'{tmp}/pic.mp4', '-i', f'{tmp}/voice.wav', '-map', '0:v', '-map', '1:a',
     '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT])

t = 0                          # cut list for checking: output time, phone in-point, length
for pin, n, kind in frames:
    print(f'{t / FPS:6.2f}  phone {pin if pin is not None else -1:6.2f}  {n / FPS:4.2f}s  {kind}'); t += n
print(OUT, f'{TOTAL:.2f}s')
