# Reel Moves — the move list

Every transition and effect this style has learned, one row each. **This file grows:** when the user brings a new reference video, study its editing, add the new moves at the end of the right table with the next number and the reference they came from, and note any changed timing on an existing move instead of adding a duplicate.

Code: functions in `films/doctor-explainer-demo/film.js` (copy them into the new film). Timings are at 30 fps on a 1080×1920 canvas.

## References

| # | Date | Reference | Demo film |
|---|---|---|---|
| R1 | 2026-12-06 | Hindi gut-health ad: doctor to camera, split-screen B-roll, 3D organs, symptom cards, app screens | `films/doctor-explainer-demo/` |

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

## Always on

- The presenter is cut out of his background once (`tools/cutout.py`) so panels can pass behind him.
- The presenter never freezes: slow push-in plus a small drift, and a new framing (wide, medium, tight) every time he returns.
- People and objects are real moving clips (free stock is fine); the inside of the body is 3D renders animated in code.
- 5 % film grain and a soft vignette on every frame.
- Sound for each move: whip → fast whoosh, white flash → soft thump, red ink → low burn, calendar → paper flick, card drop → short whoosh, tablet → splash, call-outs → pop, captions → key ticks.
