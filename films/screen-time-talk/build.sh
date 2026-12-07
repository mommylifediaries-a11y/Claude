#!/bin/sh
# Rebuilds screen-time-talk.mp4 at full 4K (2160x3838) from raw/.
# Needs ffmpeg 7, a python with opencv-python-headless, numpy, pillow, onnxruntime (render.py),
# and the lemo-opuscar venv with its salamander piano (mix.py).
# The main video is not in git: download the user's Drive folder into raw/ first (README).
set -e
cd "$(dirname "$0")"
PY="${PY:-python3}"
mkdir -p out
"$PY" render.py
~/lemo-opuscar/.venv/bin/python mix.py
ffmpeg -v error -y -i out/frames.mp4 -i out/mix.wav -map 0:v -map 1:a -c:v copy \
  -af loudnorm=I=-14:TP=-1.5:LRA=11 -ar 48000 -c:a aac -b:a 256k -movflags +faststart -shortest out/master.mp4
echo built out/master.mp4
