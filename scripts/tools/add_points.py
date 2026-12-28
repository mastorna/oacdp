# add_points.py PDF_PAGE "9@1371,165 10@1395,165 ..."  (positions on the overlay2 picture)
# Converts overlay positions to turned-page pixels, snaps each to the printed digits
# under it, and adds the rings to callout-review.yml.
import sys, json, re, tempfile, yaml
sys.path.insert(0, '/home/claude/oacdp/scripts/parts')
import numpy as np
from PIL import Image
from scipy import ndimage
import trace_all as A
n = int(sys.argv[1]); spec = sys.argv[2]
d = json.load(open(f'/home/claude/work/drawings/pdf-{n:03d}.json'))
c0, r0, c1, r1 = d['frame']['crop']
W, H = (c1 - c0) * 0.5, (r1 - r0) * 0.5
s = min(1800 / W, 1800 / H, 1.0)
rv = json.load(open(f'/home/claude/work/drawings/review/pdf-{n:03d}.json'))
with tempfile.TemporaryDirectory() as td:
    img, _ = A.page_image('/mnt/user-data/uploads/August_1963_VW_Transporter_Parts_List_1960-1967.pdf', n, td)
    g = np.array(Image.open(img).convert('L')) < 128
rot = rv['turn']
if rot: g = np.rot90(g, k=-(rot // 90))
lab, _ = ndimage.label(g, structure=np.ones((3, 3)))
obs = ndimage.find_objects(lab)
def snap(x, y, r=34):
    ys0, ys1, xs0, xs1 = max(0, y - r), y + r, max(0, x - r), x + r
    ids = set(np.unique(lab[ys0:ys1, xs0:xs1]).tolist()) - {0}
    bx = []
    for i in ids:
        sl = obs[i - 1]; h = sl[0].stop - sl[0].start; w = sl[1].stop - sl[1].start
        if 10 <= h <= 60 and w <= 45:
            bx.append((sl[1].start, sl[0].start, sl[1].stop, sl[0].stop))
    if not bx: return x, y, False
    x0 = min(b[0] for b in bx); y0 = min(b[1] for b in bx); x1 = max(b[2] for b in bx); y1 = max(b[3] for b in bx)
    return int((x0 + x1) / 2), int((y0 + y1) / 2), True
tf = '/home/claude/oacdp/data/parts/vw-tpl-1963-08/callout-review.yml'
text = open(tf).read(); doc = yaml.safe_load(text)
pg = doc['pages'].setdefault(n, {}); adds = pg.setdefault('add_labels', [])
out = []
for tok in spec.split():
    m = re.match(r'^([A-C]?\d+)@(\d+),(\d+)$', tok)
    if not m: sys.exit('bad ' + tok)
    k, ox, oy = m.group(1), int(m.group(2)), int(m.group(3))
    x = int(c0 + ox / s / 0.5); y = int(r0 + oy / s / 0.5)
    x, y, ok = snap(x, y)
    key = int(k) if k.isdigit() else k[0] + ' ' + k[1:]
    if not any(str(a[0]) == str(key) and abs(a[1] - x) < 40 and abs(a[2] - y) < 40 for a in adds):
        adds.append([key, x, y])
    out.append(f'{k}{"" if ok else "?"}')
head = text.split('\npages:')[0]
open(tf, 'w').write(head + '\n' + yaml.safe_dump({'pages': doc['pages']}, sort_keys=True, default_flow_style=None, width=140))
print(n, 'added', ' '.join(out), '(? = no digits found under the point)')
