#!/usr/bin/env python3
"""Check a folder of web pages before sending it to Zarla Engine.

  python3 check_site.py FOLDER            the finished website
  python3 check_site.py FOLDER --mockup   mockups for a client to choose from

Uses only Python's standard library and changes nothing. Exit code 1 means there is
something to fix. It can't see the design: still open the pages and look at them.
Zarla checks every version too, and its answer is the final word.
"""
import os, re, sys
from html.parser import HTMLParser
from urllib.parse import unquote

ALLOWED = set("html htm css js mjs json webmanifest map txt xml svg png jpg jpeg gif webp avif ico woff woff2 ttf otf pdf csv ics vcf mp4 webm glb".split())
TEXT = set("html htm css js mjs json webmanifest map txt xml svg csv ics vcf".split())
MB = 1024 * 1024
BAR_MARK = 'class="mkbar"'  # Zarla finds a mockup page by these exact characters
BAR_COUNT = re.compile(r'<span class="mkbar-count">(?:Option )?(\d{1,2}) of (\d{1,2})</span>')
NAME_FIELDS = {"name", "email", "full_name", "your-name", "first_name", "email_address"}


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids, self.links, self.files, self.forms = set(), [], [], []
        self.title, self.h1, self.desc, self.noindex, self.viewport = "", 0, "", False, False
        self.no_alt, self.bar, self.switcher, self.counting, self.canonical = [], False, False, False, False
        self._title, self._form, self._svg, self._titled = False, None, 0, False
        self.arrows, self.module, self.tokens = [], False, set()

    def handle_starttag(self, tag, attrs):
        a = {k: (v or "") for k, v in attrs}
        cls = a.get("class", "").split()
        if a.get("id"): self.ids.add(a["id"])
        if tag == "a" and a.get("name"): self.ids.add(a["name"])
        if tag == "a" and "href" in a: self.links.append(a["href"])
        if tag == "svg": self._svg += 1
        if tag == "title" and not self._svg and not self._titled: self._title = self._titled = True
        if tag == "h1": self.h1 += 1
        if tag == "meta":
            n = a.get("name", "").lower()
            if n == "description": self.desc = a.get("content", "").strip()
            if n == "robots" and "noindex" in a.get("content", "").lower(): self.noindex = True
            if n == "viewport": self.viewport = True
        if tag == "img" and "alt" not in a: self.no_alt.append(a.get("src", "?")[:60])
        if tag in ("img", "script", "source", "video", "iframe") and a.get("src"): self.files.append(a["src"])
        if tag == "script" and a.get("src", "").split("?")[0] == "/api/site.js":
            self.counting = True; self.tokens.add(a.get("data-site", ""))
            if a.get("type", "").lower() == "module": self.module = True
        if "mkbar-arr" in cls: self.arrows.append(("mkbar-next" in cls, "href" in a))
        if a.get("poster"): self.files.append(a["poster"])
        if a.get("srcset"): self.files += [p.split()[0] for p in a["srcset"].split(",") if p.strip()]
        rel = a.get("rel", "").lower()
        if tag == "link" and rel == "canonical": self.canonical = True
        if tag == "link" and a.get("href") and rel not in ("canonical", "preconnect", "dns-prefetch"): self.files.append(a["href"])
        if a.get("style"): self.files += css_files(a["style"])
        if "mkbar" in cls: self.bar = True
        if "mkbar-sw" in cls: self.switcher = True
        if tag == "form":
            self._form = {"action": a.get("action", ""), "method": a.get("method", "").lower(), "fields": {},
                          "multipart": "multipart" in a.get("enctype", "").lower(), "files": []}
            self.forms.append(self._form)
        if self._form is not None:
            if tag in ("input", "select", "textarea") and a.get("name"): self._form["fields"][a["name"]] = a.get("value", "")
            if tag == "input" and a.get("type", "").lower() == "file": self._form["files"].append(a.get("name", ""))
            if "multipart" in a.get("formenctype", "").lower(): self._form["multipart"] = True

    def handle_endtag(self, tag):
        if tag == "title": self._title = False
        if tag == "svg" and self._svg: self._svg -= 1
        if tag == "form": self._form = None

    def handle_data(self, data):
        if self._title: self.title += data


