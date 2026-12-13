# Reel Moves — the move list

Every transition and effect this style has learned, one row each. **This file grows:** when the user brings a new reference video, study its editing, add the new moves at the end of the right table with the next number and the reference they came from, and note any changed timing on an existing move instead of adding a duplicate.

Code: R1 moves are functions in `films/doctor-explainer-demo/film.js` (browser canvas, 1080×1920). R2 moves are in `films/screen-time-talk/render.py` (Python + OpenCV, edits the user's own 4K footage frame by frame at full size). Copy them into the new film. Timings are at 30 fps.

## References

| # | Date | Reference | Demo film |
|---|---|---|---|
| R1 | 2026-12-06 | Hindi gut-health ad: doctor to camera, split-screen B-roll, 3D organs, symptom cards, app screens | `films/doctor-explainer-demo/` |
| R3 | 2026-12-13 | Mall branding shot: 3D metal letters of the mall's name tumble in one by one from the top-left and land on the real sign (1.3 s). Video: `references/r3-3d-letters-fly-in.mov` | `films/airia-3d-letters/` (the user's night video of the same mall) |
| R2 | 2026-12-07 | Two-person product chat (a couple on a sofa, cooking B-roll): the cut always goes to whoever talks, with a big move on every change of speaker. Video: `references/r2-two-person-ad.mp4` | `films/screen-time-talk/` (the user's own two-person reel) |

## Transitions (how one shot becomes the next)

| # | Move | What it looks like | Timing | Code | From |
|---|---|---|---|---|---|
| T1 | Panel drops in behind the presenter | A clip slides down from the top to fill the top ~40 %; the presenter is pushed down at the same time and his cut-out head overlaps the panel's lower edge | 0.45 s ease-out; panel 780 px tall, presenter down 240 px | `split()` with `inAt` | R1 |
| T2 | Panel grows to full screen | The top panel stretches to fill the frame while the presenter blurs out and fades away | 0.34 s ease-in-out; blur to 24 px | `split()` with `outAt` | R1 |
| T3 | Whip slide | The old shot is flung off to the left as the new one slides in from the right, smeared with heavy horizontal motion blur | 0.3 s; blur up to 260 px at mid-point | shot `tin: 'whip'` | R1 |
| T4 | White flash | The screen flashes white on the cut, then fades back | 0.1 s in, 0.3 s out | `tin: 'flash'` | R1 |
| T5 | Defocus punch | The new shot comes in blurred and slightly zoomed, then snaps sharp | 0.22 s; blur 16 px, zoom 7 % | `tin: 'blur'` | R1 |
| T6 | Zoom blur | A stronger version of T5 with a brightness kick, for a new section | 0.28 s; blur 26 px, zoom 16 % | `tin: 'zoomblur'` | R1 |
| T7 | Light-leak burn | A warm orange glow sweeps across the cut | ±0.45 s around the cut | `tin: 'flare'`, `lightLeak()` | R1 |
| T8 | Cut inside the panel | The clip in the top panel changes with a hard cut while the presenter stays | instant | panel function switches clip | R1 |
| T9 | Speaker push | The screen slides sideways to the other person: the old speaker is pushed off one side as the new one comes in from the other, as if the camera swung between them. The new person comes from the side they sit on | 0.18 s ease-in-out; light motion blur, up to 260 px at 4K | `transition('push')` | R2 |
| T10 | Whip landing | The new shot arrives smeared sideways, tilted about 6° and slightly zoomed, then settles sharp, like a fast camera pan stopping on the speaker | 0.28 s ease-out; blur 420 px → 0 at 4K | `transition('land')` | R2 |
| T11 | Crash zoom | The old shot rushes into its centre with zoom blur; the new shot starts tight and tilted and springs back out. For "listen to this" moments and for a wide shot to one speaker | 0.2 s in + 0.3 s out; zoom ×1.6 / ×1.7 | `transition('crash')` | R2 |
| T12 | Colour burn | The old shot glows orange from the top-right corner, turns violet, then the cut is washed pink-white and the new shot fades out of the white. For a new section or the call to action | 0.2 s + 0.32 s | `burn_pre()`, `burn_post()` | R2 |
| T14 | Cut-out transition | The speaker is cut out (U2-Net mask) and stays in front while the next shot slides in behind them; then the cut-out whips off the other side with motion blur | 0.6 s | `transition('cutout')` | R2 v2 |
| T15 | Sticker pop (the user disliked the white outline: never use) | The next person (or the phone in a hand) pops in as a cut-out with a white sticker outline over the blurred, darkened old shot, with a small overshoot; then their own background fades in behind them | 0.55 s | `transition('pop')` | R2 v2 |
| T16 | Circle reveal | The next shot opens from a circle centred on the new speaker's face, with a thin white edge; the old shot drifts in and darkens | 0.45 s | `T_circle()` | R2 v2 |
| T17 | Zoom-through | The old shot zooms into one person's face with zoom blur; the next shot comes in zoomed and settles, cross-faded (smoother than T11, no tilt) | 0.22 s + 0.32 s | `transition('zoom')` | R2 v2 |
| T18 | Blur dissolve | Both shots defocus through each other with a 5 % scale drift: the softest, most cinematic cut | 0.5 s | `T_blurdiss()` | R2 v2 |
| T19 | Light-leak sweep | A warm orange-pink-white band of light sweeps across the cut while the shots cross-fade (for a new section or the ending) | 0.65 s | `leak()` | R2 v2 |
| T13 | Silhouette flash | The new shot's main object (bottle, phone in hand) is shown as a flat white cut-out for a few frames, then the real picture shows through | 0.22 s; mask from `tools/u2netp.onnx` | `subject_mask()` | R2 |
| T20 | Whip pan ★ | A very fast flicked pan: the old shot is flung off sideways as the next comes in, with very heavy horizontal motion blur (700 px); alternate left and right | 0.3 s | `transition('whip')` | R2 (user's pick) |
| T21 | Flash cut ★ | A soft white camera flash on the cut (88 % white at the peak), the next shot fading out of it with a 5 % settle | 0.07 s in, 0.33 s out | `transition('flash')` | R2 (user's pick) |
| T22 | Zoom-out punch ★ | The next shot lands 20 % zoomed in and settles with a small bounce (backOut) and a touch of zoom blur | 0.4 s | `transition('punch')` | R2 (user's pick) |
| T23 | Focus pull | The old shot goes out of focus, the next shot sharpens in, like a lens refocus | 0.6 s | `transition('focus')` | R2 (tried; not picked) |

## Effects (what happens inside a shot)

| # | Move | What it looks like | Timing | Code | From |
|---|---|---|---|---|---|
| E1 | Red ink spread | Red ink blooms from the sore spot and swallows the whole frame; ragged edge with spatter; inside it the picture goes grey and is tinted red | 0.85 s, speeding up | `redInk()` | R1 |
| E2 | Colour drain | A soft white edge wipes left to right and leaves the picture black and white | 0.45 s | `bwWipe()` | R1 |
| E3 | Flip calendar | A white wall calendar with a red header and rings pops in at a corner and flips its months | pop 0.35 s, a page every 0.34 s | `calendar()` | R1 |
| E4 | Typed caption | Big white ALL-CAPS words type on letter by letter; the arriving letter is smaller and fainter. Centred on full shots, top-left inside a panel | 30 letters/s | `caption()` (`align:'left'` for panels) | R1 |
| E5 | Cards drop in | Photo cards with a white label fall from above the frame with motion-blur ghosts and a small bounce; they stack as the list grows | 0.42 s with overshoot | `dropCard()`, `card()` | R1 |
| E6 | Call-out rings | Round white-and-red labels pop out on lines from one point on the body | pop 0.32 s, 0.3 s apart | `callout()` | R1 |
| E7 | Magnifier bubble | A circle pops up showing a close-up of the problem spot, joined to it by a line | pop 0.4 s | shot at 29.6 s in `SHOTS` | R1 |
| E8 | Organs grow | A grey body render; colour spreads outward from the stomach, with a pulsing glow | 1.9 s | shot at 24.44 s in `SHOTS` | R1 |
| E9 | Tablet drop and heal | Yellow arrows rise up the food pipe and acid bubbles; a tablet falls in and splashes; green spreads over everything and the arrows turn green | tablet 0.42 s, splash 0.5 s, green 1.0 s | `stomachHeal()` | R1 |
| E10 | Pulsing glow | A soft red or orange glow throbs over the painful spot | about 1 pulse/s | `glow()` | R1 |
| E11 | Drifting particles and bubbles | Specks or bubbles float through a shot so a still never looks frozen | continuous | `particles()`, `bubbles()`, `chevrons()` | R1 |
| E12 | Headline zoom-out with a hand-drawn circle | Starts tight on a headline, a red pen circle draws round the key words, then pulls back to the whole card | circle 0.55 s, pull-back 0.9 s | `timelineZoom()` | R1 |
| E13 | App screens | Borderless white phone screens slide sideways; a score counts up on a coloured bar; the reasons lift off the blurred screen | slide 0.35 s; count 0.9 s | `phoneScene()` | R1 |
| E14 | Brand and call to action | The brand name rises in; a saffron pill button pops and gently pulses | rise 0.4 s, pop 0.4 s | shot at 49 s, `endCard()` | R1 |
| E15 | Listener cut-away | While one person talks, cut for a moment to the other one listening or reacting; the voice carries on underneath | 0.7–1.5 s | the edit list (video from one shot, sound from another) | R2 |
| E19 | B-roll at the top, people pushed down | A family clip drops in over the empty wall at the top (40–48 % of the frame, framed so the subject is clear, with a long smooth feather over the bottom third (smootherstep), never a hard edge) while the people slide down to make room, so nobody is covered; it lifts away the same way. **The user wants this, not E16.** | 0.45 s in, 0.4 s out | `OVER` with `kind='top'` | R2 v2 |
| E20 | Reframe on every line | Single shots push in a little and switch between medium and tight (×1.17) at each new sentence, eased over 0.3 s, so the talk keeps moving without speeding up | about every 2–4 s | `framing()` | R2 v2 |
| E21 | "Bandra" title lockup | A short bold word on top, a white handwritten word tucked in on the right, a bold line below; Poppins ExtraBold in wine (132, 30, 60) with a thick white outline and a dark shadow, Yellowtail script; small (about 40 % of the width), always in English, placed per shot in empty space: the wall above the heads, or low over the bodies / the empty part of a phone screen; never over a face; pops in, the script writes on | pop 0.3 s, script 0.4 s | `title_layers()`, `draw_title()` | user's own reference (a "Bandra main Girls Shoping Date" reel) |
| E16 | B-roll panel at the bottom | The speaker stays in the top part of the frame and keeps talking while a clip fills the bottom 42 % with a soft 90 px blended edge; clips can change inside it with hard cuts | rises 0.3 s, drops 0.25 s | `OVER` with `kind='split'` | R2 |
| E17 | Three-band stack | Three related clips stacked as horizontal bands, all playing at once | while the line lasts | (planned; not used yet) | R2 |
| E18 | Yellow typed subtitles (the user didn't like them: use E21) | Short key phrases (not the whole transcript) in bright yellow (#FFE414) bold sans with a thin dark outline and soft shadow, typed on letter by letter, centred at 80 % of the height; one or two lines | 32 letters/s; held until the line ends | `CAPS`, `draw_caption()` | R2 |
| E22 | Phone-screen grade | Screen recordings of a phone: the pink cast is taken off the white UI (Lab, a soft mask on the light pink screen), the background lifted to clean white, the text darkened, a little extra saturation and sharpness | every frame of a phone clip | `screen_grade()` | R2 (user's note: screens looked dull) |
| E23 | Transition sounds | Every transition gets a sound made in code: a stereo whoosh that crosses with a whip or slide, a rising whoosh plus a soft low hit into a zoom or punch, a camera click on a flash, an airy swish on a light leak, a click when a phone screen or a B-roll panel lands; peaks just under the voice | per transition | `music.py` | R2 (user's request) |
| E24 | Silence cuts | Every silent gap over 0.25 s is cut to a short natural pause (picture and sound together); a jump inside one shot is hidden with a ×1.13 punch-in | whole film | `audio.py`, `edit.json`, `M()`/`S()` in `render.py` | R2 (user's request: "remove the empty silent spaces") |
| E25 | Ducked music bed | Original music made in code that sits 18 dB under the voices on talking shots, 15 dB under while B-roll plays, and rises to 9 dB under in pauses and at the end (60 ms down, 450 ms up) | whole film | `music.py` | R2 (user's request) |
| E26 | Floating video cards | Clips on rounded cards (soft shadow, no border) fly in one after another from the sides, top and bottom, drift gently over the empty wall, then fly out; the people stay in front (U2-Net cut-out) | about 4 s; staggered 0.1 s | `draw_cards()` | user's references (an "orbit" of cards around the speaker) |
| E27 | Step-by-step screen zoom | A phone screen recording is zoomed (×1.3–2) onto the option being talked about, easing from one step to the next, so the steps read clearly | per screen | `focus()`, `keyed()` | R2 (user's note: "SafeSearch is not clear") | **(v6: no zoom; steady + match cuts instead)**
| E28 | QR cards | The user's QR codes on white rounded cards with a small wine label (HINDI / ENGLISH) spring up from below one after the other, a shine sweeps across each, then they float; still scannable from the frame | to the end | `draw_qr()` | R2 (user's request) |
| E29 | 3D sign letters fly in ★ | On real footage of a sign, only the sign's big letters are painted out (the board and small text stay), then 3D letters that look exactly like the real ones (same face colour, glow and font, sides in the board's colour; **the user's rule: never a different material from the real sign**) fly in one by one, tumbling, from the top-left and land exactly on the real letters, tracked to the moving camera; each landing gives a small blue ping | 0.85 s per letter, 0.11 s apart | `films/airia-3d-letters/code/` (option 1) | R3 |
| E30 | 3D letters drop and bounce | Same set-up as E29, but the letters fall from above with a bounce and a little wobble | 0.8 s per letter, 0.13 s apart | option 2 | R3 (variation) |
| E31 | 3D letters flip up | Same set-up; the letters stand up one by one from lying flat, hinged on their base, with a small overshoot | 0.55 s per letter, 0.14 s apart | option 3 | R3 (variation) |
| E32 | 3D letters fly from the camera | Same set-up; the letters start big right in front of the camera, spinning, and fly back into place on the sign | 0.95 s per letter, 0.1 s apart | option 4 | R3 (variation) |
| E33 | Sign power-on (the user didn't like the swap from silver to lit letters: use only if the flying letters already look like the lit ones) | After the letters land, the sign flickers on (on, off, on) and the real glowing sign with its halo fades in under the 3D letters, which then dissolve into it; sounds: a flash hit plus a sparkle | 0.6 s | `power()` in `render.js`, `comp.py` | R3 |

## Always on

- The presenter is cut out of his background once (`tools/cutout.py`) so panels can pass behind him.
- The presenter never freezes: slow push-in plus a small drift, and a new framing (wide, medium, tight) every time he returns.
- People and objects are real moving clips (free stock is fine); the inside of the body is 3D renders animated in code.
- 5 % film grain and a soft vignette on every frame.
- Sound for each move: whip → fast whoosh, white flash → soft thump, red ink → low burn, calendar → paper flick, card drop → short whoosh, tablet → splash, call-outs → pop, captions → key ticks.
- **Two-person rule (R2):** the picture is always on whoever is talking. Every change of speaker gets a big move (T9 push or T10 landing; T11 crash zoom when going from the wide shot to one person). Phone screens and family clips come in full screen on the exact words they show, entered with T13 or T10.
- R2 sound: push and landing → whoosh, crash zoom → whoosh + low thump, colour burn → airy riser + soft ding, silhouette flash → pop; a soft piano bed ducked about 17 dB under the voices.
- **Sound pack (2026-12-09):** 24 CapCut-style reel sounds made in code, in `sfx/sounds/*.wav` (whooshes, swipe, riser, zoom-in, impact, bass drop, punch, flash hit, pop, bubble, click, notification, ding, sparkle, typing, camera shutter, cash, boing, glitch, record scratch, wrong buzz, correct). Rebuild with `~/lemo-opuscar/.venv/bin/python sfx/make_sfx.py`; listen to them all in `sfx/preview.mp4`. Pick from these for E23 transition sounds; keep the user's R2 notes (big moments only, each one different).
- **The user's notes on R2 v1 (2026-12-07):** no music (she adds her own; keep the original voice untouched); never cover the people with B-roll, so put it at the top (E19); transitions must be smooth and varied, never two of the same in a row, never abrupt (T14–T19 preferred over T9–T13); fast-paced but cinematic, without speeding up the footage (E20); text smaller, like her "Bandra" reference (E21), in colours from the clothes and the set.
- **Titles (user's notes, 2026-12-07):** wine with a white outline (her pick of 4 colour options); English only; small; never cover a face, so place each title in the empty space of its shot (E21).
- **The user's notes on R2 v3 (2026-12-07):** no on-screen titles (she adds her own text); no white outlines around people or phones (T15) and no spin; favourite transitions are T20 whip pan, T21 flash cut, T22 zoom-out punch and slide up, mixed so neighbours differ, with a light leak (T19) for a new section; the B-roll panel must show clearly what it's about (the homework) with a smooth feather; grade phone screens (E22); music is welcome when ducked properly (E25); add transition sounds (E23); cut the silences (E24); send a low-res preview before the 4K.
- **The user's notes on R2 v4 (2026-12-07):** sound effects only at the big moments, each one different, none on B-roll panels; keep the action between lines for continuity (her handing the phone, then turning) instead of cutting every silence; a 1.1x speed-up is fine; phone screens must be zoomed onto what is being said.
- **The user's notes on R2 v5–v6, final (2026-12-07):** no zoom jolts or punch-ins inside a two-person conversation shot; one move at a time (a top panel leaves together with the picture in a single slide-up, never panel-out then transition); no floating video cards (E26) and no cut-out transition (its trail reads as a ghost); a B-roll clip that gets cut off in the top panel goes full screen instead; phone recordings at their normal distance, never zoomed in (replaces E27's zoom), held steady and lined up so the steps match-cut, played continuously at about natural speed: no freezes, no fast-forward, and the tap lands on the words; QR codes only on the line that asks to scan them, with the last frame held about 3 s; every voice levelled to the same loudness phrase by phrase (audio.py `level()`); no music in the film (deliver the music as a separate MP3); a few more sounds on fast whips and punches, each different; normal speed (1.1x and 1.08x were too fast).
