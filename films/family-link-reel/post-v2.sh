# v2 (2026-12-10): the user cut her line "Mom, times have changed now" (her 11.36-13.56) and asked for whip transitions + whoosh
# at Mummy ji -> her (cut frame 70) and at the new cut (frame 284). Run after compose.py.
# 1) render the 8 frames before the cut with the new captions: TEST_FROM=10.6 TEST_TO=11.33 ... compose.py <her> W H patch.mp4
# 2) splice: video frames 0-275 + patch 11-18 + base 339-end; audio 0-11.20 + 13.40-end (15 ms fades)
# 3) python whip.py cut.mp4 out.mp4 70,284
