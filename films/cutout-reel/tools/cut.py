import sys,glob,os
from rembg import remove,new_session
from PIL import Image
S=sys.argv[1];s=new_session('birefnet-general-lite')
for p in sorted(glob.glob(S+'/x/*.png')):
    o=S+'/m/'+os.path.basename(p)
    if os.path.exists(o):continue
    remove(Image.open(p).convert('RGB'),session=s).save(o);print(os.path.basename(p),flush=True)
