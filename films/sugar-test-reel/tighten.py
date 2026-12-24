"""Her note (22 Dec): 'too many empty voice spaces, and the transitions jerk - make it smooth'.
Joins the rendered parts, cuts the long pauses (each join is a soft 4-frame cross-dissolve with an audio cross-fade,
so the jump does not show) and turns the two hard cuts out of the phone b-roll into a soft push-through.
Run: python tighten.py out.mp4 part1.mp4 part2.mp4 ..."""
import subprocess, sys, numpy as np, cv2
W, H, FPS, SR = 1080, 1920, 30, 44100
# pauses to cut, in film time (measured on the voice; about .15-.25 s of breath is left on each side)
# her notes: pauses, 'in 4 months', Gagan's 'Haan haan ... yaad hai' (16.20), the award line (37.27); 24 Dec: every empty voice gap over 0.3 s closed to ~0.12 s
CUT = [(0.000, 0.450),
       (1.500, 1.933),
       (3.733, 4.033),
       (5.000, 5.900),
       (7.600, 8.000),
       (8.900, 9.667),
       (10.900, 11.200),
       (12.100, 12.833),
       (16.200, 19.580),
       (22.100, 23.300),
       (25.267, 25.833),
       (26.380, 26.660),
       (27.380, 27.560),
       (30.000, 30.240),
       (37.270, 46.430),
       (51.067, 51.267),
       (60.567, 60.833),
       (66.767, 67.067),
       (68.833, 69.100)]
PUSH = [1.26, 3.50, 4.75, 7.35]   # cuts into and out of the phone b-roll: a short push-through (her note: no light effect there)
K = 4                    # frames of cross-dissolve at each pause cut

def frames_of(path):
    p = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', path, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
    while True:
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)

def audio_of(path, n):
    a = np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', path, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'],
                                     capture_output=True).stdout, np.float32).reshape(-1, 2)
    m = int(round(n / FPS * SR))
    return a[:m] if len(a) >= m else np.vstack([a, np.zeros((m - len(a), 2), np.float32)])

def push(img, i):
    for c in PUSH:
        ci = int(round(c * FPS)); d = i - ci
        if -4 <= d < 5:
            u = (d + 4) / 4 if d < 0 else 1 - d / 5          # 0 -> 1 into the cut, 1 -> 0 after it
            z = 1 + .07 * (u * u * (3 - 2 * u))
            M = np.float32([[z, 0, W / 2 * (1 - z)], [0, z, H * .42 * (1 - z)]])
            return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT), True
    return img, False

def main(dst, parts):
    vid = 'out/tighten-video.mp4'
    wr = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-pix_fmt', 'yuv420p', vid], stdin=subprocess.PIPE)
    cuts = [(int(round(a * FPS)), int(round(b * FPS))) for a, b in CUT]
    held = {}                        # frames kept back for the dissolve at each cut
    i = 0; prev = None; auds = []
    for path in parts:
        n0 = i
        for fr in frames_of(path):
            fr, pushed = push(fr, i)
            # (her note 23 Dec, client: 'glitches' - no blending of the previous frame through the push: it left ghost images)
            prev = fr
            out = fr
            for a, b in cuts:
                if a == 0 and i < b: out = None; break
                if a - K <= i < a: held[(a, i - (a - K))] = fr; out = None; break        # hold the last K frames before the pause
                if b - K <= i < b:                                                       # blend them into the K frames before the restart
                    m = i - (b - K); h_ = held.pop((a, m))
                    out = h_ if m < K // 2 else fr; break        # her note 23 Dec ('glitches'): a clean cut, no see-through double image
                if a <= i < b - K: out = None; break
            if out is not None: wr.stdin.write(np.ascontiguousarray(out).tobytes())
            i += 1
        auds.append(audio_of(path, i - n0))
        print(path, i, flush=True)
    wr.stdin.close(); wr.wait()
    # the sound: the same pauses out, each join an equal-power cross-fade over the same K frames
    A = np.vstack(auds); keep = []; pos = 0; L = int(K / FPS * SR)
    for a, b in cuts:
        sa, sb = int(a / FPS * SR), int(b / FPS * SR)
        if a == 0: pos = sb; continue
        keep.append(A[pos:sa - L])
        x = np.linspace(0, 1, L, dtype=np.float32)[:, None]
        keep.append(A[sa - L:sa] * np.cos(x * np.pi / 2) + A[sb - L:sb] * np.sin(x * np.pi / 2))
        pos = sb
    keep.append(A[pos:]); A = np.vstack(keep)
    wav = 'out/tighten-audio.f32'; A.astype(np.float32).tofile(wav)
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', vid, '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', wav,
                    '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', dst], check=True)
    print('wrote', dst)

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2:])
