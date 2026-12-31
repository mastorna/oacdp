#!/usr/bin/env python3
"""Add ring positions read from number sheets to data/parts/vw-5054/rings.yml.

    python3 -I scripts/parts/barndoor-rings-from-maps.py data/parts/vw-5054 WORK_DIR PAGE ...

WORK_DIR holds, per drawing page N: N.png (the drawing), groups-N.json (the
number-shaped marks, from barndoor-number-sheet.py) and map-N.json (which mark
is which key, read by Claude: {"tiles": {index: "key" or "52 53"}, "missed":
[[key, x, y], ...]}). A number split across two marks is merged; two numbers in
one mark are split; the same key twice within a few pixels is kept once.
"""
import json, os, sys
import yaml
from PIL import Image

book, work, *pages = sys.argv[1:]
path = os.path.join(book, "rings.yml")
head = "".join(l for l in open(path) if l.startswith("#"))
doc = yaml.safe_load(open(path)) or {"pages": {}}
for n in map(int, pages):
    m = json.load(open(os.path.join(work, f"map-{n}.json")))
    g = json.load(open(os.path.join(work, f"groups-{n}.json")))
    sc = Image.open(os.path.join(work, f"{n}.png")).size[0] / 2300
    boxes = []
    for i, k in m["tiles"].items():
        x0, y0, x1, y1 = g[int(i)]
        ks = str(k).split()
        if len(ks) == 2:
            mid = (x0 + x1) / 2
            boxes += [(ks[0], [x0, y0, mid, y1]), (ks[1], [mid, y0, x1, y1])]
        else:
            boxes.append((ks[0], [x0, y0, x1, y1]))
    merged = []
    for k, b in sorted(boxes, key=lambda t: (t[0], t[1][0])):
        for mk in merged:
            if mk[0] == k and abs(mk[1][1] - b[1]) < 12 * sc and 0 <= b[0] - mk[1][2] < 16 * sc:
                mk[1] = [min(mk[1][0], b[0]), min(mk[1][1], b[1]), max(mk[1][2], b[2]), max(mk[1][3], b[3])]
                break
        else:
            merged.append([k, list(b)])
    labels = [[k, round((b[0] + b[2]) / 2), round((b[1] + b[3]) / 2)] for k, b in merged]
    labels += [[str(k), int(x), int(y)] for k, x, y in m.get("missed", [])]
    out = []
    for k, x, y in labels:
        if not any(k == k2 and abs(x - x2) < 28 * sc and abs(y - y2) < 28 * sc for k2, x2, y2 in out):
            out.append([k, x, y])
    out.sort(key=lambda l: (int("".join(c for c in l[0] if c.isdigit()) or 0), l[1]))
    doc["pages"].setdefault(n, {})["labels"] = out  # keeps the page's edge, ink and ends
    keys = sorted({l[0] for l in out}, key=lambda k: int("".join(c for c in k if c.isdigit()) or 0))
    print(f"page {n}: {len(out)} rings, {len(keys)} keys, {keys[0]}–{keys[-1]}")
with open(path, "w") as fh:
    fh.write(head)
    yaml.safe_dump(doc, fh, default_flow_style=None, width=140)
