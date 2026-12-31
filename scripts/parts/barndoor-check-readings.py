"""Check Barndoor list-page readings against the scans, without reading them.

usage: python3 barndoor-check-readings.py READINGS_DIR IMAGE_DIR PAGE ...

READINGS_DIR holds bNNN.yml, IMAGE_DIR the page images (5054part/ in
oacdp-page-images). Part numbers are read again by tesseract (4 and 1 count as
the same: it mixes them up in this typeface). Quantity cells are measured: a
dash is short, a digit is tall. It can't tell a 1 from a 2.
A difference is a reason to look at the page, not proof of a mistake: when the
script misses a printed line, the lines after it on that page are compared with
the wrong ones ("ROWS scan 8 reading 9").
"""
import sys,re,subprocess,io,yaml,numpy as np
from PIL import Image
from scipy import ndimage
D, I = sys.argv[1] + '/', sys.argv[2] + '/'
def ocr(im,psm):
    b=io.BytesIO(); im.save(b,'PNG')
    return [l.split('\t') for l in subprocess.run(['tesseract','-','-','--psm',str(psm),'tsv'],input=b.getvalue(),capture_output=True).stdout.decode().splitlines()[1:]]
bad=0;nrow=0;ncell=0
for n in sys.argv[3:]:
    p=D+f'b{n}.yml'; rows=[r for r in yaml.safe_load(open(p))['rows'] if 'heading' not in r]
    im=Image.open(I+f'{int(n):03d}.webp').convert('L'); a=np.array(im)<128; H,W=a.shape
    def rules(y0,y1):
        s=a[y0:y1]; s=(s|np.roll(s,1,1)|np.roll(s,-1,1)).mean(0); xs=np.where(s>.72)[0]; g=[]
        for x in xs:
            if g and x-g[-1][-1]<=6: g[-1].append(x)
            else: g.append([x])
        return [(float(np.mean(q)),len(q)) for q in g]
    rl=rules(400,H-250); thick=[x for x,w in rl if w>=6]
    # heavy rule left of grid lies past 850; heavy rule right of grid ~925 further
    L=[x for x in thick if 850<x<1200] or [x for x,w in rl if w>=3 and 850<x<1200][:1]  # a broken rule reads as thinner
    if not L: print(n,'no grid rule',rl); continue
    gx0=L[0]; R=[x for x in thick if 850<x-gx0<1000] or [x for x,w in rl if w>=5 and 850<x-gx0<1000]; gx1=R[-1] if R else gx0+950
    # find rows: tall/dash marks per cell, using even cells (24)
    cw=(gx1-gx0)/24
    # text rows: y where leaders/part numbers start -> use part column between rule 2 and 3
    left=[x for x,w in rl if x<gx0-60]; pc0,pc1=(left[-2],left[-1]) if len(left)>=2 else (gx0-790,gx0-620)
    col=a[270:H-170,int(pc0)+12:int(pc1)-8]; lab,k=ndimage.label(ndimage.binary_dilation(col,np.ones((3,31))))
    ys=[]
    for s in ndimage.find_objects(lab):
        h=s[0].stop-s[0].start; w=s[1].stop-s[1].start
        if 14<h<45 and w>75: ys.append(270+(s[0].start+s[0].stop)//2)
    ys.sort(); y2=[]
    for y in ys:
        if not y2 or y-y2[-1]>25: y2.append(y)
    nr=[r for r in rows if r['part_no']]
    if len(y2)!=len(nr): print(f'p{n}: ROWS scan {len(y2)} reading {len(nr)}')
    for r,y in zip(nr,y2):
        nrow+=1
        strip=im.crop((int(pc0)+8,y-26,int(pc1)-4,y+26)); strip=strip.resize((strip.width*2,strip.height*2))
        t=''.join(w[11] for w in ocr(strip,7) if len(w)>11); t=re.sub(r'[^0-9A-Za-z]','',t); want=r['part_no'].replace(' ','')
        if t.upper().replace('4','1')!=want.upper().replace('4','1'): print(f'p{n} pn read {want} ocr {t}')
        # grid
        got=''
        rr=rules(max(280,y-120),min(H-180,y+150)); xs=[x for x,w in rr if gx0-6<=x<=gx1+6]
        for c in range(24):
            x0=gx0+cw*c; x1=x0+cw
            # snap to nearest rules
            sn=lambda x:min([q for q in xs if abs(q-x)<14] or [x],key=lambda q:abs(q-x))
            l=int(sn(x0))+(7 if c==0 else 4); rgt=int(sn(x1))-(6 if c==23 else 3)
            cell=a[y-28:y+30,l:rgt]; lb,k=ndimage.label(cell,np.ones((3,3)))
            hs=[s[0].stop-s[0].start for i,s in enumerate(ndimage.find_objects(lb)) if (lb[s]==i+1).sum()>18 and s[1].stop-s[1].start<cell.shape[1]]
            got+='#' if hs and max(hs)>=14 else ('-' if hs else '.')
        want=''.join('.' if q=='' else '-' if q in '–-' else '#' for q in r['qty'])
        ncell+=24
        if '.' not in want and got.replace('.','-')!=want: bad+=1; print(f'p{n} {r["part_no"]} grid read {want}\n{"":>20}scan {got}')
print('rows',nrow,'cells',ncell,'grid rows differing',bad)
