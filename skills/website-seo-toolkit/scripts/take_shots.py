#!/usr/bin/env python3
"""Photograph parts of a page, for reports.

  python3 take_shots.py SITE_FOLDER jobs.json OUT_FOLDER

jobs.json is a list: [{"name":"hero","page":"/","selector":".hero h1","width":390,"height":520,"pad":24}]
"height" is how tall a slice to take, starting just above the element; leave it out
to take the element itself. "width" is the screen width (390 phone, 1280 computer).
"point" (optional selector) also prints where that element sits in the picture, as
the x and y that a numbered callout needs.
"""
import argparse, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from site_server import serve
from check_phone import LOAD

BOX = '''s=>{const l=[...document.querySelectorAll(s)],e=l.find(x=>x.offsetWidth)||l[0];if(!e)return null;const r=e.getBoundingClientRect();return [r.left+scrollX,r.top+scrollY,r.width,r.height]}'''


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('site'); ap.add_argument('jobs'); ap.add_argument('out'); o = ap.parse_args()
    try: from playwright.sync_api import sync_playwright
    except ImportError: sys.exit('Playwright is not installed: pip install playwright && playwright install chromium')
    os.makedirs(o.out, exist_ok=True); srv, base = serve(o.site); bad = 0
    with sync_playwright() as p:
        b = p.chromium.launch()
        for j in json.load(open(o.jobs)):
            w = j.get('width', 390)
            c = b.new_context(viewport={'width': w, 'height': 844 if w < 700 else 900}, device_scale_factor=2, is_mobile=w < 700, reduced_motion='reduce')
            c.route('**/*', lambda r: r.abort() if '/api/' in r.request.url else r.continue_())
            g = c.new_page(); g.goto(base + j['page'], wait_until='load'); g.evaluate(LOAD); g.wait_for_timeout(250)
            # Sticky headers and call bars would cover the part being photographed.
            g.add_style_tag(content='*{animation:none!important;transition:none!important}')
            g.evaluate('''()=>document.querySelectorAll('body *').forEach(e=>{const p=getComputedStyle(e).position;if(p=='fixed')e.style.display='none';if(p=='sticky')e.style.position='static'})''')
            r = g.evaluate(BOX, j['selector'])
            if not r: print('NOT FOUND', j['name'], j['page'], j['selector']); bad += 1; c.close(); continue
            pad = j.get('pad', 20); H = g.evaluate('document.documentElement.scrollHeight'); y = max(0, r[1] - pad)
            box = {'x': 0, 'y': y, 'width': w, 'height': min(j.get('height') or r[3] + 2 * pad, H - y)}
            f = os.path.join(o.out, j['name'] + '.png'); g.screenshot(path=f, clip=box, full_page=True)
            q = g.evaluate(BOX, j['point']) if j.get('point') else r
            print(f, f'{box["width"]:.0f}x{box["height"]:.0f}', 'callout x,y %:', round(min(94, max(6, 100 * (q[0] + q[2]) / w))) , round(min(94, max(6, 100 * (q[1] + q[3] / 2 - y) / box['height']))) if q else '')
            c.close()
        b.close()
    srv.shutdown(); sys.exit(bool(bad))


if __name__ == '__main__':
    main()
