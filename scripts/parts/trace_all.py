#!/usr/bin/env python3
"""Trace every drawing page of the 1963 parts book (see trace_drawing.py).

  python3 -I scripts/parts/trace_all.py --pdf BOOK.pdf --out DIR [--only 341,493]

Reads the page map and each illustration's parts list from the repository,
extracts each drawing page's embedded scan with pdfimages, and writes
DIR/pdf-NNN.json per page plus DIR/report.json. DIR must be outside the
repository: the output is generated and can be rebuilt at any time.
"""
import argparse, json, os, re, subprocess, sys, tempfile, time
import numpy as np
from PIL import Image
import yaml
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import trace_drawing as T

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ED = "vw-tpl-1963-08"


def keys_of(slug, number):
    f = os.path.join(REPO, "src/_data/parts", ED, "ill32.yml") if number == "32" else os.path.join(REPO, "data/parts", ED, "catalog", slug + ".yml")
    if not os.path.exists(f):
        return []
    rows = yaml.safe_load(open(f))["rows"]
    out = set()
    for r in rows:
        k = r.get("key")
        if isinstance(k, int) and k > 0:
            out.add(k)
        elif isinstance(k, str) and re.fullmatch(r"[ABC] \d{1,3}", k):
            out.add(k)
    return sorted(out, key=str)


def page_image(pdf, n, td):
    subprocess.run(["pdfimages", "-png", "-f", str(n), "-l", str(n), pdf, os.path.join(td, "p")], check=True)
    files = [os.path.join(td, f) for f in os.listdir(td) if f.startswith("p-")]
    best = max(files, key=lambda f: Image.open(f).size[0] * Image.open(f).size[1])
    return best, files


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pdf", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--only", help="comma-separated PDF pages")
    ap.add_argument("--reuse-turns", action="store_true", help="take each page's turn from the last report.json (faster)")
    a = ap.parse_args()
    out = os.path.abspath(a.out)
    if out.startswith(REPO + os.sep):
        sys.exit("write the tracings outside the repository")
    os.makedirs(out, exist_ok=True)
    pm = yaml.safe_load(open(os.path.join(REPO, "src/_data/parts", ED, "page-map.yml")))
    jobs = [(i["slug"], i["number"], n) for i in pm["illustrations"] for n in i["drawing_pdf_pages"]]
    learn_from = jobs
    if a.only:
        want = {int(x) for x in a.only.split(",")}
        jobs = [j for j in jobs if j[2] in want]

    gl = os.path.join(out, "glyphs.npz")
    if not os.path.exists(gl):
        inks = []
        for _, _, n in learn_from:
            with tempfile.TemporaryDirectory() as td:
                img, _ = page_image(a.pdf, n, td)
                raw = np.array(Image.open(img).convert("L")) < 128
                inks.append(T.turned(raw, 90 if raw.shape[0] > raw.shape[1] else 0))
        tm, counts = T.learn_glyphs(inks)
        print("digit samples:", counts)
        if any(str(d) not in tm for d in range(10)):
            sys.exit("could not learn all ten digits; add pages")
        np.savez(gl, **tm)
    tm = dict(np.load(gl))

    tf = os.path.join(REPO, "data/parts", ED, "drawing-tuning.yml")
    tuning = {int(k): v for k, v in ((yaml.safe_load(open(tf)) or {}).get("pages") or {}).items()} if os.path.exists(tf) else {}
    # callouts checked by eye: their added and dropped rings join the page's tuning
    rf = os.path.join(REPO, "data/parts", ED, "callout-review.yml")
    if os.path.exists(rf):
        for k, v in ((yaml.safe_load(open(rf)) or {}).get("pages") or {}).items():
            t = tuning.setdefault(int(k), {})
            for f in ("add_labels", "drop_labels"):
                if v.get(f):
                    t[f] = list(t.get(f, [])) + list(v[f])
    turns = {}
    if a.reuse_turns and os.path.exists(os.path.join(out, "report.json")):
        for r in json.load(open(os.path.join(out, "report.json"))):
            turns[r["pdf"]] = r.get("turn", "skip")
    report = []
    for slug, number, n in jobs:
        t0 = time.time()
        keys = set(keys_of(slug, number))
        # keys printed in the list that the machine reading of the list missed (drawing-tuning.yml)
        keys |= set((tuning.get(n) or {}).get("list_keys", []))
        if turns.get(n) == "skip":
            keys = set()
        with tempfile.TemporaryDirectory() as td:
            img, _ = page_image(a.pdf, n, td)
            res = T.trace(img, n, keys, tm, turns.get(n) if n not in tuning else None, tuning.get(n)) if keys else None
        if res is None or res["stats"]["keys_found"] < 3:
            if os.path.exists(os.path.join(out, "pdf-%03d.json" % n)):
                os.remove(os.path.join(out, "pdf-%03d.json" % n))
            report.append({"slug": slug, "number": number, "pdf": n, "skipped": "fewer than 3 keys found (not a drawing, or unreadable)",
                           "keys_found": res and res["stats"]["keys_found"]})
            print(f"PDF {n} ({number}): skipped")
            continue
        res["slug"] = slug
        review = res.pop("review", None)
        if review is not None:
            os.makedirs(os.path.join(out, "review"), exist_ok=True)
            json.dump(review, open(os.path.join(out, "review", "pdf-%03d.json" % n), "w"))
        json.dump(res, open(os.path.join(out, "pdf-%03d.json" % n), "w"), separators=(",", ":"))
        s = res["stats"]
        report.append({"slug": slug, "number": number, "pdf": n, "turn": res["frame"]["rotate"], "keys_found": s["keys_found"],
                       "keys_in_list": s["keys_in_list"], "shapes": s["shapes"], "seconds": round(time.time() - t0, 1)})
        print(f"PDF {n} ({number}): turn {res['frame']['rotate']}, {s['keys_found']}/{s['keys_in_list']} keys, {s['shapes']} shapes, {time.time() - t0:.0f}s")
    rp = os.path.join(out, "report.json")
    if a.only and os.path.exists(rp):   # keep the other pages' entries
        done = {r["pdf"] for r in report}
        report = sorted([r for r in json.load(open(rp)) if r["pdf"] not in done] + report, key=lambda r: r["pdf"])
    json.dump(report, open(rp, "w"), indent=1)


if __name__ == "__main__":
    main()
