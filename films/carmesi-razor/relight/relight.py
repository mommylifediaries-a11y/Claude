# Background relighting tests: light only the background (person cut out), 4 looks.
import numpy as np, math, sys, os
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi
HERE=os.path.dirname(os.path.abspath(__file__))
def load(name):
    im=np.asarray(Image.open(f'{HERE}/raw/{name}.png').convert('RGB')).astype(float)/255
    m=np.asarray(Image.open(f'{HERE}/raw/{name}_mask.png').convert('L')).astype(float)/255
    lab,n=ndi.label(m>.5)
    if n>1:
        sizes=ndi.sum(m>.5,lab,range(1,n+1)); keep=1+int(np.argmax(sizes)); m=m*(lab==keep)
    m=ndi.gaussian_filter(ndi.grey_erosion(m,size=3),2.5)
    # protect burned-in captions (bright or mint pixels in the top band)
    H,W=m.shape; lum=im.mean(2); mint=(im[...,1]-im[...,0]>.12)&(im[...,1]>.45)
    txt=np.zeros_like(m); band=slice(0,int(H*.25)); txt[band]=((lum[band]>.62)|mint[band]).astype(float)
    txt=np.clip(ndi.gaussian_filter(ndi.grey_dilation(txt,size=7),1.5)*2,0,1)
    return im,m,txt
def blur(a,s): return ndi.gaussian_filter(a,s)
WARM=np.array([1.0,.72,.42]); SUN=np.array([1.0,.80,.55])
def window_gobo(H,W):
    L=Image.new('L',(W,H),0); d=ImageDraw.Draw(L)
    # skewed window (4 panes) projected from upper-left
    ox,oy,pw,ph,g,sk=int(W*.38),int(H*.02),int(W*.30),int(H*.20),int(W*.028),int(W*.26)
    for r in range(2):
        for c in range(2):
            x=ox+c*(pw+g)+r*sk*0.55; y=oy+r*(ph+g)
            d.polygon([(x,y),(x+pw,y),(x+pw+sk*.5,y+ph),(x+sk*.5,y+ph)],fill=255)
    a=np.asarray(L).astype(float)/255; return blur(a,W*.006)*.75+blur(a,W*.02)*.25
def beam(H,W):
    yy,xx=np.mgrid[0:H,0:W]/np.array([H,W]).reshape(2,1,1)
    # broad diagonal band from top-right
    t=(xx*.8-yy*.55)
    return np.exp(-((t-.2)/.28)**2)
def leaves(H,W,seed=4):
    rng=np.random.default_rng(seed); L=Image.new('L',(W,H),0); d=ImageDraw.Draw(L)
    for _ in range(110):
        cx,cy=rng.uniform(-.1,1.1)*W,rng.uniform(-.05,.75)*H; ln=rng.uniform(.05,.11)*W; wd=ln*rng.uniform(.3,.45); a=rng.uniform(0,math.pi)
        pts=[]
        for k in range(24):
            t=k/23*2*math.pi; x=ln*math.cos(t); y=wd*math.sin(t)*(abs(math.cos(t/2))**.6)
            pts.append((cx+x*math.cos(a)-y*math.sin(a),cy+x*math.sin(a)+y*math.cos(a)))
        d.polygon(pts,fill=255)
        d.line([(cx,cy),(cx+1.6*ln*math.cos(a+.6),cy+1.6*ln*math.sin(a+.6))],fill=255,width=int(W*.006))
    a=np.asarray(L).astype(float)/255
    yy=np.mgrid[0:H,0:W][0]/H
    return np.clip(blur(a,W*.008)*.55+blur(a,W*.02)*.45,0,1)*(1-yy*.5)
def bokeh(H,W,seed=2):
    rng=np.random.default_rng(seed); out=np.zeros((H,W,3))
    yy,xx=np.mgrid[0:H,0:W]
    for _ in range(26):
        cx,cy=rng.uniform(0,W),rng.uniform(0,H*.62); r=rng.uniform(.025,.07)*W
        col=np.array([1,.78,.5])*rng.uniform(.55,1) if rng.random()<.75 else np.array([1,.86,.8])
        dd=np.sqrt((xx-cx)**2+(yy-cy)**2); disc=np.clip((r-dd)/(r*.12),0,1)*(.55+.45*(dd/r))
        out+=disc[...,None]*col*rng.uniform(.18,.38)
    return blur(out,(1.5,1.5,0))
def halo(H,W,cx,cy):
    yy,xx=np.mgrid[0:H,0:W]; d=np.sqrt(((xx-cx)/(W*.45))**2+((yy-cy)/(H*.3))**2); return np.exp(-d**2*1.6)
def vfall(H,W):
    y=np.mgrid[0:H,0:W][0]/H; return np.clip((.78-y)/.22,0,1)
def compose(im,m,txt,bg,person):
    out=bg*(1-m[...,None])+person*m[...,None]
    return out*(1-txt[...,None])+im*txt[...,None]
def grain(a,s=.012,seed=0): return np.clip(a+np.random.default_rng(seed).normal(0,s,a.shape[:2])[...,None],0,1)

def look_window(im,m):
    H,W=m.shape; g=window_gobo(H,W); b=beam(H,W)*.35
    L=(g*1.0+b)*vfall(H,W)
    bg=im*(1+L[...,None]*2.2*SUN)+L[...,None]*.06*SUN
    bg=bg*(1-.12*(1-L[...,None]))            # deepen the unlit parts a touch for contrast
    spill=blur(L,40)[...,None]; person=im*(1+spill*.25*SUN)
    return bg,person
def look_leaves(im,m):
    H,W=m.shape; sh=leaves(H,W); patch=beam(H,W)*.9+.25
    L=patch*(1-sh*.85)*vfall(H,W)
    bg=im*(1+L[...,None]*2.0*SUN)+L[...,None]*.05*SUN
    person=im*(1+blur(L,30)[...,None]*.18*SUN)
    return bg,person
def look_bokeh(im,m):
    H,W=m.shape; ys,xs=np.nonzero(m>.5); cx,cy=xs.mean(),max(ys.min()+H*.08,H*.2)
    hl=halo(H,W,cx,cy)*vfall(H,W)
    bg=im*(1+hl[...,None]*1.6*WARM)+hl[...,None]*.05*WARM
    bk=bokeh(H,W)*vfall(H,W)[...,None]; bg=1-(1-bg)*(1-bk)
    person=im*(1+blur(hl,40)[...,None]*.08)
    return bg,person
def look_cream(im,m):
    lum=im.mean(2,keepdims=True)
    lifted=.55+lum*.9; cream=np.array([1.0,.93,.84])
    bg=np.clip(lifted*cream+(im-lum)*.35,0,1)
    bg=bg*(1-.15*np.asarray(beam(*m.shape))[...,None]*0)+.0
    person=im
    return bg,person
LOOKS=[('golden-window',look_window),('leaf-shadows',look_leaves),('halo-bokeh',look_bokeh),('cream-wall',look_cream)]
if __name__=='__main__':
    os.makedirs(f'{HERE}/tests',exist_ok=True)
    for name in sys.argv[1:]:
        im,m,txt=load(name)
        Image.fromarray((im*255).astype('uint8')).save(f'{HERE}/tests/{name}_0-original.jpg',quality=88)
        for i,(ln,fn) in enumerate(LOOKS,1):
            bg,p=fn(im,m); out=grain(np.clip(compose(im,m,txt,np.clip(bg,0,1),np.clip(p,0,1)),0,1))
            Image.fromarray((out*255).astype('uint8')).save(f'{HERE}/tests/{name}_{i}-{ln}.jpg',quality=88)
