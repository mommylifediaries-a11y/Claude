# Cuts the main subject (person or product) out of a frame with the small U2-Net model,
# for the silhouette flash (T13). Writes a white-on-transparent PNG at the frame's size.
# Usage: python tools/mask.py tools/u2netp.onnx in.jpg out.png [in2.jpg out2.png ...]
import sys, numpy as np, onnxruntime as ort
from PIL import Image, ImageFilter
sess = ort.InferenceSession(sys.argv[1], providers=['CPUExecutionProvider'])
inp = sess.get_inputs()[0]
for src, dst in zip(sys.argv[2::2], sys.argv[3::2]):
    im = Image.open(src).convert('RGB'); W, H = im.size
    x = np.asarray(im.resize((320, 320), Image.BILINEAR), dtype=np.float32) / 255.
    x = (x - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]
    x = x.transpose(2, 0, 1)[None].astype(np.float32)
    m = sess.run(None, {inp.name: x})[0][0, 0]
    m = (m - m.min()) / (m.max() - m.min() + 1e-6)
    m = np.clip((m - 0.35) / 0.3, 0, 1)  # firm edge, like the reference's flat cut-out
    a = Image.fromarray((m * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR).filter(ImageFilter.GaussianBlur(1.5))
    out = Image.new('RGBA', (W, H), (255, 255, 255, 0)); out.putalpha(a); out.save(dst)
    print(dst, W, H)
