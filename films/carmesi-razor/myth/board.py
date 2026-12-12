# Storyboard stills for the myth-buster moment (48.9-51.9 s): circle, two cards, red crosses.
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import math, os
D=os.path.dirname(os.path.abspath(__file__)); F=os.path.join(D,'..','looks','fonts')
RED=(229,57,53); GREEN=(46,160,90); CARD=(252,236,238); INK=(90,52,46)
def font(n,s,w=None):
    f=ImageFont.truetype(os.path.join(F,n),s)
    if w:
        try: f.set_variation_by_axes([w])
        except Exception: pass
    return f
def shadowed(base,layer,blur=14,off=(0,10),a=90):
    sh=Image.new('RGBA',base.size,(0,0,0,0)); m=layer.split()[3].point(lambda v:int(v*a/255))
    sh.putalpha(m.filter(ImageFilter.GaussianBlur(blur))); base.alpha_composite(sh,off); base.alpha_composite(layer)
def circle(im,cx,cy,rx,ry,prog=1.0,col=RED,w=9):
    L=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(L)
    n=int(120*prog); pts=[]
    for k in range(n+1):
        t=-2.2+k/120*2*math.pi*1.08; r=1+.04*math.sin(t*3)
        pts.append((cx+rx*r*math.cos(t),cy+ry*r*math.sin(t)))
    if len(pts)>1: d.line(pts,fill=col+(255,),width=w,joint='curve')
    shadowed(im,L,6,(0,3),60)
def strand(d,x,y,h,thick,col):
    pts=[(x+18*math.sin(k/20*math.pi*1.3),y+k/20*h) for k in range(21)]
    d.line(pts,fill=col,width=thick,joint='curve')
def card(im,x,y,w,h,label,kind,cross=0.0):
    L=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(L)
    d.rounded_rectangle((x,y,x+w,y+h),radius=28,fill=CARD+(245,),outline=(235,200,205,255),width=3)
    d.text((x+w/2,y+40),label,font=font('Jost.ttf',34,600),fill=INK,anchor='mm')
    # before -> after hair strands
    a,b=(x+w*.28,y+80),(x+w*.72,y+80)
    if kind=='thick': strand(d,a[0],a[1],110,4,(70,45,35)); strand(d,b[0],b[1],110,16,(70,45,35))
    else:             strand(d,a[0],a[1],110,6,(150,110,80)); strand(d,b[0],b[1],110,6,(20,12,10))
    d.line([(x+w*.43,y+135),(x+w*.57,y+135)],fill=INK,width=4); d.polygon([(x+w*.57,y+125),(x+w*.6,y+135),(x+w*.57,y+145)],fill=INK)
    shadowed(im,L)
    if cross>0:
        X=Image.new('RGBA',im.size,(0,0,0,0)); dx=ImageDraw.Draw(X); pad=20
        p1=((x+pad,y+pad),(x+w-pad,y+h-pad)); p2=((x+w-pad,y+pad),(x+pad,y+h-pad))
        def part(p,t): return [p[0],(p[0][0]+(p[1][0]-p[0][0])*t,p[0][1]+(p[1][1]-p[0][1])*t)]
        dx.line(part(p1,min(1,cross*2)),fill=RED+(255,),width=18)
        if cross>.5: dx.line(part(p2,min(1,(cross-.5)*2)),fill=RED+(255,),width=18)
        shadowed(im,X,8,(0,4),80)
def pill(im,cx,cy,text,col=GREEN):
    L=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(L); f=font('Jost.ttf',40,600)
    w=d.textlength(text,font=f)+70; d.rounded_rectangle((cx-w/2,cy-38,cx+w/2,cy+38),38,fill=col+(255,))
    d.text((cx,cy),text,font=f,fill=(255,255,255),anchor='mm'); shadowed(im,L)
def frame(raw,steps):
    im=Image.open(os.path.join(D,raw)).convert('RGBA')
    for s in steps: s(im)
    return im.convert('RGB')
