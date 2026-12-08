# Learns the colours of her outfit and of Gagan's hoodie (for hoodie.py: only his hoodie changes, never her outfit), from
# shots where each is alone, on frames with the film's grade (grade.cube) as they come out of the render's decoder.
# Writes tools/outfit-colours.npz: 3D HSV histograms 'her' and 'his'.
import subprocess, numpy as np, cv2, hoodie as Hd
def fr(t):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', 'raw/user-edit-IMG_4096.mp4', '-frames:v', '1', '-vf',
                          'scale=1080:1920:flags=lanczos,lut3d=grade.cube:interp=tetrahedral', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                         capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(1920, 1080, 3).copy()
def hist(ts):
    h = np.zeros((36, 32, 16), np.float64)
    for t in ts:
        im = fr(t); c = cv2.resize(Hd._segment(im), (1080, 1920)) > .6
        hsv = cv2.cvtColor(im, cv2.COLOR_RGB2HSV)
        c &= ~((hsv[..., 2] < 105) & (hsv[..., 1] > 45) & (hsv[..., 0] >= 95) & (hsv[..., 0] <= 130))   # not denim
        h += cv2.calcHist([hsv], [0, 1, 2], c.astype(np.uint8), [36, 32, 16], [0, 180, 0, 256, 0, 256])
    return h / h.sum()
her = hist([45.6, 48.0, 50.0, 66.0, 79.0, 81.0, 40.0])      # her singles
his = hist([73.5, 74.5, 75.0, 76.8, 77.3])                  # his singles
np.savez('tools/outfit-colours.npz', her=her.astype(np.float32), his=his.astype(np.float32))
print('overlap', round(float(np.minimum(her, his).sum()), 3))
