"""Her ask (23 Dec): the reel's voice alone as an MP3 - no sound effects, no music - cut exactly like the reel
(same parts, the 29.78-30.88 cut, tighten.py's pause cuts and cross-fades), so her cleaned voice drops back in sample-exact.
Run: python voice_only.py sugarfit-voice-only.mp3"""
import sys, subprocess, numpy as np
import tighten
SR, FPS = tighten.SR, tighten.FPS
PARTS = [(0, 16.26), (16.26, 29.78), (30.88, 47.40), (47.40, 64.72), (64.72, 80.10), (80.10, 98.12)]
def src_audio(a, n):
    x = np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(a), '-i', '/tmp/claude-0/s/877951032138/scratchpad/dl/drive/drivefile',
                                      '-t', str(n / FPS + .5), '-vn', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).reshape(-1, 2)
    m = int(round(n / FPS * SR)); return x[:m] if len(x) >= m else np.vstack([x, np.zeros((m - len(x), 2), np.float32)])
A = np.vstack([src_audio(a, int(round((b - a) * FPS))) for a, b in PARTS])
cuts = [(int(round(a * FPS)), int(round(b * FPS))) for a, b in tighten.CUT]; K = tighten.K
keep = []; pos = 0; L = int(K / FPS * SR)
for a, b in cuts:                                     # the same pauses out, the same equal-power cross-fades as tighten.py
    sa, sb = int(a / FPS * SR), int(b / FPS * SR)
    if a == 0: pos = sb; continue
    keep.append(A[pos:sa - L]); x = np.linspace(0, 1, L, dtype=np.float32)[:, None]
    keep.append(A[sa - L:sa] * np.cos(x * np.pi / 2) + A[sb - L:sb] * np.sin(x * np.pi / 2)); pos = sb
keep.append(A[pos:]); A = np.vstack(keep)
raw = 'out/voice.f32'; A.astype(np.float32).tofile(raw)
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', raw, '-c:a', 'libmp3lame', '-b:a', '320k', sys.argv[1]], check=True)
print('wrote', sys.argv[1], round(len(A) / SR, 3), 's')
