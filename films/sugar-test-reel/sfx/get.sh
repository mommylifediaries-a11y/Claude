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
