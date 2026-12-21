"""Her note (v32): the soft shots made HD with Real-ESRGAN (free, local, CPU): each frame upscaled, then fitted to
the reel's 1080x1920. usage: ~/tools/realesrgan/.venv/bin/python upscale_hd.py in_dir/ out_dir/"""
import sys, os, glob, cv2, torch
from realesrgan import RealESRGANer
from realesrgan.archs.srvgg_arch import SRVGGNetCompact
torch.set_num_threads(os.cpu_count())
W = os.path.expanduser('~/tools/realesrgan/weights/realesr-general-x4v3.pth')
net = SRVGGNetCompact(num_in_ch=3, num_out_ch=3, num_feat=64, num_conv=32, upscale=4, act_type='prelu')
up = RealESRGANer(scale=4, model_path=W, model=net, tile=400, tile_pad=10, pre_pad=0, half=False)
src, dst = sys.argv[1], sys.argv[2]; os.makedirs(dst, exist_ok=True)
for f in sorted(glob.glob(f'{src}/*.png')):
    a = cv2.imread(f)
    o, _ = up.enhance(a, outscale=2)
    o = cv2.resize(o, (1080, 1920), interpolation=cv2.INTER_AREA)
    cv2.imwrite(os.path.join(dst, os.path.basename(f)), o)
    print(os.path.basename(f), flush=True)
