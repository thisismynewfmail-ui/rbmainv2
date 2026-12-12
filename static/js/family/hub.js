/* /parent_<name> -- the family page's live parts. */
(function () {
  'use strict';
  var FAM = window.FAM;
  var boot = FAM.boot || {};
  var $ = FAM.$;
  var $$ = FAM.$$;
  /* the modern look ("M", static/js/ui/modern.js): its extras are gated on
     this, so the classic page behaves as it always has */
  function modern() { return !!(window.BHUI && window.BHUI.get() === 'modern'); }
  /* (the modern look) today's figures in the one way of writing a duration;
     the server's words are kept, to put back for the classic look */
  function paintDurations() {
    $$('.hub-today [data-live="used"]').forEach(function (el) {
      if (!el.hasAttribute('data-words')) el.setAttribute('data-words', el.textContent);
      var words = el.getAttribute('data-words');
      el.textContent = modern() ? FAM.shortDur(words) : words;
    });
  }
  paintDurations();
  document.addEventListener('bh:uichange', paintDurations);

  function totalToday(kids) {
    var s = 0;
    (kids || []).forEach(function (k) { s += ((k.status || k).today || {}).used || 0; });
    return FAM.duration(s);
  }
  var todayEl = $('[data-hub="today"]');
  if (todayEl) todayEl.textContent = totalToday(boot.kids);

  function paint(kid) {
    var card = document.querySelector('[data-kid="' + kid.id + '"]');
    if (!card) return;
    var t = kid.today || {};
    var status = card.querySelector('[data-live="status"]');
    /* the modern look: a card whose child has just come online (or gone)
       catches the light for a moment (.fm-flash, modern/family.css) */
    if (status && FAM.modernMotion && FAM.modernMotion() && !status.classList.contains(kid.state)) {
      card.classList.remove('fm-flash');
      void card.offsetWidth;
      card.classList.add('fm-flash');
      setTimeout(function () { card.classList.remove('fm-flash'); }, 1300);
    }
    if (status) {
      status.className = 'db-status ' + kid.state;
      var dot = status.querySelector('.f-dot');
      if (dot) dot.className = 'f-dot ' + (kid.state === 'playing' ? 'live' : (kid.state === 'online' ? 'on' : ''));
      var label = status.querySelector('[data-live="label"]');
      if (label) label.textContent = kid.paused ? 'Paused' : kid.label;
    }
    var used = card.querySelector('[data-live="used"]');
    if (used) {
      used.setAttribute('data-words', t.used_label);
      used.textContent = modern() ? FAM.shortDur(t.used_label) : t.used_label;
    }
    var meter = card.querySelector('[data-live="meter"]');
    if (meter) {
      meter.style.width = (t.pct || 0) + '%';
      meter.parentNode.classList.toggle('low', (t.pct || 0) >= 85);
    }
    var note = card.querySelector('[data-live="note"]');
    if (note) note.textContent = t.quiet_now ? 'Quiet hours until ' + t.quiet_end
      : (t.left !== null && t.left !== undefined ? t.left_label + ' left' + (t.quiet ? ' · quiet from ' + t.quiet_start : '')
         : (t.quiet ? 'Quiet from ' + t.quiet_start : 'No limits set'));
    // (the modern look drops "No limits set": the line above says "no limit")
    if (note) note.classList.toggle('fm-dup', note.textContent === 'No limits set');
  }
  /* the "online now" tile: grey when nobody is, and a way to the first child
     who is (the modern look's link, hub.html) */
  function paintOnline(kids) {
    var tile = $('.db-stat.fm-online');
    if (!tile) return;
    var first = null;
    kids.forEach(function (k) { if (!first && k.state !== 'offline') first = k; });
    tile.classList.toggle('fm-none', !first);
    var go = tile.querySelector('[data-hub="online-go"]');
    var card = first && document.querySelector('[data-kid="' + first.id + '"] .hub-kid-top');
    if (go) {
      go.hidden = !first;
      if (card) go.href = card.getAttribute('href');
    }
  }
  function refresh() {
    if (document.hidden) return;
    FAM.get('/api/family/live').then(function (res) {
      if (!res.ok) return;
      res.kids.forEach(paint);
      var online = $('[data-hub="online"]');
      var count = res.kids.filter(function (k) { return k.state !== 'offline'; }).length;
      // (the modern look counts the change instead of jumping to it)
      if (online && window.BHUI && BHUI.get() === 'modern' && String(count) !== online.textContent) BHUI.count(online, count);
      else if (online) online.textContent = count;
      paintOnline(res.kids);
      if (todayEl) todayEl.textContent = totalToday(res.kids);
    });
  }
  if ((boot.kids || []).length) setInterval(refresh, 15000);

  /* ------------------------------------------------------- pause/resume */
  document.addEventListener('click', function (e) {
    var btn = e.target.closest('[data-pause]');
    if (!btn) return;
    var uid = btn.getAttribute('data-pause');
    var name = btn.getAttribute('data-name');
    var paused = btn.getAttribute('data-paused') === '1';
    var go = paused ? Promise.resolve(true) : FAM.confirm({
      title: 'Pause ' + name + '’s account?',
      body: name + ' will be signed out everywhere, including any game, until you resume it.',
      confirm: 'Pause account'
    });
    go.then(function (yes) {
      if (!yes) return;
      btn.classList.add('is-busy');
      FAM.post('/api/family/child/' + uid + '/pause', { paused: !paused }).then(function (res) {
        btn.classList.remove('is-busy');
        if (!res.ok) { FAM.toast(res.error, 'bad'); return; }
        var now = !!res.paused;
        btn.setAttribute('data-paused', now ? '1' : '0');
        btn.className = 'f-btn f-btn-sm ' + (now ? 'f-btn-good' : 'f-btn-ghost');
        btn.innerHTML = '<svg class="f-ic sm"><use href="#i-' + (now ? 'play' : 'pause') + '"/></svg> ' + (now ? 'Resume' : 'Pause');
        var card = btn.closest('.hub-kid');
        if (card) {
          card.classList.toggle('is-paused', now);
          var label = card.querySelector('[data-live="label"]');
          if (label) label.textContent = now ? 'Paused' : 'Offline';
        }
        FAM.toast(now ? name + '’s account is paused.' : name + '’s account is active again.', 'good');
      });
    });
  });

  /* ---------------------------------------------------------- approvals */
  document.addEventListener('click', function (e) {
    var btn = e.target.closest('[data-decide]');
    if (!btn) return;
    var row = btn.closest('[data-approval]');
    if (!row || row.classList.contains('done')) return;
    btn.classList.add('is-busy');
    var decision = btn.getAttribute('data-decide');
    FAM.post('/api/family/child/' + row.getAttribute('data-uid') + '/approval',
             { id: Number(row.getAttribute('data-approval')), decision: decision }).then(function (res) {
      btn.classList.remove('is-busy');
      if (!res.ok) { FAM.toast(res.error, 'bad'); return; }
      row.classList.add('done');
      $$('button', row).forEach(function (b) { b.disabled = true; });
      FAM.toast(decision === 'approve' ? 'Approved.' : 'Declined.', 'good');
      var count = $('[data-hub="attention"]');
      if (count) count.textContent = Math.max(0, Number(count.textContent) - 1);
      // (nothing left waiting: the tile's dot and its way to the list go)
      var tile = count && count.closest('.db-stat');
      if (tile && Number(count.textContent) === 0) {
        tile.classList.remove('fm-attn');
        var go = tile.querySelector('.fm-stat-go');
        if (go) go.hidden = true;
      }
    });
  });

  /* --------------------------------------------------------- time zone
     The modern look: the zone that decides when limits and quiet hours
     reset is picked from a list (every zone this browser knows, grouped by
     region), never typed; this device's own zone is a tap away, and the help
     line says what time it is there now.  The classic look keeps the text
     field -- the swap goes both ways, keeping the value. */
  (function () {
    var field = $('#a-tz') && $('#a-tz').closest('.f-field');
    if (!field || !window.Intl || !Intl.supportedValuesOf) return;
    var zones;
    try { zones = Intl.supportedValuesOf('timeZone'); } catch (e) { return; }
    var here = '';
    try { here = Intl.DateTimeFormat().resolvedOptions().timeZone || ''; } catch (e) {}
    var help = $('#a-tz-help');
    var helpWords = help ? help.textContent : '';
    var input = $('#a-tz');
    var select = null;
    var useHere = null;
    function nice(zone) {
      var parts = zone.split('/');
      return (parts.length > 1 ? parts.slice(1) : parts).join(' / ').replace(/_/g, ' ');
    }
    function clockIn(zone) {
      try { return new Intl.DateTimeFormat(undefined, { hour: 'numeric', minute: '2-digit', timeZone: zone }).format(new Date()); }
      catch (e) { return ''; }
    }
    function paintHelp() {
      if (!help) return;
      var zone = select ? select.value : '';
      var now = zone ? clockIn(zone) : '';
      help.textContent = helpWords + (now ? ' It’s ' + now + ' there now.' : '');
      if (useHere) useHere.hidden = !here || zone === here;
    }
    function toModern() {
      if (select || !modern()) return;
      var current = input.value.trim();
      select = document.createElement('select');
      select.className = 'f-select';
      select.id = 'a-tz';
      select.name = 'timezone';
      select.setAttribute('aria-describedby', 'a-tz-help');
      // this device's own zone is always on the list (UTC isn't among the
      // browser's named zones, for one)
      var list = zones.slice();
      if (here && list.indexOf(here) < 0) list.push(here);
      var known = list.indexOf(current) >= 0;
      if (current && !known) {
        var keep = document.createElement('option');
        keep.value = current;
        keep.textContent = current;
        keep.selected = true;
        select.appendChild(keep);
      }
      var groups = {};
      list.forEach(function (z) {
        var region = z.indexOf('/') > 0 ? z.split('/')[0] : 'Other';
        (groups[region] = groups[region] || []).push(z);
      });
      Object.keys(groups).sort().forEach(function (region) {
        var og = document.createElement('optgroup');
        og.label = region;
        groups[region].forEach(function (z) {
          var o = document.createElement('option');
          o.value = z;
          o.textContent = nice(z);
          if (z === current) o.selected = true;
          og.appendChild(o);
        });
        select.appendChild(og);
      });
      input.replaceWith(select);
      select.addEventListener('change', paintHelp);
      if (here) {
        useHere = document.createElement('button');
        useHere.type = 'button';
        useHere.className = 'f-btn f-btn-sm f-btn-soft fm-tz-here';
        useHere.textContent = 'Use this device’s time zone (' + nice(here) + ')';
        useHere.addEventListener('click', function () {
          select.value = here;
          paintHelp();
          select.focus();
        });
        (help || select).insertAdjacentElement('afterend', useHere);
      }
      paintHelp();
    }
    function toClassic() {
      if (!select || modern()) return;
      input.value = select.value;
      select.replaceWith(input);
      select = null;
      if (useHere) { useHere.remove(); useHere = null; }
      if (help) help.textContent = helpWords;
    }
    toModern();
    document.addEventListener('bh:uichange', function () { toModern(); toClassic(); });
  })();

  /* ------------------------------------------------------------ account */
  var acct = $('#acct-form');
  if (acct) acct.addEventListener('submit', function (e) {
    e.preventDefault();
    FAM.post('/api/family/account', {
      display_name: acct.display_name.value, email: acct.email.value, timezone: acct.timezone.value
    }).then(function (res) { FAM.toast(res.ok ? 'Saved.' : res.error, res.ok ? 'good' : 'bad'); });
  });
  var pass = $('#pass-form');
  if (pass) pass.addEventListener('submit', function (e) {
    e.preventDefault();
    FAM.post('/api/family/account/password', { current: pass.current.value, 'new': pass['new'].value }).then(function (res) {
      FAM.toast(res.ok ? 'Password changed. Your other devices were signed out.' : res.error, res.ok ? 'good' : 'bad');
      if (res.ok) { pass.current.value = ''; pass['new'].value = ''; }
    });
  });
  var out = $('#signout-all');
  if (out) out.addEventListener('click', function () {
    FAM.post('/api/family/account/signout-all', {}).then(function (res) {
      FAM.toast(res.ok ? 'Signed out on every other device.' : res.error, res.ok ? 'good' : 'bad');
    });
  });
  var del = $('#delete-family');
  if (del) del.addEventListener('click', function () {
    var username = del.getAttribute('data-username');
    FAM.confirm({ title: 'Delete your whole family account?', danger: true,
                  body: 'This deletes your account and every child account you made, for good. Type your username to confirm.',
                  match: username, placeholder: username, confirm: 'Delete everything' })
      .then(function (typed) {
        if (!typed) return;
        FAM.post('/api/family/account/delete', { confirm: typed }).then(function (res) {
          if (res.ok) location.href = res.redirect || '/parent_signup_l';
          else FAM.toast(res.error, 'bad');
        });
      });
  });
})();
