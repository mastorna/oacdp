cd /home/claude/work/bd-pages
for n in 002 018 030 034 038 048 056 066 080 136 148 186 194 426 436 452 462; do
 [ -s $n.png ] || [ -s $n.jpg ] || { curl -sS -f -m 120 -o $n.png http://oacdp.org/5054part/$n.png || { rm -f $n.png; sleep 30; curl -sS -f -m 120 -o $n.jpg http://oacdp.org/5054part/$n.jpg; }; echo "$n $?"; sleep 30; }
done; echo done
