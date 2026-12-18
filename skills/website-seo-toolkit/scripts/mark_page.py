#!/usr/bin/env python3
"""Build a self-contained copy of one page, from the site's real files, with numbered
callouts that match a list at the top. For the side panel.

  python3 mark_page.py SITE_FOLDER /about notes.json "About - marked up.html" [--shots FOLDER]

notes.json: {"label":"Updated page: About.", "search_preview":true,
             "notes":[{"selector":".hero h1","text":"Main heading now names the service"}]}
A note with "selector":"#pv-google" points at the search preview. An empty notes list
shows the page as it is. The copy sends nothing: forms, visit counting and outside
scripts are switched off and links don't leave the page.
"""
import argparse, base64, html, io, json, mimetypes, os, re, subprocess, sys, tempfile, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from site_server import find_file, pages
from audit_site import resolve

b64 = lambda d, m: f'data:{m};base64,' + base64.b64encode(d).decode()
STYLE = '''.pv{position:relative;z-index:60;background:#FFF7E8;color:#12223A;font:400 15px/1.45 system-ui,sans-serif;border-bottom:3px solid #7A3DB8;text-align:left}.pv .in{max-width:1180px;margin:0 auto;padding:16px 20px}.pv b{font-weight:600}.pv .row{display:flex;flex-wrap:wrap;gap:10px 20px;align-items:center;justify-content:space-between}.pv button{font:600 14px system-ui,sans-serif;min-height:44px;padding:0 16px;border-radius:8px;border:1px solid #7A3DB8;background:#fff;color:#5E2A93;cursor:pointer}.pv .gg{margin-top:12px;background:#fff;border:1px solid #E1D6C0;border-radius:10px;padding:12px 16px}.pv .gg small{display:block;font-size:13px;color:#4B5B70}.pv .gg u{text-decoration:none;display:block;font-size:19px;line-height:1.3;color:#1A0DAB;margin:2px 0}.pv .gg p{margin:0;font-size:14px;color:#4B5B70}.pv ol{margin:14px 0 0;padding:0;list-style:none;display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,280px),1fr));gap:8px 24px}.pv li{display:flex;gap:10px;align-items:flex-start;margin:0}.pv li i{flex:none;width:26px;height:26px;border-radius:50%;background:#7A3DB8;color:#fff;font:600 14px/26px system-ui,sans-serif;text-align:center}.pv-mk{position:absolute;z-index:2000;width:36px;height:36px;border-radius:50%;background:#7A3DB8;color:#fff;font:600 17px/30px system-ui,sans-serif;text-align:center;border:2px solid #fff;box-shadow:0 3px 12px rgba(0,0,0,.4);padding:0;cursor:pointer}.pv-off .pv-mk,.pv-off .pv ol{display:none}'''
JS = '''(function(){var N=%s,M=[],miss=[];N.forEach(function(p){var q=p[0],k=p[1],b=document.createElement('button');b.type='button';b.className='pv-mk';b.textContent=k;b.setAttribute('aria-label','Note '+k+', go to the list');b.onclick=function(){scrollTo({top:0,behavior:'smooth'})};document.body.appendChild(b);M.push([b,q])});
function place(){miss=[];var used=[];M.forEach(function(m){var c=[].slice.call(document.querySelectorAll(m[1])),e=c.filter(function(x){return x.offsetWidth})[0];if(!e){m[0].style.display='none';miss.push(m[1]);return}m[0].style.display='';var r=e.getBoundingClientRect(),w=document.documentElement.clientWidth,x=w>700?Math.max(4,r.left+scrollX-46):w-42,y=Math.max(0,r.top+scrollY-(w>700?2:30));used.forEach(function(u){if(Math.abs(u[0]-x)<38&&Math.abs(u[1]-y)<38)y=u[1]+40});used.push([x,y]);m[0].style.left=x+'px';m[0].style.top=y+'px'});window.__pvmiss=miss}
place();addEventListener('resize',place);addEventListener('load',place);if(window.ResizeObserver)new ResizeObserver(place).observe(document.body);
var t=document.getElementById('pv-btn');if(t)t.onclick=function(){t.textContent=document.body.classList.toggle('pv-off')?'Show notes':'Hide notes'};
document.addEventListener('submit',function(e){e.preventDefault();e.stopImmediatePropagation()},true);
document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href]');if(!a)return;e.preventDefault();var h=a.getAttribute('href');if(h.charAt(0)==='#'&&h.length>1){var d=document.getElementById(h.slice(1));if(d)d.scrollIntoView({behavior:'smooth'})}})})();'''


