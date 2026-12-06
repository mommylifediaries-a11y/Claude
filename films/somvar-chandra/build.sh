#!/bin/sh
# Rebuild the reel: music+voice mix, picture, then master to -14 LUFS.
set -e
LIB=${LIB:-$HOME/lemo-opuscar}; P=$(cd "$(dirname "$0")" && pwd); mkdir -p "$P/out"
LIB=$LIB "$LIB/.venv/bin/python" "$P/mix.py"
# video clips: frames for film.js, 24 fps, picture size 1152x2048
for c in "$P"/scenes/clips/*.mp4; do n=$(basename "$c" .mp4); rm -rf "$P/out/clips/$n"; mkdir -p "$P/out/clips/$n"
  ffmpeg -v error -y -i "$c" -vf "fps=24,scale=1152:2048:flags=lanczos" -q:v 2 "$P/out/clips/$n/f%04d.jpg"; done
(cd "$LIB" && LEMO_ANGLE=swiftshader node core/render/video.mjs "$P" --fps 24 --workers 4 --size 1080x1920 --out "$P/out/video.mp4")
(cd "$LIB" && sh core/render/mux.sh "$P/out/video.mp4" "$P/out/mix.wav" "$P/out/master.mp4" 24 0)
# keep the file under 100 MB
ffmpeg -v error -y -i "$P/out/master.mp4" -c:v libx264 -preset slow -crf 21 -pix_fmt yuv420p -c:a copy -movflags +faststart "$P/somvar-chandra.mp4"
ffmpeg -v error -y -ss 45.5 -i "$P/somvar-chandra.mp4" -frames:v 1 -q:v 3 "$P/poster.jpg"
