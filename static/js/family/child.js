/* /parent_<name>/child/<kid> -- the child dashboard's live parts. */
(function () {
  'use strict';
  var FAM = window.FAM;
  var boot = FAM.boot || {};
  var $ = FAM.$;
  var $$ = FAM.$$;
  var child = boot.child || {};
  var report = boot.report || {};
  var api = '/api/family/child/' + child.id;
  var name = child.first_name || 'your child';
  /* the modern look ("M", static/js/ui/modern.js): what only it does here is
     gated on this, so the classic dashboard behaves as it always has */
  function modern() { return !!(window.BHUI && window.BHUI.get() === 'modern'); }

  /* ------------------------------------------------------------ charts */
  if (window.FamCharts) {
    FamCharts.days($('[data-chart="days"]'), (report.play || {}).chart);
    FamCharts.messages($('[data-chart="messages"]'), (report.messages || {}).daily);
    FamCharts.heat($('[data-chart="heat"]'), (report.play || {}).heat, (report.play || {}).heat_max);
  }

  /* -------------------------------------------------------------- tabs */
  var tabs = $$('#kid-tabs a');
  var sections = tabs.map(function (a) { return document.querySelector(a.getAttribute('href')); }).filter(Boolean);
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        var id = '#' + entry.target.id;
        tabs.forEach(function (a) {
          var on = a.getAttribute('href') === id;
          a.classList.toggle('on', on);
          // (for screen readers: which section is being read)
          if (on) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current');
          if (on && a.scrollIntoView) a.parentNode.scrollTo({ left: a.offsetLeft - 40, behavior: 'smooth' });
        });
      });
    }, { rootMargin: '-130px 0px -60% 0px' });
    sections.forEach(function (s) { io.observe(s); });
  }

  /* ------------------------------------------------------ the modern look
     A pill slides along the section tabs to the one being read (the
     scroll-spy above moves .on; this only follows it).  Modern only: it is
     made when the page is (or turns) modern and taken away on the way back
     to classic. */
  (function () {
    var row = $('#kid-tabs .kid-tabs-in');
    if (!row || !window.BHUI) return;
    var ind = null;
    function place(instant) {
      if (!ind) return;
      var on = row.querySelector('a.on');
      if (!on) { ind.style.opacity = '0'; return; }
      if (instant) ind.style.transition = 'none';
      ind.style.opacity = '';
      ind.style.width = on.offsetWidth + 'px';
      ind.style.transform = 'translateX(' + on.offsetLeft + 'px)';
      if (instant) { void ind.offsetWidth; ind.style.transition = ''; }
    }
    function start() {
      if (ind || BHUI.get() !== 'modern') return;
      ind = document.createElement('span');
      ind.className = 'kid-tabs-ind';
      ind.setAttribute('aria-hidden', 'true');
      row.insertBefore(ind, row.firstChild);
      row.classList.add('fm-ind');
      place(true);
    }
    function stop() {
      if (!ind) return;
      if (ind.parentNode) ind.parentNode.removeChild(ind);
      ind = null;
      row.classList.remove('fm-ind');
    }
    if ('MutationObserver' in window) {
      var mo = new MutationObserver(function () { place(false); });
      tabs.forEach(function (a) { mo.observe(a, { attributes: true, attributeFilter: ['class'] }); });
    }
    window.addEventListener('resize', function () { place(true); }, { passive: true });
    document.addEventListener('bh:uichange', function (e) {
      if (e.detail && e.detail.ui === 'modern') start(); else stop();
    });
    start();
    // the tabs' text settles once the page's fonts are in
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(function () { place(true); });
  })();

  /* The modern look, two more things.  The game sessions show the latest six
     and a "Show all" (the list no longer scrolls inside the page, a trap on
     a phone).  And the section tabs, once stuck under the bar, say so
     (.is-stuck): modern/family.css closes the gap above them, so nothing
     scrolls by in it. */
  (function () {
    var list = $('#sessions');
    var more = null;
    var SHOWN = 6;
    function fold() {
      if (!list) return;
      var items = Array.prototype.slice.call(list.children);
      if (modern() && items.length > SHOWN && !more) {
        items.forEach(function (li, i) { li.classList.toggle('fm-more', i >= SHOWN); });
        more = document.createElement('button');
        more.type = 'button';
        more.className = 'f-btn f-btn-sm f-btn-soft fm-show-all';
        more.setAttribute('aria-expanded', 'false');
        more.setAttribute('aria-controls', 'sessions');
        more.textContent = 'Show all ' + items.length + ' sessions';
        more.addEventListener('click', function () {
          var open = more.getAttribute('aria-expanded') !== 'true';
          list.classList.toggle('fm-open', open);
          more.setAttribute('aria-expanded', open ? 'true' : 'false');
          more.textContent = open ? 'Show the latest ' + SHOWN : 'Show all ' + items.length + ' sessions';
        });
        list.parentNode.insertBefore(more, list.nextSibling);
      } else if (!modern() && more) {
        more.remove();
        more = null;
        list.classList.remove('fm-open');
        items.forEach(function (li) { li.classList.remove('fm-more'); });
      }
    }
    fold();
    document.addEventListener('bh:uichange', fold);

    var bar = $('#kid-tabs');
    if (!bar) return;
    var ticking = false;
    function stuck() {
      ticking = false;
      if (!modern()) { bar.classList.remove('is-stuck'); return; }
      var top = parseFloat(getComputedStyle(bar).top) || 0;
      bar.classList.toggle('is-stuck', bar.getBoundingClientRect().top <= top + 1);
    }
    window.addEventListener('scroll', function () {
      if (!ticking) { ticking = true; requestAnimationFrame(stuck); }
    }, { passive: true });
    document.addEventListener('bh:uichange', stuck);
    stuck();
  })();

  /* The modern look in Daylight: their character stands on a light stage that
     belongs to the page, not in a block of night sky (the 3D preview paints
     its own sky: static/js/ui/thumbs.js).  Midnight and classic keep the
     preview's own night. */
  (function () {
    var stage = $('.kid-ava');
    if (!stage) return;
    var DAY = { top: '#c9d7f7', horizon: '#eef2fc', sun: [0.4, 0.8, 0.35], clouds: 0.0, tint: '#aebfe6' };
    var wrapped = false;
    function light() { return modern() && document.documentElement.getAttribute('data-theme') === 'light'; }
    function hook() {
      var p = stage.__preview;
      if (!p || !p.renderer || wrapped) return !!wrapped;
      var own = p.applyTheme.bind(p);
      p.applyTheme = function () {
        own();
        if (light()) { p.renderer.setSky(DAY); p.renderer.setAmbient('#9fb0d6'); }
      };
      wrapped = true;
      p.applyTheme();
      return true;
    }
    function again() { if (hook() && stage.__preview) stage.__preview.applyTheme(); }
    // the preview is made once the engine has loaded; wait for it a little
    var tries = 0;
    (function wait() { if (!hook() && ++tries < 40) setTimeout(wait, 150); })();
    if ('MutationObserver' in window) {
      new MutationObserver(again).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme', 'data-ui'] });
    }
  })();

  /* (the modern look) today's figure in the one way of writing a duration
     ("59m", "1h 04m"); the server's words are kept for the classic look */
  function paintDuration() {
    var el = $('.kid-today [data-live="used"]');
    if (!el) return;
    if (!el.hasAttribute('data-words')) el.setAttribute('data-words', el.textContent);
    var words = el.getAttribute('data-words');
    el.textContent = modern() ? FAM.shortDur(words) : words;
  }
  paintDuration();
  document.addEventListener('bh:uichange', paintDuration);

  /* --------------------------------------------------------- live state */
  var statusEl = $('#kid-status');
  function paintLive(st) {
    if (!st) return;
    if (statusEl) {
      statusEl.className = 'db-status big ' + st.state + (st.paused ? ' paused' : '');
      var dot = statusEl.querySelector('.f-dot');
      if (dot) dot.className = 'f-dot ' + (st.state === 'playing' ? 'live' : (st.state === 'online' ? 'on' : ''));
      var label = statusEl.querySelector('[data-live="label"]');
      if (label) label.textContent = st.paused ? 'Paused' : st.label;
      var since = statusEl.querySelector('[data-live="since"]');
      if (since) since.textContent = st.since ? '· ' + st.since : '';
    }
    var t = st.today || {};
    var used = $('.kid-today [data-live="used"]');
    if (used) {
      used.setAttribute('data-words', t.used_label);
      used.textContent = modern() ? FAM.shortDur(t.used_label) : t.used_label;
    }
    var meter = $('.kid-today [data-live="meter"]');
    if (meter && t.pct !== null && t.pct !== undefined) {
      meter.style.width = t.pct + '%';
      meter.parentNode.classList.toggle('low', t.pct >= 85);
    }
    /* the modern look's ring (child.html, .kid-ring: hidden in the classic
       look, kept in step all the same so a switch at any time is right) */
    var ring = $('.kid-today .kid-ring:not(.is-open)');
    if (ring && t.pct !== null && t.pct !== undefined) {
      ring.style.setProperty('--fm-pct', t.pct);
      ring.classList.toggle('low', t.pct >= 85);
      var pct = ring.querySelector('[data-live="pct"]');
      if (pct) pct.textContent = t.pct + '%';
    }
    var note = $('.kid-today [data-live="note"]');
    if (note) note.textContent = t.quiet_now ? 'Quiet hours until ' + t.quiet_end
      : (t.limit !== null && t.limit !== undefined ? t.left_label + ' left of ' + t.limit_label
         : 'No daily limit ' + (t.weekend ? 'on weekends' : 'on school days'));
    var badge = $('#tab-alerts');
    if (badge) {
      badge.textContent = st.alerts;
      badge.style.display = st.alerts ? '' : 'none';
    }
    sayAlerts(st.alerts);
    paintAlertsChip(st.alerts);
  }
  /* the Safety tab's name for a screen reader says what its badge counts
     ("Safety, 2 unreviewed alerts"), and drops it with the badge */
  function sayAlerts(n) {
    var badge = $('#tab-alerts');
    var tab = badge && badge.closest('a');
    if (!tab) return;
    n = Number(n) || 0;
    if (n) tab.setAttribute('aria-label', 'Safety, ' + n + ' unreviewed alert' + (n === 1 ? '' : 's'));
    else tab.removeAttribute('aria-label');
  }
  /* the modern look's "2 alerts to review" in the header (child.html) */
  function paintAlertsChip(n) {
    var chipEl = $('#kid-alerts-chip');
    if (!chipEl) return;
    n = Number(n) || 0;
    chipEl.hidden = !n;
    var label = chipEl.querySelector('[data-live="alerts"]');
    if (label) label.textContent = n + ' alert' + (n === 1 ? '' : 's') + ' to review';
  }
  setInterval(function () {
    if (document.hidden) return;
    FAM.get(api + '/live').then(function (res) { if (res.ok) paintLive(res.status); });
  }, 10000);

  /* ------------------------------------------------------ pause/resume */
  var pauseBtn = $('#kid-pause');
  if (pauseBtn) pauseBtn.addEventListener('click', function () {
    var paused = pauseBtn.getAttribute('data-paused') === '1';
    var go = paused ? Promise.resolve(true) : FAM.confirm({
      title: 'Pause ' + name + '’s account?',
      body: name + ' will be signed out everywhere — including from any game they’re in — and can’t sign in until you resume it.',
      confirm: 'Pause account', cancel: 'Not now'
    });
    go.then(function (yes) {
      if (!yes) return;
      pauseBtn.classList.add('is-busy');
      FAM.post(api + '/pause', { paused: !paused }).then(function (res) {
        pauseBtn.classList.remove('is-busy');
        if (!res.ok) { FAM.toast(res.error, 'bad'); return; }
        var now = !!res.paused;
        pauseBtn.setAttribute('data-paused', now ? '1' : '0');
        pauseBtn.className = 'f-btn f-btn-sm' + (now ? ' f-btn-good' : '');
        pauseBtn.innerHTML = '<svg class="f-ic sm"><use href="#i-' + (now ? 'play' : 'pause') + '"/></svg> <span>' +
          (now ? 'Resume account' : 'Pause account') + '</span>';
        if (statusEl) {
          statusEl.classList.toggle('paused', now);
          var label = statusEl.querySelector('[data-live="label"]');
          if (label) label.textContent = now ? 'Paused' : 'Offline';
        }
        FAM.toast(now ? name + '’s account is paused.' : name + '’s account is active again.', 'good');
      });
    });
  });

  var signoutBtn = $('#kid-signout');
  if (signoutBtn) signoutBtn.addEventListener('click', function () {
    FAM.confirm({ title: 'Sign ' + name + ' out everywhere?', body: 'They’ll be signed out of the site and any game, on every device. They can sign straight back in.', confirm: 'Sign out everywhere' })
      .then(function (yes) {
        if (!yes) return;
        FAM.post(api + '/signout', {}).then(function (res) {
          FAM.toast(res.ok ? 'Signed out everywhere.' : res.error, res.ok ? 'good' : 'bad');
        });
      });
  });

  /* --------------------------------------------------------- approvals */
  document.addEventListener('click', function (e) {
    var btn = e.target.closest('[data-decide]');
    if (!btn) return;
    var row = btn.closest('[data-approval]');
    if (!row || row.classList.contains('done')) return;
    var decision = btn.getAttribute('data-decide');
    btn.classList.add('is-busy');
    FAM.post(api + '/approval', { id: Number(row.getAttribute('data-approval')), decision: decision }).then(function (res) {
      btn.classList.remove('is-busy');
      if (!res.ok) { FAM.toast(res.error, 'bad'); return; }
      row.classList.add('done');
      $$('button', row).forEach(function (b) { b.disabled = true; });
      var who = (row.querySelector('b') || {}).textContent || 'them';
      FAM.toast(decision === 'approve'
        ? (res.state === 'friends' ? name + ' and ' + who + ' are friends now.' : 'Approved — the request is on its way to ' + who + '.')
        : 'Declined. ' + who + ' won’t be told why.', 'good');
    });
  });

  /* ---------------------------------------------------------- unfriend */
  document.addEventListener('click', function (e) {
    var btn = e.target.closest('[data-unfriend]');
    if (!btn) return;
    var who = btn.getAttribute('data-unfriend');
    FAM.confirm({ title: 'Remove ' + who + '?', body: who + ' will be removed from ' + name + '’s friends. They won’t be able to send private messages any more.', confirm: 'Remove friend', danger: true })
      .then(function (yes) {
        if (!yes) return;
        FAM.post(api + '/unfriend', { username: who }).then(function (res) {
          if (!res.ok) { FAM.toast(res.error, 'bad'); return; }
          var li = btn.closest('li');
          if (li) li.remove();
          FAM.toast(who + ' was removed.', 'good');
        });
      });
  });

  /* ----------------------------------------------------- conversations */
  var drawer = $('#convo-drawer');
  var drawerBody = $('#convo-body');
  /* The modern look gives the drawer a dialog's manners: the keyboard moves
     into it (its close button), Tab stays inside it (the close button and
     the transcript, which scrolls with the arrow keys), and closing it puts
     the keyboard back on the conversation it was opened from. */
  var drawerFrom = null;
  function closeDrawer() {
    if (drawer) drawer.hidden = true;
    document.body.style.overflow = '';
    if (drawerFrom && modern()) { var from = drawerFrom; setTimeout(function () { from.focus(); }, 0); }
    drawerFrom = null;
  }
  if (drawer) drawer.addEventListener('click', function (e) { if (e.target.closest('[data-close]')) closeDrawer(); });
  document.addEventListener('keydown', function (e) {
    if (!drawer || drawer.hidden) return;
    if (e.key === 'Escape') { closeDrawer(); return; }
    if (e.key === 'Tab' && modern()) {
      var panel = drawer.querySelector('.drawer-panel');
      var stops = Array.prototype.filter.call(panel.querySelectorAll('button, [href], [tabindex="0"]'), function (n) { return n.offsetParent !== null; });
      if (!stops.length) return;
      var at = stops.indexOf(document.activeElement);
      if (at < 0 || (e.shiftKey && at === 0) || (!e.shiftKey && at === stops.length - 1)) {
        e.preventDefault();
        stops[e.shiftKey ? stops.length - 1 : 0].focus();
      }
    }
  });
  document.addEventListener('click', function (e) {
    var btn = e.target.closest('[data-convo]');
    if (!btn) return;
    var other = btn.getAttribute('data-convo');
    $('#convo-title').textContent = name + ' & ' + other;
    drawerBody.innerHTML = '<p class="f-muted">Loading…</p>';
    drawer.hidden = false;
    document.body.style.overflow = 'hidden';
    if (modern()) {
      drawerFrom = btn;
      drawerBody.setAttribute('tabindex', '0');
      drawerBody.setAttribute('aria-label', 'Messages between ' + name + ' and ' + other);
      var closer = drawer.querySelector('.drawer-head [data-close]');
      setTimeout(function () { if (closer) closer.focus(); }, 30);
    }
    FAM.get(api + '/transcript?with=' + encodeURIComponent(other)).then(function (res) {
      drawerBody.innerHTML = '';
      if (!res.ok || !res.rows.length) {
        drawerBody.innerHTML = '<p class="f-muted">No messages.</p>';
        return;
      }
      res.rows.forEach(function (m) {
        var div = document.createElement('div');
        div.className = 'msg' + (m.mine ? ' mine' : '');
        if (m.subject) {
          var s = document.createElement('span');
          s.className = 'msg-subject';
          s.textContent = m.subject;
          div.appendChild(s);
        }
        div.appendChild(document.createTextNode(m.body));
        var when = document.createElement('small');
        when.textContent = (m.mine ? name : res.other) + ' · ' + m.when;
        div.appendChild(when);
        drawerBody.appendChild(div);
      });
      drawerBody.scrollTop = drawerBody.scrollHeight;
    });
  });

  /* ------------------------------------------------------------ alerts */
  var seenBtn = $('#alerts-seen');
  if (seenBtn) seenBtn.addEventListener('click', function () {
    FAM.post(api + '/alerts-seen', {}).then(function (res) {
      if (!res.ok) { FAM.toast(res.error, 'bad'); return; }
      $$('.alert.unseen').forEach(function (a) { a.classList.remove('unseen'); });
      var badge = $('#tab-alerts');
      if (badge) badge.style.display = 'none';
      sayAlerts(0);
      paintAlertsChip(0);
      seenBtn.remove();
      FAM.toast('All caught up.', 'good');
    });
  });

  /* ------------------------------------------------------------- rules */
  var editor = $('#rules-editor');
  var saveState = $('#save-state');
  var cv = report.controls || {};
  var values = JSON.parse(JSON.stringify(cv.values || {}));
  var labels = cv.labels || {};
  var help = cv.help || {};
  var saveTimer = 0;
  function setSave(cls, text) {
    if (!saveState) return;
    saveState.className = 'save-state ' + cls;
    saveState.textContent = text;
  }
  /* The modern look says "Saving… / Saved" right where the change was made
     (a chip by the rule's title, or by the world's name): the heading above
     is off the screen for most of the rules.  If the save fails, the rules go
     back to what was last saved -- the switch never shows a value that isn't
     true -- and a toast says so.  (The heading keeps its words too: it is the
     live region a screen reader hears.) */
  var lastSaved = JSON.parse(JSON.stringify(values));
  var waiting = [];
  function statusHost(control) {
    var row = control.closest('.wz-world');
    if (row) return row.querySelector('.wz-world-text b');
    var cardEl = control.closest('.wz-rule');
    return cardEl && cardEl.querySelector('.wz-rule-head h3');
  }
  function markSaving(host, state) {
    if (!host) return;
    var chipEl = host.querySelector('.fm-save');
    if (!chipEl) {
      chipEl = document.createElement('span');
      chipEl.className = 'fm-save';
      chipEl.setAttribute('aria-hidden', 'true');
      host.appendChild(chipEl);
    }
    clearTimeout(chipEl.__t);
    chipEl.className = 'fm-save is-' + state;
    chipEl.textContent = state === 'saving' ? 'Saving…' : 'Saved';
    if (state === 'saved') {
      chipEl.__t = setTimeout(function () {
        chipEl.classList.add('is-out');
        chipEl.__t = setTimeout(function () { chipEl.remove(); }, 400);
      }, 2000);
    }
  }
  function focusPath() {
    var all = editor ? Array.prototype.slice.call(editor.querySelectorAll('button, input, select')) : [];
    return all.indexOf(document.activeElement);
  }
  function refocus(index) {
    if (index < 0 || !editor) return;
    var all = editor.querySelectorAll('button, input, select');
    var el = all[Math.min(index, all.length - 1)];
    if (el) el.focus({ preventScroll: true });
  }
  function save(control) {
    clearTimeout(saveTimer);
    setSave('saving', 'Saving…');
    if (control && modern()) {
      var host = statusHost(control);
      markSaving(host, 'saving');
      if (host && waiting.indexOf(host) < 0) waiting.push(host);
    }
    saveTimer = setTimeout(function () {
      var hosts = waiting;
      waiting = [];
      FAM.post(api + '/controls', { controls: values }).then(function (res) {
        if (!res.ok) {
          setSave('bad', res.error || 'Couldn’t save');
          if (modern()) {
            var at = focusPath();
            values = JSON.parse(JSON.stringify(lastSaved));
            render();
            refocus(at);
            FAM.toast((res.error || 'Couldn’t save that change.') + ' The rules are back as they were.', 'bad', 5200);
          }
          return;
        }
        values = res.controls;
        lastSaved = JSON.parse(JSON.stringify(values));
        setSave('saved', '✓ Saved');
        hosts.forEach(function (h) { if (h.isConnected) markSaving(h, 'saved'); });
        // (the modern look keeps the unreviewed-alerts count as it is: a rule
        // saved is no reason to hide it)
        var alertsNow = modern() ? Number(($('#tab-alerts') || {}).textContent || 0) || 0 : 0;
        if (res.today) paintLive({ state: (statusEl && statusEl.classList.contains('playing')) ? 'playing' : 'offline', label: (statusEl.querySelector('[data-live="label"]') || {}).textContent, today: res.today, alerts: alertsNow, paused: child.paused });
        setTimeout(function () { if (saveState.classList.contains('saved')) saveState.className = 'save-state'; }, 2200);
      });
    }, 350);
  }
  function card(icon, title, sub, extra, span) {
    var d = document.createElement('div');
    d.className = 'wz-rule' + (span ? ' span' : '');
    d.innerHTML = '<div class="wz-rule-head"><span class="ic"><svg class="f-ic"><use href="#i-' + icon + '"/></svg></span><div><h3>' +
      FAM.esc(title) + '</h3>' + (sub ? '<p>' + FAM.esc(sub) + '</p>' : '') + '</div></div>';
    if (extra) d.querySelector('.wz-rule-head').appendChild(extra);
    return d;
  }
  /* The modern look changes the rules in place (the chosen chip lights, its
     neighbours go out, the quiet-hours times come and go): nothing is
     rebuilt, so keyboard focus stays on the control just used.  The classic
     dashboard rebuilds the editor, as it always has. */
  function pickChip(b) {
    Array.prototype.forEach.call(b.parentNode.children, function (c) {
      var on = c === b;
      c.classList.toggle('on', on);
      c.setAttribute('aria-pressed', on ? 'true' : 'false');
    });
  }
  function chip(label, on, act) {
    var b = document.createElement('button');
    b.type = 'button';
    b.className = 'wz-chip' + (on ? ' on' : '');
    b.textContent = label;
    b.setAttribute('aria-pressed', on ? 'true' : 'false');
    b.addEventListener('click', function () {
      act();
      if (modern()) { pickChip(b); save(b); return; }
      render(); save();
    });
    return b;
  }
  function chips(list) {
    var wrap = document.createElement('div');
    wrap.className = 'wz-chips';
    list.forEach(function (c) { wrap.appendChild(c); });
    return wrap;
  }
  function sw(on, act, label, inPlace) {
    var l = document.createElement('label');
    l.className = 'f-switch';
    l.innerHTML = '<input type="checkbox"' + (on ? ' checked' : '') + ' aria-label="' + FAM.esc(label) + '"><i></i>';
    l.querySelector('input').addEventListener('change', function (e) {
      act(e.target.checked);
      if (modern()) { if (inPlace) inPlace(l); save(l); return; }
      render(); save();
    });
    return l;
  }
  /* the quiet-hours times, under the switch while quiet hours are on */
  function quietTimes(cardEl) {
    var t = cardEl.querySelector('.wz-times');
    if (values.quiet && !t) {
      t = document.createElement('div');
      t.className = 'wz-times';
      t.appendChild(document.createTextNode('From '));
      t.appendChild(timeSelect('quiet_start', 17, 23));
      t.appendChild(document.createTextNode(' until '));
      t.appendChild(timeSelect('quiet_end', 5, 10));
      cardEl.appendChild(t);
    } else if (!values.quiet && t) {
      t.remove();
    }
  }
  function minuteChips(key) {
    var list = (cv.minute_choices || [15, 30, 45, 60, 90, 120, 180, 240]).map(function (m) {
      return chip(FAM.minutesLabel(m), values[key] === m, function () { values[key] = m; });
    });
    list.push(chip('No limit', values[key] === null, function () { values[key] = null; }));
    list.push(chip('No games', values[key] === 0, function () { values[key] = 0; }));
    return chips(list);
  }
  function choice(key) {
    return chips(Object.keys(labels[key] || {}).map(function (v) {
      return chip(labels[key][v], values[key] === v, function () { values[key] = v; });
    }));
  }
  function timeSelect(key, from, to) {
    var s = document.createElement('select');
    s.className = 'f-select';
    s.setAttribute('aria-label', key === 'quiet_start' ? 'Quiet hours start' : 'Quiet hours end');
    var found = false;
    for (var h = from; h <= to; h++) {
      [0, 30].forEach(function (m) {
        var v = (h < 10 ? '0' : '') + h + ':' + (m ? '30' : '00');
        var o = document.createElement('option');
        o.value = v;
        o.textContent = FAM.clock(v);
        if (v === values[key]) { o.selected = true; found = true; }
        s.appendChild(o);
      });
    }
    if (!found) {
      var o = document.createElement('option');
      o.value = values[key];
      o.textContent = FAM.clock(values[key]);
      o.selected = true;
      s.insertBefore(o, s.firstChild);
    }
    s.addEventListener('change', function () {
      values[key] = s.value;
      if (modern()) save(s); else save();
    });
    return s;
  }
  function render() {
    if (!editor) return;
    editor.innerHTML = '';
    var a = card('clock', 'Play time on school days', 'Monday to Friday');
    a.appendChild(minuteChips('weekday_minutes'));
    editor.appendChild(a);
    var b = card('sun', 'Play time on weekends', 'Saturday and Sunday');
    b.appendChild(minuteChips('weekend_minutes'));
    editor.appendChild(b);
    var q = card('moon', 'Quiet hours', 'No games at bedtime', sw(values.quiet, function (on) { values.quiet = on; }, 'Quiet hours',
      function (l) { quietTimes(l.closest('.wz-rule')); }));
    quietTimes(q);
    editor.appendChild(q);
    var f = card('user-check', 'New friends', help.friends);
    f.appendChild(choice('friends'));
    editor.appendChild(f);
    var m = card('message', 'Private messages', help.messages);
    m.appendChild(choice('messages'));
    editor.appendChild(m);
    var c = card('chat-shield', 'In-game chat', help.chat);
    c.appendChild(choice('chat'));
    editor.appendChild(c);
    var w = card('message', 'Comments on their profile', help.wall);
    w.appendChild(choice('wall'));
    editor.appendChild(w);
    var p = card('eye', 'Who sees them online', help.presence);
    p.appendChild(choice('presence'));
    editor.appendChild(p);
    var worlds = card('globe', 'Worlds they can play', 'Each comes with a short parent’s guide', null, true);
    (cv.worlds || []).forEach(function (world) {
      var row = document.createElement('div');
      row.className = 'wz-world';
      var allowed = values.worlds_blocked.indexOf(world.id) < 0;
      row.innerHTML = '<span class="wz-world-dot" style="--c:' + FAM.esc(world.color) + '"><b class="m-only" aria-hidden="true">' + FAM.esc(String(world.name || '').charAt(0)) + '</b></span><span class="wz-world-text"><b>' +
        FAM.esc(world.name) + ' <span class="f-chip ' + (world.intensity === 'gentle' ? 'good' : world.intensity === 'intense' ? 'grape' : 'blue') +
        '">' + FAM.esc(world.intensity_label) + '</span></b><small>' + FAM.esc(world.kind) + ' · ' + FAM.esc(world.note) + '</small></span>';
      row.appendChild(sw(allowed, function (on) {
        var i = values.worlds_blocked.indexOf(world.id);
        if (on && i >= 0) values.worlds_blocked.splice(i, 1);
        if (!on && i < 0) values.worlds_blocked.push(world.id);
      }, 'Allow ' + world.name));
      worlds.appendChild(row);
    });
    editor.appendChild(worlds);
    editor.appendChild(card('coin', 'Spend play money', help.spending, sw(values.spending, function (on) { values.spending = on; }, 'Spending')));
    editor.appendChild(card('box', 'Open crates', help.crates, sw(values.crates, function (on) { values.crates = on; }, 'Crates')));
  }
  render();

  /* ----------------------------------------------------------- account */
  var details = $('#kid-details');
  if (details) details.addEventListener('submit', function (e) {
    e.preventDefault();
    FAM.post(api + '/details', { first_name: details.first_name.value, birth_year: details.birth_year.value }).then(function (res) {
      FAM.toast(res.ok ? 'Saved.' : res.error, res.ok ? 'good' : 'bad');
      if (res.ok) setTimeout(function () { location.reload(); }, 700);
    });
  });
  var passForm = $('#kid-pass');
  if (passForm) passForm.addEventListener('submit', function (e) {
    e.preventDefault();
    var pw = passForm.password.value;
    FAM.post(api + '/password', { password: pw }).then(function (res) {
      FAM.toast(res.ok ? 'Password changed. ' + name + ' will use the new one next time.' : res.error, res.ok ? 'good' : 'bad');
      if (res.ok) passForm.password.value = '';
    });
  });
  var hereBtn = $('#kid-signin-here');
  if (hereBtn) hereBtn.addEventListener('click', function () {
    FAM.confirm({ title: 'Sign ' + name + ' in on this computer?', body: 'They’ll be taken to ' + name + '’s account in this browser. You’ll stay signed in to your dashboard too.', confirm: 'Sign them in' })
      .then(function (yes) {
        if (!yes) return;
        FAM.post(api + '/signin-here', {}).then(function (res) {
          if (res.ok) location.href = res.redirect || '/';
          else FAM.toast(res.error, 'bad');
        });
      });
  });
  var delBtn = $('#kid-delete');
  if (delBtn) delBtn.addEventListener('click', function () {
    FAM.confirm({ title: 'Delete ' + name + '’s account?', body: 'This removes @' + child.username + ' for good. Type their username to confirm.',
                  match: child.username, placeholder: child.username, confirm: 'Delete forever', danger: true })
      .then(function (typed) {
        if (!typed) return;
        FAM.post(api + '/delete', { confirm: typed }).then(function (res) {
          if (res.ok) location.href = res.redirect || boot.home;
          else FAM.toast(res.error, 'bad');
        });
      });
  });
})();
