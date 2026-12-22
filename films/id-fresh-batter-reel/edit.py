"""iD Fresh Idly & Dosa Batter reel (v3): her compiled phone reel, her shot order, her voice-over laid on it word by word.

Usage: WORK=/scratch python3 edit.py PHONE.mp4 VO.mp4 OUT.mp4 [height]   (960 = preview, 3840 = final)
PHONE = her Drive file video-output-E3545E0A-...-1.mp4 (2158x3840, 106 s, her own sync sound on the talking shots)
VO    = her Drive file C0373.mp4 (camera covered, voice-over sound only)

Her rules (v1, v2 notes): keep her shot order (the idli process and the dosa process run as she built them), only
shortened into fast cuts; never break a line while she speaks (cuts in the voice only fall in her pauses); no dead air;
no music; where her reel has no shot for a line, ask her (a placeholder card marks the spot until she sends one).
"""
import os, shutil, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import colorsafe  # v36: accurate BT.709 both ways
from PIL import Image, ImageDraw, ImageFilter, ImageFont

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
HOLD = {}                  # v40 (her note: no gaps): the held beat before 'and my Rainbow Dosa' is gone       # v23: voice-over time -> seconds held with no words (the panda torn open, on its beat)
MAX_SPEED = 1.0            # her v6 note: speeding up made the shots judder; trim to the best part instead
SEQ = [
    ('sync', 0.0, 18.83, [],                          # v19 (her note): the reel opens on her, no food shot first
     [2.10, 5.10, 6.95, 10.67, 16.40]),        # v16 (her note: the start is all talking angles, put the effects
                                                      # there): her 4 angles, each split into a wide and a tight framing   # hook (v15): her first words over the packed tiffin (a tiffin shot
                                                      # the packing part no longer uses)                                           # her own cuts: each gets a move (v14)   # her to camera: "Roz subah tiffin mein kya pack karna hai..."
                                                # v13 hook: her first words play over the rainbow batter swirl and the
                                                # packed tiffin (parts no other shot uses), then cut to her
    ('vo', (1.36, 9.43), [
        (1.36, ['UDVIR']),                      # "South Indian food is one thing my Udvir absolutely loves"
        (4.65, [(18.86, 20.90)]),               # "Isliye main apne kitchen mein"  (her v5 note) she puts the pack on the table
        (6.55, [(20.90, 22.67), (23.10, 24.17)])]),  # "iD Fresh Idli & Dosa Batter..." (her note) she opens it, shows the batter
    # One run of voice (three sentences, a short breath between them). Her v6 notes: the idli shots all fall before
    # "Rainbow Dosa"; the steam shot short; the decorating shots slower, joined by soft dissolves so they do not jump.
    ('vo', [(9.86, 14.50), (21.37, 27.28), (38.37, 45.16)], [   # (her note: the "Bas pack kholo" line is removed)
        # v19 (her notes): every shot on the words she says; her decorating shots (eyes, nose) and the two dosa shots
        # on the pan are back; the three-dish frame is gone; the panda idli torn open (how soft it is) lands on a beat.
        # v38 (iD's note: 'batter looks thin here'): the batter pouring off the ladle is replaced by her new clip (her
        # pouring the batter at the table), in the same slot, so every idli shot stays on its word
        # v40 (her note: the introduction shows only the mould being set up, nothing finished; her pouring clip
        # out): the batter into the mould runs from "It's so convenient" to "...tension hi nahi rehti" (slow)
        # v41 (her note: the pour was too long): the pour shorter, then the corn petals going round the mould
        # v42 (her note: no long corn struggle, one neat corn shot): the pour, then one short neat corn shot
        (9.86, [(26.17, 28.60), (29.15, 29.95), (31.90, 33.40)]),   # v43 (her note: 0:28-0:30 one shot too long): pour shorter, corn, raisins on   # "It's so convenient ki mujhe baar baar batter banane ki..."  pour, corn
        # v20 (her notes): the corn only a glimpse; the panda runs until its nose is on; the dosa in her order:
        # colours mixed, poured on the pan, the swirl, the dosa on the pan, flipped
        # v21 (her notes): the panda torn open only a moment, on "panda idlis"; on "rainbow dosa" her three mixing
        # shots share one screen (red stirred, green stirred, white poured), held through "itni saari varieties"
        # v42: the sunflower face (eyes, nose) runs from "main bana rahi hoon" through "Sunflower Idlis"
        (21.42, [(30.37, 31.80)]),              # "main bana rahi hoon mere special Sunflower Idlis"  the sunflower face
        # v23 (her notes): the panda a little longer; the panda torn open gets its own beat (HOLD: a moment with
        # no words under it) before "and my rainbow dosa"
        (24.09, [(34.03, 35.20)]),              # "Panda Idlis"   v43: the panda done (its raisins went on earlier)
        # v40 (her note): the idli torn open moves to "taste aur quality"; no held beat here any more
        (26.18, ['SPLIT']),                     # "Rainbow Dosa... itni saari varieties"  red and green mixed, two halves
        # v32 (her note, DOSA_C): the rings built up one colour at a time, only shots without her hands:
        # pink (her clip C0316.mov), green, yellow, white (her clip C0316.mp4), then the swirl with its orange ring
        *([(40.40, ['C16PINK']),                 # "...ke"                                 pink batter on the tawa
           (40.95, [(56.05, 56.50)]),            #                                         green ring round the pink
           (41.60, ['C16YEL']),                  # "regular breakfast aur lunch"           yellow in the middle
           (42.28, ['C16WHITE']),                #                                         white in the middle
           (42.95, [(60.57, 63.40)]),            # "ban jaate hain more exciting"          the swirl, orange ring
           (43.95, [(66.40, 68.30)])]            # "...more exciting"                      the cooked dosa lying on the pan
          if os.environ.get('DOSA_C') else
          [# v38 (iD's note: 'this shot isn't looking good'): the pour on the pan is gone; the swirl starts on "...ke"
           *([(40.40, [(59.30, 60.57), (60.57, 61.35)]),   # v32 (her pick): her own pour and swirl shots as before,
              # v40 (her script): "regular breakfast" the cooked dosa (short), "aur lunch" her setting the idli stand
              # down on the table, "ban jaate hain more exciting" both finished dishes in one screen, dosa over idlis
              (41.60, [(63.45, 64.95)]),       # v42 (her note: the pan jerked between the dosa shots): the cooked
                                               # dosa from the take framed like the swirl, so the pan stays put
              # v42 (her note): on "aur lunch" she lifts the steamer lid, then sets the idli stand down, quicker
              # v43 (her note): the stand already down, her hand pulls back and the four idlis show
              (42.60, [(35.25, 37.05), (40.30, 41.48)])]   # v44 check: the lid from 35.25 (35.17 had a panda frame)
             if os.environ.get('DOSA_D') else
             [(41.60, [(59.30, 60.57), (60.57, 63.40)]),   # v32 idea B (her note: no spatula shot): the finished swirl held longer
              (43.70, [(66.40, 68.30)])]                # "...more exciting"  the cooked dosa lying on the pan, swirl melts into it
             if os.environ.get('DOSA_B') else
             [(41.60, [(59.30, 60.57), (60.57, 61.35)]),   # v23 (her note: blur): the swirl's sharp part              # "regular breakfast aur lunch"           the rainbow swirl
              (42.95, [(63.40, 64.97)])])])]),   # "ban jaate hain more exciting"  the dosa on the pan, spatula on it (v30: her note, the flip shot removed)
    ('vo', (45.71, 51.40), [                    # packing, with her trust line under it (her pick)
        # v38 (iD's note: stay longer on the chutney): her new chutney clip, about 2 s
        # v38 (her clip C0346): the packed tiffin up close after the chutney, in place of the idlis going in
        # v38 (her notes): her script's order; the chutney (her new clip) longer, on "fresh aur tasty hai"; the dosa on
        # "Ismein koi preservatives nahi hai"; no pauses added
        # v41 (her note: the chutney longer): packing, idlis in, the chutney (2.6 s), the dosa on "preservatives"
        (45.71, [(72.50, 75.00)]), (46.71, [(75.00, 77.67)]), (47.71, ['C45CHUT']), (50.31, [(83.33, 85.07)])]),   # v15: one tiffin shot each
    ('sync', 68.40, 72.42, [(68.40, [('C46TIFFIN', 1.25), (42.04, 1.45)])]),   # v40 (her note): tiffin close-up, idli torn open, then her   # her: "aur taste aur quality har baar consistently achhi rehti hai"
                                                # v38: her tiffin close-up for the first second, her voice running on
    ('sync', 85.05, 88.32),                     # her: "...mera morning rush bhi easily manage ho gaya"
    # v23 (her notes): the silent sofa moment before "ek mom ko" is gone; the pack comes in on "iD Fresh" under her
    # voice and the reel ends on her last word, no longer
    ('sync', 90.17, 101.21, [(98.10, [(103.48, 3.11, 0.84)])], [96.05, 97.13]),   # v47: 96.05 a closer cut on the empty tiffin   # v17 (her pick 8): Udvir on "tiffin khaali aaye"
                      # sofa: "ek mom ko sabse zyada khushi... So moms, do try..."
]
# Her v11 note (the dosa jerk): her reel has cuts the first shot list missed, at 34.03, 49.37, 56.93, 58.67, 66.33 and
# 103.40 (found by frame difference); every shot range above now stays inside one real shot.
SLOW = {29.15: 0.6, 34.03: 0.52, 24.17: 0.625, 30.37: 0.49}   # v42: the idli stand set down quicker (1.35x)   # v27 (her note): the idli torn at its own speed   # v25: one clean corn placed, the idli torn in slow motion   # v17 (her pick 5): the batter pours in slow motion (frames made in between)
RAMP_MIN = 0.25            # v18 (cinematic): a speed ramp, full speed -> x0.25 in the middle of the pour -> full speed
UPARTS = {'UDVIR': (0.0, 1.9), 'UDVIR2': (1.9, 2.7)}   # her Udvir clip, in two parts: first bite / happy chewing
# v32 (her note): her clips C0316 (upright), the swirl ones framed on the tawa: (file, in, out, crop)
C16 = os.environ.get('C16DIR', '')
EXTS = {'C16PINK': (os.path.join(C16, 'C0316.mov'), 0.8, 1.5, 'null'),                         # pink on the tawa (100 fps, upright)
        'C16YEL': (os.path.join(C16, 'C0316.mp4'), 0.3, 1.0, 'crop=600:1066:60:130'),          # yellow in the middle
        'C16WHITE': (os.path.join(C16, 'C0316.mp4'), 8.3, 9.0, 'crop=600:1066:60:130'),        # white in the middle
        # v38 (her new clips, 720x1280 at 100 fps, upright): the chutney spooned into the tiffin; her pouring batter
        'C45CHUT': (os.environ.get('C0345', ''), 6.3, 8.9, 'null'),
        'C02POUR': (os.environ.get('C0302', ''), 5.1, 6.6, 'null'),
        'C46A': (os.environ.get('C0346', ''), 0.3, 3.8, 'null'),
        'C46TIFFIN': (os.environ.get('C0346', ''), 2.0, 5.6, 'null')}   # the packed tiffin up close (838x1490)
# v17 (her pick 3), the three-dish frame, top to bottom: (phone in, out, zoom, centre x, centre y)
# v18 (her note: the dosa and idli were cut off): each band is framed so the whole dish shows
# (zoom below 1: the whole dish, with a soft blurred copy of the same shot filling the sides)
# v22 (her note): the screen in two halves, each her mixing in order: top, white batter poured onto the beetroot and
# stirred red; bottom, white batter poured onto the green chutney and stirred green. Each half: (height share,
# [(phone in, out, zoom, centre x, centre y), ...] played one after the other)
# v42 (her note: the two katoris were not in sync, the change between shots abrupt): both halves use the same
# moments (white batter streaming in 1.15 s, then stirring 1.3 s), so they pour and stir together and change together
SPLIT = [(0.5, [(45.00, 46.15, 1.0, 0.5, 0.45), (46.30, 47.60, 1.0, 0.5, 0.47)]),   # red
         (0.5, [(49.95, 51.10, 1.0, 0.5, 0.47), (51.45, 52.75, 1.0, 0.5, 0.52)])]   # green
