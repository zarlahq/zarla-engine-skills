#!/usr/bin/env python3
"""Turn one or more short drone (or other slow-motion) clips into a seamless hero background video.

What it makes, in --out DIR:
  hero-loop.mp4    silent web loop that plays forward then backward, so it never jumps on restart
  hero-master.mp4  higher-quality one-way copy for social posts and ads
  hero-poster.jpg  the first frame, shown while the video loads (also the phone fallback)

Usage:
  # one clip, as it is
  python3 hero_loop.py orbit.mp4 --out site/video
  # two clips where the second starts on the first one's LAST frame (a continuation)
  python3 hero_loop.py orbit1.mp4 orbit2.mp4 --out site/video --seconds 30
  # two clips that both start on the SAME frame and move in opposite directions
  # (the cheap way to double an AI orbit: generate the same start image twice, arcing right then left)
  python3 hero_loop.py right.mp4 left.mp4 --same-start --out site/video --seconds 30

--seconds N   stretch the joined clip to N seconds with motion-interpolated frames (smooth, slow
              to render: a few minutes for 30 s at 720p). Only stretch by up to about 1.5x;
              beyond that the motion smears. Add --fast to use plain frame blending instead.
--width W     output width (default 1280). The backward half is built in memory, so keep
              720p unless the machine has several GB free.
--crf N       quality of the web loop (default 33; lower is better and bigger).

Targets: H.264, no audio, under about 6 MB for a homepage (hosts such as Zarla cap a clip
at 10 MB). The script prints the sizes and warns when the loop is too big.
"""
import argparse, json, os, subprocess, sys


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit("ffmpeg failed:\n" + r.stderr[-1500:])
    return r.stdout


def duration(path):
    out = run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", path])
    return float(json.loads(out)["format"]["duration"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("clips", nargs="+")
    ap.add_argument("--out", required=True)
    ap.add_argument("--same-start", action="store_true")
    ap.add_argument("--seconds", type=float)
    ap.add_argument("--fast", action="store_true")
    ap.add_argument("--width", type=int, default=1280)
    ap.add_argument("--fps", type=int, default=24)
    ap.add_argument("--crf", type=int, default=33)
    ap.add_argument("--no-pingpong", action="store_true", help="plain loop, for clips whose last frame already matches the first")
    a = ap.parse_args()
    if a.same_start and len(a.clips) != 2:
        sys.exit("--same-start needs exactly two clips")
    os.makedirs(a.out, exist_ok=True)
    one_way = os.path.join(a.out, "_oneway.mp4")
    norm = f"fps={a.fps},scale={a.width}:-2,format=yuv420p,setpts=PTS-STARTPTS"
    drop = 1.0 / a.fps  # drop the duplicated frame where two clips meet
    parts, order = [], []
    if a.same_start:
        # clip 2 played backward, then clip 1 forward: one continuous move through the shared frame
        parts.append(f"[1:v]{norm},reverse[p0]")
        parts.append(f"[0:v]trim=start={drop:.4f},{norm}[p1]")
        order = ["[p0]", "[p1]"]
    else:
        for i in range(len(a.clips)):
            trim = f"trim=start={drop:.4f}," if i else ""
            parts.append(f"[{i}:v]{trim}{norm}[p{i}]"); order.append(f"[p{i}]")
    total = sum(duration(c) for c in a.clips)
    chain = "".join(order) + f"concat=n={len(order)}:v=1:a=0"
    if a.seconds and a.seconds > total * 1.02:
        k = a.seconds / total
        if k > 1.6:
            print(f"WARNING: stretching {total:.1f}s to {a.seconds:.0f}s ({k:.2f}x) will smear; generate more footage instead.")
        interp = (f"minterpolate=fps={a.fps}:mi_mode=blend" if a.fast else
                  f"minterpolate=fps={a.fps}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1")
        chain += f",setpts={k:.4f}*PTS,{interp}"
    fc = ";".join(parts) + ";" + chain + "[v]"
    cmd = ["ffmpeg", "-v", "error", "-y"]
    for c in a.clips: cmd += ["-i", c]
    run(cmd + ["-filter_complex", fc, "-map", "[v]", "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", one_way])

    master = os.path.join(a.out, "hero-master.mp4"); loop = os.path.join(a.out, "hero-loop.mp4"); poster = os.path.join(a.out, "hero-poster.jpg")
    run(["ffmpeg", "-v", "error", "-y", "-i", one_way, "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-movflags", "+faststart", master])
    if a.no_pingpong:
        run(["ffmpeg", "-v", "error", "-y", "-i", one_way, "-an", "-c:v", "libx264", "-preset", "medium", "-crf", str(a.crf), "-pix_fmt", "yuv420p", "-movflags", "+faststart", loop])
    else:
        run(["ffmpeg", "-v", "error", "-y", "-i", one_way, "-filter_complex", "[0:v]split[a][b];[b]reverse[r];[a][r]concat=n=2:v=1:a=0[v]",
             "-map", "[v]", "-an", "-c:v", "libx264", "-preset", "medium", "-crf", str(a.crf), "-pix_fmt", "yuv420p", "-movflags", "+faststart", loop])
    run(["ffmpeg", "-v", "error", "-y", "-i", one_way, "-frames:v", "1", "-vf", "scale=1600:-2", "-q:v", "3", poster])
    os.remove(one_way)
    mb = os.path.getsize(loop) / 1e6
    print(f"one-way length {duration(master):.1f}s; loop {duration(loop):.1f}s, {mb:.1f} MB; master {os.path.getsize(master)/1e6:.1f} MB; poster {poster}")
    if mb > 10: print("WARNING: the loop is over 10 MB. Raise --crf (34-36), lower --width, or shorten it.")
    elif mb > 6: print("Note: over 6 MB is heavy for a homepage; try --crf 34 or 35 and compare a frame.")
    print("Check the joins: pull stills either side of each join (ffmpeg -ss T -i hero-master.mp4 -frames:v 1 f.jpg) and look at them.")


if __name__ == "__main__":
    main()
