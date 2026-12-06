/* Fauna: the animals, as creatures rather than props.

   Every world's sheep, cattle, horses, goats, pigs and birds come from
   here.  A creature is three things:

   * a body -- a jointed rig drawn with the rigs' Pen (static/js/game/rigs.js):
     four legs of two bones each, placed by inverse kinematics so the hooves
     plant on the ground and lift clear of it; a barrel, chest and rump; a
     neck and a head that look where the animal is looking; ears that flick,
     a tail that swishes; coats printed all the way round (wool, hair, hide
     patches, dapples, feathers).  A bird has an arm and a hand to each
     wing, a fanned tail, a head that snaps from one thing to the next.
   * a gait -- walk, trot, canter and gallop for the four-legged, each with
     its own footfall pattern, chosen by how fast the animal is going and
     stepped by the distance it covers, so feet never skate; a flap that
     drives down hard and recovers slowly; glides, soaring, a flare to land.
   * a mind -- what a herd does with its day (wander, graze, lie down and
     chew, stand and look about), worked out from the wall clock so that
     every screen sees the same sheep in the same place doing the same
     thing; and on top of that, what it does about you: an animal looks up
     when somebody comes near, edges off, and bolts if they keep coming,
     and the panic runs through the herd.  The infected scare them worse
     than people do; a shot sends them off.  Birds perch, forage, take off
     when startled, wheel about and come back to land.

   Fauna.Herd(spec, ctx, options) and Fauna.Flock(spec, ctx, options) are rig
   objects ({radius, update, draw, event}); a world's rig kinds return them.
   Fauna.quad(kind, seed) / Fauna.bird(kind, seed) make a single creature for
   something that moves it itself (a stampede, a race, a bronc), and
   Fauna.drive() + Fauna.draw() animate and draw it. */
