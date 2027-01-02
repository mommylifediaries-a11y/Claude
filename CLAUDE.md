# Working in this repo

This repo holds the user's video work: storyboards and reels (`storyboards/`) and films made with the lemo-opuscar plugin (`films/`). The user is not technical: keep replies short and plain, and never ask them to install or save anything themselves.

**She does not read Hindi script fluently** (her words, 2 Jan 2027). Write scripts, hooks, options and replies to her in English letters: simple English, or spoken Hindi typed the WhatsApp way ("Bacche ne remote kyun uthaya"), never Devanagari, even when her own message arrives in Devanagari. Text inside a finished video keeps whatever script that video asks for.

## Tools are installed by the cloud environment

The Default environment's setup script installs ffmpeg 7 (`/usr/local/bin`), the `lemo-opuscar@lemolab` plugin, its style library in `~/lemo-opuscar`, and the core and music packages. If any of it is missing, install it yourself without asking:

```sh
claude plugin marketplace add lemomo-ai/lemo-opuscar
claude plugin install lemo-opuscar@lemolab
S=$(find ~/.claude/plugins -path '*lemo-opuscar/scripts/setup.sh' | head -1)
(cd ~ && sh "$S" && sh "$S" deps music)
```

ffmpeg 7: the static build from `https://johnvansickle.com/ffmpeg/releases/ffmpeg-release-amd64-static.tar.xz`, `ffmpeg` and `ffprobe` copied to `/usr/local/bin`. The system ffmpeg is 6.1, too old for lemo-opuscar's `mux.sh`. For Hindi voiceovers use the ElevenLabs connector.

## Extra video tools (installed 2026-12-13)

They install by themselves in the background at every session start (`.claude/hooks/session-start.sh`). Before using one, run `sh tools/install-video-tools.sh`: it waits for that install, retries what failed and prints what is ready (`--check` only looks; logs in `~/tools/logs/`). No asking needed. **When the user adds a new tool, add it to that script** (`has_x`, `do_x` and the `ALL` list) and to this list:

- **HyperFrames** (`hyperframes` CLI + `hyperframes@hyperframes` plugin): HTML-to-video motion graphics, titles, transitions; `hyperframes transcribe` for rough cuts from speech, `beats` for music timing. Bundled free sound effects (whoosh, riser, impact, pop, chime…) in the plugin's `skills/media-use/audio/assets/sfx/`. Never use its paid HeyGen media generation.
- **MMAudio** (`~/tools/MMAudio`, Python venv `.venv`): makes sound effects from a video clip or a text prompt, free and local. CPU only here, so keep clips short: `.venv/bin/python demo.py --variant large_44k_v2 --video clip.mp4 --prompt "..." --output out/`.
- **motion-graphics** skill (`.claude/skills/motion-graphics`): picks which motion-graphics tool fits a job.
- **OpenScreen** plugin: screen-recording demo skills. Its desktop app cannot run in the cloud, so it is only useful for its sound/motion advice.
- **auto-editor** (cuts silences), **GSAP** (`~/tools/gsap`), **Blender** (`blender`, 3D), **Real-ESRGAN** (`~/tools/realesrgan`, upscaling on CPU, slow: keep it to stills or short clips) and **Remotion** (`films/gritzo-spread-reel/remotion/`) are also installed by `tools/install-video-tools.sh` (added 2026-12-21). Speech-to-text: `hyperframes transcribe` (whisper; `-m large-v3 -l hi` for Hindi).
- **RVM** (Robust Video Matting, `~/tools/rvm`, added 2026-12-23): a steady person matte with clean hair; use it through `films/sugar-test-reel/rvm.py` for anything placed behind people.
- **rembg** (`~/tools/rembg/.venv/bin/python`, model `birefnet-general-lite`, added 2026-12-27): cuts any object or hand out of a photo; run one at a time, it needs a lot of memory. Free ready-cut props with no background: Poly Haven (CC0, `https://cdn.polyhaven.com/asset_img/primary/<name>.png?height=800`, names from `https://api.polyhaven.com/assets?t=models`).
- **whisper** (`~/tools/whisper/.venv/bin/python`, faster-whisper `large-v3-turbo`, added 2027-01-02): writes out Hindi and English speech; Give mixed Hindi and English `language="hi"`, or it gets translated.
- **librosa** (`~/tools/librosa/.venv/bin/python`, added 2026-12-22): finds the beats in a music track so cuts land on them.
- **Voice cleaner** (`~/tools/librosa/.venv/bin/python tools/voice-cleaner/clean.py IN OUT.m4a`): removes hum and noise from a recorded voice, evens its level and sets loudness. Free, on this machine.
- **video-shotcraft** (`~/tools/video-shotcraft`, linked as a skill, added 2026-12-22): 124 ready shot recipes (`references/shots/`) and a promo template in Remotion. Its guide is in Chinese; take single shots from it for reels and keep the user's own style and text rules over its defaults.
- **onetake** (`~/tools/onetake`, linked as a skill, added 2026-12-25): motion films in one continuous shot, built in code. Run its scripts with `~/tools/onetake/.venv/bin/python`, not `python3`. **Free for noncommercial use only**: never use it for brand or paid work (that needs onetake Pro, $79) and say so if asked.
- **collage** (`~/tools/collage-skill`, linked as a skill, MIT, added 2026-12-25): paper cut-out b-roll timed to a voiceover, vertical or 16:9, free pictures from Wikimedia. Cut pieces out with `tools/cutout.mjs` or `hyperframes remove-background` (its `lift` tool is Mac only). Her text rules win over its paper cards and tags.
- Free b-roll: `pixabay.com` is reachable from the cloud; Pexels is not.
- **AI video transition prompts** (`~/tools/ai-video-transition-prompts`, added 2026-12-14): a reference library of 25 transitions in 6 groups (shape/action/colour/direction match, contrast, occlusion and pass-through, eye-line, whip/speed ramp/flash/focus, cause-and-effect and metaphor), with Chinese prompts in `README.md` and example clips in `assets/videos/`. The prompts are written for AI video generators: use them only as ideas and build each transition in code (never generate video with ElevenLabs). All rights reserved by AI Yin Xiaowai; don't copy its text or clips into the repo or films.

