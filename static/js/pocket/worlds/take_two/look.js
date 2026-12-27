/* TAKE TWO! -- the look: what things are made of, the sling, the wardrobe,
   and the yous.

   A skin turns one thing of a set into bricks:

     function (b, o) { b.add('box', 0, 0, 0, o.w, o.h, o.d, '#c99a5b'); }

   b is the kit's builder standing in the middle of the thing (x along, y up,
   z towards us), and o says what it is: w h r d (d how deep it is usually
   made), id, mat, i (which of its kind it is), rng, paint (the map's
   colours), S (the stage).  Skins are found by id, then by id without its
   number and a star ('crisps*'), then by material: in the scene, then the
   map, then here.  Solid scenery that can never move is baked into the set;
   the rest is stamped wherever the film says it is.                         */
(function (global) {
  'use strict';
  var PK = global.PK, X = PK.xf;
  var TT = PK.TT = PK.TT || {};
  var shade = PK.color.shade, mix = PK.color.mix;
  var PI = Math.PI, HALF = PI / 2;

  var L = TT.Look = {};
  /* the five takes' colours, everywhere they turn up */
  TT.TAKE = ['#ff5148', '#ffd23a', '#4fd06a', '#4aa8ff', '#c07cff'];
  var GOLD = L.GOLD = '#ffd23a', TAPE = '#e3242b';

  // ================================================================== skins
  var K = L.skins = {};
  function pick(o, list) { return list[Math.floor(o.rng() * list.length) % list.length]; }
  function tone(o, name, usual) { var p = o.paint && o.paint[name]; return p ? (typeof p === 'string' ? p : pick(o, p)) : pick(o, usual); }

  /* a printed cardboard box, taped down the middle */
  K.card = function (b, o) {
    var c = tone(o, 'card', ['#c99a5b', '#bf8d4e', '#d2a668']), w = o.w, h = o.h, d = o.d, t = Math.min(0.5, w * 0.24);
    b.add('box', 0, 0, 0, w - 0.04, h - 0.04, d, c);
    b.add('box', 0, 0, 0, t, h + 0.02, d + 0.05, shade(c, 0.34));
    b.add('box', 0, h / 2 - 0.16, 0, w + 0.03, 0.1, d + 0.03, shade(c, -0.24));
    b.add('box', 0, -h / 2 + 0.1, 0, w + 0.02, 0.1, d + 0.02, shade(c, -0.18));
    var say = o.paint && o.paint.print;
    if (say && w >= 1.8 && h >= 1.3 && o.rng() < 0.75) {
      var s = pick(o, say), sw = w * 0.86, sh = Math.min(h * 0.42, sw * 0.5);
      b.sign(s, 0, -h * 0.04 - sh / 2, d / 2 + 0.04, sw, sh, 0.05, shade(c, 0.12), '#5a3a1c');
    }
  };
  /* a studded block: studs along the top, and studs facing us */
  K.foam = function (b, o) {
    var c = tone(o, 'foam', ['#e8483f', '#3b8fe0', '#ffc62e', '#49b85a', '#f28a2a']), w = o.w, h = o.h, d = o.d, i, j;
    if (o.r) { b.add('sph', 0, 0, 0, o.r * 2, o.r * 2, o.r * 2, c); b.add('cyl', 0, 0, 0, o.r * 2.04, o.r * 0.5, o.r * 2.04, shade(c, 0.3), { r: [HALF, 0, 0] }); return; }
    b.add('box', 0, 0, 0, w - 0.07, h - 0.07, d, c, { st: 1 });
    b.add('box', 0, -h / 2 + 0.13, 0, w - 0.03, 0.16, d + 0.05, shade(c, -0.2));
    var nx = Math.max(1, Math.round(w / 1.25)), ny = Math.max(1, Math.round((h - 0.2) / 1.25)), dx = w / nx, dy = (h - 0.2) / ny, s = Math.min(0.72, dx * 0.62, dy * 0.7);
    while (nx * ny > 8) { if (nx > ny) nx--; else ny--; dx = w / nx; dy = (h - 0.2) / ny; }
    for (i = 0; i < nx; i++) for (j = 0; j < ny; j++) b.add('cyl', -w / 2 + dx * (i + 0.5), -h / 2 + 0.2 + dy * (j + 0.5), d / 2 + 0.07, s, 0.18, s, shade(c, 0.12), { r: [HALF, 0, 0] });
    nx = Math.max(1, Math.min(6, Math.round(w / 1.2)));
    for (i = 0; i < nx; i++) b.add('cyl', -w / 2 + w / nx * (i + 0.5), h / 2 + 0.03, d * 0.24, Math.min(0.66, w * 0.6), 0.16, 0.66, shade(c, 0.1));
  };
  /* slats and a stencil */
  K.crate = function (b, o) {
    var c = tone(o, 'crate', ['#b5793f', '#a86d36']), w = o.w, h = o.h, d = o.d, n = Math.max(2, Math.round(h / 0.9)), i, e = 0.34, z = d / 2 + 0.06, dark = shade(c, -0.24);
    b.add('box', 0, 0, 0, w - 0.1, h - 0.1, d - 0.05, shade(c, -0.1));
    for (i = 0; i < n; i++) b.add('box', 0, -h / 2 + h / n * (i + 0.5), d / 2 - 0.02, w - 0.12, h / n - 0.12, 0.1, shade(c, i % 2 ? 0.08 : 0.16));
    b.add('box', -w / 2 + e / 2, 0, z, e, h, 0.16, dark); b.add('box', w / 2 - e / 2, 0, z, e, h, 0.16, dark);
    b.add('box', 0, h / 2 - e / 2, z + 0.02, w, e, 0.16, dark); b.add('box', 0, -h / 2 + e / 2, z + 0.02, w, e, 0.16, dark);
    b.add('box', 0, h / 2 - 0.05, 0, w, 0.12, d + 0.1, dark);
    if (w > 1.7 && h > 1.7) b.add('box', 0, 0, z + 0.01, 0.3, Math.sqrt((w - 0.6) * (w - 0.6) + (h - 0.6) * (h - 0.6)), 0.1, dark, { r: [0, 0, Math.atan2(w - 0.6, h - 0.6) * (o.i % 2 ? 1 : -1)] });
  };
  K.balsa = function (b, o) {
    var c = tone(o, 'balsa', ['#e8cd97', '#e2c48a']), w = o.w, h = o.h, d = o.d, long = h > w, n = 3, i;
    b.add('box', 0, 0, 0, w - 0.04, h - 0.04, d, c);
    for (i = 1; i < n; i++) if (long) b.add('box', -w / 2 + w / n * i, 0, 0, 0.07, h - 0.02, d + 0.05, shade(c, -0.22)); else b.add('box', 0, -h / 2 + h / n * i, 0, w - 0.02, 0.07, d + 0.05, shade(c, -0.22));
    b.add('cyl', -w * 0.36, h * 0.36, d / 2, 0.22, 0.12, 0.22, '#8a7a60', { r: [HALF, 0, 0] }); b.add('cyl', w * 0.36, -h * 0.36, d / 2, 0.22, 0.12, 0.22, '#8a7a60', { r: [HALF, 0, 0] });
  };
  K.glass = function (b, o) {
    var c = tone(o, 'glass', ['#bfeaf6']), w = o.w, h = o.h, d = Math.min(o.d, 2.6), e = Math.min(0.16, w * 0.2);
    b.add('box', 0, 0, 0, w - 0.05, h - 0.05, d, c, { a: 0.42, m: 'glass' });
    b.add('box', -w / 2 + e / 2, 0, 0, e, h, d + 0.05, shade(c, 0.6)); b.add('box', w / 2 - e / 2, 0, 0, e, h, d + 0.05, shade(c, 0.6));
    b.add('box', 0, h / 2 - e / 2, 0, w, e, d + 0.05, shade(c, 0.7)); b.add('box', 0, -h / 2 + e / 2, 0, w, e, d + 0.05, shade(c, 0.4));
    var s = Math.min(w, h) * 0.8;
    b.add('box', -w * 0.1, h * 0.1, d / 2 + 0.03, 0.12, s, 0.04, '#ffffff', { r: [0, 0, -0.6], glow: 0.7 }); b.add('box', w * 0.12, h * 0.02, d / 2 + 0.03, 0.07, s * 0.6, 0.04, '#ffffff', { r: [0, 0, -0.6], glow: 0.7 });
  };
  K.plaster = function (b, o) {
    var c = tone(o, 'plaster', ['#f1ede4']), w = o.w, h = o.h, d = o.d;
    b.add('box', 0, 0, 0, w - 0.1, h - 0.1, d, c);
    b.add('box', 0, h / 2 - 0.2, 0, w + 0.14, 0.34, d + 0.2, shade(c, 0.25)); b.add('box', 0, -h / 2 + 0.2, 0, w + 0.14, 0.34, d + 0.2, shade(c, -0.1));
    b.add('box', 0, 0, d / 2 + 0.02, w * 0.62, h * 0.56, 0.12, shade(c, -0.08)); b.add('box', 0, 0, d / 2 + 0.06, w * 0.5, h * 0.44, 0.1, shade(c, 0.14));
  };
  K.steel = function (b, o) {
    var c = tone(o, 'steel', ['#98a3b3']), w = o.w, h = o.h, d = o.d;
    if (o.r) { b.add('sph', 0, 0, 0, o.r * 2, o.r * 2, o.r * 2, c, { m: 'metal' }); b.add('torus', 0, 0, 0, o.r * 2.1, o.r * 0.3, o.r * 2.1, shade(c, -0.25), { r: [HALF, 0, 0] }); return; }
    b.add('box', 0, 0, 0, w - 0.04, h - 0.04, d, c, { m: 'metal' });
    b.add('box', 0, h / 2 - 0.14, 0, w + 0.05, 0.24, d + 0.1, shade(c, -0.2)); b.add('box', 0, -h / 2 + 0.14, 0, w + 0.05, 0.24, d + 0.1, shade(c, -0.2));
    for (var i = -1; i < 2; i += 2) for (var j = -1; j < 2; j += 2) b.add('sph', i * (w / 2 - 0.3), j * (h / 2 - 0.42), d / 2 + 0.03, 0.24, 0.24, 0.16, shade(c, 0.3));
  };
  K.rubber = function (b, o) {
    var c = tone(o, 'rubber', ['#ffd52e', '#ff6a5a', '#4ab8f0']), r = o.r || o.w / 2;
    if (/duck/.test(o.id)) { L.duck(b, r); return; }
    b.add('sph', 0, 0, 0, r * 2, r * 2, r * 2, c); b.add('torus', 0, 0, 0, r * 2.02, r * 0.5, r * 2.02, '#ffffff'); b.add('torus', 0, 0, 0, r * 2.02, r * 0.5, r * 2.02, shade(c, -0.25), { r: [0, 0, HALF] });
  };
  /* canvas and timber, painted: what most scenery is */
  K.set = function (b, o) {
    var c = tone(o, 'set', ['#d9b98a']), w = o.w, h = o.h, d = o.d, e, i, n, trim = o.paint && o.paint.trim || shade(c, -0.3);
    if (w >= h * 2) {                              // something to stand on: boards with a painted lip
      b.add('box', 0, -0.02, 0, w, h, d, c, { st: 1 });
      b.add('box', 0, h / 2 - 0.13, d / 2 + 0.03, w + 0.06, 0.26, 0.14, trim);
      n = Math.max(2, Math.round(w / 2.4));
      for (i = 0; i <= n; i++) b.add('box', -w / 2 + w / n * i, -0.1, d / 2 + 0.02, 0.14, h - 0.24, 0.1, shade(c, -0.16));
    } else {
      b.add('box', 0, 0, 0, w, h, d, c);
      e = Math.min(0.5, w * 0.3);
      b.add('box', 0, h / 2 - 0.16, 0, w + 0.18, 0.32, d + 0.18, trim); b.add('box', 0, -h / 2 + 0.2, 0, w + 0.14, 0.4, d + 0.14, trim);
      n = Math.max(1, Math.round(h / 4.5));
      for (i = 1; i < n; i++) b.add('box', 0, -h / 2 + h / n * i, 0, w + 0.08, 0.16, d + 0.08, shade(c, -0.14));
      if (w > 2.4) { b.add('box', -w / 2 + e / 2, 0, d / 2, e, h, 0.14, shade(c, -0.12)); b.add('box', w / 2 - e / 2, 0, d / 2, e, h, 0.14, shade(c, -0.12)); }
    }
  };
  K.mat = function (b, o) {
    var c = tone(o, 'mat', ['#3f7fe0']), w = o.w, h = o.h, d = o.d, n = Math.max(1, Math.round(w / 2.2)), i;
    b.add('box', 0, -0.06, 0, w - 0.1, h - 0.1, d, shade(c, -0.12));
    for (i = 0; i < n; i++) b.add('rbox', -w / 2 + w / n * (i + 0.5), 0.04, 0, w / n - 0.08, h, d + 0.2, i % 2 ? c : shade(c, 0.14));
    b.add('box', 0, -h * 0.1, d / 2 + 0.12, w, 0.16, 0.06, '#ffffff');
  };
  // ---- things with a job
  K.button = function (b, o) {
    var w = o.w, h = o.h, c = tone(o, 'button', ['#e3352b']), side = w < h ? (o.x < 0 ? 1 : -1) : 0;
    if (side) {                                    // on a wall, facing the room
      b.add('box', -side * w * 0.22, 0, 0, w * 0.5, h, 3.4, '#4b5563'); b.add('box', -side * w * 0.1, 0, 0, w * 0.4, h * 0.86, 3.0, '#f4c430');
      b.add('cyl', side * w * 0.22, 0, 0, h * 0.62, w * 0.62, h * 0.62, c, { r: [0, 0, HALF] }); b.add('cyl', side * w * 0.5, 0, 0, h * 0.44, 0.12, h * 0.44, shade(c, 0.35), { r: [0, 0, HALF] });
    } else {
      b.add('box', 0, -h * 0.28, 0, w, h * 0.44, 3, '#4b5563'); b.add('box', 0, -h * 0.05, 0, w * 0.86, h * 0.2, 2.8, '#f4c430');
      b.add('cyl', 0, h * 0.2, 0, Math.min(w, 2.6) * 0.8, h * 0.5, Math.min(w, 2.6) * 0.8, c); b.add('cyl', 0, h * 0.46, 0, Math.min(w, 2.6) * 0.56, 0.12, Math.min(w, 2.6) * 0.56, shade(c, 0.35));
    }
  };
  K.bell = function (b, o) {
    var r = o.r;
    b.add('bell', 0, 0.05 * r, 0, r * 1.9, r * 1.9, r * 1.9, '#f5b82e', { m: 'metal' }); b.add('torus', 0, -r * 0.78, 0, r * 2.05, r * 0.5, r * 2.05, '#d9941e', { m: 'metal' });
    b.add('sph', 0, -r * 0.95, 0, r * 0.5, r * 0.5, r * 0.5, '#8a5a10'); b.add('torus', 0, r * 1.02, 0, r * 0.5, r * 0.4, r * 0.5, '#8a5a10', { r: [HALF, 0, 0] });
  };
  K.bit = function (b, o) {
    var c = tone(o, 'bit', ['#ff8a5a', '#5ac8d8', '#f7e27a', '#ffffff', '#c58bff']), k = o.kind, w = o.w, h = o.h;
    if (k === 0) { b.add('cyl', 0, -h * 0.08, 0, w * 0.86, h * 0.84, w * 0.86, c); b.add('cyl', 0, h * 0.4, 0, w * 0.5, h * 0.2, w * 0.5, shade(c, -0.25)); b.add('cyl', 0, 0, 0, w * 0.9, h * 0.26, w * 0.9, '#ffffff'); }
    else if (k === 1) { b.add('cyl', 0, 0, 0, w * 0.96, h * 0.94, w * 0.96, c); b.add('cyl', 0, h * 0.4, 0, w * 1.02, h * 0.16, w * 1.02, shade(c, 0.3)); b.add('cyl', 0, -h * 0.4, 0, w * 1.02, h * 0.16, w * 1.02, shade(c, -0.2)); }
    else { b.add('sph', 0, 0, 0, o.r * 2, o.r * 2, o.r * 2, c); b.add('torus', 0, 0, 0, o.r * 2.04, o.r * 0.6, o.r * 2.04, '#ffffff'); }
  };
  K.you = function () {};
  /* the hero of half these films: beak to +x, one eye on you */
  L.duck = function (b, r, o) {
    o = o || {};
    var y = o.col || '#ffd52e';
    b.add('sph', -r * 0.12, -r * 0.3, 0, r * 1.9, r * 1.4, r * 1.6, y); b.add('sph', -r * 0.86, r * 0.02, 0, r * 0.8, r * 0.7, r * 0.8, y, { r: [0, 0, 0.6] });
    b.add('sph', r * 0.34, r * 0.5, 0, r * 1.1, r * 1.06, r * 1.04, y); b.add('sph', r * 0.92, r * 0.42, 0, r * 0.62, r * 0.26, r * 0.6, '#ff8a1e'); b.add('sph', r * 0.86, r * 0.3, 0, r * 0.46, r * 0.18, r * 0.5, '#e06a10');
    [1, -1].forEach(function (s) {
      b.add('sph', r * 0.56, r * 0.66, s * r * 0.42, r * 0.26, r * 0.32, r * 0.16, '#1b1b22'); b.add('sph', r * 0.62, r * 0.74, s * r * 0.49, r * 0.1, r * 0.1, r * 0.06, '#ffffff', { glow: 0.8 });
      b.add('sph', -r * 0.18, -r * 0.2, s * r * 0.72, r * 0.9, r * 0.62, r * 0.24, shade(y, -0.1));
    });
    if (o.crown) { b.add('cyl', r * 0.3, r * 1.08, 0, r * 0.62, r * 0.24, r * 0.62, o.crown); [0, 1, 2, 3, 4].forEach(function (i) { var a = i * PI * 0.4; b.add('cone', r * 0.3 + Math.cos(a) * r * 0.25, r * 1.3, Math.sin(a) * r * 0.25, r * 0.2, r * 0.3, r * 0.2, o.crown); }); }
  };

  /* how deep things are, front to back */
  function deep(b) {
    var d = b.data, w = b.r ? b.r * 2 : d.wd, h = b.r ? b.r * 2 : d.hh;
    if (b.mat === 'set') return 7;
    if (b.mat === 'mat') return 5.4;
    if (d.bit) return w;
    return PK.clamp(Math.min(w, h) * 1.15, 1.6, 3.6);
  }
  function kindOf(b) { return b.data.button ? 'button' : (b.data.bell ? 'bell' : (b.data.bit ? 'bit' : b.mat)); }
  /* the first skin that will have it */
  L.skinOf = function (S, b) {
    var sets = [S.sc.skins, S.map.skins, K], tag = b.tag || '', any = tag.replace(/\d+$/, '') + '*', kind = kindOf(b), i, s;
    for (i = 0; i < sets.length; i++) { s = sets[i]; if (!s) continue; if (tag && s[tag]) return s[tag]; if (tag && s[any]) return s[any]; if (i < 2 && s[kind] && !(tag && K[tag])) return s[kind]; }
    return K[kind] || K.foam;
  };
  L.optsOf = function (S, b, i) {
    var d = b.data;
    return { w: b.r ? b.r * 2 : d.wd, h: b.r ? b.r * 2 : d.hh, r: b.r, d: deep(b), id: b.tag || '', mat: b.mat, i: i, x: b.x, y: b.y, a: b.a, kind: d.kind, data: d, rng: PK.rng(S.map.id + '/' + S.si + '/' + b.id), paint: S.sc.paint || S.map.paint, S: S };
  };
  /* can it ever move, or break?  Then it is not scenery */
  L.fixed = function (b) { return b.type === 0 && !b.brk && !b.data.cell && !b.data.thin && !b.data.button && !b.data.bell && (b.mat === 'set' || b.mat === 'mat'); };

  // ================================================================== debris
  /* What flies off a thing that breaks, worked out from how long ago that was
     and nothing else: so when the film runs backwards, it all goes home. */
  L.burst = function (e, colours, o) {
    o = o || {};
    var b = e.b, w = b ? (b.r ? b.r * 2 : b.data.wd) : 2, h = b ? (b.r ? b.r * 2 : b.data.hh) : 2, n = Math.round(PK.clamp(w * h * (o.n || 1.1) + 5, 6, o.most || 26)), out = [], R = Math.random;
    var ca = b ? Math.cos(b.a) : 1, sa = b ? Math.sin(b.a) : 0, vx = b ? PK.clamp(b.vx, -20, 20) : 0, vy = b ? PK.clamp(b.vy, -20, 20) : 0;
    for (var i = 0; i < n; i++) {
      var lx = (R() - 0.5) * w, ly = (R() - 0.5) * h, a = R() * 6.28, out_ = (2 + R() * 8) * (o.power || 1), s = (0.26 + R() * 0.5) * (o.size || 1);
      out.push({ x: e.x + lx * ca - ly * sa, y: e.y + lx * sa + ly * ca, z: (R() - 0.5) * 2, vx: Math.cos(a) * out_ + vx * 0.5 + (e.push ? e.push[0] : 0), vy: Math.abs(Math.sin(a)) * out_ * 1.2 + 3 + vy * 0.3 + (e.push ? e.push[1] : 0), vz: (R() - 0.35) * out_ * 0.9,
                 rx: R() * 6, ry: R() * 6, rz: R() * 6, w: (R() - 0.5) * 18, s: [s, s * (o.flat || 0.4 + R() * 0.6), s * (0.7 + R() * 0.7)], c: PK.color.rgb(colours[i % colours.length]), life: 0.9 + R() * 0.8, kind: o.kind || 'box', a: o.a || 1, glow: o.glow || 0, st: o.st === undefined ? 1 : o.st });
    }
    return { t: e.t, bits: out, floor: o.floor === undefined ? 0.15 : o.floor, g: o.g === undefined ? 40 : o.g };
  };
  L.drawBurst = function (g, D, age, off) {
    for (var i = 0; i < D.bits.length; i++) {
      var q = D.bits[i];
      if (age > q.life) continue;
      var y = q.y + q.vy * age - D.g / 2 * age * age, u = age, k = Math.min(1, (q.life - age) / 0.3);
      if (y < D.floor && D.g > 0) { u = (q.vy + Math.sqrt(Math.max(0, q.vy * q.vy + 2 * D.g * (q.y - D.floor)))) / D.g; y = D.floor + q.s[1] * 0.3; }
      g.pushXf(q.kind, X.make(q.x + q.vx * u + off, y, q.z + q.vz * u, q.rx + q.w * u, q.ry, q.rz + q.w * 0.7 * u, q.s[0] * k, q.s[1] * k, q.s[2] * k), q.c, q.a, q.st, 0, q.glow);
    }
  };

  // =================================================================== marks
  /* red gaffer tape: aim here.  Gold for the star shot */
  L.mark = function (g, x, y, z, size, gold, k, off) {
    var c = gold ? '#ffd23a' : TAPE, s = size * (1 + 0.08 * k), w = size * 0.26;
    for (var i = -1; i < 2; i += 2) {
      g.shape('box', x + off, y, z - 0.04, w + 0.16, s + 0.16, 0.12, '#ffffff', { rz: i * 0.785 });
      g.shape('box', x + off, y, z + 0.04 + i * 0.012, w, s, 0.14, c, { rz: i * 0.785, glow: 0.35 + 0.4 * k });
    }
  };

  // =================================================================== sling
  /* prongs a little apart, near and far, so that it is a Y from the side */
  var FORK = L.FORK = [[1.0, 2.1], [-1.0, -2.1]];
  L.sling = function (b, o) {
    var y = o.y, wood = o.col || '#b06a34', dark = shade(wood, -0.28), hi = shade(wood, 0.16), i, h, n = Math.max(2, Math.round((y - 2.2) / 1.3));
    b.box(0, 0, 0, 4.2, 0.5, 5, dark, { st: 1 }); b.box(0, 0.5, 0, 3, 0.5, 3.6, wood, { st: 1 });
    for (i = 0; i < n; i++) { h = (y - 3.2) / n; b.box(0, 1 + i * h, 0, i % 2 ? 1.5 : 1.64, h - 0.05, i % 2 ? 1.5 : 1.64, i % 2 ? hi : wood, { st: 1 }); }
    b.box(0, y - 2.9, 0, 1.9, 0.7, 1.9, TAPE); b.box(0, y - 2.75, 0, 1.96, 0.16, 1.96, '#ffffff');
    FORK.forEach(function (f) {
      b.rod([0, y - 2.1, 0], [f[0] * 0.9, y - 0.3, f[1] * 0.9], 1.1, wood, { t: 'box', d: 1.1 });
      b.box(f[0], y - 0.5, f[1], 1.06, 2.5, 1.06, hi, { st: 1 }); b.box(f[0], y + 1.0, f[1], 1.2, 0.5, 1.2, TAPE); b.box(f[0], y + 2.0, f[1], 1.3, 0.5, 1.3, dark, { st: 1 });
    });
  };

  // ================================================================ wardrobe
  /* Eight stunts.  wear: hat (from the crown of the head), back (from the
     middle of the back), waist (from the belt), held (in the right fist).
     A film may dress its own: map.wear, the same four. */
  function lid(b, c) { b.add('cyl', 0, 0, 0, 2.5, 0.2, 2.5, c, { m: 'metal', r: [HALF, 0, 0] }); b.add('cyl', 0, 0, 0.12, 1.9, 0.14, 1.9, shade(c, 0.25), { m: 'metal', r: [HALF, 0, 0] }); b.add('sph', 0, 0, 0.36, 0.44, 0.44, 0.44, '#2c2f38'); }
  TT.STUNTS = {
    slam: { name: 'The Slam', say: 'Straight down, now', icon: 'down', of: 'sir_cardboard', wear: {
      hat: function (b) { b.add('hemi', 0, 0.02, 0, 1.86, 0.98, 1.8, '#aeb8c6', { m: 'metal' }); b.add('torus', 0, -0.36, 0, 2.02, 0.5, 1.96, '#8a95a5', { m: 'metal' }); [-0.42, 0, 0.42].forEach(function (x) { b.add('sph', x, 0.06, 0.78 - Math.abs(x) * 0.3, 0.17, 0.17, 0.1, '#3a4250'); b.add('sph', x * 0.7, 0.32, 0.58, 0.15, 0.15, 0.1, '#3a4250'); }); b.add('box', -1.1, -0.34, 0, 0.5, 0.18, 0.4, '#8a95a5'); b.add('box', 1.1, -0.34, 0, 0.5, 0.18, 0.4, '#8a95a5'); },
      back: function (b) { b.push(0, 0, -0.2, 0, PI, 0); lid(b, '#c3ccd8'); b.pop(); } } },
    glide: { name: 'The Glide', say: 'Hold to hang on the air', icon: 'up', of: 'house_missed', held: 'umbrella', wear: {
      hat: function (b) { b.add('cyl', 0, -0.12, 0, 2.1, 0.14, 1.9, '#26272e'); b.add('hemi', 0, 0.28, 0, 1.44, 0.8, 1.36, '#2e2f38'); b.add('cyl', 0, 0.02, 0, 1.5, 0.2, 1.42, '#c8b28a'); } } },
    drill: { name: 'The Drill', say: 'Horns down, through', icon: 'bolt', of: 'slice_action', wear: {
      hat: function (b) { b.add('cyl', 0, 0.16, 0, 1.4, 0.7, 1.36, '#ffffff'); b.add('sph', 0, 0.8, 0, 1.9, 1.0, 1.8, '#fbf7ee'); b.add('cyl', 0, 1.36, 0, 0.16, 0.6, 0.16, '#9aa3ae', { m: 'metal' }); b.add('egg', 0, 1.9, 0, 0.7, 0.9, 0.7, '#c9d0d8', { m: 'metal' }); } } },
    burst: { name: 'The Burst', say: 'A kick up the back', icon: 'spark', of: 'stuck_b7', wear: {
      hat: function (b) { b.add('cyl', 0, 0.06, 0, 1.9, 0.44, 1.84, '#35b86a', { m: 'metal' }); for (var i = 0; i < 10; i++) { var a = i * PI / 5; b.add('box', Math.cos(a) * 0.95, -0.1, Math.sin(a) * 0.92, 0.3, 0.3, 0.3, '#2a9455', { r: [0, -a, 0] }); } b.add('cyl', 0, 0.3, 0, 1.2, 0.08, 1.2, '#ffffff'); },
      back: function (b) { b.add('cyl', 0, 0, -0.5, 1.0, 2.0, 1.0, '#35d07f', { m: 'metal' }); b.add('cyl', 0, 0.96, -0.5, 0.86, 0.2, 0.86, '#d5dbe3', { m: 'metal' }); b.add('cyl', 0, -0.96, -0.5, 0.86, 0.2, 0.86, '#d5dbe3', { m: 'metal' }); b.add('cyl', 0, 0.05, -0.5, 1.03, 0.7, 1.03, '#ffffff'); b.add('cyl', 0, -1.2, -0.5, 0.36, 0.3, 0.36, '#5a6270'); } } },
    turn: { name: 'The Turn', say: 'No, I came to say...', icon: 'back', of: 'moustache', wear: {
      hat: function (b) { b.add('cyl', 0, -0.1, 0, 2.6, 0.12, 2.5, '#2a1a22'); b.add('cyl', 0, 0.2, 0, 1.5, 0.6, 1.42, '#341f2a'); b.add('cyl', 0, -0.02, 0, 1.56, 0.16, 1.48, '#d81e3b'); },
      back: function (b) { b.add('box', 0, 0.75, -0.12, 1.9, 0.34, 0.24, '#f4b63f'); b.add('box', 0, 0.1, -0.24, 2.1, 1.3, 0.16, '#d81e2e', { r: [0.12, 0, 0] }); b.add('box', 0, -1.1, -0.46, 2.4, 1.3, 0.16, '#b8152a', { r: [0.2, 0, 0] }); } } },
    bounce: { name: 'The Bounce', say: 'It makes that noise', icon: 'again', of: 'auntie_gravity', wear: {
      hat: function (b) { b.add('hemi', 0, 0, 0, 1.6, 0.6, 1.56, '#ff8fb8'); b.add('sph', 0, 0.42, 0, 0.44, 0.44, 0.44, '#ffffff'); },
      waist: function (b) { b.add('torus', 0, 0.9, 0, 2.9, 2.6, 2.2, '#ff6f9c'); b.add('torus', 0, 0.2, 0, 2.7, 1.8, 2.0, '#e84f80'); b.add('cone', 0, 0.5, 1.36, 0.7, 0.8, 0.6, '#c93a68', { r: [HALF, 0, 0] }); } } },
    statue: { name: 'The Statue', say: 'Stop. Then weigh double', icon: 'crown', of: 'mind_piano', bronze: '#b07a3a', wear: {
      hat: function (b) { b.add('hemi', 0, 0, -0.05, 1.7, 0.6, 1.66, '#7d5a34'); b.add('box', 0, -0.16, 0.82, 1.3, 0.14, 0.7, '#6a4a2a'); b.add('sph', 0, 0.3, 0, 0.26, 0.2, 0.26, '#5a3e22'); } } },
    leap: { name: 'The Leap', say: 'Once more, from mid-air', icon: 'up', of: 'digger_lake', wear: {
      hat: function (b) { b.add('hemi', 0, 0, 0, 1.76, 0.94, 1.76, '#ffc20e'); b.add('cyl', 0, -0.36, 0.1, 2.2, 0.14, 2.2, '#f0ae00'); b.add('box', 0, 0.2, 0, 0.36, 0.72, 1.84, '#ffd95a'); b.add('box', 0, 0.02, 0.92, 0.5, 0.36, 0.1, '#ffffff'); },
      waist: function (b) { for (var i = 0; i < 12; i++) { var a = i * PI / 6; b.add('tri', Math.cos(a) * 1.35, 0.2, Math.sin(a) * 1.2, 1.1, 1.3, 0.3, i % 2 ? '#ffb3d1' : '#ffd0e4', { r: [HALF * 0.86, HALF - a, 0] }); } b.add('cyl', 0, 0.3, 0, 2.1, 0.36, 1.3, '#ff8fbf'); } } }
  };
  TT.ORDER = ['slam', 'glide', 'drill', 'burst', 'turn', 'bounce', 'statue', 'leap'];
  L.umbrella = function (b, open) {
    b.rod([0, 0, 0], [0, 0, 3.6], 0.14, '#8a5a34'); b.add('torus', 0, -0.2, -0.3, 0.6, 0.3, 0.6, '#8a5a34', { r: [0, 0, HALF] });
    if (open) { for (var i = 0; i < 8; i++) { var a = i * PI / 4; b.add('tri', Math.cos(a) * 1.05, Math.sin(a) * 1.05, 3.1, 2.0, 2.3, 0.3, i % 2 ? '#2a2b33' : '#4a4c58', { r: [-0.34 * Math.sin(a), 0.34 * Math.cos(a), a + HALF] }); } b.add('cone', 0, 0, 3.7, 0.5, 0.6, 0.5, '#2a2b33', { r: [HALF, 0, 0] }); }
    else b.add('cone', 0, 0, 2.4, 0.7, 2.6, 0.7, '#2a2b33', { r: [HALF, 0, 0] });
  };

  // =================================================================== poses
  /* a.lag, a.lag2 trail behind the body's own movement (see Cast below) */
  var P = PK.POSES;
  function flutter(t, r, k) { return Math.sin(t * r) * k; }
  P.tt_pouch = function (p, t, a) {          // folded into the pouch, hanging on
    var k = a.pull || 0;
    p.y = -0.3; p.ll = p.rl = -1.75 - k * 0.2; p.llo = p.rlo = 0.12; p.la = p.ra = -1.15 - k * 0.25; p.lo = p.ro = 0.42; p.lean = 0.2 + k * 0.1; p.nod = -0.15 - k * 0.1; p.turn = a.toward * 0.4; p.sq = 1 - k * 0.06 + flutter(t, 31, 0.012 * k);
  };
  P.tt_super = function (p, t, a) {          // head first, arms ahead, looking where it is going -- and at us
    p.la = -PI + 0.2 + a.lag * 0.5 + flutter(t, 21, 0.05); p.ra = -PI + 0.2 - a.lag * 0.4 + flutter(t, 23, 0.05); p.lo = p.ro = 0.16; p.nod = -0.5; p.turn = a.toward * 0.85;
    p.ll = 0.1 + a.lag + flutter(t, 15, 0.16); p.rl = 0.1 + a.lag2 - flutter(t, 15, 0.16); p.llo = p.rlo = 0.08;
  };
  P.tt_flop = function (p, t, a) {           // nobody is steering
    var k = PK.clamp(a.flop, 0, 1);
    p.la = -1.1 - a.lag * 1.3 + flutter(t, 19, 1.1 * k); p.ra = -1.1 + a.lag2 * 1.3 + flutter(t, 17, -1.1 * k); p.lo = p.ro = 0.35 + 0.5 * k; p.ll = a.lag * 1.1 + flutter(t, 14, 0.8 * k); p.rl = -a.lag2 * 1.1 - flutter(t, 15, 0.8 * k); p.llo = p.rlo = 0.12 + 0.2 * k; p.nod = a.lag * 0.5;
  };
  P.tt_bomb = function (p, t) { p.ll = p.rl = -2.05; p.la = p.ra = -1.3; p.lo = p.ro = -0.1; p.lean = 0.6; p.nod = -0.3; p.y = 0.2; p.sq = 0.94 + flutter(t, 40, 0.01); };
  P.tt_stomp = function (p, t) { p.la = p.ra = -2.9; p.lo = p.ro = 0.25; p.ll = -0.5; p.rl = -0.3; p.nod = 0.35; p.lean = 0.1 + flutter(t, 40, 0.02); };
  P.tt_brolly = function (p, t, a) { p.ra = -2.95; p.ro = 0.05; p.la = -0.5 + flutter(t, 5, 0.3); p.lo = 0.6; p.ll = -0.3 + flutter(t, 4, 0.22); p.rl = 0.2 - flutter(t, 4, 0.22); p.nod = -0.15; p.turn = a.toward * 0.5; };
  P.tt_statue = function (p) { p.ra = -2.7; p.ro = 0.25; p.la = -0.5; p.lo = 0.75; p.ll = -0.35; p.rl = 0.25; p.nod = -0.2; p.twist = 0.3; };
  P.tt_thumb = function (p, t) { p.ra = -1.5 - 0.1 * Math.sin(t * 6); p.ro = 0.05; p.la = -0.2; p.lo = 0.7; p.llo = p.rlo = 0.25; p.nod = 0.35; };
  P.tt_feet = function (p, t) { p.ll = Math.sin(t * 9) * 0.5; p.rl = -Math.sin(t * 9) * 0.5; p.llo = p.rlo = 0.25; p.la = p.ra = -0.4; p.lo = p.ro = 0.8; };
  P.tt_tip = function (p, t, a) { var u = Math.sin(PK.clamp01((t % 2.4) / 0.9) * PI); p.ra = -2.5 * u; p.ro = -0.35 * u + 0.08; p.nod = 0.25 * u; p.la = 0.1; p.lo = 0.12; p.turn = a.toward * 0.3; };

  // ==================================================================== yous
  /* One of the yous: a puppet that takes its place, its turn and its mood
     from a frame of film. */
  function You(S, k) {
    var evil = k >= 5, d = S.look0;
    this.S = S; this.k = k; this.evil = evil; this.col = TT.TAKE[k % 5];
    this.a = new PK.Puppet(d, { seed: k * 1.7 });
    this.a.toward = 0; this.a.lag = 0; this.a.lag2 = 0; this.a.flop = 0; this.a.pull = 0;
    this.lag = new PK.Spring(0, 2.6, 0.3); this.lag2 = new PK.Spring(0, 2.1, 0.24);
    this.yaw = null; this.st = 0; this.tilt = null; this.stT = 0; this.rest = 0; this.flat = 0; this.whirl = 0; this.off = [0, 0]; this.offK = 0; this.age = 0; this.was = [0, 0]; this.size = 1;
    var me = this;
    // the whole body may spin about its own length, or be as flat as paper
    this.a.solve = function () {
      PK.Puppet.prototype.solve.call(this);
      if (!me.whirl && me.flat < 0.01) return this;
      var m = this.root, k2 = this.scale, up = PK.v3.norm([m[1], m[5], m[9]]), c = X.point(m, 0, this.pivot, 0), T, n;
      if (me.whirl) T = X.mul(X.mul(X.make(c[0], c[1], c[2]), X.axis(up[0], up[1], up[2], me.whirl)), X.make(-c[0], -c[1], -c[2]));
      else { var q = PK.lerp(1, 0.07, me.flat), low = this.pos[1] + 0.12; T = X.mul(X.mul(X.make(c[0], low, c[2]), X.make(0, 0, 0, 0, 0, 0, 1 + 0.35 * me.flat, q, 1 + 0.35 * me.flat)), X.make(-c[0], -low, -c[2])); }
      for (n in this.M) this.M[n] = X.mul(T, this.M[n]);
      void k2;
      return this;
    };
  }
  You.prototype.face = function (name, sec) { this.a.face(name, sec); };
  /* x, y, turn, state, extra, size -- straight from a frame; dt how long it is
     since the last one, in the picture's own time */
  You.prototype.pose = function (x, y, a, st, ex, size, dt, S) {
    var p = this.a, E = TT.EX, T = TT.ST, vx = 0, vy = 0;
    this.size = size;
    if (!this.st) { this.was = [x, y]; this.yaw = null; this.tilt = null; }
    if (dt > 0) { vx = PK.clamp((x - this.was[0]) / dt, -80, 80); vy = PK.clamp((y - this.was[1]) / dt, -80, 80); }
    this.was = [x, y];
    if (st !== this.st) { this.stT = 0; this.rest = 0; } else this.stT += Math.abs(dt);
    this.st = st;
    var sp = Math.sqrt(vx * vx + vy * vy), upright = (ex & (E.glide | E.slam | E.statue)) || st === T.stuck || st === T.sit || st === T.hang;
    // which way it faces: along its flight, and it does not change its mind lightly
    var way = this.way || (S.film && S.film.sling.dir || 1) * (this.evil ? -1 : 1);
    if (this.yaw === null) way = Math.abs(a) > 0.02 ? (a < 0 ? 1 : -1) : way;
    else if (st === T.fly && Math.abs(vx) > 9) way = vx > 0 ? 1 : -1;
    this.way = way;
    var side = st === T.stuck || st === T.sit ? 0.5 : 1.08, goal = way * side;
    this.yaw = this.yaw === null ? goal : PK.approach(this.yaw, goal, 13, Math.abs(dt));
    p.toward = -this.yaw;
    // how it leans: the film's own turn, unless the pose stands up by itself
    var tilt = upright ? 0 : a;
    this.tilt = this.tilt === null || (!upright && Math.abs(PK.wrapAngle(tilt - this.tilt)) < 0.7) ? tilt : PK.approachAngle(this.tilt, tilt, 22, Math.abs(dt));
    var lean = -this.tilt;
    p.pitch = lean * Math.sin(this.yaw) / Math.max(0.3, Math.abs(Math.sin(this.yaw))) * (Math.abs(Math.sin(this.yaw)) > 0.3 ? 1 : 0); p.roll = Math.abs(Math.sin(this.yaw)) > 0.3 ? 0 : -lean;
    // arms and legs come along afterwards
    this.lag.target = PK.clamp(-vy * 0.012 * way, -0.8, 0.8); this.lag2.target = PK.clamp(-vy * 0.010 * way, -0.8, 0.8);
    this.lag.update(Math.abs(dt)); this.lag2.update(Math.abs(dt)); p.lag = this.lag.v; p.lag2 = this.lag2.v;
    p.flop = PK.approach(p.flop, st === T.down ? PK.clamp01((sp - 3) / 16) : 0, 9, Math.abs(dt));
    this.whirl = ex & E.drill ? this.whirl + dt * 26 : 0;
    this.flat = PK.approach(this.flat, st === T.flat ? 1 : 0, 26, Math.abs(dt));
    var pose = 'tt_super';
    if (st === T.fly) pose = ex & E.slam ? (S.stunt === 'slam' && S.map.bomb ? 'tt_bomb' : 'tt_stomp') : ex & E.glide ? 'tt_brolly' : ex & E.boing ? 'jump' : ex & E.egg ? 'lift' : 'tt_super';
    else if (st === T.stuck) pose = this.stT < 0.35 ? 'land' : 'tt_tip';
    else if (st === T.sit) pose = 'sit';
    else if (st === T.hang) pose = 'hang';
    else if (st === T.flat) pose = 'tt_flop';
    else if (ex & E.statue) pose = 'tt_statue';
    else {
      if (sp < 1.6) this.rest += Math.abs(dt); else this.rest = 0;
      pose = 'tt_flop';
      if (this.rest > 0.25) { var up = Math.cos(a), lying = Math.sin(a) * way; pose = up > 0.75 ? 'bow' : up < -0.6 ? 'tt_feet' : lying > 0 ? 'tt_thumb' : 'tt_flop'; }
    }
    p.to(pose, st === T.fly ? 0.08 : 0.14);
    p.scale = size;
    this.offK = Math.max(0, this.offK - Math.abs(dt) / 0.09);
    var k = this.offK * this.offK;
    p.pos[0] = x + this.off[0] * k + S.off; p.pos[1] = y - p.pivot * size + this.off[1] * k; p.pos[2] = this.z || 0; p.yaw = this.yaw;
    p.update(Math.abs(dt));
    this.vx = vx; this.vy = vy; this.x = x; this.y = y;
  };
  /* sitting in the pouch at (x, y), pulled by k, about to go off at angle a */
  You.prototype.sit = function (x, y, k, a, dt, S, size) {
    var p = this.a, way = Math.cos(a) * (S.film.sling.dir || 1) * (this.evil ? -1 : 1) >= -0.02 ? 1 : -1;
    this.st = 0; this.whirl = 0; this.flat = 0; this.way = null; this.offK = 0;
    this.yaw = this.yaw === null ? way * 0.95 : PK.approach(this.yaw, way * 0.95, 12, dt); p.toward = -this.yaw;
    p.pull = PK.approach(p.pull, k, 18, dt); p.to('tt_pouch', 0.12);
    var lean = PK.clamp((PI / 2 - Math.abs(PK.wrapAngle(a - PI / 2)) - 0.9) * 0.5, -0.5, 0.35) * k;
    p.pitch = PK.approach(p.pitch, -0.1 - lean * 0.6, 12, dt); p.roll = 0; p.scale = size || 1; this.size = p.scale;
    p.pos[0] = x + S.off; p.pos[1] = y - p.pivot * p.scale; p.pos[2] = 0; p.yaw = this.yaw;
    p.update(dt);
  };
  You.prototype.draw = function (g, S, far) {
    var p = this.a, W = this.evil ? S.wearEvil : S.wear, M;
    p.draw(g, far ? { far: 1, plain: 1 } : { plain: 1 });
    M = p.M;
    var o = { flash: p.flash, a: p.alpha };
    if (W.hat) g.stampXf(W.hat, X.mul(M.head, HAT), o);
    if (W.back) g.stampXf(W.back, X.mul(M.torso, BACK), o);
    if (W.waist) g.stampXf(W.waist, M.torso, o);
    if (W.brolly) {
      var open = p.state === 'tt_brolly', hm = X.mul(X.mul(M.armR, X.make(0, -p.b.armLen, 0)), X.make(0, 0, 0, HALF, 0, 0));
      g.stampXf(open ? W.brollyOpen : W.brolly, hm, o);
    }
  };
  var HAT = X.make(0, 1.34, 0.02), BACK = X.make(0, 1.05, -0.56);
  TT.You = You;

  /* the clothes, made ready to stamp */
  L.wardrobe = function (g, wear, held) {
    var W = {};
    ['hat', 'back', 'waist'].forEach(function (k) { if (wear && wear[k]) { var b = PK.kit(3); wear[k](b); W[k] = g.prefab(b.parts); } });
    if (held === 'umbrella') { var u = PK.kit(3); L.umbrella(u, false); W.brolly = g.prefab(u.parts); u = PK.kit(3); L.umbrella(u, true); W.brollyOpen = g.prefab(u.parts); }
    return W;
  };
  /* you, without your own hat and backpack: the costume goes there */
  L.bareheaded = function (desc) {
    var d = {}, k;
    desc = desc || PK.standIn();
    for (k in desc) d[k] = desc[k];
    d.items = {};
    for (k in desc.items || {}) if (k !== 'hat' && k !== 'back') d.items[k] = desc.items[k];
    d.pet = null; d.updated_at = (desc.updated_at || 1) + '/tt';
    return d;
  };
})(typeof window !== 'undefined' ? window : globalThis);
