#!/usr/bin/env python3
"""Trace the Barndoor book's drawings into the site's interactive drawings.

    python3 -I scripts/parts/barndoor-trace.py data/parts/vw-5054 SCANS_DIR OUT_DIR [PAGE ...]

GLYPHS (environment) points at trace_all.py's glyphs.npz.
SCANS_DIR holds the original page images from oacdp.org (NNN.png / NNN.jpg).
OUT_DIR gets pdf-NNN.json per drawing (outside git). The ring positions come from
BOOK/rings.yml: for each drawing page, [key, x, y] in the original image's pixels,
read by Claude from the page (the book's digits differ from the 1963 book's, so
the 1963 digit shapes can't find them). A page's optional `edge: N` is for a drawing
that runs right up to the paper's edge: only the outer N pixels are blanked, instead
of treating what touches the edge as scanner shadow. The scan's grey background is evened out
before tracing; the original is never changed.
"""
import functools, glob, json, os, sys
import cv2
import numpy as np
import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import trace_drawing as T  # noqa: E402

drawing_box = T.drawing_box

book, scans, out = sys.argv[1:4]
only = {int(x) for x in sys.argv[4:]}
rings = yaml.safe_load(open(os.path.join(book, "rings.yml")))["pages"]
# the 1963 tracer wants its digit shapes even when no digits are searched for
# (made by trace_all.py; outside git)
tm = dict(np.load(os.environ.get("GLYPHS", "/home/claude/work/drawings/glyphs.npz")))
os.makedirs(out, exist_ok=True)
for n, spec in sorted(rings.items()):
    n = int(n)
    if only and n not in only:
        continue
    src = (glob.glob(os.path.join(scans, f"{n:03d}.*")) or [None])[0]
    if not src:
        sys.exit(f"no scan for page {n} in {scans}")
    g = cv2.imread(src, 0)
    bg = cv2.resize(cv2.GaussianBlur(cv2.resize(g, None, fx=.25, fy=.25), (0, 0), 12), (g.shape[1], g.shape[0]))
    norm = cv2.divide(g, bg, scale=255)
    bw = np.where(norm < 150, 0, 255).astype("uint8")
    edge = spec.get("edge")
    if edge:
        bw[:edge] = bw[-edge:] = 255
        bw[:, :edge] = bw[:, -edge:] = 255
    T.drawing_box = functools.partial(drawing_box, edge=edge or 40)
    k, lab, st, _ = cv2.connectedComponentsWithStats(255 - bw, 8)
    keep = np.zeros(k, bool)
    keep[1:] = st[1:, cv2.CC_STAT_AREA] >= 6
    bw = np.where(keep[lab], 0, 255).astype("uint8")
    tmp = os.path.join(out, f"bw-{n:03d}.png")
    cv2.imwrite(tmp, bw)
    tune = {"turn": 0, "add_labels": spec["labels"], "drop_labels": spec.get("drop", [])}
    # keys {"none"}: no automatic digit search; every ring comes from rings.yml
    res = T.trace(tmp, n, {"none"}, tm, 0, tune)
    os.remove(tmp)
    res.pop("review", None)
    res["stats"]["missing"] = []
    res["stats"]["method"] = "rings placed by Claude from the page (rings.yml); each key's part found by flooding along the ink from its leader"
    json.dump(res, open(os.path.join(out, f"pdf-{n:03d}.json"), "w"), separators=(",", ":"))
    print(f"page {n}: {res['stats']['keys_found']} keys, {res['stats']['shapes']} shapes")
