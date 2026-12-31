  // ================================================================= rigs
  var Rigs = global.Rigs;
  if (Rigs) {
    var frame = Rigs.frame, child = Rigs.child, hash = Rigs.hash, point = Rigs.point, approach = Rigs.approach;
    var T8 = Math.tan(PI / 8);
    var clocks = function (ctx) {
      return (ctx && ctx.clocks ? ctx.clocks() : null) || { ht: Rigs.clock(), hc: Rigs.clock(), lc: Rigs.clock(), bt: Rigs.clock() };
    };
    var players = function (ctx) { return ctx && ctx.players ? ctx.players() : []; };
    var twistOn = function (ctx) { var tw = ctx && ctx.twist ? ctx.twist() : null; return !!(tw && tw.on); };
    /* The nearest racer to a spot within ``radius`` (and ``dy`` up or down). */
    var near = function (ctx, at, radius, dy) {
      var best = null, bd = radius, list = players(ctx);
      for (var i = 0; i < list.length; i++) {
        var q = list[i].pos;
        if (!q) continue;
        var d = Math.hypot(q[0] - at[0], q[2] - at[2]);
        if (d < bd && Math.abs(q[1] - at[1]) < (dy || 10)) { bd = d; best = list[i]; }
      }
      return best;
    };
    /* How far the bloom has come on, 0 to 1: one number for the whole sky. */
    var bloomK = 0, bloomAt = 0;
    var bloom = function (ctx, t) {
      if (t !== bloomAt) {
        bloomK = approach(bloomK, twistOn(ctx) ? 1 : 0, 2.6, clamp(t - bloomAt, 0, 0.1));
        if (bloomK < 0.004) bloomK = 0;
        bloomAt = t;
      }
      return bloomK;
    };
    /* A jelly's squeeze: on its own time, or all together on the beat while
       the bloom is on. */
    var beatOf = function (ctx, t, own, k) {
      var a = squeeze(own);
      return k ? mixn(a, squeeze(clocks(ctx).bt * 0.8), k) : a;
    };

    // ------------------------------------------------------------ a jelly
    /* A jellyfish, all of boxes: a bell of glass slabs stacked to a dome,
       each tier four of them crossed so that it comes out eight-sided; four
       lit horseshoes inside; a hem of lappets that beats a moment behind the
       bell; ribbons down the middle and tentacles trailing from the hem.

       o: r, h (the bell's radius and height), pal (one of JELLIES), t, sq (its
       squeeze, 0 to 1), lag (the hem's), seed, q (0 far off, 1, 2 close up),
       a (its glass's alpha), arms, len, tent, tl, wash (0 to 1, the bloom). */
    var DOME = [[1.0, 0.0, 0.16], [0.97, 0.16, 0.34], [0.88, 0.34, 0.54], [0.74, 0.54, 0.72], [0.54, 0.72, 0.87], [0.28, 0.87, 1.0]];
    var DOME3 = [[1.0, 0.0, 0.34], [0.84, 0.34, 0.7], [0.5, 0.7, 1.0]];
    var jelly = function (pen, f, o) {
      var t = o.t, sq = o.sq || 0, R = o.r * (1 - 0.2 * sq), H = (o.h || o.r * 0.85) * (1 + 0.18 * sq);
      var a = o.a === undefined ? 0.26 : o.a, q = o.q === undefined ? 2 : o.q, seed = o.seed || 0, pal = o.pal || JELLIES[0];
      var w1 = o.wash || 0, c = pal.c, c2 = pal.c2, core = pal.core, rim = pal.rim, i, k;
      if (w1 > 0.02) {
        c = blend(c, wash(seed, t), w1); c2 = blend(c2, wash(seed + 2, t), w1);
        rim = blend(rim, wash(seed + 4, t), w1); core = blend(core, '#ffffff', w1 * 0.6);
      }
      if (q <= 0) {
        // far off: a cross of glass, its light, three threads
        pen.part(f, 'box', [0, H * 0.4, 0], [R * 1.7, H * 0.8, R * 1.2], c, { a: Math.min(1, a * 2.0) });
        pen.part(f, 'box', [0, H * 0.4, 0], [R * 1.2, H * 0.8, R * 1.7], c2, { a: Math.min(1, a * 2.0) });
        pen.part(f, 'box', [0, H * 0.42, 0], [R * 0.8, H * 0.3, R * 0.8], core, { m: 'neon', a: Math.min(1, a * 3.4) });
        pen.part(f, 'box', [0, 0, 0], [R * 1.75, H * 0.12, R * 1.75], rim, { m: 'neon', a: Math.min(1, a * 2.2) });
        for (k = 0; k < 3; k++) {
          var fa = k * TAU / 3 + seed, fl = R * (1.6 + hash(seed + k) * 1.2);
          pen.part(f, 'box', [Math.cos(fa) * R * 0.55 + Math.sin(t + k + seed) * R * 0.2, -fl / 2, Math.sin(fa) * R * 0.55],
                   [R * 0.1, fl, R * 0.1], rim, { m: 'neon', a: Math.min(1, a * 1.8) });
        }
        return;
      }
      var tiers = q >= 2 ? DOME : DOME3;
      for (i = 0; i < tiers.length; i++) {
        var tr = tiers[i], w = 2 * R * tr[0], h = H * (tr[2] - tr[1]), y = H * (tr[1] + tr[2]) / 2;
        var col = i === 0 ? rim : (i % 2 ? c : c2);
        if (q >= 2) {
          for (k = 0; k < 4; k++) pen.part(f, 'box', [0, y, 0], [w, h, w * T8], col, { ry: k * PI / 4, a: a, m: 'glass' });
        } else {
          pen.part(f, 'box', [0, y, 0], [w * 0.8, h, w * 0.8], col, { a: a * 1.5, m: 'glass' });
          pen.part(f, 'box', [0, y, 0], [w * 0.8, h, w * 0.8], col, { ry: PI / 4, a: a * 1.5, m: 'glass' });
        }
      }
      // the four horseshoes
      for (i = 0; i < 4; i++) {
        var ga = i * PI / 2 + PI / 4, gx = Math.cos(ga) * R * 0.36, gz = Math.sin(ga) * R * 0.36;
        pen.part(f, 'box', [gx, H * 0.5, gz], [R * 0.34, H * 0.12, R * 0.34], core, { ry: -ga, m: 'neon', a: 0.95 });
        if (q >= 2) pen.part(f, 'box', [gx, H * 0.5, gz], [R * 0.16, H * 0.14, R * 0.16], c, { ry: -ga, m: 'neon', a: 0.95 });
      }
      // the hem
      var nl = q >= 2 ? 16 : 8, wide = TAU * R / nl, lag = o.lag === undefined ? sq : o.lag;
      for (i = 0; i < nl; i++) {
        var la = i / nl * TAU, flap = 0.25 + 0.5 * lag + 0.12 * Math.sin(t * 3 + i * 1.7 + seed);
        var L = child(f, [Math.cos(la) * R * 0.98, 0, Math.sin(la) * R * 0.98], 0, PI / 2 - la, 0);
        pen.part(child(L, [0, 0, 0], -flap, 0, 0), 'box', [0, -R * 0.09, 0], [wide * 0.72, R * 0.2, R * 0.05],
                 i % 2 ? rim : core, { m: 'neon', a: 0.85 });
      }
      // the ribbons
      var arms = o.arms === undefined ? 4 : o.arms, len = o.len || R * 2.4, segs = q >= 2 ? 7 : 4, s, u, p, prev;
      for (i = 0; i < arms; i++) {
        var ra = i / arms * TAU + 0.4;
        prev = null;
        for (s = 0; s <= segs; s++) {
          u = s / segs;
          var amp = R * 0.26 * u;
          p = point(f, [Math.cos(ra) * R * 0.16 + Math.sin(t * 1.3 - u * 4 + i * 1.9 + seed) * amp, -u * len * (1 - 0.08 * sq),
                        Math.sin(ra) * R * 0.16 + Math.cos(t * 1.1 - u * 3.6 + i * 2.3 + seed) * amp]);
          if (prev) pen.rod(prev, p, R * 0.2 * (1 - u * 0.7) * f.s, s % 2 ? core : c2, { a: 0.72, m: 'glass' }, 'box');
          prev = p;
        }
      }
      // the tentacles
      var nt = o.tent === undefined ? (q >= 2 ? 8 : 5) : o.tent, tl = o.tl || len * 1.35, ts = q >= 2 ? 5 : 3;
      for (i = 0; i < nt; i++) {
        var ta = i / nt * TAU + 0.2, own = 0.8 + 0.2 * hash(i + seed);
        prev = null;
        for (s = 0; s <= ts; s++) {
          u = s / ts;
          var am = R * 0.3 * u;
          p = point(f, [Math.cos(ta) * R * (0.92 - 0.3 * u) + Math.sin(t * 1.2 - u * 5 + i * 1.3 + seed) * am, -u * tl * own,
                        Math.sin(ta) * R * (0.92 - 0.3 * u) + Math.cos(t * 1.0 - u * 4.4 + i * 2.1 + seed) * am]);
          if (prev) pen.rod(prev, p, Math.max(0.08, R * 0.035) * f.s, rim, { a: 0.6, m: 'neon' }, 'box');
          prev = p;
        }
      }
    };

    // ------------------------------------------------------ the sky and sea
    /* The moon.  It has tentacles.  It hangs where the light comes from,
       pearl white, and every so often it squeezes. */
    Rigs.register('jd_moon', function (spec) {
      var R = spec.r || 50;
      return {
        radius: 400,
        draw: function (pen, t, c) {
          var k = bloom(c, t), sq = beatOf(c, t, t / 7.5, k), f = frame([spec.p[0], spec.p[1] + sq * 6, spec.p[2]], 0.4 + t * 0.01, 1);
          for (var g = 0; g < 3; g++) {
            pen.part(f, 'sph', [0, R * 0.3, 0], [R * (3.0 + g * 1.3), R * (2.7 + g * 1.2), R * (3.0 + g * 1.3)], '#dcd0ff',
                     { m: 'neon', a: 0.055 + 0.02 * sq });
          }
          jelly(pen, f, { r: R, h: R * 0.95, t: t * 0.5, sq: sq, lag: squeeze(t / 7.5 - 0.07), pal: JELLIES[3], a: 0.5, q: 2, len: R * 2.6, tl: R * 4.2,
                          tent: 10, wash: k * 0.5 });
        }
      };
    });

    /* Its light on the water: a path of broken strips that always lies
       between you and the moon, the way a moon's does.  (``q`` is the moon.) */
    Rigs.register('jd_glade', function (spec) {
      var y = spec.p[1], M = spec.q;
      return {
        radius: 900,
        draw: function (pen, t, c) {
          var e = pen.eye || spec.p, up = Math.max(6, e[1] - y), hm = Math.max(20, M[1] - y);
          var dx = M[0] - e[0], dz = M[2] - e[2], d = Math.hypot(dx, dz) || 1, ux = dx / d, uz = dz / d;
          var mid = d * up / (up + hm), k = bloom(c, t), yaw = Math.atan2(ux, uz);
          for (var i = 0; i < 54; i++) {
            var s = 26 + Math.pow(i / 53, 1.5) * 760;
            if (s > d * 1.6) break;
            var n = (s - mid) / (60 + mid * 0.55), wide = (5 + s * 0.035) + (16 + s * 0.05) * Math.exp(-n * n);
            var seed = Math.floor((e[0] * ux + e[2] * uz + s) / 9);
            var tw = 0.5 + 0.5 * Math.sin(t * (1.6 + hash(seed) * 1.8) + seed * 2.4);
            var off = Math.sin(t * 0.9 + seed * 1.3) * wide * 0.16;
            var f = { p: [e[0] + ux * s + uz * off, y + 0.25 + (i % 3) * 0.02, e[2] + uz * s - ux * off], r: Rigs.rot(0, yaw, 0), s: 1 };
            pen.part(f, 'box', [0, 0, 0], [wide * (0.55 + 0.45 * tw), 0.1, 0.8 + s * 0.012], k > 0.02 ? blend('#e8e0ff', wash(i, t), k * 0.7) : '#e8e0ff',
                     { m: 'neon', a: 0.16 + 0.42 * tw });
          }
        }
      };
    });

    /* The sea under everything: sparks of light coming and going on it, the
       swell's long crests, rings where something came up, and the glow of
       very big, very slow things a long way down. */
    Rigs.register('jd_sea', function (spec) {
      var y = spec.p[1], R = spec.r || 420, n = spec.n || 170;
      return {
        radius: 900,
        draw: function (pen, t, c) {
          var k = bloom(c, t), f = frame(spec.p, 0, 1), i;
          for (i = 0; i < n; i++) {
            var a = hash(i * 1.7) * TAU, d = Math.sqrt(hash(i * 3.3)) * R, tw = Math.sin(t * (0.7 + hash(i) * 1.4) + i * 2.1);
            if (tw < 0.1) continue;
            pen.part(f, 'box', [Math.cos(a) * d, 0.3, Math.sin(a) * d], [2.0 + tw * 5, 0.1, 0.5 + tw * 0.5],
                     i % 4 ? CYAN : PEARL, { ry: 0.3 * Math.sin(i), m: 'neon', a: 0.55 * tw });
          }
          for (i = 0; i < 16; i++) {
            var u = frac(t * 0.012 + i / 16), x = (u - 0.5) * 2 * R * 1.5, e = Math.sin(u * PI);
            pen.part(f, 'box', [x, 0.12 + (i % 4) * 0.03, Math.sin(i * 2.7) * R * 0.5], [2.4, 0.1, 150 + hash(i) * 160], '#7ae0e8',
                     { ry: 0.18 * Math.sin(i * 1.3), a: 0.22 * e });
          }
          for (i = 0; i < 9; i++) {
            var ru = frac(t * 0.16 + i * 0.37), cyc = Math.floor(t * 0.16 + i * 0.37), ra = hash(i * 7.7 + cyc) * TAU,
                rd = 60 + hash(i * 5.1 + cyc) * R * 0.6, rr = 2 + ru * 20;
            for (var s = 0; s < 4; s++) {
              pen.part(f, 'box', [Math.cos(ra) * rd + (s < 2 ? (s ? rr : -rr) : 0), 0.35, Math.sin(ra) * rd + (s < 2 ? 0 : (s === 2 ? rr : -rr))],
                       s < 2 ? [0.7, 0.1, rr * 2] : [rr * 2, 0.1, 0.7], '#c8fff4', { m: 'neon', a: 0.5 * (1 - ru) });
            }
          }
          for (i = 0; i < 5; i++) {
            var ga = i * 1.9 + t * 0.012 * (i % 2 ? 1 : -1), gd = 90 + i * 55, sq = beatOf(c, t, t / (6 + i) + i * 0.3, k), gr = (24 + i * 7) * (1 - 0.18 * sq);
            var g = child(f, [Math.cos(ga) * gd, 0.18 + i * 0.012, Math.sin(ga) * gd], 0, i + t * 0.02, 0), pal = JELLIES[i % 3];
            for (var q = 0; q < 4; q++) pen.part(g, 'box', [0, 0, 0], [gr * 2, 0.05, gr * 2 * T8], blend(pal.c, '#9ae8ff', 0.4), { ry: q * PI / 4, m: 'neon', a: 0.075 + 0.05 * k });
            for (q = 0; q < 4; q++) {
              var oa = q * PI / 2 + PI / 4;
              pen.part(g, 'box', [Math.cos(oa) * gr * 0.36, 0.06, Math.sin(oa) * gr * 0.36], [gr * 0.3, 0.05, gr * 0.3], pal.core, { ry: -oa, m: 'neon', a: 0.24 });
            }
          }
        }
      };
    });

    /* Moons by the hundred: little jellies coming up out of the sea all
       round the course and away overhead, like lanterns let go at a
       festival.  When the bloom is on there are twice as many. */
    Rigs.register('jd_lanterns', function (spec) {
      var n = spec.n || 90, r0 = spec.r0 || 180, r1 = spec.r1 || 330, y0 = spec.p[1], y1 = spec.top || 230, seed = spec.seed || 0;
      return {
        radius: r1 + 120,
        draw: function (pen, t, c) {
          var k = bloom(c, t), m = Math.round(n * (1 + k));
          for (var i = 0; i < m; i++) {
            var h1 = hash(i * 1.31 + seed), h2 = hash(i * 2.77 + seed), h3 = hash(i * 4.19 + seed);
            var u = frac(t * (0.006 + 0.007 * h2) * (1 + 0.0 * k) + h3), own = t * (0.3 + h1 * 0.25) + i * 0.31;
            var sq = beatOf(c, t, own, k), a = h1 * TAU + t * 0.004 * (h2 - 0.5), d = r0 + (r1 - r0) * h2;
            var r = 1.0 + h3 * h3 * 3.2, fade = Math.min(1, u * 9) * Math.min(1, (1 - u) * 7) * (i < n ? 1 : k);
            if (fade < 0.03) continue;
            var x = spec.p[0] + Math.cos(a) * d + Math.sin(t * 0.11 + i) * 7, z = spec.p[2] + Math.sin(a) * d + Math.cos(t * 0.09 + i * 1.7) * 7;
            var y = y0 + (y1 - y0) * u + sq * r * 0.5, away = pen.away([x, y, z]);
            jelly(pen, frame([x, y, z], i, 1), { r: r, t: t, sq: sq, lag: squeeze(own - 0.08), pal: JELLIES[i % 5], seed: i, q: away < 70 ? 1 : 0,
                                                 a: 0.3 * fade, wash: k });
          }
        }
      };
    });

    /* The stars down here (up here) are starfish, turning over slowly, five
       arms each; now and then one lets go and falls. */
    Rigs.register('jd_stars', function (spec) {
      var n = spec.n || 60, R = spec.r || 520;
      return {
        radius: 900,
        draw: function (pen, t, c) {
          var k = bloom(c, t), e = pen.eye || spec.p;
          for (var i = 0; i < n; i++) {
            var a = hash(i * 9.1) * TAU, up = 0.24 + hash(i * 5.3) * 1.15, cu = Math.cos(up);
            var p = [e[0] + Math.cos(a) * cu * R, e[1] + Math.sin(up) * R, e[2] + Math.sin(a) * cu * R];
            var tw = 0.55 + 0.45 * Math.sin(t * (0.6 + hash(i) * 1.6) + i * 2.3), s = 1.0 + hash(i * 2.9) * 2.4;
            var f = { p: p, r: Rigs.rot(-up, Math.atan2(e[0] - p[0], e[2] - p[2]), t * 0.1 * (i % 2 ? 1 : -1) + i), s: 1 };
            var col = ['#ffffff', '#ffd8f0', '#c8f4ff', '#fff0b8'][i % 4];
            if (k > 0.02) col = blend(col, wash(i, t), k * 0.6);
            if (s > 1.9) {
              for (var q = 0; q < 5; q++) {
                var b = q * TAU / 5;
                pen.part(f, 'box', [-Math.sin(b) * s * 0.75, Math.cos(b) * s * 0.75, 0], [s * 0.55, s * 1.5, 0.2], col, { rz: b, m: 'neon', a: 0.35 + 0.6 * tw });
              }
            } else {
              pen.part(f, 'box', [0, 0, 0], [s, s, 0.2], col, { m: 'neon', a: 0.3 + 0.65 * tw });
              pen.part(f, 'box', [0, 0, 0], [s, s, 0.2], col, { rz: PI / 4, m: 'neon', a: 0.3 + 0.65 * tw });
            }
          }
          // one lets go
          var u = frac(t / 11), cy = Math.floor(t / 11), sa = hash(cy * 3.7) * TAU, w = u / 0.16;
          if (w < 1) {
            var hx = e[0] + Math.cos(sa) * 330 + w * 120, hy = e[1] + 330 - w * 190, hz = e[2] + Math.sin(sa) * 330 - w * 60;
            for (var j = 0; j < 9; j++) {
              pen.part(frame([hx - j * 5, hy + j * 8, hz + j * 2.6], 0, 1), 'box', [0, 0, 0], [3 - j * 0.3, 3 - j * 0.3, 0.6], j ? '#ffd8f0' : '#ffffff',
                       { rz: t * 5, rx: 0.6, m: 'neon', a: (1 - j / 9) * Math.sin(w * PI) });
            }
          }
        }
      };
    });
