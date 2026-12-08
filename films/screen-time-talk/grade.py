# A light cinematic grade for the user's edit (the user: richer contrast, warm skin, deeper shadows; not flat, not creator-like).
# Built as a 3D LUT (grade.cube, 33 points) that ffmpeg applies with lut3d while decoding. Display-referred, gentle on purpose:
#   - contrast: a soft S-curve, blacks pulled down (deeper shadows), highlights rolled off so white walls and phone screens don't clip
#   - warmth: midtones a touch warmer; whites stay neutral (phone screens must stay white)
#   - colour: shadows a hint of teal, highlights a hint of warm; skin-tone hues get a little more richness, the rest a little
import numpy as np
def curve(x):                                   # S-curve through (0,0) (1,1): shadows down, mids slightly up, highlight roll-off
    pts = np.array([[0, 0], [.06, .035], [.18, .145], [.35, .335], [.5, .51], [.68, .70], [.85, .865], [.95, .945], [1, .985]])
    return np.interp(x, pts[:, 0], pts[:, 1])
WARM, CLEAN = 0.4, 1.0   # v2 (the user: v1 too yellow, then picked B): 40 % of the warmth; cream/white a touch less yellow
def grade(rgb, warm=None, clean=None):
    warm = WARM if warm is None else warm; clean = CLEAN if clean is None else clean
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    L = .2126 * r + .7152 * g + .0722 * b
    out = curve(rgb)
    Lc = curve(L)
    mid = np.clip(4 * Lc * (1 - Lc), 0, 1)[..., None]                       # 1 in the mids, 0 at black and white
    sh = np.clip(1 - Lc / .35, 0, 1)[..., None] ** 1.5; hi = np.clip((Lc - .6) / .4, 0, 1)[..., None] * (1 - np.clip((Lc - .93) / .07, 0, 1))[..., None]
    out = out + warm * mid * np.array([.018, .004, -.016])                   # warm mids (v1: 1.0)
    out = out + sh * np.array([-.012, .004, .014]) + warm * hi * np.array([.010, .003, -.008])   # teal shadows, warm highlights (v1)
    # saturation: skin hues (red-orange) +10 %, everything else +4 %
    mx, mn = rgb.max(-1), rgb.min(-1); h = np.zeros_like(mx)
    d = np.where(mx - mn < 1e-6, 1, mx - mn)
    h = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
    skin = np.clip(1 - np.abs(((h - 25 + 180) % 360) - 180) / 30, 0, 1) * np.clip((mx - mn) / .08, 0, 1)
    low = np.clip((mx - mn) / .12, 0, 1)                                    # pale colours (cream walls, screens) get no extra saturation
    k = (1 + (.04 + .06 * skin) * low)[..., None]
    Lo = (.2126 * out[..., 0] + .7152 * out[..., 1] + .0722 * out[..., 2])[..., None]
    out = Lo + (out - Lo) * k
    # clean: bright, pale, yellowish areas (the cream wall, white screens) pulled a little toward neutral, skin untouched
    yel = np.clip(((out[..., 0] + out[..., 1]) / 2 - out[..., 2]) / .1, 0, 1) * np.clip((Lo[..., 0] - .7) / .2, 0, 1) * (1 - skin) * (1 - low * .5)
    out = out + clean * yel[..., None] * np.array([-.008, -.004, .016])
    return np.clip(out, 0, 1)
if __name__ == '__main__':
    n = 33; v = np.linspace(0, 1, n)
    b, g, r = np.meshgrid(v, v, v, indexing='ij')                            # .cube order: red changes fastest
    import sys; name = sys.argv[1] if len(sys.argv) > 1 else 'grade.cube'; w = float(sys.argv[2]) if len(sys.argv) > 2 else None
    lut = grade(np.stack([r, g, b], -1), warm=w).reshape(-1, 3)
    with open(name, 'w') as f:
        f.write('TITLE "screen-time-talk light cinematic"\nLUT_3D_SIZE 33\n')
        for p in lut: f.write(f'{p[0]:.6f} {p[1]:.6f} {p[2]:.6f}\n')
    print(name, 'written')
