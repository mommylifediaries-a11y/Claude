# AIRIA: 3D letters on the night video

The user's night video of the AIRIA mall sign (`IMG_4182`), with the 3D letter effect from her reference (R3 in Reel Moves).

- `airia-3d-options.mp4`: all four options one after another (first 4.5 s of the video each).
- `options/option-1.mp4` … `option-4.mp4`: each option on its own.
  1. Tumble fly-in (like the reference), 2. Drop and bounce, 3. Flip up, 4. Fly from the camera.

How it is made (`code/`): `track.py` tracks the handheld camera (SIFT homography to frame 1, about 1 px error); `fit.py`/`fit3.py` fit a 3D camera to the sign (Jost font, f = 1600 px, width 0.7); `plate.py` paints out the sign and its glow; `index.html` + `render.js` render the letters with three.js in headless Chromium; `comp.py` composites them with motion blur, glow and the power-on; `mix.py` adds sounds from `my-styles/reel-moves/sfx/sounds` over the untouched original sound. Scripts use a scratch folder for frames; change `S` at the top to rerun.

## Close-up video (686A1248, 2026-12-13)

`closeup/airia-closeup-option-1.mp4` … `-4.mp4`: the same four options on the user's closer night shot of the sign, full length (15.7 s, 25 fps). Here the sign box goes dark (unlit) before the letters arrive. Scripts in `code/closeup/` (same pipeline, f = 1600 px, width 0.85, 5 motion-blur samples per frame).
