"""Shared helpers: find ffmpeg (system, or the pip package imageio-ffmpeg) and read a video's basics
without needing ffprobe, which the pip package does not include."""
import re, shutil, subprocess, sys


def ffmpeg():
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        sys.exit("ffmpeg not found. Install it with:  pip install imageio-ffmpeg --break-system-packages")


def probe(path):
    """(width, height, fps, duration_seconds) from ffmpeg's own header read."""
    err = subprocess.run([ffmpeg(), "-hide_banner", "-i", path], capture_output=True, text=True).stderr
    m = re.search(r"Stream #.*Video:.*?(\d{2,5})x(\d{2,5})", err)
    if not m:
        sys.exit("could not read a video stream from %s" % path)
    w, h = int(m.group(1)), int(m.group(2))
    f = re.search(r"([\d.]+) fps", err) or re.search(r"([\d.]+) tbr", err)
    fps = float(f.group(1)) if f else 24.0
    d = re.search(r"Duration: (\d+):(\d+):([\d.]+)", err)
    dur = int(d.group(1)) * 3600 + int(d.group(2)) * 60 + float(d.group(3)) if d else 0.0
    return w, h, fps, dur
