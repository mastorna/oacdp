set -e
D=/home/claude/vercel/oacdp-barndoor-demo; L=/home/claude/work/live/src; S=/home/claude/work/site-demo
test -f $S/index.html
find $D -mindepth 1 -maxdepth 1 ! -name .vercel ! -name .env.local ! -name .gitignore -exec rm -rf {} +
cp -r $S/. $D/
# Barndoor pages with traced drawings, unchanged since the last deploy
for f in $(cd $L/parts && ls bt*.html barndoor.html); do cmp -s $L/parts/$f $D/parts/$f || { cp $L/parts/$f $D/parts/$f; echo "kept $f"; }; done
cp $L/robots.txt $L/vercel.json $L/.vercelignore $D/
n=$(find $D -type f ! -path '*/.vercel/*' | wc -l); echo "$n files"; test $n -gt 1700
