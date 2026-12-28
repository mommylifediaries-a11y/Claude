# cutout-reel: "27 things to do before 2027"
Paper cut-out reel (R26 look), 100 s, 1080x1920, Remotion. v3: her own photo cut-out stands in the middle of every scene (`src/me.jsx`, poses in `public/me/`, made with `tools/` from her earlier videos). The empty circle for her video (`Frame` in `src/Reel.jsx`) is kept but not shown; her talking video, cut out, can take the cut-out's place.
Voice: ElevenLabs guide voice (`audio/voice-raw.mp3`; tightened: `voice.wav`), replace with hers and re-time the scenes. Words come from another creator's reel (DhA2lqxuv4T).
Build: `npm i`, `python3 sfx.py` (sound mix), `node render.mjs OUT.mp4 0.5` (low-res; scale 1 = full HD, 2 = 4K).
Pictures: props from Poly Haven (CC0), hands and photos from StockSnap (CC0), her stills from the sugar-test reel, the rest drawn in code.