SPLIT2 = [(0.5, [(66.45, 68.25, 1.0, 0.5, 0.55)]),    # v40: the cooked rainbow dosa
          (0.5, [(37.18, 38.58, 1.0, 0.5, 0.5)])]     #      the steamed sunflower and panda idlis
SPLIT_CUT = 0.47           # share of the split before both halves cut from the pour to the stirring
SHAKY = {20.90, 41.57}    # her v8 note: pack opening, panda break shake in her footage: use their steadiest part
NOSOUND = [(89.30, 90.17), (101.43, 106.10)]   # stretches of her reel with no sound at all (her v9 check)
TRANS = {}                 # her v3 note: fast cuts; no added transitions
TEXTS = []                 # v17: all words on screen are in the pop-in layer (WORDS below)
PLACEHOLDER = ['Udvir Ka Shot', 'Yahan Aayega']

DZ = 6                     # dissolve length in frames
ZMAX = 1.03                # v36 (her pick): the slow zooms stay tiny (3% at most) so her shots keep their crispness
NOSTAB = True              # v36: no steadying (it zooms in and resamples); her shots as filmed
snap = lambda x: round(x * FPS) / FPS
tmp = os.environ.get('REUSE') or tempfile.mkdtemp(prefix='idf_', dir=os.environ.get('WORK'))   # REUSE: a previous run's folder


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


WEIGHT = {79.07: 1.8}      # v38 (iD's note): stay a little longer on the chutney pour (it also plays in slow motion)


def fair(use, avail, w=None):
    """share the time equally between the shots (a shot shorter than its share keeps all of it), so no shot flashes"""
    w = w or [1.0] * len(use)
    lens, left, todo = [0.0] * len(use), avail, sorted(range(len(use)), key=lambda c: use[c] / w[c])
    for i, c in enumerate(todo):
        lens[c] = min(use[c], left * w[c] / sum(w[d] for d in todo[i:])); left -= lens[c]
    return lens


def steadiest(a, u, ln):
    """offset into [a, a+u] of the steadiest ln seconds (least frame-to-frame change of camera motion)"""
    import numpy as np
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{a:.3f}', '-t', f'{u:.3f}', '-i', PHONE, '-vf',
                          f'fps={FPS},scale=270:480,format=gray', '-f', 'rawvideo', '-'], capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, 480, 270).astype(float)
    mv = []
    for p, q in zip(fr[:-1], fr[1:]):
        R = np.fft.fft2(p - p.mean()) * np.conj(np.fft.fft2(q - q.mean())); R /= np.abs(R) + 1e-9
        y, x = np.unravel_index(np.abs(np.fft.ifft2(R)).argmax(), R.shape)
        mv.append((x - 270 if x > 135 else x, y - 480 if y > 240 else y))
    d = np.r_[0, np.abs(np.diff(np.array(mv, float), axis=0)).sum(1)]
    n = int(round(ln * FPS))
    if len(d) <= n: return (u - ln) / 2
    cost = np.convolve(d, np.ones(n), 'valid')
    return min(int(cost.argmin()), int((u - ln) * FPS)) / FPS


def text_png(lines, path, cx, bg=None, cy=0.16):
    # v9 check: cream letters were hard to read on her white wall; a soft dark halo behind them now
    size = int(H * 0.05)
    f = ImageFont.truetype(FONT, size)
    txt, sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)), Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d, ds = ImageDraw.Draw(txt), ImageDraw.Draw(sh)
    y = int(H * cy)
    for ln in lines:
        x = W * cx - d.textlength(ln, font=f) / 2
        ds.text((x, y + size * 0.03), ln, font=f, fill=(30, 18, 8, 200), stroke_width=max(2, size // 10),
                stroke_fill=(30, 18, 8, 200))
        d.text((x, y), ln, font=f, fill=(255, 244, 226, 255))
        y += int(size * 1.15)
    im = Image.new('RGBA', (W, H), bg or (0, 0, 0, 0))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(size * 0.18)))
    im.alpha_composite(txt)
    im.save(path)


# ---- 1. the timeline: pictures (phone in-point or None, length, kind) and sound pieces (file, in, length)
pics, sounds = [], []
for item in SEQ:
    if item[0] == 'sync':
        _, a, b, *more = item
        covers, splits = (list(more) + [[], []])[:2]
        marks = sorted([(t, 'cut', None) for t in splits] + [(t, 'cover', c) for t, c in covers])
        t = a                                # her sound runs on; the picture switches to B-roll and back (J/L cuts)
        for at, what, c in marks:
            if at > t: pics.append((t, at - t, 'sync'))
            t = max(t, at)
            if what == 'cover':
                for cp, cl, *csp in c: pics.append((cp, cl, 'vo', csp[0] if csp else 1.0, False)); t += cl
        if b - t > 0.02: pics.append((t, b - t, 'sync'))      # (a cover may run to the very end)
        for s0, s1 in NOSOUND:       # her reel has dead silence there: soft room tone in its place
            if a < s1 and s0 < b:
                if a < s0: sounds.append((PHONE, a, s0 - a))
                sounds.append(('TONE', 0, min(b, s1) - max(a, s0))); a = min(b, s1)
        if a < b - 0.01: sounds.append((PHONE, a, b - a))
        continue
    _, ranges, shots = item
    ranges = ranges if isinstance(ranges, list) else [ranges]
    segs = []
    for a, b in ranges:
        for s, e in kept(a, b):           # a HOLD splits a piece: words, then a moment of room tone
            for h in [h for h in HOLD if s < h < e]: segs.append((s, h)); s = h
            segs.append((s, e))
    def out_t(t, segs=segs):          # time inside this sentence after its pauses are shortened
        acc = 0.0
        for s, e in segs:
            if t <= e: return acc + max(0.0, t - s)
            acc += e - s + HOLD.get(e, 0)
        return acc
    total = sum(e - s + HOLD.get(e, 0) for s, e in segs) + VO_GAP
    for (s, e) in segs:
        sounds.append((VO, s, e - s))
        if e in HOLD: sounds.append(('TONE', 0, HOLD[e]))
    sounds.append(('TONE', 0, VO_GAP))
    # Her v7 note (jerks, "the same shot again and again"): every shot keeps 2 frames clear of its neighbours in her
    # reel (no stray frame of the next shot), plays at normal speed, and is never slowed down: when a group's footage is
    # shorter than its words, the next group simply starts earlier; only the last group of a sentence may be slowed.
    M = 2 / FPS
    start = 0.0
    for g, (w, clips, *opt) in enumerate(shots):
        dz = opt[1] if len(opt) > 1 else False
        nz = len(clips) - 1 if dz is True else int(dz)   # how many of the first joins dissolve
        slot_end = out_t(shots[g + 1][0]) if g + 1 < len(shots) else total
        avail = slot_end - start
        if len(clips) == 1 and isinstance(clips[0], str):     # her Udvir clip, or the three-dish frame
            pics.append((clips[0], avail, 'vo', 1.0)); start = slot_end; continue
        last = g + 1 == len(shots)
        sl = [SLOW.get(a, 1.0) for a, b in clips]       # slow motion: a second of output uses sl seconds of her shot
        use = [((b - a - 2 * M) - (DZ / FPS if c < nz else 0)) / sl[c] for c, (a, b) in enumerate(clips)]
        U = sum(use)
        if U >= avail or last:
            speed = 1.0 if U >= avail else U / avail
            lens = fair(use, avail, [WEIGHT.get(a, 1.0) for a, b in clips]) if U >= avail else use
            start = slot_end
        else:
            speed, lens = 1.0, use
            start += U
        for c, ((a, b), u, ln) in enumerate(zip(clips, use, lens)):
            us, ls = u * sl[c], ln * sl[c]
            off = steadiest(a + M, us, ls) if a in SHAKY and ls < us - 0.1 else (us - ls) / 2
            pics.append((a + M + off, ln / speed, 'vo', speed * sl[c], c < nz))

acc, frames = 0.0, []          # snap to whole frames, keeping the running total exact
for pin, ln, kind, *sp in pics:
    n = round((acc + ln) * FPS) - round(acc * FPS)
    frames.append((pin if isinstance(pin, str) else snap(pin), n, kind, sp[0] if sp else 1.0,
                   sp[1] if len(sp) > 1 else False)); acc += ln
TOTAL = sum(fr[1] for fr in frames) / FPS

# v14 (her note: "left right, left right"): each shot gets its own camera move, never the same twice in a row:
# push in, pull out, rise, sink, push to a corner. Her talking shots get a very slow push in.
CAMS = [('in', 1.00, 1.06, 0.5, 0.5, 0.5, 0.5), ('in', 1.00, 1.06, 0.5, 0.5, 0.5, 0.5),
        ('out', 1.06, 1.00, 0.5, 0.5, 0.5, 0.5)]     # v15 (her v14 note, R11): a calm push in, now and then a pull out
FRAME = {42.00: ('still', 1.30, 1.30, 0.40, 0.53, 0.40, 0.53),   # v27: the idli she tears, in the centre of the screen
         56.12: ('ladle', 1.35, 1.38, 0.63, 0.55, 0.63, 0.55),   # v32: the green ring, her ladle kept out of frame
         26.27: ('tilt', 1.20, 1.23, 0.5, 0.41, 0.5, 0.59),
         # v42 (her note: the rainbow dosa jerks from shot to shot): the pan held in one place across the swirl, the
         # ring and the cooked dosa: the swirl nudged up, the ring nudged down (5% zoom, the least that lines them up)
         59.63: ('align', 1.05, 1.05, 0.5, 0.524, 0.5, 0.524),
         60.67: ('align', 1.05, 1.05, 0.5, 0.476, 0.5, 0.476),
         63.70: ('align', 1.0, 1.0, 0.5, 0.5, 0.5, 0.5)}      # v28 (her note): the idli pour, camera moving top to bottom     # v15 (her v14 note, R11): a calm push in, now and then a pull out


# v13 (her note "think like a professional editor"): every change of scene gets its own move, with a reason.
# (rule on the incoming shot's phone in-point, kind, options, frames, sound)
def in_shot(a, b): return lambda pin: not isinstance(pin, str) and a <= pin < b
def at(x): return lambda pin: not isinstance(pin, str) and abs(pin - x) < 0.03
TIGHT = {2.10: (0.55, 0.35), 6.95: (0.53, 0.43)}
# v19 (her note): "Wo fresh, healthy aur tasty ho": the camera steps in on her face on each word, on the beat
PUNCH = {10.67: ((0.44, 0.36), [(14.15, 1.12), (14.48, 1.24), (15.48, 1.36)])}   # v47: on the measured word onsets   # v16: tight framing (x1.2) on her face
MOVES_AT = [      # v15 (her v14 note "itne jhatke"): clean cuts like her references, a move only where the scene changes
    # v16, the opening (her talking angles): a reframe on each new thought, a different move on each new angle
    (at(2.10), 'zoomcut', {'z': 1.2, 'f': (0.55, 0.30)}, 10, None),          # -> tight on "ye sawaal toh har mom ko..."
    (at(5.10), 'spin', {'d': 1}, 10, 'reverse-whoosh'),                     # standing -> sitting: spin whip (her own reel)
    (at(6.95), 'zoomcut', {'z': 1.2, 'f': (0.53, 0.38)}, 10, None),          # -> tight on "Udvir ko roz variety..."
    (at(10.67), 'whip', {'d': -1}, 9, 'whoosh-fast'),                       # new angle: whip pan
    (at(16.40), 'push', {'f': (0.5, 0.35)}, 10, 'zoom-in'),                 # new angle: push through
    (in_shot(37.13, 38.63), 'glow', {}, 14, 'sparkle'),            # lid comes off -> steam blooms into the idlis
    (in_shot(47.67, 49.37), 'cube', {'d': 1}, 16, 'whoosh-deep'),  # idlis -> Rainbow Dosa: the one 3D cube turn
]


# ---- 2. pictures, joined with plain cuts (soft 0.2 s dissolves inside a dissolve group)
import json
pieces = json.load(open(f'{tmp}/pieces.json')) if os.path.exists(f'{tmp}/pieces.json') else []
def put(k, v):
    if k < len(pieces): pieces[k] = v
    else: pieces.append(v)


