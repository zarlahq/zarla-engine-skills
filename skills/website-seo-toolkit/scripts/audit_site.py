#!/usr/bin/env python3
"""Crawl a folder of static site files and report technical SEO findings.

  python3 audit_site.py SITE_FOLDER [--json findings.json] [--name "Business Name"]

Reads titles, descriptions, headings, structured data, internal links, alt text,
sharing tags and file sizes. Changes nothing. Standard library only.
A finding is a lead to look at on the page, not a verdict: see references/tools.md.
"""
import argparse, collections, json, os, re, sys
from html.parser import HTMLParser
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from site_server import find_file, pages

VOID = set('area base br col embed hr img input link meta source track wbr'.split())
norm = lambda x: re.sub(r'\s+', ' ', x or '').strip()


class Page(HTMLParser):
    def __init__(s, src):
        super().__init__(convert_charrefs=True)
        s.els, s.stack = [], []
        s.feed(src)

    def handle_starttag(s, t, a, close=False):
        e = {'tag': t, 'a': {k: v or '' for k, v in a}, 'text': '', 'up': [q['tag'] for q in s.stack]}
        s.els.append(e)
        if t not in VOID and not close:
            s.stack.append(e)

    def handle_startendtag(s, t, a):
        s.handle_starttag(t, a, close=True)

    def handle_endtag(s, t):
        for i in range(len(s.stack) - 1, -1, -1):
            if s.stack[i]['tag'] == t:
                del s.stack[i:]
                break

    def handle_data(s, d):
        # Text inside a script or style belongs to that tag alone: it is not words on the page.
        raw = next((e for e in s.stack if e['tag'] in ('script', 'style')), None)
        for e in ([raw] if raw else s.stack):
            e['text'] += d

    def all(s, *tags):
        return [e for e in s.els if e['tag'] in tags]

    def meta(s, key, val):
        return [m['a'].get('content', '') for m in s.all('meta') if m['a'].get(key, '').lower() == val]


def resolve(page_addr, page_file, root, href):
    """Local link -> (file or None, fragment)."""
    path, _, frag = href.partition('#')
    path = path.split('?')[0]
    if not path:
        return page_file, frag
    if not path.startswith('/'):
        d = os.path.relpath(os.path.dirname(page_file), root).replace(os.sep, '/')
        path = os.path.normpath('/' + ('' if d == '.' else d + '/') + path)
    return find_file(root, path), frag


