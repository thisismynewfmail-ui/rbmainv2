/* Honeycomb Meadow (app/game/maps/events/sky_sprint/honeycomb.py): a summer
   meadow in the sky and the great beehive over it.  This script carries the
   course's moving scenery, its arrival scene and its world-page picture:

     honeycomb_beekeeper  the beekeeper at his hives: he puffs his smoker at
                          whoever comes by, and waves
     honeycomb_ladybug    a ladybug pottering about -- come close and she
                          opens her wings and flies a loop
     honeycomb_butterflies butterflies fluttering over the flowers
     honeycomb_bloom      the great bloom's petals opening and closing
     honeycomb_crawlers   bees crawling over the honeycomb wall
     honeycomb_drips      honey dripping off the comb
     honeycomb_dipper     a honey dipper turning in the vat, dribbling
     honeycomb_queen      the queen on her throne: she waggle-dances for the
                          winners
     honeycomb_bees       worker bees flying about their business
     honeycomb_bumble     a big fuzzy bumblebee, bumbling into things
     honeycomb_dragonfly  a dragonfly darting and hovering
     honeycomb_seeds      dandelion seeds drifting on the breeze
     honeycomb_pollen     pollen glittering in the air over the comb */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2;
  var HONEY = '#ffb020', WAX = '#ffe08a', AMBER = '#e8841a', INK = '#1a1a1e', WING = '#e8f4ff';

  // ================================================================= rigs
  var Rigs = global.Rigs;
  if (Rigs) {
    var frame = Rigs.frame, child = Rigs.child, hash = Rigs.hash, point = Rigs.point;
    var near = function (ctx, at, radius, dy) {
      var best = null, bd = radius;
      var list = ctx && ctx.players ? ctx.players() : [];
      for (var i = 0; i < list.length; i++) {
        var q = list[i].pos;
        if (!q) continue;
        var d = Math.hypot(q[0] - at[0], q[2] - at[2]);
        if (d < bd && Math.abs(q[1] - at[1]) < (dy || 12)) { bd = d; best = list[i]; }
      }
      return best;
    };
    var twistOn = function (ctx) {
      var tw = ctx && ctx.twist ? ctx.twist() : null;
      return !!(tw && tw.on);
    };

    /* A bee in frame f (facing +z): striped body, wings a blur. */
    var bee = function (pen, f, t, s, seed) {
      pen.part(f, 'sph', [0, 0, 0], [0.9 * s, 0.8 * s, 1.3 * s], '#ffc820');
      pen.part(f, 'box', [0, 0, -0.1 * s], [0.95 * s, 0.3 * s, 0.25 * s], INK);
      pen.part(f, 'box', [0, 0, -0.45 * s], [0.85 * s, 0.25 * s, 0.2 * s], INK);
      pen.part(f, 'sph', [0, 0.05 * s, 0.7 * s], [0.55 * s, 0.55 * s, 0.55 * s], INK);
      var flap = Math.sin(t * 60 + seed) * 0.5;
      pen.part(child(f, [0, 0.4 * s, 0], 0, 0, flap), 'box', [0.5 * s, 0, 0], [1.0 * s, 0.04, 0.5 * s], WING, { a: 0.6, m: 'glass' });
      pen.part(child(f, [0, 0.4 * s, 0], 0, 0, -flap), 'box', [-0.5 * s, 0, 0], [1.0 * s, 0.04, 0.5 * s], WING, { a: 0.6, m: 'glass' });
    };

    // --------------------------------------------------------- the meadow
    /* The beekeeper (one of the maps' mannequins: static/js/game/
       mannequin.js, through SkySprintFolk) in his veiled hat, smoker in
       hand: he works it at the hive's door, and when somebody comes by he
       turns round, gives them a puff of it and a wave. */
    Rigs.register('honeycomb_beekeeper', function (spec) {
      var puffing = 0, who = null, hive = spec.hive_p || [spec.p[0] - 2, spec.p[1] + 0.5, spec.p[2] + 4];
      var home = Math.atan2(hive[0] - spec.p[0], hive[2] - spec.p[2]), yaw = home, last = null;
      function wrap(a) { while (a > Math.PI) a -= TAU; while (a < -Math.PI) a += TAU; return a; }
      // the smoker: its can, the bellows behind it, the spout on its lid
      function smoker(pen, h, o) {
        var sq = o.squeeze || 0;
        pen.part(h, 'cyl', [0, 0.15, 0.42], [0.7, 1.0, 0.7], '#c8ccd8', { m: 'metal' });
        pen.part(h, 'cone', [0, 0.85, 0.5], [0.7, 0.5, 0.7], '#c8ccd8', { m: 'metal', rx: 0.35 });
        pen.part(h, 'cyl', [0, 1.12, 0.62], [0.2, 0.3, 0.2], '#8a8e98', { m: 'metal', rx: 0.6 });
        pen.part(child(h, [0, 0.1, -0.05], -0.12 - sq * 0.18, 0, 0), 'box', [0, 0.1, -0.22], [0.55, 0.85, 0.22], '#8a5a2a');
      }
      return {
        radius: 50,
        update: function (dt, t, c) {
          who = near(c, spec.p, 16, 10);
          puffing = Rigs.approach(puffing, who ? 1 : 0, 2, dt);
        },
        draw: function (pen, t) {
          var M = global.Mannequin, F = global.SkySprintFolk;
          if (!M || !F) return;
          var dt = last === null ? 0 : Math.min(0.1, Math.max(0, t - last));
          last = t;
          // round to whoever it is, back to the hive once they have gone
          var want = who ? Math.atan2(who.pos[0] - spec.p[0], who.pos[2] - spec.p[2]) : home;
          yaw = yaw + wrap(want - yaw) * (1 - Math.exp(-2.5 * dt));
          var f = frame(spec.p, yaw, 1);
          var pump = Math.max(0, Math.sin(t * (2.2 + puffing * 3)));
          var o = M.merge(M.idle(t, 4), { t: t, hat: F.HATS.veil, hold: smoker, squeeze: pump, tip: -0.1 });
          // the smoker at the hive's door, or held out at the visitor
          o.aimR = [-0.75 + puffing * 0.35, 0.55 + puffing * 0.95 + pump * 0.08, 1.7];
          o.nod = 0.22 * (1 - puffing);
          if (puffing > 0.3) {
            var wv = M.wave(t, 1);
            o.la = -2.65 * puffing; o.lx = wv.lx;
          } else {
            o.aimL = [0.9, 0.5, 1.3];
          }
          var fr = F.person(pen, f, o);
          if (!fr) return;
          var spout = point(fr.hand.r, [0, 1.3, 0.8]);
          for (var s = 0; s < 5; s++) {
            var u = (t * (0.4 + puffing * 0.6) + s / 5) % 1;
            var fx = Math.sin(yaw) * u * (1 + puffing * 2), fz = Math.cos(yaw) * u * (1 + puffing * 2);
            pen.part(frame([spout[0] + fx + Math.sin(t + s) * u, spout[1] + u * 4, spout[2] + fz + Math.cos(t * 0.7 + s) * u], 0, 1),
                     'sph', [0, 0, 0], [0.6 + u * 2, 0.6 + u * 2, 0.6 + u * 2], '#e8e8ec', { a: 0.4 * (1 - u), m: 'glass' });
          }
        }
      };
    });

    Rigs.register('honeycomb_ladybug', function (spec) {
      var R = spec.r || 3, fly = -9;
      return {
        radius: 40,
        update: function (dt, t, c) { if (t - fly > 6 && near(c, spec.p, 6, 6)) fly = t; },
        draw: function (pen, t) {
          var age = t - fly, up = age < 3 ? Math.sin(age / 3 * Math.PI) * 6 : 0;
          var a = t * 0.4 + (age < 3 ? age * 3 : 0);
          var p = [spec.p[0] + Math.cos(a) * R, spec.p[1] + 0.3 + up, spec.p[2] + Math.sin(a) * R];
          var f = frame(p, Math.atan2(-Math.sin(a), Math.cos(a)), 1);
          var open = age < 3 ? 0.8 : 0;
          pen.part(child(f, [0.05, 0.35, 0], 0, 0, -open), 'sph', [0.35, 0, 0], [0.75, 0.6, 1.6], '#e8302a');
          pen.part(child(f, [-0.05, 0.35, 0], 0, 0, open), 'sph', [-0.35, 0, 0], [0.75, 0.6, 1.6], '#e8302a');
          pen.part(f, 'sph', [0, 0.35, 0.85], [0.6, 0.5, 0.5], INK);
          for (var d = 0; d < 4; d++) {
            pen.part(f, 'sph', [(d % 2 ? 0.4 : -0.4), 0.68 - open * 0.2, -0.4 + Math.floor(d / 2) * 0.6], [0.22, 0.08, 0.22], INK);
          }
          if (open) {
            var flap = Math.sin(t * 50) * 0.5;
            pen.part(child(f, [0, 0.5, 0], 0, 0, flap), 'box', [0.7, 0, 0], [1.2, 0.04, 0.8], WING, { a: 0.6, m: 'glass' });
            pen.part(child(f, [0, 0.5, 0], 0, 0, -flap), 'box', [-0.7, 0, 0], [1.2, 0.04, 0.8], WING, { a: 0.6, m: 'glass' });
          }
        }
      };
    });

    Rigs.register('honeycomb_butterflies', function (spec) {
      var R = spec.r || 20, n = spec.n || 6, seed = spec.seed || 0;
      var cols = [['#ff8a2a', '#1a1a1e'], ['#5ab8ff', '#1a3a6a'], ['#ffd23a', '#7a4a1a'], ['#ff8ab8', '#ffffff']];
      return {
        radius: R + 60,
        draw: function (pen, t) {
          for (var i = 0; i < n; i++) {
            var k = i + seed * 7, a = t * (0.2 + hash(k) * 0.2) + hash(k * 2.1) * TAU;
            var p = [spec.p[0] + Math.cos(a) * R * hash(k * 3.3), spec.p[1] + Math.sin(t * 1.3 + k) * 3,
                     spec.p[2] + Math.sin(a * 1.3) * R * hash(k * 4.4)];
            var f = frame(p, a, 1.2), flap = Math.abs(Math.sin(t * 9 + k)) * 1.2, col = cols[(i + seed) % cols.length];
            pen.part(f, 'box', [0, 0, 0], [0.18, 0.18, 1.0], INK);
            for (var side = -1; side <= 1; side += 2) {
              var w = child(f, [0, 0, 0], 0, 0, side * flap);
              pen.part(w, 'box', [side * 0.6, 0, 0.2], [1.1, 0.04, 0.9], col[0]);
              pen.part(w, 'box', [side * 0.5, 0, -0.35], [0.8, 0.04, 0.6], col[0]);
              pen.part(w, 'box', [side * 0.8, 0.03, 0.3], [0.3, 0.02, 0.3], col[1]);
            }
          }
        }
      };
    });

    Rigs.register('honeycomb_bloom', function (spec) {
      var R = spec.r || 4;
      return {
        radius: 40,
        draw: function (pen, t) {
          var f = frame(spec.p, 0, 1), breathe = 0.15 + 0.1 * Math.sin(t * 1.5);
          for (var k = 0; k < 8; k++) {
            var a = k / 8 * TAU + 0.2;
            var petal = child(f, [Math.cos(a) * R * 0.9, 0.2, Math.sin(a) * R * 0.9], 0, -a + Math.PI / 2, 0);
            pen.part(child(petal, [0, 0, 0], -breathe - 0.3, 0, 0), 'box', [0, 1.2, 0], [1.8, 2.4, 0.2], '#ffb0d0');
          }
          for (var s = 0; s < 6; s++) {
            var u = (t * 0.3 + s / 6) % 1;
            pen.part(frame([spec.p[0] + Math.sin(s * 2.1) * 1.4, spec.p[1] + 0.5 + u * 5, spec.p[2] + Math.cos(s * 1.7) * 1.4], 0, 1),
                     'sph', [0, 0, 0], [0.25, 0.25, 0.25], '#ffe85a', { m: 'neon', a: 1 - u });
          }
        }
      };
    });

    // ----------------------------------------------------------- the hive
    Rigs.register('honeycomb_crawlers', function (spec) {
      var W = spec.w || 100, H = spec.h || 30, n = spec.n || 12;
      return {
        radius: W / 2 + 80,
        draw: function (pen, t) {
          for (var i = 0; i < n; i++) {
            var u = hash(i * 3.1), v = hash(i * 7.3);
            var x = spec.p[0] + (u - 0.5) * W + Math.sin(t * 0.3 + i) * 3, y = spec.p[1] + (v - 0.5) * H + Math.cos(t * 0.25 + i) * 2;
            var f = frame([x, y, spec.p[2]], Math.PI, 1);
            var g = child(f, [0, 0, 0], Math.PI / 2, 0, t * 0.5 + i);
            bee(pen, g, t, 1.3, i);
          }
        }
      };
    });

    Rigs.register('honeycomb_drips', function (spec) {
      var W = spec.w || 100, n = spec.n || 8;
      return {
        radius: W / 2 + 60,
        draw: function (pen, t) {
          for (var i = 0; i < n; i++) {
            var x = spec.p[0] + (hash(i * 4.1) - 0.5) * W, top = spec.p[1] + hash(i * 2.7) * 10;
            var u = (t * 0.2 + hash(i * 9.3)) % 1;
            var len = Math.min(1, u * 3) * 3;
            pen.part(frame([x, top - len / 2, spec.p[2]], 0, 1), 'cyl', [0, 0, 0], [0.4, len, 0.4], HONEY, { m: 'glass', a: 0.9 });
            if (u > 0.33) {
              var fall = (u - 0.33) / 0.67;
              pen.part(frame([x, top - 3 - fall * fall * 40, spec.p[2]], 0, 1), 'sph', [0, 0, 0], [0.7, 1.0, 0.7], HONEY,
                       { m: 'glass', a: 0.9 * (1 - fall) });
            }
          }
        }
      };
    });

    Rigs.register('honeycomb_dipper', function (spec) {
      return {
        radius: 40,
        draw: function (pen, t) {
          var f = child(frame(spec.p, t * 0.6, 1), [0, 0, 0], 0.35, 0, 0);
          pen.part(f, 'cyl', [0, 3.0, 0], [0.4, 5.0, 0.4], '#c8945a');
          for (var k = 0; k < 4; k++) pen.part(f, 'cyl', [0, 0.2 + k * 0.5, 0], [1.4 - k * 0.15, 0.35, 1.4 - k * 0.15], '#c8945a');
          var u = (t * 0.7) % 1;
          pen.part(frame([spec.p[0], spec.p[1] - u * 8, spec.p[2]], 0, 1), 'sph', [0, 0, 0], [0.5, 0.8, 0.5], HONEY,
                   { m: 'glass', a: 0.9 * (1 - u) });
        }
      };
    });

    Rigs.register('honeycomb_queen', function (spec) {
      var danced = -9;
      return {
        radius: 60,
        event: function (kind, msg) { if (kind === 'cp' && msg && msg.finish) danced = Rigs.clock(); },
        draw: function (pen, t, c) {
          var age = t - danced, dance = age < 4 || twistOn(c);
          var wag = dance ? Math.sin(t * 14) * 0.4 : Math.sin(t * 1.2) * 0.05;
          var f = frame(spec.p, (spec.yaw || 0) + (dance ? Math.sin(t * 2) * 0.6 : 0), 2.6);
          // her throne: a cushion of royal jelly on a wax stool
          pen.part(frame(spec.p, 0, 1), 'cyl', [0, 0.6, 0], [4.4, 1.2, 4.4], '#e8b84a');
          pen.part(frame(spec.p, 0, 1), 'cyl', [0, 1.35, 0], [4.0, 0.3, 4.0], '#c85aff', { m: 'glass' });
          var body = child(f, [0, 1.0, 0], 0, 0, wag);
          pen.part(body, 'sph', [0, 0, -0.9], [1.2, 1.1, 2.4], '#ffc820');
          for (var k = 0; k < 3; k++) pen.part(body, 'box', [0, 0, -0.5 - k * 0.6], [1.24, 0.3, 0.25], INK);
          pen.part(body, 'sph', [0, 0.1, 0.5], [1.0, 1.0, 1.0], '#c8902a');
          pen.part(body, 'sph', [0, 0.35, 1.25], [0.8, 0.8, 0.8], INK);
          pen.part(body, 'box', [-0.2, 0.5, 1.6], [0.14, 0.14, 0.06], '#ffffff');
          pen.part(body, 'box', [0.2, 0.5, 1.6], [0.14, 0.14, 0.06], '#ffffff');
          // her crown
          for (var p = 0; p < 5; p++) {
            var a = p / 5 * TAU;
            pen.part(body, 'cone', [Math.cos(a) * 0.32, 0.95, 1.25 + Math.sin(a) * 0.32], [0.18, 0.45, 0.18], '#ffd23a', { m: 'metal' });
          }
          pen.part(body, 'cyl', [0, 0.78, 1.25], [0.8, 0.12, 0.8], '#ffd23a', { m: 'metal' });
          var flap = Math.sin(t * (dance ? 40 : 6)) * 0.35;
          pen.part(child(body, [0, 0.5, 0.2], 0, 0, flap), 'box', [0.8, 0, 0], [1.5, 0.05, 0.9], WING, { a: 0.6, m: 'glass' });
          pen.part(child(body, [0, 0.5, 0.2], 0, 0, -flap), 'box', [-0.8, 0, 0], [1.5, 0.05, 0.9], WING, { a: 0.6, m: 'glass' });
          for (var side = -1; side <= 1; side += 2) {
            pen.part(child(body, [side * 0.2, 0.7, 1.4], -0.6, 0, side * 0.5), 'box', [0, 0.35, 0], [0.06, 0.7, 0.06], INK);
          }
        }
      };
    });

    // ------------------------------------------------------------ the sky
    Rigs.register('honeycomb_bees', function (spec) {
      var R = spec.r || 30, n = spec.n || 10, seed = spec.seed || 0;
      return {
        radius: R + 60,
        draw: function (pen, t, c) {
          var busy = twistOn(c) ? 2.2 : 1;
          for (var i = 0; i < n; i++) {
            var k = i + seed * 13, a = t * (0.5 + hash(k) * 0.5) * busy * (i % 2 ? 1 : -1) + hash(k * 2.7) * TAU;
            var rr = R * (0.4 + 0.6 * hash(k * 3.9));
            var p = [spec.p[0] + Math.cos(a) * rr, spec.p[1] + Math.sin(t * 2 + k) * 3 + hash(k * 5.1) * 8, spec.p[2] + Math.sin(a) * rr];
            var yaw = i % 2 ? Math.atan2(-Math.sin(a), Math.cos(a)) : Math.atan2(Math.sin(a), -Math.cos(a));
            bee(pen, frame(p, yaw, 1), t, 1.2, k);
          }
        }
      };
    });

    Rigs.register('honeycomb_bumble', function (spec) {
      var R = spec.r || 12;
      return {
        radius: R + 60,
        draw: function (pen, t) {
          // he bumbles: a wobbly figure of eight, bumping and bouncing
          var a = t * 0.4, bump = Math.abs(Math.sin(t * 1.3)) < 0.05 ? 0.6 : 0;
          var p = [spec.p[0] + Math.sin(a) * R, spec.p[1] + Math.sin(t * 3) * 1.2 + bump, spec.p[2] + Math.sin(a * 2) * R * 0.5];
          var f = frame(p, Math.atan2(Math.cos(a) * R, Math.cos(a * 2) * R), 2.2);
          var g = child(f, [0, 0, 0], Math.sin(t * 4) * 0.2, 0, Math.sin(t * 3) * 0.3);
          bee(pen, g, t, 1.4, 0);
          for (var k = 0; k < 8; k++) {
            var fa = k / 8 * TAU;
            pen.part(g, 'sph', [Math.cos(fa) * 0.55, Math.sin(fa) * 0.5, -0.3], [0.4, 0.4, 0.4], k % 2 ? '#ffc820' : '#1a1a1e');
          }
        }
      };
    });

    Rigs.register('honeycomb_dragonfly', function (spec) {
      var R = spec.r || 20;
      return {
        radius: R + 60,
        draw: function (pen, t) {
          // dart, hover, dart: it jumps between points and holds still
          var step = Math.floor(t / 2.2), u = Math.min(1, (t % 2.2) / 0.35);
          var a0 = hash(step) * TAU, a1 = hash(step + 1) * TAU;
          var p0 = [Math.cos(a0) * R, hash(step * 3.1) * 10, Math.sin(a0) * R], p1 = [Math.cos(a1) * R, hash((step + 1) * 3.1) * 10, Math.sin(a1) * R];
          var p = [spec.p[0] + p0[0] + (p1[0] - p0[0]) * u, spec.p[1] + p0[1] + (p1[1] - p0[1]) * u + Math.sin(t * 4) * 0.2,
                   spec.p[2] + p0[2] + (p1[2] - p0[2]) * u];
          var f = frame(p, Math.atan2(p1[0] - p0[0], p1[2] - p0[2]), 1.5);
          pen.part(f, 'box', [0, 0, -1.0], [0.2, 0.2, 2.4], '#3ac8a8', { m: 'metal' });
          pen.part(f, 'sph', [0, 0, 0.4], [0.6, 0.5, 0.8], '#2a8a7a', { m: 'metal' });
          pen.part(f, 'sph', [-0.25, 0.1, 0.8], [0.35, 0.35, 0.35], '#3ad8ff', { m: 'glass' });
          pen.part(f, 'sph', [0.25, 0.1, 0.8], [0.35, 0.35, 0.35], '#3ad8ff', { m: 'glass' });
          var flap = Math.sin(t * 70) * 0.3;
          for (var w = 0; w < 2; w++) {
            for (var side = -1; side <= 1; side += 2) {
              pen.part(child(f, [0, 0.2, 0.3 - w * 0.6], 0, 0, side * flap), 'box', [side * 1.2, 0, 0], [2.4, 0.03, 0.5], WING,
                       { a: 0.5, m: 'glass' });
            }
          }
        }
      };
    });

    Rigs.register('honeycomb_seeds', function (spec) {
      var W = spec.w || 200, D = spec.d || 120, n = spec.n || 30;
      return {
        radius: Math.max(W, D) + 60,
        draw: function (pen, t) {
          for (var i = 0; i < n; i++) {
            var u = (t * 0.02 * (0.7 + hash(i) * 0.6) + hash(i * 3.3)) % 1;
            var p = [spec.p[0] + (u - 0.5) * W, spec.p[1] + Math.sin(t * 0.4 + i) * 6 + hash(i * 5.5) * 30,
                     spec.p[2] + (hash(i * 7.7) - 0.5) * D + Math.sin(t * 0.3 + i) * 4];
            var f = frame(p, t * 0.5 + i, 1);
            pen.part(f, 'box', [0, -0.5, 0], [0.06, 1.0, 0.06], '#f4f0e0');
            for (var k = 0; k < 6; k++) {
              var a = k / 6 * TAU;
              pen.part(f, 'box', [Math.cos(a) * 0.4, 0.1, Math.sin(a) * 0.4], [0.8, 0.04, 0.04], '#ffffff', { ry: -a, a: 0.8 });
            }
          }
        }
      };
    });

    Rigs.register('honeycomb_pollen', function (spec) {
      var R = spec.r || 16, n = spec.n || 20;
      return {
        radius: R + 60,
        draw: function (pen, t) {
          for (var i = 0; i < n; i++) {
            var tw = Math.sin(t * 2 + i * 1.7);
            if (tw < 0.3) continue;
            var a = hash(i * 2.2) * TAU + t * 0.1, rr = R * hash(i * 3.7);
            var p = [spec.p[0] + Math.cos(a) * rr, spec.p[1] + hash(i * 4.9) * 12 + Math.sin(t + i) * 0.6, spec.p[2] + Math.sin(a) * rr];
            pen.part(frame(p, t + i, 1), 'box', [0, 0, 0], [0.25 * tw, 0.25 * tw, 0.25 * tw], '#ffe85a', { m: 'neon', a: tw });
          }
        }
      };
    });
  }

  // =============================================================== sounds
  var GA = global.GameAudio;
  if (GA && GA.register) {
    GA.register('ss_honeycomb_buzz', function (vol) {
      this.tone({ type: 'sawtooth', freq: 210, freqEnd: 240, dur: 0.8, gain: 0.05 * vol });
      this.tone({ type: 'square', freq: 105, freqEnd: 118, dur: 0.8, gain: 0.03 * vol });
    });
    GA.register('ss_honeycomb_boing', function (vol) {
      this.tone({ type: 'sine', freq: 220, freqEnd: 660, dur: 0.35, gain: 0.12 * vol });
      this.tone({ type: 'triangle', freq: 440, freqEnd: 1320, dur: 0.25, gain: 0.05 * vol });
    });
    GA.register('ss_honeycomb_glug', function (vol) {
      [0, 140, 300].forEach(function (ms, i) {
        this.later(ms, function () { this.tone({ type: 'sine', freq: 180 - i * 30, freqEnd: 90, dur: 0.18, gain: 0.12 * vol }); });
      }, this);
    });
  }

  // ======================================================= arrival scene
  var Intro = global.AreaIntro;
  if (Intro) {
    var K = Intro.kit, VW = K.VW, VH = K.VH, HEAVY = K.HEAVY;
    var seg = K.seg, lerp = K.lerp, outBack = K.outBack, between = K.between;
    var additive = K.additive, dot = K.dot, roundRect = K.roundRect, wobble = K.wobble;
    var SSI = global.SkySprintScenes || {};
    var racer = SSI.racer || function (ctx, x, y, s) {
      ctx.fillStyle = '#f5cd30'; ctx.fillRect(x - 10 * s, y - 100 * s, 20 * s, 20 * s);
      ctx.fillStyle = '#c4281c'; ctx.fillRect(x - 14 * s, y - 80 * s, 28 * s, 40 * s);
      ctx.fillStyle = '#0d69ac'; ctx.fillRect(x - 12 * s, y - 40 * s, 24 * s, 40 * s);
    };
    var titleText = SSI.titleText || function (ctx, text, x, y, max, size0, fill) {
      ctx.font = 'bold ' + (size0 || 90) + 'px ' + HEAVY; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.fillStyle = fill; ctx.fillText(text, x, y); ctx.textAlign = 'left';
    };
    var hexPath = function (ctx, x, y, r) {
      ctx.beginPath();
      for (var k = 0; k < 6; k++) {
        var a = k / 6 * Math.PI * 2;
        if (k === 0) ctx.moveTo(x + Math.cos(a) * r, y + Math.sin(a) * r); else ctx.lineTo(x + Math.cos(a) * r, y + Math.sin(a) * r);
      }
      ctx.closePath();
    };
    var beeGlyph = function (ctx, x, y, s, t) {
      ctx.fillStyle = '#ffc820'; ctx.beginPath(); ctx.ellipse(x, y, 16 * s, 11 * s, 0, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = '#1a1a1e'; ctx.fillRect(x - 4 * s, y - 11 * s, 5 * s, 22 * s); ctx.fillRect(x + 6 * s, y - 10 * s, 4 * s, 20 * s);
      ctx.fillStyle = 'rgba(232,244,255,0.7)';
      var w = Math.sin(t * 40) * 6 * s;
      ctx.beginPath(); ctx.ellipse(x - 2 * s, y - 14 * s - w, 8 * s, 5 * s, -0.4, 0, Math.PI * 2); ctx.fill();
    };

    Intro.register('ss_honeycomb', {
      name: 'Honeycomb Meadow',
      tagline: 'Bounce the bloom, stand on the called cell, wade the honey -- and catch a bee to the top.',
      accent: '#ffb020',
      cues: [[0.3, 'ss_honeycomb_buzz', 0.6], [1.1, 'ss_honeycomb_boing', 0.8], [2.0, 'ss_honeycomb_buzz', 0.7],
             [2.8, 'ss_honeycomb_glug', 0.6], [3.8, 'ss_twist_swarm', 0.3]],
      shakes: [], tagY: 640, tagAt: 3.3,
      setup: function (r) {
        var d = { bees: [], clouds: [] };
        for (var b = 0; b < 16; b++) d.bees.push([between(r, 0, VW), between(r, 150, 650), between(r, 0.6, 1.3), between(r, 0, 6)]);
        for (var c = 0; c < 10; c++) d.clouds.push([between(r, -200, VW + 200), between(r, 60, 240), between(r, 0.8, 1.6)]);
        return d;
      },
      draw: function (ctx, t, d) {
        var sky = ctx.createLinearGradient(0, 0, 0, VH);
        sky.addColorStop(0, '#2a8ae8'); sky.addColorStop(1, '#d8f4ff');
        ctx.fillStyle = sky; ctx.fillRect(0, 0, VW, VH);
        additive(ctx, function () { dot(ctx, '#fff6c8', 1380, 140, 260, 0.6); });
        d.clouds.forEach(function (c) {
          var x = ((c[0] + t * 20 * c[2]) % (VW + 400)) - 200;
          ctx.fillStyle = '#ffffff';
          ctx.beginPath(); ctx.arc(x, c[1], 50 * c[2], 0, Math.PI * 2); ctx.arc(x + 60 * c[2], c[1] + 8, 40 * c[2], 0, Math.PI * 2);
          ctx.arc(x - 56 * c[2], c[1] + 10, 38 * c[2], 0, Math.PI * 2); ctx.fill();
        });
        // the hive: a wall of honeycomb, cells of honey glinting
        for (var i = 0; i < 12; i++) {
          for (var j = 0; j < 7; j++) {
            var hx = 860 + i * 54, hy = 220 + j * 62 + (i % 2) * 31;
            hexPath(ctx, hx, hy, 34);
            ctx.fillStyle = (i * 7 + j * 3) % 5 === 0 ? '#ffb020' : ((i + j) % 3 === 0 ? '#ffe08a' : '#f4c040'); ctx.fill();
            ctx.strokeStyle = '#c8841a'; ctx.lineWidth = 4; ctx.stroke();
          }
        }
        // honey dripping off it
        for (var k = 0; k < 6; k++) {
          // each drip hangs off the bottom of a low cell, swells, and lets a drop go
          var dx = 860 + (1 + k * 2) * 54, top = 220 + 6 * 62 + 31 + 26;
          var u = (t * 0.45 + k * 0.23) % 1, grow = Math.min(u / 0.7, 1), fall = u > 0.7 ? (u - 0.7) / 0.3 : -1;
          var len = fall < 0 ? 8 + grow * 40 : 8 + (1 - fall) * 10, bulb = fall < 0 ? 5 + grow * 5 : 5;
          ctx.fillStyle = '#ffb020';
          ctx.beginPath(); ctx.moveTo(dx - 11, top - 4); ctx.lineTo(dx + 11, top - 4);
          ctx.lineTo(dx + bulb * 0.5, top + len); ctx.lineTo(dx - bulb * 0.5, top + len); ctx.closePath(); ctx.fill();
          ctx.beginPath(); ctx.arc(dx, top + len, bulb, 0, Math.PI * 2); ctx.fill();
          ctx.fillStyle = 'rgba(255,250,220,0.8)';
          ctx.beginPath(); ctx.arc(dx - bulb * 0.35, top + len - bulb * 0.3, bulb * 0.3, 0, Math.PI * 2); ctx.fill();
          if (fall >= 0) {
            ctx.globalAlpha = 1 - fall * 0.6;
            ctx.fillStyle = '#ffb020';
            ctx.beginPath(); ctx.ellipse(dx, top + 48 + fall * fall * 200, 8, 10, 0, 0, Math.PI * 2); ctx.fill();
            ctx.globalAlpha = 1;
          }
        }
        // the meadow: grass and giant flowers, a racer bounced off the bloom
        ctx.fillStyle = '#7ac84a'; ctx.fillRect(0, 760, 760, 140);
        [[120, 700, '#ffffff'], [300, 660, '#ff8ab8'], [520, 690, '#ffe83a']].forEach(function (fl, i) {
          ctx.fillStyle = '#4a9a3a'; ctx.fillRect(fl[0] - 6, fl[1], 12, 760 - fl[1]);
          for (var p = 0; p < 10; p++) {
            var a = p / 10 * Math.PI * 2 + t * 0.3;
            ctx.fillStyle = fl[2]; ctx.beginPath(); ctx.ellipse(fl[0] + Math.cos(a) * 40, fl[1] + Math.sin(a) * 14, 26, 12, a, 0, Math.PI * 2); ctx.fill();
          }
          ctx.fillStyle = '#ffd23a'; ctx.beginPath(); ctx.ellipse(fl[0], fl[1], 24, 10, 0, 0, Math.PI * 2); ctx.fill();
        });
        var bu = seg(t, 0.9, 2.2);
        if (bu > 0 && bu < 1) racer(ctx, lerp(300, 760, bu), 640 - Math.sin(bu * Math.PI) * 360, 0.7, t, 0, true);
        else if (bu >= 1) racer(ctx, 760 + (t - 2.2) * 40, 640, 0.7, t, 0, false);
        else racer(ctx, 300, 650, 0.7, t, 0, false);
        // the bee taxi carrying a racer up to the top
        var tu = seg(t, 1.8, 3.8);
        var tx = lerp(700, 1300, tu), ty = lerp(560, 160, tu) - Math.sin(tu * Math.PI) * 60;
        ctx.strokeStyle = '#1a1a1e'; ctx.lineWidth = 3;
        ctx.beginPath(); ctx.moveTo(tx, ty); ctx.lineTo(tx - 30, ty + 70); ctx.moveTo(tx, ty); ctx.lineTo(tx + 30, ty + 70); ctx.stroke();
        ctx.fillStyle = '#c8902a'; roundRect(ctx, tx - 40, ty + 70, 80, 24, 6); ctx.fill();
        racer(ctx, tx, ty + 70, 0.55, t, 0, false);
        beeGlyph(ctx, tx, ty - 10, 3, t);
        d.bees.forEach(function (b) {
          var x = (b[0] + Math.sin(t * b[2] + b[3]) * 120 + t * 30) % VW, y = b[1] + Math.cos(t * 2 * b[2] + b[3]) * 40;
          beeGlyph(ctx, x, y, b[2], t + b[3]);
        });
      },
      title: function (ctx, t, d, run) {
        // a wooden sign, honey dripping off its edge
        var at = 1.1, k = outBack(seg(t, at, at + 0.5), 1.3);
        ctx.save();
        ctx.translate(560, 190 - (1 - k) * 420);
        ctx.rotate(-0.03 + wobble(t, at + 0.5, 0.03, 6, 2.0));
        ctx.globalAlpha = run.alpha;
        ctx.fillStyle = '#8a5a2a'; roundRect(ctx, -500, -100, 1000, 200, 24); ctx.fill();
        ctx.fillStyle = '#a8723a'; roundRect(ctx, -482, -84, 964, 168, 18); ctx.fill();
        ctx.fillStyle = '#ffb020';
        ctx.beginPath(); ctx.moveTo(-500, -100); ctx.lineTo(500, -100); ctx.lineTo(500, -70);
        for (var p = 0; p < 12; p++) {
          var px = 500 - (p + 0.5) * 1000 / 12, len = 20 + ((p * 37) % 50) + Math.sin(t * 2 + p) * 6;
          ctx.lineTo(px + 30, -70); ctx.lineTo(px + 10, -70 + len); ctx.arc(px, -70 + len, 10, 0, Math.PI); ctx.lineTo(px - 30, -70);
        }
        ctx.lineTo(-500, -70); ctx.fill();
        ctx.font = 'bold 26px ' + HEAVY; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.fillStyle = '#fff4c8'; ctx.fillText('SKY SPRINT', 0, -40);
        titleText(ctx, (run.info.name || 'Honeycomb Meadow').toUpperCase(), 0, 26, 900, 96, '#ffd23a', '#5a2a0a', 10);
        ctx.restore();
      }
    });
  }

  // ================================================== world-page picture
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    var H = Math.PI / 2;
    var GLOVE = { data: { parts: [
      { t: 'cyl', p: [0, 0, -0.37], s: [1.22, 0.5, 1.22], c: '#f4f1ea', r: [H, 0, 0] },
      { t: 'torus', p: [0, 0, -0.66], s: [1.2, 0.22, 1.2], c: '#2a6fd6', r: [H, 0, 0] },
      { t: 'sph', p: [0, 0.06, 0.42], s: [1.48, 1.34, 1.48], c: '#e5352c', m: 'glass' },
      { t: 'sph', p: [0, 0.18, 0.9], s: [1.22, 0.9, 0.66], c: '#e5352c', m: 'glass' }] } };
    var cap = function (colour) {
      return [{ t: 'cyl', p: [0, 6.0, 0], s: [2.1, 0.5, 2.1], c: colour },
              { t: 'sph', p: [0, 6.25, 0], s: [1.9, 0.6, 1.9], c: colour },
              { t: 'box', p: [0, 5.8, 1.2], s: [1.7, 0.12, 0.9], c: colour }];
    };
    var who = function (k, x, z, yaw, team, o) {
      o = o || {};
      k.player(x, z, yaw, { y: o.y || 0, anim: o.anim || 'run', time: o.time === undefined ? 0.3 : o.time,
                            holding: GLOVE, wear: cap(team === 'blue' ? '#3a8ae8' : '#e8463a') });
    };
    Thumbs.registerWorld('ss_honeycomb', {
      sky: { top: '#2a8ae8', horizon: '#d8f4ff', sun: [0.5, 0.8, 0.3], clouds: 0.7, tint: '#fffae8' },
      camera: [[34, 22, 44], [-2, 6, -8], 54],
      build: function (parts, k) {
        for (var i = 0; i < 30; i++) {
          var a = Math.sin(i * 12.9898) * 43758.5453, f = a - Math.floor(a);
          var b2 = Math.sin(i * 78.233) * 12345.678, g = b2 - Math.floor(b2);
          k.shape('sph', [(f - 0.5) * 260, -18 + (i % 3), (g - 0.5) * 160 - 20], [24, 7, 18], i % 2 ? '#ffffff' : '#f0f6ff');
        }
        // the comb floor: hexagonal cells in four colours
        var cols = ['#ffb020', '#ff6a2a', '#ffe85a', '#a85ad8'];
        for (var ci = 0; ci < 5; ci++) {
          for (var cj = 0; cj < 4; cj++) {
            var cx = -14 + ci * 5.4, cz = -12 + cj * 6.2 + (ci % 2) * 3.1;
            k.shape('hexprism', [cx, -0.6, cz], [7.0, 1.2, 6.0], cols[(ci * 3 + cj * 2) % 4], { st: 1 });
          }
        }
        // the hive wall behind, honeycomb cells
        for (var hi = 0; hi < 10; hi++) {
          for (var hj = 0; hj < 5; hj++) {
            k.shape('hexprism', [-26 + hi * 6, 6 + hj * 6.9 + (hi % 2) * 3.45, -26], [7.6, 3, 6.6], (hi + hj) % 3 ? '#f4c040' : '#ffb020',
                    { r: [H, 0, 0] });
          }
        }
        // a giant flower and the bee taxi
        k.shape('cyl', [24, 2, 10], [8, 1.2, 8], '#ff8ab8', { st: 1 });
        k.shape('cyl', [24, 2.7, 10], [3.6, 0.2, 3.6], '#ffe85a');
        k.shape('cyl', [24, -6, 10], [0.9, 15, 0.9], '#4a9a3a');
        k.shape('sph', [18, 18, -6], [3.6, 3.2, 5.0], '#ffc820');
        k.box([18, 18, -6], [3.7, 1.2, 1.0], '#1a1a1e');
        k.box([18, 12.6, -6], [5, 0.8, 5], '#c8902a');
        who(k, 18, -6, 0.4, 'blue', { y: 13, anim: 'idle', time: 0.2 });
        who(k, -2, -2, 2.6, 'red', { y: 0, anim: 'run', time: 0.3 });
        who(k, 24, 10, -2.0, 'red', { y: 2.6, anim: 'jump', time: 0.5 });
        for (var bq = 0; bq < 6; bq++) {
          k.shape('sph', [-10 + bq * 6, 14 + (bq % 3) * 3, 4 - bq * 2], [1.0, 0.9, 1.4], '#ffc820');
        }
      }
    });
  }
})(window);
