/* The Giant's Beanstalk (app/game/maps/events/sky_sprint/beanstalk.py):
   Jack's garden, the beanstalk that grew out of it overnight and the giant's
   castle on the clouds.  This script carries the course's moving scenery, its
   arrival scene and its world-page picture:

     beanstalk_cow       Milky-White, chewing -- she moos at whoever comes by
     beanstalk_chimney   smoke curling up from the cottage chimney
     beanstalk_hens      hens pecking about the garden
     beanstalk_tendril   a curl of tendril waving at the top of a stalk
     beanstalk_birds     songbirds circling the stalks
     beanstalk_snail     a snail climbing the beanstalk -- come close and it
                         pulls into its shell
     beanstalk_dew       dew dripping off a leaf
     beanstalk_clouds    puffs of cloud drifting by
     beanstalk_giant     the giant asleep in his chair, snoring: in the twist
                         he wakes -- FEE-FI-FO-FUM -- and bangs the table;
                         when somebody wins he grumbles and turns over
     beanstalk_goose     the golden goose in her nest: she lays a golden egg
                         for every racer who finishes
     beanstalk_coins     gold coins spilling out of a sack, one rolling off
     beanstalk_fire      the fire in the giant's hearth
     beanstalk_mouse     a mouse at its hole -- it dashes along the wall and
                         back when a racer comes near
     beanstalk_flag      a banner flying from a castle tower
     beanstalk_pods      pea pods hanging off the stalks, swaying
     beanstalk_candle    a candle on the giant's table */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2;
  var STALK = '#4aa83a', LEAF = '#5ac84a', LEAF_D = '#3a9a2e', GOLD = '#ffc830', INK = '#1a1a1e';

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

    // ------------------------------------------------------------ the garden
    Rigs.register('beanstalk_cow', function (spec) {
      var mooed = -9;
      return {
        radius: 60,
        update: function (dt, t, c) {
          if (near(c, spec.p, 18, 30) && t - mooed > 9) { mooed = t; if (c.sound) c.sound('ss_beanstalk_moo', spec.p, 0.6); }
        },
        draw: function (pen, t) {
          var f = frame(spec.p, (spec.yaw || 0) + Math.sin(t * 0.2) * 0.1, 1.2);
          pen.part(f, 'box', [0, 2.6, 0], [2.6, 2.2, 4.6], '#f8f4ec');
          pen.part(f, 'box', [0.7, 3.0, -0.6], [1.3, 1.4, 1.6], INK);
          pen.part(f, 'box', [-0.9, 2.4, 1.0], [1.0, 1.2, 1.4], INK);
          for (var lx = -1; lx <= 1; lx += 2) {
            for (var lz = -1; lz <= 1; lz += 2) pen.part(f, 'box', [lx * 0.8, 0.8, lz * 1.6], [0.6, 1.6, 0.6], '#f8f4ec');
          }
          var chew = Math.sin(t * 6) * 0.06, nod = Math.sin(t * 0.7) * 0.15;
          var head = child(f, [0, 3.3, 2.5], 0.3 + nod, 0, 0);
          pen.part(head, 'box', [0, 0, 0.6], [1.6, 1.5, 1.6], '#f8f4ec');
          pen.part(head, 'box', [0, -0.4 + chew, 1.5], [1.3, 0.8, 0.6], '#f4a8b0');
          for (var e = -1; e <= 1; e += 2) {
            pen.part(head, 'sph', [e * 0.5, 0.3, 1.42], [0.3, 0.3, 0.2], INK);
            pen.part(head, 'cone', [e * 0.6, 1.0, 0.3], [0.3, 0.6, 0.3], '#e8e0c8', { rz: -e * 0.5 });
          }
          pen.part(f, 'box', [0, 2.2, -2.5], [0.2, 1.4, 0.2], '#f8f4ec', { rx: Math.sin(t * 2.4) * 0.4 });
          pen.part(f, 'cyl', [0, 1.4, 0.8], [0.6, 0.5, 0.6], '#f4a8b0');
        }
      };
    });

    Rigs.register('beanstalk_chimney', function (spec) {
      return {
        radius: 90,
        draw: function (pen, t) {
          for (var k = 0; k < 7; k++) {
            var u = (t * 0.25 + k / 7) % 1, s = 1.2 + u * 3.2;
            var p = [spec.p[0] + Math.sin(u * 3 + k) * 1.2 - u * 3, spec.p[1] + u * 14, spec.p[2] + Math.cos(u * 2 + k) * 0.8];
            pen.part(frame(p, 0, 1), 'sph', [0, 0, 0], [s, s, s], '#e8e8ec', { a: 0.55 * (1 - u), m: 'glass' });
          }
        }
      };
    });

    Rigs.register('beanstalk_hens', function (spec) {
      var n = spec.n || 3, seed = spec.seed || 0;
      return {
        radius: 50,
        draw: function (pen, t) {
          for (var k = 0; k < n; k++) {
            var a = t * 0.15 + k * TAU / n + seed, r = 2.4 + hash(k + seed) * 2.0;
            var p = [spec.p[0] + Math.cos(a) * r, spec.p[1], spec.p[2] + Math.sin(a) * r];
            var f = frame(p, -a + (Math.sin(t * 3 + k) > 0 ? 0.5 : 0), 1);
            var peck = Math.max(0, Math.sin(t * 5 + k * 1.7)) * 0.7;
            pen.part(f, 'sph', [0, 0.9, 0], [1.2, 1.1, 1.6], k % 2 ? '#f4eee4' : '#c88a4a');
            pen.part(f, 'box', [0, 1.1, -0.8], [0.3, 0.8, 0.5], k % 2 ? '#f4eee4' : '#a86a3a', { rx: -0.6 });
            var h = child(f, [0, 1.5, 0.7], peck, 0, 0);
            pen.part(h, 'sph', [0, 0, 0], [0.7, 0.75, 0.7], k % 2 ? '#f4eee4' : '#c88a4a');
            pen.part(h, 'cone', [0, 0, 0.45], [0.2, 0.35, 0.2], '#ffb020', { rx: Math.PI / 2 });
            pen.part(h, 'box', [0, 0.45, 0], [0.12, 0.35, 0.4], '#e8302a');
            for (var e = -1; e <= 1; e += 2) pen.part(h, 'sph', [e * 0.3, 0.1, 0.2], [0.12, 0.12, 0.12], INK);
            for (var lg = -1; lg <= 1; lg += 2) pen.part(f, 'box', [lg * 0.25, 0.25, 0], [0.1, 0.5, 0.1], '#ffb020');
          }
        }
      };
    });

    // -------------------------------------------------------- the stalks
    Rigs.register('beanstalk_tendril', function (spec) {
      var h = spec.h || 3, seed = spec.seed || 0;
      return {
        radius: 70,
        draw: function (pen, t) {
          var f = frame(spec.p, seed, 1), g = f, n = 10, seg = h / 4;
          for (var k = 0; k < n; k++) {
            var bend = 0.32 + 0.1 * Math.sin(t * 1.3 + seed + k * 0.4);
            g = child(g, [0, k ? seg * (1 - k / (n + 2)) : 0, 0], bend, 0.15, 0);
            pen.part(g, 'cyl', [0, seg * 0.5 * (1 - k / (n + 2)), 0], [0.5 * (1 - k / (n + 1)) + 0.12, seg * (1 - k / (n + 2)), 0.5 * (1 - k / (n + 1)) + 0.12], STALK);
            if (k === 3 || k === 6) pen.part(g, 'leaf', [0.4, 0, 0], [1.2, 0.15, 1.8], LEAF, { rz: -0.6 });
          }
        }
      };
    });

    Rigs.register('beanstalk_birds', function (spec) {
      var n = spec.n || 3, R = spec.r || 20, seed = spec.seed || 0;
      return {
        radius: R + 80,
        draw: function (pen, t) {
          for (var k = 0; k < n; k++) {
            var a = t * (0.35 + k * 0.05) + k * TAU / n + seed;
            var p = [spec.p[0] + Math.cos(a) * R, spec.p[1] + Math.sin(t * 0.9 + k) * 3 + k * 2, spec.p[2] + Math.sin(a) * R];
            var f = frame(p, -a, 1), flap = Math.sin(t * 14 + k * 2) * 0.7;
            pen.part(f, 'sph', [0, 0, 0], [0.8, 0.7, 1.4], k % 2 ? '#3a7ad8' : '#e8582a');
            pen.part(f, 'sph', [0, 0.3, 0.7], [0.6, 0.6, 0.6], k % 2 ? '#3a7ad8' : '#e8582a');
            pen.part(f, 'cone', [0, 0.25, 1.15], [0.16, 0.4, 0.16], '#ffb020', { rx: Math.PI / 2 });
            pen.part(child(f, [0.3, 0.2, 0], 0, 0, -flap), 'box', [0.8, 0, 0], [1.6, 0.08, 0.8], k % 2 ? '#2a5aa8' : '#c8401a');
            pen.part(child(f, [-0.3, 0.2, 0], 0, 0, flap), 'box', [-0.8, 0, 0], [1.6, 0.08, 0.8], k % 2 ? '#2a5aa8' : '#c8401a');
          }
        }
      };
    });

    Rigs.register('beanstalk_snail', function (spec) {
      var hide = 0, climb = spec.climb || 12, seed = spec.seed || 0;
      return {
        radius: 50,
        update: function (dt, t, c) {
          var p = [spec.p[0], spec.p[1] + ((t * 0.3 + seed * 5) % climb), spec.p[2]];
          hide = Rigs.approach(hide, near(c, p, 9, 6) ? 1 : 0, 3, dt);
        },
        draw: function (pen, t) {
          var y = spec.p[1] + ((t * 0.3 + seed * 5) % climb);
          var f = child(frame([spec.p[0], y, spec.p[2]], spec.yaw || 0, 1), [0, 0, 0], -Math.PI / 2, 0, 0);
          var out = 1 - hide;
          pen.part(f, 'sph', [0, 0.5, -0.3], [1.9, 1.9, 1.5], '#c87a3a');
          pen.part(f, 'torus', [0, 0.5, -0.3], [1.3, 0.3, 1.3], '#8a4a1a', { rx: Math.PI / 2 });
          if (out > 0.05) {
            pen.part(f, 'box', [0, 0.1, 0.4 * out], [0.8, 0.5, 2.2 * out + 0.2], '#c8d870');
            for (var e = -1; e <= 1; e += 2) {
              pen.part(f, 'cyl', [e * 0.25, 0.55, 1.3 * out], [0.1, 0.8 * out, 0.1], '#c8d870', { rx: 0.4 });
              pen.part(f, 'sph', [e * 0.25, 0.95, 1.45 * out], [0.2, 0.2, 0.2], INK);
            }
          }
        }
      };
    });

    Rigs.register('beanstalk_dew', function (spec) {
      var seed = spec.seed || 0;
      return {
        radius: 40,
        draw: function (pen, t) {
          var u = (t * 0.5 + seed * 0.37) % 1;
          var grow = Math.min(1, u / 0.6), fall = u > 0.6 ? (u - 0.6) / 0.4 : 0;
          var s = 0.3 + grow * 0.5;
          pen.part(frame([spec.p[0], spec.p[1] - 0.2 - fall * fall * 14, spec.p[2]], 0, 1), 'sph', [0, 0, 0],
                   [s, s * 1.2, s], '#bfe8ff', { a: 0.75, m: 'glass' });
        }
      };
    });

    Rigs.register('beanstalk_pods', function (spec) {
      var seed = spec.seed || 0;
      return {
        radius: 50,
        draw: function (pen, t) {
          var f = frame(spec.p, seed, 1);
          for (var k = 0; k < 3; k++) {
            var sw = Math.sin(t * 1.1 + k + seed) * 0.15;
            var g = child(f, [k * 0.9 - 0.9, 0, 0], sw, 0, 0.15 * (k - 1));
            pen.part(g, 'cyl', [0, -0.6, 0], [0.15, 1.2, 0.15], STALK);
            pen.part(g, 'sph', [0, -2.6, 0], [1.0, 3.4, 0.9], k === 1 ? '#6ad84a' : '#5ac83a');
            for (var pk = 0; pk < 3; pk++) pen.part(g, 'sph', [0.2, -1.6 - pk * 0.9, 0.3], [0.55, 0.55, 0.55], '#8ae86a');
          }
        }
      };
    });

    // ------------------------------------------------------ the cloud land
    Rigs.register('beanstalk_clouds', function (spec) {
      var n = spec.n || 4, R = spec.r || 16, seed = spec.seed || 0;
      return {
        radius: R + 100,
        draw: function (pen, t) {
          for (var k = 0; k < n; k++) {
            var a = t * 0.03 + k * TAU / n + seed;
            var p = [spec.p[0] + Math.cos(a) * R, spec.p[1] + Math.sin(t * 0.2 + k) * 1.5, spec.p[2] + Math.sin(a) * R];
            var f = frame(p, a, 1);
            for (var b = 0; b < 5; b++) {
              var s = 4 + hash(k * 7 + b + seed) * 4;
              pen.part(f, 'sph', [(b - 2) * 3.2, Math.abs(b - 2) * -0.8, hash(b + k) * 2 - 1], [s, s * 0.7, s], '#ffffff');
            }
          }
        }
      };
    });

    Rigs.register('beanstalk_flag', function (spec) {
      var seed = spec.seed || 0;
      return {
        radius: 120,
        draw: function (pen, t) {
          var f = frame(spec.p, Math.sin(t * 0.3 + seed) * 0.3, 1);
          pen.part(f, 'cyl', [0, 3, 0], [0.4, 6, 0.4], '#5a4a3a');
          for (var k = 0; k < 6; k++) {
            var wav = Math.sin(t * 5 - k * 0.8 + seed) * 0.4 * (k / 5);
            pen.part(f, 'box', [0.6 + k * 1.0, 4.8 + wav * 0.3, wav], [1.0, 2.2, 0.12], k % 2 ? '#e8302a' : '#ffd23a');
          }
        }
      };
    });

    // ----------------------------------------------------------- the hall
    /* The giant: one of the maps' mannequins (static/js/game/mannequin.js,
       through SkySprintFolk) nine times the size of anybody else, in his
       nightcap, asleep in his great chair -- sat back, chin on his chest,
       hands on his knees, snoring.  In the twist he wakes, sits forward over
       the end of his table and bangs on it with his fist; when somebody wins
       he grumbles and turns over.  The chair's seat is as high as his knees,
       so his feet are on the floor. */
    Rigs.register('beanstalk_giant', function (spec) {
      var grumble = -99, stir = 0, G = 9.0, SEAT = 0.5 * G;
      return {
        radius: 160,
        event: function (kind, msg, c) {
          if (kind === 'cp' && msg && msg.finish && msg.place === 1) {
            grumble = Rigs.clock();
            if (c && c.sound) c.sound('ss_beanstalk_snore', spec.p, 0.9);
          }
        },
        update: function (dt, t, c) { stir = Rigs.approach(stir, twistOn(c) ? 1 : 0, 1.2, dt); },
        draw: function (pen, t, c) {
          var f = frame(spec.p, spec.yaw || 0, 1);
          var breathe = Math.sin(t * 0.8) * (1 - stir), since = Rigs.clock() - grumble;
          var turn = since < 4 ? Math.sin(since / 4 * Math.PI) * 0.35 : 0;
          // his great chair
          pen.part(f, 'box', [0, SEAT / 2, -2], [22, SEAT, 16], '#7a4a22');
          pen.part(f, 'box', [0, SEAT + 15.75, -10.5], [24, 31.5, 3], '#7a4a22');
          pen.part(f, 'box', [0, SEAT + 32.3, -10.5], [26, 2, 3.6], '#5a3418');
          var M = global.Mannequin, F = global.SkySprintFolk;
          if (!M || !F) return;
          // sat with his knees at the front of the seat, his back to the chair
          var me = child(f, [0, 0, 6 - G], 0, 0, 0);
          var bang = stir > 0.5 ? Math.max(0, Math.sin(t * 6)) : 0;
          var o = { sit: 'chair', seat: SEAT / G, scale: G, t: t, ll: 0, rl: 0,
                    lean: -0.1 + stir * 0.52 + breathe * 0.015, twist: turn, sway: turn * 0.3,
                    nod: 0.5 * (1 - stir) - 0.12 * stir + breathe * 0.03, tilt: 0.22 * (1 - stir), turn: turn * 1.5,
                    hat: F.HATS.nightcap, hatColour: '#c8502a' };
          if (stir > 0.05) {
            // over the end of his table (its top 10.5 up, its end 12 ahead),
            // the left hand flat on it and the right fist banging
            var r = F.trunk([-4.2 / G, (10.5 + 0.6 + bang * 2.2) / G, (16.5 - 6 + G) / G], o);
            var l = F.trunk([4.6 / G, 10.9 / G, (16 - 6 + G) / G], o);
            var rest = F.trunk([-0.75, SEAT / G + 0.62, 0.95], o), restL = F.trunk([0.75, SEAT / G + 0.62, 0.95], o);
            o.aimR = [rest[0] + (r[0] - rest[0]) * stir, rest[1] + (r[1] - rest[1]) * stir, rest[2] + (r[2] - rest[2]) * stir];
            o.aimL = [restL[0] + (l[0] - restL[0]) * stir, restL[1] + (l[1] - restL[1]) * stir, restL[2] + (l[2] - restL[2]) * stir];
          } else {
            // his hands on his knees
            o.aimR = F.trunk([-0.75, SEAT / G + 0.62, 0.95], o);
            o.aimL = F.trunk([0.75, SEAT / G + 0.62, 0.95], o);
          }
          var fr = F.person(pen, me, o);
          // snoring: Z's drifting up off him while he sleeps
          if (fr && stir < 0.3) {
            var top = Rigs.point(fr.head, [0.9, 1.4, 0.7]);
            for (var z = 0; z < 3; z++) {
              var u = (t * 0.3 + z / 3) % 1;
              var zp = [top[0] + u * 3, top[1] + 2 + u * 14, top[2] + Math.sin(u * 6) * 2];
              var zf = frame(zp, spec.yaw || 0, 1 + u * 1.5);
              pen.part(zf, 'box', [0, 0.8, 0], [1.6, 0.3, 0.2], '#ffffff', { a: 1 - u });
              pen.part(zf, 'box', [0, 0, 0], [0.3, 1.8, 0.2], '#ffffff', { a: 1 - u, rz: 0.7 });
              pen.part(zf, 'box', [0, -0.8, 0], [1.6, 0.3, 0.2], '#ffffff', { a: 1 - u });
            }
          }
        }
      };
    });

    Rigs.register('beanstalk_goose', function (spec) {
      var eggs = [], honk = 0;
      return {
        radius: 70,
        event: function (kind, msg, c) {
          if (kind === 'cp' && msg && msg.finish) {
            eggs.push(Rigs.clock()); if (eggs.length > 6) eggs.shift();
            honk = 1;
            if (c && c.sound) c.sound('ss_beanstalk_honk', spec.p, 0.7);
          }
        },
        update: function (dt) { honk = Math.max(0, honk - dt * 1.2); },
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw || 0, 1.1), flap = honk * Math.sin(t * 20) * 0.6;
          pen.part(f, 'sph', [0, 1.4, 0], [3.0, 2.4, 4.0], GOLD, { m: 'metal' });
          pen.part(f, 'cone', [0, 1.8, -2.0], [1.2, 1.4, 1.2], GOLD, { m: 'metal', rx: -1.2 });
          var neck = child(f, [0, 2.2, 1.5], -0.3 - honk * 0.4 + Math.sin(t * 0.9) * 0.1, 0, 0);
          pen.part(neck, 'cyl', [0, 1.4, 0], [0.8, 2.8, 0.8], GOLD, { m: 'metal' });
          pen.part(neck, 'sph', [0, 3.0, 0.3], [1.3, 1.2, 1.5], GOLD, { m: 'metal' });
          pen.part(neck, 'cone', [0, 3.0, 1.2], [0.5, 0.9, 0.4], '#ff8a1a', { rx: Math.PI / 2 });
          for (var e = -1; e <= 1; e += 2) {
            pen.part(neck, 'sph', [e * 0.5, 3.3, 0.8], [0.25, 0.25, 0.2], INK);
            pen.part(child(f, [e * 1.4, 1.8, 0], 0, 0, e * (0.2 + flap)), 'box', [e * 0.6, 0, -0.3], [1.2, 0.3, 2.8], '#f0b020', { m: 'metal' });
          }
          // her golden eggs, one for each racer home
          eggs.forEach(function (at, i) {
            var age = Rigs.clock() - at, drop = age < 0.5 ? (1 - age / 0.5) * 1.5 : 0;
            var a = i * 1.1 + 0.4;
            pen.part(frame([spec.p[0] + Math.cos(a) * 2.0, spec.p[1] + 0.5 + drop, spec.p[2] + Math.sin(a) * 2.0], 0, 1), 'sph',
                     [0, 0, 0], [0.9, 1.2, 0.9], '#ffd84a', { m: 'metal' });
          });
        }
      };
    });

    Rigs.register('beanstalk_coins', function (spec) {
      var seed = spec.seed || 0;
      return {
        radius: 50,
        draw: function (pen, t) {
          var f = frame(spec.p, seed, 1);
          for (var k = 0; k < 9; k++) {
            pen.part(f, 'cyl', [hash(k + seed) * 3 - 1.5, 0.15 + (k % 3) * 0.2, hash(k * 3 + seed) * 2 - 1], [1.0, 0.18, 1.0], GOLD, { m: 'metal', rx: (k % 4) * 0.2 });
          }
          var u = (t * 0.25 + hash(seed)) % 1, rx = u * 7;
          var g = child(frame([spec.p[0] + rx * Math.cos(seed), spec.p[1] + 0.5, spec.p[2] + rx * Math.sin(seed)], seed, 1), [0, 0, 0], 0, 0, Math.PI / 2);
          pen.part(child(g, [0, 0, 0], 0, t * 8, 0), 'cyl', [0, 0, 0], [1.0, 0.18, 1.0], GOLD, { m: 'metal', a: u < 0.9 ? 1 : (1 - u) * 10 });
          var tw = Math.sin(t * 5 + seed);
          if (tw > 0.6) pen.part(f, 'box', [0, 1.0, 0], [0.4 * tw, 0.4 * tw, 0.4 * tw], '#ffffff', { m: 'neon', ry: t });
        }
      };
    });

    Rigs.register('beanstalk_fire', function (spec) {
      return {
        radius: 60,
        draw: function (pen, t) {
          var f = frame(spec.p, 0, 1);
          for (var l = -1; l <= 1; l++) pen.part(f, 'cyl', [l * 1.2, 0.5, 0], [1.0, 5.0, 1.0], '#5a3418', { rz: Math.PI / 2, ry: l * 0.5 });
          for (var k = 0; k < 6; k++) {
            var fl = 0.6 + 0.4 * Math.sin(t * 9 + k * 1.7);
            pen.part(f, 'cone', [(k - 2.5) * 0.8, 1.6 + fl, Math.sin(k) * 0.3], [1.4, 2.4 + fl * 2, 1.4], k % 2 ? '#ff8a1a' : '#ffd23a', { m: 'neon', a: 0.9 });
          }
          for (var e = 0; e < 4; e++) {
            var u = (t * 0.6 + e / 4) % 1;
            pen.part(f, 'box', [Math.sin(e * 2 + t) * 1.5, 3 + u * 5, 0], [0.2, 0.2, 0.2], '#ffb84a', { m: 'neon', a: 1 - u });
          }
        }
      };
    });

    Rigs.register('beanstalk_mouse', function (spec) {
      var run = 0, seed = spec.seed || 0, squeaked = 0;
      return {
        radius: 40,
        update: function (dt, t, c) {
          var who = near(c, spec.p, 12, 6);
          run = Rigs.approach(run, who ? 1 : 0, 0.8, dt);
          if (who && !squeaked && c.sound) { c.sound('ss_beanstalk_squeak', spec.p, 0.6); squeaked = 1; }
          if (!who) squeaked = 0;
        },
        draw: function (pen, t) {
          // the mouse hole in the wall, and the mouse sniffing at it or off along the wall
          pen.part(frame([spec.p[0], spec.p[1] + 0.8, spec.p[2] + 0.92], 0, 1), 'box', [0, 0, 0], [1.6, 1.6, 0.1], '#1a1410');
          var x = run * Math.sin(Math.min(1, run) * Math.PI) * 9;
          var f = frame([spec.p[0] - x, spec.p[1], spec.p[2] - 0.3], -Math.PI / 2, 1);
          pen.part(f, 'sph', [0, 0.45, 0], [0.9, 0.8, 1.4], '#9a9aa4');
          pen.part(f, 'sph', [0, 0.6, 0.7], [0.6, 0.6, 0.7], '#9a9aa4');
          for (var e = -1; e <= 1; e += 2) pen.part(f, 'sph', [e * 0.35, 0.95, 0.6], [0.45, 0.45, 0.12], '#f4b0b8');
          pen.part(f, 'sph', [0, 0.6, 1.08], [0.15, 0.15, 0.15], '#f4b0b8');
          pen.part(f, 'box', [0, 0.35, -1.2], [0.08, 0.08, 1.4], '#c8a0a8', { ry: Math.sin(t * 6) * 0.4 });
        }
      };
    });

    Rigs.register('beanstalk_candle', function (spec) {
      return {
        radius: 50,
        draw: function (pen, t) {
          var fl = 0.8 + 0.2 * Math.sin(t * 13) + 0.1 * Math.sin(t * 29);
          var f = frame(spec.p, 0, 1);
          pen.part(f, 'sph', [Math.sin(t * 7) * 0.05, 0.5, 0], [0.5 * fl, 1.1 * fl, 0.5 * fl], '#ffd27a', { m: 'neon' });
          pen.part(f, 'sph', [0, 0.45, 0], [1.6 * fl, 1.6 * fl, 1.6 * fl], '#fff0b0', { m: 'neon', a: 0.15 });
        }
      };
    });
  }

  // =============================================================== sounds
  var GA = global.GameAudio;
  if (GA && GA.register) {
    GA.register('ss_beanstalk_stomp', function (vol) {
      this.tone({ type: 'sine', freq: 62, freqEnd: 30, dur: 0.55, gain: 0.32 * vol });
      this.noise({ filter: 'lowpass', freq: 420, freqEnd: 80, dur: 0.4, gain: 0.22 * vol });
    });
    GA.register('ss_beanstalk_pop', function (vol) {
      this.tone({ type: 'sine', freq: 260, freqEnd: 900, dur: 0.12, gain: 0.16 * vol });
      this.noise({ filter: 'bandpass', freq: 1800, dur: 0.06, gain: 0.12 * vol });
      this.later(90, function () { this.tone({ type: 'triangle', freq: 660, freqEnd: 1320, dur: 0.25, gain: 0.06 * vol }); });
    });
    GA.register('ss_beanstalk_moo', function (vol) {
      this.tone({ type: 'sawtooth', freq: 150, freqEnd: 120, dur: 0.9, gain: 0.08 * vol });
      this.tone({ type: 'sine', freq: 300, freqEnd: 230, dur: 0.9, gain: 0.05 * vol });
    });
    GA.register('ss_beanstalk_honk', function (vol) {
      [0, 180].forEach(function (ms) {
        this.later(ms, function () { this.tone({ type: 'square', freq: 520, freqEnd: 470, dur: 0.14, gain: 0.07 * vol }); });
      }, this);
      this.later(380, function () {
        [1046.5, 1318.5, 1568].forEach(function (f, i) {
          this.later(i * 60, function () { this.tone({ type: 'sine', freq: f, dur: 0.3, gain: 0.05 * vol }); });
        }, this);
      });
    });
    GA.register('ss_beanstalk_snore', function (vol) {
      this.noise({ filter: 'lowpass', freq: 300, freqEnd: 600, dur: 1.0, gain: 0.16 * vol });
      this.tone({ type: 'sawtooth', freq: 70, freqEnd: 90, dur: 1.0, gain: 0.08 * vol });
      this.later(1100, function () { this.noise({ filter: 'bandpass', freq: 900, freqEnd: 400, dur: 0.8, gain: 0.08 * vol }); });
    });
    GA.register('ss_beanstalk_squeak', function (vol) {
      [0, 120, 200].forEach(function (ms, i) {
        this.later(ms, function () { this.tone({ type: 'sine', freq: 2400 + i * 300, freqEnd: 2900 + i * 300, dur: 0.06, gain: 0.05 * vol }); });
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
    var leafShape = function (ctx, x, y, s, rot, col) {
      ctx.save(); ctx.translate(x, y); ctx.rotate(rot);
      ctx.fillStyle = col; ctx.beginPath(); ctx.moveTo(0, 0);
      ctx.quadraticCurveTo(s * 0.6, -s * 0.5, s * 1.4, 0); ctx.quadraticCurveTo(s * 0.6, s * 0.5, 0, 0); ctx.fill();
      ctx.strokeStyle = 'rgba(30,90,30,0.6)'; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(s * 1.3, 0); ctx.stroke();
      ctx.restore();
    };

    Intro.register('ss_beanstalk', {
      name: "The Giant's Beanstalk",
      tagline: 'Climb the leaves, swing the vine, ride the pea pod -- and mind the giant’s boots.',
      accent: '#8ad84a',
      cues: [[0.3, 'ss_beanstalk_moo', 0.5], [1.2, 'ss_beanstalk_pop', 0.8], [2.2, 'ss_beanstalk_stomp', 0.8],
             [3.0, 'ss_beanstalk_stomp', 0.9], [3.8, 'ss_twist_fee_fi_fo_fum', 0.4]],
      shakes: [[2.3, 6, 0.3], [3.05, 8, 0.35]], tagY: 640, tagAt: 3.3,
      setup: function (r) {
        var d = { clouds: [], leaves: [] };
        for (var c = 0; c < 9; c++) d.clouds.push([between(r, -200, VW + 200), between(r, 100, 300), between(r, 0.8, 1.6)]);
        for (var l = 0; l < 14; l++) d.leaves.push([between(r, 0, 1), between(r, 0.8, 1.3), between(r, 0, 6)]);
        return d;
      },
      draw: function (ctx, t, d) {
        var sky = ctx.createLinearGradient(0, 0, 0, VH);
        sky.addColorStop(0, '#2a7ae8'); sky.addColorStop(1, '#e8f4ff');
        ctx.fillStyle = sky; ctx.fillRect(0, 0, VW, VH);
        additive(ctx, function () { dot(ctx, '#fff8d8', 260, 160, 220, 0.6); });
        // the castle on its cloud, high up on the right
        ctx.fillStyle = '#ffffff';
        [[1180, 330, 150], [1330, 350, 120], [1050, 360, 100], [1450, 340, 90]].forEach(function (c) {
          ctx.beginPath(); ctx.arc(c[0], c[1], c[2], 0, Math.PI * 2); ctx.fill();
        });
        ctx.fillStyle = '#a8a8b4'; ctx.fillRect(1080, 170, 300, 160);
        ctx.fillStyle = '#7a7a88'; ctx.fillRect(1060, 110, 60, 220); ctx.fillRect(1340, 110, 60, 220);
        ctx.fillStyle = '#3a5a9a';
        [[1090, 110], [1370, 110]].forEach(function (p) { ctx.beginPath(); ctx.moveTo(p[0] - 40, p[1]); ctx.lineTo(p[0], p[1] - 70); ctx.lineTo(p[0] + 40, p[1]); ctx.fill(); });
        for (var m = 0; m < 7; m++) { ctx.fillStyle = '#a8a8b4'; ctx.fillRect(1100 + m * 40, 150, 24, 22); }
        ctx.fillStyle = '#3a2a1a'; roundRect(ctx, 1200, 240, 60, 90, 28); ctx.fill();
        // clouds drifting
        d.clouds.forEach(function (c) {
          var x = ((c[0] + t * 15 * c[2]) % (VW + 400)) - 200;
          ctx.fillStyle = 'rgba(255,255,255,0.9)';
          ctx.beginPath(); ctx.arc(x, c[1], 44 * c[2], 0, Math.PI * 2); ctx.arc(x + 50 * c[2], c[1] + 8, 34 * c[2], 0, Math.PI * 2);
          ctx.arc(x - 46 * c[2], c[1] + 10, 30 * c[2], 0, Math.PI * 2); ctx.fill();
        });
        // the beanstalk, growing up the screen as the scene opens
        var grow = seg(t, 0.2, 1.6);
        ctx.strokeStyle = '#3a9a2e'; ctx.lineWidth = 46; ctx.lineCap = 'round';
        ctx.beginPath();
        for (var k = 0; k <= 40; k++) {
          var u = k / 40 * grow, x = 560 + Math.sin(u * 9) * 70, y = 900 - u * 760;
          if (k === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
        }
        ctx.stroke();
        ctx.strokeStyle = '#5ac84a'; ctx.lineWidth = 14;
        ctx.beginPath();
        for (var k2 = 0; k2 <= 40; k2++) {
          var u2 = k2 / 40 * grow, x2 = 560 + Math.sin(u2 * 9) * 70 + Math.cos(u2 * 30) * 18, y2 = 900 - u2 * 760;
          if (k2 === 0) ctx.moveTo(x2, y2); else ctx.lineTo(x2, y2);
        }
        ctx.stroke(); ctx.lineCap = 'butt';
        d.leaves.forEach(function (l, i) {
          if (l[0] > grow) return;
          var x = 560 + Math.sin(l[0] * 9) * 70, y = 900 - l[0] * 760, side = i % 2 ? 1 : -1;
          leafShape(ctx, x, y, 70 * l[1], side > 0 ? -0.3 + Math.sin(t * 2 + l[2]) * 0.08 : Math.PI + 0.3 + Math.sin(t * 2 + l[2]) * 0.08,
                    i % 3 ? '#5ac84a' : '#4ab03a');
        });
        // a racer climbing it, leaf to leaf
        var cu = seg(t, 1.4, 3.4);
        racer(ctx, 560 + Math.sin(cu * 0.6 * 9) * 70 + 60, 820 - cu * 460, 0.55, t, 0, cu > 0 && cu < 1);
        // the giant's boot coming down out of the sky
        var bu = seg(t, 1.9, 2.3), stomp = t > 2.3 && t < 3.0 ? 0 : 1 - bu;
        var by = lerp(-300, 520, bu) - (t > 3.0 ? Math.min(1, (t - 3.0) / 0.5) * 820 : 0);
        ctx.fillStyle = '#3a5a9a'; ctx.fillRect(1290, by - 600, 170, 560);
        ctx.fillStyle = '#6a3a1e'; roundRect(ctx, 1240, by - 60, 260, 120, 30); ctx.fill();
        ctx.fillStyle = '#2a1a10'; ctx.fillRect(1230, by + 50, 280, 24);
        if (t > 2.3 && t < 3.0) {
          ctx.strokeStyle = 'rgba(255,255,255,0.8)'; ctx.lineWidth = 6;
          for (var sl = 0; sl < 6; sl++) {
            var sa = sl / 6 * Math.PI; ctx.beginPath(); ctx.moveTo(1370 + Math.cos(sa) * 160, by + 74 - Math.sin(sa) * 30);
            ctx.lineTo(1370 + Math.cos(sa) * 220, by + 74 - Math.sin(sa) * 60); ctx.stroke();
          }
        }
        void stomp;
      },
      title: function (ctx, t, d, run) {
        // a leaf-green banner unrolling, FEE-FI-FO-FUM stamped under it
        var at = 1.0, k = outBack(seg(t, at, at + 0.5), 1.3);
        ctx.save();
        ctx.translate(VW / 2 + 40, 190 - (1 - k) * 420);
        ctx.rotate(0.02 + wobble(t, at + 0.5, 0.03, 6, 2.0));
        ctx.globalAlpha = run.alpha;
        ctx.fillStyle = '#2e7a26'; roundRect(ctx, -560, -100, 1120, 200, 40); ctx.fill();
        ctx.fillStyle = '#4aa83a'; roundRect(ctx, -540, -82, 1080, 164, 32); ctx.fill();
        for (var v = 0; v < 8; v++) leafShape(ctx, -520 + v * 150, 96, 46, 0.3 + (v % 2) * 2.5, '#5ac84a');
        ctx.font = 'bold 26px ' + HEAVY; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.fillStyle = '#e8ffd8'; ctx.fillText('SKY SPRINT', 0, -52);
        titleText(ctx, (run.info.name || "The Giant's Beanstalk").toUpperCase(), 0, 20, 1000, 84, '#ffe85a', '#1e4a16', 10);
        ctx.restore();
        var fu = seg(t, 2.3, 2.6);
        if (fu > 0) {
          ctx.save(); ctx.globalAlpha = run.alpha * Math.min(1, fu * 2);
          ctx.translate(VW / 2 + 40, 340); ctx.rotate(-0.04); ctx.scale(0.6 + 0.4 * outBack(fu, 2), 0.6 + 0.4 * outBack(fu, 2));
          ctx.font = 'bold 56px ' + HEAVY; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
          ctx.fillStyle = '#5a1a1a'; ctx.fillText('FEE-FI-FO-FUM!', 4, 4); ctx.fillStyle = '#ffd23a'; ctx.fillText('FEE-FI-FO-FUM!', 0, 0);
          ctx.restore();
        }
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
    Thumbs.registerWorld('ss_beanstalk', {
      sky: { top: '#3a8ae8', horizon: '#e8f4ff', sun: [0.4, 0.8, 0.4], clouds: 0.8, tint: '#fffaf0' },
      camera: [[30, 20, 34], [2, 10, -8], 56],
      build: function (parts, k) {
        for (var i = 0; i < 24; i++) {
          var a = Math.sin(i * 12.9898) * 43758.5453, f = a - Math.floor(a);
          var b2 = Math.sin(i * 78.233) * 12345.678, g = b2 - Math.floor(b2);
          k.shape('sph', [(f - 0.5) * 260, -20 + (i % 3), (g - 0.5) * 160 - 20], [26, 7, 18], '#ffffff');
        }
        // the beanstalk, leaves spiralling up it
        k.shape('cyl', [-6, 10, -8], [7, 44, 7], '#4aa83a');
        for (var l = 0; l < 7; l++) {
          var la = Math.PI - l * Math.PI / 4;
          var lx = -6 + Math.cos(la) * 9, lz = -8 + Math.sin(la) * 9, ly = -6 + l * 3.4;
          k.box([lx, ly, lz], [5, 0.8, 5], '#5ac84a', { st: 1 });
          k.shape('leaf', [lx, ly - 0.3, lz], [6.6, 0.4, 7.4], '#3a9a2e', { r: [0, -la, 0] });
        }
        // the cloud land, a giant's boot coming down on it
        k.box([14, 14, -10], [22, 1.2, 16], '#f8fbff', { st: 1 });
        k.box([16, 22, -12], [5, 3, 9], '#6a3a1e');
        k.box([16, 20.6, -12], [5.4, 0.6, 9.4], '#2a1a10');
        k.shape('cyl', [16, 40, -14], [6, 34, 6], '#3a5a9a');
        // the giant's castle up on the cloud behind
        k.box([20, 22.5, -24], [20, 16, 4], '#a8a8b4');
        for (var ct = -1; ct <= 1; ct += 2) {
          k.shape('cyl', [20 + ct * 11, 24, -24], [5, 20, 5], '#8a8a98');
          k.shape('cone', [20 + ct * 11, 36, -24], [6, 5, 6], '#3a5a9a');
        }
        for (var cm = 0; cm < 5; cm++) k.box([12 + cm * 4, 31.5, -24], [2, 2, 4.4], '#8a8a98');
        k.box([20, 17.5, -21.9], [4, 6, 0.4], '#3a2a1a');
        who(k, -6, 1, 1.2, 'red', { y: 1.2, anim: 'run', time: 0.25 });
        who(k, 3, -8, -2.0, 'blue', { y: 9.6, anim: 'jump', time: 0.5 });
        who(k, 12, -6, -1.2, 'red', { y: 14.6, anim: 'run', time: 0.3 });
      }
    });
  }
})(window);
