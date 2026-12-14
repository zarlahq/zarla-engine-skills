#!/usr/bin/env python3
"""Scroll a site folder (or a live address) in a headless browser, the way a visitor would,
on a desktop, a phone and with motion turned off. Reports whether every film's frames move in
both directions, which captions showed, and any script errors. Saves a sheet of screenshots.

Usage:
  python3 preview_check.py SITE_FOLDER OUT_DIR          serves the folder locally
  python3 preview_check.py https://test-address OUT_DIR checks the site on Zarla

Needs Playwright with Chromium (pip install playwright; python3 -m playwright install chromium).
If that cannot be installed here, ask the person to scroll the preview themselves.
Locally, /api/site.js answers 404: Zarla serves that file, so it is not counted as an error.
"""
import functools, http.server, os, socket, sys, threading
try:
    from playwright.sync_api import sync_playwright
except ImportError:
    sys.exit("Playwright is not installed: pip install playwright --break-system-packages && python3 -m playwright install chromium")
from PIL import Image

STOPS = [0, .04, .08, .12, .18, .25, .33, .42, .5, .6, .7, .8, .9, 1.0]


def serve(folder):
    s = socket.socket(); s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]; s.close()
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    h = functools.partial(Quiet, directory=folder)
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", port), h)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return "http://127.0.0.1:%d/" % port


def main():
    target, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    url = target if target.startswith("http") else serve(os.path.abspath(target))
    shots, problems = [], []
    with sync_playwright() as pw:
        b = pw.chromium.launch(args=["--no-sandbox"])
        for name, vp, rm, dpr in [("desktop", {"width": 1440, "height": 900}, "no-preference", 1),
                                  ("phone", {"width": 390, "height": 844}, "no-preference", 2),
                                  ("motion-off", {"width": 1440, "height": 900}, "reduce", 1)]:
            ctx = b.new_context(viewport=vp, reduced_motion=rm, device_scale_factor=dpr)
            p = ctx.new_page(); errs = []
            p.on("console", lambda m: errs.append(m.text) if m.type == "error" and "Failed to load resource" not in m.text else None)
            p.on("pageerror", lambda e: errs.append("script error: %s" % e))
            p.on("response", lambda r: errs.append("missing file %s (%d)" % (r.url, r.status)) if r.status >= 400 and "/api/" not in r.url else None)
            p.goto(url, wait_until="load"); p.wait_for_timeout(1800)
            H = p.evaluate("document.documentElement.scrollHeight"); vh = vp["height"]
            seen, caps = {}, set()
            stops = STOPS + STOPS[::-1][1:]          # down, then back up
            for i, frac in enumerate(stops):
                p.evaluate("window.scrollTo(0, %d)" % int(frac * (H - vh))); p.wait_for_timeout(450)
                for f, fr, src in p.evaluate("""() => [...document.querySelectorAll('.film[data-film]')].map(f => [f.dataset.film, f.dataset.f || null, f.dataset.src || null])"""):
                    seen.setdefault(f, []).append((i, fr, src))
                for c in p.evaluate("""() => [...document.querySelectorAll('[data-range].on')].map(e => (e.textContent || '').trim().slice(0, 40))"""):
                    if c: caps.add(c)
                if name != "motion-off" and i in (2, 5, 8, 11):
                    path = os.path.join(out, "%s-%02d.png" % (name, i)); p.screenshot(path=path); shots.append(path)
            if name == "motion-off":
                p.evaluate("window.scrollTo(0,0)"); path = os.path.join(out, "motion-off-full.png")
                p.screenshot(path=path, full_page=True); shots.append(path)
            print("== %s %dx%d, page %d px tall" % (name, vp["width"], vp["height"], H))
            n_down = len(STOPS)
            for f, rows in seen.items():
                if name == "motion-off":
                    continue
                down = [int(r[1]) for r in rows if r[0] < n_down and r[1] is not None]
                up = [int(r[1]) for r in rows if r[0] >= n_down and r[1] is not None]
                sharp = any(r[2] == "h" for r in rows)
                if len(set(down)) < 3:
                    problems.append("%s: film '%s' barely moved scrolling down (frames %s)" % (name, f, sorted(set(down))))
                elif not up or min(up) > max(down) * 0.5:
                    problems.append("%s: film '%s' did not run backwards when scrolling up" % (name, f))
                if (down or up) and not sharp:
                    problems.append("%s: film '%s' only ever drew low-res frames: sharp sheets are missing or very slow" % (name, f))
                print("   film %-10s down %s..%s, back up to %s, %d different frames" % (
                    f, min(down) if down else "-", max(down) if down else "-", min(up) if up else "-", len(set(down + up))))
            if name != "motion-off" and not seen:
                problems.append("%s: no film section with data-film was found on the page" % name)
            print("   captions shown: %d" % len(caps))
            for e in sorted(set(errs)):
                if "/api/site.js" in e or "favicon" in e: continue
                problems.append("%s: %s" % (name, e))
            ctx.close()
        b.close()
    # one sheet to look at
    ims = [Image.open(s).convert("RGB") for s in shots]
    tiles = []
    for im in ims:
        w = 640 if im.width > 600 else 240
        t = im.resize((w, int(im.height * w / im.width)))
        tiles.append(t.crop((0, 0, w, min(t.height, 900))))
    W = sum(t.width for t in tiles[:4]) + 10 * 3
    sheet = Image.new("RGB", (max(W, 10), max(t.height for t in tiles) * 2 + 10 if tiles else 10), "white")
    x = y = 0; rowh = 0
    for i, t in enumerate(tiles):
        if i == 4: x, y = 0, rowh + 10
        sheet.paste(t, (x, y)); x += t.width + 10; rowh = max(rowh, t.height)
    sheet_path = os.path.join(out, "preview-sheet.jpg"); sheet.save(sheet_path, quality=80)
    print("\nscreenshots: %s" % sheet_path)
    print("VERDICT: " + ("problems found" if problems else "every film runs forward and back, no errors or missing files"))
    for pr in problems: print(" - " + pr)


if __name__ == "__main__":
    main()
