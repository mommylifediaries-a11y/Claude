# Doctor Explainer Reel — demo

One example among many. Don't reuse its story, arc, shots, props or timings.

**Film:** a 74 s Hindi ad for a made-up gut-health brand, "Udar Care", presented by a made-up doctor. Source, script and render: `films/doctor-explainer-demo/` in this repo (`SCRIPT.md` has the voiceover line by line).

**Story:** a man takes acidity tablets for eight months, still burns and bloats → the doctor explains the trouble is inside (gut lining, bacteria, enzymes) → symptom cards → free gut test on a phone with a score → personal Ayurvedic kit → "feel lighter week by week" timeline → call to action.

**Shots:** 23 shots, 1.1–6.2 s each, cut on the voiceover's pauses (timed with Whisper word timestamps). Split screens at 0, 1.9, 7.1, 16.9 and 21.3 s; full-screen renders 24–41 s; card stack 41–45 s; phone screens 50.6–56.8 s; end card from 69.7 s.

**Pictures:** (in this old demo only; ElevenLabs is now used for voice only, so make pictures another way) made with ElevenLabs image models (gpt-image-2.5-sunburst, gpt-image-2 for the kit with readable text). The doctor is a still (no lip-sync video was made), kept alive with push-ins, drift and changing framings. Most B-roll came out 16:9; next time generate full-screen shots in 9:16.

**Voice:** ElevenLabs v4, voice "Rajeev - Smooth and Convincing", one 72.6 s take.

**Palette:** green #1f4d3f, saffron #e8a33d, cream #f4efe7, pain red #d8342a.

**Score:** synthesised in `mix.py`: Am–F–C–G pads with a low heartbeat to 29 s, then Cmaj7–G–Am–F with plucks and a light kick from 45 s; music ducked under the voice, −14 LUFS.

**Build:** `sh films/doctor-explainer-demo/build.sh`.
