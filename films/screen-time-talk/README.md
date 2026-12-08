# Screen-time talk (two-person reel, Punjabi)

The user's own 97 s 4K video: a mother and father on screen time, then two parental tools (Google SafeSearch, YouTube Shorts feed limit) and a "comment SAFE" call to action. Edited in the **Reel Moves** style, with the R2 two-person moves (see `my-styles/reel-moves/MOVES.md`).

- Output: `screen-time-talk-4k.mp4` (2160×3838, 30 fps, ~300 MB, too big for git; sent to the user) and a 1080p copy `screen-time-talk.mp4` in git.
- v4 after the user's notes: the whole film 1.1x faster (sound stretched with the pitch kept); the opening keeps her handing Udvir the phone with a gentle push-in, then cuts to her turning to Gagan; floating learning-video cards over the wall on "watching videos he learns interesting things"; phone screens zoomed onto each step (SafeSearch options, the "SafeSearch blurring is on" sample and the blurred results, YouTube Family Centre → Udvir → Time management → Shorts Feed limit); only seven sound effects, each different, none on the B-roll panels; the user's two QR codes (`raw/qr-hindi.jpg`, `raw/qr-english.jpg`) spring up on white cards at "scan the QR code".
- v3 after the user's notes: no on-screen text; no white outlines and no spin; transitions are whip pans, zoom-out punches, slide-ups, flash cuts, light leaks, cut-outs and zooms (see `TRANS`); the homework clip shown clearly in a taller top panel with a long smooth feather; phone screens colour-graded (`screen_grade()`); a sound on every transition (`music.py`); a 720p preview is sent before the 4K.
- v2 after the user's notes: no music; the son's clips drop in at the TOP over the empty wall while the people are pushed down (never covered); smooth, varied transitions (cut-out, sticker pop, circle, zoom-through, blur dissolve, light leak, slides); a gentle reframe on every new line for pace.
- Source: the user's Google Drive folder https://drive.google.com/drive/folders/1r2-_CpKZ794yTU2ZUJ40-t0sI27zs4ka. The four B-roll clips are in `raw/`. The 310 MB main video is too big for git, so download it into `raw/` before rebuilding.
- `render.py` holds the whole edit: `TRANS` (a move on every camera cut), `OVER` (B-roll: the son watching the phone and doing homework, the SafeSearch and Shorts screens) and `CAPS` (titles, now switched off with `TITLES = False` because the user adds her own text; they were in the "Bandra" lockup: bold wine with a white outline + a white handwritten word, all in English, small, and placed in empty space (the wall above the heads, or low over the bodies and phone screens) so they never cover a face; also in `screen-time-talk.srt`).
- Sound: the original recording, with two changes (`audio.py`): Udvir's opening line ("Mamma, phone de do, homework karna hai") comes from his own clear recording `raw/udvir-line.mp3`, because the main mic barely caught him; and every silent gap over 0.25 s is cut down to a short pause, picture and sound together (14 cuts, 97.5 s → 90.8 s; listed in `edit.json`). A jump cut inside one shot gets a small punch-in so it looks intentional.
- Music: original, made in code (`music.py`): a light acoustic-pop groove at 100 bpm (D–A–Bm–G; strummed guitar, plucked bass, soft kick/clap/shaker, a kalimba hook from the "2 tools" part on). It ducks 18 dB under the voices on the talking shots, 15 dB under while B-roll is on screen, and comes up to 9 dB under in the pauses and at the end (fast down, slow up). No ElevenLabs.
- `build.sh` rebuilds everything.

| Time | Words (Punjabi, in short) | What's on screen |
|---|---|---|
| 0–4 | "Mama, phone de do, homework karna hai" (times in this table are in the original recording) | the son reaches for the phone; caption |
| 4–24 | how hard it was to get a phone back then; now it's a necessity | speaker moves on every cut; the son's homework in a top panel on "homework, research, learning" |
| 24–43 | Udhveer has a world of knowledge at his fingertips | the son watching the phone in a top panel (twice) |
| 43–62 | kids are curious; parents must watch what they see; two tools | light-leak into the to-camera section |
| 62–73 | 1. Google SafeSearch filters explicit and violent results | phone pops in as a cut-out → SafeSearch settings → a blurred result |
| 73–84 | 2. YouTube Shorts feed limit, set to 3 minutes (or 0) | phone pops in as a cut-out → Family Centre → Shorts feed limit |
| 84–97 | easy and important; comment SAFE, DM guide, scan the QR code | light-leak into the closing two-shot |

## v6, final (2026-12-07)

The user's change list (CHANGES-v5.md) plus her later notes: no music in the film (`music.mp3` is the music on its own, for her to add), voices levelled to the same loudness, phone recordings at normal distance, steadied and played without freezes, five more transition sounds, normal speed (SPEED = 1.0). Delivered: `screen-time-talk-4k.mp4` (2160x3838, not in git) and `screen-time-talk.mp4` (1080p copy in git).

## Final, no text (2026-12-08)
- v7–v8 kept: the user's SFX (riser, swoosh) on the transitions, a fast whip on her head-turn at 0:04, a phone tap sound, the Canva learning clips as B-roll (colour-matched), the email blurred in the SafeSearch recording.
- Subtitles were tried (Editorial style, white with a coral key word, placed off faces with `place_subs.py`) and then **removed at the user's request**: the final has no text. `SUBTITLES = False` in render.py.
- Normal speed, no music (music.mp3 is separate), 4K 2160x3838, 94.96 s.

## Google brand reel, short cut (delivered)

From the user's own edit `raw/user-edit-IMG_4096.mp4`, cut like her trim `raw/user-cut-short-480p.mp4` (75 s), with the edit's own transitions put back at the new cut points (a blur-slide and a blur-in, no new ones). `render_callouts.py`:
white callouts in Google Sans (`fonts/`), the laptop stock shot replaced by `raw/user-laptop-replacement.mp4`, no colour grade at the end: the user chose her video's own colours (`GRADE = False`; the warm grade B is kept in `grade.cube`, the clean grades tried in `grade-clean-v1.cube`, `grade-clean-v3.cube`).
Gagan's tie-dye hoodie calmed to a natural pastel (`hoodie.py`, v4 B), masks from `hoodie_masks.py` + `hoodie_smooth.py`; never her outfit, skin, roses, plant, sofa or the QR cards.
- Delivered: `screen-time-talk-short-1080p.mp4` (1080x1920, 75 s, in git), poster `poster-short.jpg`. 4K: `python render_callouts.py final short` (about 45 min, not in git).
- The long 90 s version stays possible: `python render_callouts.py preview|hd|final long` (only when the user asks).
