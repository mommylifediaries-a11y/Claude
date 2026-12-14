"""Rough cut v2 of the Gritzo chocolate hazelnut spread reel: silent gaps cut, B-roll placed word by word.
Raw video: the user's Google Drive file 1LA-nTiCznuhZBf-r8Zd5Seh-twLkpJBB (2158x3840, 133 s), not in the repo (415 MB).
All times are seconds of the raw video. Usage: python3 edit.py RAW.mp4 OUT.mp4 [height]"""
import sys, subprocess

# Voice kept (everything else is silence and is cut). The picture is the same moment unless a B-roll covers it.
PIECES = [(0.00, 8.22), (10.78, 23.05), (25.50, 28.75), (30.58, 42.55), (43.30, 47.50), (49.28, 64.85), (65.05, 102.55)]

# B-roll: (from, to) in voice time -> B-roll clips [(start, end), ...], stretched a little if they are short.
BROLL = [
 (5.30, 6.55,   [(8.23, 9.48)],     "kaafi brands check kiye -> phone browsing gritzo.com"),
 (6.55, 8.22,   [(121.20, 122.87)], "ingredient list compare kari -> back label, ingredients list"),
 (19.25, 21.56, [(23.25, 25.50)],   "isme hai real chocolate, hazelnut, badaam -> bowls: chocolate, gud, hazelnuts, almonds"),
 (21.56, 23.05, [(118.43, 119.92)], "aur mithaas ke liye gud -> finger on 'Sweetened with Jaggery'"),
 (30.58, 32.85, [(120.00, 121.00), (28.83, 29.77)], "plus isme na hi koi palm oil hai -> finger on 'NO PALM OIL'"),
 (32.85, 34.20, [(29.77, 30.73)],   "na hi preservatives -> back of jar, 'No Bad Stuff / No Preservatives'"),
 (35.37, 36.57, [(102.90, 104.10)], "taste ka hai -> she scoops the spread from the jar"),
 (54.70, 56.70, [(130.00, 132.00)], "it's so creamy, chocolatey -> spoon drip into the jar"),
 (56.70, 58.67, [(125.90, 127.87)], "definitely mom approved too -> she tastes, eyes closed"),
 (62.30, 64.85, [(107.98, 110.37)], "Gritzo Hazelnut Spread is definitely worth trying -> jar with the plant"),
 (65.05, 66.85, [(115.95, 117.75)], "bread, roti, pancake -> Udveer eating bread with the spread"),
 (66.85, 68.42, [(110.50, 112.07)], "milk, this chocolate spread -> spread dripping into the milk"),
 (68.42, 70.64, [(105.77, 107.97)], "gives a perfect chocolatey taste -> stirring it into the milk"),
 (72.00, 75.53, [(112.70, 115.93)], "bachhe bina nakhre khushi se kha pi lete hain -> Udveer licking his fingers"),
 (91.62, 92.98, [(9.48, 10.80)],    "made with Californian almonds -> phone page 'Real Nuts: Californian Almonds'"),
]

def timeline():
    """Video segments [(src_start, src_dur, out_dur)] and audio pieces."""
    segs = []
    for a0, a1 in PIECES:
        t = a0
        for f, e, clips, _ in sorted(b for b in BROLL if a0 <= b[0] < a1):
            assert e <= a1 + 1e-6, (f, e)
            if f > t: segs.append((t, f - t, f - t))
            src = sum(c1 - c0 for c0, c1 in clips)
            for c0, c1 in clips: segs.append((c0, c1 - c0, (c1 - c0) * (e - f) / src))
            t = e
        if a1 > t: segs.append((t, a1 - t, a1 - t))
    return segs

if __name__ == '__main__':
    raw, out = sys.argv[1], sys.argv[2]
    H = int(sys.argv[3]) if len(sys.argv) > 3 else 960
    W = H * 9 // 16 // 2 * 2
    f, vl, al = [], [], []
    for n, (s, d, od) in enumerate(timeline()):
        f.append(f"[0:v]trim={s:.3f}:{s+d:.3f},setpts=(PTS-STARTPTS)*{od/d:.4f},scale={W}:{H},setsar=1,fps=30[v{n}]")
        vl.append(f"[v{n}]")
    for i, (a0, a1) in enumerate(PIECES):
        f.append(f"[0:a]atrim={a0:.3f}:{a1:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.015,afade=t=out:st={a1-a0-0.015:.3f}:d=0.015[a{i}]")
        al.append(f"[a{i}]")
    f.append("".join(vl) + f"concat=n={len(vl)}:v=1:a=0[v]")
    f.append("".join(al) + f"concat=n={len(al)}:v=0:a=1[a]")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-filter_complex', ';'.join(f), '-map', '[v]', '-map', '[a]',
                    '-c:v', 'libx264', '-preset', 'medium', '-crf', '23', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k',
                    '-movflags', '+faststart', out], check=True)
