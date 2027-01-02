/* Plunder Bay -- Toadstool Atoll (app/game/maps/events/plunder_bay/toadstool.py).

   The atoll's moving scenery, its sounds and its signs, the spore bloom as
   your own browser sees it (the rules' half is app/game/worlds/area_rules/
   plunder_bay/toadstool.py), and -- at the end -- its arrival scene and its
   picture.

   The island breathes.  PBSpores is its breath: ``breath(t)`` is how far
   the caps are lifted (1: a full breath in) or let down (-1), ``glow(t)``
   how brightly the gills shine, ``bloom(t)`` how much of the spore bloom is
   in the air; the twist sets the phase and every rig here reads it.

     toad_breath    a great cap breathing: its fringe, its gills, the spores
                    sifting down out of it
     toad_veil      the Queen's lace veil, billowing like a jellyfish
     toad_spores    the spores in the air all round you
     toad_eyes      a parked snail's eyes on their stalks, watching you
     toad_caravan   snails on the move beyond the reef, houses on their backs
     toad_frogs     frogs that glow, croaking in time, hopping pad to pad
     toad_jellies   box jellyfish, lit, in the lagoon and the sea
     toad_ring      the fairy ring lighting one after another
     toad_tendrils  tendrils swaying, up from a floor or down from a roof
     toad_moths     moths the size of kites
     toad_dew       dew dripping off the caps, each drop with its note
     toad_shy       somebody small, who stops whenever you look
     toad_sails     the spore mills' petals going round
     toad_stone     the millstone, the hopper shaking
     toad_puff      a puffball puffing as you pass
     toad_pulse     light running along the threads underground
     toad_lift      the Funnel's breath, going up
     toad_spring    a springcap's rings
     toad_folk      the tavern's and the harbour's people
     toad_derby     the snail derby (it is still on)
     toad_door      a very small door
     toad_boats     nutshell boats with leaves for sails
     toad_bell      the bell under the Bell, rung when the caps fill
     toad_swing     somebody on a swing under the Leaner
     toad_flag      the crews' flags on the north gates
     toad_heart     the Queen's heart, in her root underground
     toad_mist      banks of mist on the lagoon and the low ground
     toad_glints    light on the luminous sea
     toad_plume     the giants beyond the reef, breathing too */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2;
  function hash(n) { var x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); }
  function clamp(v, lo, hi) { return v < lo ? lo : (v > hi ? hi : v); }
  function lerp(a, b, k) { return a + (b - a) * k; }
  function smooth(k) { k = clamp(k, 0, 1); return k * k * (3 - 2 * k); }
  function wrap(a) { while (a > Math.PI) a -= TAU; while (a < -Math.PI) a += TAU; return a; }
  var GLOWS = ['#5affc8', '#7ab0ff', '#ff9ae0', '#c8ff6a'];
  var GOLD = '#ffd45a';

  // ============================================================ the breath
  /* calm; 'in' while the toadstools fill themselves (the warning); 'out'
     while the bloom is on.  ``at`` is when the phase began (Rigs' clock). */
  var SP = global.PBSpores = global.PBSpores || {};
  SP.phase = 'calm';
  SP.at = -1e9;
  SP.set = function (phase, at) { SP.phase = phase; SP.at = at; };
  SP.breath = function (t) {
    var d = t - SP.at, calm = Math.sin(t * 0.55) * 0.22;
    if (SP.phase === 'in') return lerp(calm, 1, smooth(d / 5.6)) + (d > 5.2 ? Math.sin(t * 40) * 0.03 : 0);
    if (SP.phase === 'out') return d < 0.7 ? lerp(1, -1, smooth(d / 0.7)) : -0.72 + Math.sin((d - 0.7) * 1.3 - 1.2) * 0.3;
    return lerp(-0.72, calm, smooth(d / 3));
  };
  SP.glow = function (t) {
    var d = t - SP.at;
    if (SP.phase === 'in') return 0.25 + 0.75 * smooth(d / 6);
    if (SP.phase === 'out') return 0.8 + 0.2 * Math.sin(d * 3);
    return lerp(0.8, 0.25 + 0.08 * Math.sin(t * 0.8), smooth(d / 3));
  };
  SP.bloom = function (t) {
    var d = t - SP.at;
    if (SP.phase === 'out') return smooth(d / 1.4);
    if (SP.phase === 'calm') return 1 - smooth(d / 4);
    return 0;
  };

  // ============================================================== painters
  var T = global.Textures;
  if (T && T.registerPainter) {
    var S = 128;
    var rnd = function (seed) {
      var s = seed * 7919 + 17;
      return function () { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; };
    };
    /* White threads, branching, over nothing at all. */
    [0, 1, 2].forEach(function (k) {
      T.registerPainter('toad_threads' + k, function (c) {
        var r = rnd(k + 3);
        c.clearRect(0, 0, S, S);
        c.lineCap = 'round';
        var grow = function (x, y, a, len, w) {
          if (w < 0.5 || len < 4) return;
          var steps = 6;
          c.beginPath(); c.moveTo(x, y);
          for (var i = 0; i < steps; i++) {
            a += (r() - 0.5) * 0.7;
            x += Math.cos(a) * len / steps; y += Math.sin(a) * len / steps;
            c.lineTo(x, y);
          }
          c.strokeStyle = 'rgba(246,242,255,' + (0.35 + Math.min(0.5, w * 0.16)) + ')';
          c.lineWidth = w; c.stroke();
          c.fillStyle = r() < 0.4 ? 'rgba(120,255,214,0.95)' : 'rgba(255,255,255,0.7)';
          c.beginPath(); c.arc(x, y, w * 0.8 + 0.5, 0, TAU); c.fill();
          grow(x, y, a + 0.5 + r() * 0.5, len * 0.72, w * 0.66);
          grow(x, y, a - 0.5 - r() * 0.5, len * 0.72, w * 0.66);
          if (r() < 0.35) grow(x, y, a + (r() - 0.5), len * 0.6, w * 0.5);
        };
        grow(8 + r() * 30, S, -1.3 + r() * 0.3, 46, 4.2);
        grow(84 + r() * 34, S, -1.7 - r() * 0.3, 40, 3.6);
        grow(40 + r() * 50, 0, 1.5 + (r() - 0.5) * 0.5, 38, 3.4);
        if (k === 1) grow(0, 50, 0.2, 40, 3);
        if (k === 2) grow(S, 70, 3.0, 40, 3);
      });
    });
    /* The springcaps' swirl. */
    T.registerPainter('toad_swirl', function (c) {
      c.clearRect(0, 0, S, S);
      c.strokeStyle = '#ff4a3a'; c.lineWidth = 11; c.lineCap = 'round';
      c.beginPath();
      for (var i = 0; i <= 90; i++) {
        var a = i / 90 * TAU * 2.4, q = 6 + i / 90 * 52;
        var x = 64 + Math.cos(a) * q, y = 64 + Math.sin(a) * q;
        if (i) c.lineTo(x, y); else c.moveTo(x, y);
      }
      c.stroke();
    });
    var snail = function (c, x, y, s, body, shell) {
      c.save(); c.translate(x, y); c.scale(s, s);
      c.fillStyle = body;
      c.fillRect(-30, 8, 62, 9); c.fillRect(22, -8, 10, 18);
      c.fillRect(24, -20, 3, 13); c.fillRect(31, -18, 3, 11);
      c.fillStyle = shell;
      c.fillRect(-20, -16, 34, 25); c.fillRect(-14, -22, 22, 7);
      c.strokeStyle = body; c.lineWidth = 4;
      c.strokeRect(-12, -9, 18, 12); c.strokeRect(-6, -5, 6, 4);
      c.restore();
    };
    T.registerPainter('toad_slow', function (c) {
      c.fillStyle = '#ffd23a'; c.fillRect(0, 0, S, S);
      c.strokeStyle = '#1b1b1b'; c.lineWidth = 6; c.strokeRect(6, 6, S - 12, S - 12);
      snail(c, 62, 54, 1.25, '#1b1b1b', '#1b1b1b');
      c.fillStyle = '#ffd23a'; c.fillRect(44, 42, 20, 14); c.fillStyle = '#1b1b1b'; c.fillRect(50, 46, 8, 6);
      c.font = 'bold 26px Verdana, sans-serif'; c.textAlign = 'center';
      c.fillText('SLOW', 64, 112);
    });
    T.registerPainter('toad_darts', function (c) {
      c.fillStyle = '#2a2434'; c.fillRect(0, 0, S, S);
      [['#f4e8d0', 58], ['#c8302a', 46], ['#f4e8d0', 34], ['#2a7a4a', 22], ['#c8302a', 10]].forEach(function (q) {
        c.fillStyle = q[0]; c.beginPath(); c.arc(64, 64, q[1], 0, TAU); c.fill();
      });
      c.fillStyle = '#ffd45a'; c.fillRect(78, 40, 14, 4); c.fillRect(30, 84, 14, 4); c.fillRect(108, 14, 14, 4);
    });
    T.registerPainter('toad_derby', function (c) {
      c.fillStyle = '#f4e0b0'; c.fillRect(0, 0, S, S);
      c.fillStyle = '#c8302a'; c.fillRect(0, 0, S, 26); c.fillRect(0, 112, S, 16);
      c.fillStyle = '#fff6e0'; c.font = 'bold 17px Verdana, sans-serif'; c.textAlign = 'center';
      c.fillText('SNAIL DERBY', 64, 19);
      snail(c, 58, 58, 1.1, '#6a4a7a', '#ff7a4a');
      c.fillStyle = '#3a2a2a'; c.font = 'bold 12px Verdana, sans-serif';
      c.fillText('RACE 2, DAY 12', 64, 92); c.fillText('STILL RUNNING', 64, 106);
      c.fillStyle = '#fff6e0'; c.font = 'bold 10px Verdana, sans-serif'; c.fillText('BETS CLOSE NEXT WEEK', 64, 124);
    });
    /* The Queen's veil: a net with a flower in every mesh, and its hem. */
    ['toad_lace', 'toad_hem'].forEach(function (name, hem) {
      T.registerPainter(name, function (c) {
        c.clearRect(0, 0, S, S);
        c.strokeStyle = 'rgba(255,250,246,0.92)'; c.lineWidth = 3.2;
        var end = hem ? 84 : S;
        for (var i = -4; i < 8; i++) {
          c.beginPath(); c.moveTo(i * 32, 0); c.lineTo(i * 32 + end, end); c.stroke();
          c.beginPath(); c.moveTo(i * 32 + S, 0); c.lineTo(i * 32 + S - end, end); c.stroke();
        }
        c.fillStyle = 'rgba(255,250,246,0.95)';
        for (var y = 0; y <= end; y += 32) {
          for (var x = 0; x <= S; x += 32) {
            for (var p = 0; p < 5; p++) {
              c.beginPath(); c.arc(x + Math.cos(p * TAU / 5) * 5, y + Math.sin(p * TAU / 5) * 5, 3.2, 0, TAU); c.fill();
            }
          }
        }
        if (hem) {
          c.lineWidth = 5;
          for (var q = 0; q < 4; q++) {
            c.beginPath(); c.arc(16 + q * 32, 84, 15, 0, Math.PI); c.stroke();
            c.beginPath(); c.arc(16 + q * 32, 104, 5, 0, TAU); c.fill();
          }
          c.beginPath(); c.moveTo(0, 84); c.lineTo(S, 84); c.stroke();
        }
      });
    });
    /* A moth's wing: rings of an eye, a pale border. */
    T.registerPainter('toad_wing', function (c) {
      c.fillStyle = '#d8b0ff'; c.fillRect(0, 0, S, S);
      c.fillStyle = '#f4e4ff'; c.fillRect(0, 0, S, 14); c.fillRect(0, S - 14, S, 14); c.fillRect(S - 14, 0, 14, S);
      c.fillStyle = '#7a4ac8';
      for (var i = 0; i < 7; i++) c.fillRect(8 + i * 17, 18, 8, 26 + (i % 3) * 8);
      [['#ffd45a', 26], ['#2a1a4a', 19], ['#5affc8', 11], ['#ffffff', 4]].forEach(function (q) {
        c.fillStyle = q[0]; c.fillRect(72 - q[1], 78 - q[1], q[1] * 2, q[1] * 2);
      });
    });
    T.registerPainter('toad_mat', function (c) {
      c.fillStyle = '#b87a4a'; c.fillRect(0, 0, S, S);
      c.strokeStyle = '#6a4228'; c.lineWidth = 8; c.strokeRect(8, 8, S - 16, S - 16);
      c.fillStyle = '#3a2414'; c.font = 'bold 22px Verdana, sans-serif'; c.textAlign = 'center';
      c.fillText('WELCOME', 64, 60); c.font = 'bold 13px Verdana, sans-serif'; c.fillText('(DUCK)', 64, 84);
    });
    T.registerPainter('toad_mug', function (c) {
      c.fillStyle = '#3a1c4a'; c.fillRect(0, 0, S, S);
      c.strokeStyle = '#ffe07a'; c.lineWidth = 6; c.strokeRect(6, 6, S - 12, S - 12);
      // a toadstool, merry, a mug in front of it running over
      c.fillStyle = '#ff4f93'; c.beginPath(); c.ellipse(54, 46, 36, 26, -0.16, Math.PI, TAU); c.fill(); c.fillRect(18, 44, 72, 6);
      c.fillStyle = '#fff4e8'; c.fillRect(40, 48, 28, 30);
      [[40, 32, 5], [58, 28, 6], [74, 38, 4]].forEach(function (q) { c.beginPath(); c.arc(q[0], q[1], q[2], 0, TAU); c.fill(); });
      c.strokeStyle = '#3a1c4a'; c.lineWidth = 3; c.beginPath(); c.arc(48, 60, 4, Math.PI, TAU); c.stroke(); c.beginPath(); c.arc(61, 60, 4, Math.PI, TAU); c.stroke();
      c.beginPath(); c.arc(54, 66, 6, 0, Math.PI); c.stroke();
      c.fillStyle = '#e8b060'; c.fillRect(66, 70, 30, 38); c.strokeStyle = '#e8b060'; c.lineWidth = 7; c.beginPath(); c.arc(98, 88, 10, -1.4, 1.4); c.stroke();
      c.fillStyle = '#fff8e8'; [[70, 70], [80, 66], [90, 70], [66, 78]].forEach(function (q) { c.beginPath(); c.arc(q[0], q[1], 8, 0, TAU); c.fill(); });
    });
    T.registerPainter('toad_eyes', function (c) {
      c.clearRect(0, 0, S, S);
      c.fillStyle = '#1b1030'; c.fillRect(30, 44, 20, 32); c.fillRect(78, 44, 20, 32);
      c.fillStyle = '#ffffff'; c.fillRect(34, 48, 8, 10); c.fillRect(82, 48, 8, 10);
      c.fillStyle = 'rgba(255,120,160,0.8)'; c.fillRect(14, 82, 18, 10); c.fillRect(96, 82, 18, 10);
      c.fillStyle = '#1b1030'; c.fillRect(56, 90, 16, 5);
    });
  }

  // ================================================================== rigs
  var Rigs = global.Rigs;
  if (Rigs) {
    var frame = Rigs.frame, child = Rigs.child, point = Rigs.point;
    var eyeOf = function (ctx) { var v = ctx && ctx.viewer ? ctx.viewer() : null; return v ? v.eye : null; };
    var close = function (ctx, p, r) {
      var e = eyeOf(ctx);
      return !!(e && Math.hypot(e[0] - p[0], e[1] - p[1], e[2] - p[2]) < r);
    };
    var nearest = function (ctx, p, r) {
      var best = null, bd = r;
      (ctx && ctx.players ? ctx.players() : []).forEach(function (pl) {
        var d = Math.hypot(pl.pos[0] - p[0], pl.pos[1] - p[1], pl.pos[2] - p[2]);
        if (d < bd) { bd = d; best = pl; }
      });
      return best;
    };
    /* A frame at (x, y, z) whose +z looks out along the angle ``a`` round a
       middle (cos a, sin a), tipped out by ``tip``. */
    var outward = function (x, y, z, a, tip) { return child(frame([x, y, z], Math.PI / 2 - a, 1), [0, 0, 0], tip || 0, 0, 0); };

    // -------------------------------------------------------- the great caps
    /* A cap breathing: the fringe under its rim lifts and flares as it fills
       and hangs down as it lets go, the gills glow, spores sift down out of
       them -- and pour, golden, in the bloom.  The Queen breathes first and
       the rest follow, the furthest last. */
    Rigs.register('toad_breath', function (spec) {
      var R = spec.R, p = spec.p, n = Math.round(R * 1.55), seed = spec.seed || 0;
      var wide = TAU * R / n * 0.95, lag = (spec.lag || 0) * 0.012, up = !!spec.funnel;
      var y0 = up ? spec.top - 0.3 : p[1] - 1.7;
      return {
        radius: R + 34,
        event: function (kind, msg) { if (kind === 'toad_phase') SP.set(msg.s, Rigs.clock() - (msg.ago || 0)); },
        draw: function (pen, t) {
          var b = SP.breath(t - lag), g = SP.glow(t - lag), bl = SP.bloom(t), i, a, c, s, f;
          for (i = 0; i < n; i++) {
            a = (i + 0.5) * TAU / n; c = Math.cos(a); s = Math.sin(a);
            var ripple = Math.sin(t * 1.7 + i * 0.9 + seed) * 0.05;
            if (up) {
              f = outward(p[0] + c * (R - 0.4), y0, p[2] + s * (R - 0.4), a, 0.55 + b * 0.4 + ripple);
              pen.part(f, 'box', [0, 1.0, 0], [wide, 2.4, 0.5], i % 2 ? spec.edge : spec.cap);
              if (pen.near && i % 2) pen.part(f, 'box', [0, 2.1, 0.05], [wide * 0.5, 0.4, 0.55], spec.lit, { m: 'neon' });
            } else {
              f = outward(p[0] + c * (R - 0.5), y0, p[2] + s * (R - 0.5), a, -(0.12 + b * 0.62 + ripple));
              pen.part(f, 'box', [0, -1.05, 0], [wide, 2.3, 0.55], i % 2 ? spec.edge : spec.cap);
              if (pen.near) pen.part(f, 'box', [0, -2.2, 0], [wide * 0.55, 0.45, 0.6], spec.lit, { m: 'neon' });
            }
          }
          var F = frame([p[0], p[1], p[2]], 0, 1);
          if (!up) pen.part(F, 'cyl', [0, -1.0, 0], [2 * R - 5, 0.08, 2 * R - 5], spec.lit, { m: 'neon', a: 0.06 + 0.26 * g });
          else pen.part(frame([p[0], spec.top - 2.2, p[2]], 0, 1), 'cyl', [0, 0, 0], [15, 0.08, 15], spec.lit, { m: 'neon', a: 0.12 + 0.3 * g });
          if (!pen.near) return;
          // the spores: a few pale ones always, a golden fall of them in the bloom
          var motes = Math.round(lerp(7, 24, bl)), fall = up ? -(8 + bl * 10) : lerp(9, 15, bl);
          for (i = 0; i < motes; i++) {
            var h = hash(i * 3.1 + seed * 17), h2 = hash(i * 7.7 + seed), u = (t * (0.05 + 0.05 * h) * (1 + bl) + h2) % 1;
            a = h * TAU + t * 0.05; var r = (up ? 0.6 : 0.95) * R * Math.sqrt(hash(i + seed * 3.3)) * (1 + u * bl * 0.6);
            pen.part(frame([p[0] + Math.cos(a) * r + Math.sin(t * 0.7 + i) * 0.8, (up ? spec.top : p[1] - 1.6) - u * fall, p[2] + Math.sin(a) * r],
                           t + i, 1), 'box', [0, 0, 0], [0.24, 0.24, 0.24], bl > 0.3 ? GOLD : spec.lit,
                     { m: 'neon', a: Math.min(1, 4 * u, 3 * (1 - u)) * 0.9 });
          }
          // the breath out: a ring of golden dust thrown off under the rim
          var d = t - SP.at;
          if (SP.phase === 'out' && d < 2.4) {
            var k = d / 2.4;
            for (i = 0; i < 14; i++) {
              a = i * TAU / 14 + seed; r = R * (0.7 + k * 0.8);
              pen.part(frame([p[0] + Math.cos(a) * r, (up ? spec.top + 2 + k * 6 : p[1] - 2.4 - k * 4), p[2] + Math.sin(a) * r], a, 1),
                       'sph', [0, 0, 0], [3 + k * 7, 2 + k * 5, 3 + k * 7], '#ffe08a', { a: 0.5 * (1 - k), m: 'neon' });
            }
          }
        }
      };
    });

    /* The Queen's veil: panels of lace hung in a ring from under her cap,
       swaying, lifting a little as she fills -- and in the bloom billowing
       out and glowing like a great jellyfish. */
    Rigs.register('toad_veil', function (spec) {
      var N = 36, ROWS = 3, p = spec.p;
      return {
        radius: 60,
        draw: function (pen, t) {
          var b = SP.breath(t), g = SP.glow(t), bl = SP.bloom(t);
          var drop = spec.drop + b * 1.0 - bl * 0.6, billow = 0.8 + b * 1.2 + bl * (2.6 + Math.sin(t * 1.6) * 1.2);
          var at = function (i, v) {
            return spec.r0 + (spec.r1 - spec.r0) * Math.pow(v, 1.5) + billow * v * v + Math.sin(t * 1.1 + i * 0.7 + v * 2.4) * 0.34 * v;
          };
          for (var i = 0; i < N; i++) {
            var a = (i + 0.5) * TAU / N, c = Math.cos(a), s = Math.sin(a);
            for (var j = 0; j < ROWS; j++) {
              var v0 = j / ROWS, v1 = (j + 1) / ROWS, ra = at(i, v0), rb = at(i, v1), h = drop / ROWS;
              var mid = (ra + rb) / 2, len = Math.hypot(h, rb - ra);
              var f = outward(p[0] + c * mid, p[1] - 1.4 - (v0 + v1) / 2 * drop, p[2] + s * mid, a, -Math.asin((rb - ra) / len));
              var w = TAU * rb / N * 1.01;
              pen.part(f, 'box', [0, 0, 0], [w, len * 1.01, 0.05], '#fffaf6', { a: -1, m: 'neon', dec: j === ROWS - 1 ? 'toad_hem' : 'toad_lace', dw: true });
              if (pen.near) pen.part(f, 'box', [0, 0, -0.06], [w, len, 0.03], bl > 0.2 ? '#ffe6a0' : '#ffd8e8', { a: 0.07 + 0.13 * g });
            }
            if (pen.near) {
              var e = at(i, 1);
              pen.part(frame([p[0] + c * e, p[1] - 1.4 - drop - 0.2, p[2] + s * e], a, 1), 'box', [0, 0, 0], [0.42, 0.42, 0.42],
                       bl > 0.2 ? GOLD : '#fff0f6', { m: 'neon' });
            }
          }
        }
      };
    });

    // ------------------------------------------------------------ the air
    /* Spores in the air round whoever is looking: a box of it that goes
       along with them, so there is no end to it.  Pale and few and sinking;
       in the bloom gold, many, and rising. */
    Rigs.register('toad_spores', function (spec, ctx) {
      var N = 230, W = 84, H = 46;
      return {
        radius: 9000,
        draw: function (pen, t) {
          var e = eyeOf(ctx);
          if (!e) return;
          var bl = SP.bloom(t), n = Math.round(lerp(64, N, bl)), up = lerp(-0.5, 2.4, bl);
          var glide = function (v, size, home) { v = (v - home) % size; if (v < 0) v += size; return v - size / 2 + home; };
          for (var i = 0; i < n; i++) {
            var h = hash(i * 1.37), h2 = hash(i * 2.91 + 5), h3 = hash(i * 4.73 + 9);
            var x = glide(h * W + Math.sin(t * 0.21 + i) * 3 + t * 0.5, W, e[0]);
            var y = glide(h2 * H + t * up * (0.5 + h), H, e[1] + 6), z = glide(h3 * W + Math.cos(t * 0.17 + i * 1.3) * 3, W, e[2]);
            var dx = x - e[0], dy = y - e[1], dz = z - e[2], d = Math.sqrt(dx * dx + dy * dy + dz * dz);
            if (d < 1.6) continue;
            var s = (0.10 + 0.12 * h2) * (i % 9 === 0 ? 1.9 : 1) * (1 + bl * 0.35);
            var a = Math.min(1, (44 - d) / 14) * (0.55 + 0.45 * Math.sin(t * (1 + h) + i));
            if (a <= 0.02) continue;
            pen.part({ p: [x, y, z], r: [1, 0, 0, 0, 1, 0, 0, 0, 1], s: 1 }, 'box', [0, 0, 0], [s, s, s],
                     bl > 0.35 ? (i % 5 ? '#ffcf4a' : '#fff0b0') : (i % 4 ? '#e8dcff' : GLOWS[i % 4]), { m: 'neon', a: a });
          }
        }
      };
    });

    /* Light lying on the luminous sea: patches of it that slide and wink. */
    Rigs.register('toad_glints', function (spec) {
      var R = spec.r || 30, seed = spec.seed || 0, p = spec.p, n = spec.n || 16;
      return {
        radius: R + 10,
        draw: function (pen, t) {
          for (var i = 0; i < n; i++) {
            var h = hash(i + seed * 13.7), h2 = hash(i * 3.3 + seed), a = h * TAU, r = R * Math.sqrt(h2);
            var k = Math.sin(t * (0.5 + h * 0.6) + i * 2.1);
            if (k < 0.05) continue;
            var w = (1.2 + h2 * 3.4) * k;
            pen.part(frame([p[0] + Math.cos(a) * r + Math.sin(t * 0.3 + i) * 1.4, p[1], p[2] + Math.sin(a) * r], h * 3, 1), 'box', [0, 0, 0],
                     [w, 0.03, 0.34 + 0.3 * h], i % 3 ? '#8afff0' : '#d8fffa', { m: 'neon', a: 0.55 * k });
          }
        }
      };
    });

    // ----------------------------------------------------------- the snails
    /* A parked snail's two eyes: up on their stalks, swaying, following
       whoever is about; come too near and in they go. */
    Rigs.register('toad_eyes', function (spec, ctx) {
      var out = 1, look = 0, seed = spec.seed || 0;
      return {
        radius: 24,
        update: function (dt) {
          var who = nearest(ctx, spec.p, 26), want = 1, to = Math.sin(Rigs.clock() * 0.3 + seed) * 0.8;
          if (who) {
            var d = Math.hypot(who.pos[0] - spec.p[0], who.pos[2] - spec.p[2]);
            if (d < 6.5) want = 0.15;
            to = clamp(wrap(Math.atan2(who.pos[0] - spec.p[0], who.pos[2] - spec.p[2]) - spec.yaw), -1.6, 1.6);
          }
          out = Rigs.approach(out, want, want < out ? 9 : 1.2, dt);
          look = Rigs.approach(look, to, 3, dt);
        },
        draw: function (pen, t) {
          if (!pen.near) return;
          var F = frame(spec.p, spec.yaw, 1), blink = (t + seed) % 5.3 < 0.13;
          for (var s = -1; s <= 1; s += 2) {
            var f = child(F, [s * 0.95, -0.1, 0.5], 0.12 + Math.sin(t * 0.9 + s + seed) * 0.07, 0, -s * (0.16 + 0.06 * Math.sin(t * 1.1 + s)));
            var L = 0.4 + 1.0 * out;
            for (var k = 0; k < 3; k++) {
              pen.part(f, 'box', [0, L * 0.5, 0], [0.62 - k * 0.09, L, 0.62 - k * 0.09], k % 2 ? '#f4dcea' : spec.skin);
              f = child(f, [0, L, 0], Math.sin(t * 1.3 + k + s) * 0.06, 0, Math.sin(t * 1.0 + k * 0.7 + s) * 0.05);
            }
            var e = child(f, [0, 0.45, 0], 0, look, 0);
            pen.part(e, 'box', [0, 0, 0], [1.05, 1.05, 1.05], blink ? spec.skin : '#fffdf6');
            if (!blink) {
              pen.part(e, 'box', [0, 0, 0.5], [0.5, 0.6, 0.12], '#1b1030');
              pen.part(e, 'box', [0.1, 0.13, 0.57], [0.16, 0.18, 0.04], '#ffffff');
            }
          }
          // the feelers under them
          for (s = -1; s <= 1; s += 2) {
            pen.part(child(F, [s * 0.9, -2.4, 1.7], 0.9 + Math.sin(t * 2 + s) * 0.2, 0, 0), 'box', [0, 0.45, 0], [0.3, 0.9, 0.3], spec.skin);
          }
        }
      };
    });

    /* Snails on the move: out past the reef, one behind another, each with
       a house on its back -- lit windows, a smoking chimney, the washing
       out -- and a small one hurrying after.  All of it boxes. */
    Rigs.register('toad_caravan', function (spec) {
      var rx = spec.rx, rz = spec.rz, c = spec.p, n = spec.n || 3, speed = spec.speed || 0.7;
      var LOOK = [['#e8b0c8', '#ff9a5a', '#ffc07a'], ['#c8b0e0', '#5ab8ff', '#a8dcff'], ['#e0c8a8', '#ff6f9a', '#ffb0c8'], ['#b8d8c0', '#b07cff', '#d8c0ff']];
      var at = function (a) { return [c[0] + Math.cos(a) * rx, c[2] + Math.sin(a) * rz]; };
      return {
        radius: Math.max(rx, rz) + 40,
        draw: function (pen, t) {
          for (var k = 0; k < n + 1; k++) {
            var small = k === n, s = small ? 0.34 : 1.0 + 0.12 * (k % 2);
            var way = t * speed / Math.max(rx, rz) + (spec.at || 0) - k * 34 / rx + (small ? 0.03 * Math.sin(t * 0.4) : 0);
            var q = at(way), q2 = at(way + 0.01), yaw = Math.atan2(q2[0] - q[0], q2[1] - q[1]);
            if (pen.away([q[0], 0, q[1]]) > 420) continue;
            var f = frame([q[0], c[1], q[1]], yaw, s), L = LOOK[k % 4], crawl = t * (small ? 5 : 1.6) + k;
            // the foot, rippling along
            for (var j = 0; j < 7; j++) {
              var hump = Math.max(0, Math.sin(crawl - j * 0.9)) * 0.7;
              pen.part(f, 'box', [0, 0.8 + hump, -9 + j * 3.2], [6.4 - Math.abs(j - 3) * 0.5, 1.8, 3.3], j % 2 ? L[0] : '#fff0f4');
            }
            pen.part(f, 'box', [0, 3.0, 11.4], [4.8, 5.4, 4.2], L[0]);
            pen.part(f, 'box', [0, 5.6, 14.4], [4.2, 4.2, 4.0], '#fff0f4');
            pen.part(f, 'box', [0, 4.6, 16.5], [2.2, 0.5, 0.3], '#a05a7a');
            for (var e = -1; e <= 1; e += 2) {
              var st = child(f, [e * 1.3, 7.6, 14.4], 0.2 + Math.sin(t * 0.8 + e + k) * 0.1, 0, -e * 0.2);
              pen.part(st, 'box', [0, 1.6, 0], [0.7, 3.4, 0.7], L[0]);
              pen.part(st, 'box', [0, 3.6, 0], [1.4, 1.4, 1.4], '#fffdf6');
              pen.part(st, 'box', [0, 3.6, 0.7], [0.7, 0.8, 0.15], '#1b1030');
            }
            // the shell: turn on turn, each drawn in, tipped a little as it goes
            var sh = child(f, [0, 2.6, -1.5], Math.sin(crawl * 0.5) * 0.03, 0, Math.sin(crawl * 0.5 + 1) * 0.03), y = 0;
            [[12.4, 4.2], [13.4, 4.0], [11.6, 3.6], [8.8, 3.2], [5.8, 2.8], [3.0, 2.4]].forEach(function (u, m) {
              pen.part(sh, 'box', [Math.cos(m) * 0.4 * m, y + u[1] / 2, Math.sin(m) * 0.4 * m], [u[0], u[1], u[0]], L[1 + m % 2]);
              pen.part(sh, 'box', [Math.cos(m) * 0.4 * m, y + 0.3, Math.sin(m) * 0.4 * m], [u[0] + 0.5, 0.6, u[0] + 0.5], '#fff4e8');
              y += u[1];
            });
            if (small) continue;
            // the house in it: a door, windows lit, the chimney, the washing
            pen.part(sh, 'box', [6.7, 2.6, 1.5], [0.3, 4.6, 2.8], '#6a3a4a');
            [[6.9, 6.2, -2.6], [6.9, 6.2, 2.6], [-6.9, 6.2, 0], [-6.9, 6.2, -3.4]].forEach(function (w, m) {
              pen.part(sh, 'box', w, [0.3, 2.0, 2.0], Math.sin(t * 0.13 + m + k) > -0.7 ? '#ffd890' : '#5a4a6a', { m: 'neon' });
            });
            pen.part(sh, 'box', [2.4, y - 3.4, -2.4], [1.4, 4.4, 1.4], '#b06a5a');
            for (j = 0; j < 4; j++) {
              var u = (t * 0.22 + j / 4 + k * 0.3) % 1;
              pen.part(sh, 'box', [2.4 - u * 2, y - 0.8 + u * 7, -2.4 - u * 6], [1 + u * 2.4, 1 + u * 2, 1 + u * 2.4], '#e8dcf4', { a: 0.5 * (1 - u) });
            }
            var P0 = point(sh, [0, 8.4, -6.4]), P1 = point(f, [0, 7.6, -11.6]);
            pen.rod(point(f, [0, 1.4, -11.6]), P1, 0.3 * s, '#a87a5a', null, 'box');
            pen.rod(P0, P1, 0.1, '#fff4e8', null, 'box');
            for (j = 0; j < 4; j++) {
              var o = (j + 0.6) / 4.4, wq = [lerp(P0[0], P1[0], o), lerp(P0[1], P1[1], o) - 0.8 * s, lerp(P0[2], P1[2], o)];
              pen.part(child(frame(wq, yaw + Math.PI / 2, s), [0, 0, 0], Math.sin(t * 2 + j) * 0.25, 0, 0), 'box', [0, 0, 0], [1.0, 1.5, 0.1],
                       ['#ff6f7a', '#fff4e8', '#5ab8ff', '#ffd45a'][j]);
            }
          }
        }
      };
    });

    // ------------------------------------------------------------ the frogs
    /* Frogs that glow: each has a few pads of its own and hops from one to
       the next; between hops they croak in turn, one, two, three, four --
       and stop dead when anybody comes near.  Boxes. */
    Rigs.register('toad_frogs', function (spec, ctx) {
      var frogs = (spec.frogs || []).map(function (pads, k) { return { pads: pads, k: k, last: -1, quiet: 0 }; });
      return {
        radius: spec.radius || 60,
        draw: function (pen, t) {
          if (!pen.near) return;
          var beat = Math.floor(t * 1.6);
          frogs.forEach(function (q) {
            var T2 = 8.5 + (q.k % 3), n = q.pads.length, cyc = (t + q.k * 2.7) / T2, i = Math.floor(cyc), u = cyc - i;
            var a = q.pads[i % n], b = q.pads[(i + 1) % n], hop = u > 0.93 ? (u - 0.93) / 0.07 : 0;
            var x = lerp(a[0], b[0], hop), z = lerp(a[2], b[2], hop), y = lerp(a[1], b[1], hop) + Math.sin(hop * Math.PI) * 3.4;
            var yaw = hop > 0 || u > 0.86 ? Math.atan2(b[0] - a[0], b[2] - a[2]) : Math.atan2(b[0] - a[0], b[2] - a[2]) + Math.sin(i * 3.3 + q.k) * 1.4;
            var who = nearest(ctx, [x, y, z], 10), sing = !who && !hop && beat % frogs.length === q.k % frogs.length;
            var puffed = sing ? 0.5 + 0.5 * Math.sin((t * 1.6 % 1) * Math.PI) : 0;
            var f = frame([x, y, z], yaw, 0.95), col = ['#4af0a0', '#5ad8ff', '#c8f05a', '#ff9ad8'][q.k % 4];
            var squat = who && !hop ? -0.18 : 0, tip = hop ? -0.5 + hop : 0;
            var B = child(f, [0, 0.75 + squat, 0], tip, 0, 0);
            pen.part(B, 'box', [0, 0, -0.1], [1.5, 0.95, 1.7], col);
            pen.part(B, 'box', [0, -0.18, 0.2], [1.3, 0.62, 1.5], '#f4ffe0');
            pen.part(B, 'box', [0, 0.25, 0.85], [1.4, 0.7, 0.8], col);
            pen.part(B, 'box', [0, 0.02, 1.27], [1.1, 0.07, 0.05], '#1b4a3a');
            for (var s = -1; s <= 1; s += 2) {
              pen.part(B, 'box', [s * 0.5, 0.78, 0.75], [0.5, 0.5, 0.5], col);
              pen.part(B, 'box', [s * 0.52, 0.8, 1.0], [0.34, 0.34, 0.12], '#fff8c0', { m: 'neon' });
              pen.part(B, 'box', [s * 0.52, 0.8, 1.07], [0.12, 0.3, 0.06], '#1b1030');
              pen.part(B, 'box', [s * 0.85, -0.3, 0.55], [0.35, 0.7, 0.4], col, { rx: hop ? 0.9 : 0.1 });
              pen.part(B, 'box', [s * 0.9, -0.22, -0.7], [0.45, 0.5, 1.2], col, { rx: hop ? 0.7 : 0 });
              pen.part(B, 'box', [s * 0.95, -0.55, hop ? -1.7 : -0.2], [0.4, 0.18, 1.0], '#f4ffe0');
            }
            for (var d = 0; d < 3; d++) pen.part(B, 'box', [(d - 1) * 0.42, 0.5, -0.5 + (d % 2) * 0.4], [0.24, 0.06, 0.3], '#fffbd0', { m: 'neon' });
            if (puffed > 0.1) {
              pen.part(B, 'box', [0, -0.12, 1.25], [0.9 * puffed + 0.3, 0.75 * puffed + 0.2, 0.7 * puffed], '#eaffb0', { m: 'neon', a: 0.85 });
              if (q.last !== beat) {
                q.last = beat;
                if (ctx && ctx.sound && close(ctx, [x, y, z], 46)) ctx.sound('pb_toadstool_croak' + (q.k % 4), [x, y, z], 0.5);
              }
            }
          });
        }
      };
    });

    /* Box jellyfish: a lit bell that shuts and opens, streamers after it. */
    Rigs.register('toad_jellies', function (spec) {
      var n = spec.n || 5, R = spec.r || 14, seed = spec.seed || 0, p = spec.p;
      return {
        radius: R + 12,
        draw: function (pen, t) {
          for (var i = 0; i < n; i++) {
            var h = hash(i + seed * 9.1), a = h * TAU + t * (0.03 + 0.02 * h) * (i % 2 ? 1 : -1), r = R * (0.35 + 0.65 * hash(i * 5 + seed));
            var beat = Math.sin(t * 1.5 + i * 1.7), y = p[1] + Math.sin(t * 0.5 + i) * 0.5 + beat * 0.12;
            var f = frame([p[0] + Math.cos(a) * r, y, p[2] + Math.sin(a) * r], a + t * 0.2, 0.8 + 0.5 * hash(i * 3 + seed));
            var w = 1.9 - beat * 0.28, H = 1.0 + beat * 0.2, col = GLOWS[(i + seed) % 4];
            pen.part(f, 'box', [0, 0, 0], [w, H, w], col, { m: 'neon', a: 0.5 });
            pen.part(f, 'box', [0, 0.1, 0], [w * 0.55, H * 0.6, w * 0.55], '#ffffff', { m: 'neon', a: 0.75 });
            if (!pen.near) continue;
            for (var k = 0; k < 4; k++) {
              var cx = (k % 2 ? 1 : -1) * w * 0.34, cz = (k > 1 ? 1 : -1) * w * 0.34;
              for (var j = 0; j < 3; j++) {
                pen.part(f, 'box', [cx + Math.sin(t * 2 + j + k) * 0.16 * j, -H * 0.5 - 0.4 - j * 0.6, cz + Math.cos(t * 1.7 + j + k) * 0.16 * j],
                         [0.16, 0.6, 0.16], col, { m: 'neon', a: 0.6 - j * 0.15 });
              }
            }
          }
        }
      };
    });

    // -------------------------------------------------------- odds and ends
    /* The fairy ring: a light going round it from cap to cap; stand in the
       middle and it all comes on at once, with a chime. */
    Rigs.register('toad_ring', function (spec, ctx) {
      var n = spec.n || 13, R = spec.r || 8, p = spec.p, full = 0, rung = 0, TUNE = [0, 3, 7, 10, 12, 10, 7, 3, 5, 8, 12, 15, 17];
      return {
        radius: 40,
        update: function (dt, t) {
          var who = nearest(ctx, [p[0], p[1], p[2]], 3.4);
          var was = full;
          full = Rigs.approach(full, who ? 1 : 0, who ? 2.2 : 0.8, dt);
          if (who && was < 0.3 && full >= 0.3 && t - rung > 4) { rung = t; if (ctx.sound) ctx.sound('pb_toadstool_ring', p, 1); }
        },
        draw: function (pen, t) {
          var round = (t * 2.1) % n, i, a;
          for (i = 0; i < n; i++) {
            a = i * TAU / n;
            var d = Math.min(Math.abs(round - i), n - Math.abs(round - i)), k = Math.max(full, clamp(1 - d / 2.2, 0, 1));
            if (k < 0.03) continue;
            var f = frame([p[0] + Math.cos(a) * R, p[1] + 1.2, p[2] + Math.sin(a) * R], a, 1);
            pen.part(f, 'cyl', [0, 0, 0], [2.2, 0.62, 2.2], GLOWS[i % 4], { m: 'neon', a: 0.75 * k });
            pen.part(f, 'cyl', [0, 1.6 * k, 0], [0.5, 3.0 * k, 0.5], GLOWS[i % 4], { m: 'neon', a: 0.18 * k });
          }
          if (full > 0.05) {
            for (i = 0; i < 26; i++) {
              var u = (t * 0.45 + hash(i)) % 1, h = hash(i * 7 + 1) * TAU + t * 1.4, r = 1 + u * 5;
              pen.part(frame([p[0] + Math.cos(h) * r, p[1] + u * 13, p[2] + Math.sin(h) * r], t * 3 + i, 1), 'box', [0, 0, 0],
                       [0.3, 0.3, 0.3], GLOWS[i % 4], { m: 'neon', a: full * (1 - u) });
            }
          }
        }
      };
    });

    /* Tendrils: chains of joints that lean and curl, a light at each tip.
       ``at``: [x, y, z, how long, -1 hanging or 1 standing]. */
    Rigs.register('toad_tendrils', function (spec) {
      return {
        radius: spec.radius || 40,
        draw: function (pen, t) {
          if (!pen.near) return;
          (spec.at || []).forEach(function (q, i) {
            var n = 6, L = q[3] / n, dir = q[4] < 0 ? -1 : 1, f = frame([q[0], q[1], q[2]], hash(i) * TAU, 1);
            for (var k = 0; k < n; k++) {
              f = child(f, [0, 0, 0], Math.sin(t * 0.8 + i * 1.3 + k * 0.6) * 0.17, 0, Math.cos(t * 0.63 + i + k * 0.5) * 0.17);
              var w = 0.5 * (1 - k / (n + 1));
              pen.part(f, 'box', [0, dir * L / 2, 0], [w, L * 1.06, w], k % 2 ? '#c8b4e4' : '#e4d8f6');
              f = child(f, [0, dir * L, 0], 0, 0, 0);
            }
            pen.part(f, 'box', [0, 0, 0], [0.5, 0.5, 0.5], GLOWS[i % 4], { m: 'neon' });
          });
        }
      };
    });

    /* Moths as big as kites, going round and round what shines. */
    Rigs.register('toad_moths', function (spec) {
      var n = spec.n || 2, seed = spec.seed || 0;
      return {
        radius: (spec.r || 16) + 14,
        draw: function (pen, t) {
          for (var i = 0; i < n; i++) {
            var w = 0.34 + 0.08 * hash(i + seed), a = t * w * (i % 2 ? 1 : -1) + i * 2.6 + seed, r = (spec.r || 16) * (0.75 + 0.25 * Math.sin(t * 0.4 + i));
            var x = spec.p[0] + Math.cos(a) * r, z = spec.p[2] + Math.sin(a) * r, y = spec.p[1] + Math.sin(t * 0.7 + i * 2) * 3;
            var yaw = Math.atan2(-Math.sin(a), Math.cos(a)) + (i % 2 ? 0 : Math.PI);
            var flap = Math.sin(t * 7 + i * 2), F = frame([x, y + flap * 0.25, z], yaw, spec.s || 1);
            pen.part(F, 'box', [0, 0, 0], [0.6, 0.6, 2.6], '#6a4aa8');
            pen.part(F, 'box', [0, 0.1, 1.5], [0.75, 0.7, 0.6], '#8a6ac8');
            for (var s = -1; s <= 1; s += 2) {
              pen.part(F, 'box', [s * 0.25, 0.5, 1.9], [0.1, 0.1, 1.3], '#f4e4ff', { rx: -0.6, ry: s * 0.4 });
              pen.part(F, 'box', [s * 0.3, 0.2, 1.78], [0.24, 0.24, 0.1], GOLD, { m: 'neon' });
              var wing = child(F, [s * 0.25, 0.15, 0.4], 0, 0, s * (0.15 + flap * 0.75));
              pen.part(wing, 'box', [s * 1.9, 0, 0.3], [3.6, 0.08, 2.9], '#d8b0ff', { dec: 'toad_wing', dw: true });
              pen.part(wing, 'box', [s * 1.4, -0.04, -1.6], [2.6, 0.08, 2.0], '#b48af0', { dec: 'toad_wing', dw: true });
            }
          }
        }
      };
    });

    /* Dew: a drop fills at the rim of a cap, falls, and rings where it
       lands -- each place its own note.  ``at``: [x, y, z, where it lands]. */
    Rigs.register('toad_dew', function (spec, ctx) {
      var last = {};
      return {
        radius: spec.radius || 90,
        draw: function (pen, t) {
          (spec.at || []).forEach(function (q, i) {
            if (pen.away(q) > 150) return;
            var T2 = 4.2 + hash(i) * 3.6, c = (t + hash(i * 3) * 9) / T2, k = Math.floor(c), s = (c - k) * T2;
            var h = q[1] - q[3], fall = Math.sqrt(2 * h / 30), hang = T2 - fall - 1.1;
            var f = frame([q[0], 0, q[2]], 0, 1);
            if (s < hang) {
              var g = 0.18 + 0.4 * s / hang;
              pen.part(f, 'box', [0, q[1] - g, 0], [g, g * 1.5, g], '#c8fff4', { m: 'neon', a: 0.85, ry: 0.8 });
            } else if (s < hang + fall) {
              var u = s - hang;
              pen.part(f, 'box', [0, q[1] - 15 * u * u, 0], [0.44, 0.9, 0.44], '#d8fffa', { m: 'neon', a: 0.95, ry: 0.8 });
            } else {
              var v = (s - hang - fall) / 1.1;
              pen.part(f, 'torus', [0, q[3] + 0.08, 0], [0.6 + v * 4.4, 0.24, 0.6 + v * 4.4], '#a8ffee', { m: 'neon', a: 0.8 * (1 - v) });
              for (var j = 0; j < 4; j++) {
                pen.part(f, 'box', [Math.cos(j * 1.6) * v * 1.8, q[3] + Math.sin(v * Math.PI) * 1.4, Math.sin(j * 1.6) * v * 1.8], [0.2, 0.2, 0.2],
                         '#d8fffa', { m: 'neon', a: 1 - v });
              }
              if (last[i] !== k) {
                last[i] = k;
                if (ctx && ctx.sound && close(ctx, [q[0], q[3], q[2]], 40)) ctx.sound('pb_toadstool_drip' + (i % 5), [q[0], q[3], q[2]], 0.6);
              }
            }
          });
        }
      };
    });

    /* Light running along the threads: down each path (``ways``: lists of
       points) pulses go, a tail after each. */
    Rigs.register('toad_pulse', function (spec) {
      var ways = (spec.ways || []).map(function (pts) {
        var len = [0];
        for (var i = 1; i < pts.length; i++) {
          len.push(len[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1], pts[i][2] - pts[i - 1][2]));
        }
        return { pts: pts, len: len, all: len[len.length - 1] };
      });
      var on = function (w, d) {
        for (var i = 1; i < w.len.length; i++) {
          if (d <= w.len[i]) {
            var k = (d - w.len[i - 1]) / Math.max(1e-6, w.len[i] - w.len[i - 1]), a = w.pts[i - 1], b = w.pts[i];
            return { p: [lerp(a[0], b[0], k), lerp(a[1], b[1], k), lerp(a[2], b[2], k)], yaw: Math.atan2(b[0] - a[0], b[2] - a[2]) };
          }
        }
        return null;
      };
      return {
        radius: spec.radius || 120,
        draw: function (pen, t) {
          ways.forEach(function (w, m) {
            var gap = 17, speed = 13, n = Math.ceil(w.all / gap);
            for (var i = 0; i < n; i++) {
              for (var j = 0; j < 5; j++) {
                var d = ((t * speed + i * gap) % (n * gap)) - j * 1.1;
                if (d < 0 || d > w.all) continue;
                var q = on(w, d);
                if (!q || pen.away(q.p) > 130) continue;
                pen.part(frame(q.p, q.yaw, 1), 'box', [0, 0, 0], [0.5 - j * 0.06, 0.12, 1.1], j ? GLOWS[(m + spec.seed) % 4] : '#ffffff',
                         { m: 'neon', a: 1 - j * 0.18 });
              }
            }
          });
        }
      };
    });

    /* The Funnel's breath: motes and rings going up the hollow and out of
       the top. */
    Rigs.register('toad_lift', function (spec, ctx) {
      var p = spec.p, H = spec.h, hum = 0;
      return {
        radius: 50, at: [p[0], p[1] + H / 2, p[2]],
        update: function (dt, t) {
          if (t - hum > 2.6 && ctx.sound && close(ctx, [p[0], (eyeOf(ctx) || p)[1], p[2]], 18)) { hum = t; ctx.sound('pb_toadstool_lift', p, 0.35); }
        },
        draw: function (pen, t) {
          var i, u, a;
          for (i = 0; i < 6; i++) {
            u = (t * 0.32 + i / 6) % 1;
            pen.part(frame([p[0], p[1] + u * (H + 5), p[2]], 0, 1), 'torus', [0, 0, 0], [7.6 + u * 2, 0.5, 7.6 + u * 2], '#d8ff8a',
                     { m: 'neon', a: 0.35 * Math.min(1, 6 * u, 5 * (1 - u)) });
          }
          if (!pen.near) return;
          for (i = 0; i < 40; i++) {
            u = (t * (0.3 + 0.2 * hash(i)) + hash(i * 3)) % 1; a = hash(i * 5) * TAU + t * 1.2 + u * 3;
            var r = 3.6 * Math.sqrt(hash(i * 7)) * (u > 0.88 ? 1 + (u - 0.88) * 14 : 1);
            pen.part(frame([p[0] + Math.cos(a) * r, p[1] + u * (H + 7), p[2] + Math.sin(a) * r], 0, 1), 'box', [0, 0, 0], [0.22, 0.9, 0.22],
                     i % 3 ? '#e8ffb0' : '#ffffff', { m: 'neon', a: 0.8 * Math.min(1, 5 * u, 5 * (1 - u)) });
          }
          pen.part(frame([p[0], p[1] + 0.2, p[2]], t * 0.5, 1), 'cyl', [0, 0, 0], [8.4, 0.06, 8.4], '#c4f040', { m: 'neon', a: 0.35 + 0.1 * Math.sin(t * 3) });
        }
      };
    });

    /* A springcap: rings going up from it, to say what it does. */
    Rigs.register('toad_spring', function (spec) {
      return {
        radius: 14,
        draw: function (pen, t) {
          if (!pen.near) return;
          for (var i = 0; i < 3; i++) {
            var u = (t * 0.7 + i / 3 + (spec.seed || 0) * 0.17) % 1;
            pen.part(frame([spec.p[0], spec.p[1] + 0.3 + u * 3.6, spec.p[2]], 0, 1), 'torus', [0, 0, 0], [4.6 - u * 1.6, 0.34, 4.6 - u * 1.6], '#fff07a',
                     { m: 'neon', a: 0.6 * (1 - u) });
          }
        }
      };
    });

    /* A puffball: walk by and it puffs; in the bloom it never stops. */
    Rigs.register('toad_puff', function (spec, ctx) {
      var puffs = [], next = 0, p = spec.p, d = spec.d || 4;
      return {
        radius: 22,
        update: function (dt, t) {
          if (t < next) return;
          var bl = SP.bloom(t), who = nearest(ctx, [p[0], p[1] - d * 0.5, p[2]], d * 0.5 + 4.6);
          var idle = Math.floor(t / 11 + spec.seed * 0.37) !== Math.floor((t - dt) / 11 + spec.seed * 0.37);
          if (!who && bl < 0.4 && !idle) return;
          next = t + (bl > 0.4 ? 1.7 + hash(t + spec.seed) : 1.3);
          for (var i = 0; i < 9; i++) puffs.push({ t0: t + i * 0.03, a: hash(t + i) * TAU, r: 0.5 + hash(t * 3 + i) * 1.6, up: 3 + hash(i + t * 7) * 4, gold: bl > 0.4 });
          if (who && ctx.sound) ctx.sound('pb_toadstool_puff', p, 0.7);
        },
        draw: function (pen, t) {
          puffs = puffs.filter(function (q) { return t - q.t0 < 2.4; });
          puffs.forEach(function (q) {
            var u = (t - q.t0) / 2.4;
            if (u < 0) return;
            var s = 0.7 + u * 2.6;
            pen.part(frame([p[0] + Math.cos(q.a) * q.r * (0.3 + u * 1.5), p[1] + 0.3 + q.up * (1 - (1 - u) * (1 - u)), p[2] + Math.sin(q.a) * q.r * (0.3 + u * 1.5)], q.a, 1),
                     'sph', [0, 0, 0], [s, s, s], q.gold ? '#ffd86a' : '#f4e0c8', { a: 0.6 * (1 - u) });
          });
        }
      };
    });

    // ------------------------------------------------------------- the people
    /* Somebody small.  A toadstool person who tags along after the richest
       pirate on the island, from one hiding place to the next -- and is only
       ever a toadstool when you look.  ``spots``: where there is to hide. */
    Rigs.register('toad_shy', function (spec, ctx) {
      var spots = spec.spots || [], at = 0, up = 0, moved = -9, seen = 0;
      return {
        radius: 9000,
        update: function (dt, t) {
          var v = ctx && ctx.viewer ? ctx.viewer() : null, list = ctx && ctx.players ? ctx.players() : [];
          if (!v || !v.eye || !spots.length) return;
          var after = null;
          list.forEach(function (pl) { if (String(pl.id) === String(SP.rich)) after = pl; });
          after = after || list[0] || { pos: v.eye };
          var watched = function (q, wide) {
            var dx = q[0] - v.eye[0], dy = q[1] + 1.4 - v.eye[1], dz = q[2] - v.eye[2], d = Math.hypot(dx, dy, dz) || 1;
            if (d > 95) return false;
            return (dx * v.dir[0] + dy * v.dir[1] + dz * v.dir[2]) / d > (d < 9 ? 0.55 : wide);
          };
          var look = watched(spots[at], 0.95);
          seen = look ? t : seen;
          up = Rigs.approach(up, t - seen > 1.1 && t - moved > 0.8 ? 1 : 0, look ? 14 : 2.4, dt);
          if (t - moved < 3.2 || watched(spots[at], 0.72)) return;
          var best = -1, bs = 1e9;
          spots.forEach(function (q, i) {
            var d = Math.hypot(q[0] - after.pos[0], q[2] - after.pos[2]) + Math.abs(q[1] - after.pos[1]) * 1.5;
            var s = Math.abs(d - 15) + (i === at ? -5 : 0);
            if (s < bs && !watched(q, 0.72)) { bs = s; best = i; }
          });
          if (best >= 0 && best !== at) { at = best; moved = t; up = 0; }
        },
        draw: function (pen, t) {
          var q = spots[at];
          if (!q || pen.away(q) > 120) return;
          var e = eyeOf(ctx) || q, yaw = Math.atan2(e[0] - q[0], e[2] - q[2]), k = smooth(up), rise = smooth((t - moved) / 0.6);
          var F = frame([q[0], q[1] - 2.4 * (1 - rise), q[2]], yaw + (k > 0.5 ? Math.sin(t * 0.9) * 0.4 : 0), 1), h = 0.7 + k * 1.15, bob = k * Math.abs(Math.sin(t * 5)) * 0.12;
          pen.part(F, 'cyl', [0, h / 2 + 0.3 * k + bob, 0], [1.25, h, 1.25], '#fff2e2');
          if (k > 0.35) {
            pen.part(F, 'box', [0, 0.95 * k + 0.5 + bob, 0.62], [1.1, 1.0, 0.06], '#fff2e2', { dec: 'toad_eyes' });
            for (var s = -1; s <= 1; s += 2) {
              pen.part(F, 'box', [s * 0.34, 0.16, 0.12], [0.42, 0.32, 0.6], '#e8a0c0');
              pen.part(child(F, [s * 0.66, 0.95 * k + 0.3 + bob, 0.1], 0, 0, s * (0.5 + Math.max(0, Math.sin(t * 6 + s)) * 0.7)), 'box', [0, 0.35, 0], [0.24, 0.8, 0.24], '#fff2e2');
            }
          }
          var y = h + 0.3 * k + bob;
          pen.part(F, 'cyl', [0, y - 0.05, 0], [2.7, 0.14, 2.7], '#ffc0dc', { m: 'neon', a: 0.8 });
          pen.part(F, 'cyl', [0, y + 0.25, 0], [3.0, 0.5, 3.0], '#ff4f93');
          pen.part(F, 'cyl', [0, y + 0.66, 0], [2.3, 0.4, 2.3], '#ff6fa8');
          pen.part(F, 'cyl', [0, y + 0.96, 0], [1.3, 0.3, 1.3], '#ff86b8');
          [[0.7, 0.5], [-0.8, 0.2], [0.1, -0.8], [-0.2, 0.95]].forEach(function (w) { pen.part(F, 'box', [w[0], y + 0.88, w[1] * 0.8], [0.42, 0.1, 0.42], '#fff4e8'); });
        }
      };
    });

    /* The people of the atoll, all of them the map's mannequins, at the
       tavern, the harbour, the mill and the garden (``people``: [x, y, z,
       yaw, what they are at]).  In the bloom they float up off the floor
       like everybody else, mugs and all. */
    var FOLK = {
      keeper: { hat: null, kit: [{ k: 'apron', c: '#fff4e8' }, { k: 'neckerchief', c: '#c83a70' }] },
      drinker0: { hat: 'tricorn', hatColour: '#3a2a4a' }, drinker1: { hat: 'bandana', hatColour: '#c8302a' },
      drinker2: { hat: 'straw' }, drinker3: { hat: 'flatcap', hatColour: '#5a4a7a', kit: [{ k: 'scarf', c: '#36e0c4' }] },
      fiddler: { hat: 'pointed', hatColour: '#7a3ac8' }, dancer0: { hat: 'bandana', hatColour: '#2a6ab8' }, dancer1: { hat: 'bonnet', hatColour: '#ffb4d8' },
      lookout: { hat: 'peaked', hatColour: '#1f2f5a', badge: '#ffd45a' }, fisher: { hat: 'sou' }, miller: { hat: 'chef', kit: [{ k: 'apron', c: '#fff4e8' }] },
      gardener: { hat: 'straw', kit: [{ k: 'apron', c: '#4ac88a' }] }, punter0: { hat: 'bowler' }, punter1: { hat: 'tricorn', hatColour: '#6a2a3a' }
    };
    Rigs.register('toad_folk', function (spec, ctx) {
      var tune = -99;
      return {
        radius: spec.radius || 40,
        update: function (dt, t) {
          if (!spec.music || t - tune < 9.6 || !ctx.sound || !close(ctx, spec.p, 44)) return;
          tune = t; ctx.sound('pb_toadstool_jig', spec.p, 0.45);
        },
        draw: function (pen, t) {
          var M = global.Mannequin, PF = global.PBFolk;
          if (!M || !pen.near) return;
          var bl = SP.bloom(t);
          (spec.people || []).forEach(function (q, i) {
            var what = q[4], n = i * 1.9 + (spec.seed || 0), key = FOLK[what] ? what : what + (i % (what === 'drinker' ? 4 : 2)), look = FOLK[key] || {};
            var o = { t: t, seed: n };
            for (var k in look) if (look.hasOwnProperty(k)) o[k] = look[k];
            if (typeof o.hat === 'string' && PF && PF.HATS[o.hat]) o.hat = PF.HATS[o.hat];
            var y = q[1] + bl * (1.3 + 0.5 * Math.sin(t * 0.9 + n)), yaw = q[3];
            if (what === 'drinker') {
              o = M.merge(o, M.idle(t, n), i % 3 === 2 ? M.talk(t, n, 1) : M.sip(t, n, -1), { sit: 'chair', seat: 1.25, hold: 'mug' });
            } else if (what === 'keeper') {
              o = M.merge(o, M.idle(t, n), { hold: 'mug', aimR: [-0.25, 1.35, 1.25], aimL: [0.05 + Math.sin(t * 5) * 0.12, 1.5 + Math.cos(t * 5) * 0.1, 1.3] });
              yaw += Math.sin(t * 0.3) * 0.5;
            } else if (what === 'fiddler') {
              var saw = Math.sin(t * 9);
              o = M.merge(o, { aimL: [0.55, 2.3, 1.35], aimR: [-0.35 + saw * 0.35, 2.05 - saw * 0.12, 1.25], tilt: 0.25, bob: Math.abs(Math.sin(t * 4.5)) * 0.1,
                               rl: -Math.max(0, Math.sin(t * 9)) * 0.15, lean: 0.05 + Math.sin(t * 2.2) * 0.06 });
            } else if (what === 'dancer') {
              var hop = Math.abs(Math.sin(t * 4.5 + i)), kick = Math.sin(t * 4.5 + i);
              o = M.merge(o, { bob: hop * 0.5, ll: -Math.max(0, kick) * 1.0, rl: -Math.max(0, -kick) * 1.0, lk: Math.max(0, kick) * 0.9, rk: Math.max(0, -kick) * 0.9,
                               la: -0.4, ra: -0.4, lx: 0.9, rx: 0.9 });
              yaw += t * 0.7 * (i % 2 ? 1 : -1);
            } else if (what === 'lookout') {
              o = M.merge(o, M.idle(t, n), { aimR: [-0.12, 2.76, 1.4], aimL: [0.12, 2.74, 1.4] });
              yaw += Math.sin(t * 0.21) * 1.4;
            } else if (what === 'fisher') {
              o = M.merge(o, M.idle(t, n), { sit: 'chair', seat: 0.3, aimR: [-0.3, 1.2, 1.3], aimL: [0.25, 1.3, 1.45] });
            } else if (what === 'miller') {
              o = M.merge(o, M.idle(t, n), { aimR: [-0.5, 1.4 + Math.sin(t * 2) * 0.3, 1.2], aimL: [0.5, 1.4 + Math.cos(t * 2) * 0.3, 1.2] });
            } else if (what === 'gardener') {
              o = M.merge(o, M.idle(t, n), { lean: 0.3, aimR: [-0.3, 0.7, 1.5] });
              yaw += Math.sin(t * 0.4) * 0.6;
            } else if (what === 'punter') {
              o = M.merge(o, Math.sin(t * 0.37 + n) > 0.4 ? M.cheer(t, n) : M.idle(t, n));
            }
            if (bl > 0.05 && what !== 'fiddler') {
              // nothing under their feet: arms and legs all over the place
              o.la = lerp(o.la || 0, -1.2 + Math.sin(t * 2.1 + n) * 0.6, bl * 0.8); o.lx = lerp(o.lx || 0, 0.8, bl);
              o.ll = lerp(o.ll || 0, -0.3 + Math.sin(t * 1.7 + n) * 0.5, bl); o.rl = lerp(o.rl || 0, 0.3 - Math.sin(t * 1.7 + n) * 0.5, bl);
              if (o.sit) o.sitK = 1 - bl * 0.7;
            }
            var f = child(frame([q[0], y, q[2]], yaw, 1), [0, 0, 0], bl * Math.sin(t * 0.8 + n) * 0.22, 0, bl * Math.cos(t * 0.7 + n) * 0.2);
            var fr = M.draw(pen, f, o);
            if (!fr) return;
            var Tk = fr.trunk;
            if (what === 'fiddler') {
              pen.part(Tk, 'box', [0.42, 2.25, 0.95], [0.75, 0.26, 1.2], '#a8582a', { rx: 0.1, ry: 0.35 });
              pen.rod(point(Tk, [0.55, 2.4, 1.4]), point(Tk, [0.85, 2.5, 2.3]), 0.14, '#3a2014', null, 'box');
              var hr = fr.hand.r.p, tip = point(Tk, [0.9 + Math.sin(t * 9) * 0.35, 2.5, 1.2]);
              pen.rod(hr, tip, 0.07, '#f4e8d0', null, 'box');
            } else if (what === 'lookout') {
              pen.rod(point(Tk, [-0.02, 2.74, 0.78]), point(Tk, [-0.1, 2.84, 2.3]), 0.24, '#ffc83a', { m: 'metal' });
            } else if (what === 'fisher') {
              var h1 = fr.hand.r.p, far = point(f, [0, 5.2 + Math.sin(t * 1.1) * 0.2, 5.2]);
              pen.rod(h1, far, 0.12, '#a87a4a');
              pen.rod(far, [far[0], (spec.water || -1), far[2]], 0.04, '#fff4e8');
              pen.part(frame([far[0], (spec.water || -1) + 0.1 + Math.sin(t * 2) * 0.08, far[2]], 0, 1), 'box', [0, 0, 0], [0.4, 0.4, 0.4], '#ff5b4c');
            } else if (what === 'gardener') {
              pen.part(fr.hand.r, 'box', [0, -0.3, 0.2], [0.7, 0.8, 0.9], '#5ab8ff');
              for (var w = 0; w < 5; w++) {
                var u = (t * 1.4 + w / 5) % 1;
                pen.part(fr.hand.r, 'box', [Math.sin(w * 2) * 0.2, -0.2 - u * 1.6, 0.9 + u * 0.7], [0.12, 0.2, 0.12], '#a8f0ff', { m: 'neon', a: 1 - u });
              }
            }
          });
        }
      };
    });

    /* The snail derby: four runners on the long table, at it since the day
       before yesterday. */
    Rigs.register('toad_derby', function (spec) {
      return {
        radius: 14,
        draw: function (pen, t) {
          if (!pen.near) return;
          for (var i = 0; i < 4; i++) {
            var u = ((t / (900 + i * 41) + i * 0.13) % 1), x = -3.9 + u * 7.6, c = ['#ff5b4c', '#3a8cff', '#ffc83a', '#5ae0a0'][i];
            var f = frame([spec.p[0] + x, spec.p[1], spec.p[2] - 1.3 + i * 1.0], Math.PI / 2, 0.52), s = Math.sin(t * 1.4 + i);
            pen.part(f, 'box', [0, 0.18, 0], [0.8, 0.36, 2.6 + s * 0.2], '#e8b8c8');
            pen.part(f, 'box', [0, 0.95, -0.2], [1.0, 1.3, 1.4], c);
            pen.part(f, 'box', [0, 1.75, -0.2], [0.8, 0.4, 0.9], '#fff4e8');
            pen.part(f, 'box', [0.51, 1.0, -0.2], [0.04, 0.7, 0.7], '#ffffff');
            pen.part(f, 'box', [0, 0.6, 1.3], [0.6, 0.9, 0.5], '#e8b8c8');
            for (var e = -1; e <= 1; e += 2) pen.part(f, 'box', [e * 0.2, 1.3 + s * 0.05, 1.35], [0.14, 0.7, 0.14], '#fff4e8');
          }
        }
      };
    });

    /* A very small door, a light in it; now and then somebody even smaller
       looks out, and shuts it again. */
    Rigs.register('toad_door', function (spec, ctx) {
      var shut = 0;
      return {
        radius: 12,
        draw: function (pen, t) {
          if (!pen.near) return;
          var c = t % 31, open = clamp(Math.min(c - 22, 29.5 - c) * 2.2, 0, 1), who = nearest(ctx, spec.p, 4.5);
          if (who) shut = t;
          if (t - shut < 5) open = 0;
          var F = frame(spec.p, spec.yaw, 1);
          pen.part(F, 'box', [0, 0.5, -0.02], [0.6, 0.96, 0.03], '#ffe08a', { m: 'neon' });
          pen.part(child(F, [-0.3, 0.5, 0.03], 0, -open * 1.7, 0), 'box', [0.3, 0, 0], [0.6, 0.96, 0.07], '#c83a5a');
          pen.part(child(F, [-0.3, 0.5, 0.03], 0, -open * 1.7, 0), 'box', [0.5, 0, 0.06], [0.08, 0.08, 0.06], '#ffd45a', { m: 'metal' });
          if (open > 0.6) {
            var g = child(F, [0.05, 0, 0.1 + open * 0.12], 0, Math.sin(t * 2.4) * 0.6, 0);
            pen.part(g, 'cyl', [0, 0.24, 0], [0.22, 0.44, 0.22], '#fff2e2');
            pen.part(g, 'cyl', [0, 0.52, 0], [0.5, 0.18, 0.5], '#5ab8ff');
            for (var s = -1; s <= 1; s += 2) pen.part(g, 'box', [s * 0.05, 0.3, 0.11], [0.04, 0.08, 0.02], '#1b1030');
          }
          for (var i = 0; i < 2; i++) {
            var u = (t * 0.3 + i / 2) % 1;
            pen.part(F, 'sph', [0.36 + u * 0.2, 1.55 + u * 1.1, 0.0], [0.12 + u * 0.24, 0.12 + u * 0.2, 0.12 + u * 0.24], '#f0e8fa', { a: 0.55 * (1 - u) });
          }
        }
      };
    });

    /* Nutshells with leaves for sails, bobbing at the quay or going round
       the basin (``at``: [x, z, how far round]). */
    Rigs.register('toad_boats', function (spec, ctx) {
      return {
        radius: 40,
        draw: function (pen, t) {
          var y = spec.p[1];
          (spec.at || []).forEach(function (q, i) {
            var r = q[2] || 0, a = t * 0.12 * (i % 2 ? 1 : -1) + i * 2;
            var x = q[0] + Math.cos(a) * r, z = q[1] + Math.sin(a) * r, yaw = r ? Math.atan2(-Math.sin(a), Math.cos(a)) + (i % 2 ? 0 : Math.PI) : i * 1.3;
            var f = child(frame([x, y + Math.sin(t * 1.2 + i) * 0.14, z], yaw, 1), [0, 0, 0], Math.sin(t * 1.0 + i) * 0.06, 0, Math.sin(t * 1.3 + i * 2) * 0.08);
            pen.part(f, 'hemi', [0, 0.25, 0], [3.0, 1.8, 4.6], '#a86a3a', { rx: Math.PI });
            pen.part(f, 'cyl', [0, 0.98, 0], [2.6, 0.12, 4.1], '#e8b878');
            pen.part(f, 'cyl', [0, 2.6, -0.2], [0.16, 3.6, 0.16], '#8a5a3a');
            pen.part(child(f, [0, 2.9, -0.05], 0.12, 0.35 + Math.sin(t * 0.9 + i) * 0.12, 0), 'leaf', [0, 0, 0.2], [2.8, 3.8, 0.9], ['#5ae08a', '#ffb05a', '#ff7ab0', '#8ad0ff'][i % 4]);
            pen.part(f, 'box', [0, 4.5, -0.2], [0.3, 0.3, 0.3], '#ffd45a', { m: 'neon' });
          });
        }
      };
    });

    /* A mill's sails: four great petals, turning -- faster when the air is
       full -- throwing off a little gold as they go. */
    Rigs.register('toad_sails', function (spec) {
      var R = spec.r || 9, turn = hash(spec.seed || 0) * TAU, last = 0;
      return {
        radius: R + 14,
        draw: function (pen, t) {
          var dt = last ? clamp(t - last, 0, 0.1) : 0; last = t;
          turn += dt * (0.55 + SP.bloom(t) * 1.6 + SP.breath(t) * 0.12);
          var F = frame(spec.p, 0, 1), base = turn + t * 0;
          pen.part(F, 'cyl', [0, 0, -0.2], [2.0, 1.8, 2.0], '#8a5a4a', { rx: Math.PI / 2 });
          pen.part(F, 'sph', [0, 0, 0.9], [1.7, 1.7, 1.2], GOLD, { m: 'metal' });
          for (var k = 0; k < 4; k++) {
            var P = child(F, [0, 0, 0.25], 0, 0, base + k * Math.PI / 2);
            pen.part(P, 'box', [0, R * 0.5, 0], [0.4, R, 0.4], '#a87a5a');
            pen.part(P, 'box', [0.95, R * 0.34, 0.12], [2.2, R * 0.34, 0.16], '#ff8fbe', { ry: 0.16 });
            pen.part(P, 'box', [1.2, R * 0.64, 0.14], [2.9, R * 0.34, 0.16], '#ff6fa8', { ry: 0.16 });
            pen.part(P, 'box', [0.95, R * 0.9, 0.12], [2.0, R * 0.2, 0.16], '#ffb4d4', { ry: 0.16 });
            pen.part(P, 'box', [1.1, R * 0.6, 0.26], [0.18, R * 0.7, 0.1], '#fff0f6', { ry: 0.16 });
          }
          if (!pen.near) return;
          for (var i = 0; i < 16; i++) {
            var u = (t * 0.3 + i / 16) % 1, a = -(base - u * 1.8) + hash(i) * 0.6 + (i % 4) * Math.PI / 2;
            pen.part(F, 'box', [Math.sin(a) * (R + u * 6), Math.cos(a) * (R + u * 4) - u * 3, 1 + u * 3], [0.24, 0.24, 0.24], GOLD, { m: 'neon', a: 1 - u });
          }
        }
      };
    });

    /* The millstone going round under the hopper, gold dust running out. */
    Rigs.register('toad_stone', function (spec, ctx) {
      var heard = 0;
      return {
        radius: 14,
        update: function (dt, t) { if (t - heard > 1.9 && ctx.sound && close(ctx, spec.p, 16)) { heard = t; ctx.sound('pb_toadstool_mill', spec.p, 0.35); } },
        draw: function (pen, t) {
          if (!pen.near) return;
          var f = frame(spec.p, t * 1.1, 1);
          pen.part(f, 'cyl', [0, 0.4, 0], [4.3, 0.8, 4.3], '#d0c6e0');
          for (var i = 0; i < 4; i++) pen.part(f, 'box', [0, 0.82, 0], [3.8, 0.06, 0.3], '#a89ac0', { ry: i * Math.PI / 4 });
          pen.part(f, 'cyl', [0, 3.0, 0], [0.4, 4.6, 0.4], '#8a5a4a');
          pen.part(frame([spec.p[0] + Math.sin(t * 22) * 0.06, spec.p[1], spec.p[2]], 0, 1), 'cone', [0, 4.7, 0], [2.4, 1.8, 2.4], '#b87e54', { rx: Math.PI });
          for (i = 0; i < 14; i++) {
            var u = (t * 0.8 + i / 14) % 1, a = i * 2.4 + t;
            pen.part(frame(spec.p, 0, 1), 'box', [Math.cos(a) * (2.2 + u * 0.8), 0.7 - u * 1.6, Math.sin(a) * (2.2 + u * 0.8)], [0.16, 0.2, 0.16], '#ffe08a', { m: 'neon', a: 1 - u * 0.6 });
          }
        }
      };
    });

    /* A crew's flag on its mast, flying away from the ship it belongs to. */
    Rigs.register('toad_flag', function (spec) {
      return {
        radius: 30,
        draw: function (pen, t) {
          var bl = SP.bloom(t), side = spec.side || 1;
          for (var i = 0; i < 7; i++) {
            var u = (i + 0.5) / 7, w = Math.sin(t * 4.2 - u * 5) * u * 0.7;
            pen.part(frame([spec.p[0] - side * (0.3 + u * 4.6), spec.p[1] - 1.5 + w * 0.3 + bl * u * 1.4, spec.p[2] + w], 0, 1), 'box', [0, 0, 0], [0.76, 2.8, 0.1],
                     i === 3 ? '#fff4e8' : spec.colour, { ry: w * 0.3 });
          }
        }
      };
    });

    /* The bell under the Bell: it swings a little always, and rings them all
       up when the toadstools start to fill. */
    Rigs.register('toad_bell', function (spec, ctx) {
      var rung = 0, swing = 0;
      return {
        radius: 24,
        update: function (dt, t) {
          var hard = SP.phase === 'in' ? 1 : 0;
          swing = Rigs.approach(swing, hard ? 0.62 : 0.05, hard ? 2.5 : 0.7, dt);
          if (hard && t - rung > 1.25 && ctx.sound && close(ctx, spec.p, 110)) { rung = t; ctx.sound('pb_toadstool_bell', spec.p, 0.8); }
        },
        draw: function (pen, t) {
          var f = child(frame(spec.p, 0, 1), [0, 0, 0], Math.sin(t * 2.5 + spec.seed) * swing, 0, 0);
          pen.part(f, 'box', [0, -0.9, 0], [0.34, 1.8, 0.34], '#8a5a4a');
          pen.part(f, 'cyl', [0, -1.9, 0], [1.5, 0.5, 1.5], '#e0a030', { m: 'metal' });
          pen.part(f, 'cyl', [0, -2.9, 0], [2.5, 1.7, 2.5], '#ffc83a', { m: 'metal' });
          pen.part(f, 'cyl', [0, -4.0, 0], [3.1, 0.8, 3.1], '#ffd45a', { m: 'metal' });
          pen.part(f, 'cyl', [0, -4.5, 0], [3.7, 0.3, 3.7], '#e0a030', { m: 'metal' });
          pen.part(child(f, [0, -2.4, 0], -Math.sin(t * 2.5 + spec.seed - 0.7) * swing * 1.2, 0, 0), 'box', [0, -1.5, 0], [0.6, 2.9, 0.6], '#7a4a3a');
        }
      };
    });

    /* A swing under the Leaner, and somebody on it. */
    Rigs.register('toad_swing', function (spec) {
      return {
        radius: 26,
        draw: function (pen, t) {
          var bl = SP.bloom(t), a = Math.sin(t * (1.25 - bl * 0.5)) * (0.52 + bl * 0.45), L = spec.drop || 10;
          var f = child(frame(spec.p, spec.yaw || 0, 1), [0, 0, 0], a, 0, 0);
          for (var s = -1; s <= 1; s += 2) pen.part(f, 'box', [s * 1.3, -L / 2, 0], [0.14, L, 0.14], '#f6f2ff');
          pen.part(f, 'box', [0, -L, 0], [3.2, 0.3, 1.5], '#c89066');
          var M = global.Mannequin;
          if (!M || !pen.near) return;
          var kick = Math.cos(t * (1.25 - bl * 0.5)), PF = global.PBFolk;
          var hat = PF && PF.HATS.bonnet ? PF.HATS.bonnet : 'sunhat';
          M.draw(pen, child(f, [0, -L - 1.05, 0], 0, 0, 0), { sit: 'chair', seat: 1.2, lk: 0.5 + kick * 0.6, rk: 0.5 + kick * 0.6, lean: -a * 0.5, hat: hat, hatColour: '#ffe08a',
                                                              aimL: [1.3, 2.6, 0.1], aimR: [-1.3, 2.6, 0.1] });
        }
      };
    });

    /* Her heart, in the root down in the Mycelium: it beats, slowly, and
       fast while she fills. */
    Rigs.register('toad_heart', function (spec, ctx) {
      var phase = 0, last = 0, R = spec.r || 6;
      return {
        radius: 40,
        draw: function (pen, t) {
          var dt = last ? clamp(t - last, 0, 0.1) : 0; last = t;
          var was = phase;
          phase += dt * (SP.phase === 'in' ? 2.1 : (SP.phase === 'out' ? 1.5 : 0.85));
          var u = phase % 1, beat = Math.exp(-u * 7) + 0.6 * Math.exp(-Math.pow((u - 0.24) * 9, 2));
          if (Math.floor(was) !== Math.floor(phase) && ctx.sound && close(ctx, spec.p, 32)) ctx.sound('pb_toadstool_heart', spec.p, 0.6);
          var f = frame(spec.p, 0, 1), col = SP.bloom(t) > 0.3 ? GOLD : '#ff7aa8';
          for (var i = 0; i < 4; i++) {
            pen.part(f, 'cyl', [0, -1.6 + i * 1.1, 0], [2 * R + 0.7 + beat * (0.9 - i * 0.1), 0.34, 2 * R + 0.7 + beat * (0.9 - i * 0.1)], col, { m: 'neon', a: 0.35 + 0.5 * beat });
          }
          for (i = 0; i < 3; i++) {
            var k = (u + i / 3) % 1;
            pen.part(frame([spec.p[0], spec.p[1] - 5.55, spec.p[2]], 0, 1), 'torus', [0, 0, 0], [18 + k * 26, 0.3, 18 + k * 26], col, { m: 'neon', a: 0.4 * (1 - k) });
          }
        }
      };
    });

    /* Mist, lying on the water and the low ground: long flat banks of it
       that drift, and thin out in the bloom. */
    Rigs.register('toad_mist', function (spec) {
      var n = spec.n || 16, R = spec.r || 90, p = spec.p;
      return {
        radius: R + 40,
        draw: function (pen, t) {
          var thin = 1 - 0.6 * SP.bloom(t);
          for (var i = 0; i < n; i++) {
            var h = hash(i * 2.7), h2 = hash(i * 5.1 + 3), a = h * TAU + t * (0.006 + 0.008 * h2), r = R * (0.3 + 0.75 * Math.sqrt(h2));
            var s = 26 + 26 * hash(i * 9.3), lie = Math.sin(t * 0.13 + i) * 0.5;
            pen.part(frame([p[0] + Math.cos(a) * r, p[1] + 0.6 + h * 1.6 + lie, p[2] + Math.sin(a) * r * 1.02], a + h * 3, 1), 'sph', [0, 0, 0],
                     [s, 2.2 + h2 * 1.6, s * 0.5], i % 3 ? '#e8d4ff' : '#c8fff4', { a: (0.10 + 0.05 * Math.sin(t * 0.2 + i * 2)) * thin });
          }
        }
      };
    });

    /* The giants out beyond the reef breathe as well, a moment after. */
    Rigs.register('toad_plume', function (spec) {
      return {
        radius: 9000,
        draw: function (pen, t) {
          (spec.at || []).forEach(function (q, k) {
            var late = t - 1.2 - k * 0.35, g = SP.glow(late), bl = SP.bloom(late), R = q[3];
            pen.part(frame([q[0], q[1], q[2]], 0, 1), 'cyl', [0, 0, 0], [1.86 * R, 1.2, 1.86 * R], q[4], { m: 'neon', a: 0.12 + 0.36 * g });
            if (bl < 0.05) return;
            for (var i = 0; i < 9; i++) {
              var u = (t * 0.05 + hash(i + k * 11)) % 1, a = hash(i * 3 + k) * TAU, r = R * (0.3 + 0.7 * hash(i * 7 + k));
              pen.part(frame([q[0] + Math.cos(a) * r, q[1] - u * R * 0.9, q[2] + Math.sin(a) * r], a, 1), 'sph', [0, 0, 0],
                       [R * (0.1 + u * 0.16), R * (0.08 + u * 0.1), R * (0.1 + u * 0.16)], '#ffd98a', { m: 'neon', a: 0.22 * bl * Math.sin(u * Math.PI) });
            }
          });
        }
      };
    });
  }

  // ============================================================= the bloom
  /* Your half of the twist.  While the spores are out you weigh a third of
     what you did (more with a chest in your arms), and a cap throws you
     higher than the ground does; and at any time the springcaps throw you
     and the Funnels carry you up.  The rules do the same for the bots
     (app/game/worlds/area_rules/plunder_bay/toadstool.py: keep the numbers
     in step). */
  var EXT = global.PBTwists = global.PBTwists || { kinds: {}, register: function (kind, def) { this.kinds[kind] = def; } };
  var LIGHT = 0.34, HEAVY = { chest: 0.55, idol: 0.62 }, SPRING_BLOOM = 0.8, LIFT_SPEED = 17;
  var springs = [], lifts = [], caps = [], inLift = 0, sprung = 0, fluff = 0;
  var clock = function () { return Rigs ? Rigs.clock() : Date.now() / 1000; };

  function liftAt(pos) {
    for (var i = 0; i < lifts.length; i++) {
      var l = lifts[i];
      if (Math.abs(pos[0] - l[0]) < l[2] && Math.abs(pos[2] - l[1]) < l[2] && pos[1] > l[3] - 1 && pos[1] < l[4]) return l;
    }
    return null;
  }

  EXT.register('spores', {
    text: { warn: 'THE TOADSTOOLS ARE BREATHING IN', warnSub: 'Every cap on the island is filling. Get to high ground...',
            on: 'SPORE BLOOM!', onSub: 'You weigh next to nothing. Leap the treetops -- there are gems on the caps',
            off: 'The spores settle, and everybody comes down', colour: '#ffd45a', chip: 'SPORE BLOOM' },
    map: function (api) {
      var ex = api.ex() || {}, c = api.centre() || [0, 0, 0];
      springs = (ex.springs || []).map(function (s) { return [s[0] + c[0], s[1], s[2] + c[2], s[3], s[4]]; });
      lifts = (ex.lifts || []).map(function (l) { return [l[0] + c[0], l[1] + c[2], l[2], l[3], l[4]]; });
      caps = ((ex.spores || {}).caps || []).map(function (q) { return [q[0] + c[0], q[1] + c[2], q[2], q[3], q[4]]; });
    },
    reset: function () { SP.set('calm', -1e9); SP.rich = 0; },
    message: function (msg, api) {
      if (msg.k !== 'tw_spores') return;
      var me = api.client.myId, parts = api.particles(), i;
      if (msg.s === 'in') {
        SP.set('in', clock());
        api.client.audio.play('pb_toadstool_in', { volume: 0.9 });
      } else if (msg.s === 'on') {
        SP.set('out', clock() - (msg.ago || 0));
        if (!msg.quiet) { api.shake(0.25, 0.9); api.flash('rgba(255,214,110,0.4)', 700); }
      } else if (msg.s === 'off') {
        SP.set('calm', clock());
        api.client.audio.play('pb_toadstool_settle', { volume: 0.7 });
      } else if (msg.s === 'took') {
        if (msg.p && parts) {
          for (i = 0; i < 22; i++) {
            parts.spawn({ p: [msg.p[0], msg.p[1] + 1.5, msg.p[2]], v: [(Math.random() - 0.5) * 14, 4 + Math.random() * 9, (Math.random() - 0.5) * 14],
              life: 1.4, size: 0.42, grow: -0.2, gravity: -12, spin: 3, blend: 'add', shape: 'star', colors: ['#ffd45a', '#fff0b0', '#ff9ae0'] });
          }
        }
        if (msg.who === me) {
          api.banner(msg.air ? 'OUT OF THE AIR!' : 'CAP GEM!', msg.air ? 'Caught on the wing -- a feat' : 'Right off the top of a cap -- a feat', 'good', 1800);
          api.client.audio.play('pb_toadstool_gem', { volume: 0.8 });
        }
      } else if (msg.s === 'puff') {
        if (msg.p) api.playAt('pb_toadstool_puff', msg.p, 0.9);
        if (msg.p && parts) {
          for (i = 0; i < 16; i++) {
            parts.spawn({ p: [msg.p[0] + (Math.random() - 0.5) * 4, msg.p[1], msg.p[2] + (Math.random() - 0.5) * 4], v: [(Math.random() - 0.5) * 9, 4 + Math.random() * 8, (Math.random() - 0.5) * 9],
              life: 1.8, size: 1.4, grow: 1.8, gravity: -1, spin: 1, blend: 'normal', shape: 'puff', colors: ['#ffe08a', '#ffc85a', '#fff0c0'] });
          }
        }
      }
    },
    gravityScale: function (api) {
      if (inLift && clock() - inLift < 0.2) return 0;
      if (SP.phase !== 'out') return 1;
      return HEAVY[api.carrying()] || LIGHT;
    },
    jumpScale: function (api) {
      if (SP.phase !== 'out') return 1;
      var p = api.myPos();
      for (var i = 0; i < caps.length; i++) {
        if (Math.hypot(p[0] - caps[i][0], p[2] - caps[i][1]) < caps[i][2] && p[1] > caps[i][4] - 0.5 && p[1] < caps[i][3] + 1.5) return 1.16;
      }
      return 1;
    },
    afterStep: function (local, result, dt, api) {
      var t = clock(), p = local.pos, i;
      var l = liftAt(p);
      if (l) {
        inLift = t;
        var want = p[1] < l[4] - 2.4 ? LIFT_SPEED : (l[4] - 0.6 - p[1]) * 6;
        local.vel[1] += (want - local.vel[1]) * Math.min(1, dt * 7);
        result.grounded = false;
        if (p[1] > l[4] - 2.6) {
          // at the top it lets you go, off to whichever side you are facing
          var ox = p[0] - l[0], oz = p[2] - l[1], od = Math.hypot(ox, oz);
          if (od < 0.8) { ox = Math.sin(local.yaw); oz = Math.cos(local.yaw); od = 1; }
          local.vel[0] += ox / od * 46 * dt; local.vel[2] += oz / od * 46 * dt;
        }
      } else if (inLift) {
        inLift = 0;
      }
      if (result.grounded && t - sprung > 0.25) {
        for (i = 0; i < springs.length; i++) {
          var s = springs[i];
          if (Math.abs(p[1] - s[1]) < 0.6 && Math.hypot(p[0] - s[0], p[2] - s[2]) < s[3]) {
            sprung = t;
            local.vel[1] = s[4] * (SP.phase === 'out' ? SPRING_BLOOM : 1);
            p[1] += 0.25;
            result.grounded = false;
            api.client.audio.play('pb_toadstool_spring', { volume: 0.8 });
            break;
          }
        }
      }
      // a little gold off your heels as you go
      if (SP.phase === 'out' && !result.grounded && t - fluff > 0.09 && api.particles()) {
        fluff = t;
        api.particles().spawn({ p: [p[0] + (Math.random() - 0.5) * 1.6, p[1] + 0.4, p[2] + (Math.random() - 0.5) * 1.6], v: [0, -1.2, 0], life: 1.6, size: 0.3, grow: -0.12,
          gravity: 0, spin: 2, blend: 'add', shape: 'spark', colors: ['#ffd45a', '#fff0b0'] });
      }
    },
    draw: function (r, dt, time, api) {
      var pb = api.pb() || {}, tw = (api.ax() || {}).tw || {}, items = api.items(), t = clock();
      SP.rich = (pb.tw && pb.tw.rich) || 0;
      // (somebody who came in the middle of it has only the state to go by)
      if (api.twist().on && SP.phase !== 'out') SP.set('out', t);
      else if (!api.twist().on && SP.phase === 'out' && t - SP.at > 3) SP.set('calm', t);
      (tw.g || []).forEach(function (id) {
        var it = items[id];
        if (!it) return;
        var p = it.p, k = 0.6 + 0.4 * Math.sin(t * 4 + id);
        api.put(r, 'cyl', p[0], p[1] + 15, p[2], 0, 0, 0, 1.6, 30, 1.6, '#ffd45a', 0.16 + 0.08 * k, 2, 1);
        api.put(r, 'cyl', p[0], p[1] + 15, p[2], 0, 0, 0, 0.6, 30, 0.6, '#fff4c8', 0.3, 2, 1);
        for (var i = 0; i < 3; i++) {
          var u = (t * 0.6 + i / 3) % 1;
          api.put(r, 'torus', p[0], p[1] + 0.4 + u * 5, p[2], 0, 0, 0, 4.4 * (1 - u * 0.6), 0.3, 4.4 * (1 - u * 0.6), '#ff9ae0', 0.6 * (1 - u), 2, 1);
        }
        for (i = 0; i < 5; i++) {
          var a = t * 1.8 + i * TAU / 5;
          api.put(r, 'sparkle', p[0] + Math.cos(a) * 2, p[1] + 1.4 + Math.sin(t * 3 + i) * 0.7, p[2] + Math.sin(a) * 2, 0, a, 0, 0.7, 0.7, 0.4, '#fff4c8', 1, 2, 1);
        }
      });
    },
    prompt: function (api) {
      var p = api.myPos();
      if (SP.phase === 'out') {
        if (api.carrying()) return 'LIGHT AS THISTLEDOWN -- leap for home with it, or R: thrown treasure sails right over the trees';
        return 'LIGHT AS THISTLEDOWN -- leap from cap to cap: the gems on top of them are a feat';
      }
      for (var i = 0; i < lifts.length; i++) {
        var l = lifts[i], d = Math.hypot(p[0] - l[0], p[2] - l[1]);
        if (d < 10 && p[1] < l[4] - 6 && !liftAt(p)) return 'THE FUNNEL IS BREATHING -- step into the hollow and it carries you up to its cap';
      }
      return '';
    }
  });

  // ================================================================ sounds
  var GA = global.GameAudio;
  if (GA && GA.register) {
    var S0 = 262;
    var note = function (k) { return S0 * Math.pow(2, k / 12); };
    // the whole island filling its lungs, for six seconds
    GA.register('pb_toadstool_in', function (vol) {
      for (var i = 0; i < 12; i++) {
        (function (k, self) {
          self.later(k * 460, function () {
            var u = k / 11;
            this.noise({ filter: 'bandpass', freq: 180 + u * 520, freqEnd: 230 + u * 700, dur: 0.95, gain: (0.05 + 0.26 * u) * vol });
            this.tone({ type: 'sine', freq: 52 + u * 34, freqEnd: 56 + u * 38, dur: 0.9, gain: (0.08 + 0.16 * u) * vol });
          });
        })(i, this);
      }
    });
    // ... and out
    GA.register('pb_twist_spores', function (vol) {
      this.noise({ filter: 'lowpass', freq: 2400, freqEnd: 120, dur: 2.6, gain: 0.6 * vol });
      this.tone({ type: 'sine', freq: 110, freqEnd: 40, dur: 1.4, gain: 0.35 * vol });
      [0, 4, 7, 11, 14, 19, 23].forEach(function (k, i) {
        this.later(240 + i * 110, function () { this.tone({ type: 'sine', freq: note(k + 12), dur: 1.6, gain: 0.09 * vol }); this.tone({ type: 'triangle', freq: note(k), dur: 1.4, gain: 0.05 * vol }); });
      }, this);
    });
    GA.register('pb_toadstool_settle', function (vol) {
      [23, 19, 14, 11, 7, 4, 0].forEach(function (k, i) {
        this.later(i * 150, function () { this.tone({ type: 'sine', freq: note(k + 7), dur: 1.0, gain: 0.06 * vol }); });
      }, this);
      this.noise({ filter: 'lowpass', freq: 500, freqEnd: 90, dur: 1.8, gain: 0.2 * vol });
    });
    GA.register('pb_toadstool_puff', function (vol) {
      this.noise({ filter: 'lowpass', freq: 1300, freqEnd: 260, dur: 0.42, gain: 0.34 * vol });
      this.tone({ type: 'sine', freq: 210, freqEnd: 90, dur: 0.22, gain: 0.14 * vol });
    });
    [0, 3, 7, 10, 14].forEach(function (k, i) {
      GA.register('pb_toadstool_drip' + i, function (vol) {
        this.tone({ type: 'sine', freq: note(k + 24), freqEnd: note(k + 24) * 0.995, dur: 1.3, gain: 0.12 * vol });
        this.tone({ type: 'sine', freq: note(k + 36), dur: 0.5, gain: 0.05 * vol });
      });
    });
    [0, 5, 7, 12].forEach(function (k, i) {
      GA.register('pb_toadstool_croak' + i, function (vol) {
        this.tone({ type: 'square', freq: note(k - 12), freqEnd: note(k - 10), dur: 0.11, gain: 0.05 * vol });
        this.later(120, function () { this.tone({ type: 'square', freq: note(k - 11), freqEnd: note(k - 14), dur: 0.17, gain: 0.06 * vol }); });
      });
    });
    GA.register('pb_toadstool_ring', function (vol) {
      [0, 3, 7, 10, 12, 15, 19, 22, 24, 27].forEach(function (k, i) {
        this.later(i * 90, function () { this.tone({ type: 'sine', freq: note(k + 12), dur: 1.5, gain: 0.1 * vol }); });
      }, this);
    });
    GA.register('pb_toadstool_gem', function (vol) {
      [12, 16, 19, 24, 28].forEach(function (k, i) {
        this.later(i * 60, function () { this.tone({ type: 'triangle', freq: note(k), dur: 0.5, gain: 0.13 * vol }); });
      }, this);
    });
    GA.register('pb_toadstool_spring', function (vol) {
      this.tone({ type: 'triangle', freq: 130, freqEnd: 620, dur: 0.34, gain: 0.26 * vol });
      this.later(60, function () { this.tone({ type: 'sine', freq: 300, freqEnd: 900, dur: 0.3, gain: 0.12 * vol }); });
    });
    GA.register('pb_toadstool_bell', function (vol) {
      [1, 2.02, 2.74, 4.1].forEach(function (k, i) {
        this.tone({ type: 'sine', freq: 196 * k, dur: 2.6 - i * 0.5, gain: (0.2 - i * 0.04) * vol });
      }, this);
    });
    GA.register('pb_toadstool_heart', function (vol) {
      this.tone({ type: 'sine', freq: 58, freqEnd: 36, dur: 0.24, gain: 0.5 * vol });
      this.later(190, function () { this.tone({ type: 'sine', freq: 50, freqEnd: 32, dur: 0.22, gain: 0.34 * vol }); });
    });
    GA.register('pb_toadstool_lift', function (vol) {
      this.noise({ filter: 'bandpass', freq: 420, freqEnd: 760, dur: 2.4, gain: 0.16 * vol });
      this.tone({ type: 'sine', freq: note(-5), freqEnd: note(-3), dur: 2.4, gain: 0.07 * vol });
    });
    GA.register('pb_toadstool_mill', function (vol) {
      this.noise({ filter: 'lowpass', freq: 260, freqEnd: 180, dur: 1.5, gain: 0.3 * vol });
      this.later(700, function () { this.tone({ type: 'square', freq: 90, dur: 0.05, gain: 0.08 * vol }); });
    });
    // the fiddler's jig: eight bars of it, his own
    GA.register('pb_toadstool_jig', function (vol) {
      var J = [7, 11, 14, 11, 7, 11, 12, 9, 6, 9, 12, 9, 7, 11, 14, 19, 18, 16, 14, 12, 11, 9, 11, 12, 14, 11, 7, 7, 9, 6, 7, 7];
      J.forEach(function (k, i) {
        this.later(i * 222 + (i % 2 ? 24 : 0), function () {
          this.tone({ type: 'sawtooth', freq: note(k + 5), freqEnd: note(k + 5) * 1.004, dur: 0.24, gain: 0.05 * vol });
          if (i % 4 === 0) this.tone({ type: 'triangle', freq: note((i % 8 ? 0 : 7) - 12), dur: 0.2, gain: 0.09 * vol });
        });
      }, this);
    });
  }

  // ==== arrival and picture ====
  var Intro = global.AreaIntro;
  if (Intro) {
    Intro.register('pb_toadstool', {
      name: 'Toadstool Atoll',
      tagline: 'Toadstools as big as cathedrals -- and when they breathe out, nobody weighs a thing.',
      accent: '#ffd45a',
      cues: [[0.4, 'pb_toadstool_in', 0.7], [3.2, 'pb_twist_spores', 0.8]],
      draw: function (ctx, t) {
        var K = Intro.kit, g = ctx.createLinearGradient(0, 0, 0, K.VH);
        g.addColorStop(0, '#2a1470'); g.addColorStop(0.7, '#d86ab0'); g.addColorStop(1, '#ffb0b8');
        ctx.fillStyle = g; ctx.fillRect(0, 0, K.VW, K.VH);
        ctx.fillStyle = '#1fa8b8'; ctx.fillRect(0, K.VH * 0.78, K.VW, K.VH * 0.22);
        var up = smooth(t / 3.2), x = K.VW / 2, base = K.VH * 0.8, h = 420 * up;
        ctx.fillStyle = '#fff0dc'; ctx.fillRect(x - 40, base - h, 80, h);
        ctx.fillStyle = '#ff3658'; ctx.beginPath(); ctx.ellipse(x, base - h, 330 * up, 190 * up, 0, Math.PI, TAU); ctx.fill();
        for (var i = 0; i < 60; i++) {
          var u = clamp((t - 3.2) * 0.4 - hash(i) * 0.3, 0, 1);
          if (u <= 0) continue;
          ctx.fillStyle = 'rgba(255,212,90,' + (1 - u) + ')';
          ctx.fillRect(x + (hash(i * 3) - 0.5) * 900 * (0.4 + u), base - h + hash(i * 7) * 60 - u * 300, 8, 8);
        }
      }
    });
  }
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    Thumbs.registerWorld('pb_toadstool', {
      sky: { top: '#4a28a4', horizon: '#ff9fc0', sun: [0.34, 0.56, 0.76], clouds: 0.5, tint: '#ffd4b4' },
      camera: [[-24, 9, 34], [2, 13, -6], 50],
      build: function (parts, k) {
        k.box([0, -1, -40], [900, 0.4, 800], '#27d6d0');
        k.box([0, 0.4, -4], [60, 2.4, 50], '#52eca0');
        [[2, -8, 12, 22, '#ff3658'], [-18, -2, 7, 12, '#ff5b4c'], [20, 2, 6, 10, '#9a5ef2']].forEach(function (q) {
          k.box([q[0], q[3] / 2, q[1]], [q[2] * 0.34, q[3], q[2] * 0.34], '#fff2e2');
          k.box([q[0], q[3], q[1]], [q[2] * 2, 2, q[2] * 2], q[4]);
          k.box([q[0], q[3] + 1.8, q[1]], [q[2] * 1.5, 1.8, q[2] * 1.5], q[4]);
          k.box([q[0], q[3] + 3.4, q[1]], [q[2] * 0.9, 1.4, q[2] * 0.9], q[4]);
        });
        k.player(-6, 14, 0.4, { y: 1.6, anim: 'jump', time: 0.4 });
      }
    });
  }
})(window);
