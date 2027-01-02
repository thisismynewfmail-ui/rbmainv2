/* Rail Rivals -- The Attic Layout (app/game/maps/events/rail_rivals/attic.py).

   One script for the line, loaded with the game after the world's own and
   on the world page for its picture:

   * its sounds: Biscuit (a purr, a miaow, a chirp, a thump, the swish of a
     tail), the treats tin, the laser pen, rain on tiles, thunder, a tin
     train's whistle, the music box, the wireless, the toy piano a note to a
     key, the sewing machine, dominoes, the clock;
   * its painted faces (decals): newspapers, crayon drawings, playing cards,
     photographs, luggage labels, the mirror, clock faces, tabby fur;
   * Biscuit herself, all boxes: strolling, trotting, leaping, sitting to
     wash, curled up asleep, stretching (cat());
   * her twist as the Game View draws it (RailTwists.cat; its server side is
     app/game/worlds/area_rules/rail_rivals/attic.py): where she is along the
     legs the server gave her, the red dot she is after, the pens, the
     treats tins, her ball of wool, the panel, the prompts;
   * its moving scenery (rigs): fifty-odd kinds, from the train on the high
     shelf to the ballerina in the music box;
   * short arrival and world-page pictures, at the end. */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2;

  function flat(a, b) { return Math.hypot(a[0] - b[0], a[2] - b[2]); }
  function clamp(v, a, b) { return v < a ? a : (v > b ? b : v); }
  function smooth(k) { k = clamp(k, 0, 1); return k * k * (3 - 2 * k); }
  function h1(n) { var s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); }
  function mix(a, b, k) { return a + (b - a) * k; }
  function lerp3(a, b, k) { return [mix(a[0], b[0], k), mix(a[1], b[1], k), mix(a[2], b[2], k)]; }
  function frac(v) { return v - Math.floor(v); }
  function seeded(n) {
    var x = (n * 2654435761) % 4294967296;
    return function () { x = (x * 1664525 + 1013904223) % 4294967296; return x / 4294967296; };
  }
  function R() { return global.Rigs; }

  // ============================================================= sounds
  var GA = global.GameAudio;
  var SCALE = [0, 2, 4, 5, 7, 9, 11];
  if (GA && GA.register) {
    GA.register('rr_attic_purr', function (vol) {
      for (var i = 0; i < 9; i++) {
        this.later(i * 95, function () { this.noise({ filter: 'lowpass', freq: 190, freqEnd: 110, dur: 0.075, gain: 0.2 * vol }); });
      }
      this.tone({ type: 'sawtooth', freq: 26, freqEnd: 24, dur: 0.86, gain: 0.05 * vol });
    });
    GA.register('rr_attic_miaow', function (vol) {
      this.tone({ type: 'sawtooth', freq: 420, freqEnd: 760, dur: 0.22, gain: 0.045 * vol });
      this.later(190, function () { this.tone({ type: 'sawtooth', freq: 760, freqEnd: 380, dur: 0.42, gain: 0.05 * vol }); });
      this.later(150, function () { this.tone({ type: 'triangle', freq: 1500, freqEnd: 900, dur: 0.4, gain: 0.025 * vol }); });
    });
    GA.register('rr_attic_chirp', function (vol) {
      for (var i = 0; i < 4; i++) {
        this.later(i * 62, function () { this.tone({ type: 'sawtooth', freq: 640, freqEnd: 900, dur: 0.05, gain: 0.04 * vol }); });
      }
    });
    GA.register('rr_attic_thump', function (vol) {
      this.tone({ type: 'sine', freq: 82, freqEnd: 34, dur: 0.24, gain: 0.3 * vol });
      this.noise({ filter: 'lowpass', freq: 420, freqEnd: 90, dur: 0.16, gain: 0.14 * vol });
    });
    GA.register('rr_attic_swish', function (vol) {
      this.noise({ filter: 'bandpass', freq: 500, freqEnd: 1900, dur: 0.24, gain: 0.16 * vol });
      this.later(180, function () { this.noise({ filter: 'bandpass', freq: 1500, freqEnd: 400, dur: 0.2, gain: 0.1 * vol }); });
    });
    GA.register('rr_attic_tin', function (vol) {
      [0, 90, 170, 300, 380, 460].forEach(function (ms) {
        this.later(ms, function () {
          this.noise({ filter: 'bandpass', freq: 4200, freqEnd: 3000, dur: 0.05, gain: 0.14 * vol });
          this.tone({ type: 'triangle', freq: 1700, freqEnd: 1500, dur: 0.05, gain: 0.03 * vol });
        });
      }, this);
    });
    GA.register('rr_attic_pen', function (vol) {
      this.tone({ type: 'square', freq: 1800, dur: 0.03, gain: 0.05 * vol });
      this.later(70, function () { this.tone({ type: 'sine', freq: 2600, freqEnd: 3400, dur: 0.26, gain: 0.035 * vol }); });
    });
    GA.register('rr_attic_boing', function (vol) {
      this.tone({ type: 'triangle', freq: 180, freqEnd: 520, dur: 0.16, gain: 0.12 * vol });
      this.later(150, function () { this.tone({ type: 'triangle', freq: 520, freqEnd: 240, dur: 0.3, gain: 0.08 * vol }); });
    });
    GA.register('rr_attic_rain', function (vol) {
      for (var i = 0; i < 8; i++) {
        this.later(i * 130 + Math.random() * 90, function () { this.noise({ filter: 'highpass', freq: 5200, dur: 0.04, gain: 0.018 * vol }); });
      }
    });
    GA.register('rr_attic_thunder', function (vol) {
      this.noise({ filter: 'lowpass', freq: 260, freqEnd: 60, dur: 2.2, gain: 0.16 * vol });
      this.later(400, function () { this.noise({ filter: 'lowpass', freq: 150, freqEnd: 50, dur: 1.9, gain: 0.12 * vol }); });
    });
    GA.register('rr_attic_toot', function (vol) {
      this.tone({ type: 'square', freq: 1040, dur: 0.16, gain: 0.03 * vol });
      this.tone({ type: 'square', freq: 1310, dur: 0.16, gain: 0.024 * vol });
      this.later(230, function () {
        this.tone({ type: 'square', freq: 1040, dur: 0.34, gain: 0.03 * vol });
        this.tone({ type: 'square', freq: 1310, dur: 0.34, gain: 0.024 * vol });
      });
    });
    GA.register('rr_attic_musicbox', function (vol) {
      // a tune of its own, plucked: up the comb and down again
      [0, 4, 7, 4, 9, 7, 4, 2, 0, 2, 4, 7].forEach(function (n, i) {
        this.later(i * 260, function () {
          this.tone({ type: 'sine', freq: 1046.5 * Math.pow(2, n / 12), dur: 0.7, gain: 0.03 * vol });
          this.tone({ type: 'triangle', freq: 2093 * Math.pow(2, n / 12), dur: 0.2, gain: 0.01 * vol });
        });
      }, this);
    });
    GA.register('rr_attic_wireless', function (vol) {
      this.noise({ filter: 'bandpass', freq: 1800, freqEnd: 900, dur: 0.5, gain: 0.03 * vol });
      [0, 3, 7, 10, 7].forEach(function (n, i) {
        this.later(420 + i * 210, function () { this.tone({ type: 'sawtooth', freq: 330 * Math.pow(2, n / 12), dur: 0.2, gain: 0.014 * vol }); });
      }, this);
    });
    GA.register('rr_attic_stitch', function (vol) {
      for (var i = 0; i < 12; i++) {
        this.later(i * 60, function () { this.noise({ filter: 'bandpass', freq: 2400, dur: 0.02, gain: 0.07 * vol }); });
      }
    });
    GA.register('rr_attic_clack', function (vol) {
      this.tone({ type: 'square', freq: 900, freqEnd: 500, dur: 0.03, gain: 0.06 * vol });
      this.noise({ filter: 'bandpass', freq: 2600, dur: 0.03, gain: 0.08 * vol });
    });
    GA.register('rr_attic_tock', function (vol) {
      this.tone({ type: 'square', freq: 420, freqEnd: 300, dur: 0.03, gain: 0.05 * vol });
    });
    GA.register('rr_attic_zap', function (vol) {
      this.noise({ filter: 'highpass', freq: 3200, freqEnd: 6000, dur: 0.12, gain: 0.08 * vol });
      this.tone({ type: 'sawtooth', freq: 120, freqEnd: 60, dur: 0.12, gain: 0.05 * vol });
    });
    GA.register('rr_attic_hoot', function (vol) {
      this.tone({ type: 'triangle', freq: 660, freqEnd: 520, dur: 0.2, gain: 0.05 * vol });
      this.later(230, function () { this.tone({ type: 'triangle', freq: 520, freqEnd: 420, dur: 0.24, gain: 0.05 * vol }); });
    });
    for (var note = 0; note < 21; note++) {
      (function (n) {
        GA.register('rr_attic_key' + n, function (vol) {
          var f = 261.63 * Math.pow(2, (SCALE[n % 7] + 12 * Math.floor(n / 7)) / 12);
          this.tone({ type: 'triangle', freq: f, dur: 0.5, gain: 0.09 * vol });
          this.tone({ type: 'sine', freq: f * 3.01, dur: 0.16, gain: 0.03 * vol });
        });
      })(note);
    }
  }

  // ============================================================= decals
  var T = global.Textures;
  var S = (T && T.CELL) || 128;
  function painter(name, fn) { if (T && T.registerPainter) T.registerPainter(name, fn); }
  function box(c, x, y, w, h, colour) { c.fillStyle = colour; c.fillRect(x, y, w, h); }
  function disc(c, x, y, r, colour) { c.fillStyle = colour; c.beginPath(); c.arc(x, y, r, 0, TAU); c.fill(); }
  function oval(c, x, y, rx, ry, colour, turn) { c.fillStyle = colour; c.beginPath(); c.ellipse(x, y, rx, ry, turn || 0, 0, TAU); c.fill(); }
  function shape(c, pts, colour) {
    c.fillStyle = colour; c.beginPath();
    pts.forEach(function (p, i) { if (i) c.lineTo(p[0], p[1]); else c.moveTo(p[0], p[1]); });
    c.closePath(); c.fill();
  }
  function line(c, pts, colour, w) {
    c.strokeStyle = colour; c.lineWidth = w; c.lineCap = 'round'; c.lineJoin = 'round'; c.beginPath();
    pts.forEach(function (p, i) { if (i) c.lineTo(p[0], p[1]); else c.moveTo(p[0], p[1]); });
    c.stroke();
  }
  function words(c, text, x, y, size, colour, font, align) {
    c.fillStyle = colour; c.font = (font || 'bold') + ' ' + size + 'px ' + (font && font.indexOf('italic') >= 0 ? 'Georgia, serif' : 'Verdana, sans-serif');
    c.textAlign = align || 'center'; c.textBaseline = 'middle'; c.fillText(text, x, y);
  }

  painter('attic_note', function (c) {
    box(c, 0, 0, S, S, '#fff2a0'); box(c, 0, 0, S, 16, '#f6e07a');
    ['Gone for teabags.', 'DO NOT touch the', 'green switch.', 'The cat HAS been', 'fed, whatever', 'she says.'].forEach(function (t, i) {
      words(c, t, 64, 28 + i * 14, 12, '#2a3a8a', 'italic bold');
    });
    words(c, 'love, Gran xx', 78, 116, 12, '#b8322a', 'italic bold');
  });
  painter('attic_comic', function (c) {
    box(c, 0, 0, S, S, '#fffaf0');
    [['#5ab8e8', 4, 4, 74, 56], ['#f6c832', 82, 4, 42, 56], ['#e85a4a', 4, 64, 42, 60], ['#7ad06a', 50, 64, 74, 60]].forEach(function (p) {
      box(c, p[1], p[2], p[3], p[4], p[0]); c.strokeStyle = '#1a1a22'; c.lineWidth = 2; c.strokeRect(p[1], p[2], p[3], p[4]);
    });
    disc(c, 32, 34, 12, '#ffffff'); shape(c, [[40, 40], [58, 52], [44, 30]], '#ffffff'); words(c, 'POW', 34, 34, 11, '#d8322a');
    shape(c, [[90, 52], [103, 14], [116, 52]], '#8a3ab0'); disc(c, 103, 18, 7, '#ffdcb0');
    disc(c, 25, 92, 13, '#ffdcb0'); box(c, 14, 100, 22, 22, '#2a4aa8');
    shape(c, [[60, 118], [88, 72], [116, 118]], '#f6f2e8'); words(c, 'ZZZ', 88, 106, 14, '#1a1a22');
  });
  function news(seed, head, sub, picture) {
    return function (c) {
      var rnd = seeded(seed);
      box(c, 0, 0, S, S, '#e6e0cf');
      words(c, 'THE GLUEHAM GAZETTE', 64, 9, 8, '#2a2622');
      box(c, 4, 15, S - 8, 1.5, '#2a2622');
      head.forEach(function (t, i) { words(c, t, 64, 27 + i * 15, 14, '#1a1816'); });
      var y = 22 + head.length * 15;
      words(c, sub, 64, y + 4, 7, '#4a4640'); y += 11;
      picture(c, 6, y, 54, 44);
      for (var col = 0; col < 2; col++) {
        for (var k = 0; k < (col ? 16 : 5); k++) {
          var yy = col ? y + k * 4.4 : y + 48 + k * 4.4;
          if (yy > S - 5) break;
          box(c, col ? 66 : 6, yy, 50 + rnd() * 6 - (k % 5 === 4 ? 24 : 0), 1.7, '#7a746a');
        }
      }
    };
  }
  painter('attic_news1', news(3, ['LOCAL WOMAN', 'BUILDS MOUNTAIN'], '"it was that or a bungalow"', function (c, x, y, w, h) {
    box(c, x, y, w, h, '#b8b2a4'); shape(c, [[x + 4, y + h], [x + 26, y + 6], [x + 50, y + h]], '#5a564e'); shape(c, [[x + 20, y + 14], [x + 26, y + 6], [x + 32, y + 14]], '#f2eee2');
  }));
  painter('attic_news2', news(7, ['CAT DENIES', 'EVERYTHING'], 'express 40 minutes late, warm patch found', function (c, x, y, w, h) {
    box(c, x, y, w, h, '#c2bcae'); disc(c, x + 27, y + 26, 14, '#4a463e'); shape(c, [[x + 14, y + 18], [x + 16, y + 4], [x + 25, y + 14]], '#4a463e');
    shape(c, [[x + 40, y + 18], [x + 38, y + 4], [x + 29, y + 14]], '#4a463e'); disc(c, x + 22, y + 24, 2.6, '#f2eee2'); disc(c, x + 32, y + 24, 2.6, '#f2eee2');
  }));
  function wax(c, pts, colour, w) {
    // a crayon goes over a line twice and misses a little
    line(c, pts, colour, w);
    c.globalAlpha = 0.5; line(c, pts.map(function (p, i) { return [p[0] + (i % 2 ? 1.6 : -1.2), p[1] + 1.2]; }), colour, w * 0.6); c.globalAlpha = 1;
  }
  painter('attic_crayon1', function (c) {
    c.clearRect(0, 0, S, S);
    for (var k = 0; k < 9; k++) { var a = k * TAU / 9; wax(c, [[92 + Math.cos(a) * 20, 28 + Math.sin(a) * 20], [92 + Math.cos(a) * 30, 28 + Math.sin(a) * 30]], '#f6a81a', 4); }
    disc(c, 92, 28, 15, '#f6c81a');
    wax(c, [[14, 112], [14, 66], [40, 40], [66, 66], [66, 112], [14, 112]], '#c8281e', 5);
    wax(c, [[14, 66], [66, 66]], '#c8281e', 4); wax(c, [[34, 112], [34, 88], [46, 88], [46, 112]], '#2a4ab8', 4);
    wax(c, [[4, 116], [40, 113], [80, 117], [124, 114]], '#2f8a3a', 6);
    wax(c, [[92, 114], [92, 84]], '#7a4a1e', 5); disc(c, 92, 76, 13, 'rgba(47,138,58,0.85)');
  });
  painter('attic_crayon2', function (c) {
    c.clearRect(0, 0, S, S);
    // the cat, as seen by somebody aged seven
    wax(c, [[30, 74], [28, 40], [42, 54], [60, 54], [74, 40], [74, 74], [62, 90], [42, 90], [30, 74]], '#e07a1a', 6);
    disc(c, 42, 68, 4, '#1a7a2a'); disc(c, 62, 68, 4, '#1a7a2a'); wax(c, [[48, 78], [52, 82], [56, 78]], '#d83a6a', 3);
    [[18, 74], [16, 80], [86, 74], [88, 80]].forEach(function (p) { wax(c, [[p[0] < 50 ? 34 : 70, 78], p], '#2a2a2a', 1.6); });
    wax(c, [[74, 86], [104, 92], [110, 112], [44, 114], [40, 90]], '#e07a1a', 6);
    wax(c, [[110, 108], [122, 90], [114, 74]], '#e07a1a', 6);
    words(c, 'BISCIT', 66, 18, 20, '#2a4ab8');
  });
  painter('attic_crayon3', function (c) {
    c.clearRect(0, 0, S, S);
    wax(c, [[8, 86], [120, 86]], '#3a3a3a', 4);
    for (var k = 0; k < 8; k++) wax(c, [[14 + k * 14, 82], [14 + k * 14, 92]], '#7a4a1e', 3);
    wax(c, [[16, 76], [16, 50], [52, 50], [52, 36], [76, 36], [76, 76], [16, 76]], '#c8281e', 5);
    wax(c, [[26, 50], [26, 36], [36, 36], [36, 50]], '#2a2a2a', 4); disc(c, 28, 80, 7, '#2a4ab8'); disc(c, 62, 80, 7, '#2a4ab8');
    wax(c, [[84, 76], [84, 54], [116, 54], [116, 76], [84, 76]], '#2f8a3a', 5); disc(c, 94, 80, 6, '#2a4ab8'); disc(c, 108, 80, 6, '#2a4ab8');
    [[34, 22, 7], [46, 14, 9], [62, 10, 10]].forEach(function (p) { c.strokeStyle = '#8a8a92'; c.lineWidth = 3; c.beginPath(); c.arc(p[0], p[1], p[2], 0, TAU); c.stroke(); });
    words(c, 'CHOO CHOO', 64, 110, 15, '#8a2ab0');
  });
  function card(rank, suit, colour, figure) {
    return function (c) {
      box(c, 0, 0, S, S, '#fdfaf2'); c.strokeStyle = '#c8c0b0'; c.lineWidth = 2; c.strokeRect(2, 2, S - 4, S - 4);
      [[17, 20, 0], [S - 17, S - 20, Math.PI]].forEach(function (p) {
        c.save(); c.translate(p[0], p[1]); c.rotate(p[2]); words(c, rank, 0, 0, 24, colour); words(c, suit, 0, 21, 18, colour); c.restore();
      });
      figure(c, colour);
    };
  }
  function royal(crown, robe) {
    return function (c, colour) {
      c.strokeStyle = '#2a3a8a'; c.lineWidth = 2; c.strokeRect(32, 12, 64, 104);
      [0, 1].forEach(function (k) {
        c.save(); c.translate(64, 64); c.rotate(k * Math.PI);
        shape(c, [[-30, 0], [-20, -22], [20, -22], [30, 0]], robe); box(c, -4, -22, 8, 22, '#f6c832');
        disc(c, 0, -32, 11, '#ffdcb4'); box(c, -12, -46, 24, 6, crown); shape(c, [[-12, -46], [-12, -54], [-5, -48], [0, -55], [5, -48], [12, -54], [12, -46]], crown);
        box(c, -5, -34, 3, 3, '#2a2a2a'); box(c, 3, -34, 3, 3, '#2a2a2a'); box(c, -3, -27, 6, 2, colour); c.restore();
      });
    };
  }
  painter('attic_card_k', card('K', '\u2665', '#c8281e', royal('#f6b81a', '#c8281e')));
  painter('attic_card_q', card('Q', '\u2660', '#22222a', royal('#f6b81a', '#2a4aa8')));
  painter('attic_card_a', card('A', '\u2666', '#c8281e', function (c) { shape(c, [[64, 22], [94, 64], [64, 106], [34, 64]], '#c8281e'); shape(c, [[64, 36], [83, 64], [64, 92], [45, 64]], '#e8584a'); }));
  painter('attic_card_back', function (c) {
    box(c, 0, 0, S, S, '#fdfaf2'); box(c, 7, 7, S - 14, S - 14, '#b8242a');
    for (var i = 0; i < 9; i++) for (var j = 0; j < 9; j++) {
      shape(c, [[14 + i * 12.5, 8 + j * 12.5], [20 + i * 12.5, 14 + j * 12.5], [14 + i * 12.5, 20 + j * 12.5], [8 + i * 12.5, 14 + j * 12.5]], (i + j) % 2 ? '#f6d8c8' : '#d8584a');
    }
    disc(c, 64, 64, 21, '#fdfaf2'); disc(c, 64, 64, 17, '#b8242a'); shape(c, [[64, 52], [76, 64], [64, 76], [52, 64]], '#f6c832');
  });
  painter('attic_clock', function (c) {
    // the numbers and no hands: where a clock's hands are drawn, they move
    disc(c, 64, 64, 63, '#fbf6e6'); c.strokeStyle = '#3a2a1a'; c.lineWidth = 3; c.beginPath(); c.arc(64, 64, 59, 0, TAU); c.stroke();
    ['XII', 'I', 'II', 'III', 'IIII', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI'].forEach(function (t, i) {
      var a = i * TAU / 12; c.save(); c.translate(64 + Math.sin(a) * 47, 64 - Math.cos(a) * 47); c.rotate(a); words(c, t, 0, 0, 13, '#2a1e14', 'bold italic'); c.restore();
    });
    for (var k = 0; k < 60; k++) { var b = k * TAU / 60; line(c, [[64 + Math.sin(b) * 56, 64 - Math.cos(b) * 56], [64 + Math.sin(b) * (k % 5 ? 58 : 54), 64 - Math.cos(b) * (k % 5 ? 58 : 54)]], '#2a1e14', k % 5 ? 1 : 2.4); }
    words(c, 'GOING STRONG', 64, 82, 7, '#7a5a3a');
  });
  painter('attic_coin', function (c) {
    c.clearRect(0, 0, S, S); disc(c, 64, 64, 60, '#d8a83a'); disc(c, 64, 64, 52, '#eac25a'); c.strokeStyle = '#a87a1e'; c.lineWidth = 3; c.beginPath(); c.arc(64, 64, 52, 0, TAU); c.stroke();
    // one old penny, and on it a cat
    disc(c, 60, 54, 17, '#b8862a'); shape(c, [[46, 46], [46, 26], [58, 40]], '#b8862a'); shape(c, [[74, 46], [74, 26], [62, 40]], '#b8862a'); shape(c, [[42, 96], [50, 66], [74, 66], [84, 96]], '#b8862a');
    for (var i = 0; i < 30; i++) { var a = i * TAU / 30; disc(c, 64 + Math.cos(a) * 56, 64 + Math.sin(a) * 56, 1.6, '#a87a1e'); }
  });
  painter('attic_dial', function (c) {
    var g = c.createLinearGradient(0, 0, 0, S); g.addColorStop(0, '#fff2c8'); g.addColorStop(1, '#ffd88a'); c.fillStyle = g; c.fillRect(0, 0, S, S);
    [['MOON', 14], ['CELLAR', 34], ['PERTH', 54], ['NOISE', 74], ['TEA', 94], ['CATS', 113]].forEach(function (t, i) {
      c.save(); c.translate(t[1], i % 2 ? 40 : 96); c.rotate(-0.5); words(c, t[0], 0, 0, 11, '#7a3a14'); c.restore();
    });
    for (var i = 0; i < 25; i++) box(c, 6 + i * 4.8, 62, 1.4, i % 4 ? 6 : 12, '#a84a1e');
    box(c, 4, 60, 120, 1.6, '#a84a1e'); words(c, 'LONG WAVE', 30, 118, 8, '#7a3a14'); words(c, 'SHORT WAVE', 94, 118, 8, '#7a3a14');
  });
  painter('attic_film', function (c) {
    box(c, 0, 0, S, S, '#e8f0ff'); shape(c, [[0, 84], [40, 60], [80, 78], [128, 54], [128, 128], [0, 128]], '#8a96a8');
    box(c, 70, 66, 34, 20, '#2a2e38'); box(c, 92, 54, 12, 14, '#2a2e38'); box(c, 74, 56, 5, 10, '#2a2e38'); disc(c, 78, 88, 5, '#2a2e38'); disc(c, 96, 88, 5, '#2a2e38');
    [[76, 48, 5], [70, 40, 7], [60, 32, 8]].forEach(function (p) { disc(c, p[0], p[1], p[2], '#ffffff'); }); box(c, 0, 92, 128, 3, '#3a3e48');
    disc(c, 28, 74, 6, '#3a3e48'); box(c, 23, 80, 11, 14, '#3a3e48');
  });
  painter('attic_glass', function (c) {
    var g = c.createLinearGradient(0, 0, S, S); g.addColorStop(0, '#dff2f8'); g.addColorStop(0.5, '#a8cedc'); g.addColorStop(1, '#cfe8f0'); c.fillStyle = g; c.fillRect(0, 0, S, S);
    c.globalAlpha = 0.5; shape(c, [[10, 128], [60, 0], [84, 0], [34, 128]], '#ffffff'); shape(c, [[50, 128], [100, 0], [108, 0], [58, 128]], '#ffffff'); c.globalAlpha = 1;
  });
  painter('attic_glasswin', function (c) {
    box(c, 0, 0, S, S, '#3a3438'); var cs = ['#e8483a', '#f6c832', '#3a8ad8', '#3aa655', '#8a4ac0', '#f08ab0'], rnd = seeded(9);
    for (var i = 0; i < 4; i++) for (var j = 0; j < 7; j++) box(c, 8 + i * 29, 22 + j * 14.6, 25, 11.4, cs[Math.floor(rnd() * cs.length)]);
    c.fillStyle = '#b8b0a0'; c.beginPath(); c.moveTo(0, 0); c.lineTo(S, 0); c.lineTo(S, 60); c.quadraticCurveTo(118, 14, 64, 4); c.quadraticCurveTo(10, 14, 0, 60); c.fill();
    disc(c, 64, 40, 13, '#ffe9a8'); disc(c, 64, 40, 8, '#e8483a');
  });
  painter('attic_grille', function (c) {
    box(c, 0, 0, S, S, '#c8a468');
    for (var i = 0; i < 32; i++) { box(c, i * 4, 0, 1.6, S, 'rgba(90,50,20,0.35)'); box(c, 0, i * 4, S, 1.6, 'rgba(255,240,200,0.3)'); }
    c.strokeStyle = '#6a3a1a'; c.lineWidth = 7; for (var k = 0; k < 5; k++) { c.beginPath(); c.arc(64, 128, 28 + k * 24, Math.PI, 0); c.stroke(); }
    for (k = -2; k < 3; k++) line(c, [[64, 128], [64 + k * 34, 0]], '#6a3a1a', 5);
  });
  painter('attic_harlequin', function (c) {
    box(c, 0, 0, S, S, '#7a4ac0'); var cs = ['#f6c832', '#e8483a', '#3aa655', '#3a8ad8'];
    for (var i = 0; i < 5; i++) for (var j = 0; j < 4; j++) if ((i + j) % 2 === 0) shape(c, [[i * 32, j * 42 - 21], [i * 32 + 16, j * 42], [i * 32, j * 42 + 21], [i * 32 - 16, j * 42]], cs[(i + j * 3) % 4]);
    c.strokeStyle = '#f6d86a'; c.lineWidth = 8; c.strokeRect(4, 4, S - 8, S - 8); disc(c, 64, 64, 21, '#f6d86a'); words(c, '?', 64, 67, 34, '#7a4ac0');
  });
  painter('attic_letter', function (c) {
    box(c, 0, 0, S, S, '#fffdf4');
    ['Dear Sir,', 'I return the mousetrap.', 'It has been in the attic', 'nine years and the mice', 'use it as a bench.', 'Please send more', 'chedd'].forEach(function (t, i) {
      c.fillStyle = '#2a2a34'; c.font = (i ? '10px' : 'bold 11px') + ' "Courier New", monospace'; c.textAlign = 'left'; c.textBaseline = 'middle'; c.fillText(t, 8, 18 + i * 15);
    });
  });
  painter('attic_louvre', function (c) { box(c, 0, 0, S, S, '#2a2622'); for (var i = 0; i < 8; i++) { box(c, 8, 8 + i * 14.5, S - 16, 9, '#8a7a64'); box(c, 8, 8 + i * 14.5, S - 16, 2.4, '#b8a888'); } });
  painter('attic_map', function (c) {
    box(c, 0, 0, S, S, '#f0e2b8'); c.globalAlpha = 0.4; for (var i = 1; i < 4; i++) { box(c, i * 32, 0, 1.5, S, '#8a6a3a'); box(c, 0, i * 32, S, 1.5, '#8a6a3a'); } c.globalAlpha = 1;
    shape(c, [[10, 30], [44, 14], [90, 20], [118, 48], [108, 92], [64, 112], [22, 96]], '#b8d08a'); line(c, [[18, 88], [44, 62], [70, 74], [104, 34]], '#d8322a', 3.4);
    [[40, 34], [48, 30], [56, 34]].forEach(function (p) { shape(c, [[p[0] - 7, p[1] + 8], [p[0], p[1] - 6], [p[0] + 7, p[1] + 8]], '#8a7a5a'); });
    line(c, [[98, 28], [110, 40]], '#2a2a2a', 4); line(c, [[110, 28], [98, 40]], '#2a2a2a', 4); words(c, 'CHEESE', 82, 98, 11, '#6a4a2a', 'italic bold');
  });
  painter('attic_matchlabel', function (c) {
    box(c, 0, 0, S, S, '#f6d23a'); box(c, 6, 6, S - 12, S - 12, '#d8322a'); box(c, 12, 12, S - 24, S - 24, '#f6e8b8');
    line(c, [[64, 104], [64, 58]], '#c89a5a', 7); disc(c, 64, 54, 9, '#8a1e18'); c.fillStyle = '#f6a81a'; c.beginPath(); c.moveTo(64, 20); c.quadraticCurveTo(84, 44, 74, 58); c.quadraticCurveTo(64, 66, 54, 58); c.quadraticCurveTo(44, 44, 64, 20); c.fill();
    disc(c, 64, 50, 5, '#fff6c8'); words(c, 'GLOW', 30, 84, 14, '#8a1e18'); words(c, 'WORM', 98, 84, 14, '#8a1e18'); words(c, 'SAFETY MATCHES - AVERAGE 47', 64, 110, 6, '#8a1e18');
  });
  painter('attic_meter', function (c) {
    box(c, 0, 0, S, S, '#f2ead2'); c.strokeStyle = '#2a2622'; c.lineWidth = 4; c.beginPath(); c.arc(64, 98, 62, Math.PI * 1.12, Math.PI * 1.88); c.stroke();
    c.strokeStyle = '#d8322a'; c.lineWidth = 9; c.beginPath(); c.arc(64, 98, 56, Math.PI * 1.7, Math.PI * 1.88); c.stroke();
    for (var k = 0; k < 9; k++) { var a = Math.PI * (1.12 + k * 0.095); line(c, [[64 + Math.cos(a) * 62, 98 + Math.sin(a) * 62], [64 + Math.cos(a) * 52, 98 + Math.sin(a) * 52]], '#2a2622', 3); }
    line(c, [[64, 98], [98, 52]], '#d8322a', 4); disc(c, 64, 98, 9, '#2a2622'); words(c, 'CHUFFS', 64, 78, 12, '#2a2622'); words(c, 'SLOW', 20, 112, 9, '#2a2622'); words(c, 'OH DEAR', 102, 112, 9, '#d8322a');
  });
  painter('attic_mirror', function (c) {
    // a mirror with the bulb in it, and the rafters upside down
    var g = c.createLinearGradient(0, 0, 0, S); g.addColorStop(0, '#8ab4c4'); g.addColorStop(0.55, '#b8dae4'); g.addColorStop(1, '#94bccb'); c.fillStyle = g; c.fillRect(0, 0, S, S);
    c.globalAlpha = 0.22; for (var i = 0; i < 9; i++) { shape(c, [[i * 16 - 8, 0], [i * 16 - 3, 0], [64 + (i - 4) * 6, 64], [64 + (i - 4) * 5, 64]], '#6a4426'); shape(c, [[i * 16 - 8, S], [i * 16 - 3, S], [64 + (i - 4) * 6, 64], [64 + (i - 4) * 5, 64]], '#6a4426'); } c.globalAlpha = 1;
    var r = c.createRadialGradient(64, 52, 2, 64, 52, 40); r.addColorStop(0, 'rgba(255,250,220,1)'); r.addColorStop(0.18, 'rgba(255,232,160,0.9)'); r.addColorStop(1, 'rgba(255,220,140,0)'); c.fillStyle = r; c.fillRect(0, 0, S, S);
    c.globalAlpha = 0.4; shape(c, [[8, 112], [44, 20], [50, 20], [14, 112]], '#ffffff'); shape(c, [[96, 118], [116, 60], [120, 60], [101, 118]], '#ffffff'); c.globalAlpha = 1;
  });
  painter('attic_painting1', function (c) {
    // a seaside, by somebody who had been told about it
    box(c, 0, 0, S, 56, '#a8d8f0'); box(c, 0, 56, S, 36, '#3a8ab8'); box(c, 0, 92, S, 36, '#f0d898'); disc(c, 100, 24, 12, '#fff2a8');
    for (var i = 0; i < 6; i++) box(c, 8 + i * 21, 62 + (i % 3) * 9, 15, 2, '#d8eef8'); shape(c, [[40, 66], [84, 66], [76, 78], [48, 78]], '#b8322a'); shape(c, [[60, 64], [60, 30], [82, 62]], '#fdfaf0'); shape(c, [[57, 64], [57, 36], [42, 62]], '#f6e0c0');
    disc(c, 24, 104, 10, '#e8483a'); shape(c, [[14, 104], [34, 104], [24, 122]], '#e8483a'); words(c, 'Gran, aged 9', 92, 120, 8, '#7a5a2a', 'italic bold');
  });
  function photo(draw) {
    return function (c) { box(c, 0, 0, S, S, '#efe2c8'); box(c, 7, 7, S - 14, S - 14, '#b8a07c'); c.save(); c.beginPath(); c.rect(7, 7, S - 14, S - 14); c.clip(); draw(c); c.restore(); };
  }
  var SEPIA = '#5a4228', SEPIA2 = '#8a6c48', PALE = '#e0cba4';
  painter('attic_photo1', photo(function (c) {           // Gran on her motorcycle
    box(c, 7, 78, 114, 43, '#9a8058'); disc(c, 36, 92, 17, SEPIA); disc(c, 36, 92, 10, PALE); disc(c, 94, 92, 17, SEPIA); disc(c, 94, 92, 10, PALE);
    line(c, [[36, 92], [56, 70], [82, 70], [94, 92]], SEPIA, 6); line(c, [[82, 70], [90, 52]], SEPIA, 4); box(c, 50, 62, 22, 8, SEPIA);
    disc(c, 64, 28, 10, PALE); c.fillStyle = SEPIA; c.beginPath(); c.arc(64, 26, 11, Math.PI, 0); c.fill(); line(c, [[64, 40], [60, 62]], SEPIA2, 15); line(c, [[66, 44], [88, 54]], SEPIA2, 6); line(c, [[72, 36], [102, 30]], PALE, 5);
  }));
  painter('attic_photo2', photo(function (c) {           // the cat, before she was enormous
    disc(c, 64, 78, 28, SEPIA2); disc(c, 64, 48, 20, SEPIA2); shape(c, [[46, 40], [44, 16], [60, 32]], SEPIA2); shape(c, [[82, 40], [84, 16], [68, 32]], SEPIA2);
    disc(c, 56, 47, 5, PALE); disc(c, 72, 47, 5, PALE); disc(c, 56, 48, 2.4, SEPIA); disc(c, 72, 48, 2.4, SEPIA); shape(c, [[61, 56], [67, 56], [64, 60]], SEPIA); box(c, 40, 92, 48, 26, SEPIA); box(c, 40, 92, 48, 5, PALE); words(c, 'TEA', 64, 108, 12, PALE);
  }));
  painter('attic_photo3', photo(function (c) {           // two people in front of a locomotive
    box(c, 7, 40, 114, 46, SEPIA); disc(c, 34, 60, 20, SEPIA2); disc(c, 34, 60, 13, PALE); box(c, 28, 24, 12, 18, SEPIA); box(c, 7, 86, 114, 36, '#a88c62');
    [[74, 62], [96, 66]].forEach(function (p, i) { disc(c, p[0], p[1], 8, PALE); box(c, p[0] - 9, p[1] + 8, 18, 40, i ? SEPIA2 : '#3a2a1a'); }); line(c, [[80, 84], [92, 86]], PALE, 4); box(c, 62, 50, 24, 5, '#3a2a1a');
  }));
  painter('attic_rocket', function (c) {
    c.clearRect(0, 0, S, S); c.save(); c.translate(64, 62); c.rotate(0.6); shape(c, [[-14, 34], [-14, -12], [0, -46], [14, -12], [14, 34]], '#f0f4ff'); shape(c, [[-14, 14], [-30, 38], [-14, 34]], '#ff5a6a'); shape(c, [[14, 14], [30, 38], [14, 34]], '#ff5a6a');
    disc(c, 0, -8, 8, '#5ad0ff'); shape(c, [[-10, 36], [0, 62], [10, 36]], '#ffd84a'); c.restore(); [[18, 20], [108, 100], [104, 18], [20, 104]].forEach(function (p) { disc(c, p[0], p[1], 3.4, '#fff6a8'); });
  });
  painter('attic_alien', function (c) {
    c.clearRect(0, 0, S, S); oval(c, 64, 56, 27, 34, '#8aff6a'); oval(c, 52, 52, 8, 12, '#10183a', 0.35); oval(c, 76, 52, 8, 12, '#10183a', -0.35); line(c, [[56, 76], [64, 79], [72, 76]], '#10183a', 3);
    line(c, [[50, 28], [42, 8]], '#8aff6a', 4); line(c, [[78, 28], [86, 8]], '#8aff6a', 4); disc(c, 42, 8, 5, '#ffd84a'); disc(c, 86, 8, 5, '#ffd84a'); words(c, 'MIND YOUR HEAD', 64, 112, 11, '#8aff6a');
  });
  painter('attic_rosette', function (c) {
    c.clearRect(0, 0, S, S); for (var k = 0; k < 12; k++) { var a = k * TAU / 12; oval(c, 64 + Math.cos(a) * 34, 64 + Math.sin(a) * 34, 19, 10, k % 2 ? '#e8c25a' : '#f6e0a0', a); } disc(c, 64, 64, 22, '#c8322a'); disc(c, 64, 64, 14, '#f6e0a0'); disc(c, 64, 64, 6, '#c8322a');
  });
  painter('attic_sequins', function (c) { var rnd = seeded(5), cs = ['#f6c832', '#e85a9a', '#5ad0e0', '#8ae05a', '#c88af0']; box(c, 0, 0, S, S, '#8a5a2a'); for (var i = 0; i < 130; i++) { var x = rnd() * S, y = rnd() * S; disc(c, x, y, 7, cs[i % 5]); disc(c, x - 1.5, y - 1.5, 2, '#ffffff'); } });
  painter('attic_setts', function (c) { box(c, 0, 0, S, S, '#8a7c66'); var rnd = seeded(8); for (var j = 0; j < 14; j++) for (var i = 0; i < 9; i++) box(c, i * 15 + (j % 2) * 7 - 6, j * 9.4 + 0.8, 13, 7.6, ['#b8a88a', '#c4b698', '#a89a7e', '#bcae90'][Math.floor(rnd() * 4)]); });
  painter('attic_sheet', function (c) {
    box(c, 0, 0, S, S, '#fffaf0'); words(c, 'The Express Polka', 64, 11, 11, '#2a2622', 'italic bold'); var rnd = seeded(4);
    for (var s = 0; s < 3; s++) { for (var l = 0; l < 5; l++) box(c, 6, 28 + s * 34 + l * 5, 116, 1, '#5a5248'); for (var n = 0; n < 9; n++) { var x = 20 + n * 12, y = 28 + s * 34 + Math.floor(rnd() * 8) * 2.5; oval(c, x, y, 3.4, 2.6, '#1a1816', -0.3); box(c, x + 2.4, y - 14, 1.4, 14, '#1a1816'); } words(c, '\u266B', 10, 38 + s * 34, 17, '#1a1816'); }
  });
  function spine(title, back, gold) {
    return function (c) { box(c, 0, 0, S, S, back); box(c, 0, 0, S, 6, gold); box(c, 0, S - 6, S, 6, gold); c.save(); c.translate(64, 64); c.scale(1.9, 1); c.rotate(-Math.PI / 2); var size = 40; do { size -= 2; c.font = 'bold ' + size + 'px Georgia, serif'; } while (c.measureText(title).width > 104 && size > 8); c.fillStyle = gold; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(title, 0, 0); c.restore(); };
  }
  painter('attic_spine1', spine('MICE: A HISTORY', '#2a4a6a', '#f0cf72'));
  painter('attic_spine2', spine('WHERE DID I PUT IT', '#7a2f2c', '#f6e0a0'));
  painter('attic_spine3', spine('KNITTING FOR GIANTS', '#2e5a3e', '#f0cf72'));
  painter('attic_sticker1', function (c) { c.clearRect(0, 0, S, S); disc(c, 64, 64, 60, '#f6e8c8'); disc(c, 64, 64, 54, '#2f7ab8'); shape(c, [[14, 84], [44, 40], [62, 66], [80, 34], [114, 84]], '#f2f6f8'); box(c, 13, 82, 102, 5, '#f6e8c8'); words(c, 'GRAND HOTEL', 64, 96, 11, '#ffe08a'); words(c, 'THE LANDING', 64, 108, 9, '#ffe08a'); });
  painter('attic_sticker2', function (c) { box(c, 0, 0, S, S, '#fbf2dc'); box(c, 6, 6, S - 12, 58, '#f0a03a'); disc(c, 64, 60, 24, '#fff2b0'); box(c, 6, 62, S - 12, 22, '#2a9a9a'); for (var i = 0; i < 5; i++) box(c, 14 + i * 22, 68 + (i % 2) * 7, 14, 2, '#d8f4f0'); shape(c, [[30, 62], [36, 26], [42, 62]], '#5a3a1a'); [0, 1, 2, 3].forEach(function (k) { line(c, [[36, 28], [20 + k * 11, 34 - (k % 3) * 9]], '#2f8a3a', 5); }); words(c, 'CELLAR', 64, 96, 17, '#b8322a'); words(c, 'RIVIERA', 64, 113, 15, '#b8322a'); });
  painter('attic_sticker3', function (c) { box(c, 0, 0, S, S, '#b8322a'); shape(c, [[0, 0], [128, 0], [0, 128]], '#f6e8c8'); words(c, 'BY AIR', 40, 26, 18, '#2a4a8a'); words(c, '(IT FELL)', 38, 44, 11, '#2a4a8a'); shape(c, [[60, 92], [112, 66], [96, 104], [84, 90]], '#ffffff'); words(c, 'SPARE ROOM', 76, 118, 12, '#ffe6b0'); });
  painter('attic_tin', function (c) { box(c, 0, 0, S, S, '#8a2f3a'); c.strokeStyle = '#f0cf72'; c.lineWidth = 5; c.strokeRect(6, 6, S - 12, S - 12); box(c, 16, 16, 96, 60, '#f6e8c8'); shape(c, [[22, 72], [50, 40], [70, 58], [94, 30], [108, 72]], '#7aa86a'); disc(c, 92, 28, 8, '#f6c832'); words(c, 'ASSORTED', 64, 90, 16, '#f6e0a0'); words(c, 'SHORTBREAD', 64, 108, 14, '#f6e0a0'); });
  painter('attic_trap', function (c) { box(c, 0, 0, S, S, '#d8b078'); c.save(); c.translate(64, 60); disc(c, 0, 0, 40, '#c8281e'); disc(c, 0, 0, 34, '#f6e8c8'); disc(c, 0, 6, 17, '#5a4a42'); disc(c, -16, -10, 9, '#5a4a42'); disc(c, 16, -10, 9, '#5a4a42'); disc(c, -6, 2, 2.4, '#f6e8c8'); disc(c, 6, 2, 2.4, '#f6e8c8'); disc(c, 0, 13, 3, '#e88a9a'); c.restore(); words(c, 'THE LAST RESORT', 64, 114, 12, '#8a1e18'); });
  function win(curtain, light) { return function (c) { box(c, 0, 0, S, S, '#f6f0e0'); box(c, 10, 10, 108, 108, light); c.fillStyle = curtain; c.beginPath(); c.moveTo(10, 10); c.lineTo(52, 10); c.quadraticCurveTo(44, 60, 14, 84); c.lineTo(10, 84); c.fill(); c.beginPath(); c.moveTo(118, 10); c.lineTo(76, 10); c.quadraticCurveTo(84, 60, 114, 84); c.lineTo(118, 84); c.fill(); box(c, 60, 10, 8, 108, '#f6f0e0'); box(c, 10, 60, 108, 8, '#f6f0e0'); box(c, 30, 98, 18, 20, '#c8643a'); disc(c, 39, 92, 10, '#4aa84a'); box(c, 0, 118, S, 10, '#d8cdb4'); }; }
  painter('attic_win1', win('#d8483a', '#ffe9a8'));
  painter('attic_win2', win('#3a7ab8', '#fff2c8'));
  painter('attic_carton', function (c) {
    c.clearRect(0, 0, S, S); var ink = '#5a3018'; c.strokeStyle = ink; c.lineWidth = 5; c.strokeRect(5, 14, 118, 100);
    [28, 56].forEach(function (x) { shape(c, [[x - 11, 52], [x, 34], [x + 11, 52]], ink); box(c, x - 4, 50, 8, 34, ink); }); box(c, 14, 90, 56, 6, ink);
    c.fillStyle = ink; c.beginPath(); c.moveTo(82, 34); c.lineTo(110, 34); c.quadraticCurveTo(110, 64, 96, 66); c.quadraticCurveTo(82, 64, 82, 34); c.fill(); box(c, 93.6, 64, 5, 22, ink); box(c, 84, 86, 24, 6, ink); line(c, [[92, 36], [97, 48], [91, 54]], '#d8b080', 3);
  });
  // ---- her coat, and other things the rigs wear
  painter('attic_tabby', function (c) {
    c.clearRect(0, 0, S, S); c.fillStyle = 'rgba(176,86,18,0.78)';
    for (var k = 0; k < 6; k++) { var x = 10 + k * 21; c.beginPath(); c.moveTo(x, 0); c.quadraticCurveTo(x + 9, 40, x + 2, 84 - (k % 2) * 18); c.quadraticCurveTo(x + 12, 40, x + 11, 0); c.fill(); }
   
  });
  painter('attic_brow', function (c) {
    c.clearRect(0, 0, S, S); [[-1, 0], [1, 0]].forEach(function (s) { c.save(); c.translate(64, 0); c.scale(s[0], 1); c.fillStyle = 'rgba(176,86,18,0.85)'; c.beginPath(); c.moveTo(4, 0); c.lineTo(12, 0); c.lineTo(12, 34); c.lineTo(4, 44); c.fill(); c.beginPath(); c.moveTo(20, 0); c.lineTo(29, 0); c.quadraticCurveTo(27, 26, 18, 38); c.fill(); c.beginPath(); c.moveTo(64, 60); c.lineTo(64, 70); c.lineTo(40, 74); c.lineTo(42, 66); c.fill(); c.beginPath(); c.moveTo(64, 84); c.lineTo(64, 92); c.lineTo(44, 90); c.lineTo(46, 83); c.fill(); c.restore(); });
  });
  painter('attic_world', function (c) {
    c.clearRect(0, 0, S, S); var land = '#5aa84a', sand = '#d8b45a';
    oval(c, 26, 44, 17, 24, land, 0.3); oval(c, 34, 84, 9, 20, land, -0.2); oval(c, 70, 40, 13, 14, sand); oval(c, 74, 70, 13, 22, land); oval(c, 102, 38, 21, 17, land); oval(c, 110, 84, 11, 8, sand); oval(c, 64, 6, 60, 5, '#f4f8fa'); oval(c, 64, 124, 60, 6, '#f4f8fa'); words(c, 'HERE', 96, 62, 8, '#c8281e');
  });
  painter('attic_record', function (c) {
    c.clearRect(0, 0, S, S); disc(c, 64, 64, 63, '#17171c'); c.strokeStyle = 'rgba(120,120,136,0.55)'; c.lineWidth = 1; for (var r = 26; r < 62; r += 4) { c.beginPath(); c.arc(64, 64, r, 0, TAU); c.stroke(); }
    c.fillStyle = 'rgba(255,255,255,0.16)'; c.beginPath(); c.moveTo(64, 64); c.arc(64, 64, 62, -0.5, -0.1); c.fill(); c.beginPath(); c.moveTo(64, 64); c.arc(64, 64, 62, 2.64, 3.04); c.fill(); disc(c, 64, 64, 21, '#c8322a'); words(c, 'BISCUIT RAG', 64, 56, 6, '#ffe6a0'); disc(c, 64, 64, 2.4, '#fff'); words(c, '78', 64, 74, 7, '#ffe6a0');
  });
  painter('attic_paper', function (c) {
    // the nursery paper: trains and stars between faded stripes
    box(c, 0, 0, S, S, '#e6c69e'); for (var i = 0; i < 4; i++) box(c, i * 32 + 2, 0, 12, S, '#dcb48a');
    for (var j = 0; j < 4; j++) for (i = 0; i < 4; i++) { var x = i * 32 + 24, y = j * 32 + (i % 2 ? 24 : 8); if ((i + j) % 2) { box(c, x - 8, y - 2, 12, 6, '#a8604a'); box(c, x + 1, y - 7, 5, 6, '#a8604a'); box(c, x - 7, y - 7, 3, 5, '#a8604a'); disc(c, x - 5, y + 5, 2.4, '#5a7a8a'); disc(c, x + 2, y + 5, 2.4, '#5a7a8a'); } else { shape(c, [[x, y - 7], [x + 2, y - 2], [x + 7, y - 2], [x + 3, y + 1], [x + 5, y + 6], [x, y + 3], [x - 5, y + 6], [x - 3, y + 1], [x - 7, y - 2], [x - 2, y - 2]], '#c89a4a'); } }
    c.globalAlpha = 0.16; shape(c, [[0, 90], [60, 128], [0, 128]], '#6a4a2a'); c.globalAlpha = 1;
  });

  // ================================================================ Biscuit
  /* The cat, all boxes, in the frame ``f`` (her feet at its origin, facing
     its +z), about fifty units from nose to rump.  ``o.pose``: 'walk' (with
     ``phase`` and ``amp``), 'sit', 'curl', 'crouch', 'leap', 'stretch';
     ``look`` [yaw, pitch] turns her head; ``eyes`` 0 shut to 1 wide;
     ``lash`` a tail lashing round her while she sleeps ({turn, lift}). */
  var FUR = '#e8963e', FUR2 = '#d67c26', CREAM = '#fbe8c8', PINK = '#f0a0a0', TABBY = { dec: 'attic_tabby', dw: 1 };
  var EYE = '#9ae85a', PUPIL = '#141810', COLLAR = '#d8322a', GOLD = '#f6c83a';

  function tabby(o) { return { dec: 'attic_tabby', dw: 1, rx: o && o.rx, ry: o && o.ry, rz: o && o.rz }; }

  function catHead(pen, f, o) {
    // the skull, cheeks, muzzle, nose; ears that turn; eyes that shut
    var t = o.t || 0, wide = o.eyes === undefined ? 1 : o.eyes, near = pen.near !== false;
    pen.part(f, 'box', [0, 0, 0], [12.6, 10.4, 9.8], FUR, { dec: 'attic_brow' });
    pen.part(f, 'box', [0, -1.6, 0.6], [14.0, 6.2, 8.0], FUR);
    pen.part(f, 'box', [0, 4.6, -1.6], [10.4, 2.2, 7.6], FUR2);
    pen.part(f, 'box', [0, -2.6, 6.0], [7.0, 4.4, 3.4], CREAM);
    pen.part(f, 'box', [0, -5.2, 3.6], [6.0, 1.4, 5.0], CREAM);
    pen.part(f, 'box', [0, -0.7, 7.5], [2.4, 1.4, 1.0], PINK);
    if (o.yawn) pen.part(f, 'box', [0, -4.6 - o.yawn, 6.6], [4.6, 1.0 + o.yawn * 2.2, 2.6], '#8a2f3a');
    for (var s = -1; s <= 1; s += 2) {
      var flick = o.flick && s > 0 ? Math.sin(t * 40) * 0.25 : 0;
      var e = R().child(f, [s * 4.2, 5.2, -1.2], -0.1, s * 0.25 + flick, s * -0.16);
      pen.part(e, 'box', [0, 1.6, 0], [4.4, 3.4, 1.8], FUR2);
      pen.part(e, 'box', [s * 0.3, 4.0, 0], [2.8, 2.4, 1.6], FUR2);
      pen.part(e, 'box', [s * 0.5, 5.6, 0], [1.3, 1.4, 1.3], FUR2);
      pen.part(e, 'box', [0, 1.8, 0.95], [2.4, 3.0, 0.3], PINK);
      if (wide > 0.15) {
        pen.part(f, 'box', [s * 3.2, 1.2, 4.98], [3.0, 2.9 * wide, 0.3], EYE, { m: 'neon' });
        pen.part(f, 'box', [s * 3.2, 1.2, 5.16], [mix(2.0, 0.8, clamp(o.slit === undefined ? 0.7 : o.slit, 0, 1)), 2.6 * wide, 0.2], PUPIL);
      } else {
        pen.part(f, 'box', [s * 3.2, 0.7, 5.02], [3.2, 0.5, 0.3], '#7a4214');
        pen.part(f, 'box', [s * 4.8, 1.0, 5.0], [0.5, 0.9, 0.3], '#7a4214');
      }
      if (near) for (var k = 0; k < 3; k++) {
        pen.part(f, 'box', [s * 7.0, -2.0 - k * 0.9, 6.4], [7.4, 0.14, 0.14], '#fffaf0', { rz: s * (0.18 - k * 0.2), ry: s * 0.28 });
      }
    }
  }

  function catLeg(pen, f, at, swing, bend, len, paw) {
    var up = R().child(f, at, swing, 0, 0);
    pen.part(up, 'box', [0, -len * 0.27, 0], [5.0, len * 0.62, 6.0], FUR, TABBY);
    var low = R().child(up, [0, -len * 0.5, 0], bend, 0, 0);
    pen.part(low, 'box', [0, -len * 0.24, 0], [4.2, len * 0.54, 4.4], FUR);
    pen.part(low, 'box', [0, -len * 0.46, 1.0], [4.8, 2.4, 6.4], paw || CREAM);
    return low;
  }

  /* A tail of seven lengths out of ``at``, each turned a little from the
     last: ``pitch(k)`` and ``yaw(k)`` in radians. */
  function catTail(pen, f, at, first, pitch, yaw) {
    var g = R().child(f, at, first[0], first[1], 0);
    for (var k = 0; k < 7; k++) {
      var w = 3.9 - k * 0.24, l = 5.4;
      pen.part(g, 'box', [0, 0, -l / 2], [w, w, l + 0.7], k % 2 ? FUR2 : FUR);
      if (k === 6) pen.part(g, 'box', [0, 0, -l - 0.6], [w * 0.94, w * 0.94, 2.6], CREAM);
      g = R().child(g, [0, 0, -l], pitch(k), yaw(k), 0);
    }
  }

  function cat(pen, f, o) {
    var Rg = R(), t = o.t || 0, look = o.look || [0, 0], pose = o.pose || 'walk';
    var was = pen.blocks; pen.blocks = true;
    if (pose === 'curl') {
      // a ginger loaf, asleep: three boxes turned on one another make her round
      var br = 1 + 0.035 * Math.sin(t * 1.7);
      for (var q = 0; q < 3; q++) pen.part(f, 'box', [0, 3.3, 0], [31.0 - q * 0.8, 6.6, 23.0], q === 1 ? FUR2 : FUR, tabby({ ry: (q - 1) * 0.62 }));
      pen.part(f, 'box', [0, 6.6 * br, -1.0], [25.0, 4.8, 18.0], FUR, tabby({ ry: 0.3 }));
      pen.part(f, 'box', [1.0, 8.9 * br, -1.4], [17.0, 2.6, 11.0], FUR2, tabby({ ry: -0.24 }));
      pen.part(f, 'box', [10.5, 5.2, -4.0], [11.0, 9.0 * br, 13.0], FUR, tabby({ ry: 0.4 }));
      pen.part(f, 'box', [-11.0, 4.4, 1.0], [9.0, 7.6 * br, 12.0], FUR, tabby({ ry: -0.5 }));
      [[-3.4, 0], [2.4, 0.3]].forEach(function (p) { pen.part(f, 'box', [p[0], 1.5, 15.6], [4.8, 2.8, 6.6], CREAM, { ry: p[1] }); });
      var h = Rg.child(f, [-6.6, 6.0 + 0.25 * Math.sin(t * 1.7), 12.6], 0.16, -0.34 + 0.05 * Math.sin(t * 0.4), 0.16);
      pen.part(h, 'box', [1.0, -1.4, -6.0], [10.0, 7.0, 5.0], FUR);
      pen.part(h, 'box', [0.6, -4.6, -3.6], [10.6, 1.8, 8.0], COLLAR);
      pen.part(h, 'box', [3.0, -5.4, 1.4], [2.4, 2.4, 2.4], GOLD, { m: 'metal' });
      catHead(pen, h, { t: t, eyes: o.eyes === undefined ? 0 : o.eyes, flick: h1(Math.floor(t / 2.7)) > 0.6 && frac(t / 2.7) < 0.16 });
      if (o.lash) {
        // her tail, going: out from the middle of her, up on its way round
        var a = o.lash.turn, up = o.lash.lift || 0;
        var g = Rg.child(f, [Math.sin(a) * 10, 5.0, Math.cos(a) * 10], 0, a + Math.PI, 0);
        for (var k = 0; k < 6; k++) {
          pen.part(g, 'box', [0, 0, -2.6], [4.0 - k * 0.24, 4.0 - k * 0.24, 6.0], k % 2 ? FUR2 : FUR);
          if (k === 5) pen.part(g, 'box', [0, 0, -6.2], [2.6, 2.6, 2.8], CREAM);
          g = Rg.child(g, [0, 0, -5.2], 0.18 * up * (k < 3 ? 1 : -0.6), (o.lash.whip || 0) * 0.13, 0);
        }
      } else {
        for (var j = 0; j < 8; j++) {
          var b = 1.75 - j * 0.27, r2 = 19.0 - j * 0.25, tip = j === 7 ? 0.7 * Math.max(0, Math.sin(t * 1.1)) : 0;
          pen.part(f, 'box', [Math.sin(b) * r2 * 0.94, 2.2 + tip, Math.cos(b) * r2 * 0.86 - 0.6], [4.0 - j * 0.2, 4.0 - j * 0.2, 6.4], j === 7 ? CREAM : (j % 2 ? FUR2 : FUR), { ry: b + Math.PI / 2 });
        }
      }
      pen.blocks = was;
      return;
    }
    if (pose === 'sit') {
      // bolt upright, tail round her feet (or down over the edge of a beam)
      pen.part(f, 'box', [0, 6.2, -7.0], [16.0, 12.4, 14.0], FUR, TABBY);
      pen.part(f, 'box', [-7.4, 4.6, -4.6], [4.4, 8.6, 12.4], FUR2, TABBY);
      pen.part(f, 'box', [7.4, 4.6, -4.6], [4.4, 8.6, 12.4], FUR2, TABBY);
      pen.part(f, 'box', [-7.0, 1.2, 2.8], [4.6, 2.4, 6.0], CREAM); pen.part(f, 'box', [7.0, 1.2, 2.8], [4.6, 2.4, 6.0], CREAM);
      var up2 = Rg.child(f, [0, 9.0, -5.0], 0.3, 0, 0);
      pen.part(up2, 'box', [0, 6.6, 0], [13.2, 17.0, 11.0], FUR, TABBY);
      pen.part(up2, 'box', [0, 6.0, 5.6], [8.4, 14.0, 0.9], CREAM);
      var wash = o.wash || 0;
      catLeg(pen, f, [-3.7, 13.4, 4.6], 0, 0, 13.4);
      catLeg(pen, f, [3.7, 13.4 + wash * 2, 4.6], -wash * 1.5, -wash * 1.0, 13.4);
      pen.part(up2, 'box', [0, 14.6, 0.6], [10.4, 2.2, 9.6], COLLAR);
      pen.part(up2, 'box', [0, 12.6, 5.9], [2.6, 2.6, 2.6], GOLD, { m: 'metal' });
      var hs = Rg.child(f, [0, 27.6 - wash * 1.6, 3.4 + wash * 1.4], (look[1] || 0) + wash * (0.42 + 0.16 * Math.sin(t * 9)), look[0] * (1 - wash) + wash * -0.42, wash * 0.2);
      catHead(pen, hs, { t: t, eyes: wash > 0.5 ? 0.08 : (frac(t / 4.3) < 0.03 ? 0.05 : 1), slit: o.slit, flick: o.flick });
      if (o.hang) catTail(pen, f, [0, 3.0, -13.0], [-1.25, 0.2 * Math.sin(t * 0.9)], function (n) { return n === 0 ? 0.2 : (n > 4 ? -0.32 * (1 + 0.6 * Math.sin(t * 1.4)) : 0.05); }, function () { return 0.05 * Math.sin(t * 0.9); });
      else catTail(pen, f, [6.0, 2.2, -12.0], [0, -0.5], function () { return 0; }, function (n) { return -0.44 - (n === 6 ? 0.3 * Math.sin(t * 2.2) : 0); });
      pen.blocks = was;
      return;
    }
    // on her feet: one body for walking, crouching, leaping and stretching
    var phase = o.phase || 0, amp = o.amp === undefined ? 0.5 : o.amp;
    var pitch = 0, height = 17.6 + 0.5 * Math.sin(phase * 2) * amp, wag = 0;
    var fl = [Math.sin(phase) * amp, Math.sin(phase + Math.PI) * amp], bl = [Math.sin(phase + Math.PI + 0.4) * amp, Math.sin(phase + 0.4) * amp];
    var fk = fl.map(function (v, i) { return Math.max(0, Math.cos(phase + i * Math.PI)) * 0.9 * amp; });
    var bk = bl.map(function (v, i) { return -Math.max(0, Math.cos(phase + Math.PI + 0.4 + i * Math.PI)) * 0.9 * amp; });
    if (pose === 'crouch') {
      height = 11.6; wag = Math.sin(t * 15) * 0.09; pitch = 0.16;
      fl = [-0.7, -0.7]; fk = [1.2, 1.2]; bl = [-0.9, -0.9]; bk = [1.6, 1.6];
    } else if (pose === 'leap') {
      pitch = o.pitch || 0; fl = [-1.25, -1.1]; fk = [0.12, 0.2]; bl = [1.15, 1.0]; bk = [-0.1, -0.2]; height = 17.0;
    } else if (pose === 'stretch') {
      var k2 = o.k === undefined ? 1 : o.k; pitch = 0.42 * k2; height = 16.6 - 1.2 * k2;
      fl = [-1.25 * k2, -1.15 * k2]; fk = [0.1, 0.1]; bl = [0.1 * k2, 0.1 * k2]; bk = [0, 0];
    }
    var body = Rg.child(f, [0, height, 0], pitch, wag, o.roll || 0);
    pen.part(body, 'box', [0, 0.8, 9.0], [13.8, 13.0, 15.0], FUR, TABBY);
    pen.part(body, 'box', [0, 0.2, -2.6], [12.8, 11.6, 13.0], FUR2, TABBY);
    pen.part(body, 'box', [0, 0.7, -12.4], [14.2, 13.2, 12.0], FUR, TABBY);
    pen.part(body, 'box', [0, 7.4, -1.5], [6.0, 1.0, 30.0], FUR2);
    pen.part(body, 'box', [0, -6.0, -2.0], [9.0, 1.2, 26.0], CREAM);
    pen.part(body, 'box', [0, -0.6, 16.9], [9.0, 9.0, 1.2], CREAM);
    var long = height - 2.6 + (pose === 'leap' ? 0 : 0);
    [[-4.6, 0], [4.6, 1]].forEach(function (p) {
      catLeg(pen, body, [p[0], -2.4, 11.6], fl[p[1]] - pitch, fk[p[1]], pose === 'crouch' ? 13.0 : long);
      catLeg(pen, body, [p[0] * 1.06, -2.4, -13.0], bl[p[1]] - pitch, bk[p[1]], pose === 'crouch' ? 13.0 : long);
    });
    var neck = Rg.child(body, [0, 5.4, 15.6], -0.5 - pitch * 0.9 + (o.low || 0), 0, 0);
    pen.part(neck, 'box', [0, 2.2, 1.6], [9.6, 8.4, 8.0], FUR, TABBY);
    pen.part(neck, 'box', [0, 2.8, 3.4], [10.6, 2.4, 9.4], COLLAR, { rx: 0.5 });
    pen.part(neck, 'box', [0, -1.2, 7.8], [2.6, 2.6, 2.6], GOLD, { m: 'metal' });
    var head = Rg.child(neck, [0, 7.4, 6.6], 0.5 + (look[1] || 0) - (o.low || 0), look[0], 0);
    catHead(pen, head, { t: t, eyes: o.eyes === undefined ? (frac(t / 5.1) < 0.03 ? 0.05 : 1) : o.eyes, slit: o.slit, yawn: o.yawn, flick: o.flick });
    var high = pose === 'crouch' ? 0.05 : (pose === 'leap' ? 0.25 : 0.95);
    catTail(pen, body, [0, 5.2, -17.6], [-high, 0.25 * Math.sin(t * 1.2)],
            function (n) { return pose === 'leap' ? 0.02 : (n < 3 ? -0.1 : 0.26) + 0.05 * Math.sin(t * 1.9 + n); },
            function (n) { return 0.12 * Math.sin(t * 1.9 - n * 0.6) + (pose === 'crouch' ? 0.2 * Math.sin(t * 9 - n) : 0); });
    pen.blocks = was;
  }

  // ==================================================== the twist's client half
  var Twists = global.RailTwists || (global.RailTwists = {});
  Twists.biscuit = cat;                       // (for whoever wants to draw her somewhere else)
  var CROUCH = 0.45, LEAP = 0.35, LEAP_V = 115, NAP_R = 24, TIN_R = 4.8, PEN_R = 5.4, STROKE_R = 27;
  var YARN = 4.2, YARN_BITS = ['#e8486a', '#f07a92', '#d8325a'];

  /* A ball of wool, wound this way and that. */
  function wool(pen, p, r, turn, along) {
    var f = R().frame(p, along || 0), g = R().child(f, [0, r, 0], turn || 0, 0, 0);
    pen.part(g, 'sph', [0, 0, 0], [r * 2, r * 2, r * 2], YARN_BITS[0]);
    for (var k = 0; k < 6; k++) pen.part(g, 'torus', [0, 0, 0], [r * 2.03, r * 0.5, r * 2.03], YARN_BITS[k % 3], { rx: k * 0.52, rz: k * 1.05 });
  }

  Twists.cat = function (ctx) {
    var naps = { a: [], b: [] }, pens = [], tins = [], name = 'Biscuit', loaded = false;
    var st = { ph: 'sit', legs: [[0, 0, 0, 0]], v: 17, t: 0, pen: 0, left: 0, warm: {} }, stAt = 0, times = [];
    var yaw = 0, wasPh = '', phAt = 0, phase = 0, last = null, look = [0, 0], swing = {}, dot = null, lastPen = 0;
    var tail = null, ball = null, purrAt = 0, landAt = 0, stepN = 0, hearts = [], purr = 0, miaowAt = 0;

    function now() { return performance.now() / 1000; }
    function load(map) {
      var c = (((map && map.markers) || {}).extra || {}).cat;
      loaded = !!c;
      if (!c) return;
      naps = c.naps || naps; pens = c.pens || []; name = c.name || name;
      var b = c.beam || [[0, 0, 0], [0, 0, 0]];
      st = { ph: 'sit', legs: [lerp3(b[0], b[1], 0.35).concat([0])], v: 17, t: 0, pen: 0, left: 0, warm: {} };
      stAt = now(); times = []; yaw = 0; dot = null; tail = null; ball = null; hearts = [];
    }
    function legTime(a, b, v) {
      var d = Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]);
      return b[3] ? CROUCH + LEAP + d / LEAP_V : Math.max(0.05, d / v);
    }
    function apply(tw) {
      var c = tw.cat;
      if (!c) return;
      if (c.ph !== st.ph) phAt = now();
      st = c; stAt = now();
      times = [];
      for (var i = 0; i + 1 < c.legs.length; i++) times.push(legTime(c.legs[i], c.legs[i + 1], c.v));
      if (c.ph !== 'go') dot = null;
    }
    function since() { return now() - stAt; }
    /* Where she is along her legs: {p, yaw, leap: 0..1 or -1, pitch, end}. */
    function where(t) {
      var L = st.legs;
      if (L.length < 2) return { p: L[0], yaw: null, leap: -1, end: true };
      for (var i = 0; i < times.length; i++) {
        var a = L[i], b = L[i + 1];
        if (t <= times[i]) {
          var way = Math.atan2(b[0] - a[0], b[2] - a[2]);
          if (b[3]) {
            var f = clamp((t - CROUCH) / (times[i] - CROUCH), 0, 1), d = Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]), up = 4 * (6 + 0.12 * d);
            var run = Math.hypot(b[0] - a[0], b[2] - a[2]), rise = (b[1] - a[1]) + up * (1 - 2 * f);
            return { p: [mix(a[0], b[0], f), mix(a[1], b[1], f) + up * f * (1 - f), mix(a[2], b[2], f)], yaw: way, leap: t < CROUCH ? -2 : f, pitch: Math.atan2(rise, Math.max(8, run)) };
          }
          return { p: lerp3(a, b, t / times[i]), yaw: way, leap: -1 };
        }
        t -= times[i];
      }
      var y = L[L.length - 2], z = L[L.length - 1];
      return { p: z, yaw: Math.atan2(z[0] - y[0], z[2] - y[2]), leap: -1, end: true };
    }
    function mine(lane) { return lane === ctx.myLane(); }
    function spot() { return st.lane && naps[st.lane] ? naps[st.lane][st.i] : null; }
    function teamName(lane) { return ctx.esc(ctx.arena.teamName(ctx.teamOfLane(lane))); }
    function heard(at, far) { var p = ctx.client.local.pos; return clamp(1 - flat(p, at) / far, 0, 1); }
    function play(id, at, far, vol) { var v = heard(at, far) * (vol || 1); if (v > 0.02) ctx.client.audio.play(id, { volume: v }); }

    function drawCat(renderer, pen, time, dt) {
      var t = st.t + since(), w = where(t), p = w.p, me = ctx.client.local.pos;
      var o = { t: time, phase: phase, pose: 'walk', look: look };
      var target = w.yaw;
      // what she is looking at: whoever is nearest, or the dot
      var eyes = dot || me, bear = Math.atan2(eyes[0] - p[0], eyes[2] - p[2]);
      var ph = st.ph, own = now() - phAt;
      if (ph === 'nap' || ph === 'up') {
        var s = spot();
        if (s) target = s.yaw + Math.PI;
      }
      if (target === null) target = yaw;
      if (last && !w.end) {
        var step = Math.hypot(p[0] - last[0], p[2] - last[2]);
        phase += Math.min(step, 8) / 9.5;
      }
      last = p;
      yaw = R().approachAngle(yaw, target, ph === 'nap' ? 3 : 7, dt);
      var rel = bear - yaw; while (rel > Math.PI) rel -= TAU; while (rel < -Math.PI) rel += TAU;
      var close = flat(p, eyes) < 170 && Math.abs(rel) < 1.9;
      var dy = (eyes[1] + 4) - (p[1] + 28), dist = Math.max(20, flat(p, eyes));
      look[0] = R().approach(look[0], close ? clamp(rel, -1.15, 1.15) : 0.35 * Math.sin(time * 0.5), 4, dt);
      look[1] = R().approach(look[1], close ? clamp(-Math.atan2(dy, dist), -0.5, 0.7) : 0, 4, dt);
      o.slit = clamp(1 - flat(p, me) / 200, 0.2, 0.9);
      var f = R().frame(p, yaw);
      if (ph === 'nap') {
        if (own < 0.75) { o.pose = 'crouch'; f = R().frame(p, yaw + own * 7.5); }     // round once before lying down
        else {
          o.pose = 'curl'; o.eyes = purr > 0.4 ? 0.3 : 0;
          if (tail) {
            var tt = now() - tail.at;
            if (tt > tail.warn + 0.7) tail = null;
            else {
              var sweep = clamp((tt - tail.warn) / 0.32, 0, 1);
              o.lash = { turn: tail.dir - yaw + mix(-1.15, 1.15, smooth(sweep)), lift: tt < tail.warn ? 0.4 + 0.6 * tt / tail.warn : 1 - sweep, whip: sweep > 0 && sweep < 1 ? -2.4 : Math.sin(tt * 18) * 0.5 };
              if (sweep > 0 && !tail.said) { tail.said = true; play('rr_attic_swish', p, 150, 0.9); }
            }
          }
        }
      } else if (ph === 'up') {
        o.pose = 'stretch'; o.k = smooth(Math.min(own / 0.4, (1.4 - own) / 0.4)); o.yawn = clamp(Math.sin(own * 2.6), 0, 1); o.eyes = o.yawn > 0.4 ? 0.1 : 0.8;
      } else if (w.leap === -2) {
        o.pose = 'crouch';
      } else if (w.leap >= 0) {
        o.pose = 'leap'; o.pitch = clamp(-w.pitch * 0.8, -1.0, 1.0);
        if (w.leap > 0.93 && time - landAt > 1) { landAt = time; play('rr_attic_thump', p, 260, 1); }
      } else if (w.end) {
        o.pose = 'sit'; o.hang = p[1] > 90;
        var cyc = frac(time / 13);
        o.wash = close && flat(p, me) < 60 ? 0 : smooth(Math.min((cyc - 0.55) / 0.04, (0.9 - cyc) / 0.04));
      } else {
        var fast = st.v > 40;
        o.amp = fast ? 0.95 : (st.v > 25 ? 0.72 : 0.5); o.low = fast ? 0.45 : 0;
        if (fast && time - miaowAt > 1.1) { miaowAt = time; play('rr_attic_chirp', p, 220, 0.9); }
        if (!fast && Math.floor(phase / Math.PI) !== stepN) { stepN = Math.floor(phase / Math.PI); play('rr_attic_thump', p, 90, 0.22); }
      }
      cat(pen, f, o);
      // the shadow she throws
      renderer.pushRaw('cyl', p[0], (w.leap >= 0 ? Math.max(0.2, p[1] - 30) : p[1]) + 0.14, p[2], 0, 0, 0, 40, 0.06, 40, [0.05, 0.03, 0.02], w.leap >= 0 ? 0.08 : 0.2, 0, 0, 0, null);
      if (ph === 'nap') {
        if (time - purrAt > 1.05) { purrAt = time; play('rr_attic_purr', p, 130, 0.85); }
        purr = R().approach(purr, st.purr && since() < 6 ? 1 : 0, 3, dt);
        // zeds, and hearts while somebody strokes her
        for (var z = 0; z < 3; z++) {
          var u = frac(time * 0.22 + z / 3), sz = 1.1 + u * 1.9, zx = p[0] + Math.sin(yaw - 0.5) * 14 + Math.sin(u * 5 + z) * 1.6, zy = p[1] + 13 + u * 15, zz = p[2] + Math.cos(yaw - 0.5) * 14;
          if (purr > 0.5) renderer.pushRaw('box', zx, zy, zz, 0, time, Math.PI / 4, sz, sz, 0.5, [1, 0.45, 0.6], 0.9 * (1 - u), 0, 2, 0.5, null);
          else {
            var a = [0.95, 0.97, 1], ya = Math.atan2(me[0] - zx, me[2] - zz), cx = Math.cos(ya), sx = Math.sin(ya);
            renderer.pushRaw('box', zx, zy + sz * 0.5, zz, 0, ya, 0, sz, sz * 0.22, 0.2, a, 0.85 * (1 - u), 0, 2, 0.4, null);
            renderer.pushRaw('box', zx, zy - sz * 0.5, zz, 0, ya, 0, sz, sz * 0.22, 0.2, a, 0.85 * (1 - u), 0, 2, 0.4, null);
            renderer.pushRaw('box', zx + 0 * cx * sx, zy, zz, 0, ya, 0.86, sz * 1.24, sz * 0.22, 0.2, a, 0.85 * (1 - u), 0, 2, 0.4, null);
          }
        }
      }
      return p;
    }

    function drawDot(renderer, time) {
      if (st.ph !== 'go' || st.why !== 'dot') { dot = null; return; }
      // it runs along just ahead of her nose, and waits for her where it is going
      var w = where(st.t + since() + 0.55), j = Math.sin(time * 23) * 1.7, k = Math.cos(time * 31) * 1.7;
      dot = [w.p[0] + j, w.leap >= 0 ? w.p[1] * 0.4 : w.p[1], w.p[2] + k];
      if (w.leap >= 0) { var e = st.legs[st.legs.length - 1]; dot = [mix(w.p[0], e[0], 0.5), e[1] * w.leap, mix(w.p[2], e[2], 0.5)]; }
      renderer.pushRaw('cyl', dot[0], dot[1] + 0.5, dot[2], 0, 0, 0, 3.4, 0.2, 3.4, [1, 0.12, 0.1], 1, 0, 2, 1, null);
      renderer.pushRaw('cyl', dot[0], dot[1] + 0.42, dot[2], 0, 0, 0, 8 + Math.sin(time * 19), 0.1, 8 + Math.sin(time * 19), [1, 0.2, 0.15], 0.3, 0, 2, 1, null);
      var pn = pens[lastPen];
      if (pn) new (R().Pen)(renderer).rod([pn[0], pn[1] + 6.2, pn[2]], [dot[0], dot[1] + 0.5, dot[2]], 0.22, '#ff3a30', { a: 0.45, m: 'neon' });
    }

    function canDot() {
      if (st.ph === 'up' || (st.ph === 'go' && st.why === 'dot')) return false;
      var rival = ctx.myLane() === 'a' ? 'b' : 'a';
      if (st.ph === 'nap' && st.lane === rival) return false;
      if ((st.ph === 'nap' || st.ph === 'go') && st.lane === ctx.myLane()) return true;
      var team = ctx.teamOfLane(rival), cart = ctx.carts()[team], d = cart ? cart.d || 0 : 0;
      return (naps[rival] || []).some(function (s, i) { var gap = s.d - 26 - d; return gap >= 8 && gap <= 240 && (!st.warm[rival] || st.warm[rival][i]); });
    }

    function drawPens(renderer, pen, time, dt) {
      var me = ctx.client.local.pos, wait = Math.max(0, (st.pen || 0) - since()), ok = wait <= 0 && canDot();
      pens.forEach(function (p, i) {
        if (flat(me, p) > 520) return;
        var on = dot && lastPen === i;
        var want = on ? [Math.atan2(dot[0] - p[0], dot[2] - p[2]), Math.atan2(p[1] + 6 - dot[1], flat(dot, p))] : [time * 0.12 + i * 2.1 + Math.sin(time * 0.4 + i) * 0.4, 0.12];
        var s = swing[i] || (swing[i] = [want[0], want[1]]);
        s[0] = R().approachAngle(s[0], want[0], on ? 14 : 2, dt); s[1] = R().approach(s[1], want[1], 6, dt);
        var f = R().child(R().frame([p[0], p[1] + 6.0, p[2]], s[0]), [0, 0, 0], s[1], 0, 0);
        pen.part(R().frame([p[0], p[1], p[2]], 0), 'cyl', [0, 4.4, 0], [1.3, 2.6, 1.3], '#c8ccd2', { m: 'metal' });
        pen.part(f, 'cyl', [0, 0, 0], [2.2, 9.6, 2.2], i === 2 ? '#8a4ac0' : (i ? '#2f7ad0' : '#d8322a'), { rx: Math.PI / 2, m: 'metal' });
        pen.part(f, 'cyl', [0, 0, 5.4], [1.5, 1.6, 1.5], '#e8ecf0', { rx: Math.PI / 2, m: 'metal' });
        pen.part(f, 'cyl', [0, 0, -5.0], [2.5, 1.2, 2.5], '#f6c832', { rx: Math.PI / 2, m: 'metal' });
        pen.part(f, 'box', [0, 1.2, -1.6], [0.8, 0.6, 2.2], on ? '#ff4a3a' : '#f2f2ee', on ? { m: 'neon' } : null);
        pen.part(f, 'sph', [0, 0, 6.3], [1.0, 1.0, 1.0], '#ff3a30', { m: 'neon', a: on ? 1 : (ok ? 0.8 : 0.25) });
        if (ok && flat(me, p) < 90) {
          var k = 0.5 + 0.5 * Math.sin(time * 4);
          renderer.pushRaw('cyl', p[0], p[1] - 0.2, p[2], 0, 0, 0, PEN_R * 2, 0.08, PEN_R * 2, [1, 0.35, 0.3], 0.16 + 0.14 * k, 0, 2, 0.6, null);
        }
      });
    }

    function drawTins(renderer, time) {
      var s = spot(), me = ctx.client.local.pos;
      if (st.ph !== 'nap' || !s) return;
      var k = 0.5 + 0.5 * Math.sin(time * 5);
      if (mine(st.lane)) {
        var q = s.tin, up = Math.sin(time * 4) * 0.8;
        renderer.pushRaw('cyl', q[0], q[1] + 0.14, q[2], 0, 0, 0, TIN_R * 2, 0.08, TIN_R * 2, [0.45, 1, 0.5], 0.2 + 0.2 * k, 0, 2, 0.7, null);
        renderer.pushRaw('cone', q[0], q[1] + 11 + up, q[2], Math.PI, 0, 0, 2.6, 3.0, 2.6, [0.5, 1, 0.5], 0.95, 0, 2, 0.8, null);
        renderer.pushRaw('cyl', q[0], q[1] + 25, q[2], 0, 0, 0, 0.9, 24, 0.9, [0.5, 1, 0.5], 0.28, 0, 2, 0.6, null);
        for (var i = 0; i < 4; i++) {                                      // fish-shaped biscuits going round it
          var a = time * 1.6 + i * TAU / 4;
          renderer.pushRaw('box', q[0] + Math.cos(a) * 2.6, q[1] + 6.6 + Math.sin(time * 3 + i) * 0.4, q[2] + Math.sin(a) * 2.6, 0, -a, 0, 0.4, 0.6, 1.3, [1, 0.8, 0.45], 1, 0, 0, 0, null);
        }
      } else if (flat(me, s.p) < 120) {
        renderer.pushRaw('cyl', s.p[0], s.p[1] + 0.3, s.p[2], 0, 0, 0, STROKE_R * 2, 0.06, STROKE_R * 2, [1, 0.5, 0.65], 0.08 + 0.08 * k, 0, 2, 0.5, null);
      }
    }

    function drawBall(renderer, pen, time) {
      if (!ball) return;
      var t = now() - ball.at;
      if (t > YARN + 9) { ball = null; return; }
      var u = clamp(t, 0, YARN), x = ball.x + ball.go * ball.v * (u - u * u / (2.6 * YARN));
      var fade = clamp((t - YARN - 6) / 3, 0, 1), r = mix(4.6, 3.4, u / YARN) * (1 - fade);
      if (r > 0.2 && t > -0.2) wool(pen, [x, ball.y, ball.z], r, ball.go * (x - ball.x) / 4.2, Math.PI / 2);
      var len = Math.abs(x - ball.x);
      if (len > 1 && fade < 1) renderer.pushRaw('box', (x + ball.x) / 2, ball.y + 0.2, ball.z, 0, 0, 0, len, 0.3, 0.4, [0.91, 0.28, 0.42], 1 - fade, 0, 0, 0, null);
    }

    function draw(renderer, time, dt) {
      if (!loaded || !R()) return;
      var pen = new (R().Pen)(renderer);
      pen.near = true; pen.eye = ctx.eye ? ctx.eye() : null;
      drawCat(renderer, pen, time, dt);
      drawDot(renderer, time);
      drawPens(renderer, pen, time, dt);
      drawTins(renderer, time);
      drawBall(renderer, pen, time);
      for (var i = hearts.length - 1; i >= 0; i--) {
        var h = hearts[i], u = (now() - h.at) / 1.4;
        if (u >= 1) { hearts.splice(i, 1); continue; }
        renderer.pushRaw('box', h.p[0] + h.dx * u, h.p[1] + 10 + u * 12, h.p[2] + h.dz * u, 0, time * 2, Math.PI / 4, 1.6, 1.6, 0.5, [1, 0.4, 0.55], 1 - u, 0, 2, 0.6, null);
      }
    }

    function here(p) {
      var s = spot();
      if (st.ph === 'nap' && s) {
        if (mine(st.lane)) {
          if (flat(p, s.tin) <= TIN_R && Math.abs(p[1] - s.tin[1]) <= 4) return { k: 'treat', text: 'Hold <b>E</b> to shake the treats tin and call ' + name + ' off' };
        } else if (flat(p, s.p) <= STROKE_R && p[1] - s.p[1] > -6 && p[1] - s.p[1] < 16) {
          return { k: 'stroke', text: 'Hold <b>E</b> to stroke ' + name + ' &bull; she stays asleep on their line longer' };
        }
      }
      for (var i = 0; i < pens.length; i++) {
        if (flat(p, pens[i]) > PEN_R || Math.abs(p[1] - pens[i][1]) > 4) continue;
        var wait = Math.max(0, (st.pen || 0) - since());
        if (wait > 0) return { k: 'x', text: 'The laser pen is getting its breath back (' + Math.ceil(wait) + 's)' };
        if (st.ph === 'go' && st.why === 'dot') return { k: 'x', text: name + ' is after a red dot already' };
        if (st.ph === 'nap' && !mine(st.lane)) return { k: 'x', text: name + ' is asleep on their line already' };
        if (!canDot()) return { k: 'x', text: 'No warm patch ahead of their cart to point the pen at' };
        return { k: 'pen', text: 'Hold <b>E</b> to point the laser pen at <b>their</b> line' };
      }
      return null;
    }

    function hud() {
      if (st.ph === 'nap' || st.ph === 'up') {
        var left = Math.max(0, (st.left || 0) - since());
        return '<b>' + name + ' is asleep</b> on ' + (mine(st.lane) ? 'OUR line' : teamName(st.lane) + "'s line") + ' (' + Math.ceil(left) + 's)' +
               (mine(st.lane) ? ' &bull; shake the treats tin beside her' : ' &bull; stroke her and she stays');
      }
      if (st.ph === 'go') {
        return name + (st.why === 'dot' ? ' is after a <b>red dot</b>' : ' is off for a nap') + ' on ' + (mine(st.lane) ? '<b>OUR line</b>' : teamName(st.lane) + "'s line");
      }
      var p = where(st.t + since()).p, at = p[1] > 60 ? 'on the beam overhead' : (p[2] < centreZ() ? 'in the north aisle' : 'in the south aisle');
      return name + ' is ' + (st.ph === 'sit' ? 'washing' : 'strolling') + ' ' + at + ((st.pen || 0) - since() > 0 ? '' : ' &bull; the laser pens are ready');
    }
    function centreZ() { var l = ctx.lanes(); return l.a && l.b ? (l.a.pts[0][1] + l.b.pts[0][1]) / 2 : 0; }

    function message(msg) {
      if (msg.k !== 'cat') return false;
      var me = ctx.client.myTeam, s = spot(), at = s ? s.p : where(st.t + since()).p;
      if (msg.s === 'nap') {
        var ours = msg.lane === ctx.myLane();
        ctx.say('cat', ours ? 'CAT ON OUR LINE!' : 'CAT ON THEIR LINE', ours ? 'bad' : 'go', 'rr_attic_miaow',
                ours ? 'Shake the treats tin beside her, or lead her off with a laser pen' : (msg.by ? ctx.esc(msg.by) + ' and a red dot' : 'Stroke her and she stays longer'));
      } else if (msg.s === 'treat') {
        play('rr_attic_tin', at, 240, 1);
        ctx.say('cat', msg.team === me ? 'CAT OFF THE LINE' : 'THEY CALLED HER OFF', msg.team === me ? 'go' : 'bad', null, ctx.esc(msg.by || '') + ' shook the tin');
      } else if (msg.s === 'stroke') {
        for (var i = 0; i < 6; i++) hearts.push({ at: now() + i * 0.08, p: at.slice(), dx: Math.cos(i * 1.05) * 9, dz: Math.sin(i * 1.05) * 9 });
        play('rr_attic_purr', at, 200, 1);
      } else if (msg.s === 'dot') {
        lastPen = msg.pen || 0;
        ctx.client.audio.play('rr_attic_pen', { volume: 0.7 });
        if (msg.lane) ctx.say('dot', msg.team === me ? 'RED DOT ON THEIR LINE' : 'RED DOT ON OUR LINE', msg.team === me ? 'go' : 'bad', null, ctx.esc(msg.by || '') + (msg.team === me ? ' has the cat running' : ' has the cat running -- get past the warm patch!'));
      } else if (msg.s === 'beaten') {
        ctx.say('cat', msg.team === me ? 'BEAT THE CAT!' : 'THEY BEAT THE CAT', msg.team === me ? 'go' : 'bad', 'rr_attic_chirp');
      } else if (msg.s === 'tail') {
        tail = { dir: msg.dir, at: now(), warn: msg['in'] || 0.9, said: false };
      } else if (msg.s === 'yarn') {
        ball = { x: msg.x, z: msg.z, y: 0.1, go: msg.go, v: msg.v || 46, at: now() + (msg['in'] || 0) };
        play('rr_attic_boing', [msg.x, 0, msg.z], 240, 0.8);
      }
      return true;
    }

    return {
      load: load, apply: apply, message: message, draw: draw, here: here, hud: hud,
      held: function (why) { return why === 'cat' ? 'CAT ON THE LINE' : String(why).toUpperCase(); },
      labels: { treat: 'Shaking the treats tin', stroke: 'Stroking ' + name, pen: 'Pointing the laser pen' }
    };
  };

  // ============================================================ the rigs
  var Rg = global.Rigs;
  if (!Rg) return;
  function rig(name, fn) { Rg.register('attic_' + name, fn); }
  function child(f, o, rx, ry, rz, s) { return Rg.child(f, o, rx, ry, rz, s); }
  function fr(p, yaw, s) { return Rg.frame(p, yaw || 0, s); }
  function person(pen, f, o) { var M = global.Mannequin; return M ? M.draw(pen, f, o) : null; }
  function pose() { var M = global.Mannequin; return M ? M.merge.apply(null, arguments) : {}; }
  function away(pen, p) { return pen.away ? pen.away(p) : 0; }
  function viewer(ctx) { return ctx && ctx.viewer ? ctx.viewer() : null; }
  function people(ctx) { return ctx && ctx.players ? ctx.players() : []; }
  function me(ctx) { var v = viewer(ctx); return v && v.eye ? v.eye : null; }
  function near(ctx, p, r, dy) { return people(ctx).some(function (q) { return flat(q.pos, p) < r && Math.abs(q.pos[1] - p[1]) < (dy || 14); }); }
  function sound(ctx, id, p, far, vol) { var e = me(ctx); if (!e || !ctx.sound) return; if (Math.hypot(e[0] - p[0], e[1] - p[1], e[2] - p[2]) < far) ctx.sound(id, p, vol === undefined ? 1 : vol); }
  var BULBS = ['#ff5a4a', '#ffd84a', '#5aff8a', '#5ab8ff', '#ff8af0'];
  var HATS = ['bowler', 'cap', 'sunhat', 'beret', 'peaked', 'boater', 'beanie', 'cork', 'tophat'];
  var COATS = ['#d8322a', '#2f7ad0', '#f6c832', '#3aa655', '#8a4ac0', '#f08a32'];

  /* Along a string of points: {p, yaw, seg} at distance d (closed if loop). */
  function path(pts, loop) {
    var cum = [0], n = pts.length + (loop ? 0 : -1);
    for (var i = 0; i < n; i++) { var a = pts[i], b = pts[(i + 1) % pts.length]; cum.push(cum[i] + Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2])); }
    var L = cum[n];
    return { length: L, at: function (d) {
      d = loop ? ((d % L) + L) % L : clamp(d, 0, L);
      for (var i = 0; i < n; i++) if (d <= cum[i + 1] || i === n - 1) {
        var a = pts[i], b = pts[(i + 1) % pts.length], k = (d - cum[i]) / Math.max(1e-6, cum[i + 1] - cum[i]);
        return { p: lerp3(a, b, k), yaw: Math.atan2(b[0] - a[0], b[2] - a[2]) };
      }
    } };
  }
  /* The same, its corners cut so that a train goes round them. */
  function rounded(pts, r) {
    var out = [];
    pts.forEach(function (p, i) {
      var a = pts[(i + pts.length - 1) % pts.length], b = pts[(i + 1) % pts.length];
      var la = Math.hypot(a[0] - p[0], a[2] - p[2]), lb = Math.hypot(b[0] - p[0], b[2] - p[2]);
      var s = lerp3(p, a, r / la), e = lerp3(p, b, r / lb);
      for (var k = 0; k <= 5; k++) { var u = k / 5; out.push(lerp3(lerp3(s, p, u), lerp3(p, e, u), u)); }
    });
    return path(out, true);
  }
  function puff(pen, p, s, a, c) { pen.part(fr(p), 'sph', [0, 0, 0], [s, s * 0.82, s], c || '#ffffff', { a: a }); }

  // ---- the lamp, its moth, and the weather
  rig('bulb', function (spec) {
    return { radius: 420, draw: function (pen, t) {
      var f = fr(spec.p), g = 1 + 0.02 * Math.sin(t * 2.1);
      pen.part(f, 'sph', [0, -1, 0], [26 * g, 28 * g, 26 * g], '#ffe9a8', { a: 0.22, m: 'neon' });
      pen.part(f, 'sph', [0, -2, 0], [48 * g, 50 * g, 48 * g], '#ffd88a', { a: 0.1, m: 'neon' });
      pen.part(f, 'cone', [0, -62, 0], [230, 126, 230], '#ffe2a0', { a: 0.035, m: 'neon' });
      pen.part(f, 'cone', [0, -58, 0], [120, 118, 120], '#ffe9b8', { a: 0.04, m: 'neon' });
      // the moth: round and round, a bump against the glass, off again
      var was = pen.blocks; pen.blocks = true;
      for (var k = 0; k < 2; k++) {
        var a = t * (0.9 + k * 0.23) + k * 2.6, r = 15 + 6 * Math.sin(t * 1.3 + k * 4), y = -6 + 7 * Math.sin(t * 0.83 + k * 1.9);
        var m = fr([spec.p[0] + Math.cos(a) * r, spec.p[1] + y, spec.p[2] + Math.sin(a) * r], -a + (k ? 0 : Math.PI)), w = Math.sin(t * 26 + k) * 0.9;
        pen.part(m, 'box', [0, 0, 0], [0.8, 0.8, 3.0], '#8a7050');
        for (var s = -1; s <= 1; s += 2) { var wing = child(m, [s * 0.3, 0.3, 0], 0, 0, s * w); pen.part(wing, 'box', [s * 1.9, 0, 0.5], [3.6, 0.2, 2.8], '#e8d4a8'); pen.part(wing, 'box', [s * 1.5, 0, -1.4], [2.6, 0.2, 1.8], '#c8a878'); pen.part(wing, 'box', [s * 2.4, 0.14, 0.7], [0.9, 0.1, 0.9], '#6a4a30'); pen.part(m, 'box', [s * 0.4, 0.4, 2.0], [0.12, 0.12, 1.6], '#6a4a30', { ry: s * 0.4 }); }
      }
      pen.blocks = was;
    } };
  });

  /* Lightning, the same for everybody: how bright the sky is at t. */
  function storm(t) {
    var n = Math.floor(t / 13), at = 3 + h1(n) * 8, u = t - n * 13 - at;
    if (h1(n * 3.7) < 0.35 || u < 0) return { k: 0, n: -1 };
    return { k: u < 0.09 ? 1 : (u < 0.16 ? 0.25 : (u < 0.26 ? 0.9 : Math.max(0, 0.6 - (u - 0.26) * 1.6))), n: u < 3 ? n : -1, u: u };
  }
  rig('sky', function (spec) {
    var said = -1, rainAt = 0, faces = [];
    (spec.panes || []).forEach(function (p) { faces.push({ p: p[0], r: p[1], s: p[2] }); });
    return { radius: 900, update: function (dt, t, ctx) {
      var b = storm(t), e = me(ctx);
      if (!e) return;
      if (b.n >= 0 && b.n !== said && b.u > 1.1) { said = b.n; if (ctx.sound2d) ctx.sound2d('rr_attic_thunder', 0.3 + 0.25 * h1(b.n * 5)); }
      if (t - rainAt > 1.05) { rainAt = t; if (ctx.sound2d) ctx.sound2d('rr_attic_rain', e[1] > 40 ? 0.7 : 0.4); }
    }, draw: function (pen, t) {
      var b = storm(t).k;
      faces.forEach(function (w, i) {
        var f = fr(w.p, w.s > 0 ? Math.PI / 2 : -Math.PI / 2);
        if (b > 0.02) pen.part(f, 'cyl', [0, 0, 0.9], [w.r * 1.96, 0.5, w.r * 1.96], '#dfeaff', { rx: Math.PI / 2, a: b, m: 'neon' });
        for (var k = 0; k < 12; k++) {
          var x = (h1(k + i * 40) - 0.5) * w.r * 1.7, h = Math.sqrt(Math.max(0, w.r * w.r * 0.86 - x * x)), u = frac(t * (0.35 + h1(k * 7) * 0.4) + h1(k * 3));
          pen.part(f, 'box', [x, h - u * 2 * h, 1.2], [0.3, 2.6 + 2 * h1(k), 0.2], '#a8c8f0', { a: 0.6, m: 'neon' });
        }
        // a trapezium of storm-light on the boards when it goes
        if (b > 0.1) pen.part(f, 'box', [0, -w.p[1] + 40, 120], [70, 0.4, 170], '#a8c4ff', { a: 0.10 * b, m: 'neon', rx: 0.7 });
      });
      (spec.roof || []).forEach(function (p, i) {
        // a roof light in the slope: a frame, wet glass, the clouds lit from behind
        var s = i ? 1 : -1, f = child(fr(p), [0, 0, 0], s * spec.pitch, 0, 0);
        pen.part(f, 'box', [0, 0, 0], [46, 1.2, 60], '#efe6d2');
        pen.part(f, 'box', [0, -0.5, 0], [40, 1.0, 54], b > 0.02 ? (b > 0.5 ? '#eaf2ff' : '#8aa8e0') : '#2c4470', { m: 'neon' });
        pen.part(f, 'box', [0, -1.2, 0], [2, 0.8, 54], '#efe6d2'); pen.part(f, 'box', [0, -1.2, 0], [40, 0.8, 2], '#efe6d2');
        for (var k = 0; k < 16; k++) { var x = (h1(k + i * 9 + 100) - 0.5) * 38, u = frac(t * (0.3 + h1(k * 5) * 0.35) + h1(k * 11)); pen.part(f, 'box', [x, -1.1, s * (u - 0.5) * 52], [0.4, 0.3, 3.4], '#a8c8f0', { a: 0.65, m: 'neon' }); }
        if (b > 0.1) pen.part(fr(p), 'cone', [0, -60, -s * 20], [90, 118, 90], '#b8d0ff', { a: 0.07 * b, m: 'neon' });
      });
    } };
  });
  rig('dust', function (spec) {
    return { radius: 500, draw: function (pen, t, ctx) {
      var e = me(ctx) || pen.eye; if (!e) return;
      for (var k = 0; k < 34; k++) {
        var x = e[0] + ((h1(k) * 90 + t * (0.6 + h1(k * 3)) * 1.4 - e[0]) % 90 + 90) % 90 - 45, z = e[2] + ((h1(k * 7) * 90 + t * 0.7 - e[2]) % 90 + 90) % 90 - 45;
        var y = e[1] - 8 + ((h1(k * 5) * 34 - t * 0.5) % 34 + 34) % 34, d = Math.hypot(x - spec.p[0], z - spec.p[2]);
        pen.part(fr([x, y, z]), 'box', [0, 0, 0], [0.16, 0.16, 0.16], '#fff2c8', { a: 0.75 * clamp(1.3 - d / 260, 0.15, 1), m: 'neon' });
      }
    } };
  });

  // ---- trains
  function tinEngine(pen, f, c, trim, t) {
    pen.part(f, 'box', [0, 1.5, 0], [4.2, 1.2, 11], '#26282e');
    pen.part(f, 'cyl', [0, 3.9, 1.8], [3.8, 6.8, 3.8], c, { rx: Math.PI / 2, m: 'metal' });
    pen.part(f, 'cyl', [0, 3.9, 5.3], [3.4, 0.3, 3.4], trim, { rx: Math.PI / 2 });
    pen.part(f, 'box', [0, 4.7, -3.4], [4.4, 5.6, 4.0], c); pen.part(f, 'box', [0, 7.8, -3.4], [5.2, 0.6, 5.0], trim);
    pen.part(f, 'box', [0, 5.8, -3.4], [4.5, 1.7, 2.4], '#ffe9a8', { m: 'neon' });
    pen.part(f, 'cyl', [0, 7.0, 3.8], [1.3, 2.6, 1.3], '#26282e'); pen.part(f, 'cyl', [0, 8.5, 3.8], [1.9, 0.5, 1.9], trim); pen.part(f, 'cyl', [0, 6.3, 0.8], [1.5, 1.2, 1.5], GOLD, { m: 'metal' });
    for (var s = -1; s <= 1; s += 2) for (var k = -1; k <= 1; k++) pen.part(f, 'cyl', [s * 2.3, 1.2, k * 3.4], [2.3, 0.4, 2.3], trim, { rz: Math.PI / 2 });
    pen.part(f, 'box', [0, 2.6, 5.8], [1.0, 0.8, 0.3], '#fff6d0', { m: 'neon' });
    var y = Math.sin(t * 9) * 0.5; pen.part(f, 'box', [2.6, 1.3 + y * 0.4, 0], [0.3, 0.5, 7.2], '#c8ccd2', { m: 'metal' }); pen.part(f, 'box', [-2.6, 1.3 - y * 0.4, 0], [0.3, 0.5, 7.2], '#c8ccd2', { m: 'metal' });
  }
  function tinCar(pen, f, c, trim, kind) {
    pen.part(f, 'box', [0, 1.5, 0], [4.0, 0.9, 10], '#26282e');
    if (kind === 1) { pen.part(f, 'box', [0, 3.2, 0], [4.2, 2.8, 9.4], c); for (var k = 0; k < 4; k++) pen.part(f, 'box', [0, 4.9, -3.3 + k * 2.2], [3.4, 1.6, 1.7], COATS[(k * 2) % 6]); }
    else { pen.part(f, 'box', [0, 4.2, 0], [4.2, 4.6, 10], c); pen.part(f, 'box', [0, 6.8, 0], [4.7, 0.6, 10.6], trim); for (var j = 0; j < 3; j++) pen.part(f, 'box', [0, 5.0, -3 + j * 3], [4.3, 1.7, 1.9], '#ffe9a8', { m: 'neon' }); }
    for (var s = -1; s <= 1; s += 2) for (var q = -1; q <= 1; q += 2) pen.part(f, 'cyl', [s * 2.2, 1.1, q * 3.2], [2.1, 0.4, 2.1], trim, { rz: Math.PI / 2 });
  }
  rig('highline', function (spec) {
    var line = rounded(spec.loop, 26), tooted = -1;
    return { radius: 900, update: function (dt, t, ctx) { var lap = Math.floor(t * 27 / (line.length / 3)); if (lap !== tooted) { tooted = lap; sound(ctx, 'rr_attic_toot', line.at(t * 27).p, 420, 0.7); } },
      draw: function (pen, t) {
        var d = t * 27;
        for (var k = 0; k < 6; k++) { var w = line.at(d - k * 13.2), f = fr(w.p, w.yaw); if (k) tinCar(pen, f, ['', '#f6c832', '#d8322a', '#5a6a7a', '#3aa655', '#8a4ac0'][k], '#f6ecd2', k === 3 ? 1 : 0); else tinEngine(pen, f, '#2f7ad0', '#d8322a', t); }
        for (k = 0; k < 6; k++) { var u = frac(t * 0.8 + k / 6), q = line.at(d - 3 - u * 24).p; puff(pen, [q[0], q[1] + 9 + u * 6, q[2]], 1.4 + u * 3, 0.55 * (1 - u)); }
      } };
  });
  rig('lakeline', function (spec) {
    var line = rounded(spec.loop, 9);
    return { radius: 110, draw: function (pen, t) {
      if (away(pen, spec.p) > 420) return;
      for (var k = 0; k < 4; k++) { var w = line.at(t * 13 - k * 6.4), f = fr(w.p, w.yaw, 0.48); if (k) tinCar(pen, f, ['', '#f08ab0', '#f6c832', '#5ab8c8'][k], '#fffaf0', 0); else tinEngine(pen, f, '#d8322a', '#f6c832', t); }
      var q = line.at(t * 13 + 1); for (k = 0; k < 3; k++) { var u = frac(t + k / 3); puff(pen, [q.p[0], q.p[1] + 4.4 + u * 3, q.p[2]], 0.8 + u * 1.4, 0.5 * (1 - u)); }
    } };
  });
  rig('wagon', function (spec) {
    return { radius: 80, draw: function (pen, t) {
      if (away(pen, spec.p) > 420) return;
      var L = Math.hypot(spec.c[0] - spec.a[0], spec.c[2] - spec.a[2]), u = frac(t * 7 / (2 * L)) * 2, back = u > 1, k = back ? 2 - u : u, p = lerp3(spec.a, spec.c, k), f = fr(p, back ? -Math.PI / 2 : Math.PI / 2), roll = t * 7 / 1.9;
      pen.part(f, 'box', [0, 3.0, 0], [5.2, 2.6, 9], '#5ab8c8'); pen.part(f, 'box', [0, 4.6, 0], [4.4, 1.0, 8.2], '#c8a068');
      for (var n = 0; n < 7; n++) pen.part(f, 'cyl', [(n % 3 - 1) * 1.3, 5.2 + (n % 2) * 0.5, -3 + n], [1.8, 0.5, 1.8], COATS[n % 6], { rx: 0.4 * (n % 3 - 1) });
      for (var s = -1; s <= 1; s += 2) for (var q = -1; q <= 1; q += 2) { var w = child(f, [s * 3.0, 1.9, q * 3.1], roll, 0, 0); pen.part(w, 'cyl', [0, 0, 0], [3.8, 0.7, 3.8], q > 0 ? '#d8322a' : '#f6c832', { rz: Math.PI / 2 }); for (var h = 0; h < 4; h++) pen.part(w, 'box', [s * 0.4, Math.sin(h * TAU / 4) * 0.7, Math.cos(h * TAU / 4) * 0.7], [0.2, 0.6, 0.6], '#26282e'); }
      person(pen, child(f, [0, 4.3, 3.2]), pose(global.Mannequin ? global.Mannequin.idle(t, 3) : {}, { sit: 'chair', seat: 0.9, hat: 'cap', hatColour: '#3a4a5a', la: -0.9, ra: -0.9 }));
      mouse(pen, child(f, [0, 0, 11.5]), t, 7, 1.5);
      pen.part(f, 'box', [1.4, 2.0, 7.0], [0.2, 0.2, 6], '#c8a068'); pen.part(f, 'box', [-1.4, 2.0, 7.0], [0.2, 0.2, 6], '#c8a068');
    } };
  });

  // ---- little animals, boxes every one
  function mouse(pen, f, t, speed, s) {
    var was = pen.blocks; pen.blocks = true;
    var g = child(f, [0, 0, 0], 0, 0, 0, s || 1), run = t * (speed || 0) * 1.7, bob = Math.abs(Math.sin(run)) * 0.16;
    pen.part(g, 'box', [0, 1.1 + bob, -0.5], [1.5, 1.5, 2.6], '#a89a94'); pen.part(g, 'box', [0, 1.3 + bob, -1.5], [1.7, 1.6, 1.4], '#9a8c86');
    pen.part(g, 'box', [0, 1.6 + bob, 1.3], [1.2, 1.1, 1.3], '#b4a6a0'); pen.part(g, 'box', [0, 1.4 + bob, 2.1], [0.6, 0.6, 0.6], '#c8bab4'); pen.part(g, 'box', [0, 1.45 + bob, 2.46], [0.3, 0.3, 0.2], '#f0a0a8');
    for (var q = -1; q <= 1; q += 2) { pen.part(g, 'box', [q * 0.6, 2.5 + bob, 0.9], [0.8, 0.9, 0.24], '#b4a6a0'); pen.part(g, 'box', [q * 0.6, 2.5 + bob, 1.04], [0.5, 0.6, 0.1], '#f0b8c0'); pen.part(g, 'box', [q * 0.42, 1.8 + bob, 1.98], [0.2, 0.26, 0.1], '#14100e');
      pen.part(g, 'box', [q * 0.5, 0.25, 0.8 + Math.sin(run + q) * 0.4], [0.36, 0.5, 0.7], '#f0b8c0'); pen.part(g, 'box', [q * 0.6, 0.25, -1.3 - Math.sin(run + q) * 0.4], [0.4, 0.5, 0.8], '#f0b8c0'); }
    var tl = child(g, [0, 1.0, -2.1], 0.2, Math.sin(t * 5) * 0.3, 0); for (var k = 0; k < 4; k++) { pen.part(tl, 'box', [0, 0, -0.45], [0.24, 0.24, 1.0], '#e8b0b4'); tl = child(tl, [0, 0, -0.9], -0.12, Math.sin(t * 5 - k) * 0.3, 0); }
    pen.blocks = was;
  }
  rig('mice', function (spec) {
    var runs = (spec.runs || []).map(function (r) { return path(r, true); });
    return { radius: 500, blocks: true, draw: function (pen, t) {
      runs.forEach(function (line, i) {
        for (var k = 0; k < 2; k++) {
          // a dash, a stop to think, a dash
          var c = t * 0.42 + i * 1.7 + k * 5.3, n = Math.floor(c), u = c - n, d = (n + smooth(Math.min(1, u / 0.62))) * 26 + k * line.length * 0.5;
          var w = line.at(d); if (away(pen, w.p) > 170) continue;
          mouse(pen, fr(w.p, w.yaw + (u > 0.62 ? 0.7 * Math.sin(c * 9) : 0)), t, u < 0.62 ? 13 : 0, 1.25);
        }
      });
    } };
  });
  rig('spider', function (spec) {
    return { radius: 140, blocks: true, draw: function (pen, t) {
      if (away(pen, spec.p) > (spec.big ? 420 : 120)) return;
      var s = spec.big ? 2.8 : 1.0, u = 0.5 - 0.5 * Math.cos(t * 0.31 + spec.p[0]), y = -u * (spec.drop - 4), sway = Math.sin(t * 0.9) * 0.05;
      var at = [spec.p[0] + sway * -y, spec.p[1] + y, spec.p[2]];
      pen.rod(spec.p, [at[0], at[1] + 0.6 * s, at[2]], 0.09 * s, '#e8ecf0', { a: 0.8 }, 'box');
      var f = child(fr(at, t * 0.3), [0, 0, 0], 0, 0, 0, s);
      pen.part(f, 'box', [0, 0, -0.7], [1.7, 1.5, 1.8], '#3a2a30'); pen.part(f, 'box', [0, 0.1, -0.7], [0.6, 1.56, 0.8], '#d8a83a'); pen.part(f, 'box', [0, -0.1, 0.7], [1.0, 0.9, 1.0], '#4a363c');
      for (var q = -1; q <= 1; q += 2) { pen.part(f, 'box', [q * 0.24, 0.1, 1.22], [0.24, 0.24, 0.1], '#ffffff'); for (var k = 0; k < 4; k++) { var w = Math.sin(t * 6 + k * 1.6 + q) * 0.18, leg = child(f, [q * 0.5, 0, 0.7 - k * 0.45], 0, (k - 1.5) * 0.36 * q, q * (0.5 + w)); pen.part(leg, 'box', [q * 0.9, 0, 0], [1.8, 0.18, 0.18], '#2a1e24'); var lo = child(leg, [q * 1.8, 0, 0], 0, 0, q * -1.25); pen.part(lo, 'box', [q * 0.8, 0, 0], [1.6, 0.16, 0.16], '#2a1e24'); } }
    } };
  });
  rig('flock', function (spec) {
    return { radius: 80, blocks: true, draw: function (pen, t) {
      if (away(pen, spec.p) > 380) return;
      (spec.sheep || []).forEach(function (s, i) {
        // cotton wool on four pins, each on its own little square of green card, hopping when it thinks nobody sees
        var hop = frac(t * 0.13 + i * 0.29), up = hop < 0.12 ? Math.abs(Math.sin(hop / 0.12 * Math.PI * 3)) * 1.3 : 0, a = i * 1.9 + Math.floor(t * 0.13 + i * 0.29) * 0.8;
        var f = fr([s[0][0], s[0][1] + up, s[0][2]], a);
        pen.part(f, 'box', [0, 0.16, 0], [4.4, 0.3, 6], '#3f8a34'); pen.part(f, 'box', [0, 3.3, -0.2], [3.4, 2.8, 4.8], '#fdfcf6', { dec: 'fa_wool', dw: 1 }); pen.part(f, 'box', [0, 4.8, -0.4], [2.5, 0.8, 3.6], '#fffef8');
        var nod = Math.sin(t * 0.7 + i) > 0.2 ? 0.7 : 0, h = child(f, [0, 4.2, 2.3], nod, 0.4 * Math.sin(t * 0.5 + i), 0);
        pen.part(h, 'box', [0, 0, 0.9], [1.5, 1.6, 2.0], '#2a2628'); pen.part(h, 'box', [0, 1.0, 0.4], [1.6, 0.7, 1.2], '#fdfcf6'); for (var q = -1; q <= 1; q += 2) { pen.part(h, 'box', [q * 1.1, 0.3, 0.4], [0.8, 0.4, 0.5], '#2a2628', { rz: q * -0.4 }); pen.part(h, 'box', [q * 0.78, 0.3, 1.3], [0.1, 0.36, 0.36], '#ffffff'); }
        for (var k = 0; k < 4; k++) pen.part(f, 'box', [k % 2 ? 1.1 : -1.1, 1.1, k < 2 ? 1.5 : -1.8], [0.5, 2.0, 0.5], '#2a2628');
      });
    } };
  });
  function bird(pen, f, body, bill, neck, s) {
    var g = child(f, [0, 0, 0], 0, 0, 0, s);
    pen.part(g, 'box', [0, 0.9, 0], [2.6, 1.8, 4.2], body); pen.part(g, 'box', [0, 1.6, -2.4], [1.8, 1.0, 1.4], body, { rx: 0.4 });
    for (var q = -1; q <= 1; q += 2) pen.part(g, 'box', [q * 1.4, 1.3, -0.3], [0.4, 1.2, 3.2], body, { rx: 0.12 });
    var h = child(g, [0, 1.6, 1.6], 0, 0, 0); pen.part(h, 'box', [0, neck / 2, 0], [0.9, neck, 0.9], body, { rx: 0.1 }); pen.part(h, 'box', [0, neck + 0.4, 0.5], [1.2, 1.1, 1.7], body); pen.part(h, 'box', [0, neck + 0.2, 1.7], [0.8, 0.4, 1.0], bill); for (q = -1; q <= 1; q += 2) pen.part(h, 'box', [q * 0.62, neck + 0.6, 0.8], [0.1, 0.3, 0.3], '#14100e');
  }
  rig('ducks', function (spec) { return { radius: 30, blocks: true, draw: function (pen, t) { if (away(pen, spec.p) > 260) return; for (var k = 0; k < 3; k++) { var a = t * 0.5 + k * TAU / 3; bird(pen, fr([spec.p[0] + Math.cos(a) * spec.r, spec.p[1] - 0.3 + 0.12 * Math.sin(t * 3 + k), spec.p[2] + Math.sin(a) * spec.r], -a), '#f6cc2a', '#f08a2a', 0.7, 0.8); } } }; });
  rig('swans', function (spec) {
    return { radius: 60, blocks: true, draw: function (pen, t) {
      if (away(pen, spec.p) > 420) return;
      for (var k = 0; k < 3; k++) { var a = t * 0.13 + k * 0.42, p = [spec.p[0] + Math.cos(a) * spec.rx, spec.p[1] - 0.2, spec.p[2] + Math.sin(a) * spec.rz], w = Math.atan2(-Math.sin(a) * spec.rx, Math.cos(a) * spec.rz); bird(pen, fr(p, w), '#fdfdfa', '#f08a2a', k === 2 ? 1.6 : 2.6, k === 2 ? 0.8 : 1.35);
        for (var r = 0; r < 2; r++) { var u = frac(t * 0.5 + r / 2); pen.part(fr([p[0], p[1] + 0.22, p[2]]), 'cyl', [0, 0, 0], [4 + u * 7, 0.03, 4 + u * 7], '#ffffff', { a: 0.16 * (1 - u) }); } }
    } };
  });
  rig('bookworm', function (spec) {
    return { radius: 40, blocks: true, draw: function (pen, t) {
      if (away(pen, spec.p) > 300) return;
      var c = frac(t / 11), out = smooth(Math.min(c / 0.12, (0.62 - c) / 0.12)) * 9; if (out < 0.1) return;
      var f = fr(spec.p, 0.2 * Math.sin(t * 0.9));
      for (var k = 0; k < 5; k++) { var z = out - k * 1.9; if (z < -0.6) break; pen.part(f, 'box', [Math.sin(t * 2 + k) * 0.14, 0.34 * Math.sin(t * 4 - k * 1.1), z], [2.3 - k * 0.1, 2.3 - k * 0.1, 1.8], k % 2 ? '#7ac84a' : '#93dc5c'); }
      var h = child(f, [0, 0.5, out + 1.2], 0, 0.5 * Math.sin(t * 0.7), 0.1 * Math.sin(t)); pen.part(h, 'box', [0, 0, 0], [2.6, 2.6, 2.2], '#a4ea6a');
      for (var q = -1; q <= 1; q += 2) { pen.part(h, 'box', [q * 0.66, 0.36, 1.14], [1.1, 1.1, 0.2], '#26282e'); pen.part(h, 'box', [q * 0.66, 0.36, 1.2], [0.8, 0.8, 0.2], '#e8f6ff', { m: 'neon' }); pen.part(h, 'box', [q * 0.66, 0.3, 1.32], [0.26, 0.36, 0.1], '#14100e'); } pen.part(h, 'box', [0, 0.36, 1.2], [0.3, 0.2, 0.2], '#26282e');
    } };
  });

  // ---- people
  function doing(t, what, seed) {
    var M = global.Mannequin; if (!M) return {};
    if (what === 'cheer') return M.cheer(t, seed);
    if (what === 'clap') return M.clap(t, seed);
    if (what === 'wave') return M.merge(M.idle(t, seed), M.wave(t, 1));
    if (what === 'talk') return M.merge(M.idle(t, seed), M.talk(t, seed, -1));
    if (what === 'read') return M.merge(M.idle(t, seed), { aimL: [0.9, 1.3, 1.5], aimR: [-0.9, 1.3, 1.5], nod: 0.35, hold: function (pen, h) { pen.part(h, 'box', [0.9, 0.5, 0.1], [2.6, 1.9, 0.1], '#ece6d6', { ry: 0.0, dec: 'attic_news2' }); } });
    return M.idle(t, seed);
  }
  rig('folk', function (spec) {
    return { radius: 700, draw: function (pen, t) {
      (spec.people || []).forEach(function (p) {
        if (away(pen, p[0]) > 230) return;
        person(pen, fr(p[0], p[1]), pose(doing(t, p[2], p[3]), { t: t, hat: HATS[p[3] % HATS.length], hatColour: COATS[(p[3] * 5 + 1) % 6], kit: p[3] % 3 === 0 ? [{ k: 'scarf', c: COATS[p[3] % 6] }] : (p[3] % 3 === 1 ? [{ k: 'satchel' }] : []) }));
      });
    } };
  });
  rig('upside', function (spec) {
    return { radius: 30, draw: function (pen, t) {
      if (away(pen, spec.p) > 260) return;
      pen.part(fr(spec.p), 'cyl', [0, 0.1, 0], [2.6, 0.2, 2.6], '#f6f2e0', { a: 0.9 });                        // the glue
      var f = child(fr([spec.p[0], spec.p[1] + 5.4, spec.p[2]], 0.4), [0, 0, 0], 0, 0, Math.PI), k = Math.sin(t * 1.4);
      person(pen, f, { ll: 0.5 * k, rl: -0.5 * k, lk: 0.5, rk: 0.4, la: -0.3 + 0.2 * k, ra: -0.3 - 0.2 * k, lx: 0.7, rx: 0.7, hat: null, kit: [{ k: 'tie', c: '#d8322a' }] });
    } };
  });
  rig('sliders', function (spec) {
    return { radius: 120, draw: function (pen, t) {
      if (away(pen, spec.p) > 380) return;
      (spec.slots || []).forEach(function (s, i) {
        var L = Math.hypot(s[1][0] - s[0][0], s[1][2] - s[0][2]), n = i < 2 ? 3 : 2, yaw = Math.atan2(s[1][0] - s[0][0], s[1][2] - s[0][2]);
        for (var k = 0; k < n; k++) {
          // stiff as a peg, on a disc, along the slot; at the end round like a shot and back
          var u = frac(t * 5.5 / (2 * L) + k / n) * 2, back = u > 1, x = back ? 2 - u : u, near = Math.min(x, 1 - x) * L, turn = near < 1.2 ? (1 - near / 1.2) * Math.PI / 2 : 0;
          var f = fr(lerp3(s[0], s[1], x), yaw + (back ? Math.PI : 0) + (x > 0.5 ? turn : -turn));
          pen.part(f, 'cyl', [0, 0.1, 0], [2.4, 0.2, 2.4], '#d8b47c');
          person(pen, child(f, [0, 0.2, 0]), { hat: HATS[(i * 3 + k * 2) % HATS.length], hatColour: COATS[(i + k * 2) % 6], hold: k % 2 ? 'bag' : null, kit: k === 1 ? [{ k: 'apron' }] : [{ k: 'neckerchief', c: COATS[(k + i) % 6] }], ra: k % 2 ? 0 : -0.5, la: 0.1, ll: 0.16, rl: -0.16 });
        }
      });
    } };
  });
  rig('spares', function (spec) {
    return { radius: 60, draw: function (pen, t) {
      if (away(pen, spec.p) > 95) return;
      (spec.rows || []).forEach(function (row, i) {
        row.forEach(function (p, k) {
          var s = i * 4 + k, wink = h1(s * 3.3 + Math.floor(t / 4)) > 0.93;                                          // (one of them waves)
          person(pen, fr(p, Math.PI), pose(wink && global.Mannequin ? global.Mannequin.wave(t, 1) : {}, { hat: s % 4 ? null : HATS[s % HATS.length], hatColour: COATS[s % 6] }));
        });
      });
    } };
  });
  rig('soldiers', function (spec) {
    function rifle(pen, h) { pen.part(h, 'box', [0, 1.2, 0.2], [0.24, 4.2, 0.24], '#5a3a22'); pen.part(h, 'box', [0, 3.6, 0.2], [0.12, 1.2, 0.12], '#d8dce0', { m: 'metal' }); }
    function bearskin(pen, top) { pen.part(top, 'rbox', [0, 0.7, 0], [1.7, 2.0, 1.6], '#1e1a1e'); pen.part(top, 'box', [0, -0.2, 0.86], [1.2, 0.2, 0.1], '#e8c25a'); }
    return { radius: 60, draw: function (pen, t) {
      if (away(pen, spec.p) > 260) return;
      (spec.line || []).forEach(function (p, i) {
        var beat = t * 2 - i * 0.35, step = Math.floor(t / 7) % 2, sw = step ? Math.sin(beat * Math.PI) * 0.8 : 0;
        pen.part(fr(p), 'box', [0, 0.2, 0], [3.4, 0.4, 3.4], '#3f8a34');
        person(pen, fr([p[0], p[1] + 0.4, p[2]], 0), { ll: Math.min(0, sw), rl: Math.min(0, -sw), lk: Math.max(0, -sw) * 0.9, rk: Math.max(0, sw) * 0.9, la: -Math.max(0, sw) * 0.5, ra: -1.0, hold: rifle, hat: bearskin, kit: [{ k: 'vest', c: '#d8281e' }, { k: 'armband', c: '#f6c832' }] });
      });
    } };
  });
  rig('joker', function (spec) {
    function cap(pen, top) { [['#d8322a', -0.7, 0.7], ['#f6c832', 0.7, -0.7], ['#3aa655', 0, 0]].forEach(function (c, i) { var h = child(top, [c[1] * 0.4, 0.2, i === 2 ? -0.3 : 0.1], i === 2 ? -0.7 : 0, 0, c[2]); pen.part(h, 'cone', [0, 0.8, 0], [0.9, 1.9, 0.9], c[0]); pen.part(h, 'sph', [0, 1.8, 0], [0.4, 0.4, 0.4], GOLD, { m: 'metal' }); }); }
    return { radius: 30, draw: function (pen, t) { if (away(pen, spec.p) > 320) return; var w = Math.sin(t * 1.7) * 0.13; person(pen, child(fr(spec.p, t * 0.12), [0, 0, 0], 0, 0, w), { rl: -0.9, rk: 1.6, lx: 1.35 + w * 3, rx: 1.35 - w * 3, sway: -w * 1.4, hat: cap, kit: [{ k: 'neckerchief', c: '#f6c832' }] }); } };
  });
  rig('jack', function (spec) {
    var out = 0, want = 0, hold = 0;
    return { radius: 40, update: function (dt, t, ctx) {
      if (hold > 0) hold -= dt;
      if (near(ctx, spec.p, 17) && hold <= -4) { hold = 5; sound(ctx, 'rr_attic_boing', spec.p, 160, 1); }
      if (hold <= 0) hold = Math.max(-5, hold - dt);
      want = hold > 0 ? 1 : 0; out += (want - out) * Math.min(1, dt * (want ? 9 : 2));
    }, draw: function (pen, t) {
      if (away(pen, spec.p) > 260) return;
      var f = fr(spec.p), wob = Math.sin(t * 9) * 0.14 * out;
      pen.part(child(f, [0, 0, -6], -out * 1.9, 0, 0), 'box', [0, 0.4, 6], [12.4, 0.8, 12.4], '#f6c832', { dec: 'attic_harlequin' });
      if (out < 0.05) return;
      for (var k = 0; k < 6; k++) pen.part(f, 'torus', [Math.sin(k) * 0.4 * wob, k * 1.5 * out, 0], [6, 3, 6], '#c8ccd2', { m: 'metal', rx: 0.12 * (k % 2 ? 1 : -1) });
      person(pen, child(f, [0, 8.6 * out - 2, 0], 0, 0, wob), { la: -2.6 + wob, ra: -2.6 - wob, lx: 0.5, rx: 0.5, scale: 1.5, hat: 'tophat', hatColour: '#3aa655', kit: [{ k: 'neckerchief', c: '#d8322a' }] });
    } };
  });

  // ---- Gran, as far as anybody down here can see of her
  var SKIN = '#e8d9b8', WOOLLY = '#8a5ac0';
  function slipper(pen, f) {
    pen.part(f, 'box', [0, 1.4, 0], [11.5, 2.8, 28], '#5a3a2a'); pen.part(f, 'box', [0, 6.2, 5.4], [11.8, 7.0, 16.4], '#e87aa0', { dec: 'fa_wool', dw: 1 }); pen.part(f, 'box', [0, 5.4, -8.4], [11.8, 5.2, 11.4], '#d8628a');
    pen.part(f, 'box', [0, 8.6, -3.4], [12.6, 3.6, 12.6], '#fbf4ee', { dec: 'fa_wool', dw: 1 }); pen.part(f, 'box', [0, 10.4, 10.0], [4.6, 4.6, 4.6], '#fbf4ee', { ry: 0.6 }); pen.part(f, 'box', [0, 16.0, -4.6], [8.6, 14.0, 8.8], '#c89a72');
    pen.part(f, 'box', [0, 13.0, -4.6], [9.2, 2.6, 9.4], '#b0845e');
  }
  rig('slippers', function (spec) {
    return { radius: 90, draw: function (pen, t) {
      // up the ladder to see how it is all getting on, a think, and down again for the tea
      var c = frac(t / 62) * 62, y;
      if (c > 24) return;
      y = c < 9 ? mix(spec.floor + 4, -24, smooth(c / 9)) : (c < 15 ? -24 : mix(-24, spec.floor + 4, smooth((c - 15) / 9)));
      var step = c < 9 || c > 15 ? Math.sin(c * 3.4) : 0, f = fr([spec.p[0], y, spec.p[2]], -Math.PI / 2);
      slipper(pen, child(f, [-7.6, Math.max(0, step) * 5, 0], 0.05, 0, 0)); slipper(pen, child(f, [7.6, Math.max(0, -step) * 5, 0], 0.05, 0, 0));
      pen.part(f, 'box', [0, 32 + Math.abs(step), -5], [36, 20, 19], WOOLLY, { dec: 'attic_carton_none' }); pen.part(f, 'box', [0, 23 + Math.abs(step), -5], [36.6, 2.4, 19.6], '#fbf4ee');
    } };
  });
  function bigHand(pen, f, grip) {
    // palm down, fingers forward (+z): beige, a ring, a lilac cardigan
    pen.part(f, 'box', [0, 0, 0], [13.0, 4.6, 13.0], SKIN);
    for (var k = 0; k < 4; k++) { var g = child(f, [-4.9 + k * 3.25, 0, 6.2], 0.3 + grip * 0.75, 0, 0), l = [5.6, 6.4, 6.0, 4.8][k]; pen.part(g, 'box', [0, 0, l / 2], [2.9, 3.0, l + 0.6], SKIN); if (k === 2) pen.part(g, 'box', [0, 0.1, 1.8], [3.3, 3.4, 1.0], GOLD, { m: 'metal' }); g = child(g, [0, 0, l], 0.3 + grip * 0.9, 0, 0); pen.part(g, 'box', [0, 0, l * 0.42], [2.6, 2.7, l * 0.9], SKIN); pen.part(g, 'box', [0, 1.1, l * 0.66], [1.8, 0.7, 1.8], '#f0b0b8'); }
    var th = child(f, [6.4, -0.6, 0.4], 0.5 + grip * 0.5, -0.6 + grip * 0.35, 0); pen.part(th, 'box', [0, 0, 3.6], [3.3, 3.2, 8.0], SKIN); th = child(th, [0, 0, 7.4], grip * 0.5, 0.35 * grip, 0); pen.part(th, 'box', [0, 0, 2.2], [2.9, 2.8, 5.0], SKIN);
    pen.part(f, 'box', [0, 0.4, -9.0], [9.6, 5.4, 7.0], SKIN); pen.part(f, 'box', [0, 0.8, -15.0], [13.8, 9.6, 7.0], '#fbf4ee', { dec: 'fa_wool', dw: 1 });
    var arm = child(f, [0, 2.4, -17], 0.62, 0, 0); for (k = 0; k < 6; k++) pen.part(arm, 'box', [0, 0, -7 - k * 13.6], [15.6 + k * 0.7, 12.6 + k * 0.7, 14.0], k % 2 ? '#7a4ab0' : WOOLLY);
    pen.part(f, 'cyl', [0, 4.0, -10.8], [6.4, 0.8, 6.4], '#fbf8ee'); pen.part(f, 'box', [0, 4.6, -10.8], [0.4, 0.2, 2.4], '#26282e');
  }
  function brush(pen, f, s) { pen.part(f, 'cyl', [0, 0.5 * s, 0], [1.5 * s, s, 1.5 * s], '#c8a068'); for (var k = 0; k < 5; k++) { var w = (3.6 - k * 0.66) * s; pen.part(f, 'cone', [0, (2.1 + k * 0.92) * s, 0], [w, 1.5 * s, w], k % 2 ? '#2f8a4a' : '#3aa655'); } }
  rig('hand', function (spec) {
    return { radius: 900, draw: function (pen, t) {
      // she cannot decide where it goes: picks up the last tree she put in, and tries it over there
      var n = Math.floor(t / 34), c = t - n * 34, S = spec.spots, a = S[n % S.length], b = S[(n + 1) % S.length], up = 74, s = 2.6, p, grip = 1, tree;
      if (c < 3) { p = [a[0], mix(a[1] + up + 60, a[1] + 6 * s, smooth(c / 3)), a[2]]; grip = 0.15; tree = a; }
      else if (c < 3.7) { p = [a[0], a[1] + 6 * s, a[2]]; grip = mix(0.15, 1, (c - 3) / 0.7); tree = a; }
      else if (c < 10) { var u = smooth((c - 3.7) / 6.3); p = lerp3(a, b, u); p[1] += 6 * s + Math.sin(u * Math.PI) * 38; tree = [p[0], p[1] - 6 * s, p[2]]; }
      else if (c < 11) { p = [b[0], b[1] + 6 * s, b[2]]; grip = mix(1, 0.1, c - 10); tree = b; }
      else if (c < 14.5) { p = [b[0], b[1] + 6 * s + smooth((c - 11) / 3.5) * (up + 70), b[2]]; grip = 0.1; tree = b; }
      else { brush(pen, fr(b), s); return; }
      brush(pen, fr(tree), s); bigHand(pen, child(fr([p[0], p[1] + 3, p[2]], 0.3 + n % 3), [0, 0, -9], 0.12, 0, 0), grip);
    } };
  });

  // ---- cloth, smoke, string, light
  rig('flag', function (spec) { return { radius: 30, draw: function (pen, t) { if (away(pen, spec.p) > 420) return; var g = fr(spec.p, 0.7); for (var k = 0; k < 6; k++) { pen.part(g, 'box', [0, 0, 0.8], [0.12, 4.8, 1.7], k % 2 ? '#fdf6f0' : '#f6c8d4'); if (k === 4) pen.part(g, 'box', [0.1, -1.2, 0.8], [0.1, 1.2, 1.0], '#8a4ac0'); g = child(g, [0, -0.05, 1.6], 0, 0.42 * Math.sin(t * 5 - k * 0.9), 0); } } }; });
  rig('vane', function (spec) { return { radius: 30, blocks: true, draw: function (pen, t) { if (away(pen, spec.p) > 420) return; var f = fr(spec.p, 0.9 * Math.sin(t * 0.21) + 0.5 * Math.sin(t * 0.7)); pen.part(f, 'box', [0, 0, 0], [0.3, 0.3, 6], GOLD, { m: 'metal' }); pen.part(f, 'box', [0, 0, 3.2], [0.3, 1.2, 0.8], GOLD, { m: 'metal' }); pen.part(f, 'box', [0, 1.3, -0.4], [0.4, 1.4, 2.8], '#26242a'); pen.part(f, 'box', [0, 2.2, 1.2], [0.5, 1.3, 1.3], '#26242a'); pen.part(f, 'box', [0, 3.0, 0.9], [0.4, 0.6, 0.3], '#26242a'); pen.part(f, 'box', [0, 3.0, 1.5], [0.4, 0.6, 0.3], '#26242a'); pen.part(f, 'box', [0, 2.4, -2.2], [0.3, 2.4, 0.4], '#26242a', { rx: 0.4 }); } }; });
  rig('washing', function (spec) {
    var things = [['#d8322a', 3.0, 3.4], ['#f6f2ea', 4.2, 4.6], ['#3a9ad8', 2.6, 3.0], ['#f6c832', 1.4, 3.6]];
    return { radius: 40, draw: function (pen, t) { if (away(pen, spec.p) > 260) return; pen.rod(spec.a, spec.c, 0.14, '#f6f2ea', null, 'box'); things.forEach(function (w, i) { var p = lerp3(spec.a, spec.c, (i + 0.7) / 4.4), f = child(fr(p, Math.PI / 2), [0, 0, 0], 0, 0, 0.22 * Math.sin(t * 1.6 + i)); pen.part(child(f, [0, 0, 0], 0.14 * Math.sin(t * 2 + i), 0, 0), 'box', [0, -w[2] / 2, 0], [0.16, w[2], w[1]], w[0]); pen.part(f, 'box', [0, 0, w[1] * 0.36], [0.4, 0.8, 0.24], '#e2c088'); }); } };
  });
  rig('smoke', function (spec) {
    // cotton wool on a bent wire, which is what smoke is on a layout
    return { radius: 700, draw: function (pen, t) { (spec.stacks || []).forEach(function (p, i) { if (away(pen, p) > 330) return; var g = fr(p, i * 1.3); for (var k = 0; k < 5; k++) { g = child(g, [0, 1.7 + k * 0.4, 0], 0.16 + 0.05 * Math.sin(t * 1.1 + i + k), 0, 0.07 * Math.sin(t * 0.9 + i * 2 + k)); var s = 1.6 + k * 0.62; pen.part(g, 'sph', [0, 0, 0], [s * 1.2, s, s * 1.1], k % 2 ? '#fdfcf8' : '#eeece6'); if (k > 1) pen.part(g, 'sph', [s * 0.4, 0.2, 0.3], [s * 0.7, s * 0.6, s * 0.7], '#ffffff'); } }); } };
  });
  rig('steam', function (spec) { return { radius: 80, draw: function (pen, t) { if (away(pen, spec.p) > 330) return; (spec.cups || []).concat([spec.spout]).forEach(function (p, i) { for (var k = 0; k < 4; k++) { var u = frac(t * 0.26 + k / 4 + i * 0.13); puff(pen, [p[0] + Math.sin(u * 7 + i) * 0.9, p[1] + u * 9, p[2] + Math.cos(u * 5 + i) * 0.7], 1.2 + u * 3, 0.36 * (1 - u)); } }); } }; });
  rig('iron', function (spec) { return { radius: 40, draw: function (pen, t) { if (away(pen, spec.p) > 330) return; var c = frac(t / 5); for (var k = 0; k < 6; k++) { var u = clamp(c * 2.4 - k * 0.08, 0, 1); if (u <= 0 || u >= 1) continue; puff(pen, [spec.p[0] - 1 - u * 7, spec.p[1] + u * 5, spec.p[2] + (k - 2.5) * u * 2], 1.4 + u * 4, 0.5 * (1 - u)); } } }; });
  rig('lights', function (spec) {
    return { radius: 900, draw: function (pen, t) {
      (spec.strings || []).forEach(function (s, i) {
        var a = s[0], b = s[1], n = s[2], L = Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]); if (away(pen, lerp3(a, b, 0.5)) > 430) return;
        var last = a, sag = Math.min(4.5, L * 0.09);
        for (var k = 1; k <= n; k++) { var u = k / n, p = lerp3(a, b, u); p[1] -= sag * 4 * u * (1 - u); pen.rod(last, p, 0.16, '#1e4a2a', null, 'box'); last = p; if (k === n) break; var on = 0.5 + 0.5 * Math.sin(t * 2.4 + k * 1.9 + i * 2.2) > 0.22; pen.part(fr([p[0], p[1] - 0.9, p[2]]), 'box', [0, 0, 0], [0.9, 1.3, 0.9], BULBS[(k + i) % 5], on ? { m: 'neon' } : null); if (on && pen.near !== false && away(pen, p) < 110) pen.part(fr([p[0], p[1] - 0.9, p[2]]), 'sph', [0, 0, 0], [3, 3, 3], BULBS[(k + i) % 5], { a: 0.18, m: 'neon' }); }
      });
    } };
  });
  rig('treelights', function (spec) { return { radius: 50, draw: function (pen, t) { if (away(pen, spec.p) > 380) return; var f = fr(spec.p), s = spec.s; for (var k = 0; k < 22; k++) { var u = k / 22, a = k * 1.25, r = (1.75 - u * 1.45) * s, on = Math.sin(t * 3 + k * 2.1) > -0.3; pen.part(f, 'box', [Math.cos(a) * r, (1.75 + u * 4.3) * s, Math.sin(a) * r], [0.24 * s, 0.3 * s, 0.24 * s], BULBS[k % 5], on ? { m: 'neon' } : null); } var g = child(f, [0, 7.2 * s, 0], 0, t * 0.8, 0); for (k = 0; k < 4; k++) pen.part(g, 'box', [0, 0, 0], [0.34 * s, 1.5 * s, 0.24 * s], '#ffe27a', { rz: k * Math.PI / 4, m: 'neon' }); } }; });
  rig('ringlamps', function (spec) { return { radius: 60, draw: function (pen, t) { if (away(pen, spec.p) > 420) return; (spec.lamps || []).forEach(function (p, i) { var on = Math.floor(t * 5) % spec.lamps.length === i || Math.floor(t * 5 + spec.lamps.length / 2) % spec.lamps.length === i; pen.part(fr(p), 'box', [0, 0, 0], [0.9, 0.9, 0.9], on ? '#fff2a8' : '#c88a2a', on ? { m: 'neon' } : null); if (on) pen.part(fr(p), 'sph', [0, 0, 0], [4, 4, 4], '#ffe27a', { a: 0.3, m: 'neon' }); }); } }; });
  rig('warm', function (spec) {
    // the warm patches: the rail glowing a little, the air going up off it
    return { radius: 700, draw: function (pen, t, ctx) {
      var tw = ctx && ctx.twist ? ctx.twist() : null, warm = tw && tw.cat && tw.cat.warm, n = spec.spots.length / 2;
      spec.spots.forEach(function (s, i) {
        if (away(pen, s[0]) > 300) return; var lane = i < n ? 'a' : 'b'; if (warm && warm[lane] && !warm[lane][i % n]) return;
        var f = fr(s[0], s[1]), g = 0.5 + 0.5 * Math.sin(t * 1.3 + i);
        for (var q = -1; q <= 1; q += 2) pen.part(f, 'box', [q * 1.6, 0.5, 0], [0.5, 0.1, 26], '#ff9a3a', { a: 0.4 + 0.2 * g, m: 'neon' }); pen.part(f, 'cyl', [0, 0.42, 0], [30, 0.06, 30], '#ffb45a', { a: 0.07 + 0.04 * g, m: 'neon' });
        for (var k = 0; k < 5; k++) { var u = frac(t * 0.3 + k / 5), x = (h1(k + i * 7) - 0.5) * 14, z = (h1(k * 3 + i) - 0.5) * 22; pen.part(f, 'box', [x + Math.sin(t * 2 + k) * 0.5, 1 + u * 7, z], [0.2, 2.4, 0.2], '#ffe0a8', { a: 0.34 * Math.sin(u * Math.PI), m: 'neon' }); }
      });
    } };
  });
  rig('torch', function (spec) { return { radius: 160, draw: function (pen, t) { if (away(pen, spec.p) > 480) return; var f = fr(spec.p, Math.PI), g = 1 + 0.05 * Math.sin(t * 11) * (Math.sin(t * 0.7) > 0.8 ? 3 : 1); pen.part(f, 'cone', [0, 1.5, 46], [34, 92, 34], '#fff0c0', { rx: -Math.PI / 2, a: 0.09 * g, m: 'neon' }); pen.part(f, 'cone', [0, 1.0, 36], [17, 72, 17], '#fff6d8', { rx: -Math.PI / 2, a: 0.1 * g, m: 'neon' }); pen.part(f, 'cyl', [0, -3.1, 62], [30, 0.06, 62], '#fff0c0', { a: 0.12 * g, m: 'neon' }); for (var k = 0; k < 12; k++) { var u = frac(t * 0.05 + h1(k)), z = 8 + h1(k * 3) * 70, r = 2 + z * 0.12; pen.part(f, 'box', [Math.sin(k * 2.4 + t * 0.3) * r, 1 + Math.cos(k * 1.7 + u * TAU) * r * 0.7, z], [0.22, 0.22, 0.22], '#ffffff', { a: 0.8, m: 'neon' }); } } }; });
  rig('salt', function (spec) { return { radius: 200, draw: function (pen, t) { if (away(pen, spec.p) > 480) return; var f = fr(spec.p, t * 0.55); for (var s = 0; s < 2; s++) { var g = child(f, [0, 0, 0], 0, s * Math.PI, 0); pen.part(g, 'cone', [0, 0, 38], [15, 72, 9], '#fff6c8', { rx: -Math.PI / 2, a: 0.13, m: 'neon' }); } pen.part(f, 'box', [0, 0, 0], [3, 3, 7.6], '#ffffff', { m: 'neon' }); } }; });
  rig('film', function (spec) { return { radius: 40, draw: function (pen, t) { if (away(pen, spec.p) > 150) return; var f = fr(spec.p), g = h1(Math.floor(t * 14)); pen.part(f, 'box', [0, 0, 0.06], [15.4, 6.6, 0.06], g > 0.5 ? '#ffffff' : '#a8b4c8', { a: 0.1 + 0.16 * g, m: 'neon' }); pen.part(f, 'box', [((t * 23) % 15) - 7.5, 0, 0.12], [0.12, 6.6, 0.04], '#26282e', { a: 0.5 }); for (var k = 0; k < 3; k++) { var u = frac(t * 0.7 + k / 3); pen.part(f, 'sph', [2.0 - u * 3.4 - 0.4, 1.2 + u * 1.7, 0.14], [0.5 + u, 0.5 + u, 0.05], '#ffffff', { a: 0.8 * (1 - u) }); } pen.part(f, 'cone', [0, 1.6, 8], [13, 15, 6], '#e8f0ff', { rx: Math.PI / 2, a: 0.06 + 0.03 * g, m: 'neon' }); } }; });
  rig('flash', function (spec) { return { radius: 90, update: function (dt, t, ctx) { var n = Math.floor(t / 19); if (n !== this.n && t - n * 19 < 1) { if (this.n !== undefined) sound(ctx, 'rr_attic_clack', spec.p, 160, 1); this.n = n; } }, draw: function (pen, t) { var u = (t % 19) / 0.3; pen.part(fr(spec.p), 'box', [0, 0, 0], [4, 2.4, 1.0], u < 1 ? '#ffffff' : '#d8dce0', u < 1 ? { m: 'neon' } : null); if (u < 1) { pen.part(fr(spec.p), 'sph', [0, 0, 2], [40 * u + 8, 30 * u + 6, 40 * u + 8], '#ffffff', { a: 0.5 * (1 - u), m: 'neon' }); } } }; });

  // ---- the fun of the fair
  rig('pinwheel', function (spec) { return { radius: 40, draw: function (pen, t) { if (away(pen, spec.p) > 420) return; var f = child(fr(spec.p), [0, 0, 0], 0, 0, t * 1.1); for (var k = 0; k < 6; k++) { var g = child(f, [0, 0, 0], 0, 0, k * TAU / 6); pen.part(g, 'box', [1.4, 4.4, 0.1], [3.0, 7.6, 0.24], ['#d8322a', '#f6c832', '#3aa655', '#2f7ad0', '#8a4ac0', '#f08a32'][k], { ry: 0.5, rz: -0.24 }); pen.part(g, 'box', [2.6, 6.4, 0.4], [1.4, 2.6, 0.2], '#fffaf0', { ry: 0.5 }); } pen.part(f, 'cyl', [0, 0, 0.6], [2.0, 0.6, 2.0], GOLD, { rx: Math.PI / 2, m: 'metal' }); } }; });
  function toyHorse(pen, f, c, saddle) {
    var was = pen.blocks; pen.blocks = true;
    pen.part(f, 'box', [0, 3.2, 0], [1.8, 2.0, 4.8], c); var n = child(f, [0, 3.9, 2.0], 0.55, 0, 0); pen.part(n, 'box', [0, 1.2, 0], [1.2, 2.8, 1.4], c); pen.part(n, 'box', [0, 1.5, -0.8], [0.5, 2.8, 0.6], saddle); var h = child(n, [0, 2.6, 0.2], 0.5, 0, 0); pen.part(h, 'box', [0, 0, 0.7], [1.1, 1.2, 2.4], c); for (var s = -1; s <= 1; s += 2) { pen.part(h, 'box', [s * 0.36, 0.9, -0.2], [0.3, 0.7, 0.3], c); pen.part(h, 'box', [s * 0.58, 0.2, 0.7], [0.1, 0.3, 0.3], '#14100e'); pen.part(f, 'box', [s * 0.6, 1.4, 1.8], [0.6, 2.4, 0.7], c, { rx: -0.7 }); pen.part(f, 'box', [s * 0.6, 1.4, -1.9], [0.6, 2.4, 0.7], c, { rx: 0.6 }); }
    pen.part(f, 'box', [0, 4.3, -0.2], [2.0, 0.5, 2.2], saddle); pen.part(f, 'box', [0, 3.2, -2.9], [0.5, 2.2, 0.8], saddle, { rx: 0.5 }); pen.blocks = was;
  }
  rig('carousel', function (spec) {
    var at = -20;
    return { radius: 60, update: function (dt, t, ctx) { if (t - at > 7 && near(ctx, spec.p, 34, 20)) { at = t; sound(ctx, 'rr_attic_musicbox', spec.p, 90, 0.55); } }, draw: function (pen, t) {
      if (away(pen, spec.p) > 420) return; var n = 8, f = fr(spec.p, t * 0.42);
      for (var k = 0; k < n; k++) { var a = k * TAU / n, y = 1.0 + 0.9 * Math.sin(t * 1.7 + k * 2.2), g = child(f, [Math.cos(a) * spec.r, 0, Math.sin(a) * spec.r], 0, -a, 0); pen.part(g, 'cyl', [0, 6.8, 0], [0.4, 13.8, 0.4], GOLD, { m: 'metal' }); toyHorse(pen, child(g, [0, y, 0]), ['#fdfaf4', '#c88a4a', '#5a5a66', '#f0c8d0'][k % 4], COATS[k % 6]); if (k % 2 === 0 && away(pen, spec.p) < 180) person(pen, child(g, [0, y + 4.55, -0.2]), { sit: 'astride', la: -1.2, ra: k % 4 ? -1.2 : -2.7, hat: HATS[k], hatColour: COATS[(k + 2) % 6], scale: 0.78 }); }
      for (k = 0; k < 16; k++) { var b = k * TAU / 16; pen.part(f, 'box', [Math.cos(b) * 13.4, 13.4, Math.sin(b) * 13.4], [0.8, 0.8, 0.8], BULBS[k % 5], Math.sin(t * 6 + k) > 0 ? { m: 'neon' } : null); }
    } };
  });
  rig('wheel', function (spec) {
    return { radius: 60, draw: function (pen, t) {
      if (away(pen, spec.p) > 520) return; var r = spec.r, a = t * 0.16, f = child(fr(spec.p), [0, 0, 0], 0, 0, a), n = 16;
      for (var s = -1; s <= 1; s += 2) { for (var k = 0; k < n; k++) { var b = (k + 0.5) * TAU / n; pen.part(child(f, [Math.cos(b) * r, Math.sin(b) * r, s * 2.6], 0, 0, b), 'box', [0, 0, 0], [0.9, r * TAU / n + 0.4, 0.9], k % 2 ? '#d8b47c' : '#c89a5a'); } for (k = 0; k < 8; k++) pen.part(child(f, [0, 0, s * 2.6], 0, 0, k * TAU / 8), 'box', [0, r / 2, 0], [0.36, r, 0.36], '#f6ecd2'); }
      pen.part(f, 'cyl', [0, 0, 0], [4.4, 7.4, 4.4], '#d8322a', { rx: Math.PI / 2 }); pen.part(f, 'cyl', [0, 0, 4.0], [2.4, 0.6, 2.4], GOLD, { rx: Math.PI / 2, m: 'metal' });
      for (k = 0; k < 8; k++) { var c = a + k * TAU / 8 + Math.PI / 2, p = [spec.p[0] + Math.cos(c) * r, spec.p[1] + Math.sin(c) * r, spec.p[2]], g = child(fr(p), [0, 0, 0], 0, 0, 0.08 * Math.sin(t * 1.3 + k)); pen.part(g, 'cyl', [0, 0, 0], [0.6, 6.4, 0.6], '#c8ccd2', { rx: Math.PI / 2, m: 'metal' }); pen.part(g, 'box', [0, -1.7, 0], [0.3, 3.4, 0.3], '#c8ccd2'); pen.part(g, 'cyl', [0, -3.6, 0], [6.6, 0.8, 6.6], COATS[k % 6]); pen.part(g, 'cyl', [0, -3.1, 0], [5.0, 0.3, 5.0], '#fffaf0'); if (k % 2 && away(pen, spec.p) < 220) { person(pen, child(g, [1.3, -3.6, 0], 0, Math.PI / 2, 0), { sit: 'chair', seat: 0.6, ra: -2.6 + 0.3 * Math.sin(t * 5 + k), hat: HATS[k], hatColour: COATS[(k + 1) % 6], scale: 0.82 }); } }
      for (k = 0; k < n; k++) { b = k * TAU / n; pen.part(f, 'box', [Math.cos(b) * r, Math.sin(b) * r, 3.3], [0.9, 0.9, 0.6], BULBS[k % 5], Math.sin(t * 4 - k * 0.8) > 0 ? { m: 'neon' } : null); }
    } };
  });
  rig('boats', function (spec) { return { radius: 90, draw: function (pen, t) { if (away(pen, spec.p) > 420) return; for (var k = 0; k < 4; k++) { var a = -t * 0.09 + k * TAU / 4 + 0.6, p = [spec.p[0] + Math.cos(a) * spec.rx, spec.p[1] - 0.1, spec.p[2] + Math.sin(a) * spec.rz], f = child(fr(p, Math.atan2(Math.sin(a) * spec.rx, -Math.cos(a) * spec.rz)), [0, 0, 0], 0.03 * Math.sin(t * 1.7 + k), 0, 0.06 * Math.sin(t * 1.3 + k)); pen.part(f, 'sph', [0, 0.9, 0], [4.8, 2.8, 7.0], '#a8703a'); pen.part(f, 'cyl', [0, 1.9, 0], [4.2, 0.4, 6.0], '#c8925a'); for (var q = 0; q < 3; q++) pen.part(f, 'box', [0, 0.7, -2 + q * 2], [4.9, 0.2, 0.24], '#7a4a22'); pen.part(f, 'box', [0, 5.0, 0.2], [0.24, 6.6, 0.24], '#e8cfa0'); var g = child(f, [0, 2.6, 0.1], 0, 0.3 * Math.sin(t * 0.6 + k), 0); for (q = 0; q < 4; q++) pen.part(g, 'box', [0, 0.6 + q * 1.25, -1.9 + q * 0.42], [0.12, 1.3, 3.6 - q * 0.86], q % 2 ? '#fffaf0' : COATS[k]); if (k % 2 === 0 && away(pen, p) < 150) person(pen, child(f, [0, 1.9, 1.7], 0, Math.PI, 0), { sit: 'chair', seat: 0.3, scale: 0.8, la: -1.0, ra: -1.0 - 0.3 * Math.sin(t), hat: k ? 'boater' : 'peaked' }); } } }; });
  rig('cable', function (spec) {
    return { radius: 400, draw: function (pen, t) {
      var a = spec.a, b = spec.c, up = [0, 2.4], u = 0.5 - 0.5 * Math.cos(t * 0.12), yaw = Math.atan2(b[0] - a[0], b[2] - a[2]), sx = Math.cos(yaw) * 2.6, sz = -Math.sin(yaw) * 2.6;
      pen.rod(b, [b[0], b[1] - 47, b[2]], 1.4, '#3a4048', null, 'box'); pen.part(fr(b, yaw), 'box', [0, 0.2, 0], [7, 0.8, 1.2], '#c8322a');
      for (var s = -1; s <= 1; s += 2) { var A = [a[0] + s * sx, a[1], a[2] + s * sz], B = [b[0] + s * sx, b[1], b[2] + s * sz]; var last = A; for (var k = 1; k <= 8; k++) { var v = k / 8, q = lerp3(A, B, v); q[1] -= 4 * 9 * v * (1 - v); pen.rod(last, q, 0.2, '#e8ecf0', null, 'box'); last = q; } var w = s > 0 ? u : 1 - u, c = lerp3(A, B, w); c[1] -= 4 * 9 * w * (1 - w); var f = child(fr(c, yaw), [0, 0, 0], 0, 0, 0.06 * Math.sin(t * 1.4 + s)); pen.part(f, 'box', [0, -1.6, 0], [0.3, 3.2, 0.3], '#26282e'); pen.part(f, 'box', [0, -5.4, 0], [4.8, 4.6, 6.4], s > 0 ? '#f6c832' : '#d8322a'); pen.part(f, 'box', [0, -4.6, 0], [5.0, 1.9, 5.2], '#dff2ff', { a: 0.75 }); pen.part(f, 'box', [0, -3.0, 0], [5.4, 0.5, 7.0], '#fffaf0'); pen.part(f, 'box', [0, 0.2, 0], [0.8, 0.8, 1.8], '#26282e'); }
    } };
  });
  rig('crane', function (spec) {
    return { radius: 60, draw: function (pen, t) {
      if (away(pen, spec.p) > 420) return; var c = frac(t / 18), u = c < 0.5 ? smooth((c - 0.18) / 0.2) : 1 - smooth((c - 0.68) / 0.2), z = mix(spec.z0 + 2, spec.z1 - 2, u), down = c < 0.16 ? Math.sin(c / 0.16 * Math.PI) : (c > 0.48 && c < 0.64 ? Math.sin((c - 0.48) / 0.16 * Math.PI) : 0), full = c > 0.08 && c < 0.56, y = spec.p[1] - 3 - down * (spec.p[1] - spec.floor - 6);
      pen.part(fr([spec.p[0], spec.p[1] - 0.6, z]), 'box', [0, 0, 0], [6, 1.6, 4.4], '#d8322a'); for (var s = -1; s <= 1; s += 2) pen.rod([spec.p[0] + s * 0.9, spec.p[1] - 1, z], [spec.p[0] + s * 0.9, y + 1, z], 0.2, '#26282e', null, 'box');
      var f = child(fr([spec.p[0], y, z]), [0, 0, 0], 0, 0.3 * Math.sin(t), 0.05 * Math.sin(t * 2)); pen.part(f, 'box', [0, 0.4, 0], [3, 1.2, 1.6], '#f6c832'); pen.part(f, 'torus', [0, -0.9, 0], [2, 1.6, 2], '#c8ccd2', { rx: Math.PI / 2, m: 'metal' });
      if (full) { pen.part(f, 'sph', [-1.5, -3.6, 0], [4.4, 3.8, 3.8], '#d8a45a'); pen.part(f, 'sph', [1.5, -3.6, 0], [4.4, 3.8, 3.8], '#d8a45a'); for (s = -1; s <= 1; s++) pen.part(f, 'torus', [s * 1.7, -3.6, 0], [3.7, 1.0, 3.7], '#b8843a', { rz: Math.PI / 2 }); }
    } };
  });
  rig('piano', function (spec) {
    var down = [], was = [], ghost = 0;
    return { radius: 60, update: function (dt, t, ctx) {
      var on = [], ps = people(ctx), tune = [0, 2, 4, 7, 9, 7, 4, 2, 4, 5, 7, 11, 9, 7, 5, 4], c = t % 47, i;
      ps.forEach(function (q) { var x = q.pos[0] - spec.p[0], z = Math.abs(q.pos[2] - spec.p[2]), y = q.pos[1] - spec.p[1]; if (z < 4.2 && y > -0.6 && y < 1.6) for (var k = 0; k < spec.n; k++) if (Math.abs(x - k * spec.w) < 1.5) on[k] = 2; });
      if (!on.length && c < 6.4) on[tune[Math.floor(c / 0.4)] + Math.floor(t / 47) % 3 * 3] = 1;                 // (it plays itself when it is left alone)
      for (i = 0; i < spec.n; i++) { down[i] = (down[i] || 0) + ((on[i] ? 1 : 0) - (down[i] || 0)) * Math.min(1, dt * 22); if (on[i] && !was[i]) sound(ctx, 'rr_attic_key' + i, spec.p, 150, on[i] === 2 ? 1 : 0.35); was[i] = on[i]; }
    }, draw: function (pen, t) {
      if (away(pen, spec.p) > 330) return;
      for (var i = 0; i < spec.n; i++) { var d = down[i] || 0, f = child(fr([spec.p[0] + i * spec.w, spec.p[1], spec.p[2] - 3.4]), [0, 0, 0], d * 0.09, 0, 0); pen.part(f, 'box', [0, 0.42, 3.4], [spec.w - 0.16, 0.7, 6.7], d > 0.3 ? '#ffe9a8' : '#fffef6'); if ([2, 6].indexOf(i % 7) < 0 && i < spec.n - 1) pen.part(f, 'box', [spec.w / 2, 1.05, 2.1], [1.05, 0.7, 3.9], '#1e1c22'); }
    } };
  });

  // ---- things on shelves
  rig('globe', function (spec) { return { radius: 50, draw: function (pen, t) { if (away(pen, spec.p) > 480) return; var f = child(fr(spec.p), [0, 0, 0], 0, 0, -0.4); pen.part(child(f, [0, 0, 0], 0, t * 0.17, 0), 'sph', [0, 0, 0], [spec.d, spec.d, spec.d], '#3a8ac8', { dec: 'attic_world', dw: 1 }); pen.part(f, 'torus', [0, 0, 0], [spec.d * 1.16, 9, spec.d * 1.16], GOLD, { rx: Math.PI / 2, m: 'metal' }); pen.part(f, 'cyl', [0, spec.d * 0.56, 0], [1.4, 2.4, 1.4], GOLD, { m: 'metal' }); pen.part(f, 'cyl', [0, -spec.d * 0.56, 0], [1.4, 2.4, 1.4], GOLD, { m: 'metal' }); } }; });
  rig('musicbox', function (spec) {
    var at = -20;
    return { radius: 60, update: function (dt, t, ctx) { if (t - at > 5.4 && near(ctx, spec.p, 46, 30)) { at = t; sound(ctx, 'rr_attic_musicbox', spec.p, 120, 0.9); } }, draw: function (pen, t) {
      if (away(pen, spec.p) > 360) return; var f = child(fr(spec.p), [0, 0, 0], t * 0.5, 0, 0), k;
      pen.part(f, 'cyl', [0, 0, 0], [6.4, spec.w, 6.4], '#d8a83a', { rz: Math.PI / 2, m: 'metal' }); for (k = 0; k < 46; k++) { var a = h1(k) * TAU, x = (h1(k * 3.7) - 0.5) * (spec.w - 2); pen.part(f, 'box', [x, Math.sin(a) * 3.3, Math.cos(a) * 3.3], [0.34, 0.5, 0.5], '#fff2c0', { m: 'metal' }); }
      var g = fr(spec.p); for (k = 0; k < 18; k++) { var pl = Math.sin(t * 7 + k * 2.3) > 0.86 ? 0.16 : 0; pen.part(child(g, [(k - 8.5) * 1.6, 0.4, 5.2], pl, 0, 0), 'box', [0, 0, -0.9 - k * 0.03], [1.3, 0.2, 3.4 - k * 0.07], '#dfe5ea', { m: 'metal' }); }
      function tutu(pen, B) { } var d = child(fr(spec.dancer, t * 1.4), [0, 0.05, 0], 0, 0, 0, 1.35), M = global.Mannequin;
      var b = person(pen, d, { la: -3.0, ra: -3.0, lx: 0.42, rx: 0.42, rl: -0.2, rk: 1.7, bob: 0.2, hat: function (pen, top) { pen.part(top, 'torus', [0, -0.1, 0], [1.3, 1.2, 1.3], GOLD, { m: 'metal' }); } }); for (k = 0; k < 10; k++) { var c = k * TAU / 10; pen.part(child(d, [0, 2.1, 0], 0, c, 0), 'box', [0, 0, 1.2], [1.1, 0.12, 1.5], k % 2 ? '#ffd8e8' : '#ff9ac0', { rx: 0.24 + 0.1 * Math.sin(t * 5 + k) }); }
      pen.part(fr(spec.dancer), 'cyl', [0, 0.02, 0], [6, 0.1, 6], '#fff2f8');
    } };
  });
  rig('snowglobe', function (spec) { var stir = 0; return { radius: 40, update: function (dt, t, ctx) { stir = Rg.approach(stir, near(ctx, spec.p, 24) ? 1 : 0.18, 1.2, dt); }, draw: function (pen, t) { if (away(pen, spec.p) > 260) return; for (var k = 0; k < 34; k++) { var a = k * 2.4 + t * (0.4 + stir * 2.2), r = spec.r * (0.24 + 0.62 * h1(k)), u = frac(h1(k * 5) - t * (0.07 + stir * 0.1)), y = 0.4 + u * spec.r * 1.5, lim = Math.sqrt(Math.max(0.1, spec.r * spec.r - Math.pow(y - spec.r * 0.85, 2))); r = Math.min(r, lim * 0.92); pen.part(fr([spec.p[0] + Math.cos(a) * r, spec.p[1] + y, spec.p[2] + Math.sin(a) * r]), 'box', [0, 0, 0], [0.34, 0.34, 0.34], '#ffffff', { m: 'neon' }); } pen.part(fr(spec.p), 'box', [-1.6, 2.0, 2.3], [0.9, 1.0, 0.2], '#ffe08a', { m: 'neon' }); } }; });
  rig('alarm', function (spec) {
    var rang = -1;
    return { radius: 40, update: function (dt, t, ctx) { var n = Math.floor(t / 58); if (n !== rang) { if (rang >= 0) { for (var k = 0; k < 1; k++) sound(ctx, 'rr_bell', spec.p, 170, 0.6); } rang = n; } }, draw: function (pen, t) {
      if (away(pen, spec.p) > 360) return; var ring = t % 58 < 2.2, sh = ring ? Math.sin(t * 60) * 0.4 : 0, f = fr([spec.p[0] + sh, spec.p[1], spec.p[2]]), s = new Date(t * 1000), m = s.getUTCMinutes() + s.getUTCSeconds() / 60, h = s.getUTCHours() % 12 + m / 60;
      pen.part(child(f, [0, 0, 0.2], 0, 0, -h * TAU / 12), 'box', [0, spec.r * 0.26, 0], [1.2, spec.r * 0.56, 0.3], '#26222a'); pen.part(child(f, [0, 0, 0.5], 0, 0, -m * TAU / 60), 'box', [0, spec.r * 0.38, 0], [0.8, spec.r * 0.8, 0.3], '#26222a'); pen.part(child(f, [0, 0, 0.8], 0, 0, -Math.floor(t % 60) * TAU / 60), 'box', [0, spec.r * 0.36, 0], [0.24, spec.r * 0.94, 0.2], '#d8322a'); pen.part(f, 'cyl', [0, 0, 0.8], [1.4, 0.6, 1.4], GOLD, { rx: Math.PI / 2, m: 'metal' });
      var g = child(f, [0, 12, -4.5], 0, 0, ring ? Math.sin(t * 50) * 0.5 : 0); pen.part(g, 'box', [0, 1.6, 0], [0.5, 3.4, 0.5], '#c8ccd2', { m: 'metal' }); pen.part(g, 'sph', [0, 3.6, 0], [2.0, 2.0, 2.0], GOLD, { m: 'metal' });
    } };
  });
  rig('clock', function (spec) {
    var tick = 0;
    return { radius: 120, update: function (dt, t, ctx) { var n = Math.floor(t); if (n !== tick) { tick = n; sound(ctx, 'rr_attic_tock', [spec.p[0], 30, spec.p[2]], 80, 0.7); } }, draw: function (pen, t) {
      var f = fr(spec.p, Math.PI / 2), s = new Date(t * 1000), m = s.getUTCMinutes() + s.getUTCSeconds() / 60, h = s.getUTCHours() % 12 + m / 60;
      pen.part(child(f, [0, 0, 0.3], 0, 0, -h * TAU / 12), 'box', [0, spec.r * 0.27, 0], [1.5, spec.r * 0.62, 0.4], '#1e1a22'); pen.part(child(f, [0, 0, 0.7], 0, 0, -m * TAU / 60), 'box', [0, spec.r * 0.4, 0], [1.0, spec.r * 0.94, 0.4], '#1e1a22'); pen.part(f, 'cyl', [0, 0, 0.9], [2.0, 0.7, 2.0], GOLD, { rx: Math.PI / 2, m: 'metal' });
      var g = child(fr(spec.pivot, Math.PI / 2), [0, 0, 0], 0, 0, 0.11 * Math.sin(t * Math.PI)); pen.part(g, 'box', [0, -spec.len / 2, 0], [0.8, spec.len, 0.5], GOLD, { m: 'metal' }); pen.part(g, 'cyl', [0, -spec.len, 0.3], [11, 1.6, 11], GOLD, { rx: Math.PI / 2, m: 'metal' }); pen.part(g, 'cyl', [0, -spec.len, 1.2], [7.4, 0.5, 7.4], '#fff0b0', { rx: Math.PI / 2, m: 'metal' });
      var w = fr(spec.pivot, Math.PI / 2), u = 0.5 + 0.4 * Math.sin(t * 0.02); for (var q = -1; q <= 1; q += 2) { pen.part(w, 'box', [q * 7, -20 * (q > 0 ? u : 1 - u) - 6, 2], [0.3, 40 * (q > 0 ? u : 1 - u) + 12, 0.3], GOLD, { m: 'metal' }); pen.part(w, 'cyl', [q * 7, -40 * (q > 0 ? u : 1 - u) - 16, 2], [3.6, 10, 3.6], GOLD, { m: 'metal' }); }
    } };
  });
  rig('record', function (spec) {
    var at = -20;
    return { radius: 60, update: function (dt, t, ctx) { if (t - at > 3.0 && near(ctx, spec.p, 60, 50)) { at = t; sound(ctx, 'rr_attic_wireless', spec.p, 130, 0.9); } }, draw: function (pen, t) {
      if (away(pen, spec.p) > 420) return; pen.part(fr(spec.p, -t * 2.2), 'cyl', [0, 0.2, 0], [spec.r * 2, 0.4, spec.r * 2], '#17171c'); pen.part(child(fr(spec.p, -t * 2.2), [0, 0.42, 0], -Math.PI / 2, 0, 0), 'box', [0, 0, 0], [spec.r * 1.98, spec.r * 1.98, 0.06], '#17171c', { dec: 'attic_record', a: -1 });
      var h = spec.horn, g = child(fr(h, -0.7), [0, 0, 0], -0.5, 0, 0), b = 1 + 0.025 * Math.sin(t * 9); pen.part(g, 'cyl', [0, 5, 0], [2, 10, 2], '#c8ccd2', { m: 'metal' }); for (var k = 0; k < 6; k++) { var w = (3 + k * k * 0.62) * b; pen.part(child(g, [0, 10.5 + k * 1.7, 1.2 + k * 1.9], 0.86, 0, 0), 'cyl', [0, 0, 0], [w, 2.4, w], k % 2 ? '#e8b83a' : '#d8a42e', { m: 'metal' }); }
      pen.rod([h[0] - 1, h[1] + 1.4, h[2]], [spec.p[0] + 6.6 + Math.sin(t * 0.1) * 0.8, spec.p[1] + 1.0, spec.p[2] + 3], 0.6, '#c8ccd2', { m: 'metal' }, 'box');
      for (k = 0; k < 4; k++) { var u = frac(t * 0.24 + k / 4), q = fr([h[0] - 4 - u * 14, h[1] + 17 + u * 12 + Math.sin(u * 9 + k) * 1.4, h[2] + 7 + u * 5], 0.4); pen.part(q, 'box', [0, 0, 0], [0.4, 3.0, 0.3], COATS[k], { a: 1 - u }); pen.part(q, 'sph', [-0.7, -1.5, 0], [1.6, 1.2, 0.5], COATS[k], { a: 1 - u }); }
    } };
  });
  rig('wireless', function (spec) { var at = -20; return { radius: 60, update: function (dt, t, ctx) { if (t - at > 6 && near(ctx, spec.p, 50, 50)) { at = t; sound(ctx, 'rr_attic_wireless', spec.p, 110, 0.8); } }, draw: function (pen, t) { if (away(pen, spec.p) > 420) return; var x = spec.w * Math.sin(t * 0.23) * (0.8 + 0.2 * Math.sin(t * 1.7)); pen.part(fr([spec.p[0] + x, spec.p[1], spec.p[2]]), 'box', [0, 0, 0], [0.5, 15, 0.3], '#d8281e', { m: 'neon' }); pen.part(fr(spec.p), 'box', [0, 0, -1.0], [27, 18, 0.2], '#ffd88a', { a: 0.1 + 0.03 * Math.sin(t * 7), m: 'neon' }); } }; });
  rig('sewing', function (spec) { var at = 0; return { radius: 50, update: function (dt, t, ctx) { if (t % 14 < 6 && t - at > 0.74) { at = t; sound(ctx, 'rr_attic_stitch', spec.p, 120, 0.7); } }, draw: function (pen, t) { if (away(pen, spec.p) > 420) return; var go = t % 14 < 6, y = go ? Math.abs(Math.sin(t * 16)) * 4 : 4, f = fr(spec.p); pen.part(f, 'cyl', [0, -4 + y, 0], [1.0, 9, 1.0], '#d8dce2', { m: 'metal' }); pen.part(f, 'cyl', [0, -9.0 + y * 0.9, 0], [0.4, 4.4, 0.4], '#eef2f6', { m: 'metal' }); pen.part(f, 'box', [0, -6.4, 0], [2.6, 0.6, 3.0], '#c8ccd2', { m: 'metal' }); pen.rod([spec.p[0] + 19, spec.p[1] + 18, spec.p[2]], [spec.p[0] + 1, spec.p[1] + 12, spec.p[2] - 5.2], 0.14, '#3a9ad8', null, 'box'); pen.rod([spec.p[0] + 1, spec.p[1] + 12, spec.p[2] - 5.2], [spec.p[0], spec.p[1] - 7 + y, spec.p[2] - 0.6], 0.14, '#3a9ad8', null, 'box'); var w = child(fr([spec.p[0] + 43.4, spec.p[1] + 7, spec.p[2]]), [0, 0, 0], go ? t * 15 : 0, 0, 0); for (var k = 0; k < 4; k++) pen.part(w, 'box', [0.4, 0, 0], [0.6, 13, 1.1], '#aab0b8', { rx: k * Math.PI / 4, m: 'metal' }); pen.part(w, 'cyl', [1.6, 5, 0], [1.2, 3, 1.2], '#d8322a', { rz: Math.PI / 2 }); } }; });
  rig('dominoes', function (spec) {
    var hit = 0;
    return { radius: 80, update: function (dt, t, ctx) { var c = t % 21, n = c > 3 && c < 6 ? Math.floor((c - 3) / 3 * spec.n) : -1; if (n !== hit) { hit = n; if (n >= 0) sound(ctx, 'rr_attic_clack', lerp3(spec.a, spec.c, n / spec.n), 130, 0.6); } }, draw: function (pen, t) {
      if (away(pen, spec.p) > 330) return; var c = t % 21, L = (spec.c[2] - spec.a[2]) / spec.n;
      for (var k = 0; k < spec.n; k++) { var fell = clamp((c - 3 - k * 3 / spec.n) / 0.32, 0, 1), rose = clamp((c - 11 - (spec.n - 1 - k) * 0.42) / 0.5, 0, 1), a = (fell * fell * (1 - smooth(rose))) * 1.22, p = [spec.a[0], spec.a[1], spec.a[2] + (k + 0.5) * L], f = child(fr(p), [0, 0, 0.8], a, 0, 0); pen.part(f, 'box', [0, 5.0, -0.8], [5.4, 10, 1.6], k % 2 ? '#26242a' : '#302e36'); pen.part(f, 'box', [0, 5.0, -1.64], [4.6, 0.3, 0.1], '#f6f2e8'); for (var q = 0; q < 1 + (k * 5) % 6; q++) pen.part(f, 'box', [(q % 2 ? 1.3 : -1.3), 7.6 - Math.floor(q / 2) * 1.0, -1.64], [0.8, 0.8, 0.1], '#f6f2e8'); for (q = 0; q < 1 + (k * 3) % 6; q++) pen.part(f, 'box', [(q % 2 ? 1.3 : -1.3), 3.4 - Math.floor(q / 2) * 1.0, -1.64], [0.8, 0.8, 0.1], '#f6f2e8'); }
    } };
  });
  rig('dolls', function (spec) {
    // their heads come round to look at you -- but only while you are not looking at them
    var turn = (spec.heads || []).map(function (h) { return h[1]; });
    return { radius: 140, update: function (dt, t, ctx) {
      var v = viewer(ctx); if (!v || !v.eye) return;
      (spec.heads || []).forEach(function (h, i) {
        var d = [h[0][0] - v.eye[0], h[0][1] + 6 - v.eye[1], h[0][2] - v.eye[2]], l = Math.hypot(d[0], d[1], d[2]) || 1, dir = v.dir || [0, 0, 1], seen = (d[0] * dir[0] + d[1] * dir[1] + d[2] * dir[2]) / l;
        if (l > 260 || seen > 0.5) return; var want = Math.atan2(-d[0], -d[2]); turn[i] = Rg.approachAngle(turn[i], want, 1.1, dt);
      });
    }, draw: function (pen, t) {
      if (away(pen, spec.p) > 480) return;
      (spec.heads || []).forEach(function (h, i) {
        var f = fr(h[0], turn[i]), q; pen.part(f, 'box', [0, 0.8, 0], [5, 2.4, 5], h[2] === 'doll' ? '#f2d2b0' : (h[2] === 'bear' ? '#c88a4a' : '#d8d0c8'));
        if (h[2] === 'doll') {
          pen.part(f, 'rbox', [0, 9.4, 0], [15, 15.4, 13.4], '#f2d2b0'); pen.part(f, 'rbox', [0, 13.6, -0.8], [16.6, 9.4, 14.4], '#d8642a'); pen.part(f, 'box', [0, 15.6, 6.0], [13.4, 3.4, 2.2], '#d8642a');
          for (q = -1; q <= 1; q += 2) { pen.part(f, 'cyl', [q * 3.4, 10.2, 6.8], [2.8, 0.5, 2.8], '#1e1c24', { rx: Math.PI / 2 }); pen.part(f, 'box', [q * 3.4, 10.2, 7.1], [1.6, 0.24, 0.2], '#f6f2ea', { rz: 0.7 }); pen.part(f, 'box', [q * 3.4, 10.2, 7.12], [1.6, 0.24, 0.2], '#f6f2ea', { rz: -0.7 }); pen.part(f, 'cyl', [q * 5.0, 6.6, 6.7], [2.6, 0.3, 2.6], '#f0909a', { rx: Math.PI / 2 }); for (var k = 0; k < 4; k++) pen.part(f, 'box', [q * (9.0 + (k % 2) * 0.5), 9 - k * 3.2, -1], [3.0, 3.3, 3.0], k % 2 ? '#c85a24' : '#d8642a', { rz: q * 0.3 }); pen.part(f, 'box', [q * 9.2, -4.8, -1], [3.8, 1.6, 3.8], '#3a7ad0'); }
          pen.part(f, 'box', [0, 6.0, 6.76], [4.0, 0.4, 0.2], '#a8322a'); for (q = -2; q <= 2; q++) pen.part(f, 'box', [q * 0.9, 6.0, 6.8], [0.2, 1.1, 0.2], '#a8322a'); pen.part(f, 'box', [4.4, 17.4, 4.4], [5, 2.6, 2], '#3a7ad0', { rz: 0.3 });
        } else {
          var bear = h[2] === 'bear', c = bear ? '#c88a4a' : '#d8d0c8', was = pen.blocks; pen.blocks = true;
          pen.part(f, 'box', [0, 8.0, 0], bear ? [15, 13.4, 13] : [11.6, 12.6, 11.4], c); pen.part(f, 'box', [0, 5.6, bear ? 7.6 : 6.6], bear ? [7.4, 5.6, 4.2] : [6.0, 5.0, 3.4], bear ? '#e8c08a' : '#f0eae4'); pen.part(f, 'box', [0, 7.4, bear ? 9.8 : 8.4], [2.6, 1.8, 0.8], bear ? '#2a1e18' : '#e8a0a8');
          for (q = -1; q <= 1; q += 2) { pen.part(f, 'box', [q * 3.6, 10.0, bear ? 6.6 : 5.8], [2.0, 2.0, 0.6], '#1a1614'); pen.part(f, 'box', [q * 3.6 + 0.4, 10.5, bear ? 6.95 : 6.15], [0.6, 0.6, 0.2], '#ffffff'); if (bear) { pen.part(f, 'box', [q * 6.6, 15.6, -0.6], [5.0, 5.0, 3.0], c); pen.part(f, 'box', [q * 6.6, 15.6, 1.0], [3.0, 3.0, 0.4], '#e8c08a'); } else { var e = child(f, [q * 3.2, 14, -1], -0.12, 0, q * -0.14 - (q > 0 ? 0.1 * Math.sin(t * 0.8) : 0)); pen.part(e, 'box', [0, 6.6, 0], [3.8, 13.6, 2.0], c); pen.part(e, 'box', [0, 6.6, 1.06], [2.2, 11.0, 0.2], '#f0b8c0'); if (q > 0) pen.part(child(e, [0, 13, 0], 1.3, 0, 0), 'box', [0, 2.4, 0], [3.6, 5.0, 1.8], c); } }
          if (bear) { pen.part(f, 'box', [-5.4, 12.4, 6.4], [3.4, 3.4, 0.4], '#5a8ac0'); for (q = 0; q < 4; q++) pen.part(f, 'box', [-6.6 + q * 0.8, 14.2, 6.6], [0.2, 0.7, 0.2], '#fffaf0'); }
          pen.blocks = was;
        }
      });
    } };
  });

  // ---- under the board
  rig('motor', function (spec) {
    function gear(pen, p, r, a, c, n) { var f = fr(p, a); pen.part(f, 'cyl', [0, 0, 0], [r * 1.84, 1.5, r * 1.84], c, { m: 'metal' }); for (var k = 0; k < n; k++) pen.part(child(f, [0, 0, 0], 0, k * TAU / n, 0), 'box', [0, 0, r * 0.98], [r * 2.4 / n, 1.5, r * 0.24], c, { m: 'metal' }); for (k = 0; k < 4; k++) pen.part(child(f, [0, 0.8, 0], 0, k * TAU / 4, 0), 'cyl', [0, 0, r * 0.52], [r * 0.36, 0.2, r * 0.36], '#2a2826'); pen.part(f, 'cyl', [0, 0.4, 0], [r * 0.4, 2.2, r * 0.4], '#5a4a2a'); }
    return { radius: 60, draw: function (pen, t) { if (away(pen, spec.p) > 190) return; var p = spec.p, a = t * 0.5; gear(pen, [p[0], p[1] + 0.6, p[2]], 9, a, '#d8a83a', 18); gear(pen, [p[0] + 13.6, p[1] + 0.6, p[2]], 4.6, -a * 9 / 4.6 + 0.17, '#c87a3a', 9); gear(pen, [p[0] - 9.6, p[1] + 0.6, p[2] + 9.6], 4.6, -a * 9 / 4.6, '#b8c0c8', 9); gear(pen, [p[0], p[1] - 1.7, p[2] - 0.0], 6, a, '#8a929a', 12); for (var k = 0; k < 2; k++) if (h1(Math.floor(t * 9) + k) > 0.6) pen.part(fr([p[0] + (k ? 13 : -9), p[1] + 1.6, p[2] + (k ? 2 : 8)]), 'box', [0, 0, 0], [0.7, 0.7, 0.7], '#fff2a8', { m: 'neon', ry: t * 9 }); } };
  });
  rig('sparks', function (spec) {
    var at = 0;
    return { radius: 50, update: function (dt, t, ctx) { if (h1(Math.floor(t * 1.4)) > 0.62 && t - at > 0.6) { at = t; sound(ctx, 'rr_attic_zap', spec.p, 80, 0.5); } }, draw: function (pen, t) {
      if (away(pen, spec.p) > 220) return; var b = spec.balls, n = Math.floor(t * 18);
      for (var k = 0; k + 1 < b.length; k++) { if (h1(Math.floor(t * 1.4) + k) < 0.45) continue; for (var s = 0; s < 2; s++) { var last = b[k]; for (var j = 1; j <= 7; j++) { var u = j / 7, p = lerp3(b[k], b[k + 1], u); if (j < 7) { p[1] += (h1(n * 7 + j + s * 31) - 0.5) * 2.6 + 1.2 * Math.sin(u * Math.PI); p[2] += (h1(n * 5 + j * 3 + s * 17) - 0.5) * 2.6; } pen.rod(last, p, s ? 0.2 : 0.42, s ? '#ffffff' : '#8ad0ff', { m: 'neon' }, 'box'); last = p; } } }
      b.forEach(function (p) { pen.part(fr(p), 'sph', [0, 0, 0], [6, 6, 6], '#8ac8ff', { a: 0.16 + 0.1 * h1(n), m: 'neon' }); });
    } };
  });

  // ---- in the aisles
  rig('yarn', function (spec) { return { radius: 700, draw: function (pen, t) { (spec.balls || []).forEach(function (p, i) { if (away(pen, p) > 300) return; var f = fr(p); for (var k = 0; k < 14; k++) { var a = k * TAU / 14; pen.part(child(f, [Math.sin(a) * 6.4, 2.2, Math.cos(a) * 6.4], 0, a, 0), 'box', [0, 0, 0], [3.0, 4.4, 0.8], k % 2 ? '#c8964a' : '#a87632'); } pen.part(f, 'cyl', [0, 0.4, 0], [12, 0.6, 12], '#a87632'); [[-2.6, 3.8, 1.4, '#3a9ad8'], [2.8, 3.6, -1.8, '#f6c832'], [0.4, 3.6, 3.0, '#3aa655']].forEach(function (b, j) { pen.part(f, 'sph', [b[0], b[1], b[2]], [5.4, 5.4, 5.4], b[3]); pen.part(f, 'torus', [b[0], b[1], b[2]], [5.5, 1.4, 5.5], '#ffffff', { rx: j + 0.6, rz: j * 0.8, a: 0.4 }); }); pen.part(f, 'box', [0, 6, 0], [0.4, 15, 0.4], '#d8dce2', { rz: 0.6, m: 'metal' }); pen.part(f, 'box', [0, 6, 0], [0.4, 15, 0.4], '#d8dce2', { rz: -0.5, rx: 0.3, m: 'metal' }); }); } }; });
  rig('toys', function (spec) {
    function walkTo(row, t, v) { var L = flat(row[0], row[1]), u = frac(t * v / (2 * L)) * 2, back = u > 1; return { p: lerp3(row[0], row[1], back ? 2 - u : u), yaw: Math.atan2(row[1][0] - row[0][0], row[1][2] - row[0][2]) + (back ? Math.PI : 0) }; }
    return { radius: 700, draw: function (pen, t) {
      var w = walkTo(spec.robot, t, 7), f;
      if (away(pen, w.p) < 330) { f = child(fr(w.p, w.yaw), [0, 0, 0], 0, 0, 0.09 * Math.sin(t * 6)); pen.part(f, 'box', [0, 9.4, 0], [8.4, 9.0, 6.0], '#5ab8c8', { m: 'metal' }); pen.part(f, 'box', [0, 10.2, 3.1], [6.0, 4.6, 0.4], '#f6ecd2'); for (var k = 0; k < 3; k++) pen.part(f, 'cyl', [-1.8 + k * 1.8, 10.6, 3.4], [1.3, 0.3, 1.3], BULBS[k], { rx: Math.PI / 2, m: Math.floor(t * 3) % 3 === k ? 'neon' : 'plastic' }); pen.part(f, 'box', [0, 16.8, 0], [6.0, 5.0, 5.0], '#d8322a', { m: 'metal' }); for (var s = -1; s <= 1; s += 2) { pen.part(f, 'box', [s * 1.4, 17.2, 2.6], [1.5, 1.5, 0.3], '#fff2a8', { m: 'neon' }); pen.part(child(f, [s * 5.2, 12.6, 0], Math.sin(t * 3 + s) * 0.6, 0, 0), 'box', [0, -3.4, 0], [1.9, 7.4, 1.9], '#8a929a', { m: 'metal' }); pen.part(child(f, [s * 2.2, 5.0, 0], Math.sin(t * 3 + s * 1.57) * 0.4, 0, 0), 'box', [0, -2.4, 0.6], [3.0, 5.2, 4.2], '#26282e', { m: 'metal' }); } pen.part(f, 'box', [0, 15.4, 2.6], [3.0, 0.5, 0.3], '#26282e'); pen.part(f, 'cyl', [0, 20.4, 0], [0.5, 2.4, 0.5], '#c8ccd2', { m: 'metal' }); pen.part(f, 'sph', [0, 21.8, 0], [1.4, 1.4, 1.4], '#f6c832', { m: 'neon' }); var key = child(f, [0, 10, -3.4], 0, 0, t * 2.4); pen.part(key, 'box', [0, 0, -1], [0.7, 0.7, 2], GOLD, { m: 'metal' }); pen.part(key, 'box', [0, 0, -2.2], [5, 2.2, 0.5], GOLD, { m: 'metal' }); }
      w = walkTo(spec.duck, t, 5.4); if (away(pen, w.p) < 330) { f = child(fr(w.p, w.yaw), [0, 0.5, 0], 0, 0, 0.16 * Math.sin(t * 7)); var was = pen.blocks; pen.blocks = true; bird(pen, f, '#f6cc2a', '#f08a2a', 1.5, 2.4); pen.blocks = was; for (s = -1; s <= 1; s += 2) pen.part(f, 'box', [s * 1.6, -0.1, 0.6 + Math.sin(t * 7 + s) * 0.8], [2.0, 0.5, 3.4], '#f08a2a'); var kk = child(f, [0, 3.4, -5.6], 0, 0, t * 3); pen.part(kk, 'box', [0, 0, -1], [0.5, 0.5, 2], GOLD, { m: 'metal' }); pen.part(kk, 'box', [0, 0, -2], [4, 1.7, 0.4], GOLD, { m: 'metal' }); }
      var c = t % 26, p = spec.top; if (away(pen, p) < 330) { var fall = clamp((c - 19) / 2.4, 0, 1), sp = t * (c < 19 ? 14 : 14 * (1 - fall)), tilt = c < 19 ? 0.07 + 0.05 * Math.sin(t * 2) : mix(0.1, 1.2, smooth(fall)), a = t * 0.9; f = child(fr([p[0] + Math.cos(a) * 5, p[1] + 0.2, p[2] + Math.sin(a) * 5]), [0, 0, 0], Math.cos(t * 2.3) * tilt, 0, Math.sin(t * 2.3) * tilt); f = child(f, [0, 0, 0], 0, sp, 0); pen.part(f, 'cone', [0, 2.6, 0], [8, 5.2, 8], '#d8322a', { rx: Math.PI }); pen.part(f, 'cyl', [0, 5.7, 0], [9, 1.2, 9], '#f6c832'); pen.part(f, 'cyl', [0, 6.8, 0], [7, 1.1, 7], '#2f7ad0'); pen.part(f, 'cyl', [0, 9, 0], [1, 4, 1], '#e8ecf0', { m: 'metal' }); for (k = 0; k < 4; k++) pen.part(child(f, [0, 5.7, 0], 0, k * TAU / 4, 0), 'box', [0, 0, 4.4], [2, 1.3, 0.6], '#fffaf0'); }
      p = spec.yoyo; if (away(pen, p) < 330) { var y = 44 - 36 * Math.abs(Math.sin(t * 0.8)); pen.rod([p[0], 44.6, p[2]], [p[0], y, p[2]], 0.18, '#fffaf0', null, 'box'); f = child(fr([p[0], y, p[2]]), [0, 0, 0], t * 9, 0, 0); for (s = -1; s <= 1; s += 2) pen.part(f, 'cyl', [s * 1.4, 0, 0], [8, 1.8, 8], s > 0 ? '#3aa655' : '#d8322a', { rz: Math.PI / 2 }); pen.part(f, 'box', [2.4, 2, 0], [0.3, 2.4, 1.2], '#fffaf0'); pen.part(f, 'box', [-2.4, 2, 0], [0.3, 2.4, 1.2], '#fffaf0'); }
    } };
  });

  rig('plane', function (spec) {
    // a balsa aeroplane on a thread from the lamp's flex, round and round over everybody, a mouse at the stick
    return { radius: 300, draw: function (pen, t) {
      var a = t * 0.17, r = spec.r, p = [spec.p[0] - 60 + Math.cos(a) * r, spec.p[1] + 7 * Math.sin(t * 0.37), spec.p[2] + Math.sin(a) * r * 0.9], yaw = Math.atan2(-Math.sin(a) * r, Math.cos(a) * r * 0.9);
      pen.rod([spec.p[0] - 60, 232, spec.p[2]], [p[0], p[1] + 5, p[2]], 0.2, '#e8ecf0', { a: 0.55 }, 'box');
      var f = child(fr(p, yaw), [0, 0, 0], 0.05 * Math.sin(t * 0.9), 0, 0.3 + 0.05 * Math.sin(t * 0.7)), c = '#f2dcb0', red = '#d8402e';
      pen.part(f, 'box', [0, 0, 1], [3.4, 3.8, 20], c); pen.part(f, 'box', [0, 0.3, 11.6], [3.0, 3.0, 2.4], red); pen.part(f, 'box', [0, 0.6, -10.6], [2.0, 2.4, 6], c);
      pen.part(f, 'box', [0, 2.4, 4.0], [34, 0.5, 6], c); pen.part(f, 'box', [0, 7.6, 4.6], [30, 0.5, 5.4], red); for (var s = -1; s <= 1; s += 2) { pen.part(f, 'box', [s * 10.5, 5.0, 4.4], [0.4, 5.2, 0.4], '#c8a068'); pen.part(f, 'box', [s * 3.0, 5.0, 4.4], [0.4, 5.2, 0.4], '#c8a068'); pen.part(f, 'cyl', [s * 2.6, -3.4, 6.4], [3.2, 0.8, 3.2], '#26242a', { rz: Math.PI / 2 }); pen.part(f, 'box', [s * 2.0, -2.0, 6.4], [0.3, 2.6, 0.5], '#c8a068'); pen.part(f, 'cyl', [s * 11, 7.9, 4.6], [3.6, 0.1, 3.6], '#fbf6ee'); }
      pen.part(f, 'box', [0, 1.0, -12.4], [12, 0.4, 3.6], red); pen.part(f, 'box', [0, 3.6, -12.8], [0.4, 5.2, 3.4], red);
      pen.part(child(f, [0, 0.3, 13.2], 0, 0, t * 21), 'box', [0, 0, 0], [11, 1.1, 0.3], '#c8a068'); pen.part(f, 'sph', [0, 0.3, 13.5], [1.4, 1.4, 1.4], GOLD, { m: 'metal' });
      mouse(pen, child(f, [0, 1.3, -1.6]), t, 0, 1.0); pen.part(f, 'box', [0, 4.9, -0.5], [1.7, 0.5, 0.7], '#5a3a22');
      for (var k = 0; k < 6; k++) { var g = child(f, [0, 0.6, -14 - k * 2.6], 0, 0.3 * Math.sin(t * 4 - k), 0); pen.part(g, 'box', [0, 0, 0], [0.16, 0.16, 2.7], '#fffaf0'); if (k % 2) pen.part(g, 'box', [0, 0, 0], [2.2, 1.0, 0.5], COATS[k]); }
    } };
  });

  // ==== arrival and picture ====
  /* A short arrival for now: the attic in the dark, a switch, the layout's
     lamps coming on one by one -- and two green eyes. */
  var Intro = global.AreaIntro;
  if (Intro) {
    var K = Intro.kit;
    Intro.register('rr_attic', {
      name: 'The Attic Layout',
      tagline: 'Shake the treats tin. Point the red dot. Mind the cat.',
      accent: '#ffb84a',
      cues: [[0.5, 'rr_attic_clack', 0.8], [1.6, 'rr_attic_toot', 0.6], [3.2, 'rr_attic_miaow', 0.8], [4.4, 'slam', 0.25]],
      shakes: [[4.4, 3, 0.2]], tagY: 470, tagAt: 4.9,
      setup: function (r) { var d = { towns: [] }; for (var i = 0; i < 40; i++) d.towns.push({ x: 40 + i * 39, y: 620 + K.between(r, -30, 40), h: K.between(r, 30, 90), at: 0.8 + r() * 2 }); return d; },
      draw: function (ctx, t, d) {
        ctx.fillStyle = '#140e14'; ctx.fillRect(0, 0, K.VW, K.VH);
        for (var b = 0; b < 9; b++) { ctx.fillStyle = b % 2 ? '#2a1c16' : '#241812'; ctx.beginPath(); ctx.moveTo(800, -260); ctx.lineTo(b * 200 - 40, 900); ctx.lineTo(b * 200 + 130, 900); ctx.fill(); }
        ctx.fillStyle = '#2c5a34'; ctx.fillRect(0, 660, K.VW, 240); ctx.fillStyle = '#5a4230'; ctx.fillRect(0, 760, K.VW, 16);
        d.towns.forEach(function (w, i) { var on = K.sputter(t, w.at, i); ctx.fillStyle = i % 3 ? '#4a3a4a' : '#5a3a34'; ctx.fillRect(w.x, w.y - w.h, 30, w.h + 44); ctx.fillStyle = K.rgba('#ffd88a', 0.12 + 0.88 * on); ctx.fillRect(w.x + 9, w.y - w.h + 10, 11, 12); if (on) K.additive(ctx, function () { K.dot(ctx, '#ffd88a', w.x + 14, w.y - w.h + 16, 34, 0.3); }); });
        var e = K.seg(t, 3.0, 3.4), blink = t > 3.9 && t < 4.05 ? 0.08 : 1;
        if (e > 0) K.additive(ctx, function () { [700, 900].forEach(function (x) { K.dot(ctx, '#9aff5a', x, 330, 120, 0.4 * e); }); });
        [700, 900].forEach(function (x) { ctx.fillStyle = K.rgba('#b8ff7a', e); ctx.beginPath(); ctx.ellipse(x, 330, 44, 34 * blink, 0, 0, TAU); ctx.fill(); ctx.fillStyle = K.rgba('#101408', e); ctx.beginPath(); ctx.ellipse(x, 330, 9, 30 * blink, 0, 0, TAU); ctx.fill(); });
      },
      title: function (ctx, t, d, run) {
        var name = (run.info.name || 'The Attic Layout').toUpperCase(), k = K.seg(t, 4.1, 4.5); if (k <= 0) return;
        var size = K.fitSize(ctx, name, 'bold #px ' + K.HEAVY, 96, 1160, 0.06); ctx.save(); ctx.translate(800, 190); ctx.scale(K.outBack(k), K.outBack(k));
        ctx.font = 'bold ' + size + 'px ' + K.HEAVY; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.lineWidth = 18; ctx.strokeStyle = '#2f6e4c'; ctx.strokeText(name, 0, 0); ctx.fillStyle = '#ffe6a8'; ctx.fillText(name, 0, 0); ctx.restore();
      }
    });
  }
  /* And a plain picture for the world page: a hill, a line, a cat on it. */
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    Thumbs.registerWorld('rr_attic', {
      sky: { top: '#7a5638', horizon: '#3e2e28', sun: [0.4, 0.8, 0.45], clouds: 0, tint: '#ffd8a0' }, camera: [[0, 13, 40], [0, 6, -10], 58],
      build: function (parts, k) {
        k.box([0, -0.3, 0], [220, 0.6, 200], '#62b545', { st: 1 }); k.box([0, 0.16, 6], [160, 0.3, 5.6], '#a89c88');
        for (var s = -1; s <= 1; s += 2) k.box([0, 0.4, 6 + s * 1.6], [160, 0.24, 0.4], '#c4ccd2', { m: 'metal' });
        for (var q = 0; q < 40; q++) k.box([-78 + q * 4, 0.3, 6], [1, 0.16, 4.8], '#6a4a30');
        for (var h = 0; h < 5; h++) k.box([-30, 3 + h * 5, -34], [44 - h * 9, 6, 34 - h * 7], h > 3 ? '#fbfaf6' : '#8a9a78', { st: 1 });
        k.box([6, 5, 4], [22, 10, 15], '#e8963e'); k.box([2, 10, 4], [14, 3, 10], '#d67c26'); k.box([-6, 7, 11], [9, 7.6, 7], '#e8963e'); k.box([-9, 12, 11], [3, 3, 1.4], '#d67c26'); k.box([-3, 12, 11], [3, 3, 1.4], '#d67c26'); k.box([-6, 5, 15], [5, 3, 2.4], '#fbe8c8');
        k.box([34, 9, -30], [16, 18, 14], '#d8402e'); k.box([34, 19, -30], [18, 2, 16], '#fbf6ee');
        k.player(-20, 12, 1.2, { anim: 'idle', time: 0.3 }); k.player(24, 13, -1.4, { anim: 'idle', time: 0.7 });
      }
    });
  }
})(window);
