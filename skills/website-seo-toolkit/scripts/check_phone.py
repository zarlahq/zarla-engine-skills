#!/usr/bin/env python3
"""Open every page at phone size and report layout problems.

  python3 check_phone.py SITE_FOLDER [--pages / /about] [--widths 360 390] [--shots FOLDER]

Looks for sideways scrolling, content cut off at the edge, tiny text, small tap
targets, low contrast, broken pictures and script errors. Needs Playwright with
Chromium (pip install playwright; playwright install chromium).
Outside addresses are blocked, so web fonts fall back and widths can differ slightly.
"""
import argparse, collections, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from site_server import pages, serve

JS = r'''async () => {
const W=document.documentElement.clientWidth, R={cut:[],scrolls:[],small:[],tap:[],zoom:[],image:[],contrast:[]};
const vis=e=>{const r=e.getBoundingClientRect(),s=getComputedStyle(e);return r.width>1&&r.height>1&&s.visibility!='hidden'&&+s.opacity>0};
const lab=e=>e.tagName.toLowerCase()+(typeof e.className=='string'&&e.className?'.'+e.className.trim().split(/\s+/)[0]:'')+' "'+(e.innerText||e.alt||'').trim().replace(/\s+/g,' ').slice(0,44)+'"';
const inScroller=e=>{for(let p=e.parentElement;p&&p!==document.body;p=p.parentElement){const s=getComputedStyle(p);if(/auto|scroll/.test(s.overflowX)&&p.scrollWidth>p.clientWidth+1)return p}return null};
const clipped=e=>{for(let p=e.parentElement;p&&p!==document.body;p=p.parentElement)if(/hidden|clip/.test(getComputedStyle(p).overflowX))return true;return false};
const num=c=>{const m=c.match(/[\d.]+/g);return m?m.map(Number):[0,0,0,0]};
const lum=c=>{const f=c.slice(0,3).map(v=>{v/=255;return v<=.03928?v/12.92:((v+.055)/1.055)**2.4});return .2126*f[0]+.7152*f[1]+.0722*f[2]};
const ratio=(a,b)=>{const x=lum(a),y=lum(b);return (Math.max(x,y)+.05)/(Math.min(x,y)+.05)};
const seen=new Set();
for(const e of document.querySelectorAll('body *')){ if(!vis(e))continue;
 const r=e.getBoundingClientRect(),s=getComputedStyle(e),own=[...e.childNodes].some(n=>n.nodeType==3&&n.textContent.trim());
 if(r.right>W+1&&s.position!='fixed'&&(own||e.tagName=='IMG')){const p=inScroller(e);if(p){const k=lab(p);if(!seen.has(k)){seen.add(k);R.scrolls.push(k)}}else if(own&&!clipped(e)||e.tagName=='IMG'&&!clipped(e)&&s.position!='absolute')R.cut.push(lab(e))}
 if(own&&parseFloat(s.fontSize)>0&&parseFloat(s.fontSize)<12)R.small.push(lab(e)+' '+s.fontSize);
 if(e.matches('a[href],button,summary,select,input:not([type=hidden]):not([type=radio]):not([type=checkbox])')){const inline=s.display=='inline'&&e.closest('p,li,td')&&!e.closest('footer,nav');if(!inline&&r.height<32)R.tap.push(lab(e)+' '+Math.round(r.width)+'x'+Math.round(r.height))}
 if(e.matches('input:not([type=hidden]):not([type=radio]):not([type=checkbox]),textarea,select')&&parseFloat(s.fontSize)<16)R.zoom.push(lab(e)+' '+s.fontSize);
 if(e.tagName=='IMG'&&e.complete&&!e.naturalWidth)R.image.push(e.getAttribute('src').slice(0,80));
}
const st=document.createElement('style');st.textContent='*{pointer-events:auto!important}';document.head.append(st);
const done=new Set();
for(const e of document.querySelectorAll('body *')){ if(!vis(e)||![...e.childNodes].some(n=>n.nodeType==3&&n.textContent.trim()))continue;
 const s=getComputedStyle(e),key=s.color+s.fontSize+e.tagName+e.className+(e.parentElement.className||'');if(done.has(key))continue;done.add(key);
 e.scrollIntoView({block:'center',behavior:'instant'});const r=e.getBoundingClientRect(),st=document.elementsFromPoint(Math.min(Math.max(r.left+r.width/2,1),W-1),r.top+r.height/2),i=st.indexOf(e);if(i<0)continue;
 const fg=num(s.color);if(fg.length>3&&fg[3]<1)continue;let bg=null,unknown=false;
 for(const x of st.slice(i)){if(/IMG|VIDEO|CANVAS|IFRAME|PICTURE/i.test(x.tagName)||x instanceof SVGElement){unknown=true;break}const c=getComputedStyle(x);
  if(c.backgroundImage!='none'){if(/url\(/.test(c.backgroundImage)){unknown=true;break}const g=(c.backgroundImage.match(/rgba?\([^)]*\)/g)||[]).map(num);if(!g.length||g.some(q=>q.length>3&&q[3]<1)){unknown=true;break}bg=g;break}
  const q=num(c.backgroundColor);if(q.length>3&&q[3]==0)continue;if(q.length>3&&q[3]<1){unknown=true;break}bg=[q];break}
 if(!bg&&!unknown)bg=[[255,255,255]];
 if(!bg)continue;const v=Math.min(...bg.map(b=>ratio(fg,b))),px=parseFloat(s.fontSize),big=px>=24||(px>=18.66&&+s.fontWeight>=700);
 if(v<(big?3:4.5)-.01)R.contrast.push(lab(e)+' '+v.toFixed(2)+':1')}
st.remove();scrollTo(0,0);R.wide=document.documentElement.scrollWidth;return R}'''
# Load every lazy picture and trigger scroll effects in one go.
LOAD = '''async () => {document.documentElement.style.scrollBehavior='auto';
document.querySelectorAll('img[loading=lazy]').forEach(i=>i.loading='eager');
for(let y=0;y<document.documentElement.scrollHeight;y+=600){scrollTo(0,y);await new Promise(r=>setTimeout(r,20))}
scrollTo(0,0);await Promise.race([Promise.all([...document.images].filter(i=>!i.complete).map(i=>new Promise(r=>i.onload=i.onerror=r))),new Promise(r=>setTimeout(r,3000))])}'''
NAMES = {'cut': 'Content cut off at the edge', 'scrolls': 'Scrolls sideways inside its own box (is anything important hidden?)',
         'small': 'Text under 12px', 'tap': 'Tap target under 32px tall', 'zoom': 'Form text under 16px (iPhones zoom in)',
         'image': 'Picture does not load', 'contrast': 'Hard to read: low contrast', 'error': 'Script error', 'overflow': 'Page scrolls sideways'}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('site'); ap.add_argument('--pages', nargs='*'); ap.add_argument('--widths', nargs='*', type=int, default=[360, 390]); ap.add_argument('--shots')
    o = ap.parse_args()
    try: from playwright.sync_api import sync_playwright
    except ImportError: sys.exit('Playwright is not installed: pip install playwright && playwright install chromium')
    srv, base = serve(o.site)
    todo = o.pages or [a for a, _ in pages(o.site)]
    if o.shots: os.makedirs(o.shots, exist_ok=True)
    found = collections.defaultdict(lambda: collections.defaultdict(set))
    with sync_playwright() as p:
        b = p.chromium.launch()
        for w in o.widths:
            c = b.new_context(viewport={'width': w, 'height': 800}, device_scale_factor=2, is_mobile=True, has_touch=True, reduced_motion='reduce')
            c.route('**/*', lambda r: r.continue_() if r.request.url.startswith((base, 'data:', 'blob:')) and '/api/' not in r.request.url else r.abort())
            for a in todo:
                g = c.new_page(); errs = []
                g.on('pageerror', lambda e: errs.append(str(e)[:140]))
                g.goto(base + a, wait_until='load'); g.wait_for_timeout(150)
                g.evaluate(LOAD)
                if o.shots and w == o.widths[-1]: g.screenshot(path=os.path.join(o.shots, (a.strip('/').replace('/', '_') or 'home') + '.png'), full_page=True)
                r = g.evaluate(JS); wide = r.pop('wide')
                if wide > w: found['overflow'][f'{wide}px wide at {w}px'].add(a)
                for e in errs: found['error'][e].add(a)
                for k, L in r.items():
                    for x in L: found[k][x].add(a)
                g.close()
        b.close()
    srv.shutdown()
    print(f'{len(todo)} pages at {" and ".join(map(str, o.widths))}px wide.')
    for k in ('overflow', 'cut', 'scrolls', 'contrast', 'image', 'error', 'zoom', 'tap', 'small'):
        if not found[k]: print(f'\n[ok] {NAMES[k]}: none'); continue
        print(f'\n[look] {NAMES[k]} ({len(found[k])})')
        for x, s in sorted(found[k].items(), key=lambda t: -len(t[1]))[:12]: print('    ', x, '|', f'{len(s)} pages' if len(s) > 3 else ', '.join(sorted(s)))


if __name__ == '__main__':
    main()
