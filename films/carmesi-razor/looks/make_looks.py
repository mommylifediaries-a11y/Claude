# Sample looks for the Pinterest-style re-edit: 3 scenes x 3 looks, 1080x1920 stills.
import numpy as np, math, random, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D='looks/'; F=D+'fonts/'
W,H=1080,1920
def font(name,size,wght=None):
    f=ImageFont.truetype(F+name,size)
    if wght:
        try: f.set_variation_by_axes([wght])
        except Exception: pass
    return f
SCENES=[('f0','let’s talk about','facial hair?','01'),
        ('f428','step 01','hold it at 45°','02'),
        ('f258','meet my new favourite','Carmesi Facial Razor','03')]
rng=np.random.default_rng(7)
def grain(a,amt):
    n=rng.normal(0,amt,(a.shape[0],a.shape[1],1)); return np.clip(a+n,0,255)
def glow(img,strength=.25,rad=28):
    a=np.asarray(img).astype(float); hi=np.clip((a-150)*1.6,0,255)
    b=np.asarray(Image.fromarray(hi.astype('uint8')).filter(ImageFilter.GaussianBlur(rad))).astype(float)
    return Image.fromarray(np.clip(255-(255-a)*(255-b*strength)/255,0,255).astype('uint8'))
def grade_beige(img):
    a=np.asarray(img).astype(float)/255
    a=0.06+a*0.92                      # matte, lifted blacks
    lum=a.mean(2,keepdims=True); a=lum+(a-lum)*0.85   # slightly softer colour
    tint=np.array([1.04,1.0,0.93]); a=a*tint            # warm beige
    a=a+np.array([0.035,0.025,0.01])*(1-lum)            # warm the shadows (curtain goes cocoa)
    img=Image.fromarray((np.clip(a,0,1)*255).astype('uint8'))
    img=glow(img,.22)
    a=np.asarray(img).astype(float)
    yy,xx=np.mgrid[0:H,0:W]; v=1-0.18*(((xx-W/2)/(W*.75))**2+((yy-H/2)/(H*.75))**2)
    a=a*v[...,None]; a=grain(a,7)
    return Image.fromarray(a.astype('uint8'))
def grade_airy(img):
    a=np.asarray(img).astype(float)/255
    a=0.10+a*0.88; a=a**0.85
    lum=a.mean(2,keepdims=True); a=lum+(a-lum)*0.8; a=a*np.array([1.02,1.0,0.97])
    img=Image.fromarray((np.clip(a,0,1)*255).astype('uint8')); img=glow(img,.18)
    return Image.fromarray(grain(np.asarray(img).astype(float),4).astype('uint8'))
def shadow_text(base,xy,text,fnt,fill,anchor='mm',sh=(60,35,25),blur=6,alpha=110):
    lay=Image.new('RGBA',base.size,(0,0,0,0)); d=ImageDraw.Draw(lay)
    d.text((xy[0],xy[1]+3),text,font=fnt,fill=sh+(alpha,),anchor=anchor); lay=lay.filter(ImageFilter.GaussianBlur(blur))
    base.alpha_composite(lay); ImageDraw.Draw(base).text(xy,text,font=fnt,fill=fill,anchor=anchor)
def spaced(d,xy,text,fnt,fill,track=6):
    w=sum(d.textlength(c,font=fnt)+track for c in text)-track; x=xy[0]-w/2
    for c in text: d.text((x,xy[1]),c,font=fnt,fill=fill,anchor='lm'); x+=d.textlength(c,font=fnt)+track
def paper(col=(244,236,224),amt=6):
    a=np.ones((H,W,3))*np.array(col); a=grain(a,amt)
    b=np.asarray(Image.fromarray(a.astype('uint8')).filter(ImageFilter.GaussianBlur(1.2))).astype(float)
    return Image.fromarray(grain(b,3).astype('uint8')).convert('RGBA')

# ---------- Look 1: Soft Beige Diary ----------
def look1(src,small,big,no):
    img=grade_beige(src).convert('RGBA'); d=ImageDraw.Draw(img)
    y=230 if no!='03' else 210
    spaced(d,(W/2,y),small.lower(),font('Jost.ttf',34,400),(255,248,238),5)
    fs=104 if len(big)<16 else 86
    shadow_text(img,(W/2,y+95),big,font('PlayfairDisplay-Italic.ttf',fs,400),(255,247,236))
    # tiny diary details
    ImageDraw.Draw(img).text((70,1800),f'no. {no}',font=font('Jost.ttf',28,400),fill=(255,245,232,200),anchor='lm')
    ImageDraw.Draw(img).text((W-70,1800),'save for later',font=font('Jost.ttf',28,400),fill=(255,245,232,200),anchor='rm')
    return img
