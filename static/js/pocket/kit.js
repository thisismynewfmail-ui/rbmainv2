/* POCKET WORLDS -- the prop kit.

   More than nine hundred block-built things, each known by a name, to dress
   every map of every world with: trees and rocks, streets and shops, boats
   and trains, food, furniture, toys, a theatre, a film studio, whole planets.
   This file is the builder, the shapes and paint the props share, and the
   outdoors; kit_places.js is everything people built out there (towns,
   roads, rails, harbours, the sky, space, gardens) and kit_things.js is
   everything they keep (books, paper, food, toys, music, stage and film).
   Load them in that order, before the renderer is made.

     var b = PK.kit(7);                       // a builder; 7 is its luck
     b.box(0, 0, 0, 60, 1, 60, '#5aa84a', {st: 1});
     b.at(0, 1, 0);                           // what follows stands on it
     b.put('cottage', 0, 0, 12, {lit: 1});
     b.put('oak', -14, 0, 4, {k: 1.3}).put('bench', 8, 0, 0, {yaw: -1.2});
     b.scatter({names: ['bush', 'flowers'], n: 20, area: {x0: -28, x1: 28, z0: -28, z1: 28},
                avoid: function (x, z) { return Math.abs(x) < 4; }});
     var place = g.group(b.parts);            // or g.prefab(b.parts), to stamp

   Placing things (all chain):
     b.at(x, y, z, yaw, k)      where what follows is built, from the map's own
                                origin; b.at() goes back to it
     b.put(name, x, y, z, o)    any prop, or one of a list.  o: yaw, k (size),
                                rx, rz (tipped over), seed, and the prop's own
                                options -- PK.Kit.props[name].opts lists them
                                with what they are when nobody says
     b.scatter(o)               many of them, none on top of another
     b.row(name, a, c, o)       a line of them from a to c
     b.round(name, x, z, r, n, o)   a ring of them
     b.stringLights(a, c, o)  b.bunting(a, c, o)  b.rope(a, c, w, colour, o)

   Building things (these give back the part):
     b.add(shape, x, y, z, w, h, d, colour, o)     by its middle
     b.box(x, y0, z, w, h, d, colour, o)           a box standing on y0
     b.up(shape, x, y0, z, w, h, d, colour, o)     any shape standing on y0
     b.rod(a, c, w, colour, o)                     a bar from a to c
     b.wheel(x, y, z, size, width, o)              rolling along z
     b.sign(text, x, y0, z, w, h, d, back, ink)    printed on its +z face
     b.face(x, y, z, size, o)                      two eyes and a smile
     PK.Kit.window(b, ...), PK.Kit.backWall(b, z, o)   for houses of your own
     b.push(x, y, z, rx, ry, rz, k) ... b.pop()    a frame inside the frame
   where o is {r: [rx, ry, rz], st, m, a, dec, dw, glow, tint} as the
   renderer has them.  glow is a steady light of its own, 0 to 1.

   Finding things:
     PK.Kit.names()             all of them
     PK.Kit.find('food small')  those with every tag; PK.Kit.tags() counts them
     PK.Kit.props[name]         {size: [w, h, d], tags, opts, stands, fn}
     PK.Kit.parts(name, o)      one prop's parts, by itself, for a prefab
     node tools/pocket/kitsheet.js --tag dig        look at them

   Every prop stands on y = 0 with the middle of its base at the origin and
   its front to +z, at its true size beside a 5.4-tall avatar (what is made
   for a player the size of a toy -- pencils, buttons, socks -- is tagged
   'giant': k 0.06 or so brings it back down to life).  Two kinds do not stand: 'hang'
   things are hung by the origin, and 'deck' things have it on the surface
   you walk on ('air' things float, their lowest point on y = 0).  The same
   seed always builds the same thing, and a prop left to its own luck takes
   it from the builder's seed and where it stands, so adding a flower never
   changes a wall.  Most take col (and what it colours is marked for
   g.stamp's tint); what can be lit takes lit: 1; boxes, doors and chests
   take open; pencils and keys take lie: 1.  A name nobody knows, or a prop
   that breaks, is left out and mentioned once in the console.

   Things that move and things that glow come along for free:
     b.movers    the parts that would turn or swing (sails, wheels, vanes)
     b.marks     points worth knowing: 'smoke', 'fire', 'light', 'water',
                 'steam', 'seat', 'door', 'top' (where something may be
                 stood) as {name, prop, p, k, yaw}; b.marked('smoke')
     var set = PK.Kit.stage(g, b);   ...  set.update(dt);   ...  set.free();
   makes the groups for you and keeps the windmills turning ({most: 12} for
   only so many of them: each is a draw call or two of its own).

   What it costs: a prop is 1 to 60 parts and about 1,500 triangles, built in
   well under a millisecond; a street of two hundred takes about 80 ms on a
   desktop, so build a map once and keep the group.  Each kind of mesh in a
   group is a draw call and each different sign a cell of the atlas (it has
   256): a crowd of small mixed things is cheaper with b.few = 1, which keeps
   the round shapes to one weight each.  The kit's own meshes are made the
   first time they are drawn, so what a map does not use costs it nothing. */
