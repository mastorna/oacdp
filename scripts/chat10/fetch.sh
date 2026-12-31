cd /home/claude/dl/progref
for f in progref4061-06 progref6268-06 progref4061-05 progref6268-05 progref4061-04 progref6268-04 progref4061-02 progref6268-02 progref4061-03 progref6268-03 progref4061-07 progref4061-08 progref4061-09 progref4061-10 progref6268-07 progref6268-08 progref6268-09 progref6268-10 progref4061-01 progref6268-01; do
 b=${f%-*}
 [ -s $f.pdf ] || { curl -sS -f -m 600 -o $f.pdf http://oacdp.org/$b/pdfs/$f.pdf || curl -sS -f -m 600 -o $f.pdf http://oacdp.org/pdfs/$f.pdf; echo "$f $? $(stat -c %s $f.pdf)"; sleep 30; }
done; echo done
