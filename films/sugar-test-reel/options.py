"""Options sheet: effects and caption styles from her 3 reference reels not used yet and not rejected, with where they could go."""
import subprocess, io
from PIL import Image, ImageDraw, ImageFont
R = '../../my-styles/reel-moves/references/'
REF = {'R14': R + 'r14-effects-showcase-17.mp4', 'R15': R + 'r15-effects-showcase-24.mp4', 'R16': R + 'r16-caption-styles-12.mp4'}
PURPLE = (104, 56, 214); F = '../screen-time-talk/fonts/GoogleSans-700.ttf'
f = lambda s: ImageFont.truetype(F, s)
OPT = [  # (ref, tile index on the 1.2 fps sheet, name, where in her reel)
 ('E', 'R14', 22, 'Paper cut', '"Wow! Let\'s do it!" 80 s: white cut-out edge round you two, purple stars'),
 ('E', 'R15', 5, 'Spotlight rays', '"with SugarFit" 93 s: room dims, purple rays behind you, SUGARFIT word'),
 ('E', 'R15', 15, 'Reject stamp', '"PDF diet chart?" 49 s: purple REJECTED stamp on the chart'),
 ('E', 'R15', 22, 'Scribble', 'App screens 33 s: purple marker circles "1.5 lakh+ users"'),
 ('E', 'R15', 13, 'The bill', '71-80 s: receipt prints coach / 24x7 / guidance / accountability'),
 ('E', 'R15', 24, 'Flip clock', '"2027 resolution" 83 s: 2026 flips to 2027 (instead of the big word)'),
 ('E', 'R14', 29, 'Glass type', '"24x7" 73 s: 3D glass letters behind your head'),
 ('E', 'R15', 23, 'Moody / spotlight', '"Being parents..." 86-93 s: room goes soft and dim, you stay lit'),
 ('E', 'R14', 8, 'Digital zoom', '"Seriously?" 24.5 s: REC frame + 1.5x punch-in'),
 ('E', 'R14', 1, 'Orbit', '"Office, home, Udvir" 65 s: cards circle above his head (instead of checklist)'),
 ('C', 'R16', 6, 'Behind-head words', '"SugarFit?" 7.4 s: the word sits behind your head'),
 ('C', 'R16', 8, 'Smoke exit', '"No more Monday excuses" 81.5 s: "excuses" turns into smoke'),
 ('C', 'R16', 11, 'Wall ink', '"Remember Riya?" 14 s: words painted on the wall'),
 ('C', 'R16', 15, 'Kinetic bounce', 'All running captions: words bounce in one by one, white'),
 ('C', 'R16', 17, 'Neon wall', '"24x7 support" 73 s: purple neon sign on the wall'),
 ('C', 'R16', 25, 'Giant behind', '"isn\'t it hard to manage?" 67 s: HARD falls down behind him'),
 ('C', 'R16', 27, 'Explode', '"Oh no!" 50.7 s: NO! bursts into letters'),
 ('C', 'R16', 29, 'Typewriter', '"So what do they actually do?" 47.4 s: types out'),
 ('C', 'R16', 31, 'Outline run', '"Being parents" 86 s: white line traces you, words run along it'),
 ('C', 'R16', 13, 'Arc orbit', '"seen it on Insta too" 10.3 s: words curve round your head'),
]
tw, th, capH, pad, cols = 300, 533, 120, 14, 5
rows = (len(OPT) + cols - 1) // cols
sheet = Image.new('RGB', (cols * tw + (cols + 1) * pad, 150 + rows * (th + capH + pad) + 60), (255, 255, 255)); d = ImageDraw.Draw(sheet)
d.text((pad, 22), 'New options from your 3 reels (rejected ones removed)', font=f(40), fill=PURPLE)
d.text((pad, 82), 'E = effect, C = caption style. All would be made in purple + white. Pick the numbers you like.', font=f(24), fill=(70, 70, 70))
for i, (kind, ref, idx, name, where) in enumerate(OPT):
    t = idx / 1.2 + .4
    png = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(t), '-i', REF[ref], '-frames:v', '1', '-vf', f'scale={tw}:{th}', '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True).stdout
    x = pad + (i % cols) * (tw + pad); y = 150 + (i // cols) * (th + capH + pad)
    sheet.paste(Image.open(io.BytesIO(png)).convert('RGB').resize((tw, th)), (x, y))
    d.rounded_rectangle((x + 8, y + 8, x + 74, y + 50), 10, fill=PURPLE); d.text((x + 41, y + 29), f'{kind}{i + 1 if kind == "E" else i - 9}', font=f(26), fill=(255, 255, 255), anchor='mm')
    yy = y + th + 8; d.text((x, yy), name, font=f(24), fill=PURPLE); yy += 32
    ln = ''; fo = f(17)
    for w in where.split():
        if d.textlength(ln + ' ' + w, font=fo) > tw - 4: d.text((x, yy), ln, font=fo, fill=(40, 40, 40)); yy += 21; ln = w
        else: ln = (ln + ' ' + w).strip()
    d.text((x, yy), ln, font=fo, fill=(40, 40, 40))
sheet.save('options-sheet.jpg', quality=85); print('wrote options-sheet.jpg', sheet.size)
