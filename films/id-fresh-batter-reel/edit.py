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
GRADE = 'null'              # her v6 note: no added darkness; her footage keeps its own look
KEEP_PAUSE = 0.12          # a pause inside a voice-over sentence is shortened to this
VO_GAP = 0.12              # breath between two voice-over sentences

# Pauses in the voice-over (silencedetect -32 dB, 0.18 s), from C0373.mp4.
VO_PAUSES = [(0.13, 1.35), (9.43, 9.86), (14.44, 14.95), (15.99, 16.27), (17.05, 17.77), (20.96, 21.43),
             (22.71, 22.90), (24.47, 24.69), (27.22, 27.92), (29.26, 29.45), (30.88, 31.94), (34.77, 34.99),
             (37.93, 38.43), (45.16, 45.71), (51.40, 51.86), (52.19, 52.57), (55.94, 57.30), (64.17, 64.61),
             (67.00, 67.57), (69.74, 69.96)]

# The reel, in her order. ('sync', in, out): her own shot and sound.
# ('vo', voice-over range(s) in C0373, groups): each group (word time in C0373, [phone (in, out), ...]) starts on its
# word; its shots share the time until the next group, in order, sped up together (her v4 note: quick shots) by up to
# MAX_SPEED; if there is more footage than that, each shot is trimmed to its middle. 'UDVIR' = her clip C0249.mov.
MAX_SPEED = 1.0            # her v6 note: speeding up made the shots judder; trim to the best part instead
SEQ = [
    ('sync', 0.0, 18.83),                       # her to camera: "Roz subah tiffin mein kya pack karna hai..."
    ('vo', (1.36, 9.43), [
        (1.36, ['UDVIR']),                      # "South Indian food is one thing my Udvir absolutely loves"
        (4.65, [(18.86, 20.90)]),               # "Isliye main apne kitchen mein"  (her v5 note) she puts the pack on the table
        (6.55, [(20.90, 22.67), (22.67, 24.17)])]),  # "iD Fresh Idli & Dosa Batter..." (her note) she opens it, shows the batter
    # One run of voice (three sentences, a short breath between them). Her v6 notes: the idli shots all fall before
    # "Rainbow Dosa"; the steam shot short; the decorating shots slower, joined by soft dissolves so they do not jump.
    ('vo', [(9.86, 14.50), (21.37, 27.28), (38.37, 45.16)], [   # (her note: the "Bas pack kholo" line is removed)
        (9.86, [(24.17, 26.17)]),               # "It's so convenient ki mujhe"   batter pours off the ladle
        (11.20, [(26.17, 28.60)]),              # "baar baar batter banane ki tension" (her note) batter into the idli mould
        (13.40, [(28.60, 30.37), (30.37, 31.80), (31.80, 35.20), (35.20, 37.13)], 1.0, True),  # "...nahi rehti / Aaj main bana rahi
                                                # hoon mere special"  corn petals, raisin eyes, steamer lid (back in, v8): soft dissolves
        (24.05, [(37.13, 38.63), (38.63, 41.57)], 1.0, True),  # "Sunflower Idlis"  steamed idlis (short, her note), lifted out
        (25.35, [(41.57, 43.87)], 1.0),         # "Panda Idlis"                    panda idli pulled apart; idli section ends here
        (26.45, [(43.87, 46.30), (46.30, 47.67), (47.67, 51.43), (51.43, 53.40), (53.40, 55.17),
                 (55.17, 60.57), (60.57, 63.40), (63.40, 64.97), (64.97, 68.33)])]),  # "& my Rainbow Dosa / Ek hi batter se
                                                # itni saari varieties... more exciting"  dosa process, quick cuts
    ('vo', (45.71, 51.40), [                    # packing, with her trust line under it (her pick)
        (45.71, [(72.50, 75.00), (75.00, 77.67), (77.67, 79.07), (79.07, 80.27), (80.27, 83.33), (83.33, 85.07)])]),
    ('sync', 68.40, 72.42),                     # her: "aur taste aur quality har baar consistently achhi rehti hai"
    ('sync', 85.05, 88.32),                     # her: "...mera morning rush bhi easily manage ho gaya"
    ('sync', 89.30, 101.21),                    # sofa: "ek mom ko sabse zyada khushi... So moms, do try..."
    ('sync', 101.43, 103.00),                   # the pack, end words
]
TRANS = {}                 # her v3 note: fast cuts; no added transitions
TEXTS = [((95.3, 97.13), ['"Mumma,', 'Bahut', 'Tasty Tha!"'], 0.64),   # beside her head, not over it
         ((101.55, 103.0), ['Try iD Fresh', 'Idly & Dosa Batter'], 0.47)]
