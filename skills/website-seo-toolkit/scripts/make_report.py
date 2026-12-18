#!/usr/bin/env python3
"""Turn a short JSON file into a visual report: one self-contained HTML page with
big text, one idea per section, readable on a phone.

  python3 make_report.py report.json "Who ranks - dentist leeds.html" [--shots FOLDER]

See references/reports.md for the JSON. --shots also saves phone and computer
pictures of the result, to look at before sending it.
"""
import argparse, base64, html, json, mimetypes, os, re, sys

FONTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'fonts')
e = lambda x: html.escape(str(x if x is not None else ''))
CSS = '''*{box-sizing:border-box;margin:0;padding:0}body{font:400 18px/1.45 Inter,system-ui,sans-serif;color:var(--ink);background:#fff}section{padding:72px 28px}.w{max-width:812px;margin:0 auto}.w.wide{max-width:1010px}ul,ol{list-style:none}
h3{font-size:21px;font-weight:600;line-height:1.3}h1,h2,.num,.f h3,.c h3{font-family:'Barlow Condensed','Arial Narrow',sans-serif;font-weight:700;text-wrap:balance}h1{font-size:clamp(54px,14vw,106px);line-height:1}h2{font-size:clamp(40px,10vw,64px);line-height:1.02;margin-bottom:26px}.kick{font-weight:600;font-size:20px;margin-bottom:30px}.lead{margin-top:22px;font-size:20px;max-width:34em}.note{color:var(--soft);font-size:18px;margin:-12px 0 28px;max-width:40em}
.d{background:var(--ink);color:#fff}.d.top{padding:66px 28px 68px}.d .kick{color:#d5d8e6}.d .lead,.d .note,.d .sub{color:#cdd1e0}.g{background:#f4f5f7}.sub{display:block;color:var(--soft);font-size:17px;font-weight:400;margin-top:4px}li,td,.f>div,h3{min-width:0;overflow-wrap:anywhere}
.bars li{margin-bottom:30px}.bars li:last-child{margin-bottom:0}.bars .r{display:flex;align-items:center;gap:14px;margin-top:10px}.bars i{display:block;flex:none;height:28px;border-radius:0 5px 5px 0;background:var(--accent);width:calc((100% - var(--rs))*var(--v))}.bars .navy i{background:var(--ink)}.d .bars .navy i{background:#fff}.bars .num{font-size:38px;line-height:1}.bars .tag{font-weight:600;font-size:17px}.bars .us h3{text-decoration:underline;text-decoration-thickness:3px;text-decoration-color:var(--accent);text-underline-offset:5px}.bars .box{border:2px dashed #a9adbd;border-radius:5px;padding:9px 14px;margin-top:10px;font-weight:600;font-size:18px}
.rank li{display:flex;gap:26px;padding:20px 0;border-top:1px solid #d9dbe4;align-items:baseline}.rank .num{font-size:38px;line-height:1;min-width:62px;flex:none}.rank div{min-width:0}.rank .end{margin-left:auto;font-weight:600;color:var(--accent);white-space:nowrap;font-size:17px}.rank .end.sk{color:var(--soft);font-weight:400}.d .rank .end{color:#fff}.d li{border-color:#3a4a6b!important}
.stats{display:flex;flex-wrap:wrap;gap:28px 48px}.stats .num{display:block;font-size:clamp(56px,14vw,84px);line-height:1}
.cols{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,260px),1fr));gap:32px 40px}.cols h3{padding-bottom:12px}.cols li{padding:14px 0;border-top:1px solid #d9dbe4}.cols b,.cols strong{font-weight:600}.cols strong{display:block;font-size:21px}.cols strong.both{text-decoration:underline;text-decoration-thickness:3px;text-decoration-color:var(--accent);text-underline-offset:5px}
.tb{overflow-x:auto}table{width:100%;border-collapse:collapse}th,td{text-align:left;padding:14px 14px 14px 0;border-top:1px solid #d9dbe4;vertical-align:top}th{font-size:16px;color:var(--soft);font-weight:600;border:0}td:first-child{font-weight:600}.d th{color:#cdd1e0}.d td{border-color:#3a4a6b}
.f{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,390px);gap:24px 40px;padding:40px 0;border-top:1px solid #d9dbe4;align-items:center}.f.one{grid-template-columns:minmax(0,1fr)}.f h3,.c h3{font-size:36px;line-height:1.05;margin-bottom:6px}.f small{display:block;font-size:17px;color:var(--accent);font-weight:600;margin-bottom:10px}.n{display:block;width:36px;height:36px;border-radius:50%;background:#7A3DB8;color:#fff;font:600 17px/36px Inter,sans-serif;text-align:center;margin-bottom:14px}
.sh{position:relative;border-radius:12px;box-shadow:0 0 0 1px #d9dbe4,0 12px 30px rgba(18,34,58,.14)}.sh img{display:block;width:100%;height:auto;border-radius:12px}.sh>.n{position:absolute;transform:translate(-50%,-50%);margin:0;width:38px;height:38px;line-height:34px;border:2px solid #fff;box-shadow:0 3px 12px rgba(0,0,0,.4)}
.c{padding:40px 0;border-top:1px solid #d9dbe4}.c small{display:block;font-size:18px;color:var(--soft);margin-bottom:8px}.ba{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:20px;margin-top:20px;align-items:start}.ba b{display:block;margin-bottom:8px;font-size:16px;color:var(--soft)}.ba>div:last-child b{color:var(--accent)}.ba p{background:#f4f5f7;border-radius:10px;padding:16px}.g .ba p{background:#fff}footer{padding:30px 28px 48px;color:var(--soft);font-size:16px}a{color:inherit}
@media(max-width:600px){section{padding:52px 22px}.d.top{padding:48px 22px}footer{padding:26px 22px 40px}.rank li{gap:6px 18px;flex-wrap:wrap}.rank div{flex:1}.rank .end{flex-basis:100%;margin-left:80px;white-space:normal}.rank .nn .end{margin-left:0}.bars i{width:calc((100% - var(--rsp))*var(--v))}.bars .r{flex-wrap:wrap}.bars .tag{flex-basis:100%}.f{grid-template-columns:minmax(0,1fr)}.ba.txt{grid-template-columns:minmax(0,1fr)}.ba{gap:12px}}'''


