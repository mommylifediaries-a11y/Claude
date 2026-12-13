"""Santa Land reel v6 timeline (v5 + her notes: enjoyment B-roll in her opening line, AIRIA on the words "Aria Mall", entry shots fast-then-slow, F fillers in the music breaks).
Her notes: fast but readable — shots of about 1.2-2.2 s like the reference reels (R4-R7), short 0.6 s bursts only for
decor; her order for the train (B1 B2 B3 B6 B4 B5, then the train's screen) and toy factory (C1 C2 first); every clip
once (70 clips incl. H6-H9 she sent later); AIRIA letters option 3; no text; her music; R7 effects (sparkle comet
reveal, sparkle streak wipe, defocus dissolve, glow dissolve, pixel glitch, gold dust).
Blocks: ('live', [(clip, in, len)]), ('music', [(clip, in, len[, speed])]), ('vo', vt0, vt1, [(clip, in, len[, speed])]).
In a 'vo' block the lengths are scaled to fill the voice piece; inner cuts snap to the music beat."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
AIRIA = os.path.normpath(f'{HERE}/../../airia-3d-letters/closeup/airia-closeup-option-3.mp4')
V0 = 'video-output-'
VA, VB, VC = V0 + '97D2C38D-9063-425E-9FEF-808DA27BD5DC-1.mp4', V0 + '9B66CAB0-50B4-4689-86EF-F54C3D81D0BC-1.mp4', V0 + '0F1B524E-E140-4698-AC11-92CF114DE20F-1.mp4'
BPM, PHASE = 160.0, 0.023
BEAT = 60 / BPM
def snap(t): return PHASE + round((t - PHASE) / BEAT) * BEAT

# her line (686A1110, live sound): "If you are looking for a Christmas plan (0-1.9) | that you and your kids will love (1.9-3.8) | I have found it (4.3-6.0)"
OPEN = [('686A1110.mp4', 0.0, 1.9), ('686A1109.mp4', 0.3, 1.15), ('686A1095.mp4', 0.0, 1.2), ('686A1110.mp4', 4.25, 2.15)]  # enjoyment B-roll
BLOCKS = [
    ('music', [('686A1112.mp4', 0.0, 2.625, 'ramp')]),                                                        # A2 entering: fast, then slow
    ('vo', 1.30, 3.53, [('686A1114.mp4', 0.3, 1, 'ramp')]),                                                   # A3 "And our adventure starts right here at"
    ('vo', 3.53, 4.68, [(AIRIA, 0.0, 1)]),                                                                    # "Aria Mall": the letters stand up
    ('music', [(AIRIA, 1.15, 1.125)]),                                                                        # (same shot continues while they land)
    ('vo', 4.68, 11.97, [('686A1042.mp4', 0.3, 1.6), ('686A1066.mp4', 0.5, 1.9), ('686A1068.mp4', 5.5, 2.0),
                         ('686A1071.mp4', 0.0, 1.8)]),                                                        # B1 B2 B3 (wave) B6
    ('music', [(VA, 0.0, 1.5), ('686A1072.mp4', 0.3, 1.5), (VA, 2.4, 1.875),                                   # B4 happy, B5, the screen
               ('686A1053.mp4', 0.3, 1.125), ('686A1054.mp4', 0.8, 1.125)]),                                       # fillers F9 F10
    ('vo', 11.97, 21.09, [('686A1035.mp4', 0.2, 1.4), ('686A1036.mp4', 0.2, 1.3), ('686A1030.mp4', 0.3, 1.6),
                          ('686A1031.mp4', 0, 1.5), ('686A1032.mp4', 0.2, 1.1), ('686A1033.mp4', 0.0, 1.1),
                          ('686A1034.mp4', 0.0, 1.1)]),                                                       # C1-C7
    ('music', [('686A1038.mp4', 0.3, 1.125), ('686A1080.mp4', 1.6, 1.125), ('686A1085.mp4', 0.8, 1.125),
               ('686A1087.mp4', 1.2, 1.125), ('686A1088.mp4', 0.8, 1.125), ('686A1090.mp4', 3.2, 1.875),           # C8-C13
               ('686A1039.mp4', 0.3, 1.125), ('686A1026.mp4', 0.3, 1.125)]),                                       # fillers F1 F3
    ('vo', 21.09, 28.43, [('686A1081.mp4', 0.2, 1.4), (VB, 2.9, 1.8), ('686A1017.mp4', 0.2, 1.3), (VC, 2.0, 1.5),
                          ('686A1018.mp4', 0.3, 1.3)]),                                                       # D1-D5
    ('music', [('686A1016.mp4', 0.2, 1.125), ('686A1019.mp4', 1.0, 1.125), ('686A1021.mov', 1.3, 1.125),
               ('686A1021.mp4', 0.3, 1.125), ('686A1022.mp4', 1.4, 1.125), ('686A1023.mp4', 0.0, 1.125),         # D6-D11
               ('686A1043.mp4', 0.3, 1.125)]),                                                                  # filler F2
    ('vo', 28.43, 36.44, [('686A1092.mp4', 1.2, 2.4), ('686A1094.mp4', 0.3, 2.4),
                          ('IMG_4174.MOV', 0, 3.2)]),                                                         # E1 E2 E3
    ('live', [('IMG_4174.MOV', 3.2, 1.7)]),                                                                   # "Merry Christmas. Bye!"
    ('music', [('686A1048.mp4', 0.3, 1.125), ('686A1049.mp4', 0.3, 1.125), ('686A1052.mp4', 0.3, 1.125)]),          # fillers F6 F7 F8 (Santa's mailbox)
    ('vo', 36.44, 39.20, [('686A1024.mp4', 0.3, 1), ('686A1025.mp4', 1.4, 1)]),                               # F4 F5 "so much happening here"
    ('vo', 39.20, 41.49, [('686A1108.mp4', 0.3, 1)]),                                                         # G1 "meet our dear Santa"
    ('music', [('686A1115.mp4', 0.3, 1.875)]),                                                                # G2
    ('vo', 41.49, 44.80, [('686A1097.mp4', 0.0, 1.0), ('686A1098.mp4', 2.0, 1.1), ('686A1099.mp4', 0.8, 1.2)]),  # H1 H6 H2
    ('music', [('686A1101.mp4', 0.5, 1.125), ('686A1102.mp4', 0.8, 1.125), ('686A1105.mp4', 0.3, 1.125),
               ('686A1104.mp4', 1.4, 1.5), ('686A1107.mp4', 0.6, 1.5), ('686A1107.mov', 0.6, 1.5)]),           # H3 H4 H5 H7 H8 H9
    ('vo', 44.80, 49.54, [('686A1076.mp4', 0.0, 1.6), ('686A1077.mp4', 0.3, 1.6), ('686A1078.mp4', 0.5, 1.5)]),  # I1-I3
    ('vo', 49.54, 56.23, [('686A1064.mp4', 0.0, 1.6), ('686A1057.mp4', 0.2, 1.0), ('686A1058.mp4', 0.2, 1.0),
                          ('686A1062.mp4', 0.2, 1.0), ('686A1096.mp4', 0, 2.4)]),                              # K1 J1-J3 K4
    ('vo', 56.23, 66.40, [('686A1122.mp4', 1.6, 3.4), ('686A1123.mp4', 0.0, 2.6, .4), ('686A1245.mp4', 0.3, 4.2)]),  # L1 L2 A4
]
TAIL = 1.4

EDL, VOICE_PIECES, LIVE = [], [], [('686A1110.mp4', 0.0, 6.4, 0.0)]
t = 0.0
for c, tin, d in OPEN: EDL.append((round(t, 3), c, tin, 1)); t += d
BOY = POLA = None
for b in BLOCKS:
    if b[0] == 'live':
        for c, tin, d in b[1]: EDL.append((round(t, 3), c, tin, 1)); LIVE.append((c, tin, tin + d, t)); t += d
        continue
    if b[0] == 'music': clips = b[1]; dur = sum(cl[2] for cl in clips); k = 1
    else:
        _, v0, v1, clips = b; dur = v1 - v0; VOICE_PIECES.append((v0, v1, t))
        fixed = sum(cl[2] for cl in clips if cl[0] in ('still:booth.png', 'IMG_4174.MOV'))
        k = (dur - fixed) / (sum(cl[2] for cl in clips) - fixed)
    s = t; t_end = t + dur
    for j, cl in enumerate(clips):
        c, tin, d = cl[:3]; sp = cl[3] if len(cl) > 3 else 1
        if c not in ('still:booth.png', 'IMG_4174.MOV'): d *= k
        e = t_end if j == len(clips) - 1 else s + d
        if b[0] == 'vo' and j < len(clips) - 1 and c != 'still:booth.png' and clips[j + 1][0] != 'still:booth.png' and snap(e) - s > .45:
            e = snap(e)                                                                  # cuts land on the beat
        if c == '686A1031.mp4': tin = 1.2 - (e - s); BOY = (e, e + .7)
        if c == '686A1096.mp4': POLA = (s + 1.2, e)
        if c == 'IMG_4174.MOV': tin = max(0, 3.2 - (e - s))
        EDL.append((round(s, 3), c, tin, sp)); s = e
    t = t_end
END = t + TAIL

def R(vt):
    for v0, v1, at in VOICE_PIECES:
        if v0 - 1e-6 <= vt <= v1 + 1e-6: return at + vt - v0
    raise ValueError(vt)
def start_of(clip, n=0): return [e[0] for e in EDL if e[1] == clip][n]

# T25 cut-out moves: the next shot's subject enters over the current shot, then the cut
MOVES = []
for clip, cut, kind in [('686A1035.mp4', 'toy_cut.png', 'drop'), ('686A1081.mp4', 'donut_cut.png', 'fly'),
                        ('686A1108.mp4', 'santa_cut.png', 'rise'),
                        ('686A1076.mp4', 'sleigh_cut.png', 'left'), ('686A1064.mp4', 'mom_cut.png', 'rise')]:
    s = start_of(clip); MOVES.append((s - .6, s, cut, kind))
# transitions (her R7 edit + R4-R6); cuts not listed are hard cuts on the beat
PLAN = [('686A1109.mp4', 'defocus'), ('686A1095.mp4', 'whip'), (('686A1110.mp4', 1), 'defocus'), ('686A1112.mp4', 'comet'), ('686A1114.mp4', 'glow'),
        (AIRIA, 'flash'), ('686A1042.mp4', 'glow'), ('686A1066.mp4', 'streak'), ('686A1068.mp4', 'defocus'), ('686A1071.mp4', 'glow'),
        (VA, 'dissolve'), ('686A1072.mp4', 'whip'), ((VA, 1), 'glitch'), ('686A1053.mp4', 'streak'), ('686A1054.mp4', 'punch'),
        ('686A1036.mp4', 'punch'), ('686A1030.mp4', 'streak'), ('686A1032.mp4', 'whip'), ('686A1034.mp4', 'punch'),
        ('686A1038.mp4', 'defocus'), ('686A1085.mp4', 'whip'), ('686A1088.mp4', 'whip'), ('686A1090.mp4', 'glow'), ('686A1039.mp4', 'streak'), ('686A1026.mp4', 'whip'),
        (VB, 'whip'), (VC, 'defocus'), ('686A1016.mp4', 'streak'), ('686A1021.mov', 'punch'), ('686A1022.mp4', 'whip'), ('686A1023.mp4', 'glow'), ('686A1043.mp4', 'whip'),
        ('686A1092.mp4', 'ink'), ('IMG_4174.MOV', 'punch'),
        ('686A1048.mp4', 'flash'), ('686A1049.mp4', 'whip'), ('686A1052.mp4', 'punch'), ('686A1024.mp4', 'streak'), ('686A1025.mp4', 'defocus'),
        ('686A1115.mp4', 'defocus'), ('686A1097.mp4', 'streak'), ('686A1098.mp4', 'whip'), ('686A1101.mp4', 'whip'), ('686A1104.mp4', 'defocus'),
        ('686A1107.mp4', 'whip'), ('686A1107.mov', 'punch'), ('686A1077.mp4', 'defocus'), ('686A1078.mp4', 'whip'),
        ('686A1057.mp4', 'glitch'), ('686A1058.mp4', 'whip'), ('686A1062.mp4', 'whip'), ('686A1096.mp4', 'streak'),
        ('686A1122.mp4', 'glow'), ('686A1123.mp4', 'defocus'), ('686A1245.mp4', 'xzoom')]
LEN = {'whip': .25, 'punch': .3, 'flash': .35, 'bokeh': .3, 'leak': .5, 'ink': .45, 'xzoom': .5, 'comet': 1.0, 'streak': .45,
       'defocus': .5, 'glow': .5, 'glitch': .4, 'dissolve': .5}
# clean edit (her verdict on v6: homemade effects and cut-outs looked cheap): no cut-outs, no boy-on-white, no polaroid;
# only clean transitions: dissolves, whip pans, zoom punches, cross-zoom, short white flash
MOVES = []; BOY = POLA = (-99, -98)
CLEAN = {'comet': 'dissolve', 'streak': 'whip', 'glitch': 'whip', 'glow': 'dissolve', 'defocus': 'dissolve', 'ink': 'whip'}
PLAN = [(c, CLEAN.get(k, k)) for c, k in PLAN]
_w = [i for i, (c, k) in enumerate(PLAN) if k == 'whip']
PLAN = [p for i, p in enumerate(PLAN) if i not in _w[1::2]]          # every other whip becomes a hard cut on the beat
TRANS = sorted((start_of(*(c if isinstance(c, tuple) else (c,))), k, LEN[k]) for c, k in PLAN)
ARCH = None

if __name__ == '__main__':
    import glob, numpy as np
    for e in EDL: print(f'{e[0]:6.2f} {os.path.basename(e[1])[:30]:30s} in {e[2]:.2f} x{e[3]}')
    print('END', round(END, 2), 'BOY', BOY, 'POLA', POLA)
    print('VOICE', [(a, b, round(c, 2)) for a, b, c in VOICE_PIECES]); print('LIVE', LIVE)
    used = [os.path.basename(e[1]) for e in EDL if not e[1].startswith(('still', '/'))]
    raw = {os.path.basename(p) for p in glob.glob('/tmp/claude-0/s/682109485492/scratchpad/raw/*') if p.lower().endswith(('.mp4', '.mov'))}
    print('missing:', sorted(raw - set(used)), ' repeated:', sorted({u for u in used if used.count(u) > 1}))
    d = np.diff([e[0] for e in EDL] + [END]); print('shots', len(EDL), 'median %.2f mean %.2f min %.2f max %.2f' % (np.median(d), d.mean(), d.min(), d.max()))