(function (global) {
  'use strict';
  var Rigs = global.Rigs;
  if (!Rigs) return;
  var TAU = Math.PI * 2, PI = Math.PI;
  var frame = Rigs.frame, child = Rigs.child, point = Rigs.point;
  var hash = Rigs.hash, clamp = Rigs.clamp, approach = Rigs.approach;
  var approachAngle = Rigs.approachAngle;

  function lerp(a, b, k) { return a + (b - a) * k; }
  function smooth(k) { k = clamp(k, 0, 1); return k * k * (3 - 2 * k); }
  function wrap(a) { while (a > PI) a -= TAU; while (a < -PI) a += TAU; return a; }
  function h2(a, b) { return hash(a * 12.9898 + b * 78.233 + 0.5); }
  function pick(list, k) { return list[Math.floor(clamp(k, 0, 0.9999) * list.length)]; }
  function frac(x) { return x - Math.floor(x); }

  // ------------------------------------------------------------ colour
  function parse(hex) {
    var n = parseInt(String(hex).slice(1), 16);
    return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
  }
  function fmt(c) {
    var v = (1 << 24) | (clamp(Math.round(c[0]), 0, 255) << 16) |
      (clamp(Math.round(c[1]), 0, 255) << 8) | clamp(Math.round(c[2]), 0, 255);
    return '#' + v.toString(16).slice(1);
  }
  var shades = {};
  /* ``hex`` darkened (k < 0) or lightened (k > 0) by |k|. */
  function shade(hex, k) {
    var key = hex + '|' + k;
    if (shades[key]) return shades[key];
    var c = parse(hex), to = k < 0 ? 0 : 255, a = Math.abs(k);
    return (shades[key] = fmt([c[0] + (to - c[0]) * a, c[1] + (to - c[1]) * a, c[2] + (to - c[2]) * a]));
  }
  function mixHex(a, b, k) {
    var x = parse(a), y = parse(b);
    return fmt([lerp(x[0], y[0], k), lerp(x[1], y[1], k), lerp(x[2], y[2], k)]);
  }

  // ------------------------------------------------------------- coats
  /* Coats are printed over the whole surface of a part, mixed over its own
     colour by their alpha -- so one wool, one hair, one feather pattern
     serves every colour of animal.  Each is drawn tileable (a mark near an
     edge is drawn again across it) so the seam round a body never shows. */
  var T = global.Textures;
  function seeded(seed) {
    var s = seed % 2147483647;
    if (s <= 0) s += 2147483646;
    return function () { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; };
  }
  function tiled(S, x, y, r, fn) {
    for (var dx = -1; dx <= 1; dx++) {
      for (var dy = -1; dy <= 1; dy++) {
        var px = x + dx * S, py = y + dy * S;
        if (px + r < 0 || px - r > S || py + r < 0 || py - r > S) continue;
        fn(px, py);
      }
    }
  }
  function blob(c, rnd, S, x, y, r, style) {
    tiled(S, x, y, r * 1.6, function (px, py) {
      c.fillStyle = style;
      c.beginPath();
      c.arc(px, py, r, 0, TAU);
      for (var k = 0; k < 5; k++) {
        var a = rnd() * TAU, d = r * (0.5 + rnd() * 0.6);
        c.moveTo(px + Math.cos(a) * d + r * 0.7, py + Math.sin(a) * d);
        c.arc(px + Math.cos(a) * d, py + Math.sin(a) * d, r * (0.45 + rnd() * 0.4), 0, TAU);
      }
      c.fill();
    });
  }
  if (T && T.registerPainter) {
    var S = T.CELL || 128;
    T.registerPainter('fa_wool', function (c) {
      var rnd = seeded(71);
      c.clearRect(0, 0, S, S);
      for (var i = 0; i < 150; i++) {
        var x = rnd() * S, y = rnd() * S, r = 3.5 + rnd() * 6;
        tiled(S, x, y, r + 3, function (px, py) {
          c.fillStyle = 'rgba(40,30,20,0.17)';
          c.beginPath(); c.arc(px + 1.6, py + 2.2, r, 0, TAU); c.fill();
          c.fillStyle = 'rgba(255,255,250,0.26)';
          c.beginPath(); c.arc(px - 0.8, py - 1.0, r * 0.78, 0, TAU); c.fill();
        });
      }
      c.lineWidth = 1.3;
      for (i = 0; i < 110; i++) {
        var cx = rnd() * S, cy = rnd() * S, cr = 1.8 + rnd() * 2.6, a0 = rnd() * TAU;
        tiled(S, cx, cy, cr + 2, function (px, py) {
          c.strokeStyle = 'rgba(50,40,30,0.16)';
          c.beginPath(); c.arc(px, py, cr, a0, a0 + 3.6); c.stroke();
        });
      }
    });
    T.registerPainter('fa_hair', function (c) {
      var rnd = seeded(29);
      c.clearRect(0, 0, S, S);
      c.lineWidth = 1;
      for (var i = 0; i < 520; i++) {
        var x = rnd() * S, y = rnd() * S, len = 3 + rnd() * 6, a = PI / 2 + (rnd() - 0.5) * 0.7;
        var dark = rnd() < 0.6;
        tiled(S, x, y, len + 1, function (px, py) {
          c.strokeStyle = dark ? 'rgba(0,0,0,0.12)' : 'rgba(255,255,255,0.09)';
          c.beginPath(); c.moveTo(px, py); c.lineTo(px + Math.cos(a) * len, py + Math.sin(a) * len); c.stroke();
        });
      }
    });
    T.registerPainter('fa_dapple', function (c) {
      var rnd = seeded(53);
      c.clearRect(0, 0, S, S);
      for (var i = 0; i < 46; i++) {
        var x = rnd() * S, y = rnd() * S, r = 3 + rnd() * 5;
        tiled(S, x, y, r + 2, function (px, py) {
          c.strokeStyle = 'rgba(255,255,255,0.30)'; c.lineWidth = 2.2;
          c.beginPath(); c.arc(px, py, r, 0, TAU); c.stroke();
          c.fillStyle = 'rgba(0,0,0,0.05)';
          c.beginPath(); c.arc(px, py, r * 0.7, 0, TAU); c.fill();
        });
      }
      for (i = 0; i < 260; i++) {
        var hx = rnd() * S, hy = rnd() * S;
        tiled(S, hx, hy, 6, function (px, py) {
          c.strokeStyle = 'rgba(0,0,0,0.08)'; c.lineWidth = 1;
          c.beginPath(); c.moveTo(px, py); c.lineTo(px + 1, py + 5); c.stroke();
        });
      }
    });
    // white patches over a dark coat: three different cows' worth
    [11, 23, 37].forEach(function (seed, k) {
      T.registerPainter('fa_patch' + (k + 1), function (c) {
        var rnd = seeded(seed);
        c.clearRect(0, 0, S, S);
        for (var i = 0; i < 7; i++) {
          blob(c, rnd, S, rnd() * S, rnd() * S, 8 + rnd() * 14, 'rgba(246,242,234,0.97)');
        }
        for (i = 0; i < 260; i++) {
          var x = rnd() * S, y = rnd() * S;
          c.strokeStyle = 'rgba(0,0,0,0.06)'; c.lineWidth = 1;
          c.beginPath(); c.moveTo(x, y); c.lineTo(x + 0.6, y + 4); c.stroke();
        }
      });
    });
    // dark spots over a light coat (a spotted pig, a paint horse)
    T.registerPainter('fa_spots', function (c) {
      var rnd = seeded(83);
      c.clearRect(0, 0, S, S);
      for (var i = 0; i < 9; i++) blob(c, rnd, S, rnd() * S, rnd() * S, 6 + rnd() * 9, 'rgba(36,28,24,0.92)');
    });
    T.registerPainter('fa_brindle', function (c) {
      var rnd = seeded(41);
      c.clearRect(0, 0, S, S);
      c.lineWidth = 3;
      for (var i = 0; i < 26; i++) {
        var x = rnd() * S, w = 0.5 + rnd();
        c.strokeStyle = 'rgba(20,12,8,0.32)';
        for (var dx = -S; dx <= S; dx += S) {
          c.beginPath();
          for (var y = 0; y <= S; y += 8) {
            var px = x + dx + Math.sin(y * 0.09 + i) * 5 * w;
            if (y === 0) c.moveTo(px, y); else c.lineTo(px, y);
          }
          c.stroke();
        }
      }
    });
    // a giraffe's network: chestnut patches, cream lines between them
    T.registerPainter('fa_giraffe', function (c) {
      var rnd = seeded(97);
      c.clearRect(0, 0, S, S);
      for (var gy = 0; gy < 6; gy++) {
        for (var gx = 0; gx < 6; gx++) {
          var x = (gx + 0.5 + (gy % 2) * 0.5) * S / 6 + (rnd() - 0.5) * 6, y = (gy + 0.5) * S / 6 + (rnd() - 0.5) * 6;
          var r = S / 6 * 0.42;
          tiled(S, x, y, r * 1.4, function (px, py) {
            c.fillStyle = 'rgba(122,70,30,0.95)';
            c.beginPath();
            for (var k = 0; k < 7; k++) {
              var a = k / 7 * TAU + rnd() * 0.3, rr = r * (0.8 + rnd() * 0.35);
              if (k === 0) c.moveTo(px + Math.cos(a) * rr, py + Math.sin(a) * rr);
              else c.lineTo(px + Math.cos(a) * rr, py + Math.sin(a) * rr);
            }
            c.closePath(); c.fill();
          });
        }
      }
    });
    T.registerPainter('fa_feather', function (c) {
      c.clearRect(0, 0, S, S);
      for (var row = 0; row < 15; row++) {
        for (var col = -1; col < 15; col++) {
          var x = col * 10 + (row % 2) * 5, y = row * 9;
          c.strokeStyle = 'rgba(0,0,0,0.22)'; c.lineWidth = 1.4;
          c.beginPath(); c.arc(x, y, 6, 0.15, PI - 0.15); c.stroke();
          c.strokeStyle = 'rgba(255,255,255,0.14)'; c.lineWidth = 1;
          c.beginPath(); c.arc(x, y - 1.5, 4.2, 0.4, PI - 0.4); c.stroke();
        }
      }
    });
  }

  // ------------------------------------------------------------ calls
  var GA = global.GameAudio;
  if (GA && GA.register) {
    GA.register('fa_neigh', function (vol) {
      for (var i = 0; i < 11; i++) {
        (function (k) {
          this.later(k * 52, function () {
            var f = 980 - k * 52 + (k % 2) * 110;
            this.tone({ type: 'sawtooth', freq: f, freqEnd: f * 0.92, dur: 0.07, gain: 0.05 * vol * (1 - k * 0.05) });
          });
        }).call(this, i);
      }
      this.later(620, function () { this.noise({ filter: 'bandpass', freq: 700, freqEnd: 300, dur: 0.35, gain: 0.06 * vol }); });
    });
    GA.register('fa_snort', function (vol) {
      this.noise({ filter: 'lowpass', freq: 1100, freqEnd: 260, dur: 0.28, gain: 0.14 * vol });
      this.tone({ type: 'sawtooth', freq: 90, freqEnd: 60, dur: 0.2, gain: 0.05 * vol });
    });
    GA.register('fa_baa', function (vol) {
      for (var i = 0; i < 9; i++) {
        (function (k) {
          this.later(k * 58, function () {
            this.tone({ type: 'sawtooth', freq: k % 2 ? 330 : 372, freqEnd: k % 2 ? 320 : 350, dur: 0.065,
                        gain: 0.05 * vol * (k < 2 ? 0.6 : 1) });
          });
        }).call(this, i);
      }
      this.noise({ filter: 'bandpass', freq: 900, dur: 0.5, gain: 0.025 * vol });
    });
    GA.register('fa_moo', function (vol) {
      this.tone({ type: 'sawtooth', freq: 150, freqEnd: 112, dur: 1.1, gain: 0.09 * vol });
      this.tone({ type: 'square', freq: 75, freqEnd: 58, dur: 1.1, gain: 0.04 * vol });
    });
    GA.register('fa_oink', function (vol) {
      for (var i = 0; i < 2; i++) {
        this.later(i * 170, function () {
          this.tone({ type: 'square', freq: 210, freqEnd: 120, dur: 0.12, gain: 0.06 * vol });
          this.noise({ filter: 'bandpass', freq: 600, dur: 0.1, gain: 0.05 * vol });
        });
      }
    });
    GA.register('fa_cluck', function (vol) {
      for (var i = 0; i < 3; i++) {
        this.later(i * 110 + (i === 2 ? 120 : 0), function () {
          this.tone({ type: 'square', freq: 620, freqEnd: 430, dur: 0.06, gain: 0.05 * vol });
        });
      }
    });
    GA.register('fa_crow', function (vol) {
      var notes = [[520, 560, 0.12], [700, 760, 0.14], [820, 900, 0.32], [760, 520, 0.45]];
      var at = 0;
      notes.forEach(function (n) {
        this.later(at, function () { this.tone({ type: 'sawtooth', freq: n[0], freqEnd: n[1], dur: n[2], gain: 0.05 * vol }); });
        at += n[2] * 1000 + 30;
      }, this);
    });
    GA.register('fa_coo', function (vol) {
      this.tone({ type: 'sine', freq: 360, freqEnd: 300, dur: 0.32, gain: 0.07 * vol });
      this.later(380, function () { this.tone({ type: 'sine', freq: 330, freqEnd: 290, dur: 0.5, gain: 0.06 * vol }); });
    });
    GA.register('fa_quack', function (vol) {
      for (var i = 0; i < 3; i++) {
        this.later(i * 150, function () {
          this.tone({ type: 'sawtooth', freq: 460, freqEnd: 260, dur: 0.12, gain: 0.05 * vol });
          this.noise({ filter: 'bandpass', freq: 1400, dur: 0.1, gain: 0.03 * vol });
        });
      }
    });
    GA.register('fa_caw', function (vol) {
      for (var i = 0; i < 2; i++) {
        this.later(i * 260, function () {
          this.tone({ type: 'sawtooth', freq: 720, freqEnd: 480, dur: 0.2, gain: 0.05 * vol });
          this.noise({ filter: 'bandpass', freq: 1800, dur: 0.18, gain: 0.04 * vol });
        });
      }
    });
    GA.register('fa_gull', function (vol) {
      for (var i = 0; i < 3; i++) {
        this.later(i * 220, function () { this.tone({ type: 'sine', freq: 1250, freqEnd: 720, dur: 0.2, gain: 0.05 * vol }); });
      }
    });
    GA.register('fa_trumpet', function (vol) {
      for (var i = 0; i < 8; i++) {
        (function (k) {
          this.later(k * 70, function () {
            var f = 420 + k * 70 + (k % 2) * 60;
            this.tone({ type: 'sawtooth', freq: f, freqEnd: f * 1.05, dur: 0.09, gain: 0.07 * vol });
          });
        }).call(this, i);
      }
      this.later(560, function () { this.tone({ type: 'sawtooth', freq: 980, freqEnd: 760, dur: 0.5, gain: 0.07 * vol }); });
    });
    GA.register('fa_roar', function (vol) {
      this.tone({ type: 'sawtooth', freq: 150, freqEnd: 70, dur: 1.4, gain: 0.12 * vol });
      this.noise({ filter: 'lowpass', freq: 700, freqEnd: 150, dur: 1.4, gain: 0.14 * vol });
    });
    GA.register('fa_flap', function (vol) {
      for (var i = 0; i < 6; i++) {
        this.later(i * 70, function () { this.noise({ filter: 'highpass', freq: 1600, dur: 0.05, gain: 0.08 * vol }); });
      }
    });
  }

  // ===================================================== the four-legged
  /* Each kind's build, in its own units (the avatar stands about 6 tall);
     a creature is drawn at a size picked from ``k``.  body: the barrel's
     width, height and length, its centre ``bodyY`` up; legs hang from
     ``legTop`` (the height of shoulder and hip joints) at +-legX across and
     frontZ / hindZ along; neck: where it leaves the body (relative to the
     barrel's centre), how long, how thick and how far it leans forward at
     rest; head: length, width, height.  Speeds are units a second:
     ``walk`` an amble, ``run`` a flat-out flight.  ``flee`` is how close
     somebody gets before it moves off, ``alert`` before it looks up. */
  var QUAD = {
    sheep: {
      k: [0.92, 1.08], walk: 2.3, trot: 5.2, run: 10.5, flee: 15, alert: 28, freq: 1.3,
      body: [2.15, 1.95, 3.1], bodyY: 2.5, legTop: 2.05, legX: 0.56, frontZ: 1.0, hindZ: -0.95,
      legW: 0.3, hoof: 0.2, neck: { at: [0, 0.5, 1.3], len: 0.75, w: 0.95, tilt: 0.85 },
      head: { len: 1.15, w: 0.72, h: 0.8 }, ears: 'side', earLen: 0.62, tail: 'puff', wool: true,
      coats: ['#ece6d8', '#f2eee4', '#e6dece', '#ddd3bf', '#efe7d2', '#ece6d8', '#3a3430'],
      faces: ['#1f1c1b', '#26211e', '#ebe3d3', '#1f1c1b'], hoofColour: '#1a1716',
      horns: { chance: 0.18, type: 'curl', colour: '#d6c6a0' }, call: 'fa_baa', lie: 0.22, graze: 0.6
    },
    goat: {
      k: [0.9, 1.08], walk: 2.4, trot: 5.6, run: 11.5, flee: 13, alert: 26, freq: 1.35,
      body: [1.7, 1.75, 3.0], bodyY: 2.8, legTop: 2.35, legX: 0.48, frontZ: 1.0, hindZ: -0.95,
      legW: 0.26, hoof: 0.18, neck: { at: [0, 0.45, 1.3], len: 1.0, w: 0.7, tilt: 0.55 },
      head: { len: 1.25, w: 0.62, h: 0.72 }, ears: 'side', earLen: 0.6, tail: 'flag', beard: true,
      coats: ['#f2ede4', '#8a6a4a', '#2a2420', '#c8a87a', '#e8e0d0', '#6a4a32'], decal: 'fa_hair',
      horns: { chance: 0.75, type: 'goat', colour: '#8a7a62' }, call: 'fa_baa', lie: 0.15, graze: 0.55
    },
    cow: {
      k: [0.95, 1.08], walk: 2.1, trot: 4.6, run: 9.5, flee: 11, alert: 24, freq: 0.95,
      body: [2.55, 2.55, 5.4], bodyY: 3.85, legTop: 2.75, legX: 0.82, frontZ: 1.85, hindZ: -1.9,
      legW: 0.5, hoof: 0.3, neck: { at: [0, 0.55, 2.35], len: 1.25, w: 1.35, tilt: 1.12 },
      head: { len: 1.85, w: 1.15, h: 1.15 }, ears: 'side', earLen: 0.85, tail: 'tassel', dewlap: true,
      udder: true, coats: ['#1e1a18', '#f4efe6', '#6a3a22', '#2a2422'], patches: true,
      horns: { chance: 0.35, type: 'short', colour: '#e8dcc0' }, call: 'fa_moo', lie: 0.25, graze: 0.62
    },
    longhorn: {
      k: [0.92, 1.1], walk: 2.2, trot: 5.0, run: 13, flee: 12, alert: 26, freq: 0.95,
      body: [2.45, 2.45, 5.5], bodyY: 3.8, legTop: 2.8, legX: 0.8, frontZ: 1.9, hindZ: -1.95,
      legW: 0.47, hoof: 0.3, neck: { at: [0, 0.55, 2.4], len: 1.25, w: 1.3, tilt: 1.1 },
      head: { len: 1.9, w: 1.1, h: 1.15 }, ears: 'side', earLen: 0.8, tail: 'tassel', dewlap: true,
      coats: ['#8a4a2a', '#a8582e', '#6a3a22', '#c88a50', '#e8dcc6', '#2a2220', '#7a2e1e', '#b89a72'],
      patches: 0.45, brindle: 0.15,
      horns: { chance: 1, type: 'longhorn', colour: '#ece0c4' }, call: 'fa_moo', lie: 0.2, graze: 0.6
    },
    bull: {
      k: [1.08, 1.18], walk: 1.9, trot: 4.4, run: 11, flee: 0, alert: 26, freq: 0.9,
      body: [2.9, 2.8, 5.6], bodyY: 3.95, legTop: 2.75, legX: 0.9, frontZ: 1.9, hindZ: -1.95,
      legW: 0.58, hoof: 0.32, neck: { at: [0, 0.75, 2.45], len: 1.05, w: 1.8, tilt: 1.2 },
      head: { len: 1.85, w: 1.35, h: 1.3 }, ears: 'side', earLen: 0.8, tail: 'tassel', dewlap: true, hump: true,
      noseRing: true, coats: ['#2a2220', '#5a2e1c', '#1a1614', '#8a5232'],
      horns: { chance: 1, type: 'bull', colour: '#e8dcc0' }, call: 'fa_moo', lie: 0.1, graze: 0.5
    },
    horse: {
      k: [0.95, 1.06], walk: 2.6, trot: 6.5, canter: 11, run: 19, flee: 13, alert: 30, freq: 0.95,
      body: [2.15, 2.4, 5.2], bodyY: 4.75, legTop: 3.85, legX: 0.62, frontZ: 1.9, hindZ: -1.85,
      legW: 0.4, hoof: 0.34, neck: { at: [0, 0.6, 2.3], len: 2.45, w: 1.0, tilt: 0.62 },
      head: { len: 2.25, w: 0.85, h: 0.95 }, ears: 'up', earLen: 0.55, tail: 'hair', mane: true,
      coats: ['#6a3a1e', '#8a4a24', '#2a201c', '#b8b2a8', '#c8a060', '#a06a3a', '#4a2e1e', '#d8d2c8'],
      decal: 'fa_hair', call: 'fa_neigh', lie: 0.04, graze: 0.55
    },
    deer: {
      k: [0.95, 1.05], walk: 2.4, trot: 6, canter: 10, run: 15, flee: 14, alert: 30, freq: 1.0,
      body: [1.9, 2.1, 4.4], bodyY: 3.9, legTop: 3.2, legX: 0.55, frontZ: 1.55, hindZ: -1.5, legW: 0.36, hoof: 0.3,
      neck: { at: [0, 0.55, 1.95], len: 1.6, w: 0.95, tilt: 0.55 }, head: { len: 1.6, w: 0.8, h: 0.85 },
      ears: 'up', earLen: 0.6, tail: 'flag', antlers: true, ruff: '#e2d6c2', decal: 'fa_hair',
      coats: ['#7a5a3e', '#8a6a4a', '#6a4e36'], call: null, lie: 0.15, graze: 0.55
    },
    giraffe: {
      k: [0.95, 1.05], walk: 2.6, trot: 6, canter: 10, run: 16, flee: 9, alert: 34, freq: 0.75,
      body: [2.3, 2.6, 5.0], bodyY: 7.9, legTop: 7.0, hindTop: 6.2, legX: 0.7, frontZ: 1.75, hindZ: -1.7, legW: 0.45,
      hoof: 0.35, neck: { at: [0, 0.9, 2.2], len: 6.6, w: 0.9, tilt: 0.36 }, head: { len: 2.0, w: 0.85, h: 0.9 },
      ears: 'up', earLen: 0.6, tail: 'tassel', ossicones: true, mane: 'short', decal: 'fa_giraffe',
      coats: ['#ead2a0', '#e2c890'], call: null, lie: 0.02, graze: 0
    },
    elephant: {
      k: [0.96, 1.04], walk: 2.0, trot: 4.5, run: 7, flee: 6, alert: 30, freq: 0.7,
      body: [4.4, 4.6, 7.0], bodyY: 7.2, legTop: 5.4, legX: 1.35, frontZ: 2.3, hindZ: -2.3, legW: 1.25, hoof: 0.5,
      neck: { at: [0, 0.9, 3.0], len: 0.8, w: 3.0, tilt: 1.2 }, head: { len: 3.0, w: 3.0, h: 3.2 },
      ears: 'fan', earLen: 3.0, tail: 'tassel', trunk: true, tusks: true, decal: 'fa_hair', hoofColour: '#5a5a5e',
      coats: ['#8a8a8e', '#7a7a80', '#8e8a86'], call: 'fa_trumpet', lie: 0.01, graze: 0.35
    },
    lion: {
      k: [0.95, 1.05], walk: 2.4, trot: 5, canter: 9, run: 16, flee: 0, alert: 30, freq: 1.1,
      body: [1.75, 1.75, 5.0], bodyY: 2.75, legTop: 2.35, legX: 0.52, frontZ: 1.75, hindZ: -1.75, legW: 0.48, hoof: 0.24,
      neck: { at: [0, 0.35, 2.2], len: 0.9, w: 1.2, tilt: 1.2 }, head: { len: 1.55, w: 1.15, h: 1.0 },
      ears: 'round', earLen: 0.3, tail: 'long', feline: true, decal: 'fa_hair', hoofColour: '#5a4430',
      coats: ['#c8a060', '#d4ac6a', '#bc9658'], call: 'fa_roar', lie: 0.4, graze: 0
    },
    panda: {
      k: [1, 1], walk: 1.6, trot: 3.5, run: 6, flee: 0, alert: 25, freq: 1.0,
      body: [2.6, 2.6, 4.0], bodyY: 2.9, legTop: 2.1, legX: 0.75, frontZ: 1.3, hindZ: -1.3, legW: 0.7, hoof: 0.3,
      neck: { at: [0, 0.5, 1.7], len: 0.6, w: 1.6, tilt: 1.3 }, head: { len: 1.6, w: 1.8, h: 1.6 },
      ears: 'round', earLen: 0.55, tail: 'puff', panda: true, decal: 'fa_hair', hoofColour: '#1a1a1e',
      coats: ['#f2f0ea'], call: null, lie: 0.3, graze: 0.4
    },
    pig: {
      k: [0.9, 1.12], walk: 1.9, trot: 4.4, run: 8.5, flee: 10, alert: 20, freq: 1.45,
      body: [2.0, 1.9, 3.6], bodyY: 1.85, legTop: 1.25, legX: 0.6, frontZ: 1.15, hindZ: -1.15,
      legW: 0.36, hoof: 0.16, neck: { at: [0, 0.1, 1.55], len: 0.35, w: 1.3, tilt: 1.4 },
      head: { len: 1.15, w: 1.1, h: 1.0 }, ears: 'flop', earLen: 0.7, tail: 'curl', snout: true,
      coats: ['#f2b8a8', '#eaa898', '#f4c4b4', '#2a2422', '#e8c0a8'], spots: 0.2,
      call: 'fa_oink', lie: 0.3, graze: 0.7
    }
  };

  var HORSE_MANES = { '#6a3a1e': '#1a1412', '#8a4a24': '#1a1412', '#2a201c': '#141010', '#b8b2a8': '#e8e4dc',
                      '#c8a060': '#f2ead0', '#a06a3a': '#e0c890', '#4a2e1e': '#1a1412', '#d8d2c8': '#f2eee8' };

  /* One animal's looks, fixed by its seed: size, coat, markings, horns. */
  function quad(kind, seed, over) {
    var D = QUAD[kind] || QUAD.sheep;
    over = over || {};
    function r(n) { return h2(seed, n); }
    var A = { type: 'quad', kind: kind, D: D, seed: seed };
    A.k = lerp(D.k[0], D.k[1], r(1)) * (over.scale || 1);
    A.coat = over.coat || pick(D.coats, r(2));
    A.dec = D.decal || null;
    if (D.wool) A.dec = 'fa_wool';
    if (D.patches && (D.patches === true || r(3) < D.patches)) {
      A.dec = 'fa_patch' + (1 + Math.floor(r(4) * 3));
      if (kind === 'cow') A.coat = r(5) < 0.8 ? '#1e1a18' : '#6a3a22';
    } else if (D.brindle && r(6) < D.brindle) {
      A.dec = 'fa_brindle';
    } else if (D.spots && r(7) < D.spots) {
      A.dec = 'fa_spots';
    }
    if (kind === 'horse' && r(8) < 0.18) A.dec = 'fa_dapple';
    if (kind === 'horse' && r(9) < 0.14) { A.dec = 'fa_spots'; A.coat = '#ece6da'; }
    A.face = D.faces ? pick(D.faces, r(10)) : A.coat;
    A.legs = D.wool ? A.face : A.coat;
    A.hoofColour = D.hoofColour || (kind === 'pig' ? shade(A.coat, -0.35) : '#2a2420');
    A.muzzle = kind === 'pig' ? shade(A.coat, -0.08) :
      (kind === 'horse' ? shade(A.coat, -0.35) : (D.wool ? shade(A.face, 0.12) : mixHex(A.coat, '#c8a890', 0.5)));
    A.mane = kind === 'horse' ? (HORSE_MANES[A.coat] || '#1a1412') : shade(A.coat, -0.3);
    A.points = kind === 'horse' && (A.coat === '#6a3a1e' || A.coat === '#8a4a24' || A.coat === '#c8a060');
    A.socks = kind === 'horse' ? [r(11) < 0.3, r(12) < 0.3, r(13) < 0.4, r(14) < 0.4] : null;
    A.blaze = kind === 'horse' && r(15) < 0.45;
    A.horns = null;
    if (D.horns && (over.horns || r(16) < D.horns.chance) && over.horns !== false) {
      A.horns = { type: D.horns.type, colour: D.horns.colour, len: 0.8 + r(17) * 0.5 };
      if (D.horns.type === 'longhorn') A.horns.len = 1.9 + r(18) * 1.7;
    }
    if (D.panda) { A.legs = '#1a1a1e'; A.face = A.coat; A.mane = null; }
    if (D.feline) { A.mane = over.mane === false ? null : (over.mane ? '#6a3a1a' : null); A.muzzle = '#f2e6cc'; }
    if (kind === 'giraffe') A.mane = '#7a4a22';
    if (kind === 'elephant') A.muzzle = shade(A.coat, -0.06);
    if (kind === 'deer') { A.muzzle = '#3a2a1e'; A.redNose = !!over.redNose; }
    A.calls = D.call;
    A.tack = !!over.tack;
    A.rider = over.rider || null;
    if (over.silks) A.silks = over.silks;
    return A;
  }

  // ------------------------------------------------------------ gaits
  /* Footfalls, legs in the order LF, RF, LH, RH: when in its cycle each
     foot comes down (``off``), how much of the cycle it spends on the
     ground (``duty``), how high it lifts and how the body rides it. */
  var GAITS = {
    walk:   { duty: 0.66, off: [0.25, 0.75, 0.0, 0.5], lift: 0.16, bob: 0.05, pitch: 0.0, mult: 1.0 },
    trot:   { duty: 0.5, off: [0.0, 0.5, 0.5, 0.0], lift: 0.26, bob: 0.09, pitch: 0.0, mult: 1.45 },
    canter: { duty: 0.42, off: [0.3, 0.55, 0.0, 0.3], lift: 0.32, bob: 0.06, pitch: 0.05, mult: 1.6 },
    gallop: { duty: 0.36, off: [0.45, 0.55, 0.0, 0.1], lift: 0.36, bob: 0.06, pitch: 0.08, mult: 2.0 }
  };
  function gaitFor(D, speed, prev) {
    var walkTop = (D.walk + D.trot) * 0.5, trotTop = D.canter ? (D.trot + D.canter) * 0.5 : (D.trot + D.run) * 0.5;
    var canterTop = D.canter ? (D.canter + D.run) * 0.5 : 1e9;
    var g = speed < walkTop ? 'walk' : speed < trotTop ? 'trot' : (speed < canterTop ? 'canter' : 'gallop');
    if (!D.canter && g === 'canter') g = 'gallop';
    return g;
  }

  /* Two-bone leg: the angles (from straight down, + forward) of the upper
     and lower bones that put the foot at (dz, dy) from the joint.  A front
     leg's knee bends forward of the line, a hind leg's hock behind it. */
  function ik(dz, dy, u, l, front) {
    var d = Math.sqrt(dz * dz + dy * dy);
    d = clamp(d, Math.abs(u - l) + 0.02, u + l - 0.002);
    var phi = Math.atan2(dz, -dy);
    var a = Math.acos(clamp((u * u + d * d - l * l) / (2 * u * d), -1, 1));
    var tu = front ? phi + a : phi - a;
    var kz = u * Math.sin(tu), ky = -u * Math.cos(tu);
    var tl = Math.atan2(dz - kz, -(dy - ky));
    return [tu, tl];
  }

  function newState(pos, yaw, seed) {
    return {
      pos: pos.slice(), yaw: yaw || 0, speed: 0, vx: 0, vz: 0, turn: 0, phase: h2(seed, 31), gait: 'walk',
      bob: 0, pitch: 0, roll: 0, graze: 0, lie: 0, alert: 0, lookYaw: 0, lookPitch: 0,
      ear: [0, 0], earAt: 0, tail: h2(seed, 33) * 10, swish: 0, blink: 0, blinkAt: h2(seed, 34) * 4,
      chew: 0, breath: 1, pant: 0, hop: 0, extraPitch: 0, kick: 0, seed: seed, t: 0, flight: 0
    };
  }

  /* Move an animal to ``pos`` (on the ground) this frame and let it work
     out the rest: how fast it is going, which way it faces, which gait,
     where its feet are.  ``want``: graze/lie (0..1 how much it wants to),
     look (a world point to look at, or null), alert (0..1), face (a yaw to
     turn to when standing). */
  function drive(A, S, pos, dt, t, want) {
    var D = A.D;
    want = want || {};
    dt = Math.max(1e-4, Math.min(dt, 0.1));
    var dx = pos[0] - S.pos[0], dz = pos[2] - S.pos[2];
    var vx = dx / dt, vz = dz / dt;
    if (dx * dx + dz * dz > 400) { vx = 0; vz = 0; }        // a jump (respawn): no gallop for it
    S.vx = approach(S.vx, vx, 8, dt);
    S.vz = approach(S.vz, vz, 8, dt);
    S.pos[0] = pos[0]; S.pos[1] = pos[1]; S.pos[2] = pos[2];
    var speed = Math.hypot(S.vx, S.vz);
    S.speed = speed;
    var prevYaw = S.yaw;
    if (speed > 0.35) {
      S.yaw = approachAngle(S.yaw, Math.atan2(S.vx, S.vz), clamp(2 + speed * 0.4, 2, 9), dt);
    } else if (want.face !== undefined && want.face !== null) {
      S.yaw = approachAngle(S.yaw, want.face, 0.8, dt);
    }
    S.turn = approach(S.turn, wrap(S.yaw - prevYaw) / dt, 6, dt);
    // the gait, and the feet's cycle stepped by the ground covered
    var g = gaitFor(D, speed, S.gait);
    S.gait = g;
    var G = GAITS[g];
    var f = D.freq * G.mult / Math.sqrt(A.k);
    var ref = g === 'walk' ? D.walk : g === 'trot' ? D.trot : g === 'canter' ? D.canter : D.run;
    f *= clamp(speed / ref, 0.55, 1.35);
    if (speed < 0.12) f = 0;
    S.freq = f;
    S.phase = frac(S.phase + f * dt);
    var moving = clamp(speed / Math.max(0.6, D.walk * 0.6), 0, 1);
    S.stride = speed > 0.12 ? Math.min(speed * G.duty / Math.max(f, 0.3), D.legTop * 1.25) : 0;
    var u = S.phase;
    var bob = g === 'walk' || g === 'trot' ? -G.bob * Math.cos(4 * PI * u) : G.bob * Math.sin(TAU * u + 0.6);
    S.bob = approach(S.bob, bob * moving * D.legTop, 12, dt);
    var pitch = G.pitch * Math.sin(TAU * u) * moving;
    S.pitch = approach(S.pitch, pitch + (S.extraPitch || 0) + S.graze * 0.05, 10, dt);
    S.roll = approach(S.roll, clamp(-S.turn * speed * 0.012, -0.14, 0.14), 6, dt);
    // what it is doing with its head
    var calm = 1 - clamp(want.alert || 0, 0, 1);
    S.alert = approach(S.alert, want.alert || 0, 3, dt);
    S.graze = approach(S.graze, speed < 0.6 ? (want.graze || 0) * calm : 0, 1.6, dt);
    S.lie = approach(S.lie, speed < 0.2 ? (want.lie || 0) * calm : 0, 0.7, dt);
    var ly = 0, lp = 0;
    if (want.look) {
      var tx = want.look[0] - S.pos[0], tz = want.look[2] - S.pos[2];
      ly = clamp(wrap(Math.atan2(tx, tz) - S.yaw), -1.3, 1.3);
      lp = clamp(Math.atan2((want.look[1] || 0) - S.pos[1] - D.bodyY * A.k, Math.hypot(tx, tz) + 1), -0.4, 0.5);
    } else {
      // idle looking about: a new spot every few seconds
      var slot = Math.floor(t / 3.2 + h2(S.seed, 40) * 5);
      ly = (h2(S.seed, slot) - 0.5) * 1.4 * (1 - S.graze);
      lp = (h2(S.seed + 1, slot) - 0.5) * 0.3;
    }
    S.lookYaw = approachAngle(S.lookYaw, ly, want.look ? 5 : 2, dt);
    S.lookPitch = approach(S.lookPitch, lp, 3, dt);
    // ears, tail, eyes, breath
    if (t > S.earAt) {
      S.earAt = t + 1.2 + h2(S.seed, Math.floor(t)) * 5;
      S.earFlick = t;
      S.earSide = h2(S.seed + 2, Math.floor(t)) < 0.5 ? 0 : 1;
    }
    if (t > S.blinkAt) { S.blinkAt = t + 2.5 + h2(S.seed + 3, Math.floor(t)) * 4; S.blinkFrom = t; }
    S.blink = S.blinkFrom && t - S.blinkFrom < 0.14 ? 1 : 0;
    S.pant = approach(S.pant, speed > D.trot ? 1 : 0, speed > D.trot ? 1.5 : 0.25, dt);
    S.breath = 1 + Math.sin(t * (1.6 + S.pant * 4) + S.seed) * (0.012 + S.pant * 0.02);
    S.chew = S.graze > 0.5 || S.lie > 0.5 ? Math.abs(Math.sin(t * 5.5 + S.seed)) : 0;
    S.t = t;
  }

  // ------------------------------------------------------------ drawing
  function toLocal(F, p) {
    var dx = p[0] - F.p[0], dy = p[1] - F.p[1], dz = p[2] - F.p[2], r = F.r;
    return [(r[0] * dx + r[3] * dy + r[6] * dz) / F.s, (r[1] * dx + r[4] * dy + r[7] * dz) / F.s,
            (r[2] * dx + r[5] * dy + r[8] * dz) / F.s];
  }

  /* Every creature is built of blocks -- boxes, nothing rounder -- like
     everything else in the world: a barrel of a body with its shoulders and
     haunches standing proud of it, legs of a thigh, a knee and a cannon on
     a hoof, a skull and a muzzle, flat ears, horns stepped out of short
     blocks.  The coats are printed all the way round each block.  Blocks
     that overlap never share a face (each is a hair bigger or smaller than
     the one it meets), so nothing shimmers where they join. */
  function bx(pen, f, at, size, colour, o) { pen.part(f, 'box', at, size, colour, o); }

  /* A block from world point a to b, ``w`` thick, run a little past both
     ends so a chain of them (a horn, a far-off leg) has no gaps at its
     bends. */
  function brod(pen, a, b, w, colour, o) {
    var dx = b[0] - a[0], dy = b[1] - a[1], dz = b[2] - a[2];
    var len = Math.sqrt(dx * dx + dy * dy + dz * dz);
    if (len < 1e-4) return;
    var e = Math.min(w * 0.35, len * 0.25) / len;
    pen.rod([a[0] - dx * e, a[1] - dy * e, a[2] - dz * e], [b[0] + dx * e, b[1] + dy * e, b[2] + dz * e],
            w, colour, o, 'box');
  }

  /* A horn, a tusk, an antler: a tapering chain of blocks through ``pts``
     (head-frame points). */
  function horn(pen, H, pts, w0, w1, colour, tip) {
    for (var i = 0; i < pts.length - 1; i++) {
      var k = i / Math.max(1, pts.length - 2);
      var last = i === pts.length - 2;
      brod(pen, point(H, pts[i]), point(H, pts[i + 1]), lerp(w0, w1, k) * H.s, last && tip ? tip : colour);
    }
  }

  function hornPoints(type, side, hw, hh, hl, len) {
    var p = [], x, y, z, i;
    if (type === 'longhorn') {
      x = side * hw * 0.42; y = hh * 0.38; z = -hl * 0.12;
      p.push([x, y, z]);
      var seg = len / 4;
      var el = [-0.12, -0.02, 0.32, 0.85], fw = [0.12, 0.16, 0.22, 0.32];
      for (i = 0; i < 4; i++) {
        x += side * Math.cos(el[i]) * Math.cos(fw[i]) * seg;
        y += Math.sin(el[i]) * seg;
        z += Math.cos(el[i]) * Math.sin(fw[i]) * seg;
        p.push([x, y, z]);
      }
    } else if (type === 'curl') {
      // a ram's horn: up from the poll, back, down round the ear, forward
      var cx = side * hw * 0.55, cy = hh * 0.22, cz = -hl * 0.2;
      for (i = 0; i <= 7; i++) {
        var a = -0.6 + i * 0.82, rr = 0.42 * len * (1 - i * 0.07);
        p.push([cx + side * i * 0.05 * len, cy + Math.cos(a) * rr, cz - Math.sin(a) * rr]);
      }
    } else if (type === 'goat') {
      x = side * hw * 0.25; y = hh * 0.42; z = -hl * 0.05;
      p.push([x, y, z]);
      for (i = 0; i < 4; i++) {
        var b = 0.5 + i * 0.32;
        x += side * 0.08 * len; y += Math.cos(b) * 0.3 * len; z -= Math.sin(b) * 0.3 * len;
        p.push([x, y, z]);
      }
    } else if (type === 'bull') {
      x = side * hw * 0.45; y = hh * 0.34; z = -hl * 0.1;
      p.push([x, y, z]);
      p.push([x + side * 0.45 * len, y + 0.05, z + 0.05]);
      p.push([x + side * 0.75 * len, y + 0.3 * len, z + 0.35 * len]);
      p.push([x + side * 0.8 * len, y + 0.55 * len, z + 0.6 * len]);
    } else {
      x = side * hw * 0.42; y = hh * 0.4; z = -hl * 0.12;
      p.push([x, y, z]);
      p.push([x + side * 0.3 * len, y + 0.12 * len, z]);
      p.push([x + side * 0.45 * len, y + 0.38 * len, z + 0.1 * len]);
    }
    return p;
  }

  function drawQuad(pen, A, S, t, lod) {
    var D = A.D, near = lod === 2, far = lod === 0;
    var F = frame([S.pos[0], S.pos[1] + (S.hop || 0), S.pos[2]], S.yaw, A.k);
    var bw = D.body[0], bh = D.body[1], bl = D.body[2];
    var lie = S.lie;
    var lieDrop = (D.bodyY - bh * 0.55 - 0.05) * smooth(lie);
    var bodyY = D.bodyY + S.bob - lieDrop;
    // a giraffe's back slopes from its tall withers to its rump
    var slope = D.hindTop ? -Math.atan2(D.legTop - D.hindTop, D.frontZ - D.hindZ) : 0;
    var B = child(F, [0, bodyY, 0], S.pitch + slope, 0, S.roll + lie * 0.06);
    // the coat is printed on every block of the body, the neck, the head
    // and the upper legs -- a cow's patches, a paint's spots, a giraffe's
    // network break at the block edges the way a printed brick's do, and
    // a block left plain reads as a patch of its own (a black cow with a
    // patched saddle).  The lower legs keep their own colour.
    var coatO = A.dec ? { dec: A.dec, dw: 1 } : null;
    var coatAll = coatO;
    var wool = { dec: 'fa_wool', dw: 1 };
    var breath = S.breath;
    var paws = D.feline || D.panda;
    // ---- the legs (drawn first: they are under everything)
    var legs = [[-1, D.frontZ, true, 0], [1, D.frontZ, true, 1], [-1, D.hindZ, false, 2], [1, D.hindZ, false, 3]];
    var Lt = D.legTop, up = Lt * 0.5, lo = Lt * 0.53, hoof = D.hoof, w = D.legW;
    var G = GAITS[S.gait] || GAITS.walk;
    var half = (S.stride || 0) / 2;
    for (var i = 0; i < 4; i++) {
      var L = legs[i], side = L[0], front = L[2];
      Lt = front ? D.legTop : (D.hindTop || D.legTop);
      up = Lt * 0.5; lo = Lt * 0.53;
      var pivotB = [side * D.legX, Lt - D.bodyY, L[1]];
      var pw = point(B, pivotB);
      var pl = toLocal(F, pw);
      // where this foot is in its cycle
      var u = frac(S.phase + G.off[L[3]]), fz, fy;
      if (u < G.duty) {
        fz = lerp(half, -half, u / G.duty); fy = 0;
      } else {
        var s = (u - G.duty) / (1 - G.duty);
        fz = lerp(-half, half, smooth(s)); fy = G.lift * Lt * Math.sin(PI * s) * clamp(half * 4, 0, 1);
      }
      // lying: the forelegs folded back under the chest, the hind tucked
      if (lie > 0) {
        fz = lerp(fz, front ? -Lt * 0.35 : Lt * 0.45, smooth(lie));
        fy = lerp(fy, 0.05, smooth(lie));
      }
      if (S.air) {
        // leaping: the forelegs tucked up under the chest, the hind ones trailing
        fz = lerp(fz, front ? -Lt * 0.2 : -Lt * 0.15, S.air);
        fy = lerp(fy, front ? Lt * 0.5 : Lt * 0.25, S.air);
      }
      if (S.kick && !front) { fz -= S.kick * Lt * 0.8; fy += S.kick * Lt * 0.6; }
      if (S.rear && front) { fz += S.rear * Lt * 0.4; fy += S.rear * Lt * 0.5; }
      if (S.paw && i === 1) { fz += (S.paw - 0.5) * Lt * 0.5; fy += S.paw * Lt * 0.22; }
      var target = [pl[0], fy, L[1] + fz];
      if (far) {
        // in the distance a leg is one block from the joint to the hoof
        brod(pen, pw, point(F, target), w * 1.1 * A.k, D.wool ? A.face : A.legs);
        continue;
      }
      var ang = ik(target[2] - pl[2], target[1] - pl[1], up, lo, front);
      var P = { p: pw, r: F.r, s: F.s };
      var legColour = A.legs;
      var U = child(P, [0, 0, 0], -ang[0], 0, 0);
      // the shoulder or the thigh: a block of muscle running up into the
      // body, and the upper leg narrowing out of it down to the knee
      bx(pen, U, [0, -up * 0.18, front ? 0.02 : -0.06], [w * 1.6, up * 0.9, w * (front ? 1.65 : 2.0)],
         D.panda ? A.legs : A.coat, D.wool ? wool : coatAll);
      bx(pen, U, [0, -up * 0.62, 0], [w * 1.08, up * 0.86, w * 1.14], D.wool ? A.face : legColour,
         D.wool ? null : coatAll);
      var K = child(U, [0, -up, 0], -(ang[1] - ang[0]), 0, 0);
      var shin = lo - hoof;
      var sock = A.socks && A.socks[i];
      var lower = sock ? '#f2eee6' : (A.points ? '#1a1412' : legColour);
      if (D.wool) lower = A.face;
      bx(pen, K, [0, 0, 0], [w * 0.96, w * 0.86, w * 1.0], lower);              // the knee, the hock
      bx(pen, K, [0, -shin / 2, 0], [w * 0.78, shin, w * 0.82], lower);          // the cannon
      var Hf = child(K, [0, -shin, 0], ang[1] * 0.9, 0, 0);
      if (D.mane && near) bx(pen, Hf, [0, 0.1, 0], [w * 0.92, 0.26, w * 0.95], lower);   // the fetlock
      if (paws) {
        // a cat's or a bear's paw: broad and flat, the toes marked across it
        bx(pen, Hf, [0, -hoof / 2, 0.1], [w * 1.2, hoof, w * 1.5], A.hoofColour === '#1a1a1e' ? A.legs : lower);
        if (near) {
          for (var toe = -1; toe <= 1; toe++) {
            bx(pen, Hf, [toe * w * 0.36, -hoof * 0.55, 0.12 + w * 0.76], [w * 0.28, hoof * 0.7, 0.06], A.hoofColour);
          }
        }
      } else {
        bx(pen, Hf, [0, -hoof / 2, 0.05], [w * 1.02, hoof, w * 1.16], A.hoofColour);
      }
    }
    // ---- the body
    if (D.wool) {
      // the fleece: one great block of wool, a second laid along its back,
      // and tufts standing out at the shoulders, the rump and the chest
      bx(pen, B, [0, 0, 0], [bw * breath, bh * breath, bl], A.coat, wool);
      if (!far) {
        bx(pen, B, [0, bh * 0.38, -bl * 0.02], [bw * 0.84 * breath, bh * 0.36, bl * 0.82], shade(A.coat, 0.04), wool);
        var jig = Math.sin(S.phase * TAU * 2) * 0.03 * clamp(S.speed / 3, 0, 1);
        var tufts = [[0.36, 0.1, 0.36, 0.34], [-0.36, 0.1, 0.36, 0.34], [0.38, 0.06, -0.34, 0.36],
                     [-0.38, 0.06, -0.34, 0.36], [0, -0.12, 0.47, 0.5], [0, 0.04, -0.47, 0.46]];
        for (var q = 0; q < tufts.length && (near || q < 4); q++) {
          var tf = tufts[q];
          bx(pen, B, [tf[0] * bw, tf[1] * bh + jig * (q % 2 ? 1 : -1), tf[2] * bl],
             [bw * tf[3] * breath, bh * 0.5 * breath, bl * 0.24], shade(A.coat, (q % 3 - 1) * 0.03), wool);
        }
      }
    } else {
      bx(pen, B, [0, 0, 0], [bw * breath, bh * 0.92 * breath, bl * 0.98], A.coat, coatO);
      if (!far) {
        // the shoulders and chest, and the haunches: blocks standing a
        // little proud of the barrel, so the body has a front and a back
        bx(pen, B, [0, bh * 0.03, bl * 0.3], [bw * 1.06 * breath, bh * breath, bl * 0.34], A.coat, coatAll);
        bx(pen, B, [0, bh * 0.05, -bl * 0.31], [bw * 1.08, bh * 0.98, bl * 0.32], A.coat, coatAll);
        var heavy = A.kind === 'pig' || A.kind === 'panda' || A.kind === 'elephant';
        if (heavy) bx(pen, B, [0, -bh * 0.48, -bl * 0.02], [bw * 0.9, bh * 0.2, bl * 0.5], A.coat, coatAll);
        if (D.hump) bx(pen, B, [0, bh * 0.58, bl * 0.27], [bw * 0.66, bh * 0.3, bl * 0.28], A.coat, coatAll);
        else if (!heavy) bx(pen, B, [0, bh * 0.55, bl * 0.3], [bw * 0.56, bh * 0.14, bl * 0.24], A.coat, coatAll);
        if (D.panda) bx(pen, B, [0, bh * 0.04, bl * 0.21], [bw * 1.1, bh * 1.04, bl * 0.24], '#1a1a1e');
        if (D.udder && near) {
          bx(pen, B, [0, -bh * 0.5, -bl * 0.28], [bw * 0.42, bh * 0.24, bl * 0.15], '#f0b8a8');
          for (var tt = 0; tt < 4; tt++) {
            bx(pen, B, [(tt % 2 ? 1 : -1) * 0.22, -bh * 0.64, -bl * 0.28 + (tt < 2 ? 0.2 : -0.2)], [0.1, 0.28, 0.1],
               '#e8a898');
          }
        }
      }
    }
    // ---- the tail
    // The tail leaves the body at the top of the croup, on the rump's own
    // surface, so whatever hangs from it starts clear of the hindquarters.
    // A turn about x swings a hanging part's free end backward when it is
    // positive: at rest a tail hangs back off the croup, and the faster the
    // animal goes the further back -- and up -- it streams.
    var T0 = child(B, [0, bh * 0.4, -bl * 0.47], 0, 0, 0);
    var sw = Math.sin(t * (1.1 + S.pant * 2.4) + S.tail) * (0.25 + 0.55 * (h2(S.seed, Math.floor(t / 4)) > 0.55 ? 1 : 0.2));
    var run = clamp(S.speed / Math.max(D.trot, 1), 0, 1.4);
    if (D.tail === 'puff') {
      bx(pen, T0, [sw * 0.1, -0.14, -0.14], [0.52, 0.56, 0.4], A.coat, D.wool ? wool : null);
    } else if (D.tail === 'flag') {
      bx(pen, child(T0, [0, 0, 0], -0.9 + sw * 0.2, 0, 0), [0, 0.2, 0], [0.26, 0.55, 0.16], A.coat);
    } else if (D.tail === 'curl') {
      var C0 = child(T0, [0, 0, 0], -0.4, 0, 0);
      for (var c = 0; c < 4; c++) {
        var ca = c * 1.6 + t * 4 * (0.3 + run);
        bx(pen, C0, [Math.cos(ca) * 0.15, 0.05 + c * 0.05, -0.1 - Math.sin(ca) * 0.15], [0.13, 0.13, 0.13], A.coat);
      }
    } else if (D.tail === 'tassel') {
      // the tailhead off the croup, the tail falling behind the hocks to
      // the switch; lifted and held out behind at a run
      var seg = bh * 0.38, Tf = child(T0, [0, 0, 0], 0.72 + run * 0.6, sw * 0.6, 0);
      if (far) seg *= 3;
      for (var j = 0; j < (far ? 1 : 3); j++) {
        bx(pen, Tf, [0, -seg / 2, 0], [0.18 - j * 0.02, seg * 1.06, 0.18 - j * 0.02], A.coat);
        Tf = child(Tf, [0, -seg, 0], -0.2 + run * 0.22, sw * 0.35, 0);
      }
      bx(pen, Tf, [0, -0.32, 0], [0.3, 0.72, 0.3], A.kind === 'cow' ? shade(A.coat, -0.2) : '#2a2018');
    } else if (D.tail === 'long') {
      // a cat's tail: low, swinging, the end curling up, a tuft on a lion
      var Lf = child(T0, [0, 0, 0], 0.78 + run * 0.6, sw * 0.5, 0);
      var curl = [-0.18, -0.16, -0.08, 0.32, 0.3];
      for (var lt = 0; lt < 5; lt++) {
        bx(pen, Lf, [0, -0.42, 0], [0.24 - lt * 0.02, 0.94, 0.24 - lt * 0.02], A.coat);
        Lf = child(Lf, [0, -0.84, 0], curl[lt] + run * 0.12, sw * 0.2, 0);
        if (far) break;
      }
      if (!far) bx(pen, Lf, [0, -0.2, 0], [0.4, 0.56, 0.4], A.mane || shade(A.coat, -0.35));
    } else if (D.tail === 'hair') {
      // a horse's tail: the dock arches out from the croup and the hair
      // falls from it behind the quarters; trotting it lifts, galloping it
      // streams out behind
      var dockA = 1.1 + run * 0.45 + Math.sin(S.phase * TAU) * 0.04 * run;
      var dock = child(T0, [0, 0, 0], dockA, sw * 0.4, 0);
      bx(pen, dock, [0, -0.45, 0], [0.4, 1.0, 0.4], A.coat);
      var strands = near ? 5 : (far ? 1 : 3);
      for (var st = 0; st < strands; st++) {
        var sa = (st - (strands - 1) / 2) * 0.12;
        var hang = 0.26 + st * 0.03 + run * 0.95;
        var Hs = child(dock, [sa * 0.4, -0.9, 0], hang - dockA, sw * 0.5 + sa, sa);
        var len = 2.4 - Math.abs(sa) * 2;
        bx(pen, Hs, [0, -len / 2, 0], [0.36, len, 0.2], A.mane);
        var Hs2 = child(Hs, [0, -len * 0.9, 0], 0.12 + run * 0.25, sw * 0.4, 0);
        bx(pen, Hs2, [0, -0.5, 0], [0.3, 1.1, 0.16], A.mane);
      }
    }
    // ---- the neck and the head
    var N = D.neck, Hd = D.head;
    var graze = smooth(S.graze), alert = S.alert;
    var tilt = N.tilt + graze * (A.kind === 'horse' ? 1.15 : 0.95) - alert * 0.45 - S.lie * 0.2 +
      (S.gait === 'walk' ? Math.cos(S.phase * 4 * PI) * 0.05 * clamp(S.speed, 0, 1) : 0) - S.lookPitch * 0.4;
    var nyaw = S.lookYaw * 0.55 + Math.sin(t * 0.7 + S.seed) * 0.25 * graze;
    var Nf = child(B, N.at, tilt, nyaw, 0);
    bx(pen, Nf, [0, N.len * 0.45, 0], [N.w, N.len * 1.15, N.w * 1.08], A.coat, D.wool ? wool : coatO);
    if (D.dewlap && !far) bx(pen, Nf, [0, N.len * 0.28, N.w * 0.56], [N.w * 0.32, N.len * 0.95, N.w * 0.4], A.coat, coatAll);
    if (D.feline && A.mane) {
      bx(pen, Nf, [0, N.len * 0.55, -N.w * 0.05], [N.w * 1.9, N.len * 2.2, N.w * 1.7], A.mane, { dec: 'fa_hair', dw: 1 });
    }
    if (A.kind === 'giraffe' && !far) {
      for (var gm = 0; gm < 6; gm++) {
        bx(pen, Nf, [0, (gm + 0.5) / 6 * N.len, -N.w * 0.56], [0.16, N.len / 6 * 1.05, 0.35], A.mane);
      }
    }
    if (D.mane && !far) {
      var mn = near ? 7 : 4;
      for (var m = 0; m < mn; m++) {
        var my = (m + 0.5) / mn * N.len * 1.05;
        var flow = Math.sin(t * 3 + m) * 0.15 + run * 0.25;
        bx(pen, child(Nf, [0, my, -N.w * 0.52], -0.2 - flow, 0, 0.5 + Math.sin(t * 2 + m) * 0.08),
           [0.12, -0.25, -0.1], [0.14, 0.75, N.len / mn * 1.4], A.mane);
      }
    }
    var down = graze * (A.kind === 'pig' ? 0.6 : 0.95) + 0.25 - alert * 0.15 + S.lookPitch * -0.5;
    var Hf2 = child(Nf, [0, N.len, 0], down - tilt + (A.kind === 'horse' ? 0.35 : 0), S.lookYaw * 0.45, 0);
    var hl = Hd.len, hw = Hd.w, hh = Hd.h, face = A.face;
    var skullColour = D.wool ? face : A.coat;
    var headO = D.wool ? null : coatO;
    var muz = A.muzzle;
    // where the eyes sit: on the skull's sides, or (a cat, a bear) on its front
    var eye = { x: hw * 0.5, y: hh * 0.16, z: hl * 0.12, front: false };
    if (far) {
      bx(pen, Hf2, [0, -hh * 0.05, hl * 0.3], [hw * 0.92, hh * 0.92, hl * 1.1], skullColour);
    } else if (A.kind === 'horse') {
      // a long head: the broad jowl and forehead, the face narrowing down
      // the nose to the soft muzzle
      bx(pen, Hf2, [0, -hh * 0.02, -hl * 0.02], [hw, hh * 1.04, hl * 0.5], skullColour, headO);
      bx(pen, Hf2, [0, -hh * 0.12, hl * 0.42], [hw * 0.76, hh * 0.78, hl * 0.62], skullColour, headO);
      bx(pen, Hf2, [0, -hh * 0.24, hl * 0.8], [hw * 0.8, hh * 0.7, hl * 0.3], muz);
      if (A.blaze) bx(pen, Hf2, [0, hh * 0.29, hl * 0.4], [hw * 0.28, 0.04, hl * 0.56], '#f2eee6');
      eye = { x: hw * 0.5, y: hh * 0.16, z: hl * 0.05, front: false };
    } else if (A.kind === 'pig') {
      bx(pen, Hf2, [0, 0, 0], [hw, hh, hl * 0.8], skullColour, headO);
      bx(pen, Hf2, [0, -hh * 0.12, hl * 0.52], [hw * 0.56, hh * 0.48, hl * 0.3], shade(A.coat, -0.02));
      bx(pen, Hf2, [0, -hh * 0.12, hl * 0.68], [hw * 0.6, hh * 0.52, 0.06], shade(A.coat, -0.18));
      for (var nn = -1; nn <= 1; nn += 2) {
        bx(pen, Hf2, [nn * hw * 0.12, -hh * 0.12, hl * 0.68 + 0.04], [0.1, 0.16, 0.04], '#3a2420');
      }
      eye = { x: hw * 0.5, y: hh * 0.16, z: hl * 0.18, front: false };
    } else if (D.feline) {
      // a cat's head: the flat skull, the broad square muzzle, the bridge of
      // the nose running down to the leather, the heavy chin
      bx(pen, Hf2, [0, hh * 0.06, -hl * 0.04], [hw, hh * 0.84, hl * 0.66], skullColour, headO);
      bx(pen, Hf2, [0, -hh * 0.16, hl * 0.4], [hw * 0.72, hh * 0.54, hl * 0.48], muz);
      bx(pen, Hf2, [0, -hh * 0.02, hl * 0.62], [hw * 0.28, hh * 0.2, hl * 0.08], '#5a2e28');
      bx(pen, Hf2, [0, -hh * 0.4, hl * 0.32], [hw * 0.44, hh * 0.18, hl * 0.32], muz);
      if (A.mane) bx(pen, Hf2, [0, hh * 0.04, -hl * 0.22], [hw * 1.8, hh * 1.9, hl * 0.5], A.mane, { dec: 'fa_hair', dw: 1 });
      eye = { x: hw * 0.26, y: hh * 0.2, z: hl * 0.29, front: true };
    } else if (D.panda) {
      // a square skull, the muzzle a short snout under it, the nose leather,
      // the black patches round the eyes
      bx(pen, Hf2, [0, hh * 0.04, hl * 0.04], [hw, hh, hl * 0.8], skullColour, headO);
      bx(pen, Hf2, [0, -hh * 0.22, hl * 0.48], [hw * 0.56, hh * 0.46, hl * 0.3], '#f2f0ea');
      bx(pen, Hf2, [0, -hh * 0.08, hl * 0.63], [hw * 0.24, hh * 0.16, hl * 0.06], '#1a1a1e');
      for (var pe = -1; pe <= 1; pe += 2) {
        bx(pen, Hf2, [pe * hw * 0.24, hh * 0.1, hl * 0.44 + 0.02], [hw * 0.26, hh * 0.32, 0.06], '#1a1a1e', { rz: pe * 0.4 });
      }
      eye = { x: hw * 0.24, y: hh * 0.12, z: hl * 0.44 + 0.05, front: true };
    } else if (D.trunk) {
      bx(pen, Hf2, [0, hh * 0.05, hl * 0.02], [hw, hh, hl * 0.8], skullColour, headO);
      bx(pen, Hf2, [0, -hh * 0.2, hl * 0.42], [hw * 0.56, hh * 0.56, hl * 0.3], skullColour, headO);
      eye = { x: hw * 0.5, y: hh * 0.05, z: hl * 0.22, front: false };
    } else if (D.wool || A.kind === 'goat' || A.kind === 'deer' || A.kind === 'giraffe') {
      // a sheep's or a goat's long, narrow face with the Roman nose
      bx(pen, Hf2, [0, hh * 0.06, 0], [hw, hh * 0.92, hl * 0.6], skullColour, headO);
      bx(pen, Hf2, [0, -hh * 0.08, hl * 0.42], [hw * 0.7, hh * 0.74, hl * 0.64], skullColour, headO);
      bx(pen, Hf2, [0, -hh * 0.2, hl * 0.74], [hw * 0.58, hh * 0.52, hl * 0.26], muz);
      if (D.wool) bx(pen, Hf2, [0, hh * 0.5, -hl * 0.08], [hw * 1.06, hh * 0.5, hl * 0.54], A.coat, wool);
    } else {
      // cattle: the broad poll and forehead, the deep face, the wet muzzle
      bx(pen, Hf2, [0, hh * 0.1, -hl * 0.04], [hw * 1.04, hh * 0.92, hl * 0.5], skullColour, headO);
      bx(pen, Hf2, [0, -hh * 0.06, hl * 0.32], [hw * 0.86, hh * 0.86, hl * 0.62], skullColour, headO);
      bx(pen, Hf2, [0, -hh * 0.22, hl * 0.72], [hw * 0.84, hh * 0.62, hl * 0.28], muz);
      if (near) {
        for (var ns = -1; ns <= 1; ns += 2) {
          bx(pen, Hf2, [ns * hw * 0.2, -hh * 0.16, hl * 0.86 + 0.02], [0.16, 0.12, 0.04], '#1a1412');
        }
      }
      eye = { x: hw * 0.52, y: hh * 0.16, z: hl * 0.06, front: false };
    }
    // the jaw, chewing
    if (!far && !D.feline && !D.panda && !D.trunk) {
      var Jf = child(Hf2, [0, -hh * 0.4, hl * 0.3], S.chew * 0.12, 0, Math.sin(t * 5.5) * 0.04 * S.chew);
      bx(pen, Jf, [0, -0.02, hl * 0.25], [hw * 0.6, hh * 0.22, hl * 0.48], A.kind === 'horse' ? A.muzzle : skullColour);
    }
    // the eyes: a white block with the dark of the eye standing on it
    if (!far) {
      var lid = S.blink ? 0.2 : 1;
      for (var ey = -1; ey <= 1; ey += 2) {
        if (eye.front) {
          bx(pen, Hf2, [ey * eye.x, eye.y, eye.z + 0.02], [0.26, 0.22 * lid + 0.02, 0.06], S.blink ? skullColour : '#f4f0e6');
          if (!S.blink) {
            bx(pen, Hf2, [ey * eye.x, eye.y, eye.z + 0.055], [0.14, 0.16, 0.04], D.feline ? '#6a4a12' : '#120e0c');
            if (D.feline) bx(pen, Hf2, [ey * eye.x, eye.y, eye.z + 0.08], [0.05, 0.15, 0.02], '#120e0c');
          }
        } else {
          bx(pen, Hf2, [ey * (eye.x + 0.02), eye.y, eye.z], [0.06, 0.22 * lid + 0.02, 0.24], S.blink ? skullColour : '#f4f0e6');
          if (!S.blink) bx(pen, Hf2, [ey * (eye.x + 0.045), eye.y, eye.z + 0.03], [0.04, 0.15, 0.14], '#120e0c');
          if (near && !S.blink) bx(pen, Hf2, [ey * (eye.x + 0.07), eye.y + 0.04, eye.z + 0.06], [0.02, 0.04, 0.04], '#ffffff');
        }
      }
    }
    // the ears
    var flick = S.earFlick && t - S.earFlick < 0.25 ? Math.sin((t - S.earFlick) * 25) * 0.5 : 0;
    for (var e = -1; e <= 1 && !far; e += 2) {
      var fl = (e < 0 ? S.earSide === 0 : S.earSide === 1) ? flick : 0;
      if (D.ears === 'round') {
        bx(pen, Hf2, [e * hw * 0.38, hh * 0.5, -hl * 0.06], [D.earLen, D.earLen * 0.9, 0.18],
           D.panda ? '#1a1a1e' : shade(A.coat, -0.08), { rx: -0.2 + fl, rz: e * 0.25 });
        continue;
      }
      if (D.ears === 'fan') {
        // an elephant's ears: great fans, flapping slowly to cool it
        var fan = 0.35 + Math.sin(t * 1.3 + S.seed + e) * 0.25 + alert * 0.6 + fl;
        var Ef2 = child(Hf2, [e * hw * 0.42, hh * 0.12, -hl * 0.12], 0, e * fan, 0);
        bx(pen, Ef2, [e * D.earLen * 0.38, -D.earLen * 0.15, -D.earLen * 0.25], [0.24, D.earLen * 1.1, D.earLen * 0.95],
           shade(A.coat, -0.04), coatO);
        continue;
      }
      if (D.ears === 'up') {
        var Eu = child(Hf2, [e * hw * 0.32, hh * 0.46, -hl * 0.2], -0.2 - alert * 0.2 + fl, e * 0.2, -e * 0.15);
        bx(pen, Eu, [0, D.earLen * 0.45, 0], [0.3, D.earLen * 0.9, 0.16], skullColour);
        if (near) bx(pen, Eu, [0, D.earLen * 0.42, 0.07], [0.16, D.earLen * 0.64, 0.04], '#c89080');
      } else if (D.ears === 'flop') {
        var Ef = child(Hf2, [e * hw * 0.35, hh * 0.42, hl * 0.05], 0.9 + fl * 0.3 - alert * 0.4, 0, -e * 0.3);
        bx(pen, Ef, [0, 0.05, D.earLen * 0.4], [0.5, 0.1, D.earLen], shade(A.coat, -0.05));
      } else {
        var droop = (D.wool ? 0.25 : 0.1) - alert * 0.35 + fl;
        var Es = child(Hf2, [e * hw * 0.48, hh * 0.24, -hl * 0.12], 0.1 - alert * 0.3, e * 0.25, -e * droop);
        bx(pen, Es, [e * D.earLen * 0.45, 0, 0], [D.earLen, 0.13, D.earLen * 0.45], D.wool ? face : shade(A.coat, -0.04));
        if (near) bx(pen, Es, [e * D.earLen * 0.47, 0.07, 0], [D.earLen * 0.78, 0.04, D.earLen * 0.3], '#d8a090');
      }
    }
    if (D.beard && !far) bx(pen, Hf2, [0, -hh * 0.66, hl * 0.56], [0.24, 0.6, 0.26], shade(A.coat, -0.1));
    if (D.noseRing && !far) {
      // the ring through the nose: a square of brass
      bx(pen, Hf2, [0, -hh * 0.52, hl * 0.88], [0.34, 0.07, 0.07], '#c8a040', { m: 'metal' });
      for (var nr = -1; nr <= 1; nr += 2) {
        bx(pen, Hf2, [nr * 0.15, -hh * 0.44, hl * 0.88], [0.07, 0.2, 0.07], '#c8a040', { m: 'metal' });
      }
    }
    if (D.mane && !far) bx(pen, Hf2, [0, hh * 0.46, -hl * 0.02], [hw * 0.5, 0.4, 0.6], A.mane, { rx: -0.6 });
    if (D.trunk) {
      // the trunk: hanging and swinging, curling to the ground to pick
      // grass, raised high to trumpet
      var raise = S.trumpet || 0;
      var Tk = child(Hf2, [0, -hh * 0.2, hl * 0.5], 0.9 - graze * 0.5 - raise * 2.2, Math.sin(t * 0.8 + S.seed) * 0.15, 0);
      var tw = 1.0;
      var segs = far ? 2 : 7, tl = 0.75 * 7 / segs;
      for (var tk = 0; tk < segs; tk++) {
        bx(pen, Tk, [0, -tl / 2, 0], [tw, tl * 1.08, tw], A.coat);
        Tk = child(Tk, [0, -tl, 0], -0.08 + graze * 0.22 - raise * 0.3 + Math.sin(t * 1.5 + tk * 0.6 + S.seed) * 0.06,
                   Math.sin(t * 0.9 + tk) * 0.05, 0);
        tw *= 0.88;
      }
      if (!far) bx(pen, Tk, [0, -0.08, 0], [tw * 1.14, tw * 0.5, tw * 1.14], shade(A.coat, -0.1));
    }
    if (D.tusks && !far) {
      for (var tu = -1; tu <= 1; tu += 2) {
        horn(pen, Hf2, [[tu * hw * 0.28, -hh * 0.35, hl * 0.3], [tu * hw * 0.32, -hh * 0.75, hl * 0.75],
                        [tu * hw * 0.26, -hh * 0.7, hl * 1.15]], 0.4, 0.2, '#f2ead6', null);
      }
    }
    if (D.ossicones && !far) {
      for (var oc = -1; oc <= 1; oc += 2) {
        bx(pen, Hf2, [oc * hw * 0.22, hh * 0.72, -hl * 0.08], [0.18, 0.55, 0.18], shade(A.coat, -0.15));
        bx(pen, Hf2, [oc * hw * 0.22, hh * 1.02, -hl * 0.08], [0.26, 0.2, 0.26], '#2a1a12');
      }
    }
    if (D.antlers) {
      for (var an = -1; an <= 1; an += 2) {
        var base = [an * hw * 0.25, hh * 0.45, -hl * 0.12];
        var beam = [base, [an * hw * 0.7, hh * 1.3, -hl * 0.4], [an * hw * 1.0, hh * 2.2, -hl * 0.3],
                    [an * hw * 0.9, hh * 2.9, hl * 0.05]];
        horn(pen, Hf2, far ? [beam[0], beam[3]] : beam, 0.2, 0.1, '#e0d0b0', null);
        if (!far) {
          horn(pen, Hf2, [beam[1], [an * hw * 0.55, hh * 1.9, hl * 0.2]], 0.12, 0.08, '#e0d0b0', null);
          horn(pen, Hf2, [beam[2], [an * hw * 1.5, hh * 2.7, -hl * 0.2]], 0.12, 0.08, '#e0d0b0', null);
          horn(pen, Hf2, [[an * hw * 0.35, hh * 0.6, -hl * 0.05], [an * hw * 0.3, hh * 0.9, hl * 0.4]], 0.1, 0.07, '#e0d0b0', null);
        }
      }
      if (D.ruff && !far) bx(pen, Nf, [0, N.len * 0.25, N.w * 0.4], [N.w * 1.02, N.len * 0.7, N.w * 0.7], D.ruff);
      if (A.redNose) {
        var glow = 0.6 + 0.4 * Math.sin(t * 6);
        bx(pen, Hf2, [0, -hh * 0.12, hl * 0.86], [0.42, 0.38, 0.3], '#ff2a1a', { m: 'neon', a: 0.7 + glow * 0.3 });
      }
    }
    if (A.horns) {
      for (var hs = -1; hs <= 1; hs += 2) {
        var pts = hornPoints(A.horns.type, hs, hw, hh, hl, A.horns.len);
        if (far) pts = [pts[0], pts[pts.length - 1]];
        horn(pen, Hf2, pts, A.horns.type === 'bull' ? 0.42 : 0.3, 0.12, A.horns.colour,
             A.horns.type === 'longhorn' && !far ? '#3a3028' : null);
      }
    }
    // ---- saddle and rider
    if (A.tack || A.rider) drawTack(pen, A, S, B, t, far);
    if (A.silks) {
      bx(pen, B, [0, bh * 0.3, 0], [bw * 1.1, bh * 0.52, bl * 0.46], A.silks);
      for (var sd = -1; sd <= 1; sd += 2) {
        bx(pen, B, [sd * (bw * 0.55 + 0.03), bh * 0.12, 0], [0.7, 0.7, 0.04], '#f8f6f0',
           A.silksDec ? { dec: A.silksDec, ry: sd * PI / 2 } : { ry: sd * PI / 2 });
      }
    }
  }

  /* The saddle, the blanket, the bridle -- and whoever rides. */
  function drawTack(pen, A, S, B, t, far) {
    var D = A.D, bh = D.body[1], bl = D.body[2], bw = D.body[0];
    bx(pen, B, [0, bh * 0.46, bl * 0.05], [bw * 1.1, bh * 0.2, bl * 0.34], A.blanket || '#8a2a24');
    bx(pen, B, [0, bh * 0.6, bl * 0.05], [bw * 0.7, 0.32, bl * 0.24], '#5a3a1e');
    bx(pen, B, [0, bh * 0.7, bl * 0.18], [0.4, 0.5, 0.4], '#4a2e18');
    if (!far) {
      for (var s = -1; s <= 1; s += 2) {
        bx(pen, B, [s * (bw * 0.55 + 0.04), 0, bl * 0.05], [0.06, bh * 0.75, 0.2], '#3a2416');
        bx(pen, B, [s * (bw * 0.55 + 0.06), -bh * 0.4, bl * 0.05], [0.3, 0.12, 0.42], '#8a8a8e', { m: 'metal' });
      }
    }
    var R = A.rider;
    if (!R) return;
    var seat = child(B, [0, bh * 0.75, -0.05], -S.pitch * 0.6 + (R.lean || 0) - 0.05, 0, -S.roll * 0.8);
    var bounce = Math.abs(Math.sin(S.phase * TAU)) * 0.12 * clamp(S.speed / 6, 0, 1);
    var hip = child(seat, [0, bounce, 0], 0, 0, 0);
    var shirt = R.shirt || '#c4281c', pants = R.pants || '#2f6aa8', skin = R.skin || '#f5cd30';
    // legs astride, the boots in the stirrups
    for (var l = -1; l <= 1; l += 2) {
      var Lg = child(hip, [l * 0.62, -0.1, 0.1], -0.35, 0, l * 0.62);
      pen.part(Lg, 'rlimb', [0, -0.95, 0], [0.82, 1.9, 0.82], pants);
      pen.part(child(Lg, [0, -1.85, 0], 0.5, 0, -l * 0.4), 'rlimb', [0, -0.6, 0.1], [0.78, 1.3, 0.92], R.boots || '#3a2416');
    }
    var lean = R.lean || 0;
    var torso = child(hip, [0, 0.15, 0], lean, R.twist || 0, R.tilt || 0);
    pen.part(torso, 'rbox', [0, 1.15, 0], [2.0, 2.0, 1.05], shirt);
    if (R.vest) pen.part(torso, 'rbox', [0, 1.2, 0.02], [2.06, 1.6, 1.1], R.vest, { a: 1 });
    var head = child(torso, [0, 2.15, 0], 0, R.look || 0, 0);
    pen.part(head, 'rhead', [0, 0.65, 0], [1.25, 1.3, 1.25], skin);
    if (!far) {
      bx(pen, head, [-0.25, 0.8, 0.63], [0.12, 0.2, 0.03], '#1a1412');
      bx(pen, head, [0.25, 0.8, 0.63], [0.12, 0.2, 0.03], '#1a1412');
      bx(pen, head, [0, 0.42, 0.63], [0.42, 0.08, 0.03], '#1a1412');
      if (R.bandana) bx(pen, head, [0, 0.22, 0.42], [1.0, 0.5, 0.5], R.bandana, { rx: 0.5 });
    }
    var hat = R.hat || '#6a4a2a';
    if (!R.hatInHand) drawHat(pen, child(head, [0, 1.36, 0], 0, 0, 0), hat, R.band);
    // arms: the reins, or whatever the rider is doing with them
    for (var a = -1; a <= 1; a += 2) {
      var pose = R.arms ? R.arms(a, t) : [0.9, 0.15];
      var Ar = child(torso, [a * 1.22, 1.9, 0], -pose[0], 0, -a * pose[1]);
      pen.part(Ar, 'rlimb', [0, -0.95, 0], [0.62, 1.9, 0.62], shirt);
      bx(pen, Ar, [0, -1.95, 0], [0.46, 0.46, 0.46], skin);
      var hand = child(Ar, [0, -2.0, 0], 0, 0, 0);
      if (R.hatInHand && a === 1) drawHat(pen, child(hand, [0, -0.2, 0], PI / 2, 0, 0), hat, R.band);
      if (R.hold && a === 1) R.hold(pen, hand, t);
    }
  }

  /* A cowboy hat: the brim, the crown with its crease, the band. */
  function drawHat(pen, f, colour, band) {
    bx(pen, f, [0, 0, 0], [2.5, 0.14, 2.5], colour);
    bx(pen, f, [0, 0.36, 0], [1.3, 0.75, 1.35], colour);
    bx(pen, f, [0, 0.1, 0], [1.34, 0.16, 1.39], band || '#2a1a10');
    bx(pen, f, [0, 0.72, 0], [0.18, 0.12, 1.0], shade(colour, -0.2));
  }

  // =============================================================== birds
  /* len: body length; span: wing span; flap: beats a second;
     glide: how much of its flying it spends gliding (0..1). */
  var BIRD = {
    crow: { upright: 0.42, len: 1.3, span: 3.1, flap: 5.5, glide: 0.3, body: '#17171c', wing: '#121216', tip: '#0d0d10',
            belly: '#1c1c22', head: '#17171c', beak: '#2a2a2e', leg: '#26262a', beakLen: 0.46, tail: 0.75,
            gloss: true, call: 'fa_caw', walk: 'hop' },
    gull: { upright: 0.3, len: 1.55, span: 4.4, flap: 3.8, glide: 0.75, body: '#f6f6f2', wing: '#aeb8c2', tip: '#22262a',
            belly: '#fafaf8', head: '#f8f8f4', beak: '#f0c636', leg: '#e8a088', beakLen: 0.46, tail: 0.6,
            call: 'fa_gull', walk: 'walk' },
    pigeon: { upright: 0.32, len: 1.1, span: 2.5, flap: 7, glide: 0.25, body: '#8c909c', wing: '#9ea4b0', tip: '#3a3e48',
              belly: '#8c909c', head: '#62667a', neck: '#4a8a6a', beak: '#2a2a2a', leg: '#c84a4a', beakLen: 0.22,
              tail: 0.6, call: 'fa_coo', walk: 'bob', bars: '#2a2e38' },
    budgie: { upright: 0.75, len: 0.75, span: 1.6, flap: 12, glide: 0.1, body: '#7ac83a', wing: '#4a8a2a', tip: '#1a3a12',
              belly: '#9ad84a', head: '#f2e23a', beak: '#e8d8a8', leg: '#a8a8b0', beakLen: 0.16, tail: 0.75,
              walk: 'hop', palette: [['#7ac83a', '#f2e23a', '#4a8a2a'], ['#3a8ad8', '#f2f2f0', '#2a5a9a'],
                                     ['#f2d83a', '#f8f2c8', '#c8a82a'], ['#e85a3a', '#f2c83a', '#3a7ac8'],
                                     ['#9ad8e8', '#f2f2f0', '#5a9ab8']] },
    parrot: { upright: 1.0, len: 1.7, span: 3.2, flap: 6, glide: 0.2, body: '#d8282a', wing: '#2a6ad8', tip: '#f2c83a',
              belly: '#e83a2a', head: '#e83a2a', beak: '#e8e0d0', leg: '#4a4a4e', beakLen: 0.4, hook: true,
              tail: 1.5, walk: 'hop', call: 'fa_caw',
              palette: [['#d8282a', '#e83a2a', '#2a6ad8'], ['#2a9ad8', '#f2c83a', '#1a5aa8'], ['#3ab84a', '#f2d83a', '#d8282a']] },
    chicken: { upright: 0.12, len: 1.6, span: 2.3, flap: 10, glide: 0, body: '#a8582a', wing: '#8a4422', tip: '#5a2a14',
               belly: '#b8683a', head: '#a8582a', beak: '#e8b83a', leg: '#e8c84a', beakLen: 0.24, tail: 0.9,
               comb: '#d8282a', plump: 1.35, walk: 'walk', grounded: true, call: 'fa_cluck',
               palette: [['#a8582a', '#b8683a', '#5a2a14'], ['#f2ece0', '#f8f4ec', '#d8d0c0'],
                         ['#2a2420', '#3a342e', '#1a1612'], ['#c88a3a', '#d89a4a', '#8a5a22']] },
    duck: { upright: 0.15, len: 1.5, span: 2.9, flap: 8.5, glide: 0.15, body: '#9a9a92', wing: '#8a8478', tip: '#3a3a36',
            belly: '#a8a49a', head: '#1e5a32', collar: '#f2f2ee', breast: '#7a4a2e', beak: '#e8c83a', flat: true,
            leg: '#e8883a', beakLen: 0.5, tail: 0.5, walk: 'waddle', call: 'fa_quack', swim: true,
            hen: { body: '#8a6a4a', wing: '#7a5a3a', head: '#7a5a3e', breast: '#8a6a4a', beak: '#c8883a' } },
    stork: { upright: 0.2, len: 2.3, span: 6.2, flap: 2.6, glide: 0.8, body: '#f4f2ee', wing: '#f4f2ee', tip: '#1a1a1e',
             belly: '#f8f6f2', head: '#f4f2ee', beak: '#d8402a', leg: '#d8503a', beakLen: 0.8, tail: 0.45,
             neckLen: 0.55, legLen: 1.25, walk: 'walk' },
    heron: { upright: 0.3, len: 2.2, span: 5.8, flap: 2.4, glide: 0.6, body: '#8a929a', wing: '#7a828a', tip: '#2a2e34',
             belly: '#d8dce0', head: '#f2f2f0', beak: '#d8b83a', leg: '#8a7a5a', beakLen: 0.75, tail: 0.4,
             neckLen: 0.7, legLen: 1.2, crest: '#1a1a1e', walk: 'walk' },
    flamingo: { upright: 0.15, len: 2.0, span: 5.0, flap: 3.5, glide: 0.4, body: '#f28aa0', wing: '#f07890', tip: '#1a1a1e',
                belly: '#f4a0b4', head: '#f28aa0', beak: '#f2e8e0', beakTip: '#1a1a1a', leg: '#e87a90', beakLen: 0.5,
                tail: 0.35, neckLen: 0.95, legLen: 1.5, hook: true, walk: 'walk' },
    swan: { upright: 0, len: 2.4, span: 6.5, flap: 3, glide: 0.5, body: '#f8f8f6', wing: '#f4f4f0', tip: '#e8e8e4',
            belly: '#fafaf8', head: '#f8f8f6', beak: '#f08a2a', knob: '#1a1a1a', leg: '#2a2a2a', beakLen: 0.42,
            tail: 0.4, neckLen: 0.8, sNeck: true, swim: true, walk: 'waddle' },
    pelican: { upright: 0.2, len: 2.4, span: 7, flap: 2.6, glide: 0.8, body: '#f2f0ea', wing: '#e8e6e0', tip: '#2a2a2e',
               belly: '#f6f4ee', head: '#f2f0ea', beak: '#e8b84a', pouch: '#e8a84a', leg: '#8a8070', beakLen: 1.1,
               tail: 0.4, neckLen: 0.4, walk: 'waddle' },
    penguin: { upright: 1.35, len: 1.7, span: 1.6, flap: 6, glide: 0, body: '#1a1a20', wing: '#1a1a20', tip: '#1a1a20',
               belly: '#f6f6f2', head: '#1a1a20', beak: '#2a2a2e', leg: '#e8883a', beakLen: 0.32, tail: 0.18,
               flipper: true, grounded: true, walk: 'waddle', plump: 1.15, cheek: '#f2c83a', legLen: 0.14 },
    vulture: { upright: 0.55, len: 2.3, span: 6.8, flap: 2.4, glide: 0.95, body: '#2a2420', wing: '#262018', tip: '#141210',
               belly: '#3a322a', head: '#c85a4a', ruff: '#e6dccc', beak: '#d8ccb0', leg: '#8a8070', beakLen: 0.5,
               hook: true, tail: 1.0, walk: 'walk' }
  };

  function bird(kind, seed, over) {
    var D = BIRD[kind] || BIRD.crow;
    over = over || {};
    var A = { type: 'bird', kind: kind, D: D, seed: seed };
    A.k = (over.scale || 1) * (0.92 + h2(seed, 1) * 0.16);
    A.body = D.body; A.wing = D.wing; A.tip = D.tip; A.belly = D.belly; A.head = D.head;
    A.beak = D.beak; A.breast = D.breast || D.belly; A.neck = D.neck || null;
    if (D.palette) {
      var p = pick(D.palette, h2(seed, 2));
      A.body = p[0]; A.belly = p[1]; A.head = kind === 'budgie' ? p[1] : p[0]; A.wing = p[2];
      if (kind === 'parrot') { A.wing = p[2]; A.tip = p[1]; A.belly = p[0]; }
      if (kind === 'chicken') { A.wing = p[2]; A.belly = p[1]; A.tip = shade(p[2], -0.3); }
    }
    if (kind === 'duck' && h2(seed, 3) < 0.45) {
      var hen = D.hen;
      A.body = hen.body; A.wing = hen.wing; A.head = hen.head; A.breast = hen.breast; A.beak = hen.beak;
      A.belly = hen.body; A.hen = true;
    }
    if (kind === 'chicken' && (over.rooster || h2(seed, 4) < 0.15)) A.rooster = true;
    return A;
  }

  /* A bird: ``S`` carries pos, yaw, pitch, roll, spread (0 folded .. 1
     open), flap (the beat's phase), glide (0..1), legs (0 tucked .. 1
     down), peck, look, swim. */
  function drawBird(pen, A, S, t, lod) {
    var D = A.D, far = lod === 0, near = lod === 2;
    var F = frame(S.pos, S.yaw, A.k);
    var plump = D.plump || 1;
    // (a block fills more than the egg it replaces: a little leaner)
    var L = D.len, w = L * 0.44 * plump, h = L * 0.46 * plump;
    // standing, a bird holds itself up at its own angle -- a parrot nearly
    // upright on its perch, a crow at a slant, a hen and a duck level --
    // and keeps its head level whatever its body does
    var stance = S.swim ? 0 : (S.legs || 0) * (1 - (S.spread || 0)) * (D.upright || 0.35) * (1 - (S.peck || 0) * 0.6);
    var legLen = D.legLen || 0.42;
    var B = child(F, [0, S.swim ? h * 0.1 : (S.legs || 0) * L * legLen + h * 0.4 + stance * L * 0.15, 0],
                  S.pitch - stance, 0, S.roll + (S.waddle || 0));
    var feather = A.dec === null ? null : { dec: 'fa_feather', dw: 1 };
    // the body: the back, the fuller breast under it, the rump narrowing to
    // the tail
    bx(pen, B, [0, 0, 0], [w, h, L * 0.9], A.body, feather);
    if (!far) {
      bx(pen, B, [0, -h * 0.14, L * 0.16], [w * 0.9, h * 0.84, L * 0.56], A.breast);
      bx(pen, B, [0, h * 0.1, -L * 0.36], [w * 0.7, h * 0.6, L * 0.3], A.body, feather);
    }
    // the tail
    var spread = S.spread || 0;
    var fan = (D.tail || 0.6) * L;
    var Tl = child(B, [0, h * 0.08, -L * 0.42], -0.15 + (S.tailUp || 0) - spread * 0.1, 0, 0);
    var feathers = far ? 1 : 5;
    for (var f = 0; f < feathers; f++) {
      var fa = feathers > 1 ? (f - 2) * (0.1 + spread * 0.14) : 0;
      bx(pen, child(Tl, [0, (f % 2) * 0.012, 0], 0, fa, 0), [0, 0, -fan / 2], [w * 0.32, 0.06, fan], f === 2 ? A.wing : A.tip);
    }
    if (A.rooster && !far) {
      for (var sk = 0; sk < 3; sk++) {
        var Sk = child(Tl, [0, 0.1, 0], -0.9 + sk * 0.25, (sk - 1) * 0.2, 0);
        bx(pen, Sk, [0, 0.4, -0.5], [0.12, 0.08, 1.6], sk === 1 ? '#1a3a2a' : '#2a1a12', { rx: -0.4 });
      }
    }
    // the wings
    var span = D.span * 0.5;
    var arm = span * 0.45, hand = span * 0.55, chord = L * 0.42;
    var beat = S.flap || 0;
    var flapA = Math.sin(beat) + 0.25 * Math.sin(2 * beat);
    var glide = S.glide || 0;
    var dihedral = D.glide > 0.7 ? 0.1 : 0.05;
    var wingUp = spread * lerp(flapA * 0.85, dihedral, glide);
    var handFold = spread * (1 - glide) * Math.max(0, Math.cos(beat)) * 0.6;
    for (var s = -1; s <= 1; s += 2) {
      if (D.flipper) {
        // a penguin's flipper: one stiff paddle down the flank, held out a
        // little for balance as it waddles, beating when it swims
        var fl = 0.12 + Math.abs(S.waddle || 0) * 1.2 + spread * (0.6 + Math.sin(beat) * 0.5);
        var Fp = child(B, [s * w * 0.5, h * 0.18, L * 0.05], 0, 0, s * fl);
        bx(pen, Fp, [s * 0.06, -L * 0.26, 0], [0.12, L * 0.55, L * 0.24], A.wing);
        continue;
      }
      var fold = (1 - spread);
      // folded, the hand tucks back over the arm and the whole wing lies
      // along the flank, its tip at the tail -- not a span's length behind
      var armL = arm * (1 - 0.35 * fold), handL = hand * (1 - 0.6 * fold);
      var Wf = child(B, [s * w * 0.42 * (1 - 0.1 * fold), h * 0.22 + fold * h * 0.06, L * 0.12 * (1 - fold)],
                     fold * 0.05, s * fold * 1.5, s * (wingUp - fold * 0.32));
      bx(pen, Wf, [s * armL / 2, 0, -chord * 0.3], [armL, 0.1, chord * (1 - 0.15 * fold)], A.wing, far ? null : feather);
      if (A.D.bars && !far) bx(pen, Wf, [s * armL / 2, 0.06, -chord * 0.55], [armL * 0.9, 0.02, 0.12], D.bars);
      var Hn = child(Wf, [s * armL, 0, 0], 0, s * (fold * 0.12 + handFold * 0.6),
                     s * (glide > 0.7 && D.glide > 0.7 ? -0.12 : -handFold));
      bx(pen, Hn, [s * handL * 0.4, 0.004, -chord * 0.35], [handL * 0.8, 0.08, chord * 0.85 * (1 - 0.2 * fold)], A.wing);
      if (!far) {
        var prim = near ? 5 : 3;
        for (var p = 0; p < prim; p++) {
          var pa = (p - (prim - 1) / 2) * (0.04 + spread * 0.14);
          bx(pen, child(Hn, [s * handL * 0.72, (p % 2) * 0.01, -chord * 0.4], 0, s * (0.25 * spread + pa), 0),
             [s * handL * 0.2, 0, 0], [handL * 0.5, 0.05, chord * 0.32], A.tip);
        }
      }
    }
    // the head
    var look = S.look || 0, peck = S.peck || 0;
    var hs = L * (D.plump ? 0.32 : 0.37);
    if (D.neckLen) hs = L * 0.25;
    var Hd;
    if (D.neckLen) {
      // a long neck in two bones: up and forward standing (a swan's S),
      // straight out ahead in flight, bent right down to feed
      var nl = D.neckLen * L * 0.5, flyN = smooth(spread);
      var t1 = lerp(D.sNeck ? -0.3 : 0.25, 1.4, flyN) + peck * 1.0 + stance;
      var t2 = lerp(D.sNeck ? 0.75 : 0.1, 0.05, flyN) + peck * 0.7;
      var N1 = child(B, [0, h * 0.3, L * 0.36], t1, look * 0.3, 0);
      bx(pen, N1, [0, nl / 2, 0], [hs * 0.6, nl * 1.12, hs * 0.6], A.neck || A.head);
      var N2 = child(N1, [0, nl, 0], t2, look * 0.3, 0);
      bx(pen, N2, [0, nl / 2, 0], [hs * 0.5, nl * 1.12, hs * 0.5], A.neck || A.head);
      if (!far) bx(pen, N2, [0, 0, 0], [hs * 0.62, hs * 0.56, hs * 0.62], A.neck || A.head);
      Hd = child(N2, [0, nl, 0], -(t1 + t2) + stance + peck * 0.9 + (S.headPitch || 0), look * 0.4, 0);
    } else {
      Hd = child(B, [0, h * 0.42 - peck * h * 0.9, L * 0.45 + (S.bobFwd || 0)], peck * 1.1 + (S.headPitch || 0) + stance,
                 look, 0);
    }
    if (A.neck && !far) bx(pen, Hd, [0, -hs * 0.32, -hs * 0.2], [hs * 1.12, hs * 0.9, hs * 1.06], A.neck, { m: 'metal' });
    if (A.kind === 'duck' && !A.hen && !far) bx(pen, Hd, [0, -hs * 0.62, -hs * 0.12], [hs * 1.08, 0.12, hs * 1.1], D.collar);
    if (A.kind === 'vulture') bx(pen, Hd, [0, -hs * 0.55, -hs * 0.35], [hs * 1.6, hs * 0.5, hs * 1.2], D.ruff, { rx: 0.4 });
    bx(pen, Hd, [0, 0, 0], [hs, hs, hs * 1.15], A.head, D.gloss ? { m: 'metal' } : null);
    var bl = D.beakLen * L * 0.7;
    var front = hs * 0.555;
    if (D.flat) {
      bx(pen, Hd, [0, -hs * 0.14, front + bl / 2], [hs * 0.56, hs * 0.16, bl], A.beak);
    } else {
      // two blocks, the tip narrower than the base
      bx(pen, Hd, [0, -hs * 0.06, front + bl * 0.28], [hs * 0.36, hs * 0.3, bl * 0.6], A.beak);
      bx(pen, Hd, [0, -hs * 0.08, front + bl * 0.72], [hs * 0.22, hs * 0.18, bl * 0.5], A.beak);
      if (D.hook) bx(pen, Hd, [0, -hs * 0.2, front + bl * 0.92], [hs * 0.18, hs * 0.26, hs * 0.16], A.beak);
    }
    if (D.pouch) bx(pen, Hd, [0, -hs * 0.44, front + bl * 0.45], [hs * 0.48, hs * 0.52 + (S.gulp || 0) * 0.4, bl * 0.86], D.pouch);
    if (D.beakTip) bx(pen, Hd, [0, -hs * 0.3, front + bl * 0.95], [hs * 0.26, bl * 0.34, hs * 0.22], D.beakTip, { rx: PI * 0.75 });
    if (D.knob && !far) bx(pen, Hd, [0, hs * 0.1, front + hs * 0.08], [hs * 0.28, hs * 0.28, hs * 0.2], D.knob);
    if (D.crest && !far) bx(pen, Hd, [0, hs * 0.1, -hs * 0.9], [0.06, 0.06, hs * 1.6], D.crest, { rx: -0.25 });
    if (!far) {
      if (D.cheek) {
        for (var ck = -1; ck <= 1; ck += 2) {
          bx(pen, Hd, [ck * hs * 0.42, -hs * 0.2, -hs * 0.05], [hs * 0.18, hs * 0.5, hs * 0.4], D.cheek);
        }
      }
      for (var e = -1; e <= 1; e += 2) {
        bx(pen, Hd, [e * hs * 0.52, hs * 0.12, hs * 0.22], [hs * 0.06, hs * 0.24, hs * 0.24], '#f4f0e0');
        bx(pen, Hd, [e * hs * 0.55, hs * 0.13, hs * 0.25], [hs * 0.04, hs * 0.15, hs * 0.15], '#0e0c0c');
      }
      if (D.comb) {
        var cs = A.rooster ? 1.5 : 1;
        for (var c = 0; c < 3; c++) {
          bx(pen, Hd, [0, hs * 0.55 + (c === 1 ? 0.08 : 0) * cs, hs * (0.25 - c * 0.22)], [0.12, 0.3 * cs, 0.2 * cs], D.comb);
        }
        bx(pen, Hd, [0, -hs * 0.55, hs * 0.42], [0.12, 0.3 * cs, 0.16], D.comb);
      }
    }
    // the legs and feet
    var legs = S.legs || 0;
    if (legs > 0.05 && !far) {
      var lh = L * legLen * legs;
      for (var g = -1; g <= 1; g += 2) {
        var step = S.step ? Math.sin(S.step + (g > 0 ? PI : 0)) : 0;
        var top = point(B, [g * w * 0.22, -h * 0.35, 0.02]);
        if (S.oneLeg && g > 0) {
          // the other leg folded up under the belly
          var knee = point(B, [g * w * 0.22, -h * 0.35 - lh * 0.45, -0.3]);
          brod(pen, top, knee, 0.1 * A.k, D.leg);
          brod(pen, knee, point(B, [g * w * 0.2, -h * 0.4, 0.25]), 0.09 * A.k, D.leg);
          continue;
        }
        var foot = point(F, [g * w * 0.22, 0.05, step * L * 0.18]);
        if (S.swim) foot = point(F, [g * w * 0.22, h * 0.05, -L * 0.2 + step * 0.2]);
        brod(pen, top, foot, 0.1 * A.k, D.leg);
        if (S.swim) continue;
        var Ft = frame(foot, S.yaw, A.k);
        for (var to = -1; to <= 1; to++) {
          bx(pen, Ft, [to * 0.1, 0, 0.2], [0.07, 0.05, 0.42], D.leg, { ry: to * 0.45 });
        }
      }
    }
  }

  // ============================================================ the herd
  /* A herd (or a flock of sheep, a sounder of pigs, a pen of horses) going
     about its day in ``area`` ([x0, x1, z0, z1], at height ``y``).

     The day is the same on every screen: each animal has its own rhythm
     of "epochs" (a quarter to half a minute each), and in each it walks
     to a spot near where the herd as a whole is drifting -- picked by
     hashing its seed with the epoch number -- and then grazes there, or
     stands and looks about, or lies down and chews.  That is all closed
     form in the wall clock, so a screen that joins late finds every sheep
     exactly where the others see it.  On top of it each animal keeps an
     offset of its own: when somebody comes close it looks up, then edges
     away, then runs, and the panic spreads to its neighbours; when the
     coast is clear it walks back to where its day says it should be. */
  /* An animal's footprint: a segment along its heading, from rump to
     chest, swept by half its width. */
  function capsule(m) {
    var D = m.A.D, k = m.A.k, half = D.body[2] * k * 0.36;
    var sy = Math.sin(m.S.yaw), cy = Math.cos(m.S.yaw);
    return { ax: m.cur[0] - sy * half, az: m.cur[1] - cy * half, bx: m.cur[0] + sy * (half + D.head.len * k * 0.5),
             bz: m.cur[1] + cy * (half + D.head.len * k * 0.5), r: D.body[0] * k * 0.5 };
  }
  function closest(px, pz, ax, az, bx, bz) {
    var dx = bx - ax, dz = bz - az, l2 = dx * dx + dz * dz || 1e-6;
    var u = clamp(((px - ax) * dx + (pz - az) * dz) / l2, 0, 1);
    return [ax + dx * u, az + dz * u];
  }
  /* The nearest approach of two capsules' segments, and the direction from
     the first to the second there. */
  function segGap(p, q) {
    var best = { d: 1e9, nx: 1, nz: 0 };
    var tries = [[p.ax, p.az, q], [p.bx, p.bz, q], [q.ax, q.az, p], [q.bx, q.bz, p]];
    for (var i = 0; i < 4; i++) {
      var t = tries[i], c = closest(t[0], t[1], t[2].ax, t[2].az, t[2].bx, t[2].bz);
      var dx = c[0] - t[0], dz = c[1] - t[1], d = Math.hypot(dx, dz);
      if (d < best.d) {
        var flip = i < 2 ? 1 : -1;
        best = { d: d, nx: (d > 1e-4 ? dx / d : 1) * flip, nz: (d > 1e-4 ? dz / d : 0) * flip };
      }
    }
    return best;
  }

  function Herd(spec, ctx, o) {
    o = o || {};
    var area = o.area || spec.area || [spec.p[0] - 25, spec.p[0] + 25, spec.p[2] - 25, spec.p[2] + 25];
    var y0 = o.y !== undefined ? o.y : spec.p[1];
    var n = o.n || spec.n || 6;
    var kinds = o.kinds || [o.kind || 'sheep'];
    var seed = (o.seed !== undefined ? o.seed : (spec.seed || 0)) + Math.round(spec.p[0] * 7 + spec.p[2] * 13);
    var margin = o.margin !== undefined ? o.margin : 2.5;
    var spread = o.spread || Math.min(18, Math.max(6, Math.sqrt((area[1] - area[0]) * (area[3] - area[2])) * 0.3));
    var avoid = o.avoid || spec.avoid || [];
    var pace = o.pace || 1;
    var members = [];
    var cx = (area[0] + area[1]) / 2, cz = (area[2] + area[3]) / 2;
    var ax = Math.max(0, (area[1] - area[0]) / 2 - margin - spread * 0.6);
    var az = Math.max(0, (area[3] - area[2]) / 2 - margin - spread * 0.6);
    var scares = [];
    var calledAt = -30;

    function centre(tt) {
      return [cx + ax * 0.8 * Math.sin(tt * 0.0061 + seed * 0.37), cz + az * 0.8 * Math.sin(tt * 0.0047 + seed * 0.71)];
    }
    function clampIn(p) {
      p[0] = clamp(p[0], area[0] + margin, area[1] - margin);
      p[1] = clamp(p[1], area[2] + margin, area[3] - margin);
      for (var i = 0; i < avoid.length; i++) {
        var r = avoid[i];
        if (p[0] > r[0] && p[0] < r[1] && p[1] > r[2] && p[1] < r[3]) {
          var d = [p[0] - r[0], r[1] - p[0], p[1] - r[2], r[3] - p[1]];
          var m = Math.min(d[0], d[1], d[2], d[3]);
          if (m === d[0]) p[0] = r[0]; else if (m === d[1]) p[0] = r[1];
          else if (m === d[2]) p[1] = r[2]; else p[1] = r[3];
        }
      }
      return p;
    }
    /* Where an animal means to be in epoch ``e``: its place in the herd for
       this stretch of the day (a new one every five epochs or so -- the
       herd moving on), plus a step or two of grazing about it. */
    function spot(m, e) {
      var tt = (e * m.epoch) - m.phase;
      var c = m.anchor ? m.anchor : centre(tt);
      var reach = m.anchor ? m.roam : spread;
      var era = Math.floor((e + m.i * 1.7) / 5);
      var a = h2(m.seed, era * 3 + 1) * TAU, d = Math.sqrt(h2(m.seed, era * 3 + 2)) * reach;
      var ja = h2(m.seed, e * 5 + 3) * TAU, jd = Math.sqrt(h2(m.seed, e * 5 + 4)) * Math.min(3, reach * 0.5);
      return clampIn([c[0] + Math.cos(a) * d + Math.cos(ja) * jd, c[1] + Math.sin(a) * d + Math.sin(ja) * jd]);
    }
    function plan(m, t) {
      var Tm = m.epoch, u = (t + m.phase) / Tm, e = Math.floor(u), f = u - e;
      var a = spot(m, e - 1), b = spot(m, e);
      var dx = b[0] - a[0], dz = b[1] - a[1], d = Math.hypot(dx, dz);
      var walkT = d / (m.A.D.walk * pace * (0.85 + h2(m.seed, e) * 0.3));
      var fw = Math.min(0.8, walkT / Tm);
      var heading = Math.atan2(dx, dz);
      if (f < fw && d > 0.3) {
        var s = f / fw, k = smooth(s);
        return { x: a[0] + dx * k, z: a[1] + dz * k, moving: true, face: heading, act: 'walk' };
      }
      var left = (1 - f) * Tm, idle = (f - fw) * Tm;
      var roll = h2(m.seed, e * 7 + 5), D = m.A.D;
      var act = roll < D.graze ? 'graze' : (roll < D.graze + D.lie && (1 - fw) * Tm > 10 ? 'lie' : 'stand');
      if (act === 'lie' && (left < 3 || idle < 1.5)) act = 'stand';
      // grazing, it shuffles forward a step now and then
      var shuffle = act === 'graze' ? (Math.floor(idle / 4) + smooth((idle % 4) - 3)) * 0.35 : 0;
      return { x: b[0] + Math.sin(heading) * shuffle, z: b[1] + Math.cos(heading) * shuffle, moving: false,
               face: heading + (h2(m.seed, e * 5 + 9) - 0.5) * 1.6, act: act };
    }

    for (var i = 0; i < n; i++) {
      var kind = kinds[i % kinds.length];
      var ms = seed * 31 + i * 7.31;
      var A = quad(kind, ms, o.look ? o.look(i) : null);
      var m = { A: A, i: i, seed: ms, epoch: lerp(16, 30, h2(ms, 50)), phase: h2(ms, 51) * 300,
                off: [0, 0], sep: [0, 0], panic: 0, flee: [0, 0], fleeAt: -10 };
      if (o.anchors && o.anchors[i]) { m.anchor = o.anchors[i]; m.roam = o.roam || 3; m.y = o.ys ? o.ys[i] : y0; }
      var p0 = plan(m, Rigs.clock());
      m.cur = [p0.x, p0.z];
      m.S = newState([p0.x, m.y !== undefined ? m.y : y0, p0.z], p0.face, ms);
      members.push(m);
    }

    function threats(ctx2, t) {
      var out = [];
      var ps = ctx2 && ctx2.players ? ctx2.players() : [];
      for (var i = 0; i < ps.length; i++) if (ps[i] && ps[i].pos && ps[i].alive !== false) out.push({ p: ps[i].pos, k: 1 });
      var zs = ctx2 && ctx2.zombies ? ctx2.zombies() : [];
      for (i = 0; i < zs.length; i++) if (zs[i] && zs[i].pos) out.push({ p: zs[i].pos, k: 1.5 });
      for (i = scares.length - 1; i >= 0; i--) {
        if (t - scares[i].at > scares[i].dur) { scares.splice(i, 1); continue; }
        out.push({ p: scares[i].p, k: scares[i].k, shot: true });
      }
      return out;
    }

    return {
      radius: Math.max(area[1] - area[0], area[3] - area[2]) / 2 + 30,
      at: [cx, y0, cz],
      members: members,
      event: function (kind, msg) {
        var from = msg && (msg.from || msg.p || msg.pos);
        var big = kind === 'blast' || kind === 'roar' || kind === 'lure' || kind === 'scream';
        if (kind !== 'shot' && !big) return;
        if (from && Math.hypot(from[0] - cx, from[2] - cz) > 160) return;
        scares.push({ p: from || [cx, y0, cz], at: Rigs.clock(), dur: big ? 4 : 2.2, k: big ? 3.2 : 2.2 });
      },
      update: function (dt, t, ctx2) {
        var th = threats(ctx2, t);
        var i, j, m, D;
        // 1. each animal's own fright
        for (i = 0; i < members.length; i++) {
          m = members[i]; D = m.A.D;
          var best = 0, dir = [0, 0], look = null;
          for (j = 0; j < th.length; j++) {
            var q = th[j], dx = m.cur[0] - q.p[0], dz = m.cur[1] - q.p[2];
            var d = Math.hypot(dx, dz) || 0.01;
            var reach = (D.alert || 20) * (q.shot ? 2.2 : q.k);
            if (d > reach) continue;
            var fear = D.flee ? clamp((D.flee * q.k * (q.shot ? 1.6 : 1) - d) / (D.flee * 0.8), 0, 1) : 0;
            var interest = 1 - d / reach;
            if (fear > best) { best = fear; dir = [dx / d, dz / d]; }
            if (!look || interest > look.i) look = { p: q.p, i: interest };
          }
          m.ownPanic = best;
          m.fleeDir = dir;
          m.look = look;
        }
        // 2. panic runs through the herd
        for (i = 0; i < members.length; i++) {
          m = members[i];
          var p = m.ownPanic, fd = m.fleeDir.slice();
          for (j = 0; j < members.length; j++) {
            if (i === j) continue;
            var o2 = members[j];
            if (o2.ownPanic < 0.35) continue;
            var dd = Math.hypot(o2.cur[0] - m.cur[0], o2.cur[1] - m.cur[1]);
            if (dd > 12) continue;
            var catching = o2.ownPanic * 0.75 * (1 - dd / 12);
            if (catching > p) { p = catching; fd = o2.fleeDir.slice(); }
          }
          m.panic = approach(m.panic, p, p > m.panic ? 6 : 0.8, dt);
          if (p > 0.05) m.flee = fd;
        }
        // 3. move: the plan, or away
        for (i = 0; i < members.length; i++) {
          m = members[i]; D = m.A.D;
          var pl = plan(m, t);
          var target, speedCap;
          if (m.panic > 0.08) {
            var run = lerp(D.trot, D.run, clamp(m.panic, 0, 1));
            // turned by the fence: slide along it rather than into it
            var fx = m.flee[0], fz = m.flee[1];
            var nxp = m.cur[0] + fx * 3, nzp = m.cur[1] + fz * 3;
            if (nxp < area[0] + margin || nxp > area[1] - margin) fx *= -0.2;
            if (nzp < area[2] + margin || nzp > area[3] - margin) fz *= -0.2;
            var fl = Math.hypot(fx, fz) || 1;
            target = [m.cur[0] + fx / fl * run * dt, m.cur[1] + fz / fl * run * dt];
            speedCap = run;
            m.fleeAt = t;
          } else {
            target = clampIn([pl.x + m.sep[0], pl.z + m.sep[1]]);
            // back to where the day says it should be, at a walk (a trot if far)
            var gap = Math.hypot(target[0] - m.cur[0], target[1] - m.cur[1]);
            speedCap = gap > 6 ? D.trot : D.walk * 1.6;
          }
          var mx = target[0] - m.cur[0], mz = target[1] - m.cur[1], ml = Math.hypot(mx, mz);
          var stepMax = speedCap * dt;
          if (ml > stepMax) { mx *= stepMax / ml; mz *= stepMax / ml; }
          m.cur[0] += mx; m.cur[1] += mz;
          if (m.anchor) {
            // a hillside sheep stands on its own patch of ground: it may
            // shy off it, but never far, or it would be walking on air
            var ax2 = m.cur[0] - m.anchor[0], az2 = m.cur[1] - m.anchor[1], ad = Math.hypot(ax2, az2);
            var lim = m.roam + 2.5;
            if (ad > lim) { m.cur[0] = m.anchor[0] + ax2 / ad * lim; m.cur[1] = m.anchor[1] + az2 / ad * lim; }
          }
          m.moving = pl.moving || ml > 0.05;
          m.want = pl;
        }
        // 4. personal space: each body a capsule along its own heading, so
        // two can stand shoulder to shoulder but never one inside another
        for (var pass = 0; pass < 2; pass++) {
          for (i = 0; i < members.length; i++) {
            for (j = i + 1; j < members.length; j++) {
              var a = members[i], b = members[j];
              var ca = capsule(a), cb = capsule(b);
              var hit = segGap(ca, cb);
              var need = ca.r + cb.r;
              if (hit.d < need) {
                // they step apart: the push goes on where each means to
                // stand, and they walk there, rather than being shoved
                // about frame by frame against where their day puts them
                var push = (need - hit.d) * 0.5;
                var nx = hit.nx, nz = hit.nz;
                a.sep[0] -= nx * push * 0.5; a.sep[1] -= nz * push * 0.5;
                b.sep[0] += nx * push * 0.5; b.sep[1] += nz * push * 0.5;
                if (hit.d < need * 0.6) {
                  var shove = (need * 0.6 - hit.d) * 0.5;
                  a.cur[0] -= nx * shove; a.cur[1] -= nz * shove;
                  b.cur[0] += nx * shove; b.cur[1] += nz * shove;
                }
              }
            }
          }
        }
        for (i = 0; i < members.length; i++) {
          var sp = members[i].sep, lim2 = spread * 0.8;
          sp[0] = clamp(approach(sp[0], 0, 0.03, dt), -lim2, lim2);
          sp[1] = clamp(approach(sp[1], 0, 0.03, dt), -lim2, lim2);
        }
        // 5. animate
        var callerNear = false, v = ctx2 && ctx2.viewer ? ctx2.viewer() : null;
        for (i = 0; i < members.length; i++) {
          m = members[i]; D = m.A.D;
          clampIn(m.cur);
          var w = m.want || {};
          var alert = m.panic > 0.08 ? 1 : (m.look ? clamp(m.look.i * 2, 0, 1) : 0);
          drive(m.A, m.S, [m.cur[0], m.y !== undefined ? m.y : y0, m.cur[1]], dt, t, {
            graze: w.act === 'graze' ? 1 : 0, lie: w.act === 'lie' ? 1 : 0,
            look: m.look && m.look.i > 0.15 ? m.look.p : null, alert: alert, face: w.face
          });
          if (v && v.eye && Math.hypot(v.eye[0] - m.cur[0], v.eye[2] - m.cur[1]) < 90) callerNear = true;
          if (m.panic > 0.6 && t - (m.cried || -10) > 3 && ctx2 && ctx2.sound && D.call && h2(m.seed, Math.floor(t)) < 0.3) {
            m.cried = t; ctx2.sound(D.call, [m.cur[0], y0, m.cur[1]], 0.7);
          }
          // the one that stands its ground lets you know about it
          if (!D.flee && m.look && m.look.i > 0.45) {
            m.S.kick = 0;
            if (t - (m.snorted || -10) > 5) {
              m.snorted = t;
              m.pawUntil = t + 1.4;
              if (ctx2 && ctx2.sound) ctx2.sound('fa_snort', [m.cur[0], y0, m.cur[1]], 0.8);
            }
          }
          m.S.paw = m.pawUntil && t < m.pawUntil ? Math.max(0, Math.sin((m.pawUntil - t) * 9)) : 0;
        }
        if (callerNear && t - calledAt > 7 && ctx2 && ctx2.sound) {
          var slot = Math.floor(t / 7);
          if (h2(seed, slot) < 0.45) {
            var who = members[Math.floor(h2(seed + 1, slot) * members.length)];
            if (who && who.A.D.call) ctx2.sound(who.A.D.call, [who.cur[0], y0, who.cur[1]], 0.45);
          }
          calledAt = t;
        }
      },
      draw: function (pen, t) {
        var eye = pen.eye;
        for (var i = 0; i < members.length; i++) {
          var m = members[i];
          var d = eye ? Math.hypot(m.S.pos[0] - eye[0], m.S.pos[1] - eye[1], m.S.pos[2] - eye[2]) : 0;
          if (d > 420) continue;
          drawQuad(pen, m.A, m.S, t, d < 60 ? 2 : (d < 170 ? 1 : 0));
        }
      }
    };
  }

  // =========================================================== the flock
  /* Birds: they sit (on ``perches``, a list of points, or about the ground
     of ``area``), they forage -- hopping, pecking, looking about -- and
     when something comes at them, or a shot goes off, they're up: a burst
     of wingbeats, a climb, a wheel or two round the place at a safe
     height, and back down again once it's quiet.  ``soar`` birds (gulls,
     vultures) never land: they circle on the wind, beating now and then
     and otherwise gliding, banked into the turn. */
  function Flock(spec, ctx, o) {
    o = o || {};
    var kind = o.kind || 'crow';
    var D = BIRD[kind] || BIRD.crow;
    var n = o.n || spec.n || 5;
    var mode = o.mode || 'perch';
    var perches = o.perches || null;
    var area = o.area || spec.area || null;
    var y0 = o.y !== undefined ? o.y : spec.p[1];
    var centre = o.centre || [spec.p[0], spec.p[1], spec.p[2]];
    var R = o.r || spec.r || 20;
    var alt = o.alt !== undefined ? o.alt : 14;
    var water = o.water !== undefined ? o.water : null;
    var seed = (spec.seed || 0) + Math.round(spec.p[0] * 3 + spec.p[2] * 5);
    var birds = [];
    var scareAt = -100, scareFrom = null;
    var calledAt = -30;

    function home(i) {
      if (perches && perches.length) return perches[i % perches.length].slice();
      if (area) {
        return [lerp(area[0], area[1], h2(seed + i, 3)), area[4] !== undefined ? area[4] : y0,
                lerp(area[2], area[3], h2(seed + i, 4))];
      }
      var a = h2(seed + i, 5) * TAU, d = Math.sqrt(h2(seed + i, 6)) * R * 0.6;
      return [centre[0] + Math.cos(a) * d, y0, centre[2] + Math.sin(a) * d];
    }
    for (var i = 0; i < n; i++) {
      var A = bird(kind, seed * 17 + i * 5.7, o.look ? o.look(i) : null);
      var hp = home(i);
      var b = { A: A, i: i, seed: seed * 17 + i, home: hp, pos: hp.slice(), vel: [0, 0, 0],
                yaw: h2(seed + i, 7) * TAU, S: { pos: hp.slice(), yaw: 0, pitch: 0, roll: 0, spread: 0, flap: 0,
                                                     glide: 0, legs: 1, peck: 0, look: 0 },
                state: mode === 'soar' ? 'soar' : (mode === 'swim' ? 'swim' : 'sit'), timer: h2(seed, i) * 4,
                target: null, orbit: h2(seed + i, 8) * TAU };
      if (b.state === 'soar') b.pos = [centre[0] + Math.cos(b.orbit) * R, centre[1], centre[2] + Math.sin(b.orbit) * R];
      birds.push(b);
    }

    function startle(from, t) {
      if (t - scareAt < 1.5) return;
      scareAt = t; scareFrom = from;
      for (var i = 0; i < birds.length; i++) {
        var b = birds[i];
        if (b.state === 'soar') continue;
        if (D.grounded) { b.state = 'scatter'; b.timer = 1.6 + h2(b.seed, Math.floor(t)) * 1.2; continue; }
        b.state = 'fly';
        b.timer = 5 + h2(b.seed, Math.floor(t)) * 4;
        b.vel = [0, 9, 0];
        b.orbit = Math.atan2(b.pos[2] - centre[2], b.pos[0] - centre[0]);
      }
    }

    function steer(b, target, speed, dt, turn) {
      var dx = target[0] - b.pos[0], dy = target[1] - b.pos[1], dz = target[2] - b.pos[2];
      var d = Math.hypot(dx, dy, dz) || 1;
      var want = [dx / d * speed, dy / d * speed, dz / d * speed];
      var k = 1 - Math.exp(-(turn || 2.5) * dt);
      b.vel[0] += (want[0] - b.vel[0]) * k; b.vel[1] += (want[1] - b.vel[1]) * k; b.vel[2] += (want[2] - b.vel[2]) * k;
      b.pos[0] += b.vel[0] * dt; b.pos[1] += b.vel[1] * dt; b.pos[2] += b.vel[2] * dt;
      return d;
    }

    return {
      radius: (area ? Math.max(area[1] - area[0], area[3] - area[2]) / 2 : R) + alt + 40,
      at: centre,
      birds: birds,
      event: function (kind2, msg) {
        var from = msg && (msg.from || msg.p || msg.pos);
        if (kind2 !== 'shot' && kind2 !== 'blast' && kind2 !== 'roar' && kind2 !== 'lure' && kind2 !== 'scream') return;
        if (from && Math.hypot(from[0] - centre[0], from[2] - centre[2]) > (kind2 === 'shot' ? 90 : 140)) return;
        startle(from || centre, Rigs.clock());
      },
      update: function (dt, t, ctx2) {
        dt = Math.min(dt, 0.1);
        // something close?
        var ps = (ctx2 && ctx2.players ? ctx2.players() : []).concat(ctx2 && ctx2.zombies ? ctx2.zombies() : []);
        var shy = o.shy || (D.grounded ? 6 : 9);
        for (var j = 0; j < ps.length; j++) {
          var q = ps[j] && ps[j].pos;
          if (!q) continue;
          for (var i = 0; i < birds.length; i++) {
            var bb = birds[i];
            if (bb.state !== 'sit' && bb.state !== 'swim') continue;
            if (Math.hypot(q[0] - bb.pos[0], q[2] - bb.pos[2]) < shy && Math.abs(q[1] - bb.pos[1]) < 8) {
              startle(q, t);
              break;
            }
          }
        }
        var flying = 0;
        for (var k = 0; k < birds.length; k++) {
          var b = birds[k], S = b.S, A = b.A;
          b.timer -= dt;
          var spd = D.len * (D.glide > 0.7 ? 7 : 9) * (A.k);
          if (b.state === 'soar') {
            // circling on the wind
            b.orbit += dt * spd / Math.max(8, R) * (k % 2 ? 1 : 0.9);
            var rr = R * (0.8 + 0.25 * Math.sin(t * 0.13 + k));
            var tgt = [centre[0] + Math.cos(b.orbit) * rr, centre[1] + Math.sin(t * 0.3 + k * 1.7) * 3,
                       centre[2] + Math.sin(b.orbit) * rr];
            steer(b, tgt, spd, dt, 1.6);
            S.spread = 1; S.legs = 0;
            var beating = Math.sin(t * 0.4 + k * 2.3) > (D.glide * 2 - 1.2);
            S.glide = approach(S.glide, beating ? 0 : 1, 3, dt);
          } else if (b.state === 'fly') {
            flying++;
            if (b.timer > 0) {
              b.orbit += dt * spd / Math.max(10, R * 0.9);
              var r2 = Math.max(10, R * 0.9);
              var aim = [centre[0] + Math.cos(b.orbit) * r2, centre[1] + alt + Math.sin(t + k) * 2,
                         centre[2] + Math.sin(b.orbit) * r2];
              steer(b, aim, spd, dt, 2.2);
            } else {
              var dd = steer(b, [b.home[0], b.home[1] + 0.2, b.home[2]], Math.max(3, spd * 0.7), dt, 3.2);
              if (dd < 1.2) { b.state = mode === 'swim' ? 'swim' : 'sit'; b.vel = [0, 0, 0]; b.pos = b.home.slice(); b.timer = 2 + h2(b.seed, t) * 4; }
            }
            S.spread = approach(S.spread, 1, 8, dt);
            S.legs = approach(S.legs, b.timer <= 0 && Math.hypot(b.home[0] - b.pos[0], b.home[2] - b.pos[2]) < 5 ? 1 : 0, 5, dt);
            S.glide = approach(S.glide, b.vel[1] < -1 && D.glide > 0.2 ? 0.8 : (D.glide > 0.6 ? 0.5 : 0), 3, dt);
          } else if (b.state === 'scatter') {
            // the flightless: a flapping, squawking run away from it
            var away = scareFrom ? [b.pos[0] - scareFrom[0], b.pos[2] - scareFrom[2]] : [1, 0];
            var al = Math.hypot(away[0], away[1]) || 1;
            var run = [b.pos[0] + away[0] / al * 6, b.pos[1], b.pos[2] + away[1] / al * 6];
            if (area) { run[0] = clamp(run[0], area[0], area[1]); run[2] = clamp(run[2], area[2], area[3]); }
            steer(b, run, 7, dt, 5);
            b.pos[1] = (b.home[1]) + Math.abs(Math.sin(t * 9 + k)) * 0.8;
            S.spread = 0.8; S.glide = 0; S.legs = 1;
            if (b.timer <= 0) { b.state = 'sit'; b.home = [b.pos[0], b.home[1], b.pos[2]]; b.timer = 2; }
          } else {
            // sitting or swimming: small comings and goings
            b.vel = [0, 0, 0];
            S.spread = approach(S.spread, 0, 6, dt);
            S.legs = b.state === 'swim' ? 0.4 : 1;
            S.glide = 0;
            if (b.timer <= 0 && o.restless && b.state === 'sit' && h2(b.seed + 7, Math.floor(t * 3)) < o.restless) {
              // off for a turn round the place, then down on another perch
              b.state = 'fly';
              b.timer = 2 + h2(b.seed + 8, Math.floor(t)) * 4;
              b.vel = [0, 6, 0];
              b.orbit = Math.atan2(b.pos[2] - centre[2], b.pos[0] - centre[0]);
              if (perches && perches.length) b.home = perches[Math.floor(h2(b.seed + 9, Math.floor(t)) * perches.length)].slice();
              continue;
            }
            if (b.timer <= 0) {
              b.timer = 1.5 + h2(b.seed, Math.floor(t * 3)) * 4;
              var hopTo = null;
              if (area && !perches) {
                hopTo = [clamp(b.pos[0] + (h2(b.seed, t) - 0.5) * 6, area[0], area[1]), b.home[1],
                         clamp(b.pos[2] + (h2(b.seed + 1, t) - 0.5) * 6, area[2], area[3])];
              }
              b.walkTo = hopTo;
              b.lookTo = (h2(b.seed + 2, t) - 0.5) * 2.2;
              b.peckUntil = h2(b.seed + 3, t) < (area ? 0.55 : 0.2) ? t + 0.25 + h2(b.seed, t) * 0.4 : 0;
            }
            if (b.walkTo) {
              var wx = b.walkTo[0] - b.pos[0], wz = b.walkTo[2] - b.pos[2], wl = Math.hypot(wx, wz);
              if (wl > 0.1) {
                var ws = (D.walk === 'hop' ? 2.2 : 1.6) * dt;
                b.pos[0] += wx / wl * Math.min(ws, wl); b.pos[2] += wz / wl * Math.min(ws, wl);
                b.yaw = approachAngle(b.yaw, Math.atan2(wx, wz), 8, dt);
                S.step = (S.step || 0) + dt * 14;
                if (D.walk === 'hop') b.pos[1] = b.home[1] + Math.abs(Math.sin(S.step * 0.5)) * 0.35;
              } else { b.walkTo = null; b.pos[1] = b.home[1]; }
              b.home = [b.pos[0], b.home[1], b.pos[2]];
            }
            S.peck = approach(S.peck, b.peckUntil && t < b.peckUntil ? 1 : 0, 18, dt);
            // a bird snaps its head from one thing to the next
            S.look = approach(S.look, b.lookTo || 0, 14, dt);
            S.bobFwd = D.walk === 'bob' && b.walkTo ? Math.sin(S.step || 0) * 0.12 : 0;
            if (b.state === 'swim') {
              b.pos[1] = (water !== null ? water : b.home[1]) + Math.sin(t * 1.3 + k) * 0.04;
              var sa = t * 0.12 + k * 1.9;
              var sx = (area ? (area[0] + area[1]) / 2 : centre[0]) + Math.cos(sa) * (area ? (area[1] - area[0]) * 0.35 : R * 0.5);
              var sz = (area ? (area[2] + area[3]) / 2 : centre[2]) + Math.sin(sa * 1.3) * (area ? (area[3] - area[2]) * 0.35 : R * 0.5);
              var nx = lerp(b.pos[0], sx, dt * 0.25), nz = lerp(b.pos[2], sz, dt * 0.25);
              if (Math.hypot(nx - b.pos[0], nz - b.pos[2]) > 1e-4) b.yaw = approachAngle(b.yaw, Math.atan2(nx - b.pos[0], nz - b.pos[2]), 3, dt);
              b.pos[0] = nx; b.pos[2] = nz;
              b.home = b.pos.slice();
              S.swim = 1;
              // a dabble now and then: tail up, head under
              var dab = Math.sin(t * 0.5 + k * 2.1) > 0.92 ? 1 : 0;
              S.tailUp = approach(S.tailUp || 0, dab * 0.9, 6, dt);
            }
          }
          // flight attitude from the velocity
          var hv = Math.hypot(b.vel[0], b.vel[2]);
          if (hv > 0.5) {
            var ny = Math.atan2(b.vel[0], b.vel[2]);
            var turn = wrap(ny - b.yaw);
            b.yaw = approachAngle(b.yaw, ny, 6, dt);
            S.roll = approach(S.roll, clamp(-turn * 2.2, -0.75, 0.75), 4, dt);
            S.pitch = approach(S.pitch, clamp(-Math.atan2(b.vel[1], hv), -0.6, 0.6), 4, dt);
          } else {
            S.roll = approach(S.roll, 0, 6, dt);
            S.pitch = approach(S.pitch, b.state === 'swim' ? -(S.tailUp || 0) * 0.9 : 0, 6, dt);
          }
          if (S.spread > 0.05) S.flap = (S.flap || 0) + dt * TAU * D.flap * (1 - S.glide * 0.9) * (b.vel[1] > 2 ? 1.25 : 1);
          S.pos = b.pos;
          S.yaw = b.yaw;
        }
        if (flying && t - scareAt < 0.1 && ctx2 && ctx2.sound) ctx2.sound('fa_flap', centre, 0.6);
        var v = ctx2 && ctx2.viewer ? ctx2.viewer() : null;
        if ((D.call) && ctx2 && ctx2.sound && v && v.eye && Math.hypot(v.eye[0] - centre[0], v.eye[2] - centre[2]) < 100 &&
            t - calledAt > (flying ? 2 : 6)) {
          var slot = Math.floor(t / 6);
          if (flying || h2(seed, slot) < 0.4) ctx2.sound(D.call, centre, flying ? 0.6 : 0.35);
          calledAt = t;
        }
      },
      draw: function (pen, t) {
        var eye = pen.eye;
        if (o.twigs && perches && pen.near) {
          for (var w = 0; w < perches.length; w++) {
            var q = perches[w];
            pen.rod([q[0] - 1.1, q[1] - 0.05, q[2] - 0.3], [q[0] + 1.1, q[1] - 0.05, q[2] + 0.3], 0.14, '#5a4028');
          }
        }
        for (var i = 0; i < birds.length; i++) {
          var b = birds[i];
          var d = eye ? Math.hypot(b.pos[0] - eye[0], b.pos[1] - eye[1], b.pos[2] - eye[2]) : 0;
          if (d > 360) continue;
          drawBird(pen, b.A, b.S, t, d < 40 ? 2 : (d < 120 ? 1 : 0));
        }
      }
    };
  }

  /* A bird that something else moves (a heron's stalk, a penguin's dive, a
     line of pelicans): put it at ``pos`` this frame in ``mode`` -- 'stand'
     (walking if it moved), 'run' (wings half out), 'fly', 'swim',
     'slide' (on its belly) -- and its posture follows from how it moved.
     o: yaw (fixed heading), peck, look, spread, glide, gulp, oneLeg,
     tailUp, headPitch. */
  function place(A, S, pos, t, mode, o) {
    o = o || {};
    var dt = S.lastT ? clamp(t - S.lastT, 1e-3, 0.1) : 1 / 60;
    S.lastT = t;
    var prev = S.pos || pos;
    var vx = (pos[0] - prev[0]) / dt, vy = (pos[1] - prev[1]) / dt, vz = (pos[2] - prev[2]) / dt;
    if (Math.abs(vx) + Math.abs(vz) > 300) { vx = 0; vy = 0; vz = 0; }
    var v = S.vel || [0, 0, 0];
    S.vel = v = [approach(v[0], vx, 8, dt), approach(v[1], vy, 8, dt), approach(v[2], vz, 8, dt)];
    S.pos = pos.slice();
    var hv = Math.hypot(v[0], v[2]);
    var prevYaw = S.yaw || 0;
    if (o.yaw !== undefined) S.yaw = o.yaw;
    else if (hv > 0.3) S.yaw = approachAngle(prevYaw, Math.atan2(v[0], v[2]), mode === 'fly' ? 4 : 9, dt);
    else S.yaw = prevYaw;
    var D = A.D, fly = mode === 'fly';
    S.spread = approach(S.spread || 0, fly ? 1 : (o.spread || 0), 8, dt);
    S.legs = approach(S.legs === undefined ? 1 : S.legs, fly || mode === 'slide' ? 0 : (mode === 'swim' ? 0.4 : 1), 6, dt);
    S.swim = mode === 'swim' ? 1 : 0;
    if (fly) {
      var turn = wrap(S.yaw - prevYaw) / dt;
      S.roll = approach(S.roll || 0, clamp(-turn * 0.5, -0.7, 0.7), 4, dt);
      S.pitch = approach(S.pitch || 0, clamp(-Math.atan2(v[1], Math.max(hv, 0.5)), -0.8, 0.8), 4, dt);
      S.glide = approach(S.glide || 0, o.glide !== undefined ? o.glide : (v[1] < -0.5 ? 0.8 : D.glide * 0.6), 3, dt);
    } else {
      S.roll = approach(S.roll || 0, 0, 6, dt);
      S.pitch = approach(S.pitch || 0, mode === 'slide' ? 0 : 0, 6, dt);
      S.glide = 0;
    }
    if (S.spread > 0.05) S.flap = (S.flap || 0) + dt * TAU * D.flap * (1 - S.glide * 0.9) * (mode === 'run' ? 1.4 : 1);
    if (!fly && hv > 0.2) S.step = (S.step || 0) + dt * (5 + hv * 2.2);
    S.waddle = D.walk === 'waddle' && !fly && mode !== 'slide' && hv > 0.2 ? Math.sin(S.step || 0) * 0.14 :
      approach(S.waddle || 0, 0, 6, dt);
    S.peck = approach(S.peck || 0, o.peck || 0, 14, dt);
    S.look = approach(S.look || 0, o.look || 0, 10, dt);
    S.bobFwd = D.walk === 'bob' && hv > 0.2 ? Math.sin(S.step || 0) * 0.12 : 0;
    S.oneLeg = !!o.oneLeg && hv < 0.3 && !fly;
    S.gulp = o.gulp || 0;
    S.tailUp = o.tailUp || 0;
    S.headPitch = o.headPitch || 0;
  }

  // =========================================================== exports
  function draw(pen, A, S, t, lod) {
    if (A.type === 'bird') drawBird(pen, A, S, t, lod === undefined ? 2 : lod);
    else drawQuad(pen, A, S, t, lod === undefined ? 2 : lod);
  }
  /* A creature that something else moves (a stampede, a race, a bronc):
     make it with quad()/bird(), keep its state from state(), call drive()
     every frame with where it is now, and draw() it. */
  function state(pos, yaw, seed) { return newState(pos, yaw, seed || 0); }
  function lodFor(pen, p) {
    var e = pen.eye;
    if (!e) return 2;
    var d = Math.hypot(p[0] - e[0], p[1] - e[1], p[2] - e[2]);
    return d > 420 ? -1 : (d < 60 ? 2 : (d < 170 ? 1 : 0));
  }

  global.Fauna = {
    QUAD: QUAD, BIRD: BIRD, GAITS: GAITS,
    quad: quad, bird: bird, state: state, drive: drive, draw: draw, drawQuad: drawQuad, drawBird: drawBird,
    Herd: Herd, Flock: Flock, lod: lodFor, place: place, shade: shade, mix: mixHex, ik: ik
  };
})(window);
