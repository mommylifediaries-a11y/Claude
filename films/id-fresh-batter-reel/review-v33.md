# Reel v33: full check (2026-12-21)

Checked: all 2086 frames (cuts, stray frames, freezes, jumps), brightness and colour per shot, every title, transitions,
pacing, sound (loudness, peaks, silences).

## To fix
1. 43.07-45.40 cooked dosa: the darkest shot in the reel (brightness 63; the other food shots are 76-90). FIXED (v33c)
2. 35.8-36.9 idli torn open: 1.1 s of complete silence (dead air) under the held beat.
3. Titles at 0.86-0.88 of the height sit where Instagram puts its caption and username; they will be partly covered.
4. Titles are small (3% of the height) and thin; "Morning Rush Sorted" (55.2) sits on the busy tiffin.
5. Spelling: titles say "Idlis", the pack and the brand title say "Idly". (Her pick: keep "Idlis".)
6. 39.03 split screen: both halves change clip with a hard jump at the same moment. FIXED (v33c)
7. Sound peaks at -0.4 dB: Instagram's re-encode can crackle; -1 dB is the safe ceiling. FIXED (v33c)

## Fine
No stray frames, no frozen frames, no black frames. Every cut is where it was planned. Loudness -14.2 LUFS (right for
Instagram). Talking shots keep her own cuts. The dosa part and split screen are as approved.

## v33g (voice + picture check)
- Voice: light hiss removal (DeepFilterNet, 12 dB limit); real sounds (knife 10 s, tiffin box/lid 58-60 s) kept at original level. No clipping, no crackle, no added warble. -15.3 LUFS, peak -1.5 dB. Speech level even shot to shot (within ~2 dB); quiet spots are the real sounds and the planned pause before the idli break.
- Sharpened mould pour (28.4 s), sunflower corn (31.7 s), idli torn (35.8 s): mild unsharp, luma only.
- Grey/blotchy blacks on iPhone: files had no colour labels. Now tagged BT.709 TV range (also in edit.py final mux). Low-res re-made at CRF 20.

## Final 4K (delivered)
- `id-fresh-batter-reel.mp4`: 2160x3840, 30 fps, 69.5 s, 10 Mb/s (88 MB), BT.709 labels, -15.3 LUFS, peak -1.5 dB.
- Master at full quality (283 MB) was sent to her directly; too big for GitHub. Rebuild: full render at 3840 with
  `DOSA_D=1` (no CACHE), then `PRESET=medium CRF=16 python3 finish.py final-4k-raw.mp4 <voice mix> master.mp4 none`.
- Differs from the v33 preview in one shot only: tiffin box 49.6-51.2 s now has the drifting zoom (the preview reused an
  older copy of that shot).