def font_css():
    out = ''
    for fam, f, ws in (('Barlow Condensed', 'barlow-condensed', (700,)), ('Inter', 'inter', (400, 600))):
        for w in ws:
            d = base64.b64encode(open(os.path.join(FONTS, f'{f}-latin-{w}-normal.woff2'), 'rb').read()).decode()
            out += f"@font-face{{font-family:'{fam}';font-weight:{w};src:url(data:font/woff2;base64,{d})}}"
    return out


def color(v, fallback):
    """A plain color only (#hex or a name), so nothing else can reach the page's styles."""
    return v if isinstance(v, str) and re.fullmatch(r'#[0-9a-fA-F]{3,8}|[a-zA-Z]{3,20}', v) else fallback


class Report:
    def __init__(s, base): s.base, s.k = base, 0

    def img(s, path, alt=''):
        f = os.path.join(s.base, path)
        try:
            import io
            from PIL import Image
            i = Image.open(f).convert('RGB'); i.thumbnail((1200, 2400)); o = io.BytesIO(); i.save(o, 'JPEG', quality=82); d, m = o.getvalue(), 'image/jpeg'
        except ImportError:
            d, m = open(f, 'rb').read(), mimetypes.guess_type(f)[0] or 'image/png'
        return f'<img src="data:{m};base64,{base64.b64encode(d).decode()}" alt="{e(alt)}">'

    def bars(s, x):
        # No track: each bar is followed by its number. Room for the widest number (and label)
        # is kept free on every row, so the bars can be compared with each other.
        fmt = lambda v: format(v, ',') if isinstance(v, (int, float)) else str(v)
        vals = [i['value'] for i in x['items'] if i.get('value') is not None]
        top = x.get('max') or max(vals + [1]); o = ''
        num = 22 + 19 * max([len(fmt(v)) for v in vals] + [1])
        tag = max([14 + 9.5 * len(str(i['tag'])) for i in x['items'] if i.get('tag')] + [0])
        for i in x['items']:
            v = i.get('value'); cls = ' '.join(c for c, t in (('us', i.get('us')), ('navy', i.get('navy')), ('none', v is None)) if t)
            if v is None:
                o += f'<li class="{cls}"><h3>{e(i["label"])}</h3><div class="box">{e(i.get("text") or "No number")}</div>' + ''.join(f'<span class="sub">{e(i[k])}</span>' for k in ('tag', 'sub') if i.get(k)) + '</li>'
                continue
            o += f'<li class="{cls}" style="--v:{min(1, max(0, v / top)):.4f}"><h3>{e(i["label"])}</h3><div class="r">' + ('<i></i>' if v else '') + f'<span class="num">{e(fmt(v))}</span>' + (f'<span class="tag">{e(i["tag"])}</span>' if i.get('tag') else '') + '</div>' + ''.join(f'<span class="sub">{e(i[k])}</span>' for k in ('text', 'sub') if i.get(k)) + '</li>'
        return f'<ul class="bars" style="--rs:{num + tag:.0f}px;--rsp:{num}px">{o}</ul>'

    def rank(s, x):
        o = ''
        for k, i in enumerate(x['items'], 1):
            n = i.get('n', k); lab = i.get('label')
            o += ('<li>' if n not in ('', None) else '<li class="nn">') + (f'<span class="num">{e(n)}</span>' if n not in ('', None) else '') + f'<div><h3>{e(i["title"])}</h3>' + (f'<span class="sub">{e(i["text"])}</span>' if i.get('text') else '') + '</div>' + (f'<span class="end{" sk" if str(lab).strip().lower() == "skip" else ""}">{e(lab)}</span>' if lab else '') + '</li>'
        return f'<ol class="rank">{o}</ol>'

    def stats(s, x): return '<div class="stats">' + ''.join(f'<div><span class="num">{e(i["value"])}</span>{e(i["label"])}</div>' for i in x['items']) + '</div>'

    def columns(s, x):
        def item(c, i):
            if isinstance(i, dict):
                mark = ' class="both"' if i.get('bold') or i.get('title') in c.get('bold', []) else ''
                return f'<li><strong{mark}>{e(i.get("title"))}</strong>' + (f'<span class="sub">{e(i["text"])}</span>' if i.get('text') else '') + '</li>'
            b = i in c.get('bold', [])
            return f'<li>{"<b>" if b else ""}{e(i)}{"</b>" if b else ""}</li>'
        return '<div class="cols">' + ''.join(f'<div><h3>{e(c["name"])}</h3><ul>' + ''.join(item(c, i) for i in c['items']) + '</ul></div>' for c in x['columns']) + '</div>'

    def table(s, x):
        return '<div class="tb"><table><tr>' + ''.join(f'<th>{e(h)}</th>' for h in x['head']) + '</tr>' + ''.join('<tr>' + ''.join(f'<td>{e(c)}</td>' for c in r) + '</tr>' for r in x['rows']) + '</table></div>'

    def findings(s, x):
        o = ''
        for i in x['items']:
            s.k = i.get('n', s.k + 1); pic = ''
            if i.get('image'): pic = f'<div class="sh">{s.img(i["image"], i.get("alt") or i["title"])}<span class="n" style="left:{i.get("x", 92)}%;top:{i.get("y", 12)}%">{s.k}</span></div>'
            o += f'<div class="f{"" if pic else " one"}"><div><span class="n">{s.k}</span><h3>{e(i["title"])}</h3>' + (f'<small>{e(i["where"])}</small>' if i.get('where') else '') + f'<p>{e(i.get("text", ""))}</p></div>{pic}</div>'
        return o

    def changes(s, x):
        o = ''
        for i in x['items']:
            s.k = i.get('n', s.k + 1); pics = i.get('images')
            cell = (lambda v, t: s.img(v, f'{t}: {i["title"]}')) if pics else (lambda v, t: f'<p>{e(v)}</p>')
            o += f'<div class="c"><span class="n">{s.k}</span><h3>{e(i["title"])}</h3>' + (f'<small>{e(i["where"])}</small>' if i.get('where') else '') + f'<p>{e(i.get("text", ""))}</p>'
            if i.get('after') is not None or i.get('before') is not None: o += f'<div class="ba{"" if pics else " txt"}">' + ''.join(f'<div><b>{t}</b>' + (f'<div class="sh">{cell(i[k], t)}</div>' if pics else cell(i[k], t)) + '</div>' for t, k in (('Before', 'before'), ('After', 'after')) if i.get(k) is not None) + '</div>'
            o += '</div>'
        return o

    def text(s, x): return ''.join(f'<p class="lead">{e(p)}</p>' for p in x.get('paragraphs', []))

    def build(s, j):
        for k in ('title', 'headline', 'sections'):
            if not j.get(k): sys.exit(f'The report needs "{k}". See references/reports.md.')
        for x in j['sections']:
            if not isinstance(x, dict) or 'type' not in x: sys.exit('Every section needs a "type". See references/reports.md.')
            for i in x.get('items', []):
                if x['type'] == 'bars' and not (i.get('value') is None or (isinstance(i['value'], (int, float)) and not isinstance(i['value'], bool))): sys.exit(f'A bar\'s "value" must be a number, or null for no score: {i.get("label")!r} has {i["value"]!r}.')
                need = {'bars': 'label', 'rank': 'title', 'findings': 'title', 'changes': 'title', 'stats': 'value'}.get(x['type'])
                if need and need not in i: sys.exit(f'An item in a "{x["type"]}" section has no "{need}".')
        for k in ('dark', 'accent'):
            if j.get(k) and color(j[k], None) is None: print(f'"{k}" is not a plain color such as #1b2139, so the usual color is used: {str(j[k])[:40]!r}')
        unknown = {x['type'] for x in j['sections']} - {'bars', 'rank', 'stats', 'columns', 'table', 'findings', 'changes', 'text'}
        if unknown: sys.exit(f'Unknown section type: {", ".join(unknown)}. See references/reports.md.')
        if not j.get('footer'): sys.exit('Add a "footer" that says where the numbers came from, the search and the place, and the date if they were checked today.')
        b = '<section class="d top"><div class="w">' + (f'<p class="kick">{e(j["kicker"])}</p>' if j.get('kicker') else '') + f'<h1>{e(j["headline"])}</h1>' + (f'<p class="lead">{e(j["intro"])}</p>' if j.get('intro') else '') + '</div></section>'
        for k, x in enumerate(j['sections']):
            wide = x['type'] in ('findings', 'changes')
            b += f'<section class="{"d" if x.get("dark") else "g" if k % 2 else ""}"><div class="w{" wide" if wide else ""}">' + (f'<h2>{e(x["heading"])}</h2>' if x.get('heading') else '') + (f'<p class="note">{e(x["note"])}</p>' if x.get('note') else '') + getattr(s, x['type'])(x) + '</div></section>'
        col = {'--ink': color(j.get('dark'), '#14213a'), '--accent': color(j.get('accent'), '#b95b23'), '--soft': '#5d6178'}
        return f'<!DOCTYPE html><html lang="{e(j.get("lang", "en"))}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(j["title"])}</title><style>{font_css()}:root{{{";".join(f"{k}:{v}" for k, v in col.items())}}}{CSS}</style></head><body>{b}<footer><div class="w">{e(j["footer"])}</div></footer></body></html>'


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('spec'); ap.add_argument('out'); ap.add_argument('--shots'); o = ap.parse_args()
    h = Report(os.path.dirname(os.path.abspath(o.spec))).build(json.load(open(o.spec, encoding='utf-8')))
    os.makedirs(os.path.dirname(os.path.abspath(o.out)), exist_ok=True)
    open(o.out, 'w', encoding='utf-8').write(h); print(o.out, f'{len(h)/1e6:.2f} MB')
    if o.shots:
        try: from playwright.sync_api import sync_playwright
        except ImportError: sys.exit('The report is made, but no pictures of it: Playwright is not installed: pip install playwright && playwright install chromium')
        os.makedirs(o.shots, exist_ok=True)
        with sync_playwright() as p:
            b = p.chromium.launch()
            for n, w in (('phone', 390), ('computer', 1100)):
                g = b.new_page(viewport={'width': w, 'height': 844}); g.goto('file://' + os.path.abspath(o.out)); g.wait_for_timeout(200)
                f = os.path.join(o.shots, f'report-{n}.png'); g.screenshot(path=f, full_page=True)
                wide = g.evaluate('document.documentElement.scrollWidth'); print(f, 'SCROLLS SIDEWAYS' if wide > w else 'fits')
            b.close()


if __name__ == '__main__':
    main()
