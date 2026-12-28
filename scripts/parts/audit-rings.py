#!/usr/bin/env python3
"""Audit every ringed number on the built drawing pages against the parts list.

Each distinct ring key on an illustration page is counted once, as one of:
  row          a list row opens when the ring is pressed
  missing page its list page is not in this scan (not-in-scan.yml)
  not listed   the book's own list has no line for it (not-in-scan.yml)
  no row       none of these: a gap still to fix

    python3 scripts/parts/audit-rings.py BUILT_SITE/parts [--json OUT]
"""
import glob, json, os, re, sys

site = sys.argv[1]
out = sys.argv[sys.argv.index("--json") + 1] if "--json" in sys.argv else None
RING = re.compile(r'<circle class="pp-dring( pp-dring-norow)?"(?: data-gap="([^"]+)")? data-key="([^"]+)"')

def sort_key(k):
    return (re.sub(r"[\d ]", "", k), int(re.sub(r"\D", "", k) or 0))

totals = {"row": 0, "missing_page": 0, "not_listed": 0, "no_row": 0}
pages = []
for f in sorted(glob.glob(os.path.join(site, "ill*.html"))):
    state = {}
    for norow, gap, k in RING.findall(open(f, encoding="utf-8").read()):
        s = "row" if not norow else (gap or "no_row")
        if state.get(k) != "row":  # a key with a row anywhere on the page counts as a row
            state[k] = s
    if not state:
        continue
    counts = {s: sorted([k for k, v in state.items() if v == s], key=sort_key) for s in totals}
    for s in totals:
        totals[s] += len(counts[s])
    pages.append({"page": os.path.basename(f)[:-5], "rings": len(state), **{s: counts[s] for s in totals if s != "row"}})
    gaps = counts["no_row"]
    print(f"{pages[-1]['page']:10} rings {len(state):4}  missing page {len(counts['missing_page']):3}  "
          f"not listed {len(counts['not_listed']):2}  no row {len(gaps):3}  {' '.join(gaps)[:120]}")

all_ = sum(totals.values())
print(f"TOTAL ring keys {all_}: with a row {totals['row']}, list page not in scan {totals['missing_page']}, "
      f"not listed in the book {totals['not_listed']}, still without a row {totals['no_row']}")
if out:
    json.dump({"totals": totals, "pages": pages}, open(out, "w"), indent=1)
