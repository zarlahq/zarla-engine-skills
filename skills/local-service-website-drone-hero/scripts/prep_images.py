#!/usr/bin/env python3
"""Resize and compress photos to the sizes the house style uses, and make a contact sheet.

Usage:
  python3 prep_images.py SRC_DIR OUT_DIR                 # roles guessed from file names
  python3 prep_images.py SRC_DIR OUT_DIR --sheet sheet.jpg

Role is taken from the start of each file name (rename the sources first):
  hero-*      16:9   1600x900    page heroes and the video poster
  band-*      21:9   1920x823    full-width bands (panorama, detail, closing)
  wide-*      16:9   1600x900    full-width feature photo on inner pages
  portrait-*  4:5    800x1000    review-slider portraits (the one place a tall photo is right)
  anything else  4:3  1000x750   cards, splits, galleries, projects, thumbnails

Each photo is centre-cropped to the role's shape (--focus top|center|bottom moves the crop),
saved as a progressive JPEG at quality 78, and listed with its size. Photos over 350 KB are
flagged. Look at the contact sheet before using any photo: every one must show what its page
says it shows, with no other business's name, no warped text and no odd hands or faces.
"""
import argparse, os, sys
from PIL import Image, ImageDraw, ImageOps

ROLES = {"hero": (1600, 900), "band": (1920, 823), "wide": (1600, 900), "portrait": (800, 1000)}
DEFAULT = (1000, 750)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src"); ap.add_argument("out")
    ap.add_argument("--focus", choices=["top", "center", "bottom"], default="center")
    ap.add_argument("--quality", type=int, default=78)
    ap.add_argument("--sheet")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    cy = {"top": 0.25, "center": 0.5, "bottom": 0.75}[a.focus]
    done = []
    for f in sorted(os.listdir(a.src)):
        if not f.lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
            continue
        im = ImageOps.exif_transpose(Image.open(os.path.join(a.src, f))).convert("RGB")
        w, h = ROLES.get(f.split("-")[0].lower(), DEFAULT)
        small = im.width < w * 0.8
        im = ImageOps.fit(im, (w, h), Image.LANCZOS, centering=(0.5, cy))
        name = os.path.splitext(f)[0].lower().replace(" ", "-").replace("_", "-") + ".jpg"
        path = os.path.join(a.out, name)
        im.save(path, "JPEG", quality=a.quality, progressive=True, optimize=True)
        kb = os.path.getsize(path) / 1024
        note = (" SOURCE TOO SMALL, will look soft" if small else "") + (" over 350 KB" if kb > 350 else "")
        print(f"{name}  {w}x{h}  {kb:.0f} KB{note}")
        done.append((name, im))
    if not done:
        sys.exit("No images found in " + a.src)
    if a.sheet:
        cols = 4; tw, th = 360, 270; rows = (len(done) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * tw, rows * (th + 22)), "white"); d = ImageDraw.Draw(sheet)
        for i, (name, im) in enumerate(done):
            x, y = (i % cols) * tw, (i // cols) * (th + 22)
            t = ImageOps.contain(im, (tw - 8, th - 8)); sheet.paste(t, (x + 4, y + 4)); d.text((x + 6, y + th), name[:48], fill="black")
        sheet.save(a.sheet, quality=80); print("contact sheet:", a.sheet)


if __name__ == "__main__":
    main()
