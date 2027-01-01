/* Penguin Station Zero (Prop Panic) -- everything that moves, sounds or is
   painted there, and the client half of its twist
   (app/game/maps/events/prop_panic/penguins.py builds the place,
   app/game/worlds/area_rules/prop_panic/penguins.py runs the penguins).

   Every animal is boxes, and every penguin on the map -- the real ones, the
   ones that ride the lift, the board of directors -- is drawn by one
   function, ``bird``, with a hat or a scarf to tell them apart. */
(function (global) {
  'use strict';
  var NAME = 'Penguin Station Zero', ACCENT = '#ff8a1e', TAU = Math.PI * 2;
  var WARM = '#ffdf9a', INK = '#262c44', INK2 = '#3a4264', WHITE = '#f8f8f4', BEAK = '#ff9a1e', SNOW = '#fff9f6', GLOW = '#6af4ff';
  var RED = '#e8322a', ORANGE = '#ff8a1e', YELLOW = '#ffc81e', LIME = '#9ade2a', TEAL = '#14b8b0', BLUE = '#2a78f0',
      VIOLET = '#8a4ae8', PINK = '#ff6aa8', DARK = '#2c3142', STEEL = '#a4b0c0', CHROME = '#dfe6ee', WOOD = '#8a5a34', GOLD = '#f0b832';

  // =============================================================== decals
  var T = global.Textures;
  if (T && T.registerPainter) {
    var paint = T.registerPainter;
    var box = function (c, col, x, y, w, h) { c.fillStyle = col; c.fillRect(x, y, w, h); };
    var words = function (c, text, x, y, size, col, align) {
      c.fillStyle = col; c.font = 'bold ' + size + 'px Verdana, sans-serif';
      c.textAlign = align || 'center'; c.textBaseline = 'middle'; c.fillText(text, x, y);
    };
    /* A penguin in flat blocks, ``s`` high, its feet at (x, y); ``o``: look
       (-1..1: which way the eyes go), wing (0..1 raised), back. */
    var flatBird = function (c, x, y, s, o) {
      o = o || {};
      var u = s / 20, b = o.body || INK;
      box(c, BEAK, x - 5 * u, y - 1.4 * u, 4 * u, 1.4 * u); box(c, BEAK, x + 1 * u, y - 1.4 * u, 4 * u, 1.4 * u);
      box(c, b, x - 5.4 * u, y - 13 * u, 10.8 * u, 11.8 * u);
      if (!o.back) box(c, '#fbfbf6', x - 3.6 * u, y - 12 * u, 7.2 * u, 10.6 * u);
      box(c, b, x - 4.4 * u, y - 20 * u, 8.8 * u, 7.4 * u);
      if (!o.back) {
        box(c, '#fbfbf6', x - 3.4 * u, y - 18.4 * u, 3 * u, 3.6 * u); box(c, '#fbfbf6', x + 0.4 * u, y - 18.4 * u, 3 * u, 3.6 * u);
        var k = (o.look || 0) * 0.8 * u;
        box(c, '#14161e', x - 2.4 * u + k, y - 17.4 * u, 1.3 * u, 1.6 * u); box(c, '#14161e', x + 1.2 * u + k, y - 17.4 * u, 1.3 * u, 1.6 * u);
        box(c, BEAK, x - 1.5 * u, y - 15.4 * u, 3 * u, 1.8 * u);
      }
      var up = (o.wing || 0) * 6 * u;
      box(c, b, x - 7.2 * u, y - 12.4 * u - up, 2 * u, 7.4 * u); box(c, b, x + 5.2 * u, y - 12.4 * u - up, 2 * u, 7.4 * u);
    };
    // the road sign: mind the penguins (all of them)
    paint('pgn_crossing', function (c) {
      box(c, '#ffc81e', 0, 0, 128, 128);
      c.strokeStyle = '#1c1e28'; c.lineWidth = 6; c.strokeRect(7, 7, 114, 114);
      flatBird(c, 40, 92, 58, { look: 1 }); flatBird(c, 78, 92, 40, { look: 1 }); flatBird(c, 104, 92, 28, { look: 1 });
      words(c, 'NEXT 900 km', 64, 107, 13, '#1c1e28');
    });
    // a loudspeaker's cloth, a vent
    paint('pgn_grille', function (c) {
      box(c, '#20243a', 0, 0, 128, 128);
      for (var y = 0; y < 8; y++) for (var x = 0; x < 8; x++) box(c, (x + y) % 2 ? '#6a7290' : '#4a5270', 6 + x * 15, 6 + y * 15, 10, 10);
    });
    // eight employees of eight months
    var DESKS = ['#ffd0a8', '#a8e8ff', '#d0ffb0', '#ffc0dc', '#ffe88a', '#c8c0ff', '#a8ffe8', '#ffb0a0'];
    for (var f = 0; f < 8; f++) {
      (function (n) {
        paint('pgn_face' + n, function (c) {
          box(c, DESKS[n], 0, 0, 128, 128);
          for (var s = 0; s < 6; s++) { c.fillStyle = 'rgba(255,255,255,0.35)'; c.fillRect(s * 24 - 4, 0, 9, 128); }
          flatBird(c, 64, 136, 124, { look: [0, 1, -1, 0, 1, 0, -1, 0][n] });
          if (n === 0) { box(c, RED, 58, 86, 12, 8); box(c, RED, 60, 94, 8, 30); }
          if (n === 1) { box(c, PINK, 36, 0, 56, 16); box(c, WHITE, 56, 0, 16, 8); }
          if (n === 2) { box(c, YELLOW, 32, 4, 64, 12); box(c, YELLOW, 24, 14, 80, 6); }
          if (n === 3) { box(c, RED, 34, 62, 62, 12); box(c, RED, 84, 70, 12, 34); }
          if (n === 4) { c.strokeStyle = '#1c1e28'; c.lineWidth = 4; c.strokeRect(40, 20, 22, 24); c.strokeRect(66, 20, 22, 24); }
          if (n === 5) { box(c, '#1c1e28', 28, 6, 72, 8); box(c, VIOLET, 24, 14, 12, 30); box(c, VIOLET, 92, 14, 12, 30); }
          if (n === 6) { box(c, WHITE, 38, 0, 52, 14); }
          if (n === 7) { box(c, '#1c1e28', 24, 8, 80, 8); box(c, '#1c1e28', 38, 0, 52, 10); }
          box(c, 'rgba(20,22,34,0.85)', 0, 110, 128, 18);
          words(c, ['GERALD', 'DORIS', 'KEITH', 'PUDDING', 'PROF.', 'BERNARD', 'MARGE', 'NIGEL'][n], 64, 120, 15, '#ffffff');
        });
      })(f);
    }
    // the window that is not a window: a palm, a beach, a paper sun
    paint('pgn_palm', function (c) {
      var g = c.createLinearGradient(0, 0, 0, 84); g.addColorStop(0, '#2ab8ff'); g.addColorStop(1, '#c8f4ff');
      c.fillStyle = g; c.fillRect(0, 0, 128, 84);
      box(c, '#ffe23a', 86, 10, 24, 24); box(c, '#1a9ad8', 0, 74, 128, 22); box(c, '#7ae0ff', 0, 82, 128, 3);
      box(c, '#ffe0a0', 0, 94, 128, 34); box(c, '#f4cc80', 0, 112, 128, 16);
      box(c, '#8a5a2a', 36, 40, 9, 66); box(c, '#6a4420', 36, 52, 9, 3); box(c, '#6a4420', 36, 68, 9, 3); box(c, '#6a4420', 36, 84, 9, 3);
      [[-26, -2], [-18, -12], [2, -16], [18, -10], [26, 0]].forEach(function (q) { box(c, '#2ab04a', 40 + q[0] - 8, 36 + q[1], 22, 7); box(c, '#1c8a3a', 40 + q[0] - 8, 41 + q[1], 22, 3); });
      box(c, RED, 74, 92, 34, 6); box(c, WHITE, 80, 92, 6, 6); box(c, WHITE, 94, 92, 6, 6); box(c, '#6a4420', 90, 66, 3, 28); box(c, RED, 74, 60, 34, 8); box(c, WHITE, 85, 60, 11, 8);
      c.strokeStyle = '#ffffff'; c.lineWidth = 6; c.strokeRect(0, 0, 128, 128); box(c, '#ffffff', 61, 0, 6, 128);
    });
    // the chart on the radio room's wall
    paint('pgn_map', function (c) {
      box(c, '#5ab8ec', 0, 0, 128, 128);
      c.fillStyle = 'rgba(255,255,255,0.25)';
      for (var i = 0; i < 128; i += 16) { c.fillRect(i, 0, 1, 128); c.fillRect(0, i, 128, 1); }
      c.fillStyle = '#fbf7ee';
      [[34, 26, 60, 12], [22, 38, 84, 14], [16, 52, 96, 28], [24, 80, 80, 14], [40, 94, 50, 10], [10, 36, 10, 22]].forEach(function (r) { c.fillRect(r[0], r[1], r[2], r[3]); });
      c.fillStyle = '#e4dccb'; [[44, 40, 14, 6], [70, 60, 20, 6], [36, 70, 16, 5]].forEach(function (r) { c.fillRect(r[0], r[1], r[2], r[3]); });
      [[64, 64], [50, 48], [84, 50], [44, 78], [90, 76]].forEach(function (q, k) { box(c, k ? '#ff8a8a' : RED, q[0] - 3, q[1] - 8, 6, 6); box(c, '#7a1a1a', q[0] - 1, q[1] - 2, 2, 5); });
      words(c, 'YOU ARE HERE', 64, 14, 12, '#143a5a'); words(c, '(EVERYWHERE IS SOUTH)', 64, 118, 8, '#143a5a');
    });
    // an eye test for people who read fish
    paint('pgn_eyechart', function (c) {
      box(c, '#fbfbf6', 0, 0, 128, 128);
      var fish = function (x, y, s) { box(c, '#1c1e28', x - s, y - s * 0.45, s * 1.5, s * 0.9); box(c, '#1c1e28', x + s * 0.5, y - s * 0.7, s * 0.5, s * 1.4); box(c, '#ffffff', x - s * 0.7, y - s * 0.2, s * 0.24, s * 0.24); };
      fish(64, 20, 17); fish(42, 48, 11); fish(84, 48, 11); fish(30, 70, 8); fish(64, 70, 8); fish(98, 70, 8);
      for (var i = 0; i < 5; i++) fish(20 + i * 22, 88, 6);
      for (i = 0; i < 8; i++) fish(13 + i * 14.6, 103, 4);
      words(c, 'HERRING', 64, 118, 8, '#1c1e28');
    });
    // the X-ray: bones, and lunch
    paint('pgn_xray', function (c) {
      box(c, '#0c2a4a', 0, 0, 128, 128);
      c.fillStyle = 'rgba(120,200,255,0.25)'; c.fillRect(34, 40, 60, 74); c.fillRect(42, 8, 44, 34);
      var bone = '#d8f4ff';
      box(c, bone, 61, 40, 6, 62); for (var i = 0; i < 6; i++) box(c, bone, 44 + i, 48 + i * 7, 40 - i * 2, 3);
      box(c, bone, 48, 12, 32, 22); box(c, '#0c2a4a', 53, 18, 8, 8); box(c, '#0c2a4a', 67, 18, 8, 8); box(c, '#ffd070', 58, 30, 12, 8);
      box(c, bone, 46, 104, 14, 5); box(c, bone, 68, 104, 14, 5); box(c, bone, 26, 50, 4, 34); box(c, bone, 98, 50, 4, 34);
      box(c, '#ffb050', 48, 78, 26, 12); box(c, '#ffb050', 74, 74, 7, 20); box(c, '#0c2a4a', 52, 81, 4, 4);
      words(c, 'FOUND IT', 64, 121, 11, '#ffd070');
    });
    // chequer plate, to stand on in wet boots
    paint('pgn_plate', function (c) {
      for (var y = 0; y < 8; y++) {
        for (var x = 0; x < 8; x++) {
          c.save(); c.translate(x * 16 + 8, y * 16 + 8); c.rotate((x + y) % 2 ? 0.785 : -0.785);
          c.fillStyle = 'rgba(255,255,255,0.32)'; c.fillRect(-6, -2.4, 12, 3); c.fillStyle = 'rgba(0,0,0,0.26)'; c.fillRect(-6, 0.8, 12, 2.2); c.restore();
        }
      }
      c.fillStyle = 'rgba(0,0,0,0.3)'; c.fillRect(0, 126, 128, 2); c.fillRect(126, 0, 2, 128);
    });
    // the shape of a penguin that did not stop in time
    paint('pgn_hole', function (c) {
      box(c, '#d8eaf9', 0, 0, 128, 128);
      var sil = function (col, dx, dy) {
        box(c, col, 34 + dx, 44 + dy, 60, 66); box(c, col, 42 + dx, 12 + dy, 44, 36); box(c, col, 4 + dx, 48 + dy, 34, 14); box(c, col, 90 + dx, 48 + dy, 34, 14);
        box(c, col, 36 + dx, 108 + dy, 22, 14); box(c, col, 70 + dx, 108 + dy, 22, 14); box(c, col, 56 + dx, 4 + dy, 16, 10);
      };
      sil('#9cc4e4', 3, -3); sil('#3a5a86', 0, 0);
    });
    // the one who showed the explorers where to go, in oils
    paint('pgn_guide', function (c) {
      var g = c.createLinearGradient(0, 0, 0, 128); g.addColorStop(0, '#6a4a2a'); g.addColorStop(1, '#2a1a10');
      c.fillStyle = g; c.fillRect(0, 0, 128, 128);
      flatBird(c, 64, 142, 118, { look: 1 });
      box(c, '#a8302a', 34, 62, 60, 12); box(c, '#a8302a', 82, 70, 12, 40); box(c, '#5a3a22', 36, 2, 56, 12); box(c, '#3a2414', 28, 12, 72, 6);
      box(c, '#e0b040', 20, 110, 88, 16); words(c, 'OUR GUIDE, 1911', 64, 118, 9, '#2a1a10');
    });
    // a photograph: six explorers, one very long scarf, and what it is for
    paint('pgn_photo', function (c) {
      box(c, '#d8c8a4', 0, 0, 128, 128); box(c, '#b8a47c', 0, 78, 128, 50); box(c, '#8a7a5a', 46, 8, 44, 84); box(c, '#e8dcc0', 54, 40, 28, 48); box(c, '#5a4a34', 58, 14, 6, 6); box(c, '#5a4a34', 72, 14, 6, 6); box(c, '#a89068', 62, 22, 12, 8);
      for (var i = 0; i < 6; i++) { var x = 8 + i * 20; box(c, '#4a3c2a', x, 84, 11, 22); box(c, '#e0cca0', x + 1, 74, 9, 10); box(c, '#3a2e20', x - 1, 71, 13, 4); }
      box(c, '#7a4a3a', 4, 92, 120, 5); box(c, '#7a4a3a', 48, 34, 40, 6);
      words(c, 'IT SAID IT WAS COLD', 64, 118, 9, '#3a2e20');
    });
    // the southern sky, joined up by somebody with a one-track mind
    paint('pgn_stars', function (c) {
      box(c, '#10183e', 0, 0, 128, 128);
      for (var i = 0; i < 60; i++) { var h = (i * 7919) % 128, v = (i * 104729) % 128; c.fillStyle = 'rgba(255,255,255,' + (0.3 + (i % 5) * 0.14) + ')'; c.fillRect(h, v, 1.6, 1.6); }
      var line = function (pts) {
        c.strokeStyle = 'rgba(140,220,255,0.7)'; c.lineWidth = 1.4; c.beginPath(); pts.forEach(function (q, k) { c[k ? 'lineTo' : 'moveTo'](q[0], q[1]); }); c.stroke();
        pts.forEach(function (q) { box(c, '#fff6c0', q[0] - 2, q[1] - 2, 4, 4); });
      };
      line([[40, 30], [58, 20], [72, 32], [70, 50], [80, 74], [70, 98], [42, 98], [32, 74], [42, 50], [40, 30]]); line([[72, 32], [86, 36], [70, 42]]); line([[32, 74], [18, 88]]); line([[80, 74], [94, 88]]);
      words(c, 'THE GREAT GERALD', 64, 118, 10, '#fff6c0');
    });
    // the board room: its founder, its agenda, its masterpiece
    paint('pgn_first', function (c) {
      var g = c.createLinearGradient(0, 0, 0, 128); g.addColorStop(0, '#1a4a9a'); g.addColorStop(1, '#0a1c4a');
      c.fillStyle = g; c.fillRect(0, 0, 128, 128);
      c.fillStyle = 'rgba(120,230,255,0.25)'; c.fillRect(20, 10, 88, 104);
      flatBird(c, 64, 116, 96, { body: '#16305e' });
      box(c, '#f0b832', 44, 12, 40, 9); box(c, '#f0b832', 44, 5, 7, 8); box(c, '#f0b832', 60, 3, 8, 10); box(c, '#f0b832', 77, 5, 7, 8); box(c, RED, 40, 50, 48, 8);
      words(c, 'THE FOUNDER', 64, 121, 11, '#fff0c0');
    });
    paint('pgn_agenda', function (c) {
      box(c, '#fbfbf6', 0, 0, 128, 128); words(c, 'AGENDA', 64, 14, 17, '#262c44'); box(c, RED, 18, 25, 92, 3);
      ['1. LOOK AT IT', '2. LOOK CLOSER', '3. TELL OTHERS', '4. FISH'].forEach(function (s, i) { words(c, s, 10, 44 + i * 19, 12, i === 3 ? RED : '#262c44', 'left'); });
      flatBird(c, 104, 124, 30, { look: -1 });
    });
    paint('pgn_plan', function (c) {
      box(c, '#1a4a9a', 0, 0, 128, 128);
      c.strokeStyle = 'rgba(255,255,255,0.85)'; c.lineWidth = 2;
      [[10, 20, 40, 26], [58, 14, 44, 34], [18, 62, 34, 30], [66, 62, 48, 30]].forEach(function (r) { c.strokeRect(r[0], r[1], r[2], r[3]); });
      c.strokeStyle = '#ff6a5a'; c.beginPath(); c.moveTo(30, 33); c.lineTo(80, 30); c.lineTo(90, 76); c.lineTo(36, 78); c.lineTo(30, 33); c.stroke();
      [[30, 33], [80, 30], [90, 76], [36, 78]].forEach(function (q) { box(c, RED, q[0] - 4, q[1] - 4, 8, 8); });
      words(c, 'WHO HAS THE FISH?', 64, 108, 11, '#ffffff'); words(c, 'KEEP STARING', 64, 121, 9, '#9ae8ff');
    });
    // an airline: the badge on the tail
    paint('pgn_airline', function (c) {
      box(c, '#ff9a2e', 0, 0, 128, 128);
      c.fillStyle = '#fbfbf6'; c.beginPath(); c.arc(64, 58, 48, 0, TAU); c.fill();
      flatBird(c, 64, 98, 78, { wing: 0.9, look: 1 }); box(c, '#5a3a22', 44, 22, 40, 6); box(c, '#9adcff', 46, 28, 16, 9); box(c, '#9adcff', 66, 28, 16, 9);
      words(c, 'AIR PENGUIN', 64, 118, 14, '#262c44');
    });
    // three winters of soup
    [['PEA', '#4ab03a', '#e8ffd8'], ['TOMATO', '#d8301e', '#ffe8d8'], ['FISH', '#2a7ad0', '#e0f4ff']].forEach(function (soup, n) {
      paint('pgn_soup' + n, function (c) {
        box(c, soup[2], 0, 0, 128, 128); box(c, soup[1], 0, 0, 128, 44); box(c, soup[1], 0, 104, 128, 24); box(c, '#f0b832', 0, 42, 128, 4); box(c, '#f0b832', 0, 101, 128, 4);
        words(c, 'STATION', 64, 14, 13, '#ffffff'); words(c, soup[0], 64, 31, 17, '#ffffff'); words(c, 'SOUP', 64, 66, 28, soup[1]); words(c, '40,000 L', 64, 90, 13, '#262c44');
      });
    });
    // a curling house: four rings and a button
    paint('pgn_house', function (c) {
      [['#2a78f0', 60], ['#ffffff', 42], ['#e8322a', 24], ['#ffffff', 9]].forEach(function (r) { c.fillStyle = r[0]; c.beginPath(); c.arc(64, 64, r[1], 0, TAU); c.fill(); });
      c.fillStyle = 'rgba(38,44,68,0.5)'; c.fillRect(63, 0, 2, 128); c.fillRect(0, 63, 128, 2);
    });
  }

  // =============================================================== sounds
  var GA = global.GameAudio;
  if (GA && GA.register) {
    var tones = function (list) {                             // [[after ms, type, from, to, seconds, gain], ...]
      return function (vol) {
        list.forEach(function (n) {
          this.later(n[0], function () { this.tone({ type: n[1], freq: n[2], freqEnd: n[3], dur: n[4], gain: n[5] * vol }); });
        }, this);
      };
    };
    // one penguin with an opinion; three of them; one that has been popped
    GA.register('pgn_honk', tones([[0, 'sawtooth', 430, 270, 0.16, 0.06], [170, 'sawtooth', 390, 230, 0.24, 0.06]]));
    GA.register('pgn_honks', tones([[0, 'sawtooth', 430, 270, 0.16, 0.05], [90, 'sawtooth', 560, 330, 0.18, 0.045], [210, 'sawtooth', 350, 210, 0.26, 0.05], [330, 'sawtooth', 480, 260, 0.2, 0.045]]));
    GA.register('pgn_indignant', tones([[0, 'sawtooth', 700, 380, 0.12, 0.08], [120, 'sawtooth', 760, 400, 0.12, 0.08], [250, 'sawtooth', 820, 240, 0.4, 0.08]]));
    GA.register('pgn_chick', tones([[0, 'triangle', 1500, 2100, 0.08, 0.04], [110, 'triangle', 1600, 2300, 0.09, 0.04]]));
    // the feeding bell: brass, three strokes
    GA.register('pgn_bell', function (vol) {
      for (var i = 0; i < 3; i++) {
        this.later(i * 420, function () {
          [523, 1046, 1396, 2093].forEach(function (f, k) { this.tone({ type: 'sine', freq: f, freqEnd: f * 0.995, dur: 1.5 - k * 0.25, gain: (0.1 - k * 0.02) * vol }); }, this);
        });
      }
    });
    GA.register('pgn_splash', function (vol) {
      this.noise({ filter: 'bandpass', freq: 900, freqEnd: 300, dur: 0.45, gain: 0.18 * vol });
      this.later(120, function () { this.noise({ filter: 'highpass', freq: 2400, freqEnd: 900, dur: 0.4, gain: 0.07 * vol }); });
    });
    GA.register('pgn_whoosh', function (vol) { this.noise({ filter: 'bandpass', freq: 500, freqEnd: 1500, dur: 0.7, gain: 0.1 * vol }); });
    GA.register('pgn_fish', function (vol) {
      this.noise({ filter: 'lowpass', freq: 700, freqEnd: 200, dur: 0.14, gain: 0.24 * vol });
      this.tone({ type: 'sine', freq: 260, freqEnd: 120, dur: 0.12, gain: 0.12 * vol });
    });
    GA.register('pgn_shoo', function (vol) {
      for (var i = 0; i < 7; i++) this.later(i * 55, function () { this.noise({ filter: 'bandpass', freq: 1300, freqEnd: 700, dur: 0.05, gain: 0.1 * vol }); });
    });
    // the wind getting up; the sweepers at work; a very old heart; the disco through a wall
    GA.register('pgn_gust', function (vol) {
      this.noise({ filter: 'bandpass', freq: 320, freqEnd: 720, dur: 2.2, gain: 0.07 * vol });
      this.later(900, function () { this.noise({ filter: 'bandpass', freq: 620, freqEnd: 260, dur: 2.4, gain: 0.06 * vol }); });
    });
    GA.register('pgn_sweep', function (vol) {
      for (var i = 0; i < 6; i++) this.later(i * 130, function () { this.noise({ filter: 'highpass', freq: 3000, freqEnd: 1800, dur: 0.08, gain: 0.05 * vol }); });
    });
    GA.register('pgn_heart', tones([[0, 'sine', 62, 38, 0.3, 0.2], [340, 'sine', 54, 34, 0.42, 0.16]]));
    GA.register('pgn_disco', tones([[0, 'sine', 120, 45, 0.16, 0.12], [230, 'triangle', 392, 392, 0.1, 0.03], [460, 'sine', 120, 45, 0.16, 0.12], [690, 'triangle', 523, 523, 0.1, 0.03],
                                    [920, 'sine', 120, 45, 0.16, 0.12], [1150, 'triangle', 466, 466, 0.1, 0.03], [1380, 'sine', 120, 45, 0.16, 0.12], [1610, 'triangle', 587, 587, 0.1, 0.03]]));
    GA.register('pgn_morse', function (vol) {
      [0, 1, 0, 0, 2, 1, 1, 1, 2, 0, 1].forEach(function (k, i) {
        if (k < 2) this.later(i * 130, function () { this.tone({ type: 'sine', freq: 720, freqEnd: 720, dur: k ? 0.11 : 0.05, gain: 0.04 * vol }); });
      }, this);
    });
    GA.register('pgn_whale', function (vol) {
      this.noise({ filter: 'bandpass', freq: 700, freqEnd: 1600, dur: 0.9, gain: 0.16 * vol });
      this.later(500, function () { this.noise({ filter: 'lowpass', freq: 500, freqEnd: 90, dur: 1.6, gain: 0.22 * vol }); });
    });
    GA.register('pgn_piano', tones([[0, 'triangle', 523, 522, 0.5, 0.035], [420, 'triangle', 494, 493, 0.4, 0.03], [840, 'triangle', 440, 439, 0.6, 0.035], [1260, 'triangle', 392, 391, 0.5, 0.03], [1700, 'triangle', 440, 439, 0.9, 0.035]]));
  }

  // ============================================================ penguins
  var Rigs = global.Rigs;
  var frame, child, point, hash, clamp, approach, approachAngle, PP = global.PPRigs || {};
  if (Rigs) {
    frame = Rigs.frame; child = Rigs.child; point = Rigs.point; hash = Rigs.hash; clamp = Rigs.clamp;
    approach = Rigs.approach; approachAngle = Rigs.approachAngle;
  }
  function smooth(k) { k = k < 0 ? 0 : (k > 1 ? 1 : k); return k * k * (3 - 2 * k); }
  function lerp(a, b, k) { return a + (b - a) * k; }
  function mod(a, n) { return ((a % n) + n) % n; }

  /* What each of them wears, drawn on ``h``: the head's frame, its origin at
     the neck, the crown 0.95 up, the face at z 0.6. */
  var WEAR = {
    bobble: function (pen, h, c) { pen.part(h, 'box', [0, 1.02, 0], [1.42, 0.36, 1.32], c || PINK); pen.part(h, 'box', [0, 0.86, 0], [1.5, 0.2, 1.4], WHITE); pen.part(h, 'box', [0, 1.36, 0], [0.4, 0.36, 0.4], WHITE); },
    hard: function (pen, h, c) { pen.part(h, 'box', [0, 1.08, 0], [1.36, 0.4, 1.26], c || YELLOW); pen.part(h, 'box', [0, 0.9, 0.14], [1.5, 0.1, 1.66], c || YELLOW); pen.part(h, 'box', [0, 1.3, 0], [0.24, 0.12, 1.1], '#e0a010'); },
    specs: function (pen, h) { for (var s = -1; s <= 1; s += 2) { pen.part(h, 'box', [s * 0.32, 0.58, 0.68], [0.5, 0.46, 0.05], '#1c1e28'); pen.part(h, 'box', [s * 0.32, 0.58, 0.7], [0.36, 0.32, 0.05], '#bfeaff'); } },
    phones: function (pen, h, c) { pen.part(h, 'box', [0, 1.0, 0], [1.4, 0.14, 0.34], '#1c1e28'); for (var s = -1; s <= 1; s += 2) pen.part(h, 'box', [s * 0.72, 0.52, 0], [0.24, 0.6, 0.56], c || VIOLET); },
    chef: function (pen, h) { pen.part(h, 'box', [0, 1.1, 0], [1.2, 0.4, 1.1], WHITE); pen.part(h, 'box', [0, 1.5, 0], [1.5, 0.5, 1.4], WHITE); },
    bowler: function (pen, h) { pen.part(h, 'box', [0, 0.98, 0], [1.7, 0.1, 1.6], '#1c1e28'); pen.part(h, 'box', [0, 1.22, 0], [1.16, 0.44, 1.08], '#1c1e28'); pen.part(h, 'box', [0, 1.08, 0], [1.2, 0.12, 1.12], '#7a4a2a'); },
    goggles: function (pen, h) { pen.part(h, 'box', [0, 0.92, 0], [1.4, 0.3, 1.28], '#7a4a2a'); for (var s = -1; s <= 1; s += 2) pen.part(h, 'box', [s * 0.32, 0.94, 0.66], [0.48, 0.32, 0.12], '#9adcff', { m: 'glass' }); },
    flower: function (pen, h) { pen.part(h, 'box', [0.5, 1.02, 0.3], [0.5, 0.2, 0.5], '#ff7ad8'); pen.part(h, 'box', [0.5, 1.14, 0.3], [0.2, 0.12, 0.2], YELLOW); },
    beanie: function (pen, h, c, t) { pen.part(h, 'box', [0, 1.04, 0], [1.3, 0.3, 1.2], RED); pen.part(child(h, [0, 1.32, 0], 0, t * 9, 0), 'box', [0, 0, 0], [1.3, 0.06, 0.22], YELLOW); pen.part(h, 'box', [0, 1.26, 0], [0.1, 0.16, 0.1], '#1c1e28'); },
    cone: function (pen, h) { pen.part(h, 'box', [0, 0.98, 0], [1.4, 0.12, 1.3], ORANGE); pen.part(h, 'box', [0, 1.24, 0], [0.84, 0.44, 0.8], ORANGE); pen.part(h, 'box', [0, 1.54, 0], [0.62, 0.24, 0.6], WHITE); pen.part(h, 'box', [0, 1.8, 0], [0.4, 0.34, 0.38], ORANGE); },
    crown: function (pen, h) { pen.part(h, 'box', [0, 1.02, 0], [1.3, 0.24, 1.2], GOLD, { m: 'metal' }); for (var i = -1; i <= 1; i++) pen.part(h, 'box', [i * 0.5, 1.26, 0.5], [0.24, 0.26, 0.16], GOLD, { m: 'metal' }); },
    hood: function (pen, h, c) { c = c || '#5a3a8a'; pen.part(h, 'box', [0, 0.52, -0.16], [1.6, 1.24, 1.2], c); pen.part(h, 'box', [0, 1.1, 0.1], [1.56, 0.2, 1.4], c); pen.part(h, 'box', [0, 1.3, -0.3], [0.8, 0.3, 0.7], c); },
    shades: function (pen, h) { pen.part(h, 'box', [0, 0.6, 0.68], [1.2, 0.34, 0.08], '#14161e', { m: 'glass' }); },
    captain: function (pen, h) { pen.part(h, 'box', [0, 1.02, 0], [1.4, 0.24, 1.3], '#1a2a5a'); pen.part(h, 'box', [0, 1.22, 0], [1.56, 0.24, 1.46], WHITE); pen.part(h, 'box', [0, 0.96, 0.74], [1.1, 0.08, 0.4], '#14161e'); pen.part(h, 'box', [0, 1.06, 0.67], [0.3, 0.2, 0.06], GOLD, { m: 'metal' }); },
    visor: function (pen, h, c) { pen.part(h, 'box', [0, 0.96, 0], [1.4, 0.2, 1.3], c || LIME); pen.part(h, 'box', [0, 0.92, 0.86], [1.2, 0.08, 0.6], c || LIME, { m: 'glass', a: 0.7 }); }
  };

  /* One penguin, all boxes, 3.7 high at size 1, its feet at ``f``, facing +z.
     ``o``: t (the clock), step (the ground covered, for the waddle: a stride
     is 1.5), look / nod (the head, radians), flap (0 folded .. 1 out), belly
     (sliding), sit, hop (0..1), s (its size), chick, hat, hatC, scarf, seed,
     far (fewer parts), shut (eyes), back (a towel or a pack: colour). */
  function bird(pen, f, o) {
    o = o || {};
    var t = o.t || 0, seed = o.seed || 0, s = (o.s || 1) * (o.chick ? 0.58 : 1);
    var skin = o.chick ? '#b4b0c4' : INK, face = o.chick ? '#fbfbf6' : '#fbfbf6';
    var walk = o.step === undefined ? null : o.step * TAU / 3.0 / (o.chick ? 0.58 : 1);
    var roll = walk === null ? 0 : Math.sin(walk) * 0.13;
    var g = child(f, [0, (o.hop || 0) * 1.1 * s, 0], 0, 0, 0, s);
    if (o.belly) {
      // on its front, feet out behind, flippers back, chin up
      g = child(g, [0, 0.78, -1.1], Math.PI / 2 - 0.06, 0, Math.sin(t * 7 + seed) * 0.05);
    } else if (roll) g = child(g, [0, Math.abs(Math.sin(walk)) * 0.07, 0], 0.05, 0, roll);
    var i, side;
    // feet, one in front of the other
    for (i = 0; i < 2; i++) {
      side = i ? 1 : -1;
      var fz = 0.16, fy = 0.12;
      if (walk !== null && !o.belly) { fz += Math.sin(walk + (i ? 0 : Math.PI)) * 0.34; fy += Math.max(0, Math.cos(walk + (i ? 0 : Math.PI))) * 0.2; }
      pen.part(g, 'box', o.belly ? [side * 0.42, 0.04, -0.1] : [side * 0.44, fy, o.sit ? 0.9 : fz], o.belly ? [0.5, 0.7, 0.2] : [0.62, 0.24, 1.0], o.chick ? '#4a4660' : BEAK);
    }
    var low = o.sit ? -0.24 : 0;
    pen.part(g, 'box', [0, 1.42 + low, 0], [1.72, 2.2, 1.36], skin);
    pen.part(g, 'box', [0, 0.72 + low, 0], [1.88, 0.9, 1.5], skin);
    pen.part(g, 'box', [0, 1.34 + low, 0.68], [1.26, 1.9, 0.16], face);
    if (!o.far) {
      pen.part(g, 'box', [0, 0.4 + low, -0.86], [0.7, 0.26, 0.5], skin);
      if (!o.chick) { pen.part(g, 'box', [0, 2.3 + low, 0.71], [1.1, 0.3, 0.12], '#ffd45a'); }
    }
    if (o.back) { pen.part(g, 'box', [0, 1.9 + low, 0], [1.96, 0.5, 1.6], o.back); }
    // flippers
    for (i = 0; i < 2; i++) {
      side = i ? 1 : -1;
      var out = o.flap ? 0.25 + o.flap * (0.75 + 0.5 * Math.sin(t * 16 + i * 0.6)) : 0.08 + (walk !== null ? 0.22 : 0);
      var w = child(g, [side * 0.9, 2.2 + low, 0], o.belly ? 0.5 : (o.reach || 0), 0, side * (o.belly ? 0.5 : out));
      pen.part(w, 'box', [side * 0.08, -0.68, 0], [0.18, 1.44, 0.72], skin);
    }
    // the head: it looks about by itself unless told where
    var look = o.look === undefined ? (Math.sin(t * 0.7 + seed * 5.1) > 0.3 ? Math.sin(seed * 9 + Math.floor(t * 0.5 + seed)) * 0.8 : 0) : o.look;
    var h = child(g, [0, 2.5 + low, 0], o.belly ? -1.15 : (o.nod || 0), clamp(look, -1.4, 1.4), 0);
    pen.part(h, 'box', [0, 0.44, 0], [1.3, 1.0, 1.2], o.chick ? '#2a2c3c' : skin);
    var wink = o.shut || mod(t + seed * 3.7, 4.3) < 0.13;
    for (i = 0; i < 2; i++) {
      side = i ? 1 : -1;
      pen.part(h, 'box', [side * 0.32, 0.56, 0.6], [0.46, 0.52, 0.08], face);
      if (!o.far) pen.part(h, 'box', [side * 0.3, 0.58, 0.645], wink ? [0.26, 0.05, 0.05] : [0.17, 0.22, 0.05], '#14161e');
    }
    var gape = o.honk ? Math.abs(Math.sin(t * 11)) * 0.16 : 0;
    pen.part(h, 'box', [0, 0.36 + gape, 0.84], [0.36, 0.14, 0.52], BEAK);
    if (!o.far) pen.part(h, 'box', [0, 0.24 - gape, 0.8], [0.3, 0.1, 0.42], '#e07a10');
    if (o.scarf) {
      pen.part(h, 'box', [0, -0.02, 0], [1.5, 0.3, 1.42], o.scarf);
      if (!o.far) pen.part(child(h, [0.42, -0.1, 0.74], 0.1 + Math.sin(t * 3 + seed) * 0.08, 0, 0), 'box', [0, -0.42, 0], [0.34, 0.9, 0.1], o.scarf);
    }
    if (o.tie && !o.far) { pen.part(g, 'box', [0, 2.2 + low, 0.8], [0.34, 0.22, 0.1], o.tie); pen.part(g, 'box', [0, 1.7 + low, 0.79], [0.26, 0.84, 0.08], o.tie); }
    if (o.hat && WEAR[o.hat]) WEAR[o.hat](pen, h, o.hatC, t);
    return { body: g, head: h };
  }

  /* The staff, by number: what they wear (their names come with the map). */
  var STAFF = [{ tie: RED }, { hat: 'bobble' }, { hat: 'hard' }, { scarf: RED, s: 1.16 }, { hat: 'specs' }, { hat: 'phones' }, { hat: 'chef' }, { hat: 'bowler' }, { chick: 1 }, { hat: 'goggles', scarf: '#f4e4c0' },
               { hat: 'flower' }, { hat: 'beanie', chick: 1, s: 1.15 }, { hat: 'cone' }, { hat: 'crown' }];
  function dressed(n, o) { var s = STAFF[n % STAFF.length]; for (var k in s) if (o[k] === undefined) o[k] = s[k]; o.seed = o.seed || n * 1.7; return o; }

  /* Somewhere along a line of points, ``d`` units on: {p, yaw, pitch, end}. */
  function along(path, d) {
    for (var i = 0; i + 1 < path.length; i++) {
      var a = path[i], b = path[i + 1], dx = b[0] - a[0], dy = b[1] - a[1], dz = b[2] - a[2], L = Math.sqrt(dx * dx + dy * dy + dz * dz);
      if (d <= L || i + 2 === path.length) {
        var k = clamp(L ? d / L : 0, 0, 1);
        return { p: [a[0] + dx * k, a[1] + dy * k, a[2] + dz * k], yaw: Math.atan2(dx, dz), pitch: Math.atan2(dy, Math.hypot(dx, dz)), end: d >= L };
      }
      d -= L;
    }
    return { p: path[0].slice(), yaw: 0, pitch: 0, end: true };
  }
  function length(path) { var n = 0; for (var i = 0; i + 1 < path.length; i++) n += Math.hypot(path[i + 1][0] - path[i][0], path[i + 1][1] - path[i][1], path[i + 1][2] - path[i][2]); return n; }

  // ================================================================= rigs
  if (Rigs) {
    var MQ = function () { return global.Mannequin; };
    var person = function (pen, f, o) { return PP.person ? PP.person(pen, f, o) : null; };
    /* The twist's clock (none on the world page), who is about, and noises
       for whoever is near enough to hear them. */
    var phase = function (ctx) { var s = ctx && ctx.twist ? ctx.twist() : null; return s ? s.phase || 'idle' : 'idle'; };
    var people = function (ctx) { return ctx && ctx.players ? ctx.players() || [] : []; };
    var nearest = function (ctx, p, far, dy) {
      var best = null, bd = far || 1e9;
      people(ctx).forEach(function (q) {
        if (!q.pos) return;
        var d = Math.hypot(q.pos[0] - p[0], q.pos[2] - p[2]);
        if (d < bd && Math.abs(q.pos[1] - p[1]) < (dy || 10)) { bd = d; best = q.pos; }
      });
      var v = ctx && ctx.viewer ? ctx.viewer() : null, e = v && v.eye;
      if (e) { var d2 = Math.hypot(e[0] - p[0], e[2] - p[2]); if (d2 < bd && Math.abs(e[1] - 5 - p[1]) < (dy || 10) + 4) { bd = d2; best = [e[0], e[1] - 5, e[2]]; } }
      return best ? { p: best, d: bd } : null;
    };
    var hear = function (ctx, name, p, vol, far) {
      var v = ctx && ctx.viewer ? ctx.viewer() : null, e = v && v.eye;
      if (ctx && ctx.sound && e && Math.hypot(e[0] - p[0], e[1] - p[1], e[2] - p[2]) < (far || 60)) ctx.sound(name, p, vol || 1);
    };
    /* Something that happens every ``every`` seconds: true on the frame it does. */
    var beat = function (every, off) { var last = null; return function (t) { var n = Math.floor((t + (off || 0)) / every), hit = last !== null && n !== last; last = n; return hit; }; };
    var toward = function (from, to) { return Math.atan2(to[0] - from[0], to[2] - from[2]); };
    var turned = function (a) { while (a > Math.PI) a -= TAU; while (a < -Math.PI) a += TAU; return a; };

    // ------------------------------------------------ the sky
    /* The midnight sun low over the sea with its two dogs and its halo, and
       to the north the lights, which burn up when the feeding bell goes. */
    Rigs.register('pgn_sky', function (spec, ctx) {
      var glow = 0, S = spec.sun || [-0.55, 0.5, 0.68], n = Math.hypot(S[0], S[1], S[2]);
      S = [S[0] / n, S[1] / n, S[2] / n];
      var yaw = Math.atan2(S[0], S[2]), pitch = -Math.asin(S[1]), D = 640;
      return {
        radius: 6000,
        update: function (dt) { glow = approach(glow, phase(ctx) === 'idle' ? 0 : 1, 0.7, dt); },
        draw: function (pen, t) {
          var e = pen.eye || spec.p, f = child(frame([e[0], e[1], e[2]], yaw, 1), [0, 0, 0], pitch, 0, 0), i;
          var disc = child(f, [0, 0, D], 0, 0, 0), k = 1 + 0.02 * Math.sin(t * 0.7);
          pen.part(disc, 'box', [0, 0, 0], [46, 46, 2], '#fff2c8', { m: 'neon' });
          pen.part(disc, 'box', [0, 0, 0.6], [46, 46, 2], '#fff2c8', { m: 'neon', rz: Math.PI / 4 });
          pen.part(disc, 'box', [0, 0, 3], [92 * k, 92 * k, 2], '#ffd0a0', { m: 'neon', a: 0.22, rz: t * 0.02 });
          pen.part(disc, 'box', [0, 0, 5], [130 * k, 130 * k, 2], '#ffb8b0', { m: 'neon', a: 0.12, rz: 0.5 - t * 0.015 });
          var R = Math.tan(22 * Math.PI / 180) * D;
          for (i = 0; i < 40; i++) {                          // the halo, in blocks, brightest at its sides
            var a = i / 40 * TAU, side = Math.abs(Math.cos(a));
            pen.part(child(disc, [Math.cos(a) * R, Math.sin(a) * R, 0], 0, 0, a), 'box', [0, 0, 0], [9, 38, 1], '#ffe8d8', { m: 'neon', a: 0.1 + 0.16 * side * side });
            pen.part(child(disc, [Math.cos(a) * (R - 10), Math.sin(a) * (R - 10), 0], 0, 0, a), 'box', [0, 0, 0], [8, 36, 1], '#ff9a8a', { m: 'neon', a: 0.05 + 0.1 * side * side });
          }
          for (i = -1; i <= 1; i += 2) {
            var g = child(disc, [i * (R + 2), 0, 1], 0, 0, 0), w = 0.8 + 0.2 * Math.sin(t * 0.9 + i);
            pen.part(g, 'box', [-i * 9, 0, 0], [9, 34, 2], '#ff8a7a', { m: 'neon', a: 0.55 * w });
            pen.part(g, 'box', [0, 0, 0], [10, 40, 2], '#ffe68a', { m: 'neon', a: 0.75 * w });
            pen.part(g, 'box', [i * 9, 0, 0], [9, 30, 2], '#8ad8ff', { m: 'neon', a: 0.5 * w });
            pen.part(g, 'box', [i * 34, 0, 0], [46, 9, 1], '#fff4e0', { m: 'neon', a: 0.24 * w });
          }
          // the lights: three curtains to the north, folding
          var C = [['#4affb0', '#5ad8ff', 300, 0], ['#7a8aff', '#c86aff', 360, 1.7], ['#5affd8', '#ff7ad8', 430, 3.1]];
          for (var c = 0; c < 3; c++) {
            for (i = 0; i < 26; i++) {
              var u = i / 25 - 0.5, x = u * 900, fold = Math.sin(u * 9 + t * 0.22 + C[c][3]) * 46 + Math.sin(u * 21 - t * 0.35 + c) * 16;
              var up = 210 + c * 26 + Math.sin(u * 7 + t * 0.3 + c * 2) * 26, h = 88 + 40 * Math.sin(u * 13 + t * 0.6 + c);
              var al = (0.09 + 0.16 * glow) * (1 - 1.5 * Math.abs(u)) * (0.6 + 0.4 * Math.sin(u * 17 - t * 1.1 + c * 2));
              if (al < 0.01) continue;
              var fr = frame([spec.p[0] + x, up, spec.p[2] - C[c][2] + fold], Math.cos(u * 9 + t * 0.22 + C[c][3]) * 0.4, 1);
              pen.part(fr, 'box', [0, 0, 0], [37, h, 2], C[c][0], { m: 'neon', a: al });
              pen.part(fr, 'box', [0, h * 0.62, 0], [37, h * 0.6, 2], C[c][1], { m: 'neon', a: al * 0.6 });
            }
          }
        }
      };
    });

    /* Snow smoking along the ground, and every so often a squall that whites
       the far end of the map out for a few seconds. */
    Rigs.register('pgn_wind', function (spec, ctx) {
      var gust = beat(47, 11), squall = 0, W = [0.94, 0.34];
      return {
        radius: 6000,
        update: function (dt, t) {
          var on = mod(t, 47) < 9 ? 1 : 0;
          squall = approach(squall, on, 0.9, dt);
          if (gust(t)) hear(ctx, 'pgn_gust', spec.p, 0.8, 1e9);
        },
        draw: function (pen, t) {
          var e = pen.eye || spec.p, n = 26 + Math.round(squall * 34), roof = null;
          var phys = ctx && ctx.physics ? ctx.physics() : null;
          if (phys && phys.rayDistance) roof = phys.rayDistance([e[0], e[1] + 1, e[2]], [0, 1, 0], 30) < 29;
          if (e[1] < -3) return;
          for (var i = 0; i < n; i++) {
            var r1 = hash(i * 3.17), r2 = hash(i * 7.31 + 2), r3 = hash(i * 1.93 + 5), speed = 26 + r3 * 20 + squall * 26;
            var span = 150, u = mod(r1 * span + t * speed - e[0] * W[0] - e[2] * W[1], span) - span / 2, v = (r2 - 0.5) * 130;
            var x = e[0] + u * W[0] - v * W[1], z = e[2] + u * W[1] + v * W[0];
            if (roof && Math.hypot(u, v) < 26) continue;
            var low = i % 3 ? 0.5 + r3 * 1.6 + Math.sin(t * 2 + i) * 0.3 : 3 + r3 * 12;
            var ground = 0;
            if (phys && phys.rayDistance && Math.hypot(u, v) < 70) { var dd = phys.rayDistance([x, 40, z], [0, -1, 0], 60); ground = 40 - dd; if (ground > 9) continue; }
            pen.part(frame([x, ground + low, z], Math.atan2(W[0], W[1]), 1), 'box', [0, 0, 0], [0.12 + r2 * 0.16, 0.1 + r3 * 0.1, 6 + r1 * 9 + squall * 8], '#ffffff', { a: (0.2 + 0.25 * r2) * (1 + squall * 0.6) });
          }
          if (squall > 0.03) {
            for (i = 0; i < 12; i++) {                        // walls of it, passing
              var q = mod(hash(i * 5.7) * 420 + t * 44, 420) - 210, s = (hash(i * 9.1) - 0.5) * 320;
              var px = e[0] + q * W[0] - s * W[1], pz = e[2] + q * W[1] + s * W[0], d = Math.hypot(px - e[0], pz - e[2]);
              if (d < 46) continue;
              pen.part(frame([px, 9, pz], Math.atan2(W[0], W[1]) + 0.2, 1), 'box', [0, 0, 0], [54, 22, 26], '#fff4f6', { a: 0.13 * squall });
            }
          }
        }
      };
    });

    // ------------------------------------------------ the pole
    var FLAGS = [['#e8322a', '#ffffff'], ['#2a78f0', '#ffc81e'], ['#2aa84a', '#ffffff'], ['#ff8a1e', '#2c3142'], ['#8a4ae8', '#ffe06a'], ['#14b8b0', '#ffffff'], ['#ffc81e', '#e8322a'], ['#ff6aa8', '#ffffff'],
                 ['#262c44', '#ffffff'], ['#9ade2a', '#2a78f0'], ['#ffffff', '#e8322a'], ['#2a78f0', '#ffffff']];
    Rigs.register('pgn_flags', function (spec, ctx) {
      var poles = spec.poles_path || [];
      return {
        radius: 40,
        draw: function (pen, t) {
          var hard = mod(t, 47) < 9 ? 1.7 : 1;
          for (var i = 0; i < poles.length; i++) {
            var c = FLAGS[i % FLAGS.length], g = frame(poles[i], 1.2 + Math.sin(t * 0.3 + i) * 0.15, 1), prev = child(g, [0, -1.3, 0], 0, 0, 0);
            for (var k = 0; k < 5; k++) {
              prev = child(prev, [0, 0, k ? 0.8 : 0.1], 0, Math.sin(t * 6 * hard - k * 1.0 + i * 1.3) * 0.2 * (k + 1) / 4, 0);
              pen.part(prev, 'box', [0, 0.68, 0.4], [0.08, 1.36, 0.86], c[0]);
              pen.part(prev, 'box', [0, -0.68, 0.4], [0.08, 1.36, 0.86], i % 3 === 1 ? c[0] : c[1]);
              if (i % 3 === 1 && k === 2) pen.part(prev, 'box', [0, 0, 0.4], [0.12, 1.0, 0.8], c[1]);
            }
          }
        }
      };
    });
    /* The tour: somebody with a camera, somebody posing with one hand on the
       pole, and the same penguin in every picture; another making off with a
       marker. */
    Rigs.register('pgn_tourists', function (spec, ctx) {
      var snap = beat(7, 2), flash = 0;
      return {
        radius: 40,
        update: function (dt, t) { flash = Math.max(0, flash - dt * 4); if (snap(t)) flash = 1; },
        draw: function (pen, t) {
          var Mq = MQ(), o = spec.p;
          if (Mq) {
            person(pen, frame([o[0], o[1], o[2] + 9], Math.PI, 1), Mq.merge(Mq.idle(t, 3), { hat: 'beanie', hatColour: RED, kit: ['scarf', 'backpack'], hold: 'camera', aimR: [-0.2, 2.5, 1.5], aimL: [0.5, 2.5, 1.5], t: t }));
            person(pen, frame([o[0] + 2.6, o[1], o[2] - 0.4], 0.1, 1), Mq.merge(Mq.idle(t, 8), Mq.wave(t, 1), { hat: 'beanie', hatColour: YELLOW, kit: ['scarf', 'sunnies'], t: t }));
          }
          if (flash > 0.05) pen.part(frame([o[0] + 0.2, o[1] + 4.8, o[2] + 7.2], 0, 1), 'box', [0, 0, 0], [1.6 * flash, 1.6 * flash, 0.2], '#ffffff', { m: 'neon', a: flash });
          var up = smooth(clamp(Math.sin(t * TAU / 7 - 0.6) * 2, 0, 1));
          bird(pen, frame([o[0] - 2.4, o[1], o[2] + 0.6], 0.15, 1), dressed(0, { t: t, flap: up, honk: up > 0.6, look: 0 }));
          // a pole is moved ten yards a year.  This is how.
          var m = spec.marker_p, u = mod(t * 0.22, 2), x = u < 1 ? u : 2 - u, dir = u < 1 ? 1 : -1;
          if (m) {
            var g = frame([m[0] + x * 7, m[1], m[2]], dir * Math.PI / 2, 1);
            bird(pen, g, { t: t, step: t * 1.54, seed: 5, hat: 'beanie', look: dir * 0.4 });
            pen.part(child(g, [0.9, 1.7, 0.6], 0, 0, 0.35), 'box', [0, 0.4, 0], [0.3, 4.4, 0.3], RED);
            pen.part(child(g, [0.9, 1.7, 0.6], 0, 0, 0.35), 'box', [0, 2.0, 0], [0.12, 1.0, 2.2], WHITE);
          }
        }
      };
    });
    /* The eyes in the ice: they find whoever is nearest, and follow. */
    Rigs.register('pgn_first', function (spec, ctx) {
      var ex = 0, ez = 0, lid = 1, thump = beat(5.2), look = null, wide = 0;
      return {
        radius: 60,
        update: function (dt, t) {
          var p = spec.p, who = nearest(ctx, [p[0], 0, p[2]], 46, 40);
          look = who;
          var tx = who ? clamp((who.p[0] - p[0]) / 14, -1, 1) : Math.sin(t * 0.31), tz = who ? clamp((who.p[2] - p[2]) / 14, -1, 1) : Math.cos(t * 0.23) * 0.6;
          ex = approach(ex, tx, 2.2, dt); ez = approach(ez, tz, 2.2, dt);
          var awake = phase(ctx) !== 'idle' || (who && who.d < 24) || mod(t, 31) < 12;
          wide = approach(wide, awake ? 1 : 0, awake ? 1.6 : 0.8, dt);
          lid = 1 - wide * (mod(t, 6.1) < 0.2 ? 0 : 1);
          if (thump(t) && who && who.d < 40) hear(ctx, 'pgn_heart', p, 0.9, 60);
        },
        draw: function (pen, t) {
          var p = spec.p, i, side;
          for (i = 0; i < 2; i++) {
            side = i ? 1 : -1;
            var c = frame([p[0] + side * 2, p[1] + 17.5, p[2] + 0.15], 0, 1);
            pen.part(c, 'box', [ex * 0.75, 0.06, ez * 0.75], [1.5, 0.12, 1.5], '#0c1c40');
            pen.part(c, 'box', [ex * 0.75 - 0.36, 0.14, ez * 0.75 - 0.36], [0.44, 0.06, 0.44], '#ffffff', { m: 'neon' });
            pen.part(c, 'box', [ex * 0.75, -1.3 + Math.max(0, -ez) * 0.3, 1.58], [1.4, 1.4, 0.1], '#0c1c40');
            if (lid > 0.02) {
              pen.part(c, 'box', [0, 0.2, -1.6 + 1.62 * lid], [3.3, 0.16, 3.24 * lid], '#1f3f78');
              pen.part(c, 'box', [0, -1.5 + 1.55 * (1 - lid), 1.66], [3.3, 3.1 * lid, 0.1], '#1f3f78');
            }
          }
          // old light, going up through the ice with the heart
          var beatK = Math.exp(-mod(t, 5.2) * 1.6);
          for (i = 0; i < 9; i++) {
            var u = mod(t * 0.07 + i / 9, 1), a = i * 2.4;
            pen.part(frame([p[0] + Math.cos(a) * 8.2, p[1] + 1 + u * 14, p[2] + Math.sin(a) * 7.4], t * 0.3 + i, 1), 'box', [0, 0, 0], [0.5, 0.5, 0.5], GLOW, { m: 'neon', a: (0.3 + 0.7 * beatK) * (1 - Math.abs(u - 0.5) * 1.9) });
          }
          pen.part(frame([p[0], p[1] + 7, p[2]], 0, 1), 'box', [0, 0, 0], [18, 13, 16.6], GLOW, { m: 'neon', a: 0.03 + 0.09 * beatK });
        }
      };
    });

    /* One of the station's little scenes.  ``make(at, spec, ctx)`` gives its
       draw (or {draw, update, event}); ``at`` turns a place on the plan (the
       numbers of the map module) into a place in the world. */
    var scene = function (kind, radius, make) {
      Rigs.register(kind, function (spec, ctx) {
        var o = spec.o_p || [0, 0, 0];
        var r = make(function (x, y, z) { return [o[0] + x, o[1] + y, o[2] + z]; }, spec, ctx);
        if (typeof r === 'function') r = { draw: r };
        r.radius = radius;
        return r;
      });
    };
    /* A penguin stood at a world point; the small parts only when one is near. */
    var pg = function (pen, p, yaw, o) {
      if (pen.away && pen.away(p) > 95) o.far = 1;
      return bird(pen, frame(p, yaw, 1), o);
    };
    var pose = function () { var Mq = MQ(); return Mq ? Mq.merge.apply(Mq, arguments) : {}; };
    /* Steam (or smoke): soft puffs going up and apart. */
    var steam = function (pen, p, t, n, size, up, c, a, seed) {
      for (var i = 0; i < n; i++) {
        var u = mod(t / up + i / n + (seed || 0), 1), r = size * (0.5 + u * 1.5);
        pen.part(frame([p[0] + Math.sin(i * 2.4 + t * 0.4) * size * u * 1.6, p[1] + u * up * 2.2, p[2] + Math.cos(i * 1.7 + t * 0.3) * size * u * 1.2], i, 1), 'sph', [0, 0, 0], [r, r * 0.8, r], c || '#ffffff', { a: (a || 0.2) * Math.sin(Math.PI * Math.min(1, u * 1.15 + 0.05)) });
      }
    };
    /* Water (or snow) thrown up: ``k`` 0..1 through it. */
    var burst = function (pen, p, k, n, size, c, seed) {
      if (k <= 0 || k >= 1) return;
      for (var i = 0; i < n; i++) {
        var a = hash(i * 3.1 + (seed || 0)) * TAU, v = 0.35 + hash(i * 7.7 + (seed || 0)) * 0.65, w = size * 0.16 * (1.3 - k) * (0.6 + v);
        pen.part(frame([p[0] + Math.sin(a) * size * v * k * 1.3, p[1] + size * (2.6 * v + 0.6) * k * (1 - k) * 2, p[2] + Math.cos(a) * size * v * k * 1.3], a, 1), 'box', [0, 0, 0], [w, w, w], c || '#ffffff', { a: 1 - k * k });
      }
    };
    /* Fast asleep. */
    var zeds = function (pen, p, t, yaw) {
      for (var i = 0; i < 3; i++) {
        var u = mod(t * 0.28 + i / 3, 1), s = 0.3 + u * 0.5, f = child(frame([p[0] + Math.sin(u * 5 + i) * 0.3, p[1] + u * 2.6, p[2]], yaw || 0, 1), [0, 0, 0], 0, 0, Math.sin(u * 6) * 0.2, s), o = { a: 1 - u };
        pen.part(f, 'box', [0, 0.5, 0], [1, 0.2, 0.1], WHITE, o); pen.part(f, 'box', [0, -0.5, 0], [1, 0.2, 0.1], WHITE, o);
        pen.part(f, 'box', [0, 0, 0], [1.2, 0.2, 0.1], WHITE, { a: 1 - u, rz: 0.84 });
      }
    };
    var fish = function (pen, f, c) { pen.part(f, 'box', [0, 0, 0], [0.24, 0.42, 1.1], c || '#9ac4de'); pen.part(f, 'box', [0, 0, -0.7], [0.12, 0.6, 0.36], c || '#9ac4de'); pen.part(f, 'box', [0.13, 0.06, 0.36], [0.02, 0.12, 0.12], INK); };

    // ------------------------------------------------ up by chair, down by belly
    /* Six penguins who have discovered winter sports: up on the chairlift,
       over the crag, down the chute on their fronts, off the end, into the
       pool, out of it, and round again. */
    scene('pgn_lift', 170, function (at, spec, ctx) {
      var X = -104, GAP = 7.25, N = 6, LOOP = GAP * N, HALF = LOOP / 2, HANG = 7.5;
      var over = [[-106.6, 22.6, -87], [-108, 22.6, -82], [-128, 22.6, -83.4], [-136, 22.6, -81], [-139, 22.6, -77]], L1 = length(over);
      var run = [[-139, 22.7, -76], [-139, 3.75, 26], [-135, 3.05, 33], [-130, 3.05, 38], [-127, 2.05, 44], [-122, 2.05, 50], [-119, 1.05, 55], [-116.4, 1.05, 60.4]], L2 = length(run);
      var home = [[-104.6, 0, 63.6], [-106.6, 0, 53.4]], L3 = length(home);
      var whee = beat(GAP, -HALF - 7.9), plop = beat(GAP, -HALF - 16.4), wet = 9;
      var chair = function (s) {                              // where a chair is, ``s`` of the way round
        var e = 0.014, a, k = s < 0.5 ? s * 2 : 2 - s * 2, x = s < 0.5 ? -2.6 : 2.6, z = lerp(52, -88, k);
        if (Math.abs(s - 0.5) < e) { a = (s - 0.5) / e; x = 2.6 * a; z = -88 - 2.6 * Math.cos(a * Math.PI / 2); }
        else if (s < e || s > 1 - e) { a = (s < e ? s : s - 1) / e; x = -2.6 * a; z = 52 + 2.6 * Math.cos(a * Math.PI / 2); }
        return [X + x, lerp(10.2, 32.8, k), z];
      };
      return {
        update: function (dt, t) {
          wet += dt;
          if (whee(t)) hear(ctx, 'pgn_whoosh', at(-139, 14, -30), 0.5, 60);
          if (plop(t)) { wet = 0; hear(ctx, 'pgn_splash', at(-110, 1, 71), 0.7, 60); }
        },
        draw: function (pen, t) {
          var i, s, p;
          for (s = -1; s <= 1; s += 2) pen.rod(at(X + s * 2.6, 10.2, 52), at(X + s * 2.6, 32.8, -88), 0.16, '#2c3142', null, 'box');
          [[10.2, 52], [32.8, -88]].forEach(function (w) {
            var f = frame(at(X, w[0], w[1]), t * 2.1, 1);
            pen.part(f, 'cyl', [0, 0, 0], [5.2, 0.4, 5.2], '#ffc81e'); pen.part(f, 'box', [0, 0.24, 0], [4.6, 0.12, 0.5], '#2c3142'); pen.part(f, 'box', [0, 0.24, 0], [0.5, 0.12, 4.6], '#2c3142');
          });
          for (i = 0; i < N; i++) {
            var u = mod(t + i * GAP, LOOP), c = chair(u / LOOP), up = u < HALF, sway = Math.sin(t * 1.3 + i) * 0.04;
            var f = child(frame(at(c[0], c[1], c[2]), up ? Math.PI : 0, 1), [0, 0, 0], sway, 0, sway);
            pen.part(f, 'box', [0, -HANG / 2 + 0.6, -0.9], [0.2, HANG - 1, 0.2], '#dfe6ee');
            pen.part(f, 'box', [0, -HANG, 0], [2.6, 0.3, 1.8], [RED, YELLOW, '#14b8b0'][i % 3]); pen.part(f, 'box', [0, -HANG + 1.2, -0.9], [2.6, 2.2, 0.24], [RED, YELLOW, '#14b8b0'][i % 3]);
            if (up) { bird(pen, child(f, [0, -HANG + 0.15, 0.1]), dressed(i + 1, { t: t, sit: 1, flap: 0.12, far: pen.away && pen.away(f.p) > 95 })); continue; }
            var v = u - HALF, a, d, k;
            if (v < 0.5) pg(pen, at(-106.6, lerp(25.3, 22.6, v * v * 4), -87.6), Math.PI, dressed(i + 1, { t: t, flap: 1 }));
            else if (v < 7.9) { d = (v - 0.5) / 7.4 * L1; a = along(over, d); pg(pen, at(a.p[0], a.p[1], a.p[2]), a.yaw, dressed(i + 1, { t: t, step: d, flap: v > 7.2 ? 0.8 : 0 })); }
            else if (v < 15.5) {
              k = (v - 7.9) / 7.6; d = L2 * (0.5 * k + 0.5 * k * k); a = along(run, d); p = at(a.p[0], a.p[1], a.p[2]);
              bird(pen, child(frame(p, a.yaw, 1), [0, 0, 0], -a.pitch, 0, 0), dressed(i + 1, { t: t, belly: 1, far: pen.away && pen.away(p) > 95 }));
              for (s = 0; s < 4; s++) pen.part(frame([p[0] - Math.sin(a.yaw) * (1.6 + s), p[1] + 0.3 + hash(s + Math.floor(t * 20)) * 0.8, p[2] - Math.cos(a.yaw) * (1.6 + s)], t * 9 + s, 1), 'box', [hash(s * 3 + Math.floor(t * 20)) * 2 - 1, 0, 0], [0.3, 0.3, 0.3], WHITE, { a: 0.8 - s * 0.18 });
            } else if (v < 16.4) {
              k = (v - 15.5) / 0.9;
              bird(pen, child(frame(at(lerp(-116.4, -111, k), 1.05 + 4 * 3.6 * k * (1 - k), lerp(60.4, 70, k)), 0.5, 1), [0, 0, 0], (k - 0.4) * 1.5, 0, 0), dressed(i + 1, { t: t, belly: 1, flap: 1 }));
            } else if (v < 18) { k = (v - 16.4) / 1.6; pg(pen, at(lerp(-111, -105.4, k), -0.5 + Math.sin(v * 9) * 0.14, lerp(70, 66, k)), 2.2, dressed(i + 1, { t: t, flap: 0.6 })); }
            else if (v < 18.6) { k = (v - 18) / 0.6; pg(pen, at(lerp(-105.4, -104.6, k), lerp(-0.5, 0, k) + 4 * 2.6 * k * (1 - k), lerp(66, 63.6, k)), Math.PI, dressed(i + 1, { t: t, flap: 1 })); }
            else if (v < 20.8) { d = (v - 18.6) / 2.2 * L3; a = along(home, d); pg(pen, at(a.p[0], a.p[1], a.p[2]), a.yaw, dressed(i + 1, { t: t, step: d })); }
            else pg(pen, at(-106.6, 0, 53.4), Math.PI, dressed(i + 1, { t: t, nod: -0.4, look: 0, hop: Math.max(0, Math.sin(v * 7)) * 0.3 }));
          }
          burst(pen, at(-111, 1.2, 70), wet / 1.1, 18, 3.4, '#bff4ff');
        }
      };
    });

    // ------------------------------------------------ the creche
    /* The lesson (fish: how to hold one), the chick on its duck in the pool,
       one fast asleep in the nursery. */
    scene('pgn_creche', 40, function (at) {
      return function (pen, t) {
        var i, T = mod(t, 9), up = T > 3 && T < 5.4 ? 1 : 0, g;
        g = pg(pen, at(-102.8, 0, 95), Math.PI, dressed(4, { t: t, look: Math.sin(t * 0.8) * 0.4, flap: up * 0.5, honk: up }));
        fish(pen, child(g.body, [-1.5, 2.2 + up * 1.2, 0.5], 0, 0.6, 0.4 * up));
        for (i = 0; i < 4; i++) {
          var late = clamp((T - 5.4 - i * 0.32) / 0.5, 0, 1), sleepy = i === 3;
          pg(pen, at(-106.2 + i * 2.1, 0, 90.8 + (i % 2) * 0.5), 0.1 * (1.5 - i), { t: t, chick: 1, seed: i * 2.3, hop: sleepy ? 0 : Math.sin(late * Math.PI) * 1.6, flap: late > 0 && late < 1 && !sleepy ? 1 : 0, shut: sleepy, nod: sleepy ? 0.4 : 0, look: 0, hat: i === 1 ? 'beanie' : null });
          if (sleepy) zeds(pen, at(-106.2 + i * 2.1, 2.4, 91.2), t, 0);
        }
        // round and round on the duck
        var a = t * 0.35, p = at(-110 + Math.sin(a) * 4.8, 1.5 + Math.sin(t * 2.2) * 0.08, 72 + Math.cos(a) * 4.8);
        if (mod(t + 3, 43.5) < 40) {
          var d = child(frame(p, a + Math.PI / 2, 1), [0, 0, 0], Math.sin(t * 1.7) * 0.05, 0, Math.sin(t * 2.1) * 0.06);
          [[0, 1.1, 2.6, 0.7], [0, -1.1, 2.6, 0.7], [1.1, 0, 0.7, 1.6], [-1.1, 0, 0.7, 1.6]].forEach(function (b) { pen.part(d, 'box', [b[0], 0, b[1]], [b[2], 0.66, b[3]], YELLOW); });
          pen.part(d, 'box', [0, 0.9, 1.5], [0.9, 0.9, 0.9], YELLOW); pen.part(d, 'box', [0, 0.8, 2.1], [0.5, 0.24, 0.5], ORANGE);
          bird(pen, child(d, [0, -0.5, 0]), { t: t, chick: 1, seed: 7, flap: 0.3, hat: 'goggles' });
        }
        pg(pen, at(-119, 0, 91.6), 1.2, { t: t, chick: 1, sit: 1, shut: 1, nod: 0.5, seed: 3 }); zeds(pen, at(-119, 2.2, 91.6), t + 1, 1.5);
        pg(pen, at(-121.6, 0, 89), 1.0, { t: t, chick: 1, sit: 1, seed: 11 });
      };
    });
    /* The bell: still, until it is not. */
    scene('pgn_bell', 20, function (at, spec, ctx) {
      var amp = 0.03;
      return {
        update: function (dt) { var ph = phase(ctx); amp = approach(amp, ph === 'warn' ? 0.75 : (ph === 'on' ? 0.3 : 0.03), 2.4, dt); },
        draw: function (pen, t) {
          var a = Math.sin(t * 5.2) * amp, f = child(frame(at(-90.6, 9.9, 94), 0, 1), [0, 0, 0], 0, 0, a), g = { m: 'metal' };
          pen.part(f, 'box', [0, -0.3, 0], [0.5, 0.8, 0.5], '#2c3142'); pen.part(f, 'cyl', [0, -1.0, 0], [1.3, 0.7, 1.3], GOLD, g); pen.part(f, 'cyl', [0, -2.1, 0], [2.3, 1.7, 2.3], GOLD, g); pen.part(f, 'cyl', [0, -3.2, 0], [3.1, 0.6, 3.1], GOLD, g);
          pen.part(child(f, [0, -1.6, 0], 0, 0, -a * 1.7), 'box', [0, -1.5, 0], [0.5, 0.9, 0.5], '#2c3142');
          var hand = at(-88.3, 3.4 + Math.sin(t * 5.2) * amp * 1.6, 95.4);
          pen.rod(point(f, [1.5, -3.2, 0]), hand, 0.14, '#e8d8b0', null, 'box');
          pg(pen, at(-88, 0, 96), 4.0, dressed(6, { t: t, hop: amp > 0.2 ? Math.max(0, Math.sin(t * 5.2)) : 0, flap: amp > 0.2 ? 0.8 : 0, reach: amp > 0.2 ? -1.6 : -0.9, honk: amp > 0.5 }));
          if (amp > 0.2) for (var i = 0; i < 3; i++) { var u = mod(t * 1.4 + i / 3, 1); pen.part(frame(at(-90.6, 7.8, 94), 0, 1), 'torus', [0, 0, 0], [4 + u * 14, 1.2, 4 + u * 14], YELLOW, { m: 'neon', a: 0.35 * (1 - u) }); }
        }
      };
    });

    // ------------------------------------------------ the sea
    /* Off the floes: a run, a dive, a breath, and up again like a cork. */
    scene('pgn_floes', 160, function (at) {
      var F = [[-70, 116, 18, 10, 0.7], [-16, 117, 16, 11, 0.8], [40, 117, 17, 10, 0.9], [96, 117, 15, 11, 1.0], [-128, 118, 16, 11, 0.7]];
      return function (pen, t) {
        F.forEach(function (f, n) {
          for (var i = 0; i < 3; i++) {
            var T = mod(t + n * 2.9 + i * 3.1, 11), x = f[0] - f[2] * 0.28 + i * f[2] * 0.27, z0 = f[1] + 1, z1 = f[1] - f[3] / 2 + 0.6, y = f[4], o = dressed(n * 3 + i, { t: t, seed: n * 5 + i }), k;
            if (T < 5) pg(pen, at(x, y, z0), Math.sin(n + i) * 2, o);
            else if (T < 6) { k = T - 5; o.step = k * 5; pg(pen, at(x, y, lerp(z0, z1, k)), Math.PI, o); }
            else if (T < 6.8) { k = (T - 6) / 0.8; o.belly = 1; bird(pen, child(frame(at(x, y + 4 * 1.8 * k * (1 - k) - k * k * 2.6, lerp(z1, z1 - 5, k)), Math.PI, 1), [0, 0, 0], (k - 0.3) * 1.5, 0, 0), o); }
            else if (T > 9.4 && T < 10.2) { k = (T - 9.4) / 0.8; o.flap = 1; pg(pen, at(x, lerp(-3, y, k) + 4 * 2.4 * k * (1 - k), lerp(z1 - 3, z0, k)), 0, o); }
            else if (T >= 10.2) { o.flap = 0.5; pg(pen, at(x, y, z0), 0, o); }
            burst(pen, at(x, -0.5, z1 - 5), (T - 6.8) / 0.9, 12, 2.4, WHITE, i); burst(pen, at(x, -0.5, z1 - 3), (T - 9.4) / 0.8, 10, 2, WHITE, i + 4);
          }
        });
      };
    });
    /* What lives under them: a fin going by, and then all of it. */
    scene('pgn_orca', 260, function (at, spec, ctx) {
      var due = beat(28, 0), P = 28;
      return {
        update: function (dt, t) { if (due(t)) hear(ctx, 'pgn_whale', at(20, 2, 146), 1, 170); },
        draw: function (pen, t) {
          var T = mod(t, P), n = Math.floor(t / P), side = n % 2 ? -1 : 1, x0 = -side * 22 + 12, k, f;
          var whale = function (f) {
            pen.part(f, 'box', [0, 0, 0], [5, 4.8, 9], '#14161e'); pen.part(f, 'box', [0, -0.2, 5.6], [4, 3.8, 3.4], '#14161e'); pen.part(f, 'box', [0, -0.6, 7.8], [2.8, 2.4, 1.6], '#14161e');
            pen.part(f, 'box', [0, 0.3, -6], [3.6, 3.4, 4], '#14161e'); pen.part(f, 'box', [0, 0.5, -9], [1.9, 1.9, 3], '#14161e');
            pen.part(f, 'box', [0, -2, 1], [4.2, 1.2, 12], '#fbfbf6'); pen.part(f, 'box', [0, 0.3, -2.4], [5.2, 2.2, 2.6], '#8a94a8');
            for (var s = -1; s <= 1; s += 2) { pen.part(f, 'box', [s * 2.1, 0.7, 5.4], [0.3, 1.1, 2.0], '#fbfbf6'); pen.part(child(f, [s * 2.4, -1.4, 2.6], 0.3, 0, s * 0.6), 'box', [s * 1.6, 0, -0.8], [3.4, 0.5, 2.2], '#14161e'); pen.part(child(f, [0, 0.5, -10.4], Math.sin(t * 9) * 0.3, s * 0.4, 0), 'box', [s * 1.8, 0, -0.8], [3.6, 0.5, 1.8], '#14161e'); }
            pen.part(child(f, [0, 2.2, 0], -0.25, 0, 0), 'box', [0, 2.2, -0.4], [0.5, 4.6, 2.2], '#14161e');
          };
          if (T < 2.9) {
            k = T / 2.9; f = child(frame(at(x0 + side * 34 * k, -6 + 4 * 21 * k * (1 - k), 146), side * Math.PI / 2, 1), [0, 0, 0], (k - 0.5) * 2.0, 0, (k - 0.5) * 1.6);
            whale(f);
          } else if (T > 14) {
            k = (T - 14) / 14; x0 = lerp(12 + side * 60, -(-side) * -22 * 1 + 12, k);
            pen.part(child(frame(at(x0, -1.4 + Math.sin(T * 0.9) * 0.8, 140 + Math.sin(T * 0.4) * 6), -side * Math.PI / 2, 1), [0, 0, 0], -0.25, 0, 0), 'box', [0, 1.8, 0], [0.5, 4.6, 2.2], '#14161e');
          }
          burst(pen, at(-side * 22 + 12 + side * 2, -0.4, 146), T / 1.3, 22, 7, WHITE); burst(pen, at(12 + side * 12, -0.4, 146), (T - 2.5) / 1.8, 34, 11, WHITE, 9);
        }
      };
    });
    /* The ice fisher, and who gets the fish. */
    scene('pgn_seal', 30, function (at, spec, ctx) {
      var y = spec.y0 || 1.2;
      return function (pen, t) {
        var T = mod(t, 14), bite = T > 8 && T < 9.2, up = smooth(clamp((T - 8.2) / 0.7, 0, 1)) * (1 - smooth(clamp((T - 12) / 1.2, 0, 1))), peek = smooth(clamp(Math.sin(clamp(T - 2, 0, 3) / 3 * Math.PI) * 1.2, 0, 1)) * 0.5;
        var b = pg(pen, at(-57, y + 1.1, 101.4), 0, dressed(9, { t: t, sit: 1, look: up > 0.5 ? 0.2 : Math.sin(t * 0.6) * 0.7, flap: up > 0.6 ? 1 : 0, honk: up > 0.6, reach: -0.8 }));
        pen.part(frame(at(-57, y + 0.55, 101.2), 0, 1), 'box', [0, 0, 0], [2.6, 1.1, 2.0], '#2a78f0'); pen.part(frame(at(-57, y + 1.12, 101.2), 0, 1), 'box', [0, 0, 0], [2.8, 0.24, 2.2], WHITE);
        var tip = point(b.body, [-0.9, 4.2 - (bite ? 0.6 : 0), 5.2]), drop = at(-57.9, -0.6, 108.2);
        pen.rod(point(b.body, [-1.0, 1.6, 0.4]), tip, 0.14, '#b8824e', null, 'box');
        if (up < 0.3) { pen.rod(tip, drop, 0.05, WHITE, null, 'box'); pen.part(frame(at(-57.9, -0.5 + Math.sin(t * 3) * 0.08 - (bite ? 0.4 : 0), 108.2), 0, 1), 'box', [0, 0, 0], [0.4, 0.5, 0.4], RED); }
        var h = Math.max(up, peek), f = frame(at(-58, -5.4 + h * 5.4, 109.4), Math.PI, 1);
        if (h > 0.02) {
          pen.part(f, 'box', [0, 1.6, 0], [2.3, 3.2, 2.2], '#7a8498'); pen.part(f, 'box', [0, 1.3, 1.0], [1.7, 2.6, 0.4], '#a8b2c4');
          var q = child(f, [0, 3.2, 0.1], Math.sin(t * 2) * 0.06 - up * 0.3, Math.sin(t * 0.9) * 0.2, 0);
          pen.part(q, 'box', [0, 0.7, 0], [1.7, 1.5, 1.7], '#7a8498'); pen.part(q, 'box', [0, 0.45, 1.0], [1.1, 0.8, 0.7], '#a8b2c4'); pen.part(q, 'box', [0, 0.72, 1.36], [0.4, 0.3, 0.16], INK);
          for (var s = -1; s <= 1; s += 2) { pen.part(q, 'box', [s * 0.5, 0.98, 0.84], [0.28, 0.34, 0.1], INK); pen.part(q, 'box', [s * 0.8, 0.4, 1.2], [0.7, 0.04, 0.04], WHITE); pen.part(child(f, [s * 1.1, 1.4, 0.5], 0, 0, s * (0.5 + up * Math.sin(t * 9) * 0.5)), 'box', [s * 0.7, 0, 0], [1.5, 0.3, 0.9], '#5e687c'); }
          if (up > 0.2) fish(pen, child(q, [0, 1.7 + Math.abs(Math.sin(t * 4)) * 0.9, 1.3], Math.sin(t * 6) * 0.4, Math.PI / 2, 0));
        }
        burst(pen, at(-58, -0.5, 109.4), (T - 8.2) / 0.9, 14, 2.4, WHITE);
      };
    });
    /* Nine miles off and no nearer since Tuesday: the relief ship. */
    scene('pgn_ship', 700, function (at) {
      return function (pen, t) {
        var T = mod(t, 20), go = smooth(clamp(T / 8, 0, 1)) - smooth(clamp((T - 9) / 9, 0, 1)), f = child(frame(at(-250 + go * 9, -0.6, 400), 1.35, 1), [0, 0, 0], Math.sin(T * 7) * 0.006 * (go > 0.95 ? 4 : 1), 0, Math.sin(t * 0.5) * 0.02);
        pen.part(f, 'box', [0, 4, 0], [16, 9, 64], RED); pen.part(f, 'box', [0, 5.4, 36], [10, 7, 9], RED); pen.part(f, 'box', [0, 8.2, 2], [16.4, 1, 68], WHITE); pen.part(f, 'box', [0, 14, -18], [13, 12, 18], WHITE);
        pen.part(f, 'box', [0, 18, -8.8], [12, 2, 0.6], '#2c3142'); pen.part(f, 'box', [0, 23, -20], [6, 8, 6], ORANGE); pen.part(f, 'box', [0, 26, -20], [6.2, 2, 6.2], '#2c3142');
        pen.part(f, 'box', [0, 18, 16], [1, 20, 1], YELLOW); pen.part(f, 'box', [0, 26, 22], [0.8, 0.8, 16], YELLOW); pen.part(f, 'box', [0, 29, 16], [1.6, 1.6, 1.6], mod(t, 2) < 0.3 ? '#ffffff' : RED, { m: 'neon' });
        steam(pen, point(f, [0, 28, -20]), t, 7, 9, 9, '#5c667a', 0.3);
      };
    });
    /* Skuas: brown, hungry, and one of them has somebody's hat. */
    scene('pgn_skuas', 130, function (at) {
      return function (pen, t) {
        for (var i = 0; i < 4; i++) {
          var w = 0.24 + i * 0.03, a = -t * w + i * 1.7, r = 26 + i * 9, p = at(-34 + Math.sin(a) * r, 38 + i * 4 + Math.sin(t * 0.5 + i) * 3, 34 + Math.cos(a) * r * 0.8);
          var glide = Math.sin(t * 0.7 + i * 2) > 0.2, flap = glide ? Math.sin(t * 1.3 + i) * 0.08 : Math.sin(t * 9 + i) * 0.55, f = child(frame(p, a - Math.PI / 2, 1.3), [0, 0, 0], 0, 0, 0.3);
          pen.part(f, 'box', [0, 0, 0], [0.8, 0.7, 2.2], '#6a5242'); pen.part(f, 'box', [0, 0.16, 1.4], [0.6, 0.6, 0.8], '#7a6250'); pen.part(f, 'box', [0, 0.06, 1.95], [0.22, 0.2, 0.4], INK); pen.part(f, 'box', [0, 0, -1.5], [0.7, 0.16, 1.0], '#54402f');
          for (var s = -1; s <= 1; s += 2) { var v = child(f, [s * 0.4, 0.2, 0.2], 0, 0, s * flap); pen.part(v, 'box', [s * 1.1, 0, 0], [2.2, 0.14, 1.2], '#6a5242'); var q = child(v, [s * 2.2, 0, 0], 0, -s * 0.3, s * flap * 0.7); pen.part(q, 'box', [s * 1.0, 0, -0.1], [2.0, 0.12, 0.9], '#54402f'); pen.part(q, 'box', [s * 0.7, 0.02, 0], [0.7, 0.13, 0.5], '#e8dcc8'); }
          if (i === 1) { var h = child(f, [0, -0.8, 0.9], Math.sin(t * 2) * 0.2, 0, 0, 0.8); pen.part(h, 'box', [0, 0, 0], [1.4, 0.7, 1.3], PINK); pen.part(h, 'box', [0, -0.4, 0], [1.5, 0.3, 1.4], WHITE); pen.part(h, 'box', [0, 0.5, 0], [0.5, 0.5, 0.5], WHITE); }
        }
      };
    });

    // ------------------------------------------------ on the snow
    /* The bonspiel under the mess hall: a stone, two who sweep as though the
       herring depended on it, one who points. */
    scene('pgn_curlers', 30, function (at, spec, ctx) {
      var hush = beat(16, -2.2);
      return {
        update: function (dt, t) { if (hush(t)) hear(ctx, 'pgn_sweep', at(0, 1, -14), 0.8, 45); },
        draw: function (pen, t) {
          var T = mod(t, 16), n = Math.floor(t / 16) % 2, end = [12.2, 14.6][n], k = clamp((T - 1.6) / 6.4, 0, 1), x = lerp(-16.6, end, 1 - Math.pow(1 - k, 2.2)), z = -14.9 + Math.sin(k * 2) * 0.5, go = T > 1.6 && T < 7.6, y = 0.14;
          var s = frame(at(x, y, z), t * (go ? 1.4 : 0) + (go ? 0 : n), 1);
          if (T < 15) { pen.part(s, 'cyl', [0, 0.5, 0], [1.9, 0.8, 1.9], '#8a94a4'); pen.part(s, 'cyl', [0, 0.5, 0], [1.96, 0.24, 1.96], '#dfe6ee'); pen.part(s, 'cyl', [0, 0.96, 0], [1.3, 0.2, 1.3], YELLOW); pen.part(s, 'box', [0, 1.2, 0], [0.9, 0.2, 0.24], YELLOW); }
          for (var i = 0; i < 2; i++) {                       // the sweepers, going backwards in front of it
            var side = i ? 1 : -1, bx = T < 15 ? x + 3.1 : lerp(end + 3.1, -13.4, (T - 15)), g = pg(pen, at(bx, y, z + side * 2.0), go ? -Math.PI / 2 - side * 0.5 : (T < 15 ? -Math.PI / 2 : -Math.PI / 2), dressed(2 + i * 5, { t: t, step: go ? -x : (T > 15 ? T * 16 : undefined), nod: go ? 0.35 : 0, reach: -0.9, flap: T > 8 && T < 10 && i === n ? 1 : 0, honk: T > 8 && T < 10 }));
            var br = child(g.body, [-side * 0.5, 1.5, 0.9], 0.75, go ? Math.sin(t * 22 + i) * 0.35 : 0, 0);
            pen.part(br, 'box', [0, -0.3, 0.2], [0.14, 3.0, 0.14], '#dfe6ee'); pen.part(br, 'box', [0, -1.8, 0.2], [1.1, 0.3, 0.5], side > 0 ? RED : '#2a78f0');
          }
          // the skip, behind the far house; the one who threw it, down on a knee
          pg(pen, at(18, y, -14.6), -Math.PI / 2, dressed(13, { t: t, flap: T > 7.6 && T < 10.5 ? 1 : 0, reach: go ? -1.5 : 0, honk: go && Math.sin(t * 2) > 0.3, hop: T > 7.6 && T < 10 ? Math.abs(Math.sin(t * 8)) * 0.7 : 0 }));
          pg(pen, at(lerp(-17.6, -14.6, clamp(T / 1.6, 0, 1) * (T < 12 ? 1 : 0)), y, -15.2), Math.PI / 2, dressed(7, { t: t, belly: T < 6, look: 0 }));
        }
      };
    });
    /* The war at the snow castle (day 212). */
    scene('pgn_snowfight', 40, function (at, spec) {
      var y1 = spec.y1 || 1.2;
      return function (pen, t) {
        var man = at(-29.4, y1, -49.4), i, T, k;
        for (i = 0; i < 3; i++) {
          var px = [-48.8, -39.2, -35.6][i], pz = [-60.8, -60.8, -66][i], from = at(px, 3.6 + 2.6, pz), to = [man[0] + Math.sin(i * 9 + Math.floor((t + i * 1.3) / 3.9)) * 1.6, man[1] + 2 + i * 0.8, man[2] - 1.2];
          T = mod(t + i * 1.3, 3.9); k = (T - 1.0) / 1.3;
          var yaw = toward(from, to), wind = T < 1 ? T : 0;
          pg(pen, at(px, 3.6, pz), yaw, dressed(i * 3 + 2, { t: t, reach: T < 1 ? 1.4 * wind : (T < 1.3 ? -1.9 : 0), hop: T > 1 && T < 1.4 ? 0.5 : 0, flap: 0, honk: T > 2.3 && T < 3, look: 0 }));
          if (k > 0 && k < 1) pen.part(frame([lerp(from[0], to[0], k), lerp(from[1], to[1], k) + 4 * 4.2 * k * (1 - k), lerp(from[2], to[2], k)], t * 6, 1), 'box', [0, 0, 0], [0.8, 0.8, 0.8], WHITE);
          burst(pen, to, (T - 2.3) / 0.8, 12, 1.7, WHITE, i);
        }
        var Mq = MQ(), duck = Math.max(0, Math.sin(t * 1.6)), yw = -2.3;
        if (Mq) {
          var f = frame(man, yw, 1), fr = person(pen, f, pose(Mq.idle(t, 2), { hat: 'beanie', hatColour: ORANGE, kit: ['scarf'], bob: -0.5 * duck, lk: 0.9 * duck, rk: 0.9 * duck, ll: -0.5 * duck, rl: -0.5 * duck, lean: 0.3 * duck, aimL: [0.5, 2.0, 1.4], aimR: [-0.5, 1.5, 1.4], t: t }));
          if (fr) { var tray = child(f, [0, 4.1 - duck * 0.7, 1.9], -0.15, 0, Math.sin(t * 9) * 0.03); pen.part(tray, 'box', [0, 0, 0], [3.4, 2.6, 0.2], RED); pen.part(tray, 'box', [0, 0, 0.12], [2.8, 2.0, 0.06], '#ff6a5a'); pen.part(tray, 'box', [0.6, 0.3, 0.2], [0.9, 0.8, 0.2], WHITE); }
        }
      };
    });
    /* On parade: somebody has to inspect the snowmen. */
    scene('pgn_sergeant', 30, function (at, spec) {
      var way = spec.beat_path || [at(-120, 2.4, -25), at(-104, 2.4, -25)];
      return function (pen, t) {
        var s = PP.tour ? PP.tour([{ p: way[0], dwell: 2.2, face: Math.PI }, { p: [(way[0][0] + way[1][0]) / 2, way[0][1], way[0][2]], dwell: 2.6, face: Math.PI }, { p: way[1], dwell: 2.2, face: Math.PI }], t, 4.2) : { p: way[0], yaw: 0, s: 0 };
        var g = pg(pen, s.p, s.yaw, { t: t, seed: 2, hat: 'captain', s: 1.12, step: s.moving ? s.s : undefined, look: s.moving ? 0 : Math.sin(t * 0.9) * 0.9, honk: !s.moving && Math.sin(t * 1.3) > 0.5, reach: 0.2 });
        pen.part(child(g.body, [-1.1, 1.3, 0.2], 1.2, 0, 0), 'box', [0, 0, 0], [0.16, 2.4, 0.16], '#8a5a34');
      };
    });
    /* Penguhenge: round they go, lanterns and all. */
    scene('pgn_henge', 40, function (at, spec, ctx) {
      var glow = 0;
      return {
        update: function (dt) { glow = approach(glow, phase(ctx) === 'on' ? 1 : 0, 0.8, dt); },
        draw: function (pen, t) {
          for (var i = 0; i < 6; i++) {
            var a = t * 0.16 + i * TAU / 6, r = 7.4, halt = glow > 0.4, p = at(124 + Math.sin(a) * r, 6, -96 + Math.cos(a) * r);
            var g = pg(pen, p, halt ? a + Math.PI : a + Math.PI / 2, { t: t, seed: i, hat: 'hood', hatC: ['#5a3a8a', '#3a4a9a', '#7a3a7a'][i % 3], step: halt ? undefined : t * 0.16 * r, look: 0, nod: halt ? -0.5 : 0.15, flap: halt ? 0.5 : 0, reach: -1.1 });
            var l = child(g.body, [0.9, 1.3, 1.1]); pen.part(l, 'box', [0, 0, 0], [0.5, 0.7, 0.5], WARM, { m: 'neon' }); pen.part(l, 'box', [0, 0.45, 0], [0.64, 0.2, 0.64], '#2c3142');
          }
          for (i = 0; i < 5; i++) { var u = mod(t * 0.12 + i / 5, 1); pen.part(frame(at(124, 8.4 + u * 26, -96), t * 0.4 + i, 1), 'box', [0, 0, 0], [0.5 + 2.2 * u, 0.3, 0.5 + 2.2 * u], GLOW, { m: 'neon', a: (0.25 + 0.5 * glow) * (1 - u) }); }
          pen.part(frame(at(124, 30, -96), t * 0.1, 1), 'box', [0, 0, 0], [1.6 + glow * 2, 46, 1.6 + glow * 2], GLOW, { m: 'neon', a: 0.05 + 0.25 * glow });
        }
      };
    });
    /* The warm pools: never without somebody in them. */
    scene('pgn_bathers', 60, function (at) {
      var P = [[139, 6.1, -53], [135, 4.3, -38], [135, 2.5, -24.5], [134, 1.7, 1]];
      return function (pen, t) {
        P.forEach(function (p, n) { steam(pen, at(p[0] - 4, p[1], p[2]), t, 4, 2.6, 5, WHITE, 0.16, n * 0.3); steam(pen, at(p[0] + 4, p[1], p[2] + 1), t, 4, 2.4, 5.4, WHITE, 0.16, n * 0.3 + 0.5); });
        var Mq = MQ();
        if (Mq) {
          person(pen, frame(at(133.6, 5.1, -56.4), 0.5, 1), pose(Mq.sip ? Mq.sip(t, 3, -1) : {}, { sit: 'ground', hat: 'sunhat', kit: ['sunnies'], hold: 'cocktail', nod: -0.2, aimL: [1.9, 1.7, -0.4], t: t }));
          person(pen, frame(at(140.4, 3.3, -40.6), 3.6, 1), pose(Mq.talk ? Mq.talk(t, 5, 1) : {}, { sit: 'ground', hat: 'swimcap', t: t }));
        }
        [[142.6, 5.3, -50, 3.9, 0], [137.8, 3.6, -35.6, 2.6, 3], [132, 3.5, -36, 1.6, 10], [131, 1.8, -23.4, 2.2, 13], [138.6, 1.8, -26, 4.4, 6]].forEach(function (b, i) {
          var g = pg(pen, at(b[0], b[1] + Math.sin(t * 1.4 + i) * 0.1, b[2]), b[3], { t: t, seed: i * 2, shut: i % 2 === 0, nod: -0.15, look: Math.sin(t * 0.4 + i) * 0.3, scarf: null });
          pen.part(g.head, 'box', [0, 1.02, 0], [1.2, 0.24, 1.1], [WHITE, '#ffb0c8', '#a8f0ea', WHITE, '#ffe06a'][i]); pen.part(g.head, 'box', [0, 1.2, 0], [0.9, 0.2, 0.8], WHITE);
        });
        var u = mod(t * 0.3, TAU), f = child(frame(at(134 + Math.sin(u) * 4.6, 1.65, 1 + Math.cos(u) * 3), u + 1.6, 1), [0, 0, 0], 0, 0, Math.sin(t * 2) * 0.06);
        pen.part(f, 'box', [0, 0.2, 0], [2.6, 0.6, 2.6], PINK); bird(pen, child(f, [0, 0.3, 0]), { t: t, chick: 1, sit: 1, hat: 'shades', seed: 4 });
      };
    });

    // ------------------------------------------------ on the roofs and over them
    scene('pgn_turbines', 60, function (at, spec) {
      var hubs = spec.hubs_path || [], tips = [RED, YELLOW, '#14b8b0'];
      return function (pen, t) {
        hubs.forEach(function (h, n) {
          var f = frame(h, 0.25 + Math.sin(t * 0.05 + n) * 0.12, 1);
          pen.part(f, 'box', [0, 0, -1.4], [2.2, 2.2, 5.0], WHITE); pen.part(f, 'box', [0, 0, -3.95], [2.24, 2.24, 0.3], tips[n % 3]); pen.part(f, 'box', [0, 1.5, -2.6], [0.4, 0.8, 0.4], mod(t + n * 0.4, 1.6) < 0.2 ? '#ffffff' : RED, { m: 'neon' });
          var r = child(f, [0, 0, 1.5], 0, 0, t * (1.5 + n * 0.2) + n); pen.part(r, 'box', [0, 0, 0], [1.6, 1.6, 1.0], tips[n % 3]);
          for (var b = 0; b < 3; b++) { var q = child(r, [0, 0, 0.1], 0, 0, b * TAU / 3); pen.part(child(q, [0, 0, 0], 0, 0.22, 0), 'box', [0, 6.0, 0], [1.5, 11.0, 0.3], WHITE); pen.part(child(q, [0, 0, 0], 0, 0.22, 0), 'box', [0, 12.0, 0], [1.1, 1.6, 0.34], tips[n % 3]); }
        });
      };
    });
    /* The big 0: its bulbs chase, and somebody leans out through it. */
    scene('pgn_zero', 30, function (at, spec, ctx) {
      var ring = [], i;
      for (i = 0; i < 6; i++) ring.push([-3.8, 3.4 + i * 1.5]); for (i = 0; i < 6; i++) ring.push([-3.4 + i * 1.36, 12.9]); for (i = 0; i < 6; i++) ring.push([3.8, 11 - i * 1.5]); for (i = 0; i < 6; i++) ring.push([3.4 - i * 1.36, 1.9]);
      return function (pen, t) {
        var hot = phase(ctx) !== 'idle', n = ring.length, step = Math.floor(t * (hot ? 14 : 5));
        ring.forEach(function (q, k) {
          var on = hot ? (k + step) % 2 : (k + step) % 4 < 2;
          for (var s = -1; s <= 1; s += 2) pen.part(frame(at(q[0], 28.6 + q[1], -5.4 + s * 1.1), 0, 1), 'box', [0, 0, 0], [0.9, 0.9, 0.5], on ? '#ffffff' : '#ff5a3a', { m: 'neon' });
        });
        var p = smooth(clamp(Math.sin(t * 0.5) * 2, 0, 1));
        pg(pen, at(0, 28.6 + 3.5, -5.4), 0, dressed(13, { t: t, flap: p, reach: p ? -0.4 : 0, hop: p * Math.abs(Math.sin(t * 5)) * 0.3, honk: p > 0.8 }));
      };
    });
    scene('pgn_radar', 20, function (at) {
      return function (pen, t) {
        var f = frame(at(-66, 25.8, -88), t * 0.5, 1);
        pen.part(f, 'box', [0, 0.3, 0], [1.6, 0.8, 1.6], '#2c3142'); pen.part(f, 'box', [0, 0.9, 0], [9, 0.5, 0.8], '#dfe6ee');
        var d = child(f, [3.2, 1.2, 0], -0.5, 0.3, 0);
        pen.part(d, 'box', [0, 1.8, -0.2], [5.4, 3.4, 0.4], WHITE); for (var i = -1; i <= 1; i++) pen.part(d, 'box', [i * 2.0, 1.8, 0.15], [1.5, 2.8, 0.3], '#c8d2e0'); pen.part(d, 'box', [0, 0.2, 0.2], [5.0, 0.4, 0.8], WHITE); pen.part(d, 'box', [0, 3.5, 0.2], [5.0, 0.4, 0.8], WHITE);
        pen.part(d, 'box', [0, 1.8, 1.2], [0.3, 0.3, 2.2], '#8a4ae8'); pen.part(d, 'box', [0, 1.8, 2.4], [0.7, 0.7, 0.5], RED, { m: 'neon' });
        var b = bird(pen, child(f, [-3.6, 1.15, 0], 0, Math.PI, 0), { t: t, seed: 1, sit: 1, hat: 'goggles', scarf: RED, flap: 0.7, honk: Math.sin(t * 0.8) > 0.6 });
        return b;
      };
    });
    /* A hot tub, minus sixty outside it. */
    scene('pgn_tub', 20, function (at) {
      return function (pen, t) {
        var Mq = MQ(), i;
        if (Mq) person(pen, frame(at(-80.4, 23.4, -15.6), Math.PI / 2, 1), pose(Mq.idle(t, 4), { sit: 'ground', hat: 'cowboy', kit: ['sunnies'], aimL: [1.9, 1.9, -0.5], aimR: [-1.9, 1.9, -0.5], nod: -0.25, t: t }));
        [[-75.6, -17.6, -0.9, 10], [-75.4, -13.0, -2.0, 13], [-79, -11.9, 3.0, 2]].forEach(function (b, n) { pg(pen, at(b[0], 23.0 + Math.sin(t * 1.6 + n * 2) * 0.1, b[1]), b[2], dressed(b[3], { t: t, hat: n === 0 ? 'shades' : undefined, look: 0, nod: -0.1 })); });
        for (i = 0; i < 10; i++) { var u = mod(t * 1.6 + hash(i) * 3, 1); pen.part(frame(at(-78 + (hash(i * 3) - 0.5) * 6.4, 24.55, -15 + (hash(i * 5) - 0.5) * 6.4), 0, 1), 'box', [0, 0, 0], [0.5 * u, 0.1, 0.5 * u], WHITE, { a: 1 - u }); }
        steam(pen, at(-79.6, 24.6, -13.6), t, 5, 2.6, 5, WHITE, 0.2); steam(pen, at(-76.4, 24.6, -16.4), t, 5, 2.6, 5.6, WHITE, 0.2, 0.4);
        var d = frame(at(-77.6 + Math.sin(t * 0.4) * 1.6, 24.6, -14 + Math.cos(t * 0.5) * 1.4), t * 0.6, 0.7); pen.part(d, 'box', [0, 0.3, 0], [1.1, 0.7, 1.4], YELLOW); pen.part(d, 'box', [0, 0.95, 0.5], [0.7, 0.7, 0.7], YELLOW); pen.part(d, 'box', [0, 0.9, 1.0], [0.4, 0.2, 0.4], ORANGE);
      };
    });
    /* The balloon goes up at noon.  Nobody has explained about letting go. */
    scene('pgn_balloon', 110, function (at, spec, ctx) {
      var pop = beat(34, -17);
      return {
        update: function (dt, t) { if (pop(t)) hear(ctx, 'pgn_honk', at(6, 70, -8), 0.7, 110); },
        draw: function (pen, t) {
          var T = mod(t, 34), x = -4, z = -20, y = 28.6, k, r, p;
          if (T < 17) {
            k = smooth(clamp(T / 6, 0, 1)); r = 1.6 + 3.6 * k; var up = T < 6 ? 0 : 0.34 * (T - 6) * (T - 6), sx = Math.sin(T * 0.8) * up * 0.05;
            p = at(x + sx + up * 0.2, y + 4.2 + r / 2 + up, z + up * 0.16);
            pen.part(frame(p, 0, 1), 'sph', [0, 0, 0], [r, r * 1.12, r], WHITE); pen.part(frame(p, 0, 1), 'sph', [0, 0, 0], [r * 1.02, r * 0.24, r * 1.02], RED); pen.part(frame(p, 0, 1), 'box', [0, -r * 0.6, 0], [0.4, 0.5, 0.4], WHITE);
            var b = at(x + up * 0.2 + sx * 0.6, y + up, z + up * 0.16);
            pen.rod([p[0], p[1] - r * 0.6, p[2]], [b[0] - 0.9, b[1] + 3.4, b[2] + 0.3], 0.07, WHITE, null, 'box');
            pg(pen, b, 0.4 + (up > 0 ? T * 0.6 : 0), dressed(1, { t: t, reach: -2.7, flap: up > 0 ? 0.5 : 0, look: up > 0 ? Math.sin(T * 3) : 0, nod: up > 6 ? 0.5 : -0.5, honk: up > 2 }));
          } else if (T < 31) {
            var h0 = 41, w = T - 17, fall = Math.min(h0, w < 1 ? w * w * 3 : 3 + (w - 1) * 3.4); k = fall / h0;
            p = at(x + lerp(8.2, 0, k) + Math.sin(w * 1.2) * 1.4 * (1 - k), y + h0 - fall, z + lerp(6.6, 0, k));
            burst(pen, at(x + 8.2, y + h0 + 6, z + 6.6), w / 0.8, 16, 4, WHITE);
            var g = pg(pen, p, w * 0.9, dressed(1, { t: t, reach: -2.7, nod: 0.3 }));
            if (w > 0.8) { var u = child(frame([p[0], p[1] + 3.2, p[2]], w * 0.9, 1), [-0.9, 0, 0.3], 0, 0, Math.sin(w * 1.2) * 0.15); pen.part(u, 'box', [0, 1.3, 0], [0.12, 2.6, 0.12], '#2c3142'); pen.part(u, 'box', [0, 2.7, 0], [4.4, 0.3, 4.4], RED); pen.part(u, 'box', [0, 3.0, 0], [3.0, 0.4, 3.0], YELLOW); pen.part(u, 'box', [0, 3.3, 0], [1.4, 0.3, 1.4], RED); }
          } else pg(pen, at(x, y, z), 0.3, dressed(1, { t: t, flap: Math.sin(T * 9) > 0 ? 1 : 0, look: Math.sin(T * 5) * 0.6 }));
        }
      };
    });
    /* The pad on the sick bay: two large, extra anchovy. */
    scene('pgn_pizza', 120, function (at, spec, ctx) {
      var due = beat(38, -6);
      return {
        update: function (dt, t) { if (due(t)) hear(ctx, 'pgn_whoosh', at(82, 26, -92), 0.7, 70); },
        draw: function (pen, t) {
          var T = mod(t, 38), A = [230, 70, 210], B = [82, 31, -92], k = T < 8 ? smooth(T / 8) : 1 - smooth(clamp((T - 15) / 9, 0, 1)), low = smooth(clamp((T - 8) / 2, 0, 1)) * (1 - smooth(clamp((T - 12) / 2.4, 0, 1)));
          if (T < 24) {
            var p = at(lerp(A[0], B[0], k), lerp(A[1], B[1], k) - low * 6.6 + Math.sin(t * 2) * 0.2, lerp(A[2], B[2], k)), lean = T < 8 ? 0.3 * Math.sin(T / 8 * Math.PI) : (T > 15 ? -0.3 * clamp((T - 15) / 3, 0, 1) : 0);
            var f = child(frame(p, toward(at(A[0], 0, A[2]), at(B[0], 0, B[2])), 1), [0, 0, 0], lean, 0, 0);
            pen.part(f, 'box', [0, 0, 0], [3, 1.2, 3.6], ORANGE); pen.part(f, 'box', [0, 0.7, 0.3], [2.2, 0.5, 2.0], '#2c3142'); pen.part(f, 'box', [0, 0.1, 1.84], [1.6, 0.5, 0.1], GLOW, { m: 'neon' });
            for (var i = 0; i < 4; i++) { var sx = i % 2 ? 1 : -1, sz = i < 2 ? 1 : -1, q = child(f, [sx * 2.9, 0.5, sz * 2.9]); pen.part(f, 'box', [sx * 2, 0.2, sz * 2], [0.5, 0.3, 3.4], '#2c3142', { ry: sx * sz * 0.785 }); pen.part(q, 'box', [0, 0, 0], [0.7, 0.9, 0.7], WHITE); pen.part(child(q, [0, 0.6, 0], 0, t * 31 + i, 0), 'box', [0, 0, 0], [3.6, 0.08, 0.34], '#dfe6ee', { a: 0.7 }); pen.part(f, 'box', [sx * 1.1, -1.1, sz * 1.1], [0.24, 1.2, 0.24], '#2c3142'); }
            if (T < 11) for (i = 0; i < 2; i++) pen.part(f, 'box', [0, -0.9 - i * 0.44, 0], [2.0, 0.4, 2.0], i ? '#e8d8b0' : '#f4ead0');
          }
          // the customer, who has been counting the minutes
          var w = [[73.6, 22.6, -87], [79.4, 22.6, -90]], d = length(w), s = T < 12 ? 0 : (T < 14 ? (T - 12) / 2 : (T < 16 ? 1 : 1 - clamp((T - 16) / 4, 0, 1))), a = along(w, s * d), has = T > 15 && T < 34, go = (T > 12 && T < 14) || (T > 16 && T < 20);
          var g = pg(pen, at(a.p[0], a.p[1], a.p[2]), T > 16 && T < 22 ? a.yaw + Math.PI : a.yaw, dressed(3, { t: t, step: go ? T * 2.4 : undefined, flap: T > 6 && T < 12 ? 1 : 0, hop: T > 8 && T < 12 ? Math.abs(Math.sin(T * 7)) : 0, nod: T < 12 ? -0.45 : (has && T > 21 ? 0.5 : 0), look: 0, reach: has ? -1.2 : 0 }));
          if (has) for (i = 0; i < 2; i++) pen.part(g.body, 'box', [0, 1.7 + i * 0.44, 1.7], [2.0, 0.4, 2.0], i ? '#e8d8b0' : '#f4ead0');
          else if (T > 10.6 && T <= 15) for (i = 0; i < 2; i++) pen.part(frame(at(82, 22.9 + i * 0.44, -92), 0.4, 1), 'box', [0, 0, 0], [2.0, 0.4, 2.0], i ? '#e8d8b0' : '#f4ead0');
        }
      };
    });
    /* The observatory's dome, its shutter open, hunting about the sky with the
       telescope; the astronomer; somebody at the wrong end of it. */
    scene('pgn_dome', 30, function (at) {
      var turn = function (t) { var n = Math.floor(t / 13), k = smooth(clamp((t - n * 13) / 4, 0, 1)); return lerp(hash(n) * 5, hash(n + 1) * 5, k); };
      return function (pen, t) {
        var yaw = turn(t), f = frame(at(-122, 36, -102), yaw, 1), i, k;
        var rings = [[14.4, 2.6, 0], [12.6, 2.6, 2.6], [10.0, 2.2, 5.2], [6.6, 1.6, 7.4]];
        rings.forEach(function (r, n) {
          for (i = 0; i < 20; i++) {
            if (n < 3 && (i === 0 || i === 19 || i === 1 && n === 2 || i === 18 && n === 2)) continue;
            var a = (i + 0.5) / 20 * TAU, w = 2 * r[0] * Math.tan(Math.PI / 20) + 0.3, q = child(f, [Math.sin(a) * (r[0] - 0.9), r[2] + r[1] / 2, Math.cos(a) * (r[0] - 0.9)], 0, a, 0);
            pen.part(q, 'box', [0, 0, 0], [w, r[1], 1.8], i % 5 === 2 ? '#14b8b0' : '#f8f8f4'); pen.part(q, 'box', [0, 0, -0.95], [w, r[1], 0.1], '#3a4a8a');
          }
        });
        pen.part(f, 'box', [0, 9.2, -2.6], [9, 0.7, 7.6], '#f8f8f4'); pen.part(f, 'box', [0, 8.8, -2.6], [8.6, 0.2, 7.2], '#3a4a8a');
        for (k = -1; k <= 1; k += 2) pen.part(f, 'box', [k * 2.9, 4.4, 12.2], [0.8, 8.6, 1.2], '#14b8b0', { rx: -0.5 });
        // the telescope
        var m = child(frame(at(-122, 29.6, -102), yaw, 1), [0, 0, 0], 0, 0, 0), alt = 0.62 + 0.12 * Math.sin(t * 0.1), g = child(m, [0, 1.6, 0], -alt, 0, 0);
        for (k = -1; k <= 1; k += 2) pen.part(m, 'box', [k * 1.9, 0.9, 0], [0.6, 2.6, 1.6], '#2c3142');
        pen.part(g, 'cyl', [0, 0, 3.4], [2.7, 12.4, 2.7], '#f8f8f4', { rx: Math.PI / 2 }); pen.part(g, 'cyl', [0, 0, 9.4], [3.1, 1.0, 3.1], '#14b8b0', { rx: Math.PI / 2 }); pen.part(g, 'cyl', [0, 0, 9.95], [2.5, 0.1, 2.5], '#8af0ff', { rx: Math.PI / 2, m: 'glass' }); pen.part(g, 'cyl', [0, 0, -3.2], [3.0, 0.8, 3.0], GOLD, { rx: Math.PI / 2, m: 'metal' });
        pen.part(g, 'cyl', [0, 0, -4.4], [0.9, 2.0, 0.9], '#2c3142', { rx: Math.PI / 2 }); pen.part(g, 'cyl', [0, 1.9, 1.0], [0.8, 5.0, 0.8], GOLD, { rx: Math.PI / 2, m: 'metal' }); pen.part(g, 'box', [0, -2.2, -2.2], [1.6, 1.2, 1.6], '#2c3142');
        // at the eyepiece, on a box; the other one looks down the front
        var eye = point(m, [0, 0, -7.0]), Mq = MQ();
        if (Mq) person(pen, frame([eye[0], at(0, 23.8, 0)[1], eye[2]], yaw, 1), pose(Mq.idle(t, 6), { hat: 'beret', kit: ['scarf'], lean: 0.28, nod: -0.2, aimR: [-0.3, 2.3, 1.6], aimL: [0.7, 1.7, 1.5], t: t }));
        pg(pen, at(-112.6, 23.8, -96.8), 4.1, dressed(4, { t: t, look: Math.sin(t * 0.5) * 0.6, nod: -0.4, reach: -0.6 }));
      };
    });

    // ------------------------------------------------ the mess hall
    /* The disco: the ball, its lights going round the walls, a floor that
       cannot make up its mind, and those who can. */
    scene('pgn_disco', 45, function (at, spec, ctx) {
      var bar = beat(1.84), C = [PINK, YELLOW, '#4ad8ff', LIME, VIOLET, ORANGE];
      return {
        update: function (dt, t) { if (bar(t) && nearest(ctx, at(11, 10, -9), 26, 12)) hear(ctx, 'pgn_disco', at(11, 12, -9), 0.5, 34); },
        draw: function (pen, t) {
          var i, j, ball = frame(at(11, 24.2, -9), t * 0.7, 1);
          for (i = 0; i < 5; i++) { var lat = (i - 2) * 0.55, r = Math.cos(lat) * 1.5; for (j = 0; j < 10; j++) { var a = j / 10 * TAU + i * 0.3; pen.part(child(ball, [Math.sin(a) * r, Math.sin(lat) * 1.5, Math.cos(a) * r], -lat, a, 0), 'box', [0, 0, 0], [r * 0.56, 0.72, 0.2], (i + j) % 3 ? '#e8f0ff' : '#b8c8e8', { m: (i * 3 + j + Math.floor(t * 6)) % 7 ? 'metal' : 'neon' }); } }
          pen.part(ball, 'box', [0, 0, 0], [1.9, 1.9, 1.9], '#8a94b0'); pen.part(ball, 'box', [0, 1.6, 0], [0.5, 0.5, 0.5], '#2c3142');
          for (i = 0; i < 14; i++) {                          // where its light lands: floor, then walls
            var b = t * 0.35 + i * TAU / 14, far = 4 + (i * 5 % 14), x = 11 + Math.sin(b) * far, z = -9 + Math.cos(b) * far, c = C[i % 6];
            if (x < 24 && x > -4 && z < -1.6 && z > -16.4) pen.part(frame(at(x, 10.52, z), b, 1), 'box', [0, 0, 0], [1.5, 0.03, 2.3], c, { m: 'neon', a: 0.5 });
            pen.part(frame(at(-1 + mod(t * 2.2 + i * 1.9, 25), 21.6 + Math.sin(i * 2.3) * 2.4, -1.34), 0, 1), 'box', [0, 0, 0], [0.9, 0.9, 0.05], c, { m: 'neon', a: 0.55 });
          }
          var beatK = Math.pow(1 - mod(t / 0.46, 1), 2);
          for (i = 0; i < 6; i++) for (j = 0; j < 3; j++) if ((i * 2 + j * 3 + Math.floor(t / 0.46)) % 4 === 0) pen.part(frame(at(3.45 + i * 3, 10.49, -12.35 + j * 3.4), 0, 1), 'box', [0, 0, 0], [2.9, 0.06, 3.3], '#ffffff', { m: 'neon', a: 0.3 + 0.5 * beatK });
          // the dancers
          var hop = Math.abs(Math.sin(t / 0.46 * Math.PI / 2));
          pg(pen, at(5.2, 10.5, -11.4), 0.4 + Math.floor(t / 0.92) % 2 * 0.9, dressed(10, { t: t, flap: 1, hop: hop * 0.5 }));
          pg(pen, at(16.8, 10.5, -11.8), t * 2.4, dressed(7, { t: t, flap: 0.6, reach: -1.4 }));
          pg(pen, at(9.4, 10.5, -6.0), Math.PI + Math.sin(t * 2) * 0.5, dressed(0, { t: t, flap: 0.2, hop: hop * 0.3, look: Math.sin(t * 6.8) * 0.5 }));
          var w = frame(at(13.2, 10.5, -6.2), t * 1.4, 1); bird(pen, child(w, [0, 0.2, -1.2]), { t: t, chick: 1, belly: 1, seed: 3 });
          var Mq = MQ();
          if (Mq) person(pen, frame(at(12.4, 10.5 + hop * 0.25, -9.6), -0.5 + Math.sin(t * 1.7) * 0.5, 1), pose({ la: -2.6 + Math.sin(t * 6.8) * 0.5, ra: -0.5 - hop * 0.6, lx: 0.3, rx: 0.5, sway: Math.sin(t * 3.4) * 0.16, twist: Math.sin(t * 3.4) * 0.3, lk: hop * 0.5, rk: (1 - hop) * 0.5, hat: 'headband', t: t }));
          // DJ Brrr, on the decks (on them)
          var g = pg(pen, at(23.5, 13.7, -9), -Math.PI / 2, dressed(5, { t: t, reach: -1.1 + Math.sin(t * 13.6) * 0.3, hop: hop * 0.25, nod: 0.2 + hop * 0.3, look: 0 }));
          for (i = -1; i <= 1; i += 2) { var d = frame(at(22.6, 13.9, -9 + i * 1.8), i * t * 3.5, 1); pen.part(d, 'box', [0.5, 0.02, 0], [0.7, 0.04, 0.16], '#dfe6ee'); pen.part(d, 'box', [-0.5, 0.02, 0], [0.7, 0.04, 0.16], '#8a94b0'); }
          return g;
        }
      };
    });
    /* The galley: soup, and a second opinion about the soup. */
    scene('pgn_galley', 30, function (at) {
      return function (pen, t) {
        var Mq = MQ(), i;
        if (Mq) {
          var toss = Math.max(0, Math.sin(t * 1.5)), f = frame(at(-12.4, 10, -40), Math.PI + 0.1, 1), fr = person(pen, f, pose(Mq.idle(t, 5), { hat: 'toque', kit: ['apron'], hold: 'pan', aimR: [-0.9, 1.3 + toss * 0.3, 1.4], aimL: [1.2, 0.5, 1.0], t: t }));
          if (fr && fr.hand) { var h = fr.hand.r, up = Math.max(0, Math.sin(t * 1.5 + 0.2)); fish(pen, child(frame(h.p, 0, 1), [0, 0.5 + up * up * 2.6, -1.0], t * 1.5 * 2, 1.2, 0), '#ffb07a'); }
          person(pen, frame(at(13.0, 10, -42.6), 0, 1), pose(Mq.idle(t, 7), { sit: 'chair', seat: 1.8, holdL: 'newspaper', hold: 'newspaper', aimL: [0.7, 1.5, 1.5], aimR: [-0.7, 1.5, 1.5], nod: 0.15, kit: ['scarf'], t: t }));
        }
        steam(pen, at(-14, 15.6, -43.2), t, 5, 1.3, 3, WHITE, 0.24); steam(pen, at(-10, 14.6, -28.8), t, 3, 0.6, 2, WHITE, 0.2);
        // the second opinion, on a flour sack
        var T = mod(t, 8), g = pg(pen, at(-8.2, 12.5, -40), -Math.PI / 2, dressed(6, { t: t, look: T < 4 ? 0.7 : -0.1, reach: T > 4 && T < 6 ? -1.4 : 0, honk: T > 5.5 && T < 6.5 }));
        pen.part(child(g.body, [-0.9, 2.0, 1.0], T > 4 && T < 6 ? -0.6 : 0.2, 0, 0), 'box', [0, 0, 0.6], [0.14, 0.14, 1.8], '#b8824e');
        // lunch is on the table; for the moment
        var sly = smooth(clamp((T - 2) / 2, 0, 1)) * (T < 6 ? 1 : 1 - (T - 6) / 2), b = pg(pen, at(15.6, 11.8, -42.7), -0.35 + sly * 0.3, dressed(0, { t: t, sit: 1, look: sly > 0.5 ? -0.9 : 0.5, reach: -1.3 * sly, nod: 0.1 }));
        pen.part(frame(at(15.0 + sly * 0.5, 13.1 + sly * 0.25, -40.8 - sly * 0.5), 0.3, 1), 'box', [0, 0, 0], [1.1, 0.3, 0.8], '#f0c060');
        return b;
      };
    });
    /* A robot vacuum has got a job to do.  It has also got a passenger. */
    scene('pgn_vacuum', 110, function (at) {
      var way = [{ p: at(21, 10.1, -22), dwell: 1.5 }, { p: at(-4, 10.1, -22), dwell: 0 }, { p: at(-36, 10.1, -22.6), dwell: 0 }, { p: at(-82, 10.1, -22), dwell: 2 }];
      return function (pen, t) {
        if (!PP.tour) return;
        var s = PP.tour(way, t, 6.2), f = frame(s.p, s.yaw + Math.sin(t * 2.2) * 0.12, 1);
        pen.part(f, 'cyl', [0, 0.35, 0], [2.6, 0.5, 2.6], '#2c3142'); pen.part(f, 'cyl', [0, 0.62, 0], [2.2, 0.14, 2.2], '#dfe6ee'); pen.part(f, 'box', [0, 0.35, 1.26], [1.4, 0.24, 0.16], LIME, { m: 'neon' }); pen.part(f, 'box', [0, 0.74, -0.8], [0.3, 0.14, 0.3], mod(t, 1) < 0.5 ? RED : '#5a1a1a', { m: 'neon' });
        for (var i = -1; i <= 1; i += 2) pen.part(child(f, [i * 1.1, 0.1, 1.0], 0, i * t * 9, 0), 'box', [0, 0, 0], [1.2, 0.08, 0.14], YELLOW);
        bird(pen, child(f, [0, 0.68, 0]), dressed(7, { t: t, flap: s.moving ? 0.15 : 0, look: s.moving ? 0 : Math.sin(t * 2) * 0.9 }));
      };
    });
    /* Best of 211. */
    scene('pgn_pong', 24, function (at) {
      return function (pen, t) {
        var P = 1.5, T = mod(t, P * 2), side = T < P ? 1 : -1, k = (T % P) / P, lob = Math.floor(t / (P * 2)) % 5 === 4 ? 1.7 : 0.9;
        var z = -35 + Math.sin(Math.floor(t / P) * 2.1) * 1.3, z1 = -35 + Math.sin((Math.floor(t / P) + 1) * 2.1) * 1.3, x = 12.6 + side * lerp(-5.6, 5.6, k), u = k < 0.62 ? k / 0.62 : (k - 0.62) / 0.38;
        pen.part(frame(at(x, 22.1 + 4 * (k < 0.62 ? lob : 0.8) * u * (1 - u) + (k < 0.62 ? (1 - u) * 0.9 : u * 0.9), lerp(z, z1, k)), t * 9, 1), 'box', [0, 0, 0], [0.34, 0.34, 0.34], WHITE, { m: 'neon' });
        for (var i = -1; i <= 1; i += 2) {
          var hit = side === -i ? Math.exp(-k * 7) : Math.exp(-(1 - k) * 7), g = pg(pen, at(12.6 + i * 6.6, 19, lerp(-35, side === i ? z1 : z, 0.8) - i * 0.6), -i * Math.PI / 2, dressed(i > 0 ? 9 : 11, { t: t, s: i > 0 ? 1 : 1.5, look: -i * 0.1, hop: hit * 0.25 }));
          var b = child(g.body, [-1.1, 1.9, 0.5], -1.3 + hit * 0.9, 0.4 - hit, 0); pen.part(b, 'box', [0, 0.3, 0], [0.2, 0.6, 0.16], '#b8824e'); pen.part(b, 'box', [0, 1.0, 0], [0.9, 0.9, 0.16], i > 0 ? RED : '#2a78f0');
        }
        pg(pen, at(12.6, 19, -39.6), 0, dressed(13, { t: t, look: side * lerp(-0.9, 0.9, k) * -1 }));
      };
    });
    /* The last fresh tomato is guarded round the clock. */
    scene('pgn_guard', 20, function (at) {
      return function (pen, t) {
        if (!PP.tour) return;
        var s = PP.tour([{ p: at(-20.4, 10, -3.6), dwell: 2.5, face: 0 }, { p: at(-13.8, 10, -3.6), dwell: 2.5, face: 0 }], t, 2.6);
        var g = pg(pen, s.p, s.yaw, { t: t, hat: 'captain', seed: 8, step: s.moving ? s.s : undefined, look: s.moving ? 0 : Math.sin(t * 1.1) * 0.6 });
        var p = child(g.body, [-1.1, 1.6, 0.3], 0.1, 0, 0); pen.part(p, 'box', [0, 0.9, 0], [0.16, 5.0, 0.16], '#b8824e'); pen.part(p, 'box', [0, 3.5, 0], [0.9, 0.16, 0.16], '#dfe6ee'); for (var i = -1; i <= 1; i++) pen.part(p, 'box', [i * 0.4, 3.9, 0], [0.14, 0.8, 0.14], '#dfe6ee');
      };
    });

    // ------------------------------------------------ the bunks, the radio room, the sick bay
    scene('pgn_sleepers', 30, function (at) {
      // who is in: which drawer (its middle, its floor, which way its foot points), and what colour the blanket is
      var IN = [[-78.2, 10, -32.2, 0, 0, '#ffd23a'], [-53.8, 14.6, -32.2, 0, 0, WHITE], [-73.4, 14.6, -11.8, Math.PI, 1, PINK], [-58.6, 14.6, -32.2, 0, 1, ORANGE]];
      return function (pen, t) {
        IN.forEach(function (b, i) {
          var f = frame(at(b[0], b[1], b[2]), b[3], 1), br = Math.sin(t * 1.4 + i * 2) * 0.5 + 0.5;
          pen.part(f, 'box', [0, 1.55 + br * 0.08, 0.9], [2.6, 0.9 + br * 0.16, 4.0], b[5]); pen.part(f, 'box', [0, 1.9 + br * 0.14, 0.4], [1.9, 0.6, 2.2], b[5]);
          if (b[4]) { pen.part(f, 'box', [0, 1.9, -2.0], [1.3, 1.1, 1.3], INK); pen.part(f, 'box', [0, 2.3, -1.34], [0.8, 0.16, 0.1], WHITE); pen.part(f, 'box', [0, 2.1, -1.1], [0.36, 0.14, 0.5], BEAK); pen.part(f, 'box', [0, 2.5, -2.4], [1.2, 0.5, 1.0], RED); pen.part(child(f, [0.5, 2.7, -2.7], 0, 0, -0.8), 'box', [0, 0.4, 0], [0.5, 1.0, 0.5], RED); pen.part(f, 'box', [1.3, 2.5, -2.7], [0.4, 0.4, 0.4], WHITE); }
          else { pen.part(f, 'rhead', [0, 2.0, -2.1], [1.4, 1.2, 1.3], '#e8d9b8'); pen.part(f, 'box', [0, 2.16, -1.5], [1.2, 0.34, 0.2], '#2c3142'); }
          for (var s = -1; s <= 1; s += 2) pen.part(child(f, [s * 0.5, 1.5, 3.1], 0.2 * Math.sin(t * 0.9 + s + i), 0, 0), 'box', [0, 0.2, 0.1], [0.7, 0.8, 0.5], b[4] ? BEAK : '#e8d9b8');
          zeds(pen, point(f, [0.9, 2.6, 2.8]), t + i * 1.3, b[3]);
        });
        // the dryer: on, and occupied
        var d = child(frame(at(-52.8, 12.0, -11.56), Math.PI, 1), [0, 0, 0.2], 0, 0, t * 2.2);
        bird(pen, child(d, [0, -0.9, -0.5]), { t: t, chick: 1, seed: 2, s: 0.8, flap: 0.6, look: 0 });
        var w = child(frame(at(-51.06, 12.0, -13.8), -Math.PI / 2, 1), [0, 0, 0.24], 0, 0, -t * 5);
        [[RED, 0], ['#2a78f0', 2.1], [YELLOW, 4.2]].forEach(function (q) { pen.part(child(w, [0, 0, 0], 0, 0, q[1]), 'box', [0, 0.46, 0], [0.7, 0.34, 0.1], q[0]); });
      };
    });
    /* The radio room: needles, reels, clocks that agree, a voice from
       outside; and behind the glass, the breakfast show. */
    scene('pgn_radio', 30, function (at, spec, ctx) {
      var dit = beat(9);
      return {
        update: function (dt, t) { if (dit(t) && nearest(ctx, at(-66, 10, -88), 18, 8)) hear(ctx, 'pgn_morse', at(-76, 14, -90), 0.6, 26); },
        draw: function (pen, t) {
          var i, k, Mq = MQ(), say = mod(t, 9) < 1.5;
          [-94.6, -91, -86, -82].forEach(function (z, n) {
            var f = frame(at(-77.34, 13.2, z), Math.PI / 2, 1);
            for (k = 0; k < 2; k++) { var v = (n === 1 && say ? Math.abs(Math.sin(t * 17)) : 0.3 + 0.3 * Math.sin(t * (1.3 + n * 0.4) + k * 2)) * 1.6 - 0.8; pen.part(child(f, [-0.8 + k, 1.2, 0.94], 0, 0, -v), 'box', [0, 0.24, 0], [0.07, 0.5, 0.04], RED); }
          });
          for (k = 0; k < 2; k++) { var r = child(frame(at(-66 + (k ? 0.85 : -0.75), 16.55, -98.72), 0, 1), [0, 0, 0], 0, 0, -t * (1.6 + k * 0.5)); for (i = 0; i < 3; i++) pen.part(child(r, [0, 0, 0], 0, 0, i * TAU / 3), 'box', [0, 0.36, 0], [0.22, 0.66, 0.06], '#2c3142'); pen.part(r, 'box', [0, 0, 0.02], [0.3, 0.3, 0.08], k ? RED : '#14b8b0'); }
          var day = mod(t, 86400), hands = [[day / 43200 * TAU, 0.55, 0.16], [day / 3600 * TAU, 0.86, 0.1], [Math.floor(day) / 60 * TAU, 0.92, 0.05]];
          [-76.6, -73.6, -70.6, -61.6, -58.6, -55.6].forEach(function (x) { hands.forEach(function (h, n) { pen.part(child(frame(at(x, 17.6, -75.5 - n * 0.03), Math.PI, 1), [0, 0, 0], 0, 0, -h[0]), 'box', [0, h[1] / 2, 0], [h[2], h[1], 0.03], n === 2 ? RED : INK); }); });
          if (Mq) person(pen, frame(at(-73.14, 10, -93), -Math.PI / 2, 1), pose(Mq.idle(t, 3), { sit: 'chair', seat: 2.2, hat: 'headset', lean: 0.12, aimR: [-0.5, 1.4, 1.5], aimL: say ? [0.5, 2.5, 0.7] : [0.7, 1.3, 1.5], nod: say ? 0.2 : 0, t: t }));
          // Penguin FM
          var bop = Math.abs(Math.sin(t * 3.4)), g = pg(pen, at(-57.2, 10, -80.7), 0, dressed(5, { t: t, nod: bop * 0.3, honk: mod(t, 7) < 4, flap: mod(t, 7) > 5 ? 0.7 : 0, look: 0.1, s: 1.1 }));
          for (i = 0; i < 9; i++) { var h = 0.14 + 0.9 * Math.abs(Math.sin(t * (4 + i * 0.7) + i * 2)) * (mod(t, 7) < 4 ? 1 : 0.3); pen.part(frame(at(-60.6 + i * 0.3, 13.34 + h / 2, -77.3), 0, 1), 'box', [0, 0, 0], [0.2, h, 0.2], i > 6 ? RED : LIME, { m: 'neon' }); }
          pen.part(frame(at(-57.4, 18.0, -83.5), 0, 1), 'box', [0, 0, 0], [2.4, 0.8, 0.3], mod(t, 7) < 4 ? '#ff3a2a' : '#5a1a1a', { m: 'neon' });
          // chess: it is still their turn.  It is always still their turn.
          pg(pen, at(-54.9, 10, -93.6), -2.2, dressed(4, { t: t, nod: 0.35, look: 0, reach: mod(t, 16) > 13 ? -1.2 : 0 }));
          return g;
        }
      };
    });
    /* The ward: a very poorly penguin, the doctor, and an X-ray that moves. */
    scene('pgn_ward', 30, function (at) {
      return function (pen, t) {
        var T = mod(t, 12), sly = T > 7 && T < 10, Mq = MQ(), b = child(frame(at(82, 12.5, -98.6), 0, 1), [0, 0.72, 0], -Math.PI / 2, 0, 0);
        var g = bird(pen, b, dressed(7, { t: t, hat: null, shut: !sly, look: sly ? 0.9 : 0, nod: 0.3, flap: 0 }));
        pen.part(g.head, 'box', [0, 0.84, 0], [1.44, 0.3, 1.34], WHITE); pen.part(g.head, 'box', [0.1, 0.24, 1.3], [0.12, 0.12, 0.9], '#ff6a5a'); pen.part(g.body, 'box', [0, 0.9, 0.2], [2.2, 1.8, 1.9], '#ff8aa0');
        if (!sly) { var groan = Math.sin(t * 5) * 0.03; pen.part(g.head, 'box', [-0.4, 1.08, 0.2 + groan], [0.7, 0.2, 0.7], '#8ad4fb'); }
        if (Mq) person(pen, frame(at(84.4, 10, -94.4), sly ? 0.5 : Math.PI + 0.6, 1), pose(Mq.idle(t, 9), { hold: 'clipboard', kit: ['lanyard'], hat: 'headband', hatColour: '#14b8b0', nod: sly ? 0 : 0.25, aimR: [-0.5, 1.2, 1.4], t: t }));
        // in the picture on the wall the herring are still going round
        for (var i = 0; i < 4; i++) { var a = t * (0.7 + i * 0.13) + i * 1.6, f = child(frame(at(67.76, 15.0 + Math.sin(a * 1.3) * 0.7, -84.9 + Math.cos(a) * 1.2), Math.PI / 2, 1), [0, 0, 0], 0, 0, 0); pen.part(f, 'box', [0, 0, 0], [0.5, 0.18, 0.03], '#1a4a8a'); pen.part(f, 'box', [(Math.sin(a) > 0 ? 1 : -1) * 0.34, 0, 0], [0.16, 0.34, 0.03], '#1a4a8a'); }
        // the monitor, which has heard it all before
        for (i = 0; i < 12; i++) { var u = mod(i / 12 - t * 0.5, 1), h = i % 4 === 1 ? 0.7 : 0.08; pen.part(frame(at(79.6 + i * 0.2, 16.4 + (i % 4 === 1 ? 0.2 : 0), -104.6), 0, 1), 'box', [0, 0, 0], [0.18, h, 0.05], LIME, { m: 'neon', a: u }); }
        pen.part(frame(at(80.7, 16.5, -104.7), 0, 1), 'box', [0, 0, 0], [3.0, 1.8, 0.1], '#14261e');
      };
    });

    // ------------------------------------------------ the library and its shaft
    /* The drill, turning; a fresh core coming up it, older than people; the
       one who slices them, asleep; the one who finishes the work. */
    scene('pgn_drill', 60, function (at) {
      return function (pen, t) {
        var i, x = -63, z = 40;
        for (i = 0; i < 26; i++) { var y = -19 + i * 1.9; pen.part(frame(at(x, y + mod(t * 0.9, 1.9), z), -t * 2.97 + i * 0, 1), 'box', [0.95, 0, 0], [1.3, 0.24, 0.9], '#a4b0c0', { m: 'metal', ry: 0 }); }
        var head = frame(at(x, -18.6, z), t * 6, 1); pen.part(head, 'cyl', [0, 0.1, 0], [3.0, 1.0, 3.0], ORANGE); for (i = 0; i < 4; i++) pen.part(child(head, [0, -0.5, 0], 0, i * TAU / 4, 0), 'box', [1.2, 0, 0], [0.8, 0.5, 0.5], '#dfe6ee', { m: 'metal' });
        burst(pen, at(x, -19.4, z), mod(t, 0.9) / 0.9, 10, 2.0, '#dff6ff', Math.floor(t / 0.9));
        // the core on its hook
        var T = mod(t, 24), k = T < 10 ? smooth(T / 10) : (T < 14 ? 1 : (T < 22 ? 1 - smooth((T - 14) / 8) : 0)), cy = lerp(-17, 12.4, k), c = frame(at(x + 3.2, cy, z + 2.6), t * 0.4, 1);
        pen.rod(at(x + 3.2, 20.8, z + 2.6), at(x + 3.2, cy + 2.6, z + 2.6), 0.1, '#2c3142', null, 'box'); pen.part(c, 'box', [0, 2.3, 0], [1.7, 0.5, 1.7], YELLOW); pen.part(c, 'box', [0, 2.7, 0], [0.5, 0.5, 0.5], '#2c3142');
        if (T < 12.5) { pen.part(c, 'cyl', [0, 0, 0], [1.2, 4.2, 1.2], '#8af0ff', { m: 'neon' }); pen.part(c, 'cyl', [0, 0.8, 0], [1.26, 0.3, 1.26], '#dffcff', { m: 'neon' }); pen.part(c, 'box', [0, -0.5, 0], [0.5, 0.3, 1.3], '#2a5a8a'); }
        // lamps round the shaft, running down
        for (i = 0; i < 10; i++) { var u = Math.floor(mod(t * 3, 10)) === i; pen.part(frame(at(x - 4.9, 8 - i * 2.8, z + 4.9), 0, 1), 'box', [0, 0, 0], [0.5, 0.9, 0.5], u ? '#ffffff' : '#ffb03a', { m: 'neon' }); }
      };
    });
    scene('pgn_scholar', 20, function (at) {
      return function (pen, t) {
        var Mq = MQ(), T = mod(t, 10), br = Math.sin(t * 1.3) * 0.03;
        if (Mq) person(pen, frame(at(-48.4, 10, 46.4), Math.PI / 2, 1), { sit: 'chair', seat: 2.4, lean: 0.5 + br, nod: 0.75, tilt: 0.2, aimL: [1.1, 1.0, 1.5], aimR: [-0.9, 1.0, 1.5], kit: ['scarf'], scale: 1, t: t });
        zeds(pen, at(-47.4, 16.2, 46.4), t, -1.2);
        var g = pg(pen, at(-48.9, 10, 42.6), T < 5 ? 1.5 : 0.4, dressed(4, { t: t, reach: T < 5 ? -1.3 : (T < 7 ? -0.8 : 0), nod: T < 5 ? 0.3 : 0.1, look: T > 7 ? 1.0 : 0 }));
        pen.part(child(g.body, [-0.6, 1.9, 1.3], 0.3, 0, 0), 'box', [0, 0, 0], [1.2, 1.5, 0.1], '#fbfbf6');
        pen.part(frame(at(-49.3, 12.9, 46.4), 0, 1), 'box', [0, 0.4, 0], [0.5, 2.4, 2.9], '#8a4ae8', { rz: -0.3 });      // (somebody has put a blanket round them)
      };
    });

    // ------------------------------------------------ the garage
    /* Margaret: her beacon, her exhaust, whoever is underneath her, and the
       apprentice, who was asked for a spanner. */
    scene('pgn_margaret', 40, function (at) {
      return function (pen, t) {
        var i, bx = at(55, 11.2, 45), a = t * 2.6;
        pen.part(frame(bx, a, 1), 'box', [0, 0, 0.5], [0.9, 0.8, 0.5], '#ffe0a0', { m: 'neon' });
        for (i = 0; i < 2; i++) pen.part(child(frame(bx, a + i * Math.PI, 1), [0, 0, 0], 0.04, 0, 0), 'box', [0, 0, 5.4], [2.2, 0.5, 9.4], ORANGE, { m: 'neon', a: 0.13 });
        steam(pen, at(58.2, 6.4, 39.4), t, 5, 1.3, 3, '#8a94a8', 0.3); pen.part(frame(at(58.2, 5.6, 39.6), 0, 1), 'box', [0, 0, 0], [0.6, 2.2, 0.6], '#2c3142');
        for (i = 0; i < 2; i++) pen.part(child(frame(at(53.4 + i * 3.2, 7.2, 50.72), 0, 1), [0, 0, 0], 0, 0, Math.sin(t * 2.4) * 0.8), 'box', [0, 1.1, 0], [0.14, 2.2, 0.1], INK);
        // two boots, tapping
        for (i = -1; i <= 1; i += 2) { var tap = Math.max(0, Math.sin(t * 5 + i)) * 0.25; pen.part(frame(at(48.6, 1.0, 50.4 + i * 0.6), 0, 1), 'box', [0, 0, 0], [3.0, 0.9, 0.9], '#3a3d42'); pen.part(child(frame(at(47.0, 0.5, 50.4 + i * 0.6), -Math.PI / 2 + i * 0.3, 1), [0, 0, 0], -Math.PI / 2 + tap, 0, 0), 'box', [0, 0.1, 0.7], [1.0, 0.5, 1.5], '#2a2c30'); }
        var T = mod(t, 9), g = pg(pen, at(46.6, 0.4, 46.6), 0.5, dressed(2, { t: t, reach: T > 3 && T < 7 ? -1.5 : -0.3, nod: 0.3, look: 0, hop: T > 7 && T < 8 ? 0.4 : 0, honk: T > 3 && T < 4 }));
        if (T > 1 && T < 7.4) fish(pen, child(g.body, [-0.6, 1.9 + (T > 3 ? 0.3 : 0), 1.7], 0, 0.3, 0));
      };
    });
    /* The test programme: one tea tray, two fireworks, no brakes. */
    scene('pgn_sled', 70, function (at, spec, ctx) {
      var lit = beat(30, -6), thud = beat(30, -8.05);
      return {
        update: function (dt, t) { if (lit(t)) hear(ctx, 'pgn_whoosh', at(72, 2, 64), 1, 80); if (thud(t)) hear(ctx, 'pgn_splash', at(72, 3, 98), 0.8, 80); },
        draw: function (pen, t) {
          var T = mod(t, 30), z = T < 6 ? 58 : lerp(58, 99, Math.pow(clamp((T - 6) / 2.05, 0, 1), 1.9)), i, f, g;
          var tray = function (f) { pen.part(f, 'box', [0, 0.1, 0], [3.0, 0.2, 4.2], '#dfe6ee', { m: 'metal' }); pen.part(f, 'box', [0, 0.4, 2.1], [3.0, 0.7, 0.2], '#dfe6ee', { m: 'metal' }); for (var s = -1; s <= 1; s += 2) { pen.part(f, 'box', [s * 1.7, 0.6, -1.4], [0.6, 0.6, 2.4], RED); pen.part(f, 'box', [s * 1.7, 0.6, 0], [0.4, 0.4, 0.5], YELLOW); } };
          if (T < 8.05) {
            f = frame(at(72, 1.0, z), 0, 1); tray(f); bird(pen, child(f, [0, 0.2, T > 6 ? 0.5 : -0.2]), dressed(9, { t: t, belly: T > 5.4, look: 0, flap: 0, nod: T < 5 ? -0.1 : 0 }));
            if (T > 4) for (i = 0; i < 14; i++) { var s = i % 2 ? 1 : -1, u = hash(i + Math.floor(t * 24)), n = T > 6 ? 5 : 1.1; pen.part(f, 'box', [s * (1.7 + (u - 0.5) * 0.6), 0.6 + (hash(i * 3 + Math.floor(t * 24)) - 0.5) * 0.7, -2.7 - u * n], [0.4, 0.4, 0.5 + u], i % 3 ? '#ffb03a' : '#ffffff', { m: 'neon' }); }
          }
          if (T > 7.9) for (i = 0; i < 10; i++) { var v = clamp((T - 6 - i * 0.18) / 3.4, 0, 1); if (v < 1) pen.part(frame(at(72, 1.6 + v * 2.4, 62 + i * 3.8), i, 1), 'sph', [0, 0, 0], [1.2 + v * 3, 1 + v * 2, 1.2 + v * 3], '#ffe8e0', { a: 0.35 * (1 - v) }); }
          burst(pen, at(72, 3, 98.6), (T - 8.05) / 1.6, 40, 8, WHITE);
          if (T > 8.05 && T < 11.4) { g = child(frame(at(72, 2.4, 98.9), 0, 1), [0, 0, 0], 0, 0, 0); for (i = -1; i <= 1; i += 2) pen.part(child(g, [i * 0.5, 0, -0.3], Math.sin(t * 16 + i) * 0.5, 0, 0), 'box', [0, 0, -0.5], [0.6, 0.24, 1.2], BEAK); pen.part(g, 'box', [0, 0.3, 0], [0.8, 0.5, 0.7], INK); }
          if (T >= 11.4 && T < 14.4) { var up = smooth((T - 11.4) / 0.5); pg(pen, at(72, 7.7 - 3.4 * (1 - up) - 1.6, 101.2), Math.PI, dressed(9, { t: t, look: Math.sin(T * 5) * 1.2, honk: T > 13 })); burst(pen, at(72, 7.7, 101.2), (T - 11.4) / 0.9, 14, 2.4, WHITE, 3); }
          if (T >= 14.4) {
            var home = [[79, 0, 98], [79.6, 0, 92], [79.6, 0, 70], [76, 0.4, 62], [72, 1.0, 58]], d = (T - 15) * 4.2, a = T < 15 ? { p: [lerp(74, 79, (T - 14.4) / 0.6), lerp(6, 0, Math.pow((T - 14.4) / 0.6, 2)), 98], yaw: 1.6 } : along(home, d);
            g = pg(pen, at(a.p[0], a.p[1], a.p[2]), a.end ? 0 : a.yaw, dressed(9, { t: t, step: T < 15 || a.end ? undefined : d, flap: T < 15 ? 1 : 0, nod: 0.15, look: a.end ? 0 : undefined }));
            f = child(g.body, [0, 1.9, -1.1], -1.45, 0, 0); if (!a.end) tray(f); else tray(frame(at(72, 1.0, 58), 0, 1));
          }
        }
      };
    });

    // ------------------------------------------------ the greenhouse
    /* Thirty degrees and raining, by arrangement: sprinklers, the fall, its
       rainbow. */
    scene('pgn_rain', 50, function (at) {
      var S = [[84.5, 9, -46], [99.5, 9, -46], [66.2, 9, -14.6], [66.2, 9, -25.6], [75.6, 9, -37.4], [108.4, 9, -37.4]];
      return function (pen, t) {
        var i, k;
        S.forEach(function (s, n) {
          var on = mod(t + n * 2.7, 9) < 6, f = frame(at(s[0], s[1], s[2]), t * (on ? 3 : 0) + n, 1);
          pen.part(f, 'box', [0, 0.1, 0], [0.5, 0.5, 0.5], '#2a78f0'); pen.part(f, 'box', [0, -0.2, 0], [2.0, 0.16, 0.24], '#dfe6ee');
          if (on) for (i = 0; i < 14; i++) { var u = mod(t * 1.5 + i / 14, 1), a = i * 2.4 + t * 0.6 + n, r = 0.6 + u * (1.3 + (i % 3) * 0.6); pen.part(frame(at(s[0] + Math.sin(a) * r, s[1] - 0.3 - u * u * 6.6, s[2] + Math.cos(a) * r), a, 1), 'box', [0, 0, 0], [0.1, 0.44, 0.1], '#bff0ff', { a: 0.75 }); }
        });
        // the fall: sheets, each slipping past the next
        for (i = 0; i < 6; i++) for (k = 0; k < 7; k++) {
          var v = mod(t * 1.25 + k / 7 + i * 0.23, 1), fy = 11.0 - v * v * 8.6, out = 31.5 - Math.sqrt(v) * 2.2;
          pen.part(child(frame(at(106.0 + i * 0.8, fy, -out), 0, 1), [0, 0, 0], 0.5 * (1 - v), 0, 0), 'box', [0, 0, 0], [0.78, 1.5 + v * 0.8, 0.24], ['#8af0ff', '#c4f8ff', '#5ad8f8'][(i + k) % 3], { a: 0.62 });
        }
        for (i = 0; i < 12; i++) { var q = mod(t * 1.9 + hash(i), 1), w = (hash(i * 3) - 0.5) * 6; pen.part(frame(at(108 + w, 2.4 + 4 * 0.9 * q * (1 - q), -29 + q * 1.4), 0, 1), 'box', [0, 0, 0], [0.4, 0.4, 0.4], WHITE, { a: 0.8 * (1 - q) }); }
        steam(pen, at(108, 2.6, -28.6), t, 5, 2.6, 3.4, WHITE, 0.2);
        ['#ff5a5a', '#ffb03a', '#ffe84a', '#5ae05a', '#4ab0ff', '#a86aff'].forEach(function (c, n) { for (i = 0; i < 9; i++) { var a = (i + 0.5) / 9 * Math.PI * 0.9 + 0.15, r = 6.6 - n * 0.36; pen.part(child(frame(at(112 + Math.cos(a) * r, 2.6 + Math.sin(a) * r, -25.4), 0, 1), [0, 0, 0], 0, 0, a), 'box', [0, 0, 0], [0.34, r * 0.36, 0.1], c, { m: 'neon', a: 0.2 + 0.08 * Math.sin(t + i) }); } });
      };
    });
    /* A hammock, somebody in it; the beach; a parrot with questions. */
    scene('pgn_beach', 40, function (at) {
      return function (pen, t) {
        var Mq = MQ(), i, s, sway = Math.sin(t * 1.1) * 0.14, yaw = Math.atan2(3.2, -7), f = child(frame(at(85, 7.4, 1.9), yaw, 1), [0, 0, 0], 0, 0, sway);
        for (i = -3; i <= 3; i++) pen.part(f, 'box', [0, -3.2 + 0.1 * i * i, i * 0.95], [2.6, 0.14, 1.0], i % 2 ? '#ff6aa8' : '#ffe06a', { rx: -i * 0.2 });
        for (s = -1; s <= 1; s += 2) pen.rod(point(f, [0, -2.2, s * 3.3]), at(85 + s * 1.5, 7.2, 1.9 - s * 3.4), 0.12, '#e8d8b0', null, 'box');
        pen.part(f, 'box', [0, -2.8, 0.2], [1.9, 0.9, 2.6], '#6a5a48'); pen.part(f, 'box', [0, -2.7, -1.8], [1.5, 0.8, 1.8], '#3a3d42'); pen.part(f, 'rhead', [0, -2.1, 2.1], [1.4, 1.3, 1.3], '#e8d9b8'); pen.part(f, 'box', [0, -1.6, 2.5], [2.2, 0.2, 2.2], '#e8c87a'); pen.part(f, 'box', [0, -1.3, 2.6], [1.2, 0.5, 1.2], '#e8c87a');
        pen.part(child(f, [1.4, -2.9, 0.6], 0, 0, -0.2 - sway), 'box', [0, -0.8, 0], [0.6, 1.9, 0.6], '#e8d9b8'); zeds(pen, point(f, [0, -1, 2.2]), t, 0.6);
        // on the red chair: the holidaymaker
        var g = pg(pen, at(102.4, 2.7, -3.4), 0, { t: t, hat: 'shades', seed: 3, sit: 1, look: Math.sin(t * 0.3) * 0.3, nod: -0.25, reach: mod(t, 9) < 2 ? -1.6 : 0 });
        var c = child(g.body, [-1.1, 1.4, 0.9]); pen.part(c, 'box', [0, 0, 0], [0.5, 0.8, 0.5], '#ff8a3a'); pen.part(c, 'box', [0.1, 0.6, 0], [0.1, 0.8, 0.1], WHITE); pen.part(c, 'box', [-0.1, 0.9, 0], [0.9, 0.1, 0.9], PINK);
        // the barman, polishing
        pg(pen, at(78.4, 3.0, -2.0), Math.PI, dressed(10, { t: t, reach: -1.0 + Math.sin(t * 5) * 0.2, look: Math.sin(t * 0.5) * 0.6 })); pen.part(frame(at(78.4, 2.3, -2.0), 0, 1), 'box', [0, 0, 0], [2.0, 1.4, 1.8], '#b8824e');
        // the parrot (nobody knows; it was in the bananas)
        var p = frame(at(91.4, 13.5, -13.3), 0.3 + Math.sin(t * 0.4) * 0.5, 1), bob = Math.abs(Math.sin(t * 2.2)) * 0.12;
        pen.part(p, 'box', [0, 0.7 + bob, 0], [0.7, 1.2, 0.8], RED); pen.part(p, 'box', [0, 0.1, -0.5], [0.4, 0.3, 1.1], '#2a78f0'); for (s = -1; s <= 1; s += 2) pen.part(p, 'box', [s * 0.42, 0.7 + bob, -0.05], [0.14, 0.9, 0.7], s > 0 ? YELLOW : LIME);
        var h = child(p, [0, 1.3 + bob, 0.1], 0, Math.sin(t * 1.7) * 0.7, Math.sin(t * 0.8) * 0.3); pen.part(h, 'box', [0, 0.3, 0], [0.7, 0.7, 0.7], RED); pen.part(h, 'box', [0, 0.26, 0.5], [0.3, 0.4, 0.4], INK); for (s = -1; s <= 1; s += 2) pen.part(h, 'box', [s * 0.36, 0.4, 0.14], [0.03, 0.24, 0.24], WHITE);
        // butterflies, in squares
        for (i = 0; i < 7; i++) { var a = t * 0.5 + i * 2.1, q = at(84 + i * 4.4 + Math.sin(a * 1.3) * 2.2, 4.2 + Math.sin(a * 2.1 + i) * 1.3, -4 + Math.cos(a) * 4 - (i % 3) * 7), w = Math.sin(t * 14 + i) * 1.0, b = frame(q, a, 1); for (s = -1; s <= 1; s += 2) pen.part(child(b, [0, 0, 0], 0, 0, s * w), 'box', [s * 0.3, 0, 0], [0.5, 0.05, 0.6], [PINK, YELLOW, '#4ad8ff', ORANGE, WHITE, VIOLET, LIME][i]); }
      };
    });

    // ------------------------------------------------ 1911
    /* The piano came nine hundred miles by sledge.  It is a shame not to. */
    scene('pgn_piano', 24, function (at, spec, ctx) {
      var tune = beat(5.4);
      return {
        update: function (dt, t) { if (tune(t) && nearest(ctx, at(8, 10, -92), 26, 9)) hear(ctx, 'pgn_piano', at(13, 14, -90.6), 0.8, 40); },
        draw: function (pen, t) {
          var k = Math.sin(t * 7), i, g = pg(pen, at(11.0, 12.0, -90.6), Math.PI / 2, dressed(7, { t: t, reach: -1.25 + k * 0.12, nod: 0.16 + 0.1 * Math.sin(t * 3.5), look: mod(t, 11) < 2 ? -1.2 : 0 }));
          pen.part(frame(at(11.0, 11.4, -90.6), 0, 1), 'box', [0, 0, 0], [1.8, 1.2, 2.2], '#8a5a34');
          for (i = 0; i < 4; i++) { var u = mod(t * 0.4 + i / 4, 1), p = at(13.4 - u * 1.6, 16.0 + u * 2.6, -92 + i * 0.9 + Math.sin(t * 2 + i) * 0.4), f = frame(p, -Math.PI / 2, 0.8), o = { a: 1 - u }; pen.part(f, 'box', [0, 0, 0], [0.5, 0.36, 0.1], INK, o); pen.part(f, 'box', [0.2, 0.6, 0], [0.1, 1.1, 0.1], INK, o); pen.part(f, 'box', [0.4, 1.1, 0], [0.5, 0.2, 0.1], INK, o); }
          // the stove's door, the lamp over the table, and who is under it
          for (i = 0; i < 5; i++) pen.part(frame(at(-9.4 + i * 0.24, 12.1 + 0.3 * Math.abs(Math.sin(t * (6 + i) + i)), -95.56), 0, 1), 'box', [0, 0, 0], [0.24, 0.5 + 0.4 * Math.abs(Math.sin(t * (7 + i))), 0.06], i % 2 ? '#ffe06a' : '#ff8a2a', { m: 'neon' });
          pg(pen, at(-6.2, 10.8, -94.6), -2.4, dressed(3, { t: t, reach: -1.1 + Math.sin(t * 3) * 0.1, shut: 1, nod: -0.1, look: 0 }));
          var l = child(g.head, [0, 0, 0]); return l;
        }
      };
    });

    // ------------------------------------------------ the lost plane
    /* This is your captain speaking.  The captain has been speaking since
       the spring. */
    scene('pgn_cockpit', 60, function (at) {
      return function (pen, t) {
        var i, cough = mod(t, 17), spin = cough < 5 ? Math.min(1, cough) * 14 : Math.max(0, 1 - (cough - 5) / 4) * 14, turn = cough < 5 ? t * 14 : 20 * Math.sqrt(Math.max(0, cough - 5)) * 1.0;
        pg(pen, at(119.4, 4.4, 95.2), 0, { t: t, hat: 'captain', seed: 4, sit: 1, reach: -1.2, look: Math.sin(t * 0.5) * 0.7, honk: mod(t, 6) < 1.4 });
        pg(pen, at(124.6, 4.4, 95.2), 0, { t: t, hat: 'goggles', seed: 9, chick: 1, s: 1.3, flap: 0.8, hop: Math.abs(Math.sin(t * 3)) * 0.5 });
        for (i = 0; i < 9; i++) pen.part(frame(at(118.4 + i * 0.9, 5.52, 98.1), 0, 1), 'box', [0, 0, 0], [0.4, 0.12, 0.3], Math.sin(t * (2 + i * 0.7) + i) > 0 ? [RED, LIME, GLOW, YELLOW][i % 4] : '#1a2440', { m: 'neon' });
        // the propeller of the one good engine: it nearly starts
        var f = child(frame(at(105, 7, 65.5), Math.PI, 1), [0, 0, 0], 0, 0, turn);
        pen.part(f, 'box', [0, 0, 0.3], [1.1, 1.1, 0.9], RED);
        for (i = 0; i < 3; i++) pen.part(child(f, [0, 0, 0.3], 0, 0, i * TAU / 3), 'box', [0, 2.5, 0], [0.8, 4.4, 0.2], '#dfe6ee', { a: spin > 8 ? 0.4 : 1 });
        if (spin > 8) pen.part(frame(at(105, 7, 65.1), 0, 1), 'cyl', [0, 0, 0], [9.4, 0.06, 9.4], WHITE, { rx: Math.PI / 2, a: 0.14 });
        if (cough > 4.6 && cough < 8) steam(pen, at(105, 8.6, 74), t, 6, 1.9, 3, '#5c667a', 0.34);
        // in the lounge: the film is a window
        [[126.0, 82, 3, 0], [126.0, 84.6, 10, 1.2], [126.0, 87, 8, 2]].forEach(function (b, n) { pg(pen, at(b[0], 4.3, b[1]), -Math.PI / 2, dressed(b[2], { t: t, sit: 1, look: Math.sin(t * 0.4) * 0.3, reach: mod(t + b[3], 5) < 0.8 ? -1.7 : -0.4 })); });
        // somebody is stuck in the hatch; somebody is pulling
        var pull = Math.sin(t * 2.6) * 0.18;
        pg(pen, at(113.0 + pull, 8.5, 73.4), Math.PI / 2, dressed(2, { t: t, reach: -1.4, flap: 0, nod: -0.1, look: 0 })); pen.rod(at(113.8 + pull, 10.2, 73.4), at(116.0, 9.6, 73.4), 0.16, '#e8d8b0', null, 'box');
        var g = child(frame(at(115.6, 9.4, 73.4), -Math.PI / 2, 1), [0, 0, 0], Math.PI / 2, 0, Math.sin(t * 7) * 0.06); bird(pen, child(g, [0, -1.6, 0]), dressed(3, { t: t, look: Math.sin(t) * 0.5, honk: mod(t, 4) < 1 }));
      };
    });

    // ------------------------------------------------ under the ice
    /* The board, in session.  Motion carried. */
    scene('pgn_board', 24, function (at) {
      return function (pen, t) {
        var T = mod(t, 12), vote = T > 7 && T < 10, mx = 54.6, mz = 59, k;
        for (k = 0; k < 6; k++) {
          var side = k % 2 ? 1 : -1, x = mx - 4.6 + Math.floor(k / 2) * 4.6, late = k === 4 ? 0.9 : 0.1 * k, up = vote && T > 7 + late ? 1 : 0;
          pg(pen, at(x, -18.6, mz + side * 4.4), side > 0 ? Math.PI : 0, dressed([4, 7, 2, 1, 3, 12][k], { t: t, sit: 1, seed: k * 1.3, look: up ? 0 : clamp((-7 - (x - mx)) * 0.12, -1.1, 1.1) * side, flap: 0, reach: up ? -2.9 : 0, shut: k === 4 && T < 7.6, nod: k === 4 && T < 7.6 ? 0.5 : 0 }));
        }
        pg(pen, at(64.0, -18.3, mz), -Math.PI / 2, { t: t, hat: 'crown', seed: 6, sit: 1, s: 1.25, look: 0, honk: T > 6 && T < 7, reach: T > 10 && T < 11 ? -1.6 : 0 });
        var g = pg(pen, at(49.6, -20, 51.6), T < 6 ? -1.9 : 0.6, dressed(8, { t: t, chick: 0, hat: 'specs', look: 0, reach: T < 6 ? -1.3 + Math.abs(Math.sin(t * 3)) * 0.3 : 0, honk: T < 5 }));
        pen.part(child(g.body, [0.9, 2.1, 1.0], T < 6 ? -0.2 : 0.9, 0, 0), 'box', [0, 0, 1.0], [0.12, 0.12, 2.8], '#b8824e');
        // on the table: the matter under discussion
        var f = frame(at(mx, -17.2 + Math.sin(t * 1.6) * 0.12, mz + 1.0), t * 0.8, 1.2); fish(pen, f, '#ffd45a'); pen.part(frame(at(mx, -17.6, mz + 1.0), 0, 1), 'box', [0, 0, 0], [1.6, 0.1, 1.6], GLOW, { m: 'neon', a: 0.6 });
      };
    });
    /* The evening office, before the First of them. */
    scene('pgn_choir', 30, function (at) {
      return function (pen, t) {
        for (var i = 0; i < 7; i++) {
          var T = mod(t - Math.abs(i - 3) * 0.16, 5.2), bow = T < 1.6 ? Math.sin(T / 1.6 * Math.PI) : 0, x = -10.6 + i * 2.2, z = 81.6 + Math.abs(i - 3) * 0.5;
          var g = pg(pen, at(x, -20, z), Math.PI, { t: t, seed: i, hat: 'hood', hatC: ['#5a3a8a', '#3a4a9a', '#7a3a7a'][i % 3], look: 0, nod: bow * 0.9 - 0.25, hop: 0, s: i === 3 ? 1.15 : 1, chick: i === 6 ? 1 : 0, reach: -1.0 - bow * 0.6, roll: 0 });
          var c = child(g.body, [0, 1.5, 1.2]); pen.part(c, 'box', [0, 0, 0], [0.34, 0.8, 0.34], '#fff0d4'); pen.part(c, 'box', [0, 0.6 + 0.06 * Math.sin(t * 13 + i), 0], [0.2, 0.42, 0.2], '#ffb03a', { m: 'neon' });
        }
        for (i = 0; i < 8; i++) { var u = mod(t * 0.06 + i / 8, 1); pen.part(frame(at(-34 + hash(i) * 60, -19 + u * 12, 42 + hash(i * 3) * 48), t + i, 1), 'box', [0, 0, 0], [0.18, 0.18, 0.18], GLOW, { m: 'neon', a: 0.8 * Math.sin(u * Math.PI) }); }
      };
    });
    /* The lake with a light in it. */
    scene('pgn_lake', 30, function (at, spec, ctx) {
      var drip = beat(3.3);
      return {
        update: function (dt, t) { if (drip(t)) hear(ctx, 'pgn_fish', at(-32, -19, 80), 0.25, 22); },
        draw: function (pen, t) {
          var i, x0 = -32, z0 = 81;
          for (i = 0; i < 9; i++) {
            var a = t * (0.3 + (i % 3) * 0.09) * (i % 2 ? 1 : -1) + i * 2.1, rx = 4 + (i % 4) * 1.6, rz = 4 + (i % 3) * 2.2, d = i % 2 ? 1 : -1;
            var p = at(x0 + Math.sin(a) * rx, -19.5, z0 + Math.cos(a) * rz), f = frame(p, Math.atan2(Math.cos(a) * rx * d, -Math.sin(a) * rz * d), 0.9);
            pen.part(f, 'box', [0, 0, 0], [0.36, 0.3, 1.3], ['#5affc8', '#ffe06a', '#ff8ad8'][i % 3], { m: 'neon' }); pen.part(child(f, [0, 0, -0.8], 0, Math.sin(t * 9 + i) * 0.5, 0), 'box', [0, 0, -0.2], [0.1, 0.5, 0.5], ['#5affc8', '#ffe06a', '#ff8ad8'][i % 3], { m: 'neon' });
          }
          var T = mod(t, 7), k = T / 1.3, n = Math.floor(t / 7), jx = x0 - 4 + (n % 3) * 3, jz = z0 - 4 + (n * 2 % 4) * 2.4;
          if (k < 1) { var q = child(frame(at(jx + k * 5, -19.2 + 4 * 4.6 * k * (1 - k), jz), Math.PI / 2, 1.2), [0, 0, 0], (k - 0.5) * 2.2, 0, 0); pen.part(q, 'box', [0, 0, 0], [0.4, 0.6, 1.7], '#5affc8', { m: 'neon' }); pen.part(q, 'box', [0, 0, -1.1], [0.14, 0.9, 0.6], '#5affc8', { m: 'neon' }); }
          burst(pen, at(jx, -19.1, jz), T / 0.8, 9, 1.4, '#8affe0'); burst(pen, at(jx + 5, -19.1, jz), (T - 1.25) / 0.9, 12, 1.7, '#8affe0', 2);
          for (i = 0; i < 4; i++) { var u = mod(t / 3.3 + i / 4, 1), g = frame(at(x0 - 6 + i * 4.4, -19.14, z0 + (i % 2 ? 5 : -5)), 0, 1); pen.part(g, 'torus', [0, 0, 0], [0.6 + u * 5, 0.2, 0.6 + u * 5], '#c8fff0', { m: 'neon', a: 0.5 * (1 - u) }); if (u > 0.8) pen.part(g, 'box', [0, lerp(13, 0, Math.pow((u - 0.8) / 0.2, 2)), 0], [0.14, 0.5, 0.14], '#dffcff'); }
        }
      };
    });
    /* In the passages: a lantern going the other way. */
    scene('pgn_patrol', 90, function (at) {
      return function (pen, t) {
        if (!PP.tour) return;
        var W = [{ p: at(98, -20, 92), dwell: 2, face: 1.5 }, { p: at(66, -20, 90.4), dwell: 0 }, { p: at(48, -20, 84.6), dwell: 0 }, { p: at(30.0, -20, 84.6), dwell: 0 }, { p: at(12, -20, 78), dwell: 3, face: -2.0 }], i;
        for (i = 0; i < 2; i++) {
          var s = PP.tour(W, t - i * 0.9, 4.4), g = pg(pen, s.p, s.yaw, dressed(i ? 11 : 12, { t: t, step: s.moving ? s.s : undefined, reach: i ? 0 : -1.2, look: s.moving ? undefined : Math.sin(t) * 0.9 }));
          if (!i) { var l = child(g.body, [-0.9, 1.3, 1.3]); pen.part(l, 'box', [0, 0, 0], [0.7, 0.9, 0.7], WARM, { m: 'neon' }); pen.part(l, 'box', [0, 0.6, 0], [0.9, 0.2, 0.9], '#2c3142'); }
        }
        // the log of the drill, and the one who keeps it
        pg(pen, at(-54.6, -20, 46.4), 0.4, dressed(4, { t: t, reach: -1.5 + Math.sin(t * 6) * 0.1 * (mod(t, 6) < 3 ? 1 : 0), look: mod(t, 6) < 3 ? 0 : 0.9 }));
      };
    });
  }

  // ================================================== the twist's client half
  if (global.PPTwists && Rigs) {
    var IDLE = 0, CURIOUS = 1, HUDDLED = 2, SCARED = 3, CROSS = 4, FED = 5;
    var flock = new global.PPTwists.Movers({ rate: 9, jump: 15 }), flying = [], gone = [], stares = {};
    var called = function (tw, ids) {                         // "Gerald", "Gerald and Doris", "Gerald and 3 others"
      var all = (tw.extra() || {}).flock || [], n = (ids || []).map(function (i) { return (all[i] || {}).n || 'A penguin'; });
      if (!n.length) return 'Nobody';
      return n.length === 1 ? n[0] : (n.length === 2 ? n[0] + ' and ' + n[1] : n[0] + ', ' + n[1] + ' and ' + (n.length - 2) + ' more');
    };
    var flake = function (renderer, pen, f, c, a) { pen.part(f, 'box', [0, 0, 0], [0.24, 0.42, 1.1], c, { a: a }); pen.part(f, 'box', [0, 0, -0.7], [0.12, 0.6, 0.36], c, { a: a }); };
    global.PPTwists.register('huddle', {
      reset: function () { flock.clear(); flying = []; gone = []; stares = {}; },
      snapshot: function (data) { if (data) flock.set(data.p); else flock.clear(); },
      warn: function (msg) {
        this.banner('FEEDING TIME!', this.amHider() ? 'Every penguin is coming to look. Do not keep still!' : 'Watch what the penguins gather round', 'area', 2800);
        this.sound2d('pgn_bell', 0.7); if (msg.p) this.play('pgn_bell', msg.p, 1);
      },
      on: function () { this.sound2d('pgn_honks', 0.9); },
      messages: {
        huddle: function (msg) {
          this.play('pgn_honks', msg.p, 1); stares[msg.id] = this.now();
          if (this.isMe(msg.id)) { this.banner('HUDDLED!', 'Hop or taunt to scare them off', 'bad', 2400); this.flash(PINK, 260); }
        },
        lost: function (msg) { if (this.isMe(msg.id)) this.toast('You have lost them. ' + (msg.n > 1 ? msg.n + ' penguins are' : 'One penguin is') + ' very puzzled.', 'good'); },
        shoo: function (msg) {
          this.play('pgn_shoo', msg.p, 1); this.play('pgn_indignant', msg.p, 0.6); this.burst(msg.p, WHITE, 16);
          if (this.isMe(msg.id)) this.toast('Shoo! ' + msg.n + (msg.n > 1 ? ' penguins' : ' penguin') + ' scared off', 'good');
        },
        popped: function (msg) {
          var who = (((this.extra() || {}).flock || [])[msg.i] || {}).n || 'A penguin';
          this.play('pgn_indignant', msg.p, 1); this.burst([msg.p[0], msg.p[1] + 2, msg.p[2]], INK, 20); this.burst([msg.p[0], msg.p[1] + 2.4, msg.p[2]], WHITE, 14);
          gone.push({ i: msg.i, p: msg.p, t: 0 });
          if (this.isMe(msg.by)) this.banner('THAT WAS ' + who.toUpperCase(), 'a real penguin, and a colleague', 'bad', 2400);
        },
        fish: function (msg) { flying.push({ a: msg.a, b: msg.p, t: 0, heard: false }); this.play('pgn_whoosh', msg.a, 0.5); },
        sniffed: function (msg) {
          if (this.isMe(msg.id)) this.banner('THEY CAN SMELL YOU', 'The fish landed too close. Run or shoo!', 'bad', 2200);
          else if (this.isMe(msg.by)) this.toast('The penguins have found something!', 'good');
        }
      },
      hud: function (st) {
        var bell = this.phase(), mine = this.me(), left = Math.ceil(this.left());
        var head = bell === 'on' ? '<b>FEEDING TIME</b> ' + left + 's &bull; ' : (bell === 'warn' ? '<b>The feeding bell!</b> &bull; ' : '');
        if (this.amHider()) {
          if (mine.h) return head + '<b>HUDDLED!</b> Hop or taunt to scare them off';
          if (mine.w && mine.w.length) return head + '<b>' + called(this, mine.w) + '</b> ' + (mine.w.length > 1 ? 'are' : 'is') + ' coming to look at you';
          if (mine.s !== undefined) return head + 'the penguins will notice you in <b>' + mine.s + 's</b>: shuffle along';
          return head + (bell === 'idle' ? 'the penguins gather round whatever keeps still for 20s' : 'nothing may keep still for more than 6s');
        }
        if (mine.f) return head + 'you have a <b>fish</b>: throw it where you think somebody is hiding';
        if (st && st.n) return head + '<b>' + st.n + (st.n > 1 ? ' huddles' : ' huddle') + '!</b> Look in the middle (mind the penguins)';
        return head + 'follow the penguins &bull; fish buckets: throw them one and they come running';
      },
      reveal: 'The penguins are all looking at you!',
      sky: function (tw) { return tw.phase === 'on' ? { top: '#5c68e6', horizon: '#ffa8dc', tint: '#ffd0e6' } : null; },
      // what a seeker holds
      held: { fish: [{ t: 'box', p: [0, 0.1, 0.2], s: [0.24, 0.42, 1.1], c: '#9ac4de' }, { t: 'box', p: [0, 0.1, -0.5], s: [0.12, 0.6, 0.36], c: '#9ac4de' }, { t: 'box', p: [0, 0.16, 0.56], s: [0.28, 0.12, 0.12], c: '#262c44' }] },
      ray: function (origin, dir, dist) {
        var self = this, all = flock.all, best = dist;
        Object.keys(all).forEach(function (id) { var t = self.rayAt(origin, dir, all[id].p, [1.7, 3.4, 1.5]); if (t !== null && t !== undefined && t >= 0 && t < best) best = t; });
        return best;
      },
      draw: function (renderer, dt, time) {
        var pen = this.pen(renderer), self = this, eye = this.eye(), i, k;
        pen.blocks = true; pen.eye = eye;                     // an animal is boxes, nothing round
        flock.step(dt).forEach(function (m) {
          if (!self.near(m.p, 210)) return;
          var mode = m.more[0], far = eye && Math.hypot(m.p[0] - eye[0], m.p[2] - eye[2]) > 95, go = m.speed > 0.5;
          var o = dressed(m.id, { t: time, step: go ? m.went : undefined, far: far ? 1 : 0 });
          if (mode === SCARED) { o.flap = 1; o.honk = 1; o.hop = Math.abs(Math.sin(time * 9 + m.id)) * 0.35; o.look = 0; }
          else if (mode === CROSS) { o.flap = 0.8; o.honk = 1; o.hop = go ? 0 : Math.abs(Math.sin(time * 8 + m.id)) * 0.5; o.look = 0; o.nod = 0.15; }
          else if (mode === HUDDLED) { o.look = Math.sin(time * 1.1 + m.id * 2) * 0.22; o.nod = 0.28 + 0.08 * Math.sin(time * 2 + m.id); o.honk = Math.sin(time * 0.9 + m.id * 2.4) > 0.75; }
          else if (mode === CURIOUS) { o.look = 0; o.nod = go ? -0.08 : 0.24; }
          else if (mode === FED) { o.look = 0; o.nod = go ? -0.1 : 0.7 + 0.3 * Math.sin(time * 9 + m.id); o.flap = go ? 0.5 : 0; }
          var b = bird(pen, Rigs.frame(m.p, m.yaw, 1), o);
          if (mode === CURIOUS || mode === HUDDLED || mode === CROSS) {        // ears up: one is onto something
            var q = Rigs.frame([m.p[0], b.head.p[1] + 2.5 + Math.sin(time * 6 + m.id) * 0.1, m.p[2]], eye ? Math.atan2(eye[0] - m.p[0], eye[2] - m.p[2]) : 0, 1), c = mode === CURIOUS ? YELLOW : '#ff4a3a';
            pen.part(q, 'box', [0, 0.5, 0], [0.34, 0.9, 0.2], c, { m: 'neon' }); pen.part(q, 'box', [0, -0.24, 0], [0.34, 0.3, 0.2], c, { m: 'neon' });
          }
        });
        for (i = gone.length - 1; i >= 0; i--) {               // a popped one: up, round, and away in a huff
          var g = gone[i]; g.t += dt; k = g.t / 1.1;
          if (k >= 1) { gone.splice(i, 1); continue; }
          bird(pen, Rigs.child(Rigs.frame([g.p[0], g.p[1] + 14 * k * (1 - k) + k * 4, g.p[2]], k * 9, 1 - k * 0.6), [0, 0, 0], k * 5, 0, 0), dressed(g.i, { t: time, flap: 1, honk: 1, look: 0 }));
        }
        for (i = flying.length - 1; i >= 0; i--) {             // a thrown fish, then a fish on the floor
          var f = flying[i]; f.t += dt;
          if (f.t > 9) { flying.splice(i, 1); continue; }
          k = Math.min(1, f.t / 0.9);
          if (k >= 1 && !f.heard) { f.heard = true; this.play('pgn_fish', f.b, 1); this.burst(f.b, '#bfe8ff', 10); }
          var p = [f.a[0] + (f.b[0] - f.a[0]) * k, f.a[1] + (f.b[1] + 0.3 - f.a[1]) * k + 4 * 5 * k * (1 - k), f.a[2] + (f.b[2] - f.a[2]) * k];
          var fr = k < 1 ? Rigs.child(Rigs.frame(p, f.t * 4, 1.3), [0, 0, 0], f.t * 11, 0, 0) : Rigs.child(Rigs.frame(p, 1, 1.3), [0, Math.abs(Math.sin(f.t * 12)) * 0.3 * Math.max(0, 2 - f.t), 0], 0, 0, Math.PI / 2);
          flake(renderer, pen, fr, '#9ac4de', f.t > 8 ? 9 - f.t : 1);
          if (k >= 1) pen.part(Rigs.frame([f.b[0], f.b[1] + 0.12, f.b[2]], 0, 1), 'box', [0, 0, 0], [3 + Math.sin(time * 5) * 0.4, 0.06, 3 + Math.sin(time * 5) * 0.4], GLOW, { m: 'neon', a: 0.3 * Math.max(0, 1 - f.t / 9) });
        }
        // for a seeker with empty hands: which buckets have a fish in (they all do)
        if (!this.amHider() && !this.me().f && this.phase && eye) {
          var kind = null, all = this.decor();
          for (i = 0; i < all.length && !kind; i++) if (/fish_bucket$/.test(all[i].k)) kind = all[i].k;
          if (kind) this.lookalikes(kind, 34, 8).forEach(function (o, n) { flake(renderer, pen, Rigs.child(Rigs.frame([o.p[0], o.p[1] + o.h + 1.1 + Math.sin(time * 2.6 + n) * 0.2, o.p[2]], time * 1.4 + n, 0.9), [0, 0, 0], -0.3, 0, 0), '#bfe8ff', 1); });
        }
      }
    });
  }

  // ==== arrival and picture ====
  var Intro = global.AreaIntro;
  if (Intro) {
    var K = Intro.kit, VW = K.VW, VH = K.VH, seg = K.seg;
    Intro.register('pp_penguins', {
      name: NAME, tagline: 'Keep moving. They only want to look.', accent: ACCENT,
      cues: [[0.5, 'pgn_honk', 0.7], [2.2, 'pgn_honk', 0.8], [3.3, 'slam', 0.3]], shakes: [[3.3, 3, 0.25]], tagY: 660, tagAt: 3.9,
      setup: function () { return {}; },
      draw: function (ctx, t) {
        ctx.fillStyle = '#ffd4dc'; ctx.fillRect(0, 0, VW, VH);
        ctx.fillStyle = '#fff9f6'; ctx.fillRect(0, 620, VW, VH - 620);
        var x = K.lerp(-120, 800, K.outCubic(seg(t, 0.2, 3.0))), hop = Math.abs(Math.sin(t * 7)) * 12;
        ctx.fillStyle = INK; ctx.fillRect(x - 60, 440 - hop, 120, 190);
        ctx.fillStyle = WHITE; ctx.fillRect(x - 38, 500 - hop, 76, 120);
        ctx.fillStyle = BEAK; ctx.fillRect(x + 20, 470 - hop, 54, 18);
      },
      title: function (ctx, t, d, run) {
        var name = (run.info.name || NAME).toUpperCase(), k = K.outBack(seg(t, 3.1, 3.6), 1.6);
        if (k <= 0) return;
        ctx.save(); ctx.translate(800, 260); ctx.scale(k, k);
        var size = K.fitSize(ctx, name, 'bold #px ' + K.HEAVY, 92, 1150, 0.05);
        ctx.font = 'bold ' + size + 'px ' + K.HEAVY; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.fillStyle = ACCENT; ctx.fillRect(-640, -size * 0.8, 1280, size * 1.6);
        ctx.fillStyle = '#ffffff'; ctx.fillText(name, 0, 4);
        ctx.restore();
      }
    });
  }
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    Thumbs.registerWorld('pp_penguins', {
      sky: { top: '#8c98fa', horizon: '#ffc8d4', sun: [-0.5, 0.5, 0.6], clouds: 0.4, tint: '#ffdcc8' },
      camera: [[9, 6, 14], [0, 2.4, -2], 46],
      build: function (parts, k) {
        k.box([0, -0.25, 0], [90, 0.5, 70], '#fff9f6');
        k.box([-4, 6, -12], [24, 8, 8], RED); k.box([-4, 10.6, -12], [26, 1.2, 10], WHITE);
        [[-3, 2, 0.4], [1, 0, -0.2], [4, 3, -0.8]].forEach(function (p) {
          k.attach(p[0], 0, p[1], p[2], [{ t: 'box', p: [0, 1.25, 0], s: [1.3, 1.9, 1.0], c: INK }, { t: 'box', p: [0, 1.15, 0.32], s: [0.95, 1.5, 0.44], c: WHITE },
            { t: 'box', p: [0, 2.45, 0.05], s: [0.95, 0.75, 0.85], c: INK }, { t: 'box', p: [0, 2.4, 0.6], s: [0.3, 0.2, 0.45], c: BEAK }]);
        });
      }
    });
  }
})(window);
