/* Rail Rivals -- Red Centre (app/game/maps/events/rail_rivals/redcentre.py).

   One script for the line, loaded with the game after the world's own and
   on the world page for its picture:

   * its sounds: the fire's crackle and roar, the bushfire siren, the hose,
     galahs, the heeler's bark, the level crossing's bell, the Flying
     Doctor's engines, the regatta crowd, the flies;
   * its twist as the Game View draws it (RailTwists.bushfire, for the
     plugin in rail_rivals.js): the fire front running down its zone -- a
     wall of flame, the scrub burning behind it, the smoke leaning on the
     wind, the black ground it leaves -- the drenched firebreaks, the hoses,
     the drip torches, and the rings that say what E does;
   * its moving scenery (rigs): kangaroos and emus that bolt when you come
     close, galahs and budgerigars, wedge-tailed eagles, willy-willies, a
     dry storm flickering over the ranges, the water bomber that works the
     fires, the Flying Doctor doing circuits, the road train that waits at
     the level crossings, the opal blowers and the headframe's sheave, the
     Hills Hoist, the regatta's bottomless boats, the fire danger boards,
     the drinkers on the pub verandah -- and a Big Galah that watches you,
     a swagman by the billabong, a goanna on an old Holden, a heeler in a
     ute, a lost opal in the mullock, and the flies, if you stand still;
   * its arrival scene and its world-page picture. */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2;

  function flat(a, b) { return Math.hypot(a[0] - b[0], a[2] - b[2]); }
  function clamp(v, a, b) { return v < a ? a : (v > b ? b : v); }
  function h1(n) { var s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); }
  /* The ground's height from a grid the map sends with a rig. */
  function groundAt(g, x, z, fallback) {
    if (!g || !g.h) return fallback;
    var fx = clamp((x - g.x0) / g.s, 0, g.nx - 1.001), fz = clamp((z - g.z0) / g.s, 0, g.nz - 1.001);
    var i = Math.floor(fx), j = Math.floor(fz), u = fx - i, v = fz - j;
    var a = g.h[j * g.nx + i], b = g.h[j * g.nx + i + 1], c = g.h[(j + 1) * g.nx + i], d = g.h[(j + 1) * g.nx + i + 1];
    return (a * (1 - u) + b * u) * (1 - v) + (c * (1 - u) + d * u) * v;
  }

  // ============================================================= sounds
  var GA = global.GameAudio;
  if (GA && GA.register) {
    GA.register('rr_rc_crackle', function (vol) {
      // dry scrub going up: pops and snaps over a low rush
      this.noise({ filter: 'bandpass', freq: 700, dur: 0.5, gain: 0.05 * vol });
      for (var i = 0; i < 4; i++) {
        this.later(i * 90 + (i % 2) * 40, function () {
          this.noise({ filter: 'highpass', freq: 2600, freqEnd: 1400, dur: 0.04, gain: 0.12 * vol });
        });
      }
    });
    GA.register('rr_rc_roar', function (vol) {
      this.noise({ filter: 'lowpass', freq: 380, dur: 1.8, gain: 0.16 * vol });
      this.noise({ filter: 'bandpass', freq: 900, dur: 1.4, gain: 0.05 * vol });
    });
    GA.register('rr_rc_siren', function (vol) {
      // the fire brigade's siren winding up and down
      this.tone({ type: 'sawtooth', freq: 420, freqEnd: 880, dur: 0.9, gain: 0.05 * vol });
      this.later(900, function () { this.tone({ type: 'sawtooth', freq: 880, freqEnd: 460, dur: 0.9, gain: 0.05 * vol }); });
      this.tone({ type: 'sine', freq: 210, freqEnd: 440, dur: 0.9, gain: 0.04 * vol });
    });
    GA.register('rr_rc_whoosh', function (vol) {
      this.noise({ filter: 'bandpass', freq: 300, freqEnd: 1600, dur: 0.7, gain: 0.2 * vol });
      this.tone({ type: 'sine', freq: 70, freqEnd: 40, dur: 0.8, gain: 0.1 * vol });
    });
    GA.register('rr_rc_hose', function (vol) {
      this.noise({ filter: 'highpass', freq: 3200, dur: 1.6, gain: 0.09 * vol });
      this.noise({ filter: 'bandpass', freq: 1200, dur: 1.4, gain: 0.04 * vol });
    });
    GA.register('rr_rc_galah', function (vol) {
      // a galah's screech: two harsh rasps
      for (var i = 0; i < 2; i++) {
        this.later(i * 210, function () {
          this.tone({ type: 'sawtooth', freq: 1900, freqEnd: 1300, dur: 0.16, gain: 0.05 * vol });
          this.noise({ filter: 'bandpass', freq: 2400, dur: 0.14, gain: 0.05 * vol });
        });
      }
    });
    GA.register('rr_rc_bark', function (vol) {
      this.tone({ type: 'square', freq: 320, freqEnd: 180, dur: 0.1, gain: 0.08 * vol });
      this.noise({ filter: 'bandpass', freq: 900, dur: 0.08, gain: 0.08 * vol });
      this.later(180, function () { this.tone({ type: 'square', freq: 340, freqEnd: 190, dur: 0.1, gain: 0.07 * vol }); });
    });
    GA.register('rr_rc_ding', function (vol) {
      this.tone({ type: 'triangle', freq: 1250, freqEnd: 1240, dur: 0.3, gain: 0.07 * vol });
      this.tone({ type: 'sine', freq: 2500, dur: 0.18, gain: 0.02 * vol });
    });
    GA.register('rr_rc_plane', function (vol) {
      this.tone({ type: 'sawtooth', freq: 92, freqEnd: 96, dur: 1.6, gain: 0.04 * vol });
      this.tone({ type: 'square', freq: 184, freqEnd: 190, dur: 1.6, gain: 0.015 * vol });
      this.noise({ filter: 'lowpass', freq: 500, dur: 1.6, gain: 0.03 * vol });
    });
    GA.register('rr_rc_horn', function (vol) {
      // a road train's air horns
      this.tone({ type: 'sawtooth', freq: 233, dur: 1.0, gain: 0.07 * vol });
      this.tone({ type: 'sawtooth', freq: 294, dur: 1.0, gain: 0.05 * vol });
    });
    GA.register('rr_rc_cheer', function (vol) {
      this.noise({ filter: 'bandpass', freq: 1100, dur: 1.4, gain: 0.08 * vol });
      for (var i = 0; i < 3; i++) {
        this.later(120 + i * 260, function () { this.tone({ type: 'triangle', freq: 600 + i * 90, freqEnd: 820, dur: 0.2, gain: 0.03 * vol }); });
      }
    });
    GA.register('rr_rc_buzz', function (vol) {
      this.tone({ type: 'sawtooth', freq: 220, freqEnd: 260, dur: 0.6, gain: 0.025 * vol });
      this.tone({ type: 'sawtooth', freq: 233, freqEnd: 205, dur: 0.6, gain: 0.02 * vol });
    });
    GA.register('rr_rc_twinkle', function (vol) {
      [2093, 2637, 3136, 4186].forEach(function (f, i) {
        this.later(i * 70, function () { this.tone({ type: 'sine', freq: f, dur: 0.25, gain: 0.04 * vol }); });
      }, this);
    });
    GA.register('rr_rc_whistle', function (vol) {
      // a swagman's tin whistle: a jaunty little run
      [784, 880, 988, 1175, 988, 880].forEach(function (f, i) {
        this.later(i * 150, function () { this.tone({ type: 'triangle', freq: f, dur: 0.14, gain: 0.04 * vol }); });
      }, this);
    });
  }

  // ========================================================= the twist
  /* The fire zones, drawn from the race's state: a zone warned is smoke
     climbing at the end it will catch from; a zone burning is a wall of
     flame across its whole width running down it, the scrub flaring and
     dying behind, smoke leaning on the wind, embers, and black ground where
     it has been (fading back to straw once it is out).  A drenched firebreak
     is dark wet ground across the zone at its line, steaming when the fire
     reaches it; a hose throws its arc when somebody drenches one.  The drip
     torches hang from their posts; and where E does something, a ring. */
  var Twists = global.RailTwists || (global.RailTwists = {});
  Twists.bushfire = function (ctx) {
    var SPEED = 10.0, BURN = 13.0, TANK_R = 4.6, TORCH_R = 4.6, REST = 20.0;
    var zones = [], tanks = [], torches = [], rows = [], next = 0, stAt = 0, wind = [0.62, 0.42];
    var sprays = [], crackAt = 0, roarAt = 0;

    function now() { return performance.now() / 1000; }
    function since() { return now() - stAt; }

    function load(map) {
      var mk = (map && map.markers) || {}, extra = mk.extra || {}, bf = extra.bushfire || {};
      wind = bf.wind || wind;
      zones = (bf.zones || []).map(function (z, i) {
        return { i: i, band: new ctx.Lane(z.path), path: z.path, half: z.half || 10, name: z.name || 'the scrub',
                 outAt: -1e9, cross: {}, wetUntil: {} };
      });
      var lanes = ctx.lanes();
      zones.forEach(function (z) {
        Object.keys(lanes).forEach(function (lane) {
          var path = lanes[lane], best = null;
          for (var d = 0; d <= path.length; d += 2) {
            var p = path.at(d), s = z.band.project(p[0], p[1]), q = z.band.at(s);
            var off = Math.hypot(q[0] - p[0], q[1] - p[1]);
            if (!best || off < best.off) best = { off: off, d: d, s: s, p: [p[0], p[3], p[1]] };
          }
          if (best && best.off < z.half + 1) z.cross[lane] = best;
        });
      });
      tanks = ((mk.points || {}).tank || []).map(function (m) { return { p: m.p, zone: m.zone, lane: m.lane }; });
      torches = ((mk.points || {}).torch || []).map(function (m) {
        var z = zones[m.zone], s = z ? z.band.project(m.p[0], m.p[2]) : 0;
        return { p: m.p, zone: m.zone, s: s, dir: z && s < z.band.length / 2 ? 1 : -1, litAt: -1e9 };
      });
      rows = zones.map(function () { return { s: 'idle', dir: 1, s0: 0, left: 0, front: 0, rest: 0 }; });
      sprays = [];
    }

    function apply(tw) {
      if (!tw.fire) return;
      var t = now();
      tw.fire.forEach(function (r, i) {
        var z = zones[i];
        if (!z) return;
        var was = rows[i] ? rows[i].s : 'idle';
        if (was === 'burn' && r.s === 'idle') z.outAt = t;
        rows[i] = { s: r.s, dir: r.dir || 1, s0: r.s0 || 0, left: r.left || 0, front: r.front || 0, rest: r.rest || 0 };
        Object.keys(r.wet || {}).forEach(function (lane) { z.wetUntil[lane] = t + (r.wet[lane] || 0); });
      });
      next = tw.next || 0;
      stAt = t;
    }

    function front(i) {
      var r = rows[i];
      if (!r) return -1e9;
      if (r.s === 'burn') return r.front + since() * SPEED;
      if (r.s === 'warn') return -SPEED * Math.max(0, r.left - since());
      return -1e9;
    }
    function runOf(z, r) { return r.dir > 0 ? z.band.length - r.s0 : r.s0; }
    function sAt(r, u) { return r.s0 + r.dir * u; }
    function wet(z, lane) { return Math.max(0, (z.wetUntil[lane] || 0) - now()); }
    function quiet() { return rows.every(function (r) { return r.s === 'idle'; }); }
    function restLeft(i) { var r = rows[i]; return r && r.s === 'idle' ? Math.max(0, r.rest - since()) : 0; }

    /* A point across the band: s along it, w across (+ is the band's right). */
    function across(z, s, w) {
      var a = z.band.at(s);
      return [a[0] + Math.cos(a[2]) * w, a[3], a[1] - Math.sin(a[2]) * w, a[2]];
    }

    function flame(r, x, y, z, h, w, time, seed, hot) {
      var flick = 0.65 + 0.35 * Math.sin(time * 13 + seed * 5.1) + 0.15 * Math.sin(time * 29 + seed);
      var hh = h * flick;
      r.pushRaw('cone', x, y + hh / 2, z, 0, time * 2 + seed, 0, w, hh, w, hot ? [1, 0.42, 0.08] : [0.95, 0.3, 0.06],
                0.9, 0, 2, 1, null);
      r.pushRaw('cone', x, y + hh * 0.36, z, 0, seed, 0, w * 0.55, hh * 0.62, w * 0.55, [1, 0.86, 0.32], 0.92, 0, 2, 1, null);
    }

    function drawZone(r, z, i, time, dt, eye) {
      var row = rows[i], f = front(i), run = runOf(z, row);
      var char = 0;
      if (row.s === 'burn') char = 1;
      else if (row.s === 'idle') char = Math.max(0, 1 - (now() - z.outAt) / 40);
      // the black ground the fire has left
      if (char > 0) {
        var upto = row.s === 'burn' ? Math.min(f, run) : run;
        var pts = z.path;
        for (var k = 0; k < pts.length - 1; k++) {
          var sa = z.band.project(pts[k][0], pts[k][2]), sb = z.band.project(pts[k + 1][0], pts[k + 1][2]);
          var ua = row.dir > 0 ? sa - row.s0 : row.s0 - sa, ub = row.dir > 0 ? sb - row.s0 : row.s0 - sb;
          var um = (ua + ub) / 2;
          if (um < 0 || um > upto) continue;
          var len = Math.hypot(pts[k + 1][0] - pts[k][0], pts[k + 1][2] - pts[k][2]);
          var yaw = Math.atan2(pts[k + 1][0] - pts[k][0], pts[k + 1][2] - pts[k][2]);
          r.pushRaw('box', (pts[k][0] + pts[k + 1][0]) / 2, Math.max(pts[k][1], pts[k + 1][1]) + 0.12,
                    (pts[k][2] + pts[k + 1][2]) / 2, 0, yaw, 0, z.half * 2, 0.08, len + 0.4, [0.1, 0.08, 0.06],
                    0.62 * char, 0, 0, 0, null);
          // smouldering stumps glowing in the black for a while
          if (row.s === 'burn' && f - um < BURN * SPEED * 1.6 && h1(k * 3.1 + i) < 0.5) {
            var q = across(z, sAt(row, um), (h1(k * 7.3) - 0.5) * z.half * 1.6);
            r.pushRaw('sph', q[0], q[1] + 0.3, q[2], 0, 0, 0, 0.9, 0.5, 0.9, [1, 0.35, 0.08],
                      0.5 + 0.4 * Math.sin(time * 3 + k), 0, 2, 0.8, null);
          }
        }
      }
      if (row.s === 'warn') {
        // smoke climbing where it will catch, a glow in the grass
        var w0 = across(z, row.s0, 0), grow = 1 - Math.min(1, Math.max(0, row.left - since()) / 5);
        for (var j = 0; j < 6; j++) {
          var u = (time * 0.35 + j / 6) % 1;
          r.pushRaw('sph', w0[0] + wind[0] * u * 14, w0[1] + 2 + u * 24 * (0.4 + grow), w0[2] + wind[1] * u * 14, 0, 0, 0,
                    3 + u * 7, 3 + u * 6, 3 + u * 7, [0.42, 0.38, 0.34], 0.55 * (1 - u) * (0.3 + grow), 0, 0, 0, null);
        }
        flame(r, w0[0], w0[1], w0[2], 1.5 + grow * 3, 2.2, time, 3, false);
        r.pushRaw('cyl', w0[0], w0[1] + 0.2, w0[2], 0, 0, 0, z.half * 2, 0.06, z.half * 2, [1, 0.45, 0.1],
                  0.12 + 0.12 * Math.sin(time * 6), 0, 2, 0.5, null);
        return;
      }
      if (row.s !== 'burn') return;
      var far = eye ? flat(eye, across(z, sAt(row, clamp(f, 0, run)), 0)) : 0;
      // the front: a wall of flame across the whole zone
      if (f >= 0 && f <= run + 2) {
        var sF = sAt(row, f);
        for (var w = -z.half + 1; w <= z.half - 1; w += 2.4) {
          var pf = across(z, sF, w);
          flame(r, pf[0], pf[1], pf[2], 7 + 3 * h1(w * 1.7 + i), 3.2, time, w + i * 3, true);
        }
        var pc = across(z, sF, 0);
        r.pushRaw('sph', pc[0], pc[1] + 4, pc[2], 0, 0, 0, z.half * 2.6, 12, z.half * 2.6, [1, 0.5, 0.12],
                  0.16 + 0.05 * Math.sin(time * 9), 0, 2, 1, null);
        // embers lifting off it on the wind
        for (var e = 0; e < (far > 200 ? 4 : 14); e++) {
          var ue = (time * 0.6 + e * 0.13) % 1, we = (h1(e * 4.7) - 0.5) * z.half * 2;
          var pe = across(z, sF - row.dir * ue * 6, we);
          r.pushRaw('box', pe[0] + wind[0] * ue * 18, pe[1] + 3 + ue * 22, pe[2] + wind[1] * ue * 18, 0, ue * 9, ue * 7,
                    0.3, 0.3, 0.3, [1, 0.62, 0.2], 0.95 * (1 - ue), 0, 2, 1, null);
        }
      }
      // the scrub burning behind it, thick near the front and dying away
      var tail = Math.max(0, f - BURN * SPEED), head = Math.min(f - 2, run);
      var step = far > 260 ? 8 : 3.2;
      for (var ub2 = head; ub2 >= tail; ub2 -= step) {
        var age = (f - ub2) / (BURN * SPEED);
        var n = age < 0.3 ? 4 : (age < 0.6 ? 3 : 2);
        for (var c = 0; c < n; c++) {
          var seed = Math.floor(ub2 / step) * 5 + c + i * 101;
          if (h1(seed) < age * 0.8) continue;
          var pb = across(z, sAt(row, ub2), (h1(seed * 1.3) - 0.5) * z.half * 1.9);
          flame(r, pb[0], pb[1], pb[2], (1 - age) * (5.5 + 2 * h1(seed * 2.1)) + 0.8, 2.2 - age, time, seed, age < 0.2);
        }
      }
      // the smoke: a few thick columns over the fire, brown and lit
      // from below where they leave it, grey and thinning as they lean
      // away on the wind
      for (var sm = 0; sm < 4; sm++) {
        var us = Math.min(f, run) - sm * 24 - 4;
        if (us < tail || us < 0) continue;
        var ps = across(z, sAt(row, us), (h1(sm * 2.3) - 0.5) * z.half * 0.8);
        for (var pz = 0; pz < 8; pz++) {
          var uu = (time * 0.12 + pz / 8 + sm * 0.29) % 1;
          var g = 0.28 + 0.3 * uu;
          var lift = 5 + uu * 60, drift = uu * uu * 70;
          var wob = Math.sin(time * 0.7 + pz * 1.9 + sm) * (2 + uu * 6);
          var size = 7 + uu * 22;
          r.pushRaw('sph', ps[0] + wind[0] * drift + wob, ps[1] + lift, ps[2] + wind[1] * drift - wob * 0.5, 0, pz, 0,
                    size, size * 0.8, size, uu < 0.12 ? [0.55, 0.32, 0.18] : [g, g * 0.95, g * 0.92],
                    (0.42 - uu * 0.3) * (sm === 0 ? 1 : 0.75), 0, 0, 0, null);
        }
      }
      // the crackle, the roar, when you are close to it
      var me = ctx.client.local.pos, dist = flat(me, across(z, sAt(row, clamp(f, 0, run)), 0));
      if (dist < 140 && time - crackAt > 0.55) {
        crackAt = time;
        ctx.client.audio.play('rr_rc_crackle', { volume: Math.max(0.15, 1 - dist / 140) });
      }
      if (dist < 70 && time - roarAt > 1.7) {
        roarAt = time;
        ctx.client.audio.play('rr_rc_roar', { volume: Math.max(0.2, 1 - dist / 70) });
      }
    }

    function drawWet(r, z, i, time) {
      var row = rows[i], f = front(i);
      Object.keys(z.cross).forEach(function (lane) {
        var left = wet(z, lane);
        if (left <= 0) return;
        var c = z.cross[lane], a = z.band.at(c.s), k = Math.min(1, left / 6);
        r.pushRaw('box', a[0], a[3] + 0.14, a[1], 0, a[2], 0, z.half * 2 + 2, 0.06, z.half * 2, [0.16, 0.2, 0.26],
                  0.55 * k, 0, 0, 0, null);
        for (var p = 0; p < 5; p++) {
          var q = across(z, c.s + (h1(p * 3.3 + i) - 0.5) * z.half * 1.6, (h1(p * 5.1) - 0.5) * z.half * 1.6);
          r.pushRaw('cyl', q[0], q[1] + 0.2, q[2], 0, 0, 0, 2.4 + p % 2, 0.04, 1.8, [0.5, 0.7, 0.9],
                    0.35 * k + 0.1 * Math.sin(time * 2 + p), 0, 3, 0.2, null);
        }
        // steam where the fire meets the wet ground
        if (row.s === 'burn') {
          var u = row.dir > 0 ? c.s - row.s0 : row.s0 - c.s;
          if (Math.abs(u - f) < z.half + 8 || (f > u && f - u < BURN * SPEED)) {
            for (var st = 0; st < 6; st++) {
              var us = (time * 0.4 + st / 6) % 1;
              var q2 = across(z, c.s + (h1(st * 7.7) - 0.5) * z.half * 2, (h1(st * 2.9) - 0.5) * z.half * 2);
              r.pushRaw('sph', q2[0] + wind[0] * us * 10, q2[1] + 1 + us * 16, q2[2] + wind[1] * us * 10, 0, 0, 0,
                        2 + us * 6, 2 + us * 5, 2 + us * 6, [0.94, 0.95, 0.96], 0.5 * (1 - us), 0, 0, 0, null);
            }
          }
        }
      });
    }

    function drawTorch(r, t, time) {
      // the drip torch hanging from its post's arm: a red can, its spout,
      // its loop of wick lit when it has just lit a backburn
      var x = t.p[0] + 0.2, y = t.p[1] - 0.5, z = t.p[2];
      r.pushRaw('cyl', x, y + 4.2, z, 0, 0, 0, 0.12, 0.8, 0.12, [0.3, 0.3, 0.3], 1, 0, 1, 0, null);
      r.pushRaw('cyl', x, y + 3.2, z, 0, 0, 0, 1.0, 1.4, 1.0, [0.82, 0.14, 0.1], 1, 0, 1, 0, null);
      r.pushRaw('cyl', x + 0.5, y + 2.8, z, 0, 0, 0.9, 0.18, 1.2, 0.18, [0.4, 0.4, 0.4], 1, 0, 1, 0, null);
      if (time - t.litAt < 4) flame(r, x + 1.0, y + 2.2, z, 1.2, 0.6, time, 7, true);
    }

    function draw(renderer, time, dt) {
      var p = ctx.client.local.pos, eye = ctx.eye ? ctx.eye() : p, mine = ctx.myLane();
      zones.forEach(function (z, i) {
        drawZone(renderer, z, i, time, dt, eye);
        drawWet(renderer, z, i, time);
      });
      tanks.forEach(function (tk) {
        var z = zones[tk.zone];
        if (!z || flat(p, tk.p) > 70) return;
        var own = tk.lane === mine;
        if (own && wet(z, tk.lane) <= 0) {
          var k = 0.5 + 0.5 * Math.sin(time * 4);
          var hot = rows[tk.zone] && rows[tk.zone].s !== 'idle';
          renderer.pushRaw('cyl', tk.p[0], tk.p[1] - 0.36, tk.p[2], 0, 0, 0, TANK_R * 2, 0.06, TANK_R * 2,
                           hot ? [1, 0.5, 0.2] : [0.4, 0.8, 1], 0.16 + 0.14 * k, 0, 2, 0.5, null);
          if (hot) {
            var bob = Math.sin(time * 3) * 0.6;
            renderer.pushRaw('cone', tk.p[0], tk.p[1] + 13 + bob, tk.p[2], Math.PI, 0, 0, 1.6, 1.8, 1.6, [0.4, 0.8, 1],
                             0.85, 0, 2, 0.8, null);
          }
        }
      });
      torches.forEach(function (t) {
        if (flat(p, t.p) > 160) return;
        drawTorch(renderer, t, time);
        var z = zones[t.zone];
        if (z && quiet() && restLeft(t.zone) <= 0 && flat(p, t.p) < 70) {
          var k = 0.5 + 0.5 * Math.sin(time * 4 + 1);
          renderer.pushRaw('cyl', t.p[0], t.p[1] - 0.36, t.p[2], 0, 0, 0, TORCH_R * 2, 0.06, TORCH_R * 2,
                           [1, 0.6, 0.2], 0.14 + 0.12 * k, 0, 2, 0.5, null);
        }
      });
      // the hoses, throwing their arcs at the crossing
      sprays = sprays.filter(function (s) {
        s.t += dt;
        if (s.t > 2.6) return false;
        var a = s.from, b = s.to;
        for (var d = 0; d < 16; d++) {
          var u = ((d / 16) + s.t * 1.6) % 1;
          var x = a[0] + (b[0] - a[0]) * u, z = a[2] + (b[2] - a[2]) * u;
          var y = a[1] + (b[1] - a[1]) * u + Math.sin(u * Math.PI) * 7;
          renderer.pushRaw('box', x, y, z, 0, u * 3, 0, 0.45, 0.45, 0.45, [0.6, 0.82, 1], 0.8, 0, 3, 0.3, null);
        }
        renderer.pushRaw('sph', b[0], b[1] + 1, b[2], 0, 0, 0, 7, 2.4, 7, [0.85, 0.92, 1], 0.4 * (1 - s.t / 2.6), 0, 0, 0, null);
        return true;
      });
    }

    function here(p) {
      var mine = ctx.myLane();
      for (var i = 0; i < tanks.length; i++) {
        var tk = tanks[i], z = zones[tk.zone];
        if (!z || flat(p, tk.p) > TANK_R || Math.abs(p[1] - tk.p[1]) > 4) continue;
        if (tk.lane !== mine) return { k: 'x', text: "Their firebreak tank (" + ctx.esc(z.name) + ')' };
        var left = wet(z, tk.lane);
        if (left > 0) return { k: 'x', text: 'Your firebreak at ' + ctx.esc(z.name) + ' is wet (' + Math.ceil(left) + 's)' };
        return { k: 'drench', text: 'Hold <b>E</b> to drench your firebreak at ' + ctx.esc(z.name) };
      }
      for (var j = 0; j < torches.length; j++) {
        var t = torches[j], zt = zones[t.zone];
        if (!zt || flat(p, t.p) > TORCH_R || Math.abs(p[1] - t.p[1]) > 4) continue;
        if (!quiet()) return { k: 'x', text: 'A fire is already burning' };
        var rest = restLeft(t.zone);
        if (rest > 0) return { k: 'x', text: ctx.esc(zt.name) + ' burnt out a moment ago (' + Math.ceil(rest) + 's)' };
        return { k: 'backburn', text: 'Hold <b>E</b> to light a backburn: the fire runs from here across ' + ctx.esc(zt.name) };
      }
      return null;
    }

    function hud() {
      var parts = [];
      zones.forEach(function (z, i) {
        var r = rows[i];
        if (!r || r.s === 'idle') return;
        if (r.s === 'warn') parts.push('<b>FIRE</b> catching in ' + ctx.esc(z.name) + ' (' + Math.ceil(Math.max(0, r.left - since())) + 's)');
        else parts.push('<b>FIRE</b> running through ' + ctx.esc(z.name));
      });
      var mine = ctx.myLane(), wets = [];
      zones.forEach(function (z) { if (wet(z, mine) > 0) wets.push(ctx.esc(z.name.replace(/^the /, ''))); });
      if (wets.length) parts.push('our firebreak wet at ' + wets.join(', '));
      if (!parts.length) parts.push('the scrub is dry' + (next > 0 ? ' -- a fire due in ' + Math.ceil(Math.max(0, next - since())) + 's' : ''));
      return parts.join(' &bull; ');
    }

    function message(msg) {
      var me = ctx.client.myTeam, mine = ctx.myLane(), q = ctx.client.local.pos;
      if (msg.k === 'fire') {
        var z = zones[msg.zone], r = rows[msg.zone];
        if (!z || !r) return true;
        if (msg.state === 'warn') {
          rows[msg.zone] = { s: 'warn', dir: msg.dir || 1, s0: msg.s0 || 0, left: msg['in'] || 5, front: 0, rest: 0 };
          stAt = now();
          if (msg.by) {
            var ours = msg.team === me;
            torches.forEach(function (t) { if (t.zone === msg.zone && Math.abs(t.s - (msg.s0 || 0)) < 4) t.litAt = performance.now() / 1000; });
            ctx.say('fire', ours ? 'BACKBURN LIT' : 'THEY LIT A BACKBURN', ours ? 'go' : 'bad', 'rr_rc_siren',
                    ctx.esc(msg.by) + ' put the drip torch to ' + ctx.esc(z.name));
          } else {
            ctx.say('fire', 'BUSHFIRE IN ' + z.name.replace(/^the /, '').toUpperCase(), 'bad', 'rr_rc_siren',
                    'A fire front is coming across the lines -- drench your firebreak');
          }
          return true;
        }
        if (msg.state === 'burn') {
          rows[msg.zone] = { s: 'burn', dir: msg.dir || r.dir, s0: msg.s0 === undefined ? r.s0 : msg.s0, left: 0, front: 0, rest: 0 };
          stAt = now();
          var at = across(z, rows[msg.zone].s0, 0);
          if (flat(q, at) < 220) ctx.client.audio.play('rr_rc_whoosh', { volume: Math.max(0.25, 1 - flat(q, at) / 220) });
          return true;
        }
        if (msg.state === 'out') {
          z.outAt = now();
          rows[msg.zone] = { s: 'idle', dir: r.dir, s0: r.s0, left: 0, front: 0, rest: REST };
          stAt = now();
          return true;
        }
        return true;
      }
      if (msg.k === 'drench') {
        var zd = zones[msg.zone];
        if (!zd) return true;
        zd.wetUntil[msg.lane] = now() + 30;
        var tk = tanks.filter(function (t) { return t.zone === msg.zone && t.lane === msg.lane; })[0];
        var c = zd.cross[msg.lane];
        if (tk && c) {
          sprays.push({ from: [tk.p[0], tk.p[1] + 2.5, tk.p[2]], to: c.p, t: 0 });
          if (flat(q, tk.p) < 90) ctx.client.audio.play('rr_rc_hose', { volume: 0.7 });
        }
        if (msg.team === me) {
          ctx.say('drench', msg.out ? 'FIRE OUT AT OUR FIREBREAK' : 'FIREBREAK DRENCHED', 'go', null,
                  ctx.esc(msg.by || '') + ' hosed down ' + ctx.esc(zd.name));
        }
        return true;
      }
      if (msg.k === 'firebreak') {
        var zf = zones[msg.zone];
        if (zf) ctx.say('firebreak', msg.lane === mine ? 'THE FIREBREAK HELD' : 'THEIR FIREBREAK HELD',
                        msg.lane === mine ? 'go' : 'bad', null, 'The fire front died on the wet ground at ' + ctx.esc(zf.name));
        return true;
      }
      return false;
    }

    return {
      load: load, apply: apply, draw: draw, here: here, hud: hud, message: message,
      held: function (reason) { return reason === 'fire' ? 'BUSHFIRE AHEAD' : ''; },
      labels: { drench: 'Drenching the firebreak', backburn: 'Lighting the backburn' },
      carryName: function (kind) { return kind; }
    };
  };

  // ============================================================= rigs
  var Rigs = global.Rigs;
  if (Rigs) {
    var frame = Rigs.frame, child = Rigs.child, hash = Rigs.hash;

    function players(ctx) { return ctx.players ? ctx.players() : []; }
    function nearest(ctx, at) {
      var best = null, bd = 1e9;
      players(ctx).forEach(function (pl) {
        var d = Math.hypot(pl.pos[0] - at[0], pl.pos[2] - at[2]);
        if (d < bd) { bd = d; best = pl; }
      });
      return { p: best, d: bd };
    }
    function fireState(ctx) {
      var tw = ctx.twist ? ctx.twist() : null;
      return (tw && tw.fire) || [];
    }

    /* Somebody in the pen's frame: one of the map's mannequins
       (static/js/game/mannequin.js), in whatever hat and kit ``o`` says and
       doing whatever its pose says.  Without that module there is nobody to
       draw, rather than somebody drawn wrong. */
    function person(pen, f, o) {
      var M = global.Mannequin;
      return M && o ? M.draw(pen, f, o) : null;
    }
    function wrap(a) {
      while (a > Math.PI) a -= TAU;
      while (a < -Math.PI) a += TAU;
      return a;
    }
    function smooth(k) { k = clamp(k, 0, 1); return k * k * (3 - 2 * k); }
    /* An angle partway from a to b, the short way round. */
    function towards(a, b, k) { return a + wrap(b - a) * k; }
    /* Ease a turn toward ``want`` at ``rate`` a second (frame-rate free). */
    function ease(v, want, rate, dt) { return v + (want - v) * (1 - Math.exp(-rate * dt)); }
    /* The yaw that faces from a to b. */
    function facing(a, b) { return Math.atan2(b[0] - a[0], b[2] - a[2]); }

    /* The regatta's course along the creek bed, and where its three boats
       are at a moment.  Each boat's distance run is its speed integrated
       over the clock -- never speed times the clock, which jumps the boat
       about as the speed changes -- so the race runs smoothly and is the
       same race on every screen.  A crew runs to the end of the course,
       wheels the boat round, and runs back; the crowd on the bank watches
       the same boats from the same function. */
    var TURN = 7;          // the run's worth of time a crew takes to wheel the boat
    var STRIDE = 5.15;     // the ground a crew covers in one stride cycle
    function course(path) {
      var total = 0, cum = [0];
      for (var i = 1; i < path.length; i++) {
        total += Math.hypot(path[i][0] - path[i - 1][0], path[i][2] - path[i - 1][2]);
        cum.push(total);
      }
      function at(d) {
        d = clamp(d, 0, total);
        var j = 0;
        while (j < cum.length - 2 && cum[j + 1] < d) j++;
        var p0 = path[j], p1 = path[j + 1] || p0, u = (d - cum[j]) / Math.max(0.001, cum[j + 1] - cum[j]);
        return [p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u, p0[2] + (p1[2] - p0[2]) * u,
                Math.atan2(p1[0] - p0[0], p1[2] - p0[2])];
      }
      return { total: total, at: at, mid: at(total / 2) };
    }
    function boatsAt(c, t) {
      var out = [], lap = 2 * c.total + 2 * TURN;
      for (var k = 0; k < 3; k++) {
        // speed 5.2 + 0.4k + 0.6 sin(0.3t + k), integrated
        var run = (5.2 + k * 0.4) * t - 2 * Math.cos(t * 0.3 + k) + k * 9;
        var u = ((run % lap) + lap) % lap, q, heading;
        if (u < c.total) {
          q = c.at(u); heading = q[3];
        } else if (u < c.total + TURN) {
          q = c.at(c.total); heading = q[3] + Math.PI * smooth((u - c.total) / TURN);
        } else if (u < 2 * c.total + TURN) {
          q = c.at(2 * c.total + TURN - u); heading = q[3] + Math.PI;
        } else {
          q = c.at(0); heading = q[3] + Math.PI + Math.PI * smooth((u - 2 * c.total - TURN) / TURN);
        }
        // three lanes across the bed, square to the course (the map runs
        // the course where a boat can be wheeled round in its own lane)
        var lane = (k - 1) * 4.0;
        out.push({ k: k, p: [q[0] + Math.cos(q[3]) * lane, q[1], q[2] - Math.sin(q[3]) * lane],
                   yaw: heading, run: run });
      }
      return out;
    }

    // ---- telegraph wire sagging between two insulators
    Rigs.register('redcentre_wires', function (spec) {
      var a = spec.p, b = spec.q || spec.p, sag = spec.sag === undefined ? 0.9 : spec.sag;
      function at(f) { return [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f - Math.sin(Math.PI * f) * sag, a[2] + (b[2] - a[2]) * f]; }
      return {
        radius: Math.hypot(b[0] - a[0], b[2] - a[2]) / 2 + 40, at: at(0.5),
        draw: function (pen) {
          var last = at(0);
          for (var i = 1; i <= 8; i++) { var pt = at(i / 8); pen.rod(last, pt, 0.08, '#2a2a2a'); last = pt; }
        }
      };
    });

    // ---- regatta bunting: pennants on a line
    Rigs.register('redcentre_bunting', function (spec) {
      var a = spec.p, b = spec.q || spec.p, sag = spec.sag || 1.4;
      var len = Math.hypot(b[0] - a[0], b[2] - a[2]), yaw = Math.atan2(b[0] - a[0], b[2] - a[2]);
      var n = Math.max(4, Math.floor(len / 1.6)), cols = ['#d8302a', '#f2c42a', '#2f6ad8', '#3aa84a', '#f4f4f0'];
      function at(f) { return [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f - Math.sin(Math.PI * f) * sag, a[2] + (b[2] - a[2]) * f]; }
      return {
        radius: len / 2 + 30, at: at(0.5),
        draw: function (pen, t) {
          var last = at(0);
          for (var i = 1; i <= n; i++) {
            var pt = at(i / n);
            pen.rod(last, pt, 0.06, '#e8e0d0');
            if (i < n) {
              var sway = Math.sin(t * 4 + i * 0.8 + (spec.seed || 0)) * 0.3;
              pen.part(child(frame(pt, yaw), [0, 0, 0], 0, 0, sway), 'wedge', [0, -0.6, 0], [0.08, 1.2, 1.1],
                       cols[(i + (spec.seed || 0)) % 5], { rx: Math.PI });
            }
            last = pt;
          }
        }
      };
    });

    // ---- the Hills Hoist: four arms on the mast, the washing on the
    // lines between them, turning slowly in the wind
    Rigs.register('redcentre_hoist', function (spec) {
      var spin = 0, p = spec.p;
      var cols = ['#f2f2ee', '#8ab8d8', '#e8a8b8', '#f2d27a', '#8ad0a0', '#f2f2ee', '#c8a8e8', '#e86a4a'];
      return {
        radius: 40,
        update: function (dt, t) { spin += dt * (0.35 + 0.25 * Math.sin(t * 0.21)); },
        draw: function (pen, t) {
          var f = frame([p[0], p[1], p[2]], spin);
          pen.part(f, 'cyl', [0, 3.2, 0], [0.3, 1.8, 0.3], '#9a9a9a', { m: 'metal' });
          for (var k = 0; k < 4; k++) {
            var arm = child(f, [0, 4.0, 0], 0, k * Math.PI / 2, 0);
            pen.part(arm, 'box', [0, -0.2, 2.6], [0.12, 0.12, 5.2], '#9a9a9a', { m: 'metal', rx: -0.08 });
          }
          for (var r = 1; r <= 3; r++) {
            var rr = r * 1.6;
            for (var k2 = 0; k2 < 4; k2++) {
              var side = child(f, [0, 3.95 - r * 0.08, 0], 0, k2 * Math.PI / 2, 0);
              pen.part(side, 'box', [rr * 0.5, 0, rr * 0.5], [0.04, 0.04, rr * 1.414], '#d8d8d8',
                       { ry: -Math.PI / 4 });
              if (r > 1) {
                var flap = Math.sin(t * 5 + k2 + r) * 0.25;
                var cloth = child(side, [rr * 0.5, 0, rr * 0.5], flap, -Math.PI / 4, 0);
                pen.part(cloth, 'box', [0, -0.75, 0], [0.06, 1.4, 1.6], cols[(k2 * 3 + r) % cols.length]);
              }
            }
          }
        }
      };
    });

    // ---- kangaroos: a mob grazing, hopping off when you come close
    function roo(pen, f, hop, t, seed, look) {
      var col = '#b0623e', pale = '#e2b48a';
      var body = child(f, [0, 2.2 + hop, 0], -0.55 + hop * 0.08, 0, 0);
      pen.part(body, 'box', [0, 0.9, 0.1], [1.4, 2.4, 1.5], col);
      pen.part(body, 'box', [0, 0.7, 0.62], [1.0, 1.8, 0.5], pale);
      var head = child(body, [0, 2.3, 0.3], 0.5 + Math.sin(t * 0.7 + seed) * 0.15, look, 0);
      pen.part(head, 'box', [0, 0.25, 0.2], [0.75, 0.8, 1.0], col);
      pen.part(head, 'box', [0, 0.05, 0.8], [0.5, 0.45, 0.5], '#8a4a30');
      for (var s = -1; s <= 1; s += 2) {
        pen.part(head, 'box', [s * 0.25, 0.95, -0.05], [0.18, 0.7, 0.32], col, { rz: s * 0.2 });
        pen.part(body, 'box', [s * 0.5, 1.2, 0.85], [0.22, 0.9, 0.22], col, { rx: -0.6 });
        var thigh = child(f, [s * 0.55, 1.5 + hop, -0.1], hop > 0.2 ? -0.5 : 0.4, 0, 0);
        pen.part(thigh, 'box', [0, -0.3, 0.3], [0.6, 1.1, 1.3], col);
        pen.part(thigh, 'box', [0, -1.1, 0.6 + (hop > 0.2 ? -0.4 : 0.2)], [0.4, 0.3, 1.6], '#7a4028');
      }
      var tail = child(f, [0, 1.4 + hop, -0.8], 0.9 - hop * 0.3, 0, 0);
      pen.part(tail, 'box', [0, 0, -1.3], [0.35, 0.35, 2.8], col, { rx: 0.25 });
    }
    function mob(spec, ctx, n, draw, flee, size) {
      var W = (spec.w || 50) / 2, D = (spec.d || 40) / 2, g = spec.ground, cx = spec.p[0], cz = spec.p[2];
      var list = [];
      for (var i = 0; i < n; i++) {
        var a = hash((spec.seed || 0) * 31 + i), b = hash((spec.seed || 0) * 17 + i * 7);
        list.push({ x: cx + (a - 0.5) * W, z: cz + (b - 0.5) * D, yaw: a * TAU, tx: cx, tz: cz, timer: b * 4, phase: 0,
                    speed: 0, seed: i, look: 0 });
      }
      return {
        radius: Math.max(W, D) + 40, at: [cx, spec.p[1], cz],
        update: function (dt, t) {
          var ps = players(ctx);
          list.forEach(function (m) {
            var scare = null, sd = flee;
            ps.forEach(function (pl) { var d = Math.hypot(pl.pos[0] - m.x, pl.pos[2] - m.z); if (d < sd) { sd = d; scare = pl; } });
            var want = 0;
            if (scare) {
              var ax = m.x - scare.pos[0], az = m.z - scare.pos[2], l = Math.hypot(ax, az) || 1;
              m.tx = m.x + ax / l * 20; m.tz = m.z + az / l * 20;
              want = size.run;
              m.timer = 2;
            } else {
              m.timer -= dt;
              if (m.timer <= 0) {
                var r1 = hash(t * 0.37 + m.seed * 9.1), r2 = hash(t * 0.53 + m.seed * 3.7);
                if (r1 < 0.45) { m.tx = m.x; m.tz = m.z; m.timer = 3 + r2 * 5; }
                else { m.tx = cx + (r1 - 0.5) * 2 * W * 0.9; m.tz = cz + (r2 - 0.5) * 2 * D * 0.9; m.timer = 4 + r2 * 4; }
              }
              want = Math.hypot(m.tx - m.x, m.tz - m.z) > 2 ? size.walk : 0;
            }
            m.tx = clamp(m.tx, cx - W, cx + W); m.tz = clamp(m.tz, cz - D, cz + D);
            m.speed += (want - m.speed) * Math.min(1, dt * 3);
            var dx = m.tx - m.x, dz = m.tz - m.z, dl = Math.hypot(dx, dz);
            if (dl > 0.5 && m.speed > 0.2) {
              var yaw = Math.atan2(dx, dz), dy = yaw - m.yaw;
              while (dy > Math.PI) dy -= TAU;
              while (dy < -Math.PI) dy += TAU;
              m.yaw += dy * Math.min(1, dt * 4);
              var step = Math.min(dl, m.speed * dt);
              m.x += Math.sin(m.yaw) * step; m.z += Math.cos(m.yaw) * step;
              m.phase += step * size.stride;
            } else {
              m.phase = 0;
            }
            var near = nearest(ctx, [m.x, 0, m.z]);
            m.look = near.d < 40 && near.p ? clamp(Math.atan2(near.p.pos[0] - m.x, near.p.pos[2] - m.z) - m.yaw, -0.9, 0.9) * 0.6 : 0;
          });
        },
        draw: function (pen, t) {
          list.forEach(function (m) {
            var y = groundAt(g, m.x, m.z, spec.p[1]);
            draw(pen, frame([m.x, y, m.z], m.yaw, size.s), m, t);
          });
        }
      };
    }
    Rigs.register('redcentre_roos', function (spec, ctx) {
      return mob(spec, ctx, spec.n || 3, function (pen, f, m, t) {
        var hop = m.speed > 0.5 ? Math.abs(Math.sin(m.phase)) * 1.8 : 0;
        roo(pen, f, hop, t, m.seed, m.look);
      }, 20, { walk: 5, run: 15, stride: 0.55, s: 1.0 });
    });

    // ---- station cattle in the yards and at the dam: plain beef cattle,
    // not the longhorns of the trail
    Rigs.register('redcentre_cattle', function (spec, ctx) {
      var W = (spec.w || 16) / 2, D = (spec.d || 16) / 2;
      if (!global.Fauna || !global.Fauna.Herd) return { radius: 1, draw: function () {} };
      return global.Fauna.Herd(spec, ctx, {
        kind: 'cow', n: spec.n || 3, seed: spec.seed || 0,
        area: [spec.p[0] - W, spec.p[0] + W, spec.p[2] - D, spec.p[2] + D], margin: 2.4, spread: Math.min(W, D)
      });
    });

    // ---- emus: big shaggy birds strutting, sprinting off
    Rigs.register('redcentre_emus', function (spec, ctx) {
      return mob(spec, ctx, spec.n || 2, function (pen, f, m, t) {
        var stride = Math.sin(m.phase), moving = m.speed > 0.3;
        var body = child(f, [0, 4.0 + (moving ? Math.abs(stride) * 0.3 : 0), 0], 0.1, 0, 0);
        pen.part(body, 'box', [0, 0, 0], [1.8, 1.6, 2.6], '#4a3a2e');
        pen.part(body, 'box', [0, -0.5, -1.0], [1.6, 1.0, 1.0], '#3a2e24');
        var neck = child(body, [0, 0.6, 1.1], -0.2 + (moving ? 0.35 : Math.sin(t * 0.8 + m.seed) * 0.2), m.look, 0);
        pen.part(neck, 'box', [0, 1.3, 0], [0.4, 2.6, 0.4], '#6a7a8a');
        pen.part(neck, 'box', [0, 2.7, 0.15], [0.55, 0.55, 0.8], '#3a3030');
        pen.part(neck, 'box', [0, 2.6, 0.7], [0.25, 0.2, 0.5], '#2a2420');
        for (var s = -1; s <= 1; s += 2) {
          var leg = child(f, [s * 0.45, 3.4, 0], moving ? stride * 0.7 * s : 0, 0, 0);
          pen.part(leg, 'box', [0, -1.1, 0], [0.32, 2.2, 0.32], '#7a6a5a');
          var shin = child(leg, [0, -2.2, 0], moving ? Math.max(0, -stride * s) * 0.9 : 0, 0, 0);
          pen.part(shin, 'box', [0, -0.6, 0], [0.26, 1.2, 0.26], '#7a6a5a');
          pen.part(shin, 'box', [0, -1.2, 0.3], [0.6, 0.16, 0.9], '#5a4a3a');
        }
      }, 16, { walk: 3.4, run: 17, stride: 0.42, s: 1.0 });
    });

    // ---- galahs: a pink and grey flock wheeling and screeching
    function bird(pen, f, flap, back, front, span) {
      pen.part(f, 'box', [0, 0, 0], [0.45, 0.4, 1.0], back);
      pen.part(f, 'box', [0, -0.05, 0.25], [0.42, 0.34, 0.55], front);
      pen.part(f, 'box', [0, 0.12, 0.62], [0.36, 0.36, 0.36], front);
      for (var s = -1; s <= 1; s += 2) {
        var w = child(f, [s * 0.2, 0.1, 0], 0, 0, s * flap);
        pen.part(w, 'box', [s * span / 2, 0, -0.05], [span, 0.06, 0.6], back);
      }
      pen.part(f, 'box', [0, 0.02, -0.75], [0.3, 0.06, 0.6], back);
    }
    Rigs.register('redcentre_galahs', function (spec, ctx) {
      var n = spec.n || 9, R = spec.r || 24, said = -10;
      return {
        radius: R + 120,
        draw: function (pen, t) {
          var c = spec.p, seed = spec.seed || 0;
          for (var i = 0; i < n; i++) {
            var a = t * 0.35 + i * 0.45 + seed, rr = R + Math.sin(t * 0.2 + i) * 5;
            var x = c[0] + Math.cos(a) * rr + Math.sin(t * 0.13 + seed) * 20, z = c[2] + Math.sin(a) * rr * 0.7;
            var y = c[1] + Math.sin(t * 0.5 + i * 0.7) * 4 + Math.sin(t * 0.09 + seed) * 8;
            var yaw = Math.atan2(-Math.sin(a), Math.cos(a) * 0.7);
            bird(pen, frame([x, y, z], yaw + Math.PI, 1.2), Math.sin(t * 11 + i) * 0.7, '#9aa0a8', '#f08aa8', 1.3);
          }
          if (t - said > 9 && pen.eye && Math.hypot(pen.eye[0] - c[0], pen.eye[2] - c[2]) < 70 && hash(Math.floor(t / 9) + seed) < 0.6) {
            said = t;
            if (ctx.sound) ctx.sound('rr_rc_galah', c, 0.7);
          }
        }
      };
    });

    // ---- budgerigars: a green cloud swirling over the water
    Rigs.register('redcentre_budgies', function (spec) {
      var n = spec.n || 18, R = spec.r || 10;
      return {
        radius: R + 60,
        draw: function (pen, t) {
          var c = spec.p, seed = spec.seed || 0;
          var gx = Math.sin(t * 0.4 + seed) * R * 0.6, gz = Math.cos(t * 0.31 + seed) * R * 0.6;
          for (var i = 0; i < n; i++) {
            var a = t * 2.2 + i * 2.39, b = t * 1.7 + i * 1.13;
            var x = c[0] + gx + Math.cos(a) * R * 0.5, z = c[2] + gz + Math.sin(b) * R * 0.5;
            var y = c[1] + Math.sin(a * 0.7 + i) * 2.4;
            var f = frame([x, y, z], a + Math.PI / 2, 0.5);
            pen.part(f, 'box', [0, 0, 0], [0.4, 0.35, 0.8], i % 5 ? '#6ac83a' : '#e8d84a');
            var fl = Math.sin(t * 24 + i) * 0.8;
            pen.part(child(f, [0.18, 0.1, 0], 0, 0, fl), 'box', [0.45, 0, 0], [0.9, 0.05, 0.4], '#5ab02a');
            pen.part(child(f, [-0.18, 0.1, 0], 0, 0, -fl), 'box', [-0.45, 0, 0], [0.9, 0.05, 0.4], '#5ab02a');
          }
        }
      };
    });

    // ---- wedge-tailed eagles riding the thermals
    Rigs.register('redcentre_eagles', function (spec) {
      var n = spec.n || 2, R = spec.r || 60;
      return {
        radius: R + 200,
        draw: function (pen, t) {
          var c = spec.p, seed = spec.seed || 0;
          for (var i = 0; i < n; i++) {
            var a = t * 0.12 + i * Math.PI + seed;
            var x = c[0] + Math.cos(a) * R, z = c[2] + Math.sin(a) * R, y = c[1] + i * 9 + Math.sin(t * 0.3 + i) * 3;
            var f = frame([x, y, z], -a, 1.0);
            var bank = child(f, [0, 0, 0], 0, 0, -0.3);
            pen.part(bank, 'box', [0, 0, 0], [1.0, 0.8, 2.4], '#3a2a20');
            pen.part(bank, 'box', [0, 0.1, 1.4], [0.6, 0.6, 0.7], '#5a4030');
            pen.part(bank, 'box', [0, -0.05, 1.85], [0.3, 0.25, 0.4], '#d8b84a');
            var flap = Math.sin(t * 2 + i) > 0.92 ? Math.sin(t * 14) * 0.4 : 0.06;
            for (var s = -1; s <= 1; s += 2) {
              var w = child(bank, [s * 0.4, 0.2, 0], 0, 0, s * flap);
              pen.part(w, 'box', [s * 3.0, 0, 0], [6.0, 0.12, 1.6], '#2e2018');
              pen.part(w, 'box', [s * 6.2, 0, -0.2], [0.8, 0.08, 1.0], '#241810');
            }
            pen.part(bank, 'wedge', [0, 0, -1.9], [1.6, 0.1, 1.6], '#2e2018', { rx: Math.PI / 2 });
          }
        }
      };
    });

    // ---- willy-willies: dust devils wandering the plain
    Rigs.register('redcentre_willy', function (spec, ctx) {
      var W = (spec.w || 90) / 2, D = (spec.d || 70) / 2, g = spec.ground, seed = spec.seed || 0, heard = -10;
      return {
        radius: Math.max(W, D) + 60, at: spec.p,
        draw: function (pen, t) {
          var life = (t * 0.03 + hash(seed)) % 1, k = Math.sin(life * Math.PI);
          if (k < 0.15) return;
          var x = spec.p[0] + Math.sin(t * 0.07 + seed * 2.1) * W, z = spec.p[2] + Math.sin(t * 0.053 + seed) * D;
          var y = groundAt(g, x, z, spec.p[1]);
          var H = 26 * k;
          for (var i = 0; i < 9; i++) {
            var u = i / 8, r = 1.2 + u * u * 9 * k;
            var sway = Math.sin(t * 1.3 + u * 3) * u * 3;
            pen.part(frame([x + sway, y + u * H, z + Math.cos(t * 1.1 + u * 2) * u * 2], t * 6 + i), 'cyl', [0, 0, 0],
                     [r * 2, H / 8 + 0.6, r * 2], '#d89a64', { a: 0.16 * k * (1 - u * 0.5) });
          }
          for (var d = 0; d < 14; d++) {
            var a = t * 5 + d * 2.4, uu = ((t * 0.5 + d / 14) % 1), rr = 1 + uu * 8 * k;
            pen.part(frame([x + Math.cos(a) * rr, y + uu * H, z + Math.sin(a) * rr], a), 'box', [0, 0, 0], [0.3, 0.3, 0.3],
                     d % 3 ? '#8a5a3a' : '#c8b04a');
          }
          if (t - heard > 4 && pen.eye && Math.hypot(pen.eye[0] - x, pen.eye[2] - z) < 40) {
            heard = t;
            if (ctx.sound) ctx.sound('rr_rc_roar', [x, y, z], 0.25 * k);
          }
        }
      };
    });

    // ---- a dry storm over the ranges, lightning and no rain
    Rigs.register('redcentre_lightning', function (spec, ctx) {
      var bolt = null, until = 0, nextAt = 3, cloud = [];
      for (var i = 0; i < 9; i++) cloud.push([(hash(i) - 0.5) * 260, hash(i * 3) * 40, (hash(i * 7) - 0.5) * 120, 60 + hash(i * 5) * 80]);
      return {
        radius: 4000, at: spec.p,
        draw: function (pen, t) {
          var c = spec.p;
          cloud.forEach(function (q, j) {
            pen.part(frame([c[0] + q[0] + Math.sin(t * 0.02 + j) * 10, c[1] + 80 + q[1], c[2] + q[2]], 0), 'sph', [0, 0, 0],
                     [q[3] * 1.6, q[3] * 0.42, q[3]], '#6a5262', { a: 0.55 });
          });
          if (t > nextAt) {
            var gx = c[0] + (hash(t) - 0.5) * 240, gz = c[2] + (hash(t * 3) - 0.5) * 80;
            bolt = [];
            var y = c[1] + 70, x = gx, z = gz;
            while (y > 0) { var nx = x + (hash(y + t) - 0.5) * 30, ny = y - 18 - hash(y * 2 + t) * 10, nz = z + (hash(y * 3) - 0.5) * 20; bolt.push([[x, y, z], [nx, Math.max(0, ny), nz]]); x = nx; y = ny; z = nz; }
            until = t + 0.25;
            nextAt = t + 6 + hash(Math.floor(t)) * 9;
            if (ctx.sound && pen.eye) {
              var dist = Math.hypot(pen.eye[0] - gx, pen.eye[2] - gz);
              setTimeout(function () { ctx.sound('rr_thunder', [gx, 0, gz], 0.5); }, Math.min(4000, dist * 3));
            }
          }
          if (bolt && t < until) {
            var lit = (until - t) / 0.25;
            bolt.forEach(function (sg) { pen.rod(sg[0], sg[1], 2.2, '#f0e8ff', { m: 'neon', a: lit }, 'box'); });
            pen.part(frame([c[0], c[1] + 60, c[2]], 0), 'sph', [0, 0, 0], [420, 160, 200], '#c8b0ff', { m: 'neon', a: 0.18 * lit });
          }
        }
      };
    });

    // ---- an aeroplane in blocks: fuselage, wings, engines, tail
    function plane(pen, f, t, o) {
      pen.part(f, 'box', [0, 0, 0], [2.2, 2.2, 12], o.body);
      pen.part(f, 'box', [0, -0.3, 0], [2.24, 0.5, 12.04], o.stripe);
      pen.part(f, 'box', [0, -0.1, 6.6], [1.8, 1.8, 1.4], o.body);
      pen.part(f, 'box', [0, 0.6, 5.2], [1.9, 0.7, 1.2], '#2a3a4a');
      pen.part(f, 'box', [0, 0.5, 0.6], [17, 0.35, 2.6], o.body);
      pen.part(f, 'box', [8.3, 0.5, 0.6], [1.0, 0.36, 2.6], o.stripe);
      pen.part(f, 'box', [-8.3, 0.5, 0.6], [1.0, 0.36, 2.6], o.stripe);
      for (var s = -1; s <= 1; s += 2) {
        pen.part(f, 'box', [s * 3.6, 0.1, 1.6], [1.2, 1.2, 3.2], o.body);
        var prop = child(f, [s * 3.6, 0.1, 3.3], 0, 0, t * (o.spin || 40) * s);
        pen.part(prop, 'box', [0, 0, 0], [3.4, 0.25, 0.12], '#2a2a2a');
        if (o.wheels) pen.part(f, 'box', [s * 3.6, -1.1, 1.4], [0.5, 1.0, 0.8], '#2a2a2a');
      }
      pen.part(f, 'box', [0, 1.6, -5.4], [0.3, 2.8, 2.2], o.body);
      pen.part(f, 'box', [0, 2.6, -5.6], [0.32, 0.8, 1.8], o.stripe);
      pen.part(f, 'box', [0, 0.4, -5.6], [6.4, 0.25, 1.6], o.body);
      if (o.tank) pen.part(f, 'box', [0, -1.4, 0.4], [1.6, 0.8, 5.0], o.tank);
    }

    // ---- the water bomber: patrols high, then works whatever is burning
    Rigs.register('redcentre_bomber', function (spec, ctx) {
      var bands = spec.bands || [], pos = [spec.p[0], spec.p[1] + 40, spec.p[2]], yaw = 0, pitch = 0, bank = 0;
      var mode = 'patrol', path = null, idx = 0, angle = 0, drops = [], heard = -10, climbUntil = 0;
      return {
        radius: 5000, at: spec.p,
        update: function (dt, t) {
          var fire = fireState(ctx), burning = -1;
          fire.forEach(function (r, i) { if (r.s === 'burn' && burning < 0) burning = i; });
          var target;
          if (mode === 'patrol') {
            angle += dt * 0.07;
            target = [spec.p[0] + Math.cos(angle) * 320, spec.p[1] + 50, spec.p[2] + Math.sin(angle) * 200];
            if (burning >= 0 && bands[burning]) {
              mode = 'run'; path = bands[burning].slice();
              if (fire[burning].dir < 0) path.reverse();
              idx = 0;
            }
          } else if (mode === 'run') {
            if (!path || idx >= path.length) { mode = 'climb'; climbUntil = t + 9; }
            else {
              var pt = path[idx];
              target = [pt[0], pt[1] + 26, pt[2]];
              if (Math.hypot(pt[0] - pos[0], pt[2] - pos[2]) < 16) idx += 1;
              if (idx > 0 && Math.hypot(pt[0] - pos[0], pt[2] - pos[2]) < 40) {
                for (var d = 0; d < 3; d++) drops.push({ x: pos[0] + (hash(t + d) - 0.5) * 3, y: pos[1] - 1.5, z: pos[2] + (hash(t * 2 + d) - 0.5) * 3, vy: -4, t: 0 });
              }
            }
          }
          if (mode === 'climb') {
            target = [pos[0] + Math.sin(yaw) * 80 + Math.cos(yaw) * 60, spec.p[1] + 30, pos[2] + Math.cos(yaw) * 80 - Math.sin(yaw) * 60];
            if (t > climbUntil) mode = burning >= 0 ? 'patrol' : 'patrol';
          }
          if (!target) target = [pos[0], pos[1], pos[2]];
          var want = Math.atan2(target[0] - pos[0], target[2] - pos[2]), dy = want - yaw;
          while (dy > Math.PI) dy -= TAU;
          while (dy < -Math.PI) dy += TAU;
          var turn = clamp(dy, -0.8 * dt, 0.8 * dt);
          yaw += turn;
          bank += (clamp(dy, -0.9, 0.9) * 0.8 - bank) * Math.min(1, dt * 2);
          var speed = 44;
          pos[0] += Math.sin(yaw) * speed * dt; pos[2] += Math.cos(yaw) * speed * dt;
          var vy = clamp((target[1] - pos[1]) * 0.8, -12, 12);
          pos[1] += vy * dt;
          pitch = Math.atan2(vy, speed);
          drops = drops.filter(function (q) { q.t += dt; q.vy -= 18 * dt; q.y += q.vy * dt; return q.t < 2.4; });
          if (t - heard > 1.6 && ctx.viewer) {
            var v = ctx.viewer();
            if (v && v.eye && Math.hypot(v.eye[0] - pos[0], v.eye[1] - pos[1], v.eye[2] - pos[2]) < 160) {
              heard = t;
              ctx.sound('rr_rc_plane', pos, 0.6);
            }
          }
        },
        draw: function (pen, t) {
          var f = child(frame(pos, yaw, 1.15), [0, 0, 0], -pitch, 0, -bank);
          plane(pen, f, t, { body: '#f2c42a', stripe: '#c8302a', tank: '#d8d8d8', spin: 50 });
          drops.forEach(function (q) {
            pen.part(frame([q.x, q.y, q.z], q.t * 3), 'box', [0, 0, 0], [1.2 + q.t * 2, 1.2 + q.t * 2, 1.2 + q.t * 2], '#e85a6a',
                     { a: 0.7 * (1 - q.t / 2.4) });
          });
        }
      };
    });

    // ---- the Flying Doctor: parked, takes off down the strip, does a
    // circuit over the town and lands again
    Rigs.register('redcentre_plane', function (spec, ctx) {
      var L = spec.length || 190, c = spec.p, heard = -10;
      var K = [[-L / 2 + 12, 0, 0, 0], [-L / 2 + 12, 0, 0, 12], [L / 2 - 30, 0, 0, 21], [L / 2 + 70, 22, 0, 27],
               [L / 2 + 150, 55, 90, 35], [L / 2 + 80, 70, 260, 45], [0, 74, 330, 56], [-L / 2 - 140, 70, 260, 67],
               [-L / 2 - 240, 50, 110, 78], [-L / 2 - 200, 26, 0, 86], [-L / 2 - 50, 4, 0, 94], [-L / 2 + 14, 0, 0, 98],
               [0, 0, 0, 104], [12, 0, 4, 107], [0, 0, 6, 110], [-L / 2 + 22, 0, 5, 120], [-L / 2 + 12, 0, 0, 124]];
      var P = 124;
      function cat(a, b, cc, d, u) {
        return 0.5 * ((2 * b) + (-a + cc) * u + (2 * a - 5 * b + 4 * cc - d) * u * u + (-a + 3 * b - 3 * cc + d) * u * u * u);
      }
      function at(tt) {
        var tm = ((tt % P) + P) % P, i = 0;
        while (i < K.length - 2 && K[i + 1][3] <= tm) i++;
        var a = K[Math.max(0, i - 1)], b = K[i], cc = K[i + 1], d = K[Math.min(K.length - 1, i + 2)];
        var u = (tm - b[3]) / Math.max(0.001, cc[3] - b[3]);
        if (b[1] === 0 && cc[1] === 0) return [c[0] + b[0] + (cc[0] - b[0]) * u, c[1], c[2] + b[2] + (cc[2] - b[2]) * u];
        return [c[0] + cat(a[0], b[0], cc[0], d[0], u), c[1] + Math.max(0, cat(a[1], b[1], cc[1], d[1], u)),
                c[2] + cat(a[2], b[2], cc[2], d[2], u)];
      }
      return {
        radius: 5000, at: c,
        draw: function (pen, t) {
          var p = at(t), q = at(t + 0.25), dx = q[0] - p[0], dz = q[2] - p[2], dy = q[1] - p[1];
          var moving = Math.hypot(dx, dz) > 0.02;
          var yaw = moving ? Math.atan2(dx, dz) : Math.PI / 2, pitch = moving ? Math.atan2(dy, Math.hypot(dx, dz)) : 0;
          var r = at(t + 0.5), yaw2 = Math.atan2(r[0] - q[0], r[2] - q[2]), turn = yaw2 - yaw;
          while (turn > Math.PI) turn -= TAU;
          while (turn < -Math.PI) turn += TAU;
          var f = child(frame([p[0], p[1] + 1.6, p[2]], yaw, 1.0), [0, 0, 0], -pitch, 0, p[1] - c[1] > 2 ? -clamp(turn * 3, -0.7, 0.7) : 0);
          plane(pen, f, t, { body: '#f4f4f0', stripe: '#c8302a', wheels: p[1] - c[1] < 8, spin: moving ? 60 : 8 });
          if (t - heard > 1.6 && pen.eye && Math.hypot(pen.eye[0] - p[0], pen.eye[1] - p[1], pen.eye[2] - p[2]) < 170) {
            heard = t;
            if (ctx.sound) ctx.sound('rr_rc_plane', p, 0.5);
          }
        }
      };
    });

    // ---- the road train, and the level crossings it waits at
    /* Where the road train is at time t (z along the road from the map's
       middle): two passes a cycle, south down the east side of the road
       and north up the west, stopping five seconds short of each level
       crossing while its lights flash.  ``road`` is {half, oz, crossings}. */
    function truckState(t, road) {
      var half = road.half || 280, speed = 12, wait = 5, gap = 12, oz = road.oz || 0;
      var xs = (road.crossings || []).map(function (c) { return c[2] - oz; }).sort(function (a, b) { return a - b; });
      var T = 2 * half / speed + xs.length * wait, cycle = 2 * (T + gap), tm = ((t % cycle) + cycle) % cycle;
      var south = tm < T + gap, local = south ? tm : tm - (T + gap);
      if (local > T) return { off: true };
      var dir = south ? 1 : -1, order = south ? xs : xs.slice().reverse();
      var z = -dir * half, clock = 0;
      for (var i = 0; i <= order.length; i++) {
        var goal = i < order.length ? order[i] - dir * 18 : dir * half;
        var dt = Math.abs(goal - z) / speed;
        if (local <= clock + dt) return { z: z + dir * (local - clock) * speed, dir: dir, wait: -1, south: south };
        clock += dt; z = goal;
        if (i < order.length) {
          if (local <= clock + wait) return { z: z, dir: dir, wait: i, south: south, crossing: order[i] };
          clock += wait;
        }
      }
      return { z: z, dir: dir, wait: -1, south: south };
    }
    Rigs.register('redcentre_roadtrain', function (spec, ctx) {
      var x0 = spec.p[0], oz = spec.p[2], hornAt = -10, dust = [], groundList = spec.ground || [];
      var road = { half: spec.half, oz: oz, crossings: spec.crossings };
      function gy(z) {
        if (!groundList.length) return spec.p[1];
        var f = clamp((z + 250) / 10, 0, groundList.length - 1.001), i = Math.floor(f), u = f - i;
        return groundList[i] * (1 - u) + groundList[i + 1] * u;
      }
      return {
        radius: 5000, at: spec.p,
        draw: function (pen, t) {
          var st = truckState(t, road);
          if (st.off) return;
          var x = x0 + (st.south ? 2.5 : -2.5), yaw = st.dir > 0 ? 0 : Math.PI;
          var units = [['cab', 0], ['t', -9.5], ['t', -24.5], ['t', -39.5]];
          units.forEach(function (u) {
            var z = st.z + st.dir * u[1], y = gy(z), yb = gy(z - st.dir * 5);
            var f = child(frame([x, y, oz + z], yaw), [0, 0, 0], -Math.atan2(y - yb, 5), 0, 0);
            if (u[0] === 'cab') {
              pen.part(f, 'box', [0, 2.6, 0], [4.2, 3.6, 6.0], '#c8302a');
              pen.part(f, 'box', [0, 5.4, -1.6], [4.0, 2.0, 2.8], '#c8302a');
              pen.part(f, 'box', [0, 5.4, -0.18], [3.4, 1.4, 0.06], '#2a3a48');
              pen.part(f, 'box', [0, 1.6, 3.3], [4.6, 2.2, 0.6], '#d8d8d8', { m: 'metal' });
              pen.part(f, 'cyl', [-1.8, 6.6, -2.8], [0.5, 4.0, 0.5], '#d8d8d8', { m: 'metal' });
              pen.part(f, 'cyl', [1.8, 6.6, -2.8], [0.5, 4.0, 0.5], '#d8d8d8', { m: 'metal' });
              pen.part(f, 'box', [-1.4, 3.2, 3.02], [0.6, 0.4, 0.06], '#fff2c0', { m: 'neon' });
              pen.part(f, 'box', [1.4, 3.2, 3.02], [0.6, 0.4, 0.06], '#fff2c0', { m: 'neon' });
            } else {
              pen.part(f, 'box', [0, 3.2, 0], [4.2, 4.4, 13], '#c8c0b0');
              for (var j = 0; j < 4; j++) pen.part(f, 'box', [0, 2.2 + j * 0.9, 0], [4.26, 0.3, 12.6], '#8a8070');
            }
            for (var w = -1; w <= 1; w += 2) {
              pen.part(f, 'cyl', [w * 1.8, 0.8, u[0] === 'cab' ? 1.6 : 4.4], [1.6, 0.7, 1.6], '#2a2a2a', { rz: Math.PI / 2 });
              pen.part(f, 'cyl', [w * 1.8, 0.8, u[0] === 'cab' ? -2.0 : -4.4], [1.6, 0.7, 1.6], '#2a2a2a', { rz: Math.PI / 2 });
            }
          });
          // the red dust boiling up behind it
          if (st.wait < 0 && hash(t * 7) < 0.5) dust.push({ x: x + (hash(t) - 0.5) * 3, z: st.z - st.dir * 48, t: 0 });
          dust = dust.filter(function (d) {
            d.t += 1 / 60;
            if (d.t > 3) return false;
            pen.part(frame([d.x, gy(d.z) + 1 + d.t * 2.5, oz + d.z], 0), 'sph', [0, 0, 0], [3 + d.t * 4, 2 + d.t * 3, 3 + d.t * 4],
                     '#c8784a', { a: 0.45 * (1 - d.t / 3) });
            return true;
          });
          if (st.wait >= 0 && t - hornAt > 6 && pen.eye && Math.hypot(pen.eye[0] - x, pen.eye[2] - (oz + st.z)) < 140) {
            hornAt = t;
            if (ctx.sound) ctx.sound('rr_rc_horn', [x, 0, oz + st.z], 0.6);
          }
        }
      };
    });
    Rigs.register('redcentre_crossing', function (spec, ctx) {
      var dingAt = -10, c = spec.p, lights = spec.lights || [], road = spec.road || {};
      return {
        radius: 160,
        draw: function (pen, t) {
          var st = truckState(t, road);
          var on = !st.off && st.wait >= 0 && Math.abs(st.crossing - (c[2] - (road.oz || 0))) < 1;
          var blink = Math.floor(t * 2.4) % 2;
          lights.forEach(function (L, i) {
            var lit = on && (i % 2) === blink;
            if (!lit) return;
            pen.part(frame(L, 0), 'sph', [0, 0, 0], [0.9, 0.9, 0.9], '#ff3a2a', { m: 'neon' });
            pen.part(frame(L, 0), 'sph', [0, 0, 0], [3.6, 3.6, 3.6], '#ff3a2a', { m: 'neon', a: 0.18 });
          });
          if (on && t - dingAt > 0.42 && pen.eye && Math.hypot(pen.eye[0] - c[0], pen.eye[2] - c[2]) < 90) {
            dingAt = t;
            if (ctx.sound) ctx.sound('rr_rc_ding', c, 0.5);
          }
        }
      };
    });

    // ---- an opal blower: the hose snaking into the shaft, dirt puffing
    // out of the top of the stack
    Rigs.register('redcentre_blower', function (spec, ctx) {
      var p = spec.p, seed = spec.seed || 0, heard = -10;
      return {
        radius: 50,
        draw: function (pen, t) {
          var top = [p[0] - 2, p[1] + 9.2, p[2]];
          var last = top;
          for (var i = 1; i <= 8; i++) {
            var u = i / 8;
            var pt = [p[0] - 2 - u * 9, p[1] + 9.2 - Math.sin(u * Math.PI * 0.6) * 4 - u * u * 8 + Math.sin(t * 1.4 + u * 3) * 0.3,
                      p[2] + Math.sin(u * 2 + seed) * 2];
            pen.rod(last, pt, 0.9, '#3a3a3a');
            last = pt;
          }
          var cyc = (t * 0.25 + seed * 0.3) % 1;
          if (cyc < 0.35) {
            for (var k = 0; k < 6; k++) {
              var uu = ((t * 1.3 + k / 6) % 1);
              pen.part(frame([top[0] + uu * 4, top[1] + 1 + uu * 8, top[2] + Math.sin(k) * uu * 2], 0), 'sph', [0, 0, 0],
                       [1.4 + uu * 4, 1.2 + uu * 3, 1.4 + uu * 4], '#efe4d2', { a: 0.7 * (1 - uu) });
            }
            if (t - heard > 4 && pen.eye && Math.hypot(pen.eye[0] - p[0], pen.eye[2] - p[2]) < 60) {
              heard = t;
              if (ctx.sound) ctx.sound('rr_rc_whoosh', p, 0.25);
            }
          }
        }
      };
    });

    // ---- the headframe's sheave, winding the bucket up and down
    Rigs.register('redcentre_sheave', function (spec) {
      return {
        radius: 60,
        draw: function (pen, t) {
          var p = spec.p, dir = Math.floor(t / 14) % 2 ? 1 : -1, a = t * 1.6 * dir;
          var f = child(frame(p, Math.PI / 2), [0, 0, 0], 0, 0, a);
          pen.part(f, 'cyl', [0, 0, 0], [3.6, 0.4, 3.6], '#5a5a5a', { m: 'metal', rx: Math.PI / 2 });
          for (var k = 0; k < 4; k++) pen.part(child(f, [0, 0, 0], 0, 0, k * Math.PI / 4), 'box', [0, 0, 0], [3.4, 0.2, 0.2], '#3a3a3a');
          var u = (t % 14) / 14, depth = dir > 0 ? u : 1 - u;
          pen.rod([p[0], p[1] - 1.8, p[2]], [p[0], p[1] - 4 - depth * 14, p[2]], 0.12, '#2a2a2a');
          pen.part(frame([p[0], p[1] - 4.5 - depth * 14, p[2]], 0), 'box', [0, 0, 0], [1.2, 1.2, 1.2], '#7a5a3a');
        }
      };
    });

    // ---- the Big Galah's head: it turns to watch you, and screeches
    Rigs.register('redcentre_biggalah', function (spec, ctx) {
      var look = 0, nod = 0, said = -10, p = spec.p, base = spec.yaw || 0;
      return {
        radius: 80,
        update: function (dt, t) {
          var n = nearest(ctx, p), want = 0;
          if (n.p && n.d < 45) want = clamp(Math.atan2(n.p.pos[0] - p[0], n.p.pos[2] - p[2]) - base, -1.3, 1.3);
          var d = want - look;
          while (d > Math.PI) d -= TAU;
          while (d < -Math.PI) d += TAU;
          look += d * Math.min(1, dt * 2);
          nod = n.d < 12 ? Math.sin(t * 9) * 0.25 : nod * 0.9;
          if (n.d < 12 && t - said > 6) { said = t; if (ctx.sound) ctx.sound('rr_rc_galah', p, 1.0); }
        },
        draw: function (pen, t) {
          var f = child(frame(p, base + look, 2.6), [0, 0, 0], nod, 0, 0);
          pen.part(f, 'box', [0, 0, 0], [1.4, 1.3, 1.5], '#f08aa8');
          pen.part(f, 'box', [0, -0.2, 0.95], [0.5, 0.5, 0.6], '#d8d0c0');
          pen.part(f, 'box', [0, -0.45, 1.0], [0.36, 0.3, 0.4], '#c8c0b0');
          pen.part(f, 'box', [0, 0.85, -0.1], [1.0, 0.5 + Math.abs(nod) * 1.4, 1.1], '#f8d0dc');
          for (var s = -1; s <= 1; s += 2) {
            pen.part(f, 'box', [s * 0.71, 0.2, 0.35], [0.06, 0.32, 0.32], '#1a1a1a');
            pen.part(f, 'box', [s * 0.72, 0.2, 0.35], [0.04, 0.5, 0.5], '#f2f2ee');
          }
        }
      };
    });

    // ---- the swagman by his fire at the billabong, cork hat and all: sat
    // on the ground with a pannikin of tea from the billy on the fire, he
    // gets up to give you a wave and a whistle as you come by and sits back
    // down once you have gone on -- and the jumbuck come down to drink
    Rigs.register('redcentre_swagman', function (spec, ctx) {
      var p = spec.p, fire = spec.fire_p || [p[0] + 4, p[1], p[2]];
      var face = facing(p, fire), up = 0, look = 0, said = -20, last = null;
      return {
        radius: 60,
        draw: function (pen, t) {
          var dt = last === null ? 0 : clamp(t - last, 0, 0.1);
          last = t;
          var n = nearest(ctx, p), by = n.p && n.d < 16 ? n.p : null;
          up = ease(up, by ? 1 : 0, by ? 2.4 : 1.1, dt);
          var want = by ? clamp(wrap(facing(p, by.pos) - face), -1.5, 1.5) : Math.sin(t * 0.23) * 0.45;
          look = ease(look, want, 2.5, dt);
          // up, he turns to whoever it is; sat, only his head does
          var stood = smooth((up - 0.15) / 0.7);
          var M = global.Mannequin;
          var o = M && M.merge(M.idle(t, 3), {
            sit: 'ground', sitK: 1 - stood, hat: 'cork', hatColour: '#6a5038', t: t, kit: ['neckerchief'],
            hold: 'mug', holdColour: '#9aa0a6', turn: look * (1 - stood * 0.85)
          });
          if (o && stood > 0.85) {
            o = M.merge(o, M.wave(t, 1));
            o.ra = -0.35;
          } else if (o) {
            // a sip of tea now and then, the pannikin held in his lap between
            var sp = M.sip(t, 5, -1);
            o.aimR = sp.aimR; o.tip = sp.tip; o.nod = (o.nod || 0) + sp.nod;
          }
          person(pen, frame([p[0], p[1], p[2]], face + look * stood * 0.85), o);
          // the jumbuck, wandering about the water's edge
          var jx = p[0] + 10 + Math.sin(t * 0.11) * 6, jz = p[2] - 8 + Math.cos(t * 0.08) * 3;
          var j = frame([jx, p[1], jz], t * 0.1 + Math.sin(t * 0.3));
          pen.part(j, 'box', [0, 1.6, 0], [1.8, 1.4, 2.6], '#f2eee4');
          pen.part(j, 'box', [0, 1.9, 1.5], [0.8, 0.9, 0.9], '#2a2a2a');
          for (var s = -1; s <= 1; s += 2) for (var e = -1; e <= 1; e += 2) pen.part(j, 'box', [s * 0.6, 0.5, e * 0.9], [0.3, 1.0, 0.3], '#2a2a2a');
          if (t - said > 20 && pen.eye && Math.hypot(pen.eye[0] - p[0], pen.eye[2] - p[2]) < 14) {
            said = t;
            if (ctx.sound) ctx.sound('rr_rc_whistle', p, 0.8);
          }
        }
      };
    });

    // ---- the goanna sunning itself on the old Holden
    Rigs.register('redcentre_goanna', function (spec, ctx) {
      var p = spec.p, gone = -100, x = p[0], z = p[2], y = p[1];
      return {
        radius: 50,
        update: function (dt, t) {
          var n = nearest(ctx, p);
          if (n.d < 9 && t - gone > 30) gone = t;
          var away = t - gone;
          if (away < 6) {
            var k = away / 6;
            x = p[0] + k * 14; z = p[2] + Math.sin(k * 3) * 2; y = p[1] - Math.min(1, k * 4) * 2.3;
          } else if (away < 30) { x = 1e9; }
          else { x = p[0]; z = p[2]; y = p[1]; }
        },
        draw: function (pen, t) {
          if (x > 1e8) return;
          var running = t - gone < 6;
          var f = frame([x, y, z], Math.PI / 2 + (running ? 0 : Math.sin(t * 0.3) * 0.3));
          var wig = running ? Math.sin(t * 18) * 0.4 : 0;
          pen.part(f, 'box', [0, 0.25, 0], [0.8, 0.45, 2.2], '#5a5a3a');
          pen.part(child(f, [0, 0.3, 1.1], 0, wig, 0), 'box', [0, 0, 0.5], [0.55, 0.4, 1.0], '#6a6a44');
          var tail = child(f, [0, 0.2, -1.1], 0, -wig, 0);
          pen.part(tail, 'box', [0, 0, -1.4], [0.35, 0.25, 2.8], '#5a5a3a');
          for (var s = -1; s <= 1; s += 2) for (var e = -1; e <= 1; e += 2) {
            pen.part(f, 'box', [s * 0.55, 0.12, e * 0.7], [0.5, 0.2, 0.25], '#4a4a30', { ry: s * e * 0.4 + wig * e });
          }
          if (!running && Math.sin(t * 2.3) > 0.85) pen.part(child(f, [0, 0.3, 2.1], 0, 0, 0), 'box', [0, 0, 0.3], [0.08, 0.04, 0.6], '#d84a6a');
        }
      };
    });

    // ---- the blue heeler in the ute's tray
    Rigs.register('redcentre_heeler', function (spec, ctx) {
      var p = spec.p, barkAt = -10;
      return {
        radius: 50,
        draw: function (pen, t) {
          var n = nearest(ctx, p), alert = n.d < 11;
          var f = frame(p, n.p && alert ? Math.atan2(n.p.pos[0] - p[0], n.p.pos[2] - p[2]) : Math.PI / 2 + Math.sin(t * 0.2) * 0.4);
          var up = alert ? 0.6 : 0;
          pen.part(f, 'box', [0, 0.9 + up * 0.5, 0], [0.9, 0.9, 2.0], '#5a6a7a');
          pen.part(f, 'box', [0, 1.1 + up, 1.1], [0.7, 0.7, 0.8], '#6a7a8a');
          pen.part(f, 'box', [0, 0.9 + up, 1.6], [0.4, 0.35, 0.4], '#2a2a2a');
          for (var s = -1; s <= 1; s += 2) {
            pen.part(f, 'box', [s * 0.25, 1.6 + up, 1.0], [0.16, 0.4, 0.2], '#4a5a6a');
            pen.part(f, 'box', [s * 0.3, 0.3, 0.7], [0.22, 0.6 + up, 0.22], '#c8a070');
            pen.part(f, 'box', [s * 0.3, 0.3, -0.7], [0.22, 0.6, 0.22], '#c8a070');
          }
          pen.part(child(f, [0, 1.2, -1.0], 0.6, Math.sin(t * 12) * 0.6, 0), 'box', [0, 0, -0.4], [0.18, 0.18, 0.8], '#5a6a7a');
          if (alert && t - barkAt > 2.5) { barkAt = t; if (ctx.sound) ctx.sound('rr_rc_bark', p, 0.8); }
        }
      };
    });

    // ---- the lost opal in the mullock: a flash of fire in the dirt
    Rigs.register('redcentre_opal', function (spec, ctx) {
      var p = spec.p, heard = -20;
      return {
        radius: 70,
        draw: function (pen, t) {
          var hue = (t * 0.25) % 1, k = Math.floor(hue * 4);
          var cols = ['#3ad8c8', '#4a8af8', '#d84af0', '#4af07a'];
          pen.part(frame(p, t * 0.5), 'box', [0, 0.15, 0], [0.7, 0.3, 0.5], cols[k], { m: 'neon' });
          var glint = Math.max(0, Math.sin(t * 1.7)) ;
          if (glint > 0.8) {
            var s = (glint - 0.8) * 10;
            pen.part(frame([p[0], p[1] + 0.6, p[2]], t), 'box', [0, 0, 0], [0.1, 1.6 * s, 0.1], '#ffffff', { m: 'neon' });
            pen.part(frame([p[0], p[1] + 0.6, p[2]], t), 'box', [0, 0, 0], [1.6 * s, 0.1, 0.1], '#ffffff', { m: 'neon' });
          }
          if (t - heard > 12 && pen.eye && Math.hypot(pen.eye[0] - p[0], pen.eye[2] - p[2]) < 9) {
            heard = t;
            if (ctx.sound) ctx.sound('rr_rc_twinkle', p, 0.8);
          }
        }
      };
    });

    // ---- the airstrip's windsock
    Rigs.register('redcentre_sock', function (spec) {
      return {
        radius: 40,
        draw: function (pen, t) {
          var gust = 0.6 + 0.4 * Math.sin(t * 0.7);
          var f = child(frame(spec.p, Math.atan2(0.62, 0.42) + Math.sin(t * 1.3) * 0.15), [0, 0, 0], Math.PI / 2 - gust * 1.2, 0, 0);
          for (var k = 0; k < 4; k++) {
            pen.part(f, 'cyl', [0, -0.8 - k * 1.3, 0], [1.4 - k * 0.22, 1.3, 1.4 - k * 0.22], k % 2 ? '#f4f4f0' : '#f2702a',
                     { rx: 0 });
          }
        }
      };
    });

    // ---- the regatta: bottomless boats raced on foot along the sand, up
    // to the far banner, wheeled round, and back -- a crew of four in each,
    // running in step and holding the boat up round them by its gunwales,
    // in headbands of the boat's colour
    var CREWS = ['#d8302a', '#2f6ad8', '#f2c42a'];
    Rigs.register('redcentre_regatta', function (spec, ctx) {
      var c = course(spec.path || [spec.p, spec.p]), cheerAt = -10;
      return {
        radius: c.total / 2 + 60, at: c.mid,
        draw: function (pen, t) {
          var M = global.Mannequin;
          boatsAt(c, t).forEach(function (bt) {
            var col = CREWS[bt.k];
            var phase = bt.run / STRIDE * TAU;
            var stride = M ? M.run(phase, 0.7) : { bob: 0 };
            // the boat rides up and down with the crew's stride
            var f = frame([bt.p[0], bt.p[1] + stride.bob, bt.p[2]], bt.yaw);
            pen.part(f, 'box', [0, 2.6, 0], [3.2, 1.2, 8.0], col);
            pen.part(f, 'wedge', [0, 2.6, 4.8], [3.2, 1.2, 1.6], col);
            for (var s = -1; s <= 1; s += 2) {
              pen.part(f, 'box', [s * 1.52, 3.27, 0.4], [0.2, 0.14, 8.6], '#f4f4f0');
              if (pen.near) pen.part(f, 'box', [s * 1.61, 2.6, 0], [0.04, 0.24, 7.6], '#f4f4f0');
            }
            if (!M) return;
            for (var r = 0; r < 4; r++) {
              // each one's feet on the sand under the riding hull, the
              // stride a hair off the next one's
              var o = M.merge(M.run(phase + r * 0.12, 0.7), {
                hat: 'headband', hatColour: col,
                // both hands on the gunwales, as far out as the arms reach
                aimL: [1.55, 1.27, 0.35], aimR: [-1.55, 1.27, 0.35],
                turn: (r - 1.5) * 0.06
              });
              person(pen, child(f, [0, -stride.bob, -2.7 + r * 1.8], 0, 0, 0), o);
            }
          });
          if (t - cheerAt > 4.5 && pen.eye && Math.hypot(pen.eye[0] - spec.p[0], pen.eye[2] - spec.p[2]) < 70) {
            cheerAt = t;
            if (ctx.sound) ctx.sound('rr_rc_cheer', spec.p, 0.6);
          }
        }
      };
    });

    // ---- the FIRE DANGER RATING board: its arc and the needle that
    // swings round to CATASTROPHIC when the scrub is burning
    Rigs.register('redcentre_danger', function (spec, ctx) {
      var needle = 2, cols = ['#3aa84a', '#3a7ac8', '#f2c42a', '#f28a2a', '#d8301e', '#7a1414'];
      return {
        radius: 70,
        update: function (dt, t) {
          var fire = fireState(ctx), lvl = 2, tw = ctx.twist ? ctx.twist() : null;
          fire.forEach(function (r) { if (r.s === 'warn') lvl = Math.max(lvl, 4); if (r.s === 'burn') lvl = 5; });
          if (lvl < 4 && tw && tw.next !== undefined && tw.next < 15) lvl = 3;
          if (!fire.length) lvl = 2 + (Math.sin(t * 0.05) > 0.6 ? 1 : 0);
          needle += (lvl - needle) * Math.min(1, dt * 1.5);
        },
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw || 0);
          for (var k = 0; k < 6; k++) {
            var a = -1.25 + (k + 0.5) * (2.5 / 6);
            pen.part(child(f, [0, 0, 0.08], 0, 0, -a), 'box', [0, 1.75, 0], [0.92, 1.3, 0.06], cols[k]);
          }
          var na = -1.25 + (needle + 0.5) * (2.5 / 6) + Math.sin(t * 7) * 0.01;
          pen.part(child(f, [0, 0, 0.16], 0, 0, -na), 'box', [0, 1.0, 0], [0.22, 2.0, 0.06], '#1a1a1a');
          pen.part(f, 'cyl', [0, 0, 0.18], [0.5, 0.08, 0.5], '#1a1a1a', { rx: Math.PI / 2 });
        }
      };
    });

    // ---- the radio mast's red light, blinking slowly over the town
    Rigs.register('redcentre_beacon', function (spec) {
      return {
        radius: 900,
        draw: function (pen, t) {
          var on = Math.sin(t * 2.2) > 0;
          if (!on) return;
          pen.part(frame(spec.p, 0), 'sph', [0, 0.2, 0], [1.4, 1.4, 1.4], '#ff3a2a', { m: 'neon' });
          pen.part(frame(spec.p, 0), 'sph', [0, 0.2, 0], [6, 6, 6], '#ff3a2a', { m: 'neon', a: 0.16 });
        }
      };
    });

    // ---- the flies: stand still out here and they find you
    Rigs.register('redcentre_flies', function (spec, ctx) {
      var last = null, still = 0, buzzAt = -10, show = 0;
      return {
        radius: 100000, at: spec.p,
        update: function (dt, t) {
          var me = players(ctx).filter(function (pl) { return pl.me; })[0];
          if (!me) { show = Math.max(0, show - dt); return; }
          if (last && Math.hypot(me.pos[0] - last[0], me.pos[1] - last[1], me.pos[2] - last[2]) < 0.05) still += dt;
          else still = 0;
          last = [me.pos[0], me.pos[1], me.pos[2]];
          show = clamp(show + (still > 6 ? dt : -dt * 2), 0, 1);
          if (show > 0.5 && t - buzzAt > 1.8) { buzzAt = t; if (ctx.sound2d) ctx.sound2d('rr_rc_buzz', 0.5 * show); }
        },
        draw: function (pen, t) {
          if (show <= 0 || !last) return;
          var n = Math.round(12 * show);
          for (var i = 0; i < n; i++) {
            var a = t * (5 + (i % 3)) + i * 1.9, b = t * 3.3 + i;
            pen.part(frame([last[0] + Math.cos(a) * 1.3, last[1] + 5 + Math.sin(b) * 0.7, last[2] + Math.sin(a) * 1.3], a), 'box',
                     [0, 0, 0], [0.12, 0.08, 0.16], '#141414');
          }
        }
      };
    });

    // ---- the townsfolk, every one a mannequin in a hat for what they are
    // doing (static/js/game/mannequin.js): drinkers yarning on the pub's
    // verandah, a shopper walking up and down in front of the general
    // store, the crowd on the creek bank cheering the regatta, campers in
    // their chairs round the caravan park's fire, kids kicking the footy on
    // the oval and tourists at the lookout.  Whoever stands somewhere stands
    // on one of the map's ``spots`` ([x, y, z, yaw, what they are doing]);
    // the shopper walks the line from p to q and the kids spread out on it.
    var DRINKERS = [
      { hat: 'akubra', hatColour: '#6a5038' },
      { hat: 'cap', hatColour: '#1f3a6a' },
      { hat: 'akubra', hatColour: '#b8956a', band: '#5a3a20', kit: ['neckerchief'] },
      { hat: 'bucket', hold: 'stubby' }
    ];
    var CROWD = [
      { act: 'cheer', hat: 'sunhat', band: '#c8484a' },
      { act: 'flag', hat: 'cap', hatColour: CREWS[0], propColour: CREWS[0] },
      { act: 'clap', hat: 'bucket' },
      { act: 'cheer', hat: 'akubra', hatColour: '#7a5a3a' },
      { act: 'flag', hat: 'cap', hatColour: CREWS[1], propColour: CREWS[1] },
      { act: 'clap', hat: 'visor', hatColour: '#f2c42a', kit: ['sunnies'] },
      { act: 'cheer', hat: 'bucket', hatColour: '#7ab8d8', scale: 0.8 },
      { act: 'toast', hat: 'akubra', hatColour: '#b8956a', hold: 'stubby' },
      { act: 'flag', hat: 'cap', hatColour: CREWS[2], propColour: CREWS[2] }
    ];
    var CAMPERS = { mug: { hat: 'beanie', hatColour: '#8a2a2a', kit: ['scarf'] },
                    guitar: { hat: 'akubra', hatColour: '#5a4030' },
                    toast: { hat: 'bucket', hatColour: '#5a7a4a' } };
    var CHAIRS = ['#2f5a8a', '#3a6a3a', '#8a3a2a'];
    var TOURISTS = { photo: { hat: 'sunhat', kit: ['sunnies'], hold: 'camera' },
                     point: { hat: 'cap', hatColour: '#3a7a4a', kit: ['backpack'] },
                     binoculars: { hat: 'bucket', hatColour: '#e8dcc0' },
                     selfie: { hat: 'visor', hatColour: '#e8508a', kit: ['sunnies'] } };

    /* A folding camp chair facing +z, its canvas seat ``seat`` high. */
    function campChair(pen, f, c, seat) {
      pen.part(f, 'box', [0, seat - 0.04, 0.05], [2.2, 0.08, 1.5], c);
      pen.part(f, 'box', [0, seat + 0.78, -0.8], [2.2, 1.5, 0.08], c, { rx: -0.16 });
      for (var s = -1; s <= 1; s += 2) {
        pen.part(f, 'cyl', [s * 1.12, seat / 2, 0.05], [0.07, seat * 1.5, 0.07], '#8a8e94', { rx: 0.72, m: 'metal' });
        pen.part(f, 'cyl', [s * 1.12, seat / 2, 0.05], [0.07, seat * 1.5, 0.07], '#8a8e94', { rx: -0.72, m: 'metal' });
        pen.part(f, 'box', [s * 1.16, seat + 0.62, -0.05], [0.12, 0.08, 1.3], c);
        pen.part(f, 'cyl', [s * 1.16, seat + 0.3, 0.55], [0.06, 0.62, 0.06], '#8a8e94', { m: 'metal' });
      }
    }

    Rigs.register('redcentre_folk', function (spec, ctx) {
      var a = spec.p, b = spec.q || spec.p, role = spec.role || 'shopper', seed = spec.seed || 0;
      var len = Math.hypot(b[0] - a[0], b[2] - a[2]), yaw = Math.atan2(b[0] - a[0], b[2] - a[2]);
      var spots = spec.spots || [], race = spec.race ? course(spec.race) : null;
      function at(f) { return [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f]; }
      var centre = at(0.5), reach = len / 2;
      if (spots.length) {
        centre = [0, 0, 0];
        spots.forEach(function (s) { for (var i = 0; i < 3; i++) centre[i] += s[i] / spots.length; });
        reach = 0;
        spots.forEach(function (s) { reach = Math.max(reach, Math.hypot(s[0] - centre[0], s[2] - centre[2])); });
      }
      // turns eased from frame to frame (a head following something)
      var looks = [], last = null;
      function turnTo(i, want, rate, dt) { looks[i] = ease(looks[i] || 0, want, rate, dt); return looks[i]; }
      var kids = [];
      if (role === 'footy') {
        for (var q = 0; q < 6; q++) {
          var fq = q / 5;
          kids.push({ p: [a[0] + (b[0] - a[0]) * fq + Math.sin(q * 2.1) * 6, a[1],
                          a[2] + (b[2] - a[2]) * fq + Math.cos(q * 1.7) * 8], yaw: q * 1.3 });
        }
      }

      // the drinkers: a schooner (or a stubby) going up now and then, a
      // yarn going on, and one leaning out watching whoever is in the street
      function drinkers(pen, t, dt, M) {
        var n = nearest(ctx, centre);
        spots.forEach(function (s, i) {
          var look = DRINKERS[i % DRINKERS.length], k = seed * 7 + i, act = s[4] || 'listen';
          var base = M.idle(t, k), sp = M.sip(t, k, -1);
          var o = M.merge(base, look, { t: t, hold: look.hold || 'beer' });
          o.aimR = sp.aimR; o.tip = sp.tip;
          o.nod = (base.nod || 0) + sp.nod;
          if (act === 'talk') {
            var tk = M.talk(t, k, 1);
            o.la = tk.la; o.lx = tk.lx; o.tilt = tk.tilt;
            if (!sp.nod) o.nod += tk.nod;
          } else if (act === 'listen') {
            o.nod += Math.max(0, Math.sin(t * 1.9 + i * 2.3)) * 0.1;
          } else if (act === 'watch') {
            var want = n.p && n.d < 34 ? clamp(wrap(facing(s, n.p.pos) - s[3]), -1.2, 1.2)
                                       : Math.sin(t * 0.17 + i) * 0.5;
            var lk = turnTo(i, want, 2.2, dt);
            o.turn = lk; o.twist = lk * 0.2;
          }
          person(pen, frame([s[0], s[1], s[2]], s[3]), o);
        });
      }

      // the shopper: along the shopfront with the groceries, a stop at
      // each end to look in the window, and back again -- the stride
      // matched to the ground covered, so the feet never skate
      function shopper(pen, t, dt, M) {
        var v = 3.0, walkT = len / v, dwell = 3.4, cyc = 2 * (walkT + dwell);
        var tm = (((t + seed * 5.3) % cyc) + cyc) % cyc;
        var back = tm >= walkT + dwell, lt = back ? tm - walkT - dwell : tm;
        var going = back ? yaw + Math.PI : yaw, next = going + Math.PI;
        var shop = yaw + Math.PI / 2;            // the store is behind the line
        var look = { hold: 'bag', hat: 'sunhat', hatColour: '#e8d49a', band: '#2f6ad8', t: t };
        var u, body, o;
        if (lt < walkT) {
          var d = lt * v;
          u = back ? 1 - d / len : d / len;
          body = going;
          o = M.merge(M.walk(d / 3.8 * TAU, 0.5), look, { turn: Math.sin(t * 0.5 + seed) * 0.25 });
          o.ra *= 0.35;                          // the arm with the bag hardly swings
        } else {
          var k = lt - walkT, turnIn = smooth(k / 0.7), turnOut = smooth((k - dwell + 0.8) / 0.8);
          u = back ? 0 : 1;
          body = turnOut > 0 ? towards(shop, next, turnOut) : towards(going, shop, turnIn);
          var steps = k < 0.7 || k > dwell - 0.8 ? M.walk(k * 9, 0.16) : null;
          o = M.merge(M.idle(t, seed), steps, look, { turn: Math.sin(t * 0.8) * 0.4 * turnIn * (1 - turnOut), nod: 0.1 });
          o.ra = (o.ra || 0) * 0.35;
        }
        person(pen, frame(at(u), body), o);
      }

      // the crowd: every head following the nearest boat, and the nearer it
      // is the more of a din -- cheering, flags going, clapping -- and when
      // the boats are away up the creek, a yarn and a clap
      function crowd(pen, t, dt, M) {
        var boats = race ? boatsAt(race, t) : [];
        spots.forEach(function (s, i) {
          var look = CROWD[i % CROWD.length], k = seed * 11 + i;
          var best = null, bd = 1e9;
          boats.forEach(function (bt) {
            var d = Math.hypot(bt.p[0] - s[0], bt.p[2] - s[2]);
            if (d < bd) { bd = d; best = bt; }
          });
          var heat = best ? clamp(1.35 - bd / 40, 0.1, 1) : 0.5;
          var lk = turnTo(i, best ? clamp(wrap(facing(s, best.p) - s[3]), -1.3, 1.3) : 0, 3, dt);
          var o;
          if (look.act === 'flag') {
            var w = Math.sin(t * (3 + heat * 4) + k);
            o = M.merge(M.idle(t, k), { hold: 'flag', ra: heat > 0.45 ? -2.5 + w * 0.3 : -0.9 + w * 0.1,
                                        rx: 0.25 + w * 0.15 * heat });
            if (heat > 0.75) o.bob = Math.max(0, Math.sin(t * 3.4 + k)) * 0.35;
          } else if (look.act === 'toast') {
            if (heat > 0.6) {
              o = M.cheer(t, k);
              o.la = -0.4; o.lx = 0.2; o.ra = -2.7; o.rx = 0.2; o.bob *= 0.4;
            } else {
              o = M.idle(t, k);
              var sp = M.sip(t, k, -1);
              o.aimR = sp.aimR; o.tip = sp.tip; o.nod = sp.nod;
            }
          } else if (look.act === 'cheer' && heat > 0.55) {
            o = M.cheer(t, k);
          } else if (heat > 0.3) {
            o = M.merge(M.idle(t, k), M.clap(t * (0.6 + heat), k));
          } else {
            o = M.merge(M.idle(t, k), M.talk(t, k, i % 2 ? 1 : -1));
          }
          o = M.merge(o, look, { t: t, seed: k, turn: lk * 0.85 + (o.turn || 0) * 0.15, twist: lk * 0.25 });
          person(pen, frame([s[0], s[1], s[2]], s[3]), o);
        });
      }

      // the campers round the fire, each in a folding chair: one with a mug
      // of tea, one on the guitar, one toasting a marshmallow over the coals
      function campers(pen, t, dt, M) {
        spots.forEach(function (s, i) {
          var act = s[4] || 'mug', k = seed * 13 + i, f = frame([s[0], s[1], s[2]], s[3]);
          campChair(pen, f, CHAIRS[i % CHAIRS.length], 0.5);
          var o = M.merge(M.idle(t, k), CAMPERS[act] || {}, { sit: 'chair', seat: 0.5, t: t, seed: k });
          if (act === 'guitar') {
            o.play = 'guitar';
          } else if (act === 'toast') {
            o.hold = 'toast';
            o.ra = -0.78 + Math.sin(t * 0.9 + i) * 0.05;
            o.rx = 0.1 + Math.sin(t * 0.6 + i) * 0.04;
            o.nod = 0.28; o.lean = 0.12;
          } else {
            var sp = M.sip(t, k, -1), tk = M.talk(t * 0.7, k, 1);
            o.hold = 'mug'; o.aimR = sp.aimR; o.tip = sp.tip; o.nod = (o.nod || 0) + sp.nod;
            o.la = tk.la * 0.7; o.lx = tk.lx;
          }
          person(pen, f, o);
        });
      }

      // the kids' footy: the drop punt, the ball spiralling over, whoever it
      // is coming to up in the air for the mark, everybody else watching it
      function footy(pen, t, dt, M) {
        var cycle = 2.2, kt = t / cycle, from = Math.floor(kt) % 6, to = (from + 1 + (from % 2)) % 6;
        var u = kt - Math.floor(kt), uf = clamp((u - 0.11) / 0.89, 0, 1);
        var A = kids[from].p, B = kids[to].p, ay = facing(A, B), ball;
        if (u < 0.11) {
          // dropped from the hands onto the boot
          var dk = smooth(u / 0.11);
          ball = [A[0] + Math.sin(ay) * (0.5 + dk * 0.5), A[1] + 3.5 - dk * 2.6, A[2] + Math.cos(ay) * (0.5 + dk * 0.5)];
        } else {
          ball = [A[0] + (B[0] - A[0]) * uf, A[1] + 0.9 + 2.6 * uf + Math.sin(uf * Math.PI) * 12, A[2] + (B[2] - A[2]) * uf];
        }
        pen.part(frame(ball, facing(A, B)), 'sph', [0, 0, 0], [0.55, 0.55, 0.86], '#b8282a',
                 { rx: u < 0.11 ? 0.4 : t * 9 });
        kids.forEach(function (kd, q) {
          var k = seed * 17 + q, o, want;
          if (q === from) {
            want = facing(kd.p, B);
            // the kicking leg back, through and up, and the arms out for balance
            var leg = u < 0.06 ? 0.5 * smooth(u / 0.06)
              : (u < 0.15 ? 0.5 - 2.0 * smooth((u - 0.06) / 0.09) : -1.5 * (1 - smooth((u - 0.15) / 0.22)));
            o = { rl: leg, ll: -leg * 0.15, lean: leg < -0.4 ? -0.12 : 0.05, lx: 0.5, rx: 0.45,
                  la: u < 0.06 ? 0 : -0.5, ra: u < 0.06 ? 0 : 0.35 };
            if (u < 0.06) { o.aimL = [0.35, 1.0, 1.3]; o.aimR = [-0.35, 1.0, 1.3]; }
            o.nod = 0.25;
          } else if (q === to) {
            want = facing(kd.p, A);
            var reachUp = smooth((uf - 0.5) / 0.3), leap = uf > 0.82 ? Math.sin((uf - 0.82) / 0.18 * Math.PI) : 0;
            o = M.merge(M.idle(t, k), { la: -2.95 * reachUp, ra: -2.95 * reachUp, lx: 0.12, rx: 0.12,
                                        bob: leap * 0.9, nod: -0.5 * reachUp });
          } else {
            want = facing(kd.p, ball);
            var flying = uf > 0.15 && uf < 0.9;
            o = M.merge(M.idle(t, k), flying ? M.walk(t * 6 + q, 0.12) : null, { lx: 0.22, rx: 0.22 });
          }
          kd.yaw = ease(kd.yaw, kd.yaw + wrap(want - kd.yaw), q === from || q === to ? 7 : 2.5, dt);
          // the head on the ball
          var dist = Math.hypot(ball[0] - kd.p[0], ball[2] - kd.p[2]);
          if (q !== from) {
            o.turn = clamp(wrap(facing(kd.p, ball) - kd.yaw), -1.2, 1.2);
            if (q !== to) o.nod = -clamp(Math.atan2(ball[1] - kd.p[1] - 3.2, Math.max(1, dist)), 0, 0.9);
          }
          o.hat = 'cap'; o.hatColour = q % 2 ? '#c8302a' : '#2f6ad8'; o.scale = 0.78; o.t = t;
          person(pen, frame(kd.p, kd.yaw), o);
        });
      }

      // the tourists at the lookout: a camera up at the view, binoculars,
      // somebody pointing something out, and a selfie with the plain behind
      function tourists(pen, t, dt, M) {
        spots.forEach(function (s, i) {
          var act = s[4] || 'photo', k = seed * 19 + i, f = frame([s[0], s[1], s[2]], s[3]);
          var o = M.merge(M.idle(t, k), TOURISTS[act] || {}, { t: t });
          if (act === 'photo') {
            // framing the shot; the camera down now and then to look
            var up = smooth(Math.sin(t * 0.37 + i * 2.0) * 2.5 + 0.8);
            o.aimR = [-0.2 - (1 - up) * 1.15, 2.72 - (1 - up) * 2.3, 1.4 - (1 - up) * 0.5];
            o.aimL = up > 0.5 ? [0.2, 2.72, 1.4] : null;
            o.nod = up > 0.5 ? 0 : 0.18;
            var fr = person(pen, f, o);
            if (fr && up > 0.95 && Math.sin(t * 1.7 + i * 3.1) > 0.985) {
              pen.part(frame(Rigs.point(fr.hand.r, [0.3, 0.1, 0.8]), 0), 'sph', [0, 0, 0], [1.0, 1.0, 1.0], '#ffffff',
                       { m: 'neon' });
            }
            return;
          }
          if (act === 'binoculars') {
            o.aimL = [0.18, 2.78, 1.3]; o.aimR = [-0.18, 2.78, 1.3]; o.hold = 'binoculars';
            o.twist = Math.sin(t * 0.25 + i) * 0.35; o.nod = -0.05;
          } else if (act === 'point') {
            var pt = Math.sin(t * 0.45 + i);
            if (pt > 0.25) o.aimL = [1.9, 2.5 + pt * 0.4, 2.0];
            var tk = M.talk(t, k, -1);
            o.ra = tk.ra; o.rx = tk.rx;
            o.turn = pt > 0.25 ? 0.15 : Math.sin(t * 0.3 + i) * 0.5;
          } else if (act === 'selfie') {
            o.aimR = [-0.6, 3.05, 1.55]; o.hold = 'phone'; o.tilt = 0.18; o.nod = -0.12;
            var wv = M.wave(t * 0.8, 1);
            o.la = wv.la; o.lx = wv.lx;
          }
          person(pen, f, o);
        });
      }

      var ROLE = { drinkers: drinkers, shopper: shopper, crowd: crowd, campers: campers, footy: footy,
                   tourists: tourists }[role] || shopper;
      return {
        radius: reach + 50, at: centre,
        draw: function (pen, t) {
          var dt = last === null ? 0 : clamp(t - last, 0, 0.1);
          last = t;
          var M = global.Mannequin;
          if (M) ROLE(pen, t, dt, M);
        }
      };
    });
  }

  // ===================================================== arrival scene
  /* Sunset in the Red Centre.  The great rock on the horizon catches the
     last of the light and goes from orange to crimson; the spinifex glows;
     a fire has caught away to the right and its smoke column leans across
     the sky, glowing at the foot; the train comes across the plain with its
     windows lit, the galahs stream over, a kangaroo stops on a sandhill to
     look; and the name comes up on a green highway board, the kangaroo
     sign swinging on its post beside it. */
  var Intro = global.AreaIntro;
  if (Intro) {
    var K = Intro.kit;
    var VW = K.VW, VH = K.VH, HEAVY = K.HEAVY;
    var seg = K.seg, lerp = K.lerp, outBack = K.outBack, inOut = K.inOut;
    var dot = K.dot, additive = K.additive, between = K.between, rgba = K.rgba, fitSize = K.fitSize;

    function mix(a, b, k) {
      var pa = parseInt(a.slice(1), 16), pb = parseInt(b.slice(1), 16);
      var r = Math.round(((pa >> 16) & 255) * (1 - k) + ((pb >> 16) & 255) * k);
      var g = Math.round(((pa >> 8) & 255) * (1 - k) + ((pb >> 8) & 255) * k);
      var bl = Math.round((pa & 255) * (1 - k) + (pb & 255) * k);
      return 'rgb(' + r + ',' + g + ',' + bl + ')';
    }
    function rooShape(ctx, x, y, s, hop) {
      ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
      ctx.beginPath();
      ctx.moveTo(-60, -6); ctx.quadraticCurveTo(-20, -2, 0, -20 - hop * 0.2);
      ctx.quadraticCurveTo(10, -60, 22, -78); ctx.lineTo(30, -96); ctx.lineTo(34, -84); ctx.lineTo(40, -94); ctx.lineTo(42, -80);
      ctx.quadraticCurveTo(56, -76, 54, -70); ctx.lineTo(38, -68); ctx.quadraticCurveTo(30, -50, 28, -36);
      ctx.lineTo(36, -30); ctx.lineTo(28, -26); ctx.quadraticCurveTo(26, -10, 20, 0); ctx.lineTo(30, 0); ctx.lineTo(30, 4);
      ctx.lineTo(-4, 4); ctx.quadraticCurveTo(-30, 2, -60, -2); ctx.closePath();
      ctx.fill();
      ctx.restore();
    }

    Intro.register('rr_redcentre', {
      name: 'Red Centre',
      tagline: 'Drench your firebreak before the front gets there -- or light a backburn ahead of theirs.',
      accent: '#ff8a3a',
      cues: [[0.1, 'rr_rc_roar', 0.35], [0.7, 'rr_rc_galah', 0.6], [1.2, 'rr_chug', 0.35], [1.9, 'rr_chug', 0.35],
             [2.6, 'rr_rc_whoosh', 0.7], [2.8, 'rr_rc_crackle', 0.6], [3.4, 'rr_rc_siren', 0.55], [4.2, 'rr_rc_galah', 0.5],
             [4.9, 'slam', 0.25]],
      shakes: [[4.9, 4, 0.25]],
      tagY: 470, tagAt: 5.1,
      setup: function (r) {
        var d = { dunes: [], tufts: [], birds: [], puffs: [], gums: [] };
        for (var i = 0; i < 70; i++) d.tufts.push({ x: r() * VW, y: between(r, 560, 880), s: between(r, 8, 22) });
        for (i = 0; i < 16; i++) d.birds.push({ x: -200 - i * 46 - r() * 40, y: between(r, 150, 260), ph: r() * 6 });
        for (i = 0; i < 40; i++) d.puffs.push({ at: i * 0.12, r: between(r, 30, 70), life: between(r, 2.6, 3.6), sx: between(r, -10, 10) });
        d.gums = [{ x: 210, y: 640, s: 1.1 }, { x: 1380, y: 600, s: 0.8 }, { x: 980, y: 590, s: 0.6 }];
        return d;
      },
      draw: function (ctx, t, d) {
        var dusk = seg(t, 0, 6.5);
        var sky = ctx.createLinearGradient(0, 0, 0, 560);
        sky.addColorStop(0, mix('#3a4a9a', '#2a2460', dusk));
        sky.addColorStop(0.45, mix('#b06aa0', '#8a3a7a', dusk));
        sky.addColorStop(0.8, mix('#ff9a4a', '#ff6a2a', dusk));
        sky.addColorStop(1, mix('#ffd27a', '#ffb05a', dusk));
        ctx.fillStyle = sky;
        ctx.fillRect(0, 0, VW, 562);
        additive(ctx, function () { dot(ctx, '#ffe2a0', 260, 520 + dusk * 30, 260, 0.55, 200); });
        // the great rock, catching the last light
        var rock = mix('#e0702a', '#a8281c', seg(t, 0.5, 5.5));
        ctx.fillStyle = rock;
        ctx.beginPath();
        ctx.moveTo(520, 540); ctx.quadraticCurveTo(540, 430, 640, 418); ctx.lineTo(1040, 410);
        ctx.quadraticCurveTo(1150, 418, 1170, 540); ctx.closePath(); ctx.fill();
        ctx.strokeStyle = rgba('#5a1410', 0.35); ctx.lineWidth = 3;
        for (var g2 = 0; g2 < 9; g2++) {
          var gx = 600 + g2 * 62;
          ctx.beginPath(); ctx.moveTo(gx, 424); ctx.quadraticCurveTo(gx + 10, 480, gx - 6, 538); ctx.stroke();
        }
        // the fire away to the right: its column of smoke, its glow
        var flare = seg(t, 2.4, 3.2);
        additive(ctx, function () { dot(ctx, '#ff7a2a', 1360, 548, 200 + flare * 120, 0.35 + flare * 0.3, 120); });
        d.puffs.forEach(function (pf) {
          var age = t - pf.at;
          if (age < 0 || age > pf.life) return;
          var k = age / pf.life;
          var x = 1360 + pf.sx + k * k * 420, y = 548 - k * 470;
          ctx.fillStyle = rgba(k < 0.15 ? '#ff9a4a' : '#3a2e2e', (k < 0.15 ? 0.8 : 0.55) * (1 - k * 0.7));
          ctx.beginPath(); ctx.arc(x, y, pf.r * (0.6 + k * 1.8), 0, K.TAU); ctx.fill();
        });
        // the plain: red earth to the horizon, the spinifex, the gums
        var ground = ctx.createLinearGradient(0, 540, 0, VH);
        ground.addColorStop(0, '#a8401e'); ground.addColorStop(1, '#7a2a14');
        ctx.fillStyle = ground;
        ctx.fillRect(0, 540, VW, VH - 540);
        ctx.fillStyle = '#c8481e';
        ctx.beginPath(); ctx.moveTo(0, 640); ctx.quadraticCurveTo(400, 560, 820, 620); ctx.quadraticCurveTo(1200, 680, 1600, 600);
        ctx.lineTo(1600, VH); ctx.lineTo(0, VH); ctx.fill();
        // the fire's line of flame along the ground on the right
        for (var fl = 0; fl < 14; fl++) {
          var fx = 1220 + fl * 26, h = (20 + 14 * Math.sin(t * 9 + fl * 1.7)) * (0.4 + flare * 0.8);
          ctx.fillStyle = fl % 2 ? '#ffb03a' : '#ff6a1e';
          ctx.beginPath(); ctx.moveTo(fx - 12, 552); ctx.lineTo(fx, 552 - h); ctx.lineTo(fx + 12, 552); ctx.fill();
        }
        // the train across the middle distance, windows lit
        var tx = lerp(-300, 2100, seg(t, 0.2, 6.6));
        ctx.fillStyle = '#3a3030'; ctx.fillRect(0, 586, VW, 4);
        for (var car = 0; car < 9; car++) {
          var cx = tx - car * 96;
          ctx.fillStyle = car === 0 ? '#c8302a' : '#c8ccd0';
          ctx.fillRect(cx, 552, 90, 34);
          if (car) { ctx.fillStyle = '#c8302a'; ctx.fillRect(cx, 576, 90, 5); }
          ctx.fillStyle = '#ffe8a8';
          for (var w = 0; w < 5; w++) ctx.fillRect(cx + 8 + w * 17, 559, 10, 9);
        }
        d.gums.forEach(function (gm) {
          ctx.save(); ctx.translate(gm.x, gm.y); ctx.scale(gm.s, gm.s);
          ctx.strokeStyle = '#f4f0e6'; ctx.lineWidth = 12; ctx.lineCap = 'round';
          ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(0, -120); ctx.moveTo(0, -90); ctx.lineTo(-50, -160);
          ctx.moveTo(0, -110); ctx.lineTo(40, -180); ctx.stroke();
          ctx.fillStyle = '#5e8044';
          [[-56, -170, 40], [44, -190, 46], [0, -150, 34]].forEach(function (c) { ctx.beginPath(); ctx.arc(c[0], c[1], c[2], 0, K.TAU); ctx.fill(); });
          ctx.restore();
        });
        d.tufts.forEach(function (tf) {
          ctx.fillStyle = tf.y > 700 ? '#c8b04a' : '#b09a3a';
          ctx.beginPath(); ctx.ellipse(tf.x, tf.y, tf.s, tf.s * 0.45, 0, Math.PI, 0); ctx.fill();
        });
        // the kangaroo on the sandhill, black against the sky
        ctx.fillStyle = '#1e1010';
        var hop = Math.max(0, Math.sin(t * 5)) * (t < 3.4 ? 1 : 0);
        rooShape(ctx, lerp(380, 520, seg(t, 0.4, 3.4)), 600 - hop * 36, 1.0, hop * 30);
        // galahs streaming over
        d.birds.forEach(function (b, i) {
          var bx = b.x + t * 330, by = b.y + Math.sin(t * 2 + b.ph) * 10;
          var fl2 = Math.sin(t * 14 + b.ph) * 10;
          ctx.fillStyle = i % 3 ? '#f08aa8' : '#9aa0a8';
          ctx.beginPath(); ctx.moveTo(bx - 16, by - fl2); ctx.lineTo(bx, by); ctx.lineTo(bx + 16, by - fl2); ctx.lineTo(bx, by + 6); ctx.fill();
        });
      },
      title: function (ctx, t, d, run) {
        var name = (run.info.name || 'Red Centre').toUpperCase();
        var k = outBack(seg(t, 4.6, 5.1), 1.4);
        if (k <= 0) return;
        ctx.save();
        ctx.translate(820, 210 - (1 - k) * 280);
        var w = 860, h = 190;
        ctx.fillStyle = '#7a7a7a'; ctx.fillRect(-260, h, 16, 260); ctx.fillRect(244, h, 16, 260);
        ctx.fillStyle = '#ffffff'; ctx.fillRect(-w / 2 - 10, -10, w + 20, h + 20);
        ctx.fillStyle = '#1e6a3a'; ctx.fillRect(-w / 2, 0, w, h);
        ctx.strokeStyle = '#ffffff'; ctx.lineWidth = 4; ctx.strokeRect(-w / 2 + 10, 10, w - 20, h - 20);
        var size = fitSize(ctx, name, 'bold #px ' + HEAVY, 96, w - 90, 0.04);
        ctx.font = 'bold ' + size + 'px ' + HEAVY;
        ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.fillStyle = '#ffffff';
        ctx.fillText(name, 0, h * 0.4);
        ctx.font = 'bold 30px ' + HEAVY;
        ctx.fillText('COOLABAH SPRINGS 12   OPAL HILL 86   ROCKHOLE 104', 0, h * 0.8);
        ctx.restore();
        // the kangaroo sign swinging in on its own post
        var k2 = outBack(seg(t, 4.8, 5.3), 1.6);
        if (k2 <= 0) return;
        ctx.save();
        ctx.translate(1380, 260);
        ctx.rotate((1 - k2) * 1.4 + Math.sin(t * 3) * 0.02);
        ctx.fillStyle = '#7a7a7a'; ctx.fillRect(-8, 0, 16, 330);
        ctx.rotate(Math.PI / 4);
        ctx.fillStyle = '#1a1a1a'; ctx.fillRect(-92, -92, 184, 184);
        ctx.fillStyle = '#f2c42a'; ctx.fillRect(-84, -84, 168, 168);
        ctx.rotate(-Math.PI / 4);
        ctx.fillStyle = '#1a1a1a';
        rooShape(ctx, -6, 44, 0.9, 0);
        ctx.restore();
      }
    });
  }

  // ===================================================== world-page picture
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    var RED = '#c4281c', BLUE = '#2f6aa8', GOLDC = '#e8b23a';
    function cap(colour) {
      return [{ t: 'box', p: [0, 6.15, -0.1], s: [2.3, 0.7, 2.3], c: colour },
              { t: 'box', p: [0, 5.95, 1.1], s: [2.2, 0.18, 1.1], c: '#2a2a2a' },
              { t: 'box', p: [0, 6.55, -0.1], s: [1.6, 0.18, 1.6], c: '#ffffff' }];
    }
    function track(k, x0, z0, x1, z1, y) {
      var len = Math.hypot(x1 - x0, z1 - z0), yaw = Math.atan2(x1 - x0, z1 - z0);
      k.box([(x0 + x1) / 2, y + 0.16, (z0 + z1) / 2], [5.6, 0.3, len], '#8a4a32', { r: [0, yaw, 0] });
      var n = Math.floor(len / 3.2);
      for (var i = 0; i < n; i++) {
        var f = (i + 0.5) / n;
        k.box([x0 + (x1 - x0) * f, y + 0.37, z0 + (z1 - z0) * f], [4.8, 0.14, 0.9], '#5e4630', { r: [0, yaw, 0] });
      }
      var rx = Math.cos(yaw) * 1.6, rz = -Math.sin(yaw) * 1.6;
      k.box([(x0 + x1) / 2 + rx, y + 0.53, (z0 + z1) / 2 + rz], [0.36, 0.18, len], '#8c8a86', { r: [0, yaw, 0], m: 'metal' });
      k.box([(x0 + x1) / 2 - rx, y + 0.53, (z0 + z1) / 2 - rz], [0.36, 0.18, len], '#8c8a86', { r: [0, yaw, 0], m: 'metal' });
    }
    function cart(k, x, y, z, yaw, colour) {
      k.attach(x, y + 0.44, z, yaw, [
        { t: 'box', p: [0, 1.5, 0], s: [4.2, 0.6, 7.8], c: '#3a3632', m: 'metal' },
        { t: 'cyl', p: [0, 3.0, 2.0], s: [2.6, 3.4, 2.6], c: '#2e2c2a', r: [Math.PI / 2, 0, 0], m: 'metal' },
        { t: 'cyl', p: [0, 5.3, 2.6], s: [0.9, 2.2, 0.9], c: '#1e1c1a', m: 'metal' },
        { t: 'cyl', p: [0, 6.5, 2.6], s: [1.4, 0.4, 1.4], c: GOLDC, m: 'metal' },
        { t: 'box', p: [0, 3.2, -1.7], s: [4.6, 2.8, 4.0], c: colour },
        { t: 'box', p: [0, 4.85, -1.7], s: [4.0, 0.6, 3.4], c: GOLDC, m: 'metal' },
        { t: 'cyl', p: [-2.0, 0.85, 2.4], s: [1.7, 0.5, 1.7], c: '#2a2826', r: [0, 0, Math.PI / 2] },
        { t: 'cyl', p: [2.0, 0.85, 2.4], s: [1.7, 0.5, 1.7], c: '#2a2826', r: [0, 0, Math.PI / 2] },
        { t: 'cyl', p: [-2.0, 0.85, -2.4], s: [1.7, 0.5, 1.7], c: '#2a2826', r: [0, 0, Math.PI / 2] },
        { t: 'cyl', p: [2.0, 0.85, -2.4], s: [1.7, 0.5, 1.7], c: '#2a2826', r: [0, 0, Math.PI / 2] }
      ]);
    }
    Thumbs.registerWorld('rr_redcentre', {
      sky: { top: '#4a58a8', horizon: '#ffa45a', sun: [-0.6, 0.18, -0.6], clouds: 0.3, tint: '#ffd8b0' },
      camera: [[-40, 22, 58], [4, 7, -4], 50],
      build: function (parts, k) {
        // the red plain and a low rise behind
        k.box([0, -0.3, 30], [240, 0.6, 120], '#b4441e', { st: 1 });
        k.box([0, 1.0, -26], [240, 2.0, 40], '#a8401e', { st: 1 });
        k.box([0, 2.0, -56], [240, 4.0, 30], '#9e3a1a', { st: 1 });
        // the fire zone: a band of spinifex across the scene, burning
        k.box([14, 0.04, 0], [22, 0.12, 200], '#c8b04a');
        for (var b = 0; b < 26; b++) {
          var bz = -90 + b * 7.3, bx = 14 + Math.sin(b * 1.7) * 6;
          k.shape('sph', [bx, 0.5, bz], [3.2, 1.6, 3.2], b % 3 ? '#b8a84a' : '#dcc274');
        }
        // the front: a wall of flame crossing the band, smoke leaning off it
        for (var f = 0; f < 9; f++) {
          var fx = 5 + f * 2.4, fz = -14 + Math.sin(f) * 1.5, h = 6 + (f % 3) * 2.2;
          k.shape('cone', [fx, h / 2, fz], [3.0, h, 3.0], f % 2 ? '#ff7a1e' : '#ff5a12', { m: 'neon' });
          k.shape('cone', [fx, h * 0.35, fz], [1.6, h * 0.6, 1.6], '#ffd84a', { m: 'neon' });
        }
        k.box([14, 0.08, -40], [22, 0.1, 50], '#1a1410');
        for (var s = 0; s < 16; s++) {
          var g = 0.2 + s * 0.02, grey = 'rgb(' + Math.round(255 * g) + ',' + Math.round(236 * g) + ',' + Math.round(226 * g) + ')';
          var jx = Math.sin(s * 2.3) * (2 + s * 0.5), jz = Math.cos(s * 1.7) * (1 + s * 0.4);
          k.shape('sph', [10 + s * s * 0.42 + jx, 8 + s * 3.8, -16 - s * s * 0.38 + jz],
                  [8 + s * 2.2 + (s % 3) * 2, 6 + s * 1.6, 8 + s * 2.2], s < 2 ? '#8a4a2a' : grey, { a: 0.5 - s * 0.018 });
        }
        // the line across the zone, our cart waiting short of the flames
        track(k, -110, 30, 60, -6, 0.1);
        cart(k, -12, 0.1, 9, Math.atan2(170, -36), RED);
        k.player(-8, 15, 2.0, { anim: 'idle', time: 0.2, wear: cap(RED) });
        k.player(-17, 7, 1.9, { anim: 'run', time: 0.5, wear: cap(RED) });
        k.player(24, -2, -1.6, { anim: 'run', time: 0.4, wear: cap(BLUE) });
        // the firebreak tank on its stand, the hose throwing water at the crossing
        var TX = -26, TZ = -6;
        k.box([TX, 2.3, TZ], [5.6, 4.6, 5.6], '#543923');
        k.shape('cyl', [TX, 7.6, TZ], [6, 6, 6], '#aab0b2');
        for (var r = 0; r < 3; r++) k.shape('cyl', [TX, 5.6 + r * 2, TZ], [6.2, 0.3, 6.2], '#80878a');
        k.box([TX, 8.6, TZ + 3.1], [4.4, 1.3, 0.3], '#d8301e');
        k.shape('cyl', [TX + 4, 2.2, TZ + 1], [2.4, 0.9, 2.4], '#d84a2a', { r: [0, 0, Math.PI / 2] });
        k.player(TX + 6, TZ + 3, 1.6, { anim: 'idle', time: 0.1, wear: cap(RED) });
        for (var w = 0; w < 22; w++) {
          var u = w / 21;
          k.shape('sph', [TX + 8 + u * 30, 5.0 + Math.sin(u * Math.PI) * 9 - u * 3, TZ + 4 + u * 4], [1.3 + u * 0.8, 1.3, 1.3 + u * 0.8],
                  '#8ac8ff', { a: 0.9, m: 'glass' });
        }
        k.shape('sph', [14, 1.2, 4], [7, 2.4, 6], '#d8ecff', { a: 0.5 });
        k.box([14, 0.1, 4], [20, 0.1, 12], '#2a3a4a', { a: 0.6 });
        // a ghost gum, a termite tower, a kangaroo, the great rock far off
        [[-26, -18, 1.1], [36, -34, 0.9], [-60, 10, 1.0]].forEach(function (gm) {
          var gx = gm[0], gz = gm[1], sc = gm[2];
          k.shape('cyl', [gx, 4.5 * sc, gz], [1.3 * sc, 9 * sc, 1.3 * sc], '#f4f0e6');
          k.shape('cyl', [gx + 1.6 * sc, 10 * sc, gz], [0.7, 5 * sc, 0.7], '#f4f0e6', { r: [0, 0, -0.6] });
          k.shape('sph', [gx + 3.2 * sc, 12.6 * sc, gz], [6 * sc, 3 * sc, 6 * sc], '#5e8044');
          k.shape('sph', [gx - 1.4 * sc, 11.6 * sc, gz + 1.0], [5.4 * sc, 2.8 * sc, 5.4 * sc], '#6a8c4a');
        });
        k.shape('cone', [-30, 3.5, 30], [4.4, 7, 4.4], '#b8582a');
        k.shape('cone', [40, 3.0, 26], [3.8, 6, 3.8], '#a84e24');
        for (var t2 = 0; t2 < 22; t2++) {
          var tx2 = -70 + (t2 * 37) % 120, tz2 = 40 - (t2 * 23) % 80;
          if (Math.abs(tx2 - 14) < 13) continue;
          k.shape('sph', [tx2, 0.4, tz2], [3.0, 1.4, 3.0], t2 % 3 ? '#b8a84a' : '#a2a88e');
        }
        // a big red kangaroo stopped to watch, side on
        var rx = -16, rz = 26;
        k.box([rx, 3.0, rz], [1.6, 3.2, 1.6], '#b0623e', { r: [0, 0.4, -0.35] });
        k.box([rx + 1.0, 5.0, rz + 0.3], [1.0, 1.0, 1.4], '#b0623e', { r: [0, 0.4, 0] });
        k.box([rx + 1.0, 5.9, rz], [0.3, 0.9, 0.4], '#b0623e');
        k.box([rx - 1.6, 1.0, rz - 0.6], [0.5, 0.5, 3.6], '#b0623e', { r: [0, 1.2, 0] });
        k.box([rx + 0.3, 0.6, rz], [0.6, 1.2, 2.0], '#8a4a30', { r: [0, 0.4, 0] });
        k.shape('sph', [-40, 10, -170], [200, 70, 70], '#c8481c');
        k.shape('sph', [50, 0, -180], [80, 40, 50], '#b8502a');
      }
    });
  }
})(window);
