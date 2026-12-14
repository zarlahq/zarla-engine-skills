#!/usr/bin/env python3
"""Check a built static site before showing it or uploading it.

Usage: python3 check_site.py path/to/site [--widths 1440 820 390] [--shots out_dir]

Serves the folder locally and loads every .html page in Chromium (Playwright) at each width.
Reports, per page:
  - repeated photos (the same image used twice on one page; logos/SVGs ignored)
  - tall photos in the page flow (portrait images; background/cover photos are ignored)
  - broken images, images without alt text
  - sideways overflow (page wider than the screen)
  - header height (should be identical on every page at a given width)
  - not exactly one <h1>, missing/duplicate <title> or meta description
  - links to pages that don't exist in the folder
  - leftovers from the skill's example pages (the example business's name, phone, email,
    places and form token), which must never reach another business's site
  - unfilled placeholders (ZARLA_PUBLIC_TOKEN, "TODO:", lorem ipsum, "Sample review", "[placeholder")
Use --allow WORD to accept a leftover word that is genuinely right for this business
(for example --allow Seattle for a Seattle business).
Exit code 1 if anything was found. With --shots, saves a full-page screenshot per page and width.
Without Playwright it still checks the words (leftovers and placeholders), says the browser
checks were skipped, and exits 2 so a clean word check is never mistaken for a full pass.
"""
import argparse, collections, functools, http.server, os, re, socketserver, sys, threading
try:
    from playwright.sync_api import sync_playwright
except ImportError:  # no browser here: the word checks still run, the layout checks are skipped
    sync_playwright = None

JS = r"""() => {
  const abs = el => { for (let n = el; n; n = n.parentElement) { const p = getComputedStyle(n).position; if (p === 'absolute' || p === 'fixed') return true; } return false; };
  const imgs = [...document.images];
  const photo = i => !/\.svg(\?|$)/i.test(i.src) && !/logo|icon/i.test(i.src);
  const shown = imgs.filter(i => { const r = i.getBoundingClientRect(); return r.width > 60 && getComputedStyle(i).display !== 'none'; });
  const tall = shown.filter(i => photo(i) && !abs(i) && getComputedStyle(i).objectFit !== 'none')
                    .filter(i => { const r = i.getBoundingClientRect(); return r.height > r.width * 1.05; })
                    .map(i => i.src.split('/').pop());
  const srcs = imgs.filter(photo).map(i => i.getAttribute('src'));
  const header = document.querySelector('header');
  return {
    overflow: document.documentElement.scrollWidth > innerWidth + 1,
    header: header ? Math.round(header.getBoundingClientRect().height) : null,
    tall, srcs,
    broken: imgs.filter(i => i.complete && i.naturalWidth === 0).map(i => i.getAttribute('src')),
    noalt: imgs.filter(i => !i.hasAttribute('alt')).map(i => i.getAttribute('src')),
    h1: document.querySelectorAll('h1').length,
    title: document.title,
    desc: document.querySelector('meta[name=description]')?.content || '',
    links: [...document.querySelectorAll('a[href^="/"]')].map(a => a.getAttribute('href')),
  };
}"""


def serve(root):
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *args):
            pass
    handler = functools.partial(Quiet, directory=root)
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


def page_exists(root, href):
    path = href.split("#")[0].split("?")[0]
    if path in ("", "/"):
        return True
    p = os.path.join(root, path.lstrip("/"))
    return os.path.exists(p) or os.path.exists(p + ".html") or os.path.exists(os.path.join(p, "index.html"))


# Words that only belong to the example site bundled with the skill.
EXAMPLE_LEFTOVERS = ["Seattle Ridge", "seattleridge", "555-0147", "5550147",
                     "Rainline", "SEATTRR", "Seattle", "Ballard", "Queen Anne", "Puget Sound",
                     "roof", "shingle"]
PLACEHOLDERS = ["ZARLA_PUBLIC_TOKEN", "TODO:", "lorem ipsum", "Sample review", "[placeholder"]