## Every reference: pick the tools yourself (her rule, 25 Dec 2026)

- Whenever she sends a reference video, picture or link, check it against **all** the tools above without being asked, and use the ones that fit. She should never have to name a tool. Tell her in one short line which you chose and why.
- Paper cut-outs, torn paper, magazine letters, old engravings, Vox look → **collage**. One continuous shot where each scene grows out of the last → **onetake** (personal videos only; for brand work build the same feel with HyperFrames, GSAP or Remotion, without onetake's code). Other looks → the tool in the list that fits, or none.
- **Never remove a tool** from `tools/install-video-tools.sh` or this list unless she asks. If one is missing or fails, repair it yourself before starting the work.

## ElevenLabs: voice only (the user's strict rule)

Use the ElevenLabs connector **only to generate voice** (voiceovers, speech). Never use it for pictures, video clips, music, sound effects, lip-sync or anything else, even if a style note, an older film or a script suggests it. Make pictures, motion, music and effects for free in code instead. Older films in this repo used ElevenLabs for images and video; do not repeat that.

Exception she made herself (31 Dec 2026): she asked for ElevenLabs music for the hospital 2026 recap. Use it for music again only when she asks for it in that video.

## Reel Moves: the user's growing editing style

The user's main editing style is **Reel Moves** (`my-styles/reel-moves/`). When the user gives a new reference video to copy, study its transitions and effects, then add each new one to `my-styles/reel-moves/MOVES.md` with the next number and a new reference row, and build it in code. Use the moves in the list for the user's future videos unless they ask otherwise. **Read MOVES.md before planning or editing any video**, and save the reference video itself in `my-styles/reel-moves/references/` in the same session, written up in the same commit. When the user says "like that reel", find it in the References table.

## Reel Radar: her app for finding reels to recreate (1 Jan 2027)

- Private page https://claude.ai/artifact/MCe4YvLwWecCH5gusBTPRc (slug `a396cb61-509d-4397-b56a-2a5af668a11b`), source in `apps/reel-radar/`. It replaces Reel Saathi.
- **What a reel really says** (2 Jan 2027): feeds carry no video, so the words come from her. When she sends a reel's screen recording in chat, write out its speech (`hyperframes transcribe -m large-v3 -l hi`), find the reel in the app, and save `words/<reelId>` = `{text, at}` in the artifact database (she then taps "Read these words"). Scripts give 5 openings to pick from (`choices/<id>.out.hooks`, `pick`).
- **Hooks must make people curious** (her words, 2 Jan 2027: the first ones were "not well researched, no curiosity"). The app now studies its own winners and flops (`proof`), follows `CRAFT` in `index.html`, writes 12 openings and keeps the best 5 (asked one per line, never as one long JSON: that got cut short and failed on her phone), then writes the script for the one she picks (`scriptFor`). Use the same rules for any hook written for her anywhere: an open question with a clear shape, one odd concrete detail, about her day, clear on first hearing; never a tip, a lesson, "3 easy steps" or an obvious question; always true. Background reading: `vyralcontent/content-skills` on GitHub (MIT).
- **Scripts must teach, and follow the reel she picked** (her words, 2 Jan 2027; for every category, not only parenting): keep the picked reel's context and ALL of its useful information, say it in a catchier way, and add 2 or 3 researched facts or ways of our own. Never a story or a half version with one tip. Hooks may be catchy; the script gives value: the real reason, then each way with what to do, when and what to say, then what to do when it goes wrong. Her own page is a **parenting life coach page**. The app does it in three asks (`research` with web search, write, strict check), and she changes a script with her own comments there (`change`, kept in `out.notes`; `out.before` is the version before). Use the same steps for any script written for her in chat.
- **YouTube channels** (2 Jan 2027): she also sends `feeeed.nateparrott.com/recs/…` lists of YouTube channels. YouTube's own feeds give real views and likes for free, so Outliers works there at once. `add_youtube.py OUTDIR LINK` collects them, write a notes file, `build_feed.py` makes the `days/` and `packs/` files and adds to `stats/youtube.json`; add the channels to `config/feeds` with `kind:"youtube"`. Views live in `stats/youtube`, renewed by the refresh task.
- **No warning marks on health reels** (her words, 2 Jan 2027: "No need to mark"): describe what the creator says, neutrally, without "unproven" or "see a doctor" notes in the app.
- **Transcripts**: YouTube's video pages refuse the cloud with a robot check (tried 2 Jan 2027) and Instagram asks for a login, so do not fetch video or captions from either. Words come from her recordings, pasted text, or a connector she adds.
- **Transcribe only the reels she picks** (her words, 2 Jan 2027): never in bulk, only reels marked Yes (`choices/<id>.v == "yes"`) that have no `words/<id>` yet, and free only. Instagram: `python3 apps/reel-radar/reels.py words ID...` (Apify's free $5 a month brings the sound, whisper in `~/tools/whisper` writes the words here; the script stops at the free amount). Save `words/<id>.json` to the database `words/<id>`; leave out reels that only play a song. YouTube picks: no free route yet (Google's Gemini free key, or her screen recording). No vidIQ credits, no Instaloader or Instagram login. `reels.py views ID...` brings real views for new reels.
- **New Narro feed or category**: add it to the artifact database document `config/feeds` (what the daily task reads) and to `apps/reel-radar/feeds.json`, then load its reels the same way as `days/<date>-<category>` and `packs/`. A new category also goes in `ORDER` in `index.html`.
- The scheduled task "Reel Radar refresh" (`trig_018R7H8LWoq1HNLGf6pSTiDg`, 9:41 am and 6:41 pm IST) adds the new reels; the Refresh button in the app fires the same task and it reports in the database document `refresh/status`. A second task, "Reel Radar views check" (9:56 am and 6:56 pm), runs `reels.py`: words for new Yes picks, views for new reels. Packs and `days` documents carry date and time in their names: never reuse a name. Never touch the `choices` collection: those are her own answers.
- Narro gives no views or likes; they come from Apify (2 Jan 2027). Reading Instagram's pages directly was refused after 29 posts: do not try it again. Numbers go in the database document `stats/latest` as `{at, items:{id:{views,likes,comments,prevViews}}}`; the page works out each creator's normal itself.

## Keep every film in the repo

The cloud container is wiped when a session ends; only what is pushed survives.

- Make each film's project folder `films/<name>/` in this repo (lowercase, digits, hyphens), never elsewhere.
- The user's own lemo-opuscar styles live in `my-styles/` in this repo. Before using or saving a style, link it once: `[ -L ~/lemo-my-styles ] || { [ -d ~/lemo-my-styles ] && cp -rn ~/lemo-my-styles/. my-styles/ && rm -rf ~/lemo-my-styles; ln -s "$PWD/my-styles" ~/lemo-my-styles; }`
- Intermediate renders (`out/`, frames, caches, `node_modules/`, `.venv/`) are git-ignored; commit the source, `<name>.mp4`, `poster.jpg`, `.srt` files and voiceover audio. Keep each file under 100 MB.
- **Commit and push without being asked** whenever a film is delivered, a storyboard or style is saved, or the user approves a change: push the session branch, then fast-forward the repository's default branch (`git remote show origin` names it) to the same commit, so the next session starts with it. The user has given standing permission for both pushes. If the default branch has moved on, merge it into the session branch first, then push both; never force-push.

## Delivering heavy renders (4K)

- The chat takes files up to 400 MB (SendUserFile), and that is the reliable way: it downloads straight from the chat. Make every 4K final fit: high quality (CRF 12–14) with a bitrate cap of about 3000 Mbit ÷ length in seconds (a 68 s reel: `maxrate 44M`, bufsize twice that), so the file lands near 380 MB with no visible loss.
- Google Drive's connector cannot carry videos (only small files through the chat). gofile.io uploads can be refused from the cloud; she approves those herself when asked. Never give her a "4K" made by enlarging the full-HD file: render 4K from the original footage.
- Long renders stop if the session goes quiet: keep watching the render in the same turn until it is delivered.

## Her text rules (every video, said 22 Dec 2026: "इसको लिख लो, बांध लो")

- **Never a box, grey/dark band or card behind text or captions.** Text stands on the picture by itself.
- **Text never touches a head.** It goes either fully above the head with clear space, or behind the head (person mask). Never sitting on or stuck to the head.
- **No captions over a phone screen or phone close-up** unless truly needed.
- Nothing on faces; keep everything inside the Instagram safe area.
- She wants the full video to review, not bits and samples.
- Exception she set (22 Dec 2026): the brand's green pill behind "iD Fresh" is wanted; keep it.

## Her editing rules (learned on the iD Fresh reel, 22 Dec 2026)

- Follow her script and shot order; every shot on its word, never drifting. Add no pauses to her voice.
- No colour grading, no grain, no music unless she asks. Zooms tiny (3% at most) unless she asks for a reframe.
- Shaky shots: steady them gently but keep the natural handheld drift; never freeze the movement.
- Sound effects: no sound for things that make none (batter). Similar moments share a sound; others alternate 2–4 variants; never the same sound twice in a row; every sound lands exactly on a cut, word or action.
- Check every shot for blur against her original. Upscale soft clips with Real-ESRGAN general-x4v3 (natural); x4plus looks plastic.
- Check the whole video frame by frame before sending (every cut, captions, speeds, word sync, audio): she expects every mistake found, not one.
- **Anything placed behind people** (her rule, 23 Dec 2026): use the steady RVM matte (`films/sugar-test-reel/rvm.py`, model in `~/tools/rvm`), not U2-Net. Before sending, check every frame at full size where it meets a person: no hair cut off, nothing showing through clothes or hands, no flicker coming and going between frames. If it cannot be made clean, put the picture somewhere it does not go behind anyone.
- **Cut-out and graphic scenes** (her rule, 28 Dec 2026): never the same entrance and exit over and over. Keep most pieces already on screen and gently alive (hanging, swinging, floating), and give every scene its own kind of movement (MOVES.md E164). **Her own photo cut-out stands in the middle of every scene and the story goes round her** (E165; 22 ready cut-out poses of her in `films/cutout-reel/public/me/`).
- **Never crop her photos** (her rule, 30 Dec 2026): every photo shows in full, edge to edge; the card or frame takes the photo's own shape. No cover-fit, no trimming heads, hands or sides. Crop only a photo she asks to crop.
- **Headings** (30 Dec 2026): offer her 2-3 heading options before putting a new heading on a video. No full stops at the end of headings or captions.
- **Use the original video, not stills** (30 Dec 2026): where her source has moving footage, play that footage. Highlight or cut out a person only when she asks. Brand work stays professional: no cartoon animation.
- **Instagram safe space on every slide** (31 Dec 2026, asked twice): keep all text and frames between about y 250 and 1570, 60 px from the sides; make frames as big as that allows, never bigger.
- **Sound effects sparingly** (31 Dec 2026): the same kind of whoosh or pop on every slide disturbs her. A handful per film, each different, under the music.
- **Festive endings need a real celebration**: fireworks, confetti, lights, in code.
- She is impatient: give honest, conservative ready times in IST.
