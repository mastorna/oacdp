# Barndoor work in progress (not yet on the site)

Saved 28 Dec 2026 when a reading wave was cut off by a usage limit.
Nothing here is used by the build. barndoor_preview.rb reads only
catalog/, page-readings/ and rings.yml.

## page-readings/ (160 of the wave's 245 list pages)

These are raw machine readings, one file per list page, in the same format
as ../page-readings/. They are **not yet sample-checked**.

Still to read (85 pages):
113 114 115 128 129 130 214 215 216 228 229 239 240 241 242 280 281 282 290 291 292 293 255 264 265 266 267 272 273 274 295 296 297 298 299 307 308 309 310 313 321 322 323 324 325 333 334 335 336 339 346 349 350 351 352 353 361 362 363 364 367 373 374 375 376 377 378 379 385 386 387 388 389 391 392 404 405 406 407 408 417 418 419 420 423 

## ring-maps/ (11 of the wave's 25 drawings)

These are ring positions read from number sheets, made by
scripts/parts/barndoor-number-sheet.py. They are inputs to
scripts/parts/barndoor-rings-from-maps.py and are not yet merged into
../rings.yml.

Done: 86 126 170 180 238 246 312 398 402 414 422
Still to read: 92 100 110 118 208 222 254 276 294 338 348 366 390 472

## To finish

1. Read the missing pages with ../briefs/list-page-reading.txt.
2. Map the missing drawings with ../briefs/ring-reading.txt.
3. Copy the maps to /tmp/bd/map-N.json and run barndoor-rings-from-maps.py.
4. Trace, move readings into ../page-readings/, run barndoor-rows.py.
5. Build, run the ring audit, and do a 40-line sample check.
6. Then delete this folder.
