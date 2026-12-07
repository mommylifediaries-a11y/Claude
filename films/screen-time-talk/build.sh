#!/bin/sh
# Rebuilds screen-time-talk-4k.mp4 at full 4K (2160x3838) from raw/.
# Needs ffmpeg 7 and a python with opencv-python-headless, numpy, pillow, onnxruntime.
# The main video is not in git: download the user's Drive folder into raw/ first (README).
# Sound: the original recording, copied untouched (the user adds music herself).
set -e
cd "$(dirname "$0")"
PY="${PY:-python3}"
mkdir -p out
"$PY" render.py
ffmpeg -v error -y -i out/frames.mp4 -i raw/video-output-1B6DA2D3-28E1-46B7-AD1B-AD364503CFA6-1.mp4 \
  -map 0:v -map 1:a -c copy -movflags +faststart -shortest screen-time-talk-4k.mp4
echo built screen-time-talk-4k.mp4
