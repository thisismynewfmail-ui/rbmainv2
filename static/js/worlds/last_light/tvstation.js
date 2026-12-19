/* WHRW Channel 6 -- Last Light's TV station on Signal Hill in a thunder-
   storm: its sounds, its moving scenery, its arrival scene and its world-
   page picture (app/game/maps/lastlight/tvstation.py builds the place).

   What moves: the red lights all the way up the mast, and the lightning
   that finds it; every monitor in the building (bars, snow, PLEASE STAND
   BY, the alert, and the anchor who is still reading); the ON AIR light and
   the news crawl; the weather wall's storm cell; Captain Cosmo on his moon
   base, waving at nobody; the studio cameras panning, the lamps on the grid
   swinging; the radar and the dishes; the air handlers; the crashed news
   chopper's rotor in the wind; the anemometer and the wind sock; the horns
   on the mast; the news van's light bar in the creek; the police lights at
   the roadblock; the diner's and the motel's neon; the substation arcing;
   the flag; the floodlights on the hillside letters; the newsroom's world
   clocks; the tape reels in master control; something in the drained pool. */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2;

  // ================================================================ sounds
  var GA = global.GameAudio;
  if (GA) {
    GA.register('ll_tvstation_alert', function (vol) {
      // the three header bursts, then the two-tone attention signal
      for (var k = 0; k < 3; k++) {
        this.later(k * 300, function () {
          this.tone({ type: 'square', freq: 2083, dur: 0.18, gain: 0.03 * vol });
          this.tone({ type: 'square', freq: 1563, dur: 0.18, gain: 0.02 * vol });
        });
      }
      this.later(1000, function () {
        this.tone({ type: 'sine', freq: 853, dur: 2.6, gain: 0.08 * vol });
        this.tone({ type: 'sine', freq: 960, dur: 2.6, gain: 0.08 * vol });
      });
    });
    GA.register('ll_tvstation_static', function (vol) {
      this.noise({ filter: 'highpass', freq: 2400, dur: 0.6, gain: 0.05 * vol });
    });
    GA.register('ll_tvstation_spark', function (vol) {
      this.noise({ filter: 'bandpass', freq: 3200, freqEnd: 800, dur: 0.25, gain: 0.12 * vol });
      this.tone({ type: 'sawtooth', freq: 120, dur: 0.3, gain: 0.04 * vol });
    });
    GA.register('ll_tvstation_jingle', function (vol) {
      [523, 659, 784, 1047, 784, 1047].forEach(function (f, i) {
        this.later(i * 160, function () {
          this.tone({ type: 'square', freq: f, dur: 0.14, gain: 0.03 * vol });
        });
      }, this);
    });
    GA.register('ll_tvstation_chopper', function (vol) {
      for (var i = 0; i < 6; i++) {
        this.later(i * 180, function () { this.noise({ filter: 'lowpass', freq: 300, dur: 0.1, gain: 0.07 * vol }); });
      }
    });
    GA.register('ll_tvstation_ping', function (vol) {
      this.tone({ type: 'sine', freq: 1320, freqEnd: 1300, dur: 0.5, gain: 0.03 * vol });
    });
    GA.register('ll_tvstation_whoop', function (vol) {
      this.tone({ type: 'sawtooth', freq: 600, freqEnd: 1300, dur: 0.6, gain: 0.04 * vol });
      this.later(600, function () { this.tone({ type: 'sawtooth', freq: 1300, freqEnd: 600, dur: 0.6, gain: 0.04 * vol }); });
    });
  }

  // ================================================================= rigs
  var Rigs = global.Rigs;
  if (Rigs) {
    var frame = Rigs.frame, child = Rigs.child, point = Rigs.point;
    var hash = Rigs.hash, wander = Rigs.wander, approach = Rigs.approach;
    var RED = '#ff2a2a', WHITE = '#eeeee8', SIX = '#2a5ac8';

    function viewerNear(ctx, p, d) {
      var v = ctx.viewer ? ctx.viewer() : null;
      return !!(v && v.eye && Math.hypot(v.eye[0] - p[0], v.eye[2] - p[2]) < d);
    }
    function txt(text, bg, fg, aspect) { return 't~' + text + '~' + bg + '~' + fg + '~' + aspect.toFixed(2); }

    /* The obstruction lights all the way up the mast: red, blinking a level
       at a time, the strobe on the very top. */
    Rigs.register('tvstation_beacons', function (spec) {
      var p = spec.p, hs = spec.heights || [45, 90, 135], w0 = spec.w || 5;
      return {
        radius: 260,
        draw: function (pen, t) {
          var on = Math.floor(t * 1.2) % 2 === 0;
          for (var i = 0; i < hs.length; i++) {
            var y = p[1] + hs[i], w = Math.max(0.6, w0 - 0.4 * Math.floor((hs[i]) / 15)) + 0.7;
            var lit = (i % 2 === 0) === on;
            for (var c = 0; c < 4; c++) {
              var cx = c % 2 ? w : -w, cz = c < 2 ? w : -w;
              pen.part(frame([p[0] + cx, y, p[2] + cz], 0), 'sph', [0, 0, 0], [1.0, 1.0, 1.0], lit ? RED : '#5a1010',
                       { m: lit ? 'neon' : '' });
            }
            if (lit && pen.near !== false) {
              pen.part(frame([p[0], y, p[2]], 0), 'sph', [0, 0, 0], [8, 8, 8], RED, { m: 'neon', a: 0.08 });
            }
          }
          var strobe = (t % 1.5) < 0.08;
          pen.part(frame([p[0], p[1] + hs[hs.length - 1] + 12, p[2]], 0), 'sph', [0, 0, 0], [1.4, 1.4, 1.4],
                   strobe ? '#ffffff' : '#8a8a8a', { m: strobe ? 'neon' : '' });
        }
      };
    });

    /* Lightning: when the storm flashes, a bolt comes down out of the cloud
       onto the mast's top and the sparks run down its legs. */
    Rigs.register('tvstation_lightning', function (spec) {
      var p = spec.p, st = { at: -100, seed: 0 };
      return {
        radius: 900,
        event: function (kind) { if (kind === 'lightning') { st.at = Rigs.clock(); st.seed = Math.floor(Math.random() * 1000); } },
        update: function (dt, t) {
          if (t - st.at > 26) { st.at = t; st.seed = Math.floor(t); }
        },
        draw: function (pen, t) {
          var u = t - st.at;
          if (u > 0.5) return;
          var a = 1 - u / 0.5;
          var y = p[1] + 160, x = p[0] + (hash(st.seed) - 0.5) * 60, z = p[2] + (hash(st.seed + 1) - 0.5) * 60;
          var last = [x, y, z];
          for (var k = 1; k <= 8; k++) {
            var q = k / 8;
            var next = k === 8 ? [p[0], p[1], p[2]] :
              [x + (p[0] - x) * q + (hash(st.seed + k * 3) - 0.5) * 18, y + (p[1] - y) * q,
               z + (p[2] - z) * q + (hash(st.seed + k * 5) - 0.5) * 18];
            pen.rod(last, next, 1.2, '#e8f0ff', { m: 'neon', a: a });
            pen.rod(last, next, 4.0, '#8ab0ff', { m: 'neon', a: 0.25 * a });
            if (k === 4) {
              var br = [next[0] + (hash(st.seed + 9) - 0.5) * 40, next[1] - 30, next[2] + (hash(st.seed + 7) - 0.5) * 40];
              pen.rod(next, br, 0.6, '#e8f0ff', { m: 'neon', a: 0.7 * a });
            }
            last = next;
          }
          for (var s = 0; s < 10; s++) {
            var d = u * 120 + s * 6;
            pen.part(frame([p[0] + (s % 2 ? 3 : -3), p[1] - d, p[2] + (s % 3 - 1) * 3], 0), 'sph', [0, 0, 0],
                     [0.8, 0.8, 0.8], '#ffe08a', { m: 'neon', a: a });
          }
        }
      };
    });

    /* Every monitor in the building: colour bars, snow, the station card,
       PLEASE STAND BY, the alert -- and now and then the anchor, still in
       his chair, still reading.  Screens face -z. */
    Rigs.register('tvstation_screens', function (spec) {
      var pts = spec.points || [], sizes = spec.sizes || [];
      var BARS = ['#c0c0c0', '#c0c000', '#00c0c0', '#00c000', '#c000c0', '#c00000', '#0000c0'];
      var CARDS = [txt('PLEASE STAND BY', '#1a1a2a', '#f2f2f2', 2.2), txt('EMERGENCY ALERT', '#c42b2a', '#ffffff', 2.2),
                   txt('STAY INDOORS', '#1a1a2a', '#ffd84a', 2.2), txt('WHRW 6', '#2a5ac8', '#ffffff', 2.2)];
      return {
        radius: 140,
        draw: function (pen, t) {
          if (!pen.near) return;
          for (var i = 0; i < pts.length; i++) {
            var p = pts[i], sz = sizes[i] || [5, 3.6];
            var f = frame([p[0], p[1], p[2] - 0.05], Math.PI);
            var mode = Math.floor(t / (3.5 + (i % 5)) + i * 7) % 6;
            if (Math.sin(t * 13 + i * 3) > 0.97) mode = 1;
            if (mode === 0) {
              for (var k = 0; k < 7; k++) {
                pen.part(f, 'box', [-sz[0] / 2 + (k + 0.5) * sz[0] / 7, 0, 0], [sz[0] / 7, sz[1], 0.05], BARS[k], { m: 'neon', a: 0.9 });
              }
            } else if (mode === 1) {
              pen.part(f, 'box', [0, 0, 0], [sz[0], sz[1], 0.05], '#5a5a62', { m: 'neon', a: 0.8 });
              for (var n = 0; n < 10; n++) {
                pen.part(f, 'box', [(hash(n + Math.floor(t * 20) + i) - 0.5) * sz[0] * 0.9,
                                    (hash(n * 3 + Math.floor(t * 20)) - 0.5) * sz[1] * 0.9, -0.02],
                         [sz[0] * 0.12, sz[1] * 0.06, 0.03], '#e8e8e8', { m: 'neon' });
              }
            } else if (mode === 5) {
              // the anchor: a blue backdrop, a head and shoulders, the desk
              pen.part(f, 'box', [0, 0, 0], [sz[0], sz[1], 0.05], '#1e3a6a', { m: 'neon', a: 0.85 });
              pen.part(f, 'box', [0, -sz[1] * 0.3, -0.03], [sz[0] * 0.5, sz[1] * 0.4, 0.03], '#2a2a32');
              pen.part(f, 'box', [0, sz[1] * 0.08 + Math.sin(t * 2 + i) * 0.05, -0.03], [sz[1] * 0.3, sz[1] * 0.34, 0.03],
                       '#7fb069');
              pen.part(f, 'box', [0, -sz[1] * 0.42, -0.04], [sz[0], sz[1] * 0.16, 0.03], '#c42b2a', { m: 'neon' });
            } else {
              pen.part(f, 'box', [0, 0, 0], [sz[0], sz[1], 0.05], '#ffffff', { m: 'neon', a: 0.9,
                       dec: CARDS[(mode + i) % CARDS.length] });
            }
          }
        }
      };
    });

    /* The ON AIR light over master control's door: on, and buzzing, and
       now and again off. */
    Rigs.register('tvstation_onair', function (spec) {
      var p = spec.p, DEC = txt('ON AIR', '#c42b2a', '#ffffff', 3.0);
      return {
        radius: 60,
        draw: function (pen, t) {
          var on = Math.sin(t * 0.7) > -0.8 || Math.sin(t * 31) > 0;
          pen.part(frame(p, Math.PI), 'box', [0, 0, 0], [4.2, 1.4, 0.4], on ? '#ff3a3a' : '#5a1a1a',
                   { m: on ? 'neon' : '', dec: DEC });
        }
      };
    });

    /* The weather wall: the county in green, a storm cell turning over it,
       the warning box. */
    Rigs.register('tvstation_weather', function (spec) {
      var p = spec.p, w = spec.w || 10, h = spec.h || 9, DEC = txt('STORM WARNING', '#c42b2a', '#ffffff', 3.5);
      return {
        radius: 60,
        draw: function (pen, t) {
          if (!pen.near) return;
          var f = frame(p, -Math.PI / 2);
          pen.part(f, 'box', [0, 0, 0], [w, h, 0.05], '#2a5a8a', { m: 'neon', a: 0.8 });
          for (var k = 0; k < 6; k++) {
            pen.part(f, 'box', [-w * 0.3 + (k % 3) * w * 0.25, -h * 0.25 + Math.floor(k / 3) * h * 0.3, -0.03],
                     [w * 0.22, h * 0.24, 0.02], '#3a8a3a');
          }
          var cx = Math.sin(t * 0.15) * w * 0.25, cy = Math.cos(t * 0.12) * h * 0.15;
          var rings = [['#3aa83a', 2.4], ['#e8d83a', 1.6], ['#e83a2a', 0.9], ['#c83ac8', 0.4]];
          for (var r = 0; r < rings.length; r++) {
            var s = rings[r][1] * (1 + Math.sin(t * 2 + r) * 0.08);
            pen.part(child(f, [cx, cy, -0.05 - r * 0.01], 0, 0, t * 0.5 + r), 'box', [0, 0, 0], [s * 1.4, s, 0.02],
                     rings[r][0], { m: 'neon', a: 0.85 });
          }
          pen.part(f, 'box', [0, h * 0.4, -0.08], [w * 0.6, h * 0.14, 0.02], '#ffffff', { m: 'neon', dec: DEC });
        }
      };
    });

    /* Captain Cosmo, the kids' show host -- an animatronic astronaut on his
       moon base, one of the maps' mannequins (static/js/game/mannequin.js,
       through LastLightFolk) half as big again as anybody: his glass
       helmet with its aerial blinking, the life-support pack on his back,
       the panel on his chest; waving, his head turning, swaying a little
       on his stand -- and his theme tune when somebody comes near. */
    Rigs.register('tvstation_cosmo', function (spec) {
      var p = spec.p, yaw = spec.yaw || 0, st = { heard: 0 }, S = 1.45;
      return {
        radius: 50,
        update: function (dt, t, ctx) {
          if (t - st.heard > 12 && ctx.sound && viewerNear(ctx, p, 24)) { st.heard = t; ctx.sound('ll_tvstation_jingle', p, 0.6); }
        },
        draw: function (pen, t) {
          var M = global.Mannequin, F = global.LastLightFolk;
          if (!M || !F) return;
          var f = frame(p, yaw + Math.sin(t * 0.4) * 0.2);
          var wv = M.wave(t * 0.6, -1);
          var o = { scale: S, t: t, hat: F.HATS.bubble, blink: Math.floor(t * 3) % 2 === 0,
                    kit: [{ k: 'backpack', c: '#c8c8c0' }], turn: Math.sin(t * 0.9) * 0.6, nod: -0.05,
                    ra: wv.ra, rx: wv.rx, la: -0.15, lx: 0.3, ll: 0, rl: 0, spread: 0.06 };
          var fr = F.person(pen, f, o);
          if (!fr) return;
          var B = M.body(), z = B.torso[0].size[2] / 2 + 0.06;
          pen.part(fr.trunk, 'rbox', [0, 1.3, z], [0.9, 0.62, 0.14], '#2a5ac8');
          if (pen.near) {
            for (var k = 0; k < 3; k++) {
              var lit = Math.floor(t * 2 + k) % 3 === 0;
              pen.part(fr.trunk, 'box', [-0.25 + k * 0.25, 1.22, z + 0.08], [0.14, 0.14, 0.04], lit ? ['#ff3a3a', '#ffd84a', '#3aff7a'][k] : '#1a2a4a',
                       lit ? { m: 'neon' } : null);
            }
          }
        }
      };
    });

    /* The studio cameras: heads panning to their marks, the red tally light
       on whichever one is "live". */
    Rigs.register('tvstation_cameras', function (spec) {
      var pts = spec.points || [], aim = spec.aim_p || [0, 0, 0];
      return {
        radius: 80,
        draw: function (pen, t) {
          var live = Math.floor(t / 7) % Math.max(1, pts.length);
          for (var i = 0; i < pts.length; i++) {
            var p = pts[i];
            var yaw = Math.atan2(aim[0] - p[0], aim[2] - p[2]) + Math.sin(t * 0.3 + i * 2) * 0.25;
            var f = child(frame(p, yaw), [0, 0, 0], Math.sin(t * 0.21 + i) * 0.08, 0, 0);
            pen.part(f, 'box', [0, 1.0, 0], [1.8, 1.8, 3.2], '#3a3a42');
            pen.part(f, 'cyl', [0, 1.0, 2.0], [1.2, 1.0, 1.2], '#1a1a1e', { rx: Math.PI / 2 });
            pen.part(f, 'box', [0, 1.0, -2.0], [2.2, 1.4, 0.4], '#2a2a32');
            pen.part(f, 'box', [0, 2.05, 1.2], [0.4, 0.3, 0.4], i === live ? '#ff2a2a' : '#4a1a1a', { m: i === live ? 'neon' : '' });
          }
        }
      };
    });

    /* The lamps on the lighting grid: swinging a little on their yokes; one
       has come loose and swings wide; a couple flicker. */
    Rigs.register('tvstation_grid_lights', function (spec) {
      var pts = spec.points || [];
      return {
        radius: 90,
        draw: function (pen, t) {
          for (var i = 0; i < pts.length; i++) {
            var p = pts[i];
            var wide = i === 7;
            var sw = Math.sin(t * (wide ? 1.4 : 0.6) + i) * (wide ? 0.6 : 0.05);
            var f = child(frame(p, hash(i) * TAU), [0, 0, 0], sw, 0, 0);
            pen.part(f, 'box', [0, -0.8, 0], [0.3, 1.6, 0.3], '#2a2a2e');
            pen.part(f, 'cyl', [0, -2.0, 0], [1.4, 1.6, 1.4], '#1a1a1e', { rx: 0.4 });
            var lit = !(i % 5 === 2 && Math.sin(t * 17 + i) > 0.3);
            pen.part(f, 'cyl', [0, -2.6, 0.32], [1.0, 0.1, 1.0], lit ? '#fff2c8' : '#5a5040', { rx: 0.4, m: lit ? 'neon' : '' });
          }
        }
      };
    });

    /* The weather radar on the roof: the dish going round, pinging. */
    Rigs.register('tvstation_radar', function (spec) {
      var p = spec.p, st = { last: 0 };
      return {
        radius: 120,
        update: function (dt, t, ctx) {
          if (Math.floor(t / 4) !== st.last) {
            st.last = Math.floor(t / 4);
            if (ctx.sound && viewerNear(ctx, p, 50)) ctx.sound('ll_tvstation_ping', p, 0.5);
          }
        },
        draw: function (pen, t) {
          var f = frame(p, t * 1.6);
          pen.part(f, 'box', [0, 0.4, 0], [1.6, 0.8, 1.6], '#8a8e94', { m: 'metal' });
          var dish = child(f, [0, 2.6, 0.4], -0.35, 0, 0);
          pen.part(dish, 'cyl', [0, 0, 0], [6.0, 0.5, 6.0], '#e8e8e2', { rx: Math.PI / 2 });
          pen.part(dish, 'box', [0, 0, 1.4], [0.3, 0.3, 2.8], '#8a8e94', { m: 'metal' });
          pen.part(f, 'box', [0, 1.4, 0], [0.5, 2.2, 0.5], '#8a8e94', { m: 'metal' });
        }
      };
    });

    /* The air handlers' fans, turning in their housings. */
    Rigs.register('tvstation_fans', function (spec) {
      var pts = spec.points || [];
      return {
        radius: 80,
        draw: function (pen, t) {
          for (var i = 0; i < pts.length; i++) {
            var f = frame(pts[i], t * (5 + i));
            for (var b = 0; b < 4; b++) pen.part(f, 'box', [0, 0.15, 0], [3.6, 0.1, 0.6], '#2a2e34', { ry: b * Math.PI / 4 });
            pen.part(f, 'cyl', [0, 0.2, 0], [0.8, 0.3, 0.8], '#4a4e54');
          }
        }
      };
    });

    /* The dish farm: dishes on their pedestals, re-aiming every so often to
       a new bird, slowly. */
    Rigs.register('tvstation_dishes', function (spec) {
      var pts = spec.points || [];
      return {
        radius: 160,
        draw: function (pen, t) {
          for (var i = 0; i < pts.length; i++) {
            var p = pts[i];
            var slot = Math.floor(t / 40 + i * 0.3);
            var k = Math.min(1, (t / 40 + i * 0.3 - slot) * 6);
            var y0 = hash(slot * 3 + i) * TAU, y1 = hash((slot + 1) * 3 + i) * TAU;
            var yaw = y0 + (y1 - y0) * (k * k * (3 - 2 * k));
            var f = frame(p, yaw);
            pen.part(f, 'box', [0, 0.6, 0], [1.6, 1.2, 1.6], '#8a8e94', { m: 'metal' });
            var d = child(f, [0, 3.4, 0], -0.7 - hash(i) * 0.3, 0, 0);
            pen.part(d, 'cyl', [0, 0, 0], [9.0, 0.6, 9.0], '#e8e8e2', { rx: Math.PI / 2 });
            pen.part(d, 'cyl', [0, 0, -0.4], [3.0, 0.6, 3.0], '#c8c8c0', { rx: Math.PI / 2 });
            for (var s = 0; s < 3; s++) {
              var a = s / 3 * TAU;
              pen.rod(point(d, [Math.cos(a) * 4.0, Math.sin(a) * 4.0, 0.3]), point(d, [0, 0, 4.0]), 0.15, '#8a8e94');
            }
            pen.part(d, 'box', [0, 0, 4.0], [0.6, 0.6, 0.8], '#4a4e54');
          }
        }
      };
    });

    /* The news chopper, down hard on the pad: the main rotor's drooping
       blades turning slowly in the wind, the tail rotor still spinning,
       smoke out of the engine, the beacon on its belly blinking. */
    Rigs.register('tvstation_chopper', function (spec) {
      var p = spec.p, st = { heard: 0 };
      return {
        radius: 80,
        update: function (dt, t, ctx) {
          if (t - st.heard > 14 && ctx.sound && viewerNear(ctx, p, 30)) { st.heard = t; ctx.sound('ll_tvstation_chopper', p, 0.5); }
        },
        draw: function (pen, t) {
          var spin = t * 0.5 + Math.sin(t * 0.3) * 0.4;
          var rotor = frame(p, spin);
          for (var b = 0; b < 4; b++) {
            var blade = child(rotor, [0, 0.2, 0], 0, b * Math.PI / 2, 0);
            pen.part(child(blade, [0, 0, 0], -0.08, 0, 0), 'box', [0, -0.3, 5.0], [0.9, 0.15, 10.0], '#2a2a2e');
          }
          var tail = child(frame([p[0], p[1] - 2.0, p[2] - 15.0], 0), [0.9, 0, 0], t * 14, 0, 0);
          for (var k = 0; k < 2; k++) pen.part(tail, 'box', [0, 0, 0], [0.15, 4.0, 0.4], '#2a2a2e', { rx: k * Math.PI / 2 });
          for (var s = 0; s < 6; s++) {
            var u = (t * 0.25 + s / 6) % 1;
            var q = 0.8 + u * 4;
            pen.part(frame([p[0] - 1 + u * 6, p[1] + 0.5 + u * 12, p[2] - 3 + u * 2], 0), 'sph', [0, 0, 0], [q, q, q],
                     '#5a5a5a', { a: 0.5 * (1 - u) });
          }
          var on = (t % 1.2) < 0.15;
          pen.part(frame([p[0], p[1] - 5.4, p[2] - 2], 0), 'sph', [0, 0, 0], [0.6, 0.6, 0.6], on ? '#ff3a3a' : '#5a1a1a',
                   { m: on ? 'neon' : '' });
        }
      };
    });

    /* The weather mast: the anemometer cups spinning in the gale, the wind
       sock streaming and snapping, the vane. */
    Rigs.register('tvstation_weathermast', function (spec) {
      var p = spec.p;
      return {
        radius: 80,
        draw: function (pen, t) {
          var cups = frame([p[0], p[1] + 1.4, p[2]], t * 9);
          pen.part(cups, 'cyl', [0, -0.7, 0], [0.3, 1.4, 0.3], '#8a8e94');
          for (var c = 0; c < 3; c++) {
            var arm = child(cups, [0, 0, 0], 0, c * TAU / 3, 0);
            pen.part(arm, 'box', [0, 0, 1.0], [0.15, 0.15, 2.0], '#8a8e94');
            pen.part(arm, 'sph', [0, 0, 2.1], [0.7, 0.7, 0.7], '#e8e8e2');
          }
          var dir = 0.8 + wander(t * 0.2, 3) * 0.5;
          var sock = frame([p[0], p[1] - 3.0, p[2]], dir);
          pen.part(sock, 'box', [0, 0, 0.4], [0.2, 0.2, 0.8], '#8a8e94');
          for (var k = 0; k < 5; k++) {
            var s = 1.2 - k * 0.15;
            pen.part(child(sock, [0, Math.sin(t * 9 + k) * 0.1 * k, 1.0 + k * 1.0], 0, Math.sin(t * 7 + k) * 0.08, 0),
                     'box', [0, 0, 0.5], [s, s, 1.0], k % 2 ? WHITE : '#ff7a1a');
          }
          var vane = frame([p[0], p[1] + 3.2, p[2]], dir + Math.PI);
          pen.part(vane, 'box', [0, 0, 0.6], [0.15, 0.15, 2.6], '#2a2a2e');
          pen.part(vane, 'box', [0, 0, -0.8], [0.1, 1.0, 1.0], '#2a2a2e');
        }
      };
    });

    /* The horns on the mast: while the alert sounds they pulse, and rings of
       noise go out across the hill. */
    Rigs.register('tvstation_horns', function (spec) {
      var p = spec.p, st = { lure: -100 };
      return {
        radius: 300,
        event: function (kind) { if (kind === 'lure') st.lure = Rigs.clock(); },
        draw: function (pen, t) {
          var on = t - st.lure < 16;
          for (var k = 0; k < 4; k++) {
            var f = frame(p, k * Math.PI / 2);
            pen.part(f, 'cone', [0, 0, 4.6], [3.0, 3.0, 3.0], '#c8c8c0', { rx: Math.PI / 2, m: 'metal' });
            pen.part(f, 'box', [0, 0, 3.4], [0.6, 0.6, 1.6], '#8a8e94');
          }
          if (!on) return;
          var u = ((t - st.lure) * 0.8) % 1;
          for (var r = 0; r < 3; r++) {
            var q = (u + r / 3) % 1;
            pen.part(frame(p, 0), 'cyl', [0, 0, 0], [10 + q * 160, 0.3, 10 + q * 160], '#ff4a4a', { m: 'neon', a: 0.25 * (1 - q) });
          }
        }
      };
    });

    /* The news van in the creek: its amber light bar still turning, the mast
       swaying in the wind, the headlights on under the water. */
    Rigs.register('tvstation_van', function (spec) {
      var p = spec.p;
      return {
        radius: 120,
        draw: function (pen, t) {
          var bar = frame([p[0], p[1] + 0.3, p[2] + 2.5], 0);
          pen.part(bar, 'box', [0, 0, 0], [4.0, 0.5, 1.0], '#2a2a2e');
          var ph = (t * 3) % 1;
          pen.part(bar, 'box', [-1.2, 0.3, 0], [1.0, 0.6, 0.9], ph < 0.5 ? '#ffb02a' : '#6a4a1a', { m: ph < 0.5 ? 'neon' : '' });
          pen.part(bar, 'box', [1.2, 0.3, 0], [1.0, 0.6, 0.9], ph >= 0.5 ? '#ffb02a' : '#6a4a1a', { m: ph >= 0.5 ? 'neon' : '' });
          var m = child(frame([p[0], p[1] + 6.0, p[2] + 4.0], 0), [0, 0, 0], Math.sin(t * 1.3) * 0.08, 0, Math.sin(t * 0.9) * 0.06);
          pen.part(m, 'cyl', [0, 3.0, 0], [0.4, 6.0, 0.4], '#c8c8c0', { m: 'metal' });
          pen.part(m, 'cyl', [0, 6.2, 0], [2.4, 0.4, 2.4], '#e8e8e2', { rx: 1.2 });
          for (var s = -1; s <= 1; s += 2) {
            pen.part(frame([p[0] + s * 1.8, p[1] - 4.2, p[2] - 5.6], 0), 'box', [0, 0, 0], [1.2, 0.8, 0.1], '#fff3c4',
                     { m: 'neon', a: 0.6 });
          }
        }
      };
    });

    /* Neon signs: the diner's and the motel's, buzzing, a letter or two
       going out.  Each faces -z. */
    Rigs.register('tvstation_neon', function (spec) {
      var pts = spec.points || [], words = spec.words || [];
      var COLS = ['#ff4a8a', '#4ae8ff'];
      return {
        radius: 300,
        draw: function (pen, t) {
          for (var i = 0; i < pts.length; i++) {
            var w = words[i] || '', p = pts[i];
            var on = !(Math.sin(t * 0.6 + i * 2) > 0.92 && Math.sin(t * 40) > 0);
            var dec = txt(w, '#140a14', on ? COLS[i % 2] : '#3a2a3a', Math.max(1, w.length * 0.55));
            pen.part(frame(p, Math.PI), 'box', [0, 0, 0], [Math.max(6, w.length * 1.9), 3.6, 0.2], on ? COLS[i % 2] : '#3a2a3a',
                     { m: on ? 'neon' : '', dec: dec });
          }
        }
      };
    });

    /* The substation: arcs jumping between the insulators, sparks falling,
       a crack you hear from the road. */
    Rigs.register('tvstation_sparks', function (spec) {
      var pts = spec.points || [], st = { last: -1 };
      return {
        radius: 160,
        update: function (dt, t, ctx) {
          var n = Math.floor(t / 2.3);
          if (n !== st.last) {
            st.last = n;
            var p = pts[n % pts.length];
            if (p && ctx.sound && viewerNear(ctx, p, 80)) ctx.sound('ll_tvstation_spark', p, 0.8);
          }
        },
        draw: function (pen, t) {
          var n = Math.floor(t / 2.3), u = (t / 2.3) - n;
          if (u > 0.3) return;
          var p = pts[n % pts.length];
          if (!p) return;
          var a = 1 - u / 0.3;
          var last = [p[0] - 2, p[1], p[2]];
          for (var k = 1; k <= 5; k++) {
            var next = [p[0] - 2 + k * 0.8, p[1] + 0.6 + (hash(n * 7 + k) - 0.5) * 1.6, p[2] + (hash(n * 3 + k) - 0.5) * 1.4];
            pen.rod(last, next, 0.25, '#c8e0ff', { m: 'neon', a: a });
            last = next;
          }
          for (var s = 0; s < 8; s++) {
            pen.part(frame([p[0] + (hash(s + n) - 0.5) * 3, p[1] - u * 20 * hash(s * 3 + n), p[2] + (hash(s * 5 + n) - 0.5) * 3], 0),
                     'box', [0, 0, 0], [0.2, 0.2, 0.2], '#ffe08a', { m: 'neon', a: a });
          }
          pen.part(frame(p, 0), 'sph', [0, 0, 0], [6, 6, 6], '#8ab0ff', { m: 'neon', a: 0.25 * a });
        }
      };
    });

    /* The news crawl over the lobby: words sliding along a red band. */
    Rigs.register('tvstation_ticker', function (spec) {
      var p = spec.p, w = spec.w || 40;
      var LINES = [txt('EMERGENCY ALERT IN EFFECT FOR HARROW COUNTY', '#c42b2a', '#ffffff', 10),
                   txt('STAY INDOORS  LOCK YOUR DOORS', '#c42b2a', '#ffffff', 10),
                   txt('WHRW 6 WILL REMAIN ON THE AIR', '#c42b2a', '#ffffff', 10)];
      return {
        radius: 70,
        draw: function (pen, t) {
          if (!pen.near) return;
          var f = frame(p, Math.PI);
          pen.part(f, 'box', [0, 0, 0], [w, 1.3, 0.1], '#8a1a1a', { m: 'neon', a: 0.8 });
          var seg = 13, k = (t * 3) % seg;
          for (var i = 0; i < 4; i++) {
            var x = -w / 2 + ((k + i * seg) % (seg * 4)) - seg / 2;
            if (x < -w / 2 + seg / 2 || x > w / 2 - seg / 2) continue;
            pen.part(f, 'box', [x, 0, -0.07], [seg - 0.4, 1.1, 0.02], '#ffffff', { m: 'neon', dec: LINES[i % LINES.length] });
          }
        }
      };
    });

    /* The station flag, whipping in the storm. */
    Rigs.register('tvstation_flag', function (spec) {
      var pts = spec.points || [], DEC = txt('6', SIX, '#ffffff', 1.4);
      return {
        radius: 100,
        draw: function (pen, t) {
          for (var i = 0; i < pts.length; i++) {
            var p = pts[i];
            for (var k = 0; k < 6; k++) {
              var u = (k + 0.5) / 6, wave = Math.sin(t * 9 + k * 1.2) * 0.9 * u;
              pen.part(frame([p[0] + 0.3 + u * 7, p[1] - 2.2, p[2] + wave], 0), 'box', [0, 0, 0], [7 / 6 + 0.05, 4.2, 0.12],
                       SIX, { ry: Math.cos(t * 9 + k) * 0.3, dec: k === 2 ? DEC : null });
            }
          }
        }
      };
    });

    /* The floodlights on the hillside letters: beams up each letter in the
       rain, one of them failing. */
    Rigs.register('tvstation_letters', function (spec) {
      var p = spec.p, xs = spec.xs || [];
      return {
        radius: 300,
        draw: function (pen, t) {
          for (var i = 0; i < xs.length; i++) {
            var lit = i !== 2 || Math.sin(t * 7) * Math.sin(t * 2.3) > -0.2;
            if (!lit) continue;
            var x = xs[i] + 2.5 * 2.7;
            pen.rod([x, p[1] + 0.9, p[2] - 3.2], [x, p[1] + 20, p[2] - 0.8], 8, '#fff2c8', { m: 'neon', a: 0.07 }, 'box');
          }
        }
      };
    });

    /* The roadblock: the police light bars going red and blue, the whoop
       now and then. */
    Rigs.register('tvstation_police', function (spec) {
      var pts = spec.points || [], st = { heard: 0 };
      return {
        radius: 200,
        update: function (dt, t, ctx) {
          if (t - st.heard > 11 && pts[0] && ctx.sound && viewerNear(ctx, pts[0], 70)) { st.heard = t; ctx.sound('ll_tvstation_whoop', pts[0], 0.5); }
        },
        draw: function (pen, t) {
          for (var i = 0; i < pts.length; i++) {
            var p = pts[i], ph = (t * 2.4 + i * 0.3) % 1;
            pen.part(frame(p, 0), 'box', [-0.8, 0, 0], [1.2, 0.4, 0.9], ph < 0.5 ? '#ff2a2a' : '#4a1010', { m: ph < 0.5 ? 'neon' : '' });
            pen.part(frame(p, 0), 'box', [0.8, 0, 0], [1.2, 0.4, 0.9], ph >= 0.5 ? '#2a5aff' : '#10184a', { m: ph >= 0.5 ? 'neon' : '' });
            pen.part(frame(p, 0), 'sph', [0, 0, 0], [10, 6, 10], ph < 0.5 ? '#ff2a2a' : '#2a5aff', { m: 'neon', a: 0.06 });
          }
        }
      };
    });

    /* The motel's drained pool: rainwater in the deep end, an inflatable
       flamingo going round in it -- and something under the water that
       nudges it now and then. */
    Rigs.register('tvstation_pool', function (spec) {
      var p = spec.p;
      return {
        radius: 80,
        draw: function (pen, t) {
          pen.part(frame([p[0], p[1] + 0.35, p[2]], 0), 'box', [0, 0, 0], [14.0, 0.3, 11.0], '#2a4a5a', { a: 0.8 });
          var a = t * 0.2;
          var bump = Math.max(0, Math.sin(t * 0.37)) > 0.97 ? 0.8 : 0;
          var f = frame([p[0] + Math.cos(a) * 3.5, p[1] + 0.6 + Math.sin(t * 2) * 0.1 + bump, p[2] + Math.sin(a) * 3.0], -a);
          pen.part(f, 'box', [0, 0.3, 0], [1.8, 0.8, 2.6], '#ff7ab8');
          pen.part(f, 'box', [0, 1.6, 1.0], [0.4, 2.2, 0.4], '#ff7ab8');
          pen.part(f, 'box', [0, 2.7, 1.4], [0.5, 0.5, 0.9], '#ff7ab8');
          pen.part(f, 'box', [0, 2.6, 2.0], [0.2, 0.3, 0.4], '#2a2a2a');
          if (bump) pen.part(frame([p[0] + Math.cos(a) * 3.5, p[1] + 0.55, p[2] + Math.sin(a) * 3.0 + 1.2], 0), 'box',
                             [0, 0, 0], [0.9, 0.3, 0.9], '#6fae55');
        }
      };
    });

    /* The newsroom's world clocks: four faces, four cities, the second hands
       sweeping -- they all stopped at a minute past six, except they didn't. */
    Rigs.register('tvstation_clocks', function (spec) {
      var pts = spec.points || [], OFF = [0, 5, 8, 14];
      return {
        radius: 60,
        draw: function (pen, t) {
          if (!pen.near) return;
          for (var i = 0; i < pts.length; i++) {
            var f = frame(pts[i], Math.PI);
            pen.part(f, 'cyl', [0, 0, 0], [2.2, 0.15, 2.2], '#f2f2ee', { rx: Math.PI / 2 });
            var hr = ((18 + OFF[i]) % 12 + t / 3600) / 12 * TAU, mn = (1 + t / 60) / 60 * TAU, sc = (t % 60) / 60 * TAU;
            pen.part(child(f, [0, 0, -0.1], 0, 0, -hr), 'box', [0, 0.35, 0], [0.12, 0.7, 0.04], '#1a1a1a');
            pen.part(child(f, [0, 0, -0.12], 0, 0, -mn), 'box', [0, 0.5, 0], [0.08, 1.0, 0.04], '#1a1a1a');
            pen.part(child(f, [0, 0, -0.14], 0, 0, -sc), 'box', [0, 0.5, 0], [0.04, 1.0, 0.04], '#c42b2a');
          }
        }
      };
    });

    /* The tape decks on master control's racks: reels turning. */
    Rigs.register('tvstation_reels', function (spec) {
      var pts = spec.points || [];
      return {
        radius: 50,
        draw: function (pen, t) {
          if (!pen.near) return;
          for (var i = 0; i < pts.length; i++) {
            for (var r = -1; r <= 1; r += 2) {
              var f = child(frame([pts[i][0], pts[i][1], pts[i][2] + r * 0.6], Math.PI / 2), [0, 0, 0], 0, 0,
                            t * (2 + i * 0.3) * r);
              pen.part(f, 'cyl', [0, 0, 0], [1.0, 0.1, 1.0], '#8a8e94', { rx: Math.PI / 2, m: 'metal' });
              pen.part(f, 'box', [0, 0, -0.06], [0.9, 0.15, 0.04], '#2a2a2e');
            }
          }
        }
      };
    });
  }

  // ======================================================= arrival scene
  var Intro = global.AreaIntro;
  if (Intro) {
    var K = Intro.kit;
    var VW = K.VW, VH = K.VH, HEAVY = K.HEAVY;
    var seg = K.seg, lerp = K.lerp, outCubic = K.outCubic, dot = K.dot, additive = K.additive;
    var roundRect = K.roundRect, fitSize = K.fitSize, spaced = K.spaced, between = K.between;

    Intro.register('tvstation', {
      tagline: 'The six o\'clock news never ended. Somebody is still on the air.',
      accent: '#e83a3a',
      cues: [[0.25, 'll_tvstation_static', 0.8], [1.2, 'll_tvstation_alert', 0.7], [2.55, 'll_clunk', 0.9]],
      shakes: [[0.9, 6, 0.3], [2.55, 7, 0.3]],
      tagY: 836, tagAt: 3.0,
      setup: function (r) {
        var d = { rain: [], zeds: [], lights: [], flash: [0.9, 3.7, 5.6] };
        for (var i = 0; i < 160; i++) d.rain.push({ x: r() * VW, y: r() * VH, v: between(r, 700, 1100), l: between(r, 10, 24) });
        for (i = 0; i < 9; i++) d.zeds.push({ x: 300 + i * 120 + between(r, -30, 30), y: 0, s: between(r, 0.9, 1.4), p: r() * 6 });
        return d;
      },
      draw: function (ctx, t, d) {
        var flash = 0;
        d.flash.forEach(function (ft) { var u = t - ft; if (u > 0 && u < 0.35) flash = Math.max(flash, 1 - u / 0.35); });
        var g = ctx.createLinearGradient(0, 0, 0, VH);
        g.addColorStop(0, flash > 0 ? '#5a6a9a' : '#0c1020'); g.addColorStop(0.7, '#1e2638'); g.addColorStop(1, '#141a24');
        ctx.fillStyle = g; ctx.fillRect(0, 0, VW, VH);
        // the hill in tiers, the station on it, the mast
        ctx.fillStyle = flash > 0 ? '#3a4a3a' : '#141c16';
        var tiers = [[0, 760, 1600], [120, 700, 1360], [240, 640, 1120], [360, 580, 880], [460, 520, 680]];
        tiers.forEach(function (tr) { ctx.fillRect(tr[0], tr[1], tr[2], VH - tr[1]); });
        ctx.fillStyle = '#20242c'; ctx.fillRect(560, 452, 300, 70);
        ctx.fillStyle = '#ffe8a0';
        for (var w = 0; w < 9; w++) if (Math.sin(t * 3 + w * 2) > -0.6) ctx.fillRect(576 + w * 31, 474, 16, 12);
        var mx = 1000, my = 520;
        ctx.strokeStyle = '#3a3e46'; ctx.lineWidth = 3;
        ctx.beginPath(); ctx.moveTo(mx - 26, my); ctx.lineTo(mx - 2, 120); ctx.lineTo(mx + 2, 120); ctx.lineTo(mx + 26, my); ctx.stroke();
        for (var k = 0; k < 12; k++) {
          var yy = my - k * 33.3, hw = 26 - k * 2.0;
          ctx.beginPath(); ctx.moveTo(mx - hw, yy); ctx.lineTo(mx + hw - 2.0, yy - 33.3); ctx.moveTo(mx + hw, yy);
          ctx.lineTo(mx - hw + 2.0, yy - 33.3); ctx.stroke();
        }
        var on = Math.floor(t * 1.4) % 2 === 0;
        additive(ctx, function () {
          for (var b = 0; b < 5; b++) if ((b % 2 === 0) === on) dot(ctx, '#ff3030', mx, my - 80 - b * 80, 26, 0.9);
        });
        // the hillside letters, lit from below
        ctx.font = '900 58px ' + HEAVY; ctx.textAlign = 'center'; ctx.fillStyle = '#e8e8e0';
        ['W', 'H', 'R', 'W'].forEach(function (c, i) { ctx.fillText(c, 470 + i * 80, 690); });
        // lightning down onto the mast
        if (flash > 0.3) {
          ctx.strokeStyle = 'rgba(230,240,255,' + flash.toFixed(2) + ')'; ctx.lineWidth = 5;
          ctx.beginPath(); ctx.moveTo(mx + 240, 0);
          var lx = mx + 240, ly = 0;
          for (var s = 1; s < 6; s++) { lx = mx + 240 * (1 - s / 6) + (s % 2 ? 26 : -26); ly = -20 + 140 * s / 6; ctx.lineTo(lx, ly); }
          ctx.lineTo(mx, 120); ctx.stroke();
          ctx.fillStyle = 'rgba(200,210,255,' + (flash * 0.25).toFixed(2) + ')'; ctx.fillRect(0, 0, VW, VH);
        }
        // the dead coming up the hill in silhouette
        var L = global.LastLightScenes;
        d.zeds.forEach(function (z, i) {
          var k2 = seg(t, 1.6 + i * 0.12, 2.4 + i * 0.12);
          if (k2 <= 0) return;
          ctx.save(); ctx.globalAlpha = k2 * 0.9;
          if (L && L.shambler) L.shambler(ctx, z.x + (t - 1.6) * 12, 870, 2.4 * z.s, t, ['#1a1e24', '#1a1e24', '#2a3a2a'], 1, z.p);
          ctx.restore();
        });
        // rain
        ctx.strokeStyle = 'rgba(170,190,220,0.45)'; ctx.lineWidth = 1.5;
        ctx.beginPath();
        d.rain.forEach(function (rd) {
          var y = (rd.y + t * rd.v) % (VH + 40) - 20, x = (rd.x + t * rd.v * 0.18) % VW;
          ctx.moveTo(x, y); ctx.lineTo(x + rd.l * 0.18, y + rd.l);
        });
        ctx.stroke();
        // the CRT: scanlines and the curve of the glass
        ctx.fillStyle = 'rgba(0,0,0,0.18)';
        for (var sl = 0; sl < VH; sl += 4) ctx.fillRect(0, sl, VW, 1);
        var vg = ctx.createRadialGradient(VW / 2, VH / 2, VH * 0.4, VW / 2, VH / 2, VH * 0.95);
        vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, 'rgba(0,0,0,0.75)');
        ctx.fillStyle = vg; ctx.fillRect(0, 0, VW, VH);
        // colour bars to begin with, breaking up into the picture
        var bars = 1 - seg(t, 0.25, 0.9);
        if (bars > 0) {
          var BC = ['#c0c0c0', '#c0c000', '#00c0c0', '#00c000', '#c000c0', '#c00000', '#0000c0'];
          ctx.globalAlpha = bars;
          for (var bc = 0; bc < 7; bc++) { ctx.fillStyle = BC[bc]; ctx.fillRect(bc * VW / 7, 0, VW / 7 + 1, VH * 0.75); }
          ctx.globalAlpha = 1;
        }
      },
      title: function (ctx, t, d, run) {
        var name = (run.info.name || 'WHRW Channel 6').toUpperCase();
        var k = outCubic(seg(t, 0.6, 1.2));
        if (k <= 0) return;
        ctx.save();
        // the lower third: the red BREAKING tag, the blue bar, the crawl
        var x0 = lerp(-1200, 0, k);
        ctx.translate(x0, 0);
        ctx.fillStyle = '#c42b2a'; ctx.fillRect(120, 556, 250, 64);
        ctx.font = '900 40px ' + HEAVY; ctx.fillStyle = '#ffffff'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.fillText('BREAKING', 245, 590);
        ctx.fillStyle = '#1e2a4a'; ctx.fillRect(370, 556, 1110, 64);
        var size = fitSize(ctx, name, '900 #px ' + HEAVY, 46, 1060, 0.02);
        ctx.font = '900 ' + size + 'px ' + HEAVY; ctx.textAlign = 'left'; ctx.fillStyle = '#ffffff';
        ctx.fillText(name, 392, 590);
        ctx.fillStyle = '#2a5ac8'; ctx.fillRect(120, 620, 1360, 40);
        ctx.font = 'bold 22px ' + HEAVY; ctx.fillStyle = '#ffffff';
        ctx.save(); ctx.beginPath(); ctx.rect(120, 620, 1360, 40); ctx.clip();
        spaced(ctx, 'SIGNAL HILL  ·  MASTER CONTROL  ·  THE MAST DECK  ·  STAY TUNED', 1480 - ((t * 260) % 2200), 641, 3);
        ctx.restore();
        // the logo bug in the corner
        ctx.fillStyle = 'rgba(255,255,255,0.85)'; ctx.font = '900 54px ' + HEAVY; ctx.textAlign = 'right';
        ctx.fillText('6', 1480, 150);
        ctx.font = 'bold 20px ' + HEAVY; ctx.fillText('WHRW', 1480, 182);
        // the alert stamped across, at the clunk
        var a = seg(t, 2.45, 2.6);
        if (a > 0) {
          ctx.save(); ctx.translate(800, 360); ctx.rotate(-0.06); ctx.scale(lerp(1.8, 1, a), lerp(1.8, 1, a));
          ctx.globalAlpha *= a;
          ctx.fillStyle = '#c42b2a'; roundRect(ctx, -420, -50, 840, 100, 10); ctx.fill();
          ctx.font = '900 56px ' + HEAVY; ctx.fillStyle = '#ffffff'; ctx.textAlign = 'center';
          ctx.fillText('EMERGENCY ALERT', 0, 4);
          ctx.restore();
        }
        ctx.restore();
      }
    });
  }

  // ===================================================== world-page picture
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    /* Signal Hill at night in the storm: the mast with its red lights and
       the bolt coming down on it, the team on the deck, the dead coming up
       the stair-road past the hillside letters. */
    Thumbs.registerWorld('ll_tvstation', {
      camera: [[-14, 50, 46], [42, 44, 122], 62],
      sky: { top: '#0c1020', horizon: '#2a3246', sun: [0.35, 0.5, -0.6], clouds: 0.95, tint: '#8a98b8' },
      build: function (parts, k) {
        var TURF = '#3e5a34', ROCK = '#5a5850';
        // the summit and the terraces falling away from it
        k.box([20, 15, 110], [220, 30, 120], TURF, { st: 1 });
        k.box([20, 12, 40], [260, 24, 30], '#4a6a3c', { st: 1 });
        k.box([20, 22.5, 55.1], [218, 3, 0.2], ROCK);
        // the station on the summit, its lit windows
        k.box([-50, 37, 120], [70, 14, 34], '#d8d2c0');
        k.box([-50, 44.6, 120], [70, 1.2, 34], '#5a5c60');
        for (var w = 0; w < 6; w++) k.box([-78 + w * 11, 36, 102.9], [6, 4, 0.2], '#ffe8a0', { m: 'neon' });
        k.box([-50, 32, 102.6], [70, 4, 0.4], '#7a4a3a');
        // the mast, its red lights, the deck with the team on it
        for (var s = 0; s < 10; s++) {
          var hw = 5 - s * 0.4;
          [[-1, -1], [1, -1], [-1, 1], [1, 1]].forEach(function (c) {
            k.box([52 + c[0] * hw, 30 + s * 15 + 7.5, 130 + c[1] * hw], [0.9, 15, 0.9], s % 2 ? '#d82a2a' : '#eeeee8');
          });
          k.shape('sph', [52 + hw + 0.7, 30 + s * 15 + 15, 130 - hw - 0.7], [1.3, 1.3, 1.3], '#ff2a2a', { m: 'neon' });
        }
        k.box([52, 41.6, 126], [34, 0.8, 30], '#6a6e74');
        k.box([52, 42.7, 111.3], [34, 1.4, 0.6], '#c8a83a');
        k.survivor(44, 116, Math.PI + 0.3, 0, 42);
        k.survivor(52, 115, Math.PI + 0.1, 1, 42);
        k.survivor(60, 117, Math.PI - 0.2, 2, 42);
        // the bolt coming down on the mast's top
        var bx = 90, by = 230;
        for (var b = 0; b < 7; b++) {
          var nx = bx - 5 + (b % 2 ? -7 : 7), ny = by - 13;
          k.box([(bx + nx) / 2, (by + ny) / 2, 130], [1.4, 14, 1.4], '#e8f0ff', { m: 'neon', r: [0, 0, Math.atan2(nx - bx, by - ny)] });
          bx = nx; by = ny;
        }
        // the dead across the car park, coming for the deck
        var Z = [[30, 84, 0.4], [38, 78, 0.2], [24, 92, 0.6], [46, 86, 0.1], [16, 80, 0.5], [34, 96, 0.3],
                 [54, 92, -0.2], [20, 70, 0.5], [42, 70, 0.1], [8, 88, 0.6]];
        Z.forEach(function (z, i) { k.zombie(i === 3 ? 'brute' : 'common', z[0], z[1], z[2], i % 4, 'tvstation', i, 30); });
        // the news van, a car, the lamp
        k.box([70, 33.7, 84], [5.6, 6, 12], '#eeeee8');
        k.box([72.9, 34, 84], [0.2, 2.4, 6], '#2a5ac8');
        k.box([84, 31.9, 74], [5, 2.5, 11], '#8a2a2a');
        k.box([92, 37, 70], [0.8, 14, 0.8], '#4a5057');
        k.box([92, 44.2, 70], [3, 0.6, 1.6], '#ffe2a8', { m: 'neon' });
      }
    });
  }
})(window);