# CACHE=<folder of an earlier run>: a shot cut the same way there (same in-point, length, speed) is reused
pkey = lambda pin, n, speed, dz: f"{pin if isinstance(pin, str) else f'{pin:.2f}'}|{n}|{speed:.2f}|{int(bool(dz))}"
CACHE = {}
if os.environ.get('CACHE') and os.path.exists(os.path.join(os.environ['CACHE'], 'cache.json')):
    CACHE = json.load(open(os.path.join(os.environ['CACHE'], 'cache.json')))


# v46 (her note: the idli mould shots shake too much; keep the natural handheld feel but steady them): the camera's
# path is measured frame to frame and smoothed, so slow drifts stay and the jitter goes; a small zoom hides the edges
IDLI_PART = lambda p: any(in_shot(a_, b_)(p) for a_, b_ in ((26.17, 28.60), (29.15, 29.95), (31.90, 33.40),
                                                             (30.37, 31.80), (34.03, 35.20)))


def steady(k, f, sigma=9.0, zcap=1.05):
    import numpy as np, cv2
    out = f'{tmp}/st{k:03d}.mp4'
    if os.path.exists(out): return out
    sw, sh = 270, 480
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-vf', f'scale={sw}:{sh},format=gray', '-f', 'rawvideo', '-'],
                         capture_output=True).stdout
    g = np.frombuffer(raw, np.uint8).reshape(-1, sh, sw)
    tr = [np.zeros(3)]
    for p_, q_ in zip(g[:-1], g[1:]):
        pts = cv2.goodFeaturesToTrack(p_, 300, 0.01, 8)
        d = np.zeros(3)
        if pts is not None and len(pts) > 10:
            nx, st, _ = cv2.calcOpticalFlowPyrLK(p_, q_, pts, None)
            ok = st.ravel() == 1
            if ok.sum() > 10:
                M, _ = cv2.estimateAffinePartial2D(pts[ok], nx[ok], method=cv2.RANSAC, ransacReprojThreshold=2)
                if M is not None: d = np.array([M[0, 2], M[1, 2], np.arctan2(M[1, 0], M[0, 0])])
        if abs(d[0]) > 12 or abs(d[1]) > 12 or abs(d[2]) > 0.03: d = np.zeros(3)   # a cut or a hand sweep, not shake
        tr.append(tr[-1] + d)
    tr = np.array(tr)
    r = int(3 * sigma); ker = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2); ker /= ker.sum()
    pad = np.pad(tr, ((r, r), (0, 0)), mode='edge')
    sm = np.stack([np.convolve(pad[:, c], ker, 'valid') for c in range(3)], 1)
    cor = sm - tr
    cor[:, 0] *= W / sw; cor[:, 1] *= H / sh
    cor[:, 0] = np.clip(cor[:, 0], -W * (zcap - 1) / 2, W * (zcap - 1) / 2); cor[:, 1] = np.clip(cor[:, 1], -H * (zcap - 1) / 2, H * (zcap - 1) / 2)
    z = min(zcap, 1 + 2 * max(np.abs(cor[:, 0]).max() / W, np.abs(cor[:, 1]).max() / H) + 0.004)
    dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', f, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS),
                            '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16' if H < 2000 else '12',
                            '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    i = 0
    while True:
        buf = dec.stdout.read(W * H * 3)
        if len(buf) < W * H * 3: break
        dx, dy, da = cor[min(i, len(cor) - 1)]
        M = cv2.getRotationMatrix2D((W / 2, H / 2), np.degrees(da), z); M[0, 2] += dx * z; M[1, 2] += dy * z
        enc.stdin.write(cv2.warpAffine(np.frombuffer(buf, np.uint8).reshape(H, W, 3), M, (W, H), flags=cv2.INTER_CUBIC,
                                       borderMode=cv2.BORDER_REFLECT).tobytes()); i += 1
    dec.wait(); enc.stdin.close(); enc.wait()
    print(f'  steadied shot {k}: zoom {z:.3f}, jitter removed {np.abs(cor[:, :2]).mean():.1f}px', file=sys.stderr)
    return out


def ramp(k, f, n, hd, pin, speed):
    import numpy as np
    fs, F4 = f'{tmp}/v{k:03d}m.mp4', FPS * 4
    N = n + hd
    if os.path.exists(fs) and subprocess.run(['ffprobe', '-v', 'error', '-count_packets', '-select_streams', 'v:0',
            '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', fs], capture_output=True, text=True).stdout.strip() == str(N):
        return fs                                   # made by an earlier run that was stopped
    rmin = 1.0 if 63.3 < pin < 63.7 else RAMP_MIN    # v30: the dosa with the spatula on it, a steady gentle slow
    sp = 1 - (1 - rmin) * np.sin(np.pi * (np.arange(N) + 0.5) / N) ** 2
    sp *= speed * N / sp.sum()                     # same length of her shot as a steady x{speed}
    idx = np.round(np.r_[0, np.cumsum(sp)[:-1]] * 4).astype(int)
    dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', f, '-vf', f'minterpolate=fps={F4}:mi_mode=mci:mc_mode=aobmc:'
                            'me_mode=bidir:vsbmc=1', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r',
                            str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16' if H < 2000 else '12',
                            '-pix_fmt', 'yuv420p', fs + '.part.mp4'], stdin=subprocess.PIPE)
    i, last = 0, None
    for want in idx:
        while i <= want:
            buf = dec.stdout.read(W * H * 3)
            if len(buf) < W * H * 3: break
            last, i = buf, i + 1
        enc.stdin.write(last)
    dec.stdout.close(); dec.wait(); enc.stdin.close(); enc.wait()
    os.replace(fs + '.part.mp4', fs)
    return fs


from concurrent.futures import ThreadPoolExecutor
POOL, RAMPS = ThreadPoolExecutor(max_workers=3), []


for k, (pin, n, kind, speed, dz) in enumerate(frames):
    if len(pieces) > k and pieces[k]: continue      # rendered by an earlier run with the same cut (REUSE; null = redo)
    hit = CACHE.get(pkey(pin, n, speed, dz))
    if hit and os.path.exists(hit[0]) and subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
            'stream=height', '-of', 'csv=p=0', hit[0]], capture_output=True, text=True).stdout.strip() != str(H):
        hit = None                                  # saved at another size (a preview): make it again at this size
    if hit and pin not in ('SPLIT', 'SPLIT2') and not (H > 2000 and os.environ.get('UPSCALED') and pin in ('C45CHUT', 'C46TIFFIN', 'UDVIR')) and not IDLI_PART(pin) and not (isinstance(pin, float) and 20.8 < pin < 21.5) and os.path.exists(hit[0]):
        put(k, tuple(hit)); continue
    f = f'{tmp}/v{k:03d}.mp4'
    hd = DZ if dz else 0
    if pin in ('SPLIT', 'SPLIT2'):      # made after the camera moves (it starts on the last frame of the shot before)
        put(k, (pin, n, 0)); continue
    UPD = {'C45CHUT': 'chut', 'C46TIFFIN': 'tiff', 'UDVIR': 'udvir'}.get(pin) if isinstance(pin, str) else None
    if UPD and H > 2000 and os.environ.get('UPSCALED'):   # v47 (her pick): her phone clips made 4K by the AI upscaler
        d_ = os.path.join(os.environ['UPSCALED'], UPD, 'out')
        if len([x for x in os.listdir(d_) if x.endswith('.png')]) >= n:
            run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', f'{d_}/%04d.png', '-vf', f'scale={W}:{H},{GRADE}',
                 '-frames:v', str(n), '-an', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '12', '-pix_fmt', 'yuv420p', f])
            put(k, (f, n, 0)); continue
    if pin in EXTS:         # her C0316 clips, upright, at their own speed
        src_, ua, ub, crop = EXTS[pin]
        run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{ua:.3f}', '-i', src_, '-vf',
             f'{crop},scale={W}:{H}:flags=lanczos,unsharp=5:5:0.6,fps={FPS},{GRADE}', '-frames:v', str(n), '-an',
             '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', f])
        put(k, (f, n, 0)); continue
    if pin in UPARTS:       # her clip, slowed just enough to fill the line (shot at 100 fps)
        ua, ub = UPARTS[pin]
        run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{ua:.3f}', '-t', f'{ub - ua:.3f}', '-i', UDVIR, '-vf',
             f'scale={W}:{H},setpts=PTS*{n / FPS / (ub - ua):.4f},'
             f'fps={FPS},{GRADE}', '-frames:v', str(n), '-an', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18',
             '-pix_fmt', 'yuv420p', f])
        put(k, (f, n, 0)); continue
    if pin is None:
        png = f'{tmp}/ph{k}.png'; text_png(PLACEHOLDER, png, 0.5, bg=(46, 38, 32, 255), cy=0.45)
        run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-framerate', str(FPS), '-i', png, '-frames:v', str(n),
             '-vf', f'scale={W}:{H},format=yuv420p', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', f])
        put(k, (f, n, 0)); continue
    ln = n / FPS
    SW, SH = (W, H) if H >= 1920 else (1080, 1920)   # stabilise at 1080p at least: the tracker misses at preview size
    trf, cands = f'{tmp}/s{k}.trf', ['']
    if kind == 'vo' and not NOSTAB:   # her notes: shaky shots. Two-pass vid.stab; try three settings, keep the steadiest
        run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{pin:.3f}', '-t', f'{(ln + hd / FPS) * speed + 0.1:.3f}', '-i', PHONE,
             '-vf', f'scale={SW}:{SH},vidstabdetect=shakiness=10:accuracy=15:stepsize=4:result={trf}', '-f', 'null', '-'])
        cands += [f'vidstabtransform=input={trf}:{o}:interpol=bicubic,' for o in
                  ('smoothing=30:optzoom=1', 'smoothing=60:optzoom=1', 'smoothing=30:optzoom=0:zoom=6')]
        if 20.8 < pin < 21.5:   # v25 (her note: check every jerk): the pack opening has a camera nudge; hold it still
            cands += [f'vidstabtransform=input={trf}:smoothing=150:optzoom=1:interpol=bicubic,']
    best = None
    slow = kind == 'vo' and speed < 0.9      # slow motion: cut at normal speed, then frames made in between (below)
    rs, nf = (1.0, int(round((n + hd) * speed)) + 3) if slow else (speed, n + hd)
    for c, stab in enumerate(cands):
        vf, extra = f'scale={SW}:{SH},{stab}scale={W}:{H},setpts=PTS/{rs:.4f},fps={FPS},{GRADE}', []
        for (ta, tb), lines, cx in TEXTS:
            if kind == 'sync' and pin <= ta < pin + ln:
                png = f'{tmp}/t{k}.png'; text_png(lines, png, cx)
                st, en = ta - pin, min(tb, pin + ln) - pin
                extra = ['-loop', '1', '-framerate', str(FPS), '-t', f'{ln:.3f}', '-i', png]
                vf = (f'[0:v]{vf}[b];[1:v]format=rgba,fade=in:st={st:.3f}:d=0.2:alpha=1,'
                      f'fade=out:st={en - 0.2:.3f}:d=0.2:alpha=1[t];[b][t]overlay=0:0')
        fc = f if c == 0 else f'{tmp}/v{k:03d}s{c}.mp4'
        run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{pin:.3f}', '-t', f'{(ln + hd / FPS) * speed + 0.1:.3f}', '-i', PHONE,
             *extra, '-filter_complex' if extra else '-vf', vf, '-frames:v', str(nf), '-an', '-c:v', 'libx264',
             '-preset', 'veryfast', '-crf', '18' if H < 2000 else '12', '-pix_fmt', 'yuv420p', fc])
        if len(cands) == 1: break
        j = jitter(fc)         # raw wins unless a stabilised take is clearly steadier
        if best is None or j < (0.8 if best[2] == 0 else 1.0) * best[0]: best = (j, fc, c)
        if c == 0: jr = j
    if best:
        print(f'  shot at {pin:6.2f}: shake raw {jr:.2f}, kept #{best[2]} {best[0]:.2f}', file=sys.stderr)
        f = best[1]
    if kind == 'vo' and IDLI_PART(pin): f = steady(k, f)
    if slow:                 # speed ramp: frames made at 4x, then picked along an eased speed curve
        # v37: minterpolate uses one processor, so up to 3 slow shots are made at the same time (about 9 min each at 4K)
        put(k, None); RAMPS.append((k, POOL.submit(ramp, k, f, n, hd, pin, speed), n, hd)); continue
    put(k, (f, n, hd))
