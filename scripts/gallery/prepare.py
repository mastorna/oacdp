# prepare.py IN.png OUT.webp: a 1448 x 1086 brochure picture -> gallery shape (1448 x 929), white background
import sys
from PIL import Image
import numpy as np
i=Image.open(sys.argv[1]).convert('RGB'); a=np.asarray(i).astype(int)
r=np.where((a.min(2)<225).sum(1)>3)[0]
a=np.where((a.min(2)>=248)[...,None],255,a).astype('uint8')
h=round(i.width*1016/1584); top=max(0,min(i.height-h,(r[0]+r[-1])//2-h//2))
Image.fromarray(a).crop((0,top,i.width,top+h)).save(sys.argv[2],quality=84,method=6)
