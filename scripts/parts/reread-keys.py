#!/usr/bin/env python3
"""Re-read the Key No. column of every parts-list row from the PDF's own scan.

For each list page, the key cell of a row is the strip left of the part-number
column, on the row's first text line. Each cell is cleaned of copier speckle and
read by Tesseract as a single short line (digits, letter prefix, dash).
Output: JSON lines {id, pdf, read, conf, cell:[x0,y0,x1,y1]} to OUT.
Usage: reread.py PDF ROWS_JSON OUT [pdf pages...]
"""
import json, os, subprocess, sys, tempfile, statistics, re
from collections import defaultdict
import cv2, numpy as np
import pytesseract

pdf, rows_path, out_path = sys.argv[1:4]
only = {int(x) for x in sys.argv[4:]}
rows = json.load(open(rows_path))
by_page = defaultdict(list)
for r in rows:
    if r["bbox"] and (not only or r["pdf"] in only):
        by_page[r["pdf"]].append(r)

done = set()
if os.path.exists(out_path):
    for l in open(out_path):
        done.add(json.loads(l)["pdf"])
out = open(out_path, "a")
tmp = tempfile.mkdtemp()

def page_image(n):
    for f in os.listdir(tmp):
        os.remove(os.path.join(tmp, f))
    subprocess.run(["pdfimages", "-f", str(n), "-l", str(n), "-png", pdf, os.path.join(tmp, "x")], check=True)
    fs = sorted(os.listdir(tmp))
    return cv2.imread(os.path.join(tmp, fs[0]), cv2.IMREAD_GRAYSCALE)

def read_cell(img, x0, y0, x1, y1):
    cell = img[y0:y1, x0:x1]
    if cell.size == 0:
        return {"read": "", "conf": -1, "ink": 0}
    _, bw = cv2.threshold(cell, 150, 255, cv2.THRESH_BINARY_INV)
    num, lab, st, _ = cv2.connectedComponentsWithStats(bw, 8)
    keep = np.zeros_like(bw)
    for i in range(1, num):
        x, y, ww, hh, a = st[i]
        if y == 0 or y + hh >= cell.shape[0] or hh > 70:  # ruled lines run off the cell
            continue
        if 60 <= a and 22 <= hh <= 60 and 6 <= ww <= 45 and a / (ww * hh) >= 0.22:  # glyphs ~25-45 px tall
            keep[lab == i] = 255
        elif a >= 25 and 15 <= ww <= 60 and 3 <= hh <= 12:  # the dash
            keep[lab == i] = 255
    ink = int(keep.sum() // 255)
    if ink == 0:
        return {"read": "", "conf": -1, "ink": 0}
    big = cv2.resize(255 - keep, None, fx=1.5, fy=1.5, interpolation=cv2.INTER_NEAREST)
    big = cv2.copyMakeBorder(big, 20, 20, 20, 20, cv2.BORDER_CONSTANT, value=255)
    txt, conf, alt = "", -1.0, ""
    for psm in ("7", "8", "10"):
        d = pytesseract.image_to_data(big, config=CFG.replace("--psm 7", "--psm " + psm), output_type=pytesseract.Output.DICT)
        toks = [(t, c) for t, c in zip(d["text"], d["conf"]) if t.strip()]
        if not toks: continue
        t = " ".join(t for t, _ in toks); c = min(float(c) for _, c in toks)
        if c > conf: alt, txt, conf = txt, t, c
        if conf >= 90: break
    return {"read": txt, "conf": conf, "alt": alt, "ink": ink, "_img": 255 - keep}

CFG = "--psm 7 -c tessedit_char_whitelist=0123456789ABCDE-"
for n in sorted(by_page):
    if n in done:
        continue
    img = page_image(n)
    h, w = img.shape
    rs = by_page[n]
    # the part-number column starts where most row boxes start
    # find the key column from the ink itself: on the rows' first lines, the key
    # digits form a narrow band left of the part numbers, with a clear gap between
    bx0, bx1 = int(0.06 * w), int(0.36 * w)
    prof = np.zeros(bx1 - bx0)
    for r in rs:
        y0 = max(0, r["bbox"][1] - 6); y1 = min(h, r["bbox"][1] + 90)
        band = img[y0:y1, bx0:bx1]
        row_occ = np.zeros(bx1 - bx0, dtype=bool)  # each row counts once per column
        _, bw = cv2.threshold(band, 150, 255, cv2.THRESH_BINARY_INV)
        num, lab, st, _ = cv2.connectedComponentsWithStats(bw, 8)
        for i in range(1, num):
            x, y, ww, hh, a = st[i]
            if y == 0 or y + hh >= band.shape[0]:  # cut by the band's edge: a ruled line, not a glyph
                continue
            if (60 <= a and 22 <= hh <= 60 and 6 <= ww <= 45 and a / (ww * hh) >= 0.22) or (a >= 25 and 15 <= ww <= 60 and 3 <= hh <= 12):
                row_occ[x:x + ww] = True
        prof += row_occ
    occ = prof >= max(2, 0.25 * len(rs))
    xs = np.where(occ)[0]
    pn_x = None
    if len(xs):
        start = xs[0]; run_gap = 0; end = start
        for x in range(start, len(occ)):
            if occ[x]: end = x; run_gap = 0
            else:
                run_gap += 1
                if run_gap >= 30: break
        if end - start <= 0.06 * w:   # a narrow band: the key column
            key_x0, pn_x = bx0 + start, bx0 + end + 25
    if pn_x is None:
        x0s = sorted(r["bbox"][0] for r in rs if 0.10 * w <= r["bbox"][0] <= 0.20 * w)
        pn_x = statistics.median(x0s) if x0s else 0.145 * w
        key_x0 = None
    x0s_b = sorted(rr["bbox"][0] for rr in rs if 0.10 * w <= rr["bbox"][0] <= 0.20 * w)
    pn_b = statistics.median(x0s_b) if x0s_b else 0.145 * w
    spans = [(max(0, int(pn_b - 12) - int(0.06 * w)), int(pn_b - 12))]
    if key_x0 is not None:
        spans.insert(0, (max(0, int(key_x0) - 25), int(pn_x)))
    for r in rs:
        bx0, by0, bx1, by1 = r["bbox"]
        y0 = max(0, by0 - 6); y1 = min(h, by0 + 95, by1 + 6)
        best = None
        for x0, x1 in spans:
            res = read_cell(img, x0, y0, x1, y1)
            res["cell"] = [x0, y0, x1, y1]
            score = (bool(re.fullmatch(r"[A-E]?\d{1,3}", res["read"].replace(" ", ""))), res["conf"])
            if best is None or score > best[0]:
                best = (score, res)
        res = best[1]
        if os.environ.get("DUMP") and res.get("_img") is not None: cv2.imwrite(f"/tmp/keyfix/cells/{r['id']}.png", res["_img"])
        res.pop("_img", None)
        out.write(json.dumps({"id": r["id"], "pdf": n, **res}) + "\n")
    out.flush()
    print(n, len(rs), flush=True)
