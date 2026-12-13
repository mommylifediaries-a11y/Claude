"""Original Christmas reel music, made in code (free instrument samples).
Usage: python xmas.py <song: jolly|jingle> <out.wav>
"""
import sys, os
LIB = os.path.expanduser('~/lemo-opuscar'); sys.path.insert(0, LIB)
import numpy as np, soundfile as sf
from core.audio import sampler as S
from core.audio.sfx import SR
S.seed(7)

N = {'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
def m(n):  # 'Bb4' -> midi
    p = N[n[0]]; k = 1
    while k < len(n) and n[k] in '#b': p += 1 if n[k]=='#' else -1; k += 1
    return p + 12*(int(n[k:])+1)
CH = {'':[0,4,7],'m':[0,3,7],'7':[0,4,7,10],'m7':[0,3,7,10],'6':[0,4,7,9]}
def chord(c):
    r = c[0] + (c[1] if len(c)>1 and c[1] in '#b' else ''); q = c[len(r):]
    return N[r[0]] + (1 if '#' in r else -1 if 'b' in r else 0), CH[q]

SONGS = {
 # original tune, bouncy swing like "A Holly Jolly Christmas"
 'jolly': dict(bpm=132, swing=.64, intro=['F','Dm','Gm7','C7'],
  sections=[('A', 'glock+mute'), ('A2', 'glock+mute'), ('B', 'flute+clar'), ('A2', 'brass')], tag=['Gm7','C7','F','F'],
  A=dict(ch=['F','Dm','Gm','C7','F','F7','Bb','C7'], mel=[
   [(0,'A4',1),(1,'C5',1),(2,'F5',2),(4,'E5',1),(5,'F5',1),(6,'G5',2)],
   [(0,'A5',3),(3,'F5',1),(4,'D5',4)],
   [(0,'Bb4',1),(1,'D5',1),(2,'G5',2),(4,'F5',1),(5,'G5',1),(6,'A5',2)],
   [(0,'Bb5',3),(3,'G5',1),(4,'E5',2),(6,'C5',2)],
   [(0,'A4',1),(1,'C5',1),(2,'F5',2),(4,'E5',1),(5,'F5',1),(6,'G5',2)],
   [(0,'A5',2),(2,'C6',2),(4,'A5',1),(5,'F5',1),(6,'Eb5',2)],
   [(0,'D5',1),(1,'F5',1),(2,'Bb5',2),(4,'A5',1),(5,'G5',1),(6,'F5',2)],
   [(0,'G5',4),(4,'E5',1),(5,'F5',1),(6,'G5',2)]]),
  A2=dict(ch=['F','Dm','Gm','C7','Am','D7','Gm7 C7','F'], mel=[
   [(0,'A4',1),(1,'C5',1),(2,'F5',2),(4,'E5',1),(5,'F5',1),(6,'G5',2)],
   [(0,'A5',3),(3,'F5',1),(4,'D5',4)],
   [(0,'Bb4',1),(1,'D5',1),(2,'G5',2),(4,'F5',1),(5,'G5',1),(6,'A5',2)],
   [(0,'Bb5',3),(3,'G5',1),(4,'E5',2),(6,'C5',2)],
   [(0,'C6',2),(2,'A5',2),(4,'E5',4)],
   [(0,'F#5',2),(2,'A5',2),(4,'C6',3),(7,'A5',1)],
   [(0,'Bb5',2),(2,'G5',2),(4,'E5',2),(6,'G5',2)],
   [(0,'F5',6)]]),
  B=dict(ch=['Bb','Bb','F','F','G7','G7','C','C7'], mel=[
   [(0,'F5',1),(1,'F5',1),(2,'F5',2),(4,'D5',2),(6,'F5',2)],
   [(0,'G5',2),(2,'F5',2),(4,'D5',4)],
   [(0,'C5',1),(1,'C5',1),(2,'C5',2),(4,'A4',2),(6,'C5',2)],
   [(0,'D5',2),(2,'C5',2),(4,'A4',4)],
   [(0,'B4',1),(1,'D5',1),(2,'G5',2),(4,'F5',2),(6,'D5',2)],
   [(0,'B4',2),(2,'D5',2),(4,'F5',2),(6,'G5',2)],
   [(0,'E5',2),(2,'G5',2),(4,'C6',4)],
   [(0,'Bb5',2),(2,'A5',2),(4,'G5',4)]])),
 # "Jingle Bells" (James Lord Pierpont, 1857, public domain), new arrangement
 'jingle': dict(bpm=144, swing=.58, intro=['F','F','C7','C7'],
  sections=[('J', 'glock+mute'), ('J', 'brass')], tag=['Bb','C7','F','F'],
  J=dict(ch=['F','F','F','F','Bb','F','G7','C7','F','F','F','F','Bb','F','C7','F'], mel=[
   [(0,'A4',2),(2,'A4',2),(4,'A4',4)], [(0,'A4',2),(2,'A4',2),(4,'A4',4)],
   [(0,'A4',2),(2,'C5',2),(4,'F4',3),(7,'G4',1)], [(0,'A4',8)],
   [(0,'Bb4',2),(2,'Bb4',2),(4,'Bb4',3),(7,'Bb4',1)], [(0,'Bb4',2),(2,'A4',2),(4,'A4',2),(6,'A4',1),(7,'A4',1)],
   [(0,'A4',2),(2,'G4',2),(4,'G4',2),(6,'A4',2)], [(0,'G4',4),(4,'C5',4)],
   [(0,'A4',2),(2,'A4',2),(4,'A4',4)], [(0,'A4',2),(2,'A4',2),(4,'A4',4)],
   [(0,'A4',2),(2,'C5',2),(4,'F4',3),(7,'G4',1)], [(0,'A4',8)],
   [(0,'Bb4',2),(2,'Bb4',2),(4,'Bb4',3),(7,'Bb4',1)], [(0,'Bb4',2),(2,'A4',2),(4,'A4',2),(6,'A4',1),(7,'A4',1)],
   [(0,'C5',2),(2,'C5',2),(4,'Bb4',2),(6,'G4',2)], [(0,'F4',8)]], oct=12)),
}

def build(name):
    s = SONGS[name]; beat = 60/s['bpm']; bar = 4*beat; sw = s['swing']
    def t8(b, e):  # bar index, eighth index (fractional ok) -> seconds
        q, r = divmod(e, 2); return b*bar + (q + (sw*2*r if r < 1 else sw + (r-1)*(1-sw)*2)*0 + (sw if r else 0))*beat
    ev = []; E = ev.append
    bars = []  # (chordname, melody or None, voicing)
    for c in s['intro']: bars.append((c, None, 'intro'))
    for sec, v in s['sections']:
        d = s[sec]
        for c, ml in zip(d['ch'], d['mel']): bars.append((c, [(a, m(n)+d.get('oct', 0), l) for a, n, l in ml], v))
    for c in s['tag']: bars.append((c, None, 'tag'))
    nb = len(bars)
    for b, (cn, mel, v) in enumerate(bars):
        halves = cn.split(); per = [halves[0]]*2 + [halves[-1]]*2   # chord per beat
        last = b == nb-1
        # --- rhythm section
        for q in range(4):
            root, iv = chord(per[q]); R = 36 + (root % 12)
            if R > 43: R -= 12
            if last and q: break
            # walking bass: root, 5th, octave/3rd, approach
            bn = [R, R+7, R+12 if q==2 else R+iv[1], R+7][q] if not last else R
            if q == 3 and b+1 < nb:
                nr, _ = chord(bars[b+1][0].split()[0]); bn = 36 + (nr % 12); bn = (bn if bn <= 43 else bn-12) + (1 if (bn - R) % 12 > 6 else -1)
            E((t8(b, 2*q), 'contrabass_pizz', bn, beat*.9 if not last else bar, .75, -.1))
            # piano: low root on 1&3, chord stabs on 2&4 (+ the "and" of 4)
            if q in (1, 3) or last:
                for p in iv: E((t8(b, 2*q), 'piano', 60 + ((root+p-5) % 12) + 5 - 12*(((root+p-5)%12)+5 > 11) , beat*.5 if not last else bar, .5, .15))
            # drums (soft, brushy)
            if v != 'intro' or b >= 2:
                if q in (1, 3): E((t8(b, 2*q), 'snare', 'off', None, .32 if v!='brass' else .42, .1))
                if q in (0, 2): E((t8(b, 2*q), 'bass_drum', None, None, .45, 0))
        # sleigh bells on every swung eighth, accented on 2 & 4
        for e in range(8 if not last else 1):
            E((t8(b, e), 'sleighbells', 0, None, (.55 if e in (2, 6) else .3), .35))
        if v == 'brass' and b % 2 == 0: E((t8(b, 0), 'hihat', 'open', None, .25, -.3))
        # --- melody
        if mel:
            for a, p, l in mel:
                t = t8(b, a); d = max(l*beat/2*.95, .12)
                if 'glock' in v: E((t, 'glockenspiel', p+12 if p+12 <= 100 else p, d, .55, -.25))
                if 'mute' in v: E((t, 'trumpet_mute', p if p <= 81 else p-12, d, .6, .2))
                if 'flute' in v: E((t, 'flute', p if p >= 60 else p+12, d, .6, -.15)); E((t, 'clarinet_stac', p-12, d, .45, .25))
                if v == 'brass':
                    E((t, 'trumpet_stac' if l < 2 else 'trumpet_mute', p if p <= 81 else p-12, d, .75, .15))
                    E((t, 'trombone_stac', p-12-4 if p-16 >= 46 else p-12, d, .55, -.2))
                    E((t, 'glockenspiel', p+12 if p+12 <= 100 else p, d, .4, -.35))
        if v in ('intro', 'tag') and not last:   # glock twinkles to fill
            root, iv = chord(cn.split()[0])
            for k, e in enumerate((0, 3, 4, 7)):
                E((t8(b, e), 'glockenspiel', 79 + (root + iv[k % len(iv)] - 7) % 12, beat*.4, .4, -.3))
    # final hit
    E((t8(nb-1, 0), 'crash', None, None, .35, 0)); E((t8(nb-1, 0), 'glockenspiel', 89, 3, .6, 0))
    dur = nb*bar + 2.5
    mix = S.render(ev, dur=dur)
    mix = S.room(mix, size=.35, mix=.14)
    mix *= .89 / max(1e-6, np.abs(mix).max())
    return mix, dict(bpm=s['bpm'], bars=nb, bar_s=bar, length=dur)

if __name__ == '__main__':
    mix, info = build(sys.argv[1]); sf.write(sys.argv[2], mix, SR); print(info)
