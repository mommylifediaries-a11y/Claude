# Santa Land reel (AIRIA Mall, Christmas)

The user's voice-over reel of Santa Land at AIRIA Mall, with her son. It is about 69 s long, 1080×1920 at 25 fps.

- `santa-land-reel.mp4`: the reel. `poster.jpg` is its poster frame. `voiceover.m4a` is her recording, used unchanged.
- **Raw footage:** her Google Drive folder `1RgZJ0fEocDgbHoWwypqWzx3dmVYGx3Sc` (66 clips, 1.4 GB). The clips are not stored in git. To re-run, download them into `$S/raw` with gdown (it gives the file ids), then use `drive.usercontent.google.com/download?id=…&confirm=t` for each file.
- **Cut-outs:** made with `my-styles/reel-moves/tools/cutout.py` (birefnet), from these frames:
  - toy: 686A1035 at 0.2 s
  - donut: 686A1081 at 0.2 s
  - booth: 686A1092, last frame
  - santa: 686A1108 at 0.3 s
  - boy: 686A1031 at 1.2 s
  - bench: 686A1096 at 1.2 s
- **v2 (her notes):**
  - All 66 clips are used, in the order of the folders in `clip-groups/`.
  - It opens with her on-camera line (686A1110, live sound), then the entering shots (1112, 1114, 1122).
  - The voice-over starts after that, with short pauses cut in between sentences: one for the boy's own "Merry Christmas, bye!" on the phone, and one each for the montages.
  - The music is her track `music/starostin-christmas-635309.mp3`. Her other choice is `music/tatamusic-christmas-641388.mp3`.
  - The full layout is in `code/timeline.py`.
- `code/edit.py` builds the picture: the edit list follows the voice's word times. `code/mix.py` makes the sound: her voice (cleaned since v4), `christmas-1-jolly-swing` about 14 dB under the voice, and the sound effects.

Reel Moves used:
- Opening: E41 beat montage, then the R3/E29 AIRIA 3D letters (closeup option 1).
- T25 cut-outs:
  - the Toy Factory rises in (12.3 s)
  - the Donut Factory sign flies in (21.2 s)
  - the phone booth grows in with a tilt (29.4 s)
  - Santa and the family drop in (39.0 s)
- T24: the boy stays on white (16.5 s).
- E39: polaroid freeze (54.2 s).
- Also: white flashes, warm light leaks, E37 snow, script-and-bold titles (no shading behind text), and the E43 end card.

### v3 (her notes: music breaks, moves from all three reels)
The voice-over is cut only in the silences between sentences, and the music takes over in between. The music-only parts are:
- entering Santa Land
- a beat montage of the place
- Santa driving the bus
- making toys
- decorating donuts
- the boy's own phone call to Santa (live sound)
- the Santa moments
- the photo screen as three stacked screens

The moves come from R4, R5 and R6:
- the arch flies off (T26)
- next-shot cut-outs (T25)
- the boy on white (T24)
- ink splash, band reveal, cross-zoom, whips, gold bokeh, light leaks, dips, and big numbers 1-2-3
- three stacked screens (E34)
- word-by-word captions with gold script key words (E35)
- red and white Anton block titles (E36)
- a snowman sticker (E38)
- polaroid (E39)
- speed ramp on the sleigh (E42)
- end card (E43)

Spin blur is left out, because of her earlier "no spin" note. The reel is 104.5 s long.

### v4 (her note: smoother, professional voice, not too loud)
She asked for the voice to be cleaned this time. `code/mix.py` now runs every voice through `tools/voice-cleaner/clean.py`
(from projectalphatech/voice-cleaner, MIT): 80 Hz high-pass, hum check, speaker leveler with pause gate, then a gentle de-esser.
The live-sound clips (her on-camera line, the boy's call) get light mall-noise reduction (`afftdn` 12 dB).
The voice-over itself was already quiet between words, so no denoise was needed there.
The master is now -16 LUFS with peaks under -2 dB (it was -14 LUFS, peaks at -0.3 dB, which blasted in earphones).
Music: 4 dB lower overall and about 15 dB down under speech, so her voice sits about 16 dB above it (her note: music was louder than her voice).
Voice phrases now sit within about 3 dB of each other (before: 8.6 dB). `CLEAN=0` brings back the untouched voice.
Her note 'voice sounds pressed': the opening phrase gets the tone match (it was recorded muffled), and the whole voice gets 450 Hz -3 dB, 3 kHz +4 dB, 7 kHz shelf +2 dB. Spikes are caught by a soft limiter so the master stays at -16 LUFS.
To re-run, the two live clips (686A1110.mp4, IMG_4174.MOV) must be in `$S/raw`.
