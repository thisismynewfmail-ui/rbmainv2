/* CLOUD ANGLER -- the lost things, how everything moves, and what gets in the
   way.  (The guide for maps at the top of cloud_angler.js says how to use it.) */
(function (global) {
  'use strict';
  var PK = global.PK, CA = PK.CA = PK.CA || {}, W = CA.World.prototype, T = CA.T;
  var clamp = PK.clamp, TAU = PK.TAU, PI = Math.PI, HALF = PI / 2;
  var abs = Math.abs, min = Math.min, max = Math.max, sin = Math.sin, cos = Math.cos;
  var X = PK.xf, shade = PK.color.shade;

  // ================================================================= fitting
  /* A thing is built standing on y = 0 at whatever size suits its maker; here
     it is centred and brought to ``size`` studs across (its longer side). */
  CA.fit = function (parts, size) {
    var q = PK.Kit.measure(parts), k = size / max(q.size[0], q.size[1], 0.01);
    var cx = (q.lo[0] + q.hi[0]) / 2, cy = (q.lo[1] + q.hi[1]) / 2, cz = (q.lo[2] + q.hi[2]) / 2;
    return parts.map(function (p) {
      var o = {}, i;
      for (i in p) o[i] = p[i];
      o.p = [(p.p[0] - cx) * k, (p.p[1] - cy) * k, (p.p[2] - cz) * k];
      o.s = [p.s[0] * k, p.s[1] * k, p.s[2] * k];
      return o;
    });
  };
  /* what a function builds, as a list of parts */
  CA.parts = function (fn, seed) { var b = PK.kit(seed || 3); fn(b); return b.parts; };

  /* ready-made things to stamp, one of each a run */
  W.stock = function (key, make) {
    var s = this.stock_ || (this.stock_ = {});
    return s[key] || (s[key] = this.g.prefab(make()));
  };
  W.thingOf = function (id) {
    var l = this.def.things, i;
    for (i = 0; i < l.length; i++) if (l[i].id === id) return l[i];
    return null;
  };
  /* the look of a lost thing */
  W.looks = function (def) {
    return this.stock('t:' + def.id, function () { return CA.fit(CA.parts(def.build), def.size); });
  };

  // ================================================================== the tags
  var TAG = CA.TAG = {
    common: { c: '#fff1d2', ink: '#b98f55', n: 1 }, uncommon: { c: '#58cf62', ink: '#1f7a34', n: 2 }, rare: { c: '#3f9dff', ink: '#1b4f9c', n: 3 },
    sock: { c: '#ffffff', ink: '#e8503a', n: 0 }, big: { c: '#a565ea', ink: '#5b2a92', n: 0 }, legend: { c: '#ffce3a', ink: '#a86a00', n: 0 }
  };
  function tagParts(kind) {
    var q = TAG[kind] || TAG.common, l = [], i;
    l.push({ t: 'box', p: [0, 0, 0], s: [1.1, 1.3, 0.14], c: q.c, glow: 0.35 }, { t: 'tri', p: [0, 0.9, 0], s: [1.1, 0.52, 0.14], c: q.c, glow: 0.35 },
           { t: 'cyl', p: [0, 0.74, 0.02], s: [0.3, 0.16, 0.3], c: q.ink, r: [HALF, 0, 0] }, { t: 'box', p: [-0.3, 1.36, -0.02], s: [0.09, 0.95, 0.09], c: '#c9a877', r: [0, 0, 0.55] });
    for (i = 0; i < q.n; i++) l.push({ t: 'box', p: [0, 0.18 - i * 0.32, 0.08], s: [0.74, 0.16, 0.06], c: q.ink });
    if (kind === 'sock') for (i = -1; i < 2; i++) l.push({ t: 'box', p: [i * 0.36, -0.12, 0.08], s: [0.17, 1.02, 0.05], c: q.ink });
    if (kind === 'big') l.push({ t: 'bowtie', p: [0, -0.1, 0.12], s: [1, 0.62, 0.16], c: '#ffd95e', glow: 0.3 });
    if (kind === 'legend') l.push({ t: 'star', p: [0, -0.12, 0.12], s: [1, 1, 0.16], c: '#ffffff', glow: 0.7 });
    return l;
  }
  /* never seen before: a white tag that wants to know */
  function askParts() {
    return [{ t: 'box', p: [0, 0, 0], s: [1.5, 1.75, 0.16], c: '#ffffff', glow: 0.6, dec: PK.Kit.sign('?', '#ffffff', '#e8503a', 0.86) },
            { t: 'tri', p: [0, 1.16, 0], s: [1.5, 0.58, 0.16], c: '#ffffff', glow: 0.6 },
            { t: 'cyl', p: [0, 1, 0.02], s: [0.32, 0.18, 0.32], c: '#e8503a', r: [HALF, 0, 0] }, { t: 'box', p: [-0.3, 1.66, -0.02], s: [0.09, 0.95, 0.09], c: '#c9a877', r: [0, 0, 0.55] }];
  }
  W.tagOf = function (kind, unknown) {
    return unknown ? this.stock('tag?', askParts) : this.stock('tag:' + kind, function () { return tagParts(kind); });
  };

  // ================================================================= the socks
  /* Sixteen odd socks make eight pairs, and a pair's pattern is what your line
     is knitted in: [the leg, the pattern, the toe], and what the pattern is. */
  CA.SOCKS = [
    { key: 'dots', maps: ['puddle_street', 'straight_through'], c: ['#e8382f', '#ffffff', '#b3231d'], name: 'Red with white dots' },
    { key: 'mon', maps: ['prize_allotments', 'whole_week'], c: ['#3fa04a', '#f5ffd8', '#2b7736'], name: 'Green, says MON' },
    { key: 'bubbles', maps: ['seven_baths', 'where_balloons_go'], c: ['#49b8f2', '#ffffff', '#2b86c4'], name: 'Sky blue, white bubbles' },
    { key: 'hoops', maps: ['school_roof', 'noisy_neighbours'], c: ['#22252e', '#ffffff', '#22252e'], name: 'Black and white hoops' },
    { key: 'tartan', maps: ['loch_nothing', 'blink_on_sea'], c: ['#c4342c', '#1f3f36', '#f2c83a'], name: 'Red tartan' },
    { key: 'suns', maps: ['carousel_nine', 'careful_wishing'], c: ['#ffd23a', '#ff8a2a', '#f0a81e'], name: 'Yellow with little suns' },
    { key: 'flakes', maps: ['fridge_light', 'big_morris'], c: ['#a8e2fb', '#ffffff', '#5fb4dc'], name: 'Ice blue, snowflakes' },
    { key: 'argyle', maps: ['giants_pocket', 'two_twinings'], c: ['#d8a028', '#7a3b2c', '#f3dfae'], name: 'Mustard argyle' }
  ];
  CA.sockOf = function (map) {
    for (var i = 0; i < CA.SOCKS.length; i++) if (CA.SOCKS[i].maps.indexOf(map) >= 0) return CA.SOCKS[i];
    return CA.SOCKS[0];
  };
  /* one sock, knitted: about 5 tall */
  CA.sock = function (b, s) {
    var A = s.c[0], B = s.c[1], C = s.c[2], i, put = function (x, y, w, h, c, t, r) { b.add(t || 'box', x, y, 0.62, w, h, 0.12, c, r ? { r: [0, 0, r] } : null); };
    b.up('stocking', 0, 0, 0, 3.6, 5.2, 1.1, A);
    b.box(-0.45, 4.35, 0, 2.05, 0.95, 1.3, s.key === 'hoops' ? B : C, { t: 'rbox' });
    b.add('sph', 1.25, 0.72, 0, 1.15, 1.25, 1.16, C); b.add('sph', -0.86, 0.95, 0, 1.0, 1.1, 1.14, C);
    if (s.key === 'dots' || s.key === 'bubbles') [[-0.9, 3.7], [0.05, 3.3], [-0.75, 2.6], [0.1, 2.2], [-0.35, 1.5], [0.55, 1.15]].forEach(function (p, n) { b.add('sph', p[0], p[1], 0.5, s.key === 'dots' ? 0.5 : 0.3 + n % 3 * 0.16, s.key === 'dots' ? 0.5 : 0.3 + n % 3 * 0.16, 0.24, B); });
    else if (s.key === 'hoops') for (i = 0; i < 4; i++) b.box(-0.42, 1.55 + i * 0.75, 0, 1.75, 0.34, 1.16, B);
    else if (s.key === 'mon') b.sign('MON', -0.45, 2.3, 0.56, 1.5, 1.1, 0.14, B, A);
    else if (s.key === 'tartan') { for (i = 0; i < 3; i++) b.box(-0.42, 1.7 + i * 0.95, 0, 1.75, 0.22, 1.14, B); put(-0.82, 2.8, 0.2, 2.7, B); put(-0.05, 2.8, 0.2, 2.7, B); put(-0.44, 2.8, 0.09, 2.7, C); }
    else if (s.key === 'suns') [[-0.8, 3.6], [0, 2.7], [-0.6, 1.8], [0.5, 1.1]].forEach(function (p) { put(p[0], p[1], 0.62, 0.62, B, 'star'); });
    else if (s.key === 'flakes') [[-0.7, 3.5], [0, 2.5], [-0.5, 1.6], [0.6, 1]].forEach(function (p) { put(p[0], p[1], 0.8, 0.8, B, 'snowflake'); });
    else for (i = 0; i < 3; i++) { put(-0.42, 3.6 - i * 0.95, 0.72, 0.72, i % 2 ? C : B, 'box', PI / 4); }
  };

  // ================================================================ the movers
  /* Where a thing is at a moment of the run's clock: nothing here remembers
     anything, so everybody's sky is the same.  o.mv holds the numbers. */
  function saw(t, every) { return PK.mod(t, every) / every; }
  CA.movers = {
    still: function (o) { o.x = o.x0; o.d = o.d0; },
    hover: function (o, t) { var m = o.mv; o.x = o.x0; o.d = o.d0 + sin(t * TAU / (m.per || 3) + (m.p || 0)) * (m.a || 0.5); o.roll = sin(t * TAU / (m.per || 3) * 0.5 + (m.p || 0)) * 0.09; },
    /* a pendulum; with ``rope`` it hangs from something and leans as it goes */
    swing: function (o, t, w) {
      var m = o.mv, a = t * TAU / (m.per || 3) + (m.p || 0), e = w.half - 1;
      o.x = clamp(o.x0 + sin(a) * m.a, -e, e); o.d = o.d0 - (1 - cos(a * 2)) * 0.25 * min(1.6, m.a * 0.2); o.roll = -cos(a) * 0.05 + sin(a) * min(0.5, m.a * 0.06) * (m.lean === undefined ? 1 : m.lean);
      o.face = cos(a) >= 0 ? 1 : -1;
    },
    /* straight across and round again */
    drift: function (o, t, w) { var m = o.mv, R = w.half + 7; o.x = PK.mod(o.x0 + (m.p || 0) + R + m.v * t, 2 * R) - R; o.d = o.d0 + sin(t * 1.7 + (m.p || 0)) * 0.35; o.face = m.v < 0 ? -1 : 1; o.roll = sin(t * 2 + (m.p || 0)) * 0.06; },
    /* along a floor and back, with a think at each end */
    walk: function (o, t) {
      var m = o.mv, run = 2 * m.a / m.v, all = 2 * (run + 0.4), u = PK.mod(t + (m.p || 0), all), k;
      if (u < run) { k = u / run; o.face = 1; } else if (u < run + 0.4) { k = 1; o.face = 1; } else if (u < 2 * run + 0.4) { k = 1 - (u - run - 0.4) / run; o.face = -1; } else { k = 0; o.face = -1; }
      o.step = (u < run || (u > run + 0.4 && u < 2 * run + 0.4)) ? 1 : 0;
      o.x = o.x0 + (k * 2 - 1) * m.a; o.d = o.d0;
    },
    orbit: function (o, t) { var m = o.mv, a = t * TAU / (m.per || 4) + (m.p || 0); o.x = o.x0 + cos(a) * m.a; o.d = o.d0 + sin(a) * (m.b || m.a); o.face = sin(a) > 0 ? -1 : 1; },
    /* up out of a hole and back: ``a`` high, up for 1.2 s in every ``per`` */
    pop: function (o, t) {
      var m = o.mv, up = m.up || 1.2, u = PK.mod(t + (m.p || 0), m.per || 4) / up;
      o.x = o.x0 + (m.side || 0) * clamp(u, 0, 1); o.out = u < 1 ? sin(u * PI) : 0; o.d = o.d0 - o.out * m.a; o.roll = u < 1 ? u * TAU * (m.spin || 0) : 0; o.soon = u > 1 && (m.per || 4) / up - u < 0.66;
    },
    /* one of a file, nose to tail */
    queue: function (o, t, w) { var m = o.mv, R = w.half + 6 + m.n * (m.gap || 2), s = m.v < 0 ? -1 : 1; o.x = s * (PK.mod((m.p || 0) + abs(m.v) * t - o.i * (m.gap || 2), 2 * R) - R); o.d = o.d0 - abs(sin(t * 7 + o.i)) * 0.3; o.face = s; o.step = 1; },
    /* one of a V of five that comes over every so often */
    flock: function (o, t, w) {
      var m = o.mv, s = m.v < 0 ? -1 : 1, k = o.i - ((m.n || 5) - 1) / 2, x = -(w.half + 8) + abs(m.v) * PK.mod(t + (m.p || 0), m.every || 9) - abs(k) * 2.3;
      o.x = s * x; o.d = o.d0 + k * 1.7 + sin(t * 2.2 + o.i) * 0.25; o.face = s; o.roll = 0;
    },
    /* a cloud in a temper: warns for 0.8 s, then strikes for a quarter */
    zap: function (o, t) {
      var m = o.mv, u = PK.mod(t + (m.p || 0), m.per || 4.2);
      o.x = o.x0 + sin(t * 0.5 + (m.p || 0)) * (m.a || 2); o.d = o.d0; o.warn = u < 0.8 ? u / 0.8 : 0; o.on = u >= 0.8 && u < 1.05 ? 1 : 0;
    },
    /* a ring of sound growing from where it is */
    ring: function (o, t) { var m = o.mv, u = PK.mod(t + (m.p || 0), m.per || 2) / (m.up || 0.9); o.x = o.x0; o.d = o.d0; o.grow = u < 1 ? u * (m.a || 9) : -1; }
  };
  void saw;

  // =============================================================== in the world
  /* One thing, or one bother, with somewhere to be. */
  CA.entity = function (w, id, x, d, q) {
    var def = typeof id === 'string' ? w.thingOf(id) : id, e = {
      kind: q.kind || 'thing', id: def.id || 'own', def: def, x0: x, d0: d, x: x, d: d, roll: 0, yaw: 0, face: 1, i: 0, here: true, taken: false, hit: false,
      mv: { k: 'hover', p: x * 1.7 + d }, size: def.size || 3, seed: abs(x * 13.7 + d * 3.1), near: 9, k: 1
    }, i;
    if (e.kind === 'thing') {
      e.tag = def.tag; e.lot = q.lot || 1; e.kg = def.kg * e.lot; e.val = (CA.WORTH[def.tag] || 50) * e.lot;
      e.whopper = e.lot > 1.4 && def.tag !== 'big'; if (e.whopper) e.size *= 1.25;
      e.fresh = !w.demo && w.known && !w.known(def.id);
    }
    for (i in q) e[i] = q[i];
    e.r = q.r || def.r || e.size * 0.46;
    return e;
  };

  /* The dice: what is lost where, this run.  ``spots`` are the places a map
     would like things to be; the rest is anywhere sensible. */
  W.deal = function (seed) {
    var w = this, def = w.def, r = PK.rng((seed ^ 0x51ed) >>> 0), every = def.every || 9, spots = (def.spots || []).slice(), used = [], d, s, i, x, o;
    var top = w.half - 3;
    function clear(px, pd, apart) {
      var k, f, h;
      for (k = 0; k < w.floors.length; k++) {
        f = w.floors[k];
        if (abs(f.d - pd) < 3.2) return false;
        if (f.soft || pd < f.d - 12 || pd > f.d + 7) continue;
        for (h = 0; h < f.holes.length; h++) if (abs(f.holes[h].x - px) < 4 + f.holes[h].w * 0.2) return false;
      }
      for (k = used.length - 1; k >= 0 && k > used.length - 9; k--) if (abs(used[k][0] - px) < apart && abs(used[k][1] - pd) < apart) return false;
      return true;
    }
    for (d = 22; d < T.deep - 6; d += every * r.range(0.72, 1.28)) {
      s = null;
      var near = spots.filter(function (q) { return !q.used && abs(abs(q[1]) - d) < every * 0.62; });
      if (near.length && r() < 0.85) { s = r.pick(near); s = spots[spots.indexOf(s)]; }
      if (s) { s.used = true; x = s[0]; o = { spot: s }; used.push([x, abs(s[1])]); w.lose(r, x, abs(s[1]), s); continue; }
      for (i = 0; i < 14; i++) { x = r.range(-top, top); if (clear(x, d, 5)) break; }
      if (i >= 14) continue;
      used.push([x, d]);
      w.lose(r, x, d, null);
    }
    spots.forEach(function (q) { q.used = false; });
    w.bothers(r, clear);
    w.sortEnts();
  };
  /* one lost thing at a place: which, how heavy, and what it is doing there */
  W.lose = function (r, x, d, spot) {
    var w = this, def = w.pick(r, d, spot), m, how, u = r(), q;
    if (!def) return null;
    how = spot && spot[2] ? r.pick(String(spot[2]).split(' ')) : def.tag === 'big' ? 'hover' : def.air === 'paws' ? r.pick(['hover', 'swing']) : u < 0.5 ? 'hover' : u < 0.75 ? 'drift' : 'swing';
    m = how === 'sit' ? { k: 'still' } : how === 'drift' ? { k: 'drift', v: r.range(3, 6) * r.sign(), p: r() * 40 } : how === 'swing' ? { k: 'swing', a: r.range(2, 5), per: r.range(2.6, 4), p: r() * TAU }
      : how === 'walk' ? { k: 'walk', a: r.range(3, 5), v: r.range(3, 5), p: r() * 5 } : { k: 'hover', per: r.range(2.6, 3.4), p: r() * TAU, a: def.tag === 'big' ? 0.35 : 0.5 };
    q = CA.entity(w, def, x, d, { mv: m, lot: clamp(Math.exp(0.22 * r.gauss()), 0.6, 1.8) });
    if (how === 'sit') { q.d0 = d - q.r * 0.98; q.sits = true; }
    w.ents.push(q);
    return q;
  };
  /* which of the map's twelve turns up at this depth */
  W.pick = function (r, d, spot) {
    var w = this, bag = [], per = { common: 58, uncommon: 26, rare: 9, sock: 2.5, big: 4.5 }, all = w.def.things, luck = w.luck || {}, by = {}, total = 0, i, t, k, at;
    if (spot && spot[3]) { t = r.pick(String(spot[3]).split(' ')); t = w.thingOf(t); if (t && t.tag !== 'legend') return t; }
    for (i = 0; i < all.length; i++) {
      t = all[i];
      if (t.tag === 'legend' || !CA.inBand(t.band, d) || (t.tag === 'big' && d < 90) || (t.tag === 'sock' && w.socked)) continue;
      if (t.when && !t.when(w)) continue;
      (by[t.tag] = by[t.tag] || []).push(t);
    }
    if (w.lure === 'lantern') per.rare = 13;
    if (r() < d / 900) { per.uncommon += per.common; per.common = 0; }
    for (k in by) { by[k].forEach(function (q) { var g = per[k] / by[k].length + (luck[q.id] || 0); bag.push([q, g]); total += g; }); }
    if (!bag.length || !total) { for (i = 0; i < all.length; i++) if (all[i].tag === 'common') bag.push([all[i], 1]); }
    at = r.weighted(bag);
    if (at && at.tag === 'sock') w.socked = true;
    return at;
  };
  CA.inBand = function (band, d) {
    if (!band || band === 'any') return true;
    for (var i = 0; i < band.length; i++) { var q = CA.BANDS[band[i]]; if (q && d >= q[0] - 4 && d < q[1]) return true; }
    return false;
  };

  // =============================================================== in the way
  /* The map's own bothers where it wants them, and enough of its regulars in
     between to keep it interesting: one for so many studs, by difficulty. */
  W.bothers = function (r, clear) {
    var w = this, def = w.def, gap = def.foeEvery || [0, 32, 28, 26, 24, 22][def.difficulty || 2], d, q, i, x, own = (def.foes || []).map(function (f) { return abs(f.d); });
    (def.foes || []).forEach(function (f) { w.foe(f, r); });
    if (!def.fill || !def.fill.length) return;
    for (d = 34; d < T.deep - 14; d += gap * r.range(0.7, 1.3)) {
      if (w.floors.some(function (f) { return abs(f.d - d) < 5; }) || own.some(function (k) { return abs(k - d) < 7; })) continue;
      q = def.fill.filter(function (f) { return CA.inBand(f.band, d); });
      if (!q.length) continue;
      q = r.pick(q);
      for (i = 0; i < 8; i++) { x = r.range(4 - w.half, w.half - 4); if (clear(x, d, 4)) break; }
      if (i >= 8 && q.k !== 'drift') continue;
      var o = {}, k;
      for (k in q) o[k] = q[k];
      o.x = x; o.d = d;
      w.foe(o, r);
    }
  };
  /* one bother (or a flock or a file of them), as a map writes it */
  W.foe = function (f, r) {
    var w = this, dress = typeof f.dress === 'string' ? CA.DRESS[f.dress] : f.dress, n = f.k === 'flock' ? f.n || 5 : f.k === 'queue' ? f.n || 6 : 1, i, k, m, e, made = [];
    r = r || w.rng;
    if (!dress) return made;
    m = { k: f.k || 'hover', p: f.p === undefined ? r() * 40 : f.p };
    for (k in f) if (!/^(dress|x|d|band|r|size|soft|only|touch|kind|there|test|z)$/.test(k)) m[k] = f[k];
    if (m.k === 'drift' && !m.v) m.v = r.range(6, 10);
    if (m.k === 'drift' && f.v && !f.way && r() < 0.5) m.v = -m.v;
    if (m.k === 'swing') { if (!m.a) m.a = r.range(5, 9); if (!m.per) m.per = r.range(2.4, 3.6); }
    if (m.k === 'orbit' && !m.a) m.a = r.range(3, 6);
    m.n = n;
    for (i = 0; i < n; i++) {
      e = CA.entity(w, dress, f.x || 0, abs(f.d), { kind: f.kind || 'foe', mv: m, i: i });
      ['soft', 'only', 'touch', 'there', 'test', 'r', 'size', 'z'].forEach(function (q) { if (f[q] !== undefined) e[q] = f[q]; else if (dress[q] !== undefined) e[q] = dress[q]; });
      if (m.k === 'zap' && !e.test) e.test = zapped;
      if (m.k === 'ring' && !e.test) e.test = ringed;
      w.ents.push(e); made.push(e);
    }
    return made;
  };
  function zapped(m) { return this.on && abs(m.x - this.x) < 1.5 && m.d > this.d && m.d < this.d + 17; }
  function ringed(m) { if (this.grow < 0.6) return false; var q = Math.hypot(m.x - this.x, m.d - this.d); return abs(q - this.grow) < 0.9; }

  /* A bird for any map: ``q`` is its colours and its size.  Flying, facing the
     way it goes, beating its wings (glide: how much it does not bother). */
  CA.bird = function (g, x, y, z, face, t, q, roll) {
    var s = q.s || 1, f = sin(t * (q.beat || 9)) * (1 - (q.glide || 0) * (0.5 + 0.5 * sin(t * 0.9))), m = X.make(x, y + f * -0.12 * s, z, 0, face < 0 ? PI : 0, (roll || 0) * 1, s), O = { glow: q.glow || 0.1 };
    function put(kind, px, py, pz, sx, sy, sz, c, rx, ry, rz) { g.pushXf(kind, X.mul(m, X.make(px, py, pz, rx || 0, ry || 0, rz || 0, sx, sy, sz)), c, 1, 0, 0, O.glow); }
    put('sph', 0, 0, 0, 2.5, 1.35, 1.3, q.body); put('sph', 0.15, -0.22, 0, 1.9, 0.95, 1.16, q.belly || q.body);
    put('box', -1.4, 0.12, 0, 0.9, 0.24, 0.8, q.tip || q.wing, 0, 0, 0.25);
    var nk = q.neck || 0.5;
    put('cyl', 1.05 + nk * 0.42, 0.45 + nk * 0.3, 0, 0.42, 0.7 + nk, 0.42, q.collar || q.head || q.body, 0, 0, -0.85);
    put('sph', 1.35 + nk * 0.86, 0.72 + nk * 0.62, 0, 0.86, 0.74, 0.74, q.head || q.body);
    put('cone', 1.98 + nk * 0.86, 0.64 + nk * 0.62, 0, 0.34, 0.72, 0.36, q.beak || '#f28a2a', 0, 0, -HALF);
    put('sph', 1.5 + nk * 0.86, 0.84 + nk * 0.62, 0.32, 0.17, 0.2, 0.1, '#17191f'); put('sph', 1.5 + nk * 0.86, 0.84 + nk * 0.62, -0.32, 0.17, 0.2, 0.1, '#17191f');
    for (var k = -1; k < 2; k += 2) {
      var u = X.mul(m, X.make(-0.05, 0.3, k * 0.4, -k * f * 0.95, 0, 0)), v = X.mul(u, X.make(0, 0, k * 1.25, -k * f * 0.55, 0, 0));
      g.pushXf('box', X.mul(u, X.make(0, 0, k * 0.65, 0, 0, 0, 1.15, 0.2, 1.4)), q.wing, 1, 0, 0, O.glow);
      g.pushXf('box', X.mul(v, X.make(-0.12, 0, k * 0.6, 0, k * 0.2, 0, 0.86, 0.16, 1.3)), q.tip || q.wing, 1, 0, 0, O.glow);
    }
  };

  /* Clothes for bothers any map may use: {size, r, build} for a thing that is
     stamped, or {size, r, draw(g, o, w, y)} for one that moves by itself. */
  CA.DRESS = {
    goose: { id: 'goose', size: 4, r: 1.35, noise: 'honk', draw: function (g, o, w, y) { CA.bird(g, o.x, y, 0, o.face, w.t + o.i * 0.37, { s: 0.95, body: '#f7f5ee', belly: '#ffffff', wing: '#d9d4c6', tip: '#2b2e36', head: '#23262e', collar: '#23262e', beak: '#ffb81e', neck: 1.15, beat: 8.5, glide: 0.3 }, o.roll); } },
    gull: { id: 'gull', size: 4, r: 1.3, noise: 'squeak', draw: function (g, o, w, y) { CA.bird(g, o.x, y, 0, o.face, w.t + o.seed, { s: 0.95, body: '#fafaf6', wing: '#9fb0c2', tip: '#23262e', beak: '#ffc02e', neck: 0.3, beat: 6.5, glide: 0.75 }, o.roll); } },
    crow: { id: 'crow', size: 3.6, r: 1.25, noise: 'squeak', draw: function (g, o, w, y) { CA.bird(g, o.x, y, 0, o.face, w.t + o.seed, { s: 0.9, body: '#2a2c38', wing: '#1d1f29', tip: '#14151c', beak: '#ffc02e', neck: 0.35, beat: 8 }, o.roll); } },
    kite: { id: 'kite', size: 5.2, r: 1.55, noise: 'whoosh', draw: function (g, o, w, y) {
      var a = o.roll * 0.9 + sin(w.t * 2.6 + o.seed) * 0.08, i, px = o.x, py = y, m = X.make(o.x, y, 0, 0, sin(w.t * 1.7 + o.seed) * 0.35, a, 1), c = ['#f7c832', '#e8433a', '#23262e'];
      function put(kind, x, q, z, sx, sy, sz, col, rz) { g.pushXf(kind, X.mul(m, X.make(x, q, z, 0, 0, rz || 0, sx, sy, sz)), col, 1, 0, 0, 0.15); }
      put('box', 0, 0, 0, 2.35, 2.35, 0.16, c[0], PI / 4); put('box', 0, 0.42, 0.06, 1.6, 1.6, 0.12, c[1], PI / 4);
      put('box', 0, 0, 0.12, 0.16, 3.3, 0.1, c[2]); put('box', 0, 0.1, 0.12, 3.2, 0.16, 0.1, c[2]);
      put('sph', -0.42, 0.62, 0.2, 0.42, 0.52, 0.16, '#ffffff'); put('sph', 0.42, 0.62, 0.2, 0.42, 0.52, 0.16, '#ffffff'); put('sph', -0.34, 0.56, 0.28, 0.2, 0.26, 0.1, '#17191f'); put('sph', 0.34, 0.56, 0.28, 0.2, 0.26, 0.1, '#17191f');
      put('box', -0.45, 1.02, 0.24, 0.6, 0.13, 0.1, '#17191f', -0.4); put('box', 0.45, 1.02, 0.24, 0.6, 0.13, 0.1, '#17191f', 0.4);
      py -= 1.7; px += sin(a) * 1.7;
      for (i = 0; i < 4; i++) { var qx = px + sin(w.t * 3.2 - i * 0.9 + o.seed) * 0.55 - o.face * 0.2, qy = py - 1; g.rod([px, py, 0], [qx, qy, 0], 0.09, '#fff6e2'); g.shape('bowtie', qx, qy, 0, 0.95, 0.6, 0.2, i % 2 ? '#e8433a' : '#23262e', { rz: sin(w.t * 4 + i) * 0.5 }); px = qx; py = qy; }
    } },
    basket: { id: 'basket', size: 8, r: 2.1, noise: 'boing', build: function (b) { b.put('balloon', 0, 0, 0, { col: '#f7c832', seed: 4 }); b.add('sph', 0, 9.4, 4.7, 5.4, 1.5, 1, '#23262e'); } },
    /* one small cloud in a temper: the whole column under it glows first */
    storm: { id: 'storm', size: 5.4, r: 1.9, noise: 'thunder', build: function (b) {
      [[-1.9, 1.6, 2.6], [0, 2.1, 3.3], [1.9, 1.5, 2.5], [0.6, 1.1, 2.6], [-0.9, 1, 2.4]].forEach(function (q, i) { b.add('sph', q[0], q[1], i > 2 ? 0.7 : 0, q[2], q[2] * 0.86, q[2] * 0.8, i % 2 ? '#4b5266' : '#5b6379'); });
      [-0.7, 0.7].forEach(function (x) { b.add('sph', x, 1.75, 1.68, 0.66, 0.6, 0.3, '#ffffff', { glow: 0.5 }); b.add('sph', x * 0.86, 1.68, 1.84, 0.26, 0.3, 0.14, '#17191f'); b.add('box', x, 2.18, 1.82, 0.95, 0.2, 0.14, '#17191f', { r: [0, 0, x > 0 ? 0.42 : -0.42] }); });
      b.add('box', 0, 0.98, 1.78, 0.9, 0.18, 0.12, '#17191f');
    } }
  };

  // ================================================================ the drawing
  /* the spiky plate behind everything you would rather not touch */
  function spikeMesh() {
    var n = 13, P = [0, 0, 0], N = [0, 0, 1], U = [0.5, 0.5], I = [], i, a, r;
    for (i = 0; i < n * 2; i++) { a = i / (n * 2) * TAU; r = i % 2 ? 0.385 : 0.5; P.push(cos(a) * r, sin(a) * r, 0); N.push(0, 0, 1); U.push(0.5 + cos(a) * r, 0.5 + sin(a) * r); I.push(0, i + 1, (i + 1) % (n * 2) + 1); }
    return { positions: new Float32Array(P), normals: new Float32Array(N), uvs: new Float32Array(U), indices: new Uint16Array(I) };
  }
  CA.meshes = function (g) { if (!g.meshes_.ca_spike) g.addMesh('ca_spike', spikeMesh()); };

  /* Everything that is near: its plate, itself, its tag. */
  W.drawEnts = function (g) {
    var w = this, L = w.ents, i, o, y, e = w.edge, up = w.phase === 'reel' || (w.phase === 'turn' && w.wash >= 0), k, lit, c;
    for (i = 0; i < L.length; i++) {
      o = L[i];
      if (o.taken || !o.here) continue;
      y = w.y(o.d);
      if (y < e.y0 - 9 || y > e.y1 + 9 || o.x < e.x0 - 9 || o.x > e.x1 + 9) continue;
      if (o.draw) { o.draw(g, o, w, y); continue; }
      if (o.kind === 'thing') {
        // the gold wash runs up the screen as the world turns round, and lights each one it passes
        lit = up ? clamp((w.wash * 170 - (w.turnAt + 24 - o.d)) / 9, 0, 1) : 0;
        o.pop = PK.approach(o.pop || 0, lit, 14, 1 / 60);
        k = 1 + 0.35 * sin(clamp(lit * PI, 0, PI));
        c = lit > 0.5 ? (o.fresh ? '#ffffff' : '#ffd23f') : '#ffffff';
        g.shape('disc', o.x, y, -1.7, o.r * 2.75 * k, o.r * 2.75 * k, 0.06, c, { a: 0.24 + lit * 0.42, glow: 1 });
        w.drawThing(g, o, o.x, y, 0, { roll: o.roll, k: k, glow: 0.12 + lit * 0.22 });
      } else {
        w.drawFoe(g, o, y);
      }
    }
  };
  /* one lost thing with its tag, at a place, turned and squashed as asked */
  W.drawThing = function (g, o, x, y, z, q) {
    var w = this, k = (q.k || 1) * o.size / (o.def.size || 3), pf = w.looks(o.def), m, tk, u;
    if (o.def.draw) o.def.draw(g, o, w, x, y, z, q);
    else {
      m = X.make(x, y, z, q.pitch || 0, (q.yaw || 0) + sin(w.t * 1.3 + o.seed) * 0.16, q.roll || 0, k * (q.sx || 1), k * (q.sy || 1), k);
      g.stampXf(pf, m, { glow: q.glow || 0, flash: q.flash || 0, a: q.a });
    }
    if (q.tag === 0) return;
    tk = q.tag || 1; u = o.r * 0.8 * k;
    g.stamp(w.tagOf(o.tag, o.fresh), x + u + 0.2, y + u * 0.7 - 0.5, z + 1.1, { rz: -0.4 + sin(w.t * 5 + o.seed) * 0.16, s: tk, cull: false });
    if (o.whopper) g.shape('flower', x - u, y + u, z + 1.2, 1.3, 1.3, 0.4, '#e8503a', { glow: 0.3, rz: w.t });
  };
  W.drawFoe = function (g, o, y) {
    var w = this, def = o.def, b = 0.5 + 0.5 * sin(w.t * 6 + o.seed), R = o.r * 3.1;
    if (!o.soft && !def.bare) g.shape('ca_spike', o.x, y, -1.75, R * (1 + b * 0.05), R * (1 + b * 0.05), 1, '#d31f35', { a: o.warn ? 0.75 : 0.4, glow: 1, rz: w.t * 0.35 + o.seed });
    if (def.draw) def.draw(g, o, w, y);
    else g.stamp(w.stock('f:' + def.id, function () { return CA.fit(CA.parts(def.build), def.size); }), o.x, y, o.z || 0, { rz: o.roll, sx: o.face < 0 && def.sided ? -1 : 1, s: o.size / (def.size || 3), glow: 0.12 });
    if (o.mv.k === 'zap' && (o.warn || o.on)) w.drawZap(g, o, y);
  };
  W.drawZap = function (g, o, y) {
    var w = this, s = w.s, k = o.on ? 1 : o.warn, i, x = o.x, q = y, nx;
    g.shape('box', o.x, y + s * 9.4, -1.2, o.on ? 2.6 : 2.2 + k * 0.5, 16, 0.1, o.on ? '#fff7c2' : '#ffd23f', { a: o.on ? 0.6 : 0.12 + 0.28 * k * (0.5 + 0.5 * sin(w.t * 30)), glow: 1 });
    if (o.on) for (i = 0; i < 6; i++) { nx = o.x + (Math.random() - 0.5) * 2.2; g.rod([x, q, 0.4], [nx, q + s * 2.8, 0.4], 0.42, '#ffffff', { glow: 1 }, 'box'); x = nx; q += s * 2.8; }
  };
})(typeof window !== 'undefined' ? window : globalThis);
