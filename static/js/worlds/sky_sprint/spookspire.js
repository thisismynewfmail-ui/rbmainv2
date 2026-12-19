/* Spook Spire (app/game/maps/events/sky_sprint/spookspire.py): a haunted
   tower in the clouds at midnight.  This script carries the course's moving
   scenery, its arrival scene and its world-page picture:

     spookspire_lantern   a jack-o'-lantern's face, a hanging lantern or a
                          lamp, flickering
     spookspire_hands     hands reaching up out of the graveyard (they wave
                          at whoever passes)
     spookspire_fog       ground mist drifting over the graves
     spookspire_scarecrow the scarecrow in the pumpkin patch, its head
                          turning to watch whoever hops the pumpkins
     spookspire_raven     a raven on a headstone, turning its head, cawing
     spookspire_owl       an owl in a dead tree, blinking, hooting
     spookspire_candles   candles guttering in a row, or a ring
     spookspire_skeleton  a skeleton sitting up in its sarcophagus -- and
                          dancing a jig in the witching hour
     spookspire_cobweb    a cobweb in a corner, its spider going up and down
     spookspire_cat       a black cat on the crypt wall (it arches and hisses)
     spookspire_cauldron  a witch's cauldron bubbling
     spookspire_clock     the tower clock, at a minute to midnight -- the
                          twist strikes twelve
     spookspire_portrait  a portrait whose eyes follow the nearest racer
     spookspire_vane      the bat weathervane on the spire's tip
     spookspire_bell      the belfry's bell, swinging and tolling
     spookspire_stars     the stars
     spookspire_moon      a great moon, bats crossing it
     spookspire_bats      a colony of bats wheeling round
     spookspire_witch     a witch on her broomstick circling the spire
     spookspire_ghost     a ghost drifting about (one in the vault says boo)
     spookspire_wisps     will-o'-the-wisps bobbing in the dark */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2;
  var GLOW = '#ffc84a', ECTO = '#6aff8a', BONE = '#e8e0c8', INK = '#1a1a24', SHEET = '#f0f6ff', PURPLE_BAND = '#8a3ad8';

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
    var flicker = function (t, seed) {
      return 0.75 + 0.15 * Math.sin(t * 11 + seed * 3.1) + 0.1 * Math.sin(t * 27 + seed);
    };

    /* A bat (f at its middle, facing +z), wings beating at ``beat``. */
    var bat = function (pen, f, t, beat, s) {
      var flap = Math.sin(t * beat) * 0.9;
      pen.part(f, 'sph', [0, 0, 0], [0.7 * s, 0.6 * s, 1.0 * s], '#1a1420');
      pen.part(f, 'box', [-0.2 * s, 0.35 * s, 0.35 * s], [0.12 * s, 0.4 * s, 0.1 * s], '#1a1420');
      pen.part(f, 'box', [0.2 * s, 0.35 * s, 0.35 * s], [0.12 * s, 0.4 * s, 0.1 * s], '#1a1420');
      for (var side = -1; side <= 1; side += 2) {
        var w = child(f, [side * 0.3 * s, 0, 0], 0, 0, side * flap);
        pen.part(w, 'box', [side * 0.9 * s, 0, 0], [1.8 * s, 0.08 * s, 0.9 * s], '#2a1a30');
        pen.part(w, 'box', [side * 1.7 * s, -0.1 * s, -0.2 * s], [0.8 * s, 0.08 * s, 0.6 * s], '#2a1a30');
      }
      pen.part(f, 'box', [-0.15 * s, 0.1 * s, 0.5 * s], [0.08 * s, 0.08 * s, 0.04 * s], '#ff3a3a', { m: 'neon' });
      pen.part(f, 'box', [0.15 * s, 0.1 * s, 0.5 * s], [0.08 * s, 0.08 * s, 0.04 * s], '#ff3a3a', { m: 'neon' });
    };

    /* A ghost's sheet (f at its head, facing +z), its hem fluttering. */
    var ghostShape = function (pen, f, t, seed, a, s) {
      var o = { a: a, m: 'glass' };
      pen.part(f, 'sph', [0, 0, 0], [2.2 * s, 2.2 * s, 2.2 * s], SHEET, o);
      pen.part(f, 'cone', [0, -1.7 * s, 0], [2.8 * s, 2.6 * s, 2.8 * s], SHEET, o);
      for (var k = 0; k < 6; k++) {
        var a2 = k / 6 * TAU + t * 2;
        pen.part(f, 'sph', [Math.cos(a2) * 1.2 * s, -3.0 * s + Math.sin(t * 6 + k + seed) * 0.2 * s, Math.sin(a2) * 1.2 * s],
                 [0.7 * s, 0.7 * s, 0.7 * s], SHEET, o);
      }
      pen.part(f, 'sph', [-0.45 * s, 0.2 * s, 0.95 * s], [0.4 * s, 0.62 * s, 0.25 * s], INK);
      pen.part(f, 'sph', [0.45 * s, 0.2 * s, 0.95 * s], [0.4 * s, 0.62 * s, 0.25 * s], INK);
      pen.part(f, 'sph', [0, -0.5 * s, 1.0 * s], [0.5 * s, 0.6 * s, 0.25 * s], INK);
      for (var side = -1; side <= 1; side += 2) {
        pen.part(child(f, [side * 1.0 * s, -0.8 * s, 0], 0, 0, side * (0.9 + Math.sin(t * 3 + seed) * 0.3)), 'box',
                 [side * 0.6 * s, 0, 0], [1.2 * s, 0.5 * s, 0.6 * s], SHEET, o);
      }
    };

    // ------------------------------------------------------ the graveyard
    Rigs.register('spookspire_lantern', function (spec) {
      var style = spec.style || 'face', seed = spec.seed || 0;
      return {
        radius: 40,
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw || 0, 1), fl = flicker(t, seed);
          if (style === 'face') {
            // a jack-o'-lantern's carved face on the side of a pumpkin
            var o = { m: 'neon', a: fl };
            pen.part(f, 'box', [-0.9, 0.7, 0.1], [0.9, 0.7, 0.2], GLOW, o);
            pen.part(f, 'box', [0.9, 0.7, 0.1], [0.9, 0.7, 0.2], GLOW, o);
            pen.part(f, 'box', [0, 0.1, 0.1], [0.4, 0.4, 0.2], GLOW, o);
            for (var k = 0; k < 5; k++) {
              pen.part(f, 'box', [-1.2 + k * 0.6, -0.9 + (k % 2) * 0.2, 0.1], [0.5, 0.5 + (k % 2) * 0.3, 0.2], GLOW, o);
            }
            if (pen.near) pen.part(f, 'sph', [0, 0, 0.8], [3.4, 3.0, 1.4], '#ff9a2a', { a: 0.12 * fl, m: 'neon' });
          } else {
            var swing = style === 'hang' ? Math.sin(t * 1.3 + seed) * 0.12 : 0;
            var g = child(f, [0, 0, 0], swing, 0, swing * 0.5);
            if (style === 'hang') pen.part(g, 'box', [0, 0.7, 0], [0.08, 1.0, 0.08], '#2a2a32');
            pen.part(g, 'box', [0, 0, 0], [0.9, 1.2, 0.9], '#2a2a32', { m: 'metal' });
            pen.part(g, 'box', [0, 0, 0], [0.7, 0.9, 0.95], GLOW, { m: 'neon', a: fl });
            pen.part(g, 'box', [0, 0, 0], [0.95, 0.9, 0.7], GLOW, { m: 'neon', a: fl });
            pen.part(g, 'cone', [0, 0.85, 0], [1.1, 0.5, 1.1], '#2a2a32', { m: 'metal' });
            if (pen.near) pen.part(g, 'sph', [0, 0, 0], [3.4, 3.4, 3.4], '#ffb84a', { a: 0.1 * fl, m: 'neon' });
          }
        }
      };
    });

    Rigs.register('spookspire_hands', function (spec) {
      var n = spec.n || 6, W = spec.w || 8, D = spec.d || 40, wave = 0;
      return {
        radius: D / 2 + 40,
        update: function (dt, t, c) { wave = Rigs.approach(wave, near(c, spec.p, D / 2, 10) ? 1 : 0, 2, dt); },
        draw: function (pen, t) {
          for (var i = 0; i < n; i++) {
            var x = spec.p[0] + (hash(i * 3.3) - 0.5) * W, z = spec.p[2] + (hash(i * 7.1) - 0.5) * D;
            var rise = 0.6 + 0.4 * Math.sin(t * 0.7 + i * 1.9);
            var f = frame([x, spec.p[1], z], hash(i) * TAU, 1);
            pen.part(f, 'box', [0, 0.05, 0], [1.6, 0.1, 1.6], '#3a2e2a');
            var arm = child(f, [0, 0, 0], Math.sin(t * 2 + i) * 0.2 * (1 + wave), 0, Math.sin(t * 1.3 + i) * 0.2);
            pen.part(arm, 'box', [0, 0.9 * rise, 0], [0.5, 1.8 * rise, 0.5], '#7a9a6a');
            var hand = child(arm, [0, 1.9 * rise, 0], 0, 0, Math.sin(t * 6 + i) * 0.5 * wave);
            pen.part(hand, 'box', [0, 0.25, 0], [0.7, 0.5, 0.3], '#7a9a6a');
            for (var k = 0; k < 4; k++) pen.part(hand, 'box', [-0.27 + k * 0.18, 0.72, 0], [0.12, 0.5, 0.12], '#7a9a6a');
          }
        }
      };
    });

    Rigs.register('spookspire_fog', function (spec) {
      var W = spec.w || 30, D = spec.d || 30;
      return {
        radius: Math.max(W, D) + 60,
        draw: function (pen, t) {
          if (!pen.near) return;
          for (var i = 0; i < 16; i++) {
            var u = ((hash(i * 2.7) + t * 0.01 * (1 + hash(i))) % 1) - 0.5;
            var x = spec.p[0] + u * W, z = spec.p[2] + (hash(i * 9.1) - 0.5) * D;
            var s = 6 + hash(i * 4.4) * 6;
            pen.part(frame([x, spec.p[1] + 0.6, z], 0, 1), 'sph', [0, 0, 0], [s, 1.2, s * 0.8], '#c8c8e8',
                     { a: 0.12 + 0.06 * Math.sin(t + i), m: 'glass' });
          }
        }
      };
    });

    Rigs.register('spookspire_raven', function (spec) {
      var cawed = -9;
      return {
        radius: 40,
        update: function (dt, t, c) {
          if (t - cawed > 5 && near(c, spec.p, 14, 10)) { cawed = t; if (c && c.sound) c.sound('ss_spookspire_caw', spec.p, 0.6); }
        },
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw || 0, 1), age = t - cawed;
          var look = Math.sin(t * 0.8) > 0.6 ? 0.9 : (Math.sin(t * 0.8) < -0.6 ? -0.9 : 0);
          pen.part(f, 'sph', [0, 0.5, 0], [0.9, 0.9, 1.5], '#141018');
          pen.part(f, 'box', [0, 0.4, -0.9], [0.5, 0.1, 0.9], '#141018', { rx: 0.3 });
          pen.part(f, 'box', [-0.15, 0, 0.1], [0.08, 0.3, 0.08], '#3a3a3a');
          pen.part(f, 'box', [0.15, 0, 0.1], [0.08, 0.3, 0.08], '#3a3a3a');
          var h = child(f, [0, 1.1, 0.55], age < 0.6 ? -0.4 : 0, look, 0);
          pen.part(h, 'sph', [0, 0, 0], [0.6, 0.6, 0.65], '#141018');
          pen.part(h, 'cone', [0, -0.05, 0.5], [0.22, 0.6, 0.22], '#2a2a2a', { rx: Math.PI / 2 });
          pen.part(h, 'box', [-0.2, 0.1, 0.2], [0.08, 0.08, 0.08], '#ffd23a', { m: 'neon' });
          pen.part(h, 'box', [0.2, 0.1, 0.2], [0.08, 0.08, 0.08], '#ffd23a', { m: 'neon' });
          var flap = age < 1 ? Math.sin(age * 30) * 0.6 : 0;
          pen.part(child(f, [-0.45, 0.6, 0], 0, 0, flap), 'box', [-0.1, 0, -0.1], [0.15, 0.6, 1.2], '#1a1420');
          pen.part(child(f, [0.45, 0.6, 0], 0, 0, -flap), 'box', [0.1, 0, -0.1], [0.15, 0.6, 1.2], '#1a1420');
        }
      };
    });

    Rigs.register('spookspire_owl', function (spec) {
      var hooted = -9;
      return {
        radius: 40,
        update: function (dt, t, c) {
          if (t - hooted > 12 && Math.sin(t * 0.21) > 0.995) { hooted = t; if (c && c.sound) c.sound('ss_spookspire_hoot', spec.p, 0.5); }
        },
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw || 0, 1);
          var blink = (t % 4) < 0.15 ? 0.1 : 1, turn = Math.sin(t * 0.4) * 1.2;
          pen.part(f, 'sph', [0, 0.8, 0], [1.4, 1.8, 1.3], '#6a5040');
          pen.part(f, 'sph', [0, 0.7, 0.35], [1.0, 1.3, 0.7], '#c8b090');
          var h = child(f, [0, 1.9, 0], 0, turn, 0);
          pen.part(h, 'sph', [0, 0, 0], [1.3, 1.1, 1.2], '#6a5040');
          pen.part(h, 'cyl', [-0.32, 0.05, 0.5], [0.55, 0.1, 0.55], '#ffd23a', { rx: Math.PI / 2, m: 'neon' });
          pen.part(h, 'cyl', [0.32, 0.05, 0.5], [0.55, 0.1, 0.55], '#ffd23a', { rx: Math.PI / 2, m: 'neon' });
          pen.part(h, 'box', [-0.32, 0.05, 0.56], [0.2, 0.3 * blink, 0.04], INK);
          pen.part(h, 'box', [0.32, 0.05, 0.56], [0.2, 0.3 * blink, 0.04], INK);
          pen.part(h, 'cone', [0, -0.15, 0.6], [0.2, 0.3, 0.2], '#d8a838', { rx: Math.PI });
          pen.part(h, 'cone', [-0.4, 0.6, 0], [0.3, 0.5, 0.3], '#6a5040');
          pen.part(h, 'cone', [0.4, 0.6, 0], [0.3, 0.5, 0.3], '#6a5040');
        }
      };
    });

    Rigs.register('spookspire_scarecrow', function (spec) {
      var turn = 0;
      return {
        radius: 50,
        update: function (dt, t, c) {
          // its head turns to watch whoever is hopping the pumpkins
          var who = near(c, spec.p, 30, 16), want = 0;
          if (who) {
            var dx = who.pos[0] - spec.p[0], dz = who.pos[2] - spec.p[2];
            want = Math.atan2(dx, dz) - (spec.yaw || 0);
            while (want > Math.PI) want -= TAU;
            while (want < -Math.PI) want += TAU;
            want = Math.max(-1.2, Math.min(1.2, want));
          }
          turn = Rigs.approach(turn, want, 2, dt);
        },
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw || 0, 1.2), sway = Math.sin(t * 0.9) * 0.04;
          var g = child(f, [0, 0, 0], 0, 0, sway);
          pen.part(g, 'box', [0, -0.6, 0.35], [2.0, 2.4, 0.9], '#8a3a2a');
          for (var k = 0; k < 3; k++) pen.part(g, 'box', [0, -1.4 + k * 0.8, 0.82], [2.04, 0.12, 0.04], '#3a1a12');
          pen.part(g, 'box', [-0.4, 0.1, 0.84], [0.5, 0.5, 0.04], '#4a6a8a');
          for (var side = -1; side <= 1; side += 2) {
            pen.part(g, 'box', [side * 2.0, 0.6, 0.35], [2.2, 0.7, 0.7], '#8a3a2a');
            pen.part(g, 'cone', [side * 3.3, 0.6, 0.35], [0.6, 0.8, 0.6], '#d8b850', { rz: -side * Math.PI / 2 });
          }
          pen.part(g, 'box', [-0.4, -2.3, 0.35], [0.7, 1.4, 0.7], '#3a4a6a');
          pen.part(g, 'box', [0.4, -2.3, 0.35], [0.7, 1.4, 0.7], '#3a4a6a');
          pen.part(g, 'cone', [0, -3.2, 0.35], [1.6, 0.8, 0.8], '#d8b850', { rx: Math.PI });
          var h = child(g, [0, 1.6, 0.35], 0, turn, Math.sin(t * 0.6) * 0.08);
          pen.part(h, 'sph', [0, 0, 0], [1.6, 1.6, 1.5], '#c8a878');
          pen.part(h, 'box', [-0.35, 0.15, 0.72], [0.3, 0.3, 0.06], '#ffc84a', { m: 'neon' });
          pen.part(h, 'box', [0.35, 0.15, 0.72], [0.3, 0.3, 0.06], '#ffc84a', { m: 'neon' });
          for (var m = 0; m < 5; m++) pen.part(h, 'box', [-0.4 + m * 0.2, -0.35 + (m % 2) * 0.08, 0.72], [0.12, 0.06, 0.04], '#2a1a10');
          pen.part(h, 'cyl', [0, 0.65, 0], [2.6, 0.14, 2.6], '#2a1a30');
          pen.part(h, 'cone', [0.1, 1.5, -0.1], [1.4, 1.9, 1.4], '#2a1a30', { rz: -0.25 });
          // a crow on its arm
          var crow = child(g, [2.6, 1.0, 0.35], 0, Math.sin(t * 0.5) * 0.8, 0);
          pen.part(crow, 'sph', [0, 0.4, 0], [0.6, 0.6, 1.0], '#141018');
          pen.part(crow, 'sph', [0, 0.85, 0.35], [0.45, 0.45, 0.45], '#141018');
          pen.part(crow, 'cone', [0, 0.82, 0.68], [0.16, 0.4, 0.16], '#3a3a3a', { rx: Math.PI / 2 });
        }
      };
    });

    // ------------------------------------------------------- the crypt
    Rigs.register('spookspire_candles', function (spec) {
      var n = spec.n || 4, spread = spec.spread || 6, seed = spec.p[0] * 0.3;
      return {
        radius: spread + 40,
        draw: function (pen, t) {
          for (var i = 0; i < n; i++) {
            var x, z;
            if (spec.ring) {
              var a = i / n * TAU;
              x = spec.p[0] + Math.cos(a) * spread * 0.5; z = spec.p[2] + Math.sin(a) * spread * 0.5;
            } else {
              x = spec.p[0] + (hash(i * 3.7 + seed) - 0.5) * spread * 0.6;
              z = spec.p[2] + (i / Math.max(1, n - 1) - 0.5) * spread * 2;
            }
            var h = 0.6 + hash(i * 5.1 + seed) * (spec.low ? 0.6 : 1.4);
            var f = frame([x, spec.p[1], z], 0, 1);
            pen.part(f, 'cyl', [0, h / 2, 0], [0.4, h, 0.4], '#f4ecd8');
            pen.part(f, 'cyl', [0, 0.05, 0], [0.7, 0.1, 0.7], '#d8d0b8');
            var fl = flicker(t, i + seed);
            pen.part(f, 'cone', [0, h + 0.25 * fl, 0], [0.22, 0.5 * fl, 0.22], '#ffd27a', { m: 'neon' });
            if (pen.near) pen.part(f, 'sph', [0, h + 0.25, 0], [1.4 * fl, 1.4 * fl, 1.4 * fl], '#ffb84a', { a: 0.12, m: 'neon' });
          }
        }
      };
    });

    Rigs.register('spookspire_skeleton', function (spec) {
      var seed = spec.seed || 0, rattled = -9;
      return {
        radius: 40,
        update: function (dt, t, c) {
          if (twistOn(c) && t - rattled > 3) { rattled = t; if (c && c.sound) c.sound('ss_spookspire_rattle', spec.p, 0.4); }
        },
        draw: function (pen, t, c) {
          var dance = twistOn(c), f = frame(spec.p, spec.yaw || 0, 0.8);
          var b = Math.sin(t * 8 + seed);
          // sitting up out of the box -- or up on its feet, jigging
          var body = child(f, [0, dance ? 2.2 + Math.abs(b) * 0.3 : 0.2, 0], dance ? 0 : -0.2 + Math.sin(t * 0.5 + seed) * 0.1,
                           dance ? b * 0.3 : 0, dance ? b * 0.15 : 0);
          pen.part(body, 'box', [0, 1.0, 0], [0.2, 1.8, 0.2], BONE);
          for (var k = 0; k < 4; k++) pen.part(body, 'box', [0, 0.7 + k * 0.32, 0.08], [1.2 - k * 0.12, 0.1, 0.45], BONE);
          pen.part(body, 'box', [0, 0.1, 0], [1.0, 0.3, 0.4], BONE);
          var head = child(body, [0, 2.3, 0], 0, Math.sin(t * 1.7 + seed) * 0.5, 0);
          pen.part(head, 'sph', [0, 0, 0], [1.1, 1.1, 1.1], BONE);
          pen.part(head, 'box', [-0.22, 0.05, 0.48], [0.25, 0.25, 0.1], INK);
          pen.part(head, 'box', [0.22, 0.05, 0.48], [0.25, 0.25, 0.1], INK);
          pen.part(head, 'box', [0, -0.35, 0.42], [0.5, 0.15, 0.1], INK);
          for (var side = -1; side <= 1; side += 2) {
            var arm = child(body, [side * 0.6, 1.9, 0], dance ? -1.2 + Math.sin(t * 8 + side) * 0.8 : -0.6, 0,
                            side * (dance ? 0.4 : 0.15 + Math.sin(t * 2 + side + seed) * 0.15));
            pen.part(arm, 'box', [0, -0.6, 0], [0.16, 1.2, 0.16], BONE);
            pen.part(arm, 'box', [0, -1.3, 0], [0.3, 0.25, 0.2], BONE);
            if (dance) {
              var leg = child(body, [side * 0.3, 0, 0], Math.sin(t * 8 + side * 1.6) * 0.7, 0, 0);
              pen.part(leg, 'box', [0, -1.0, 0], [0.18, 2.0, 0.18], BONE);
            }
          }
        }
      };
    });

    Rigs.register('spookspire_cobweb', function (spec) {
      var s = spec.s || 1;
      return {
        radius: 30,
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw || 0, s);
          for (var k = 0; k < 5; k++) {
            var a = -Math.PI / 2 + k * Math.PI / 8;
            pen.rod(point(f, [0, 0, 0]), point(f, [Math.cos(a) * 3, Math.sin(a) * 3, 0]), 0.05, '#e8e8f0', { a: 0.6 });
          }
          for (var r2 = 1; r2 <= 3; r2++) {
            for (var j = 0; j < 4; j++) {
              var a0 = -Math.PI / 2 + j * Math.PI / 8, a1 = a0 + Math.PI / 8;
              pen.rod(point(f, [Math.cos(a0) * r2, Math.sin(a0) * r2, 0]), point(f, [Math.cos(a1) * r2, Math.sin(a1) * r2, 0]),
                      0.04, '#e8e8f0', { a: 0.5 });
            }
          }
          var drop = 1.5 + Math.sin(t * 0.7) * 1.4;
          pen.rod(point(f, [1.2, -0.4, 0]), point(f, [1.2, -0.4 - drop, 0]), 0.03, '#e8e8f0', { a: 0.6 });
          pen.part(f, 'sph', [1.2, -0.5 - drop, 0], [0.45, 0.45, 0.45], '#1a1a1e');
          for (var l = 0; l < 4; l++) {
            pen.part(f, 'box', [1.2, -0.5 - drop, 0], [1.0, 0.05, 0.05], '#1a1a1e', { ry: l * 0.8 });
          }
        }
      };
    });

    Rigs.register('spookspire_cat', function (spec) {
      var hissed = -9;
      return {
        radius: 40,
        update: function (dt, t, c) {
          if (t - hissed > 6 && near(c, spec.p, 12, 14)) { hissed = t; if (c && c.sound) c.sound('ss_spookspire_hiss', spec.p, 0.5); }
        },
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw || 0, 1), age = t - hissed, arch = age < 2 ? 1 : 0;
          var body = child(f, [0, 0.9 + arch * 0.4, 0], 0, 0, 0);
          pen.part(body, 'sph', [0, arch * 0.2, 0], [1.0, 1.0 + arch * 0.4, 2.0], '#141016');
          for (var k = 0; k < 4; k++) {
            pen.part(f, 'box', [k % 2 ? 0.3 : -0.3, 0.4 + arch * 0.2, k < 2 ? 0.6 : -0.6], [0.2, 0.8 + arch * 0.4, 0.2], '#141016');
          }
          var head = child(body, [0, 0.5, 1.1], 0, arch ? 0 : Math.sin(t * 0.6) * 0.4, 0);
          pen.part(head, 'sph', [0, 0, 0], [0.9, 0.8, 0.8], '#141016');
          pen.part(head, 'cone', [-0.3, 0.5, 0], [0.3, 0.5, 0.2], '#141016');
          pen.part(head, 'cone', [0.3, 0.5, 0], [0.3, 0.5, 0.2], '#141016');
          pen.part(head, 'box', [-0.2, 0.08, 0.38], [0.14, arch ? 0.22 : 0.1, 0.04], '#c8ff3a', { m: 'neon' });
          pen.part(head, 'box', [0.2, 0.08, 0.38], [0.14, arch ? 0.22 : 0.1, 0.04], '#c8ff3a', { m: 'neon' });
          var tail = child(body, [0, 0.2, -1.0], arch ? -1.4 : -0.6 + Math.sin(t * 2) * 0.3, 0, arch ? 0 : Math.sin(t * 1.4) * 0.3);
          pen.part(tail, 'box', [0, 0.8, 0], [0.18, 1.6, 0.18], '#141016');
        }
      };
    });

    Rigs.register('spookspire_cauldron', function (spec) {
      var R = spec.r || 1.6;
      return {
        radius: 40,
        draw: function (pen, t) {
          var f = frame(spec.p, 0, R / 1.6);
          pen.part(f, 'sph', [0, 1.4, 0], [3.0, 2.4, 3.0], '#1e1e24', { m: 'metal' });
          pen.part(f, 'torus', [0, 2.4, 0], [2.8, 0.3, 2.8], '#2a2a32', { m: 'metal' });
          pen.part(f, 'cyl', [0, 2.3, 0], [2.4, 0.1, 2.4], ECTO, { m: 'neon', a: 0.9 });
          for (var k = 0; k < 3; k++) {
            var a = k / 3 * TAU;
            pen.part(f, 'box', [Math.cos(a) * 1.1, 0.3, Math.sin(a) * 1.1], [0.3, 0.8, 0.3], '#1e1e24');
          }
          for (var b = 0; b < 4; b++) {
            var u = (t * 0.7 + b / 4) % 1;
            pen.part(f, 'sph', [Math.sin(b * 2.3) * 0.6, 2.4 + u * 1.2, Math.cos(b * 1.9) * 0.6], [0.4 + u * 0.3, 0.4 + u * 0.3, 0.4 + u * 0.3],
                     '#8aff9a', { a: 0.7 * (1 - u), m: 'neon' });
          }
          for (var s = 0; s < 3; s++) {
            var v = (t * 0.25 + s / 3) % 1;
            pen.part(f, 'sph', [Math.sin(t + s) * 0.8, 3.0 + v * 6, 0], [1 + v * 2, 1 + v * 2, 1 + v * 2], '#9aff9a',
                     { a: 0.18 * (1 - v), m: 'glass' });
          }
          pen.part(f, 'cone', [0, 0.25, 0], [0.9, 0.7 + 0.2 * Math.sin(t * 14), 0.9], '#ff8a2a', { m: 'neon' });
          pen.part(child(f, [0.9, 2.8, 0], 0, 0, -0.4 + Math.sin(t * 0.8) * 0.1), 'box', [0, 1.2, 0], [0.16, 2.6, 0.16], '#6a4a2a');
        }
      };
    });

    // --------------------------------------------------------- the spire
    Rigs.register('spookspire_clock', function (spec) {
      var R = spec.r || 4, struck = -99, wasOn = false;
      return {
        radius: 120,
        update: function (dt, t, c) {
          var on = twistOn(c);
          if (on && !wasOn) { struck = t; if (c && c.sound) c.sound('ss_spookspire_bell', spec.p, 0.8); }
          wasOn = on;
        },
        draw: function (pen, t, c) {
          var f = frame(spec.p, spec.yaw || 0, 1), on = twistOn(c);
          pen.part(f, 'cyl', [0, 0, 0.05], [R * 2, 0.1, R * 2], '#e8e0c8', { rx: Math.PI / 2 });
          pen.part(f, 'torus', [0, 0, 0.1], [R * 2.1, 0.3, R * 2.1], '#d8b050', { rx: Math.PI / 2, m: 'metal' });
          for (var k = 0; k < 12; k++) {
            var a = k / 12 * TAU;
            pen.part(f, 'box', [Math.sin(a) * R * 0.82, Math.cos(a) * R * 0.82, 0.12], [0.2, k % 3 ? 0.4 : 0.7, 0.05], INK, { rz: -a });
          }
          // a minute to midnight -- until the witching hour strikes it
          var minute = on ? 0 : -TAU / 60 * (1 + 0.3 * Math.sin(t * 0.2));
          var hand = function (ang, len, w) {
            pen.part(child(f, [0, 0, 0.15], 0, 0, -ang), 'box', [0, len / 2, 0], [w, len, 0.06], INK);
          };
          hand(minute * 0.08, R * 0.5, 0.3);
          hand(minute, R * 0.78, 0.18);
          var swing = Math.sin(t * 2.2) * 0.4;
          var pend = child(f, [0, -R * 1.05, 0.2], 0, 0, swing);
          pen.part(pend, 'box', [0, -1.4, 0], [0.12, 2.8, 0.06], '#d8b050', { m: 'metal' });
          pen.part(pend, 'cyl', [0, -2.9, 0], [0.9, 0.12, 0.9], '#d8b050', { rx: Math.PI / 2, m: 'metal' });
          var age = t - struck;
          if (age < 6) pen.part(f, 'sph', [0, 0, 0.3], [R * 3, R * 3, 0.5], '#ffe8a0', { a: 0.25 * (1 - age / 6), m: 'neon' });
        }
      };
    });

    Rigs.register('spookspire_portrait', function (spec) {
      var seed = spec.seed || 0, look = [0, 0];
      var faces = [['#e8c8a8', '#3a2a1a', '#6a1a2a'], ['#d8c0a0', '#c8c8c8', '#1a3a6a'], ['#c8b090', '#1a1a1a', '#2a5a2a']];
      return {
        radius: 40,
        update: function (dt, t, c) {
          var who = near(c, spec.p, 30, 10), want = [0, 0];
          if (who) {
            var f = frame(spec.p, spec.yaw || 0, 1);
            var dx = who.pos[0] - spec.p[0], dz = who.pos[2] - spec.p[2];
            // the eyes slide toward where the racer is, along the canvas
            var side = Math.cos(spec.yaw || 0) * dx - Math.sin(spec.yaw || 0) * dz;
            want = [Math.max(-1, Math.min(1, side / 12)), 0];
            if (f) want[1] = Math.max(-1, Math.min(1, (who.pos[1] + 4 - spec.p[1]) / 8));
          }
          look = [Rigs.approach(look[0], want[0], 5, dt), Rigs.approach(look[1], want[1], 5, dt)];
        },
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw || 0, 1), col = faces[seed % faces.length];
          pen.part(f, 'box', [0, 0, 0], [2.6, 3.6, 0.05], '#2a2030');
          if (spec.cat) {
            pen.part(f, 'sph', [0, -0.2, 0.05], [1.8, 1.6, 0.1], '#141016');
            pen.part(f, 'cone', [-0.5, 0.75, 0.05], [0.5, 0.7, 0.1], '#141016');
            pen.part(f, 'cone', [0.5, 0.75, 0.05], [0.5, 0.7, 0.1], '#141016');
          } else {
            pen.part(f, 'box', [0, -1.0, 0.05], [2.2, 1.4, 0.06], col[2]);
            pen.part(f, 'sph', [0, 0.3, 0.06], [1.4, 1.8, 0.1], col[0]);
            pen.part(f, 'sph', [0, 1.0, 0.07], [1.5, 0.8, 0.1], col[1]);
          }
          for (var e = -1; e <= 1; e += 2) {
            pen.part(f, 'box', [e * 0.38, 0.3, 0.1], [0.42, 0.26, 0.04], spec.cat ? '#c8ff3a' : '#ffffff', spec.cat ? { m: 'neon' } : null);
            pen.part(f, 'box', [e * 0.38 + look[0] * 0.12, 0.3 + look[1] * 0.06, 0.13], [0.14, 0.16, 0.04], INK);
          }
        }
      };
    });

    Rigs.register('spookspire_vane', function (spec) {
      return {
        radius: 80,
        draw: function (pen, t) {
          var f = frame(spec.p, 0, 1);
          pen.part(f, 'cyl', [0, -1.5, 0], [0.25, 3.0, 0.25], '#2a2a32', { m: 'metal' });
          for (var k = 0; k < 4; k++) pen.part(f, 'box', [0, -2.4, 0], [2.4, 0.12, 0.12], '#2a2a32', { ry: k * Math.PI / 2, m: 'metal' });
          var turn = child(f, [0, 0.3, 0], 0, Math.sin(t * 0.3) * 1.4 + Math.sin(t * 1.7) * 0.2, 0);
          bat(pen, turn, t, 3, 1.6);
        }
      };
    });

    Rigs.register('spookspire_bell', function (spec) {
      var s = spec.s || 1, rung = -9, wasOn = false;
      var toll = function (c, t) { rung = t; if (c && c.sound) c.sound('ss_spookspire_bell', spec.p, 0.7); };
      return {
        radius: 80,
        update: function (dt, t, c) {
          var on = twistOn(c);
          if (on && !wasOn) toll(c, t);
          wasOn = on;
        },
        event: function (kind, msg, c) { if (kind === 'cp' && msg && msg.finish) toll(c, Rigs.clock()); },
        draw: function (pen, t) {
          var age = t - rung, swing = age < 4 ? Math.sin(age * 4) * 0.55 * Math.exp(-age * 0.6) : Math.sin(t * 0.6) * 0.04;
          var f = frame(spec.p, 0, s);
          pen.part(f, 'box', [0, 0.6, 0], [6, 0.5, 0.5], '#3a2a22');
          var g = child(f, [0, 0.4, 0], swing, 0, 0);
          pen.part(g, 'cone', [0, -1.4, 0], [2.6, 2.6, 2.6], '#8a7a4a', { m: 'metal' });
          pen.part(g, 'cyl', [0, -2.7, 0], [3.2, 0.5, 3.2], '#7a6a3a', { m: 'metal' });
          pen.part(g, 'sph', [0, -0.3, 0], [1.4, 1.0, 1.4], '#8a7a4a', { m: 'metal' });
          pen.part(child(g, [0, -0.8, 0], -swing * 1.4, 0, 0), 'sph', [0, -2.0, 0], [0.7, 0.7, 0.7], '#3a3a3a', { m: 'metal' });
        }
      };
    });

    // ------------------------------------------------------------ the sky
    Rigs.register('spookspire_stars', function (spec) {
      var n = spec.n || 100, R = spec.r || 500;
      return {
        radius: R * 2 + 900,
        draw: function (pen, t) {
          for (var i = 0; i < n; i++) {
            var a = hash(i * 1.7) * TAU, el = 0.2 + hash(i * 3.1) * 0.7;
            var x = Math.cos(a) * Math.cos(el) * R, y = Math.sin(el) * R * 0.5, z = Math.sin(a) * Math.cos(el) * R;
            var tw = 0.5 + 0.5 * Math.sin(t * (0.7 + hash(i) * 2) + i), s = (1 + hash(i * 9.1) * 2.2) * tw;
            pen.part(frame([spec.p[0] + x, spec.p[1] + y, spec.p[2] + z], a, 1), 'box', [0, 0, 0], [s, s, s * 0.3], '#f4f0ff',
                     { m: 'neon', a: tw });
          }
        }
      };
    });

    Rigs.register('spookspire_moon', function (spec) {
      var R = spec.r || 50;
      return {
        radius: R * 4 + 900,
        draw: function (pen, t) {
          var f = frame(spec.p, Math.atan2(-spec.p[0], -spec.p[2]), 1);
          pen.part(f, 'sph', [0, 0, 0], [R * 2, R * 2, R * 0.6], '#fff4d8', { m: 'neon' });
          pen.part(f, 'sph', [0, 0, 0], [R * 2.6, R * 2.6, R * 0.2], '#fff0c0', { a: 0.12, m: 'neon' });
          for (var k = 0; k < 6; k++) {
            var a = hash(k * 2.3) * TAU, d = hash(k * 5.1) * R * 0.7, cs = R * (0.12 + hash(k * 7.7) * 0.18);
            pen.part(f, 'sph', [Math.cos(a) * d, Math.sin(a) * d, R * 0.28], [cs, cs, cs * 0.3], '#e8dcc0');
          }
          // bats crossing in front of it now and then
          for (var b = 0; b < 5; b++) {
            var u = ((t * 0.03 + b * 0.21) % 1.6) - 0.3;
            if (u < 0 || u > 1) continue;
            var bf = child(f, [(u - 0.5) * R * 3, Math.sin(u * 6 + b) * R * 0.2 + (b - 2) * R * 0.12, R * 0.6], 0, Math.PI / 2, 0, 3);
            bat(pen, bf, t + b, 14, 1);
          }
        }
      };
    });

    Rigs.register('spookspire_bats', function (spec) {
      var n = spec.n || 10, R = spec.r || 30, seed = spec.seed || 0;
      return {
        radius: R + 80,
        draw: function (pen, t, c) {
          var speed = twistOn(c) ? 1.8 : 1;
          for (var i = 0; i < n; i++) {
            var k = i + seed * 11, a = t * (0.4 + hash(k) * 0.3) * speed * (i % 2 ? 1 : -1) + hash(k * 2.2) * TAU;
            var rr = R * (0.5 + hash(k * 3.3) * 0.5);
            var p = [spec.p[0] + Math.cos(a) * rr, spec.p[1] + Math.sin(t * 1.3 + k) * 4 + hash(k * 4.4) * 10, spec.p[2] + Math.sin(a) * rr];
            bat(pen, frame(p, i % 2 ? Math.atan2(-Math.sin(a), Math.cos(a)) : Math.atan2(Math.sin(a), -Math.cos(a)), 1), t + k, 16, 1.2);
          }
        }
      };
    });

    /* The witch (one of the maps' mannequins: static/js/game/mannequin.js,
       through SkySprintFolk) going round the spire on her broom: sat on it
       side-saddle, legs down one side, turned to look the way she flies,
       one hand on the stick ahead of her and leaning to it; for the winners
       she takes her hat off and waves it.  She flies broom-tip first, the
       sparkles off the bristles behind her, and her way round is wound on
       frame by frame, so the witching hour speeding her up never makes her
       jump. */
    Rigs.register('spookspire_witch', function (spec) {
      var R = spec.r || 50, waved = -9, cackled = -9, a = 0, last = null;
      function hatInHand(pen, h, o) {
        var F = global.SkySprintFolk;
        if (F) F.HATS.witch(pen, child(h, [0, 0.35, 0.1], 0.4, 0, 0), {});
      }
      return {
        radius: R + 100,
        event: function (kind, msg) { if (kind === 'cp' && msg && msg.finish) waved = Rigs.clock(); },
        update: function (dt, t, c) {
          if (t - cackled > 20 && Math.sin(t * 0.13) > 0.99) { cackled = t; if (c && c.sound) c.sound('ss_spookspire_cackle', spec.p, 0.5); }
        },
        draw: function (pen, t, c) {
          var dt = last === null ? 0 : Math.min(0.1, Math.max(0, t - last));
          if (last === null) a = t * 0.28;
          last = t;
          a += (twistOn(c) ? 0.5 : 0.28) * dt;
          var p = [spec.p[0] + Math.cos(a) * R, spec.p[1] + Math.sin(t * 0.7) * 6, spec.p[2] + Math.sin(a) * R];
          var f = frame(p, Math.atan2(-Math.sin(a), Math.cos(a)), 1.3);
          var g = child(f, [0, 0, 0], Math.sin(t * 1.4) * 0.1, 0, Math.sin(t * 1.1) * 0.15);
          // the broom: its stick, the bristles at the back, their binding
          pen.part(g, 'cyl', [0, 0, 0.4], [0.28, 7.2, 0.28], '#6a4a2a', { rx: Math.PI / 2 });
          pen.part(g, 'cone', [0, 0, -3.9], [1.5, 2.4, 1.5], '#c8a050', { rx: Math.PI / 2 });
          pen.part(g, 'cyl', [0, 0, -2.8], [0.5, 0.3, 0.5], '#4a3a2a', { rx: Math.PI / 2 });
          var M = global.Mannequin, F = global.SkySprintFolk;
          if (M && F) {
            // sat across the stick, facing out to its left, the stick under
            // the backs of her thighs
            var seat = child(g, [-0.34, 0.14, 0], 0, Math.PI / 2, 0);
            var waving = t - waved < 2.5, sway = 0.42;
            var o = { sit: 'chair', seat: 0, t: t, sway: sway, twist: -0.55, turn: -0.65, nod: 0.1, tilt: 0.15,
                      lk: Math.sin(t * 2.1) * 0.12, rk: Math.sin(t * 2.1 + 0.8) * 0.12,
                      hat: waving ? null : F.HATS.witch, kit: [{ k: 'scarf', c: '#6b2fa3' }] };
            // her right hand on the stick ahead of her (the stick's +z is her right)
            o.aimR = F.trunk([-2.9, -0.14, 0.34], o);
            if (waving) {
              var wv = M.wave(t * 1.3, 1);
              o.la = -2.6; o.lx = wv.lx; o.holdL = hatInHand;
            } else {
              o.aimL = F.trunk([0.6, 0.6, 1.2], o);
            }
            F.person(pen, seat, o);
          }
          if (pen.near) {
            for (var s = 1; s < 6; s++) {
              pen.part(g, 'sph', [Math.sin(t * 9 + s) * 0.4, Math.cos(t * 7 + s) * 0.4, -5 - s * 1.2], [0.4, 0.4, 0.4], '#c8a0ff', { a: 0.5 - s * 0.08, m: 'neon' });
            }
          }
        }
      };
    });

    Rigs.register('spookspire_ghost', function (spec) {
      var R = spec.r || 8, seed = spec.seed || 0, booed = -9;
      return {
        radius: R + 60,
        update: function (dt, t, c) {
          if (spec.boo && t - booed > 5 && near(c, spec.p, R + 5, 6)) {
            booed = t;
            if (c && c.sound) c.sound('ss_spookspire_boo', spec.p, 0.8);
          }
        },
        draw: function (pen, t) {
          var a = t * 0.3 + seed * 1.7, age = t - booed;
          var p = [spec.p[0] + Math.cos(a) * R, spec.p[1] + Math.sin(t * 0.9 + seed) * 1.5, spec.p[2] + Math.sin(a * 1.3) * R * 0.6];
          var yaw = Math.atan2(-Math.sin(a), Math.cos(a) * 1.3);
          var s = age < 0.8 ? 1 + Math.sin(age / 0.8 * Math.PI) * 0.6 : 1;
          ghostShape(pen, frame(p, age < 0.8 ? yaw + Math.PI : yaw, 1), t, seed, 0.75, s);
        }
      };
    });

    Rigs.register('spookspire_wisps', function (spec) {
      var R = spec.r || 20, n = spec.n || 8, seed = spec.seed || 0;
      return {
        radius: R + 60,
        draw: function (pen, t) {
          for (var i = 0; i < n; i++) {
            var k = i + seed * 7, a = t * (0.2 + hash(k) * 0.3) + hash(k * 3.1) * TAU;
            var p = [spec.p[0] + Math.cos(a) * R * hash(k * 5.5), spec.p[1] + Math.sin(t * 1.1 + k) * 3 + hash(k * 2.2) * 8,
                     spec.p[2] + Math.sin(a) * R * hash(k * 6.6)];
            var col = i % 2 ? '#8affc8' : '#8ad8ff', pulse = 0.6 + 0.4 * Math.sin(t * 3 + k);
            pen.part(frame(p, 0, 1), 'sph', [0, 0, 0], [0.7, 0.7, 0.7], col, { m: 'neon' });
            pen.part(frame(p, 0, 1), 'sph', [0, 0, 0], [2.2 * pulse, 2.2 * pulse, 2.2 * pulse], col, { a: 0.18, m: 'neon' });
          }
        }
      };
    });
  }

  // =============================================================== sounds
  var GA = global.GameAudio;
  if (GA && GA.register) {
    GA.register('ss_spookspire_whoosh', function (vol) {
      this.noise({ filter: 'bandpass', freq: 400, freqEnd: 2400, dur: 0.6, gain: 0.3 * vol });
      this.tone({ type: 'sine', freq: 120, freqEnd: 600, dur: 0.5, gain: 0.12 * vol });
      for (var i = 0; i < 4; i++) {
        this.later(60 + i * 70, function () { this.tone({ type: 'sine', freq: 300 + Math.random() * 400, dur: 0.06, gain: 0.05 * vol }); });
      }
    });
    GA.register('ss_spookspire_boo', function (vol) {
      this.tone({ type: 'sine', freq: 220, freqEnd: 140, dur: 1.0, gain: 0.14 * vol });
      this.tone({ type: 'triangle', freq: 330, freqEnd: 200, dur: 0.9, gain: 0.06 * vol });
      this.noise({ filter: 'bandpass', freq: 600, freqEnd: 300, dur: 0.8, gain: 0.05 * vol });
    });
    GA.register('ss_spookspire_caw', function (vol) {
      [0, 260].forEach(function (ms) {
        this.later(ms, function () {
          this.noise({ filter: 'bandpass', freq: 1400, freqEnd: 900, dur: 0.18, gain: 0.14 * vol });
          this.tone({ type: 'sawtooth', freq: 560, freqEnd: 420, dur: 0.18, gain: 0.05 * vol });
        });
      }, this);
    });
    GA.register('ss_spookspire_hoot', function (vol) {
      [0, 420, 640].forEach(function (ms) {
        this.later(ms, function () { this.tone({ type: 'sine', freq: 400, freqEnd: 360, dur: 0.3, gain: 0.1 * vol }); });
      }, this);
    });
    GA.register('ss_spookspire_bell', function (vol) {
      [[146.8, 0.2], [293.7, 0.06], [349.2, 0.05], [587.3, 0.02]].forEach(function (p) {
        this.tone({ type: 'sine', freq: p[0], freqEnd: p[0] * 0.995, dur: 2.6, gain: p[1] * vol });
      }, this);
    });
    GA.register('ss_spookspire_cackle', function (vol) {
      for (var i = 0; i < 7; i++) {
        this.later(i * 110, function () {
          this.tone({ type: 'sawtooth', freq: 1100 - Math.random() * 200, freqEnd: 800, dur: 0.07, gain: 0.05 * vol });
        });
      }
    });
    GA.register('ss_spookspire_hiss', function (vol) {
      this.noise({ filter: 'highpass', freq: 4200, freqEnd: 2800, dur: 0.6, gain: 0.12 * vol });
    });
    GA.register('ss_spookspire_rattle', function (vol) {
      for (var i = 0; i < 6; i++) {
        this.later(i * 60, function () { this.noise({ filter: 'bandpass', freq: 2400 + Math.random() * 800, dur: 0.04, gain: 0.08 * vol }); });
      }
    });
  }

  // ======================================================= arrival scene
  var Intro = global.AreaIntro;
  if (Intro) {
    var K = Intro.kit, VW = K.VW, VH = K.VH, HEAVY = K.HEAVY;
    var seg = K.seg, lerp = K.lerp, outBack = K.outBack, outCubic = K.outCubic, between = K.between;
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
    var batGlyph = function (ctx, x, y, s, t) {
      var w = Math.sin(t * 18) * 8 * s;
      ctx.fillStyle = '#120c18';
      ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x - 22 * s, y - 8 * s - w); ctx.lineTo(x - 14 * s, y + 2 * s);
      ctx.lineTo(x - 8 * s, y - 2 * s); ctx.lineTo(x, y + 6 * s); ctx.lineTo(x + 8 * s, y - 2 * s); ctx.lineTo(x + 14 * s, y + 2 * s);
      ctx.lineTo(x + 22 * s, y - 8 * s - w); ctx.fill();
    };
    var ghostGlyph = function (ctx, x, y, s, t, a) {
      ctx.fillStyle = 'rgba(240,246,255,' + a + ')';
      ctx.beginPath(); ctx.arc(x, y, 28 * s, Math.PI, 0); ctx.lineTo(x + 28 * s, y + 40 * s);
      for (var k = 0; k < 4; k++) ctx.lineTo(x + 28 * s - (k + 0.5) * 14 * s, y + 30 * s + (k % 2 ? 10 : -4) * s + Math.sin(t * 6 + k) * 4 * s);
      ctx.lineTo(x - 28 * s, y + 40 * s); ctx.fill();
      ctx.fillStyle = '#1a1a2a';
      ctx.beginPath(); ctx.ellipse(x - 10 * s, y - 2 * s, 5 * s, 8 * s, 0, 0, Math.PI * 2); ctx.ellipse(x + 10 * s, y - 2 * s, 5 * s, 8 * s, 0, 0, Math.PI * 2); ctx.fill();
      ctx.beginPath(); ctx.ellipse(x, y + 14 * s, 6 * s, 8 * s, 0, 0, Math.PI * 2); ctx.fill();
    };

    Intro.register('ss_spookspire', {
      name: 'Spook Spire',
      tagline: 'Dodge the coffins, wade the vault, wait out the ghosts -- and never trust a red mirror.',
      accent: '#8a5ad8',
      cues: [[0.2, 'ss_spookspire_bell', 0.7], [0.9, 'ss_spookspire_caw', 0.5], [1.6, 'ss_spookspire_whoosh', 0.9],
             [2.4, 'ss_spookspire_boo', 0.7], [3.2, 'ss_spookspire_cackle', 0.6], [3.9, 'ss_twist_witching_hour', 0.3]],
      shakes: [[1.6, 5, 0.35]],
      tagY: 640, tagAt: 3.3,
      setup: function (r) {
        var d = { stars: [], bats: [], graves: [], clouds: [] };
        for (var i = 0; i < 80; i++) d.stars.push([between(r, 0, VW), between(r, 0, 500), between(r, 1, 3), between(r, 0, 6)]);
        for (var b = 0; b < 12; b++) d.bats.push([between(r, -200, VW), between(r, 120, 420), between(r, 0.6, 1.4), between(r, 0, 6)]);
        for (var g = 0; g < 14; g++) d.graves.push([between(r, 0, VW), between(r, 0, 3), between(r, 0.8, 1.3), between(r, -0.15, 0.15)]);
        for (var c = 0; c < 12; c++) d.clouds.push([between(r, -200, VW + 200), between(r, 660, 780), between(r, 0.8, 1.8)]);
        return d;
      },
      draw: function (ctx, t, d) {
        var sky = ctx.createLinearGradient(0, 0, 0, VH);
        sky.addColorStop(0, '#05051a'); sky.addColorStop(0.6, '#2a1a4a'); sky.addColorStop(1, '#5a3a7a');
        ctx.fillStyle = sky; ctx.fillRect(0, 0, VW, VH);
        d.stars.forEach(function (s) {
          ctx.fillStyle = 'rgba(244,240,255,' + (0.4 + 0.6 * Math.abs(Math.sin(t * 1.5 + s[3]))) + ')';
          ctx.fillRect(s[0], s[1], s[2], s[2]);
        });
        // the great moon, bats across it
        additive(ctx, function () { dot(ctx, '#fff0c0', 1180, 300, 380, 0.35); });
        ctx.fillStyle = '#fff4d8'; ctx.beginPath(); ctx.arc(1180, 300, 190, 0, Math.PI * 2); ctx.fill();
        ctx.fillStyle = '#ece0c0';
        [[1120, 240, 34], [1250, 330, 26], [1150, 380, 18], [1230, 220, 14]].forEach(function (c) {
          ctx.beginPath(); ctx.arc(c[0], c[1], c[2], 0, Math.PI * 2); ctx.fill();
        });
        d.bats.forEach(function (b, i) {
          var x = (b[0] + t * 120 * b[2]) % (VW + 200) - 100, y = b[1] + Math.sin(t * 2 + b[3]) * 20;
          batGlyph(ctx, x, y, b[2], t + i);
        });
        // the spire: a black tower against the moon, its windows lit
        ctx.fillStyle = '#16101e';
        ctx.fillRect(1090, 260, 140, 640);
        ctx.beginPath(); ctx.moveTo(1070, 260); ctx.lineTo(1160, 40); ctx.lineTo(1250, 260); ctx.fill();
        ctx.fillRect(1040, 470, 240, 22); ctx.fillRect(1040, 600, 240, 22);
        for (var m = 0; m < 8; m++) { ctx.fillRect(1040 + m * 31, 452, 16, 18); ctx.fillRect(1040 + m * 31, 582, 16, 18); }
        ctx.fillStyle = '#ffc84a';
        [[1120, 320], [1185, 320], [1120, 520], [1185, 520], [1120, 680], [1185, 680]].forEach(function (w, i) {
          ctx.globalAlpha = 0.7 + 0.3 * Math.sin(t * 5 + i);
          ctx.beginPath(); ctx.moveTo(w[0], w[1] + 40); ctx.lineTo(w[0], w[1] + 8); ctx.lineTo(w[0] + 8, w[1]); ctx.lineTo(w[0] + 16, w[1] + 8);
          ctx.lineTo(w[0] + 16, w[1] + 40); ctx.fill();
        });
        ctx.globalAlpha = 1;
        // the racer fired up out of the cauldron in a green streak
        var fu = seg(t, 1.6, 2.6);
        if (fu > 0 && fu < 1) {
          var rx = lerp(880, 1150, fu), ry = 652 - Math.sin(fu * Math.PI * 0.9) * 500 - fu * 40;
          for (var s = 1; s < 10; s++) {
            var su = Math.max(0, fu - s * 0.025);
            ctx.fillStyle = 'rgba(106,255,138,' + (0.45 - s * 0.04) + ')';
            ctx.beginPath(); ctx.arc(lerp(880, 1150, su), 652 - Math.sin(su * Math.PI * 0.9) * 500 - su * 40 - 40, 14 + s * 2, 0, Math.PI * 2); ctx.fill();
          }
          ctx.save(); ctx.translate(rx, ry); ctx.rotate(fu * 8); racer(ctx, 0, 50, 0.7, t, 0, true); ctx.restore();
        } else if (t >= 2.6) {
          racer(ctx, 1160, 250, 0.6, t, 0, false);
        }
        // ghosts swooping out of the dark
        ghostGlyph(ctx, lerp(-80, 560, seg(t, 2.1, 3.4)), 520 + Math.sin(t * 3) * 30, 1.4, t, 0.85 * Math.min(1, seg(t, 2.1, 2.4) * 3));
        ghostGlyph(ctx, lerp(1700, 1380, seg(t, 0.4, 2.0)), 640 + Math.sin(t * 2.4) * 24, 1.0, t + 1, 0.7);
        // the graveyard below: headstones, a pumpkin, the clouds
        d.clouds.forEach(function (c) {
          var x = ((c[0] - t * 26 * c[2]) % (VW + 400) + VW + 400) % (VW + 400) - 200;
          ctx.fillStyle = 'rgba(58,42,90,0.95)';
          ctx.beginPath(); ctx.arc(x, c[1], 60 * c[2], 0, Math.PI * 2); ctx.arc(x + 70 * c[2], c[1] + 10, 46 * c[2], 0, Math.PI * 2); ctx.fill();
        });
        ctx.fillStyle = '#1a2a18'; ctx.fillRect(0, 752, VW, 160);
        d.graves.forEach(function (g) {
          ctx.save(); ctx.translate(g[0], 760); ctx.rotate(g[3]); ctx.fillStyle = '#5a5468';
          if (g[1] < 1) { ctx.fillRect(-20 * g[2], -60 * g[2], 40 * g[2], 60 * g[2]); ctx.beginPath(); ctx.arc(0, -60 * g[2], 20 * g[2], Math.PI, 0); ctx.fill(); }
          else if (g[1] < 2) { ctx.fillRect(-6 * g[2], -80 * g[2], 12 * g[2], 80 * g[2]); ctx.fillRect(-24 * g[2], -60 * g[2], 48 * g[2], 12 * g[2]); }
          else { ctx.fillRect(-16 * g[2], -50 * g[2], 32 * g[2], 50 * g[2]); }
          ctx.restore();
        });
        ctx.fillStyle = '#ff7a1a'; ctx.beginPath(); ctx.ellipse(300, 732, 60, 44, 0, 0, Math.PI * 2); ctx.fill();
        ctx.fillStyle = '#ffc84a';
        ctx.globalAlpha = 0.6 + 0.4 * Math.sin(t * 9);
        ctx.beginPath(); ctx.moveTo(270, 722); ctx.lineTo(285, 704); ctx.lineTo(296, 722); ctx.fill();
        ctx.beginPath(); ctx.moveTo(304, 722); ctx.lineTo(315, 704); ctx.lineTo(326, 722); ctx.fill();
        ctx.fillRect(272, 738, 56, 10);
        ctx.globalAlpha = 1;
        // the cauldron in front, bubbling
        ctx.fillStyle = '#1e1e24'; ctx.beginPath(); ctx.ellipse(880, 722, 70, 50, 0, 0, Math.PI * 2); ctx.fill();
        ctx.fillStyle = '#6aff8a'; ctx.beginPath(); ctx.ellipse(880, 687, 62, 12, 0, 0, Math.PI * 2); ctx.fill();
        for (var bb = 0; bb < 4; bb++) {
          var bu = (t * 0.9 + bb / 4) % 1;
          ctx.fillStyle = 'rgba(138,255,154,' + (0.7 * (1 - bu)) + ')';
          ctx.beginPath(); ctx.arc(860 + bb * 14, 682 - bu * 60, 8 + bu * 8, 0, Math.PI * 2); ctx.fill();
        }
      },
      title: function (ctx, t, d, run) {
        // a crooked old board hung on chains, its letters glowing
        var at = 1.1, k = outBack(seg(t, at, at + 0.5), 1.2);
        ctx.save();
        ctx.translate(640, 190 - (1 - k) * 420);
        ctx.rotate(-0.04 + wobble(t, at + 0.5, 0.04, 6, 1.6));
        ctx.globalAlpha = run.alpha;
        ctx.strokeStyle = '#3a3a44'; ctx.lineWidth = 6;
        ctx.beginPath(); ctx.moveTo(-440, -90); ctx.lineTo(-400, -600); ctx.moveTo(440, -90); ctx.lineTo(400, -600); ctx.stroke();
        ctx.fillStyle = '#3a2a22'; roundRect(ctx, -520, -100, 1040, 200, 14); ctx.fill();
        ctx.fillStyle = '#4a3428';
        for (var p = 0; p < 4; p++) ctx.fillRect(-505, -88 + p * 46, 1010, 40);
        ctx.fillStyle = '#2a1e18';
        [[-470, -60], [470, -60], [-470, 60], [470, 60]].forEach(function (n) { ctx.beginPath(); ctx.arc(n[0], n[1], 9, 0, Math.PI * 2); ctx.fill(); });
        ctx.font = 'bold 26px ' + HEAVY; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.fillStyle = '#c8ff8a'; ctx.fillText('SKY SPRINT', 0, -58);
        additive(ctx, function () { dot(ctx, '#8a5ad8', 0, 18, 420, 0.35 + 0.1 * Math.sin(t * 4)); });
        titleText(ctx, (run.info.name || 'Spook Spire').toUpperCase(), 0, 20, 880, 104, '#c8ff8a', '#1a0a2a', 10);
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
    Thumbs.registerWorld('ss_spookspire', {
      sky: { top: '#0a0a24', horizon: '#4a2a6a', sun: [0.45, 0.35, -0.6], clouds: 0.4, tint: '#c8c0ff' },
      camera: [[40, 18, 48], [-2, 18, -6], 54],
      build: function (parts, k) {
        for (var i = 0; i < 30; i++) {
          var a = Math.sin(i * 12.9898) * 43758.5453, f = a - Math.floor(a);
          var b2 = Math.sin(i * 78.233) * 12345.678, g = b2 - Math.floor(b2);
          k.shape('sph', [(f - 0.5) * 260, -18 + (i % 3), (g - 0.5) * 160 - 20], [24, 7, 18], i % 2 ? '#3a2e5a' : '#2e2448');
        }
        // the spire: its square tower, a balcony with battlements, lit windows
        k.box([-8, 14, -16], [12, 52, 12], '#3a3448');
        k.box([-8, 10, -16], [26, 1.2, 26], '#8c86a0', { st: 1 });
        for (var m = 0; m < 6; m++) {
          k.box([-20 + m * 4.8, 11.4, -3.6], [1.4, 1.6, 1.4], '#48445a');
          k.box([4.4, 11.4, -28 + m * 4.8], [1.4, 1.6, 1.4], '#48445a');
        }
        [[-11, 2], [-5, 2], [-11, 20], [-5, 20], [-11, 32], [-5, 32]].forEach(function (w) {
          k.box([w[0], w[1], -9.9], [1.6, 3.4, 0.1], '#ffc84a', { m: 'neon' });
        });
        k.shape('cone', [-8, 48, -16], [10, 16, 10], '#3a3448');
        // a ghost sweeping round the balcony, the cauldron, pumpkins
        k.shape('sph', [6, 15, -6], [3, 3, 3], '#f0f6ff', { a: 0.85 });
        k.shape('cone', [6, 12.4, -6], [3.6, 3.4, 3.6], '#f0f6ff', { a: 0.8 });
        k.shape('sph', [5.6, 15.3, -4.5], [0.5, 0.8, 0.3], '#1a1a2a');
        k.shape('sph', [6.6, 15.3, -4.5], [0.5, 0.8, 0.3], '#1a1a2a');
        k.shape('sph', [16, 2.2, 6], [4.6, 3.8, 4.6], '#1e1e24');
        k.shape('cyl', [16, 3.7, 6], [3.6, 0.1, 3.6], '#6aff8a', { m: 'neon' });
        [[24, 0, 16], [30, 1, 8], [-24, -2, 14]].forEach(function (p, i) {
          k.shape('cyl', [p[0], p[1], p[2]], [6, 4, 6], '#ff7a1a', { st: 1 });
          k.box([p[0] + 2.4, p[1] + 0.4, p[2] + 2.4], [1.6, 0.8, 0.2], '#ffc84a', { m: 'neon' });
          k.shape('cyl', [p[0], p[1] + 2.3, p[2]], [0.7, 0.8, 0.7], '#4a6a2a');
        });
        // a gravestone or two, a mirror in its gold frame
        k.box([-20, 0, 12], [2.4, 3.6, 0.6], '#6a6478');
        k.box([-14, -0.5, 16], [0.6, 4, 0.6], '#6a6478');
        k.box([-14, 0.6, 16], [2.4, 0.6, 0.6], '#6a6478');
        k.box([22, 12, -10], [0.6, 6.4, 5.6], '#d8b050', { m: 'metal' });
        k.box([22.4, 12, -10], [0.1, 5.4, 4.6], '#7ad8ff', { m: 'neon', a: 0.7 });
        who(k, 16, 6, 2.2, 'red', { y: 12, anim: 'jump', time: 0.5 });
        who(k, 26, 14, 3.4, 'blue', { y: 2, anim: 'run', time: 0.2 });
        who(k, -2, -2, 1.4, 'red', { y: 10.6, anim: 'run', time: 0.6 });
      }
    });
  }
})(window);
