/* BLOCKHAVEN -- the join shuffle.

   Load (a world card, the world page, an instance's Join, the home page's
   play button, a profile's Now playing box) does not jump straight to the
   Game View.  The preview it was pressed on rises into a slot reel: it
   starts on the world's own picture, spins through every map the world
   plays and lands on the one this player is about to drop into, with the
   server, the map and how the round there stands read off
   /api/game/destination.  Then the Game View opens: the plan in its URL
   makes the join land on exactly that round and that map.

   The reel is virtual -- three frames recycled as it turns (the window
   never shows more than two at once), painted from the world's reel sheet
   (one picture holding every map, static/img/thumbs/<world>/reel.webp) and
   swapped for full-size pictures as it slows, so the frames you can read
   are sharp.  A world with no pictures yet falls back to its live dioramas
   (static/js/ui/thumbs.js).

   Skippable (Drop in, Enter, a click on the reel), cancellable until the
   page goes (Escape, Cancel), and without the spin for anyone who asked
   for less motion: the world's picture turns into the map's.  A refusal (a
   family rule, joining too fast, a server still starting) stays on the
   stage with what to do about it; nothing navigates.  Signed out, Load is
   an ordinary link (the Game View asks you to sign in).

   A pocket world (a phone's own: app/pocket) has no servers and nobody to
   share a round with; its answer says ``pocket: true``, the reel lands on
   the live map (or the one asked for) and the facts say so instead. */
