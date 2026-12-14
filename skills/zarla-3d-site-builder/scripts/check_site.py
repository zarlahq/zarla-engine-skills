#!/usr/bin/env python3
"""Check a finished site folder against Zarla's upload rules, Zarla's search notes and this skill's
3D rules, then zip it with index.html at the top.

Usage:
  python3 check_site.py SITE_FOLDER [--zip OUT.zip]

ERROR lines must be fixed before sending to Zarla (the zip is only written when there are none).
WARNING lines are worth fixing, or explaining to the person.
The limits below are Zarla's rules as written when this skill was made; Zarla's own check at
finalize_site_upload is the final word and says exactly what to fix.
"""
import argparse, json, os, re, sys, zipfile
from html.parser import HTMLParser
try:
    from PIL import Image
except ImportError:          # the shape check is skipped without Pillow
    Image = None

FILE_MAX, TEXT_MAX, ZIP_MAX, UNPACKED_MAX, MAX_FILES = 10 << 20, 3 << 20, 50 << 20, 100 << 20, 500
ALLOWED_EXT = set("html htm css js mjs json webmanifest map txt xml svg png jpg jpeg gif webp avif ico woff woff2 ttf otf pdf csv ics vcf mp4 webm glb".split())
TEXT_EXT = set("html htm css js mjs json webmanifest map txt xml svg csv".split())
STORED_EXT = set("webp jpg jpeg png gif avif woff2 woff mp4 webm glb pdf".split())   # already compressed
TEST_HOSTS = ("viewsitepreview.com", "websitelive.com")
# Placeholders from assets/starter: every one is written [[like this]], plus the token stand-in
PLACEHOLDER_RE = re.compile(r"\[\[[^\]]{1,300}\]\]")
TOKEN_STANDIN = "SITE_TOKEN"


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tags, self.text, self.ld = [], [], []
        self.h1 = 0
        self.title = ""
        self._skip = self._title = self._ld = False

    def handle_starttag(self, tag, attrs):
        a = {k: (v or "") for k, v in attrs}
        self.tags.append((tag, a))
        if tag == "h1": self.h1 += 1
        if tag == "title": self._title = True
        if tag in ("script", "style", "template"):
            self._skip = True
            self._ld = tag == "script" and a.get("type", "").lower() == "application/ld+json"

    def handle_endtag(self, tag):
        if tag == "title": self._title = False
        if tag in ("script", "style", "template"): self._skip = self._ld = False

    def handle_data(self, d):
        if self._title: self.title += d
        if self._ld: self.ld.append(d)
        elif not self._skip and d.strip(): self.text.append(d.strip())


