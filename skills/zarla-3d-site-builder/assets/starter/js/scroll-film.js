/* Scroll Film engine: scroll-scrubbed frame sequences drawn on canvas.
   Plain JavaScript, no libraries, no smooth-scroll library (those fight the browser's own scrolling).
   Frames come from js/films.js (window.SCROLL_FILMS), written by scripts/pack_frames.py.

   Markup per film section (see index.html):
     <section class="film ch" data-film="NAME" data-bg="#hex" [data-cover] [data-expand]
              [data-fit-d="cover|band|float-right|float-top"] [data-fit-m="..."]>
       <div class="film-sticky">
         <picture class="film-poster">...</picture>   first frame, shown until the canvas is ready
         <picture class="film-still">...</picture>    one strong frame, used when motion is off
         <canvas aria-hidden="true"></canvas>
         <div class="cap" data-range="0.2,0.6">...real HTML text...</div>
       </div>
     </section>
   Section height (in CSS) sets how long the film lasts while scrolling: 400vh to 600vh is typical.
*/
(function () {
  'use strict';
  var D = document, html = D.documentElement;
  var FILMS = window.SCROLL_FILMS || {};
  var motion = html.classList.contains('motion');
  var mqMobile = window.matchMedia('(max-width: 767px)');
  var STORE_KEY = 'site-motion';

  function clamp(v, a, b) { return v < a ? a : v > b ? b : v; }
  function smooth(t) { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); }
  function $$(sel, root) { return [].slice.call((root || D).querySelectorAll(sel)); }

  /* ---------- Nav: phone menu and motion switch ---------- */
  var nav = D.querySelector('.nav');
  var menuBtn = D.querySelector('.menu-btn');
  if (menuBtn && nav) {
    menuBtn.addEventListener('click', function () {
      var open = !nav.classList.contains('open');
      nav.classList.toggle('open', open);
      menuBtn.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
    $$('.nav-links a').forEach(function (a) {
      a.addEventListener('click', function () { nav.classList.remove('open'); menuBtn.setAttribute('aria-expanded', 'false'); });
    });
  }
  $$('.motion-btn').forEach(function (b) {
    b.setAttribute('aria-pressed', motion ? 'true' : 'false');
    b.addEventListener('click', function () {
      try { localStorage.setItem(STORE_KEY, motion ? 'off' : 'on'); } catch (e) {}
      location.reload();
    });
  });
  if (!motion) { html.classList.remove('in-cover'); return; }

  /* ---------- One film ---------- */
  function Film(el) {
    this.el = el;
    this.name = el.getAttribute('data-film');
    this.canvas = el.querySelector('canvas');
    this.ctx = this.canvas.getContext('2d', { alpha: false });
    this.bg = el.getAttribute('data-bg') || '#111111';
    this.meter = el.querySelector('.film-meter span');
    this.p = 0; this.cur = 0; this.sig = '';
    this.setMode();
  }
  Film.prototype.setMode = function () {
    this.mode = mqMobile.matches && FILMS[this.name].mobile ? 'mobile' : 'desktop';
    this.m = FILMS[this.name][this.mode];
    this.keys = FILMS[this.name].keys || null;
    this.fit = (this.mode === 'mobile' ? this.el.getAttribute('data-fit-m') : this.el.getAttribute('data-fit-d')) || 'cover';
    this.imgs = []; this.ok = []; this.active = 0; this.sig = ''; this.live = false; this.on = false; this.want = 0;
    this.low = null; this.lowOk = false;
    this.gen = (this.gen || 0) + 1;
    this.el.classList.remove('live');
  };
  /* scroll progress (0..1) to frame number, through optional timing keys [[progress, filmPosition], ...]
     so a slow transformation can get more scroll than a quick camera move */
  Film.prototype.frameAt = function (p) {
    var u = p, k = this.keys;
    if (k && k.length > 1) {
      for (var i = 1; i < k.length; i++) {
        if (p <= k[i][0] || i === k.length - 1) {
          var t = (p - k[i - 1][0]) / Math.max(k[i][0] - k[i - 1][0], 1e-6);
          u = k[i - 1][1] + (k[i][1] - k[i - 1][1]) * clamp(t, 0, 1);
          break;
        }
      }
    }
    return clamp(u, 0, 1) * (this.m.count - 1);
  };
  /* a small low-res copy of every frame loads first, so a fast scroll never shows a wrong or blank frame */
  Film.prototype.loadLow = function () {
    if (this.low || !this.m.low) return;
    var self = this, gen = this.gen, img = new Image();
    img.decoding = 'async';
    this.low = img;
    img.onload = function () {
      var fin = function () { if (self.gen !== gen) return; self.lowOk = true; self.sig = ''; schedule(); self.pump(); };
      if (img.decode) img.decode().then(fin, fin); else fin();
    };
    img.onerror = function () { if (self.gen === gen) self.pump(); };
    img.src = 'media/' + this.m.low.file;
  };
  Film.prototype.loadAll = function () {
    if (!this.on) { this.on = true; this.loadLow(); }
    this.pump();
  };
  /* sharp sheets load nearest to the reader first, a little ahead of them, three at a time */
  Film.prototype.pump = function () {
    if (!this.on) return;
    var self = this, n = this.m.sheets.length;
    var keep = this.mode === 'mobile' ? 5 : 10;
    while (this.active < 3) {
      var best = -1, bc = 1e9;
      for (var s = 0; s < n; s++) {
        if (this.imgs[s]) continue;
        var d = s - this.want, c = d >= 0 ? d : -d * 1.6 + 0.5;
        if (d > keep || -d > keep) continue;
        if (c < bc) { bc = c; best = s; }
      }
      if (best < 0) break;
      (function (s, gen) {
        var img = new Image();
        img.decoding = 'async';
        self.imgs[s] = img; self.active++;
        var done = function (ok) {
          if (self.gen !== gen) return;
          self.active--;
          if (ok) { self.ok[s] = true; self.sig = ''; schedule(); if (self.onSheet) self.onSheet(); }
          self.pump();
        };
        img.onload = function () {
          if (img.decode) img.decode().then(function () { done(true); }, function () { done(true); });
          else done(true);
        };
        img.onerror = function () { done(false); };
        img.src = 'media/' + self.m.sheets[s];
      })(best, this.gen);
    }
  };
  /* free memory when the reader is far away (sheets come back from the browser cache) */
  Film.prototype.release = function () {
    if (!this.imgs.length && !this.on) return;
    var low = this.low, lowOk = this.lowOk;
    this.imgs = []; this.ok = []; this.active = 0; this.gen++; this.sig = ''; this.on = false;
    if (lowOk) { this.low = low; this.lowOk = true; } else { this.low = null; this.lowOk = false; }
  };
  Film.prototype.trim = function () {
    var keep = this.mode === 'mobile' ? 5 : 10;
    for (var s = 0; s < this.imgs.length; s++) {
      if (this.ok[s] && Math.abs(s - this.want) > keep) { this.imgs[s] = undefined; this.ok[s] = false; }
    }
  };
  Film.prototype.hiOk = function (f) { return f >= 0 && f < this.m.count && !!this.ok[Math.floor(f / this.m.per)]; };
  Film.prototype.nearest = function (f, max) {
    for (var d = 1; d <= max; d++) {
      if (this.hiOk(f - d)) return f - d;
      if (this.hiOk(f + d)) return f + d;
    }
    return -1;
  };
  Film.prototype.measure = function () {
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    var w = this.canvas.clientWidth, h = this.canvas.clientHeight;
    var W = Math.max(1, Math.round(w * dpr)), H = Math.max(1, Math.round(h * dpr));
    if (this.canvas.width !== W || this.canvas.height !== H) { this.canvas.width = W; this.canvas.height = H; this.sig = ''; }
    this.dpr = dpr; this.cw = w; this.ch = h;
  };
  /* where the frame sits in the canvas */
  Film.prototype.rect = function () {
    var fw = this.m.w, fh = this.m.h, cw = this.cw, ch = this.ch, s, w, h;
    var vh = Math.min(window.innerHeight, ch), navH = nav ? nav.offsetHeight : 0;
    this.feath = 0;
    if (this.fit === 'band') {            /* full width, letterboxed: for a wide film on a phone */
      s = cw / fw; h = fh * s;
      return { x: 0, y: Math.max((vh - h) * 0.32, 64), w: cw, h: h };
    }
    if (this.fit === 'float-right' || this.fit === 'float-top') {   /* film floats beside or above text, edges feathered */
      var bx = this.fit === 'float-right'
        ? { x: cw * 0.34, y: navH, w: cw * 0.66, h: vh - navH - vh * 0.02 }
        : { x: 0, y: navH + 8, w: cw, h: vh * 0.46 };
      var zoom = (this.fit === 'float-right' ? 1.02 : 0.98) + 0.16 * smooth(this.p);
      s = Math.min(bx.w / fw, bx.h / fh) * zoom; w = fw * s; h = fh * s;
      this.feath = 1;
      return { x: bx.x + (bx.w - w) / 2, y: bx.y + (bx.h - h) / 2, w: w, h: h };
    }
    /* cover, with a slow push-in across the section */
    s = Math.max(cw / fw, ch / fh) * (1 + 0.05 * smooth(this.p));
    return { x: (cw - fw * s) / 2, y: (ch - fh * s) / 2, w: fw * s, h: fh * s };
  };
  Film.prototype.feather = function (R, k) {
    var c = this.ctx, hex = this.bg.replace('#', '');
    if (hex.length === 3) hex = hex[0] + hex[0] + hex[1] + hex[1] + hex[2] + hex[2];
    var rgb = parseInt(hex.substr(0, 2), 16) + ',' + parseInt(hex.substr(2, 2), 16) + ',' + parseInt(hex.substr(4, 2), 16);
    var solid = 'rgba(' + rgb + ',1)', clear = 'rgba(' + rgb + ',0)';
    var fe = Math.min(R.w, R.h) * 0.18 * k;
    var x = R.x * k, y = R.y * k, w = R.w * k, hh = R.h * k, g;
    g = c.createLinearGradient(x, 0, x + fe, 0); g.addColorStop(0, solid); g.addColorStop(1, clear); c.fillStyle = g; c.fillRect(x, y, fe, hh);
    g = c.createLinearGradient(x + w, 0, x + w - fe, 0); g.addColorStop(0, solid); g.addColorStop(1, clear); c.fillStyle = g; c.fillRect(x + w - fe, y, fe, hh);
    g = c.createLinearGradient(0, y, 0, y + fe); g.addColorStop(0, solid); g.addColorStop(1, clear); c.fillStyle = g; c.fillRect(x, y, w, fe);
    g = c.createLinearGradient(0, y + hh, 0, y + hh - fe); g.addColorStop(0, solid); g.addColorStop(1, clear); c.fillStyle = g; c.fillRect(x, y + hh - fe, w, fe);
  };
  Film.prototype.draw = function () {
    var f0 = Math.floor(this.cur), a = this.cur - f0, f1 = f0 + 1, src;
    if (this.hiOk(f0)) src = 'h';
    else if (this.lowOk) src = 'l';
    else { var g = this.nearest(f0, 2); if (g < 0) return; f0 = g; a = 0; src = 'h'; }
    if (a < 0.03 || f1 >= this.m.count || (src === 'h' && !this.hiOk(f1))) a = 0;
    var R = this.rect();
    var q = Math.round(a * 20);
    var sig = src + f0 + ':' + q + '|' + Math.round(R.x) + '|' + Math.round(R.y) + '|' + Math.round(R.w) + '|' + this.canvas.width + 'x' + this.canvas.height;
    if (sig === this.sig) return;
    this.sig = sig;
    var k = this.dpr, c = this.ctx, self = this;
    if (R.x > 0.5 || R.y > 0.5 || R.x + R.w < this.cw - 0.5 || R.y + R.h < this.ch - 0.5) {
      c.fillStyle = this.bg; c.fillRect(0, 0, this.canvas.width, this.canvas.height);
    }
    c.imageSmoothingEnabled = true; c.imageSmoothingQuality = 'high';
    var put = function (f) {
      if (src === 'h') {
        var per = self.m.per;
        c.drawImage(self.imgs[Math.floor(f / per)], 0, (f % per) * self.m.h, self.m.w, self.m.h, R.x * k, R.y * k, R.w * k, R.h * k);
      } else {
        var L = self.m.low;
        c.drawImage(self.low, (f % L.cols) * L.w, Math.floor(f / L.cols) * L.h, L.w, L.h, R.x * k, R.y * k, R.w * k, R.h * k);
      }
    };
    try {
      c.globalAlpha = 1; put(f0);
      if (q > 0) { c.globalAlpha = q / 20; put(f1); c.globalAlpha = 1; }   /* blend between neighbouring frames */
    } catch (e) { c.globalAlpha = 1; return; }
    if (this.feath) this.feather(R, k);
    this.el.setAttribute('data-f', f0);
    this.el.setAttribute('data-src', src);
    if (!this.live && (src === 'h' || this.p > 0.02)) { this.live = true; this.el.classList.add('live'); if (this.onLive) this.onLive(); }
  };

  var films = $$('.film[data-film]').filter(function (el) { return FILMS[el.getAttribute('data-film')] && el.querySelector('canvas'); }).map(function (el) { return new Film(el); });
  var cover = films.filter(function (f) { return f.el.hasAttribute('data-cover'); })[0] || films[0];

  /* ---------- Every scroll section: progress, timed captions, fades, entry reveal ---------- */
  var chapters = $$('.ch').map(function (el) {
    return {
      el: el,
      film: films.filter(function (f) { return f.el === el; })[0] || null,
      sticky: el.querySelector('.film-sticky, .pin'),
      expand: el.hasAttribute('data-expand'),
      ranges: $$('[data-range]', el).map(function (b) {
        var r = b.getAttribute('data-range').split(',');
        return { el: b, a: +r[0], b: +r[1], on: null };
      }),
      fades: $$('[data-fadeout]', el),
      p: 0, cp: ''
    };
  });

  /* ---------- Loader: hides once the cover film can draw ---------- */
  var loader = D.querySelector('.loader'), bar = D.querySelector('.loader-bar span');
  var loaderDone = false;
  function finishLoader() {
    if (loaderDone) return; loaderDone = true;
    if (bar) bar.style.width = '100%';
    setTimeout(function () { if (loader) loader.classList.add('done'); }, 250);
  }
  if (cover) {
    var firstN = Math.max(1, Math.ceil(15 / cover.m.per));
    cover.onSheet = function () {
      var n = 0; for (var i = 0; i < firstN; i++) if (cover.ok[i]) n++;
      if (bar) bar.style.width = Math.round(n / firstN * 100) + '%';
    };
    cover.onLive = function () { setTimeout(finishLoader, 300); };
  } else { finishLoader(); }
  setTimeout(finishLoader, 4000);

  /* ---------- Main tick ---------- */
  var progressBar = D.querySelector('.progress span');
  var para = $$('[data-speed]');
  var darkZones = $$('[data-nav-dark]');
  var ticking = false;
  function schedule() { if (!ticking) { ticking = true; requestAnimationFrame(tick); } }
  function tick() {
    ticking = false;
    var vh = window.innerHeight, again = false;
    var docH = html.scrollHeight - vh;
    /* nav switches to its light-on-dark style over any element marked data-nav-dark */
    var dark = false;
    for (var z = 0; z < darkZones.length; z++) {
      var zr = darkZones[z].getBoundingClientRect();
      if (zr.top <= 30 && zr.bottom > 30) { dark = true; break; }
    }
    html.classList.toggle('nav-dark', dark);
    if (progressBar) progressBar.style.transform = 'scaleX(' + clamp(window.scrollY / Math.max(docH, 1), 0, 1).toFixed(4) + ')';
    if (cover) {
      var cr = cover.el.getBoundingClientRect(), cp0 = clamp(-cr.top / Math.max(cover.el.offsetHeight - vh, 1), 0, 1);
      html.classList.toggle('in-cover', cp0 < 0.97 && cr.top <= 1);
    }
    for (var c = 0; c < chapters.length; c++) {
      var ch = chapters[c], r = ch.el.getBoundingClientRect();
      if (ch.film && (r.bottom < -vh * 2.5 || r.top > vh * 3.5)) ch.film.release();
      else if (ch.film && r.bottom > -vh * 1.2 && r.top < vh * 2.2) ch.film.loadAll();
      if (r.bottom < -vh || r.top > vh * 2) continue;
      ch.p = clamp(-r.top / Math.max(ch.el.offsetHeight - vh, 1), 0, 1);

      if (ch.expand && ch.sticky) {   /* section grows from a rounded card to full screen as it arrives */
        var e = smooth(1 - r.top / vh), ins = (1 - e) * 5, rad = (1 - e) * 40;
        var cp = e >= 1 ? 'none' : 'inset(' + ins.toFixed(2) + '% ' + (ins * 0.8).toFixed(2) + '% 0 round ' + rad.toFixed(1) + 'px)';
        if (cp !== ch.cp) { ch.sticky.style.clipPath = cp; ch.cp = cp; }
      }
      for (var j = 0; j < ch.ranges.length; j++) {
        var b = ch.ranges[j], on = ch.p >= b.a && ch.p <= b.b;
        if (on !== b.on) { b.on = on; b.el.classList.toggle('on', on); }
      }
      for (var k = 0; k < ch.fades.length; k++) {
        var lim = +ch.fades[k].getAttribute('data-fadeout'), o = 1 - smooth(ch.p / lim);
        ch.fades[k].style.opacity = o.toFixed(3);
        ch.fades[k].style.transform = 'translateY(' + (-40 * (1 - o)).toFixed(1) + 'px) scale(' + (1 - 0.06 * (1 - o)).toFixed(3) + ')';
        ch.fades[k].style.visibility = o < 0.01 ? 'hidden' : '';
      }
      var s = ch.film;
      if (s) {
        s.p = ch.p;
        var target = s.frameAt(s.p), d = target - s.cur, rt = Math.round(target);
        var w = Math.floor(rt / s.m.per); if (w !== s.want) { s.want = w; s.trim(); s.pump(); }
        if (Math.abs(d) < 0.02) s.cur = rt;
        else if (Math.abs(d) < 0.5 && Math.abs(rt - s.cur) < 0.5) { s.cur += (rt - s.cur) * 0.35; again = true; }
        else { s.cur += d * 0.22; again = true; }   /* eases toward the target frame: smooth without a scroll library */
        s.measure(); s.draw();
        if (s.meter) s.meter.style.transform = 'scaleX(' + s.p.toFixed(4) + ')';
      }
    }
    for (var pq = 0; pq < para.length; pq++) {
      var el = para[pq], pr = el.parentElement.getBoundingClientRect();
      if (pr.bottom < -200 || pr.top > vh + 200) continue;
      el.style.transform = 'translate3d(0,' + ((pr.top + pr.height / 2 - vh / 2) * +el.getAttribute('data-speed')).toFixed(1) + 'px,0)';
    }
    if (again) schedule();
  }

  /* ---------- Loading order: cover first, then every film's low-res copy, then sharp frames as needed ---------- */
  if (cover) cover.loadAll();
  window.addEventListener('load', function () { films.forEach(function (f) { f.loadLow(); }); });
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        films.forEach(function (f) { if (f.el === en.target) f.loadAll(); });
      });
    }, { rootMargin: '100% 0px 100% 0px' });
    films.forEach(function (f) { io.observe(f.el); });
  } else {
    films.forEach(function (f) { f.loadAll(); });
  }

  window.addEventListener('scroll', schedule, { passive: true });
  window.addEventListener('resize', function () {
    films.forEach(function (f) {
      var wantMobile = mqMobile.matches && !!FILMS[f.name].mobile;
      if ((f.mode === 'mobile') !== wantMobile) {
        f.setMode();
        if (f === cover || f.el.getBoundingClientRect().top < window.innerHeight * 2) f.loadAll();
      }
      f.sig = '';
    });
    schedule();
  });
  schedule();
})();
