# Second reading: each half page through Tesseract, named <book>-<scan>-L/R.txt
import glob,os,subprocess,sys
from PIL import Image,ImageOps
L={'02':'m','03':'k','09':'e'}
for d in sorted(glob.glob('img/*')):
    b,s=os.path.basename(d).split('-')
    for f in sorted(glob.glob(d+'/p-*')):
        n=int(os.path.basename(f)[2:5])
        if n==0: continue
        im=Image.open(f).convert('L');w,h=im.size
        for side,bx in ((('L',(0,0,w//2+10,h)),('R',(w//2-10,0,w,h))) if w>1700 else (('S',(0,0,w,h)),)):
            o=f'ocr/{b}-{L[s]}{n:03d}-{side}'
            c=ImageOps.autocontrast(im.crop(bx),cutoff=1); c=c.resize((c.width*2,c.height*2),Image.LANCZOS); c.save('/tmp/o.png')
            subprocess.run(['tesseract','/tmp/o.png',o,'--psm','6'],capture_output=True)
print('done')
