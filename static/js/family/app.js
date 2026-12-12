/* NoogBlock for families -- what every family page shares.
   No dependencies.  window.FAM carries the parent session's CSRF token (put
   there by templates/family/partials/foot.html) and the helpers below. */
(function (global) {
  'use strict';
  var FAM = global.FAM = global.FAM || {};
  var doc = document;

  function $(sel, root) { return (root || doc).querySelector(sel); }
  function $$(sel, root) { return Array.prototype.slice.call((root || doc).querySelectorAll(sel)); }
  FAM.$ = $;
  FAM.$$ = $$;

  FAM.boot = (function () {
    var node = doc.getElementById('fam-boot');
    if (!node) return {};
    try { return JSON.parse(node.textContent || '{}') || {}; } catch (e) { return {}; }
  })();
  if (FAM.boot.csrf) FAM.csrf = FAM.boot.csrf;

  FAM.esc = function (text) {
    var div = doc.createElement('div');
    div.textContent = text == null ? '' : String(text);
    return div.innerHTML;
  };

  /* ---------------------------------------------------------------- API */
  FAM.request = function (method, url, data) {
    var opts = {
      method: method, credentials: 'same-origin',
      headers: { 'X-Requested-With': 'fetch', 'Accept': 'application/json' }
    };
    if (method !== 'GET') {
      opts.headers['Content-Type'] = 'application/json';
      opts.headers['X-CSRF-Token'] = FAM.csrf || '';
      opts.body = JSON.stringify(data || {});
    }
    return fetch(url, opts).then(function (res) {
      return res.json().catch(function () {
        return { ok: false, error: 'Something went wrong. Please try again.' };
      });
    }, function () {
      return { ok: false, error: 'You seem to be offline. Check your connection and try again.' };
    });
  };
  FAM.post = function (url, data) { return FAM.request('POST', url, data); };
  FAM.get = function (url) { return FAM.request('GET', url); };

  /* --------------------------------------------------------------- toast */
  FAM.toast = function (text, kind, ms) {
    var box = doc.getElementById('f-toasts');
    if (!box) {
      box = doc.createElement('div');
      box.className = 'f-toasts';
      box.id = 'f-toasts';
      doc.body.appendChild(box);
    }
    var node = doc.createElement('div');
    node.className = 'f-toast' + (kind ? ' ' + kind : '');
    node.setAttribute('role', kind === 'bad' ? 'alert' : 'status');
    node.textContent = text;
    box.appendChild(node);
    setTimeout(function () {
      node.classList.add('out');
      setTimeout(function () { node.remove(); }, 320);
    }, ms || 3200);
  };

  /* --------------------------------------------------------------- modal
     FAM.confirm({title, body, confirm, cancel, danger, match, placeholder,
                  tone, focus}) resolves true (or the typed text when
     ``match`` is set), or false.  ``tone: 'warn'`` dresses it as a caution
     (the modern look); ``focus: 'cancel'`` starts on the way out. */
  var modalSeq = 0;
  FAM.confirm = function (opts) {
    opts = opts || {};
    return new Promise(function (resolve) {
      var wrap = doc.createElement('div');
      wrap.className = 'f-modal';
      wrap.setAttribute('role', 'dialog');
      wrap.setAttribute('aria-modal', 'true');
      var id = 'f-modal-' + (++modalSeq);
      var card = doc.createElement('div');
      card.className = 'f-modal-card' + (opts.tone ? ' is-' + opts.tone : '');
      var h = doc.createElement('h3');
      h.textContent = opts.title || 'Are you sure?';
      // (its title names the dialog, its text describes it)
      h.id = id + '-title';
      wrap.setAttribute('aria-labelledby', h.id);
      card.appendChild(h);
      if (opts.body) {
        var p = doc.createElement('p');
        p.textContent = opts.body;
        p.id = id + '-body';
        wrap.setAttribute('aria-describedby', p.id);
        card.appendChild(p);
      }
      var input = null;
      if (opts.match || opts.input) {
        var field = doc.createElement('div');
        field.className = 'f-field';
        field.style.marginTop = '16px';
        input = doc.createElement('input');
        input.className = 'f-input';
        input.type = opts.inputType || 'text';
        input.autocomplete = 'off';
        input.placeholder = opts.placeholder || '';
        field.appendChild(input);
        card.appendChild(field);
      }
      var actions = doc.createElement('div');
      actions.className = 'f-modal-actions';
      var no = doc.createElement('button');
      no.type = 'button';
      no.className = 'f-btn f-btn-ghost';
      no.textContent = opts.cancel || 'Cancel';
      var yes = doc.createElement('button');
      yes.type = 'button';
      yes.className = 'f-btn ' + (opts.danger ? 'f-btn-danger solid' : 'f-btn-primary');
      yes.textContent = opts.confirm || 'OK';
      actions.appendChild(no);
      actions.appendChild(yes);
      card.appendChild(actions);
      wrap.appendChild(card);
      doc.body.appendChild(wrap);
      var last = doc.activeElement;
      function done(value) {
        if (modernMotion()) {
          // the modern look: the dialog leaves (its exit is in
          // modern/family.css) instead of vanishing; the answer is not kept
          // waiting for it
          wrap.classList.add('f-closing');
          setTimeout(function () { wrap.remove(); }, 220);
        } else {
          wrap.remove();
        }
        doc.removeEventListener('keydown', onKey);
        if (last && last.focus) last.focus();
        resolve(value);
      }
      function check() {
        if (!opts.match) return true;
        return input && input.value.trim().toLowerCase() === String(opts.match).toLowerCase();
      }
      function onKey(e) {
        if (e.key === 'Escape') done(false);
        if (e.key === 'Enter' && input && check()) done(input.value);
        // the modern look keeps the keyboard inside the dialog while it is up
        if (e.key === 'Tab' && modernUI()) {
          var stops = Array.prototype.filter.call(card.querySelectorAll('input, button'), function (n) { return !n.disabled; });
          if (!stops.length) return;
          var at = stops.indexOf(doc.activeElement);
          if (at < 0 || (e.shiftKey && at === 0) || (!e.shiftKey && at === stops.length - 1)) {
            e.preventDefault();
            stops[e.shiftKey ? stops.length - 1 : 0].focus();
          }
        }
      }
      if (opts.match) {
        yes.disabled = true;
        input.addEventListener('input', function () { yes.disabled = !check(); });
      }
      no.addEventListener('click', function () { done(false); });
      yes.addEventListener('click', function () { if (check()) done(input ? input.value : true); });
      wrap.addEventListener('click', function (e) { if (e.target === wrap) done(false); });
      doc.addEventListener('keydown', onKey);
      // where the keyboard starts: the field to type in; in the modern look,
      // the safe way out of anything that can't be undone (a stray Enter
      // must not remove a friend); otherwise the answer
      var start = input || ((opts.focus === 'cancel' || (opts.danger && modernUI())) ? no : yes);
      setTimeout(function () { start.focus(); }, 30);
    });
  };

  /* -------------------------------------------------------------- motion */
  /* the modern look ("M", static/js/ui/modern.js) */
  function modernUI() {
    return !!(global.BHUI && global.BHUI.get() === 'modern');
  }
  FAM.modern = modernUI;
  /* the modern look, with motion allowed */
  function modernMotion() {
    var ui = global.BHUI;
    return !!(ui && ui.get() === 'modern' && (!ui.motion || ui.motion()));
  }
  FAM.modernMotion = modernMotion;

  FAM.reveal = function (root) {
    var nodes = $$('.f-reveal:not(.in)', root);
    if (!('IntersectionObserver' in global)) {
      nodes.forEach(function (n) { n.classList.add('in'); });
      return;
    }
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add('in');
          io.unobserve(entry.target);
        }
      });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
    nodes.forEach(function (n) { io.observe(n); });
  };

  FAM.countUp = function (el, to, ms, format) {
    if (!el) return;
    var target = Number(to);
    if (isNaN(target)) target = Number(el.getAttribute('data-count')) || 0;
    var reduce = global.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
    var fmt = format || function (v) { return Math.round(v).toLocaleString(); };
    if (reduce || !target) { el.textContent = fmt(target); return; }
    var start = performance.now();
    var dur = ms || 1200;
    function step(now) {
      var t = Math.min(1, (now - start) / dur);
      var eased = 1 - Math.pow(1 - t, 3);
      el.textContent = fmt(target * eased);
      if (t < 1) requestAnimationFrame(step);
    }
    requestAnimationFrame(step);
  };

  /* -------------------------------------------------------------- format */
  FAM.duration = function (seconds) {
    seconds = Math.max(0, Math.round(Number(seconds) || 0));
    if (seconds < 60) return seconds + 's';
    var minutes = Math.floor(seconds / 60);
    if (minutes < 60) return minutes + 'm';
    var hours = Math.floor(minutes / 60);
    var rest = minutes % 60;
    return rest ? hours + 'h ' + (rest < 10 ? '0' : '') + rest + 'm' : hours + 'h';
  };
  /* The modern look writes every duration one way, the way the week totals
     are written ("3h 46m"): the server's "1 hr 4 min" -> "1h 04m", "59 min"
     -> "59m", "45 sec" -> "45s".  Anything else comes back as it was. */
  FAM.shortDur = function (text) {
    var t = String(text == null ? '' : text).trim();
    var sec = /^(\d+)\s*sec$/.exec(t);
    if (sec) return sec[1] + 's';
    var m = /^(?:(\d+)\s*hr)?\s*(?:(\d+)\s*min)?$/.exec(t);
    if (!m || (m[1] === undefined && m[2] === undefined)) return text;
    var h = m[1] ? parseInt(m[1], 10) : 0;
    var mins = m[2] ? parseInt(m[2], 10) : 0;
    if (!h) return mins + 'm';
    return mins ? h + 'h ' + (mins < 10 ? '0' : '') + mins + 'm' : h + 'h';
  };
  FAM.minutesLabel = function (minutes) {
    if (minutes === null || minutes === undefined) return 'No limit';
    if (minutes === 0) return 'No games';
    if (minutes < 60) return minutes + ' min';
    var h = Math.floor(minutes / 60);
    var m = minutes % 60;
    return m ? h + ' hr ' + m + ' min' : h + ' hr';   /* same words as the server */
  };
  FAM.clock = function (hhmm) {
    var parts = String(hhmm || '').split(':');
    var h = parseInt(parts[0], 10);
    var m = parseInt(parts[1], 10) || 0;
    if (isNaN(h)) return hhmm;
    var suffix = h < 12 ? 'am' : 'pm';
    var shown = h % 12 || 12;
    return m ? shown + ':' + (m < 10 ? '0' : '') + m + ' ' + suffix : shown + ' ' + suffix;
  };

  /* --------------------------------------------------------- ad tracking
     Only does anything when the opt-in pixel is on the page. */
  FAM.track = function (event, params) {
    try { if (global.fbq) global.fbq('track', event, params || {}); } catch (e) {}
  };

  /* --------------------------------------------------------------- theme */
  function effectiveDark() {
    var t = doc.documentElement.getAttribute('data-theme');
    if (t === 'dark') return true;
    if (t === 'light') return false;
    // the modern interface ("M") is dark-ish unless light is chosen outright
    if (doc.documentElement.getAttribute('data-ui') === 'modern') return true;
    return !!(global.matchMedia && matchMedia('(prefers-color-scheme: dark)').matches);
  }
  FAM.effectiveDark = effectiveDark;
  FAM.setTheme = function (theme) {
    doc.documentElement.setAttribute('data-theme', theme);
    try { localStorage.setItem('blockhaven.theme', theme); } catch (e) {}
    doc.cookie = 'bh_theme=' + theme + '; path=/; max-age=31536000; samesite=lax' +
      (location.protocol === 'https:' ? '; secure' : '');
    $$('[data-theme-toggle]').forEach(function (b) { b.setAttribute('aria-pressed', theme === 'dark' ? 'true' : 'false'); });
  };

  /* ---------------------------------------------------------------- boot */
  doc.addEventListener('click', function (e) {
    var toggle = e.target.closest('[data-theme-toggle]');
    if (toggle) {
      FAM.setTheme(effectiveDark() ? 'light' : 'dark');
      return;
    }
    var peek = e.target.closest('[data-peek]');
    if (peek) {
      var input = doc.getElementById(peek.getAttribute('data-peek'));
      if (!input) return;
      var show = input.type === 'password';
      input.type = show ? 'text' : 'password';
      peek.setAttribute('aria-pressed', show ? 'true' : 'false');
      peek.setAttribute('aria-label', show ? 'Hide password' : 'Show password');
      peek.innerHTML = '<svg class="f-ic sm"><use href="#i-' + (show ? 'eye-off' : 'eye') + '"/></svg>';
    }
  });

  /* The modern look on a phone: the family tab row is one line that scrolls
     sideways, so the current tab is brought into view (it may be the fourth
     child's).  Nothing happens in the classic look. */
  function revealTab() {
    if (!global.BHUI || global.BHUI.get() !== 'modern') return;
    var row = $('.fam-tabs .wrap');
    var on = row && row.querySelector('a.on');
    if (!on || row.scrollWidth <= row.clientWidth + 2) return;
    var start = on.offsetLeft - 16;
    var end = on.offsetLeft + on.offsetWidth + 36;
    if (start < row.scrollLeft || end > row.scrollLeft + row.clientWidth) row.scrollLeft = Math.max(0, start);
  }
  doc.addEventListener('bh:uichange', function (e) {
    if (e.detail && e.detail.ui === 'modern') setTimeout(revealTab, 60);
  });

  /* /parent-signin in the modern look: the form's own messages under each
     field (as on the sign-up page), not the browser's grey bubble -- and a
     screen reader hears them (aria-invalid, aria-describedby).  The classic
     page keeps the browser's checks. */
  function signinForm() {
    var form = $('form[action="/parent-signin"]');
    if (!form) return;
    var words = { login: 'Enter your username or email.', password: 'Enter your password.' };
    var inputs = ['login', 'password'].map(function (id) { return doc.getElementById(id); }).filter(Boolean);
    function say(input, text) {
      var box = input.closest('.f-field');
      if (!box) return;
      var msg = box.querySelector('.f-fieldmsg');
      if (!msg && text) {
        msg = doc.createElement('span');
        msg.className = 'f-fieldmsg';
        msg.id = input.id + '-msg';
        box.appendChild(msg);
        input.setAttribute('aria-describedby', msg.id);
      }
      box.classList.toggle('is-bad', !!text);
      if (msg) msg.textContent = text || '';
      if (text) input.setAttribute('aria-invalid', 'true');
      else input.removeAttribute('aria-invalid');
    }
    function sync() {
      form.noValidate = modernUI();
      if (!modernUI()) inputs.forEach(function (input) { say(input, ''); });
    }
    sync();
    doc.addEventListener('bh:uichange', sync);
    form.addEventListener('submit', function (e) {
      if (!modernUI()) return;
      var first = null;
      inputs.forEach(function (input) {
        var empty = !input.value.trim();
        say(input, empty ? words[input.id] : '');
        if (empty && !first) first = input;
      });
      if (first) { e.preventDefault(); first.focus(); }
    });
    inputs.forEach(function (input) {
      input.addEventListener('input', function () {
        var box = input.closest('.f-field');
        if (box && box.classList.contains('is-bad') && input.value.trim()) say(input, '');
      });
    });
  }

  function ready() {
    $$('[data-theme-toggle]').forEach(function (b) { b.setAttribute('aria-pressed', effectiveDark() ? 'true' : 'false'); });
    FAM.reveal();
    revealTab();
    signinForm();
  }
  if (doc.readyState === 'loading') doc.addEventListener('DOMContentLoaded', ready);
  else ready();
})(window);
