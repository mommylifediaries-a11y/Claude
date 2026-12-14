"""Rough cut v1 of the Gritzo chocolate hazelnut spread reel.
Raw video: the user's Google Drive file 1LA-nTiCznuhZBf-r8Zd5Seh-twLkpJBB (2158x3840, 133 s), not in the repo (415 MB).
Each piece: (audio_start, audio_end, [(picture_start, picture_dur), ...]). Picture pieces are stretched to fit the audio
when they are a little short (slow-mo under 10 %). Times are in seconds of the raw video.
Usage: python3 edit.py RAW.mp4 OUT.mp4 [height]"""
import sys, subprocess
P = [
 (0.00, 5.25, [(0.00, 5.25)]),                                  # Udveer kaafi time se ... mom mode on
 (5.25, 8.22, [(5.30, 1.00), (8.30, 1.97)]),                    # brands check kiye -> phone with the Gritzo site
 (10.80, 19.22, [(10.80, 8.42)]),                               # finally mangwaya ... bringing something good
 (19.22, 23.10, [(28.85, 0.92), (29.79, 0.92), (23.25, 2.04)]), # isme hai real chocolate... -> jar, label, ingredient bowls
 (25.50, 28.78, [(25.50, 3.28)]),                               # ye saare ingredients ... kitchen mein
 (30.55, 33.98, [(118.50, 0.90), (121.20, 2.53)]),              # na palm oil na preservatives -> jar, back label
 (33.98, 42.60, [(123.73, 0.22), (34.22, 8.40)]),               # asli test taste ka hai; Udveer ... rate it out of 10
 (43.30, 46.20, [(43.30, 2.90)]),                               # son's reaction, shows 10
 (46.22, 47.50, [(46.22, 1.28)]),                               # mom tastes
 (49.25, 65.02, [(49.25, 15.77)]),                              # ab samajh aaya ... worth trying
 (65.02, 72.00, [(116.00, 1.88), (110.40, 2.25), (130.00, 2.85)]),  # bread roti pancake | milk | chocolatey -> son with bread, drip in milk, spoon drip
 (72.00, 75.53, [(112.70, 3.22)]),                              # bachhe bina nakhre khushi se -> son licking fingers
 (75.53, 102.45, [(75.53, 26.92)]),                             # almond spread ... aap bhi try karein
 (102.45, 104.45, [(108.00, 2.00)]),                            # end: jar with the plant
]
raw, out = sys.argv[1], sys.argv[2]
H = int(sys.argv[3]) if len(sys.argv) > 3 else 960
W = H * 9 // 16 // 2 * 2
f, vl, al, n = [], [], [], 0
for i, (a0, a1, pics) in enumerate(P):
    ad = a1 - a0
    pd = sum(d for _, d in pics)
    k = ad / pd
    for s, d in pics:
        f.append(f"[0:v]trim={s:.3f}:{s+d:.3f},setpts=(PTS-STARTPTS)*{k:.4f},scale={W}:{H},setsar=1,fps=30[v{n}]")
        vl.append(f"[v{n}]"); n += 1
    f.append(f"[0:a]atrim={a0:.3f}:{a1:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.015,afade=t=out:st={ad-0.015:.3f}:d=0.015[a{i}]")
    al.append(f"[a{i}]")
f.append("".join(vl) + f"concat=n={len(vl)}:v=1:a=0[v]")
f.append("".join(al) + f"concat=n={len(al)}:v=0:a=1[a]")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-filter_complex', ';'.join(f), '-map', '[v]', '-map', '[a]',
                '-c:v', 'libx264', '-preset', 'medium', '-crf', '23', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k',
                '-movflags', '+faststart', out], check=True)