# ---------- Look 2: Scrapbook / Mood Board ----------
def look2(src,small,big,no):
    bg=paper((240,229,212),7)
    PW,PH=700,1244
    ph=grade_beige(src).resize((PW,PH))
    pol=Image.new('RGBA',(PW+56,PH+56+140),(253,251,246,255)); pol.paste(ph,(28,28))
    pd=ImageDraw.Draw(pol); pd.text((pol.width/2,PH+28+76),big,font=font('Caveat.ttf',78,600),fill=(92,62,48),anchor='mm')
    ang={'01':-3.5,'02':2.5,'03':-2}[no]
    rot=pol.rotate(ang,expand=True,resample=Image.BICUBIC)
    sh=Image.new('RGBA',rot.size,(0,0,0,0)); sh.paste((70,45,30,90),mask=rot.split()[3]); sh=sh.filter(ImageFilter.GaussianBlur(18))
    ox,oy=(W-rot.width)//2,300
    bg.alpha_composite(sh,(ox+10,oy+18)); bg.alpha_composite(rot,(ox,oy))
    # washi tape
    tape=Image.new('RGBA',(260,70),(232,190,178,190)); td=ImageDraw.Draw(tape)
    for i in range(0,260,22): td.line([(i,0),(i+30,70)],fill=(245,215,205,120),width=6)
    tape=tape.rotate(-ang*2-6,expand=True,resample=Image.BICUBIC); bg.alpha_composite(tape,(W//2-130,oy-30))
    d=ImageDraw.Draw(bg)
    d.text((W/2,170),small,font=font('Caveat.ttf',64,500),fill=(120,84,64),anchor='mm')
    d.text((90,95),f'#{no}',font=font('Jost.ttf',30,500),fill=(150,115,95),anchor='lm')
    d.text((W-90,95),'beauty diary',font=font('Jost.ttf',30,400),fill=(150,115,95),anchor='rm')
    # doodles per scene
    ink=(140,72,62)
    if no=='01':
        d.text((875,175),'?!',font=font('Caveat.ttf',90,700),fill=ink,anchor='mm')
        d.arc((300,125,780,215),190,350,fill=ink,width=3)
    if no=='02':
        cx,cy=430,1330
        d.line([(cx,cy),(cx+190,cy-190)],fill=(255,246,236),width=5); d.line([(cx,cy),(cx+260,cy)],fill=(255,246,236),width=5)
        d.arc((cx-120,cy-120,cx+120,cy+120),-45,0,fill=(255,246,236),width=5)
        d.text((cx+150,cy-50),'45°',font=font('Caveat.ttf',76,700),fill=(255,246,236),anchor='lm')
    if no=='03':
        for (x,y,s) in [(120,420,24),(960,560,18),(965,1250,26),(115,1380,16)]:
            d.line([(x-s,y),(x+s,y)],fill=ink,width=4); d.line([(x,y-s),(x,y+s)],fill=ink,width=4)
        d.text((W/2,1870),'link in bio',font=font('Caveat.ttf',58,500),fill=ink,anchor='mm')
    return bg
# ---------- Look 3: Clean Minimal ----------
def look3(src,small,big,no):
    bg=Image.new('RGBA',(W,H),(248,244,238,255))
    ph=grade_airy(src); cw,ch=860,1530
    ph=ph.resize((cw,int(cw*1920/1080))).crop((0,(int(cw*1920/1080)-ch)//2,cw,(int(cw*1920/1080)-ch)//2+ch))
    m=Image.new('L',(cw,ch),0); ImageDraw.Draw(m).rounded_rectangle((0,0,cw,ch),radius=46,fill=255)
    x0,y0=(W-cw)//2,120
    sh=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle((x0,y0+16,x0+cw,y0+ch+16),46,fill=(120,95,80,60)); sh=sh.filter(ImageFilter.GaussianBlur(26))
    bg.alpha_composite(sh); bg.paste(ph,(x0,y0),m)
    d=ImageDraw.Draw(bg)
    d.text((W/2,y0+ch+95),big,font=font('CormorantGaramond-Italic.ttf',84 if len(big)<16 else 70,500),fill=(70,52,44),anchor='mm')
    spaced(d,(W/2,y0+ch+170),small.upper(),font('Jost.ttf',24,400),(150,128,116),8)
    return bg

for key,small,big,no in SCENES:
    src=Image.open(D+f'raw/{key}.png').convert('RGB')
    for i,fn in enumerate([look1,look2,look3],1):
        fn(src,small,big,no).convert('RGB').save(D+f'scene{no}_look{i}.jpg',quality=88)
print('ok')