PLACEHOLDER = ['Udvir Ka Shot', 'Yahan Aayega']

DZ = 6                     # dissolve length in frames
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


def jitter(path):
    """camera shake: mean frame-to-frame change of the picture's motion (phase correlation), smooth pans don't count"""
    import numpy as np
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-vf', 'scale=270:480,format=gray', '-f', 'rawvideo', '-'],
                         capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, 480, 270).astype(float)
    mv = []
    for a, b in zip(fr[:-1], fr[1:]):
        R = np.fft.fft2(a - a.mean()) * np.conj(np.fft.fft2(b - b.mean())); R /= np.abs(R) + 1e-9
        y, x = np.unravel_index(np.abs(np.fft.ifft2(R)).argmax(), R.shape)
        mv.append((x - 270 if x > 135 else x, y - 480 if y > 240 else y))
    mv = np.array([m for m in mv if abs(m[0]) + abs(m[1]) < 20], float)   # a jump this big is a cut, not shake
    return float(np.abs(np.diff(mv, axis=0)).sum(1).mean()) if len(mv) > 2 else 0.0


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
    _, ranges, shots = item
    ranges = ranges if isinstance(ranges, list) else [ranges]
    segs = [sg for a, b in ranges for sg in kept(a, b)]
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
    # Her v7 note (jerks, "the same shot again and again"): every shot keeps 2 frames clear of its neighbours in her
    # reel (no stray frame of the next shot), plays at normal speed, and is never slowed down: when a group's footage is
    # shorter than its words, the next group simply starts earlier; only the last group of a sentence may be slowed.
    M = 2 / FPS
    start = 0.0
    for g, (w, clips, *opt) in enumerate(shots):
        dz = opt[1] if len(opt) > 1 else False
        slot_end = out_t(shots[g + 1][0]) if g + 1 < len(shots) else total
        avail = slot_end - start
        if clips == ['UDVIR']:
            pics.append(('UDVIR', avail, 'vo', 1.0)); start = slot_end; continue
        last = g + 1 == len(shots)
        use = [(b - a - 2 * M) - (DZ / FPS if dz and c + 1 < len(clips) else 0) for c, (a, b) in enumerate(clips)]
        U = sum(use)
        if U >= avail or last:
            keep, speed = (avail / U, 1.0) if U >= avail else (1.0, U / avail)
            start = slot_end
        else:
            keep, speed = 1.0, 1.0
            start += U
        for c, ((a, b), u) in enumerate(zip(clips, use)):
            ln = u * keep
            pics.append((a + M + (u - ln) / 2, ln / speed, 'vo', speed, dz and c + 1 < len(clips)))

acc, frames = 0.0, []          # snap to whole frames, keeping the running total exact
for pin, ln, kind, *sp in pics:
    n = round((acc + ln) * FPS) - round(acc * FPS)
    frames.append((pin if isinstance(pin, str) else snap(pin), n, kind, sp[0] if sp else 1.0,
                   sp[1] if len(sp) > 1 else False)); acc += ln
TOTAL = sum(fr[1] for fr in frames) / FPS

