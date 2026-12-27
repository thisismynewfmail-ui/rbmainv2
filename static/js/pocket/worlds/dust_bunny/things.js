/* DUST BUNNY -- things: everything there is on a map, the ground they stand
   on, how they are laid out, bumped into, knocked over, rolled up and drawn.

   Sizes are true and never change: a map says how many centimetres a stud
   is, and that is that.  The ball grows; the picture is scaled round it. */
(function (global) {
  'use strict';
  var PK = global.PK, DB = PK.DB, X = PK.xf, W = DB.World.prototype;
  var TAU = Math.PI * 2, PI = Math.PI, clamp = PK.clamp, rgb = PK.color.rgb;
  var sin = Math.sin, cos = Math.cos, abs = Math.abs, min = Math.min, max = Math.max, sqrt = Math.sqrt;

  // ================================================================== sizes
  /* Which of the nine sizes something is: a size k thing is 0.6 to 1.2 balls
     wide.  Tall things count by their height, long ones by their length. */
  DB.classOf = function (w, h, d) {
    var eff = max(min(w, d), max(w, d) / 1.6, h / 2.6);
    return clamp(1 + Math.floor(Math.log(eff / 0.6) / Math.LN2 + 0.02), 1, DB.MAX);
  };
  function bounds(parts) {
    var lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9];
    parts.forEach(function (p) {
      var r = p.r, m = r ? X.make(0, 0, 0, r[0], r[1], r[2]) : null;
      for (var i = 0; i < 3; i++) {
        var e = m ? (abs(m[i * 4]) * p.s[0] + abs(m[i * 4 + 1]) * p.s[1] + abs(m[i * 4 + 2]) * p.s[2]) / 2 : p.s[i] / 2;
        lo[i] = min(lo[i], p.p[i] - e); hi[i] = max(hi[i], p.p[i] + e);
      }
    });
    return { lo: lo, hi: hi, w: hi[0] - lo[0], h: hi[1] - lo[1], d: hi[2] - lo[2] };
  }
  DB.bounds = bounds;

  // ================================================================== kinds
  /* What a map says about a kind of thing, made into something to stamp.
     The parts are kept between runs; only the prefabs are made afresh. */
  var LIBRARY = {};                              // map id -> {kinds, lay}
  function shelf(id) { return LIBRARY[id] || (LIBRARY[id] = { kinds: {}, lay: {} }); }

  function cook(spec, seed) {
    var b = PK.kit(seed), k = 1, q = {}, i;
    b.few = 1;
    if (spec.make) spec.make(b, PK.rng(seed));
    else {
      for (i in spec.o) q[i] = spec.o[i];
      q.seed = seed;
      b.put(spec.prop, 0, 0, 0, q);
    }
    var box = bounds(b.parts);
    if (spec.prop || spec.w || spec.h) {
      k = spec.k || (spec.w ? spec.w / max(box.w, box.d) : spec.h ? spec.h / box.h : 1);
    }
    if (k !== 1) {
      b.parts.forEach(function (p) { for (var j = 0; j < 3; j++) { p.p[j] *= k; p.s[j] *= k; } });
      ['w', 'h', 'd'].forEach(function (n) { box[n] *= k; });
      for (i = 0; i < 3; i++) { box.lo[i] *= k; box.hi[i] *= k; }
    }
    // studs are printed on the ground only: on a thing that shrinks they would swim
    b.parts.forEach(function (p) { delete p.st; delete p.mv; });
    b.parts.sort(function (a, c) { return max(c.s[0], c.s[1], c.s[2]) - max(a.s[0], a.s[1], a.s[2]); });
    return { parts: b.parts, box: box };
  }
  /* parts -> a prefab of our own: like the renderer's, biggest part first */
  function fab(parts) {
    return { list: parts.map(function (p) {
      var r = p.r || [0, 0, 0];
      return { kind: p.t || 'box', m: X.make(p.p[0], p.p[1], p.p[2], r[0], r[1], r[2], p.s[0], p.s[1], p.s[2]), c: rgb(p.c), hex: p.c, a: p.a === undefined ? 1 : p.a, st: 0,
               mat: PK.Gfx.MATERIAL[p.m] || 0, mn: p.m, glow: p.glow || 0, dec: p.decSlot || (p.dec ? Textures.decal(p.dec) : null), dw: p.dw, tint: p.tint, big: max(p.s[0], p.s[1], p.s[2]) };
    }) };
  }
  DB.fab = fab;

  function Kind(w, id, spec) {
    var kept = shelf(w.mapId).kinds, k = kept[id], n = spec.looks || 1, i, me = this;
    this.id = id; this.spec = spec; this.name = spec.name || id; this.fact = spec.fact || ''; this.body = spec.body || 'hard';
    this.tags = {}; (spec.tags || '').split(' ').forEach(function (t) { if (t) me.tags[t] = 1; });
    this.tints = spec.c ? (Array.isArray(spec.c) ? spec.c : [spec.c]) : null;
    this.rider = !!(spec.person || spec.animal);
    if (spec.person) {
      var h = spec.h || 170 / w.cm;
      this.w = this.d = h * 0.42; this.h = h; this.r = h * 0.2; this.looks = [];
    } else if (spec.animal) {
      if (!k) { k = kept[id] = { box: null, list: DB.animalList(spec.animal, spec.seed || 1, spec) }; }
      this.looks = [k.list]; this.w = k.list.w; this.h = k.list.h; this.d = k.list.d; this.r = (this.w + this.d) / 4;
    } else {
      if (!k) { k = kept[id] = []; for (i = 0; i < n; i++) k.push(cook(spec, (spec.seed || 3) + i * 17)); }
      this.looks = k.map(function (c) { return fab(c.parts); });
      var b = k[0].box;
      this.w = b.w; this.h = max(b.hi[1], 0.02); this.d = b.d; this.r = spec.r || (this.w + this.d) / 4;
    }
    this.s = spec.s || DB.classOf(this.w, this.h, this.d);
    this.measured = DB.classOf(this.w, this.h, this.d);
    this.flat = !!spec.flat;
    // what it is to bump into: boxes of its own, or a box if it is long, or a post
    this.shape = spec.shape || (max(this.w, this.d) > 1.7 * min(this.w, this.d) && !spec.r ? [[0, 0, this.w, this.d, 0, this.h]] : null);
    if (spec.panels) this.shape = null;
    this.panels = spec.panels || null;
  }
  DB.Kind = Kind;
  W.kind = function (id) {
    var k = this.kinds[id];
    if (k) return k;
    if (!this.def.kinds[id]) { if (!this['?' + id]) { this['?' + id] = 1; console.warn('dust_bunny: ' + this.mapId + ' has no kind called ' + id); } id = Object.keys(this.def.kinds)[0]; }
    return this.kinds[id] || (this.kinds[id] = new Kind(this, id, this.def.kinds[id]));
  };

  /* A puppet standing still, as a list to stamp: the crowd in the distance and
     everybody already on the ball but the newest few. */
  DB.puppetList = function (a) {
    a.solve();
    var out = [], limbs = a.b.limbs, at = X.invertRigid(X.make(a.pos[0], a.pos[1], a.pos[2], 0, 0, 0)), s = 1 / a.scale;
    for (var n in limbs) limbs[n].forEach(function (q) {
      var m = X.mul(X.make(0, 0, 0, 0, 0, 0, s), X.mul(at, X.mul(a.M[n], q.m)));
      out.push({ kind: q.kind, m: m, c: q.c, hex: PK.color.hex(q.c), a: q.a, st: 0, mat: q.mat, mn: ['', 'metal', 'neon', 'glass', 'grass'][q.mat], glow: 0, dec: q.dec, dw: q.dw, big: q.big, face: q.face });
    });
    out.sort(function (x, y) { return y.big - x.big; });
    return { list: out, w: 2.3, h: 5.4, d: 1.4 };
  };
  /* the platform's animals the same way: drawn once into a notebook */
  DB.animalList = function (kind, seed, spec) {
    var list = [], pen = {
      eye: [0, 5, 20], planes: [], time: 0, stats: {}, fx: null,
      sees: function () { return true; },
      pushRaw: function (t, px, py, pz, rx, ry, rz, sx, sy, sz, c, a, st, mat, glow, dec, dw) {
        list.push({ kind: t, m: X.make(px, py, pz, rx, ry, rz, sx, sy, sz), c: c.slice ? c.slice() : c, hex: PK.color.hex(c), a: a === undefined ? 1 : a, st: 0, mat: mat || 0,
                    mn: ['', 'metal', 'neon', 'glass', 'grass'][mat || 0], glow: glow || 0, dec: dec, dw: dw, big: max(sx, sy, sz) });
      },
      push: function (p) { list.push(fab([p]).list[0]); }
    };
    var A = PK.animal(kind, seed), i, lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9];
    if (!A) return { list: [], w: 2, h: 2, d: 3 };
    for (i = 0; i < 12; i++) A.go([0, 0, 0], 1 / 30, spec.want || {});
    A.draw(pen, spec.lod);
    list.forEach(function (p) {
      for (var j = 0; j < 3; j++) { var e = (abs(p.m[j * 4]) + abs(p.m[j * 4 + 1]) + abs(p.m[j * 4 + 2])) / 2, c = p.m[j * 4 + 3]; lo[j] = min(lo[j], c - e); hi[j] = max(hi[j], c + e); }
    });
    var h = hi[1] - lo[1], k = spec.h ? spec.h / h : spec.w ? spec.w / max(hi[0] - lo[0], hi[2] - lo[2]) : 1, fit = X.make(0, -lo[1] * k, 0, 0, 0, 0, k);
    list.forEach(function (p) { p.m = X.mul(fit, p.m); p.big *= k; });
    list.sort(function (x, y) { return y.big - x.big; });
    return { list: list, w: (hi[0] - lo[0]) * k, h: h * k, d: (hi[2] - lo[2]) * k, k: k };
  };

  // ================================================================= things
  var serial = 0;
  function Thing(w, k, x, y, z, yaw) {
    this.id = ++serial;
    this.k = k; this.s = k.s; this.x = x; this.y = y; this.z = z; this.yaw = yaw || 0; this.sc = 1; this.r = k.r; this.h = k.h;
    this.on = true; this.loose = 0; this.vx = 0; this.vy = 0; this.vz = 0; this.flying = false; this.hop = -9; this.lean = 0; this.tag = null; this.back = 0;
    this.look = 0; this.tint = null; this.live = false; this.lifted = null; this.alpha = 1; this.cols = null; this.ix = -1; this.rx = 0; this.rz = 0; this.wx = 0; this.wz = 0;
  }
  W.add = function (t) {
    var l = this.by[t.s] || (this.by[t.s] = []);
    t.ix = l.length; l.push(t); t.on = true;
    this.fit(t);
    if (t.live && this.active.indexOf(t) < 0) this.active.push(t);
    if (t.s >= this.ball0() + 2 && !t.live) this.stale[t.s] = 1;
    return t;
  };
  W.ball0 = function () { return this.ball ? this.ball.size : 1; };
  /* off the map: rolled up, or gone */
  W.take = function (t) {
    if (!t.on) return;
    var l = this.by[t.s], last = l.pop();
    if (last !== t) { l[t.ix] = last; last.ix = t.ix; }
    t.on = false;
    if (t.cols) t.cols.forEach(function (c) { c.dead = 1; });
    this.colsDead += t.cols ? t.cols.length : 0;
    if (t.lifted) { t.lifted.free(); t.lifted = null; } else if (t.s >= this.ball0() + 2 && !t.live) this.stale[t.s] = 1;
    if (t.walls) { t.walls.forEach(function (p) { p.g.free(); }); t.walls = null; }
    if (t.actor) t.actor = null;
  };
  /* a thing that changes size, or is told to stand somewhere else */
  W.resize = function (t, sc) {
    var s = clamp(t.k.s + Math.round(Math.log(sc) / Math.LN2), 1, DB.MAX), was = t.s;
    if (t.on && s !== was) { var l = this.by[was], last = l.pop(); if (last !== t) { l[t.ix] = last; last.ix = t.ix; } this.stale[was] = 1; }
    t.sc = sc; t.r = t.k.r * sc; t.h = t.k.h * sc;
    if (t.on && s !== was) { t.s = s; l = this.by[s] || (this.by[s] = []); t.ix = l.length; l.push(t); this.stale[s] = 1; }
    this.fit(t);
    return t;
  };
  W.move = function (t, x, z, y) {
    t.x = x; t.z = z; if (y !== undefined) t.y = y;
    if (t.cols) this.fit(t);
  };

  /* What it is to bump into, as boxes and posts on the map. */
  W.fit = function (t) {
    var w = this, k = t.k, cols = t.cols, c = cos(t.yaw), s = sin(t.yaw), shape = k.shape, sc = t.sc;
    if (k.flat) return;
    if (!cols) {
      cols = t.cols = [];
      var n = k.panels ? k.panels.reduce(function (a, p) { return a.concat((p.solid || []).map(function (q) { return { q: q, panel: p }; })); }, []) : (shape || [null]).map(function (q) { return { q: q }; });
      n.forEach(function (e) { var q = { t: t, q: e.q, panel: e.panel, dead: 0, s: 0 }; cols.push(q); w.cols.push(q); });
    }
    cols.forEach(function (o) {
      var q = o.q;
      o.s = t.s;
      if (!q) { o.r = t.r; o.x = t.x; o.z = t.z; o.y0 = t.y; o.y1 = t.y + t.h; o.y2 = o.y1; o.rad = t.r; return; }
      o.r = 0; o.x = t.x + (q[0] * c + q[1] * s) * sc; o.z = t.z + (-q[0] * s + q[1] * c) * sc; o.hw = q[2] / 2 * sc; o.hd = q[3] / 2 * sc; o.c = c; o.sn = s;
      o.y0 = t.y + q[4] * sc; o.y1 = t.y + q[5] * sc; o.y2 = q[6] === undefined ? o.y1 : t.y + q[6] * sc; o.rad = sqrt(o.hw * o.hw + o.hd * o.hd);
    });
  };

  // ================================================================= ground
  /* The base (everywhere) and the plates on it: rugs, kerbs, tables, ramps. */
  W.readGround = function () {
    var w = this, def = w.def;
    w.plates = [];
    (def.ground || []).forEach(function (q, i) {
      var y = q.y || 0;
      if (!y && q.y2 === undefined && !q.solid) return;
      w.plates.push({ x: q.x, z: q.z, hw: q.w / 2, hd: q.d / 2, r: q.round ? q.w / 2 : 0, c: cos(q.yaw || 0), sn: sin(q.yaw || 0), y0: -1e6, y1: y, y2: q.y2 === undefined ? y : q.y2,
                      rad: sqrt(q.w * q.w + q.d * q.d) / 2, plate: 1, q: q, n: i, dead: 0, s: 99 });
    });
    w.plates.forEach(function (p) { w.cols.push(p); });
    w.height = def.height ? function (x, z) { return def.height(x, z, w); } : null;
  };
  /* the top of the ground at a place, not counting anything higher than ``under`` */
  W.floorAt = function (x, z, under) {
    var y = this.height ? this.height(x, z) : 0, l = this.plates;
    if (under === undefined) under = 1e9;
    for (var i = 0; i < l.length; i++) {
      var p = l[i];
      if (p.dead) continue;
      var dx = x - p.x, dz = z - p.z;
      if (dx * dx + dz * dz > p.rad * p.rad) continue;
      if (p.r) { if (dx * dx + dz * dz > p.r * p.r) continue; } else {
        var lx = dx * p.c - dz * p.sn, lz = dx * p.sn + dz * p.c;
        if (abs(lx) > p.hw || abs(lz) > p.hd) continue;
        if (p.y2 !== p.y1) { var top = p.y1 + (p.y2 - p.y1) * (lz + p.hd) / (2 * p.hd); if (top > y && top <= under) y = top; continue; }
      }
      if (p.y1 > y && p.y1 <= under) y = p.y1;
    }
    return y;
  };

  /* The ground as it is drawn: one group for each size of stud, so that where
     you begin the studs are as fat as you are. */
  W.buildGround = function () {
    var w = this, def = w.def, packs = {}, r = PK.rng(PK.hash(w.mapId + 'ground'));
    function pack(pitch, base) {
      var key = pitch + (base ? 'b' : '');
      return packs[key] || (packs[key] = { pitch: pitch, parts: [], base: base });
    }
    function lay(q, base) {
      var P = q.pitch || 1, k = 1 / P, y = q.y || 0, y2 = q.y2 === undefined ? y : q.y2, t = q.t || (y ? min(y, 6 * P) : P), cs = Array.isArray(q.c) ? q.c : [q.c];
      var out = pack(P, base).parts, W0 = q.w * k, D0 = q.d * k, yaw = q.yaw || 0, c = cos(yaw), s = sin(yaw), lift = base ? 0 : (y ? 0 : 0.012 + 0.006 * (q.over || 0));
      var tilt = y2 !== y ? Math.atan2(y2 - y, q.d) : 0, len = tilt ? sqrt(q.d * q.d + (y2 - y) * (y2 - y)) * k : D0;
      function box(lx, lz, sx, sz, col, up) {
        // lx, lz from the plate's own middle, in studs of this pitch
        var h = t * k, cy = (y + y2) / 2 * k - h / 2 * cos(tilt) + (up || 0) + lift, py = cy, pz = lz;
        if (tilt) { pz = lz * cos(tilt); py = cy + lz * sin(tilt); pz += h / 2 * sin(tilt); }
        out.push({ t: q.round ? 'cyl' : 'box', p: [q.x * k + lx * c + pz * s, py, q.z * k - lx * s + pz * c], s: [sx, h, sz], r: yaw || tilt ? [-tilt, yaw, 0] : undefined, c: col, st: q.st === 0 ? 0 : 1, m: q.m });
      }
      var n, i, j, a, u = q.unit || 0;
      if (q.pattern === 'boards') {
        u = u || 5; n = Math.max(1, Math.round((q.along ? D0 : W0) / u));
        for (i = 0; i < n; i++) {
          a = PK.color.shade(cs[i % cs.length], (r() - 0.5) * 0.10);
          if (q.along) box(0, -len / 2 + (i + 0.5) * len / n, W0, len / n, a); else box(-W0 / 2 + (i + 0.5) * W0 / n, 0, W0 / n, len, a);
        }
      } else if (q.pattern === 'checks') {
        u = u || 5; n = Math.max(1, Math.round(W0 / u)); var m = Math.max(1, Math.round(len / u));
        for (i = 0; i < n; i++) for (j = 0; j < m; j++) box(-W0 / 2 + (i + 0.5) * W0 / n, -len / 2 + (j + 0.5) * len / m, W0 / n, len / m, cs[(i + j) % cs.length]);
      } else if (q.pattern === 'stripes') {
        u = u || 5; n = Math.max(1, Math.round((q.along ? len : W0) / u));
        for (i = 0; i < n; i++) if (q.along) box(0, -len / 2 + (i + 0.5) * len / n, W0, len / n, cs[i % cs.length]); else box(-W0 / 2 + (i + 0.5) * W0 / n, 0, W0 / n, len, cs[i % cs.length]);
      } else box(0, 0, W0, len, cs[0]);
    }
    var f = def.floor || {}, far = f.half || 60000;
    if (f !== 0 && !f.none) lay({ x: 0, z: 0, w: far * 2, d: far * 2, y: f.y || 0, c: f.c || '#6fae58', pitch: f.pitch || 64, m: f.m, t: 40 }, true);
    (def.ground || []).forEach(function (q) { if (!q.unseen) lay(q); });
    w.groundG = [];
    for (var key in packs) {
      var g = w.g.group(packs[key].parts, { cast: false });
      g.pitch = packs[key].pitch; g.base = packs[key].base;
      w.groundG.push(g);
    }
  };
  W.drawGround = function (g) {
    var S = this.S, l = this.groundG, x = -this.ax * S, y = -this.ay * S, z = -this.az * S;
    for (var i = 0; i < l.length; i++) {
      var q = l[i], k = S * q.pitch;
      // a patch laid flat on another is only worth drawing while its studs can be made out
      q.visible = q.base || k > 0.06;
      q.m = [k, 0, 0, x, 0, k, 0, y, 0, 0, k, z];
      if (q.gone) q.visible = false;
    }
    void g;
  };

  // ================================================================= layout
  /* The builder a map's lay(L) is handed.  Everything is in studs; L.in()
     opens a frame of its own (a village inside a village). */
  function Layout(w) {
    this.w = w; this.out = []; this.keeps = []; this.f = { x: 0, z: 0, yaw: 0, k: 1 }; this.rng = PK.rng(PK.hash(w.mapId + 'lay')); this.day = PK.rng((PK.hash('day') ^ w.ctx.daily) >>> 0);
    this.names = {};
  }
  var L = Layout.prototype;
  L.in = function (x, z, yaw, k, fn) {
    var was = this.f, c = cos(was.yaw), s = sin(was.yaw);
    this.f = { x: was.x + (x * c + z * s) * was.k, z: was.z + (-x * s + z * c) * was.k, yaw: was.yaw + (yaw || 0), k: was.k * (k || 1) };
    fn.call(this, this);
    this.f = was;
    return this;
  };
  L.spot = function (x, z) { var f = this.f, c = cos(f.yaw), s = sin(f.yaw); return [f.x + (x * c + z * s) * f.k, f.z + (-x * s + z * c) * f.k]; };
  /* one thing.  o: y, sc (a size of its own: 2, 4, 8 or a half), tint, look, tag, id, data, live, on (stand on whatever ground is there; the default) */
  L.one = function (kind, x, z, yaw, o) {
    o = o || {};
    var K = this.w.kind(kind), p = this.spot(x, z), sc = (o.sc || 1) * this.f.k, q = { kind: kind, x: p[0], z: p[1], yaw: (yaw || 0) + this.f.yaw, sc: sc, o: o };
    q.s = clamp(K.s + Math.round(Math.log(sc) / Math.LN2), 1, DB.MAX); q.r = K.r * sc; q.h = K.h * sc; q.K = K;
    q.y = o.y === undefined ? this.w.floorAt(q.x, q.z) : o.y * this.f.k;
    this.out.push(q);
    if (o.id) this.names[o.id] = q;
    return q;
  };
  function choose(L, kinds, i) { return Array.isArray(kinds) ? kinds[i % kinds.length] : kinds; }
  /* a line of n from a to c, bent by ``bend`` (a share of its length, to its left) */
  L.trail = function (kinds, n, x0, z0, x1, z1, bend, o) {
    var dx = x1 - x0, dz = z1 - z0, b = bend || 0, i;
    if (Array.isArray(kinds) && o && o.today) kinds = [this.day.pick(kinds)];
    for (i = 0; i < n; i++) {
      var t = n > 1 ? i / (n - 1) : 0.5, h = 4 * b * t * (1 - t);
      this.one(choose(this, kinds, i), x0 + dx * t + dz * h, z0 + dz * t - dx * h, (o && o.yaw !== undefined ? o.yaw : this.rng() * TAU), o);
    }
    return this;
  };
  /* along a line of points, ``gap`` apart */
  L.path = function (kinds, pts, gap, o) {
    var left = 0, n = 0;
    for (var i = 1; i < pts.length; i++) {
      var a = pts[i - 1], c = pts[i], len = Math.hypot(c[0] - a[0], c[1] - a[1]), t = left;
      while (t < len) { this.one(choose(this, kinds, n++), a[0] + (c[0] - a[0]) * t / len, a[1] + (c[1] - a[1]) * t / len, o && o.along ? Math.atan2(c[0] - a[0], c[1] - a[1]) : this.rng() * TAU, o); t += gap; }
      left = t - len;
    }
    return this;
  };
  L.heap = function (kinds, n, x, z, spread, o) {
    var K = this.w.kind(choose(this, kinds, 0)), s = spread || K.r * 2.2 * sqrt(n);
    for (var i = 0; i < n; i++) { var a = i * 2.39996 + this.rng() * 0.5, d = s * sqrt((i + 0.4) / n); this.one(choose(this, kinds, i), x + sin(a) * d, z + cos(a) * d, this.rng() * TAU, o); }
    return this;
  };
  L.ring = function (kinds, n, x, z, r, o) {
    for (var i = 0; i < n; i++) { var a = (o && o.from || 0) + i / n * TAU; this.one(choose(this, kinds, i), x + sin(a) * r, z + cos(a) * r, a + (o && o.out ? 0 : PI), o); }
    return this;
  };
  L.row = function (kinds, n, x, z, dx, dz, o) {
    for (var i = 0; i < n; i++) this.one(choose(this, kinds, i), x + dx * i, z + dz * i, o && o.yaw !== undefined ? o.yaw : 0, o);
    return this;
  };
  /* a roll-up: n strips lying end to end, each a flat thing ``step`` long */
  L.roll = function (kinds, n, x, z, yaw, step, o) {
    for (var i = 0; i < n; i++) this.one(choose(this, kinds, i), x + sin(yaw) * step * i, z + cos(yaw) * step * i, yaw, o);
    return this;
  };
  /* one of these, by today's dice: the same for everybody until midnight */
  L.today = function (list) { return this.day.pick(list); };
  /* leave this patch alone */
  L.keep = function (x, z, r, upto) { var p = this.spot(x, z); this.keeps.push([p[0], p[1], r * this.f.k, upto || 0]); return this; };
  L.count = function (s) { var n = 0; this.out.forEach(function (q) { if (q.s === s && !q.o.extra) n++; }); return n; };

  /* may a thing this wide lie here?  Clear of whatever is too big for the ball
     that will want it, of its own kind, and of the edges of the ground. */
  L.free = function (x, z, r, s) {
    var R = DB.rad(s), i, out = this.out;
    for (i = 0; i < this.keeps.length; i++) { var k = this.keeps[i]; if ((!k[3] || s <= k[3]) && Math.hypot(x - k[0], z - k[1]) < k[2] + r) return false; }
    var y = this.w.floorAt(x, z);
    if (abs(this.w.floorAt(x + r + R * 0.5, z) - y) > R * 0.4 || abs(this.w.floorAt(x - r - R * 0.5, z) - y) > R * 0.4 || abs(this.w.floorAt(x, z + r + R * 0.5) - y) > R * 0.4 || abs(this.w.floorAt(x, z - r - R * 0.5) - y) > R * 0.4) return false;
    for (i = 0; i < out.length; i++) {
      var q = out[i], dx = x - q.x, dz = z - q.z, d2 = dx * dx + dz * dz;
      if (q.K.flat) { if (d2 < (r + q.r) * (r + q.r) * 0.5) return false; continue; }
      if (q.s > s) {
        var shape = q.K.panels ? q.K.solids : q.K.shape, far = q.K.reach * q.sc + r + R * 1.4;
        if (d2 > far * far) continue;
        if (!shape) { var need = q.r + max(R * 1.05, r); if (d2 < need * need && y < q.y + q.h && y + R > q.y) return false; continue; }
        var c = cos(q.yaw), sn = sin(q.yaw), lx = (dx * c - dz * sn) / q.sc, lz = (dx * sn + dz * c) / q.sc, pad = max(R * 1.05, r) / q.sc;
        for (var j = 0; j < shape.length; j++) {
          var b = shape[j];
          if (q.y + b[4] * q.sc > y + R * 2.9 || q.y + b[5] * q.sc < y + 0.02) continue;
          if (abs(lx - b[0]) < b[2] / 2 + pad && abs(lz - b[1]) < b[3] / 2 + pad) return false;
        }
      } else if (q.s === s) { var n2 = (q.r + r) * 0.92; if (d2 < n2 * n2 && abs(q.y - y) < R) return false; }
      else if (d2 < (r + q.r * 0.5) * (r + q.r * 0.5) && r > q.r * 1.5 && s >= 4) return false;
    }
    return true;
  };

  /* Fill an area with what one size needs: trails that lead on from one to
     the next (so a chain can live), heaps where they meet, and the odd one as
     bait.  area: {x, z, r} or {x, z, w, d}; kinds: names, or {trail: [...],
     heap: [...], one: [...]}.  o: n (how many; twice the ring's worth by
     itself), from [x, z] (where the first trail begins), gap */
  L.fill = function (s, area, kinds, o) {
    o = o || {};
    var me = this, r = this.rng, R = DB.rad(s) * this.f.k, all = Array.isArray(kinds) ? kinds : null, S = clamp(s + Math.round(Math.log(this.f.k) / Math.LN2), 1, 9);
    var trail = all || kinds.trail, heap = all || kinds.heap || trail, one = all || kinds.one || trail;
    var want = o.n === undefined ? Math.ceil(this.w.need[S - 1] * 2.05) - this.count(S) : o.n, made = 0, tries, i, deal = 0;
    var mid = this.spot(area.x, area.z), rr = (area.r || 0) * this.f.k, hw = (area.w || 0) / 2 * this.f.k, hd = (area.d || 0) / 2 * this.f.k, inner = area.not ? area.not * this.f.k : 0, back = this.f;
    function inside(x, z) {
      var dx = x - mid[0], dz = z - mid[1];
      if (rr) return dx * dx + dz * dz < rr * rr && dx * dx + dz * dz >= inner * inner;
      return abs(dx) < hw && abs(dz) < hd && (!inner || dx * dx + dz * dz >= inner * inner);
    }
    function spot() {
      if (rr) { var a = r() * TAU, d = rr * sqrt(r()); return [mid[0] + sin(a) * d, mid[1] + cos(a) * d]; }
      return [mid[0] + (r() - 0.5) * 2 * hw, mid[1] + (r() - 0.5) * 2 * hd];
    }
    function put(kind, x, z, yaw) { me.f = { x: 0, z: 0, yaw: 0, k: 1 }; var q = me.one(kind, x, z, yaw, { sc: back.k }); me.f = back; made++; return q; }
    function K(name) { return me.w.kind(name); }
    var lines = Math.round(want * (o.trails === undefined ? 0.62 : o.trails)), at = o.from ? this.spot(o.from[0], o.from[1]) : null, dir = r() * TAU, step = R * (o.gap || 1.25);
    // the trails
    for (tries = 0; tries < 160 && made < lines; tries++) {
      var kind = trail[(deal++) % trail.length], wide = K(kind).r * back.k, n = 8 + Math.floor(r() * 7), best = null;
      if (o.today) kind = this.day.pick(trail);
      for (i = 0; i < 14; i++) {
        // start near where the last one ended, and set off some other way
        var p, h, a, d;
        if (at && i < 10) { a = dir + (r() - 0.5) * (2.2 + i * 0.4); d = R * (2.4 + r() * 3); p = [at[0] + sin(a) * d, at[1] + cos(a) * d]; h = a + (r() - 0.5) * 1.6; }
        else { p = spot(); h = r() * TAU; }
        var cur = (r() - 0.5) * 0.30, pts = [], x = p[0], z = p[1];
        for (var j = 0; j < n; j++) {
          if (!inside(x, z) || !me.free(x, z, wide, S)) break;
          pts.push([x, z, h]);
          h += cur; x += sin(h) * step; z += cos(h) * step;
        }
        if (!best || pts.length > best.length) best = pts;
        if (best.length >= min(n, 9)) break;
      }
      if (!best || best.length < 4) { at = null; continue; }
      best.forEach(function (q) { put(kind, q[0], q[1], q[2] + (K(kind).spec.along ? 0 : r() * TAU)); });
      var e = best[best.length - 1]; at = [e[0], e[1]]; dir = e[2];
    }
    // the heaps, close to where something else is
    var heaps = Math.round(want * (o.heaps === undefined ? 0.26 : o.heaps)), done = 0;
    for (tries = 0; tries < 90 && done < heaps; tries++) {
      p = spot(); kind = heap[(deal++) % heap.length]; wide = K(kind).r * back.k;
      if (!inside(p[0], p[1]) || !me.free(p[0], p[1], wide * 2, S)) continue;
      var m = 5 + Math.floor(r() * 5), put0 = 0, sp = max(2.4 * R, wide * 2 * sqrt(m)) * 0.8;
      for (i = 0; i < m && done < heaps; i++) {
        a = i * 2.39996 + r(); d = sp * sqrt((i + 0.3) / m);
        if (inside(p[0] + sin(a) * d, p[1] + cos(a) * d) && me.free(p[0] + sin(a) * d, p[1] + cos(a) * d, wide * 0.9, S)) { put(kind, p[0] + sin(a) * d, p[1] + cos(a) * d, r() * TAU); done++; put0++; }
      }
    }
    // and the odd one
    for (tries = 0; tries < 120 && made < want; tries++) {
      p = spot(); kind = one[(deal++) % one.length];
      if (inside(p[0], p[1]) && me.free(p[0], p[1], K(kind).r * back.k, S)) put(kind, p[0], p[1], r() * TAU);
    }
    return this;
  };

  // ================================================================== build
  W.build = function () {
    var w = this, def = w.def, g = w.g, kept, key;
    w.kinds = {}; w.by = []; w.cols = []; w.colsDead = 0; w.active = []; w.stale = {}; w.baked = {}; w.nearT = 0; w.lost = []; w.leaps = [];
    for (var s = 1; s <= DB.MAX; s++) w.by[s] = [];
    w.readGround();
    for (var id in def.kinds) {
      var K = w.kind(id), all = K.panels ? K.panels.reduce(function (a, p) { return a.concat(p.solid || []); }, []) : K.shape || [];
      K.solids = all;
      K.reach = all.reduce(function (a, b) { return max(a, Math.hypot(abs(b[0]) + b[2] / 2, abs(b[1]) + b[3] / 2)); }, K.r);
    }
    kept = shelf(w.mapId).lay; key = def.lay && def.sameEveryDay ? 'all' : String(w.ctx.daily);
    if (!kept[key]) {
      var l = new Layout(w);
      def.lay.call(def, l, w);
      for (var old in kept) delete kept[old];
      kept[key] = { out: l.out.map(function (q) { return { kind: q.kind, x: q.x, y: q.y, z: q.z, yaw: q.yaw, sc: q.sc, o: q.o }; }) };
    }
    w.named = {};
    kept[key].out.forEach(function (q) { w.stand(q); });
    w.buildGround();
    g.look(def.look || {});
    if (def.weather) { if (Array.isArray(def.weather)) w.fx.weather(def.weather[0], def.weather[1]); else w.fx.weather(def.weather); }
    w.dress = [];
    if (def.dress) def.dress(w);
  };
  W.stand = function (q) {
    var o = q.o || {}, K = this.kind(q.kind), t = new Thing(this, K, q.x, q.y, q.z, q.yaw), r = PK.hash1(t.id * 1.7 + q.x + q.z);
    t.look = o.look === undefined ? Math.floor(r * 997) % max(1, K.looks.length) : o.look;
    t.tint = o.tint || (K.tints ? K.tints[Math.floor(r * 7919) % K.tints.length] : null);
    t.tag = o.tag === undefined ? null : o.tag; t.data = o.data; t.name = o.name; t.id_ = o.id;
    t.live = !!(o.live || K.spec.live || K.spec.idle || K.rider);
    if (q.sc && q.sc !== 1) { t.sc = q.sc; t.s = clamp(K.s + Math.round(Math.log(q.sc) / Math.LN2), 1, DB.MAX); t.r = K.r * q.sc; t.h = K.h * q.sc; }
    if (o.id) this.named[o.id] = t;
    this.add(t);
    if (K.panels) this.raise(t);
    return t;
  };
  /* scenery nobody can eat and nothing bumps into: clouds, hills on the horizon.  parts in studs */
  W.scenic = function (parts, o) {
    var q = this.g.group(parts, { cast: false });
    q.o = o || {};
    this.dress.push(q);
    return q;
  };

  /* walls and roofs, each a group of its own that can fade */
  W.raise = function (t) {
    var w = this;
    t.walls = t.k.panels.map(function (p) {
      var b = PK.kit(5), P = p.pitch || 1;
      b.few = 1;
      p.make(b, w);
      b.parts.forEach(function (q) { for (var j = 0; j < 3; j++) { q.p[j] /= P; q.s[j] /= P; } });
      var g = w.g.group(b.parts, { cast: p.cast !== false });
      return { p: p, g: g, pitch: P, a: 1, box: bounds(b.parts) };
    });
  };

  // =============================================================== spawning
  /* Something new on the map.  o: y, vx vy vz (studs a second), loose (sec it
     may be eaten one size up), tint, look, tag, sc, yaw, back (a share of the
     ring it gives back), gone (sec until it is not there any more) */
  W.spawn = function (kind, x, z, o) {
    o = o || {};
    var t = this.stand({ kind: kind, x: x, y: o.y === undefined ? this.floorAt(x, z) : o.y, z: z, yaw: o.yaw === undefined ? this.rng() * TAU : o.yaw, sc: o.sc || 1, o: { tint: o.tint, look: o.look, tag: o.tag, live: true, data: o.data } });
    t.vx = o.vx || 0; t.vy = o.vy || 0; t.vz = o.vz || 0; t.extra = true;
    if (o.vx || o.vy || o.vz || o.y !== undefined) this.fling(t, t.vx, t.vy, t.vz);
    if (o.loose) t.loose = this.now + o.loose;
    if (o.back) t.back = o.back;
    if (o.gone) t.gone = this.now + o.gone;
    return t;
  };
  /* throw it: it flies, bounces, rolls to a stop, and never blocks you while it does */
  W.fling = function (t, vx, vy, vz) {
    t.vx = vx; t.vy = vy; t.vz = vz; t.flying = true; t.rest = 0; t.fall = null;
    t.wx = (this.rng() - 0.5) * 16; t.wz = (this.rng() - 0.5) * 16;
    this.wake(t);
  };
  W.wake = function (t) {
    if (!t.live) { t.live = true; if (t.s >= this.ball0() + 2) this.stale[t.s] = 1; if (t.lifted) { t.lifted.free(); t.lifted = null; } }
    if (this.active.indexOf(t) < 0) this.active.push(t);
  };
  /* edible for a while, whatever its size (one up: you may eat it; more: as big as you like) */
  W.loosen = function (t, sec, any) { t.loose = max(t.loose, this.now + (sec || 5)); if (any) t.any = true; this.wake(t); return t; };
  /* a shower of them: n of these kinds round a place */
  W.shower = function (kinds, n, x, z, spread, o) {
    o = o || {};
    var b = this.ball, out = [], i;
    for (i = 0; i < n; i++) {
      var a = i * 2.39996 + this.rng(), d = spread * sqrt((i + 0.5) / n), k = Array.isArray(kinds) ? kinds[i % kinds.length] : kinds;
      out.push(this.spawn(k, x + sin(a) * d, z + cos(a) * d, { y: this.floorAt(x + sin(a) * d, z + cos(a) * d) + (o.high === undefined ? 5 * b.R : o.high) * (0.7 + 0.6 * this.rng()), vx: sin(a) * (o.out || 0), vz: cos(a) * (o.out || 0),
        vy: o.up || 0, loose: o.loose, sc: o.sc, gone: o.gone, tag: o.tag }));
    }
    return out;
  };

  /* Everything that is moving by itself. */
  W.loosen_ = function (dt) {
    var l = this.active, b = this.ball, R = b.R, g = 26 * R, n = 0, i, t;
    for (i = 0; i < l.length; i++) {
      t = l[i];
      if (!t.on) continue;
      if (t.gone && this.now > t.gone) { this.puffOut(t); continue; }
      if (t.mover) t.mover(t, dt);
      if (t.fall) this.falling(t, dt);
      else if (t.flying) this.flyOn(t, dt, g, R);
      if (t.any && t.loose < this.now) t.any = false;
      if (t.flying || t.mover || t.fall || t.loose > this.now || t.gone || t.k.spec.idle || t.k.rider || t.stay) l[n++] = t;
    }
    l.length = n;
    if (this.colsDead > 60) { this.colsDead = 0; this.cols = this.cols.filter(function (c) { return !c.dead || c.plate; }); }
  };
  W.flyOn = function (t, dt, g, R) {
    var push = this.push2, fy;
    t.vy -= g * dt;
    this.pushAt(t.x, t.z, t);
    t.vx += push[0] * dt; t.vz += push[1] * dt;
    t.x += t.vx * dt; t.y += t.vy * dt; t.z += t.vz * dt;
    fy = this.floorAt(t.x, t.z, t.y + R * 0.5);
    if (t.y <= fy) {
      t.y = fy;
      if (t.vy < -5 * R) {
        t.vy *= -0.38; t.vx *= 0.72; t.vz *= 0.72; t.wx *= 0.5; t.wz *= 0.5;
        if (t.onLand) t.onLand(t);
      } else {
        t.vy = 0; t.wx = 0; t.wz = 0;
        var v = sqrt(t.vx * t.vx + t.vz * t.vz), drag = (t.k.tags.round ? 3 : 9) * R * dt, q = v > drag ? (v - drag) / v : 0;
        if (this.height) { var e = R * 0.4, sx = (this.height(t.x + e, t.z) - this.height(t.x - e, t.z)) / (2 * e), sz = (this.height(t.x, t.z + e) - this.height(t.x, t.z - e)) / (2 * e); t.vx -= sx * g * 0.5 * dt; t.vz -= sz * g * 0.5 * dt; }
        t.vx *= q; t.vz *= q;
        t.rx = PK.approach(PK.wrapAngle(t.rx), 0, 12, dt); t.rz = PK.approach(PK.wrapAngle(t.rz), 0, 12, dt);
        if (!q && !push[0] && !push[1]) { t.rest = (t.rest || 0) + dt; if (t.rest > 0.5) { t.flying = false; t.rx = t.rz = 0; } }
      }
    }
    t.rx += t.wx * dt; t.rz += t.wz * dt;
    if (t.cols) this.fit(t);
  };
  W.puffOut = function (t) {
    this.fx.puff(this.at(t.x, t.y + t.h / 2, t.z), '#ffffff', 5, clamp(t.r * this.S, 0.4, 3));
    this.take(t);
  };

  /* A push on everything that lies about, as well as on you.  A map asks for
     one with w.field(fn): fn(x, z, thing or null, out) adds studs a second
     squared to out[0], out[1]. */
  W.push2 = [0, 0];
  W.pushAt = function (x, z, t) {
    var o = this.push2, l = this.pushes;
    o[0] = o[1] = 0;
    if (l) for (var i = 0; i < l.length; i++) if (l[i].on) l[i].fn(x, z, t, o);
    return o;
  };

  // ================================================================ toppling
  /* It leans, thinks about it, and goes; from then on it is loose. */
  W.topple = function (t, dx, dz) {
    if (t.fall || t.loose > this.now) return;
    var b = this.ball, l = sqrt(dx * dx + dz * dz) || 1, sec = 5 + (this.fluff.loose || 0);
    this.counts.topples++;
    t.toppled = true;
    this.ctx.stat('db_topples', 1);
    this.wake(t);
    this.emit('topple', t);
    if (t.k.spec.into) { this.scatter(t, dx / l, dz / l); return; }
    t.fall = { x: dx / l, z: dz / l, t: 0, a: 0, d: clamp(0.30 + 0.05 * b.size, 0.35, 0.7) };
    t.loose = this.now + sec + t.fall.d;
    t.lying = false;
    if (t.cols) t.cols.forEach(function (c) { c.soft = 1; });
  };
  W.falling = function (t, dt) {
    var f = t.fall;
    f.t += dt;
    var u = clamp(f.t / f.d, 0, 1);
    f.a = (u < 0.35 ? 0.12 * sin(u / 0.35 * PI / 2) : 0.12 + (PI / 2 - 0.12) * PK.ease.inQuad((u - 0.35) / 0.65));
    if (u < 1) return;
    // down: it lies where it fell, on its side
    if (!t.lying) {
      t.lying = true;
      var p = this.at(t.x + f.x * t.h * 0.6, t.y, t.z + f.z * t.h * 0.6), k = clamp(t.h * this.S * 0.3, 0.5, 5);
      this.fx.puff(p, '#e9e2d4', 8, k); this.fx.stars([p[0], p[1] + 1, p[2]], '#ffe08a', 6, 0.7);
      this.snd.play(BODY[t.k.body] || 'thud', { vol: 0.8 }); this.lens.shake(0.12);
      t.x += f.x * t.r; t.z += f.z * t.r;
    }
  };
  /* a tower, a stack, a wall: it comes apart into its pieces */
  W.scatter = function (t, dx, dz) {
    var into = t.k.spec.into, n = into[1], R = this.ball.R, i, self = this;
    this.take(t);
    this.ctx.slow(0.4, 0.2);
    for (i = 0; i < n; i++) {
      var a = this.rng() * TAU, u = this.rng(), h = this.rng() * t.h, out = (2 + 7 * this.rng()) * R;
      this.spawn(Array.isArray(into[0]) ? into[0][i % into[0].length] : into[0], t.x + sin(a) * t.r * 0.7 * u, t.z + cos(a) * t.r * 0.7 * u,
        { y: t.y + h, vx: dx * out + sin(a) * R * 3, vz: dz * out + cos(a) * R * 3, vy: (2 + 7 * this.rng()) * R, loose: 6, tint: t.tint && into[2] === 'tint' ? t.tint : undefined });
    }
    this.snd.play(BODY[t.k.body] || 'crash');
    self.lens.shake(0.3);
  };
  /* what things sound like when they are hit */
  var BODY = DB.BODY = { hard: 'thud', soft: 'land_soft', wood: 'wood', metal: 'clang', glass: 'glass', paper: 'paper', brick: 'brick', stone: 'dig_stone', squeak: 'squeak', plastic: 'knock', wet: 'splat', plant: 'crunch', china: 'plate' };

  // ================================================================== eating
  W.edible = function (t) {
    var top = this.ball.size + this.ball.eatUp, ok = t.s <= top || (t.loose > this.now && (t.any || t.s <= top + 1));
    if (t.fall && t.fall.a < 1) ok = false;
    return this.rules.edible ? !!this.ask('edible', ok, t) : ok;
  };
  W.eatRound = function (dt) {
    var b = this.ball, R = b.R;
    if (b.noEat > 0) { b.noEat -= dt; return; }
    if (b.stun > 0 || b.held && !b.heldEats) return;
    var top = min(DB.MAX, b.size + 1 + b.eatUp), cling = (1.30 + (this.fluff.cling || 0)) * R * b.reach, i, s, l, t, dx, dz, d;
    for (s = max(1, b.size - 3); s <= top; s++) {
      l = this.by[s];
      var easy = s <= b.size + b.eatUp && !this.rules.edible;
      for (i = l.length - 1; i >= 0; i--) {
        t = l[i];
        if (!t) continue;                       // the last one took others with it
        dx = t.x - b.x; if (dx > R * 4 || dx < -R * 4) continue;
        dz = t.z - b.z; if (dz > R * 4 || dz < -R * 4) continue;
        if (t.wait > this.now) continue;
        d = dx * dx + dz * dz;
        if (t.k.flat) { if (d < R * R * 1.1 && abs(t.y - b.y) < R * 0.6 && this.edible(t)) this.eat(t); continue; }
        var lim = cling + t.r * 0.6;
        if (d > lim * lim || t.y > b.y + 1.9 * R || t.y + t.h < b.y - 0.4 * R) continue;
        if (easy && !t.fall || this.edible(t)) this.eat(t);
      }
    }
    // whatever is loose and bigger still
    l = this.active;
    for (i = l.length - 1; i >= 0; i--) {
      t = l[i];
      if (!t || !t.on || t.s <= top || !t.any) continue;
      dx = t.x - b.x; dz = t.z - b.z; lim = R * 1.3 + t.r;
      if (dx * dx + dz * dz < lim * lim && this.edible(t)) this.eat(t);
    }
  };
  W.eat = function (t) {
    var b = this.ball, d = b.size - t.s, crumb = d >= 3, N = this.need[min(8, b.size - 1)], share = (d < 0 ? 3 : DB.SHARE[min(3, d)]) / N, at = [t.x, t.y + t.h * 0.6, t.z];
    if (b.size >= DB.MAX && t.s >= DB.MAX) { this.landmark(t); return; }
    share = this.ask('ring', share * this.kindness(), t);
    if (t.back) share = t.back;
    if (!crumb) this.link();
    this.eaten++;
    this.ctx.stat('db_things', 1);
    var up = t.toppled ? 1.5 : 1, show = this.mult > 1 && this.popT <= 0 && !crumb, got = 0;
    if (t.back) got = 0;
    else if (crumb) got = this.points(1, null, { raw: true, t: t });
    else {
      got = this.points(DB.POINTS[t.s - 1] * up, show ? this.at(at[0], at[1] + b.R * 0.8, at[2]) : null, { t: t, color: DB.HEAT[this.mult], size: 17 + 2 * this.mult });
      if (show) this.popT = 0.25;
    }
    this.take(t);
    this.bunny.stick(t, crumb);
    this.nibble(t, crumb);
    this.emit('eat', t, { points: got, share: share, crumb: crumb });
    if (this.lesson) this.lesson.ate(t);
    this.fillRing(share);
  };
  /* the note, the tick, the three bits of fluff */
  W.nibble = function (t, crumb) {
    var b = this.ball, z = clamp(t.s, 1, 9);
    if (crumb) { this.snd.play('db_crumb', { step: this.eaten % 5 }); return; }
    var beat = this.snd.beat || 0, frac = PK.mod(-beat * 4, 1) * (this.snd.beatLength || 0.5) / 4;
    this.snd.play(t.k.flat ? 'db_strip' : 'db_eat', { step: this.chain % 25 > 14 ? 10 + this.chain % 5 : this.chain % 25, z: z, delay: frac < 0.06 ? frac : 0 });
    if (t.k.spec.say) this.snd.play(t.k.spec.say, { vol: 0.5 });
    if (!this.buzzT || this.now - this.buzzT > 0.083) { this.buzzT = this.now; PK.device.buzz(6 + Math.round((z - 1) * 1.5)); }
    var p = this.at(t.x, t.y + t.h * 0.5, t.z), c = t.tint || (t.k.looks[0] ? t.k.looks[0].list[0].hex : '#ffffff');
    for (var i = 0; i < 3; i++) this.fx.spawn({ p: [p[0], p[1] + 0.4, p[2]], v: [(Math.random() - 0.5) * 7, 3 + Math.random() * 4, (Math.random() - 0.5) * 7], life: 0.4, size: 0.42, grow: 0.3, gravity: -14, shape: 'puff', colors: [c, this.fluff.c[0]] });
    void b;
  };
  /* A hand for whoever is having a hard time of it, never mentioned. */
  W.kindness = function () {
    var b = this.ball, all = (this.def.clock || 150), gone = 1 - this.clock / all, h = this.hunter;
    if (b.size < 3 && gone > 0.4) return 1.25;
    if (h && !this.turned && b.size < h.size - 1 && gone > 0.65) return 1.25;
    return 1;
  };

  /* Things fly off you, bounce to a stop and wait: between them they carry
     back all you lost. */
  W.spill = function (n, share, fx, fz) {
    var b = this.ball, list = this.bunny.shed(n), i, R = b.R, each = list.length ? share / list.length : 0;
    for (i = 0; i < list.length; i++) {
      var q = list[i], a = i / list.length * TAU + this.rng() * 0.8, out = (4 + 4 * this.rng()) * R;
      var t = this.spawn(q.kind, b.x + sin(a) * R * 0.8, b.z + cos(a) * R * 0.8, { y: b.y + R * (0.8 + this.rng()), vx: sin(a) * out + (fx || 0) * R * 5, vz: cos(a) * out + (fz || 0) * R * 5, vy: (7 + 4 * this.rng()) * R, tint: q.tint, look: q.look, sc: q.sc, back: each, gone: 6 });
      t.wait = this.now + 0.45; t.loose = this.now + 7; t.any = true; t.lostThing = true;
    }
    return list.length;
  };

  // ================================================================ drawing
  var T1 = new Array(12), T2 = new Array(12);
  /* a prefab at a whole transform.  px: how many pixels a stud is there: parts
     too small to see are not sent */
  function stamp(g, pf, m, a, tint, glow, flash, px) {
    var list = pf.list, tc = tint ? rgb(tint) : null, cut = px ? 1.1 / px : 0;
    for (var i = 0; i < list.length; i++) {
      var p = list[i];
      if (p.big < cut) break;
      g.pushXf(p.kind, X.mul(m, p.m, T2), tc && p.tint ? tc : p.c, p.a * a, 0, p.mat, p.glow + glow, p.dec, p.dw, flash);
    }
  }
  DB.stamp = stamp;

  /* Where a thing is, as a transform of the picture. */
  W.poseOf = function (t, m) {
    var S = this.S, b = this.ball, now = this.now, x = (t.x - this.ax) * S, y = (t.y - this.ay) * S, z = (t.z - this.az) * S, k = t.sc * S, sx = 1, sy = 1, lx = 0, lz = 0, f = t.fall;
    if (f) {
      // over it goes, about the far edge of its foot
      var ax = X.axis(f.z, 0, -f.x, f.a), px = f.x * t.r * S * (t.lying ? 0 : 1), pz = f.z * t.r * S * (t.lying ? 0 : 1);
      var base = X.make(-px, 0, -pz, 0, t.yaw, 0, k), up = t.lying ? t.r * S * 0.9 : 0;
      ax[3] = x + px; ax[7] = y + up * 0; ax[11] = z + pz;
      return X.mul(ax, base, m);
    }
    if (t.flying && (t.rx || t.rz)) {
      var mid = t.h * S / 2, q = X.make(x, y + mid, z, t.rx, t.yaw, t.rz, k);
      T1[0] = 1; T1[1] = 0; T1[2] = 0; T1[3] = 0; T1[4] = 0; T1[5] = 1; T1[6] = 0; T1[7] = -t.h / t.sc / 2; T1[8] = 0; T1[9] = 0; T1[10] = 1; T1[11] = 0;
      return X.mul(q, T1, m);
    }
    var h = now - t.hop;
    if (h >= 0 && h < 0.42) {
      // the hop: down a little, up, and flat on landing
      var u = h / 0.42;
      if (u < 0.16) { sy = 1 - 0.22 * sin(u / 0.16 * PI); } else if (u < 0.8) { var v = (u - 0.16) / 0.64; y += 4 * v * (1 - v) * min(t.h, b.R) * 0.75 * S; sy = 1.1; } else sy = 1 - 0.18 * sin((u - 0.8) / 0.2 * PI);
      sx = 1 / sqrt(sy);
    }
    var i = t.k.spec.idle;
    if (i) {
      var w = now * (i[1] || 2) + t.id;
      if (i[0] === 'bob') y += (sin(w) * 0.5 + 0.5) * (i[2] || 0.2) * t.h * S;
      else if (i[0] === 'sway') { lx += sin(w) * (i[2] || 0.1); } else if (i[0] === 'puff') { sy *= 1 + sin(w) * (i[2] || 0.05); sx /= sy; } else if (i[0] === 'hop') { var hh = abs(sin(w)); y += hh * (i[2] || 0.3) * t.h * S; }
    }
    if (t.lean) { lx += t.lx * t.lean; lz += t.lz * t.lean; }
    var c = cos(t.yaw) * k * sx, s = sin(t.yaw) * k * sx, ky = k * sy;
    m[0] = c; m[1] = lx * ky; m[2] = s; m[3] = x;
    m[4] = 0; m[5] = ky; m[6] = 0; m[7] = y;
    m[8] = -s; m[9] = lz * ky; m[10] = c; m[11] = z;
    return m;
  };

  var P1 = new Array(12);
  W.drawThings = function (g) {
    var b = this.ball, lo = max(1, b.size - 3), hi = min(DB.MAX, b.size + 1), s, i, l, t, S = this.S, f = this.lens.f, back = this.lens.back * DB.drawn(this.lens.R);
    var q = this.q || (this.q = {});
    // what the camera can see, flat on the ground: far enough, near enough, inside the wedge
    q.fx = f[0]; q.fz = f[1]; q.back = back; q.focal = g.cssH / 2 / Math.tan(g.cam.fov * PI / 360); q.wide = Math.tan(g.cam.fov * PI / 360) * g.aspect * 1.08; q.far = min(g.cam.far, g.fog[1]) + 6;
    var ears = b.ears <= 0 && !b.frozen && b.dash <= 0, hx = sin(b.h), hz = cos(b.h), R = b.R;
    this.aimT = null;
    var aim = 1e9;
    for (s = lo; s <= hi; s++) {
      l = this.by[s];
      for (i = 0; i < l.length; i++) {
        t = l[i];
        if (t.walls) continue;
        var dx = t.x - b.x, dz = t.z - b.z, d2 = dx * dx + dz * dz;
        t.lean = PK.approach(t.lean, 0, 0.2, 1);
        t.shake = 0;
        if (s <= b.size + b.eatUp) {
          // it leans towards you, as if by static
          if (d2 < 9 * R * R && !b.frozen && !t.k.flat) { var d = sqrt(d2) || 1; t.lx = -dx / d; t.lz = -dz / d; t.lean = max(t.lean, 0.17 * (1 - d / (3 * R))); }
        } else if (ears && s === b.size + b.eatUp + 1 && d2 < 64 * R * R && t.loose < this.now && !t.k.rider) {
          var e = sqrt(d2) || 1;
          if ((dx * hx + dz * hz) / e > 0.906) { t.shake = 1; if (e < aim) { aim = e; this.aimT = t; } }
        }
        this.drawOne(g, t, q);
      }
    }
    // those that move about, whatever their size
    l = this.active;
    for (i = 0; i < l.length; i++) { t = l[i]; if (t.on && t.s > hi && !t.walls && !t.lifted) this.drawOne(g, t, q); }
    this.drawBig(g, hi);
    this.drawWalls(g);
    if (this.aimT) this.dots(g, this.aimT);
    for (i = 0; i < this.dress.length; i++) { var o = this.dress[i], k = S * (o.o.pitch || 1); o.m = [k, 0, 0, ((o.o.x || 0) - this.ax) * S, 0, k, 0, ((o.o.y || 0) - this.ay) * S, 0, 0, k, ((o.o.z || 0) - this.az) * S]; }
  };
  W.drawOne = function (g, t, q) {
    var S = this.S, x = (t.x - this.ax) * S, z = (t.z - this.az) * S, r = max(t.r, t.h * 0.5) * S * 1.4, deep = x * q.fx + z * q.fz + q.back;
    if (deep < -r || deep > q.far + r) return;
    var side = abs(x * q.fz - z * q.fx);
    if (side - r > (deep + r) * q.wide + 2) return;
    var px = q.focal / max(4, deep);
    if (r * px < 1.6) return;
    var m = this.poseOf(t, P1), a = 1, glow = t.glow || 0, flash = 0;
    if (t.shake) { var j = sin(this.now * 46 + t.id) * 0.03 * t.r * S; m[3] += j * q.fz; m[11] += -j * q.fx; }
    if (t.gone && t.gone - this.now < 2 && sin(this.now * 22) > 0.2) return;
    if (t.s > this.ball.size + this.ball.eatUp && t.loose < this.now) { t.alpha = PK.approach(t.alpha, this.hides(t) ? 0.16 : 1, 0.16, 1); a = t.alpha > 0.985 ? 1 : t.alpha; }
    if (this.rules.look) { var v = this.look2 || (this.look2 = {}); v.a = a; v.glow = glow; v.flash = flash; v.tint = t.tint; this.ask('look', v, t); if (v.a < 0.02) return; a = v.a; glow = v.glow; flash = v.flash; stamp(g, t.k.looks[t.look] || this.person(t), m, a, v.tint, glow, flash, px * t.sc * S); return; }
    if (t.k.spec.person && deep < 90) { this.drawPerson(g, t, m); return; }
    stamp(g, t.k.looks[t.look] || this.person(t), m, a, t.tint, glow, flash, px * t.sc * S);
  };

  /* Somebody standing about: alive when near, a picture of themselves when far. */
  W.person = function (t) {
    var ctx = this.ctx, k = t.k, i = t.data && t.data.who !== undefined ? t.data.who : (t.who === undefined ? (t.who = t.id % 11) : t.who), key = 'p' + i, made = this.people || (this.people = {});
    if (made[key]) return made[key];
    var a = k.spec.person === 'extra' ? DB.extra(i) : ctx.actor(i);
    a.pos = [0, 0, 0]; a.seed = i; a.to(k.spec.pose || 'idle', 0); a.update(0.3 + i * 0.37);
    return (made[key] = DB.puppetList(a));
  };
  /* people of nobody in particular: the platform's mannequin in other clothes */
  DB.extra = function (i, o) {
    var C = ['#d8392f', '#3f7ae0', '#42a04b', '#f28a2a', '#7f4fd0', '#23a69a', '#f47bb0', '#f7c832'], S = ['#e8b98a', '#8d5a3a', '#f0d5b8', '#c98a5a', '#f5cd30'], q = { top: C[i % 8], legs: C[(i * 3 + 2) % 8], skin: S[i % 5], body: i % 2 ? 'female' : 'male' };
    for (var k in o) q[k] = o[k];
    return PK.mannequin(q);
  };
  W.drawPerson = function (g, t, m) {
    var a = t.actor, k = t.k, i = t.data && t.data.who !== undefined ? t.data.who : (t.who === undefined ? (t.who = t.id % 11) : t.who);
    if (!a) { a = t.actor = k.spec.person === 'extra' ? DB.extra(i, k.spec.wear) : this.ctx.actor(i); a.seed = t.id; a.to(t.pose || k.spec.pose || 'idle', 0); }
    var s = t.h / 5.4 * this.S;
    a.scale = s; a.pos[0] = m[3]; a.pos[1] = m[7]; a.pos[2] = m[11]; a.yaw = t.yaw;
    if (t.pose && a.state !== t.pose) a.to(t.pose);
    a.speed = t.speed || 0; a.beat = this.snd.beat || 0;
    if (this.dtDraw) a.update(this.dtDraw);
    a.alpha = t.alpha; a.glow = t.glow || 0;
    a.draw(g, { plain: true, far: s < 0.7 });
  };

  /* What is still far too big for you is baked, a size at a time, and drawn
     for next to nothing.  Anything that comes between you and the camera is
     lifted out into a group of its own and fades. */
  W.fresh = function (first) {
    // sizes that have come within reach are stamped one by one from now on; and they hop
    var b = this.ball, s, i, l, self = this;
    for (s = 1; s <= DB.MAX; s++) {
      if (s <= b.size + 1) { if (this.baked[s]) { this.baked[s].free(); this.baked[s] = null; } l = this.by[s]; for (i = 0; i < l.length; i++) if (l[i].lifted) { l[i].lifted.free(); l[i].lifted = null; } }
      else if (!this.baked[s]) this.stale[s] = 1;
    }
    if (first) return;
    l = this.by[Math.min(DB.MAX, b.size)];
    l.forEach(function (t) { t.hop = self.now + 0.10 + Math.hypot(t.x - b.x, t.z - b.z) / (40 * b.R); });
  };
  W.bake = function (s) {
    var parts = [], l = this.by[s], i, j, near = 1e9, b = this.ball;
    if (this.baked[s]) this.baked[s].free();
    for (i = 0; i < l.length; i++) {
      var t = l[i];
      if (t.live || t.lifted || t.walls) continue;
      near = min(near, Math.hypot(t.x - b.x, t.z - b.z) - t.r);
      partsOf(t, parts, 0, 0, 0);
    }
    this.baked[s] = parts.length ? this.g.group(parts) : null;
    if (this.baked[s]) { this.baked[s].near = near; this.baked[s].things = l.length; }
    delete this.stale[s];
    void j;
  };
  /* one thing's parts, standing where it stands (less ox, oy, oz), for a group */
  function partsOf(t, out, ox, oy, oz) {
    var pf = t.k.looks[t.look], M = X.make(t.x - ox, t.y - oy, t.z - oz, 0, t.yaw, 0, t.sc), i;
    if (!pf) return;
    for (i = 0; i < pf.list.length; i++) out.push(partOf(pf.list[i], X.mul(M, pf.list[i].m, T2), t.tint));
  }
  function partOf(p, m, tint) {
    return { t: p.kind, p: [m[3], m[7], m[11]], s: [Math.hypot(m[0], m[4], m[8]), Math.hypot(m[1], m[5], m[9]), Math.hypot(m[2], m[6], m[10])], r: X.euler(m), c: tint && p.tint ? tint : p.hex, m: p.mn || undefined,
             a: p.a === 1 ? undefined : p.a, glow: p.glow, decSlot: p.dec, dw: p.dw };
  }
  DB.partOf = partOf;
  W.drawBig = function (g, hi) {
    var S = this.S, s, i, l, t, b = this.ball, budget = this.now < 0.05 ? 3 : 1, m = [S, 0, 0, -this.ax * S, 0, S, 0, -this.ay * S, 0, 0, S, -this.az * S];
    this.nearT -= 1;
    var look = this.nearT <= 0;
    if (look) this.nearT = 15;
    for (s = hi + 1; s <= DB.MAX; s++) {
      l = this.by[s];
      if (!l.length) continue;
      for (i = 0; i < l.length; i++) {
        t = l[i];
        if (t.live || t.walls) continue;
        if (t.lifted) {
          t.alpha = PK.approach(t.alpha, this.hides(t) ? 0.14 : 1, 0.16, 1);
          t.lifted.alpha = t.alpha > 0.985 ? 1 : t.alpha;
          t.lifted.m = this.poseOf(t, new Array(12));
          t.quiet = t.alpha > 0.985 ? (t.quiet || 0) + 1 : 0;
          if (t.quiet > 200) { t.lifted.free(); t.lifted = null; this.stale[s] = 1; }
        } else if (this.hides(t)) this.liftOut(t);
      }
      if (this.stale[s] && budget > 0) { this.bake(s); budget--; }
      var q = this.baked[s];
      if (!q) continue;
      if (look) { q.near = 1e9; for (i = 0; i < l.length; i++) q.near = min(q.near, Math.hypot(l[i].x - b.x, l[i].z - b.z) - l[i].r); }
      q.visible = q.near * S < min(g.cam.far, g.fog[1]) + 20;
      q.m = m;
    }
  };
  W.liftOut = function (t) {
    var parts = [], y = t.yaw, x = t.x, h = t.y, z = t.z, sc = t.sc;
    t.yaw = 0; t.x = t.y = t.z = 0; t.sc = 1;
    partsOf(t, parts, 0, 0, 0);
    t.yaw = y; t.x = x; t.y = h; t.z = z; t.sc = sc;
    t.lifted = this.g.group(parts); t.alpha = 1; t.quiet = 0;
    this.bake(t.s);
  };
  /* Does it stand between the eye and the ball (or is the eye inside it)? */
  W.hides = function (t) {
    var b = this.ball, e = this.lens.eye, S = this.S, ex = e[0] / S, ez = e[2] / S, ey = e[1] / S + this.ay, R = b.R, l2 = ex * ex + ez * ez;
    var dx = t.x - b.x, dz = t.z - b.z, u = (dx * ex + dz * ez) / l2, rr = t.k.reach * t.sc + R * 0.6;
    if (u < -0.2 || u > 1.25 + rr / sqrt(l2)) return false;
    var cx = dx - ex * clamp(u, 0, 1), cz = dz - ez * clamp(u, 0, 1);
    if (cx * cx + cz * cz > rr * rr) return false;
    var y0 = b.y + R * 1.2;
    if (!t.cols) return false;
    for (var i = 0; i < t.cols.length; i++) if (crosses(t.cols[i], b.x, y0, b.z, ex, ey - y0, ez, R)) return true;
    return false;
  };
  /* a line from (x, y, z) by (dx, dy, dz) through a collider, with a little to spare */
  function crosses(o, x, y, z, dx, dy, dz, R) {
    var a = 0.06, c = 1, pad = R * 0.35, lx, lz, vx, vz;
    if (o.r) {
      // a post: the stretch of the line inside its circle
      var fx = x - o.x, fz = z - o.z, r = o.r + pad, A = dx * dx + dz * dz, B = 2 * (fx * dx + fz * dz), C = fx * fx + fz * fz - r * r, D = B * B - 4 * A * C;
      if (D < 0) return false;
      D = sqrt(D); a = max(a, (-B - D) / (2 * A)); c = min(c, (-B + D) / (2 * A));
    } else {
      lx = (x - o.x) * o.c - (z - o.z) * o.sn; lz = (x - o.x) * o.sn + (z - o.z) * o.c; vx = dx * o.c - dz * o.sn; vz = dx * o.sn + dz * o.c;
      var s = [[lx, vx, o.hw + pad], [lz, vz, o.hd + pad]];
      for (var i = 0; i < 2; i++) {
        var p = s[i];
        if (abs(p[1]) < 1e-9) { if (abs(p[0]) > p[2]) return false; continue; }
        var t0 = (-p[2] - p[0]) / p[1], t1 = (p[2] - p[0]) / p[1];
        a = max(a, min(t0, t1)); c = min(c, max(t0, t1));
      }
    }
    if (a >= c) return false;
    var ya = y + dy * a, yc = y + dy * c, lo = min(ya, yc), hi = max(ya, yc), top = max(o.y1, o.y2);
    return lo < top && hi > o.y0;
  }
  DB.crosses = crosses;

  /* walls, roofs */
  W.drawWalls = function (g) {
    var self = this, S = this.S, b = this.ball, e = this.lens.eye, eyeY = e[1] / S + this.ay, ex = e[0] / S, ez = e[2] / S;
    for (var s = 1; s <= DB.MAX; s++) this.by[s].forEach(function (t) {
      if (!t.walls || t.folding) return;
      var at = X.make((t.x - self.ax) * S, (t.y - self.ay) * S, (t.z - self.az) * S, 0, t.yaw, 0, t.sc * S);
      t.walls.forEach(function (p, i) {
        var hide = false, y0 = b.y + b.R * 1.2;
        if (p.p.roof) {
          // a roof goes once the eye is above its underside and you are beneath it
          var q = p.p.roof, c = cos(t.yaw), sn = sin(t.yaw), dx = b.x - t.x, dz = b.z - t.z, lx = dx * c - dz * sn, lz = dx * sn + dz * c, mx = lx + (ex * c - ez * sn), mz = lx * 0 + dx * sn + dz * c + ex * sn + ez * c;
          function in_(u, v) { return abs(u - q[0]) < q[2] / 2 && abs(v - q[1]) < q[3] / 2; }
          hide = eyeY > t.y + q[4] - b.R && (in_(lx, lz) || in_(mx, mz) && b.y < t.y + q[4]) && b.y + b.R < t.y + q[4] + b.R * 0.5;
          if (b.size >= DB.MAX - 1 && b.R * 2 > q[4]) hide = false;
        } else {
          for (var j = 0; j < t.cols.length && !hide; j++) if (t.cols[j].panel === p.p) hide = crosses(t.cols[j], b.x, y0, b.z, ex, eyeY - y0, ez, b.R);
        }
        p.a = PK.approach(p.a, hide ? (p.p.roof ? 0 : 0.14) : 1, 0.15, 1);
        p.g.alpha = p.a > 0.985 ? 1 : p.a < 0.02 ? 0 : p.a;
        p.g.m = p.pitch === 1 ? at : X.mul(at, [p.pitch, 0, 0, 0, 0, p.pitch, 0, 0, 0, 0, p.pitch, 0]);
        void i;
      });
    });
    void g;
  };

  /* the dotted edge round something a flick would knock over */
  W.dots = function (g, t) {
    var p = this.at(t.x, t.y, t.z), r = (t.r * 1.15 + this.ball.R * 0.12) * this.S, n = clamp(Math.round(r * 2.1), 10, 26), i;
    if (r > 60) return;
    for (i = 0; i < n; i++) {
      var a = i / n * TAU + this.now * 0.8;
      g.shape('box', p[0] + sin(a) * r, p[1] + 0.14, p[2] + cos(a) * r, 0.34, 0.22, r * 0.34, '#ffe14d', { ry: a + PI / 2, m: 'neon' });
    }
  };
  W.dispose = function () {
    if (this.leave) this.leave();
    this.bunny.free();
    this.evs = {}; this.rules = {};
  };

  // ================================================================= checks
  /* The rules of laying out a map, held to: what it prints is what is wrong. */
  W.check = function () {
    var w = this, bad = [], s, i, need = w.need, by = w.by, start = w.def.start || [0, 0, 0];
    function say(t) { bad.push(t); }
    for (s = 1; s <= 9; s++) {
      var l = by[s].filter(function (t) { return !t.extra; });
      if (l.length < need[s - 1] * 1.5) say('size ' + s + ' has ' + l.length + ' things; its ring wants ' + need[s - 1] + ', so there should be about ' + need[s - 1] * 2);
      // is there always another one to go on to?
      var far = 0, R = DB.rad(s);
      for (i = 0; i < l.length; i++) {
        var n = 1e9;
        for (var j = 0; j < l.length; j++) if (j !== i) n = min(n, Math.hypot(l[i].x - l[j].x, l[i].z - l[j].z));
        if (n > 6 * R) far++;
      }
      if (l.length && far > l.length * 0.25) say('size ' + s + ': ' + far + ' of ' + l.length + ' are more than 6 R from the next, too far for a chain');
    }
    var all = [];
    for (s = 1; s <= DB.MAX; s++) all = all.concat(by[s]);
    var stuck = {}, wrong = {};
    all.forEach(function (t) {
      if (t.k.s !== t.k.measured && !t.k.spec.sure) wrong[t.k.id] = t.k.id + ' says size ' + t.k.s + ' and measures ' + t.k.measured + ' (' + [t.k.w, t.k.h, t.k.d].map(function (v) { return v.toFixed(1); }).join(' x ') + ')';
      if (t.s > 3 && !t.k.flat && !t.walls && Math.hypot(t.x - start[0], t.z - start[1]) < 12 - 0 && !t.cols.some(function (c) { return c.y0 > 3; })) say(t.k.id + ' (size ' + t.s + ') stands ' + Math.hypot(t.x - start[0], t.z - start[1]).toFixed(0) + ' studs from the start');
      if (t.k.flat || t.s > 8) return;
      for (var c = 0; c < w.cols.length; c++) {
        var o = w.cols[c];
        if (o.plate || !o.t || o.t === t || o.t.s <= t.s || o.dead) continue;
        if (o.y0 > t.y + t.h * 0.8 || o.y1 < t.y + 0.02) continue;
        var dx = t.x - o.x, dz = t.z - o.z, inn;
        if (o.r) inn = Math.hypot(dx, dz) < o.r * 0.9; else { var lx = dx * o.c - dz * o.sn, lz = dx * o.sn + dz * o.c; inn = abs(lx) < o.hw && abs(lz) < o.hd; }
        if (inn) { var key = t.k.id + ' inside ' + o.t.k.id; stuck[key] = (stuck[key] || 0) + 1; }
      }
    });
    for (var k in wrong) say(wrong[k]);
    for (k in stuck) say(stuck[k] + ' x ' + k);
    if (!by[DB.MAX].length) say('there is no landmark (a thing of size 10)');
    if (w.def.socks && (!w.def.socks.left || !w.def.socks.right)) say('one sock is missing');
    if (!w.def.golden) say('there is no Golden Nooger');
    return bad;
  };

  // ============================================================ a bare stage
  /* What a map that is not there yet looks like: enough to roll about on. */
  var RED = ['#e8503a', '#ffd23f', '#4a8fe7', '#47b05a', '#ff8fc7'];
  DB.PLAIN = {
    cm: 1, clock: 150, start: [0, 0, 0], weather: 'dust',
    look: { sky: { top: '#4a9be8', horizon: '#ffe6c4', sun: [0.5, 0.66, -0.45], clouds: 0.5 }, sun: '#fff0d6', fog: { near: 180, far: 500 } },
    floor: { c: '#6fae58', pitch: 64 },
    ground: [{ x: 0, z: 0, w: 1400, d: 1400, c: ['#c79158', '#bf874e'], pitch: 16, pattern: 'boards', unit: 7 }, { x: 0, z: 0, w: 260, d: 260, c: ['#7fb7ae', '#8fc4ba'], pitch: 4, pattern: 'checks', unit: 13, over: 1 },
             { x: 0, z: 0, w: 50, d: 50, c: '#d8a868', pitch: 1, over: 2 }],
    kinds: {
      p1: { prop: 'button', w: 0.95, c: RED, name: 'Button' }, p2: { prop: 'coin', w: 1.9, o: {}, name: 'Penny' }, p3: { prop: 'brick', w: 4.6, c: RED, name: 'Toy brick' }, p4: { prop: 'mug', w: 8, c: RED, name: 'Mug' },
      p5: { prop: 'letterBlock', w: 15, c: RED, name: 'Letter block' }, p6: { prop: 'football', w: 28, name: 'Football' }, p7: { prop: 'armchair', w: 62, c: RED, name: 'Armchair' }, p8: { prop: 'fridge', w: 100, name: 'Fridge' },
      p9: { prop: 'car', w: 330, c: RED, name: 'Car' }, p10: { prop: 'cottage', w: 800, name: 'House' }
    },
    lay: function (L) {
      L.one('p10', 900, 5200, PI);
      L.keep(0, 0, 12, 9);
      for (var s = 9; s >= 1; s--) { var a = [0, 14, 36, 90, 190, 380, 760, 1500, 3000, 5200][s]; L.fill(s, { x: 0, z: a * 0.5, r: a }, ['p' + s], { from: s === 1 ? [0, 3] : null }); }
    },
    hunter: { body: 'box', size: 6, round: [[60, 200], [-160, 120], [0, 320]] },
    hat: 'p8'
  };
})(typeof window !== 'undefined' ? window : globalThis);
