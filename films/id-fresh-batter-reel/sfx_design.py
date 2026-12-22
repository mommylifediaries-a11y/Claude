"""v46 sound design (her notes: 'one kind of SFX everywhere, no sense, not on the beat'; 'not a different sound for
every moment, too distracting; similar scenes the same sound, the rest 3-4 variations'). A small palette:
  whooshes (her own pack: zoom-in, reverse-whoosh, whoosh-fast, swipe, whoosh-deep) on the cuts, the loudest
  moment of each landing exactly on the cut; one soft pop for every caption; one sparkle for the brand; soft
  punches on her three words 'fresh, healthy, tasty'; and only the real sounds the picture makes (pack, tawa,
  spatula, steel lid, the stand set down). No sound on the batter (it makes none).
usage: python3 sfx_design.py out.wav seconds"""
import sys, os, subprocess, numpy as np, wave

HERE = os.path.dirname(os.path.abspath(__file__))
SR = 48000


def load(name):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(HERE, 'sfx', name + '.wav'), '-ac', '1', '-ar',
                          str(SR), '-f', 's16le', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.int16).astype(float) / 32768


def env(x):
    n = len(x) // 2400 * 2400
    return np.sqrt((x[:n].reshape(-1, 2400) ** 2).mean(1)) if n else np.array([1e-4])


# (time on the reel, sound, level dB, how: 'peak' = its loudest 50 ms lands on the time, 'start' = begins there)
# cuts: her talking angles 2.10 5.10 6.93 10.67 16.40; Udvir 18.83; pack 22.13; idli making 27.03; split 36.30;
# tawa 39.43; lid 41.63; packing 44.30 46.30 48.90; tiffin close-up 50.13; sofa 57.40; the pack 65.33
CUES = [
    # her talking angles: each move keeps its own sound (they are all different moves)
    (2.10, 'zoom-in', -27, 'peak'), (5.10, 'reverse-whoosh', -25, 'peak'), (6.93, 'zoom-in', -28, 'peak', 2),
    (10.67, 'whoosh-fast', -25, 'peak'), (16.40, 'rm-swipe', -27, 'peak'),
    # v47 (her note: repetitive): 'Fresh, Healthy, Tasty' appear with the camera stepping in: one soft punch, a step
    # higher on each word, so the three read as one rising phrase and not the same hit three times
    (14.15, 'punch', -28, 'peak', 0), (14.48, 'punch', -28, 'peak', 3), (15.48, 'punch', -27, 'peak', 7),
    # light leaks (Udvir, packing, the end pack): the same kind of moment, the same sound
    (18.83, 'leak-whoosh', -26, 'peak'), (44.30, 'leak-whoosh', -27, 'peak', -2), (65.33, 'leak-whoosh', -25, 'peak'),
    # cooking cuts: a soft short whoosh, varied in pitch; the split and the tiffin close-up get a quicker one
    (22.13, 'hf-whoosh-short', -29, 'peak'), (27.03, 'hf-whoosh-short', -30, 'peak', 2),
    (36.30, 'whoosh-fast', -27, 'peak'), (39.43, 'hf-whoosh-short', -29, 'peak', -2),
    # packing cuts: a light swipe, alternating with the short whoosh
    (46.30, 'rm-swipe', -30, 'peak'), (48.90, 'hf-whoosh-short', -30, 'peak', 3), (50.13, 'rm-swipe', -30, 'peak', -2),
    (57.40, 'hf-whoosh', -30, 'peak'), (63.30, 'rm-swipe', -32, 'peak', 2),
    # captions: three families, never the same pop twice in a row
    (18.87, 'hf-pop', -30, 'peak'), (20.33, 'hf-pop', -31, 'peak', 3),             # Udvir
    (33.17, 'rm-pop', -29, 'peak'), (34.43, 'rm-bubble', -30, 'peak'), (39.57, 'rm-pop', -29, 'peak', 2),  # the dishes
    (49.00, 'hf-click-soft', -29, 'peak'), (51.15, 'rm-bubble', -31, 'peak', -2), (54.13, 'hf-click-soft', -29, 'peak', 2),  # the promises
    # the brand: the same sparkle both times (it is the same moment)
    (22.38, 'rm-sparkle', -28, 'start'), (65.63, 'rm-sparkle', -27, 'start'),
    # the real sounds of what is on screen
    (24.03, 'pack-crinkle', -29, 'start'), (39.43, 'tawa-sizzle', -34, 'start'), (40.80, 'spatula-flip', -29, 'start'),
    (41.70, 'steel-lid', -26, 'start'), (43.60, 'steel-clink', -30, 'start'),
]
LEN = {'tawa-sizzle': 2.2, 'pack-crinkle': 1.9}

out, total = sys.argv[1], float(sys.argv[2])
track = np.zeros(int(total * SR) + SR)
for t, name, db, how, *st_ in CUES:
    x = load(name)
    if st_ and st_[0]:      # a pitch step (semitones), so a repeated sound is never exactly the same
        r = 2 ** (st_[0] / 12); x = np.interp(np.arange(0, len(x) - 1, r), np.arange(len(x)), x)
    if name in LEN: x = x[:int(LEN[name] * SR)]
    e = env(x)
    x = x * 10 ** (db / 20) / max(np.percentile(e, 90) if len(e) > 4 else e.max(), 1e-4)
    pk, cap = np.abs(x).max(), 10 ** ((db + 13) / 20)        # no sharp click louder than 13 dB over its level
    if pk > cap: x = x * cap / pk
    tt = np.arange(len(x)) / SR
    x = x * np.minimum(1, np.minimum(tt / 0.01, (tt[-1] - tt) / 0.12 + 1e-9))
    st = t - (int(e.argmax()) * 2400 + 1200) / SR if how == 'peak' else t
    i = max(0, int(st * SR)); x = x[max(0, -int(st * SR)):]
    track[i:i + len(x)] += x[:len(track) - i]
track = track[:int(total * SR)]
with wave.open(out, 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(track, -1, 1) * 32767).astype(np.int16).tobytes())
print('cues', len(CUES), 'peak dB', round(20 * np.log10(np.abs(track).max() + 1e-9), 1))