for k, fu, n, hd in RAMPS: pieces[k] = (fu.result(), n, hd)
POOL.shutdown()
json.dump(pieces, open(f'{tmp}/pieces.json', 'w'))
json.dump({pkey(fr[0], fr[1], fr[3], fr[4]): pc for fr, pc in zip(frames, pieces)}, open(f'{tmp}/cache.json', 'w'))

import numpy as np, cv2
sys.path.insert(0, HERE)
import trans


def camera(k, f, total, move):
    """rewrite piece f with a slow camera move, frame by frame with sub-pixel accuracy (no stepping)"""
    name, z0, z1, x0, y0, x1, y1 = move[:7]
    # v36 (her note: 'my original is crisp, you changed my shots'; her pick: tiny zoom only): every zoom is scaled
    # down so it never goes past ZMAX; the only exception is the green ring, where the crop keeps her ladle out
    zks = [zk for _, zk in (move[7] if len(move) > 7 else [])]
    zmax = max([z0, z1, *zks])
    if name not in ('ladle', 'align') and zmax > ZMAX:
        q = (ZMAX - 1) / (zmax - 1)
        z0, z1 = 1 + (z0 - 1) * q, 1 + (z1 - 1) * q
        move = (*move[:7], [(tk, 1 + (zk - 1) * q) for tk, zk in move[7]]) if len(move) > 7 else move
    out = f'{tmp}/c{k:03d}.mp4'
    dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', f, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS),
                            '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16' if H < 2000 else '12', '-pix_fmt',
                            'yuv420p', out], stdin=subprocess.PIPE)
    i = 0
    while True:
        buf = dec.stdout.read(W * H * 3)
        if len(buf) < W * H * 3: break
        u = i / max(1, total - 1); e = u * u * (3 - 2 * u) * 0.35 + u * 0.65       # nearly constant speed, soft ends
        z = z0 + (z1 - z0) * e
        for tk, zk in (move[7] if len(move) > 7 else []):      # punch-ins: a quick eased step to zk at frame tk
            v = min(1.0, max(0.0, (i - tk) / 5)); v = 1 - (1 - v) ** 3
            if v > 0: z = z + (zk - z) * v
        cx, cy = (x0 + (x1 - x0) * e) * W, (y0 + (y1 - y0) * e) * H
        cx = min(max(cx, W / 2 / z), W - W / 2 / z); cy = min(max(cy, H / 2 / z), H - H / 2 / z)   # never past the edge
        M = np.float32([[z, 0, W / 2 - z * cx], [0, z, H / 2 - z * cy]])
        fr = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
        enc.stdin.write(cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT).tobytes())
        i += 1
    dec.wait(); enc.stdin.close(); enc.wait()
    return out


def read_frames(path, first, count):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-vf', f"select='gte(n\\,{first})',setpts=N/{FPS}/TB",
                          '-frames:v', str(count), '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
    return [fr[min(i, len(fr) - 1)] for i in range(count)]


def make_split(k, n, name='SPLIT'):
    """the split screen, one band per SPL_ entry, sliding in one after the other over the last frame of the shot before"""
    SPL_, CUT_ = (SPLIT, SPLIT_CUT) if name == 'SPLIT' else (SPLIT2, 1.0)
    out = f'{tmp}/split{k:03d}.mp4'
    if os.path.exists(out): return out
    g = max(2, H // 320)
    hs = [int((H - g * (len(SPL_) - 1)) * sp[0]) // 2 * 2 for sp in SPL_[:-1]]
    hs.append(H - g * (len(SPL_) - 1) - sum(hs))                     # even heights (4:2:0)
    bands = []
    for (_, segs), bh in zip(SPL_, hs):
        tot, fr_all = sum(b - a for a, b, *_ in segs), []
        for j, (a, b, z, cx, cy) in enumerate(segs):
            m = n - len(fr_all) if j == len(segs) - 1 else round(n * CUT_)   # v23: both halves cut together
            sw, sh = int(W * z) // 2 * 2, int(H * z) // 2 * 2
            x0 = int(min(max(cx * sw - W / 2, 0), sw - W)); y0 = int(min(max(cy * sh - bh / 2, 0), sh - bh))
            f = m / FPS / (b - a)
            mi = (f'minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1' if f > 1.1 else f'fps={FPS}')
            raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{a:.3f}', '-t', f'{b - a + (0.05 if name == "SPLIT" else 0):.3f}', '-i', PHONE,   # v47 QA: read a hair more so the slow-mo never runs a frame short (it held a frame)
                                  '-filter_complex', f'[0:v]scale={sw}:{sh},crop={W}:{bh}:{x0}:{y0},setpts=PTS*{f:.4f},{mi}',
                                  '-frames:v', str(m), '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
            fr = np.frombuffer(raw, np.uint8).reshape(-1, bh, W, 3)
            new = [fr[min(i, len(fr) - 1)] for i in range(m)]
            if fr_all and name != 'SPLIT':   # v42 (her note: the blur between the katori shots looked abrupt): a clean cut, both halves together
                K, hh = len(fr_all), 6
                A, B = fr_all[K - 1].astype(np.float32), new[0].astype(np.float32)
                for q in range(-hh, hh):
                    e = (q + hh + 0.5) / (2 * hh); e = e * e * (3 - 2 * e)
                    x = (A * (1 - e) + B * e).astype(np.uint8)
                    if q < 0: fr_all[K + q] = x
                    else: new[q] = x
            fr_all += new
        bands.append(fr_all)
    back = read_frames(pieces[k - 1][0], pieces[k - 1][1] + pieces[k - 1][2] - 1, 1)[0]
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r',
                            str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-pix_fmt',
                            'yuv420p', out], stdin=subprocess.PIPE)
    c1 = 1.70158
    for j in range(n):
        fr = back.copy()
        y = 0
        for i, bh in enumerate(hs):
            # v32 (her note): both halves on the screen at the same time, no top-then-bottom: they come in together
            # with one short soft fade from the shot before
            img = bands[i][j]
            fr[y:y + bh] = img
            if i < len(hs) - 1: fr[y + bh:y + bh + g] = (255, 255, 255)   # thin white line between bands
            y += bh + g
        if j < 5 and name != 'SPLIT':   # v44 check: no fade over the panda (it ghosted through the katoris); a clean cut
            fr = (fr.astype(np.float32) * (j + 1) / 6 + back.astype(np.float32) * (1 - (j + 1) / 6)).astype(np.uint8)
        enc.stdin.write(np.ascontiguousarray(fr).tobytes())
    enc.stdin.close(); enc.wait()
    return out


ci, sfx = 0, []
fstart0 = [sum(fr[1] for fr in frames[:k]) / FPS for k in range(len(frames) + 1)]
for k, (f, n, hd) in enumerate(pieces):
    if f in ('SPLIT', 'SPLIT2'):
        pieces[k] = (make_split(k, n, f), n, hd); continue
    if frames[k][2] == 'vo':
        mv = next((v for t, v in FRAME.items() if not isinstance(frames[k][0], str) and abs(frames[k][0] - t) < 0.03),
                  CAMS[ci % len(CAMS)])
        pieces[k] = (camera(k, f, n + hd, mv), n, hd); ci += 1
    elif any(abs(frames[k][0] - t) < 0.03 for t in PUNCH):
        (cx, cy), steps = next(v for t, v in PUNCH.items() if abs(frames[k][0] - t) < 0.03)
        fk = [(round((tp - frames[k][0]) * FPS), zk) for tp, zk in steps]
        pieces[k] = (camera(k, f, n + hd, ('punch', 1.0, 1.03, cx, cy, cx, cy, fk)), n, hd)
        sfx.extend((fstart0[k] + tk / FPS, 'punch', 'beat') for tk, _ in fk)
    elif abs(frames[k][0] - 96.05) < 0.03:   # v47 (her note): 'tiffin khaali aaye': closer on the empty tiffin in her hand
        pieces[k] = (camera(k, f, n + hd, ('align', 1.70, 1.72, 0.71, 0.65, 0.71, 0.65)), n, hd)
    elif any(abs(frames[k][0] - t) < 0.03 for t in TIGHT):   # v16: tight framing, still drifting in a little
        cx, cy = next(v for t, v in TIGHT.items() if abs(frames[k][0] - t) < 0.03)
        pieces[k] = (camera(k, f, n + hd, ('tight', 1.20, 1.24, cx, cy, cx, cy)), n, hd)
    elif n > FPS:              # her talking: a slow push in
        pieces[k] = (camera(k, f, n + hd, ('talk', 1.0, 1.05, 0.5, 0.4, 0.5, 0.4)), n, hd)


# the scene moves: composited frame by frame (half the move from the end of the outgoing shot, half from the start of
# the incoming one, so no frame of a neighbouring shot is ever used and the length does not change)
trim = [[0, 0] for _ in pieces]           # frames cut from the start / end of each piece
tclip, tstart = {}, 0
starts = []
for k, (f, n, hd) in enumerate(pieces):
    starts.append(tstart); tstart += n
for k in range(1, len(pieces)):
    if pieces[k - 1][2]: continue          # a soft dissolve already joins these
    mv = next((m for m in MOVES_AT if m[0](frames[k][0])), None)
    if mv is None: continue
    _, kind, opt, h, snd = mv
    ha, hb = h // 2, h - h // 2
    fa, na, _ = pieces[k - 1]; fb, nb, _ = pieces[k]
    A = read_frames(fa, na - ha, ha); B = read_frames(fb, 0, hb)
    out = f'{tmp}/T{k:03d}.mp4'
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS),
                          '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-pix_fmt', 'yuv420p', out],
                         stdin=subprocess.PIPE)
    for j in range(h):
        fA, fB = A[min(j, ha - 1)], B[max(0, j - ha)]
        p.stdin.write(np.ascontiguousarray(trans._transition(kind, dict(opt), fA, fB, (j + 0.5) / h, 0.5)).tobytes())
    p.stdin.close(); p.wait()
    trim[k - 1][1] += ha; trim[k][0] += hb
    tclip[k] = (out, h)
    if snd: sfx.append((starts[k] / FPS, snd, kind))
print('moves:', ' '.join(f'{t:.2f}{k[0]}' for t, _, k in sfx), file=sys.stderr)

# Joined in small groups (split only at plain cuts), then the groups are stitched: one graph with every shot open at
# once queues frames of the later shots in memory, which at 4K runs out of memory.
DT = ['-threads', '1'] if H >= 2000 else []
vis = lambda k: pieces[k][1] + pieces[k][2] - trim[k][0] - trim[k][1]


def piece_in(k, idx):
    f, n, hd = pieces[k]
    move = ''
    if k == len(pieces) - 1:               # E63, end pack shot: comes into focus over 0.45 s
        # v39 fix: its own labels (it used [e1]-[e3], the same names as the other shots in its join group)
        move = (f'split[pk1][pk2];[pk2]gblur=sigma={H / 90:.1f}[pk3];[pk3][pk1]blend=all_expr='
                f"'A*(1-clip(T/0.45,0,1))+B*clip(T/0.45,0,1)',")
    s0, s1 = trim[k]
    cut = f'trim=start_frame={s0}:end_frame={n + hd - s1},setpts=PTS-STARTPTS,' if s0 or s1 else ''
    return (f'[{idx}:v]settb=AVTB,setpts=PTS-STARTPTS,fps={FPS},{cut}{move}settb=1/{FPS},format=yuv420p,'
            f'setsar=1,fps={FPS},settb=1/{FPS}[e{idx}];')


def tclip_in(idx):
    return f'[{idx}:v]settb=AVTB,setpts=PTS-STARTPTS,fps={FPS},settb=1/{FPS},format=yuv420p,setsar=1[e{idx}];'


elems = []                                 # (input file, filter maker, visible frames, join to the one before)
for k in range(len(pieces)):
    xf = k > 0 and pieces[k - 1][2]
    if not xf and k in tclip:
        elems.append((tclip[k][0], tclip_in, tclip[k][1], ('c', 0)))
    elems.append((pieces[k][0], (lambda kk: lambda idx: piece_in(kk, idx))(k), vis(k),
                  ('x', pieces[k - 1][2]) if xf else ('c', 0)))
