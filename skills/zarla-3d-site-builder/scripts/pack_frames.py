#!/usr/bin/env python3
"""Turn one approved film (an .mp4) into the files a scroll-film section needs.

Writes, inside the site folder:
  media/NAME-dNN.webp       desktop frames, 4 stacked in each sheet
  media/NAME-mNN.webp       phone frames (a tall crop, or the whole frame smaller), 8 per sheet
  media/NAME-d-low.webp     every desktop frame tiny, in one grid: drawn at once while sharp sheets load
  media/NAME-m-low.webp     the same for phones
  media/NAME-d-poster.webp  media/NAME-m-poster.webp   first frame, shown before the canvas draws
  media/NAME-still-d.webp   media/NAME-still-m.webp    one strong frame, shown when motion is off
  images/share.jpg          1200x630 link-preview image from the still (only with --share)
  js/films.js               window.SCROLL_FILMS, merged with films packed before

Usage:
  python3 pack_frames.py CLIP.mp4 --name hero --site SITE_FOLDER [options]

Options:
  --frames N       desktop frames kept, spread evenly (default 120: about 12 a second for a 10 s film)
  --mobile MODE    crop: tall 3:5 phone crop (default)   band: whole frame, smaller   none: desktop frames everywhere
  --focus X        where the phone crop is centred, 0 = left edge .. 1 = right edge (default 0.5)
  --max-width W    desktop frame width cap (default 1920; never upscales)
  --quality Q      WebP quality 1-100 (default 72). Lower it when the site is over budget.
  --still-at T     which moment becomes the still, 0..1 of the film (default 1.0, the last frame)
  --keys "0:0,0.6:0.75,1:1"   scroll progress:film position pairs. Gives a slow change more scroll.
  --share          also write images/share.jpg from this film's still
Needs ffmpeg (or: pip install imageio-ffmpeg) and Pillow. Works one frame at a time, so memory stays low.
"""
import argparse, json, math, os, re, shutil, subprocess, sys, tempfile
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _media import ffmpeg, probe

PER_D, PER_M = 4, 8          # frames per sheet: a few hundred KB each, well under any browser's image size cap
LOW_COLS = 8
FILE_MAX = 10 * 1024 * 1024


def extract(path, tmp):
    subprocess.run([ffmpeg(), "-v", "error", "-y", "-i", path, "-q:v", "2", os.path.join(tmp, "f_%05d.jpg")], check=True)
    return sorted(os.path.join(tmp, f) for f in os.listdir(tmp) if f.startswith("f_"))


def pick(frames, n):
    if n >= len(frames):
        return list(frames)
    return [frames[round(i * (len(frames) - 1) / (n - 1))] for i in range(n)]


def save_webp(img, path, q):
    img.save(path, "WEBP", quality=q, method=4)
    return os.path.getsize(path)


