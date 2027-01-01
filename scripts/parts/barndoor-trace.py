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
of treating what touches the edge as scanner shadow. `ink: blue` traces from the
blue channel, where orange print is dark. `ends` (key: [[x, y], ...]) says where
each leader line ends, read from the page: the automatic search stops at the first
outline a leader crosses, which is often another part, or the bus around it. With
`ends`, a key gets the outline its leader ends in or on, if no other key's leader
ends there too; the others are marked at the end of their leader. `on_bus: true`
(parts drawn inside a whole bus) allows this for small separate parts only, and
`no_shape` lists keys to mark at the leader's end only. `shapes` (key: [[x, y], ...])
gives a key the whole outline at a point, for a washer or bearing where the leader's end
finds only the hole. `enlarge: N` traces a small scan N times larger, so that its nuts and
washers aren't taken for grain. `erase` ([x0, y0, x1, y1]) blanks creases and stains with no drawing
in them, `dark: N` counts only pixels darker than N as ink (150 unless set; folds are
paler than print), and `keep_edges: true` keeps print that touches the paper's edge. The scan's grey background is
evened out before tracing; the original is never changed.
"""
import functools, glob, json, os, sys
import cv2
import numpy as np
import yaml
from scipy import ndimage

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import trace_drawing as T  # noqa: E402

drawing_box, assign_pixels = T.drawing_box, T.assign_pixels
clear_edges = T.clear_edges
T.read_numbers = lambda ink, keys, tm: []  # every ring comes from rings.yml


def parts_at_ends(ends, max_size, lab, sz, ob, nums, area, ink=None):
    """assign_pixels for a page with `ends`: a key's shape is the outline round the end
    of its leader, or the one right beside it, when it is that key's alone."""
    def size(c):
        s = ob[c - 1]
        return np.hypot(s[0].stop - s[0].start, s[1].stop - s[1].start)

    def usable(c):
        return 60 <= sz[c - 1] and size(c) <= max_size and sz[c - 1] / size(c) >= 4  # not a leader line

    filled = {}

    def holds(c, x, y):
        s = ob[c - 1]
        if not (s[0].start <= y < s[0].stop and s[1].start <= x < s[1].stop):
            return False
        if c not in filled:
            filled[c] = ndimage.binary_fill_holes(lab[s] == c)
        return bool(filled[c][y - s[0].start, x - s[1].start])

    def at(x, y):
        y0, x0 = max(0, y - 14), max(0, x - 14)
        win = lab[y0:y + 15, x0:x + 15]
        ys, xs = np.nonzero(win)
        near = sorted((np.hypot(xx + x0 - x, yy + y0 - y), int(win[yy, xx])) for yy, xx in zip(ys, xs))
        around = sorted((size(c), c) for c in big if holds(c, x, y))
        return around[0][1] if around else next((c for _, c in near if usable(c)), None)

    big = [c for c in range(1, len(ob) + 1) if ob[c - 1] is not None and usable(c)]
    own = np.full(lab.shape, -1, np.int32)
    keys = sorted({str(n["k"]) for n in nums}, key=lambda k: int(k) if k.isdigit() else 0)
    claims = {}
    for k, pts in ends.items():
        for x, y in pts:
            c = at(x, y)
            if c:
                claims.setdefault(c, set()).add(str(k))
    for c, ks in claims.items():
        if len(ks) == 1:
            own[lab == c] = keys.index(next(iter(ks)))
    return own, keys, {}, {str(k): [tuple(p) for p in pts] for k, pts in ends.items()}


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
    g = cv2.imread(src)[:, :, 0].copy() if spec.get("ink") == "blue" else cv2.imread(src, 0)
    big = spec.get("enlarge", 1)
    if big > 1:  # a small scan: trace it larger, so nuts and washers aren't taken for grain
        g = cv2.resize(g, None, fx=big, fy=big, interpolation=cv2.INTER_CUBIC)
        up = lambda p: [v * big if isinstance(v, int) else v for v in p]
        spec = {**spec, **{f: [up(p) for p in spec[f]] for f in ("labels", "drop", "erase") if f in spec},
                **{f: {k: [up(p) for p in pts] for k, pts in spec[f].items()} for f in ("ends", "shapes") if f in spec}}
    bg = cv2.resize(cv2.GaussianBlur(cv2.resize(g, None, fx=.25, fy=.25), (0, 0), 12), (g.shape[1], g.shape[0]))
    norm = cv2.divide(g, bg, scale=255)
    bw = np.where(norm < spec.get("dark", 150), 0, 255).astype("uint8")
    edge = spec.get("edge")
    if edge:
        bw[:edge] = bw[-edge:] = 255
        bw[:, :edge] = bw[:, -edge:] = 255
    T.drawing_box = functools.partial(drawing_box, edge=edge or 40)
    T.clear_edges = (lambda ink, *a, **k: ink) if spec.get("keep_edges") else clear_edges
    T.assign_pixels = functools.partial(parts_at_ends, spec["ends"], 120 if spec.get("on_bus") else 1300) if spec.get("ends") else assign_pixels
    k, lab, st, _ = cv2.connectedComponentsWithStats(255 - bw, 8)
    keep = np.zeros(k, bool)
    keep[1:] = st[1:, cv2.CC_STAT_AREA] >= 6
    bw = np.where(keep[lab], 0, 255).astype("uint8")
    tmp = os.path.join(out, f"bw-{n:03d}.png")
    cv2.imwrite(tmp, bw)
    tune = {"turn": 0, "add_labels": spec["labels"], "drop_labels": spec.get("drop", []), "no_shape": spec.get("no_shape", []),
            "shapes": spec.get("shapes"), "erase": spec.get("erase", []),
            "digit_ink": 6}  # a printed "1" has about 35 pixels here, and fewer on page 2, a smaller scan
    # keys {"none"}: no automatic digit search; every ring comes from rings.yml
    res = T.trace(tmp, n, {"none"}, tm, 0, tune)
    os.remove(tmp)
    res.pop("review", None)
    if big > 1:
        # what is written is in the original scan's pixels
        fr = res["frame"]
        res["img_px"] = [v // big for v in res["img_px"]]
        fr["crop"], fr["scale"] = [v / big for v in fr["crop"]], fr["scale"] * big
    res["stats"]["missing"] = []
    res["stats"]["method"] = ("rings and leader ends read by Claude from the page (rings.yml)" if spec.get("ends") else
                              "rings placed by Claude from the page (rings.yml); each key's part found by flooding along the ink from its leader")
    json.dump(res, open(os.path.join(out, f"pdf-{n:03d}.json"), "w"), separators=(",", ":"))
    print(f"page {n}: {res['stats']['keys_found']} keys, {res['stats']['shapes']} shapes")
