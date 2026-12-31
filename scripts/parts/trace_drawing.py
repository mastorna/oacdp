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


def erase_lines(ink, min_len=60):
    """The page without its long straight strokes: leader lines that touch a
    number would otherwise join its digits into one blob too big to read."""
    import cv2
    im = ink.astype(np.uint8) * 255
    segs = cv2.HoughLinesP(im, 1, np.pi / 360, threshold=40, minLineLength=min_len, maxLineGap=3)
    if segs is None:
        return ink
    mask = np.zeros_like(im)
    for x0, y0, x1, y1 in segs[:, 0]:
        cv2.line(mask, (int(x0), int(y0)), (int(x1), int(y1)), 255, 3)
    return ink & (mask == 0)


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
            # the examples themselves too: the book letters its numbers in two
            # styles (bold in circles, thin without), which one average blurs
            tm["S_" + d] = np.stack(s[:400]).reshape(len(s[:400]), -1)
    return tm, {d: len(s) for d, s in samples.items()}


def scores(g, tm):
    """How well a blob matches each character: the better of the average shape
    and the closest few real examples of it."""
    out = {}
    flat = g.reshape(-1)
    for c, v in tm.items():
        if c.startswith("S_"):
            continue
        s = float((g * v).sum())
        ex = tm.get("S_" + c)
        if ex is not None and len(ex) >= 3:
            d = ex @ flat
            k = min(3, len(d))
            s = max(s, float(np.sort(d)[-k:].mean()))
        out[c] = s
    return out


