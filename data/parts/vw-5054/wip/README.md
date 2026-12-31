# Barndoor work in progress (not yet on the site)

Started 28 Dec 2026. Body (Bildtafeln 25-35) was finished on 30 Dec and moved
out of here. Nothing in this folder is used by the build: barndoor_preview.rb
reads only catalog/, page-readings/ and rings.yml.

## page-readings/ (list pages of the other groups)

Raw machine readings, one file per list page, in the same format as
../page-readings/. All were checked with scripts/parts/barndoor-check-readings.py
on 30 Dec 2026.

Still to read (15 pages): 113-115 128-130 214-216 228 229 239-242

## ring-maps/

Ring positions read from number sheets: 86 126 170 180 238.
Still to map: 92 100 110 118 208 222 472

The tile numbers in a map only fit the image the number sheet was made from.
These five were made from the original scans (oacdp.org/5054part/NNN.jpg, one
every 30 seconds). Make the sheet again from the original, merge, and look at
every ring before going on: on the body drawings 3 of 6 older maps had a wrong
or missing ring.

## To finish a group

1. Read the missing pages with ../briefs/list-page-reading.txt, then run
   barndoor-check-readings.py on them.
2. Map the missing drawings with ../briefs/ring-reading.txt, and run
   barndoor-rings-from-maps.py.
3. Read where each leader line ends, from the original scan at full size, and
   add it to rings.yml as `ends` (explained at the top of that file). Without it
   the tracer stops at the first outline a leader crosses, and lights up the
   wrong part. Check with zoomed crops round every end.
4. Trace, and compare each drawing with its scan. Keys whose shape takes in a
   neighbour go in `no_shape`.
5. Move the readings into ../page-readings/ and run barndoor-rows.py. A remark
   that isn't a doubt about the reading goes in `note`, not `unsure`.
6. Build, run the ring audit, and do a 40-line sample check.
7. When all groups are done, delete this folder.
