/* Plunder Bay -- Starfall Key (app/game/maps/events/plunder_bay/starfall.py).

   The island's own moving scenery, its arrival scene and its picture.  The
   meteor shower itself -- the rings, the streaking stars, the star-gold
   cooling -- is the twist's (static/js/worlds/plunder_bay_twists.js).

     starfall_stars       the sky full of stars, twinkling -- with a constellation in
                          it that looks a lot like a skull and crossbones
     starfall_aurora      the aurora: curtains of green and violet rippling
     starfall_comet       a comet low over the sea, its tail streaming
     starfall_moon        a big pale moon, its seas and craters
     starfall_motes       sparks of light drifting up off the star and the crystals
     starfall_telescope   the observatory's telescope, turning to follow the sky --
                          and swinging round to the radiant when the shower starts
     starfall_orrery      the astronomers' orrery, its planets going round
     starfall_owls        owls on the henge stones, heads turning to watch you
     starfall_fireflies   fireflies blinking over the grass
     starfall_shooters    now and then a shooting star across the sky
     starfall_lamps       the miners' lanterns, swinging
     starfall_cart        a mine cart that rolls out of the mine and back
     starfall_glow        the fallen star's heat: its glow breathing, sparks
     starfall_lake        the star's light trembling on the black lake
     starfall_astronomer  an astronomer at the henge with her little telescope
     starfall_fire        the miners' fires, flickering, sparks going up */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2;
  function hash(n) { var x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); }
  function clamp(v, lo, hi) { return v < lo ? lo : (v > hi ? hi : v); }
  function lerp(a, b, k) { return a + (b - a) * k; }

  // ================================================================== rigs
  var Rigs = global.Rigs;
  if (Rigs) {
    var frame = Rigs.frame, child = Rigs.child, point = Rigs.point;
    var players = function (ctx) { return ctx && ctx.players ? ctx.players() : []; };
    var shower = function (ctx) { var tw = ctx && ctx.twist ? ctx.twist() : null; return !!(tw && tw.on && tw.kind === 'meteors'); };
    /* Somebody: one of the map's mannequins, or nobody without them. */
    var FOLKS = { person: function (pen, f, o) { var M = global.Mannequin; return M && o ? M.draw(pen, f, o) : null; } };
    var nearest = function (ctx, p, r) {
      var best = null, bd = r || 1e9;
      players(ctx).forEach(function (pl) {
        var d = Math.hypot(pl.pos[0] - p[0], pl.pos[2] - p[2]);
        if (d < bd) { bd = d; best = pl; }
      });
      return best;
    };

    /* The stars: a dome of them a long way off, twinkling -- and the
       pirates' constellation, a skull over crossed bones. */
    var SKULL = [[0, 3], [-1.2, 2.6], [1.2, 2.6], [-1.8, 1.6], [1.8, 1.6], [-1.6, 0.4], [1.6, 0.4], [-0.7, -0.2], [0.7, -0.2],
                 [-0.7, 1.4], [0.7, 1.4], [0, 0.6], [-3, -1.4], [3, -1.4], [-1.5, -2], [1.5, -2], [-3, -2.8], [3, -2.8]];
    Rigs.register('starfall_stars', function (spec) {
      var n = spec.n || 260, R = spec.r || 600, stars = [];
      for (var i = 0; i < n; i++) {
        var az = hash(i * 1.7) * TAU, el = 0.12 + Math.pow(hash(i * 3.1), 0.7) * 1.3;
        stars.push([Math.cos(el) * Math.sin(az) * R, Math.sin(el) * R * 0.6, Math.cos(el) * Math.cos(az) * R,
                    0.8 + hash(i * 5.3) * 2.2, hash(i * 7.9)]);
      }
      return {
        radius: R + 100,
        draw: function (pen, t) {
          var f = frame(spec.p, 0, 1);
          stars.forEach(function (s, i) {
            var tw = 0.55 + 0.45 * Math.sin(t * (1.5 + s[4] * 3) + i);
            var col = s[4] < 0.15 ? '#ffd8c0' : (s[4] < 0.3 ? '#c8d8ff' : '#ffffff');
            pen.part(f, 'box', [s[0], s[1], s[2]], [s[3], s[3], s[3]], col, { m: 'neon', a: 0.5 + 0.5 * tw });
          });
          // the Jolly Roger in the stars, high in the south-west
          var g = child(f, [-260, 300, 380], 0, -0.6, 0);
          var glint = 0.7 + 0.3 * Math.sin(t * 0.8);
          SKULL.forEach(function (p, i) {
            pen.part(g, 'box', [p[0] * 14, p[1] * 14, 0], [3.4, 3.4, 3.4], i < 12 ? '#fff6e0' : '#e8f0ff', { m: 'neon', a: glint });
          });
        }
      };
    });

    /* The aurora: tall curtains of green and violet light along the
       northern sky, rippling. */
    Rigs.register('starfall_aurora', function (spec) {
      var W = spec.w || 500, n = spec.n || 26, seed = spec.seed || 0;
      return {
        radius: W + 200,
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw || 0, 1);
          for (var i = 0; i < n; i++) {
            var u = i / (n - 1) - 0.5;
            var x = u * W, z = Math.sin(u * 5 + t * 0.15 + seed) * 40;
            var h = 70 + 40 * Math.sin(u * 7 + t * 0.3 + seed) + 20 * Math.sin(t * 0.7 + i);
            var a = 0.07 + 0.05 * Math.sin(t * 0.5 + i * 0.6 + seed);
            // a curtain: bright green at its foot, fading up into violet and nothing
            for (var s = 0; s < 4; s++) {
              var k = s / 4, col = s < 2 ? '#5aff9a' : (s < 3 ? '#8ae0c0' : '#a070ff');
              pen.part(f, 'box', [x, h * (k + 0.125), z + s * 2], [W / n * 0.4, h / 4, 1.2], col,
                       { m: 'neon', a: a * (1.2 - k * 0.9) });
            }
          }
        }
      };
    });

    /* A comet hanging low over the sea, its tail streaming away from the
       moon. */
    Rigs.register('starfall_comet', function (spec) {
      return {
        radius: 400,
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw || 0, 1);
          pen.part(f, 'sph', [0, 0, 0], [6, 6, 6], '#ffffff', { m: 'neon' });
          pen.part(f, 'sph', [0, 0, 0], [14, 14, 14], '#bfe8ff', { m: 'neon', a: 0.35 });
          for (var i = 1; i < 18; i++) {
            var k = i / 18, w = 6 + k * 26;
            var wav = Math.sin(t * 0.6 + i * 0.4) * k * 4;
            pen.part(f, 'box', [i * 14, wav + k * 10, wav * 0.5], [15, w * 0.6, w], i % 2 ? '#bfe8ff' : '#e8d8ff',
                     { m: 'neon', a: 0.3 * (1 - k) });
          }
        }
      };
    });

    /* The moon: big and pale, its seas darker. */
    Rigs.register('starfall_moon', function (spec) {
      return {
        radius: 400,
        draw: function (pen, t) {
          var f = frame(spec.p, 0, 1);
          pen.part(f, 'sph', [0, 0, 0], [60, 60, 60], '#e8ecf8', { m: 'neon' });
          pen.part(f, 'sph', [0, 0, 0], [86, 86, 86], '#c8d8ff', { m: 'neon', a: 0.12 });
          [[-12, 10, 16], [14, -6, 12], [4, 16, 9], [-6, -16, 10], [18, 12, 7]].forEach(function (c) {
            pen.part(f, 'sph', [c[0], c[1], 27], [c[2], c[2], 6], '#b8c0d8', { m: 'neon' });
          });
        }
      };
    });

    /* Motes of light drifting up off the star and the crystals. */
    Rigs.register('starfall_motes', function (spec) {
      var n = spec.n || 10, R = spec.r || 6, seed = spec.seed || 0;
      var COLS = ['#7ad8ff', '#b48aff', '#ff8ae8', '#ffe27a'];
      return {
        radius: R + 40,
        draw: function (pen, t) {
          if (!pen.near) return;
          for (var i = 0; i < n; i++) {
            var u = (t * (0.08 + hash(i + seed) * 0.08) + hash(i * 3 + seed)) % 1;
            var a = hash(i * 7 + seed) * TAU + t * 0.2;
            var r = R * (0.3 + hash(i * 11) * 0.7);
            var p = [spec.p[0] + Math.cos(a) * r, spec.p[1] + u * 14, spec.p[2] + Math.sin(a) * r];
            pen.part(frame(p, 0, 1), 'box', [0, 0, 0], [0.3, 0.3, 0.3], COLS[i % 4], { m: 'neon', a: Math.sin(u * Math.PI) });
          }
        }
      };
    });

    /* The observatory's telescope: a long brass tube on its mount poking
       out of the dome's slit, sweeping slowly round the sky -- when the
       shower starts it swings round to the radiant and stays there. */
    Rigs.register('starfall_telescope', function (spec, ctx) {
      var yaw = 0, pitch = 0.6;
      return {
        radius: 60,
        update: function (dt, t) {
          var wantYaw, wantPitch;
          if (shower(ctx)) { wantYaw = Math.atan2(-60 - 0, -320 + 75); wantPitch = 0.7; }
          else { wantYaw = Math.sin(t * 0.03) * 1.2; wantPitch = 0.45 + 0.25 * Math.sin(t * 0.05); }
          yaw += (wantYaw - yaw) * Math.min(1, dt * 0.6);
          pitch += (wantPitch - pitch) * Math.min(1, dt * 0.6);
        },
        draw: function (pen, t) {
          var f = frame(spec.p, yaw, 1);
          pen.part(f, 'box', [0, 0.6, 0], [1.6, 1.2, 1.6], '#3a3a40', { m: 'metal' });
          var tube = child(f, [0, 1.6, 0], -pitch, 0, 0);
          pen.part(tube, 'cyl', [0, 0, 2.6], [1.4, 9.0, 1.4], '#c8a040', { m: 'metal', rx: Math.PI / 2 });
          pen.part(tube, 'cyl', [0, 0, 7.2], [1.9, 0.6, 1.9], '#a88030', { m: 'metal', rx: Math.PI / 2 });
          pen.part(tube, 'cyl', [0, 0, 7.55], [1.5, 0.1, 1.5], '#9ad8ff', { m: 'neon', rx: Math.PI / 2, a: 0.7 });
          pen.part(tube, 'cyl', [0, 0, -2.1], [0.6, 1.2, 0.6], '#3a3a40', { m: 'metal', rx: Math.PI / 2 });
        }
      };
    });

    /* The orrery: a brass sun, planets on arms going round it at their own
       speeds, a moon going round one of them. */
    Rigs.register('starfall_orrery', function (spec) {
      return {
        radius: 30,
        draw: function (pen, t) {
          if (!pen.near) return;
          var f = frame(spec.p, 0, 1);
          pen.part(f, 'cyl', [0, 0.4, 0], [1.6, 0.8, 1.6], '#6a4a2a');
          pen.part(f, 'cyl', [0, 1.4, 0], [0.16, 1.6, 0.16], '#c8a040', { m: 'metal' });
          pen.part(f, 'sph', [0, 2.3, 0], [0.7, 0.7, 0.7], '#ffd27a', { m: 'neon' });
          [[0.9, 1.6, '#c8a080', 0.22], [1.5, 1.0, '#7ad8ff', 0.3], [2.1, 0.6, '#ff7a5a', 0.26], [2.7, 0.35, '#e8c878', 0.42]].forEach(function (pl, i) {
            var a = t * pl[1] + i * 1.7;
            var arm = child(f, [0, 2.1 - i * 0.12, 0], 0, a, 0);
            pen.part(arm, 'box', [pl[0] / 2, 0, 0], [pl[0], 0.05, 0.05], '#c8a040', { m: 'metal' });
            pen.part(arm, 'sph', [pl[0], 0.15, 0], [pl[3], pl[3], pl[3]], pl[2]);
            if (i === 1) pen.part(child(arm, [pl[0], 0.15, 0], 0, t * 3, 0), 'sph', [0.35, 0, 0], [0.1, 0.1, 0.1], '#e8e8f0');
          });
        }
      };
    });

    /* Owls on the stones: they turn their heads to keep you in sight, and
       blink. */
    Rigs.register('starfall_owls', function (spec, ctx) {
      var look = 0;
      return {
        radius: 30,
        blocks: true,
        update: function (dt) {
          var who = nearest(ctx, spec.p, 50);
          var want = who ? Math.atan2(who.pos[0] - spec.p[0], who.pos[2] - spec.p[2]) - (spec.yaw || 0) : 0;
          want = Math.atan2(Math.sin(want), Math.cos(want));
          look += (want - look) * Math.min(1, dt * 4);
        },
        draw: function (pen, t) {
          if (!pen.near) return;
          var f = frame(spec.p, spec.yaw || 0, 1);
          pen.part(f, 'box', [0, 0.7, 0], [1.0, 1.3, 0.9], '#8a7a62');
          pen.part(f, 'box', [0, 0.6, 0.42], [0.7, 0.9, 0.1], '#c8b898');
          var hf = child(f, [0, 1.5, 0], 0, look, 0);
          pen.part(hf, 'box', [0, 0.35, 0], [1.0, 0.75, 0.85], '#8a7a62');
          pen.part(hf, 'box', [0, 0.35, 0.42], [0.8, 0.6, 0.06], '#d8c8a8');
          var blink = (t + (spec.seed || 0)) % 4 < 0.15 ? 0.03 : 0.22;
          pen.part(hf, 'box', [-0.2, 0.42, 0.47], [0.2, blink, 0.04], '#ffcf3a', { m: 'neon' });
          pen.part(hf, 'box', [0.2, 0.42, 0.47], [0.2, blink, 0.04], '#ffcf3a', { m: 'neon' });
          pen.part(hf, 'box', [-0.32, 0.82, 0], [0.16, 0.3, 0.16], '#6a5a42');
          pen.part(hf, 'box', [0.32, 0.82, 0], [0.16, 0.3, 0.16], '#6a5a42');
        }
      };
    });

    /* Fireflies over the grass, blinking on and off as they drift. */
    Rigs.register('starfall_fireflies', function (spec) {
      var n = spec.n || 14, R = spec.r || 12, seed = spec.seed || 0;
      return {
        radius: R + 40,
        draw: function (pen, t) {
          if (!pen.near) return;
          for (var i = 0; i < n; i++) {
            var on = Math.sin(t * (1.2 + hash(i + seed)) + i * 2.3) > 0.4;
            if (!on) continue;
            var a = t * 0.2 * (hash(i * 3) - 0.5) + hash(i * 5 + seed) * TAU;
            var r = R * hash(i * 7 + seed);
            var p = [spec.p[0] + Math.cos(a) * r, spec.p[1] + 1 + Math.sin(t * 0.8 + i) * 0.8 + hash(i) * 2, spec.p[2] + Math.sin(a) * r];
            pen.part(frame(p, 0, 1), 'box', [0, 0, 0], [0.22, 0.22, 0.22], '#d8ff6a', { m: 'neon' });
          }
        }
      };
    });

    /* Now and then a shooting star scratches across the sky. */
    Rigs.register('starfall_shooters', function (spec) {
      var seed = spec.seed || 0;
      return {
        radius: 800,
        draw: function (pen, t) {
          var cyc = 7, k = Math.floor(t / cyc), u = (t % cyc) / 1.1;
          if (u > 1) return;
          var a = hash(k + seed) * TAU, el = 0.5 + hash(k * 3 + seed) * 0.6;
          var p0 = [spec.p[0] + Math.sin(a) * 300, spec.p[1] + 200 * el, spec.p[2] + Math.cos(a) * 300];
          var dir = [Math.cos(a), -0.4, -Math.sin(a)];
          for (var i = 0; i < 6; i++) {
            var s = u * 120 - i * 6;
            if (s < 0) continue;
            pen.part(frame([p0[0] + dir[0] * s, p0[1] + dir[1] * s, p0[2] + dir[2] * s], 0, 1), 'box', [0, 0, 0],
                     [2.2 - i * 0.3, 2.2 - i * 0.3, 2.2 - i * 0.3], '#ffffff', { m: 'neon', a: (1 - u) * (1 - i / 6) });
          }
        }
      };
    });

    /* A lantern on a hook, swinging a little. */
    Rigs.register('starfall_lamps', function (spec) {
      var seed = spec.seed || 0;
      return {
        radius: 30,
        draw: function (pen, t) {
          var f = child(frame(spec.p, 0, 1), [0, 0, 0], Math.sin(t * 1.3 + seed) * 0.15, 0, Math.cos(t * 1.1 + seed) * 0.12);
          pen.part(f, 'box', [0, -0.3, 0], [0.08, 0.6, 0.08], '#3a3a40', { m: 'metal' });
          pen.part(f, 'box', [0, -1.0, 0], [0.7, 0.9, 0.7], '#ffd890', { m: 'neon' });
          pen.part(f, 'box', [0, -0.5, 0], [0.9, 0.15, 0.9], '#3a3a40', { m: 'metal' });
          pen.part(f, 'box', [0, -1.5, 0], [0.9, 0.15, 0.9], '#3a3a40', { m: 'metal' });
        }
      };
    });

    /* A mine cart: out of the mine's mouth along its rails, a pause, and
       back in again (nobody pushing it). */
    Rigs.register('starfall_cart', function (spec) {
      var L = spec.len || 8, seed = spec.seed || 0;
      return {
        radius: 30,
        blocks: true,
        draw: function (pen, t) {
          var cyc = 14, u = ((t + seed) % cyc) / cyc;
          var k = u < 0.35 ? u / 0.35 : (u < 0.55 ? 1 : (u < 0.9 ? 1 - (u - 0.55) / 0.35 : 0));
          var e = k * k * (3 - 2 * k);
          var f = frame([spec.p[0] + Math.sin(spec.yaw || 0) * e * L, spec.p[1], spec.p[2] + Math.cos(spec.yaw || 0) * e * L], spec.yaw || 0, 1);
          pen.part(f, 'box', [0, 1.1, 0], [2.0, 1.4, 2.8], '#5a4a3a');
          pen.part(f, 'box', [0, 1.85, 0], [1.6, 0.3, 2.4], '#ffe27a', { m: 'metal' });
          [[-0.9, -0.9], [0.9, -0.9], [-0.9, 0.9], [0.9, 0.9]].forEach(function (w) {
            pen.part(f, 'box', [w[0], 0.35, w[1]], [0.2, 0.7, 0.7], '#2a2a30', { m: 'metal', rx: e * 12 });
          });
        }
      };
    });

    /* The fallen star's heat: a glow round it that breathes, sparks rising
       out of its seams. */
    Rigs.register('starfall_glow', function (spec, ctx) {
      return {
        radius: 60,
        draw: function (pen, t) {
          var f = frame(spec.p, 0, 1), on = shower(ctx);
          var br = 0.5 + 0.25 * Math.sin(t * 0.9) + (on ? 0.25 : 0);
          pen.part(f, 'sph', [0, 4, 0], [16, 13, 15], '#7ad8ff', { m: 'neon', a: 0.08 * br });
          pen.part(f, 'sph', [0, 3, 0], [11, 9, 10], '#ff9a3a', { m: 'neon', a: 0.06 * br });
          for (var i = 0; i < 8; i++) {
            var u = (t * 0.3 + i / 8) % 1, a = i * 2.1;
            pen.part(f, 'box', [Math.cos(a) * 3 * (1 - u * 0.3), 4 + u * 10, Math.sin(a) * 3 * (1 - u * 0.3)], [0.3, 0.3, 0.3],
                     i % 2 ? '#ff9a3a' : '#bfe8ff', { m: 'neon', a: 1 - u });
          }
        }
      };
    });

    /* The star's light trembling on the black water of the lake. */
    Rigs.register('starfall_lake', function (spec, ctx) {
      var R = spec.r || 30;
      return {
        radius: R + 40,
        draw: function (pen, t) {
          var w = ctx && ctx.water ? ctx.water() : -1;
          for (var i = 0; i < 5; i++) {
            var u = (t * 0.12 + i / 5) % 1, r = 13 + u * R;
            pen.part(frame([spec.p[0], w + 0.06, spec.p[2]], 0, 1), 'cyl', [0, 0, 0], [2 * r, 0.04, 2 * r],
                     '#7ad8ff', { m: 'neon', a: 0.12 * (1 - u) });
          }
          for (var j = 0; j < 12; j++) {
            var a = j * TAU / 12 + t * 0.05, rr = 16 + hash(j) * (R - 4);
            var tw = Math.max(0, Math.sin(t * 2 + j * 1.7));
            pen.part(frame([spec.p[0] + Math.cos(a) * rr, w - 1.6, spec.p[2] + Math.sin(a) * rr], 0, 1), 'box', [0, 0, 0],
                     [0.5, 0.2, 0.5], '#ffe27a', { m: 'neon', a: 0.6 * tw });
          }
        }
      };
    });

    /* An astronomer at the henge, in her tall star-tipped hat, beside her
       little telescope on its legs: looking up at the sky, now and then
       putting her eye to the scope, writing down what she saw in her book --
       and when the stars fall, pointing up at them. */
    Rigs.register('starfall_astronomer', function (spec, ctx) {
      var look = 0, last = null;
      return {
        radius: 30,
        draw: function (pen, t) {
          if (!pen.near) return;
          var on = shower(ctx), f = frame(spec.p, spec.yaw || 0, 1);
          var dt = last === null ? 0 : clamp(t - last, 0, 0.1);
          last = t;
          // her telescope on its tripod at her right, pointed up at the sky
          var sc = child(f, [-1.9, 0, 0.9], 0, 0, 0);
          [[-0.4, -0.3], [0.4, -0.3], [0, 0.4]].forEach(function (l) {
            pen.part(sc, 'box', [l[0], 1.2, l[1]], [0.1, 2.4, 0.1], '#5a3a1a', { rx: l[1] * 0.3, rz: -l[0] * 0.3 });
          });
          var tube = child(sc, [0, 2.5, 0], -0.7, 0, 0);
          pen.part(tube, 'box', [0, 0, 0.6], [0.44, 0.44, 2.0], '#c8a040', { m: 'metal' });
          var M = global.Mannequin, F = global.PBFolk;
          if (!M) return;
          var cyc = (t * 0.07) % 1;
          var atScope = !on && cyc > 0.62 && cyc < 0.82, writing = !on && cyc > 0.3 && cyc < 0.55;
          look += ((on ? Math.sin(t * 2) * 0.5 : (atScope ? -0.75 : Math.sin(t * 0.13) * 0.3)) - look) * Math.min(1, dt * 2.5);
          var o = M.merge(M.idle(t, 7), { t: t, hat: F ? F.HATS.pointed : 'beanie', hatColour: '#3a3a7a',
                                         kit: [{ k: 'scarf', c: '#e8c840' }], turn: look });
          var book = function (pen2, hf) {
            pen2.part(hf, 'box', [-0.2, 0.12, 0.2], [0.8, 0.08, 0.6], '#f0e6c8', { rz: -0.15 });
            pen2.part(hf, 'box', [-0.2, 0.08, 0.2], [0.84, 0.06, 0.64], '#5a2a2a', { rz: -0.15 });
          };
          if (on) {
            // pointing up at them, the book down at her side
            o.nod = -0.55; o.ra = -2.6 + Math.sin(t * 3) * 0.12; o.rx = 0.25;
            o.holdL = function (pen2, hf) { pen2.part(hf, 'box', [0, -0.3, 0.12], [0.08, 0.8, 0.6], '#5a2a2a'); };
          } else if (atScope) {
            // bent to the eyepiece at her right
            o.twist = -0.55; o.lean = 0.3; o.nod = 0.1; o.turn = -0.2;
            o.aimR = F ? F.toTrunk(F.trunk(f, o), point(tube, [0, 0, -0.4])) : [-0.8, 1.6, 1.2];
          } else {
            o.nod = writing ? 0.45 : -0.5 + Math.sin(t * 0.4) * 0.08;
            // the book open in her left hand, the pencil in her right
            o.aimL = [0.45, 0.95, 1.55];
            o.holdL = book;
            if (writing) {
              o.aimR = [0.05 + Math.sin(t * 5) * 0.1, 1.05, 1.62];
              o.hold = function (pen2, hf) { pen2.part(hf, 'box', [0, 0.1, 0.2], [0.06, 0.06, 0.55], '#3a2a1a', { rx: 0.6 }); };
            }
          }
          FOLKS.person(pen, f, o);
        }
      };
    });

    /* A fire in its ring of stones: flames flickering, sparks going up. */
    Rigs.register('starfall_fire', function (spec) {
      var seed = spec.seed || 0;
      return {
        radius: 30,
        draw: function (pen, t) {
          var f = frame(spec.p, 0, 1);
          for (var i = 0; i < 4; i++) {
            var h = 0.9 + 0.5 * Math.abs(Math.sin(t * (5 + i) + i + seed));
            pen.part(f, 'cone', [(i % 2 - 0.5) * 0.5, h / 2, (i < 2 ? -0.25 : 0.25)], [0.7, h, 0.7], i % 2 ? '#ff8a3a' : '#ffd060',
                     { m: 'neon', a: 0.9 });
          }
          for (var j = 0; j < 5; j++) {
            var u = (t * 0.6 + j / 5 + seed) % 1;
            pen.part(f, 'box', [Math.sin(j * 2 + t) * 0.5, 1.5 + u * 5, Math.cos(j * 3 + t) * 0.5], [0.14, 0.14, 0.14], '#ffb040',
                     { m: 'neon', a: 1 - u });
          }
        }
      };
    });
  }

  // =========================================================== the arrival
  var Intro = global.AreaIntro;
  if (Intro) {
    var K = Intro.kit, VW = K.VW, VH = K.VH, HEAVY = K.HEAVY;
    var seg = K.seg, outBack = K.outBack, dot = K.dot, additive = K.additive;
    var roundRect = K.roundRect, between = K.between, wobble = K.wobble;
    var PB = global.PBIntro || {};

    Intro.register('pb_starfall', {
      name: 'Starfall Key',
      tagline: 'The stars are falling. Dodge the rings -- and grab the star-gold while it is still hot.',
      accent: '#9ad8ff',
      cues: [[0.4, 'pb_meteor_whistle', 0.6], [1.6, 'pb_twist_meteors', 0.9], [2.4, 'pb_meteor_boom', 1.0],
             [2.9, 'pb_meteor_boom', 0.8], [3.4, 'pb_coins', 0.6]],
      shakes: [[2.4, 4, 0.4], [2.9, 3, 0.3]],
      tagY: 650, tagAt: 4.0,
      setup: function (r) {
        var d = { stars: [], falls: [] };
        for (var i = 0; i < 160; i++) d.stars.push([between(r, 0, VW), between(r, 0, 520), between(r, 0.6, 2.2), r()]);
        d.falls = [[1.5, 1200, 610, -300], [2.0, 560, 640, -200], [2.45, 960, 600, 100]];
        return d;
      },
      draw: function (ctx, t, d) {
        // the night: deep blue, a violet glow low down, stars
        var sky = ctx.createLinearGradient(0, 0, 0, 600);
        sky.addColorStop(0, '#060a20'); sky.addColorStop(0.7, '#1a1a44'); sky.addColorStop(1, '#4a2a6a');
        ctx.fillStyle = sky; ctx.fillRect(0, 0, VW, VH);
        d.stars.forEach(function (s, i) {
          ctx.fillStyle = 'rgba(255,255,255,' + (0.4 + 0.6 * Math.abs(Math.sin(t * 2 + i))) + ')';
          ctx.fillRect(s[0], s[1], s[2], s[2]);
        });
        // the aurora
        ctx.save(); ctx.globalCompositeOperation = 'lighter';
        for (var a = 0; a < 40; a++) {
          var ax = a * 44, ah = 160 + 80 * Math.sin(a * 0.4 + t * 0.6);
          var g = ctx.createLinearGradient(0, 120, 0, 120 + ah);
          g.addColorStop(0, 'rgba(160,112,255,0)'); g.addColorStop(0.5, 'rgba(90,255,154,0.16)'); g.addColorStop(1, 'rgba(90,255,154,0)');
          ctx.fillStyle = g; ctx.fillRect(ax, 120 + Math.sin(a * 0.3 + t) * 30, 46, ah);
        }
        ctx.restore();
        // the moon, the comet
        additive(ctx, function () { dot(ctx, '#c8d8ff', 1380, 150, 150, 0.4); });
        ctx.fillStyle = '#e8ecf8'; ctx.beginPath(); ctx.arc(1380, 150, 56, 0, Math.PI * 2); ctx.fill();
        ctx.fillStyle = '#c8cee0'; ctx.beginPath(); ctx.arc(1360, 140, 14, 0, Math.PI * 2); ctx.arc(1400, 170, 10, 0, Math.PI * 2); ctx.fill();
        ctx.save(); ctx.globalCompositeOperation = 'lighter';
        var cg = ctx.createLinearGradient(300, 230, 760, 330);
        cg.addColorStop(0, 'rgba(255,255,255,0.9)'); cg.addColorStop(1, 'rgba(191,232,255,0)');
        ctx.fillStyle = cg; ctx.beginPath(); ctx.moveTo(300, 230); ctx.lineTo(760, 300); ctx.lineTo(760, 350); ctx.fill();
        ctx.restore();
        // the sea, the crater's rim black against it, the star glowing in the middle
        ctx.fillStyle = '#10204a'; ctx.fillRect(0, 560, VW, 340);
        if (PB.waves) PB.waves(ctx, 566, '#203c6a', t, 3, 0.8, 0.6);
        ctx.fillStyle = '#20243a';
        ctx.beginPath(); ctx.moveTo(0, 620); ctx.lineTo(180, 500); ctx.lineTo(420, 470); ctx.lineTo(520, 520); ctx.lineTo(1080, 520);
        ctx.lineTo(1180, 470); ctx.lineTo(1420, 500); ctx.lineTo(VW, 620); ctx.lineTo(VW, VH); ctx.lineTo(0, VH); ctx.fill();
        ctx.fillStyle = '#1a2a5a'; ctx.fillRect(520, 540, 560, 60);
        ctx.fillStyle = '#1e1c26'; ctx.beginPath(); ctx.ellipse(800, 530, 70, 44, 0, 0, Math.PI * 2); ctx.fill();
        additive(ctx, function () { dot(ctx, '#7ad8ff', 800, 520, 110 + Math.sin(t * 2) * 10, 0.5); dot(ctx, '#ff9a3a', 800, 530, 40, 0.6); });
        // the observatory up on the rim, its telescope out
        ctx.fillStyle = '#9a9aac'; ctx.fillRect(280, 410, 60, 70);
        ctx.fillStyle = '#c8ccd8'; ctx.beginPath(); ctx.arc(310, 410, 34, Math.PI, 0); ctx.fill();
        ctx.strokeStyle = '#c8a040'; ctx.lineWidth = 8; ctx.beginPath(); ctx.moveTo(310, 400); ctx.lineTo(360, 350); ctx.stroke();
        // the shooting stars coming down, each a flash and a lump of star-gold
        d.falls.forEach(function (fl, i) {
          var u = seg(t, fl[0] - 0.9, fl[0]);
          if (u <= 0) return;
          var x = fl[1] + fl[3] * (1 - u), y = lerp(-60, fl[2], u);
          if (u < 1) {
            ctx.save(); ctx.globalCompositeOperation = 'lighter';
            var tg = ctx.createLinearGradient(x, y, x - fl[3] * 0.5, y - 300);
            tg.addColorStop(0, 'rgba(255,255,255,0.95)'); tg.addColorStop(1, 'rgba(154,216,255,0)');
            ctx.strokeStyle = tg; ctx.lineWidth = 10; ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x - fl[3] * 0.5, y - 300); ctx.stroke();
            ctx.restore();
            additive(ctx, function () { dot(ctx, '#ffffff', x, y, 20, 1); });
          } else {
            var k = t - fl[0];
            if (k < 0.4) additive(ctx, function () { dot(ctx, '#bfe8ff', fl[1], fl[2], 160 * (1 - k / 0.4), 0.9); });
            var heat = clamp(1 - k / 3.0, 0, 1);
            additive(ctx, function () { dot(ctx, heat > 0.5 ? '#ffe27a' : '#ff8a3a', fl[1], fl[2] - 6, 30 * (0.4 + heat), 0.7); });
            ctx.fillStyle = '#e8c040'; ctx.fillRect(fl[1] - 12, fl[2] - 14, 24, 14);
          }
        });
        // our Corsair dodging out of a ring, then diving on the star-gold
        if (PB.pirate) {
          var run = seg(t, 2.6, 3.6);
          var px = lerp(700, 920, run), py = 700;
          PB.pirate(ctx, px, py, 1.05, t, 0, 0, 1);
          if (t > 1.2 && t < 2.45) {
            ctx.strokeStyle = 'rgba(154,216,255,' + (0.5 + 0.4 * Math.sin(t * 20)) + ')'; ctx.lineWidth = 5;
            ctx.beginPath(); ctx.ellipse(960, 610, 90, 26, 0, 0, Math.PI * 2); ctx.stroke();
          }
        }
      },
      title: function (ctx, t, d, run) {
        // a plaque of night-blue enamel set with stars, a brass rim
        var at = 2.9;
        if (t < at) return;
        var k = outBack(seg(t, at, at + 0.45), 1.6);
        ctx.save();
        ctx.translate(800, 200);
        ctx.scale(k * 0.88, k * 0.88);
        ctx.rotate(wobble(t, at + 0.45, 0.02, 9, 5));
        ctx.fillStyle = 'rgba(0,0,10,0.45)'; roundRect(ctx, -500, -60, 1010, 150, 20); ctx.fill();
        var g = ctx.createLinearGradient(0, -80, 0, 80);
        g.addColorStop(0, '#1a2458'); g.addColorStop(1, '#0a0e2a');
        ctx.fillStyle = g; roundRect(ctx, -510, -74, 1020, 150, 20); ctx.fill();
        ctx.strokeStyle = '#c8a040'; ctx.lineWidth = 6; roundRect(ctx, -500, -64, 1000, 130, 14); ctx.stroke();
        for (var s = 0; s < 30; s++) {
          var sx = -480 + hash(s * 3.3) * 960, sy = -56 + hash(s * 7.1) * 112;
          ctx.fillStyle = 'rgba(255,255,255,' + (0.4 + 0.6 * Math.abs(Math.sin(t * 3 + s))) + ')';
          ctx.fillRect(sx, sy, 3, 3);
        }
        ctx.globalAlpha = run.alpha;
        ctx.font = 'bold 22px ' + HEAVY; ctx.textAlign = 'center'; ctx.fillStyle = '#c8d8ff';
        ctx.fillText('PLUNDER BAY', 0, -84);
        if (PB.titleText) PB.titleText(ctx, (run.info.name || 'Starfall Key').toUpperCase(), 0, 4, 820, 84, '#ffe27a', '#1a2050', 9);
        ctx.restore();
      }
    });
  }

  // ======================================================== the picture
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    var bandana = function (colour) {
      return [{ t: 'sph', p: [0, 5.55, 0], s: [2.3, 1.1, 2.3], c: colour }, { t: 'box', p: [0, 5.3, -1.2], s: [0.5, 0.5, 0.4], c: colour }];
    };
    var GOLDBAR = { data: { parts: [
      { t: 'box', p: [0, 0.1, 0.9], s: [1.2, 0.5, 1.8], c: '#ffe27a', m: 'metal' },
      { t: 'box', p: [0, 0.1, 0.9], s: [1.6, 0.8, 2.2], c: '#ffd060', m: 'neon', a: 0.35 }] } };
    Thumbs.registerWorld('pb_starfall', {
      sky: { top: '#060a20', horizon: '#4a2a6a', sun: [0.4, 0.5, -0.6], clouds: 0.1, tint: '#c0ccff' },
      camera: [[-11, 6.5, 19], [3, 5.0, -6], 52],
      build: function (parts, k) {
        k.box([0, -1.6, -40], [800, 1, 700], '#10204a', { m: 'glass', a: 0.9 });
        k.box([0, -2.4, -40], [800, 0.4, 700], '#0a1430');
        // the crater floor in terraces, the rim stepping up behind
        [[-14, 8, 0.4], [-6, 12, 0.6], [2, 10, 0.4], [10, 12, 0.2], [-18, -2, 1.6], [18, -2, 1.4], [-22, -12, 3.0],
         [22, -12, 2.8], [-26, -22, 4.6], [26, -24, 4.4], [-30, -32, 6.2], [30, -34, 6.0], [-8, -38, 7.6], [10, -40, 7.8]
        ].forEach(function (c, i) {
          k.box([c[0], (c[2] - 3) / 2, c[1]], [9, c[2] + 3, 7], ['#5a6078', '#646a84', '#50566e', '#6a7090'][i % 4]);
        });
        k.box([2, -1.1, -16], [36, 0.3, 20], '#1e2a5a', { m: 'glass', a: 0.85 });
        // the fallen star on its islet, its seams glowing, crystals round it
        k.box([4, -0.6, -18], [16, 2.4, 13], '#40445a');
        k.box([4, 4.2, -19], [10, 7.6, 8.6], '#1e1c26');
        k.box([6.6, 8.6, -19.4], [5.4, 3.4, 5.4], '#2a2632');
        k.box([4, 3.6, -14.65], [0.4, 5.2, 0.1], '#7ad8ff', { m: 'neon' });
        k.box([2.2, 5.0, -14.65], [3.2, 0.4, 0.1], '#ff9a3a', { m: 'neon' });
        k.box([5.6, 2.6, -14.65], [0.4, 3.0, 0.1], '#ff9a3a', { m: 'neon' });
        [[-3, -13, '#b48aff'], [11, -13.5, '#7ae0ff'], [-3.5, -23, '#ff8ae8'], [11.5, -23.5, '#a8ffd8'], [0, -11.8, '#7ae0ff']
        ].forEach(function (c, i) {
          k.box([c[0], 2.2, c[1]], [1.1, 4.4 - (i % 2), 1.1], c[2], { m: 'neon', a: 0.85 });
          k.box([c[0] + 0.8, 1.4, c[1] + 0.3], [0.7, 2.6, 0.7], c[2], { m: 'neon', a: 0.85 });
        });
        // a shooting star coming down on the shore, its ring waiting for it
        k.shape('cyl', [12, 0.3, 2], [12, 0.12, 12], '#9ad8ff', { m: 'neon', a: 0.45 });
        for (var j = 0; j < 7; j++) {
          k.box([16 + j * 2.2, 9 + j * 2.8, -2 - j * 1.6], [1.6 - j * 0.15, 1.6 - j * 0.15, 5.6], j < 2 ? '#ffffff' : '#9ad8ff',
                { m: 'neon', a: 0.95 - j * 0.12, r: [0.6, -0.9, 0] });
        }
        // the pirate running out of it with star-gold, hot, in his hands
        k.player(1, 4, -0.7, { y: 0.4, anim: 'run', time: 0.3, holding: GOLDBAR, wear: bandana('#c8302a'), face: 'face_grin' });
        // star-gold glowing in a little crater in front
        [[0, 1.8], [1.6, 0.9], [1.6, -0.9], [0, -1.8], [-1.6, -0.9], [-1.6, 0.9]].forEach(function (o) {
          k.box([-5 + o[0], 0.5, 7 + o[1]], [1.6, 1.0, 1.6], '#2a2228');
        });
        k.box([-5, 0.4, 7], [1.4, 0.7, 1.0], '#ffe27a', { m: 'metal' });
        k.shape('cyl', [-5, 0.15, 7], [5, 0.1, 5], '#ffd060', { m: 'neon', a: 0.35 });
        // the observatory up on the rim, its telescope out of the dome
        k.box([-30, 10, -44], [10, 10, 10], '#9a9aac');
        k.shape('sph', [-31.6, 15, -44], [5, 7, 10], '#c8ccd8', { m: 'metal' });
        k.shape('sph', [-28.4, 15, -44], [5, 7, 10], '#c8ccd8', { m: 'metal' });
        k.box([-28, 19, -41], [1.2, 1.2, 8], '#c8a040', { r: [0.6, 0.5, 0], m: 'metal' });
        // the moon, and the aurora in thin rays
        k.shape('sph', [20, 62, -220], [30, 30, 30], '#e8ecf8', { m: 'neon' });
        for (var i = 0; i < 26; i++) {
          var x = -150 + i * 12, h = 50 + Math.sin(i * 0.6) * 18;
          k.box([x, 60 + h / 2, -260 + Math.sin(i * 0.4) * 20], [3, h, 1], i % 4 ? '#5aff9a' : '#a070ff', { m: 'neon', a: 0.16 });
        }
      }
    });
  }
})(window);