def classify(ink, tk, tm, thr=0.72, margin=0.06):
    txt = ""; low = 1.0
    for b in tk["blobs"]:
        g = glyph(ink, b)
        sc = sorted(((s, d) for d, s in scores(g, tm).items()), reverse=True)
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
            mine = np.stack(s).reshape(len(s), -1)
            out["S_" + ch] = np.concatenate([tm["S_" + ch], mine]) if ("S_" + ch) in tm else mine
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
    ink = erase_lines(ink)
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
            if os.environ.get("TRACE_DEBUG3"):
                print("crowded", tk["box"], file=sys.stderr)
            continue
        gl, glk = [], []
        for b in tk["blobs"]:
            g = glyph(ink, b)
            gl.append({c: float((g * v).sum()) for c, v in tm.items() if not c.startswith("S_")})
            glk.append(scores(g, tm))
        strict = dict(min_mean=0.8, margin=0.08) if len(gl) == 1 else {}
        txt, sc = decode(gl, by_len.get(len(gl), []), **strict)
        if os.environ.get("TRACE_DEBUG3"):
            print("tok", tk["box"], len(gl), txt, round(sc, 2), [max(g.items(), key=lambda kv: kv[1]) for g in gl], file=sys.stderr)
        if os.environ.get("TRACE_DEBUG2") and len(gl) == 1:
            top = sorted(gl[0].items(), key=lambda kv: -kv[1])[:2]
            print("one", tk["box"], txt, [(c, round(s, 2)) for c, s in top], file=sys.stderr)
        alt = None
        # a letter hidden by a leader line: the digits alone, read as numbers
        if all(c in "0123456789" for c in texts) is False:
            alt = decode(gl, [t for t in by_len.get(len(gl), []) if t[0].isdigit()], **strict)
        tk["glk"] = glk
        reads.append((tk, txt, sc, alt))
    letters = [txt[0] for _, txt, _, _ in reads if txt and txt[0].isalpha() and txt in texts]
    plain = [txt for _, txt, _, _ in reads if txt and txt[0].isdigit() and txt in texts]
    prefix = None
    if letters:
        top = max(set(letters), key=letters.count)
        if letters.count(top) >= 3 and letters.count(top) > len(plain):
            prefix = top
    plain_keys = [int(x) for x in texts if x.isdigit()]
    top_plain = max(plain_keys) if plain_keys else 0
    prefix_max = max((int(x[1:]) for x in texts if prefix and x.startswith(prefix)), default=0)

    def unlisted_ok(txt, sc, nblobs):
        if not txt[0].isdigit() or int(txt) < 1 or int(txt) > max(top_plain, prefix_max) + 10:
            return False
        if nblobs == 1:
            # inside the list's range of keys a clear single digit is a callout
            return txt != "1" and (sc >= 0.93 or (sc >= 0.85 and int(txt) <= top_plain))
        return sc >= 0.85
    found, left = [], []
    for tk, txt, sc, alt in reads:
        if prefix and (txt is None or txt[0].isdigit()) and alt and alt[0] and (prefix + alt[0]) in texts:
            txt, sc = prefix + alt[0], alt[1]
        if txt and txt in texts:
            found.append({"k": texts[txt], "box": tk["box"], "conf": round(sc * 100, 1)})
        elif txt and unlisted_ok(txt, sc, len(tk["blobs"])):
            # a clearly printed callout whose key the machine-read list is missing:
            # it stays a callout (the page says "not in the machine-read list yet")
            k = prefix + txt if prefix and txt[0].isdigit() and (prefix + txt) not in texts and prefix_max else txt
            if k[0].isalpha() and int(k[1:]) > prefix_max + 10:
                continue
            found.append({"k": int(k) if k.isdigit() else k[0] + " " + k[1:], "box": tk["box"], "conf": round(sc * 100, 1), "unlisted": True})
        else:
            left.append(tk)
    # second pass, for numbers still unread: the closest real examples of each
    # digit, and the list itself. A reading is taken when, of the near-best
    # readings, exactly one is a key of the list not yet found on the drawing.
    have = {str(f["k"]).replace(" ", "") for f in found}
    second = []
    for tk in left:
        glk = tk["glk"]
        cands = by_len.get(len(glk), [])
        sc = sorted(((sum(g.get(c, -1) for g, c in zip(glk, x)) / len(x), x) for x in cands), reverse=True)
        if not sc:
            continue
        best = sc[0][0]
        if best < (0.80 if len(glk) == 1 else 0.68):
            continue
        near = [x for s, x in sc if best - s < 0.06]
        if min(g.get(c, -1) for g, c in zip(glk, sc[0][1])) < 0.5:
            continue
        keyish = [x for x in near if x in texts and x not in have]
        if prefix:
            keyish += [prefix + x for x in near if x[0].isdigit() and (prefix + x) in texts and (prefix + x) not in have]
        keyish = sorted(set(keyish))
        if len(keyish) == 1 and not (keyish[0] == "1" and len(glk) == 1):
            second.append((best, tk, keyish[0], True))
            continue
        # clear on its own: one reading well ahead of the rest (a key printed
        # twice, or one the machine-read list is missing)
        top = sc[0][1]
        gap = best - sc[1][0] if len(sc) > 1 else 1
        if gap >= 0.06 and best >= (0.88 if len(glk) == 1 else 0.80) and top != "1":
            k = prefix + top if prefix and (prefix + top) in texts else top
            if k in texts or unlisted_ok(top, best, len(glk)) or best >= 0.88:
                if k[0].isdigit() and int(k) > max(top_plain, prefix_max) + 10:
                    continue
                second.append((best, tk, k, k in texts and k not in have))
    for best, tk, x, fresh in sorted(second, key=lambda s: -s[0]):
        if fresh and x in have:
            continue
        have.add(x)
        key = texts[x] if x in texts else (int(x) if x.isdigit() else x[0] + " " + x[1:])
        found.append({"k": key, "box": tk["box"], "conf": round(best * 100, 1), "second_pass": True, **({} if x in texts else {"unlisted": True})})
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
    # ink just outside: callouts the reader missed and the ends of outlines
    # (the page edges were cleared of grain first, so this stops at the drawing)
    mx, my = int(w * 0.04), int(h * 0.04)
    for _ in range(3):
        grew = False
        for c, sl in enumerate(obs, 1):
            if sz[c - 1] < 60:
                continue
            y0, y1, x0, x1 = sl[0].start, sl[0].stop, sl[1].start, sl[1].stop
            if x1 < box[0] - 160 or x0 > box[2] + 160 or y1 < box[1] - 160 or y0 > box[3] + 160:
                continue
            if x0 < mx or y0 < my or x1 > w - mx or y1 > h - my:
                continue
            nb = [min(box[0], x0), min(box[1], y0), max(box[2], x1), max(box[3], y1)]
            if nb != box:
                box = nb; grew = True
        if not grew:
            break
    return [max(edge, box[0] - 24), max(edge, box[1] - 24), min(w - edge, box[2] + 24), min(h - edge, box[3] + 24)]


