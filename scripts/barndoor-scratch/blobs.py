import sys, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
n = sys.argv[1]
a = np.array(Image.open(f'/tmp/bd/{n}.png').convert('L'))
ink = a < 120
sc = a.shape[1] / 2300.0
lab, k = ndimage.label(ink)
ob = ndimage.find_objects(lab)
cand = []
for i, s in enumerate(ob):
    h = s[0].stop - s[0].start; w = s[1].stop - s[1].start
    if 14 * sc <= h <= 34 * sc and 3 * sc <= w <= 30 * sc:
        fill = (lab[s] == i + 1).mean()
        if 0.15 < fill < 0.8: cand.append((s[1].start, s[0].start, s[1].stop, s[0].stop))
# group glyphs into numbers: same baseline, gap < 12 px
cand.sort()
groups = []
for b in cand:
    for g in groups:
        x0, y0, x1, y1 = g
        if abs(b[1] - y0) < 10 * sc and abs(b[3] - y1) < 10 * sc and 0 <= b[0] - x1 < 14 * sc:
            g[:] = [x0, min(y0, b[1]), b[2], max(y1, b[3])]; break
    else:
        groups.append(list(b))
groups = [g for g in groups if g[2] - g[0] <= 60 * sc]
groups.sort(key=lambda g: (g[1] // int(40 * sc), g[0]))
# top header and footer areas excluded
H, W = a.shape
groups = [g for g in groups if g[1] > 0.1 * H and g[3] < 0.88 * H]
im = Image.fromarray(a).convert('RGB')
tiles = []
for j, (x0, y0, x1, y1) in enumerate(groups):
    m = int(22 * sc) + 2; c = im.crop((x0 - m, y0 - m, x1 + m, y1 + m)).resize((140, 100))
    t = Image.new('RGB', (140, 120), 'white'); t.paste(c, (0, 20)); ImageDraw.Draw(t).text((2, 2), str(j), fill='red')
    tiles.append(t)
cols = 10
sheet = Image.new('RGB', (cols * 145, ((len(tiles) + cols - 1) // cols) * 125), 'white')
for j, t in enumerate(tiles): sheet.paste(t, ((j % cols) * 145, (j // cols) * 125))
sheet.save(f'/tmp/bd/sheet-{n}.png')
import json; json.dump(groups, open(f'/tmp/bd/groups-{n}.json', 'w'))
print(len(groups))
