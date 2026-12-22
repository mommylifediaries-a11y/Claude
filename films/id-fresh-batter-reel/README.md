# iD Fresh Idly & Dosa Batter reel

Her script (Google Doc screenshots, 2026-12-20) cut from her two Drive files (folder `1wFqyrFCx8-1pQONWPHeD_vfpiMku5qGi`, not in the repo):
- `video-output-E3545E0A-…-1.mp4`: her phone rough-cut, 2158x3840, 106 s, 37 shots, sync sound only on the talking shots.
- `C0373.mp4`: camera covered, her voice-over (74 s).

`python3 edit.py PHONE VO OUT.mp4 960|3840` makes the reel: her sync on the talking shots (opening, "taste aur quality", sofa and
call to action), the voice-over over matching B-roll elsewhere, soft transitions between parts, the Gritzo piano bed ducked under
her voice, and two lines of text in DM Serif Display ("Mumma, Bahut Tasty Tha!" beside her head, "Try iD Fresh / Idly & Dosa Batter"
above the pack). Set `WORK=` to a scratch folder for the temporary files.

- v1 (preview, 1:19): first cut, waiting for her notes.
- v2 (her notes on v1: "so slow", lines cut while she speaks, shots not matching her words): voice-over cut only in her
  pauses, every pause shortened to 0.12 s, the 1.3 s of handling noise at its start removed, retakes dropped; each B-roll
  shot lands on the word that names it (`VO_BLOCK`); quick packing montage; transitions only between parts.
- v3 (her notes on v2: keep her compiled reel's order, the idli and dosa processes as fast cuts, no music, ask where
  there is no shot): `SEQ` follows her shot order; idli process (8 shots) and dosa process (8 shots) at 0.5–1.4 s each;
  her trust line under the packing shots (her pick), then her own "taste aur quality" shot so the sentence reads in
  order; no music, no added transitions. Her Udvir clip `C0249.mov` (sent in chat; pass it as `UDVIR=`) on
  "South Indian food is one thing my Udvir absolutely loves".
- v4 (her notes on v3): "Isliye main apne kitchen mein" on the pack on the table; "iD Fresh ... Batter" on her opening
  the pack and showing the batter; "baar baar batter banane ki tension" on the batter going into the idli mould; the
  "Bas pack kholo" line removed; quick shots: each line's shots are sped up together (up to 1.8x, `MAX_SPEED`) and
  trimmed to their middle when there is more footage than that. 1:11.
- v5 (her note on v4: Sunflower and Panda idli shots missing): the idli shots now play in full (steamed idlis, lifted
  out, panda idli pulled apart; decorating at 2.3x); B, C and D run as one stretch of voice so "Ek hi batter se itni
  saari varieties" lands on the panda idli; dosa process quick cuts after it.
- Blur check (her ask): sharpness measured on every shot of her 4K reel. Soft: pack opening, ladle in the pack (white
  batter blown out), corn decorating (hand in front out of focus), the first moment of lifting the idlis out (motion);
  slightly soft: steamer (steam), dosa swirl spreading, tiffin close-up (shallow focus). Her Udvir clip is 838 px wide,
  so it is soft at 4K.
- v6 (her notes on v5): "Isliye main apne kitchen mein" on her putting the pack on the table (not the end pack shot);
  the steam shot short; all idli shots end before "Rainbow Dosa"; the decorating shots slower (1.3x, not 2.3x) and
  joined by 0.2 s dissolves so they do not jump.
- v7 (her notes on v6: darkness added, shots shaking, make it look professional): no grade at all (the vignette and
  gamma that darkened her shots are gone); no speed-up (MAX_SPEED 1.0: the 1.3-1.8x speed-up made the footage judder),
  each shot trimmed to its middle instead; every B-roll shot is stabilised with vid.stab (two passes, auto zoom) and
  the steadier of the stabilised and untouched versions is kept, measured by phase correlation (`jitter()`), because
  on hands moving close to the lens the tracker can make it worse.

