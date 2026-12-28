import sys, os, json, glob, subprocess, tempfile, yaml
import numpy as np
from PIL import Image
sys.path.insert(0, '/home/claude/oacdp/scripts/parts')
import trace_drawing as T, trace_all as TA
PDF='/mnt/user-data/uploads/August_1963_VW_Transporter_Parts_List_1960-1967.pdf'
m=yaml.safe_load(open('/home/claude/oacdp/src/_data/parts/vw-tpl-1963-08/page-map.yml'))
pages={p['pdf_page']:p for p in m['pages']}
traced={json.load(open(f))['slug'] for f in glob.glob('/home/claude/work/drawings/pdf-*.json')}
used={int(os.path.basename(f)[4:7]) for f in glob.glob('/home/claude/work/drawings/pdf-*.json')}
tm=dict(np.load('/home/claude/work/drawings/glyphs.npz'))
cache={}
def ink_of(n):
    if n not in cache:
        with tempfile.TemporaryDirectory() as td:
            img,_=TA.page_image(PDF,n,td); cache[n]=np.array(Image.open(img).convert('L'))<128
    return cache[n]
out=[]
for i in m['illustrations']:
    if i['slug'] in traced: continue
    keys=set(TA.keys_of(i['slug'],i['number']))
    if len(keys)<3: out.append((i['number'],'too few keys in list',len(keys))); continue
    first=min(i['list_pdf_pages']) if i['list_pdf_pages'] else min(i['drawing_pdf_pages'])
    cands=[n for n in range(first-8, first+1) if n in pages and pages[n]['page_type'] in ('drawing','other') and n not in used] + [n for n in i['drawing_pdf_pages'] if n not in used]
    res=[]
    for n in sorted(set(cands)):
        rot,score,nums=T.best_turn(ink_of(n),keys,[90,0,270],tm)
        res.append((n,rot,score))
    best=max(res,key=lambda r:r[2]) if res else None
    out.append((i['number'],i['slug'],len(keys),res,best))
    print(out[-1],flush=True)
json.dump(out,open('/home/claude/work/drawings/find.json','w'))
