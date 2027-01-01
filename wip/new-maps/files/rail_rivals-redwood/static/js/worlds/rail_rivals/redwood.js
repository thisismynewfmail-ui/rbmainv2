/* Rail Rivals -- Redwood Giants (app/game/maps/events/rail_rivals/redwood.py).

   One script for the line, loaded with the game after the world's own and
   on the world page for its picture:

   * its sounds: a tree creaking, cracking, coming down; the crosscut saw;
     a woodpecker, jays, frogs, the owl; the head saw, the donkey engine's
     whistle; the pancake landing, a splash, a fiddle, the wind organ, the
     slow beat of the heart root;
   * its painted faces (decals): bark, grain, planks, shingles, tree rings,
     the amber window, the lookout's map, posters;
   * its twist as the Game View draws it (RailTwists.timber, for the plugin
     static/js/worlds/rail_rivals.js; its server side is
     app/game/worlds/area_rules/rail_rivals/redwood.py): the saw going, the
     wedge, the creak, the shadow on the ground and the tree coming down on
     it, the log bucked up or hauled off, a new tree going up;
   * its moving scenery (rigs, all named rw_*);
   * its arrival scene and its world-page picture. */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2, PI = Math.PI;

  function flat(a, b) { return Math.hypot(a[0] - b[0], a[2] - b[2]); }
  function clamp(v, a, b) { return v < a ? a : (v > b ? b : v); }
  function smooth(k) { k = clamp(k, 0, 1); return k * k * (3 - 2 * k); }
  function mix(a, b, k) { return [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k]; }
  function lerp(a, b, k) { return a + (b - a) * k; }
  function h1(n) { var s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); }
  function seeded(n) {
    var x = (n * 2654435761) % 4294967296;
    return function () { x = (x * 1664525 + 1013904223) % 4294967296; return x / 4294967296; };
  }

  // ============================================================= sounds
  var GA = global.GameAudio;
  if (GA && GA.register) {
    // the trunk giving: a long groan, rising
    GA.register('rr_rw_creak', function (vol) {
      this.tone({ type: 'sawtooth', freq: 58, freqEnd: 118, dur: 1.7, gain: 0.075 * vol });
      this.tone({ type: 'triangle', freq: 210, freqEnd: 330, dur: 1.4, gain: 0.03 * vol });
      for (var i = 0; i < 7; i++) {
        this.later(120 + i * 190, function () {
          this.noise({ filter: 'bandpass', freq: 700 + Math.random() * 900, dur: 0.07, gain: 0.1 * vol });
        });
      }
    });
    GA.register('rr_rw_crack', function (vol) {
      this.noise({ filter: 'bandpass', freq: 1700, freqEnd: 500, dur: 0.12, gain: 0.34 * vol });
      this.later(90, function () { this.noise({ filter: 'bandpass', freq: 1100, freqEnd: 300, dur: 0.16, gain: 0.26 * vol }); });
    });
    // ... and landing
    GA.register('rr_rw_thud', function (vol) {
      this.noise({ filter: 'lowpass', freq: 420, freqEnd: 40, dur: 1.1, gain: 0.5 * vol });
      this.tone({ type: 'sine', freq: 74, freqEnd: 26, dur: 0.9, gain: 0.36 * vol });
      for (var i = 0; i < 8; i++) {
        this.later(140 + i * 90, function () {
          this.noise({ filter: 'highpass', freq: 2400, dur: 0.16, gain: 0.05 * vol * (1 - i / 10) });
        });
      }
    });
    // one stroke of a crosscut saw: out, and back
    GA.register('rr_rw_saw', function (vol) {
      this.noise({ filter: 'bandpass', freq: 1500, freqEnd: 2600, dur: 0.26, gain: 0.13 * vol });
      this.later(300, function () { this.noise({ filter: 'bandpass', freq: 2500, freqEnd: 1300, dur: 0.24, gain: 0.1 * vol }); });
    });
    GA.register('rr_rw_wedge', function (vol) {
      this.tone({ type: 'square', freq: 640, freqEnd: 420, dur: 0.07, gain: 0.12 * vol });
      this.noise({ filter: 'bandpass', freq: 2100, dur: 0.06, gain: 0.2 * vol });
    });
    GA.register('rr_rw_grow', function (vol) {
      this.tone({ type: 'sine', freq: 180, freqEnd: 720, dur: 0.8, gain: 0.08 * vol });
      this.later(620, function () { this.tone({ type: 'triangle', freq: 880, freqEnd: 940, dur: 0.18, gain: 0.07 * vol }); });
    });
    GA.register('rr_rw_peck', function (vol) {
      for (var i = 0; i < 9; i++) {
        this.later(i * 55, function () { this.tone({ type: 'square', freq: 520, freqEnd: 260, dur: 0.03, gain: 0.05 * vol }); });
      }
    });
    GA.register('rr_rw_jay', function (vol) {
      [0, 210, 420].forEach(function (ms) {
        this.later(ms, function () { this.tone({ type: 'sawtooth', freq: 1900, freqEnd: 1300, dur: 0.13, gain: 0.03 * vol }); });
      }, this);
    });
    GA.register('rr_rw_owl', function (vol) {
      [0, 420, 640, 1150].forEach(function (ms, i) {
        this.later(ms, function () { this.tone({ type: 'sine', freq: i === 3 ? 300 : 330, freqEnd: 285, dur: i === 3 ? 0.6 : 0.2, gain: 0.11 * vol }); });
      }, this);
    });
    GA.register('rr_rw_bigsaw', function (vol) {
      this.tone({ type: 'sawtooth', freq: 410, freqEnd: 330, dur: 1.5, gain: 0.03 * vol });
      this.noise({ filter: 'bandpass', freq: 3000, freqEnd: 2200, dur: 1.5, gain: 0.07 * vol });
    });
    GA.register('rr_rw_donkey', function (vol) {
      this.tone({ type: 'square', freq: 620, freqEnd: 640, dur: 0.22, gain: 0.05 * vol });
      this.later(300, function () { this.tone({ type: 'square', freq: 620, freqEnd: 600, dur: 0.5, gain: 0.05 * vol }); });
      for (var i = 0; i < 5; i++) {
        this.later(800 + i * 170, function () { this.noise({ freq: 700, freqEnd: 160, dur: 0.12, gain: 0.1 * vol }); });
      }
    });
    GA.register('rr_rw_flop', function (vol) {
      this.noise({ filter: 'lowpass', freq: 500, freqEnd: 120, dur: 0.22, gain: 0.22 * vol });
      this.later(140, function () { this.noise({ filter: 'highpass', freq: 3200, dur: 0.7, gain: 0.05 * vol }); });
    });
    GA.register('rr_rw_splash', function (vol) {
      this.noise({ filter: 'bandpass', freq: 900, freqEnd: 300, dur: 0.6, gain: 0.26 * vol });
      this.later(120, function () { this.noise({ filter: 'highpass', freq: 2600, dur: 0.5, gain: 0.08 * vol }); });
    });
    GA.register('rr_rw_fiddle', function (vol) {
      [784, 880, 988, 880, 784, 659, 784, 988].forEach(function (f, i) {
        this.later(i * 140, function () { this.tone({ type: 'sawtooth', freq: f, freqEnd: f * 1.006, dur: 0.15, gain: 0.022 * vol }); });
      }, this);
    });
    // the wind organ: a slow chord out of hollow logs
    GA.register('rr_rw_organ', function (vol) {
      [131, 196, 262, 330].forEach(function (f, i) {
        this.later(i * 420, function () {
          this.tone({ type: 'sine', freq: f, freqEnd: f * 0.995, dur: 3.2, gain: 0.06 * vol });
          this.tone({ type: 'triangle', freq: f * 2, freqEnd: f * 1.99, dur: 2.4, gain: 0.015 * vol });
        });
      }, this);
    });
    GA.register('rr_rw_heart', function (vol) {
      this.tone({ type: 'sine', freq: 52, freqEnd: 38, dur: 0.34, gain: 0.3 * vol });
      this.later(330, function () { this.tone({ type: 'sine', freq: 46, freqEnd: 34, dur: 0.42, gain: 0.22 * vol }); });
    });
    GA.register('rr_rw_bell', function (vol) {
      for (var i = 0; i < 6; i++) {
        this.later(i * 120, function () { this.tone({ type: 'triangle', freq: 1760, freqEnd: 1740, dur: 0.3, gain: 0.05 * vol }); });
      }
    });
    GA.register('rr_rw_snore', function (vol) {
      this.noise({ filter: 'lowpass', freq: 260, freqEnd: 420, dur: 0.9, gain: 0.11 * vol });
      this.later(1100, function () { this.tone({ type: 'sine', freq: 900, freqEnd: 700, dur: 0.5, gain: 0.012 * vol }); });
    });
    GA.register('rr_rw_chop', function (vol) {
      this.noise({ filter: 'bandpass', freq: 900, freqEnd: 300, dur: 0.1, gain: 0.26 * vol });
      this.tone({ type: 'triangle', freq: 240, freqEnd: 130, dur: 0.1, gain: 0.12 * vol });
    });
    GA.register('rr_rw_cheer', function (vol) {
      this.noise({ filter: 'bandpass', freq: 1000, dur: 1.3, gain: 0.09 * vol });
      this.noise({ filter: 'bandpass', freq: 1900, freqEnd: 1500, dur: 1.0, gain: 0.05 * vol });
    });
    GA.register('rr_rw_quack', function (vol) {
      this.tone({ type: 'sawtooth', freq: 520, freqEnd: 380, dur: 0.14, gain: 0.05 * vol });
    });
  }

  // ============================================================= decals
  /* The forest's painted faces, drawn once into the atlas the first time
     anything asks for them (a map part names them in its "dec").  The
     patterns -- bark, grain, planks, shingles -- are clear between their
     lines, so one of each serves every colour of wood. */
  var T = global.Textures;
  var S = (T && T.CELL) || 128;
  function painter(name, fn) { if (T && T.registerPainter) T.registerPainter(name, fn); }

  // redwood bark: long plates and the furrows between them, running up
  painter('rw_bark', function (c) {
    var rnd = seeded(17);
    c.clearRect(0, 0, S, S);
    for (var i = 0; i < 15; i++) {
      var x = i * S / 15 + rnd() * 5, w = 1.6 + rnd() * 4.4, y = -10;
      c.fillStyle = rnd() < 0.62 ? 'rgba(38,12,4,' + (0.16 + rnd() * 0.2).toFixed(2) + ')'
                                 : 'rgba(255,196,146,' + (0.08 + rnd() * 0.12).toFixed(2) + ')';
      c.beginPath(); c.moveTo(x, y);
      var pts = [];
      for (var k = 0; k <= 8; k++) { pts.push([x + (rnd() - 0.5) * 6, k * S / 8]); }
      pts.forEach(function (p) { c.lineTo(p[0], p[1]); });
      for (k = 8; k >= 0; k--) c.lineTo(pts[k][0] + w * (0.5 + rnd() * 0.8), pts[k][1]);
      c.fill();
    }
    c.strokeStyle = 'rgba(38,12,4,0.2)'; c.lineWidth = 1.4;
    for (i = 0; i < 9; i++) {
      var sx = rnd() * S, sy = rnd() * S;
      c.beginPath(); c.moveTo(sx, sy); c.lineTo(sx + 6 + rnd() * 9, sy + 3 + rnd() * 5); c.stroke();
    }
  });
  // sawn wood, its grain running up
  painter('rw_grain', function (c) {
    var rnd = seeded(23);
    c.clearRect(0, 0, S, S);
    for (var i = 0; i < 20; i++) {
      var x = rnd() * S;
      c.strokeStyle = 'rgba(96,44,14,' + (0.1 + rnd() * 0.16).toFixed(2) + ')'; c.lineWidth = 0.8 + rnd() * 1.8;
      c.beginPath(); c.moveTo(x, 0);
      c.bezierCurveTo(x + (rnd() - 0.5) * 16, S * 0.33, x + (rnd() - 0.5) * 16, S * 0.66, x + (rnd() - 0.5) * 8, S);
      c.stroke();
    }
    c.strokeStyle = 'rgba(96,44,14,0.3)'; c.lineWidth = 1.4;
    for (i = 0; i < 2; i++) { c.beginPath(); c.ellipse(24 + rnd() * 80, 24 + rnd() * 80, 4, 8, 0, 0, TAU); c.stroke(); }
  });
  // boards laid side by side, nailed
  painter('rw_planks', function (c) {
    var rnd = seeded(31);
    c.clearRect(0, 0, S, S);
    for (var r = 0; r < 8; r++) {
      c.fillStyle = 'rgba(' + (rnd() < 0.5 ? '40,20,8' : '255,226,180') + ',' + (0.03 + rnd() * 0.1).toFixed(2) + ')';
      c.fillRect(0, r * 16, S, 16);
      c.fillStyle = 'rgba(44,22,8,0.42)'; c.fillRect(0, r * 16, S, 1.6);
      var j = (r % 2 ? 30 : 88) + rnd() * 14;
      c.fillRect(j, r * 16, 1.6, 16);
      c.fillStyle = 'rgba(30,18,10,0.5)';
      c.fillRect(j - 5, r * 16 + 4, 2, 2); c.fillRect(j - 5, r * 16 + 11, 2, 2);
      c.fillRect(j + 5, r * 16 + 4, 2, 2); c.fillRect(j + 5, r * 16 + 11, 2, 2);
    }
  });
  // a cabin wall: log on log, lit from above
  painter('rw_log', function (c) {
    var rnd = seeded(37), g = c.createLinearGradient(0, 0, 0, S);
    c.clearRect(0, 0, S, S);
    g.addColorStop(0, 'rgba(60,26,8,0.16)'); g.addColorStop(0.2, 'rgba(255,226,180,0.3)'); g.addColorStop(0.5, 'rgba(255,220,170,0.06)');
    g.addColorStop(0.8, 'rgba(50,20,6,0.2)'); g.addColorStop(1, 'rgba(30,12,4,0.5)');
    c.fillStyle = g; c.fillRect(0, 0, S, S);
    for (var k = 0; k < 9; k++) {
      var y = 10 + rnd() * (S - 24), x = rnd() * 80, l = 18 + rnd() * 46;
      c.strokeStyle = 'rgba(60,26,8,' + (0.16 + rnd() * 0.22).toFixed(2) + ')'; c.lineWidth = 1.5 + rnd() * 2.5;
      c.beginPath(); c.moveTo(x, y); c.lineTo(x + l, y + (rnd() - 0.5) * 5); c.stroke();
    }
  });
  // split shakes on a roof
  painter('rw_shakes', function (c) {
    var rnd = seeded(41);
    c.clearRect(0, 0, S, S);
    for (var r = 0; r < 8; r++) {
      for (var k = -1; k < 9; k++) {
        var x = k * 16 + (r % 2 ? 8 : 0) + rnd() * 2, y = r * 16;
        c.fillStyle = 'rgba(' + (rnd() < 0.5 ? '20,10,4' : '255,236,200') + ',' + (0.04 + rnd() * 0.12).toFixed(2) + ')';
        c.fillRect(x, y, 15, 16);
        c.fillStyle = 'rgba(20,10,4,0.36)'; c.fillRect(x + 15, y, 1.4, 16); c.fillRect(x, y + 14.6, 16, 1.6);
      }
    }
  });
  // a sawn end: the rings, the heart, the bark round it
  painter('rw_rings', function (c) {
    c.fillStyle = '#7a3a1e'; c.fillRect(0, 0, S, S);
    c.fillStyle = '#efc98a'; c.fillRect(8, 8, S - 16, S - 16);
    c.fillStyle = '#d98a4a'; c.fillRect(26, 26, S - 52, S - 52);
    c.strokeStyle = 'rgba(130,64,22,0.6)'; c.lineWidth = 2;
    for (var k = 0; k < 9; k++) { var q = 12 + k * 6; c.strokeRect(q, q, S - 2 * q, S - 2 * q); }
    c.strokeStyle = 'rgba(90,40,12,0.55)'; c.lineWidth = 1.6;
    [[64, 64, 96, 18], [64, 64, 20, 40], [64, 64, 108, 92]].forEach(function (l) {
      c.beginPath(); c.moveTo(l[0], l[1]); c.lineTo(l[2], l[3]); c.stroke();
    });
  });
  painter('rw_books', function (c) {
    var rnd = seeded(43), x = 0;
    c.fillStyle = '#3a2416'; c.fillRect(0, 0, S, S);
    var cols = ['#3f7a4a', '#c8362a', '#e8b03a', '#2f6aa8', '#8a4a7a', '#d8713a', '#5a8f3a', '#f0e4c8'];
    while (x < S) {
      var w = 5 + rnd() * 6, h = S * (0.72 + rnd() * 0.24), col = cols[Math.floor(rnd() * cols.length)];
      c.fillStyle = col; c.fillRect(x, S - h, w - 1, h);
      c.fillStyle = 'rgba(255,240,190,0.75)'; c.fillRect(x + 1, S - h + 8, w - 3, 4); c.fillRect(x + 1, S - 16, w - 3, 3);
      x += w;
    }
  });
  // bark lying down: a felled giant's
  painter('rw_barkh', function (c) {
    var rnd = seeded(19);
    c.clearRect(0, 0, S, S);
    for (var i = 0; i < 15; i++) {
      var y = i * S / 15 + rnd() * 5, w = 1.6 + rnd() * 4.4, pts = [];
      c.fillStyle = rnd() < 0.62 ? 'rgba(38,12,4,' + (0.16 + rnd() * 0.2).toFixed(2) + ')'
                                 : 'rgba(255,196,146,' + (0.08 + rnd() * 0.12).toFixed(2) + ')';
      for (var k = 0; k <= 8; k++) pts.push([k * S / 8, y + (rnd() - 0.5) * 6]);
      c.beginPath(); c.moveTo(0, y);
      pts.forEach(function (p) { c.lineTo(p[0], p[1]); });
      for (k = 8; k >= 0; k--) c.lineTo(pts[k][0], pts[k][1] + w * (0.5 + rnd() * 0.8));
      c.fill();
    }
  });
  // long boards running the length of something: across its x, across its z
  function longboards(turned) {
    return function (c) {
      var rnd = seeded(33);
      c.clearRect(0, 0, S, S);
      c.save();
      if (turned) { c.translate(S, 0); c.rotate(PI / 2); }
      for (var r = 0; r < 6; r++) {
        var y = r * S / 6;
        c.fillStyle = 'rgba(' + (rnd() < 0.5 ? '40,20,8' : '255,226,180') + ',' + (0.03 + rnd() * 0.1).toFixed(2) + ')';
        c.fillRect(0, y, S, S / 6);
        c.fillStyle = 'rgba(44,22,8,0.4)'; c.fillRect(0, y, S, 1.8);
        var j = 14 + rnd() * 100;
        c.fillRect(j, y, 1.2, S / 6);
      }
      c.restore();
    };
  }
  painter('rw_planksx', longboards(false));
  painter('rw_planksz', longboards(true));
  painter('rw_bricks', function (c) {
    var rnd = seeded(47);
    c.clearRect(0, 0, S, S);
    for (var r = 0; r < 10; r++) {
      for (var k = -1; k < 5; k++) {
        var x = k * 28 + (r % 2 ? 14 : 0), y = r * 12.8;
        c.fillStyle = 'rgba(' + (rnd() < 0.5 ? '40,10,4' : '255,200,160') + ',' + (0.03 + rnd() * 0.13).toFixed(2) + ')';
        c.fillRect(x, y, 27, 12);
      }
      c.fillStyle = 'rgba(236,214,190,0.34)'; c.fillRect(0, r * 12.8 + 11.4, S, 1.6);
      for (k = -1; k < 5; k++) c.fillRect(k * 28 + (r % 2 ? 14 : 0) + 26.4, r * 12.8, 1.6, 12.8);
    }
  });
  // clay and small roots: the underside of a fallen tree
  painter('rw_dirt', function (c) {
    var rnd = seeded(53);
    c.clearRect(0, 0, S, S);
    for (var i = 0; i < 60; i++) {
      c.fillStyle = 'rgba(' + (rnd() < 0.6 ? '34,16,6' : '226,170,120') + ',' + (0.08 + rnd() * 0.18).toFixed(2) + ')';
      c.fillRect(rnd() * S, rnd() * S, 3 + rnd() * 11, 3 + rnd() * 8);
    }
    c.lineWidth = 2.2;
    for (i = 0; i < 14; i++) {
      var x = rnd() * S, y = rnd() * S;
      c.strokeStyle = 'rgba(' + (rnd() < 0.5 ? '190,110,60' : '60,28,12') + ',0.42)';
      c.beginPath(); c.moveTo(x, y);
      c.bezierCurveTo(x + (rnd() - 0.5) * 50, y + 14, x + (rnd() - 0.5) * 60, y + 30, x + (rnd() - 0.5) * 50, y + 46);
      c.stroke();
    }
  });
  // burl: whorls on whorls
  painter('rw_burl', function (c) {
    var rnd = seeded(59);
    c.clearRect(0, 0, S, S);
    for (var i = 0; i < 9; i++) {
      var x = rnd() * S, y = rnd() * S, r = 9 + rnd() * 17;
      for (var k = 0; k < 4; k++) {
        c.strokeStyle = 'rgba(' + (k % 2 ? '255,206,160' : '50,18,6') + ',' + (0.14 + rnd() * 0.14).toFixed(2) + ')'; c.lineWidth = 2 + rnd() * 2;
        c.beginPath(); c.ellipse(x, y, r * (1 - k * 0.22), r * (0.8 - k * 0.18), rnd() * 3, 0, TAU); c.stroke();
      }
    }
  });
  // a heap of sticks, every one of them chewed to length
  painter('rw_sticks', function (c) {
    var rnd = seeded(61);
    c.clearRect(0, 0, S, S); c.fillStyle = 'rgba(40,20,8,0.14)'; c.fillRect(0, 0, S, S);
    for (var i = 0; i < 46; i++) {
      var x = rnd() * S, y = rnd() * S, a = (rnd() - 0.5) * 1.1, l = 22 + rnd() * 34;
      c.strokeStyle = ['#c89a62', '#a87a48', '#e0bc84', '#b98a56'][Math.floor(rnd() * 4)]; c.lineWidth = 3 + rnd() * 3.4;
      c.beginPath(); c.moveTo(x - Math.cos(a) * l / 2, y - Math.sin(a) * l / 2); c.lineTo(x + Math.cos(a) * l / 2, y + Math.sin(a) * l / 2); c.stroke();
      c.strokeStyle = 'rgba(30,14,4,0.4)'; c.lineWidth = 1;
      c.beginPath(); c.moveTo(x - Math.cos(a) * l / 2, y - Math.sin(a) * l / 2 + 2.4); c.lineTo(x + Math.cos(a) * l / 2, y + Math.sin(a) * l / 2 + 2.4); c.stroke();
    }
  });
  // bark on a log lying along z (its bark runs the other way over a box)
  painter('rw_barkz', function (c) {
    var rnd = seeded(29);
    c.clearRect(0, 0, S, S);
    for (var i = 0; i < 13; i++) {
      var x = i * S / 13 + rnd() * 5, w = 2 + rnd() * 5;
      c.fillStyle = rnd() < 0.62 ? 'rgba(38,12,4,' + (0.16 + rnd() * 0.18).toFixed(2) + ')'
                                 : 'rgba(255,196,146,' + (0.08 + rnd() * 0.12).toFixed(2) + ')';
      c.fillRect(x, 0, w, S);
    }
  });
  // the axe yard's target
  painter('rw_target', function (c) {
    c.fillStyle = '#7a3a1e'; c.fillRect(0, 0, S, S);
    [['#efc98a', 60], ['#c8362a', 50], ['#f4ead2', 38], ['#2f6aa8', 27], ['#ffd23a', 14]].forEach(function (r) {
      c.fillStyle = r[0]; c.beginPath(); c.arc(64, 64, r[1], 0, TAU); c.fill();
    });
    c.strokeStyle = 'rgba(60,24,8,0.7)'; c.lineWidth = 2.4;
    [[50, 40, 9], [80, 70, 12], [60, 84, 8], [70, 54, 7]].forEach(function (k) {
      c.beginPath(); c.moveTo(k[0], k[1]); c.lineTo(k[0] + 2, k[1] + k[2]); c.stroke();
    });
  });
  // the blaze on a marked tree
  painter('rw_mark', function (c) {
    c.fillStyle = '#ffffff'; c.fillRect(0, 0, S, S);
    c.strokeStyle = '#c8362a'; c.lineWidth = 15; c.strokeRect(10, 10, S - 20, S - 20);
    c.beginPath(); c.moveTo(30, 30); c.lineTo(98, 98); c.moveTo(98, 30); c.lineTo(30, 98); c.stroke();
  });
  // the lookout's map: the two lines, the pond, the canyon
  painter('rw_chart', function (c) {
    c.fillStyle = '#f0e6c8'; c.fillRect(0, 0, S, S);
    c.fillStyle = '#c6dca6'; c.fillRect(6, 6, S - 12, S - 12);
    c.fillStyle = '#7ac0d8'; c.beginPath(); c.ellipse(34, 64, 12, 9, 0, 0, TAU); c.fill();
    c.fillStyle = '#7aa88a'; c.fillRect(88, 6, 9, S - 12);
    c.fillStyle = '#7ac0d8'; c.fillRect(91, 6, 3, S - 12);
    c.strokeStyle = '#c8362a'; c.lineWidth = 2.4;
    c.beginPath(); c.moveTo(8, 34); c.lineTo(38, 34); c.lineTo(64, 64); c.lineTo(84, 88); c.lineTo(100, 96); c.lineTo(120, 96); c.stroke();
    c.strokeStyle = '#2f6aa8';
    c.beginPath(); c.moveTo(8, 94); c.lineTo(38, 94); c.lineTo(64, 64); c.lineTo(84, 40); c.lineTo(100, 32); c.lineTo(120, 32); c.stroke();
    c.fillStyle = '#8a4a26'; c.beginPath(); c.arc(64, 64, 8, 0, TAU); c.fill();
    c.fillStyle = '#2f7a3a';
    var rnd = seeded(67);
    for (var i = 0; i < 26; i++) { var x = 10 + rnd() * 104, y = 10 + rnd() * 104; c.beginPath(); c.moveTo(x, y - 5); c.lineTo(x + 3, y + 2); c.lineTo(x - 3, y + 2); c.fill(); }
    c.fillStyle = '#3a2416'; c.font = 'bold 9px Verdana, sans-serif'; c.textAlign = 'center'; c.fillText('NO FIRES YET', 64, 120);
  });
  // the beavers' plans: dam, more dam
  painter('rw_dam', function (c) {
    c.fillStyle = '#2f5f8a'; c.fillRect(0, 0, S, S);
    c.strokeStyle = 'rgba(255,255,255,0.16)'; c.lineWidth = 1;
    for (var k = 0; k < 9; k++) { c.beginPath(); c.moveTo(k * 16, 0); c.lineTo(k * 16, S); c.moveTo(0, k * 16); c.lineTo(S, k * 16); c.stroke(); }
    c.strokeStyle = '#ffffff'; c.lineWidth = 2;
    c.strokeRect(14, 66, 38, 26); c.strokeRect(56, 46, 54, 46);
    for (k = 0; k < 5; k++) { c.beginPath(); c.moveTo(14, 70 + k * 5); c.lineTo(52, 70 + k * 5); c.stroke(); }
    for (k = 0; k < 9; k++) { c.beginPath(); c.moveTo(56, 50 + k * 5); c.lineTo(110, 50 + k * 5); c.stroke(); }
    c.fillStyle = '#ffffff'; c.font = 'bold 12px Verdana, sans-serif'; c.textAlign = 'center';
    c.fillText('DAM', 33, 110); c.fillText('MORE DAM', 82, 110); c.fillText('PLAN B', 64, 26);
  });
  // earth and stone in layers: lines that run level, so any width of bank will do
  painter('rw_strata', function (c) {
    var rnd = seeded(71);
    c.clearRect(0, 0, S, S);
    for (var i = 0; i < 9; i++) {
      var y = i * S / 9 + rnd() * 8, h = 2 + rnd() * 7;
      c.fillStyle = 'rgba(' + (rnd() < 0.55 ? '24,12,6' : '255,226,186') + ',' + (0.07 + rnd() * 0.12).toFixed(2) + ')';
      c.beginPath(); c.moveTo(0, y);
      for (var k = 1; k <= 6; k++) c.lineTo(k * S / 6, y + (rnd() - 0.5) * 5);
      for (k = 6; k >= 0; k--) c.lineTo(k * S / 6, y + h + (rnd() - 0.5) * 4);
      c.fill();
    }
    for (i = 0; i < 40; i++) {
      c.fillStyle = 'rgba(' + (rnd() < 0.5 ? '20,10,4' : '255,236,206') + ',' + (0.1 + rnd() * 0.16).toFixed(2) + ')';
      c.fillRect(rnd() * S, rnd() * S, 3 + rnd() * 5, 2 + rnd() * 3);
    }
  });
  // fur: short strokes, all one way
  painter('rw_fur', function (c) {
    var rnd = seeded(73);
    c.clearRect(0, 0, S, S);
    for (var i = 0; i < 380; i++) {
      var x = rnd() * S, y = rnd() * S, l = 5 + rnd() * 9;
      c.strokeStyle = 'rgba(' + (rnd() < 0.6 ? '20,8,2' : '255,214,170') + ',' + (0.1 + rnd() * 0.18).toFixed(2) + ')'; c.lineWidth = 1.2 + rnd() * 1.4;
      c.beginPath(); c.moveTo(x, y); c.lineTo(x + (rnd() - 0.5) * 4, y + l); c.stroke();
    }
  });
  painter('rw_towel', function (c) {
    c.fillStyle = '#f6f2ea'; c.fillRect(0, 0, S, S);
    c.fillStyle = '#4fb0c8'; c.fillRect(0, 10, S, 7); c.fillRect(0, S - 18, S, 7);
    c.fillStyle = '#c8362a'; c.font = 'bold 50px Georgia, serif'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('B.F.', 64, 60);
    c.font = 'bold 10px Verdana, sans-serif'; c.fillText('IF FOUND, NO YOU DID NOT', 64, 96, 118);
  });
  painter('rw_feathers', function (c) {
    var rnd = seeded(79);
    c.clearRect(0, 0, S, S);
    for (var r = 0; r < 9; r++) {
      for (var k = -1; k < 8; k++) {
        var x = k * 18 + (r % 2 ? 9 : 0), y = r * 14;
        c.fillStyle = 'rgba(' + (rnd() < 0.5 ? '30,16,6' : '255,232,196') + ',' + (0.08 + rnd() * 0.16).toFixed(2) + ')';
        c.beginPath(); c.moveTo(x, y); c.lineTo(x + 17, y); c.lineTo(x + 14, y + 11); c.lineTo(x + 8.5, y + 16); c.lineTo(x + 3, y + 11); c.fill();
        c.fillStyle = 'rgba(30,16,6,0.26)'; c.fillRect(x + 8, y, 1.2, 14);
      }
    }
  });
  painter('rw_dial', function (c) {
    c.fillStyle = '#fff8e4'; c.fillRect(0, 0, S, S);
    c.strokeStyle = '#8a5a34'; c.lineWidth = 7; c.strokeRect(4, 4, S - 8, S - 8);
    c.fillStyle = '#2c1d14'; c.font = 'bold 17px Georgia, serif'; c.textAlign = 'center'; c.textBaseline = 'middle';
    ['XII', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI'].forEach(function (n, i) {
      var a = i * TAU / 12 - PI / 2;
      if (i % 3 === 0) c.fillText(n, 64 + Math.cos(a) * 46, 64 + Math.sin(a) * 46);
      else c.fillRect(62.5 + Math.cos(a) * 46, 62.5 + Math.sin(a) * 46, 4, 4);
    });
    c.font = 'italic 9px Georgia, serif'; c.fillText('Old Hush', 64, 90);
  });
  painter('rw_paper', function (c) {
    c.fillStyle = '#f4f0e4'; c.fillRect(0, 0, S, S);
    c.fillStyle = '#2c1d14'; c.textAlign = 'center'; c.font = 'bold 17px Georgia, serif'; c.fillText('THE DAILY LOG', 64, 22, 118);
    c.fillRect(6, 28, S - 12, 2);
    c.font = 'bold 15px Georgia, serif'; c.fillText('TREE STILL', 64, 50); c.fillText('STANDING', 64, 67);
    for (var i = 0; i < 5; i++) { c.fillStyle = 'rgba(44,29,20,0.5)'; c.fillRect(8, 78 + i * 9, 50, 3); c.fillRect(70, 78 + i * 9, 50, 3); }
  });
  // split logs in a rick, end on; and the moon in a door
  painter('rw_rick', function (c) {
    var rnd = seeded(83);
    c.clearRect(0, 0, S, S);
    for (var k = 0; k < 9; k++) {
      var x = k * 14.5 + 1, up = rnd() < 0.5;
      c.fillStyle = ['#efc98a', '#e0b070', '#f4d8a0'][Math.floor(rnd() * 3)];
      c.beginPath(); c.moveTo(x, up ? S - 8 : 8); c.lineTo(x + 13, up ? S - 8 : 8); c.lineTo(x + 6.5 + (rnd() - 0.5) * 5, up ? 8 : S - 8); c.fill();
      c.strokeStyle = '#7a4a2a'; c.lineWidth = 2.4; c.stroke();
      c.strokeStyle = 'rgba(122,74,42,0.4)'; c.lineWidth = 1.2;
      c.beginPath(); c.moveTo(x + 4, up ? S - 30 : 30); c.lineTo(x + 9, up ? S - 30 : 30); c.stroke();
    }
  });
  painter('rw_moon', function (c) {
    c.clearRect(0, 0, S, S);
    c.fillStyle = '#1e120a'; c.beginPath(); c.arc(60, 64, 50, 0, TAU); c.arc(84, 52, 42, 0, TAU, true); c.fill('evenodd');
    c.globalCompositeOperation = 'destination-out'; c.beginPath(); c.arc(86, 50, 42, 0, TAU); c.fill(); c.globalCompositeOperation = 'source-over';
  });
  // the company's banner: a tree, an owl in it, a rail either side
  painter('rw_banner', function (c) {
    c.clearRect(0, 0, S, S);
    c.strokeStyle = '#ffd75a'; c.lineWidth = 4; c.strokeRect(5, 4, S - 10, S - 8); c.lineWidth = 1.5; c.strokeRect(11, 8, S - 22, S - 16);
    c.fillStyle = '#ffd75a';
    c.fillRect(57, 78, 14, 30);
    for (var k = 0; k < 4; k++) { c.beginPath(); c.moveTo(64, 14 + k * 15); c.lineTo(38 - k * 5, 40 + k * 15); c.lineTo(90 + k * 5, 40 + k * 15); c.fill(); }
    c.fillStyle = '#3a1a0c'; c.beginPath(); c.ellipse(64, 66, 13, 9, 0, 0, TAU); c.fill();
    c.fillStyle = '#fff6dc'; c.beginPath(); c.ellipse(58, 64, 4.6, 3.4, 0, 0, TAU); c.ellipse(70, 64, 4.6, 3.4, 0, 0, TAU); c.fill();
    c.fillStyle = '#1a0c06'; c.beginPath(); c.ellipse(58, 64, 1.8, 1.8, 0, 0, TAU); c.ellipse(70, 64, 1.8, 1.8, 0, 0, TAU); c.fill();
    c.fillStyle = '#ffd75a'; c.fillRect(22, 110, 84, 3); c.fillRect(22, 116, 84, 3);
  });

  // ========================================================= the twist
  /* The marked trees, drawn from the race's state.  What stands and what
     lies is the map's own (its switchable solids); this draws everything in
     between: the crosscut in the notch, going when somebody is on it, the
     dust, the wedge; the shadow lying across the ground, darker with every
     stroke; the creak, the tree going over; the log rolled off in rounds or
     dragged away; the new one growing.  And the signals in the hall of Old
     Hush, whose arms drop when a cart is coming. */
  var Twists = global.RailTwists || (global.RailTwists = {});
  Twists.timber = function (ctx) {
    var R = 8.2, CREAK = 3.2, GROW = 2.6, REST = 22, HAUL = 25, BUCK_R = 6.6, BODY = 1.25;
    var marks = [], signals = [], stAt = 0, loose = [], dust = [], sawAt = {}, peckAt = -10;

    function now() { return performance.now() / 1000; }
    function load(map) {
      var tm = (((map && map.markers) || {}).extra || {}).timber || {};
      marks = (tm.marks || []).map(function (m) {
        return { i: m.i, lane: m.lane, d: m.d, p: m.p, line: m.line, fall: m.fall, len: m.len, half: m.half, name: m.name,
                 wedge: m.wedge, stand: m.stand, ph: 'up', cut: 0, left: 0, way: 1, buck: 0, n: 0, at: 0, seed: m.i * 7 + 3 };
      });
      signals = (tm.signals || []).map(function (s) { return { p: s.p, yaw: s.yaw, lane: s.lane, arm: 0 }; });
      loose = []; dust = [];
    }
    function apply(tw) {
      (tw.timber || []).forEach(function (row) {
        for (var k = 0; k < marks.length; k++) {
          var m = marks[k];
          if (m.i !== row.i) continue;
          m.ph = row.ph; m.cut = row.cut || 0; m.left = row.left || 0; m.way = row.way || 1; m.buck = row.buck || 0; m.n = row.n || 0;
        }
      });
      stAt = now();
    }
    function left(m) { return Math.max(0, m.left - (now() - stAt)); }
    function mine(m) { return m.lane === ctx.myLane(); }
    function cartD(lane) {
      var team = ctx.teamOfLane(lane), d = ctx.shown(team), c = ctx.carts()[team];
      return d === undefined ? (c ? c.d || 0 : 0) : d;
    }
    function useful(m) { return cartD(m.lane) < m.d + 2; }

    /* The tree itself in frame ``f`` (its foot at the origin, growing up y),
       the way the map builds it standing. */
    function tree(pen, f, k) {
      var c = global.Rigs.child(f, [0, 0, 0], 0, 0, 0, k || 1);
      pen.part(c, 'box', [0, 10, 0], [5.8, 20, 5.8], '#b5552f', { dec: 'rw_bark', dw: 1 });
      pen.part(c, 'box', [0, 28, 0], [4.0, 16, 4.0], '#c8683a', { dec: 'rw_bark', dw: 1 });
      pen.part(c, 'box', [0, 6.4, 0], [7.0, 1.8, 7.0], '#ffffff');
      for (var t = 0; t < 6; t++) {
        var a = t * 0.6, w = 17 - t * 2.4;
        for (var m = 0; m < 2; m++) {
          pen.part(c, 'box', [0, 17 + t * 4.4 + m * 1.4, 0], [w, 3.0, w * 0.4], ['#2f8a43', '#3da24c', '#27753c', '#4db556'][(t + m) % 4],
                   { rx: 0.05, ry: a + m * PI / 2, rz: 0.04 });
        }
      }
      pen.part(c, 'box', [0, 45, 0], [2, 6, 2], '#4db556', { ry: 0.4 });
    }
    /* A felled trunk ``len`` long, lying out along the frame's z. */
    function lying(pen, f, len, a) {
      var o = { dec: 'rw_barkz', dw: 1, a: a };
      pen.part(f, 'box', [0, 0.75, len / 2], [7, 2.5, len], '#9e4926', o);
      pen.part(f, 'box', [0, 3.0, len / 2 - 1], [4.6, 2, len - 6], '#b5552f', o);
      for (var k = 0; k < 6; k++) {
        pen.part(f, 'box', [(k % 2 ? 1 : -1) * 4.6, 3.2, len * 0.42 + k * len * 0.09], [5, 2.4, 5.4], k % 2 ? '#2f8a43' : '#3da24c', { ry: k * 0.7, rz: 0.2, a: a });
      }
    }

    function shadow(r, m, k, hot, time) {
      // where it will lie: dark, edged, with chevrons running the way it falls
      var dir = m.fall * (m.ph === 'creak' ? m.way : 1), w = (m.half + BODY) * 2, l = m.len - 3;
      var z = m.p[2] + dir * (3 + l / 2), y = m.p[1] + 0.62;
      r.pushRaw('box', m.p[0], y, z, 0, 0, 0, w, 0.06, l, [0.08, 0.05, 0.02], 0.1 + 0.34 * k, 0, 0, 0, null);
      var edge = hot ? [1, 0.25, 0.12] : [1, 0.8, 0.25], pulse = hot ? 0.55 + 0.45 * Math.sin(time * 14) : 0.4 + 0.2 * Math.sin(time * 4);
      for (var s = -1; s <= 1; s += 2) {
        r.pushRaw('box', m.p[0] + s * w / 2, y + 0.05, z, 0, 0, 0, 0.4, 0.08, l, edge, (0.25 + 0.6 * k) * pulse, 0, 2, 0.8, null);
      }
      var n = 6;
      for (var c = 0; c < n; c++) {
        var u = ((c + (hot ? time * 2.2 : time * 0.5)) % n) / n, zz = m.p[2] + dir * (4 + u * (l - 3));
        for (s = -1; s <= 1; s += 2) {
          r.pushRaw('box', m.p[0] + s * 1.5, y + 0.06, zz, 0, s * dir * 0.75, 0, 0.5, 0.06, 4.0, edge, (0.2 + 0.5 * k) * pulse * Math.sin(u * PI), 0, 2,
                    0.8, null);
        }
      }
    }
    function crosscut(pen, r, m, time, dt) {
      // the saw in its cut, handles out either side; to and fro when manned
      var y = m.p[1] + 4.5, go = m.n > 0 ? Math.sin(time * 7.5) * 1.5 : 0;
      var f = global.Rigs.frame([m.p[0] + go, y, m.p[2] + m.fall * -0.9], 0);
      pen.part(f, 'box', [0, 0, 0], [11.4, 0.14, 1.1], '#d8dde4', { m: 'metal' });
      if (pen.near) for (var t = 0; t < 12; t++) pen.part(f, 'box', [-5.0 + t * 0.92, 0, m.fall * 0.62], [0.4, 0.12, 0.4], '#c0c6ce', { m: 'metal', ry: 0.78 });
      for (var s = -1; s <= 1; s += 2) pen.part(f, 'box', [s * 5.9, 0.7, 0], [0.5, 2.0, 0.6], '#d8a45c');
      // the wedge, driven in behind, working loose as they saw
      var wz = m.p[2] - m.fall * (3.3 - m.cut * 0.5);
      pen.part(global.Rigs.frame([m.p[0], y + 0.1, wz], 0), 'box', [0, 0, 0], [1.6, 0.5 + m.cut * 0.5, 1.7], '#ffc21e');
      if (m.n > 0) {
        for (var k = 0; k < 2; k++) {
          dust.push({ x: m.p[0] + (Math.random() < 0.5 ? -1 : 1) * 3.2, y: y - 0.2, z: m.p[2] + (Math.random() - 0.5) * 2, vx: (Math.random() - 0.5) * 7,
                      vy: 1.5 + Math.random() * 3, vz: (Math.random() - 0.5) * 7, t: 0, life: 0.5 + Math.random() * 0.5, c: [0.95, 0.78, 0.52], s: 0.22 });
        }
        if (time - (sawAt[m.i] || -9) > 0.86) {
          sawAt[m.i] = time;
          var me = ctx.client.local.pos, d = flat(me, m.p);
          if (d < 130) ctx.client.audio.play('rr_rw_saw', { volume: clamp(1 - d / 130, 0.06, 0.9) });
        }
      }
    }
    function burst(p, n, spread, col, up) {
      for (var i = 0; i < n; i++) {
        dust.push({ x: p[0] + (Math.random() - 0.5) * spread, y: p[1] + Math.random() * 2, z: p[2] + (Math.random() - 0.5) * spread,
                    vx: (Math.random() - 0.5) * 12, vy: (up || 6) * Math.random() + 2, vz: (Math.random() - 0.5) * 12, t: 0,
                    life: 0.8 + Math.random() * 0.9, c: col[i % col.length], s: 0.3 + Math.random() * 0.5 });
      }
    }

    function draw(renderer, time, dt) {
      var Rg = global.Rigs;
      if (!Rg) return;
      var pen = new Rg.Pen(renderer), eye = ctx.eye ? ctx.eye() : ctx.client.local.pos, me = ctx.client.local.pos;
      pen.eye = eye;
      marks.forEach(function (m) {
        var d = Math.hypot(m.p[0] - eye[0], m.p[2] - eye[2]);
        pen.near = d < 90;
        if (d > 560) return;
        var foot = [m.p[0], m.p[1] + 3.3, m.p[2]], ours = mine(m);
        if (m.ph === 'up') {
          crosscut(pen, renderer, m, time, dt);
          if (m.cut > 0.02) shadow(renderer, m, m.cut * 0.8, false, time);
          // something to do here: over their trees while they matter, over ours when it is being sawn
          var want = !ours && useful(m) && m.d - cartD(m.lane) < 320, alarm = ours && m.cut > 0.02;
          if (want || alarm) {
            var bob = Math.sin(time * 3 + m.i) * 0.5, top = m.p[1] + 17 + bob;
            if (alarm) {
              renderer.pushRaw('box', m.p[0], top + 1.4, m.p[2], 0, time * 2, 0, 0.9, 3.0, 0.9, [1, 0.25, 0.15], 0.95, 0, 2, 1, null);
              renderer.pushRaw('box', m.p[0], top - 1.0, m.p[2], 0, time * 2, 0, 0.9, 0.9, 0.9, [1, 0.25, 0.15], 0.95, 0, 2, 1, null);
              renderer.pushRaw('cyl', m.p[0], m.p[1] + 32, m.p[2], 0, 0, 0, 0.8, 26, 0.8, [1, 0.3, 0.2], 0.3, 0, 2, 0.8, null);
            } else {
              // a little saw blade, turning
              renderer.pushRaw('cyl', m.p[0], top, m.p[2], PI / 2, time * 1.6, 0, 3.0, 0.3, 3.0, [0.86, 0.88, 0.92], 1, 0, 1, 0.2, null);
              renderer.pushRaw('cyl', m.p[0], top, m.p[2], PI / 2, time * 1.6, 0, 1.0, 0.5, 1.0, [1, 0.7, 0.2], 1, 0, 2, 0.6, null);
            }
            if (flat(me, m.p) < 90) {
              var k2 = 0.5 + 0.5 * Math.sin(time * 4);
              renderer.pushRaw('cyl', m.p[0], m.p[1] + 0.12, m.p[2], 0, 0, 0, R * 2, 0.06, R * 2, alarm ? [1, 0.35, 0.2] : [1, 0.75, 0.25],
                               0.12 + 0.12 * k2, 0, 2, 0.5, null);
            }
          }
        } else if (m.ph === 'creak') {
          var u = clamp(1 - left(m) / CREAK, 0, 1), dir = m.fall * m.way;
          shadow(renderer, m, 1, true, time);
          var th = u < 0.42 ? Math.sin(time * 34) * 0.008 * (u / 0.42) + u * 0.06 : 0.025 + Math.pow((u - 0.42) / 0.58, 2.5) * (PI / 2 - 0.025);
          var drop = 3.9 * smooth((u - 0.72) / 0.28);
          var base = Rg.frame([foot[0], foot[1] - drop, foot[2] + dir * 2.7], dir > 0 ? 0 : PI);
          tree(pen, Rg.child(Rg.child(base, [0, 0, 0], th, 0, 0), [0, 0, -2.7], 0, 0, 0), 1);
          if (Math.random() < 0.5) dust.push({ x: foot[0] + (Math.random() - 0.5) * 14, y: foot[1] + 18 + Math.random() * 24, z: foot[2] + dir * u * 20, vx: 0, vy: -2,
                                               vz: 0, t: 0, life: 2.2, c: [0.25, 0.6, 0.3], s: 0.34, g: 3 });
        } else if (m.ph === 'down') {
          var cz = m.line, k3 = 0.5 + 0.5 * Math.sin(time * 5);
          if (m.n > 0) {
            // the kerf working through it, and the saw in it
            var go = Math.sin(time * 7.5) * 1.4;
            for (var s = -1; s <= 1; s += 2) {
              pen.part(Rg.frame([m.p[0] + go, m.p[1] + 1.2 + 2.6 * m.buck, cz + s * 5.4], 0), 'box', [0, 0, 0], [10.5, 1.0, 0.14], '#d8dde4', { m: 'metal' });
            }
            dust.push({ x: m.p[0] + (Math.random() - 0.5) * 5, y: m.p[1] + 2.5, z: cz + (Math.random() < 0.5 ? -5.4 : 5.4), vx: (Math.random() - 0.5) * 8, vy: 3, vz: (Math.random() - 0.5) * 6,
                        t: 0, life: 0.6, c: [0.95, 0.78, 0.52], s: 0.24 });
            if (time - (sawAt[m.i] || -9) > 0.86) {
              sawAt[m.i] = time;
              var dd = flat(me, m.p);
              if (dd < 130) ctx.client.audio.play('rr_rw_saw', { volume: clamp(1 - dd / 130, 0.06, 0.9) });
            }
          }
          if (ours) {
            renderer.pushRaw('cyl', m.p[0], m.p[1] + 0.7, cz, 0, 0, 0, 24, 0.06, 24, [0.4, 1, 0.5], 0.1 + 0.1 * k3, 0, 2, 0.5, null);
            var bb = Math.sin(time * 3) * 0.6;
            renderer.pushRaw('cone', m.p[0], m.p[1] + 12 + bb, cz, PI, 0, 0, 2.2, 2.4, 2.2, [0.4, 1, 0.5], 0.9, 0, 2, 0.8, null);
            renderer.pushRaw('cyl', m.p[0], m.p[1] + 25, cz, 0, 0, 0, 0.8, 22, 0.8, [0.4, 1, 0.5], 0.24, 0, 2, 0.6, null);
          }
        } else if (m.ph === 'rest') {
          // a green shoot, biding its time
          var g = clamp(1 - left(m) / REST, 0, 1), h = 0.4 + g * 2.2;
          var sf = Rg.frame(foot, 0.4);
          pen.part(sf, 'box', [0, h / 2, 0], [0.24, h, 0.24], '#8a5a34');
          for (var q = 0; q < 3; q++) pen.part(sf, 'box', [0, h * (0.5 + q * 0.24), 0], [1.5 - q * 0.4, 0.3, 1.5 - q * 0.4], '#5fd06a', { ry: q * 0.8 });
        } else if (m.ph === 'grow') {
          var v = clamp(1 - left(m) / GROW, 0, 1), over = 1 + 2.2 * Math.pow(v - 1, 3) + 1.2 * Math.pow(v - 1, 2);
          tree(pen, Rg.frame(foot, (1 - v) * 5), Math.max(0.04, over));
        }
      });
      // logs going: rounds rolling clear, a whole one on the donkey's cable
      loose = loose.filter(function (o) {
        o.t += dt;
        var k = o.t / o.life;
        if (k >= 1) return false;
        if (o.kind === 'round') {
          o.x += o.vx * dt; o.z += o.vz * dt;
          var y = o.y + Math.abs(Math.sin(o.t * 6)) * 0.8 * (1 - k) - 3.6 * smooth((k - 0.6) / 0.4);
          pen.part(Rg.child(Rg.frame([o.x, y, o.z], 0), [0, 0, 0], 0, 0, -o.vx * o.t * 0.28), 'box', [0, 0, 0], [4.6, 4.6, o.w], '#b5552f', { dec: 'rw_rings' });
        } else if (o.kind === 'haul') {
          var s2 = smooth(k) * 70 * o.dir;
          lying(pen, Rg.frame([o.x, o.y - 5 * smooth((k - 0.7) / 0.3), o.z + s2 + (o.dir > 0 ? 3.4 : -3.4)], o.dir > 0 ? 0 : PI), o.len - 3.4, 1);
          pen.rod([o.x, o.y + 2.5, o.z + s2 + o.dir * o.len], [o.x, o.y + 26, o.z + o.dir * 150], 0.3, '#3a3e44');
        }
        return true;
      });
      dust = dust.filter(function (q) {
        q.t += dt;
        if (q.t > q.life) return false;
        q.vy -= (q.g === undefined ? 16 : q.g) * dt;
        q.x += q.vx * dt; q.y += q.vy * dt; q.z += q.vz * dt;
        renderer.pushRaw('box', q.x, q.y, q.z, q.t * 5, q.t * 7, 0, q.s, q.s, q.s, q.c, 1, 0, 0, 0.2, null);
        return true;
      });
      if (dust.length > 420) dust.splice(0, dust.length - 420);
      // the signals in the hall
      signals.forEach(function (s) {
        var path = ctx.lanes()[s.lane];
        if (!path || Math.hypot(s.p[0] - eye[0], s.p[2] - eye[2]) > 200) return;
        var gap = path.length / 2 - cartD(s.lane), coming = gap > -14 && gap < 96;
        s.arm += ((coming ? 0.75 : 0) - s.arm) * Math.min(1, dt * 3);
        var f = Rg.child(Rg.frame(s.p, s.yaw), [0, 0, 0.5], 0, 0, -s.arm);
        pen.part(f, 'box', [2.6, 0, 0], [5.4, 1.2, 0.3], ctx.TEAM[ctx.teamOfLane(s.lane)]);
        pen.part(f, 'box', [4.4, 0, 0.02], [0.7, 1.24, 0.34], '#fff4d6');
        pen.part(f, 'box', [-0.6, 0, 0], [1.4, 1.6, 0.4], '#2a2826');
        pen.part(f, 'cyl', [-0.6, 0, 0.3], [1.0, 0.3, 1.0], coming ? '#5aff7a' : '#ff4a3a', { rx: PI / 2, m: 'neon' });
      });
    }

    function byLog(m, p) {
      var along = clamp((p[2] - m.p[2]) * m.fall, 3, m.len);
      return Math.hypot(p[0] - m.p[0], p[2] - (m.p[2] + along * m.fall)) <= BUCK_R + m.half && Math.abs(p[1] - m.p[1]) < 7;
    }
    function here(p) {
      for (var i = 0; i < marks.length; i++) {
        var m = marks[i], ours = mine(m), near = flat(p, m.p) <= R && Math.abs(p[1] - m.p[1]) < 5;
        if (m.ph === 'creak') {
          var dir = m.fall * m.way, along = (p[2] - m.p[2]) * dir;
          if (Math.abs(p[0] - m.p[0]) < m.half + BODY + 1 && along > 0 && along < m.len + 2) return { k: 'x', text: '<b>TIMBER!</b> Get out from under it' };
        }
        if (near && m.ph === 'up') {
          if (!ours) {
            return useful(m) ? { k: 'saw', text: 'Hold <b>E</b> to saw it down across THEIR track' + (m.n === 1 ? ' &bull; two on the saw go twice as fast' : '') }
              : { k: 'x', text: 'Their cart has gone by this one &bull; try the next marked tree' };
          }
          return m.cut > 0.02 ? { k: 'wedge', text: 'Hold <b>E</b> to knock the wedge out -- send it into the ferns' }
            : { k: 'x', text: 'A marked tree by OUR line &bull; if they saw at it, knock the wedge out here' };
        }
        if (near && (m.ph === 'rest' || m.ph === 'grow')) return { k: 'x', text: 'A new tree stands here in ' + Math.ceil(left(m) + (m.ph === 'rest' ? GROW : 0)) + 's' };
        if (m.ph === 'down' && byLog(m, p)) {
          return ours ? { k: 'buck', text: 'Hold <b>E</b> to buck up the log on our track' + (m.n ? ' &bull; ' + m.n + ' sawing' : '') }
            : { k: 'x', text: 'That is on THEIR track &bull; keep them off it (' + Math.ceil(left(m)) + 's)' };
        }
      }
      return null;
    }

    function hud() {
      var out = [];
      marks.forEach(function (m) {
        var who = ctx.esc(ctx.arena.teamName(ctx.teamOfLane(m.lane))), at = ctx.esc(m.name);
        if (m.ph === 'creak' && m.way > 0) out.unshift('<b>TIMBER</b> &bull; a tree is coming down on ' + who + "'s track near " + at);
        else if (m.ph === 'down') {
          out.unshift('<b>' + who + '</b> blocked near ' + at + (m.buck < 0.99 ? ' &bull; ' + Math.round((1 - m.buck) * 100) + '% bucked up'
                                                                             : ' &bull; hauled off in ' + Math.ceil(left(m)) + 's'));
        } else if (m.ph === 'up' && m.cut > 0.02) {
          out.push((mine(m) ? '<b>They are sawing</b> a tree by our line near ' : 'Sawing a tree by their line near ') + at + ' (' + Math.round(m.cut * 100) + '%)');
        }
      });
      if (out.length) return out.slice(0, 2).join(' &bull; ');
      var n = marks.filter(function (m) { return !mine(m) && m.ph === 'up' && useful(m); }).length;
      return n ? n + ' marked tree' + (n === 1 ? '' : 's') + ' still to drop on their line' : 'Redwood Giants: mind the falling timber';
    }

    function vol(p, reach) { return clamp(1 - flat(ctx.client.local.pos, p) / reach, 0.05, 1); }
    function message(msg) {
      if (msg.k !== 'timber') return false;
      var m = null, audio = ctx.client.audio;
      marks.forEach(function (q) { if (q.i === msg.i) m = q; });
      if (!m) return true;
      var ours = mine(m), by = ctx.esc(msg.by || ''), at = ctx.esc(m.name), mid = [m.p[0], m.p[1] + 1, m.line];
      if (msg.state === 'saw') {
        if (ours) ctx.say('saw' + m.i, 'THEY ARE SAWING BY OUR LINE', 'bad', 'rr_rw_saw', 'Knock the wedge out of the marked tree near ' + at);
      } else if (msg.state === 'creak') {
        m.ph = 'creak'; m.way = msg.way; m.left = msg['in'] || CREAK; stAt = now();
        audio.play('rr_rw_creak', { volume: Math.max(0.2, vol(m.p, 260)) });
        audio.later(1500, function () { this.play('rr_rw_crack', { volume: Math.max(0.12, vol(m.p, 260)) }); });
        if (msg.way > 0) ctx.say('timber', 'TIMBER!', ours ? 'bad' : 'go', null, ours ? 'One is coming down on our track near ' + at : 'Right across their track near ' + at);
      } else if (msg.state === 'down' || msg.state === 'bed') {
        var dir = m.fall * (msg.state === 'down' ? 1 : -1);
        audio.play('rr_rw_thud', { volume: Math.max(0.16, vol(m.p, 300)) });
        for (var k = 0; k < 5; k++) burst([m.p[0], m.p[1] + 0.4, m.p[2] + dir * (6 + k * 9)], 13, 9, [[0.42, 0.3, 0.18], [0.24, 0.55, 0.28], [0.7, 0.42, 0.24]], 9);
        if (flat(ctx.client.local.pos, m.p) < 60) ctx.arena.flashScreen('rgba(90,60,30,0.28)', 260);
        if (msg.state === 'down') {
          if (ours) ctx.say('log', 'TREE ACROSS OUR TRACK', 'bad', null, 'Hold E at the log to buck it up');
          else ctx.say('log', 'TREE ACROSS THEIR TRACK', 'go', null, by ? by + ' brought it down' : '');
        }
      } else if (msg.state === 'wedge') {
        audio.play('rr_rw_wedge', { volume: Math.max(0.15, vol(m.p, 160)) });
        ctx.say('wedge', ours ? 'WEDGE KNOCKED OUT' : 'THEY KNOCKED THE WEDGE OUT', ours ? 'go' : 'bad', null, by + ' sent it into the ferns');
      } else if (msg.state === 'bucked') {
        for (var n = 0; n < 6; n++) {
          var s = n % 2 ? 1 : -1;
          loose.push({ kind: 'round', x: m.p[0], y: m.p[1] + 2.3, z: m.line + (n - 2.5) * 5.4, vx: s * (9 + n), vz: (n - 2.5) * 1.6, w: 4.6, t: 0, life: 1.7 });
        }
        burst(mid, 20, 10, [[0.95, 0.78, 0.52], [0.7, 0.42, 0.24]], 7);
        audio.play('rr_rw_chop', { volume: Math.max(0.15, vol(m.p, 200)) });
        if (ours) ctx.say('log', 'LOG BUCKED UP', 'go', null, by ? by + ' cleared the line' : '');
        else ctx.say('log', 'THEY CLEARED THEIR TRACK', 'bad');
      } else if (msg.state === 'hauled') {
        loose.push({ kind: 'haul', x: m.p[0], y: m.p[1], z: m.p[2], dir: m.fall, len: m.len, t: 0, life: 2.6 });
        audio.play('rr_rw_donkey', { volume: Math.max(0.15, vol(m.p, 260)) });
        if (ours) ctx.say('log', 'HAULED OFF', 'go', null, 'The donkey engine has it');
      } else if (msg.state === 'cleared') {
        loose.push({ kind: 'haul', x: m.p[0], y: m.p[1], z: m.p[2], dir: -m.fall, len: m.len, t: 0, life: 2.6 });
      } else if (msg.state === 'grow') {
        audio.play('rr_rw_grow', { volume: vol(m.p, 90) });
      }
      return true;
    }

    return {
      load: load, apply: apply, draw: draw, here: here, hud: hud, message: message,
      held: function (reason) { return reason === 'timber' ? 'TREE ON THE TRACK' : ''; },
      labels: { saw: 'Sawing', wedge: 'Knocking the wedge out', buck: 'Bucking up the log' },
      carryName: function (kind) { return kind; }
    };
  };

  // ============================================================= rigs
  var Rigs = global.Rigs;
  if (Rigs) {
    var frame = Rigs.frame, child = Rigs.child, point = Rigs.point;
    var NONE = { radius: 1, draw: function () {} };

    function players(ctx) { return ctx.players ? ctx.players() : []; }
    function nearest(ctx, at) {
      var best = null, bd = 1e9;
      players(ctx).forEach(function (pl) {
        var d = Math.hypot(pl.pos[0] - at[0], pl.pos[2] - at[2]);
        if (d < bd) { bd = d; best = pl; }
      });
      return { p: best, d: bd };
    }
    function away(pen, p) { return pen.eye ? Math.hypot(p[0] - pen.eye[0], p[2] - pen.eye[2]) : 0; }
    function far(pen, p, d) { return away(pen, p) > d; }
    function heard(pen, p, reach) { return pen.eye && Math.hypot(p[0] - pen.eye[0], p[1] - pen.eye[1], p[2] - pen.eye[2]) < reach; }
    function facing(a, b) { return Math.atan2(b[0] - a[0], b[2] - a[2]); }
    function wrap(a) { while (a > PI) a -= TAU; while (a < -PI) a += TAU; return a; }
    function ease(v, want, rate, dt) { return v + (want - v) * (1 - Math.exp(-rate * dt)); }
    /* Somebody in the pen's frame: one of the map's mannequins
       (static/js/game/mannequin.js) in whatever hat and kit ``o`` says and
       doing whatever its pose says. */
    function person(pen, f, o) { var M = global.Mannequin; return M && o ? M.draw(pen, f, o) : null; }
    function pose() { return global.Mannequin.merge.apply(null, arguments); }
    function body() { return global.Mannequin; }
    /* The trunk frame a mannequin drawn in ``f`` with pose ``o`` will have,
       so a hand can be aimed at something in the world: inFrame(trunk,
       point) is what aimL / aimR take. */
    function trunkOf(f, o) {
      var B = global.Mannequin.body(), g = o.scale && o.scale !== 1 ? child(f, [0, 0, 0], 0, 0, 0, o.scale) : f;
      var waist = o.sit === 'chair' ? (o.seat === undefined ? 1.2 : o.seat) + B.leg.size[2] / 2 : B.waist + (o.bob || 0);
      var P = child(g, [0, waist, 0], 0, o.hipTurn || 0, 0);
      return child(P, [0, 0, 0], o.lean || 0, o.twist || 0, o.sway || 0);
    }
    function inFrame(F, w) {
      var l = Rigs.local(F, [w[0] - F.p[0], w[1] - F.p[1], w[2] - F.p[2]]);
      return [l[0] / F.s, l[1] / F.s, l[2] / F.s];
    }
    function crouch(k) { return { ll: -k, rl: -k, lk: 2 * k, rk: 2 * k, bob: -2.0 * (1 - Math.cos(k)) }; }
    function puff(pen, p, s, a, c) { pen.part(frame(p, 0), 'sph', [0, 0, 0], [s, s * 0.8, s], c || '#f2f2f0', { a: a }); }

    var HATS = ['hardhat', 'beanie', 'cap', 'akubra', 'bandana'], HATC = ['#f2b01e', '#c8362a', '#2f6aa8', '#7a5a3a', '#3f7a4a', '#d8713a'];
    function logger(i, t, extra) {
      return pose({ hat: HATS[i % 5], hatColour: HATC[(i * 5) % 6], t: t, seed: i, kit: i % 3 === 0 ? ['neckerchief'] : (i % 3 === 1 ? ['vest'] : []) }, extra);
    }

    // ---- what they carry
    var GEAR = {
      axe: function (pen, h) {
        pen.part(h, 'box', [0, 0.9, 0.2], [0.16, 2.8, 0.2], '#d8a45c');
        pen.part(h, 'box', [0, 2.1, 0.55], [0.14, 0.8, 0.9], '#c8ccd2', { m: 'metal' });
      },
      spatula: function (pen, h) {
        pen.part(h, 'box', [0, 0.2, 1.3], [0.14, 0.14, 2.6], '#d8a45c');
        pen.part(h, 'box', [0, 0.16, 2.9], [1.0, 0.08, 1.0], '#c8ccd2', { m: 'metal' });
      },
      fork: function (pen, h) { pen.part(h, 'box', [0, 0.2, 0.5], [0.08, 0.08, 0.9], '#d8dde4', { m: 'metal' }); },
      mallet: function (pen, h) {
        pen.part(h, 'box', [0, 0.4, 0.2], [0.14, 1.5, 0.14], '#d8a45c');
        pen.part(h, 'box', [0, 1.2, 0.2], [0.6, 0.6, 1.0], '#8a5a34');
      },
      chisel: function (pen, h) {
        pen.part(h, 'box', [0, 0.1, 0.3], [0.2, 0.2, 0.7], '#d8a45c');
        pen.part(h, 'box', [0, 0.1, 0.95], [0.16, 0.06, 0.7], '#d8dde4', { m: 'metal' });
      },
      plate: function (pen, h) {
        pen.part(h, 'cyl', [0, 0.1, 0.4], [1.5, 0.12, 1.5], '#f4f0e4');
        for (var k = 0; k < 5; k++) pen.part(h, 'cyl', [0, 0.26 + k * 0.22, 0.4], [1.2, 0.2, 1.2], k % 2 ? '#e0a552' : '#d89a48');
      },
      peavey: function (pen, h) {
        pen.part(h, 'box', [0, 0.2, 0], [0.16, 5.4, 0.16], '#d8a45c');
        pen.part(h, 'box', [0, -2.4, 0.3], [0.14, 0.5, 0.7], '#5a5f66', { m: 'metal' });
      },
      receiver: function (pen, h) { pen.part(h, 'box', [0, 0.1, 0.1], [0.3, 1.0, 0.3], '#1e1e22'); pen.part(h, 'box', [0, 0.5, 0.25], [0.34, 0.3, 0.4], '#d8a83a', { m: 'metal' }); },
      spyglass: function (pen, h) { pen.part(h, 'box', [0, 0.1, 0.9], [0.3, 0.3, 1.7], '#d8a83a', { m: 'metal' }); pen.part(h, 'box', [0, 0.1, 1.8], [0.44, 0.44, 0.3], '#8a5a34'); }
    };

    // ================================================== animals, of boxes
    /* A bear: ``walk`` its stride's phase (or null), ``sit`` 0..1, ``head``
       [nod, turn], ``paw`` a swipe 0..1, ``c`` its coat, ``k`` its size. */
    function bear(pen, f, o) {
      var g = child(f, [0, 0, 0], 0, 0, 0, o.k || 1), c = o.c || '#6a4226', dark = '#4a2c18', s = o.sit || 0;
      var back = child(g, [0, 3.0 - s * 0.9, 0], -s * 0.95, 0, 0);
      pen.part(back, 'box', [0, 0, 0], [3.4, 3.2, 5.6], c, { dec: 'rw_fur', dw: 1 });
      pen.part(back, 'box', [0, 1.2, 1.5], [3.0, 1.2, 2.2], c, { dec: 'rw_fur', dw: 1 });
      pen.part(back, 'box', [0, 0.5, -2.9], [0.9, 0.8, 0.5], dark);
      for (var k = 0; k < 4; k++) {
        var sx = k % 2 ? 1 : -1, fore = k < 2, ph = o.walk ? Math.sin(o.walk + (k === 1 || k === 2 ? PI : 0)) * 0.5 : 0;
        if (fore) {
          var sw = s * 0.95 + ph - (o.paw && sx > 0 ? o.paw * 1.9 : 0);
          var arm = child(back, [sx * 1.25, -0.9, 1.8], sw, 0, 0);
          pen.part(arm, 'box', [0, -1.0, 0], [1.1, 2.6, 1.2], c);
          pen.part(arm, 'box', [0, -2.3, 0.2], [1.2, 0.5, 1.5], dark);
        } else {
          var leg = child(g, [sx * 1.25, 2.2 - s * 1.2, -1.8 + s * 0.9], ph - s * 1.3, 0, 0);
          pen.part(leg, 'box', [0, -0.9, 0], [1.2, 2.2, 1.4], c);
          pen.part(leg, 'box', [0, -2.0, 0.3], [1.3, 0.5, 1.7], dark);
        }
      }
      var h = child(child(back, [0, 1.0, 2.8], s * 0.95, 0, 0), [0, 0, 0], (o.head || [0, 0])[0], (o.head || [0, 0])[1], 0);
      pen.part(h, 'box', [0, 0.4, 0.9], [2.1, 1.9, 2.0], c, { dec: 'rw_fur', dw: 1 });
      pen.part(h, 'box', [0, 0.0, 2.2], [1.1, 0.9, 1.0], '#b98a5a');
      pen.part(h, 'box', [0, 0.3, 2.74], [0.5, 0.36, 0.14], '#1a1410');
      for (sx = -1; sx <= 1; sx += 2) {
        pen.part(h, 'box', [sx * 0.8, 1.5, 0.5], [0.6, 0.6, 0.4], c);
        pen.part(h, 'box', [sx * 0.55, 0.75, 1.92], [0.2, 0.24, 0.08], '#1a1410');
      }
      if (o.nightcap) {
        pen.part(h, 'box', [0, 1.6, 0.6], [1.7, 0.5, 1.7], '#c8362a');
        pen.part(child(h, [0, 1.8, 0.4], -0.5, 0, 0), 'box', [0, 0.7, 0], [0.9, 1.5, 0.9], '#c8362a');
        pen.part(child(h, [0, 1.8, 0.4], -0.5, 0, 0), 'box', [0, 1.7, 0], [0.6, 0.6, 0.6], '#ffffff');
      }
      return h;
    }
    function beaver(pen, f, o) {
      var g = child(f, [0, 0, 0], 0, 0, 0, o.k || 1), up = o.up || 0, c = '#7a4a28';
      var b = child(g, [0, 1.0, 0], -up * 0.9, 0, 0);
      pen.part(b, 'box', [0, 0.2, 0], [1.7, 1.6, 2.7], c, { dec: 'rw_fur', dw: 1 });
      var tail = child(b, [0, -0.3, -1.3], up * 0.9 + (o.slap || 0) * 0.9, 0, 0);
      pen.part(tail, 'box', [0, 0, -1.1], [1.3, 0.2, 2.2], '#3a2a20', { dec: 'rw_planks', dw: 1 });
      var h = child(child(b, [0, 0.9, 1.3], up * 0.9, 0, 0), [0, 0, 0], o.nod || 0, o.turn || 0, 0);
      pen.part(h, 'box', [0, 0.2, 0.4], [1.3, 1.1, 1.3], c);
      pen.part(h, 'box', [0, -0.05, 1.15], [0.8, 0.6, 0.4], '#b98a5a');
      pen.part(h, 'box', [0, 0.2, 1.38], [0.34, 0.24, 0.1], '#1a1410');
      pen.part(h, 'box', [0, -0.46, 1.3], [0.4, 0.44, 0.1], '#fff6e0');
      for (var s = -1; s <= 1; s += 2) {
        pen.part(h, 'box', [s * 0.4, 0.5, 1.06], [0.15, 0.18, 0.06], '#1a1410');
        pen.part(h, 'box', [s * 0.55, 0.8, 0.2], [0.3, 0.3, 0.2], c);
        pen.part(b, 'box', [s * 0.6, -0.3 - up * 0.2, 1.2], [0.4, 0.9, 0.5], '#5a3418', { rx: -0.5 - (o.work || 0) });
        pen.part(g, 'box', [s * 0.6, 0.22, -0.5 + up * 0.6], [0.6, 0.42, 1.0], '#5a3418');
      }
      if (o.hat) {
        pen.part(h, 'box', [0, 0.95, 0.4], [1.2, 0.5, 1.3], o.hat);
        pen.part(h, 'box', [0, 0.74, 0.55], [1.5, 0.14, 1.8], o.hat);
      }
      return h;
    }
    function squirrel(pen, f, o) {
      var g = child(f, [0, 0, 0], 0, 0, 0, o.k || 1), c = o.c || '#b0522a';
      pen.part(g, 'box', [0, 0.5, 0], [0.6, 0.7, 1.2], c);
      pen.part(g, 'box', [0, 0.85, 0.75], [0.55, 0.55, 0.6], c);
      pen.part(g, 'box', [0, 0.75, 1.1], [0.26, 0.24, 0.2], '#f0d8b8');
      for (var s = -1; s <= 1; s += 2) {
        pen.part(g, 'box', [s * 0.18, 1.2, 0.62], [0.14, 0.26, 0.12], c);
        pen.part(g, 'box', [s * 0.29, 0.92, 0.9], [0.04, 0.12, 0.12], '#1a1410');
      }
      var t = child(g, [0, 0.6, -0.6], -0.5 + (o.flick || 0) * 0.5, 0, 0);
      pen.part(t, 'box', [0, 0.6, -0.1], [0.5, 1.3, 0.5], c);
      pen.part(t, 'box', [0, 1.4, 0.15], [0.46, 0.6, 0.6], '#d8824a');
    }

    // ============================================================ the west
    // ---- the bunks of the Long Sleeper: blankets rising and falling, Zs --
    // and one of the sixty is not a logger
    Rigs.register('rw_bunks', function (spec, ctx) {
      var beds = spec.beds || [], snored = -20, cols = ['#c8362a', '#2f6aa8', '#e8b03a', '#3f7a4a', '#8a4a7a', '#d8713a'];
      return {
        radius: 130,
        draw: function (pen, t) {
          for (var i = 0; i < beds.length; i++) {
            var b = beds[i];
            if (i % 5 === 3 || far(pen, b, 74)) continue;
            var br = Math.sin(t * 1.1 + i * 1.9);
            if (i === 11) {
              // (he was asleep here when they moved in, and nobody has liked to say)
              pen.part(frame([b[0] + 3.0, b[1] + 1.0 + br * 0.08, b[2]], 0), 'box', [0, 0, 0], [4.6, 1.8 + br * 0.16, 3.2], '#8a4a7a');
              var bf = child(frame([b[0] + 0.4, b[1] + 0.9, b[2]], -PI / 2), [0, 0, 0], -1.2, 0, 0, 0.62);
              pen.blocks = true;
              pen.part(bf, 'box', [0, 0.4, 0.9], [2.1, 1.9, 2.0], '#6a4226');
              pen.part(bf, 'box', [0, 0.0, 2.2], [1.1, 0.9, 1.0], '#b98a5a');
              pen.part(bf, 'box', [0, 0.3, 2.74], [0.5, 0.36, 0.14], '#1a1410');
              pen.part(bf, 'box', [0, 1.6, 0.6], [1.7, 0.6, 1.7], '#ffffff');
              pen.part(child(bf, [0, 1.8, 0.4], -0.5, 0, 0), 'box', [0, 0.7, 0], [0.9, 1.6, 0.9], '#c8362a');
              pen.blocks = false;
            } else {
              var f = child(frame([b[0] + 5.2, b[1] + 0.52, b[2]], PI / 2), [0, 0, 0], -PI / 2, 0, 0);
              person(pen, f, { hat: i % 3 ? null : 'beanie', hatColour: cols[(i * 5) % 6], turn: Math.sin(i * 3) * 0.5 });
              pen.part(frame([b[0] + 3.3, b[1] + 0.66 + br * 0.05, b[2]], 0), 'box', [0, 0, 0], [3.9, 1.2 + br * 0.12, 2.8], cols[(i * 7 + 2) % 6]);
            }
            // what sleep is made of
            if (i % 2 === 0) {
              for (var z = 0; z < 2; z++) {
                var u = (t * 0.32 + i * 0.37 + z * 0.5) % 1, s = 0.3 + u * 0.5, a = Math.sin(u * PI);
                var q = frame([b[0] + 0.6 + Math.sin(u * 5 + i) * 0.5, b[1] + 1.4 + u * 2.3, b[2]], 0);
                pen.part(q, 'box', [0, s * 0.5, 0], [s, s * 0.2, 0.08], '#f4f8ff', { a: a, m: 'neon' });
                pen.part(q, 'box', [0, 0, 0], [s * 1.3, s * 0.2, 0.08], '#f4f8ff', { a: a, rz: 0.72, m: 'neon' });
                pen.part(q, 'box', [0, -s * 0.5, 0], [s, s * 0.2, 0.08], '#f4f8ff', { a: a, m: 'neon' });
              }
            }
          }
          if (t - snored > 4.2 && ctx.sound && heard(pen, [spec.p[0], spec.p[1], spec.p[2]], 110)) {
            snored = t;
            var w = beds[Math.floor(h1(Math.floor(t)) * beds.length)];
            if (w) ctx.sound('rr_rw_snore', w, 0.8);
          }
        }
      };
    });

    // ---- smoke out of a chimney
    Rigs.register('rw_smoke', function (spec) {
      var s = spec.s || 1;
      return {
        radius: 240,
        draw: function (pen, t) {
          for (var i = 0; i < 5; i++) {
            var u = (t * 0.16 + i / 5 + spec.p[0] * 0.013) % 1;
            puff(pen, [spec.p[0] + u * 6 * s + Math.sin(u * 7 + i) * 0.8, spec.p[1] + u * 15 * s, spec.p[2] + Math.cos(u * 5 + i) * 0.8],
                 s * (1.4 + u * 4.2), 0.5 * (1 - u), '#e8e4de');
          }
        }
      };
    });

    // ---- the mill pond: rings, a log with two people trying to stay on it,
    // a frog with opinions
    Rigs.register('rw_pond', function (spec, ctx) {
      var croaked = -10, fell = 0;
      return {
        radius: 170,
        draw: function (pen, t) {
          var p = spec.p, M = body();
          for (var i = 0; i < 7; i++) {
            var n = Math.floor(t / 3.4 + i * 0.31), u = (t / 3.4 + i * 0.31) % 1, a = h1(n * 13 + i) * TAU, r = Math.sqrt(h1(n * 7 + i * 3)) * 0.8;
            var q = [p[0] + Math.cos(a) * spec.rx * r, p[1] + 0.05, p[2] + Math.sin(a) * spec.rz * r];
            if (far(pen, q, 150)) continue;
            pen.part(frame(q, 0), 'cyl', [0, 0, 0], [0.8 + u * 7, 0.03, 0.8 + u * 7], '#e8fbff', { a: 0.34 * (1 - u) });
          }
          // birling: the log spins, they run; every so often one of them is in
          var lp = [p[0] + 20, p[1] - 0.15, p[2] - 20];
          if (M && !far(pen, lp, 150)) {
            var cyc = (t % 17) / 17, sp = Math.sin(t * 0.6) * 5 + (cyc > 0.78 ? 7 : 0), turn = t * 3.4 + Math.sin(t * 0.6) * 4;
            pen.part(child(frame(lp, 0.3), [0, 0, 0], 0, 0, 0), 'box', [0, 0, 0], [13, 2.3, 2.3], '#b5552f', { rx: turn, dec: 'rw_barkh', dw: 1 });
            for (var s = -1; s <= 1; s += 2) {
              var out = s > 0 && cyc > 0.82, k = out ? clamp((cyc - 0.82) / 0.07, 0, 1) : 0;
              var f = child(frame(lp, 0.3), [s * 3.8, 1.15 + (out ? Math.sin(k * PI) * 2.4 - k * 4.2 : 0), out ? k * 4.6 : 0], out ? k * 2.0 : 0, s > 0 ? -PI / 2 : PI / 2, 0);
              if (out && cyc > 0.95) continue;
              var o = pose(M.run(turn * 1.1 + s, 0.5), { hat: s > 0 ? 'cap' : 'beanie', hatColour: s > 0 ? '#c8362a' : '#2f6aa8', t: t,
                                                          la: -1.5 + Math.sin(t * 5 + s) * 0.5, ra: -1.5 - Math.sin(t * 5 + s) * 0.5, lx: 1.1, rx: 1.1, lean: 0.1 });
              person(pen, f, o);
            }
            if (cyc > 0.88 && cyc < 0.97) {
              for (i = 0; i < 9; i++) {
                var v = (cyc - 0.88) / 0.09, b2 = i * 0.7;
                pen.part(frame([lp[0] + 4 + Math.cos(b2) * v * 4, p[1] + Math.sin(v * PI) * 3.4, lp[2] + 4 + Math.sin(b2) * v * 4], b2), 'box', [0, 0, 0], [0.5, 0.5, 0.5], '#e8fbff', { a: 1 - v });
              }
              if (t - fell > 6 && ctx.sound) { fell = t; ctx.sound('rr_rw_splash', lp, 0.7); }
            }
          }
          // the frog
          var fp = [p[0] - 30, p[1] + 0.12, p[2] + 21];
          if (!far(pen, fp, 90)) {
            var hop = Math.max(0, Math.sin(t * 0.7) * 6 - 5), fr = frame([fp[0], fp[1] + hop * 2, fp[2]], 0.6), chin = Math.abs(Math.sin(t * 2.2));
            pen.blocks = true;
            pen.part(frame(fp, 0.2), 'box', [0, 0, 0], [3.4, 0.14, 3.0], '#4fc05a');
            pen.part(fr, 'box', [0, 0.5, 0], [1.3, 0.8, 1.5], '#6fd04a');
            pen.part(fr, 'box', [0, 0.36, 0.7], [1.0 + chin * 0.3, 0.5, 0.5 + chin * 0.3], '#e8f0a0');
            for (s = -1; s <= 1; s += 2) {
              pen.part(fr, 'box', [s * 0.42, 1.06, 0.5], [0.36, 0.4, 0.36], '#8fe060');
              pen.part(fr, 'box', [s * 0.42, 1.1, 0.7], [0.16, 0.2, 0.06], '#1a1410');
              pen.part(fr, 'box', [s * 0.8, 0.3, -0.3], [0.5, 0.5, 1.1], '#55b038');
            }
            pen.blocks = false;
            if (t - croaked > 9 && ctx.sound && heard(pen, fp, 60)) { croaked = t; ctx.sound('rr_rw_quack', fp, 0.5); }
          }
        }
      };
    });

    // ---- the sawmill: the head saw, a log going through it on its carriage,
    // the sawyer at the lever; under the floor, the belts that drive it
    Rigs.register('rw_mill', function (spec, ctx) {
      var sang = -20;
      return {
        radius: 130,
        draw: function (pen, t) {
          var p = spec.p, R = spec.reach, M = body();
          if (far(pen, p, 190)) return;
          var spin = t * 22, f = frame([p[0], p[1] + 2.9, p[2] + 2.0], 0);
          pen.part(f, 'cyl', [0, 0, 0], [10.6, 0.16, 10.6], '#c8ccd2', { rx: PI / 2, m: 'metal' });
          pen.part(f, 'cyl', [0, 0, 0], [2.6, 0.34, 2.6], '#c8362a', { rx: PI / 2 });
          for (var k = 0; k < 18; k++) {
            var a = spin + k * TAU / 18;
            pen.part(f, 'box', [Math.cos(a) * 5.4, Math.sin(a) * 5.4, 0], [0.7, 0.5, 0.2], '#e8ecf0', { rz: a + 0.5, m: 'metal' });
          }
          // the carriage: out slowly through the saw, back at a run
          var u = (t / 9) % 1, go = u < 0.72 ? smooth(u / 0.72) : 1 - smooth((u - 0.72) / 0.28), x = lerp(-R + 5, R - 5, go), cut = u < 0.72;
          var c = frame([p[0] + x, p[1], p[2] + 5.0], 0);
          pen.part(c, 'box', [0, 0.8, 0], [13, 0.6, 4.4], '#3a3e44', { m: 'metal' });
          for (k = -1; k <= 1; k++) pen.part(c, 'box', [k * 5, 2.2, 1.8], [0.5, 2.6, 0.6], '#c8362a');
          pen.part(c, 'box', [0, 2.6, -0.2], [12, 3.0, 3.0], '#b5552f', { dec: 'rw_barkh', dw: 1 });
          pen.part(c, 'box', [0, 2.6, -1.78], [12.1, 2.9, 0.2], '#efc98a');
          if (cut && Math.abs(x) < 9) {
            for (k = 0; k < 7; k++) {
              var v = (t * 2.4 + k / 7) % 1;
              pen.part(frame([p[0] - 1 - v * 7, p[1] + 2.4 + Math.sin(v * PI) * 2.2 - v * 2, p[2] + 2.2 + Math.sin(k * 2.1) * v * 2], k), 'box', [0, 0, 0], [0.34, 0.34, 0.34], '#f0c88a', { a: 1 - v * 0.6 });
            }
            if (t - sang > 8 && ctx.sound && heard(pen, p, 120)) { sang = t; ctx.sound('rr_rw_bigsaw', p, 0.7); }
          }
          if (M && !far(pen, p, 110)) {
            var lf = frame([p[0] - 4, p[1], p[2] - 4.2], 0.25), pull = cut ? -0.2 : -0.9;
            person(pen, lf, pose(M.idle(t, 2), { hat: 'cap', hatColour: '#2f6aa8', kit: ['apron'], t: t, ra: -1.2 + pull * 0.4, turn: -0.2 }));
            pen.rod([p[0] - 5.2, p[1], p[2] - 2.9], [p[0] - 5.2, p[1] + 3.6, p[2] - 2.9 + pull], 0.24, '#c8ccd2');
            person(pen, frame([p[0] + R - 3, p[1], p[2] + 9.4], PI), pose(M.idle(t, 5), { hat: 'beanie', hatColour: '#c8362a', t: t, hold: GEAR.peavey, ra: -0.7 }));
          }
          // below: the line shaft, a wheel either end, the belt running
          var by = spec.below;
          if (pen.eye && pen.eye[1] < p[1] + 3 && !far(pen, p, 80)) {
            for (var s = -1; s <= 1; s += 2) {
              var w = frame([p[0] + 17, by + 3.0 + 2.6, p[2] + s * 5], 0);
              pen.part(w, 'cyl', [0, 0, 0], [5.0, 0.8, 5.0], '#5a5f66', { rx: PI / 2, m: 'metal' });
              for (k = 0; k < 3; k++) pen.part(w, 'box', [0, 0, s * 0.46], [4.2, 0.5, 0.1], '#c8362a', { rz: t * 5 + k * PI / 3 });
            }
            pen.rod([p[0] + 17, by + 5.6, p[2] - 7], [p[0] + 17, by + 5.6, p[2] + 7], 0.5, '#8c8a86', { m: 'metal' });
            pen.rod([p[0] + 14.6, by + 5.6, p[2]], [p[0] + 1.5, by + 8.0, p[2]], 0.5, '#6a4a30');
          }
        }
      };
    });

    // ---- the jackladder: a chain with a log on it every so often
    Rigs.register('rw_jack', function (spec) {
      return {
        radius: 130,
        draw: function (pen, t) {
          var a = spec.p, b = spec.q;
          if (far(pen, a, 170)) return;
          var L = Math.hypot(b[0] - a[0], b[1] - a[1]), pitch = Math.atan2(b[1] - a[1], Math.abs(b[0] - a[0]));
          function at(u) { return [lerp(a[0], b[0], u), lerp(a[1], b[1], u) + 1.5, a[2]]; }
          for (var k = 0; k < 12; k++) {
            var u = (t * 0.07 + k / 12) % 1;
            pen.part(frame(at(u), 0), 'box', [0, 0, 0], [0.9, 0.34, 1.1], '#3a3e44', { rz: -pitch, m: 'metal' });
          }
          for (k = 0; k < 2; k++) {
            u = (t * 0.07 + k * 0.5) % 1;
            if (u > 0.9) continue;
            var q = at(u);
            pen.part(frame([q[0], q[1] + 1.1, q[2]], 0), 'box', [0, 0, 0], [8.6, 2.0, 2.0], '#a8532c', { rz: -pitch, dec: 'rw_barkh', dw: 1 });
          }
          void L;
        }
      };
    });

    // ---- a water wheel, paddles dripping
    Rigs.register('rw_wheel', function (spec) {
      var r = spec.r || 8;
      return {
        radius: 130,
        draw: function (pen, t) {
          if (far(pen, spec.p, 190)) return;
          var f = child(frame(spec.p, 0), [0, 0, 0], t * 0.55, 0, 0);
          pen.part(f, 'cyl', [0, 0, 0], [1.5, 5.4, 1.5], '#3a3e44', { rz: PI / 2, m: 'metal' });
          for (var k = 0; k < 12; k++) {
            var a = k * TAU / 12, c = Math.cos(a), s = Math.sin(a);
            pen.part(f, 'box', [0, c * r * 0.93, s * r * 0.93], [4.0, 0.3, 2.2], '#8a5a34', { rx: a + PI / 2 });
            for (var side = -1; side <= 1; side += 2) pen.part(f, 'box', [side * 2.0, c * r * 0.86, s * r * 0.86], [0.4, 0.9, r * 0.5], '#a9713c', { rx: a });
            if (k % 2 === 0) for (side = -1; side <= 1; side += 2) pen.part(f, 'box', [side * 2.0, c * r * 0.43, s * r * 0.43], [0.36, r * 0.86, 0.5], '#8a5a34', { rx: a });
          }
          for (k = 0; k < 6; k++) {
            var u = (t * 1.1 + k / 6) % 1;
            pen.part(frame([spec.p[0] + Math.sin(k * 2) * 1.6, spec.p[1] + 2 - u * 8, spec.p[2] + r * 0.9], k), 'box', [0, 0, 0], [0.24, 0.6, 0.24], '#bfeeff', { a: 0.8 });
          }
        }
      };
    });

    // ---- the burner: smoke, sparks, sawdust tipping in at the top
    Rigs.register('rw_burner', function (spec) {
      return {
        radius: 320,
        draw: function (pen, t) {
          var p = spec.p, q = spec.q, i, u;
          for (i = 0; i < 7; i++) {
            u = (t * 0.1 + i / 7) % 1;
            puff(pen, [p[0] + u * 16 + Math.sin(u * 6 + i) * 2, p[1] + 2 + u * 42, p[2] + Math.cos(u * 4 + i) * 2], 3.6 + u * 11, 0.42 * (1 - u), '#d8d0c6');
          }
          if (far(pen, p, 220)) return;
          for (i = 0; i < 16; i++) {
            u = (t * 0.5 + h1(i) ) % 1;
            pen.part(frame([p[0] + Math.sin(i * 2.4 + t * 0.8) * (1.5 + u * 5) + u * 5, p[1] + u * 18, p[2] + Math.cos(i * 1.9 + t) * (1.5 + u * 4)], t * 3 + i), 'box', [0, 0, 0],
                     [0.34, 0.34, 0.34], i % 3 ? '#ffb02e' : '#ff6a2a', { m: 'neon', a: 1 - u });
          }
          for (i = 0; i < 9; i++) {
            u = (t * 0.22 + i / 9) % 1;
            pen.part(frame([lerp(q[0], p[0] + 3.4, u), lerp(q[1], p[1] - 7.0, u) + 0.8, q[2]], i), 'box', [0, 0, 0], [1.2, 0.5, 1.3], '#f0cc98');
          }
        }
      };
    });

    // ---- the griddle: cooks skating round it with bacon tied to their
    // feet, which is how you grease a pan this size
    Rigs.register('rw_griddle', function (spec, ctx) {
      var r = spec.r, hiss = -10;
      return {
        radius: 130,
        draw: function (pen, t) {
          var p = spec.p, M = body(), i;
          if (!M || far(pen, p, 190)) return;
          for (i = 0; i < 4; i++) {
            var w = t * 0.62, a = w + i * TAU / 4 + Math.sin(t * 0.9 + i) * 0.12, rr = r + Math.sin(t * 1.3 + i * 2) * 0.7;
            var push = Math.sin(t * 3.0 + i * 1.5), f = frame([p[0] + Math.cos(a) * rr, p[1] + 0.3, p[2] + Math.sin(a) * rr], -a);
            f = child(f, [0, 0, 0], 0, PI, 0.16);
            var o = { hat: 'chef', t: t, kit: ['apron'], lean: 0.34, nod: -0.25, ll: push * 0.55, rl: -push * 0.55, lx: 0.5, rx: 0.5, la: 0.5 - push * 0.7,
                      ra: 0.5 + push * 0.7, bob: -0.14, twist: push * 0.14 };
            if (i === 2) { o.hold = GEAR.spatula; o.ra = -1.1; }
            var fr = person(pen, f, o);
            if (fr && pen.near) {
              [fr.foot.l, fr.foot.r].forEach(function (ft) {
                pen.part(ft, 'box', [0, -0.24, 0.1], [0.9, 0.2, 2.4], '#d8563f');
                pen.part(ft, 'box', [0.14, -0.22, 0.1], [0.24, 0.22, 2.42], '#ffe2c8');
                pen.part(ft, 'box', [-0.28, -0.22, 0.1], [0.16, 0.22, 2.42], '#ffe2c8');
              });
            }
            // the shine they leave behind them
            for (var k = 1; k < 5; k++) {
              var b = a - k * 0.13;
              pen.part(frame([p[0] + Math.cos(b) * rr, p[1] + 0.07, p[2] + Math.sin(b) * rr], -b), 'box', [0, 0, 0], [1.7, 0.04, 1.6], '#ffe79a', { a: 0.5 - k * 0.1, m: 'neon' });
            }
          }
          for (i = 0; i < 6; i++) {
            var u = (t * 0.4 + i / 6) % 1, c = h1(i) * TAU, q = 3 + h1(i * 3) * 7;
            puff(pen, [p[0] + Math.cos(c) * q, p[1] + 0.6 + u * 8, p[2] + Math.sin(c) * q], 1 + u * 3, 0.34 * (1 - u), '#ffffff');
          }
          if (t - hiss > 2.6 && ctx.sound && heard(pen, p, 60)) { hiss = t; ctx.sound('rr_rw_flop', p, 0.25); }
        }
      };
    });

    // ---- six people, a blanket, and a pancake the size of a cart
    Rigs.register('rw_flapjack', function (spec, ctx) {
      var flopped = -10;
      return {
        radius: 150,
        draw: function (pen, t) {
          var p = spec.p, M = body();
          if (!M || far(pen, p, 260)) return;
          var T = 4.6, u = (t % T) / T, air = clamp((u - 0.16) / 0.66, 0, 1), up = 4 * air * (1 - air), H = 24;
          var held = u < 0.16 || u > 0.82, dip = held ? Math.sin(clamp(u > 0.82 ? (u - 0.82) / 0.18 : 1 - u / 0.16, 0, 1) * PI) : 0;
          var y = p[1] + 3.5 - dip * 0.8, k;
          var cf = frame([p[0], y, p[2]], 0);
          for (k = 0; k < 8; k++) {
            pen.part(child(cf, [0, 0, 0], 0, k * TAU / 8, 0), 'box', [0, -0.3 * dip, 2.6], [4.3, 0.14, 5.2], k % 2 ? '#c8362a' : '#f6f0e2', { rx: -0.12 - dip * 0.1 });
          }
          for (k = 0; k < 6; k++) {
            var a = k * TAU / 6, f = frame([p[0] + Math.sin(a) * 6.4, p[1], p[2] + Math.cos(a) * 6.4], a + PI);
            var look = up > 0.05 ? -0.9 * Math.min(1, up * 1.6) : 0.1;
            person(pen, f, logger(k, t, { la: -1.45 + dip * 0.3, ra: -1.45 + dip * 0.3, lx: 0.05, rx: 0.05, nod: look, lean: dip * 0.12, hat: k % 2 ? 'chef' : 'beanie' }));
          }
          // over it goes, twice, and it is never quite round again
          var pf = child(frame([p[0], y + 0.5 + up * H, p[2]], 0.2), [0, 0, 0], air * TAU * 1.5, 0, Math.sin(air * 9) * 0.12);
          pen.part(pf, 'cyl', [0, 0, 0], [9.4, 0.8, 9.0], '#eab564');
          pen.part(pf, 'cyl', [0, 0.3, 0], [8.0, 0.4, 7.7], '#c8823a');
          pen.part(pf, 'cyl', [0, -0.3, 0], [8.0, 0.4, 7.7], '#f6d592');
          if (u > 0.82 && t - flopped > 2 && ctx.sound) { flopped = t; ctx.sound('rr_rw_flop', p, 0.8); }
        }
      };
    });

    // ---- syrup, a drop at a time
    Rigs.register('rw_drip', function (spec) {
      return {
        radius: 60,
        draw: function (pen, t) {
          if (far(pen, spec.p, 120)) return;
          var u = (t * 0.3) % 1, h = spec.h, s = smooth(Math.min(1, u * 1.6)), y = spec.p[1] - s * h;
          pen.part(frame([spec.p[0], (spec.p[1] + y) / 2, spec.p[2]], 0), 'box', [0, 0, 0], [0.16 + 0.1 * (1 - s), s * h, 0.16 + 0.1 * (1 - s)], '#ffa61e', { a: 0.9 * (1 - Math.max(0, u - 0.8) * 5) });
          pen.part(frame([spec.p[0], y, spec.p[2]], 0), 'sph', [0, 0, 0], [0.8, 1.1, 0.8], '#ffb23a');
        }
      };
    });

    // ---- a camp fire, and the pot over it
    Rigs.register('rw_fire', function (spec) {
      return {
        radius: 110,
        draw: function (pen, t) {
          var p = spec.p, i;
          if (far(pen, p, 170)) return;
          for (i = 0; i < 7; i++) {
            var u = (t * 1.3 + i / 7) % 1, a = i * 2.4 + t * 0.3, r = (1 - u) * 0.9, s = (1 - u) * 1.3 + 0.1;
            pen.part(frame([p[0] + Math.cos(a) * r, p[1] + 0.3 + u * 3.4, p[2] + Math.sin(a) * r], t * 2 + i), 'box', [0, 0, 0], [s, s * 1.3, s], ['#ffd23a', '#ff9a2a', '#ff5a1e'][i % 3], { m: 'neon', a: 1 - u * 0.5 });
          }
          for (i = 0; i < 5; i++) { u = (t * 0.5 + i * 0.37) % 1; pen.part(frame([p[0] + Math.sin(i * 3 + t) * u * 2, p[1] + 2 + u * 8, p[2] + Math.cos(i * 2 + t) * u * 2], i), 'box', [0, 0, 0], [0.16, 0.16, 0.16], '#ffb02e', { m: 'neon', a: 1 - u }); }
          puff(pen, [p[0] + Math.sin(t) * 0.6 + (t * 0.3 % 1) * 3, p[1] + 4 + (t * 0.3 % 1) * 9, p[2]], 1 + (t * 0.3 % 1) * 3, 0.24 * (1 - (t * 0.3 % 1)), '#e8e4de');
          if (far(pen, p, 90)) return;
          for (i = 0; i < 3; i++) { a = i * TAU / 3 + 0.5; pen.rod([p[0] + Math.cos(a) * 2.6, p[1] - 0.2, p[2] + Math.sin(a) * 2.6], [p[0], p[1] + 6.6, p[2]], 0.22, '#7d5230'); }
          var sw = Math.sin(t * 1.2) * 0.12;
          pen.rod([p[0], p[1] + 6.4, p[2]], [p[0] + sw, p[1] + 4.2, p[2]], 0.1, '#3a3e44');
          pen.part(frame([p[0] + sw, p[1] + 3.5, p[2]], 0), 'cyl', [0, 0, 0], [1.7, 1.4, 1.7], '#3a3e44', { m: 'metal' });
          if (!body()) return;
          person(pen, frame([p[0] - 8.0, p[1] - 0.3, p[2] - 1.4], PI / 2), logger(5, t, pose({ sit: 'chair', seat: 1.9 }, body().sip(t, 3, -1), { hold: 'mug' })));
          person(pen, frame([p[0] + 8.0, p[1] - 0.3, p[2] + 1.2], -PI / 2), logger(8, t, pose({ sit: 'chair', seat: 1.9 }, body().talk(t, 4, 1))));
        }
      };
    });
    // ---- splitting tomorrow's wood
    Rigs.register('rw_splitter', function (spec, ctx) {
      var hit = -10;
      return {
        radius: 60,
        draw: function (pen, t) {
          var p = spec.p, M = body(), c = (t % 2.6) / 2.6, up = c < 0.5 ? smooth(c / 0.5) : 1 - clamp((c - 0.5) / 0.1, 0, 1), k = clamp((c - 0.6) / 0.25, 0, 1);
          if (!M || far(pen, p, 110)) return;
          person(pen, frame([p[0], p[1] - 2.4, p[2] + 2.9], PI), logger(11, t, { la: lerp(-1.1, -3.3, up), ra: lerp(-1.1, -3.3, up), lx: -0.2, rx: -0.2, lean: lerp(0.3, -0.1, up), hold: GEAR.axe }));
          if (c < 0.6) pen.part(frame([p[0], p[1] + 0.9, p[2]], 0.2), 'cyl', [0, 0, 0], [1.1, 1.8, 1.1], '#c8803c');
          else if (c < 0.97) for (var s = -1; s <= 1; s += 2) pen.part(frame([p[0] + s * (0.4 + k * 2.2), p[1] + 0.9 + Math.sin(k * PI) * 1.4 - k * k * 2.4, p[2]], 0), 'box', [0, 0, 0], [0.5, 1.8, 1.0], '#efc98a', { rz: s * -k * 2.2 });
          if (c > 0.6 && c < 0.7 && t - hit > 1.5 && ctx.sound && heard(pen, p, 60)) { hit = t; ctx.sound('rr_rw_chop', p, 0.45); }
        }
      };
    });
    // ---- Blue.  He is bigger than the cookhouse door and knows it.
    Rigs.register('rw_ox', function (spec, ctx) {
      var look = 0, last = null;
      return {
        radius: 90, blocks: true,
        draw: function (pen, t) {
          var p = spec.p, n = nearest(ctx, p), dt = last === null ? 0 : clamp(t - last, 0, 0.1), s, k;
          last = t;
          if (far(pen, p, 170)) return;
          var yaw = 0.95, f = child(frame(p, yaw), [0, 0, 0], 0, 0, 0, 1.55), c = '#3f74c8', d = '#2c5496';
          look = ease(look, n.p && n.d < 40 ? clamp(wrap(facing(p, n.p.pos) - yaw), -1.0, 1.0) : Math.sin(t * 0.3) * 0.4, 2, dt);
          var br = Math.sin(t * 1.2) * 0.05;
          pen.part(f, 'box', [0, 3.5 + br, 0], [3.4, 3.2 + br, 6.2], c, { dec: 'rw_fur', dw: 1 });
          pen.part(f, 'box', [0, 4.9 + br, 1.7], [3.0, 1.4, 2.6], c, { dec: 'rw_fur', dw: 1 });
          for (k = 0; k < 4; k++) {
            var x = k % 2 ? 1.1 : -1.1, z = k < 2 ? 2.2 : -2.2, st = k === 0 ? Math.max(0, Math.sin(t * 0.9) - 0.9) * 4 : 0;
            pen.part(f, 'box', [x, 1.2 + st, z], [1.0, 2.4, 1.1], d); pen.part(f, 'box', [x, 0.25 + st, z + 0.05], [1.1, 0.5, 1.3], '#2a2a30');
          }
          var h = child(f, [0, 4.5, 3.2], n.p && n.d < 40 ? -0.05 : 0.35 + Math.sin(t * 0.5) * 0.1, look, 0), chew = Math.sin(t * 5) * 0.12;
          pen.part(h, 'box', [0, 0.3, 1.0], [1.9, 2.0, 2.2], c, { dec: 'rw_fur', dw: 1 });
          pen.part(h, 'box', [0, -0.1, 2.3], [1.6, 1.4, 1.1], '#a8c4ee'); pen.part(h, 'box', [chew, -0.8, 2.1], [1.3, 0.4, 1.3], '#8fb0e0');
          pen.part(h, 'box', [0, 1.3, 1.4], [1.6, 0.7, 1.4], d); pen.part(h, 'box', [chew * 2 + 0.5, -0.55, 2.95], [1.6, 0.1, 0.1], '#e8c84a');
          for (s = -1; s <= 1; s += 2) {
            pen.part(h, 'box', [s * 0.97, 0.6, 1.5], [0.1, 0.36, 0.3], '#14140f');
            pen.part(child(h, [s * 1.0, 1.0, 0.5], 0, Math.sin(t * 2.3 + s) * 0.24, s * -0.2), 'box', [s * 0.6, 0, 0], [1.2, 0.5, 0.3], d);
            pen.part(h, 'box', [s * 1.5, 1.5, 0.7], [1.5, 0.5, 0.5], '#f4ead2'); pen.part(h, 'box', [s * 2.3, 2.1, 0.7], [0.42, 1.4, 0.42], '#f4ead2');
            pen.part(h, 'box', [s * 0.4, 0.1, 2.88], [0.3, 0.3, 0.1], '#3a4a6a');
          }
          pen.part(f, 'box', [0, 2.5, 3.5], [1.0, 1.1, 0.5], '#d8a83a', { m: 'metal' }); pen.part(f, 'box', [0, 3.3, 3.2], [3.0, 0.5, 0.7], '#c8362a');
          var tl = child(f, [0, 4.4, -3.1], 0.2, 0, Math.sin(t * 2.1) * 0.35);
          pen.part(tl, 'box', [0, -1.3, 0], [0.3, 2.6, 0.3], d); pen.part(tl, 'box', [0, -2.8, 0], [0.7, 1.0, 0.6], '#1e2c4a');
        }
      };
    });

    // ---- breakfast: both tables eating, a cook coming round with more
    Rigs.register('rw_diners', function (spec) {
      return {
        radius: 60,
        draw: function (pen, t) {
          var p = spec.p, M = body();
          if (!M || far(pen, p, 78)) return;
          for (var i = 0; i < 12; i++) {
            if (i === 4 || i === 9) continue;
            var tz = i < 6 ? -spec.dz : spec.dz, s = i % 2 ? 1 : -1, x = -9 + (i % 6 >> 1) * 8.6;
            var f = frame([p[0] + x, p[1], p[2] + tz + s * 3.0], s > 0 ? PI : 0), bite = Math.max(0, Math.sin(t * 2.2 + i * 1.7));
            person(pen, f, logger(i, t, { sit: 'chair', seat: 1.66, hold: GEAR.fork, aimR: [-0.3, 0.9 + bite * 1.5, 1.4 - bite * 0.3], aimL: [0.6, 0.9, 1.4], nod: 0.16 - bite * 0.1, turn: Math.sin(t * 0.5 + i) * 0.3 }));
          }
          var w = (t * 0.07) % 2, go = w < 1 ? w : 2 - w, cf = frame([p[0] - 12 + go * 24, p[1], p[2]], w < 1 ? PI / 2 : -PI / 2);
          person(pen, cf, pose(M.walk(go * 24 / 3.8 * TAU, 0.5), { hat: 'chef', kit: ['apron'], t: t, aimL: [0.5, 1.5, 1.6], aimR: [-0.5, 1.5, 1.6], holdL: GEAR.plate }));
        }
      };
    });

    Rigs.register('rw_dinnerbell', function (spec, ctx) {
      var rung = -40;
      return {
        radius: 60,
        draw: function (pen, t) {
          var p = spec.p, c = t % 26, on = c < 2.2, sw = on ? Math.sin(t * 30) * 0.14 : Math.sin(t * 1.2) * 0.04;
          if (far(pen, p, 110)) return;
          if (on && t - rung > 10 && ctx.sound) { rung = t; ctx.sound('rr_rw_bell', p, 0.8); }
          var f = child(frame([p[0], p[1] + 1.0, p[2]], PI / 2), [0, 0, 0], 0, 0, sw);
          pen.rod(point(f, [0, 0, 0]), [p[0], p[1] + 1.2, p[2]], 0.08, '#e6cf9c');
          [[[0, -0.2, 0], [1.1, -2.2, 0]], [[1.1, -2.2, 0], [-1.1, -2.2, 0]], [[-1.1, -2.2, 0], [-0.1, -0.3, 0]]].forEach(function (l) {
            pen.rod(point(f, l[0]), point(f, l[1]), 0.2, '#c8ccd2', { m: 'metal' });
          });
        }
      };
    });

    // ---- the flume: water running, and logs coming down it very fast
    Rigs.register('rw_flume', function (spec, ctx) {
      var pts = spec.pts || [], cum = [0], i, splashed = -20;
      for (i = 1; i < pts.length; i++) cum.push(cum[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1], pts[i][2] - pts[i - 1][2]));
      var L = cum[cum.length - 1] || 1;
      function at(d) {
        d = clamp(d, 0, L - 0.01);
        var k = 1;
        while (k < cum.length - 1 && cum[k] < d) k++;
        var a = pts[k - 1], b = pts[k], f = (d - cum[k - 1]) / Math.max(0.01, cum[k] - cum[k - 1]);
        return { p: mix(a, b, f), yaw: Math.atan2(b[0] - a[0], b[2] - a[2]), pitch: Math.atan2(a[1] - b[1], Math.hypot(b[0] - a[0], b[2] - a[2])) };
      }
      return {
        radius: 100000, at: spec.p,
        draw: function (pen, t) {
          var k, q, d;
          for (k = 1; k < pts.length; k++) {
            var a = pts[k - 1], b = pts[k], m = mix(a, b, 0.5);
            if (far(pen, m, 200)) continue;
            var run = Math.hypot(b[0] - a[0], b[2] - a[2]), yaw = Math.atan2(b[0] - a[0], b[2] - a[2]), pitch = Math.atan2(a[1] - b[1], run);
            var f = child(frame([m[0], m[1] + 0.5, m[2]], yaw), [0, 0, 0], pitch, 0, 0);
            pen.part(f, 'box', [0, 0, 0], [6.2, 0.2, Math.hypot(run, a[1] - b[1]) + 0.3], '#4fc0e0', { a: 0.66 });
            for (var j = 0; j < 2; j++) {
              var u = ((t * (1.1 + pitch * 2) + k * 0.37 + j * 0.5) % 1) - 0.5;
              pen.part(f, 'box', [Math.sin(k * 2.7 + j * 2) * 2.1, 0.12, u * run], [0.5, 0.06, 2.2], '#eafcff', { a: 0.8 * (1 - Math.abs(u) * 1.8) });
            }
          }
          for (k = 0; k < 2; k++) {
            var T = 19, v = (t + k * T * 0.5) % T, s = v / 12.4;
            d = L * Math.pow(clamp(s, 0, 1), 1.55);
            q = at(d);
            if (s < 1) {
              if (!far(pen, q.p, 240)) {
                var lf = child(frame([q.p[0], q.p[1] + 1.35, q.p[2]], q.yaw), [0, 0, 0], q.pitch, 0, Math.sin(t * 7) * 0.06);
                pen.part(lf, 'box', [0, 0, 0], [2.5, 2.5, 9.6], '#b5552f', { dec: 'rw_barkz', dw: 1 });
                pen.part(lf, 'box', [0, 0, 4.86], [2.1, 2.1, 0.12], '#efc98a', { dec: 'rw_rings' });
                for (i = 0; i < 6; i++) {
                  var w = (t * 3 + i / 6) % 1, sd = i % 2 ? 1 : -1;
                  pen.part(lf, 'box', [sd * (1.4 + w * 2.4), 0.2 + Math.sin(w * PI) * 2.0, 4.4 - w * 3], [0.5, 0.5, 0.5], '#f2feff', { a: 1 - w });
                }
              }
            } else if (s < 1.16) {
              // and into the pond with it
              var e = pts[pts.length - 1], z = (s - 1) / 0.16;
              if (t - splashed > 4 && ctx.sound) { splashed = t; ctx.sound('rr_rw_splash', e, 1.0); }
              for (i = 0; i < 16; i++) {
                var an = i * 0.393, rr = z * 9;
                pen.part(frame([e[0] + Math.cos(an) * rr, 6.4 + Math.sin(z * PI) * (4 + (i % 4) * 2.2), e[2] - 7 + Math.sin(an) * rr], an), 'box', [0, 0, 0], [0.8, 0.8, 0.8], '#eafcff', { a: 1 - z });
              }
              pen.part(frame([e[0], 6.46, e[2] - 7], 0), 'cyl', [0, 0, 0], [4 + z * 18, 0.04, 4 + z * 18], '#ffffff', { a: 0.5 * (1 - z) });
            }
          }
        }
      };
    });

    // ---- Bigfoot, in his bath.  He hears you coming.
    Rigs.register('rw_bigfoot', function (spec, ctx) {
      var down = 0, last = null;
      return {
        radius: 120,
        draw: function (pen, t) {
          var p = spec.p, n = nearest(ctx, p), dt = last === null ? 0 : clamp(t - last, 0, 0.1), i, u, s;
          last = t;
          down = ease(down, n.d < 31 ? 1 : 0, n.d < 31 ? 5 : 0.8, dt);
          if (far(pen, p, 170)) return;
          for (i = 0; i < 6; i++) {
            u = (t * 0.2 + i / 6) % 1;
            puff(pen, [p[0] + Math.sin(i * 2.1) * 8, p[1] + 0.6 + u * 9, p[2] + Math.cos(i * 1.7) * 8], 2 + u * 5, 0.3 * (1 - u), '#ffffff');
          }
          pen.blocks = true;
          var y = p[1] - down * 9.4, f = frame([p[0] - 3, y, p[2]], PI / 2 + Math.sin(t * 0.4) * 0.3), fur = '#7a4a2c';
          if (down < 0.97) {
            var sway = Math.sin(t * 1.3) * 0.06;
            var b = child(f, [0, 0, 0], sway, 0, 0);
            pen.part(b, 'box', [0, 1.6, 0], [6.4, 5.6, 4.0], fur, { dec: 'rw_fur', dw: 1 });
            var h = child(b, [0, 4.4, 0.4], Math.sin(t * 0.9) * 0.08, Math.sin(t * 0.5) * 0.4, 0);
            pen.part(h, 'box', [0, 1.6, 0], [3.4, 3.6, 3.2], fur, { dec: 'rw_fur', dw: 1 });
            pen.part(h, 'box', [0, 1.3, 1.66], [2.4, 2.0, 0.2], '#c89a72');
            pen.part(h, 'box', [0, 0.8, 1.9], [1.1, 0.7, 0.4], '#a87a52');
            for (s = -1; s <= 1; s += 2) pen.part(h, 'box', [s * 0.62, 1.8, 1.8], [0.4, Math.sin(t * 0.7) > 0.96 ? 0.06 : 0.4, 0.1], '#1a1410');
            // shampoo
            pen.part(h, 'box', [0, 3.6, 0], [3.0, 1.1, 2.8], '#ffffff');
            pen.part(h, 'box', [0.5, 4.4, 0.2], [1.6, 0.9, 1.5], '#eafcff');
            for (s = -1; s <= 1; s += 2) {
              var sc = Math.sin(t * 6 + s) * 0.3, arm = child(b, [s * 3.3, 3.4, 0.2], -2.5 + sc, 0, s * -0.5);
              pen.part(arm, 'box', [0, -1.8, 0], [1.6, 4.4, 1.6], fur, { dec: 'rw_fur', dw: 1 });
              pen.part(arm, 'box', [0, -4.3, 0], [1.5, 1.0, 1.4], '#a87a52');
            }
          } else {
            for (i = 0; i < 5; i++) {
              u = (t * 1.3 + i / 5) % 1;
              pen.part(frame([p[0] - 3 + Math.sin(i * 2.4) * 1.5, p[1] + 0.1 + u * 0.7, p[2] + Math.cos(i * 1.9) * 1.5], i), 'box', [0, 0, 0], [0.7 * (1 - u) + 0.2, 0.5, 0.7 * (1 - u) + 0.2], '#eafcff', { a: 0.9 - u * 0.6 });
            }
          }
          // the feet stay out.  They always stay out.
          for (s = -1; s <= 1; s += 2) {
            var ft = child(frame([p[0] + 7.6, p[1] + 0.6, p[2] + s * 2.1], -PI / 2), [0, 0, 0], -0.5 + Math.sin(t * 1.7 + s) * 0.05, s * 0.12, 0);
            pen.part(ft, 'box', [0, 1.3, 0], [2.2, 3.9, 1.3], '#a87a52');
            pen.part(ft, 'box', [0, 0.6, -0.8], [2.4, 3.0, 0.7], fur);
            for (i = 0; i < 5; i++) {
              var w = Math.sin(t * 3 + i * 0.7 + s) * (down > 0.5 ? 0 : 0.24);
              pen.part(child(ft, [-0.92 + i * 0.46, 3.3, 0], w, 0, 0), 'box', [0, 0.3, 0], [0.4, 0.8 - Math.abs(i - 1) * 0.06, 0.7], '#c89a72');
            }
          }
          // the duck
          var df = frame([p[0] + 2.2 + Math.sin(t * 0.3) * 2.6, p[1] + 0.5 + Math.sin(t * 2) * 0.14, p[2] + 5.4 + Math.cos(t * 0.24) * 1.6], t * 0.3);
          pen.part(df, 'box', [0, 0.6, 0], [1.9, 1.4, 2.5], '#ffd23a');
          pen.part(df, 'box', [0, 1.9, 0.9], [1.3, 1.3, 1.3], '#ffd23a');
          pen.part(df, 'box', [0, 1.7, 1.8], [0.8, 0.34, 0.8], '#ff8a2a');
          pen.part(df, 'box', [0, 1.1, -1.4], [1.0, 0.7, 0.5], '#ffe26a');
          for (s = -1; s <= 1; s += 2) pen.part(df, 'box', [s * 0.66, 2.1, 1.1], [0.06, 0.26, 0.26], '#1a1410');
          pen.blocks = false;
          // his towel
          var lp = spec.line_p, fl = Math.sin(t * 1.6) * 0.16;
          pen.part(child(frame([lp[0] + 1, lp[1], lp[2]], 0), [0, 0, 0], fl, 0, 0), 'box', [0, -2.9, 0], [5.6, 5.8, 0.14], '#ffffff', { dec: 'rw_towel' });
          pen.part(child(frame([lp[0] + 1, lp[1], lp[2] - 0.1], PI), [0, 0, 0], -fl, 0, 0), 'box', [0, -2.9, 0], [5.6, 5.8, 0.06], '#ffffff', { dec: 'rw_towel' });
        }
      };
    });

    // =========================================================== Old Hush
    // ---- the owl on the beam over the crossing: as tall as you are, and
    // its head follows you as far round as an owl's goes
    Rigs.register('rw_owl', function (spec, ctx) {
      var look = 0, last = null, hooted = -30, ruffled = -30;
      return {
        radius: 130, blocks: true,
        event: function (kind) { if (kind === 'shot') ruffled = Rigs.clock(); },
        draw: function (pen, t) {
          var p = spec.p, n = nearest(ctx, p), dt = last === null ? 0 : clamp(t - last, 0, 0.1);
          last = t;
          if (far(pen, p, 170)) return;
          var f = frame(p, spec.yaw || 0), want = n.p && n.d < 70 ? wrap(facing(p, n.p.pos) - (spec.yaw || 0)) : Math.sin(t * 0.2) * 1.6;
          want = clamp(want, -2.4, 2.4);
          look = ease(look, want, 3, dt);
          var fl = clamp(1 - (t - ruffled) / 1.4, 0, 1), b = child(f, [0, 0, 0], 0, 0, Math.sin(t * 0.6) * 0.03);
          pen.part(b, 'box', [0, 3.0, 0], [4.0 + fl * 0.8, 5.4, 3.4], '#8a6a4a', { dec: 'rw_feathers', dw: 1 });
          pen.part(b, 'box', [0, 2.8, 1.5], [3.0, 4.4, 0.7], '#d8c0a0', { dec: 'rw_feathers', dw: 1 });
          for (var s = -1; s <= 1; s += 2) {
            var w = child(b, [s * 2.0, 4.9, -0.2], 0, 0, s * (0.08 + fl * 1.3));
            pen.part(w, 'box', [s * 0.3, -2.2, 0], [0.9, 4.8, 3.0], '#6f5338', { dec: 'rw_feathers', dw: 1 });
            pen.part(b, 'box', [s * 0.9, 0.2, 0.9], [0.9, 0.5, 1.5], '#e8b03a');
          }
          var h = child(b, [0, 5.9, 0.1], n.p && n.d < 40 ? 0.35 : 0.1, look, Math.sin(t * 0.35) > 0.93 ? 0.3 : 0);
          pen.part(h, 'box', [0, 1.1, 0], [3.7, 2.7, 3.0], '#8a6a4a', { dec: 'rw_feathers', dw: 1 });
          var blink = (t * 0.27) % 1 > 0.975;
          for (s = -1; s <= 1; s += 2) {
            pen.part(h, 'box', [s * 0.92, 1.25, 1.5], [1.6, 1.7, 0.2], '#e8d8bc');
            pen.part(h, 'box', [s * 0.92, 1.25, 1.63], [1.06, blink ? 0.12 : 1.06, 0.12], '#ffb61e', { m: 'neon' });
            if (!blink) pen.part(h, 'box', [s * 0.92, 1.25, 1.72], [0.5, 0.66, 0.1], '#14100c');
            pen.part(child(h, [s * 1.4, 2.4, 0.3], 0, 0, s * -0.3), 'box', [0, 0.5, 0], [0.7, 1.3, 0.6], '#6f5338');
          }
          pen.part(h, 'box', [0, 0.7, 1.8], [0.5, 0.9, 0.5], '#3a3028');
          if (t - hooted > 24 && ctx.sound && heard(pen, p, 90)) { hooted = t; ctx.sound('rr_rw_owl', p, 0.8); }
        }
      };
    });

    // ---- the hall's clock: four faces, hung over the crossing
    Rigs.register('rw_clock', function (spec) {
      return {
        radius: 90,
        draw: function (pen, t) {
          if (far(pen, spec.p, 150)) return;
          var sw = Math.sin(t * 0.7) * 0.015, f = child(frame([spec.p[0], spec.p[1] + 16, spec.p[2]], PI / 4), [0, 0, 0], sw, 0, sw * 0.6), m = t / 60;
          for (var c = 0; c < 4; c++) {
            var a = c * PI / 2;
            pen.rod(point(f, [Math.cos(a) * 2, -12.4, Math.sin(a) * 2]), point(f, [Math.cos(a) * 21, 26, Math.sin(a) * 21]), 0.18, '#c8a868');
          }
          var b = child(f, [0, -16, 0], 0, 0, 0);
          pen.part(b, 'box', [0, 0, 0], [6.4, 6.4, 6.4], '#5b3320', { dec: 'rw_grain', dw: 1 });
          pen.part(b, 'box', [0, 3.6, 0], [7.4, 0.8, 7.4], '#d8a83a', { m: 'metal' });
          pen.part(b, 'box', [0, -3.6, 0], [7.4, 0.8, 7.4], '#d8a83a', { m: 'metal' });
          pen.part(b, 'box', [0, 4.7, 0], [3.6, 1.6, 3.6], '#5b3320');
          pen.part(b, 'box', [0, -4.5, 0], [1.6, 1.2, 1.6], '#ffcf7a', { m: 'neon' });
          for (c = 0; c < 4; c++) {
            var g = child(b, [0, 0, 0], 0, c * PI / 2, 0);
            pen.part(g, 'box', [0, 0, 3.24], [5.4, 5.4, 0.1], '#fff8e4', { dec: 'rw_dial' });
            pen.part(child(g, [0, 0, 3.36], 0, 0, -(m / 60) * TAU), 'box', [0, 1.0, 0], [0.24, 2.3, 0.08], '#2c1d14');
            pen.part(child(g, [0, 0, 3.42], 0, 0, -(m / 720) * TAU), 'box', [0, 0.7, 0], [0.34, 1.6, 0.08], '#2c1d14');
            pen.part(child(g, [0, 0, 3.46], 0, 0, -(Math.floor(t) / 60) * TAU), 'box', [0, 1.0, 0], [0.09, 2.4, 0.06], '#c8362a');
          }
        }
      };
    });

    // ---- lanterns on long ropes: ``pts`` [x, y, z, rope length]
    Rigs.register('rw_lanterns', function (spec) {
      var pts = spec.pts || [], cols = ['#ffcf7a', '#ffb45a', '#ffe2a8'];
      return {
        radius: 100000, at: spec.p,
        draw: function (pen, t) {
          for (var i = 0; i < pts.length; i++) {
            var q = pts[i];
            if (far(pen, q, 210)) continue;
            var sw = Math.sin(t * 0.9 + i * 1.7) * 0.03, top = [q[0], q[1] + q[3], q[2]], f = child(frame(top, i), [0, 0, 0], sw, 0, sw * 0.7);
            pen.rod(top, point(f, [0, -q[3] + 1.2, 0]), 0.14, '#8a6a42');
            pen.part(f, 'box', [0, -q[3] + 1.0, 0], [1.9, 0.4, 1.9], '#3a3e44', { m: 'metal' });
            pen.part(f, 'box', [0, -q[3], 0], [1.4, 1.8, 1.4], cols[i % 3], { m: 'neon' });
            pen.part(f, 'box', [0, -q[3] - 1.0, 0], [1.9, 0.3, 1.9], '#3a3e44', { m: 'metal' });
            if (pen.near) for (var m = 0; m < 2; m++) {
              var a = t * (2.4 + m) + i * 2 + m * 3;
              pen.part(f, 'box', [Math.cos(a) * 1.7, -q[3] + Math.sin(a * 1.6) * 0.8, Math.sin(a) * 1.7], [0.22, 0.05, 0.2], '#f4f0e4', { ry: a });
            }
          }
        }
      };
    });

    // ---- who works in the hall: the operator putting trunk calls through,
    // the newspaper seller, the luggage clerk losing a case, the ticket
    // clerk asleep; a porter with a barrow; somebody waiting for a train
    Rigs.register('rw_hall', function (spec) {
      return {
        radius: 70,
        draw: function (pen, t) {
          var p = spec.p, M = body();
          if (!M || far(pen, p, 96)) return;
          function at(x, z, yaw) { return frame([p[0] + x, p[1], p[2] + z], yaw); }
          var ring = Math.max(0, Math.sin(t * 0.8));
          var op = at(49.6, -9.6, -PI / 2), oo = pose(M.idle(t, 1), { hat: 'visor', hatColour: '#2f7a6a', t: t, hold: GEAR.receiver, aimR: [-0.62, 2.5, 0.35], aimL: [0.9, 1.4 + ring * 0.6, -1.4], turn: 0.4 });
          person(pen, op, oo);
          person(pen, at(49.4, 9.6, -PI / 2), pose(M.idle(t, 2), M.wave(t, 1), { hat: 'cap', hatColour: '#c8362a', kit: ['satchel'], t: t, hold: 'bag' }));
          var drop = (t % 7) / 7;
          person(pen, at(-49.6, -9.6, PI / 2), pose(M.idle(t, 3), { hat: 'peaked', t: t, aimL: [0.5, 1.5, 1.5], aimR: [-0.5, 1.5, 1.5], nod: drop > 0.6 ? 0.6 : 0 }));
          var by = drop < 0.6 ? 3.8 : 3.8 - Math.pow((drop - 0.6) * 4, 2) * 2.4;
          if (by > 0.5) pen.part(at(-47.8, -9.4, 0.3), 'box', [0, by, 0], [2.0, 1.4, 1.2], '#8a3a2a');
          person(pen, at(-49.2, 9.4, PI / 2), pose(M.idle(t * 0.5, 4), { hat: 'peaked', t: t, nod: 0.75, lean: 0.34, aimL: [0.6, 1.0, 1.3], aimR: [-0.6, 1.0, 1.3] }));
          for (var z = 0; z < 2; z++) {
            var u = (t * 0.3 + z * 0.5) % 1;
            pen.part(at(-46.5, 9.4, 1.2), 'box', [0, 6 + u * 2.4, 0], [0.5 + u * 0.4, 0.12, 0.08], '#f4f8ff', { a: Math.sin(u * PI), m: 'neon', rz: 0.6 });
          }
          // the porter: to and fro behind the crossing with somebody's trunk
          var w = (t * 0.045) % 2, go = w < 1 ? w : 2 - w, x = -19 + go * 38, pf = at(x, 25.6, w < 1 ? PI / 2 : -PI / 2);
          {
            person(pen, pf, pose(M.walk(go * 38 / 3.8 * TAU, 0.5), { hat: 'peaked', hatColour: '#8a2a22', t: t, aimL: [0.9, 0.6, 1.7], aimR: [-0.9, 0.6, 1.7] }));
            pen.part(pf, 'box', [0, 1.1, 3.4], [2.6, 0.3, 4.2], '#8a5a34');
            pen.part(pf, 'box', [0, 2.2, 3.8], [2.4, 1.8, 2.8], '#2f5f8a');
            pen.part(pf, 'box', [0, 2.2, 3.8], [0.4, 1.9, 2.9], '#d8a83a', { m: 'metal' });
            pen.part(pf, 'cyl', [0, 0.6, 4.8], [1.2, 0.4, 1.2], '#2a2826', { rz: PI / 2, rx: 0 });
          }
          person(pen, at(1.6, 30.9, PI), pose({ sit: 'chair', seat: 1.7, hat: 'bowler', t: t, turn: Math.sin(t * 0.3) * 0.8, aimL: [0.5, 1.4, 1.2], aimR: [-0.5, 1.4, 1.2] }));
          pen.part(child(at(1.6, 30.9, PI), [0, 3.6, 1.5], -0.3, 0, 0), 'box', [0, 0, 0], [2.4, 1.7, 0.08], '#f4f0e4', { dec: 'rw_paper' });
        }
      };
    });

    // ---- Upper Storey: the postmistress and a post owl, the barber, the
    // librarian, the innkeeper; washing between the ropes; people crossing
    Rigs.register('rw_street', function (spec) {
      return {
        radius: 120,
        draw: function (pen, t) {
          var p = spec.p, s = spec.s, M = body();
          if (!M || far(pen, p, 130)) return;
          function at(x, z, yaw) { return frame([p[0] + x, p[1], p[2] + z], yaw); }
          var n = s < 0;
          // somebody crossing the hub from one giant to the other
          var w = (t * 0.03 + (n ? 0 : 0.7)) % 2, go = w < 1 ? w : 2 - w, x = -23 + go * 46;
          person(pen, at(x, 2.4, w < 1 ? PI / 2 : -PI / 2), logger(n ? 3 : 7, t, pose(M.walk(go * 46 / 3.8 * TAU, 0.5), n ? { holdL: 'bag' } : { hold: 'mug' })));
          if (n) {
            person(pen, at(-75.5, -7.9, 0), pose(M.idle(t, 11), { hat: 'peaked', hatColour: '#2f6aa8', kit: ['satchel'], t: t, aimR: [-0.6, 1.6, 1.3] }));
            pen.blocks = true;
            var ob = child(at(-73.0, -5.7, PI / 2), [0, 3.3, 0], 0, 0, Math.sin(t * 2) * 0.05);
            pen.part(ob, 'box', [0, 0.8, 0], [1.1, 1.5, 1.0], '#b08a5a', { dec: 'rw_feathers', dw: 1 });
            pen.part(child(ob, [0, 1.6, 0], 0, Math.sin(t * 0.7) * 1.5, 0), 'box', [0, 0.4, 0], [1.1, 0.9, 0.9], '#c8a070');
            pen.blocks = false;
            // snip: about an inch off the top, all round
            person(pen, at(80.1, -2.6, PI), pose(M.idle(t, 12), { hat: 'visor', kit: ['apron'], t: t, aimR: [-0.3, 2.1 + Math.sin(t * 6) * 0.12, 1.3], aimL: [0.4, 2.0, 1.2] }));
            person(pen, at(80.1, -5.2, PI), { sit: 'chair', seat: 2.1, t: t, nod: 0.1 });
            for (var k = 0; k < 4; k++) { var u = (t * 0.7 + k / 4) % 1; pen.part(at(80.1 + Math.sin(k * 2) * 1.1, -4.6, k), 'box', [0, 6.6 - u * 6.2, 0], [0.16, 0.05, 0.4], '#5a3a20', { ry: t + k }); }
          } else {
            person(pen, at(-80.4, 5.6, PI), pose(M.idle(t, 13), { hat: 'bowler', t: t, aimL: [0.5, 1.5, 1.4], aimR: [-0.5, 1.5, 1.4], nod: 0.35 }));
            pen.part(at(-75.3, -4.4, 0), 'box', [0, 0.75, 0], [1.7, 1.5, 1.7], '#7a4a2a');
            person(pen, at(-75.3, -4.2, 0), { sit: 'chair', seat: 1.5, t: t, aimL: [0.5, 1.2, 1.5], aimR: [-0.5, 1.2, 1.5], nod: 0.5 });
            person(pen, at(83.4, 0.2, -PI / 2), pose(M.idle(t, 14), M.wave(t, -1), { hat: 'sunhat', kit: ['apron'], t: t }));
          }
          // washing, strung from the hub out to the giant
          var cols = ['#c8362a', '#f4f0e4', '#2f6aa8', '#e8b03a', '#f4f0e4', '#3f7a4a', '#d8713a'];
          var A = [p[0] + 9, p[1] + 9.2, p[2] + s * 7.6], B = [p[0] + 29.6, p[1] + 10.4, p[2] + s * 7.0];
          pen.rod(A, B, 0.1, '#e6cf9c');
          for (k = 0; k < 7; k++) {
            var q = mix(A, B, (k + 0.7) / 7.6), fl = Math.sin(t * 2.4 + k * 1.1) * 0.24;
            pen.part(child(frame(q, 0), [0, 0, 0], fl, 0, 0), 'box', [0, k % 3 === 1 ? -1.5 : -1.1, 0], [k % 3 === 1 ? 1.5 : 1.9, k % 3 === 1 ? 3.0 : 2.1, 0.08], cols[k]);
          }
        }
      };
    });

    // ---- the Crow's Rest: a cook at the counter, drinkers, the crow
    Rigs.register('rw_cafe', function (spec, ctx) {
      return {
        radius: 70,
        draw: function (pen, t) {
          var p = spec.p, M = body();
          if (!M || far(pen, p, 120)) return;
          function at(x, z, yaw) { return frame([p[0] + x, p[1], p[2] + z], yaw); }
          person(pen, at(-1.6, -13.2, 0), pose(M.idle(t, 21), { hat: 'chef', kit: ['apron'], t: t, aimR: [-0.4, 1.9 + Math.sin(t * 3) * 0.2, 1.3], aimL: [0.5, 1.6, 1.3] }));
          person(pen, at(-3.8, -8.0, PI), pose({ sit: 'chair', seat: 1.9, hat: 'hardhat', t: t }, M.sip(t, 3, -1), { hold: 'mug' }));
          person(pen, at(3.8, -8.0, PI), pose({ sit: 'chair', seat: 1.9, hat: 'akubra', t: t }, M.talk(t, 5, 1), { turn: 0.6 }));
          person(pen, at(7.0 + 3.6, 10, -PI / 2), pose({ sit: 'chair', seat: 1.7, hat: 'sunhat', t: t }, M.sip(t, 8, -1), { hold: 'mug' }));
          person(pen, at(7.0 - 3.6, 10, PI / 2), pose({ sit: 'chair', seat: 1.7, hat: 'beanie', t: t }, M.talk(t, 9, -1)));
          puff(pen, [p[0] + 5.6, p[1] + 8.6 + (t * 0.6 % 1) * 2, p[2] - 11.2], 0.6 + (t * 0.6 % 1) * 1.6, 0.5 * (1 - (t * 0.6 % 1)), '#ffffff');
          // the crow, on the ridge, keeping an eye on the chips
          pen.blocks = true;
          var n = nearest(ctx, p), c = child(at(0, 0, 0), [Math.sin(t * 0.11) > 0 ? 6 : -6, 15.6, 0], 0, n.p ? facing(p, n.p.pos) : 0, 0);
          pen.part(c, 'box', [0, 0.9, 0], [1.1, 1.1, 2.0], '#17171c');
          pen.part(c, 'box', [0, 1.9 + Math.abs(Math.sin(t * 1.3)) * 0.1, 0.9], [0.8, 0.8, 0.9], '#1c1c22');
          pen.part(c, 'box', [0, 1.8, 1.6], [0.26, 0.26, 0.7], '#3a3a3e');
          pen.part(c, 'box', [0, 0.8, -1.3], [0.8, 0.2, 1.0], '#121216');
          pen.blocks = false;
        }
      };
    });

    // ---- the High Dive.  They look at the water.  They look at the sign.
    Rigs.register('rw_diver', function (spec, ctx) {
      var hit = -30;
      return {
        radius: 130,
        draw: function (pen, t) {
          var p = spec.p, q = spec.q, M = body(), c = t % 23, H = p[1] - q[1];
          if (!M || far(pen, p, 230)) return;
          var edge = [p[0] - 20.7, p[1] + 0.5, p[2]], o, f;
          if (c < 3) {
            o = pose(M.walk(c * 4, 0.5)); f = frame([lerp(p[0] - 2, edge[0], c / 3), edge[1], p[2]], -PI / 2);
          } else if (c < 12.6) {
            // thinking about it
            var k = c - 3;
            o = pose(M.idle(t, 31), { nod: k < 3 ? 0.9 : (k < 5 ? 0 : 0.6), turn: k > 3 && k < 5 ? 1.2 : 0, la: k > 7.4 ? -3.0 : 0, ra: k > 7.4 ? -3.0 : 0, lean: k > 8.6 ? 0.2 : 0 },
                     k > 8.6 ? crouch((k - 8.6) * 0.7) : null);
            f = frame(edge, -PI / 2);
          } else if (c < 15.0) {
            var v = (c - 12.6) / 2.4, y = edge[1] + 7 * v * (1 - v) * 1.4 - (H + 4) * v * v, x = edge[0] - v * 9;
            f = child(frame([x, y + 2.5, p[2]], -PI / 2), [0, 0, 0], v * (PI + TAU), 0, 0);
            f = child(f, [0, -2.5, 0], 0, 0, 0);
            o = { la: -3.0, ra: -3.0, ll: v < 0.7 ? -1.6 : 0, rl: v < 0.7 ? -1.6 : 0, lk: v < 0.7 ? 1.9 : 0, rk: v < 0.7 ? 1.9 : 0 };
          } else if (c < 17.2) {
            var s = (c - 15.0) / 2.2, at = [edge[0] - 9.4, q[1], p[2]];
            if (t - hit > 8 && ctx.sound) { hit = t; ctx.sound('rr_rw_splash', at, 1.0); }
            for (var i = 0; i < 22; i++) {
              var a = i * 0.571, r = s * (3 + i % 5 * 1.6);
              pen.part(frame([at[0] + Math.cos(a) * r, at[1] + Math.sin(s * PI) * (5 + i % 4 * 3), at[2] + Math.sin(a) * r], a), 'box', [0, 0, 0], [0.8, 0.8, 0.8], '#eafcff', { a: 1 - s });
            }
            pen.part(frame([at[0], at[1] + 0.06, at[2]], 0), 'cyl', [0, 0, 0], [3 + s * 20, 0.04, 3 + s * 20], '#ffffff', { a: 0.6 * (1 - s) });
            // two feet and no diver: two feet of water
            var lf = child(frame([at[0], at[1] + 1.4, at[2]], 0.4), [0, 0, 0], PI, 0, 0);
            person(pen, child(lf, [0, -3.2, 0], 0, 0, 0), { ll: Math.sin(t * 16) * 0.5, rl: -Math.sin(t * 16) * 0.5, t: t });
            return;
          } else return;
          person(pen, f, pose(o, { hat: 'headband', hatColour: '#4fc4e8', kit: ['sunnies'], t: t }));
        }
      };
    });

    // ======================================================== the middle
    // ---- the square dance on the Great Stump
    Rigs.register('rw_dance', function (spec, ctx) {
      var played = -10, strings = spec.strings || [];
      return {
        radius: 130,
        draw: function (pen, t) {
          var p = spec.p, M = body(), beat = t * 2.3;
          // lamps from pole to pole
          for (var e = 0; e < strings.length; e++) {
            var A = strings[e], B = strings[[1, 3, 0, 2][e]];
            if (!B || far(pen, A, 220)) continue;
            var prev = A;
            for (var k = 1; k <= 9; k++) {
              var u = k / 9, q = mix(A, B, u);
              q[1] -= Math.sin(u * PI) * 2.6 + Math.sin(t * 1.3 + k + e) * 0.08;
              pen.rod(prev, q, 0.08, '#3a2a1a');
              if (k < 9) pen.part(frame([q[0], q[1] - 0.5, q[2]], 0), 'box', [0, 0, 0], [0.7, 0.9, 0.7], ['#ffcf7a', '#ff8a5a', '#8fe08a', '#8fd0ff'][(k + e) % 4], { m: 'neon' });
              prev = q;
            }
          }
          if (!M || far(pen, p, 190)) return;
          // four couples: in and out, then swing your partner
          var bar = Math.floor(beat / 8) % 3, f8 = (beat / 8) % 1;
          for (var c = 0; c < 4; c++) {
            for (var w = 0; w < 2; w++) {
              var a = c * PI / 2 + (w ? 0.34 : -0.34), r = 8.4, yaw;
              if (bar === 0) { r = 8.4 - Math.sin(f8 * PI) * 4.6; }
              if (bar === 1) { a += f8 * TAU; }
              var x = Math.sin(a) * r, z = Math.cos(a) * r;
              yaw = a + PI + (bar === 1 ? -PI / 2 : 0);
              if (bar === 2) {
                // swing: round one another, arms linked
                var cx = Math.sin(c * PI / 2) * 8.0, cz = Math.cos(c * PI / 2) * 8.0, b = beat * 1.5 + c + w * PI;
                x = cx + Math.cos(b) * 1.7; z = cz + Math.sin(b) * 1.7; yaw = -b;
              }
              var st = Math.sin(beat * PI + w * PI);
              person(pen, frame([p[0] + x, p[1] + Math.abs(st) * 0.3, p[2] + z], yaw),
                     pose({ ll: st * 0.5, rl: -st * 0.5, lk: Math.max(0, st) * 0.7, rk: Math.max(0, -st) * 0.7, t: t, hat: w ? 'sunhat' : 'akubra', hatColour: w ? HATC[c] : '#7a5a3a', kit: [{ k: 'neckerchief', c: HATC[(c + 2) % 6] }] },
                          bar === 2 ? { la: -1.4, lx: 0.7, ra: -2.6, rx: 0.4 } : (bar === 0 && f8 > 0.3 && f8 < 0.7 ? { la: -2.7, ra: -2.7, lx: 0.3, rx: 0.3 } : { la: -0.9 + st * 0.3, ra: -0.9 - st * 0.3, lx: 0.3, rx: 0.3 })));
            }
          }
          // the band: a fiddle, a guitar, a washtub
          var bp = spec.band_p, bow = Math.sin(t * 9);
          var ff = frame([bp[0] - 0.6, bp[1], bp[2]], 0), fr = person(pen, ff, pose(M.idle(t, 41), { hat: 'akubra', t: t, aimL: [1.2, 2.3, 1.2], aimR: [0.2 + bow * 0.5, 2.2, 1.3], tilt: 0.3, turn: 0.5, lk: 0.1, bob: Math.abs(Math.sin(beat * PI)) * 0.1 }));
          if (fr) {
            pen.part(child(fr.trunk, [0.75, 2.3, 0.95], 0, 0.5, 0.1), 'box', [0, 0, 0], [0.9, 0.24, 1.5], '#a8532c');
            pen.part(child(fr.trunk, [0.5 + bow * 0.4, 2.55, 1.3], 0, 0.2, 0), 'box', [0, 0, 0], [3.0, 0.07, 0.07], '#f4ead2');
          }
          person(pen, frame([bp[0] + 4.4, bp[1], bp[2] - 0.4], -0.3), { sit: 'chair', seat: 1.6, play: 'guitar', hat: 'bandana', hatColour: '#c8362a', t: t, seed: 2 });
          var thump = Math.max(0, Math.sin(beat * PI)), wf = frame([bp[0] - 5.2, bp[1], bp[2]], 0.3);
          person(pen, wf, pose(M.idle(t, 43), { hat: 'bowler', t: t, aimL: [0.9, 3.0, 1.0], aimR: [-0.2, 1.4 + thump * 0.5, 1.5] }));
          pen.part(wf, 'cyl', [0.4, 0.8, 2.0], [2.6, 1.6, 2.6], '#8a5a34');
          pen.rod(point(wf, [0.9, 1.6, 2.0]), point(wf, [0.9, 6.6, 1.2]), 0.18, '#d8a45c');
          if (t - played > 3.0 && ctx.sound && heard(pen, p, 90)) { played = t; ctx.sound('rr_rw_fiddle', bp, 0.7); }
        }
      };
    });

    // ---- the smallest redwood in the forest, and its guard
    Rigs.register('rw_sapling', function (spec, ctx) {
      return {
        radius: 60,
        draw: function (pen, t) {
          var p = spec.p, M = body();
          if (!M || far(pen, p, 110)) return;
          var n = nearest(ctx, p), close = n.p && n.d < 9, g = frame([p[0] - 6.6, p[1] - 1.4, p[2] + 1.0], n.p && n.d < 30 ? facing([p[0] - 6.6, 0, p[2] + 1], n.p.pos) : PI / 2 + Math.sin(t * 0.3) * 0.5);
          person(pen, g, pose(M.idle(t, 51), { hat: 'peaked', kit: ['sunnies', 'tie'], t: t, turn: close ? Math.sin(t * 5) * 0.35 : 0 },
                              close ? { ra: -1.5, rx: 0.0, la: 0.1 } : { aimL: [-0.35, 1.5, 0.95], aimR: [0.35, 1.3, 1.05] }));
          for (var k = 0; k < 3; k++) {
            pen.part(frame([p[0], p[1] + 7.5, p[2]], k * 0.5), 'box', [0, 0, 0], [2.0 - k * 0.5, 15, 2.0 - k * 0.5], '#fff2c0', { a: 0.1, m: 'neon' });
          }
          for (k = 0; k < 5; k++) {
            var u = (t * 0.3 + k / 5) % 1, a = k * 1.3 + t * 0.5;
            pen.part(frame([p[0] + Math.cos(a) * 1.1, p[1] - 0.6 + u * 3, p[2] + Math.sin(a) * 1.1], t * 3), 'box', [0, 0, 0], [0.14, 0.14, 0.14], '#fff6c0', { m: 'neon', a: Math.sin(u * PI) });
          }
        }
      };
    });

    // ---- the Wind Organ: each log breathes as it sounds, and somebody has
    // put on a hat and sat down at it as if that did anything
    Rigs.register('rw_organ', function (spec, ctx) {
      var pipes = spec.pipes || [], last = -30;
      return {
        radius: 130,
        draw: function (pen, t) {
          var p = spec.p, M = body();
          if (far(pen, p, 200)) return;
          var c = t % 15, i;
          if (c < 1 && t - last > 9 && ctx.sound && heard(pen, p, 130)) { last = t; ctx.sound('rr_rw_organ', p, 1.0); }
          for (i = 0; i < pipes.length; i++) {
            var at = (i * 4) % 9 * 0.42, on = clamp(1 - Math.abs(c - 1.1 - at) / 1.5, 0, 1), q = pipes[i];
            if (on <= 0) continue;
            pen.part(frame(q, 0), 'box', [0, 0.1, 0], [1.3, 0.3, 1.3], '#ffe2a0', { m: 'neon', a: on });
            for (var k = 0; k < 4; k++) {
              var u = (t * 0.8 + k / 4 + i * 0.13) % 1;
              pen.part(frame([q[0] + Math.sin(u * 6 + i) * u * 2.4, q[1] + u * 11, q[2] + Math.cos(u * 5 + i * 2) * u * 2.4], t * 3 + k), 'box', [0, 0, 0], [0.5, 0.06, 0.3], k % 2 ? '#6fcb52' : '#ffb02e', { a: on * (1 - u) });
            }
          }
          if (!M) return;
          var s = spec.seat_p, f = frame([s[0], s[1], s[2]], -PI / 2), aim = spec.aim_p, o = { sit: 'chair', seat: 0, hat: 'tophat', t: t, lean: 0.12 + Math.sin(t * 1.7) * 0.06, nod: 0.1 + Math.sin(t * 1.7) * 0.12 };
          var T2 = trunkOf(f, o);
          o.aimL = inFrame(T2, [aim[0], aim[1] + Math.max(0, Math.sin(t * 4)) * 0.4, aim[2] + 1.5 + Math.sin(t * 1.3)]);
          o.aimR = inFrame(T2, [aim[0], aim[1] + Math.max(0, -Math.sin(t * 4)) * 0.4, aim[2] - 1.5 + Math.sin(t * 1.1)]);
          person(pen, f, o);
        }
      };
    });

    // ---- the morning coming through the amber window, and where it lands
    Rigs.register('rw_lightfall', function (spec) {
      var cols = ['#ff9a1e', '#ffe45a', '#7fe05a', '#ff7a2a', '#ffc23a'];
      return {
        radius: 130,
        draw: function (pen, t) {
          var p = spec.p, h = spec.h;
          if (far(pen, p, 210)) return;
          for (var i = 0; i < 4; i++) {
            var z = (i - 1.5) * 5.6, a = 0.075 + 0.02 * Math.sin(t * 0.5 + i), x0 = p[0] - 1, x1 = p[0] - spec.reach * (0.55 + 0.1 * i);
            pen.rod([x0, p[1] + h * 0.78, p[2] + z * 0.8], [x1, p[1] + 0.2, p[2] + z * 1.25], 4.6, cols[i], { a: a, m: 'neon' }, 'box');
          }
          for (i = 0; i < 26; i++) {
            var u = Math.floor(i / 4), v = i % 4, sh = Math.sin(t * 0.2) * 0.8;
            pen.part(frame([p[0] - 13 - u * 4.2 + sh, p[1] + 0.03 + (i % 3) * 0.012, p[2] + (v - 1.5) * 4.4 + Math.sin(i * 3.1) * 0.9], 0.03), 'box', [0, 0, 0], [3.6 - h1(i) * 1.4, 0.03, 3.4 - h1(i * 3) * 1.4], cols[(i * 7) % 5],
                     { m: 'neon', a: 0.24 + 0.1 * Math.sin(t * 0.7 + i) });
          }
          for (i = 0; i < 16; i++) {
            var w = (t * 0.05 + h1(i)) % 1;
            pen.part(frame([p[0] - 8 - h1(i * 3) * 34, p[1] + 2 + w * 24, p[2] + (h1(i * 7) - 0.5) * 20 + Math.sin(t * 0.4 + i) * 2], t + i), 'box', [0, 0, 0], [0.16, 0.16, 0.16], '#fff0b0', { m: 'neon', a: 0.8 * Math.sin(w * PI) });
          }
        }
      };
    });

    // ---- the carver, at a bear; and everything he has finished, watching
    Rigs.register('rw_carver', function (spec) {
      return {
        radius: 40,
        draw: function (pen, t) {
          var p = spec.p, M = body();
          if (!M || far(pen, p, 90)) return;
          var hit = Math.max(0, Math.sin(t * 5)), yaw = facing(p, spec.aim_p), f = frame(p, yaw), o = pose(M.idle(t, 61), { hat: 'beret', kit: ['apron'], t: t, hold: GEAR.mallet, holdL: GEAR.chisel, lean: 0.1 });
          o.aimL = inFrame(trunkOf(f, o), [spec.aim_p[0], spec.aim_p[1] + 0.4, spec.aim_p[2]]);
          o.aimR = [-0.1, 1.7 + hit * 0.9, 1.7 - hit * 0.5];
          person(pen, f, o);
          for (var k = 0; k < 4; k++) {
            var u = (t * 1.6 + k / 4) % 1;
            pen.part(frame([spec.aim_p[0] + Math.sin(k * 2.3) * u * 2, spec.aim_p[1] + 0.6 + Math.sin(u * PI) * 1.4 - u * 2, spec.aim_p[2] + Math.cos(k * 1.9) * u * 2], t * 6 + k), 'box', [0, 0, 0], [0.34, 0.06, 0.2], '#efc98a');
          }
        }
      };
    });
    Rigs.register('rw_heads', function (spec, ctx) {
      var heads = (spec.heads || []).map(function (h) { return { kind: h[0], p: h[1], face: h[2] > 0 ? PI / 2 : -PI / 2, a: 0 }; });
      function head(pen, f, kind) {
        var c = '#d98a4a', d = '#b5652c', k = '#3a2214', g = { dec: 'rw_grain', dw: 1 }, s;
        if (kind === 'bear' || kind === 'squirrel') {
          var z = kind === 'bear' ? 1 : 0.7;
          f = child(f, [0, 0, 0], 0, 0, 0, z);
          pen.part(f, 'box', [0, 0, 0], [2.6, 2.4, 2.4], c, g);
          pen.part(f, 'box', [0, -0.4, 1.6], [1.3, 1.1, 1.0], '#efc98a');
          pen.part(f, 'box', [0, -0.1, 2.14], [0.6, 0.4, 0.12], k);
          for (s = -1; s <= 1; s += 2) { pen.part(f, 'box', [s * 0.95, 1.4, 0], [0.7, kind === 'bear' ? 0.7 : 1.4, 0.5], c); pen.part(f, 'box', [s * 0.6, 0.35, 1.24], [0.3, 0.34, 0.1], k); }
        } else if (kind === 'owl') {
          pen.part(f, 'box', [0, 0, 0], [3.2, 2.5, 2.6], c, g);
          for (s = -1; s <= 1; s += 2) {
            pen.part(f, 'box', [s * 0.8, 0.1, 1.36], [1.3, 1.3, 0.14], '#efc98a'); pen.part(f, 'box', [s * 0.8, 0.1, 1.46], [0.5, 0.6, 0.1], k);
            pen.part(f, 'box', [s * 1.2, 1.6, 0], [0.6, 1.0, 0.5], d);
          }
          pen.part(f, 'box', [0, -0.5, 1.6], [0.4, 0.8, 0.4], d);
        } else if (kind === 'elk') {
          pen.part(f, 'box', [0, 0, 0.5], [1.4, 1.5, 2.8], c, g);
          pen.part(f, 'box', [0, -0.2, 1.95], [1.0, 0.8, 0.2], k);
          for (s = -1; s <= 1; s += 2) {
            pen.part(f, 'box', [s * 0.72, 0.3, 0.9], [0.1, 0.34, 0.34], k);
            pen.part(child(f, [s * 0.5, 0.7, -0.4], -0.5, 0, s * -0.5), 'box', [0, 1.6, 0], [0.34, 3.2, 0.34], '#efc98a');
            pen.part(child(f, [s * 1.5, 2.2, -1.0], 0.5, 0, s * -0.9), 'box', [0, 0.9, 0], [0.28, 1.9, 0.28], '#efc98a');
          }
        } else if (kind === 'eagle') {
          pen.part(f, 'box', [0, 0, 0.2], [1.7, 1.7, 2.1], '#efc98a', g);
          pen.part(f, 'box', [0, -0.2, 1.6], [0.6, 0.7, 1.0], '#e8b03a'); pen.part(f, 'box', [0, -0.6, 2.0], [0.5, 0.6, 0.3], '#e8b03a');
          for (s = -1; s <= 1; s += 2) pen.part(f, 'box', [s * 0.87, 0.25, 0.8], [0.1, 0.34, 0.4], k);
        } else {
          pen.part(f, 'box', [0, 0, 0.5], [1.4, 1.7, 2.6], '#e88a6a', g);
          pen.part(f, 'box', [0, -0.7, 1.5], [1.0, 0.24, 1.2], '#c86a4a', { rx: 0.3 });
          for (s = -1; s <= 1; s += 2) pen.part(f, 'box', [s * 0.72, 0.35, 0.9], [0.1, 0.42, 0.42], '#ffffff');
        }
      }
      return {
        radius: 90,
        update: function (dt) {
          // only when nobody is looking
          var v = ctx.viewer ? ctx.viewer() : null;
          heads.forEach(function (h) {
            var n = nearest(ctx, h.p), seen = false;
            if (v && v.dir) {
              var dx = h.p[0] - v.eye[0], dy = h.p[1] - v.eye[1], dz = h.p[2] - v.eye[2], l = Math.hypot(dx, dy, dz) || 1;
              seen = l < 90 && (dx * v.dir[0] + dy * v.dir[1] + dz * v.dir[2]) / l > 0.72;
            }
            if (!n.p || n.d > 60 || seen) return;
            var want = clamp(wrap(facing(h.p, n.p.pos) - h.face), -1.9, 1.9);
            h.a += clamp(want - h.a, -dt * 5, dt * 5);
          });
        },
        draw: function (pen) {
          heads.forEach(function (h) { if (!far(pen, h.p, 150)) head(pen, frame(h.p, h.face + h.a), h.kind); });
        }
      };
    });

    // ---- the Axe Yard: three at the line, throwing
    Rigs.register('rw_axes', function (spec, ctx) {
      var marks = spec.marks || [], stuck = [-10, -10, -10];
      return {
        radius: 80,
        draw: function (pen, t) {
          var p = spec.p, M = body();
          if (!M || far(pen, p, 150)) return;
          marks.forEach(function (m, i) {
            var c = (t + i * 1.9) % 5.6, foot = [p[0] + 1.6, p[1], m[2] + 0.8], f = frame(foot, -PI / 2), wind = clamp(c / 1.1, 0, 1), thr = clamp((c - 1.1) / 0.24, 0, 1);
            var n = Math.floor((t + i * 1.9) / 5.6), hit = [m[0], m[1] + (h1(n * 7 + i) - 0.5) * 3.4, m[2] + (h1(n * 3 + i) - 0.5) * 3.4];
            person(pen, f, logger(i + 2, t, { ra: c < 1.34 ? lerp(lerp(-0.3, -3.6, smooth(wind)), -1.1, thr) : -0.5, la: -0.3, lean: thr > 0 && c < 2.2 ? 0.25 : -0.12 * wind, hold: c < 1.3 ? GEAR.axe : null, twist: c < 1.3 ? 0.2 : 0 }));
            if (c >= 1.3) {
              var u = clamp((c - 1.3) / 0.85, 0, 1), q = [lerp(foot[0] - 1.4, hit[0], u), lerp(p[1] + 5.4, hit[1], u) + Math.sin(u * PI) * 1.8, lerp(foot[2], hit[2], u)];
              var a = child(frame(q, PI / 2), [0, 0, 0], u < 1 ? -u * TAU * 1.5 : 0.2, 0, 0);
              pen.part(a, 'box', [0, -0.9, 0.5], [0.2, 2.8, 0.24], '#d8a45c');
              pen.part(a, 'box', [0, 0.3, 0.1], [0.16, 0.9, 1.0], '#c8ccd2', { m: 'metal' });
              if (u >= 1 && c < 2.6 && t - stuck[i] > 3) { stuck[i] = t; if (ctx.sound && heard(pen, p, 80)) ctx.sound('rr_rw_chop', hit, 0.6); }
            }
          });
        }
      };
    });
    // ---- up a pole, slap the bell, and down faster than is wise
    Rigs.register('rw_climb', function (spec, ctx) {
      var cheered = -20;
      return {
        radius: 120,
        draw: function (pen, t) {
          var p = spec.p, M = body();
          if (!M || far(pen, p, 220)) return;
          for (var s = -1; s <= 1; s += 2) {
            var T = 13, c = (t + (s > 0 ? 0 : 0.35)) % T, n = Math.floor((t + (s > 0 ? 0 : 0.35)) / T), v = 0.9 + h1(n * 5 + s) * 0.18, up = clamp(c / 6.4 * v, 0, 1);
            var h = up < 1 ? spec.h * (up + Math.sin(up * 60) * 0.006) : 0, top = 6.4 / v, drop = clamp((c - top - 0.5) / 1.9, 0, 1);
            if (up >= 1) h = spec.h * (1 - smooth(drop));
            var x = p[0] + s * spec.dx, f = frame([x, p[1] + h, p[2] + 2.0], PI), g = up < 1 ? Math.sin(c * 9 * v) : 0;
            if (drop >= 1) {
              f = frame([x, p[1], p[2] + 3.4], 0);
              person(pen, f, logger(s + 4, t, pose(M.cheer(t, s), {})));
            } else {
              person(pen, f, logger(s + 4, t, { hat: 'hardhat', hatColour: s > 0 ? '#c8362a' : '#2f6aa8', la: -2.1 + g * 0.5, ra: -2.1 - g * 0.5, lx: -0.1, rx: -0.1, ll: -0.9 - g * 0.5, rl: -0.9 + g * 0.5, lk: 1.3, rk: 1.3, lean: 0.14, nod: -0.5 }));
            }
            if (up >= 1 && c - top < 0.4 && t - cheered > 6 && ctx.sound) { cheered = t; ctx.sound('rr_rw_bell', [x, p[1] + spec.h, p[2]], 0.8); if (heard(pen, p, 110)) ctx.sound('rr_rw_cheer', p, 0.7); }
          }
        }
      };
    });
    function twoOnASaw(pen, t, at, along, r, gap, ctx) {
      // a crosscut between two people: one pulls, the other lets them
      var go = Math.sin(t * 5) * 1.3, M = body();
      if (!M) return;
      for (var s = -1; s <= 1; s += 2) {
        var q = along === 'z' ? [at[0], at[1], at[2] + s * gap] : [at[0] + s * gap, at[1], at[2]], f = frame(q, facing(q, at));
        var o = logger(s + 6, t, { lean: 0.22 - s * go * 0.14, ll: 0.3, rl: -0.3, lk: 0.1, rk: 0.3 }), T2 = trunkOf(f, o);
        var hnd = along === 'z' ? [at[0], at[1] + r, at[2] + s * (gap - 2.1) + go] : [at[0] + s * (gap - 2.1) + go, at[1] + r, at[2]];
        o.aimL = inFrame(T2, [hnd[0], hnd[1] + 0.3, hnd[2]]); o.aimR = inFrame(T2, [hnd[0], hnd[1] - 0.1, hnd[2]]);
        person(pen, f, o);
      }
      var c = along === 'z' ? [at[0], at[1] + r, at[2] + go] : [at[0] + go, at[1] + r, at[2]], L = (gap - 2.0) * 2;
      pen.part(frame(c, 0), 'box', [0, 0, 0], along === 'z' ? [0.12, 1.1, L] : [L, 1.1, 0.12], '#d8dde4', { m: 'metal' });
      for (var k = 0; k < 4; k++) {
        var u = (t * 2 + k / 4) % 1;
        pen.part(frame([at[0] + Math.sin(k * 2) * u * 1.6, at[1] + r - 0.6 - u * r, at[2] + Math.cos(k * 3) * u * 1.6], k), 'box', [0, 0, 0], [0.24, 0.24, 0.24], '#f0c88a');
      }
    }
    Rigs.register('rw_sawduo', function (spec, ctx) {
      var went = -10;
      return {
        radius: 60,
        draw: function (pen, t) {
          if (far(pen, spec.p, 130)) return;
          var c = (t * 0.11) % 1;
          twoOnASaw(pen, t, spec.p, 'z', 5.0 - c * 2.6, 5.4, ctx);
          if (t - went > 1.3 && ctx.sound && heard(pen, spec.p, 50)) { went = t; ctx.sound('rr_rw_saw', spec.p, 0.4); }
        }
      };
    });
    // ---- the crowd on the bank
    Rigs.register('rw_crowd', function (spec) {
      var seats = spec.seats || [];
      return {
        radius: 90,
        draw: function (pen, t) {
          var M = body(), near = away(pen, spec.p);
          if (!M || near > 170) return;
          for (var i = 0; i < seats.length; i++) {
            if (near > 90 && i % 2) continue;
            var k = (i * 7) % 5, up = Math.sin(t * 0.9 + i * 0.35) > 0.72;     // (a wave, more or less)
            var o = { sit: 'chair', seat: 0.2, sitK: up ? 0 : 1, hat: HATS[(i * 3) % 5], hatColour: HATC[(i * 5 + 1) % 6], t: t, turn: Math.sin(t * 0.6 + i) * 0.3 };
            person(pen, frame(seats[i], PI), pose(o, up ? M.cheer(t, i) : (k === 0 ? M.clap(t, i) : (k === 1 ? pose(M.sip(t, i, -1), { hold: 'mug' }) : (k === 2 ? { hold: 'flag', holdColour: i % 2 ? '#c8362a' : '#2f6aa8', ra: -2.4 + Math.sin(t * 5 + i) * 0.3 } : {})))));
          }
        }
      };
    });

    // ========================================================= the caverns
    // ---- the heart root: a slow beat, and light going up it with the sap
    Rigs.register('rw_heart', function (spec, ctx) {
      var spokes = spec.spokes || [], beat = -10, T = 3.4;
      return {
        radius: 90,
        draw: function (pen, t) {
          var p = spec.p, r = spec.r, h = spec.h, u = (t / T) % 1, i, k;
          if (far(pen, p, 120)) return;
          if (u < 0.1 && t - beat > 2 && ctx.sound && heard(pen, [p[0], p[1] + 5, p[2]], 78)) { beat = t; ctx.sound('rr_rw_heart', p, 0.9); }
          // up the trunk of it: three rings of light, each fainter
          for (k = 0; k < 3; k++) {
            var v = (u * 1.25 - k * 0.13), a = clamp(1 - Math.abs(v - 0.5) * 1.7, 0, 1) * (1 - k * 0.3);
            if (v < 0 || v > 1 || a <= 0.02) continue;
            var y = p[1] + 2.6 + v * (h - 3);
            for (i = 0; i < 4; i++) {
              var f = child(frame([p[0], y, p[2]], i * PI / 2), [0, 0, r + 0.9], 0, 0, 0);
              pen.part(f, 'box', [0, 0, 0], [r * 1.5, 0.9 + a * 0.8, 0.16], '#8ffcd0', { m: 'neon', a: a });
              for (var s = -1; s <= 1; s += 2) pen.part(f, 'box', [s * r * 0.45, -1.6, 0], [0.34, 3.4, 0.14], '#6ffff0', { m: 'neon', a: a * 0.8 });
            }
          }
          // and in along the roots that feed it
          for (i = 0; i < spokes.length; i++) {
            for (k = 0; k < 3; k++) {
              var w = clamp((u + 0.32 - k * 0.07) % 1, 0, 1), q = mix(spokes[i], [p[0], p[1] + 1.4, p[2]], w), b = Math.sin(w * PI) * (1 - k * 0.3);
              if (pen.near) pen.part(frame([q[0], q[1] + 0.55, q[2]], facing(spokes[i], p)), 'box', [0, 0, 0], [0.7, 0.3, 2.4 - k * 0.6], '#a8ff7a', { m: 'neon', a: b });
            }
          }
          pen.part(frame([p[0], p[1] + 0.08, p[2]], 0), 'cyl', [0, 0, 0], [18 + u * 60, 0.05, 18 + u * 60], '#6ffff0', { m: 'neon', a: 0.14 * (1 - u) });
          for (i = 0; i < 18; i++) {
            var z = (t * 0.07 + h1(i)) % 1, an = h1(i * 3) * TAU + t * 0.1, rr = 8 + h1(i * 7) * 26;
            pen.part(frame([p[0] + Math.cos(an) * rr, p[1] + 1 + z * 11, p[2] + Math.sin(an) * rr * 0.8], 0), 'box', [0, 0, 0], [0.2, 0.2, 0.2], '#d8ffb0', { m: 'neon', a: Math.sin(z * PI) * 0.9 });
          }
        }
      };
    });
    // ---- glow-worms: a thread each, beaded; they go out when you get close
    Rigs.register('rw_worms', function (spec, ctx) {
      var spots = spec.spots || [], lit = spots.map(function () { return 1; }), last = null;
      return {
        radius: 100000, at: spec.p,
        draw: function (pen, t) {
          var dt = last === null ? 0 : clamp(t - last, 0, 0.1), pl = players(ctx), i, k;
          last = t;
          if (!pen.eye || pen.eye[1] > 46) return;
          for (i = 0; i < spots.length; i++) {
            var q = spots[i], d = away(pen, q);
            if (d > 100) continue;
            var shy = 1;
            for (k = 0; k < pl.length; k++) if (Math.hypot(pl[k].pos[0] - q[0], pl[k].pos[2] - q[2]) < 7 && Math.abs(pl[k].pos[1] - q[1]) < 18) shy = 0;
            lit[i] = ease(lit[i], shy, shy ? 0.7 : 6, dt);
            var g = lit[i] * (0.7 + 0.3 * Math.sin(t * 0.8 + i * 1.7)), L = q[3] + 0.6;
            pen.part(frame([q[0], q[1] - 0.1, q[2]], i), 'box', [0, 0, 0], [0.5, 0.24, 0.5], '#6ffff0', { m: 'neon', a: 0.25 + 0.75 * g });
            if (g < 0.06) continue;
            pen.part(frame([q[0] + Math.sin(t * 0.6 + i) * 0.06, q[1] - L / 2, q[2]], 0), 'box', [0, 0, 0], [0.05, L, 0.05], '#bffff4', { m: 'neon', a: 0.5 * g });
            for (k = 1; k < 4; k++) pen.part(frame([q[0] + Math.sin(t * 0.6 + i) * 0.06 * k, q[1] - L * k / 3.2, q[2]], 0), 'box', [0, 0, 0], [0.16, 0.16, 0.16], k % 2 ? '#8ffce8' : '#c8fff0', { m: 'neon', a: g });
          }
        }
      };
    });
    // ---- the night shift: two moles, one shovel
    Rigs.register('rw_moles', function (spec, ctx) {
      return {
        radius: 60, blocks: true,
        draw: function (pen, t) {
          var A = spec.p, B = spec.q;
          if (far(pen, A, 90)) return;
          [A, B].forEach(function (p, i) {
            var n = nearest(ctx, p), c = (t * 0.5 + i * 0.5) % 1, up = n.d < 6 ? 0 : clamp(Math.sin(c * PI) * 1.7, 0, 1), y = p[1] - 1.9 + up * 2.1;
            pen.part(frame([p[0], p[1] + 0.3, p[2]], 0.3), 'box', [0, 0, 0], [3.6, 0.7, 3.2], '#5a3d2c');
            pen.part(frame([p[0], p[1] + 0.68, p[2]], 0.3), 'box', [0, 0, 0], [1.9, 0.1, 1.8], '#1c120c');
            if (up < 0.05) return;
            var f = frame([p[0], y, p[2]], i ? 2.6 : -2.2);
            pen.part(f, 'box', [0, 0.9, 0], [1.4, 2.2, 1.3], '#4a3a3a', { dec: 'rw_fur', dw: 1 });
            pen.part(f, 'box', [0, 1.3, 0.9], [0.6, 0.5, 0.7], '#e89a9a');
            for (var s = -1; s <= 1; s += 2) pen.part(child(f, [s * 0.8, 1.0, 0.3], -0.7 + Math.sin(t * 7 + i) * 0.5, 0, s * 0.3), 'box', [0, -0.3, 0.3], [0.5, 0.3, 0.9], '#e89a9a');
            pen.part(f, 'box', [0, 2.1, 0], [1.5, 0.5, 1.5], '#f2b01e');
            pen.part(f, 'box', [0, 2.2, 0.8], [0.5, 0.4, 0.2], '#fff6c0', { m: 'neon' });
            var l = point(f, [0, 2.2, 0.9]), m = point(f, [0, 0.6, 9]);
            pen.rod(l, m, 1.3, '#fff2b0', { a: 0.12, m: 'neon' }, 'box');
            for (var k = 0; k < 3; k++) { var u = (t * 1.4 + k / 3) % 1; pen.part(frame([p[0] + Math.sin(k * 2.4 + i) * u * 2.4, p[1] + 0.6 + Math.sin(u * PI) * 2.4, p[2] + Math.cos(k * 2) * u * 2.4], k), 'box', [0, 0, 0], [0.4, 0.4, 0.4], '#6a4832'); }
          });
        }
      };
    });

    // =========================================================== the canyon
    // ---- the falls: sheets of water going over, the white at the foot,
    // spray, and the rainbow that lives in it until noon
    Rigs.register('rw_falls', function (spec) {
      var W = spec.w, H = spec.p[1] - spec.foot;
      return {
        radius: 260,
        draw: function (pen, t) {
          var p = spec.p, i, k, u;
          if (far(pen, p, 420)) return;
          for (i = 0; i < 6; i++) {
            var x = p[0] + (i - 2.5) * W / 6, w = W / 6 + 0.5, z = p[2] + (i % 2 ? 0.5 : 0);
            pen.part(frame([x, p[1] - H / 2, z + 0.9], 0), 'box', [0, 0, 0], [w, H, 0.5], i % 2 ? '#8fdcf0' : '#a8e8f6', { a: 0.6, rx: 0.03 });
            for (k = 0; k < 5; k++) {
              u = (t * (0.62 + (i % 3) * 0.08) + k / 5 + i * 0.37) % 1;
              pen.part(frame([x + Math.sin(i * 2.3 + k) * w * 0.3, p[1] - u * u * H, z + 1.3], 0), 'box', [0, 0, 0], [w * (0.3 + 0.2 * (k % 3)), 3.2 + u * 5, 0.24], '#ffffff', { a: 0.7 });
            }
          }
          pen.part(frame([p[0], p[1] - 0.2, p[2] - 0.5], 0), 'box', [0, 0, 0], [W, 0.9, 3.4], '#c8f2fa', { a: 0.8 });
          for (i = 0; i < 12; i++) {
            u = (t * 0.8 + i / 12) % 1;
            var a = i * 2.4;
            puff(pen, [p[0] + Math.sin(a) * W * 0.5, spec.foot + 0.6 + u * 4, p[2] + 2.4 + u * 5 + Math.cos(a)], 2 + u * 5, 0.5 * (1 - u), '#ffffff');
          }
          pen.part(frame([p[0], spec.foot + 0.16, p[2] + 4.5], 0), 'cyl', [0, 0, 0], [W + 5 + Math.sin(t * 2), 0.06, 11], '#ffffff', { a: 0.5 });
          // the rainbow, from the pool up over the trestle and down
          var bands = ['#ff5a4a', '#ffa03a', '#ffe44a', '#6fe06a', '#5ab4ff', '#a07aff'], d = away(pen, p), al = clamp((d - 20) / 40, 0, 1) * 0.3;
          if (al > 0.02) for (k = 0; k < 6; k++) {
            var R = 46 - k * 1.7;
            for (i = 0; i < 16; i++) {
              var b = (i + 0.5) / 16 * PI;
              pen.part(frame([p[0] - 2 + Math.cos(b) * R, spec.foot - 2 + Math.sin(b) * R, p[2] + 26], 0), 'box', [0, 0, 0], [R * PI / 16 + 0.5, 1.75, 0.12], bands[k], { rz: b + PI / 2, a: al, m: 'neon' });
            }
          }
        }
      };
    });
    Rigs.register('rw_spill', function (spec) {
      return {
        radius: 60,
        draw: function (pen, t) {
          var p = spec.p;
          if (far(pen, p, 150)) return;
          pen.part(frame([p[0], p[1] - spec.h / 2, p[2]], 0), 'box', [0, 0, 0], [spec.w, spec.h, 0.5], '#a8e8f6', { a: 0.7 });
          for (var k = 0; k < 5; k++) {
            var u = (t * 1.3 + k / 5) % 1;
            pen.part(frame([p[0] + (h1(k) - 0.5) * spec.w * 0.8, p[1] - u * spec.h, p[2] + 0.3], 0), 'box', [0, 0, 0], [0.7, 0.8, 0.14], '#ffffff', { a: 0.8 });
            pen.part(frame([p[0] + (h1(k * 3) - 0.5) * spec.w * 1.3, p[1] - spec.h + 0.2 + Math.sin(u * PI) * 0.9, p[2] + 0.6 + u * 1.5], k), 'box', [0, 0, 0], [0.34, 0.34, 0.34], '#ffffff', { a: 1 - u });
          }
        }
      };
    });
    // ---- elk, down by the creek
    Rigs.register('rw_elk', function (spec, ctx) {
      if (!global.Fauna || !global.Fauna.Herd) return NONE;
      var p = spec.p, herd = global.Fauna.Herd(spec, ctx, { kinds: ['deer'], n: 7, y: p[1], area: [p[0] - 7.5, p[0] + 7.5, p[2] - 30, p[2] + 30], margin: 2.5, spread: 15 });
      herd.blocks = true;
      return herd;
    });
    // ---- bears at the pool: one fishing, one who has eaten, one learning
    Rigs.register('rw_bears', function (spec, ctx) {
      var splash = -20;
      function salmon(pen, q, yaw, roll) {
        var f = child(frame(q, yaw), [0, 0, 0], roll, 0, 0);
        pen.part(f, 'box', [0, 0, 0], [0.5, 1.0, 2.5], '#e87a5a'); pen.part(f, 'box', [0, -0.3, 0], [0.46, 0.5, 2.3], '#f4d8c8');
        pen.part(f, 'box', [0, 0, 1.4], [0.4, 0.8, 0.5], '#6a8a6a'); pen.part(f, 'box', [0, 0.1, -1.6], [0.16, 1.3, 0.7], '#c85a42');
      }
      return {
        radius: 90, blocks: true,
        draw: function (pen, t) {
          var p = spec.p, n = nearest(ctx, p), T = 6.5, c = (t % T) / T;
          if (far(pen, p, 190)) return;
          var g = n.p && n.d < 46, look = g ? clamp(wrap(facing(p, n.p.pos) - 2.5), -1.1, 1.1) : 0, sw = c > 0.42 && c < 0.56 ? Math.sin((c - 0.42) / 0.14 * PI) : 0;
          bear(pen, frame([p[0] + 11, p[1] - 0.9, p[2] + 2], PI + 0.25), { k: 1.12, sit: 0.24, paw: sw, head: [0.34 - (g ? 0.2 : 0), g ? clamp(wrap(facing([p[0] + 11, 0, p[2] + 2], n.p.pos) - PI - 0.25), -1.1, 1.1) : 0] });
          bear(pen, frame([p[0] - 8.5, p[1] + 0.1, p[2] + 5], 1.9), { k: 1.0, sit: 1, c: '#5a3820', head: [Math.sin(t * 0.5) * 0.1, Math.sin(t * 0.3) * 0.4] });
          pen.part(frame([p[0] - 6.4, p[1] + 2.0, p[2] + 4.4], 0), 'box', [0, 0, 0], [0.3, 0.3, 1.6], '#f4f0e4');
          var bt = t * 1.9, bx = Math.sin(t * 0.55) * 3.4;
          bear(pen, frame([p[0] - 3.4 + bx, p[1] + 0.1, p[2] + 10.5], Math.cos(t * 0.55) > 0 ? PI / 2 : -PI / 2), { k: 0.55, walk: bt * 2.4, c: '#7a4e2c', head: [0.1, 0] });
          // salmon going up; now and then one goes up a bear
          for (var i = 0; i < 3; i++) {
            var u = ((t * 0.34 + i * 0.37) % 1) * 2.2;
            if (u > 1) continue;
            var x = p[0] + 2 + i * 4.6, z = p[2] - 7 - u * 6;
            salmon(pen, [x, p[1] - 0.6 + Math.sin(u * PI) * (6 + i), z], PI, -1.1 + u * 2.2);
            if (u < 0.06 && t - splash > 2 && ctx.sound && heard(pen, p, 50)) { splash = t; ctx.sound('rr_rw_splash', [x, p[1], z], 0.3); }
          }
          if (sw > 0) for (i = 0; i < 6; i++) pen.part(frame([p[0] + 9.4 + Math.sin(i) * 2, p[1] + sw * 2.4 + h1(i), p[2] - 2.6 - sw * i * 0.3], i), 'box', [0, 0, 0], [0.4, 0.4, 0.4], '#eafcff', { a: sw });
        }
      };
    });
    // ---- Number Seven: still warm, somehow; somebody has moved in
    Rigs.register('rw_seven', function (spec, ctx) {
      var peek = 0, last = null;
      return {
        radius: 60,
        draw: function (pen, t) {
          var p = spec.p, n = nearest(ctx, p), dt = last === null ? 0 : clamp(t - last, 0, 0.1), i, u;
          last = t;
          if (far(pen, p, 110)) return;
          for (i = 0; i < 4; i++) { u = (t * 0.26 + i / 4) % 1; puff(pen, [p[0] - 9.6 + Math.sin(u * 5 + i), p[1] + 11.6 + u * 2.4, p[2] + u * 2], 0.8 + u * 2.4, 0.4 * (1 - u), '#f4f4f0'); }
          var on = Math.sin(t * 7) > -0.7 || Math.sin(t * 1.3) > 0;
          if (on) pen.rod([p[0] - 12.6, p[1] + 6.4, p[2]], [p[0] - 21, p[1] + 3.4, p[2]], 2.6, '#fff3c4', { a: 0.13, m: 'neon' }, 'box');
          peek = ease(peek, n.d < 8 ? 0 : 1, 3, dt);
          pen.blocks = true;
          var f = frame([p[0] + 7.4, p[1] + 2.4 + peek * 2.2, p[2] + 1.6], Math.sin(t * 0.5) * 0.7);
          pen.part(f, 'box', [0, 0.6, 0], [1.6, 1.8, 1.4], '#7a7a80', { dec: 'rw_fur', dw: 1 });
          pen.part(f, 'box', [0, 2.0, 0.2], [1.7, 1.3, 1.4], '#8a8a90');
          pen.part(f, 'box', [0, 2.1, 0.92], [1.6, 0.44, 0.1], '#1e1e22');
          pen.part(f, 'box', [0, 1.75, 1.1], [0.6, 0.5, 0.6], '#d8d8dc');
          pen.part(f, 'box', [0, 1.9, 1.42], [0.24, 0.2, 0.1], '#1a1410');
          for (var s = -1; s <= 1; s += 2) { pen.part(f, 'box', [s * 0.4, 2.14, 1.0], [0.2, 0.2, 0.06], '#ffffff'); pen.part(f, 'box', [s * 0.6, 2.8, 0.1], [0.4, 0.5, 0.3], '#5a5a60'); }
          pen.part(f, 'box', [0, 2.75, 0.2], [1.5, 0.5, 1.5], '#2f4f8a'); pen.part(f, 'box', [0, 2.58, 1.0], [1.5, 0.12, 0.7], '#1e2e52');
          pen.blocks = false;
        }
      };
    });
    // ---- Beaver Works, at work
    Rigs.register('rw_beavers', function (spec, ctx) {
      return {
        radius: 80, blocks: true,
        draw: function (pen, t) {
          var p = spec.p, n = nearest(ctx, p), i;
          if (far(pen, p, 170)) return;
          for (i = 0; i < 3; i++) {
            // along the top of the dam with a stick each, and back for another
            var w = (t * 0.06 + i * 0.67) % 2, go = w < 1 ? w : 2 - w, x = -17 + go * 13 + (i === 1 ? 21 : 0), yaw = w < 1 ? PI / 2 : -PI / 2, f = frame([p[0] + x, spec.dam + 0.2, p[2] + 3.0], yaw);
            var h = beaver(pen, child(f, [0, Math.abs(Math.sin(t * 7 + i)) * 0.14, 0], 0, 0, 0), { k: 1.25, hat: ['#f2b01e', '#ffffff', '#f2b01e'][i], nod: -0.1, work: Math.sin(t * 7 + i) * 0.4 });
            if (w < 1) pen.part(h, 'box', [0, -0.3, 1.5], [4.6, 0.4, 0.4], '#b98a56', { rz: 0.1 });
          }
          // the foreman, with a plan, explaining it to anybody who comes
          var q = [p[0] + 9.5, p[1] + 0.1, p[2] + 15.5], fy = n.p && n.d < 40 ? facing(q, n.p.pos) : -2.4, hf = beaver(pen, frame(q, fy), { k: 1.5, up: 1, hat: '#ffffff', nod: Math.sin(t * 3) * 0.12, turn: Math.sin(t * 0.8) * 0.3, slap: Math.sin(t * 1.1) > 0.9 ? 1 : 0 });
          void hf;
          pen.part(child(frame(q, fy), [0, 2.9, 2.5], -0.5, 0, 0), 'box', [0, 0, 0], [2.6, 1.9, 0.12], '#2f5f8a', { dec: 'rw_dam' });
          // and one having his lunch
          beaver(pen, frame([p[0] - 9, p[1] + 0.1, p[2] + 14], 0.8), { k: 1.2, up: 0.8, hat: '#f2b01e', nod: Math.sin(t * 9) * 0.1, work: Math.sin(t * 9) * 0.2 });
          pen.part(frame([p[0] - 7.8, p[1] + 2.2, p[2] + 15.2], 0.8), 'box', [0, 0, 0], [3.0 - (t * 0.1 % 1) * 1.6, 0.4, 0.4], '#d8a45c');
        }
      };
    });

    // ========================================================== the Landing
    // ---- the skyline: a log as long as a house going over on a wire
    Rigs.register('rw_skyline', function (spec, ctx) {
      var tooted = -40;
      return {
        radius: 100000, at: spec.p,
        draw: function (pen, t) {
          var A = spec.q, B = spec.p, T = 26, c = (t % T) / T, L = 30;
          // out empty, back loaded
          var u = c < 0.3 ? 1 - smooth(c / 0.3) : (c < 0.4 ? 0 : (c < 0.86 ? smooth((c - 0.4) / 0.46) : 1)), load = c > 0.36 && c < 0.9;
          function on(k) { var q = mix(A, B, k); q[1] -= Math.sin(k * PI) * 5; return q; }
          var q = on(u), prev = A;
          for (var k = 1; k <= 10; k++) { var w = on(k / 10); pen.rod(prev, w, 0.3, '#3a3e44'); prev = w; }
          if (far(pen, q, 420)) return;
          pen.part(frame(q, facing(A, B)), 'box', [0, -0.6, 0], [1.4, 1.6, 4.4], '#c8362a', { m: 'metal' });
          var sw = Math.sin(t * 1.1) * 0.12, drop = spec.drop + (load ? 0 : -8), f = child(frame(q, facing(A, B) + (load ? Math.sin(t * 0.4) * 0.5 : 0)), [0, -1.4, 0], sw, 0, sw * 0.5);
          for (var s = -1; s <= 1; s += 2) pen.rod(point(f, [0, 0, s * 1.4]), point(f, [0, -drop + 1.6, s * (load ? L * 0.3 : 1.4)]), 0.2, '#3a3e44');
          if (load) {
            pen.part(f, 'box', [0, -drop, 0], [4.6, 4.6, L], '#b5552f', { dec: 'rw_barkz', dw: 1 });
            pen.part(f, 'box', [0, -drop, L / 2 + 0.06], [4.0, 4.0, 0.14], '#efc98a', { dec: 'rw_rings' });
            pen.part(f, 'box', [0, -drop, -L / 2 - 0.06], [4.0, 4.0, 0.14], '#efc98a', { dec: 'rw_rings', ry: PI });
            for (k = 0; k < 5; k++) { var v = (t * 0.7 + k / 5) % 1; pen.part(frame([q[0] + Math.sin(k * 2) * 6, q[1] - drop - 3 - v * 20, q[2] + Math.cos(k * 3) * 6], t + k), 'box', [0, 0, 0], [0.5, 0.1, 0.8], '#8a4a26', { a: 1 - v }); }
            if (c > 0.4 && c < 0.44 && t - tooted > 14 && ctx.sound) { tooted = t; ctx.sound('rr_rw_donkey', B, 0.6); }
          } else pen.part(f, 'box', [0, -drop + 1, 0], [1.2, 1.0, 1.2], '#d8a83a', { m: 'metal' });
        }
      };
    });
    // ---- the high climber, two hundred feet up, for the view and the look of it
    Rigs.register('rw_topper', function (spec) {
      return {
        radius: 200,
        draw: function (pen, t) {
          var M = body(), c = (t * 0.09) % 1;
          if (!M || far(pen, spec.p, 330)) return;
          var f = frame(spec.p, t * 0.25);
          if (c > 0.55 && c < 0.85) {
            // upside down, because he can
            var hs = child(f, [0, 2.0, 0], PI, 0, 0);
            person(pen, child(hs, [0, -4.0, 0], 0, 0, 0), logger(9, t, { la: -3.0, ra: -3.0, lx: 0.2, rx: 0.2, ll: Math.sin(t * 2) * 0.5, rl: -Math.sin(t * 2) * 0.5 }));
          } else {
            var j = Math.sin(t * 6);
            person(pen, f, logger(9, t, pose(M.wave(t, -1), { ll: j * 0.5, rl: -j * 0.5, lk: Math.max(0, j), rk: Math.max(0, -j), hat: 'hardhat' })));
          }
        }
      };
    });
    // ---- the donkey engine: drum, rods, steam, and somebody at the levers
    Rigs.register('rw_donkey', function (spec, ctx) {
      return {
        radius: 130,
        draw: function (pen, t) {
          var p = spec.p, q = spec.q, s = spec.stack_p, M = body(), c = (t % 26) / 26, run = c < 0.34 || (c > 0.4 && c < 0.88), spin = run ? t * 3.4 : 0, i;
          for (i = 0; i < 5; i++) {
            var u = (t * (run ? 0.5 : 0.2) + i / 5) % 1;
            puff(pen, [s[0] + u * 5, s[1] + u * 13, s[2] + Math.sin(u * 6 + i)], 1.2 + u * 4, (run ? 0.6 : 0.3) * (1 - u), run ? '#c8c4c0' : '#f0eeea');
          }
          if (far(pen, p, 200)) return;
          var d = child(frame(p, 0), [0, 0, 0], 0, 0, -spin);
          pen.part(frame(p, 0), 'cyl', [0, 0, 0], [3.0, 5.4, 3.0], '#8c8a86', { rx: PI / 2, m: 'metal' });
          for (var k = -1; k <= 1; k += 2) { pen.part(d, 'box', [0, 0, k * 2.8], [4.4, 0.8, 0.5], '#c8362a'); pen.part(d, 'box', [0, 0, k * 2.8], [0.8, 4.4, 0.5], '#c8362a'); }
          pen.rod([p[0], p[1] + 1.4, p[2]], q, 0.26, '#3a3e44');
          var rod = Math.sin(spin) * 1.1;
          pen.rod([p[0] + 1.6 + rod, p[1] + 0.4, p[2] + 3.4], [p[0] + 5.6, p[1] + 0.2, p[2] + 3.4], 0.5, '#c8ccd2', { m: 'metal' });
          if (!M) return;
          var f = frame([p[0] - 4.4, p[1] - 5.2, p[2] + 6.4], 2.6);
          person(pen, f, logger(1, t, { ra: run ? -1.5 : -0.9, la: -1.2 + Math.sin(t * 2) * 0.1, hat: 'cap', hatColour: '#3a3e44', turn: Math.sin(t * 0.4) * 0.5, kit: ['neckerchief'] }));
          pen.rod([p[0] - 3.4, p[1] - 5.2, p[2] + 4.9], [p[0] - 3.6, p[1] - 1.4, p[2] + (run ? 4.4 : 5.4)], 0.24, '#d8a45c');
        }
      };
    });
    // ---- Bert
    Rigs.register('rw_bert', function (spec, ctx) {
      var told = -40;
      return {
        radius: 60,
        draw: function (pen, t) {
          var p = spec.p, M = body(), n = nearest(ctx, p), T = spec.tree_p;
          if (!M || far(pen, p, 120)) return;
          var nt = nearest(ctx, T), cross = nt.d < 8.5, rock = Math.sin(t * (cross ? 5 : 1.5)) * (cross ? 0.07 : 0.15), yaw = -PI / 2;
          var f = child(frame(p, yaw), [0, 0, 0], rock, 0, 0);
          pen.part(f, 'box', [0, 1.9, -0.1], [2.4, 0.3, 2.3], '#8a5a34'); pen.part(f, 'box', [0, 3.7, -1.2], [2.4, 3.8, 0.3], '#a9713c', { rx: -0.12, dec: 'rw_planks' });
          for (var s = -1; s <= 1; s += 2) {
            pen.part(f, 'box', [s * 1.1, 0.16, -0.1], [0.3, 0.3, 4.4], '#8a5a34'); pen.part(f, 'box', [s * 1.1, 1.0, 0.8], [0.26, 1.7, 0.26], '#8a5a34'); pen.part(f, 'box', [s * 1.1, 1.0, -1.1], [0.26, 1.7, 0.26], '#8a5a34');
            pen.part(f, 'box', [s * 1.2, 3.0, 0], [0.3, 0.24, 2.3], '#8a5a34');
          }
          var who = cross ? nt.p : n.p, turn = who && (cross || n.d < 45) ? clamp(wrap(facing(p, who.pos) - yaw), -1.5, 1.5) : Math.sin(t * 0.25) * 0.6;
          person(pen, f, pose({ sit: 'chair', seat: 2.05, hat: 'akubra', hatColour: '#5a4a3a', kit: ['neckerchief'], t: t, turn: turn, hold: cross ? null : 'mug' },
                              cross ? { ra: -2.4 + Math.sin(t * 11) * 0.35, rx: 0.2, nod: 0.1 } : M.sip(t, 7, -1)));
          if (cross && t - told > 5 && ctx.sound) { told = t; ctx.sound('rr_rw_quack', p, 0.7); }
          if (cross) for (var k = 0; k < 3; k++) pen.part(frame([p[0], p[1] + 7.4 + k * 0.1, p[2] + (k - 1) * 1.1], 0), 'box', [0, 0, 0], [0.24, 1.2 + Math.sin(t * 9 + k) * 0.3, 0.24], '#ff4a3a', { m: 'neon', rx: (k - 1) * 0.4 });
        }
      };
    });
    // ---- the lookout, waving; the flag; the weathervane, which is a duck
    Rigs.register('rw_lookout', function (spec, ctx) {
      return {
        radius: 220,
        draw: function (pen, t) {
          var p = spec.p, M = body(), m = spec.mast_p, n = nearest(ctx, p), i;
          if (far(pen, p, 380)) return;
          for (i = 0; i < 6; i++) {
            pen.part(child(frame([m[0], m[1] - 1.6, m[2]], 0.6), [0, 0, 0], 0, Math.sin(t * 3 - i * 0.6) * 0.1 * i, 0), 'box', [0, Math.sin(t * 4 - i * 0.7) * 0.1 * i, 0.7 + i * 1.15], [0.1, 3.0, 1.2], i < 2 ? '#3f7a4a' : (i % 2 ? '#f4f0e4' : '#3f7a4a'));
          }
          var v = frame([m[0], m[1] + 0.6, m[2]], Math.sin(t * 0.3) * 0.7 + 0.6);
          pen.blocks = true;
          pen.part(v, 'box', [0, 0.5, 0], [0.24, 0.9, 1.9], '#d8a83a', { m: 'metal' }); pen.part(v, 'box', [0, 1.2, 0.9], [0.24, 0.8, 0.6], '#d8a83a', { m: 'metal' }); pen.part(v, 'box', [0, 1.1, 1.4], [0.2, 0.2, 0.6], '#d8a83a', { m: 'metal' });
          pen.blocks = false;
          if (!M || far(pen, p, 260)) return;
          var hi = n.p && n.d < 130, yaw = hi ? facing(p, n.p.pos) : -PI / 2 + Math.sin(t * 0.2) * 0.9;
          person(pen, frame(p, yaw), pose(M.idle(t, 71), { hat: 'akubra', hatColour: '#3f7a4a', kit: ['neckerchief'], t: t }, hi ? M.wave(t, -1) : { aimR: [-0.1, 2.55, 1.2], aimL: [0.3, 2.5, 1.6], hold: GEAR.spyglass }));
        }
      };
    });

    // ================================================== light, air, small lives
    // ---- shafts of sun down through the crowns, dust turning in them
    Rigs.register('rw_beams', function (spec) {
      var pts = spec.pts || [], D = spec.dir || [0.5, 0.8, 0.33], l = Math.hypot(D[0], D[1], D[2]);
      D = [D[0] / l, D[1] / l, D[2] / l];
      return {
        radius: 100000, at: spec.p,
        draw: function (pen, t) {
          for (var i = 0; i < pts.length; i++) {
            var q = pts[i], w = q[3] || 9, d = away(pen, q);
            if (d > 340) continue;
            var a = (0.06 + 0.022 * Math.sin(t * 0.23 + i * 1.9)) * clamp(1.15 - d / 380, 0.2, 1), L = q[4] || 120, top = [q[0] + D[0] * L, q[1] + D[1] * L, q[2] + D[2] * L], foot = [q[0] - D[0] * 3, q[1] - D[1] * 3, q[2] - D[2] * 3];
            pen.rod(foot, top, w, '#ffeeb0', { a: a, m: 'neon' }, 'box');
            pen.rod(foot, top, w * 0.52, '#fff4c8', { a: a, m: 'neon' }, 'box');
            if (d > 90) continue;
            for (var k = 0; k < 9; k++) {
              var u = (t * 0.02 + h1(i * 9 + k)) % 1, s = 4 + u * 34, b = h1(i * 5 + k * 3) * TAU + t * 0.15, r = w * 0.36 * h1(k * 7 + i);
              pen.part(frame([q[0] + D[0] * s + Math.cos(b) * r, q[1] + D[1] * s + Math.sin(b * 0.7) * 0.6, q[2] + D[2] * s + Math.sin(b) * r], b), 'box', [0, 0, 0], [0.17, 0.17, 0.17], '#fff8d8', { m: 'neon', a: 0.9 * Math.sin(u * PI) });
            }
          }
        }
      };
    });
    // ---- last year's needles, still coming down, round whoever is looking
    Rigs.register('rw_needles', function (spec) {
      return {
        radius: 100000, at: spec.p,
        draw: function (pen, t) {
          var e = pen.eye;
          if (!e) return;
          for (var i = 0; i < 34; i++) {
            var cx = ((h1(i) * 90 + t * (0.5 + h1(i * 3)) - e[0]) % 90 + 90) % 90 - 45, cz = ((h1(i * 5) * 90 + t * 0.3 - e[2]) % 90 + 90) % 90 - 45, v = 2.2 + h1(i * 7) * 1.6;
            var y = ((h1(i * 11) * 40 - t * v - e[1]) % 40 + 40) % 40 - 16, sp = t * (1 + h1(i * 13) * 2) + i;
            pen.part(frame([e[0] + cx + Math.sin(sp) * 0.8, e[1] + y, e[2] + cz + Math.cos(sp * 0.8) * 0.8], sp), 'box', [0, 0, 0], i % 4 ? [0.07, 0.05, 0.62] : [0.34, 0.05, 0.3], ['#c87a3a', '#8a9a3a', '#b5622e', '#e0a552'][i % 4], { rx: sp * 0.7 });
          }
        }
      };
    });
    // ---- mist: ``pts`` [x, y, z, size], drifting where it is damp
    Rigs.register('rw_mist', function (spec) {
      var pts = spec.pts || [];
      return {
        radius: 100000, at: spec.p,
        draw: function (pen, t) {
          for (var i = 0; i < pts.length; i++) {
            var q = pts[i], d = away(pen, q);
            if (d > 380) continue;
            var x = q[0] + Math.sin(t * 0.05 + i * 1.3) * q[3] * 0.5, z = q[2] + Math.cos(t * 0.04 + i * 2.1) * q[3] * 0.3, a = (0.1 + 0.04 * Math.sin(t * 0.2 + i)) * clamp(d / 24, 0.15, 1);
            for (var k = 0; k < 2; k++) pen.part(frame([x + k * 5, q[1] + k * 1.3, z - k * 4], i * 0.7 + k), 'sph', [0, 0, 0], [q[3] * (1.5 - k * 0.4), 2.6, q[3]], '#eef8f6', { a: a });
          }
        }
      };
    });
    // ---- squirrels, round and round and up the trunks: ``pts`` [x, y, z, radius]
    Rigs.register('rw_squirrels', function (spec, ctx) {
      var pts = spec.pts || [];
      return {
        radius: 100000, at: spec.p, blocks: true,
        draw: function (pen, t) {
          for (var i = 0; i < pts.length; i++) {
            var q = pts[i];
            if (far(pen, q, 110)) continue;
            for (var k = 0; k < 2; k++) {
              var c = (t * 0.07 + i * 0.37) % 1, u = c < 0.7 ? c / 0.7 : 1 - (c - 0.7) / 0.3, dash = Math.floor(u * 14) / 14 + smooth((u * 14) % 1 * 1.7) / 14, h = dash * 30 - k * 2.2;
              if (h < 0) continue;
              var a = dash * 9 + i * 2 - k * 0.24, r = q[3] + 0.9;
              squirrel(pen, child(frame([q[0] + Math.cos(a) * r, q[1] + 1 + h, q[2] + Math.sin(a) * r], -a + PI / 2), [0, 0, 0], c < 0.7 ? -1.25 : 1.25, 0, 0), { k: 1.25, c: k ? '#c8642e' : '#a84e26', flick: Math.sin(t * 9 + k) });
            }
          }
        }
      };
    });
    // ---- woodpeckers: ``pts`` [x, y, z, yaw] on the bark
    Rigs.register('rw_pecker', function (spec, ctx) {
      var pts = spec.pts || [], tap = -10;
      return {
        radius: 100000, at: spec.p, blocks: true,
        draw: function (pen, t) {
          for (var i = 0; i < pts.length; i++) {
            var q = pts[i];
            if (far(pen, q, 130)) continue;
            var c = (t + i * 1.7) % 4.4, on = c < 0.9, f = child(frame(q, q[3]), [0, 0, 0], 0, 0, 0, 1.5), hd = child(f, [0, 1.1, -0.5], on ? Math.sin(t * 60) * 0.3 : -0.2, on ? 0 : Math.sin(t * 2 + i) * 0.8, 0);
            pen.part(f, 'box', [0, 0, -0.5], [0.8, 1.9, 0.8], '#1e1e22'); pen.part(f, 'box', [0, 0.1, -0.06], [0.6, 1.5, 0.2], '#f4f0e4'); pen.part(f, 'box', [0, -1.2, -0.2], [0.5, 0.9, 0.3], '#17171a');
            pen.part(hd, 'box', [0, 0.3, 0], [0.7, 0.7, 0.8], '#1e1e22'); pen.part(hd, 'box', [0, 0.8, -0.2], [0.36, 0.6, 0.9], '#e8322a'); pen.part(hd, 'box', [0, 0.3, 0.7], [0.16, 0.16, 0.8], '#c8b890');
            pen.part(hd, 'box', [0, 0.14, 0.1], [0.74, 0.16, 0.7], '#f4f0e4');
            if (on && t - tap > 3 && ctx.sound && heard(pen, q, 100)) { tap = t; ctx.sound('rr_rw_peck', q, 0.7); }
          }
        }
      };
    });
    Rigs.register('rw_birds', function (spec, ctx) {
      if (!global.Fauna || !global.Fauna.Flock) return NONE;
      var f = global.Fauna.Flock(spec, ctx, { kind: spec.bird || 'crow', mode: spec.mode || 'soar', n: spec.n || 5, r: spec.r || 40, alt: spec.alt || 20, water: spec.water, area: spec.area });
      f.blocks = true;
      return f;
    });
    // ---- the banana slug, crossing at the sign that says so
    Rigs.register('rw_slug', function (spec) {
      return {
        radius: 30, blocks: true,
        draw: function (pen, t) {
          var p = spec.p;
          if (far(pen, p, 70)) return;
          var u = ((t * 0.011) % 1) * 2 - 1, s = Math.sin(t * 1.6) * 0.12, f = frame([p[0] + u * 3.4, p[1], p[2]], PI / 2);
          for (var i = 0; i < 5; i++) pen.part(f, 'box', [0, 0.34 + Math.sin(t * 1.6 - i) * 0.04, 0.9 - i * 0.56 + s * (1 - i / 5)], [0.62 - Math.abs(i - 1.6) * 0.09, 0.6 - Math.abs(i - 1.6) * 0.1, 0.6], i === 2 ? '#b8a81e' : '#ffd81e');
          for (var k = -1; k <= 1; k += 2) { pen.part(child(f, [k * 0.18, 0.6, 1.1 + s], 0.5, 0, k * -0.2), 'box', [0, 0.3, 0], [0.08, 0.6, 0.08], '#e8c81e'); pen.part(child(f, [k * 0.18, 0.6, 1.1 + s], 0.5, 0, k * -0.2), 'box', [0, 0.64, 0], [0.14, 0.14, 0.14], '#3a3010'); }
          for (i = 0; i < 6; i++) pen.part(f, 'box', [0, 0.03, -2 - i * 0.8], [0.5, 0.03, 0.7], '#eafcff', { a: 0.34 - i * 0.05 });
        }
      };
    });
    Rigs.register('rw_butterflies', function (spec) {
      var pts = spec.pts || [], cols = ['#ff8a2a', '#ffd23a', '#7ab8ff', '#ffffff', '#ff6fae'];
      return {
        radius: 100000, at: spec.p, blocks: true,
        draw: function (pen, t) {
          for (var i = 0; i < pts.length; i++) {
            if (far(pen, pts[i], 80)) continue;
            for (var k = 0; k < 3; k++) {
              var a = t * 0.5 + i * 2 + k * 2.1, q = [pts[i][0] + Math.sin(a) * 4 + Math.sin(a * 2.3) * 1.6, pts[i][1] + 2.4 + Math.sin(a * 3.1) * 1.1, pts[i][2] + Math.cos(a * 0.8) * 4], f = frame(q, a * 1.3), w = Math.sin(t * 15 + k) * 0.9;
              for (var s = -1; s <= 1; s += 2) pen.part(child(f, [0, 0, 0], 0, 0, s * w), 'box', [s * 0.36, 0, 0], [0.66, 0.04, 0.6], cols[(i + k) % 5]);
              pen.part(f, 'box', [0, 0, 0], [0.1, 0.1, 0.6], '#2a2018');
            }
          }
        }
      };
    });
  }

  // ==== arrival and picture ====
  var Intro = global.AreaIntro;
  if (Intro) {
    var K = Intro.kit;
    Intro.register('rr_redwood', {
      name: 'Redwood Giants',
      tagline: 'Saw through the marked tree and drop it across THEIR line.',
      accent: '#3fbf7a',
      cues: [[0.3, 'rr_rw_creak', 0.7], [1.6, 'rr_rw_crack', 0.8], [3.0, 'rr_rw_thud', 0.9], [4.6, 'rr_rw_saw', 0.5]],
      shakes: [[3.0, 4, 0.4]],
      tagY: 470, tagAt: 4.8,
      setup: function (r) {
        var d = { trunks: [] };
        for (var i = 0; i < 16; i++) d.trunks.push({ x: r() * 1700 - 50, w: 40 + r() * 90, far: r() });
        d.trunks.sort(function (a, b) { return b.far - a.far; });
        return d;
      },
      draw: function (ctx, t, d) {
        var sky = ctx.createLinearGradient(0, 0, 0, 900);
        sky.addColorStop(0, '#f6e6b0'); sky.addColorStop(1, '#7fb8a0');
        ctx.fillStyle = sky; ctx.fillRect(0, 0, 1600, 900);
        d.trunks.forEach(function (k) {
          ctx.fillStyle = K.rgba(k.far > 0.5 ? '#8a7a6a' : '#8f4427', 0.9 - k.far * 0.5);
          ctx.fillRect(k.x + (1 - k.far) * (t - 3) * 14, 0, k.w * (1.5 - k.far), 900);
        });
        ctx.fillStyle = '#3f6a34'; ctx.fillRect(0, 760, 1600, 140);
      },
      title: function (ctx, t, d, run) {
        var k = K.seg(t, 3.4, 4.0);
        if (k <= 0) return;
        ctx.save(); ctx.translate(800, 300); ctx.globalAlpha = k;
        var name = (run.info.name || 'Redwood Giants').toUpperCase(), size = K.fitSize(ctx, name, 'bold #px ' + K.HEAVY, 110, 1200, 0.06);
        ctx.font = 'bold ' + size + 'px ' + K.HEAVY; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.lineWidth = 14; ctx.strokeStyle = '#3a1a0c'; ctx.strokeText(name, 0, 0);
        ctx.fillStyle = '#ffe2a0'; ctx.fillText(name, 0, 0);
        ctx.restore();
      }
    });
  }
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    Thumbs.registerWorld('rr_redwood', {
      sky: { top: '#8fc4c0', horizon: '#f6e2ae', sun: [0.46, 0.74, 0.3], clouds: 0.2 },
      camera: [[-4, 9, 40], [2, 14, -10], 62],
      build: function (parts, k) {
        k.box([0, -0.5, 0], [240, 1, 220], '#4f7a3a', { st: 1 });
        // the giant, and the line through the foot of it
        for (var s = -1; s <= 1; s += 2) k.box([s * 12, 30, -14], [14, 62, 24], '#a8532c');
        k.box([0, 38, -14], [12, 46, 24], '#8f4427');
        k.box([0, 0.2, 0], [6, 0.4, 120], '#8a7a5a');
        for (s = -1; s <= 1; s += 2) k.box([s * 0.9, 0.6, 0], [0.3, 0.4, 120], '#c8ccd2', { m: 'metal' });
        for (var i = 0; i < 10; i++) k.box([(i % 2 ? 1 : -1) * (34 + i * 7), 34, -30 - i * 9], [12, 70, 12], i % 3 ? '#8f4427' : '#b5622e');
        k.player(-8, 18, 0.4, { anim: 'idle', time: 0.3 });
        k.player(8, 14, -0.6, { anim: 'run', time: 0.5 });
      }
    });
  }
})(window);
