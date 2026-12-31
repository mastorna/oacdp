# Put the build in the deploy folder; stops if anything breaks the standing rules.
set -e
D=/home/claude/vercel/oacdp-barndoor-demo; L=/home/claude/work/live/src; S=/home/claude/work/site-demo; R=/home/claude/oacdp
test -f $S/index.html
find $D -mindepth 1 -maxdepth 1 ! -name .vercel ! -name .env.local ! -name .gitignore -exec rm -rf {} +
cp -r $S/. $D/
cp $L/robots.txt $L/vercel.json $L/.vercelignore $D/
n=$(find $D -type f ! -path '*/.vercel/*' | wc -l); echo "$n files"; test $n -gt 1700
ruby $R/scripts/check-site-rules.rb $D
