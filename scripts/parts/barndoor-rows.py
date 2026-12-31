#!/usr/bin/env python3
"""Turn the line-by-line page readings of the 1950–54 (Barndoor) parts list into
catalog rows for the site.

    python3 -I scripts/parts/barndoor-rows.py data/parts/vw-5054

Reads BOOK/book.yml and BOOK/page-readings/bNNN.yml; writes BOOK/catalog/<slug>.yml.
Part numbers stay as printed. The full 1963 number of a shortened one ("601 131")
is added by the site build, which also compares the names (src/_plugins/parts_history.rb).
"""
import os, re, sys
import yaml

book_dir = sys.argv[1]
book = yaml.safe_load(open(os.path.join(book_dir, "book.yml")))
cols = book["grid_columns"]
types = book["types"]


def norm(pn):
    return re.sub(r"[^0-9A-Z]", "", pn.upper())


def fits(qty):
    """'all' with one quantity, or the types a part is listed for."""
    vals = [q.strip() for q in qty]
    if len(vals) != len(cols):
        return None, None, f"grid has {len(vals)} cells, expected {len(cols)}"
    filled = [v for v in vals if v not in ("", "–", "-")]
    if not filled:
        return "", "", None
    if len(filled) == len(vals) and len(set(filled)) == 1:
        return filled[0], "all types", None
    by_type = {}
    for c, v in zip(cols, vals):
        if v in ("", "–", "-"):
            continue
        by_type.setdefault(c.split(":")[0], set()).add(v)
    on = [f"{types[t]} ({t}): {', '.join(sorted(q))}" for t, q in by_type.items()]
    q = filled[0] if len(set(filled)) == 1 else "varies"
    return q, "; ".join(on), None


def on_pickup_drawing(x):
    """True for a row of Bildtafel 25a: a 261 number (the first type it was made for;
    some also fit the Ambulance), or quantities in the Pick-up's columns (26:…) only."""
    on = {c.split(":")[0] for c, v in zip(cols, x.get("qty") or []) if v.strip() not in ("", "–", "-")}
    return str(x.get("part_no") or "").startswith("261 ") or on == {"26"}


# Pages that list the parts of two drawings (headed "25 + 25a"). Both drawings number
# their parts from 1, so each row must go to its own drawing: the Pick-up's own parts
# are 25a, everything else is 25. Every row lands in exactly one of the two.
listing = yaml.safe_load(open(os.path.join(book_dir, "pages.yml")))["illustrations"]
SPLIT = {"25", "25a"}
shared = set.intersection(*[{p for i in listing if i["number"] == n for p in i["list_pages"]} for n in sorted(SPLIT)])

for ill in listing:
    rows = []
    # A page is named after its image; `page` in the reading is the number printed on it.
    # They differ where the archive's scans are swapped (229 and 230): the rows go in the
    # book's order, and each still opens the scan it is printed on.
    readings = []
    for page in ill["list_pages"]:
        path = os.path.join(book_dir, "page-readings", f"b{page}.yml")
        if os.path.exists(path):
            rd = yaml.safe_load(open(path))
            readings.append((int(rd["page"]), page, rd))
    for printed, page, rd in sorted(readings, key=lambda t: t[:2]):
        both = "+" in str(rd.get("bildtafel"))
        section = None
        for i, x in enumerate(rd.get("rows", [])):
            if "heading" in x:
                section = x["heading"]
                continue
            if both and ill["number"] in SPLIT:
                pickup = on_pickup_drawing(x)
                if pickup and page not in shared:
                    sys.exit(f"page {page} has a Pick-up row, but pages.yml doesn't give it to 25a (barndoor-book.py)")
                if pickup != (ill["number"] == "25a"):
                    continue
            key = (x.get("key") or "").strip()
            key = None if key in ("", "–", "-") else key
            pn = (x.get("part_no") or "").strip()
            q, on, err = fits(x.get("qty") or [])
            unsure = (x.get("unsure") or "").strip()
            # `note`: something about the print that isn't a doubt about the reading
            said = (unsure + " " + (x.get("note") or "")).lower()
            if "as required" in said or (not q and "nach bedarf" in said):
                q, on = "as required", "all types"
            notes = list(x.get("more") or [])
            if x.get("remarks"):
                notes.append("Remarks: " + x["remarks"])
            row = {
                "id": f"{ill['slug']}-p{page}-{i + 1:02d}",
                "illustration": ill["number"],
                "key": int(key) if key and key.isdigit() else key,
                "key_prefix": None,
                "part_no": pn or None,
                "part_no_norm": norm(pn),
                "description": x.get("english") or "",
                "description_de": x.get("german") or "",
                "description_fr": x.get("french") or "",
                "quantity": q,
                "applicability": "\n".join(([f"Fits: {on}"] if on else []) + notes) or None,
                "types": on or None,
                "qty_grid": x.get("qty") or [],
                "section": section,
                "pdf_page": page,
                "printed_page": str(printed),
                "source": "claude_page",
                "confidence": "needs checking" if (unsure or err) else "readings agree",
                "confidence_reasons": (["claude_page_unsure"] if unsure else []) + (["grid_cells"] if err else []),
                "unsure": unsure or err or None,
                "status": "unverified",
            }
            rows.append(row)
    if not rows:
        continue  # not read line by line yet
    out = os.path.join(book_dir, "catalog", f"{ill['slug']}.yml")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w") as fh:
        fh.write(f"# {book['edition']}, Bildtafel {ill['number']}: rows from the page readings (scripts/parts/barndoor-rows.py).\n")
        yaml.safe_dump({"edition": book["edition"], "illustration": {"number": ill["number"], "slug": ill["slug"], "title": book.get("title_fixes", {}).get(ill["number"], ill["title"])},
                        "rows": rows}, fh, allow_unicode=True, sort_keys=False, width=200)
    print(out, len(rows), "rows,", sum(1 for r in rows if r["confidence"] != "readings agree"), "to check")
