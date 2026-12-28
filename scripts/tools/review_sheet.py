# review_sheet.py PDF_PAGE OUT.png : crops of unread marks (U#) and risky readings (R#: reading)
import sys, json, tempfile, os
sys.path.insert(0, '/home/claude/oacdp/scripts/parts')
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import trace_all as A, trace_drawing as T
n = int(sys.argv[1]); out = sys.argv[2]
r = json.load(open(f'/home/claude/work/drawings/review/pdf-{n:03d}.json'))
with tempfile.TemporaryDirectory() as td:
    img, _ = A.page_image('/mnt/user-data/uploads/August_1963_VW_Transporter_Parts_List_1960-1967.pdf', n, td)
    g = np.array(Image.open(img).convert('L'))
rot = r['turn']
g = np.rot90(g, k=-(rot // 90)) if rot else g
im = Image.fromarray(g)
items = ([] if 'ronly' in sys.argv else [('U%d' % i, b[:4], b[4] if len(b) > 4 else '') for i, b in enumerate(r['unread'])]) + \
        [('R%d' % i, b, k) for i, (k, b) in enumerate(r['risky'])]
CW, CH = 190, 120
cols = 8
rows = (len(items) + cols - 1) // cols
sheet = Image.new('L', (cols * CW, max(1, rows) * CH), 255)
d = ImageDraw.Draw(sheet)
try:
    f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 15)
except Exception:
    f = None
for i, (lab, b, txt) in enumerate(items):
    x0, y0, x1, y1 = b
    p = 28
    c = im.crop((x0 - p, y0 - p, x1 + p, y1 + p))
    c.thumbnail((CW - 10, CH - 26))
    X, Y = (i % cols) * CW, (i // cols) * CH
    sheet.paste(c, (X + 5, Y + 22))
    d.text((X + 4, Y + 3), f'{lab}  {txt}', fill=0, font=f)
    d.rectangle((X, Y, X + CW - 1, Y + CH - 1), outline=170)
sheet.save(out)
print(len(items), 'items')
