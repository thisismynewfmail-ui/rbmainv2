/* NOOGBLOCK MODERN -- the modern parent landing page (/parent_signup_l_m):
   templates/family/landing_m.html, dressed by static/css/modern/landing.css.

   One scroll tells one story, and this keeps it moving:

   * the bar: glass once the page moves, the chapter being read (a pill and
     a thin bar per chapter that fills as it is read; on narrow screens its
     name and one thread of progress), and the call to action that takes
     over once the hero's has scrolled away (on phones, the dock)
   * the hero: the island wakes right after the headline has painted; every
     message its shield turns away ("haven:blocked") becomes the note a
     parent would get, with quieter news in between; shooting stars, the sky
     leaning with the pointer, and a call to action that leans toward it
   * out there (#why): rain and lightning while it is on screen, each quote
     lit word by word as it is read, the tally counting up, the belt of
     headlines, and the safety tools glitching out and being stamped
   * in here (#safety): the storm clears into dawn as the reader scrolls
     through it (--p), then one day passes: each hour relights the island
     (haven's setLight), turns the sky, moves the sun along its arc, sets
     the clock and has the island act it out
   * Safe Chat for real (each message flies at the phone and is stopped,
     flagged, blanked or let through by /api/family/safechat-demo), the
     dashboard (one tab per child, playing by itself until one is picked),
     the live character, the road through the three steps, the questions
     opening smoothly, and the last island answering a real email address
     with fireworks

   None of it is needed to read the page or to sign up: every call to action
   is a plain link, the questions are <details>, and the stylesheet only
   hides what is waiting to play while html.ml-live is set (here, first) and
   motion is welcome.  Every loop stops off screen and in a hidden tab, and
   with prefers-reduced-motion the page stands still and reads the same. */
