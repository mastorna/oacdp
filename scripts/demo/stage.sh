# Put the build in the deploy folder; stops if anything breaks the standing rules.
set -e
D=/home/claude/vercel/oacdp-barndoor-demo; L=/home/claude/work/live/src; S=/home/claude/work/site-demo; R=/home/claude/oacdp
test -f $S/index.html
find $D -mindepth 1 -maxdepth 1 ! -name .vercel ! -name .env.local ! -name .gitignore -exec rm -rf {} +
cp -r $S/. $D/
# Barndoor pages whose traced drawing exists only in the live copy. Carried over as they are,
# so template changes since then must be repeated here (old text -> new text).
python3 - $L/parts $D/parts <<'P'
import sys,os
L,D=sys.argv[1:]
CHANGES=[("Read by machine from the scans. Check the original page before ordering.","Check the original page before ordering.")]
for f in sorted(os.listdir(L)):
    if not (f.startswith('bt') and f.endswith('.html') or f=='barndoor.html'): continue
    old=open(f'{L}/{f}',encoding='utf-8').read(); new=open(f'{D}/{f}',encoding='utf-8').read()
    for a,b in CHANGES: old=old.replace(a,b)
    if old!=new: open(f'{D}/{f}','w',encoding='utf-8').write(old); print('kept',f)
P
cp $L/robots.txt $L/vercel.json $L/.vercelignore $D/
n=$(find $D -type f ! -path '*/.vercel/*' | wc -l); echo "$n files"; test $n -gt 1700
ruby $R/scripts/check-site-rules.rb $D
