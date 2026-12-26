#!/usr/bin/env python3
"""Trace a drawing page of the 1963 parts book into a "living drawing".

The repeatable version of the Illustration 32 method
(docs: claude/design/living-drawings-and-design-guide.md, Part 1), with the
hand-tuned steps replaced by automatic ones:

  * orientation: the turn (0, 90 or 270 degrees clockwise) under which the
    most of the illustration's own key numbers can be read;
  * callout labels: tesseract finds 1-3 digit numbers; only numbers that are
    keys in that illustration's parts list are kept;
  * part shapes: from each label, follow its leader line to the outline it
    touches; an outline reached from exactly one label gets that key.
    Everything else stays in the shared "lines" layer.

So every key found gets a ring on the drawing, and some keys also get their
own shape. Both are machine-placed and are labelled as such on the site.

Input is the page's embedded scan image (pdfimages -png), never a render.
Output (one JSON per page) goes OUTSIDE the repository:
  { pdf_page, frame: {rotate, crop, scale}, img_px, lines, parts, boxes,
    labels, stats }

Usage:
  python3 -I scripts/parts/trace_drawing.py --image p-347.png --pdf-page 341 \
      --keys 1,2,3 --out ill32-341.json
Needs numpy, pillow, scipy, scikit-image and the tesseract command (all free).
"""
import argparse, json, re, subprocess, sys, tempfile, os
import numpy as np
from PIL import Image
from scipy import ndimage
from skimage import measure

SCALE = 0.5          # user space = half the 300 dpi pixels (as Illustration 32)
BIG = 2500           # an outline must have this many ink pixels to be a part shape
NUM_RE = re.compile(r"^[ABC]?\d{1,3}$")
CHARS = "0123456789ABC"


def turned(ink, rot):
    """rot = degrees clockwise."""
    return {0: ink, 90: np.rot90(ink, -1), 270: np.rot90(ink, 1)}[rot]


def digit_tokens(ink):
    """Groups of digit-sized ink blobs side by side: the candidates for callout numbers."""
    lab, n = ndimage.label(ink, structure=np.ones((3, 3)))
    blobs = []
    for i, sl in enumerate(ndimage.find_objects(lab)):
        h = sl[0].stop - sl[0].start; w = sl[1].stop - sl[1].start
        if 15 <= h <= 56 and 2 <= w <= 42:
            blobs.append([sl[1].start, sl[0].start, sl[1].stop, sl[0].stop])
    blobs.sort(key=lambda b: (b[0], b[1]))
    used = [False] * len(blobs); toks = []
    for i, b in enumerate(blobs):
        if used[i]:
            continue
        used[i] = True; g = list(b); cnt = 1; members = [b]
        grew = True
        while grew and cnt < 4:
            grew = False
            for j in range(i + 1, len(blobs)):
                c = blobs[j]
                gh = g[3] - g[1]
                # digits of one number: a gap and a baseline in proportion to the type size
                if used[j] or c[0] - g[2] > max(9, 0.45 * gh):
                    continue
                if c[0] >= g[2] - 2 and abs(c[3] - g[3]) < max(8, 0.3 * gh):
                    used[j] = True; g = [min(g[0], c[0]), min(g[1], c[1]), max(g[2], c[2]), max(g[3], c[3])]; cnt += 1; grew = True
                    members.append(c)
                    break
        toks.append({"box": g, "blobs": members})
    return toks