def text_scan(root, pages, allow):
    """Plain-text scan of every page for example leftovers and unfilled placeholders."""
    found = collections.defaultdict(list)
    allow = {w.lower() for w in allow}
    for f in pages:
        raw = open(os.path.join(root, f), encoding="utf-8", errors="replace").read()
        low = raw.lower()
        left = [w for w in EXAMPLE_LEFTOVERS if w.lower() in low and w.lower() not in allow]
        if left: found[f].append(f"words from the skill's example site: {left} (rewrite, or --allow if right for this business)")
        ph = [w for w in PLACEHOLDERS if w.lower() in low and w.lower() not in allow]
        if ph: found[f].append(f"unfilled placeholders: {ph}")
    return found


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("site")
    ap.add_argument("--allow", nargs="*", default=[], help="example-site words that are right for this business")
    ap.add_argument("--widths", nargs="+", type=int, default=[1440, 820, 390])
    ap.add_argument("--shots")
    a = ap.parse_args()
    root = os.path.abspath(a.site)
    pages = sorted(f for f in os.listdir(root) if f.endswith(".html"))
    if sync_playwright is None:
        found = text_scan(root, pages, a.allow)
        print(f"Checked the words on {len(pages)} pages. Playwright is not installed, so the browser checks "
              "(photos, overflow, header, headings, links) were NOT run.")
        print("  To run them: pip install playwright && python3 -m playwright install chromium")
        for f in pages:
            for msg in found.get(f, []):
                print(f"  {f}: {msg}")
        sys.exit(1 if found else 2)
    httpd = serve(root); base = f"http://127.0.0.1:{httpd.server_address[1]}"
    problems = collections.defaultdict(list); headers = collections.defaultdict(dict); seen = {}
    with sync_playwright() as p:
        b = p.chromium.launch()
        for w in a.widths:
            pg = b.new_page(viewport={"width": w, "height": 900})
            for f in pages:
                pg.goto(f"{base}/{f}", wait_until="load")
                pg.evaluate("document.querySelectorAll('img[loading=lazy]').forEach(i=>i.loading='eager')")
                pg.wait_for_timeout(400)
                r = pg.evaluate(JS)
                if r["overflow"]: problems[f].append(f"{w}px: page is wider than the screen")
                if r["tall"]: problems[f].append(f"{w}px: tall (portrait) photos: {sorted(set(r['tall']))}")
                msg = f"broken images: {sorted(set(r['broken']))}"
                if r["broken"] and msg not in problems[f]: problems[f].append(msg)
                headers[w][f] = r["header"]
                if w == a.widths[0]:
                    dup = [s for s, n in collections.Counter(r["srcs"]).items() if n > 1]
                    if dup: problems[f].append(f"same photo used more than once: {dup}")
                    if r["noalt"]: problems[f].append(f"images without alt: {r['noalt']}")
                    if r["h1"] != 1: problems[f].append(f"{r['h1']} h1 headings (want exactly 1)")
                    if not r["desc"]: problems[f].append("no meta description")
                    for k in ("title", "desc"):
                        if r[k] and (k, r[k]) in seen: problems[f].append(f"same {k} as {seen[(k, r[k])]}")
                        seen[(k, r[k])] = f
                    bad = sorted({h for h in r["links"] if not page_exists(root, h)})
                    if bad: problems[f].append(f"links to missing pages: {bad}")
                if a.shots:
                    os.makedirs(a.shots, exist_ok=True)
                    pg.screenshot(path=os.path.join(a.shots, f"{f[:-5]}-{w}.png"), full_page=True)
            pg.close()
        b.close()
    httpd.shutdown()
    for f, msgs in text_scan(root, pages, a.allow).items():
        problems[f].extend(msgs)
    for w, hs in headers.items():
        vals = collections.Counter(v for v in hs.values() if v)
        if len(vals) > 1:
            common = vals.most_common(1)[0][0]
            for f, v in hs.items():
                # taller than the rest means it wrapped; a page with a simpler, shorter header is fine
                if v and v > common: problems[f].append(f"{w}px: header is {v}px tall, other pages {common}px (wrapping?)")
    print(f"Checked {len(pages)} pages at {a.widths}")
    for f in pages:
        for msg in problems.get(f, []):
            print(f"  {f}: {msg}")
    if not problems:
        print("  No problems found.")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