def assign_parts(lab, sz, nums):
    """key -> set of component ids, following each label's leader line."""
    h, w = lab.shape
    reach = {}  # component id -> set of keys that reach it
    lead = {}   # leader-line component id -> set of keys it starts at
    ends = {}   # key -> [(x, y)] where its leader line ends (at the part)
    glyph = set()                       # ink of the numbers and their circles
    digits = set()                      # ink that is only a number's digits
    for n in nums:
        x0, y0, x1, y1 = (int(v) for v in n["box"])
        for c in np.unique(lab[max(0, y0):y1, max(0, x0):x1]).tolist():
            if not c:
                continue
            glyph.add(c)
            s = ob[c - 1]
            if s[0].start >= y0 - 4 and s[0].stop <= y1 + 4 and s[1].start >= x0 - 4 and s[1].stop <= x1 + 4:
                digits.add(c)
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


SMALL = 200          # ink pixels of the smallest part outline a leader can point at


def line_like(sl, n):
    """A thin stroke (a leader line) rather than a part: few pixels for its length."""
    hh = sl[0].stop - sl[0].start; ww = sl[1].stop - sl[1].start
    return n / max(1.0, (hh * hh + ww * ww) ** 0.5) < 4.5


REACH = 320   # px (about an inch at 300 dpi): how far one key's highlight may spread along a shared outline


def ring_radius(lab, n):
    """Radius of the circle drawn round a callout: where ink peaks in a radial profile."""
    h, w = lab.shape
    x0, y0, x1, y1 = n["box"]
    cx, cy = n["cx"], n["cy"]
    lo = int(0.5 * np.hypot(x1 - x0, y1 - y0)) + 1
    hi = int(max(x1 - x0, y1 - y0) * 2.2) + 8
    ya, yb, xa, xb = max(0, int(cy) - hi), min(h, int(cy) + hi + 1), max(0, int(cx) - hi), min(w, int(cx) + hi + 1)
    ys, xs = np.nonzero(lab[ya:yb, xa:xb] > 0)
    if not len(xs):
        return float(lo)
    d = np.hypot(xs + xa - cx, ys + ya - cy).astype(int)
    prof = np.bincount(d, minlength=hi + 1)[lo:hi + 1] / (2 * np.pi * np.arange(lo, hi + 1))
    return float(lo + int(np.argmax(prof)))


