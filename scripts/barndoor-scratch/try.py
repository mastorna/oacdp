import sys, json, time, numpy as np
sys.path.insert(0, '/home/claude/oacdp/scripts/parts')
import trace_drawing as T
from PIL import Image
tm = dict(np.load('/home/claude/work/drawings/glyphs.npz'))
for n, keys in ((186, range(1, 34)), (194, range(1, 60))):
    # grey scan: make a clean black and white copy for the tracer
    im = Image.open(f'/tmp/bd/{n}.png').convert('L')
    a = np.array(im); bw = Image.fromarray(((a > 150) * 255).astype('uint8'))
    bw.save(f'/tmp/bd/{n}-bw.png')
    t0 = time.time()
    res = T.trace(f'/tmp/bd/{n}-bw.png', n, set(str(k) for k in keys), tm, 0, None)
    if not res: print(n, 'none'); continue
    res.pop('review', None)
    json.dump(res, open(f'/tmp/bd/pdf-{n}.json', 'w'), separators=(',', ':'))
    print(n, res['stats'], round(time.time() - t0), 's', sorted({l[0] for l in res['labels']}, key=int))
