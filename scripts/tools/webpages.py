# Make web-sized page images from pdfimages output (originals untouched).
# Picks the largest image per PDF page, scales by the same factor for every page
# (1600 px for a standard 2540 px-wide page), thresholds and despeckles to 1-bit PNG.
import subprocess, sys, os
from PIL import Image, ImageFilter
pdf, raw, out = sys.argv[1:4]
lst = subprocess.run(['pdfimages','-list',pdf],capture_output=True,text=True).stdout.splitlines()[2:]
best = {}
for i, line in enumerate(lst):
    f = line.split(); page, w, h = int(f[0]), int(f[3]), int(f[4])
    if page not in best or w*h > best[page][1]: best[page] = (int(f[1]), w*h)
factor = 1600/2540
part, parts = int(sys.argv[4]), int(sys.argv[5])
for page in sorted(best)[part::parts]:
    dst = os.path.join(out, 'page-%03d.png' % page)
    if os.path.exists(dst): continue
    src = os.path.join(raw, 'p-%03d.png' % best[page][0])
    im = Image.open(src).convert('L')
    s = im.resize((max(1,round(im.width*factor)), max(1,round(im.height*factor))), Image.LANCZOS)
    s.point(lambda v: 255 if v > 150 else 0).filter(ImageFilter.MedianFilter(3)).convert('1').save(dst)
print('done part', part, len(best))