def css_files(css):
    return [u for u in re.findall(r"url\(\s*['\"]?([^'\")]+)", css) if not u.startswith(("data:", "#"))]


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    mockup = "--mockup" in sys.argv
    if len(args) != 1 or not os.path.isdir(args[0]):
        sys.exit(__doc__)
    root = args[0]
    fix, look = [], []
    paths = sorted(os.path.relpath(os.path.join(d, f), root).replace(os.sep, "/") for d, _, fs in os.walk(root) for f in fs)
    have, total, seen = set(paths), 0, {}

    for p in paths:
        ext, size = p.rsplit(".", 1)[-1].lower() if "." in p else "", os.path.getsize(os.path.join(root, p))
        parts, total = p.split("/"), total + size
        if any(s.startswith(".") or s == "__MACOSX" for s in parts):
            fix.append(f"{p}: a hidden file your computer made; delete it from the folder"); continue
        if ext not in ALLOWED: fix.append(f"{p}: this kind of file can't be sent")
        if re.search(r"[^A-Za-z0-9._/-]", p): fix.append(f"{p}: rename it using only letters, digits, dots, dashes and underscores")
        if ext in ("html", "htm") and p != p.lower(): fix.append(f"{p}: a page's name and its folders must be lower case")
        if ext in ("html", "htm") and "." in parts[-1].rsplit(".", 1)[0]: fix.append(f"{p}: a page's name can have only one dot (about.html, not v1.2.html)")
        if len(parts) > 1 and parts[0].lower() in ("api", "_img"): fix.append(f"{p}: no folder at the top may be named {parts[0]}; Zarla keeps that name for itself")
        if any(len(s) > 64 for s in parts) or len(p) > 193: fix.append(f"{p}: the name is too long (64 characters a name, about 190 for the whole path)")
        for i in range(1, len(parts) + 1):  # two names that differ only by capital letters
            key = "/".join(parts[:i])
            if seen.setdefault(key.lower(), key) != key: fix.append(f"{key} and {seen[key.lower()]}: two names that differ only by capital letters")
        if size > (3 if ext in TEXT else 10) * MB: fix.append(f"{p}: too large ({size / MB:.1f} MB)")
        elif ext in ("jpg", "jpeg", "png", "webp") and size > 0.8 * MB: look.append(f"{p}: {size / MB:.1f} MB photo, will load slowly on a phone")
    if len(paths) > 500: fix.append(f"{len(paths)} files; the most is 500")
    if total > 100 * MB: fix.append(f"{total / MB:.0f} MB in all; the most is 100 MB")
    elif total > 50 * MB: look.append(f"{total / MB:.0f} MB in all; the zip you send can be 50 MB at most")
    if "index.html" not in have: fix.append("index.html is missing from the top of the folder")

    pages, raws = {}, {}
    for p in paths:
        full = os.path.join(root, p)
        if p.endswith((".html", ".htm")):
            raw = open(full, encoding="utf-8", errors="replace").read()
            pg = Page(); pg.feed(raw)
            pg.files += css_files(" ".join(re.findall(r"<style[^>]*>(.*?)</style>", raw, re.S)))
            pages[p], raws[p] = pg, raw
            left = set(re.findall(r"\{\{[^}]{1,40}\}\}|lorem ipsum|\[YOUR [A-Z ]+\]", re.sub(r"<script.*?</script>", "", raw, flags=re.S), re.I))
            for x in sorted(left): fix.append(f"{p}: leftover placeholder {x}")
        if p.rsplit(".", 1)[-1].lower() in TEXT and "zarla-badge" in open(full, encoding="utf-8", errors="replace").read():
            fix.append(f"{p}: it names zarla-badge, the badge Zarla adds itself. Take it out. A page saved from the preview link carries it, so use the file from before it was sent")

    def resolve(page, url):
        url = unquote(url.split("?")[0].split("#")[0])
        base = "" if url.startswith("/") else os.path.dirname(page)
        q = os.path.normpath(os.path.join(base, url.lstrip("/"))).replace(os.sep, "/")
        return "" if q == "." else q

    def find_page(q):
        for c in ([q or "index.html"] if q in have or not q else [q + ".html", q + "/index.html"]):
            if c in have: return c

    sheets = [(p, css_files(open(os.path.join(root, p), encoding="utf-8", errors="replace").read())) for p in paths if p.endswith(".css")]
    for p, files in [(p, g.files) for p, g in pages.items()] + sheets:
        for u in dict.fromkeys(files):
            if u.startswith("data:") or u.startswith("/api/"): continue
            if re.match(r"(https?:)?//", u): look.append(f"{p}: loads from another website: {u[:80]}")
            elif resolve(p, u) not in have: fix.append(f"{p}: missing file {u}")
    titles, thanks = {}, set()
    for p, g in pages.items():
        for u in dict.fromkeys(g.links):
            if u.strip() in ("", "#") or u.strip().lower().startswith("javascript:"): look.append(f"{p}: a link goes nowhere ({u[:40] or 'empty'})"); continue
            if re.match(r"//|[A-Za-z][A-Za-z0-9+.-]*:", u): continue  # another website, or tel:, mailto:, whatsapp: and the like
            if u.startswith("?"): continue  # the same page
            target = p if u.startswith("#") else find_page(resolve(p, u))
            if not target:
                if resolve(p, u) not in have: fix.append(f"{p}: broken link {u}")
            elif "#" in u and target in pages and (h := unquote(u.split("#", 1)[1])) and h != "top" and h not in pages[target].ids: fix.append(f"{p}: {u} points to a section that isn't there")
        if not g.title.strip(): fix.append(f"{p}: no page title")
        titles.setdefault(" ".join(g.title.split()), []).append(p)
        if not g.viewport: fix.append(f"{p}: no viewport line, so it won't fit a phone")
        if g.h1 != 1: look.append(f"{p}: {g.h1} main headings (h1); one is best")
        if g.no_alt: look.append(f"{p}: {len(g.no_alt)} pictures with no alt text, first: {g.no_alt[0]}")
        if mockup:
            if not g.bar: fix.append(f"{p}: no mockup bar, so the client can't comment, choose or approve")
            elif BAR_MARK not in raws[p]: fix.append(f"{p}: write the bar's class exactly as Zarla gives it ({BAR_MARK}); written another way, Zarla doesn't see a mockup and the client gets no Comment button")
            elif not re.search(r'<body[^>]*>\s*<div class="mkbar"', raws[p]): fix.append(f"{p}: put the bar first inside the body, before anything else")
            if g.bar and not re.search(r"\.mkbar\s*\{", raws[p]): fix.append(f"{p}: the bar's css isn't on the page; put it in the head as Zarla gives it")
            if g.bar and '<strong class="mkbar-word">MOCKUP</strong>' not in raws[p]: fix.append(f"{p}: keep the word MOCKUP on the bar as Zarla gives it, with no brand name")
            if g.bar and len(pages) == 1 and g.switcher: fix.append(f"{p}: only one design, so take the switcher out of the bar")
            if any(f["action"] for f in g.forms): fix.append(f"{p}: the form is connected; leave that for the finished site")
            if g.counting: fix.append(f"{p}: Zarla's visit-counting line is on a mockup; leave that for the finished site")
        else:
            if g.bar: fix.append(f"{p}: the mockup bar is still on it")
            if not g.desc and not g.noindex: fix.append(f"{p}: no description")
            if g.canonical: look.append(f"{p}: it has a canonical link; Zarla asks for none, because the site's web address isn't settled yet")
            if g.module: fix.append(f"{p}: the visit-counting line has type=module on it; written that way it counts nothing")
            if "aggregateRating" in raws[p]: look.append(f"{p}: its structured data carries ratings; Zarla asks for none")
            for f in g.forms:
                if f["action"] != "/api/leads": look.append(f"{p}: a form isn't sent to Zarla (action: {f['action'] or 'none'})"); continue
                if f["method"] != "post": fix.append(f"{p}: the form's method must be post")
                for n in ("public_token", "source_page", "visitor_id"):
                    if n not in f["fields"]: fix.append(f"{p}: the form is missing its hidden field {n}")
                token = f["fields"].get("public_token")
                if token is not None and not re.fullmatch(r"[0-9a-f]{18}", token): fix.append(f"{p}: the form's public_token isn't a site's token; copy the form code from get_site_status, which has this site's token in it")
                names = set(f["fields"])
                if not NAME_FIELDS & names: fix.append(f"{p}: the form needs a field named name or email")
                elif not {"name", "email"} & names: look.append(f"{p}: the form has no field named plainly name or email; Zarla reads those names best")
                if token: g.tokens.add(token)
                odd = sorted(n for n in names if n.startswith("_") or n == "site_id")
                if odd: fix.append(f"{p}: rename the form's field {', '.join(odd)}; Zarla can drop a message that carries a field named site_id or starting with an underscore")
                if f["multipart"] and f["files"]: fix.append(f"{p}: the form has a multipart enctype and a file box; take the enctype off, or Zarla sends the version back")
                if len(f["files"]) > 1 or f["files"][:1] not in ([], ["photos"]): look.append(f"{p}: Zarla keeps photos from one file box named photos and from no other")
                served = "/" + re.sub(r"(^|/)index$", "", p.rsplit(".", 1)[0]).rstrip("/")
                if f["fields"].get("source_page") not in (None, served, "/" + p): look.append(f"{p}: the form's source_page is {f['fields']['source_page'][:40]}, but this page is {served}")
                if "form_name" not in names: look.append(f"{p}: the form has no hidden form_name field, so the client can't tell this form's messages from another's")
                ty = f["fields"].get("thank_you_page")
                if not ty: look.append(f"{p}: the form names no thank-you page"); continue
                if not re.fullmatch(r"/[a-z0-9._/-]+", ty) or "//" in ty: fix.append(f"{p}: thank_you_page must be a path that starts with a slash, in lower case, such as /thank-you.html (it is {ty[:40]})"); continue
                tp = find_page(resolve("index.html", ty))
                if not tp: fix.append(f"{p}: the thank-you page {ty} isn't in the folder"); continue
                thanks.add(tp)
                if ty.lstrip("/") != tp: look.append(f"{p}: write thank_you_page with the file's own name (/{tp})")
                if tp in pages and not pages[tp].noindex: look.append(f"{tp}: the thank-you page isn't kept out of search (it needs a robots noindex line)")
    for t, ps in titles.items():
        if t and len(ps) > 1: fix.append(f"same title on {', '.join(ps)}")

    if mockup:  # the count on each bar is how Zarla knows which option a page is
        opts = {p: (int(m[1]), int(m[2])) for p in pages if (m := BAR_COUNT.search(raws[p]))}
        for p, g in pages.items():
            if g.switcher and p not in opts: fix.append(f"{p}: write the bar's count exactly as Zarla gives it, such as 2 of {max(len(pages), 2)}")
        for p, (n, of) in opts.items():
            if of != len(opts) or not 1 <= n <= of: fix.append(f"{p}: its bar says {n} of {of}, but {len(opts)} pages carry a count")
            for nxt, href in pages[p].arrows:
                if href and ((n == 1 and not nxt) or (n == of and nxt)): fix.append(f"{p}: take the link off the bar's {'next' if nxt else 'back'} arrow; there is no option {'after' if nxt else 'before'} this one")
        byn = {}
        for p, (n, _) in opts.items(): byn.setdefault(n, []).append(p)
        for n, ps in sorted(byn.items()):
            if len(ps) > 1: fix.append(f"{', '.join(ps)}: these bars all say option {n}")
        if opts and opts.get("index.html", (1,))[0] != 1: fix.append("index.html: the first option (1) should be index.html")
    else:
        missing = [p for p, g in pages.items() if not g.counting]
        if pages and len(missing) == len(pages): look.append("no page has Zarla's visit-counting line, so Zarla counts no visits, and a form's messages aren't counted as leads in its Analytics (it is in get_site_status, under site_services)")
        elif missing: look.append(f"no visit-counting line on {', '.join(missing)}")
        tokens = sorted({t for g in pages.values() for t in g.tokens})
        if any(not re.fullmatch(r"[0-9a-f]{18}", t) for t in tokens) or len(tokens) > 1:
            fix.append("the forms and visit-counting lines must all carry this one site's token, copied from get_site_status; found: " + ", ".join(t[:24] or "none" for t in tokens))
        for p, g in pages.items():
            if g.noindex and p not in thanks: look.append(f"{p}: it is kept out of search (a robots noindex line); that is meant for the thank-you page only")
        for f in ("sitemap.xml", "robots.txt"):
            if f in have: look.append(f"{f}: Zarla makes its own when the site goes live; leave this out unless the designer asked for it")

    print(f"{len(pages)} pages, {len(paths)} files, {total / MB:.1f} MB, checked as {'mockups' if mockup else 'the finished site'}")
    for name, items in (("Fix before sending", fix), ("Worth a look", look)):
        if items: print(f"\n{name}:"); print("\n".join(f"- {x}" for x in dict.fromkeys(items)))
    if not fix: print("\nNothing to fix. Now open the pages and look at them.")
    sys.exit(1 if fix else 0)


if __name__ == "__main__":
    main()
