import json,html
shots=json.load(open('shots.json'))
def f(t): return f"{int(t//60)}:{t%60:05.2f}"
cards=[]
for s in shots:
    cap=''
    if s['small']: cap+=f'<span class="sm">{html.escape(s["small"])}</span>'
    if s['script']: cap+=f'<span class="sc">{html.escape(s["script"])}</span>'
    cards.append(f'''<article class="card"><img src="shots/{s["n"]:02d}.jpg" alt="Shot {s["n"]}" loading="lazy">
<div class="body"><div class="hd"><b>{s["n"]:02d}</b><span>{f(s["in"])} – {f(s["out"])} · {s["out"]-s["in"]:.2f}s</span></div>
<div class="cap">{cap or '<span class="none">no caption</span>'}</div>
<p><em>Picture</em>{html.escape(s["pic"])}</p><p><em>Voice</em>{html.escape(s["voice"])}</p><p><em>Edit</em>{html.escape(s["move"])}</p></div></article>''')
bar=''.join(f'<i style="flex:{s["out"]-s["in"]:.2f}" title="{s["n"]}: {html.escape(s["script"] or s["small"])}"></i>' for s in shots)
page=f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Carmesi Facial Razor – Storyboard</title>
<link href="https://fonts.googleapis.com/css2?family=Jost:wght@400;500&family=Great+Vibes&display=swap" rel="stylesheet">
<style>
:root{{--bg:#1e1412;--card:#2a1d1a;--ink:#f6efe9;--mute:#c4b2a8;--mint:#a4d8c0;--line:#3d2b26;--maroon:#8b1c2c}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 Jost,system-ui,sans-serif}}
.wrap{{max-width:1200px;margin:0 auto;padding:28px 18px}}
h1{{font:400 46px "Great Vibes",cursive;color:var(--mint);margin:0}}h2{{font-weight:500;font-size:20px;margin:30px 0 12px}}
.lede{{color:var(--mute);max-width:70ch}}
.facts{{display:flex;flex-wrap:wrap;gap:10px;list-style:none;padding:0}}.facts li{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:8px 12px}}.facts b{{display:block;color:var(--mint);font-size:18px}}
.bar{{display:flex;height:16px;border-radius:6px;overflow:hidden;gap:2px;margin:10px 0 4px}}.bar i{{background:var(--mint);opacity:.75}}.bar i:nth-child(even){{opacity:.45}}
.rules{{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:12px}}.rules div{{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:12px 14px}}.rules b{{color:var(--mint)}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(330px,1fr));gap:14px}}
.card{{display:grid;grid-template-columns:120px 1fr;gap:12px;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:10px}}
.card img{{width:120px;aspect-ratio:9/16;object-fit:cover;border-radius:8px}}
.hd{{display:flex;justify-content:space-between;align-items:baseline}}.hd b{{font-size:22px;color:var(--mint)}}.hd span{{color:var(--mute);font-size:13px}}
.cap{{margin:4px 0 6px;min-height:40px}}.sm{{display:block;font-size:13px}}.sc{{display:block;font:400 26px/1.1 "Great Vibes",cursive;color:var(--mint)}}.none{{color:var(--mute);font-size:13px}}
.card p{{margin:4px 0;font-size:13.5px}}.card em{{font-style:normal;color:var(--mute);display:inline-block;width:56px}}
</style></head><body><div class="wrap">
<h1>Carmesi Facial Razor</h1>
<p class="lede">Storyboard of the reference reel "Carmesi Facial Razor – FINAL 4K v2", broken down frame by frame into its 34 shots: every caption, every spoken line (Punjabi, written in Roman letters), and every edit move.</p>
<ul class="facts"><li><b>57.6 s</b>length</li><li><b>34</b>shots</li><li><b>1,441</b>frames</li><li><b>2160×3840</b>vertical 4K</li><li><b>25 fps</b>frame rate</li><li><b>1.7 s</b>average shot</li></ul>
<div class="bar">{bar}</div><p class="lede" style="font-size:13px">Each block is one shot, sized by its length.</p>
<h2>How the reel is built</h2><div class="rules">
<div><b>Caption style.</b> Two lines at the top centre. A small plain line in white (Jost-like sans), then the key words in a mint-green script (#a4d8c0, Great Vibes-like). No box or shade behind the text: only a very soft shadow.</div>
<div><b>Caption motion.</b> Small line fades in first; the script word follows a few frames later, typing itself in letter by letter. The old caption fades out in 3–4 frames just before the cut.</div>
<div><b>Pace.</b> Hard cuts on almost every spoken phrase, 0.4–3 s per shot. The captions are the voice's key words, not full subtitles.</div>
<div><b>Look.</b> Warm, dark brown curtain and a green plant behind; cream sweater; soft, shallow focus on hand-held product shots. Pink razor and green balm pop against the dark wall.</div>
<div><b>Special moves.</b> Highlight box on the jaw (2), magnifier box on the chin (3), phone-frame picture-in-picture (5), product-pack pop-out with shine (7), ingredient stickers (11), rapid one-word area montage (21), 2×2 split screen (26), peach end card with store logos popping in one by one (34).</div>
<div><b>Sound.</b> Her own voice in Punjabi carries the whole reel.</div>
</div>
<h2>Shot by shot</h2><div class="grid">{''.join(cards)}</div>
</div></body></html>'''
open('index.html','w').write(page)
