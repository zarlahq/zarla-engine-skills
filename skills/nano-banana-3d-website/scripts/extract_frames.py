#!/usr/bin/env python3
"""Cut a product teardown clip (black background) into transparent WebP frames.

    python3 extract_frames.py teardown.mp4 site/assets/frames

Writes f_001.webp ... and frames.json into the output folder, plus two images to
look at in ../_check/: sheet.jpg (frame numbers) and matte.jpg (on magenta).
"""
import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from collections import deque
from pathlib import Path

try:
    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter
except ImportError:
    sys.exit("Needs Pillow and numpy:  python3 -m pip install Pillow numpy")


def regions(mask):
    """Connected areas of a boolean mask, as (cells, touches_edge)."""
    h, w = mask.shape
    seen = ~mask
    for sy, sx in zip(*np.nonzero(mask)):
        if seen[sy, sx]:
            continue
        queue, cells, edge = deque([(sy, sx)]), [], False
        seen[sy, sx] = True
        while queue:
            y, x = queue.popleft()
            cells.append((y, x))
            edge = edge or y in (0, h - 1) or x in (0, w - 1)
            for ny, nx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                if 0 <= ny < h and 0 <= nx < w and not seen[ny, nx]:
                    seen[ny, nx] = True
                    queue.append((ny, nx))
        yield cells, edge


def matte(rgb, threshold, detail, solid_max):
    """Alpha for a product on black.

    A clip's "black" often has a soft glow behind the product that is as bright as its
    darkest parts, so brightness alone cannot separate them. The glow is smooth and the
    product has edges and texture, so detail finds the dark parts and brightness the rest.
    """
    value = np.asarray(rgb).max(axis=2).astype(np.float32)
    soft = np.clip((value - threshold * 0.75) / threshold, 0, 1) * 255
    width, height = rgb.size
    small_size = (480, max(1, round(480 * height / width)))
    area = small_size[0] * small_size[1]
    small = Image.fromarray(value.astype(np.uint8)).resize(small_size, Image.BOX)
    local_range = np.asarray(small.filter(ImageFilter.MaxFilter(3)), dtype=np.int16) - np.asarray(
        small.filter(ImageFilter.MinFilter(3)), dtype=np.int16)
    found = (local_range >= detail) | (np.asarray(small) > threshold)
    core = Image.fromarray((found * 255).astype(np.uint8))
    core = np.asarray(core.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(5))) > 0
    solid = core.copy()
    for cells, _ in regions(core):  # drop compression specks
        if len(cells) < area * 0.0003:
            solid[tuple(zip(*cells))] = False
    for cells, edge in regions(~solid):  # fill enclosed gaps, keep large openings clear
        if not edge and len(cells) <= area * solid_max:
            solid[tuple(zip(*cells))] = True
    mask = Image.fromarray((solid * 255).astype(np.uint8))
    keep = mask.filter(ImageFilter.MaxFilter(5)).resize((width, height), Image.BILINEAR)
    mask = mask.filter(ImageFilter.MinFilter(3)).resize((width, height), Image.BILINEAR)
    mask = mask.filter(ImageFilter.GaussianBlur(1.0))
    soft = np.minimum(soft, np.asarray(keep, dtype=np.float32))  # no stray haze far from the product
    alpha = np.maximum(soft, np.asarray(mask, dtype=np.float32))
    return Image.fromarray(alpha.astype(np.uint8))


def contact_sheet(files, path, background):
    picks = list(range(0, len(files), max(1, len(files) // 30)))
    cols, tw = 5, 384
    first = Image.open(files[0])
    th = round(tw * first.height / first.width)
    sheet = Image.new("RGB", (cols * tw, ((len(picks) + cols - 1) // cols) * th), background)
    for n, i in enumerate(picks):
        frame = Image.open(files[i]).convert("RGBA").resize((tw, th))
        cell = Image.new("RGBA", (tw, th), background + (255,))
        cell.alpha_composite(frame)
        draw = ImageDraw.Draw(cell)
        draw.rectangle([0, 0, 46, 18], fill=(0, 0, 0, 255))
        draw.text((6, 4), str(i), fill=(255, 220, 0, 255))
        sheet.paste(cell.convert("RGB"), ((n % cols) * tw, (n // cols) * th))
    sheet.save(path, quality=88)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("out")
    ap.add_argument("--threshold", type=float, default=24, help="brightness (0-255) that is always product, default 24")
    ap.add_argument("--detail", type=int, default=5, help="local contrast that marks dark parts as product, default 5")
    ap.add_argument("--solid-max", type=float, default=0.05, help="largest gap to fill, as a fraction of the frame")
    ap.add_argument("--max-width", type=int, default=1280)
    ap.add_argument("--quality", type=int, default=80)
    ap.add_argument("--fps", type=float, help="frames per second to keep (default: every frame of the clip)")
    args = ap.parse_args()

    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg not found (macOS: brew install ffmpeg)")
    if not Path(args.video).is_file():
        sys.exit(f"No such video: {args.video}")
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    check = out.parent / "_check"
    check.mkdir(exist_ok=True)
    for old in out.glob("f_*.webp"):
        old.unlink()

    with tempfile.TemporaryDirectory() as tmp:
        scale = f"scale='min({args.max_width},iw)':-2:flags=lanczos"
        if args.fps:
            scale = f"fps={args.fps},{scale}"
        subprocess.run(["ffmpeg", "-v", "error", "-i", args.video, "-vf", scale, f"{tmp}/f_%03d.png"], check=True)
        frames = sorted(Path(tmp).glob("f_*.png"))
        if not frames:
            sys.exit("ffmpeg produced no frames")
        for n, src in enumerate(frames, 1):
            rgb = Image.open(src).convert("RGB")
            rgba = rgb.convert("RGBA")
            rgba.putalpha(matte(rgb, args.threshold, args.detail, args.solid_max))
            rgba.save(out / f"f_{n:03d}.webp", quality=args.quality, method=4)
            if n % 40 == 0:
                print(f"  {n}/{len(frames)}")
        size = Image.open(frames[0]).size

    files = sorted(out.glob("f_*.webp"))
    (out / "frames.json").write_text(json.dumps({"count": len(files), "width": size[0], "height": size[1]}))
    contact_sheet(files, check / "sheet.jpg", (0, 0, 0))
    contact_sheet(files, check / "matte.jpg", (255, 0, 255))
    total = sum(f.stat().st_size for f in files) / 1e6
    print(f"{len(files)} frames, {size[0]}x{size[1]}, {total:.1f} MB -> {out}")
    if len(files) > 400:
        print("WARNING: over 400 frames. Every frame is a file, and hosts cap the files in a site "
              "(Zarla Engine allows 500). Re-run with --fps 24, or a lower number, to thin them.")
    print(f"Now look at {check / 'matte.jpg'} and {check / 'sheet.jpg'}")


if __name__ == "__main__":
    main()
