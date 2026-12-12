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
   its other telling instead of re-skinned in place. */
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
    apply(ui, opts.from);
  }

  function toggle(opts) {
    set(get() === 'modern' ? 'classic' : 'modern', opts);
  }

  global.BHUI = { get: get, set: set, toggle: toggle };

  doc.addEventListener('click', function (event) {
    var button = event.target && event.target.closest ? event.target.closest('[data-ui-toggle]') : null;
    if (!button) return;
    event.preventDefault();
    toggle({ from: button });
  });

  function ready() { syncButtons(); syncThemeColor(); }
  if (doc.readyState === 'loading') doc.addEventListener('DOMContentLoaded', ready);
  else ready();
})(window);