def leader_end(ink, lab, sz, ob, n, glyph, thin_of, others=(), digits=frozenset(), max_len=1400):
    """Follow a callout's leader as a straight line: (end x, end y, target component) or None.

    The leader leaves the number as thin ink; its direction is that of the ink
    found just outside the number's box. From there the line is marched
    straight, across gaps in dashed or broken leaders, until it meets ink of a
    solid outline (a component that is not a thin stroke)."""
    h, w = lab.shape
    cx, cy = n["cx"], n["cy"]
    R = n.get("ring_r") or ring_radius(lab, n)
    n["ring_r"] = R
    pad = int(R + 24)
    ya, yb, xa, xb = max(0, int(cy) - pad), min(h, int(cy) + pad), max(0, int(cx) - pad), min(w, int(cx) + pad)
    ys, xs = np.nonzero(lab[ya:yb, xa:xb] > 0)
    if not len(xs):
        return None
    xs = xs + xa; ys = ys + ya
    d = np.hypot(xs - cx, ys - cy)
    ok = (d > R + 3) & (d < R + 24)
    for o in others:                          # ink of a neighbouring ring is not a leader
        if o is n:
            continue
        ok &= np.hypot(xs - o["cx"], ys - o["cy"]) > (o.get("ring_r") or R) + 3
    ok &= ~np.isin(lab[ys, xs], list(digits))
    if os.environ.get("TRACE_DEBUG"):
        print("  dir", n["k"], "leaving ink", int(ok.sum()), file=sys.stderr)
    if ok.sum() < 3:
        return None
    ang = np.arctan2(ys[ok] - cy, xs[ok] - cx)
    hist, edges = np.histogram(ang, bins=36, range=(-np.pi, np.pi))

    def run(a):
        """How far ink follows a straight line leaving the circle at angle a."""
        ddx, ddy = np.cos(a), np.sin(a)
        hits = 0
        for r in range(int(R + 3), int(R + 90), 2):
            px, py = int(round(cx + ddx * r)), int(round(cy + ddy * r))
            if not (0 <= px < w and 0 <= py < h):
                break
            for o in (0, -1, 1, -2, 2):
                qx, qy = int(round(px - ddy * o)), int(round(py + ddx * o))
                if 0 <= qx < w and 0 <= qy < h and lab[qy, qx] and lab[qy, qx] not in digits:
                    hits += 1; break
        return hits
    best = None
    for b in np.argsort(hist)[::-1][:5]:
        if hist[b] < 2:
            break
        sel = (ang >= edges[b] - 0.09) & (ang <= edges[b + 1] + 0.09)
        a0 = float(np.arctan2(np.mean(np.sin(ang[sel])), np.mean(np.cos(ang[sel]))))
        for a1 in (a0 - 0.05, a0, a0 + 0.05):
            s = run(a1)
            if best is None or s > best[0]:
                best = (s, a1)
    a = best[1]
    dx, dy = np.cos(a), np.sin(a)
    if os.environ.get("TRACE_DEBUG"):
        print("  ang", n["k"], round(float(np.degrees(a))), file=sys.stderr)
    # start at the box edge
    r0 = R + 3
    gap = 0
    last = None
    passed = set()
    def near(px, py, rad=22):
        """The solid ink nearest the point where a leader stopped."""
        ya, yb, xa, xb = max(0, py - rad), min(h, py + rad + 1), max(0, px - rad), min(w, px + rad + 1)
        win = lab[ya:yb, xa:xb]
        ys, xs = np.nonzero(win)
        best = None
        for yy, xx in zip(ys, xs):
            c = int(win[yy, xx])
            if c in glyph or c in passed or sz[c - 1] < 25:
                continue
            dd = (xx + xa - px) ** 2 + (yy + ya - py) ** 2
            if best is None or dd < best[0]:
                best = (dd, xx + xa, yy + ya, c)
        return None if best is None else best[1:]
    for r in range(int(r0), max_len, 2):
        px, py = int(round(cx + dx * r)), int(round(cy + dy * r))
        if not (0 <= px < w and 0 <= py < h):
            break
        hit = None
        for o in (0, -1, 1, -2, 2):          # a band a few px wide across the line
            qx, qy = int(round(px - dy * o)), int(round(py + dx * o))
            if 0 <= qx < w and 0 <= qy < h and lab[qy, qx]:
                hit = lab[qy, qx]; break
        if hit is None:
            gap += 2
            if gap > 60:                      # a long blank stretch: the leader has ended
                break
            continue
        gap = 0
        if hit in glyph:
            continue
        last = (px, py, int(hit))
        passed.add(int(hit))
        if not thin_of(hit) and sz[hit - 1] >= 40:
            return px, py, int(hit)
    if last is not None:
        # the leader ran out: its part is the solid ink beside its end, or, where
        # the leader and a small part are drawn as one stroke, that stroke
        lx, ly = last[0], last[1]
        for r in range(2, 60, 2):                # straight on past the leader's tip
            for o in range(0, 26, 2):
                for sgn in ((1,) if o == 0 else (1, -1)):
                    qx = int(round(lx + dx * r - dy * o * sgn)); qy = int(round(ly + dy * r + dx * o * sgn))
                    if 0 <= qx < w and 0 <= qy < h:
                        c = int(lab[qy, qx])
                        if c and c not in glyph and c not in passed and sz[c - 1] >= 10 and o <= r:
                            return qx, qy, c
        return near(lx, ly) or last
    return None