(function (global) {
  'use strict';

  var PK = global.PK, X = PK.xf;
  var PI = Math.PI, TAU = PI * 2, HALF = PI / 2;
  var sin = Math.sin, cos = Math.cos, abs = Math.abs, max = Math.max, min = Math.min;
  var shade = PK.color.shade, mix = PK.color.mix;

  var K = PK.Kit = { props: {}, shade: shade, mix: mix, rng: PK.rng };

  /* the colours most things are made of, so a map hangs together */
  var C = K.C = {
    WOOD: '#9a6238', DARKWOOD: '#5f3d26', PALEWOOD: '#d9ab6c', TRUNK: '#7a4c2c', IRON: '#454b55', STEEL: '#a9b1bc',
    STONE: '#9599a3', DARKSTONE: '#6a6e79', SAND: '#ead9a6', GLASS: '#6fa6d6', DARKGLASS: '#35506e', WIN: '#ffd77e',
    RED: '#d8392f', ORANGE: '#f28a2a', YELLOW: '#f7c832', LIME: '#8fca45', GREEN: '#42a04b', DARKGREEN: '#2c7540', TEAL: '#23a69a',
    SKY: '#52b6ea', BLUE: '#2f6fd4', NAVY: '#2a3a66', PURPLE: '#7f4fd0', PINK: '#f47bb0', CREAM: '#f7ecd0', WHITE: '#f7f7f3',
    INK: '#23262e', TYRE: '#24262c', GOLD: '#f5b82e', BRASS: '#d9a441', SKIN: '#f5cd30', LAMP: '#ffe9a6', SNOW: '#f3f8fd'
  };

  // =============================================================== the builder
  /* Where the next part goes: a turn and a move (m), a size (k) and, while it
     has only ever been turned about the upright -- which is nearly always --
     that turn as one number, so that parts keep the simple angles they were
     written with. */
  function frame(from, x, y, z, rx, ry, rz, k) {
    var s = from.k;
    return { m: X.mul(from.m, X.make((x || 0) * s, (y || 0) * s, (z || 0) * s, rx, ry, rz)),
             k: s * (k > 0 && isFinite(k) ? k : 1), yaw: from.yaw + (ry || 0), flat: from.flat && !rx && !rz };
  }
  function origin() { return { m: X.identity(), k: 1, yaw: 0, flat: true }; }

  function Builder(seed) {
    this.parts = [];
    this.marks = [];
    this.movers = [];
    this.seed = seed === undefined || seed === null ? 1 : seed;
    this.f = this.base = origin();
    this.stack = [];
    this.spots = [];          // where scatter has already put things
    this.hue = null;          // the colour a stamp may change
    this.mv = -1;             // which mover the parts belong to
    this.few = 0;             // 1: fewer kinds of mesh, for a crowd of small things
    this.who = '';
  }
  var B = Builder.prototype;

  B.at = function (x, y, z, yaw, k) { this.f = frame(this.base, x, y, z, 0, yaw, 0, k); return this; };
  B.push = function (x, y, z, rx, ry, rz, k) { this.stack.push(this.f); this.f = frame(this.f, x, y, z, rx, ry, rz, k); return this; };
  B.pop = function () { if (this.stack.length) this.f = this.stack.pop(); return this; };
  /* where a point of the frame's is on the map */
  B.point = function (x, y, z) { var k = this.f.k; return X.point(this.f.m, x * k, y * k, z * k); };

  /* The round shapes come in three weights, and the size of the thing picks
     one: a berry does not need a planet's triangles, and a planet does not
     want a berry's corners.  So do the fussiest of the others: a tulip in a
     bed of twenty is not cut like a tulip ten studs tall.  Every kind of mesh
     is a draw call, though, so for a scatter of small mixed things b.few = 1
     keeps to one middling weight whatever the size. */
  var WEIGHTS = {
    sph: ['pk_bead', 0.62, 'pk_ball', 6], hemi: ['pk_dome', 5], capsule: ['pk_pill', 4], cyl: ['pk_stick', 0.42, 'cyl', 4.5, 'pk_drum', Infinity],
    torus: ['pk_loop', 1.7, 'torus', 7, 'pk_hoop', Infinity], rbox: ['pk_soft', 5],
    egg: ['pk_egg', 3], petalcup: ['pk_tulip', 4], flower: ['pk_daisy', 1.6], pumpkin: ['pk_gourd', 2.4], fan: ['pk_shell', 4],
        ruffle: ['pk_frill', 4],
    spikecrown: ['pk_crown', 4], spiral: ['pk_spring', 5], leaf: ['pk_leaf', 2.6], pk_band: ['pk_strap', 2.4]
  };
  var FEW = { sph: 'pk_ball', hemi: 'pk_dome', capsule: 'pk_pill', cyl: 'cyl', torus: 'torus', rbox: 'pk_soft' };
  function weigh(t, s, few) {
    var list = WEIGHTS[t];
    if (few && FEW[t]) return FEW[t];
    if (list) for (var i = 0; i < list.length; i += 2) if (s < list[i + 1]) return list[i];
    return t;
  }

  B.add = function (t, x, y, z, w, h, d, col, o) {
    var f = this.f, k = f.k, m = f.m, r = o && o.r;
    t = weigh(t, (t === 'cyl' || t === 'capsule' ? max(w, d) : max(w, h, d)) * k, this.few);
    x *= k; y *= k; z *= k;
    var p = { t: t, p: [m[0] * x + m[1] * y + m[2] * z + m[3], m[4] * x + m[5] * y + m[6] * z + m[7], m[8] * x + m[9] * y + m[10] * z + m[11]],
              s: [w * k, h * k, d * k], c: col || '#9aa0a8' };
    if (!f.flat) p.r = X.euler(r ? X.mul(m, X.make(0, 0, 0, r[0], r[1], r[2])) : m);
    else if (r) p.r = [r[0], r[1] + f.yaw, r[2]];
    else if (f.yaw) p.r = [0, f.yaw, 0];
    if (o) {
      if (o.st) p.st = 1;
      if (o.m) p.m = o.m;
      if (o.a !== undefined) p.a = o.a;
      if (o.glow) p.glow = o.glow;
      if (o.dec) p.dec = o.dec;
      if (o.dw) p.dw = 1;
      if (o.tint) p.tint = 1;
    }
    if (this.hue && col === this.hue) p.tint = 1;
    if (this.mv >= 0) p.mv = this.mv;
    this.parts.push(p);
    return p;
  };
  B.up = function (t, x, y0, z, w, h, d, col, o) { return this.add(t, x, y0 + h / 2, z, w, h, d, col, o); };
  B.box = function (x, y0, z, w, h, d, col, o) { return this.add(o && o.t || 'box', x, y0 + h / 2, z, w, h, d, col, o); };
  /* a bar from a to c, ``w`` thick (o.d: a different depth) */
  B.rod = function (a, c, w, col, o) {
    var dx = c[0] - a[0], dy = c[1] - a[1], dz = c[2] - a[2], flat = Math.sqrt(dx * dx + dz * dz), len = Math.sqrt(flat * flat + dy * dy);
    var q = {}, i;
    for (i in o) q[i] = o[i];
    q.r = [Math.atan2(flat, dy), flat > 1e-6 ? Math.atan2(dx, dz) : 0, 0];
    return this.add(q.t || 'cyl', (a[0] + c[0]) / 2, (a[1] + c[1]) / 2, (a[2] + c[2]) / 2, w, max(len, 0.01), q.d || w, col, q);
  };
  /* a rope that sags between a and c: o.sag, o.n pieces */
  B.rope = function (a, c, w, col, o) {
    o = o || {};
    var n = max(1, Math.round(o.n || (o.sag ? 6 : 1))), last = a;
    for (var i = 1; i <= n; i++) {
      var at = hung(a, c, i / n, o.sag || 0);
      this.rod(last, at, w || 0.14, col || '#caa56a', o);
      last = at;
    }
    return this;
  };
  function hung(a, c, t, sag) {
    return [a[0] + (c[0] - a[0]) * t, a[1] + (c[1] - a[1]) * t - 4 * sag * t * (1 - t), a[2] + (c[2] - a[2]) * t];
  }
  /* Something every so often along a hanging line: fn(b, point, i, t, yaw).
     What it builds hangs from the line, facing across it. */
  B.along = function (a, c, sag, n, fn) {
    var yaw = Math.atan2(c[0] - a[0], c[2] - a[2]) - HALF;
    for (var i = 0; i < n; i++) {
      var t = (i + 0.5) / n, p = hung(a, c, t, sag || 0);
      this.push(p[0], p[1], p[2], 0, yaw, 0);
      fn(this, i, t);
      this.pop();
    }
    return this;
  };
  function span(a, c) { return Math.sqrt((a[0] - c[0]) * (a[0] - c[0]) + (a[1] - c[1]) * (a[1] - c[1]) + (a[2] - c[2]) * (a[2] - c[2])); }
  B.stringLights = function (a, c, o) {
    o = o || {};
    var cols = o.cols || [C.LAMP], sag = o.sag === undefined ? span(a, c) * 0.08 : o.sag, n = o.n || max(3, Math.round(span(a, c) / 1.5)),
        lit = o.lit !== 0;
    this.rope(a, c, 0.08, o.wire || '#2c3038', { sag: sag, n: min(8, n) });
    return this.along(a, c, sag, n, function (b, i) {
      b.up('cyl', 0, -0.3, 0, 0.18, 0.3, 0.18, '#2c3038');
      b.add('sph', 0, -0.48, 0, 0.44, 0.52, 0.44, cols[i % cols.length], lit ? { glow: 1 } : null);
    });
  };
  B.bunting = function (a, c, o) {
    o = o || {};
    var cols = o.cols || [C.RED, C.YELLOW, C.BLUE, C.GREEN], sag = o.sag === undefined ? span(a, c) * 0.08 : o.sag, n = o.n
        || max(3, Math.round(span(a, c) / 1.2));
    this.rope(a, c, 0.07, '#f4efe2', { sag: sag, n: min(8, n) });
    return this.along(a, c, sag, n, function (b, i) { b.add('tri', 0, -0.52, 0, 0.92, 1.1, 0.5, cols[i % cols.length], { r: [0, 0, PI] }); });
  };
  /* a wheel that rolls along z: o.col the tyre, o.hub; o.spokes: 1 for a
     cart's, all one colour */
  B.wheel = function (x, y, z, size, width, o) {
    o = o || {};
    var side = x < 0 ? -1 : 1, turn = [0, 0, HALF];
    if (o.spokes) {
      this.add('pk_spoked', x, y, z, size, width * 1.2, size, o.col || '#8a5a34', { r: turn, m: o.m });
      this.add('cyl', x, y, z, size * 0.17, width * 1.5, size * 0.17, o.hub || shade(o.col || '#8a5a34', 0.3), { r: turn });
      return this;
    }
    this.add('cyl', x, y, z, size, width, size, o.col || C.TYRE, { r: turn });
    this.add('cyl', x + side * 0.05, y, z, size * 0.56, width, size * 0.56, o.hub || '#d5d9df', { r: turn, m: 'metal' });
    this.add('cyl', x + side * 0.1, y, z, size * 0.2, width, size * 0.2, shade(o.hub || '#d5d9df', -0.3), { r: turn });
    return this;
  };
  /* four of them: half the track, half the wheelbase, size, width */
  B.wheels = function (hx, hz, size, width, o) {
    var y = size / 2, dz = o && o.dz || 0;
    this.wheel(-hx, y, dz + hz, size, width, o); this.wheel(hx, y, dz + hz, size, width, o);
    this.wheel(-hx, y, dz - hz, size, width, o); this.wheel(hx, y, dz - hz, size, width, o);
    return this;
  };
  function sign(text, bg, fg, aspect) {
    text = String(text === undefined || text === null ? '' : text).replace(/~/g, '-');          // ~ is what holds a sign's name together
    return 't~' + text + '~' + (bg || '#f7f7f3') + '~' + (fg || '#23262e') + '~' + (+aspect || 3).toFixed(2);
  }
  B.sign = function (text, x, y0, z, w, h, d, bg, fg, o) {
    var q = {}, i;
    for (i in o) q[i] = o[i];
    q.dec = sign(text, bg, fg, w / h);
    return this.box(x, y0, z, w, h, d, bg || '#f7f7f3', q);
  };
  /* four legs at the corners of w x d, from the floor to h */
  B.legs = function (w, d, h, t, col, o) {
    for (var i = 0; i < 4; i++) this.up(o && o.t || 'box', (i % 2 ? 1 : -1) * (w - t) / 2, 0, (i < 2 ? 1 : -1) * (d - t) / 2, t, h, t, col, o);
    return this;
  };
  /* A friendly face on a flat front: two eyes with a glint, a smile, and
     cheeks if wanted (o.cheek, a colour).  ``size`` is about its width; for
     the front of a ball, o.round is how round it is (the ball's radius). */
  B.face = function (x, y, z, size, o) {
    o = o || {};
    var e = size * 0.2, g = size * (o.gap || 0.27), ink = o.ink || C.INK, R = o.round || 0, s, i;
    // where the front of it is, dx and dy away from the middle of the face
    function front(dx, dy) { return R ? z - R + Math.sqrt(max(0, R * R - dx * dx - dy * dy)) : z; }
    for (i = -1; i < 2; i += 2) {
      if (o.shut) this.add('arch', x + i * g, y + e * 0.2, front(g, e * 0.2), e * 1.5, e * 0.8, e, ink, { r: [0, 0, PI] });
      else {
        this.add('sph', x + i * g, y + e * 0.3, front(g, e * 0.3), e, e * 1.35, e * 0.6, ink);
        this.add('sph', x + i * g + e * 0.18, y + e * 0.62, front(g, e * 0.3) + e * 0.24, e * 0.36, e * 0.4, e * 0.2, '#ffffff', { glow: 0.6 });
      }
      if (o.cheek) this.add('sph', x + i * g * 1.55, y - e * 1.1, front(g * 1.55, e * 1.1) - e * 0.1, e * 1.15, e * 0.7, e * 0.4, o.cheek);
    }
    if (o.smile !== 0) {
      s = size * 0.4 * (o.smile || 1); this.add('arch', x, y - e * 1.25, front(0, e * 1.25), s, s * 0.62, e * 0.8, ink, { r: [0, 0, PI] });
    }
    return this;
  };

  // ------------------------------------------------- moving parts and marks
  /* Parts that would turn or swing.  They are baked in where they belong like
     any others; PK.Kit.stage lifts them out and moves them about the point
     given.  how: {spin: radians a second} or {swing: how far, rate: how many
     times a second} or {bob: how high, rate}, axis: 'x' | 'y' | 'z' */
  B.mover = function (name, x, y, z, how, fn) {
    var was = this.mv, f;
    this.push(x, y, z);
    f = this.f;
    this.mv = this.movers.length;
    this.movers.push({ name: name, prop: this.who, m: f.m.slice(), k: f.k, up: was, how: how || {} });
    fn(this);
    this.mv = was;
    return this.pop();
  };
  B.mark = function (name, x, y, z, more) {
    var q = { name: name, prop: this.who, p: this.point(x || 0, y || 0, z || 0), k: this.f.k, yaw: this.f.yaw }, i;
    for (i in more) q[i] = more[i];
    if (this.mv >= 0) q.mv = this.mv;
    this.marks.push(q);
    return this;
  };
  /* every mark of a name (all of them for none) */
  B.marked = function (name) { return this.marks.filter(function (q) { return !name || q.name === name; }); };

  // --------------------------------------------------------------- any prop
  var missing = {};
  function warn(what) { if (!missing[what]) { missing[what] = 1; if (global.console) console.warn('[kit] ' + what); } }

  /* what a prop is built with: its own defaults, and the map's wishes over
     them.  A default of any(...) is drawn by lot, and drawn even when it is
     not needed, so choosing a colour never changes the shape. */
  function wishes(P, o, r) {
    var q = {}, i, d, v;
    for (i in P.opts) {
      d = P.opts[i]; v = o[i];
      if (d && d.any) {
        var u = r(); d = d.any; if (v && v.any) v = v.any; if (Array.isArray(v) && v.length) { d = v; v = undefined; }
        if (v === undefined || v === null || Array.isArray(v)) v = d[Math.floor(u * d.length) % d.length];
      }
      q[i] = v === undefined || v === null ? d : v;
    }
    for (i in o) if (!(i in q)) q[i] = o[i];
    return q;
  }
  B.put = function (name, x, y, z, o) {
    o = o || {};
    x = +x || 0; y = +y || 0; z = +z || 0;
    var at = Math.round(x * 8) + ',' + Math.round(z * 8), keep, n, r, P;
    var seed = PK.hash(this.seed + '/' + (o.seed === undefined ? at + '/' + Math.round(y * 8) : 'own' + o.seed) + '/'
        + (Array.isArray(name) ? 'any' : name));
    r = PK.rng(seed);
    if (Array.isArray(name)) name = r.pick(name);
    P = K.props[name];
    if (!P) { warn('there is no prop called "' + name + '"'); return this; }
    keep = { f: this.f, base: this.base, hue: this.hue, who: this.who, mv: this.mv, stack: this.stack.length, parts: this.parts.length };
    this.f = this.base = frame(this.f, x, y, z, +o.rx || 0, +o.yaw || 0, +o.rz || 0, o.k);
    n = wishes(P, o, r);
    this.hue = typeof n.col === 'string' ? n.col : null;
    this.who = name;
    // one bad wish must never cost a map: the prop is left out, and said so
    try { P.fn(this, n, r); } catch (e) { this.parts.length = keep.parts; warn(name + ' could not be built: ' + e); }
    this.f = keep.f; this.base = keep.base; this.hue = keep.hue; this.who = keep.who; this.mv = keep.mv;
    this.stack.length = keep.stack;
    return this;
  };

  // ----------------------------------------------------------- many of them
  function sizeOf(name) { var P = K.props[name]; return P ? P.size : [2, 2, 2]; }
  function reach(name, k) { var s = sizeOf(name); return min(max(s[0], s[2]), min(s[0], s[2]) * 1.8) / 2 * k; }
  function between(v, r, a, c) { return Array.isArray(v) ? r.range(v[0], v[1]) : (v === undefined ? r.range(a, c) : v); }
  /* o: names  a name, a list of them, {name: how often}, or
                fn(b, 0, 0, 0, k, r) that builds one itself, the builder
                already standing on the spot
        n       how many
        area    {x0, x1, z0, z1}, {x, z, r} (a round one, r0 for a hole in
                it), or fn(r) -> [x, z]
        avoid   fn(x, z, reach) -> true where nothing may stand
        y       a height, or fn(x, z)
        k       a size, or [least, most] (0.85..1.2)
        yaw     a turn, or [least, most]; any way round by itself
        gap     how much room each keeps, in its own widths (0.8; 0 for none)
        o       options for every one of them */
  B.scatter = function (o) {
    o = o || {};
    var r = PK.rng(PK.hash(this.seed + '/scatter/' + (o.seed === undefined ? this.spots.length + '/' + (o.n || 10) : o.seed)));
    var a = o.area || { x0: -20, x1: 20, z0: -20, z1: 20 }, gap = o.gap === undefined ? 0.8 : o.gap, names = o.names || 'bush', self = this;
    var pairs = names && typeof names === 'object' && !Array.isArray(names) ? Object.keys(names).map(function (k) { return [k, names[k]]; }) : null;
    var n = max(0, Math.round(o.n === undefined ? 10 : o.n));
    function where() {
      if (typeof a === 'function') return a(r) || [0, 0];
      if (a.r !== undefined) {
        var t = r() * TAU, in0 = (a.r0 || 0) / (a.r || 1), d = a.r * Math.sqrt(in0 * in0 + (1 - in0 * in0) * r());
        return [(a.x || 0) + sin(t) * d, (a.z || 0) + cos(t) * d];
      }
      return [r.range(a.x0, a.x1), r.range(a.z0, a.z1)];
    }
    for (var i = 0; i < n; i++) {
      var name = typeof names === 'function' ? null : (pairs ? (pairs.length ? r.weighted(pairs) : null)
          : (Array.isArray(names) ? r.pick(names) : names));
      if (!name && typeof names !== 'function') break;
      var k = between(o.k, r, 0.85, 1.2), room = name ? reach(name, k) : (o.room || 1) * k, at = null;
      for (var tries = 0; tries < 14; tries++) {
        var p = where();
        if (o.avoid && o.avoid(p[0], p[1], room)) continue;
        if (gap && !clear(p, room)) continue;
        at = p;
        break;
      }
      if (!at) continue;
      if (gap) this.spots.push([at[0], at[1], room]);
      var y = typeof o.y === 'function' ? o.y(at[0], at[1]) : (o.y || 0), yaw = between(o.yaw, r, 0, TAU);
      if (name) {
        var q = { k: k, yaw: yaw }, j;
        for (j in o.o) q[j] = o.o[j];
        this.put(name, at[0], y, at[1], q);
      } else { this.push(at[0], y, at[1], 0, yaw, 0, 1); names(this, 0, 0, 0, k, r); this.pop(); }
    }
    function clear(p, room) {
      for (var s = 0; s < self.spots.length; s++) {
        var q = self.spots[s], dx = q[0] - p[0], dz = q[1] - p[1], d = (q[2] + room) * gap;
        if (dx * dx + dz * dz < d * d) return false;
      }
      return true;
    }
    return this;
  };
  /* What goes to each one of a row or a ring: whatever is in o but not about
     the row itself (its own words), and what is in o.o, as scatter has it. */
  function toEach(o, own, yaw) {
    var q = {}, j;
    for (j in o) if (j !== 'o' && own.indexOf(j) < 0) q[j] = o[j];
    for (j in o.o) q[j] = o.o[j];
    q.yaw = yaw + (+q.yaw || 0);
    return q;
  }
  /* A line of them from a to c ([x, y, z]).  o.gap apart (or o.n of them),
     fronts to one side of the line: the left as you walk it, or the right
     with o.side = -1.  Everything else in o goes to each (a prop's own n in
     o.o). */
  B.row = function (name, a, c, o) {
    o = o || {};
    var dx = c[0] - a[0], dz = c[2] - a[2], len = Math.sqrt(dx * dx + dz * dz), list = Array.isArray(name) ? name : [name];
    var gap = o.gap || sizeOf(list[0])[0] * (o.k || o.o && o.o.k || 1) * 1.02, n = o.n || max(1, Math.round(len / gap)), yaw = Math.atan2(dx, dz)
        + (o.side < 0 ? -HALF : HALF);
    for (var i = 0; i < n; i++) {
      var t = (i + 0.5) / n;
      this.put(list[i % list.length], a[0] + dx * t, a[1] + (c[1] - a[1]) * t, a[2] + dz * t, toEach(o, ['n', 'gap', 'side'], yaw));
    }
    return this;
  };
  /* n of them round a point, facing in (o.out: 1 for out); o.y, o.from */
  B.round = function (name, x, z, radius, n, o) {
    o = o || {};
    for (var i = 0; i < n; i++) {
      var t = (o.from || 0) + i / n * TAU;
      this.put(Array.isArray(name) ? name[i % name.length] : name, x + sin(t) * radius, o.y || 0, z + cos(t) * radius,
          toEach(o, ['y', 'from', 'out'], t + (o.out ? 0 : PI)));
    }
    return this;
  };

  PK.kit = function (seed) { return new Builder(seed); };
  K.Builder = Builder;

  // =============================================================== the register
  /* prop(name, size, tags, options, fn(b, o, r)): options are the prop's own,
     with their defaults; r is its luck (PK.rng) */
  function any() { return { any: Array.prototype.slice.call(arguments) }; }
  function prop(name, size, tags, opts, fn) {
    var P = K.props[name] = { name: name, fn: fn, size: size, tags: tags.split(' '), opts: opts || {} };
    P.stands = P.tags.indexOf('hang') >= 0 ? 'hang' : (P.tags.indexOf('deck') >= 0 ? 'deck' : 'floor');
    return P;
  }
  K.any = any;
  K.prop = prop;
  K.sign = sign;
  K.names = function () { return Object.keys(K.props); };
  /* every prop with a tag (or with all of 'food small') */
  K.find = function (tag) {
    var want = String(tag || '').split(/[ ,]+/).filter(Boolean);
    return Object.keys(K.props).filter(function (n) {
      return want.every(function (t) { return K.props[n].tags.indexOf(t) >= 0 || n === t; });
    });
  };
  K.tags = function () {
    var seen = {}, n, i;
    for (n in K.props) for (i = 0; i < K.props[n].tags.length; i++) seen[K.props[n].tags[i]] = (seen[K.props[n].tags[i]] || 0) + 1;
    return seen;
  };
  /* one prop's parts, on its own */
  K.parts = function (name, o) { return new Builder(o && o.seed).put(name, 0, 0, 0, o).parts; };

  /* The real bounds of a list of parts, corner by corner: {lo, hi, size}. */
  var hulls = null;
  function points(kind) {
    var all = hulls || (hulls = { mesh: Geometry.build() });
    if (all[kind]) return all[kind];
    var src = (all.mesh[kind] || all.mesh.box).positions, seen = {}, out = [];
    for (var i = 0; i < src.length; i += 3) {
      var key = src[i].toFixed(4) + src[i + 1].toFixed(4) + src[i + 2].toFixed(4);
      if (!seen[key]) { seen[key] = 1; out.push(src[i], src[i + 1], src[i + 2]); }
    }
    return (all[kind] = out);
  }
  K.measure = function (parts) {
    var lo = [Infinity, Infinity, Infinity], hi = [-Infinity, -Infinity, -Infinity];
    parts.forEach(function (p) {
      var r = p.r || [0, 0, 0], m = X.make(p.p[0], p.p[1], p.p[2], r[0], r[1], r[2], p.s[0], p.s[1], p.s[2]), q = points(p.t), i, j, v;
      for (i = 0; i < q.length; i += 3) {
        for (j = 0; j < 3; j++) {
          v = m[j * 4] * q[i] + m[j * 4 + 1] * q[i + 1] + m[j * 4 + 2] * q[i + 2] + m[j * 4 + 3];
          if (v < lo[j]) lo[j] = v;
          if (v > hi[j]) hi[j] = v;
        }
      }
    });
    if (!parts.length) { lo = [0, 0, 0]; hi = [0, 0, 0]; }
    return { lo: lo, hi: hi, size: [hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2]] };
  };

  // =============================================================== on the stage
  /* A builder's work as groups that live: everything still in one, and each
     mover in one of its own, turning.
       var set = PK.Kit.stage(g, b, {group options});
       set.update(dt);  set.at(x, y, z, yaw);  set.free();
       set.still, set.marks, set.movers ([{name, prop, group, how, on}])
     Every mover is a few draw calls of its own, so a map with forty of them
     says which are worth it -- most: 12, the first twelve built, or live:
     fn(mover) -> true -- and the others stand still. */
  K.stage = function (g, b, opts) {
    opts = opts || {};
    var most = opts.most === undefined ? Infinity : opts.most, still = [], made = [], i, set;
    var live = b.movers.map(function (v, n) {
      return n < most && (!opts.live || !!opts.live(v, n));
    } ), lists = b.movers.map(function () {
      return [];
    });
    b.parts.forEach(function (p) { (p.mv === undefined || !live[p.mv] ? still : lists[p.mv]).push(p); });
    var root = g.group(still, opts);
    set = { still: root, marks: b.marks, t: 0, movers: [] };
    b.movers.forEach(function (v, n) {
      if (!live[n]) return;
      var up = v.up >= 0 ? made[v.up] : null, home = up ? X.mul(X.invertRigid(b.movers[v.up].m), v.m) : v.m, back = X.invertRigid(v.m);
      var parts = lists[n].map(function (p) {
        var q = {}, j, r = p.r || [0, 0, 0], m = X.mul(back, X.make(p.p[0], p.p[1], p.p[2], r[0], r[1], r[2]));
        for (j in p) q[j] = p[j];
        q.p = [m[3], m[7], m[11]]; q.r = X.euler(m);
        return q;
      });
      var gr = g.group(parts, opts);
      gr.parent = up ? up.group : root;
      gr.m = home;
      made[n] = { name: v.name, prop: v.prop, group: gr, how: v.how, home: home, m: new Array(12), k: v.k, on: true, t: 0,
          seed: PK.hash1(n + 1) * TAU };
      set.movers.push(made[n]);
    });
    set.update = function (dt) {
      dt = dt > 0 ? dt : 0;
      set.t += dt;
      for (i = 0; i < set.movers.length; i++) {
        var v = set.movers[i], h = v.how, a = 0, y = 0;
        if (!v.on) continue;
        v.t += dt;
        if (h.spin) a = v.t * h.spin;
        if (h.swing) a += sin(v.t * (h.rate || 0.5) * TAU + (h.phase === undefined ? v.seed : h.phase)) * h.swing;
        if (h.bob) y = sin(v.t * (h.rate || 0.5) * TAU + (h.phase === undefined ? v.seed : h.phase)) * h.bob * v.k;
        v.group.m = X.mul(v.home, X.make(0, y, 0, h.axis === 'x' ? a : 0, h.axis === 'y' || !h.axis ? a : 0, h.axis === 'z' ? a : 0), v.m);
      }
    };
    set.at = function (x, y, z, yaw) { root.at(x, y, z); if (yaw !== undefined) root.rot[1] = yaw; return set; };
    set.free = function () { set.movers.forEach(function (v) { v.group.free(); }); root.free(); set.movers = []; };
    set.update(0);
    return set;
  };

  /* Rows of windows on a wall that faces +z: ``w`` across, from y0, each
     floor ``h`` tall, at depth z.  ``lit`` is the share of them with a light
     on. */
  K.windows = function (b, w, y0, floors, perFloor, h, z, lit, r, colLit, colDark) {
    for (var f = 0; f < floors; f++) {
      for (var i = 0; i < perFloor; i++) {
        var px = -w / 2 + (i + 0.5) * w / perFloor, on = lit && (lit >= 1 || r() < lit);
        b.box(px, y0 + f * h + h * 0.25, z, w / perFloor * 0.55, h * 0.5, 0.3, on ? (colLit || C.WIN) : (colDark || C.GLASS), on ? { glow: 1 }
            : null);
      }
    }
  };
  /* one good window: a frame, the pane, its bars (0 for none, 1 for only the
     one across) and a sill */
  K.window = function (b, x, y0, z, w, h, o) {
    o = o || {};
    var trim = o.trim || C.WHITE;
    b.box(x, y0, z, w, h, 0.24, trim);
    b.box(x, y0 + 0.16, z + 0.06, w - 0.32, h - 0.32, 0.24, o.lit ? (o.litCol || C.WIN) : (o.glass || C.GLASS), o.lit ? { glow: 1 } : null);
    if (o.bars !== 0) {
      if (o.bars !== 1) b.box(x, y0 + 0.16, z + 0.1, 0.13, h - 0.32, 0.24, trim);
      if (h > 1.8) b.box(x, y0 + h * 0.52, z + 0.1, w - 0.32, 0.13, 0.22, trim);
    }
    if (o.sill !== 0) b.box(x, y0 - 0.2, z + 0.12, w + 0.36, 0.22, 0.46, trim);
    if (o.shutters) {
      b.box(x - w / 2 - 0.42, y0, z + 0.02, 0.66, h, 0.2, o.shutters);
      b.box(x + w / 2 + 0.42, y0, z + 0.02, 0.66, h, 0.2, o.shutters);
    }
  };

  /* The back of a building, for the game whose camera goes round it, in three
     parts or so.  z is the wall's; everything across is as seen from behind.
       rows [y ...]   a printed row of sash windows standing at each height,
                      w wide (9) about x (0)
       door [x, y]    a back door, a little window and a vent, 7.5 by 5.2
       pipe [x, h]    a drainpipe */
  K.backWall = function (b, z, o) {
    var w = o.w || 9;
    b.push(0, 0, z, 0, PI, 0);
    (o.rows || []).forEach(function (y) {
      b.box(o.x || 0, y, 0, w, w * 0.355, 0.1, '#ffffff', { a: -1, dec: o.lit ? 'pk_sashes_lit' : 'pk_sashes', glow: o.lit ? 0.8 : 0 });
    });
    if (o.door) b.box(o.door[0], o.door[1], 0, 7.5, 5.2, 0.1, '#ffffff', { a: -1, dec: 'pk_backdoor' });
    if (o.pipe) b.up('cyl', o.pipe[0], 0, 0.14, 0.4, o.pipe[1], 0.4, o.iron || '#8d95a3');
    b.pop();
  };

  // ================================================================= the shapes
  /* A few meshes of the kit's own, made the way shapes.js makes its: what a
     prop would otherwise need five boxes to suggest.  Their names are known at
     once, but each is only made when somebody first reads its points: a map
     uses a dozen of these, and a phone should not have to wait for all fifty. */
  var S = global.Shapes, G = global.Geometry;
  K.shapes = {};                              // name -> the size it was modelled at

  /* a property that is worked out the first time it is read */
  function later(on, key, make) {
    Object.defineProperty(on, key, { enumerable: true, configurable: true, get: function () {
      var v = make();
      Object.defineProperty(on, key, { enumerable: true, value: v });
      return v;
    } });
  }
  /* make() gives a mesh, or an outline for S.finish to make one of */
  function cut(name, make) {
    var mesh = {}, done = null;
    function all() {
      if (!done) { done = make(); done = done.positions ? { mesh: done } : S.finish(done); }
      return done;
    }
    ['positions', 'normals', 'uvs', 'indices'].forEach(function (a) { later(mesh, a, function () { return all().mesh[a]; }); });
    G.register('pk_' + name, mesh);
    return all;
  }
  /* the same, for a shape with proportions of its own that are worth keeping */
  function shape(name, make) {
    var all = cut(name, make);
    later(K.shapes, 'pk_' + name, function () { return all().size; });
  }

  /* flat-faced: a list of [points, normal]; the normal is worked out from the
     points (and faced away from the middle) unless it is given */
  function solid(faces) {
    var b = { p: [], n: [], u: [], i: [] }, uv = { 3: [[0, 0], [1, 0], [0.5, 1]], 4: [[0, 0], [1, 0], [1, 1], [0, 1]] };
    faces.forEach(function (f) {
      var q = f[0], n = f[1], at = b.p.length / 3, i;
      if (!n) {
        n = PK.v3.norm(PK.v3.cross(PK.v3.sub(q[1], q[0]), PK.v3.sub(q[2], q[0])));
        var mid = q.reduce(function (s, v) { return PK.v3.add(s, v); }, [0, 0, 0]);
        if (PK.v3.dot(n, mid) < 0) n = PK.v3.scale(n, -1);
      }
      for (i = 0; i < q.length; i++) {
        var t = (uv[q.length] || [])[i] || [0.5, 0.5];
        b.p.push(q[i][0], q[i][1], q[i][2]); b.n.push(n[0], n[1], n[2]); b.u.push(t[0], t[1]);
      }
      for (i = 1; i < q.length - 1; i++) b.i.push(at, at + i, at + i + 1);
    });
    return b;
  }
  /* turn a finished outline over: fn maps a point (and a normal) */
  function mapped(b, fn) {
    for (var i = 0; i < b.p.length; i += 3) {
      var p = fn(b.p[i], b.p[i + 1], b.p[i + 2]), n = fn(b.n[i], b.n[i + 1], b.n[i + 2]);
      for (var j = 0; j < 3; j++) { b.p[i + j] = p[j]; b.n[i + j] = n[j]; }
    }
    return b;
  }
  function joined(list) {
    var out = { p: [], n: [], u: [], i: [] };
    list.forEach(function (b) {
      var at = out.p.length / 3;
      out.p = out.p.concat(b.p); out.n = out.n.concat(b.n); out.u = out.u.concat(b.u);
      out.i = out.i.concat(b.i.map(function (k) { return k + at; }));
    });
    return out;
  }
  /* fn(0 .. 1, k) at n even steps and both ends */
  function steps(n, fn) {
    var out = [];
    for (var k = 0; k <= n; k++) out.push(fn(k / n, k));
    return out;
  }
  /* a smooth line through points, open at both ends */
  function curve(q, per) {
    var out = [];
    for (var i = 0; i < q.length - 1; i++) for (var k = 0; k < per; k++) {
      var t = k / per, a = q[max(0, i - 1)], b = q[i], c = q[i + 1], d = q[min(q.length - 1, i + 2)];
      out.push([0, 1].map(function (j) {
        return 0.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t
            + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t * t * t);
      }));
    }
    out.push(q[q.length - 1]);
    return out;
  }
  /* {p, n}: the middles and normals of a mesh's n broadest faces, well apart
     -- where something may be stood on it (an asteroid's craters) */
  var broad = {};
  K.broadFaces = function (name, n) {
    var m = G && (G.extra[name] || G.build()[name]), key = name + '/' + n, q, all = [], out = [], v3 = PK.v3, t;
    if (broad[key] || !m) return broad[key] || [];
    q = m.positions;
    for (t = 0; t < m.indices.length; t += 3) {
      var v = [0, 1, 2].map(function (j) { var a = m.indices[t + j] * 3; return [q[a], q[a + 1], q[a + 2]]; });
      var c = v3.cross(v3.sub(v[1], v[0]), v3.sub(v[2], v[0])), p = v3.scale(v3.add(v3.add(v[0], v[1]), v[2]), 1 / 3), l = Math.sqrt(v3.dot(c, c));
      if (l > 1e-6) all.push({ p: p, n: v3.scale(c, (v3.dot(c, p) < 0 ? -1 : 1) / l), a: l });
    }
    all.sort(function (a, c) { return c.a - a.a; });
    for (t = 0; t < all.length && out.length < n; t++) if (out.every(function (f) { return v3.dot(f.n, all[t].n) < 0.3; })) out.push(all[t]);
    return (broad[key] = out);
  };

  function shapes() {
    var h = 0.5, UPISH = [0, Math.SQRT1_2, Math.SQRT1_2], DOWNISH = [0, Math.SQRT1_2, -Math.SQRT1_2];
    var FLOOR = [[[-h, 0, -h], [h, 0, -h], [h, 0, h], [-h, 0, h]], [0, -1, 0]];

    // lighter and heavier balls, domes, pills, sticks, hoops and soft boxes
    // than the engine's own (Builder.add picks by size)
    cut('bead', function () { return G.sphere(5, 8); });
    cut('ball', function () { return G.sphere(9, 14); });
    cut('stick', function () { return G.cylinder(8); });
    cut('drum', function () { return G.cylinder(36); });
    cut('loop', function () { return G.torus(14, 6); });
    cut('hoop', function () { return G.torus(40, 8); });
    cut('soft', function () { return G.roundedBox(0.09, 1); });
    cut('plump', function () { return G.roundedBox(0.2, 2); });
    cut('dome', function () { return S.lathe(steps(5, function (t) { return [cos(t * HALF) * h, sin(t * HALF) * h]; }), { segs: 18 }); });
    cut('pill', function () {
      return S.lathe(steps(4, function (t) { return [sin(t * HALF) * h, h - cos(t * HALF) * h]; })
          .concat(steps(4, function (t) { return [cos(t * HALF) * h, 2.5 + sin(t * HALF) * h]; })), { segs: 12 });
    });

    // small cuts of the engine's fussiest shapes, a tenth of the triangles
    cut('egg', function () {
      var side = steps(8, function (t) { var a = t * PI - HALF; return [cos(a) * h * (0.92 - 0.08 * sin(a)), 0.65 + sin(a) * 0.65]; });
      return S.lathe([[0, 0]].concat(side.slice(1, -1), [[0, 1.3]]), { segs: 14 });
    });
    cut('tulip', function () {
      return S.sheet(function (u, v) {
        var a = u * TAU, y = v * (0.62 + 0.38 * Math.pow(abs(cos(a * 2.5)), 0.6)), r = 0.22 + 0.28 * sin(min(1, y / 0.75) * HALF);
        return [cos(a) * r, y, sin(a) * r];
      }, 20, 4, 0.03, true);
    });
    cut('shell', function () {
      return S.sheet(function (u, v) {
        var a = (u - h) * 2.2, r = 0.1 + 0.4 * v;
        return [sin(a) * r, cos(a) * r, (abs((u * 9) % 1 - h) - 0.25) * 0.1 * v];
      }, 18, 2, 0.02, false);
    });
    cut('frill', function () {
      return S.sheet(function (u, v) {
        var a = u * TAU, r = 0.3 + 0.2 * v;
        return [cos(a) * r, sin(a * 10) * 0.06 * v, sin(a) * r];
      }, 40, 1, 0.02, false);
    });
    cut('crown', function () {
      return S.sheet(function (u, v) {
        var a = u * TAU, up = abs((u * 7) % 1 - h) * 2;
        return [cos(a) * h, v * (1 - 0.6 * up), sin(a) * h];
      }, 14, 1, 0.03, true);
    });
    cut('spring', function () {
      return S.tube(function (t) { var a = t * TAU * 4.5; return [cos(a) * 0.42, t, sin(a) * 0.42]; }, function () { return 0.06; }, 58, 5);
    });
    cut('daisy', function () {
      return S.extrude(steps(20, function (t) {
        var a = t * TAU, r = h * (0.42 + 0.58 * Math.pow(abs(cos(a * 2.5)), 0.7));
        return [cos(a + HALF) * r, sin(a + HALF) * r];
      }).slice(0, -1), { depth: 0.08, bevel: 0.012, smooth: 0.6 });
    });
    cut('leaf', function () {
      return S.extrude([[0, h], [0.16, 0.26], [0.22, 0.02], [0.17, -0.22], [0.05, -0.42], [0, -h], [-0.05, -0.42], [-0.17, -0.22], [-0.22, 0.02],
          [-0.16, 0.26]], { depth: 0.08, bevel: 0.015, smooth: 0.8 });
    });
    cut('strap', function () { return S.lathe([[0.46, -h, 1], [h, -h, 1], [h, h, 1], [0.46, h, 1], [0.46, -h, 1]], { segs: 18 }); });
    cut('gourd', function () {
      var side = steps(8, function (t) { var a = t * PI - HALF; return [h * Math.pow(cos(a), 0.7), 0.36 + sin(a) * 0.36]; });
      return S.lathe([[0, 0.03]].concat(side.slice(1, -1), [[0.05, 0.71], [0, 0.68]]), { segs: 32, ribs: 8, ribDepth: 0.14 });
    });

    // a pitched roof, its ridge along x
    shape('gable', function () {
      return solid([
        [[[-h, 0, h], [h, 0, h], [h, 1, 0], [-h, 1, 0]], UPISH], [[[h, 0, -h], [-h, 0, -h], [-h, 1, 0], [h, 1, 0]], DOWNISH],
        [[[h, 0, h], [h, 0, -h], [h, 1, 0]], [1, 0, 0]], [[[-h, 0, -h], [-h, 0, h], [-h, 1, 0]], [-1, 0, 0]], FLOOR]);
    });
    // a square pyramid
    shape('pyr', function () {
      return solid([
        [[[-h, 0, h], [h, 0, h], [0, 1, 0]], UPISH], [[[h, 0, -h], [-h, 0, -h], [0, 1, 0]], DOWNISH],
        [[[h, 0, h], [h, 0, -h], [0, 1, 0]], [Math.SQRT1_2, Math.SQRT1_2, 0]],
        [[[-h, 0, -h], [-h, 0, h], [0, 1, 0]], [-Math.SQRT1_2, Math.SQRT1_2, 0]], FLOOR]);
    });
    // the same with its top cut off: a car's windows, a plinth, a hopper
    shape('trap', function () {
      var k = 0.39;
      return solid([
        [[[-h, 0, h], [h, 0, h], [k, 1, k], [-k, 1, k]], [0, 0.24, 0.97]], [[[h, 0, -h], [-h, 0, -h], [-k, 1, -k], [k, 1, -k]], [0, 0.24, -0.97]],
        [[[h, 0, h], [h, 0, -h], [k, 1, -k], [k, 1, k]], [0.97, 0.24, 0]], [[[-h, 0, -h], [-h, 0, h], [-k, 1, k], [-k, 1, -k]], [-0.97, 0.24, 0]],
        [[[-k, 1, k], [k, 1, k], [k, 1, -k], [-k, 1, -k]], [0, 1, 0]], FLOOR]);
    });
    // a cone with its top cut off (pots, shades, lighthouses), and an open one
    shape('taper', function () { return S.lathe([[0.5, 0], [0.34, 1]], { segs: 22 }); });
    shape('cup', function () {
      return S.lathe([[0, 0], [0.38, 0, 1], [0.5, 1, 1], [0.45, 1, 1], [0.345, 0.07, 1], [0, 0.07]], { segs: 24, capTop: false, capBottom: false });
    });
    // a fluted column
    shape('flute', function () { return S.lathe([[0.5, 0], [0.46, 1]], { segs: 48, ribs: 12, ribDepth: 0.12 }); });
    // icing, soft ice cream, a turban: a rope of it wound up to a point
    shape('swirl', function () {
      return S.lathe([[0, 0]].concat(steps(34, function (t) {
        var lobe = 0.5 + 0.5 * cos((t * 4 % 1 - 0.5) * TAU);
        return [(1 - t * 0.93) * (0.41 + 0.09 * lobe) * (1 - Math.pow(t, 9)), 0.02 + t];
      })), { segs: 22 });
    });
    // a hill that grows out of the ground
    shape('mound', function () {
      return S.lathe(steps(14, function (t) { return [h * (1 - t), Math.pow(0.5 - 0.5 * cos(t * PI), 0.85)]; }), { segs: 28 });
    });

    // a fat ring: doughnuts, tyres, swimming rings
    shape('dough', function () {
      var fat = { p: [], n: [], u: [], i: [] }, A = 20, D = 10, i, k;
      for (i = 0; i <= A; i++) for (k = 0; k <= D; k++) {
        var a = i / A * TAU, d = k / D * TAU, r = 0.31 + 0.19 * cos(d), c = i * (D + 1) + k;
        fat.p.push(cos(a) * r, sin(d) * 0.19, sin(a) * r); fat.n.push(cos(d) * cos(a), sin(d), cos(d) * sin(a)); fat.u.push(i / A, k / D);
        if (i && k) fat.i.push(c, c - 1, c - D - 1, c - 1, c - D - 2, c - D - 1);
      }
      return fat;
    });
    // a thin hoop, square in section: rims, bands, rings of steel
    shape('band', function () { return S.lathe([[0.46, -h, 1], [h, -h, 1], [h, h, 1], [0.46, h, 1], [0.46, -h, 1]], { segs: 32 }); });
    // a wheel with eight spokes, lying flat like every other round thing
    shape('spoked', function () {
      var bar = G.box(), list = [S.lathe([[0.40, -h, 1], [h, -h, 1], [h, h, 1], [0.40, h, 1], [0.40, -h, 1]], { segs: 22 }),
          S.lathe([[0.13, -0.62], [0.13, 0.62]], { segs: 10 })];
      function copy(a) { return Array.prototype.slice.call(a); }
      steps(8, function (t, k) {
        var a = k * PI / 4, n = { p: [], n: copy(bar.normals), u: copy(bar.uvs), i: copy(bar.indices) }, q = bar.positions;
        if (k === 8) return;
        for (var i = 0; i < q.length; i += 3) n.p.push(0.26 + q[i] * 0.32, q[i + 1] * 0.6, q[i + 2] * 0.065);
        list.push(mapped(n, function (x, y, z) { return [x * cos(a) - z * sin(a), y, x * sin(a) + z * cos(a)]; }));
      });
      return joined(list);
    });
    // a wall with a round-topped way through it; and the way itself, solid
    shape('arch', function () {
      var top = steps(12, function (t) { return [cos(t * PI) * 0.31, 0.44 + sin(t * PI) * 0.36]; });
      return S.extrude([[-h, 0], [-h, 1], [h, 1], [h, 0], [0.31, 0]].concat(top, [[-0.31, 0]]), { depth: 0.4, bevel: 0.012, smooth: 0.4 });
    });
    shape('portal', function () {
      return S.extrude([[-h, 0], [h, 0]].concat(steps(14, function (t) { return [cos(t * PI) * h, 0.6 + sin(t * PI) * 0.4]; })),
          { depth: 0.2, bevel: 0.02, smooth: 0.4 });
    });
    // half a drum on its flat side: lids, hangars, loaves
    shape('half', function () {
      return S.extrude([[h, 0]].concat(steps(14, function (t) { return [cos(t * PI) * h, sin(t * PI) * h]; }).slice(1, -1), [[-h, 0]]),
          { depth: 1, bevel: 0.015, smooth: 0.4 });
    });

    // a rock: a lumpy ball cut into facets, sat on its flat side -- and one
    // that is lumpy all the way round, for the sky
    function stone(low, rings) {
      var segs = 7, at = [], faces = [], round = low === -1, i, k;
      function pt(a, c) { return at[a][((c % segs) + segs) % segs]; }
      for (i = 0; i <= rings; i++) {
        at.push([]);
        for (k = 0; k < segs; k++) {
          var up = low + i / rings * (1 - low), end = i === rings || (round && i === 0);
          var rad = end ? 0 : (up < 0 && !round ? 1 : Math.sqrt(max(0, 1 - up * up * 0.96)));
          var j = 0.84 + PK.hash1(i * 13.7 + k * 5.1) * 0.3, t = (k + (i % 2) * 0.5) / segs * TAU;
          if (i === 0 && !round) up = -0.55;
          at[i].push([cos(t) * rad * j, up + (i > 0 && i < rings ? (PK.hash1(i * 3.3 + k * 9.7) - 0.5) * 0.2 : 0), sin(t) * rad * j]);
        }
      }
      for (i = 0; i < rings; i++) for (k = 0; k < segs; k++) {
        var o = i % 2;
        if (i > 0 || !round) faces.push([[pt(i, k), pt(i, k + 1), pt(i + 1, k + o)]]);
        if (i < rings - 1) faces.push([[pt(i + 1, k + o), pt(i + 1, k + o - 1), pt(i, k)]]);
      }
      if (!round) faces.push([at[0].slice(), [0, -1, 0]]);
      return solid(faces);
    }
    shape('rock', function () { return stone(-0.62, 5); });
    shape('lump', function () { return stone(-1, 6); });

    /* A mountain: ridges running straight from the peak to a ragged foot, so
       that a smaller one shares its slopes exactly -- which is what the snow
       on top is ('pk_snowcap': the same ridges, cut off in a zigzag). */
    function ridges(snow) {
      var foot = [], n = 11, faces = [], apex = [0, 1, 0], k;
      for (k = 0; k < n; k++) {
        var t = (k + PK.hash1(k * 7.7) * 0.5) / n * TAU, d = k % 2 ? 0.62 + PK.hash1(k * 3.1) * 0.14 : 0.86 + PK.hash1(k * 5.9) * 0.16;
        foot.push([cos(t) * d, 0, sin(t) * d]);
      }
      function edge(i) {
        var p = foot[i % n], u = i % n % 2 ? 0.92 : 0.6;
        return snow ? [p[0] * u, 1 - u, p[2] * u] : p;
      }
      for (k = 0; k < n; k++) faces.push([[edge(k), edge(k + 1), apex]]);
      if (!snow) faces.push([foot.slice(), [0, -1, 0]]);
      return solid(faces);
    }
    shape('peak', function () { return ridges(false); });
    shape('snowcap', function () { return ridges(true); });

    // half an open book: the pages swell up from the spine and fall away
    shape('page', function () {
      return S.sheet(function (u, v) { return [u, 0.2 * sin(min(1, u * 2.6) * HALF) - 0.16 * u * u, h - v]; }, 14, 1, 0.12, false);
    });
    // a curtain hanging in folds; one tied back to the left; a swag of it
    shape('drape', function () { return S.sheet(function (u, v) { return [u - h, v, 0.05 * sin(u * TAU * 5)]; }, 40, 1, 0.012, false); });
    shape('tieback', function () {
      return S.sheet(function (u, v) {
        var wide = v > 0.3 ? 0.24 + 0.76 * Math.pow((v - 0.3) / 0.7, 1.5) : 0.24 + 0.2 * Math.pow((0.3 - v) / 0.3, 0.8);
        return [u * wide, v, 0.045 * sin(u * TAU * 4.5) * (0.55 + 0.45 * wide)];
      }, 28, 9, 0.012, false);
    });
    shape('swag', function () {
      return S.sheet(function (u, v) {
        var x = u - h, drop = 0.22 + 0.78 * cos(x * PI);
        return [x, -v * drop, 0.07 * abs(sin(v * PI * 2.5)) * cos(x * PI) + 0.02];
      }, 12, 10, 0.012, true);
    });
    // a sail full of wind
    shape('sail', function () {
      return S.sheet(function (u, v) {
        return [u - h, v - h, 0.26 * cos((u - h) * PI * 0.92) * (0.35 + 0.65 * cos((v - 0.42) * PI * 0.8))];
      }, 12, 10, 0.012, false);
    });

    /* A boat's hull, bow to +z: an open shell with real sides, and the deck
       that fits inside it.  z runs from the stern (-.5) to the bow. */
    function beam(z) { return z < 0 ? 0.40 + 0.10 * cos(z * PI) : h * Math.pow(max(0, 1 - Math.pow(z / h, 2.1)), 0.62); }
    function sheer(z) { return 0.36 + 0.16 * Math.pow(max(0, z + 0.05) / 0.55, 2) + 0.05 * Math.pow(max(0, -z) / h, 2); }
    function skin(u, v) {
      // u runs stern corner, bow, stern corner; v from the keel up
      var side = u < h ? -1 : 1, z = h - abs(u - h) * 2, w = beam(z), top = sheer(z), a = v * HALF;
      var full = Math.pow(sin(a), 0.72), low = (1 - Math.pow(cos(a), 0.9));
      return [side * w * full * (0.8 + 0.2 * v), top * low, z - (1 - v) * 0.1 * max(0, z)];
    }
    shape('hull', function () {
      return joined([S.sheet(skin, 36, 7, 0.035, false), S.sheet(function (u, v) {
        var a = skin(0, v), c = skin(1, v);
        return [a[0] + (c[0] - a[0]) * u, a[1], a[2] + 0.035];
      }, 1, 7, 0.035, true)]);
    });
    shape('deck', function () {
      function side(s) { return steps(12, function (t) { return [s * beam(-h + t), -h + t]; }); }
      return mapped(S.extrude(side(1).concat(side(-1).reverse().slice(1)), { depth: 0.1, bevel: 0.01, smooth: 0.5 }),
          function (x, y, d) { return [x, d, y]; });
    });

    // a wave with a curl, cut out of card
    shape('wave', function () {
      return S.extrude([[-h, 0], [h, 0]].concat(curve([[h, 0.40], [0.38, 0.35], [0.28, 0.42], [0.24, 0.56], [0.29, 0.69], [0.38, 0.70], [0.42, 0.63],
          [0.38, 0.565], [0.44, 0.54], [0.53, 0.62], [0.52, 0.77], [0.40, 0.89], [0.22, 0.92], [0.04, 0.85], [-0.12, 0.72], [-0.28, 0.54],
          [-h, 0.40]], 4)), { depth: 0.08, bevel: 0.012, smooth: 0.9 });
    });
    // a jigsaw piece: two tabs out, two in
    shape('puzzle', function () {
      var q = [];
      function side(tab) {
        return [[-h, 0], [-0.13, 0]].concat(steps(9, function (t) {
          var a = PI + 0.62 - (PI + 1.24) * t;
          return [cos(a) * 0.135, tab * (0.135 + sin(a) * 0.135 + 0.03)];
        }), [[0.13, 0]]);
      }
      [1, -1, 1, -1].forEach(function (tab, n) {
        var a = -n * HALF;
        side(tab).forEach(function (v) { var x = v[0], y = h + v[1]; q.push([x * cos(a) - y * sin(a), x * sin(a) + y * cos(a)]); });
      });
      return S.extrude(q, { depth: 0.16, bevel: 0.03, smooth: 0.9 });
    });
    /* Folded from one sheet: a boat, bow to +x; a dart, nose to +z; a crane,
       looking along +z with its wings up.  Each fold is three or four corners
       and whether the paper's thickness is on its other side. */
    function fold(list) {
      return joined(list.map(function (f) {
        var a = f[0], c = f[1], d = f[2], e = f[3] || f[2];
        return S.sheet(function (u, v) {
          return [0, 1, 2].map(function (j) { var lo = a[j] + (c[j] - a[j]) * u, hi = e[j] + (d[j] - e[j]) * u; return lo + (hi - lo) * v; });
        }, 1, 1, 0.012, !!f[4]);
      }));
    }
    shape('paperboat', function () {
      var L = [-0.5, 0.5, 0], R = [0.5, 0.5, 0], kl = [-0.27, 0, 0], kr = [0.27, 0, 0], f = [0, 0.36, 0.21], k = [0, 0.36, -0.21], top = [0, 0.8, 0];
      return fold([[kl, kr, R, f], [kl, f, L], [kr, kl, L, k], [kr, k, R], [[-0.2, 0.3, 0.02], [0.2, 0.3, 0.02], top],
          [[0.2, 0.3, -0.02], [-0.2, 0.3, -0.02], top], [kl, [0.2, 0.3, 0.02], [-0.2, 0.3, 0.02]]]);
    });
    shape('dart', function () {
      var nose = [0, 0.2, 0.5], tail = [0, 0.2, -0.5], keel = [0, 0, -0.5];
      return fold([[tail, [0.3, 0.27, -0.5], nose, nose, 1], [[-0.3, 0.27, -0.5], tail, nose, nose, 1], [keel, [0.03, 0.2, -0.5], nose, nose],
          [[-0.03, 0.2, -0.5], keel, nose, nose]]);
    });
    shape('crane', function () {
      var crane = [];
      [1, -1].forEach(function (m) {
        function q(x, y, z) { return [x * m, y, z]; }
        crane.push([q(0, 0.05, 0), q(0, 0.34, 0.22), q(0.1, 0.38, 0), q(0, 0.34, -0.22), m > 0],                            // the body
            [q(0.05, 0.35, 0.24), q(0.05, 0.35, -0.24), q(0.5, 0.6, -0.16), q(0.44, 0.58, 0.06), m > 0],                    // a wing
            [q(0, 0.24, 0.24), q(0.09, 0.36, 0.06), q(0, 0.82, 0.4), null, m < 0],                                          // the neck
            [q(0, 0.82, 0.4), q(0.05, 0.7, 0.35), q(0, 0.62, 0.58), null, m < 0],                                           // the beak
            [q(0, 0.24, -0.24), q(0.09, 0.36, -0.06), q(0, 0.8, -0.5), null, m > 0]);                                       // the tail
      });
      return fold(crane);
    });
    // a guitar's body; a banana; a fish; a snail's shell (and an ammonite)
    shape('fiddle', function () {
      return S.extrude(S.spline([[0, 0.5], [0.24, 0.44], [0.30, 0.24], [0.21, 0.07], [0.36, -0.12], [0.36, -0.36], [0.18, -0.5], [0, -0.48],
          [-0.18, -0.5], [-0.36, -0.36], [-0.36, -0.12], [-0.21, 0.07], [-0.30, 0.24], [-0.24, 0.44]], 4), { depth: 0.16, bevel: 0.025, smooth: 1 });
    });
    shape('banana', function () {
      return S.tube(function (t) { var a = (t - 0.5) * 2.1; return [sin(a) * h, 0.5 - cos(a) * h, 0]; },
          function (t) { return 0.105 * Math.pow(max(0.02, sin(PI * (0.06 + t * 0.9))), 0.55); }, 16, 8);
    });
    shape('fish', function () {
      return S.extrude(S.spline([[0.5, 0.02], [0.34, 0.17], [0.06, 0.23], [-0.18, 0.12], [-0.28, 0.05], [-0.5, 0.24], [-0.43, 0.0], [-0.5, -0.22],
          [-0.28, -0.05], [-0.16, -0.13], [0.08, -0.2], [0.34, -0.14]], 4), { depth: 0.15, bevel: 0.05, smooth: 1 });
    });
    shape('ammonite', function () {
      return S.tube(function (t) { var a = t * TAU * 2.6, d = 0.04 + 0.42 * Math.pow(t, 1.35); return [cos(a) * d, sin(a) * d, 0]; },
          function (t) { return (0.036 + 0.108 * Math.pow(t, 1.1)) * (0.93 + 0.07 * cos(t * TAU * 40)); }, 150, 8);
    });
  }
  if (S && G) shapes();

  // ================================================================== the paint
  /* Paint only where it beats parts: the atlas has 256 cells for everything
     on screen.  Printed over the part's own colour, unless it says so. */
  function painter(name, fn) { if (global.Textures && Textures.registerPainter) Textures.registerPainter('pk_' + name, fn); }
  /* draw at x and again a whole cell either side, so it wraps without a seam */
  function wrapped(c, x, y, fn) { for (var k = -1; k < 2; k++) { c.save(); c.translate(x + k * 128, y); fn(c); c.restore(); } }

  // a page of print: a title, a picture, and lines that are nearly words
  painter('text', function (c) {
    var r = PK.rng(5), y, x, w;
    c.fillStyle = 'rgba(40,36,48,0.75)'; c.fillRect(30, 12, 68, 7);
    c.fillStyle = 'rgba(210,90,70,0.75)'; c.fillRect(16, 28, 42, 34);
    c.fillStyle = 'rgba(250,214,110,0.9)'; c.beginPath(); c.arc(44, 40, 7, 0, TAU); c.fill();
    c.fillStyle = 'rgba(70,120,90,0.85)'; c.beginPath(); c.moveTo(16, 62); c.lineTo(30, 44); c.lineTo(42, 56); c.lineTo(48, 50); c.lineTo(58, 62);
    c.fill();
    c.fillStyle = 'rgba(52,48,62,0.5)';
    for (y = 29; y < 118; y += 7.4) for (x = y < 64 ? 65 : 16; x < 106;) { w = min(112 - x, r.range(5, 17)); c.fillRect(x, y, w, 2.8); x += w + 3; }
  });
  // the whole of a tune
  painter('tune', function (c) {
    var r = PK.rng(8), s, i, x, y;
    for (s = 0; s < 4; s++) {
      c.fillStyle = 'rgba(40,36,48,0.55)';
      for (i = 0; i < 5; i++) c.fillRect(10, 14 + s * 29 + i * 4, 108, 1.2);
      for (x = 26; x < 112; x += 13) {
        y = 14 + s * 29 + r.int(0, 8) * 2;
        c.fillStyle = 'rgba(28,24,36,0.9)';
        c.beginPath(); c.ellipse(x, y, 3.6, 2.7, -0.4, 0, TAU); c.fill();
        c.fillRect(x + 2.4, y - 13, 1.6, 13);
        if (r.chance(0.5)) c.fillRect(x + 2.4, y - 13, 12, 2.6);
      }
    }
  });
  // a ruler's edge: inches of it
  painter('ruler', function (c) {
    c.fillStyle = '#23262e'; c.font = 'bold 21px Verdana, sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle';
    for (var i = 0; i < 32; i++) c.fillRect(i * 4, 128 - (i % 8 === 0 ? 58 : (i % 4 === 0 ? 42 : 26)), i % 8 === 0 ? 1.8 : 1.1, 60);
    for (i = 0; i < 4; i++) c.fillText(String(i + 1), i * 32 + 16, 34);
  });
  // seas and lands, seen from very far away
  painter('lands', function (c) {
    var r = PK.rng(21), i;
    function land(x, y, s, col) {
      wrapped(c, x, y, function (g) {
        g.fillStyle = col; g.beginPath();
        for (var k = 0; k <= 22; k++) {
          var a = k / 22 * TAU, d = s * (0.72 + 0.3 * PK.noise(k % 22 * 0.7, x + y)); g[k ? 'lineTo' : 'moveTo'](cos(a) * d * 0.72, sin(a) * d);
        }
        g.fill();
      });
    }
    for (i = 0; i < 12; i++) {
      var x = i * 11 + r() * 8, y = i % 3 * 28 + r.range(22, 42), s = r.range(12, 24); land(x, y, s + 3, 'rgba(255,240,180,0.55)');
      land(x, y, s, '#58b04c'); land(x + 3, y - 2, s * 0.5, '#8fca5a');
    }
    c.fillStyle = 'rgba(255,255,255,0.95)'; c.fillRect(0, 0, 128, 11); c.fillRect(0, 119, 128, 9);
    for (i = 0; i < 9; i++) wrapped(c, i * 14 + 6, i % 2 ? 12 : 118, function (g) { g.beginPath(); g.arc(0, 0, r.range(5, 9), 0, TAU); g.fill(); });
  });
  // a gas giant's bands and its one great storm
  painter('bands', function (c) {
    var rows = [[0, 14, 0.2], [20, 9, -0.16], [36, 15, 0.26], [58, 7, -0.2], [70, 18, 0.16], [94, 9, -0.22], [108, 14, 0.2]];
    rows.forEach(function (b, n) {
      c.fillStyle = b[2] > 0 ? 'rgba(255,255,255,' + b[2] + ')' : 'rgba(60,10,30,' + -b[2] + ')';
      c.beginPath(); c.moveTo(0, b[0]);
      for (var x = 0; x <= 128; x += 4) c.lineTo(x, b[0] + sin(x / 128 * TAU * 2 + n) * 2);
      for (x = 128; x >= 0; x -= 4) c.lineTo(x, b[0] + b[1] + sin(x / 128 * TAU * 3 + n * 2) * 2);
      c.fill();
    });
    c.fillStyle = 'rgba(255,255,255,0.5)'; c.beginPath(); c.ellipse(82, 79, 17, 9, 0, 0, TAU); c.fill();
    c.fillStyle = 'rgba(170,40,40,0.55)'; c.beginPath(); c.ellipse(82, 79, 12, 6, 0, 0, TAU); c.fill();
  });
  // craters, for anything that has been out in the rain of stones
  painter('craters', function (c) {
    var r = PK.rng(33);
    for (var i = 0; i < 30; i++) {
      var s = i < 8 ? r.range(9, 15) : r.range(3, 7);
      wrapped(c, r() * 128, r.range(16, 112), function (g) {
        g.scale(0.55, 1);
        g.fillStyle = 'rgba(255,255,255,0.28)'; g.beginPath(); g.arc(s * 0.12, s * 0.14, s, 0, TAU); g.fill();
        g.fillStyle = 'rgba(20,20,45,0.26)'; g.beginPath(); g.arc(0, 0, s * 0.86, 0, TAU); g.fill();
        g.fillStyle = 'rgba(20,20,45,0.16)'; g.beginPath(); g.arc(-s * 0.16, -s * 0.18, s * 0.55, 0, TAU); g.fill();
      });
    }
  });
  // spots, all the same size, all the way round
  painter('dots', function (c) {
    c.fillStyle = 'rgba(255,255,255,0.94)';
    for (var y = 0; y < 5; y++) for (var x = 0; x < 4; x++) wrapped(c, x * 32 + (y % 2) * 16 + 8, y * 27 + 10, function (g) {
      g.beginPath(); g.arc(0, 0, 7.5, 0, TAU); g.fill();
    });
  });
  // the key pattern round a very old pot, with a row of runners under it
  painter('greek', function (c) {
    var i;
    c.fillStyle = 'rgba(30,22,26,0.92)'; c.fillRect(0, 6, 128, 4); c.fillRect(0, 36, 128, 4); c.fillRect(0, 100, 128, 5); c.fillRect(0, 112, 128, 16);
    for (i = 0; i < 4; i++) {
      var x = i * 32;
      [[2, 14, 24, 4], [2, 14, 4, 18], [22, 14, 4, 14], [10, 24, 16, 4], [10, 20, 4, 8], [2, 30, 32, 3]].forEach(function (q) {
        c.fillRect(x + q[0], q[1], q[2], q[3]);
      });
    }
    c.lineCap = 'round'; c.strokeStyle = 'rgba(30,22,26,0.92)';
    for (i = 0; i < 3; i++) {
      c.save(); c.translate(i * 42.7 + 22, 66); c.lineWidth = 6;
      c.beginPath(); c.arc(2, -13, 5.5, 0, TAU); c.fill();
      c.beginPath(); c.moveTo(1, -7); c.lineTo(-2, 10); c.lineTo(8, 17); c.lineTo(5, 29); c.moveTo(-2, 10); c.lineTo(-10, 19); c.lineTo(-19, 17);
      c.stroke();
      c.lineWidth = 4.4; c.beginPath(); c.moveTo(0, -4); c.lineTo(11, 2); c.lineTo(16, -5); c.moveTo(0, -4); c.lineTo(-10, 4); c.lineTo(-15, -3);
      c.stroke();
      c.restore();
    }
  });
  // a floor of little stones: a fish among waves
  painter('mosaic', function (c) {
    var r = PK.rng(12), n = 21, s = 128 / n;
    for (var y = 0; y < n; y++) for (var x = 0; x < n; x++) {
      var u = (x - 9) / 6.4, v = (y - 10) / 3.6, d = u * u + v * v, tail = x > 13 && x < 19 && abs(y - 10) < (x - 13) * 0.95 + 0.6, edge = x < 2
          || y < 2 || x > n - 3 || y > n - 3;
      var col = edge ? ((x + y) % 2 ? '#b5493a' : '#f1dfb6') : (d < 1 ? (d < 0.16 || (x + y) % 3 ? '#f0a03a' : '#e2702e')
          : (tail ? '#e2702e' : ((y + Math.round(sin(x * 0.8) * 1.4)) % 5 === 0 ? '#e9f2ee' : '#4f9fb2')));
      if (x === 5 && y === 9) col = '#23262e';
      c.fillStyle = mix(col, r() < 0.5 ? '#ffffff' : '#403020', r() * 0.16);
      c.fillRect(x * s + 0.6, y * s + 0.6, s - 1.2, s - 1.2);
    }
  });
  // faces for a sun that is pleased to see you and a moon that is asleep
  function visage(c, shut) {
    var ink = '#4a2a20';
    c.lineCap = 'round'; c.strokeStyle = ink; c.fillStyle = ink; c.lineWidth = 5;
    [43, 85].forEach(function (x) {
      if (shut) {
        c.beginPath(); c.arc(x, 52, 9, 0.15 * PI, 0.85 * PI); c.stroke();
        for (var i = -1; i < 2; i++) {
          c.lineWidth = 3; c.beginPath(); c.moveTo(x + i * 6, 61); c.lineTo(x + i * 9, 67); c.stroke(); c.lineWidth = 5;
        }
      }
      else {
        c.beginPath(); c.ellipse(x, 53, 7, 10, 0, 0, TAU); c.fill(); c.fillStyle = '#ffffff'; c.beginPath(); c.arc(x + 2.6, 48.5, 2.8, 0, TAU);
        c.fill(); c.fillStyle = ink;
      }
    });
    c.fillStyle = 'rgba(240,100,80,0.45)';
    [29, 99].forEach(function (x) { c.beginPath(); c.ellipse(x, 74, 11, 7.5, 0, 0, TAU); c.fill(); });
    if (shut) { c.beginPath(); c.arc(64, 74, 9, 0.15 * PI, 0.85 * PI); c.stroke(); }
    else { c.fillStyle = '#a8322c'; c.beginPath(); c.arc(64, 71, 19, 0.06 * PI, 0.94 * PI); c.closePath(); c.fill(); c.stroke(); }
  }
  painter('happy', function (c) { visage(c, false); });
  painter('sleepy', function (c) { visage(c, true); });
  // what the television shows when there is nothing on
  painter('testcard', function (c) {
    ['#f4f4f0', '#f2d23a', '#3ac6d0', '#4ab84e', '#c84ab4', '#d8392f', '#2f56c8'].forEach(function (q, i) {
      c.fillStyle = q; c.fillRect(i * 18.3, 0, 19, 92);
    });
    ['#2f56c8', '#23262e', '#c84ab4', '#23262e', '#3ac6d0', '#23262e', '#f4f4f0'].forEach(function (q, i) {
      c.fillStyle = q; c.fillRect(i * 18.3, 88, 19, 14);
    });
    for (var i = 0; i < 8; i++) { c.fillStyle = PK.color.mix('#101218', '#f4f4f0', i / 7); c.fillRect(i * 16, 102, 17, 26); }
    c.fillStyle = '#f7f7f3'; c.beginPath(); c.arc(64, 54, 25, 0, TAU); c.fill();
    c.fillStyle = '#23262e'; c.beginPath(); c.arc(55, 49, 3.4, 0, TAU); c.arc(73, 49, 3.4, 0, TAU); c.fill();
    c.strokeStyle = '#23262e'; c.lineWidth = 3.4; c.beginPath(); c.arc(64, 54, 12, 0.12 * PI, 0.88 * PI); c.stroke();
  });
  // solar cells
  painter('solar', function (c) {
    var g = c.createLinearGradient(0, 0, 128, 128);
    g.addColorStop(0, '#2c56a8'); g.addColorStop(0.5, '#1d3878'); g.addColorStop(1, '#3a6cc4');
    c.fillStyle = g; c.fillRect(0, 0, 128, 128);
    c.fillStyle = 'rgba(214,230,255,0.75)';
    for (var i = 0; i <= 4; i++) { c.fillRect(i * 32 - 1.5, 0, 3, 128); c.fillRect(0, i * 32 - 1.5, 128, 3); }
    c.fillStyle = 'rgba(214,230,255,0.22)';
    for (i = 0; i < 16; i++) c.fillRect(0, i * 8 + 3.6, 128, 0.9);
  });
  /* A tower block's windows, a hundred for the price of one part: by day all
     sky, by night some of them home. */
  function facade(night) {
    return function (c) {
      var r = PK.rng(77), cols = 5, rows = 9, w = 128 / cols, h = 128 / rows;
      for (var y = 0; y < rows; y++) for (var x = 0; x < cols; x++) {
        var on = r.chance(night ? 0.55 : 0);
        c.fillStyle = on ? r.pick(['#ffe08a', '#ffd06a', '#fff0b8', '#ffc85a'])
            : (night ? 'rgba(26,36,62,0.85)' : r.pick(['#8fc4ea', '#7ab4e0', '#a8d4f2', '#6aa6d6']));
        c.fillRect(x * w + w * 0.2, y * h + h * 0.22, w * 0.6, h * 0.56);
        c.fillStyle = 'rgba(255,255,255,0.35)';
        if (!on && !night) c.fillRect(x * w + w * 0.2, y * h + h * 0.22, w * 0.6, h * 0.12);
      }
    };
  }
  painter('windows', facade(false));
  painter('windows_lit', facade(true));
  function dab(c, col, x, y, w, h) { c.fillStyle = col; c.fillRect(x, y, w, h); }
  function dot(c, col, x, y, rx, ry) { c.fillStyle = col; c.beginPath(); c.ellipse(x, y, rx, ry, 0, 0, TAU); c.fill(); }
  /* Three sash windows in a row, 9 studs by 3.2, as a sticker for walls that
     are seldom looked at: a blind half down, a plant, and somebody's cat. */
  function sashes(night) {
    return function (c) {
      var frame = night ? '#8b8496' : '#f4f1e8', cat = night ? '#4a3038' : '#e8924a', i;
      c.scale(128 / 9, 128 / 3.2);
      for (i = 0; i < 3; i++) {
        c.save(); c.translate(i * 3 + 0.4, 0.06);
        dab(c, 'rgba(30,26,44,0.3)', -0.1, 2.88, 2.4, 0.2); dab(c, frame, 0, 0, 2.2, 2.7);
        dab(c, night ? ['#ffd27a', '#2c3654', '#ffe0a0'][i] : ['#7db4e0', '#6fa8d8', '#85bbe4'][i], 0.22, 0.2, 1.76, 2.3);
        if (!night) {
          c.fillStyle = 'rgba(255,255,255,0.3)'; c.beginPath(); c.moveTo(0.22, 1.5); c.lineTo(1.3, 0.2); c.lineTo(1.8, 0.2); c.lineTo(0.22, 2.1);
          c.fill();
        }
        if (i === 0) { dab(c, night ? '#e8b86a' : '#f3dfae', 0.22, 0.2, 1.76, 1.75); dab(c, night ? '#b98a4a' : '#d2b57c', 0.22, 1.87, 1.76, 0.1); }
        if (i === 1) {
          dot(c, '#3f9a52', 0.85, 1.92, 0.4, 0.24); dot(c, '#57b562', 1.3, 1.82, 0.42, 0.28); dot(c, '#ff7fae', 1.08, 1.68, 0.16, 0.09);
          dab(c, '#c9703f', 0.76, 2.06, 0.66, 0.44);
        }
        if (i === 2) {
          dot(c, cat, 1.2, 2.34, 0.42, 0.3); dot(c, cat, 1.02, 1.9, 0.31, 0.2); dot(c, cat, 1.66, 2.42, 0.26, 0.07);
          c.beginPath(); c.moveTo(0.72, 1.86); c.lineTo(0.76, 1.56); c.lineTo(1.02, 1.74); c.lineTo(1.28, 1.56); c.lineTo(1.32, 1.86); c.fill();
          dab(c, '#2a2230', 0.86, 1.86, 0.08, 0.07); dab(c, '#2a2230', 1.1, 1.86, 0.08, 0.07);
        }
        dab(c, frame, 0.22, 1.26, 1.76, 0.14); dab(c, frame, -0.15, 2.64, 2.5, 0.25);
        c.restore();
      }
    };
  }
  painter('sashes', sashes(false));
  painter('sashes_lit', sashes(true));
  // and the way the bins go out, 7.5 by 5.2: a door and its lamp, a frosted
  // window, a vent
  painter('backdoor', function (c) {
    var frame = '#e2dccf', i;
    c.scale(128 / 7.5, 128 / 5.2);
    dab(c, 'rgba(30,26,44,0.28)', 0.36, 0.5, 3.1, 4.7); dab(c, frame, 0.5, 0.42, 2.8, 4.78); dab(c, '#567a84', 0.76, 0.64, 2.28, 4.56);
    dab(c, '#456670', 1.02, 2.98, 1.76, 1.8); dab(c, '#5f8892', 1.1, 3.06, 1.6, 1.64); dab(c, '#b7d9e8', 1.02, 0.94, 1.76, 1.5);
    dab(c, '#567a84', 1.84, 0.94, 0.13, 1.5); dab(c, '#567a84', 1.02, 1.62, 1.76, 0.1); dot(c, '#f2c64c', 2.74, 2.74, 0.15, 0.1);
    dab(c, '#3a3f4c', 1.5, 0, 0.8, 0.14); dot(c, '#ffe9a6', 1.9, 0.22, 0.32, 0.13);
    dab(c, 'rgba(30,26,44,0.28)', 4.3, 2.7, 2.4, 0.2); dab(c, frame, 4.3, 0.8, 2.3, 1.76); dab(c, '#cfe4ec', 4.52, 0.98, 1.86, 1.4);
    dab(c, '#e8f4f8', 4.52, 0.98, 1.86, 0.36); dab(c, frame, 5.38, 0.98, 0.14, 1.4); dab(c, frame, 4.18, 2.5, 2.54, 0.2);
    dab(c, '#8b929e', 4.7, 3.5, 1.5, 1);
    for (i = 0; i < 4; i++) dab(c, '#5c636f', 4.84, 3.62 + i * 0.22, 1.22, 0.1);
  });

  // ==================================================================== nature
  /* the classic: a stack of green squares on a post, each turned a little */
  prop('pine', [6.4, 9.5, 6.4], 'nature tree outdoor', { cols: ['#2f8a48', '#37984f', '#297c41'], snow: 0 }, function (b, o) {
    b.up('cyl', 0, 0, 0, 1.2, 2.8, 1.2, C.TRUNK);
    [[6.4, 2.1, 2.1], [5.0, 2.0, 4.1], [3.6, 1.9, 6.0], [2.2, 1.7, 7.8]].forEach(function (t, i) {
      b.up('rbox', 0, t[2], 0, t[0], t[1], t[0], o.cols[i % o.cols.length], { r: [0, i * 0.35, 0], st: 1 });
      if (o.snow) b.up('rbox', 0, t[2] + t[1] - 0.25, 0, t[0] * 0.92, 0.42, t[0] * 0.92, C.SNOW, { r: [0, i * 0.35, 0] });
    });
  });
  prop('conifer', [6.4, 10.6, 6.4], 'nature tree outdoor', { col: any('#2f8a48', '#38975a', '#297a4a'), snow: 0 }, function (b, o) {
    b.up('cyl', 0, 0, 0, 1, 2.4, 1, C.TRUNK);
    for (var i = 0; i < 3; i++) {
      var w = 6.4 - i * 1.5;
      b.up('cone', 0, 1.7 + i * 2.5, 0, w, 3.9, w, i % 2 ? shade(o.col, 0.1) : o.col, { r: [0, i * 0.5, 0] });
      if (o.snow) b.up('cone', 0, 3.72 + i * 2.5, 0, w * 0.53, 1.99, w * 0.53, C.SNOW, { r: [0, i * 0.5, 0] });
    }
  });
  /* a round leafy head, lumpy like a cloud */
  function crown(b, y, w, h, col) {
    b.add('sph', 0, y, 0, w * 0.8, h * 0.86, w * 0.8, col);
    b.add('sph', w * 0.29, y - h * 0.14, w * 0.12, w * 0.5, h * 0.5, w * 0.5, shade(col, 0.07));
    b.add('sph', -w * 0.28, y - h * 0.1, w * 0.1, w * 0.52, h * 0.52, w * 0.52, shade(col, -0.05));
    b.add('sph', w * 0.02, y - h * 0.17, -w * 0.26, w * 0.54, h * 0.52, w * 0.52, shade(col, -0.08));
    b.add('sph', w * 0.06, y + h * 0.26, w * 0.07, w * 0.56, h * 0.5, w * 0.56, shade(col, 0.1));
  }
  prop('oak', [8.4, 10.9, 7], 'nature tree outdoor', { col: any('#44a34e', '#52b053', '#3a9546', '#63b85a') }, function (b, o) {
    b.up('pk_taper', 0, 0, 0, 1.8, 4.8, 1.8, C.TRUNK);
    crown(b, 7.2, 7.8, 7.2, o.col);
  });
  prop('autumnTree', [8.4, 10.9, 7.7], 'nature tree outdoor autumn', { col: any('#dd7327', '#e59a30', '#c24a28', '#e8b83e') }, function (b, o, r) {
    K.props.oak.fn(b, o, r);
    for (var i = 0; i < 7; i++) {
      var a = i * 0.9 + r() * 0.5, d = r.range(1.6, 3.4);
      b.add('leaf', sin(a) * d, 0.05 + i * 0.004, cos(a) * d, 0.62, 1.1, 0.08, shade(o.col, r.range(-0.15, 0.2)), { r: [-HALF, r() * 6, 0] });
    }
  });
  /* blossom, and what it has dropped */
  prop('cherryTree', [9.5, 9.1, 8.6], 'nature tree outdoor spring', { col: '#ffb3cf' }, function (b, o, r) {
    var i, a, d;
    b.up('pk_taper', 0, 0, 0, 1.6, 3, 1.6, '#6b4338');
    b.rod([0, 2.4, 0], [2.6, 5.4, 0.4], 0.62, '#6b4338'); b.rod([0, 2.4, 0], [-2.4, 5.2, -0.5], 0.62, '#6b4338');
    b.rod([0, 2.6, 0], [0.3, 6, 1.4], 0.5, '#6b4338');
    [[2.7, 6, 0.4, 4.2], [-2.6, 5.9, -0.5, 4.4], [0.2, 7.4, 1, 4.6], [0.4, 6.4, -1.8, 4], [-0.6, 5.5, 2.2, 3]].forEach(function (q, n) {
      b.add('sph', q[0], q[1], q[2], q[3], q[3] * 0.72, q[3], n % 2 ? shade(o.col, 0.28) : (n === 2 ? shade(o.col, 0.14) : o.col));
    });
    for (i = 0; i < 8; i++) {
      a = r() * TAU; d = r.range(1.2, 4.2); b.up('sph', sin(a) * d, 0, cos(a) * d, 0.42, 0.1, 0.42, shade(o.col, r.range(0, 0.3)));
    }
  });
  prop('birch', [4.7, 11.6, 4.5], 'nature tree outdoor', { col: any('#8cc152', '#a4cf5a', '#7ab648') }, function (b, o, r) {
    b.up('cyl', 0, 0, 0, 0.8, 7, 0.8, '#f2efe6');
    for (var i = 0; i < 5; i++) b.add('cyl', 0, 0.9 + i * 1.15, 0, 0.9, 0.16 + (i % 2) * 0.12, 0.9, '#3a3636');
    b.add('sph', 0, 8.4, 0, 4.6, 6.4, 4.6, o.col);
    b.add('sph', 0.9, 6.6, 0.6, 3, 3, 3, shade(o.col, 0.14)); b.add('sph', -0.8, 9.6, 0.4, 2.8, 3.4, 2.8, shade(o.col, 0.22));
    void r;
  });
  prop('willow', [9.3, 9.5, 9], 'nature tree outdoor water', { col: '#86bf4c' }, function (b, o, r) {
    b.up('pk_taper', 0, 0, 0, 2.1, 5.4, 2.1, '#775639');
    b.add('sph', 0, 7, 0, 7.8, 4.8, 7.8, o.col);
    b.add('sph', 0.5, 7.9, 0.4, 5, 3.2, 5, shade(o.col, 0.12));
    for (var i = 0; i < 20; i++) {
      var a = i / 20 * TAU, h = 4.6 + (i % 3) * 0.7 + r() * 0.4, d = i % 2 ? 4.25 : 3.75;
      b.add('leaf', sin(a) * d, 7.5 - h / 2, cos(a) * d, 1.35, h, 0.3, shade(o.col, (i % 4 - 1.5) * 0.08), { r: [-0.1, a, 0] });
    }
  });
  prop('appleTree', [7.5, 8.7, 6.7], 'nature tree outdoor farm fruit', { col: '#4fae4b', fruit: C.RED }, function (b, o) {
    b.up('pk_taper', 0, 0, 0, 1.6, 3.8, 1.6, C.TRUNK);
    crown(b, 5.7, 6.8, 5.8, o.col);
    [[0.1, 5.3, 2.8], [1.5, 6.5, 2.4], [-1.5, 6.3, 2.4], [2.7, 5.2, 2], [-2.6, 4.9, 2], [0.4, 7.9, 2], [3.4, 5.3, 0.2], [-3.2, 5.6, -0.2],
        [1.2, 4.4, 2.35], [-1.1, 4.3, -2.6], [1.6, 6.4, -2.4], [-1.6, 7.4, -1.4]].forEach(function (q) {
      b.add('sph', q[0], q[1], q[2], 0.86, 0.82, 0.86, o.fruit);
    });
  });
  prop('palm', [10.4, 10.9, 10.6], 'nature tree outdoor beach lopsided', { col: '#46b552', lean: 0.16 }, function (b, o) {
    var i, x = 0, y = 0, t;
    for (i = 0; i < 6; i++) {
      t = o.lean * (i * 0.5);
      b.add('pk_taper', x + sin(t) * 0.85, y + cos(t) * 0.85, 0, 1.26 - i * 0.06, 1.72, 1.26 - i * 0.06, i % 2 ? '#b0845a' : '#966b43',
          { r: [PI, 0, t] });
      x += sin(t) * 1.68; y += cos(t) * 1.68;
    }
    b.push(x, y, 0);
    for (i = 0; i < 7; i++) {
      b.push(0, 0.1 + (i % 2) * 0.12, 0, 0, i / 7 * TAU + 0.2, 0);
      b.add('box', 0, 0.44, 1.5, 1.2, 0.2, 2.9, i % 2 ? shade(o.col, 0.12) : o.col, { r: [-0.16, 0, 0] });
      b.add('leaf', 0, -0.3, 4, 1.9, 3.6, 0.2, i % 2 ? o.col : shade(o.col, -0.12), { r: [HALF + 0.66, 0, 0] });
      b.pop();
    }
    b.add('sph', 0, 0.3, 0, 1.3, 1, 1.3, '#7a5a34');
    [[0.5, 0.5], [-0.6, 0.2]].forEach(function (q) { b.add('sph', q[0], -0.35, q[1], 0.9, 0.9, 0.9, '#7a4c2c'); });
    b.pop();
  });
  prop('deadTree', [3.9, 9.3, 5.5], 'nature tree outdoor spooky', { col: '#5b463c' }, function (b, o, r) {
    b.up('pk_taper', 0, 0, 0, 1.5, 5, 1.5, o.col);
    b.rod([0, 4.6, 0], [0.5, 8.9, 0.2], 0.6, o.col);
    [[0, 3.4, 2.9, 6.3], [2.2, 4.4, 2.7, 7.4], [3.6, 4, 2.5, 6.7], [5.1, 5.6, 2, 8.4]].forEach(function (q, i) {
      var a = q[0] + r() * 0.4, ex = sin(a) * q[2], ez = cos(a) * q[2];
      b.rod([0, q[1], 0], [ex, q[3], ez], 0.42, o.col);
      b.rod([ex * 0.62, q[1] + (q[3] - q[1]) * 0.62, ez * 0.62], [ex * 0.8 + 0.5, q[3] + 0.9, ez * 0.6], 0.24, o.col);
      void i;
    });
  });
  prop('bamboo', [6.3, 10.8, 4.7], 'nature outdoor jungle', { col: '#7dbb4a' }, function (b, o, r) {
    for (var i = 0; i < 6; i++) {
      var a = i * 1.05 + 0.3, d = i ? 1.15 : 0, x = sin(a) * d, z = cos(a) * d, h = r.range(7.4, 10.8), lean = r.range(-0.05, 0.05);
      b.rod([x, 0, z], [x + lean * h, h, z + lean * h * 0.5], 0.42, i % 2 ? shade(o.col, -0.1) : o.col);
      for (var j = 1; j < 4; j++) b.add('cyl', x + lean * h * j / 4, h * j / 4, z + lean * h * 0.5 * j / 4, 0.52, 0.16, 0.52, shade(o.col, -0.25));
      for (j = 0; j < 3; j++) b.add('leaf', x + lean * h + sin(a + j * 2.1) * 0.7, h - 0.3 - j * 0.9, z + cos(a + j * 2.1) * 0.7, 0.62, 1.9, 0.1,
          shade(o.col, 0.16 - j * 0.1), { r: [HALF + 0.35, a + j * 2.1, 0] });
    }
  });
  prop('bonsai', [6.3, 5.4, 2.8], 'nature tree indoor garden', { col: '#4a9550', pot: '#3f6d9a' }, function (b, o) {
    var t = '#7b4f33';
    b.up('rbox', 0, 0.22, 0, 4.2, 0.95, 2.8, o.pot); b.box(-1.4, 0, 0, 0.6, 0.3, 2, shade(o.pot, -0.3));
    b.box(1.4, 0, 0, 0.6, 0.3, 2, shade(o.pot, -0.3));
    b.up('rbox', 0, 1.02, 0, 3.8, 0.3, 2.4, '#5b4230');
    b.rod([-0.3, 1.2, 0], [0.5, 2.3, 0.1], 0.62, t); b.rod([0.5, 2.2, 0.1], [-0.5, 3.5, 0], 0.5, t); b.rod([-0.5, 3.4, 0], [0.2, 4.4, 0], 0.38, t);
    b.rod([0.4, 2.3, 0.1], [2, 2.9, 0.2], 0.32, t); b.rod([-0.3, 3.2, 0], [-1.9, 3.5, 0.1], 0.32, t);
    b.add('sph', 0.2, 4.6, 0, 2.7, 1.5, 2.2, o.col); b.add('sph', 2.1, 3.1, 0.2, 2.2, 1.1, 1.8, shade(o.col, 0.12));
    b.add('sph', -2, 3.75, 0.1, 2.3, 1.2, 1.9, shade(o.col, -0.1));
    b.up('sph', 1.1, 1.1, 0.7, 0.8, 0.5, 0.7, '#9aa0a8');
  });
  prop('treeStump', [3.2, 1.9, 3.2], 'nature outdoor small', {}, function (b) {
    b.up('pk_taper', 0, 0, 0, 2.9, 1.7, 2.9, C.TRUNK);
    b.up('cyl', 0, 1.62, 0, 1.94, 0.14, 1.94, '#e2b67c'); b.up('cyl', 0, 1.7, 0, 1.2, 0.1, 1.2, '#c9955a');
    b.up('cyl', 0, 1.74, 0, 0.56, 0.1, 0.56, '#e2b67c');
    for (var i = 0; i < 4; i++) {
      var a = i * 1.6 + 0.4; b.rod([sin(a) * 0.9, 0.62, cos(a) * 0.9], [sin(a) * 1.62, 0.16, cos(a) * 1.62], 0.42, C.TRUNK);
    }
    b.mark('top', 0, 1.84, 0);
  });
  prop('log', [6.8, 2, 2.1], 'nature outdoor', {}, function (b) {
    b.add('cyl', 0, 0.85, 0, 1.7, 6.6, 1.7, C.TRUNK, { r: [0, 0, HALF] });
    [-1, 1].forEach(function (s) {
      b.add('cyl', s * 3.28, 0.85, 0, 1.4, 0.12, 1.4, '#e2b67c', { r: [0, 0, HALF] });
      b.add('cyl', s * 3.33, 0.85, 0, 0.66, 0.12, 0.66, '#c9955a', { r: [0, 0, HALF] });
    });
    b.rod([1.4, 1.3, 0.3], [2, 1.75, 1.1], 0.5, C.TRUNK);
    b.up('hemi', -1.2, 1.6, 0, 1.6, 0.26, 1.2, '#6aa84a');
    b.mark('top', 0, 1.7, 0);
  });
  prop('bush', [4.2, 1.9, 3], 'nature plant outdoor', { col: any('#44a34e', '#52b053', '#3a9546') }, function (b, o) {
    b.up('hemi', -0.1, 0, -0.1, 2.7, 1.9, 2.5, o.col);
    b.up('hemi', 1.15, 0, 0.35, 1.9, 1.3, 1.9, shade(o.col, 0.1));
    b.up('hemi', -1.2, 0, 0.1, 1.8, 1.4, 1.9, shade(o.col, -0.08));
    b.up('hemi', 0.1, 0, 0.85, 1.7, 1.05, 1.5, shade(o.col, 0.16));
  });
  prop('berryBush', [4.2, 2, 3.1], 'nature plant outdoor fruit', { col: '#44a34e', berry: any('#ea3f5e', '#5a6ce0', '#f5912f') }, function (b, o, r) {
    K.props.bush.fn(b, o, r);
    [[0, 1.75, 0.75], [0.7, 1.4, 0.6], [-0.75, 1.4, 0.6], [0.15, 0.85, 1.48], [-0.45, 0.55, 1.5], [0.72, 0.45, 1.4], [1.7, 0.85, 0.95],
        [-1.65, 0.8, 0.85], [1.35, 1.25, 0.5], [-0.3, 1.8, -0.5]].forEach(function (q) {
      b.add('sph', q[0], q[1], q[2], 0.44, 0.44, 0.44, o.berry);
    });
  });
  prop('hedge', [8, 3, 2], 'nature plant outdoor garden wall', { col: '#3f9147', len: 8, h: 3 }, function (b, o) {
    b.up('rbox', 0, 0, 0, o.len, o.h, 1.8, o.col, { st: 1 });
    b.up('rbox', 0, 0.04, 0, o.len - 0.5, o.h * 0.5, 2, shade(o.col, -0.12));
  });
  prop('rock', [3.4, 1.9, 2.6], 'nature stone outdoor', { col: any('#8d929c', '#9a978f', '#7f8692') }, function (b, o, r) {
    b.up('pk_rock', -0.35, 0, 0, 2.6, 1.9 - r() * 0.3, 2.3, o.col, { r: [0, r() * 6.28, 0] });
    b.up('pk_rock', 1.05, 0, 0.5, 1.3, 0.9, 1.2, shade(o.col, -0.12), { r: [0, r() * 6.28, 0] });
  });
  prop('boulders', [7.9, 3.8, 6.3], 'nature stone outdoor', { col: any('#8d929c', '#9a978f', '#7f8692') }, function (b, o, r) {
    [[-0.9, -0.4, 4.6, 3.8], [2.3, 0.3, 3.2, 2.3], [-0.2, 2.1, 2, 1.2], [-3.1, 1.3, 1.6, 1], [1.4, -2.1, 2.2, 1.7]].forEach(function (q, i) {
      b.up('pk_rock', q[0], 0, q[1], q[2], q[3], q[2] * 0.9, shade(o.col, (i % 3 - 1) * 0.09), { r: [0, r() * 6.28, 0] });
    });
  });
  prop('grass', [1.8, 1.6, 1.7], 'nature plant outdoor small', { col: any('#5cb84c', '#6cc455', '#50a946') }, function (b, o, r) {
    for (var i = 0; i < 8; i++) {
      var a = i * 0.785 + r() * 0.5, h = r.range(0.8, 1.5), d = i % 4 ? 0.5 : 0.14;
      b.rod([sin(a) * d * 0.4, 0, cos(a) * d * 0.4], [sin(a) * (d + 0.4), h, cos(a) * (d + 0.4)], 0.26, i % 2 ? shade(o.col, 0.16) : o.col,
          { t: 'cone' });
    }
  });
  prop('flowers', [3.1, 1.6, 2.8], 'nature plant outdoor small', { cols: ['#ff5f8f', '#ffffff', '#b58cff', '#ff9f43', '#ffd53d'] },
      function (b, o, r) {
    for (var i = 0; i < 6; i++) {
      var a = i * 1.047 + r() * 0.5, d = 0.55 + r() * 0.6, h = r.range(0.85, 1.3), x = sin(a) * d, z = cos(a) * d, c = o.cols[i % o.cols.length]
          || '#ffffff';
      b.up('cyl', x, 0, z, 0.12, h, 0.12, '#4f9d44');
      b.push(x, h, z, 0.5, a, 0);
      b.add('flower', 0, 0.06, 0, 0.98, 0.95, 0.14, c, { r: [-HALF, 0, 0] });
      b.add('sph', 0, 0.12, 0, 0.32, 0.22, 0.32, c === '#ffd53d' ? '#d07a2c' : '#ffd53d');
      b.pop();
    }
    b.up('hemi', 0, 0, 0, 2, 0.26, 2, '#58ab4c');
  });
  prop('tulips', [3.4, 1.8, 1.2], 'nature plant outdoor small spring', { cols: ['#e8433a', '#f7c832', '#f47bb0', '#ffffff', '#8b5bd6'] },
      function (b, o, r) {
    for (var i = 0; i < 6; i++) {
      var x = -1.1 + (i % 3) * 1.1 + (i > 2 ? 0.3 : -0.2), z = i > 2 ? 0.32 : -0.32, h = 1.05 + r() * 0.2;
      b.up('cyl', x, 0, z, 0.12, h, 0.12, '#4f9d44');
      b.up('petalcup', x, h - 0.05, z, 0.56, 0.62, 0.56, o.cols[i % o.cols.length]);
      b.add('leaf', x + 0.2, 0.52, z, 0.42, 1.1, 0.1, '#5cb04a', { r: [0, 0.4, -0.3] });
    }
  });
  prop('sunflower', [3.3, 6.4, 0.7], 'nature plant outdoor farm summer', { col: '#ffc62e', h: 5 }, function (b, o) {
    b.up('cyl', 0, 0, 0, 0.3, o.h, 0.3, '#4f9d44');
    b.add('leaf', 0.85, o.h * 0.4, 0.1, 1.1, 2, 0.12, '#5cb04a', { r: [0.3, 0, -1.05] });
    b.add('leaf', -0.8, o.h * 0.58, 0.1, 1.1, 1.8, 0.12, '#5cb04a', { r: [0.3, 0, 1.05] });
    b.push(0, o.h, 0.2, -0.14, 0, 0);
    for (var i = 0; i < 8; i++) b.add('leaf', 0, 0, (i % 2) * 0.05, 0.8, 2.9, 0.1, i % 2 ? shade(o.col, -0.12) : o.col, { r: [0, 0, i * PI / 8] });
    b.add('cyl', 0, 0, 0.1, 1.3, 0.24, 1.3, '#7a4a26', { r: [HALF, 0, 0] }); b.add('sph', 0, 0, 0.2, 1.02, 1.02, 0.3, '#5b3519');
    b.pop();
  });
  prop('reeds', [2.6, 4.3, 2.6], 'nature plant outdoor water', { col: '#7f9a44' }, function (b, o, r) {
    for (var i = 0; i < 8; i++) {
      var a = i * 0.79 + r() * 0.4, d = 0.3 + r() * 0.8, h = r.range(2.2, 3.2), x = sin(a) * d, z = cos(a) * d, lx = x + sin(a) * 0.3, lz = z
          + cos(a) * 0.3;
      b.rod([x, 0, z], [lx, h, lz], 0.15, i % 3 ? o.col : shade(o.col, 0.15));
      if (i % 2) { b.up('capsule', lx, h - 0.1, lz, 0.38, 1.1, 0.38, '#7a4a2a'); b.up('cyl', lx, h + 0.9, lz, 0.1, 0.3, 0.1, o.col); }
    }
  });
  prop('fern', [5.2, 2.1, 5.2], 'nature plant outdoor jungle', { col: '#46a853' }, function (b, o) {
    for (var i = 0; i < 9; i++) {
      b.push(0, 0.1, 0, 0, i / 9 * TAU, 0);
      b.rod([0, 0, 0], [0, 1.35, 1], 0.12, shade(o.col, -0.25));
      b.add('leaf', 0, 0.98, 1.36, 0.95, 2.6, 0.1, i % 2 ? shade(o.col, 0.14) : o.col, { r: [HALF - 0.1 + (i % 3) * 0.12, 0, 0] });
      b.pop();
    }
    for (i = 0; i < 4; i++) b.add('leaf', sin(i * 1.57) * 0.3, 1.1, cos(i * 1.57) * 0.3, 0.8, 2, 0.1, shade(o.col, 0.22), { r: [0.35, i * 1.57, 0] });
    b.up('hemi', 0, 0, 0, 0.9, 0.5, 0.9, shade(o.col, -0.25));
  });
  prop('giantLeaf', [8.5, 4.9, 5.6], 'nature plant outdoor jungle giant', { col: '#4bb158' }, function (b, o) {
    [[0.3, 4.6, -0.5, 0, 5.4], [1.9, 3, 0.7, -0.9, 4.6], [-1.7, 2.4, 0.9, 0.8, 4.4]].forEach(function (q, i) {
      var c = i ? shade(o.col, i === 1 ? 0.14 : -0.1) : o.col;
      b.rod([0, 0, 0], [q[0], q[1], q[2]], 0.34, shade(o.col, -0.25));
      b.push(q[0], q[1], q[2], 0.42, -q[3], 0);
      b.add('leaf', 0, -0.1, 0.9, q[4] * 0.72, q[4], 0.2, c, { r: [HALF - 0.2, 0, 0] });
      b.add('box', 0, 0.03, 0.9, 0.18, q[4] * 0.84, 0.12, shade(o.col, 0.45), { r: [HALF - 0.2, 0, 0] });
      b.pop();
    });
    b.up('hemi', 0, 0, 0, 1.6, 0.6, 1.6, shade(o.col, -0.25));
  });
  prop('cactus', [4.4, 6.6, 1.7], 'nature plant outdoor desert', { col: '#57a94f', bloom: '#ff6fa5' }, function (b, o) {
    b.up('capsule', 0, 0, 0, 1.6, 6.3, 1.6, o.col);
    b.rod([0.3, 2.9, 0], [1.7, 3, 0], 0.86, o.col); b.up('capsule', 1.75, 2.6, 0, 0.98, 2.7, 0.98, o.col);
    b.rod([-0.3, 2.2, 0], [-1.6, 2.3, 0], 0.8, o.col); b.up('capsule', -1.65, 1.9, 0, 0.92, 2.1, 0.92, o.col);
    [-0.44, 0, 0.44].forEach(function (x) {
      for (var i = 0; i < 4; i++) b.add('box', x, 1.2 + i * 1.15 + abs(x), Math.sqrt(0.64 - x * x), 0.11, 0.5, 0.1, shade(o.col, 0.45));
    });
    b.push(0, 6.2, 0.1, 0.35, 0, 0); b.add('flower', 0, 0.12, 0, 1.2, 1.16, 0.16, o.bloom, { r: [-HALF, 0, 0] });
    b.add('sph', 0, 0.2, 0, 0.4, 0.3, 0.4, '#ffd53d'); b.pop();
  });
  prop('barrelCactus', [2.6, 2.2, 2.6], 'nature plant outdoor desert small', { col: '#5aa552', bloom: '#ffd53d' }, function (b, o) {
    b.up('pumpkin', 0, 0, 0, 2.6, 2, 2.6, o.col);
    for (var i = 0; i < 5; i++) {
      b.push(sin(i * 1.257) * 0.62, 1.93, cos(i * 1.257) * 0.62, 0.55, i * 1.257, 0);
      b.add('flower', 0, 0.04, 0, 0.74, 0.7, 0.14, i % 2 ? '#ff6fa5' : o.bloom, { r: [-HALF, 0, 0] });
      b.add('sph', 0, 0.12, 0, 0.24, 0.16, 0.24, '#fff3b8'); b.pop();
    }
  });
  /* toadstools and stranger things that come up in the night */
  prop('mushroom', [3.2, 3.7, 3.2], 'nature plant outdoor fairy', { col: C.RED, spots: 1, lit: 0 }, function (b, o) {
    b.up('pk_taper', 0, 0, 0, 1.2, 2.4, 1.2, '#f4ead6');
    b.up('cyl', 0, 1.95, 0, 2.5, 0.16, 2.5, '#e6d6b8');
    b.up('hemi', 0, 2.05, 0, 3.2, 1.6, 3.2, o.col, { glow: o.lit ? 0.8 : 0 });
    if (o.spots) for (var i = 0; i < 6; i++) {
      var a = i * 1.26, e = i === 5 ? 1.5 : 0.72;
      b.add('sph', sin(a) * cos(e) * 1.5, 2.05 + sin(e) * 1.52, cos(a) * cos(e) * 1.5, 0.62, 0.3, 0.62, '#fffaf0',
          { r: [cos(a) * (HALF - e), 0, -sin(a) * (HALF - e)], glow: o.lit ? 0.8 : 0 });
    }
  });
  prop('toadstools', [5, 3.4, 3.8], 'nature plant outdoor fairy', { col: C.RED }, function (b, o, r) {
    [[-0.6, -0.3, 0.92], [1.6, 0.5, 0.6], [-1.7, 1.1, 0.44], [0.5, 1.5, 0.34]].forEach(function (q) {
      b.put('mushroom', q[0], 0, q[1], { k: q[2], col: o.col, yaw: r() * 6 });
    });
  });
  prop('giantMushroom', [11, 13.3, 11], 'nature plant outdoor fairy giant', { col: any('#8a5bd6', '#e8534a', '#2fb0a8', '#f08ac0'), lit: 0 },
      function (b, o) {
    var i, a;
    b.up('pk_taper', 0, 0, 0, 4.2, 9, 4.2, '#f0e4cc');
    b.up('pk_taper', 0, 5.9, 0, 5.2, 1.1, 5.2, '#e2d0ae'); b.up('cyl', 0, 6.9, 0, 3.7, 0.3, 3.7, '#d9c49c');
    b.up('cyl', 0, 8.4, 0, 9.6, 0.4, 9.6, shade(o.col, 0.55), { glow: o.lit ? 0.7 : 0 });
    for (i = 0; i < 8; i++) b.add('box', 0, 8.36, 0, 9.4, 0.3, 0.18, shade(o.col, 0.3), { r: [0, i * PI / 8, 0] });
    b.up('hemi', 0, 8.7, 0, 11, 4.6, 11, o.col, { glow: o.lit ? 0.35 : 0 });
    for (i = 0; i < 8; i++) {
      a = i * 0.785 + (i % 2) * 0.2; var e = i % 2 ? 0.95 : 0.42;
      b.add('sph', sin(a) * cos(e) * 5.3, 8.7 + sin(e) * 4.42, cos(a) * cos(e) * 5.3, 1.9 - (i % 2) * 0.5, 0.6, 1.9 - (i % 2) * 0.5,
          shade(o.col, 0.6), { r: [cos(a) * (HALF - e), 0, -sin(a) * (HALF - e)], glow: o.lit ? 0.9 : 0 });
    }
    b.mark('top', 0, 13.3, 0);
  });
  prop('glowFlower', [3.7, 5.9, 3], 'nature plant outdoor fairy light alien lopsided', { col: any('#7affd8', '#ff9af0', '#ffe27a', '#8ac8ff') },
      function (b, o) {
    b.rod([0, 0, -0.4], [0.5, 2, -0.4], 0.28, '#3b7a58'); b.rod([0.5, 1.95, -0.4], [0, 3.9, 0.1], 0.26, '#3b7a58');
    b.add('leaf', 1, 0.72, -0.3, 0.95, 2.2, 0.12, '#4a9a68', { r: [0.2, 0, -1] });
    b.add('leaf', -0.75, 0.62, -0.3, 0.95, 2.2, 0.12, '#4a9a68', { r: [0.2, 0, 1] });
    b.push(0, 3.9, 0.1, 0.55, 0, 0);
    for (var i = 0; i < 7; i++) {
      b.push(0, 0, 0, 0, i / 7 * TAU, 0);
      b.add('leaf', 0, 0.62, 0.9, 1.15, 2.3, 0.12, i % 2 ? shade(o.col, 0.3) : o.col, { r: [0.95, 0, 0], glow: 0.7 }); b.pop();
    }
    b.up('sph', 0, 0, 0, 0.9, 0.9, 0.9, '#fffbe0', { glow: 1 });
    for (i = 0; i < 5; i++) {
      b.rod([0, 0.5, 0], [sin(i * 1.257) * 0.5, 1.5, cos(i * 1.257) * 0.5], 0.07, '#fffbe0', { glow: 1 });
      b.add('sph', sin(i * 1.257) * 0.5, 1.5, cos(i * 1.257) * 0.5, 0.26, 0.26, 0.26, '#fffbe0', { glow: 1 });
    }
    b.pop();
    b.mark('light', 0, 4.4, 0.5, { col: o.col });
  });
  prop('crystals', [4.5, 5.1, 4], 'nature stone cave light', { col: any('#6fd6ff', '#c58bff', '#7dffb0', '#ff9ad0') }, function (b, o, r) {
    [[0, 0, 1.5, 4.8, 0], [0.95, 0.3, 1, 3.3, 0.5], [-0.95, 0.2, 1.05, 2.9, 0.55], [0.25, 1, 0.8, 2, 0.6],
        [-0.2, -0.95, 0.9, 2.5, 0.55]].forEach(function (q, i) {
      var a = Math.atan2(q[0], q[1]), t = q[4], h = q[3] - r() * 0.3, c = i % 2 ? shade(o.col, 0.3) : o.col;
      b.push(q[0], 0, q[1], 0, a, 0); b.push(0, -0.05, 0, t * 0.7, 0, 0);
      b.up('hexprism', 0, 0.12, 0, q[2], h - q[2] * 0.7, q[2] * 0.866, c, { glow: 0.55 });
      b.up('cone', 0, h - q[2] * 0.7 + 0.1, 0, q[2] * 0.97, q[2] * 0.8, q[2] * 0.85, shade(c, 0.25), { glow: 0.55 });
      b.pop(); b.pop();
    });
    b.up('pk_rock', 0, 0, 0, 3.2, 0.7, 2.9, '#6a6e79');
    b.mark('light', 0, 2.4, 0, { col: o.col });
  });
  prop('geode', [4.9, 4.4, 4.3], 'nature stone cave light dig', { col: any('#b06cff', '#5ad0ff', '#ff8ac8') }, function (b, o) {
    b.push(0, 2.2, -0.6, 0.12, 0, 0);
    b.add('sph', 0, 0, 0, 5, 4.4, 3.4, '#7d7a80'); b.add('sph', 0, 0, 0.62, 4.1, 3.5, 2.6, '#ece4f0');
    b.add('sph', 0, 0, 1.06, 3.2, 2.7, 1.9, shade(o.col, -0.35));
    for (var i = 0; i < 9; i++) {
      var a = i * 0.7, d = i ? 0.62 + (i % 2) * 0.42 : 0;
      b.add('hexprism', sin(a) * d, cos(a) * d * 0.85, 1.85, 0.52, 0.9 + (i % 3) * 0.25, 0.45, i % 2 ? shade(o.col, 0.35) : o.col,
          { r: [HALF + cos(a) * 0.4, sin(a) * 0.4, 0], glow: 0.6 });
    }
    b.pop();
    b.up('pk_rock', 1.6, 0, 0.7, 1.2, 0.7, 1.1, '#7d7a80'); b.up('pk_rock', -1.8, 0, 0.6, 0.9, 0.55, 0.9, '#8d8a90');
  });
  prop('icicles', [6, 3.2, 1.1], 'nature ice cave snow hang', { col: '#cdeaff', w: 6 }, function (b, o, r) {
    b.add('rbox', 0, -0.22, 0, o.w, 0.44, 1.1, C.SNOW);
    for (var i = 0, n = Math.round(o.w * 1.3); i < n; i++) {
      var h = r.range(0.9, 2.9), x = -o.w / 2 + (i + 0.5) * o.w / n;
      b.add('icicle', x, -0.35 - h / 2, (i % 2 - 0.5) * 0.4, 0.72, h, 0.72, i % 2 ? o.col : shade(o.col, 0.4), { glow: 0.4 });
    }
  });
  prop('stalagmites', [4.4, 5, 3.7], 'nature stone cave', { col: '#8f7f74' }, function (b, o, r) {
    [[0, 0, 1.9, 5], [1.5, 0.4, 1.3, 3.1], [-1.4, 0.5, 1.4, 3.6], [0.4, 1.3, 1, 1.8], [-0.7, -1.2, 1.2, 2.4]].forEach(function (q, i) {
      b.up('cone', q[0], 0, q[1], q[2], q[3] - r() * 0.3, q[2], i % 2 ? shade(o.col, 0.1) : o.col);
      b.up('cyl', q[0], 0, q[1], q[2] * 1.12, 0.36, q[2] * 1.12, shade(o.col, -0.15));
    });
  });
  prop('vineArch', [11.2, 7.8, 2.3], 'nature plant outdoor garden jungle gate', { col: '#4a9f4b', cols: ['#ff7fae', '#ffffff', '#ffd23f'] },
      function (b, o) {
    var i, a, n = 11;
    b.add('arch', 0, 5.1, 0, 9.6, 3.9, 0.7, '#8a5f3c');
    [-1, 1].forEach(function (s) {
      b.up('cyl', s * 4.5, 0, 0, 0.6, 3.4, 0.6, '#8a5f3c'); b.up('hemi', s * 4.5, 0, 0, 2.2, 1, 2.2, shade(o.col, -0.12));
      b.add('sph', s * 4.4, 2.2, 0.1, 1.5, 1.7, 1.5, o.col);
    });
    for (i = 0; i < n; i++) {
      a = i / (n - 1) * PI;
      var x = -cos(a) * 4.5, y = 3.3 + sin(a) * 3.7;
      b.add('sph', x, y, i % 2 ? 0.2 : -0.1, 1.9, 1.6, 1.9, i % 3 ? o.col : shade(o.col, 0.13));
      if (i % 2) b.add('flower', x * 1.03, y + 0.2, 1.02, 1.1, 1.06, 0.16, o.cols[(i >> 1) % o.cols.length] || '#ffffff', { r: [-0.25, 0, 0] });
      if (i > 1 && i < n - 2 && i % 2 === 0) b.rod([x, y - 0.5, 0.2], [x + 0.1, y - 1.7 - (i % 3) * 0.4, 0.3], 0.16, shade(o.col, 0.13));
    }
  });
  /* water that falls: rock either side, the sheet of it, and the splash */
  prop('waterfall', [11.1, 14.6, 6.8], 'nature water outdoor stone', { col: '#5bb8ee', rock: '#7e8490', h: 14, w: 5 }, function (b, o) {
    var i, h = o.h, w = o.w;
    b.box(0, 0, -2, w + 5.6, h, 3, o.rock); b.box(0, h, -2, w + 5.8, 0.5, 3.1, '#58a94b', { st: 1 });
    [[-1, h * 0.86, 3.6], [1, h * 0.74, 3.3]].forEach(function (q) {
      b.box(q[0] * (w / 2 + 1.55), 0, -0.5, 3, q[1], q[2], shade(o.rock, q[0] * 0.05));
      b.box(q[0] * (w / 2 + 1.75), 0, 0.9, 2.2, q[1] * 0.45, 2.2, shade(o.rock, -0.12));
    });
    b.box(0, 0.2, -0.3, w + 0.08, h + 0.15, 0.5, o.col); b.add('cyl', 0, h + 0.18, -0.42, 0.86, w, 0.86, shade(o.col, 0.3), { r: [0, 0, HALF] });
    for (i = 0; i < 5; i++) b.box(-w / 2 + (i + 0.5) * w / 5, 0.3 + (i % 3) * 1.4, -0.02, w * 0.085, h * (0.55 + (i % 2) * 0.22), 0.2,
        shade(o.col, 0.55));
    b.up('cyl', 0, 0, 1.1, w + 1.4, 0.24, 4.2, o.col);
    for (i = 0; i < 6; i++) b.up('sph', -w / 2 + 0.4 + i * (w - 0.8) / 5, 0, 0.45 + (i % 2) * 0.5, 1.5, 0.95 + (i % 3) * 0.2, 1.3, '#f2fbff');
    b.mark('water', 0, 0.4, 0.8, { w: w });
  });
  prop('coral', [5, 4.4, 3.3], 'nature sea reef', { cols: ['#ff7f6e', '#ff9ec7', '#ffb347', '#a77bff'] }, function (b, o, r) {
    var c = r.shuffle(o.cols);
    // a branching one, a brain, tubes and a fan
    b.rod([-1, 0, -0.2], [-1, 1.8, -0.2], 0.62, c[0]);
    [[-0.9, 1.4, 3.2], [0.7, 1.2, 3.6], [0.1, 1.7, 4.1], [-1.5, 0.8, 2.4]].forEach(function (q) {
      b.rod([-1, q[1] - 0.2, -0.2], [-1 + q[0], q[2], -0.2 + q[0] * 0.2], 0.44, c[0]);
      b.add('sph', -1 + q[0], q[2], -0.2 + q[0] * 0.2, 0.6, 0.6, 0.6, shade(c[0], 0.2));
    });
    b.up('pumpkin', 1.2, 0, 0.7, 2, 1.3, 1.9, c[1 % c.length]);
    [[1, -0.9, 2.2], [1.7, -0.7, 1.6], [0.5, -1.2, 1.5]].forEach(function (q) { b.up('pk_cup', q[0], 0, q[1], 0.8, q[2], 0.8, c[2 % c.length]); });
    b.add('fan', -1.6, 1, 1, 2.6, 2, 0.26, c[3 % c.length], { r: [-0.1, 0.3, 0] });
    b.up('pk_rock', 0, 0, 0, 3.6, 0.5, 2.8, '#c9b48a');
  });
  prop('seaweed', [2.1, 5.9, 1.8], 'nature sea reef plant', { col: '#46ad73' }, function (b, o, r) {
    [[-0.45, -0.3, 5, 0.2], [0.5, 0.1, 4, 1.2], [-0.1, 0.55, 3, -0.6]].forEach(function (q, i) {
      var c = shade(o.col, -i * 0.08);
      b.rod([q[0] * 0.6, 0.1, q[1] * 0.6], [q[0], q[2] * 1.05, q[1]], 0.16, shade(c, -0.15));
      for (var j = 0; j < q[2]; j++) {
        b.push(q[0] * (0.6 + 0.08 * j), 0.45 + j * 1.05, q[1] * (0.6 + 0.08 * j), 0, q[3] + r() * 0.2, 0);
        b.add('leaf', j % 2 ? 0.3 : -0.3, 0.55, 0, 0.72, 1.7, 0.14, shade(c, j % 2 ? 0.14 : 0), { r: [0, 0, j % 2 ? -0.5 : 0.5] }); b.pop();
      }
    });
    b.up('pk_rock', 0, 0, 0, 1.9, 0.42, 1.8, '#8a8272');
  });
  prop('beehive', [3, 4.7, 3.1], 'nature garden farm', { col: '#f2bd4a' }, function (b, o) {
    b.box(0, 1, 0, 3, 0.3, 3, C.WOOD); b.legs(2.7, 2.7, 1, 0.36, C.WOOD);
    [[2.5, 0.7], [2.8, 0.75], [2.7, 0.7], [2.2, 0.65], [1.4, 0.5]].reduce(function (y, q, i) {
      b.up('capsule', 0, y - 0.06, 0, q[0], q[1] + 0.12, q[0], i % 2 ? shade(o.col, -0.1) : o.col); return y + q[1];
    }, 1.3);
    b.add('pk_portal', 0, 1.78, 1.3, 0.8, 0.8, 0.4, '#5b3519');
    b.push(0.62, 3.42, 1.12, 0.2, 0.5, 0.2);
    b.add('sph', 0, 0, 0, 0.5, 0.44, 0.66, '#ffd53d'); b.add('sph', 0, 0, 0.02, 0.53, 0.47, 0.16, C.INK);
    b.add('sph', 0, 0, -0.2, 0.44, 0.38, 0.12, C.INK); b.add('sph', 0, 0.02, 0.34, 0.32, 0.3, 0.26, C.INK);
    b.add('disc', 0.2, 0.32, -0.04, 0.46, 0.34, 0.06, '#eef8ff', { r: [-1.1, 0, 0.5] });
    b.add('disc', -0.2, 0.32, -0.04, 0.46, 0.34, 0.06, '#eef8ff', { r: [-1.1, 0, -0.5] });
    b.pop();
  });
  prop('antHill', [6, 2.5, 6], 'nature outdoor small', { col: '#a8703e' }, function (b, o) {
    b.up('pk_mound', 0, 0, 0, 6, 2.4, 6, o.col); b.up('cyl', 0, 2.28, 0, 0.9, 0.2, 0.9, '#4a2f1c');
    b.up('torus', 0, 2.2, 0, 1.3, 0.34, 1.3, shade(o.col, 0.12));
    for (var i = 0; i < 6; i++) {        // the day shift, coming home with crumbs
      var x = 0.35 * sin(i * 1.3), z = 1.15 + i * 0.3, y = 2.4 * Math.pow(0.5 + 0.5 * cos(min(1, z / 3) * PI), 0.85);
      b.add('sph', x, y + 0.12, z, 0.2, 0.2, 0.26, '#30221c'); b.add('sph', x, y + 0.13, z - 0.2, 0.16, 0.16, 0.18, '#30221c');
      if (i % 2) b.up('box', x, y + 0.2, z, 0.26, 0.2, 0.26, '#fff0c8');
    }
  });
  prop('birdNest', [3.1, 1.5, 3.1], 'nature small', { col: '#9c7446', n: 3 }, function (b, o, r) {
    b.up('bowl', 0, 0, 0, 3, 1.2, 3, o.col);
    for (var i = 0; i < 14; i++) {
      var a = i * 0.45, y = 0.35 + (i % 3) * 0.32;
      b.rod([sin(a) * 1.42, y, cos(a) * 1.42], [sin(a + 0.8 + r() * 0.3) * 1.5, y + r.range(0.1, 0.5), cos(a + 0.8) * 1.5], 0.13, i % 2
          ? shade(o.col, 0.22) : shade(o.col, -0.2));
    }
    for (i = 0; i < o.n; i++) b.add('egg', sin(i * TAU / o.n) * 0.52, 0.72, cos(i * TAU / o.n) * 0.52, 0.86, 1.12, 0.86, '#a8e0e8',
        { r: [0.3 * cos(i * TAU / o.n), 0, -0.3 * sin(i * TAU / o.n)] });
  });
  prop('cobweb', [5.9, 5.9, 0.5], 'spooky indoor cave', { spider: 1 }, function (b, o) {
    var i, a, k;
    b.push(0, 3, 0);
    for (i = 0; i < 4; i++) b.add('box', 0, 0, 0, 0.09, 5.9, 0.08, '#ffffff', { r: [0, 0, i * PI / 4], glow: 0.35 });
    for (k = 1; k < 4; k++) for (i = 0; i < 8; i++) {
      a = (i + 0.5) * PI / 4; var d = k * 0.86 * cos(PI / 8);
      b.add('box', sin(a) * d, cos(a) * d, 0.03 * (k % 2), 2 * k * 0.86 * sin(PI / 8), 0.08, 0.08, '#ffffff', { r: [0, 0, -a], glow: 0.35 });
    }
    if (o.spider) {
      b.add('sph', 0.6, -0.5, 0.16, 0.7, 0.8, 0.5, '#4a3a6a'); b.face(0.6, -0.42, 0.4, 0.62, {});
      for (i = 0; i < 6; i++) {
        k = i < 3 ? -1 : 1;
        b.rod([0.6 + k * 0.25, -0.5 + (i % 3 - 1) * 0.16, 0.12], [0.6 + k * 0.78, -0.5 + (i % 3 - 1) * 0.42, 0.06], 0.07, '#35294e');
      }
    }
    b.pop();
  });
  prop('geyser', [5, 10.7, 5], 'nature water outdoor desert', { col: '#bfe8f8' }, function (b, o) {
    b.up('pk_mound', 0, 0, 0, 5, 1.2, 5, '#cdb892'); b.up('torus', 0, 0.75, 0, 2.2, 0.8, 2.2, '#e6d3ac');
    b.up('cyl', 0, 0.9, 0, 1.4, 0.26, 1.4, o.col);
    b.up('pk_taper', 0, 1.1, 0, 0.8, 7.4, 0.8, o.col, { r: [PI, 0, 0], glow: 0.25 });
    b.up('pk_taper', 0, 1.1, 0, 1.5, 3, 1.5, shade(o.col, 0.5), { glow: 0.25 });
    [[0, 9, 0, 2.6], [1.2, 8.4, 0.3, 1.8], [-1.1, 8.2, 0.2, 1.9], [0.2, 8, 1.1, 1.7], [0.6, 10, 0, 1.6]].forEach(function (q) {
      b.add('sph', q[0], q[1], q[2], q[3], q[3] * 0.9, q[3], '#f4fbff');
    });
    b.mark('water', 0, 1.4, 0); b.mark('steam', 0, 10, 0);
  });
  prop('lavaRock', [4.3, 2.8, 4.1], 'nature stone fire light', { col: '#433a40', lit: 1 }, function (b, o) {
    // a hot heart, and the crust that has cracked apart round it
    b.up('pk_rock', 0, 0, 0, 3.5, 2.3, 3.1, '#ff7f24', { glow: o.lit ? 1 : 0 });
    [[0, 1.25, 0.1, 2.3, 1.5], [1.25, 0, 0.9, 1.7, 1.5], [-1.2, 0, 0.85, 1.8, 1.35], [0.1, 0, 1.35, 1.2, 0.95], [1.3, 0.1, -0.7, 1.9, 1.8],
        [-1.35, 0.1, -0.7, 1.8, 1.7], [0, 0, -1.3, 1.9, 1.7]].forEach(function (q, i) {
      b.up('pk_rock', q[0], q[1], q[2], q[3], q[4], q[3] * 0.9, i % 2 ? shade(o.col, 0.08) : o.col, { r: [0, i * 1.7, 0] });
    });
    b.mark('light', 0, 1.6, 0, { col: '#ff7a22' }); b.mark('smoke', 0, 2.8, 0);
  });
  prop('volcano', [37.4, 17, 37.4], 'nature stone fire backdrop big', { col: '#6a585c', lit: 1 }, function (b, o) {
    var i, k, g = o.lit ? 1 : 0, R = 17, H = 17;
    function slope(d) { return [0, H * Math.pow(0.5 + 0.5 * cos(d / R * PI), 0.85) + 0.12, d + 0.1]; }
    b.up('pk_mound', 0, 0, 0, R * 2, H, R * 2, o.col); b.up('torus', 0, 13.6, 0, 11.4, 3, 11.4, shade(o.col, -0.16));
    b.up('cyl', 0, 13.4, 0, 8.6, 1.7, 8.6, '#ffb13a', { glow: g });
    b.up('pk_mound', 0, 0, 0, R * 2.2, 3, R * 2.2, shade(o.col, -0.16));
    [[0.2, 12], [1.6, 9], [2.8, 11], [4.3, 8.4], [5.4, 10]].forEach(function (q, n) {
      var c = n % 2 ? '#ffb13a' : '#ff6a22', w = 1.9 - (n % 2) * 0.5, last = [0, 16, 4.6];
      b.push(0, 0, 0, 0, q[0], 0);
      for (k = 0; k < 4; k++) { var at = slope(5.4 + (q[1] - 5.4) * k / 3); b.rod(last, at, w, c, { glow: g, d: 0.7 }); last = at; }
      b.add('sph', 0, last[1], last[2], w * 1.35, w * 1.1, w * 1.1, c, { glow: g });
      b.pop();
    });
    for (i = 0; i < 5; i++) b.up('pk_rock', sin(i * 1.3 + 0.9) * 15, 0, cos(i * 1.3 + 0.9) * 15, 4.4 - i % 2, 2.8, 4.2, shade(o.col, -0.05));
    b.mark('smoke', 0, 16, 0, { size: 4 }); b.mark('fire', 0, 15, 0);
  });
  prop('dandelion', [3.4, 6, 3.2], 'nature plant outdoor giant', { col: '#ffffff' }, function (b, o) {
    b.rod([0, 0, 0], [0.2, 4.7, 0], 0.2, '#7db55a'); b.add('sph', 0.2, 4.8, 0, 0.5, 0.5, 0.5, '#b08a4a');
    for (var i = 0; i < 22; i++) {
      var y = 1 - (i + 0.5) / 11, a = i * 2.4, d = Math.sqrt(1 - y * y);
      b.rod([0.2, 4.8, 0], [0.2 + sin(a) * d, 4.8 + y, cos(a) * d], 0.04, '#d8dcc8', { t: 'box' });
      b.add('sph', 0.2 + sin(a) * d * 1.05, 4.8 + y * 1.05, cos(a) * d * 1.05, 0.34, 0.34, 0.34, o.col);
    }
    for (i = 0; i < 5; i++) b.add('leaf', sin(i * 1.257) * 0.85, 0.34, cos(i * 1.257) * 0.85, 0.8, 1.9, 0.12, i % 2 ? '#6cc455' : '#5cb04a',
        { r: [1.3, i * 1.257, 0] });
  });
  prop('beanstalk', [8.3, 22.2, 7.3], 'nature plant outdoor fairy giant tower', { col: '#4fae4e', h: 22 }, function (b, o) {
    var i, n = Math.round(o.h / 2), last = null, at;
    for (i = 0; i <= n; i++) {
      at = [sin(i * 0.9) * 1.1, i * o.h / n, cos(i * 0.9) * 1.1];
      if (last) {
        b.rod(i === 1 ? [last[0], 0.35, last[2]] : last, at, 1.5 - i / n * 0.7, i % 2 ? o.col : shade(o.col, -0.08));
        b.add('sph', last[0], max(0.7, last[1]), last[2], 1.5 - i / n * 0.7, 1.4 - i / n * 0.6, 1.5 - i / n * 0.7, o.col);
      }
      if (i > 0 && i % 2 === 0) {
        b.push(at[0], at[1], at[2], 0, i * 1.3, 0);
        b.add('leaf', 0, 0.2, 2.3, 2.6, 4.4, 0.2, i % 4 ? shade(o.col, 0.14) : shade(o.col, -0.1), { r: [1.45, 0, 0] });
        b.add('box', 0, 0.36, 2.3, 0.16, 3.8, 0.14, shade(o.col, 0.45), { r: [1.45, 0, 0] }); b.pop();
      }
      last = at;
    }
    b.up('pk_mound', 0, 0, 0, 5.6, 1.4, 5.6, '#7a5638');
    b.mark('top', 0, o.h, 0);
  });
  // ---- landforms: big and simple, for the backdrop
  prop('hill', [44, 14, 36], 'nature backdrop big', { col: '#58a64c' }, function (b, o) { b.up('pk_mound', 0, 0, 0, 44, 14, 36, o.col); });
  prop('mountain', [52.3, 38.1, 44.9], 'nature backdrop big stone', { col: '#7a8494', snow: 1 }, function (b, o, r) {
    var a = r() * 6.28;
    b.up('pk_peak', -3, 0, 0, 44, 38, 44, o.col, { r: [0, a, 0] }); b.up('pk_peak', 10, 0, 6, 30, 22, 30, shade(o.col, -0.1), { r: [0, a + 2, 0] });
    if (o.snow) b.up('pk_snowcap', -3, 38 - 38 * 0.3 + 0.12, 0, 44 * 0.3 * 0.955, 38 * 0.3, 44 * 0.3 * 0.955, C.SNOW, { r: [0, a, 0] });
  });
  prop('mesa', [51.2, 13.4, 32.2], 'nature backdrop big stone desert', { col: '#c26a44' }, function (b, o, r) {
    var w = 40, d = 24, h = 12 + r(), i, y = 0;
    b.up('pk_mound', 0, 0, 0, w * 1.28, h * 0.42, d * 1.34, shade(o.col, -0.06));
    for (i = 0; i < 5; i++) {
      b.box((r() - 0.5) * 0.4, y, (r() - 0.5) * 0.3, w * (1 - i * 0.022 - (i % 2) * 0.03), h / 5 + (i < 4 ? 0.05 : 0),
          d * (1 - i * 0.022 - (i % 2) * 0.05), i % 2 ? shade(o.col, -0.14) : shade(o.col, i * 0.03));
      y += h / 5;
    }
    b.box(0, y, 0, w * 0.82, 0.5, d * 0.8, shade(o.col, 0.16), { st: 1 });
  });
  prop('butte', [16.5, 25.5, 14], 'nature backdrop big stone desert', { col: '#b8623f', w: 11, h: 26, d: 9 }, function (b, o, r) {
    var i, y = 0, n = 7, w = o.w, h = o.h, d = o.d;
    b.up('pk_mound', 0, 0, 0, w * 1.5, h * 0.24, d * 1.55, shade(o.col, -0.08));
    for (i = 0; i < n; i++) {
      var s = 1 - i / (n - 1) * 0.16 - (i % 2) * 0.06;
      b.box((r() - 0.5) * w * 0.01, y, (r() - 0.5) * d * 0.01, w * s, h * 0.93 / n + 0.06, d * s, i % 2 ? shade(o.col, -0.14) : o.col);
      y += h * 0.93 / n;
    }
    b.box(0, y, 0, w * 0.86, h * 0.05, d * 0.86, shade(o.col, 0.14), { st: 1 });
    b.box(w * 0.55, 0, d * 0.2, w * 0.22, h * 0.52, d * 0.26, shade(o.col, -0.06));
    b.box(w * 0.55, h * 0.52, d * 0.2, w * 0.27, h * 0.07, d * 0.31, shade(o.col, 0.08));
  });
  prop('dune', [42, 6, 24], 'nature backdrop big desert', { col: '#e6c684' }, function (b, o) {
    b.up('pk_mound', -3, 0, 0, 36, 6, 24, o.col); b.up('pk_mound', 11, 0, 4, 20, 3.6, 14, shade(o.col, 0.1));
  });
  prop('cliff', [38.5, 24, 10.5], 'nature backdrop big stone wall', { col: '#8c8178', h: 24, len: 38, top: '#5aa84a' }, function (b, o, r) {
    var n = max(2, Math.round(o.len / 6.4)), w = o.len / n;
    for (var i = 0; i < n; i++) {
      var h = o.h - 1.2, z = (i % 2) * 1.2 - 0.6;
      b.box(-o.len / 2 + (i + 0.5) * w, 0, z, w + 0.06, h, 8, shade(o.col, (i % 3 - 1) * 0.07));
      b.box(-o.len / 2 + (i + 0.5) * w + r.range(-0.8, 0.8), 0, z + 4.2, w * 0.7, h * r.range(0.25, 0.6), 1.7, shade(o.col, -0.14 + (i % 2) * 0.05));
    }
    b.box(0, o.h - 1.2, 0.1, o.len + 0.5, 1.2, 9.8, o.top, { st: 1 });
  });
  prop('iceberg', [15.4, 11, 13.4], 'nature ice sea snow', { col: '#dff1fc' }, function (b, o, r) {
    var a = r() * 6;
    b.up('pk_peak', -1, 0, 0, 13, 11, 11, o.col, { r: [0, a, 0] }); b.up('pk_peak', 4, 0, 2, 8, 6, 7, shade('#b9dcf4', 0.1), { r: [0, a + 1, 0] });
    b.up('cyl', 0, 0, 0.6, 13.6, 0.24, 10.8, '#a5d3f0');
  });
  prop('skull', [6.3, 6.6, 6.2], 'spooky pirate stone giant', { col: '#f3ead6' }, function (b, o) {
    b.up('rhead', 0, 1.9, 0, 6.2, 4.7, 5.8, o.col); b.up('rbox', 0, 0, 0.6, 3.9, 2.4, 4, shade(o.col, -0.04));
    [-1, 1].forEach(function (s) {
      b.add('sph', s * 1.45, 3.8, 2.6, 1.9, 2, 1, '#3a3038'); b.add('sph', s * 1.12, 4.25, 3.02, 0.5, 0.5, 0.24, '#ffffff', { glow: 0.5 });
      b.add('sph', s * 2.5, 2.7, 1.9, 1.3, 0.9, 1.4, o.col);
    });
    b.add('tri', 0, 2.72, 2.86, 0.9, 0.8, 0.8, '#3a3038');
    for (var i = 0; i < 4; i++) b.box(-1.2 + i * 0.8, 0.5, 2.5, 0.66, 1.15, 0.34, '#fffaf0');
    b.box(0, 0.1, 2.48, 3.3, 0.3, 0.3, '#fffaf0');
  });
  // ---- ice and snow
  prop('snowman', [3.9, 6.4, 3.2], 'winter snow outdoor', { col: '#d8392f', hat: 1 }, function (b, o) {
    b.up('sph', 0, -0.12 + 0.12, 0, 3, 2.7, 3, C.SNOW); b.up('sph', 0, 2.2, 0, 2.2, 2, 2.2, C.SNOW); b.up('sph', 0, 3.8, 0, 1.7, 1.6, 1.7, C.SNOW);
    b.add('carrot', 0, 4.62, 1.2, 0.36, 1.1, 0.36, '#f58a2a', { r: [-HALF, 0, 0] });
    b.face(0, 4.8, 0.76, 1.2, { smile: 0 });
    for (var i = 0; i < 5; i++) {
      var a = (i - 2) * 0.22; b.add('sph', sin(a) * 0.82, 4.32 - cos(a * 2) * 0.08 + abs(a) * 0.24, cos(a) * 0.8, 0.12, 0.12, 0.12, C.INK);
      if (i < 3) b.add('sph', 0, 3.6 - i * 0.5, 1.02 + (i === 1 ? 0.06 : 0), 0.2, 0.2, 0.16, C.INK);
    }
    b.up('torus', 0, 3.74, 0, 1.8, 0.7, 1.8, o.col); b.add('rbox', 0.62, 3.2, 0.95, 0.42, 1.3, 0.24, o.col, { r: [-0.12, 0.3, 0.1] });
    b.rod([0.9, 3.4, 0], [1.95, 4.2, 0.2], 0.14, C.TRUNK); b.rod([-0.9, 3.4, 0], [-1.9, 3.9, 0.3], 0.14, C.TRUNK);
    b.rod([1.6, 3.94, 0.14], [1.75, 4.5, 0.1], 0.1, C.TRUNK);
    if (o.hat) {
      b.up('cyl', 0, 5.22, 0, 1.7, 0.14, 1.7, C.INK); b.up('cyl', 0, 5.3, 0, 1.12, 1.05, 1.12, C.INK);
      b.up('cyl', 0, 5.36, 0, 1.17, 0.26, 1.17, o.col);
    }
  });
  prop('snowDrift', [8, 1.4, 5], 'winter snow outdoor', { col: C.SNOW }, function (b, o) {
    b.up('pk_mound', 0, 0, 0, 8, 1.4, 5, o.col); b.up('pk_mound', 1.9, 0, 0.8, 4, 0.9, 3.2, shade(o.col, 0.4));
  });
  prop('igloo', [9, 4.7, 10.5], 'winter snow building outdoor', { lit: 0 }, function (b, o) {
    b.up('hemi', 0, 0, -1, 9, 4.7, 9, '#eaf4fc');
    b.up('pk_arch', 0, 0, 3.7, 4, 3.4, 2.6, '#f5faff');
    b.up('pk_portal', 0, 0.02, 3.4, 2.4, 2.6, 0.6, o.lit ? C.WIN : '#3e5674', { glow: o.lit ? 1 : 0 });
    [1.15, 2.3, 3.4].forEach(function (y) { var d = 9.05 * Math.sqrt(1 - Math.pow(y / 4.7, 2)); b.add('cyl', 0, y, -1, d, 0.09, d, '#b8d6ec'); });
    for (var i = 0; i < 10; i++) {
      var a = 0.6 + i * 0.55, y = i % 2 ? 0.58 : 1.72, d = 4.5 * Math.sqrt(1 - Math.pow(y / 4.7, 2));
      b.add('box', sin(a) * d, y, -1 + cos(a) * d, 0.09, 1.1, 0.12, '#b8d6ec', { r: [-asinish(y / 4.7), a, 0] });
    }
  });
  function asinish(v) { return Math.asin(PK.clamp(v, -1, 1)); }

  // ===================================================================== water
  /* A sheet of water: the glassy top, and the deep under it so nothing shows
     through.  y = 0 is the surface. */
  prop('water', [40, 2, 40], 'water sea deck', { col: '#3a9ae0', w: 40, d: 40, a: 0.86 }, function (b, o) {
    b.box(0, -0.6, 0, o.w, 0.6, o.d, o.col, { m: 'glass', a: o.a }); b.box(0, -2, 0, o.w, 1.4, o.d, shade(o.col, -0.4));
  });
  prop('foam', [6.7, 0.2, 2.9], 'water sea flat', { col: '#f4fbff' }, function (b, o, r) {
    for (var i = 0; i < 5; i++) b.up('cyl', (i - 2) * 1.05, 0, (r() - 0.5) * 2, 1.4 + r() * 1.4, 0.1 + i * 0.03, 0.6 + r() * 0.8, o.col, { a: 0.85 });
  });
  prop('ripples', [6, 0, 6], 'water sea flat', { col: '#e4f6ff' }, function (b, o) {
    [6, 4, 2].forEach(function (d) { b.add('torus', 0, 0.07, 0, d, 0.13, d, o.col, { a: 0.7 }); });
  });
  prop('lilypad', [2.6, 0.7, 2.6], 'water nature plant flat', { col: '#4fa84a', bloom: any(0, 1, 1) }, function (b, o) {
    b.up('cyl', 0, 0, 0, 2.6, 0.12, 2.6, o.col); b.up('cyl', 0, 0.06, 0, 2.2, 0.1, 2.2, shade(o.col, 0.14));
    b.box(0, 0.1, 0.72, 0.16, 0.09, 1.24, shade(o.col, -0.3));
    if (o.bloom) {
      b.up('petalcup', -0.4, 0.14, -0.3, 1.1, 0.5, 1.1, '#ffb7d8'); b.up('petalcup', -0.4, 0.16, -0.3, 0.7, 0.55, 0.7, '#ffe1ee');
      b.up('sph', -0.4, 0.16, -0.3, 0.34, 0.4, 0.34, '#ffd23f');
    }
  });
})(typeof window !== 'undefined' ? window : globalThis);
