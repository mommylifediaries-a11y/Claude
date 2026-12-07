# Reel Moves — demo 1 (Doctor Explainer)

One example among many. Don't reuse its story, arc, shots, props or timings.

**Film:** a 74 s Hindi ad for a made-up gut-health brand, "Udar Care", presented by a made-up doctor. Source, script and render: `films/doctor-explainer-demo/` in this repo (`SCRIPT.md` has the voiceover line by line).

**Story:** a man takes acidity tablets for eight months, still burns and bloats → the doctor explains the trouble is inside (gut lining, bacteria, enzymes) → symptom cards → free gut test on a phone with a score → personal Ayurvedic kit → "feel lighter week by week" timeline → call to action.

**Shots:** 26 shots, 0.5–7.5 s each, cut on the voiceover's pauses (timed with Whisper word timestamps). Panels slide in behind the cut-out doctor at 0.1 and 16.9 s; the first grows to full screen at 3.8 s (flip calendar, colour drain); red ink at 7.8 s; whips and white flashes between sections; organ renders and cause shots 24–41 s interleaved with dropping cards; phone screens 50.6–56.8 s; tablet drop 61.4 s; end card from 69.7 s.

**Pictures and clips:** (in this demo only; ElevenLabs is now used for voice only, so make pictures another way) renders and the doctor made with ElevenLabs image models (gpt-image-2.5-sunburst, gpt-image-2 for the kit). Eight moving clips (eating, tablets, man on a sofa, belly, pills, hand on stomach, bacteria, woman in pain) are free Mixkit stock, trimmed in `clips/`. The doctor is a still (no lip-sync video), cut out with BiRefNet so panels pass behind him, and kept alive with push-ins, drift and changing framings.

**Voice:** ElevenLabs v4, voice "Rajeev - Smooth and Convincing", one 72.6 s take.

**Palette:** green #1f4d3f, saffron #e8a33d, cream #f4efe7, pain red #d8342a.

**Score:** synthesised in `mix.py`: Am–F–C–G pads with a low heartbeat to 29 s, then Cmaj7–G–Am–F with plucks and a light kick from 45 s; music ducked under the voice, −14 LUFS.

**Build:** `sh films/doctor-explainer-demo/build.sh`.
