#!/usr/bin/env python3
"""Take a big document's scans out of its section PDFs, under the archive's names.

usage: section-scans.py NAME PDF_DIR OUT_DIR

NAME is 5867part, 5054part or type1part. PDF_DIR holds the section PDFs from
http://oacdp.org/pdfs/ (13, 12 and 9 files), OUT_DIR gets one PNG per scan
(OUT_DIR/021.png), ready for web-images.py. This saves asking the archive for
each scan: robots.txt asks for 30 seconds between requests.

Each PDF holds its group's scans in order, one image a page; the script stops
if a count differs from the data file. Scans it can't take from the PDFs are
listed at the end, to be downloaded one by one from oacdp.org/NAME/:
  5867part  a two-page scan that ends one group and starts the next is cut in
            half in the PDFs;
  5054part  the colour pages (.jpg), which the PDFs reduce to 256 colours.
"""
import os, shutil, subprocess, sys, tempfile
import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def plan(name, rows):
    """[(PDF file name, its pages in order)]"""
    groups = {}
    for p in rows:
        groups.setdefault(p["group"], []).append(p)
    if name == "5867part":
        c = groups["c"]  # the colour charts, then supplements 34-37
        first = next(i for i, p in enumerate(c) if p["description"].startswith("Supplement"))
        return [("5867colors", c[:first]), ("5867supplement", c[first:])] + \
               [("5867s" + g, groups[g]) for g in "1234567890"] + [("5867special", groups["s"])]
    if name == "5054part":
        return [("5054contents", groups["t"])] + [("5054s" + g, groups[g]) for g in "1234567890"] + \
               [("5054addendum", groups["a"])]
    if name == "type1part":  # in the order of the scan numbers, each once
        by_slug = {p["slug"]: p for p in rows}
        return [("type1part-0" + g, [by_slug[s] for s in sorted(by_slug) if s[0] == g]) for g in "123456789"]
    sys.exit(f"{name}: no section PDFs known")


def main():
    name, pdfs, out = sys.argv[1:4]
    with open(os.path.join(ROOT, "src/_data/docs", name + ".yml"), encoding="utf-8") as fh:
        rows = [p for p in yaml.safe_load(fh)["pages"] if p.get("file")]
    # type1part lists some scans twice, but its PDFs hold every scan whole
    cut = {p["slug"] for p in rows if p.get("repeat")} if name == "5867part" else set()
    single = cut | {p["slug"] for p in rows if p["file"].endswith(".jpg")}
    os.makedirs(out, exist_ok=True)
    for pdf, pages in plan(name, rows):
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run(["pdfimages", "-png", os.path.join(pdfs, pdf + ".pdf"), os.path.join(tmp, "p")], check=True)
            images = sorted(os.listdir(tmp))
            if len(images) != len(pages):
                sys.exit(f"{pdf}.pdf: {len(images)} images, {len(pages)} pages in the data file")
            for image, p in zip(images, pages):
                if p["slug"] not in single:
                    shutil.move(os.path.join(tmp, image), os.path.join(out, p["slug"] + ".png"))
        print(f"{pdf}.pdf: {len(pages)} scans")
    files = sorted({p["file"] for p in rows if p["slug"] in single})
    if files:
        print("download one by one:", " ".join(files))


if __name__ == "__main__":
    main()
