/* The Delta Belle -- Last Light's riverboat casino at Belle Landing: its
   sounds, its moving scenery, its arrival scene and its world-page picture
   (app/game/maps/lastlight/riverboat.py builds the place and names the rigs).

   What moves: the sternwheel churning at the stern and the pitman arms that
   drive it; smoke out of the twin stacks; the steam calliope (the lure),
   puffing its tune whistle by whistle; the pilothouse searchlight, which
   finds whatever is wading in the river and stays on it; the bulbs round the
   decks, chasing; roulette wheels and slot machines on the casino floor;
   chandeliers swaying with the river; the river itself -- logs, bales and
   worse drifting down it, mist on it, the channel buoys bobbing; Old
   Whiskers the catfish; fireflies; the ferry's cable; moss in the live oaks;
   wood storks on the sandbar; flags; the boat's bell and the church's; the
   juke joint's lights; a tire swing nobody is on; Boone's rockers rocking
   with nobody in them; the player piano at the Snag and its batwing doors;
   cotton fluff off the gin; the Exchange's clock; the landing's derrick.
   And upstairs in the grand saloon, when nobody is watching, the last
   waltz. */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2;

  // ================================================================ sounds
  var GA = global.GameAudio;
  if (GA) {
    GA.register('ll_riverboat_calliope', function (vol) {
      // the steam calliope: a jaunty run up and down its brass, every note
      // with a breath of steam in it
      var notes = [[0, 784], [170, 784], [340, 659], [510, 784], [680, 880], [850, 784], [1020, 659],
                   [1360, 659], [1530, 587], [1870, 659], [2040, 587], [2380, 523], [2550, 659], [2720, 784]];
      notes.forEach(function (n) {
        this.later(n[0], function () {
          this.tone({ type: 'sine', freq: n[1], dur: 0.2, gain: 0.07 * vol });
          this.tone({ type: 'square', freq: n[1] * 1.004, dur: 0.16, gain: 0.018 * vol });
          this.tone({ type: 'sine', freq: n[1] * 2, dur: 0.12, gain: 0.02 * vol });
          this.noise({ filter: 'highpass', freq: 2600, dur: 0.16, gain: 0.014 * vol });
        });
      }, this);
    });
    GA.register('ll_riverboat_whistle', function (vol) {
      // the boat's whistle: a three-chime chord, long and mournful
      [196, 247, 294].forEach(function (f) {
        this.tone({ type: 'triangle', freq: f * 0.98, freqEnd: f, dur: 1.8, gain: 0.07 * vol });
        this.tone({ type: 'sawtooth', freq: f, dur: 1.7, gain: 0.018 * vol });
      }, this);
      this.noise({ filter: 'bandpass', freq: 900, dur: 1.9, gain: 0.05 * vol });
    });
    GA.register('ll_riverboat_bell', function (vol) {
      for (var i = 0; i < 2; i++) {
        this.later(i * 520, function () {
          this.tone({ type: 'sine', freq: 880, freqEnd: 872, dur: 1.4, gain: 0.08 * vol });
          this.tone({ type: 'sine', freq: 1762, freqEnd: 1750, dur: 0.8, gain: 0.03 * vol });
          this.tone({ type: 'triangle', freq: 2640, dur: 0.3, gain: 0.015 * vol });
        });
      }
    });
    GA.register('ll_riverboat_churchbell', function (vol) {
      this.tone({ type: 'sine', freq: 330, freqEnd: 326, dur: 2.4, gain: 0.1 * vol });
      this.tone({ type: 'sine', freq: 662, freqEnd: 656, dur: 1.4, gain: 0.04 * vol });
      this.tone({ type: 'triangle', freq: 990, dur: 0.6, gain: 0.02 * vol });
    });
    GA.register('ll_riverboat_churn', function (vol) {
      for (var i = 0; i < 4; i++) {
        this.later(i * 380, function () {
          this.noise({ filter: 'lowpass', freq: 520, freqEnd: 180, dur: 0.34, gain: 0.07 * vol });
        });
      }
    });
    GA.register('ll_riverboat_jackpot', function (vol) {
      [523, 659, 784, 1047, 1319, 1568].forEach(function (f, i) {
        this.later(i * 70, function () { this.tone({ type: 'square', freq: f, dur: 0.09, gain: 0.04 * vol }); });
      }, this);
      for (var c = 0; c < 9; c++) {
        this.later(450 + c * 60 + (c % 3) * 15, function () {
          this.tone({ type: 'triangle', freq: 2600 + Math.random() * 900, dur: 0.05, gain: 0.03 * vol });
        });
      }
    });
    GA.register('ll_riverboat_piano', function (vol) {
      // a bar of ragtime off the player piano's roll
      var bass = [[0, 131], [300, 196], [600, 165], [900, 196]];
      var tune = [[0, 523], [150, 587], [300, 659], [450, 523], [600, 784], [750, 659], [900, 698], [1050, 587]];
      bass.forEach(function (n) {
        this.later(n[0], function () { this.tone({ type: 'triangle', freq: n[1], dur: 0.25, gain: 0.05 * vol }); });
      }, this);
      tune.forEach(function (n) {
        this.later(n[0], function () {
          this.tone({ type: 'triangle', freq: n[1], dur: 0.14, gain: 0.035 * vol });
          this.tone({ type: 'sine', freq: n[1] * 1.008, dur: 0.12, gain: 0.015 * vol });
        });
      }, this);
    });
    GA.register('ll_riverboat_splash', function (vol) {
      this.noise({ filter: 'lowpass', freq: 1400, freqEnd: 200, dur: 0.7, gain: 0.12 * vol });
      this.later(140, function () { this.noise({ filter: 'bandpass', freq: 600, dur: 0.4, gain: 0.05 * vol }); });
    });
    GA.register('ll_riverboat_roulette', function (vol) {
      for (var i = 0; i < 9; i++) {
        this.later(i * i * 14, function () { this.tone({ type: 'square', freq: 3200, dur: 0.02, gain: 0.025 * vol }); });
      }
    });
    GA.register('ll_riverboat_creak', function (vol) {
      this.tone({ type: 'sawtooth', freq: 150, freqEnd: 230, dur: 0.45, gain: 0.025 * vol });
      this.noise({ filter: 'bandpass', freq: 800, freqEnd: 1300, dur: 0.4, gain: 0.025 * vol });
    });
  }

  // ================================================================= rigs
  var Rigs = global.Rigs;
  if (Rigs) {
    var frame = Rigs.frame, child = Rigs.child, point = Rigs.point;
    var hash = Rigs.hash, wander = Rigs.wander, clamp = Rigs.clamp, approach = Rigs.approach;
    var RED = '#b8282a', GILT = '#e2b04a', WHITE = '#f4efe4';
    var LURE = 16;

    function viewerNear(ctx, p, d) {
      var v = ctx.viewer ? ctx.viewer() : null;
      return !!(v && v.eye && Math.hypot(v.eye[0] - p[0], v.eye[2] - p[2]) < d);
    }
    function anyoneNear(ctx, p, d) {
      var list = ctx.players ? ctx.players() : [];
      for (var i = 0; i < list.length; i++) {
        var q = list[i].pos;
        if (q && Math.hypot(q[0] - p[0], q[2] - p[2]) < d && Math.abs(q[1] - p[1]) < 12) return true;
      }
      return false;
    }
    function lureOn(ctx) { return !!(ctx.wave && ctx.wave().lure); }

    /* The sternwheel: three rims and sixteen red buckets on an axle across
       the stern, turning over slow at the bank and hard while the calliope
       plays; water sheeting off the buckets as they come up, the wake
       foaming behind, the pitman arms pumping off the engines. */
    Rigs.register('riverboat_wheel', function (spec) {
      var c = spec.p, r = spec.r || 13, w = spec.w || 36, arm = spec.arm_p || [c[0] - 26, c[1] + 1, c[2]];
      var f = frame(c, 0);
      var st = { phase: 0, speed: 0.5, lure: -100, heard: 0 };
      return {
        radius: r + w,
        event: function (kind) { if (kind === 'lure') st.lure = Rigs.clock(); },
        update: function (dt, t, ctx) {
          var want = t - st.lure < LURE ? 1.7 : (ctx.wave && ctx.wave().phase === 'active' ? 0.75 : 0.5);
          st.speed = approach(st.speed, want, 0.6, dt);
          st.phase += st.speed * dt;
          if (t - st.heard > 1.6 && ctx.sound && viewerNear(ctx, c, 110)) {
            st.heard = t;
            ctx.sound('ll_riverboat_churn', c, 0.4 + st.speed * 0.3);
          }
        },
        draw: function (pen, t) {
          var wheel = child(f, [0, 0, 0], 0, 0, st.phase);
          pen.part(wheel, 'cyl', [0, 0, 0], [2.6, w + 3, 2.6], '#3a2a1e', { rx: Math.PI / 2 });
          var rims = [-w / 2, 0, w / 2];
          for (var ri = 0; ri < rims.length; ri++) {
            for (var k = 0; k < 16; k++) {
              var a = k / 16 * TAU;
              var arm2 = child(wheel, [0, 0, rims[ri]], 0, 0, a);
              pen.part(arm2, 'box', [r / 2, 0, 0], [r, 0.5, 0.5], '#5a2a1e');
              if (pen.near) pen.part(arm2, 'box', [r, 0, 0], [0.6, 2 * Math.PI * r / 16 + 0.3, 0.7], RED);
            }
          }
          for (var b = 0; b < 16; b++) {
            var bf = child(wheel, [0, 0, 0], 0, 0, (b + 0.5) / 16 * TAU);
            pen.part(bf, 'box', [r - 1.4, 0, 0], [2.8, 0.4, w + 1.2], b % 2 ? RED : '#9a2224');
          }
          // water off the buckets coming up out of the river behind
          var n = pen.near ? 18 : 8;
          for (var i = 0; i < n; i++) {
            var u = (t * 1.2 * (0.6 + st.speed * 0.6) + i / n) % 1;
            var z = c[2] - w / 2 + (i + 0.5) / n * w;
            pen.part(frame([c[0] + r * 0.75 + u * 3, c[1] + r * 0.35 - u * u * (r + 2), z], 0), 'sph', [0, 0, 0],
                     [0.6, 1.4, 0.6], '#d8e8ee', { a: 0.55 * (1 - u) });
          }
          for (var fo = 0; fo < 6; fo++) {
            var q = (t * 0.5 + fo / 6) % 1;
            pen.part(frame([c[0] + r + 2 + q * 22, c[1] - 8.8, c[2] + Math.sin(fo * 2.7) * (w * 0.3)], 0), 'cyl', [0, 0, 0],
                     [4 + q * 10, 0.08, 6 + q * 14], '#eef4f2', { a: 0.45 * (1 - q) });
          }
          // the pitman arms off the engines to the cranks
          for (var side = -1; side <= 1; side += 2) {
            var zc = c[2] + side * (w / 2 + 1.6);
            var pin = point(wheel, [3.2, 0, side * (w / 2 + 1.6)]);
            var head = [arm[0] + Math.cos(st.phase) * 3.2, arm[1], zc];
            pen.rod(head, pin, 1.0, '#4a4a52', { m: 'metal' });
            pen.part(frame(head, 0), 'box', [0, 0, 0], [2.4, 1.6, 1.6], '#2a2a2e', { m: 'metal' });
          }
        }
      };
    });

    /* Smoke out of the stacks: puffs that rise, spread and drift down the
       river, black and fast when the boilers are fired (the lure). */
    Rigs.register('riverboat_smoke', function (spec) {
      var tops = spec.tops_path || [spec.p], small = !!spec.small;
      var st = { lure: -100 };
      return {
        radius: 90,
        event: function (kind) { if (kind === 'lure') st.lure = Rigs.clock(); },
        draw: function (pen, t) {
          var hot = t - st.lure < LURE + 6;
          var n = small ? 5 : (pen.near ? 12 : 7);
          for (var s = 0; s < tops.length; s++) {
            var top = tops[s];
            for (var i = 0; i < n; i++) {
              var u = (t * (hot ? 0.34 : 0.18) + i / n + s * 0.37) % 1;
              var size = (small ? 1.2 : 2.4) + u * (small ? 5 : 11);
              var col = hot ? (u < 0.5 ? '#1e1e22' : '#3a3a3e') : (u < 0.3 ? '#5a5a5e' : '#8a8a8e');
              pen.part(frame([top[0] + u * u * (small ? 10 : 26) + wander(t * 0.4, i + s) * 2, top[1] + u * (small ? 12 : 30),
                              top[2] + wander(t * 0.3, i * 3 + s) * 3 * u], 0), 'sph', [0, 0, 0],
                       [size, size * 0.8, size], col, { a: (hot ? 0.75 : 0.45) * (1 - u) });
            }
            if (hot || !small) {
              for (var k = 0; k < (hot ? 6 : 2); k++) {
                var v = (t * 0.9 + k / 6 + s * 0.5) % 1;
                pen.part(frame([top[0] + Math.sin(k * 3.1 + t) * 2, top[1] + v * 18, top[2] + Math.cos(k * 2.3) * 2], 0),
                         'sph', [0, 0, 0], [0.3, 0.3, 0.3], '#ffb84a', { m: 'neon', a: 1 - v });
              }
            }
          }
        }
      };
    });

    /* The steam calliope: eight brass whistles, each puffing steam as its
       note plays.  The tune runs while the lure sounds (and the rig keeps
       the music going for the whole of it); a toot when a wave starts, a
       little run when one is cleared, and now and then somebody practising. */
    Rigs.register('riverboat_calliope', function (spec) {
      var p = spec.p, n = spec.n || 8;
      var TUNE = [4, 4, 2, 4, 5, 4, 2, 2, 1, 2, 1, 0, 2, 4, 7, 6, 5, 4, 2, 4];
      var st = { lure: -100, toot: -100, run: -100, heard: -100 };
      function whistle(k) { return [p[0] - 2.6 + k * 0.74, p[1] + 1.2 + k * 0.24, p[2]]; }
      return {
        radius: 40,
        event: function (kind) {
          var t = Rigs.clock();
          if (kind === 'lure') { st.lure = t; st.heard = t; }
          else if (kind === 'wave') st.toot = t;
          else if (kind === 'cleared') st.run = t;
        },
        update: function (dt, t, ctx) {
          // keep the music going for as long as the lure sounds
          if (t - st.lure < LURE - 2 && t - st.heard > 2.9 && ctx.sound) {
            st.heard = t;
            ctx.sound('ll_riverboat_calliope', p, 1.0);
          }
        },
        draw: function (pen, t) {
          var playing = -1, rate = 6;
          if (t - st.lure < LURE) playing = t - st.lure;
          else if (t - st.toot < 2.4) { playing = t - st.toot; rate = 3; }
          else if (t - st.run < 3.4) { playing = t - st.run; rate = 8; }
          else {
            var slot = Math.floor(t / 97), at = slot * 97 + hash(slot) * 60;
            if (t - at >= 0 && t - at < 2.2) { playing = t - at; rate = 4; }
          }
          for (var k = 0; k < n; k++) {
            var top = whistle(k);
            var on = false;
            if (playing >= 0) {
              var note = TUNE[Math.floor(playing * rate) % TUNE.length];
              on = note === k || (rate === 3 && k % 3 === 0);
            }
            pen.part(frame([top[0], top[1] + 0.1, top[2]], 0), 'cyl', [0, 0, 0], [0.62, 0.2, 0.62],
                     on ? '#fff2c8' : GILT, { m: on ? 'neon' : 'metal' });
            if (!on) continue;
            for (var s = 0; s < 4; s++) {
              var u = (t * 3 + s / 4 + k * 0.13) % 1;
              pen.part(frame([top[0] + u * 1.4, top[1] + 0.4 + u * 4, top[2] + Math.sin(s + t * 3) * 0.3], 0), 'sph',
                       [0, 0, 0], [0.6 + u * 2.4, 0.6 + u * 2.4, 0.6 + u * 2.4], '#f4f6f8', { a: 0.75 * (1 - u) });
            }
          }
        }
      };
    });

    /* The carbon-arc searchlight on a pilothouse roof: it sweeps the river
       -- and when something is wading in it, it finds the nearest and stays
       on it.  During the lure it flashes in time with the music. */
    Rigs.register('riverboat_searchlight', function (spec) {
      var p = spec.p, reach = spec.reach || 150, pool = spec.pool || [p[0] - 100, p[0] + 100, p[2] - 80, p[2]];
      var wy = spec.wy !== undefined ? spec.wy : -1.0;
      var st = { aim: [p[0], wy, (pool[2] + pool[3]) / 2], lure: -100, scan: 0 };
      return {
        radius: reach + 40,
        event: function (kind) { if (kind === 'lure') st.lure = Rigs.clock(); },
        update: function (dt, t, ctx) {
          st.scan -= dt;
          var target = null;
          if (st.scan <= 0) {
            st.scan = 0.4;
            var zs = ctx.zombies ? ctx.zombies() : [], best = reach;
            for (var i = 0; i < zs.length; i++) {
              var q = zs[i].pos;
              if (!q || q[0] < pool[0] || q[0] > pool[1] || q[2] < pool[2] || q[2] > pool[3]) continue;
              var d = Math.hypot(q[0] - p[0], q[2] - p[2]);
              if (d < best) { best = d; target = q; }
            }
            st.target = target;
          }
          var want;
          if (st.target) want = [st.target[0], st.target[1] + 2, st.target[2]];
          else {
            var cz = (pool[2] + pool[3]) / 2, dz = (pool[3] - pool[2]) / 2;
            want = [p[0] + Math.sin(t * (spec.slow ? 0.13 : 0.19) + (spec.slow ? 2 : 0)) * reach * 0.75, wy,
                    cz + Math.cos(t * 0.11) * dz * 0.7];
          }
          for (var k = 0; k < 3; k++) st.aim[k] = approach(st.aim[k], want[k], st.target ? 3 : 1.2, dt);
        },
        draw: function (pen, t) {
          var a = st.aim, dx = a[0] - p[0], dy = a[1] - p[1], dz = a[2] - p[2];
          var yaw = Math.atan2(dx, dz), flat = Math.hypot(dx, dz), len = Math.hypot(flat, dy);
          var head = child(frame(p, yaw), [0, 0, 0], -Math.atan2(dy, flat) * 0.0, 0, 0);
          var pitch = Math.atan2(-dy, flat);
          var lamp = child(frame(p, yaw), [0, 0, 0], pitch, 0, 0);
          pen.part(head, 'box', [0, -0.6, 0], [1.4, 1.2, 1.4], '#2a2a2e', { m: 'metal' });
          pen.part(lamp, 'cyl', [0, 0.4, 0], [2.4, 2.8, 2.4], '#3a3a40', { m: 'metal', rx: Math.PI / 2 });
          var blink = t - st.lure < LURE ? (Math.sin(t * 9) > 0 ? 1 : 0.15) : 1;
          pen.part(lamp, 'cyl', [0, 0.4, 1.45], [2.0, 0.1, 2.0], '#fff8e0', { m: 'neon', rx: Math.PI / 2, a: blink });
          // the beam: a long cone, tip at the lamp, mouth on the water
          var mid = [(p[0] + a[0]) / 2, (p[1] + 0.4 + a[1]) / 2, (p[2] + a[2]) / 2];
          var beam = { p: mid, r: Rigs.rot(Math.atan2(flat, dy) + Math.PI, yaw, 0), s: 1 };
          pen.part(beam, 'cone', [0, 0, 0], [3 + len * 0.12, len, 3 + len * 0.12], '#fff2c8',
                   { m: 'neon', a: 0.09 * blink });
          pen.part(frame([a[0], (st.target ? a[1] - 1.6 : wy + 0.05), a[2]], 0), 'cyl', [0, 0, 0],
                   [3 + len * 0.12, 0.1, 3 + len * 0.12], '#fff2c8', { m: 'neon', a: 0.22 * blink });
        }
      };
    });

    /* The bulbs strung round the decks' edges, chasing; dark for a moment
       when a wave starts (the generator coughs), a rainbow while the
       calliope plays, a victory chase when a wave is cleared. */
    Rigs.register('riverboat_bulbs', function (spec) {
      var paths = [spec.low_path, spec.mid_path, spec.top_path];
      var bulbs = [];
      paths.forEach(function (path, level) {
        if (!path) return;
        for (var s = 0; s + 1 < path.length; s++) {
          var a = path[s], b = path[s + 1], len = Math.hypot(b[0] - a[0], b[2] - a[2]);
          var n = Math.max(1, Math.round(len / 3.2));
          for (var i = 0; i < n; i++) {
            var u = i / n;
            bulbs.push({ p: [a[0] + (b[0] - a[0]) * u, a[1], a[2] + (b[2] - a[2]) * u], i: bulbs.length, level: level });
          }
        }
      });
      var st = { wave: -100, clear: -100, lure: -100 };
      var RAIN = ['#ff3a3a', '#ffb83a', '#fff23a', '#3aff7a', '#3ad8ff', '#c83aff'];
      return {
        radius: 160,
        event: function (kind) {
          var t = Rigs.clock();
          if (kind === 'wave') st.wave = t;
          else if (kind === 'cleared') st.clear = t;
          else if (kind === 'lure') st.lure = t;
        },
        draw: function (pen, t) {
          var dark = t - st.wave < 1.6 && Math.sin((t - st.wave) * 30) > -0.3;
          var lure = t - st.lure < LURE, clear = t - st.clear < 5;
          var chase = Math.floor(t * (lure || clear ? 14 : 5));
          var step = pen.near ? 1 : 2;
          for (var i = 0; i < bulbs.length; i += step) {
            var bl = bulbs[i];
            var lit = !dark && ((bl.i + chase) % 4 !== 0);
            var col = lure ? RAIN[(bl.i + chase) % RAIN.length] : (bl.i % 5 === 0 ? '#ffb84a' : '#fff2c8');
            pen.part(frame(bl.p, 0), 'sph', [0, 0, 0], [0.55, 0.55, 0.55], lit ? col : '#6a5a40',
                     { m: lit ? 'neon' : '' });
          }
        }
      };
    });

    /* A roulette wheel on its table: the rotor's red and black going round,
       the ball running the other way, slowing, dropping into a pocket. */
    Rigs.register('riverboat_roulette', function (spec) {
      var c = [spec.p[0] + 3.2, spec.p[1], spec.p[2]];
      var seed = Math.round(spec.p[0]);
      return {
        radius: 12,
        update: function (dt, t, ctx) {
          var cyc = 15, u = (t + hash(seed) * cyc) % cyc;
          if (u < 0.05 && ctx.sound && viewerNear(ctx, c, 40)) ctx.sound('ll_riverboat_roulette', c, 0.8);
        },
        draw: function (pen, t) {
          var cyc = 15, u = (t + hash(seed) * cyc) % cyc;
          var spin = u < 10 ? (10 - u) * 0.5 : 0;
          var rotor = t * 0.6 + (u < 10 ? u * 4 - u * u * 0.2 : 20);
          var f = frame([c[0], c[1] + 0.25, c[2]], rotor);
          pen.part(frame([c[0], c[1] + 0.1, c[2]], 0), 'cyl', [0, 0, 0], [3.4, 0.3, 3.4], '#4a2a1a');
          for (var k = 0; k < 12; k++) {
            pen.part(child(f, [0, 0, 0], 0, k / 12 * TAU, 0), 'box', [1.15, 0, 0], [0.5, 0.12, 0.5],
                     k === 0 ? '#2a8a3a' : (k % 2 ? '#c42b20' : '#1a1a1e'));
          }
          pen.part(f, 'cone', [0, 0.25, 0], [0.8, 0.5, 0.8], GILT, { m: 'metal' });
          var ballA = u < 10 ? -t * (2 + spin) : rotor + 0.26;
          var ballR = u < 8 ? 1.5 : (u < 10 ? 1.5 - (u - 8) * 0.17 : 1.15);
          pen.part(frame([c[0] + Math.cos(ballA) * ballR, c[1] + 0.42, c[2] + Math.sin(ballA) * ballR], 0), 'sph',
                   [0, 0, 0], [0.32, 0.32, 0.32], '#f8f8f4');
        }
      };
    });

    /* A row of slot machines: the reels flicking round, the lights on top;
       every machine has a pull now and then -- and once in a long while one
       pays out, all lights and a fountain of coins. */
    Rigs.register('riverboat_slots', function (spec) {
      var n = spec.n || 8, pitch = spec.pitch || 3.2, x0 = spec.x0 !== undefined ? spec.x0 : spec.p[0];
      var face = spec.face || 1, y = spec.p[1], z = spec.p[2];
      var SYM = ['#c42b20', '#e2b04a', '#3a8a4a', '#3a6ac8', '#f2f2ee', '#c83ac8'];
      var paid = {};
      return {
        radius: n * pitch * 0.5 + 12,
        update: function (dt, t, ctx) {
          for (var m = 0; m < n; m++) {
            var cyc = 23 + (m * 7) % 11, slot = Math.floor((t + m * 5.3) / cyc);
            var win = hash(slot * 31 + m * 7 + Math.round(x0)) < 0.07;
            var u = (t + m * 5.3) - slot * cyc;
            if (win && u > 3 && u < 3.2 && paid[m] !== slot) {
              paid[m] = slot;
              var at = [x0 + m * pitch, y + 3, z];
              if (ctx.sound && viewerNear(ctx, at, 50)) ctx.sound('ll_riverboat_jackpot', at, 0.8);
            }
          }
        },
        draw: function (pen, t) {
          if (!pen.near) return;
          for (var m = 0; m < n; m++) {
            var x = x0 + m * pitch;
            var cyc = 23 + (m * 7) % 11, slot = Math.floor((t + m * 5.3) / cyc);
            var u = (t + m * 5.3) - slot * cyc;
            var win = hash(slot * 31 + m * 7 + Math.round(x0)) < 0.07;
            var fz = z + face * 1.42;
            for (var r = 0; r < 3; r++) {
              var spinning = u < 1.2 + r * 0.6;
              var sym = spinning ? SYM[Math.floor(t * 18 + r * 3 + m) % SYM.length]
                                 : (win ? '#e2b04a' : SYM[Math.floor(hash(slot * 13 + r + m) * SYM.length)]);
              pen.part(frame([x - 0.62 + r * 0.62, y + 3.6, fz], 0), 'box', [0, 0, 0], [0.5, 0.9, 0.06], sym,
                       { m: 'neon' });
            }
            var lamp = win && u > 3 && u < 8 ? (Math.sin(t * 20) > 0 ? '#fff23a' : '#ff3a3a')
                                              : (Math.sin(t * 2 + m) > 0.6 ? '#ff6a3a' : '#6a3a2a');
            pen.part(frame([x, y + 6.2, z], 0), 'sph', [0, 0, 0], [0.7, 0.7, 0.7], lamp, { m: 'neon' });
            // the handle, pulled down at the start of a spin
            var pull = u < 0.4 ? Math.sin(u / 0.4 * Math.PI) * 0.9 : 0;
            var hf = child(frame([x + 1.45, y + 3.4, z], 0), [0, 0, 0], 0, 0, 0);
            pen.part(child(hf, [0, 0, 0], face * pull, 0, 0), 'box', [0, 1.0, 0], [0.18, 2.0, 0.18], '#c8c8cc',
                     { m: 'metal' });
            pen.part(child(hf, [0, 0, 0], face * pull, 0, 0), 'sph', [0, 2.1, 0], [0.5, 0.5, 0.5], '#c42b20');
            if (win && u > 3 && u < 6.5) {
              for (var cn = 0; cn < 7; cn++) {
                var q = ((u - 3) * 1.6 + cn / 7) % 1;
                pen.part(frame([x + Math.sin(cn * 2.1) * 0.8 * q, y + 2.0 + q * 1.4 - q * q * 3.6,
                                fz + face * q * 2.2], 0), 'cyl', [0, 0, 0], [0.4, 0.08, 0.4], GILT,
                         { m: 'metal', rx: 1.2 + cn });
              }
            }
          }
        }
      };
    });

    /* A crystal chandelier: the rod, two tiers of drops and candles,
       swaying with the river; when a Tank roars it swings hard. */
    Rigs.register('riverboat_chandelier', function (spec) {
      var p = spec.p, drop = spec.drop || 3, k = spec.small ? 0.65 : 1;
      var st = { roar: -100 };
      return {
        radius: 20,
        event: function (kind) { if (kind === 'roar' || kind === 'blast') st.roar = Rigs.clock(); },
        draw: function (pen, t) {
          var hard = Math.max(0, 1 - (t - st.roar) / 4);
          var sx = Math.sin(t * 0.7 + p[0]) * 0.05 + Math.sin(t * 5) * 0.25 * hard;
          var sz = Math.sin(t * 0.53 + p[2]) * 0.04 + Math.cos(t * 4.3) * 0.2 * hard;
          var f = child(frame(p, 0), [0, 0, 0], sx, 0, sz, k);
          pen.part(f, 'box', [0, -drop / 2, 0], [0.25, drop, 0.25], GILT);
          pen.part(f, 'sph', [0, -drop - 0.6, 0], [1.6, 1.2, 1.6], GILT, { m: 'metal' });
          var flick = Math.sin(t * 13 + p[0]) > -0.9 ? 1 : 0.4;
          for (var tier = 0; tier < 2; tier++) {
            var rr = tier ? 1.8 : 3.0, yy = -drop - 0.8 - tier * 1.1, nn = tier ? 6 : 10;
            pen.part(f, 'torus', [0, yy, 0], [rr * 2, 0.3, rr * 2], GILT, { m: 'metal' });
            for (var i = 0; i < nn; i++) {
              var a = i / nn * TAU + tier * 0.3;
              var x = Math.cos(a) * rr, z = Math.sin(a) * rr;
              pen.part(f, 'box', [x, yy - 0.7, z], [0.22, 0.9, 0.22], '#dff4ff', { a: 0.7, m: 'glass' });
              if (i % 2 === 0) {
                pen.part(f, 'box', [x, yy + 0.4, z], [0.2, 0.6, 0.2], '#f8f4e8');
                pen.part(f, 'sph', [x, yy + 0.85, z], [0.32, 0.45, 0.32], '#ffe2a8', { m: 'neon', a: flick });
              }
            }
          }
        }
      };
    });

    /* The last waltz: couples of the dead dancing round the grand saloon's
       floor, pale and see-through -- only between waves, and only while
       nobody is near enough to watch.  Each is a mannequin drawn as a ghost
       (LastLightFolk, last_light_rigs.js): the gentleman in a bow tie, the
       lady in a feathered fascinator, face to face in the closed hold -- his
       right hand at her back, her left on his shoulder, the other hands
       joined and held out -- turning round each other, rising and falling
       on the three beats of the bar, as each couple goes round the room. */
    var HOLD = {
      // (in the dancer's own trunk; the partner 1.2 ahead, facing back)
      him: { aimR: [-0.55, 1.4, 1.73], aimL: [3.2, 2.38, 0.6] },
      her: { aimL: [1.2, 2.4, 2.0], aimR: [-3.2, 2.38, 0.6] }
    };
    Rigs.register('riverboat_waltz', function (spec) {
      var c = spec.p, n = spec.n || 4, R = spec.r || 8, D = 0.6;
      var st = { show: 0 };
      return {
        radius: R + 20,
        update: function (dt, t, ctx) {
          var calm = !(ctx.wave && ctx.wave().phase === 'active');
          var want = calm && !anyoneNear(ctx, c, 26) ? 1 : 0;
          st.show = approach(st.show, want, want ? 0.4 : 2.5, dt);
        },
        draw: function (pen, t) {
          if (st.show < 0.02) return;
          var M = global.Mannequin, F = global.LastLightFolk;
          if (!M || !F) return;
          var ghost = F.ghost(pen, 0.3 * st.show);
          for (var i = 0; i < n; i++) {
            var orbit = t * 0.25 + i / n * TAU;
            var cx = c[0] + Math.cos(orbit) * R, cz = c[2] + Math.sin(orbit) * R * 0.55;
            var spin = t * 1.6 + i;
            // one, two, three: down on the one, up through the two and three
            var beat = (spin / Math.PI * 1.5) % 3;
            var rise = beat < 1 ? -0.06 * Math.sin(beat * Math.PI) : 0.09 * Math.sin((beat - 1) / 2 * Math.PI);
            var step = M.walk(spin * D / 3.8 * TAU, 0.22);
            for (var s = 0; s < 2; s++) {
              var ang = spin + s * Math.PI;
              var at = [cx + Math.cos(ang) * D, c[1], cz + Math.sin(ang) * D];
              // facing the middle of the couple, and so each other
              var f = frame(at, Math.atan2(-Math.cos(ang), -Math.sin(ang)));
              var o = M.merge(step, s ? HOLD.her : HOLD.him, { t: t, bob: step.bob + rise, la: 0, ra: 0, sway: 0, twist: 0,
                                                              lean: s ? -0.06 : 0.02, turn: 0.5, nod: s ? -0.12 : -0.05 });
              if (s) { o.ll = step.rl; o.rl = step.ll; o.hat = F.HATS.fascinator; o.band = '#f2ece0'; }
              var fr = F.person(ghost, f, o);
              if (fr && !s) F.wear.bowtie(ghost, fr);
            }
          }
        }
      };
    });

    /* The river running: logs, branches, a bale off some landing upstream,
       a cooler, a straw boater, now and then a yellow rubber duck -- all
       drifting down past the boats -- and streaks of foam on the current. */
    Rigs.register('riverboat_current', function (spec) {
      var area = spec.area, n = spec.n || 12, y = spec.p[1];
      var avoid = (spec.runs || []).map(function (r) { return [r[0], r[2], r[1], r[3]]; });
      var len = area[1] - area[0];
      var items = [];
      for (var i = 0; i < n; i++) {
        items.push({ z: area[2] + hash(i * 3 + 1) * (area[3] - area[2]), sp: 2.2 + hash(i * 7) * 2.4,
                     off: hash(i * 11) * len, kind: i % 7, spin: hash(i * 5) * TAU });
      }
      function place(x, z) {
        for (var k = 0; k < avoid.length; k++) {
          var r = avoid[k];
          if (x > r[0] && x < r[1] && z > r[2] && z < r[3]) z = (z - r[2] < r[3] - z) ? r[2] - 1 : r[3] + 1;
        }
        return z;
      }
      return {
        radius: len,
        draw: function (pen, t) {
          var view = pen.eye;
          for (var i = 0; i < items.length; i++) {
            var it = items[i];
            var x = area[1] - ((t * it.sp + it.off) % len);
            var z = place(x, it.z + Math.sin(t * 0.2 + i) * 3);
            if (view && Math.hypot(x - view[0], z - view[2]) > 260) continue;
            var bob = Math.sin(t * 1.3 + i) * 0.15;
            var f = frame([x, y + bob, z], it.spin + t * 0.05 * (i % 2 ? 1 : -1));
            if (it.kind === 0 || it.kind === 3) {
              pen.part(f, 'cyl', [0, 0, 0], [1.6, 9 + (i % 3) * 3, 1.6], '#5a4430', { rz: Math.PI / 2 });
              pen.part(f, 'box', [2, 0.6, 0.8], [3, 0.4, 0.4], '#4a3a28', { ry: 0.6 });
            } else if (it.kind === 1) {
              pen.part(f, 'box', [0, 0.2, 0], [4.6, 2.8, 2.8], '#e8e4da');
              pen.part(f, 'box', [1.2, 0.2, 0], [0.3, 2.9, 2.9], '#b8a078');
            } else if (it.kind === 2) {
              pen.part(f, 'box', [0, 0.3, 0], [2.4, 1.4, 1.6], '#3a7ac8');
              pen.part(f, 'box', [0, 1.05, 0], [2.5, 0.2, 1.7], '#f2f2ee');
            } else if (it.kind === 4) {
              pen.part(f, 'cyl', [0, 0.1, 0], [2.4, 0.12, 2.4], '#e8d08a');
              pen.part(f, 'cyl', [0, 0.4, 0], [1.4, 0.6, 1.4], '#e8d08a');
              pen.part(f, 'cyl', [0, 0.36, 0], [1.44, 0.2, 1.44], '#1a2a5a');
            } else if (it.kind === 5) {
              pen.part(f, 'torus', [0, 0.1, 0], [2.6, 0.6, 2.6], '#f24a2a');
            } else {
              // the duck
              pen.part(f, 'box', [0, 0.4, 0], [1.4, 0.9, 1.0], '#ffd83a');
              pen.part(f, 'box', [0.5, 1.1, 0], [0.7, 0.7, 0.7], '#ffd83a');
              pen.part(f, 'box', [0.95, 1.0, 0], [0.4, 0.2, 0.4], '#ff8a2a');
            }
          }
          var m = pen.near ? 22 : 12;
          for (var k = 0; k < m; k++) {
            var fx = area[1] - ((t * (5 + hash(k) * 3) + hash(k * 9) * len) % len);
            var fz = place(fx, area[2] + hash(k * 13 + 2) * (area[3] - area[2]));
            if (view && Math.hypot(fx - view[0], fz - view[2]) > 200) continue;
            pen.part(frame([fx, y + 0.04, fz], 0), 'box', [0, 0, 0], [6 + hash(k) * 8, 0.06, 0.5], '#e8ece0',
                     { a: 0.35 });
          }
          // the sunset on the water: glints toward the sun from wherever
          // somebody is looking at it
          if (!view) return;
          for (var g = 0; g < 30; g++) {
            var gx = view[0] - 16 + (hash(g * 3 + 1) - 0.5) * 150 - (t * 2.5 + hash(g) * 9) % 9;
            var gz = place(gx, view[2] - 12 - hash(g * 5 + 2) * 110);
            if (gx < area[0] || gx > area[1] || gz < area[2] || gz > area[3]) continue;
            var on = Math.sin(t * (1.6 + hash(g * 11) * 2.6) + g * 1.7);
            if (on < 0.35) continue;
            pen.part(frame([gx, y + 0.06, gz], 0), 'box', [0, 0, 0], [1.6 + hash(g * 7) * 2.8, 0.05, 0.35],
                     '#ffd8a0', { m: 'neon', a: (on - 0.35) * 0.9 });
          }
        }
      };
    });

    /* Old Whiskers: the catfish everybody on the river has a story about.
       Every so often he rolls up out of the brown water, whiskers and all,
       and goes back down; a kill or a blast in the water brings him up to
       see what the fuss was. */
    Rigs.register('riverboat_catfish', function (spec) {
      var area = spec.area, y = spec.p[1];
      var st = { at: -100, pos: [spec.p[0], y, spec.p[2]], next: 0 };
      function surface(t, pos) { st.at = t; st.pos = pos; }
      return {
        radius: 140,
        blocks: true,
        event: function (kind, msg) {
          var at = msg && (msg.pos || msg.p);
          if ((kind === 'kill' || kind === 'blast') && at && at[1] < 0 && Rigs.clock() - st.at > 12) {
            surface(Rigs.clock() + 2, [clamp(at[0], area[0], area[1]), y, clamp(at[2], area[2], area[3])]);
          }
        },
        update: function (dt, t, ctx) {
          var slot = Math.floor(t / 47);
          if (slot !== st.next && t - st.at > 10) {
            st.next = slot;
            if (hash(slot) < 0.6) {
              surface(slot * 47 + 5, [area[0] + hash(slot * 3) * (area[1] - area[0]), y,
                                      area[2] + hash(slot * 5) * (area[3] - area[2])]);
            }
          }
          var u = t - st.at;
          if (u > 0.1 && u < 0.18 && ctx.sound && viewerNear(ctx, st.pos, 90)) {
            ctx.sound('ll_riverboat_splash', st.pos, 0.8);
          }
        },
        draw: function (pen, t) {
          var u = t - st.at;
          if (u < 0 || u > 4.5) return;
          var rise = u < 1 ? u : (u < 3 ? 1 : Math.max(0, 1 - (u - 3) / 1.2));
          var f = frame([st.pos[0] + u * 3, st.pos[1] - 2.4 + rise * 2.0, st.pos[2]], 0.4);
          var roll = child(f, [0, 0, 0], 0, 0, Math.sin(u * 2) * 0.25);
          pen.part(roll, 'box', [0, 0, 0], [12, 2.4, 3.6], '#4a5040');
          pen.part(roll, 'box', [0, -0.6, 0], [11, 1.0, 3.2], '#c8c4a8');
          pen.part(roll, 'box', [6.6, 0.1, 0], [2.4, 2.0, 4.2], '#3e4436');
          pen.part(roll, 'box', [-1, 1.8, 0], [3, 1.4, 0.4], '#3e4436');
          pen.part(roll, 'box', [-7, 0.2, 0], [2.4, 2.6, 0.4], '#3e4436', { rz: Math.sin(t * 6) * 0.3 });
          for (var s = -1; s <= 1; s += 2) {
            pen.part(roll, 'box', [8.6, -0.2, s * 1.4], [3.4, 0.15, 0.15], '#2a2a24', { ry: s * 0.4, rz: Math.sin(t * 4 + s) * 0.2 });
            pen.part(roll, 'box', [7.9, 0.5, s * 2.15], [0.4, 0.4, 0.2], '#e8e0a0');
          }
          for (var r = 0; r < 3; r++) {
            var q = ((u * 0.8) + r / 3) % 1;
            pen.part(frame([st.pos[0] + u * 3, y + 0.05, st.pos[2]], 0), 'box', [0, 0, 0], [6 + q * 20, 0.06, 4 + q * 14],
                     '#eef2ec', { a: 0.4 * (1 - q) });
          }
        }
      };
    });

    /* Fireflies: points of light drifting low and blinking, the way they do
       over a river at dusk. */
    Rigs.register('riverboat_fireflies', function (spec) {
      var c = spec.p, n = spec.n || 16, R = spec.r || 30;
      return {
        radius: R + 10,
        draw: function (pen, t) {
          var m = pen.near ? n : Math.ceil(n / 3);
          for (var i = 0; i < m; i++) {
            var blink = Math.sin(t * (1.3 + hash(i) * 1.4) + i * 2.3);
            if (blink < 0.35) continue;
            var a = hash(i * 7) * TAU + wander(t * 0.12, i) * 0.6;
            var d = Math.sqrt(hash(i * 3)) * R;
            pen.part(frame([c[0] + Math.cos(a) * d + wander(t * 0.3, i * 2) * 2, c[1] + 1 + hash(i * 5) * 5 +
                            wander(t * 0.4, i * 5),
                            c[2] + Math.sin(a) * d], 0), 'sph', [0, 0, 0], [0.45, 0.45, 0.45], '#d8ff6a',
                     { m: 'neon', a: (blink - 0.35) * 1.5 });
          }
        }
      };
    });

    /* The ferry's cable from bank to bank, sagging over the river, humming
       a little in the current, and the pulley block that rides it. */
    Rigs.register('riverboat_cable', function (spec) {
      var a = spec.p, b = spec.q || [spec.p[0], spec.p[1], spec.p[2] - 120], ferry = spec.ferry_p;
      var sag = spec.sag || 3.5;
      function at(u, t) {
        return [a[0] + (b[0] - a[0]) * u + Math.sin(t * 2.1) * 0.15 * Math.sin(u * Math.PI),
                a[1] + (b[1] - a[1]) * u - Math.sin(u * Math.PI) * sag, a[2] + (b[2] - a[2]) * u];
      }
      return {
        radius: Math.hypot(b[0] - a[0], b[2] - a[2]) / 2 + 20,
        draw: function (pen, t) {
          var n = 18, prev = at(0, t);
          for (var i = 1; i <= n; i++) {
            var q = at(i / n, t);
            pen.rod(prev, q, 0.3, '#2a2a2e', { m: 'metal' });
            prev = q;
          }
          if (ferry) {
            var u = (ferry[2] - a[2]) / (b[2] - a[2]);
            var on = at(u, t);
            pen.part(frame(on, 0), 'box', [0, -0.4, 0], [1.2, 1.4, 2.4], '#c8b02a', { m: 'metal' });
            pen.rod([on[0], on[1] - 1.1, on[2]], ferry, 0.25, '#3a3a3e');
          }
        }
      };
    });

    /* Spanish moss in the live oaks: grey-green beards that sway. */
    Rigs.register('riverboat_moss', function (spec) {
      var pts = spec.points || [spec.p], seed = spec.seed || 0;
      return {
        radius: 30,
        draw: function (pen, t) {
          if (!pen.near) return;
          for (var i = 0; i < pts.length; i++) {
            var p = pts[i];
            var f = frame(p, hash(i + seed) * TAU);
            for (var s = 0; s < 3; s++) {
              f = child(f, [0, s ? -1.6 : 0, 0], Math.sin(t * 0.8 + i + s * 0.7 + seed) * 0.12, 0,
                        Math.cos(t * 0.6 + i * 1.3 + s) * 0.1);
              pen.part(f, 'box', [0.4, -0.8, 0], [0.5, 1.6, 0.3], s === 2 ? '#8a9a7c' : '#a0ac8c');
              pen.part(f, 'box', [-0.3, -1.0, 0.2], [0.35, 1.8, 0.25], '#94a282');
            }
          }
        }
      };
    });

    /* Wood storks on the sandbar and the far bank: white, black-tipped,
       wading about -- and up and away at a shot. */
    Rigs.register('riverboat_egrets', function (spec, ctx) {
      return global.Fauna.Flock(spec, ctx, { kind: 'stork', n: spec.n || 4, area: spec.area, alt: 10 });
    });

    /* A flag on its staff, streaming in the river breeze. */
    Rigs.register('riverboat_flag', function (spec) {
      var p = spec.p, w = spec.w || 4, col = spec.colour || RED, pennant = !!spec.pennant;
      return {
        radius: 14,
        draw: function (pen, t) {
          var n = 6, h = pennant ? w * 0.4 : w * 0.62;
          for (var i = 0; i < n; i++) {
            var u = (i + 0.5) / n;
            var wave = Math.sin(t * 4 + i * 0.9 + p[0]) * 0.5 * u;
            var hh = pennant ? h * (1 - u * 0.85) : h;
            pen.part(frame([p[0] + u * w, p[1] - (pennant ? h / 2 : hh / 2), p[2] + wave], 0), 'box', [0, 0, 0],
                     [w / n + 0.05, hh, 0.12], col, { ry: Math.cos(t * 4 + i) * 0.2 });
          }
          if (!pennant) {
            pen.part(frame([p[0] + w * 0.18, p[1] - h * 0.3, p[2]], 0), 'box', [0, 0, 0], [w * 0.3, h * 0.36, 0.14],
                     '#f4efe4');
          }
        }
      };
    });

    /* A bell on its yoke: it swings and rings when a wave starts, when one
       is cleared, and (the boat's) along with the calliope. */
    Rigs.register('riverboat_bell', function (spec) {
      var p = spec.p, big = !!spec.big, k = big ? 2.2 : 1;
      var st = { at: -100, n: 0, rung: 0 };
      return {
        radius: 30,
        event: function (kind) {
          var t = Rigs.clock();
          if (kind === 'wave') { st.at = t; st.n = big ? 3 : 5; }
          else if (kind === 'cleared') { st.at = t; st.n = 3; }
          else if (kind === 'lure' && !big) { st.at = t; st.n = 6; }
          st.rung = 0;
        },
        update: function (dt, t, ctx) {
          var u = t - st.at, per = big ? 1.6 : 0.9;
          var swing = Math.floor(u / per);
          if (u >= 0 && swing < st.n && swing >= st.rung && ctx.sound) {
            st.rung = swing + 1;
            ctx.sound(big ? 'll_riverboat_churchbell' : 'll_riverboat_bell', p, big ? 1.2 : 0.8);
          }
        },
        draw: function (pen, t) {
          var u = t - st.at, per = big ? 1.6 : 0.9;
          var amp = u >= 0 && u < st.n * per + 2 ? 0.7 * Math.max(0, 1 - u / (st.n * per + 2)) : 0;
          var f = child(frame(p, 0), [0, 0, 0], Math.sin(u / per * Math.PI) * amp, 0, 0, k);
          pen.part(f, 'box', [0, -0.3, 0], [0.4, 0.6, 0.4], '#2a2a2e');
          pen.part(f, 'cone', [0, -1.6, 0], [2.4, 2.2, 2.4], GILT, { m: 'metal' });
          pen.part(f, 'cyl', [0, -2.7, 0], [2.8, 0.4, 2.8], GILT, { m: 'metal' });
          pen.part(child(f, [0, -1.2, 0], -Math.sin(u / per * Math.PI) * amp * 0.6, 0, 0), 'sph', [0, -1.6, 0],
                   [0.6, 0.6, 0.6], '#5a4a2a');
        }
      };
    });

    /* Mama Jo's: bulbs in four colours along the eaves, swaying, the jukebox
       pulsing through its glass, colour throbbing in the back windows -- and,
       in the back corner, somebody who never stopped dancing. */
    Rigs.register('riverboat_juke', function (spec) {
      var area = spec.area, box = spec.box_p;
      var COLS = ['#ff3a3a', '#3ad8ff', '#fff23a', '#3aff7a'];
      return {
        radius: 50,
        draw: function (pen, t) {
          var y = 11.0 + spec.p[1];
          var n = 14;
          for (var i = 0; i <= n; i++) {
            var x = area[0] + (area[1] - area[0]) * i / n;
            var sag = Math.sin((i % 3) / 3 * Math.PI) * 0.6 + Math.sin(t * 1.4 + i) * 0.08;
            var lit = Math.sin(t * 3 + i * 1.7) > -0.5;
            pen.part(frame([x, y - 0.6 - sag, area[2] - 0.5], 0), 'sph', [0, 0, 0], [0.55, 0.7, 0.55],
                     lit ? COLS[i % 4] : '#4a4a4a', { m: lit ? 'neon' : '' });
          }
          if (!pen.near) return;
          var beat = Math.max(0, Math.sin(t * 7.2));
          if (box) {
            pen.part(frame([box[0], box[1], box[2] - 0.08], 0), 'box', [0, 0, 0], [3.2, 0.5, 0.06],
                     COLS[Math.floor(t * 2) % 4], { m: 'neon', a: 0.5 + beat * 0.5 });
          }
          for (var wi = 0; wi < 2; wi++) {
            var wx = area[0] + (wi ? 31 : 13);
            pen.part(frame([wx, 5.6 + spec.p[1], area[3] - 1.2], 0), 'box', [0, 0, 0], [9, 3.6, 0.1],
                     COLS[(Math.floor(t * 1.8) + wi) % 4], { m: 'neon', a: 0.18 + beat * 0.2 });
          }
          // the dancer in the corner
          var dx = area[0] + 6, dz = area[3] - 8, bob = Math.abs(Math.sin(t * 3.6)) * 0.4;
          var f = frame([dx, 0.4 + bob + spec.p[1], dz], Math.sin(t * 1.8) * 0.8);
          pen.part(f, 'box', [0, 1.4, 0], [1.4, 2.8, 0.9], '#bfefff', { m: 'neon', a: 0.22 });
          pen.part(f, 'box', [0, 3.9, 0], [1.8, 2.2, 1.0], '#bfefff', { m: 'neon', a: 0.22 });
          pen.part(f, 'box', [0, 5.6, 0], [1.2, 1.2, 1.2], '#bfefff', { m: 'neon', a: 0.22 });
          pen.part(child(f, [1.1, 4.6, 0], 0, 0, -1.2 - Math.sin(t * 7.2) * 0.6), 'box', [0, 0.9, 0], [0.5, 2.0, 0.5],
                   '#bfefff', { m: 'neon', a: 0.2 });
        }
      };
    });

    /* A tire on a rope off the oak's low branch, swinging -- with nobody on
       it.  It slows when somebody comes close, and swings on when they go. */
    Rigs.register('riverboat_tire_swing', function (spec) {
      var p = spec.p, rope = spec.rope || 6;
      var st = { amp: 0.4 };
      return {
        radius: 14,
        update: function (dt, t, ctx) {
          st.amp = approach(st.amp, anyoneNear(ctx, p, 16) ? 0.04 : 0.42, 0.5, dt);
        },
        draw: function (pen, t) {
          var a = Math.sin(t * 1.15) * st.amp;
          var f = child(frame(p, 0.3), [0, 0, 0], a, 0, Math.sin(t * 0.6) * st.amp * 0.2);
          pen.part(f, 'box', [0, -rope / 2, 0], [0.2, rope, 0.2], '#8a7a5a');
          pen.part(f, 'torus', [0, -rope - 0.6, 0], [3.0, 1.0, 3.0], '#1e1e22', { rx: Math.PI / 2 });
        }
      };
    });

    /* Boone's rocking chairs on the porch, rocking away with nobody in them
       -- until somebody steps up onto the porch. */
    Rigs.register('riverboat_rockers', function (spec) {
      var xs = spec.xs || [spec.p[0]], y = spec.p[1], z = spec.p[2];
      var st = { amp: 0.2 };
      return {
        radius: 30,
        update: function (dt, t, ctx) {
          st.amp = approach(st.amp, anyoneNear(ctx, [spec.p[0], y, z], 14) ? 0 : 0.2, 1.2, dt);
        },
        draw: function (pen, t) {
          if (!pen.near) return;
          for (var i = 0; i < xs.length; i++) {
            var rock = Math.sin(t * 2.1 + i * 1.3) * st.amp;
            var f = child(frame([xs[i], y, z], Math.PI), [0, 0, 0], rock, 0, 0);
            pen.part(f, 'box', [-0.9, 0.15, 0], [0.2, 0.3, 2.8], '#5a3a22');
            pen.part(f, 'box', [0.9, 0.15, 0], [0.2, 0.3, 2.8], '#5a3a22');
            pen.part(f, 'box', [0, 1.4, 0], [2.0, 0.25, 1.8], '#7a5335');
            pen.part(f, 'box', [0, 2.6, -0.85], [2.0, 2.4, 0.2], '#7a5335');
            for (var l = -1; l <= 1; l += 2) {
              pen.part(f, 'box', [l * 0.9, 0.8, 0.7], [0.2, 1.2, 0.2], '#5a3a22');
              pen.part(f, 'box', [l * 0.9, 0.8, -0.7], [0.2, 1.2, 0.2], '#5a3a22');
            }
          }
        }
      };
    });

    /* The Snag's player piano: the keys going down in a rag nobody is
       playing, the roll turning behind its little window. */
    Rigs.register('riverboat_piano', function (spec) {
      var p = spec.p, st = { heard: 0 };
      return {
        radius: 20,
        update: function (dt, t, ctx) {
          var calm = !(ctx.wave && ctx.wave().phase === 'active');
          if (calm && t - st.heard > 3.2 && ctx.sound && viewerNear(ctx, p, 45)) {
            st.heard = t;
            ctx.sound('ll_riverboat_piano', p, 0.7);
          }
        },
        draw: function (pen, t) {
          if (!pen.near) return;
          for (var k = 0; k < 14; k++) {
            var down = Math.sin(t * 9 + k * 2.6) > 0.55 ? 0.18 : 0;
            pen.part(frame([p[0] + 1.62, p[1] - 2.2 - down, p[2] - 3.2 + k * 0.48], 0), 'box', [0, 0, 0],
                     [0.6, 0.18, 0.42], k % 3 === 1 ? '#1a1a1e' : '#f4f2ea');
          }
          var roll = (t * 0.3) % 1;
          pen.part(frame([p[0] + 1.56, p[1] - 0.9, p[2]], 0), 'box', [0, 0, 0], [0.06, 1.0, 2.4], '#f2ead8');
          for (var h = 0; h < 5; h++) {
            pen.part(frame([p[0] + 1.6, p[1] - 0.5 - ((roll + h / 5) % 1) * 0.8, p[2] - 0.8 + hash(h) * 1.6], 0),
                     'box', [0, 0, 0], [0.04, 0.08, 0.3], '#3a2a1a');
          }
        }
      };
    });

    /* The Snag's batwing doors: two leaves that swing when somebody (or
       something) goes through, and settle back flapping. */
    Rigs.register('riverboat_doors', function (spec) {
      var p = spec.p, w = spec.w || 10;
      var st = { a: 0, v: 0, creak: 0 };
      return {
        radius: 16,
        update: function (dt, t, ctx) {
          var list = (ctx.players ? ctx.players() : []).concat(ctx.zombies ? ctx.zombies() : []);
          var through = false;
          for (var i = 0; i < list.length; i++) {
            var q = list[i].pos;
            if (q && Math.abs(q[0] - p[0]) < w / 2 && Math.abs(q[2] - p[2]) < 2.5) through = true;
          }
          if (through && st.a < 1.0) { st.v = 6; if (t - st.creak > 1 && ctx.sound) { st.creak = t; ctx.sound('ll_riverboat_creak', p, 0.6); } }
          st.v += (-st.a * 30 - st.v * 2.2) * dt;
          st.a += st.v * dt;
        },
        draw: function (pen, t) {
          for (var s = -1; s <= 1; s += 2) {
            var hinge = frame([p[0] + s * w / 2, p[1] + 4.6, p[2] - 0.2], 0);
            var leaf = child(hinge, [0, 0, 0], 0, s * st.a, 0);
            pen.part(leaf, 'box', [-s * w / 4, 0, 0], [w / 2 - 0.2, 3.6, 0.25], '#7a5335');
            for (var sl = 0; sl < 4; sl++) {
              pen.part(leaf, 'box', [-s * w / 4, -1.2 + sl * 0.8, -0.16], [w / 2 - 0.8, 0.3, 0.08], '#5a3a22');
            }
          }
        }
      };
    });

    /* Lint off the gin's suction tower, drifting over the yard like snow. */
    Rigs.register('riverboat_fluff', function (spec) {
      var a = spec.p, b = spec.to_p || [a[0] - 40, 4, a[2] + 30], n = spec.n || 20;
      return {
        radius: Math.hypot(b[0] - a[0], b[2] - a[2]) + 20,
        draw: function (pen, t) {
          var m = pen.near ? n : Math.ceil(n / 3);
          for (var i = 0; i < m; i++) {
            var u = (t * 0.05 + hash(i * 7)) % 1;
            var x = a[0] + (b[0] - a[0]) * u + wander(t * 0.5, i) * 4;
            var y = a[1] + (b[1] - a[1]) * u + Math.sin(u * Math.PI) * 6 + wander(t * 0.7, i * 3);
            var z = a[2] + (b[2] - a[2]) * u + wander(t * 0.4, i * 5) * 5;
            pen.part(frame([x, y, z], t + i), 'box', [0, 0, 0], [0.5, 0.35, 0.5], '#f8f6f0', { a: 0.9 });
          }
        }
      };
    });

    /* A channel buoy, bobbing and leaning in the current, its lamp blinking. */
    Rigs.register('riverboat_buoy', function (spec) {
      var p = spec.p, col = spec.colour || '#c42b20';
      return {
        radius: 10,
        draw: function (pen, t) {
          var f = child(frame([p[0], p[1] - 0.6 + Math.sin(t * 1.4 + p[0]) * 0.25, p[2]], 0), [0, 0, 0],
                        Math.sin(t * 1.1 + p[2]) * 0.12, 0, 0.18 + Math.sin(t * 0.9) * 0.08);
          pen.part(f, 'cyl', [0, 1.4, 0], [2.4, 3.4, 2.4], col);
          pen.part(f, 'cone', [0, 4.0, 0], [2.4, 1.8, 2.4], col);
          pen.part(f, 'box', [0, 5.3, 0], [0.3, 1.0, 0.3], '#2a2a2e');
          var on = (t % 2.5) < 0.4;
          pen.part(f, 'sph', [0, 6.0, 0], [0.7, 0.7, 0.7], on ? (col === '#c42b20' ? '#ff4a3a' : '#4aff6a') : '#3a3a3a',
                   { m: on ? 'neon' : '' });
        }
      };
    });

    /* The Cotton Exchange's clock, stopped at half past seven -- the last
       cruise -- except that every wave moves it on a minute, and while the
       calliope plays its hands spin backwards. */
    Rigs.register('riverboat_clock', function (spec) {
      var p = spec.p, R = spec.r || 2, f0 = frame(p, spec.yaw || 0);
      var st = { lure: -100, spin: 0 };
      return {
        radius: 30,
        event: function (kind) { if (kind === 'lure') st.lure = Rigs.clock(); },
        update: function (dt, t) { if (t - st.lure < LURE) st.spin -= dt * 3; },
        draw: function (pen, t, ctx) {
          var wave = ctx.wave ? ctx.wave().wave || 0 : 0;
          var minutes = 30 + wave;
          var mA = minutes / 60 * TAU + st.spin, hA = (7 + minutes / 60) / 12 * TAU + st.spin / 12;
          pen.part(f0, 'cyl', [0, 0, 0], [R * 2.2, 0.3, R * 2.2], GILT, { rx: Math.PI / 2, m: 'metal' });
          pen.part(f0, 'cyl', [0, 0, 0.12], [R * 2, 0.1, R * 2], '#f4f0e4', { rx: Math.PI / 2 });
          for (var k = 0; k < 12; k++) {
            var a = k / 12 * TAU;
            pen.part(f0, 'box', [Math.sin(a) * R * 0.82, Math.cos(a) * R * 0.82, 0.2], [0.14, 0.34, 0.05], '#1a1a1e',
                     { rz: -a });
          }
          pen.part(child(f0, [0, 0, 0.24], 0, 0, -mA), 'box', [0, R * 0.38, 0], [0.12, R * 0.78, 0.05], '#1a1a1e');
          pen.part(child(f0, [0, 0, 0.28], 0, 0, -hA), 'box', [0, R * 0.26, 0], [0.18, R * 0.52, 0.05], '#1a1a1e');
        }
      };
    });

    /* Mist on the river: low banks of it drifting down with the current. */
    Rigs.register('riverboat_mist', function (spec) {
      var area = spec.area, n = spec.n || 8, y = spec.p[1], len = area[1] - area[0];
      return {
        radius: len,
        draw: function (pen, t) {
          for (var i = 0; i < n; i++) {
            var x = area[1] - ((t * (1.2 + hash(i) * 1.2) + hash(i * 3) * len) % len);
            var z = area[2] + (area[3] - area[2]) * (0.15 + 0.7 * hash(i * 5));
            if (pen.eye && Math.hypot(x - pen.eye[0], z - pen.eye[2]) > 300) continue;
            pen.part(frame([x, y + Math.sin(t * 0.2 + i) * 0.4, z], 0), 'sph', [0, 0, 0],
                     [34 + hash(i * 7) * 20, 3.2, 14 + hash(i * 9) * 10], '#e8ecee', { a: 0.13 });
          }
        }
      };
    });

    /* The landing's steam derrick: the boom swinging out over the water and
       back with a bale on its hook, the cable paying out and in. */
    Rigs.register('riverboat_derrick', function (spec) {
      var p = spec.p, boom = spec.boom || 16;
      return {
        radius: boom + 20,
        draw: function (pen, t) {
          var u = (t % 40) / 40;
          var yaw = Math.PI + Math.sin(u * TAU) * 0.9;
          var f = frame(p, yaw);
          var tip = point(f, [0, -2 + boom * 0.35, boom]);
          pen.rod(p, tip, 0.9, '#5a5f66', { m: 'metal' }, 'box');
          pen.rod([p[0], p[1] + 4, p[2]], tip, 0.2, '#2a2a2e');
          var drop = 6 + Math.max(0, Math.sin(u * TAU * 2)) * 6;
          var hook = [tip[0], tip[1] - drop, tip[2]];
          pen.rod(tip, hook, 0.15, '#2a2a2e');
          var hf = frame(hook, yaw + Math.sin(t * 1.3) * 0.2);
          pen.part(hf, 'box', [0, -2.0, 0], [4.6, 3.0, 2.8], '#f4f2ee');
          pen.part(hf, 'box', [1.3, -2.0, 0], [0.3, 3.1, 2.9], '#c8b088');
          pen.part(hf, 'box', [-1.3, -2.0, 0], [0.3, 3.1, 2.9], '#c8b088');
        }
      };
    });
  }

  // ======================================================= arrival scene
  var Intro = global.AreaIntro;
  if (Intro) {
    var K = Intro.kit;
    var VW = K.VW, VH = K.VH, HEAVY = K.HEAVY;
    var seg = K.seg, lerp = K.lerp, outCubic = K.outCubic, outBack = K.outBack, between = K.between;
    var dot = K.dot, additive = K.additive, roundRect = K.roundRect, fitSize = K.fitSize;
    var rgba = K.rgba, spaced = K.spaced, wobble = K.wobble, sputter = K.sputter;

    function belleShape(ctx, x, y, s, t, lights, steam) {
      // the Delta Belle side on, bow to the left: hull, three decks of
      // white and red, the pilothouse, the stacks, the wheel at the stern
      ctx.save();
      ctx.translate(x, y);
      ctx.scale(s, s);
      ctx.fillStyle = '#3a221c';
      ctx.beginPath(); ctx.moveTo(-330, 0); ctx.lineTo(260, 0); ctx.lineTo(250, 26); ctx.lineTo(-300, 26); ctx.closePath(); ctx.fill();
      ctx.fillStyle = '#e8e2d4';
      ctx.fillRect(-300, -34, 540, 34);
      ctx.fillRect(-260, -84, 470, 50);
      ctx.fillRect(-180, -126, 300, 42);
      ctx.fillRect(-150, -160, 40, 34);
      ctx.fillStyle = '#b8282a';
      ctx.fillRect(-310, -36, 560, 5);
      ctx.fillRect(-268, -86, 486, 5);
      ctx.fillRect(-188, -128, 316, 5);
      ctx.fillRect(-156, -164, 52, 6);
      // windows, warm, coming on as the lights do
      for (var row = 0; row < 3; row++) {
        var wy = [-24, -72, -114][row], x0 = [-280, -240, -170][row], x1 = [220, 190, 100][row];
        for (var wx = x0; wx < x1; wx += 22) {
          var lit = lights > (wx - x0) / (x1 - x0) * 0.8 + row * 0.07;
          ctx.fillStyle = lit ? '#ffcf7a' : '#5a5048';
          ctx.fillRect(wx, wy, 12, row === 0 ? 14 : 18);
          if (lit) additive(ctx, function () { dot(ctx, '#ffb84a', wx + 6, wy + 8, 16, 0.25); });
        }
      }
      // the stacks
      [[-215, '#1e1e22'], [-190, '#26262c']].forEach(function (sk) {
        ctx.fillStyle = sk[1];
        ctx.fillRect(sk[0], -262, 16, 182);
        ctx.fillStyle = '#e2b04a';
        for (var c = 0; c < 6; c++) ctx.fillRect(sk[0] - 6 + c * 5, -274 - (c % 2) * 6, 3, 14);
        ctx.fillRect(sk[0] - 3, -250, 22, 4);
      });
      // the name between the stacks
      ctx.fillStyle = '#b8282a';
      ctx.fillRect(-232, -226, 70, 24);
      ctx.fillStyle = '#e2b04a';
      ctx.font = 'bold 15px ' + HEAVY; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.fillText('D B', -197, -214);
      // the deck bulbs, chasing
      for (var b = 0; b < 3; b++) {
        var by = [-34, -84, -126][b], bx0 = [-300, -260, -180][b], bx1 = [240, 210, 120][b];
        for (var bx = bx0, i = 0; bx < bx1; bx += 12, i++) {
          var on = lights > 0.3 && (i + Math.floor(t * 8)) % 4 !== 0;
          if (!on) continue;
          ctx.fillStyle = '#fff2c8';
          ctx.fillRect(bx, by - 2, 3, 3);
          additive(ctx, function () { dot(ctx, '#ffd88a', bx + 1, by, 7, 0.5 * lights); });
        }
      }
      // the sternwheel, turning, and the water off it
      ctx.save();
      ctx.translate(292, -14);
      ctx.rotate(t * 1.4);
      ctx.strokeStyle = '#b8282a'; ctx.lineWidth = 6;
      ctx.beginPath(); ctx.arc(0, 0, 52, 0, Math.PI * 2); ctx.stroke();
      for (var sp = 0; sp < 12; sp++) {
        ctx.rotate(Math.PI / 6);
        ctx.fillStyle = '#8a1c1e'; ctx.fillRect(-3, -54, 6, 54);
        ctx.fillStyle = '#c42b20'; ctx.fillRect(-10, -58, 20, 8);
      }
      ctx.restore();
      ctx.fillStyle = 'rgba(220,232,236,0.6)';
      for (var d = 0; d < 10; d++) {
        var u = (t * 1.3 + d / 10) % 1;
        ctx.fillRect(330 + u * 30 + d, -40 + u * u * 70, 3, 7);
      }
      // the calliope's steam
      if (steam > 0) {
        for (var st = 0; st < 8; st++) {
          var q = (t * 2.4 + st / 8) % 1;
          ctx.fillStyle = 'rgba(244,246,248,' + (0.7 * (1 - q) * steam).toFixed(3) + ')';
          ctx.beginPath(); ctx.arc(40 + st * 9 + q * 14, -132 - q * 70, 5 + q * 16, 0, Math.PI * 2); ctx.fill();
        }
      }
      // smoke from the stacks
      for (var sm = 0; sm < 9; sm++) {
        var k = (t * 0.32 + sm / 9) % 1;
        ctx.fillStyle = 'rgba(40,36,44,' + (0.55 * (1 - k)).toFixed(3) + ')';
        ctx.beginPath(); ctx.arc(-200 + k * 240 + Math.sin(sm) * 10, -282 - k * 150, 14 + k * 60, 0, Math.PI * 2); ctx.fill();
      }
      ctx.restore();
    }

    Intro.register('riverboat', {
      tagline: 'The last cruise never left the bank. The band played on anyway.',
      accent: '#ffb86a',
      cues: [[0.25, 'll_riverboat_whistle', 0.7], [1.3, 'll_riverboat_calliope', 0.75],
             [2.55, 'll_clunk', 0.9], [3.6, 'll_riverboat_bell', 0.6]],
      shakes: [[2.55, 9, 0.35]],
      tagY: 836, tagAt: 3.0,
      setup: function (r) {
        var d = { flies: [], zeds: [], ripples: [], trees: [] };
        for (var i = 0; i < 60; i++) d.flies.push({ x: r() * VW, y: between(r, 460, 860), p: r() * 6, s: between(r, 2, 4) });
        for (i = 0; i < 46; i++) d.trees.push({ x: i * 36 + between(r, -10, 10), h: between(r, 40, 110), w: between(r, 30, 60) });
        for (i = 0; i < 26; i++) d.ripples.push({ y: between(r, 560, 880), x: r() * VW, w: between(r, 40, 140), v: between(r, 20, 50) });
        var looks = [['#f4f4f0', '#1a1a1e', '#6fae55'], ['#1e1e24', '#2a2a30', '#7fb069'], ['#f2c8d8', '#f2c8d8', '#5f9a4c'],
                     ['#f2f2ee', '#3a4a6a', '#86b86a'], ['#c42b20', '#f2f2ee', '#6c9f68'], ['#a83a2a', '#3a5a8a', '#79a84e']];
        var xs = [120, 230, 330, 1230, 1350, 1470];
        for (i = 0; i < 6; i++) {
          d.zeds.push({ x: xs[i] + between(r, -20, 20), at: 0.8 + i * 0.22, p: r() * 6, look: looks[i], dir: xs[i] < 800 ? 1 : -1 });
        }
        return d;
      },
      draw: function (ctx, t, d) {
        // the sky at sundown, the sun going down behind the far bank
        var g = ctx.createLinearGradient(0, 0, 0, 540);
        g.addColorStop(0, '#1a1840'); g.addColorStop(0.45, '#5a2e5e'); g.addColorStop(0.8, '#e2683a'); g.addColorStop(1, '#ffb05a');
        ctx.fillStyle = g; ctx.fillRect(0, 0, VW, 540);
        var sunY = 470 + t * 9;
        additive(ctx, function () {
          dot(ctx, '#ffcf7a', 1120, sunY, 260, 0.35);
          dot(ctx, '#ff9a4a', 1120, sunY, 120, 0.6);
        });
        ctx.fillStyle = '#ffe2a0';
        ctx.beginPath(); ctx.arc(1120, sunY, 46, 0, Math.PI * 2); ctx.fill();
        // the far bank: willows and cypress in silhouette
        ctx.fillStyle = '#1e2418';
        d.trees.forEach(function (tr) {
          ctx.beginPath(); ctx.ellipse(tr.x, 540 - tr.h * 0.4, tr.w, tr.h * 0.6, 0, 0, Math.PI * 2); ctx.fill();
        });
        ctx.fillRect(0, 520, VW, 22);
        // the river: the sky in it, the sun's road across it
        var rg = ctx.createLinearGradient(0, 540, 0, VH);
        rg.addColorStop(0, '#8a5a3a'); rg.addColorStop(0.3, '#5a3a2e'); rg.addColorStop(1, '#2a1e1a');
        ctx.fillStyle = rg; ctx.fillRect(0, 540, VW, VH - 540);
        additive(ctx, function () {
          for (var k = 0; k < 22; k++) {
            var yy = 548 + k * 12, ww = 60 + k * 9 + Math.sin(t * 3 + k) * 20;
            ctx.fillStyle = rgba('#ffb86a', 0.32 - k * 0.012);
            ctx.fillRect(1120 - ww / 2 + Math.sin(t * 2 + k * 1.7) * 14, yy, ww, 3);
          }
        });
        d.ripples.forEach(function (rp) {
          var x = (rp.x - t * rp.v + VW * 2) % (VW + 200) - 100;
          ctx.fillStyle = 'rgba(255,220,170,0.12)';
          ctx.fillRect(x, rp.y, rp.w, 2);
        });
        // the Delta Belle, sliding in from the right to her landing
        var k2 = outCubic(seg(t, 0.0, 2.2));
        var bx = lerp(2100, 860, k2), by = 664;
        var lights = seg(t, 1.0, 2.6), steam = t > 1.3 && t < 4.8 ? 1 : 0;
        // her lights in the water
        additive(ctx, function () {
          for (var w2 = 0; w2 < 14; w2++) {
            ctx.fillStyle = rgba('#ffcf7a', 0.18 * lights);
            ctx.fillRect(bx - 300 + w2 * 42 + Math.sin(t * 3 + w2) * 6, by + 30 + (w2 % 3) * 9, 18, 3);
          }
        });
        belleShape(ctx, bx, by, 1.06, t, lights, steam);
        // the landing in front, the bollards, the bales, the infected
        // coming down it toward the boat
        ctx.fillStyle = '#2a2420';
        ctx.beginPath(); ctx.moveTo(0, 790); ctx.lineTo(VW, 760); ctx.lineTo(VW, VH); ctx.lineTo(0, VH); ctx.closePath(); ctx.fill();
        ctx.fillStyle = '#3a322a';
        for (var cb = 0; cb < 40; cb++) ctx.fillRect(cb * 42 + (cb % 2) * 10, 800 + (cb % 3) * 24, 30, 10);
        ctx.fillStyle = '#18181a';
        for (var bo = 0; bo < 6; bo++) { ctx.fillRect(140 + bo * 260, 768 - bo * 5, 18, 26); ctx.fillRect(134 + bo * 260, 764 - bo * 5, 30, 6); }
        ctx.fillStyle = '#e8e4da';
        ctx.fillRect(540, 760, 60, 34); ctx.fillRect(600, 760, 60, 34); ctx.fillRect(570, 726, 60, 34);
        ctx.fillStyle = '#b8a078';
        [556, 584, 616, 644, 586, 614].forEach(function (x, i) { ctx.fillRect(x, i < 4 ? 760 : 726, 5, 34); });
        var L = global.LastLightScenes;
        d.zeds.forEach(function (z) {
          var k3 = seg(t, z.at, z.at + 0.5);
          if (k3 <= 0) return;
          var x = z.x + z.dir * (t - z.at) * (steam ? 34 : 18);
          ctx.save(); ctx.globalAlpha = k3;
          if (L && L.shambler) L.shambler(ctx, x, 812, 2.6, t, z.look, z.dir, z.p);
          ctx.restore();
        });
        // fireflies over the water and the landing
        additive(ctx, function () {
          d.flies.forEach(function (f) {
            var b = Math.sin(t * 2.2 + f.p);
            if (b < 0.2) return;
            dot(ctx, '#d8ff6a', f.x + Math.sin(t + f.p) * 10, f.y + Math.cos(t * 0.7 + f.p) * 6, f.s * 3, (b - 0.2) * 0.9);
          });
        });
      },
      title: function (ctx, t, d, run) {
        var name = (run.info.name || 'The Delta Belle').toUpperCase();
        var k = outBack(seg(t, 0.45, 1.0), 1.2);
        if (k <= 0) return;
        var settle = Math.max(0, 1 - (t - 1.0) / 2.4);
        ctx.save();
        ctx.translate(800, 196 - (1 - k) * 380);
        ctx.rotate(Math.sin(t * 2.6) * 0.035 * settle + wobble(t, 2.55, 0.05, 18, 4));
        // the chains up out of frame
        ctx.strokeStyle = '#8a7a5a'; ctx.lineWidth = 4;
        [-360, 360].forEach(function (cx) {
          for (var y = -300; y < -112; y += 18) {
            ctx.beginPath(); ctx.ellipse(cx, y + 9, (y / 18) % 2 ? 3 : 6, 9, 0, 0, Math.PI * 2); ctx.stroke();
          }
        });
        // the showboat's playbill: scalloped, red and gilt, bulbs round it
        ctx.fillStyle = '#6a1418';
        roundRect(ctx, -470, -112, 940, 224, 26); ctx.fill();
        ctx.fillStyle = '#b8282a';
        roundRect(ctx, -456, -98, 912, 196, 18); ctx.fill();
        ctx.strokeStyle = '#e2b04a'; ctx.lineWidth = 5;
        roundRect(ctx, -440, -82, 880, 164, 12); ctx.stroke();
        var chase = Math.floor(t * 10);
        for (var i = 0; i < 44; i++) {
          var u = i / 44, per = 2 * (912 + 196), dd = u * per, px, py;
          if (dd < 912) { px = -456 + dd; py = -98; }
          else if (dd < 912 + 196) { px = 456; py = -98 + (dd - 912); }
          else if (dd < 2 * 912 + 196) { px = 456 - (dd - 912 - 196); py = 98; }
          else { px = -456; py = 98 - (dd - 2 * 912 - 196); }
          var lit = (i + chase) % 3 !== 0 && sputter(t, 0.9 + i * 0.01, i) > 0.5;
          ctx.fillStyle = lit ? '#fff2c8' : '#5a3a2a';
          ctx.beginPath(); ctx.arc(px, py, 6, 0, Math.PI * 2); ctx.fill();
          if (lit) additive(ctx, function () { dot(ctx, '#ffd88a', px, py, 16, 0.45); });
        }
        ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.font = 'bold 19px ' + HEAVY; ctx.fillStyle = '#f2e2b0';
        spaced(ctx, 'RIVERBOAT CASINO  ·  BELLE LANDING  ·  GRAND SALOON', 0, -56, 4);
        var size = fitSize(ctx, name, '900 #px ' + HEAVY, 88, 760, 0.06);
        ctx.font = '900 ' + size + 'px ' + HEAVY;
        ctx.fillStyle = '#3a0a0c'; spaced(ctx, name, 4, 12, size * 0.06);
        ctx.fillStyle = '#f2d28a'; spaced(ctx, name, 0, 7, size * 0.06);
        ctx.font = 'bold 19px ' + HEAVY; ctx.fillStyle = '#f2e2b0';
        spaced(ctx, 'LAST CRUISE TONIGHT 7:30  ·  BAND & CALLIOPE', 0, 66, 4);
        // CANCELLED, slapped across it
        var ks = seg(t, 2.45, 2.6);
        if (ks > 0) {
          ctx.save();
          ctx.translate(250, 54);
          ctx.rotate(-0.14);
          ctx.scale(lerp(2.2, 1, ks), lerp(2.2, 1, ks));
          ctx.globalAlpha *= ks;
          ctx.strokeStyle = '#1e1e22'; ctx.lineWidth = 6;
          roundRect(ctx, -150, -34, 300, 68, 8); ctx.stroke();
          ctx.fillStyle = '#1e1e22';
          ctx.font = '900 44px ' + HEAVY;
          spaced(ctx, 'CANCELLED', 0, 2, 4);
          ctx.restore();
        }
        ctx.restore();
      }
    });
  }

  // ===================================================== world-page picture
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    /* The Delta Belle at her landing at sundown: the horde on the gangway
       and wading out of the river, the team on the boiler deck's rail, the
       wheel and the stacks, the levee behind. */
    Thumbs.registerWorld('ll_riverboat', {
      camera: [[-86, 27, 42], [0, 19, -44], 58],
      sky: { top: '#2a2a58', horizon: '#ff9a52', sun: [-0.55, 0.15, -0.72], clouds: 0.4, tint: '#ffc294' },
      build: function (parts, k) {
        var RED = '#b8282a', GILT = '#e2b04a', WHITE = '#f4efe4', DECK = '#c8a87e';
        // the landing, the river, the far bank and its willows
        k.box([0, -0.5, 41], [260, 1, 110], '#8a8276', { st: 1 });
        k.box([0, -2.6, -77], [260, 1, 126], '#2e2618');
        k.box([0, -0.8, -77], [260, 0.4, 126], '#5e5a30', { m: 'glass', a: 0.62 });
        k.box([0, 0, -148], [260, 4, 16], '#3a5030', { st: 1 });
        for (var tr = 0; tr < 11; tr++) {
          k.shape('sph', [-120 + tr * 24, 10 + (tr % 3) * 2, -148], [18, 12, 12], tr % 2 ? '#5a7a3a' : '#4a6a32');
        }
        for (var bo = 0; bo < 6; bo++) k.shape('cyl', [-60 + bo * 20, 1.2, -12], [1.8, 2.4, 1.8], '#2a2d31');
        // the Delta Belle: hull, casino, boiler deck, saloon, texas, pilothouse
        var bz = -44;
        k.box([0, -0.4, bz], [112, 4.4, 26], '#4a2a22');
        k.box([0, 2.4, bz], [112, 1.2, 26], DECK, { st: 1 });
        k.box([-62, 2.4, bz], [12, 1.2, 18], DECK, { st: 1 });
        k.box([-4, 7.0, bz], [86, 7.6, 18], '#e0d8c6');
        for (var w = 0; w < 9; w++) k.box([-44 + w * 10, 7.0, bz + 9.05], [5, 3.6, 0.2], '#ffcf7a', { m: 'neon' });
        k.box([-2, 11.3, bz], [98, 1, 26], DECK, { st: 1 });
        k.box([-6, 15.6, bz], [72, 7.6, 16], WHITE);
        for (w = 0; w < 7; w++) k.box([-36 + w * 10, 15.6, bz + 8.05], [5, 4, 0.2], '#ffcf7a', { m: 'neon' });
        k.box([-6, 20.0, bz], [78, 1, 22], DECK, { st: 1 });
        k.box([-12, 23.4, bz], [46, 5.8, 10], WHITE);
        k.box([-30, 28.6, bz], [10, 4.6, 8], WHITE);
        k.box([-30, 31.4, bz], [11, 0.8, 9], RED);
        k.box([-2, 13.0, bz + 12.6], [98, 1.4, 0.4], WHITE);
        k.box([-6, 21.6, bz + 10.6], [78, 1.4, 0.4], WHITE);
        for (var lt = 0; lt < 25; lt++) {
          k.shape('sph', [-50 + lt * 4, 10.6, bz + 13.2], [0.7, 0.7, 0.7], lt % 4 ? '#fff2c8' : '#ffb84a', { m: 'neon' });
          if (lt < 19) k.shape('sph', [-42 + lt * 4, 19.3, bz + 11.2], [0.7, 0.7, 0.7], '#fff2c8', { m: 'neon' });
        }
        // her name on the texas rail
        k.box([-6, 23.4, bz + 11.4], [34, 2.6, 0.3], WHITE);
        k.box([-6, 23.4, bz + 11.6], [30, 1.6, 0.1], RED);
        // the stacks and their crowns, smoke off them
        [-1, 1].forEach(function (s) {
          k.shape('cyl', [-42, 36, bz + s * 4], [3, 30, 3], '#26262c');
          k.shape('cyl', [-42, 51.2, bz + s * 4], [4.4, 1, 4.4], GILT);
          k.shape('sph', [-36 + s * 3, 58, bz + s * 4], [9, 6, 9], '#4a4a50', { a: 0.45 });
          k.shape('sph', [-26 + s * 4, 64, bz + s * 4], [12, 7, 12], '#5a5a60', { a: 0.3 });
        });
        // the sternwheel: paddles round the hub
        for (var pd = 0; pd < 4; pd++) {
          k.box([64, 5, bz], [1.4, 17, 24], pd % 2 ? RED : '#9a2224', { r: [0, 0, pd * Math.PI / 4] });
        }
        k.shape('cyl', [64, 5, bz], [3, 26, 3], '#3a2a1e', { r: [Math.PI / 2, 0, 0] });
        // the gangway, the horde on it and on the landing, more wading in
        k.box([-20, 2.4, -22.5], [7, 0.6, 17], '#a07a52', { st: 1 });
        k.zombie('common', -20, -18, Math.PI, 0, 'riverboat', 2, 2.7);
        k.zombie('common', -21, -25, Math.PI, 2, 'riverboat', 2, 2.7);
        k.zombie('common', -12, -2, 2.9, 1, 'riverboat', 0);
        k.zombie('common', 2, 6, -2.9, 4, 'riverboat', 0);
        k.zombie('common', 14, -4, -2.6, 6, 'riverboat', 2);
        k.zombie('bloater', -32, 4, 2.6, 0, 'riverboat', 0);
        k.zombie('common', -76, -30, 0.6, 5, 'riverboat', 0, -2.1);
        k.zombie('common', -84, -40, 0.8, 3, 'riverboat', 2, -2.1);
        k.zombie('common', -70, -52, 0.5, 7, 'riverboat', 0, -2.1);
        // the team along the boiler deck's rail, one up on the texas
        k.survivor(-22, -33, 0.2, 0, 11.8);
        k.survivor(-14, -33, -0.2, 1, 11.8);
        k.survivor(-6, -32, 0.4, 2, 11.8);
        k.survivor(-34, -35, 0.1, 3, 20.5);
        // bales and a gas lamp on the landing
        k.box([-48, 1.6, 10], [10, 3.2, 6], '#f6f4ee', { st: 1 });
        k.box([-46, 4.8, 11], [5, 3.2, 3], '#f6f4ee', { st: 1 });
        k.shape('cyl', [-38, 6, 18], [0.9, 12, 0.9], '#26302a');
        k.box([-38, 12.8, 18], [2, 1.6, 2], '#ffe2a8', { m: 'neon' });
      }
    });
  }
})(window);
