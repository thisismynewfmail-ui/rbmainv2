/* The Sky Whales (the place: app/game/maps/events/sky_sprint/skywhales.py; its
   machines and its twist: app/game/worlds/area_rules/sky_sprint/skywhales.py).

   Everything that moves about the pod, drawn from the clock, in the order it is
   below:

   the machines   the mill's sails; the sheep Mumble counts; the Diver's tail; the
                  Old One's spine; the song's rings -- and how the calves, the
                  blowholes and the jet stream look
   the whales     tails that beat, fins that row, eyes that find you and blink, the
                  cloud they push aside; the ghost that comes and goes round Old
                  Bones, his light, the Old One's heart; the pod in the distance
                  (one of them just married) and the one that jumps
   the sky        its colours, which change with how high you are, from gold to
                  stars; the sea of cloud streaming by, cumulus, wisps, rays, gulls,
                  the notes of the song
   the places     everything in the village, the lighthouse, the quilt, the bones, the
                  storm, his mouth, Mr. Pocket's and the wood
   the people     mannequins, about their business

   then the painters of its pictures and patterns, its sounds, its arrival scene and
   its world-page picture.  Whales, like every animal here, are made of boxes. */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2, PI = Math.PI;
  var Rigs = global.Rigs, SM = global.SkyMachines, GA = global.GameAudio;
  var WHITE = '#fff6e8', INK = '#22222c', BRASS = '#e6b044', PLANK = '#b97c45', PLANK_D = '#8a5830', IRON = '#4a4e5a';
  var BELLY = '#ffe4c2', BELLY_D = '#f6c79a', WARM = '#ffe08a', RED = '#dc4634', CLOUD = '#fff4ea';
  var QUILT = ['#e85a5a', '#f8c03a', '#4aa8d8', '#f6f0e0', '#6cc06c', '#f08cb4', '#7a68c8', '#ff9a4a'];

  function lerp(a, b, k) { return a + (b - a) * k; }
  function clamp(v, a, b) { return v < a ? a : (v > b ? b : v); }
  function smooth(k) { k = clamp(k, 0, 1); return k * k * (3 - 2 * k); }
  function mod(a, n) { return ((a % n) + n) % n; }
  var parsed = {};
  function parse(c) {
    var v = parsed[c];
    if (!v) { var n = parseInt(c.slice(1), 16); v = parsed[c] = [(n >> 16) & 255, (n >> 8) & 255, n & 255]; }
    return v;
  }
  function mixed(a, b, k) {
    var x = parse(a), y = parse(b);
    return '#' + ((1 << 24) | (Math.round(lerp(x[0], y[0], k)) << 16) | (Math.round(lerp(x[1], y[1], k)) << 8) |
      Math.round(lerp(x[2], y[2], k))).toString(16).slice(1);
  }
  var shades = {};
  function shade(c, k) {
    var key = c + k;
    return shades[key] || (shades[key] = mixed(c, k < 0 ? '#000000' : '#ffffff', Math.abs(k)));
  }
  /* How far into the song they are: 0 silent, 1 in full voice. */
  var voice = { on: false, at: -99, k: 0 };
  function singing(ctx) {
    var tw = ctx && ctx.twist ? ctx.twist() : null, on = !!(tw && tw.on), now = Rigs ? Rigs.clock() : 0;
    if (on !== voice.on) { voice.on = on; voice.at = now; }
    var f = smooth((now - voice.at) / 1.6);
    return (voice.k = on ? f : (voice.at < 0 ? 0 : 1 - f));
  }

  if (Rigs) {
  var frame = Rigs.frame, child = Rigs.child, hash = Rigs.hash, point = Rigs.point;

  function near(ctx, at, reach, dy) {
    var best = null, bd = reach, list = ctx && ctx.players ? ctx.players() : [];
    for (var i = 0; i < list.length; i++) {
      var q = list[i].pos;
      if (!q) continue;
      var d = Math.hypot(q[0] - at[0], q[2] - at[2]);
      if (d < bd && Math.abs(q[1] - at[1]) < (dy || 14)) { bd = d; best = list[i]; }
    }
    return best;
  }
  function away(pen, at) { return pen.eye ? Math.hypot(at[0] - pen.eye[0], at[1] - pen.eye[1], at[2] - pen.eye[2]) : 0; }
  /* A box straight into the batch: square to the world, no turning, lit a little from
     inside -- a cloud, a star, a drop.  What there are hundreds of a frame. */
  function soft(pen, kind, x, y, z, sx, sy, sz, colour, alpha, glow, material) {
    pen.r.pushRaw(kind, x, y, z, 0, 0, 0, sx, sy, sz, Rigs.rgb(colour), alpha === undefined ? 1 : alpha, 0, material || 0, glow || 0, null, false);
    pen.count++;
  }

  // =================================================== a whale, swimming
  /* A small whale in ``f``, its back level at the frame's y and its nose along +z: about
     24 long.  ``o``: skin, dark, light, under; beat (its tail's time); sing 0..1; nod. */
  function whale(pen, f, o) {
    var k = o.skin, d = o.dark, l = o.light, u = o.under || BELLY, t = o.beat || 0, fine = o.fine !== false;
    var wag = Math.sin(t * 2.1) * (o.stroke === undefined ? 0.16 : o.stroke);
    pen.part(f, 'box', [0, -2.6, 0], [7.4, 5.2, 7.2], k, { st: 1 });
    pen.part(f, 'box', [0, -2.4, 6.5], [6.4, 4.8, 6.4], k, { st: 1 });
    pen.part(f, 'box', [0, -2.1, -6.5], [6.4, 4.2, 6.4], k, { st: 1 });
    pen.part(f, 'box', [0, -0.7, 10.8], [5.4, 1.5, 2.4], k);                       // the upper jaw
    var jaw = child(f, [0, -3.3, 6.6], (o.sing || 0) * 0.3, 0, 0);
    pen.part(jaw, 'box', [0, -0.9, 2.9], [5.7, 2.5, 5.8], u);
    pen.part(f, 'box', [0, -5.4, 0.4], [6.2, 1.5, 8.2], u);
    pen.part(f, 'box', [0, -4.7, -6.0], [5.0, 1.2, 5.4], u);
    if (fine) {
      for (var g = -2; g <= 2; g++) {                                              // the pleats of its throat
        pen.part(jaw, 'box', [g * 1.15, -2.2, 2.6], [0.24, 0.2, 5.6], BELLY_D);
        pen.part(f, 'box', [g * 1.2, -6.2, 0.4], [0.24, 0.2, 8.0], BELLY_D);
      }
      for (var s0 = -1; s0 <= 1; s0 += 2) {
        pen.part(f, 'box', [s0 * 3.24, -1.7, 8.4], [0.14, 0.26, 4.6], d);           // the line of its mouth
        pen.part(f, 'box', [s0 * 3.76, -0.8, -1.4], [0.12, 1.6, 2.2], l);
        pen.part(f, 'box', [s0 * 3.26, -1.0, -7.4], [0.12, 1.2, 1.6], l);
      }
      pen.part(f, 'box', [0, 0.09, 4.2], [1.5, 0.18, 0.4], d);                      // the blowhole
      pen.part(f, 'box', [0, 0.09, 5.2], [1.5, 0.18, 0.4], d);
    }
    var blink = mod(t * 0.23 + (o.seed || 0) * 0.37, 1) > 0.965 ? 0.1 : 1;
    for (var s = -1; s <= 1; s += 2) {
      pen.part(f, 'box', [s * 3.24, -2.7, 5.4], [0.2, 1.3, 1.5], l);
      pen.part(f, 'box', [s * 3.36, -2.7, 5.4], [0.16, 0.9 * blink, 1.0], '#fffdf4');
      if (blink === 1) pen.part(f, 'box', [s * 3.46, -2.7, 5.6], [0.12, 0.7, 0.5], INK);
      var fin = child(f, [s * 3.5, -4.0, 2.4], 0.1, s * 0.5, s * (-0.35 + Math.sin(t * 1.3 + s) * 0.28));
      pen.part(fin, 'box', [s * 2.2, 0, -0.5], [4.6, 0.7, 2.5], d);
      pen.part(fin, 'box', [s * 5.0, 0, -1.2], [2.0, 0.5, 1.7], u);
    }
    // the tail, bending from its root to its flukes
    var a = child(f, [0, -1.9, -9.6], wag * 0.6, 0, 0);
    pen.part(a, 'box', [0, 0, -1.7], [4.3, 3.2, 3.6], k);
    var b = child(a, [0, 0, -3.4], wag, 0, 0);
    pen.part(b, 'box', [0, 0, -1.4], [2.8, 2.1, 3.0], k);
    pen.part(a, 'box', [0, 1.9, -0.6], [0.8, 1.4, 1.8], d);
    var c = child(b, [0, 0, -2.8], wag * 1.5, 0, 0);
    pen.part(c, 'box', [0, 0, -0.6], [3.4, 0.9, 2.0], d);
    for (var e = -1; e <= 1; e += 2) {
      pen.part(child(c, [e * 1.5, 0, -0.8], 0, e * 0.42, 0), 'box', [e * 1.9, 0, 0], [4.2, 0.7, 2.4], d);
      pen.part(child(c, [e * 4.6, 0, -2.4], 0, e * 0.75, 0), 'box', [e * 0.9, 0, 0], [2.4, 0.5, 1.7], l);
    }
    return { tail: c, head: jaw };
  }

  /* The breath of a whale at p: two plumes leaning apart, ``k`` 0..1 how hard, ``h`` high. */
  function breath(pen, p, k, h, r, t, seed, tint) {
    if (k <= 0) return;
    for (var i = 0; i < 16; i++) {
      var u = mod(t * 1.5 + i / 16, 1), side = i % 2 ? 1 : -1, y = h * k * (u * 1.9 - u * u * 0.9);
      var out = r * (0.35 + u * u * 1.5), sz = r * (0.55 + u * 0.95), a = i * 2.4 + (seed || 0);
      soft(pen, 'rbox', p[0] + Math.cos(a) * out * 0.5, p[1] + y, p[2] + side * out * 0.8 + Math.sin(a) * out * 0.4, sz, sz, sz,
           tint || '#ffffff', 0.62 * (1 - u * u) * Math.min(1, k * 2), 0.55);
    }
  }

  // ============================================================ the machines
  var HATS = [
    function (pen, f) {                                                            // a scarf and a satchel
      pen.part(f, 'box', [0, -2.5, 3.6], [7.7, 5.5, 0.9], RED);
      pen.part(f, 'box', [3.95, -3.2, 2.9], [0.4, 2.6, 0.8], RED);
      pen.part(f, 'box', [-4.1, -2.6, -1.2], [0.9, 2.4, 3.0], '#a8683a');
      pen.part(f, 'box', [-4.58, -2.0, -1.2], [0.12, 1.2, 3.1], '#c8864a');
    },
    function (pen, f) {                                                            // a sou'wester
      pen.part(f, 'box', [0, 0.35, 10.8], [4.2, 0.5, 2.8], '#ffd23a');
      pen.part(f, 'box', [0, 1.1, 10.6], [2.6, 1.2, 2.0], '#ffd23a');
      pen.part(f, 'box', [0, -2.5, 3.6], [7.6, 5.4, 0.5], '#ffd23a');
    },
    function (pen, f, t) {                                                         // a bow, and a balloon
      for (var s = -1; s <= 1; s += 2) pen.part(f, 'box', [s * 1.2, 0.5, 10.6], [1.7, 1.3, 0.6], '#f08cb4', { rz: s * 0.25 });
      pen.part(f, 'box', [0, 0.5, 10.6], [0.8, 0.8, 0.8], '#e85a8a');
      var top = point(f, [-3.0 + Math.sin(t) * 0.7, 9.4, -4.4]);
      pen.rod(point(f, [-3.4, -0.2, -4.6]), top, 0.08, WHITE);
      pen.part(frame(top, t * 0.4, 1), 'balloon', [0, 1.4, 0], [2.6, 3.2, 2.6], '#ff7a6a');
    },
    function (pen, f) {                                                            // goggles pushed up
      pen.part(f, 'box', [0, 0.35, 11.0], [5.0, 0.6, 0.5], '#3a3a48');
      for (var s = -1; s <= 1; s += 2) pen.part(f, 'box', [s * 1.3, 0.65, 11.1], [1.9, 1.2, 0.7], '#8ae8ff', { m: 'glass', a: 0.8 });
      pen.part(f, 'box', [0, -2.5, 3.6], [7.6, 5.4, 0.6], '#3a3a48');
    },
    function (pen, f) {                                                            // a garland
      for (var i = 0; i < 9; i++) {
        var x = -3.6 + i * 0.9;
        pen.part(f, 'box', [x, -0.3 - Math.abs(i - 4) * 0.02, 9.86], [0.75, 0.75, 0.4], ['#ff9ab8', '#fff6e8', '#ffd23a'][i % 3]);
      }
      pen.part(f, 'box', [0, -2.5, 3.6], [7.6, 5.4, 0.4], '#6cc06c');
    },
    function (pen, f, t) {                                                         // a kite on its tail
      var k = point(f, [Math.sin(t * 0.8) * 3, 9 + Math.sin(t * 1.3), -20]);
      pen.rod(point(f, [0, -1.2, -13]), k, 0.07, WHITE);
      pen.part(child(frame(k, t * 0.2, 1), [0, 0, 0], 0.4, 0, PI / 4), 'box', [0, 0, 0], [2.8, 2.8, 0.12], '#f8c03a');
      for (var i = 1; i < 5; i++) pen.part(frame([k[0] + Math.sin(t * 3 + i) * 0.4, k[1] - 1.4 - i, k[2]], t + i, 1), 'box', [0, 0, 0], [0.8, 0.3, 0.1], QUILT[i]);
    }
  ];

  if (SM) {
    /* The calves.  What you stand on is level; under it they swim. */
    SM.look('skywhales_calf', {
      draw: function (pen, m, t, ctx) {
        var c = m.s.c, sing = singing(ctx), wall = Rigs.clock();
        for (var k = 0; k < m.bodies; k++) {
          var f = SM.frame(m, k, t);
          if (!f) continue;
          var far = away(pen, f.p);
          // nose down as it dives, once there is nobody to stand on it
          var low = m.s.low, sink = low === undefined ? 0 : smooth((low - 1 - f.p[1]) / 5);
          if (sink > 0) {
            var a = SM.pose(m, k, t - 0.15), b = SM.pose(m, k, t + 0.15);
            f = child(f, [0, 0, 0], clamp(-(b[1] - a[1]) / 4.2, -0.9, 0.9) * sink, 0, 0);
          }
          var seed = k + (m.s.who || 0);
          whale(pen, f, { skin: c[0], dark: c[1], light: c[2], under: c[3], beat: wall + seed * 1.7, sing: sing, seed: seed, fine: far < 170 });
          if (far < 170) HATS[seed % HATS.length](pen, f, wall + seed);
          // a puff now and then, more when they sing
          var u = mod(wall * 0.19 + seed * 0.31, 1);
          if (u < 0.12 + sing * 0.2) breath(pen, point(f, [0, 0.2, 4.7]), 1 - u * 5, 5, 0.8, wall, seed);
        }
      },
      heard: function (m, e, msg, ctx) {
        if (e === 'ride' && msg.me) { SM.play(ctx, 'ss_skywhales_calf', SM.where(ctx, msg), 0.7); return true; }
      }
    });

    /* A blowhole blowing: mist gathering as it draws breath, then the plume, with whoever
       is in it on top.  ``s`` its size, ``big`` the Old One's. */
    SM.look('skywhales_spout', {
      draw: function (pen, m, t, ctx) {
        var def = SM.KINDS.spout, p = def.foot(m, t), s = m.s.s || 1, r = m.s.r, rise = SM.p(m, 'rise');
        var x = SM.phase(t, m.s.period, m.s.ph), on = SM.p(m, 'on_for'), wall = Rigs.clock(), f = frame(p, 0, 1), i, u, a;
        pen.part(f, 'box', [0, 0.1, 0], [r * 1.5, 0.24, r * 0.5], '#1c1a2a');
        for (var e = -1; e <= 1; e += 2) {
          var gape = x < on ? 0.5 : 0.1;
          pen.part(f, 'box', [0, 0.35, e * r * (0.42 + gape * 0.3)], [r * 1.8, 0.7, r * 0.42], m.s.big ? '#ffb4b4' : '#b8a8e0');
        }
        if (x < on) {
          var k = Math.min(1, x / on * 7) * (x > on * 0.84 ? (on - x) / (on * 0.16) : 1), h = Math.max(0.8, rise * k);
          pen.part(f, 'cyl', [0, h / 2, 0], [r * 1.5, h, r * 1.5], '#dff6ff', { m: 'glass', a: 0.34 });
          pen.part(f, 'cyl', [0, h / 2, 0], [r * 0.8, h, r * 0.8], '#ffffff', { a: 0.5 });
          var n = m.s.big ? 40 : 26;
          for (i = 0; i < n; i++) {
            u = mod(wall * (1.5 + hash(i) * 0.7) + hash(i * 3.1), 1);
            a = i * 2.4 + wall * 1.4;
            var rr = r * (0.35 + 0.5 * hash(i * 1.7)), sz = s * (0.8 + hash(i * 5.3) * 1.1) * (0.7 + u * 0.6);
            soft(pen, 'rbox', p[0] + Math.cos(a) * rr, p[1] + u * h, p[2] + Math.sin(a) * rr, sz, sz, sz, '#ffffff', 0.75, 0.5);
          }
          for (i = 0; i < 14; i++) {                                               // the head of it, spreading
            a = i * 2.4 + wall * 0.7;
            u = mod(wall * 1.1 + i / 14, 1);
            var o = r * (0.5 + u * 2.1), g = s * (1.5 + u * 1.1);
            soft(pen, 'rbox', p[0] + Math.cos(a) * o, p[1] + h + 0.6 - u * u * 4.4, p[2] + Math.sin(a) * o, g, g * 0.8, g, i % 4 ? '#ffffff' : '#dff2ff', 0.7 * (1 - u), 0.5);
          }
          if (m.s.big) {
            for (i = 0; i < 21; i++) {                                             // and a rainbow in his
              u = mod(wall * 0.8 + hash(i * 9.1), 1); a = i * 2.4;
              soft(pen, 'box', p[0] + Math.cos(a) * r * 1.3, p[1] + u * h, p[2] + Math.sin(a) * r * 1.3, 0.5, 0.5, 0.5, QUILT[i % 8], 0.9 * (1 - u), 1);
            }
          }
        } else {
          var soon = clamp(1 - (1 - x) * m.s.period / 1.3, 0, 1);
          for (i = 0; i < 9; i++) {
            u = mod(wall * (0.4 + soon * 1.8) + i / 9, 1); a = i * 2.51 + wall;
            var y0 = soon > 0 ? (1 - u) * 5 * soon : u * 1.6, w0 = soon > 0 ? r * (0.3 + (1 - u) * 1.7) : r * 0.5;
            soft(pen, 'rbox', p[0] + Math.cos(a) * w0, p[1] + 0.4 + y0, p[2] + Math.sin(a) * w0, 0.5 + soon * 0.6, 0.5 + soon * 0.6, 0.5 + soon * 0.6,
                 '#ffffff', 0.25 + soon * 0.5, 0.5);
          }
          if (soon > 0) pen.part(f, 'cyl', [0, 0.12, 0], [r * 2.1, 0.12, r * 2.1], '#8af0ff', { m: 'neon', a: soon * 0.8 });
        }
        var blow = Math.floor((t + (m.s.ph || 0)) / m.s.period);
        if (x < on && m.st.blow !== blow) { m.st.blow = blow; SM.play(ctx, m.s.big ? 'ss_skywhales_blow' : 'ss_skywhales_snore', p, m.s.big ? 1 : 0.7); }
      }
    });

    /* The jet stream: the wind made visible, and what it has picked up. */
    SM.look('skywhales_jet', {
      draw: function (pen, m, t, ctx) {
        var s = m.s, L = s.cum[s.cum.length - 1], v = SM.p(m, 'v'), wall = Rigs.clock(), i, q, n, f;
        function at(d) {
          var a = SM.along(s.pts, s.cum, d), b = SM.along(s.pts, s.cum, Math.min(L, d + 1.5)), c = SM.along(s.pts, s.cum, Math.max(0, d - 1.5));
          var dx = b[0] - c[0], dy = b[1] - c[1], dz = b[2] - c[2];
          return child(frame(a, Math.atan2(dx, dz), 1), [0, 0, 0], -Math.atan2(dy, Math.hypot(dx, dz)), 0, 0);
        }
        for (i = 0; i < 74; i++) {                                                 // streaks
          q = mod(wall * v * (0.9 + 0.5 * hash(i)) + hash(i * 3.3) * L, L);
          f = at(q);
          var th = hash(i * 5.7) * TAU + q * 0.05, rr = s.r * (0.5 + 0.6 * hash(i * 2.1)), edge = Math.min(1, Math.min(q, L - q) / 14);
          pen.part(f, 'box', [Math.cos(th) * rr, Math.sin(th) * rr, 0], [0.16, 0.16, 5 + hash(i) * 5], i % 4 ? '#ffffff' : '#a8e8ff', { a: 0.5 * edge, m: 'neon' });
        }
        for (i = 0; i < 30; i++) {                                                 // ribbons winding round it
          q = mod(i / 30 * L + wall * v * 0.55, L);
          f = at(q);
          for (n = 0; n < 2; n++) {
            var w = q * 0.16 + n * PI - wall * 1.2;
            pen.part(f, 'rbox', [Math.cos(w) * (s.r + 0.7), Math.sin(w) * (s.r + 0.7), 0], [1.1, 1.1, 4.2], '#f4fbff', { a: 0.4, rz: w });
          }
        }
        var lost = ['umbrella', 'hat', 'leaf', 'letter', 'leaf', 'sock', 'letter', 'leaf'];
        for (i = 0; i < lost.length; i++) {                                         // and lost property
          q = mod(wall * v * 0.8 + i / lost.length * L, L);
          f = child(at(q), [Math.sin(wall + i) * 2.4, Math.cos(wall * 0.8 + i * 2) * 2.4, 0], wall * 2 + i, wall * 1.3 + i, 0);
          if (lost[i] === 'umbrella') {
            pen.part(f, 'box', [0, 0, 0], [0.16, 3.4, 0.16], INK);
            pen.part(f, 'box', [0, 1.5, 0], [3.0, 0.4, 3.0], RED); pen.part(f, 'box', [0, 1.9, 0], [1.7, 0.4, 1.7], RED);
          } else if (lost[i] === 'hat') {
            pen.part(f, 'box', [0, 0, 0], [2.0, 0.2, 2.0], '#3a2a4a'); pen.part(f, 'box', [0, 0.6, 0], [1.2, 1.0, 1.2], '#3a2a4a');
          } else if (lost[i] === 'letter') {
            pen.part(f, 'box', [0, 0, 0], [1.3, 0.06, 0.9], WHITE); pen.part(f, 'box', [0.3, 0.05, 0.2], [0.3, 0.04, 0.3], RED);
          } else if (lost[i] === 'sock') {
            pen.part(f, 'box', [0, 0, 0], [0.6, 1.5, 0.3], '#6cc06c'); pen.part(f, 'box', [0.4, -0.6, 0], [1.0, 0.5, 0.3], '#fff6e8');
          } else pen.part(f, 'box', [0, 0, 0], [0.9, 0.08, 0.6], ['#7ac05a', '#f4a0c0', '#ffb84a'][i % 3]);
        }
      },
      heard: function (m, e, msg, ctx) {
        if (e === 'swept') { SM.play(ctx, 'ss_skywhales_jet', SM.where(ctx, msg), msg.me ? 1 : 0.5); return true; }
      }
    });

    // --------------------------------------------- the mill's sails
    SM.register('skywhales_sails', {
      clock: 'hammer',
      HEIGHTS: [0.5, 2.7, 4.9],
      struck: function (m, pos, t) {
        var s = m.s, p = s.p;
        if (Math.abs(pos[0] - p[0]) > s.th / 2 + 1.2) return null;
        for (var j = 0; j < s.arms; j++) {
          var a = s.speed * (t + (s.ph || 0)) + j * TAU / s.arms, c = Math.cos(a), n = Math.sin(a);
          for (var i = 0; i < 3; i++) {
            var dz = pos[2] - p[2], dy = pos[1] + this.HEIGHTS[i] - p[1], out = dz * c + dy * n;
            if (s.r0 < out && out < s.r && Math.abs(dy * c - dz * n) < s.w / 2 + 0.8) return n > 0 ? -1 : 1;
          }
        }
        return null;
      },
      touch: function (m, body, t) {
        var way = this.struck(m, body.pos, t);
        return way === null ? null : { knock: [0, way, 22, 15], e: 'swatted' };
      },
      draw: function (pen, m, t, ctx) {
        var s = m.s, f = frame(s.p, 0, 1);
        pen.part(f, 'box', [-0.2, 0, 0], [1.6, 2.4, 2.4], PLANK_D);
        pen.part(f, 'box', [-1.2, 0, 0], [0.6, 1.3, 1.3], BRASS, { m: 'metal' });
        for (var j = 0; j < s.arms; j++) {
          var g = child(f, [0, 0, 0], -(s.speed * (t + (s.ph || 0)) + j * TAU / s.arms), 0, 0);
          pen.part(g, 'box', [0, 0, s.r / 2], [0.5, 0.7, s.r], PLANK_D);
          pen.part(g, 'box', [-0.12, 0, (s.r + 3.4) / 2], [0.14, s.w, s.r - 3.4], j % 2 ? '#fff6e8' : '#ffe0c0');
          pen.part(g, 'box', [-0.14, s.w * 0.29, (s.r + 3.4) / 2], [0.16, s.w * 0.16, s.r - 3.4], RED);
          for (var q = 0; q < 6; q++) pen.part(g, 'box', [0.06, 0, 3.6 + q * (s.r - 3.8) / 5], [0.24, s.w + 0.3, 0.26], PLANK);
          for (var e = -1; e <= 1; e += 2) pen.part(g, 'box', [0.06, e * s.w / 2, (s.r + 3.4) / 2], [0.24, 0.26, s.r - 3.4], PLANK);
        }
        var turn = Math.floor(s.speed * t / (TAU / s.arms));
        if (m.st.turn !== turn) { m.st.turn = turn; SM.play(ctx, 'ss_skywhales_creak', s.p, 0.35); }
      },
      heard: function (m, e, msg, ctx) { SM.play(ctx, 'ss_skywhales_swat', SM.where(ctx, msg), 0.9); }
    });

    // --------------------------------------------- the sheep he is counting
    SM.register('skywhales_sheep', {
      clock: 'laser',
      LONG: 2.3, WIDE: 1.5, TALL: 3.5,
      init: function (m) { m.n = Math.round((m.s.z1 - m.s.z0) / m.s.gap); m.span = m.n * m.s.gap; },
      sheep: function (m, lane, i, t) {
        var s = m.s, u = SM.mod(s.v * t + lane[2] + i * s.gap, m.span);
        return [lane[1] > 0 ? s.z0 + u : s.z0 + m.span - u, s.y + SM.p(m, 'hop') * Math.abs(Math.sin(PI * u / s.stride)), u];
      },
      touch: function (m, body, t) {
        var s = m.s, pos = body.pos;
        for (var j = 0; j < s.lanes.length; j++) {
          var lane = s.lanes[j];
          if (Math.abs(pos[0] - lane[0]) > this.WIDE + 1.2) continue;
          for (var i = 0; i < m.n; i++) {
            var q = this.sheep(m, lane, i, t);
            if (Math.abs(pos[2] - q[0]) > this.LONG + 0.9 || pos[1] > q[1] + this.TALL || pos[1] + 5.2 < q[1]) continue;
            if (body.vy < -1 && pos[1] > q[1] + this.TALL - 1.7) return { vy: s.bounce, e: 'boing', n: j };
            return { knock: [0, lane[1], 21, 13], e: 'baa', n: j };
          }
        }
        return null;
      },
      draw: function (pen, m, t, ctx) {
        var s = m.s, wall = Rigs.clock(), sing = singing(ctx);
        for (var j = 0; j < s.lanes.length; j++) {
          var lane = s.lanes[j];
          for (var i = 0; i < m.n; i++) {
            var q = this.sheep(m, lane, i, t), k = smooth(Math.min(q[2], m.span - q[2]) / 5);
            if (k < 0.05) continue;
            var up = (q[1] - s.y) / s.hop, before = this.sheep(m, lane, i, t - 0.05)[1];
            var f = child(frame([lane[0], q[1], q[0]], lane[1] > 0 ? 0 : PI, k), [0, 0, 0], clamp((before - q[1]) * 1.5, -0.5, 0.5), 0, 0);
            var wool = (i + j) % 4 === 3 ? '#4a4458' : '#fffaf2', face = (i + j) % 4 === 3 ? '#e8dcd0' : '#4a4458';
            pen.part(f, 'box', [0, 2.2, -0.2], [2.9, 2.3, 4.0], wool, { dec: 'fa_wool', dw: 1 });
            pen.part(f, 'box', [0, 3.2, -0.2], [2.2, 0.5, 3.2], wool);
            pen.part(f, 'box', [0, 2.8, 2.2], [1.5, 1.6, 1.4], face);
            pen.part(f, 'box', [0, 3.7, 1.9], [1.6, 0.5, 1.2], wool);
            for (var e = -1; e <= 1; e += 2) {
              pen.part(f, 'box', [e * 1.05, 3.1, 1.9], [0.8, 0.35, 0.5], face, { rz: e * -0.4 });
              pen.part(f, 'box', [e * 0.4, 2.7, 2.93], [0.34, 0.1, 0.06], '#fffaf2');    // asleep too
              for (var l = -1; l <= 1; l += 2) {
                pen.part(child(f, [e * 0.85, 1.2, l * 1.2], l * -up * 1.1, 0, 0), 'box', [0, -0.6, 0], [0.5, 1.3, 0.5], face);
              }
            }
            pen.part(f, 'box', [0, 2.6, -2.4], [0.6, 0.6, 0.5], wool);
            if (pen.near) for (var z = 1; z < 4; z++) {                              // a trail of sleep
              var o = this.sheep(m, lane, i, t - z * 0.12);
              soft(pen, 'box', lane[0] + Math.sin(z * 2 + i) * 0.7, o[1] + 1.6 + Math.sin(wall * 3 + z), o[0], 0.34, 0.34, 0.34, z % 2 ? '#fff0a8' : '#c8b8ff', 0.8 * k * (1 - z / 5), 1);
            }
          }
          // the number they have got to, over the middle of the way
          if (pen.near) {
            var count = Math.floor(s.v * t / s.gap + j * 7) % 100;
            var hop = Math.abs(Math.sin(wall * 1.2 + j)) * 0.4;
            digits(pen, [lane[0], s.y + 14 + hop, (s.z0 + s.z1) / 2], count, 0.42, sing > 0.5 ? '#8af0ff' : '#fff0a8', pen.eye);
          }
        }
      },
      heard: function (m, e, msg, ctx) { SM.play(ctx, e === 'boing' ? 'ss_boing' : 'ss_skywhales_baa', SM.where(ctx, msg), 0.8); }
    });

    // --------------------------------------------- the Diver's tail
    SM.register('skywhales_fluke', {
      clock: 'hammer',
      init: function (m) { m.bodies = 1; },
      x: function (m, t) { return SM.phase(t, m.s.period, m.s.ph); },
      pose: function (m, k, t) { var p = m.s.p; return [p[0], p[1] + SM.keyed(m.s.keys, this.x(m, t)), p[2], 0]; },
      touch: function (m, body, t, dt) {
        var s = m.s, pos = body.pos, mem = SM.of(body, m), x = this.x(m, t);
        if (!(s.slap[0] <= x && x <= s.slap[1])) { mem.gone = false; return null; }
        var a = s.all;
        if (mem.gone || !(a[0] - 1.2 <= pos[0] && pos[0] <= a[1] + 1.2 && a[2] - 0.9 <= pos[2] && pos[2] <= a[3] + 0.9) ||
            Math.abs(pos[1] - this.pose(m, 0, t)[1]) > 2) return null;
        mem.gone = true;
        var q = s.tip, tip = q[0] <= pos[0] && pos[0] <= q[1] && q[2] - 0.9 <= pos[2] && pos[2] <= q[3] + 0.9;
        var seconds = tip ? s.out : 0.95, v = SM.thrown(pos, tip ? s.land : s.mid, seconds, 1, dt);
        return { fling: [v[0], v[1], v[2], seconds + 0.3], e: tip ? 'flicked' : 'tossed' };
      },
      draw: function (pen, m, t, ctx) {
        var s = m.s, c = s.c, x = this.x(m, t), f = SM.frame(m, 0, t), wall = Rigs.clock(), i, e;
        var strain = x > 0.36 && x < 0.735 ? Math.sin(wall * 40) * 0.05 * smooth((x - 0.36) / 0.3) : 0;
        f = child(f, [0, strain, 0], 0, 0, 0);
        s.body.forEach(function (b) { pen.part(f, 'box', [b[0], -0.55, b[1]], [b[2], 1.1, b[3]], c[0], { st: 1 }); });
        // white underneath, in ragged patches: no two whales have the same ones
        [[-19, 1, 12, 9], [-9, -1, 8, 6], [11, 1, 7, 7], [20, -1, 12, 11], [0, 1.5, 9, 5], [-24, -3, 4, 5], [24.5, 4, 3.4, 5]].forEach(function (b) {
          pen.part(f, 'box', [b[0], -1.35, b[1]], [b[2], 0.6, b[3]], c[2]);
        });
        for (e = -1; e <= 1; e += 2) {
          var curl = child(f, [e * 26.6, -0.5, -0.6], 0, 0, e * (0.34 + Math.sin(wall * 1.4) * 0.06));
          pen.part(curl, 'box', [e * 1.5, 0, 0], [3.2, 1.0, 9.6], c[0]);
          pen.part(curl, 'box', [e * 3.7, 0.1, 0.8], [1.8, 0.8, 5.0], c[1]);
          // the hind edge, notched and nicked, and the root of the lobe
          for (i = 0; i < 6; i++) {
            var w = 2.6, xx = e * (4.6 + i * 3.6), out = (i > 1 ? 7.6 : 5.2) + (i % 2) * 0.7;
            pen.part(f, 'box', [xx, -0.5, (e < 0 ? 6.4 : 7.4) + (out - 6) * 0.4], [w, 0.8, 1.6 + (i % 2) * 0.8], i % 3 ? c[1] : c[2]);
          }
          pen.part(f, 'box', [e * 11, -0.5, -7.2], [12, 0.8, 1.4], c[1]);
        }
        // and all of him under it, head down, flexing with every slap: dark down his back, pale
        // and pleated in front, wider the deeper he goes
        pen.part(f, 'box', [0, -2.6, -0.4], [9.6, 3.0, 8.4], c[0]);
        var lift = f.p[1] - s.p[1], g = child(frame([s.p[0], f.p[1] - 3.4, s.p[2]], 0, 1), [0, 0, 0], Math.sin(wall * 0.7) * 0.02, 0, Math.sin(wall * 0.5) * 0.02), n = 17, hx = 4.6, hz = 4.0;
        for (i = 0; i < n; i++) {
          var u0 = i / (n - 1), h = 6.1 - lift * 0.02;
          hx = lerp(4.6, 19.5, Math.pow(u0, 1.25)); hz = lerp(4.0, 17.0, Math.pow(u0, 1.2));
          var bend = (Math.sin(wall * 0.7 - i * 0.34) * 0.014 + lift * 0.0009) * (i < 9 ? 1 : -0.6);
          pen.part(g, 'box', [0, -h / 2, -hz * 0.3], [hx * 2, h * 1.06, hz * 1.4], i % 3 === 1 ? c[1] : c[0]);
          pen.part(g, 'box', [0, -h / 2, -hz * 1.1], [hx * 1.2, h * 1.06, hz * 0.36], c[1]);
          pen.part(g, 'box', [0, -h / 2, hz * 0.62], [hx * 1.8, h * 1.06, hz * 0.6], i % 2 ? c[2] : '#e2d6c0');
          pen.part(g, 'box', [0, -h / 2, hz * 1.0], [hx * 1.1, h * 1.06, hz * 0.26], i % 2 ? '#e2d6c0' : c[2]);
          if (i > 2) for (var v = -1; v <= 1; v++) pen.part(g, 'box', [v * hx * 0.36, -h / 2, hz * 1.14], [0.4, h * 1.04, 0.3], '#c8b89c');
          if (i % 4 === 2) for (var w0 = -1; w0 <= 1; w0 += 2) { pen.part(g, 'box', [w0 * hx * 1.02, -h / 2, -hz * 0.3], [0.5, 2.0, 2.0], '#f6ead4'); pen.part(g, 'box', [w0 * hx * 1.04, -h / 2, -hz * 0.3], [0.5, 0.8, 0.8], '#6a5668'); }
          if (i === 3) { pen.part(g, 'box', [0, -h / 2, -hz * 1.5], [1.6, h * 1.3, 2.4], c[0]); pen.part(g, 'box', [0, -h * 0.9, -hz * 1.5 - 1.6], [1.2, h * 0.7, 1.6], c[1]); }
          g = child(g, [0, -h, 0], bend, 0, Math.sin(wall * 0.5 - i * 0.3) * 0.01);
        }
        pen.part(f, 'box', [0, 0.03, 0], [1.4, 0.1, 8.6], c[1]);
        // a star of barnacles to stand on, at the far tip
        var a = 0.6 + 0.4 * Math.sin(wall * (x > 0.34 && x < 0.76 ? 14 : 4));
        for (i = 0; i < 8; i++) {
          var q = i * TAU / 8;
          pen.part(f, 'box', [19.6 + Math.cos(q) * 4.4, 0.1, Math.sin(q) * 4.4], [1.0, 0.24, 1.0], i % 2 ? c[3] : '#fffaf0', { m: 'neon', a: a, ry: -q });
        }
        pen.part(f, 'box', [19.6, 0.08, 0], [2.4, 0.18, 2.4], c[3], { m: 'neon', a: a, ry: wall });
        for (i = 0; i < 4; i++) {                                                   // the way there, running
          var g = mod(wall * 1.4 + i / 4, 1);
          pen.part(f, 'box', [-22 + g * 36, 0.08, 0], [1.6, 0.14, 1.6], c[3], { m: 'neon', a: 0.75 * Math.sin(g * PI), ry: PI / 4 });
        }
        // the slap: a clap of air, and the cloud it knocks out of the sky
        var since = (x - s.slap[0]) * s.period;
        if (since > 0 && since < 0.8) {
          var u = since / 0.8;
          for (i = 0; i < 26; i++) {
            q = i * TAU / 26;
            soft(pen, 'rbox', f.p[0] + Math.cos(q) * (20 + u * 26), f.p[1] - 1 + u * 5, f.p[2] + Math.sin(q) * (8 + u * 24), 2.6 * (1 - u) + 0.6, 1.6, 2.6 * (1 - u) + 0.6, '#ffffff', 0.8 * (1 - u), 0.5);
          }
        }
        var n = Math.floor((t + (s.ph || 0)) / s.period + (1 - s.slap[0]));
        if (m.st.slap !== n) { if (m.st.slap !== undefined) SM.play(ctx, 'ss_skywhales_slap', f.p, 1); m.st.slap = n; }
      },
      heard: function (m, e, msg, ctx) {
        if (msg.me) SM.play(ctx, 'ss_skywhales_wheee', SM.where(ctx, msg), 0.9);
      }
    });

    // --------------------------------------------- the Old One's spine
    SM.register('skywhales_swell', {
      clock: 'hammer',
      init: function (m) { m.bodies = m.s.plates.length; },
      pose: function (m, k, t) {
        var s = m.s, q = s.plates[k], a = TAU * (t / s.period + (q[0] - s.plates[0][0]) / s.wave);
        return [q[0], q[4] + SM.p(m, 'amp') * Math.sin(a), q[1], 0];
      },
      shapes: function (m, k) { var q = m.s.plates[k]; return [[0, 0, q[2], q[3], -m.s.h, 0]]; },
      draw: function (pen, m, t) {
        var s = m.s, c = s.c;
        for (var k = 0; k < m.bodies; k++) {
          var f = SM.frame(m, k, t), q = s.plates[k], d = q[3];
          pen.part(f, 'box', [0, -s.h / 2, 0], [q[2], s.h, d], k % 2 ? c[1] : c[0], { st: 1 });
          pen.part(f, 'box', [0, 0.05, 0], [q[2] * 0.92, 0.12, 3.0], c[2]);              // bone, worn through down the middle
          for (var e = -1; e <= 1; e += 2) {
            pen.part(f, 'box', [0, -1.4, e * (d / 2 + 0.9)], [q[2] * 0.62, 1.6, 1.9], c[2]);
            pen.part(f, 'box', [0, -1.9, e * (d / 2 + 2.6)], [q[2] * 0.4, 1.2, 1.8], '#ecd8b4');
            if ((k * 7 + (e > 0 ? 3 : 0)) % 5 < 2) pen.part(f, 'box', [(k % 3 - 1) * 0.6, 0.1, e * 4.6], [2.2, 0.24, 2.4], c[3]);
            if ((k * 5 + (e > 0 ? 1 : 0)) % 4 === 0) pen.part(f, 'box', [0.6, 0.12, e * 6.0], [1.2, 0.26, 1.2], '#f6ead4');
          }
        }
      }
    });

    /* (his tongue is another of them) */
    SM.look('skywhales_tongue', function (pen, m, t) {
      var s = m.s, c = s.c;
      for (var k = 0; k < m.bodies; k++) {
        var f = SM.frame(m, k, t), q = s.plates[k], d = q[3];
        pen.part(f, 'box', [0, -s.h / 2, 0], [q[2], s.h, d], k % 2 ? c[1] : c[0], { st: 1 });
        pen.part(f, 'box', [0, 0.03, 0], [q[2], 0.1, 1.2], c[2]);                     // the groove down the middle
        for (var e = -1; e <= 1; e += 2) {
          pen.part(f, 'box', [0, -0.7, e * (d / 2 + 0.5)], [q[2], 1.2, 1.1], c[1]);
          for (var i = 0; i < 3; i++) {
            if ((k * 3 + i * 5 + (e > 0 ? 2 : 0)) % 4 === 0) continue;
            pen.part(f, 'box', [((k * 7 + i * 3) % 5 - 2) * 0.6, 0.12, e * (2.6 + i * d * 0.145)], [1.0, 0.26, 1.0], c[3]);
          }
        }
      }
    });

    // --------------------------------------------- the rings of the song
    SM.register('skywhales_ring', {
      clock: 'hazard',
      touch: function (m, body, t) {
        var s = m.s, mem = SM.of(body, m), d = Math.hypot(s.p[0] - body.pos[0], s.p[2] - body.pos[2]);
        var gap = s.every * s.v, off = SM.mod(d - SM.mod(t, s.every) * s.v, gap);
        if (Math.min(off, gap - off) > s.band / 2 || d > s.far) { mem.in = false; return null; }
        var fx = { push: [body.wish[0] * s.f, body.wish[1] * s.f] };
        if (!mem.in) { mem.in = true; fx.e = 'note'; }
        return fx;
      },
      draw: function (pen, m, t) {
        if (!SM.live(m) || !m.twisted) return;
        var s = m.s, gap = s.every * s.v, first = SM.mod(t, s.every) * s.v, tints = ['#ffd8a8', '#ffb0b8', '#d8b0ff', '#a8e8ff'];
        for (var R = first; R < s.far; R += gap) {
          var a = 0.75 * smooth(R / 40) * (1 - smooth((R - s.far * 0.6) / (s.far * 0.4))), n = 44;
          if (a <= 0.02) continue;
          for (var h = 0; h < 4; h++) {
            var y = [33, 74, 120, 160][h];
            if (pen.eye && Math.abs(pen.eye[1] - y) > 60) continue;
            for (var i = 0; i < n; i++) {
              var q = i * TAU / n;
              pen.part(frame([s.p[0] + Math.cos(q) * R, y + Math.sin(q * 6 + t * 3) * 1.4, s.p[2] + Math.sin(q) * R], -q, 1), 'box', [0, 0, 0],
                       [0.7, 1.4, R * TAU / n * 0.62], tints[h], { m: 'neon', a: a });
            }
          }
        }
      },
      heard: function (m, e, msg, ctx) { if (msg.me) SM.play(ctx, 'ss_skywhales_note', SM.where(ctx, msg), 0.5); }
    });
  }

  /* A number in little lit boxes, facing the eye. */
  var FIG = [[7, 5, 5, 5, 7], [2, 6, 2, 2, 7], [7, 1, 7, 4, 7], [7, 1, 3, 1, 7], [5, 5, 7, 1, 1], [7, 4, 7, 1, 7], [7, 4, 7, 5, 7], [7, 1, 2, 2, 2],
             [7, 5, 7, 5, 7], [7, 5, 7, 1, 7]];
  function digits(pen, at, value, size, colour, eye) {
    var yaw = eye ? Math.atan2(eye[0] - at[0], eye[2] - at[2]) : 0, f = frame(at, yaw, size), text = String(value);
    for (var d = 0; d < text.length; d++) {
      var rows = FIG[+text[d]], x0 = (d - (text.length - 1) / 2) * 4;
      for (var y = 0; y < 5; y++) {
        for (var x = 0; x < 3; x++) {
          if (rows[y] & (4 >> x)) pen.part(f, 'box', [x0 + x - 1, 2 - y, 0], [0.9, 0.9, 0.5], colour, { m: 'neon' });
        }
      }
    }
  }

  // ============================================================== the whales
  /* A tail beating slowly behind a body that stands still: four pieces of stock and the
     flukes, each a little behind the one before.  ``span`` is how wide the flukes are. */
  Rigs.register('skywhales_tail', function (spec) {
    var S = spec.span || 40, seed = spec.seed || 0, slow = spec.slow ? 0.55 : 1;
    return {
      radius: S * 2,
      draw: function (pen, t, ctx) {
        var sing = singing(ctx), w = 0.85 * slow, amp = 0.11 + sing * 0.09, q = t * w + seed * 1.9;
        var f = child(frame(spec.p, PI / 2, 1), [0, 0, S * 0.04], (spec.up ? 0.12 : -0.02) + Math.sin(q) * amp * 0.5, 0, 0);
        var wide = S * 0.27, tall = S * 0.19, L = S * 0.17;
        for (var k = 0; k < 4; k++) {
          pen.part(f, 'box', [0, 0, -L / 2], [wide, tall, L * 1.08], k % 2 ? spec.skin : shade(spec.skin, -0.06));
          pen.part(f, 'box', [0, -tall * 0.42, -L / 2], [wide * 0.8, tall * 0.34, L * 1.02], spec.under);
          pen.part(f, 'box', [0, tall * 0.5, -L / 2], [wide * 0.34, tall * 0.24, L * 0.8], spec.dark);
          f = child(f, [0, 0, -L], Math.sin(q - (k + 1) * 0.55) * amp, 0, 0);
          wide *= 0.74; tall *= 0.74;
        }
        f = child(f, [0, 0, -S * 0.02], Math.sin(q - 2.9) * amp * 1.9, 0, 0);
        pen.part(f, 'box', [0, 0, -S * 0.03], [S * 0.2, S * 0.045, S * 0.13], spec.dark);
        for (var e = -1; e <= 1; e += 2) {
          var g = child(f, [e * S * 0.08, 0, 0], 0, e * 0.36, e * Math.sin(q - 3.3) * 0.1);
          pen.part(g, 'box', [e * S * 0.11, 0, -S * 0.03], [S * 0.23, S * 0.036, S * 0.17], spec.skin);
          pen.part(g, 'box', [e * S * 0.1, -S * 0.024, -S * 0.02], [S * 0.18, S * 0.016, S * 0.12], spec.under);
          var h = child(g, [e * S * 0.21, 0, -S * 0.02], 0, e * 0.34, e * Math.sin(q - 3.8) * 0.16);
          pen.part(h, 'box', [e * S * 0.08, 0, -S * 0.02], [S * 0.18, S * 0.03, S * 0.12], spec.dark);
          pen.part(child(h, [e * S * 0.16, 0, -S * 0.02], 0, e * 0.4, 0), 'box', [e * S * 0.04, 0, -S * 0.015], [S * 0.1, S * 0.024, S * 0.07], spec.skin);
          for (var i = 0; i < 3; i++) pen.part(g, 'box', [e * S * (0.05 + i * 0.07), 0, -S * 0.125], [S * 0.05, S * 0.03, S * (0.03 + 0.014 * (i % 2))], spec.dark);
        }
      }
    };
  });

  /* A fin rowing: ``side`` -1 or 1, ``len`` long, hung out and back from the flank. */
  Rigs.register('skywhales_fin', function (spec) {
    var s = spec.side || 1, L = spec.len || 30, seed = spec.seed || 0, slow = spec.slow ? 0.5 : 1;
    return {
      radius: L * 1.6,
      draw: function (pen, t, ctx) {
        var q = t * 0.62 * slow + seed, sing = singing(ctx);
        // the frame looks along +z: out from this side of the whale
        var f = child(frame(spec.p, s > 0 ? 0 : PI, 1), [0, 0, -L * 0.05], 0.42 + Math.sin(q) * (0.24 + sing * 0.14), s * 0.46, s * (0.12 + Math.cos(q) * 0.16));
        var w = L * 0.3, h = L * 0.075, l = L * 0.27;
        for (var k = 0; k < 4; k++) {
          pen.part(f, 'box', [0, 0, l / 2], [w, h, l * 1.06], k % 2 ? shade(spec.skin, -0.07) : spec.skin);
          pen.part(f, 'box', [0, -h * 0.55, l / 2], [w * 0.86, h * 0.3, l * 0.98], spec.under);
          for (var i = 0; i < 2; i++) pen.part(f, 'box', [-s * w * 0.52, 0, l * (0.25 + i * 0.5)], [w * 0.14, h * 0.9, l * 0.28], shade(spec.skin, 0.16));
          f = child(f, [s * w * 0.09, 0, l], 0.1 + Math.sin(q - 0.6 - k * 0.45) * 0.12, s * 0.12, 0);
          w *= 0.8; h *= 0.82; l *= 0.88;
        }
      }
    };
  });

  /* An eye.  It finds whoever is nearest and looks at them; it blinks; it widens when they
     sing.  ``asleep`` it only flutters. */
  Rigs.register('skywhales_eye', function (spec) {
    var s = spec.s || 5, gx = 0, gy = 0, seed = spec.seed || 0, sx = Math.cos(spec.yaw || 0) < 0 ? -1 : 1;
    return {
      radius: 60 + s * 4,
      update: function (dt, t, ctx) {
        var who = spec.asleep ? null : near(ctx, spec.p, 130, 90), wx = Math.sin(t * 0.21 + seed) * 0.6, wy = Math.sin(t * 0.17 + seed * 2) * 0.3;
        if (who) {
          var d = [who.pos[0] - spec.p[0], who.pos[1] + 4 - spec.p[1], (who.pos[2] - spec.p[2]) * sx], n = Math.hypot(d[0], d[1], Math.max(4, d[2]));
          wx = clamp(d[0] / n * 1.4, -1, 1) * sx; wy = clamp(d[1] / n * 1.4, -1, 1);
        }
        gx = Rigs.approach(gx, wx, 3, dt); gy = Rigs.approach(gy, wy, 3, dt);
      },
      draw: function (pen, t, ctx) {
        var f = frame(spec.p, spec.yaw || 0, 1), sing = singing(ctx), k = mod(t * 0.16 + seed * 0.29, 1), open;
        open = spec.asleep ? 0.03 + 0.03 * Math.max(0, Math.sin(t * 0.9 + seed)) : (k > 0.96 ? Math.abs((k - 0.98) / 0.02) : 1) * (0.78 + sing * 0.22);
        var W = s * 1.5, H = s * 1.05;
        // the socket: a brow over it, creases round it
        pen.part(f, 'box', [0, 0, 0.1], [W + s * 0.7, H + s * 0.66, 0.5], spec.lid);
        pen.part(f, 'box', [0, 0, 0.3], [W + s * 0.34, H + s * 0.32, 0.5], shade(spec.skin, 0.12));
        pen.part(f, 'box', [0, 0, 0.5], [W, H, 0.4], spec.storm ? '#fffbd0' : '#fffaf0', spec.storm ? { m: 'neon' } : undefined);
        var ix = gx * (W * 0.24), iy = gy * (H * 0.16);
        if (open > 0.12) {
          var col = spec.iris || '#ffb84a';
          pen.part(f, 'box', [ix, iy, 0.62], [s * 0.86, s * 0.9, 0.2], shade(col, -0.35));
          pen.part(f, 'box', [ix, iy, 0.68], [s * 0.7, s * 0.74, 0.2], col, spec.storm ? { m: 'neon' } : undefined);
          pen.part(f, 'box', [ix, iy, 0.76], [s * 0.36, s * 0.58, 0.16], INK);
          pen.part(f, 'box', [ix - s * 0.2, iy + s * 0.22, 0.86], [s * 0.15, s * 0.15, 0.1], '#ffffff', { m: 'neon' });
        }
        // the lids come together
        var gap = H * open, top = (H - gap) * 0.68, bottom = (H - gap) * 0.32;
        if (top > 0.03) pen.part(f, 'box', [0, H / 2 - top / 2, 0.86], [W + 0.1, top, 0.5], spec.lid);
        if (bottom > 0.03) pen.part(f, 'box', [0, -H / 2 + bottom / 2, 0.86], [W + 0.1, bottom, 0.5], shade(spec.skin, 0.12));
        if (spec.asleep) {
          for (var i = -3; i <= 3; i++) pen.part(f, 'box', [i * W * 0.14, -H * 0.24 - Math.abs(i) * -0.05, 1.12], [s * 0.05, s * 0.26, 0.16], INK, { rz: i * 0.16 });
        }
        pen.part(f, 'box', [0, H * 0.5 + s * 0.3, 0.9], [W + s * 0.5, s * 0.24, 0.9], shade(spec.lid, -0.12), { rz: sx * (spec.storm ? 0.16 : -0.05) });
        if (spec.old) {
          for (var q = 0; q < 3; q++) {
            pen.part(f, 'box', [0, -H * 0.5 - s * (0.32 + q * 0.22), 0.34], [W * (1.05 - q * 0.16), s * 0.08, 0.5], shade(spec.skin, -0.22));
            pen.part(f, 'box', [-sx * (W * 0.5 + s * 0.6), H * (0.3 - q * 0.3), 0.3], [s * 0.5, s * 0.08, 0.4], shade(spec.skin, -0.22), { rz: sx * (0.3 - q * 0.3) });
          }
        }
      }
    };
  });

  /* The cloud a whale pushes aside: heaped at the breast, running back along both flanks
     and closing behind.  ``len`` and ``half`` are the whale's. */
  Rigs.register('skywhales_wake', function (spec) {
    var L = spec.len || 120, H = spec.half || 30, seed = spec.seed || 0;
    return {
      radius: L,
      draw: function (pen, t) {
        var n = 26, p = spec.p;
        for (var s = -1; s <= 1; s += 2) {
          for (var i = 0; i < n; i++) {
            var u = mod(i / n + t * 0.045 + hash(i + seed) * 0.02, 1), x = L * (0.52 - u * 1.16);
            var side = H * Math.sqrt(Math.max(0, 1 - Math.pow(Math.abs(u * 2 - 0.85) / 1.18, 3))) + 3 + u * u * 16;
            var z = 5.5 + 8 * hash(i * 3.1 + seed) * (0.6 + u) - 3 * Math.abs(u - 0.4), y = Math.sin(t * 0.8 + i * 1.7) * 1.1 - u * 3;
            var k = smooth(u / 0.08) * smooth((1 - u) / 0.16);
            soft(pen, 'rbox', p[0] + x, p[1] + y, p[2] + s * side, z * 2.1 * k, z * 0.9 * k, z * 1.3 * k, i % 3 ? '#fff4ea' : '#ffe4d6', 1, 0.45);
          }
        }
        for (var b = 0; b < 9; b++) {                                            // the bow wave, falling over itself
          var v = mod(t * 0.4 + b / 9, 1), a = (b / 8 - 0.5) * 2.4;
          soft(pen, 'rbox', p[0] + L * 0.5 + Math.cos(a) * (6 + v * 7), p[1] + 1 + Math.sin(v * PI) * 4, p[2] + Math.sin(a) * H * (0.5 + v * 0.35), 7 * (1 - v * 0.5), 5 * (1 - v * 0.4), 7, '#ffffff', 0.95 * (1 - v * v), 0.5);
        }
      }
    };
  });

  /* Where something huge goes down into the cloud: a ring of it, welling up. */
  Rigs.register('skywhales_ring_wake', function (spec) {
    var R = spec.r || 26;
    return {
      radius: R * 3,
      draw: function (pen, t) {
        for (var i = 0; i < 34; i++) {
          var u = mod(t * 0.12 + hash(i * 2.7), 1), a = i * 2.4, r = R * (0.75 + u * 0.9), s = (9 + hash(i) * 7) * smooth(u / 0.15) * (1 - u * u);
          soft(pen, 'rbox', spec.p[0] + Math.cos(a) * r, spec.p[1] + 5 * Math.sin(u * PI), spec.p[2] + Math.sin(a) * r, s * 1.5, s * 0.8, s * 1.3, i % 3 ? '#fff4ea' : '#ffdccf', 1, 0.45);
        }
      }
    };
  });

  /* What is left of Old Bones besides the bones: his outline in light, breathing.  When
     they sing he is nearly there. */
  Rigs.register('skywhales_ghost', function (spec) {
    var x0 = spec.x0 || 0, x1 = spec.x1 || 150, n = 13;
    return {
      radius: 140,
      draw: function (pen, t, ctx) {
        var sing = singing(ctx), base = 0.045 + 0.02 * Math.sin(t * 0.9) + sing * 0.11, p = spec.p, L = (x1 - x0) / n;
        for (var k = 0; k < n; k++) {
          var u = (k + 0.5) / n, w = Math.sin(Math.pow(u, 0.72) * PI) * 0.9 + 0.12, breath_ = 1 + Math.sin(t * 0.9 - u * 3) * 0.03;
          var x = p[0] - 78 + x0 + (k + 0.5) * L, y = p[1] + (u < 0.35 ? (0.35 - u) * 10 : 0) + Math.sin(t * 0.7 - u * 4) * 0.8;
          soft(pen, 'box', x, y, p[2], L * 0.98, 34 * w * breath_, 38 * w * breath_, '#9af0ff', base, 1);
          for (var s = -1; s <= 1; s += 2) {
            soft(pen, 'box', x, y + 17.2 * w * breath_, p[2] + s * 8 * w, L * 0.96, 0.3, 0.3, '#dffcff', base * 5, 1, 2);
            soft(pen, 'box', x, y - 4 * w, p[2] + s * 19.2 * w * breath_, L * 0.96, 0.3, 0.3, '#dffcff', base * 4, 1, 2);
          }
        }
        // his eyes, where the soul lights are, and what he breathes out
        for (var i = 0; i < 14; i++) {
          var v = mod(t * 0.11 + i / 14, 1);
          soft(pen, 'box', p[0] + 54 + Math.sin(i * 2.4 + t * 0.4) * 9, p[1] + 14 + v * 26, p[2] + Math.cos(i * 2.4 + t * 0.3) * 10, 0.6, 0.6, 0.6, '#b8f8ff', (0.4 + sing * 0.5) * Math.sin(v * PI), 1, 2);
        }
      }
    };
  });

  /* A light in a hollow eye: two flames, one inside the other, leaning after you. */
  Rigs.register('skywhales_soul', function (spec) {
    var lean = 0;
    return {
      radius: 60,
      update: function (dt, t, ctx) {
        var who = near(ctx, spec.p, 60, 40);
        lean = Rigs.approach(lean, who ? clamp((who.pos[0] - spec.p[0]) / 24, -1, 1) : Math.sin(t * 0.4), 2, dt);
      },
      draw: function (pen, t, ctx) {
        var sing = singing(ctx), f = frame([spec.p[0] + lean * 1.2, spec.p[1], spec.p[2]], 0, 1 + sing * 0.3), k = Math.sin(t * 5 + (spec.seed || 0)) * 0.12;
        pen.part(f, 'box', [0, 0, 0], [2.6, 2.6, 1.6], '#4ad0f0', { m: 'neon', a: 0.55, rz: PI / 4 + k });
        pen.part(f, 'box', [0, 0.3, 0], [1.5, 1.5, 1.8], '#e8feff', { m: 'neon', rz: PI / 4 - k });
        for (var i = 0; i < 4; i++) {
          var u = mod(t * 0.9 + i / 4, 1);
          pen.part(f, 'box', [Math.sin(i * 3 + t * 2) * 0.6, 1.4 + u * 2.6, 0], [0.7 * (1 - u), 0.7 * (1 - u), 0.7 * (1 - u)], '#9af0ff', { m: 'neon', a: 1 - u, rz: u * 3 });
        }
      }
    };
  });

  /* A heart, going.  The Old One's is flesh, as big as a house, behind the wall of his
     belly; Old Bones' (``soul``) is light. */
  Rigs.register('skywhales_heart', function (spec, ctx0) {
    var s = spec.s || 6, last = -1;
    return {
      radius: 60,
      draw: function (pen, t, ctx) {
        var sing = singing(ctx), rate = spec.soul ? 0.7 : 0.8 + sing * 0.5, u = mod(t * rate, 1);
        var k = Math.exp(-Math.pow((u - 0.08) / 0.06, 2)) + 0.7 * Math.exp(-Math.pow((u - 0.3) / 0.07, 2));
        var f = frame(spec.p, 0, s / 8 * (1 + k * 0.1)), beat = Math.floor(t * rate);
        if (beat !== last) { last = beat; if (ctx && ctx.sound && !spec.soul) ctx.sound('ss_skywhales_heart', spec.p, 0.8); }
        if (spec.soul) {
          pen.part(f, 'box', [0, 0, 0], [7, 7, 7], '#ff9a6a', { m: 'neon', a: 0.35 + k * 0.3, ry: t * 0.4, rx: 0.6 });
          pen.part(f, 'box', [0, 0, 0], [4.6, 4.6, 4.6], '#ffd08a', { m: 'neon', a: 0.7, ry: -t * 0.5, rz: 0.7 });
          pen.part(f, 'box', [0, 0, 0], [2.4, 2.4, 2.4], '#fffbe8', { m: 'neon', ry: t });
          for (var i = 0; i < 10; i++) {
            var a = i * TAU / 10 + t * 0.6;
            soft(pen, 'box', spec.p[0] + Math.cos(a) * (5 + k), spec.p[1] + Math.sin(t * 1.3 + i) * 3, spec.p[2] + Math.sin(a) * (5 + k), 0.4, 0.4, 0.4, '#ffe0a8', 0.9, 1, 2);
          }
          pen.rod([spec.p[0], spec.p[1] + 7, spec.p[2]], [spec.p[0], spec.p[1] + 3, spec.p[2]], 0.2, '#d2b88c');
          return;
        }
        var red = mixed('#c83a56', '#ff6a78', k), dark = mixed('#8a2440', '#c83a56', k);
        [[-2.6, 2.2, 4.6, 5.4, 6, red], [2.8, 2.4, 5.0, 5.0, 6, red], [0, -1.4, 8.4, 5.0, 6.6, red], [0.5, -4.6, 5.4, 3.2, 5.0, dark], [1.0, -6.6, 2.8, 2.0, 3.2, dark]].forEach(function (b) {
          pen.part(f, 'box', [b[0], b[1], 0], [b[2], b[3], b[4]], b[5]);
        });
        [[-3.4, 6.2, 2.0, 5.0, -0.2, '#7a8ae0'], [-0.4, 6.8, 2.6, 5.4, 0, '#ff8a90'], [3.4, 6.0, 1.8, 4.4, 0.35, '#7a8ae0'], [6.4, 1.0, 1.4, 4.0, 1.4, '#ff8a90']].forEach(function (b) {
          pen.part(f, 'box', [b[0], b[1], -0.6], [b[2], b[3], 2.0], b[5], { rz: b[4] });
        });
        for (var v = 0; v < 4; v++) pen.part(f, 'box', [-2.4 + v * 1.7, -0.6 - v * 0.7, 3.4], [0.4, 4.4 - v * 0.5, 0.3], '#7a8ae0', { rz: 0.4 - v * 0.2 });
        pen.part(f, 'box', [-2.0, 3.0, 3.1], [1.6, 1.0, 0.3], '#ffb0b8');
      }
    };
  });

  /* The rest of the pod, a long way off: whales going the same way, up through the cloud
     and under it again.  The two that keep together have cans tied on. */
  Rigs.register('skywhales_pod', function (spec) {
    var list = [[330, 150, 3.4, 0], [-250, 260, 2.6, 1], [60, 330, 4.4, 2], [-60, -300, 3.8, 3], [300, -260, 3.0, 4], [-330, -190, 2.4, 5], [120, 215, 2.0, 6], [148, 236, 1.9, 7]];
    var skins = [['#5a90c4', '#4478ac', '#8abae2'], ['#8a78c4', '#7464b0', '#b0a0e0'], ['#4a6ca4', '#3a5890', '#7a9ccc'], ['#3f98a0', '#30808a', '#74c4c4'],
                 ['#6a88b8', '#5472a4', '#9cb4d8'], ['#9a88c8', '#8070b4', '#c0b0e4'], ['#f0a0a8', '#dc8892', '#ffc8c8'], ['#5a90c4', '#4478ac', '#8abae2']];
    return {
      radius: 9000,
      draw: function (pen, t, ctx) {
        var sing = singing(ctx);
        list.forEach(function (w) {
          var i = w[3], q = t * 0.07 + (i === 7 ? 6 : i) * 1.7, x = w[0] + Math.sin(q * 0.5) * 26, dive = Math.sin(q * (1 + sing * 0.6));
          var y = 2 + dive * (9 + sing * 9) * (w[2] / 3), f = child(frame([spec.p[0] + x, y, spec.p[2] + w[1]], PI / 2, w[2]), [0, 0, 0], -Math.cos(q) * 0.13, 0, 0);
          var c = skins[i], parts = whale(pen, f, { skin: c[0], dark: c[1], light: c[2], beat: t * 0.45 + i, sing: sing, seed: i, fine: away(pen, f.p) < 260 });
          var u = mod(q * 0.6, 1);
          if (dive > 0.5 && u < 0.4) breath(pen, point(f, [0, 0.4, 4.7]), Math.sin(u / 0.4 * PI), 26 * w[2] / 3, 2.4 * w[2] / 3, t, i);
          for (var b = 0; b < 8; b++) {                                          // the cloud round it
            var a = b * TAU / 8 + i, z = (7 + hash(b + i * 9) * 5) * w[2] * 0.42;
            soft(pen, 'rbox', f.p[0] + Math.cos(a) * 12 * w[2] - mod(t * 3 + b * 5, 14), -9, f.p[2] + Math.sin(a) * 5.4 * w[2], z * 2, z * 0.9, z * 1.4, b % 2 ? '#fff4ea' : '#ffe0d2', 1, 0.45);
          }
          if (i === 7 && away(pen, f.p) < 420) {
            var board = child(parts.tail, [0, 1.4, -2.0], 0, PI, 0);
            pen.part(board, 'box', [0, 0.4, 0], [9.4, 2.6, 0.3], '#fff6e8');
            pen.part(board, 'box', [0, 0.4, 0.2], [9.0, 2.3, 0.1], '#fff6e8', { dec: 't~JUST MARRIED~#fff6e8~#dc4634~3.90' });
            for (var n = 0; n < 5; n++) {
              var can = point(parts.tail, [(n - 2) * 1.5, -0.4 + Math.sin(t * 3 + n) * 0.5, -6 - n % 2 * 2.6]);
              pen.rod(point(parts.tail, [(n - 2) * 0.9, 0, -1]), can, 0.12, WHITE);
              pen.part(frame(can, t * 2 + n, w[2]), 'box', [0, 0, 0], [0.9, 1.2, 0.9], ['#c8ccd4', RED, '#4aa8d8'][n % 3], { rx: t * 3 + n });
            }
          }
          if (i === 6) for (var h = 0; h < 5; h++) {                              // the bride's veil of stars
            soft(pen, 'box', f.p[0] - h * 5 + 14, f.p[1] + 3.4 * w[2] * 0.4 + Math.sin(t + h) * 0.6 + 1.2, f.p[2] + (h % 2 ? 3 : -3), 0.9, 0.9, 0.9, '#fffbe0', 0.9, 1, 2);
          }
        });
      }
    };
  });

  /* The one that jumps.  Every half a minute she comes up out of the cloud beside the
     calves' loop, goes right over whoever is on it, and in again: the biggest splash there is. */
  Rigs.register('skywhales_breach', function (spec, ctx0) {
    var EVERY = 34, UP = 5.2, said = -1, landed = -1;
    var from = [-36, -30, 196], to = [30, -30, -2], peak = 104;
    function at(u) { return [lerp(from[0], to[0], u) + spec.p[0], from[1] + (peak - from[1]) * 4 * u * (1 - u), lerp(from[2], to[2], u) + spec.p[2]]; }
    function splash(pen, p, age, n, big) {
      if (age < 0 || age > 3.4) return;
      for (var i = 0; i < n; i++) {
        var a = i * 2.4, v = 0.5 + hash(i * 3.7), u = age * (0.7 + v * 0.5), r = (8 + v * 26) * (1 - Math.exp(-u * 1.6)) * big, y = (46 * v * u - 21 * u * u) * big;
        var s = (3.4 + hash(i) * 6) * big * (1 - smooth((age - 1.8) / 1.6));
        if (y < -8 || s < 0.1) continue;
        soft(pen, 'rbox', p[0] + Math.cos(a) * r, p[1] + 20 + y, p[2] + Math.sin(a) * r, s * 1.3, s, s * 1.3, i % 4 ? '#ffffff' : '#ffe4d8', 1, 0.5);
      }
    }
    return {
      radius: 400,
      draw: function (pen, t, ctx) {
        var n = Math.floor(t / EVERY), age = t - n * EVERY, u = (age - 2) / UP;
        if (age > 1.2 && age < 2 && said !== n) { said = n; if (ctx && ctx.sound) ctx.sound('ss_skywhales_rise', [spec.p[0] - 20, 40, spec.p[2] + 130], 1); }
        for (var b = 0; b < 10 && age < 2.2; b++) {                               // the cloud bulges first
          var a0 = b * TAU / 10, k0 = smooth(age / 2);
          soft(pen, 'rbox', from[0] + spec.p[0] + Math.cos(a0) * 12, -12 + k0 * 10, from[2] + spec.p[2] + Math.sin(a0) * 12, 16 * k0 + 1, 12 * k0 + 1, 16 * k0 + 1, '#fff4ea', 1, 0.45);
        }
        if (u > 0 && u < 1) {
          var p = at(u), q = at(Math.min(1, u + 0.02)), o = at(Math.max(0, u - 0.02)), dx = q[0] - o[0], dy = q[1] - o[1], dz = q[2] - o[2];
          var f = child(frame(p, Math.atan2(dx, dz), 3.3), [0, 0, 0], -Math.atan2(dy, Math.hypot(dx, dz)), 0, Math.sin(u * PI) * 0.9);
          whale(pen, f, { skin: '#5f98cc', dark: '#4680b8', light: '#9cc8ec', beat: t * 1.1, sing: 0.7 * Math.sin(u * PI), seed: 3, stroke: 0.26 });
          for (var i = 0; i < 40; i++) {                                          // and streams of it off her back
            var v = mod(i / 40 + t * 0.9, 1), back = at(Math.max(0, u - v * 0.16)), s = 3.4 * (1 - v);
            soft(pen, 'rbox', back[0] + Math.sin(i * 2.4) * 11, back[1] - 6 - v * v * 26, back[2] + Math.cos(i * 2.4) * 11, s, s, s, '#ffffff', 0.9 * (1 - v), 0.5);
          }
        }
        splash(pen, at(0), age - 2, 40, 1);
        splash(pen, at(1), age - 2 - UP, 90, 1.7);
        if (age > 2 + UP && landed !== n) { landed = n; if (ctx && ctx.sound) ctx.sound('ss_skywhales_splash', at(1), 1); }
      }
    };
  });

  // ================================================================= the sky
  /* Its colours, by how high the eye is: gold at the bottom, then rose, then the first
     stars.  In Thunder it is dark; in the Old One's mouth it is warm. */
  var SKIES = [
    [24, '#6088e4', '#ffd2a2', '#ffe2b8', 0.5, [0.49, 0.45, 0.52], '#ffcaa8'],
    [70, '#5a68d0', '#ffbca2', '#ffc8a4', 0.5, [0.46, 0.40, 0.51], '#ffb4a0'],
    [112, '#4040a8', '#f09cb0', '#ffb8b0', 0.4, [0.40, 0.35, 0.50], '#ee9cb8'],
    [158, '#1c2064', '#a874c6', '#ffb0c8', 0.22, [0.35, 0.33, 0.52], '#bc8cda']
  ];
  var DARK = ['#2a2650', '#4c4680', '#8a80d0', 0, [0.36, 0.34, 0.50], '#8a7ac8'];
  Rigs.register('skywhales_sky', function (spec) {
    var y = null, gloom = 0, warm = 0, was = '';
    return {
      radius: 9000,
      draw: function (pen) {
        var r = pen.r, e = pen.eye || [0, 40, 0], x = e[0] - spec.p[0], z = e[2] - spec.p[2];
        if (!r || !r.setSky) return;
        y = y === null || Math.abs(e[1] - y) > 60 ? e[1] : y + (e[1] - y) * 0.05;
        var inside = x > -44 && x < 110 && z > -101 && z < -79 && e[1] > 71 && e[1] < 97 ? smooth(Math.min(x + 44, 110 - x) / 22) : 0;
        gloom += (inside - gloom) * 0.08;
        // (and inside the Old One everything is lit by him)
        var within = x > 18 && x < 146 && z > -106 && z < -36 && e[1] > 112 && e[1] < 143 ? smooth((146 - x) / 16) : 0;
        warm += (within - warm) * 0.08;
        var key = Math.round(y * 2) + '/' + Math.round(gloom * 40) + '/' + Math.round(warm * 40);
        if (key === was) return;
        was = key;
        var i = 0;
        while (i < SKIES.length - 2 && y > SKIES[i + 1][0]) i++;
        var a = SKIES[i], b = SKIES[i + 1], f = clamp((y - a[0]) / (b[0] - a[0]), 0, 1), g = gloom * 0.85;
        function mixAll(j) { return mixed(mixed(a[j], b[j], f), DARK[j - 1], g); }
        r.setSky({ top: mixAll(1), horizon: mixAll(2), sun: spec.sun || [-0.3, 0.36, 0.88], clouds: lerp(lerp(a[4], b[4], f), DARK[3], g), tint: mixAll(3) });
        r.skyAmbient = [0, 1, 2].map(function (j) { return lerp(lerp(lerp(a[5][j], b[5][j], f), DARK[4][j], g), [0.62, 0.46, 0.45][j], warm); });
        r.setAmbient(mixed(mixAll(6), '#ffb08c', warm));
        if (warm > 0.02) for (var q = 0; q < 3; q++) r.groundAmbient[q] = Math.min(0.6, r.groundAmbient[q] * (1 + warm * 0.9));
      }
    };
  });

  /* Stars, over your head once you are up there. */
  Rigs.register('skywhales_stars', function (spec) {
    var n = spec.n || 200, list = [], seed = spec.seed || 0;
    for (var i = 0; i < n; i++) {
      var a = hash(i + seed) * TAU, h = 0.06 + Math.pow(hash(i * 3.3 + seed), 1.4) * 1.2, c = Math.cos(h);
      list.push([Math.cos(a) * c, Math.sin(h), Math.sin(a) * c, 0.7 + hash(i * 7.1) * 1.5, hash(i * 5.9) * TAU, ['#ffffff', '#fff2c8', '#c8dcff', '#ffd0e8'][i % 4]]);
    }
    return {
      radius: 9000,
      draw: function (pen, t) {
        var e = pen.eye || [0, 0, 0], k = smooth((e[1] - 74) / 70), R = 560;
        if (k < 0.02) return;
        for (var i = 0; i < n; i++) {
          var s = list[i], w = s[3] * (0.8 + 0.4 * Math.sin(t * 1.7 + s[4])) * 1.5;
          soft(pen, 'box', e[0] + s[0] * R, e[1] + s[1] * R, e[2] + s[2] * R, w, w, w, s[5], k * (i % 3 ? 0.85 : 1), 1, 2);
          if (s[3] > 1.9) {
            soft(pen, 'box', e[0] + s[0] * R, e[1] + s[1] * R, e[2] + s[2] * R, w * 4.4, w * 0.24, w * 0.24, s[5], k * 0.7, 1, 2);
            soft(pen, 'box', e[0] + s[0] * R, e[1] + s[1] * R, e[2] + s[2] * R, w * 0.24, w * 4.4, w * 0.24, s[5], k * 0.7, 1, 2);
          }
        }
        // one falls, now and then
        var u = mod(t * 0.13, 1), q = Math.floor(t * 0.13);
        if (u < 0.12) {
          var b = hash(q) * TAU, v = u / 0.12, x = Math.cos(b) * 420, z = Math.sin(b) * 420;
          for (var j = 0; j < 9; j++) soft(pen, 'box', e[0] + x + (v * 200 - j * 6) * Math.sin(b), e[1] + 300 - v * 90 + j * 3, e[2] + z - (v * 200 - j * 6) * Math.cos(b), 2.6 - j * 0.26, 2.6 - j * 0.26, 2.6 - j * 0.26, '#ffffff', k * (1 - j / 9), 1, 2);
        }
      }
    };
  });

  var TINT = ['#fff8ee', '#fff0e2', '#ffe6d6', '#ffd6cc', '#f8c2c8', '#e6a8c4'];
  /* The sea of cloud, going by: banks of it on a grid, each a few slabs heaped up, that form
     ahead, stream past and melt behind.  It is what makes them swim. */
  Rigs.register('skywhales_sea', function (spec) {
    var step = 84, nx = 17, nz = 15, span = nx * step, Z = nz * step / 2, v = spec.v || 7, cells = [];
    for (var i = 0; i < nx; i++) {
      for (var j = 0; j < nz; j++) {
        var s = i * 31.7 + j * 17.3 + 1, h = hash(s), cx = i * step + (hash(s + 0.3) - 0.5) * 44, cz = -Z + (j + 0.5) * step + (hash(s + 0.7) - 0.5) * 44;
        var list = [[0, -46 + hash(s + 2) * 6, 0, step * 1.55, 20, step * 1.5, 4 + (h > 0.5 ? 1 : 0)]];
        var w = 62 + hash(s + 3) * 40, d = 52 + hash(s + 4) * 36, y = -36 + hash(s + 5) * 5, top = -27 + h * h * 15, k = 0, ox = 0, oz = 0;
        while (y < top && k < 4) {
          var th = 6 + hash(s + 6 + k) * 5;
          list.push([ox, y + th / 2, oz, w, th + 4, d, Math.max(0, 3 - k)]);
          ox += (hash(s + 7 + k) - 0.5) * 22; oz += (hash(s + 8 + k) - 0.5) * 18;
          y += th; w *= 0.62 + hash(s + 9 + k) * 0.14; d *= 0.62 + hash(s + 10 + k) * 0.14; k++;
        }
        for (var q = 0; q < 3; q++) {                                              // small ones round its skirts
          var a = hash(s + 20 + q) * TAU, m = 13 + hash(s + 23 + q) * 13;
          list.push([Math.cos(a) * 40, -33 + hash(s + 26 + q) * 5, Math.sin(a) * 34, m * 1.5, m * 0.62, m * 1.2, 1 + q % 2]);
        }
        cells.push([cx, cz, list]);
      }
    }
    var cols = TINT.map(Rigs.rgb), last = {}, holes = [];
    return {
      radius: 9000,
      // whoever goes in leaves a hole in it, and a puff
      update: function (dt, t, ctx) {
        (ctx && ctx.players ? ctx.players() : []).forEach(function (q) { if (q.pos && q.pos[1] < 16) last[q.id] = [q.pos[0], q.pos[2], t]; });
      },
      event: function (kind, msg, ctx) {
        var q = kind === 'fell' && msg ? last[msg.id] : null, now = Rigs.clock();
        if (!q || now - q[2] > 2) return;
        holes = holes.filter(function (h) { return now - h[2] < 2; });
        holes.push([q[0], q[1], now]);
        if (ctx && ctx.sound) ctx.sound('ss_skywhales_poof', [q[0], 0, q[1]], 0.8);
      },
      draw: function (pen, t, ctx) {
        var r = pen.r, off = mod(t * v, span), e = pen.eye || [0, 0, 0], p = spec.p;
        for (var h = 0; h < holes.length; h++) {
          var age = t - holes[h][2];
          if (age < 0 || age > 1.8) continue;
          for (var b0 = 0; b0 < 22; b0++) {
            var a = b0 * 2.4, out = (3 + hash(b0) * 11) * (1 - Math.exp(-age * 3)), z0 = (2 + hash(b0 * 3) * 2.6) * (1 - age / 1.8);
            soft(pen, 'rbox', holes[h][0] + Math.cos(a) * out, 1 + (16 * hash(b0 * 5) + 5) * age - 13 * age * age, holes[h][1] + Math.sin(a) * out, z0 * 1.3, z0, z0 * 1.3, '#ffffff', 1, 0.5);
          }
        }
        for (var c = 0; c < cells.length; c++) {
          var x = mod(cells[c][0] - off, span) - span / 2, edge = Math.min(1, (span / 2 - Math.abs(x)) / 90);
          if (edge <= 0.02) continue;
          var list = cells[c][2], z = cells[c][1], far = Math.hypot(p[0] + x - e[0], p[2] + z - e[2]), n = far > 380 ? list.length - 3 : list.length, round = far < 340 ? 'rbox' : 'box';
          var swell = Math.sin(t * 0.5 + cells[c][0] * 0.02 + z * 0.013) * 1.6 - (1 - edge) * 14;
          for (var q = 0; q < n; q++) {
            var b = list[q];
            r.pushRaw(round, p[0] + x + b[0], p[1] + b[1] + swell * (q ? 1 : 0.4), p[2] + z + b[2], 0, 0, 0, b[3] * edge, b[4], b[5] * edge, cols[b[6]], 1, 0, 0, 0.45, null, false);
          }
          pen.count += n;
        }
      }
    };
  });

  /* Cumulus standing in it, towers of the stuff. */
  Rigs.register('skywhales_cumulus', function (spec) {
    var n = spec.n || 14, span = 1500, v = 5, heaps = [], cols = TINT.map(Rigs.rgb);
    for (var i = 0; i < n; i++) {
      var s = i * 57.1 + (spec.seed || 0) * 13 + 3, side = i % 2 ? 1 : -1, z = side * (215 + hash(s) * 300), size = 0.75 + hash(s + 1) * 1.25, list = [], y = 0;
      var w = 92 * size, d = 72 * size, tiers = 4 + Math.floor(hash(s + 2) * 4), ox = 0, oz = 0;
      for (var k = 0; k < tiers; k++) {
        var th = (10 + hash(s + 3 + k) * 9) * size;
        list.push([ox, y + th / 2, oz, w, th * 1.2, d, clamp(4 - k, 0, 5)]);
        list.push([ox - w * 0.44, y + th * 0.3, oz + d * 0.2, w * 0.42, th * 0.95, d * 0.6, clamp(5 - k, 0, 5)]);
        list.push([ox + w * 0.42, y + th * 0.2, oz - d * 0.1, w * 0.44, th * 0.85, d * 0.7, clamp(5 - k, 0, 5)]);
        list.push([ox + w * 0.1, y + th * 0.4, oz - side * d * 0.46, w * 0.5, th * 0.8, d * 0.3, clamp(4 - k, 0, 5)]);
        ox += (hash(s + 4 + k) - 0.5) * 30 * size; oz += (hash(s + 5 + k) - 0.5) * 22 * size;
        y += th * 0.86; w *= 0.7 + hash(s + 6 + k) * 0.15; d *= 0.7 + hash(s + 7 + k) * 0.15;
      }
      heaps.push([(i + hash(s + 8) * 0.8) * span / n, -24 + hash(s + 9) * 26, z, list]);
    }
    return {
      radius: 9000,
      draw: function (pen, t) {
        var r = pen.r, off = mod(t * v, span), p = spec.p;
        for (var h = 0; h < heaps.length; h++) {
          var H = heaps[h], x = mod(H[0] - off, span) - span / 2, e = smooth((span / 2 - Math.abs(x)) / 150);
          if (e < 0.03) continue;
          var round = pen.eye && Math.hypot(p[0] + x - pen.eye[0], p[2] + H[2] - pen.eye[2]) > 460 ? 'box' : 'rbox';
          for (var q = 0; q < H[3].length; q++) {
            var b = H[3][q];
            r.pushRaw(round, p[0] + x + b[0] * e, p[1] + H[1] + b[1] * e, p[2] + H[2] + b[2] * e, 0, 0, 0, b[3] * e, b[4] * e, b[5] * e, cols[b[6]], 1, 0, 0, 0.45, null, false);
          }
          pen.count += H[3].length;
        }
      }
    };
  });

  /* Wisps going by at your own height, quicker than the rest: you are moving. */
  Rigs.register('skywhales_wisps', function (spec) {
    var n = spec.n || 24;
    return {
      radius: 9000,
      draw: function (pen, t) {
        var e = pen.eye || [0, 40, 0];
        for (var i = 0; i < n; i++) {
          var v = 17 + hash(i) * 12, x = 180 - mod(t * v + hash(i * 3.1) * 360, 360), k = smooth((180 - Math.abs(x)) / 50), side = i % 2 ? 1 : -1;
          var z = spec.p[2] + side * (24 + hash(i * 5.3) * 170), y = spec.p[1] - 44 + hash(i * 7.7) * 130 + Math.sin(t * 0.4 + i) * 2;
          var gx = Math.round((e[0] - spec.p[0]) / 360) * 360 + spec.p[0], L = 22 + hash(i * 2.3) * 30;
          var clear = smooth((Math.hypot(gx + x - e[0], y - e[1], z - e[2]) - 16) / 24);          // (none in your face)
          soft(pen, 'rbox', gx + x, y, z, L * k, 0.9, 2.6 * k, '#ffffff', 0.24 * k * clear, 0.7);
          soft(pen, 'rbox', gx + x + L * 0.3, y + 0.7, z + 1.1, L * 0.5 * k, 0.8, 1.9 * k, '#fff0e6', 0.24 * k * clear, 0.7);
          soft(pen, 'rbox', gx + x - L * 0.34, y - 0.5, z - 0.8, L * 0.3 * k, 0.6, 1.4 * k, '#ffffff', 0.2 * k * clear, 0.7);
        }
      }
    };
  });

  /* Rays gliding across, a wing beat every so often. */
  Rigs.register('skywhales_rays', function (spec) {
    var n = spec.n || 5;
    return {
      radius: 600,
      draw: function (pen, t) {
        for (var i = 0; i < n; i++) {
          var a = t * (0.05 + 0.015 * hash(i)) + i * TAU / n, R = 150 + 60 * hash(i * 3.3), y = spec.p[1] - 40 + i * 22 + Math.sin(t * 0.4 + i) * 6;
          var f = child(frame([spec.p[0] + Math.cos(a) * R, y, spec.p[2] + Math.sin(a) * R * 0.72], -a, 1.1 + hash(i) * 0.8), [0, 0, 0], 0, 0, 0.18);
          var c = ['#5a68a8', '#7a5a9a', '#4a84a0'][i % 3], flap = Math.sin(t * 1.6 + i * 2) * 0.42;
          pen.part(f, 'box', [0, 0, 0], [4.4, 1.3, 7.2], c);
          pen.part(f, 'box', [0, -0.6, 0], [3.8, 0.5, 6.4], '#f4ead8');
          for (var s = -1; s <= 1; s += 2) {
            var w = child(f, [s * 2, 0, 0.4], 0, 0, s * flap);
            pen.part(w, 'box', [s * 2.4, 0, 0], [4.8, 0.8, 5.6], c);
            var o = child(w, [s * 4.6, 0, -0.4], 0, s * 0.2, s * flap * 0.9);
            pen.part(o, 'box', [s * 1.8, 0, -0.4], [3.8, 0.5, 3.4], shade(c, -0.12));
            pen.part(child(o, [s * 3.6, 0, -0.8], 0, s * 0.35, s * flap * 0.6), 'box', [s * 0.9, 0, 0], [2.0, 0.4, 1.8], c);
            pen.part(f, 'box', [s * 1.4, 0.1, 4.2], [0.8, 0.6, 1.8], shade(c, 0.12));
            pen.part(f, 'box', [s * 1.1, 0.72, -0.6], [0.7, 0.16, 0.9], '#e8ecff');
          }
          var tail = f;
          for (var k = 0; k < 5; k++) {
            tail = child(tail, [0, 0, k ? -2.0 : -3.6], Math.sin(t * 1.4 - k * 0.6 + i) * 0.14, Math.sin(t * 0.9 - k * 0.5 + i) * 0.16, 0);
            pen.part(tail, 'box', [0, 0, -1.0], [0.5 - k * 0.08, 0.4 - k * 0.06, 2.1], shade(c, -0.12));
          }
        }
      }
    };
  });

  /* Gulls, in white and slate, planing on what comes up off the whales. */
  Rigs.register('skywhales_gulls', function (spec) {
    var n = spec.n || 7, R = spec.r || 26, seed = spec.seed || 0;
    return {
      radius: R + 60,
      draw: function (pen, t, ctx) {
        for (var i = 0; i < n; i++) {
          var h = hash(i + seed * 7), w = 0.26 + h * 0.16, a = t * w * (i % 3 ? 1 : -1) + i * TAU / n, r = R * (0.45 + 0.55 * hash(i * 2.7 + seed));
          var y = spec.p[1] + Math.sin(t * 0.5 + i * 2) * 4 + h * 12, dir = i % 3 ? -a : -a + PI;
          var f = child(frame([spec.p[0] + Math.cos(a) * r, y, spec.p[2] + Math.sin(a) * r], dir, 0.8), [0, 0, 0], 0, 0, (i % 3 ? 1 : -1) * 0.34);
          var beat = Math.max(0, Math.sin(t * 0.7 + i * 1.9)), flap = Math.sin(t * 9 + i) * 0.55 * beat + 0.12;
          pen.part(f, 'box', [0, 0, 0], [0.8, 0.8, 2.4], WHITE);
          pen.part(f, 'box', [0, 0.35, 1.4], [0.6, 0.6, 0.8], WHITE);
          pen.part(f, 'box', [0, 0.25, 2.0], [0.2, 0.2, 0.6], '#ffa03a');
          pen.part(f, 'box', [0, 0.1, -1.6], [0.9, 0.14, 0.9], WHITE);
          for (var s = -1; s <= 1; s += 2) {
            var g = child(f, [s * 0.35, 0.25, 0.2], 0, 0, s * flap);
            pen.part(g, 'box', [s * 1.0, 0, 0], [2.0, 0.14, 1.1], '#d4dae4');
            pen.part(child(g, [s * 1.9, 0, 0], 0, s * 0.3, s * -flap * 0.8), 'box', [s * 0.9, 0, -0.1], [1.9, 0.12, 0.8], i % 2 ? '#8a94a8' : '#a4aec0');
          }
        }
      }
    };
  });

  /* The song: notes going up from every whale while it lasts, and the voices. */
  Rigs.register('skywhales_song', function (spec) {
    var mouths = [[-60, 22, 96], [150, 34, 112], [150, 44, 48], [150, 84, 8], [106, 96, -90], [146, 146, -68]], next = 0, turn = 0, quiet = 0;
    return {
      radius: 9000,
      update: function (dt, t, ctx) {
        if (!ctx || !ctx.sound) return;
        if (!voice.on) {                                                           // (between songs one of them calls, now and then)
          if (t < quiet) return;
          if (quiet) ctx.sound('ss_skywhales_voice' + (turn = (turn + 1) % 3), [mouths[turn][0] + spec.p[0], mouths[turn][1], mouths[turn][2] + spec.p[2]], 0.5);
          quiet = t + 15 + 14 * hash(Math.floor(t));
          next = 0;
          return;
        }
        if (t < next) return;
        next = t + 1.7;
        var m = mouths[(turn = (turn + 1) % mouths.length)], e = ctx.viewer && ctx.viewer() ? ctx.viewer().eye : null;
        ctx.sound('ss_skywhales_voice' + (turn % 3), e ? [lerp(e[0], m[0] + spec.p[0], 0.3), lerp(e[1], m[1], 0.3), lerp(e[2], m[2] + spec.p[2], 0.3)] : m, 0.9);
      },
      draw: function (pen, t, ctx) {
        var k = singing(ctx);
        if (k < 0.03) return;
        mouths.forEach(function (m, j) {
          for (var i = 0; i < 7; i++) {
            var u = mod(t * 0.16 + i / 7 + j * 0.13, 1), a = i * 2.4 + j, x = m[0] + spec.p[0] + 6 + u * 26 + Math.sin(t + i) * 3, y = m[1] + u * 46, z = m[2] + spec.p[2] + Math.sin(a) * (5 + u * 16);
            var f = frame([x, y, z], pen.eye ? Math.atan2(pen.eye[0] - x, pen.eye[2] - z) : 0, (1.2 + u) * k), o = { m: 'neon', a: Math.sin(u * PI) * 0.95 }, c = ['#ffe08a', '#ffb0b8', '#a8e8ff', '#d8b0ff'][(i + j) % 4];
            pen.part(f, 'box', [-0.7, -1.2, 0], [1.3, 0.9, 0.5], c, o);
            pen.part(f, 'box', [-0.2, 0.3, 0], [0.26, 3.0, 0.3], c, o);
            if (i % 2) { pen.part(f, 'box', [1.3, -1.0, 0], [1.3, 0.9, 0.5], c, o); pen.part(f, 'box', [1.8, 0.4, 0], [0.26, 3.0, 0.3], c, o); pen.part(f, 'box', [0.8, 1.7, 0], [2.3, 0.6, 0.3], c, o); }
            else pen.part(f, 'box', [0.4, 1.4, 0], [1.1, 0.5, 0.3], c, { m: 'neon', a: o.a, rz: -0.5 });
          }
        });
      }
    };
  });

  // ============================================================== the places
  // ---- Backwater
  Rigs.register('skywhales_smoke', function (spec) {
    var seed = spec.seed || 0;
    return {
      radius: 60,
      draw: function (pen, t) {
        for (var k = 0; k < 7; k++) {
          var u = mod(t * 0.17 + k / 7 + hash(seed), 1), s = 0.8 + u * 2.6;
          // the pod is under way: it all blows astern
          soft(pen, 'rbox', spec.p[0] - u * u * 15 + Math.sin(u * 5 + k) * 0.6, spec.p[1] + u * 8, spec.p[2] + Math.cos(u * 4 + k) * 0.7, s * 1.3, s, s, '#f4e8ee', 0.6 * (1 - u), 0.4);
        }
      }
    };
  });

  Rigs.register('skywhales_bunting', function (spec) {
    var a = spec.p, b = spec.q, L = Math.hypot(b[0] - a[0], b[2] - a[2]), n = Math.max(4, Math.round(L / 1.7)), yaw = Math.atan2(b[0] - a[0], b[2] - a[2]), sag = spec.sag || 2;
    return {
      radius: L,
      draw: function (pen, t) {
        var last = a;
        for (var i = 1; i <= n; i++) {
          var u = i / n, sway = Math.sin(t * 1.7 + u * 5 + (spec.seed || 0)) * 0.25;
          var p = [lerp(a[0], b[0], u) - sway * 0.6, lerp(a[1], b[1], u) - Math.sin(u * PI) * sag, lerp(a[2], b[2], u)];
          pen.rod(last, p, 0.09, WHITE, undefined, 'box');
          var f = child(frame([(last[0] + p[0]) / 2, (last[1] + p[1]) / 2, (last[2] + p[2]) / 2], yaw, 1), [0, -0.08, 0], 0, 0, 0.35 + Math.sin(t * 5 + i * 1.3) * 0.3);
          pen.part(f, 'box', [0, -0.42, 0], [0.08, 0.8, 1.0], QUILT[i % 8]);
          pen.part(f, 'box', [0, -0.98, 0], [0.08, 0.44, 0.5], QUILT[i % 8]);
          last = p;
        }
      }
    };
  });

  Rigs.register('skywhales_washing', function (spec) {
    var a = spec.p, b = spec.q, L = Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]), n = spec.n || 5, yaw = Math.atan2(b[0] - a[0], b[2] - a[2]), seed = spec.seed || 0;
    var kinds = ['shirt', 'sheet', 'socks', 'trousers', 'shirt', 'long'];
    return {
      radius: L + 10,
      draw: function (pen, t) {
        var mid = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 0.5, (a[2] + b[2]) / 2];
        pen.rod(a, mid, 0.09, WHITE, undefined, 'box'); pen.rod(mid, b, 0.09, WHITE, undefined, 'box');
        for (var i = 0; i < n; i++) {
          var u = (i + 0.5) / n, y = lerp(a[1], b[1], u) - (1 - Math.abs(u * 2 - 1)) * 0.5, c = QUILT[Math.floor(hash(i + seed * 5) * 8)], k = kinds[(i + seed) % kinds.length];
          var blow = 0.45 + Math.sin(t * 2.2 + i * 1.1 + seed) * 0.22;
          var f = child(frame([lerp(a[0], b[0], u), y, lerp(a[2], b[2], u)], yaw, 1), [0, 0, 0], 0, 0, Math.sin(yaw) > 0 ? -blow * 0.3 : blow);
          if (k === 'shirt') {
            pen.part(f, 'box', [0, -1.1, 0], [0.14, 2.0, 1.5], c); pen.part(f, 'box', [0, -0.5, 1.1], [0.14, 0.7, 0.9], c, { rx: 0.4 }); pen.part(f, 'box', [0, -0.5, -1.1], [0.14, 0.7, 0.9], c, { rx: -0.4 });
          } else if (k === 'sheet') {
            for (var q = 0; q < 3; q++) pen.part(child(f, [0, -q * 1.0, 0], 0, 0, Math.sin(t * 2.6 + q + i) * 0.14), 'box', [0, -0.55, 0], [0.12, 1.1, 2.3], q % 2 ? shade(c, 0.4) : c);
          } else if (k === 'socks') {
            for (var s = -1; s <= 1; s += 2) { pen.part(f, 'box', [0, -0.6, s * 0.5], [0.16, 1.2, 0.5], c); pen.part(f, 'box', [0, -1.2, s * 0.5 + 0.2], [0.16, 0.4, 0.9], c); }
          } else if (k === 'trousers') {
            pen.part(f, 'box', [0, -0.4, 0], [0.18, 0.8, 1.4], c);
            for (var e = -1; e <= 1; e += 2) pen.part(child(f, [0, -0.7, e * 0.4], 0, 0, Math.sin(t * 3 + e + i) * 0.16), 'box', [0, -0.9, 0], [0.18, 1.9, 0.6], c);
          } else {                                                                 // long red underwear
            pen.part(f, 'box', [0, -1.0, 0], [0.16, 2.0, 1.2], '#dc4634'); pen.part(f, 'box', [0.1, -1.2, 0], [0.06, 1.2, 0.2], WHITE);
            for (var g = -1; g <= 1; g += 2) pen.part(child(f, [0, -1.9, g * 0.36], 0, 0, Math.sin(t * 3.4 + g) * 0.2), 'box', [0, -0.9, 0], [0.16, 1.9, 0.5], '#dc4634');
          }
        }
      }
    };
  });

  /* Streamers on a pole, each a remora as long as you are, swimming in the wind. */
  Rigs.register('skywhales_streamers', function (spec) {
    var cs = [['#dc4634', '#fff6e8'], ['#3274c8', '#f8c03a'], ['#2ea69c', '#ffd0e0'], ['#f088a0', '#fff6e8']], n = spec.n || 3;
    return {
      radius: 50,
      draw: function (pen, t) {
        for (var i = 0; i < n; i++) {
          var f = child(frame([spec.p[0], spec.p[1] - i * 2.7, spec.p[2]], -PI / 2, 1), [0, 0, 0.3], 0.12, Math.sin(t * 0.7 + i) * 0.2, 0), c = cs[(i + (spec.seed || 0)) % 4], w = 1.7;
          for (var k = 0; k < 6; k++) {
            f = child(f, [0, 0, k ? 1.15 : 0], 0.03 + Math.sin(t * 3.6 - k * 0.8 + i * 2) * 0.13, Math.sin(t * 2.7 - k * 0.7 + i) * 0.2, 0);
            pen.part(f, 'box', [0, 0, 0.6], [w * 0.62, w, 1.22], k % 2 ? c[1] : c[0]);
            if (k === 0) {
              for (var s = -1; s <= 1; s += 2) { pen.part(f, 'box', [s * w * 0.32, w * 0.14, 0.66], [0.1, 0.56, 0.56], '#fffdf4'); pen.part(f, 'box', [s * w * 0.36, w * 0.14, 0.6], [0.1, 0.28, 0.28], INK); }
              pen.part(f, 'box', [0, 0, 0], [w * 0.72, w * 1.1, 0.16], BRASS, { m: 'metal' });
            }
            if (k === 2) pen.part(f, 'box', [0, w * 0.62, 0.5], [0.12, 0.7, 1.3], c[1], { rx: -0.3 });
            w *= 0.84;
          }
          for (var e = -1; e <= 1; e += 2) pen.part(child(f, [0, 0, 1.1], e * 0.5, 0, 0), 'box', [0, e * 0.3, 0.5], [0.16, 0.5, 1.3], c[0]);
        }
      }
    };
  });

  /* His breath, warm on the cold up there, rolling out of his mouth. */
  Rigs.register('skywhales_sigh', function (spec) {
    return {
      radius: 90,
      draw: function (pen, t) {
        var k = Math.pow(Math.max(0, Math.sin(t * 0.55)), 2);
        for (var i = 0; i < 22; i++) {
          var u = mod(t * 0.16 + i / 22, 1), s = (2 + 6 * u) * (0.4 + 0.6 * k);
          soft(pen, 'rbox', spec.p[0] - 8 + u * 44, spec.p[1] + Math.sin(i * 2.4) * 6 + u * 9, spec.p[2] + Math.cos(i * 2.4) * (12 + u * 12), s * 1.4, s * 0.8, s * 1.2, '#ffe6e0', 0.3 * (1 - u) * (0.25 + k), 0.6);
        }
      }
    };
  });

  /* A vane in the shape of what everybody here is thinking about. */
  Rigs.register('skywhales_vane', function (spec) {
    return {
      radius: 40,
      draw: function (pen, t) {
        var f = frame(spec.p, 0, 1), g = child(f, [0, 3.0, 0], 0, PI / 2 + Math.sin(t * 0.5 + (spec.seed || 0)) * 0.5 + Math.sin(t * 1.9) * 0.08, 0), c = { m: 'metal' };
        pen.part(f, 'box', [0, 1.4, 0], [0.24, 2.8, 0.24], IRON, c);
        for (var i = 0; i < 2; i++) pen.part(f, 'box', [0, 1.5, 0], i ? [2.2, 0.16, 0.16] : [0.16, 0.16, 2.2], IRON, c);
        pen.part(g, 'box', [0, 0.7, 0.9], [0.24, 1.5, 2.6], BRASS, c); pen.part(g, 'box', [0, 0.6, 2.5], [0.24, 1.0, 0.8], BRASS, c);
        pen.part(g, 'box', [0, 0.6, -0.9], [0.2, 0.7, 1.4], BRASS, c); pen.part(g, 'box', [0, 1.1, -1.8], [0.2, 0.5, 0.9], BRASS, { m: 'metal', rx: 0.7 }); pen.part(g, 'box', [0, 0.3, -1.8], [0.2, 0.5, 0.9], BRASS, { m: 'metal', rx: -0.7 });
        pen.part(g, 'box', [0, 2.0, 1.2], [0.16, 1.0, 0.16], BRASS, c); pen.part(g, 'box', [0, 2.5, 1.0], [0.16, 0.16, 0.9], BRASS, c);
      }
    };
  });

  Rigs.register('skywhales_drip', function (spec) {
    return {
      radius: 20,
      draw: function (pen, t) {
        var u = mod(t * 0.8, 1), y = -spec.fall * u * u * 1.0;
        if (u < 0.95) soft(pen, 'box', spec.p[0], spec.p[1] + y, spec.p[2], 0.22, 0.3, 0.22, '#8ad8f8', 1, 0.3);
        var v = mod(t * 0.8 + 0.05, 1);
        soft(pen, 'box', spec.p[0], spec.p[1] - spec.fall + 0.05, spec.p[2], 0.4 + v * 1.8, 0.05, 0.4 + v * 1.8, '#e8fbff', 0.7 * (1 - v), 0.3);
      }
    };
  });

  Rigs.register('skywhales_hoist', function (spec) {
    return {
      radius: 30,
      draw: function (pen, t) {
        var u = 0.5 + 0.5 * Math.sin(t * 0.35 + (spec.seed || 0)), d = 1.6 + (spec.drop || 6) * smooth(u), p = spec.p, sw = Math.sin(t * 1.1) * 0.06;
        var f = child(frame(p, 0, 1), [0, 0, 0], sw, 0, 0);
        pen.part(f, 'box', [0, -d / 2, 0], [0.12, d, 0.12], '#e8dcc0');
        pen.part(f, 'box', [0, -0.2, 0], [0.9, 0.7, 0.4], IRON, { m: 'metal', rx: t * 0.4 });
        pen.part(f, 'box', [0, -d - 0.9, 0], [2.0, 1.8, 2.0], '#c98a50');
        for (var i = 0; i < 3; i++) pen.part(f, 'box', [0, -d - 0.3 - i * 0.6, 0], [2.1, 0.2, 2.1], PLANK_D);
        for (var k = 0; k < 4; k++) pen.part(f, 'star', [Math.sin(k * 2) * 0.5, -d + 0.2, Math.cos(k * 2) * 0.5], [0.9, 0.9, 0.3], '#fff0a8', { m: 'neon', rx: -1.1, ry: k });
      }
    };
  });

  Rigs.register('skywhales_net', function (spec) {
    var a = spec.p, b = spec.q, n = 9, D = spec.drop || 4;
    return {
      radius: 20,
      draw: function (pen, t) {
        for (var i = 0; i <= n; i++) {
          var u = i / n, x = lerp(a[0], b[0], u), z = lerp(a[2], b[2], u), d = D * (0.7 + 0.3 * Math.sin(u * PI)), s = Math.sin(t * 1.1 + u * 4) * 0.2;
          pen.rod([x, a[1], z], [x, a[1] - d, z + s], 0.07, '#e8dcc0', undefined, 'box');
          if (i < n) {
            var x1 = lerp(a[0], b[0], (i + 1) / n), z1 = lerp(a[2], b[2], (i + 1) / n);
            for (var k = 1; k < 5; k++) pen.rod([x, a[1] - d * k / 4.4, z + s * k / 4], [x1, a[1] - d * k / 4.4, z1 + s * k / 4], 0.06, '#e8dcc0', undefined, 'box');
          }
          if (i % 3 === 1) soft(pen, 'box', x, a[1] - d, z + s, 0.6, 0.6, 0.6, i % 2 ? '#ff8a3a' : '#f8c03a', 1, 0.2);
        }
      }
    };
  });

  /* The harbour cat, asleep on a parapet, who opens one eye for nobody. */
  Rigs.register('skywhales_cat', function (spec) {
    return {
      radius: 40, blocks: true,
      draw: function (pen, t, ctx) {
        var f = frame(spec.p, spec.yaw || 0, 1), br = 1 + Math.sin(t * 1.4) * 0.03, c = '#f09a4a', d = '#d07a30';
        pen.part(f, 'box', [0, 0.55 * br, 0], [1.3, 1.1 * br, 2.6], c);
        for (var i = 0; i < 3; i++) pen.part(f, 'box', [0, 0.57 * br, -0.8 + i * 0.7], [1.34, 1.1 * br, 0.24], d);
        var h = child(f, [0.2, 0.7, 1.5], 0.25, 0.3, 0);
        pen.part(h, 'box', [0, 0, 0], [1.1, 0.95, 1.0], c);
        for (var s = -1; s <= 1; s += 2) {
          pen.part(h, 'box', [s * 0.35, 0.62 + (mod(t * 0.3 + s, 4) < 0.15 ? -0.12 : 0), 0], [0.32, 0.4, 0.18], d);
          pen.part(h, 'box', [s * 0.27, 0.06, 0.51], [0.26, 0.07, 0.04], INK);
        }
        pen.part(h, 'box', [0, -0.12, 0.54], [0.2, 0.14, 0.08], '#ff9ab0');
        var tail = child(f, [0.5, 0.4, -1.3], 0, 0.5, 0);
        for (var k = 0; k < 4; k++) { pen.part(tail, 'box', [0, 0, -0.35], [0.3, 0.3, 0.8], k === 3 ? WHITE : c); tail = child(tail, [0, 0, -0.7], 0, 0.55 + Math.sin(t * 0.8 - k * 0.7) * 0.25, 0); }
      }
    };
  });

  Rigs.register('skywhales_hens', function (spec) {
    var n = spec.n || 3, R = spec.r || 2.5, seed = spec.seed || 0;
    return {
      radius: 30, blocks: true,
      draw: function (pen, t) {
        for (var i = 0; i < n; i++) {
          var q = t * 0.23 + i * 2.1 + seed, step = Math.floor(q), u = q - step, a = hash(step + i * 7 + seed) * TAU, b = hash(step + 1 + i * 7 + seed) * TAU, go = smooth((u - 0.6) / 0.4);
          var ra = R * (0.4 + 0.6 * hash(step * 3 + i)), rb = R * (0.4 + 0.6 * hash(step * 3 + 3 + i));
          var x0 = Math.cos(a) * ra, z0 = Math.sin(a) * ra, x1 = Math.cos(b) * rb, z1 = Math.sin(b) * rb;
          var f = frame([spec.p[0] + lerp(x0, x1, go), spec.p[1], spec.p[2] + lerp(z0, z1, go)], Math.atan2(x1 - x0, z1 - z0), 1), walk = go > 0 && go < 1 ? Math.sin(t * 16) : 0;
          var c = ['#fff6e8', '#c8743a', '#4a4a58'][i % 3], peck = u < 0.55 ? Math.max(0, Math.sin(t * 5 + i * 2)) : 0;
          pen.part(f, 'box', [0, 1.05, 0], [1.0, 0.95, 1.5], c);
          pen.part(f, 'box', [0, 1.5, -0.8], [0.7, 0.8, 0.5], shade(c, -0.12), { rx: -0.4 });
          for (var s = -1; s <= 1; s += 2) { pen.part(f, 'box', [s * 0.54, 1.1, -0.05], [0.14, 0.6, 1.0], shade(c, -0.1)); pen.part(child(f, [s * 0.25, 0.6, 0], s * walk * 0.6, 0, 0), 'box', [0, -0.3, 0], [0.12, 0.6, 0.12], '#ffb03a'); }
          var h = child(f, [0, 1.4, 0.6], peck * 1.5, 0, 0);
          pen.part(h, 'box', [0, 0.45, 0.1], [0.5, 1.0, 0.5], c); pen.part(h, 'box', [0, 0.75, 0.46], [0.18, 0.16, 0.36], '#ffb03a');
          pen.part(h, 'box', [0, 1.05, 0.1], [0.12, 0.3, 0.4], RED); pen.part(h, 'box', [0, 0.5, 0.42], [0.14, 0.26, 0.12], RED);
        }
      }
    };
  });

  /* The mill's works, over the heads of whoever runs through it. */
  Rigs.register('skywhales_gears', function (spec) {
    function gear(pen, f, r, n, c, turn) {
      pen.part(child(f, [0, 0, 0], 0, 0, turn), 'box', [0, 0, 0], [r * 1.5, r * 1.5, 0.5], c);
      pen.part(child(f, [0, 0, 0], 0, 0, turn + PI / 4), 'box', [0, 0, 0], [r * 1.5, r * 1.5, 0.44], shade(c, -0.1));
      for (var i = 0; i < n; i++) { var a = turn + i * TAU / n; pen.part(f, 'box', [Math.cos(a) * r, Math.sin(a) * r, 0], [0.7, 0.5, 0.56], shade(c, 0.12), { rz: a }); }
      pen.part(f, 'box', [0, 0, 0], [0.6, 0.6, 1.4], IRON, { rz: turn });
    }
    return {
      radius: 30,
      draw: function (pen, t) {
        var w = t * 0.9, f = frame(spec.p, PI / 2, 1);
        gear(pen, child(f, [-2.0, 0, -5.4], 0, 0, 0), 1.7, 12, '#c98a50', w);
        gear(pen, child(f, [1.1, 0.1, -5.4], 0, 0, 0), 1.2, 8, BRASS, -w * 1.5 + 0.2);
        pen.rod([spec.p[0] - 6.2, spec.p[1], spec.p[2]], [spec.p[0] + 6.2, spec.p[1], spec.p[2]], 0.5, PLANK_D, undefined, 'box');
        gear(pen, child(f, [0, 0, 4.6], 0, 0, 0), 2.0, 14, '#c98a50', w);
      }
    };
  });

  // ---- Tilda
  Rigs.register('skywhales_raywing', function (spec) {
    var s = spec.side || 1;
    return {
      radius: 30,
      draw: function (pen, t, ctx) {
        var f = frame(spec.p, 0, 1), w = 13.4, sing = singing(ctx);
        for (var k = 0; k < 4; k++) {
          f = child(f, [0, 0, 0], s * (0.1 + Math.sin(t * 0.9 - k * 0.8) * (0.2 + sing * 0.1)), 0, 0);
          pen.part(f, 'box', [-k * 0.7, 0, s * 1.9], [w, 1.4 - k * 0.24, 4.0], k % 2 ? '#3f4a7c' : spec.skin, { st: k < 2 ? 1 : 0 });
          pen.part(f, 'box', [-k * 0.7, -0.8 + k * 0.1, s * 1.9], [w * 0.88, 0.3, 3.8], spec.under);
          if (k < 3) pen.part(f, 'box', [w * 0.2 - k, 0.72 - k * 0.12, s * 1.8], [0.9, 0.08, 0.9], '#e8ecff');
          f = child(f, [0, 0, s * 3.8], 0, 0, 0);
          w *= 0.74;
        }
      }
    };
  });
  Rigs.register('skywhales_raytail', function (spec) {
    var n = 8, L = (spec.len || 20) / n;
    return {
      radius: 40,
      draw: function (pen, t) {
        var f = child(frame(spec.p, -PI / 2, 1), [0, 0, 0], 0.35, 0, 0);
        for (var k = 0; k < n; k++) {
          pen.part(f, 'box', [0, 0, L / 2], [1.3 - k * 0.13, 1.0 - k * 0.1, L * 1.04], k % 2 ? shade(spec.skin, 0.1) : spec.skin);
          if (k === 1) pen.part(f, 'box', [0, 0.9, 0.6], [0.2, 1.1, 0.4], WHITE, { rx: 0.5 });
          f = child(f, [0, 0, L], 0.04 + Math.sin(t * 0.9 - k * 0.6) * 0.09, Math.sin(t * 0.6 - k * 0.5) * 0.14, 0);
        }
      }
    };
  });
  Rigs.register('skywhales_beacon', function (spec) {
    return {
      radius: 60,
      draw: function (pen, t) {
        var on = mod(t * 0.9 + (spec.seed || 0) * 0.13, 1) < 0.5, f = frame(spec.p, 0, 1);
        pen.part(f, 'sph', [0, 0.9, 0], [2.0, 2.0, 2.0], on ? '#ffb02a' : '#c87a1a', { m: on ? 'neon' : 'glass' });
        if (on) pen.part(f, 'sph', [0, 0.9, 0], [3.4, 3.4, 3.4], '#ffc85a', { m: 'neon', a: 0.22 });
      }
    };
  });

  // ---- the lighthouse
  Rigs.register('skywhales_lifebuoy', function (spec) {
    return {
      radius: 30,
      draw: function (pen, t) {
        var f = child(frame(spec.p, 0, 1), [0, 0, 0], 0, 0, Math.sin(t * 1.3) * 0.12);
        for (var i = 0; i < 12; i++) { var a = i * TAU / 12; pen.part(f, 'box', [Math.cos(a) * 1.0, -0.9 + Math.sin(a) * 1.0, -0.1], [0.56, 0.5, 0.4], i % 3 ? WHITE : RED, { rz: a }); }
      }
    };
  });
  Rigs.register('skywhales_kettle', function (spec) {
    return {
      radius: 24,
      draw: function (pen, t) {
        var f = frame([spec.p[0], spec.p[1] + Math.abs(Math.sin(t * 17)) * 0.05, spec.p[2]], 0.5, 1);
        pen.part(f, 'box', [0, 0.5, 0], [1.1, 0.9, 1.1], '#4aa8d8'); pen.part(f, 'box', [0, 1.05, 0], [0.5, 0.2, 0.5], '#4aa8d8'); pen.part(f, 'box', [0.8, 0.6, 0], [0.6, 0.2, 0.2], '#4aa8d8', { rz: 0.6 });
        for (var i = 0; i < 4; i++) { var u = mod(t * 0.8 + i / 4, 1); soft(pen, 'rbox', spec.p[0] + 1 + u * 0.6, spec.p[1] + 1 + u * 2.4, spec.p[2] - 0.5, 0.3 + u * 0.8, 0.3 + u * 0.7, 0.3 + u * 0.8, '#ffffff', 0.6 * (1 - u), 0.4); }
      }
    };
  });
  /* The weight on its chain that turns the lamp: down it goes, and somebody winds it up. */
  Rigs.register('skywhales_weight', function (spec) {
    return {
      radius: 40,
      draw: function (pen, t) {
        var u = mod(t / 46, 1), k = u < 0.86 ? u / 0.86 : 1 - smooth((u - 0.86) / 0.14), y = lerp(spec.p[1] - 5, spec.low, k), p = spec.p, sw = Math.sin(t * 1.5) * 0.03;
        var f = child(frame(p, 0, 1), [0, 0, 0], sw, 0, sw * 0.7), d = p[1] - y;
        for (var i = 0; i * 1.1 < d; i++) pen.part(f, 'box', [0, -i * 1.1 - 0.5, 0], i % 2 ? [0.44, 0.9, 0.14] : [0.14, 0.9, 0.44], BRASS, { m: 'metal' });
        pen.part(f, 'box', [0, -d - 1.8, 0], [2.4, 3.2, 2.4], '#6a7488', { m: 'metal' }); pen.part(f, 'box', [0, -d - 1.8, 0], [2.6, 0.4, 2.6], BRASS, { m: 'metal' });
        pen.part(f, 'box', [0, -0.3, 0], [2.8, 0.9, 0.9], '#8a94a6', { m: 'metal', rx: -k * 40 });
      }
    };
  });
  /* The light.  Two beams going round, through whatever cloud there is. */
  Rigs.register('skywhales_beam', function (spec) {
    return {
      radius: 400,
      draw: function (pen, t, ctx) {
        var w = t * 0.55, L = spec.len || 200, p = spec.p, f = child(frame(p, 0, 1), [0, 0, 0], 0, w, 0), k = singing(ctx);
        pen.part(f, 'box', [0, 0, 0], [3.6, 4.4, 1.6], '#fff6c8', { m: 'neon' });
        for (var s = -1; s <= 1; s += 2) {
          for (var i = 0; i < 4; i++) pen.part(f, 'box', [0, 0, s * (1.4 + i * 0.4)], [4.6 - i, 4.8 - i, 0.3], '#bfeaff', { m: 'glass', a: 0.5 });
          // (a cone stands on its base: laid over, its point at the lamp)
          [[0.16, 0.11], [0.26, 0.07], [0.08, 0.16]].forEach(function (b) {
            pen.part(f, 'cone', [0, 0, s * L / 2], [L * b[0], L, L * b[0] * 0.7], '#fff0b0', { m: 'neon', a: b[1] * (1 + k * 0.5), rx: s * -PI / 2 });
          });
        }
        pen.part(frame(p, 0, 1), 'box', [0, -3.4, 0], [5, 1.4, 5], BRASS, { m: 'metal' });
      }
    };
  });
  Rigs.register('skywhales_telescope', function (spec) {
    var yaw = spec.yaw || 0;
    return {
      radius: 40,
      update: function (dt, t, ctx) { yaw = Rigs.approachAngle(yaw, (spec.yaw || 0) + Math.sin(t * 0.12) * 0.7, 1, dt); },
      draw: function (pen, t) {
        var f = frame(spec.p, 0, 1);
        for (var i = 0; i < 3; i++) { var a = i * TAU / 3; pen.part(child(f, [Math.cos(a) * 0.9, 1.8, Math.sin(a) * 0.9], Math.sin(a) * -0.26, 0, Math.cos(a) * 0.26), 'box', [0, 0, 0], [0.24, 3.8, 0.24], PLANK_D); }
        var g = child(f, [0, 4.2, 0], -0.22, yaw, 0);
        pen.part(g, 'box', [0, 0, 0.6], [0.9, 0.9, 3.4], BRASS, { m: 'metal' }); pen.part(g, 'box', [0, 0, 2.9], [1.2, 1.2, 1.4], '#c8864a'); pen.part(g, 'box', [0, 0, 3.62], [0.9, 0.9, 0.08], '#bfeaff', { m: 'neon' }); pen.part(g, 'box', [0, 0, -1.4], [0.6, 0.6, 0.8], INK);
      }
    };
  });

  // ---- Mumble
  Rigs.register('skywhales_zzz', function (spec) {
    return {
      radius: 60,
      draw: function (pen, t) {
        for (var i = 0; i < 4; i++) {
          var u = mod(t * 0.13 + i / 4, 1), s = 0.7 + u * 2.4, p = [spec.p[0] + 4 + u * 7 + Math.sin(u * 7) * 2, spec.p[1] + 6 + u * 24, spec.p[2] + Math.cos(u * 6) * 2];
          var f = child(frame(p, pen.eye ? Math.atan2(pen.eye[0] - p[0], pen.eye[2] - p[2]) : 0, s), [0, 0, 0], 0, 0, Math.sin(t + i) * 0.2), o = { m: 'neon', a: Math.sin(u * PI) };
          pen.part(f, 'box', [0, 1, 0], [2.2, 0.5, 0.5], '#e8dcff', o); pen.part(f, 'box', [0, -1, 0], [2.2, 0.5, 0.5], '#e8dcff', o); pen.part(f, 'box', [0, 0, 0], [2.4, 0.5, 0.48], '#e8dcff', { m: 'neon', a: o.a, rz: 0.78 });
        }
      }
    };
  });
  Rigs.register('skywhales_bobble', function (spec) {
    return {
      radius: 40,
      draw: function (pen, t) {
        var f = frame(spec.p, 0, 1), c = ['#fdf8ee', '#5a86d8'], w = 6.4;
        for (var k = 0; k < 4; k++) {
          f = child(f, [k ? 2.6 : 0, 0, k ? -0.4 : 0], Math.sin(t * 1.1 - k * 0.5) * 0.08, Math.sin(t * 0.8 - k * 0.6) * 0.1, -0.42 + Math.sin(t * 1.1 - k * 0.6) * 0.1);
          pen.part(f, 'box', [1.4, 0, 0], [3.0, w * 0.8, w], c[k % 2]); w *= 0.78;
        }
        f = child(f, [3.4, 0, 0], 0, 0, 0);
        pen.part(f, 'box', [1.2, 0, 0], [4.4, 4.4, 4.4], '#ffd23a', { rx: 0.5, ry: 0.4 }); pen.part(f, 'box', [1.2, 0, 0], [4.2, 4.2, 4.2], '#ffe27a', { rz: 0.7 });
      }
    };
  });
  /* His alarm clock.  It is set for Thursday. */
  Rigs.register('skywhales_alarm', function (spec) {
    var FIG_ = FIG;
    return {
      radius: 40,
      draw: function (pen, t) {
        var ring = mod(t, 23) < 1.6, f = child(frame(spec.p, PI, 1), [0, 0, 0], 0, 0, ring ? Math.sin(t * 60) * 0.06 : 0);
        pen.part(f, 'box', [0, 2.0, 0], [3.6, 3.6, 1.6], RED); pen.part(f, 'box', [0, 2.0, 0.84], [2.9, 2.9, 0.1], '#fffaf0');
        for (var s = -1; s <= 1; s += 2) { pen.part(f, 'box', [s * 1.2, 0.15, 0], [0.5, 0.7, 0.9], INK); pen.part(f, 'box', [s * 1.1, 4.1, 0], [1.5, 0.9, 1.5], BRASS, { m: 'metal', rz: s * -0.35 }); }
        pen.part(child(f, [0, 4.0, 0], 0, 0, ring ? Math.sin(t * 40) * 0.5 : 0), 'box', [0, 0.5, 0], [0.2, 1.0, 0.2], INK);
        for (var i = 0; i < 12; i++) { var a = i * TAU / 12; pen.part(f, 'box', [Math.sin(a) * 1.2, 2.0 + Math.cos(a) * 1.2, 0.92], [0.14, 0.14, 0.06], INK); }
        pen.part(child(f, [0, 2.0, 0.96], 0, 0, -t * TAU / 60), 'box', [0, 0.5, 0], [0.08, 1.1, 0.04], RED);
        pen.part(child(f, [0, 2.0, 0.94], 0, 0, -1.9), 'box', [0, 0.4, 0], [0.16, 0.8, 0.04], INK);
      }
    };
  });

  // ---- lamps of every kind
  Rigs.register('skywhales_lantern', function (spec) {
    var d = spec.drop || 2, seed = spec.seed || 0;
    return {
      radius: 40,
      draw: function (pen, t) {
        var a = Math.sin(t * 1.2 + seed) * 0.07, f = spec.post ? frame(spec.p, 0, 1) : child(frame(spec.p, 0, 1), [0, 0, 0], a, 0, a * 0.6), c = spec.col || WARM, y = spec.post ? 0.9 : -d;
        if (!spec.post) pen.part(f, 'box', [0, -d / 2 + 0.4, 0], [0.1, d - 0.6, 0.1], IRON);
        pen.part(f, 'box', [0, y + 0.75, 0], [1.3, 0.22, 1.3], IRON, { m: 'metal' }); pen.part(f, 'box', [0, y + 1.0, 0], [0.7, 0.3, 0.7], IRON, { m: 'metal' }); pen.part(f, 'box', [0, y - 0.7, 0], [1.3, 0.22, 1.3], IRON, { m: 'metal' });
        pen.part(f, 'box', [0, y, 0], [0.9, 1.2, 0.9], c, { m: 'neon' });
        pen.part(f, 'box', [0, y, 0], [2.4 + Math.sin(t * 7 + seed) * 0.12, 2.6, 2.4], c, { m: 'neon', a: 0.14 });
        for (var s = 0; s < 4; s++) pen.part(f, 'box', [s < 2 ? -0.55 : 0.55, y, s % 2 ? -0.55 : 0.55], [0.12, 1.3, 0.12], IRON);
      }
    };
  });
  Rigs.register('skywhales_lights', function (spec) {
    var a = spec.p, b = spec.q, L = Math.hypot(b[0] - a[0], b[2] - a[2]), n = Math.round(L / 1.1);
    return {
      radius: L + 10,
      draw: function (pen, t) {
        var last = a;
        for (var i = 1; i <= n; i++) {
          var u = i / n, p = [lerp(a[0], b[0], u), lerp(a[1], b[1], u) - Math.sin(u * PI) * (spec.sag || 1), lerp(a[2], b[2], u) + Math.sin(t * 1.2 + u * 4) * 0.12];
          pen.rod(last, p, 0.07, INK, undefined, 'box');
          var on = 0.6 + 0.4 * Math.sin(t * 3 + i * 1.9);
          soft(pen, 'box', p[0], p[1] - 0.32, p[2], 0.42, 0.5, 0.42, ['#ffd86a', '#ff9a8a', '#a8e8ff', '#d8b0ff'][i % 4], 1, on, 2);
          soft(pen, 'box', p[0], p[1] - 0.32, p[2], 1.1, 1.1, 1.1, ['#ffd86a', '#ff9a8a', '#a8e8ff', '#d8b0ff'][i % 4], 0.16 * on, 1, 2);
          last = p;
        }
      }
    };
  });

  // ---- Old Bones
  Rigs.register('skywhales_flutter', function (spec) {
    var n = spec.n || 8, R = spec.r || 10;
    return {
      radius: R + 30, blocks: true,
      draw: function (pen, t) {
        for (var i = 0; i < n; i++) {
          var a = t * (0.3 + hash(i) * 0.3) + i * 2.4, r = R * (0.3 + 0.7 * hash(i * 3.1)), p = [spec.p[0] + Math.cos(a) * r * 1.6, spec.p[1] + Math.sin(t * 0.9 + i * 2) * 4 + Math.sin(t * 6 + i) * 0.4, spec.p[2] + Math.sin(a) * r];
          var f = frame(p, -a, 0.8), w = Math.sin(t * 13 + i * 2) * 0.9, c = ['#9af0ff', '#ffd0f0', '#fff0a8', '#c8b8ff'][i % 4];
          pen.part(f, 'box', [0, 0, 0], [0.14, 0.14, 0.9], INK);
          for (var s = -1; s <= 1; s += 2) { var g = child(f, [0, 0, 0], 0, 0, s * w); pen.part(g, 'box', [s * 0.6, 0, 0.15], [1.1, 0.06, 0.9], c, { m: 'neon' }); pen.part(g, 'box', [s * 0.45, 0, -0.5], [0.8, 0.06, 0.6], c, { m: 'neon' }); }
        }
      }
    };
  });
  Rigs.register('skywhales_windsock', function (spec) {
    return {
      radius: 40,
      draw: function (pen, t) {
        var f = frame(spec.p, -PI / 2, 1);
        for (var k = 0; k < 6; k++) { f = child(f, [0, 0, k ? 1.4 : 0], 0.1 + Math.sin(t * 5 - k * 0.9) * 0.1, Math.sin(t * 3.2 - k * 0.7) * 0.12, 0); pen.part(f, 'box', [0, 0, 0.7], [1.5 - k * 0.16, 1.5 - k * 0.16, 1.45], k % 2 ? WHITE : '#ff7a3a'); }
      }
    };
  });

  // ---- Thunder
  /* Light running in his walls, and forks of it from one side to the other. */
  Rigs.register('skywhales_lightning', function (spec) {
    var x0 = spec.x0, x1 = spec.x1, H = spec.half || 8, said = -1;
    return {
      radius: 140,
      draw: function (pen, t, ctx) {
        var p = spec.p, bx = p[0] - 30, e, i, k;
        for (e = 0; e < 4; e++) {                                                  // veins, lit in a run from tail to head
          for (i = 0; i < 20; i++) {
            var u = i / 20, x = bx + lerp(x0, x1, u), on = Math.max(0, Math.sin((u * 5 - t * 1.7 + e * 0.9) * TAU / 2)), yy = p[1] + u * 5 - 2 + (e < 2 ? 7.4 : -7.4) + Math.sin(i * 2.1 + e) * 0.7;
            if (on < 0.2) continue;
            soft(pen, 'box', x, yy, p[2] + (e % 2 ? 1 : -1) * (H + 0.1), (x1 - x0) / 20, 0.3 + on * 0.3, 0.3, e % 2 ? '#c8f0ff' : '#fff6b0', on, 1, 2);
          }
        }
        var n = Math.floor(t / 1.9), v = t / 1.9 - n;
        if (v < 0.2) {
          var at = lerp(x0 + 10, x1 - 6, hash(n)), y = p[1] + 7 + (at + 34) * 0.03, z = -H, col = '#fffbe0', flick = mod(t * 24, 1) > 0.3 ? 1 : 0.3, last = [bx + at, y, p[2] + z];
          for (k = 1; k <= 7; k++) {
            var q = [bx + at + (hash(n * 7 + k) - 0.5) * 7, y - k * 1.9 + (hash(n * 3 + k) - 0.5) * 3, p[2] + lerp(-H, H, k / 7)];
            pen.rod(last, q, 0.5, col, { m: 'neon', a: flick }, 'box'); pen.rod(last, q, 1.5, '#a8d8ff', { m: 'neon', a: 0.25 * flick }, 'box');
            last = q;
          }
          if (said !== n) { said = n; if (ctx && ctx.sound) ctx.sound('ss_skywhales_crack', [bx + at, y, p[2]], 0.8); }
        }
        for (i = 0; i < 24; i++) {                                                 // sparks adrift
          var w = mod(t * 0.5 + hash(i * 3.3), 1);
          soft(pen, 'box', bx + lerp(x0, x1, mod(hash(i) + t * 0.12, 1)), p[1] + (hash(i * 5.1) - 0.5) * 14, p[2] + (hash(i * 7.7) - 0.5) * 15, 0.3, 0.3, 0.3, '#fff6b0', Math.sin(w * PI), 1, 2);
        }
      }
    };
  });
  Rigs.register('skywhales_rain', function (spec) {
    var n = 90, D = spec.drop || 60;
    return {
      radius: 160,
      draw: function (pen, t, ctx) {
        for (var i = 0; i < n; i++) {
          var u = mod(t * (0.8 + hash(i) * 0.4) + hash(i * 3.7), 1), x = spec.p[0] - 30 + lerp(spec.x0, spec.x1, hash(i * 1.9)), z = spec.p[2] + (hash(i * 5.3) - 0.5) * 2 * spec.half;
          soft(pen, 'box', x - u * 12, spec.p[1] - u * D, z, 0.14, 4.6, 0.14, '#a8b8f0', 0.7 * (1 - u * u), 0.5);
        }
        var m = Math.floor(t / 3.7), v = t / 3.7 - m;                             // and a bolt down into the cloud
        if (v < 0.07) {
          var bx = spec.p[0] - 30 + lerp(spec.x0 + 20, spec.x1 - 20, hash(m * 3)), last = [bx, spec.p[1], spec.p[2]];
          for (var k = 1; k < 9; k++) { var q = [bx + (hash(m + k * 7) - 0.5) * 12, spec.p[1] - k * D / 8, spec.p[2] + (hash(m * 5 + k) - 0.5) * 12]; pen.rod(last, q, 1.0, '#fffbe0', { m: 'neon' }, 'box'); last = q; }
        }
      }
    };
  });

  // ---- inside the Old One
  Rigs.register('skywhales_krill', function (spec) {
    var n = spec.n || 24, v = spec.v || 2;
    return {
      radius: Math.max(spec.dx, spec.dz) + 40,
      draw: function (pen, t, ctx) {
        var k = singing(ctx);
        for (var i = 0; i < n; i++) {
          var x = spec.p[0] + spec.dx * (1 - mod(hash(i) * 2 + t * v / spec.dx * (0.5 + hash(i * 2.3)), 2)), z = spec.p[2] + spec.dz * (hash(i * 3.7) * 2 - 1) + Math.sin(t * 1.3 + i) * 0.7;
          var y = spec.p[1] + Math.abs(Math.sin(t * 1.9 + i * 1.3)) * (1.0 + k * 2.4), on = 0.55 + 0.45 * Math.sin(t * 2.7 + i * 2.1), c = i % 4 ? '#8afff0' : '#ffc0a0';
          soft(pen, 'box', x, y, z, 0.8, 0.28, 0.28, c, 1, 1, 2);
          soft(pen, 'box', x - 0.5, y + 0.05, z, 0.3, 0.2, 0.5, c, on, 1, 2);
          soft(pen, 'box', x, y, z, 1.7, 1.1, 1.1, c, 0.16 * on, 1, 2);
        }
      }
    };
  });
  /* A curtain of baleen, swinging as he breathes. */
  Rigs.register('skywhales_baleen', function (spec) {
    var n = spec.n || 10, H = spec.half || 12, D = spec.drop || 8, seed = spec.seed || 0;
    return {
      radius: 40,
      draw: function (pen, t, ctx) {
        for (var i = 0; i < n; i++) {
          var z = (i + 0.5) / n * 2 - 1, who = near(ctx, [spec.p[0], spec.p[1] - 14, spec.p[2] + z * H], 7, 16), a = Math.sin(t * 0.8 + seed * 2 + z * 2) * 0.12 + (who ? 0.3 : 0);
          var f = child(frame([spec.p[0], spec.p[1], spec.p[2] + z * H], 0, 1), [0, 0, 0], 0, 0, a), d = D * (0.8 + 0.2 * Math.cos(z * PI)) - (i % 2) * 0.6, w = 2 * H / n;
          pen.part(f, 'box', [0, -d / 2, 0], [0.5, d, w * 0.8], i % 2 ? '#f0d49a' : '#d8b070');
          pen.part(f, 'box', [0, -d + 0.2, 0], [0.7, 1.0, w * 0.7], '#c89a58');
          if (pen.near) for (var q = -1; q <= 1; q++) pen.part(child(f, [0, -d - 0.2, q * w * 0.24], 0, 0, a * 0.7), 'box', [0, -0.6, 0], [0.2, 1.3, 0.18], '#fff0c8');
        }
      }
    };
  });
  Rigs.register('skywhales_uvula', function (spec) {
    var hit = -9;
    return {
      radius: 30,
      update: function (dt, t, ctx) { if (t - hit > 1.4 && near(ctx, [spec.p[0], spec.p[1] - 9, spec.p[2]], 3.2, 9)) { hit = t; if (ctx.sound) ctx.sound('ss_skywhales_gulp', spec.p, 0.6); } },
      draw: function (pen, t) {
        var k = Math.exp(-(t - hit) * 1.4), a = Math.sin(t * 1.5) * 0.12 + Math.sin((t - hit) * 11) * 0.6 * k, f = child(frame(spec.p, 0, 1), [0, 0, 0], a * 0.6, 0, a);
        pen.part(f, 'box', [0, -0.9, 0], [1.4, 1.9, 1.4], '#e87a8c'); pen.part(f, 'box', [0, -2.4, 0], [1.9, 1.5, 1.9], '#f28c98'); pen.part(f, 'box', [0, -3.4, 0], [1.3, 0.8, 1.3], '#ffb4b4');
      }
    };
  });
  Rigs.register('skywhales_rag', function (spec) {
    var H = spec.half || 5, D = spec.drop || 7;
    return {
      radius: 40,
      draw: function (pen, t) {
        for (var i = 0; i < 6; i++) {
          var u = (i + 0.5) / 6 * 2 - 1, f = child(frame([spec.p[0], spec.p[1], spec.p[2] + u * H], 0, 1), [0, 0, 0], 0, 0, Math.sin(t * 0.9 + u * 2) * 0.12), d = D * (0.65 + 0.35 * hash(i * 3.1));
          for (var k = 0; k < 3; k++) pen.part(child(f, [0, -d * k / 3, 0], 0, 0, Math.sin(t * 1.4 - k + u * 3) * 0.12), 'box', [0, -d / 6, 0], [0.14, d / 3 + 0.05, H / 3 - 0.02], (i + k) % 2 ? '#fff6e8' : '#e8dcc4');
        }
      }
    };
  });
  /* The stowaway: a goldfish in a bowl, who has seen a great deal of the world. */
  Rigs.register('skywhales_goldfish', function (spec) {
    return {
      radius: 30,
      draw: function (pen, t) {
        var f = frame(spec.p, 0, 1), a = t * 0.7, g = child(f, [Math.cos(a) * 0.42, 1.0 + Math.sin(t * 1.1) * 0.2, Math.sin(a) * 0.42], 0, -a, 0);
        pen.part(f, 'sph', [0, 1.1, 0], [2.4, 2.1, 2.4], '#bfeaff', { m: 'glass', a: 0.35 }); pen.part(f, 'cyl', [0, 2.05, 0], [1.5, 0.16, 1.5], '#e8fbff', { m: 'glass', a: 0.7 }); pen.part(f, 'cyl', [0, 0.3, 0], [1.6, 0.4, 1.6], '#f0d49a');
        pen.part(g, 'box', [0, 0, 0], [0.3, 0.42, 0.7], '#ff8a2a'); pen.part(child(g, [0, 0, -0.35], 0, Math.sin(t * 9) * 0.6, 0), 'box', [0, 0, -0.2], [0.08, 0.5, 0.4], '#ffb04a'); pen.part(g, 'box', [0.16, 0.08, 0.2], [0.04, 0.1, 0.1], INK);
        pen.part(f, 'box', [0.5, 0.75, -0.4], [0.3, 0.7, 0.3], '#5cb050');
      }
    };
  });

  // ---- his back
  /* Water going over his side: down the shoulder of him in steps, then all that air. */
  Rigs.register('skywhales_falls', function (spec) {
    var W = spec.wide || 6, D = spec.drop || 150, lip = Math.abs(spec.lip || 1), s = spec.side || 1, seed = spec.seed || 0;
    return {
      radius: D,
      draw: function (pen, t) {
        var p = spec.p, i, u, n = pen.near ? 5 : 3, sheet = ['#8ad8f8', '#bdecff', '#e8fbff'];
        for (i = 0; i < n; i++) {                                                  // over the lip, foaming
          u = (i + mod(t * 1.6, 1)) / n;
          soft(pen, 'box', p[0], p[1] + 0.4 - u * u * 7, p[2] + s * u * lip, W * 0.98, 1.0 + u * 2.4, lip / n + 0.9, sheet[i % 3], 0.8, 0.4);
        }
        for (var c = 0; c < 6; c++) {                                              // sheets falling, each at its own pace
          var x = p[0] + ((c + 0.5) / 6 - 0.5) * W, z = p[2] + s * (lip + 0.6 + (c % 3) * 0.5);
          for (i = 0; i < 9; i++) {
            u = mod(i / 9 + t * (0.42 + hash(c + seed) * 0.12), 1);
            var y = 7 + u * u * (D - 7), len = 6 + u * 30;
            soft(pen, 'box', x + Math.sin(c + u * 4) * u * 3, p[1] - y - len / 2, z + s * u * u * 5, W / 6 * (0.95 + u * 1.5), len, 0.5 + u * 1.4, sheet[(c + i) % 3], 0.72 * (1 - u * 0.75), 0.4);
          }
        }
        for (i = 0; i < 18; i++) {                                                 // spray, and mist where it gives out
          u = mod(t * 0.5 + hash(i * 3.1 + seed), 1);
          var h = hash(i * 7.7), yy = p[1] - 14 - h * (D - 40), sz = 1.6 + h * 5 * u;
          soft(pen, 'rbox', p[0] + (hash(i) - 0.5) * W * (1.2 + h * 2) - u * 5, yy - u * 6, p[2] + s * (lip + 2 + h * 5), sz, sz * 0.8, sz, '#ffffff', 0.4 * (1 - u), 0.5);
        }
        if (!spec.side) for (i = 0; i < 24; i++) {                                 // a rainbow standing in the first of them
          var a = i / 23 * PI;
          for (var b = 0; b < 6; b++) soft(pen, 'box', p[0] - 8 + Math.cos(a) * (17 + b * 0.8), p[1] - 62 + Math.sin(a) * (17 + b * 0.8), p[2] + lip + 7, 2.4, 0.8, 0.4, ['#7a68c8', '#4aa8d8', '#6cc06c', '#f8e04a', '#ff9a4a', '#e85a5a'][b], 0.34, 1, 2);
        }
      }
    };
  });
  Rigs.register('skywhales_lilies', function (spec) {
    var n = spec.n || 6;
    return {
      radius: 40,
      draw: function (pen, t) {
        for (var i = 0; i < n; i++) {
          var x = spec.p[0] + (hash(i) - 0.5) * 2 * spec.dx + Math.sin(t * 0.2 + i) * 0.8, z = spec.p[2] + (hash(i * 3.3) - 0.5) * 2 * spec.dz, f = frame([x, spec.p[1] + 0.08, z], i + Math.sin(t * 0.3 + i) * 0.2, 1);
          pen.part(f, 'box', [0, 0, 0], [2.4, 0.14, 2.0], '#4f9a50'); pen.part(f, 'box', [0.3, 0.05, 0.2], [1.8, 0.14, 2.3], '#5cb05c');
          if (i % 2) for (var k = 0; k < 5; k++) pen.part(child(f, [0, 0.3, 0], -0.7, k * TAU / 5, 0), 'box', [0, 0.35, 0.1], [0.4, 0.8, 0.14], k % 2 ? '#ffd0e8' : '#fff0f8', { m: 'neon' });
        }
        for (var q = 0; q < 3; q++) {                                              // rings where something rose
          var u = mod(t * 0.4 + q / 3, 1), c = Math.floor(t * 0.4 + q / 3) + q * 9;
          for (var j = 0; j < 14; j++) { var a = j * TAU / 14; soft(pen, 'box', spec.p[0] + (hash(c) - 0.5) * 18 + Math.cos(a) * u * 4, spec.p[1] + 0.06, spec.p[2] + (hash(c * 3) - 0.5) * 16 + Math.sin(a) * u * 4, 0.5, 0.05, 0.5, '#ffffff', 0.7 * (1 - u), 0.6); }
        }
      }
    };
  });
  Rigs.register('skywhales_campfire', function (spec) {
    return {
      radius: 60,
      draw: function (pen, t) {
        var f = frame(spec.p, 0, 1), i;
        for (i = 0; i < 6; i++) { var a = i * TAU / 6; pen.part(f, 'box', [Math.cos(a) * 1.5, 0.3, Math.sin(a) * 1.5], [0.9, 0.7, 0.9], '#8a92a6', { ry: a }); }
        for (i = 0; i < 3; i++) pen.part(f, 'box', [0, 0.4 + i * 0.1, 0], [0.4, 0.4, 2.6], PLANK_D, { ry: i * 1.05 });
        for (i = 0; i < 6; i++) { var u = mod(t * 1.7 + i / 6, 1); pen.part(f, 'box', [Math.sin(i * 2.4 + t) * 0.4, 0.7 + u * 2.6, Math.cos(i * 2.4) * 0.4], [1.2 * (1 - u) + 0.1, 0.9, 1.2 * (1 - u) + 0.1], ['#fff0a0', '#ffb03a', '#ff6a2a'][Math.floor(u * 3)], { m: 'neon', a: 1 - u * 0.6, ry: t * 3 + i, rz: 0.6 }); }
        for (i = 0; i < 8; i++) { var v = mod(t * 0.4 + i / 8, 1); soft(pen, 'box', spec.p[0] + Math.sin(i * 3 + v * 5) - v * 4, spec.p[1] + 2 + v * 11, spec.p[2] + Math.cos(i * 5), 0.2, 0.2, 0.2, '#ffc86a', 1 - v, 1, 2); }
        soft(pen, 'box', spec.p[0], spec.p[1] + 1.4, spec.p[2], 7, 5, 7, '#ffa04a', 0.12 + 0.03 * Math.sin(t * 11), 1, 2);
      }
    };
  });
  Rigs.register('skywhales_flag', function (spec) {
    return {
      radius: 60,
      draw: function (pen, t) {
        var f = frame(spec.p, -PI / 2, 1);
        for (var k = 0; k < 6; k++) { f = child(f, [0, 0, k ? 1.0 : 0.2], 0, Math.sin(t * 4.4 - k * 0.8) * 0.24, 0); pen.part(f, 'box', [0, 0, 0.5], [0.12, 2.8, 1.04], k % 2 ? '#fff6e8' : '#dc4634'); if (k === 2 || k === 3) pen.part(f, 'box', [0, 0, 0.5], [0.16, 1.2, 1.0], '#3274c8'); }
      }
    };
  });

  /* The bell of home.  Whoever crosses the line sets it going. */
  Rigs.register('skywhales_bell', function (spec) {
    var rung = -99, tolls = 0;
    return {
      radius: 80,
      event: function (kind, msg, ctx) { if (kind === 'cp' && msg && msg.finish) { rung = Rigs.clock(); tolls = 0; } },
      update: function (dt, t, ctx) {
        var n = Math.floor((t - rung) / 0.95);
        if (t - rung < 4 && n >= tolls) { tolls = n + 1; if (ctx && ctx.sound) ctx.sound('ss_skywhales_bell', spec.p, 1 - tolls * 0.16); }
      },
      draw: function (pen, t) {
        var age = t - rung, k = age < 9 ? Math.exp(-age * 0.34) : 0, a = Math.sin(age * TAU / 1.9) * 0.62 * k + Math.sin(t * 0.7) * 0.03, f = child(frame(spec.p, 0, 1), [0, 0, 0], a, 0, 0), i;
        pen.part(f, 'box', [0, -0.3, 0], [1.2, 0.9, 3.0], PLANK_D);
        [[2.2, 1.0, -1.1], [3.4, 1.2, -2.0], [4.2, 1.8, -3.4], [4.9, 1.6, -5.0], [5.9, 0.9, -6.2]].forEach(function (b, j) { pen.part(f, 'box', [0, b[2], 0], [b[0], b[1], b[0]], j % 2 ? '#d8a030' : BRASS, { m: 'metal' }); });
        pen.part(f, 'box', [0, -3.4, 0], [4.36, 0.3, 4.36], '#fff0b8', { m: 'metal' });
        var c = child(f, [0, -2.6, 0], -a * 1.5, 0, 0);
        pen.part(c, 'box', [0, -2.0, 0], [0.3, 4.0, 0.3], IRON); pen.part(c, 'box', [0, -4.3, 0], [1.2, 1.2, 1.2], IRON, { m: 'metal' });
        if (k > 0.05) for (var r = 0; r < 3; r++) {                                // you can see it ring
          var u = mod(age / 0.95 + r / 3, 1), R = 4 + u * 22;
          for (i = 0; i < 26; i++) { var q = i * TAU / 26; soft(pen, 'box', spec.p[0], spec.p[1] - 5 + Math.sin(q) * R, spec.p[2] + Math.cos(q) * R, 0.4, 1.0, 1.0, '#ffe08a', 0.7 * k * (1 - u), 1, 2); }
        }
      }
    };
  });

  // ============================================================== the people
  /* Mannequins, about their business: ``act`` says what, ``n`` how many side by side. */
  var CAPS = ['#dc4634', '#3274c8', '#f8c03a', '#2ea69c', '#7a68c8', '#f088a0'];
  function rod(pen, h) {
    pen.part(h, 'box', [0, 1.5, 1.8], [0.14, 0.14, 5.6], '#8a5830', { rx: -0.62 });
    pen.part(h, 'box', [0, 0.1, 0.1], [0.34, 0.34, 0.4], BRASS, { m: 'metal' });
  }
  function brolly(pen, h, o) {
    var t = o.t || 0;
    pen.part(h, 'box', [0, 1.6, 0.1], [0.12, 3.6, 0.12], INK);
    // blown inside out, and out again
    var k = Math.sin(t * 2.3) > 0 ? 1 : -1;
    for (var i = 0; i < 4; i++) pen.part(child(h, [0, 3.4, 0.1], 0, i * PI / 2, 0), 'box', [0, k * 0.34, 0.95], [1.7, 0.12, 1.9], i % 2 ? '#7a68c8' : '#fff6e8', { rx: k * -0.42 });
  }
  function squeeze(pen, h, o) {
    var k = 0.5 + 0.5 * Math.sin((o.t || 0) * 2.4), w = 1.0 + k * 0.9;
    pen.part(h, 'box', [0.1, 0.1, 0.4], [0.3, 1.5, 1.0], '#dc4634');
    for (var i = 0; i < 5; i++) pen.part(h, 'box', [0.3 + (i + 0.5) * w / 5, 0.1, 0.4], [w / 5 * 0.8, 1.4 - (i % 2) * 0.2, 0.9], i % 2 ? '#fff6e8' : '#4a4a58');
    pen.part(h, 'box', [0.4 + w, 0.1, 0.4], [0.3, 1.5, 1.0], '#dc4634');
    pen.part(h, 'box', [0.02, 0.1, 0.92], [0.24, 1.2, 0.1], '#fffdf4');
  }
  var ACTS = {
    gossip: function (M, t, k, i, n) { return { turn_: i ? -1.2 : 1.2, o: M.merge(M.idle(t, k), M.talk(t, k + i * 2, i ? -1 : 1), { hat: i ? 'boater' : 'sunhat', kit: [{ k: 'apron', c: '#fff6e8' }], hold: i ? undefined : 'bag' }) }; },
    shop: function (M, t, k) { return { o: M.merge(M.idle(t, k), { hat: 'beret', hatColour: '#7a68c8', hold: 'bag', lean: 0.12 + 0.06 * Math.sin(t * 0.6), nod: 0.35, aimL: [0.8, 0.9 + Math.sin(t * 0.9) * 0.2, 1.9] }) }; },
    wave: function (M, t, k, i, n, ctx, at) {
      var who = near(ctx, at, 26, 12);
      return { face: who, o: M.merge(M.idle(t, k), who || mod(t * 0.1 + k, 1) < 0.3 ? M.wave(t + i, i % 2 ? 1 : -1) : null, { hat: 'peaked', hatColour: CAPS[(k | 0) % 6], kit: [{ k: 'scarf', c: CAPS[((k | 0) + 2) % 6] }] }) };
    },
    monger: function (M, t, k) {
      var u = mod(t * 0.35 + k * 0.4, 1), up = Math.max(0, Math.sin(u * TAU));
      return { o: M.merge(M.idle(t, k), { hat: 'boater', kit: [{ k: 'apron', c: '#4aa8d8' }], aimR: [-0.6, 0.8 + up * 1.4, 1.7], aimL: [0.6, 0.8 + up * 1.4, 1.7], nod: 0.2 - up * 0.3,
        hold: function (pen, h) { pen.part(h, 'star', [0.6, 0.3 + up * 1.8, 0.4], [1.3, 1.3, 0.4], '#fff0a8', { m: 'neon', rz: t * 1.4 }); } }) };
    },
    miller: function (M, t, k) { return { o: M.merge(M.idle(t, k), M.talk(t * 0.6, k, 1), { hat: 'chef', kit: [{ k: 'apron', c: '#fff6e8' }], holdL: 'mug' }) }; },
    cheer: function (M, t, k, i) { return { o: M.merge(M.cheer(t, k + i * 1.7), { hat: i % 2 ? 'beanie' : 'cap', hatColour: CAPS[i % 6], hold: 'flag', holdColour: i % 2 ? '#3a8ae8' : '#e8463a' }) }; },
    clap: function (M, t, k, i) { return { o: M.merge(M.idle(t, k + i), M.clap(t, k + i), { hat: i % 2 ? 'sunhat' : 'bowler', hatColour: i % 2 ? '#f8c03a' : '#3a2a4a' }) }; },
    fish: function (M, t, k, i) { return { rod: true, o: M.merge(M.idle(t, k + i), { hat: i % 2 ? 'bucket' : function (p, f, o) { global.SkySprintFolk.HATS.souwester(p, f, o); }, kit: [{ k: 'vest', c: '#8a94a6' }], aimR: [-0.5, 0.9 + Math.sin(t * 0.8 + i) * 0.1, 1.7], aimL: [0.1, 0.8, 1.7], hold: rod, nod: 0.25 }) }; },
    point: function (M, t, k) { return { o: M.merge(M.idle(t, k), { hat: 'peaked', hatColour: '#1e3a5a', kit: [{ k: 'vest', c: '#3274c8' }], aimL: [1.1, 2.0 + Math.sin(t * 1.4) * 0.2, 2.2], holdL: undefined, hold: 'phone' }) }; },
    patrol: function (M, t, k, i, n, ctx, at) {
      var who = near(ctx, at, 16, 8);
      return { face: who, o: M.merge(M.idle(t, k), { hat: 'peaked', hatColour: INK, kit: [{ k: 'vest', c: '#d8f04a' }], aimR: [-1.0, 1.6, 1.4], hold: function (pen, h) {
        pen.part(h, 'box', [0, 0.6, 0], [0.24, 7.0, 0.24], '#22222c');
        for (var q = 0; q < 3; q++) pen.part(h, 'box', [0, -1.8 + q * 1.8, 0], [0.26, 0.8, 0.26], '#fffdf4');
        pen.part(h, 'box', [0, 5.2, 0], [3.4, 3.4, 0.2], '#ffd23a', { rz: 0 });
        pen.part(h, 'box', [0, 5.2, 0.13], [3.2, 3.2, 0.06], '#ffd23a', { dec: 'sw_patrol' });
        pen.part(child(h, [0, 5.2, -0.13], 0, PI, 0), 'box', [0, 0, 0], [3.2, 3.2, 0.06], '#ffd23a', { dec: 'sw_patrol' });
      } }, who ? { la: -1.5, lx: 0.9 } : null) };
    },
    keeper: function (M, t, k) { return { o: M.merge(M.idle(t, k), { hat: 'peaked', hatColour: '#1e3a5a', kit: [{ k: 'scarf', c: '#f8c03a' }], aimR: [-0.4, 2.2 + Math.sin(t * 3) * 0.3, 1.5], aimL: [0.7, 0.9, 1.4], holdL: 'mug', hold: function (pen, h) { pen.part(h, 'box', [0, 0.1, 0.4], [1.1, 0.2, 0.9], '#fff6e8', { rz: Math.sin(t * 3) * 0.2 }); } }) }; },
    sit: function (M, t, k) { return { o: M.merge(M.idle(t, k), { sit: 'ground', hat: 'beanie', hatColour: '#8ae8ff', kit: [{ k: 'backpack', c: '#dc4634' }], aimR: [-0.4, 0.9, 1.6], aimL: [0.5, 0.8, 1.6], nod: 0.35, hold: function (pen, h) { pen.part(h, 'box', [0.5, 0.2, 0.2], [1.6, 0.1, 1.2], WHITE, { rx: -0.5 }); pen.part(h, 'box', [0.5, 0.26, 0.2], [0.08, 0.1, 1.2], '#8a92a6', { rx: -0.5 }); } }) }; },
    umbrella: function (M, t, k) { var b = Math.sin(t * 2.3) * 0.1; return { o: M.merge(M.idle(t, k), { hat: 'bowler', kit: [{ k: 'scarf', c: '#dc4634' }], lean: -0.22 + b, aimR: [-0.5, 2.1 + b, 1.5], aimL: [0.1, 1.9 + b, 1.5], hold: brolly, ll: 0.3, rl: -0.3 }) }; },
    accordion: function (M, t, k, i, n, ctx, at, spec) {
      var o = M.merge(M.idle(t, k), { hat: spec.stand ? 'beret' : 'bucket', hatColour: '#2ea69c', kit: [{ k: 'neckerchief', c: '#dc4634' }], aimR: [-0.9 - 0.25 * Math.sin(t * 2.4), 1.1, 1.4], aimL: [0.9 + 0.25 * Math.sin(t * 2.4), 1.1, 1.4], hold: squeeze, sway: Math.sin(t * 1.2) * 0.1, nod: 0.12 + Math.sin(t * 2.4) * 0.07 });
      if (!spec.stand) { o.sit = 'chair'; o.seat = 1.2; o.lk = 0.1 * Math.max(0, Math.sin(t * 4.8)); }
      return { notes: true, o: o };
    },
    stars: function (M, t, k) { return { o: M.merge(M.idle(t, k), { sit: 'ground', lean: -0.55, nod: -0.5, hat: 'beanie', hatColour: CAPS[(k | 0) % 6], kit: [{ k: 'scarf', c: CAPS[((k | 0) + 3) % 6] }], ra: 0.7, la: mod(t * 0.07 + k * 0.4, 1) < 0.35 ? -2.3 : 0.7, lx: 0.2, rx: 0.3 }) }; }
  };
  Rigs.register('skywhales_folk', function (spec) {
    var n = spec.n || 1, seed = spec.seed || 0, yaws = [];
    return {
      radius: 14,
      draw: function (pen, t, ctx) {
        var M = global.Mannequin, F = global.SkySprintFolk, act = ACTS[spec.act];
        if (!M || !F || !act || away(pen, spec.p) > 240) return;
        for (var i = 0; i < n; i++) {
          var base = frame(spec.p, spec.yaw || 0, 1), at = point(base, [(i - (n - 1) / 2) * 3.0, 0, (i % 2) * 0.5]), a = act(M, t, seed + i, i, n, ctx, at, spec);
          var want = (spec.yaw || 0) + (a.turn_ || 0);
          if (a.face) want = Math.atan2(a.face.pos[0] - at[0], a.face.pos[2] - at[2]);
          yaws[i] = yaws[i] === undefined ? want : Rigs.approachAngle(yaws[i], want, 5, 0.03);
          var f = frame(at, yaws[i], 1);
          a.o.t = t;
          F.person(pen, f, a.o);
          if (a.rod) {                                                             // the line, and what is on the end of it
            var tip = point(f, [-0.5, 5.3, 6.0]), u = mod(t * 0.07 + seed * 0.3 + i * 0.4, 1), L = 26 - 20 * smooth((u - 0.7) / 0.2) * (1 - smooth((u - 0.94) / 0.05));
            var end = [tip[0] + Math.sin(t * 0.8 + i) * 0.6, tip[1] - L, tip[2] + Math.cos(t * 0.6 + i) * 0.4];
            pen.rod(tip, end, 0.05, WHITE, undefined, 'box');
            if (u > 0.62) {
              pen.part(frame(end, t * 2, 1), 'star', [0, -0.7, 0], [1.6, 1.6, 0.5], '#fff0a8', { m: 'neon' });
              soft(pen, 'box', end[0], end[1] - 0.7, end[2], 3, 3, 3, '#fff0a8', 0.2, 1, 2);
            } else pen.part(frame(end, t, 1), 'box', [0, -0.3, 0], [0.4, 0.6, 0.4], RED);
          }
          if (a.notes && pen.near) for (var q = 0; q < 4; q++) {
            var v = mod(t * 0.4 + q / 4, 1), p = point(f, [Math.sin(q * 2 + v * 4) * 1.4, 5.6 + v * 4, 1]);
            var g = frame(p, pen.eye ? Math.atan2(pen.eye[0] - p[0], pen.eye[2] - p[2]) : 0, 0.5), o = { m: 'neon', a: Math.sin(v * PI) };
            pen.part(g, 'box', [-0.6, -1, 0], [1.2, 0.8, 0.3], QUILT[q * 2], o); pen.part(g, 'box', [-0.1, 0.4, 0], [0.24, 2.8, 0.3], QUILT[q * 2], o);
          }
        }
      }
    };
  });
  }   // (the rigs)

  // ============================================================ the pictures
  var T = global.Textures;
  if (T && T.registerPainter) {
    var S = T.CELL || 128;
    var seeded = function (s) { return function () { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; }; };
    var fill = function (c, colour) { c.fillStyle = colour; c.fillRect(0, 0, S, S); };
    var words = function (c, text, x, y, size, colour, max) {
      c.fillStyle = colour; c.textAlign = 'center'; c.textBaseline = 'middle'; c.font = '900 ' + size + 'px Arial, sans-serif';
      c.fillText(text, x, y, max || 118);
    };
    // a whale in little squares, facing right: in (x, y), ``s`` a square
    var tiny = function (c, x, y, s, body, belly) {
      var rows = ['............BB..BB', '.............BBBB.', '....BBBBBBB...BB..', '..BBBBBBBBBBB.BB..', '.BBBBBBBBBBBBBB...', '.BIBBBBBBBBBBB....', '.WWWWBBBBBBBB.....', '..WWWWWWWBB.......', '....WWW...........'];
      rows.forEach(function (row, j) {
        for (var i = 0; i < row.length; i++) {
          var ch = row[row.length - 1 - i];
          if (ch === '.') continue;
          c.fillStyle = ch === 'B' ? body : (ch === 'W' ? belly : '#1c2038');
          c.fillRect(x + i * s, y + j * s, s - 0.5, s - 0.5);
        }
      });
    };
    T.registerPainter('sw_mosaic', function (c) {                                  // Herring Square's
      var r = seeded(5), x, y, n = 32, s = S / n;
      fill(c, '#cbb99e');
      for (x = 0; x < n; x++) for (y = 0; y < n; y++) {
        var dx = x - 15.5, dy = y - 15.5, d = Math.hypot(dx, dy), k = r() * 0.12;
        if (d > 15.4) continue;
        var ring = d > 13.6 ? ['#3f74ab', '#f6e6cc'][(Math.floor(Math.atan2(dy, dx) * 6 + 40)) % 2] : (d > 12.6 ? '#e6b044' : (y > 19 ? ['#fff4e6', '#ffd9c4'][(x + y) % 2] : '#bfe0f0'));
        c.fillStyle = ring; c.fillRect(x * s + 0.3, y * s + 0.3, s - 0.7, s - 0.7);
        c.fillStyle = 'rgba(60,40,20,' + k + ')'; c.fillRect(x * s, y * s, s, s);
      }
      tiny(c, 28, 38, 4.1, '#3f74ab', '#fff4e2');
      c.fillStyle = '#8ad0f0'; [[88, 34], [92, 28], [84, 28], [96, 22], [80, 22]].forEach(function (p) { c.fillRect(p[0], p[1], 4, 4); });
    });
    T.registerPainter('sw_poster_bell', function (c) {
      fill(c, '#1e2a5a'); c.fillStyle = '#ffe08a'; c.fillRect(6, 6, 116, 3); c.fillRect(6, 119, 116, 3);
      words(c, 'SKY SPRINT', 64, 22, 19, '#ffe9b0'); words(c, 'FIRST TO THE BELL', 64, 40, 12, '#ffffff');
      c.fillStyle = '#e6b044'; c.fillRect(50, 54, 28, 10); c.fillRect(46, 62, 36, 18); c.fillRect(40, 78, 48, 8); c.fillStyle = '#8a5a20'; c.fillRect(60, 86, 8, 8);
      words(c, 'TODAY!', 64, 107, 17, '#ff9a7a');
    });
    T.registerPainter('sw_poster_lost', function (c) {
      fill(c, '#fbf2dc'); words(c, 'LOST', 64, 18, 26, '#b03020'); words(c, 'ONE GOLDFISH', 64, 40, 14, '#2a2a34');
      c.fillStyle = '#bfe6ff'; c.beginPath(); c.arc(64, 72, 22, 0, TAU); c.fill(); c.strokeStyle = '#6a8aa0'; c.lineWidth = 2; c.stroke();
      c.fillStyle = '#ff8a2a'; c.fillRect(56, 66, 16, 10); c.fillRect(48, 63, 8, 16); c.fillStyle = '#1c1c24'; c.fillRect(67, 68, 3, 3);
      words(c, 'last seen: smiling', 64, 104, 11, '#2a2a34'); words(c, 'ask for Doris', 64, 117, 11, '#2a2a34');
    });
    T.registerPainter('sw_poster_tide', function (c) {
      fill(c, '#e4f4f0'); words(c, 'CLOUD TABLE', 64, 14, 15, '#1e4a5a'); c.fillStyle = '#1e4a5a'; c.fillRect(8, 24, 112, 2);
      ['MON  fluffy', 'TUE  fluffy', 'WED  soup', 'THU  fluffy', 'FRI  a bit much', 'SAT  fluffy'].forEach(function (line, i) {
        c.font = 'bold 12px monospace'; c.textAlign = 'left'; c.textBaseline = 'middle'; c.fillStyle = i === 4 ? '#b03020' : '#2a3a44'; c.fillText(line, 10, 38 + i * 15);
      });
    });
    T.registerPainter('sw_chart', function (c) {                                    // where stars fall
      fill(c, '#16264a'); var r = seeded(11), i;
      c.strokeStyle = 'rgba(160,200,255,0.25)'; for (i = 0; i < 8; i++) { c.beginPath(); c.moveTo(0, i * 18); c.lineTo(S, i * 18); c.stroke(); c.beginPath(); c.moveTo(i * 18, 0); c.lineTo(i * 18, S); c.stroke(); }
      for (i = 0; i < 26; i++) { c.fillStyle = i % 3 ? '#fff0a8' : '#a8e0ff'; var s = 2 + r() * 4; c.fillRect(r() * 120, 20 + r() * 80, s, s); }
      words(c, 'WHERE THEY LAND', 64, 11, 13, '#ffe9b0'); tiny(c, 40, 96, 2.6, '#8ac0e8', '#fff4e2');
    });
    T.registerPainter('sw_postcard', function (c) {                                 // it has been here a long time
      fill(c, '#f6ecd2'); c.strokeStyle = '#c8b890'; c.lineWidth = 2; c.strokeRect(4, 4, 120, 120); c.beginPath(); c.moveTo(74, 14); c.lineTo(74, 114); c.stroke();
      c.fillStyle = '#dc4634'; c.fillRect(98, 12, 20, 24); c.fillStyle = '#fff6e8'; c.fillRect(101, 15, 14, 18); tiny(c, 101, 20, 0.8, '#3f74ab', '#fff');
      c.strokeStyle = 'rgba(60,60,90,0.6)'; c.beginPath(); c.arc(96, 34, 11, 0, TAU); c.stroke();
      c.textAlign = 'left'; c.textBaseline = 'middle'; c.fillStyle = '#2a3a6a'; c.font = 'italic bold 11px Georgia, serif';
      ['Dear all,', 'Three days in.', 'Roomy. Damp.', 'Will write', 'again when', 'he yawns.', '     Jonah'].forEach(function (line, i) { c.fillText(line, 9, 22 + i * 14); });
      c.font = 'bold 9px Arial'; ['HOME', 'THE BEACH', 'DRY LAND'].forEach(function (line, i) { c.fillText(line, 80, 62 + i * 14); });
    });
    T.registerPainter('sw_patrol', function (c) {
      fill(c, '#ffd23a'); c.lineWidth = 9; c.strokeStyle = '#22222c'; c.strokeRect(5, 5, 118, 118); words(c, 'STOP', 64, 28, 34, '#22222c'); tiny(c, 20, 52, 4.4, '#22222c', '#fffdf4'); words(c, 'CALVES', 64, 108, 24, '#22222c');
    });
    // the keepers of the light: a whiskered one, one with a cat, and the present one's empty frame
    var portrait = function (back, coat, draw) {
      return function (c) {
        fill(c, back); c.fillStyle = 'rgba(0,0,0,0.18)'; c.fillRect(0, 96, S, 32); c.fillStyle = coat; c.fillRect(32, 84, 64, 44); c.fillStyle = '#e8d9b8'; c.fillRect(46, 42, 36, 40);
        c.fillStyle = '#1e3a5a'; c.fillRect(42, 30, 44, 14); c.fillRect(38, 42, 52, 5); c.fillStyle = '#e6b044'; c.fillRect(60, 32, 8, 8); draw(c);
      };
    };
    T.registerPainter('sw_keeper1', portrait('#6a8a7a', '#2a3a5a', function (c) { c.fillStyle = '#fffdf4'; c.fillRect(44, 64, 40, 26); c.fillRect(50, 88, 28, 10); words(c, '1st: BARNABY', 64, 117, 13, '#ffe9b0'); }));
    T.registerPainter('sw_keeper2', portrait('#8a6a7a', '#3a5a4a', function (c) { c.fillStyle = '#f09a4a'; c.fillRect(74, 72, 34, 30); c.fillRect(78, 62, 7, 12); c.fillRect(97, 62, 7, 12); c.fillStyle = '#1c1c24'; c.fillRect(82, 82, 5, 3); c.fillRect(95, 82, 5, 3); words(c, '2nd: OPAL & PIP', 64, 117, 13, '#ffe9b0'); }));
    T.registerPainter('sw_keeper3', function (c) { fill(c, '#5a5a8a'); c.strokeStyle = 'rgba(255,255,255,0.5)'; c.setLineDash([6, 6]); c.lineWidth = 3; c.strokeRect(46, 42, 36, 40); c.strokeRect(32, 84, 64, 30); c.setLineDash([]); words(c, 'ON SHIFT', 64, 26, 17, '#ffe9b0'); words(c, '3rd', 64, 62, 16, '#ffffff'); });
    // the quilt's patches
    T.registerPainter('sw_dots', function (c) { c.clearRect(0, 0, S, S); c.fillStyle = 'rgba(255,255,255,0.85)'; for (var i = 0; i < 4; i++) for (var j = 0; j < 4; j++) { c.beginPath(); c.arc(16 + i * 32 + (j % 2) * 8 - 4, 16 + j * 32, 8, 0, TAU); c.fill(); } });
    T.registerPainter('sw_stripes', function (c) { c.clearRect(0, 0, S, S); for (var i = 0; i < 6; i++) { c.fillStyle = i % 2 ? 'rgba(255,255,255,0.75)' : 'rgba(40,30,80,0.18)'; c.fillRect(i * 22, 0, 11, S); } });
    T.registerPainter('sw_stars', function (c) {
      c.clearRect(0, 0, S, S); c.fillStyle = 'rgba(255,246,190,0.95)';
      [[34, 34, 20], [92, 46, 14], [52, 94, 15], [104, 102, 17]].forEach(function (p) { c.beginPath(); for (var i = 0; i < 10; i++) { var a = i * PI / 5 - PI / 2, r = i % 2 ? p[2] * 0.45 : p[2]; c.lineTo(p[0] + Math.cos(a) * r, p[1] + Math.sin(a) * r); } c.closePath(); c.fill(); });
    });
    T.registerPainter('sw_checks', function (c) { c.clearRect(0, 0, S, S); for (var i = 0; i < 4; i++) for (var j = 0; j < 4; j++) { c.fillStyle = (i + j) % 2 ? 'rgba(255,255,255,0.6)' : 'rgba(40,30,80,0.14)'; c.fillRect(i * 32, j * 32, 32, 32); } });
  }

  // ============================================================== the sounds
  if (GA && GA.register) {
    // a voice, low and long: it slides, and a second one leans on it
    var voiceOf = function (from, to, back, dur) {
      return function (vol) {
        this.tone({ type: 'sine', freq: from, freqEnd: to, dur: dur * 0.6, gain: 0.17 * vol });
        this.tone({ type: 'triangle', freq: from * 1.5, freqEnd: to * 1.49, dur: dur * 0.55, gain: 0.05 * vol });
        this.later(dur * 540, function () { this.tone({ type: 'sine', freq: to, freqEnd: back, dur: dur * 0.6, gain: 0.15 * vol }); this.tone({ type: 'triangle', freq: to * 2, freqEnd: back * 2.01, dur: dur * 0.4, gain: 0.03 * vol }); });
      };
    };
    GA.register('ss_skywhales_voice0', voiceOf(98, 196, 147, 3.2));
    GA.register('ss_skywhales_voice1', voiceOf(147, 110, 220, 2.8));
    GA.register('ss_skywhales_voice2', voiceOf(220, 330, 262, 2.4));
    GA.register('ss_twist_song', function (vol) {
      this.tone({ type: 'sine', freq: 65, freqEnd: 131, dur: 2.6, gain: 0.26 * vol });
      this.tone({ type: 'sine', freq: 98, freqEnd: 196, dur: 2.6, gain: 0.16 * vol });
      this.later(700, function () { this.tone({ type: 'triangle', freq: 262, freqEnd: 392, dur: 2.0, gain: 0.07 * vol }); });
      this.later(1500, function () { this.tone({ type: 'sine', freq: 523, freqEnd: 494, dur: 1.6, gain: 0.05 * vol }); });
    });
    GA.register('ss_skywhales_calf', function (vol) {
      this.tone({ type: 'sine', freq: 420, freqEnd: 760, dur: 0.22, gain: 0.1 * vol });
      this.later(190, function () { this.tone({ type: 'sine', freq: 760, freqEnd: 560, dur: 0.3, gain: 0.08 * vol }); });
    });
    GA.register('ss_skywhales_snore', function (vol) {
      this.noise({ filter: 'lowpass', freq: 240, freqEnd: 520, dur: 0.8, gain: 0.3 * vol });
      this.tone({ type: 'sawtooth', freq: 52, freqEnd: 74, dur: 0.7, gain: 0.05 * vol });
      this.later(600, function () { this.noise({ filter: 'bandpass', freq: 900, freqEnd: 2600, dur: 0.9, gain: 0.22 * vol }); });
    });
    GA.register('ss_skywhales_blow', function (vol) {
      this.noise({ filter: 'bandpass', freq: 300, freqEnd: 2200, dur: 1.6, gain: 0.34 * vol });
      this.tone({ type: 'sine', freq: 48, freqEnd: 96, dur: 1.4, gain: 0.26 * vol });
    });
    GA.register('ss_skywhales_jet', function (vol) { this.noise({ filter: 'bandpass', freq: 400, freqEnd: 1700, dur: 1.4, gain: 0.24 * vol }); this.later(900, function () { this.noise({ filter: 'bandpass', freq: 1500, freqEnd: 500, dur: 1.6, gain: 0.16 * vol }); }); });
    GA.register('ss_skywhales_creak', function (vol) { this.tone({ type: 'sawtooth', freq: 118, freqEnd: 92, dur: 0.24, gain: 0.025 * vol }); });
    GA.register('ss_skywhales_swat', function (vol) { this.noise({ filter: 'lowpass', freq: 1500, freqEnd: 260, dur: 0.24, gain: 0.4 * vol }); this.tone({ type: 'sine', freq: 180, freqEnd: 70, dur: 0.2, gain: 0.2 * vol }); });
    GA.register('ss_skywhales_baa', function (vol) { for (var i = 0; i < 5; i++) this.later(i * 60, function () { this.tone({ type: 'sawtooth', freq: 330, freqEnd: 300, dur: 0.05, gain: 0.06 * vol }); }); });
    GA.register('ss_skywhales_slap', function (vol) { this.tone({ type: 'sine', freq: 90, freqEnd: 28, dur: 0.5, gain: 0.5 * vol }); this.noise({ filter: 'lowpass', freq: 1800, freqEnd: 160, dur: 0.55, gain: 0.5 * vol }); });
    GA.register('ss_skywhales_wheee', function (vol) { this.tone({ type: 'sine', freq: 300, freqEnd: 1250, dur: 0.7, gain: 0.1 * vol }); this.noise({ filter: 'bandpass', freq: 700, freqEnd: 2600, dur: 0.8, gain: 0.2 * vol }); });
    GA.register('ss_skywhales_gulp', function (vol) { this.tone({ type: 'sine', freq: 240, freqEnd: 90, dur: 0.18, gain: 0.16 * vol }); this.later(150, function () { this.tone({ type: 'sine', freq: 130, freqEnd: 260, dur: 0.12, gain: 0.12 * vol }); }); });
    GA.register('ss_skywhales_heart', function (vol) { this.tone({ type: 'sine', freq: 58, freqEnd: 36, dur: 0.2, gain: 0.34 * vol }); this.later(270, function () { this.tone({ type: 'sine', freq: 50, freqEnd: 32, dur: 0.18, gain: 0.24 * vol }); }); });
    GA.register('ss_skywhales_crack', function (vol) { this.noise({ filter: 'highpass', freq: 2600, dur: 0.12, gain: 0.24 * vol }); this.later(120, function () { this.noise({ filter: 'lowpass', freq: 220, freqEnd: 70, dur: 1.5, gain: 0.4 * vol }); }); });
    GA.register('ss_skywhales_rise', function (vol) { this.tone({ type: 'sine', freq: 70, freqEnd: 210, dur: 1.5, gain: 0.2 * vol }); this.noise({ filter: 'lowpass', freq: 200, freqEnd: 900, dur: 1.6, gain: 0.26 * vol }); });
    GA.register('ss_skywhales_splash', function (vol) { this.noise({ filter: 'lowpass', freq: 1600, freqEnd: 200, dur: 1.6, gain: 0.44 * vol }); this.tone({ type: 'sine', freq: 60, freqEnd: 26, dur: 0.8, gain: 0.34 * vol }); });
    GA.register('ss_skywhales_poof', function (vol) { this.noise({ filter: 'lowpass', freq: 900, freqEnd: 180, dur: 0.5, gain: 0.3 * vol }); });
    GA.register('ss_skywhales_note', function (vol) { this.tone({ type: 'sine', freq: 392, freqEnd: 523, dur: 0.4, gain: 0.07 * vol }); });
    GA.register('ss_skywhales_bell', function (vol) { [196, 392, 494, 588, 784].forEach(function (f, i) { this.tone({ type: 'sine', freq: f, dur: 2.6 - i * 0.35, gain: (0.13 - i * 0.02) * vol }); }, this); });
  }

  // ==== arrival and picture ====
  var Intro = global.AreaIntro;
  if (Intro) {
    Intro.register('ss_skywhales', {
      name: 'The Sky Whales',
      tagline: 'Up the village, over the calves, through the storm, into the Old One -- and mind the Song.',
      accent: '#ffb08a',
      cues: [[0.5, 'ss_skywhales_voice0', 0.8], [2.4, 'ss_skywhales_voice2', 0.6]], tagY: 640, tagAt: 2.6,
      setup: function () { return {}; },
      draw: function (ctx, t) {
        var VW = Intro.kit.VW, VH = Intro.kit.VH, sky = ctx.createLinearGradient(0, 0, 0, VH), i;
        sky.addColorStop(0, '#5a68c8'); sky.addColorStop(0.7, '#ffc0a0'); sky.addColorStop(1, '#ffe0b8');
        ctx.fillStyle = sky; ctx.fillRect(0, 0, VW, VH);
        ctx.fillStyle = '#4f88bf'; ctx.fillRect(300 + t * 60, 380 - Math.sin(t) * 20, 520, 170); ctx.fillRect(180 + t * 60, 420 - Math.sin(t) * 20, 160, 70);
        ctx.fillStyle = '#ffe4c2'; ctx.fillRect(360 + t * 60, 510 - Math.sin(t) * 20, 460, 60);
        ctx.fillStyle = '#22222c'; ctx.fillRect(740 + t * 60, 440 - Math.sin(t) * 20, 22, 22);
        for (i = 0; i < 12; i++) { ctx.fillStyle = i % 2 ? '#fff4ea' : '#ffe0d2'; ctx.fillRect(((i * 190 - t * 90) % (VW + 400) + VW + 400) % (VW + 400) - 200, 600 + (i % 3) * 50, 260, 240); }
      },
      title: function (ctx, t, d, run) {
        ctx.save(); ctx.globalAlpha = run.alpha * Math.min(1, t); ctx.textAlign = 'center'; ctx.font = 'bold 110px ' + Intro.kit.HEAVY; ctx.fillStyle = '#fff6e8';
        ctx.fillText((run.info.name || 'The Sky Whales').toUpperCase(), Intro.kit.VW / 2, 230); ctx.restore();
      }
    });
  }
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    Thumbs.registerWorld('ss_skywhales', {
      sky: { top: '#6286e0', horizon: '#ffcfa0', sun: [-0.3, 0.36, 0.88], clouds: 0.5, tint: '#ffe2b8' },
      camera: [[34, 22, 44], [0, 4, 0], 52],
      build: function (parts, k) {
        k.box([0, 0, 0], [40, 10, 14], '#4f88bf', { st: 1 }); k.box([23, -0.6, 0], [8, 8, 11], '#4f88bf', { st: 1 }); k.box([-24, 1, 0], [10, 6, 8], '#3f74ab');
        k.box([2, -6, 0], [40, 3, 12], '#ffe4c2'); k.box([22, 0, 5.6], [2, 2, 0.4], '#22222c'); k.box([-32, 2, 0], [8, 1.4, 18], '#3f74ab');
        k.box([-4, 8, -2], [7, 6, 6], '#fbe6b8'); k.box([-4, 12, -2], [8, 2, 7], '#dc4634'); k.box([8, 7, 1], [5, 5, 5], '#bfe0dc'); k.box([8, 10.4, 1], [6, 2, 6], '#3274c8');
        for (var i = 0; i < 14; i++) k.shape('rbox', [Math.sin(i * 2.4) * 50, -13 - (i % 3), Math.cos(i * 1.7) * 34], [26, 9, 18], i % 2 ? '#fff4ea' : '#ffe0d2');
        k.player(14, 3, 1.2, { y: 5, anim: 'run', time: 0.3 });
      }
    });
  }
})(window);
