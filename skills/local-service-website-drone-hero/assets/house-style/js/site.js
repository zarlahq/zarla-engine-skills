(function () {
  document.documentElement.classList.remove('no-js');

  // Menu button for tablets and phones (the links themselves are in the page's own nav)
  var header = document.querySelector('.site-header');
  var nav = header && header.querySelector('.main-nav');
  var cta = header && header.querySelector('.header-cta');
  if (nav && cta) {
    nav.id = nav.id || 'main-nav';
    var menuBtn = document.createElement('button');
    menuBtn.type = 'button';
    menuBtn.className = 'menu-btn';
    menuBtn.setAttribute('aria-controls', nav.id);
    menuBtn.innerHTML = '<svg class="i-open" aria-hidden="true" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M4 7h16M4 12h16M4 17h16"/></svg>' +
      '<svg class="i-close" aria-hidden="true" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M6 6l12 12M18 6L6 18"/></svg>';
    cta.appendChild(menuBtn);
    var navCta = document.createElement('a');
    navCta.className = 'btn btn-primary nav-cta';
    navCta.href = '#quote';
    // The drawer button's words come from data-cta on the nav, or else from the header button
    var headerBtn = cta.querySelector('.header-btn');
    navCta.textContent = nav.getAttribute('data-cta') || (headerBtn && headerBtn.textContent.trim()) || 'Get a Free Quote';
    nav.appendChild(navCta);
    var setMenu = function (open) {
      header.classList.toggle('menu-open', open);
      menuBtn.setAttribute('aria-expanded', open ? 'true' : 'false');
      menuBtn.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
    };
    setMenu(false);
    menuBtn.addEventListener('click', function () { setMenu(!header.classList.contains('menu-open')); });
    nav.addEventListener('click', function (e) { if (e.target.closest('a')) setMenu(false); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape') setMenu(false); });
    window.addEventListener('resize', function () { if (window.innerWidth > 980) setMenu(false); });
  }

  // Dropdowns in the main menu: clicking or tapping a top-level label opens its dropdown (no hover)
  var dropItems = Array.prototype.slice.call(document.querySelectorAll('.nav-item.has-drop'));
  var closeDrops = function (except) {
    dropItems.forEach(function (it) {
      if (it === except) return;
      it.classList.remove('open');
      var b = it.querySelector('.nav-toggle'); if (b) b.setAttribute('aria-expanded', 'false');
    });
  };
  dropItems.forEach(function (it) {
    var b = it.querySelector('.nav-toggle');
    if (!b) return;
    b.addEventListener('click', function (e) {
      e.preventDefault();
      e.stopPropagation();
      var open = !it.classList.contains('open');
      closeDrops(it);
      it.classList.toggle('open', open);
      b.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
  });
  document.addEventListener('click', function (e) { if (!e.target.closest('.nav-item')) closeDrops(); });
  document.addEventListener('keydown', function (e) {
    if (e.key !== 'Escape') return;
    var inNav = document.activeElement && document.activeElement.closest && document.activeElement.closest('.nav-item');
    closeDrops();
    if (inNav) { var t = inNav.querySelector('.nav-toggle'); if (t) t.focus(); }
  });

  // "Swipe for more" hint under the rows that scroll sideways on phones
  document.querySelectorAll('.intent-grid, .project-grid, .gallery').forEach(function (g) {
    var hint = document.createElement('p');
    hint.className = 'swipe-hint';
    hint.setAttribute('aria-hidden', 'true');
    hint.textContent = 'Swipe for more →';
    g.parentNode.insertBefore(hint, g.nextSibling);
  });

  // Two-step quote form (the form itself is sent by the browser as a plain form)
  var form = document.querySelector('.quote form');
  if (form) {
    form.classList.add('steps-on');
    var stepLabel = document.querySelector('.quote-step');
    var chosenName = form.querySelector('.chosen strong');
    var show = function (n) {
      form.classList.toggle('show-2', n === 2);
      if (stepLabel) stepLabel.textContent = 'Step ' + n + ' of 2';
      if (n === 2) {
        var picked = form.querySelector('input[name="service"]:checked');
        if (chosenName && picked) chosenName.textContent = picked.value;
        var first = form.querySelector('input[name="name"]');
        if (first) first.focus();
      }
    };
    form.querySelector('.js-next').addEventListener('click', function () { show(2); });
    form.querySelector('.js-back').addEventListener('click', function () { show(1); });
    document.querySelectorAll('[data-service]').forEach(function (a) {
      a.addEventListener('click', function () {
        var input = form.querySelector('input[name="service"][value="' + a.getAttribute('data-service') + '"]');
        if (input) input.checked = true;
        show(1);
      });
    });
  }

  // Review slider
  var slides = Array.prototype.slice.call(document.querySelectorAll('.slide'));
  if (slides.length > 1) {
    var dots = Array.prototype.slice.call(document.querySelectorAll('.dots button'));
    var counter = document.querySelector('.counter');
    var i = 0;
    var go = function (n) {
      i = (n + slides.length) % slides.length;
      slides.forEach(function (s, k) { s.classList.toggle('active', k === i); s.setAttribute('aria-hidden', k === i ? 'false' : 'true'); });
      dots.forEach(function (d, k) { d.setAttribute('aria-current', k === i ? 'true' : 'false'); });
      if (counter) counter.textContent = '0' + (i + 1) + ' / 0' + slides.length;
    };
    var prevBtn = document.querySelector('.circle.prev'), nextBtn = document.querySelector('.circle.next');
    if (prevBtn) prevBtn.addEventListener('click', function () { go(i - 1); });
    if (nextBtn) nextBtn.addEventListener('click', function () { go(i + 1); });
    dots.forEach(function (d, k) { d.addEventListener('click', function () { go(k); }); });
    go(0);
  }

  // Make sure the hero video plays muted on every browser
  var v = document.querySelector('.hero-video');
  if (v) { v.muted = true; var p = v.play && v.play(); if (p && p.catch) p.catch(function () {}); }
})();
