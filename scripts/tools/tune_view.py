# tune_view.py PDF [x0 y0 x1 y1] [scale] : turned scan + traced shapes + rings + grid (turned px)
import json,sys,glob,subprocess,os,re
import cairocffi as cairo
import numpy as np
from PIL import Image
n=int(sys.argv[1]); d=json.load(open('/home/claude/work/drawings/pdf-%03d.json'%n))
td='/tmp/tv%d'%n; os.makedirs(td,exist_ok=True)
if not os.path.exists(td+'/turned.png'):
    subprocess.run(['pdfimages','-png','-f',str(n),'-l',str(n),'/mnt/user-data/uploads/August_1963_VW_Transporter_Parts_List_1960-1967.pdf',td+'/q'])
    f=max(glob.glob(td+'/q*'),key=lambda f:Image.open(f).size[0]*Image.open(f).size[1])
    im=Image.open(f).convert('L'); r=d['frame']['rotate']
    im={0:im,90:im.rotate(-90,expand=True),270:im.rotate(90,expand=True)}[r]; im.save(td+'/turned.png')
im=Image.open(td+'/turned.png')
X0,Y0,X1,Y1=d['frame']['crop']
box=[int(v) for v in sys.argv[2:6]] if len(sys.argv)>=6 else [X0,Y0,X1,Y1]
sc=float(sys.argv[6]) if len(sys.argv)>6 else 1700/(box[2]-box[0])
W=int((box[2]-box[0])*sc); H=int((box[3]-box[1])*sc)
bg=im.crop(box).resize((W,H)).convert('RGB'); a=np.array(bg); a=(255-(255-a)*0.35).astype(np.uint8)
Image.fromarray(a).save(td+'/bg.png')
surf=cairo.ImageSurface.create_from_png(td+'/bg.png'); c=cairo.Context(surf)
# user -> turned px: X0 + u*2 ; -> view: (tp - box0)*sc
tv=lambda u,v: ((X0+u*2-box[0])*sc,(Y0+v*2-box[1])*sc)
def draw(path):
    for sub in re.findall(r'M([^MZ]*)Z',path):
        v=list(map(float,sub.split())); c.move_to(*tv(v[0],v[1]))
        for i in range(2,len(v),2): c.line_to(*tv(v[i],v[i+1]))
        c.close_path()
c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
cols=[(0.85,0.1,0.1),(0.1,0.4,0.95),(0.1,0.65,0.2),(0.9,0.5,0),(0.6,0.1,0.75),(0,0.6,0.6)]
for i,(k,p) in enumerate(sorted(d['parts'].items())):
    c.set_source_rgba(*cols[i%6],0.75); draw(p); c.fill()
    b=d['boxes'][k]; x,y=tv(b[0],b[1]); c.move_to(x,y-3); c.set_font_size(18); c.set_source_rgb(*cols[i%6]); c.show_text('['+k+']')
for k,u,v in d['labels']:
    x,y=tv(u,v); c.new_path(); c.set_source_rgba(0.62,0.1,0.13,0.9); c.set_line_width(2); c.arc(x,y,13,0,6.3); c.stroke()
    c.move_to(x+14,y+16); c.set_font_size(13); c.show_text(str(k))
step=100 if (box[2]-box[0])<1500 else 250
c.set_font_size(11)
for gx in range((box[0]//step+1)*step, box[2], step):
    x=(gx-box[0])*sc; c.set_source_rgba(0,0.5,1,0.35); c.set_line_width(1); c.move_to(x,0); c.line_to(x,H); c.stroke(); c.set_source_rgb(0,0.3,0.8); c.move_to(x+2,12); c.show_text(str(gx))
for gy in range((box[1]//step+1)*step, box[3], step):
    y=(gy-box[1])*sc; c.set_source_rgba(0,0.5,1,0.35); c.move_to(0,y); c.line_to(W,y); c.stroke(); c.set_source_rgb(0,0.3,0.8); c.move_to(2,y-2); c.show_text(str(gy))
out='/home/claude/work/shots/tv-%d.png'%n; surf.write_to_png(out); print(out, W,H, 'crop',d['frame'])
