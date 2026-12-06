#!/bin/sh
# Unpacks the stock clips in clips/ to JPEG frames in out/vf/<name>/ (git-ignored).
cd "$(dirname "$0")"
for f in clips/*.mp4; do
  n=$(basename "$f" .mp4); mkdir -p out/vf/$n
  [ -f out/vf/$n/0001.jpg ] || ffmpeg -nostdin -v error -y -i "$f" -q:v 3 out/vf/$n/%04d.jpg
done
