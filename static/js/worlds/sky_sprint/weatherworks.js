/* The Weatherworks (app/game/maps/events/sky_sprint/weatherworks.py): the
   factory in the clouds where the weather is made.  This script carries the
   course's moving scenery, its arrival scene and its world-page picture:

     weatherworks_raincloud  rain clouds raining into the tank (thundery in
                             the storm)
     weatherworks_gauge      dials, a barometer and the forecast board, their
                             needles wandering (the barometer drops in the
                             storm; the board shows tomorrow's weather)
     weatherworks_steam      steam and new-made cloud puffing from the pipes
     weatherworks_snowmaker  a snow cannon blowing frost into the cold room
     weatherworks_snowman    snowmen about the frost room -- they turn their
                             heads to watch you go by
     weatherworks_vane       a weathervane (or cup anemometer) on a roof
     weatherworks_windsock   a windsock filling and sagging
     weatherworks_rainbow    sparkles running down the rainbow chute
     weatherworks_sun        the sun machine: a great golden sun, its rays
                             turning, flaring for every finisher
     weatherworks_storm      the storm's thunderheads and lightning (twist)
     weatherworks_bottles    lightning kept in bottles, crackling -- come close
                             and one zaps
     weatherworks_kite       kites flying on the wind
     weatherworks_fan        the wind department's great fans
     weatherworks_snowflakes snowflakes drifting in the frost room
     weatherworks_balloon    weather balloons going up
     weatherworks_clerk      the weather clerk at the dispatch desk: he waves
                             racers off, and pulls the storm lever in the twist
     weatherworks_paddle     a paddle stirring a vat of rainbow paint */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2;
  var BRASS = '#c8a040', STEEL = '#8a9aa8', CLOUD = '#f4f8ff', INK = '#1a1a1e', SUN = '#ffc830';
  var RAINBOW = ['#e8302a', '#ff8a1a', '#ffd23a', '#4ab04a', '#2a8ae8', '#4a3ab8', '#a83ad8'];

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
    var puff = function (pen, f, s, col) {
      pen.part(f, 'sph', [0, 0, 0], [s * 1.6, s, s * 1.4], col || CLOUD);
      pen.part(f, 'sph', [s * 0.7, s * 0.2, 0], [s, s * 0.8, s], col || CLOUD);
      pen.part(f, 'sph', [-s * 0.7, s * 0.1, s * 0.2], [s * 1.1, s * 0.8, s], col || CLOUD);
    };

    Rigs.register('weatherworks_raincloud', function (spec) {
      var seed = spec.seed || 0;
      return {
        radius: 90,
        draw: function (pen, t, c) {
          var storm = twistOn(c), f = frame([spec.p[0] + Math.sin(t * 0.3 + seed) * 1.5, spec.p[1], spec.p[2]], seed, 1);
          puff(pen, f, 3.4, storm ? '#7a8498' : '#c8d4e4');
          for (var k = 0; k < 10; k++) {
            var u = (t * 1.6 + hash(k + seed)) % 1;
            pen.part(f, 'box', [hash(k * 3 + seed) * 6 - 3, -1.5 - u * 12, hash(k * 5 + seed) * 4 - 2], [0.08, 0.9, 0.08], '#8ac8f8', { a: 0.8 });
          }
          if (storm && Math.sin(t * 7 + seed * 3) > 0.96) {
            pen.part(f, 'box', [0, -6, 0], [0.4, 10, 0.4], '#fff8a0', { m: 'neon', rz: 0.3 });
          }
        }
      };
    });

    Rigs.register('weatherworks_gauge', function (spec) {
      var style = spec.style || 'dial', seed = spec.seed || 0;
      var ICONS = [['#ffc830', 'sun'], ['#f4f8ff', 'cloud'], ['#5a8ac8', 'rain'], ['#e8f8ff', 'snow'], ['#fff8a0', 'bolt']];
      return {
        radius: 40,
        draw: function (pen, t, c) {
          var f = frame(spec.p, spec.yaw || 0, 1);
          if (style === 'board') {
            // the forecast board: five days, each one's picture
            var day = Math.floor(t / 6 + seed);
            for (var k = 0; k < 3; k++) {
              var ic = ICONS[(day + k) % ICONS.length], g = child(f, [(k - 1) * 1.1, 0, 0.12], 0, 0, 0);
              pen.part(g, 'box', [0, 0, 0], [1.0, 1.0, 0.05], '#2a3a4a');
              pen.part(g, 'sph', [0, 0.05, 0.05], [0.6, 0.6, 0.1], ic[0], { m: 'neon' });
            }
            return;
          }
          pen.part(f, 'cyl', [0, 0, 0], [2.2, 0.3, 2.2], BRASS, { rx: Math.PI / 2, m: 'metal' });
          pen.part(f, 'cyl', [0, 0, 0.18], [1.9, 0.06, 1.9], '#f8f4e8', { rx: Math.PI / 2 });
          var a = style === 'barometer' ? (twistOn(c) ? 2.2 : 0.2) + Math.sin(t * 0.4 + seed) * 0.3 : Math.sin(t * 1.3 + seed) * 1.1 + Math.sin(t * 7) * 0.05;
          pen.part(child(f, [0, 0, 0.24], 0, 0, -a), 'box', [0, 0.45, 0], [0.08, 0.9, 0.04], '#c8302a');
          for (var m = 0; m < 7; m++) {
            var ma = -1.6 + m * 0.53;
            pen.part(f, 'box', [Math.sin(ma) * 0.78, Math.cos(ma) * 0.78, 0.22], [0.05, 0.18, 0.03], INK, { rz: -ma });
          }
        }
      };
    });

    Rigs.register('weatherworks_steam', function (spec) {
      var seed = spec.seed || 0, big = spec.big ? 2.6 : 1;
      return {
        radius: 80,
        draw: function (pen, t) {
          for (var k = 0; k < 5; k++) {
            var u = (t * 0.35 + k / 5 + seed * 0.13) % 1, s = (0.8 + u * 2.4) * big;
            var p = [spec.p[0] + Math.sin(u * 4 + k + seed) * big, spec.p[1] + u * 9 * big, spec.p[2] + Math.cos(u * 3 + k) * big * 0.6];
            pen.part(frame(p, 0, 1), 'sph', [0, 0, 0], [s, s * 0.8, s], '#ffffff', { a: 0.7 * (1 - u), m: 'glass' });
          }
        }
      };
    });

    Rigs.register('weatherworks_snowmaker', function (spec) {
      var seed = spec.seed || 0;
      return {
        radius: 60,
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw || 0, 1);
          pen.part(f, 'cyl', [0, 0, 0], [2.2, 3.4, 2.2], '#dfe8f4', { rx: Math.PI / 2 - 0.4, m: 'metal' });
          pen.part(f, 'torus', [0, 0.7, 1.6], [2.4, 0.4, 2.4], BRASS, { rx: Math.PI / 2 - 0.4, m: 'metal' });
          for (var k = 0; k < 12; k++) {
            var u = (t * 0.8 + k / 12 + seed) % 1;
            pen.part(f, 'box', [Math.sin(k * 2.3 + t) * u * 2.5, 0.8 + u * 1.5 - u * u * 3, 1.8 + u * 9], [0.3, 0.3, 0.3], '#ffffff', { a: 1 - u, ry: t * 3 + k });
          }
        }
      };
    });

    Rigs.register('weatherworks_snowman', function (spec) {
      var look = 0, seed = spec.seed || 0;
      return {
        radius: 50,
        update: function (dt, t, c) {
          var who = near(c, spec.p, 16, 8), want = 0;
          if (who) want = Math.atan2(who.pos[0] - spec.p[0], who.pos[2] - spec.p[2]) - (spec.yaw || 0);
          while (want > Math.PI) want -= TAU;
          while (want < -Math.PI) want += TAU;
          look = Rigs.approachAngle ? Rigs.approachAngle(look, want, 3, dt) : want;
        },
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw || 0, 1);
          pen.part(f, 'sph', [0, 1.4, 0], [3.0, 2.8, 3.0], '#ffffff');
          pen.part(f, 'sph', [0, 3.6, 0], [2.2, 2.1, 2.2], '#ffffff');
          for (var bt = 0; bt < 3; bt++) pen.part(f, 'sph', [0, 2.6 + bt * 0.55, 1.05], [0.25, 0.25, 0.2], INK);
          var h = child(f, [0, 5.3, 0], 0, look, 0);
          pen.part(h, 'sph', [0, 0, 0], [1.6, 1.5, 1.6], '#ffffff');
          pen.part(h, 'cone', [0, 0, 1.0], [0.3, 1.2, 0.3], '#ff8a1a', { rx: Math.PI / 2 + Math.sin(t * 4 + seed) * 0.1 });
          for (var e = -1; e <= 1; e += 2) pen.part(h, 'sph', [e * 0.35, 0.3, 0.7], [0.2, 0.2, 0.12], INK);
          pen.part(h, 'cyl', [0, 0.8, 0], [1.4, 0.15, 1.4], INK);
          pen.part(h, 'cyl', [0, 1.3, 0], [1.0, 1.0, 1.0], INK);
          pen.part(f, 'torus', [0, 4.6, 0], [1.9, 0.35, 1.9], seed % 2 ? '#e8302a' : '#2a8ae8');
          for (var a = -1; a <= 1; a += 2) pen.part(f, 'box', [a * 1.6, 3.8, 0], [1.8, 0.15, 0.15], '#6a4422', { rz: a * 0.5 });
        }
      };
    });

    Rigs.register('weatherworks_vane', function (spec) {
      var seed = spec.seed || 0;
      return {
        radius: 120,
        draw: function (pen, t) {
          var f = frame(spec.p, 0, 1);
          if (spec.cups) {
            var g = child(f, [0, 0.4, 0], 0, t * 5, 0);
            for (var k = 0; k < 3; k++) {
              var a = k * TAU / 3;
              pen.part(g, 'box', [Math.cos(a) * 0.9, 0, Math.sin(a) * 0.9], [1.8, 0.1, 0.1], BRASS, { ry: -a, m: 'metal' });
              pen.part(g, 'sph', [Math.cos(a) * 1.8, 0, Math.sin(a) * 1.8], [0.7, 0.7, 0.7], '#e8302a');
            }
            return;
          }
          var yaw = Math.sin(t * 0.25 + seed) * 1.2 + Math.sin(t * 1.7 + seed) * 0.08;
          pen.part(f, 'cyl', [0, 0.8, 0], [0.2, 1.6, 0.2], BRASS, { m: 'metal' });
          for (var d = 0; d < 4; d++) pen.part(f, 'box', [Math.cos(d * Math.PI / 2) * 0.8, 0.6, Math.sin(d * Math.PI / 2) * 0.8], [0.12, 0.12, 0.12], BRASS);
          var v = child(f, [0, 1.7, 0], 0, yaw, 0);
          pen.part(v, 'box', [0, 0, 0], [0.1, 0.1, 3.2], BRASS, { m: 'metal' });
          pen.part(v, 'cone', [0, 0, 1.7], [0.4, 0.7, 0.4], BRASS, { rx: Math.PI / 2, m: 'metal' });
          pen.part(v, 'box', [0, 0.3, -1.4], [0.08, 0.9, 1.0], BRASS, { m: 'metal' });
          pen.part(v, 'sph', [0, 0.25, 0.3], [0.9, 0.7, 1.6], '#f4c8a0');
        }
      };
    });

    Rigs.register('weatherworks_windsock', function (spec) {
      var seed = spec.seed || 0;
      return {
        radius: 60,
        draw: function (pen, t) {
          var wind = 0.6 + 0.4 * Math.sin(t * 0.5 + seed), f = frame([spec.p[0], spec.p[1] + 6, spec.p[2]], 1.2 + Math.sin(t * 0.3) * 0.3, 1);
          for (var k = 0; k < 5; k++) {
            var droop = (1 - wind) * k * 0.35 + Math.sin(t * 6 - k) * 0.05;
            pen.part(f, 'cyl', [0, -droop, 0.4 + k * 0.8], [1.2 - k * 0.15, 0.8, 1.2 - k * 0.15], k % 2 ? '#ffffff' : '#ff6a1a', { rx: Math.PI / 2 });
          }
        }
      };
    });

    Rigs.register('weatherworks_rainbow', function (spec) {
      return {
        radius: 140,
        draw: function (pen, t, c) {
          var slide = (extraOf(c).zips || [])[0];
          if (!slide || !slide.path) return;
          var pts = slide.path;
          for (var k = 0; k < 8; k++) {
            var u = (t * 0.3 + k / 8) % 1, f = u * (pts.length - 1), i = Math.min(pts.length - 2, Math.floor(f)), w = f - i;
            var a = pts[i], b = pts[i + 1];
            var p = [a[0] + (b[0] - a[0]) * w, a[1] + (b[1] - a[1]) * w + 0.6, a[2] + (b[2] - a[2]) * w];
            pen.part(frame(p, t * 2 + k, 1), 'box', [0, 0, 0], [0.45, 0.45, 0.45], RAINBOW[k % 7], { m: 'neon' });
          }
        }
      };
    });
    var extraOf = function (ctx) { return (ctx && ctx.extra ? ctx.extra() : null) || {}; };

    Rigs.register('weatherworks_sun', function (spec) {
      var flare = -9;
      return {
        radius: 160,
        event: function (kind, msg, c) {
          if (kind === 'cp' && msg && msg.finish) { flare = Rigs.clock(); if (c && c.sound) c.sound('ss_weatherworks_chime', spec.p, 0.7); }
        },
        draw: function (pen, t) {
          var since = Rigs.clock() - flare, boost = since < 1.5 ? 1 - since / 1.5 : 0;
          var f = frame(spec.p, spec.yaw || 0, 1);
          pen.part(f, 'sph', [0, 0, 0], [12 + boost * 3, 12 + boost * 3, 4], SUN, { m: 'neon' });
          pen.part(f, 'sph', [0, 0, 0.5], [9, 9, 3.4], '#ffe070', { m: 'neon' });
          for (var e = -1; e <= 1; e += 2) pen.part(f, 'sph', [e * 2.2, 1.4, 2.0], [1.2, 1.6, 0.4], '#6a3a1a');
          pen.part(f, 'box', [0, -1.8, 2.0], [3.6, 0.5, 0.4], '#6a3a1a');
          var g = child(f, [0, 0, -0.4], 0, 0, t * 0.3);
          for (var k = 0; k < 12; k++) {
            var a = k * TAU / 12, len = (k % 2 ? 5 : 7) * (1 + boost * 0.5);
            pen.part(g, 'box', [Math.cos(a) * (7 + len / 2), Math.sin(a) * (7 + len / 2), 0], [len, 1.2, 0.6], k % 2 ? '#ffb020' : SUN, { rz: a, m: 'neon' });
          }
          // the polishing brush going round its face
          var ba = t * 0.8;
          pen.part(f, 'cyl', [Math.cos(ba) * 4, Math.sin(ba) * 4, 2.6], [1.4, 1.0, 1.4], '#e8302a', { rx: Math.PI / 2 });
        }
      };
    });

    Rigs.register('weatherworks_storm', function (spec) {
      var R = spec.r || 140;
      return {
        radius: 900,
        draw: function (pen, t, c) {
          if (!twistOn(c)) return;
          for (var k = 0; k < 6; k++) {
            var a = k * TAU / 6 + t * 0.02, p = [spec.p[0] + Math.cos(a) * R, spec.p[1] + Math.sin(k) * 6, spec.p[2] + Math.sin(a) * R * 0.7];
            puff(pen, frame(p, a, 1), 14, '#5a6478');
            if (Math.sin(t * 5 + k * 2.3) > 0.93) {
              for (var s = 0; s < 4; s++) {
                pen.part(frame([p[0] + (s % 2 ? 3 : -3), p[1] - 12 - s * 14, p[2]], 0, 1), 'box', [0, 0, 0], [1.0, 16, 1.0], '#fff8a0', { m: 'neon', rz: s % 2 ? 0.4 : -0.4 });
              }
            }
          }
        }
      };
    });

    Rigs.register('weatherworks_bottles', function (spec) {
      var seed = spec.seed || 0, zapAt = -9;
      return {
        radius: 40,
        update: function (dt, t, c) {
          if (near(c, spec.p, 6, 6) && t - zapAt > 3) { zapAt = t; if (c.sound) c.sound('ss_weatherworks_zap', spec.p, 0.6); }
        },
        draw: function (pen, t) {
          var f = frame(spec.p, seed, 1);
          for (var k = 0; k < 3; k++) {
            var x = (k - 1) * 1.4;
            pen.part(f, 'cyl', [x, 1.0, 0], [1.1, 2.0, 1.1], '#bfe8ff', { a: 0.45, m: 'glass' });
            pen.part(f, 'cyl', [x, 2.15, 0], [0.6, 0.3, 0.6], '#8a5a2a');
            var on = Math.sin(t * 13 + k * 2.1 + seed) > 0.2 || t - zapAt < 0.4;
            if (on) pen.part(f, 'box', [x + Math.sin(t * 40 + k) * 0.2, 1.0, 0], [0.12, 1.4, 0.12], '#fff8a0', { m: 'neon', rz: Math.sin(t * 30 + k) * 0.6 });
          }
          if (t - zapAt < 0.4) pen.part(f, 'sph', [0, 1.6, 0], [4, 4, 4], '#fff8a0', { a: 0.4, m: 'neon' });
        }
      };
    });

    Rigs.register('weatherworks_kite', function (spec) {
      var seed = spec.seed || 0;
      return {
        radius: 160,
        draw: function (pen, t) {
          var p = [spec.p[0] + Math.sin(t * 0.4 + seed) * 6, spec.p[1] + Math.sin(t * 0.7 + seed) * 3, spec.p[2] + Math.cos(t * 0.3 + seed) * 4];
          var f = child(frame(p, seed + Math.sin(t * 0.5) * 0.3, 1), [0, 0, 0], 0, 0, Math.sin(t * 1.3 + seed) * 0.3);
          pen.part(f, 'box', [0, 0, 0], [3.6, 3.6, 0.1], seed % 2 ? '#e8302a' : '#2a8ae8', { rz: Math.PI / 4 });
          pen.part(f, 'box', [0, 0, 0.06], [5.0, 0.12, 0.1], '#ffd23a');
          for (var k = 0; k < 5; k++) pen.part(f, 'box', [Math.sin(t * 3 + k) * 0.4, -3 - k * 1.2, 0], [0.6, 0.3, 0.06], RAINBOW[k], { rz: Math.sin(t * 4 + k) * 0.5 });
        }
      };
    });

    Rigs.register('weatherworks_fan', function (spec) {
      var R = spec.r || 4, seed = spec.seed || 0;
      return {
        radius: 120,
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw || 0, 1);
          pen.part(f, 'torus', [0, 0, 0], [R * 2.2, 0.5, R * 2.2], STEEL, { rx: Math.PI / 2, m: 'metal' });
          pen.part(f, 'cyl', [0, 0, -0.6], [1.6, 1.6, 1.6], BRASS, { rx: Math.PI / 2, m: 'metal' });
          var g = child(f, [0, 0, 0], 0, 0, t * 4 + seed);
          for (var k = 0; k < 4; k++) pen.part(g, 'box', [Math.cos(k * Math.PI / 2) * R * 0.5, Math.sin(k * Math.PI / 2) * R * 0.5, 0], [R, R * 0.28, 0.12], '#f4f8ff', { rz: k * Math.PI / 2 + 0.2 });
        }
      };
    });

    Rigs.register('weatherworks_snowflakes', function (spec) {
      var n = spec.n || 24, R = spec.r || 12;
      return {
        radius: R + 50,
        draw: function (pen, t) {
          for (var i = 0; i < n; i++) {
            var u = (t * 0.12 + hash(i)) % 1, a = hash(i * 2.3) * TAU, rr = R * hash(i * 3.1);
            var p = [spec.p[0] + Math.cos(a) * rr + Math.sin(t + i) * 0.6, spec.p[1] - u * 9, spec.p[2] + Math.sin(a) * rr * 0.6];
            var f = frame(p, t + i, 1);
            pen.part(f, 'box', [0, 0, 0], [0.5, 0.06, 0.08], '#ffffff', { a: 0.9 });
            pen.part(f, 'box', [0, 0, 0], [0.5, 0.06, 0.08], '#ffffff', { a: 0.9, ry: 1.05 });
            pen.part(f, 'box', [0, 0, 0], [0.5, 0.06, 0.08], '#ffffff', { a: 0.9, ry: 2.1 });
          }
        }
      };
    });

    Rigs.register('weatherworks_balloon', function (spec) {
      var seed = spec.seed || 0;
      return {
        radius: 200,
        draw: function (pen, t) {
          var u = (t * 0.03 + seed * 0.37) % 1, p = [spec.p[0] + Math.sin(t * 0.2 + seed) * 4, spec.p[1] + u * 60, spec.p[2]];
          var f = frame(p, t * 0.1, 1 + u * 0.3);
          pen.part(f, 'sph', [0, 0, 0], [4.4, 5.0, 4.4], '#f4f4f8', { a: 1 - Math.max(0, u - 0.85) * 6 });
          pen.part(f, 'cyl', [0, -4.4, 0], [0.06, 3.0, 0.06], '#8a8a98');
          pen.part(f, 'box', [0, -6.2, 0], [0.8, 0.8, 0.8], '#ffd23a');
        }
      };
    });

    /* The weather clerk at the dispatch desk (one of the maps' mannequins:
       static/js/game/mannequin.js, through SkySprintFolk) in his sou'wester,
       the day's forecast on a clipboard: he waves racers off -- and in the
       twist takes hold of the storm lever beside him and hauls it back. */
    Rigs.register('weatherworks_clerk', function (spec) {
      var wave = 0, pull = 0;
      function clipboard(pen, h) {
        pen.part(h, 'box', [0.05, 0.3, 0.35], [0.9, 1.2, 0.06], '#8a5a2a', { rx: -0.5 });
        pen.part(h, 'box', [0.05, 0.32, 0.38], [0.76, 0.96, 0.03], '#f4f2ea', { rx: -0.5 });
        pen.part(h, 'box', [0.05, 0.84, 0.12], [0.36, 0.12, 0.1], '#c8ccd4', { rx: -0.5, m: 'metal' });
      }
      return {
        radius: 50,
        update: function (dt, t, c) {
          var storm = twistOn(c);
          wave = Rigs.approach(wave, near(c, spec.p, 12, 8) && !storm ? 1 : 0, 2, dt);
          pull = Rigs.approach(pull, storm ? 1 : 0, 1.6, dt);
        },
        draw: function (pen, t, c) {
          var f = frame(spec.p, spec.yaw || 0, 1.1), storm = pull > 0.5;
          // the storm lever beside him: pushed away, or hauled back for the storm
          var throwAt = 0.55 - pull * 0.9 + (storm ? Math.sin(t * 8) * 0.05 : 0);
          var lev = child(f, [2.6, 0.0, 0.6], throwAt, 0, 0);
          pen.part(f, 'box', [2.6, 0.6, 0.6], [0.8, 1.2, 0.8], '#5a6a78');
          pen.part(lev, 'box', [0, 1.6, 0], [0.2, 2.6, 0.2], STEEL);
          pen.part(lev, 'sph', [0, 2.9, 0], [0.6, 0.6, 0.6], '#e8302a');
          var M = global.Mannequin, F = global.SkySprintFolk;
          if (!M || !F) return;
          var me = frame(spec.p, spec.yaw || 0, 1);
          var o = M.merge(M.idle(t, 9), { t: t, hat: F.HATS.souwester, hold: clipboard, tip: 0.2 });
          // the clipboard held up to read, or tucked down while he signals
          o.aimR = [-0.75, 0.75 + (1 - wave) * 0.25, 1.6];
          o.nod = 0.25 * (1 - wave) * (1 - pull);
          if (pull > 0.05) {
            // his left hand on the knob, leaning back to haul, eyes on the sky
            var knob = F.inFrame(me, Rigs.point(lev, [0, 2.9, 0]));
            o.lean = -0.14 * pull; o.nod = -0.35 * pull; o.turn = 0.25 * pull;
            o.aimL = F.trunk(knob, o);
          } else if (wave > 0.05) {
            var wv = M.wave(t, 1);
            o.la = -2.65 * wave; o.lx = wv.lx * wave + 0.07 * (1 - wave);
          }
          F.person(pen, me, o);
        }
      };
    });

    Rigs.register('weatherworks_paddle', function (spec) {
      var seed = spec.seed || 0;
      return {
        radius: 60,
        draw: function (pen, t) {
          var f = frame(spec.p, 0, 1), g = child(f, [0, 0, 0], 0, t * 0.8 + seed, 0);
          pen.part(g, 'cyl', [0.8, 2.0, 0], [0.3, 5.0, 0.3], '#8a5a2a', { rz: 0.2 });
          pen.part(g, 'box', [1.2, 0.2, 0], [0.2, 1.4, 1.2], '#8a5a2a');
          for (var k = 0; k < 2; k++) {
            var u = (t * 0.7 + k * 0.5 + seed) % 1;
            pen.part(f, 'sph', [Math.cos(k * 3 + t) * 1.2, 0.2 + u * 0.4, Math.sin(k * 3 + t) * 1.2], [0.5, 0.5, 0.5], spec.col || '#e8302a', { a: 1 - u });
          }
        }
      };
    });
  }

  // =============================================================== sounds
  var GA = global.GameAudio;
  if (GA && GA.register) {
    GA.register('ss_weatherworks_chime', function (vol) {
      [1046.5, 1318.5, 1568, 2093].forEach(function (f, i) {
        this.later(i * 80, function () { this.tone({ type: 'sine', freq: f, dur: 0.6, gain: 0.05 * vol }); });
      }, this);
    });
    GA.register('ss_weatherworks_zap', function (vol) {
      this.noise({ filter: 'highpass', freq: 3000, freqEnd: 1200, dur: 0.2, gain: 0.14 * vol });
      this.tone({ type: 'square', freq: 880, freqEnd: 220, dur: 0.15, gain: 0.05 * vol });
    });
    GA.register('ss_weatherworks_rain', function (vol) {
      this.noise({ filter: 'bandpass', freq: 2600, freqEnd: 2200, dur: 1.2, gain: 0.07 * vol });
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
    var cloudShape = function (ctx, x, y, s, col) {
      ctx.fillStyle = col; ctx.beginPath();
      ctx.arc(x, y, 50 * s, 0, Math.PI * 2); ctx.arc(x + 55 * s, y + 10 * s, 38 * s, 0, Math.PI * 2);
      ctx.arc(x - 52 * s, y + 12 * s, 34 * s, 0, Math.PI * 2); ctx.fill();
    };

    Intro.register('ss_weatherworks', {
      name: 'The Weatherworks',
      tagline: 'Ride the cloud lift, wade the rain, skate the frost -- and slide down the rainbow to the sun.',
      accent: '#2a8ae8',
      cues: [[0.3, 'ss_weatherworks_rain', 0.7], [1.2, 'ss_weatherworks_chime', 0.6], [2.2, 'ss_weatherworks_zap', 0.6],
             [3.0, 'ss_weatherworks_chime', 0.7], [3.8, 'ss_twist_storm', 0.35]],
      shakes: [[2.2, 4, 0.25]], tagY: 640, tagAt: 3.3,
      setup: function (r) {
        var d = { clouds: [], drops: [] };
        for (var c = 0; c < 8; c++) d.clouds.push([between(r, -200, VW + 200), between(r, 120, 320), between(r, 0.7, 1.4)]);
        for (var k = 0; k < 60; k++) d.drops.push([between(r, 120, 620), between(r, 0, 1), between(r, 0.6, 1.2)]);
        return d;
      },
      draw: function (ctx, t, d) {
        var sky = ctx.createLinearGradient(0, 0, 0, VH);
        sky.addColorStop(0, '#2a8ae8'); sky.addColorStop(1, '#eaf6ff');
        ctx.fillStyle = sky; ctx.fillRect(0, 0, VW, VH);
        // the sun machine, its rays turning
        additive(ctx, function () { dot(ctx, '#fff0a0', 1360, 230, 260, 0.7); });
        ctx.save(); ctx.translate(1360, 230); ctx.rotate(t * 0.3);
        for (var k = 0; k < 12; k++) {
          ctx.rotate(Math.PI / 6); ctx.fillStyle = k % 2 ? '#ffb020' : '#ffc830'; ctx.fillRect(80, -12, k % 2 ? 60 : 90, 24);
        }
        ctx.restore();
        ctx.fillStyle = '#ffc830'; ctx.beginPath(); ctx.arc(1360, 230, 80, 0, Math.PI * 2); ctx.fill();
        ctx.fillStyle = '#6a3a1a'; ctx.fillRect(1330, 205, 14, 20); ctx.fillRect(1376, 205, 14, 20); ctx.fillRect(1335, 262, 50, 8);
        d.clouds.forEach(function (c) {
          cloudShape(ctx, ((c[0] + t * 18 * c[2]) % (VW + 400)) - 200, c[1], c[2], 'rgba(255,255,255,0.92)');
        });
        // the rain cloud raining into the tank
        cloudShape(ctx, 330, 210, 1.5, '#c8d4e4');
        d.drops.forEach(function (dr) {
          var u = (t * 1.4 * dr[2] + dr[1]) % 1;
          ctx.fillStyle = 'rgba(120,180,240,0.8)'; ctx.fillRect(dr[0] + 60, 260 + u * 330, 3, 16);
        });
        ctx.fillStyle = 'rgba(190,224,244,0.6)'; ctx.fillRect(150, 520, 460, 200);
        ctx.fillStyle = '#3a8ae8'; ctx.fillRect(150, 640 - Math.sin(t * 1.2) * 30, 460, 80 + Math.sin(t * 1.2) * 30);
        ctx.strokeStyle = '#c8a040'; ctx.lineWidth = 10; ctx.strokeRect(150, 520, 460, 200);
        // the rainbow chute sweeping down, a racer sliding it
        for (var b = 0; b < 7; b++) {
          ctx.strokeStyle = RAINBOW[b]; ctx.lineWidth = 16;
          ctx.beginPath(); ctx.arc(1060, 900, 520 - b * 16, Math.PI * 1.05, Math.PI * 1.72); ctx.stroke();
        }
        var su = seg(t, 1.2, 3.4), sa = Math.PI * (1.05 + 0.67 * su), sr = 470;
        racer(ctx, 1060 + Math.cos(sa) * sr, 900 + Math.sin(sa) * sr - 10, 0.55, t, 0, su > 0 && su < 1);
        // a bolt of lightning from the storm valve
        if (t > 2.15 && t < 2.45) {
          ctx.strokeStyle = '#fff8a0'; ctx.lineWidth = 8; ctx.beginPath();
          ctx.moveTo(760, 80); ctx.lineTo(720, 220); ctx.lineTo(780, 240); ctx.lineTo(730, 420); ctx.stroke();
        }
      },
      title: function (ctx, t, d, run) {
        // a brass plate, riveted, the name stamped into it
        var at = 1.0, k = outBack(seg(t, at, at + 0.5), 1.3);
        ctx.save();
        ctx.translate(VW / 2, 200 - (1 - k) * 420);
        ctx.rotate(-0.02 + wobble(t, at + 0.5, 0.03, 6, 2.0));
        ctx.globalAlpha = run.alpha;
        ctx.fillStyle = '#9a7a2a'; roundRect(ctx, -540, -105, 1080, 210, 22); ctx.fill();
        ctx.fillStyle = '#c8a040'; roundRect(ctx, -522, -88, 1044, 176, 16); ctx.fill();
        ctx.fillStyle = '#7a5a1a';
        [[-500, -70], [500, -70], [-500, 70], [500, 70]].forEach(function (p) { ctx.beginPath(); ctx.arc(p[0], p[1], 9, 0, Math.PI * 2); ctx.fill(); });
        ctx.font = 'bold 26px ' + HEAVY; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.fillStyle = '#fff4d0'; ctx.fillText('SKY SPRINT', 0, -52);
        titleText(ctx, (run.info.name || 'The Weatherworks').toUpperCase(), 0, 22, 960, 92, '#f4f8ff', '#2a4a7a', 10);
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
    Thumbs.registerWorld('ss_weatherworks', {
      sky: { top: '#3a9ae8', horizon: '#f0f8ff', sun: [0.3, 0.9, 0.2], clouds: 0.9, tint: '#fffcf4' },
      camera: [[30, 18, 34], [0, 6, -6], 54],
      build: function (parts, k) {
        for (var i = 0; i < 24; i++) {
          var a = Math.sin(i * 12.9898) * 43758.5453, f = a - Math.floor(a);
          var b2 = Math.sin(i * 78.233) * 12345.678, g = b2 - Math.floor(b2);
          k.shape('sph', [(f - 0.5) * 260, -20 + (i % 3), (g - 0.5) * 160 - 20], [26, 7, 18], '#ffffff');
        }
        // the frost room's ice, a snowman on it
        k.box([-8, -0.6, -4], [20, 1.2, 14], '#bfe8f8', { st: 1 });
        k.shape('sph', [-12, 1.4, -8], [3.0, 2.8, 3.0], '#ffffff');
        k.shape('sph', [-12, 3.6, -8], [2.2, 2.1, 2.2], '#ffffff');
        k.shape('sph', [-12, 5.3, -8], [1.6, 1.5, 1.6], '#ffffff');
        k.shape('cone', [-12, 5.3, -7], [0.3, 1.2, 0.3], '#ff8a1a', { r: [H, 0, 0] });
        // the rainbow chute sweeping down past it
        for (var s = 0; s < 7; s++) {
          for (var q = 0; q < 6; q++) {
            var u = q / 5, x = 6 + u * 22, y = 14 - u * 12, z = -14 + u * 10 + (s - 3) * 0.6;
            k.box([x, y, z], [5.6, 0.3, 0.62], ['#e8302a', '#ff8a1a', '#ffd23a', '#4ab04a', '#2a8ae8', '#4a3ab8', '#a83ad8'][s],
                  { r: [0, -0.43, -0.46] });
          }
        }
        // the sun machine at its foot
        k.shape('sph', [34, 6, -10], [8, 8, 3], '#ffc830');
        for (var r = 0; r < 8; r++) {
          var ra = r * Math.PI / 4;
          k.box([34 + Math.cos(ra) * 7, 6 + Math.sin(ra) * 7, -10], [5, 1, 0.6], '#ffb020', { r: [0, 0, ra] });
        }
        // a rain cloud over the tank
        k.shape('sph', [-20, 16, -14], [9, 5, 7], '#c8d4e4');
        k.shape('sph', [-15, 16.5, -14], [6, 4, 6], '#c8d4e4');
        who(k, -4, -2, 1.2, 'red', { anim: 'run', time: 0.25 });
        who(k, 14, -9, 0.9, 'blue', { y: 9.5, anim: 'jump', time: 0.5 });
        who(k, 2, 2, -0.6, 'red', { anim: 'idle', time: 0.2 });
      }
    });
  }
})(window);
