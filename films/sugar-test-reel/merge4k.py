"""Put the exactly-matched 4K frames (sec4k_fix.py) into the full 4K render: python merge4k.py BIG.mp4 OUT.mp4 K0:file K0:file ..."""
import sys, subprocess
big, out = sys.argv[1], sys.argv[2]; W4, H4 = 2160, 3840; n = W4 * H4 * 3
subs = []
for a in sys.argv[3:]:
    k0, p = a.split(':', 1); pr = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', p, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
    m = int(subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v', '-show_entries', 'stream=nb_read_frames', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout)
    subs.append((int(k0), int(k0) + m, pr))
rd = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', big, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
wr = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W4}x{H4}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-crf', '10', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
k = 0
while True:
    b = rd.stdout.read(n)
    if len(b) < n: break
    for k0, k1, pr in subs:
        if k0 <= k < k1: b = pr.stdout.read(n); break
    wr.stdin.write(b); k += 1
wr.stdin.close(); wr.wait(); print('frames', k)
