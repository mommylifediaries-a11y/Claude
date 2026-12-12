# New opening hook: big "Facial Hair?" (replaces the small burned-in caption on frames 0-18).
import numpy as np, subprocess, os, math, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE)
SRC=os.path.join(ROOT,'source','carmesi-original-4k.mp4'); FF='/usr/local/bin/ffmpeg'
W,H=1080,1920; MINT=(168,216,195); HOOK_END=19            # shot 1 = frames 0..18
TEXT='Facial Hair?'; FONT=os.path.join(HERE,'fonts','Allura-Regular.ttf')
def frames(n):
    p=subprocess.run([FF,'-v','error','-i',SRC,'-frames:v',str(n),'-vf',f'scale={W}:{H}','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True,check=True)
    return np.frombuffer(p.stdout,np.uint8).reshape(-1,H,W,3).copy()
def fit_font(target_w):
    s=100
    while ImageFont.truetype(FONT,s).getlength(TEXT)<target_w: s+=2
    return ImageFont.truetype(FONT,s)
F=fit_font(880); CY=330
total=F.getlength(TEXT); X0=(W-total)/2
def letter_layer(k,sc,alpha):
    """letter k drawn at its place in the word, scaled about its own centre"""
    ch=TEXT[k]; x=X0+F.getlength(TEXT[:k]); w=F.getlength(ch)
    L=Image.new('L',(W,H),0); ImageDraw.Draw(L).text((x,CY),ch,font=F,fill=255,anchor='ls')
    if sc!=1:
        cx,cy=x+w/2,CY-F.size*.3
        L=L.transform((W,H),Image.AFFINE,(1/sc,0,cx-cx/sc,0,1/sc,cy-cy/sc),Image.BICUBIC)
    return L.point(lambda v:int(v*alpha))
def ease_back(p):
    p=min(1,max(0,p)); c1=2.2; c3=c1+1; return 1+c3*(p-1)**3+c1*(p-1)**2
def sparkle(size):
    S=4; im=Image.new('L',(size*S,size*S),0); c=size*S/2; r=c*.95
    ImageDraw.Draw(im).polygon([(c+r*math.cos(t)**3,c+r*math.sin(t)**3) for t in np.linspace(0,2*math.pi,64)],fill=255)
    return im.resize((size,size),Image.LANCZOS)
SP=sparkle(70); SP2=sparkle(40)
def render(i,base,plate):
    img=Image.fromarray(base)
    # 1) remove the old small caption: paste the clean curtain from frame 0 over the caption band
    band=Image.new('L',(W,H),0); ImageDraw.Draw(band).rounded_rectangle((300,190,780,310),40,fill=255)
    img.paste(Image.fromarray(plate),(0,0),band.filter(ImageFilter.GaussianBlur(14)))
    # 2) slow push-in on the whole shot (1.00 -> 1.07)
    z=1+.07*(i/(HOOK_END-1)); cx,cy=W/2,H*.42
    img=img.transform((W,H),Image.AFFINE,(1/z,0,cx-cx/z,0,1/z,cy-cy/z),Image.BICUBIC)
    # 3) letters: one per frame from frame 1, each pops in
    A=Image.new('L',(W,H),0)
    out_fade=min(1,(HOOK_END-1-i)/2+.0) if i>=HOOK_END-2 else 1
    for k in range(len(TEXT)):
        t0=1+k*0.85
        if i<t0: continue
        age=i-t0; p=age/3; sc=1.35-.35*ease_back(p) if TEXT[k]!='?' else 1.8-.8*ease_back(age/4)
        a=min(1,(age+1)/2)
        A=Image.fromarray(np.maximum(np.asarray(A),np.asarray(letter_layer(k,sc,a))))
    A=A.point(lambda v:int(v*out_fade))
    glow=A.filter(ImageFilter.GaussianBlur(16)).point(lambda v:int(min(255,v*.9)))
    shadow=A.filter(ImageFilter.GaussianBlur(5)).point(lambda v:int(v*.55))
    rgba=img.convert('RGBA')
    sh=Image.new('RGBA',(W,H),(25,12,8,0)); sh.putalpha(shadow); rgba.alpha_composite(sh,(0,4))
    gl=Image.new('RGBA',(W,H),MINT+(0,)); gl.putalpha(glow); rgba.alpha_composite(gl)
    tx=Image.new('RGBA',(W,H),MINT+(0,)); tx.putalpha(A); rgba.alpha_composite(tx)
    # shimmer sweep across the word once it is complete
    done=1+(len(TEXT)-1)*.85+2
    if i>=done:
        p=(i-done)/5; sx=X0-100+(total+200)*p
        xx=np.arange(W)[None,:]; band_=np.exp(-((xx-sx)/45)**2)*np.ones((H,1))
        sm=(np.asarray(A)/255*band_*200*out_fade).astype(np.uint8)
        wt=Image.new('RGBA',(W,H),(255,255,250,0)); wt.putalpha(Image.fromarray(sm)); rgba.alpha_composite(wt)
    # sparkle on the question mark
    qx=X0+F.getlength(TEXT[:-1])+F.getlength('?')*.9; qt=1+(len(TEXT)-1)*.85+1
    if i>=qt:
        age=i-qt; s=min(1,age/2)*(0.8+.2*math.sin(age*1.6))*out_fade
        for spr,(dx,dy) in ((SP,(30,-F.size*.75)),(SP2,(75,-F.size*.35))):
            sz=max(2,int(spr.width*s)); sp=spr.resize((sz,sz)).rotate(age*15)
            c=Image.new('RGBA',sp.size,(255,252,240,0)); c.putalpha(sp); rgba.alpha_composite(c,(int(qx+dx-sz/2),int(CY+dy-sz/2)))
    return np.asarray(rgba.convert('RGB'))
if __name__=='__main__':
    n=int(sys.argv[1]) if len(sys.argv)>1 else 47
    fr=frames(n); plate=fr[0].copy()
    out=os.path.join(HERE,'test-hook.mp4')
    enc=subprocess.Popen([FF,'-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','25','-i','-','-i',SRC,'-map','0:v','-map','1:a','-t',str(n/25),'-c:v','libx264','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k',out],stdin=subprocess.PIPE)
    for i,f in enumerate(fr):
        enc.stdin.write((render(i,f,plate) if i<HOOK_END else f).tobytes())
    enc.stdin.close(); enc.wait(); print('ok')
