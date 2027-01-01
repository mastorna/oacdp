v4/bin/python - "$@" <<'P'
import sys
from PIL import Image
i=[Image.open(f'/tmp/bd/tr-{n}.png') for n in sys.argv[2:]]; i=[x.crop((0,90,x.width,int(x.height*.9))) for x in i]; w=Image.new('RGB',(1900,sum(x.height for x in i))); y=0
for x in i: w.paste(x,(0,y)); y+=x.height
w.resize((1400,int(w.height*1400/1900))).save(sys.argv[1])
P