# ---- 2. pictures, joined with plain cuts (soft 0.2 s dissolves inside a dissolve group)
pieces = []
for k, (pin, n, kind, speed, dz) in enumerate(frames):
    f = f'{tmp}/v{k:03d}.mp4'
    hd = DZ if dz else 0
    if pin == 'UDVIR':      # her clip, slowed just enough to fill the line (shot at 100 fps)
        run(['ffmpeg', '-v', 'error', '-y', '-i', UDVIR, '-vf', f'scale={W}:{H},setpts=PTS*{n / FPS / 2.70:.4f},'
             f'fps={FPS},{GRADE}', '-frames:v', str(n), '-an', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18',
             '-pix_fmt', 'yuv420p', f])
        pieces.append((f, n, 0)); continue
    if pin is None:
        png = f'{tmp}/ph{k}.png'; text_png(PLACEHOLDER, png, 0.5, bg=(46, 38, 32, 255), cy=0.45)
        run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-framerate', str(FPS), '-i', png, '-frames:v', str(n),
             '-vf', f'scale={W}:{H},format=yuv420p', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', f])
        pieces.append((f, n, 0)); continue
    ln = n / FPS
    SW, SH = (W, H) if H >= 1920 else (1080, 1920)   # stabilise at 1080p at least: the tracker misses at preview size
    trf, cands = f'{tmp}/s{k}.trf', ['']
    if kind == 'vo':           # her notes: shaky shots. Two-pass vid.stab; try three settings, keep the steadiest
        run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{pin:.3f}', '-t', f'{(ln + hd / FPS) * speed + 0.1:.3f}', '-i', PHONE,
             '-vf', f'scale={SW}:{SH},vidstabdetect=shakiness=10:accuracy=15:stepsize=4:result={trf}', '-f', 'null', '-'])
        cands += [f'vidstabtransform=input={trf}:{o}:interpol=bicubic,' for o in
                  ('smoothing=30:optzoom=1', 'smoothing=60:optzoom=1', 'smoothing=30:optzoom=0:zoom=6')]
    best = None
    for c, stab in enumerate(cands):
        vf, extra = f'scale={SW}:{SH},{stab}scale={W}:{H},setpts=PTS/{speed:.4f},fps={FPS},{GRADE}', []
        for (ta, tb), lines, cx in TEXTS:
            if kind == 'sync' and pin <= ta < pin + ln:
                png = f'{tmp}/t{k}.png'; text_png(lines, png, cx)
                st, en = ta - pin, min(tb, pin + ln) - pin
                extra = ['-loop', '1', '-framerate', str(FPS), '-t', f'{ln:.3f}', '-i', png]
                vf = (f'[0:v]{vf}[b];[1:v]format=rgba,fade=in:st={st:.3f}:d=0.2:alpha=1,'
                      f'fade=out:st={en - 0.2:.3f}:d=0.2:alpha=1[t];[b][t]overlay=0:0')
        fc = f if c == 0 else f'{tmp}/v{k:03d}s{c}.mp4'
        run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{pin:.3f}', '-t', f'{(ln + hd / FPS) * speed + 0.1:.3f}', '-i', PHONE,
             *extra, '-filter_complex' if extra else '-vf', vf, '-frames:v', str(n + hd), '-an', '-c:v', 'libx264',
             '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', fc])
        if len(cands) == 1: break
        j = jitter(fc)         # raw wins unless a stabilised take is clearly steadier
        if best is None or j < (0.8 if best[2] == 0 else 1.0) * best[0]: best = (j, fc, c)
        if c == 0: jr = j
    if best:
        print(f'  shot at {pin:6.2f}: shake raw {jr:.2f}, kept #{best[2]} {best[0]:.2f}', file=sys.stderr)
        f = best[1]
    pieces.append((f, n, hd))

inputs, chain = [], ''
for k, (f, n, hd) in enumerate(pieces):
    inputs += ['-i', f]
    chain += f'[{k}:v]settb=AVTB,setpts=PTS-STARTPTS,fps={FPS},settb=1/{FPS},format=yuv420p,setsar=1[i{k}];'
cur, t = '[i0]', pieces[0][1]
for k in range(1, len(pieces)):
    if pieces[k - 1][2]:
        chain += f'{cur}[i{k}]xfade=transition=fade:duration={pieces[k - 1][2] / FPS:.4f}:offset={t / FPS:.4f},settb=1/{FPS}[j{k}];'
    else:
        chain += f'{cur}[i{k}]concat=n=2:v=1:a=0,settb=1/{FPS}[j{k}];'
    cur, t = f'[j{k}]', t + pieces[k][1]
chain = chain.rstrip(';').replace(cur, '[v]') if False else chain + f'{cur}null[v]'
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
for pin, n, kind, speed, dz in frames:
    print(f'{t / FPS:6.2f}  phone {pin if not isinstance(pin, str) else -1:6.2f}  {n / FPS:4.2f}s  x{speed:.2f}  {kind}'); t += n
print(OUT, f'{TOTAL:.2f}s')
