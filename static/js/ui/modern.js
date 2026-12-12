/* NOOGBLOCK MODERN -- the "M" interface.

   Public contract (other scripts rely on exactly this):

     BHUI.get()               'modern' | 'classic' (what <html data-ui> says)
     BHUI.set(ui, opts)       switch; opts.persist === false skips the
                              account write (used by the counts poll when
                              another device made the change); opts.from is
                              the element the switch came from (animations)
     BHUI.toggle(opts)        flip it
     document 'bh:uichange'   CustomEvent, detail {ui, from}

   Every [data-ui-toggle] button is bound here.  The choice is remembered in
   the same three places as the theme: the bh_ui cookie (read by the server,
   so the next page's first byte is already right), localStorage (for a
   browser that refuses cookies) and, signed in on the kids' site, the
   account (POST /api/settings/ui) so a phone and a desktop agree.

   A page that exists as two different pages (the family landing page:
   <html data-ui-href-classic=... data-ui-href-modern=...>) is navigated to
   its other telling instead of re-skinned in place.

   Helpers for the other modern sheets and scripts (all safe to call in
   either look; the modern-only ones do nothing in classic):

     BHUI.motion()            false under prefers-reduced-motion
     BHUI.transition(fn, from) run fn() as a View Transition: a circle that
                              grows from `from` (an element, or {x, y}), or a
                              cross-fade with no `from`; plain fn() when the
                              browser has none or motion is reduced
     BHUI.toast(text, kind, opts)  kind 'ok' | 'bad' | 'info' | 'warn';
                              Site.toast where it exists, else a modern toast
     BHUI.reveal(root)        deal in [data-m-reveal]/.panel/[data-m-stagger]
                              children under root (content added after load)
     BHUI.count(el, to, opts) count el's number up (or down) to `to`;
                              opts {from, duration, format(n)}

   The interaction layer below (scroll reveal, the smart header, the phone
   sheet, the wallet count, the cursor light, tilt) runs only in the modern
   look, starts on load and on bh:uichange to modern, and is torn down on
   the way back to classic.  On the Game View (#game-root) only the switch
   itself runs. */
