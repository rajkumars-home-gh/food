#!/usr/bin/env python3
"""Crop/resize/compress a photo into an img/oc-*.jpg slot and record its
credit in img/oc-photo-credits.csv.

Self-contained (stdlib + Pillow only) so it works from a fresh session with
no other project state. See Replace_Image_Howto.md for the full workflow.

Usage:
  python3 tools/process_photo.py <source_image> <slot> \\
      --status done|web \\
      --source-url "<url or empty string>" \\
      --author "<name>" \\
      --licence "<e.g. CC BY-SA 4.0>" \\
      --licence-url "<url or empty string>" \\
      [--notes "<free text>"] \\
      [--box L,T,R,B]

  <slot> is the filename stem under img/, e.g. oc-paruppu-podi
         (no .jpg, no "img/" prefix).

  --box lets you override the automatic center-crop with an explicit crop
  box in SOURCE image pixel coordinates (left, top, right, bottom) -- use
  this when the subject is off-center and a center-crop would cut it off.

For the user's own/personal photos (no external source), pass:
  --status done --source-url "" --author "Family photo" \\
  --licence "Personal photo (owner-supplied, not externally licensed)" \\
  --licence-url ""
"""
import argparse
import csv
import os
import sys

BOOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_PATH = os.path.join(BOOK, "img", "oc-photo-credits.csv")
HDR = ["file", "status", "source_url", "author", "licence", "licence_url", "notes"]


def make_square(src, out, size=500, quality=85, box=None):
    """Center-crop (or crop `box`=(l,t,r,b) in source px) to a square,
    resize to size x size, and save as a JPEG under 80KB."""
    from PIL import Image, ImageOps

    im = Image.open(src)
    im = ImageOps.exif_transpose(im)  # also drops EXIF (incl. any GPS) on save
    if im.mode != "RGB":
        im = im.convert("RGB")
    if box:
        im = im.crop(tuple(box))
    w, h = im.size
    s = min(w, h)
    im = im.crop(((w - s) // 2, (h - s) // 2, (w - s) // 2 + s, (h - s) // 2 + s))
    im = im.resize((size, size), Image.LANCZOS)
    q = quality
    while True:
        im.save(out, "JPEG", quality=q, optimize=True, progressive=False)
        if os.path.getsize(out) <= 80_000 or q <= 40:
            break
        q -= 8
    return out


def load_csv():
    rows = {}
    if os.path.exists(CSV_PATH):
        with open(CSV_PATH, newline="", encoding="utf8") as f:
            for r in csv.DictReader(f):
                rows[r["file"]] = r
    return rows


def save_csv(rows):
    with open(CSV_PATH, "w", newline="", encoding="utf8") as f:
        w = csv.DictWriter(f, HDR)
        w.writeheader()
        for k in sorted(rows):
            w.writerow({h: rows[k].get(h, "") for h in HDR})


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("source_image")
    ap.add_argument("slot")
    ap.add_argument("--status", required=True, choices=["done", "web"])
    ap.add_argument("--source-url", required=True)
    ap.add_argument("--author", required=True)
    ap.add_argument("--licence", required=True)
    ap.add_argument("--licence-url", required=True)
    ap.add_argument("--notes", default="")
    ap.add_argument("--box", default=None, help="L,T,R,B in source pixel coords")
    args = ap.parse_args()

    if not os.path.exists(args.source_image):
        print(f"error: source image not found: {args.source_image}", file=sys.stderr)
        sys.exit(1)

    box = None
    if args.box:
        box = tuple(int(x) for x in args.box.split(","))
        if len(box) != 4:
            print("error: --box must be L,T,R,B (4 integers)", file=sys.stderr)
            sys.exit(1)

    fn = args.slot if args.slot.endswith(".jpg") else args.slot + ".jpg"
    out_path = os.path.join(BOOK, "img", fn)
    make_square(args.source_image, out_path, box=box)

    rows = load_csv()
    rows[fn] = dict(
        file=fn, status=args.status, source_url=args.source_url,
        author=args.author, licence=args.licence,
        licence_url=args.licence_url, notes=args.notes,
    )
    save_csv(rows)

    sz = os.path.getsize(out_path)
    from PIL import Image
    w, h = Image.open(out_path).size
    print(f"wrote img/{fn}: {w}x{h}, {sz // 1024}KB, status={args.status}")
    if sz > 80_000:
        print("WARNING: still over 80KB even at minimum quality", file=sys.stderr)


if __name__ == "__main__":
    main()
