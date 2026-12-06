# Doctor Explainer Reel (医生讲解短视频) — Style Prompt

> A vertical 9:16 talking-head explainer for Instagram Reels and YouTube Shorts: an expert speaks to camera, and every phrase is illustrated by a cut-in (lifestyle B-roll, a glossy 3D medical render, a symptom card, a phone screen) under big typed captions. It sells a problem → hidden cause → simple test → product → call to action.
> References (grammar only): Indian D2C health and wellness ads on Reels, 2024–26. Take the pacing and the split-screen grammar; never copy a brand, its people, its app or its claims.

## 1. Essence, and what it is not

- **One trusted face is the spine.** A presenter in a warm, dressed set (deep green wall, framed traditional painting, soft key light) returns between every illustration, so the viewer always comes back to "the doctor".
- **The split screen.** B-roll fills the top ~40 % of the frame while the presenter keeps talking in the lower part. It is the default way to illustrate a line without leaving the face.
- **A cut on every phrase.** Nothing holds more than ~4 s; shots change on the voiceover's pauses.
- **Typed captions.** Short ALL-CAPS phrases in a heavy condensed face appear letter by letter, white with a soft dark shadow, never full subtitles.
- **Glossy inside-the-body renders** explain the cause: organs, acid, bacteria, glowing x-ray overlays.

It is not a news package (no anchor desk, lower thirds or tickers), not a whiteboard explainer (no drawn diagrams) and not a testimonial (the presenter is an expert, not a customer).

## 2. Materials & rendering

Photoreal stills or clips (AI-generated or shot) composited in code on a 1080×1920 canvas. Every still moves: slow push-ins (×1.0 → ×1.15 over the shot), a small handheld drift on the presenter, and a different framing (wide, medium, tight on the face) on each return. Grade: warm, slightly contrasty; a faint overlay grain (~5 %) and a soft vignette on every frame, in screen space. Card and phone scenes sit on a charcoal "chalk slate" ground with faint smudges.

## 3. Colour logic

Natural, warm skin and interiors as the neutral world. Two signalling treatments only: **grey** (the problem dragging on; colour drains out with a wipe) and **red** (pain; a red multiply tint torn down over the image). Renders carry the "danger" orange/red; relief turns them mint green. The brand gets one dark accent (deep green or brown) and one warm highlight (saffron) used only on UI and the call-to-action button. Example: green #1f4d3f, saffron #e8a33d, cream #f4efe7.

## 4. Type & subtitles

- **Captions:** Anton (OFL), 100–135 px on 1080 wide, ALL CAPS, 1–2 lines, max ~16 characters a line, white, shadow blur ~22 px; typed at ~30 characters a second, the arriving letter smaller and fainter. On split shots they sit inside the top panel; on full shots in the lower middle, above the bottom 15 %.
- **Labels on renders:** Inter 800, sentence case ("Gut lining / Inflammation"), for the medical term.
- **Cards and UI:** Inter 400–800; card labels in Anton inside white pills.
- Captions are the key phrase of the line, not a transcript. Hold each until the next cut (≥ 1.8 s).

## 5. Motion quality

30 fps. Ease-in-out for push-ins, a back-out overshoot for things that pop (cards, call-outs, the CTA), ease-out for slides. Captions type, never fade in. Things leave by the cut, not by animating out. The presenter never freezes: always a slow zoom plus drift.

## 6. Camera grammar

| Move | What it expresses | Can serve |
|---|---|---|
| Split screen (B-roll top, presenter below) | the expert pointing at an example while talking | a habit, a symptom, a wrong fix |
| Punch-in to a tighter framing on the presenter | emphasis, "listen to this" | the mistake, the key question |
| Full-screen render with slow push | the hidden inside | a cause, a mechanism |
| Locked slate with cards popping in | a list | symptoms, options, ingredients |
| Phone screens sliding left | a simple step-by-step | a quiz, a booking, a score |

Transitions: hard cut, defocus punch (blur 16 px → 0 with a 7 % zoom over 0.22 s), stronger zoom-blur with a flash for a new section, a warm light-leak burn when returning to the presenter for the turn to the solution. No wipes, spins or 3D page turns.

## 7. Sound palette

A clear, warm voiceover in the viewer's language (Hindi or Hinglish here) on top, music ducked well under it (gaps about 6–8 dB below speech, −14 LUFS overall). Music: soft detuned pads in a minor turn plus a low heartbeat for the problem; a brighter major turn with plucks and a light kick once the solution starts. Effects: a whoosh on every blur cut, a low burn under light leaks, a pop for each card or call-out, keyboard ticks while captions type, UI clicks and a soft ding when a result appears.

## 8. Native moves

- **Colour drain.** A white line wipes across and leaves the image grey, then a second caption lands ("…STILL NO RELIEF"). *Fits content like:* months of a problem; a habit that stopped working; "before".
- **Red tear.** A torn red tint rips down the B-roll on the word for pain. *Fits content like:* a symptom flare; a warning; a cost.
- **Call-out ring.** White rings with red borders pop around a person and connect to one point with dashed lines. *Fits content like:* symptoms; what a product targets; parts of a routine.
- **Card stack on slate.** Photo cards with white pill labels pop in one by one, slightly rotated. *Fits content like:* a symptom list; three causes; ingredients.
- **Score reveal.** A phone screen counts up a score on a coloured bar, then the reasons lift off the blurred phone. *Fits content like:* a health quiz; a skin test; a finance check-up.
- **Inside-out render.** A full-screen 3D organ goes from angry orange to cool green. *Fits content like:* healing; a before-and-after inside the body; how an ingredient works.

## 9. Pitfalls of the medium

- Wide (16:9) pictures cropped to full 9:16 go soft: generate B-roll in 9:16 for full-screen shots, or use 16:9 only in the top split panel.
- A still presenter can feel dead: never hold the same framing twice in a row; change framing at every return, keep the drift.
- Captions crossing faces or the stomach area: put them in the empty part of the frame, move the focal point if needed.
- Medical claims: keep numbers and promises out unless the brand can prove them; add a small disclaimer on the end card.

## 10. Engine

All in the demo source (`films/doctor-explainer-demo/` in this repo): `film.js` draws frame t on a canvas: `presenter()`, `panel()` (split screen), `caption()` (typed caption), `cover()` (cropping with a focal point), `lightLeak()`, `tornPath()`, and the `SHOTS` list, one entry per shot with its in-transition. `phoneScene()` and `timelineCard()` draw UI in code. `render.js` renders stills or the whole film with Playwright and ffmpeg; `mix.py` synthesises music and effects from `out/cues.json` and ducks them under the voice. To make a new film: swap the images in `assets/`, the voice file, and rewrite `SHOTS` against the new voice timings.

## 11. Variation space

Each film chooses the topic, presenter, set, brand colours, the order of beats and how many illustrations each beat gets.
- **Structures:** myth → truth → three tips; one patient's story → cause → test → kit; a checklist countdown (5 signs you…).
- **Openings:** a cold symptom close-up; the presenter asking a direct question; a bold statistic typed on a black slate.
- **Endings:** a CTA button over the presenter; a phone screen with a booking slot; the presenter's one-line takeaway with the brand wordmark.

---

How our demo was made: [DEMO.md](DEMO.md).
