#!/usr/bin/env python3
"""Turn built site pages into artboards for the Claude design canvas (Design artifact type).

The canvas shows each page as a live, editable artboard. This keeps the mockups in step with
the real site: build the page first, then convert it, instead of hand-writing two versions.

Usage:
  python3 to_canvas.py --site path/to/site --pages index roof-repair ... \
      --assets assets.json --css-url /_blob/<id> --out project/ [--measure]

  assets.json maps image file names to the canvas asset URLs that upload_asset returned:
    {"hero.jpg": "/_blob/1a2b...", "logo.svg": "/_blob/3c4d..."}
  Upload the site's CSS as an asset too and pass its URL as --css-url.

What it does to each page:
  - keeps the <body> markup, drops every <script> (structured data, counters, site JS)
  - points /images/<name> at the matching asset URL (stops with an error if one is missing)
  - turns internal links into "#" and form actions into "#", so clicks stay on the canvas
  - removes loading="lazy" so every image renders in the artboard
  - wraps it in the canvas's DC format at --width (default 1440) and the page's height
With --measure it opens each page in Chromium to get the real height; otherwise --height is used.
Writes <Title-Case-Slug>.dc.html files and prints a JSON list of {file, height} for canvas.json.

Before overwriting artboards that already exist, read the live copies on the canvas: the person
may have edited them there. Carry their edits over (and ask whether to make the same change on
the real site).
"""
import argparse, functools, http.server, json, os, re, socketserver, sys, threading

FONTS_DEFAULT = ""


def title_case(slug):
    return "-".join(w.capitalize() for w in slug.split("-")) + ".dc.html"


def measure(site, slugs, width):
    from playwright.sync_api import sync_playwright

    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *args):
            pass
    httpd = socketserver.TCPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=site))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    out = {}
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": width, "height": 900})
        for s in slugs:
            pg.goto(f"http://127.0.0.1:{httpd.server_address[1]}/{s}.html", wait_until="load")
            pg.evaluate("document.querySelectorAll('img[loading=lazy]').forEach(i=>i.loading='eager')")
            pg.wait_for_timeout(400)
            out[s] = pg.evaluate("Math.ceil(document.documentElement.scrollHeight)")
        b.close()
    httpd.shutdown()
    return out


def convert(html, assets, css_url, width, height, head_extra):
    title = re.search(r"<title>(.*?)</title>", html, re.S)
    title = title.group(1).strip() if title else "Page"
    fonts = "\n".join(re.findall(r'<link[^>]+fonts\.(?:googleapis|gstatic)\.com[^>]*>', html))
    body = html[html.index("<body") :]
    body = body[body.index(">") + 1 : body.rindex("</body>")]
    body = re.sub(r"<script\b.*?</script>", "", body, flags=re.S)
    missing = set()

    def img(m):
        name = m.group(1)
        if name not in assets:
            missing.add(name); return m.group(0)
        return assets[name]
    body = re.sub(r"/images/([\w.\-]+)", img, body)
    if missing:
        sys.exit(f"no asset URL for: {sorted(missing)} (upload them and add to the assets file)")
    body = re.sub(r'href="/[^"#]*"', 'href="#"', body)
    body = re.sub(r'action="[^"]*"', 'action="#"', body)
    body = body.replace(' loading="lazy"', "")
    props = json.dumps({"$preview": {"width": width, "height": height}})
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{title}</title>
<script src="./support.js"></script>
<link rel="stylesheet" href="{css_url}">
</head>
<body>
<x-dc>
<helmet>
{fonts}
{head_extra}
<style>
body{{margin:0}}
</style>
</helmet>
<div>
{body.strip()}
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{props}'>
class Component extends DCLogic {{
  renderVals() {{ return {{}}; }}
}}
</script>
</body>
</html>
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--site", required=True)
    ap.add_argument("--pages", nargs="+", required=True, help="page slugs, e.g. index roof-repair")
    ap.add_argument("--assets", required=True)
    ap.add_argument("--css-url", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--width", type=int, default=1440)
    ap.add_argument("--height", type=int, default=6000)
    ap.add_argument("--measure", action="store_true")
    ap.add_argument("--head-extra", default="", help="extra <link>/<style> for the artboard head")
    a = ap.parse_args()
    assets = json.load(open(a.assets))
    heights = measure(a.site, a.pages, a.width) if a.measure else {}
    os.makedirs(a.out, exist_ok=True)
    result = []
    for s in a.pages:
        html = open(os.path.join(a.site, f"{s}.html"), encoding="utf-8").read()
        h = heights.get(s, a.height)
        fn = "Main.dc.html" if s == "index" else title_case(s)
        open(os.path.join(a.out, fn), "w", encoding="utf-8").write(convert(html, assets, a.css_url, a.width, h, a.head_extra))
        result.append({"file": fn, "height": h})
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