(function (global) {
  'use strict';

  var doc = global.document;
  if (!doc) return;
  var root = doc.documentElement;
  var KEY = 'blockhaven.ui';
  var COOKIE = 'bh_ui';

  function get() {
    return root.getAttribute('data-ui') === 'modern' ? 'modern' : 'classic';
  }

  function onGamePage() { return !!doc.getElementById('game-root'); }

  function reduced() {
    try {
      return !!(global.matchMedia && global.matchMedia('(prefers-reduced-motion: reduce)').matches);
    } catch (e) { return false; }
  }

  function writeCookie(ui) {
    try {
      doc.cookie = COOKIE + '=' + ui + '; Path=/; Max-Age=31536000; SameSite=Lax' +
        (global.location && global.location.protocol === 'https:' ? '; Secure' : '');
    } catch (e) { /* cookies refused: localStorage still has it */ }
  }

  function remember(ui, persist) {
    try { global.localStorage.setItem(KEY, ui); } catch (e) { /* private mode */ }
    writeCookie(ui);
    var BH = global.BH;
    if (persist === false || !BH || !BH.user) return;
    // signed in on the kids' site: keep it on the account too
    try {
      if (global.Site && global.Site.post) {
        global.Site.post('/api/settings/ui', { ui: ui }).catch(function () {});
      } else if (global.fetch) {
        global.fetch('/api/settings/ui', {
          method: 'POST', credentials: 'same-origin',
          headers: { 'Content-Type': 'application/json', 'X-CSRF-Token': BH.csrf || '',
                     'X-Requested-With': 'fetch' },
          body: JSON.stringify({ ui: ui })
        }).catch(function () {});
      }
    } catch (e) { /* the cookie already carries it */ }
  }

  function syncButtons() {
    var on = get() === 'modern';
    var buttons = doc.querySelectorAll('[data-ui-toggle]');
    for (var i = 0; i < buttons.length; i++) {
      buttons[i].setAttribute('aria-pressed', on ? 'true' : 'false');
      buttons[i].title = on ? 'Back to the classic look' : 'Try the modern look';
    }
  }

  function syncThemeColor() {
    var meta = doc.querySelector('meta[name="theme-color"]');
    if (!meta) return;
    var modern = get() === 'modern';
    var theme = root.getAttribute('data-theme') || 'auto';
    var dark = theme === 'dark' || (theme === 'auto' && (modern ||
      (global.matchMedia && global.matchMedia('(prefers-color-scheme: dark)').matches)));
    var value = meta.getAttribute((modern ? 'data-modern-' : 'data-') + (dark ? 'dark' : 'light'));
    if (value) meta.setAttribute('content', value);
  }

  function apply(ui, from) {
    root.setAttribute('data-ui', ui);
    // a pinned-light family conversion page reads dark-ish in modern
    if (root.getAttribute('data-theme-pinned') === '1') {
      root.setAttribute('data-theme', ui === 'modern' ? 'dark' : 'light');
    }
    if (global.BH) global.BH.ui = ui;
    syncButtons();
    syncThemeColor();
    // the classic theme toggles show dark-or-not, which modern changes
    if (global.Site && global.Site.setTheme && global.Site.theme) {
      var buttons = doc.querySelectorAll('.themetoggle');
      var dark = global.Site.isDark();
      for (var i = 0; i < buttons.length; i++) buttons[i].setAttribute('aria-pressed', dark ? 'true' : 'false');
    }
    if (global.FAM && global.FAM.effectiveDark) {
      var fam = doc.querySelectorAll('[data-theme-toggle]');
      for (var j = 0; j < fam.length; j++) fam[j].setAttribute('aria-pressed', global.FAM.effectiveDark() ? 'true' : 'false');
    }
    if (global.Thumbs && global.Thumbs.retheme) {
      try { global.Thumbs.retheme(); } catch (e) { /* previews repaint next frame */ }
    }
    var event;
    try {
      event = new global.CustomEvent('bh:uichange', { detail: { ui: ui, from: from || null } });
    } catch (e) {
      event = doc.createEvent('CustomEvent');
      event.initCustomEvent('bh:uichange', false, false, { ui: ui, from: from || null });
    }
    doc.dispatchEvent(event);
  }

  // ------------------------------------------------------------ transitions
  /* The switch is a circle of the new look growing out of the button that
     asked for it (View Transitions); with no button it is a cross-fade, and
     with no View Transitions a quick fade of the page.  Reduced motion: an
     instant swap.  The rules the browser needs for this are injected here,
     so the same works on every page that loads this file. */
  var VT_CSS =
    'html.m-vt-circle *,html.m-vt-fade *{view-transition-name:none!important}' +
    'html.m-vt-circle::view-transition-old(root),html.m-vt-circle::view-transition-new(root)' +
    '{animation:none!important;mix-blend-mode:normal}' +
    'html.m-vt-circle::view-transition-old(root){z-index:1}' +
    'html.m-vt-circle::view-transition-new(root){z-index:2}' +
    'html.m-vt-fade::view-transition-old(root){animation:220ms ease both m-vtx-out!important}' +
    'html.m-vt-fade::view-transition-new(root){animation:320ms cubic-bezier(.16,1,.3,1) both m-vtx-in!important}' +
    '@keyframes m-vtx-out{to{opacity:0}}@keyframes m-vtx-in{from{opacity:0}}';

  function ensureTransitionCSS() {
    if (doc.getElementById('m-vt-style') || !doc.head) return;
    var style = doc.createElement('style');
    style.id = 'm-vt-style';
    style.textContent = VT_CSS;
    doc.head.appendChild(style);
  }

  function pointOf(from) {
    if (!from) return null;
    if (typeof from.x === 'number' && typeof from.y === 'number' && !from.getBoundingClientRect) return from;
    if (!from.getBoundingClientRect) return null;
    var r = from.getBoundingClientRect();
    if (!r.width && !r.height) return null;
    return { x: r.left + r.width / 2, y: r.top + r.height / 2 };
  }

  function transition(update, from) {
    var point = pointOf(from);
    if (reduced() || doc.hidden || !doc.body) { update(); return; }
    if (typeof doc.startViewTransition !== 'function') {
      update();
      try {
        doc.body.animate([{ opacity: 0.35 }, { opacity: 1 }], { duration: 300, easing: 'ease-out' });
      } catch (e) { /* no Web Animations either: the swap was instant */ }
      return;
    }
    ensureTransitionCSS();
    var cls = point ? 'm-vt-circle' : 'm-vt-fade';
    root.classList.add(cls);
    var vt;
    try {
      vt = doc.startViewTransition(function () { update(); });
    } catch (e) {
      root.classList.remove(cls);
      update();
      return;
    }
    function done() { root.classList.remove(cls); }
    if (point) {
      vt.ready.then(function () {
        var w = global.innerWidth, h = global.innerHeight;
        var radius = Math.ceil(Math.sqrt(Math.pow(Math.max(point.x, w - point.x), 2) +
                                         Math.pow(Math.max(point.y, h - point.y), 2)));
        var at = ' at ' + Math.round(point.x) + 'px ' + Math.round(point.y) + 'px)';
        root.animate({ clipPath: ['circle(0px' + at, 'circle(' + radius + 'px' + at] },
          { duration: 680, easing: 'cubic-bezier(.65, 0, .35, 1)',
            pseudoElement: '::view-transition-new(root)' });
      }).catch(function () {});
    }
    vt.finished.then(done, done);
  }

  function set(ui, opts) {
    opts = opts || {};
    ui = ui === 'modern' ? 'modern' : 'classic';
    remember(ui, opts.persist);
    var href = root.getAttribute('data-ui-href-' + ui);
    if (href) {
      // two different pages: go to the other telling
      if (global.location) global.location.href = href;
      return;
    }
    if (ui === get()) { syncButtons(); return; }
    // the Game View swaps in place: its canvas is busy enough
    if (opts.animate === false || onGamePage()) { apply(ui, opts.from); return; }
    transition(function () { apply(ui, opts.from); }, opts.from);
  }

  function toggle(opts) {
    set(get() === 'modern' ? 'classic' : 'modern', opts);
  }

  // ------------------------------------------------------------- helpers
  function number(text) {
    var n = parseFloat(String(text == null ? '' : text).replace(/[^0-9.\-]/g, ''));
    return isNaN(n) ? null : n;
  }

  function formatNumber(n) {
    return Math.round(n).toLocaleString();
  }

  /* Count an element's number to `to`.  Writes only text, keeps the
     locale's separators, and lands exactly on the target. */
  function count(el, to, opts) {
    if (!el) return;
    opts = opts || {};
    var from = opts.from != null ? opts.from : (number(el.textContent) || 0);
    var fmt = opts.format || formatNumber;
    var write = opts.write || function (text) { el.textContent = text; };
    if (el.__mCount) global.cancelAnimationFrame(el.__mCount);
    if (reduced() || from === to || !global.requestAnimationFrame) { write(fmt(to)); return; }
    var duration = opts.duration || Math.min(1400, 600 + Math.log(Math.abs(to - from) + 1) * 90);
    var start = global.performance && global.performance.now ? global.performance.now() : Date.now();
    function frame(now) {
      var p = Math.min(1, (now - start) / duration);
      var eased = 1 - Math.pow(1 - p, 4);
      write(fmt(from + (to - from) * eased));
      if (p < 1) el.__mCount = global.requestAnimationFrame(frame);
      else el.__mCount = 0;
    }
    el.__mCount = global.requestAnimationFrame(frame);
  }

  function toast(text, kind, opts) {
    opts = opts || {};
    if (global.Site && global.Site.toast) return global.Site.toast(text, kind);
    var wrap = doc.getElementById('m-toasts');
    if (!wrap) {
      wrap = doc.createElement('div');
      wrap.id = 'm-toasts';
      wrap.className = 'm-toasts';
      wrap.setAttribute('aria-live', 'polite');
      doc.body.appendChild(wrap);
    }
    var el = doc.createElement('div');
    el.className = 'm-toast is-' + (kind || 'ok');
    el.setAttribute('role', kind === 'bad' ? 'alert' : 'status');
    el.textContent = text;
    wrap.appendChild(el);
    setTimeout(function () {
      el.classList.add('m-out');
      setTimeout(function () { if (el.parentNode) el.parentNode.removeChild(el); }, 320);
    }, opts.duration || 3400);
    return el;
  }

  // ===================================================== interaction layer
  var M = { on: false, cleanups: [], io: null };

  function listen(target, type, fn, options) {
    if (!target) return;
    target.addEventListener(type, fn, options || false);
    M.cleanups.push(function () { target.removeEventListener(type, fn, options || false); });
  }

  function media(query) {
    try { return global.matchMedia(query).matches; } catch (e) { return false; }
  }
  function phone() { return media('(max-width: 860px)'); }
  function finePointer() { return media('(hover: hover) and (pointer: fine)'); }

  /* cross-document View Transitions: opted into while the page is modern */
  function setPageTransitions(on) {
    var tag = doc.getElementById('m-vt-nav');
    if (on && !tag && doc.head) {
      tag = doc.createElement('style');
      tag.id = 'm-vt-nav';
      tag.textContent = '@media (prefers-reduced-motion: no-preference){@view-transition{navigation:auto}}';
      doc.head.appendChild(tag);
    } else if (!on && tag && tag.parentNode) {
      tag.parentNode.removeChild(tag);
    }
  }

  // ------------------------------------------------------------- reveal
  var REVEAL = '.m-main .panel, [data-m-reveal], [data-m-stagger] > *';
  var SKIP = '.modal-scrim, .dock, #main-nav, .m-tabbar, .topbar';
  /* A browser driven by automation (a screenshot, a test) never scrolls the
     way a reader does, and a full-page capture would show the cards still
     waiting below the fold: there they are simply shown.  The first
     screen's entrance still plays. */
  var automated = !!(global.navigator && global.navigator.webdriver);

  function revealEnd(event) {
    var el = event.currentTarget;
    if (event.target !== el) return;
    el.removeEventListener('animationend', revealEnd);
    el.classList.remove('m-rv', 'm-in');
    el.style.removeProperty('--m-delay');
  }

  function playIn(list) {
    list.forEach(function (el, i) {
      el.style.setProperty('--m-delay', Math.min(i, 7) * 55 + 'ms');
      el.addEventListener('animationend', revealEnd);
      el.classList.add('m-rv', 'm-in');
    });
  }

  function onEnter(entries) {
    var batch = [];
    entries.forEach(function (entry) {
      if (!entry.isIntersecting) return;
      M.io.unobserve(entry.target);
      batch.push(entry.target);
    });
    batch.sort(function (a, b) {
      var ra = a.getBoundingClientRect(), rb = b.getBoundingClientRect();
      return (ra.top - rb.top) || (ra.left - rb.left);
    });
    playIn(batch);
    batch.forEach(startCount);
  }

  /* Deal in what is under `scope`: the first screen now (staggered, when the
     page is entering), the rest as it scrolls into view. */
  function reveal(scope, entering) {
    if (!M.on || reduced() || !('IntersectionObserver' in global)) return;
    if (!M.io) M.io = new IntersectionObserver(onEnter, { rootMargin: '0px 0px -6% 0px', threshold: 0.01 });
    var nodes = (scope || doc).querySelectorAll(REVEAL);
    var vh = global.innerHeight || 800;
    var now = [];
    for (var i = 0; i < nodes.length; i++) {
      var el = nodes[i];
      if (el.__mSeen || el.closest(SKIP)) continue;
      // a card inside something that is itself revealed comes in with it
      // (the children of a [data-m-stagger] list are the exception: they
      // are dealt in one after another, after their container)
      var host = el.parentElement;
      var parent = host && !host.hasAttribute('data-m-stagger') && host.closest(REVEAL);
      if (parent && !parent.closest(SKIP)) continue;
      el.__mSeen = true;
      var r = el.getBoundingClientRect();
      var visible = r.bottom > 0 && r.top < vh;
      if (visible) {
        if (entering) now.push(el);
      } else if (!automated) {
        el.classList.add('m-rv');
        M.io.observe(el);
      }
    }
    playIn(now);
    now.forEach(startCount);
  }

  /* The cards the page's own inline script dealt in before this file loaded
     (partials/foot.html): the ones still waiting below the fold are watched
     from here on; the ones already entering are tidied when they land. */
  function adopt() {
    var marked = doc.querySelectorAll('.m-rv');
    if (!marked.length) return;
    if (!('IntersectionObserver' in global)) { revealAll(); return; }
    if (!M.io) M.io = new IntersectionObserver(onEnter, { rootMargin: '0px 0px -6% 0px', threshold: 0.01 });
    for (var i = 0; i < marked.length; i++) {
      var el = marked[i];
      el.__mSeen = true;
      if (!el.classList.contains('m-in')) { M.io.observe(el); continue; }
      var running = false;
      try { running = el.getAnimations().length > 0; } catch (e) { running = false; }
      if (running) el.addEventListener('animationend', revealEnd);
      else { el.classList.remove('m-rv', 'm-in'); el.style.removeProperty('--m-delay'); }
      startCount(el);          // its numbers count in with it
    }
  }

  function revealAll() {
    var pending = doc.querySelectorAll('.m-rv');
    for (var i = 0; i < pending.length; i++) {
      pending[i].classList.remove('m-rv', 'm-in');
      pending[i].style.removeProperty('--m-delay');
    }
  }

  // ------------------------------------------------------------- counts
  function startCount(el) {
    var list = [];
    if (el.hasAttribute && el.hasAttribute('data-m-count')) list.push(el);
    if (el.querySelectorAll) {
      var inner = el.querySelectorAll('[data-m-count]');
      for (var i = 0; i < inner.length; i++) list.push(inner[i]);
    }
    list.forEach(function (node) {
      if (node.__mCounted) return;
      node.__mCounted = true;
      var target = number(node.getAttribute('data-m-count'));
      if (target == null) target = number(node.textContent);
      if (target == null) return;
      var from = number(node.getAttribute('data-m-count-from')) || 0;
      count(node, target, { from: from });
    });
  }

  function initCounts() {
    var all = doc.querySelectorAll('[data-m-count]');
    if (!all.length) return;
    if (reduced() || !('IntersectionObserver' in global)) return;
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        io.unobserve(entry.target);
        startCount(entry.target);
      });
    }, { threshold: 0.4 });
    for (var i = 0; i < all.length; i++) {
      // the ones inside a card wait for the card; the rest for themselves
      if (!all[i].closest('.m-rv')) io.observe(all[i]);
    }
    M.cleanups.push(function () { io.disconnect(); });
  }

  // ------------------------------------------------- the smart header
  /* The bar always stays; the tab row under it (desktop) and the bar itself
     (phone) step aside while you scroll down and come back the moment you
     scroll up.  html.m-scrolled lends the bar its shadow. */
  function initHeader() {
    var bar = doc.querySelector('.topbar');
    if (!bar) return;
    var nav = doc.getElementById('main-nav');
    var lastY = global.pageYOffset || 0;
    var scrolled = false, ticking = false;
    function update() {
      ticking = false;
      var y = Math.max(0, global.pageYOffset || 0);
      var s = y > 4;
      if (s !== scrolled) { scrolled = s; root.classList.toggle('m-scrolled', s); }
      var dy = y - lastY;
      if (Math.abs(dy) < 8 && y > 120) return;
      var limit = phone() ? 160 : 220;
      var t = dy > 0 && y > limit && !root.classList.contains('m-sheet-open') &&
        !(nav && nav.contains(doc.activeElement)) && !bar.contains(doc.activeElement);
      // (read back from <html>: opening the sheet untucks it from elsewhere)
      if (t !== root.classList.contains('m-nav-tuck')) root.classList.toggle('m-nav-tuck', t);
      lastY = y;
    }
    listen(global, 'scroll', function () {
      if (!ticking) { ticking = true; global.requestAnimationFrame(update); }
    }, { passive: true });
    M.cleanups.push(function () { root.classList.remove('m-scrolled', 'm-nav-tuck'); });
    update();
  }

  // -------------------------------------------- the tab row (desktop)
  function initTabRow() {
    var nav = doc.getElementById('main-nav');
    var wrap = nav && nav.querySelector('.wrap');
    if (!wrap) return;
    var ind = doc.createElement('span');
    ind.className = 'm-hover-ind';
    ind.setAttribute('aria-hidden', 'true');
    wrap.insertBefore(ind, wrap.firstChild);
    M.cleanups.push(function () {
      if (ind.parentNode) ind.parentNode.removeChild(ind);
      wrap.classList.remove('m-ind-on', 'm-ind-snap');
      nav.classList.remove('m-overflow', 'm-at-start', 'm-at-end');
    });
    function place(a) {
      if (!a || a.classList.contains('off') || phone()) { wrap.classList.remove('m-ind-on'); return; }
      var snap = !wrap.classList.contains('m-ind-on');
      if (snap) wrap.classList.add('m-ind-snap');
      ind.style.width = a.offsetWidth + 'px';
      ind.style.transform = 'translateX(' + a.offsetLeft + 'px)';
      if (snap) { void ind.offsetWidth; wrap.classList.remove('m-ind-snap'); }
      wrap.classList.add('m-ind-on');
    }
    listen(wrap, 'pointerover', function (event) {
      if (event.pointerType && event.pointerType !== 'mouse') return;
      var a = event.target.closest ? event.target.closest('a') : null;
      if (a && a.parentNode === wrap) place(a);
    });
    listen(wrap, 'pointerleave', function () { wrap.classList.remove('m-ind-on'); });
    function fit() {
      if (phone()) { nav.classList.remove('m-overflow'); return; }
      var over = wrap.scrollWidth > wrap.clientWidth + 2;
      nav.classList.toggle('m-overflow', over);
      nav.classList.toggle('m-at-start', wrap.scrollLeft < 4);
      nav.classList.toggle('m-at-end', wrap.scrollLeft + wrap.clientWidth >= wrap.scrollWidth - 4);
    }
    listen(global, 'resize', fit, { passive: true });
    listen(wrap, 'scroll', fit, { passive: true });
    fit();
    // the current tab in view when the row has to scroll
    var on = wrap.querySelector('a.on');
    if (on && nav.classList.contains('m-overflow') && on.offsetLeft + on.offsetWidth > wrap.clientWidth) {
      wrap.scrollLeft = on.offsetLeft - 48;
      fit();
    }
  }

  // ----------------------------------------- "More": the sheet (phones)
  /* The tab strip (#main-nav) is the sheet.  site.js owns its open state
     through #nav-toggle, exactly as for the classic burger; "More" asks the
     same button, so there is only ever one source of truth. */
  function initSheet() {
    var nav = doc.getElementById('main-nav');
    var navToggle = doc.getElementById('nav-toggle');
    var more = doc.querySelector('[data-m-more]');
    if (!nav || !navToggle) return;
    var sheet = nav.querySelector('.wrap');
    var locked = false, savedOverflow = '';
    function isOpen() { return nav.classList.contains('open'); }
    function setOpen(open) { if (isOpen() !== open) navToggle.click(); }
    function lock(on) {
      if (on === locked) return;
      locked = on;
      if (on) { savedOverflow = doc.body.style.overflow; doc.body.style.overflow = 'hidden'; }
      else doc.body.style.overflow = savedOverflow;
    }
    function sync() {
      var open = isOpen() && phone();
      if (more) more.setAttribute('aria-expanded', open ? 'true' : 'false');
      root.classList.toggle('m-sheet-open', open);
      lock(open);
      if (open) {
        root.classList.remove('m-nav-tuck');
        nav.style.removeProperty('--m-sheet-drag');
        // a sheet that fits takes the drag itself; a long one keeps its scroll
        if (sheet) sheet.style.touchAction = sheet.scrollHeight > sheet.clientHeight + 2 ? 'pan-y' : 'none';
        if (sheet && !sheet.hasAttribute('tabindex')) sheet.setAttribute('tabindex', '-1');
        if (sheet && doc.activeElement === more) {
          try { sheet.focus({ preventScroll: true }); } catch (e) { sheet.focus(); }
        }
      }
    }
    if (more) {
      listen(more, 'click', function (event) {
        event.preventDefault();
        event.stopPropagation();       // site.js would read it as a click outside
        setOpen(!isOpen());
      });
    }
    // the scrim (the strip itself, outside the sheet) closes it
    listen(nav, 'click', function (event) {
      if (event.target === nav && isOpen() && phone()) setOpen(false);
    });
    listen(doc, 'keydown', function (event) {
      if (event.key === 'Escape' && isOpen() && phone()) {
        setOpen(false);
        if (more) more.focus();
      }
    });
    // a link in the sheet: let the sheet go as the page goes
    listen(nav, 'click', function (event) {
      var a = event.target.closest ? event.target.closest('a[href]') : null;
      if (a && phone() && isOpen()) global.setTimeout(function () { if (isOpen()) setOpen(false); }, 400);
    });
    // drag the sheet down to close it
    var startY = 0, lastY = 0, lastT = 0, speed = 0, dragging = false;
    if (sheet) {
      listen(sheet, 'pointerdown', function (event) {
        if (!phone() || !isOpen() || event.button > 0) return;
        if (event.target.closest('input, textarea, select, button, .uitoggle, .themetoggle')) return;
        if (sheet.scrollTop > 0) return;
        dragging = true; speed = 0;
        startY = lastY = event.clientY; lastT = event.timeStamp;
      });
      listen(global, 'pointermove', function (event) {
        if (!dragging) return;
        var dy = Math.max(0, event.clientY - startY);
        if (dy > 6 && !nav.classList.contains('m-dragging')) nav.classList.add('m-dragging');
        var dt = Math.max(1, event.timeStamp - lastT);
        speed = (event.clientY - lastY) / dt;
        lastY = event.clientY; lastT = event.timeStamp;
        nav.style.setProperty('--m-sheet-drag', dy + 'px');
      }, { passive: true });
      var end = function () {
        if (!dragging) return;
        dragging = false;
        var dy = Math.max(0, lastY - startY);
        nav.classList.remove('m-dragging');
        if (dy > 110 || (dy > 30 && speed > 0.6)) {
          nav.style.removeProperty('--m-sheet-drag');
          setOpen(false);
        } else {
          nav.style.removeProperty('--m-sheet-drag');
        }
      };
      listen(global, 'pointerup', end);
      listen(global, 'pointercancel', end);
    }
    var mo = new MutationObserver(sync);
    mo.observe(nav, { attributes: true, attributeFilter: ['class'] });
    listen(global, 'resize', function () { if (!phone() && root.classList.contains('m-sheet-open')) sync(); }, { passive: true });
    M.cleanups.push(function () {
      mo.disconnect();
      lock(false);
      root.classList.remove('m-sheet-open');
      nav.classList.remove('m-dragging');
      nav.style.removeProperty('--m-sheet-drag');
      if (sheet) { sheet.style.removeProperty('touch-action'); sheet.removeAttribute('tabindex'); }
    });
    // "More" carries a dot while anything in the sheet has a count
    var dot = more && more.querySelector('.m-tab-dot');
    if (dot) {
      var badges = function () { dot.hidden = !nav.querySelector('.wrap > a:not(.m-in-bar) .badge'); };
      var bo = new MutationObserver(badges);
      bo.observe(nav, { childList: true, subtree: true });
      M.cleanups.push(function () { bo.disconnect(); });
      badges();
    }
    sync();
  }

  // ------------------------------------------------------- the wallet
  /* site.js rewrites #wallet-amount from the counts poll; when the number
     moves, it counts there instead of jumping, the chip bumps and a small
     +N (or -N) floats off it. */
  function initWallet() {
    var amount = doc.getElementById('wallet-amount');
    if (!amount) return;
    var chip = amount.closest('.wallet');
    var current = number(amount.textContent);
    var written = amount.textContent;
    var mo = new MutationObserver(function () {
      var text = amount.textContent;
      if (text === written) return;
      var next = number(text);
      if (next == null || current == null || next === current) { current = next; written = text; return; }
      var from = current;
      current = next;
      count(amount, next, {
        from: from,
        write: function (t) { written = t; amount.textContent = t; }
      });
      if (chip && !reduced()) {
        chip.classList.remove('m-bump');
        void chip.offsetWidth;
        chip.classList.add('m-bump');
        var delta = doc.createElement('span');
        delta.className = 'm-delta' + (next < from ? ' is-down' : '');
        delta.setAttribute('aria-hidden', 'true');
        delta.textContent = (next > from ? '+' : '−') + formatNumber(Math.abs(next - from));
        chip.appendChild(delta);
        global.setTimeout(function () { if (delta.parentNode) delta.parentNode.removeChild(delta); }, 1700);
      }
    });
    mo.observe(amount, { childList: true, characterData: true, subtree: true });
    M.cleanups.push(function () { mo.disconnect(); if (chip) chip.classList.remove('m-bump'); });
  }

  // ------------------------------- the cursor's light, and the tilt
  function initPointer() {
    if (!finePointer() || reduced()) return;
    var SPOT = '.panel:not([role="dialog"]), [data-m-spotlight]';
    var lit = null, tilt = null, raf = 0, px = 0, py = 0;
    function frame() {
      raf = 0;
      if (lit) {
        var r = lit.getBoundingClientRect();
        lit.style.setProperty('--m-mx', (px - r.left) + 'px');
        lit.style.setProperty('--m-my', (py - r.top) + 'px');
      }
      if (tilt) {
        var t = tilt.getBoundingClientRect();
        var max = parseFloat(tilt.getAttribute('data-m-tilt')) || 6;
        var rx = ((py - t.top) / t.height - 0.5) * -2 * max;
        var ry = ((px - t.left) / t.width - 0.5) * 2 * max;
        tilt.style.transform = 'perspective(900px) rotateX(' + rx.toFixed(2) + 'deg) rotateY(' + ry.toFixed(2) + 'deg)';
      }
    }
    function untilt(el) {
      if (!el) return;
      el.style.transition = 'transform 500ms cubic-bezier(.16, 1, .3, 1)';
      el.style.transform = '';
      global.setTimeout(function () { el.style.transition = ''; }, 520);
    }
    listen(doc, 'pointermove', function (event) {
      if (event.pointerType && event.pointerType !== 'mouse') return;
      px = event.clientX; py = event.clientY;
      var target = event.target && event.target.closest ? event.target : null;
      var spot = target ? target.closest(SPOT) : null;
      if (spot !== lit) {
        if (lit) lit.classList.remove('m-lit');
        lit = spot;
        if (lit) lit.classList.add('m-lit');
      }
      var t = target ? target.closest('[data-m-tilt]') : null;
      if (t !== tilt) { untilt(tilt); tilt = t; if (tilt) tilt.style.transition = 'transform 120ms linear'; }
      if (!raf && (lit || tilt)) raf = global.requestAnimationFrame(frame);
    }, { passive: true });
    listen(doc.documentElement, 'pointerleave', function () {
      if (lit) lit.classList.remove('m-lit');
      untilt(tilt);
      lit = tilt = null;
    });
    M.cleanups.push(function () {
      if (lit) lit.classList.remove('m-lit');
      untilt(tilt);
      lit = tilt = null;
    });
  }

  // --------------------------------------------- keys and small touches
  function initKeys() {
    var search = doc.querySelector('.topbar .searchbox input');
    listen(doc, 'keydown', function (event) {
      if (event.key !== '/' || event.ctrlKey || event.metaKey || event.altKey) return;
      var t = event.target;
      if (t && (t.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName))) return;
      if (!search || phone() || !search.offsetParent) return;
      event.preventDefault();
      search.focus();
      search.select();
    });
    if (search) {
      listen(search, 'keydown', function (event) {
        if (event.key === 'Escape') search.blur();
      });
    }
    // iOS only shows :active press states when the page listens for touches
    listen(doc, 'touchstart', function () {}, { passive: true });
  }

  function init(fromSwitch) {
    if (M.on || get() !== 'modern' || onGamePage()) return;
    M.on = true;
    root.classList.add('m-js');
    setPageTransitions(true);
    var entering = !fromSwitch && root.classList.contains('m-boot');
    if (!fromSwitch && !reduced()) adopt();
    reveal(doc, entering);
    root.classList.remove('m-boot');
    initCounts();
    initHeader();
    initTabRow();
    initSheet();
    initWallet();
    initPointer();
    initKeys();
    root.classList.add('m-ready');
  }

  function teardown() {
    if (!M.on) return;
    M.on = false;
    while (M.cleanups.length) {
      try { M.cleanups.pop()(); } catch (e) { /* keep going */ }
    }
    if (M.io) { M.io.disconnect(); M.io = null; }
    revealAll();
    var seen = doc.querySelectorAll(REVEAL);
    for (var i = 0; i < seen.length; i++) seen[i].__mSeen = false;
    root.classList.remove('m-ready', 'm-boot', 'm-js');
    setPageTransitions(false);
  }

  global.BHUI = {
    get: get,
    set: set,
    toggle: toggle,
    motion: function () { return !reduced(); },
    transition: transition,
    toast: toast,
    reveal: function (scope) { reveal(scope || doc, true); },
    count: count
  };

  doc.addEventListener('click', function (event) {
    var button = event.target && event.target.closest ? event.target.closest('[data-ui-toggle]') : null;
    if (!button) return;
    event.preventDefault();
    toggle({ from: button });
  });

  doc.addEventListener('bh:uichange', function (event) {
    var ui = event.detail && event.detail.ui;
    if (ui === 'modern') init(true);
    else teardown();
  });

  function ready() {
    syncButtons();
    syncThemeColor();
    init(false);
  }
  if (doc.readyState === 'loading') doc.addEventListener('DOMContentLoaded', ready);
  else ready();
})(window);