def google_fonts(src):
    """Inline the page's Google Fonts (from the same open fonts on npm) so the copy looks right offline."""
    want = {}
    for u in re.findall(r'https://fonts\.googleapis\.com/css2?\?[^"\')\s]+', html.unescape(src)):
        for f in urllib.parse.parse_qs(urllib.parse.urlsplit(u).query).get('family', []):
            for one in f.split('|'):
                n, _, sp = one.partition(':'); ws = re.findall(r'\b([1-9]00)\b', sp) or ['400']
                if '..' in sp: ws = [str(w) for w in range(int(ws[0]), int(ws[-1]) + 1, 100)]
                want.setdefault(n.replace('+', ' '), set()).update(ws)
    if not want: return ''
    t = os.path.join(tempfile.gettempdir(), 'page-fonts'); os.makedirs(t, exist_ok=True); css = ''
    for n, ws in want.items():
        slug = n.lower().replace(' ', '-'); d = os.path.join(t, 'node_modules', '@fontsource', slug, 'files')
        # The name comes from the page, so take only a plain font name: nothing else may reach npm or a file path.
        if not re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)*', slug): print(f'Font not embedded, a fallback shows instead: {n[:60]!r}'); continue
        if not os.path.isdir(d):
            try: subprocess.run(['npm', 'install', '--prefix', t, '--silent', '--ignore-scripts', f'@fontsource/{slug}'], check=True, capture_output=True, timeout=120)
            except (OSError, subprocess.SubprocessError): print(f'Font not embedded, a fallback shows instead: {n}'); continue
        for w in sorted(ws):
            f = os.path.join(d, f'{slug}-latin-{w}-normal.woff2')
            if os.path.exists(f): css += f"@font-face{{font-family:'{n}';font-weight:{w};font-display:swap;src:url({b64(open(f,'rb').read(),'font/woff2')})}}\n"
    return css


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('site'); ap.add_argument('page'); ap.add_argument('notes'); ap.add_argument('out'); ap.add_argument('--shots'); o = ap.parse_args()
    root = os.path.realpath(o.site); cfg = json.load(open(o.notes, encoding='utf-8')); notes = cfg.get('notes', [])
    f = find_file(root, o.page)
    if not f: sys.exit(f'No such page: {o.page}. Pages: ' + ', '.join(a for a, _ in pages(root)))
    s = open(f, encoding='utf-8').read(); cache = {}; left = set()

    def data(u, at=f):
        if re.match(r'[a-z][a-z0-9+.-]*:|//|#', u, re.I): return None
        p, _ = resolve(o.page, at, root, html.unescape(u))
        if not p: left.add(u); return None
        if p not in cache:
            d, m = open(p, 'rb').read(), mimetypes.guess_type(p)[0] or 'application/octet-stream'
            if m.startswith('video/'): cache[p] = None
            else:
                if m in ('image/jpeg', 'image/png', 'image/webp') and len(d) > 150e3:
                    try:
                        from PIL import Image
                        i = Image.open(io.BytesIO(d)); alpha = i.mode in ('RGBA', 'LA', 'P'); i = i.convert('RGBA' if alpha else 'RGB'); i.thumbnail((1400, 1400)); q = io.BytesIO()
                        i.save(q, 'WEBP' if alpha else 'JPEG', quality=80); d, m = q.getvalue(), 'image/webp' if alpha else 'image/jpeg'
                    except ImportError: pass
                cache[p] = b64(d, m)
        return cache[p]

    def css(t, at):
        return re.sub(r'url\(\s*(["\']?)([^"\')]+)\1\s*\)', lambda m: (lambda d: f'url({d})' if d else m[0])(data(m[2], at)), t)

    tt = html.unescape((re.search(r'<title[^>]*>(.*?)</title>', s, re.S) or ['', ''])[1]).strip()
    dm = next((m for m in re.findall(r'<meta\b[^>]*>', s) if re.search(r'name=["\']?description', m, re.I)), '')
    de = html.unescape((re.search(r'content="([^"]*)"', dm) or ['', ''])[1])
    fonts = google_fonts(s)

    def sheet(m):
        h = re.search(r'href=["\']([^"\']+)', m[0])
        if not h or not re.search(r'rel=["\']?stylesheet', m[0], re.I): return '' if h and re.search(r'fonts\.g(oogleapis|static)\.com', h[1]) else m[0]
        if 'fonts.googleapis' in h[1]: return ''
        p = None if re.match(r'https?:|//', h[1]) else resolve(o.page, f, root, h[1])[0]
        return f'<style>{css(open(p, encoding="utf-8").read(), p)}</style>' if p else m[0]
    s = re.sub(r'<link\b[^>]*>', sheet, s)

    def script(m):
        h = re.search(r'\bsrc=["\']([^"\']+)', m[1])
        if not h: return m[0]
        p = None if re.match(r'https?:|//|/api/', h[1]) else resolve(o.page, f, root, h[1])[0]
        return '<script>' + open(p, encoding='utf-8').read().replace('</script', '<\\/script') + '</script>' if p else ''
    s = re.sub(r'<script\b([^>]*)>(.*?)</script>', script, s, flags=re.S)
    s = re.sub(r'<style\b([^>]*)>(.*?)</style>', lambda m: f'<style{m[1]}>{css(m[2], f)}</style>', s, flags=re.S)
    s = re.sub(r'\sstyle="([^"]*url\([^"]*)"', lambda m: ' style="' + css(html.unescape(m[1]), f).replace('"', '&quot;') + '"', s)
    s = re.sub(r'\ssrcset="[^"]*"', '', s)
    s = re.sub(r'(<(?:img|source|video|input)\b[^>]*?\s)(src|poster)="([^"]+)"', lambda m: (lambda d: f'{m[1]}{m[2]}="{d}"' if d else f'{m[1]}data-was="{m[3]}"' if m[3].lower().endswith(('.mp4', '.webm')) else m[0])(data(m[3])), s)
    s = re.sub(r'(<(?:img|source|video)\b[^>]*?\s)(poster)="((?!data:)[^"]+)"', lambda m: (lambda d: f'{m[1]}{m[2]}="{d}"' if d else m[0])(data(m[3])), s)
    s = re.sub(r'(<form\b[^>]*?\s)action="[^"]*"', r'\1action="#"', s)
    s = re.sub(r'<input\b[^>]*type="hidden"[^>]*>', '', s)
    head = f'<style>{fonts}{STYLE}</style>'
    s = s.replace('</head>', head + '</head>', 1) if '</head>' in s else head + s
    bar = f'<div class="pv"><div class="in"><div class="row"><span><b>{html.escape(cfg.get("label", ""))}</b> {html.escape(cfg.get("status", "A copy to look at; nothing here is sent."))}</span>' + ('<button type="button" id="pv-btn">Hide notes</button>' if notes else '') + '</div>'
    if cfg.get('search_preview'): bar += f'<div class="gg" id="pv-google"><small>How it could look in a search result</small><u>{html.escape(tt)}</u><p>{html.escape(de)}</p></div>'
    k = 0
    for n in notes: k = n['n'] = n.get('n', k + 1 if isinstance(k, int) else len(notes))
    if notes: bar += '<ol>' + ''.join(f'<li><i>{html.escape(str(n["n"]))}</i><span>{html.escape(n["text"])}</span></li>' for n in notes) + '</ol>'
    s = re.sub(r'(<body\b[^>]*>)', lambda m: m[1] + bar + '</div></div>', s, count=1)
    js = '<script>' + JS % json.dumps([[n['selector'], n['n']] for n in notes]).replace('</', '<\\/') + '</script>'
    i = s.rfind('</body>'); s = s[:i] + js + s[i:] if i >= 0 else s + js
    os.makedirs(os.path.dirname(os.path.abspath(o.out)), exist_ok=True)
    open(o.out, 'w', encoding='utf-8').write(s); print(o.out, f'{len(s)/1e6:.2f} MB')
    if any(v is None for v in cache.values()): print('Video left out of the copy: its still picture shows instead. Say so.')
    if left: print('Files not found:', *sorted(left))
    if o.shots:
        try: from playwright.sync_api import sync_playwright
        except ImportError: sys.exit('The page is made, but no pictures of it: Playwright is not installed: pip install playwright && playwright install chromium')
        from check_phone import LOAD
        os.makedirs(o.shots, exist_ok=True)
        with sync_playwright() as p:
            b = p.chromium.launch()
            for n, w in (('phone', 390), ('computer', 1280)):
                g = b.new_page(viewport={'width': w, 'height': 900}); g.goto('file://' + os.path.abspath(o.out)); g.evaluate(LOAD); g.wait_for_timeout(300)
                q = os.path.join(o.shots, f'page-{n}.png'); g.screenshot(path=q, full_page=True); m = g.evaluate('window.__pvmiss')
                print(q, 'all callouts placed' if not m else f'NO VISIBLE MATCH FOR: {m}')
            b.close()


if __name__ == '__main__':
    main()
