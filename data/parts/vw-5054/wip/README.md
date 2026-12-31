# Barndoor work in progress (not yet on the site)

Started 28 Dec 2026, continued 30 Dec 2026 (body, first half).
Nothing here is used by the build. barndoor_preview.rb reads only
catalog/, page-readings/ and rings.yml.

## page-readings/ (190 of 245 list pages)

Raw machine readings, one file per list page, in the same format as
../page-readings/.

Checked on 30 Dec 2026:
- 40 random lines from the first 160 pages were read again from the scans
  before looking at the stored reading: 40 right. The same for 20 lines from
  the electrical and front axle pages in ../page-readings/: 20 right.
- All 190 pages went through scripts/parts/barndoor-check-readings.py. Every
  line whose quantity cells or part number differed was looked at on the
  scan: no mistakes. The script can't tell one digit from another in the
  quantity cells, and it doesn't check descriptions.

Still to read (55 pages):
- Body (40): 333-336 339 346 349-353 361-364 367 373-379 385-389 391 392
  404-408 417-420 423
- Other groups (15): 113-115 128-130 214-216 228 229 239-242

## ring-maps/ (14 of 25 drawings)

Ring positions read from number sheets, made by
scripts/parts/barndoor-number-sheet.py. They are inputs to
scripts/parts/barndoor-rings-from-maps.py and are not yet merged into
../rings.yml.

Done: 86 126 170 180 238 246 254 276 294 312 398 402 414 422
Still to read: 92 100 110 118 208 222 338 348 366 390 472

The tile numbers in a map only fit the groups file made from the same image.
254, 276 and 294 have theirs saved here (groups-N.json). For the other 11, run
barndoor-number-sheet.py again and look at the result before merging: the maps
were made from the original scans.

## Before building Bildtafeln 25 and 25a

Pages 255-274 and 277-293 are headed "25 + 25a" and list parts of both
drawings, so keys 1-23 appear twice. pages.yml gives 255-274 to 25a and
277-293 to 25, which would open the wrong parts. In every case so far, keyed
rows whose part number starts with 261 belong to 25a (keys 1-23) and all other
keyed rows to 25 (keys 1-71). Split them that way in barndoor-rows.py first.

## To finish

1. Read the missing pages with ../briefs/list-page-reading.txt, then run
   barndoor-check-readings.py on them.
2. Map the missing drawings with ../briefs/ring-reading.txt.
3. Copy the maps to /tmp/bd/map-N.json and run barndoor-rings-from-maps.py.
4. Trace, move readings into ../page-readings/, run barndoor-rows.py.
5. Build, run the ring audit, and do a 40-line sample check.
6. Then delete this folder.
