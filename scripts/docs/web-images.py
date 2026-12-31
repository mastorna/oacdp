#!/usr/bin/env python3
"""Make the reader's web page images from a document's original scans.

usage: web-images.py NAME SOURCE OUT_DIR [--pairs]

NAME is a document in src/_data/docs/ (ba4). SOURCE is either a folder of the
original scans under the archive's own names (001.png; section-scans.py makes
one from the section PDFs of the big parts books), or the whole-document
PDF, whose images must be in the same order as the pages in the data file.
--pairs: the PDF holds each two-page scan as two images, left then right.

Writes OUT_DIR/NAME/<slug>.webp for every page and OUT_DIR/NAME/sizes.json
({slug: [width, height]}), which the site build reads for the image sizes.
Nothing is cropped, cleaned or resized. Black-and-white and few-colour scans
are stored without loss when that is small; the rest as WebP at quality 80.
Stops if the number of scans differs from the data file.
"""
import argparse, io, json, os, subprocess, sys, tempfile
import yaml
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def pdf_images(pdf, tmp):
    subprocess.run(["pdfimages", "-png", pdf, os.path.join(tmp, "p")], check=True)
    return sorted(os.path.join(tmp, f) for f in os.listdir(tmp))


def join(left, right):
    a, b = Image.open(left).convert("L"), Image.open(right).convert("L")
    out = Image.new("L", (a.width + b.width, max(a.height, b.height)), 255)
    out.paste(a, (0, 0)); out.paste(b, (a.width, 0))
    return out


def encode(im):
    grey = im.mode in ("1", "L")
    im = im.convert("RGB")
    lossy = io.BytesIO(); im.save(lossy, "WEBP", quality=80, method=4)
    best, kind = lossy.getvalue(), "lossy"
    colours = im.convert("L").getcolors(256) if grey else im.getcolors(256)
    if colours:
        exact = io.BytesIO(); im.save(exact, "WEBP", lossless=True, quality=50, method=4)
        if exact.tell() <= 1.25 * lossy.tell():
            best, kind = exact.getvalue(), "lossless"
    return best, kind


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("name"); ap.add_argument("source"); ap.add_argument("out")
    ap.add_argument("--pairs", action="store_true")
    a = ap.parse_args()
    with open(os.path.join(ROOT, "src/_data/docs", a.name + ".yml"), encoding="utf-8") as fh:
        doc = yaml.safe_load(fh)
    pages = [p for p in doc["pages"] if p.get("file") and not p.get("repeat")]
    out = os.path.join(a.out, a.name)
    os.makedirs(out, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        if os.path.isdir(a.source):
            files = [os.path.join(a.source, os.path.basename(p["file"])) for p in pages]
            missing = [f for f in files if not os.path.exists(f)]
            if missing:
                sys.exit("missing scans: " + ", ".join(missing))
            groups = [[f] for f in files]
        else:
            files = pdf_images(a.source, tmp)
            if len(files) != len(pages) * (2 if a.pairs else 1):
                sys.exit(f"{len(files)} images in the PDF, {len(pages)} pages in the data file")
            step = 2 if a.pairs else 1
            groups = [files[i:i + step] for i in range(0, len(files), step)]
        sizes, total, kinds, biggest = {}, 0, {}, (0, "")
        for p, group in zip(pages, groups):  # one page in memory at a time
            im = join(*group) if len(group) == 2 else Image.open(group[0])
            data, kind = encode(im)
            with open(os.path.join(out, p["slug"] + ".webp"), "wb") as fh:
                fh.write(data)
            sizes[p["slug"]] = list(im.size)
            total += len(data); kinds[kind] = kinds.get(kind, 0) + 1
            biggest = max(biggest, (len(data), p["slug"]))
    with open(os.path.join(out, "sizes.json"), "w") as fh:
        json.dump(sizes, fh, separators=(",", ":"))
    print(f"{a.name}: {len(pages)} pages, {total / 1e6:.2f} MB, average {total / len(pages) / 1000:.0f} KB, "
          f"largest {biggest[0] / 1000:.0f} KB ({biggest[1]}), {kinds}")


if __name__ == "__main__":
    main()
