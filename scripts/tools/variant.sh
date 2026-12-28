#!/bin/bash
# variant.sh NAME "python preprocessing expr or none" PSM SCALE
name=$1; pre=$2; psm=$3; sc=$4
d=/home/claude/t3/$name; mkdir -p $d/raw
for n in 342 383 425 500 600; do f=$(printf %03d $n)
 python3 - <<PY
import cv2
im=cv2.imread('/home/claude/rw/page-$f.png',0)
$pre
cv2.imwrite('$d/p-$f.png',im)
PY
 (OMP_THREAD_LIMIT=1 tesseract $d/p-$f.png $d/raw/t-$f --dpi $(python3 -c "print(int(300*$sc))") --psm $psm tsv >/dev/null 2>&1) &
done; wait
w=$d/w; mkdir -p $w/raw; for f in /home/claude/rw/page-*.png; do ln -sf $f $w/; done; for f in /home/claude/rw/raw/*; do ln -sf $f $w/raw/; done
for n in 342 383 425 500 600; do rm -f $w/raw/tess-$n.tsv; python3 /home/claude/tools/rescale_tsv.py $d/raw/t-$n.tsv $w/raw/tess-$n.tsv $(python3 -c "print(1/$sc)"); done
cd /home/claude/oacdp && LC_ALL=C.UTF-8 ruby scripts/parts/catalog.rb --pdf /mnt/user-data/uploads/August_1963_VW_Transporter_Parts_List_1960-1967.pdf --work $w --page-map src/_data/parts/vw-tpl-1963-08/page-map.yml --out $d/cat >/dev/null 2>&1
ruby -ryaml -e 't=a=0; Dir["'$d'/cat/*.yml"].each{|f| YAML.load_file(f)["rows"].each{|r| next unless [342,383,425,500,600].include?(r["pdf_page"]); t+=1; a+=1 if r["confidence"]=="readings agree"}}; puts "'$name' rows #{t} agree #{a}"'