def tesseract_tokens(ink, toks):
    """Tesseract readings of candidate tokens, in one pass over a grid of enlarged crops: [(token, text, conf)]."""
    if not toks:
        return []
    CW, CH, UP = 240, 130, 3
    cols = 12; rows = (len(toks) + cols - 1) // cols
    sheet = Image.new("L", (cols * CW, rows * CH), 255)
    for i, tk in enumerate(toks):
        x0, y0, x1, y1 = tk["box"]
        crop = ink[max(0, y0 - 3):y1 + 3, max(0, x0 - 3):x1 + 3]
        im = Image.fromarray(np.where(crop, 0, 255).astype(np.uint8))
        im = im.resize((im.width * UP, im.height * UP), Image.LANCZOS)
        if im.width > CW - 20:
            continue
        sheet.paste(im, ((i % cols) * CW + 20, (i // cols) * CH + 20))
    with tempfile.TemporaryDirectory() as td:
        p = os.path.join(td, "s.png")
        sheet.save(p)
        out = subprocess.run(["tesseract", p, "-", "--psm", "11", "-c", "tessedit_char_whitelist=" + CHARS, "tsv"],
                             capture_output=True, text=True, check=True).stdout
    res = []
    for line in out.splitlines()[1:]:
        f = line.split("\t")
        if len(f) < 12 or not NUM_RE.match(f[11].strip()):
            continue
        x, y, w, h = (int(v) for v in f[6:10])
        i = (y + h // 2) // CH * cols + (x + w // 2) // CW
        if i < len(toks):
            res.append((toks[i], f[11].strip(), float(f[10])))
    return res


GW, GH = 16, 24


def glyph(ink, b):
    x0, y0, x1, y1 = b
    g = Image.fromarray(np.where(ink[y0:y1, x0:x1], 255, 0).astype(np.uint8)).resize((GW, GH), Image.BILINEAR)
    v = np.asarray(g, np.float32) / 255
    v = v - v.mean()
    return v / (np.linalg.norm(v) + 1e-6)


def learn_glyphs(inks):
    """Digit shapes from confident multi-digit tesseract readings (one blob per digit)."""
    samples = {c: [] for c in CHARS}
    for ink in inks:
        toks = digit_tokens(ink)
        for tk, txt, conf in tesseract_tokens(ink, toks):
            if conf >= 80 and len(txt) == len(tk["blobs"]) >= 2:
                for ch, b in zip(txt, tk["blobs"]):
                    samples[ch].append(glyph(ink, b))
    tm = {}
    for d, s in samples.items():
        if len(s) >= 3:
            v = np.mean(s, 0); v = v - v.mean(); tm[d] = v / np.linalg.norm(v)
    return tm, {d: len(s) for d, s in samples.items()}


def classify(ink, tk, tm, thr=0.72, margin=0.06):
    txt = ""; low = 1.0
    for b in tk["blobs"]:
        g = glyph(ink, b)
        sc = sorted(((float((g * v).sum()), d) for d, v in tm.items()), reverse=True)
        if sc[0][0] < thr or (len(sc) > 1 and sc[0][0] - sc[1][0] < margin):
            return None, 0
        txt += sc[0][1]; low = min(low, sc[0][0])
    if any(c.isalpha() for c in txt[1:]):
        return None, 0
    return txt, low


def key_text(txt):
    """How keys are written in the parts data: 7, "A 53"."""
    txt = txt.lstrip("0") if txt[0].isdigit() else txt[0] + txt[1:].lstrip("0")
    if not txt or txt[-1:].isalpha():
        return None
    return int(txt) if txt[0].isdigit() else txt[0] + " " + txt[1:]


def page_glyphs(ink, toks, tm):
    """The book's digit shapes, replaced by this page's own where tesseract reads enough of them confidently."""
    samples = {}
    for tk, txt, conf in tesseract_tokens(ink, toks):
        if conf >= 70 and len(txt) == len(tk["blobs"]) >= 2:
            for ch, b in zip(txt, tk["blobs"]):
                samples.setdefault(ch, []).append(glyph(ink, b))
    out = dict(tm)
    for ch, s in samples.items():
        if len(s) >= 2:
            v = np.mean(s, 0) + 0.5 * tm.get(ch, 0); v = v - v.mean(); out[ch] = v / np.linalg.norm(v)
    return out


def decode(gl, cands, min_mean=0.62, min_char=0.42, margin=0.04):
    """Best key for a token: gl = per-blob {char: score}; cands = key texts with as many characters as blobs."""
    scored = sorted(((sum(g.get(c, -1) for g, c in zip(gl, txt)) / len(txt), txt) for txt in cands), reverse=True)
    if not scored:
        return None, 0
    best, txt = scored[0]
    if best < min_mean or min(g.get(c, -1) for g, c in zip(gl, txt)) < min_char:
        return None, 0
    if len(scored) > 1 and best - scored[1][0] < margin:
        return None, 0
    return txt, best


def read_numbers(ink, keys, tm):
    """Callout numbers on the (turned) page that are keys of the illustration.

    Each candidate is matched against the illustration's own keys, character
    by character, using the digit shapes. A page of a sub-illustration (A1,
    B5...) prints its keys as "A53"; when most lettered readings share one
    letter, a plain number on that page is read with it too (a leader line
    touching the letter often hides it)."""
    ink = ndimage.median_filter(ink, size=3)   # drop scanner grain stuck to the digits
    toks = digit_tokens(ink)
    tm = page_glyphs(ink, toks, tm)
    texts = {str(k).replace(" ", ""): k for k in keys}
    # every number a callout could be, not only the list's keys: a callout whose
    # key the list is missing must not be "corrected" into a similar key that it has
    universe = set(texts) | {str(n) for n in range(1, 200)}
    if any(t[0].isalpha() for t in texts):
        universe |= {L + str(n) for L in {t[0] for t in texts if t[0].isalpha()} for n in range(1, 200)}
    by_len = {}
    for txt in universe:
        by_len.setdefault(len(txt), []).append(txt)
    reads = []
    H, W = ink.shape
    for tk in toks:
        x0, y0, x1, y1 = tk["box"]
        # a callout stands in clear paper: little ink in a band around it (a leader line is allowed)
        ring = ink[max(0, y0 - 6):min(H, y1 + 6), max(0, x0 - 6):min(W, x1 + 6)].sum() - ink[y0:y1, x0:x1].sum()
        band = (min(H, y1 + 6) - max(0, y0 - 6)) * (min(W, x1 + 6) - max(0, x0 - 6)) - (y1 - y0) * (x1 - x0)
        if ring > 0.10 * band:
            continue
        gl = []
        for b in tk["blobs"]:
            g = glyph(ink, b)
            gl.append({c: float((g * v).sum()) for c, v in tm.items()})
        strict = dict(min_mean=0.8, margin=0.08) if len(gl) == 1 else {}
        txt, sc = decode(gl, by_len.get(len(gl), []), **strict)
        alt = None
        # a letter hidden by a leader line: the digits alone, read as numbers
        if all(c in "0123456789" for c in texts) is False:
            alt = decode(gl, [t for t in by_len.get(len(gl), []) if t[0].isdigit()], **strict)
        reads.append((tk, txt, sc, alt))
    letters = [txt[0] for _, txt, _, _ in reads if txt and txt[0].isalpha() and txt in texts]
    plain = [txt for _, txt, _, _ in reads if txt and txt[0].isdigit() and txt in texts]
    prefix = None
    if letters:
        top = max(set(letters), key=letters.count)
        if letters.count(top) >= 3 and letters.count(top) > len(plain):
            prefix = top
    found = []
    for tk, txt, sc, alt in reads:
        if prefix and (txt is None or txt[0].isdigit()) and alt and alt[0] and (prefix + alt[0]) in texts:
            txt, sc = prefix + alt[0], alt[1]
        if txt and txt in texts:
            found.append({"k": texts[txt], "box": tk["box"], "conf": round(sc * 100, 1)})
    return found


def best_turn(ink, keys, candidates, tm):
    best = None
    for rot in candidates:
        nums = read_numbers(turned(ink, rot), keys, tm)
        score = len({n["k"] for n in nums})
        if best is None or score > best[1]:
            best = (rot, score, nums)
    return best


def dedupe(nums):
    """One label per key: keep the most confident reading (a key printed twice keeps both if far apart)."""
    out = []
    for n in sorted(nums, key=lambda n: -n["conf"]):
        cx = (n["box"][0] + n["box"][2]) / 2; cy = (n["box"][1] + n["box"][3]) / 2
        if any(o["k"] == n["k"] and abs(o["cx"] - cx) < 60 and abs(o["cy"] - cy) < 60 for o in out):
            continue
        # a key is rarely printed more than twice on one page: more is a misreading
        if sum(1 for o in out if o["k"] == n["k"]) >= 2:
            continue
        out.append(dict(n, cx=cx, cy=cy))
    return out


def crop_box(ink, pad=24, edge=40):
    lab, n = ndimage.label(ink, structure=np.ones((3, 3)))
    sz = ndimage.sum(ink, lab, range(1, n + 1))
    keep = np.isin(lab, np.nonzero(sz >= 30)[0] + 1)
    h, w = ink.shape
    keep[:edge, :] = keep[-edge:, :] = False; keep[:, :edge] = keep[:, -edge:] = False  # scanner edges
    ys, xs = np.nonzero(keep)
    return [max(0, int(xs.min()) - pad), max(0, int(ys.min()) - pad), min(w, int(xs.max()) + pad), min(h, int(ys.max()) + pad)]


def drawing_box(ink, nums, pad=220, edge=40):
    """The drawing area: around the callouts, grown to take in the outlines they point at.
    Keeps the scanner's grain and dark page edges (common on fold-outs) out of the tracing."""
    h, w = ink.shape
    if not nums:
        return crop_box(ink)
    xs0 = min(n["box"][0] for n in nums); ys0 = min(n["box"][1] for n in nums)
    xs1 = max(n["box"][2] for n in nums); ys1 = max(n["box"][3] for n in nums)
    P = [max(edge, xs0 - pad), max(edge, ys0 - pad), min(w - edge, xs1 + pad), min(h - edge, ys1 + pad)]
    lab, n = ndimage.label(ink, structure=np.ones((3, 3)))
    sz = ndimage.sum(ink, lab, range(1, n + 1))
    inside = np.unique(lab[P[1]:P[3], P[0]:P[2]])
    box = list(P)
    obs = ndimage.find_objects(lab)
    for c in inside.tolist():
        if not c or sz[c - 1] < 1000:
            continue
        sl = obs[c - 1]
        # an outline the window cuts through: take it whole, but grow at most
        # `grow` px past the window, so dark page edges and grain stay out
        grow = 600
        x0 = max(sl[1].start, P[0] - grow); y0 = max(sl[0].start, P[1] - grow)
        x1 = min(sl[1].stop, P[2] + grow); y1 = min(sl[0].stop, P[3] + grow)
        box = [min(box[0], x0), min(box[1], y0), max(box[2], x1), max(box[3], y1)]
    return [max(edge, box[0] - 24), max(edge, box[1] - 24), min(w - edge, box[2] + 24), min(h - edge, box[3] + 24)]


def assign_parts(lab, sz, nums):
    """key -> set of component ids, following each label's leader line."""
    h, w = lab.shape
    reach = {}  # component id -> set of keys that reach it
    lead = {}   # leader-line component id -> set of keys it starts at
    ends = {}   # key -> [(x, y)] where its leader line ends (at the part)
    glyph = set()
    for n in nums:
        x0, y0, x1, y1 = (int(v) for v in n["box"])
        glyph.update(np.unique(lab[max(0, y0):y1, max(0, x0):x1]).tolist())
    glyph.discard(0)
    for n in nums:
        x0, y0, x1, y1 = (int(v) for v in n["box"])
        m = 14  # the leader starts within this many px of the number
        win = lab[max(0, y0 - m):min(h, y1 + m), max(0, x0 - m):min(w, x1 + m)]
        near = [c for c in np.unique(win).tolist() if c and c not in glyph]
        targets = set()
        for c in near:
            if sz[c - 1] >= BIG:
                targets.add(c)          # leader merged with its part
                continue
            # a separate leader: follow it to its far end
            ys, xs = np.nonzero(lab == c) if sz[c - 1] < 4000 else ([], [])
            if len(xs) < 8:
                continue
            d = (xs - n["cx"]) ** 2 + (ys - n["cy"]) ** 2
            i = int(np.argmax(d)); ex, ey = int(xs[i]), int(ys[i])
            span = np.sqrt(d[i])
            if span < 30:
                continue                # a dot or a stray mark, not a leader
            sl = ndimage.find_objects((lab == c).astype(np.int8))[0]
            diag = ((sl[0].stop - sl[0].start) ** 2 + (sl[1].stop - sl[1].start) ** 2) ** 0.5
            if sz[c - 1] / max(1.0, diag) < 7:   # a thin stroke: the leader line itself
                lead.setdefault(c, set()).add(n["k"])
                ends.setdefault(n["k"], []).append((ex, ey))
            win2 = lab[max(0, ey - 6):min(h, ey + 7), max(0, ex - 6):min(w, ex + 7)]
            for c2 in np.unique(win2).tolist():
                if c2 and c2 != c and c2 not in glyph and sz[c2 - 1] >= BIG:
                    targets.add(c2)
        if len(targets) == 1:          # one clear outline at the leader's end
            reach.setdefault(targets.pop(), set()).add(n["k"])
    parts = {}
    for c, ks in reach.items():
        if len(ks) == 1:                # reached from exactly one key
            parts.setdefault(ks.pop(), set()).add(c)
    leaders = {c: next(iter(ks)) for c, ks in lead.items() if len(ks) == 1}
    return parts, leaders, ends


def path_for(mask, off, tr, thr=0.5, sig=1.4, tol=1.2, up=2):
    y0, x0 = off
    m = np.pad(mask, 2).astype(np.float32)
    u = ndimage.zoom(m, up, order=1)
    u = ndimage.gaussian_filter(u, sig)
    d = []
    for c in measure.find_contours(u, thr):
        c = measure.approximate_polygon(c, tol)
        if len(c) < 3:
            continue
        c = c / up
        pts = [tr(x + x0 - 2, y + y0 - 2) for y, x in c]
        d.append("M" + " ".join("%.1f %.1f" % p for p in pts) + "Z")
    return "".join(d)


def trace(image, pdf_page, keys, tm, turn=None, tune=None):
    """tune: a page's hand corrections (drawing-tuning.yml), in turned-page pixels."""
    tune = tune or {}
    if turn is None and tune.get("turn") is not None:
        turn = tune["turn"]
    im = Image.open(image)
    raw = np.array(im.convert("L")) < 128
    rot, score, nums = best_turn(raw, keys, [turn] if turn is not None else [90, 0, 270], tm)
    ink = turned(raw, rot)
    nums = dedupe(nums)
    # hand corrections to the rings
    near = lambda n, x, y: abs(n["cx"] - x) < 40 and abs(n["cy"] - y) < 40
    for k, x, y in tune.get("drop_labels", []):
        nums = [n for n in nums if not (str(n["k"]) == str(k) and near(n, x, y))]
    for k, x, y in tune.get("add_labels", []):
        k = int(k) if str(k).isdigit() else str(k)
        nums.append({"k": k, "box": [x - 15, y - 12, x + 15, y + 12], "conf": 100.0, "cx": x, "cy": y, "hand": True})
    X0, Y0, X1, Y1 = drawing_box(ink, nums)
    sub = ink.copy(); sub[:, :X0] = False; sub[:, X1:] = False; sub[:Y0, :] = False; sub[Y1:, :] = False
    lab, n = ndimage.label(sub, structure=np.ones((3, 3)))
    sz = ndimage.sum(sub, lab, range(1, n + 1))
    ob = ndimage.find_objects(lab)
    owner = {}
    area = (X1 - X0) * (Y1 - Y0)
    shapes, leader_of, ends = assign_parts(lab, sz, nums)
    for k, cs in shapes.items():
        for c in cs:
            sl = ob[c - 1]
            # an outline covering a large part of the drawing (a body shell, a frame) is
            # shared by many keys: leave it in the lines layer rather than give it to one
            if (sl[0].stop - sl[0].start) * (sl[1].stop - sl[1].start) > 0.12 * area:
                continue
            owner[c] = k
    # hand corrections to the shapes: drop a key's shape, or give a key the outline under a point
    for k in tune.get("no_shape", []):
        owner = {c: kk for c, kk in owner.items() if str(kk) != str(k)}
    for k, pts in (tune.get("shapes") or {}).items():
        k = int(k) if str(k).isdigit() else str(k)
        for x, y in pts:
            win = lab[max(0, y - 15):y + 16, max(0, x - 15):x + 16]
            ids, cnt = np.unique(win[win > 0], return_counts=True)
            if not len(ids):
                raise ValueError(f"PDF {pdf_page}: no ink near ({x}, {y}) for key {k}")
            owner[int(ids[np.argmax(cnt)])] = k
    tr = lambda x, y: ((x - X0) * SCALE, (y - Y0) * SCALE)
    parts, boxes, lines, leaders = {}, {}, [], {}
    for i, sl in enumerate(ob):
        if sl is None or sz[i] < 40:      # scanner grain
            continue
        k = owner.get(i + 1)
        mask = lab[sl] == i + 1
        p = path_for(mask, (sl[0].start, sl[1].start), tr, 0.5 if k else 0.42)
        if k is None:
            lk = leader_of.get(i + 1)
            if lk is not None:
                leaders[str(lk)] = leaders.get(str(lk), "") + p
            else:
                lines.append(p)
            continue
        parts[str(k)] = parts.get(str(k), "") + p
        u0, v0 = tr(sl[1].start, sl[0].start); u1, v1 = tr(sl[1].stop, sl[0].stop)
        b = boxes.get(str(k), [1e9, 1e9, -1e9, -1e9])
        boxes[str(k)] = [min(b[0], u0), min(b[1], v0), max(b[2], u1), max(b[3], v1)]
    labels = [[str(nn["k"]), round((nn["cx"] - X0) * SCALE, 1), round((nn["cy"] - Y0) * SCALE, 1)] for nn in nums]
    found = sorted({str(nn["k"]) for nn in nums})
    return {
        "pdf_page": pdf_page,
        "frame": {"rotate": rot, "crop": [X0, Y0, X1, Y1], "scale": SCALE},
        "img_px": [raw.shape[1], raw.shape[0]],
        "lines": "".join(lines),
        "parts": parts,
        "boxes": {k: [round(v) for v in b] for k, b in boxes.items()},
        "labels": sorted(labels, key=lambda l: (l[0], l[1])),
        # each key's leader line, and where it meets its part: lit up on hover and select
        "leaders": leaders,
        "ends": {str(k): [[round((x - X0) * SCALE, 1), round((y - Y0) * SCALE, 1)] for x, y in pts]
                 for k, pts in ends.items() if X0 <= pts[0][0] <= X1},
        "stats": {"keys_in_list": len(keys), "keys_found": len(found), "shapes": len(parts), "hand_tuned": bool(tune),
                  "missing": sorted(map(str, set(keys) - set(found))),
                  "method": "automatic: digit shapes learned from the book, callouts filtered by list keys; leader-line shape assignment"},
    }


def main():
    ap = argparse.ArgumentParser(description="Trace one drawing page (see scripts/parts/trace_all.py for the whole book)")
    ap.add_argument("--image", required=True)
    ap.add_argument("--pdf-page", type=int, required=True)
    ap.add_argument("--keys", required=True, help="comma-separated keys from the illustration's parts list")
    ap.add_argument("--glyphs", required=True, help="digit shapes (.npz) written by trace_all.py")
    ap.add_argument("--turn", type=int, choices=[0, 90, 270])
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    keys = {int(k) if k.strip().isdigit() else k.strip() for k in a.keys.split(",") if k.strip()}
    tm = dict(np.load(a.glyphs))
    res = trace(a.image, a.pdf_page, keys, tm, a.turn)
    with open(a.out, "w") as f:
        json.dump(res, f, separators=(",", ":"))
    s = res["stats"]
    print(f"PDF {a.pdf_page}: turn {res['frame']['rotate']}, {s['keys_found']}/{s['keys_in_list']} keys found, {s['shapes']} shapes")


if __name__ == "__main__":
    main()