## v8 / v9 (2026-12-21)
- Her note: the reel jerks, the pack-opening shots shake and look repeated; was any shot missed?
- Fixed: every piece used to read one frame of the next shot before the cut. Now each shot keeps 2 frames of margin at both ends.
- Fixed: shots are never slowed down any more (slowing repeated frames). When a group's footage runs short, the next group starts earlier.
- The steamer lid with steam (phone 35.20–37.13) had been dropped in v6; it is back. All 37 of her shots are now used.
- Stabilising now runs at 1080p or larger. Each shaky shot tries three vid.stab settings (smoothing 30, smoothing 60, and a fixed 6 % zoom) and keeps the steadiest; the raw shot stays unless one is 20 % steadier.
  - Pack open: shake 1.64 → 1.28.
  - Panda break: still shakes (2.45); no setting helped on its trimmed part.

## v10 (2026-12-21): self-review fixes
- The dissolve from the raisins shot into the steamer-lid shot showed her face as a ghost over the idlis. It is now a plain cut; the dissolves stay only between the corn and raisin shots.
- Flash shots (0.37–0.5 s: steamed idlis, several dosa shots) are gone. Each group now gives its shots equal time, about 0.6–1 s each.
- Panda break and pack opening now use the steadiest part of the shot.
- The ending was 1.5 s and the end words were barely readable. The end shot is now held for 3 s, with the sound fading out.
- Her reel has dead silence on the sofa wide shot and the end shot, and there were gaps between voice-over sentences. These are now filled with soft room tone.
- The voice-over was about 3 dB quieter than her talking shots. Each stretch of sound is now levelled to the same speech level.
- "Mumma, Bahut Tasty Tha!" was cream on her white wall and touched her hair. It moved right and got a soft dark halo; the end text got the same halo.
- Not fixable: her opening line ends abruptly ("…fresh, healthy aur tasty"), because her own reel cuts the sound there.

