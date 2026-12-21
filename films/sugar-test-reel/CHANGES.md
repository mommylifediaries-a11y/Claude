# SugarFit reel: the user's change list

## v3 (notes from 2026-12-21, given one by one; build when she says the list is done)

1. Opening: do NOT start on the Sachin clip. Start on Gagan looking at his phone (her two-shot from 0.0 s).
   The Sachin clip (`raw/IMG_1885.mov`) comes in only when he says "Sachin ke arm pe kya hai"
   ("Sachin" at 1.26 s; "ke haath/arm" 2.28-2.67 s), not before. (Her line: he says "Arre Avni, ye dekho, Sachin ke arm pe kya hai".)
   - Her name is **Avni** (the speech model heard "अम्मी"): first caption becomes "Avni, look at this!".
2. At "Show me?" (4.02 s) she takes the phone: stay on the two of them, nothing over it.
   The phone screen comes in only on the word "SugarFit" in "ye to SugarFit hai" (6.18 s), and shows a screen where
   the SugarFit name is clearly readable. The Sachin page from 4.70 s is removed from the start.
   - She may send a new screenshot for this; use hers if it comes.
   - Otherwise, from her recordings: the sugar.fit page that has just opened (`raw/screen-site-doctors.mp4` at about 8.6 s:
     only the URL and the sugar.fit logo on white), zoomed in on the phone so the logo is big.
3. Her verdict on v2's graphics: the award (gold trophy + plate) and the 2027 with confetti look childish ("kiddish"),
   not aesthetic reel editing. She is sending screenshots of what she doesn't like. She wants IDEAS first: other,
   more aesthetic ways to show these elements, before anything is built. No confetti, no cartoon-like 3D objects.

4. Award name from her photo: **Times Network HealthVerse Awards 2026**, presented by JP Nadda. Real photo saved as `raw/award-photo.jpg`; use it in the award moment.
5. Text must read clearly: no white text straight on the light wall. Put words on frosted glass (dark text on light glass, or white text on smoked glass) or on a darkened background.
6. Wanted style: glass / transparent slides, mirror reflections, floating cards (round 2 ideas G1–G6 in `glass-ideas-sheet.jpg`, made after HyperFrames registry blocks liquid-glass-widgets, drift-hold, camera-rig-depth-stack, yt-vertical-fill, number-wheel, caption-parallax-layers).
7. "25 kgs in 4 months": a real bathroom scale (platform, foot pads, rolling number window), on the empty wall above their heads, with "−25 kg / in 4 months" beside it. Never on the body.
8. "Monday diet plan never reaches Monday": the calendar flips Thursday → Friday → Saturday → Sunday, Sunday tries to turn and falls back; Monday never comes. Gagan is cut out so the calendar sits on the wall behind his head.
9. Award: the real JP Nadda photo flips onto the wall in 3D (white photo border, light sweep, gentle float), heads in front; on "awarded" a solid purple panel unfolds: "TIMES NETWORK / HealthVerse / Awards 2026"; on "JP Nadda" it turns to "PRESENTED BY / Union Minister / JP Nadda". Caption says "Times Network HealthVerse Awards 2026". Sample: award-sample-low.mp4.
10. All words on the wall go on solid purple pills (24x7 words, orbit labels); the orbit icons move above Gagan's head, never across his face.
11. 2027: a purple panel flips in on the wall above their heads, "2027" with the last digit rolling 6 → 7 and "NEW YEAR, NEW ME"; heads in front. No confetti.
12. Her rule: no purple slides/pills/panels (robotic). Use the effects from her references R14/R15 instead: award = headline wall of newspaper clippings with the real photo (E68); 24x7 = backdrop word (E67); 2027 = flip-clock countdown (E69). All behind the people.
13. Captions in her R16 "hierarchy" style: white sans words + one gold italic serif key word, word by word (E79).

## v4: her reference pack's real effects
Effects now come from @vibha.in.progress's pack (`vendor/claude-video-effects`, PolyForm Noncommercial; she confirmed this is a sample reel, not an ad). `fxpack.py` runs the pack's own effect code on our frames:
- 10.34 "seen it on Insta": reel-frame (@sugarfit)
- 24.50 "Seriously?": lean-in punch
- 38.40 award: headline-wall, then 43.68 broll-split with the JP Nadda photo
- 50.62 "Oh no!": reject stamp over the PDF chart
- 64.80 "office, home, Udvir": iPhone toggles flip on per word (replaces the orbit and its purple pills)
- 73.45 "24x7": backdrop word in red behind her
- 83.45 "2027 resolution": red crayon writes 2027
- 89.00 "our own health a priority": slow cinematic push
Also: no yellow (caption key word now white italic), no purple (scale text dark).
