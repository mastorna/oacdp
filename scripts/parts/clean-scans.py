#!/usr/bin/env python3
"""Clean the dark scanner grain and shadows off the edges of the web page images.

usage: clean-scans.py IN_DIR OUT_DIR --readings WORK [--only 29,30] [--report report.json]

IN_DIR holds the page images made from the PDF (page-NNN.png, 1-bit); the
cleaned copies go to OUT_DIR under the same names. The PDF and IN_DIR are
never changed. What goes, and only where it is joined (through small gaps) to
an edge of the page:
  * grain: specks smaller than a printed character, crowded together;
  * shadow: ink covering most of the paper around it, next to grain;
  * solid black at the very edge of the page (the scanner lid).
Printed characters, rules and drawing lines are left alone, even inside the
edge band, unless they lie in solid shadow.

Pages of printed text (lists, contents) also have a printed area: the box
round the words that tesseract read confidently (WORK/raw/tess-NNN.tsv),
grown by a margin. Ink outside that box and joined to the page edge is the
scanner's, and goes. Drawing pages are cleaned with the drawing tracer's own
edge cleaner (trace_drawing.clear_edges), scaled to the image. The report lists, per page, the
share of the page's ink removed, so the pages changed most can be looked at.
"""
import argparse, json, os, sys
import numpy as np
import cv2
from PIL import Image
from scipy import ndimage


def clean(ink, dpi=150):
    s = dpi / 300.0
    odd = lambda k: max(3, int(round(k * s)) | 1)
    h, w = ink.shape
    u8 = ink.astype(np.uint8)
    grown = cv2.dilate(u8, np.ones((odd(9), odd(9)), np.uint8)) > 0
    lab, n = ndimage.label(grown, structure=np.ones((3, 3)))
    edge = set(np.unique(np.concatenate([lab[0, :], lab[-1, :], lab[:, 0], lab[:, -1]])).tolist()) - {0}
    if not edge:
        return ink, 0
    edgemask = np.isin(lab, list(edge))
    specks, m = ndimage.label(ink, structure=np.ones((3, 3)))
    ssz = ndimage.sum(ink, specks, range(1, m + 1))
    small = np.zeros(m + 1, bool); small[1:] = ssz < 60 * s * s          # smaller than a printed character
    sm = small[specks]
    grainy = cv2.blur(sm.astype(np.float32), (odd(61), odd(61))) > 0.08
    near_grain = cv2.dilate(grainy.astype(np.uint8), np.ones((odd(61), odd(61)), np.uint8)) > 0
    shadow = cv2.blur(ink.astype(np.float32), (odd(41), odd(41))) > 0.45
    # solid black reaching the page edge (lid shadow): big, dense, at the border
    border = np.zeros_like(ink); b = odd(15); border[:b, :] = border[-b:, :] = True; border[:, :b] = border[:, -b:] = True
    lidsh = np.zeros_like(ink)
    touch = set(np.unique(specks[border & ink]).tolist()) - {0}
    for c in touch:
        if ssz[c - 1] > 400 * s * s:
            reg = specks == c
            ys, xs = np.nonzero(reg)
            fill = ssz[c - 1] / max(1, (np.ptp(ys) + 1) * (np.ptp(xs) + 1))
            if fill > 0.35:
                lidsh |= reg
    remove = edgemask & ((sm & grainy) | (shadow & near_grain)) | lidsh
    out = ink & ~remove
    return out, int(remove.sum())


