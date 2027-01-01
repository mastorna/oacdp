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
- drawings-5054/: all 42 traced Barndoor drawings, to copy to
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

Added 30 Dec 2026 (after Chat 5):
- scripts/barndoor-check/: gv.py draws a zoomed crop with a pixel grid, for reading
  numbers and leader ends straight in the scan's pixels (faster than number sheets on
  the grey pages). rings5.txt holds those readings for the last 12 drawings; mkrings.py
  snaps each number to its ink, writes rings.yml (with extra5.yml's page settings) and
  compares the keys with the lists.
- expand-readings.py takes a tenth field, `note` ("AR" = "as required" across the grid).
- scripts/demo/live_fetch.py now fetches only the 546 files the build needs (6 minutes).

Added 31 Dec 2026 (Chat 8):
- scripts/chat8/page-check.py: opens the main pages of /home/claude/work/site-demo at 1280 and 390 px, reports script errors, overflow and part-card labels, and saves screenshots.

Added 31 Dec 2026 (Chat 9):
- scripts/chat9/: history-links-check.py follows every link in every part history of /home/claude/work/site-demo; history-browser-check.py opens six histories at 1280 and 390 px.

Added 31 Dec 2026 (Chat 10, first sitting):
- scripts/chat10/: for reading the Progressive Refinements. fetch.sh downloads the section PDFs from oacdp.org (30 seconds apart); sheets.py puts two spreads on one image with the blank rows squeezed out; notes/ holds the typed readings (one line per Type 2 entry) and notes2yml.py turns them into data/refinements/. strips.py enlarges the numbers the second reading missed. rows.rb and hist.rb list a drawing's parts and histories from the test build. changes.py wrote the 90 new entries of changes.yml. chk.py tests changes.html and every one of those histories at 1280 and 390 px; lost.py compares part histories with the live demo.
- scripts/chat10/, second sitting (M, K, E): part2-n2y.py, part2-ocr.py and part2-strips.py are newer versions of the same steps. cand.py and cand2.py list parts whose printed limit fits a change; rows2.py lists a drawing's lines. changes2.py writes the engine, fuel and electrical entries of changes.yml (it replaces only its own block). beside.py FROM TO prints each change beside its book entry, for reading. chk2.py and lost2.py are the browser check and the lost-history check against site-before, a build made before the work.
- scripts/chat10/, third sitting (A, R, G): part3-*.py are the same steps for these sections. rows3.py lists a drawing's lines that have a limit (-a for all); cand3.py lists parts whose limit fits a change. changes3.py writes the body, frame and general block of changes.yml: it takes each part's rows from site-before, so no history is lost, and stops when a row is in two entries. beside3.py prints every change beside its book entry, by page. chk3.py is the browser check.

## QA 1, 31 Dec (scripts/barndoor-check/)
- ends2.txt: leader ends typed from gridded crops (`P page`, `key x y; x y`, `@ shapes/no_shape/enlarge/erase`), original-scan pixels.
- applyends.py writes them into rings.yml (hand points snap to the nearest outline); auto.json comes from expand.py
  (outer outlines of washers and nuts). trace.sh PAGES = apply + trace + colour sheets; sheet.sh stacks sheets;
  trz.py zooms on a result; count.py measures old against new.
- Order per page: halves.sh / gv.py, type the ends, applyends.py, expand.py PAGE, trace.sh PAGE, look at /tmp/bd/tr-PAGE.png.
- v63.py PAGES draws the same colour sheet for a 1963 drawing; lineonly.py counts keys that light up only their pointer line.

## QA 1b, 31 Dec (scripts/qa1b/)
- drawings-1963/ holds the new drawings; drawings-1963/before-qa1b/ the earlier ones, which the scripts start from.
- The repo's scripts/parts/leader_ends.py + highlight_parts.py remake them. Input is always before-qa1b, never the new ones.
- To change a highlight: v63b.py draws check sheets (number, line and part in one colour); hand.txt is in sheet pixels;
  the repo's drawing-highlights.txt is the same in scan pixels. Edit the repo's file from now on.

Added 1 Jan 2027 (home page gallery):
- configs/: hero_dir (a folder) replaces hero_image. The folder holds the files named in the repo's src/_data/hero.yml.
- scripts/gallery/: prepare.py makes a gallery picture from Lincoln's PNG; gallery-check.py SITE tests the gallery at 1280 and 390 px.

Added 1 Jan 2027 (fit answers, scripts/fit/; chassis numbers' last digits changed):
- rows.py collects every parts line of the built site into rows.json; try.js runs 16 buses over them; rev.js BUS why|tm|diff groups the answers by reason, by wording, or by what changed; sample.js draws random answers to judge by hand; fitpage.py walks through Your bus and the brakes page at 1280 and 390 px.
