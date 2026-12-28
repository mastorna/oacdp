#!/usr/bin/env python3
"""Merge page readings by Claude into the parts catalog.

Each reading (one YAML file per PDF page, made by reading the page image row by
row: key, part no., description, further lines, quantity, type and model) is
lined up with the catalog's machine-read rows of the same page by part number,
in printed order. Then:

- a matched row whose key is missing or differs takes the page's key; a key
  printed as "35/A 22" gives the row a second key (also_keys);
- a matched row whose part number differs takes the page's part number;
- a line on the page that no catalog row has becomes a new row;
- every row changed or added is marked source: claude_page, which the site
  labels "Read by AI, not yet checked", and keeps the page reading under
  readings.claude_page. Nothing else in the row changes.

Usage: merge-page-readings.py READINGS_DIR CATALOG_DIR PAGE_MAP
Writes READINGS_DIR/merge-plan.json (applied by apply-page-readings.rb, which
keeps the catalog's own YAML format) and READINGS_DIR/merge-report.json.
"""
import difflib, json, os, re, sys, glob
import yaml

rd, cat_dir, map_path = sys.argv[1:4]
dry = "--dry-run" in sys.argv

class Dumper(yaml.SafeDumper):
    pass
def _str(d, s):
    return d.represent_scalar("tag:yaml.org,2002:str", s, style="'" if re.fullmatch(r"[0-9 .,+-]+|", s) or s in ("–", "-") else None)
Dumper.add_representer(str, _str)

pm = yaml.safe_load(open(map_path))
pages = {p["pdf_page"]: p for p in pm["pages"]}
slug_of = {i["number"]: i["slug"] for i in pm["illustrations"]}

def norm_pn(s):
    return re.sub(r"[^0-9A-Z]", "", (s or "").upper().lstrip("*"))

KEY = re.compile(r"^([A-E])?\s*(\d{1,3})$")
def parse_key(k):
    """'14' -> (14, None, []); 'A 14' -> ('A 14', 'A', []); '35/A 22' -> (35, None, ['A 22']); '–' -> (None, None, [])"""
    k = (k or "").strip()
    if not k or k in ("–", "-", "—"):
        return None, None, []
    parts = [p.strip() for p in k.split("/")]
    out = []
    for p in parts:
        m = KEY.match(p)
        if not m:
            return "BAD", None, []
        out.append((f"{m.group(1)} {int(m.group(2))}" if m.group(1) else int(m.group(2)), m.group(1)))
    return out[0][0], out[0][1], [str(x[0]) for x in out[1:]]

def key_nums(k):
    """Every key printed in the cell, as (letter, number): '35/A 22' -> [(None, 35), ('A', 22)]."""
    k = (k or "").strip()
    out = []
    for part in k.split("/"):
        m = KEY.match(part.strip())
        if m:
            out.append((m.group(1), int(m.group(2))))
    return out

# every page reading, by illustration and page, so a key can be checked against
# the keys printed before and after it, also across a page turn
ALL = {}
for _f in glob.glob(os.path.join(rd, "p*.yml")):
    _r = yaml.safe_load(open(_f))
    _pg = pages.get(_r["page"])
    if _pg and _pg.get("illustration"):
        ALL.setdefault(_pg["illustration"], {})[_r["page"]] = [x for x in _r.get("rows", []) if "heading" not in x]

def fits_sequence(ill, page, j):
    """One of the keys of line j sits between the nearest line keys with the same
    letter before and after it (on this page, or the pages either side)."""
    seq = []
    for pn in sorted(ALL.get(ill, {})):
        for jj, q in enumerate(ALL[ill][pn]):
            seq.append(((pn, jj), key_nums(q.get("key"))))
    idx = next(i for i, (pos, _) in enumerate(seq) if pos == (page, j))
    for pre, num in seq[idx][1]:
        before = next((n for _, ks in reversed(seq[:idx]) for p_, n in ks if p_ == pre), None)
        after = next((n for _, ks in seq[idx + 1:] for p_, n in ks if p_ == pre), None)
        if (before is not None or after is not None) and (before is None or before < num) and (after is None or num < after):
            return True
    return False

