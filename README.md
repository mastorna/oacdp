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

Not saved, because they can be downloaded or rebuilt: page scans and
downloads (oacdp.org), web-sized and 1-bit images, Barndoor traces
(barndoor-trace.py), site builds, the search index (build-db.rb), and
.vercel link folders (`vercel link`). Lincoln's two bus pictures and the hero
image stay out of git on purpose.