def text_box(tsv, sx, sy, w, h):
    """The printed area of a page of text, in image pixels, or None."""
    xs0, ys0, xs1, ys1 = [], [], [], []
    for i, line in enumerate(open(tsv, encoding="utf-8", errors="replace")):
        p = line.rstrip("\n").split("\t")
        if i == 0 or len(p) < 12:
            continue
        try:
            conf = float(p[10])
        except ValueError:
            continue
        txt = p[11].strip()
        if conf < 80 or len(txt) < 2 or not any(c.isalnum() for c in txt):
            continue
        l, t, ww, hh = (int(v) for v in p[6:10])
        xs0.append(l * sx); ys0.append(t * sy); xs1.append((l + ww) * sx); ys1.append((t + hh) * sy)
    if len(xs0) < 15:
        return None
    # every word read confidently (grain is never read as a confident word),
    # with room for the key column and footer marks read less well
    x0, y0, x1, y1 = min(xs0), min(ys0), max(xs1), max(ys1)
    # generous: the key column (left), the column headings (top) and the
    # footer's illustration and page numbers (bottom) are often read badly
    # and never smaller than the book's printed area (column headings at the
    # top, the type column at the right, the footer), which the shadow can
    # cover so that none of it is read
    return (int(min(max(0, x0 - 0.10 * w), 0.06 * w)), int(min(max(0, y0 - 0.05 * h), 0.05 * h)),
            int(max(min(w, x1 + 0.05 * w), 0.90 * w)), int(max(min(h, y1 + 0.08 * h), 0.95 * h))), \
        (int(x0), int(y0), int(x1), int(y1))


def word_boxes(tsv, sx, sy, shape, min_conf=30):
    """Every word tesseract read with some confidence, as a mask: ink there is
    the book's print (a heading or page number the shadow reaches) and stays."""
    h, w = shape
    keep = np.zeros(shape, bool)
    for i, line in enumerate(open(tsv, encoding="utf-8", errors="replace")):
        p = line.rstrip("\n").split("\t")
        if i == 0 or len(p) < 12:
            continue
        try:
            conf = float(p[10])
        except ValueError:
            continue
        txt = p[11].strip()
        if conf < min_conf or len(txt) < 2 or sum(c.isalnum() for c in txt) < 2:
            continue
        l, t, ww, hh = (int(v) for v in p[6:10])
        x0, y0, x1, y1 = int(l * sx) - 3, int(t * sy) - 3, int((l + ww) * sx) + 3, int((t + hh) * sy) + 3
        if (y1 - y0) > 0.04 * h or (x1 - x0) > 0.5 * w:
            continue
        keep[max(0, y0):y1, max(0, x0):x1] = True
    return keep


