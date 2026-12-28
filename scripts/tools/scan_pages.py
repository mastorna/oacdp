import sys, os, json, glob, tempfile, yaml
import numpy as np
from PIL import Image
sys.path.insert(0, '/home/claude/oacdp/scripts/parts')
import trace_drawing as T, trace_all as TA
PDF='/mnt/user-data/uploads/August_1963_VW_Transporter_Parts_List_1960-1967.pdf'
m=yaml.safe_load(open('/home/claude/oacdp/src/_data/parts/vw-tpl-1963-08/page-map.yml'))
used={int(os.path.basename(f)[4:7]) for f in glob.glob('/home/claude/work/drawings/pdf-*.json')} | {138,315,373,553,639,641,721,733}
tm=dict(np.load('/home/claude/work/drawings/glyphs.npz'))
universe=set(range(1,160))|{f"{L} {n}" for L in "ABC" for n in range(1,100)}
res={}
for p in m['pages']:
    n=p['pdf_page']
    if n in used or p['page_type'] not in ('drawing','other'): continue
    try:
        with tempfile.TemporaryDirectory() as td:
            img,_=TA.page_image(PDF,n,td); ink=np.array(Image.open(img).convert('L'))<128
    except ValueError:
        continue
    if ink.mean()<0.012: continue
    best=None
    for rot in (90,0,270):
        ks=sorted({str(x['k']) for x in T.read_numbers(T.turned(ink,rot),universe,tm)})
        if best is None or len(ks)>len(best[1]): best=(rot,ks)
    res[n]=best; print(n,best[0],len(best[1]),flush=True)
json.dump(res,open('/home/claude/work/drawings/scan.json','w'))
