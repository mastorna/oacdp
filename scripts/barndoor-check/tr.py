import json,sys,io,cairosvg,colorsys
from PIL import Image
for n in map(int,sys.argv[1:]):
    d=json.load(open(f'bd-drawings/pdf-{n:03d}.json')); f=d['frame']
    if n==int(sys.argv[1]): print(f)
    C=f.get('crop'); s=f.get('scale',1); W=(C[2]-C[0])*s; H=(C[3]-C[1])*s
    if f.get('rotate'): W,H=H,W
    svg=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}"><rect width="100%" height="100%" fill="white"/>']
    for i,(k,p) in enumerate(d['parts'].items()):
        r,g,b=[int(255*c) for c in colorsys.hsv_to_rgb((i*.381966)%1,.55,1)]
        svg.append(f'<path d="{p}" fill="rgb({r},{g},{b})" fill-opacity=".75"/>')
    svg.append(f'<path d="{d["lines"]}" fill="black" fill-rule="evenodd"/>')
    if n==int(sys.argv[1]): print(d['labels'][:2], list(d['ends'].items())[:2])
    for k,pts in d['ends'].items():
        for x,y in pts: svg.append(f'<circle cx="{x}" cy="{y}" r="3" fill="red"/><text x="{x+4}" y="{y-3}" font-size="11" font-family="DejaVu Sans" font-weight="bold" fill="{"#d00" if k in d["parts"] else "#06c"}">{k}</text>')
    svg.append('</svg>')
    a=Image.open(io.BytesIO(cairosvg.svg2png(''.join(svg).encode(),output_width=1900))).convert('RGB')
    a.save(f'/tmp/bd/tr-{n}.png')
