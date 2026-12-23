#!/bin/sh
# Free sound effects from Mixkit (Mixkit Sound Effects Free License: free to use in videos;
# the files themselves are not to be redistributed, so they are downloaded here and git-ignored).
cd "$(dirname "$0")"
get() { [ -s "$1.mp3" ] || curl -s -A 'Mozilla/5.0' -e https://mixkit.co/ -o "$1.mp3" "https://assets.mixkit.co/active_storage/sfx/$2/$2-preview.mp3"; }
get pop-long 2358; get pop-hard 2364; get pop-whoosh 3005; get pop-bubble 2357
get shutter 1430; get ding 600; get bell 931; get tick 1053
get page 1104; get paper-slide 1530; get paper-fast 2380
get whoosh-fast 1492; get whoosh-quick 1490; get sweep 166; get air 1489
get zoom-hit 772; get stamp 2182; get hit-big 788; get coin 1989
# short cuts of the long ones
[ -s tick1.mp3 ] || ffmpeg -loglevel error -y -i tick.mp3 -t 1.4 -af afade=t=out:st=1.1:d=0.3 tick1.mp3
[ -s ding1.mp3 ] || ffmpeg -loglevel error -y -i ding.mp3 -t 1.2 -af afade=t=out:st=0.8:d=0.4 ding1.mp3
# 23 Dec: celebration sounds for 'Done! 2027 resolution decided' (Mixkit free licence; Freesound CC0 previews)
for p in "sparkle-burst https://cdn.freesound.org/previews/880/880771_19512113-hq.mp3" "confetti-pop https://cdn.freesound.org/previews/458/458398_9159316-hq.mp3" \
  "crowd-cheer-happy https://assets.mixkit.co/active_storage/sfx/975/975-preview.mp3" "party-horn https://assets.mixkit.co/active_storage/sfx/530/530-preview.mp3" \
  "win-chimes https://assets.mixkit.co/active_storage/sfx/2015/2015-preview.mp3" "firework-clear https://assets.mixkit.co/active_storage/sfx/2994/2994-preview.mp3" \
  "crowd-cheer-bonus https://assets.mixkit.co/active_storage/sfx/3038/3038-preview.mp3" "sparkle-sweep https://assets.mixkit.co/active_storage/sfx/2633/2633-preview.mp3" \
  "achievement-bell https://assets.mixkit.co/active_storage/sfx/600/600-preview.mp3" "magic-poof https://assets.mixkit.co/active_storage/sfx/3082/3082-preview.mp3"; do
  set -- $p; [ -s "$1.mp3" ] || curl -sSL -A "Mozilla/5.0" "$2" -o "$1.mp3"; done
