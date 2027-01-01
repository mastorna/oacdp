# check sheet: number, pointer line and part in one colour; grey number = no part of its own
import json,sys,io,cairosvg,colorsys,numpy as np
from PIL import Image
def sheet(n,W=1900,src='drawings'):
    d=json.load(open(f'{src}/pdf-{n:03d}.json')); C=d['frame']['crop']; s=d['frame']['scale']; w,h=(C[2]-C[0])*s,(C[3]-C[1])*s
    m=json.load(open('q63/meta.json'))[str(n)]; x0,y0,x1,y1,W=(m[k] for k in('x0','y0','x1','y1','W')); w,h=x1-x0,y1-y0
    S=w/W; col={}; ks=list(d['parts'])
    pal=[(200,0,0),(0,80,230),(0,140,0),(200,0,190),(215,120,0),(0,150,170),(110,50,200),(130,110,0)]
    for i,k in enumerate(sorted(ks,key=lambda k:(len(k),k))): col[k]='rgb(%d,%d,%d)'%pal[i%8]
    g=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0} {y0} {w} {h}"><rect x="{x0}" y="{y0}" width="{w}" height="{h}" fill="white"/>']
    for k,x,y in d['labels']:
        k=str(k); c=col.get(k); g.append(f'<circle cx="{x}" cy="{y}" r="17" fill="{c or "none"}" fill-opacity=".35" stroke="{c or "#999"}" stroke-width="{1 if c else 2}"/>')
    g.append(f'<path d="{d["lines"]}" fill="#777" fill-rule="evenodd"/>')
    for k,p in d.get('leaders',{}).items(): g.append(f'<path d="{p}" fill="{col.get(k,"#000")}" fill-rule="evenodd"/>')
    for k,p in d['parts'].items(): g.append(f'<path d="{p}" fill="{col[k]}" fill-rule="evenodd"/>')
    for k,pts in d['ends'].items():
        for x,y in pts: g.append(f'<circle cx="{x}" cy="{y}" r="{3.2*S}" fill="{col.get(k,"#000")}"/>')
    for gx in range(100,W,100): g.append(f'<text x="{x0+gx*S}" y="{y0+12*S}" font-size="{12*S}" fill="#06c" font-family="DejaVu Sans">{gx}</text>')
    for gy in range(100,int(h/S),100): g.append(f'<text x="{x0+2*S}" y="{y0+gy*S}" font-size="{12*S}" fill="#06c" font-family="DejaVu Sans">{gy}</text>')
    g.append('</svg>'); Image.open(io.BytesIO(cairosvg.svg2png(''.join(g).encode(),output_width=W))).convert('RGB').save(f'/tmp/bd/w{n:03d}.png')
if __name__=='__main__':
    for n in map(int,sys.argv[1:]): sheet(n)