(function () {
  'use strict';

  var win = window;
  var doc = document;
  var root = doc.documentElement;
  var FAM = win.FAM || {};

  function media(q) {
    try { return win.matchMedia(q); } catch (e) { return { matches: false }; }
  }
  var reduce = media('(prefers-reduced-motion: reduce)').matches;
  var fine = media('(hover: hover) and (pointer: fine)').matches;
  var hasIO = 'IntersectionObserver' in win;
  /* a browser driven by automation (a screenshot, a test) never scrolls the
     way a reader does: what waits below the fold is simply shown there
     (?ml-watch plays it all as a reader would see it) */
  var automated = !!(win.navigator && win.navigator.webdriver) && !/[?&]ml-watch\b/.test(win.location.search);

  root.classList.add('ml-live');

  /* ------------------------------------------------------------ helpers */
  function $(sel, scope) { return (scope || doc).querySelector(sel); }
  function $$(sel, scope) { return Array.prototype.slice.call((scope || doc).querySelectorAll(sel)); }
  function clamp(v, a, b) { return v < a ? a : (v > b ? b : v); }
  function later(fn, ms) { return win.setTimeout(fn, ms); }
  function pick(list) { return list[Math.floor(Math.random() * list.length)]; }
  function esc(text) {
    if (FAM.esc) return FAM.esc(text);
    return String(text == null ? '' : text).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function icon(name, cls) { return '<svg class="f-ic' + (cls ? ' ' + cls : '') + '" aria-hidden="true"><use href="#i-' + name + '"/></svg>'; }
  /* fn(visible, entry) every time an element comes or goes */
  function watch(el, fn, opts) {
    if (!el) return null;
    if (!hasIO) { fn(true, null); return null; }
    var io = new IntersectionObserver(function (entries) {
      var e = entries[entries.length - 1];
      fn(e.isIntersecting, e);
    }, opts || {});
    io.observe(el);
    return io;
  }
  /* fn() once, the first time an element comes near */
  function near(el, fn, margin) {
    if (!el) return;
    if (!hasIO) { later(fn, 0); return; }
    var io = new IntersectionObserver(function (entries) {
      if (!entries[entries.length - 1].isIntersecting) return;
      io.disconnect();
      fn();
    }, { rootMargin: margin || '600px 0px' });
    io.observe(el);
  }
  function run(name, fn) {
    try { fn(); } catch (err) { if (win.console && console.warn) console.warn('landing:', name, err); }
  }
  function track(name) {
    try { if (FAM.track) FAM.track('Lead', { content_name: 'landing_' + name }); } catch (e) { /* no pixel */ }
  }
  function restartClass(el, cls) {
    if (!el) return;
    el.classList.remove(cls);
    void el.offsetWidth;
    el.classList.add(cls);
  }
  function world(host) { return host && host.haven; }
  function someKid(w) {
    var kids = ((w && w.kids) || []).filter(function (k) { return k.visible !== false; });
    return kids.length ? pick(kids) : null;
  }
  /* an island that cannot start (no WebGL, no engine) keeps the twilight
     photograph of the island in its bubble instead of the dusk sky */
  function mountIsland(host, mode) {
    if (!host || host.haven) return host && host.haven;
    var w = null;
    if (win.Haven && win.Haven.mount) {
      host.setAttribute('data-haven', host.getAttribute('data-haven-lazy') || mode);
      w = win.Haven.mount(host);
    }
    if (!w) host.classList.add('ml-no-gl');
    return w;
  }
  function wake(host, then) {
    if (!host) return;
    near(host, function () {
      if (host.haven) return;
      var w = mountIsland(host, 'panel');
      if (w && then) then(w);
    }, '700px 0px');
  }

  /* =========================================================== THE SCROLL
     One pass per frame, at most.  Where things are is measured once (and
     again whenever the page's height changes), so a frame only reads the
     scroll position and writes a few transforms. */
  var S = { y: 0, vh: 0, vw: 0, max: 1, tasks: [], measures: [] };
  var frameId = 0;
  function topOf(el) { return el.getBoundingClientRect().top + (win.pageYOffset || 0); }
  function measure() {
    S.vh = win.innerHeight || 800;
    S.vw = win.innerWidth || 1200;
    S.max = Math.max(1, root.scrollHeight - S.vh);
    S.measures.forEach(function (fn) { run('measure', fn); });
  }
  function tick() {
    frameId = 0;
    S.y = win.pageYOffset || 0;
    S.tasks.forEach(function (fn) { run('frame', fn); });
  }
  function schedule() { if (!frameId) frameId = win.requestAnimationFrame(tick); }
  var remeasure = (function () {
    var t = 0;
    return function () { clearTimeout(t); t = later(function () { measure(); schedule(); }, 60); };
  })();

  /* every chapter's headline rises word by word as it is revealed (the
     words are split here, so the page as served is untouched; a no-break
     space keeps its words together) */
  run('words', function () {
    if (reduce || automated || !hasIO) return;
    $$('.ml-head h2, .ml-final h2').forEach(function (h) {
      var i = 0;
      Array.prototype.slice.call(h.childNodes).forEach(function (node) {
        if (node.nodeType === 3) {
          var frag = doc.createDocumentFragment();
          node.nodeValue.split(/([ \t\n\r]+)/).forEach(function (part) {
            if (!part) return;
            if (/^[ \t\n\r]+$/.test(part)) { frag.appendChild(doc.createTextNode(part)); return; }
            var w = doc.createElement('span');
            w.className = 'ml-hw';
            w.style.setProperty('--i', String(i++));
            w.textContent = part;
            frag.appendChild(w);
          });
          h.replaceChild(frag, node);
        } else if (node.nodeType === 1) {
          node.classList.add('ml-hu');
          node.style.setProperty('--i', String(i++));
        }
      });
    });
  });

  /* ============================================== reveal, once, on scroll */
  run('reveal', function () {
    var single = $$('[data-ml-reveal]');
    var groups = $$('[data-ml-stagger]');
    groups.forEach(function (g) {
      Array.prototype.forEach.call(g.children, function (child, i) {
        child.style.setProperty('--d', Math.min(i, 9) * 70 + 'ms');
      });
    });
    if (reduce || !hasIO) return;
    if (automated) {
      single.forEach(function (el) { el.removeAttribute('data-ml-reveal'); });
      groups.forEach(function (g) { g.classList.add('is-in'); });
      return;
    }
    function settle(el, delay) {
      later(function () { el.removeAttribute('data-ml-reveal'); el.classList.remove('is-in'); }, 1250 + delay);
    }
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        var el = entry.target;
        io.unobserve(el);
        el.classList.add('is-in');
        if (el.querySelector('.ml-hw, .ml-hu')) el.classList.add('ml-words-in');
        if (el.hasAttribute('data-ml-reveal')) settle(el, parseFloat(el.style.getPropertyValue('--d')) || 0);
      });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.12 });
    single.concat(groups).forEach(function (el) { io.observe(el); });
  });

  /* ============================================ sections: loops on screen */
  run('visible', function () {
    $$('.ml-hero, .ml-why, .ml-in, .ml-final, .ml-sec').forEach(function (sec) {
      watch(sec, function (v) { sec.classList.toggle('is-vis', v); }, { rootMargin: '120px 0px' });
    });
  });

  /* ============================================= calls to action, tracked */
  doc.addEventListener('click', function (e) {
    var cta = e.target.closest && e.target.closest('[data-cta]');
    if (cta) track(cta.getAttribute('data-cta'));
  });

  /* ===================================== in-page links glide to their place */
  doc.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[href^="#"]');
    if (!a || e.defaultPrevented || e.metaKey || e.ctrlKey || e.shiftKey || a.classList.contains('f-sr')) return;
    var id = a.getAttribute('href').slice(1);
    var target = id && doc.getElementById(id);
    if (!target) return;
    e.preventDefault();
    // "In here" begins with the storm clearing; the links land on the day itself
    var land = id === 'safety' ? ($('#safety .ml-head') || target) : target;
    land.scrollIntoView({ behavior: reduce ? 'auto' : 'smooth', block: 'start' });
    try { win.history.replaceState(null, '', '#' + id); } catch (err) { /* file:// */ }
    // the keyboard goes there too: to the chapter's headline
    var to = target.tagName === 'SECTION' ? (target.querySelector('.ml-head h2, h2') || target) : target;
    if (!to.hasAttribute('tabindex') && !/^(A|BUTTON|INPUT|SELECT|TEXTAREA|SUMMARY)$/.test(to.tagName)) to.setAttribute('tabindex', '-1');
    try { to.focus({ preventScroll: true }); } catch (err) { /* old browsers: the scroll is enough */ }
  });

  /* ============================================================ THE BAR */
  run('bar', function () {
    var links = $$('.ml-chapters a[data-spy]');
    var list = $('.ml-chapters');
    var pill = $('.ml-chapters-pill');
    var nowBox = $('#ml-now-btn');
    var nowT = $('#ml-now');
    var nowN = $('#ml-now-n');
    var thread = $('.ml-progress i');
    var sheetList = $('#ml-sheet-list');
    var chapters = $$('[data-chapter]').map(function (el) {
      var num = el.querySelector('.ml-head .ml-num');
      return { el: el, id: el.getAttribute('data-chapter'), name: el.getAttribute('data-chapter-name') || '',
               short: el.getAttribute('data-chapter-short') || '', num: num ? num.textContent.trim() : '', top: 0, h: 1 };
    });
    // (the smallest bars say a long name shorter)
    var tiny = media('(max-width: 380px)');
    function onTiny() { current = ''; schedule(); }
    if (tiny.addEventListener) tiny.addEventListener('change', onTiny);
    else if (tiny.addListener) tiny.addListener(onTiny);
    function chapterOf(id) {
      var c = null;
      chapters.forEach(function (ch) { if (ch.id === id) c = ch; });
      return c;
    }
    /* the chapter sheet's rows: the bar's own links, numbered like their
       chapters (the questions, which have no number, get a "?") */
    var rows = {};
    if (sheetList) {
      links.forEach(function (a) {
        var id = a.getAttribute('data-spy');
        var c = chapterOf(id);
        var li = doc.createElement('li');
        li.innerHTML = '<a href="#' + esc(id) + '" data-spy="' + esc(id) + '">' +
          '<span class="ml-sheet-n" aria-hidden="true">' + esc((c && c.num) || '?') + '</span>' +
          '<span class="ml-sheet-t">' + esc(a.textContent.trim()) + '</span>' +
          '<i class="ml-sheet-bar" aria-hidden="true"><b></b></i></a>';
        sheetList.appendChild(li);
        rows[id] = li.firstChild;
      });
    }
    var segs = links.map(function (a) {
      var id = a.getAttribute('data-spy');
      var row = rows[id] || null;
      return { a: a, b: a.querySelector('.ml-seg b'), row: row, rb: row ? row.querySelector('.ml-sheet-bar b') : null,
               c: chapterOf(id), p: -1 };
    });
    // with the script running, the narrow bar's label opens the chapters
    if (nowBox && sheetList) nowBox.hidden = false;
    var lit = null, current = '', scrolled = false;

    function place(a) {
      if (!pill || !list) return;
      if (!a) { list.classList.remove('has-on'); return; }
      pill.style.width = a.offsetWidth + 'px';
      pill.style.transform = 'translateX(' + a.offsetLeft + 'px)';
      list.classList.add('has-on');
    }
    S.measures.push(function () {
      chapters.forEach(function (c) { c.top = topOf(c.el); c.h = Math.max(1, c.el.offsetHeight); });
      if (lit) place(lit);
    });
    S.tasks.push(function () {
      var y = S.y, line = y + S.vh * 0.34;
      var s = y > 24;
      if (s !== scrolled) { scrolled = s; root.classList.toggle('ml-scrolled', s); }
      if (thread) thread.style.setProperty('--p', clamp(y / S.max, 0, 1).toFixed(4));
      var cur = chapters.length ? chapters[0] : null;
      chapters.forEach(function (c) { if (c.top <= line) cur = c; });
      segs.forEach(function (sg) {
        if (!sg.c || !sg.b) return;
        var p = clamp((line - sg.c.top) / sg.c.h, 0, 1);
        if (Math.abs(p - sg.p) < 0.002) return;
        sg.p = p;
        sg.b.style.setProperty('--p', p.toFixed(3));
        if (sg.rb) sg.rb.style.setProperty('--p', p.toFixed(3));
      });
      if (cur && cur.id !== current) {
        current = cur.id;
        // a chapter without a link keeps the last one lit
        var a = null;
        links.forEach(function (l) { if (l.getAttribute('data-spy') === current) a = l; });
        if (a || current === 'main') {
          segs.forEach(function (sg) {
            var on = sg.a === a;
            sg.a.classList.toggle('is-on', on);
            if (on) sg.a.setAttribute('aria-current', 'true'); else sg.a.removeAttribute('aria-current');
            if (sg.row) {
              sg.row.classList.toggle('is-on', on);
              if (on) sg.row.setAttribute('aria-current', 'true'); else sg.row.removeAttribute('aria-current');
            }
          });
          lit = a;
          place(a);
        }
        if (nowT) {
          // (at the top, before any chapter: just "Chapters")
          nowT.textContent = (tiny.matches && cur.short) || cur.name || 'Chapters';
          if (nowN) nowN.textContent = cur.name ? cur.num : '';
          if (nowBox) {
            nowBox.classList.toggle('has-chapter', !!cur.name);
            nowBox.setAttribute('aria-label', cur.name ? 'Chapters: now reading ' + cur.name : 'Chapters');
            if (!reduce) restartClass(nowBox, 'is-swap');
          }
        }
      }
    });
  });

  /* ================================================= the chapter sheet
     Narrow bars have no room for the chapters: their label opens them as a
     sheet (phones: from the bottom; wider: under the bar), with the chapter
     being read lit and the way in at its foot. */
  run('sheet', function () {
    var btn = $('#ml-now-btn');
    var sheet = $('#ml-sheet');
    if (!btn || !sheet || btn.hidden) return;
    var panel = sheet.querySelector('.ml-sheet-panel');
    var narrow = media('(max-width: 1180px)');
    var open = false, hideTimer = 0;
    function items() {
      return $$('a[href], button', panel).filter(function (el) { return el.offsetWidth || el.offsetHeight; });
    }
    function show() {
      if (open) return;
      open = true;
      clearTimeout(hideTimer);
      sheet.hidden = false;
      void sheet.offsetWidth;
      sheet.classList.add('is-open');
      root.classList.add('ml-sheet-open');
      btn.setAttribute('aria-expanded', 'true');
      var first = panel.querySelector('.ml-sheet-list a.is-on') || panel.querySelector('.ml-sheet-list a');
      if (first) first.focus({ preventScroll: true });
    }
    function hide(giveBack) {
      if (!open) return;
      open = false;
      sheet.classList.remove('is-open');
      root.classList.remove('ml-sheet-open');
      btn.setAttribute('aria-expanded', 'false');
      hideTimer = later(function () { sheet.hidden = true; }, reduce ? 0 : 460);
      if (giveBack !== false) btn.focus({ preventScroll: true });
    }
    btn.addEventListener('click', function () { if (open) hide(); else show(); });
    sheet.addEventListener('click', function (e) {
      if (e.target.closest('[data-sheet-close]')) { hide(); return; }
      // a chapter: the sheet goes, and the page's own link handler glides there
      if (e.target.closest('a[href^="#"]')) hide(false);
    });
    doc.addEventListener('keydown', function (e) {
      if (!open) return;
      if (e.key === 'Escape') { e.preventDefault(); hide(); return; }
      if (e.key !== 'Tab') return;
      // (a dialog: the keyboard stays inside it)
      var list = items();
      if (!list.length) return;
      var first = list[0], last = list[list.length - 1];
      if (e.shiftKey && doc.activeElement === first) { e.preventDefault(); last.focus(); }
      else if (!e.shiftKey && doc.activeElement === last) { e.preventDefault(); first.focus(); }
      else if (!panel.contains(doc.activeElement)) { e.preventDefault(); first.focus(); }
    });
    function onWide(e) { if (!e.matches) hide(false); }
    if (narrow.addEventListener) narrow.addEventListener('change', onWide);
    else if (narrow.addListener) narrow.addListener(onWide);
  });

  /* ======================================= the bar's call to action, the dock */
  run('cta', function () {
    var heroCta = $('#hero-cta');
    // (the end: its form, not the section -- the headline above it is no
    // way in by itself)
    var finalForm = $('#start .ml-form') || $('#start');
    var foot = $('.ml-foot');
    var navCta = $('.ml-nav-cta');
    var dock = $('#ml-dock');
    var dockLink = dock ? dock.querySelector('a') : null;
    var navEnd = navCta ? navCta.parentNode : null;
    var heroGone = false, formHere = false, footHere = false, others = 0;
    /* while it is away, the bar's end slides over into its place */
    var measured = false;
    function room() {
      if (!navEnd) return;
      var shown = win.getComputedStyle(navCta).display !== 'none';
      var w = (shown && navCta.offsetWidth ? navCta.offsetWidth + 8 : 0) + 'px';
      if (!measured) {
        // the first measurement lands without a slide
        measured = true;
        navEnd.style.transition = 'none';
        navEnd.style.setProperty('--cta-w', w);
        void navEnd.offsetWidth;
        navEnd.style.transition = '';
        return;
      }
      navEnd.style.setProperty('--cta-w', w);
    }
    room();
    win.addEventListener('resize', room);
    if (doc.fonts && doc.fonts.ready) doc.fonts.ready.then(room);
    function update() {
      // the bar's own: on once the hero's has gone, and then for the rest of
      // the page -- it sits outside the reading, so it slides in once rather
      // than every time another call to action comes and goes
      var on = heroGone;
      root.classList.toggle('ml-cta-on', on);
      if (navCta) {
        navCta.tabIndex = on ? 0 : -1;
        navCta.setAttribute('aria-hidden', on ? 'false' : 'true');
      }
      // the dock (phones) is in the reading: it steps aside for the page's
      // own calls to action, for the demos while they are in use, and for the
      // form at the end
      var dockOn = heroGone && !formHere && !footHere && others === 0;
      if (dock) {
        dock.classList.toggle('show', dockOn);
        dock.setAttribute('aria-hidden', dockOn ? 'false' : 'true');
        if (dockLink) dockLink.tabIndex = dockOn ? 0 : -1;
      }
    }
    watch(heroCta, function (v, e) { heroGone = !v && !!e && e.boundingClientRect.top < 0; update(); });
    watch(finalForm, function (v) { formHere = v; update(); }, { rootMargin: '0px 0px -90px 0px', threshold: 0.5 });
    watch(foot, function (v) { footHere = v; update(); });
    function aside(el, margin) {
      var seen = false;
      watch(el, function (v) {
        if (v === seen) return;
        seen = v;
        others += v ? 1 : -1;
        update();
      }, { rootMargin: margin });
    }
    // (one call to action at a time: the dock steps aside for the page's own...)
    $$('main [data-cta]').forEach(function (a) {
      if (a.getAttribute('data-cta') !== 'hero') aside(a, '0px 0px -90px 0px');
    });
    // (...and never covers something to tap: the two demos, the whole time any
    // of them is on screen)
    $$('.ml-try-grid, #demo').forEach(function (el) { aside(el, '0px'); });
  });

  /* ============================================================= NOTES
     What a parent would be told, stacked: the newest in front, older ones
     stepping back behind it, each leaving after a while. */
  function Notes(box) { this.box = box; this.list = []; this.last = 0; }
  Notes.prototype.push = function (spec) {
    if (!this.box) return;
    var n = doc.createElement('div');
    n.className = 'ml-note';
    n.innerHTML = '<span class="ml-note-ic ' + (spec.ic || '') + '">' + icon(spec.icon || 'shield-check', 'sm') + '</span>' +
      '<span class="ml-note-t"><b>' + esc(spec.title) + '</b>' +
      (spec.meter ? '<span class="ml-note-meter"><i></i></span>' : '<small>' + esc(spec.sub || '') + '</small>') +
      '</span><span class="ml-note-when">now</span>';
    this.box.appendChild(n);
    this.list.unshift(n);
    var self = this;
    n._t = later(function () { self.drop(n); }, spec.ms || 5600);
    this.layout();
  };
  Notes.prototype.layout = function () {
    while (this.list.length > 3) this.drop(this.list[this.list.length - 1]);
    this.list.forEach(function (n, i) { n.setAttribute('data-pos', String(i)); });
  };
  Notes.prototype.drop = function (n) {
    var i = this.list.indexOf(n);
    if (i < 0) return;
    this.list.splice(i, 1);
    clearTimeout(n._t);
    n.classList.add('is-out');
    later(function () { if (n.parentNode) n.parentNode.removeChild(n); }, 520);
    this.layout();
  };
  function listenBlocked(host, notes, who) {
    if (!host) return;
    host.addEventListener('haven:blocked', function (e) {
      var d = e.detail || {};
      var now = Date.now();
      if (now - notes.last < 1600 || doc.hidden) return;
      notes.last = now;
      notes.push(d.storm
        ? { icon: 'shield-check', title: d.title, sub: 'Rain outside, sunshine in · nothing got through' }
        : { icon: 'shield-check', title: d.title, sub: who + ' never saw it · you’ve been told' });
    });
  }

  /* ============================================================== HERO */
  run('hero', function () {
    var hero = $('#hero');
    var host = $('#ml-hero-host');
    var orb = hero ? hero.querySelector('.ml-orb') : null;
    var sky = hero ? hero.querySelector('.ml-hero-sky') : null;
    var notes = new Notes($('#ml-hero-notes'));
    var visible = true;
    watch(hero, function (v) { visible = v; });

    /* the island, right after the headline has painted */
    function mount() { mountIsland(host, 'hero'); }
    if (host) {
      host.addEventListener('haven:ready', function () { if (orb) orb.classList.add('is-ready'); });
      listenBlocked(host, notes, 'Mia');
      // once the page has settled (idle, or 1.2s at the latest), so the
      // headline and the first paint never wait on the 3D
      (win.requestIdleCallback || function (f) { return later(f, 600); })(mount, { timeout: 1200 });
    }

    /* the quieter news, between the blocks */
    var GOOD = [
      { ic: 'good', icon: 'pulse', title: 'Mia is playing Sky Sprint', sub: 'With 2 approved friends' },
      { ic: 'good', icon: 'user-check', title: 'You approved Leo', sub: 'Mia’s new friend · just now' },
      { ic: 'sun', icon: 'clock', title: '42 of 60 minutes today', meter: true },
      { ic: 'grape', icon: 'moon', title: 'Quiet hours at 8:00 pm', sub: 'Games rest until morning' }
    ];
    if (reduce) {
      notes.push({ ic: 'good', icon: 'user-check', title: 'You approved Leo', sub: 'Mia’s new friend · just now', ms: 1e9 });
    } else {
      var g = 0;
      later(function next() {
        if (visible && !doc.hidden && Date.now() - notes.last > 2200) notes.push(GOOD[g++ % GOOD.length]);
        later(next, 9000 + Math.random() * 3000);
      }, 2400);
    }

    /* the call to action: the island cheers when it is about to be pressed,
       and (fine pointers) the button leans toward the cursor */
    var cta = hero ? hero.querySelector('[data-magnet]') : null;
    var lastCheer = 0;
    function cheer() {
      var w = world(host);
      if (!w || reduce || Date.now() - lastCheer < 6000) return;
      lastCheer = Date.now();
      var k = someKid(w);
      if (k) { k.vy = 14; k.happy = 1.6; if (w.say) w.say(k, pick(['yay!', 'come play!', 'hi!'])); if (w.heart) w.heart(k); }
    }
    if (cta) {
      cta.addEventListener('pointerenter', cheer);
      cta.addEventListener('focus', cheer);
    }
    if (cta && fine && !reduce) {
      var tx = 0, ty = 0, pulling = false, raf = 0;
      var write = function () {
        raf = 0;
        cta.style.setProperty('--mx', tx.toFixed(1) + 'px');
        cta.style.setProperty('--my', ty.toFixed(1) + 'px');
      };
      hero.addEventListener('pointermove', function (e) {
        if (e.pointerType && e.pointerType !== 'mouse') return;
        var r = cta.getBoundingClientRect();
        var cx = r.left + r.width / 2 - tx, cy = r.top + r.height / 2 - ty;
        var dx = e.clientX - cx, dy = e.clientY - cy;
        var reach = r.width / 2 + 60, reachY = r.height / 2 + 50;
        var inside = Math.abs(dx) < reach && Math.abs(dy) < reachY;
        if (inside) {
          if (!pulling) { pulling = true; cta.classList.remove('is-release'); cta.classList.add('is-pulling'); }
          tx = clamp(dx * 0.14, -12, 12); ty = clamp(dy * 0.3, -9, 9);
        } else if (pulling) {
          pulling = false; tx = 0; ty = 0;
          cta.classList.remove('is-pulling'); cta.classList.add('is-release');
        } else return;
        if (!raf) raf = win.requestAnimationFrame(write);
      });
      hero.addEventListener('pointerleave', function () {
        if (!pulling) return;
        pulling = false; tx = 0; ty = 0;
        cta.classList.remove('is-pulling'); cta.classList.add('is-release');
        if (!raf) raf = win.requestAnimationFrame(write);
      });
    }

    /* the sky leans a little with the pointer, and the stars drift slower
       than the page as it scrolls */
    if (sky && !reduce) {
      if (fine) {
        var px = 0, py = 0, sraf = 0;
        hero.addEventListener('pointermove', function (e) {
          px = (e.clientX / S.vw - 0.5) * 2;
          py = (e.clientY / S.vh - 0.5) * 2;
          if (sraf) return;
          sraf = win.requestAnimationFrame(function () {
            sraf = 0;
            sky.style.setProperty('--px', px.toFixed(3));
            sky.style.setProperty('--py', py.toFixed(3));
          });
        });
      }
      var lastSy = -1;
      S.tasks.push(function () {
        if (S.y > S.vh * 1.4) return;
        var sy = Math.round(S.y * 0.32);
        if (sy === lastSy) return;
        lastSy = sy;
        sky.style.setProperty('--sy', sy + 'px');
      });
    }

    /* a shooting star, now and then */
    var star = hero ? hero.querySelector('.ml-shoot') : null;
    if (star && !reduce) {
      later(function shoot() {
        if (visible && !doc.hidden) {
          star.style.setProperty('--sx', (6 + Math.random() * 52).toFixed(1) + '%');
          star.style.setProperty('--sy0', (6 + Math.random() * 26).toFixed(1) + '%');
          star.style.setProperty('--sa', (12 + Math.random() * 18).toFixed(1) + 'deg');
          restartClass(star, 'go');
        }
        later(shoot, 6500 + Math.random() * 7000);
      }, 3200);
    }
  });

  /* ========================================================= OUT THERE
     (rain while it is on screen -- landing.css; the evidence is let speak for
     itself, without lightning) */

  /* each quote is lit word by word as it is read (a word lit stays lit): it
     starts as it comes up the screen and is whole by the time its last line
     passes 70% of the way up, so a quote stopped at in the middle of the
     screen always reads complete */
  var quotes = [];
  run('quotes', function () {
    quotes = $$('[data-quote]').map(function (fig) {
      var text = fig.querySelector('[data-words]');
      var words = [];
      if (text && !reduce && !automated) {
        (function walk(node) {
          Array.prototype.slice.call(node.childNodes).forEach(function (child) {
            if (child.nodeType === 3) {
              var frag = doc.createDocumentFragment();
              child.nodeValue.split(/(\s+)/).forEach(function (part) {
                if (!part) return;
                if (/^\s+$/.test(part)) { frag.appendChild(doc.createTextNode(part)); return; }
                var w = doc.createElement('span');
                w.className = 'ml-wd';
                w.textContent = part;
                frag.appendChild(w);
                words.push(w);
              });
              node.replaceChild(frag, child);
            } else if (child.nodeType === 1) {
              walk(child);
            }
          });
        })(text);
      }
      if (!words.length) fig.classList.add('lit');
      return { fig: fig, text: text, words: words, lit: 0, top: 0, h: 1 };
    });
    S.measures.push(function () {
      quotes.forEach(function (q) { if (q.text) { q.top = topOf(q.text); q.h = Math.max(1, q.text.offsetHeight); } });
    });
    S.tasks.push(function () {
      quotes.forEach(function (q) {
        if (!q.words.length || q.lit >= q.words.length) return;
        var top = q.top - S.y;
        if (top > S.vh || top + q.h < 0) return;
        var p = clamp((S.vh * 0.82 - top) / (q.h + S.vh * 0.12), 0, 1);
        var n = Math.ceil(p * q.words.length);
        while (q.lit < n) q.words[q.lit++].classList.add('on');
        if (q.lit >= q.words.length) later(function () { q.fig.classList.add('lit'); }, 200);
      });
    });
  });

  /* the tally counts up when it is reached */
  run('tally', function () {
    $$('[data-count-to]').forEach(function (b) {
      var to = parseInt(b.getAttribute('data-count-to'), 10) || 0;
      if (reduce || !hasIO || automated) return;
      b.textContent = '0';
      var done = false;
      watch(b, function (v) {
        if (!v || done) return;
        done = true;
        later(function () {
          if (win.BHUI && win.BHUI.count) win.BHUI.count(b, to, { from: 0, duration: 1300 });
          else if (FAM.countUp) FAM.countUp(b, to, 1300);
          else b.textContent = String(to);
        }, 250);
      }, { threshold: 0.6 });
    });
  });

  /* the belt of headlines: a second copy follows the first so it never runs
     out; a hover, a focus or a touch holds it */
  run('belt', function () {
    var belt = $('[data-belt]');
    if (!belt || reduce) return;
    var track = belt.querySelector('.ml-belt-track');
    $$('.ml-clip', track).forEach(function (li) {
      var copy = li.cloneNode(true);
      copy.setAttribute('aria-hidden', 'true');
      $$('a', copy).forEach(function (a) { a.tabIndex = -1; });
      track.appendChild(copy);
    });
    belt.classList.add('is-live');
    function speed() { belt.style.setProperty('--belt', Math.round(track.scrollWidth / 2 / 42) + 's'); }
    speed();
    win.addEventListener('resize', speed);
    var release = 0;
    belt.addEventListener('touchstart', function () { clearTimeout(release); belt.classList.add('is-held'); }, { passive: true });
    belt.addEventListener('touchend', function () { release = later(function () { belt.classList.remove('is-held'); }, 2400); }, { passive: true });
  });

  /* the safety tools glitch out and get stamped, one after another */
  run('tools', function () {
    var slots = $$('.ml-slot');
    if (!slots.length) return;
    if (reduce || !hasIO || automated) { slots.forEach(function (s) { s.classList.add('is-struck'); }); return; }
    var queue = 0;
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        io.unobserve(entry.target);
        var el = entry.target;
        var wait = queue * 260;
        queue++;
        later(function () { el.classList.add('is-struck'); queue = Math.max(0, queue - 1); }, 260 + wait);
      });
    }, { threshold: 0.55 });
    slots.forEach(function (s) { io.observe(s); });
  });

  /* ================================================= smooth disclosures */
  function smoothDetails(details) {
    var summary = details.querySelector('summary');
    var body = details.querySelector('.ml-a, .ml-details-body');
    if (!summary || !body || reduce || !body.animate) return;
    summary.addEventListener('click', function (e) {
      e.preventDefault();
      if (details._anim) { details._anim.cancel(); details._anim = null; }
      if (details.open && !details.classList.contains('is-closing')) {
        details.classList.add('is-closing');
        var h = body.offsetHeight;
        var a = body.animate([{ height: h + 'px', opacity: 1 }, { height: '0px', opacity: 0 }],
          { duration: 320, easing: 'cubic-bezier(.4, 0, .2, 1)' });
        details._anim = a;
        a.onfinish = function () { details.open = false; details.classList.remove('is-closing'); details._anim = null; remeasure(); };
      } else {
        details.classList.remove('is-closing');
        details.open = true;
        var h2 = body.offsetHeight;
        var b = body.animate([{ height: '0px', opacity: 0 }, { height: h2 + 'px', opacity: 1 }],
          { duration: 460, easing: 'cubic-bezier(.16, 1, .3, 1)' });
        details._anim = b;
        b.onfinish = function () { details._anim = null; remeasure(); };
      }
    });
  }
  run('details', function () { $$('details.ml-q, details.ml-details').forEach(smoothDetails); });

  /* ======================================================== IN HERE */
  run('story', function () {
    var story = $('#safety');
    if (!story) return;
    var turn = story.querySelector('[data-turn]');
    var beats = $$('.ml-beat', story);
    var stage = story.querySelector('.ml-stage');
    var host = $('#ml-story-host');
    var notes = new Notes($('#ml-story-notes'));
    var clock = story.querySelector('.ml-clock');
    var clockTime = $('#ml-clock-time');
    var clockAmpm = $('#ml-clock-ampm');
    var clockLabel = $('#ml-clock-label');
    var narrow = media('(max-width: 1023px)');
    var beat = 0, night = false, nightTimer = 0, stormed = false;
    var head = story.querySelector('.ml-wrap > .ml-head');
    var turnTop = 0, turnH = 1, headTop = 0, beatTops = [], beatEnds = [], slot = 0, lastP = -1;
    var NOTES = {
      1: { ic: 'good', icon: 'user-check', title: 'You approved Leo', sub: 'Mia’s new friend · just now' },
      2: { icon: 'shield-check', title: 'Safe Chat blocked a phone number', sub: 'Mia never saw it · you’ve been told' },
      3: { ic: 'sun', icon: 'coin', title: 'Spent today: $0', sub: 'Nothing here costs real money' },
      4: { ic: 'grape', icon: 'moon', title: 'Quiet hours have started', sub: 'Games rest until 7:00 am' }
    };
    // (with reduced motion nothing moves on the island, so each hour's note is
    // the hour's news, and it stays until the next hour replaces it)
    function still(n) {
      if (!NOTES[n]) return;
      notes.list.slice().forEach(function (old) { notes.drop(old); });
      var spec = {};
      for (var key in NOTES[n]) if (Object.prototype.hasOwnProperty.call(NOTES[n], key)) spec[key] = NOTES[n][key];
      spec.ms = 1e9;
      notes.push(spec);
    }

    function paint() { story.setAttribute('data-beat', String(beat === 4 && night ? 5 : beat)); }
    /* what the island acts out at each hour */
    function act(n) {
      var w = world(host);
      var light = n >= 1 && beats[n - 1] ? beats[n - 1].getAttribute('data-light') : 'dawn';
      if (host) host.setAttribute('data-light', light);       // for an island not yet awake
      clearTimeout(nightTimer);
      night = false;
      paint();
      if (w) w.setLight(light);
      if (reduce) { still(n); return; }
      // the island acts only what the page tells it (data-haven-calm); and
      // whatever hour this is, the kids are out again after a bedtime
      if (w && w.quiet) w.quiet(false);
      if (n === 1) {
        later(function () {
          var ww = world(host), k = ww && someKid(ww);
          if (k && !reduce) { k.vy = 14; k.happy = 1.4; ww.say(k, pick(['hi Leo!', 'new friend!', 'yay!'])); ww.heart(k); }
          notes.push(NOTES[1]);
        }, 500);
      } else if (n === 2) {
        // one message, blocked at the shield (the island keeps it to one in
        // flight at a time, so the moment reads clearly)
        if (w && !reduce) w.launch();
      } else if (n === 3) {
        if (w && !reduce) w.event('balloons');
        later(function () { notes.push(NOTES[3]); }, 700);
      } else if (n === 4) {
        if (w && !reduce) w.event('lanterns');
        later(function () { notes.push(NOTES[4]); }, 900);
        // and then it is night
        nightTimer = later(function () {
          if (beat !== 4) return;
          night = true;
          paint();
          var ww = world(host);
          if (ww) ww.setLight('night');
          // bedtime: no more chatter, and the kids walk home and go in
          if (ww && ww.quiet) ww.quiet(true);
        }, 4200);
      }
    }
    function setBeat(n) {
      if (n === beat) return;
      beat = n;
      beats.forEach(function (b, i) { b.classList.toggle('is-on', i === n - 1); });
      var b = beats[n - 1];
      if (b && clockTime) {
        clockTime.textContent = b.getAttribute('data-time');
        clockAmpm.textContent = b.getAttribute('data-ampm');
        clockLabel.textContent = b.getAttribute('data-label');
        if (!reduce) restartClass(clock, 'tick');
      }
      act(n);
    }

    if (host) {
      listenBlocked(host, notes, 'Mia');
      wake(host, function () {
        // woken on its way into view: catch up with the hour being read
        if (beat) act(beat);
        // the first time it is seen, the storm from "out there" is still
        // raging round it -- and stays outside
        watch(host, function (v) {
          var w = world(host);
          if (!v || stormed || !w || reduce) return;
          stormed = true;
          if (beat <= 1) w.event('storm');
        }, { threshold: 0.4 });
      });
    }

    S.measures.push(function () {
      if (turn) { turnTop = topOf(turn); turnH = Math.max(1, turn.offsetHeight); }
      headTop = head ? topOf(head) : 0;
      if (narrow.matches) {
        // the cards stick in a reading slot: where each one holds comes from
        // its hour's own box, which does not stick
        var first = beats[0] && beats[0].querySelector('.ml-beat-card');
        slot = first ? parseFloat(win.getComputedStyle(first).top) || 0 : 0;
        beatTops = beats.map(function (b) { return topOf(b); });
        beatEnds = beats.map(function (b, k) {
          var card = b.querySelector('.ml-beat-card');
          return beatTops[k] + b.offsetHeight - (card ? card.offsetHeight : 0);
        });
      } else {
        slot = 0;
        beatTops = beats.map(function (b) { return topOf(b.querySelector('.ml-beat-card') || b); });
        beatEnds = [];
      }
    });
    S.tasks.push(function () {
      var y = S.y, vh = S.vh;
      // the turn: the storm clears as it is scrolled through
      if (turn && !reduce) {
        var span = Math.max(1, turnH - vh * 0.85);
        var p = clamp((y - turnTop + vh * 0.2) / span, 0, 1);
        if (Math.abs(p - lastP) > 0.0015) {
          lastP = p;
          story.style.setProperty('--p', p.toFixed(4));
        }
      }
      // the hour: the last beat whose card has reached the reading line
      // (narrow screens: the slot under the island)
      var line = narrow.matches && slot ? slot + 60 : vh * 0.56;
      var n = 0;
      for (var i = 0; i < beatTops.length; i++) if (beatTops[i] - y < line) n = i + 1;
      // arriving at the day, its first hour is already lit (the island and
      // the clock are at 7:45 from the start)
      if (!n && head && headTop - y < vh * 0.7) n = 1;
      setBeat(n);
      if (narrow.matches && slot) {
        beats.forEach(function (b, k) {
          var past = beatEnds[k] - y < slot - 40;
          if (past !== b.classList.contains('is-past')) b.classList.toggle('is-past', past);
        });
      }
    });
  });

  /* ================================================== be the stranger */
  run('safechat', function () {
    var form = $('#try-form');
    if (!form) return;
    var thread = $('#try-thread');
    var input = $('#try-text');
    var shield = $('#try-shield');
    var shieldText = $('#try-shield-text');
    var alertCard = $('#try-alert');
    var alertText = $('#try-alert-text');
    var chips = $('#try-chips');
    var device = $('.ml-try-device');
    var navBar = $('.ml-nav-bar');
    var stacked = media('(max-width: 1023px)');
    var coarse = media('(pointer: coarse)');
    var busy = false, alertTimer = 0, shieldTimer = 0;

    function trim() { while (thread.children.length > 7) thread.removeChild(thread.firstChild); }
    function setShield(state, text) {
      clearTimeout(shieldTimer);
      shield.classList.remove('is-checking', 'is-block', 'is-flag', 'is-pass');
      if (state) { void shield.offsetWidth; shield.classList.add(state); }
      if (shieldText) shieldText.textContent = text || 'Safe Chat is on';
      if (state && state !== 'is-checking') {
        shieldTimer = later(function () {
          shield.classList.remove('is-block', 'is-flag', 'is-pass');
          if (shieldText) shieldText.textContent = 'Safe Chat is on';
        }, 2600);
      }
    }
    function alertParent(text, kind) {
      clearTimeout(alertTimer);
      alertText.textContent = text;
      alertCard.classList.toggle('is-flag', kind === 'flag');
      alertCard.classList.remove('show');
      void alertCard.offsetWidth;
      alertCard.classList.add('show');
      alertTimer = later(function () { alertCard.classList.remove('show'); }, 4800);
    }
    // (on narrower screens it is a notification at the top of the screen: a
    // tap puts it away, as one would)
    alertCard.addEventListener('click', function () {
      clearTimeout(alertTimer);
      alertCard.classList.remove('show');
    });
    // (and it belongs to this demo: it goes when the demo is scrolled away)
    watch($('#try'), function (v) {
      if (v || !alertCard.classList.contains('show')) return;
      clearTimeout(alertTimer);
      alertCard.classList.remove('show');
    });
    /* One column (phones, tablets): the chips sit under the phone.  Before a
       message flies, the page glides just enough for the phone and the chips
       to share the screen -- what happens to the message is the point. */
    function frame() {
      if (!stacked.matches || !device) return Promise.resolve();
      // (whatever in the section is still waiting to rise in stands in its
      // place now: it is being used, and its place is what is measured)
      var grid = device.parentNode;
      $$('[data-ml-reveal]', grid).forEach(function (el) { el.removeAttribute('data-ml-reveal'); el.classList.remove('is-in'); });
      $$('[data-ml-stagger]', grid).forEach(function (g) { g.classList.add('is-in'); });
      var vh = win.innerHeight || S.vh;
      var minTop = (navBar ? navBar.getBoundingClientRect().bottom : 0) + 12;
      var maxBottom = vh - 12;
      var top = device.getBoundingClientRect().top;
      var bottom = form.getBoundingClientRect().bottom;
      var dy = 0;
      if (bottom - top <= maxBottom - minTop) {
        if (top < minTop) dy = top - minTop;
        else if (bottom > maxBottom) dy = bottom - maxBottom;
      } else {
        // (too tall for the screen: the newest messages, the shield, the chips)
        var from = shield.getBoundingClientRect().top - 200;
        if (from < minTop) dy = from - minTop;
        else if (bottom > maxBottom) dy = Math.min(bottom - maxBottom, from - minTop);
      }
      if (Math.abs(dy) < 6) return Promise.resolve();
      return new Promise(function (resolve) {
        var done = false;
        function finish() {
          if (done) return;
          done = true;
          win.removeEventListener('scrollend', finish);
          resolve();
        }
        if ('onscrollend' in win) win.addEventListener('scrollend', finish);
        later(finish, reduce ? 30 : 700);
        win.scrollBy({ top: dy, left: 0, behavior: reduce ? 'auto' : 'smooth' });
      });
    }
    function blankedHTML(text) {
      return esc(text).replace(/•+/g, function (m) { return '<span class="ml-blank">' + m + '</span>'; });
    }
    function deliver(text, res) {
      var el = doc.createElement('div');
      if (!res.ok) {
        el.className = 'ml-msg them is-stranger';
        el.innerHTML = '<b>Stranger</b>' + esc(text) + '<span class="ml-v err">' + esc(res.error || 'Try again in a moment.') + '</span>';
      } else if (res.action === 'block') {
        el.className = 'ml-sys';
        el.innerHTML = icon('shield-check', 'sm') + '<span><b>Blocked by Safe Chat.</b> It contained ' + esc(res.what) + '. Mia never saw it.</span>';
      } else if (res.action === 'mask') {
        el.className = 'ml-msg them is-stranger is-masked';
        el.innerHTML = '<b>Stranger</b>' + blankedHTML(res.masked || text) + '<span class="ml-v mask">' + icon('eye-off', 'sm') + 'Strong language blanked out</span>';
      } else if (res.action === 'flag') {
        el.className = 'ml-msg them is-stranger';
        el.innerHTML = '<b>Stranger</b>' + esc(text) + '<span class="ml-v flag">' + icon('bell', 'sm') + 'Delivered — and you were told</span>';
      } else {
        el.className = 'ml-msg them is-stranger';
        // (say what was looked for, not that the message is harmless)
        el.innerHTML = '<b>Stranger</b>' + esc(text) + '<span class="ml-v ok">' + icon('check', 'sm') + 'Delivered — no personal details, links or invites in it</span>';
      }
      thread.appendChild(el);
      trim();
      if (!res.ok) { setShield(null); return; }
      if (res.action === 'block') {
        setShield('is-block', 'Stopped by Safe Chat');
        alertParent('Safe Chat blocked ' + res.what + ' sent to Mia.', 'block');
      } else if (res.action === 'flag') {
        setShield('is-flag', 'Delivered · you were told');
        alertParent('Safe Chat spotted ' + res.what + ' in a message to Mia.', 'flag');
      } else if (res.action === 'mask') {
        setShield('is-pass', 'Delivered · language blanked');
      } else {
        setShield('is-pass', 'Delivered · checked');
      }
    }
    /* the message flies from where it was sent to the foot of the phone,
       where Safe Chat sits; it bounces off or goes through */
    function fly(fromEl, text, good) {
      if (reduce || !fromEl || !doc.body.animate) return null;
      var fr = fromEl.getBoundingClientRect();
      var sr = shield.getBoundingClientRect();
      if (!fr.width || sr.bottom < 0 || sr.top > S.vh) return null;
      var el = doc.createElement('div');
      el.className = 'ml-fly' + (good ? ' is-good' : '');
      el.setAttribute('aria-hidden', 'true');
      el.textContent = text;
      doc.body.appendChild(el);
      var w = el.offsetWidth, h = el.offsetHeight;
      var sx = fr.left + fr.width / 2 - w / 2, sy = fr.top + fr.height / 2 - h / 2;
      var tx = sr.left + sr.width / 2 - w / 2, ty = sr.top + sr.height / 2 - h / 2;
      var mx = (sx + tx) / 2, my = Math.min(sy, ty) - Math.min(120, Math.abs(tx - sx) * 0.25 + 40);
      var anim = el.animate([
        { transform: 'translate(' + sx + 'px,' + sy + 'px) scale(.9)', opacity: 0 },
        { transform: 'translate(' + mx + 'px,' + my + 'px) scale(1.02)', opacity: 1, offset: 0.55 },
        { transform: 'translate(' + tx + 'px,' + ty + 'px) scale(.94)', opacity: 1 }
      ], { duration: 680, easing: 'cubic-bezier(.33, .7, .2, 1)', fill: 'forwards' });
      return { el: el, anim: anim, x: tx, y: ty, sx: sx };
    }
    function land(f, res) {
      if (!f) return;
      var el = f.el, out;
      if (res.ok && res.action === 'block') {
        var dir = f.sx < f.x ? -1 : 1;
        out = el.animate([
          { transform: 'translate(' + f.x + 'px,' + f.y + 'px) scale(.94) rotate(0deg)', opacity: 1 },
          { transform: 'translate(' + (f.x + dir * 30) + 'px,' + (f.y - 26) + 'px) scale(.9) rotate(' + (dir * 8) + 'deg)', opacity: 1, offset: 0.3 },
          { transform: 'translate(' + (f.x + dir * 70) + 'px,' + (f.y + 90) + 'px) scale(.5) rotate(' + (dir * 22) + 'deg)', opacity: 0 }
        ], { duration: 640, easing: 'cubic-bezier(.4, 0, .6, 1)', fill: 'forwards' });
      } else {
        var tr = thread.getBoundingClientRect();
        out = el.animate([
          { transform: 'translate(' + f.x + 'px,' + f.y + 'px) scale(.94)', opacity: 1 },
          { transform: 'translate(' + (tr.left + 14) + 'px,' + (tr.bottom - el.offsetHeight - 10) + 'px) scale(.92)', opacity: 0 }
        ], { duration: 420, easing: 'cubic-bezier(.2, .7, .2, 1)', fill: 'forwards' });
      }
      out.onfinish = function () { if (el.parentNode) el.parentNode.removeChild(el); };
    }
    function send(text, fromEl, good) {
      text = (text || '').trim();
      if (!text || busy) return;
      busy = true;
      form.classList.add('is-busy');
      setShield('is-checking', 'Checking…');
      // (asked at once; the page settles while the answer comes back)
      var asked = FAM.post ? FAM.post('/api/family/safechat-demo', { text: text })
        : Promise.resolve({ ok: false, error: 'Try again in a moment.' });
      frame().then(function () {
        var f = fly(fromEl, text, good);
        var flown = new Promise(function (resolve) {
          if (!f) { resolve(); return; }
          f.anim.onfinish = function () { resolve(); };
          later(resolve, 900);
        });
        return Promise.all([asked, flown]).then(function (all) {
          var res = all[0] || { ok: false };
          land(f, res);
          later(function () {
            deliver(text, res);
            busy = false;
            form.classList.remove('is-busy');
          }, f ? (res.ok && res.action === 'block' ? 120 : 220) : 0);
        });
      }).catch(function () {
        busy = false;
        form.classList.remove('is-busy');
        setShield(null);
      });
    }
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var text = input.value;
      // (on a touch screen the keyboard goes away, so the answer can be seen)
      if (coarse.matches && text.trim()) input.blur();
      send(text, input, false);
      input.value = '';
    });
    if (chips) chips.addEventListener('click', function (e) {
      var chip = e.target.closest('[data-try]');
      if (!chip || busy) return;
      chip.classList.add('is-sent');
      send(chip.getAttribute('data-try'), chip, chip.classList.contains('is-good'));
    });
  });

  /* ==================================================== the dashboard
     One tab per child, the way a family's dashboard has one page each. */
  run('dashboard', function () {
    var demo = $('#demo');
    if (!demo) return;
    var KIDS = [
      { name: 'Mia', color: '#2b67f6', live: true, status: 'Playing Sky Sprint', played: 42, limit: 60, bars: [46, 72, 38, 64, 58, 92, 70], feed: [
        { ask: true, icon: 'user-plus', title: 'Leo wants to be friends', sub: 'Waiting for your OK' },
        { kind: 'shield', icon: 'shield-check', title: 'Safe Chat blocked a phone number', sub: 'In a message to Mia · she never saw it' },
        { kind: 'night', icon: 'moon', title: 'Quiet hours 8:00 pm – 7:00 am', sub: 'Games rest overnight' }] },
      { name: 'Leo', color: '#c4281c', live: true, status: 'In Rail Rivals with 2 friends', played: 65, limit: 90, bars: [60, 48, 82, 55, 74, 96, 72], feed: [
        { kind: 'good', icon: 'user-check', title: 'You approved Sam', sub: 'Leo’s new friend · yesterday' },
        { kind: 'shield', icon: 'shield-check', title: 'Safe Chat stopped an invite to another app', sub: 'Sent to Leo · he never saw it' },
        { kind: 'night', icon: 'clock', title: 'School days 90 min · weekends 2 hr', sub: 'A five-minute heads-up before time’s up' }] },
      { name: 'Ava', color: '#3f9d47', live: false, status: 'Offline · last played Prop Panic', played: 20, limit: 45, bars: [30, 44, 26, 40, 36, 62, 44], feed: [
        { kind: 'good', icon: 'trophy', title: 'Earned a badge in Prop Panic', sub: 'Hide and seek · this afternoon' },
        { kind: 'night', icon: 'sliders', title: 'Intense worlds are switched off', sub: 'Gentler worlds for under-10s' },
        { kind: 'night', icon: 'moon', title: 'Quiet hours 7:30 pm – 7:00 am', sub: 'Games rest overnight' }] }
    ];
    var tabs = $$('.ml-kid[data-kid]', demo);
    var pill = demo.querySelector('.ml-kids-pill');
    var body = demo.querySelector('.ml-db-body');
    var face = demo.querySelector('[data-demo="face"]');
    var nameEl = demo.querySelector('[data-demo="name"]');
    var statusEl = demo.querySelector('[data-demo="status"]');
    var limitEl = demo.querySelector('[data-demo="limit"]');
    var leftEl = demo.querySelector('[data-demo="left"]');
    var countEl = demo.querySelector('[data-demo-count]');
    var feedEl = demo.querySelector('[data-demo="feed"]');
    var pauseBtn = demo.querySelector('[data-demo="pause"]');
    var ring = demo.querySelector('.ml-ring');
    var bars = $$('.ml-bars i', demo);
    var timers = [], shown = 0, visible = false, handsOn = false, paused = false, rotation = 0;

    function placePill(k) {
      var t = tabs[k];
      if (!pill || !t) return;
      pill.style.width = t.offsetWidth + 'px';
      pill.style.transform = 'translateX(' + t.offsetLeft + 'px)';
    }
    function statusHTML(kid, isPaused) {
      if (isPaused === undefined ? paused : isPaused) return '<i class="ml-dot"></i>Paused · signed out everywhere';
      return '<i class="ml-dot"></i>' + esc(kid.status);
    }
    function feedHTML(kid) {
      return kid.feed.map(function (f) {
        var cls = f.ask ? ' is-ask' : (f.kind ? ' is-' + f.kind : '');
        return '<div class="ml-feed-item' + cls + '"><span class="ml-feed-ic" aria-hidden="true">' + icon(f.icon, 'sm') + '</span>' +
          '<span class="ml-feed-t"><b>' + esc(f.title) + '</b><small>' + esc(f.sub) + '</small></span>' +
          (f.ask ? '<span class="ml-feed-act"><button type="button" class="ml-mini is-yes">Approve</button><button type="button" class="ml-mini is-no">Decline</button>' +
            '<span class="ml-feed-done is-yes" tabindex="-1">' + icon('check', 'sm') + 'Approved</span><span class="ml-feed-done is-no" tabindex="-1">Declined</span></span>' : '') + '</div>';
      }).join('');
    }
    /* Every child's page is as tall as the tallest: where the feed wraps
       (phones), a different child must not move the call to action under it,
       nor the page below.  Measured on a hidden copy, so the live panel is
       never touched. */
    var lockedAt = 0;
    function lockHeight() {
      if (!body || !body.parentNode) return;
      var w = body.offsetWidth;
      if (!w) return;
      lockedAt = w;
      var probe = body.cloneNode(true);
      probe.removeAttribute('id');
      probe.removeAttribute('role');
      probe.classList.remove('swap');
      probe.setAttribute('aria-hidden', 'true');
      probe.style.cssText = 'position:absolute;left:0;top:0;width:' + w + 'px;min-height:0;visibility:hidden;pointer-events:none;animation:none';
      body.parentNode.appendChild(probe);
      var st = probe.querySelector('[data-demo="status"]');
      var fd = probe.querySelector('[data-demo="feed"]');
      var max = 0;
      KIDS.forEach(function (kid) {
        if (fd) fd.innerHTML = feedHTML(kid);
        [false, true].forEach(function (p) {
          if (st) st.innerHTML = statusHTML(kid, p);
          max = Math.max(max, probe.offsetHeight);
        });
      });
      probe.parentNode.removeChild(probe);
      body.style.minHeight = max ? Math.ceil(max) + 'px' : '';
    }
    // a friend request, answered: its line says so
    function decided(item, yes) {
      var sub = item.querySelector('.ml-feed-t small');
      if (sub) sub.textContent = yes ? 'You said yes · just now' : 'You said no · they won’t be added';
    }
    /* while it is watched and nobody has picked a child, it shows each in turn:
       the next one a while after this one arrived (never the moment the panel
       comes into view) */
    function queueNext() {
      clearTimeout(rotation);
      if (reduce || handsOn || !visible) return;
      rotation = later(function () {
        if (visible && !handsOn && !doc.hidden) render((shown + 1) % KIDS.length, true);
        else queueNext();
      }, 7800);
    }
    function paintStatus(kid) {
      statusEl.className = paused ? 'is-paused' : (kid.live ? 'is-live' : '');
      statusEl.innerHTML = statusHTML(kid);
      if (pauseBtn) {
        pauseBtn.setAttribute('aria-pressed', paused ? 'true' : 'false');
        var label = pauseBtn.querySelector('span');
        if (label) label.textContent = paused ? 'Resume' : 'Pause';
        pauseBtn.setAttribute('aria-label', (paused ? 'Resume ' : 'Pause ') + kid.name + ' (example)');
      }
    }
    function replay() {
      // the ring and the bars grow again from nothing
      demo.classList.add('no-tr');
      demo.classList.remove('play');
      void demo.offsetWidth;
      demo.classList.remove('no-tr');
      void demo.offsetWidth;
      demo.classList.add('play');
    }
    function render(k, animate) {
      var kid = KIDS[k];
      shown = k;
      paused = false;
      timers.forEach(clearTimeout);
      timers = [];
      tabs.forEach(function (t, i) {
        var on = i === k;
        t.classList.toggle('is-on', on);
        t.setAttribute('aria-selected', on ? 'true' : 'false');
        t.tabIndex = on ? 0 : -1;
      });
      if (body) body.setAttribute('aria-labelledby', tabs[k] ? tabs[k].id : '');
      placePill(k);
      nameEl.textContent = kid.name;
      if (face) face.style.setProperty('--c', kid.color);
      paintStatus(kid);
      limitEl.textContent = String(kid.limit);
      if (leftEl) leftEl.textContent = (kid.limit - kid.played) + ' min left';
      var v = kid.played / kid.limit;
      if (ring) ring.style.setProperty('--v', v.toFixed(3));
      demo.classList.toggle('is-near', v >= 0.8);
      bars.forEach(function (bar, i) { bar.style.setProperty('--h', (kid.bars[i] / 100).toFixed(2)); });
      feedEl.innerHTML = feedHTML(kid);
      if (animate && !reduce && body) restartClass(body, 'swap');
      replay();
      if (win.BHUI && win.BHUI.count) win.BHUI.count(countEl, kid.played, { from: 0, duration: 1300 });
      else if (FAM.countUp) FAM.countUp(countEl, kid.played, 1300);
      else countEl.textContent = String(kid.played);
      var ask = feedEl.querySelector('.ml-feed-item.is-ask');
      if (ask && !reduce) {
        var yes = ask.querySelector('.is-yes');
        timers.push(later(function () { if (yes) yes.classList.add('press'); }, 2400));
        timers.push(later(function () {
          if (yes) yes.classList.remove('press');
          // (unless the reader is on one of its buttons: then it waits for them)
          if (ask.contains(doc.activeElement)) return;
          ask.classList.add('is-approved');
          decided(ask, true);
        }, 2800));
      }
      queueNext();
    }
    tabs.forEach(function (t, i) {
      t.addEventListener('click', function () { handsOn = true; render(i, true); });
      t.addEventListener('keydown', function (e) {
        var to = e.key === 'ArrowRight' ? i + 1 : (e.key === 'ArrowLeft' ? i - 1 : (e.key === 'Home' ? 0 : (e.key === 'End' ? tabs.length - 1 : -1)));
        if (to < 0 || to >= tabs.length) return;
        e.preventDefault();
        handsOn = true;
        tabs[to].focus();
        render(to, true);
      });
    });
    if (pauseBtn) pauseBtn.addEventListener('click', function () {
      handsOn = true;
      clearTimeout(rotation);
      paused = !paused;
      paintStatus(KIDS[shown]);
    });
    feedEl.addEventListener('click', function (e) {
      var btn = e.target.closest('.ml-mini');
      if (!btn) return;
      var item = btn.closest('.ml-feed-item');
      if (!item) return;
      handsOn = true;
      clearTimeout(rotation);
      timers.forEach(clearTimeout);
      var no = btn.classList.contains('is-no');
      item.classList.add(no ? 'is-declined' : 'is-approved');
      decided(item, !no);
      // (the button pressed is gone: its outcome takes the focus)
      var done = item.querySelector('.ml-feed-done.' + (no ? 'is-no' : 'is-yes'));
      if (done) done.focus({ preventScroll: true });
    });
    var seen = false;
    watch(demo, function (v) {
      visible = v;
      if (v && !seen) { seen = true; render(0, false); lockHeight(); }
      else if (v) queueNext();
      else clearTimeout(rotation);
    }, { threshold: 0.3 });
    if (!hasIO) { render(0, false); lockHeight(); }
    win.addEventListener('resize', function () {
      placePill(shown);
      if (seen && body && body.offsetWidth !== lockedAt) lockHeight();
    });
    if (doc.fonts && doc.fonts.ready) doc.fonts.ready.then(function () { if (seen) lockHeight(); });
    // it leans toward the pointer, a little
    if (!reduce && fine) {
      demo.addEventListener('pointermove', function (e) {
        var r = demo.getBoundingClientRect();
        demo.style.setProperty('--ry', (((e.clientX - r.left) / r.width - 0.5) * 6).toFixed(2) + 'deg');
        demo.style.setProperty('--rx', ((0.5 - (e.clientY - r.top) / r.height) * 4).toFixed(2) + 'deg');
      });
      demo.addEventListener('pointerleave', function () {
        demo.style.setProperty('--ry', '0deg');
        demo.style.setProperty('--rx', '0deg');
      });
    }
  });

  /* ================================================ the live character */
  run('character', function () {
    var stage = $('#lp-stage');
    var gl = $('#ml-stage-gl');
    var caption = $('#lp-look');
    if (!stage || !gl) return;
    function webglOK() {
      // (the islands' engine already holds a context: no need to open another)
      if (win.Renderer && $('.haven-live')) return true;
      try {
        var c = doc.createElement('canvas');
        var gl = c.getContext('webgl') || c.getContext('experimental-webgl');
        if (!gl) return false;
        // a probe only: hand its context straight back (a phone has few)
        var lose = gl.getExtension('WEBGL_lose_context');
        if (lose) lose.loseContext();
        return true;
      } catch (e) { return false; }
    }
    function loadScripts(list) {
      // the page already carries the engine for the islands; this is for when it doesn't
      if (win.Renderer && win.Thumbs && win.Avatar) return Promise.resolve();
      return list.reduce(function (chain, src) {
        return chain.then(function () {
          return new Promise(function (resolve, reject) {
            var s = doc.createElement('script');
            s.src = src;
            s.async = false;
            s.onload = resolve;
            s.onerror = reject;
            doc.body.appendChild(s);
          });
        });
      }, Promise.resolve());
    }
    function describe(look) {
      if (!caption || !look) return;
      var names = (look.chips || []).slice(0, 3).map(function (c) { return c.name; });
      if (look.unusual && look.unusualName) names.push(look.unusualName + ' effect');
      caption.textContent = names.length
        ? 'Today’s look: ' + names.join(' · ') + '. Every piece comes from the real catalogue.'
        : 'Hats, faces, outfits and pets to mix and match.';
    }
    function mount() {
      var Thumbs = win.Thumbs;
      if (!Thumbs || !Thumbs.LivePreview || typeof win.Renderer === 'undefined') return;
      // the brand's character only: yellow skin, a blue body
      var BRAND = { brand: true };
      // (standing still, an Unusual effect would be a frozen scribble over the
      // hat: with reduced motion the look never wears one -- unusualChance -1
      // is "never", where 0 would mean the default)
      if (reduce) BRAND = { brand: true, forceUnusual: false, unusualChance: -1 };
      var look = Thumbs.randomLook(BRAND);
      var preview = new Thumbs.LivePreview(gl, look.descriptor);
      if (preview.failed) return;
      preview.skyMode = 'stage';
      preview.applyTheme();
      // the night of this page rather than the stage's own blue
      try {
        preview.renderer.setSky({ top: '#0f1531', horizon: '#1a2252', sun: [0.35, 0.85, 0.4], clouds: 0.0, tint: '#8b7cff' });
        preview.renderer.setAmbient('#6b7cb8');
      } catch (e) { /* the stage's own sky, then */ }
      preview.setPose(look.pose);
      preview.margin = 0.08;
      if (reduce) preview.spin = false;
      preview.markHome();
      gl.__preview = preview;
      gl.__look = look;
      stage.classList.add('live');
      gl.addEventListener('look', function (e) { describe(e.detail); });
      if (Thumbs.loadCatalog) Thumbs.loadCatalog().then(function () { if (Thumbs.dressHero) Thumbs.dressHero(gl, BRAND); });
      var inView = true, held = false;
      // off screen it rests (its loop skips a hidden stage)
      watch(stage, function (v) { inView = v; gl.style.display = v ? '' : 'none'; }, { rootMargin: '200px 0px' });
      gl.addEventListener('pointerdown', function () { held = true; });
      win.addEventListener('pointerup', function () { later(function () { held = false; }, 1500); });
      if (!reduce) setInterval(function () {
        if (inView && !held && !doc.hidden && Thumbs.dressHero) Thumbs.dressHero(gl, BRAND);
      }, 5600);
    }
    if (!webglOK()) return;
    var list = [];
    try { list = JSON.parse(stage.getAttribute('data-engine') || '[]'); } catch (e) { list = []; }
    near(stage, function () { loadScripts(list).then(mount).catch(function () {}); }, '600px 0px');
  });

  /* ======================================= the road through the three steps */
  run('steps', function () {
    var steps = $('[data-steps]');
    if (!steps) return;
    var items = $$('.ml-step', steps);
    var phone = media('(max-width: 600px)');
    if (reduce || automated) { items.forEach(function (el) { el.classList.add('is-done'); }); return; }
    steps.style.setProperty('--road', '0');
    var top = 0, h = 1, tops = [], last = -1;
    S.measures.push(function () {
      top = topOf(steps); h = Math.max(1, steps.offsetHeight);
      tops = items.map(function (el) { return topOf(el); });
    });
    S.tasks.push(function () {
      var rel = top - S.y;
      if (rel > S.vh || rel + h < 0) return;
      var road;
      if (phone.matches) road = clamp((S.vh * 0.78 - rel) / Math.max(1, h - 60), 0, 1);
      else road = clamp((S.vh * 0.84 - rel) / (S.vh * 0.44), 0, 1);
      if (Math.abs(road - last) < 0.003) return;
      last = road;
      steps.style.setProperty('--road', road.toFixed(3));
      items.forEach(function (el, k) {
        var done = phone.matches ? tops[k] - S.y < S.vh * 0.74 : road >= k / (items.length - 1) - 0.02;
        if (done && !el.classList.contains('is-done')) el.classList.add('is-done');
      });
    });
  });

  /* ========================================================= the way in
     The last island wakes at dusk with lanterns, and a real email address
     gets fireworks. */
  run('final', function () {
    var host = $('#ml-final-host');
    var lanterns = false;
    wake(host, function (w) {
      watch(host, function (v) {
        if (!v || lanterns || reduce) return;
        lanterns = true;
        w.event('lanterns');
      }, { threshold: 0.35 });
    });
    var form = $('[data-cta-form]');
    if (!form) return;
    var email = form.querySelector('input[type="email"]');
    var hint = $('#final-hint');
    var lastFire = 0;
    var EMAIL = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;
    function cheer() {
      var w = world(host);
      if (!w || reduce || Date.now() - lastFire < 5000) return;
      lastFire = Date.now();
      w.event('fireworks');
      var k = someKid(w);
      if (k) { k.vy = 16; k.happy = 2; if (w.say) w.say(k, pick(['yay!', 'see you soon!', 'woo!'])); if (w.heart) w.heart(k); }
    }
    if (email) {
      email.addEventListener('input', function () {
        var ok = EMAIL.test(email.value.trim());
        var was = form.classList.contains('is-valid');
        form.classList.toggle('is-valid', ok);
        if (form.classList.contains('is-bad') && (ok || !email.value.trim())) {
          form.classList.remove('is-bad');
          if (hint) hint.textContent = '';
          email.removeAttribute('aria-invalid');
        }
        if (ok && !was) cheer();
      });
      email.addEventListener('blur', function () {
        var v = email.value.trim();
        if (v && !EMAIL.test(v)) {
          form.classList.add('is-bad');
          email.setAttribute('aria-invalid', 'true');
          if (hint) hint.textContent = 'That doesn’t look like an email address yet.';
        }
      });
    }
    form.addEventListener('submit', function () { track('final_email'); });
  });

  /* while a field has the keyboard, the dock keeps out of its way */
  doc.addEventListener('focusin', function (e) {
    if (e.target && /^(INPUT|TEXTAREA)$/.test(e.target.tagName)) root.classList.add('ml-typing');
  });
  doc.addEventListener('focusout', function () { root.classList.remove('ml-typing'); });

  /* =============================================================== go */
  measure();
  tick();
  win.addEventListener('scroll', schedule, { passive: true });
  win.addEventListener('resize', function () { measure(); schedule(); });
  win.addEventListener('load', function () { measure(); schedule(); });
  if ('ResizeObserver' in win) {
    var lastH = 0;
    new win.ResizeObserver(function () {
      var h = doc.body.offsetHeight;
      if (Math.abs(h - lastH) > 2) { lastH = h; remeasure(); }
    }).observe(doc.body);
  }
  if (doc.fonts && doc.fonts.ready) doc.fonts.ready.then(function () { measure(); schedule(); });
})();
