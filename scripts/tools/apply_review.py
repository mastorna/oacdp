# apply_review.py PDF_PAGE "U7=24 U9=23 R1=33 R13=x" [--note TEXT]
# U#=N: add a ring N at that unread mark; R#=N: the risky reading is N (x = not a number)
import sys, json, yaml, re
n = int(sys.argv[1]); ans = sys.argv[2]
note = sys.argv[4] if len(sys.argv) > 4 and sys.argv[3] == '--note' else None
r = json.load(open(f'/home/claude/work/drawings/review/pdf-{n:03d}.json'))
tf = '/home/claude/oacdp/data/parts/vw-tpl-1963-08/callout-review.yml'
text = open(tf).read()
doc = yaml.safe_load(text)
pg = doc['pages'].setdefault(n, {})
pass
adds = pg.setdefault('add_labels', []); drops = pg.setdefault('drop_labels', [])
def kv(s): return int(s) if s.isdigit() else s[0] + ' ' + s[1:] if re.match(r'^[A-C]\d+$', s) else s
def centre(b): return int((b[0] + b[2]) / 2), int((b[1] + b[3]) / 2)
def has_add(k, x, y): return any(str(a[0]) == str(k) and abs(a[1] - x) < 40 and abs(a[2] - y) < 40 for a in adds)
for tok in ans.split():
    m = re.match(r'^([UR])(\d+)=(\S+)$', tok)
    if not m: sys.exit('bad answer ' + tok)
    kind, i, v = m.group(1), int(m.group(2)), m.group(3)
    if kind == 'U':
        x, y = centre(r['unread'][i][:4])
        if v != 'x' and not has_add(kv(v), x, y): adds.append([kv(v), x, y])
    else:
        k, b = r['risky'][i]; x, y = centre(b)
        if v == k: continue
        drops.append([kv(k.replace(' ', '')) if ' ' not in k else k, x, y])
        if v != 'x' and not has_add(kv(v), x, y): adds.append([kv(v), x, y])
if not adds: pg.pop('add_labels')
if not drops: pg.pop('drop_labels')
# write back, keeping the header comments
head = text.split('\npages:')[0]
body = yaml.safe_dump({'pages': doc['pages']}, sort_keys=True, default_flow_style=None, width=140)
open(tf, 'w').write(head + '\n' + body)
print(n, 'adds', len(adds), 'drops', len(drops))
