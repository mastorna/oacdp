cd /home/claude/dl/progref
for f in progref4061-08 progref6268-08 progref4061-07 progref6268-07 progref4061-10 progref6268-10; do
 [ -s $f.pdf ] || { curl -sS -f -m 600 -o $f.pdf http://oacdp.org/pdfs/$f.pdf; echo "$f $? $(stat -c %s $f.pdf)"; sleep 30; }
done; echo done
