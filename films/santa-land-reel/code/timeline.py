"""Santa Land reel v2 timeline. Every one of the 66 clips is used (see clip-groups/).
Order: her on-camera line (686A1110, live sound) -> entering Santa Land -> voice-over story.
Voice-over times (vt) are from the recording; R(vt) maps them to reel time, with short gaps
cut into the voice (only between sentences) for live sound and quick montages."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
AIRIA = f'{HERE}/../../airia-3d-letters/closeup/airia-closeup-option-1.mp4'
V0 = 'video-output-'
BUS_IN, DON_BOX, DON_OPEN = V0 + '97D2C38D-9063-425E-9FEF-808DA27BD5DC-1.mp4', V0 + '9B66CAB0-50B4-4689-86EF-F54C3D81D0BC-1.mp4', V0 + '0F1B524E-E140-4698-AC11-92CF114DE20F-1.mp4'

INTRO = [('686A1110.mp4', 0.0, 6.40),                      # "If you are looking for a Christmas plan that you and your kids will love, I have found it."
         ('686A1112.mp4', 0.3, 2.20), ('686A1114.mp4', 0.4, 1.90), ('686A1122.mp4', 0.6, 2.30)]   # entering Santa Land
VOICE_AT = sum(d for _, _, d in INTRO) - 1.30               # reel time of voice time 0 (first word vt 1.55)
GAPS = [(36.20, 1.70), (39.25, 1.20), (44.60, 1.00), (49.30, 0.80)]   # (voice time, seconds of pause inserted)

def R(vt):
    return VOICE_AT + vt + sum(g for t, g in GAPS if vt > t + 1e-6)

# segments: (vt start, vt end, [(clip, in-point)]): clips share the time equally unless given a fixed length
SEG = [
    (1.30, 2.40, [('686A1245.mp4', 0.5)]),
    (2.40, 4.60, [(AIRIA, 0.0)]),                                                         # "...right here at Aria Mall"
    (4.60, 8.10, [('686A1042.mp4', 0.2), ('686A1066.mp4', 0.3), ('686A1068.mp4', 3.6)]),  # London bus
    (8.10, 12.10, [(BUS_IN, 0.3), ('686A1072.mp4', 0.0), ('686A1071.mp4', 0.0)]),          # on our way
    (12.10, 21.00, [('686A1035.mp4', 0.2), ('686A1036.mp4', 0.2), ('686A1030.mp4', 0.3), ('686A1031.mp4', None),
                    ('686A1033.mp4', -0.4), ('686A1032.mp4', 0.2), ('686A1034.mp4', 0.0), ('686A1038.mp4', 0.3),
                    ('686A1080.mp4', 1.5), ('686A1085.mp4', 0.8)]),                       # toy factory
    (21.00, 28.20, [('686A1081.mp4', 0.2), (DON_BOX, 2.4), ('686A1017.mp4', 0.2), ('686A1018.mp4', 0.3),
                    ('686A1016.mp4', 0.2), ('686A1019.mp4', 0.8), ('686A1021.mov', 0.3), ('686A1021.mp4', 0.2),
                    (DON_OPEN, 0.5), ('686A1023.mp4', 0.0), ('686A1022.mp4', 0.6)]),     # donut factory
    (28.20, 29.40, [('686A1092.mp4', 0.6)]),                                              # running to the phone booth
    (29.40, 36.1999, [('still:booth.png', 0, 0.35), ('686A1094.mp4', 0.3), ('IMG_4174.MOV', 0.4)]),   # calling Santa
    # gap after 36.2: the boy's own "Merry Christmas. Bye!" (live sound)
    (36.2001, 39.25, [('686A1039.mp4', 0.3), ('686A1024.mp4', 0.3), ('686A1025.mp4', 1.0), ('686A1026.mp4', 0.3),
                    ('686A1043.mp4', 0.3), ('686A1048.mp4', 0.3), ('686A1049.mp4', 0.3), ('686A1052.mp4', 0.3),
                    ('686A1053.mp4', 0.3), ('686A1054.mp4', 0.6)]),                       # "so much happening here"
    (39.25, 41.40, [('686A1108.mp4', 0.3), ('686A1115.mp4', 0.4)]),                       # meet Santa
    (41.40, 44.60, [('686A1097.mp4', 0.0), ('686A1099.mp4', 0.8), ('686A1101.mp4', 0.5), ('686A1102.mp4', 0.6),
                    ('686A1105.mp4', 0.3), ('686A1087.mp4', 1.0), ('686A1088.mp4', 0.6), ('686A1090.mp4', 1.2)]),  # activities
    (44.60, 49.30, [('686A1076.mp4', 0.4), ('686A1077.mp4', 0.3), ('686A1078.mp4', 0.5), ('686A1057.mp4', 0.2),
                    ('686A1058.mp4', 0.2), ('686A1062.mp4', 0.2), ('686A1064.mp4', 0.3), ('686A1109.mp4', 0.3)]),  # fun
    (49.30, 56.00, [('686A1095.mp4', 0.0), ('686A1068.mp4', 5.0), ('686A1096.mp4', None)]),   # "these little experiences"
    (56.00, 63.40, [('686A1112.mp4', 2.2), ('686A1122.mp4', 2.9), ('686A1114.mp4', 2.0), ('686A1245.mp4', 2.0)]),  # planning an outing
    (63.40, 66.60, [('686A1123.mp4', 0.0)]),                                              # end card
]
END_TAIL = 3.0

EDL = []
t = 0.0
for c, tin, d in INTRO: EDL.append((t, c, tin, 1)); t += d
BOY = POLA = None
for v0, v1, clips in SEG:
    a, b = R(v0 + 1e-4), R(v1 + 1e-4)
    fixed = sum(cl[2] for cl in clips if len(cl) > 2); free = [cl for cl in clips if len(cl) == 2]
    dd = (b - a - fixed) / max(1, len(free)); s = a
    for k, cl in enumerate(clips):
        c, tin = cl[:2]; d = cl[2] if len(cl) > 2 else dd
        if c == '686A1031.mp4': tin = 1.2 - d; BOY = (s + d, s + d + .6)             # freeze frame at 1.2 s = boy_cut
        if c == '686A1096.mp4': tin = 0.0; POLA = (s + 1.2, b)                         # freeze at 1.2 s = bench_cut
        EDL.append((round(s, 3), c, tin, .5 if c == '686A1123.mp4' else 1)); s += d
EDL.sort(key=lambda e: e[0])
END = R(66.6) + END_TAIL

def start_of(clip, after=0):
    return next(e[0] for e in EDL if e[1] == clip and e[0] >= after)

MOVES = []
for clip, cut, kind in [('686A1035.mp4', 'toy_cut.png', 'rise'), ('686A1081.mp4', 'donut_cut.png', 'fly'),
                        ('still:booth.png', 'booth_birefnet-general.png', 'grow'), ('686A1108.mp4', 'santa_cut.png', 'drop')]:
    s = start_of(clip); MOVES.append((s - .4, s, cut, kind))
ENTER = sum(d for _, _, d in INTRO[:1])
FLASH = [(ENTER, .6), (R(2.4), .5), (R(4.6), .8), (R(8.1), .5), (R(56.0), .6)]
LEAK = [(R(6.2), .5), (start_of(DON_OPEN), .5), (R(41.4), .5), (R(44.6), .5), (R(60.0), .6)]
TITLES = [(R(4.75), R(6.15), 'First stop', 'LONDON', 380), (R(32.1), R(35.4), 'calling', 'SANTA', 360),
          (R(39.4), R(41.3), 'meet', 'SANTA', 330)]
END_CARD = R(63.6)
SNOW_HEAVY = [(0, ENTER + 6.4), (R(63.4), 999)]

# sound plan for mix.py: (source, src start, src end, reel start)
LIVE = [('686A1110.mp4', 0.0, 6.4, 0.0), ('IMG_4174.MOV', 3.2, 4.9, R(36.2))]
VOICE_PIECES = []
cuts = [0.0] + [g[0] for g in GAPS] + [67.0]
for a, b in zip(cuts, cuts[1:]): VOICE_PIECES.append((a, b, R(a + 1e-4) - 1e-4 if a else R(0)))
# the IMG_4174 shot during the gap plays from 3.2 s so the picture matches the live sound
EDL.append((round(R(36.2), 3), 'IMG_4174.MOV', 3.2, 1)); EDL.sort(key=lambda e: e[0])
_d = {}
for e in EDL: _d[e[0]] = e        # later entry at the same time wins
EDL = sorted(_d.values(), key=lambda e: e[0])

if __name__ == '__main__':
    for e in EDL: print(f'{e[0]:6.2f} {e[1][:30]:30s} in {e[2]}')
    print('BOY', BOY, 'POLA', POLA, 'END', round(END, 2), 'voice at', VOICE_AT)
    print('MOVES', MOVES); print('VOICE', VOICE_PIECES)
    used = {e[1] for e in EDL}; print(len(used), 'distinct sources')