def assign_pixels(lab, sz, ob, nums, area, ink=None):
    """Every key gets the ink of its part: pixel ownership by flooding along the ink.

    Each callout's leader is followed as a straight line to the outline it
    meets (leader_end). Each outline that leaders reach is split among their
    keys by flooding along the ink from the points where they meet it (the
    nearest along the line wins), and no key spreads further than REACH from
    that point. Returns (own, keys, leader_of, ends): own = per-pixel index
    into keys (-1 = nobody)."""
    from skimage.segmentation import watershed
    h, w = lab.shape
    keys, kid = [], {}
    seeds = np.zeros((h, w), np.int32)
    glyph = set()                       # ink of the numbers and their circles
    digits = set()                      # ink that is only a number's digits
    for n in nums:
        x0, y0, x1, y1 = (int(v) for v in n["box"])
        for c in np.unique(lab[max(0, y0):y1, max(0, x0):x1]).tolist():
            if not c:
                continue
            glyph.add(c)
            s = ob[c - 1]
            if s[0].start >= y0 - 4 and s[0].stop <= y1 + 4 and s[1].start >= x0 - 4 and s[1].stop <= x1 + 4:
                digits.add(c)
    cache = {}
    def thin_of(c):
        if c not in cache:
            cache[c] = line_like(ob[c - 1], sz[c - 1])
        return cache[c]
    ends, touched = {}, {}
    # callout circles are drawn one size per page: use the typical radius for all
    rr = [ring_radius(lab, n) for n in nums]
    if rr:
        med = float(np.median(rr))
        for n in nums:
            n["ring_r"] = med
    for n in nums:
        k = str(n["k"])
        if k not in kid:
            kid[k] = len(keys); keys.append(k)
        r = leader_end(None, lab, sz, ob, n, glyph, thin_of, nums, digits)
        if os.environ.get("TRACE_DEBUG"):
            print("dbg", k, int(n["cx"]), int(n["cy"]), "R=%.0f" % n.get("ring_r", 0), r, file=sys.stderr)
        if r is None:
            continue
        ex, ey, c = r
        ends.setdefault(k, []).append((ex, ey))
        yy0, yy1, xx0, xx1 = max(0, ey - 5), min(h, ey + 6), max(0, ex - 5), min(w, ex + 6)
        wv = lab[yy0:yy1, xx0:xx1]
        seeds[yy0:yy1, xx0:xx1][wv == c] = kid[k] + 1
        touched.setdefault(c, set()).add(k)
    own = np.full((h, w), -1, np.int32)
    for c, ks in touched.items():
        sl = ob[c - 1]
        cm = lab[sl] == c
        sd = np.where(cm, seeds[sl], 0)
        if not sd.any():
            continue
        part = watershed(np.zeros(cm.shape, np.uint8), markers=sd, mask=cm, connectivity=2)
        for idx in np.unique(sd[sd > 0]).tolist():
            dist = ndimage.distance_transform_edt(sd != idx)
            part[(part == idx) & (dist > REACH)] = 0
        o = own[sl]
        o[part > 0] = part[part > 0] - 1
    return own, keys, {}, ends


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


