import json,sys,glob,subprocess,os,re
import cairocffi as cairo
from PIL import Image
n=int(sys.argv[1]); d=json.load(open('/home/claude/work/drawings/pdf-%03d.json'%n))
W=int((d['frame']['crop'][2]-d['frame']['crop'][0])*0.5); H=int((d['frame']['crop'][3]-d['frame']['crop'][1])*0.5)
surf=cairo.ImageSurface(cairo.FORMAT_RGB24,W,H); c=cairo.Context(surf); c.set_source_rgb(1,1,1); c.paint()
def draw(path):
    for sub in re.findall(r'M([^MZ]*)Z',path):
        v=list(map(float,sub.split())); c.move_to(v[0],v[1])
        for i in range(2,len(v),2): c.line_to(v[i],v[i+1])
        c.close_path()
c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
c.set_source_rgb(0.55,0.55,0.55); draw(d['lines']); c.fill()
cols=[(0.8,0.1,0.1),(0.1,0.4,0.9),(0.1,0.6,0.2),(0.8,0.5,0),(0.6,0.1,0.7),(0,0.6,0.6)]
for i,(k,p) in enumerate(sorted(d['parts'].items())):
    c.set_source_rgb(*cols[i%6]); draw(p); c.fill()
    b=d['boxes'][k]; c.move_to(b[0],b[1]-4); c.set_font_size(22); c.show_text(k)
for k,x,y in d['labels']:
    c.new_path(); c.set_source_rgba(0.62,0.1,0.13,0.8); c.set_line_width(2); c.arc(x,y,15,0,6.3); c.stroke()
out=sys.argv[2] if len(sys.argv)>2 else '/home/claude/work/shots/ov2-%d.png'%n
surf.write_to_png(out)
im=Image.open(out); im.thumbnail((1800,1800)); im.save(out)
