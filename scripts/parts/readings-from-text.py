#!/usr/bin/env python3
"""Turn page readings typed as plain lines into the YAML the catalog scripts use.

    readings-from-text.py NOTES.txt READINGS_DIR

Format, one printed line per text line:

    @ 463 | 8-49 | 39a                page: PDF page | printed page | illustration
    # HINGES                          a heading on the page
    A 6 | 211 801 371 A | Name | 1 | 211-244      key | part no. | name | quantity | type and model
    + up to Chassis No. 1 144 281     a line printed under it
    + from Chassis No. 1 144 282 | 1 | M 36       ... with its own quantity and type
    ~ note                            the reader's note on the line above
    ? doubt                           a doubt that a second look could not settle

A dash row has the key "-". Quantity "x" is the book's "as required" cross.
"""
import os, re, sys
src, out = sys.argv[1:3]
q = lambda s: '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'
page = None
def save():
    if not page: return
    L = [f"page: {page['n']}", f"footer_page: {q(page['pp'])}", f"footer_illustration: {q(page['ill'])}", "rows:" if page["rows"] else "rows: []"]
    for r in page["rows"]:
        if "heading" in r:
            L.append(f"  - heading: {q(r['heading'])}"); continue
        L += [f"  - key: {q(r['key'])}", f"    part_no: {q(r['pn'])}", f"    description: {q(r['d'])}",
              "    more: [" + ", ".join(q(m) for m in r["more"]) + "]",
              f"    qty: {q(' | '.join(x for x in r['qty'] if x))}", f"    type_model: {q(' | '.join(x for x in r['tm'] if x))}",
              f"    unsure: {q(r['unsure'])}"]
        if r["doubt"]: L.append("    doubt: true")
    open(os.path.join(out, f"p{page['n']:03d}.yml"), "w").write("\n".join(L) + "\n")
    print(page["n"], sum(1 for r in page["rows"] if "heading" not in r), "rows")
PN = re.compile(r"^\*?(\d{3} \d{3} \d{3}( [A-Z]{1,2})?|N \d{2} \d{3} \d|N \d{2} \d{3})$")
KEY = re.compile(r"^(-|([A-E] )?\d{1,3}(/([A-E] )?\d{1,3})*)?$")
for no, line in enumerate(open(src), 1):
    t = line.rstrip("\n").strip()
    if not t: continue
    c, rest = t[0], t[1:].strip()
    if c == "@":
        save(); a = [x.strip() for x in rest.split("|")]; page = {"n": int(a[0]), "pp": a[1], "ill": a[2], "rows": []}
    elif c == "#": page["rows"].append({"heading": rest})
    elif c == "+":
        a = [x.strip() for x in rest.split("|")] + ["", ""]; r = page["rows"][-1]
        r["more"].append(a[0]); r["qty"].append(a[1]); r["tm"].append(a[2])
    elif c in "~?" and t[1:2] == " ":
        r = page["rows"][-1]; r["unsure"] = (r["unsure"] + "; " if r["unsure"] else "") + rest; r["doubt"] = r["doubt"] or c == "?"
    else:
        a = [x.strip() for x in t.split("|")]
        if len(a) not in (4, 5): sys.exit(f"line {no}: {len(a)} fields: {t}")
        a += [""] * (5 - len(a))
        if not KEY.match(a[0]): sys.exit(f"line {no}: key {a[0]!r}")
        if a[1] and not PN.match(a[1]): print(f"  line {no}: unusual part number {a[1]!r}")
        page["rows"].append({"key": "–" if a[0] == "-" else a[0], "pn": a[1], "d": a[2], "qty": [a[3]], "tm": [a[4]], "more": [], "unsure": "", "doubt": False})
save()
