import sys, json, numpy as np
sys.path.insert(0, '/home/claude/oacdp/scripts/parts')
import trace_drawing as T
tm = dict(np.load('/home/claude/work/drawings/glyphs.npz'))
L = json.load(open('/tmp/bd/labels.json'))
for n in ('186', '194'):
    tune = {"turn": 0, "add_labels": L[n], "drop_labels": [[21, 244, 1536], [20, 244, 1536]]}
    res = T.trace(f'/tmp/bd/{n}-bw.png', int(n), {"999"}, tm, 0, tune)
    res.pop('review', None)
    json.dump(res, open(f'/tmp/bd/pdf-{n}.json', 'w'), separators=(',', ':'))
    print(n, {k: v for k, v in res['stats'].items() if k != 'method'}, res['frame'])
