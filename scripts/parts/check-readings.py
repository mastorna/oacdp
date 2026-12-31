#!/usr/bin/env python3
"""Rule checks on page readings: what a misread digit would break.

    check-readings.py READINGS_DIR CATALOG_DIR [PAGE...]

- keys rise down the page, letter by letter;
- part numbers have a known shape;
- chassis ranges run forwards, and in a run of versions of one part (same
  number, other letter) one ends right before the next begins;
- the same part number has the same name elsewhere in the book.
Each line printed is a place to look at the scan again, not a proven mistake:
the book has misprints of its own.
"""
import collections, difflib, glob, os, re, subprocess, json, sys, yaml
rd, cat, *want = sys.argv[1:]
R = {}
for f in sorted(glob.glob(os.path.join(rd, "p*.yml"))):
    d = yaml.safe_load(open(f)); R[d["page"]] = [r for r in d["rows"] if "heading" not in r]
pages = [int(w) for w in want] or sorted(R)
SHAPE = re.compile(r"^(\*?\d{3} \d{3} \d{3}( [A-Z]{1,2})?|N \d{2} \d{3} \d{1,2}|)$")
NUM = r"(?:20\s*[–-]\s*\d{3} \d{3}|\d{1,3}(?: \d{3})+)"
def seq(s):
    s = re.sub(r"^20\s*[–-]\s*", "", s); d = re.sub(r"\D", "", s); return int(d)
def ranges(r):
    out = []
    t = re.sub(r"\([^()]*\)", " ", "\n".join([r["description"]] + r["more"]))
    for l in t.split("\n"):
        if not re.search(r"Chassis No", l) or re.search(r"\buse\b|install", l, re.I): continue
        a = re.search(r"from Chassis No\. ?(" + NUM + ")", l); b = re.search(r"up to (?:Chassis No\. ?)?(" + NUM + ")", l)
        out.append((seq(a[1]) if a else None, seq(b[1]) if b else None))
    return out
name = lambda d: re.sub(r"[^a-z]", "", re.split(r" [–-]|[,(]", d.lower())[0])
names = collections.defaultdict(collections.Counter)
for n, rows in R.items():
    for r in rows:
        if r["part_no"]: names[r["part_no"].lstrip("*")][name(r["description"])] += 1
YEAR = {k: v for k, v in ((5, 1328871), (6, 1328871))}
bad = 0
def say(n, r, what):
    global bad; bad += 1; print(f"p{n} {r['key']:>5} {r['part_no']:<15} {r['description'][:40]:<40} {what}")
for n in pages:
    last = {}; prev = None
    for r in R[n]:
        for k in r["key"].split("/"):
            m = re.match(r"^([A-E] )?(\d+)$", k.strip())
            if m:
                p, v = m[1] or "", int(m[2])
                if v < last.get(p, 0) and len(r["key"].split("/")) == 1: say(n, r, f"key after {p}{last[p]}")
                if v > last.get(p, v) + 25: say(n, r, f"key jumps from {p}{last[p]}")
                last[p] = v
        if not SHAPE.match(r["part_no"]): say(n, r, "shape")
        rg = ranges(r)
        for a, b in rg:
            if a and b and a > b and len(str(b)) == len(str(a)): say(n, r, f"range runs backwards {a} > {b}")
        base = r["part_no"].lstrip("*")[:11]
        if prev and base and prev[0] == base and prev[1] and rg and prev[2] == r["type_model"]:
            b, a = prev[1][-1][1], rg[0][0]
            if a and b and a != b + 1 and not (str(a).endswith("000001") and str(b).endswith("190000")) and not (b == 1328871 and str(a).endswith("5000001")):
                say(n, r, f"starts at {a}, the version before ends at {b}")
        prev = (base, rg, r["type_model"])
        c = names[r["part_no"].lstrip("*")]
        if r["part_no"] and len(c) > 1:
            top = c.most_common(1)[0][0]; me = name(r["description"])
            if me != top and c[me] == 1 and difflib.SequenceMatcher(None, me, top).ratio() < .5: say(n, r, f"called {top!r} elsewhere")
print(f"{len(pages)} pages, {bad} to look at")