def clear_edges(ink, band=0.12, scale=1.0):
    """The page without the dark grain along its edges (the scanner's shadow of
    the page border). Ink near the edges that is joined, through small gaps, to
    an edge of the image is that shadow: it goes when nearly all of it lies in
    the edge band; where it reaches the drawing, only its small specks in the
    band go. Lines of the drawing itself are left alone."""
    import cv2
    k9, k41, k61 = (max(3, int(round(k * scale)) | 1) for k in (9, 41, 61))
    h, w = ink.shape
    bh, bw = int(h * band), int(w * band)
    inband = np.zeros_like(ink); inband[:bh, :] = True; inband[-bh:, :] = True; inband[:, :bw] = True; inband[:, -bw:] = True
    grown = cv2.dilate(ink.astype(np.uint8), np.ones((k9, k9), np.uint8)) > 0
    lab, n = ndimage.label(grown, structure=np.ones((3, 3)))
    if n == 0:
        return ink
    edge = set(np.unique(np.concatenate([lab[0, :], lab[-1, :], lab[:, 0], lab[:, -1]])).tolist()) - {0}
    if not edge:
        return ink
    out = ink.copy()
    tot = ndimage.sum(ink, lab, range(1, n + 1))
    inb = ndimage.sum(ink & inband, lab, range(1, n + 1))
    specks, m = ndimage.label(ink, structure=np.ones((3, 3)))
    ssz = ndimage.sum(ink, specks, range(1, m + 1))
    small = np.zeros(m + 1, bool); small[1:] = ssz < 90 * scale * scale   # grain specks; a printed digit is bigger
    # grain: specks crowded together (a printed number or a line end stands alone)
    sm = small[specks].astype(np.float32)
    grainy = cv2.blur(sm, (k61, k61)) > 0.10
    # the solid shadow of a page edge: ink covering most of the paper around it
    shadow = cv2.blur(ink.astype(np.float32), (k41, k41)) > 0.45
    near_grain = cv2.dilate(grainy.astype(np.uint8), np.ones((k61, k61), np.uint8)) > 0
    for c in edge:
        reg = lab == c
        if inb[c - 1] >= 0.9 * tot[c - 1]:
            # the shadow itself; a digit or line end beside it, out of the band, stays
            out[reg & (inband | small[specks])] = False
        else:
            # grain (and the solid shadow it surrounds) wherever it lies: a
            # fold or the edge of a page lying on another shows mid-page too
            out[reg & small[specks] & grainy] = False
            out[reg & shadow & near_grain] = False
    return out


def unread_marks(ink, nums, tm):
    """Number-like marks the reader did not take, for a person to look at:
    one to three digit-sized blobs, not on a number already read."""
    ink = erase_lines(ndimage.median_filter(ink, size=3))
    out = []
    for tk in digit_tokens(ink):
        if not 1 <= len(tk["blobs"]) <= 3:
            continue
        x0, y0, x1, y1 = tk["box"]
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        if any(abs(n["cx"] - cx) < 25 and abs(n["cy"] - cy) < 25 for n in nums):
            continue
        best = [max(scores(glyph(ink, b), tm).items(), key=lambda kv: kv[1]) for b in tk["blobs"]]
        if min(s for _, s in best) < 0.55 or sum(s for _, s in best) / len(best) < 0.65:
            continue
        out.append([int(x0), int(y0), int(x1), int(y1), "".join(c for c, _ in best)])
    return out