## v11 (2026-12-21): her two reference reels
- References R11 (another creator's iD Fresh podi idli reel) and R12 (her own iD Fresh coconut chutney reel). Both are saved in `my-styles/reel-moves/references/`, and their moves (T49, T50, E61–E64) are added to MOVES.md.
- Every B-roll shot now drifts slowly, like a held camera: a 6 % crop that drifts left, right, up or down, alternating from shot to shot.
- A light-leak burn in the style of her own reel marks each new part: Udvir, Rainbow Dosa, packing, her "taste aur quality" line and the sofa.
- The end pack shot now pulls into focus.
- The process shots stay as fast cuts, as she asked earlier.

## v12 (2026-12-21)
- Her note: a jerk between the two dosa shots. Her reel has six cuts the first shot list missed: 34.03, 49.37, 56.93, 58.67, 66.33 and 103.40. Three of our shots ran across one, so 1–3 frames of another angle flashed in: the dosa at 66.33, the batter bowls at 49.37, and the end pack at 103.40.
- Every shot range now stays inside one real shot. A frame-difference scan of v12 finds no shot shorter than 4 frames.

## v13 (2026-12-21): professional pass (her note: pacing, effects, transitions, 3D)
- **Hook:** the first 1.3 s show the rainbow batter swirl (55.4) and the packed tiffin (82.45) while her first words play (J-cut). Both are parts no other shot uses.
- **A move for every change of scene,** taken from her Gritzo transitions (`trans.py`, copied from `films/gritzo-spread-reel/render.py`, with the cube's darkening removed):
  - Whip: swirl to tiffin, and Udvir to the pack.
  - Zoom-through: tiffin to her, pour into the mould, and into the tiffin close-up.
  - Camera tilt: up to her at the steamer, and in the packing.
  - Steam glow: the lid to the idlis.
  - 3D cube turn: idlis to Rainbow Dosa, and packing to her talking.
  - Camera pans: inside the dosa montage.
  - Speed-ramped whip: dosa to packing.
  - Light leak: into Udvir and into the sofa.
  - Focus pull: into the end pack.
- Each move is made from the shots' own frames: half from the end of the outgoing shot, half from the start of the incoming one. No neighbouring footage is used and the length does not change.
- **Sound:** a soft effect from her sound pack on each move (whoosh, zoom, swipe, sparkle, deep whoosh, reverse whoosh), well under her voice. Still no music.
- The slow drift now happens inside each shot, so the moves carry it.
- `REUSE=<folder>` re-joins a previous run without rendering the shots again.

## v14 (2026-12-21)
- Her note: nothing happens at the start, and later every move is just left-right.
- **Opening:**
  - Spin whip at her cut from standing to sitting (from her own reel R12).
  - On "Udvir ko roz variety chahiye" the picture flashes through the three dishes while her voice runs on: sunflower idlis, panda idli, rainbow dosa. It pushes in from her, has a white camera flash between dishes, spins into the round dosa, then lands back on her.
  - Her jump cuts get a smooth zoom (10.67) and a focus pull (16.4).
- **Camera moves:** each B-roll shot now has its own move, in turn: push in, rise, pull out, push to the top-left, sink, push to the bottom-right, pull out from the top-right. They are done frame by frame with sub-pixel accuracy. Her talking shots get a very slow push in.
- **Transitions:** about 30 joins now use about 15 kinds, never the same twice in a row:
  - whip, spin, push, zoom-through, zoom cut
  - tilt, orbit, land
  - focus pull, blur dissolve, cross-zoom
  - steam glow, camera flash
  - 3D cube, speed ramp, punch, light leak
- The dosa swirl spins in, matched on the circle; her two talking shots are joined by a spin; the sofa shots get a land and a zoom cut.

## v15 / v16 (2026-12-21)
- Her v14 notes: too many jerks; one shot repeated over and over; not aesthetic; the effects belong at the start, where it is all talking angles.
- **v15: one shot per step.** Her reel has look-alike shots one after another. Dropped:
  - the second corn shot (30.37) and the second raisin shot (34.03)
  - the idli lift (38.63)
  - two bowl shots (46.30, 49.37) and her wide pouring shot (53.40)
  - two swirl shots (56.93, 58.67) and the dosa flip (64.97)
  - two tiffin shots (77.67, 80.27)
- Shots now run 1.1–1.6 s each. B-roll gets a calm push in (now and then a pull out), never sideways.
- Moves only where the scene changes:
  - light leak into Udvir, the packing, her, and the sofa
  - steam glow
  - one 3D cube into Rainbow Dosa
- The hook is one tiffin shot (80.27–83.33) under her first words.
- **v16: the opening.** Her 4 talking angles are each split into a wide and a tight (x1.2) framing on her face, at 2.10, 6.95 and 14.40, joined by a smooth zoom cut. The new angles come in with a spin whip (5.10), a whip pan (10.67) and a push-through (16.40); the hook zooms through into her. Her talking shots push in slowly.
- Previews are now rendered at 1080p (the 540p ones looked soft on her phone).

## v17 (her picks 1–8 except the end CTA; her note "text too big")
- Subtitles in short phrases (DM Sans, one key word in peach), hook "Tiffin Mein Roz Kya Pack Karein?", brand pop
  "iD Fresh / Idly & Dosa Batter" when she says it, "No Preservatives" on the trust line, dish names
  (Sunflower Idli, Panda Idli, Rainbow Dosa), all popping in and out. All in one words layer (`WORDS`), kept small.
- The three dishes stacked in one frame on "Rainbow Dosa… batter mein itni saari varieties" (`SPLIT`).
- Batter pours in slow motion (x0.5, frames made in between with minterpolate).
- Kitchen sounds made in code (`FOLEY`): pour, sizzle, steam, lid, clink, pack crinkle.
- Udvir's clip in two parts; the second, with "Mumma, Bahut Tasty Tha!", on "tiffin khaali aaye".
- Subtitles also written to an .srt next to the output.

## v18 (her notes: fonts and colours did not match the product, dishes cut off in the split, no cinematic feel, bad sound effects)
- Words in the iD Fresh pack's look: white Poppins (bold, rounded, like the pack lettering) on iD-green tags; subtitles
  white with the key word on a green marker; titles always in the same places.
- Three-dish frame: each dish whole (sides filled with a soft blurred copy where needed); bands slide in faster.
- Speed ramp on the two batter pours (full speed -> x0.25 -> full speed), a warm food look and fine film grain.
- The made-up sounds are gone; real recorded public-domain kitchen sounds (sfx/SOURCES.md) only where the action
  makes a sound: the pack, the steel lid, steam, batter on the hot tawa, sizzle.

## v19 (her 9 notes on v18)
- Opens on her (no food shot first). On "wo fresh, healthy aur tasty ho" the camera steps in on her face on each word.
- Shots follow her words: corn petals (ramp), the sunflower face (eyes, nose) on "Sunflower Idlis", the panda face
  (raisin eyes) on "Panda Idlis", the rainbow swirl on "Rainbow Dosa", the coloured batters on "varieties", the
  steamed idlis, the panda idli torn open (how soft) on "regular breakfast", the dosa on the pan and flipped on
  "more exciting". The three-dish frame is gone.
- Words never on the food, hands, faces or pack: her talking shots carry subtitles on her shirt (above the board);
  food shots use the quieter of a top and a bottom band (measured from the picture), titles the other band.
- CACHE=<earlier run folder> reuses every shot cut the same way.

## v20 (2026-12-21)
- Text is placed by eye, shot by shot (`SPOT` in `edit.py`): only on empty places (shelves and wall above her head, the dark table, the dark stove). It never goes on her head, body, hands, the food or the pack. A shot with no empty place gets no words.
- The corn shot is a short glimpse. The panda runs until it is complete with its nose. The dosa follows the order mix → pour on the pan → swirl → dosa on the pan → flip.

## v21 (2026-12-21)
- Words are only subtitles, only the main lines (`KEEP`), always in the lower third (`LOW = 0.72`). There are no titles or tags.
- The panda idli torn open is shown for a moment on "panda idlis".
- On "rainbow dosa", her three mixing shots share one screen until "itni saari varieties": red stirred, green stirred, white poured.

## v22 (2026-12-21)
- On "rainbow dosa" the screen is split in two halves (`SPLIT`), each showing her mixing in order:
  - top: white batter poured onto the beetroot, then stirred red;
  - bottom: white batter poured onto the green chutney, then stirred green.
- The split now lasts until "...ke", about 3.1 s.
- The "itni saari varieties" subtitle is dropped, because it would sit on the green bowl.

## v23
- Short captions: Playfair Display, white or green with a green underline, lower third, never on face, son, food or pack. Brand in Fraunces, "iD Fresh" on a green pill, with "Idly & Dosa Batter" close under it; big on the end pack shot.
- Captions: South Indian Food, Udvir's Favourite, brand, Sunflower Idlis, Panda Idlis, Rainbow Dosa, No Preservatives, Consistent Taste & Quality, Morning Rush Sorted, Finished Lunch (above Udvir, since there is no room low), end brand.
- Dead air removed. The pack shot comes on "iD Fresh" and the reel ends on the last word (69 s).
- Longer panda shots; the panda break gets its own short beat (HOLD).
- Softer light leaks. Both split halves cut together. Sharper swirl and ladle shots.
- SFX for review: caption pops, batter pours, stir, squish on the break, swoosh on the split, sizzle, flip, steel clink, sparkle on the end pack (CC0 Freesound + HyperFrames, see sfx/SOURCES.md).
- New grade proposal (GRADE2=1, brighter and warmer, sofa faces lifted) waits for approval: grade-before-after.jpg.

## v24
- Grade: her pick, option 3 "Bright natural" (grade-options.pdf): lifted mids, soft highlight roll-off, light warmth, saturation 1.05; sofa shots lifted to match. No skin or white above 250 on any shot.
- Sounds: only real ones (pack crinkle, steel lid, steam, sizzle, dosa flip). No pops, squish, swoosh, pour, stir, sparkle or whooshes on cuts.
- Captions up off the bottom: South Indian Food / Udvir's Favourite in green above Udvir's head; brand big on her shirt above the pack; Morning Rush Sorted small, green, on the wall; No Preservatives and Consistent Taste & Quality higher.

## v25 / v26 (2026-12-21)
- All captions white at the bottom (0.5, 0.88), like "Rainbow Dosa"; brand on the shirt and the end brand made bigger.
- Idli break in slow motion (x0.5); corn shot trimmed to the clean placing part.
- Bright natural grade, plus a background-only lift on 13 dark food shots (food colour unchanged).
- Only real sounds kept: pack crinkle, lid, steam, sizzles, spatula flip.
- Rainbow dosa swirl made symmetric with a soft natural orange ring (`dosa_symmetry.py`).
- Folded dosa: green/yellow/orange rings grown bigger, yellow kept, natural orange on the inner part.
- Previews: `previews/reel-v26.mp4`, `previews/dosa-part-v26.mp4`.

## v27 (2026-12-21)
- Idli break at normal speed, framed with the idli in the centre (x1.3).
- Slow pours play at a steady speed (no extra-slow middle that warped the picture).
- Food shots hold still: no drifting zoom.
- Split screen slides in smoothly, no bounce.
- Folded-dosa ring work kept out of the main video (done separately).
- Preview: `previews/reel-v27.mp4`.

## v28 (2026-12-21)
- Drifting zoom on every shot restored (her note); only the idli pour changed: the camera tilts from top to bottom.
- Idli break centred at normal speed; split slides in smoothly (kept from v27).
- Folded dosa worked on apart (`dosa_clip.py`): rings tracked on the dosa itself so they never move on their own,
  only the inner rings grow (the dosa's edge stays put), vivid yellow, clear carrot-orange centre, the dosa's own
  grain kept at its own size. Clip: `previews/dosa-part-v28.mp4`; stills: `dosa-before-now.jpg`.

## v29 (2026-12-21)
- No added film grain; gentle hqdn3d clean-up in the grade.
- Pan and dark background on the food shots cleaned of compression blotches (edge-keeping smooth on the
  low-colour areas only; the food keeps its texture), then lifted.
- Dark dosa shots matched to the other food shots (pan 80 -> 86, flip 58 -> 75 mean brightness).
- Dosa clip `previews/dosa-part-v30.mp4`: made from v29 frames; rings full size from the landing, only on the dosa.

## v30 (2026-12-21)
- Flip shot removed; the folded dosa with the spatula on it fills its time (steady x0.62, no ramp). Its grade is back
  to the earlier lift (1.45).
- Ring widths measured on the finished swirl (share of radius, centre to edge): white 0-28%, orange 28-43%,
  yellow 43-59%, green 59-82%, pink to the rim.
- `swirl_clip.py`: the rings-being-poured shot laid out in those rings on the batter ellipse (smoothed per frame);
  her hand and the steel bowl are never painted.
- `dosa_clip.py`: the folded dosa shows the same rings in the same widths around the middle of the fold, tracked on
  the dosa, colour only on the dosa itself, its own grain kept.
- `splice_frames.py` can put the worked frames back into the reel later; NOT used in the main reel yet (her note: dosa work stays separate until she says).
- Stills: `dosa-storyboard.jpg`. Previews: `previews/reel-v30.mp4`, `previews/dosa-part-v31.mp4`.

## v40–v47 (2026-12-22)
- Her script order kept, every shot on its word; voice `db/voice_v40.wav` (the 1.1 s hold at 35.77 cut out). No music, no colour grading, no grain (sharpening is cored so it never lifts grain), zooms tiny (ZMAX 1.03).
- Intro: one neat pour (1.0x), corn, raisins, Sunflower, Panda; the split screen with both katoris in sync; the rainbow dosa pan held in one place (5% align); lid lift, then her hand pulling back from the idli stand.
- Packing: idlis in, chutney (2.6 s), dosa on "preservatives", tiffin close-up (C0346), idli torn, then her.
- v45: the green pill behind "iD Fresh" is wanted (her note) — it is the one exception to "no box behind text".
- v46: the five idli-mould shots steadied (`steady()` in edit.py: trajectory smoothed, ignores cuts and hand sweeps, zoom ≤ 5%); natural handheld drift kept (70–95% kept, measured); soft dissolves between those shots.
- v46: sound design moved to `sfx_design.py` (one list of time, sound, level, pitch step). Her rules: no sound on batter (it makes none); not one sound everywhere and not a new sound for every moment — similar moments share a sound, the rest alternate 2–4 variants, the same sound never twice in a row; every sound lands exactly on a cut, a word or an action.
- v47 (her picks): "Fresh / Healthy / Tasty" appear one by one on the measured word onsets (14.15, 14.48, 15.48) with the camera steps and one rising punch; a closer cut on the empty tiffin on "tiffin khaali aaye" (63.30); the opening line added to the .srt.
- Blur check (her note): every shot measured for sharpness against her original. Her phone clips (Udvir, chutney, tiffin close-up) are smaller than 4K; compared upscalers (`upscaler-compare-udvir.jpg`): Real-ESRGAN **general-x4v3** keeps skin and cloth natural, x4plus looks plastic. `upscale_4k.py` makes them 4K; edit.py uses them when `UPSCALED=` is set at 4K.
- QA every version before sending: frame strips at every cut, frozen/flash frames, caption onsets and safe area, speeds (0.9–1.0 stutters: use 1.0 or real slow-mo), slow-mo warping, word sync against a dry-run of the timeline, loudness (−15 LUFS, peak ≤ −1 dBFS).
