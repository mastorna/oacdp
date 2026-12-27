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