groups, g = [], []
for e in elems:
    if g and e[3][0] == 'c' and len(g) >= 4: groups.append(g); g = []
    g.append(e)
groups.append(g)
parts = []
for gi, g in enumerate(groups):
    inputs, chain = [], ''
    for idx, (f, flt, ln, jn) in enumerate(g):
        inputs += [*DT, '-i', f]; chain += flt(idx)
    cur, L = '[e0]', g[0][2]
    for idx in range(1, len(g)):
        ln, (jk, hd) = g[idx][2], g[idx][3]
        if jk == 'x':
            chain += (f'{cur}[e{idx}]xfade=transition=fade:duration={hd / FPS:.4f}:offset={(L - hd) / FPS:.4f},'
                      f'fps={FPS},settb=1/{FPS}[j{idx}];'); L += ln - hd
        else:
            chain += f'{cur}[e{idx}]concat=n=2:v=1:a=0,fps={FPS},settb=1/{FPS}[j{idx}];'; L += ln
        cur = f'[j{idx}]'
    chain += f'{cur}null[v]'
    part = f'{tmp}/part{gi:02d}.mp4'
    run(['ffmpeg', '-v', 'error', '-y', *inputs, '-filter_complex', chain, '-map', '[v]', '-c:v', 'libx264',
         '-preset', 'veryfast', '-crf', '18' if H < 2000 else '12', '-pix_fmt', 'yuv420p', '-r', str(FPS), part])
    parts.append(part)
with open(f'{tmp}/parts.txt', 'w') as fh:
    fh.write(''.join(f"file '{q}'\n" for q in parts))
run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{tmp}/parts.txt', '-c', 'copy', f'{tmp}/pic0.mp4'])


def leak_clip(path, n=18, cut=6):
    """T49, from her own iD Fresh reel (R12): the picture burns to warm peach-white for a frame or two on the cut,
    then an orange-red glow from the top-left (violet at the right edge) washes over the new shot and fades."""
    import numpy as np
    w, h = 540, 960
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    def blob(cx, cy, r): return np.exp(-(((xx - cx * w) ** 2 + (yy - cy * h) ** 2) / (r * h) ** 2))
    hot, orange, violet = blob(0.75, 0.25, 0.9), blob(0.05, 0.12, 0.65), blob(1.05, 0.35, 0.45)
    os.makedirs(path, exist_ok=True)
    for f in range(n):
        tau = (f - cut) / FPS
        burn = 0.30 * np.exp(-(tau / 0.05) ** 2) * (0.6 + 0.4 * hot)    # v23 (her note): it washed her face out
        glow = (0.0 if tau < -0.12 else min(1, (tau + 0.12) / 0.12) if tau < 0 else np.exp(-tau / 0.17)) * 0.30
        a_o, a_v = glow * orange, glow * 0.8 * violet
        rgb = np.zeros((h, w, 3), np.float32); a = np.zeros((h, w), np.float32)
        for col, al in (((255, 120, 55), a_o), ((175, 90, 220), a_v), ((255, 238, 220), burn)):
            rgb = rgb * (1 - al[..., None]) + np.array(col, np.float32) * al[..., None]
            a = a + al * (1 - a)
        rgb = np.where(a[..., None] > 1e-4, rgb / np.maximum(a[..., None], 1e-4), 0)
        Image.fromarray(np.dstack([rgb.clip(0, 255), a[..., None] * 255]).astype(np.uint8), 'RGBA').save(f'{path}/{f:03d}.png')
    return cut / FPS


# ---- v17 (her picks 1, 2, 6, 7, 8): the words on screen, one layer over the whole reel.
# v18 (her note: fonts and colours did not match the product): the iD Fresh pack's own look: its deep green and white,
# a bold rounded sans like the pack's lettering (Poppins). Titles are white on an iD-green tag; subtitles white with the
# key word on a green marker. Titles always in the same place (top, or below a face), subtitles always low.
BOLD = os.path.join(HERE, 'fonts', 'Poppins-800.ttf')
SANS = os.path.join(HERE, 'fonts', 'Poppins-700.ttf')
WHITE, GREEN, SHADE = (255, 255, 255), (14, 92, 64), (4, 40, 28)
SUBS = [   # (source, from, to in seconds of that file, words, key words)
    ('P', 0.09, 2.10, 'Roz Subah Tiffin Mein Kya Pack Karna Hai', ''),   # v47: the opening line was missing
    ('P', 2.20, 3.20, 'Ye Sawaal Toh', ''), ('P', 3.28, 4.95, 'Har Mom Ko Pareshaan Karta Hai', 'Pareshaan'),
    ('P', 5.08, 6.62, 'Aur Meri Sabse Badi Problem', 'Problem'), ('P', 6.65, 7.68, 'Ye Ki Udvir Ko', 'Udvir'),
    ('P', 7.70, 9.35, 'Apne Tiffin Mein Roz Variety', 'Variety'), ('P', 9.35, 10.12, 'Chahiye Hoti Hai', ''),
    ('P', 10.72, 11.90, 'Aur Mujhe Ye Ensure Karna Hota', ''), ('P', 11.91, 13.95, 'Ki Udvir Jo Khana Kha Raha Hai', 'Khana'),
    ('P', 14.00, 16.20, 'Wo Fresh, Healthy Aur Tasty Ho', 'Healthy'), ('P', 16.27, 17.78, 'Jo Wo Bina Nakhra Kiye', 'Nakhra'),
    ('P', 17.80, 18.80, 'Khushi Khushi Kha Le', 'Khushi Khushi'),
    ('V', 1.39, 2.80, 'South Indian Food Is One Thing', 'South Indian'), ('V', 2.80, 4.42, 'My Udvir Absolutely Loves', 'Loves'),
    ('V', 4.54, 6.22, 'Isliye Main Apne Kitchen Mein', 'Kitchen'), ('V', 8.30, 9.40, 'Hamesha Rakhti Hoon', 'Hamesha'),
    ('V', 9.86, 10.58, "It's So Convenient", 'Convenient'), ('V', 10.60, 11.75, 'Ki Mujhe Baar Baar', ''),
    ('V', 11.76, 12.75, 'Batter Banane Ki', ''), ('V', 12.76, 14.30, 'Tension Hi Nahi Rehti', 'Tension'),
    ('V', 21.42, 23.05, 'Main Bana Rahi Hoon', ''), ('V', 23.13, 24.03, 'Mere Special', 'Special'),
    ('O', 34.27, 35.86, 'Sunflower Idlis, Panda Idlis', ''), ('O', 35.98, 37.12, 'And My Rainbow Dosa', ''),   # v47: were missing
    ('V', 38.45, 39.68, 'Batter Mein Itni Saari Varieties', 'Varieties'), ('V', 39.80, 41.50, 'Aur Mere Bachche Ke', ''),
    ('V', 41.60, 43.13, 'Regular Breakfast Aur Lunch', 'Breakfast'), ('V', 43.31, 44.60, 'Ban Jaate Hain More Exciting', 'Exciting'),
    ('V', 45.69, 47.13, 'Mujhe iD Par Isliye Trust Hai', 'Trust'), ('V', 47.25, 47.88, 'Ki Iska Batter', ''),
    ('V', 47.90, 49.11, 'Fresh Aur Tasty Hai', 'Fresh'), ('V', 49.17, 51.39, 'Ismein Koi Preservatives Nahi Hai', 'Preservatives'),
    ('P', 68.45, 69.50, 'Aur Taste Aur Quality', 'Quality'), ('P', 69.52, 71.50, 'Har Baar Consistently', 'Consistently'),
    ('P', 71.52, 72.40, 'Achhi Rehti Hai', ''),
    ('P', 85.08, 85.95, 'And Just Like That', ''), ('P', 85.96, 87.00, 'Mera Morning Rush Bhi', 'Morning Rush'),
    ('P', 87.02, 88.20, 'Easily Manage Ho Gaya', 'Easily'),
    ('P', 90.25, 91.30, 'Ek Mom Ko', ''), ('P', 91.36, 93.20, 'Sabse Zyada Khushi', 'Khushi'),
    ('P', 93.30, 95.00, 'Tab Hoti Hai', ''), ('P', 95.08, 96.05, 'Jab Uske Bachche Ka', ''),
    ('P', 96.08, 97.00, 'Tiffin Khaali Aaye', 'Khaali'), ('P', 97.24, 97.95, 'So Moms,', 'Moms'),
    ('P', 98.00, 99.40, 'Do Try iD Fresh', 'iD Fresh'), ('P', 99.45, 101.10, 'Idly Aur Dosa Batter', ''),
]


def out_of(src, t):
    """output time of second t of her phone reel (src P) or voice-over (V), from the sound pieces; O: already output time"""
    if src == 'O': return t
    src, acc, nxt = (PHONE if src == 'P' else VO), 0.0, None
    for s, a, ln in sounds:
        if s == src and a - 1e-3 <= t <= a + ln + 1e-3: return acc + t - a
        if s == src and a > t and nxt is None: nxt = acc
        acc += ln
    return nxt


fstart = [sum(fr[1] for fr in frames[:k]) / FPS for k in range(len(frames) + 1)]
def shot_t(pred):
    k = next(k for k, fr in enumerate(frames) if pred(fr[0]))
    return fstart[k], fstart[k + 1]


def text_rgba(lines, font, size, keys='', tag=False):
    """white letters; tag=True: on an iD-green rounded tag; key words on a green marker; a soft shadow under all"""
    f = ImageFont.truetype(font, size)
    keys = {w.lower() for w in keys.split()}
    lh, pad = int(size * 1.32), int(size * 0.7)
    px, py = (int(size * 0.55), int(size * 0.22)) if tag else (int(size * 0.22), int(size * 0.06))
    iskey = lambda wd: not tag and wd.strip('",!?.').lower() in keys
    wid = [f.getlength(l) + sum(2 * px for wd in l.split(' ') if iskey(wd)) for l in lines]   # room for the markers
    w, h = int(max(wid)) + 2 * pad + 2 * px, lh * len(lines) + 2 * pad
    fg, sh = Image.new('RGBA', (w, h), (0, 0, 0, 0)), Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d, ds = ImageDraw.Draw(fg), ImageDraw.Draw(sh)
    asc, desc = f.getmetrics()
    y = pad
    for l, lw in zip(lines, wid):
        x = (w - lw) / 2
        top, bot = y + size * 0.18 - py, y + size * 1.10 + py
        if tag:
            ds.rounded_rectangle((x - px, top + size * 0.08, x + lw + px, bot + size * 0.08), radius=size * 0.32, fill=SHADE + (150,))
            d.rounded_rectangle((x - px, top, x + lw + px, bot), radius=size * 0.32, fill=GREEN + (255,))
        for word in l.split(' '):
            ww = f.getlength(word)
            if iskey(word):
                x += px
                d.rounded_rectangle((x - px, top, x + ww + px, bot), radius=size * 0.25, fill=GREEN + (255,))
            elif not tag:
                ds.text((x, y + size * 0.05), word, font=f, fill=SHADE + (210,), stroke_width=max(2, size // 8),
                        stroke_fill=SHADE + (210,))
            d.text((x, y), word, font=f, fill=WHITE + (255,))
            x += f.getlength(word + ' ') + (px if iskey(word) else 0)
        y += lh
    out = sh.filter(ImageFilter.GaussianBlur(size * 0.16)); out.alpha_composite(fg)
    return np.array(out)


# v19 (her notes: words sat on the food, the vegetables, her hands): every word is placed where the picture is
# emptiest at that moment: a map of what matters in each frame (detail, colour, skin: food, hands, face, the pack) is
# made from the finished picture, and the words go to the quietest place inside the Instagram safe area. Subtitles
# keep one place for a whole shot so they never jump about.
def cost_maps(path, fps=6, w=135, h=240):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-vf', f'fps={fps},scale={w}:{h}', '-f', 'rawvideo',
                          '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)
    out = []
    for im in fr:
        g = cv2.GaussianBlur(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32), (3, 3), 0)
        e = np.hypot(cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1))
        e = np.clip(e / 60, 0, 1)
        hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV); sat = hsv[..., 1] / 255 * (hsv[..., 2] > 40)
        ycc = cv2.cvtColor(im, cv2.COLOR_BGR2YCrCb)
        skin = ((ycc[..., 0] > 90) & (ycc[..., 1] > 138) & (ycc[..., 1] < 175) & (ycc[..., 2] > 80) & (ycc[..., 2] < 128)).astype(np.float32)
        c = 0.9 * e + 0.6 * sat + 1.2 * cv2.GaussianBlur(skin, (9, 9), 0)
        out.append(cv2.blur(c, (9, 9)))
    return np.array(out, np.float32), fps