(function () {
  'use strict';
  var doc = document;
  if (!window.fetch || !doc.querySelector || !window.requestAnimationFrame || !window.Promise) return;

  // ------------------------------------------------------------- timing
  var T = {
    open: 340,      // the preview rises into the stage
    accel: 260,     // the reel winds up
    vmax: 15,       // frames a second, flat out
    cruise: 160,    // at least this long flat out (it reads as a spin)
    brake: 800,     // the slow-down onto the map, about
    over: 0.075,    // how far past the line it runs before it clacks back
    settle: 280,    // the clack back onto the line
    hold: 760,      // the landed map stays up to be read
    holdQuick: 380, // ... after Drop in was pressed early
    exit: 300,      // the stage dives into the map
    reducedHold: 1250,
    patience: 12000 // longer than this without an answer is a failure
  };

  var BH = window.BH || {};
  var reels = {};        // world id -> reel, from /api/worlds/<id>/maps
  var asked = {};        // world id -> the fetch in flight
  var pics = {};         // url -> Promise<Image|null>
  var drop = null;       // the one stage, built on first use
  var run = null;        // the shuffle on screen now

  function reduced() {
    return !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
  }
  function now() { return (window.performance && performance.now) ? performance.now() : Date.now(); }
  function clamp(v, a, b) { return v < a ? a : (v > b ? b : v); }
  function el(tag, cls, text) {
    var n = doc.createElement(tag);
    if (cls) n.className = cls;
    if (text != null) n.textContent = text;
    return n;
  }
  function plural(n, one, many) { return n + ' ' + (n === 1 ? one : (many || one + 's')); }

  // --------------------------------------------------------- pictures
  function picture(url) {
    if (!url) return Promise.resolve(null);
    if (!pics[url]) {
      pics[url] = new Promise(function (resolve) {
        var img = new Image();
        img.decoding = 'async';
        img.onload = function () {
          if (img.decode) img.decode().then(function () { resolve(img); }, function () { resolve(img); });
          else resolve(img);
        };
        img.onerror = function () { resolve(null); };
        img.src = url;
      });
    }
    return pics[url];
  }

  function warm(reel) {
    if (!reel) return;
    picture(reel.card);
    if (reel.sheet) picture(reel.sheet.url);
  }

  function prefetch(world) {
    if (!world || reels[world] || asked[world]) return asked[world] || Promise.resolve(reels[world]);
    asked[world] = fetch('/api/worlds/' + encodeURIComponent(world) + '/maps', {
      headers: { 'X-Requested-With': 'fetch' }
    }).then(function (r) { return r.json(); }).then(function (res) {
      if (res && res.ok && res.reel) { reels[world] = res.reel; warm(res.reel); }
      return reels[world];
    }, function () { return null; }).then(function (reel) { delete asked[world]; return reel; });
    return asked[world];
  }

  // ------------------------------------------------------------ origin
  /* The preview box this Load belongs to: the card's poster, the world
     page's hero, a profile's Now playing picture -- else a preview of the
     same world that is on screen (the home page's play button and its
     card), else the button itself. */
  function originOf(link, world) {
    var box = link.closest('[data-play-box]');
    var shot = box && box.querySelector('[data-play-shot]');
    if (shot && visible(shot)) return { el: shot, box: true };
    var same = doc.querySelectorAll('[data-play-shot="' + world + '"]');
    for (var i = 0; i < same.length; i++) if (visible(same[i])) return { el: same[i], box: true };
    return { el: link, box: false };
  }
  function visible(node) {
    var r = node.getBoundingClientRect();
    return r.width > 40 && r.height > 20 && r.bottom > 0 && r.right > 0 &&
      r.top < (window.innerHeight || 800) && r.left < (window.innerWidth || 1200);
  }
  /* what the origin already shows, as a picture for the reel's first frame
     (a diorama canvas is copied; a picture is reused) */
  function originPicture(origin) {
    if (!origin || !origin.box) return '';
    var img = origin.el.querySelector('img');
    if (img && img.currentSrc) return img.currentSrc;
    var cv = origin.el.querySelector('canvas');
    if (cv && cv.width && cv.__painted !== false) {
      try { return cv.toDataURL('image/jpeg', 0.86); } catch (e) { return ''; }
    }
    return '';
  }

  // ------------------------------------------------------------- stage
  function build() {
    var root = el('div', 'drop');
    root.id = 'bh-drop';
    root.hidden = true;
    root.setAttribute('role', 'dialog');
    root.setAttribute('aria-modal', 'true');
    root.setAttribute('aria-labelledby', 'drop-title');
    root.setAttribute('aria-describedby', 'drop-status');
    root.innerHTML =
      '<div class="drop-scrim"></div>' +
      '<div class="drop-stage">' +
        '<div class="drop-plate" aria-hidden="true"></div>' +
        '<div class="panel-head drop-head">' +
          '<span class="drop-titles"><span class="drop-kicker">Joining</span> ' +
          '<b class="drop-title" id="drop-title"></b></span>' +
          '<span class="drop-genre"></span>' +
        '</div>' +
        '<div class="panel-body drop-body">' +
          '<div class="drop-cab">' +
            '<div class="drop-window">' +
              '<div class="drop-strip"></div>' +
              '<div class="drop-shade" aria-hidden="true"></div>' +
              '<div class="drop-glass" aria-hidden="true"></div>' +
              '<i class="drop-pay drop-pay-l" aria-hidden="true"></i><i class="drop-pay drop-pay-r" aria-hidden="true"></i>' +
              '<span class="drop-chip drop-live"><i class="dot"></i><span class="drop-live-text"></span></span>' +
              '<span class="drop-chip drop-count"></span>' +
              '<div class="drop-flash" aria-hidden="true"></div>' +
            '</div>' +
          '</div>' +
          '<div class="drop-pips" aria-hidden="true"></div>' +
          '<dl class="drop-facts">' +
            '<div class="drop-fact drop-fact-map"><dt>Map</dt><dd><b class="drop-f-map"></b><small class="drop-f-map2"></small></dd></div>' +
            '<div class="drop-fact"><dt>Server</dt><dd><b class="drop-f-server"></b><small class="drop-f-server2"></small></dd></div>' +
            '<div class="drop-fact"><dt>Players</dt><dd><b class="drop-f-players"></b><small class="drop-f-players2"></small><small class="drop-meter"><i></i></small></dd></div>' +
            '<div class="drop-fact"><dt class="drop-f-roundlabel">Round</dt><dd><b class="drop-f-round"></b><small class="drop-f-round2"></small></dd></div>' +
          '</dl>' +
          '<div class="drop-foot">' +
            '<span class="drop-status" id="drop-status" role="status" aria-live="polite"></span>' +
            '<span class="drop-bar" aria-hidden="true"><i></i></span>' +
            '<span class="drop-actions">' +
              '<button type="button" class="btn small drop-cancel">Cancel</button>' +
              '<button type="button" class="btn go drop-go"><span class="drop-go-label">Drop in</span></button>' +
            '</span>' +
          '</div>' +
        '</div>' +
      '</div>';
    doc.body.appendChild(root);
    var q = function (s) { return root.querySelector(s); };
    var d = {
      root: root, stage: q('.drop-stage'), win: q('.drop-window'), strip: q('.drop-strip'),
      title: q('.drop-title'), kicker: q('.drop-kicker'), genre: q('.drop-genre'),
      live: q('.drop-live-text'), liveChip: q('.drop-live'), count: q('.drop-count'),
      pips: q('.drop-pips'), flash: q('.drop-flash'),
      fMap: q('.drop-f-map'), fMap2: q('.drop-f-map2'), fServer: q('.drop-f-server'),
      fServer2: q('.drop-f-server2'), fPlayers: q('.drop-f-players'), fPlayers2: q('.drop-f-players2'), meter: q('.drop-meter i'),
      fRoundLabel: q('.drop-f-roundlabel'), fRound: q('.drop-f-round'), fRound2: q('.drop-f-round2'),
      status: q('.drop-status'), bar: q('.drop-bar i'), cancel: q('.drop-cancel'), go: q('.drop-go'),
      goLabel: q('.drop-go-label'), frames: []
    };
    for (var i = 0; i < 3; i++) {
      var f = el('div', 'drop-frame');
      var name = el('span', 'drop-fname');
      f.appendChild(name);
      d.strip.appendChild(f);
      d.frames.push({ node: f, name: name, k: null, src: '' });
    }
    d.cancel.addEventListener('click', function () { cancel(); });
    d.go.addEventListener('click', function () { hurry(); });
    d.win.addEventListener('click', function () { hurry(); });
    root.addEventListener('keydown', function (event) {
      if (!run) return;
      if (event.key === 'Escape') { event.preventDefault(); cancel(); }
      else if (event.key === 'Tab') trapTab(event);
    });
    return d;
  }

  function trapTab(event) {
    var list = [drop.cancel, drop.go].filter(function (b) { return !b.disabled && b.offsetParent; });
    if (!list.length) return;
    var i = list.indexOf(doc.activeElement);
    event.preventDefault();
    list[(i + (event.shiftKey ? -1 : 1) + list.length) % list.length].focus();
  }

  // -------------------------------------------------------------- reel
  /* Frame k of the reel: 0 is the world's own picture, then a shuffled
     run of its maps (each lap shuffled again, never the same map twice in
     a row) -- until the answer comes, when the frame it will stop on is
     made the destination. */
  function makeSequence(count) {
    var seq = ['card'];
    var last = -1;
    function lap() {
      var order = [];
      for (var i = 0; i < count; i++) order.push(i);
      for (var j = order.length - 1; j > 0; j--) {
        var r = Math.floor(Math.random() * (j + 1));
        var t = order[j]; order[j] = order[r]; order[r] = t;
      }
      if (order.length > 1 && order[0] === last) order.push(order.shift());
      last = order[order.length - 1];
      return order;
    }
    return {
      at: function (k) {
        if (k <= 0) return 'card';
        if (!count) return 'card';
        while (seq.length <= k) Array.prototype.push.apply(seq, lap());
        return seq[k];
      },
      set: function (k, v) { this.at(k + 1); seq[k] = v; },
      fix: function (k, dest) {
        // the frames either side of the landing are never the map itself,
        // so the one on the line is unmistakable
        this.at(k + 2);
        seq[k] = dest;
        for (var s = -1; s <= 1; s += 2) {
          var n = k + s;
          if (n > 0 && seq[n] === dest && count > 1) seq[n] = (dest + 1 + Math.floor(Math.random() * (count - 1))) % count;
        }
      }
    };
  }

  function mapAt(r, v) { return v === 'card' ? null : (r.reel.maps || [])[v] || null; }

  function frameLook(r, v) {
    // what a frame shows: the sheet first (one picture for the lot), then
    // the map's own picture, then a placeholder in the world's colours
    var reel = r.reel, sheet = reel.sheet;
    var full = v === 'card' ? (reel.card || r.cardPic) : ((mapAt(r, v) || {}).img || '');
    var idx = !sheet ? -1 : (v === 'card' ? sheet.card : (mapAt(r, v) || {}).sheet);
    if (sheet && sheet.url && sheet.ok && idx >= 0) {
      var n = sheet.n || 1;
      return { sheet: true, url: sheet.url, pos: n > 1 ? (idx / (n - 1)) * 100 : 0, n: n, full: full };
    }
    return { sheet: false, url: full, full: full };
  }

  function paintFrame(r, f, k) {
    var v = r.seq.at(k);
    var key = k + ':' + v + ':' + (r.sheetOk ? 1 : 0);
    if (f.k === key) return;
    f.k = key;
    f.v = v;
    var look = frameLook(r, v);
    var node = f.node;
    node.classList.remove('is-full', 'is-blank', 'is-hit');
    var old = node.querySelector('canvas');
    if (old) node.removeChild(old);
    var url = look.url;
    if (look.sheet) {
      node.style.backgroundImage = 'url("' + url + '")';
      node.style.backgroundSize = '100% ' + (look.n * 100) + '%';
      node.style.backgroundPosition = '0 ' + look.pos + '%';
    } else if (url) {
      node.style.backgroundImage = 'url("' + url + '")';
      node.style.backgroundSize = 'cover';
      node.style.backgroundPosition = '50% 50%';
    } else {
      node.style.backgroundImage = '';
      node.classList.add('is-blank');
    }
    f.src = url;
    var map = mapAt(r, v);
    f.name.textContent = map ? map.name : r.reel.name;
    node.classList.toggle('is-card', v === 'card');
    // as the reel slows, the frames you can read swap to full size
    if (look.sheet && look.full && r.sharp) sharpen(r, f, look.full, key);
  }

  /* a map with no picture yet: its live diorama, drawn into the frame it
     landed on (static/js/ui/thumbs.js) */
  function diorama(r, f, v) {
    var T3 = window.Thumbs;
    var src = v === 'card' ? { kind: r.reel.kind, script: r.reel.script } : mapAt(r, v);
    if (!T3 || !T3.renderWorld || !src || !src.kind) return;
    var cv = el('canvas', 'drop-dio');
    cv.width = 960;
    cv.height = 540;
    f.node.appendChild(cv);
    var paint = function () { try { T3.renderWorld(cv, src.kind, null); } catch (e) {} };
    if (src.script && T3.loadScript && !(T3.worldScenes || {})[src.kind]) T3.loadScript(src.script).then(paint, paint);
    else paint();
  }

  function sharpen(r, f, url, key) {
    picture(url).then(function (img) {
      if (!img || f.k !== key || !run || run !== r) return;
      f.node.style.backgroundImage = 'url("' + url + '")';
      f.node.style.backgroundSize = 'cover';
      f.node.style.backgroundPosition = '50% 50%';
      f.node.classList.add('is-full');
    });
  }

  function place(r, p, v) {
    var pitch = r.pitch;
    var base = Math.floor(p);
    for (var i = 0; i < 3; i++) {
      var k = base - 1 + i;
      var f = drop.frames[((k % 3) + 3) % 3];
      paintFrame(r, f, k);
      var y = (k - p) * pitch;
      f.node.style.transform = 'translate3d(0,' + y.toFixed(2) + 'px,0)';
      f.node.classList.toggle('is-near', Math.abs(k - p) < 0.5);
    }
    // a little motion blur: two faint copies trail each frame at speed
    var speed = Math.abs(v || 0);
    var ghost = clamp(speed * pitch * 0.0055, 0, pitch * 0.09);
    var alpha = clamp((speed - 2.5) / 12, 0, 0.42);
    drop.strip.style.setProperty('--drop-ghost', ghost.toFixed(1) + 'px');
    drop.strip.style.setProperty('--drop-ghost-o', alpha.toFixed(3));
    // the pip of the map on the line
    var onLine = r.seq.at(Math.round(p));
    if (onLine !== r.pipOn) {
      if (r.pipOn != null && r.pipEls[r.pipOn]) r.pipEls[r.pipOn].classList.remove('on');
      if (onLine !== 'card' && r.pipEls[onLine]) r.pipEls[onLine].classList.add('on');
      r.pipOn = onLine;
      if (!r.landedAt) {
        var m = mapAt(r, onLine);
        drop.count.textContent = m ? 'Map ' + (onLine + 1) + ' of ' + r.reel.maps.length : plural(r.reel.maps.length, 'map');
      }
    }
  }

  // Cubic Hermite: from (p0, v0) to (p1, 0) over d seconds
  function hermite(p0, m0, p1, s) {
    var s2 = s * s, s3 = s2 * s;
    return (2 * s3 - 3 * s2 + 1) * p0 + (s3 - 2 * s2 + s) * m0 + (-2 * s3 + 3 * s2) * p1;
  }
  function hermiteV(p0, m0, p1, s, d) {
    var s2 = s * s;
    return ((6 * s2 - 6 * s) * p0 + (3 * s2 - 4 * s + 1) * m0 + (-6 * s2 + 6 * s) * p1) / d;
  }

  function tick() {
    var r = run;
    if (!r || r.dead) return;
    var t = now();
    var p = r.p, v = r.v;
    if (r.mode === 'spin') {
      var e = (t - r.spinAt) / 1000, a = T.accel / 1000;
      if (e <= 0) { p = 0; v = 0; }
      else if (e < a) { v = T.vmax * e / a; p = 0.5 * T.vmax * e * e / a; }
      else { v = T.vmax; p = 0.5 * T.vmax * a + T.vmax * (e - a); }
      // brake once the answer is in and it has spun long enough to read
      if (r.answer && (r.skip || e >= a + T.cruise / 1000)) brakeFrom(r, p, v, t);
    }
    if (r.mode === 'brake') {
      var s = clamp((t - r.brakeAt) / r.brakeMs, 0, 1);
      p = hermite(r.b0, r.bm, r.b1, s);
      v = hermiteV(r.b0, r.bm, r.b1, s, r.brakeMs / 1000);
      if (!r.sharp && s > 0.35) { r.sharp = true; drop.frames.forEach(function (f) { f.k = null; }); }
      if (s >= 1) { r.mode = 'settle'; r.settleAt = t; clack(r); }
    }
    if (r.mode === 'settle') {
      var u = (t - r.settleAt) / 1000;
      var amp = r.b1 - r.land;
      p = r.land + amp * Math.exp(-u / 0.075) * Math.cos(u * 2 * Math.PI / 0.3);
      v = 0;
      if (u * 1000 >= T.settle) { p = r.land; r.mode = 'still'; landed(r); }
    }
    r.p = p; r.v = v;
    if (r.mode !== 'idle') place(r, p, v);
    if (r.mode !== 'still' && r.mode !== 'idle') r.raf = requestAnimationFrame(tick);
  }

  function brakeFrom(r, p, v, t) {
    var dest = r.dest;
    var want = Math.max(v, 4) * (T.brake / 1000) / 2.6;
    // (never closer than three frames on: the frame it stops on, and its
    // neighbours, are not on screen yet when they are chosen)
    var land = r.skip ? Math.floor(p) + 3 : Math.max(Math.ceil(p + want), Math.floor(p) + 3);
    r.land = land;
    r.seq.fix(land, dest);
    r.b0 = p;
    r.b1 = land + (r.skip ? T.over * 0.5 : T.over);
    var dist = r.b1 - p;
    var ms = r.skip ? 380 : clamp(2.6 * dist / Math.max(v, 1) * 1000, 650, 1500);
    r.brakeMs = ms;
    r.bm = Math.min(Math.max(v, 1) * ms / 1000, 2.9 * dist);
    r.brakeAt = t;
    r.mode = 'brake';
    // the frames it will slow through, fetched at full size now
    for (var k = Math.floor(p) + 1; k <= land + 1; k++) {
      var look = frameLook(r, r.seq.at(k));
      if (look.full) picture(look.full);
    }
    say(r, 'landing');
    // the server and the round are known now; the map waits for the stop
    fillFacts(r, false);
  }

  function clack(r) {
    drop.root.classList.add('is-clack');
    setTimeout(function () { if (drop) drop.root.classList.remove('is-clack'); }, 520);
  }

  // ------------------------------------------------------------ words
  function setText(node, text) { if (node.textContent !== text) node.textContent = text; }

  function say(r, phase) {
    var a = r.answer, w = r.reel;
    if (phase === 'seek') {
      setText(drop.live, w.pocket ? 'Shuffling the maps' : 'Finding your server');
      setText(drop.status, w.pocket ? 'Seeing which map is live\u2026' : 'Finding you a server in ' + w.name + '\u2026');
    } else if (a && a.pocket && phase !== 'exit') {
      setText(drop.live, a.live && a.area && a.live.map === a.area.id ? 'Live map' : 'Your pick');
      setText(drop.status, phase === 'landed' ? 'Dropping you into ' + (a.area ? a.area.name : w.name) + '.' : 'Nearly there\u2026');
    } else if (phase === 'landing' && a) {
      setText(drop.live, a.fresh ? 'Opening server #' + a.instance : 'Server #' + a.instance + ' \u00b7 ' + a.round.count + '/' + a.round.max + ' playing');
      setText(drop.status, a.fresh ? 'Opening a fresh round\u2026' : 'Found you a seat\u2026');
    } else if (phase === 'landed' && a) {
      var map = a.area ? a.area.name : w.name;
      setText(drop.status, 'Dropping you into ' + map + (a.fresh ? ' \u2014 a fresh round, server #' : ' \u2014 server #') + a.instance + '.');
    } else if (phase === 'exit') {
      setText(drop.status, 'Loading ' + w.name + '\u2026');
    }
  }

  function roundFact(a) {
    var r = a.round || {}, w = a.world || {};
    if (a.fresh) return { dt: (w.id === 'last_light' ? 'Wave' : 'Round'), dd: w.id === 'last_light' ? '1' : 'New', sub: 'You open it' };
    if (r.wave) return { dt: 'Wave', dd: String(r.wave), sub: w.round_label || '' };
    var parts = String(r.summary || '').split(' \u00b7 ').filter(function (x) {
      return x && !(a.area && x === a.area.name);
    });
    if (parts.length && /^\d+\s*-\s*\d+$/.test(parts[0])) {
      var sc = parts[0].split('-');
      return { dt: 'Score', dd: sc[0].trim() + ' \u2013 ' + sc[1].trim(), sub: w.round_label || '' };
    }
    var m = parts.length ? /^(Round|Wave) (\d+)$/.exec(parts[0]) : null;
    if (m) {
      return { dt: m[1], dd: m[2], sub: parts.slice(1).join(' \u00b7 ') || (m[1] === 'Wave' ? (w.round_label || '') : (r.phase || '')) };
    }
    if (parts.length) return { dt: 'Round', dd: parts[0], sub: parts.slice(1).join(' \u00b7 ') };
    return { dt: 'Round', dd: String(r.round || 1), sub: r.phase || '' };
  }

  /* The facts under the reel: the server, its players and its round as
     soon as the answer is in (while the reel is still slowing), the map
     only once the reel has stopped on it. */
  function fillFacts(r, withMap) {
    var a = r.answer, maps = r.reel.maps || [];
    var idx = -1;
    if (a.area) for (var i = 0; i < maps.length; i++) if (maps[i].id === a.area.id) idx = i;
    if (withMap) {
      setText(drop.fMap, a.area ? a.area.name : 'Picked as you join');
      setText(drop.fMap2, idx >= 0 ? 'Map ' + (idx + 1) + ' of ' + maps.length : (maps.length ? plural(maps.length, 'map') + ' in rotation' : ''));
      setText(drop.count, idx >= 0 ? 'Map ' + (idx + 1) + ' of ' + maps.length : plural(maps.length, 'map'));
      drop.root.classList.add('has-map');
    }
    setText(drop.fServer, a.pocket ? 'Right here' : '#' + a.instance);
    setText(drop.fServer2, a.pocket ? 'On this device' : a.fresh ? 'New round' : 'Live now');
    var count = a.round.count || 0, max = a.round.max || (a.world && a.world.max_players) || 0;
    setText(drop.fPlayers, max ? count + ' / ' + max : String(count));
    setText(drop.fPlayers2, a.pocket ? 'playing now' : count ? '+ you' : 'You\u2019re first in');
    drop.meter.style.width = (max ? clamp(count / max * 100, 0, 100) : 0) + '%';
    var rf = roundFact(a);
    setText(drop.fRoundLabel, rf.dt);
    setText(drop.fRound, rf.dd);
    setText(drop.fRound2, rf.sub);
    drop.root.classList.add('has-facts');
  }

  // ------------------------------------------------------------ flow
  function open(link) {
    var world = link.getAttribute('data-play');
    var inst = link.getAttribute('data-play-instance') || '';
    if (!drop) drop = build();
    var origin = originOf(link, world);
    var box = link.closest('[data-play-box]') || link;
    var reel = reels[world] || {
      world: world, name: link.getAttribute('data-play-name') || box.getAttribute('data-m-name') || 'this world',
      genre: link.getAttribute('data-play-genre') || '', card: '', maps: []
    };
    var r = run = {
      world: world, inst: inst, link: link, origin: origin, reel: reel, mode: 'idle',
      p: 0, v: 0, seq: makeSequence((reel.maps || []).length), pipEls: [], pipOn: null,
      cardPic: originPicture(origin), openedAt: now(), reduced: reduced(), sharp: false
    };
    // the world's colours, for the stage's glow and ring (from the card,
    // else from the reel once it is in)
    var styleFrom = link.closest('[style*="--wc-a"]');
    var cs = styleFrom ? styleFrom.style : null;
    r.domColors = !!(cs && cs.getPropertyValue('--wc-a'));
    paintColors(r.domColors ? ['--wc-a', '--wc-b', '--wc-c'].map(function (n) { return cs.getPropertyValue(n).trim(); }) : reel.colors);
    drop.root.className = 'drop' + (r.reduced ? ' is-still' : '');
    drop.root.hidden = false;
    drop.title.textContent = reel.name;
    drop.genre.textContent = reel.genre || '';
    drop.kicker.textContent = 'Joining';
    // (an empty bar runs a stripe while the reel looks for the server)
    drop.bar.style.transition = '';
    drop.bar.style.width = '';
    drop.go.disabled = false;
    drop.cancel.disabled = false;
    setText(drop.goLabel, 'Drop in');
    [drop.fMap, drop.fMap2, drop.fServer, drop.fServer2, drop.fPlayers, drop.fPlayers2, drop.fRound, drop.fRound2].forEach(function (n) { n.textContent = ''; });
    drop.fRoundLabel.textContent = 'Round';
    drop.meter.style.width = '0%';
    say(r, 'seek');
    setReel(r, reel);
    r.lastFocus = doc.activeElement;
    doc.documentElement.classList.add('drop-open');
    measure(r);
    place(r, 0, 0);
    rise(r);
    try { drop.go.focus({ preventScroll: true }); } catch (e) { drop.go.focus(); }

    // ask where Load would put us; the reel spins while the answer comes
    var body = { world_id: world };
    if (/^\d+$/.test(inst)) body.instance = inst;
    var asking = window.Site && Site.post ? Site.post('/api/game/destination', body)
      : fetch('/api/game/destination', {
        method: 'POST', body: JSON.stringify(body),
        headers: { 'Content-Type': 'application/json', 'X-CSRF-Token': BH.csrf || '', 'X-Requested-With': 'fetch' }
      }).then(function (x) { return x.json(); });
    var waited = setTimeout(function () { if (run === r && !r.answer) fail(r, null); }, T.patience);
    asking.then(function (res) {
      clearTimeout(waited);
      if (run !== r) return;
      if (!res || !res.ok) { fail(r, res); return; }
      answer(r, res);
    }, function () { clearTimeout(waited); if (run === r) fail(r, null); });
    if (!reels[world]) prefetch(world).then(function (rl) { if (rl && run === r && !r.answer) setReel(r, rl); });

    if (r.reduced) return;
    r.spinAt = r.openedAt + T.open * 0.72;
    r.mode = 'spin';
    r.raf = requestAnimationFrame(tick);
  }

  function paintColors(list) {
    ['--wc-a', '--wc-b', '--wc-c'].forEach(function (name, i) {
      var v = list && list[i];
      if (v && /^#[0-9a-fA-F]{3,8}$/.test(v)) drop.root.style.setProperty(name, v);
      else drop.root.style.removeProperty(name);
    });
  }

  function setReel(r, reel) {
    r.reel = reel;
    if (!r.domColors && reel.colors && reel.colors.length) paintColors(reel.colors);
    var n = (reel.maps || []).length;
    if (r.seq && r.seqCount !== n) { r.seq = makeSequence(n); r.seqCount = n; }
    drop.title.textContent = reel.name;
    if (reel.genre) drop.genre.textContent = reel.genre;
    // the pips: one light per map
    drop.pips.textContent = '';
    r.pipEls = [];
    r.pipOn = null;
    for (var i = 0; i < n; i++) { var pip = el('i'); drop.pips.appendChild(pip); r.pipEls.push(pip); }
    drop.pips.style.setProperty('--drop-pips', n);
    drop.count.textContent = n ? plural(n, 'map') : '';
    // the sheet is used once it has loaded (until then, the frames' own
    // pictures or the placeholders)
    r.sheetOk = false;
    if (reel.sheet && reel.sheet.url) {
      reel.sheet.ok = false;
      picture(reel.sheet.url).then(function (img) {
        if (!img) return;
        reel.sheet.ok = true;
        if (run === r) { r.sheetOk = true; drop.frames.forEach(function (f) { f.k = null; }); if (r.mode === 'idle' || r.mode === 'still') place(r, r.p, 0); }
      });
    }
    if (reel.card) picture(reel.card);
    // no sheet: the maps' own pictures, all of them (the reel shows them all)
    if (!reel.sheet) (reel.maps || []).forEach(function (m) { picture(m.img); });
    drop.frames.forEach(function (f) { f.k = null; });
  }

  function answer(r, res) {
    r.answer = res;
    if (res.reel) setReel(r, res.reel);
    var maps = r.reel.maps || [];
    var dest = 'card';
    if (res.area) for (var i = 0; i < maps.length; i++) if (maps[i].id === res.area.id) dest = i;
    r.dest = dest;
    // the map it lands on, at full size, as early as possible
    var landPic = dest === 'card' ? (r.reel.card || r.cardPic) : (maps[dest].img || '');
    if (landPic) picture(landPic);
    say(r, 'landing');
    // a world with no maps has nothing to spin through
    if (!maps.length) r.reduced = true;
    if (r.reduced) { fillFacts(r, false); stillLanding(r); return; }
    if (r.mode === 'idle') { r.spinAt = now(); r.mode = 'spin'; r.raf = requestAnimationFrame(tick); }
  }

  /* Less motion: no spin -- the world's picture dips out and the map's
     comes up in its place */
  function stillLanding(r) {
    r.mode = 'still';
    cancelAnimationFrame(r.raf);
    r.sharp = true;
    var land = Math.floor(r.p) + 1;
    r.land = land;
    r.seq.fix(land, r.dest);
    var go = function () {
      if (run !== r) return;
      r.p = land;
      drop.frames.forEach(function (f) { f.k = null; });
      place(r, land, 0);
      drop.root.classList.remove('is-fade');
      landed(r, true);
    };
    var landPic = frameLook(r, r.dest).full;
    drop.root.classList.add('is-fade');
    // (the map's picture first, so it comes up whole)
    Promise.race([picture(landPic), new Promise(function (res) { setTimeout(res, 700); })])
      .then(function () { setTimeout(go, 180); });
  }

  function landed(r, still) {
    if (r.landedAt) return;
    r.landedAt = now();
    drop.strip.style.setProperty('--drop-ghost-o', '0');
    if (r.pipOn != null && r.pipEls[r.pipOn]) r.pipEls[r.pipOn].classList.add('hit');
    // the landed frame, always at full size (or, with no picture yet, the
    // map's live diorama)
    var f = drop.frames[((r.land % 3) + 3) % 3];
    var look = frameLook(r, r.seq.at(r.land));
    if (look.full) sharpen(r, f, look.full, f.k);
    else diorama(r, f, r.seq.at(r.land));
    f.node.classList.add('is-hit');
    fillFacts(r, true);
    say(r, 'landed');
    drop.root.classList.add('is-landed');
    drop.kicker.textContent = r.answer.fresh ? 'Opening' : 'Joining';
    setText(drop.goLabel, 'Drop in now');
    var hold = still ? T.reducedHold : (r.hurried ? T.holdQuick : T.hold);
    // the bar fills while the map is up; then the Game View opens
    drop.bar.style.transition = 'none';
    drop.bar.style.width = '0%';
    void drop.bar.offsetWidth;
    requestAnimationFrame(function () {
      drop.bar.style.transition = 'width ' + hold + 'ms linear';
      drop.bar.style.width = '100%';
    });
    r.leaveTimer = setTimeout(function () { leave(r); }, hold);
  }

  function hurry() {
    var r = run;
    if (!r || r.leaving) return;
    if (r.failed) { close(); return; }
    if (r.landedAt) { clearTimeout(r.leaveTimer); leave(r); return; }
    r.hurried = true;
    if (r.mode === 'spin') r.skip = true;
    if (r.reduced && r.answer) { /* already fading in */ }
  }

  function leave(r) {
    if (run !== r || r.leaving) return;
    r.leaving = true;
    drop.go.disabled = true;
    drop.cancel.disabled = true;
    say(r, 'exit');
    drop.root.classList.add('is-exit');
    var go = r.answer && r.answer.go;
    setTimeout(function () {
      if (run !== r) return;
      if (go && /^\/[a-z0-9_]+\?/.test(go)) window.location.assign(go);
      else window.location.assign(r.link.getAttribute('href'));
    }, r.reduced ? 60 : T.exit);
  }

  function fail(r, res) {
    r.failed = true;
    r.mode = 'idle';
    cancelAnimationFrame(r.raf);
    r.p = 0;
    place(r, 0, 0);
    var msg = (res && res.error) || 'The server did not answer. Check your connection and try again.';
    drop.root.classList.add('is-failed');
    setText(drop.live, 'Could not join');
    setText(drop.status, msg);
    setText(drop.goLabel, 'Close');
    drop.cancel.disabled = true;
    try { drop.go.focus({ preventScroll: true }); } catch (e) {}
  }

  function cancel() {
    var r = run;
    if (!r || r.leaving) return;
    close();
  }

  function close() {
    var r = run;
    if (!r) return;
    run = null;
    r.dead = true;
    cancelAnimationFrame(r.raf);
    clearTimeout(r.leaveTimer);
    var root = drop.root;
    var shot = r.origin && r.origin.el;
    function done() {
      root.hidden = true;
      root.className = 'drop';
      doc.documentElement.classList.remove('drop-open');
      if (shot) shot.classList.remove('drop-lifted');
      if (r.lastFocus && r.lastFocus.focus) { try { r.lastFocus.focus({ preventScroll: true }); } catch (e) {} }
    }
    if (reduced() || !root.animate) { done(); return; }
    root.classList.add('is-closing');
    sink(r, done);
  }

  // ------------------------------------------------------- the rise
  function measure(r) {
    var rect = drop.win.getBoundingClientRect();
    r.pitch = rect.height + gapOf();
    r.winRect = rect;
  }
  function gapOf() {
    var g = parseFloat(window.getComputedStyle(drop.strip).getPropertyValue('--drop-gap'));
    return isNaN(g) ? 8 : g;
  }

  function flipFrom(r) {
    var o = r.origin.el.getBoundingClientRect(), w = drop.win.getBoundingClientRect();
    if (!o.width || !w.width) return null;
    if (r.origin.box) {
      return [
        { transform: 'translate(' + (o.left - w.left) + 'px,' + (o.top - w.top) + 'px) scale(' + (o.width / w.width) + ',' + (o.height / w.height) + ')', borderRadius: '6px' },
        { transform: 'none' }
      ];
    }
    var cx = o.left + o.width / 2 - (w.left + w.width / 2), cy = o.top + o.height / 2 - (w.top + w.height / 2);
    return [
      { transform: 'translate(' + cx + 'px,' + cy + 'px) scale(' + Math.max(0.12, o.width / w.width) + ')', opacity: 0 },
      { transform: 'none', opacity: 1 }
    ];
  }

  function rise(r) {
    if (r.reduced || !drop.win.animate) { drop.root.classList.add('is-in'); return; }
    var from = flipFrom(r);
    if (r.origin.box) r.origin.el.classList.add('drop-lifted');
    drop.root.classList.add('is-in');
    if (from) {
      drop.win.style.transformOrigin = '0 0';
      if (!r.origin.box) drop.win.style.transformOrigin = '50% 50%';
      drop.win.animate(from, { duration: T.open, easing: 'cubic-bezier(.2,.9,.25,1)' });
    }
  }

  function sink(r, done) {
    var from = flipFrom(r);
    var anim = null;
    if (from) {
      drop.win.style.transformOrigin = r.origin.box ? '0 0' : '50% 50%';
      anim = drop.win.animate([from[1], from[0]], { duration: 260, easing: 'cubic-bezier(.4,0,.6,1)', fill: 'forwards' });
    }
    setTimeout(function () { if (anim) anim.cancel(); done(); }, 250);
  }

  // ---------------------------------------------------------- wiring
  function playLink(target) {
    var link = target && target.closest ? target.closest('a[data-play]') : null;
    return link && link.getAttribute('data-play') ? link : null;
  }

  doc.addEventListener('click', function (event) {
    if (event.defaultPrevented || event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    var link = playLink(event.target);
    if (!link || !BH.user) return;
    event.preventDefault();
    if (run) return;
    open(link);
  });

  // the reel's pictures start loading as the pointer heads for Load
  function lean(event) {
    var link = playLink(event.target);
    if (link && BH.user) prefetch(link.getAttribute('data-play'));
  }
  doc.addEventListener('pointerover', lean, { passive: true });
  doc.addEventListener('focusin', lean);

  window.addEventListener('resize', function () {
    if (run && drop) { measure(run); place(run, run.p, 0); }
  });
  // back from the Game View (the page restored as it was left): no stage
  window.addEventListener('pageshow', function (event) {
    if (event.persisted && run) {
      var r = run;
      run = null;
      r.dead = true;
      drop.root.hidden = true;
      drop.root.className = 'drop';
      doc.documentElement.classList.remove('drop-open');
      if (r.origin && r.origin.el) r.origin.el.classList.remove('drop-lifted');
    }
  });

  window.BHShuffle = { prefetch: prefetch, timing: T, open: function (link) { if (!run) open(link); } };
})();