def trace(image, pdf_page, keys, tm, turn=None, tune=None):
    """tune: a page's hand corrections (drawing-tuning.yml), in turned-page pixels."""
    tune = tune or {}
    if turn is None and tune.get("turn") is not None:
        turn = tune["turn"]
    im = Image.open(image)
    raw = np.array(im.convert("L")) < 128
    rot, score, nums = best_turn(raw, keys, [turn] if turn is not None else [90, 0, 270], tm)
    ink = clear_edges(turned(raw, rot))
    # hand-marked areas with no drawing in them (copier shadows, stains): not ink
    for x0, y0, x1, y1 in tune.get("erase", []):
        ink[max(0, y0):y1, max(0, x0):x1] = False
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
    area = (X1 - X0) * (Y1 - Y0)
    own, kl, leader_of, ends = assign_pixels(lab, sz, ob, nums, area, sub)
    kix = {k: i for i, k in enumerate(kl)}
    def kidx(k):
        k = str(k)
        if k not in kix:
            kix[k] = len(kl); kl.append(k)
        return kix[k]
    # hand corrections to the shapes: drop a key's shape, or give a key the whole outline under a point
    for k in tune.get("no_shape", []):
        if str(k) in kix:
            own[own == kix[str(k)]] = -1
    for k, pts in (tune.get("shapes") or {}).items():
        for x, y in pts:
            win = lab[max(0, y - 15):y + 16, max(0, x - 15):x + 16]
            ids, cnt = np.unique(win[win > 0], return_counts=True)
            if not len(ids):
                raise ValueError(f"PDF {pdf_page}: no ink near ({x}, {y}) for key {k}")
            own[lab == int(ids[np.argmax(cnt)])] = kidx(k)
    tr = lambda x, y: ((x - X0) * SCALE, (y - Y0) * SCALE)
    parts, boxes, lines, leaders = {}, {}, [], {}
    keep = np.zeros(lab.shape, bool)
    # a book with small type: the digits of a known callout are kept however few pixels they have
    small_type = tune.get("digit_ink")
    def digit(i, sl):
        y, x = (sl[0].start + sl[0].stop) / 2, (sl[1].start + sl[1].stop) / 2
        return small_type and sz[i] >= small_type and any(abs(n["cx"] - x) < 18 and abs(n["cy"] - y) < 9 for n in nums)
    for i, sl in enumerate(ob):
        if sl is None or (sz[i] < 40 and not digit(i, sl)):      # scanner grain
            continue
        cm = lab[sl] == i + 1
        lk = leader_of.get(i + 1)
        if lk is not None and not (own[sl][cm] >= 0).any():
            leaders[str(lk)] = leaders.get(str(lk), "") + path_for(cm, (sl[0].start, sl[1].start), tr, 0.42)
            continue
        rest = cm & (own[sl] < 0)
        if rest.any():
            lines.append(path_for(rest, (sl[0].start, sl[1].start), tr, 0.42))
        keep[sl] |= cm & (own[sl] >= 0)
    for i, k in enumerate(kl):
        mk = keep & (own == i)
        if mk.sum() < 40:
            continue
        ys, xs = np.nonzero(mk)
        y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        parts[k] = path_for(mk[y0:y1, x0:x1], (y0, x0), tr, 0.5)
        u0, v0 = tr(x0, y0); u1, v1 = tr(x1, y1)
        boxes[k] = [u0, v0, u1, v1]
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
        # for review only (trace_all.py writes it to its own file): marks not
        # read, and readings from the riskier rules, in turned-page pixels
        "review": {"turn": rot, "unread": unread_marks(ink, nums, tm),
                   "risky": [[str(n["k"]), [int(v) for v in n["box"]]] for n in nums if n.get("second_pass") or n.get("unlisted")]},
        "stats": {"keys_in_list": len(keys), "keys_found": len(found), "shapes": len(parts), "hand_tuned": bool(tune),
                  "missing": sorted(map(str, set(keys) - set(found))),
                  "method": "automatic: digit shapes learned from the book, callouts filtered by list keys; each key\u2019s part found by flooding along the ink from its leader"},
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