/* ---- pages: the site pages' modern touches (static/css/modern/pages.css) ----
   Additive and look-gated: every control below is a modern-only element
   (.m-only) or a class that only the modern sheet styles, so the classic
   look never sees any of it.
     - the spotlight countdown's digits flip as they change (.m-tick)
     - the home hero greets by the time of day ([data-m-greet])
     - the world cards' favourite heart ([data-m-fav]) and like ([data-m-like]),
       through the same /api/worlds/favourite and /api/worlds/vote as the
       world page's own buttons
     - the welcome page's look name and chips pop in with each new outfit
     - the home activity feed folds to six (.h-act-more)
     - the world browser's filter and sort chips (.wb-tools), FLIP-animated
     - "Show all" galleries ([data-m-fold]) and a phone's "Read more"
     - a profile's cover band takes the player's own colours (--pf-a/--pf-b)
     - live player counts bump when they change */
(function (global) {
  'use strict';
  var doc = global.document;
  if (!doc || doc.getElementById('game-root')) return;
  var root = doc.documentElement;

  function modern() { return root.getAttribute('data-ui') === 'modern'; }
  function motion() { return !global.BHUI || global.BHUI.motion(); }
  function replay(el, cls) {
    if (!el) return;
    el.classList.remove(cls);
    void el.offsetWidth;
    el.classList.add(cls);
  }
  function toast(text, kind) {
    if (global.BHUI && global.BHUI.toast) return global.BHUI.toast(text, kind);
    if (global.Site && global.Site.toast) return global.Site.toast(text, kind);
    return null;
  }
  function post(url, body) {
    if (global.Site && global.Site.post) return global.Site.post(url, body);
    return global.fetch(url, {
      method: 'POST', credentials: 'same-origin',
      headers: { 'Content-Type': 'application/json', 'X-CSRF-Token': (global.BH && global.BH.csrf) || '',
                 'X-Requested-With': 'fetch' },
      body: JSON.stringify(body || {})
    }).then(function (r) { return r.json(); });
  }

  // ------------------------------------------------ the countdown flips
  function bindCountdown() {
    var cells = doc.querySelectorAll('[data-countdown] [data-cd]');
    if (!cells.length || !('MutationObserver' in global)) return;
    Array.prototype.forEach.call(cells, function (cell) {
      var last = cell.textContent;
      new MutationObserver(function () {
        var now = cell.textContent;
        if (now === last) return;
        last = now;
        if (modern() && motion() && !doc.hidden) replay(cell, 'm-tick');
      }).observe(cell, { childList: true, characterData: true, subtree: true });
      cell.addEventListener('animationend', function () { cell.classList.remove('m-tick'); });
    });
  }

  // ------------------------------------------------------ the greeting
  function greet() {
    var nodes = doc.querySelectorAll('[data-m-greet]');
    if (!nodes.length) return;
    var h = new Date().getHours();
    var text = h >= 5 && h < 12 ? 'Good morning' : h >= 12 && h < 18 ? 'Good afternoon'
      : h >= 18 && h < 22 ? 'Good evening' : 'Welcome back';
    Array.prototype.forEach.call(nodes, function (n) { n.textContent = text; });
  }

  // ------------------------------------ world cards: favourite and like
  function card(el) { return el.closest ? el.closest('.worldcard') : null; }

  function favourite(button) {
    var id = button.getAttribute('data-m-fav');
    if (!id || button.getAttribute('aria-busy') === 'true') return;
    var was = button.getAttribute('aria-pressed') === 'true';
    // say yes at once; the answer corrects it if it has to
    button.setAttribute('aria-pressed', was ? 'false' : 'true');
    if (!was && motion()) replay(button, 'm-burst');
    button.setAttribute('aria-busy', 'true');
    post('/api/worlds/favourite', { world_id: id }).then(function (res) {
      button.removeAttribute('aria-busy');
      if (!res || !res.ok) {
        button.setAttribute('aria-pressed', was ? 'true' : 'false');
        toast((res && res.error) || 'That did not work. Try again in a moment.', 'bad');
        return;
      }
      var on = !!res.favourite;
      button.setAttribute('aria-pressed', on ? 'true' : 'false');
      button.title = on ? 'In your favourites' : 'Add to your favourites';
      var c = card(button);
      if (c && c.hasAttribute('data-fav')) {
        var at = parseInt(c.getAttribute('data-fav'), 10);
        c.setAttribute('data-fav', on ? (at >= 0 ? at : 999) : -1);
      }
      var name = c && c.querySelector('.wtitle') ? c.querySelector('.wtitle').textContent : 'This world';
      toast(on ? name + ' is in your favourites' : name + ' left your favourites', on ? 'ok' : 'info');
      if (c) {
        try { c.dispatchEvent(new CustomEvent('m:worldfav', { bubbles: true, detail: { favourite: on } })); } catch (e) { /* old browser */ }
      }
    }).catch(function () {
      button.removeAttribute('aria-busy');
      button.setAttribute('aria-pressed', was ? 'true' : 'false');
      toast('That did not work. Try again in a moment.', 'bad');
    });
  }

  function like(button) {
    var id = button.getAttribute('data-m-like');
    if (!id || button.getAttribute('aria-busy') === 'true') return;
    button.setAttribute('aria-busy', 'true');
    post('/api/worlds/vote', { world_id: id, vote: 'up' }).then(function (res) {
      button.removeAttribute('aria-busy');
      if (!res || !res.ok) { toast((res && res.error) || 'That did not work. Try again in a moment.', 'bad'); return; }
      var on = res.vote === 1;
      button.setAttribute('aria-pressed', on ? 'true' : 'false');
      button.title = on ? 'You like this world' : 'Like this world';
      if (on && motion()) replay(button, 'm-burst');
      var rating = res.stats && res.stats.rating != null ? res.stats.rating : null;
      if (rating == null) return;
      Array.prototype.forEach.call(doc.querySelectorAll('[data-m-rating="' + id + '"]'), function (n) { n.textContent = rating + '%'; });
      Array.prototype.forEach.call(doc.querySelectorAll('[data-m-ratingbar="' + id + '"]'), function (n) { n.style.width = rating + '%'; });
      var c = card(button);
      if (c) {
        var plain = c.querySelector('.wc-liked b');
        if (plain) plain.textContent = rating + '%';
        if (c.hasAttribute('data-rating')) c.setAttribute('data-rating', rating);
        c.setAttribute('data-m-rated', rating);
        if (res.stats.rating_votes != null) c.setAttribute('data-m-votes', res.stats.rating_votes);
      }
    }).catch(function () {
      button.removeAttribute('aria-busy');
      toast('That did not work. Try again in a moment.', 'bad');
    });
  }

  doc.addEventListener('click', function (event) {
    var t = event.target && event.target.closest ? event.target : null;
    if (!t || !modern()) return;
    var fav = t.closest('[data-m-fav]');
    if (fav) { event.preventDefault(); favourite(fav); return; }
    var up = t.closest('[data-m-like]');
    if (up) { event.preventDefault(); like(up); }
  });
  doc.addEventListener('animationend', function (event) {
    if (!/^m-pg-(heart|thumb)$/.test(event.animationName || '')) return;
    var host = event.target && event.target.closest ? event.target.closest('[data-m-fav], [data-m-like]') : null;
    if (host) global.setTimeout(function () { host.classList.remove('m-burst'); }, 80);
  });

  // ------------------------------------ the welcome page's new outfits
  function bindHeroLook() {
    var stage = doc.querySelector('.avatar-view[data-avatar-hero]');
    if (!stage) return;
    var first = true;
    stage.addEventListener('look', function () {
      // the very first look is part of the page's own entrance
      if (first) { first = false; return; }
      if (!modern() || !motion()) return;
      replay(doc.getElementById('hero-look-name'), 'm-swap');
      replay(doc.getElementById('hero-chips'), 'm-swap');
    });
  }

  // ------------------------------------------- the home activity feed
  /* A long feed shows its first six; one button opens the rest.  The class
     only means anything to the modern sheet. */
  function bindFeedFold() {
    var panel = doc.querySelector('.h-activity');
    var button = panel && panel.querySelector('.h-act-more');
    if (!button) return;
    var items = panel.querySelectorAll('.h-act');
    if (items.length <= 6) return;
    var more = 'Show all ' + items.length;
    panel.classList.add('m-folded');
    button.hidden = false;
    button.textContent = more;
    button.addEventListener('click', function () {
      var open = panel.classList.contains('m-folded');
      panel.classList.toggle('m-folded', !open);
      button.setAttribute('aria-expanded', open ? 'true' : 'false');
      button.textContent = open ? 'Show fewer' : more;
    });
  }

  // ------------------------------------ the world browser's chips
  /* Filter (what kind of game, who is playing, your favourites) and sort
     the cards in place.  Cards that stay slide to their new place (FLIP);
     cards that come back pop in.  The filter class only exists in the
     modern sheet, and the original order comes back for the classic look. */
  function bindWorldBrowser() {
    var tools = doc.querySelector('.wb-tools');
    var grid = doc.querySelector('.wb-grid');
    if (!tools || !grid) return;
    var original = Array.prototype.slice.call(grid.querySelectorAll('.worldcard'));
    if (!original.length) return;
    var empty = doc.querySelector('.wb-empty');
    var state = { filter: 'all', sort: 'popular' };
    try {
      var saved = global.localStorage.getItem('blockhaven.worlds.sort');
      if (saved && /^(popular|rated|newest|name)$/.test(saved)) state.sort = saved;
    } catch (e) { /* private mode */ }
    function num(c, key) { return parseFloat(c.getAttribute('data-m-' + key)) || 0; }
    function players(c) {
      var n = c.querySelector('[data-live-players]');
      return n ? parseInt(n.textContent, 10) || 0 : 0;
    }
    function faved(c) {
      var b = c.querySelector('[data-m-fav]');
      return !!b && b.getAttribute('aria-pressed') === 'true';
    }
    var tests = {
      all: function () { return true; },
      live: function (c) { return players(c) > 0; },
      fav: faved,
      teams: function (c) { return num(c, 'teams') >= 2; },
      coop: function (c) { return num(c, 'teams') === 1; },
      solo: function (c) { return num(c, 'teams') === 0; }
    };
    var sorts = {
      popular: function (a, b) { return (players(b) - players(a)) || (num(b, 'visits') - num(a, 'visits')); },
      rated: function (a, b) { return (num(b, 'rated') - num(a, 'rated')) || (num(b, 'votes') - num(a, 'votes')); },
      newest: function (a, b) { return (b.getAttribute('data-m-added') || '').localeCompare(a.getAttribute('data-m-added') || ''); },
      name: function (a, b) { return (a.getAttribute('data-m-name') || '').localeCompare(b.getAttribute('data-m-name') || ''); }
    };
    function press(attr, value) {
      Array.prototype.forEach.call(tools.querySelectorAll('[' + attr + ']'), function (chip) {
        chip.setAttribute('aria-pressed', chip.getAttribute(attr) === value ? 'true' : 'false');
      });
    }
    function counts() {
      Array.prototype.forEach.call(tools.querySelectorAll('[data-wb-filter]'), function (chip) {
        var test = tests[chip.getAttribute('data-wb-filter')];
        var n = chip.querySelector('.wb-n');
        if (test && n) n.textContent = String(original.filter(test).length);
      });
    }
    function apply(animate) {
      animate = animate && motion();
      var before = new Map();
      if (animate) original.forEach(function (c) { if (!c.classList.contains('m-wb-out')) before.set(c, c.getBoundingClientRect()); });
      var cmp = sorts[state.sort] || sorts.popular;
      var order = original.slice().sort(function (a, b) { return cmp(a, b) || (original.indexOf(a) - original.indexOf(b)); });
      order.forEach(function (c) { grid.appendChild(c); });
      var test = tests[state.filter] || tests.all;
      var shown = 0, fresh = [];
      order.forEach(function (c) {
        var on = !!test(c);
        var was = !c.classList.contains('m-wb-out');
        c.classList.toggle('m-wb-out', !on);
        if (on) { shown++; if (!was) fresh.push(c); }
      });
      if (empty) empty.hidden = shown > 0;
      if (!animate) return;
      fresh.forEach(function (c, i) { c.style.setProperty('--m-delay', Math.min(i, 8) * 45 + 'ms'); replay(c, 'm-wb-in'); });
      var moved = [];
      before.forEach(function (was, c) {
        if (c.classList.contains('m-wb-out')) return;
        var now = c.getBoundingClientRect();
        var dx = was.left - now.left, dy = was.top - now.top;
        if (!dx && !dy) return;
        c.style.transition = 'none';
        c.style.transform = 'translate(' + dx + 'px,' + dy + 'px)';
        moved.push(c);
      });
      if (!moved.length) return;
      void grid.offsetWidth;
      moved.forEach(function (c) {
        c.style.transition = 'transform 520ms cubic-bezier(.16, 1, .3, 1)';
        c.style.transform = '';
      });
      global.setTimeout(function () { moved.forEach(function (c) { c.style.transition = ''; }); }, 560);
    }
    tools.addEventListener('click', function (event) {
      var chip = event.target.closest ? event.target.closest('[data-wb-filter], [data-wb-sort]') : null;
      if (!chip) return;
      if (chip.hasAttribute('data-wb-filter')) {
        state.filter = chip.getAttribute('data-wb-filter');
        press('data-wb-filter', state.filter);
      } else {
        state.sort = chip.getAttribute('data-wb-sort');
        press('data-wb-sort', state.sort);
        try { global.localStorage.setItem('blockhaven.worlds.sort', state.sort); } catch (e) { /* fine */ }
      }
      apply(true);
    });
    grid.addEventListener('animationend', function (event) {
      if (event.target.classList && event.target.classList.contains('m-wb-in')) {
        event.target.classList.remove('m-wb-in');
        event.target.style.removeProperty('--m-delay');
      }
    });
    // a heart toggled while the favourites are showing: that card leaves
    grid.addEventListener('m:worldfav', function () {
      counts();
      if (state.filter === 'fav') apply(true);
    });
    // the live counts (worlds.js) keep "Playing now" honest
    if ('MutationObserver' in global) {
      var pending = 0;
      var live = new MutationObserver(function () {
        if (pending) return;
        pending = global.setTimeout(function () {
          pending = 0;
          counts();
          if (state.filter === 'live' && modern()) apply(true);
        }, 250);
      });
      // (the count spans only: re-ordering the cards must not wake it)
      Array.prototype.forEach.call(grid.querySelectorAll('[data-live-players]'), function (n) {
        live.observe(n, { childList: true, characterData: true, subtree: true });
      });
    }
    doc.addEventListener('bh:uichange', function (event) {
      var ui = event.detail && event.detail.ui;
      if (ui === 'modern') { apply(false); return; }
      // the classic look keeps the server's order
      original.forEach(function (c) { grid.appendChild(c); c.classList.remove('m-wb-out', 'm-wb-in'); });
    });
    press('data-wb-sort', state.sort);
    counts();
    if (modern()) apply(false);
  }

  // ------------------------------------------- "Show all" galleries
  /* [data-m-fold="N"] folds the list just before it to its first N; one
     press opens the rest (the newly shown ones rise in). */
  function bindFolds() {
    Array.prototype.forEach.call(doc.querySelectorAll('[data-m-fold]'), function (button) {
      var list = button.previousElementSibling;
      var keep = parseInt(button.getAttribute('data-m-fold'), 10) || 6;
      if (!list || list.children.length <= keep) return;
      var label = button.textContent;
      list.classList.add('m-folded');
      button.hidden = false;
      button.addEventListener('click', function () {
        var open = list.classList.contains('m-folded');
        list.classList.toggle('m-folded', !open);
        button.setAttribute('aria-expanded', open ? 'true' : 'false');
        button.textContent = open ? 'Show fewer' : label;
        var extra = Array.prototype.slice.call(list.children, keep);
        extra.forEach(function (el, i) {
          el.classList.toggle('m-unfolded', open);
          if (open) el.style.setProperty('--m-delay', Math.min(i, 8) * 40 + 'ms');
        });
        if (open && global.Thumbs && global.Thumbs.rescan) global.Thumbs.rescan();
        if (!open) {
          var r = list.getBoundingClientRect();
          if (r.top < 0) global.scrollBy({ top: r.top - 120, behavior: motion() ? 'smooth' : 'auto' });
        }
      });
    });
  }

  // ------------------------------- a long pitch reads "Read more" on a phone
  function bindReadMore() {
    var button = doc.querySelector('.wd-readmore');
    var text = doc.querySelector('.wd-desc');
    if (!button || !text) return;
    var open = false;
    function check() {
      if (open) return;
      text.classList.add('m-clamp');
      button.hidden = !(text.scrollHeight > text.clientHeight + 4);
      if (button.hidden) text.classList.remove('m-clamp');
    }
    button.addEventListener('click', function () {
      open = !open;
      text.classList.toggle('m-clamp', !open);
      button.setAttribute('aria-expanded', open ? 'true' : 'false');
      button.textContent = open ? 'Show less' : 'Read more';
    });
    check();
    global.addEventListener('resize', check, { passive: true });
  }

  // ------------------------------------ a profile's band takes its colours
  /* The cover band on a profile glows in the player's own colours: the
     torso and a leg of their character (custom properties only the modern
     sheet reads). */
  function tintProfile() {
    var row = doc.querySelector('.profile-row');
    var view = row && row.querySelector('.p-character .avatar-view[data-avatar]');
    if (!view) return;
    var data;
    try { data = JSON.parse(view.getAttribute('data-avatar')); } catch (e) { return; }
    var colors = (data && data.colors) || {};
    var hex = /^#[0-9a-f]{6}$/i;
    if (hex.test(colors.torso || '')) row.style.setProperty('--pf-a', colors.torso);
    var b = colors.left_leg || colors.hips || colors.head;
    if (hex.test(b || '')) row.style.setProperty('--pf-b', b);
  }

  // ------------------------------------ live player counts that move
  /* worlds.js rewrites the counts every few seconds; when one actually
     changes the chip bumps, and its dot says whether anyone is in. */
  function bindLiveCounts() {
    if (!('MutationObserver' in global)) return;
    Array.prototype.forEach.call(doc.querySelectorAll('.worldcard .live [data-live-players], .wd-livechip [data-live-players]'), function (n) {
      var last = n.textContent;
      new MutationObserver(function () {
        var now = n.textContent;
        if (now === last || !modern()) { last = now; return; }
        last = now;
        var chip = n.closest('.live, .wd-livechip');
        var dot = chip && chip.querySelector('.dot');
        var busy = (parseInt(now, 10) || 0) > 0;
        if (dot) { dot.classList.toggle('game', busy); dot.classList.toggle('off', !busy); }
        if (chip && motion()) replay(chip, 'm-bump');
      }).observe(n, { childList: true, characterData: true, subtree: true });
    });
  }

  function ready() {
    greet();
    bindCountdown();
    bindHeroLook();
    bindFeedFold();
    bindWorldBrowser();
    bindFolds();
    bindReadMore();
    tintProfile();
    bindLiveCounts();
  }
  if (doc.readyState === 'loading') doc.addEventListener('DOMContentLoaded', ready);
  else ready();
})(window);
