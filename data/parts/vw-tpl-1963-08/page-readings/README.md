# Page readings (Claude, December 2026)

Each `pNNN.yml` is a line-by-line reading of PDF page NNN of the August 1963
parts list, made by Claude from the scan: key, part number, description, the
lines under it, quantity and type/model, as printed. `unsure` says what could
not be read clearly.

`scripts/parts/merge-page-readings.py` lines these readings up with the
machine-read catalog rows and writes a plan; `scripts/parts/apply-page-readings.rb`
applies it. Rows changed or added this way carry `source: claude_page` and show
on the site as "Read by AI, not yet checked". Machine rows with no line on the
page (mostly a description's second line read as a row of its own) are kept
but `hidden`.

To rebuild the catalog from the machine reading plus these pages:

    python3 -I scripts/parts/merge-page-readings.py data/parts/vw-tpl-1963-08/page-readings data/parts/vw-tpl-1963-08/catalog src/_data/parts/vw-tpl-1963-08/page-map.yml
    ruby scripts/parts/apply-page-readings.rb data/parts/vw-tpl-1963-08/page-readings/merge-plan.json data/parts/vw-tpl-1963-08/catalog
    ruby scripts/parts/fix-pdf740-split.rb data/parts/vw-tpl-1963-08/catalog

Run it on a catalog that has not had the readings applied yet: the merge is not
meant to run twice over the same rows.

## Since 31 December 2026: full readings

`merge-page-readings.py` above only corrected keys and part numbers. These
scripts replace it for new pages, and can be run as often as you like:

    python3 scripts/parts/readings-from-text.py NOTES.txt data/parts/vw-tpl-1963-08/page-readings
    python3 scripts/parts/check-readings.py data/parts/vw-tpl-1963-08/page-readings data/parts/vw-tpl-1963-08/catalog PAGE...
    ruby scripts/parts/apply-full-readings.rb data/parts/vw-tpl-1963-08/page-readings data/parts/vw-tpl-1963-08/catalog all

1. Type what is printed on the page into a text file (format: top of
   `readings-from-text.py`). Read the page before looking at the old values.
2. `check-readings.py` lists places to look at again. Not every line it prints
   is a mistake: the book has misprints of its own. Keep them as printed and add
   a `~` note.
3. `apply-full-readings.rb` puts key, part number, name, quantity, limits and
   types into the catalog, adds missing rows and hides lines that aren't rows.

`doubt: true` on a row (`?` in the text file) makes the site say "Check against
the page". A limit printed only in a section heading ("DIFFERENTIAL up to
Chassis No. 469 505") is kept as a heading here and is not yet on the rows.

All 471 list pages outside the brakes illustration (32) are read this way. A
page without parts, such as the contents page S-1, has `rows: []`.
