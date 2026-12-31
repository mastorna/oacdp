import yaml,random,json,numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage
R='/home/claude/oacdp/data/parts/vw-5054/page-readings/'; I='/home/claude/oacdp-page-images/5054part/'
random.seed(5230); cand=[]
import os
for n in [*range(87,134),*range(171,185),*range(209,243),*range(473,477)]:
    f=R+f'b{n}.yml'
    if not os.path.exists(f): continue
    rows=[r for r in yaml.safe_load(open(f))['rows'] if 'heading' not in r and r['part_no']]
    a=np.array(Image.open(I+f'{n:03d}.webp').convert('L'))<128; H,W=a.shape
    s=a[400:H-250]; s=(s|np.roll(s,1,1)|np.roll(s,-1,1)).mean(0); xs=np.where(s>.72)[0]; g=[]
    for x in xs:
        if g and x-g[-1][-1]<=6: g[-1].append(x)
        else: g.append([x])
    th=[np.mean(q) for q in g if len(q)>=6 and 850<np.mean(q)<1200]
    if not th: continue
    left=[np.mean(q) for q in g if np.mean(q)<th[0]-60]
    if len(left)<2: continue
    col=a[270:H-170,int(left[-2])+12:int(left[-1])-8]; lab,k=ndimage.label(ndimage.binary_dilation(col,np.ones((3,31)))); ys=[]
    for o in ndimage.find_objects(lab):
        if 14<o[0].stop-o[0].start<45 and o[1].stop-o[1].start>75: ys.append(270+(o[0].start+o[0].stop)//2)
    ys.sort()
    if len(ys)!=len(rows): continue
    for i,(r,y) in enumerate(zip(rows,ys)): cand.append((n,i,y,int(left[-2])-110,r))
print(len(cand),'candidate rows on',len({c[0] for c in cand}),'pages')
S=random.sample(cand,40); S.sort(key=lambda c:(c[0],c[1]))
for part in range(4):
    im=Image.new('L',(2000,10*165),255); D=ImageDraw.Draw(im)
    for j,(n,i,y,x0,r) in enumerate(S[part*10:part*10+10]):
        c=Image.open(I+f'{n:03d}.webp').convert('L').crop((max(0,x0),y-28,max(0,x0)+1940,y+122)); im.paste(c,(60,j*165+5)); D.text((2,j*165+20),f'{part*10+j+1}',fill=0)
        D.line((0,j*165,2000,j*165),fill=0)
    im.save(f'/tmp/bd/s{part}.png')
json.dump([(n,i,r['key'],r['part_no'],r['english'],r['more'],r['qty']) for n,i,y,x0,r in S],open('sample.json','w'))
