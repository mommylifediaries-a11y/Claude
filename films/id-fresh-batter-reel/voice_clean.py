"""Her note (v33): the voice gets a studio clean-up: the background hiss ('shaan shaan') removed with DeepFilterNet
(free, local AI noise removal), then a gentle studio chain: low rumble cut, less boom, a little more clarity, softer
's' sounds, even level. Kitchen sounds are added back untouched afterwards.
usage: ~/tools/dfn/.venv/bin/python voice_clean.py voice_only.wav out.wav [atten_db]"""
import sys, torch, numpy as np, soundfile as sf
from df.enhance import init_df, enhance
torch.set_num_threads(4)
src, dst = sys.argv[1], sys.argv[2]; att = float(sys.argv[3]) if len(sys.argv) > 3 else 30
import os; model, st, _ = init_df(os.path.expanduser("~/.cache/DeepFilterNet/DeepFilterNet3"))
x, sr = sf.read(src, dtype='float32')          # 48 kHz, the model's own rate
mono = x.mean(1) if x.ndim > 1 else x
y = enhance(model, st, torch.from_numpy(mono[None]), atten_lim_db=att)[0].numpy()
sf.write(dst, np.stack([y, y], 1), sr)
