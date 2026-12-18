#!/usr/bin/env python3
"""Check that the preview shows exactly the files that were sent.

  python3 check_preview.py SITE_FOLDER https://preview-address [--only about.html css/site.css]

Zarla adds a small badge to each page as it serves it, so that is ignored.
"""
import argparse, concurrent.futures as cf, hashlib, os, re, urllib.error, urllib.request

BADGE = re.compile(rb'<zarla-badge\b.*?</zarla-badge>', re.S)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('site'); ap.add_argument('preview'); ap.add_argument('--only', nargs='*'); o = ap.parse_args()
    files = o.only or [os.path.relpath(os.path.join(d, f), o.site).replace(os.sep, '/') for d, _, fs in os.walk(o.site) for f in fs]

    def one(rel):
        html = rel.lower().endswith(('.html', '.htm'))
        u = '/' + (re.sub(r'(^|/)index$', r'\1', rel.rsplit('.', 1)[0]) if html else rel)
        mine = open(os.path.join(o.site, rel), 'rb').read()
        try:
            q = urllib.request.Request(o.preview.rstrip('/') + u, headers={'User-Agent': 'Mozilla/5.0', 'Cache-Control': 'no-cache'})
            got = urllib.request.urlopen(q, timeout=60).read()
        except (urllib.error.URLError, OSError) as e:
            return rel, f'COULD NOT READ: {e}'
        if html: got, mine = BADGE.sub(b'', got).strip(), mine.strip()
        return rel, 'same' if hashlib.sha256(got).digest() == hashlib.sha256(mine).digest() else f'DIFFERENT ({len(mine)} sent, {len(got)} shown)'
    with cf.ThreadPoolExecutor(6) as ex: R = list(ex.map(one, sorted(files)))
    same = sum(v == 'same' for _, v in R); print(f'{same} of {len(R)} files match.')
    for r, v in R:
        if v != 'same': print('  ', r, v)


if __name__ == '__main__':
    main()
