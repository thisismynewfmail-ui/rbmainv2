/* Plunder Bay -- Typhoon Stilts (app/game/maps/events/plunder_bay/typhoon.py).

   The island's own moving scenery, its arrival scene and its picture.  The
   gusts themselves -- the shove, the gauge, the rain driven past you -- are
   the twist's (static/js/worlds/plunder_bay_twists.js), which hands this
   the wind in ``PBWind`` ({a: where it blows towards, k: how hard, ph});
   without it (a picture of the map) the wind here gusts on its own.

     typhoon_palms      palm crowns thrashing on their trunks, bent hard downwind
     typhoon_laundry    washing on a line, flogging -- a shirt tears loose in a gust
     typhoon_socks      windsocks on the roofs, filling and swinging round
     typhoon_nets       fishing nets hung to dry, bellying out
     typhoon_shutters   shutters banging open and shut
     typhoon_debris     leaves, a straw hat, an umbrella blown inside out -- and a
                        chicken -- tumbling across the island in the gusts
     typhoon_breakers   the sea breaking right over the bars, white
     typhoon_sampans    sampans tied up along the boardwalks, pitching and tugging
     typhoon_gong       the shrine's great gong, swung by the wind -- it booms
     typhoon_chimes     wind chimes under the eaves, going mad
     typhoon_signals    the typhoon signals hoisted up the mast on the bar
     typhoon_lanterns   paper lanterns swinging on their chains
     typhoon_fish       fish drying on racks, swinging
     typhoon_gulls      gulls trying to fly into the wind -- and going backwards
     typhoon_cat        a cat sheltering under a house, peeping out
     typhoon_luckycat   the market's lucky cat, waving -- faster as it blows
     typhoon_rain       curtains of rain sweeping across the lagoon */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2;
  function hash(n) { var x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); }
  function clamp(v, lo, hi) { return v < lo ? lo : (v > hi ? hi : v); }
  function lerp(a, b, k) { return a + (b - a) * k; }

  /* The wind now: from the twist when it is blowing, else a typhoon's
     ordinary gusting from the island's own quarter. */
  function windAt(t) {
    var W = global.PBWind;
    var k0 = 0.3 + 0.3 * Math.max(0, Math.sin(t * 0.7)) * Math.max(0, Math.sin(t * 1.9 + 1));
    if (W && W.ph && W.ph !== 'calm') {
      var k = W.ph === 'gust' ? Math.max(k0, 0.35 + 0.65 * (W.k || 0)) : (W.ph === 'eye' ? 0.08 : k0);
      return { a: W.a, x: Math.sin(W.a), z: Math.cos(W.a), k: k };
    }
    var a = 0.6 + Math.sin(t * 0.05) * 0.2;
    return { a: a, x: Math.sin(a), z: Math.cos(a), k: k0 };
  }

  // ================================================================== rigs
  var Rigs = global.Rigs;
  if (Rigs) {
    var frame = Rigs.frame, child = Rigs.child;
    var players = function (ctx) { return ctx && ctx.players ? ctx.players() : []; };
    var water = function (ctx) { return ctx && ctx.water ? ctx.water() : -1; };
    var blowing = function (ctx) { var tw = ctx && ctx.twist ? ctx.twist() : null; return !!(tw && tw.on && tw.kind === 'typhoon'); };

    /* A palm's crown at the top of its trunk, thrashing, bent downwind. */
    Rigs.register('typhoon_palms', function (spec) {
      var seed = spec.seed || 0;
      return {
        radius: 40,
        blocks: true,
        draw: function (pen, t) {
          var w = windAt(t), f = frame(spec.p, 0, 1);
          var lean = 0.25 + w.k * 0.9;
          for (var i = 0; i < 8; i++) {
            var a = i * TAU / 8 + seed;
            var dx = Math.sin(a), dz = Math.cos(a);
            var down = dx * w.x + dz * w.z;                 // fronds downwind stream out, upwind ones fold over
            var thrash = Math.sin(t * (6 + i) + seed + i) * 0.15 * (0.3 + w.k);
            var fr = child(f, [0, 0.4, 0], 0, Math.atan2(lerp(dx, w.x, lean * 0.6), lerp(dz, w.z, lean * 0.6)), 0);
            var droop = 0.5 - down * 0.3 * lean + thrash;
            var s1 = child(fr, [0, 0, 0], droop, 0, 0);
            pen.part(s1, 'box', [0, 0, 1.6], [1.0, 0.12, 3.2], i % 2 ? '#3a7a32' : '#4a8a3a');
            var s2 = child(s1, [0, 0, 3.2], 0.35 + thrash, 0, 0);
            pen.part(s2, 'box', [0, 0, 1.3], [0.8, 0.1, 2.6], i % 2 ? '#4a8a3a' : '#5a9a44');
          }
          pen.part(f, 'box', [0.4, -0.4, 0.2], [0.7, 0.7, 0.7], '#6a4a22');
          pen.part(f, 'box', [-0.3, -0.5, -0.4], [0.7, 0.7, 0.7], '#5a3a1a');
        }
      };
    });

    /* Washing on a line between two posts, flogging downwind; now and then
       in a gust a shirt tears off and goes sailing away. */
    Rigs.register('typhoon_laundry', function (spec) {
      var q = spec.q || [spec.p[0] + 8, spec.p[1], spec.p[2]], n = spec.n || 5, seed = spec.seed || 0;
      var COLS = ['#e8e4d8', '#c8302a', '#2a6ab8', '#e8c040', '#5aa86a', '#f0a0b8'];
      return {
        radius: 40,
        blocks: true,
        draw: function (pen, t) {
          var w = windAt(t);
          var dx = q[0] - spec.p[0], dz = q[2] - spec.p[2], L = Math.hypot(dx, dz);
          var yaw = Math.atan2(dx, dz);
          for (var i = 0; i < n; i++) {
            var u = (i + 0.5) / n;
            var p = [spec.p[0] + dx * u, lerp(spec.p[1], q[1], u) - Math.sin(u * Math.PI) * 0.5, spec.p[2] + dz * u];
            var gone = w.k > 0.75 && hash(i + seed + Math.floor(t / 6)) < 0.25;
            if (gone) {
              var fly = (t % 6) / 6;
              p = [p[0] + w.x * fly * 40, p[1] + Math.sin(fly * Math.PI) * 6, p[2] + w.z * fly * 40];
            }
            var f = frame(p, yaw, 1);
            // the cloth swings out to the downwind side of the line
            var side = Math.sign(Math.cos(yaw) * w.x - Math.sin(yaw) * w.z) || 1;
            var swing = side * (0.3 + w.k * 1.1) + Math.sin(t * 9 + i * 1.7) * 0.25 * (0.2 + w.k);
            var c = child(f, [0, 0, 0], 0, 0, swing);
            pen.part(c, 'box', [0, -0.8, 0], [0.08, 1.6, L / n * 0.7], COLS[(i + seed) % COLS.length]);
            if (gone) pen.part(c, 'box', [0, -0.3, 0], [0.08, 0.6, L / n * 0.9], COLS[(i + seed + 1) % COLS.length]);
          }
          pen.part(frame(spec.p, yaw, 1), 'box', [0, 0, L / 2], [0.06, 0.06, L], '#c8a878');
        }
      };
    });

    /* A windsock on a pole: it fills and swings round to stream downwind. */
    Rigs.register('typhoon_socks', function (spec) {
      return {
        radius: 30,
        blocks: true,
        draw: function (pen, t) {
          var w = windAt(t), f = frame(spec.p, 0, 1);
          pen.part(f, 'box', [0, 1.6, 0], [0.25, 3.2, 0.25], '#5a4630');
          var dir = child(f, [0, 3.0, 0], 0, w.a, 0);
          var limp = 1 - clamp(w.k * 1.4, 0, 1);
          var flap = Math.sin(t * 12) * 0.08 * w.k;
          for (var s = 0; s < 4; s++) {
            var seg = child(dir, [0, 0, 0.2 + s * 0.8], limp * (0.4 + s * 0.25) + flap * s, Math.sin(t * 7 + s) * 0.06, 0);
            var r = 0.8 - s * 0.14;
            pen.part(seg, 'box', [0, -limp * s * 0.4, 0.4], [r, r, 0.8], s % 2 ? '#f0ece0' : '#e8501a');
          }
        }
      };
    });

    /* A fishing net hung on two poles to dry, bellying out in the wind. */
    Rigs.register('typhoon_nets', function (spec) {
      var W = spec.w || 6, H = spec.h || 4, seed = spec.seed || 0;
      return {
        radius: 30,
        blocks: true,
        draw: function (pen, t) {
          var w = windAt(t), f = frame(spec.p, spec.yaw || 0, 1);
          var nx = Math.sin(spec.yaw || 0), nz = Math.cos(spec.yaw || 0);
          var belly = (w.x * nz - w.z * nx) * (0.6 + w.k * 2.2);
          for (var i = 0; i < 6; i++) {
            var u = i / 5 - 0.5;
            for (var j = 0; j < 4; j++) {
              var v = j / 3;
              var bulge = belly * Math.cos(u * Math.PI) * Math.sin(v * Math.PI * 0.9 + 0.3) + Math.sin(t * 5 + i + j + seed) * 0.15 * w.k;
              pen.part(f, 'box', [u * W, H - v * H, bulge], [W / 5 + 0.05, 0.08, 0.08], '#6a6a5a');
              pen.part(f, 'box', [u * W, H - v * H - H / 6, bulge], [0.08, H / 3, 0.08], '#6a6a5a');
            }
            pen.part(f, 'box', [u * W, H - H * 0.98, belly * 0.4], [0.3, 0.3, 0.3], '#e8c040');
          }
        }
      };
    });

    /* Shutters on a window, banging open and shut in the wind. */
    Rigs.register('typhoon_shutters', function (spec, ctx) {
      var seed = spec.seed || 0, last = 0;
      return {
        radius: 30,
        blocks: true,
        draw: function (pen, t) {
          var w = windAt(t), f = frame(spec.p, spec.yaw || 0, 1);
          [-1, 1].forEach(function (e) {
            var bang = Math.max(0, Math.sin(t * (3 + w.k * 6) + seed + e)) * (0.4 + w.k * 1.6);
            var h = child(f, [e * 1.05, 0, 0], 0, -e * bang, 0);
            pen.part(h, 'box', [-e * 0.5, 0, 0.06], [1.0, 2.0, 0.1], spec.colour || '#3a6a5a');
          });
          if (ctx && ctx.sound && w.k > 0.6 && t - last > 1.5 && hash(Math.floor(t * 2) + seed) < 0.3) {
            last = t;
            ctx.sound('typhoon_bang', spec.p, 0.5);
          }
        }
      };
    });

    /* Debris blown across the island in the gusts: leaves, a straw hat, an
       umbrella blown inside out -- and a chicken, tumbling and squawking. */
    Rigs.register('typhoon_debris', function (spec, ctx) {
      var R = spec.r || 90, seed = spec.seed || 0, squawk = 0;
      return {
        radius: R + 40,
        draw: function (pen, t, c) {
          var w = windAt(t);
          if (w.k < 0.45) return;
          var n = Math.floor(6 + w.k * 10);
          for (var i = 0; i < n; i++) {
            var u = ((t * (0.16 + hash(i + seed) * 0.1)) + hash(i * 3 + seed)) % 1;
            var side = (hash(i * 7 + seed) - 0.5) * R * 1.4;
            var x = spec.p[0] + w.x * (u - 0.5) * R * 2 + w.z * side, z = spec.p[2] + w.z * (u - 0.5) * R * 2 - w.x * side;
            var y = spec.p[1] + 2 + hash(i * 11) * 10 + Math.sin(u * TAU * 2 + i) * 2;
            var kind = i % 9;
            var f = frame([x, y, z], t * (3 + i % 4) + i, 1);
            if (kind === 0 && i === 0) {
              // the chicken
              var tumble = child(f, [0, 0, 0], t * 5, 0, t * 3);
              pen.part(tumble, 'box', [0, 0, 0], [0.9, 0.9, 1.2], '#f4f0e0');
              pen.part(tumble, 'box', [0, 0.6, 0.5], [0.5, 0.6, 0.5], '#f4f0e0');
              pen.part(tumble, 'box', [0, 0.95, 0.5], [0.15, 0.3, 0.4], '#e83a2a');
              pen.part(tumble, 'box', [0, 0.55, 0.85], [0.2, 0.15, 0.3], '#f0b030');
              pen.part(tumble, 'box', [0.55, 0.1, 0], [0.1, 0.5, 0.8], '#e8e4d8', { rz: Math.sin(t * 20) });
              pen.part(tumble, 'box', [-0.55, 0.1, 0], [0.1, 0.5, 0.8], '#e8e4d8', { rz: -Math.sin(t * 20) });
              if (ctx && ctx.sound && t - squawk > 4 && u > 0.4 && u < 0.6) { squawk = t; ctx.sound('typhoon_squawk', [x, y, z], 0.7); }
            } else if (kind === 1) {
              pen.part(child(f, [0, 0, 0], t * 2, 0, 0), 'cone', [0, 0, 0], [1.6, 0.6, 1.6], '#d8c070');
            } else if (kind === 2) {
              var um = child(f, [0, 0, 0], Math.PI, 0, t * 1.3);
              pen.part(um, 'cone', [0, 0.4, 0], [2.2, 0.9, 2.2], '#c8302a', { a: 0.9 });
              pen.part(um, 'box', [0, -0.6, 0], [0.08, 2.0, 0.08], '#3a2a1a');
            } else {
              pen.part(f, 'box', [0, 0, 0], [0.9, 0.06, 0.5], ['#4a8a3a', '#7a9a3a', '#a8903a'][i % 3], { rx: t * 7 + i });
            }
          }
        }
      };
    });

    /* The sea breaking right over the bars: a wall of white rearing up,
       curling and crashing down, over and over along the bar. */
    Rigs.register('typhoon_breakers', function (spec, ctx) {
      var W = spec.w || 40, seed = spec.seed || 0, every = spec.every || 4.5;
      return {
        radius: W + 30,
        draw: function (pen, t) {
          var w0 = water(ctx), f = frame([spec.p[0], w0, spec.p[2]], spec.yaw || 0, 1);
          for (var s = 0; s < 4; s++) {
            var ph = ((t + seed + s * 1.1) % every) / every;
            var x = (s / 3 - 0.5) * W * 0.8;
            var rise = ph < 0.5 ? Math.sin(ph / 0.5 * Math.PI * 0.5) * 6 : (1 - (ph - 0.5) / 0.5) * 6;
            var curl = ph < 0.5 ? 0 : (ph - 0.5) * 2;
            var g = child(f, [x, 0, -6 + ph * 8], curl * 1.2, 0, 0);
            pen.part(g, 'box', [0, rise / 2, 0], [W / 4, Math.max(0.2, rise), 2.2], '#d8eee8', { a: 0.75 });
            if (curl > 0) {
              for (var k = 0; k < 5; k++) {
                pen.part(f, 'sph', [x + (hash(k + s + seed) - 0.5) * W / 4, rise * 0.6 + k * 0.6, -6 + ph * 8 + 2], [3 + k, 1.6, 2.4],
                         '#ffffff', { a: 0.6 * (1 - curl) });
              }
            }
          }
          pen.part(f, 'box', [0, 0.1, 2], [W, 0.12, 4], '#f0f8f6', { a: 0.7 });
        }
      };
    });

    /* Sampans tied up along a boardwalk, pitching and rolling, tugging at
       their ropes. */
    Rigs.register('typhoon_sampans', function (spec, ctx) {
      var n = spec.n || 2, gap = spec.gap || 9, seed = spec.seed || 0;
      return {
        radius: n * gap + 20,
        blocks: true,
        draw: function (pen, t) {
          var w = windAt(t), w0 = water(ctx);
          for (var i = 0; i < n; i++) {
            var tug = w.k * 0.8;
            var p = [spec.p[0] + Math.sin(spec.yaw || 0) * i * gap + w.x * tug, w0 - 0.4 + Math.sin(t * 1.6 + i + seed) * 0.35 * (0.4 + w.k),
                     spec.p[2] + Math.cos(spec.yaw || 0) * i * gap + w.z * tug];
            var f = child(frame(p, (spec.yaw || 0) + Math.sin(t * 0.7 + i) * 0.12 * w.k, 1), [0, 0, 0],
                          Math.sin(t * 1.9 + i + seed) * 0.12 * (0.3 + w.k), 0, Math.sin(t * 1.3 + i) * 0.15 * (0.3 + w.k));
            pen.part(f, 'box', [0, 0.3, 0], [2.4, 0.8, 7.0], '#6a4a2e');
            pen.part(f, 'box', [0, 0.65, 0], [1.9, 0.12, 6.4], '#8a6a46');
            pen.part(f, 'box', [0, 0.6, 3.6], [1.4, 0.9, 1.2], '#6a4a2e', { rx: -0.3 });
            pen.part(f, 'box', [0, 1.6, -0.6], [2.0, 1.6, 2.6], '#c8b060');
            pen.part(f, 'box', [0, 2.45, -0.6], [2.2, 0.1, 2.8], '#a89040');
            pen.part(f, 'box', [0.3, 0.9, -3.2], [0.12, 0.12, 2.0], '#5a3a1a', { rx: 0.6 + Math.sin(t) * 0.1 });
          }
        }
      };
    });

    /* The shrine's great gong, hung on its frame: the wind swings it, and a
       hard gust booms it. */
    Rigs.register('typhoon_gong', function (spec, ctx) {
      var swing = 0, last = 0;
      return {
        radius: 40,
        update: function (dt, t) {
          var w = windAt(t);
          swing += (w.k - swing) * Math.min(1, dt * 2);
          if (ctx && ctx.sound && w.k > 0.7 && t - last > 3) { last = t; ctx.sound('typhoon_gong', spec.p, 0.8); }
        },
        draw: function (pen, t) {
          var w = windAt(t);
          var f = child(frame(spec.p, 0, 1), [0, 0, 0], Math.sin(t * 2.4) * swing * 0.35 * Math.sign(w.z || 1), 0, Math.sin(t * 2.1) * swing * 0.12);
          pen.part(f, 'box', [-0.9, -0.4, 0], [0.1, 0.8, 0.1], '#3a3a40', { m: 'metal' });
          pen.part(f, 'box', [0.9, -0.4, 0], [0.1, 0.8, 0.1], '#3a3a40', { m: 'metal' });
          pen.part(f, 'cyl', [0, -2.6, 0], [4.0, 0.4, 4.0], '#c8902a', { m: 'metal', rx: Math.PI / 2 });
          pen.part(f, 'cyl', [0, -2.6, 0.22], [1.4, 0.2, 1.4], '#e0b040', { m: 'metal', rx: Math.PI / 2 });
        }
      };
    });

    /* Wind chimes under the eaves: tubes swinging and clashing. */
    Rigs.register('typhoon_chimes', function (spec, ctx) {
      var seed = spec.seed || 0, last = 0;
      return {
        radius: 30,
        draw: function (pen, t) {
          var w = windAt(t), f = frame(spec.p, 0, 1);
          pen.part(f, 'cyl', [0, 0, 0], [1.0, 0.1, 1.0], '#7a5a3a');
          for (var i = 0; i < 5; i++) {
            var a = i * TAU / 5;
            var g = child(f, [Math.cos(a) * 0.4, 0, Math.sin(a) * 0.4], w.z * w.k * 0.9 + Math.sin(t * 8 + i + seed) * 0.2 * w.k, 0,
                          -w.x * w.k * 0.9 + Math.cos(t * 7 + i) * 0.2 * w.k);
            pen.part(g, 'cyl', [0, -0.6 - i * 0.08, 0], [0.12, 1.2 + i * 0.15, 0.12], '#c8c8b8', { m: 'metal' });
          }
          if (ctx && ctx.sound && w.k > 0.4 && t - last > 1.2 + hash(seed) && pen.near) { last = t; ctx.sound('typhoon_chime', spec.p, 0.4); }
        }
      };
    });

    /* The typhoon signals on the mast: shapes hoisted up the halyard as the
       storm comes on -- a cone for the warning, more once it is here. */
    Rigs.register('typhoon_signals', function (spec, ctx) {
      var up = 0;
      return {
        radius: 40,
        update: function (dt) {
          var tw = ctx && ctx.twist ? ctx.twist() : null;
          var want = tw && tw.on && tw.kind === 'typhoon' ? 3 : 1;
          up += (want - up) * Math.min(1, dt * 0.6);
        },
        draw: function (pen, t) {
          var w = windAt(t), f = frame(spec.p, 0, 1);
          for (var i = 0; i < 3; i++) {
            var show = clamp(up - i, 0, 1);
            if (show <= 0) continue;
            var y = -2 - i * 2.2 - (1 - show) * 6;
            var g = child(f, [2.8, y, 0], 0, 0, w.x * 0.15 * Math.sin(t * 3 + i));
            if (i === 1) pen.part(g, 'cyl', [0, 0, 0], [1.4, 1.4, 1.4], '#1a1a1a');
            else pen.part(g, 'cone', [0, 0, 0], [1.6, 1.6, 1.6], '#1a1a1a', { rx: i === 2 ? Math.PI : 0 });
          }
          pen.part(f, 'box', [2.8, -4, 0], [0.04, 8, 0.04], '#c8a878');
        }
      };
    });

    /* Paper lanterns on their chains, swinging. */
    Rigs.register('typhoon_lanterns', function (spec) {
      var seed = spec.seed || 0;
      return {
        radius: 30,
        draw: function (pen, t) {
          var w = windAt(t);
          var f = child(frame(spec.p, 0, 1), [0, 0, 0], w.z * w.k * 0.7 + Math.sin(t * 3 + seed) * 0.2 * (0.3 + w.k), 0,
                        -w.x * w.k * 0.7 + Math.cos(t * 2.6 + seed) * 0.2 * (0.3 + w.k));
          pen.part(f, 'box', [0, -0.3, 0], [0.08, 0.6, 0.08], '#3a3a40', { m: 'metal' });
          pen.part(f, 'sph', [0, -1.3, 0], [1.2, 1.4, 1.2], '#e83a2a', { m: 'neon', a: 0.92 });
          pen.part(f, 'box', [0, -0.6, 0], [0.7, 0.12, 0.7], '#1a1a1a');
          pen.part(f, 'box', [0, -2.0, 0], [0.7, 0.12, 0.7], '#1a1a1a');
          pen.part(f, 'box', [0, -2.4, 0], [0.12, 0.6, 0.12], '#e0b040');
        }
      };
    });

    /* Fish split and hung to dry on a rack, swinging in the wind. */
    Rigs.register('typhoon_fish', function (spec) {
      var W = spec.w || 5, seed = spec.seed || 0;
      return {
        radius: 30,
        blocks: true,
        draw: function (pen, t) {
          var w = windAt(t), f = frame(spec.p, spec.yaw || 0, 1);
          pen.part(f, 'box', [-W / 2, 1.3, 0], [0.2, 2.6, 0.2], '#5a4630');
          pen.part(f, 'box', [W / 2, 1.3, 0], [0.2, 2.6, 0.2], '#5a4630');
          pen.part(f, 'box', [0, 2.6, 0], [W, 0.12, 0.12], '#7a5a3a');
          for (var i = 0; i < 6; i++) {
            var x = -W / 2 + (i + 0.5) * W / 6;
            var g = child(f, [x, 2.5, 0], Math.sin(t * 5 + i + seed) * 0.3 * (0.2 + w.k) + w.k * 0.6, 0, 0);
            pen.part(g, 'box', [0, -0.7, 0], [0.5, 1.3, 0.12], i % 2 ? '#a8a090' : '#b8a880');
            pen.part(g, 'box', [0, -1.45, 0], [0.7, 0.3, 0.1], '#988a7a');
          }
        }
      };
    });

    /* Gulls trying to fly into the wind -- in a gust they go backwards. */
    Rigs.register('typhoon_gulls', function (spec) {
      var n = spec.n || 4, R = spec.r || 40, seed = spec.seed || 0;
      return {
        radius: R + 60,
        blocks: true,
        draw: function (pen, t) {
          var w = windAt(t);
          for (var i = 0; i < n; i++) {
            var drift = ((t * (2 + w.k * 9) + hash(i + seed) * 200) % (R * 2)) - R;
            var x = spec.p[0] + w.x * drift + w.z * (i - n / 2) * 6, z = spec.p[2] + w.z * drift - w.x * (i - n / 2) * 6;
            var p = [x, spec.p[1] + Math.sin(t * 1.3 + i) * 3, z];
            var f = frame(p, w.a + Math.PI + Math.sin(t * 2 + i) * 0.3, 1);   // facing into the wind
            var flap = Math.sin(t * 14 + i) * 0.7;
            pen.part(f, 'box', [0, 0, 0], [0.6, 0.6, 1.8], '#f4f4f0');
            pen.part(f, 'box', [0, 0.1, 1.1], [0.2, 0.2, 0.5], '#e8c040');
            [-1, 1].forEach(function (e) {
              var wf = child(f, [e * 0.3, 0.1, 0.2], 0, 0, -e * flap);
              pen.part(wf, 'box', [e * 1.3, 0, 0], [2.6, 0.08, 0.9], '#e8e8e4');
              pen.part(wf, 'box', [e * 2.4, 0, -0.1], [0.6, 0.09, 0.7], '#3a3a3a');
            });
          }
        }
      };
    });

    /* A cat sheltering under a house on the bar, peeping out; it ducks back
       in when a gust comes. */
    Rigs.register('typhoon_cat', function (spec) {
      return {
        radius: 30,
        blocks: true,
        draw: function (pen, t) {
          if (!pen.near) return;
          var w = windAt(t), out = clamp(1 - w.k * 1.6, 0, 1) * 0.9;
          var f = frame([spec.p[0], spec.p[1], spec.p[2]], spec.yaw || 0, 1);
          var g = child(f, [0, 0, out], 0, Math.sin(t * 0.8) * 0.4, 0);
          pen.part(g, 'box', [0, 0.35, 0], [0.75, 0.6, 0.65], '#e8a050');
          pen.part(g, 'box', [-0.24, 0.75, 0], [0.18, 0.3, 0.15], '#e8a050');
          pen.part(g, 'box', [0.24, 0.75, 0], [0.18, 0.3, 0.15], '#e8a050');
          pen.part(g, 'box', [-0.16, 0.42, 0.34], [0.14, 0.1, 0.04], '#c8f04a', { m: 'neon' });
          pen.part(g, 'box', [0.16, 0.42, 0.34], [0.14, 0.1, 0.04], '#c8f04a', { m: 'neon' });
        }
      };
    });

    /* The market's lucky cat on its counter, waving its paw -- the harder it
       blows, the harder it waves. */
    Rigs.register('typhoon_luckycat', function (spec) {
      return {
        radius: 30,
        blocks: true,
        draw: function (pen, t) {
          if (!pen.near) return;
          var w = windAt(t), f = frame(spec.p, spec.yaw || 0, 1);
          pen.part(f, 'box', [0, 0.45, 0], [0.9, 0.9, 0.7], '#f4f0e8');
          pen.part(f, 'box', [0, 1.2, 0], [0.8, 0.7, 0.7], '#f4f0e8');
          pen.part(f, 'box', [-0.25, 1.6, 0], [0.2, 0.25, 0.2], '#f4f0e8');
          pen.part(f, 'box', [0.25, 1.6, 0], [0.2, 0.25, 0.2], '#f4f0e8');
          pen.part(f, 'box', [0, 0.75, 0.36], [0.5, 0.1, 0.04], '#c8302a');
          pen.part(f, 'box', [0, 0.65, 0.38], [0.2, 0.2, 0.04], '#e0b040', { m: 'metal' });
          pen.part(f, 'box', [-0.18, 1.25, 0.36], [0.12, 0.05, 0.04], '#1a1a1a');
          pen.part(f, 'box', [0.18, 1.25, 0.36], [0.12, 0.05, 0.04], '#1a1a1a');
          var paw = child(f, [0.45, 1.0, 0.1], -0.6 + Math.sin(t * (3 + w.k * 12)) * 0.7, 0, 0);
          pen.part(paw, 'box', [0, 0.3, 0], [0.22, 0.6, 0.22], '#f4f0e8');
        }
      };
    });

    /* Curtains of rain sweeping across the lagoon downwind. */
    Rigs.register('typhoon_rain', function (spec) {
      var R = spec.r || 100, n = spec.n || 4, seed = spec.seed || 0;
      return {
        radius: R + 60,
        draw: function (pen, t) {
          var w = windAt(t);
          for (var i = 0; i < n; i++) {
            var u = ((t * (0.05 + w.k * 0.06) + hash(i + seed)) % 1) - 0.5;
            var side = (hash(i * 5 + seed) - 0.5) * R;
            var p = [spec.p[0] + w.x * u * R * 2 + w.z * side, spec.p[1] + 14, spec.p[2] + w.z * u * R * 2 - w.x * side];
            var f = child(frame(p, w.a + Math.PI / 2, 1), [0, 0, 0], 0, 0, 0.25 * w.k);
            pen.part(f, 'box', [0, 0, 0], [60, 30, 2], '#a8b8b4', { a: 0.12 + 0.1 * w.k });
          }
        }
      };
    });
  }

  // ================================================================ sounds
  var GA = global.GameAudio;
  if (GA && GA.register) {
    GA.register('typhoon_gong', function (vol) {
      this.tone({ type: 'sine', freq: 110, freqEnd: 104, dur: 3.2, gain: 0.12 * vol });
      this.tone({ type: 'triangle', freq: 233, freqEnd: 226, dur: 2.4, gain: 0.05 * vol });
      this.noise({ filter: 'bandpass', freq: 600, freqEnd: 300, dur: 1.4, gain: 0.08 * vol });
    });
    GA.register('typhoon_chime', function (vol) {
      [1568, 1760, 2093].forEach(function (f, i) {
        this.later(i * 70, function () { this.tone({ type: 'sine', freq: f, freqEnd: f, dur: 0.6, gain: 0.025 * vol }); });
      }, this);
    });
    GA.register('typhoon_bang', function (vol) {
      this.noise({ filter: 'lowpass', freq: 500, freqEnd: 120, dur: 0.18, gain: 0.35 * vol });
    });
    GA.register('typhoon_squawk', function (vol) {
      this.tone({ type: 'sawtooth', freq: 820, freqEnd: 1400, dur: 0.18, gain: 0.05 * vol });
      this.later(180, function () { this.tone({ type: 'sawtooth', freq: 1200, freqEnd: 700, dur: 0.25, gain: 0.05 * vol }); });
    });
  }

  // =========================================================== the arrival
  var Intro = global.AreaIntro;
  if (Intro) {
    var K = Intro.kit, VW = K.VW, VH = K.VH, HEAVY = K.HEAVY;
    var seg = K.seg, outBack = K.outBack, dot = K.dot, additive = K.additive;
    var roundRect = K.roundRect, between = K.between, wobble = K.wobble;
    var PB = global.PBIntro || {};

    var stiltHouse = function (ctx, x, y, w, h, wall, roof, t, k) {
      ctx.fillStyle = '#3a2e22';
      for (var p = 0; p < 4; p++) ctx.fillRect(x - w / 2 + 6 + p * (w - 18) / 3, y, 6, 120);
      ctx.fillStyle = wall; ctx.fillRect(x - w / 2, y - h, w, h);
      ctx.fillStyle = 'rgba(30,24,18,0.6)'; ctx.fillRect(x - w / 4 - 12, y - h * 0.7, 24, 22); ctx.fillRect(x + w / 4 - 12, y - h * 0.7, 24, 22);
      ctx.fillStyle = roof;
      ctx.beginPath(); ctx.moveTo(x - w / 2 - 14, y - h); ctx.lineTo(x + Math.sin(t * 6 + k) * 3, y - h - 46); ctx.lineTo(x + w / 2 + 14, y - h); ctx.fill();
      // a sheet of tin lifting off the roof
      ctx.save(); ctx.translate(x + w / 2, y - h - 10); ctx.rotate(-0.3 - Math.abs(Math.sin(t * 9 + k)) * 0.4);
      ctx.fillRect(-30, -4, 30, 6); ctx.restore();
    };

    Intro.register('pb_typhoon', {
      name: 'Typhoon Stilts',
      tagline: 'When it gusts, the wind takes everything in the open. Get in the lee -- and hold on to your gold.',
      accent: '#7ad8c0',
      cues: [[0.2, 'pb_twist_typhoon', 0.8], [1.6, 'pb_typhoon_warn', 0.8], [2.2, 'pb_typhoon_gust', 1.0],
             [2.5, 'typhoon_squawk', 0.8], [3.0, 'pb_typhoon_tear', 0.8], [3.4, 'typhoon_gong', 0.8], [3.7, 'pb_coins', 0.5]],
      shakes: [[2.2, 4, 1.2]],
      tagY: 650, tagAt: 4.0,
      setup: function (r) {
        var d = { rain: [], leaves: [] };
        for (var i = 0; i < 140; i++) d.rain.push([between(r, -200, VW + 200), between(r, -100, VH), between(r, 0.7, 1.3)]);
        for (var l = 0; l < 18; l++) d.leaves.push([r(), between(r, 200, 700), r()]);
        return d;
      },
      draw: function (ctx, t, d) {
        var gust = seg(t, 2.1, 2.6) * (1 - seg(t, 3.6, 4.6) * 0.6);
        // the typhoon sky: green-black, low cloud racing
        var sky = ctx.createLinearGradient(0, 0, 0, 560);
        sky.addColorStop(0, '#1e2a28'); sky.addColorStop(0.6, '#4a5e56'); sky.addColorStop(1, '#8a9e8e');
        ctx.fillStyle = sky; ctx.fillRect(0, 0, VW, VH);
        ctx.fillStyle = 'rgba(20,30,28,0.55)';
        for (var c = 0; c < 7; c++) {
          var cx = ((c * 300 + t * (120 + gust * 300)) % (VW + 600)) - 300;
          ctx.beginPath(); ctx.ellipse(cx, 120 + (c % 3) * 50, 260, 60, 0, 0, Math.PI * 2); ctx.fill();
        }
        // lightning out over the sea
        if ((t > 0.9 && t < 1.0) || (t > 3.1 && t < 3.18)) { ctx.fillStyle = 'rgba(220,240,255,0.35)'; ctx.fillRect(0, 0, VW, VH); }
        // the lagoon, whipped white
        ctx.fillStyle = '#2e5e56'; ctx.fillRect(0, 560, VW, 340);
        if (PB.waves) { PB.waves(ctx, 566, '#5a8a80', t * (1 + gust), 3, 1.4, 0.8); PB.waves(ctx, 640, '#7aa69a', t * 1.5, 2, 1.2, 0.5); }
        // the shrine on its rock, far off; the stilt houses
        ctx.fillStyle = '#4a4e46'; ctx.fillRect(1080, 470, 260, 100);
        ctx.fillStyle = '#b8302a'; ctx.fillRect(1130, 410, 160, 60);
        ctx.fillStyle = '#9a3a2a'; ctx.beginPath(); ctx.moveTo(1100, 412); ctx.lineTo(1210, 360); ctx.lineTo(1320, 412); ctx.fill();
        stiltHouse(ctx, 260, 470, 200, 110, '#c8a878', '#a8503a', t, 1);
        stiltHouse(ctx, 560, 500, 170, 96, '#a8c0b0', '#3a6a9a', t, 2);
        stiltHouse(ctx, 1500, 480, 190, 104, '#d8c098', '#4a8a5a', t, 3);
        // a palm bent double
        ctx.strokeStyle = '#6a4a28'; ctx.lineWidth = 14; ctx.lineCap = 'round';
        var bend = 0.3 + gust * 0.5 + Math.sin(t * 5) * 0.05;
        ctx.beginPath(); ctx.moveTo(880, 590); ctx.quadraticCurveTo(880 + bend * 60, 480, 880 + bend * 180, 430); ctx.stroke();
        ctx.fillStyle = '#3a7a32';
        for (var fr = 0; fr < 6; fr++) {
          ctx.save(); ctx.translate(880 + bend * 180, 430); ctx.rotate(-0.4 + bend * 0.8 + fr * 0.25 + Math.sin(t * 8 + fr) * 0.1);
          ctx.fillRect(0, -6, 110, 12); ctx.restore();
        }
        // the boardwalk in front, no rails
        ctx.fillStyle = '#8a6a46'; ctx.fillRect(0, 640, VW, 26);
        ctx.fillStyle = '#5a4630';
        for (var p = 0; p < 12; p++) ctx.fillRect(40 + p * 140, 666, 12, 240);
        // our Corsair, chest in his arms, leaning into it -- until the gust takes him
        if (PB.pirate) {
          var lift = seg(t, 2.4, 3.4);
          var px = lerp(420, 700, seg(t, 0.2, 2.2)) + lift * 260, py = 642 - Math.sin(lift * Math.PI) * 180 + lift * 120;
          ctx.save(); ctx.translate(px, py); ctx.rotate(-0.25 + lift * 2.4); ctx.translate(-px, -py);
          PB.pirate(ctx, px, py, 1.05, lift > 0 ? t * 3 : t, 0, 0, -1);
          ctx.restore();
          var cx2 = px + 40 + seg(t, 2.6, 3.6) * 520, cy2 = py - 80 - Math.sin(seg(t, 2.6, 3.6) * Math.PI) * 160;
          ctx.save(); ctx.translate(cx2, cy2); ctx.rotate(seg(t, 2.6, 3.6) * 7);
          ctx.fillStyle = '#7a4a26'; ctx.fillRect(-26, -16, 52, 32); ctx.fillStyle = '#e8b830'; ctx.fillRect(-26, -4, 52, 4);
          ctx.restore();
          if (t > 3.6) additive(ctx, function () { dot(ctx, '#fff6c8', cx2, cy2, 50 * Math.max(0, 4.3 - t), 0.7); });
        }
        // a chicken, tumbling past in the gust
        var ck = seg(t, 2.3, 3.5);
        if (ck > 0 && ck < 1) {
          ctx.save(); ctx.translate(-80 + ck * (VW + 160), 380 + Math.sin(ck * 9) * 40); ctx.rotate(ck * 14);
          ctx.fillStyle = '#f4f0e0'; ctx.beginPath(); ctx.ellipse(0, 0, 22, 17, 0, 0, Math.PI * 2); ctx.fill();
          ctx.fillStyle = '#e83a2a'; ctx.fillRect(10, -24, 8, 10);
          ctx.fillStyle = '#f0b030'; ctx.fillRect(22, -6, 10, 6);
          ctx.restore();
        }
        // leaves and the rain, driven sideways
        d.leaves.forEach(function (lf, i) {
          var u = (lf[0] + t * (0.3 + gust * 0.9)) % 1;
          ctx.save(); ctx.translate(u * (VW + 200) - 100, lf[1] + Math.sin(t * 4 + i) * 30); ctx.rotate(t * 6 + i);
          ctx.fillStyle = ['#4a8a3a', '#7a9a3a', '#a8903a'][i % 3]; ctx.fillRect(-10, -3, 20, 6); ctx.restore();
        });
        ctx.strokeStyle = 'rgba(200,220,214,0.35)'; ctx.lineWidth = 2;
        var slant = 0.35 + gust * 0.9;
        d.rain.forEach(function (rn) {
          var y = (rn[1] + t * 900 * rn[2]) % (VH + 100) - 50, x = rn[0] + y * slant * 0.6;
          ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + 30 * slant, y + 34); ctx.stroke();
        });
      },
      title: function (ctx, t, d, run) {
        // a plank sign swinging on its chains in the wind, a strip of rusty tin
        var at = 2.9;
        if (t < at) return;
        var k = outBack(seg(t, at, at + 0.45), 1.6);
        ctx.save();
        ctx.translate(800, 200);
        ctx.scale(k * 0.88, k * 0.88);
        ctx.rotate(Math.sin(t * 3.2) * 0.05 + wobble(t, at + 0.45, 0.03, 9, 5));
        ctx.strokeStyle = '#3a3a40'; ctx.lineWidth = 5;
        ctx.beginPath(); ctx.moveTo(-380, -76); ctx.lineTo(-330, -160); ctx.moveTo(380, -76); ctx.lineTo(330, -160); ctx.stroke();
        ctx.fillStyle = 'rgba(20,20,16,0.4)'; roundRect(ctx, -500, -60, 1010, 150, 10); ctx.fill();
        var g = ctx.createLinearGradient(0, -80, 0, 80);
        g.addColorStop(0, '#9a7a52'); g.addColorStop(1, '#6a4e32');
        ctx.fillStyle = g; roundRect(ctx, -510, -74, 1020, 150, 10); ctx.fill();
        ctx.strokeStyle = 'rgba(40,28,18,0.5)'; ctx.lineWidth = 3;
        for (var pl = -2; pl <= 2; pl++) { ctx.beginPath(); ctx.moveTo(-500, pl * 28); ctx.lineTo(500, pl * 28); ctx.stroke(); }
        ctx.fillStyle = '#a8503a'; ctx.fillRect(-520, -90, 1040, 20);
        ctx.fillStyle = 'rgba(60,20,10,0.5)';
        for (var r = -12; r <= 12; r++) ctx.fillRect(r * 42, -90, 6, 20);
        ctx.globalAlpha = run.alpha;
        ctx.font = 'bold 22px ' + HEAVY; ctx.textAlign = 'center'; ctx.fillStyle = '#e8dcc0';
        ctx.fillText('PLUNDER BAY', 0, -100);
        if (PB.titleText) PB.titleText(ctx, (run.info.name || 'Typhoon Stilts').toUpperCase(), 0, 4, 820, 84, '#9af0d8', '#1a3a30', 9);
        ctx.restore();
      }
    });
  }

  // ======================================================== the picture
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    var CHEST = { data: { parts: [
      { t: 'box', p: [-0.75, -0.25, 0.75], s: [1.9, 1.1, 1.3], c: '#7a4a26' },
      { t: 'box', p: [-0.75, 0.48, 0.75], s: [1.96, 0.42, 1.36], c: '#8a5a2e' },
      { t: 'box', p: [-1.35, 0.1, 0.75], s: [0.16, 1.5, 1.4], c: '#e8b830', m: 'metal' }] } };
    var bandana = function (colour) {
      return [{ t: 'sph', p: [0, 5.55, 0], s: [2.3, 1.1, 2.3], c: colour }, { t: 'box', p: [0, 5.3, -1.2], s: [0.5, 0.5, 0.4], c: colour }];
    };
    var stilts = function (k, x, z, w, d, h, wall, roof) {
      [[-1, -1], [1, -1], [-1, 1], [1, 1]].forEach(function (c) {
        k.box([x + c[0] * (w / 2 - 0.5), 0, z + c[1] * (d / 2 - 0.5)], [0.8, 6.4, 0.8], '#5a4630');
      });
      k.box([x, 3.0, z], [w, 0.5, d], '#7a5c3c');
      k.box([x, 3.25 + h / 2, z], [w, h, d], wall);
      k.box([x - w / 4, 3.25 + h * 0.55, z + d / 2 + 0.05], [1.8, 1.8, 0.1], '#2a2018');
      k.box([x, 3.25 + h + 0.5, z], [w + 1.4, 1.0, d + 1.4], roof);
      k.box([x, 3.25 + h + 1.5, z], [w * 0.6, 1.0, d + 1.0], roof);
    };
    Thumbs.registerWorld('pb_typhoon', {
      sky: { top: '#1e2a28', horizon: '#7a9084', sun: [0.3, 0.4, 0.5], clouds: 1.0, tint: '#c8d8cc' },
      camera: [[-12, 6.4, 15], [3, 5.2, 0], 50],
      build: function (parts, k) {
        k.box([0, -1.6, -40], [800, 1, 700], '#2e5e56', { m: 'glass', a: 0.9 });
        k.box([0, -2.4, -40], [800, 0.4, 700], '#1e3a36');
        // whitecaps whipped off the lagoon, downwind
        [[-20, -6], [6, -30], [-4, 18], [22, 10], [30, -14], [-30, -24], [14, 30]].forEach(function (w, i) {
          k.box([w[0], -1.05, w[1]], [5 + (i % 3) * 2, 0.1, 0.8], '#d8eee8', { r: [0, 0.1, 0] });
        });
        // the boardwalk, no rails, posts down into the water
        k.box([2, 3.0, 6], [44, 0.4, 3.4], '#8a6a46');
        [-16, -8, 0, 8, 16].forEach(function (x) { k.box([x, 0.6, 7.4], [0.6, 4.4, 0.6], '#5a4630'); });
        // the pirate leaning into the gust, his chest torn out of his hands
        k.player(0, 6, -1.57, { y: 3.2, anim: 'run', time: 0.25, holding: null, wear: bandana('#2a6ab8'), face: 'face_angry', pitch: 0.25 });
        k.box([9.0, 9.4, 4.0], [1.9, 1.2, 1.3], '#7a4a26', { r: [0.5, 0.7, 0.9] });
        k.box([9.0, 9.4, 4.0], [0.18, 1.5, 1.4], '#e8b830', { r: [0.5, 0.7, 0.9], m: 'metal' });
        k.box([7.8, 9.6, 4.0], [1.5, 0.12, 1.5], '#1a1a22', { r: [0.9, 0.3, 1.4] });
        // the stilt houses behind, rusty tin roofs, washing flogging between them
        stilts(k, -6, -10, 9, 7, 5, '#c8a878', '#a8503a');
        stilts(k, 8, -14, 9, 7, 5.4, '#a8c0b0', '#3a6a9a');
        stilts(k, 22, -11, 8, 7, 5, '#d8c098', '#4a8a5a');
        [['#c8302a', 0], ['#e8e4d8', 1], ['#2a6ab8', 2], ['#e8c040', 3], ['#f0a0b8', 4]].forEach(function (c) {
          k.box([-1 + c[1] * 1.6, 8.2, -9.2], [1.3, 0.12, 1.6], c[0], { r: [0, 0, -1.2] });
        });
        k.box([2.4, 8.8, -9.2], [7.6, 0.06, 0.06], '#c8a878');
        // a windsock streaming downwind on the middle roof, a palm bent double
        k.box([8, 12.4, -14], [0.2, 3.2, 0.2], '#5a4630');
        k.box([9.6, 13.6, -14], [3.2, 0.9, 0.9], '#e8501a');
        k.box([11.8, 13.55, -14], [1.4, 0.7, 0.7], '#f0ece0');
        k.box([32, 4.2, -2], [1.0, 9, 1.0], '#7a5a38', { r: [0, 0, -0.45] });
        [0, 1, 2, 3, 4].forEach(function (i) {
          k.box([36 + i * 0.6, 8.6 - i * 0.25, -2 + (i - 2) * 1.0], [4.4, 0.12, 0.9], '#3a7a32', { r: [0, (i - 2) * 0.35, -0.5] });
        });
        // the shrine on its rock off to the left, a chicken tumbling past
        k.box([-34, 1.5, -30], [22, 7, 22], '#5e6258');
        k.box([-34, 7, -30], [14, 4, 12], '#b8302a');
        k.box([-34, 9.8, -30], [19, 1.2, 17], '#9a3a2a');
        k.box([-34, 11.2, -30], [12, 1.2, 10], '#9a3a2a');
        k.box([16, 12.6, -1], [1.0, 0.9, 1.3], '#f4f0e0', { r: [0.8, 0.4, 1.2] });
        k.box([15.6, 13.2, -0.6], [0.2, 0.4, 0.5], '#e83a2a', { r: [0.8, 0.4, 1.2] });
        k.box([16.6, 12.4, -0.4], [0.3, 0.2, 0.3], '#f0b030', { r: [0.8, 0.4, 1.2] });
        // rain, slanting hard
        for (var i = 0; i < 26; i++) {
          var x = -20 + (i * 37 % 60), y = 4 + (i * 13 % 14), z = -8 + (i * 29 % 30) - 10;
          k.box([x, y, z], [0.06, 2.6, 0.06], '#c8d8d4', { a: 0.5, r: [0, 0, -0.6] });
        }
      }
    });
  }
})(window);
