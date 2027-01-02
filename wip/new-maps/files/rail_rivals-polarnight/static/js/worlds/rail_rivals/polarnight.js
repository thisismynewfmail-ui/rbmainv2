/* Rail Rivals -- Polar Night Line (app/game/maps/events/rail_rivals/polarnight.py).

   One script for the line, loaded with the game after the world's own and
   on the world page for its picture:

   * its sounds: the ice booming and cracking, the winch, the huskies, the
     bear, the seals, the icebreaker's horn, the sculptor's saw, the organ
     of ice, the fox fires;
   * its painted surfaces: the northern lights, the stars, the moon and its
     halo, lit windows, notices, the light of a lamp on snow;
   * its twist as the Game View draws it (RailTwists.thinice, for the plugin
     in rail_rivals.js): the cracks running out from under a cart, the ice
     opening, the cart down in the slush and the crew winching it out, the
     planks, everybody who went in dripping icicles, the load meter;
   * its moving scenery (rigs): two skies' worth of aurora and the fox whose
     tail strikes it, diamond dust and snow on the wind, dog teams, the
     herders' reindeer, a bear and her cubs, seals and narwhals under the
     ice, an icebreaker on the horizon, a snowplough in the mountains, the
     sculptor at work, the bathers, the beach that is waiting for March and
     its tin sun;
   * its arrival scene and its world-page picture. */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2;

  function clamp(v, a, b) { return v < a ? a : (v > b ? b : v); }
  function smooth(k) { k = clamp(k, 0, 1); return k * k * (3 - 2 * k); }
  function lerp(a, b, k) { return a + (b - a) * k; }
  function h1(n) { var s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); }
  function flat(a, b) { return Math.hypot(a[0] - b[0], a[2] - b[2]); }
  function mod(a, n) { return ((a % n) + n) % n; }
  function seeded(n) {
    var x = (n * 2654435761) % 4294967296;
    return function () { x = (x * 1664525 + 1013904223) % 4294967296; return x / 4294967296; };
  }

  // ============================================================= sounds
  var GA = global.GameAudio;
  if (GA && GA.register) {
    // the ice: a boom going away under your feet, then the crack
    GA.register('rr_pn_boom', function (v) {
      this.tone({ type: 'sine', freq: 78, freqEnd: 30, dur: 1.5, gain: 0.3 * v });
      this.noise({ filter: 'lowpass', freq: 240, freqEnd: 60, dur: 1.4, gain: 0.2 * v });
      this.later(180, function () { this.tone({ type: 'triangle', freq: 900, freqEnd: 120, dur: 0.5, gain: 0.05 * v }); });
    });
    GA.register('rr_pn_crack', function (v) {
      this.noise({ filter: 'bandpass', freq: 3400, freqEnd: 700, dur: 0.12, gain: 0.3 * v });
      this.tone({ type: 'triangle', freq: 2200, freqEnd: 260, dur: 0.26, gain: 0.12 * v });
      this.later(110, function () { this.noise({ filter: 'bandpass', freq: 2300, freqEnd: 500, dur: 0.1, gain: 0.2 * v }); });
      this.later(200, function () { this.tone({ type: 'triangle', freq: 1500, freqEnd: 180, dur: 0.34, gain: 0.08 * v }); });
    });
    GA.register('rr_pn_break', function (v) {
      this.noise({ freq: 3000, freqEnd: 140, dur: 0.7, gain: 0.42 * v });
      this.tone({ type: 'sine', freq: 130, freqEnd: 34, dur: 0.8, gain: 0.3 * v });
      this.later(160, function () { this.noise({ filter: 'lowpass', freq: 1300, freqEnd: 220, dur: 1.3, gain: 0.3 * v }); });
      [300, 470, 700].forEach(function (ms, i) { this.later(ms, function () { this.tone({ type: 'sine', freq: 320 + i * 130, freqEnd: 700 + i * 160, dur: 0.14, gain: 0.07 * v }); }); }, this);
    });
    GA.register('rr_pn_splash', function (v) { this.noise({ filter: 'lowpass', freq: 1500, freqEnd: 260, dur: 0.7, gain: 0.22 * v }); });
    GA.register('rr_pn_winch', function (v) { for (var i = 0; i < 4; i++) this.later(i * 90, function () { this.tone({ type: 'square', freq: 210, freqEnd: 150, dur: 0.05, gain: 0.07 * v }); this.noise({ filter: 'bandpass', freq: 1800, dur: 0.03, gain: 0.08 * v }); }); });
    GA.register('rr_pn_out', function (v) { this.noise({ filter: 'lowpass', freq: 900, freqEnd: 300, dur: 0.6, gain: 0.2 * v }); [392, 523, 659].forEach(function (f, i) { this.later(120 + i * 90, function () { this.tone({ type: 'triangle', freq: f, dur: 0.3, gain: 0.1 * v }); }); }, this); });
    GA.register('rr_pn_planks', function (v) { [0, 110, 200, 330].forEach(function (ms, i) { this.later(ms, function () { this.tone({ type: 'triangle', freq: 260 - i * 26, freqEnd: 110, dur: 0.1, gain: 0.2 * v }); this.noise({ filter: 'bandpass', freq: 700, dur: 0.05, gain: 0.14 * v }); }); }, this); });
    // the animals
    GA.register('rr_pn_howl', function (v) {
      [0, 700, 1300, 2300].forEach(function (ms, i) {
        this.later(ms, function () { var f = [392, 466, 349, 523][i]; this.tone({ type: 'sine', freq: f * 0.7, freqEnd: f * 1.3, dur: 0.6, gain: 0.05 * v }); this.later(560, function () { this.tone({ type: 'sine', freq: f * 1.3, freqEnd: f, dur: 1.5, gain: 0.05 * v }); }); });
      }, this);
    });
    GA.register('rr_pn_bark', function (v) { [0, 170, 460, 610].forEach(function (ms, i) { this.later(ms, function () { this.tone({ type: 'sawtooth', freq: 520 + (i % 2) * 90, freqEnd: 260, dur: 0.09, gain: 0.07 * v }); this.noise({ filter: 'bandpass', freq: 900, dur: 0.07, gain: 0.08 * v }); }); }, this); });
    GA.register('rr_pn_bear', function (v) { this.tone({ type: 'sawtooth', freq: 120, freqEnd: 62, dur: 1.2, gain: 0.2 * v }); this.noise({ filter: 'bandpass', freq: 420, freqEnd: 180, dur: 1.2, gain: 0.24 * v }); });
    GA.register('rr_pn_seal', function (v) { [0, 260].forEach(function (ms) { this.later(ms, function () { this.tone({ type: 'sawtooth', freq: 300, freqEnd: 190, dur: 0.18, gain: 0.05 * v }); this.tone({ type: 'sine', freq: 610, freqEnd: 380, dur: 0.16, gain: 0.04 * v }); }); }, this); });
    GA.register('rr_pn_noot', function (v) { this.tone({ type: 'square', freq: 330, freqEnd: 392, dur: 0.16, gain: 0.07 * v }); this.later(220, function () { this.tone({ type: 'square', freq: 392, freqEnd: 330, dur: 0.22, gain: 0.07 * v }); }); });
    // the fox fires: a shimmer going over, high up
    GA.register('rr_pn_fox', function (v) { for (var i = 0; i < 16; i++) this.later(i * 120, function (n) { return function () { this.tone({ type: 'sine', freq: 1200 + 240 * Math.sin(n * 1.7) + n * 70, dur: 0.6, gain: 0.02 * v }); }; }(i)); this.noise({ filter: 'highpass', freq: 5200, dur: 2.2, gain: 0.012 * v }); });
    // the works
    GA.register('rr_pn_horn', function (v) { this.tone({ type: 'sawtooth', freq: 98, dur: 1.8, gain: 0.09 * v }); this.tone({ type: 'sawtooth', freq: 147, dur: 1.8, gain: 0.06 * v }); });
    GA.register('rr_pn_whistle', function (v) { [0, 520].forEach(function (ms, i) { this.later(ms, function () { this.tone({ type: 'square', freq: 740, freqEnd: 720, dur: i ? 0.9 : 0.34, gain: 0.035 * v }); this.tone({ type: 'square', freq: 880, freqEnd: 860, dur: i ? 0.9 : 0.34, gain: 0.025 * v }); }); }, this); });
    GA.register('rr_pn_saw', function (v) { this.tone({ type: 'sawtooth', freq: 92, freqEnd: 128, dur: 1.5, gain: 0.05 * v }); this.noise({ filter: 'bandpass', freq: 2600, freqEnd: 3400, dur: 1.5, gain: 0.05 * v }); });
    GA.register('rr_pn_stone', function (v) { this.tone({ type: 'sine', freq: 620, freqEnd: 240, dur: 0.16, gain: 0.2 * v }); this.noise({ filter: 'lowpass', freq: 500, dur: 0.12, gain: 0.2 * v }); });
    GA.register('rr_pn_creak', function (v) { this.tone({ type: 'sawtooth', freq: 260, freqEnd: 190, dur: 0.24, gain: 0.03 * v }); });
    GA.register('rr_pn_cheer', function (v) { this.noise({ filter: 'bandpass', freq: 1000, dur: 1.7, gain: 0.12 * v }); this.noise({ filter: 'bandpass', freq: 1900, freqEnd: 1500, dur: 1.2, gain: 0.06 * v }); });
    GA.register('rr_pn_whee', function (v) { this.tone({ type: 'sine', freq: 620, freqEnd: 1250, dur: 0.5, gain: 0.05 * v }); this.later(420, function () { this.tone({ type: 'sine', freq: 1250, freqEnd: 760, dur: 0.6, gain: 0.05 * v }); }); });
    GA.register('rr_pn_fridge', function (v) { this.tone({ type: 'triangle', freq: 190, freqEnd: 90, dur: 0.12, gain: 0.2 * v }); this.tone({ type: 'sawtooth', freq: 60, dur: 1.4, gain: 0.03 * v }); });
    // the organ of ice, eight notes of it
    [262, 294, 330, 349, 392, 440, 494, 523].forEach(function (f, i) {
      GA.register('rr_pn_note' + i, function (v) { this.tone({ type: 'sine', freq: f, dur: 1.1, gain: 0.1 * v }); this.tone({ type: 'sine', freq: f * 2, dur: 0.8, gain: 0.04 * v }); this.tone({ type: 'triangle', freq: f * 3, dur: 0.4, gain: 0.014 * v }); });
    });
  }

  // ===================================================== painted surfaces
  var T = global.Textures;
  if (T && T.registerPainter) {
    var S = T.CELL || 128;
    /* A length of the northern lights.  Every tile is as bright as its
       neighbour at its two edges, so they join without a seam however they
       are dealt; in between it swells to ``lift`` -- a fold of the curtain.
       ``end`` -1 or 1 fades it out at that side.  Rays stand on a bright
       hem and thin out into the colours above it. */
    var aurora = function (name, seed, lift, cols, end) {
      T.registerPainter(name, function (c) {
        c.clearRect(0, 0, S, S);
        var rnd = seeded(seed), p1 = rnd() * TAU, p2 = rnd() * TAU, p3 = rnd() * TAU;
        for (var x = 0; x < S; x++) {
          var u = x / (S - 1), w = Math.pow(Math.sin(Math.PI * clamp(u, 0.0001, 0.9999)), 0.7);
          var fold = 0.42 + (lift - 0.42) * w * w;
          var ray = Math.sin(u * 21 + p1) * 0.4 + Math.sin(u * 47 + p2) * 0.35 + Math.sin(u * 83 + p3) * 0.25;
          var a = fold * (1 - 0.34 * w * (0.5 - 0.5 * ray));
          if (end) a *= smooth(end > 0 ? 1 - u : u);
          var tall = 0.8 + 0.2 * (0.5 + 0.5 * ray) * w;
          var g = c.createLinearGradient(0, S, 0, S * (1 - tall));
          g.addColorStop(0, 'rgba(' + cols[0] + ',0)');
          g.addColorStop(0.045, 'rgba(' + cols[0] + ',' + (0.5 * a).toFixed(3) + ')');
          g.addColorStop(0.1, 'rgba(' + cols[1] + ',' + (0.92 * a).toFixed(3) + ')');
          g.addColorStop(0.2, 'rgba(' + cols[1] + ',' + (0.72 * a).toFixed(3) + ')');
          g.addColorStop(0.42, 'rgba(' + cols[2] + ',' + (0.42 * a).toFixed(3) + ')');
          g.addColorStop(0.7, 'rgba(' + cols[3] + ',' + (0.2 * a).toFixed(3) + ')');
          g.addColorStop(1, 'rgba(' + cols[3] + ',0)');
          c.fillStyle = g;
          c.fillRect(x, 0, 1.02, S);
        }
      });
    };
    var GREENS = ['255,130,200', '110,255,170', '50,230,170', '140,100,255'];
    var ROSES = ['120,255,190', '90,250,190', '210,110,240', '255,90,170'];
    aurora('pn_au0', 3, 0.36, GREENS, 0);
    aurora('pn_au1', 11, 0.7, GREENS, 0);
    aurora('pn_au2', 29, 1.0, GREENS, 0);
    aurora('pn_auL', 17, 0.5, GREENS, -1);
    aurora('pn_auR', 23, 0.5, GREENS, 1);
    aurora('pn_ar0', 41, 0.4, ROSES, 0);
    aurora('pn_ar1', 53, 0.8, ROSES, 0);
    aurora('pn_ar2', 67, 1.0, ROSES, 0);
    aurora('pn_arL', 71, 0.5, ROSES, -1);
    aurora('pn_arR', 79, 0.5, ROSES, 1);
    /* Patches of the night sky: pin-sharp stars, a few with a cross of
       light on them. */
    for (var sk = 0; sk < 4; sk++) {
      (function (k) {
        T.registerPainter('pn_stars' + k, function (c) {
          c.clearRect(0, 0, S, S);
          var rnd = seeded(97 + k * 31);
          for (var i = 0; i < 26; i++) {
            var x = 8 + rnd() * (S - 16), y = 8 + rnd() * (S - 16), big = rnd(), tint = rnd();
            var col = tint > 0.82 ? '255,222,180' : (tint > 0.5 ? '186,212,255' : '255,255,255');
            var r = big > 0.93 ? 1.5 : (big > 0.6 ? 1.0 : 0.7);
            c.fillStyle = 'rgba(' + col + ',' + (big > 0.6 ? 1 : 0.7) + ')';
            c.beginPath(); c.arc(x, y, r, 0, TAU); c.fill();
            if (big > 0.93) {
              c.strokeStyle = 'rgba(' + col + ',0.5)'; c.lineWidth = 0.7;
              c.beginPath(); c.moveTo(x - 5, y); c.lineTo(x + 5, y); c.moveTo(x, y - 5); c.lineTo(x, y + 5); c.stroke();
            }
          }
        });
      })(sk);
    }
    /* A length of the Milky Way: dust and faint light, gone at the edges. */
    for (var mk = 0; mk < 2; mk++) {
      (function (k) {
        T.registerPainter('pn_milky' + k, function (c) {
          c.clearRect(0, 0, S, S);
          var rnd = seeded(211 + k * 17), i, x, y;
          var g = c.createRadialGradient(64, 64, 4, 64, 64, 63);
          g.addColorStop(0, 'rgba(190,200,255,0.16)'); g.addColorStop(0.5, 'rgba(170,190,255,0.08)'); g.addColorStop(1, 'rgba(170,190,255,0)');
          c.fillStyle = g; c.fillRect(0, 0, S, S);
          for (i = 0; i < 260; i++) {
            x = rnd() * S; y = S / 2 + (rnd() + rnd() + rnd() - 1.5) * S * 0.5;
            var fade = Math.min(1, Math.min(x, S - x, y, S - y) / 16);
            if (fade <= 0) continue;
            c.fillStyle = 'rgba(' + (rnd() > 0.7 ? '255,226,200' : '222,232,255') + ',' + ((0.2 + rnd() * 0.6) * fade).toFixed(2) + ')';
            var r = rnd() > 0.92 ? 1.4 : 0.9;
            c.fillRect(x, y, r, r);
          }
        });
      })(mk);
    }
    T.registerPainter('pn_moon', function (c) {
      c.clearRect(0, 0, S, S);
      var g = c.createRadialGradient(64, 64, 24, 64, 64, 62);
      g.addColorStop(0, 'rgba(200,220,255,0.5)');
      g.addColorStop(0.35, 'rgba(170,200,255,0.18)');
      g.addColorStop(1, 'rgba(160,190,255,0)');
      c.fillStyle = g; c.fillRect(0, 0, S, S);
      c.fillStyle = '#f6f7ff'; c.beginPath(); c.arc(64, 64, 28, 0, TAU); c.fill();
      c.save(); c.beginPath(); c.arc(64, 64, 28, 0, TAU); c.clip();
      [[54, 54, 9], [72, 60, 7], [60, 74, 8], [78, 76, 5], [48, 70, 4], [70, 46, 4]].forEach(function (m) {
        c.fillStyle = 'rgba(176,190,226,0.6)'; c.beginPath(); c.arc(m[0], m[1], m[2], 0, TAU); c.fill();
        c.fillStyle = 'rgba(255,255,255,0.4)'; c.beginPath(); c.arc(m[0] - 1.5, m[1] - 1.5, m[2] * 0.6, 0, TAU); c.fill();
      });
      c.restore();
    });
    /* The ring round the moon, and the two mock moons on it. */
    T.registerPainter('pn_halo', function (c) {
      c.clearRect(0, 0, S, S);
      [[56, 5, '190,215,255', 0.3], [54, 2.4, '255,255,255', 0.26], [52.4, 1.4, '255,190,160', 0.22]].forEach(function (r) {
        c.strokeStyle = 'rgba(' + r[2] + ',' + r[3] + ')'; c.lineWidth = r[1];
        c.beginPath(); c.arc(64, 64, r[0], 0, TAU); c.stroke();
      });
      [-1, 1].forEach(function (s) {
        var x = 64 + s * 54, g = c.createRadialGradient(x, 64, 0, x, 64, 9);
        g.addColorStop(0, 'rgba(255,255,255,0.95)'); g.addColorStop(0.35, 'rgba(255,220,170,0.6)');
        g.addColorStop(1, 'rgba(180,210,255,0)');
        c.fillStyle = g; c.fillRect(x - 9, 55, 18, 18);
      });
    });
    /* What light does to snow: a soft round of it. */
    var pool = function (name, inner, outer, a) {
      T.registerPainter(name, function (c) {
        c.clearRect(0, 0, S, S);
        var g = c.createRadialGradient(64, 64, 2, 64, 64, 62);
        g.addColorStop(0, 'rgba(' + inner + ',' + a + ')');
        g.addColorStop(0.35, 'rgba(' + inner + ',' + (a * 0.6).toFixed(3) + ')');
        g.addColorStop(0.7, 'rgba(' + outer + ',' + (a * 0.2).toFixed(3) + ')');
        g.addColorStop(1, 'rgba(' + outer + ',0)');
        c.fillStyle = g; c.fillRect(0, 0, S, S);
      });
    };
    pool('pn_pool_warm', '255,158,78', '240,100,60', 0.6);
    pool('pn_pool_ice', '120,230,255', '60,160,255', 0.5);
    pool('pn_pool_green', '90,255,180', '40,220,170', 0.42);
    pool('pn_pool_rose', '255,140,210', '170,90,255', 0.42);
    /* Lit windows: a white frame, and somebody at home. */
    for (var wk = 0; wk < 4; wk++) {
      (function (k) {
        T.registerPainter('pn_win' + k, function (c) {
          c.fillStyle = '#c9ccd8'; c.fillRect(0, 0, S, S);
          var g = c.createLinearGradient(0, 8, 0, 120);
          g.addColorStop(0, '#d9a24e'); g.addColorStop(1, '#c97c34');
          c.fillStyle = g; c.fillRect(9, 9, 110, 110);
          if (k === 0) {                                   // a star in the window, a cat on the sill
            c.fillStyle = '#d23a2a';
            c.beginPath();
            for (var i = 0; i < 10; i++) {
              var a = -Math.PI / 2 + i * Math.PI / 5, r = i % 2 ? 9 : 22;
              c[i ? 'lineTo' : 'moveTo'](64 + Math.cos(a) * r, 40 + Math.sin(a) * r);
            }
            c.fill();
            c.fillStyle = '#2a1c22'; c.fillRect(74, 88, 24, 31); c.fillRect(82, 72, 18, 18);
            c.beginPath(); c.moveTo(82, 74); c.lineTo(85, 64); c.lineTo(90, 73); c.moveTo(92, 73); c.lineTo(97, 64); c.lineTo(100, 74); c.fill();
            c.fillRect(66, 108, 12, 6);
          } else if (k === 1) {                            // checked curtains and a plant
            c.fillStyle = '#c23a34';
            c.fillRect(9, 9, 26, 110); c.fillRect(93, 9, 26, 110); c.fillRect(9, 9, 110, 14);
            c.fillStyle = 'rgba(255,240,220,0.6)';
            for (var y = 12; y < 118; y += 14) { c.fillRect(9, y, 26, 5); c.fillRect(93, y, 26, 5); }
            c.fillStyle = '#7a3a22'; c.fillRect(54, 98, 20, 20);
            c.fillStyle = '#3a7a3a'; [[64, 84, 14], [52, 90, 8], [76, 90, 8]].forEach(function (q) { c.beginPath(); c.arc(q[0], q[1], q[2], 0, TAU); c.fill(); });
          } else if (k === 2) {                            // seven candles in an arch
            c.fillStyle = '#5a2c1c'; c.fillRect(20, 108, 88, 8);
            c.strokeStyle = '#5a2c1c'; c.lineWidth = 5; c.beginPath(); c.arc(64, 112, 42, Math.PI, 0); c.stroke();
            for (var q = 0; q < 7; q++) {
              var b = Math.PI + (q + 0.5) * Math.PI / 7, x = 64 + Math.cos(b) * 42, yy = 112 + Math.sin(b) * 42;
              c.fillStyle = '#fff6dc'; c.fillRect(x - 2.5, yy - 14, 5, 13);
              c.fillStyle = '#fff2a0'; c.beginPath(); c.arc(x, yy - 18, 4.4, 0, TAU); c.fill();
            }
          } else {                                         // somebody reading by a lamp
            c.fillStyle = '#3a2432'; c.fillRect(30, 76, 34, 43);
            c.beginPath(); c.arc(47, 62, 14, 0, TAU); c.fill();
            c.fillStyle = '#7a4a2a'; c.fillRect(56, 84, 24, 16);
            c.fillStyle = '#fff0b0'; c.beginPath(); c.moveTo(84, 36); c.lineTo(108, 36); c.lineTo(114, 58); c.lineTo(78, 58); c.closePath(); c.fill();
            c.fillStyle = '#4a2a1a'; c.fillRect(94, 58, 4, 61);
          }
          c.fillStyle = '#c9ccd8'; c.fillRect(60, 9, 8, 110); c.fillRect(9, 56, 110, 7);
          c.fillStyle = 'rgba(255,255,255,0.75)';          // frost in the corners
          [[9, 119], [119, 119]].forEach(function (q) {
            c.beginPath(); c.moveTo(q[0], q[1]); c.lineTo(q[0] + (q[0] < 64 ? 20 : -20), q[1]); c.lineTo(q[0], q[1] - 22); c.fill();
          });
        });
      })(wk);
    }
    for (var dk = 0; dk < 2; dk++) {
      (function (k) {
        T.registerPainter('pn_door' + k, function (c) {
          c.fillStyle = '#f4f6ff'; c.fillRect(0, 0, S, S);
          c.fillStyle = k ? '#1f6a62' : '#a8281f'; c.fillRect(12, 6, 104, 122);
          c.strokeStyle = 'rgba(0,0,0,0.35)'; c.lineWidth = 3;
          c.strokeRect(24, 70, 34, 48); c.strokeRect(70, 70, 34, 48);
          c.fillStyle = '#ffce7a'; c.fillRect(26, 18, 76, 36);
          c.fillStyle = k ? '#1f6a62' : '#a8281f'; c.fillRect(62, 18, 5, 36);
          c.fillStyle = '#ffd24a'; c.beginPath(); c.arc(104, 66, 5, 0, TAU); c.fill();
          c.strokeStyle = '#3a8a3a'; c.lineWidth = 8; c.beginPath(); c.arc(64, 62, 13, 0, TAU); c.stroke();
          c.fillStyle = '#d8302a'; c.fillRect(58, 70, 12, 8);
        });
      })(dk);
    }

    // ---- the hotel's rose window: eight petals of coloured ice
    T.registerPainter('pn_rose', function (c) {
      c.fillStyle = '#16305e'; c.fillRect(0, 0, S, S);
      var cols = ['#4ad0a0', '#58b8e8', '#a878e8', '#e878b8', '#e8b858', '#58b8e8', '#4ad0a0', '#e878b8'];
      for (var k = 0; k < 16; k++) {
        var a0 = k / 16 * TAU, a1 = (k + 1) / 16 * TAU;
        c.fillStyle = cols[k % 8];
        c.beginPath(); c.moveTo(64 + Math.cos(a0) * 18, 64 + Math.sin(a0) * 18);
        c.lineTo(64 + Math.cos(a0) * 58, 64 + Math.sin(a0) * 58);
        c.arc(64, 64, 58, a0, a1); c.lineTo(64 + Math.cos(a1) * 18, 64 + Math.sin(a1) * 18); c.closePath(); c.fill();
        c.fillStyle = 'rgba(255,255,255,0.28)';
        c.beginPath(); c.arc(64 + Math.cos((a0 + a1) / 2) * 44, 64 + Math.sin((a0 + a1) / 2) * 44, 6.5, 0, TAU); c.fill();
      }
      c.strokeStyle = '#dff2ff'; c.lineWidth = 2.4;
      for (k = 0; k < 16; k++) {
        c.beginPath(); c.moveTo(64 + Math.cos(k / 16 * TAU) * 18, 64 + Math.sin(k / 16 * TAU) * 18);
        c.lineTo(64 + Math.cos(k / 16 * TAU) * 60, 64 + Math.sin(k / 16 * TAU) * 60); c.stroke();
      }
      [18, 34, 59].forEach(function (r) { c.beginPath(); c.arc(64, 64, r, 0, TAU); c.stroke(); });
      c.fillStyle = '#dff2ff';
      for (k = 0; k < 6; k++) {                             // a snowflake at the heart of it
        c.save(); c.translate(64, 64); c.rotate(k * Math.PI / 3); c.fillRect(-1.2, 0, 2.4, 15); c.fillRect(-4, 8, 8, 2); c.restore();
      }
    });
    // ---- the vault's face: broken light, the northern lights put through a prism
    T.registerPainter('pn_prism', function (c) {
      var rnd = seeded(5), n = 8, w = S / n;
      var ramp = ['#bff4ff', '#7ae0f0', '#48c8d8', '#38b0a8', '#58d0a0', '#a8f0c0', '#d8c8ff', '#8ab0ff', '#ffffff'];
      for (var i = 0; i < n; i++) {
        for (var j = 0; j < n; j++) {
          var x = i * w, y = j * w, f = rnd() > 0.5;
          c.fillStyle = ramp[Math.floor(rnd() * ramp.length)];
          c.beginPath(); c.moveTo(x, y); c.lineTo(x + w, f ? y : y + w); c.lineTo(f ? x : x + w, f ? y + w : y); c.closePath(); c.fill();
          c.fillStyle = ramp[Math.floor(rnd() * ramp.length)];
          c.beginPath(); c.moveTo(x + w, y + w); c.lineTo(f ? x + w : x, f ? y : y + w); c.lineTo(f ? x : x, f ? y + w : y); c.closePath(); c.fill();
        }
      }
      c.strokeStyle = 'rgba(20,50,90,0.35)'; c.lineWidth = 1;
      for (i = 1; i < n; i++) { c.beginPath(); c.moveTo(i * w, 0); c.lineTo(i * w, S); c.moveTo(0, i * w); c.lineTo(S, i * w); c.stroke(); }
    });
    function lines(c, x, y, step, rows, font, fill) {
      c.font = font; c.fillStyle = fill; c.textBaseline = 'middle';
      rows.forEach(function (r, i) { c.textAlign = 'left'; c.fillText(r[0], x, y + i * step); if (r[1]) { c.textAlign = 'right'; c.fillText(r[1], S - x, y + i * step); } });
    }
    T.registerPainter('pn_menu', function (c) {
      c.fillStyle = '#22302a'; c.fillRect(0, 0, S, S);
      c.strokeStyle = '#8a5a3a'; c.lineWidth = 6; c.strokeRect(3, 3, 122, 122);
      c.textAlign = 'center'; c.fillStyle = '#fff2d0'; c.font = 'bold 17px Georgia, serif'; c.fillText('HOT THINGS', 64, 22);
      lines(c, 14, 42, 15, [['cocoa', '2'], ['cocoa, larger', '3'], ['soup of fish', '4'], ['fish of soup', '4'], ['ice', 'free'], ['the captain', 'no']],
            '12px Georgia, serif', '#e8f0e0');
    });
    T.registerPainter('pn_chart', function (c) {
      c.fillStyle = '#efe2bc'; c.fillRect(0, 0, S, S);
      c.strokeStyle = 'rgba(90,70,40,0.3)'; c.lineWidth = 1;
      for (var i = 8; i < S; i += 14) { c.beginPath(); c.moveTo(i, 0); c.lineTo(i, S); c.moveTo(0, i); c.lineTo(S, i); c.stroke(); }
      c.fillStyle = '#c8b078'; c.beginPath(); c.moveTo(0, 0); c.lineTo(70, 0); c.lineTo(48, 26); c.lineTo(20, 34); c.lineTo(0, 60); c.fill();
      c.strokeStyle = '#b02a20'; c.lineWidth = 2.5; c.setLineDash([6, 4]);
      c.beginPath(); c.moveTo(118, 118); c.bezierCurveTo(90, 100, 110, 70, 84, 62); c.stroke(); c.setLineDash([]);
      c.beginPath(); c.moveTo(76, 54); c.lineTo(92, 70); c.moveTo(92, 54); c.lineTo(76, 70); c.stroke();
      c.fillStyle = '#5a3a1e'; c.font = 'italic bold 13px Georgia, serif'; c.textAlign = 'center'; c.fillText('still here', 78, 86);
    });
    T.registerPainter('pn_clock', function (c) {
      c.fillStyle = '#c9a868'; c.fillRect(0, 0, S, S);
      c.fillStyle = '#fff6dc'; c.beginPath(); c.arc(64, 64, 56, 0, TAU); c.fill();
      c.strokeStyle = '#2a2430'; c.lineWidth = 4; c.stroke();
      for (var k = 0; k < 12; k++) { c.save(); c.translate(64, 64); c.rotate(k * Math.PI / 6); c.fillStyle = '#2a2430'; c.fillRect(-2, -52, 4, 10); c.restore(); }
      c.lineWidth = 6; c.beginPath(); c.moveTo(64, 64); c.lineTo(64, 26); c.moveTo(64, 64); c.lineTo(62, 34); c.stroke();
    });
    T.registerPainter('pn_thermo', function (c) {
      c.fillStyle = '#f6f8ff'; c.fillRect(0, 0, S, S);
      c.strokeStyle = '#1f4a8a'; c.lineWidth = 5; c.strokeRect(3, 3, 122, 122);
      c.fillStyle = '#d8dcec'; c.fillRect(54, 12, 14, 92);
      c.fillStyle = '#d8302a'; c.fillRect(56, 88, 10, 20); c.beginPath(); c.arc(61, 110, 12, 0, TAU); c.fill();
      c.fillStyle = '#1c1e38'; c.font = 'bold 11px Verdana, sans-serif'; c.textAlign = 'left'; c.textBaseline = 'middle';
      [['WARM', 18], ['COOL', 38], ['COLD', 58], ['BRISK', 78], ['-37', 94]].forEach(function (r) { c.fillText(r[0], 78, r[1]); c.fillRect(70, r[1] - 1, 6, 2); });
    });
    T.registerPainter('pn_keys', function (c) {
      c.fillStyle = '#6a4228'; c.fillRect(0, 0, S, S);
      for (var j = 0; j < 4; j++) for (var i = 0; i < 6; i++) {
        c.fillStyle = '#3e2416'; c.fillRect(7 + i * 20, 8 + j * 30, 16, 25);
        if ((i * 5 + j * 3) % 4) { c.fillStyle = '#ffd24a'; c.beginPath(); c.arc(15 + i * 20, 15 + j * 30, 4, 0, TAU); c.fill(); c.fillRect(14 + i * 20, 18 + j * 30, 3, 11); }
        else { c.fillStyle = '#e8f4ff'; c.fillRect(10 + i * 20, 20 + j * 30, 10, 9); }
      }
    });
    T.registerPainter('pn_board', function (c) {
      c.fillStyle = '#0e1426'; c.fillRect(0, 0, S, S);
      c.fillStyle = '#c89a3a'; c.fillRect(0, 0, S, 20);
      c.fillStyle = '#0e1426'; c.font = 'bold 14px Verdana, sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('DEPARTURES', 64, 11);
      lines(c, 7, 34, 17, [['MARCH', 'ON TIME'], ['SOUTH', 'TOO FAR'], ['THE SUN', 'DELAYED'], ['PENGUIN', 'CHECK-IN'], ['HOME', 'SEE MARCH'], ['MOON', 'BOARDING']],
            'bold 10px Verdana, sans-serif', '#d0a848');
    });
    T.registerPainter('pn_house', function (c) {
      c.clearRect(0, 0, S, S);
      [[62, '#2a66d8'], [42, '#f4f8ff'], [22, '#d8302a'], [8, '#f4f8ff']].forEach(function (r) { c.fillStyle = r[1]; c.beginPath(); c.arc(64, 64, r[0], 0, TAU); c.fill(); });
      c.fillStyle = 'rgba(40,60,110,0.6)'; c.fillRect(63, 2, 2, 124); c.fillRect(2, 63, 124, 2);
    });
    T.registerPainter('pn_score', function (c) {
      c.fillStyle = '#14203c'; c.fillRect(0, 0, S, S);
      c.fillStyle = '#c23a30'; c.fillRect(4, 22, 58, 100); c.fillStyle = '#2a5ec0'; c.fillRect(66, 22, 58, 100);
      c.fillStyle = '#dfe8ff'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.font = 'bold 13px Verdana, sans-serif'; c.fillText('SINCE NOVEMBER', 64, 12);
      c.font = 'bold 34px Verdana, sans-serif'; c.fillText('99', 33, 76); c.fillText('99', 95, 76);
    });
    T.registerPainter('pn_dome', function (c) {
      c.clearRect(0, 0, S, S);
      c.strokeStyle = 'rgba(70,90,140,0.55)'; c.lineWidth = 2;
      for (var i = 0; i <= 8; i++) for (var j = 0; j <= 8; j++) {
        var x = i * 16, y = j * 16, o = j % 2 ? 8 : 0;
        c.beginPath(); c.moveTo(x + o, y); c.lineTo(x + 16 + o, y); c.moveTo(x + o, y); c.lineTo(x + 8 + o, y + 16); c.moveTo(x + 16 + o, y); c.lineTo(x + 8 + o, y + 16); c.stroke();
      }
    });
    T.registerPainter('pn_scope', function (c) {
      c.fillStyle = '#0c1a16'; c.fillRect(0, 0, S, S);
      c.strokeStyle = '#2a7a50'; c.lineWidth = 1.5;
      [16, 32, 48].forEach(function (r) { c.beginPath(); c.arc(64, 64, r, 0, TAU); c.stroke(); });
      c.beginPath(); c.moveTo(16, 64); c.lineTo(112, 64); c.moveTo(64, 16); c.lineTo(64, 112); c.stroke();
      c.strokeStyle = '#58e098'; c.lineWidth = 3; c.beginPath();
      for (var x = 4; x < 124; x += 3) c[x > 4 ? 'lineTo' : 'moveTo'](x, 64 + Math.sin(x * 0.24) * 15 * Math.exp(-Math.pow((x - 74) / 22, 2)) + Math.sin(x * 1.7) * 2);
      c.stroke();
      c.fillStyle = '#a0ffc8'; c.beginPath(); c.arc(84, 42, 4, 0, TAU); c.fill();
    });
    T.registerPainter('pn_rules', function (c) {
      c.fillStyle = '#fbf0d6'; c.fillRect(0, 0, S, S);
      c.strokeStyle = '#1f4a8a'; c.lineWidth = 5; c.strokeRect(3, 3, 122, 122);
      c.textAlign = 'center'; c.fillStyle = '#1f4a8a'; c.font = 'bold 15px Verdana, sans-serif'; c.fillText('RULES', 64, 22);
      lines(c, 12, 42, 16, [['1. Hot first.'], ['2. Then snow.'], ['3. Then hot.'], ['4. Scream', 'quietly.'], ['5. No carts.']], '12px Verdana, sans-serif', '#1c1e38');
    });
    // ---- the lights' colours lying on the ice
    pool('pn_sheen0', '80,255,170', '60,220,190', 0.3);
    pool('pn_sheen1', '190,120,255', '120,110,255', 0.26);
    /* A bear's coat, a narwhal's, a husky's: printed all round a block. */
    T.registerPainter('pn_fur', function (c) {
      c.clearRect(0, 0, S, S);
      var rnd = seeded(15);
      for (var i = 0; i < 420; i++) {
        var x = rnd() * S, y = rnd() * S, l = 4 + rnd() * 7;
        c.strokeStyle = rnd() < 0.55 ? 'rgba(60,70,110,0.14)' : 'rgba(255,255,255,0.3)'; c.lineWidth = 1.2;
        c.beginPath(); c.moveTo(x, y); c.lineTo(x + (rnd() - 0.5) * 3, y + l); c.stroke();
      }
    });
    T.registerPainter('pn_mottle', function (c) {
      c.clearRect(0, 0, S, S);
      var rnd = seeded(44);
      for (var i = 0; i < 90; i++) {
        c.fillStyle = 'rgba(40,52,84,' + (0.25 + rnd() * 0.4).toFixed(2) + ')';
        c.beginPath(); c.ellipse(rnd() * S, rnd() * S, 2 + rnd() * 6, 2 + rnd() * 4, rnd() * 3, 0, TAU); c.fill();
      }
    });
  }

  // ============================================================= the twist
  /* The ice counts heads (app/game/worlds/area_rules/rail_rivals/
     polarnight.py).  A ring on the ice round a cart shows who is a load on
     it, in the colour of how that is going; the cracks run out from under
     the cart; when it goes the ice opens, the cart sits nose down in the
     slush under a winch on three legs, and whoever went in with it is hung
     with icicles for a while.  Planks lie across the ice in rows.  And
     something very large, down there, keeps pace with the carts. */
  var Twists = global.RailTwists || (global.RailTwists = {});
  Twists.thinice = function (ctx) {
    var LOAD_R = 11, WINCH_R = 9.5, SLEDGE_R = 6.5, LAY_OFF = 12.5, RUNS = 3, DEEP = 1.75;
    var top = 3.16, slush = 1.9, stretches = {}, pieces = {}, sledges = [], base = {}, paths = {};
    var rows = {}, sink = {}, webs = {}, planks = {}, bursts = [], wet = {}, lastN = {};

    function now() { return performance.now() / 1000; }
    function ours(lane) { return lane === ctx.myLane(); }
    function theirs() { return ctx.myLane() === 'a' ? 'b' : 'a'; }
    function row(lane) { return rows[lane] || { s: -1, n: 0, cap: 2, x: 0 }; }
    function play(name, at, v) {
      var c = ctx.client;
      if (c.audio && at) c.audio.play(name, { volume: (v || 1) * (c.volumeAt ? c.volumeAt(at) : 1) });
    }

    function load(map) {
      var mk = (map && map.markers) || {}, ice = (mk.extra || {}).thinice || {};
      top = ice.top || top; slush = ice.slush || slush;
      stretches = ice.stretches || {}; pieces = ice.pieces || {};
      sledges = ((mk.points || {}).planks || []).map(function (m) { return m.p; });
      rows = {}; sink = {}; webs = {}; planks = {}; bursts = []; wet = {}; lastN = {}; base = {};
      paths = ctx.lanes();
      Object.keys(paths).forEach(function (k) {
        var path = paths[k], plain = path.at.bind(path);
        base[k] = plain;
        sink[k] = { d: -99, k: 0 };
        // a cart that has gone through is drawn down in the hole, nose first
        path.at = function (d) {
          var a = plain(d), s = sink[k];
          if (s.k > 0.002 && Math.abs(d - s.d) < 1.6) {
            a = [a[0], a[1], a[2] + 0.07 * s.k, a[3] - DEEP * s.k, (a[4] || 0) + 0.15 * s.k];
          }
          return a;
        };
      });
    }

    function apply(tw) {
      if (!tw || !tw.ice) return;
      Object.keys(tw.ice).forEach(function (k) { take(k, tw.ice[k]); });
      var t = now(), seen = {};
      (tw.planks || []).forEach(function (p) {
        var key = p[0] + p[1] + p[2], had = planks[key];
        planks[key] = { lane: p[0], s: p[1], r: p[2], until: t + p[3], at: had ? had.at : t - 9 };
        seen[key] = true;
      });
      Object.keys(planks).forEach(function (k) { if (!seen[k] && t - planks[k].at > 1.5) delete planks[k]; });
    }
    function take(lane, r) {
      var had = row(lane);
      rows[lane] = r;
      var cart = cartOn(lane);
      if (!cart) return;
      if (r.sunk) { sink[lane].d = cart.d; return; }
      var at = ctx.cartPos(ctx.teamOfLane(lane));
      if (at && r.x > 0.1) {
        var step = Math.floor(r.x * 7), was = Math.floor((had.sunk ? 0 : had.x || 0) * 7);
        if (step > was) play('rr_pn_crack', [at[0], at[3], at[1]], 0.5 + 0.5 * r.x);
      }
      if (at && r.n > r.cap && !(had.n > had.cap)) play('rr_pn_boom', [at[0], at[3], at[1]], 0.8);
    }
    function cartOn(lane) {
      var all = ctx.carts(), team = ctx.teamOfLane(lane);
      return all[team] && all[team].lane === lane ? all[team] : null;
    }

    // ------------------------------------------------------------ drawing
    var ice = [[0.85, 0.96, 1], [0.66, 0.9, 1], [0.94, 0.98, 1]];
    function box(r, x, y, z, rx, ry, rz, sx, sy, sz, c, a, m, e) { r.pushRaw('box', x, y, z, rx, ry, rz, sx, sy, sz, c, a === undefined ? 1 : a, 0, m || 0, e || 0, null); }
    function rod(r, a, b, w, c, m) {
      var dx = b[0] - a[0], dy = b[1] - a[1], dz = b[2] - a[2], L = Math.sqrt(dx * dx + dy * dy + dz * dz) || 0.01;
      box(r, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2, Math.asin(-dy / L), Math.atan2(dx, dz), 0, w, w, L, c, 1, m);
    }
    /* A web of cracks: crooked arms out of one middle, twigs off the arms,
       each piece knowing how far along the web's growing it comes. */
    function makeWeb(seed) {
      var rnd = seeded(seed * 131 + 7), out = [], arms = 11, steps = 6;
      for (var i = 0; i < arms; i++) {
        var a = (i + rnd() * 0.7) / arms * TAU, x = 0, z = 0;
        for (var k = 0; k < steps; k++) {
          a += (rnd() - 0.5) * 1.0;
          var l = 1.5 + rnd() * 1.7;
          out.push({ x: x, z: z, a: a, l: l, at: k / steps, w: 0.34 - k * 0.04 });
          if (k > 0 && rnd() < 0.7) out.push({ x: x, z: z, a: a + (rnd() < 0.5 ? 1 : -1) * (0.7 + rnd() * 0.6), l: l * 0.8, at: (k + 0.4) / steps, w: 0.14 });
          x += Math.sin(a) * l; z += Math.cos(a) * l;
        }
      }
      return out;
    }
    function drawWeb(r, lane, rw, time) {
      var w = webs[lane], cart = cartOn(lane);
      if (!cart) return;
      var x = rw.sunk ? 1 : (rw.x || 0);
      if (x > 0.04 && (!w || w.k < 0.02)) {
        var p = base[lane](ctx.shown(cart.team) || cart.d);
        w = webs[lane] = { p: [p[0], p[1]], web: makeWeb(Math.floor(cart.d)), k: 0 };
      }
      if (!w) return;
      w.k += (x - w.k) * Math.min(1, 0.09);
      if (w.k < 0.02) return;
      var grow = w.k < 0.45 ? w.k * 1.35 : 0.6 + (w.k - 0.45) * 0.75, hot = clamp(w.k * 1.3, 0.3, 1);
      var shake = w.k > 0.5 && !rw.sunk ? Math.sin(time * 47) * 0.05 * w.k : 0;
      for (var i = 0; i < w.web.length; i++) {
        var s = w.web[i];
        if (s.at > grow) continue;
        var l = s.l * clamp((grow - s.at) * 6, 0.1, 1), c = Math.cos(s.a), n = Math.sin(s.a);
        var wx = w.p[0] + s.x + n * l / 2 + shake, wz = w.p[1] + s.z + c * l / 2;
        box(r, wx, top + 0.045, wz, 0, s.a, 0, s.w * (0.7 + w.k), 0.06, l + 0.12, [0.95, 1, 1], 0.95, 2, hot);
        if (s.w > 0.2) box(r, wx + 0.16, top + 0.03, wz + 0.1, 0, s.a, 0, s.w * 0.9, 0.05, l, [0.1, 0.3, 0.62], 0.7);
      }
    }
    /* The ring round a cart on thin ice: everybody inside it is a load. */
    function drawRing(r, lane, rw, time) {
      var cart = cartOn(lane);
      if (!cart || rw.s < 0 || rw.sunk) return;
      var p = base[lane](ctx.shown(cart.team) || cart.d), over = rw.n - rw.cap, n = 26;
      var c = rw.thick ? [0.75, 1, 0.9] : over <= 0 ? [0.5, 0.9, 1] : (over === 1 ? [1, 0.78, 0.2] : [1, 0.25, 0.18]);
      var beat = over > 0 && !rw.thick ? 0.55 + 0.45 * Math.sin(time * (over > 1 ? 16 : 8)) : 0.55;
      for (var i = 0; i < n; i++) {
        var a = i / n * TAU + time * 0.16;
        box(r, p[0] + Math.sin(a) * LOAD_R, top + 0.08, p[1] + Math.cos(a) * LOAD_R, 0, a + Math.PI / 2, 0, 0.42, 0.14, 1.5, c, 0.35 + 0.6 * beat, 2, beat);
      }
    }
    function drawHole(r, lane, rw, time, dt) {
      var s = sink[lane], want = rw.sunk ? 1 - 0.72 * (rw.w || 0) : 0;
      s.k += (want - s.k) * Math.min(1, dt * (rw.sunk ? 5 : 3.2));
      if (!rw.sunk) return;
      var k, i, p, open = {}, c, n;
      (rw.keys || []).forEach(function (key) { open[key] = true; });
      (pieces[lane] || []).forEach(function (pc, j) {
        if (!open[pc.key]) return;
        var mid = (pc.d0 + pc.d1) / 2, L = pc.d1 - pc.d0, q = base[lane](mid);
        box(r, q[0], top - slush + 0.3 + 0.006 * (j % 2), q[1], 0, q[2], 0, 19.4, 0.12, L + 1.4, [0.1, 0.36, 0.72], 0.72, 0);
        c = Math.cos(q[2]); n = Math.sin(q[2]);
        for (i = 0; i < 7; i++) {                            // plates of it, rocking
          var ox = (h1(j * 9 + i) - 0.5) * 16.5, oz = (h1(j * 5 + i * 3) - 0.5) * L, f = h1(i * 7 + j), t0 = time * (0.9 + f * 0.5) + i * 2;
          if (Math.abs(ox) < 3.4) ox += ox < 0 ? -3 : 3;
          var sz = 1.8 + 2.3 * h1(i + j * 3);
          box(r, q[0] + c * ox + n * oz, top - slush + 0.5 + Math.sin(t0) * 0.16, q[1] - n * ox + c * oz, Math.sin(t0 * 1.1) * 0.13, q[2] + f * 5 + Math.sin(t0 * 0.2) * 0.3,
              Math.cos(t0) * 0.16, sz, 0.55, sz * (0.6 + 0.5 * f), ice[i % 3], 0.94, 3);
        }
      });
      // the winch: three legs, a drum, a chain to the cart's nose
      var cart = cartOn(lane);
      if (!cart) return;
      p = base[lane](cart.d);
      var apex = [p[0], p[3] + 15.4, p[1]], turn = (rw.w || 0) * 30 + (rw.hands ? 0 : time * 0.3), wood = [0.5, 0.32, 0.2], iron = [0.32, 0.36, 0.5];
      for (k = 0; k < 3; k++) {
        var a = p[2] + 0.5 + k * TAU / 3;
        rod(r, [p[0] + Math.sin(a) * 7.6, top + 0.1, p[1] + Math.cos(a) * 7.6], [apex[0] - Math.sin(a) * 0.5, apex[1] + 0.6, apex[2] - Math.cos(a) * 0.5], 0.62, wood);
      }
      box(r, apex[0], apex[1], apex[2], 0, p[2], 0, 1.5, 1.3, 1.5, iron, 1, 1);
      var nose = [p[0] + Math.sin(p[2]) * 2.6, p[3] - DEEP * s.k + 4.8, p[1] + Math.cos(p[2]) * 2.6], tail = [p[0] - Math.sin(p[2]) * 2.2, p[3] - DEEP * s.k + 5.2, p[1] - Math.cos(p[2]) * 2.2];
      rod(r, apex, nose, 0.18, iron, 1); rod(r, apex, tail, 0.18, iron, 1);
      var drum = [p[0] + Math.sin(p[2] + 0.5) * 6.3, top + 3.2, p[1] + Math.cos(p[2] + 0.5) * 6.3];
      box(r, drum[0], drum[1], drum[2], turn, p[2] + 0.5 + Math.PI / 2, 0, 2.0, 1.3, 1.3, [0.95, 0.66, 0.16]);
      rod(r, drum, apex, 0.14, iron, 1);
      for (k = -1; k <= 1; k += 2) {                          // its two cranks, going round
        var hx = Math.cos(p[2] + 0.5), hz = -Math.sin(p[2] + 0.5);
        box(r, drum[0] + hx * k * 1.5, drum[1] + Math.cos(turn) * 0.7 * k, drum[2] + hz * k * 1.5, turn, p[2] + 0.5, 0, 0.3, 1.9, 0.3, [0.85, 0.2, 0.16]);
      }
      if (ours(lane)) {                                       // where to stand, for whoever it belongs to
        var beat = 0.5 + 0.5 * Math.sin(time * 4);
        for (k = 0; k < 20; k++) { var b = k / 20 * TAU - time * 0.3; box(r, p[0] + Math.sin(b) * WINCH_R, top + 0.1, p[1] + Math.cos(b) * WINCH_R, 0, b + Math.PI / 2, 0, 0.3, 0.12, 1.3, [0.5, 1, 0.6], 0.3 + 0.5 * beat, 2, 0.8); }
        box(r, p[0], p[3] + 21 + beat, p[1], 0, time, Math.PI / 4, 1.7, 1.7, 1.7, [0.5, 1, 0.6], 0.95, 2, 0.8);
      }
    }
    function drawPlanks(r, time) {
      var t = now(), eye = ctx.eye();
      Object.keys(planks).forEach(function (key) {
        var pl = planks[key], st = (stretches[pl.lane] || [])[pl.s], left = pl.until - t;
        if (!st || left <= 0) return;
        var d0 = st.d0 + (st.d1 - st.d0) * pl.r / RUNS, d1 = st.d0 + (st.d1 - st.d0) * (pl.r + 1) / RUNS, n = Math.max(3, Math.floor((d1 - d0) / 2.1)), age = t - pl.at;
        var m = base[pl.lane]((d0 + d1) / 2);
        if (Math.hypot(m[0] - eye[0], m[1] - eye[2]) > 330) return;
        for (var i = 0; i < n; i++) {
          var fall = clamp(age * 5 - i * 0.45, 0, 1);
          if (fall <= 0) continue;
          var q = base[pl.lane](d0 + (i + 0.5) * (d1 - d0) / n), c = Math.cos(q[2]), s = Math.sin(q[2]), go = left < 6 ? Math.sin(time * 20 + i) * 0.05 * (1 - left / 6) : 0;
          for (var side = -1; side <= 1; side += 2) {
            var off = side * (5.9 + 0.3 * h1(i * 3 + side)), tone = 0.86 + 0.28 * h1(i * 5 + side * 2);
            box(r, q[0] + c * off, top + 0.14 + (1 - fall) * 5 + Math.abs(go), q[1] - s * off, go, q[2] + (h1(i + side * 7) - 0.5) * 0.06, go * 0.6, 7.0, 0.2, 1.6, [0.77 * tone, 0.58 * tone, 0.38 * tone]);
          }
          box(r, q[0], top + 0.12 + (1 - fall) * 5, q[1], 0, q[2], 0, 2.9, 0.18, 1.5, [0.62, 0.44, 0.28]);
        }
      });
    }
    function drawBursts(r, dt) {
      for (var i = bursts.length - 1; i >= 0; i--) {
        var b = bursts[i];
        b.t += dt;
        if (b.t > 2.2) { bursts.splice(i, 1); continue; }
        for (var k = 0; k < 42; k++) {
          var v = 9 + 15 * h1(k * 3), a = k * 2.4, out = (2 + 9 * h1(k * 7)) * b.t, y = v * b.t - 21 * b.t * b.t;
          if (y < -1.4) continue;
          var s = (k % 3 ? 0.5 : 1.5) * (0.7 + h1(k));
          box(r, b.p[0] + Math.sin(a) * (2.5 + out), b.p[1] + y, b.p[2] + Math.cos(a) * (2.5 + out), b.t * 6 + k, k, b.t * 4, s, s * (k % 3 ? 1 : 0.5), s, k % 3 ? [0.55, 0.85, 1] : ice[k % 3], k % 3 ? 0.75 : 1, k % 3 ? 0 : 3);
        }
        if (b.t < 0.9) for (k = 0; k < 9; k++) {              // the splash itself, standing up
          var h = 15 * Math.sin(Math.min(1, b.t / 0.9) * Math.PI) * (0.6 + 0.4 * h1(k * 5)), w = k / 9 * TAU;
          box(r, b.p[0] + Math.sin(w) * 5.5, b.p[1] + h / 2, b.p[2] + Math.cos(w) * 5.5, 0.14, w, 0, 2.2, h, 1.4, [0.7, 0.92, 1], 0.5 * (1 - b.t));
        }
      }
    }
    /* Everybody who went in, hung with ice till it drops off them. */
    function drawWet(r, time) {
      var t = now();
      Object.keys(wet).forEach(function (id) {
        if (wet[id] < t) { delete wet[id]; return; }
        var p = ctx.client.players ? ctx.client.players[id] : null;
        if (!p || !p.pos || p.alive === false || String(id) === String(ctx.client.myId)) return;
        var k = clamp(wet[id] - t, 0, 1), yaw = p.yaw || 0, c = Math.cos(yaw), s = Math.sin(yaw), q = p.pos;
        [[0, 5.5, 0, 1.3, 0.35, 1.3], [1.5, 4.0, 0, 1.0, 0.4, 1.1], [-1.5, 4.0, 0, 1.0, 0.4, 1.1], [0.5, 4.75, 0.62, 0.16, 0.9, 0.16], [-0.4, 4.7, 0.62, 0.14, 1.2, 0.14],
         [1.55, 2.0, 0.3, 0.2, 1.0, 0.2], [-1.55, 2.1, 0.3, 0.2, 0.8, 0.2], [0.7, 2.0, 0.6, 0.18, 1.1, 0.18], [-0.6, 2.1, -0.6, 0.18, 0.9, 0.18]].forEach(function (b, i) {
          box(r, q[0] + c * b[0] + s * b[2], q[1] + b[1] - (i > 2 ? b[4] * 0.3 : 0), q[2] - s * b[0] + c * b[2], 0, yaw, 0, b[3] * k, b[4] * k, b[5] * k, ice[i % 3], 0.92, 3);
        });
        for (var i = 0; i < 4; i++) { var u = (time * 1.6 + i / 4) % 1; box(r, q[0] + Math.sin(i * 2.2) * 1.3, q[1] + 3.4 - u * 3.3, q[2] + Math.cos(i * 2.2) * 1.0, 0, 0, 0, 0.14, 0.34, 0.14, [0.5, 0.85, 1], 0.85); }
      });
    }
    /* The shape under the ice.  It is as long as a carriage and it goes at
       exactly the speed of the cart above it.  Nobody has said anything. */
    function drawShadow(r, lane, time) {
      var cart = cartOn(lane);
      if (!cart) return;
      var d = ctx.shown(cart.team) || cart.d;
      for (var i = 0; i < (stretches[lane] || []).length; i++) {
        var s = stretches[lane][i];
        if (i === 1 || d < s.d0 - 24 || d > s.d1 + 24) continue;     // (the middle one has the Ballroom under it)
        var k = smooth(Math.min(d - s.d0 + 24, s.d1 + 24 - d) / 16), at = clamp(d + 4 * Math.sin(time * 0.3), s.d0 + 9, s.d1 - 9);
        var dark = [0.03, 0.07, 0.2], n = 9, W = [1.6, 3.6, 5.2, 6.0, 5.8, 4.8, 3.4, 2.2, 1.4];
        for (var j = 0; j < n; j++) {
          var q = base[lane](at + 11 - j * 2.9), sway = Math.sin(time * 1.1 - j * 0.55) * (0.3 + j * 0.16), c = Math.cos(q[2]), v = Math.sin(q[2]), y = -3.6 - (1 - k) * 5;
          box(r, q[0] + c * sway, y, q[1] - v * sway, 0, q[2] + Math.cos(time * 1.1 - j * 0.55) * 0.1, 0, W[j], W[j] * 0.5, 3.3, dark, 0.92);
          if (j === 1) for (var e = -1; e <= 1; e += 2) box(r, q[0] + c * (sway + e * 1.5), y + 1.0, q[1] - v * (sway + e * 1.5), 0, q[2], 0, 0.5, 0.3, 0.5, [0.5, 1, 0.8], 0.9, 2, Math.sin(time * 0.37) > -0.9 ? 0.9 : 0);
          if (j === 3) for (e = -1; e <= 1; e += 2) box(r, q[0] + c * (sway + e * 5.4), y, q[1] - v * (sway + e * 5.4), 0, q[2] + e * 0.6, e * 0.2 * Math.sin(time * 1.1), 6.4, 0.5, 2.0, dark, 0.92);
          if (j === n - 1) for (e = -1; e <= 1; e += 2) box(r, q[0] + c * (sway + e * 2.2) - v * 1.6, y, q[1] - v * (sway + e * 2.2) - c * 1.6, 0, q[2] + e * 0.7, 0, 4.4, 0.4, 1.7, dark, 0.92);
        }
      }
    }
    function draw(renderer, time, dt) {
      if (!Object.keys(stretches).length) return;
      var eye = ctx.eye();
      ['a', 'b'].forEach(function (lane) {
        var cart = cartOn(lane), rw = row(lane);
        if (!cart || !base[lane]) return;
        var p = base[lane](cart.d), far = Math.hypot(p[0] - eye[0], p[1] - eye[2]);
        if (far < 420) {
          drawRing(renderer, lane, rw, time);
          drawWeb(renderer, lane, rw, time);
          drawShadow(renderer, lane, time);
        }
        drawHole(renderer, lane, rw, time, dt);
        if (far < 150 && rw.s >= 0 && renderer.queueTag) {
          var over = rw.n - rw.cap;
          renderer.queueTag('pnice' + lane, rw.sunk ? 'THROUGH THE ICE' : (rw.thick ? 'FRESH ICE' : 'THIN ICE'), rw.sunk || over > 1 ? '#ff7a6a' : over === 1 ? '#ffd24a' : '#9fe8ff',
                            rw.sunk ? (rw.hands ? rw.hands + ' on the winch' : 'winch it out: hold E') : rw.n + ' on it, it bears ' + rw.cap, [p[0], p[3] + 14.6, p[1]], 1.5);
        }
      });
      drawPlanks(renderer, time);
      drawBursts(renderer, dt);
      drawWet(renderer, time);
      // the sledges of planks, marked for whoever's line needs them
      var mine = row(ctx.myLane());
      if (mine.s >= 0 || soon(ctx.myLane(), 120)) sledges.forEach(function (q) {
        if (Math.hypot(q[0] - eye[0], q[2] - eye[2]) > 160) return;
        box(renderer, q[0], q[1] + 8.5 + Math.sin(time * 3) * 0.5, q[2], Math.PI / 4, time, 0, 1.3, 1.3, 1.3, [0.95, 0.7, 0.35], 0.95, 2, 0.6);
      });
    }

    // -------------------------------------------------------------- words
    function soon(lane, within) {
      var cart = cartOn(lane), best = null;
      if (!cart) return null;
      (stretches[lane] || []).forEach(function (s) { if (s.d0 > cart.d && s.d0 - cart.d < within && (best === null || s.d0 - cart.d < best)) best = s.d0 - cart.d; });
      return best;
    }
    function pips(rw) {
      var out = '', n = Math.max(rw.cap + 2, rw.n);
      for (var i = 0; i < n; i++) {
        var c = i < rw.n ? (i < rw.cap ? '#7fe0ff' : i === rw.cap ? '#ffc53a' : '#ff5a4a') : 'rgba(255,255,255,0.2)';
        out += '<span style="display:inline-block;width:9px;height:9px;margin:0 1px;border-radius:2px;background:' + c + '"></span>';
      }
      return out;
    }
    function hud() {
      var me = ctx.myLane(), o = row(me), t = row(theirs()), near = soon(me, 45), out;
      if (o.sunk) out = '<b>OUR CART WENT THROUGH</b> &bull; hold E beside it (' + Math.round((o.w || 0) * 100) + '%)';
      else if (o.s >= 0) out = '<b>' + (o.n > o.cap ? (o.n > o.cap + 1 ? 'IT IS GOING! GET BACK' : 'IT IS CRACKING') : 'THIN ICE') + '</b> ' + pips(o) + ' ' + o.n + ' on it, it bears ' + o.cap;
      else if (near !== null) out = 'Thin ice in ' + Math.ceil(near) + ': <b>two on the cart, no more</b>';
      else out = 'Our ice is thick here: everybody push';
      if (t.sunk) out += '<br>Their cart is in the water';
      else if (t.s >= 0) out += '<br>Their thin ice ' + pips(t) + (t.n > t.cap ? ' one more on it!' : ' crowd it and it goes');
      return out;
    }
    function here(p) {
      var me = ctx.myLane(), o = row(me), cart = cartOn(me), carry = ctx.me().carry === 'planks';
      if (!cart || !base[me]) return null;
      var at = base[me](cart.d), far = Math.hypot(at[0] - p[0], at[1] - p[2]);
      if (o.sunk && far <= WINCH_R) return { k: 'winch_ice', text: 'Hold <b>E</b> to winch the cart out of the ice' };
      if (carry) {
        var d = paths[me].project ? paths[me].project(p[0], p[2]) : 0;
        if (d && d.length) d = d[0];
        var q = base[me](d), off = Math.hypot(q[0] - p[0], q[1] - p[2]), list = stretches[me] || [];
        for (var i = 0; i < list.length; i++) {
          if (d < list[i].d0 || d > list[i].d1 || off > LAY_OFF) continue;
          var r = clamp(Math.floor((d - list[i].d0) / (list[i].d1 - list[i].d0) * RUNS), 0, RUNS - 1), pl = planks[me + i + r];
          if (pl && pl.until - now() > 8) return { k: 'x', text: 'There are planks here already &bull; lay yours further along' };
          return { k: 'lay_planks', text: 'Hold <b>E</b> to lay the planks here: a crowd can push over them' };
        }
        return { k: 'carry', text: 'Carrying planks &bull; lay them on the clear ice on your own line' };
      }
      if (o.s >= 0 && !o.sunk && !o.thick && far <= LOAD_R && o.n > o.cap) return { k: 'x', text: '<b>TOO MANY ON THE ICE</b> &bull; ' + o.n + ' on it and it bears ' + o.cap };
      for (var k = 0; k < sledges.length; k++) {
        if (Math.hypot(sledges[k][0] - p[0], sledges[k][2] - p[2]) <= SLEDGE_R && Math.abs(sledges[k][1] - p[1]) < 4.5) return { k: 'sledge', text: 'Hold <b>E</b> to take a load of planks for the thin ice' };
      }
      return null;
    }
    function message(msg) {
      var mine = ours(msg.lane), t = now();
      if (msg.k === 'ice') { take(msg.lane, msg); return true; }
      if (msg.k === 'ice_break') {
        sink[msg.lane].d = msg.d;
        bursts.push({ p: [msg.p[0], top - 0.6, msg.p[2]], t: 0 });
        play('rr_pn_break', msg.p, 1); play('rr_pn_splash', msg.p, 1);
        (msg.wet || []).forEach(function (id) {
          wet[id] = t + 4.5;
          if (String(id) === String(ctx.client.myId)) ctx.arena.flashScreen('rgba(120,210,255,0.55)', 700);
        });
        ctx.say('icebreak' + msg.lane, mine ? 'THROUGH THE ICE!' : 'THEY WENT THROUGH!', mine ? 'bad' : 'go', null,
                mine ? 'Hold E beside the cart to winch it out' : (msg.by && msg.by.length ? ctx.esc(msg.by[0]) + ' put them through it' : 'Push yours while they winch'));
        return true;
      }
      if (msg.k === 'ice_out') {
        var at = base[msg.lane] ? base[msg.lane](msg.d) : null;
        webs[msg.lane] = null;
        if (at) { play('rr_pn_out', [at[0], at[3], at[1]], 1); bursts.push({ p: [at[0], top - 0.4, at[1]], t: 0.9 }); }
        if (mine) ctx.say('iceout', 'WINCHED OUT!', 'go', null, 'The ice behind the winch is thick for a little way');
        return true;
      }
      if (msg.k === 'ice_clean') {
        if (mine) ctx.say('iceclean', 'OVER THE THIN ICE', 'go', 'rr_bell');
        return true;
      }
      if (msg.k === 'planks') {
        planks[msg.lane + msg.s + msg.r] = { lane: msg.lane, s: msg.s, r: msg.r, until: t + msg.left, at: t };
        var st = (stretches[msg.lane] || [])[msg.s];
        if (st && base[msg.lane]) { var q = base[msg.lane](st.d0 + (st.d1 - st.d0) * (msg.r + 0.5) / RUNS); play('rr_pn_planks', [q[0], q[3], q[1]], 1); }
        if (mine) ctx.say('planks', 'PLANKS DOWN', 'go', null, ctx.esc(msg.by || '') + ' laid them: that ice takes a crowd for a while');
        return true;
      }
      if (msg.k === 'planks_take') { ctx.client.audio.play('rr_pn_planks', { volume: 0.5 }); return true; }
      return false;
    }
    return {
      load: load, apply: apply, draw: draw, here: here, hud: hud, message: message,
      held: function (reason) { return reason === 'ice' ? 'THROUGH THE ICE' : ''; },
      labels: { winch_ice: 'Winching', sledge: 'Taking planks', lay_planks: 'Laying planks' },
      carryName: function (kind) { return kind === 'planks' ? 'a load of planks' : kind; },
      // (a load of them on the shoulder, a couple more than is sensible)
      avatar: function (player, parts, load) {
        if (load !== 'planks') return parts;
        var yaw = player.yaw || 0, p = player.pos, c = Math.cos(yaw), s = Math.sin(yaw);
        for (var i = 0; i < 4; i++) {
          var ox = 1.35 + (i % 2) * 0.5, oy = 4.5 + Math.floor(i / 2) * 0.34, oz = -0.4 + h1(i) * 0.8;
          parts.push({ t: 'box', p: [p[0] + c * ox + s * oz, p[1] + oy, p[2] - s * ox + c * oz], s: [0.95, 0.24, 8.4], c: i % 2 ? '#c4976a' : '#b8845a', r: [0.05, yaw + (h1(i * 3) - 0.5) * 0.06, 0] });
        }
        return parts;
      }
    };
  };

  // ============================================================= rigs
  var Rigs = global.Rigs;
  if (Rigs) {
    var frame = Rigs.frame, child = Rigs.child, point = Rigs.point;

    /* A sheet of sky: a decal and nothing else, printed a hair inside its
       cell of the atlas so its edges never show. */
    var insets = {};
    function sheet(pen, p, pitch, yaw, roll, w, h, dec, up) {
      var d = insets[dec];
      if (!d) {
        var slot = T && T.decal ? T.decal(dec) : null;
        if (!slot) return;
        var pad = 1.2 / ((T.CELL || 128) * (T.GRID || 16));
        d = insets[dec] = { u: slot.u + pad, v: slot.v + pad, s: slot.s - pad * 2 };
      }
      void up;
      pen.r.pushRaw('box', p[0], p[1], p[2], pitch, yaw, roll, w, h, 0.2, [1, 1, 1], -1, 0, 2, 0, d);
    }
    function near(pen, p, r) {
      var e = pen.eye;
      return !e || Math.hypot(p[0] - e[0], p[1] - e[1], p[2] - e[2]) < r;
    }

    /* Where the fox is on its run along the mountains, for the fox itself and
       for the lights its tail strikes: null while it is resting. */
    var FOX = { every: 74, runs: 13 };
    function foxRun(t) {
      var into = mod(t, FOX.every), n = Math.floor(t / FOX.every);
      if (into > FOX.runs) return null;
      var u = into / FOX.runs, back = n % 2 === 1;
      return { u: u, k: Math.sin(Math.PI * clamp(u, 0, 1)), az: back ? lerp(-1.95, -4.25, u) : lerp(-4.25, -1.95, u), dir: back ? -1 : 1 };
    }

    // ---- the night sky: stars, the Milky Way, the moon in its ring, the aurora
    Rigs.register('pn_sky', function (spec) {
      var stars = [], n = 170, i;
      for (i = 0; i < n; i++) {
        var y = 0.03 + 0.95 * Math.pow((i + 0.5) / n, 1.2);
        stars.push({ y: y, a: i * 2.39996, d: 'pn_stars' + (i % 4), roll: h1(i) * TAU, s: 0.8 + h1(i * 3) * 0.4 });
      }
      var R = 840;
      function facing(pen, eye, dir, w, h, dec, roll, dist) {
        var D = dist || R;
        sheet(pen, [eye[0] + dir[0] * D, eye[1] + dir[1] * D, eye[2] + dir[2] * D], Math.asin(dir[1]),
              Math.atan2(-dir[0], -dir[2]), roll || 0, w, h, dec);
      }
      /* One curtain: tiles standing along a wandering line round the sky,
         dealt from the dim, the bright and the very bright, its hem rising
         and falling, its rays reaching up and dropping back. */
      function curtain(pen, eye, t, o, fox) {
        var prev = null, n = o.n;
        for (var i = 0; i <= n; i++) {
          var u = i / n;
          var az = o.a0 + (o.a1 - o.a0) * u + 0.09 * Math.sin(u * 8 + t * 0.1 + o.seed) + 0.035 * Math.sin(u * 21 - t * 0.15);
          // (the hem hangs at one height; it looks higher or lower as the
          // curtain folds nearer or further off, as the real ones do)
          var rr = o.r * (1 - o.arc * Math.sin(Math.PI * u) + 0.2 * Math.sin(u * 7.3 + t * 0.08 + o.seed * 2) + 0.07 * Math.sin(u * 17 - t * 0.12));
          var hh = o.h * (0.62 + 0.24 * Math.sin(u * 9 - t * 0.27 + o.seed) + 0.14 * Math.sin(u * 23 + t * 0.46));
          var hot = 0;
          if (fox) {
            var da = Math.abs(az - fox.az);
            while (da > Math.PI) da = Math.abs(da - TAU);
            hot = Math.max(0, 1 - da / 0.5) * fox.k;
            hh *= 1 + hot * 0.7;
          }
          var q = [eye[0] + Math.sin(az) * rr, eye[1] * 0.35 + o.y, eye[2] + Math.cos(az) * rr, hh, hot];
          if (prev) {
            var dx = q[0] - prev[0], dz = q[2] - prev[2], w = Math.hypot(dx, dz);
            var yaw = Math.atan2(-dz, dx), mx = (q[0] + prev[0]) / 2, mz = (q[2] + prev[2]) / 2, flip = false;
            if (Math.sin(yaw) * (eye[0] - mx) + Math.cos(yaw) * (eye[2] - mz) < 0) { yaw += Math.PI; flip = true; }
            // (stood up straight: tipped to follow the hem, the tiles would open
            // at the top like a fan; the hem is soft enough to hide the steps)
            var h2 = (q[3] + prev[3]) / 2;
            var k = i === 1 ? (flip ? 'R' : 'L') : i === n ? (flip ? 'L' : 'R') : (q[4] > 0.35 ? 2 : [0, 1, 0, 2, 1, 0, 1][(i * 3 + o.deal) % 7]);
            sheet(pen, [mx, (q[1] + prev[1]) / 2 + h2 / 2, mz], 0, yaw, 0, w * 1.006, h2, o.dec + k);
          }
          prev = q;
        }
      }
      var milky = [];
      for (i = 0; i < 16; i++) {
        var a = -1.25 + i * 0.165;                         // along a great circle tipped over the mountains
        var v = [Math.sin(a) * 0.94, Math.cos(a) * 0.8, -0.34 - Math.cos(a) * 0.3 + Math.sin(a) * 0.2];
        var l = Math.hypot(v[0], v[1], v[2]);
        milky.push([v[0] / l, v[1] / l, v[2] / l]);
      }
      return {
        radius: 1e6, at: spec.p,
        draw: function (pen, t) {
          var eye = pen.eye || [0, 10, 0], i;
          for (i = 0; i < milky.length; i++) {
            var m = milky[i], q = milky[Math.min(i + 1, milky.length - 1)], b = milky[Math.max(0, i - 1)];
            if (m[1] < 0.02) continue;
            // rolled to lie along the band
            var yaw = Math.atan2(-m[0], -m[2]), tx = q[0] - b[0], ty = q[1] - b[1], tz = q[2] - b[2];
            var right = tx * Math.cos(yaw) - tz * Math.sin(yaw), pitch = Math.asin(m[1]);
            var upv = tx * Math.sin(pitch) * Math.sin(yaw) + ty * Math.cos(pitch) + tz * Math.sin(pitch) * Math.cos(yaw);
            facing(pen, eye, m, 152, 210, 'pn_milky' + (i % 2), Math.atan2(upv, right), 850);
          }
          for (i = 0; i < stars.length; i++) {
            var s = stars[i], c = Math.sqrt(1 - s.y * s.y);
            facing(pen, eye, [Math.sin(s.a) * c, s.y, Math.cos(s.a) * c], 150 * s.s, 150 * s.s, s.d, s.roll);
          }
          var moon = [-0.489, 0.722, 0.489];
          facing(pen, eye, moon, 620, 620, 'pn_halo', 0, 830);
          facing(pen, eye, moon, 128, 128, 'pn_moon', 0.4, 820);
          // now and then a shooting star
          var slot = Math.floor(t / 7), into = t - slot * 7;
          if (into < 0.7 && h1(slot) > 0.35) {
            var az = h1(slot + 3) * TAU, ey = 0.35 + h1(slot + 5) * 0.4, k = into / 0.7;
            var p0 = [Math.sin(az), ey + 0.25 * (1 - k), Math.cos(az)], p1 = [Math.sin(az + 0.1), ey + 0.25 * (1 - k) + 0.07, Math.cos(az + 0.1)];
            pen.rod([eye[0] + p0[0] * 600, eye[1] + p0[1] * 600, eye[2] + p0[2] * 600],
                    [eye[0] + p1[0] * 600, eye[1] + p1[1] * 600, eye[2] + p1[2] * 600], 2.2, '#dfe8ff', { m: 'neon', a: 0.8 * Math.sin(k * Math.PI) }, 'box');
          }
          var fox = foxRun(t);
          curtain(pen, eye, t, { a0: 1.75, a1: 4.75, n: 60, y: 135, arc: 0.3, r: 640, h: 400, seed: 1.0, dec: 'pn_au', deal: 0 }, fox);
          curtain(pen, eye, t, { a0: 2.3, a1: 5.7, n: 60, y: 300, arc: 0.4, r: 640, h: 360, seed: 5.2, dec: 'pn_ar', deal: 3 }, null);
          curtain(pen, eye, t, { a0: -1.1, a1: 1.6, n: 48, y: 130, arc: 0.25, r: 620, h: 300, seed: 8.7, dec: 'pn_au', deal: 5 }, null);
        }
      };
    });

    // ---------------------------------------------------- the lie of the land
    /* The map's heights on a coarse grid (spec.g of the rigs that need it),
       for whatever has to keep to the ground. */
    function groundAt(g, x, z, fallback) {
      if (!g || !g.h) return fallback === undefined ? 4.5 : fallback;
      var i = clamp(Math.round((x - g.x0) / g.s), 0, g.nx - 1), j = clamp(Math.round((z - g.z0) / g.s), 0, g.nz - 1);
      return g.h[j * g.nx + i];
    }
    function away(pen, x, y, z) {
      var e = pen.eye;
      return e ? Math.hypot(x - e[0], y - e[1], z - e[2]) : 0;
    }
    function players(ctx) { return ctx && ctx.players ? ctx.players() : []; }
    function nearest(ctx, at, r) {
      var best = null, bd = r || 1e9;
      players(ctx).forEach(function (p) {
        var d = Math.hypot(p.pos[0] - at[0], p.pos[1] - at[1], p.pos[2] - at[2]);
        if (d < bd) { bd = d; best = p; }
      });
      return best ? { p: best, d: bd } : null;
    }
    function sound(ctx, name, at, v) { if (ctx && ctx.sound) ctx.sound(name, at, v); }
    function ease(v, want, rate, dt) { return v + (want - v) * (1 - Math.exp(-rate * dt)); }
    function wrap(a) { while (a > Math.PI) a -= TAU; while (a < -Math.PI) a += TAU; return a; }
    function person(pen, f, o) { var M = global.Mannequin; return M && o ? M.draw(pen, f, o) : null; }
    function neon(a) { return a === undefined ? { m: 'neon' } : { m: 'neon', a: a }; }

    // ---- the fox fires: a fox of light running along the mountains; where
    // its tail strikes the snow the aurora leaps up (the sky watches the same
    // clock), and the sparks go on hanging after it has gone
    Rigs.register('pn_fox', function (spec, ctx) {
      var heard = -1;
      function at(eye, az, y, R) { return [eye[0] + Math.sin(az) * R, eye[1] * 0.4 + y, eye[2] + Math.cos(az) * R]; }
      return {
        radius: 1e6, at: spec.p,
        draw: function (pen, t) {
          var eye = pen.eye || [0, 10, 0], run = foxRun(t), R = 560;
          var cyc = Math.floor(t / FOX.every);
          if (run && heard !== cyc) { heard = cyc; if (ctx.sound2d) ctx.sound2d('rr_pn_fox', 0.5); }
          var into = mod(t, FOX.every);
          if (into > FOX.runs + 5) return;
          var back = cyc % 2 === 1;
          function azOf(u) { return back ? lerp(-1.95, -4.25, u) : lerp(-4.25, -1.95, u); }
          function yOf(u) { return 168 + 26 * Math.sin(u * 9.4) + 14 * Math.sin(u * 23); }
          // the sparks its tail has struck: a trail of them, rising and going out
          for (var k = 0; k < 46; k++) {
            var born = (k + 0.5) / 46 * FOX.runs, age = into - born;
            if (age < 0 || age > 4.5) continue;
            var u = born / FOX.runs, f0 = 1 - age / 4.5, lift = age * 26 + 10 * h1(k * 3);
            var p = at(eye, azOf(u) + (h1(k * 7) - 0.5) * 0.03, yOf(u) + 6 + lift, R + 4);
            var c = k % 3 === 0 ? '#e880c8' : (k % 3 === 1 ? '#70e8b0' : '#80d8e8');
            pen.part(frame(p, azOf(u)), 'box', [0, 0, 0], [3.2 + 5 * f0, 14 + 46 * f0 * h1(k), 1.5], c, neon(0.55 * f0));
          }
          if (!run) return;
          var az = run.az, y = yOf(run.u), S = 7.5, fade = Math.min(1, run.k * 2.6);
          // side on to us: +z the way it runs
          var ahead = at(eye, azOf(Math.min(1, run.u + 0.01)), yOf(Math.min(1, run.u + 0.01)), R), here = at(eye, az, y, R);
          var yaw = Math.atan2(ahead[0] - here[0], ahead[2] - here[2]), pitch = -Math.atan2(ahead[1] - here[1], Math.hypot(ahead[0] - here[0], ahead[2] - here[2]));
          var g = t * 9.5, stretch = Math.sin(g), hop = Math.abs(Math.sin(g)) * 2.2;
          var F = child({ p: [here[0], here[1] + hop * S * 0.3, here[2]], r: Rigs.rot(0, yaw, 0), s: S }, [0, 0, 0], pitch + stretch * 0.09, 0, 0);
          var G = '#5cdca0', W = '#b8f8dc', P = '#e078c0';
          pen.part(F, 'box', [0, 2.7, 0.2], [1.5, 1.6, 4.4], G, neon(0.72 * fade));
          pen.part(F, 'box', [0, 2.9, 2.0], [1.7, 1.8, 1.6], W, neon(0.72 * fade));
          var H = child(F, [0, 3.7, 3.4], -0.15 - stretch * 0.08, 0, 0);
          pen.part(H, 'box', [0, 0, 0.3], [1.5, 1.3, 1.6], G, neon(0.85 * fade));
          pen.part(H, 'box', [0, -0.3, 1.5], [0.7, 0.6, 1.2], W, neon(0.85 * fade));
          for (var s = -1; s <= 1; s += 2) {
            pen.part(H, 'box', [s * 0.5, 1.0, -0.1], [0.4, 1.0, 0.3], P, neon(0.9 * fade));
            var fr = Math.sin(g + (s > 0 ? 0.3 : 0)) * 0.95, hd = -Math.sin(g + (s > 0 ? 0.3 : 0)) * 0.95;
            pen.part(child(F, [s * 0.5, 2.1, 1.9], -fr, 0, 0), 'box', [0, -1.0, 0], [0.45, 2.1, 0.5], G, neon(0.72 * fade));
            pen.part(child(F, [s * 0.5, 2.1, -1.7], -hd, 0, 0), 'box', [0, -1.0, 0], [0.5, 2.1, 0.55], G, neon(0.72 * fade));
          }
          // the tail: long, and lashing down at the snow
          var T0 = child(F, [0, 3.1, -2.0], 0.25 + Math.sin(g * 0.5) * 0.4, Math.sin(g * 0.5 + 1) * 0.3, 0);
          for (var q = 0; q < 5; q++) {
            var w = [0.8, 1.3, 1.6, 1.4, 0.8][q];
            T0 = child(T0, [0, 0, q ? -1.35 : 0], 0.1 + Math.sin(g * 0.5 - q * 0.6) * 0.16, 0, 0);
            pen.part(T0, 'box', [0, 0, -0.75], [w, w, 1.6], q > 2 ? P : (q > 1 ? W : G), neon((0.8 - q * 0.06) * fade));
          }
        }
      };
    });

    // ---- the air: diamond dust sparkling round you, the snow running along
    // the ground on the wind in long low streamers
    Rigs.register('pn_air', function (spec, ctx) {
      var dust = [], i, roofed = false, looked = -10;
      for (i = 0; i < 70; i++) dust.push([h1(i) * 56 - 28, h1(i * 3) * 24 - 7, h1(i * 5) * 56 - 28, h1(i * 7) * TAU, 0.6 + h1(i * 11) * 0.8]);
      var g = spec.g;
      return {
        radius: 1e6, at: spec.p,
        draw: function (pen, t) {
          var e = pen.eye || [0, 10, 0];
          if (t - looked > 0.5) {
            looked = t;
            var ph = ctx.physics ? ctx.physics() : null;
            roofed = e[1] < 0.5 || !!(ph && ph.rayDistance && ph.rayDistance([e[0], e[1] + 1, e[2]], [0, 1, 0], 60) < 58);
          }
          if (roofed) return;
          for (var i = 0; i < dust.length; i++) {
            var d = dust[i], x = mod(d[0] + t * 0.9 * d[4] - e[0], 56) - 28, y = mod(d[1] - t * 1.3 * d[4] - e[1], 26) - 8, z = mod(d[2] + t * 0.35 - e[2], 56) - 28;
            var tw = Math.sin(t * 5 * d[4] + d[3]);
            if (tw < 0.1) continue;
            pen.part({ p: [e[0] + x, e[1] + y, e[2] + z], r: Rigs.rot(d[3] + t, t * 1.3 + d[3], 0), s: 1 }, 'box', [0, 0, 0], [0.09, 0.09, 0.09],
                     i % 5 === 0 ? '#ffd8a0' : '#dff4ff', neon(0.35 + 0.6 * tw));
          }
          // streamers: each a chain of low wisps snaking downwind
          if (!g) return;
          var L = 150;
          for (var s = 0; s < 15; s++) {
            var lane = Math.floor(e[2] / 18) * 18 + (s - 7) * 18 + h1(s * 3 + Math.floor(e[2] / 18)) * 9;
            var off = h1(s * 17 + Math.floor(lane)) * L, sp = 26 + 10 * h1(s * 5);
            var hx = mod(off + t * sp - e[0], L) - L / 2;
            for (var q = 0; q < 6; q++) {
              var wx = e[0] + hx - q * 4.6, wz = lane + Math.sin(wx * 0.05 + t * 0.7 + s) * 4;
              if (Math.abs(wx - e[0]) > L / 2) continue;
              var gy = groundAt(g, wx, wz, 0);
              if (gy < 0.5 || Math.abs(gy - e[1]) > 45) continue;
              var a = 0.3 * (1 - q / 6) * (1 - Math.abs(wx - e[0]) / (L / 2));
              if (a < 0.03) continue;
              pen.part(frame([wx, gy + 0.4 + 0.3 * Math.sin(t * 3 + q + s), wz], Math.PI / 2 + Math.cos(wx * 0.05 + t * 0.7 + s) * 0.2), 'box', [0, 0, 0],
                       [0.5 + 0.12 * q, 0.16 + 0.08 * q, 5.2], '#e8f6ff', { a: a });
            }
          }
        }
      };
    });

    // ---- the lights in the ice: rounds of green and violet drifting over the
    // level places under the aurora.  Each lies on whatever ground is under its
    // middle, and only where that ground is level right across it
    Rigs.register('pn_sheen', function (spec) {
      var g = spec.g, cell = 34, flatAt = {};
      function level(x, z, r) {
        var y = groundAt(g, x, z, 0);
        if (y < 1) return 0;
        for (var k = 0; k < 8; k++) if (Math.abs(groundAt(g, x + Math.cos(k * TAU / 8) * r, z + Math.sin(k * TAU / 8) * r, 0) - y) > 0.3) return 0;
        return y;
      }
      return {
        radius: 1e6, at: spec.p,
        draw: function (pen, t) {
          var e = pen.eye || [0, 10, 0];
          if (!g || e[1] < 1) return;
          var i0 = Math.floor(e[0] / cell), j0 = Math.floor(e[2] / cell);
          for (var i = i0 - 5; i <= i0 + 5; i++) {
            for (var j = j0 - 5; j <= j0 + 5; j++) {
              var key = i + ',' + j, f = flatAt[key];
              if (f === undefined) f = flatAt[key] = level((i + 0.5) * cell, (j + 0.5) * cell, 15);
              if (!f) continue;
              var n = i * 13.1 + j * 7.7, lit = Math.sin(t * 0.21 + n) * 0.6 + Math.sin(t * 0.13 + n * 2.3) * 0.4;
              if (lit < 0.05) continue;
              var x = (i + 0.5) * cell + Math.sin(t * 0.11 + n) * 4, z = (j + 0.5) * cell + Math.cos(t * 0.09 + n * 1.7) * 4, d = 12 + 20 * Math.min(1, lit * 1.3);
              pen.part(frame([x, f + 0.05, z], 0), 'cyl', [0, 0, 0], [d, 0.02, d * 0.8], '#ffffff', { m: 'neon', a: -1, dec: (i * 3 + j * 5 & 3) === 1 ? 'pn_sheen1' : 'pn_sheen0', dw: 1 });
            }
          }
        }
      };
    });

    // ---- smoke from every chimney, steam off every pool
    Rigs.register('pn_smoke', function (spec) {
      var pts = spec.pts || [];
      return {
        radius: 1e6, at: spec.p,
        draw: function (pen, t) {
          for (var i = 0; i < pts.length; i++) {
            var q = pts[i], d = away(pen, q[0], q[1], q[2]);
            if (d > 330) continue;
            var s0 = q[3] || 1, n = d < 140 ? 7 : 4;
            for (var k = 0; k < n; k++) {
              var u = mod(t * 0.13 + k / n + h1(i * 3) * 0.7, 1), lean = u * u * 13 * s0;
              var s = (0.9 + u * 3.6) * s0;
              pen.part(frame([q[0] + lean + Math.sin(t * 0.8 + k * 2 + i) * 0.5, q[1] + u * 17 * s0, q[2] + lean * 0.25], u * 2 + k), 'box', [0, 0, 0],
                       [s, s * 0.85, s], u < 0.25 ? '#b8a8b0' : '#a8b8d8', { a: 0.5 * (1 - u) * Math.min(1, u * 8) });
            }
          }
        }
      };
    });
    Rigs.register('pn_steam', function (spec) {
      var pts = spec.pts || [];
      return {
        radius: 1e6, at: spec.p,
        draw: function (pen, t) {
          for (var i = 0; i < pts.length; i++) {
            var q = pts[i], d = away(pen, q[0], q[1], q[2]);
            if (d > 260) continue;
            var n = d < 120 ? 9 : 5, s0 = q[3] || 1;
            for (var k = 0; k < n; k++) {
              var u = mod(t * 0.17 + k / n + h1(i * 7 + k), 1);
              var s = (1.2 + u * 4.4) * s0;
              pen.part(frame([q[0] + Math.sin(k * 2.3 + i) * 4.4 * s0 + u * 4 + Math.sin(t * 0.6 + k) * 0.7, q[1] + 0.3 + u * 11 * s0,
                              q[2] + Math.cos(k * 1.7 + i) * 3 * s0 + u * 1.2], k + u), 'box', [0, 0, 0], [s, s * 0.7, s], '#d8f2f6',
                       { a: 0.34 * (1 - u) * Math.min(1, u * 5) });
            }
          }
        }
      };
    });

    // ---- strings of lights from post to post
    var BULBS = ['#e0a048', '#d86048', '#48b890', '#e0a048', '#58a8d8', '#d868a8'];
    function string(pen, a, b, t, n, sag, col, r) {
      var last = null, sway = Math.sin(t * 0.9 + a[0] * 0.1) * 0.35;
      for (var i = 0; i <= n; i++) {
        var u = i / n, bow = Math.sin(u * Math.PI);
        var p = [lerp(a[0], b[0], u), lerp(a[1], b[1], u) - bow * sag, lerp(a[2], b[2], u) + sway * bow];
        if (last) pen.rod(last, p, 0.07, '#2a2636', null, 'box');
        if (i && i < n) pen.part(frame([p[0], p[1] - 0.4, p[2]], 0), 'box', [0, 0, 0], [r, r * 1.3, r], col[i % col.length], neon());
        last = p;
      }
    }
    Rigs.register('pn_strings', function (spec) {
      var runs = spec.runs || [];
      return {
        radius: 1e6, at: spec.p,
        draw: function (pen, t) {
          for (var i = 0; i < runs.length; i++) {
            var a = runs[i][0], b = runs[i][1], d = away(pen, (a[0] + b[0]) / 2, a[1], (a[2] + b[2]) / 2);
            if (d > 360) continue;
            var L = flat(a, b);
            string(pen, a, b, t, d < 160 ? Math.max(6, Math.round(L / 2.8)) : Math.max(4, Math.round(L / 6)), Math.min(3.4, L * 0.06), BULBS, d < 160 ? 0.5 : 0.8);
          }
        }
      };
    });

    // ---- pennants on stakes, the thin ice's black and yellow among them, and
    // the lines of flags across the Sisters
    Rigs.register('pn_pennants', function (spec) {
      var pts = spec.pts || [];
      return {
        radius: 1e6, at: spec.p,
        draw: function (pen, t) {
          for (var i = 0; i < pts.length; i++) {
            var q = pts[i];
            if (away(pen, q[0], q[1], q[2]) > 210) continue;
            var f = frame([q[0], q[1], q[2]], Math.PI / 2 + Math.sin(t * 0.7 + i) * 0.25);
            var a = child(f, [0, -0.5, 0.1], 0, Math.sin(t * 7 + i) * 0.22, 0);
            pen.part(a, 'box', [0, 0, 0.6], [0.06, 1.0, 1.2], q[3]);
            pen.part(child(a, [0, 0, 1.2], 0, Math.sin(t * 7 + i - 1) * 0.35, 0), 'box', [0, 0, 0.45], [0.06, 0.6, 0.9], q[3]);
          }
        }
      };
    });
    Rigs.register('pn_flags', function (spec) {
      var runs = spec.runs || [], C = ['#d8302a', '#f2a92a', '#17a396', '#f8f9ff', '#2a66d8'];
      return {
        radius: 1e6, at: spec.p,
        draw: function (pen, t) {
          for (var r = 0; r < runs.length; r++) {
            var a = runs[r][0], b = runs[r][1], n = runs[r][2] || 12;
            if (away(pen, a[0], a[1], a[2]) > 300) continue;
            var last = null;
            for (var i = 0; i <= n; i++) {
              var u = i / n, p = [lerp(a[0], b[0], u) + 0.5 * Math.sin(t * 1.1 + r) * Math.sin(u * Math.PI), lerp(a[1], b[1], u) - Math.sin(u * Math.PI) * 2.2, lerp(a[2], b[2], u)];
              if (last) pen.rod(last, p, 0.08, '#d8c8b0', null, 'box');
              if (i && i < n) {
                var f = child(frame(p, Math.atan2(b[0] - a[0], b[2] - a[2])), [0, 0, 0], 0, 0, 0.5 + 0.35 * Math.sin(t * 4.4 + i * 1.3 + r));
                pen.part(f, 'box', [0, -0.85, 0], [0.06, 1.6, 1.3], C[(i + r) % 5]);
              }
              last = p;
            }
          }
        }
      };
    });

    // ---- open fires: logs, flames in blocks, sparks going up
    Rigs.register('pn_fires', function (spec) {
      var pts = spec.pts || [];
      return {
        radius: 1e6, at: spec.p,
        draw: function (pen, t) {
          for (var i = 0; i < pts.length; i++) {
            var q = pts[i], s = q[3] || 1;
            if (away(pen, q[0], q[1], q[2]) > 220) continue;
            for (var l = 0; l < 3; l++) pen.part(frame([q[0], q[1] + 0.35, q[2]], l * 1.05 + 0.3), 'box', [0, 0, 0], [0.6 * s, 0.6 * s, 3.0 * s], '#4a2c1e');
            for (var k = 0; k < 7; k++) {
              var u = mod(t * 1.5 + k / 7, 1), w = (1.5 - u * 1.2) * s;
              pen.part(frame([q[0] + Math.sin(k * 2.4) * 0.6 * s, q[1] + 0.5 + u * 3.2 * s, q[2] + Math.cos(k * 1.9) * 0.6 * s], t * 2 + k), 'box', [0, 0, 0], [w, w * 1.3, w],
                       u < 0.35 ? '#e8b848' : (u < 0.7 ? '#d8702a' : '#b8401e'), neon(0.95 - u * 0.5));
            }
            for (k = 0; k < 6; k++) {
              var v = mod(t * 0.5 + k / 6 + i * 0.2, 1);
              pen.part(frame([q[0] + Math.sin(k * 4 + t) * v * 1.6, q[1] + 2 + v * 9 * s, q[2] + Math.cos(k * 3 + t * 0.8) * v * 1.6], k), 'box', [0, 0, 0], [0.14, 0.14, 0.14], '#e89038', neon(1 - v));
            }
          }
        }
      };
    });

    // ---- the Patience dressed overall, her ensign, the rags of her canvas
    // breathing on the yards
    Rigs.register('pn_ship', function (spec) {
      var dress = spec.dress || [], rags = spec.rags || [], en = spec.ensign;
      return {
        radius: 160, at: dress.length ? dress[Math.floor(dress.length / 2)] : spec.p,
        draw: function (pen, t) {
          var i, close = away(pen, spec.p[0], spec.p[1], spec.p[2]) < 330;
          for (i = 0; i + 1 < dress.length; i++) {
            string(pen, dress[i], dress[i + 1], t, close ? Math.round(flat(dress[i], dress[i + 1]) / 3.4 + 4) : 10, 2.6, ['#e0a048', '#e0a048', '#d8d8e8'], close ? 0.62 : 1.1);
          }
          if (en) {
            var F = child(frame(en, 0.3), [0, 0, 0], 0, Math.PI - 0.5, 0), C = ['#d8302a', '#d8302a', '#f8f9ff', '#d8302a', '#d8302a'];
            for (i = 0; i < 5; i++) {
              F = child(F, [0, 0, i ? 1.1 : 0.2], 0.03, Math.sin(t * 5 - i * 0.8) * 0.28, 0);
              pen.part(F, 'box', [0, 1.2, 0.55], [0.08, 2.8, 1.14], C[i]);
              if (i !== 2) pen.part(F, 'box', [0, 1.2, 0.55], [0.1, 0.7, 1.15], '#f8f9ff');
            }
          }
          for (i = 0; i < rags.length; i++) {
            var r = rags[i], cols = 5, w = r[3] / cols;
            for (var c = 0; c < cols; c++) {
              var x = r[0] - r[3] / 2 + (c + 0.5) * w, len = r[4] * (0.5 + 0.5 * h1(i * 7 + c * 3)), A = frame([x, r[1], r[2]], 0);
              for (var k = 0; k < 3; k++) {
                A = child(A, [0, k ? -len / 3 : 0, 0], 0.1 + Math.sin(t * 1.4 + i * 2 + c * 0.7 - k * 0.8) * 0.16, 0, 0);
                pen.part(A, 'box', [0, -len / 6, 0], [w * (k === 2 ? 0.7 : 1.01), len / 3 + 0.08, 0.14], (c + k) % 2 ? '#e8dcc4' : '#d8cbb2');
              }
            }
          }
        }
      };
    });

    // ---- the lighthouse's two beams going round over the ice
    Rigs.register('pn_beam', function (spec) {
      return {
        radius: 400,
        draw: function (pen, t) {
          var F = frame(spec.p, t * 0.42);
          for (var s = -1; s <= 1; s += 2) {
            for (var k = 0; k < 3; k++) {
              var L = [70, 130, 210][k], w = [5, 10, 17][k];
              pen.part(child(F, [0, 0, 0], 0.035, s > 0 ? 0 : Math.PI, 0), 'box', [0, 0, L / 2 + 2], [w, w * 0.5, L], '#e8c878', neon(0.055));
            }
            pen.part(child(F, [0, 0, 0], 0, s > 0 ? 0 : Math.PI, 0), 'box', [0, 0, 2.45], [2.6, 3.2, 0.3], '#fff2c8', neon());
          }
        }
      };
    });

    // ========================================================== the animals
    // (all of them in blocks)
    /* A road for something to run along: points [x, y, z], once round and
       back to the start with ``loop``. */
    function Road(pts, loop) {
      this.pts = loop ? pts.concat([pts[0]]) : pts;
      this.cum = [0];
      for (var i = 0; i + 1 < this.pts.length; i++) this.cum.push(this.cum[i] + flat(this.pts[i], this.pts[i + 1]));
      this.length = this.cum[this.cum.length - 1] || 1;
      this.loop = !!loop;
    }
    Road.prototype.at = function (d) {
      d = this.loop ? mod(d, this.length) : clamp(d, 0, this.length);
      var lo = 0, hi = this.cum.length - 1;
      while (hi - lo > 1) { var m = (lo + hi) >> 1; if (this.cum[m] <= d) lo = m; else hi = m; }
      var a = this.pts[lo], b = this.pts[hi], f = (d - this.cum[lo]) / Math.max(0.01, this.cum[hi] - this.cum[lo]);
      return [lerp(a[0], b[0], f), lerp(a[1], b[1], f), lerp(a[2], b[2], f), Math.atan2(b[0] - a[0], b[2] - a[2])];
    };

    var DOGS = [['#565e7c', '#f4f6fc'], ['#a87a4e', '#fbf0dc'], ['#343850', '#e8eefa'], ['#c8d0e4', '#ffffff'], ['#7a5a48', '#f4ead8']];
    /* A husky: running (``run`` its stride's phase), sat, lying curled, or
       sat with its nose to the sky. */
    function husky(pen, F, o) {
      var c = DOGS[(o.k || 0) % DOGS.length], C = c[0], W = c[1], fur = { dec: 'pn_fur', dw: 1 }, s;
      var B, headUp = o.howl || 0, close = pen.near !== false;
      if (o.lie) {
        B = child(F, [0, 0.62, 0], 0, 0, 0);
        pen.part(B, 'box', [0, 0, 0], [1.25, 1.1, 2.3], C, fur);
        pen.part(B, 'box', [0.45, -0.2, 0.9], [0.4, 0.5, 1.4], W);
        pen.part(B, 'box', [0.5, 0.0, -1.0], [0.9, 0.6, 1.0], C, { ry: 0.9 });
        head(child(B, [0.35, 0.35, 1.25], 0.25 + 0.03 * Math.sin(o.t * 1.6), 0.7, 0));
        return;
      }
      if (o.sit) {
        B = child(F, [0, 1.5, 0], -0.72, 0, 0);
        pen.part(B, 'box', [0, 0, 0], [1.05, 1.1, 2.1], C, fur);
        pen.part(B, 'box', [0, 0.05, 0.75], [1.2, 1.25, 0.9], C, fur);
        pen.part(B, 'box', [0, -0.5, 0.3], [0.8, 0.25, 1.5], W);
        pen.part(F, 'box', [0, 0.55, -0.7], [1.3, 1.1, 1.3], C, fur);
        for (s = -1; s <= 1; s += 2) {
          pen.part(F, 'box', [s * 0.34, 0.75, 0.72], [0.32, 1.5, 0.34], W);
          pen.part(F, 'box', [s * 0.55, 0.2, 0.1], [0.36, 0.4, 1.1], W);
        }
        var wag = Math.sin(o.t * 9) * 0.4 * (o.glad || 0);
        pen.part(child(F, [0, 0.4, -1.3], 0.9, wag, 0), 'box', [0, 0, -0.5], [0.36, 0.36, 1.1], C);
        head(child(F, [0, 2.75, 0.85], -0.05 - headUp * 1.05, (o.turn || 0) * (1 - headUp), 0));
        return;
      }
      var g = o.run || 0, a = o.amp === undefined ? 0.75 : o.amp;
      B = child(F, [0, 1.85 + Math.abs(Math.sin(g)) * 0.16 * a, 0], Math.sin(g) * 0.07 * a, 0, 0);
      pen.part(B, 'box', [0, 0, -0.1], [1.0, 1.05, 2.3], C, fur);
      pen.part(B, 'box', [0, 0.04, 0.85], [1.16, 1.22, 0.95], C, fur);
      pen.part(B, 'box', [0, -0.52, 0], [0.8, 0.22, 2.0], W);
      if (o.harness) { pen.part(B, 'box', [0, 0.04, 0.55], [1.2, 1.26, 0.2], '#d8302a'); pen.part(B, 'box', [0, 0.6, -0.3], [0.2, 0.08, 1.8], '#d8302a'); }
      for (s = -1; s <= 1; s += 2) {
        for (var e = -1; e <= 1; e += 2) {
          var sw = Math.sin(g + (e > 0 ? 0 : 2.6) + s * 0.35) * a;
          var L = child(B, [s * 0.36, -0.4, e * 0.85], sw, 0, 0);
          pen.part(L, 'box', [0, -0.4, 0], [0.36, 0.9, 0.42], C);
          pen.part(child(L, [0, -0.75, 0], e > 0 ? Math.max(0, -sw) : -Math.max(0, sw) * 0.6, 0, 0), 'box', [0, -0.3, 0], [0.28, 0.75, 0.32], W);
        }
      }
      if (close) {
        var T0 = child(B, [0, 0.45, -1.2], 0.9, Math.sin(o.t * 8 + g) * 0.2, 0);
        pen.part(T0, 'box', [0, 0.05, -0.35], [0.34, 0.34, 0.8], C);
        pen.part(child(T0, [0, 0.05, -0.7], 1.1, 0, 0), 'box', [0, 0, -0.32], [0.4, 0.4, 0.8], W);
      }
      head(child(B, [0, 0.62, 1.4], -0.05 - Math.sin(g) * 0.08 * a - headUp, o.turn || 0, 0));

      function head(H) {
        pen.part(H, 'box', [0, 0.2, 0.15], [0.96, 0.86, 0.95], C);
        pen.part(H, 'box', [0, 0.02, 0.56], [0.82, 0.52, 0.2], W);
        pen.part(H, 'box', [0, 0.02, 0.95], [0.42, 0.36, 0.62], W);
        pen.part(H, 'box', [0, 0.14, 1.28], [0.2, 0.16, 0.08], '#1c1e28');
        for (var q = -1; q <= 1; q += 2) {
          pen.part(H, 'box', [q * 0.3, 0.78, 0.0], [0.28, 0.44, 0.18], C);
          if (close) pen.part(H, 'box', [q * 0.25, 0.32, 0.64], [0.15, 0.13, 0.05], '#7ad8ff', neon());
        }
        if (headUp > 0.5) pen.part(H, 'box', [0, -0.22, 0.95], [0.3, 0.16, 0.5], '#7a2a3a');
        else if (o.pant && close) pen.part(H, 'box', [0.05, -0.24, 1.1], [0.18, 0.08, 0.4], '#e88a9a');
      }
    }

    // ---- the dogs at their kennels: on the roofs, some curled up, some sat
    // up, and every so often one starts and they all throw their heads back
    Rigs.register('pn_dogs', function (spec, ctx) {
      var pts = spec.pts || [], sang = -1;
      return {
        radius: 60, blocks: true, at: spec.p,
        draw: function (pen, t) {
          var every = 41, cyc = Math.floor(t / every), into = t - cyc * every, song = into < 9;
          if (song && sang !== cyc && into > 0.5) { sang = cyc; sound(ctx, 'rr_pn_howl', spec.p, 0.8); }
          for (var i = 0; i < pts.length; i++) {
            var q = pts[i], F = frame([q[0], q[1], q[2]], q[3]), n = nearest(ctx, q, 16), up = song ? smooth((into - i * 0.45) / 0.8) * smooth((8.6 - into) / 0.8) : 0;
            var o = { k: q[4], t: t + i, howl: up };
            if (n) {
              var yaw = wrap(Math.atan2(n.p.pos[0] - q[0], n.p.pos[2] - q[2]) - q[3]);
              o.sit = true; o.glad = 1; o.turn = clamp(yaw, -1.2, 1.2) * (1 - up);
            } else if (song || q[4] % 3) { o.sit = true; o.turn = Math.sin(t * 0.3 + i * 2) * 0.7; } else o.lie = true;
            husky(pen, F, o);
          }
        }
      };
    });

    // ---- a dog team out for a run: three pairs and a leader, the sled
    // bouncing after them, the musher riding the runners
    Rigs.register('pn_team', function (spec, ctx) {
      var road = new Road(spec.pts || [[0, 0, 0], [1, 0, 0]], true), V = 13, barked = -10;
      return {
        radius: 1e6, at: spec.p,
        draw: function (pen, t) {
          var d = t * V, lead = road.at(d + 21);
          if (away(pen, lead[0], lead[1], lead[2]) > 340) return;
          var last = null, i, near2 = away(pen, lead[0], lead[1], lead[2]) < 120;
          if (near2 && t - barked > 9) { barked = t; sound(ctx, 'rr_pn_bark', lead, 0.7); }
          pen.blocks = true;
          for (i = 0; i < 7; i++) {
            var row = i === 0 ? 0 : Math.ceil(i / 2), side = i === 0 ? 0 : (i % 2 ? -1 : 1);
            var q = road.at(d + 21 - row * 4.2), y = (q[1] + road.at(d + 23 - row * 4.2)[1] + road.at(d + 19 - row * 4.2)[1]) / 3;
            var F = child(frame([q[0], y, q[2]], q[3]), [side * 1.05, 0, 0], 0, 0, 0);
            husky(pen, F, { run: t * 11 + i * 1.3, k: i, t: t, harness: true, pant: true });
            var c = point(F, [0, 1.8, -1.2]);
            if (last && i % 2) pen.rod(last, [q[0], y + 1.7, q[2]], 0.08, '#d8302a', null, 'box');
            if (i % 2 || i === 0) last = [q[0], y + 1.7, q[2]];
            pen.rod(c, [q[0] - Math.sin(q[3]) * 1.6, y + 1.6, q[2] - Math.cos(q[3]) * 1.6], 0.06, '#d8302a', null, 'box');
          }
          pen.blocks = false;
          var s = road.at(d), sy = (s[1] + road.at(d + 3)[1] + road.at(d - 3)[1]) / 3, hop = Math.abs(Math.sin(t * 5.1)) * 0.14;
          if (last) pen.rod(last, [s[0] + Math.sin(s[3]) * 4, sy + 0.9, s[2] + Math.cos(s[3]) * 4], 0.08, '#d8302a', null, 'box');
          var G = child(frame([s[0], sy + hop, s[2]], s[3]), [0, 0, 0], (sy - road.at(d + 4)[1]) * 0.12, 0, 0);
          for (var k = -1; k <= 1; k += 2) {
            pen.part(G, 'box', [k * 1.0, 0.16, 0], [0.24, 0.3, 8.0], '#6a4026');
            pen.part(G, 'box', [k * 1.0, 1.6, -2.6], [0.2, 2.8, 0.2], '#6a4026');
            pen.part(G, 'box', [k * 1.0, 0.7, 1.4], [0.2, 0.9, 0.2], '#6a4026');
          }
          pen.part(G, 'box', [0, 1.05, 0.7], [2.3, 0.24, 5.6], '#b8845a');
          pen.part(G, 'box', [0, 1.9, 0.6], [2.0, 1.5, 4.2], '#2a66d8');
          pen.part(G, 'box', [0, 2.7, 0.6], [2.1, 0.16, 4.3], '#f8f9ff');
          pen.part(G, 'box', [0, 3.0, -2.6], [2.3, 0.24, 0.24], '#6a4026');
          var M = global.Mannequin;
          if (M) person(pen, child(G, [0, 0.3, -3.4], 0, 0, 0), { lean: 0.18, aimL: [0.9, 0.9, 1.0], aimR: [-0.9, 0.9, 1.0], hat: fur, hatColour: '#c8a07a', kit: [{ k: 'scarf', c: '#d8302a' }], t: t });
          // the snow they throw up
          for (k = 0; k < 8; k++) {
            var u = mod(t * 1.8 + k / 8, 1), b = road.at(d - 3 - u * 7);
            pen.part(frame([b[0] + Math.sin(k * 5) * 1.6, b[1] + 0.4 + u * 1.8, b[2] + Math.cos(k * 3) * 1.6], k), 'box', [0, 0, 0], [0.5 + u, 0.4 + u * 0.6, 0.5 + u], '#eef8ff', { a: 0.5 * (1 - u) });
          }
        }
      };
    });

    /* A fur hat, ear flaps down. */
    function fur(pen, top, o) {
      var c = o.hatColour || '#a8886a';
      pen.part(top, 'rbox', [0, 0.02, 0], [1.72, 0.62, 1.66], c);
      pen.part(top, 'rbox', [0, 0.4, -0.04], [1.5, 0.5, 1.44], '#5a4634');
      pen.part(top, 'rbox', [0, 0.12, 0.72], [1.5, 0.5, 0.3], c);
      pen.part(top, 'rbox', [0.82, -0.5, -0.04], [0.26, 0.9, 0.86], c);
      pen.part(top, 'rbox', [-0.82, -0.5, -0.04], [0.26, 0.9, 0.86], c);
    }

    // ---- the reindeer in the herders' corral
    var REIN = ['#9a8a7c', '#b8aa9a', '#7a6a5e', '#d8cfc4', '#8a7868'];
    Rigs.register('pn_herd', function (spec, ctx) {
      var Fa = global.Fauna;
      if (!Fa || !Fa.Herd) return null;
      return Fa.Herd(spec, ctx, { kinds: ['deer'], n: spec.n || 9, y: spec.p[1], area: spec.area, spread: 15, pace: 0.9,
                                  look: function (i) { return { coat: REIN[i % REIN.length] }; } });
    });

    /* A white bear (``s`` 1) or a cub: walking, or up on its hind legs. */
    function bear(pen, F, o) {
      var W = '#f0f2fb', D = '#dfe4f4', f = { dec: 'pn_fur', dw: 1 }, k = o.rear || 0, g = o.walk || 0, a = o.amp === undefined ? 0.4 : o.amp, s;
      var B = child(F, [0, 2.7 + k * 0.5, -1.7], -k * 1.2 + Math.sin(g * 2) * 0.02, 0, Math.sin(g) * 0.04 * a);
      pen.part(B, 'box', [0, 0.35, 1.5], [2.9, 2.7, 5.2], W, f);
      pen.part(B, 'box', [0, 0.95, 2.7], [2.7, 2.2, 2.2], W, f);
      pen.part(B, 'box', [0, 0.3, -1.3], [2.5, 2.3, 1.0], W, f);
      pen.part(B, 'box', [0, 0.9, -1.95], [0.6, 0.5, 0.4], D);
      var N = child(B, [0, 1.0, 3.9], 0.35 + k * 0.9 + (o.nod || 0), (o.turn || 0) * 0.5, 0);
      pen.part(N, 'box', [0, 0, 0.6], [1.8, 1.7, 2.0], W, f);
      var H = child(N, [0, 0.1, 1.7], -0.25, (o.turn || 0) * 0.5, 0);
      pen.part(H, 'box', [0, 0.1, 0.4], [1.6, 1.4, 1.5], W, f);
      pen.part(H, 'box', [0, -0.18, 1.45], [0.86, 0.74, 1.0], D);
      pen.part(H, 'box', [0, 0.06, 1.98], [0.5, 0.34, 0.14], '#1c1e28');
      if (o.roar) pen.part(H, 'box', [0, -0.62, 1.3], [0.7, 0.22, 0.9], '#5a1f2c');
      for (s = -1; s <= 1; s += 2) {
        pen.part(H, 'box', [s * 0.62, 0.92, 0.1], [0.46, 0.44, 0.26], D);
        pen.part(H, 'box', [s * 0.42, 0.32, 1.17], [0.18, 0.2, 0.06], '#1c1e28');
        var sw = Math.sin(g + (s > 0 ? 0 : Math.PI)) * a, hd = Math.sin(g + (s > 0 ? Math.PI : 0)) * a;
        var FL = child(B, [s * 0.95, -0.5, 3.0], k ? -0.5 * k - 0.35 * k * Math.sin((o.t || 0) * 5 + s) + sw * (1 - k) + 1.2 * k * 0.4 : sw, 0, 0);
        pen.part(FL, 'box', [0, -1.0, 0], [1.05, 2.5, 1.2], W, f);
        pen.part(FL, 'box', [0, -2.1, 0.25], [1.15, 0.5, 1.6], D);
        var HL = child(F, [s * 0.85, 2.6 + k * 0.4, -1.7], hd * (1 - k), 0, 0);
        pen.part(HL, 'box', [0, -1.15 - k * 0.15, 0], [1.2, 2.5 + k * 0.4, 1.5], W, f);
        pen.part(HL, 'box', [0, -2.35 - k * 0.4, 0.35], [1.25, 0.5, 1.9], D);
      }
    }
    // ---- the bear at the ice edge and her two cubs.  She does not care which
    // company you are with
    Rigs.register('pn_bear', function (spec, ctx) {
      var span = spec.span || 36, x = 0, dir = 1, yaw = Math.PI / 2, rear = 0, turn = 0, g = 0, roared = -20, trail = [];
      return {
        radius: span + 60, blocks: true, at: spec.p,
        update: function (dt, t) {
          var here = [spec.p[0] + x, spec.p[1], spec.p[2]], n = nearest(ctx, here, 58), mad = n && n.d < 27;
          if (n) {
            var want = Math.atan2(n.p.pos[0] - here[0], n.p.pos[2] - here[2]);
            if (mad) yaw += wrap(want - yaw) * Math.min(1, dt * 3);
            turn = ease(turn, mad ? 0 : clamp(wrap(want - yaw), -1.1, 1.1), 3, dt);
          } else turn = ease(turn, Math.sin(t * 0.4) * 0.5, 2, dt);
          rear = ease(rear, mad ? 1 : 0, 3, dt);
          if (mad && t - roared > 6) { roared = t; sound(ctx, 'rr_pn_bear', here, 1); }
          if (!mad) {
            x += dir * dt * 2.3;
            if (x > span) dir = -1; else if (x < -span) dir = 1;
            yaw += wrap((dir > 0 ? Math.PI / 2 : -Math.PI / 2) - yaw) * Math.min(1, dt * 1.6);
            g += dt * 3.1;
          }
          if (!trail.length || Math.abs(trail[trail.length - 1][0] - x) > 0.4) { trail.push([x, yaw]); if (trail.length > 40) trail.shift(); }
        },
        draw: function (pen, t) {
          if (away(pen, spec.p[0], spec.p[1], spec.p[2]) > 380) return;
          bear(pen, frame([spec.p[0] + x, spec.p[1], spec.p[2]], yaw), { walk: g, amp: rear > 0.1 ? 0 : 0.42, rear: smooth(rear), turn: turn, t: t, roar: t - roared < 1.4 });
          for (var c = 0; c < 2; c++) {
            var back = trail[Math.max(0, trail.length - 14 - c * 9)] || [x, yaw], play = Math.max(0, Math.sin(t * 0.5 + c * 3.1)), hop = Math.abs(Math.sin(t * 6 + c)) * 0.7 * play;
            bear(pen, frame([spec.p[0] + back[0], spec.p[1] + hop, spec.p[2] + 3.4 + c * 2.6], back[1] + (rear > 0.4 ? 0 : play * Math.sin(t * 2.4 + c) * 1.2), 0.46),
                 { walk: g * 2 + c, amp: 0.6, rear: rear > 0.4 ? 0.9 * smooth(rear) : play * 0.35, turn: Math.sin(t + c) * 0.6, t: t });
          }
        }
      };
    });

    /* A seal, swimming (or hauled out): a barrel of blocks, a round face. */
    function seal(pen, F, o) {
      var C = o.c || '#7c8cb0', f = { dec: 'pn_mottle', dw: 1 }, w = Math.sin(o.t * 3.4 + (o.k || 0)) * 0.16, s;
      pen.part(F, 'box', [0, 0, 0], [1.6, 1.4, 2.6], C, f);
      pen.part(F, 'box', [0, 0.06, 1.5], [1.45, 1.4, 1.0], C, f);
      var A = child(F, [0, 0, -1.3], w, w, 0);
      pen.part(A, 'box', [0, 0, -0.55], [1.15, 0.95, 1.3], C, f);
      var B = child(A, [0, 0, -1.2], w * 1.6, w * 1.4, 0);
      for (s = -1; s <= 1; s += 2) {
        pen.part(child(B, [s * 0.3, 0, 0], 0, s * 0.35, 0), 'box', [0, 0, -0.55], [0.55, 0.16, 1.1], '#5a688c');
        pen.part(child(F, [s * 0.75, -0.35, 0.9], 0.2, 0, s * (0.5 + 0.5 * Math.sin(o.t * 2.6 + (o.k || 0)))), 'box', [s * 0.5, 0, -0.1], [1.1, 0.16, 0.7], '#5a688c');
      }
      var H = child(F, [0, 0.35, 2.3], o.nod || 0, o.turn || 0, 0);
      pen.part(H, 'box', [0, 0, 0.1], [1.2, 1.15, 1.1], C, f);
      pen.part(H, 'box', [0, -0.2, 0.75], [0.7, 0.5, 0.36], '#c4cee6');
      pen.part(H, 'box', [0, -0.02, 0.95], [0.24, 0.16, 0.08], '#1c1e28');
      for (s = -1; s <= 1; s += 2) {
        pen.part(H, 'box', [s * 0.34, 0.16, 0.66], [0.28, 0.32, 0.08], '#12141e');
        pen.part(H, 'box', [s * 0.4, 0.24, 0.71], [0.08, 0.08, 0.02], '#ffffff', neon());
        pen.part(H, 'box', [s * 0.55, -0.2, 0.86], [0.5, 0.03, 0.03], '#e8eefc', { rz: s * 0.15 });
      }
    }
    function narwhal(pen, F, o) {
      var C = '#a8b4cc', f = { dec: 'pn_mottle', dw: 1 }, w = Math.sin(o.t * 2.0 + o.k) * 0.14, s;
      pen.part(F, 'box', [0, 0, 0], [2.3, 2.1, 4.4], C, f);
      pen.part(F, 'box', [0, 0.05, 2.7], [2.0, 1.9, 1.5], C, f);
      pen.part(F, 'box', [0, 0.35, 3.6], [1.5, 1.2, 0.7], C, f);
      pen.part(F, 'box', [0, -0.75, 0.6], [1.7, 0.7, 5.0], '#e4eaf6');
      for (var k = 0; k < 6; k++) pen.part(F, 'box', [0.24, -0.1, 4.4 + k * 0.95], [0.34 - k * 0.04, 0.34 - k * 0.04, 1.0], k % 2 ? '#f6ecd0' : '#e4d6b0', { rz: k * 0.6 });
      for (s = -1; s <= 1; s += 2) {
        pen.part(F, 'box', [s * 1.02, 0.2, 2.9], [0.06, 0.26, 0.26], '#12141e');
        pen.part(child(F, [s * 1.0, -0.6, 1.3], 0, s * 0.5, s * 0.4 + w), 'box', [s * 0.6, 0, -0.2], [1.4, 0.2, 0.9], '#7c88a8');
      }
      var A = child(F, [0, 0, -2.2], w, 0, 0);
      pen.part(A, 'box', [0, 0, -0.8], [1.5, 1.4, 1.9], C, f);
      var B = child(A, [0, 0, -1.7], w * 1.8, 0, 0);
      pen.part(B, 'box', [0, 0, -0.7], [0.8, 0.7, 1.5], C, f);
      pen.part(child(B, [0, 0, -1.4], w * 1.6, 0, 0), 'box', [0, 0, -0.5], [3.4, 0.22, 1.2], '#7c88a8');
    }
    function school(pen, at, t, seed, n, R, c) {
      for (var i = 0; i < n; i++) {
        var u = t * 0.35 + seed + i * 0.045 + 0.02 * Math.sin(i * 7), a = u * TAU * 0.5;
        var x = at[0] + Math.sin(a) * R[0] + (h1(i * 3 + seed) - 0.5) * 3, z = at[2] + Math.sin(a * 2 + 0.6) * R[2] * 0.6 + (h1(i * 5 + seed) - 0.5) * 3;
        var y = at[1] + Math.sin(a * 1.3) * R[1] + (h1(i * 9) - 0.5) * 2;
        var yaw = Math.atan2(Math.cos(a) * R[0], Math.cos(a * 2 + 0.6) * R[2] * 1.2);
        var F = frame([x, y, z], yaw + Math.sin(t * 9 + i) * 0.12);
        pen.part(F, 'box', [0, 0, 0], [0.22, 0.5, 1.0], i % 3 ? c : '#f4fbff', i % 3 ? null : neon());
        pen.part(F, 'box', [0, 0, -0.65], [0.08, 0.5, 0.36], c);
      }
    }
    // ---- under the ice: the seals' two tanks either side of the gallery (they
    // come to the glass for anybody walking through), the water under the thin
    // stretches with a narwhal in it, shoals flashing round
    Rigs.register('pn_sealife', function (spec, ctx) {
      var tanks = spec.tanks || [], pools = spec.pools || [], seals = [], called = -20;
      tanks.forEach(function (r, k) {
        for (var i = 0; i < 4; i++) seals.push({ tank: r, side: k, i: i, p: [(r[0] + r[1]) / 2, -7, (r[2] + r[3]) / 2], yaw: 0, pitch: 0, look: 0, turn: 0 });
      });
      return {
        radius: 1e6, at: spec.p,
        update: function (dt, t) {
          var here = players(ctx).filter(function (p) { return p.pos[1] < 0 && Math.abs(p.pos[0] - spec.p[0]) < 13 && Math.abs(p.pos[2] - spec.p[2]) < 66; });
          seals.forEach(function (s) {
            var r = s.tank, w = (r[1] - r[0]) / 2 - 3, d = (r[3] - r[2]) / 2 - 4, cx = (r[0] + r[1]) / 2, cz = (r[2] + r[3]) / 2, want, face = null;
            var best = null, bd = 34;
            here.forEach(function (p) { var q = Math.abs(p.pos[2] - s.p[2]); if (q < bd) { bd = q; best = p; } });
            if (best && s.i < 2) {
              var gx = s.side === 0 ? r[1] - 3.4 : r[0] + 3.4;
              want = [gx, best.pos[1] + 3.8 + Math.sin(t * 1.4 + s.i) * 0.7, clamp(best.pos[2] + (s.i ? 3.2 : -3.2), r[2] + 4, r[3] - 4)];
              face = best.pos;
              if (Math.hypot(want[0] - s.p[0], want[2] - s.p[2]) < 3 && t - called > 8) { called = t; sound(ctx, 'rr_pn_seal', s.p, 0.7); }
            } else {
              var a = t * (0.22 + s.i * 0.03) + s.i * 1.9 + s.side * 2.4;
              want = [cx + Math.sin(a) * w, -7 + Math.sin(a * 1.7 + s.i) * 3.2, cz + Math.sin(a * 0.5 + s.i) * d];
            }
            var dx = want[0] - s.p[0], dy = want[1] - s.p[1], dz = want[2] - s.p[2], L = Math.hypot(dx, dy, dz), v = Math.min(L * 1.6, 11);
            if (L > 0.05) { s.p[0] += dx / L * v * dt; s.p[1] += dy / L * v * dt; s.p[2] += dz / L * v * dt; }
            s.look = ease(s.look, face && L < 5 ? 1 : 0, 3, dt);
            var to = face && L < 5 ? Math.atan2(face[0] - s.p[0], face[2] - s.p[2]) : Math.atan2(dx, dz);
            s.yaw += wrap(to - s.yaw) * Math.min(1, dt * 3);
            s.pitch = ease(s.pitch, s.look > 0.5 ? 0 : -Math.atan2(dy, Math.hypot(dx, dz)) * 0.8, 3, dt);
          });
        },
        draw: function (pen, t) {
          var e = pen.eye || spec.p;
          pen.blocks = true;
          if (e[1] < 3 && Math.hypot(e[0] - spec.p[0], e[2] - spec.p[2]) < 150) {
            seals.forEach(function (s, i) {
              seal(pen, child(frame(s.p, s.yaw), [0, 0, 0], s.pitch, 0, Math.sin(t * 0.7 + i) * 0.3 * (1 - s.look)), { t: t, k: i, c: ['#7c8cb0', '#9aa8c8', '#64749a', '#d8e0f0'][i % 4], nod: s.look * Math.sin(t * 1.8 + i) * 0.15, turn: s.look * Math.sin(t * 0.9 + i * 2) * 0.4 });
            });
            tanks.forEach(function (r, k) {
              for (var j = 0; j < 3; j++) school(pen, [(r[0] + r[1]) / 2, -7 + j * 1.6, r[2] + (r[3] - r[2]) * (j + 0.5) / 3], t, k * 5 + j * 2.3, 13, [8, 2, 15], ['#8ab8e0', '#e0b070', '#7ad0c0'][j]);
              for (j = 0; j < 7; j++) {                         // bubbles, and jellies with a light in them
                var u = mod(t * 0.12 + h1(j + k * 9), 1), x = r[0] + 3 + h1(j * 3 + k) * (r[1] - r[0] - 6), z = r[2] + 4 + h1(j * 7 + k) * (r[3] - r[2] - 8);
                pen.part(frame([x + Math.sin(t + j), -14 + u * 12.4, z], j), 'box', [0, 0, 0], [0.3, 0.3, 0.3], '#d8f8ff', neon(0.6));
                var jy = -8 + Math.sin(t * 0.4 + j * 2) * 3, pul = 1 + 0.18 * Math.sin(t * 2.4 + j), J = frame([x + 3 * Math.sin(t * 0.13 + j), jy, z + 3 * Math.cos(t * 0.11 + j)], j);
                pen.part(J, 'box', [0, 0, 0], [1.3 * pul, 0.7 / pul, 1.3 * pul], ['#d070b8', '#58b8d8', '#8a70e0'][j % 3], neon(0.7));
                for (var q = 0; q < 4; q++) pen.part(J, 'box', [(q % 2 - 0.5) * 0.7, -1.0, (q > 1 ? 0.35 : -0.35)], [0.12, 1.5 + 0.3 * Math.sin(t * 2 + q + j), 0.12], '#f0c8e8', neon(0.45));
              }
            });
          }
          pools.forEach(function (r, k) {
            if (Math.hypot(e[0] - r[0], e[2] - r[1]) > 130) return;
            var a = t * 0.3 + k * 2, x = r[0] + Math.sin(a) * r[2] * 0.62, z = r[1] + Math.sin(a * 2) * r[3] * 0.4;
            var yaw = Math.atan2(Math.cos(a) * r[2] * 0.62, Math.cos(a * 2) * r[3] * 0.8);
            narwhal(pen, child(frame([x, -5.6 + Math.sin(a * 1.3) * 1.4, z], yaw), [0, 0, 0], Math.cos(a * 1.3) * -0.12, 0, 0), { t: t, k: k });
            school(pen, [r[0], -8.5, r[1]], t * 1.2, k * 3.1, 16, [r[2] * 0.7, 2, r[3] * 0.8], '#8ab8e0');
          });
          pen.blocks = false;
        }
      };
    });

    // ---- the lead: seals putting their heads up, a pair of narwhals crossing
    // tusks, the floes bobbing
    Rigs.register('pn_lead', function (spec, ctx) {
      var floes = spec.floes || [], w = spec.w, d = spec.d, said = -20;
      return {
        radius: 1e6, at: spec.p,
        draw: function (pen, t) {
          var p = spec.p;
          if (away(pen, clamp((pen.eye || p)[0], p[0] - w, p[0] + w), p[1], p[2]) > 300) return;
          for (var i = 0; i < floes.length; i++) {
            var q = floes[i], F = child(frame([q[0], q[1] - 0.15 + Math.sin(t * 0.9 + i * 1.7) * 0.16, q[2]], i * 1.3 + Math.sin(t * 0.05 + i) * 0.4), [0, 0, 0], Math.sin(t * 0.8 + i) * 0.03, 0, Math.cos(t * 0.7 + i) * 0.03);
            pen.part(F, 'box', [0, 0, 0], [q[3], 1.0, q[3] * 0.72], i % 3 ? '#d8f0ff' : '#a9e2fb', { st: 1 });
            pen.part(F, 'box', [q[3] * 0.1, 0.62, 0], [q[3] * 0.6, 0.3, q[3] * 0.4], '#eef8ff');
          }
          pen.blocks = true;
          for (var s = 0; s < 5; s++) {
            var cyc = 11 + s * 1.7, n = Math.floor(t / cyc + s * 0.37), u = mod(t / cyc + s * 0.37, 1);
            var up = u < 0.6 ? smooth(Math.min(u / 0.08, (0.6 - u) / 0.08)) : 0;
            if (up <= 0) continue;
            var x = p[0] + (h1(n * 3 + s) - 0.5) * w * 1.7, z = p[2] + (h1(n * 7 + s) - 0.5) * d * 0.7;
            seal(pen, child(frame([x, p[1] - 2.6 + up * 2.3 + Math.sin(t * 1.4 + s) * 0.1, z], Math.PI + Math.sin(t * 0.5 + s) * 1.2), [0, 0, 0], -1.25, 0, 0), { t: t, k: s, nod: 1.1, c: ['#7c8cb0', '#64749a', '#9aa8c8'][s % 3] });
            if (up < 0.9 || u > 0.55) for (var k = 0; k < 6; k++) pen.part(frame([x + Math.sin(k) * 1.8, p[1] + 0.3 + (1 - up) * 1.6, z + Math.cos(k) * 1.8], k), 'box', [0, 0, 0], [0.4, 0.4, 0.4], '#e8f6ff', { a: 0.7 });
            if (s === 0 && t - said > 14 && up > 0.9) { said = t; sound(ctx, 'rr_pn_seal', [x, p[1], z], 0.6); }
          }
          // the narwhals: up on their tails, tusk to tusk
          var c2 = 27, m = Math.floor(t / c2), v = (t - m * c2) / c2, rise = v < 0.34 ? smooth(Math.min(v / 0.07, (0.34 - v) / 0.07)) : 0;
          if (rise > 0) {
            var nx = p[0] + (h1(m) - 0.5) * w * 1.2, nz = p[2] + 4;
            for (var q2 = -1; q2 <= 1; q2 += 2) {
              narwhal(pen, child(frame([nx + q2 * 5.2, p[1] - 6 + rise * 5.4, nz], q2 > 0 ? -Math.PI / 2 : Math.PI / 2), [0, 0, 0], -0.95 + Math.sin(t * 2.2 + q2) * 0.09, 0, 0), { t: t, k: q2 });
            }
          }
          pen.blocks = false;
        }
      };
    });

    // ---- somebody at the airfield has got on the wrong plane
    Rigs.register('pn_penguin', function (spec, ctx) {
      var yaw = spec.yaw || 0, hop = 0, said = -20;
      return {
        radius: 30, blocks: true,
        draw: function (pen, t) {
          var p = spec.p, n = nearest(ctx, p, 13), want = n ? Math.atan2(n.p.pos[0] - p[0], n.p.pos[2] - p[2]) : (spec.yaw || 0) + Math.sin(t * 0.3) * 0.3;
          yaw += wrap(want - yaw) * 0.08;
          hop = n ? Math.abs(Math.sin(t * 7)) * 0.5 : 0;
          if (n && t - said > 6) { said = t; sound(ctx, 'rr_pn_noot', p, 0.8); }
          var F = child(frame([p[0], p[1] + hop, p[2]], yaw, 1.25), [0, 0, 0], 0, 0, Math.sin(t * (n ? 7 : 1.6)) * 0.07), B = '#232a44', s;
          pen.part(F, 'box', [0, 1.25, 0], [1.5, 1.9, 1.2], B);
          pen.part(F, 'box', [0, 1.15, 0.56], [1.1, 1.6, 0.2], '#f8f9ff');
          pen.part(F, 'box', [0, 2.65, 0.02], [1.1, 0.95, 1.0], B);
          pen.part(F, 'box', [0, 2.56, 0.5], [0.8, 0.6, 0.1], '#f8f9ff');
          pen.part(F, 'box', [0, 2.5, 0.8], [0.34, 0.22, 0.6], '#f2a92a');
          pen.part(F, 'box', [0, 2.1, 0], [1.34, 0.36, 1.2], '#d8302a');
          pen.part(F, 'box', [0.4, 1.7, 0.7], [0.3, 0.8, 0.12], '#d8302a');
          for (s = -1; s <= 1; s += 2) {
            pen.part(F, 'box', [s * 0.24, 2.76, 0.56], [0.15, 0.17, 0.05], '#12141e');
            pen.part(child(F, [s * 0.78, 1.9, 0], 0, 0, s * (0.2 + (n ? Math.abs(Math.sin(t * 9)) * 0.9 : 0))), 'box', [s * 0.08, -0.65, 0], [0.18, 1.4, 0.8], B);
            pen.part(F, 'box', [s * 0.36, 0.12, 0.25], [0.56, 0.24, 0.9], '#f2a92a');
          }
          var G = frame([p[0] - 2.4, p[1], p[2] + 0.2], 0.2);              // the suitcase: SOUTH, all over it
          pen.part(G, 'box', [0, 0.95, 0], [2.2, 1.7, 0.9], '#a8643a');
          pen.part(G, 'box', [0, 1.95, 0], [0.8, 0.3, 0.24], '#4a2c1e');
          pen.part(G, 'box', [0.4, 1.0, 0.47], [0.9, 0.7, 0.04], '#17a396');
          pen.part(G, 'box', [-0.5, 0.7, 0.47], [0.7, 0.5, 0.04], '#f2a92a');
        }
      };
    });

    // ======================================================== the machinery
    // ---- the snowplough up in its gallery: an engine behind a turning rotor,
    // throwing the winter back down the mountain in an arc
    Rigs.register('pn_plough', function (spec, ctx) {
      var L = spec.l, V = 11, heard = -20;
      return {
        radius: L, at: [spec.p[0] + L / 2, spec.p[1], spec.p[2]],
        draw: function (pen, t) {
          if (away(pen, clamp((pen.eye || spec.p)[0], spec.p[0], spec.p[0] + L), spec.p[1], spec.p[2]) > 430) return;
          var leg = (L + 60) / V, cyc = Math.floor(t / leg), dir = cyc % 2 ? -1 : 1, d = (t - cyc * leg) * V - 30, x = dir > 0 ? d : L - d;
          var y = spec.p[1], z = spec.p[2], X = spec.p[0];
          function car(back, fn) { var u = x - dir * back; if (u < 3 || u > L - 3) return; fn(frame([X + u, y, z], dir > 0 ? Math.PI / 2 : -Math.PI / 2)); }
          car(0, function (F) {                              // the rotor in its hood
            pen.part(F, 'box', [0, 3.6, 0], [6.6, 6.4, 2.6], '#d8302a');
            pen.part(F, 'box', [0, 3.4, 1.4], [6.0, 5.8, 0.3], '#241f30');
            for (var k = 0; k < 6; k++) pen.part(child(F, [0, 3.4, 1.6], 0, 0, t * 9 + k * TAU / 6), 'box', [1.5, 0, 0], [2.8, 0.7, 0.5], k % 2 ? '#f2a92a' : '#98a2c8', { m: 'metal' });
            pen.part(F, 'box', [0, 7.2, 1.0], [1.4, 1.0, 1.0], '#e0b060', neon());
          });
          car(10, function (F) {                             // the engine
            pen.part(F, 'box', [0, 1.4, 0], [4.8, 1.6, 15], '#241f30');
            pen.part(F, 'box', [0, 4.0, 1.4], [3.8, 3.8, 10], '#2a4a8a');
            pen.part(F, 'box', [0, 5.2, -5.2], [5.2, 6.0, 4.4], '#d8302a');
            pen.part(F, 'box', [0, 8.5, -5.2], [5.8, 0.6, 5.2], '#241f30');
            pen.part(F, 'box', [0, 8.95, -5.2], [5.4, 0.4, 4.8], '#eef8ff');
            pen.part(F, 'box', [0, 6.6, -5.2], [5.3, 1.8, 2.6], '#d99a4a', neon());
            pen.part(F, 'box', [0, 7.2, 4.6], [1.4, 3.0, 1.4], '#241f30');
          });
          for (var c = 0; c < 2; c++) car(24 + c * 13, function (F) {
            pen.part(F, 'box', [0, 1.3, 0], [4.6, 1.2, 11.6], '#241f30');
            pen.part(F, 'box', [0, 4.4, 0], [5.0, 5.0, 11.6], c ? '#17a396' : '#a8643a');
            pen.part(F, 'box', [0, 7.2, 0], [5.4, 0.6, 12.0], '#eef8ff');
            for (var k = -1; k <= 1; k++) pen.part(F, 'box', [0, 5.0, k * 3.4], [5.1, 1.7, 2.0], '#d99a4a', neon());
          });
          if (x < 6 || x > L - 6) return;
          for (var k = 0; k < 34; k++) {                     // the plume
            var u = mod(t * 0.9 + k / 34, 1), s = 1.2 + u * 5.5, a = h1(k) * 0.7;
            pen.part(frame([X + x + dir * (3 + u * 9 * a), y + 6 + u * 24 - u * u * 52, z + 2 + u * (14 + 16 * h1(k * 3))], k + u * 2), 'box', [0, 0, 0], [s, s * 0.8, s], '#eef8ff',
                     { a: 0.72 * (1 - u) });
          }
          for (k = 0; k < 7; k++) {
            var v = mod(t * 0.5 + k / 7, 1), sx = x - dir * (5.4 + v * 16);
            pen.part(frame([X + sx, y + 9 + v * 11, z], k), 'box', [0, 0, 0], [1.6 + v * 4, 1.4 + v * 3, 1.6 + v * 4], '#9aa2be', { a: 0.5 * (1 - v) });
          }
          var here = [X + x, y, z];
          if (t - heard > 20 && away(pen, here[0], here[1], here[2]) < 200) { heard = t; sound(ctx, 'rr_pn_whistle', here, 0.7); }
        }
      };
    });

    // ---- the icebreaker, working her way through the pack a long way out,
    // her searchlight feeling about for the edge
    Rigs.register('pn_breaker', function (spec, ctx) {
      var span = spec.span || 190, honk = -30;
      return {
        radius: 1e6, at: spec.p,
        draw: function (pen, t) {
          var cyc = 150, u = mod(t / cyc, 1), going = u < 0.5 ? 1 : -1, k = smooth((u < 0.5 ? u : 1 - u) * 2.2 - 0.1);
          var x = spec.p[0] - span + 2 * span * k, y = spec.p[1], z = spec.p[2] + Math.sin(t * 0.03) * 20;
          var ram = Math.sin(t * 0.8), F = child(frame([x, y + Math.max(0, ram) * 0.9, z], going > 0 ? Math.PI / 2 : -Math.PI / 2), [0, 0, 0], -Math.max(0, ram) * 0.05, 0, 0);
          var R = '#e0402e', W = '#f8f9ff';
          pen.part(F, 'box', [0, 4.6, -3], [17, 9.2, 56], R);
          pen.part(F, 'box', [0, 5.4, 29], [13, 8.6, 9], R);
          pen.part(F, 'box', [0, 6.6, 36], [8, 7.2, 7], R);
          pen.part(F, 'box', [0, 7.8, 41], [3.4, 5.6, 5], R);
          pen.part(F, 'box', [0, 1.0, 0], [17.4, 2.2, 57], '#1c2038');
          pen.part(F, 'box', [0, 9.7, 0], [16, 1.0, 58], '#3f9a6a');
          pen.part(F, 'box', [0, 13.6, -6], [14, 7.4, 20], W);
          pen.part(F, 'box', [0, 19.4, -4], [12.4, 4.6, 14], W);
          pen.part(F, 'box', [0, 23.8, -3], [15.4, 4.4, 8], W);
          pen.part(F, 'box', [0, 24.2, 1.1], [14.6, 1.9, 0.3], '#d99a4a', neon());
          pen.part(F, 'box', [0, 26.4, -3], [16.4, 0.7, 9], '#e0402e');
          for (var i = 0; i < 6; i++) for (var s = -1; s <= 1; s += 2) pen.part(F, 'box', [s * 7.05, 13.8, -13.5 + i * 3], [0.2, 1.3, 1.5], '#d99a4a', neon());
          pen.part(F, 'box', [0, 24.0, -15], [5.4, 11, 6], '#f2a92a');
          pen.part(F, 'box', [0, 29.4, -15], [5.6, 1.6, 6.2], '#1c2038');
          pen.part(F, 'box', [0, 33, -2], [0.7, 14, 0.7], '#c8d2ec');
          pen.part(F, 'box', [0, 40.4, -2], [1.2, 1.2, 1.2], '#d8302a', neon(0.5 + 0.5 * Math.sin(t * 3)));
          pen.part(F, 'box', [0, 13, 22], [1.4, 8, 1.4], '#f2a92a');
          pen.part(child(F, [0, 16.6, 22], -0.6, 0, 0), 'box', [0, 0, 5], [1.0, 1.0, 11], '#f2a92a');
          // the light
          var lamp = point(F, [0, 28.6, 0]), yaw = Math.PI + 0.9 * Math.sin(t * 0.23) + 0.3 * Math.sin(t * 0.61), G = child(frame(lamp, yaw), [0, 0, 0], 0.1, 0, 0);
          pen.part(G, 'box', [0, 0, 0.8], [2.2, 2.2, 1.8], '#fff2c8', neon());
          for (i = 0; i < 3; i++) pen.part(G, 'box', [0, 0, [40, 85, 150][i]], [[6, 12, 22][i], [4, 8, 14][i], [80, 150, 260][i]], '#d8e4ff', neon(0.05));
          // the floes she heaves up, the water behind her
          for (i = 0; i < 9; i++) {
            var v = mod(t * 0.22 + i / 9, 1), side = i % 2 ? 1 : -1, P = child(F, [side * (5 + v * 13), 0.6 + Math.sin(v * Math.PI) * 5 - 1, 40 - v * 30], v * 0.8 * side, i, side * Math.sin(v * Math.PI) * 0.8);
            pen.part(P, 'box', [0, 0, 0], [7, 1.6, 6], i % 3 ? '#d8f0ff' : '#8fdcff');
          }
          for (i = 0; i < 8; i++) pen.part(frame([x - going * (32 + i * 9), y - 0.1 + i * 0.012, z], 0), 'box', [0, 0, 0], [9.4, 0.5, 13 + i * 0.6], '#1c58b0');
          for (i = 0; i < 7; i++) {
            var w = mod(t * 0.16 + i / 7, 1);
            pen.part(frame([x - going * (15 + w * 34), y + 31 + w * 20, z + w * 5], i), 'box', [0, 0, 0], [3 + w * 9, 3 + w * 6, 3 + w * 9], '#8a92b0', { a: 0.45 * (1 - w) });
          }
          if (t - honk > 47) { honk = t; sound(ctx, 'rr_pn_horn', [x, y, z - 120], 0.9); }
        }
      };
    });

    // ---- the radar dish, going round
    Rigs.register('pn_dish', function (spec) {
      return {
        radius: 30,
        draw: function (pen, t) {
          var F = frame(spec.p, t * 0.5), D = child(F, [0, 5.4, 0], -0.35, 0, 0), s, W = '#eef4ff';
          pen.part(F, 'box', [0, 1.4, 0], [2.4, 2.8, 2.4], '#525a7c', { m: 'metal' });
          for (s = -1; s <= 1; s += 2) pen.part(F, 'box', [s * 1.7, 3.8, 0], [0.6, 4.2, 1.4], '#d8302a');
          pen.part(D, 'box', [0, 0, 0.2], [5.0, 5.0, 0.5], W);
          for (s = -1; s <= 1; s += 2) {
            pen.part(child(D, [s * 2.4, 0, 0.3], 0, -s * 0.42, 0), 'box', [s * 1.4, 0, 0.15], [3.0, 5.6, 0.45], W);
            pen.part(child(D, [0, s * 2.4, 0.3], s * 0.42, 0, 0), 'box', [0, s * 1.1, 0.15], [5.6, 2.4, 0.45], '#d4deF4');
            pen.part(child(D, [s * 1.6, s * 1.6, 0.5], -s * 0.2, s * 0.2, 0), 'box', [0, 0, 1.8], [0.16, 0.16, 3.8], '#525a7c');
          }
          pen.part(D, 'box', [0, 0, 4.0], [0.9, 0.9, 0.9], '#d8302a');
          pen.part(F, 'box', [0, 9.0, -0.6], [0.6, 0.6, 0.6], '#d8302a', neon(Math.sin(t * 4) > 0 ? 1 : 0.25));
        }
      };
    });

    // ---- the sculptor: a fresh block, an hour's work in a minute from the top
    // down, a bow, and then the next one
    var CARVED = [
      [ // a swan
        [0, 1.0, 0, 5.0, 1.6, 3.0], [-1.6, 2.2, 0, 2.2, 1.6, 2.6], [1.3, 2.4, 0, 2.6, 1.4, 2.8], [2.9, 3.0, 0, 1.4, 1.6, 2.0], [-2.3, 3.7, 0, 0.9, 2.4, 0.9],
        [-2.0, 5.5, 0, 0.9, 2.0, 0.9], [-1.6, 7.0, 0, 1.0, 1.3, 1.0], [-2.4, 7.3, 0, 1.6, 1.0, 1.0], [-3.4, 7.1, 0, 0.8, 0.4, 0.6], [1.0, 3.6, 1.1, 3.4, 1.0, 0.4], [1.0, 3.6, -1.1, 3.4, 1.0, 0.4]],
      [ // a reindeer
        [-1.4, 1.3, 0.8, 0.6, 2.6, 0.6], [-1.4, 1.3, -0.8, 0.6, 2.6, 0.6], [1.5, 1.3, 0.8, 0.6, 2.6, 0.6], [1.5, 1.3, -0.8, 0.6, 2.6, 0.6], [0.1, 3.4, 0, 4.6, 1.8, 2.2],
        [-2.2, 4.8, 0, 1.2, 2.2, 1.2], [-3.0, 6.0, 0, 2.0, 1.1, 1.1], [-2.3, 7.2, 0.7, 0.3, 2.0, 0.3], [-2.3, 7.2, -0.7, 0.3, 2.0, 0.3], [-1.6, 7.9, 0.9, 1.5, 0.3, 0.3], [-1.6, 7.9, -0.9, 1.5, 0.3, 0.3]],
      [ // a certain ore cart, going through something
        [0, 0.6, 0, 6.4, 1.2, 4.0], [-1.8, 1.4, 1.5, 1.4, 1.4, 0.4], [1.4, 1.4, 1.5, 1.4, 1.4, 0.4], [-0.2, 2.4, 0, 5.2, 1.0, 3.0], [1.2, 4.0, 0, 2.6, 2.4, 3.0], [-1.5, 3.8, 0, 2.6, 1.8, 1.9],
        [-2.0, 5.6, 0, 0.7, 1.8, 0.7], [1.2, 5.6, 0, 1.6, 0.9, 1.6], [-2.0, 7.0, 0, 1.4, 1.0, 1.4]]
    ];
    Rigs.register('pn_sculptor', function (spec, ctx) {
      var T0 = 84, sawed = -5, cheered = -1;
      return {
        radius: 50,
        draw: function (pen, t) {
          var p = spec.p;
          if (away(pen, p[0], p[1], p[2]) > 260) return;
          var n = Math.floor(t / T0), into = t - n * T0, work = clamp((into - 5) / 56, 0, 1), art = CARVED[mod(n, CARVED.length)], H = 8.2, cut = H * (1 - work), i;
          var out = clamp((into - 78) / 5, 0, 1), F = frame([p[0] + 0.8, p[1], p[2]], 0);
          if (into < 4) {                                    // the new block comes down on its ropes
            var up = (1 - smooth(into / 3.6)) * 15;
            pen.part(F, 'box', [0, H / 2 + up, 0], [7.4, H, 4.6], '#a5e6ff', { m: 'glass', a: 0.75 });
            for (i = -1; i <= 1; i += 2) pen.part(F, 'box', [i * 2.6, H + up + 7, 0], [0.12, 14, 0.12], '#d8c098');
          } else {
            if (cut > 0.05) pen.part(F, 'box', [0, cut / 2, 0], [7.4, cut, 4.6], '#a5e6ff', { m: 'glass', a: 0.75 });
            for (i = 0; i < art.length; i++) {
              var q = art[i], top = q[1] + q[4] / 2, bot = Math.max(q[1] - q[4] / 2, cut);
              if (bot >= top) continue;
              pen.part(F, 'box', [q[0], (bot + top) / 2 - out * 9, q[2]], [q[3], top - bot, q[5]], i % 2 ? '#c8f4ff' : '#e2faff', { m: 'glass', a: 0.95 });
              if (work >= 1 && i % 3 === 0) pen.part(F, 'box', [q[0], q[1] - out * 9, q[2]], [q[3] * 0.5, q[4] * 0.5, q[5] * 0.5], '#58b8d8', neon(0.5));
            }
          }
          var sawing = into > 5 && work < 1, side = Math.sin(t * 0.35), M = global.Mannequin;
          if (sawing) {
            for (i = 0; i < 12; i++) {
              var u = mod(t * 1.7 + i / 12, 1);
              pen.part(frame([p[0] - 2.6 - u * (2 + 3 * h1(i)), p[1] + cut + 0.4 + u * 1.6 - u * u * 6, p[2] + (h1(i * 5) - 0.5) * 5], i + u * 4), 'box', [0, 0, 0], [0.3, 0.3, 0.3], '#e8f8ff', { a: 1 - u * 0.6 });
            }
            if (t - sawed > 2.6) { sawed = t; sound(ctx, 'rr_pn_saw', p, 0.45); }
          }
          if (work >= 1 && cheered !== n && into < 66) { cheered = n; sound(ctx, 'rr_pn_cheer', p, 0.6); }
          if (!M) return;
          var y = sawing ? clamp(cut - 3.6, -0.0, 4.6) : 0;
          // the steps the sculptor works from
          if (y > 0.4) for (i = 0; i < 4; i++) pen.part(frame([p[0] - 4.4, p[1] + y * (i + 0.5) / 4, p[2] + 0.3 * side], 0), 'box', [0, 0, 0], [2.6 - i * 0.2, 0.3, 3.0], '#b8845a');
          if (y > 0.4) for (i = -1; i <= 1; i += 2) pen.part(frame([p[0] - 4.4 + i * 1.1, p[1] + y / 2, p[2]], 0), 'box', [0, 0, 0], [0.24, y, 0.24], '#8a5a3a');
          var f = frame([p[0] - 4.4, p[1] + y + (y > 0.4 ? 0.1 : 0), p[2] + side * 0.8], Math.PI / 2), o = { hat: 'beret', hatColour: '#d8302a', kit: [{ k: 'scarf', c: '#f2a92a' }, 'apron'], t: t };
          if (sawing) {
            o = M.merge(o, { aimL: [0.6, 1.2, 1.7], aimR: [-0.5, 0.9 + 0.12 * Math.sin(t * 31), 1.5], lean: 0.12, nod: 0.2 });
            var fr = person(pen, f, o);
            if (fr) {
              var S0 = child(f, [0, 2.95 + 0.04 * Math.sin(t * 40), 1.7], 0.05, 0.12 * Math.sin(t * 1.3), 0);
              pen.part(S0, 'box', [0, 0, 0], [0.7, 0.7, 1.2], '#f2a92a');
              pen.part(S0, 'box', [0, 0, 1.6], [0.14, 0.5, 2.2], '#98a2c8', { m: 'metal' });
              pen.part(S0, 'box', [0, 0, 1.6], [0.22, 0.62 + 0.06 * Math.sin(t * 60), 2.3], '#525a7c', { m: 'metal' });
            }
          } else person(pen, f, M.merge(o, work >= 1 ? { lean: 0.5 * (0.5 + 0.5 * Math.sin(t * 1.4)), ra: -0.4, rx: 0.9, la: 0.3 } : M.idle(t, 1)));
        }
      };
    });

    // ---- the airfield: the ski plane ticking over, the sock, the belt
    Rigs.register('pn_props', function (spec) {
      var pts = spec.pts || [];
      return {
        radius: 40,
        draw: function (pen, t) {
          pts.forEach(function (q, i) {
            var F = frame([q[0], q[1], q[2]], Math.PI / 2), a = t * 14 + i;
            pen.part(F, 'box', [0, 0, 0.3], [0.8, 0.8, 0.9], '#f2a92a');
            for (var b = 0; b < 3; b++) pen.part(child(F, [0, 0, 0.5], 0, 0, a + b * TAU / 3), 'box', [0, 1.9, 0], [0.5, 3.8, 0.14], b ? '#2a2636' : '#d8302a');
            pen.part(child(F, [0, 0, 0.5], 0, 0, a), 'cyl', [0, 0, 0], [7.6, 0.08, 7.6], '#d8e4ff', { rx: Math.PI / 2, a: 0.1 });
          });
        }
      };
    });
    Rigs.register('pn_sock', function (spec) {
      return {
        radius: 20,
        draw: function (pen, t) {
          var F = child(frame(spec.p, Math.PI / 2 + Math.sin(t * 0.5) * 0.4), [0, 0, 0.3], 0.1, 0, 0);
          for (var i = 0; i < 5; i++) {
            F = child(F, [0, 0, i ? 1.35 : 0], 0.09 + Math.sin(t * 5 - i * 0.7) * 0.1, Math.sin(t * 3 - i) * 0.08, 0);
            var w = 1.5 - i * 0.2;
            pen.part(F, 'box', [0, 0, 0.68], [w, w, 1.37], i % 2 ? '#f8f9ff' : '#e0702a');
          }
        }
      };
    });
    var BAGS = [['#7a3a2a', 2.2, 1.5, 1.1], ['#17a396', 1.8, 2.0, 0.9], ['#d8302a', 2.4, 1.2, 1.2], ['#f2a92a', 1.5, 1.4, 1.2], ['#2a66d8', 2.0, 1.7, 1.0], ['#a878e8', 1.6, 1.1, 1.0]];
    Rigs.register('pn_belt', function (spec) {
      return {
        radius: 30,
        draw: function (pen, t) {
          var p = spec.p, a = spec.a || 6.4, b = spec.b || 2.7, per = 4 * (a - b) + TAU * b, n = 9;
          for (var i = 0; i < n; i++) {
            var d = mod(t * 1.5 + i * per / n, per), x, z, yaw, s = 2 * (a - b);
            if (d < s) { x = -(a - b) + d; z = -b; yaw = 0; }
            else if (d < s + Math.PI * b) { var q = (d - s) / b; x = (a - b) + Math.sin(q) * b; z = -Math.cos(q) * b; yaw = -q; }
            else if (d < 2 * s + Math.PI * b) { x = (a - b) - (d - s - Math.PI * b); z = b; yaw = Math.PI; }
            else { q = (d - 2 * s - Math.PI * b) / b; x = -(a - b) - Math.sin(q) * b; z = Math.cos(q) * b; yaw = Math.PI - q; }
            var F = frame([p[0] + x, p[1], p[2] + z], yaw), c = BAGS[i % BAGS.length];
            if (i === 4) {                                   // (somebody's tusk, in a sock)
              pen.part(F, 'box', [0, 0.4, 0], [4.2, 0.5, 0.5], '#e4d6b0'); pen.part(F, 'box', [-1.6, 0.4, 0], [1.6, 0.8, 0.8], '#d8302a');
            } else {
              pen.part(F, 'box', [0, c[2] / 2, 0], [c[1], c[2], c[3]], c[0]);
              pen.part(F, 'box', [0, c[2] + 0.12, 0], [0.7, 0.24, 0.2], '#2a2636');
              pen.part(F, 'box', [0, c[2] + 0.02, 0], [c[1] * 0.9, 0.14, c[3] * 0.9], '#eef8ff');
            }
          }
        }
      };
    });

    // ---- the curling: a stone every quarter of a minute, two sweepers
    // scrubbing the ice ahead of it, the skips shouting
    Rigs.register('pn_curling', function (spec, ctx) {
      var L = spec.l, T0 = 15, knocked = -1;
      function stone(pen, x, y, z, a, red) {
        var F = frame([x, y, z], a);
        pen.part(F, 'box', [0, 0.32, 0], [1.5, 0.62, 1.5], '#7a86a8');
        pen.part(child(F, [0, 0, 0], 0, Math.PI / 4, 0), 'box', [0, 0.32, 0], [1.44, 0.56, 1.44], '#7a86a8');
        pen.part(F, 'box', [0, 0.7, 0], [1.1, 0.2, 1.1], red ? '#d8302a' : '#2a66d8');
        pen.part(F, 'box', [0, 0.92, 0.1], [0.26, 0.26, 0.9], red ? '#d8302a' : '#2a66d8');
      }
      function lie(n) { return [L - 7 + (h1(n * 3) - 0.6) * 7, (h1(n * 7) - 0.5) * 7]; }
      return {
        radius: 40, at: [spec.p[0] + L / 2, spec.p[1], spec.p[2]],
        draw: function (pen, t) {
          var p = spec.p, M = global.Mannequin;
          if (away(pen, p[0] + L / 2, p[1], p[2]) > 230) return;
          var n = Math.floor(t / T0), into = t - n * T0, first = n - mod(n, 6), k;
          for (k = first; k < n; k++) { var s = lie(k); stone(pen, p[0] + s[0], p[1], p[2] + s[1], k, k % 2 === 0); }
          var end = lie(n), u = clamp((into - 1.6) / 9.5, 0, 1), go = 1 - (1 - u) * (1 - u), x = 6 + (end[0] - 6) * go, z = end[1] * go * go, red = n % 2 === 0;
          stone(pen, p[0] + x, p[1], p[2] + z, n + go * 5, red);
          if (u >= 1 && knocked !== n) { knocked = n; sound(ctx, 'rr_pn_stone', [p[0] + x, p[1], p[2] + z], 0.7); }
          if (!M) return;
          var push = clamp(into / 1.6, 0, 1), tx = 1.5 + push * 5 + Math.min(4, u * 10), hc = red ? '#d8302a' : '#2a66d8';
          person(pen, frame([p[0] + tx - 2.2, p[1], p[2] + 0.4], Math.PI / 2), { ll: -1.0, lk: 1.6, rl: 0.9, rk: 0.5, bob: -1.05, lean: 0.55, aimR: [-0.2, -0.2, 1.7], aimL: [0.9, 0.6, 1.2], hat: 'beanie', hatColour: hc, t: t });
          for (k = -1; k <= 1; k += 2) {
            var on = u > 0.02 && u < 0.97, sx = p[0] + x + 2.6 + k * 0.5, sz = p[2] + z + k * 1.9, f = frame([sx, p[1], sz], on ? Math.PI / 2 - k * 2.0 : -Math.PI / 2 + k);
            var fr = person(pen, f, M.merge(on ? M.walk(t * 9 + k, 0.35) : M.idle(t, k + 3), { lean: on ? 0.4 : 0.05, aimL: [0.4, 0.6, 1.5], aimR: [-0.4, 1.1, 1.2], hat: 'beanie', hatColour: hc, t: t }));
            if (fr) {
              var tip = [p[0] + x + 1.7 + k * 0.4, p[1] + 0.15, p[2] + z + k * 0.5 + (on ? Math.sin(t * 22 + k) * 0.35 : k * 1.4)];
              pen.rod(fr.hand.r.p, tip, 0.13, '#e8d8b0', null, 'box');
              pen.part(frame(tip, 0), 'box', [0, 0, 0], [0.5, 0.26, 0.9], '#f2a92a');
            }
          }
          person(pen, frame([p[0] + L - 3.4, p[1], p[2] + 1.5], -Math.PI / 2), M.merge(M.idle(t, 9), { ra: -1.1, rx: 0.5 + 0.2 * Math.sin(t * 2), hold: null, hat: fur, hatColour: '#c8b090', t: t }));
        }
      };
    });

    // ---- the Ice Bar's floor, changing under the dancers; the glitterball
    var TILE = ['#c850a0', '#5a48d8', '#2f8ad8', '#28b0a0', '#d88030', '#8a40c8'];
    Rigs.register('pn_floor', function (spec) {
      var w = spec.w, d = spec.d, nx = 8, nz = 6;
      return {
        radius: 40,
        draw: function (pen, t) {
          var p = spec.p, e = pen.eye;
          if (e && (e[1] > 4 || Math.hypot(e[0] - p[0], e[2] - p[2]) > 130)) return;
          var beat = Math.floor(t * 2.1);
          for (var i = 0; i < nx; i++) for (var j = 0; j < nz; j++) {
            var c = TILE[Math.floor(h1(i * 7 + j * 13 + Math.floor(beat / 2 + (i + j) % 2 / 2) * 3) * TILE.length)], on = (i + j + beat) % 3 !== 0;
            pen.part(frame([p[0] - w / 2 + (i + 0.5) * w / nx, p[1] + 0.05, p[2] - d / 2 + (j + 0.5) * d / nz], 0), 'box', [0, 0, 0], [w / nx - 0.24, 0.1, d / nz - 0.24], c, neon(on ? 0.95 : 0.4));
          }
          var g = spec.ball, G = frame(g, t * 0.8);
          pen.part(G, 'box', [0, 0, 0], [1.9, 1.9, 1.9], '#e2faff', { m: 'metal' });
          pen.part(child(G, [0, 0, 0], 0.8, 0.4, 0.6), 'box', [0, 0, 0], [1.9, 1.9, 1.9], '#c8d8f0', { m: 'metal' });
          for (i = 0; i < 9; i++) {
            var a = t * 0.8 + i * TAU / 9, B = child(frame(g, a), [0, 0, 0], 0.55 + 0.3 * Math.sin(i * 2.4), 0, 0);
            pen.part(B, 'box', [0, 0, 7], [0.5, 0.5, 13], TILE[i % 6], neon(0.13));
          }
        }
      };
    });

    // ---- the organ of ice.  Stand before it and it plays
    var TUNE = [0, 2, 4, 7, 9, 7, 4, 2, 5, 9, 12, 9, 7, 4, 2, -1];
    Rigs.register('pn_organ', function (spec, ctx) {
      var n = spec.n || 17, lit = [], last = -1;
      for (var i = 0; i < n; i++) lit.push(0);
      return {
        radius: 40,
        draw: function (pen, t) {
          var p = spec.p, k = spec.dir || 1;
          if (away(pen, p[0], p[1], p[2]) > 170) return;
          var who = nearest(ctx, [p[0] + n, p[1], p[2] - 12], 24), step = Math.floor(t * 2.2);
          if (step !== last) {
            last = step;
            var note = TUNE[mod(step, TUNE.length)];
            if (note >= 0) {
              var a = who ? 1 : 0.4;
              lit[note % n] = a; lit[(n - 1 - note) % n] = a;
              if (who) sound(ctx, 'rr_pn_note' + (note % 8), p, 0.6);
            }
          }
          for (var i = 0; i < n; i++) {
            lit[i] *= 0.965;
            var h = 7 + 8 * (1 - Math.abs(i - 8) / 8.5) + (i % 2 ? 1.2 : 0), g = 0.25 + 0.75 * lit[i], x = p[0] + k * i * 2;
            pen.part(frame([x, p[1] + 2.4 + h / 2, p[2]], 0), 'box', [0, 0, 0], [0.8, h - 0.6, 0.8], ['#58b8d8', '#8a70e0', '#38c890', '#d868b0'][i % 4], neon(g));
            if (lit[i] > 0.15) {
              var u = 1 - lit[i];
              pen.part(frame([x, p[1] + 3 + h + u * 5, p[2]], u * 4), 'box', [0, 0, 0], [0.7, 0.7, 0.7], '#e2faff', neon(lit[i]));
            }
          }
        }
      };
    });

    // ---- the vault's face, light sliding across its facets
    Rigs.register('pn_prism', function (spec) {
      return {
        radius: 30,
        draw: function (pen, t) {
          var p = spec.p;
          if (away(pen, p[0], p[1], p[2]) > 420) return;
          for (var i = 0; i < 8; i++) for (var j = 0; j < 11; j++) {
            var v = Math.sin(t * 0.9 + i * 0.7 - j * 0.5) + Math.sin(t * 1.7 + i * 2.1 + j * 1.3);
            if (v < 0.9) continue;
            var a = Math.min(0.8, (v - 0.9) * 0.9);
            pen.part(child(frame([p[0] - 4.55 + i * 1.3, p[1] - 6.5 + j * 1.3, p[2] - 0.14], 0), [0, 0, 0], 0, 0, Math.PI / 4), 'box', [0, 0, 0], [0.9, 0.9, 0.12],
                     ['#d8fbff', '#a0f0c8', '#d8c8ff', '#ffffff'][(i + j) % 4], neon(a));
          }
          for (i = 0; i < 6; i++) {                           // and out over the snow
            pen.part(child(frame([p[0] - 4 + i * 1.6, p[1] - 4, p[2]], 0), [0, 0, 0], 0.42, (i - 2.5) * 0.16 + 0.1 * Math.sin(t * 0.4 + i), 0), 'box', [0, 0, 16], [1.4, 0.3, 32],
                     ['#58d0e0', '#58e0a0', '#a890f0', '#e080c0', '#58b0f0', '#a0f0c8'][i], neon(0.07 + 0.03 * Math.sin(t * 1.3 + i * 2)));
          }
        }
      };
    });

    // ---- the tin sun.  They haul it up, everybody on the beach is pleased, and
    // they let it down again
    var SUN = 64;
    function sunUp(t) { var u = mod(t, SUN); return u < 14 ? Math.min(1, (Math.floor(u * 2) + smooth(mod(u * 2, 1) * 1.6)) / 28) : (u < 40 ? 1 : (u < 48 ? 1 - smooth((u - 40) / 8) : 0)); }
    Rigs.register('pn_tinsun', function (spec, ctx) {
      var cheered = -1, creak = -5;
      return {
        radius: 90,
        draw: function (pen, t) {
          var p = spec.p, u = sunUp(t), cyc = Math.floor(t / SUN), into = mod(t, SUN), y = p[1] + 18 + 17 * u, S0 = 1 + 0.02 * Math.sin(t * 2);
          if (away(pen, p[0], p[1], p[2]) > 460) return;
          if (into < 14 && t - creak > 1) { creak = t; sound(ctx, 'rr_pn_creak', p, 0.4); }
          if (into > 14 && cheered !== cyc && into < 18) { cheered = cyc; sound(ctx, 'rr_pn_cheer', [p[0] - 40, p[1], p[2]], 0.9); }
          var F = child(frame([p[0] - 1.8, y, p[2]], -Math.PI / 2, S0), [0, 0, 0], 0, 0, Math.sin(t * 1.1) * 0.05 * (0.3 + u)), i, hot = 0.45 + 0.55 * u;
          pen.part(F, 'cyl', [0, 0, 0], [13, 0.7, 13], u > 0.5 ? '#e8b030' : '#b8862a', { rx: Math.PI / 2, m: 'neon' });
          pen.part(F, 'cyl', [0, 0, 0.42], [11, 0.2, 11], '#f0c850', { rx: Math.PI / 2, m: 'neon' });
          for (i = 0; i < 12; i++) pen.part(child(F, [0, 0, 0], 0, 0, i * TAU / 12 + t * 0.12), 'box', [0, 8.6, 0], [1.6, 3.4, 0.4], i % 2 ? '#d8602a' : '#e8a030', neon());
          // a friendly sun: rivets, and a painted smile
          pen.part(F, 'box', [-2.2, 1.4, 0.6], [1.0, 1.8, 0.14], '#5a2c18'); pen.part(F, 'box', [2.2, 1.4, 0.6], [1.0, 1.8, 0.14], '#5a2c18');
          pen.part(F, 'box', [0, -2.4, 0.6], [4.4, 0.7, 0.14], '#5a2c18'); pen.part(F, 'box', [-2.6, -1.8, 0.6], [0.7, 1.2, 0.14], '#5a2c18'); pen.part(F, 'box', [2.6, -1.8, 0.6], [0.7, 1.2, 0.14], '#5a2c18');
          for (i = 0; i < 3; i++) pen.part(F, 'cyl', [0, 0, 0.2], [17 + i * 6, 0.1, 17 + i * 6], '#e89030', { rx: Math.PI / 2, m: 'neon', a: 0.12 * hot * (1 - i * 0.25) });
          for (i = -1; i <= 1; i += 2) pen.rod([p[0], y + 3, p[2] + i * 5], [p[0], p[1] + 44, p[2] + i * 5], 0.2, '#2a2636', null, 'box');
          pen.rod([p[0], p[1] + 44, p[2] + 15], [p[0] - 5, p[1] + 3, p[2] + 17], 0.16, '#2a2636', null, 'box');
          if (u > 0.05) {
            var r = 104 * u;
            pen.part(frame([p[0] - 34, p[1] + 0.09, p[2]], 0), 'cyl', [0, 0, 0], [r * 0.7, 0.03, r], '#ffffff', { m: 'neon', a: -1, dec: 'pn_pool_warm', dw: 1 });
          }
          pen.part(child(frame([p[0] - 5, p[1] + 3.6, p[2] + 17], 0), [0, 0, 0], 0, 0, into < 14 ? t * 6 : (into > 40 && into < 48 ? -t * 9 : 0)), 'box', [0, 0, 0], [0.5, 3.6, 0.5], '#d8302a');
        }
      };
    });

    // ---- the ice works: the gantry swinging blocks out of the cut, the rest
    // of them bobbing in it
    Rigs.register('pn_gantry', function (spec, ctx) {
      var dropped = -1;
      return {
        radius: 50,
        draw: function (pen, t) {
          var p = spec.p, L = spec.l, g = spec.ground;
          if (away(pen, p[0], p[1], p[2]) > 260) return;
          var T0 = 22, n = Math.floor(t / T0), u = (t - n * T0) / T0, a = n % 2 ? 0.85 : 0.15, b = 1 - a;
          var x = u < 0.35 ? a : (u < 0.65 ? lerp(a, b, smooth((u - 0.35) / 0.3)) : b);
          var low = 1.4 - 4, high = 9, hook = u < 0.12 ? lerp(high, low, smooth(u / 0.12)) : (u < 0.35 ? lerp(low, high, smooth((u - 0.14) / 0.2)) : (u < 0.68 ? high : (u < 0.86 ? lerp(high, low, smooth((u - 0.68) / 0.16)) : lerp(low, high, smooth((u - 0.88) / 0.12)))));
          var X = p[0] + 4 + (L - 8) * x, sw = Math.sin(t * 1.5) * 0.05 + (u > 0.35 && u < 0.7 ? Math.sin(t * 2.2) * 0.07 : 0), top = p[1];
          pen.part(frame([p[0] + L / 2, top, p[2]], 0), 'box', [0, 0, 0], [L + 1.4, 1.2, 1.6], '#f2a92a');
          pen.part(frame([X, top + 0.4, p[2]], 0), 'box', [0, 0, 0], [3.4, 1.8, 3.0], '#525a7c', { m: 'metal' });
          var len = top - (g + hook) - 2.6, G = child(frame([X, top - 0.6, p[2]], 0), [0, 0, 0], 0, 0, sw), s;
          for (s = -1; s <= 1; s += 2) pen.part(G, 'box', [s * 0.8, -len / 2, 0], [0.14, len, 0.14], '#2a2636');
          pen.part(G, 'box', [0, -len, 0], [3.4, 0.5, 0.7], '#d8302a');
          for (s = -1; s <= 1; s += 2) pen.part(G, 'box', [s * 2.0, -len - 1.6, 0], [0.4, 3.4, 0.7], '#d8302a');
          if (u > 0.13 && u < 0.87) {
            pen.part(G, 'box', [0, -len - 2.6, 0], [3.4, 3.4, 4.4], '#a5e6ff', { m: 'glass', a: 0.92 });
            for (var i = 0; i < 5; i++) { var v = mod(t * 1.3 + i / 5, 1); if (u < 0.5) pen.part(frame([X + (i - 2) * 0.7, g + hook - 1.4 - v * 6, p[2]], 0), 'box', [0, 0, 0], [0.18, 0.5, 0.18], '#8fdcff', { a: 0.8 * (1 - v) }); }
          }
          if (u > 0.86 && dropped !== n) { dropped = n; sound(ctx, 'rr_pn_splash', [X, g, p[2]], 0.6); }
          for (i = 0; i < 7; i++) {
            var bx = p[0] + 5 + h1(i * 3) * (L - 10), bz = p[2] - 7 + h1(i * 5 + 1) * 14;
            pen.part(child(frame([bx + Math.sin(t * 0.2 + i) * 0.8, spec.water + 0.3 + Math.sin(t * 0.9 + i) * 0.12, bz], i), [0, 0, 0], Math.sin(t * 0.7 + i) * 0.05, 0, Math.cos(t * 0.8 + i) * 0.05), 'box', [0, 0, 0],
                     [3.4, 2.0, 2.6], i % 2 ? '#a5e6ff' : '#c8f4ff', { m: 'glass', a: 0.95 });
          }
        }
      };
    });

    // ---- towels on the line, frozen as stiff as boards
    Rigs.register('pn_towels', function (spec) {
      var C = ['#f478a8', '#f8f9ff', '#17a396', '#f2a92a'];
      return {
        radius: 24,
        draw: function (pen, t) {
          var p = spec.p, w = spec.w || 9.6;
          pen.rod([p[0] - w / 2, p[1], p[2]], [p[0] + w / 2, p[1], p[2]], 0.1, '#d8c098', null, 'box');
          for (var i = 0; i < 4; i++) {
            var F = child(frame([p[0] - w / 2 + (i + 0.5) * w / 4, p[1] - 0.1, p[2]], 0), [0, 0, 0], 0.34 * Math.sin(t * 1.9 + i * 0.9), 0, 0);
            pen.part(F, 'box', [0, -1.7, 0], [2.0, 3.4, 0.24], C[i]);
            pen.part(F, 'box', [0, -3.0, 0], [2.02, 0.4, 0.26], '#eef8ff');
            for (var k = 0; k < 3; k++) pen.part(F, 'box', [-0.7 + k * 0.7, -3.7, 0], [0.14, 0.7, 0.14], '#c8f4ff');
          }
        }
      };
    });

    // ---- a fridge, outside, at minus thirty-seven, plugged in: it opens for you
    Rigs.register('pn_fridge', function (spec, ctx) {
      var open = 0, on = false;
      return {
        radius: 20,
        update: function (dt) {
          var n = nearest(ctx, spec.p, 8.5);
          if (!!n !== on) { on = !!n; if (on) sound(ctx, 'rr_pn_fridge', spec.p, 0.8); }
          open = ease(open, n ? 1 : 0, 4, dt);
        },
        draw: function (pen, t) {
          if (away(pen, spec.p[0], spec.p[1], spec.p[2]) > 120) return;
          var F = frame(spec.p, 0), D = child(F, [-1.7, 3.4, 0.1], 0, -open * 1.9, 0);
          pen.part(F, 'box', [0, 3.4, 0.03], [3.0, 6.2, 0.06], '#ffe8b0', neon());
          [1.4, 3.2, 5.0].forEach(function (y, i) { pen.part(F, 'box', [0, y - 0.4, 0.12], [2.9, 0.12, 0.2], '#c8d2ec'); pen.part(F, 'box', [-0.8 + i * 0.7, y + 0.1, 0.16], [0.6, 0.8, 0.2], ['#3f9a4a', '#d8302a', '#2a66d8'][i]); });
          pen.part(F, 'box', [0.5, 5.4, 0.16], [1.4, 0.7, 0.2], '#d8302a');           // (it keeps the mittens from freezing)
          pen.part(D, 'box', [1.7, 0, 0.2], [3.4, 6.8, 0.36], '#f8f9ff');
          pen.part(D, 'box', [3.1, 0.6, 0.5], [0.2, 1.8, 0.3], '#98a2c8', { m: 'metal' });
          pen.part(D, 'box', [1.5, 1.6, 0.41], [1.5, 1.1, 0.06], '#f2a92a');
          pen.part(D, 'box', [1.5, 0.4, 0.41], [1.0, 0.7, 0.06], '#17a396');
          pen.rod([spec.p[0] - 1.8, spec.p[1] + 0.6, spec.p[2] - 1.6], [spec.p[0] - 3.4, spec.p[1] + 2.0, spec.p[2] - 4.0], 0.12, '#2a2636', null, 'box');
          if (open > 0.1) pen.part(frame([spec.p[0], spec.p[1] + 0.05, spec.p[2] + 3], 0), 'cyl', [0, 0, 0], [9 * open, 0.03, 9 * open], '#ffffff', { m: 'neon', a: -1, dec: 'pn_pool_warm', dw: 1 });
        }
      };
    });

    // ---- the toboggans: down the lighthouse hill, and the long walk back up
    Rigs.register('pn_sledges', function (spec, ctx) {
      var road = new Road(spec.pts || [[0, 0, 0], [1, 0, 1]]), L = road.length, whee = -10;
      return {
        radius: L, at: road.at(L / 2),
        draw: function (pen, t) {
          var M = global.Mannequin;
          if (!M || away(pen, this.at[0], this.at[1], this.at[2]) > 240) return;
          for (var i = 0; i < 4; i++) {
            var T0 = 26, u = mod(t / T0 + i * 0.25, 1), down = u < 0.2, f = down ? Math.pow(u / 0.2, 1.4) : 1 - (u - 0.2) / 0.8;
            var q = road.at(f * L), ya = road.at(f * L + 2)[1], yb = road.at(f * L - 2)[1], y = (q[1] + ya + yb) / 3 + 0.1, side = (i - 1.5) * 1.6 + (down ? 0 : 5);
            var px = q[0] + Math.cos(q[3]) * side, pz = q[2] - Math.sin(q[3]) * side, c = ['#d8302a', '#17a396', '#f2a92a', '#2a66d8'][i], s = 0.8;
            if (down) {
              var F = child(frame([px, y + 0.1, pz], q[3]), [0, 0, 0], clamp((yb - ya) * 0.2, -0.4, 0.5), 0, Math.sin(t * 9 + i) * 0.06);
              pen.part(F, 'box', [0, 0.25, 0], [1.8, 0.2, 4.4], c); pen.part(child(F, [0, 0.3, 2.2], -0.9, 0, 0), 'box', [0, 0, 0.4], [1.8, 0.2, 1.0], c);
              person(pen, child(F, [0, 0.36, -0.8], 0, 0, 0), { sit: 'ground', scale: s, la: -2.7, ra: -2.6 + 0.3 * Math.sin(t * 12), hat: 'beanie', hatColour: c, kit: ['scarf'], t: t });
              for (var k = 0; k < 5; k++) { var v = mod(t * 2 + k / 5, 1); pen.part(frame([px - Math.sin(q[3]) * (2 + v * 5), y + 0.3 + v * 1.6, pz - Math.cos(q[3]) * (2 + v * 5)], k), 'box', [0, 0, 0], [0.4 + v, 0.4 + v * 0.5, 0.4 + v], '#eef8ff', { a: 0.6 * (1 - v) }); }
              if (f > 0.3 && t - whee > 5) { whee = t; sound(ctx, 'rr_pn_whee', [px, y, pz], 0.5); }
            } else {
              var G = frame([px, y, pz], q[3] + Math.PI);
              person(pen, G, M.merge(M.walk(t * 6 + i, 0.5), { scale: s, ra: 0.5, hat: 'beanie', hatColour: c, kit: ['scarf'], t: t }));
              pen.part(child(G, [0, 0.3, -4.2], 0.06, 0, 0), 'box', [0, 0, 0], [1.8, 0.2, 4.0], c);
              pen.rod(point(G, [-1.0, 1.4, -0.6]), point(G, [0, 0.4, -2.3]), 0.08, '#d8c098', null, 'box');
            }
          }
        }
      };
    });

    // =========================================================== the people
    var WOOL = ['#d8302a', '#17a396', '#f2a92a', '#2a66d8', '#f478a8', '#f8f9ff', '#6fbf5a'];
    /* Mittens, on whoever has their hands out of their pockets. */
    function mittens(c) {
      return function (pen, B, fr) {
        ['l', 'r'].forEach(function (s) { pen.part(fr.arm[s], 'rlimb', [0, -B.arm.size[1] + 0.3, 0], [B.arm.size[0] + 0.14, 0.62, B.arm.size[2] + 0.12], c); });
      };
    }
    function drift(pen, top) { pen.part(top, 'box', [0, 0.16, 0], [1.3, 0.4, 1.2], '#f2f8ff'); pen.part(top, 'box', [0.1, 0.46, 0], [0.8, 0.3, 0.8], '#ffffff'); }
    function dress(o, k) {
      var c = WOOL[mod(k * 3 + 1, WOOL.length)], d = WOOL[mod(k * 5 + 2, WOOL.length)];
      if (o.hat === undefined) { o.hat = k % 4 === 3 ? fur : 'beanie'; o.hatColour = k % 4 === 3 ? '#b89a78' : c; }
      if (!o.kit) o.kit = [{ k: 'scarf', c: d }, mittens(c)];
      return o;
    }
    var ROLES = {
      // three round a table, mugs going up and down
      table: function (pen, t, s, M) {
        for (var i = 0; i < 3; i++) {
          var a = [0.6, 2.6, 4.4][i], x = s.p[0] + Math.cos(a) * 3.3, z = s.p[2] + Math.sin(a) * 3.3;
          person(pen, frame([x, s.p[1], z], Math.atan2(s.p[0] - x, s.p[2] - z)), dress(M.merge({ sit: 'chair', seat: 1.2, t: t }, i === 0 ? M.talk(t, s.k + i) : M.sip(t, s.k + i), { hold: 'mug', propColour: WOOL[i] }), s.k + i));
        }
      },
      barkeep: function (pen, t, s, M) {
        person(pen, frame(s.p, s.yaw), dress(M.merge(M.idle(t, s.k), { aimR: [-0.5 + 0.35 * Math.sin(t * 4), 1.0, 1.4], aimL: [0.4, 1.1, 1.3], nod: 0.2, holdL: 'mug', kit: ['apron'], t: t }), s.k));
      },
      keeper: function (pen, t, s, M) {
        var hi = Math.sin(t * 0.4 + s.k) > 0.6;
        person(pen, frame(s.p, s.yaw), dress(M.merge(M.idle(t, s.k), hi ? M.wave(t, -1) : { aimL: [0.7, 1.0, 1.2], aimR: [-0.7, 1.0, 1.2] }, { kit: ['apron', { k: 'scarf', c: '#d8302a' }], t: t }), s.k));
      },
      captain: function (pen, t, s, M) {
        person(pen, frame([s.p[0], s.p[1], s.p[2]], Math.PI), M.merge({ sit: 'chair', seat: 1.2, hat: 'peaked', hatColour: '#1f2f5a', nod: 0.3 + 0.06 * Math.sin(t * 0.7), lean: 0.2, aimR: [-0.4 + 0.3 * Math.sin(t * 0.9), 0.9, 1.6], aimL: [0.7, 1.0, 1.5], t: t }));
      },
      stroll: function (pen, t, s, M) {
        var L = flat(s.p, s.q) || 1, v = 2.7, w = 3, per = 2 * (L / v + w), u = mod(t + s.k * 7.3, per), back = u > per / 2;
        if (back) u -= per / 2;
        var f = clamp(u * v / L, 0, 1), go = f < 1, x = lerp(s.p[0], s.q[0], back ? 1 - f : f), y = lerp(s.p[1], s.q[1], back ? 1 - f : f), z = lerp(s.p[2], s.q[2], back ? 1 - f : f);
        var yaw = Math.atan2(s.q[0] - s.p[0], s.q[2] - s.p[2]) + (back ? Math.PI : 0) + (go ? 0 : Math.PI * smooth((u - L / v) / w));
        var o = M.merge(go ? M.walk(u * v * 1.7, 0.5) : M.idle(t, s.k), { t: t });
        if (s.k % 3 === 0) { o.la = -0.5; o.lx = 0.15; o.holdL = lanternProp; } else if (s.k % 3 === 1) o.hold = 'bag';
        person(pen, frame([x, y, z], yaw), dress(o, s.k));
      },
      deckhand: function (pen, t, s, M) { person(pen, frame(s.p, Math.PI / 2), dress(M.merge(M.idle(t, s.k), { ra: -0.7 - 0.5 * Math.max(0, Math.sin(t * 2.2)), rx: 0.3, la: -0.5, lean: 0.2, nod: 0.25, t: t }), s.k)); },
      musher: function (pen, t, s, M) { person(pen, frame(s.p, Math.PI / 2), M.merge(M.idle(t, s.k), Math.sin(t * 0.5) > 0.3 ? M.wave(t, 1) : {}, { hat: fur, hatColour: '#c8a07a', kit: [{ k: 'scarf', c: '#d8302a' }, mittens('#f2a92a')], hold: 'mug', t: t })); },
      fireside: function (pen, t, s, M) {
        var k = Math.sin(t * 0.6 + s.k) > 0;
        person(pen, frame([s.p[0], s.p[1] - 1.2, s.p[2]], s.yaw), dress(M.merge({ sit: 'chair', seat: 1.2, lean: 0.25 }, k ? { aimL: [0.6, 1.1, 1.8], aimR: [-0.6, 1.1 + 0.1 * Math.sin(t * 3), 1.8] } : M.sip(t, s.k), { hold: k ? null : 'mug', t: t }), s.k));
      },
      warming: function (pen, t, s, M) { person(pen, frame(s.p, s.yaw), dress(M.merge(M.idle(t, s.k), { aimL: [0.5, 1.2 + 0.08 * Math.sin(t * 5), 1.7], aimR: [-0.5, 1.2 - 0.08 * Math.sin(t * 5), 1.7], lean: 0.1, t: t }), s.k)); },
      porter: function (pen, t, s, M) { person(pen, frame(s.p, Math.PI), M.merge(M.idle(t, s.k), { aimL: [0.9, 1.4, 1.2], aimR: [-0.9, 1.4, 1.2], hat: 'peaked', hatColour: '#d8302a', kit: [{ k: 'scarf', c: '#f8f9ff' }], t: t })); },
      // flat out on a bed of ice, a hat over the face
      sleeper: function (pen, t, s, M) {
        var F = child(frame([s.p[0], s.p[1] + 0.5 + 0.04 * Math.sin(t * 1.2), s.p[2] + 2.8], Math.PI), [0, 0, 0], -Math.PI / 2, 0, 0);
        person(pen, F, { hat: 'beanie', hatColour: '#f478a8', aimL: [0.3, 0.8, 0.9], aimR: [-0.3, 0.8, 0.9], t: t });
        pen.part(frame([s.p[0], s.p[1] + 0.9, s.p[2] + 0.9], 0), 'box', [0, 0, 0], [4.4, 0.5, 4.6], '#2a66d8');
        for (var i = 0; i < 3; i++) { var u = mod(t * 0.3 + i / 3, 1); pen.part(frame([s.p[0] + 1 + u * 2, s.p[1] + 1.6 + u * 4, s.p[2] - 2], 0), 'box', [0, 0, 0], [0.3 + u * 0.4, 0.3 + u * 0.4, 0.1], '#cfe8ff', neon(0.8 * (1 - u))); }
      },
      sofa: function (pen, t, s, M) {
        for (var i = 0; i < 2; i++) person(pen, child(frame([s.p[0], s.p[1] - 1.4, s.p[2]], s.yaw), [(i ? -1 : 1) * -1.9 + (s.yaw ? 0 : 0) + (i ? 0 : 0), 0, 0], 0, 0, 0),
          dress(M.merge({ sit: 'chair', seat: 1.4, lean: -0.12, turn: i ? 0.5 : -0.5 }, i ? M.talk(t, s.k + i) : M.sip(t, s.k + i), { hold: 'beer', t: t }), s.k + i));
      },
      dance: function (pen, t, s, M) {
        var b = t * 6.6 + s.k * 1.7, h = Math.sin(b), F = frame([s.p[0] + Math.sin(t * 0.5 + s.k) * 1.2, s.p[1], s.p[2] + Math.cos(t * 0.4 + s.k) * 1.2], Math.sin(t * 0.7 + s.k * 2) * 1.6 + s.k);
        var mv = mod(Math.floor(t / 5) + s.k, 3), o = mv === 0 ? M.cheer(t, s.k) : (mv === 1 ? { ra: -2.2 + h * 0.6, la: -0.6 - h * 0.6, rx: 0.4, lx: 0.4, sway: h * 0.14 } : { aimL: [1.4, 1.5 + h * 0.6, 0.9], aimR: [-1.4, 1.5 - h * 0.6, 0.9], twist: h * 0.4 });
        person(pen, F, dress(M.merge(o, { bob: Math.abs(h) * 0.14, ll: h * 0.2, rl: -h * 0.2, t: t }), s.k));
      },
      // round and round the Ballroom, two by two
      waltz: function (pen, t, s, M) {
        var a = t * 1.1 + s.k, c = [s.p[0] + Math.sin(t * 0.22 + s.k * 2.1) * 3, s.p[1], s.p[2] + Math.cos(t * 0.22 + s.k * 2.1) * 3];
        for (var i = 0; i < 2; i++) {
          var F = child(frame(c, a), [0, 0, i ? 0.95 : -0.95], 0, i ? Math.PI : 0, 0);
          person(pen, F, dress(M.merge(M.walk(t * 4 + i * Math.PI, 0.22), i ? { la: -1.3, lx: 0.9, aimR: [-0.6, 1.8, 1.2] } : { ra: -1.3, rx: 0.9, aimL: [0.6, 1.2, 1.2] }, { sway: 0.07 * Math.sin(t * 2.2), t: t }), s.k + i * 2));
        }
      },
      gazer: function (pen, t, s, M) { var pt = Math.sin(t * 0.5 + s.k) > 0.2; person(pen, frame(s.p, s.yaw), dress(M.merge(M.idle(t, s.k), { nod: -0.25, t: t }, pt ? { ra: -1.8, rx: 0.1 } : { aimL: [0.5, 1.5, 0.9], aimR: [-0.3, 1.6, 0.9] }), s.k)); },
      sawyer: function (pen, t, s, M) { var h = Math.sin(t * 3.4); person(pen, frame(s.p, 0), M.merge(M.idle(t, s.k), { aimL: [0.6, 1.0, 1.4 + h * 0.4], aimR: [-0.6, 1.0, 1.4 + h * 0.4], lean: 0.24 + h * 0.08, hat: 'hardhat', kit: ['apron', mittens('#f2a92a')], t: t })); },
      waiting: function (pen, t, s, M) { person(pen, frame([s.p[0], s.p[1] - 1.4, s.p[2]], 0), dress(M.merge({ sit: 'chair', seat: 1.4, nod: 0.35 + 0.2 * Math.sin(t * 0.5), lean: -0.05, aimL: [0.3, 0.6, 1.1], aimR: [-0.3, 0.6, 1.1], t: t }), s.k)); },
      waver: function (pen, t, s, M) { person(pen, frame(s.p, 0), M.merge(M.idle(t, s.k), M.wave(t, Math.floor(t / 4) % 2 ? 1 : -1), { hat: 'peaked', hatColour: '#1f4a8a', t: t })); },
      // sat on a box over a hole in the ice; now and then something bites
      fisher: function (pen, t, s, M) {
        var bite = Math.max(0, Math.sin(t * 0.35 + s.k * 1.9) - 0.86) / 0.14, jig = Math.sin(t * 2 + s.k) * 0.12;
        var fr = person(pen, frame([s.p[0], s.p[1] - 1.2, s.p[2]], s.yaw), dress({ sit: 'chair', seat: 1.2, lean: 0.18 - bite * 0.4, aimR: [-0.3, 1.0 + bite * 0.7 + jig, 1.6], aimL: [0.5, 0.8, 1.3], nod: 0.25, t: t }, s.k));
        if (!fr) return;
        var h = fr.hand.r.p, tip = [lerp(h[0], s.h[0], 0.72), h[1] + 1.1 + bite * 1.2 + jig, lerp(h[2], s.h[2], 0.72)];
        pen.rod(h, tip, 0.12, '#f2a92a', null, 'box');
        pen.rod(tip, [s.h[0], s.h[1] + bite * 1.4, s.h[2]], 0.04, '#f8f9ff', null, 'box');
        if (bite > 0.2) { var F = child(frame([s.h[0], s.h[1] + bite * 1.2, s.h[2]], s.k), [0, 0, 0], 0, 0, Math.sin(t * 22) * 0.5); pen.part(F, 'box', [0, -0.2, 0], [0.5, 1.4, 0.3], '#a8d0f0'); pen.part(F, 'box', [0, -1.0, 0], [0.8, 0.4, 0.14], '#7aa8d0'); }
      },
      organist: function (pen, t, s, M) { var h = Math.sin(t * 4.4); person(pen, frame([s.p[0], s.p[1] - 1.4, s.p[2]], 0), { sit: 'chair', seat: 1.4, lean: 0.2 + 0.1 * Math.sin(t * 0.8), aimL: [0.9 + 0.5 * Math.sin(t * 1.3), 1.5 + h * 0.12, 1.9], aimR: [-0.9 + 0.5 * Math.sin(t * 1.7), 1.5 - h * 0.12, 1.9], hat: 'tophat', kit: [{ k: 'scarf', c: '#f8f9ff' }], t: t }); },
      listener: function (pen, t, s, M) {
        var fr = person(pen, frame(s.p, Math.PI), M.merge(M.idle(t, s.k), { aimL: [1.1, 2.4, 0.2], aimR: [-0.6 + 0.2 * Math.sin(t * 3), 1.0, 1.5], nod: 0.1, t: t }));
        if (fr) { pen.part(fr.top, 'rbox', [0, 0.06, 0], [1.6, 0.2, 0.5], '#2a2636'); for (var q = -1; q <= 1; q += 2) pen.part(fr.top, 'rbox', [q * 0.86, -0.62, 0], [0.34, 0.7, 0.6], '#d8302a'); }
      },
      // up to the neck in hot water, snow on their heads
      bather: function (pen, t, s, M) {
        var o = { sit: 'ground', lean: -0.2, la: -0.7 + 0.2 * Math.sin(t * 0.9 + s.k), lx: 0.9, ra: -0.7, rx: 0.9, nod: -0.1 + 0.05 * Math.sin(t * 0.8 + s.k), turn: 0.4 * Math.sin(t * 0.3 + s.k), hat: s.k % 3 ? drift : 'beanie', hatColour: WOOL[s.k % 7], kit: s.k % 2 ? ['sunnies'] : [], t: t };
        person(pen, child(frame(s.p, s.yaw), [0, 0.35 + 0.05 * Math.sin(t * 1.1 + s.k), 0], 0, 0, 0), o);
      },
      botanist: function (pen, t, s, M) {
        var fr = person(pen, frame(s.p, s.yaw), M.merge(M.idle(t, s.k), { aimR: [-0.4, 1.6, 1.6], lean: 0.12, hat: 'sunhat', kit: ['apron'], t: t }));
        if (!fr) return;
        var H = child(fr.hand.r, [0, -0.3, 0.4], 0.5, 0, 0); pen.part(H, 'box', [0, 0, 0], [0.8, 0.9, 1.1], '#6fbf5a'); pen.part(H, 'box', [0, 0.1, 0.9], [0.2, 0.2, 0.9], '#6fbf5a');
        var q = point(H, [0, 0.1, 1.3]); for (var i = 0; i < 5; i++) { var u = mod(t * 1.8 + i / 5, 1); pen.part(frame([q[0] + Math.sin(i * 2) * 0.2 - u * 0.8, q[1] - u * 1.6, q[2] + Math.cos(i * 3) * 0.2], 0), 'box', [0, 0, 0], [0.1, 0.26, 0.1], '#8fdcff', { a: 0.9 }); }
      },
      // dark glasses, sun hat, blanket; when the tin sun goes up, so do they
      sunbather: function (pen, t, s, M) {
        var up = sunUp(t), joy = up > 0.98 && mod(t, SUN) < 24 ? 1 : 0;
        var o = { sit: 'chair', seat: 1.15, lean: -0.42 + 0.3 * joy, hat: s.k % 2 ? 'sunhat' : 'beanie', hatColour: s.k % 2 ? undefined : WOOL[s.k % 7], kit: ['sunnies', { k: 'scarf', c: WOOL[(s.k * 2) % 7] }], nod: -0.1, t: t };
        o = M.merge(o, joy ? { la: -2.7 + 0.2 * Math.sin(t * 7 + s.k), ra: -2.7 - 0.2 * Math.sin(t * 7 + s.k), lx: 0.3, rx: 0.3 } : (s.k % 3 ? { aimL: [0.9, 2.7, -0.4], aimR: [-0.9, 2.7, -0.4] } : { la: -0.5, ra: -0.5 }));
        var f = frame([s.p[0], s.p[1] - 1.15, s.p[2]], s.yaw);
        person(pen, f, o);
        pen.part(f, 'box', [0, 1.95, 1.3], [2.3, 0.3, 2.6], WOOL[(s.k * 5 + 1) % 7]); pen.part(f, 'box', [0, 1.1, 2.55], [2.3, 1.6, 0.24], WOOL[(s.k * 5 + 1) % 7]);
      },
      lifeguard: function (pen, t, s, M) { var look = Math.sin(t * 0.35) * 0.9; person(pen, frame([s.p[0], s.p[1] - 1.2, s.p[2]], s.yaw), { sit: 'chair', seat: 1.2, twist: look * 0.5, turn: look * 0.5, aimL: [0.4, 2.65, 0.95], aimR: [-0.4, 2.65, 0.95], hold: 'binoculars', hat: 'visor', hatColour: '#d8302a', kit: [{ k: 'scarf', c: '#d8302a' }, 'vest'], t: t }); },
      hoister: function (pen, t, s, M) { var on = mod(t, SUN) < 14 ? 1 : 0, a = t * 6; person(pen, frame(s.p, s.yaw), dress(on ? { aimL: [0.5, 1.5 + Math.sin(a) * 0.8, 1.4 + Math.cos(a) * 0.4], aimR: [-0.5, 1.5 + Math.sin(a) * 0.8, 1.4 + Math.cos(a) * 0.4], lean: 0.2 + 0.12 * Math.sin(a), t: t } : M.merge(M.idle(t, s.k), sunUp(t) > 0.9 ? M.clap(t, s.k) : {}, { t: t }), s.k)); }
    };
    function lanternProp(pen, h) {
      pen.part(h, 'box', [0, -0.3, 0.1], [0.1, 0.5, 0.1], '#2a2636'); pen.part(h, 'box', [0, -0.95, 0.1], [0.6, 0.85, 0.6], '#e0a048', neon());
      pen.part(h, 'box', [0, -0.5, 0.1], [0.8, 0.14, 0.8], '#2a2636'); pen.part(h, 'box', [0, -1.42, 0.1], [0.8, 0.14, 0.8], '#2a2636');
    }
    /* Everybody on the map in one list, each drawn when you are near. */
    Rigs.register('pn_folk', function (spec) {
      var list = (spec.list || []).map(function (r, i) { return { p: [r[0], r[1], r[2]], role: r[3], yaw: r[4] || 0, q: r[5], h: r[6], k: i }; });
      return {
        radius: 1e6, at: spec.p,
        draw: function (pen, t) {
          var M = global.Mannequin;
          if (!M) return;
          for (var i = 0; i < list.length; i++) {
            var s = list[i], d = away(pen, s.p[0], s.p[1], s.p[2]), dq = s.q ? away(pen, s.q[0], s.q[1], s.q[2]) : 1e9;
            if (Math.min(d, dq) > 165 || (s.p[1] < -5) !== ((pen.eye || s.p)[1] < 1)) continue;
            pen.near = d < 75;
            if (ROLES[s.role]) ROLES[s.role](pen, t, s, M);
          }
        }
      };
    });
    void child; void point; void near; void flat; void sheet;
  }

  // ==== arrival and picture ====
  /* A stand-in: the sun goes down for the last time, the lanterns are lit out
     along the line, the lights come up over the ice. */
  var Intro = global.AreaIntro;
  if (Intro && Intro.register) {
    var K = Intro.kit;
    Intro.register('rr_polarnight', {
      name: 'Polar Night Line',
      tagline: 'Ice counts heads. No more than two to a cart.',
      accent: '#5cdca0',
      cues: [[0.8, 'rr_pn_out', 0.4], [2.6, 'rr_pn_boom', 0.6], [3.4, 'rr_pn_crack', 0.5], [4.4, 'slam', 0.25]],
      shakes: [[3.4, 5, 0.3]],
      tagY: 470, tagAt: 5.0,
      setup: function () { return {}; },
      draw: function (ctx, t) {
        var down = K.seg(t, 0, 2.2), sky = ctx.createLinearGradient(0, 0, 0, 640), i;
        sky.addColorStop(0, '#0d1556'); sky.addColorStop(0.7, '#1f4f8f'); sky.addColorStop(1, down < 1 ? '#c86a4a' : '#1f7f86');
        ctx.fillStyle = sky; ctx.fillRect(0, 0, K.VW, 640);
        ctx.fillStyle = '#f2a92a'; ctx.beginPath(); ctx.arc(800, 600 + down * 130, 90, 0, K.TAU); ctx.fill();
        for (i = 0; i < 60; i++) { ctx.fillStyle = K.rgba('#ffffff', down * (0.4 + 0.5 * Math.abs(Math.sin(t * 2 + i)))); ctx.fillRect(h1(i) * K.VW, h1(i * 3) * 420, 3, 3); }
        for (i = 0; i < 40; i++) {
          ctx.fillStyle = K.rgba(i % 3 ? '#5cdca0' : '#a878e8', 0.22 * K.seg(t, 2, 4));
          ctx.fillRect(i * 40, 130 + 50 * Math.sin(i * 0.4 + t * 0.8), 42, 190);
        }
        ctx.fillStyle = '#bfe0f4'; ctx.fillRect(0, 640, K.VW, K.VH - 640);
        for (i = 0; i < 9; i++) {
          var on = K.seg(t, 0.6 + i * 0.3, 0.9 + i * 0.3), x = 160 + i * 160, y = 700 - Math.sin(i / 8 * Math.PI) * 40;
          ctx.fillStyle = '#2a2636'; ctx.fillRect(x - 4, y - 90, 8, 90);
          ctx.fillStyle = K.rgba('#ffb040', 0.3 + 0.7 * on); ctx.fillRect(x - 14, y - 116, 28, 32);
          K.additive(ctx, function () { K.dot(ctx, '#ffb040', x, y - 100, 90, 0.5 * on, 20); });
        }
      },
      title: function (ctx, t, d, run) {
        var k = K.outBack(K.seg(t, 4.2, 4.7), 1.3), name = (run.info.name || 'Polar Night Line').toUpperCase();
        if (k <= 0) return;
        ctx.save(); ctx.translate(800, 330); ctx.scale(k, k);
        var size = K.fitSize(ctx, name, 'bold #px ' + K.HEAVY, 120, 1300, 0.04);
        ctx.font = 'bold ' + size + 'px ' + K.HEAVY; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.lineWidth = 16; ctx.strokeStyle = '#14204e'; ctx.strokeText(name, 0, 0);
        ctx.fillStyle = '#d8f8ff'; ctx.fillText(name, 0, 0);
        ctx.restore();
      }
    });
  }
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    Thumbs.registerWorld('rr_polarnight', {
      sky: { top: '#0d1556', horizon: '#1f7f86', sun: [-0.42, 0.62, 0.42], clouds: 0, tint: '#9fc4ff' },
      camera: [[-30, 16, 40], [2, 8, -6], 54],
      build: function (parts, k) {
        k.box([0, -0.5, 0], [260, 1, 220], '#d8f0ff', { st: 1 });
        k.box([0, 0.08, 6], [90, 0.2, 14], '#3fc4e6');
        k.box([0, 0.4, 6], [160, 0.4, 5.6], '#6a4a38');
        k.box([0, 0.8, 4.4], [160, 0.3, 0.4], '#98a2c8', { m: 'metal' }); k.box([0, 0.8, 7.6], [160, 0.3, 0.4], '#98a2c8', { m: 'metal' });
        // the Patience, upright in the ice behind, her lights lit
        k.box([8, 6, -30], [70, 12, 16], '#6a3a2a'); k.box([8, 12.6, -30], [72, 1.6, 17], '#f2a92a');
        for (var m = -1; m <= 1; m++) { k.box([8 + m * 22, 30, -30], [1.6, 36, 1.6], '#4a2c1e'); k.box([8 + m * 22, 32, -30], [18, 1, 1], '#4a2c1e'); }
        for (var i = 0; i < 9; i++) k.box([-22 + i * 7.5, 6, -21.9], [2, 2, 0.3], '#ffb84a', { m: 'neon' });
        for (i = 0; i < 26; i++) k.box([-130 + i * 10, 58 + 10 * Math.sin(i * 0.6), -110], [10.4, 40, 1], i % 4 === 3 ? '#a878e8' : '#4ad0a0', { m: 'neon', a: 0.4 });
        k.box([0, 3.4, 6], [8, 3.6, 5], '#d8302a'); k.box([0, 5.6, 6], [7, 1.2, 4], '#1c1e2c');
        k.player(-7, 7, 1.6, { anim: 'run', time: 0.2 }); k.player(-8, 3.4, 1.6, { anim: 'run', time: 0.5 });
        k.player(12, 14, -2.4, { anim: 'idle', time: 0.3 });
      }
    });
  }
})(window);
