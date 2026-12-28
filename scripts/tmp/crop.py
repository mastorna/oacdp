import sys
from PIL import Image
f,x0,y0,x1,y1,s,out=sys.argv[1:]
im=Image.open(f); x0,y0,x1,y1=map(int,(x0,y0,x1,y1)); s=float(s)
im.crop((x0,y0,x1,y1)).resize((int((x1-x0)*s),int((y1-y0)*s))).save(out)
