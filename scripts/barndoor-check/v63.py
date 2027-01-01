# coloured check sheet of a 1963 drawing: every key's shape with its own colour, the key written on the shape
import json,sys,io,cairosvg,colorsys,re
from PIL import Image
def sheet(f,out,W=2400):
    d=json.load(open(f)); C=d['frame']['crop']; s=d['frame']['scale']; w,h=(C[2]-C[0])*s,(C[3]-C[1])*s
    S=w/W; col={}
    svg=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}"><rect width="100%" height="100%" fill="white"/><path d="{d["lines"]}" fill="#444" fill-rule="evenodd"/>']
    for k,p in d.get('leaders',{}).items(): svg.append(f'<path d="{p}" fill="#e60"/>')
    for i,(k,p) in enumerate(d['parts'].items()):
        r,g,b=[int(225*c) for c in colorsys.hsv_to_rgb((i*.381966)%1,.85,1)]; col[k]=f'rgb({r},{g},{b})'; svg.append(f'<path d="{p}" fill="{col[k]}"/>')
    for k,pts in d['ends'].items():
        for x,y in pts[:4]: svg.append(f'<circle cx="{x}" cy="{y}" r="{4*S}" fill="red"/><text x="{x+6*S}" y="{y-4*S}" font-size="{19*S}" font-family="DejaVu Sans" font-weight="bold" stroke="white" stroke-width="{4*S}" paint-order="stroke" fill="{"#d00" if k in d["parts"] else "#00c"}">{k}</text>')
    svg.append('</svg>')
    Image.open(io.BytesIO(cairosvg.svg2png(''.join(svg).encode(),output_width=W))).convert('RGB').save(out); return d
if __name__=='__main__':
    for n in sys.argv[1:]: d=sheet(f'drawings/pdf-{int(n):03d}.json',f'/tmp/bd/v{int(n):03d}.png'); print(n,d['slug'],len(d['labels']),'labels',len(d['parts']),'shapes of',d['stats']['keys_found'])
