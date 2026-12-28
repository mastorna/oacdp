# drop_points.py PDF_PAGE "ox,oy ox,oy" : drop the ring nearest each overlay position
import sys, json, yaml
n = int(sys.argv[1])
d = json.load(open(f'/home/claude/work/drawings/pdf-{n:03d}.json'))
c0, r0, c1, r1 = d['frame']['crop']; W, H = (c1 - c0) * 0.5, (r1 - r0) * 0.5
s = min(1800 / W, 1800 / H, 1.0)
tf = '/home/claude/oacdp/data/parts/vw-tpl-1963-08/callout-review.yml'
text = open(tf).read(); doc = yaml.safe_load(text)
pg = doc['pages'].setdefault(n, {}); drops = pg.setdefault('drop_labels', [])
for tok in sys.argv[2].split():
    ox, oy = map(int, tok.split(','))
    ux, uy = ox / s, oy / s
    k, x, y = min(d['labels'], key=lambda l: (l[1] - ux) ** 2 + (l[2] - uy) ** 2)
    tx, ty = int(c0 + x * 2), int(r0 + y * 2)
    key = int(k) if str(k).isdigit() else k
    drops.append([key, tx, ty]); print('drop', k, 'at', tx, ty)
head = text.split('\npages:')[0]
open(tf, 'w').write(head + '\n' + yaml.safe_dump({'pages': doc['pages']}, sort_keys=True, default_flow_style=None, width=140))
