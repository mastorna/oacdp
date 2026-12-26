#!/usr/bin/env bash
# A third machine reading, used only to break ties between the two main ones:
#   WORK/raw/tess3-NNN.tsv   tesseract 5 on the page image enlarged 1.5 times
#                            (bicubic), psm 4, positions scaled back to the page image
# Needs WORK/page-NNN.png from run-readings.sh. Pages already done are skipped.
#
# usage: scripts/parts/third-reading.sh WORK FIRST LAST [JOBS]
set -euo pipefail
work=$1; first=$2; last=$3; jobs=${4:-2}
here=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$work/raw" "$work/tmp"
one() {
  local work=$1 here=$2 p=$3 n; n=$(printf %03d "$p")
  [ -s "$work/raw/tess3-$n.tsv" ] && return 0
  [ -s "$work/page-$n.png" ] || return 0
  local d="$work/tmp/t3-$n"; mkdir -p "$d"
  python3 -I -c "import cv2,sys; im=cv2.imread(sys.argv[1],0); cv2.imwrite(sys.argv[2], cv2.resize(im,None,fx=1.5,fy=1.5,interpolation=cv2.INTER_CUBIC))" "$work/page-$n.png" "$d/up.png"
  OMP_THREAD_LIMIT=1 tesseract "$d/up.png" "$d/t" --dpi 450 --psm 4 tsv >/dev/null 2>&1
  python3 -I "$here/rescale_tsv.py" "$d/t.tsv" "$work/raw/tess3-$n.part" 0.6666667
  mv "$work/raw/tess3-$n.part" "$work/raw/tess3-$n.tsv"
  rm -rf "$d"
}
export -f one
seq "$first" "$last" | xargs -P "$jobs" -I{} bash -c 'one "$@"' _ "$work" "$here" {}
echo "done pages $first-$last"
