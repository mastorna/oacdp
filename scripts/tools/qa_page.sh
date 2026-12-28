#!/bin/bash
# qa_page.sh PDF : one picture: overlay on top, risky readings below
n=$1; cd /home/claude/oacdp
python3 /home/claude/tools/overlay2.py $n /home/claude/work/shots/ov-$n.png
python3 -I /home/claude/tools/review_sheet.py $n /home/claude/work/shots/rr-$n.png ronly >/dev/null
python3 - <<PY
from PIL import Image
a=Image.open('/home/claude/work/shots/ov-$n.png').convert('RGB'); b=Image.open('/home/claude/work/shots/rr-$n.png').convert('RGB')
if b.width>a.width: b=b.resize((a.width,int(b.height*a.width/b.width)))
s=Image.new('RGB',(a.width,a.height+b.height+6),'white'); s.paste(a,(0,0)); s.paste(b,(0,a.height+6)); s.save('/home/claude/work/shots/qa-$n.png')
PY
