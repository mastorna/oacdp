# strips.py ROWS.json OUTPREFIX : numbered crops of sampled rows, no values shown
import json,sys
from PIL import Image,ImageDraw,ImageFont
from img import page
rows=json.load(open(sys.argv[1])); out=sys.argv[2]
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',34)
sheets=[];cur=[];H=0
for i,r in enumerate(rows,1):
    im=page(r['pdf_page']); w,h=im.size
    b=r.get('bbox_px')
    if not b: print('no bbox',i,r['pdf_page'],r['row_order']); continue
    y0,y1=max(0,b[1]-22),min(h,b[3]+22)
    c=im.crop((int(w*.05),y0,int(w*.97),y1)); s=1500/c.width; c=c.resize((1500,int(c.height*s)),Image.LANCZOS)
    t=Image.new('L',(1560,c.height+8),255); t.paste(c,(60,0)); d=ImageDraw.Draw(t); d.text((2,2),str(i),0,font=F); d.line((0,c.height+4,1560,c.height+4),120,4)
    if H+t.height>1500: sheets.append(cur);cur=[];H=0
    cur.append(t);H+=t.height
sheets.append(cur)
for k,s in enumerate(sheets):
    S=Image.new('L',(1560,sum(t.height for t in s)),255);y=0
    for t in s: S.paste(t,(0,y));y+=t.height
    S.save(f'{out}-{k+1:02d}.png'); print(k+1,S.size,len(s))
