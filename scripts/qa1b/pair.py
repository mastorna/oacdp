import sys
from PIL import Image
i=[Image.open(f'/tmp/bd/w{int(n):03d}.png') for n in sys.argv[2:]]; i=[x.resize((950,int(x.height*950/x.width))) for x in i]; H=[0,0]; pos=[]
for x in i: j=0 if H[0]<=H[1] else 1; pos.append((j*950,H[j])); H[j]+=x.height
w=Image.new('RGB',(1900,max(H)),'white')
for x,p in zip(i,pos): w.paste(x,p)
w.save(sys.argv[1])
