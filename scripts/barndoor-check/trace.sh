cd /home/claude/work; v4/bin/python applyends.py > ae.log || { tail -3 ae.log; exit 1; }; cat ae.log | grep -v "missing \[\] extra \[\]"
cd /home/claude/oacdp; GLYPHS=/home/claude/work/drawings/glyphs.npz /home/claude/work/v4/bin/python -I scripts/parts/barndoor-trace.py data/parts/vw-5054 /home/claude/work/bd-pages /home/claude/work/bd-drawings "$@" || exit 1
cd /home/claude/work; v4/bin/python tr.py "$@" >/dev/null
