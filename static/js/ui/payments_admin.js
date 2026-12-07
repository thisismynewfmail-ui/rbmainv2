/* The admin dashboard's Payments tab: family memberships through Stripe.

   Drawn from GET /api/admin/payments (app/views/payments_admin.py), which
   never sends a key back -- only masked hints like sk_test_...4xQ2.  Each
   numbered step carries a light: grey not started, amber started but
   waiting on something, green done, red failing.  The light, and the note
   beside it, always say what the next thing to do is.

   The Memberships switch and the Test / Live buttons save the moment they
   are used.  Everything else waits for the Save bar; an action button
   (Check, Set up, Send a test event, Open a test checkout) saves first when
   there are unsaved changes, so it always acts on what is on screen. */
(function () {
  'use strict';

  var PZ = {
    ready: false, data: null, dirty: false, busy: false,
    timer: 0, pingUntil: 0, pingTimer: 0, checked: {}, back: false
  };
  var STATE_PILL = {
    trial: ['Free trial', 'amber'], active: ['Paying', 'green'], canceling: ['Canceling', 'grey'],
    past_due: ['Past due', 'red'], incomplete: ['Unfinished', 'grey'], ended: ['Ended', 'grey'],
    pending: ['At checkout', 'grey'], expired: ['Abandoned', 'grey']
  };
  var FIELD_IDS = {
    monthly_price: 'pz-monthly', annual_price: 'pz-annual', trial_days: 'pz-trial',
    currency: 'pz-currency', public_url: 'pz-url', order_prefix: 'pz-prefix', enabled: 'pz-enabled',
    test_secret_key: 'pz-test-key', live_secret_key: 'pz-live-key'
  };
  var MANUAL_IDS = {
    webhook_secret: 'pz-m-whsec', price_monthly: 'pz-m-monthly',
    price_annual: 'pz-m-annual', portal_id: 'pz-m-portal'
  };

  function el(id) { return document.getElementById(id); }
  function esc(v) { return Site.escape(v == null ? '' : String(v)); }
  function num(v) { return (Number(v) || 0).toLocaleString(); }
  function val(id) { var node = el(id); return node ? String(node.value || '').trim() : ''; }
  function now() { return Date.now() / 1000; }
  function ago(t) { return t ? Site.ago(t) : 'never'; }
  function day(t) {
    if (!t) return '';
    return new Date(t * 1000).toLocaleDateString(undefined, { month: 'short', day: 'numeric', year: 'numeric' });
  }
  function settings() { return (PZ.data && PZ.data.settings) || {}; }
  function mode() { return settings().mode || 'test'; }
  function modeData(name) { return ((PZ.data && PZ.data.modes) || {})[name || mode()] || {}; }

  // ================================================================ money
  /* The same rules as billing.money and billing.plans, so the preview is
     what the parent's page will say, to the cent. */
  function money(cents, currency) {
    cents = Math.round(Number(cents) || 0);
    var symbols = (PZ.data && PZ.data.symbols) || {};
    var symbol = symbols[(currency || '').toLowerCase()] || '';
    var whole = Math.floor(Math.abs(cents) / 100), part = Math.abs(cents) % 100;
    var text = whole.toLocaleString('en-US') + (part ? '.' + (part < 10 ? '0' : '') + part : '');
    if (cents < 0) text = '-' + text;
    return symbol ? symbol + text : text + ' ' + (currency || '').toUpperCase();
  }
  function cents(text) {
    text = String(text || '').replace(/[,\s$£€]/g, '');
    if (!/^\d+(\.\d{1,2})?$/.test(text)) return NaN;
    return Math.round(parseFloat(text) * 100);
  }
  function weekly(centsAYear, currency) {
    return money((Math.floor(centsAYear / 52 / 100) + 1) * 100, currency);
  }

  // =============================================================== network
  function request(url, body) {
    return (body === undefined ? Site.get(url) : Site.post(url, body)).then(function (res) {
      if (!res) throw new Error('No answer from the server.');
      if (res.settings) draw(res);
      return res;
    }, function () {
      throw new Error('Could not reach the server. Check your connection and try again.');
    });
  }

  function load() {
    return request('/api/admin/payments').catch(function (err) { flash('bad', err.message); });
  }

  /* One thing at a time: the button that was pressed spins, the others
     wait, and any failure lands in the notice under the switch. */
  function busy(button, work, text) {
    if (PZ.busy) { Site.toast('One moment: the last step is still running.', 'info'); return Promise.resolve(); }
    PZ.busy = true;
    var label = button ? button.innerHTML : '';
    if (button) {
      button.disabled = true;
      button.classList.add('is-busy');
      if (text) button.textContent = text;
    }
    var done = function () {
      PZ.busy = false;
      if (button) { button.disabled = false; button.classList.remove('is-busy'); button.innerHTML = label; }
      if (PZ.data) { drawSetup(); drawTest(); }   // their labels and locks follow the new state
    };
    return Promise.resolve().then(work).then(done, function (err) {
      done();
      flash('bad', (err && err.message) || 'Something went wrong.');
    });
  }

  function failed(res) {
    if (!res.failed && res.ok !== false) return false;
    flash('bad', res.error || 'That didn’t work.');
    markField(res.field);
    return true;
  }

  // ================================================================ notice
  function flash(kind, html, list) {
    var box = el('pz-flash');
    if (!box) return;
    if (!html) { box.className = 'notice hidden pz-flash'; box.innerHTML = ''; return; }
    box.className = 'notice pz-flash' + (kind === 'ok' ? '' : ' ' + kind);
    box.innerHTML = '<button type="button" class="pz-flash-x" aria-label="Dismiss">&times;</button>' +
      (kind === 'bad' ? esc(html) : html) +
      (list && list.length ? '<ul>' + list.map(function (item) { return '<li>' + esc(item) + '</li>'; }).join('') + '</ul>' : '');
    if (kind === 'bad') box.scrollIntoView({ block: 'nearest', behavior: 'smooth' });
  }

  function markField(field) {
    if (!field) return;
    var id = FIELD_IDS[field];
    var parts = field.split('_');
    if (!id && (parts[0] === 'test' || parts[0] === 'live')) {
      id = MANUAL_IDS[parts.slice(1).join('_')];
      if (id) { var manual = document.querySelector('.pz-manual'); if (manual) manual.open = true; }
    }
    if (field === 'policy') id = null;
    if (field === 'mode') { var seg = document.querySelector('.pz-seg'); if (seg) seg.classList.add('pz-bad'); return; }
    var node = id ? el(id) : document.querySelector('input[name="pz-policy"]');
    if (!node) return;
    node.classList.add('pz-bad');
    node.scrollIntoView({ block: 'center', behavior: 'smooth' });
    if (node.focus) setTimeout(function () { node.focus({ preventScroll: true }); }, 250);
  }

  function clearMarks() {
    document.querySelectorAll('#pz .pz-bad').forEach(function (node) { node.classList.remove('pz-bad'); });
  }

  // ================================================================= draw
  function draw(res) {
    PZ.data = res;
    if (!PZ.dirty) fill();
    drawHero();
    drawKeys();
    drawUrl();
    drawPlans();
    drawSetup();
    drawTest();
    drawGoLive();
    drawHealth();
    drawOrders();
  }

  /* The form, from what is saved -- unless the admin is halfway through
     changing it.  Key boxes are always left empty: the saved key is never
     sent back, only its masked hint, shown as the placeholder. */
  function fill() {
    var s = settings();
    var select = el('pz-currency');
    if (select && !select.options.length) {
      select.innerHTML = (PZ.data.currencies || []).map(function (code) {
        var symbol = (PZ.data.symbols || {})[code] || '';
        return '<option value="' + esc(code) + '">' + esc(code.toUpperCase() + (symbol ? ' (' + symbol + ')' : '')) + '</option>';
      }).join('');
    }
    if (select) select.value = s.currency || 'usd';
    el('pz-url').value = s.public_url || '';
    el('pz-monthly').value = s.monthly_price || '';
    el('pz-annual').value = s.annual_price || '';
    el('pz-trial').value = s.trial_days == null ? '' : s.trial_days;
    el('pz-card').checked = !!s.trial_needs_card;
    el('pz-promo').checked = !!s.promo_codes;
    el('pz-tax').checked = !!s.auto_tax;
    el('pz-terms').checked = !!s.terms_consent;
    document.querySelectorAll('input[name="pz-policy"]').forEach(function (radio) {
      radio.checked = radio.value === s.policy;
    });
    el('pz-prefix').value = s.order_prefix || '';
    ['pz-test-key', 'pz-live-key', 'pz-m-whsec', 'pz-m-monthly', 'pz-m-annual', 'pz-m-portal'].forEach(function (id) {
      if (el(id)) el(id).value = '';
    });
    setDirty(false);
    preview();
  }

  function light(name, state, why) {
    var node = document.querySelector('#pz [data-light="' + name + '"]');
    if (!node) return;
    node.className = 'pz-light' + (state ? ' is-' + state : '');
    node.title = why || '';
    node.setAttribute('aria-label', why || '');
    var step = node.closest('.pz-step');
    if (step) step.setAttribute('data-state', state || 'none');
  }

  function drawHero() {
    var res = PZ.data, s = settings(), m = modeData();
    var on = !!s.enabled, live = mode() === 'live';
    var sw = el('pz-enabled');
    sw.setAttribute('aria-checked', on ? 'true' : 'false');
    sw.classList.toggle('is-live', on && live);
    var state = el('pz-state'), dot = el('pz-state-dot');
    var note;
    if (!on) {
      state.textContent = 'Off';
      dot.className = 'dot';
      note = m.ready ? 'Off: the site is free for everyone. Ready to switch on in ' + mode() + ' mode.'
        : 'Off: the site is free for everyone. Finish steps 1–4 to switch on.';
    } else if (!res.active) {
      state.textContent = 'On, but acting as off';
      dot.className = 'dot pz-dot-bad';
      note = mode() + ' mode still needs ' + (m.missing || []).join(', ') + '. Until then the site stays free.';
    } else {
      state.textContent = live ? 'Live · taking real payments' : 'On · test mode';
      dot.className = live ? 'dot on' : 'dot pz-dot-warn';
      note = (s.policy === 'all' ? 'Every family needs a membership' : 'Families who sign up now choose a plan') +
        (live ? '. Real cards are charged after the free trial.' : '. Test cards only: nobody is charged.');
    }
    el('pz-enabled-note').textContent = note;
    document.querySelectorAll('#pz [data-pz-mode]').forEach(function (button) {
      var mine = button.getAttribute('data-pz-mode') === mode();
      button.setAttribute('aria-checked', mine ? 'true' : 'false');
      button.classList.toggle('on', mine);
    });
    el('pz-mode-note').textContent = live ? 'Live: real cards, real money.'
      : 'Test: Stripe’s test cards, nobody is charged.';
    var c = res.counts || {};
    var tiles = [
      ['On free trial', num(c.trialing), '#e0a800'],
      ['Paying', num(c.active), '#4caf35'],
      ['Past due', num(c.past_due), '#c4281c'],
      ['Canceling', num(c.canceling), '#8a96a3'],
      ['Revenue / mo', res.mrr || '0', '#3d7fb4']
    ];
    if (res.waiting) tiles.push(['Waiting to choose', num(res.waiting), '#7a34c4']);
    var kpis = el('pz-kpis');
    kpis.classList.toggle('is-test', !live);
    kpis.innerHTML = tiles.map(function (t) {
      return '<dl class="bz-kpi" style="--kpi:' + t[2] + '"><dt>' + esc(t[0]) + '</dt><dd>' + esc(t[1]) + '</dd></dl>';
    }).join('') + (live ? '' : '<span class="pz-testdata">test data</span>');
    var tab = el('pz-tab-dot');
    if (tab) {
      var fail = failing();
      tab.className = 'pz-tab-dot' + (on && !res.active ? ' is-red' : on && fail ? ' is-red'
        : res.live_now ? ' is-green' : res.active ? ' is-amber' : '');
    }
  }

  /* A webhook that failed after the last one that worked. */
  function failing() {
    var t = (PZ.data && PZ.data.telemetry) || {};
    return !!(t.fail_at && t.fail_at > (t.last_at || 0) && now() - t.fail_at < 86400 * 3);
  }

  function keyNote(name) {
    var m = modeData(name), acct = m.account || {};
    var input = el('pz-' + name + '-key');
    if (input) input.placeholder = m.key_set ? m.key + '  (saved — paste a new one to replace it)' : 'sk_' + name + '_…';
    var bits = [];
    if (!m.key_set) {
      bits.push('<span class="muted">' + (name === 'live'
        ? 'Not saved yet. Add it when you’re ready to take real payments.'
        : 'Not saved yet. Start here: test mode never charges anyone.') + '</span>');
    } else if (m.check_error) {
      bits.push('<span class="pz-bad-ink">✗ ' + esc(m.check_error) + '</span>');
    } else if (acct.restricted) {
      bits.push('<span class="pz-ok-ink">✓ Restricted key works.</span>');
    } else if (acct.id) {
      bits.push('<span class="pz-ok-ink">✓ ' + esc(acct.name || acct.id) + (acct.country ? ' (' + esc(acct.country) + ')' : '') + '</span>');
      if (name === 'live') {
        bits.push(acct.charges_enabled ? '<span class="pz-ok-ink">can take payments</span>'
          : '<span class="pz-warn-ink">payments not activated yet: finish Stripe’s onboarding</span>');
      }
      bits.push('<span class="muted">checked ' + esc(ago(m.checked_at)) + '</span>');
    } else {
      bits.push('<span class="pz-warn-ink">Saved, not checked yet: press Check.</span>');
    }
    if (m.key_set) bits.push('<button type="button" class="pz-link" data-pz-act="clear" data-field="' + name + '.secret_key">Remove</button>');
    el('pz-' + name + '-keynote').innerHTML = bits.join(' <span class="pz-sep">·</span> ');
  }

  function drawKeys() {
    keyNote('test');
    keyNote('live');
    var m = modeData();
    var link = el('pz-keys-link');
    if (link && m.keys_page) link.href = m.keys_page;
    if (!m.key_set) light('keys', '', 'Paste your ' + mode() + ' secret key.');
    else if (m.check_error) light('keys', 'red', 'Stripe refused the ' + mode() + ' key: ' + m.check_error);
    else if (m.checked_at && m.account && (m.account.id || m.account.restricted)) light('keys', 'green', 'Connected.');
    else light('keys', 'amber', 'Saved. Press Check to test it.');
  }

  function typedUrl() {
    return (val('pz-url') || settings().public_url || '').replace(/\/+$/, '');
  }

  function drawUrl() {
    var s = settings(), m = modeData(), url = s.public_url || '';
    var hook = el('pz-hook-url');
    if (hook) hook.textContent = (typedUrl() || 'https://yourdomain.com') + (PZ.data.webhook_path || '/api/stripe/webhook');
    var use = el('pz-url-use');
    if (use) {
      use.hidden = !PZ.data.suggested_url || PZ.data.suggested_url === typedUrl();
      use.title = PZ.data.suggested_url || '';
    }
    if (!url) light('url', '', 'Add your site’s address.');
    else if (/^http:/.test(url) && mode() === 'live') light('url', 'red', 'Live payments need https.');
    else if (/^http:\/\/(localhost|127\.|0\.0\.0\.0|10\.|192\.168\.)/.test(url)) light('url', 'amber', 'Stripe can’t reach a local address: see step 5.');
    else if (m.webhook_url && !m.webhook_url_current) light('url', 'amber', 'The address changed since Set up: run step 4 again so Stripe follows it.');
    else if (/^http:/.test(url)) light('url', 'amber', 'Fine for testing. Live payments need https.');
    else light('url', 'green', 'Saved.');
  }

  /* What the parent's page will say, worked out as the admin types. */
  function preview() {
    if (!PZ.data) return;
    var currency = (el('pz-currency') && el('pz-currency').value) || settings().currency || 'usd';
    var symbol = (PZ.data.symbols || {})[currency] || currency.toUpperCase();
    el('pz-sym1').textContent = symbol;
    el('pz-sym2').textContent = symbol;
    var m = cents(val('pz-monthly')), a = cents(val('pz-annual'));
    var trial = parseInt(val('pz-trial'), 10) || 0;
    var box = el('pz-math');
    var rec = PZ.data.recommended || {};
    var isRec = cents(val('pz-monthly')) === cents(rec.monthly_price) && cents(val('pz-annual')) === cents(rec.annual_price) &&
      trial === rec.trial_days && currency === rec.currency;
    var recButton = isRec ? '<span class="pz-rec-tag">Recommended pricing</span>'
      : '<button type="button" class="pz-link" data-pz-act="recommended">Use the recommended pricing (' +
        esc(money(cents(rec.monthly_price), rec.currency)) + ' / ' + esc(money(cents(rec.annual_price), rec.currency)) +
        ', ' + esc(rec.trial_days) + '-day trial)</button>';
    if (isNaN(m) || isNaN(a) || m < 100 || a < 100) {
      box.innerHTML = '<span class="pz-warn-ink">Type the prices as amounts, like 16.99 and 149.</span> ' + recButton;
      return;
    }
    var year = m * 12, save = Math.max(0, year - a);
    var pct = year ? Math.floor(100 * save / year) : 0;
    var perMonth = Math.ceil(a / 12);
    var card = el('pz-card').checked;
    var lines = [
      '<div class="pz-math-plans">' +
        '<span><b>' + esc(money(m, currency)) + '</b>/month <small>less than ' + esc(weekly(year, currency)) + ' a week</small></span>' +
        '<span class="is-best"><b>' + esc(money(a, currency)) + '</b>/year <small>' + esc(money(perMonth, currency)) +
        '/month' + (save >= 100 ? ', save ' + esc(money(Math.floor(save / 100) * 100, currency)) + ' (' + pct + '%)' : '') + '</small></span>' +
        '<span>' + (trial ? '<b>' + trial + '-day</b> free trial <small>' + (card ? 'card up front' : 'no card needed') + '</small>'
          : '<b>No</b> free trial <small>charged at checkout</small>') + '</span>' +
      '</div>'
    ];
    var warn = '';
    if (a >= year) warn = 'The yearly plan costs as much as 12 months: nobody will pick it.';
    else if (pct < 15) warn = 'A yearly saving under 15% rarely moves parents; around 25–30% does.';
    else if (pct > 45) warn = 'That yearly price gives away almost half: check it’s what you meant.';
    else if (currency === 'usd' && (m < 1200 || m > 2200)) warn = 'For this audience, $14–$19 a month is the sweet spot (see README, Pricing).';
    lines.push(warn ? '<div class="pz-warn-ink">' + esc(warn) + '</div>' : '');
    var s = settings();
    var moved = PZ.dirty && (m !== s.monthly_cents || a !== s.annual_cents || currency !== s.currency);
    var inStripe = ['test', 'live'].filter(function (name) { var d = modeData(name); return d.key_set && d.product_id; });
    if (moved && inStripe.length) {
      lines.push('<div class="muted">Saving makes new prices in Stripe (' + inStripe.join(' and ') +
        ' mode). Families already paying keep the price they signed up at.</div>');
    }
    lines.push('<div>' + recButton + '</div>');
    box.innerHTML = lines.join('');
    var prefix = val('pz-prefix').toUpperCase().replace(/[^A-Z0-9]/g, '').slice(0, 6) || 'NB';
    el('pz-prefix-eg').textContent = 'e.g. ' + prefix + '-' + new Date().getFullYear() + '-00042';
  }

  function drawPlans() {
    var m = modeData();
    var families = el('pz-families');
    if (families) families.textContent = num(PZ.data.families) + ' famil' + (PZ.data.families === 1 ? 'y' : 'ies');
    if (!m.priced || !m.priced.monthly) light('plans', '', 'Saved here. Set up (step 4) puts them in Stripe.');
    else if (!m.prices_current) light('plans', 'amber', 'Stripe still has ' + m.priced.monthly + ' / ' + m.priced.annual + ': save or run Set up to update.');
    else light('plans', 'green', 'In Stripe: ' + m.priced.monthly + '/month, ' + m.priced.annual + '/year.');
    preview();
  }

  function drawSetup() {
    var name = mode(), m = modeData(), seen = (PZ.checked[name] || {}).objects || {}, priced = m.priced || {};
    el('pz-setup-mode').innerHTML = '<span class="pz-mode-tag is-' + name + '">' + name + ' mode</span>';
    var manualMode = el('pz-manual-mode');
    if (manualMode) manualMode.textContent = '(' + name + ' mode)';
    var dash = (m.dashboard || 'https://dashboard.stripe.com/').replace(/\/$/, '');
    var rows = [
      ['product', 'Membership product', m.product_id, m.product_id ? dash + '/products/' + m.product_id : ''],
      ['monthly price', 'Monthly price', m.price_monthly && (priced.monthly ? priced.monthly + '/month' : m.price_monthly), m.price_monthly ? dash + '/prices/' + m.price_monthly : ''],
      ['yearly price', 'Yearly price', m.price_annual && (priced.annual ? priced.annual + '/year' : m.price_annual), m.price_annual ? dash + '/prices/' + m.price_annual : ''],
      ['webhook', 'Webhook', m.webhook_id ? m.webhook_url || m.webhook_id : m.webhook_secret_set ? 'added by hand' : '', m.webhook_id ? dash + '/webhooks/' + m.webhook_id : ''],
      ['', 'Signing secret', m.webhook_secret_set && m.webhook_secret, ''],
      ['customer portal', 'Customer portal', m.portal_id, m.portal_id ? dash + '/settings/billing/portal' : '', 'optional: Stripe’s default portal is used']
    ];
    var broken = 0;
    el('pz-objects').innerHTML = rows.map(function (r) {
      var status = r[0] && seen[r[0]];
      var bad = status && status !== 'ok';
      if (bad) broken++;
      var mark = bad ? '<i class="is-bad">✗</i>' : r[2] ? '<i class="is-ok">✓</i>' : '<i>–</i>';
      var detail = bad ? '<span class="pz-bad-ink">' + esc(status) + ' in Stripe: run Set up again</span>'
        : r[2] ? (r[3] ? '<a href="' + esc(r[3]) + '" target="_blank" rel="noopener">' + esc(r[2]) + ' ↗</a>' : '<code>' + esc(r[2]) + '</code>')
        : '<span class="muted">' + esc(r[4] || 'not yet') + '</span>';
      return '<li>' + mark + '<b>' + esc(r[1]) + '</b>' + detail + '</li>';
    }).join('');
    el('pz-events').textContent = (PZ.data.webhook_events || []).join('  ');
    ['webhook_secret', 'price_monthly', 'price_annual', 'portal_id'].forEach(function (field) {
      var input = el(MANUAL_IDS[field]);
      if (!input) return;
      var have = field === 'webhook_secret' ? (m.webhook_secret_set ? m.webhook_secret : '') : m[field];
      input.placeholder = have ? have + '  (saved)' : (field === 'webhook_secret' ? 'whsec_…'
        : field === 'portal_id' ? 'bpc_…' : 'price_…');
    });
    if (broken) light('setup', 'red', 'Something this site made is gone from Stripe: run Set up again.');
    else if (m.ready) light('setup', 'green', 'Ready in ' + name + ' mode.');
    else if (m.setup_at || m.product_id) light('setup', 'amber', 'Still needs: ' + (m.missing || []).join(', ') + '.');
    else light('setup', '', 'Not set up in ' + name + ' mode yet.');
    var button = document.querySelector('#pz [data-pz-act="setup"]');
    if (button && !button.classList.contains('is-busy')) {
      button.textContent = m.setup_at ? 'Run set up again (' + name + ')' : 'Set up Stripe automatically (' + name + ')';
    }
  }

  function drawTest() {
    var t = PZ.data.telemetry || {}, name = mode(), m = modeData();
    var out = el('pz-ping');
    var pinging = PZ.pingUntil && now() < PZ.pingUntil && !t.ping_got;
    var heard = t.last_at && t.last_mode === name;
    if (t.ping_mode === name && t.ping_got) {
      out.innerHTML = '<span class="pz-ok-ink">✓ Stripe reached this site in ' +
        esc(((t.ping_ms || 0) / 1000).toFixed(1)) + ' s and the signing secret matches</span> <span class="muted">(' + esc(ago(t.ping_got)) + ')</span>';
      light('test', 'green', 'Stripe can reach this site.');
    } else if (pinging) {
      out.innerHTML = '<span class="pz-wait"></span> Waiting for Stripe to call back…';
      light('test', 'amber', 'Waiting for the test event.');
    } else if (t.ping_mode === name && t.ping_sent && !t.ping_got && t.fail_at >= t.ping_sent) {
      out.innerHTML = '<span class="pz-bad-ink">✗ Stripe called, but the signature didn’t match (' + esc(t.fail_why || '') +
        '). Run Set up again to get a fresh signing secret.</span>';
      light('test', 'red', 'Signature mismatch.');
    } else if (t.ping_mode === name && t.ping_sent && !t.ping_got) {
      out.innerHTML = '<span class="pz-bad-ink">✗ Nothing came back.</span> ' + (localUrl()
        ? 'Stripe can’t reach <code>' + esc(settings().public_url) + '</code>. To test on this computer, run <code>stripe listen --forward-to ' +
          esc(settings().public_url + PZ.data.webhook_path) + '</code> and paste the <code>whsec_</code> it prints under step 4’s “by hand”.'
        : 'Check the address in step 2 opens from outside your network, then run Set up again.');
      light('test', 'red', 'Stripe could not reach this site.');
    } else if (failing()) {
      out.innerHTML = '<span class="pz-bad-ink">✗ The last webhook failed: ' + esc(t.fail_why || '') + '.</span>';
      light('test', 'red', 'Webhooks are failing.');
    } else if (heard) {
      out.innerHTML = '<span class="pz-ok-ink">✓ Stripe’s events are arriving</span> <span class="muted">(last ' + esc(ago(t.last_at)) + ')</span>';
      light('test', 'green', 'Events are arriving.');
    } else {
      out.textContent = m.ready ? 'Proves Stripe can reach this site and the signing secret matches.'
        : 'Available once step 4 is done.';
      light('test', '', 'Not tested yet.');
    }
    var checkout = document.querySelector('#pz [data-pz-act="test-checkout"]');
    if (checkout) {
      checkout.disabled = name !== 'test' || !modeData('test').ready;
      checkout.title = name !== 'test' ? 'Switch to test mode first.' : !modeData('test').ready ? 'Finish steps 1–4 in test mode first.' : '';
    }
    var ping = document.querySelector('#pz [data-pz-act="ping"]');
    if (ping && !ping.classList.contains('is-busy')) ping.disabled = !m.ready || pinging;
  }

  function localUrl() {
    return /^https?:\/\/(localhost|127\.|0\.0\.0\.0|10\.|192\.168\.|172\.(1[6-9]|2\d|3[01])\.)/.test(settings().public_url || '');
  }

  function drawGoLive() {
    var live = modeData('live'), acct = live.account || {}, s = settings(), t = PZ.data.telemetry || {};
    var tested = (PZ.data.orders || []).some(function (o) {
      return o.mode === 'test' && ['trial', 'active', 'canceling', 'past_due'].indexOf(o.state) >= 0;
    });
    var items = [
      [tested, 'A test checkout went through (step 5)'],
      [!!(t.ping_got || t.last_at), 'Stripe’s events reach this site (step 5)'],
      [!!acct.charges_enabled, 'Your Stripe account is activated for payments', 'https://dashboard.stripe.com/account/onboarding'],
      [live.key_set && !live.check_error && !!(acct.id || acct.restricted), 'Live secret key saved and checked (step 1)'],
      [/^https:/.test(s.public_url || ''), 'Your site is on https (step 2)'],
      [!!live.ready, 'Set up run in live mode (step 4, with Live selected)'],
      [null, 'In Stripe, add your terms and privacy links (Settings › Public details) and turn on receipt and failed-payment emails', 'https://dashboard.stripe.com/settings/billing/automatic']
    ];
    el('pz-golive').innerHTML = items.map(function (it) {
      var cls = it[0] === null ? 'is-info' : it[0] ? 'is-done' : '';
      var mark = it[0] === null ? 'i' : it[0] ? '✓' : '';
      var text = it[2] ? '<a href="' + esc(it[2]) + '" target="_blank" rel="noopener">' + esc(it[1]) + ' ↗</a>' : esc(it[1]);
      return '<li class="' + cls + '"><i>' + mark + '</i>' + text + '</li>';
    }).join('');
    var ready = live.ready && acct.charges_enabled;
    if (PZ.data.live_now) light('live', 'green', 'Live and taking payments.');
    else if (ready) light('live', 'amber', 'Ready: switch to Live and turn Memberships on.');
    else if (live.key_set) light('live', 'amber', 'Getting there: see the list.');
    else light('live', '', 'Not started.');
  }

  function drawHealth() {
    var t = PZ.data.telemetry || {}, m = modeData();
    var rows = [
      ['Address', m.webhook_url ? '<code>' + esc(m.webhook_url) + '</code>' : '<span class="muted">not set up in ' + esc(mode()) + ' mode</span>'],
      ['Last event', t.last_at ? esc(t.last_type || '') + '<small>' + esc(ago(t.last_at)) + ' · ' + esc(t.last_mode || '') + '</small>'
        : '<span class="muted">none yet</span>'],
      ['Failures', t.failures ? '<span class="' + (failing() ? 'pz-bad-ink' : '') + '">' + num(t.failures) + '</span><small>last ' +
        esc(ago(t.fail_at)) + (t.fail_why ? ': ' + esc(t.fail_why) : '') + '</small>' : '<span class="pz-ok-ink">none</span>'],
      ['Test event', t.ping_got ? esc(((t.ping_ms || 0) / 1000).toFixed(1)) + ' s round trip<small>' + esc(ago(t.ping_got)) + '</small>'
        : t.ping_sent ? '<span class="muted">sent ' + esc(ago(t.ping_sent)) + ', no reply</span>' : '<span class="muted">not sent yet</span>'],
      ['Stripe API', '<code>' + esc(PZ.data.api_version || '') + '</code><small>pinned</small>']
    ];
    el('pz-health').innerHTML = rows.map(function (r) { return '<div><dt>' + r[0] + '</dt><dd>' + r[1] + '</dd></div>'; }).join('');
  }

  function drawOrders() {
    var orders = PZ.data.orders || [];
    var head = '<tr><th>Order</th><th>Status</th><th></th></tr>';
    var rows = orders.map(function (o) {
      var key = o.status === 'pending' || o.status === 'expired' ? o.status : o.state;
      var pill = STATE_PILL[key] || [o.status, 'grey'];
      var next = o.state === 'trial' ? 'trial ends ' + day(o.trial_end)
        : o.state === 'active' ? 'renews ' + day(o.period_end)
        : o.state === 'canceling' ? 'ends ' + day(o.period_end)
        : o.state === 'past_due' ? 'Stripe is retrying the card' : '';
      return '<tr><td><code class="pz-order" title="Click to copy" data-copy="' + esc(o.order_no) + '">' + esc(o.order_no) + '</code>' +
        (o.mode === 'test' ? ' <span class="pz-mode-tag is-test">test</span>' : '') +
        '<small>' + esc(o.family) + ' · ' + (o.plan === 'annual' ? 'Yearly ' : 'Monthly ') + esc(o.amount) + '</small></td>' +
        '<td><span class="pz-pill is-' + pill[1] + '">' + esc(pill[0]) + '</span>' +
        (next ? '<small>' + esc(next) + '</small>' : '') +
        '<small>' + esc(o.collected) + ' paid · ' + num(o.payments) + ' invoice' + (o.payments === 1 ? '' : 's') + '</small></td>' +
        '<td class="pz-out">' + (o.stripe ? '<a href="' + esc(o.stripe) + '" target="_blank" rel="noopener" title="Open in Stripe">Stripe ↗</a>' : '') + '</td></tr>';
    }).join('');
    el('pz-orders').innerHTML = head + (rows || '<tr><td colspan="3" class="muted pz-empty">No orders yet. ' +
      (modeData('test').ready ? 'Open a test checkout (step 5) to see one arrive.' : 'They appear here as families subscribe.') + '</td></tr>');
  }

  // ============================================================== editing
  function setDirty(on) {
    PZ.dirty = !!on;
    var bar = el('pz-savebar');
    if (bar) bar.classList.toggle('is-dirty', PZ.dirty);
    var label = el('pz-dirty');
    if (label) label.textContent = PZ.dirty ? 'Unsaved changes' : 'All changes saved';
    var save = el('pz-save');
    if (save) save.disabled = !PZ.dirty;
  }

  function collect() {
    var s = settings(), name = s.mode || 'test';
    var keys = { test_secret_key: val('pz-test-key'), live_secret_key: val('pz-live-key') };
    keys[name + '_webhook_secret'] = val('pz-m-whsec');
    keys[name + '_price_monthly'] = val('pz-m-monthly');
    keys[name + '_price_annual'] = val('pz-m-annual');
    keys[name + '_portal_id'] = val('pz-m-portal');
    var policy = document.querySelector('input[name="pz-policy"]:checked');
    return {
      public_url: val('pz-url').replace(/\/+$/, ''),
      monthly_price: val('pz-monthly'), annual_price: val('pz-annual'), trial_days: val('pz-trial'),
      currency: el('pz-currency').value || s.currency,
      trial_needs_card: el('pz-card').checked, promo_codes: el('pz-promo').checked,
      auto_tax: el('pz-tax').checked, terms_consent: el('pz-terms').checked,
      policy: policy ? policy.value : s.policy, order_prefix: val('pz-prefix'), keys: keys
    };
  }

  /* Saving everything on screen (plus ``extra``, such as the switch). */
  function save(extra, quiet) {
    var body = PZ.dirty ? collect() : {};
    Object.keys(extra || {}).forEach(function (k) { body[k] = extra[k]; });
    var s = settings();
    var widening = body.policy === 'all' && s.policy !== 'all' && (s.enabled || body.enabled) && PZ.data.families;
    var gate = widening ? Site.confirm('Ask every family for a membership?',
      'The ' + num(PZ.data.families) + ' families already here will be asked to choose a plan, and their kids’ games ' +
      'pause until they do. Families who already have a plan are not affected.', { confirm: 'Yes, every family', tone: 'red' })
      : Promise.resolve(true);
    return gate.then(function (ok) {
      if (!ok) return null;
      clearMarks();
      return request('/api/admin/payments/settings', body).then(function (res) {
        if (failed(res)) return null;
        setDirty(false);
        fill();
        if (!quiet) flash('ok', 'Saved.', res.notes);
        return res;
      });
    });
  }

  function saveFirst() {
    return PZ.dirty ? save(null, true).then(function (res) { return !!res; }) : Promise.resolve(true);
  }

  // ============================================================== actions
  function flipEnabled(button) {
    var s = settings(), want = !s.enabled, live = mode() === 'live';
    var ask = want
      ? Site.confirm(live ? 'Start taking real payments?' : 'Switch memberships on in test mode?',
        (s.policy === 'all' ? 'Every family' : 'Each family that signs up from now on') + ' will choose a plan' +
        (live ? ' and pay with a real card' : ' and check out with Stripe’s test cards (nobody is charged)') + '. ' +
        (PZ.data.settings.trial_days ? 'The ' + PZ.data.settings.trial_days + '-day free trial comes first.' : ''),
        { confirm: live ? 'Go live' : 'Switch on', tone: live ? 'red' : 'green' })
      : Site.confirm('Switch memberships off?', 'The site goes back to free for everyone straight away. ' +
        'Memberships people already have keep renewing in Stripe: cancel them there if you are stopping for good.',
        { confirm: 'Switch off', danger: true, tone: 'red' });
    ask.then(function (ok) {
      if (!ok) return;
      busy(button, function () {
        return save({ enabled: want }, true).then(function (res) {
          if (res) flash('ok', want ? (live ? 'Memberships are live.' : 'Memberships are on in test mode.') : 'Memberships are off. The site is free for everyone.');
        });
      });
    });
  }

  function switchMode(button, target) {
    var s = settings();
    if (target === s.mode) return;
    var ask = Promise.resolve(true);
    if (s.enabled && target === 'live') {
      ask = Site.confirm('Switch to live mode?', 'Memberships are on, so parents will pay with real cards from now on.',
        { confirm: 'Go live', tone: 'red' });
    } else if (s.enabled && target === 'test') {
      ask = Site.confirm('Switch to test mode while memberships are on?',
        'In test mode the site only sees test memberships, so families paying in live mode would be asked to choose a plan ' +
        'again. To test, switch memberships off first.', { confirm: 'Switch anyway', danger: true, tone: 'red' });
    }
    ask.then(function (ok) {
      if (!ok) return;
      busy(button, function () {
        return save({ mode: target }, true).then(function (res) {
          if (res) flash('info', target === 'live' ? 'Live mode: steps 1–5 now show your live Stripe account.'
            : 'Test mode: nothing here charges a real card.');
        });
      });
    });
  }

  function check(button) {
    var target = button.getAttribute('data-mode') || mode();
    busy(button, function () {
      return saveFirst().then(function (ok) {
        if (!ok) return;
        return request('/api/admin/payments/check', { mode: target }).then(function (res) {
          if (failed(res)) return;
          PZ.checked[target] = res.checked;
          draw(res);
          var c = res.checked || {}, acct = c.account || {};
          if (c.error) { flash('bad', 'Stripe refused the ' + target + ' key: ' + c.error); return; }
          var objects = c.objects || {}, gone = Object.keys(objects).filter(function (k) { return objects[k] !== 'ok'; });
          flash(gone.length ? 'warn' : 'ok', '✓ The ' + target + ' key works' +
            (acct.name ? ' (' + esc(acct.name) + ')' : '') + '.' +
            (gone.length ? ' But ' + esc(gone.join(', ')) + ' ' + (gone.length === 1 ? 'is' : 'are') +
              ' missing in Stripe: run Set up again.' : ''));
        });
      });
    });
  }

  function setup(button) {
    var target = mode();
    busy(button, function () {
      return saveFirst().then(function (ok) {
        if (!ok) return;
        return request('/api/admin/payments/setup', { mode: target }).then(function (res) {
          if (failed(res)) return;
          PZ.checked[target] = null;
          draw(res);
          var m = modeData(target);
          flash(m.ready ? 'ok' : 'warn', m.ready
            ? '✓ Stripe is set up in ' + target + ' mode. Next: send a test event (step 5).'
            : 'Done, but ' + target + ' mode still needs ' + esc((m.missing || []).join(', ')) + '.', res.steps);
        });
      });
    }, 'Setting up…');
  }

  function ping(button) {
    var target = mode();
    busy(button, function () {
      return saveFirst().then(function (ok) {
        if (!ok) return;
        PZ.pingUntil = now() + 30;
        return request('/api/admin/payments/ping', { mode: target }).then(function (res) {
          if (failed(res)) { PZ.pingUntil = 0; drawTest(); return; }
          drawTest();
          pollPing();
        }, function (err) { PZ.pingUntil = 0; throw err; });
      });
    });
  }

  function pollPing() {
    clearTimeout(PZ.pingTimer);
    PZ.pingTimer = setTimeout(function () {
      request('/api/admin/payments').then(function (res) {
        var t = res.telemetry || {};
        if (t.ping_got || now() >= PZ.pingUntil || (t.fail_at && t.fail_at >= t.ping_sent)) {
          PZ.pingUntil = 0;
          draw(res);
          if (t.ping_got) Site.toast('Stripe reached this site.', 'info');
          return;
        }
        pollPing();
      }, function () { PZ.pingUntil = 0; });
    }, 1500);
  }

  function testCheckout(button) {
    // the window opens now, inside the click, so no popup blocker gets a say
    var win = window.open('', '_blank');
    if (win) {
      try { win.opener = null; } catch (e) {}
      win.document.write('<p style="font:14px sans-serif;padding:20px">Opening Stripe’s test checkout…</p>');
    }
    busy(button, function () {
      return saveFirst().then(function (ok) {
        if (!ok) { if (win) win.close(); return; }
        return request('/api/admin/payments/test-checkout', { plan: el('pz-test-plan').value }).then(function (res) {
          if (failed(res) || !res.checkout_url) { if (win) win.close(); return; }
          if (win) win.location.href = res.checkout_url;
          else window.location.href = res.checkout_url;
          flash('info', 'Test checkout <b>' + esc(res.order_no) + '</b> is open in a new tab. Pay with <code>4242 4242 4242 4242</code>; ' +
            'the order shows up under Recent orders as soon as Stripe confirms it.');
          watchOrders(90);
        });
      }).catch(function (err) { if (win) win.close(); throw err; });
    });
  }

  /* Check back often for a little while, e.g. after a test checkout. */
  function watchOrders(seconds) {
    PZ.watchUntil = now() + seconds;
    schedule(2000);
  }

  function sync(button) {
    busy(button, function () {
      return request('/api/admin/payments/sync', {}).then(function (res) {
        if (failed(res)) return;
        var r = res.synced || {};
        flash(r.failed && r.failed.length ? 'warn' : 'ok', 'Synced ' + num(r.synced) + ' membership' +
          (r.synced === 1 ? '' : 's') + ' with Stripe.', r.failed);
      });
    });
  }

  function clearKey(button) {
    var field = button.getAttribute('data-field') || '';
    var name = field.split('.')[0];
    Site.confirm('Remove the ' + name + ' secret key?', 'This site stops talking to Stripe in ' + name +
      ' mode until a new key is saved. Nothing in Stripe is changed.', { confirm: 'Remove', danger: true, tone: 'red' })
      .then(function (ok) {
        if (!ok) return;
        busy(null, function () {
          return request('/api/admin/payments/settings', { clear: [field] }).then(function (res) {
            if (failed(res)) return;
            PZ.checked[name] = null;
            flash('ok', 'The ' + esc(name) + ' key is removed.');
          });
        });
      });
  }

  function useRecommended() {
    var rec = PZ.data.recommended || {};
    el('pz-monthly').value = rec.monthly_price;
    el('pz-annual').value = rec.annual_price;
    el('pz-trial').value = rec.trial_days;
    el('pz-currency').value = rec.currency;
    el('pz-card').checked = !!rec.trial_needs_card;
    el('pz-promo').checked = !!rec.promo_codes;
    setDirty(true);
    preview();
  }

  // ============================================================ refreshing
  function visible() {
    var panel = document.querySelector('[data-admin-panel="payments"]');
    return panel && !panel.classList.contains('hidden') && !document.hidden;
  }

  function schedule(ms) {
    clearTimeout(PZ.timer);
    PZ.timer = setTimeout(tick, ms);
  }

  function tick() {
    if (!visible()) { schedule(5000); return; }
    var fast = PZ.watchUntil && now() < PZ.watchUntil;
    if (PZ.busy || PZ.pingUntil) { schedule(fast ? 2000 : 10000); return; }
    load().then(function () { schedule(fast ? 2000 : 15000); });
  }

  // ================================================================ wiring
  function bindOnce() {
    var root = el('pz');
    root.addEventListener('input', function (event) {
      var target = event.target;
      if (!target.hasAttribute('data-pz-field') || !PZ.data) return;
      target.classList.remove('pz-bad');
      setDirty(true);
      preview();
      if (target.id === 'pz-url') drawUrl();
    });
    root.addEventListener('change', function (event) {
      if (!event.target.hasAttribute('data-pz-field') || !PZ.data) return;
      setDirty(true);
      preview();
    });
    root.addEventListener('click', function (event) {
      var x = event.target.closest('.pz-flash-x');
      if (x) { flash(); return; }
      var copy = event.target.closest('[data-copy]');
      if (copy) {
        var text = copy.getAttribute('data-copy');
        if (navigator.clipboard && navigator.clipboard.writeText) {
          navigator.clipboard.writeText(text).then(function () { Site.toast(text + ' copied', 'info'); }, function () {});
        }
        return;
      }
      var modeButton = event.target.closest('[data-pz-mode]');
      if (modeButton) { switchMode(modeButton, modeButton.getAttribute('data-pz-mode')); return; }
      var act = event.target.closest('[data-pz-act]');
      if (!act || act.disabled) return;
      var what = act.getAttribute('data-pz-act');
      if (what === 'check') check(act);
      else if (what === 'setup') setup(act);
      else if (what === 'ping') ping(act);
      else if (what === 'test-checkout') testCheckout(act);
      else if (what === 'sync') sync(act);
      else if (what === 'clear') clearKey(act);
      else if (what === 'recommended') useRecommended();
    });
    el('pz-enabled').addEventListener('click', function () { flipEnabled(el('pz-enabled')); });
    el('pz-save').addEventListener('click', function () {
      var button = el('pz-save');
      busy(button, function () { return save(); });
    });
    el('pz-url-use').addEventListener('click', function () {
      el('pz-url').value = PZ.data.suggested_url || '';
      el('pz-url').classList.remove('pz-bad');
      setDirty(true);
      drawUrl();
    });
    // Enter in a text box saves, as it would in any form
    root.addEventListener('keydown', function (event) {
      if (event.key === 'Enter' && event.target.matches('input[data-pz-field]') && PZ.dirty) {
        event.preventDefault();
        el('pz-save').click();
      }
    });
    window.addEventListener('beforeunload', function (event) {
      if (!PZ.dirty) return;
      event.preventDefault();
      event.returnValue = '';
    });
  }

  function show() {
    if (!PZ.ready) {
      PZ.ready = true;
      bindOnce();
      setDirty(false);
    }
    load().then(function () {
      if (PZ.back) {
        PZ.back = false;
        flash('info', 'Back from Stripe’s test checkout. The order shows up under Recent orders as soon as Stripe’s ' +
          'webhook arrives (usually a few seconds).');
        watchOrders(60);
      } else {
        schedule(15000);
      }
    });
  }

  document.addEventListener('DOMContentLoaded', function () {
    var tab = document.querySelector('[data-admin-tab="payments"]');
    if (!tab || !el('pz')) return;
    tab.addEventListener('click', function () { setTimeout(show, 0); });
    var params = new URLSearchParams(window.location.search);
    if (params.get('payments') === 'done') {
      PZ.back = true;
      params.delete('payments');
      var query = params.toString();
      history.replaceState(null, '', window.location.pathname + (query ? '?' + query : '') + '#payments');
    }
    if (window.location.hash === '#payments') tab.click();
  });
})();