def ld_types(j):
    for x in (j if isinstance(j, list) else j.get('@graph', [j]) if isinstance(j, dict) else []):
        if isinstance(x, dict):
            t = x.get('@type', '')
            yield from ((v, x) for v in (t if isinstance(t, list) else [t]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('site'); ap.add_argument('--json'); ap.add_argument('--name', default='')
    o = ap.parse_args()
    root = os.path.realpath(o.site)
    P = [(a, f, Page(open(f, encoding='utf-8', errors='replace').read())) for a, f in pages(root)]
    if not P or P[0][0] != '/':
        sys.exit('No index.html at the top of that folder. Point this at the folder that holds index.html.')
    F, ok, inbound = [], [], collections.defaultdict(set)
    add = lambda level, what, where, detail='': F.append({'level': level, 'what': what, 'page': where, 'detail': detail})
    titles, descs, table, types, noindex = {}, {}, [], collections.defaultdict(list), set()

    for a, f, p in P:
        hidden = any('noindex' in r.lower() for r in p.meta('name', 'robots'))
        if hidden: noindex.add(a)
        t = [norm(e['text']) for e in p.all('title') if 'svg' not in e['up']]
        d = [norm(x) for x in p.meta('name', 'description')]
        h = [(int(e['tag'][1]), norm(e['text'])) for e in p.els if re.fullmatch('h[1-6]', e['tag'])]
        h1 = [x for l, x in h if l == 1]
        table.append({'page': a, 'title': t[0] if t else None, 'title_length': len(t[0]) if t else 0,
                      'description': d[0] if d else None, 'description_length': len(d[0]) if d else 0, 'h1': h1, 'noindex': hidden})
        if not hidden:
            if not t or not t[0]: add('fix', 'No search title', a)
            else:
                titles.setdefault(t[0], []).append(a)
                if len(t[0]) > 60: add('improve', 'Search title may be cut off', a, f'{len(t[0])} characters: {t[0]}')
            if not d or not d[0]: add('fix', 'No search description', a)
            else:
                descs.setdefault(d[0], []).append(a)
                if len(d[0]) > 160: add('improve', 'Search description may be cut off', a, f'{len(d[0])} characters')
            if len(h1) != 1: add('fix', 'Should have one main heading (h1)', a, f'{len(h1)} found')
            for x, y in zip(h, h[1:]):
                if y[0] > x[0] + 1: add('improve', 'Heading level skipped', a, f'h{x[0]} "{x[1][:40]}" then h{y[0]} "{y[1][:40]}"')
            if not any(m.startswith('og:') for m in (e['a'].get('property', '') for e in p.all('meta'))):
                add('improve', 'No sharing title or picture (Open Graph)', a)
        if not p.meta('name', 'viewport'): add('fix', 'Missing the line that makes the page fit a phone', a)
        if not p.all('html') or not p.all('html')[0]['a'].get('lang'): add('improve', 'Page language not set', a)

        ids = collections.Counter(e['a']['id'] for e in p.els if e['a'].get('id'))
        for i, n in ids.items():
            if n > 1: add('improve', 'Same id used twice', a, i)
        for s in p.all('script'):
            if s['a'].get('type') != 'application/ld+json': continue
            try: j = json.loads(s['text'])
            except ValueError as e: add('fix', 'Structured data is broken', a, str(e)); continue
            seen = norm(' '.join(e['text'] for e in p.all('body')))
            for ty, x in ld_types(j):
                types[ty].append(a)
                if ty == 'FAQPage':
                    for q in x.get('mainEntity', []) if isinstance(x.get('mainEntity'), list) else []:
                        ans = norm(re.sub('<[^>]+>', '', (q.get('acceptedAnswer') or {}).get('text', '')))
                        for w in (norm(q.get('name')), ans):
                            if w and w not in seen: add('fix', 'FAQ structured data differs from the page', a, w[:90])

        for e in p.all('img'):
            s = e['a'].get('src', '')
            if 'alt' not in e['a']: add('fix', 'Picture has no alt text', a, s)
            elif len(e['a']['alt']) > 125: add('improve', 'Alt text is very long', a, s)
            if not e['a'].get('width') or not e['a'].get('height'): add('improve', 'Picture has no width and height (page can jump)', a, s)
        for e in p.all('img', 'script', 'link', 'source', 'video'):
            for k in ('src', 'href', 'poster'):
                u = e['a'].get(k, '')
                if not u or re.match(r'[a-z][a-z0-9+.-]*:|//|#', u, re.I) or u.startswith('/api/'): continue
                if e['tag'] == 'link' and e['a'].get('rel') in ('canonical', 'alternate'): continue
                if not resolve(a, f, root, u)[0]: add('fix', 'File is missing', a, u)
        for e in p.all('a'):
            u = e['a'].get('href')
            if u is None or re.match(r'[a-z][a-z0-9+.-]*:|//', u, re.I): continue
            t2, frag = resolve(a, f, root, u)
            if not t2: add('fix', 'Broken link', a, f'{norm(e["text"])[:40]} -> {u}'); continue
            q = next((x for x in P if x[1] == t2), None)
            if q:
                if frag and frag != 'top' and not any(x['a'].get('id') == frag or x['a'].get('name') == frag for x in q[2].els):
                    add('fix', 'Link jumps to a part that is not there', a, u)
                if q[0] != a: inbound[q[0]].add((a, 'menu or footer' if set(e['up']) & {'nav', 'header', 'footer'} else 'body'))
            inner = p.els[p.els.index(e) + 1:][:4]
            if not norm(e['text']) and not e['a'].get('aria-label') and not any(x['a'].get('alt') or x['a'].get('aria-label') for x in inner):
                add('improve', 'Link has no words', a, u)

    for lab, m in (('title', titles), ('description', descs)):
        for k, v in m.items():
            if len(v) > 1: add('fix', f'Same search {lab} on several pages', ', '.join(v), k)
    for a, f, p in P:
        if a == '/' or a in noindex: continue
        if not inbound[a]: add('fix', 'No other page links here', a)
        elif not any(k == 'body' for _, k in inbound[a]): add('improve', 'Only the menu or footer links here', a)
    local = [t for t in types if t and t not in ('FAQPage', 'Service', 'BreadcrumbList', 'WebSite', 'WebPage', 'Organization', 'OfferCatalog', 'Article')]
    if not local and 'Organization' not in types: add('fix', 'Business details missing from structured data', '/')
    if local:
        x = [x for _, _, p in P for s in p.all('script') if s['a'].get('type') == 'application/ld+json'
             for x in _safe(s['text']) if x.get('@type') in local]
        for k, lab in (('telephone', 'phone number'), ('openingHours', 'opening hours')):
            if x and not any(k in b or k + 'Specification' in b for b in x): add('improve', f'Structured data has no {lab}', '/')
    for d, _, fs in os.walk(root):
        for n in fs:
            s = os.path.getsize(os.path.join(d, n)); rel = '/' + os.path.relpath(os.path.join(d, n), root)
            if n.lower().endswith(('.jpg', '.jpeg', '.png', '.webp', '.gif', '.avif')) and s > 400e3: add('improve', 'Large picture', rel, f'{s/1e3:.0f} KB')
            if n.lower().endswith(('.mp4', '.webm')) and s > 2.5e6: add('improve', 'Large video', rel, f'{s/1e6:.1f} MB')

    whats = {x['what'] for x in F}
    for w, g in (('Broken link', 'No broken internal links'), ('Picture has no alt text', 'Every picture has alt text'),
                 ('Should have one main heading (h1)', 'One main heading on every page'), ('No search title', 'Every page has a search title'),
                 ('No search description', 'Every page has a search description'), ('Same search title on several pages', 'No repeated search titles'),
                 ('Structured data is broken', 'Structured data reads correctly') if types else ('', ''), ('No other page links here', 'Every page is linked from another')):
        if g and w not in whats: ok.append(g)
    links = {a: {'menu or footer': sorted({s for s, k in inbound[a] if k != 'body'}), 'body': sorted({s for s, k in inbound[a] if k == 'body'})} for a, _, _ in P}
    res = {'site': root, 'pages': table, 'findings': F, 'passed': ok, 'structured_data': types, 'links_in': links}
    if o.json: json.dump(res, open(o.json, 'w'), indent=1, ensure_ascii=False)
    print(f'{len(P)} pages. {sum(x["level"]=="fix" for x in F)} to fix, {sum(x["level"]=="improve" for x in F)} to improve.\n')
    for lv in ('fix', 'improve'):
        g = collections.defaultdict(list)
        for x in F:
            if x['level'] == lv: g[x['what']].append(x)
        for w, L in sorted(g.items(), key=lambda t: -len(t[1])):
            print(f'[{lv}] {w} ({len(L)})')
            for x in L[:8]: print('    ', x['page'], '|', x['detail'][:150])
            if len(L) > 8: print(f'     ... {len(L)-8} more in --json')
    print('\nMain headings (read each one: do the words run together, and does it name the service?):')
    for x in table: print('  ', x['page'], '|', ' / '.join(x['h1']))
    print('\nPassed:', *ok, sep='\n  ')
    print('\nStructured data:', {k: len(v) for k, v in types.items()})
    print('\nBody links into each page:', *(f'{a}: {len(v["body"])}' for a, v in links.items()), sep='\n  ')


def _safe(t):
    try: return [x for _, x in ld_types(json.loads(t))]
    except ValueError: return []


if __name__ == '__main__':
    main()
