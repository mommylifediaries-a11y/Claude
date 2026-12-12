looks=[('Soft Beige Diary','Full-screen video, warm cream-cocoa colour, soft glow and light film grain. Small spaced lowercase words, big elegant serif italic. Tiny "no. 01 / save for later" diary marks.'),
('Scrapbook / Mood Board','The clip sits in a tilted Polaroid on cream paper, with washi tape, handwritten words and little doodles (?!, a 45° angle, sparkles).'),
('Clean Minimal','The clip sits in a rounded card on off-white, with a bright, airy grade and lots of empty space. One elegant word below, tiny capitals under it.')]
scenes=[('01','Opening hook','0:00–0:02','"let’s talk about / facial hair?"',
 ['Words fade up softly, the serif word slides up a few pixels. Slow push-in on her face. Soft camera-shutter click.',
  'Polaroid drops in with a small bounce and tilt; tape lands on top; "?!" scribbles itself on.',
  'Card fades in and gently scales from 96% to 100%; the word fades in below.']),
 ('02','A step','0:17–0:19','"step 01 / hold it at 45°"',
 ['Soft blur-dissolve in from the last shot; serif line types in gently; grain stays on.',
  'New Polaroid slides in over the old one, like flipping a scrapbook page; the 45° angle draws itself over the razor.',
  'Card slides sideways to the next card, like swiping a Pinterest board.']),
 ('03','Product reveal','0:10–0:12','"meet my new favourite / Carmesi Facial Razor"',
 ['Soft white flash into the shot, slow zoom towards the pack, a few tiny sparkles on the pack.',
  'Sparkle doodles twinkle; "link in bio" writes itself at the bottom.',
  'Card holds still; the name fades in letter by letter.'])]
h=['<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Carmesi – Pinterest look options</title>',
'<link href="https://fonts.googleapis.com/css2?family=Jost:wght@400;500&family=Playfair+Display:ital@1&display=swap" rel="stylesheet"><style>',
':root{--bg:#f4ede4;--ink:#4a362d;--mute:#8a7266;--card:#fffaf4;--line:#e6d9cb}*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 Jost,system-ui,sans-serif}',
'.wrap{max-width:1180px;margin:0 auto;padding:30px 18px}h1{font:italic 44px "Playfair Display",serif;margin:0}h2{font:italic 28px "Playfair Display",serif;margin:34px 0 4px}.lede,.sub{color:var(--mute)}',
'.keys{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin-top:16px}.keys div{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:12px}.keys b{display:block;font-size:17px}',
'.row{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}.cell{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:10px}.cell img{width:100%;aspect-ratio:9/16;object-fit:cover;border-radius:10px;display:block}.cell b{display:block;margin:8px 2px 2px}.cell p{margin:2px;font-size:13.5px;color:var(--mute)}',
'@media(max-width:760px){.row,.keys{grid-template-columns:1fr}}</style></head><body><div class="wrap">',
'<h1>Pinterest look: 3 sample scenes</h1><p class="lede">Three moments from the reel, each shown in three looks. Pick a look (or a mix) and I will edit the full reel in it.</p><div class="keys">']
for i,(n,d) in enumerate(looks,1): h.append(f'<div><b>Look {i}: {n}</b>{d}</div>')
h.append('</div>')
for no,name,t,txt,mv in scenes:
    h.append(f'<h2>Scene {no}: {name}</h2><p class="sub">{t} in the reel · text: {txt}</p><div class="row">')
    for i,(n,_) in enumerate(looks,1): h.append(f'<div class="cell"><img src="scene{no}_look{i}.jpg" alt="Scene {no}, {n}"><b>Look {i}: {n}</b><p>{mv[i-1]}</p></div>')
    h.append('</div>')
h.append('</div></body></html>'); open('index.html','w').write('\n'.join(h))
