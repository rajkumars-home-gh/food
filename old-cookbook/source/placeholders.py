#!/usr/bin/env python3
"""Create 500x500 placeholder photos for every recipe that lacks one."""
import sys, os, json, textwrap
from PIL import Image, ImageDraw, ImageFont
out = sys.argv[1]
photos = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "photos.json")))
try:
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 30)
    small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 22)
except OSError:
    font = small = ImageFont.load_default()
for slug, name, chapter in photos:
    for suffix, label in (("", "finished dish"), ("-ingredients", "ingredients")):
        path = os.path.join(out, "img", slug + suffix + ".jpg")
        if os.path.exists(path):
            continue
        im = Image.new("RGB", (500, 500), (236, 232, 224))
        d = ImageDraw.Draw(im)
        d.rectangle([12, 12, 487, 487], outline=(190, 180, 165), width=3)
        lines = textwrap.wrap(name, 22)
        y = 170 - 18 * len(lines)
        for ln in lines:
            w = d.textlength(ln, font=font)
            d.text(((500 - w) / 2, y), ln, fill=(90, 80, 70), font=font); y += 40
        for ln in ("PHOTO NEEDED", label, slug + suffix + ".jpg"):
            w = d.textlength(ln, font=small)
            d.text(((500 - w) / 2, y + 30), ln, fill=(140, 120, 100), font=small); y += 32
        im.save(path, quality=70)
