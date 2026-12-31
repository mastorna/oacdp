# Workspace save (28 Dec 2026)

Files that existed only in Claude's cloud workspace and can't be downloaded
again or rebuilt by a script. This branch is a backup, not for merging.

- drawings-1963/: the traced drawings of the August 1963 Type 2 parts list
  (pdf-NNN.json, 67 drawings), with the ring QA fixes applied by hand. The
  site build reads them through `parts_preview_paths.drawings_dir`. To use
  them, copy them to /home/claude/work/drawings/. glyphs.npz is not saved
  because scripts/parts/trace_all.py rebuilds it from the 1963 pages.
- configs/: the local, demo and deploy build configs, to go in
  /home/claude/work/. They hold workspace paths only, no secrets.
- scripts/tools/: browser and QA test scripts (Playwright with Chrome).
- scripts/barndoor-scratch/, scripts/tmp/: one-off helpers, including
  cp.rb (the catalog check that prints every error).

Added 30 Dec 2026 (after Chat 4):
- drawings-5054/: all 30 traced Barndoor drawings, to copy to
  /home/claude/work/bd-drawings/. They no longer have to be rebuilt from the
  live pages, so stage.sh doesn't carry bt*.html over from the live site any more.
- docs-sizes/NAME.json: page sizes of the 13 Library documents, to copy to
  /home/claude/dl/docs-img/NAME/sizes.json.
- scripts/barndoor-check/: check sheets for rings (overlay.py), printed numbers
  (numcheck.py), leader ends and shapes (tr.py), the 40-line sample (sample.py)
  and the click test of every ring (click-all-rings.py).

Not saved, because they can be downloaded or rebuilt: page scans and
downloads (oacdp.org), web-sized and 1-bit images, site builds, the search index (build-db.rb), and
.vercel link folders (`vercel link`). Lincoln's two bus pictures and the hero
image stay out of git on purpose.
