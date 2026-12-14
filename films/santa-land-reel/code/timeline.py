"""Santa Land reel v8 timeline.
Her verdict on v7: too many shots and repetitive, cuts not smooth, no object cut-outs — copy the references.
So, like R5/R6: about 40 of the best shots (no two showing the same thing), held 1.8-3 s with a slow push-in, smooth
dissolves and cross-zooms, and R6-style match-cut cut-outs (the next shot's subject pops/rises in at exactly its own
place, then the cut). Her order for train and toy factory, AIRIA option 3 on "Aria Mall", entry fast-then-slow,
fillers in the music breaks, no text, her music.
Blocks: ('live', [(clip, in, len)]), ('music', [(clip, in, len[, speed])]), ('vo', vt0, vt1, [(clip, in, len[, speed])])."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
AIRIA = os.path.normpath(f'{HERE}/../../airia-3d-letters/closeup/airia-closeup-option-3-hd.mp4')
V0 = 'video-output-'
VA, VB, VC = V0 + '97D2C38D-9063-425E-9FEF-808DA27BD5DC-1.mp4', V0 + '9B66CAB0-50B4-4689-86EF-F54C3D81D0BC-1.mp4', V0 + '0F1B524E-E140-4698-AC11-92CF114DE20F-1.mp4'
AN = 'activity-new.mov'
HD = 'her-decor.mov'   # her own decorations edit with her cut-out animations (sent earlier)   # her own activities clip (sent 2026-12-13)
BPM, PHASE = 160.0, 0.023
BEAT = 60 / BPM
def snap(t): return PHASE + round((t - PHASE) / BEAT) * BEAT

# her line (686A1110, live): "If you are looking for a Christmas plan (0-1.9) | that you and your kids will love (1.9-3.8) | I have found it"
# her note: no empty space inside the line -> the pauses are cut out (speech 0.18-1.50, 1.66-2.84, 3.00-4.06, 4.58-6.06)
LINE = [(0.15, 1.53), (1.63, 2.87), (2.97, 4.12), (4.50, 6.12)]
_at = [0.0]
for a_, b_ in LINE: _at.append(_at[-1] + b_ - a_)
# her notes: during "If you're looking for a Christmas plan" show the place's facades (toy factory, kids activity area),
# keep our Santa shot and Udveer dancing for "that you and your kids will love"; every cut on the music beat.
# (her voice keeps its own joins, LIVE below; the pictures cut on the beat around it)
# her notes: "If you're looking for a" on camera; "Christmas plan" = the Christmas tree cut-out comes down;
# "that you" = our Santa shot; "kids" = Udveer dancing; then her again for "I have found it"
TRIAL = os.environ.get('TRIAL', '1') == '1'   # trial parts (not in the reel): moving opening, train reaction, Santa on white, photo-freeze ending
OPEN = [('686A1110.mp4', LINE[0][0], 1.898),                     # her note: tree shot removed -> "If you're looking for a Christmas plan" on camera
        ('686A1108.mp4', 0.3, .875), ('686A1109.mp4', 0.3, .997, 'ramp2'), ('686A1110.mp4', LINE[3][0], .753)]   # her approved trial: "I have" on camera, "found it" over the walk-in
TREE = (0.95, 1.25)
TEXTPOP = os.environ.get('S', '/tmp/claude-0/s/682109485492/scratchpad') + '/cut/1112_textpop.mkv'   # made by textpop.py
_C = os.environ.get('S', '/tmp/claude-0/s/682109485492/scratchpad') + '/cut/'
SANTA_HD, FACES, SCREEN, ELF = _C + 'santa_drive_hd.mp4', _C + 'train_faces.mp4', _C + 'train_screen.mp4', _C + 'elf_src.mp4'   # her 720p clip as it is (no AI)   # made by prep/ (see prep/train.sh)
V2 = os.environ.get('V2', '1') == '1'   # her shortening notes (approved): shorter hug, donut and phone
BLOCKS = [
    # her notes: entry shots were 4.85 s (too long), then 2.2 s (too fast) -> middle, about 3.5 s
    ('music', [(TEXTPOP, 0.0, 1.125)]),                          # her note: the Santa Land text comes out in 3D and goes back in
    ('vo', 1.30, 3.53, [('686A1114.mp4', 0.88, 1, 'ramp')]),       # her trimmed part of A3 starts at 0.88 s                                       # A3 "And our adventure starts right here at"
    ('vo', 3.53, 4.68, [(AIRIA, 0.0, 1)]),                                                        # "Aria Mall"
    ('music', [(AIRIA, 1.15, 1.125)]),
    # her note "reel too long": walking to the train and the bye wave play faster; your faces move under the voice
    ('vo', 4.68, 11.97, [('686A1042.mp4', 0.3, 1.6), ('686A1066.mp4', 0.8, 1.3, 1.4), ('686A1068.mp4', 5.4, 1.4, 1.3),
                         ('santa-tree-4k.mp4', 0.0, 1.05), (SCREEN, 0.0, 1.85)]),   # her approved train: the film first
    ('music', [(VA, 0.0, 2.25)]),   # her approved train: then your faces (the lit part) watching it
    # toy factory, her order: C1 sign, C2 sign close on "Santa's toy factory"; C3 running, C4 excited on "fascinated";
    # C6 building, C9 colouring on "didn't want to leave"; then music: C7 hands, C10 colouring close, C12 stuffing, C13 the hug
    # her notes: the voice starts with the toy factory (leading pause trimmed); the kit hand-over much shorter
    ('vo', 12.25, 21.09, [('686A1035.mp4', 0.1, 1.6), ('686A1030.mp4', 0.13, 1.05),   # her note: C2 sign close-up removed
                          ('686A1031.mp4', 0.57, 1.45),   # her note: match cut on the jump: C3 ends as his arms go up, C4 starts mid-jump
                          ('686A1032.mp4', 0.16, .9), ('686A1033.mp4', 0.0, 1.5, .82), ('686A1080.mp4', 1.5, 1.2)]),
    ('music', [('686A1085.mp4', 0.8, 1.125), ('686A1088.mp4', 0.6, 1.125), ('686A1090.mp4', 0.0, 3.375) if not V2 else ('686A1090.mp4', 0.3, 2.25)]),   # her note: the hug clip only until the elephant is in your hands and your expression,   # her note: the hug is an emotional moment -> the whole clip, no effect on it
    # donut factory (R6 + her own donut edit): D1 facade with a gold comet round the sign on "donut factory"; D2 the whole
    # collect-the-box moment (R6 keeps it whole); D3 opening the box; D4 decorating together
    # her notes: show every emotion whole -> he rings the bell, the donut box comes out, his excitement (whole window clip);
    # then opening the box (your excitement), making the design with the icing, the sprinkles, his excitement
    # her storyboard notes: 1 ok; 2 (window) a little faster; 3 and 4 swapped, the decorating-together shot much shorter;
    # removed: sprinkles, smiling, the wave
    # her note "fast": the whole donut part quicker -> shorter shots, the window a bit faster again
    *([('vo', 21.09, 28.43, [('686A1081.mp4', 0.0, 1.5), (VB, 0.0, 3.0, 1.5), (VC, 0.2, 1.3), ('686A1017.mp4', 0.0, 1.4)]),
       ('music', [('686A1016.mp4', 0.2, 1.125), ('686A1018.mp4', 0.2, 1.125), ('686A1023.mp4', 0.2, .75), ('686A1022.mp4', 1.1, 1.5)])] if not V2 else
      # trial: "not going to lie..." dropped; the donut shots run quicker on the music
      [('vo', 21.09, 23.85, [('686A1081.mp4', 0.0, 2.7, .97)]),   # her note: the whole word "factory" (voice runs on to 24.02, below)
       ('music', [(VB, 0.0, 2.25, 1.6), (VC, 0.2, .75), ('686A1017.mp4', 0.0, .75), ('686A1016.mp4', 0.2, .75),
                  ('686A1018.mp4', 0.2, .75), ('686A1023.mp4', 0.2, .75), ('686A1022.mp4', 1.1, 1.125)])]),
    # phone call (R4/R5/R6: the booth wide as they run in, then the close-up on the phone): E1 running into the booth,
    # E2 on the phone with you watching, E3 his close-up talking to Santa, then his own "Merry Christmas... Bye!"
    ('vo', 28.43, 36.44, [('686A1092.mp4', 0.6, 2.7), ('686A1094.mp4', 3.3, 2.3), ('IMG_4174.MOV', 0, 3.0)]) if not V2 else
    ('vo', 32.0, 36.44, [('686A1092.mp4', 1.2, 1.4), ('686A1094.mp4', 3.3, 1.3), ('IMG_4174.MOV', 1.5, 1.7)]),   # trial: "But obviously... one important call" dropped
    ('live', [('IMG_4174.MOV', 3.2, 1.7)]),                                                       # "Merry Christmas. Bye!"
    # her note: Santa's mailbox not needed -> the phone part ends on his "Merry Christmas... Bye!"
    # her notes: no breaks inside a line; Santa on "Santa"; activities = drawing -> the lady -> he shows it, over two lines
    ('vo', 36.80, 41.49, [('santa-tree-4k.mp4', 1.3, 1.4), ('686A1109.mp4', 2.1, 1.25), ('686A1115.mp4', 0.0, 1.95, .88)]),   # her note: Santa on white rejected   # so much happening here / meet our dear Santa
    ('vo', 41.49, 44.80, [('686A1097.mp4', 0.0, 1.0), ('686A1099.mp4', 1.0, 1.2), ('686A1102.mp4', 0.75, 1.2)]),          # so many activities to try and so much to explore: drawing, the lady
    ('vo', 44.80, 49.54, [('686A1104.mp4', 0.5, 2.4), ('686A1107.mov', 0.25, 2.1, 1.25)]),          # so much fun... lost track of time: she gives it, he shows it
    # her note: the ending must be the most attractive -> cut-outs, the Christmas tree drop, gold effects, transitions
    ('music', [('686A1076.mp4', 0.0, 1.125), ('still:tree_plate.png', 0, .375), ('686A1039.mp4', 0.3, 1.125)]),   # her note: keep the sleigh slide-in and the tree drop   # trial v4: one clean sleigh shot (no cut-outs, no second tree)   # her note: short music gap: sleigh slides in, the tree drops in
    *([('vo', 49.54, 56.23, [(HD, 7.1, 3.9), ('686A1062.mp4', 0.0, 2.3, .87)])] if not TRIAL else []),   # honestly...: her reindeer + gift-box pops, her nutcracker -> mum pops in, the clear photo screen (J3)
    *([('vo', 56.23, 66.40, [('686A1122.mp4', 0.75, .9, 2.0), ('686A1122.mp4', 2.77, 1.8), ('686A1123.mp4', 0.0, 1.9, .6), ('686A1096.mp4', 0.3, 1.6), ('686A1245.mp4', 0.0, 4.0)])] if not TRIAL else
      # trial ending v3, one idea: "our day ends, the memory stays - now it's your turn"
      # trial v4: honestly... -> the bench photo click (the one photo we take home); we walk out; the arch; arms open; end slate
      [('vo', 49.54, 56.13, [(HD, 7.0, 3.45), ('686A1096.mp4', 0.3, 1.2), ('still:pola.png', 0, 2.2)]),   # her animation from the reindeer pop through the gift-box pop
       ('vo', 56.34, 59.15, [('686A1122.mp4', 0.75, .9, 2.0), ('686A1122.mp4', 2.77, 1.9)]),   # planning an outing with your family: we walk out, bye
       ('vo', 59.15, 60.98, [('686A1123.mp4', 0.0, 1.85, .6)]),                              # Santa Land at Aria Mall: the arch at dusk
       ('vo', 61.27, 63.32, [('686A1064.mp4', 0.0, 2.55, .98)]),                             # should definitely be on the list: arms open
       ('vo', 63.80, 66.40, [('686A1245.mp4', 0.0, 2.85)])]),                                # tickets: end slate
]
TAIL = 1.4

# her note 'tighten the empty spaces in my voice at the end': pauses taken out of the voice-over (voice-file seconds)
SKIPS = [(54.57, 54.97)] if TRIAL else []   # plus tighter block edges at 56.13/56.34, 60.98/61.27, 63.32/63.80
EDL, VOICE_PIECES, LIVE = [], [], [('686A1110.mp4', a_, b_, at) for (a_, b_), at in zip(LINE, _at)]
t = 0.0
for c, tin, d, *sp in OPEN: EDL.append((round(t, 3), c, tin, sp[0] if sp else 1)); t += d
ENTRANCE_END = None
for b in BLOCKS:
    if b[0] == 'live':
        for c, tin, d in b[1]: EDL.append((round(t, 3), c, tin, 1)); LIVE.append((c, tin, tin + d, t)); t += d
        continue
    if b[0] == 'music': clips = b[1]; dur = sum(cl[2] for cl in clips); k = 1
    else:
        _, v0, v1, clips = b; dur = v1 - v0
        sk = [(a_, b_) for a_, b_ in SKIPS if v0 < a_ < b_ < v1]; at_, p_ = t, v0
        for a_, b_ in sk: VOICE_PIECES.append((p_, a_, at_)); at_ += a_ - p_; p_ = b_; dur -= b_ - a_
        VOICE_PIECES.append((p_, v1, at_))
        fixed = sum(cl[2] for cl in clips if cl[0] == 'IMG_4174.MOV')
        k = (dur - fixed) / (sum(cl[2] for cl in clips) - fixed)
    s = t; t_end = t + dur
    for j, cl in enumerate(clips):
        c, tin, d = cl[:3]; sp = cl[3] if len(cl) > 3 else 1
        if c != 'IMG_4174.MOV': d *= k
        e = t_end if j == len(clips) - 1 else s + d
        if b[0] == 'vo' and j < len(clips) - 1 and snap(e) - s > .8: e = snap(e)                  # cuts land on the beat
        if c == 'IMG_4174.MOV': tin = max(0, 3.2 - (e - s))
        EDL.append((round(s, 3), c, tin, sp)); s = e
    t = t_end
END = t + TAIL

VOICE_PIECES = [(v0, 24.02 if (V2 and v0 == 21.09) else v1, t) for v0, v1, t in VOICE_PIECES]   # her note: "factory" was cut short
if V2: VOICE_PIECES.append((24.02, 28.30, [e[0] for e in EDL if e[1] == VB][0] + .3))   # her note 'the voice disappears after the donut': 'not going to lie, I was as excited as Udweer' back over the donut shots
def R(vt):
    for v0, v1, at in VOICE_PIECES:
        if v0 - 1e-6 <= vt <= v1 + 1e-6: return at + vt - v0
    raise ValueError(vt)
def start_of(clip, n=0): return [e[0] for e in EDL if e[1] == clip][n]

# R6-style match-cut cut-outs: the next shot's subject appears at exactly its own place (0.5 s), then the cut
MOVES = []
for clip, cut, kind in [                        ('686A1076.mp4', 'sleigh_cut.png', 'left')]:
    s = start_of(clip); MOVES.append((s - .5, s, cut, kind))
MOVES.append((start_of('still:tree_plate.png'), start_of('686A1039.mp4'), 'tree_cut.png', 'drop'))   # the tree comes down into its own place
BOY = POLA = (-99, -98)                     # not used in this version
# smooth transitions on the other cuts; a few cuts stay hard on the beat
PLAN = [(TEXTPOP, 'cut'),   # fixes 1 and 6: clean cuts on the beat, no ghost blends, no grey dip
        ('686A1114.mp4', 'cut'),
        (AIRIA, 'spin'), ('686A1042.mp4', 'cut'),   # train part: her notes -> clean cuts on the beat, no ghost blends, no blur
        ('686A1066.mp4', 'cut'), ('686A1068.mp4', 'cut'), ('santa-tree-4k.mp4', 'cut'), (VA, 'cut'), (SCREEN, 'cut'),   # fix 1: no ghost blends
        # toy factory, moves from the reference reels: R8 white flash + gold comet round the facade, R6 sign cut-out,
        # R6 push (no blur), R5 punch-in on the same action (her fix 6: no grey dip), R4/R5 wide -> close-up, R8 gold streak out
        ('686A1035.mp4', 'flash'), ('686A1030.mp4', 'whip'), ('686A1031.mp4', 'cut'), ('686A1032.mp4', 'cut'), ('686A1033.mp4', 'cut'),
        ('686A1080.mp4', 'cut'), ('686A1085.mp4', 'cut'), ('686A1088.mp4', 'cut'), ('686A1090.mp4', 'cut'),
        # donut: clean cut + gold comet into the facade (her edit), R6 push (no blur) to the window, her white flash, then cuts on the beat
        ('686A1081.mp4', 'cut'), (VB, 'whip'), (VC, 'flash'), ('686A1017.mp4', 'cut'),
        ('686A1016.mp4', 'cut'), ('686A1018.mp4', 'cut'), ('686A1023.mp4', 'cut'), ('686A1022.mp4', 'cut'),
        ('686A1092.mp4', 'cut'), ('686A1094.mp4', 'cut'), ('IMG_4174.MOV', 'cut'),   # phone: R6 push in (no blur), then clean cuts
        (('686A1109.mp4', 1), 'cut'), ('686A1115.mp4', 'cut'), ('686A1097.mp4', 'cut'), ('686A1099.mp4', 'cut'), ('686A1102.mp4', 'cut'), ('686A1104.mp4', 'cut'), ('686A1107.mov', 'cut'),
        *([('686A1039.mp4', 'cut'), ((HD, 0), 'flash'), ('686A1062.mp4', 'flash')] if not TRIAL else [('686A1039.mp4', 'cut'), ((HD, 0), 'flash')]),
        ('686A1122.mp4', 'flash' if not TRIAL else 'cut'), ('686A1096.mp4', 'cut'), ('686A1123.mp4', 'cut')] + ([('686A1245.mp4', 'cut')] if not TRIAL else [('still:pola.png', 'flash'), ('686A1064.mp4', 'cut'), ('686A1245.mp4', 'cut')])
LEN = {'cut': 0, 'archfly': .87, 'mix': .3, 'whip': .3, 'flash': .35, 'xzoom': .5, 'dissolve': .5, 'dip': .5, 'zoomthru': .5, 'spin': .6}
ENTRANCE_END = start_of('686A1042.mp4')                  # her note: the R5 entrance ends on "Aria Mall"; a cut, then other effects
TRANS = sorted((start_of(*(c if isinstance(c, tuple) else (c,))), k, LEN[k]) for c, k in PLAN)
ARCH = None

if __name__ == '__main__':
    import numpy as np
    for e in EDL: print(f'{e[0]:6.2f} {os.path.basename(e[1])[:30]:30s} in {e[2]:.2f} x{e[3]}')
    print('END', round(END, 2))
    d = np.diff([e[0] for e in EDL] + [END]); print('shots', len(EDL), 'median %.2f mean %.2f min %.2f max %.2f' % (np.median(d), d.mean(), d.min(), d.max()))

# her own edit's effects (reference 0b462c6f), on the entrance and train part: where each one sits
GOLDFX = {'comet': start_of(TEXTPOP), 'bloom': start_of('686A1042.mp4'), 'streak': start_of('686A1066.mp4'),
          'bokeh': start_of('686A1068.mp4'), 'white': start_of('santa-tree-4k.mp4'), 'blocks': -99,   # her note: block glitch removed (clean cut into the screen)
          'specks': (start_of(TEXTPOP), 999),   # her note: effects kept even through the whole reel
          # toy factory: warm glow from the dark train into the bright toy factory; a bokeh burst into the making-toys music
          'bloom2': -99, 'comet2': start_of('686A1035.mp4'), 'bokeh2': start_of('686A1085.mp4'), 'streak2': -99, 'comet3': start_of('686A1081.mp4'), 'bokeh3': -99, 'bloom3': start_of('686A1016.mp4'),
          # ending: bokeh into the sleigh close-up, gold spiral up the tree, comet round the Santa Land sign at dusk, bokeh + sparkles to the end
          'bokeh4': -99, 'streak3': start_of('686A1039.mp4'), 'bloom4': start_of('686A1123.mp4') if not TRIAL else -99, 'comet4': start_of('686A1123.mp4'),
          'bokeh5': start_of('686A1245.mp4') if not TRIAL else -99, 'specks2': (999, 999),
          # phone + activities had no effects: a bokeh into the phone booth, a warm glow onto Santa, a bokeh into the Kids Activity Area
          'bokeh6': start_of('686A1092.mp4'), 'bloom5': start_of('686A1115.mp4'), 'bokeh7': start_of('686A1097.mp4')}   # her edit: a warm light flare into the icing close-up   # her note: no gold streak over the hug
