import json,sys,io,cairosvg,yaml
from PIL import Image,ImageDraw,ImageFont
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',14)
tiles=[]
for n in map(int,sys.argv[2:]):
    d=json.load(open(f'/home/claude/work/bd-drawings/pdf-{n:03d}.json')); C=d['frame']['crop']; W,H=(C[2]-C[0])/2,(C[3]-C[1])/2
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}"><rect width="100%" height="100%" fill="white"/><path fill-rule="evenodd" d="{d["lines"]}{"".join(d["parts"].values())}"/></svg>'
    im=Image.open(io.BytesIO(cairosvg.svg2png(svg.encode(),output_width=int(W*4)))).convert('RGB')
    for k,x,y in sorted(d['labels'],key=lambda l:int(l[0])): tiles.append((f'{k}',im.crop((int(x*4-52),int(y*4-28),int(x*4+52),int(y*4+28))).resize((60,33))))
cols=30; S=Image.new('RGB',(cols*64,((len(tiles)+cols-1)//cols)*52),'white'); D=ImageDraw.Draw(S)
for i,(k,t) in enumerate(tiles):
    X,Y=(i%cols)*64,(i//cols)*52; S.paste(t,(X,Y+16)); D.text((X,Y),k,fill='red',font=F)
S.save(sys.argv[1]); print(S.size,len(tiles))
