# zoom on the coloured result: trz.py PAGE x0 y0 x1 y1 OUT W  (original pixels)
import json,sys,io,cairosvg,colorsys
n,x0,y0,x1,y1=map(int,sys.argv[1:6]); d=json.load(open(f'bd-drawings/pdf-{n:03d}.json')); f=d['frame']; b=1; C=f['crop'];s=f['scale']
t=lambda x,y:((x*b-C[0])*s,(y*b-C[1])*s); a=t(x0,y0);z=t(x1,y1); S=(z[0]-a[0])/int(sys.argv[7])
svg=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{a[0]} {a[1]} {z[0]-a[0]} {z[1]-a[1]}"><rect x="-99" y="-99" width="9999" height="9999" fill="white"/>']
for i,(k,p) in enumerate(d['parts'].items()):
    r,g,bb=[int(235*c) for c in colorsys.hsv_to_rgb((i*.381966)%1,.75,1)]; svg.append(f'<path d="{p}" fill="rgb({r},{g},{bb})"/>')
svg.append(f'<path d="{d["lines"]}" fill="#555" fill-rule="evenodd"/>')
for k,pts in d['ends'].items():
    for x,y in pts: svg.append(f'<circle cx="{x}" cy="{y}" r="{3*S}" fill="red"/><text x="{x+5*S}" y="{y-3*S}" font-size="{15*S}" font-family="DejaVu Sans" font-weight="bold" fill="{"#d00" if k in d["parts"] else "#00c"}">{k}</text>')
svg.append('</svg>'); open(sys.argv[6],'wb').write(cairosvg.svg2png(''.join(svg).encode(),output_width=int(sys.argv[7])))
