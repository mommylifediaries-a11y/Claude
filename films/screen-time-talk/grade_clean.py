import cv2,numpy as np,sys
# 'clean' grade like the user's reference reel: neutral whites (wall a soft cream-white, not yellow), softer colours,
# bright and airy, gentle contrast, skin kept natural
def grade(bgr):
  f=bgr[...,::-1].astype(np.float32)/255
  # white balance: the bright, low-colour areas (wall, table top) to a near-neutral warm white
  mx=f.max(2); mn=f.min(2); sel=(mx>.7)&(mx-mn<.18)
  ref=np.median(f[sel],0) if sel.sum()>500 else f.reshape(-1,3).mean(0)
  target=np.array([1.0,.985,.955])*ref.mean()
  f=f*(target/ref)
  # exposure as shot, a soft S-curve: clean contrast with real blacks (like the reference), highlights not clipped
  f=np.clip(f,0,1.2); f=np.where(f>1,1,f)
  f=f+.35*f*(1-f)*(f-.45)*2.2
  f=np.clip(f,0,1)
  L=(.2126*f[...,0]+.7152*f[...,1]+.0722*f[...,2])[...,None]
  # colour: softer overall (.82), skin tones kept closer (.92)
  hsv=cv2.cvtColor((np.clip(f,0,1)*255).astype(np.uint8),cv2.COLOR_RGB2HSV); h=hsv[...,0]
  skin=((h<=20)|(h>=172)).astype(np.float32); skin=cv2.GaussianBlur(skin,(0,0),3)[...,None]
  k=.86*(1-skin)+.95*skin
  f=L+(f-L)*k
  return (np.clip(f,0,1)[...,::-1]*255+.5).astype(np.uint8)
for t in sys.argv[1:]:
  r=cv2.imread(f'out/chk/raw{t}.png'); g=cv2.imread(f'out/chk/g{t}.png'); c=grade(r)
  cv2.imwrite(f'out/chk/clean{t}.png',c)
  w=np.full((1920,16,3),255,np.uint8)
  cv2.imwrite(f'out/chk/cmp{t}.jpg',np.hstack([g,w,c]),[cv2.IMWRITE_JPEG_QUALITY,90])