def phone_crop(im, focus, max_h):
    """Tall 3:5 crop centred on `focus`, at most max_h tall, never upscaled."""
    W, H = im.size
    cw = round(H * 0.6)
    if cw < W:
        left = min(max(round(focus * W) - cw // 2, 0), W - cw)
        im = im.crop((left, 0, left + cw, H))
    w, h = im.size
    if h > max_h:
        im = im.resize((round(w * max_h / h), max_h), Image.LANCZOS)
    return im


def pack(paths, prefix, per, shape, media, q, still_at, low_w):
    """Stream frames into sheets. shape(img) -> frame. Returns (entry, bytes, still_image)."""
    first = shape(Image.open(paths[0]).convert("RGB"))
    w, h = first.size
    lw = low_w; lh = max(1, round(low_w * h / w))
    rows = math.ceil(len(paths) / LOW_COLS)
    low = Image.new("RGB", (lw * LOW_COLS, lh * rows))
    si = min(len(paths) - 1, max(0, round(still_at * (len(paths) - 1))))
    names, total, sheet, still = [], 0, None, None
    for i, p in enumerate(paths):
        fr = first if i == 0 else shape(Image.open(p).convert("RGB"))
        if fr.size != (w, h):
            fr = fr.resize((w, h), Image.LANCZOS)
        if i % per == 0:
            sheet = Image.new("RGB", (w, h * min(per, len(paths) - i)))
        sheet.paste(fr, (0, (i % per) * h))
        low.paste(fr.resize((lw, lh), Image.LANCZOS), ((i % LOW_COLS) * lw, (i // LOW_COLS) * lh))
        if i == si:
            still = fr.copy()
        if i % per == per - 1 or i == len(paths) - 1:
            name = "%s%02d.webp" % (prefix, i // per)
            total += save_webp(sheet, os.path.join(media, name), q)
            names.append(name)
    base = prefix[:-1]   # "hero-d" -> "hero-", keeps names like hero-d-low.webp
    tag = prefix[-1]     # "d" or "m"
    low_name = "%s%s-low.webp" % (base, tag)
    total += save_webp(low, os.path.join(media, low_name), min(q, 50))
    poster = "%s%s-poster.webp" % (base, tag)
    total += save_webp(first, os.path.join(media, poster), q)
    total += save_webp(still, os.path.join(media, "%sstill-%s.webp" % (base, tag)), q)
    entry = {"sheets": names, "per": per, "count": len(paths), "w": w, "h": h, "poster": poster,
             "low": {"file": low_name, "cols": LOW_COLS, "w": lw, "h": lh}}
    return entry, total, still


def read_manifest(path):
    if not os.path.exists(path):
        return {}
    m = re.search(r"window\.SCROLL_FILMS\s*=\s*(\{.*\})\s*;?\s*$", open(path).read(), re.S)
    return json.loads(m.group(1)) if m else {}


def main():
    ap = argparse.ArgumentParser(description="Pack a film into scroll-film sprite sheets.")
    ap.add_argument("clip")
    ap.add_argument("--name", required=True)
    ap.add_argument("--site", required=True)
    ap.add_argument("--frames", type=int, default=120)
    ap.add_argument("--mobile", choices=["crop", "band", "none"], default="crop")
    ap.add_argument("--focus", type=float, default=0.5)
    ap.add_argument("--max-width", type=int, default=1920)
    ap.add_argument("--quality", type=int, default=72)
    ap.add_argument("--still-at", type=float, default=1.0)
    ap.add_argument("--keys", default="")
    ap.add_argument("--share", action="store_true")
    a = ap.parse_args()

    if not re.fullmatch(r"[a-z][a-z0-9]{0,30}", a.name):
        sys.exit("--name must be lower-case letters and digits only, such as hero or brew2")
    if not os.path.isfile(a.clip):
        sys.exit("no such film: %s" % a.clip)
    if a.frames < 2:
        sys.exit("--frames must be at least 2")
    if not (0 <= a.focus <= 1 and 0 <= a.still_at <= 1 and 1 <= a.quality <= 100):
        sys.exit("--focus and --still-at go from 0 to 1; --quality from 1 to 100")
    keys = None
    if a.keys:
        try:
            keys = [[float(x) for x in pair.split(":")] for pair in a.keys.split(",")]
        except ValueError:
            sys.exit('--keys looks like "0:0,0.6:0.75,1:1"')
        if keys[0] != [0.0, 0.0] or keys[-1] != [1.0, 1.0] or any(keys[i][0] >= keys[i + 1][0] for i in range(len(keys) - 1)):
            sys.exit("--keys must start at 0:0, end at 1:1, with scroll progress rising")

    media = os.path.join(a.site, "media"); os.makedirs(media, exist_ok=True)
    jsdir = os.path.join(a.site, "js"); os.makedirs(jsdir, exist_ok=True)
    for f in os.listdir(media):          # re-packing a film replaces its old files
        if f.startswith(a.name + "-"):
            os.remove(os.path.join(media, f))

    W, H, fps, dur = probe(a.clip)
    tmp = tempfile.mkdtemp(prefix="pack_")
    try:
        frames = extract(a.clip, tmp)
        if len(frames) < 2:
            sys.exit("could not read frames from %s" % a.clip)
        chosen = pick(frames, a.frames)
        dw = min(a.max_width, W); dh = round(dw * H / W)
        desk_shape = (lambda im: im) if (dw, dh) == (W, H) else (lambda im: im.resize((dw, dh), Image.LANCZOS))
        entry = {}
        entry["desktop"], total, still_d = pack(chosen, a.name + "-d", PER_D, desk_shape, media, a.quality, a.still_at, 256)
        still_m = None
        if a.mobile != "none":
            mob_paths = pick(chosen, max(24, round(len(chosen) * 0.8)))
            if a.mobile == "crop":
                shape, low_w = (lambda im: phone_crop(im, a.focus, 1080)), 144
            else:
                bw = min(960, W); bh = round(bw * H / W)
                shape, low_w = (lambda im: im.resize((bw, bh), Image.LANCZOS)), 256
            entry["mobile"], t, still_m = pack(mob_paths, a.name + "-m", PER_M, shape, media, a.quality, a.still_at, low_w)
            total += t
        if keys:
            entry["keys"] = keys
        if a.share:
            os.makedirs(os.path.join(a.site, "images"), exist_ok=True)
            s = still_d; tw, th = 1200, 630
            sc = max(tw / s.width, th / s.height)
            r = s.resize((round(s.width * sc), round(s.height * sc)), Image.LANCZOS)
            l, t2 = (r.width - tw) // 2, (r.height - th) // 2
            r.crop((l, t2, l + tw, t2 + th)).save(os.path.join(a.site, "images", "share.jpg"), quality=85)

        mpath = os.path.join(jsdir, "films.js")
        man = read_manifest(mpath)
        man[a.name] = entry
        with open(mpath, "w") as fh:
            fh.write("window.SCROLL_FILMS=" + json.dumps(man, separators=(",", ":")) + ";\n")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    mine = [f for f in os.listdir(media) if f.startswith(a.name + "-")]
    biggest = max((os.path.getsize(os.path.join(media, f)), f) for f in mine)
    all_files = [os.path.join(dp, f) for dp, _, fs in os.walk(a.site) for f in fs if not f.startswith(".")]
    site_total = sum(os.path.getsize(p) for p in all_files)
    d = entry["desktop"]
    print("film '%s': source %dx%d, %.1f s, kept %d of %d frames" % (a.name, W, H, dur, d["count"], len(frames)))
    print("  desktop frames %dx%d (%d sheets)" % (d["w"], d["h"], len(d["sheets"])))
    if "mobile" in entry:
        m = entry["mobile"]
        print("  phone frames   %dx%d (%d sheets, %s)" % (m["w"], m["h"], len(m["sheets"]), a.mobile))
    print("  HTML sizes: <img> for -d-poster and -still-d: width=\"%d\" height=\"%d\"%s" % (
        d["w"], d["h"], "" if "mobile" not in entry else "; <source> for -m-: %dx%d" % (entry["mobile"]["w"], entry["mobile"]["h"])))
    print("  this film %.1f MB in %d files, largest %s (%.0f KB)" % (total / 1048576, len(mine), biggest[1], biggest[0] / 1024))
    print("  site folder now %.1f MB in %d files (Zarla: 50 MB zip, 10 MB a file, 500 files; aim under 40 MB)" % (site_total / 1048576, len(all_files)))
    if a.share:
        print("  wrote images/share.jpg (1200x630)")
    if site_total > 40 * 1048576:
        print("  WARNING: over 40 MB. Re-pack the biggest films with --quality 62 or fewer --frames.")
    if len(all_files) > 450:
        print("  WARNING: %d files; Zarla takes at most 500. Re-pack with fewer --frames." % len(all_files))
    if biggest[0] > FILE_MAX:
        print("  ERROR: a file is over Zarla's 10 MB limit.")


if __name__ == "__main__":
    main()