def local_target(page, ref):
    """Site-relative path a reference points at, or None for outside links, anchors and Zarla's /api/."""
    if not ref or re.match(r"([a-z][a-z0-9+.-]*:|//|#)", ref, re.I):
        return None
    path = ref.split("#")[0].split("?")[0]
    if not path or path.startswith("/api/"):
        return None
    if path.startswith("/"):
        p = path.lstrip("/")
    else:
        p = os.path.normpath(os.path.join(os.path.dirname(page), path)).replace(os.sep, "/")
    if p in ("", "."): p = "index.html"
    if p.endswith("/"): p += "index.html"
    return p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("site")
    ap.add_argument("--zip")
    a = ap.parse_args()
    root = os.path.abspath(a.site)
    if not os.path.isdir(root):
        sys.exit("no such folder: %s" % a.site)
    errors, warns = [], []

    files = []
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if not d.startswith(".") and d != "__pycache__"]
        for f in fns:
            if not f.startswith("."):
                files.append(os.path.relpath(os.path.join(dp, f), root).replace(os.sep, "/"))
    files.sort()
    fileset = set(files)

    # ---- Zarla's upload rules ----
    if "index.html" not in fileset:
        errors.append("no index.html at the top of the site folder")
    if len(files) > MAX_FILES:
        errors.append("%d files; Zarla takes at most %d. Re-pack films with fewer --frames" % (len(files), MAX_FILES))
    total = 0
    for f in files:
        size = os.path.getsize(os.path.join(root, f)); total += size
        name = f.rsplit("/", 1)[-1]
        ext = name.rsplit(".", 1)[-1].lower() if "." in name else ""
        if size > FILE_MAX: errors.append("%s is %.1f MB; Zarla takes at most 10 MB a file" % (f, size / 1048576))
        if ext in TEXT_EXT and size > TEXT_MAX: errors.append("%s is over 3 MB, Zarla's limit for a text file" % f)
        if ext not in ALLOWED_EXT: errors.append("%s: Zarla does not take .%s files" % (f, ext or "(no ending)"))
        if not re.fullmatch(r"[a-z0-9._/-]+", f): errors.append("%s: names must be lower-case letters, digits, dots, dashes and underscores" % f)
        if any(len(part) > 64 for part in f.split("/")) or len(f) > 200: errors.append("%s: a name over 64 characters or a path over 200" % f)
        if "/" in f and f.split("/")[0] in ("api", "_img"): errors.append("%s: no top-level folder may be named api or _img" % f)
        if ext in ("html", "htm") and name.count(".") > 1: errors.append("%s: a page's name may have one dot only (about.html, not v1.2.html)" % f)
    if total > UNPACKED_MAX:
        errors.append("site is %.0f MB unpacked; Zarla takes at most 100 MB" % (total / 1048576))
    for f in ("robots.txt", "sitemap.xml"):
        if f in fileset:
            warns.append("%s: Zarla adds its own when the site goes live; delete this one unless the person asked for it" % f)

    # ---- every text file ----
    for f in files:
        if f.rsplit(".", 1)[-1] not in TEXT_EXT: continue
        s = open(os.path.join(root, f), encoding="utf-8", errors="replace").read()
        for h in TEST_HOSTS:
            if h in s: errors.append("%s contains a Zarla test address (%s); never write one into the files" % (f, h))
        if "zarla-badge" in s: errors.append("%s mentions zarla-badge; Zarla adds the badge itself and turns such versions away" % f)
        if TOKEN_STANDIN in s:
            errors.append("%s still has SITE_TOKEN; use the exact recipes from Zarla, which carry the site's own token" % f)
        if f.endswith((".html", ".htm")):
            left = PLACEHOLDER_RE.findall(s)
            if left:
                shown = "; ".join(dict.fromkeys(x[2:-2][:50] for x in left))
                errors.append("%s still has %d starter placeholder(s): %s" % (f, len(left), shown[:400]))
        if re.search(r"fonts\.googleapis|fonts\.gstatic|use\.typekit|fonts\.bunny", s):
            warns.append("%s loads fonts from another website; save the font files into the site" % f)

    # ---- films ----
    film_names = set()
    if "js/films.js" in fileset:
        m = re.search(r"window\.SCROLL_FILMS\s*=\s*(\{.*\})\s*;?\s*$", open(os.path.join(root, "js/films.js")).read(), re.S)
        films = json.loads(m.group(1)) if m else {}
        film_names = set(films)
        for name, film in films.items():
            for mode in ("desktop", "mobile"):
                if mode not in film: continue
                for n in film[mode]["sheets"] + [film[mode]["poster"], film[mode]["low"]["file"]]:
                    if "media/" + n not in fileset: errors.append("film '%s' (%s) is missing media/%s" % (name, mode, n))

    # ---- pages ----
    pages = [f for f in files if f.endswith((".html", ".htm"))]
    parsed, raw_html = {}, {}
    for f in pages:
        raw_html[f] = open(os.path.join(root, f), encoding="utf-8", errors="replace").read()
        p = Page(); p.feed(raw_html[f]); parsed[f] = p
    thanks = set()
    for f, p in parsed.items():
        for t, at in p.tags:
            if t == "input" and at.get("name") == "thank_you_page":
                thanks.add(at.get("value", "").lstrip("/"))

    tokens = set()
    for f, p in parsed.items():
        tags = p.tags
        is_thanks = f in thanks
        robots = [at for t, at in tags if t == "meta" and at.get("name", "").lower() == "robots"]
        visit = [at for t, at in tags if t == "script" and at.get("src") == "/api/site.js"]
        if not any(t == "meta" and at.get("name") == "viewport" for t, at in tags):
            errors.append("%s: no viewport line, so it will not fit a phone" % f)
        if not p.title.strip(): errors.append("%s: no <title>" % f)
        if not any(t == "meta" and at.get("name") == "description" and at.get("content", "").strip() for t, at in tags):
            warns.append("%s: no meta description" % f)
        if p.h1 != 1: warns.append("%s: %d <h1> headings; give each page exactly one" % (f, p.h1))
        if not is_thanks and len(" ".join(p.text)) < 300:
            warns.append("%s: very little real text; search engines and AI assistants read text, not film frames" % f)
        if not visit:
            warns.append("%s: no visit-counting line in <head>, so Zarla Analytics won't count this page" % f)
        for at in visit:
            tokens.add(at.get("data-site", ""))
            if at.get("type", "").lower() == "module": errors.append("%s: the visit-counting line must not be type=module" % f)
        if is_thanks and not any("noindex" in at.get("content", "").lower() for at in robots):
            warns.append("%s: the thank-you page needs <meta name=\"robots\" content=\"noindex\">" % f)
        if robots and not is_thanks:
            warns.append("%s: has a robots line; only the thank-you page should, unless the person asked" % f)
        if any(t == "link" and "canonical" in at.get("rel", "").lower() for t, at in tags):
            warns.append("%s: canonical link; Zarla's notes say to leave it out (the live address isn't known yet)" % f)

        # references to files that are missing, or to other websites
        for t, at in tags:
            refs = []
            if t in ("script", "img", "source", "iframe", "video", "audio", "embed"):
                refs.append(at.get("src", ""))
            if t in ("img", "source"):
                refs += [s.strip().split(" ")[0] for s in at.get("srcset", "").split(",") if s.strip()]
            if t == "link":
                refs.append(at.get("href", ""))
            if t == "a":
                refs.append(at.get("href", ""))
            if t == "meta" and at.get("property", "") in ("og:image", "twitter:image"):
                refs.append(at.get("content", ""))
            if t == "video":
                refs.append(at.get("poster", ""))
            for r in refs:
                if t != "a" and re.match(r"(https?:)?//", r or ""):
                    if not (t == "link" and at.get("rel", "").lower() in ("preconnect", "dns-prefetch")):
                        warns.append("%s: loads %s from another website; save it into the site" % (f, r))
                    continue
                tgt = local_target(f, r)
                if tgt and tgt not in fileset and tgt + ".html" not in fileset and tgt + "/index.html" not in fileset:
                    errors.append("%s: points at %s, which is not in the site's files" % (f, r))
            if t == "img" and at.get("width", "").isdigit() and at.get("height", "").isdigit():
                tgt = local_target(f, at.get("src", ""))
                if tgt in fileset and Image is not None:
                    try:
                        iw, ih = Image.open(os.path.join(root, tgt)).size
                        if abs(int(at["width"]) / max(int(at["height"]), 1) - iw / ih) > 0.03 * (iw / ih):
                            warns.append("%s: <img %s> says %sx%s but the file is %dx%d; match the shape so the page doesn't jump" % (f, at.get("src"), at["width"], at["height"], iw, ih))
                    except Exception:
                        pass
            if t == "img":
                if "alt" not in at: warns.append("%s: <img %s> has no alt text" % (f, at.get("src", "?")))
                if not (at.get("width") and at.get("height")): warns.append("%s: <img %s> has no width and height" % (f, at.get("src", "?")))
        film_secs = [at["data-film"] for t, at in tags if t in ("section", "div") and "data-film" in at]
        for name in film_secs:
            if name not in film_names:
                errors.append("%s: a section uses data-film=\"%s\" but js/films.js has no film by that name (pack it with pack_frames.py)" % (f, name))
        if film_secs:
            srcs = [at.get("src", "").split("?")[0] for t, at in tags if t == "script"]
            for need in ("films.js", "scroll-film.js"):
                if not any(s.endswith(need) for s in srcs):
                    errors.append("%s: has film sections but doesn't load js/%s" % (f, need))
            if raw_html[f].count("<canvas") < len(film_secs):
                errors.append("%s: every film section needs its own <canvas>" % f)

        # Zarla's form recipe
        forms = [at for t, at in tags if t == "form"]
        fields = [at for t, at in tags if t in ("input", "textarea", "select", "button")]
        names = [i.get("name", "") for i in fields]
        for fm in forms:
            if fm.get("action") != "/api/leads" or fm.get("method", "").lower() != "post":
                warns.append("%s: a form does not post to /api/leads; its enquiries won't reach Zarla Contacts" % f)
        if forms:
            for need in ("public_token", "source_page", "visitor_id"):
                if need not in names: errors.append("%s: the form is missing Zarla's hidden %s field" % (f, need))
            if not set(names) & {"name", "email", "full_name", "your-name", "first_name", "email_address"}:
                errors.append("%s: the form needs a field named name or email; Zarla refuses sends with neither" % f)
            for i in fields:
                n = i.get("name", "")
                if i.get("type", "").lower() == "file": errors.append("%s: a file input; Zarla keeps no files and large sends fail whole" % f)
                if n.startswith("_") or n == "site_id": errors.append("%s: the field name %s can make Zarla drop or refuse the send" % (f, n))
                if n == "public_token": tokens.add(i.get("value", ""))
                if n == "source_page" and i.get("value", "") and not i.get("value", "").startswith("/"):
                    warns.append("%s: source_page should be the page's path, such as / or /contact.html" % f)
                if n == "thank_you_page":
                    v = i.get("value", "")
                    if not re.fullmatch(r"/[a-z0-9._/-]+", v):
                        errors.append("%s: thank_you_page must be a path like /thank-you.html (got %r)" % (f, v))
                    elif v.lstrip("/") not in fileset:
                        errors.append("%s: thank_you_page names %s, which is not in the site" % (f, v))
            if "thank_you_page" not in names:
                warns.append("%s: the form names no thank-you page; visitors will see Zarla's plain Thanks page" % f)

        # structured data
        for blob in p.ld:
            if re.search(r'"(aggregateRating|review|reviews|ratingValue)"', blob):
                errors.append("%s: structured data has ratings or reviews; Zarla's notes say to leave them out" % f)
            if re.search(r'"url"\s*:', blob):
                warns.append("%s: structured data has a url; leave the site's address out while it isn't known" % f)
            try:
                json.loads(blob)
            except ValueError:
                errors.append("%s: the structured data (JSON-LD) is not valid JSON" % f)

    tokens.discard("")
    if len(tokens) > 1:
        errors.append("pages use different Zarla tokens %s; every page needs this site's own token" % sorted(tokens))

    zipped = None
    if a.zip and not errors:
        with zipfile.ZipFile(a.zip, "w", zipfile.ZIP_DEFLATED) as z:
            for f in files:
                stored = f.rsplit(".", 1)[-1].lower() in STORED_EXT
                z.write(os.path.join(root, f), f, compress_type=zipfile.ZIP_STORED if stored else zipfile.ZIP_DEFLATED)
        zipped = os.path.getsize(a.zip)
        if zipped > ZIP_MAX:
            errors.append("the zip is %.1f MB; Zarla takes at most 50 MB. Re-pack films smaller" % (zipped / 1048576))
            os.remove(a.zip)

    print("site: %d files, %d pages, %.1f MB%s" % (len(files), len(pages), total / 1048576,
          "" if zipped is None else "; zip %.1f MB at %s" % (zipped / 1048576, a.zip)))
    for e in dict.fromkeys(errors): print("ERROR   " + e)
    for w in dict.fromkeys(warns): print("WARNING " + w)
    if not errors and not warns: print("All checks passed.")
    if a.zip and errors and zipped is None: print("No zip written: fix the errors first.")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
