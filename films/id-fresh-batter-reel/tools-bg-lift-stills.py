import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
G={9:1.25,12:1.4,13:1.35,14:1.5,15:1.35,18:1.3,19:1.35,20:1.35,21:1.45,22:1.6,24:1.25,25:1.25,26:1.3}
lab={9:'pack opening (ladle)',12:'corn',13:'sunflower idli',14:'panda idli 1',15:'panda idli 2',18:'dosa batter on tawa',19:'rainbow swirl 1',20:'rainbow swirl 2',21:'dosa on tawa',22:'dosa flip',24:'packing tiffin 2',25:'packing tiffin 3',26:'no preservatives'}
def gam(a,g): return cv2.LUT(a,np.clip(255*((np.arange(256)/255)**(1/g)),0,255).astype(np.uint8))
def bgonly(a,g):
    hsv=cv2.cvtColor(a,cv2.COLOR_BGR2HSV).astype(np.float32)/255
    w=np.clip((hsv[...,1]-0.22)/0.18,0,1)                 # coloured things (dosa, batter colours, corn, skin) stay
    w=cv2.GaussianBlur(w,(0,0),6)[...,None]
    return (a*w+gam(a,g)*(1-w)).astype(np.uint8), w[...,0]
F=ImageFont.truetype('/home/user/Claude/films/id-fresh-batter-reel/fonts/Poppins-700.ttf',30)
pages=[]
for i,g in G.items():
    a=cv2.imread(f'{i:02d}2.png'); old=gam(a,g); new,w=bgonly(a,g)
    food=w>0.8
    L=lambda x: cv2.cvtColor(x,cv2.COLOR_BGR2LAB).astype(float)
    dE=lambda x: np.sqrt(((L(x)-L(a))**2).sum(-1))[food].mean() if food.sum()>500 else 0
    Y=lambda x: cv2.cvtColor(x,cv2.COLOR_BGR2YCrCb)[...,0]
    print(f'{lab[i]:22s} food colour change: brighter-all {dE(old):4.1f}  bg-only {dE(new):4.1f} | mean {Y(a).mean():.0f} -> {Y(new).mean():.0f} | burnt {(Y(new)>250).mean()*100:.2f}%')
    cv2.imwrite(f'{i:02d}B.png',new)
    pg=Image.new('RGB',(1100,1060),(24,24,24)); d=ImageDraw.Draw(pg)
    pg.paste(Image.fromarray(a[...,::-1]).resize((540,960)),(10,60)); pg.paste(Image.fromarray(new[...,::-1]).resize((540,960)),(560,60))
    d.text((10,12),lab[i],font=F,fill='white'); d.text((10,1020),'NOW',font=F,fill='white'); d.text((560,1020),'BACKGROUND BRIGHTER, FOOD SAME',font=F,fill=(140,220,120))
    pages.append(pg)
pages[0].save('/home/user/Claude/films/id-fresh-batter-reel/dark-shots-v2.pdf',save_all=True,append_images=pages[1:],resolution=100)
