import json,sys,glob,subprocess,os,cairocffi as cairo
import numpy as np
from PIL import Image
n=int(sys.argv[1]); d=json.load(open('/home/claude/work/drawings/pdf-%03d.json'%n))
td='/tmp/ov%d'%n; os.makedirs(td,exist_ok=True); subprocess.run(['rm','-f']+glob.glob(td+'/*'))
subprocess.run(['pdfimages','-png','-f',str(n),'-l',str(n),'/mnt/user-data/uploads/August_1963_VW_Transporter_Parts_List_1960-1967.pdf',td+'/q'])
f=max(glob.glob(td+'/q*'),key=lambda f:Image.open(f).size[0]*Image.open(f).size[1])
im=Image.open(f).convert('L'); r=d['frame']['rotate']
im={0:im,90:im.rotate(-90,expand=True),270:im.rotate(90,expand=True)}[r]
x0,y0,x1,y1=d['frame']['crop']; im=im.crop((x0,y0,x1,y1)); s=0.5
im=im.resize((int(im.width*s),int(im.height*s))).convert('RGB')
im.save(td+'/b.png')
surf=cairo.ImageSurface.create_from_png(td+'/b.png'); c=cairo.Context(surf)
from cairocffi import Context
# parts shapes
for k,b in d['boxes'].items():
    c.set_source_rgba(0.2,0.5,0.9,0.25); c.rectangle(b[0],b[1],b[2]-b[0],b[3]-b[1]); c.fill()
for k,x,y in d['labels']:
    c.set_source_rgba(0.62,0.1,0.13,0.9); c.set_line_width(3); c.arc(x,y,16,0,6.3); c.stroke()
    c.move_to(x+18,y-12); c.set_font_size(16); c.show_text(str(k))
surf.write_to_png('/home/claude/work/shots/ov%d.png'%n)