CX1,CY,CW,CH=70,1225,440,250; CX2=570
frames=[
 ('A','0:48.9 – 0:50.0','“Te nahin…”','Eyebrow close-up: a red circle draws itself around the shaved brow hair in about 0.4 s, like a science explainer pointing at it.','Soft alert “ding-ding” as the circle closes (on “nahin”).',
   frame('raw_1225.png',[lambda im:circle(im,520,900,360,150)])),
 ('B','0:50.0 – 0:50.4','“…shaving naal vaal…”','Cut to your smile. Two small cards slide up onto the sweater: THICKER (thin hair → thick hair) and DARKER (light hair → dark hair). They stay below your face and inside the safe area.','Soft “swoosh” as the cards slide in.',
   frame('raw_1262.png',[lambda im:card(im,CX1,CY,CW,CH,'THICKER','thick'),lambda im:card(im,CX2,CY,CW,CH,'DARKER','dark')])),
 ('C','0:50.42','“…thick…”','A red cross draws over THICKER, two quick strokes, and the card gives a small shake.','“No / wrong-answer” buzzer (short “eh-eh”).',
   frame('raw_1262.png',[lambda im:card(im,CX1,CY,CW,CH,'THICKER','thick',1),lambda im:card(im,CX2,CY,CW,CH,'DARKER','dark')])),
 ('D','0:50.74','“…ya dark…”','A red cross draws over DARKER too.','Second buzzer, slightly higher.',
   frame('raw_1262.png',[lambda im:card(im,CX1,CY,CW,CH,'THICKER','thick',1),lambda im:card(im,CX2,CY,CW,CH,'DARKER','dark',1)])),
 ('E','0:51.1 – 0:51.9','“…nahin hunde.”','Optional: a green “✓ MYTH BUSTED” tag pops between the cards, then everything fades before the end card.','Soft “ding” (success).',
   frame('raw_1262.png',[lambda im:card(im,CX1,CY,CW,CH,'THICKER','thick',1),lambda im:card(im,CX2,CY,CW,CH,'DARKER','dark',1),lambda im:pill(im,540,1185,'✓  MYTH BUSTED'.replace('✓  ',''))])),
]
os.makedirs(os.path.join(D,'board'),exist_ok=True)
cells=[]
for k,t,vo,pic,snd,im in frames:
    im.save(os.path.join(D,'board',f'{k}.jpg'),quality=88)
    cells.append(f'<div class="c"><img src="board/{k}.jpg"><b>{k} · {t}</b><p class="vo">{vo}</p><p>{pic}</p><p class="s">🔊 {snd}</p></div>')
html=f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Myth-buster moment – storyboard</title>
<style>body{{margin:0;background:#f6f0ea;color:#3a2a25;font:15px/1.5 system-ui,sans-serif}}.w{{max-width:1200px;margin:0 auto;padding:24px 16px}}h1{{font-size:26px;margin:0 0 4px}}.l{{color:#7a6359;margin:0 0 18px}}
.g{{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:14px}}.c{{background:#fff;border-radius:12px;padding:10px;border:1px solid #eadfd6}}.c img{{width:100%;border-radius:8px;display:block}}.c b{{display:block;margin:8px 0 2px}}.c p{{margin:3px 0;font-size:13.5px}}.vo{{color:#a0522d;font-style:italic}}.s{{color:#2e7d50}}</style></head>
<body><div class="w"><h1>Myth-buster moment: “Hair won’t grow back thicker or darker”</h1><p class="l">0:48.9 – 0:51.9 · science-explainer style · all graphics stay off your face (only the circle outlines the eyebrow hair) and inside the Instagram safe area · your voice untouched, sounds soft under it</p>
<div class="g">{"".join(cells)}</div></div></body></html>'''
open(os.path.join(D,'storyboard.html'),'w').write(html)
