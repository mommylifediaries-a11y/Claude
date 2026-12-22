"""v46 (her note: check every shot for blur): her phone clips (Udvir, the chutney, the tiffin close-up) are smaller
than the reel, so in 4K they were stretched soft. Each frame is made 4K with Real-ESRGAN (free, local, CPU).
usage: ~/tools/realesrgan/.venv/bin/python upscale_4k.py in_dir/ out_dir/ [width height]"""
import sys, os, glob, cv2, torch
from realesrgan import RealESRGANer
from realesrgan.archs.srvgg_arch import SRVGGNetCompact
torch.set_num_threads(os.cpu_count())
WT = os.path.expanduser('~/tools/realesrgan/weights/realesr-general-x4v3.pth')
net = SRVGGNetCompact(num_in_ch=3, num_out_ch=3, num_feat=64, num_conv=32, upscale=4, act_type='prelu')
up = RealESRGANer(scale=4, model_path=WT, model=net, tile=int(os.environ.get("TILE", "0")), tile_pad=10, pre_pad=0, half=False)
src, dst = sys.argv[1], sys.argv[2]; os.makedirs(dst, exist_ok=True)
w, h = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (2160, 3840)
for f in sorted(glob.glob(f'{src}/*.png')):
    o = os.path.join(dst, os.path.basename(f))
    if os.path.exists(o): continue
    a = cv2.imread(f)
    e, _ = up.enhance(a, outscale=max(w / a.shape[1], h / a.shape[0]))
    cv2.imwrite(o, cv2.resize(e, (w, h), interpolation=cv2.INTER_AREA))