def best_y(t0, t1, img, cands, cx=0.47, avoid=()):
    """centre height for img shown from t0 to t1: the quietest of the candidate places, clear of the bands in avoid"""
    n, mh, mw = CMAP.shape
    a, b = int(t0 * CFPS), max(int(t0 * CFPS) + 1, int(t1 * CFPS))
    m = CMAP[min(a, n - 1):min(b, n)].mean(0)
    hh, ww = img.shape[0] / H * 0.62, img.shape[1] / W * 0.85     # the letters, not the empty margin around them
    xa, xb = int((cx - ww / 2) * mw), int((cx + ww / 2) * mw)
    best = None
    for cy in cands:
        cy = min(max(cy, hh / 2 + 0.02), 0.98 - hh / 2)
        ya, yb = int((cy - hh / 2) * mh), max(int((cy - hh / 2) * mh) + 1, int((cy + hh / 2) * mh))
        c = float(m[ya:yb, max(0, xa):xb].mean())
        if any(lo - hh / 2 < cy < hi + hh / 2 for lo, hi in avoid): c += 10
        if best is None or c < best[0]: best = (c, cy)
    return best[1]


SPECS = []      # (from, to, picture, centre x, preferred height, pop size, pop-out frames, kind)
def add(t0, t1, lines, size, pref, keys='', font=BOLD, cx=0.47, s0=0.6, pout=5, tag=True, kind='title'):
    if t0 is not None and t1 is not None and t1 > t0 + 0.1:
        SPECS.append([t0, t1, text_rgba(lines, font, int(H * size), keys, tag), cx, pref, s0, pout, kind])


# v23 (her notes): short captions of 2-3 words, never on her, her son, the food or the pack: low in the frame where it
# is empty (the brand line may go high and bigger, where there is room). Captions: elegant serif (Playfair Display),
# white with a short iD-green underline; the brand: soft serif (Fraunces), "iD Fresh" on an iD-green pill with
# "Idly & Dosa Batter" close under it. Every place below was chosen by eye on that shot.
CAPF = os.path.join(HERE, 'fonts', 'PlayfairDisplay-VF.ttf')
BRANDF = os.path.join(HERE, 'fonts', 'Fraunces-VF.ttf')
def vfont(path, size, axes):
    f = ImageFont.truetype(path, size); f.set_variation_by_axes(axes); return f


def soft(fg, size):
    """fg with a soft dark shadow under it"""
    a = np.array(fg)[..., 3]
    sh = Image.new('RGBA', fg.size, SHADE + (0,)); sh.putalpha(Image.fromarray((a * 0.75).astype(np.uint8)))
    sh = sh.transform(fg.size, Image.AFFINE, (1, 0, 0, 0, 1, -size * 0.05)).filter(ImageFilter.GaussianBlur(size * 0.14))
    sh.alpha_composite(fg); return sh


def cap_rgba(lines, size, color=WHITE):
    f = vfont(CAPF, size, [800])
    lh, pad = int(size * 1.18), int(size * 0.6)
    w = int(max(f.getlength(l) for l in lines)) + 2 * pad
    h = lh * len(lines) + int(size * 0.35) + 2 * pad
    fg = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(fg)
    for i, l in enumerate(lines):
        d.text((w / 2, pad + i * lh), l, font=f, fill=color + (255,), anchor='mt')
    ul = min(w - 2 * pad, size * 3.2); y = pad + len(lines) * lh + size * 0.12
    d.rounded_rectangle((w / 2 - ul / 2, y, w / 2 + ul / 2, y + max(3, size * 0.09)), radius=size * 0.05,
                        fill=(GREEN if color == WHITE else WHITE) + (255,))
    return np.array(soft(fg, size))


def brand_rgba(size, inline=False):
    fp, fs = vfont(BRANDF, size, [72, 800, 100, 0]), vfont(BRANDF, int(size * 0.74), [72, 600, 100, 0])
    a, b = 'iD Fresh', 'Idly & Dosa Batter'
    px, py, pad = size * 0.45, size * 0.16, int(size * 0.6)
    wa, wb = fp.getlength(a) + 2 * px, fs.getlength(b)
    if inline:
        w, h = int(wa + size * 0.35 + wb) + 2 * pad, int(size * 1.2 + 2 * py) + 2 * pad
    else:   # (her note: the gap between the two lines was too big) the second line sits close under the pill
        w, h = int(max(wa, wb)) + 2 * pad, int(size * 1.2 + 2 * py + size * 0.95) + 2 * pad
    fg = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(fg)
    x0 = pad if inline else (w - wa) / 2
    # v45 (her note: the green pill behind 'iD Fresh' was needed, put it back): the brand's own pill stays
    d.rounded_rectangle((x0, pad, x0 + wa, pad + size * 1.2 + 2 * py), radius=(size * 1.2 + 2 * py) / 2, fill=GREEN + (255,))
    d.text((x0 + wa / 2, pad + py + size * 0.6), a, font=fp, fill=WHITE + (255,), anchor='mm')
    if inline: d.text((x0 + wa + size * 0.35, pad + py + size * 0.6), b, font=fs, fill=WHITE + (255,), anchor='lm')
    else: d.text((w / 2, pad + size * 1.2 + 2 * py + size * 0.08), b, font=fs, fill=WHITE + (255,), anchor='mt')
    return np.array(soft(fg, size))


WORDS, pops = [], []      # (from, to, picture, centre x, centre y, pop size, pop-out frames); the soft pop sounds
def cap(t0, t1, img, cx, cy):
    if t0 is not None and t1 is not None and t1 > t0 + 0.2:
        WORDS.append((t0, t1, img, cx, cy, 0.85, 4)); pops.append(t0)


C = int(H * 0.030)
# "South Indian food... my Udvir absolutely loves": on the empty table under his plate, in green (the table is light)
cap(out_of('V', 1.39), out_of('V', 2.80), cap_rgba(['South Indian Food'], C), 0.5, 0.80)
cap(out_of('V', 2.80), out_of('V', 4.42), cap_rgba(["Udvir's Favourite"], C), 0.5, 0.80)
# the brand, while she holds the pack up: one line on the dark table under the pack
a, b = shot_t(in_shot(18.86, 20.97)); cap(a + 0.25, b, brand_rgba(int(H * 0.052)), 0.5, 0.40)   # v24 her note: big, on her shirt above the pack
a, b = shot_t(in_shot(30.37, 31.80)); cap(max(a + 0.1, out_of('V', 22.90)), b, cap_rgba(['Sunflower Idlis'], C), 0.5, 0.80)
a, b = shot_t(in_shot(34.03, 35.20)); cap(a + 0.1, b, cap_rgba(['Panda Idlis'], C), 0.5, 0.80)
a, b = (shot_t(lambda p: p == 'C16YEL')[0] if os.environ.get('DOSA_C') else shot_t(in_shot(59.0, 60.57))[0]), shot_t(in_shot(60.57, 63.40))[1]; cap(a + 0.1, b, cap_rgba(['Rainbow Dosa'], C), 0.5, 0.80)
a, b = shot_t(in_shot(83.33, 85.07)); cap(a + 0.05, b, cap_rgba(['No Preservatives'], C), 0.5, 0.80)
# v47 (her note): 'Fresh, Healthy, Tasty' flash in one by one on her words, on one line low over her shirt
for wd, t0, x in (('Fresh', 14.13, 0.24), ('Healthy', 14.46, 0.50), ('Tasty', 15.46, 0.76)):
    cap(out_of('P', t0), out_of('P', 16.30), cap_rgba([wd], int(H * 0.036)), x, 0.80)
cap(out_of('P', 69.40), out_of('P', 71.95), cap_rgba(['Consistent Taste & Quality'], C), 0.5, 0.80)
cap(out_of('P', 85.96), out_of('P', 88.25), cap_rgba(['Morning Rush Sorted'], C), 0.5, 0.80)   # v24: small, up on the wall
# "tiffin khaali aaye", on Udvir: there is no empty place low in his shot, so above his head
if any(fr[0] == 'UDVIR2' for fr in frames): a, b = shot_t(lambda p: p == 'UDVIR2'); cap(a + 0.15, b - 0.05, cap_rgba(['Finished Lunch'], C), 0.5, 0.80)
# the end: the brand, bigger, on the soft wall above the pack
a, b = shot_t(in_shot(103.40, 106.1)); cap(a + 0.3, b, brand_rgba(int(H * 0.056)), 0.5, 0.25)
srt = [(out_of(src, s0), out_of(src, s1), txt) for src, s0, s1, txt, _ in SUBS]   # her words, for Instagram's captions
srt = [(a, b, x) for a, b, x in srt if a is not None and b is not None and b > a]
with open(os.path.splitext(OUT)[0] + '.srt', 'w') as fh:
    st = lambda t: f'{int(t // 3600):02d}:{int(t % 3600 // 60):02d}:{int(t % 60):02d},{int(t * 1000 % 1000):03d}'
    fh.writelines(f'{i + 1}\n{st(a)} --> {st(b)}\n{x}\n\n' for i, (a, b, x) in enumerate(srt) if x)
print('words at', ' '.join(f'{w[0]:.1f}:{w[3]:.2f},{w[4]:.2f}' for w in WORDS), file=sys.stderr)


def words_frame(t, canvas):
    """draw every word layer live at time t onto the empty RGBA canvas; False if there is none"""
    c1, any_ = 1.70158, False
    for t0, t1, img, cx, cy, s0, pout in WORDS:
        fi, fo = (t - t0) * FPS, (t1 - t) * FPS
        if fi < 0 or fo <= 0: continue
        s, al = 1.0, 1.0
        if fi < 8:
            u = fi / 8; s = s0 + (1 - s0) * (1 + (c1 + 1) * (u - 1) ** 3 + c1 * (u - 1) ** 2); al = min(1.0, (fi + 1) / 3)
        if pout and fo < pout:
            u = 1 - fo / pout; s *= 1 - 0.3 * u * u; al *= 1 - u
        h0, w0 = img.shape[:2]
        w1, h1 = max(2, int(w0 * s)), max(2, int(h0 * s))
        im = cv2.resize(img, (w1, h1), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR).astype(np.float32)
        x0, y0 = int(cx * W - w1 / 2), int(cy * H - h1 / 2)
        xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w1), min(H, y0 + h1)
        if xa >= xb or ya >= yb: continue
        src = im[ya - y0:yb - y0, xa - x0:xb - x0]
        dst = canvas[ya:yb, xa:xb].astype(np.float32)
        sa, da = src[..., 3:] / 255 * al, dst[..., 3:] / 255
        oa = sa + da * (1 - sa)
        rgb = (src[..., :3] * sa + dst[..., :3] * da * (1 - sa)) / np.maximum(oa, 1e-6)
        canvas[ya:yb, xa:xb] = np.dstack([rgb, oa * 255]).clip(0, 255).astype(np.uint8)
        any_ = True
    return any_


LEAK_BEFORE = lambda pin: pin in ('UDVIR', 'C46A') or in_shot(72.50, 75.0)(pin) or at(68.40)(pin)   # v15: Udvir, packing, her, sofa   # v13: light leak into Udvir and into the sofa; other parts have moves
lead = leak_clip(f'{tmp}/leak')
# v25 (her note: the idli and dosa shots look darker than the talking shots, but the dosa's colour must not change):
# only the dull background (tawa, plate, table) is lifted, gently, keeping pure black black; anything with colour
# (dosa, batter, corn, raisins, hands) is masked out and left exactly as shot. Shown to her in dark-shots-v2.pdf.
BGLIFT = [((23.10, 24.17), 1.25), ((28.60, 29.25), 1.40), ((30.37, 31.80), 1.35), ((33.40, 34.03), 1.50),
          ((34.03, 35.20), 1.35), ((55.17, 56.93), 1.30), ((59.30, 60.57), 1.35), ((60.57, 61.35), 1.35),
          ((63.40, 64.97), 1.45), ((64.97, 66.33), 1.60), ((66.33, 68.40), 2.10),   # v33 check: brighter, it was the darkest shot
          ((75.00, 77.67), 1.40), ((79.07, 80.27), 1.40),   # v29: matched
          ((83.33, 85.07), 1.40)]
