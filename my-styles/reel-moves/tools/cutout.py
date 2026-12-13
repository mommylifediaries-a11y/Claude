"""Cut a person or object out of a frame (no outline), for the cut-out moves T24-T26 and T25.
Usage:  ~/.venv-reel/bin/python cutout.py frame.png out.png [birefnet-general|isnet-general-use]
birefnet-general: best for people (hair, hands), about 14 s a frame on CPU, needs about 6 GB memory: run one at a time.
isnet-general-use: fast (1 s), fine for solid objects (phone booth, gift box, tree)."""
import sys
from rembg import remove, new_session
from PIL import Image
model = sys.argv[3] if len(sys.argv) > 3 else 'birefnet-general'
remove(Image.open(sys.argv[1]), session=new_session(model)).save(sys.argv[2])
