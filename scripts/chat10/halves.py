import sys,glob,os
from PIL import Image,ImageOps
src,out,pre=sys.argv[1:4]
os.makedirs(out,exist_ok=True)
for i,f in enumerate(sorted(glob.glob(src+'/p-*'))):
    im=Image.open(f).convert('L'); w,h=im.size
    if i==0 : continue
    for s,b in (('L',(0,0,w//2+15,h)),('R',(w//2-15,0,w,h))):
        c=ImageOps.autocontrast(im.crop(b),cutoff=1).resize((int((b[2]-b[0])*1.3),int(h*1.3)),Image.LANCZOS)
        c.save(f'{out}/{pre}{i:03d}{s}.png')