STRENGTH = 0.6        # a gentle lift: the strong one made the tawa flat grey
BGLIFT = []           # v35 (her note: 'don't make any colour editing, give me natural'): no background lift at all
lift = {}
for k, fr in enumerate(frames):
    g = next((g for (a, b), g in BGLIFT if not isinstance(fr[0], str) and a <= fr[0] < b), None)
    if g: lift.update({i: 1 + (g - 1) * STRENGTH for i in range(round(fstart[k] * FPS), round(fstart[k + 1] * FPS))})
# v26 (her notes): the finished rainbow swirl gets a round white centre with even rings around it, and a soft
# carrot-orange ring between the yellow and the white, its colour taken from her reference photo (red, green, yellow,
# orange, white). The dosa shots after it show the cooked outside.
sys.path.insert(0, HERE); from dosa_symmetry import build as sym_map, clean_core, soft_ring, cooked_ring, ring_centre, grow
SYM, BLUE = set(), set()
for k, fr in enumerate(frames):
    if isinstance(fr[0], str): continue
    rng = range(round(fstart[k] * FPS), round(fstart[k + 1] * FPS))
    if 60.57 <= fr[0] < (63.40 if os.environ.get('DOSA_B') or os.environ.get('DOSA_C') else 61.35): SYM.update(rng)
    # v27 (her note): the folded-dosa work is done separately, not in the main video      # the cooked dosa: an orange touch (her note)


shutil.copy(f'{tmp}/pic0.mp4', f'{tmp}/pic0raw.mp4')
if os.environ.get('STOP_RAW'): print('raw', tmp, file=sys.stderr); sys.exit(0)
# the folded dosa (her note: the pink takes all the eye): its green-yellow-orange rings are grown gently around their
# centre on the fold edge. Centres are found on every frame first, then smoothed so the rings never wobble.
GROW = {}
if BLUE:
    bl = sorted(BLUE); f0 = bl[0]
    dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{f0 / FPS:.4f}', '-i', f'{tmp}/pic0.mp4', '-frames:v',
                            str(bl[-1] - f0 + 1), '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
    cs = {}
    for i in range(f0, bl[-1] + 1):
        buf = dec.stdout.read(W * H * 3)
        if len(buf) < W * H * 3: break
        if i in BLUE:
            sm = cv2.resize(np.frombuffer(buf, np.uint8).reshape(H, W, 3), (1080, 1080 * H // W))
            c, ar = ring_centre(sm)
            if c is not None and ar > 15000: cs[i] = c * W / 1080
    dec.wait()
    if cs:
        ks = sorted(cs)
        for i in bl:
            near = [cs[k] for k in ks if abs(k - i) <= 4]
            if near and min(abs(k - i) for k in ks) <= 2: GROW[i] = np.median(near, 0)
        run_ = sorted(GROW)                  # ease the growth in and out at the ends of each stretch: never a pop
        for i in run_:
            back = next(n for n in range(99) if i - n - 1 not in GROW)
            ahead = next(n for n in range(99) if i + n + 1 not in GROW)
            GROW[i] = (GROW[i], min(1.0, (back + 1) / 5, (ahead + 1) / 5))
if lift or SYM or BLUE:
    dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', f'{tmp}/pic0.mp4', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'],
                           stdout=subprocess.PIPE)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r',
                            str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18' if H < 2000 else '12',
                            '-pix_fmt', 'yuv420p', f'{tmp}/pic0b.mp4'], stdin=subprocess.PIPE)
    luts, i = {}, 0
    while True:
        buf = dec.stdout.read(W * H * 3)
        if len(buf) < W * H * 3: break
        if i in SYM or i in BLUE:
            a = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
            if i in BLUE and i in GROW:          # her picks: 'a bit more' size; yellow kept, orange inside it
                (c, st) = GROW[i]
                g = grow(a, c, 560 * W / 1080, 0.48 * st)
                a = (cooked_ring(g, c, inner=0.45, pull_L=0.0, pull_ab=0.7) * st + g * (1 - st)).astype(np.uint8)
            if i in SYM:
                a = clean_core(a); mx, my, _, geo = sym_map(a, 0.2)
                a = soft_ring(cv2.remap(a, mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT), geo, (187, 151, 174))
            buf = a.tobytes()
        if i in lift:
            a = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
            g = lift[i]
            if g not in luts: luts[g] = np.clip(255 * ((np.arange(256) / 255) ** (1 / g)), 0, 255).astype(np.uint8)
            sm = cv2.resize(a, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
            hsv = cv2.cvtColor(sm, cv2.COLOR_BGR2HSV); sat = hsv[..., 1].astype(np.float32) / 255
            # v34 (her note: grey blotches on the black table): dark wood and deep shadows are left exactly as shot,
            # not smoothed and not lifted; only the mid-grey pan and plate get the lift
            dark = np.clip((48 - hsv[..., 2].astype(np.float32)) / 18, 0, 1)
            w = cv2.GaussianBlur(np.maximum(np.clip((sat - 0.22) / 0.18, 0, 1), dark), (0, 0), 1.5)
            w = cv2.resize(w, (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
            # v29 (her note: blotchy grain in strips on the pan and black areas): the pan and background are cleaned
            # with an edge-keeping smooth before they are lifted; the food (coloured) keeps its own texture
            bg = cv2.bilateralFilter(cv2.resize(a, (W // 2, H // 2), interpolation=cv2.INTER_AREA), 9, 18, 6)
            bg = cv2.bilateralFilter(bg, 9, 14, 6)
            bg = cv2.resize(bg, (W, H), interpolation=cv2.INTER_CUBIC)
            buf = (a * w + cv2.LUT(bg, luts[g]) * (1 - w)).astype(np.uint8).tobytes()
        enc.stdin.write(buf); i += 1
    enc.stdin.close(); enc.wait(); dec.wait()
    os.replace(f'{tmp}/pic0b.mp4', f'{tmp}/pic0.mp4')
    print(f'background lift on {len(lift)} frames', file=sys.stderr)
# v32 (her note: 'the cuts look picked from here and there'): the rings build up as one shot. Every join in the dosa
# part (pink, green, yellow, white, the swirl, the cooked dosa) is a soft dissolve; the swirl melts into the cooked
# dosa with a slow push in on both, so it reads as the swirl cooking. Each side holds its edge frame under the blend.
DOSA_PART = lambda p: p in ('C16PINK', 'C16YEL', 'C16WHITE') or in_shot(56.0, 56.7)(p) or in_shot(60.5, 63.4)(p) \
    or in_shot(66.3, 68.4)(p)
MELTS = []
if os.environ.get('DOSA_C') or os.environ.get('DOSA_D'):
    for k in range(1, len(frames)):
        if DOSA_PART(frames[k][0]) and DOSA_PART(frames[k - 1][0]):
            last = in_shot(66.3, 68.4)(frames[k][0])
            MELTS.append((round(fstart[k] * FPS), 9 if last else 5, last))
# v46 (her note: the idli shots should flow, not jump): a soft dissolve at every join between the mould shots
for k in range(1, len(frames)):
    if IDLI_PART(frames[k][0]) and IDLI_PART(frames[k - 1][0]): MELTS.append((round(fstart[k] * FPS), 5, False))
if MELTS:
    need = {j for K, h, _ in MELTS for j in range(K - h - 1, K + h + 1)}
    dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', f'{tmp}/pic0.mp4', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'],
                           stdout=subprocess.PIPE)
    keep, i = {}, 0
    while True:          # first pass: only the frames round each join are kept
        buf = dec.stdout.read(W * H * 3)
        if len(buf) < W * H * 3: break
        if i in need: keep[i] = np.frombuffer(buf, np.uint8).reshape(H, W, 3).copy()
        i += 1
    dec.wait()
    ease_ = lambda u: u * u * (3 - 2 * u)
    def zoom(a, z):
        if abs(z - 1) < 1e-4: return a
        M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, z)
        return cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    new_ = {}
    for K, h, last in MELTS:
        for j in range(K - h, K + h):
            u = (j - (K - h) + 0.5) / (2 * h); e = ease_(u)
            A, B = keep[min(j, K - 1)], keep[max(j, K)]
            if last:     # the swirl pushes in as the cooked dosa settles from a little closer
                A, B = zoom(A, 1 + (ZMAX - 1) * e), zoom(B, ZMAX - (ZMAX - 1) * e)
            new_[j] = (A.astype(np.float32) * (1 - e) + B.astype(np.float32) * e).astype(np.uint8)
    dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', f'{tmp}/pic0.mp4', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'],
                           stdout=subprocess.PIPE)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r',
                            str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18' if H < 2000 else '12',
                            '-pix_fmt', 'yuv420p', f'{tmp}/pic0b.mp4'], stdin=subprocess.PIPE)
    j = 0
    while True:          # second pass: the joins written in
        buf = dec.stdout.read(W * H * 3)
        if len(buf) < W * H * 3: break
        enc.stdin.write(new_[j].tobytes() if j in new_ else buf); j += 1
    enc.stdin.close(); enc.wait(); dec.wait()
    os.replace(f'{tmp}/pic0b.mp4', f'{tmp}/pic0.mp4')
    print('dosa joins softened at', ' '.join(f'{K / FPS:.2f}' for K, _, _ in MELTS), file=sys.stderr)
cuts, t = [], 0
for k, (pin, n, kind, speed, dz) in enumerate(frames):
    if k and LEAK_BEFORE(pin) and not LEAK_BEFORE(frames[k - 1][0]): cuts.append(t / FPS)
    t += n
lin, lch, cur = [], '', '[0:v]'
for i, c in enumerate(cuts):
    lin += ['-framerate', str(FPS), '-i', f'{tmp}/leak/%03d.png']
    lch += (f'[{i + 1}:v]scale={W}:{H},format=rgba,setpts=PTS-STARTPTS+{c - lead:.4f}/TB[l{i}];'
            f'{cur}[l{i}]overlay=eof_action=pass:format=auto[o{i}];')
    cur = f'[o{i}]'
print('light leaks at', ' '.join(f'{c:.2f}' for c in cuts), file=sys.stderr)
nl = len(cuts) + 1                     # the words layer comes in last, as raw frames, on top of everything
lin += ['-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-']
# v18 (her note: no cinematic feel): one warm, rich food look over the whole reel (never darker: brightness untouched)
# and a fine film grain, under the words
LOOK = 'eq=saturation=1.12,colorbalance=rm=0.035:gm=0.005:bm=-0.03:rh=0.02:bh=-0.02'
# v23 (her note: cinematic, professional grade, but never darker and never her face blown out). GRADE2=1 uses it.
# Soft film curve that lifts the mids (faces brighter by about 3%) and rolls the highlights off (faces never clip), a
# warm skin tone, gentle vibrance (food colours richer, skin left alone), fine grain. The sofa shots are lifted to match
# the kitchen (her face there was 6-7% darker). Shown to her as before/after stills first (grade-before-after.jpg).
# v24 (her pick: option 3 'Bright natural' from grade-options.pdf; no skin or white above 250 on any shot)
if True:
    sofa = [(fstart[k], fstart[k + 1]) for k, fr in enumerate(frames) if fr[2] == 'sync' and fr[0] >= 90]
    en = '+'.join(f'between(t,{a:.3f},{b:.3f})' for a, b in sofa) or '0'
    # v34 (her note: face blurred, oily and orange after the grade; table blotchy): a light lift only, her own colours,
    # no skin smoothing (the denoise made skin waxy and smeared hair and wood grain), blacks and highlights untouched
    LOOK = (f"curves=master='0/0 0.42/0.45 0.8/0.81 1/1':enable='{en}',"
            "curves=master='0/0 0.08/0.08 0.5/0.53 1/1',eq=saturation=1.03")
LOOK = 'null'         # v35 (her note): no colour grade at all, her footage exactly as shot
lch += f'[{nl}:v]setpts=PTS-STARTPTS[wl];{cur}{LOOK}[gr];[gr][wl]overlay=0:0:format=auto,'
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-i', f'{tmp}/pic0.mp4', *lin, '-filter_complex', lch + 'format=yuv420p[v]',
                      '-map', '[v]', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20' if H < 2000 else '12',
                      '-pix_fmt', 'yuv420p', f'{tmp}/pic.mp4'], stdin=subprocess.PIPE)
