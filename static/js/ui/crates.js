/* BLOCKHAVEN -- crates and keys.

   Everything the site does with a crate lives here, so the market and the
   inventory share one of each:

     Crates.showContents(series)   what is inside and the odds of each thing
     Crates.open(options)          the opening: crate, key, lock, lid, reel,
                                   reveal -- themed per series
     Crates.buy(button)            buying a key, a crate or a bundle, with the
                                   coin shower into the wallet

   The outcome is decided on the server the moment the key turns (the request
   goes out as the stage opens); everything on screen is the show around a
   result that is already fixed.  The reel is built by the server around the
   winner, so the strip you watch is the strip it really stopped on. */
(function (global) {
  'use strict';

  var Crates = {};
  var TAU = Math.PI * 2;

  function esc(text) { return global.Site ? Site.escape(text) : String(text); }
  function num(n) { return (parseInt(n, 10) || 0).toLocaleString(); }
  function clamp(v, a, b) { return Math.max(a, Math.min(b, v)); }
  function lerp(a, b, t) { return a + (b - a) * t; }
  function easeOut(t) { return 1 - Math.pow(1 - t, 3); }
  function easeInOut(t) { return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; }
  function easeOutBack(t) { var c = 1.7; return 1 + (c + 1) * Math.pow(t - 1, 3) + c * Math.pow(t - 1, 2); }
  function reduced() {
    return global.matchMedia && global.matchMedia('(prefers-reduced-motion: reduce)').matches;
  }
  /* The modern interface (the "M", static/js/ui/modern.js): a few additive
     touches to the show and the wallet, never in the classic look. */
  function modern() { return document.documentElement.getAttribute('data-ui') === 'modern'; }

  var GRADE_COLORS = { common: '#9fb0c2', uncommon: '#4fc46e', rare: '#3d8bfd',
                       legendary: '#f2a93b', mythic: '#ff4d6d', unusual: '#b26bff' };
  var GRADE_LABELS = { common: 'Common', uncommon: 'Uncommon', rare: 'Rare',
                       legendary: 'Legendary', mythic: 'Mythic', unusual: 'Unusual' };
  var WEARABLE = { hat: 1, hair: 1, face: 1, shirt: 1, pants: 1, belt: 1, back: 1 };

  // ================================================================= sound
  /* Every sound is synthesised -- the platform ships without audio files --
     and the whole lot can be muted from the stage (remembered per browser). */
  var Sfx = { ctx: null, master: null };

  Sfx.muted = function () {
    try { return localStorage.getItem('blockhaven.crates.mute') === '1'; } catch (e) { return false; }
  };
  Sfx.setMuted = function (on) {
    try { localStorage.setItem('blockhaven.crates.mute', on ? '1' : '0'); } catch (e) {}
    if (Sfx.master) Sfx.master.gain.value = on ? 0 : 0.42;
  };
  Sfx.init = function () {
    if (Sfx.ctx) {
      if (Sfx.ctx.state === 'suspended') Sfx.ctx.resume();
      return Sfx.ctx;
    }
    var AC = global.AudioContext || global.webkitAudioContext;
    if (!AC) return null;
    try {
      Sfx.ctx = new AC();
      Sfx.master = Sfx.ctx.createGain();
      Sfx.master.gain.value = Sfx.muted() ? 0 : 0.42;
      Sfx.master.connect(Sfx.ctx.destination);
    } catch (e) { Sfx.ctx = null; }
    return Sfx.ctx;
  };
  Sfx.tone = function (freq, dur, opts) {
    var ctx = Sfx.ctx; if (!ctx) return;
    opts = opts || {};
    var t0 = ctx.currentTime + (opts.delay || 0);
    var osc = ctx.createOscillator(), gain = ctx.createGain();
    osc.type = opts.type || 'sine';
    osc.frequency.setValueAtTime(freq, t0);
    if (opts.to) osc.frequency.exponentialRampToValueAtTime(Math.max(20, opts.to), t0 + dur);
    if (opts.vibrato) {
      var lfo = ctx.createOscillator(), depth = ctx.createGain();
      lfo.frequency.value = opts.vibrato; depth.gain.value = freq * 0.03;
      lfo.connect(depth); depth.connect(osc.frequency); lfo.start(t0); lfo.stop(t0 + dur);
    }
    var vol = opts.vol === undefined ? 0.3 : opts.vol;
    gain.gain.setValueAtTime(0.0001, t0);
    gain.gain.exponentialRampToValueAtTime(vol, t0 + (opts.attack || 0.01));
    gain.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
    osc.connect(gain); gain.connect(Sfx.master);
    osc.start(t0); osc.stop(t0 + dur + 0.05);
  };
  Sfx.noise = function (dur, opts) {
    var ctx = Sfx.ctx; if (!ctx) return;
    opts = opts || {};
    var t0 = ctx.currentTime + (opts.delay || 0);
    var len = Math.max(1, Math.floor(ctx.sampleRate * dur));
    var buffer = ctx.createBuffer(1, len, ctx.sampleRate);
    var data = buffer.getChannelData(0);
    for (var i = 0; i < len; i++) data[i] = Math.random() * 2 - 1;
    var src = ctx.createBufferSource(); src.buffer = buffer;
    var filter = ctx.createBiquadFilter();
    filter.type = opts.filter || 'bandpass';
    filter.frequency.setValueAtTime(opts.freq || 1200, t0);
    if (opts.to) filter.frequency.exponentialRampToValueAtTime(opts.to, t0 + dur);
    filter.Q.value = opts.q || 1.2;
    var gain = ctx.createGain();
    var vol = opts.vol === undefined ? 0.3 : opts.vol;
    gain.gain.setValueAtTime(0.0001, t0);
    gain.gain.exponentialRampToValueAtTime(vol, t0 + (opts.attack || 0.01));
    gain.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
    src.connect(filter); filter.connect(gain); gain.connect(Sfx.master);
    src.start(t0); src.stop(t0 + dur + 0.05);
  };
  Sfx.play = function (name, opts) {
    if (!Sfx.ctx) return;
    opts = opts || {};
    var spooky = opts.theme === 'halloween';
    switch (name) {
      case 'drop':
        Sfx.tone(140, 0.35, { type: 'sine', to: 60, vol: 0.5 });
        Sfx.noise(0.18, { freq: 400, vol: 0.25, filter: 'lowpass' });
        break;
      case 'whoosh':
        Sfx.noise(0.6, { freq: 300, to: 2600, q: 0.8, vol: 0.22, attack: 0.25 });
        Sfx.tone(spooky ? 880 : 1320, 0.5, { type: 'triangle', vol: 0.06, delay: 0.45 });
        break;
      case 'insert':
        Sfx.noise(0.08, { freq: 3200, q: 3, vol: 0.25 });
        Sfx.tone(520, 0.12, { type: 'square', vol: 0.05 });
        break;
      case 'turn':
        Sfx.noise(0.07, { freq: 2200, q: 4, vol: 0.35 });
        Sfx.noise(0.09, { freq: 900, q: 3, vol: 0.4, delay: 0.12 });
        Sfx.tone(spooky ? 98 : 130, 0.4, { type: 'sine', vol: 0.4, delay: 0.12 });
        break;
      case 'rattle':
        for (var r = 0; r < 6; r++) {
          Sfx.noise(0.05, { freq: 600 + Math.random() * 900, q: 2, vol: 0.18 + r * 0.03,
                            delay: r * (0.16 - r * 0.012) });
        }
        if (spooky) Sfx.tone(330, 1.0, { type: 'sine', to: 220, vol: 0.1, vibrato: 6, attack: 0.3 });
        break;
      case 'open':
        Sfx.tone(spooky ? 70 : 90, 0.9, { type: 'sine', to: 38, vol: 0.6 });
        Sfx.noise(0.7, { freq: 2400, to: 300, q: 0.6, vol: 0.35, filter: 'lowpass' });
        Sfx.tone(spooky ? 523 : 784, 0.9, { type: 'triangle', vol: 0.1, delay: 0.05 });
        if (spooky) Sfx.tone(392, 1.6, { type: 'sine', to: 196, vol: 0.12, vibrato: 7, delay: 0.1 });
        break;
      case 'tick':
        Sfx.tone(opts.pitch || 1600, 0.035, { type: 'square', vol: 0.07, attack: 0.002 });
        break;
      case 'reveal':
        var chord = {
          common: [392, 494, 587], uncommon: [440, 554, 659], rare: [523, 659, 784],
          legendary: [587, 740, 880, 1175], mythic: [659, 831, 988, 1319],
          unusual: [523, 659, 784, 1047, 1319, 1568]
        }[opts.grade] || [440, 554, 659];
        chord.forEach(function (f, i) {
          Sfx.tone(f, 1.4, { type: i % 2 ? 'triangle' : 'sine', vol: 0.12,
                             delay: (opts.grade === 'unusual' || opts.grade === 'mythic') ? i * 0.07 : 0 });
        });
        if (opts.grade === 'unusual' || opts.grade === 'mythic' || opts.grade === 'legendary') {
          Sfx.noise(1.6, { freq: 6000, q: 0.5, vol: 0.06, attack: 0.4 });
        }
        break;
      case 'coin':
        Sfx.tone(1568, 0.12, { type: 'square', vol: 0.05 });
        Sfx.tone(2093, 0.2, { type: 'square', vol: 0.05, delay: 0.07 });
        break;
    }
  };
  Crates.sfx = Sfx;

  // ========================================================= the catalogue
  function catalogue() {
    return global.Thumbs ? Thumbs.loadCatalog() : Promise.resolve({});
  }
  function itemOf(id) { return (global.Thumbs && Thumbs.catalog && Thumbs.catalog[id]) || null; }

  // ============================================================== contents
  var contentsCache = {};

  /* modern: what the "Inside the crate" dialog's button buys when you can't
     open one yet -- the missing key or crate (then it opens), or the
     series' own pair from the page (then it opens), or else a crate.  A
     button made here stands in for one on the page; ``from`` is where its
     coins fly from. */
  function standIn(attrs, from) {
    var b = document.createElement('button');
    Object.keys(attrs).forEach(function (k) { b.dataset[k] = attrs[k]; });
    b._from = from || null;
    return b;
  }
  function buyPlan(series, held, from) {
    var info = (global.CRATE_SERIES || {})[series];
    if (!info) return null;
    if (held.crates > 0 && !held.keys) {
      return { label: 'Get a key & unbox · ' + num(info.key_price), thenOpen: true,
               button: standIn({ buy: info.key, name: info.key_name, price: info.key_price, slot: 'key', stack: '0' }, from) };
    }
    if (held.keys > 0 && !held.crates) {
      return { label: 'Get a crate & unbox · ' + num(info.crate_price), thenOpen: true,
               button: standIn({ buy: info.crate, name: info.crate_name, price: info.crate_price, slot: 'crate', stack: '0' }, from) };
    }
    var pair = document.querySelector('#console[data-sid="' + series + '"] .vt-arcade.buy[data-offer]') ||
      document.querySelector('#ed-' + series + ' [data-offer][data-kit-crates="1"][data-kit-keys="1"]');
    if (pair) {
      return { label: 'Unbox now · ' + num(pair.dataset.price), thenOpen: true, button: pair };
    }
    return { label: 'Get a crate · ' + num(info.crate_price), thenOpen: false,
             button: standIn({ buy: info.crate, name: info.crate_name, price: info.crate_price, slot: 'crate', stack: '1' }, from) };
  }

  Crates.showContents = function (series) {
    var trigger = document.activeElement;
    var got = contentsCache[series]
      ? Promise.resolve(contentsCache[series])
      : Site.get('/api/crates/contents?series=' + encodeURIComponent(series)).then(function (res) {
        if (res.ok) contentsCache[series] = res;
        return res;
      });
    return got.then(function (res) {
      if (!res || !res.ok) { Site.toast((res && res.error) || 'Could not open that list.', 'bad'); return; }
      var s = res.series;
      var bar = res.grades.map(function (g) {
        return '<i style="flex:' + g.chance + ';background:' + g.color + '" title="' +
          esc(g.label) + ' ' + g.chance + '%"></i>';
      }).join('');
      var key = res.grades.map(function (g) {
        return '<span><b style="background:' + g.color + '"></b>' + esc(g.label) + ' ' + g.chance + '%</span>';
      }).join('');
      var tiles = res.items.map(function (it) {
        return '<div class="cc-item" style="--g:' + it.color + '">' +
          '<canvas class="item-thumb" width="140" height="140" data-item="' + esc(it.item_id) + '"></canvas>' +
          '<b>' + esc(it.name) + '</b>' +
          '<span>' + esc(it.grade_label) + ' &bull; ' + esc(it.slot_label) + '</span>' +
          '<em>' + it.chance.toFixed(it.chance < 1 ? 2 : 1) + '%</em>' +
          (it.unusual_capable ? '<i class="cc-star" title="Can come out Unusual">&#9733;</i>' : '') +
          '</div>';
      }).join('');
      var fx = res.effects.map(function (e) {
        return '<span class="pill purple">' + esc(e.name) + '</span>';
      }).join(' ');
      var held = (Crates.stash || {})[series] || { crates: 0, keys: 0 };
      // modern: the live event's "when the clock runs out" note lives here
      var honest = modern() && document.querySelector('#console[data-sid="' + series + '"] .vt-honest');
      var body =
        '<div class="cc theme-' + esc(s.theme) + '" style="--accent:' + s.colors.accent + '">' +
        '<div class="cc-head"><canvas class="item-thumb" width="180" height="180" data-item="' +
        esc(s.crate) + '"></canvas><div><small>Series #' + s.number + '</small>' +
        '<h3>' + esc(s.name) + '</h3><p>' + esc(s.tagline) + '</p>' +
        '<p class="tiny">Opens with a <b>' + esc(s.key_name) + '</b>.</p></div></div>' +
        '<div class="mk-oddsbar big">' + bar + '</div><div class="mk-oddskey">' + key + '</div>' +
        '<div class="cc-grid">' + tiles + '</div>' +
        '<div class="cc-unusual"><b>&#9733; ' + res.unusual_chance + '% Unusual</b> &mdash; any hat out of ' +
        'this crate can come with a permanent effect. One of these:<div>' + fx + '</div></div>' +
        (honest ? '<p class="cc-note">' + esc(honest.textContent.trim()) + '</p>' : '') +
        '</div>';
      var canOpen = held.crates > 0 && held.keys > 0;
      // modern: wanting one is the moment, so the dialog offers a way to get
      // one (and open it) when you can't open one yet
      var plan = modern() && !canOpen && global.BH && BH.user ? buyPlan(series, held, trigger) : null;
      var narrow = modern() && global.matchMedia && global.matchMedia('(max-width: 600px)').matches;
      return Site.dialog({
        title: 'Inside the ' + s.name, tone: 'purple', bodyHtml: body, centered: !narrow,
        confirm: canOpen ? 'Open one now' : (plan ? plan.label : 'Close'),
        cancel: canOpen ? 'Later' : (plan ? 'Not now' : null)
      }).then(function (yes) {
        if (yes && canOpen) Crates.open({ series: series });
        else if (yes && plan) {
          var bought = Crates.buy(plan.button);
          if (plan.thenOpen && bought && bought.then) {
            bought.then(function (r) {
              if (r && r.ok) setTimeout(function () { Crates.open({ series: series }); }, reduced() ? 0 : 650);
            });
          }
        }
      });
    });
  };

  // ================================================================ buying
  function coinShower(from) {
    // (a stand-in button from the "Inside" dialog throws from its opener)
    if (from && !from.isConnected && from._from) from = from._from;
    var wallet = document.getElementById('mk-wallet') || document.getElementById('wallet-amount');
    if (modern()) {
      var seen = [document.getElementById('mk-wallet'), document.getElementById('wallet-amount')].filter(function (el) {
        return el && el.offsetParent && el.getBoundingClientRect().bottom > 0;
      })[0];
      if (seen) wallet = seen;
    }
    if (!from || !wallet || reduced()) return;
    var a = from.getBoundingClientRect(), b = wallet.getBoundingClientRect();
    for (var i = 0; i < 9; i++) {
      (function (i) {
        var coin = document.createElement('span');
        coin.className = 'flying-coin';
        coin.style.left = (a.left + a.width / 2) + 'px';
        coin.style.top = (a.top + a.height / 2) + 'px';
        document.body.appendChild(coin);
        var dx = b.left + b.width / 2 - (a.left + a.width / 2);
        var dy = b.top + b.height / 2 - (a.top + a.height / 2);
        var arc = -80 - Math.random() * 90;
        var start = performance.now() + i * 45;
        function step(now) {
          var t = clamp((now - start) / 620, 0, 1);
          var e = easeInOut(t);
          coin.style.transform = 'translate(' + (dx * e + (Math.random() - 0.5) * 2) + 'px,' +
            (dy * e + arc * Math.sin(Math.PI * t)) + 'px) rotate(' + (t * 720) + 'deg) scale(' +
            (1 - t * 0.4) + ')';
          coin.style.opacity = t > 0.92 ? String(1 - (t - 0.92) / 0.08) : '1';
          if (t < 1) requestAnimationFrame(step);
          else coin.remove();
        }
        requestAnimationFrame(step);
      })(i);
    }
    setTimeout(function () {
      wallet.classList.remove('bump'); void wallet.offsetWidth; wallet.classList.add('bump');
    }, 600);
  }
  Crates.coinShower = coinShower;

  function countTo(node, target) {
    if (!node) return;
    var from = parseInt(String(node.textContent).replace(/[^0-9]/g, ''), 10) || 0;
    var start = performance.now();
    function step(now) {
      var t = clamp((now - start) / 700, 0, 1);
      node.textContent = num(Math.round(lerp(from, target, easeOut(t))));
      if (t < 1) requestAnimationFrame(step);
    }
    requestAnimationFrame(step);
  }

  /* Other pages can borrow a sound: the inventory turns its key with it. */
  Crates.sfx = function (name, opts) { Sfx.init(); Sfx.play(name, opts || {}); };

  Crates.setBalance = function (balance) {
    var siteWallet = document.getElementById('wallet-amount');
    if (modern() && siteWallet) siteWallet.textContent = num(balance);
    else countTo(siteWallet, balance);
    countTo(document.getElementById('mk-wallet'), balance);
    countTo(document.getElementById('wallet-big'), balance);
    if (global.BH && BH.user) BH.user.credits = balance;
  };

  Crates.setStash = function (stash) {
    if (!stash) return;
    Crates.stash = stash;
    Object.keys(stash).forEach(function (series) {
      var row = document.querySelector('.mk-stash-row[data-series="' + series + '"]');
      if (!row) return;
      var held = stash[series];
      ['crates', 'keys'].forEach(function (k) {
        var n = row.querySelector('[data-count="' + k + '"]');
        if (n && n.textContent !== String(held[k])) {
          n.textContent = held[k];
          n.classList.remove('pop'); void n.offsetWidth; n.classList.add('pop');
        }
      });
      var open = row.querySelector('[data-open-series]');
      if (open) open.classList.toggle('hidden', !(held.crates > 0 && held.keys > 0));
    });
    document.dispatchEvent(new CustomEvent('crates:stash', { detail: stash }));
  };

  /* Buy what a button describes: a key or crate (with a quantity), any other
     item, or a bundle.  Confirms in the site's own dialog with a live,
     turning preview of the thing, then rains coins into the wallet. */
  Crates.buy = function (button) {
    var itemId = button.dataset.buy, offer = button.dataset.offer;
    var price = parseInt(button.dataset.price, 10) || 0;
    var stack = button.dataset.stack === '1';
    var qty = 1;
    // a quantity box beside the button (scoped to its card when it has one);
    // with none, a stackable buy asks "how many?" inside the dialog itself
    var scope = button.closest('[data-qty-scope]');
    var qtyBox = itemId && (scope || document).querySelector('[data-qty-for="' + itemId + '"] input');
    if (stack && qtyBox) qty = clamp(parseInt(qtyBox.value, 10) || 1, 1, 10);
    var ask = stack && !qtyBox && !offer;
    var name = button.dataset.name || 'this';
    var balance = (global.BH && BH.user && BH.user.credits) || 0;
    var wallet = document.getElementById('wallet-amount');
    if (wallet) balance = parseInt(wallet.textContent.replace(/[^0-9]/g, ''), 10) || balance;
    var host = button.closest('.mk-offer, [data-offer-host]');
    var art = host && host.querySelector('canvas[data-item]');
    var preview = itemId || button.dataset.preview || (art && art.dataset.item) || '';
    /* modern: a bundle says what is in it and what happens next (and an
       "Unbox now" stays "Unbox" all the way to its button); short of
       Noogets, the sheet's button says so and offers what you can get;
       on a phone the sheet rises from the bottom like every other one */
    var M = modern();
    var kitLine = '', opensNow = !!button.dataset.thenOpen;
    var info = (global.CRATE_SERIES || {})[button.dataset.series] || {};
    if (M && offer) {
      var nc = parseInt(button.dataset.kitCrates, 10) || 0, nk = parseInt(button.dataset.kitKeys, 10) || 0;
      if (nc && nk && info.crate_name) {
        kitLine = (nc > 1 ? nc + ' &times; ' : '1 ') + esc(info.crate_name) + ' + ' +
          (nk > 1 ? nk + ' &times; ' : '1 ') + esc(info.key_name) + ' &middot; ' +
          (opensNow ? 'opens right away' : (nc > 1 ? 'they wait' : 'it waits') + ' on your Key Ring');
      }
    }
    function math(q) {
      var total = price * q;
      return '<span>Price</span><span><span class="coin"></span> ' + num(total) + '</span>' +
        '<span>Your Noogets</span><span>' + num(balance) + '</span>' +
        '<span>After</span><span class="' + (balance < total ? 'short' : '') + '">' +
        num(balance - total) + '</span>';
    }
    function short(q) { return Math.max(0, price * q - balance); }
    var counter = ask
      ? '<div class="buy-count" role="group" aria-label="How many"><span>How many?</span>' +
        '<button type="button" data-q="-1" aria-label="One fewer">&#9666;</button>' +
        '<output aria-live="polite">1</output>' +
        '<button type="button" data-q="1" aria-label="One more">&#9656;</button>' +
        '<span class="buy-presets"><button type="button" data-q-set="1" aria-pressed="true">&times;1</button>' +
        '<button type="button" data-q-set="3">&times;3</button><button type="button" data-q-set="5">&times;5</button>' +
        '<button type="button" data-q-set="10">&times;10</button></span></div>'
      : (qty > 1 ? '<span class="buy-qty">&times; ' + qty + '</span>' : '');
    var body =
      '<div class="buy-sheet">' +
      '<div class="buy-art"><canvas id="buy-spin" width="300" height="300"></canvas></div>' +
      '<div class="buy-info"><b>' + esc(name) + '</b>' +
      (kitLine ? '<p class="buy-kit">' + kitLine + '</p>' : '') + counter +
      '<div class="buy-math">' + math(qty) + '</div>' +
      '<p class="tiny buy-short" style="color:var(--bad-ink)"' + (short(qty) ? '' : ' hidden') +
        '>You are <span>' + num(short(qty)) + '</span> Noogets short.</p>' +
      (M ? '<div class="buy-alt" hidden><button type="button" class="btn small" data-q-fit></button>' +
        '<a class="buy-earn" href="/inventory">Sell something back for 40%</a></div>' : '') +
      (button.dataset.slot === 'crate' ? '<p class="tiny muted">Crates need a matching key to open.</p>' : '') +
      (button.dataset.slot === 'key' ? '<p class="tiny muted">One key opens one crate, then it is used up.</p>' : '') +
      '</div></div>';
    var spin = null, stopKeys = null;
    function confirmLabel(q) {
      if (M) return balance < price * q ? 'Not enough Noogets' : (opensNow ? 'Unbox' : 'Buy') + ' · ' + num(price * q);
      return balance < price * q ? 'Try anyway' : 'Buy · ' + num(price * q);
    }
    var narrow = global.matchMedia && global.matchMedia('(max-width: 600px)').matches;
    var dialog = Site.dialog({
      title: M && offer && opensNow && info.crate_name ? 'Unbox the ' + info.crate_name + '?'
        : (M && offer ? 'Get ' + name + '?' : (offer ? 'Take the ' : 'Get the ') + name + '?'),
      tone: 'gold', bodyHtml: body, confirm: confirmLabel(qty),
      cancel: 'Back', centered: !(M && narrow),
      onClose: function () {
        if (spin && global.Thumbs) Thumbs.stopLive(spin);
        if (stopKeys) stopKeys();
      }
    });
    /* modern: the sheet's button can't be pressed while you are short; the
       most you can afford is offered instead (stackables), with the one
       honest way to more Noogets (selling something back) */
    function sheetDlg() {
      var all = document.querySelectorAll('.modal-scrim:not(.m-closing) .buy-sheet');
      var last = all[all.length - 1];
      return last ? last.closest('[role="dialog"]') : null;
    }
    function dlgPart(sel) { var d = sheetDlg(); return d ? d.querySelector(sel) : null; }
    function fit(q) {
      var ok = dlgPart('[data-modal="ok"]');
      var alt = dlgPart('.buy-alt');
      if (!M || !ok) return;
      var lack = short(q) > 0;
      ok.disabled = lack;
      ok.classList.toggle('buy-off', lack);
      if (!alt) return;
      var most = price > 0 ? Math.min(10, Math.floor(balance / price)) : 0;
      var fitBtn = alt.querySelector('[data-q-fit]');
      alt.hidden = !lack;
      fitBtn.hidden = !(lack && ask && most >= 1);
      fitBtn.textContent = most === 1 ? 'Get 1 instead' : 'Get ' + most + ' instead';
      fitBtn.dataset.qFit = String(most);
    }
    setTimeout(function () {
      spin = document.getElementById('buy-spin');
      if (spin && preview && global.Thumbs) Thumbs.animateItem(spin, preview, '', { spin: 0.9 });
      fit(qty);
      var alt = M && dlgPart('.buy-alt');
      var ok0 = dlgPart('[data-modal="ok"]');
      if (alt && ok0 && ok0.disabled) {
        // the keyboard starts somewhere useful when the buy button can't be pressed
        var first = alt.querySelector('[data-q-fit]:not([hidden])') || dlgPart('[data-modal="cancel"]');
        if (first) focusSoft(first);
      }
      var box = ask && document.querySelector('.buy-count');
      if (!box) return;
      var sheet = box.closest('.buy-info');
      function set(q) {
        qty = clamp(q, 1, 10);
        box.querySelector('output').textContent = qty;
        sheet.querySelector('.buy-math').innerHTML = math(qty);
        var warn = sheet.querySelector('.buy-short');
        warn.hidden = !short(qty);
        warn.querySelector('span').textContent = num(short(qty));
        var dlg = box.closest('[role="dialog"]');
        var ok = dlg && dlg.querySelector('[data-modal="ok"]');
        if (ok) ok.textContent = confirmLabel(qty);
        fit(qty);
        box.querySelectorAll('[data-q-set]').forEach(function (b) {
          b.setAttribute('aria-pressed', String(parseInt(b.dataset.qSet, 10) === qty));
        });
      }
      if (alt) {
        alt.addEventListener('click', function (e) {
          var b = e.target.closest('[data-q-fit]');
          if (!b) return;
          set(parseInt(b.dataset.qFit, 10) || 1);
          var okNow = dlgPart('[data-modal="ok"]');
          if (okNow && !okNow.disabled) focusSoft(okNow);
        });
      }
      box.addEventListener('click', function (e) {
        var step = e.target.closest('[data-q]'), pick = e.target.closest('[data-q-set]');
        if (step) set(qty + parseInt(step.dataset.q, 10));
        if (pick) set(parseInt(pick.dataset.qSet, 10));
      });
      // Enter on a focused counter button presses it, not the dialog's OK
      box.addEventListener('keydown', function (e) { if (e.key === 'Enter') e.stopPropagation(); });
      function arrows(e) {
        if (e.key === 'ArrowLeft') { set(qty - 1); e.preventDefault(); }
        if (e.key === 'ArrowRight') { set(qty + 1); e.preventDefault(); }
      }
      document.addEventListener('keydown', arrows);
      stopKeys = function () { document.removeEventListener('keydown', arrows); };
    }, 30);
    return dialog.then(function (yes) {
      if (!yes) return null;
      Sfx.init();
      button.disabled = true;
      button.classList.add('busy');
      var request = offer
        ? Site.post('/api/market/bundle', { offer_id: offer })
        : Site.post('/api/market/buy', { item_id: itemId, qty: qty });
      return request.then(function (res) {
        button.disabled = false;
        button.classList.remove('busy');
        if (!res.ok) { Site.toast(res.error, 'bad'); return null; }
        Sfx.play('coin');
        coinShower(button);
        // modern: the button you bought with says so -- a check that blooms
        if (modern() && !reduced()) {
          button.classList.remove('st-bought'); void button.offsetWidth; button.classList.add('st-bought');
          setTimeout(function () { button.classList.remove('st-bought'); }, 1300);
        }
        Crates.setBalance(res.balance);
        if (res.stash) Crates.setStash(res.stash);
        if (res.owned !== undefined) {
          document.querySelectorAll('[data-owned="' + itemId + '"]').forEach(function (flag) {
            flag.classList.remove('hidden');
            flag.textContent = 'x' + res.owned;
            flag.classList.remove('pop'); void flag.offsetWidth; flag.classList.add('pop');
          });
        }
        document.dispatchEvent(new CustomEvent('crates:bought', { detail: {
          item: itemId || '', offer: offer || '', series: button.dataset.series || '',
          slot: button.dataset.slot || '', qty: offer ? 1 : qty, result: res } }));
        Site.toast((qty > 1 ? qty + ' x ' : '') + name + ' is yours!');
        return res;
      });
    });
  };

  // ============================================================ the stage
  /* Matrix helpers matching the renderer's euler order (R = Ry * Rx * Rz),
     column major, so a whole model can be turned, swung and shaken and still
     hand the renderer plain {p, s, r} parts. */
  function eulerMat(r) {
    r = r || [0, 0, 0];
    var cx = Math.cos(r[0]), sx = Math.sin(r[0]), cy = Math.cos(r[1]), sy = Math.sin(r[1]);
    var cz = Math.cos(r[2]), sz = Math.sin(r[2]);
    return [cy * cz + sy * sx * sz, cx * sz, -sy * cz + cy * sx * sz,
            -cy * sz + sy * sx * cz, cx * cz, sy * sz + cy * sx * cz,
            sy * cx, -sx, cy * cx];
  }
  function mul(a, b) {
    var o = new Array(9);
    for (var c = 0; c < 3; c++) {
      for (var r = 0; r < 3; r++) {
        o[c * 3 + r] = a[r] * b[c * 3] + a[3 + r] * b[c * 3 + 1] + a[6 + r] * b[c * 3 + 2];
      }
    }
    return o;
  }
  function apply(m, v) {
    return [m[0] * v[0] + m[3] * v[1] + m[6] * v[2],
            m[1] * v[0] + m[4] * v[1] + m[7] * v[2],
            m[2] * v[0] + m[5] * v[1] + m[8] * v[2]];
  }
  function toEuler(m) {
    var rx = Math.asin(clamp(-m[7], -1, 1));
    return [rx, Math.atan2(m[6], m[8]), Math.atan2(m[1], m[4])];
  }
  function rotX(a) { return eulerMat([a, 0, 0]); }

  /* Copy a model's parts through a transform: ``pre`` (optional) acts on the
     parts flagged ``lid`` about ``hinge`` first, then scale ``k``, rotation
     ``rot`` and translation ``at`` act on everything. */
  function transform(parts, at, rot, k, lidAngle, hinge, glow) {
    var R = eulerMat(rot);
    var L = lidAngle ? rotX(lidAngle) : null;
    var out = [];
    for (var i = 0; i < parts.length; i++) {
      var q = parts[i];
      var p = q.p, m = eulerMat(q.r);
      if (L && q.lid) {
        var rel = [p[0] - hinge[0], p[1] - hinge[1], p[2] - hinge[2]];
        var turned = apply(L, rel);
        p = [hinge[0] + turned[0], hinge[1] + turned[1], hinge[2] + turned[2]];
        m = mul(L, m);
      }
      var wp = apply(R, [p[0] * k, p[1] * k, p[2] * k]);
      var part = {
        t: q.t || 'box', p: [at[0] + wp[0], at[1] + wp[1], at[2] + wp[2]],
        s: [q.s[0] * k, q.s[1] * k, q.s[2] * k], c: q.c, r: toEuler(mul(R, m)),
        m: q.m, a: q.a, dw: q.dw, decSlot: q.decSlot
      };
      if (glow && q.m === 'neon' && !q.lid) part.a = glow;
      out.push(part);
    }
    return out;
  }

  function modelParts(item) {
    return ((item && item.data && item.data.parts) || []).map(function (q) {
      return { t: q.t, p: q.p, s: q.s, c: q.c, r: q.r, m: q.m, a: q.a, dw: q.dw, lid: q.lid,
               lock: q.lock, decSlot: q.decal ? Textures.decal(q.decal) : null };
    });
  }

  // the key's size on the stage (the crate's is 1.25)
  var KEY_SCALE = 0.95;

  /* Where the key's tip goes in: the crate's own ``keyhole`` when its model
     names one, otherwise the middle of the lock part's front face. */
  function keyholeOf(crateItem, parts) {
    var named = crateItem && crateItem.data && crateItem.data.keyhole;
    if (named && named.length === 3) return named.slice();
    for (var i = 0; i < parts.length; i++) {
      if (parts[i].lock) {
        var q = parts[i];
        return [q.p[0], q.p[1], q.p[2] + (q.s ? q.s[2] / 2 : 0)];
      }
    }
    return [0, 0.1, 0.62];
  }

  /* How far a key goes in: its ``shoulder``, the X (key lying along X, bit
     towards +X) where the blade meets the bow.  A key without one is
     measured: the blade is the long thin part along X, and its back end is
     the shoulder. */
  function shoulderOf(keyItem, parts) {
    var named = keyItem && keyItem.data && keyItem.data.shoulder;
    if (typeof named === 'number') return named;
    var best = null;
    for (var i = 0; i < parts.length; i++) {
      var q = parts[i];
      if (!q.s || !q.p) continue;
      var r = q.r || [0, 0, 0];
      var alongX = Math.abs(Math.abs(r[2]) - Math.PI / 2) < 0.2 ? q.s[1] : q.s[0];
      var thin = Math.min(q.s[0], q.s[1], q.s[2]);
      if (alongX > 0.6 && thin < 0.2 && (!best || alongX > best.len)) {
        best = { len: alongX, back: q.p[0] - alongX / 2 };
      }
    }
    return best ? best.back : -0.3;
  }

  /* The crate's bounds (lid left out), for the light inside it. */
  function bodyBounds(parts) {
    var lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9];
    for (var i = 0; i < parts.length; i++) {
      var q = parts[i];
      if (q.lid || !q.s || q.a === -1) continue;
      for (var a = 0; a < 3; a++) {
        lo[a] = Math.min(lo[a], q.p[a] - q.s[a] / 2);
        hi[a] = Math.max(hi[a], q.p[a] + q.s[a] / 2);
      }
    }
    if (lo[0] > hi[0]) return { lo: [-0.8, -0.5, -0.55], hi: [0.8, 0.5, 0.55] };
    return { lo: lo, hi: hi };
  }

  var THEMES = {
    classic: {
      sky: { top: '#2b1a0c', horizon: '#6a4320', sun: [0.3, 0.9, 0.5], clouds: 0, tint: '#ffd9a0' },
      ambient: '#8a6a48',
      burst: ['#fff3b0', '#ffd24a', '#ffae19', '#ffffff'],
      shapes: ['star', 'spark', 'star', 'ray'],
      pieces: [{ shape: 'star', colors: ['#fff3b0', '#ffd24a', '#ffae19'], blend: 'add' },
               { shape: 'spark', colors: ['#ffffff', '#ffe08a'], blend: 'add' },
               { shape: 'ray', colors: ['#fff6c9', '#ffd75e'], blend: 'add' }],
      seep: 'sunbeam', after: 'starstruck',
      beam: '#ffe9a8'
    },
    halloween: {
      sky: { top: '#0c0716', horizon: '#2b1640', sun: [0.2, 0.9, 0.6], clouds: 0, tint: '#b6a0ff' },
      ambient: '#6a5c96',
      burst: ['#6bff9a', '#c78bff', '#ff9a2e', '#ffffff'],
      shapes: ['ghost', 'bat', 'candycorn', 'wisp', 'pumpkin'],
      // each kind of thing that flies out keeps colours that make it what it
      // is: white ghosts, black bats, orange lanterns, green wisps
      pieces: [{ shape: 'ghost', colors: ['#ffffff', '#e9f4ff', '#c9e2ff'], blend: 'normal' },
               { shape: 'bat', colors: ['#3a2a55', '#1d1830', '#443a66'], blend: 'normal' },
               { shape: 'pumpkin', colors: ['#ffb347', '#ff8c1a', '#e8631a'], blend: 'normal' },
               { shape: 'candycorn', colors: ['#ffe08a', '#ffffff', '#ffb347'], blend: 'normal' },
               { shape: 'wisp', colors: ['#b8ffd2', '#6bff9a', '#2ea98a'], blend: 'add' }],
      seep: 'haunted_wisps', after: 'phantom_procession',
      beam: '#6bff9a'
    }
  };

  /* An event's opening show comes with its series (app/models/holidays,
     ``Event.opening``): its sky, light, what flies out, the effects that
     seep and linger, the beam, the backdrop art and the two titles.
     Anything it leaves out comes from the classic show. */
  function themeFrom(def) {
    var base = THEMES.classic, T = {};
    Object.keys(base).forEach(function (k) { T[k] = base[k]; });
    Object.keys(def || {}).forEach(function (k) { if (def[k] != null) T[k] = def[k]; });
    if (!def || !def.shapes) T.shapes = (T.pieces || []).map(function (p) { return p.shape; });
    return T;
  }

  /* modern: inline icons for the stage's own controls (no emoji, which every
     system draws differently), in currentColor */
  var ICONS = {
    sound: '<svg class="cs-ico" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9.5h3.5L12 5.6v12.8l-4.5-3.9H4z"/>' +
      '<path d="M15.6 9.2a4 4 0 0 1 0 5.6M18.2 6.6a7.6 7.6 0 0 1 0 10.8"/></svg>',
    muted: '<svg class="cs-ico" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9.5h3.5L12 5.6v12.8l-4.5-3.9H4z"/>' +
      '<path d="m16 9.6 4.8 4.8m0-4.8L16 14.4"/></svg>',
    skip: '<svg class="cs-ico" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 6.8v10.4L11.6 12zM12.6 6.8v10.4l6.6-5.2zM20 6.5v11"/></svg>',
    unlock: '<svg class="cs-ico" viewBox="0 0 24 24" aria-hidden="true"><rect x="5" y="11" width="14" height="9.5" rx="2.4"/>' +
      '<path d="M8.4 11V8.2a3.8 3.8 0 0 1 7.2-1.7M12 14.6v2.4"/></svg>'
  };
  // modern: a show already seen in this tab comes in at the key, not the drop
  var SEEN = 'blockhaven.crates.seen';
  function seenShow() { try { return sessionStorage.getItem(SEEN) === '1'; } catch (e) { return false; } }
  function markShow() { try { sessionStorage.setItem(SEEN, '1'); } catch (e) { /* private mode */ } }
  // modern: below this width/height the camera stands back (portrait screens)
  var PORTRAIT = 0.8;

  function Stage(options) {
    this.options = options;
    this.series = options.series;
    var def = options.themeDef;
    if (def && Object.keys(def).length) {
      this.T = themeFrom(def);
      // the backdrop family names the CSS art behind the stage
      this.theme = def.backdrop || options.theme || 'classic';
    } else {
      this.theme = THEMES[options.theme] ? options.theme : 'classic';
      this.T = THEMES[this.theme];
    }
    this.skipped = false;
    // modern: the camera leans in while the lock turns (cinema), and with
    // reduced motion the whole show simply arrives (fast); a second show in
    // the same tab starts at the key and rolls a shorter reel (quick)
    this.modern = modern();
    this.cinema = this.modern && !reduced();
    this.fast = this.modern && reduced();
    this.quick = this.cinema && seenShow();
    this.done = false;
    this.phase = 'intro';
    this.t = 0;
    this.build();
  }

  Stage.prototype.build = function () {
    var self = this;
    var root = document.createElement('div');
    root.className = 'cs-stage theme-' + this.theme;
    root.innerHTML =
      '<div class="cs-bg"><i class="cs-moon"></i><i class="cs-stars"></i><i class="cs-art a"></i><i class="cs-art b"></i>' +
      '<i class="cs-fog a"></i><i class="cs-fog b"></i><i class="cs-vignette"></i>' +
      '<span class="cs-bats"><b></b><b></b><b></b><b></b></span></div>' +
      '<canvas class="cs-gl"></canvas>' +
      '<div class="cs-title"><small></small><b></b></div>' +
      '<div class="cs-reel"><div class="cs-reel-window"><div class="cs-reel-track"></div></div>' +
      '<div class="cs-marker"><i></i></div></div>' +
      '<div class="cs-reveal"></div>' +
      '<div class="cs-flash"></div>' +
      '<div class="cs-tools"><button type="button" class="cs-mute" title="Sound"></button>' +
      '<button type="button" class="cs-skip">Skip &#9654;&#9654;</button></div>';
    // the sky's colours carry through to the backdrop behind the canvas
    var sky = this.T.sky || {};
    if (sky.top) root.style.setProperty('--cs-top', sky.top);
    if (sky.horizon) root.style.setProperty('--cs-mid', sky.horizon);
    if (this.T.beam) root.style.setProperty('--cs-glow', this.T.beam);
    document.body.appendChild(root);
    document.body.classList.add('cs-open');
    this.root = root;
    this.canvas = root.querySelector('.cs-gl');
    this.track = root.querySelector('.cs-reel-track');
    this.reelBox = root.querySelector('.cs-reel');
    this.revealBox = root.querySelector('.cs-reveal');
    this.flashBox = root.querySelector('.cs-flash');
    this.titleBox = root.querySelector('.cs-title');
    var mute = root.querySelector('.cs-mute');
    function paintMute() {
      if (self.modern) {
        mute.innerHTML = Sfx.muted() ? ICONS.muted : ICONS.sound;
        mute.setAttribute('aria-label', 'Mute');
        mute.setAttribute('aria-pressed', String(Sfx.muted()));
        return;
      }
      mute.innerHTML = Sfx.muted() ? '&#128263;' : '&#128266;';
    }
    paintMute();
    mute.addEventListener('click', function () { Sfx.setMuted(!Sfx.muted()); paintMute(); });
    root.querySelector('.cs-skip').addEventListener('click', function () { self.skip(); });
    this.onKey = function (e) {
      if (e.key === 'Escape' || e.key === ' ') {
        // modern: Space on one of the stage's own buttons presses that button
        if (e.key === ' ' && self.modern && e.target && e.target.closest &&
            e.target.closest('.cs-stage button, .cs-stage a[href]')) return;
        e.preventDefault();
        if (self.phase === 'reveal') self.close(); else self.skip();
      }
    };
    document.addEventListener('keydown', this.onKey);
    if (this.modern) this.dress();
    requestAnimationFrame(function () { root.classList.add('in'); });

    // the 3D scene
    this.renderer = new Renderer(this.canvas, { antialias: true, transparent: true });
    if (this.renderer.failed) { this.renderer = null; return; }
    this.renderer.far = 600;
    this.renderer.setSky(this.T.sky);
    this.renderer.setAmbient(this.T.ambient);
    this.particles = new Particles(this.renderer.gl);
  };

  /* modern: the show is a dialog.  It is named, the page behind it is out
     of reach (and out of a screen reader's way) until it closes, the
     keyboard starts on Skip and goes back where it was afterwards, and a
     live line says what came out (reveal).  Skip wears an icon. */
  Stage.prototype.dress = function () {
    var self = this, root = this.root;
    var info = (global.CRATE_SERIES || {})[this.series] || {};
    root.setAttribute('role', 'dialog');
    root.setAttribute('aria-modal', 'true');
    root.setAttribute('aria-label', 'Opening the ' + (info.crate_name || info.name || 'crate'));
    var skip = root.querySelector('.cs-skip');
    skip.innerHTML = '<span>Skip</span>' + ICONS.skip;
    skip.setAttribute('aria-keyshortcuts', 'Escape');
    skip.title = 'Skip (Esc)';
    this.live = document.createElement('p');
    this.live.className = 'm-sr cs-live';
    this.live.setAttribute('aria-live', 'polite');
    root.appendChild(this.live);
    this.opener = document.activeElement;
    this.inerted = [];
    Array.prototype.forEach.call(document.body.children, function (el) {
      if (el === root || el.hasAttribute('inert') || el.tagName === 'SCRIPT' ||
          el.id === 'site-toasts' || el.id === 'm-toasts') return;
      el.setAttribute('inert', '');
      self.inerted.push(el);
    });
    focusSoft(skip);
  };
  function focusSoft(el) {
    if (!el || !el.focus) return;
    try { el.focus({ preventScroll: true }); } catch (e) { el.focus(); }
  }
  function shown(el) { return !!(el.offsetWidth || el.offsetHeight || el.getClientRects().length); }
  /* Back to the button that started the show -- or, when the opening has
     swapped it for another (the console's "Unbox now" becomes "Unbox"), to
     the nearest button that took its place. */
  function focusBack(el) {
    if (!el || el === document.body || !document.contains(el)) return;
    if (shown(el)) { focusSoft(el); return; }
    var node = el.parentElement;
    for (var up = 0; node && node !== document.body && up < 3; up++, node = node.parentElement) {
      var near = Array.prototype.filter.call(node.querySelectorAll('button:not([disabled]), a[href]'), shown)[0];
      if (near) { focusSoft(near); return; }
    }
  }

  /* modern: the show was framed for a landscape screen.  On a portrait one
     the camera stands back as the screen narrows -- the crate, its opened
     lid and the key's whole path fit across it -- and while the key goes in
     and turns it looks towards the lock, so the moment stays in the middle
     of a phone.  ``eye`` and ``look`` are changed in place. */
  Stage.prototype.frame = function (eye, look, t) {
    var c = this.canvas;
    var aspect = (c.clientWidth || 1) / (c.clientHeight || 1);
    if (aspect >= PORTRAIT) return;
    var k = Math.min(2.1, PORTRAIT / aspect);
    for (var i = 0; i < 3; i++) eye[i] = look[i] + (eye[i] - look[i]) * k;
    var lean = 0;
    if (this.phase === 'intro') lean = easeInOut(clamp((t - 0.9) / 1.3, 0, 1));
    else if (this.phase === 'opening') lean = 1 - easeInOut(clamp((t - this.openAt) / 0.6, 0, 1));
    if (lean <= 0 || !this.keyhole || !this.crateR) return;
    var h = this.keyhole, at = this.crateAt || [0, 0, 0];
    var f = apply(this.crateR, [h[0] * 1.25, h[1] * 1.25, h[2] * 1.25]);
    var amt = 0.5 * lean;
    for (var j = 0; j < 3; j++) look[j] = lerp(look[j], at[j] + f[j], amt);
  };

  Stage.prototype.setTitle = function (small, big) {
    this.titleBox.querySelector('small').textContent = small || '';
    this.titleBox.querySelector('b').textContent = big || '';
  };

  Stage.prototype.flash = function (colour, strength) {
    var f = this.flashBox;
    f.style.background = colour || '#ffffff';
    f.style.setProperty('--o', String(strength === undefined ? 0.85 : strength));
    f.classList.remove('go'); void f.offsetWidth; f.classList.add('go');
  };

  Stage.prototype.shakeScreen = function (big) {
    this.root.classList.remove('shake', 'shake-big'); void this.root.offsetWidth;
    this.root.classList.add(big ? 'shake-big' : 'shake');
  };

  Stage.prototype.burst = function (at, count, power) {
    if (!this.particles) return;
    var T = this.T;
    for (var i = 0; i < count; i++) {
      var a = Math.random() * TAU, up = 0.4 + Math.random();
      var sp = power * (0.4 + Math.random() * 0.8);
      var piece = T.pieces[(Math.random() * T.pieces.length) | 0];
      this.particles.spawn({
        p: [at[0] + (Math.random() - 0.5) * 0.6, at[1], at[2] + (Math.random() - 0.5) * 0.4],
        v: [Math.cos(a) * sp, up * power * 1.4, Math.sin(a) * sp * 0.7],
        life: 0.9 + Math.random() * 1.1, size: 0.18 + Math.random() * 0.26, grow: -0.05,
        gravity: -3.2, spin: 4, blend: piece.blend,
        shape: piece.shape, colors: piece.colors, upright: true, wobble: 0.6
      });
    }
  };

  /* The scene for this frame: the crate, the key, the glow. */
  Stage.prototype.draw = function (dt) {
    var r = this.renderer;
    if (!r) return;
    r.resize();
    r.beginFrame(dt);
    var t = this.t;
    var s = this.scene;
    // the crate: drops in, bobs, shakes, and its lid swings open
    var drop = s.dropT === undefined ? 1 : clamp(s.dropT, 0, 1);
    var y = lerp(5.5, 0, easeOutBack(drop));
    var shake = s.shake || 0;
    var at = [Math.sin(t * 43) * 0.05 * shake, y + Math.sin(t * 1.7) * 0.04 + Math.abs(Math.sin(t * 37)) * 0.04 * shake,
              Math.cos(t * 31) * 0.03 * shake];
    var yaw = s.yaw + Math.sin(t * 0.9) * 0.06 + Math.sin(t * 29) * 0.05 * shake;
    var crateRot = [Math.sin(t * 23) * 0.03 * shake, yaw, Math.sin(t * 27) * 0.04 * shake];
    // remembered for the key, which rides on the crate once it is in the lock
    this.crateAt = at;
    this.crateR = eulerMat(crateRot);
    var parts = transform(this.crateParts, at, crateRot, 1.25, -(s.lid || 0), this.hinge, s.seam);
    for (var i = 0; i < parts.length; i++) r.push(parts[i]);
    // the key: flying in on its own, or in the lock and moving with the crate
    if (s.key) {
      var place = s.key.attached ? this.keyInLock(s.key.out, s.key.turn) : s.key;
      var kp = transform(this.keyParts, place.at, place.rot, place.k);
      for (var j = 0; j < kp.length; j++) r.push(kp[j]);
    }
    // the light inside, as the lid comes up: a glowing pool just under the
    // rim and a softer one filling the box
    if (s.inner) {
      var B = this.bounds, g = s.inner;
      var w = (B.hi[0] - B.lo[0]) * 0.86, d = (B.hi[2] - B.lo[2]) * 0.82;
      var top = B.hi[1] - 0.05, mid = (B.lo[1] + B.hi[1]) / 2;
      var cx = (B.lo[0] + B.hi[0]) / 2, cz = (B.lo[2] + B.hi[2]) / 2;
      var R = this.crateR, rgb = GLX.mat.hexToRgb(this.T.beam), e = toEuler(R);
      var pool = apply(R, [cx * 1.25, top * 1.25, cz * 1.25]);
      r.pushRaw('box', at[0] + pool[0], at[1] + pool[1], at[2] + pool[2], e[0], e[1], e[2],
                w * 1.25, 0.05, d * 1.25, rgb, Math.min(0.95, 0.95 * g), 0, 2, 0, null);
      var fill = apply(R, [cx * 1.25, mid * 1.25, cz * 1.25]);
      r.pushRaw('box', at[0] + fill[0], at[1] + fill[1], at[2] + fill[2], e[0], e[1], e[2],
                w * 1.2, (B.hi[1] - B.lo[1]) * 1.05, d * 1.2, [1, 1, 1], 0.18 * g, 0, 2, 0, null);
    }
    // a column of light once the lid is up
    if (s.beam) {
      var b = s.beam;
      r.pushRaw('cyl', 0, 1.0 + 3.0 * b, 0, 0, 0, 0, 1.3 * b + 0.3, 6.0 * b, 1.0 * b + 0.3,
                GLX.mat.hexToRgb(this.T.beam), 0.22 * b, 0, 2, 0, null);
      r.pushRaw('cyl', 0, 1.0 + 3.0 * b, 0, 0, 0, 0, 0.6 * b + 0.1, 6.4 * b, 0.5 * b + 0.1,
                [1, 1, 1], 0.28 * b, 0, 2, 0, null);
    }
    var eye = [2.6, 2.3, 5.6];
    var look = [0, 0.55, 0];
    var fov = 40;
    if (this.cinema) {
      if (this.phase === 'intro') fov = lerp(42, 37.5, easeInOut(clamp(t / 3.9, 0, 1)));
      else if (this.phase === 'opening') fov = lerp(37.5, 40, easeOutBack(clamp((t - this.openAt) / 0.6, 0, 1)));
    }
    if (this.modern) this.frame(eye, look, t);
    r.setCameraMatrix(eye, look, fov);
    if (this.particles) {
      if (s.seep && Thumbs.effects && Thumbs.effects[this.T.seep]) {
        this.particles.setEmitter('seep', Thumbs.scaleEffect(Thumbs.effects[this.T.seep], 1.2),
                                  [0, 0.8 + at[1], 0]);
      } else this.particles.clearEmitter('seep');
      this.particles.update(dt);
    }
    r.render();
    if (this.particles) this.particles.draw(r);
  };

  /* The key seated in the lock: its shoulder ``out`` short of the keyhole
     (0 = all the way in), turned ``turn`` about its own length, and moving
     with the crate -- its sway, bob and rattle -- so it never floats off
     the lock it is in. */
  Stage.prototype.keyInLock = function (out, turn) {
    var R = this.crateR || eulerMat([0, this.scene.yaw, 0]);
    var at = this.crateAt || [0, 0, 0];
    var h = this.keyhole, k = KEY_SCALE;
    var face = apply(R, [h[0] * 1.25, h[1] * 1.25, h[2] * 1.25]);
    var dir = apply(R, [0, 0, 1]);
    // the shoulder (x = shoulder < 0 on the key) sits ``out`` in front of
    // the face; the key's origin is further in along the blade
    var reach = out + this.shoulder * k;
    return {
      at: [at[0] + face[0] + dir[0] * reach, at[1] + face[1] + dir[1] * reach,
           at[2] + face[2] + dir[2] * reach],
      rot: toEuler(mul(R, eulerMat([turn || 0, Math.PI / 2, 0]))),
      k: k
    };
  };

  /* Run the whole show.  ``result`` is a promise of the server's answer. */
  Stage.prototype.run = function (crateItem, keyItem, result) {
    var self = this;
    this.crateParts = modelParts(crateItem);
    this.keyParts = modelParts(keyItem);
    var hinge = (crateItem.data && crateItem.data.hinge) || [0, 0.5, -0.55];
    this.hinge = hinge;
    this.keyhole = keyholeOf(crateItem, this.crateParts);
    this.shoulder = shoulderOf(keyItem, this.keyParts);
    this.bounds = bodyBounds(this.crateParts);
    this.scene = { yaw: -0.38, dropT: 0, lid: 0, shake: 0, seam: undefined };
    // modern: a second show in this tab starts with the crate already down
    // and the key on its way (the drop is the first show's moment)
    if (this.quick) { this.t = 1.0; this._landed = 1; this.scene.dropT = 1; }
    this.setTitle(this.T.title_wait || (this.theme === 'halloween' ? 'Something stirs inside...' : 'Unlocking'),
                  crateItem.name);
    Sfx.init();
    var answer = null, failed = null;
    result.then(function (res) {
      if (res && res.ok) answer = res; else failed = (res && res.error) || 'The crate would not open.';
    }, function () { failed = 'Lost the connection to the server.'; });

    var INSERT_FROM = 0.45;      // how far out the shoulder starts its push in

    var timeline = [
      // [start, end, fn(progress)]
      [0.0, 0.9, function (p) {
        self.scene.dropT = p;
        if (p >= 1 && !self._landed) { self._landed = 1; Sfx.play('drop'); self.shakeScreen(false);
          self.burst([0, 0.1, 0], 14, 2.2); }
      }],
      [0.9, 2.0, function (p) {
        if (!self._whoosh) { self._whoosh = 1; Sfx.play('whoosh', { theme: self.theme }); }
        var e = easeInOut(p);
        // it arrives exactly where the push into the lock begins, already
        // lined up with it
        var start = self.keyInLock(INSERT_FROM, 0);
        var from = [4.2, 3.2, 3.6];
        var aim = start.at;
        var mid = [2.2, 3.4, 3.0];
        var u = 1 - e;
        var pos = [u * u * from[0] + 2 * u * e * mid[0] + e * e * aim[0],
                   u * u * from[1] + 2 * u * e * mid[1] + e * e * aim[1],
                   u * u * from[2] + 2 * u * e * mid[2] + e * e * aim[2]];
        var R = self.crateR || eulerMat([0, self.scene.yaw, 0]);
        self.scene.key = { at: pos, rot: toEuler(mul(R, eulerMat([lerp(4.0, 0, e), Math.PI / 2 + lerp(2.6, 0, e), 0]))),
                           k: lerp(0.4, KEY_SCALE, e) };
        if (self.particles && Math.random() < 0.9) {
          self.particles.spawn({ p: pos, v: [0, 0.2, 0], life: 0.5, size: 0.22, grow: -0.3, gravity: 0,
            spin: 2, blend: 'add', shape: 'spark', colors: self.T.burst });
        }
      }],
      [2.0, 2.35, function (p) {
        if (!self._insert) { self._insert = 1; Sfx.play('insert'); }
        // pushed home: the shoulder ends flush with the keyhole
        self.scene.key = { attached: true, out: lerp(INSERT_FROM, 0, easeOut(p)), turn: 0 };
      }],
      [2.35, 2.75, function (p) {
        self.scene.key = { attached: true, out: 0, turn: easeOutBack(p) * Math.PI / 2 };
        if (p >= 0.6 && !self._turn) {
          self._turn = 1; Sfx.play('turn', { theme: self.theme });
          self.flash(self.T.beam, 0.25);
          var hole = self.keyInLock(0, 0).at;
          self.burst(hole, 10, 1.2);
        }
      }],
      [2.75, 3.9, function (p) {
        self.scene.shake = 0.2 + p * 1.1;
        // the light straining at the seam, brighter as it goes
        self.scene.seam = Math.min(1, 0.45 + p * 0.45 + 0.25 * Math.sin(p * 30));
        self.scene.seep = p > 0.25;
        if (!self._rattle) {
          self._rattle = 1; Sfx.play('rattle', { theme: self.theme });
          self.setTitle(self.T.title_shake ||
                        (self.theme === 'halloween' ? 'It is trying to get out...' : 'Here it comes...'),
                        crateItem.name);
        }
        // the key stays turned in the lock, rattling with the crate
        self.scene.key = { attached: true, out: 0, turn: Math.PI / 2 };
      }]
    ];

    var last = performance.now();
    var waitStart = 0;
    function frame(now) {
      if (self.done) return;
      if (self.paused) { last = now; requestAnimationFrame(frame); return; }
      var dt = Math.min(0.05, (now - last) / 1000);
      last = now;
      self.t += dt;
      if (self.phase === 'intro') {
        var t = self.t;
        timeline.forEach(function (step) {
          if (t >= step[0]) step[2](clamp((t - step[0]) / (step[1] - step[0]), 0, 1));
        });
        if (failed) { self.fail(failed); return; }
        if (t >= 3.9) {
          if (!answer) {
            // the server is slow: the crate keeps straining until it answers
            if (!waitStart) waitStart = t;
            self.scene.shake = 1.2 + Math.sin(t * 9) * 0.2;
          } else {
            self.phase = 'opening';
            self.openAt = t;
          }
        }
        if (self.skipped && answer) { self.phase = 'opening'; self.openAt = t; }
      }
      if (self.phase === 'opening') {
        var q = self.fast ? 1 : clamp((self.t - self.openAt) / 0.6, 0, 1);
        if (!self._boom) {
          self._boom = 1;
          self.scene.shake = 0; self.scene.seep = false; self.scene.key = null;
          // the light inside at full strength, skipped to or not
          self.scene.seam = 1;
          Sfx.play('open', { theme: self.theme });
          self.flash('#ffffff', 0.9);
          if (modern()) self.root.classList.add('cs-opened');
          self.shakeScreen(true);
          self.burst([0, 1.1, 0], 70, 3.4);
          if (self.particles && Thumbs.effects && Thumbs.effects[self.T.after]) {
            self.particles.setEmitter('after', Thumbs.scaleEffect(Thumbs.effects[self.T.after], 1.3),
                                      [0, 1.4, 0]);
          }
        }
        self.scene.lid = easeOutBack(q) * 1.95;
        self.scene.beam = easeOut(q);
        self.scene.inner = Math.min(1, q * 1.6);
        if (q >= 1 && !self._reel) {
          self._reel = 1;
          self.startReel(answer);
        }
      }
      if (self.phase === 'reel') self.stepReel(now);
      if (self.phase !== 'reveal' || self.revealSpin) self.draw(dt);
      requestAnimationFrame(frame);
    }
    requestAnimationFrame(frame);
  };

  Stage.prototype.skip = function () {
    this.skipped = true;
    Sfx.init();
    if (this.phase === 'reel') this.finishReel();
  };

  // --------------------------------------------------------------- reel
  var TILE = 132;     // tile width + gap, px

  Stage.prototype.startReel = function (answer) {
    var self = this;
    this.answer = answer;
    this.phase = 'reel';
    this.setTitle('Rolling...', answer.series.name);
    var html = answer.reel.map(function (tile, i) {
      var colour = GRADE_COLORS[tile.grade] || '#9fb0c2';
      if (tile.mystery) {
        return '<div class="cs-tile mystery" style="--g:' + colour + '"><span>&#9733;</span><em>?</em>' +
          '<b>Unusual</b></div>';
      }
      var item = itemOf(tile.item_id) || {};
      return '<div class="cs-tile' + (i === answer.win_index ? ' win' : '') + '" style="--g:' + colour + '">' +
        '<canvas width="120" height="120" data-reel="' + esc(tile.item_id) + '"></canvas>' +
        '<b>' + esc(item.name || '') + '</b></div>';
    }).join('');
    this.track.innerHTML = html;
    this.track.querySelectorAll('canvas[data-reel]').forEach(function (c) {
      if (global.Thumbs) Thumbs.renderItem(c, c.dataset.reel, '');
    });
    // modern: a phone's tiles are smaller (store.css), so the reel reads its
    // own pitch; classic keeps its fixed one
    var tile = TILE;
    if (this.modern && this.track.children.length > 1) {
      var pitch = this.track.children[1].offsetLeft - this.track.children[0].offsetLeft;
      if (pitch > 40) tile = pitch;
    }
    this.tile = tile;
    this.reelBox.classList.add('in');
    var windowW = this.reelBox.querySelector('.cs-reel-window').clientWidth || 800;
    var centre = windowW / 2;
    // stop somewhere inside the winning tile, not dead centre: a reel that
    // always lands perfectly reads as rigged
    var jitter = (Math.random() - 0.5) * (tile - 40);
    this.reelTarget = answer.win_index * tile + tile / 2 - centre + jitter;
    this.reelOver = tile * (0.28 + Math.random() * 0.22);   // the hook past it
    this.reelStart = performance.now();
    this.reelDur = reduced() ? 1500 : 6600;
    // modern: a big pull (Unusual, Mythic) always gets the long roll and a
    // longer pause on the lit tile; a repeat show rolls a shorter reel
    var item = answer.item || {};
    this.big = this.modern && (item.tier === 'unusual' || item.grade === 'mythic');
    if (this.quick && !this.big) this.reelDur = 4500;
    this.lastTile = -1;
    this.track.style.transform = 'translateX(0px)';
    if (this.fast) this.finishReel();
  };

  Stage.prototype.reelPos = function (u) {
    // fast, a long slow-down, a little past the stop, and back onto it
    var main = 0.9;
    if (u < main) {
      var v = u / main;
      return (this.reelTarget + this.reelOver) * (1 - Math.pow(1 - v, 4.2));
    }
    var w = (u - main) / (1 - main);
    return this.reelTarget + this.reelOver * (1 - easeInOut(w));
  };

  Stage.prototype.stepReel = function (now) {
    var u = clamp((now - this.reelStart) / this.reelDur, 0, 1);
    var x = this.reelPos(u);
    var speed = Math.abs(x - (this._lastX || 0));
    this._lastX = x;
    this.track.style.transform = 'translateX(' + (-x).toFixed(1) + 'px)';
    this.track.style.filter = speed > 26 ? 'blur(' + Math.min(3, (speed - 26) / 12).toFixed(1) + 'px)' : '';
    var windowW = this.reelBox.querySelector('.cs-reel-window').clientWidth || 800;
    var under = Math.floor((x + windowW / 2) / (this.tile || TILE));
    if (under !== this.lastTile) {
      this.lastTile = under;
      Sfx.play('tick', { pitch: 900 + Math.min(1400, speed * 30) });
      var marker = this.reelBox.querySelector('.cs-marker');
      marker.classList.remove('tick'); void marker.offsetWidth; marker.classList.add('tick');
    }
    if (u >= 1) this.finishReel();
  };

  Stage.prototype.finishReel = function () {
    if (this.phase !== 'reel') return;
    this.track.style.filter = '';
    this.track.style.transform = 'translateX(' + (-this.reelTarget).toFixed(1) + 'px)';
    var win = this.track.querySelector('.cs-tile.win');
    if (win) win.classList.add('lit');
    var self = this;
    this.phase = 'settle';
    setTimeout(function () { self.reveal(); }, this.skipped ? 80 : (this.big ? 950 : 650));
  };

  // ------------------------------------------------------------- reveal
  Stage.prototype.reveal = function () {
    var self = this;
    var res = this.answer;
    var it = res.item;
    var unusual = it.tier === 'unusual';
    var grade = unusual ? 'unusual' : it.grade;
    var colour = GRADE_COLORS[grade] || '#9fb0c2';
    this.phase = 'reveal';
    this.revealSpin = true;
    this.reelBox.classList.remove('in');
    this.reelBox.classList.add('out');
    this.root.classList.add('revealed', 'g-' + grade);
    this.setTitle('', '');
    var big = grade === 'unusual' || grade === 'mythic' || grade === 'legendary';
    Sfx.play('reveal', { grade: grade });
    this.flash(colour, big ? 0.95 : 0.6);
    if (big) this.shakeScreen(true);
    this.burst([0, 1.6, 0], big ? 110 : 40, big ? 4.2 : 2.6);
    var left = (res.left || {})[res.series.id] || { crates: 0, keys: 0 };
    var again = left.crates > 0 && left.keys > 0;
    var wearable = WEARABLE[it.slot];
    this.revealBox.innerHTML =
      '<div class="cs-card" style="--g:' + colour + '">' +
      (unusual ? '<div class="cs-unusual-banner">&#9733; UNUSUAL &#9733;</div>' : '') +
      '<div class="cs-card-art"><canvas id="cs-won" width="420" height="420"></canvas></div>' +
      '<div class="cs-card-grade">' + esc(GRADE_LABELS[grade] || grade) + '</div>' +
      '<h2 class="cs-card-name">' + esc(it.name) + '</h2>' +
      (unusual ? '<div class="cs-card-fx">Effect: <b>' + esc(it.effect_name) + '</b></div>' : '') +
      '<div class="cs-card-meta">' + esc(it.slot_label) + ' &bull; serial #' + num(it.serial) +
      ' &bull; from the ' + esc(res.series.name) + '</div>' +
      '<div class="cs-card-actions">' +
      (wearable ? '<button class="mk-btn hot" data-cs="wear"><span>Wear it now</span></button>' :
        (it.slot === 'usable' ? '<a class="mk-btn hot" href="/avatar#hotbar"><span>Put it on the hotbar</span></a>' : '')) +
      (again ? '<button class="mk-btn" data-cs="again">' + (this.modern ? ICONS.unlock + '<span>' : '<span>&#128275; ') +
        'Open another (' + left.crates + ' left)</span></button>' : '') +
      '<button class="mk-btn ghost" data-cs="close"><span>Close</span></button>' +
      '</div></div>';
    if (unusual || grade === 'mythic' || grade === 'legendary') this.confetti(colour, unusual ? 90 : 50);
    requestAnimationFrame(function () { self.revealBox.classList.add('in'); });
    // modern: say what came out, put the keyboard on Close (Skip is gone),
    // and remember that this tab has seen a whole show
    if (this.modern) {
      if (this.live) {
        this.live.textContent = 'You unboxed ' + it.name + ', ' + (GRADE_LABELS[it.grade] || it.grade || '') +
          (unusual ? ', Unusual, with ' + (it.effect_name || 'an effect') : '') + '.';
      }
      focusSoft(this.revealBox.querySelector('[data-cs="close"]'));
      markShow();
    }
    setTimeout(function () {
      var won = document.getElementById('cs-won');
      if (won && global.Thumbs) Thumbs.animateItem(won, it.item_id, it.effect || '', { spin: 0.7 });
    }, 40);
    // the scene dims behind the card
    setTimeout(function () { self.revealSpin = false; }, 1600);
    this.revealBox.addEventListener('click', function (e) {
      var b = e.target.closest('[data-cs]');
      if (!b) return;
      if (b.dataset.cs === 'close') self.close();
      else if (b.dataset.cs === 'again') { self.close(); Crates.open({ series: res.series.id }); }
      else if (b.dataset.cs === 'wear') {
        b.disabled = true;
        Site.post('/api/avatar/equip', { slot: it.slot, inv_id: it.inv_id }).then(function (r) {
          if (!r.ok) { Site.toast(r.error, 'bad'); b.disabled = false; return; }
          b.innerHTML = '<span>&#10003; Wearing it</span>';
          Site.toast('Equipped ' + it.name + '. Looking good.');
        });
      }
    });
    if (this.options.onResult) this.options.onResult(res);
    // every page that shows crates, keys or a feed listens for this
    document.dispatchEvent(new CustomEvent('crates:opened', { detail: res }));
    // an opening can earn a badge (Unboxer, Lucky Star, the event's own):
    // the site's notification poll shows it, so ask it now
    if (res.badges && res.badges.length && Site.pollCounts) setTimeout(Site.pollCounts, 1600);
    Crates.setStash(res.left);
    if (res.balance !== undefined) Crates.setBalance(res.balance);
  };

  Stage.prototype.confetti = function (colour, count) {
    if (reduced()) return;
    var box = document.createElement('div');
    box.className = 'cs-confetti';
    var colours = [colour, '#ffffff', '#ffd24a', '#b26bff', '#6bff9a'];
    for (var i = 0; i < count; i++) {
      var p = document.createElement('i');
      p.style.left = (Math.random() * 100) + '%';
      p.style.background = colours[i % colours.length];
      p.style.animationDelay = (Math.random() * 0.6) + 's';
      p.style.animationDuration = (2.2 + Math.random() * 1.8) + 's';
      p.style.setProperty('--drift', ((Math.random() - 0.5) * 240) + 'px');
      p.style.setProperty('--spin', ((Math.random() - 0.5) * 1440) + 'deg');
      box.appendChild(p);
    }
    this.root.appendChild(box);
  };

  Stage.prototype.fail = function (message) {
    this.phase = 'reveal';
    this.revealBox.innerHTML = '<div class="cs-card fail"><h2>The lock would not turn</h2><p>' + esc(message) +
      '</p><div class="cs-card-actions"><button class="mk-btn" data-cs="close"><span>Close</span></button></div></div>';
    this.revealBox.classList.add('in');
    var self = this;
    this.revealBox.addEventListener('click', function (e) {
      if (e.target.closest('[data-cs="close"]')) self.close();
    });
    if (this.modern) {
      if (this.live) this.live.textContent = 'The lock would not turn. ' + message;
      focusSoft(this.revealBox.querySelector('[data-cs="close"]'));
    }
  };

  Stage.prototype.close = function () {
    if (this.done) return;
    this.done = true;
    var won = document.getElementById('cs-won');
    if (won && global.Thumbs) Thumbs.stopLive(won);
    document.removeEventListener('keydown', this.onKey);
    document.body.classList.remove('cs-open');
    // modern: the page comes back into reach and the keyboard goes back to
    // where it was when the show began
    if (this.inerted) {
      this.inerted.forEach(function (el) { el.removeAttribute('inert'); });
      this.inerted = null;
      focusBack(this.opener);
    }
    // browsers only keep a handful of WebGL contexts alive; give this one back
    if (this.renderer && this.renderer.gl) {
      var lose = this.renderer.gl.getExtension('WEBGL_lose_context');
      var self = this;
      setTimeout(function () { if (lose) lose.loseContext(); self.renderer = null; }, 400);
    }
    var root = this.root;
    root.classList.remove('in');
    root.classList.add('leaving');
    setTimeout(function () { root.remove(); }, 380);
    if (this.options.onClose) this.options.onClose(this.answer);
  };

  /* Open a crate.  Give it the series (it will pick a crate and a key from
     what you hold) or the two inventory rows. */
  Crates.busy = false;
  Crates.open = function (options) {
    options = options || {};
    if (Crates.busy) return Promise.resolve(null);
    if (typeof Renderer === 'undefined') { Site.toast('Your browser cannot draw the crate.', 'bad'); return Promise.resolve(null); }
    Crates.busy = true;
    Sfx.init();
    var body = { series: options.series || '' };
    if (options.crateInv) body.crate_inv = options.crateInv;
    if (options.keyInv) body.key_inv = options.keyInv;
    var request = Site.post('/api/crates/open', body);
    return catalogue().then(function () {
      var series = options.series;
      var info = (global.CRATE_SERIES || {})[series] || {};
      var crateId = options.crateItem || info.crate;
      var keyId = options.keyItem || info.key;
      // the page may not know the series yet (an inventory row was clicked):
      // ask the answer, but start the show with what we can guess -- every
      // series' crate and key are named after it, bar the first one's key
      if (!crateId) crateId = 'crate_' + (series || 'classic');
      if (!keyId) keyId = !series || series === 'classic' ? 'key_standard' : 'key_' + series;
      var crate = itemOf(crateId), key = itemOf(keyId);
      return new Promise(function (resolve) {
        var stage = new Stage({
          series: series, theme: info.theme || series, themeDef: info.theme_def,
          onClose: function (answer) { Crates.busy = false; resolve(answer); if (options.onClose) options.onClose(answer); },
          onResult: options.onResult
        });
        if (!stage.renderer) {
          // no WebGL: skip straight to the reel and the reveal
          request.then(function (res) {
            if (!res.ok) { stage.fail(res.error); return; }
            stage.startReel(res);
            (function loop(now) { if (stage.phase === 'reel') { stage.stepReel(now); requestAnimationFrame(loop); } })(performance.now());
          });
          return;
        }
        Crates.stage = stage;      // the show in progress (tools/cratestage.js watches it)
        stage.run(crate || { name: 'Crate', data: { parts: [] } }, key || { data: { parts: [] } }, request);
        if (stage.fast) stage.skip();
      });
    });
  };

  // =========================================================== boot data
  document.addEventListener('DOMContentLoaded', function () {
    var data = document.getElementById('crate-data');
    if (data) {
      try {
        var parsed = JSON.parse(data.textContent);
        global.CRATE_SERIES = {};
        (parsed.series || []).forEach(function (s) { global.CRATE_SERIES[s.id] = s; });
        Crates.stash = parsed.stash || {};
      } catch (e) {}
    }
    document.addEventListener('click', function (e) {
      var c = e.target.closest('[data-contents]');
      if (c) { e.preventDefault(); Crates.showContents(c.dataset.contents); return; }
      var o = e.target.closest('[data-open-series]');
      if (o) { e.preventDefault(); Crates.open({ series: o.dataset.openSeries }); }
    });
  });

  global.Crates = Crates;
})(window);
