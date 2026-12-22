"""v36 (her note: 'rain' and blotches on the dark brown table): every time a picture went from video to raw pixels and
back, ffmpeg's default conversion rounded it about 2 levels darker and a little greener. The edit does that 5-6 times,
so dark browns were crushed into blotches. Importing this module makes every ffmpeg call in the process convert
explicitly and accurately with BT.709 (the phone's own colours), both ways, and label the files BT.709.
"""
import subprocess

DEC = 'scale=in_color_matrix=bt709:in_range=tv:flags=accurate_rnd+full_chroma_int'
ENC = 'scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int'
TAGS = ['-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv']
RGB = ('bgr24', 'rgb24', 'bgra', 'rgba')


def _fix(cmd):
    if not isinstance(cmd, list) or not cmd or cmd[0] != 'ffmpeg':
        return cmd
    c = list(cmd)
    ins = [i for i, a in enumerate(c) if a == '-i']
    if not ins:
        return c
    last = ins[-1] + 2                         # first output option
    out = c[last:]
    # decode to raw pixels: '... -f rawvideo -pix_fmt bgr24 -'
    if '-f' in out and out[out.index('-f') + 1] == 'rawvideo' and '-pix_fmt' in out \
            and out[out.index('-pix_fmt') + 1] in RGB and '-filter_complex' not in c:
        if '-vf' in out:
            j = last + out.index('-vf') + 1; c[j] = c[j] + ',' + DEC
        else:
            j = last + out.index('-f'); c[j:j] = ['-vf', DEC]
        return c
    # encode from raw pixels: '-f rawvideo -pix_fmt bgr24 ... -i - ... -c:v libx264 ... out.mp4'
    raw_in = any(c[i + 1] == '-' and 'rawvideo' in c[max(0, i - 8):i] for i in ins) and \
        any(c[k] == '-pix_fmt' and c[k + 1] in RGB for k in range(1, ins[0]))
    if raw_in and 'libx264' in out and '-filter_complex' not in c:
        if '-vf' in out:
            j = last + out.index('-vf') + 1; c[j] = c[j] + ',' + ENC
        else:
            j = last + out.index('-c:v'); c[j:j] = ['-vf', ENC]
        if '-colorspace' not in c: c[-1:-1] = TAGS
    elif 'libx264' in out and '-colorspace' not in c:
        c[-1:-1] = TAGS                         # every other encode keeps the phone's BT.709, labelled
    return c


class _Popen(subprocess.Popen):
    def __init__(self, args, *a, **k):
        super().__init__(_fix(args), *a, **k)


subprocess.Popen = _Popen