empty = bytes(W * H * 4)
for i in range(round(TOTAL * FPS)):
    cv = np.zeros((H, W, 4), np.uint8)
    p.stdin.write(cv.tobytes() if words_frame((i + 0.5) / FPS, cv) else empty)
p.stdin.close()
if p.wait(): sys.exit('words layer failed')

# ---- 3. sound: her voice only (no music), pieces end to end with tiny fades so no click, levelled
def speech_db(src, parts):
    """loudness of her speech in these parts (90th percentile of 50 ms levels), to even out voice-over and sync"""
    import numpy as np
    lv = []
    for a, ln in parts:
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{a:.3f}', '-t', f'{ln:.3f}', '-i', src, '-vn', '-ac', '1',
                              '-ar', '16000', '-af', 'highpass=f=80', '-f', 's16le', '-'], capture_output=True).stdout
        x = np.frombuffer(raw, np.int16).astype(float) / 32768
        x = x[:len(x) // 800 * 800].reshape(-1, 800)
        lv += list(10 * np.log10((x ** 2).mean(1) + 1e-12))
    return float(np.percentile(lv, 90)) if lv else -20.0


# her v9 check: the voice-over sat ~3 dB under her talking shots; each run of sound is levelled to the same speech level
groups, g = [], []
for k, (src, a, ln) in enumerate(sounds):
    if src == 'TONE' or (g and (sounds[g[-1]][0] != src or a > sounds[g[-1]][1] + sounds[g[-1]][2] + 0.3 and src == PHONE)):
        if g: groups.append(g)
        g = []
    if src != 'TONE': g.append(k)
if g: groups.append(g)
gains = [0.0] * len(sounds)
for g in groups:
    db = speech_db(sounds[g[0]][0], [(sounds[k][1], sounds[k][2]) for k in g])
    for k in g: gains[k] = max(-6.0, min(6.0, -16.0 - db))

afiles = []
for k, (src, a, ln) in enumerate(sounds):
    f = f'{tmp}/a{k:03d}.wav'
    if src == 'TONE':          # quiet room tone instead of dead digital silence (sounds like a drop-out)
        fade = f',afade=out:st={max(0, ln - 1.2):.4f}:d=1.2' if k == len(sounds) - 1 else ''
        run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'anoisesrc=r=48000:color=pink:amplitude=0.004:seed=7',
             '-t', f'{ln:.4f}', '-af', f'lowpass=f=3000,highpass=f=80,aformat=channel_layouts=stereo{fade}', f])
    else:
        run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{a:.4f}', '-t', f'{ln:.4f}', '-i', src, '-vn', '-ac', '2',
             '-ar', '48000', '-af', f'highpass=f=80,volume={gains[k]:.2f}dB,afade=in:d=0.012,'
             f'afade=out:st={max(0, ln - 0.012):.4f}:d=0.012', f])
    afiles.append(f)
with open(f'{tmp}/alist.txt', 'w') as fh:
    fh.writelines(f"file '{f}'\n" for f in afiles)
run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{tmp}/alist.txt',
     '-af', 'loudnorm=I=-15:TP=-1.5:LRA=6,alimiter=limit=0.89', '-ar', '48000', f'{tmp}/voice.wav'])
# v17 (her pick 4) / v18 (her note: the made-up sounds were bad): real recorded kitchen sounds (public domain, see
# sfx/SOURCES.md) under the cooking shots only, well under her voice: the pack's crinkle, the steel lid and steam,
# batter hitting the hot tawa and the sizzle. No sound where the real action is silent (cold batter pouring).
FOLEY = [(in_shot(20.90, 22.67), 'pack-crinkle', 0.2, -27), (in_shot(35.20, 37.13), 'steel-lid', 0.0, -23),
         (in_shot(37.13, 38.63), 'steam', 0.5, -32), (in_shot(55.17, 56.93), 'dosa-pour-sizzle', 0.0, -26),
         (in_shot(58.67, 63.40), 'tawa-sizzle', 1.0, -27),
         # v44 (her note: 'add SFX wherever they fit, the reel feels plain'): louder, and on more of the cooking shots
         # v45 (her note: 'batter makes no sound, it looks unnatural'): no pour or stir sounds on the batter
         (in_shot(63.40, 66.33), 'tawa-sizzle', 3.0, -29)]


def foley(name, dur, start, db):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{start:.3f}', '-t', f'{dur:.3f}', '-i',
                          os.path.join(HERE, 'sfx', name + '.wav'), '-ac', '1', '-ar', '48000', '-f', 's16le', '-'],
                         capture_output=True).stdout
    x = np.frombuffer(raw, np.int16).astype(float) / 32768
    t = np.arange(len(x)) / 48000
    blk = x[:len(x) // 2400 * 2400].reshape(-1, 2400)        # level by its loud parts (90th percentile of 50 ms)
    lv = np.sqrt(np.percentile((blk ** 2).mean(1), 90)) if len(blk) else 1e-3
    x = x * 10 ** (db / 20) / max(lv, 1e-4)
    return x * np.minimum(1, np.minimum(t / 0.05, (t[-1] - t) / 0.15 if len(t) else 1))


ftrack = np.zeros(int(TOTAL * 48000) + 48000)
for k, (pin, n, kind, speed, dz) in enumerate(frames):
    hit = next((m for m in FOLEY if m[0](pin)), None)
    if hit and kind == 'vo':
        y = foley(hit[1], n / FPS, hit[2], hit[3]); i = int(fstart[k] * 48000)
        ftrack[i:i + len(y)] += y
# v23 (her note: show me the sound effects): single sounds on the moments they belong to
def place(t, name, db, dur=3.0, start=0.0):
    if t is None: return
    y = foley(name, dur, start, db); i = int(t * 48000)
    ftrack[i:i + len(y)] += y[:max(0, len(ftrack) - i)]
# v24 (her note): no pops, squish, swoosh, pour, stir or sparkle: only the flip, a real utensil on the tawa
# v30: the flip shot is gone, and its spatula sound with it
# v44 (her note: 'add SFX wherever they fit, the reel feels plain'): free sounds (sfx/SOURCES.md) on each moment:
# a whoosh on every whip between her talking angles, a soft whoosh into each light leak, a soft pop as each caption
# comes in, a sparkle on the brand, and the real kitchen sound of each action
def at_pin(lo, hi): return next((fstart[k] for k, fr in enumerate(frames) if in_shot(lo, hi)(fr[0])), None)
def at_name(nm): return next((fstart[k] for k, fr in enumerate(frames) if fr[0] == nm), None)
MPEAK = {'punch': 0.01, 'whoosh-fast': 0.12, 'zoom-in': 0.25, 'reverse-whoosh': 0.34}
for t, snd, kind in sfx:     # her talking-angle moves, each with its own sound from her pack, loudest on the cut
    if snd in MPEAK: place(t - MPEAK[snd], snd, -34 if snd == 'punch' else -27, 0.8)
t = next((fstart[k] for k in range(1, len(frames)) if abs(fstart[k] - 2.10) < 0.05), None); place(t and t - 0.12, 'whoosh-fast', -30, 0.4)
t = next((fstart[k] for k in range(1, len(frames)) if abs(fstart[k] - 6.93) < 0.05), None); place(t and t - 0.12, 'whoosh-fast', -30, 0.4)
for t in (at_name('UDVIR'), at_pin(72.50, 75.00), at_pin(103.40, 106.1)):
    if t is not None: place(t - 0.3, 'leak-whoosh', -30, 0.7)
for t in pops: place(t, 'caption-pop', -31, 0.6)
for t in (at_pin(18.86, 20.97), at_pin(103.40, 106.1)):
    if t is not None: place(t + 0.3, 'pack-sparkle', -30, 1.6)
t = at_pin(63.40, 66.33); t is not None and place(t + 0.15, 'spatula-flip', -26, 0.3)
t = at_pin(40.0, 41.6); t is not None and place(t + 0.5, 'steel-clink', -28, 0.4)       # the stand set down
t = at_pin(72.50, 75.00); t is not None and place(t + 0.4, 'steel-clink', -30, 0.4)     # packing the tiffin
t = at_pin(75.00, 77.67); t is not None and place(t + 0.2, 'soft-squish', -32, 1.0)     # idlis into the tiffin
t = at_name('C45CHUT'); t is not None and place(t + 0.6, 'soft-squish', -30, 1.2)       # the chutney spooned in
t = at_pin(83.33, 85.07); t is not None and place(t + 0.3, 'steel-clink', -29, 0.4)     # the dosa into the tiffin
t = at_name('C46TIFFIN'); t is not None and place(t + 0.1, 'lid-click', -30, 0.4)
t = at_pin(41.9, 42.2); t is not None and place(t + 0.25, 'soft-squish', -28, 1.2)      # the idli torn open
import wave
with wave.open(f'{tmp}/foley.wav', 'wb') as wf:
    wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(48000)
    wf.writeframes((ftrack.clip(-1, 1) * 32767).astype(np.int16).tobytes())
run(['ffmpeg', '-v', 'error', '-y', '-i', f'{tmp}/voice.wav', '-i', f'{tmp}/foley.wav', '-filter_complex',
     '[1:a]aformat=sample_rates=48000:channel_layouts=stereo[f];[0:a][f]amix=inputs=2:normalize=0:duration=first,'
     'alimiter=limit=0.85:level=false[a]',      # v33 check: peaks kept under -1 dB (Instagram's re-encode can crackle)
     '-map', '[a]', '-ar', '48000', f'{tmp}/voicef.wav'])
os.replace(f'{tmp}/voicef.wav', f'{tmp}/voice.wav')
# v13: each move gets its own soft sound (her sound pack, my-styles/reel-moves/sfx), well under her voice; the light
# leaks an airy reverse whoosh. Each sound is placed so its loudest moment lands on the cut.
SFXDIR = os.path.join(HERE, '..', '..', 'my-styles', 'reel-moves', 'sfx', 'sounds')
PEAK = {'punch': 0.01, 'camera-shutter': 0.09, 'whoosh-fast': 0.12, 'zoom-in': 0.25, 'swipe': 0.10, 'sparkle': 0.11, 'whoosh-deep': 0.24, 'reverse-whoosh': 0.34}
GAIN = {'punch': 0.14, 'camera-shutter': 0.30, 'whoosh-fast': 0.30, 'zoom-in': 0.28, 'swipe': 0.30, 'sparkle': 0.22, 'whoosh-deep': 0.35, 'reverse-whoosh': 0.20}
sfx = []   # v24 (her note): natural sounds only, no whooshes on cuts
if sfx:
    ins, mixc = [], ''
    for i, (t0, name, _) in enumerate(sfx):
        ins += ['-i', os.path.join(SFXDIR, name + '.wav')]
        d = max(0, int((t0 - PEAK[name]) * 1000))
        mixc += f'[{i + 1}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={GAIN[name]},adelay={d}|{d}[s{i}];'
    mixc += '[0:a]' + ''.join(f'[s{i}]' for i in range(len(sfx))) + f'amix=inputs={len(sfx) + 1}:normalize=0:duration=first[a]'
    run(['ffmpeg', '-v', 'error', '-y', '-i', f'{tmp}/voice.wav', *ins, '-filter_complex', mixc, '-map', '[a]',
         '-ar', '48000', f'{tmp}/mix.wav'])
    os.replace(f'{tmp}/mix.wav', f'{tmp}/voice.wav')
run(['ffmpeg', '-v', 'error', '-y', '-i', f'{tmp}/pic.mp4', '-i', f'{tmp}/voice.wav', '-map', '0:v', '-map', '1:a',
     '-c:v', 'copy', '-bsf:v', 'h264_metadata=video_full_range_flag=0:colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1',
     '-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',   # v33g: label the colours, or phones show blacks grey and blotchy
     '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT])

t = 0                          # cut list for checking: output time, phone in-point, length
for pin, n, kind, speed, dz in frames:
    print(f'{t / FPS:6.2f}  phone {pin if not isinstance(pin, str) else -1:6.2f}  {n / FPS:4.2f}s  x{speed:.2f}  {kind}'); t += n
print(OUT, f'{TOTAL:.2f}s')
