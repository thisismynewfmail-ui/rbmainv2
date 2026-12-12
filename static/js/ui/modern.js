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
    // While the save is on its way (and a moment after), the counts poll
    // must not flip the page back to the account's previous choice.
    saving++;
    var settled = false;
    function fin() {
      if (settled) return;
      settled = true;
      global.setTimeout(function () { saving = Math.max(0, saving - 1); }, 2000);
    }
    try {
      if (global.Site && global.Site.post) {
        global.Site.post('/api/settings/ui', { ui: ui }).then(fin, fin);
      } else if (global.fetch) {
        global.fetch('/api/settings/ui', {
          method: 'POST', credentials: 'same-origin',
          headers: { 'Content-Type': 'application/json', 'X-CSRF-Token': BH.csrf || '',
                     'X-Requested-With': 'fetch' },
          body: JSON.stringify({ ui: ui })
        }).then(fin, fin);
      } else fin();
    } catch (e) { fin(); /* the cookie already carries it */ }
  }
  var saving = 0;     // look changes still on their way to the account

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

  var vtNow = null;   // the view transition that is running, if any

  function transition(update, from) {
    var point = pointOf(from);
    if (reduced() || doc.hidden || !doc.body) { update(); return; }
    // A second switch while the circle is still growing (a quick double
    // press, or the counts poll landing mid-reveal) swaps at once: starting
    // a new view transition over a running one, whose clip-path animation
    // sits on ::view-transition-new(root), can take the whole tab down.
    if (vtNow) { update(); return; }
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
    vtNow = vt;
    function done() {
      if (vtNow !== vt) return;
      vtNow = null;
      root.classList.remove(cls);
    }
    if (point) {
      vt.ready.then(function () {
        if (vtNow !== vt) return;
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

  /* The site pages keep their two big modern sheets switched off in the
     classic look (media="not all", partials/head.html): they are fetched
     quietly with the page, so turning modern on only flips them on -- and
     waits for one only in the rare case it has not arrived yet. */
  function sheetsOn(then) {
    var links = doc.querySelectorAll('link[data-m-sheet]');
    var pending = 0, done = false;
    function go() { if (!done) { done = true; then(); } }
    for (var i = 0; i < links.length; i++) {
      var link = links[i];
      if (link.media !== 'all') link.media = 'all';
      var ready = false;
      try { ready = !!(link.sheet && link.sheet.cssRules); } catch (e) { ready = !!link.sheet; }
      if (!ready) {
        pending++;
        var settle = function () { if (--pending <= 0) go(); };
        link.addEventListener('load', settle, { once: true });
        link.addEventListener('error', settle, { once: true });
      }
    }
    if (!pending) go();
    else global.setTimeout(go, 2500);      // never hold the switch for long
  }

  function set(ui, opts) {
    opts = opts || {};
    ui = ui === 'modern' ? 'modern' : 'classic';
    remember(ui, opts.persist);
    var href = root.getAttribute('data-ui-href-' + ui);
    if (href) {
      // two different pages: go to the other telling.  The page it goes to
      // is in the other look, which does not opt into cross-document view
      // transitions -- so this one stops asking too (otherwise the browser
      // aborts the transition and logs it as an error on arrival).
      setPageTransitions(false);
      if (global.location) global.location.href = href;
      return;
    }
    if (ui === get()) { syncButtons(); return; }
    function swap() {
      if (ui === get()) { syncButtons(); return; }
      // the Game View swaps in place: its canvas is busy enough
      if (opts.animate === false || onGamePage()) { apply(ui, opts.from); return; }
      transition(function () { apply(ui, opts.from); }, opts.from);
    }
    if (ui === 'modern') sheetsOn(swap);
    else swap();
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
    el.classList.remove('m-rv', 'm-in', 'm-first');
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
      else { el.classList.remove('m-rv', 'm-in', 'm-first'); el.style.removeProperty('--m-delay'); }
      startCount(el);          // its numbers count in with it
    }
  }

  function revealAll() {
    var pending = doc.querySelectorAll('.m-rv');
    for (var i = 0; i < pending.length; i++) {
      pending[i].classList.remove('m-rv', 'm-in', 'm-first');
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

  // ------------------------------------------------- small popover menus
  /* The account menu, the tab row's "More" and (on a desktop) the
     messenger panel are the bar's popovers: one open at a time.  A
     disclosure pattern -- the button says aria-expanded, the panel is a
     plain list of links -- with the keys people expect: Enter/Space or
     Down opens it (from the keyboard, on its first item), Up/Down/Home/End
     move, Escape closes and hands focus back, and a click outside or Tab
     past the end lets it go. */
  var POPS = [];
  function closePops(except) {
    for (var i = 0; i < POPS.length; i++) if (POPS[i] !== except) POPS[i].close(false);
  }

  function popover(button, panel, opts) {
    opts = opts || {};
    var pop = { button: button, panel: panel, open: false };
    function items() {
      return Array.prototype.slice.call(panel.querySelectorAll('a[href], button:not([disabled])'));
    }
    function show(focusFirst) {
      if (pop.open) return;
      closePops(pop);
      if (opts.beforeOpen) opts.beforeOpen();
      panel.hidden = false;
      pop.open = true;
      button.setAttribute('aria-expanded', 'true');
      root.classList.add('m-pop-open');      // above an open messenger panel
      if (opts.place) opts.place();
      if (focusFirst) {
        var list = items();
        if (list[0]) list[0].focus();
      }
    }
    function hide(focusButton) {
      if (!pop.open) return;
      pop.open = false;
      panel.hidden = true;
      button.setAttribute('aria-expanded', 'false');
      if (!POPS.some(function (p) { return p.open; })) root.classList.remove('m-pop-open');
      if (focusButton) button.focus();
    }
    pop.show = show;
    pop.close = hide;
    listen(button, 'click', function (event) {
      event.preventDefault();
      if (pop.open) hide(false);
      else show(event.detail === 0);       // detail 0: Enter or Space
    });
    listen(button, 'keydown', function (event) {
      if (event.key === 'ArrowDown') { event.preventDefault(); show(true); }
    });
    listen(panel, 'keydown', function (event) {
      var list = items();
      var i = list.indexOf(doc.activeElement);
      var next = null;
      if (event.key === 'ArrowDown') next = list[i + 1] || list[0];
      else if (event.key === 'ArrowUp') next = list[i - 1] || list[list.length - 1];
      else if (event.key === 'Home') next = list[0];
      else if (event.key === 'End') next = list[list.length - 1];
      if (next) { event.preventDefault(); next.focus(); }
    });
    listen(doc, 'keydown', function (event) {
      if (event.key === 'Escape' && pop.open) { event.preventDefault(); hide(true); }
    });
    listen(doc, 'pointerdown', function (event) {
      if (pop.open && !panel.contains(event.target) && !button.contains(event.target)) hide(false);
    });
    listen(panel, 'focusout', function (event) {
      var to = event.relatedTarget;
      if (pop.open && to && !panel.contains(to) && to !== button) hide(false);
    });
    // a link in it: the menu goes with the page
    listen(panel, 'click', function (event) {
      if (event.target.closest && event.target.closest('a[href]')) hide(false);
    });
    POPS.push(pop);
    M.cleanups.push(function () {
      hide(false);
      var at = POPS.indexOf(pop);
      if (at >= 0) POPS.splice(at, 1);
    });
    return pop;
  }

  // -------------------------------------------- the tab row (desktop)
  /* Priority-plus: when the row is too narrow for every place, the last
     ones -- never the page you are on -- fold into a "More" menu at its
     end, so no tab is ever cut off behind a fade, and the row sits still
     from page to page (nothing scrolls it).  On a phone the row is the
     "More" sheet and shows everything. */
  function initTabRow() {
    var nav = doc.getElementById('main-nav');
    var wrap = nav && nav.querySelector('.wrap');
    if (!wrap) return;
    var ind = doc.createElement('span');
    ind.className = 'm-hover-ind';
    ind.setAttribute('aria-hidden', 'true');
    wrap.insertBefore(ind, wrap.firstChild);

    var moreBtn = doc.createElement('button');
    moreBtn.type = 'button';
    moreBtn.className = 'm-more-btn';
    moreBtn.hidden = true;
    moreBtn.setAttribute('aria-expanded', 'false');
    moreBtn.setAttribute('aria-controls', 'm-more-menu');
    moreBtn.innerHTML = '<span class="m-label">More</span>' +
      '<svg class="m-ico" aria-hidden="true" focusable="false"><use href="#m-i-chev"/></svg>';
    wrap.appendChild(moreBtn);
    var menu = doc.createElement('div');
    menu.className = 'm-more-menu';
    menu.id = 'm-more-menu';
    menu.hidden = true;
    nav.appendChild(menu);
    var pop = popover(moreBtn, menu, {
      place: function () {
        var nb = nav.getBoundingClientRect(), bb = moreBtn.getBoundingClientRect();
        var w = menu.offsetWidth || 232;
        var left = Math.min(bb.right - nb.left - w + 4, nb.width - w - 8);
        menu.style.left = Math.max(8, Math.round(left)) + 'px';
      }
    });

    var folded = [];
    function dot() { moreBtn.classList.toggle('has-count', !!menu.querySelector('.badge')); }
    var bo = new MutationObserver(dot);
    bo.observe(menu, { childList: true, subtree: true });

    M.cleanups.push(function () {
      bo.disconnect();
      folded.forEach(function (a) { a.classList.remove('m-folded'); });
      folded = [];
      [ind, moreBtn, menu].forEach(function (el) { if (el.parentNode) el.parentNode.removeChild(el); });
      wrap.classList.remove('m-ind-on', 'm-ind-snap');
      nav.classList.remove('m-overflow', 'm-at-start', 'm-at-end');
    });
    function place(a) {
      if (!a || phone()) { wrap.classList.remove('m-ind-on'); return; }
      var snap = !wrap.classList.contains('m-ind-on');
      if (snap) wrap.classList.add('m-ind-snap');
      ind.style.width = a.offsetWidth + 'px';
      ind.style.transform = 'translateX(' + a.offsetLeft + 'px)';
      if (snap) { void ind.offsetWidth; wrap.classList.remove('m-ind-snap'); }
      wrap.classList.add('m-ind-on');
    }
    listen(wrap, 'pointerover', function (event) {
      if (event.pointerType && event.pointerType !== 'mouse') return;
      var a = event.target.closest ? event.target.closest('a, .m-more-btn') : null;
      if (a && a.parentNode === wrap) place(a);
    });
    listen(wrap, 'pointerleave', function () { wrap.classList.remove('m-ind-on'); });

    function over() { return wrap.scrollWidth > wrap.clientWidth + 1; }
    function fit() {
      folded.forEach(function (a) { a.classList.remove('m-folded'); });
      folded = [];
      moreBtn.hidden = true;
      if (phone()) {
        pop.close(false);
        menu.textContent = '';
        nav.classList.remove('m-overflow');
        return;
      }
      if (over()) {
        moreBtn.hidden = false;
        var links = [];
        for (var i = 0; i < wrap.children.length; i++) {
          var a = wrap.children[i];
          if (a.tagName !== 'A' || !a.offsetWidth) continue;
          if (a.classList.contains('on') || a.getAttribute('aria-current') === 'page') continue;
          links.push(a);
        }
        // the kids' main places go last (Home, Worlds, Market), the
        // wardrobe rooms first; among equals, the one further along
        var queue = links.map(function (a, i) { return { a: a, i: i, r: tabRank(a) }; })
          .sort(function (x, y) { return x.r - y.r || y.i - x.i; });
        var gone = [];
        for (var j = 0; j < queue.length && over(); j++) {
          queue[j].a.classList.add('m-folded');
          gone.push(queue[j]);
        }
        // (the More menu lists them in the row's own order)
        folded = gone.sort(function (x, y) { return x.i - y.i; }).map(function (q) { return q.a; });
      }
      if (!folded.length) { moreBtn.hidden = true; pop.close(false); }
      // the menu holds copies of the folded places (their counts follow:
      // site.js updates every matching link in the strip)
      menu.textContent = '';
      folded.forEach(function (a) {
        var copy = a.cloneNode(true);
        copy.classList.remove('m-folded', 'm-in-bar');
        copy.removeAttribute('id');
        menu.appendChild(copy);
      });
      dot();
      // a last resort, should even that not fit: the old edge fade
      var still = over();
      nav.classList.toggle('m-overflow', still);
      nav.classList.toggle('m-at-start', wrap.scrollLeft < 4);
      nav.classList.toggle('m-at-end', wrap.scrollLeft + wrap.clientWidth >= wrap.scrollWidth - 4);
    }
    var RANK = { '/': 9, '/worlds': 8, '/market': 7, '/friends': 5, '/messages': 5, '/inventory': 4, '/settings': 3 };
    function tabRank(a) {
      var href = a.getAttribute('href');
      if (!href) return 0;                      // (a "soon" place, not a link yet)
      return RANK.hasOwnProperty(href) ? RANK[href] : 1;   // Avatar, Pet Zone...
    }
    var raf = 0;
    function refit() {
      if (raf) return;
      raf = global.requestAnimationFrame(function () { raf = 0; fit(); });
    }
    if ('ResizeObserver' in global) {
      var ro = new ResizeObserver(refit);
      ro.observe(wrap);
      M.cleanups.push(function () { ro.disconnect(); });
    }
    listen(global, 'resize', refit, { passive: true });
    // the labels widen once the web font arrives (the row's own box does
    // not change, so the observer above never hears of it)
    if (doc.fonts && doc.fonts.ready) doc.fonts.ready.then(refit, function () {});
    if (doc.readyState !== 'complete') listen(global, 'load', refit);
    listen(wrap, 'scroll', function () {
      nav.classList.toggle('m-at-start', wrap.scrollLeft < 4);
      nav.classList.toggle('m-at-end', wrap.scrollLeft + wrap.clientWidth >= wrap.scrollWidth - 4);
    }, { passive: true });
    // whatever the keyboard lands on is brought fully into view
    listen(wrap, 'focusin', function (event) {
      if (phone() || !nav.classList.contains('m-overflow')) return;
      var t = event.target;
      if (t && t.scrollIntoView) {
        try { t.scrollIntoView({ inline: 'nearest', block: 'nearest' }); } catch (e) { t.scrollIntoView(false); }
      }
    });
    fit();
    // the row's labels settle once the display face has loaded
    if (doc.fonts && doc.fonts.ready) doc.fonts.ready.then(refit, function () {});
  }

  // ------------------------------------------------------ the messenger
  /* site.js owns the messenger (#msg-dock): its open state, its two
     screens, the conversation.  The modern look adds, on top:
       - a desktop opens it from the bar's chat button (.m-bar-chat), which
         carries the unread count; no bubble floats over the page there
       - a close button, Escape, focus that goes in when it opens and comes
         back to whatever opened it when it closes
       - a phone's bubble steps aside while you scroll down (and comes back
         when you scroll up or stop), while you type in a field, wherever it
         would sit on a control, and on the messages pages themselves */
  function initDock() {
    var dock = doc.getElementById('msg-dock');
    var toggle = doc.getElementById('dock-toggle');
    if (!dock || !toggle) return;
    var barBtn = doc.querySelector('.topbar [data-m-chat]');
    var closeBtn = doc.getElementById('dock-close');
    var text = doc.getElementById('dock-body-text');
    function isOpen() { return dock.classList.contains('open'); }
    function setOpen(open) { if (isOpen() !== open) toggle.click(); }
    function opener() { return (barBtn && barBtn.offsetWidth) ? barBtn : toggle; }
    function focusIn() {
      var screens = doc.getElementById('dock-screens');
      var target;
      if (screens && screens.classList.contains('at-dm')) {
        var toRow = doc.getElementById('dock-to-row');
        target = toRow && !toRow.classList.contains('hidden') ? doc.getElementById('dock-to') : text;
      } else {
        target = doc.getElementById('dock-new');
      }
      // (a phone would pop its keyboard up for a text field: the panel's own
      // close button takes the focus there instead)
      if (phone() && target && /^(INPUT|TEXTAREA)$/.test(target.tagName)) target = closeBtn;
      if (target) { try { target.focus({ preventScroll: true }); } catch (e) { target.focus(); } }
    }
    function closeAndReturn() {
      setOpen(false);
      var to = opener();
      if (to) { try { to.focus({ preventScroll: true }); } catch (e) { to.focus(); } }
    }
    function sync() {
      var open = isOpen();
      if (barBtn) barBtn.setAttribute('aria-expanded', open ? 'true' : 'false');
      decide(false);
    }
    if (barBtn) {
      listen(barBtn, 'click', function (event) {
        event.preventDefault();
        var opening = !isOpen();
        if (opening) closePops(null);
        setOpen(opening);
        if (opening) global.setTimeout(focusIn, 40);
      });
      // the unread count rides along with the bubble's own (site.js)
      var badge = doc.getElementById('dock-badge');
      var count = barBtn.querySelector('.m-bar-count');
      if (badge && count) {
        var last = String(badge.textContent || '').trim();
        var mirror = function () {
          var n = String(badge.textContent || '').trim();
          var on = !badge.classList.contains('hidden') && n !== '' && n !== '0';
          if (count.firstChild && count.firstChild.nodeType === 3) count.firstChild.nodeValue = n;
          count.hidden = !on;
          if (on && n !== last && !reduced()) {
            count.classList.remove('m-pop');
            void count.offsetWidth;
            count.classList.add('m-pop');
          }
          last = n;
        };
        var bo = new MutationObserver(mirror);
        bo.observe(badge, { childList: true, characterData: true, subtree: true, attributes: true, attributeFilter: ['class'] });
        M.cleanups.push(function () { bo.disconnect(); });
      }
    }
    /* A desktop's panel is one of the bar's popovers: a click elsewhere,
       Escape from anywhere, or focus moving on out of it closes it, and it
       and the account or More menu are never open together. */
    if (barBtn) {
      var asPop = function () { return isOpen() && !phone() && !!barBtn.offsetWidth; };
      listen(doc, 'pointerdown', function (event) {
        if (asPop() && !dock.contains(event.target) && !barBtn.contains(event.target)) setOpen(false);
      });
      listen(doc, 'keydown', function (event) {
        // (inside the panel its own handler, below, has it already)
        if (event.key === 'Escape' && asPop() && !dock.contains(doc.activeElement)) {
          event.preventDefault();
          closeAndReturn();
        }
      });
      listen(dock, 'focusout', function (event) {
        var to = event.relatedTarget;
        if (asPop() && to && !dock.contains(to) && to !== barBtn) setOpen(false);
      });
      var dockPop = { open: false, close: function () { if (asPop()) setOpen(false); } };
      POPS.push(dockPop);
      M.cleanups.push(function () {
        var at = POPS.indexOf(dockPop);
        if (at >= 0) POPS.splice(at, 1);
      });
    }
    // the bubble itself (phones and tablets): focus goes into the panel
    listen(toggle, 'click', function (event) {
      if (isOpen() && event.detail === 0) global.setTimeout(focusIn, 40);
    });
    if (closeBtn) listen(closeBtn, 'click', function (event) { event.preventDefault(); closeAndReturn(); });
    // Escape closes it (after the name list under "To", which closes first)
    listen(dock, 'keydown', function (event) {
      if (event.key !== 'Escape' || !isOpen()) return;
      var list = dock.querySelector('.ac-list');
      if (list && !list.hidden) return;
      event.preventDefault();
      closeAndReturn();
    }, true);
    // a phone's dimmed page around the sheet closes it
    listen(dock, 'click', function (event) {
      if (event.target === dock && isOpen()) closeAndReturn();
    });
    /* A desktop's panel hangs from the bar's chat button, so the keyboard
       walks it as if it sat right there: Tab past its last control goes on
       to your account button, Shift+Tab before its first goes back to the
       chat button (instead of off to the footer, where the markup is). */
    if (barBtn) {
      listen(dock, 'keydown', function (event) {
        if (event.key !== 'Tab' || !isOpen() || phone() || !barBtn.offsetWidth) return;
        var list = Array.prototype.filter.call(
          dock.querySelectorAll('a[href], button:not([disabled]), input:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"])'),
          function (el) { return (el.offsetWidth || el.offsetHeight) && getComputedStyle(el).visibility !== 'hidden'; });
        if (!list.length) return;
        var at = doc.activeElement;
        if (!event.shiftKey && at === list[list.length - 1]) {
          var next = doc.querySelector('.topbar .m-acct-btn');
          if (next) { event.preventDefault(); next.focus(); }
        } else if (event.shiftKey && at === list[0]) {
          event.preventDefault();
          barBtn.focus();
        }
      });
      listen(barBtn, 'keydown', function (event) {
        // from the chat button, Tab steps into the open panel first
        if (event.key !== 'Tab' || event.shiftKey || !isOpen() || phone()) return;
        event.preventDefault();
        focusIn();
      });
      var acctBtn = doc.querySelector('.topbar .m-acct-btn');
      if (acctBtn) {
        listen(acctBtn, 'keydown', function (event) {
          // and back again: Shift+Tab from your face lands at the panel's end
          if (event.key !== 'Tab' || !event.shiftKey || !isOpen() || phone()) return;
          var list = Array.prototype.filter.call(dock.querySelectorAll('a[href], button:not([disabled]), textarea:not([disabled]), input:not([disabled])'),
            function (el) { return (el.offsetWidth || el.offsetHeight) && getComputedStyle(el).visibility !== 'hidden'; });
          if (!list.length) return;
          event.preventDefault();
          list[list.length - 1].focus();
        });
      }
    }
    // "press Enter" is a keyboard's instruction
    var placeholder = text ? text.getAttribute('placeholder') : null;
    if (text && media('(pointer: coarse)')) text.setAttribute('placeholder', 'Write a message');

    // ---- stepping aside (phones)
    var onMessages = /^\/messages(\/|$)/.test((global.location && global.location.pathname) || '');
    var tucked = false, scrolling = false, idle = 0, ticking = false;
    var lastY = global.pageYOffset || 0;
    var CONTROL = 'a[href], button, input, select, textarea, summary, label, [role="button"], [role="link"], [role="tab"], [data-m-dock-avoid]';
    function typing() {
      var a = doc.activeElement;
      if (!a || dock.contains(a)) return false;
      if (a.isContentEditable) return true;
      if (a.tagName === 'TEXTAREA' || a.tagName === 'SELECT') return true;
      return a.tagName === 'INPUT' && !/^(checkbox|radio|range|button|submit|reset|color|file|image)$/i.test(a.type || '');
    }
    /* Would the bubble sit on something you might tap?  The first thing
       under it, at its middle and near its corners: a control (a button, a
       price, a field, a small tile -- not a whole big card) or anything a
       page marked data-m-dock-avoid. */
    function covering() {
      if (!doc.elementsFromPoint) return false;
      var r = dock.getBoundingClientRect();
      if (!r.width || !r.height) return false;
      var pts = [[r.left + r.width / 2, r.top + r.height / 2], [r.left + 9, r.top + 9],
                 [r.right - 9, r.top + 9], [r.left + 9, r.bottom - 9], [r.right - 9, r.bottom - 9]];
      for (var i = 0; i < pts.length; i++) {
        var under = doc.elementsFromPoint(pts[i][0], pts[i][1]);
        for (var j = 0; j < under.length; j++) {
          var el = under[j];
          if (dock.contains(el)) continue;
          if (el === doc.documentElement || el === doc.body) break;
          var hit = el.closest(CONTROL);
          if (hit && !hit.closest('#msg-dock, .m-tabbar')) {
            if (hit.hasAttribute('data-m-dock-avoid')) return true;
            var hr = hit.getBoundingClientRect();
            if (hr.height <= 120) return true;
          }
          break;
        }
      }
      return false;
    }
    function decide(scrollingDown) {
      var hide = false;
      if (phone() && !isOpen()) {
        hide = onMessages || doc.body.getAttribute('data-m-dock') === 'tuck' ||
          root.classList.contains('m-sheet-open') || typing() || scrollingDown || scrolling || covering();
      }
      if (hide !== tucked) { tucked = hide; dock.classList.toggle('m-tucked', hide); }
    }
    listen(global, 'scroll', function () {
      if (ticking) return;
      ticking = true;
      global.requestAnimationFrame(function () {
        ticking = false;
        if (!phone()) return;
        var y = Math.max(0, global.pageYOffset || 0);
        var dy = y - lastY;
        if (Math.abs(dy) < 6) return;
        lastY = y;
        scrolling = dy > 0 && y > 60;
        decide(scrolling);
        if (idle) global.clearTimeout(idle);
        idle = global.setTimeout(function () { idle = 0; scrolling = false; decide(false); }, 1200);
      });
    }, { passive: true });
    listen(doc, 'focusin', function () { decide(false); });
    listen(doc, 'focusout', function () { global.setTimeout(function () { decide(false); }, 60); });
    listen(global, 'resize', function () { decide(false); }, { passive: true });
    var mo = new MutationObserver(sync);
    mo.observe(dock, { attributes: true, attributeFilter: ['class'] });
    var so = new MutationObserver(function () { decide(false); });
    so.observe(root, { attributes: true, attributeFilter: ['class'] });
    // (the page's own content settles in after load: look again then)
    var settle = global.setTimeout(function () { decide(false); }, 900);
    M.cleanups.push(function () {
      mo.disconnect();
      so.disconnect();
      global.clearTimeout(settle);
      if (idle) global.clearTimeout(idle);
      dock.classList.remove('m-tucked');
      if (text && placeholder != null) text.setAttribute('placeholder', placeholder);
    });
    sync();
  }

  // --------------------------------------------------------- the news
  /* The classic strip is a marquee that never stops.  The modern look
     shows one headline at a time and turns to the next every ~6s with a
     soft rise; it holds still while the pointer is over it, while it has
     the keyboard's focus, and for a while after a finger touches it.  A
     screen reader gets the whole list once, quietly (no live region). */
  function initTicker() {
    var ticker = doc.querySelector('.ticker');
    var source = ticker && ticker.querySelector('.ticker-track > span');
    var win = ticker && ticker.querySelector('.ticker-window');
    if (!ticker || !source || !win || ticker.classList.contains('m-ticker-off')) return;
    var heads = String(source.textContent || '').split('•').map(function (s) {
      return s.replace(/\s+/g, ' ').trim();
    }).filter(Boolean);
    if (!heads.length) return;
    var line = doc.createElement('div');
    line.className = 'm-news';
    line.tabIndex = 0;
    line.setAttribute('role', 'group');
    line.setAttribute('aria-label', 'News');
    var all = doc.createElement('span');
    all.className = 'm-sr';
    all.textContent = heads.join('. ');
    line.appendChild(all);
    var item = doc.createElement('span');
    item.className = 'm-news-item';
    item.setAttribute('aria-hidden', 'true');
    line.appendChild(item);
    win.parentNode.insertBefore(line, win.nextSibling);
    ticker.classList.add('m-news-on');
    var at = 0, timer = 0, hold = 0, hovered = false, focused = false;
    item.textContent = heads[0];
    function paused() { return hovered || focused || hold > Date.now() || doc.hidden; }
    function turn() {
      timer = 0;
      if (heads.length < 2) return;
      if (paused()) { schedule(1500); return; }
      at = (at + 1) % heads.length;
      if (reduced()) { item.textContent = heads[at]; schedule(); return; }
      // the next headline rises in as the last one rises away
      var next = doc.createElement('span');
      next.className = 'm-news-item is-next';
      next.setAttribute('aria-hidden', 'true');
      next.textContent = heads[at];
      line.appendChild(next);
      void next.offsetWidth;
      item.classList.add('is-gone');
      next.classList.remove('is-next');
      var gone = item;
      item = next;
      global.setTimeout(function () { if (gone.parentNode) gone.parentNode.removeChild(gone); }, 600);
      schedule();
    }
    function schedule(ms) {
      if (timer) global.clearTimeout(timer);
      timer = global.setTimeout(turn, ms || 6000);
    }
    listen(ticker, 'pointerenter', function (event) { if (event.pointerType === 'mouse') hovered = true; });
    listen(ticker, 'pointerleave', function () { hovered = false; });
    listen(ticker, 'pointerdown', function (event) {
      if (event.pointerType !== 'mouse') hold = Date.now() + 9000;
    });
    listen(line, 'focus', function () { focused = true; });
    listen(line, 'blur', function () { focused = false; });
    schedule();
    M.cleanups.push(function () {
      if (timer) global.clearTimeout(timer);
      if (line.parentNode) line.parentNode.removeChild(line);
      ticker.classList.remove('m-news-on');
    });
  }

  // ------------------------------------------------ between two pages
  /* As a page goes, it leaves two notes for the next one (head.html reads
     them before the first paint): that you came from a modern page just
     now -- so the next page skips the first-screen entrance and lets the
     page cross-fade do the work -- and the picture of your face in the bar,
     so the next bar shows it at once instead of an empty circle. */
  function initMemory() {
    var face = doc.querySelector('.topbar .m-acct-face');
    var name = global.BH && global.BH.user && global.BH.user.name;
    listen(global, 'pagehide', function () {
      try { global.sessionStorage.setItem('m-left', String(Date.now())); } catch (e) { /* private mode */ }
      if (!face || !name || !face.width) return;
      try {
        var px = face.getContext('2d').getImageData(face.width >> 1, face.height >> 2, 1, 1).data;
        if (px[3] < 8) return;                         // not painted yet
        global.sessionStorage.setItem('m-face:' + name, face.toDataURL('image/png'));
      } catch (e) { /* no room, or no canvas: the next bar paints it itself */ }
    });
  }

  // ---------------------------------------------------- your account
  function initAccount() {
    var button = doc.querySelector('.topbar .m-acct-btn');
    var menu = doc.getElementById('m-acct-menu');
    if (!button || !menu) return;
    popover(button, menu, {
      // the menu shows your face too: a copy of the bar's, already painted
      beforeOpen: function () {
        var from = button.querySelector('canvas');
        var to = menu.querySelector('.m-acct-mface canvas');
        if (!from || !to || !to.getContext) return;
        try {
          var g = to.getContext('2d');
          g.clearRect(0, 0, to.width, to.height);
          g.drawImage(from, 0, 0, to.width, to.height);
        } catch (e) { /* not painted yet: the frame's own colour shows */ }
      }
    });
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
    var locked = false, savedOverflow = '', modal = false;
    var opener = null;      // what opened it: "More", or the bar's menu button
    function isOpen() { return nav.classList.contains('open'); }
    function setOpen(open) { if (isOpen() !== open) navToggle.click(); }
    // focus goes back to whatever opened the sheet (after the page behind
    // it has stopped being inert, which happens as the class changes)
    function giveBack() {
      var to = (opener && opener.offsetWidth) ? opener : more;
      global.setTimeout(function () { if (to) { try { to.focus({ preventScroll: true }); } catch (e) { to.focus(); } } }, 0);
    }
    listen(navToggle, 'pointerdown', function () { opener = navToggle; });
    listen(navToggle, 'keydown', function (event) {
      if (event.key === 'Enter' || event.key === ' ') opener = navToggle;
    });
    function lock(on) {
      if (on === locked) return;
      locked = on;
      if (on) { savedOverflow = doc.body.style.overflow; doc.body.style.overflow = 'hidden'; }
      else doc.body.style.overflow = savedOverflow;
    }
    // the grabber doubles as a real close button (keyboard, screen readers)
    var closer = null;
    if (sheet) {
      closer = doc.createElement('button');
      closer.type = 'button';
      closer.className = 'm-sheet-close';
      closer.setAttribute('aria-label', 'Close the menu');
      sheet.insertBefore(closer, sheet.firstChild);
      listen(closer, 'click', function (event) {
        event.preventDefault();
        setOpen(false);
        giveBack();
      });
    }
    /* While the sheet is open it is a dialog: named, modal, and the page
       behind it (the bar, the news, the page, the footer, the messenger
       and the other tabs) is inert, so Tab and a screen reader's swipe stay
       in the sheet.  "More" itself stays live: it is how the sheet closes. */
    var BEHIND = '.m-skip, .topbar, .ticker, #main, .footer, #msg-dock, .m-tabbar .m-tab:not([data-m-more])';
    function setModal(on) {
      if (on === modal || !sheet) return;
      modal = on;
      if (on) {
        sheet.setAttribute('role', 'dialog');
        sheet.setAttribute('aria-modal', 'true');
        sheet.setAttribute('aria-label', 'More');
      } else {
        sheet.removeAttribute('role');
        sheet.removeAttribute('aria-modal');
        sheet.removeAttribute('aria-label');
      }
      var behind = doc.querySelectorAll(BEHIND);
      for (var i = 0; i < behind.length; i++) {
        var el = behind[i].classList.contains('footer') ? (behind[i].parentElement || behind[i]) : behind[i];
        if (on) el.setAttribute('inert', '');
        else el.removeAttribute('inert');
      }
    }
    // an odd place out spans the whole row rather than standing alone
    function span() {
      if (!sheet) return;
      var tiles = [];
      for (var i = 0; i < sheet.children.length; i++) {
        var el = sheet.children[i];
        el.classList.remove('m-span');
        if (el.tagName !== 'A' || !el.offsetWidth) continue;
        if (/\b(m-profile-row|m-join|m-signout-row)\b/.test(el.className)) continue;
        tiles.push(el);
      }
      if (tiles.length % 2) tiles[tiles.length - 1].classList.add('m-span');
    }
    function sync() {
      var open = isOpen() && phone();
      if (more) more.setAttribute('aria-expanded', open ? 'true' : 'false');
      root.classList.toggle('m-sheet-open', open);
      lock(open);
      setModal(open);
      if (open) {
        root.classList.remove('m-nav-tuck');
        nav.style.removeProperty('--m-sheet-drag');
        span();
        // a sheet that fits takes the drag itself; a long one keeps its scroll
        if (sheet) sheet.style.touchAction = sheet.scrollHeight > sheet.clientHeight + 2 ? 'pan-y' : 'none';
        if (sheet && !sheet.hasAttribute('tabindex')) sheet.setAttribute('tabindex', '-1');
        if (sheet && (doc.activeElement === more || doc.activeElement === navToggle)) {
          try { sheet.focus({ preventScroll: true }); } catch (e) { sheet.focus(); }
        }
      }
    }
    // Tab wraps inside the open sheet
    if (sheet) {
      listen(sheet, 'keydown', function (event) {
        if (event.key !== 'Tab' || !modal) return;
        var list = Array.prototype.filter.call(
          sheet.querySelectorAll('a[href], button:not([disabled]), input:not([disabled]), select, textarea, [tabindex]:not([tabindex="-1"])'),
          function (el) { return el.offsetWidth > 0 || el.offsetHeight > 0; });
        if (!list.length) return;
        var first = list[0], last = list[list.length - 1];
        var at = doc.activeElement;
        if (event.shiftKey && (at === first || at === sheet)) { event.preventDefault(); last.focus(); }
        else if (!event.shiftKey && at === last) { event.preventDefault(); first.focus(); }
      });
    }
    if (more) {
      listen(more, 'click', function (event) {
        event.preventDefault();
        event.stopPropagation();       // site.js would read it as a click outside
        opener = more;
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
        giveBack();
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
      setModal(false);
      root.classList.remove('m-sheet-open');
      nav.classList.remove('m-dragging');
      nav.style.removeProperty('--m-sheet-drag');
      if (closer && closer.parentNode) closer.parentNode.removeChild(closer);
      if (sheet) {
        sheet.style.removeProperty('touch-action');
        sheet.removeAttribute('tabindex');
        var spans = sheet.querySelectorAll('.m-span');
        for (var i = 0; i < spans.length; i++) spans[i].classList.remove('m-span');
      }
    });
    // "More" carries a dot while anything in the sheet has a count -- and
    // says so to a screen reader, which cannot see the dot
    var dot = more && more.querySelector('.m-tab-dot');
    if (dot) {
      var badges = function () {
        var on = !!nav.querySelector('.wrap > a:not(.m-in-bar) .badge');
        dot.hidden = !on;
        if (on) more.setAttribute('aria-label', 'More, new messages or friend requests');
        else more.removeAttribute('aria-label');
      };
      var bo = new MutationObserver(badges);
      bo.observe(nav, { childList: true, subtree: true });
      M.cleanups.push(function () { bo.disconnect(); more.removeAttribute('aria-label'); });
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
    initAccount();
    initSheet();
    initDock();
    initTicker();
    initMemory();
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
    count: count,
    // true while a look change made here is still being saved to the account
    saving: function () { return saving > 0; }
  };

  /* The M of the new look is not always where the old one was (the two
     bars are laid out differently), and a second click at the same spot
     would land on whatever sits there now -- Sign in, Sign out, the day/
     night switch.  So for a moment after a switch made with the pointer,
     one stray click near that spot is caught: nothing happens, and the M
     shows where it is now (focus, and in the modern look a soft ring). */
  function visibleToggle() {
    var all = doc.querySelectorAll('[data-ui-toggle]');
    for (var i = 0; i < all.length; i++) if (all[i].offsetWidth && all[i].getClientRects().length) return all[i];
    return null;
  }
  function pulse(button) {
    if (!button || get() !== 'modern' || reduced()) return;
    button.classList.remove('m-pulse');
    void button.offsetWidth;
    button.classList.add('m-pulse');
    global.setTimeout(function () { button.classList.remove('m-pulse'); }, 1200);
  }
  function guardAfterSwitch(at) {
    var until = Date.now() + 1500;
    function off() { doc.removeEventListener('click', onClick, true); }
    function onClick(event) {
      if (Date.now() > until) { off(); return; }
      if (event.target.closest && event.target.closest('[data-ui-toggle]')) { off(); return; }
      if (Math.abs(event.clientX - at.x) > 32 || Math.abs(event.clientY - at.y) > 32) return;
      event.preventDefault();
      event.stopPropagation();
      off();
      var m = visibleToggle();
      if (m) { try { m.focus({ preventScroll: true }); } catch (e) { m.focus(); } pulse(m); }
    }
    doc.addEventListener('click', onClick, true);
    global.setTimeout(off, 1600);
  }

  doc.addEventListener('click', function (event) {
    var button = event.target && event.target.closest ? event.target.closest('[data-ui-toggle]') : null;
    if (!button) return;
    event.preventDefault();
    var at = event.detail > 0 ? { x: event.clientX, y: event.clientY } : null;
    var was = get();
    toggle({ from: button });
    if (at && !root.getAttribute('data-ui-href-modern')) guardAfterSwitch(at);
    // the new look's M, easy to find: a soft ring once the circle has grown
    if (was === 'classic') global.setTimeout(function () { pulse(visibleToggle()); }, reduced() ? 0 : 720);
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
    // "1 day", "1 hr" (the shared markup says "days", "hrs" whatever the
    // number; the classic look keeps its words)
    var words = { d: ['day', 'days'], h: ['hr', 'hrs'] };
    function name(cell) {
      var w = words[cell.getAttribute('data-cd')];
      var label = cell.nextElementSibling;
      if (!w || !label) return;
      var one = modern() && parseInt(cell.textContent, 10) === 1;
      var want = one ? w[0] : w[1];
      if (label.textContent !== want) label.textContent = want;
    }
    Array.prototype.forEach.call(cells, function (cell) {
      var last = cell.textContent;
      new MutationObserver(function () {
        var now = cell.textContent;
        if (now === last) return;
        last = now;
        name(cell);
        if (modern() && motion() && !doc.hidden && cell.offsetParent) replay(cell, 'm-tick');
      }).observe(cell, { childList: true, characterData: true, subtree: true });
      cell.addEventListener('animationend', function () { cell.classList.remove('m-tick'); });
      name(cell);
    });
    doc.addEventListener('bh:uichange', function () { Array.prototype.forEach.call(cells, name); });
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
    button.setAttribute('aria-expanded', 'false');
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
    var status = doc.querySelector('.wb-status');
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
    /* Put the cards in this order -- only if it is not the order they are
       already in (re-inserting a card restarts its entrance, which made the
       first card blink out while the page loaded), and carrying any running
       entrance across the move when they do have to move. */
    function place(order) {
      var now = Array.prototype.filter.call(grid.children, function (n) { return n.classList.contains('worldcard'); });
      var same = now.length === order.length && order.every(function (c, i) { return now[i] === c; });
      if (same) return;
      keepMotion(order, function () { order.forEach(function (c) { grid.appendChild(c); }); });
    }
    function apply(animate, announce) {
      animate = animate && motion();
      var before = new Map();
      if (animate) original.forEach(function (c) { if (!c.classList.contains('m-wb-out')) before.set(c, c.getBoundingClientRect()); });
      var cmp = sorts[state.sort] || sorts.popular;
      var order = original.slice().sort(function (a, b) { return cmp(a, b) || (original.indexOf(a) - original.indexOf(b)); });
      place(order);
      var test = tests[state.filter] || tests.all;
      var shown = 0, fresh = [];
      order.forEach(function (c) {
        var on = !!test(c);
        var was = !c.classList.contains('m-wb-out');
        c.classList.toggle('m-wb-out', !on);
        if (on) { shown++; if (!was) fresh.push(c); }
      });
      if (empty) empty.hidden = shown > 0;
      // say what the filter left (the empty state speaks for itself)
      if (status && announce) {
        status.textContent = shown ? 'Showing ' + shown + ' of ' + original.length + ' worlds' : '';
      }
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
      apply(true, true);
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
      place(original);
      original.forEach(function (c) { c.classList.remove('m-wb-out', 'm-wb-in'); });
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
      button.setAttribute('aria-expanded', 'false');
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

  // ---------------------------------------------- small type, set right
  /* The shared copy was typed for the classic look: "--" for a dash, and
     the server's "0 seconds ago".  In the modern look the system copy (world
     and event text, never what players wrote) gets a real em dash, and a
     time under a minute reads "just now"; the classic look gets its own
     words back. */
  var TYPE_DASH = '.wd-desc, .ev-step, .wd-row .panel-foot, .ll-place p, .ll-beast p, .eventbar .tagline p, .worldcard .wtag, .sr-worlds li .muted, .h-soon .spotcard';
  var TYPE_WHEN = '.h-online td.right, .msgwhen, .bubble .stamp, .wd-visits .muted, .h-act .tiny.muted, #wall-list .when, .worldcard .sortnote';
  function typeset() {
    var on = modern();
    function pass(sel, re, to) {
      Array.prototype.forEach.call(doc.querySelectorAll(sel), function (root) {
        var walker = doc.createTreeWalker(root, 4 /* text */, null);
        for (var t = walker.nextNode(); t; t = walker.nextNode()) {
          if (on) {
            if (t.__mOrig != null && t.data === t.__mSet) continue;
            re.lastIndex = 0;
            if (!re.test(t.data)) continue;
            t.__mOrig = t.data;
            t.__mSet = t.data.replace(re, to);
            t.data = t.__mSet;
          } else if (t.__mOrig != null) {
            if (t.data === t.__mSet) t.data = t.__mOrig;
            t.__mOrig = null;
          }
        }
      });
    }
    pass(TYPE_DASH, / -- /g, ' \u2014 ');
    pass(TYPE_WHEN, /\b\d{1,2} seconds ago\b/g, 'just now');
  }
  function bindTypeset() {
    typeset();
    doc.addEventListener('bh:uichange', typeset);
    // home.js rewrites the cards' notes when "Jump back in" is re-sorted
    var sort = doc.getElementById('jump-sort-by');
    if (sort) sort.addEventListener('change', function () { global.setTimeout(typeset, 60); });
  }

  // ----------------------------------------------- home: reading order
  /* The modern home shows the welcome card, "Jump back in" down the left
     and the people (friend requests, who is online, friends, the inbox)
     down the right.  The classic markup lists the people before the worlds,
     so the keyboard and a screen reader went welcome -> requests -> friends
     -> online -> back up to the worlds.  In this look the people move into
     one rail, in the order they are shown: after the worlds on a desktop,
     before them on a phone (where they come first).  The classic look gets
     the original order back. */
  function bindHomeRail() {
    var row = doc.querySelector('.home-row');
    if (!row) return;
    var side = null, main = null;
    Array.prototype.forEach.call(row.children, function (n) {
      if (n.classList.contains('col-side')) side = n;
      else if (n.classList.contains('col')) main = n;
    });
    if (!side || !main) return;
    var me = side.querySelector('.h-me');
    var panels = ['h-requests', 'h-online', 'h-friends', 'h-messages'].map(function (cls) {
      var hit = null;
      Array.prototype.forEach.call(side.children, function (n) { if (n.classList.contains(cls)) hit = n; });
      return hit;
    }).filter(Boolean);
    if (!panels.length || !me) return;
    var original = Array.prototype.slice.call(side.children);
    var rail = doc.createElement('div');
    rail.className = 'm-rail';
    var phone = global.matchMedia ? global.matchMedia('(max-width: 860px)') : null;
    function arrange() {
      if (!modern()) {
        if (!rail.parentNode) return;
        var anchor = me;
        original.forEach(function (n) {
          if (n === me || panels.indexOf(n) < 0) return;
          side.insertBefore(n, anchor.nextSibling);
          anchor = n;
        });
        rail.parentNode.removeChild(rail);
        return;
      }
      var before = phone && phone.matches ? main : main.nextSibling;
      var placed = rail.parentNode === row && rail.nextSibling === before &&
        panels.every(function (p, i) { return rail.children[i] === p; });
      if (placed) return;
      keepMotion(panels, function () {
        panels.forEach(function (p) { rail.appendChild(p); });
        row.insertBefore(rail, before);
      });
    }
    arrange();
    doc.addEventListener('bh:uichange', arrange);
    if (phone) {
      if (phone.addEventListener) phone.addEventListener('change', arrange);
      else if (phone.addListener) phone.addListener(arrange);
    }
  }

  // ------------------------------------------ help: the keyboard table
  /* On a phone the controls table folds behind one button (the game needs
     a keyboard anyway); the modern sheet only hides it while .m-js is on. */
  function bindHelpKeys() {
    var button = doc.querySelector('.hp-keys-toggle');
    var docEl = button && button.closest('.hp-doc');
    if (!docEl) return;
    var label = button.textContent;
    button.addEventListener('click', function () {
      var open = !docEl.classList.contains('m-keys-open');
      docEl.classList.toggle('m-keys-open', open);
      button.setAttribute('aria-expanded', open ? 'true' : 'false');
      button.textContent = open ? 'Hide the keyboard controls' : label;
    });
  }

  // ------------------------------------------ the world page's actions
  /* worlds.js writes the favourite button's text over ("★ Favourited"),
     which drops its heart icon: put it back each time.  The rating line
     waits for the first vote, and says "1 player". */
  function bindWorldActions() {
    if (!('MutationObserver' in global)) return;
    var fav = doc.querySelector('.wd-actions [data-fav]');
    if (fav) {
      new MutationObserver(function () {
        if (fav.querySelector('svg')) return;
        var m = /^\s*([\u2605\u2606])\s*(.+?)\s*$/.exec(fav.textContent);
        if (!m) return;
        fav.innerHTML = '<svg class="m-ico m-only" aria-hidden="true" focusable="false"><use href="#m-i-heart"/></svg>' +
          '<span class="m-hide" aria-hidden="true">' + m[1] + ' </span>' + m[2].replace(/[<&>]/g, '');
      }).observe(fav, { childList: true });
    }
    var line = doc.querySelector('.wd-rating[data-m-votes]');
    var votes = doc.getElementById('rating-votes');
    if (line && votes) {
      var word = line.querySelector('[data-m-plural]');
      new MutationObserver(function () {
        var n = parseInt(votes.textContent, 10) || 0;
        line.setAttribute('data-m-votes', String(n));
        if (word) word.textContent = word.getAttribute('data-m-plural') + (n === 1 ? '' : 's');
      }).observe(votes, { childList: true, characterData: true, subtree: true });
    }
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

  // ------------------------------- moving a node without restarting it
  /* Re-inserting an element restarts its CSS animations, so a card that
     was halfway through its entrance would blink out and rise again.  This
     carries every running animation (the node's and its descendants') over
     to the moved node at the time it had reached. */
  function keepMotion(nodes, move) {
    var saved = [];
    nodes.forEach(function (n) {
      if (!n || !n.getAnimations) return;
      n.getAnimations({ subtree: true }).forEach(function (a) {
        var fx = a.effect;
        if (!a.animationName || !fx || !fx.target) return;
        saved.push({ el: fx.target, pseudo: fx.pseudoElement || null, name: a.animationName, t: a.currentTime });
      });
    });
    move();
    saved.forEach(function (s) {
      if (s.t == null || !s.el.getAnimations) return;
      s.el.getAnimations().forEach(function (a) {
        var fx = a.effect;
        if (a.animationName === s.name && fx && (fx.pseudoElement || null) === s.pseudo) {
          try { a.currentTime = s.t; } catch (e) { /* finished */ }
        }
      });
    });
  }

  // ------------------------------------- the welcome page's event chip
  /* The week's event rides in the hero's eyebrow ("Hat Week · 1d 18h
     left"); it counts down by the minute, and says it in words to a screen
     reader. */
  function bindEventChip() {
    var chip = doc.querySelector('.hero-event[data-m-left]');
    if (!chip) return;
    var text = chip.querySelector('[data-m-left-text]');
    var name = chip.querySelector('.hero-event-name');
    var end = Date.now() + (parseInt(chip.getAttribute('data-m-left'), 10) || 0) * 1000;
    function unit(n, word) { return n + ' ' + word + (n === 1 ? '' : 's'); }
    function tick() {
      if (doc.hidden && text.textContent) return;
      var left = Math.max(0, Math.round((end - Date.now()) / 1000));
      var d = Math.floor(left / 86400), h = Math.floor(left / 3600) % 24, m = Math.max(left > 0 ? 1 : 0, Math.floor(left / 60) % 60);
      if (text) text.textContent = d ? d + 'd ' + h + 'h' : (h ? h + 'h ' + m + 'm' : m + 'm');
      var words = d ? unit(d, 'day') + ' ' + unit(h, 'hour') : (h ? unit(h, 'hour') + ' ' + unit(m, 'minute') : unit(m, 'minute'));
      chip.setAttribute('aria-label', (name ? name.textContent : '') + ', ' + words + ' left. ' + (chip.getAttribute('title') || ''));
    }
    tick();
    global.setInterval(tick, 30000);
    doc.addEventListener('visibilitychange', function () { if (!doc.hidden) tick(); });
  }

  // ----------------------------------- looping work rests off screen
  /* The hero's floating bricks, the idle sheens on the calls to action and
     the spotlight's drifting light only run while they can be seen: an
     observer marks their host .m-off (the modern sheet pauses everything in
     it) when it leaves the screen, and so does a hidden tab. */
  function bindOffscreenPause() {
    var hosts = Array.prototype.slice.call(doc.querySelectorAll('#main > .hero, #main > .eventbar, .home-row .h-me, .wd-hero'));
    if (!hosts.length) return;
    var seen = new Map();
    function sync(host) { host.classList.toggle('m-off', doc.hidden || seen.get(host) === false); }
    if ('IntersectionObserver' in global) {
      var io = new IntersectionObserver(function (entries) {
        entries.forEach(function (e) { seen.set(e.target, e.isIntersecting); sync(e.target); });
      }, { rootMargin: '80px 0px' });
      hosts.forEach(function (h) { io.observe(h); });
    }
    doc.addEventListener('visibilitychange', function () { hosts.forEach(sync); });
  }

  // ---------------------------------- the 3D characters rest, too
  /* Each live character (thumbs.js LivePreview) draws every frame.  In the
     modern look a character that is off screen, or in a hidden tab, stops
     drawing until it is back; and with reduced motion the welcome stage,
     the home card and a profile's stage hold still: no turn, an outfit
     change is a cut rather than a dissolve, and the loop draws only while
     something changes (a new look, a drag, a resize).  Gated by wrapping
     the instance's own loop, so thumbs.js is untouched and classic keeps
     drawing exactly as before. */
  function bindAvatarViews() {
    var views = Array.prototype.filter.call(doc.querySelectorAll('#main .avatar-view'), function (v) {
      return v.__preview && !v.__preview.failed && typeof v.__preview.loop === 'function';
    });
    if (!views.length) return;
    var reducedQuery = global.matchMedia ? global.matchMedia('(prefers-reduced-motion: reduce)') : null;
    var gates = views.map(gate);

    function gate(view) {
      var p = view.__preview;
      var g = { view: view, p: p, run: true, alive: true, seen: true, until: 0, timer: 0,
                decor: view.matches('[data-avatar-hero], .h-me .avatar-view, .p-character .avatar-view') };
      var loop = p.loop;
      p.loop = function (now) {
        if (!g.run) { g.alive = false; return; }
        loop(now);
      };
      function wrap(name, after) {
        var fn = p[name];
        if (typeof fn !== 'function') return;
        p[name] = function () {
          var out = fn.apply(p, arguments);
          after.apply(null, arguments);
          return out;
        };
      }
      // a theme or look change re-skies every preview (Thumbs.retheme ->
      // applyTheme): the modern stage colours go on right after
      wrap('applyTheme', function () { skin(g); });
      wrap('swapModel', function () { if (still(g) && p.swapT >= 0) p.swapT = 9; wake(g, 900); });
      wrap('glideHome', function () { if (still(g)) p.spin = false; wake(g, 900); });
      wrap('setDescriptor', function () { wake(g, 900); });
      wrap('setPose', function () { wake(g, 900); });
      ['pointerdown', 'wheel'].forEach(function (type) {
        view.addEventListener(type, function () { wake(g, 1600); }, { passive: true });
      });
      view.addEventListener('pointermove', function (e) { if (e.buttons) wake(g, 1600); }, { passive: true });
      return g;
    }
    /* The stage colours of the modern look: the welcome stage a deep
       indigo that belongs to the night hero around it; the other stages a
       softer indigo by night and a pale lavender by day (not a slate-blue
       box, and no navy tile on a white card).  Classic keeps thumbs.js's
       own sky (applyTheme runs first). */
    var SKIES = {
      hero:  { sky: { top: '#0f1442', horizon: '#2a2d70', sun: [0.35, 0.85, 0.4], clouds: 0, tint: '#a9b4ff' }, ambient: '#6670b4' },
      night: { sky: { top: '#1a2352', horizon: '#3a4789', sun: [0.4, 0.8, 0.35], clouds: 0, tint: '#a3b3ff' }, ambient: '#7083c0' },
      day:   { sky: { top: '#a7b7ee', horizon: '#dce3f9', sun: [0.4, 0.8, 0.35], clouds: 0, tint: '#ffffff' }, ambient: '#8494c6' }
    };
    function skin(g) {
      if (!modern() || !g.p.renderer || !g.p.renderer.setSky) return;
      var hero = g.view.hasAttribute('data-avatar-hero');
      var day = root.getAttribute('data-theme') === 'light';
      var look = hero ? SKIES.hero : (day ? SKIES.day : SKIES.night);
      g.p.renderer.setSky(look.sky);
      if (g.p.renderer.setAmbient) g.p.renderer.setAmbient(look.ambient);
      wake(g, 160);
    }
    function still(g) { return g.decor && modern() && !motion(); }
    function wanted(g) {
      if (!modern()) return true;
      if (doc.hidden || !g.seen) return false;
      return still(g) ? Date.now() < g.until : true;
    }
    function apply(g) {
      var run = wanted(g);
      if (run === g.run) return;
      g.run = run;
      if (run && !g.alive) { g.alive = true; global.requestAnimationFrame(g.p.loop); }
    }
    function wake(g, ms) {
      g.until = Math.max(g.until, Date.now() + ms);
      apply(g);
      global.clearTimeout(g.timer);
      g.timer = global.setTimeout(function () { apply(g); }, Math.max(0, g.until - Date.now()) + 30);
    }
    function settle() {
      gates.forEach(function (g) {
        skin(g);
        if (still(g)) { g.stilled = true; g.p.spin = false; wake(g, 1400); return; }
        // motion is back: the turn the still mode stopped starts again
        if (g.stilled) { g.stilled = false; g.p.spin = true; }
        apply(g);
      });
    }
    if ('IntersectionObserver' in global) {
      var io = new IntersectionObserver(function (entries) {
        entries.forEach(function (e) {
          var g = gates.filter(function (x) { return x.view === e.target; })[0];
          if (!g) return;
          g.seen = e.isIntersecting;
          if (g.seen && still(g)) wake(g, 400); else apply(g);
        });
      }, { rootMargin: '120px 0px' });
      gates.forEach(function (g) { io.observe(g.view); });
    }
    doc.addEventListener('visibilitychange', function () { gates.forEach(apply); });
    global.addEventListener('resize', function () { gates.forEach(function (g) { if (still(g)) wake(g, 300); }); }, { passive: true });
    doc.addEventListener('bh:uichange', settle);
    if (reducedQuery) {
      if (reducedQuery.addEventListener) reducedQuery.addEventListener('change', settle);
      else if (reducedQuery.addListener) reducedQuery.addListener(settle);
    }
    settle();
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
    bindHomeRail();
    bindHelpKeys();
    bindEventChip();
    bindTypeset();
    bindWorldActions();
    bindOffscreenPause();
    bindAvatarViews();
  }
  if (doc.readyState === 'loading') doc.addEventListener('DOMContentLoaded', ready);
  else ready();
})(window);
