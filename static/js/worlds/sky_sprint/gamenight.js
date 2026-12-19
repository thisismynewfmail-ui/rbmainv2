/* Game Night (app/game/maps/events/sky_sprint/gamenight.py): a games table
   spread across an evening sky.  This script carries the course's moving
   scenery, its arrival scene and its world-page picture:

     gamenight_dominoes  a line of dominoes standing ready: every so often
                         the first one tips and the rest go down after it,
                         clack-clack-clack, then they stand themselves up
     gamenight_snake     a snake printed on the snakes and ladders board,
                         slithering in its print: while its ladder square is
                         a snake it rears up out of the board and hisses
     gamenight_dice      giant dice -- tumbling through the sky, or sitting
                         on a table and now and then rolling a new number
     gamenight_timer     a sand timer running out, turning itself over
     gamenight_cards     playing cards blowing about in a whirl
     gamenight_chips     the top chip of a stack flipped up and caught
     gamenight_knight    a knight that hops in place, restless -- and hops
                         all the more when a racer comes near (it neighs)
     gamenight_king      the black king: when the race is won he topples
                         over -- checkmate -- and gets back up after
     gamenight_meeple    wooden meeples cheering racers past
     gamenight_marbles   marbles rolling round a star board
     gamenight_letters   letter tiles spelling the night's words -- and
                         HI! to whoever comes close; GG when somebody wins
     gamenight_clock     a chess clock, its buttons slapped turn and turn
                         about; in the dice roll its flag falls
     gamenight_trophy    the trophy turning at the finish, flashing for
                         each finisher
     gamenight_stars     the first stars and the moon coming out
     gamenight_jenga     a block being eased out of a tower and pushed back */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2;
  var IVORY = '#f4ecd8', EBONY = '#2e2630', WALNUT = '#6a3a1a', GOLD = '#e8b830', INK = '#1a1a1e', CARD = '#fbf8f0';

  var PIPS = { 1: [[0, 0]], 2: [[-1, -1], [1, 1]], 3: [[-1, -1], [0, 0], [1, 1]], 4: [[-1, -1], [-1, 1], [1, -1], [1, 1]],
               5: [[-1, -1], [-1, 1], [0, 0], [1, -1], [1, 1]], 6: [[-1, -1], [-1, 0], [-1, 1], [1, -1], [1, 0], [1, 1]] };
  var FONT = {
    A: ['.###.', '#...#', '#####', '#...#', '#...#'], C: ['.####', '#....', '#....', '#....', '.####'],
    D: ['####.', '#...#', '#...#', '#...#', '####.'], E: ['#####', '#....', '####.', '#....', '#####'],
    G: ['.####', '#....', '#..##', '#...#', '.###.'], H: ['#...#', '#...#', '#####', '#...#', '#...#'],
    I: ['#####', '..#..', '..#..', '..#..', '#####'], L: ['#....', '#....', '#....', '#....', '#####'],
    M: ['#...#', '##.##', '#.#.#', '#...#', '#...#'], N: ['#...#', '##..#', '#.#.#', '#..##', '#...#'],
    O: ['.###.', '#...#', '#...#', '#...#', '.###.'], P: ['####.', '#...#', '####.', '#....', '#....'],
    R: ['####.', '#...#', '####.', '#..#.', '#...#'], T: ['#####', '..#..', '..#..', '..#..', '..#..'],
    W: ['#...#', '#...#', '#.#.#', '##.##', '#...#'], Y: ['#...#', '.#.#.', '..#..', '..#..', '..#..'],
    '!': ['..#..', '..#..', '..#..', '.....', '..#..']
  };
  var SCORE = { A: 1, C: 3, D: 2, E: 1, G: 2, H: 4, I: 1, L: 1, M: 3, N: 1, O: 1, P: 3, R: 1, T: 1, W: 4, Y: 4, '!': 0 };

  // ================================================================= rigs
  var Rigs = global.Rigs;
  if (Rigs) {
    var frame = Rigs.frame, child = Rigs.child, hash = Rigs.hash;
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
    var clocks = function (ctx) {
      return (ctx && ctx.clocks ? ctx.clocks() : null) || { ht: Rigs.clock(), hc: Rigs.clock(), lc: Rigs.clock(), bt: Rigs.clock() };
    };
    var extra = function (ctx) { return (ctx && ctx.extra ? ctx.extra() : null) || {}; };
    var SS = function () { return global.SkySprintScenes || {}; };

    /* A die in frame f, ``s`` across: white, a face of pips on every side. */
    var die = function (pen, f, s) {
      pen.part(f, 'box', [0, 0, 0], [s, s, s], CARD);
      var h = s * 0.505, k = s * 0.27;
      var faces = [[1, [0, 1, 0]], [6, [0, -1, 0]], [2, [1, 0, 0]], [5, [-1, 0, 0]], [3, [0, 0, 1]], [4, [0, 0, -1]]];
      faces.forEach(function (fc) {
        var n = fc[1];
        PIPS[fc[0]].forEach(function (pp) {
          var at = n[1] ? [pp[0] * k, n[1] * h, pp[1] * k] : (n[0] ? [n[0] * h, pp[0] * k, pp[1] * k] : [pp[0] * k, pp[1] * k, n[2] * h]);
          pen.part(f, 'cyl', at, [s * 0.17, 0.04, s * 0.17], fc[0] === 1 ? '#e8302a' : INK,
                   n[0] ? { rz: Math.PI / 2 } : (n[2] ? { rx: Math.PI / 2 } : null));
        });
      });
    };

    // ------------------------------------------------------- the dominoes
    Rigs.register('gamenight_dominoes', function (spec) {
      var n = spec.n || 10, sp = spec.sp || 2.2, h = spec.h || 4.6, P = 15, seed = spec.seed || 0, lastClack = -1;
      var tilt = function (k, u) {
        // u: seconds into the cycle; the wave runs from the first domino
        var start = 1.0 + k * 0.17, back = 11.0 + (n - k) * 0.06;
        var lie = k === n - 1 ? Math.PI / 2 - 0.04 : Math.min(1.25, Math.asin(Math.min(0.99, sp / h)) + 0.75);
        if (u < start) return 0;
        if (u < start + 0.28) return lie * Math.pow((u - start) / 0.28, 2);
        if (u < back) return lie;
        if (u < back + 0.5) return lie * (1 - (u - back) / 0.5);
        return 0;
      };
      return {
        radius: 70,
        update: function (dt, t, c) {
          var u = (t + seed * 3.1) % P, k = Math.floor((u - 1.0) / 0.17);
          if (k >= 0 && k < n && k !== lastClack && u < 1.0 + n * 0.17) {
            lastClack = k;
            if (k % 2 === 0 && near(c, spec.p, 40, 30) && c.sound) c.sound('ss_gamenight_clack', spec.p, 0.35);
          }
          if (u > 1.0 + n * 0.17) lastClack = -1;
        },
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw || 0, 1), u = (t + seed * 3.1) % P;
          for (var k = 0; k < n; k++) {
            var hinge = child(f, [0, 0, k * sp + 0.25], tilt(k, u), 0, 0);
            pen.part(hinge, 'box', [0, h / 2, -0.25], [h * 0.5, h, 0.5], k % 3 ? IVORY : '#efe6cc');
            pen.part(hinge, 'box', [0, h / 2, -0.52], [h * 0.4, 0.08, 0.04], INK);
            for (var pp = 0; pp < (k % 6) + 1; pp++) {
              var q = PIPS[(k % 6) + 1][pp];
              pen.part(hinge, 'cyl', [q[0] * h * 0.12, h * 0.75 + q[1] * h * 0.1, -0.52], [0.36, 0.04, 0.36], INK, { rx: Math.PI / 2 });
            }
          }
        }
      };
    });

    // -------------------------------------------------- snakes and ladders
    Rigs.register('gamenight_snake', function (spec) {
      var H = spec.head_p || spec.p, T = spec.tail_p || spec.p, wig = spec.wig || 3, w = spec.w || 1.4, rear = 0, hissed = 0;
      var dx = H[0] - T[0], dz = H[2] - T[2], L = Math.hypot(dx, dz) || 1, ux = dx / L, uz = dz / L, nx = -uz, nz = ux;
      var N = 56;
      var lying = function (c) {
        if (spec.pid === undefined || spec.pid < 0) return false;
        var pts = extra(c).portals || [], fn = SS().phaseOf;
        for (var i = 0; i < pts.length; i++) {
          var pt = pts[i];
          if (pt.id === spec.pid && pt.alt && fn) return fn(clocks(c).bt, pt.period, pt.ph || 0) >= (pt.on === undefined ? 0.5 : pt.on);
        }
        return false;
      };
      var at = function (u, t) {
        var amp = 2.2 * Math.sin(Math.PI * u) + 0.3, wav = Math.sin(u * Math.PI * wig - t * 1.6) * amp;
        return [T[0] + dx * u + nx * wav, T[2] + dz * u + nz * wav];
      };
      return {
        radius: 70,
        update: function (dt, t, c) {
          var want = lying(c) ? 1 : 0;
          rear = Rigs.approach(rear, want, 2.5, dt);
          if (want && !hissed && near(c, H, 24, 8) && c.sound) { c.sound('ss_gamenight_hiss', H, 0.5); hissed = 1; }
          if (!want) hissed = 0;
        },
        draw: function (pen, t) {
          var y = spec.p[1];
          for (var k = 0; k < N; k++) {
            var u = k / (N - 1), q = at(u, t), wid = w * (0.55 + 0.6 * u);
            var lift = rear * Math.max(0, (u - 0.8) / 0.2) * 3.0;
            pen.part(frame([q[0], y + 0.1 + lift, q[1]], 0, 1), 'cyl', [0, 0, 0], [wid, 0.14 + lift * 0.1, wid],
                     k % 6 < 2 ? spec.band || '#ffd23a' : spec.col || '#3aa84a');
          }
          // the head: wide, two eyes, a forked tongue flicking out
          var hq = at(1, t), bq = at(0.96, t), hy = y + 0.15 + rear * 3.4;
          var yaw = Math.atan2(hq[0] - bq[0], hq[1] - bq[1]);
          var f = frame([hq[0], hy, hq[1]], yaw, 1), g = child(f, [0, 0, 0], -rear * 0.5, 0, 0);
          pen.part(g, 'sph', [0, 0, w * 0.4], [w * 1.7, 0.5 + rear * 0.6, w * 2.3], spec.col || '#3aa84a');
          for (var e = -1; e <= 1; e += 2) {
            pen.part(g, 'sph', [e * w * 0.45, 0.25 + rear * 0.25, w * 0.9], [0.55, 0.55, 0.55], '#ffffff');
            pen.part(g, 'sph', [e * w * 0.47, 0.32 + rear * 0.3, w * 1.05], [0.28, 0.32, 0.2], rear > 0.5 ? '#ff2a1a' : INK,
                     rear > 0.5 ? { m: 'neon' } : null);
          }
          if (Math.sin(t * 3 + (spec.pid || 0)) > 0.6 || rear > 0.5) {
            var tl = 0.6 + 0.4 * Math.sin(t * 22);
            pen.part(g, 'box', [0, 0, w * 1.5 + tl * 0.5], [0.12, 0.05, tl], '#ff3a5a');
            pen.part(g, 'box', [0.15, 0, w * 1.5 + tl + 0.15], [0.1, 0.05, 0.4], '#ff3a5a', { ry: 0.6 });
            pen.part(g, 'box', [-0.15, 0, w * 1.5 + tl + 0.15], [0.1, 0.05, 0.4], '#ff3a5a', { ry: -0.6 });
          }
        }
      };
    });

    // ---------------------------------------------------------- the dice
    Rigs.register('gamenight_dice', function (spec) {
      var s = spec.s || 4, seed = spec.seed || 0, R = spec.r || 0;
      var faceTurns = function (n) { return [(n % 4) * Math.PI / 2, (Math.floor(n / 4) % 4) * Math.PI / 2]; };
      return {
        radius: 110,
        draw: function (pen, t) {
          if (spec.rest) {
            // a pair sitting on the table; every so often one is rolled
            for (var d = 0; d < 2; d++) {
              var P = 9 + d * 2.3, u = (t + seed * 1.7 + d * 3.1) % P, roll = Math.floor((t + seed * 1.7 + d * 3.1) / P);
              var a0 = faceTurns(roll + d * 5 + seed), a1 = faceTurns(roll + 1 + d * 5 + seed), k = u < P - 1.2 ? 0 : (u - (P - 1.2)) / 1.2;
              var ax = a0[0] + (a1[0] - a0[0] + TAU) * k, az = a0[1] + (a1[1] - a0[1]) * k;
              var hop = Math.sin(Math.PI * k) * s * 1.1;
              var base = [spec.p[0] + (d ? s * 0.8 : -s * 0.8), spec.p[1] + s / 2 + hop, spec.p[2] + (d ? s * 0.3 : -s * 0.3)];
              var f = frame(base, d * 0.4 + seed, 1), g = child(child(f, [0, 0, 0], ax, 0, 0), [0, 0, 0], 0, 0, az);
              die(pen, g, s);
            }
            return;
          }
          var a = t * 0.12 + seed;
          var p = [spec.p[0] + Math.cos(a) * R, spec.p[1] + Math.sin(t * 0.7 + seed) * 1.5, spec.p[2] + Math.sin(a) * R];
          var f2 = frame(p, seed, 1), g2 = child(child(f2, [0, 0, 0], t * 0.45 + seed, 0, 0), [0, 0, 0], 0, 0, t * 0.3 + seed * 2);
          die(pen, g2, s);
        }
      };
    });

    // ------------------------------------------------------- sand timer
    Rigs.register('gamenight_timer', function (spec) {
      var s = spec.s || 1.2, P = 24, seed = spec.seed || 0;
      return {
        radius: 50,
        draw: function (pen, t) {
          var u = (t + seed * 5) % P, flip = u > P - 1 ? (u - (P - 1)) : 0, run = Math.min(1, u / (P - 1));
          var f = frame(spec.p, spec.yaw || 0, s), g = child(f, [0, 2.2, 0], flip * Math.PI, 0, 0);
          for (var e = -1; e <= 1; e += 2) {
            pen.part(g, 'cyl', [0, e * 2.0, 0], [3.0, 0.4, 3.0], WALNUT);
            pen.part(g, 'cone', [0, e * 1.0, 0], [2.4, 2.0, 2.4], '#e8f4ff', { a: 0.35, m: 'glass', rx: e > 0 ? Math.PI : 0 });
          }
          for (var pk = 0; pk < 3; pk++) {
            var pa = pk * TAU / 3;
            pen.part(g, 'cyl', [Math.cos(pa) * 1.3, 0, Math.sin(pa) * 1.3], [0.24, 3.8, 0.24], GOLD, { m: 'metal' });
          }
          if (!flip) {
            var top = 1 - run;
            if (top > 0.02) pen.part(g, 'cone', [0, 0.2 + top * 0.8, 0], [2.0 * top, 1.6 * top, 2.0 * top], '#f0c060', { rx: Math.PI });
            if (run > 0.02) pen.part(g, 'cone', [0, -1.8 + run * 0.7, 0], [2.2 * Math.sqrt(run), 1.4 * run, 2.2 * Math.sqrt(run)], '#f0c060');
            if (run < 1) pen.part(g, 'cyl', [0, -0.8, 0], [0.12, 1.6, 0.12], '#f0c060');
          } else {
            pen.part(g, 'cone', [0, -1.1, 0], [2.2, 1.4, 2.2], '#f0c060');
          }
        }
      };
    });

    // ------------------------------------------------------ blowing cards
    Rigs.register('gamenight_cards', function (spec) {
      var n = spec.n || 6, R = spec.r || 8, seed = spec.seed || 0;
      return {
        radius: R + 70,
        draw: function (pen, t) {
          for (var k = 0; k < n; k++) {
            var a = t * 0.35 + k * TAU / n + seed, rr = R * (0.6 + 0.4 * Math.sin(t * 0.3 + k + seed));
            var p = [spec.p[0] + Math.cos(a) * rr, spec.p[1] + Math.sin(t * 0.8 + k * 1.3) * 3, spec.p[2] + Math.sin(a) * rr];
            var f = child(child(frame(p, a * 2, 1), [0, 0, 0], Math.sin(t * 2 + k) * 0.9, 0, 0), [0, 0, 0], 0, 0, t * 1.4 + k);
            pen.part(f, 'box', [0, 0, 0], [2.3, 0.05, 3.2], CARD);
            pen.part(f, 'box', [0, 0, 0], [1.95, 0.08, 2.85], k % 2 ? '#c8302a' : '#2a5ad8');
            pen.part(f, 'box', [0, 0, 0], [0.7, 0.1, 0.7], k % 2 ? '#ffd23a' : '#ffffff', { ry: Math.PI / 4 });
          }
        }
      };
    });

    // ------------------------------------------------------- poker chips
    Rigs.register('gamenight_chips', function (spec) {
      var r = spec.r || 3, seed = spec.seed || 0, P = 5.5;
      var cols = ['#e8302a', '#2a6ae8', '#3aa84a', '#2a2a2e'];
      return {
        radius: 50,
        draw: function (pen, t) {
          var u = (t + seed * 1.9) % P, k = u < 1.1 ? u / 1.1 : 0;
          var p = [spec.p[0], spec.p[1] + 0.2 + Math.sin(Math.PI * k) * 4.5, spec.p[2]];
          var f = child(frame(p, seed, 1), [0, 0, 0], k * TAU * 2, 0, 0);
          var col = cols[Math.floor((t + seed * 1.9) / P) % cols.length];
          pen.part(f, 'cyl', [0, 0, 0], [r, 0.4, r], col);
          pen.part(f, 'cyl', [0, 0, 0], [r * 0.62, 0.44, r * 0.62], '#f4f4f8');
          for (var m = 0; m < 6; m++) {
            var ma = m * TAU / 6;
            pen.part(f, 'box', [Math.cos(ma) * r * 0.45, 0, Math.sin(ma) * r * 0.45], [0.5, 0.44, 0.3], '#f4f4f8', { ry: -ma });
          }
        }
      };
    });

    // ------------------------------------------------------- chess pieces
    Rigs.register('gamenight_knight', function (spec) {
      var col = spec.col || IVORY, hopT = -9, next = 4 + (spec.seed || 0) % 3, turn = 0, from = 0;
      return {
        radius: 60,
        update: function (dt, t, c) {
          var who = near(c, spec.p, 14, 8);
          if (t > next) {
            hopT = t; from = turn; turn += (hash(t) > 0.5 ? 1 : -1) * Math.PI / 2;
            next = t + (who ? 1.6 : 6 + hash(t * 1.3) * 3);
            if (who && c.sound) c.sound('ss_gamenight_whinny', spec.p, 0.5);
          }
        },
        draw: function (pen, t) {
          var k = Math.min(1, (t - hopT) / 0.7), up = Math.sin(Math.PI * k) * 3.2;
          var yaw = (spec.yaw || 0) + from + (turn - from) * k;
          var f = frame([spec.p[0], spec.p[1] + up, spec.p[2]], yaw, 1);
          var lean = child(f, [0, 0, 0], k < 1 ? Math.sin(Math.PI * k) * 0.35 : Math.sin(t * 1.3) * 0.03, 0, 0);
          pen.part(lean, 'cyl', [0, 0.15, 0], [2.8, 0.3, 2.8], col);
          pen.part(lean, 'cyl', [0, 1.5, 0], [2.3, 2.6, 2.3], col);
          pen.part(lean, 'box', [0, 3.8, -0.2], [1.5, 2.6, 2.0], col);
          pen.part(lean, 'box', [0, 4.5, 1.0], [1.3, 1.2, 1.9], col);
          pen.part(lean, 'box', [0, 3.6, -1.3], [0.5, 2.8, 0.5], col === IVORY ? EBONY : '#7a6a7a');
          for (var e = -1; e <= 1; e += 2) {
            pen.part(lean, 'cone', [e * 0.45, 5.45, -0.5], [0.4, 0.7, 0.4], col);
            pen.part(lean, 'sph', [e * 0.68, 4.7, 0.6], [0.24, 0.3, 0.3], col === IVORY ? INK : '#ffe8a0');
          }
          pen.part(lean, 'sph', [0, 4.2, 1.95], [0.5, 0.4, 0.2], col === IVORY ? '#c8b8a0' : '#4a3e4a');
        }
      };
    });

    Rigs.register('gamenight_king', function (spec) {
      var col = spec.col || EBONY, fell = -99;
      return {
        radius: 70,
        event: function (kind, msg, c) {
          if (kind === 'cp' && msg && msg.finish && msg.place === 1) {
            fell = Rigs.clock();
            if (c && c.sound) c.sound('ss_gamenight_clack', spec.p, 0.8);
          }
        },
        draw: function (pen, t, c) {
          var since = Rigs.clock() - fell, down = 0;
          if (twistOn(c) && since > 8) down = 0.12 + 0.06 * Math.sin(t * 9);
          if (since < 0.8) down = Math.pow(since / 0.8, 2) * 1.45;
          else if (since < 6.8) down = 1.45 - Math.abs(Math.sin(since * 6)) * 0.05 * Math.max(0, 1.5 - since);
          else if (since < 7.8) down = 1.45 * (1 - (since - 6.8));
          var f = frame(spec.p, spec.yaw || 0, 1), g = child(f, [0, 0, 1.2], down, 0, 0);
          pen.part(g, 'cyl', [0, 0.2, -1.2], [2.8, 0.4, 2.8], col);
          pen.part(g, 'cone', [0, 3.0, -1.2], [2.8, 5.6, 2.8], col);
          pen.part(g, 'cyl', [0, 5.2, -1.2], [2.2, 0.4, 2.2], col);
          pen.part(g, 'cyl', [0, 5.9, -1.2], [2.4, 1.0, 2.4], col);
          pen.part(g, 'box', [0, 7.2, -1.2], [0.5, 1.6, 0.5], GOLD, { m: 'metal' });
          pen.part(g, 'box', [0, 7.4, -1.2], [1.4, 0.45, 0.5], GOLD, { m: 'metal' });
          if (since < 3) {
            var spark = 1 - since / 3;
            pen.part(g, 'sph', [0, 7.4, -1.2], [2.6 * spark + 0.5, 2.6 * spark + 0.5, 2.6 * spark + 0.5], '#fff4a0', { a: 0.5 * spark, m: 'neon' });
          }
        }
      };
    });

    // ------------------------------------------------------------ meeples
    Rigs.register('gamenight_meeple', function (spec) {
      var col = spec.col || '#e8302a', cheer = 0, seed = spec.seed || 0;
      return {
        radius: 55,
        update: function (dt, t, c) { cheer = Rigs.approach(cheer, near(c, spec.p, 12, 8) ? 1 : 0, 3, dt); },
        draw: function (pen, t) {
          var hop = cheer * Math.abs(Math.sin(t * 7 + seed)) * 1.2;
          var f = frame([spec.p[0], spec.p[1] + hop, spec.p[2]], (spec.yaw || 0) + Math.sin(t * 0.7 + seed) * 0.2, 1.1);
          pen.part(f, 'box', [-0.6, 0.7, 0], [0.9, 1.4, 0.8], col, { rz: -0.25 });
          pen.part(f, 'box', [0.6, 0.7, 0], [0.9, 1.4, 0.8], col, { rz: 0.25 });
          pen.part(f, 'box', [0, 2.0, 0], [1.6, 1.6, 0.8], col);
          var up = 0.3 + cheer * (1.6 + Math.sin(t * 9 + seed) * 0.3);
          pen.part(child(f, [0.75, 2.3, 0], 0, 0, -up), 'box', [0.6, 0, 0], [1.3, 0.7, 0.8], col);
          pen.part(child(f, [-0.75, 2.3, 0], 0, 0, up), 'box', [-0.6, 0, 0], [1.3, 0.7, 0.8], col);
          pen.part(f, 'sph', [0, 3.4, 0], [1.3, 1.3, 0.85], col);
        }
      };
    });

    // ------------------------------------------------------------ marbles
    Rigs.register('gamenight_marbles', function (spec) {
      var n = spec.n || 8, R = spec.r || 7, seed = spec.seed || 0;
      var cols = ['#e8302a', '#ffd23a', '#3aa84a', '#2a6ae8', '#a83ad8', '#ff9a2a'];
      return {
        radius: 50,
        draw: function (pen, t) {
          for (var k = 0; k < n; k++) {
            var sp = 0.4 + hash(k * 3.1 + seed) * 0.5, a = t * sp * (k % 2 ? 1 : -1) + hash(k * 7.3) * TAU;
            var rr = R * (0.25 + 0.75 * hash(k * 5.7 + seed)) * (0.9 + 0.1 * Math.sin(t * 1.7 + k));
            var p = [spec.p[0] + Math.cos(a) * rr, spec.p[1] + 0.55, spec.p[2] + Math.sin(a) * rr];
            var f = frame(p, 0, 1);
            pen.part(f, 'sph', [0, 0, 0], [1.1, 1.1, 1.1], cols[k % cols.length], { a: 0.85, m: 'glass' });
            pen.part(f, 'sph', [0, 0, 0], [0.5, 0.5, 0.5], '#ffffff', { a: 0.7, ry: t * 3 });
          }
        }
      };
    });

    // ------------------------------------------------------- letter tiles
    Rigs.register('gamenight_letters', function (spec) {
      var words = String(spec.words || 'GAME|NIGHT').split('|'), seed = spec.seed || 0, shown = '', since = -9, gg = -99;
      var pick = function (t, c) {
        if (Rigs.clock() - gg < 5) return 'GG';
        if (near(c, spec.p, 11, 8)) return 'HI!';
        return words[Math.floor((t + seed * 2) / 4) % words.length];
      };
      return {
        radius: 45,
        event: function (kind, msg) { if (kind === 'cp' && msg && msg.finish) gg = Rigs.clock(); },
        update: function (dt, t, c) {
          var w = pick(t, c);
          if (w !== shown) { shown = w; since = t; }
        },
        draw: function (pen, t) {
          var word = shown || words[0], n = Math.max(word.length, 1), k = Math.min(1, (t - since) / 0.35);
          var f = frame(spec.p, spec.yaw || 0, 1);
          for (var i = 0; i < n; i++) {
            var x = (i - (n - 1) / 2) * 2.3, ch = word.charAt(i);
            var spin = (1 - k) * Math.PI, g = child(f, [x, 1.0, 0], 0, spin, 0);
            pen.part(g, 'box', [0, 0, 0], [2.0, 2.0, 0.4], '#f4e4c0');
            pen.part(g, 'box', [0, -0.92, 0.02], [2.0, 0.16, 0.42], '#d8c8a0');
            var rows = FONT[ch];
            if (!rows || spin > Math.PI / 2) continue;
            for (var ry = 0; ry < 5; ry++) {
              for (var rx = 0; rx < 5; rx++) {
                if (rows[ry].charAt(rx) !== '#') continue;
                pen.part(g, 'box', [(rx - 2) * 0.28, (2 - ry) * 0.28 + 0.1, 0.22], [0.27, 0.27, 0.05], INK);
              }
            }
            var sc = SCORE[ch] || 0;
            for (var d = 0; d < Math.min(sc, 4); d++) pen.part(g, 'box', [0.62 - d * 0.14, -0.66, 0.22], [0.09, 0.2, 0.05], INK);
          }
        }
      };
    });

    // -------------------------------------------------------- chess clock
    Rigs.register('gamenight_clock', function (spec) {
      var P = 2.6, last = -1;
      return {
        radius: 50,
        update: function (dt, t, c) {
          var k = Math.floor(t / P);
          if (k !== last) { last = k; if (near(c, spec.p, 16, 8) && c.sound) c.sound('ss_gamenight_tick', spec.p, 0.4); }
        },
        draw: function (pen, t, c) {
          var f = frame(spec.p, spec.yaw || 0, 1), side = Math.floor(t / P) % 2, flag = twistOn(c);
          for (var e = 0; e < 2; e++) {
            var x = e ? 1.0 : -1.0, press = (side === e) ? 0.25 : 0;
            var face = child(f, [x, 0.0, -0.92], 0.0, 0, 0);
            pen.part(face, 'cyl', [0, 0, 0], [1.5, 0.1, 1.5], '#fbf8f0', { rx: Math.PI / 2 });
            var run = side === e ? t : Math.floor(t / P) * P;
            pen.part(child(face, [0, 0, -0.08], 0, 0, -run * 0.6), 'box', [0, 0.35, 0], [0.08, 0.7, 0.04], INK);
            pen.part(child(face, [0, 0, -0.08], 0, 0, -run * 0.05), 'box', [0, 0.25, 0], [0.12, 0.5, 0.04], INK);
            pen.part(f, 'cyl', [x, 0.25 - press, 0], [0.7, 0.5, 0.7], e ? '#e8302a' : '#2a6ae8');
            if (e === 1) {
              var drop = flag ? 1.2 : 0;
              pen.part(child(face, [0.55, 0.45, -0.1], 0, 0, -drop), 'box', [0, 0.25, 0], [0.12, 0.5, 0.04], '#e8302a');
            }
          }
        }
      };
    });

    // ---------------------------------------------------------- trophy
    Rigs.register('gamenight_trophy', function (spec) {
      var flash = -9;
      return {
        radius: 80,
        event: function (kind, msg, c) {
          if (kind === 'cp' && msg && msg.finish) {
            flash = Rigs.clock();
            if (c && c.sound) c.sound('ss_gamenight_fanfare', spec.p, 0.7);
          }
        },
        draw: function (pen, t) {
          var since = Rigs.clock() - flash, jump = since < 0.6 ? Math.sin(since / 0.6 * Math.PI) * 1.4 : 0;
          var f = frame([spec.p[0], spec.p[1] + jump, spec.p[2]], t * 0.6, 1.3);
          pen.part(f, 'box', [0, 0.6, 0], [2.6, 1.2, 2.6], WALNUT);
          pen.part(f, 'box', [0, 1.22, 0], [2.0, 0.06, 2.0], GOLD, { m: 'metal' });
          pen.part(f, 'cyl', [0, 1.6, 0], [1.5, 0.6, 1.5], GOLD, { m: 'metal' });
          pen.part(f, 'cyl', [0, 2.6, 0], [0.5, 1.6, 0.5], GOLD, { m: 'metal' });
          pen.part(f, 'cone', [0, 4.4, 0], [3.0, 2.4, 3.0], GOLD, { m: 'metal', rx: Math.PI });
          pen.part(f, 'cyl', [0, 5.6, 0], [3.2, 0.3, 3.2], GOLD, { m: 'metal' });
          for (var e = -1; e <= 1; e += 2) pen.part(f, 'torus', [e * 1.6, 4.4, 0], [1.4, 0.3, 1.4], GOLD, { m: 'metal', rx: Math.PI / 2 });
          pen.part(f, 'sph', [0, 4.3, 1.1], [0.6, 0.6, 0.3], '#e8302a', { m: 'neon' });
          for (var k = 0; k < 4; k++) {
            var tw = Math.sin(t * 4 + k * 1.9);
            if (tw > 0.5) pen.part(f, 'box', [Math.cos(k * 1.7) * 1.8, 3.5 + k * 0.6, Math.sin(k * 1.7) * 1.8], [0.3 * tw, 0.3 * tw, 0.3 * tw], '#ffffff', { m: 'neon', ry: t });
          }
          if (since < 1.5) {
            var g = since / 1.5;
            pen.part(f, 'sph', [0, 4.0, 0], [3 + g * 8, 3 + g * 8, 3 + g * 8], '#fff4a0', { a: 0.4 * (1 - g), m: 'neon' });
          }
        }
      };
    });

    // ------------------------------------------------------------ the sky
    Rigs.register('gamenight_stars', function (spec) {
      var n = spec.n || 50, R = spec.r || 160;
      return {
        radius: 600,
        draw: function (pen, t) {
          for (var i = 0; i < n; i++) {
            var tw = 0.5 + 0.5 * Math.sin(t * (1 + hash(i * 1.3)) + i);
            var a = hash(i * 2.7) * TAU, rr = R * (0.3 + 0.7 * hash(i * 4.1));
            var p = [spec.p[0] + Math.cos(a) * rr, spec.p[1] - 40 + hash(i * 6.1) * 70, spec.p[2] + Math.sin(a) * rr];
            pen.part(frame(p, i, 1), 'box', [0, 0, 0], [0.9 * tw + 0.3, 0.9 * tw + 0.3, 0.9 * tw + 0.3], '#fff8e0', { m: 'neon', a: 0.4 + 0.6 * tw });
          }
          // the moon: a crescent rising over the game box
          var m = frame([spec.p[0] + 150, spec.p[1] - 20, spec.p[2] - 90], -0.6, 1);
          for (var cr = 0; cr < 13; cr++) {
            var ca = -1.9 + cr / 12 * 3.8, cs = 1.5 + 8 * Math.pow(Math.max(0, Math.cos(ca / 1.25)), 1.2);
            pen.part(m, 'sph', [Math.sin(ca) * 9, Math.cos(ca) * 9, 0], [cs, cs, cs], '#fff4d8', { m: 'neon' });
          }
        }
      };
    });

    // ------------------------------------------------------- block tower
    Rigs.register('gamenight_jenga', function (spec) {
      var along = spec.along || 0, off = spec.off || 0, seed = spec.seed || 0, P = 9;
      return {
        radius: 50,
        draw: function (pen, t) {
          var u = (t + seed * 2.3) % P, out = 0;
          if (u < 2.0) out = u / 2.0;
          else if (u < 4.0) out = 1;
          else if (u < 5.2) out = 1 - (u - 4.0) / 1.2;
          var slide = out * 3.2 + (out > 0 && out < 1 ? Math.sin(t * 25) * 0.04 : 0);
          var p = along ? [spec.p[0] + off, spec.p[1], spec.p[2] + slide] : [spec.p[0] + slide, spec.p[1], spec.p[2] + off];
          var size = along ? [1.5, 0.88, 4.6] : [4.6, 0.88, 1.5];
          pen.part(frame(p, 0, 1), 'box', [0, 0, 0], size, '#e0bc80');
          // the fingertip easing it out (whoever's it is, they are one of
          // the maps' mannequins: static/js/game/mannequin.js)
          if (out > 0.02) {
            var tip = along ? [p[0], p[1], p[2] + 2.3 + 0.5] : [p[0] + 2.3 + 0.5, p[1], p[2]];
            var MQ = global.Mannequin;
            pen.part(frame(tip, along ? 0 : Math.PI / 2, 1), 'sph', [0, 0, 0], [0.9, 0.8, 1.2], MQ ? MQ.SKIN : '#e8d9b8');
          }
        }
      };
    });
  }

  // =============================================================== sounds
  var GA = global.GameAudio;
  if (GA && GA.register) {
    GA.register('ss_gamenight_rattle', function (vol) {
      for (var i = 0; i < 6; i++) {
        this.later(i * 60, function () { this.noise({ filter: 'bandpass', freq: 2600, freqEnd: 2000, dur: 0.05, gain: 0.14 * vol }); });
      }
      this.later(420, function () {
        this.tone({ type: 'sine', freq: 300, freqEnd: 120, dur: 0.25, gain: 0.18 * vol });
        this.noise({ filter: 'lowpass', freq: 900, dur: 0.2, gain: 0.12 * vol });
      });
    });
    GA.register('ss_gamenight_clack', function (vol) {
      this.noise({ filter: 'bandpass', freq: 1800, freqEnd: 1200, dur: 0.05, gain: 0.16 * vol });
      this.tone({ type: 'triangle', freq: 880, freqEnd: 660, dur: 0.05, gain: 0.06 * vol });
    });
    GA.register('ss_gamenight_ladder', function (vol) {
      [523.25, 659.25, 783.99, 1046.5, 1318.5].forEach(function (f, i) {
        this.later(i * 55, function () { this.tone({ type: 'square', freq: f, dur: 0.12, gain: 0.05 * vol }); });
      }, this);
    });
    GA.register('ss_gamenight_hiss', function (vol) {
      this.noise({ filter: 'highpass', freq: 3800, freqEnd: 5200, dur: 0.8, gain: 0.14 * vol });
      [392, 330, 262, 196].forEach(function (f, i) {
        this.later(i * 90, function () { this.tone({ type: 'sawtooth', freq: f, freqEnd: f * 0.94, dur: 0.12, gain: 0.04 * vol }); });
      }, this);
    });
    GA.register('ss_gamenight_whinny', function (vol) {
      this.tone({ type: 'sawtooth', freq: 620, freqEnd: 980, dur: 0.18, gain: 0.05 * vol });
      this.later(160, function () {
        for (var i = 0; i < 5; i++) {
          this.later(i * 70, function () { this.tone({ type: 'sawtooth', freq: 900 - i * 60, freqEnd: 760 - i * 60, dur: 0.07, gain: 0.05 * vol }); });
        }
      });
    });
    GA.register('ss_gamenight_tick', function (vol) {
      this.noise({ filter: 'bandpass', freq: 3200, dur: 0.03, gain: 0.12 * vol });
      this.tone({ type: 'square', freq: 1600, dur: 0.02, gain: 0.03 * vol });
    });
    GA.register('ss_gamenight_fanfare', function (vol) {
      [[523.25, 0], [659.25, 120], [783.99, 240], [1046.5, 360], [783.99, 560], [1046.5, 680]].forEach(function (n) {
        this.later(n[1], function () {
          this.tone({ type: 'square', freq: n[0], dur: 0.2, gain: 0.05 * vol });
          this.tone({ type: 'triangle', freq: n[0] / 2, dur: 0.2, gain: 0.05 * vol });
        });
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
    /* A die drawn flat, face on, ``s`` across, showing ``n``. */
    var dieGlyph = function (ctx, x, y, s, n, rot) {
      ctx.save(); ctx.translate(x, y); ctx.rotate(rot || 0);
      ctx.fillStyle = '#fbf8f0'; roundRect(ctx, -s / 2, -s / 2, s, s, s * 0.18); ctx.fill();
      ctx.strokeStyle = '#c8c0b0'; ctx.lineWidth = s * 0.04; ctx.stroke();
      ctx.fillStyle = n === 1 ? '#e8302a' : '#1a1a1e';
      (PIPS[n] || []).forEach(function (pp) { ctx.beginPath(); ctx.arc(pp[0] * s * 0.27, pp[1] * s * 0.27, s * 0.09, 0, Math.PI * 2); ctx.fill(); });
      ctx.restore();
    };

    Intro.register('ss_gamenight', {
      name: 'Game Night',
      tagline: 'Dodge the rooks, take the ladder -- not the snake -- and let the dice cup throw you to the King of Hearts.',
      accent: '#ffd23a',
      cues: [[0.3, 'ss_gamenight_rattle', 0.7], [1.2, 'ss_gamenight_clack', 0.8], [2.0, 'ss_gamenight_ladder', 0.8],
             [2.9, 'ss_gamenight_hiss', 0.6], [3.8, 'ss_twist_dice_roll', 0.3]],
      shakes: [], tagY: 640, tagAt: 3.3,
      setup: function (r) {
        var d = { stars: [], cards: [] };
        for (var s = 0; s < 40; s++) d.stars.push([between(r, 0, VW), between(r, 80, 420), between(r, 0.5, 1.6), between(r, 0, 6)]);
        for (var c = 0; c < 8; c++) d.cards.push([between(r, 0, VW), between(r, 120, 520), between(r, 0.5, 1.2), between(r, 0, 6)]);
        return d;
      },
      draw: function (ctx, t, d) {
        var sky = ctx.createLinearGradient(0, 0, 0, VH);
        sky.addColorStop(0, '#1e1e5a'); sky.addColorStop(0.6, '#8a4a8a'); sky.addColorStop(1, '#f0a070');
        ctx.fillStyle = sky; ctx.fillRect(0, 0, VW, VH);
        d.stars.forEach(function (s) {
          var tw = 0.5 + 0.5 * Math.sin(t * 2 * s[2] + s[3]);
          ctx.fillStyle = 'rgba(255,248,224,' + (0.3 + 0.7 * tw) + ')'; ctx.fillRect(s[0], s[1], 3 * s[2], 3 * s[2]);
        });
        additive(ctx, function () { dot(ctx, '#fff4d8', 1380, 150, 120, 0.5); });
        ctx.fillStyle = '#fff4d8'; ctx.beginPath(); ctx.arc(1380, 150, 46, 0, Math.PI * 2); ctx.fill();
        ctx.fillStyle = '#3a2e6e'; ctx.beginPath(); ctx.arc(1362, 140, 42, 0, Math.PI * 2); ctx.fill();
        // the snakes and ladders board, in perspective, glowing squares
        var bx = 200, by = 520, bw = 1200, bh = 360;
        for (var i = 0; i < 10; i++) {
          for (var j = 0; j < 4; j++) {
            var x0 = bx + i * bw / 10 + (3 - j) * 30, y0 = by + j * bh / 4 * 0.55;
            var cols = ['#e8463a', '#ffd23a', '#4ab04a', '#3a8ae8'];
            ctx.fillStyle = (i + j) % 2 ? '#fbf8f0' : cols[(i * 3 + j) % 4];
            ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(x0 + bw / 10, y0); ctx.lineTo(x0 + bw / 10 - 30, y0 + bh / 4 * 0.55);
            ctx.lineTo(x0 - 30, y0 + bh / 4 * 0.55); ctx.closePath(); ctx.fill();
          }
        }
        // a ladder up from the board, a racer climbing it
        ctx.strokeStyle = '#c8843a'; ctx.lineWidth = 12;
        ctx.beginPath(); ctx.moveTo(900, 600); ctx.lineTo(1040, 250); ctx.moveTo(960, 620); ctx.lineTo(1100, 270); ctx.stroke();
        ctx.lineWidth = 8;
        for (var rg = 0; rg < 8; rg++) {
          var ru = rg / 8; ctx.beginPath(); ctx.moveTo(900 + 140 * ru, 600 - 350 * ru); ctx.lineTo(960 + 140 * ru, 620 - 350 * ru); ctx.stroke();
        }
        var cu = seg(t, 1.6, 3.2);
        racer(ctx, 930 + 140 * cu, 610 - 350 * cu, 0.55, t, 0, cu > 0 && cu < 1);
        // a snake slithering down the board
        ctx.strokeStyle = '#3aa84a'; ctx.lineWidth = 26; ctx.lineCap = 'round';
        ctx.beginPath();
        for (var sk = 0; sk <= 30; sk++) {
          var su = sk / 30, sx = 320 + su * 420, sy = 660 - su * 60 + Math.sin(su * 9 - t * 3) * 28;
          if (sk === 0) ctx.moveTo(sx, sy); else ctx.lineTo(sx, sy);
        }
        ctx.stroke(); ctx.lineCap = 'butt';
        ctx.fillStyle = '#3aa84a'; ctx.beginPath(); ctx.ellipse(750, 600 + Math.sin(9 - t * 3) * 28, 34, 24, 0, 0, Math.PI * 2); ctx.fill();
        ctx.fillStyle = '#ff2a1a'; ctx.beginPath(); ctx.arc(760, 590 + Math.sin(9 - t * 3) * 28, 6, 0, Math.PI * 2); ctx.fill();
        // dice tumbling through, cards blowing past
        d.cards.forEach(function (c, k) {
          var x = (c[0] + t * 60 * c[2]) % (VW + 200) - 100, y = c[1] + Math.sin(t * 1.5 + c[3]) * 30;
          ctx.save(); ctx.translate(x, y); ctx.rotate(t * c[2] + c[3]);
          ctx.fillStyle = '#fbf8f0'; ctx.fillRect(-22, -32, 44, 64);
          ctx.fillStyle = k % 2 ? '#c8302a' : '#2a5ad8'; ctx.fillRect(-17, -27, 34, 54);
          ctx.restore();
        });
        var du = seg(t, 0.2, 1.6);
        dieGlyph(ctx, lerp(-100, 520, du), 420 - Math.abs(Math.sin(du * 7)) * 180 * (1 - du), 120, 6, du * 9);
        dieGlyph(ctx, lerp(-260, 380, du), 470 - Math.abs(Math.sin(du * 6 + 1)) * 140 * (1 - du), 100, 5, -du * 8);
        // a rook and a knight standing on the near edge
        ctx.fillStyle = '#f4ecd8';
        ctx.fillRect(110, 600, 90, 22); ctx.fillRect(122, 500, 66, 100); ctx.fillRect(112, 470, 86, 32);
        for (var m = 0; m < 3; m++) ctx.fillRect(112 + m * 32, 448, 22, 24);
        ctx.fillStyle = '#2e2630';
        ctx.fillRect(1430, 610, 90, 22); ctx.fillRect(1445, 520, 60, 92);
        ctx.beginPath(); ctx.moveTo(1440, 520); ctx.lineTo(1450, 440); ctx.lineTo(1530, 470); ctx.lineTo(1510, 500); ctx.lineTo(1490, 500);
        ctx.lineTo(1500, 525); ctx.closePath(); ctx.fill();
      },
      title: function (ctx, t, d, run) {
        // a giant playing card flipping in: the title on its face
        var at = 1.0, k = outBack(seg(t, at, at + 0.55), 1.2), flip = Math.cos((1 - Math.min(1, seg(t, at, at + 0.5))) * Math.PI / 2);
        ctx.save();
        ctx.translate(VW / 2, 230 - (1 - k) * 380);
        ctx.rotate(-0.03 + wobble(t, at + 0.55, 0.03, 6, 2.0));
        ctx.scale(Math.max(0.05, flip), 1);
        ctx.globalAlpha = run.alpha;
        ctx.fillStyle = '#fbf8f0'; roundRect(ctx, -520, -120, 1040, 240, 26); ctx.fill();
        ctx.strokeStyle = '#c8302a'; ctx.lineWidth = 8; roundRect(ctx, -500, -100, 1000, 200, 18); ctx.stroke();
        ctx.fillStyle = '#c8302a'; ctx.font = 'bold 40px ' + HEAVY; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.fillText('K ♥', -440, -64); ctx.fillText('♥ K', 440, 64);
        ctx.fillStyle = '#5a4a3a'; ctx.font = 'bold 26px ' + HEAVY; ctx.fillText('SKY SPRINT', 0, -62);
        titleText(ctx, (run.info.name || 'Game Night').toUpperCase(), 0, 22, 820, 104, '#ffd23a', '#7a1a12', 10);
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
    Thumbs.registerWorld('ss_gamenight', {
      sky: { top: '#2a2a6a', horizon: '#f0a070', sun: [-0.4, 0.35, 0.5], clouds: 0.55, tint: '#fff0dc' },
      camera: [[22, 15, 27], [-1, 4, -6], 52],
      build: function (parts, k) {
        for (var i = 0; i < 24; i++) {
          var a = Math.sin(i * 12.9898) * 43758.5453, f = a - Math.floor(a);
          var b2 = Math.sin(i * 78.233) * 12345.678, g = b2 - Math.floor(b2);
          k.shape('sph', [(f - 0.5) * 260, -20 + (i % 3), (g - 0.5) * 160 - 20], [26, 7, 18], i % 2 ? '#f4c8d8' : '#d8c0e8');
        }
        // the chessboard and its pieces, a rook charging across the file
        for (var ci = 0; ci < 6; ci++) {
          for (var cj = 0; cj < 6; cj++) {
            k.box([-16 + ci * 4.6, -0.6, -18 + cj * 4.6], [4.6, 1.2, 4.6], (ci + cj) % 2 ? '#f4ecd8' : '#3a2e2a', { st: 1 });
          }
        }
        k.box([-2.2, -0.6, -20.9], [28.8, 1.2, 1.2], '#6a3a1a', { st: 1 });
        var rook = function (x, z, c) {
          k.shape('cyl', [x, 0.4, z], [3.4, 0.8, 3.4], c);
          k.shape('cyl', [x, 2.9, z], [2.4, 4.2, 2.4], c);
          k.shape('cyl', [x, 5.5, z], [3.0, 1.0, 3.0], c);
          for (var m = 0; m < 4; m++) k.box([x + Math.cos(m * H + 0.78) * 1.05, 6.4, z + Math.sin(m * H + 0.78) * 1.05], [0.8, 0.8, 0.8], c);
        };
        var pawn = function (x, z, c) {
          k.shape('cyl', [x, 0.4, z], [3.0, 0.8, 3.0], c);
          k.shape('cyl', [x, 2.0, z], [1.5, 2.4, 1.5], c);
          k.shape('cyl', [x, 3.35, z], [2.2, 0.3, 2.2], c);
          k.shape('sph', [x, 4.2, z], [2.0, 2.0, 2.0], c);
        };
        rook(-6.8, -6.5, '#f4ecd8');
        k.shape('torus', [-6.8, 5.8, -6.5], [3.6, 0.3, 3.6], '#ff3a2a');
        rook(4.7, -15.7, '#2e2630');
        for (var pi = 0; pi < 5; pi++) pawn(-16 + pi * 4.6, -15.7 + (pi === 4 ? 0 : 0), pi % 2 ? '#2e2630' : '#2e2630');
        pawn(9.3, 2.7, '#f4ecd8'); pawn(4.7, 7.3, '#f4ecd8');
        k.shape('cyl', [-11.4, 0.4, -20], [3.2, 0.8, 3.2], '#2e2630');
        k.shape('cone', [-11.4, 3.8, -20], [2.8, 5.8, 2.8], '#2e2630');
        k.box([-11.4, 7.9, -20], [0.5, 1.6, 0.5], '#e8b830');
        k.box([-11.4, 8.1, -20], [1.4, 0.45, 0.5], '#e8b830');
        // a giant die beside the board, a racer up on it
        k.box([17, 3, 4], [6, 6, 6], '#fbf8f0');
        k.shape('cyl', [17, 6.05, 4], [1.2, 0.1, 1.2], '#e8302a');
        [[-1, -1], [1, 1], [0, 0], [-1, 1], [1, -1]].forEach(function (pp) {
          k.shape('cyl', [20.05, 3 + pp[0] * 1.6, 4 + pp[1] * 1.6], [1.0, 0.1, 1.0], '#1a1a1e', { r: [0, 0, H] });
        });
        [[-1, -1], [1, 1]].forEach(function (pp) {
          k.shape('cyl', [17 + pp[0] * 1.6, 3 + pp[1] * 1.6, 7.05], [1.0, 0.1, 1.0], '#1a1a1e', { r: [H, 0, 0] });
        });
        // the snakes and ladders board up behind, a ladder up to it
        var snl = ['#e8463a', '#ffd23a', '#4ab04a', '#3a8ae8'];
        for (var si = 0; si < 5; si++) {
          for (var sj = 0; sj < 4; sj++) {
            k.box([-12 + si * 4, 9.4, -34 + sj * 4], [4, 1.2, 4], (si + sj) % 2 ? '#fbf8f0' : snl[(si * 4 + sj) % 4], { st: 1 });
          }
        }
        for (var lr = -1; lr <= 1; lr += 2) k.box([1.5 + lr * 1.6, 5.0, -24.0], [0.5, 12.0, 0.5], '#c8843a', { r: [0.45, 0, 0] });
        for (var rg = 0; rg < 6; rg++) k.box([1.5, 0.8 + rg * 1.8, -21.6 - rg * 0.85], [3.4, 0.35, 0.35], '#e8a85a');
        // cards blowing about overhead
        k.box([10, 13, -10], [3, 0.1, 4.2], '#fbf8f0', { r: [0.4, 0.6, 0.3] });
        k.box([10, 13.05, -10], [2.5, 0.12, 3.7], '#c8302a', { r: [0.4, 0.6, 0.3] });
        k.box([-14, 15, -2], [3, 0.1, 4.2], '#fbf8f0', { r: [-0.5, 1.4, 0.2] });
        k.box([-14, 15.05, -2], [2.5, 0.12, 3.7], '#2a5ad8', { r: [-0.5, 1.4, 0.2] });
        who(k, -1, -6, -1.4, 'red', { anim: 'run', time: 0.25 });
        who(k, -8, 2, 2.4, 'blue', { anim: 'jump', time: 0.5, y: 2.5 });
        who(k, 17, 4, -2.4, 'red', { y: 6, anim: 'idle', time: 0.2 });
      }
    });
  }
})(window);