def edge_bands(ink, words, pad):
    """Solid black bands along the page edges (a lid or binding shadow wider
    than the edge grain): lines from the edge inward that are more than half
    ink, stopping well short of the confidently read words."""
    h, w = ink.shape
    x0, y0, x1, y1 = words
    band = np.zeros_like(ink)
    cx = slice(int(w * .1), int(w * .9)); cy = slice(int(h * .1), int(h * .9))
    lead = int(0.03 * max(h, w))      # the edge may already have been cleared

    def run(idx, frac, mark):
        started = False
        for i, j in enumerate(idx):
            if frac(j) > 0.5:
                started = True; mark(j)
            elif started or i > lead:
                break

    def rows(y): band[y, :] = True
    def cols(x): band[:, x] = True
    run(range(0, max(0, y0 - pad)), lambda y: ink[y, cx].mean(), rows)
    run(range(h - 1, min(h, y1 + pad), -1), lambda y: ink[y, cx].mean(), rows)
    run(range(0, max(0, x0 - pad)), lambda x: ink[cy, x].mean(), cols)
    run(range(w - 1, min(w, x1 + pad), -1), lambda x: ink[cy, x].mean(), cols)
    return band


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inp"); ap.add_argument("out")
    ap.add_argument("--only"); ap.add_argument("--report"); ap.add_argument("--readings", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    names = sorted(f for f in os.listdir(a.inp) if f.startswith("page-") and f.endswith(".png"))
    if a.only:
        want = {int(x) for x in a.only.split(",")}
        names = [f for f in names if int(f[5:8]) in want]
    rep = {}
    for f in names:
        im = Image.open(os.path.join(a.inp, f))
        ink = np.array(im.convert("L")) < 128
        dpi = 150 * im.size[0] / 1599 if im.size[0] < im.size[1] else 150 * im.size[1] / 1599
        n = int(f[5:8])
        flags = []
        if ink.mean() > 0.5:
            # a page printed white on black (section title pages): left as it is
            Image.open(os.path.join(a.inp, f)).save(os.path.join(a.out, f))
            rep[n] = {"kind": "dark page", "removed": 0.0, "flags": ["dark page, not cleaned"]}
            continue
        out, gone = clean(ink, dpi)
        tsv = os.path.join(a.readings, "raw", "tess-%03d.tsv" % n)
        ref = os.path.join(a.readings, "page-%03d.png" % n)
        box = None
        if os.path.exists(tsv) and os.path.exists(ref):
            rw, rh = Image.open(ref).size
            tb = text_box(tsv, ink.shape[1] / rw, ink.shape[0] / rh, ink.shape[1], ink.shape[0])
            box, words = tb if tb else (None, None)
        if box and (box[2] - box[0]) < 0.55 * ink.shape[1]:
            flags.append("printed area too narrow to trust; edges cleaned gently only")
            box = None
        if box:
            x0, y0, x1, y1 = box
            outside = np.ones_like(ink); outside[y0:y1, x0:x1] = False
            # a solid shadow band along an edge goes too, with the ragged ink
            # hanging off it, but never closer than 1% of the page to the words
            pad = int(0.01 * max(ink.shape))
            band = edge_bands(out, words, pad)
            if band.any():
                # the ragged ink hanging off the band: pieces touching it that
                # lie wholly within 2.5% of the page from it
                near = cv2.dilate(band.astype(np.uint8), np.ones((7, 7), np.uint8)) > 0
                k = int(0.025 * max(ink.shape)) | 1
                zone = cv2.dilate(band.astype(np.uint8), np.ones((k, k), np.uint8)) > 0
                rest = out & ~band
                lab2, m2 = ndimage.label(rest, structure=np.ones((3, 3)))
                hit = set(np.unique(lab2[near & rest]).tolist()) - {0}
                fringe = np.zeros_like(ink)
                for c, sl in enumerate(ndimage.find_objects(lab2), 1):
                    if c in hit and zone[sl][lab2[sl] == c].all():
                        fringe[sl] |= lab2[sl] == c
                # inside the printed area only solid shadow goes, so words the
                # shadow reaches (a heading, a page number) are kept
                dense = cv2.blur(out.astype(np.float32), (31, 31)) > 0.6
                inbox = ~outside
                rm0 = out & ((band & (dense | outside)) | (fringe & outside))
                gone += int(rm0.sum()); out = out & ~rm0
            # only ink joined to the page edge: a stray mark of the book's own stays
            g = cv2.dilate((out | band).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
            lab, _ = ndimage.label(g, structure=np.ones((3, 3)))
            edge = set(np.unique(np.concatenate([lab[0, :], lab[-1, :], lab[:, 0], lab[:, -1]])).tolist()) - {0}
            rm = outside & out & np.isin(lab, list(edge))
            gone += int(rm.sum()); out = out & ~rm
            kind = "text"
        else:
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
            import trace_drawing as T
            before = int(out.sum())
            out = T.clear_edges(out, scale=dpi / 400.0)
            gone += before - int(out.sum())
            kind = "drawing"
        if box:
            keep = word_boxes(tsv, ink.shape[1] / rw, ink.shape[0] / rh, ink.shape)
            back = ink & keep & ~out
            gone -= int(back.sum()); out = out | back
        # the middle of the page must come through almost untouched
        h, w = ink.shape
        mid = (slice(int(h * .15), int(h * .85)), slice(int(w * .15), int(w * .85)))
        lost = 1 - out[mid].sum() / max(1, ink[mid].sum())
        if lost > 0.04:
            flags.append(f"cleaning would remove {lost:.0%} of the middle of the page; edges cleaned gently only")
            out, gone = clean(ink, dpi)
            if 1 - out[mid].sum() / max(1, ink[mid].sum()) > 0.04:
                out, gone = ink, 0
                flags.append("left as it is")
        Image.fromarray(np.where(out, 0, 255).astype(np.uint8)).convert("1").save(os.path.join(a.out, f))
        rep[n] = {"kind": kind, "removed": round(gone / max(1, int(ink.sum())), 4), "flags": flags}
    if a.report:
        json.dump(rep, open(a.report, "w"), indent=0)
    print(f"cleaned {len(names)} pages; most changed:", sorted(((k, v["removed"]) for k, v in rep.items()), key=lambda kv: -kv[1])[:12])


if __name__ == "__main__":
    main()
