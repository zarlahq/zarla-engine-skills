#!/usr/bin/env python3
"""Check a generated film before anyone approves it. Scrolling shows every single frame,
so faults a viewer would never notice in playback (a one-frame cut, a brightness dip,
flicker) become obvious on a scroll site. This turns them into numbers and pictures.

Usage:
  python3 review_clip.py CLIP.mp4 OUT_PREFIX            check one film
  python3 review_clip.py CLIP.mp4 OUT_PREFIX --after PREV.mp4
                                                       also check the seam: does PREV's last frame
                                                       match CLIP's first frame (for films joined end to end)?
Writes OUT_PREFIX-sheet.jpg (12 frames), -first.jpg, -last.jpg and prints a verdict.
Look at the sheet yourself too: the numbers catch cuts and flicker, not warping or wrong content.
"""
import argparse, os, subprocess, sys, tempfile
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _media import ffmpeg, probe


def small_frames(path, w=160):
    """Every frame, small and grey, as one numpy array (frames, h, w)."""
    W, H, _, _ = probe(path)
    h = round(w * H / W / 2) * 2
    raw = subprocess.run([ffmpeg(), "-v", "error", "-i", path, "-vf", "scale=%d:%d" % (w, h),
                          "-pix_fmt", "gray", "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w).astype(np.float32)


def edge_frame(path, last, out):
    if last:
        subprocess.run([ffmpeg(), "-v", "error", "-y", "-sseof", "-0.25", "-i", path, "-update", "1", "-q:v", "2", out], check=True)
    else:
        subprocess.run([ffmpeg(), "-v", "error", "-y", "-i", path, "-frames:v", "1", "-q:v", "2", out], check=True)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("clip"); ap.add_argument("out")
    ap.add_argument("--after", help="the film that plays just before this one")
    a = ap.parse_args()
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)

    if not os.path.isfile(a.clip):
        sys.exit("no such film: %s" % a.clip)
    W, H, fps, dur = probe(a.clip)
    if dur <= 0:
        sys.exit("could not read the film's length: is %s a finished video?" % a.clip)
    print("film: %dx%d, %.2f fps, %.2f s" % (W, H, fps, dur))

    # contact sheet, 12 evenly spaced frames
    subprocess.run([ffmpeg(), "-v", "error", "-y", "-i", a.clip, "-vf",
                    "fps=%f,scale=480:-2,tile=4x3:padding=6:margin=6:color=0x111111" % (12.0 / dur),
                    "-frames:v", "1", a.out + "-sheet.jpg"], check=True)
    edge_frame(a.clip, False, a.out + "-first.jpg")
    edge_frame(a.clip, True, a.out + "-last.jpg")

    F = small_frames(a.clip)
    luma = F.mean(axis=(1, 2))
    diff = np.abs(np.diff(F, axis=0)).mean(axis=(1, 2))      # change between neighbouring frames
    med = float(np.median(diff)) if len(diff) else 0.0
    problems = []

    # cuts: one step far bigger than the film's normal motion
    cut_lim = max(12.0, med * 6)
    big = [int(i) for i in np.where(diff > cut_lim)[0]]
    runs = []
    for i in big:
        if runs and i == runs[-1][1] + 1: runs[-1][1] = i
        else: runs.append([i, i])
    for s, e in runs:
        if e - s <= 1:
            nb = np.concatenate([diff[max(0, s - 4):s], diff[e + 1:e + 5]])
            if not len(nb) or diff[s:e + 1].max() > 2.5 * max(float(np.median(nb)), 0.5):
                problems.append("CUT at %.2f s (frame %d): change %.1f vs normal %.1f" % ((s + 1) / fps, s + 1, diff[s:e + 1].max(), med))
        else:
            problems.append("SUDDEN CHANGE from %.2f s to %.2f s: far faster than the rest of the film (fade, morph or jump)" % ((s + 1) / fps, (e + 1) / fps))

    # fades and crossfade dips: brightness falls then recovers within ~1.5 s
    win = max(3, int(fps * 1.5))
    for i in range(1, len(luma) - 1):
        lo = luma[i]
        before = luma[max(0, i - win):i].max(); after = luma[i + 1:i + 1 + win].max()
        if lo < before * 0.85 and lo < after * 0.85 and luma[i] == luma[max(0, i - 2):i + 3].min():
            problems.append("brightness DIP at %.2f s (%.0f vs %.0f around it): a fade or crossfade" % (i / fps, lo, min(before, after)))

    # flicker: brightness keeps flipping direction by noticeable amounts
    d1 = np.diff(luma)
    flips = int(np.sum((np.abs(d1[1:]) > 1.5) & (np.abs(d1[:-1]) > 1.5) & (np.sign(d1[1:]) != np.sign(d1[:-1]))))
    if flips > max(3, len(luma) // 40):
        problems.append("FLICKER: brightness reversed %d times in quick succession" % flips)

    # held frames at the ends are fine; a long frozen stretch in the middle is wasted scroll
    still = diff < 0.15
    run_len, worst = 0, 0
    for s in still[int(len(still) * 0.1):int(len(still) * 0.9)]:
        run_len = run_len + 1 if s else 0; worst = max(worst, run_len)
    if worst > fps * 1.5:
        problems.append("FROZEN for %.1f s in the middle: scrolling there will feel stuck" % (worst / fps))

    print("motion: normal frame-to-frame change %.2f, largest %.2f" % (med, float(diff.max()) if len(diff) else 0))
    print("brightness: %.0f to %.0f" % (luma.min(), luma.max()))

    if a.after:
        tmp = tempfile.mkdtemp()
        prev_last = Image.open(edge_frame(a.after, True, os.path.join(tmp, "p.jpg"))).convert("L").resize((320, 180))
        this_first = Image.open(a.out + "-first.jpg").convert("L").resize((320, 180))
        p = np.asarray(prev_last, np.float32); t = np.asarray(this_first, np.float32)
        seam = float(np.abs(p - t).mean())
        corr = float(((p - p.mean()) * (t - t.mean())).mean() / (p.std() * t.std() + 1e-6))
        print("seam with %s: difference %.1f, likeness %.3f" % (os.path.basename(a.after), seam, corr))
        if seam > max(10.0, med * 4) or corr < 0.9:
            problems.append("SEAM JUMP: the previous film's last frame does not match this film's first frame")
        pair = Image.new("RGB", (652, 180), (17, 17, 17))
        pair.paste(prev_last.convert("RGB"), (0, 0)); pair.paste(this_first.convert("RGB"), (332, 0))
        pair.save(a.out + "-seam.jpg", quality=85)

    print()
    if problems:
        print("VERDICT: needs a look")
        for p in problems:
            print(" - " + p)
    else:
        print("VERDICT: no cuts, dips, flicker or freezes found")
    print("Now look at %s-sheet.jpg for warping, melting shapes, wrong details or text." % a.out)


if __name__ == "__main__":
    main()