files = {os.path.basename(f)[:-4]: f for f in glob.glob(os.path.join(cat_dir, "*.yml"))}
cats = {}
def cat(slug):
    if slug not in cats:
        cats[slug] = yaml.safe_load(open(files[slug]))
    return cats[slug]

report = []
touched = set()
for f in sorted(glob.glob(os.path.join(rd, "p*.yml"))):
    rdg = yaml.safe_load(open(f))
    n = rdg["page"]
    pg = pages.get(n)
    if not pg or not pg.get("illustration"):
        report.append({"page": n, "skip": "page not filed under an illustration"}); continue
    slug = slug_of[pg["illustration"]]
    data = cat(slug)
    crow = [r for r in data["rows"] if r["pdf_page"] == n]
    crow.sort(key=lambda r: r["row_order"])
    prow = [r for r in rdg.get("rows", []) if "heading" not in r]
    # line the two lists up in printed order, scoring each pair by how alike the
    # part numbers are (a misread digit still lines up), descriptions for lines
    # without a part number
    def sim(c, p):
        a, b = norm_pn(c.get("part_no")), norm_pn(p.get("part_no"))
        if a and b:
            return difflib.SequenceMatcher(None, a, b).ratio()
        da, db = (c.get("description") or "").lower()[:24], (p.get("description") or "").lower()[:24]
        return 0.8 * difflib.SequenceMatcher(None, da, db).ratio() if da and db and not (a or b) else 0.0
    nI, nJ = len(crow), len(prow)
    S = [[0.0] * (nJ + 1) for _ in range(nI + 1)]
    for i in range(nI - 1, -1, -1):
        for j in range(nJ - 1, -1, -1):
            m = sim(crow[i], prow[j])
            S[i][j] = max(S[i + 1][j], S[i][j + 1], (m + S[i + 1][j + 1]) if m >= 0.6 else -1)
    pairs = {}
    i = j = 0
    while i < nI and j < nJ:
        m = sim(crow[i], prow[j])
        if m >= 0.6 and S[i][j] == m + S[i + 1][j + 1]:
            pairs[j] = crow[i]; i += 1; j += 1
        elif S[i][j] == S[i + 1][j]:
            i += 1
        else:
            j += 1
    used = set(id(r) for r in pairs.values())
    new_rows = []
    order = []  # final order of rows on this page
    for j, p in enumerate(prow):
        key, prefix, also = parse_key(p.get("key"))
        reading = {"key": p.get("key"), "part_no": p.get("part_no"), "description": p.get("description"),
                   "more": p.get("more") or [], "quantity": p.get("qty"), "type_and_model": p.get("type_model"),
                   "unsure": p.get("unsure") or ""}
        c = pairs.get(j)
        if key == "BAD":
            report.append({"page": n, "row": j, "skip": f"key {p.get('key')!r} not understood"}); key, prefix, also = None, None, []
        key_unsure = bool(re.search(r"\bkeys?\b", reading["unsure"], re.I))
        if key_unsure and key not in (None, "BAD") and fits_sequence(pg["illustration"], n, j):
            # an unclear key is taken when it fits the order of the keys around it
            # on the same page (one before smaller, one after larger, same letter)
            key_unsure = False
            reading["key_check"] = "unclear on the page; fits the key order around it"
        if c is not None:
            ch = {}
            if key_unsure and c.get("key") != key:
                report.append({"page": n, "id": c["id"], "skip": "key unclear on the page", "unsure": reading["unsure"]})
            elif c.get("key") != key or (c.get("key_prefix") or None) != prefix:
                ch["key"] = [c.get("key"), key]
                c["key"], c["key_prefix"] = key, prefix
            if also and c.get("also_keys") != also:
                ch["also_keys"] = also; c["also_keys"] = also
            if norm_pn(p.get("part_no")) and norm_pn(c.get("part_no")) != norm_pn(p.get("part_no")):
                ch["part_no"] = [c.get("part_no"), p.get("part_no")]
                c["part_no"] = p["part_no"].lstrip("*").strip(); c["part_no_norm"] = norm_pn(p["part_no"])
            if ch:
                c.setdefault("readings", {})["claude_page"] = reading
                c["source"] = "claude_page"
                report.append({"page": n, "id": c["id"], "change": ch, "unsure": reading["unsure"]})
                touched.add(slug)
            order.append(c)
        else:
            if key_unsure:
                key, prefix, also = None, None, []  # a line whose key is unclear joins as a dash row; the key stays unread
            nid = f"{slug}-{(pg.get('printed_page') or 'p%d' % n)}-c{j + 1:02d}"
            pn = (p.get("part_no") or "").lstrip("*").strip() or None
            r = {"id": nid, "edition": data["rows"][0]["edition"] if data["rows"] else "vw-tpl-1963-08",
                 "printed_page": pg.get("printed_page"), "pdf_page": n, "row_order": 0,
                 "key": key, "key_prefix": prefix, "marker": None,
                 "part_no": pn, "part_no_norm": norm_pn(pn) or None,
                 "description": p.get("description") or "",
                 "quantity": p.get("qty") or None,
                 "applicability": "\n".join(p.get("more") or []) or None, "applicability_inline": False,
                 "chassis_from": None, "chassis_to": None, "chassis_ranges": None, "option_codes": [],
                 "type_and_model": p.get("type_model") or None,
                 "position": None, "position_status": "suggested", "bbox_px": None, "bbox_source": None,
                 "readings": {"claude_page": reading}, "disagreements": [],
                 "confidence": "needs checking", "confidence_reasons": ["claude_page_only"],
                 "status": "unverified", "reviewed_by": None, "reviewed_at": None, "corrections": [],
                 "main_group": pg.get("main_group"), "illustration": pg.get("illustration"),
                 "cross_edition": "not_available", "source": "claude_page"}
            if also: r["also_keys"] = also
            new_rows.append(r); order.append(r)
            report.append({"page": n, "id": nid, "added": {"key": p.get("key"), "part_no": pn, "description": r["description"]},
                           "unsure": reading["unsure"]})
            touched.add(slug)
    # machine rows the page reading does not have stay, after the last matched row
    # machine rows with no line in the page reading (mostly a description's
    # second line read as a row of its own): kept in the data, hidden on the site
    for c in crow:
        if id(c) not in used and c not in order:
            order.append(c)
            if not c.get("hidden"):
                c["hidden"] = "no such line on the page (page reading by Claude)"
                c["source"] = c.get("source")  # unchanged
                touched.add(slug)
            report.append({"page": n, "id": c["id"], "note": "machine row with no line in the page reading (hidden)"})
    if new_rows:
        data["rows"].extend(new_rows)
    for k, r in enumerate(order, 1):
        r["row_order"] = k
    data["rows"].sort(key=lambda r: (r["pdf_page"], r["row_order"]))

json.dump(report, open(os.path.join(rd, "merge-report.json"), "w"), indent=1, default=str)
plan = {}
for slug in touched:
    rows = cats[slug]["rows"]
    plan[slug] = [{k: v for k, v in r.items()} for r in rows if r.get("source") == "claude_page" or r.get("hidden")] , [ [r["id"], r["row_order"]] for r in rows]
json.dump(plan, open(os.path.join(rd, "merge-plan.json"), "w"), default=str)
print("pages", len(glob.glob(os.path.join(rd, "p*.yml"))), "changed", sum(1 for x in report if "change" in x),
      "added", sum(1 for x in report if "added" in x), "kept unmatched", sum(1 for x in report if "note" in x),
      "skipped", sum(1 for x in report if "skip" in x), "files", len(touched))
