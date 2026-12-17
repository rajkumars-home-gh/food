#!/usr/bin/env python3
"""Turn a photo (any size, any format) into a properly-named img/mc-*.jpg
slot: center-cropped (or a given crop box) to a square, resized to 500x500,
converted to JPEG, and compressed under 80KB.

Self-contained (stdlib + Pillow only). See Howto_Add_Recipe.md for the full
naming convention and workflow this fits into.

Usage (explicit slot name):
  python3 tools/process_photo.py <source_image> <slot> [--box L,T,R,B]

Usage (compute the slot name from the recipe name for you):
  python3 tools/process_photo.py <source_image> --name "Recipe Name" --kind dish [--box L,T,R,B]
  python3 tools/process_photo.py <source_image> --name "Recipe Name" --kind ingredients [--box L,T,R,B]

  <slot> is the filename stem under img/, e.g. mc-paruppu-podi (no .jpg).
  --name/--kind derive the slot using the project's naming rule (see
  `slug()` below): lowercase, a trailing " (qualifier)" dropped, everything
  else non-alphanumeric collapsed to hyphens, prefixed "mc-", and
  "-ingredients" appended for --kind ingredients.

  --box L,T,R,B overrides the automatic center-crop with an explicit crop
  box in SOURCE image pixel coordinates -- use this when the subject is
  off-center and a center-crop would cut it off (open the image first and
  note the box, e.g. by cropping a test strip and viewing it).
"""
import argparse
import os
import re
import sys

BOOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG_DIR = os.path.join(BOOK, "img")


def trim_trailing_qualifier(name):
    if name.endswith(")") and " (" in name:
        return name.split(" (")[0]
    return name


def slug(name):
    s = trim_trailing_qualifier(name).lower()
    s = re.sub(r"[^a-z0-9]+", "-", s)
    return s.strip("-")


def make_square(src, out, size=500, quality=85, box=None):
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


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("source_image")
    ap.add_argument("slot", nargs="?", default=None)
    ap.add_argument("--name", default=None, help="recipe name, used with --kind to derive the slot")
    ap.add_argument("--kind", choices=["dish", "ingredients"], default=None)
    ap.add_argument("--box", default=None, help="L,T,R,B in source pixel coords")
    args = ap.parse_args()

    if args.slot:
        slot = args.slot
    elif args.name and args.kind:
        slot = f"mc-{slug(args.name)}" + ("-ingredients" if args.kind == "ingredients" else "")
    else:
        print("error: pass either <slot>, or --name '<Recipe Name>' --kind dish|ingredients", file=sys.stderr)
        sys.exit(1)

    if not os.path.exists(args.source_image):
        print(f"error: source image not found: {args.source_image}", file=sys.stderr)
        sys.exit(1)

    box = None
    if args.box:
        box = tuple(int(x) for x in args.box.split(","))
        if len(box) != 4:
            print("error: --box must be L,T,R,B (4 integers)", file=sys.stderr)
            sys.exit(1)

    fn = slot if slot.endswith(".jpg") else slot + ".jpg"
    out_path = os.path.join(IMG_DIR, fn)
    make_square(args.source_image, out_path, box=box)

    from PIL import Image
    w, h = Image.open(out_path).size
    sz = os.path.getsize(out_path)
    print(f"wrote img/{fn}: {w}x{h}, {sz // 1024}KB")
    if sz > 80_000:
        print("WARNING: still over 80KB even at minimum quality", file=sys.stderr)


if __name__ == "__main__":
    main()
