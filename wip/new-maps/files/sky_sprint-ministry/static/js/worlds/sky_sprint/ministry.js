/* The Ministry of Paperwork (app/game/maps/events/sky_sprint/ministry.py): the
   largest bureaucracy in the sky.  This script carries the browser's half of
   its machines, how the stock ones look here, its moving scenery, its decals
   and sounds, and (at the very end) its arrival scene and world-page picture.

   Machines of its own (app/game/worlds/area_rules/sky_sprint/ministry.py has
   the other half: the same sums, line for line):

     ministry_keys       the typewriter's keyboard and its carriage return
     ministry_casement   the windows that bang open over the ledge
     ministry_lift       the paternoster
     ministry_plane      the paper planes (movers both, with a nudge or a look)
     ministry_cradle     the Minister's executive toy
     ministry_return     returned to sender (the drift of mail, the shredder)

   and looks for the stock ones: the cliffs' drawers, the regulations (walls),
   the rubber stamps, the pneumatic tube, the shelving that rolls, the tea
   trolleys and the paper planes.

   Scenery, in the order you meet it: ministry_queue (nobody in it has moved
   since the spring), _revolving, _ticker, _clock, _banner, _nodder, _papers;
   _plant, _lunch; _typing (the letter, the platen, the type bars), _typists,
   _supervisor, _fans; _press; _pigeons, _cleaner; _shredder, _forms, _inkers;
   _capsules; _archivist, _crank, _mist, _snail; _clerks (two hundred of them,
   stamping in time), _sorters, _wheel; _flag, _telephone, _pen, _lampglow,
   _steam, _cat, _minister; and out in the sky _storm, _birds, _folding, the
   _bigclock and, at five to five, the _alarms. */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2, PI = Math.PI;
  var CREAM = '#f8eed4', CREAM_2 = '#efe0ba', PAPER = '#fffdf4', INK = '#24305e', INK_2 = '#161c3a';
  var RED = '#dc3228', RED_2 = '#a81e1c', MINT = '#a4e8cc', MINT_2 = '#74d2ae', TEAL = '#2f9c80', TEAL_2 = '#1f7a64';
  var BRASS = '#ecb63e', BRASS_2 = '#c08a26', WOOD = '#9a5428', WOOD_2 = '#6e3718', STEEL = '#c4ccd4';
  var LAMP = '#fff0b0', YELLOW = '#ffe07a', PINKISH = '#ffb8c8', SKYBLUE = '#9cd0ff';
  var SKIN = '#e8d9b8', TOP = '#6a5a48', LEGS = '#3a3d42';         // the mannequins' own
  var Rigs = global.Rigs, SM = global.SkyMachines, GA = global.GameAudio, T = global.Textures;

  // =============================================================== decals
  /* What is printed on things.  A cell is 128 square and is stretched over
     the face it goes on. */
  if (T && T.registerPainter) {
    var paint = T.registerPainter;
    var fill = function (c, col, x, y, w, h) { c.fillStyle = col; c.fillRect(x, y, w, h); };
    var line = function (c, col, w, pts) {
      c.strokeStyle = col; c.lineWidth = w; c.beginPath();
      pts.forEach(function (q, i) { c[i ? 'lineTo' : 'moveTo'](q[0], q[1]); });
      c.stroke();
    };
    var disc = function (c, col, x, y, r) { c.fillStyle = col; c.beginPath(); c.arc(x, y, r, 0, TAU); c.fill(); };
    var words = function (c, text, x, y, px, col, font, align) {
      c.fillStyle = col; c.font = (font || 'bold') + ' ' + px + 'px Verdana, sans-serif';
      c.textAlign = align || 'center'; c.textBaseline = 'middle'; c.fillText(text, x, y);
    };
    var rnd = function (n) { var x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };

    // the edges of a ream: sheet upon sheet
    paint('ministry_ream', function (c) {
      fill(c, 'rgba(255,253,244,0.35)', 0, 0, 128, 128);
      for (var y = 2; y < 128; y += 5) {
        fill(c, y % 3 ? 'rgba(120,104,70,0.30)' : 'rgba(120,104,70,0.52)', 0, y, 128, y % 4 === 0 ? 2 : 1);
        if (rnd(y) > 0.72) fill(c, rnd(y * 3) > 0.5 ? 'rgba(220,60,50,0.75)' : 'rgba(60,120,190,0.65)', rnd(y * 7) * 100, y - 1, 12 + rnd(y * 5) * 14, 3);
      }
    });

    // filing drawers, two across and four down, each with its card and handle
    paint('ministry_drawers', function (c) {
      fill(c, 'rgba(10,50,40,0.30)', 0, 0, 128, 128);
      for (var i = 0; i < 2; i++) {
        for (var j = 0; j < 4; j++) {
          var x = 3 + i * 63, y = 3 + j * 31.5;
          fill(c, 'rgba(255,255,255,0.30)', x, y, 59, 27);
          fill(c, 'rgba(255,255,255,0.35)', x, y, 59, 2);
          fill(c, 'rgba(0,40,30,0.35)', x, y + 25, 59, 2);
          fill(c, '#fffdf4', x + 18, y + 5, 23, 8);
          fill(c, 'rgba(36,48,94,0.8)', x + 21, y + 8, 6 + rnd(i * 5 + j) * 10, 2);
          fill(c, '#c08a26', x + 20, y + 16, 19, 4);
          fill(c, '#ffd86a', x + 20, y + 16, 19, 1.5);
        }
      }
    });

    // the windows of the office front, and whoever is behind them
    var sash = function (c, back, draw) {
      fill(c, '#fffdf4', 0, 0, 128, 128);
      var g = c.createLinearGradient(0, 8, 0, 120);
      g.addColorStop(0, back[0]); g.addColorStop(1, back[1]);
      c.fillStyle = g; c.fillRect(8, 6, 112, 116);
      c.save(); c.beginPath(); c.rect(8, 6, 112, 116); c.clip();
      draw(c);
      c.restore();
      fill(c, '#fffdf4', 61, 6, 6, 116);
      fill(c, '#fffdf4', 8, 58, 112, 6);
      fill(c, 'rgba(255,255,255,0.35)', 14, 12, 10, 40);
      fill(c, 'rgba(0,30,50,0.25)', 8, 6, 112, 3);
    };
    var bust = function (c, x, y, s, top) {
      // a mannequin at a desk: the head, the shoulders
      c.fillStyle = top || '#6a5a48';
      c.beginPath(); c.moveTo(x - 20 * s, y + 40 * s); c.lineTo(x - 17 * s, y + 14 * s); c.lineTo(x + 17 * s, y + 14 * s);
      c.lineTo(x + 20 * s, y + 40 * s); c.closePath(); c.fill();
      fill(c, '#e8d9b8', x - 11 * s, y - 12 * s, 22 * s, 24 * s);
    };
    paint('ministry_win1', function (c) {
      sash(c, ['#ffe9a8', '#ffd070'], function () {
        bust(c, 38, 74, 1);
        fill(c, '#9a5428', 8, 106, 112, 16);
        fill(c, '#fffdf4', 78, 82, 24, 24);
        fill(c, 'rgba(0,0,0,0.2)', 78, 88, 24, 1.5); fill(c, 'rgba(0,0,0,0.2)', 78, 94, 24, 1.5); fill(c, 'rgba(0,0,0,0.2)', 78, 100, 24, 1.5);
        fill(c, '#2fbf7a', 92, 34, 26, 9); fill(c, '#ecb63e', 104, 43, 3, 20);
      });
    });
    paint('ministry_win2', function (c) {
      sash(c, ['#bfe6ff', '#7cc0f0'], function () {
        // the blind half down, a fern on the sill
        for (var y = 6; y < 58; y += 6) { fill(c, y % 12 ? '#f4ead0' : '#e4d4a8', 8, y, 112, 5); }
        fill(c, '#c8643a', 26, 102, 22, 20);
        c.strokeStyle = '#2c9a48'; c.lineWidth = 5; c.lineCap = 'round';
        for (var k = -3; k <= 3; k++) { c.beginPath(); c.moveTo(37, 102); c.quadraticCurveTo(37 + k * 6, 84, 37 + k * 11, 92 + Math.abs(k) * 2); c.stroke(); }
      });
    });
    paint('ministry_win3', function (c) {
      sash(c, ['#cfeeff', '#9ad4fa'], function () {
        // a stack of files against the glass
        for (var k = 0; k < 9; k++) {
          fill(c, ['#ffd86a', '#ff9ab0', '#8ed0ff', '#fffdf4', '#a4e8a0'][k % 5], 12 + rnd(k) * 6, 112 - k * 11, 44 + rnd(k * 3) * 6, 10);
          fill(c, ['#fffdf4', '#ffb35a', '#c9a4f4', '#ffd86a'][k % 4], 70 + rnd(k * 7) * 6, 112 - (k * 0.7) * 13, 44, 10);
        }
      });
    });
    paint('ministry_win4', function (c) {
      sash(c, ['#ffdf94', '#ffb95a'], function () {
        bust(c, 90, 70, 1.05);
        // on the telephone
        c.strokeStyle = '#161c3a'; c.lineWidth = 6; c.lineCap = 'round';
        c.beginPath(); c.moveTo(74, 62); c.quadraticCurveTo(68, 74, 76, 86); c.stroke();
        fill(c, '#9a5428', 8, 108, 112, 14);
        words(c, 'HELP', 34, 84, 17, '#dc3228');
        c.strokeStyle = '#fffdf4'; c.lineWidth = 2; c.strokeRect(12, 72, 44, 24);
      });
    });
    paint('ministry_win5', function (c) {
      sash(c, ['#a8dcff', '#e8f8ff'], function () {
        // a cat on the sill (all corners, like every cat here)
        fill(c, '#e08a3a', 34, 84, 46, 34); fill(c, '#e08a3a', 60, 62, 30, 28);
        c.fillStyle = '#e08a3a'; c.fillRect(60, 54, 8, 10); c.fillRect(82, 54, 8, 10);
        fill(c, '#fffdf4', 72, 78, 14, 10); fill(c, '#161c3a', 67, 70, 5, 5); fill(c, '#161c3a', 79, 70, 5, 5);
        fill(c, '#e08a3a', 24, 70, 10, 46); fill(c, '#b8641e', 40, 84, 5, 34); fill(c, '#b8641e', 52, 84, 5, 34);
      });
    });
    paint('ministry_sky', function (c) {
      sash(c, ['#4aa4f0', '#d6f0ff'], function () {
        c.fillStyle = 'rgba(255,255,255,0.92)';
        [[30, 84, 16], [48, 78, 20], [66, 86, 15], [96, 44, 11], [108, 40, 14]].forEach(function (q) { c.beginPath(); c.arc(q[0], q[1], q[2], 0, TAU); c.fill(); });
        fill(c, 'rgba(255,255,255,0.92)', 18, 84, 62, 14);
      });
    });

    paint('ministry_envelope', function (c) {
      fill(c, 'rgba(255,255,255,0.4)', 0, 0, 128, 128);
      line(c, 'rgba(90,70,40,0.75)', 4, [[2, 4], [64, 72], [126, 4]]);
      line(c, 'rgba(90,70,40,0.5)', 3, [[2, 124], [48, 58]]);
      line(c, 'rgba(90,70,40,0.5)', 3, [[126, 124], [80, 58]]);
      disc(c, '#dc3228', 64, 70, 11);
      disc(c, '#ff7a6a', 61, 67, 4);
    });

    paint('ministry_pigeonholes', function (c) {
      fill(c, '#7a4420', 0, 0, 128, 128);
      for (var i = 0; i < 6; i++) {
        for (var j = 0; j < 7; j++) {
          var x = 3 + i * 21, y = 3 + j * 18, k = i * 7 + j;
          fill(c, '#2a160c', x, y, 18, 15);
          if (rnd(k) > 0.2) {
            var n = 1 + Math.floor(rnd(k * 3) * 4);
            for (var q = 0; q < n; q++) fill(c, ['#fffdf4', '#ffe07a', '#ffb8c8', '#9cd0ff', '#fffdf4'][(k + q) % 5], x + 2 + q * 4, y + 3 + rnd(k + q) * 3, 3, 11);
          }
        }
      }
    });

    // the Archives' shelves: boxes, ledgers, and one shelf nobody has filled
    var shelves = function (c, seed) {
      fill(c, '#5a3c22', 0, 0, 128, 128);
      for (var j = 0; j < 5; j++) {
        var y = 4 + j * 25;
        fill(c, '#24160c', 4, y, 120, 20);
        var x = 6;
        while (x < 118) {
          var k = seed * 31 + j * 7 + x, w = (seed + j) % 3 === 0 ? 14 + rnd(k) * 5 : 4 + rnd(k) * 5, h = 13 + rnd(k * 3) * 6;
          w = Math.min(w, 122 - x);
          fill(c, (seed + j) % 3 === 0 ? ['#d8b884', '#c8a46a', '#e4c898'][Math.floor(rnd(k * 5) * 3)] :
            ['#a8242a', '#1f6a58', '#2c3f86', '#8a5a1e', '#ffd86a', '#6a2a6a', '#f8eed4'][Math.floor(rnd(k * 5) * 7)], x, y + 20 - h, w - 1, h);
          if ((seed + j) % 3 === 0) fill(c, '#fffdf4', x + 3, y + 20 - h + 4, w - 7, 5);
          else fill(c, '#ecb63e', x, y + 20 - h + 3, w - 1, 1.5);
          x += w;
          if (rnd(k * 11) > 0.93) x += 9;
        }
        fill(c, '#8a5f38', 0, y + 20, 128, 5);
      }
    };
    paint('ministry_shelf1', function (c) { shelves(c, 1); });
    paint('ministry_shelf2', function (c) { shelves(c, 2); });
    paint('ministry_shelf3', function (c) { shelves(c, 3); });

    // the Ministry's seal: a rubber stamp in a wreath of paperclips
    paint('ministry_seal', function (c) {
      disc(c, '#a81e1c', 64, 64, 62); disc(c, '#fff4d8', 64, 64, 56); disc(c, '#dc3228', 64, 64, 50); disc(c, '#fff4d8', 64, 64, 34);
      c.save(); c.translate(64, 64);
      for (var k = 0; k < 16; k++) {
        c.save(); c.rotate(k / 16 * TAU); c.translate(0, -42);
        c.strokeStyle = '#ffe07a'; c.lineWidth = 2.4; c.beginPath(); c.ellipse(0, 0, 3, 6, 0, 0, TAU); c.stroke();
        c.restore();
      }
      c.restore();
      fill(c, '#6e3718', 58, 38, 12, 22); disc(c, '#6e3718', 64, 38, 10); fill(c, '#ecb63e', 52, 58, 24, 5);
      fill(c, '#24305e', 46, 63, 36, 14); fill(c, '#dc3228', 46, 78, 36, 4);
    });

    // the Ministers, all of them, and the moustache that goes with the office
    var portrait = function (c, back, coat, tash, extra) {
      fill(c, back, 0, 0, 128, 128);
      fill(c, 'rgba(255,255,255,0.12)', 0, 0, 128, 40);
      fill(c, coat, 24, 92, 80, 36); fill(c, '#fffdf4', 54, 90, 20, 22); fill(c, '#dc3228', 60, 96, 8, 26);
      fill(c, '#e8d9b8', 42, 38, 44, 54);
      c.fillStyle = tash; c.beginPath(); c.moveTo(64, 72); c.quadraticCurveTo(46, 66, 34, 78); c.quadraticCurveTo(50, 84, 64, 76);
      c.quadraticCurveTo(78, 84, 94, 78); c.quadraticCurveTo(82, 66, 64, 72); c.fill();
      extra(c);
    };
    paint('ministry_portrait1', function (c) {
      portrait(c, '#1f5a50', '#24305e', '#6a5a48', function () { fill(c, '#161c3a', 36, 30, 56, 8); fill(c, '#161c3a', 44, 6, 40, 26); fill(c, '#dc3228', 44, 24, 40, 5); });
    });
    paint('ministry_portrait2', function (c) {
      portrait(c, '#5a2a4a', '#3a3d42', '#f4ecd8', function () {
        c.strokeStyle = '#ecb63e'; c.lineWidth = 3; c.beginPath(); c.arc(76, 58, 9, 0, TAU); c.stroke(); line(c, '#ecb63e', 2, [[84, 62], [90, 92]]);
        fill(c, '#f4ecd8', 40, 32, 48, 9);
      });
    });
    paint('ministry_portrait3', function (c) {
      portrait(c, '#8a5a1e', '#1f7a64', '#161c3a', function () { disc(c, '#161c3a', 64, 36, 24); fill(c, '#8a5a1e', 38, 38, 52, 3); fill(c, '#161c3a', 34, 36, 60, 5); });
    });

    // the posters
    var poster = function (c, back, head, foot, col, draw) {
      fill(c, back, 0, 0, 128, 128); draw(c);
      fill(c, col, 0, 0, 128, 26); words(c, head, 64, 14, 15, '#fffdf4');
      fill(c, col, 0, 106, 128, 22); words(c, foot, 64, 118, 11, '#fffdf4');
    };
    paint('ministry_poster1', function (c) {
      poster(c, '#ffe07a', 'SHARPEN UP', 'pencils save time', '#dc3228', function () {
        c.save(); c.translate(64, 66); c.rotate(-0.5);
        fill(c, '#1f7a64', -44, -9, 66, 18); fill(c, '#ecb63e', -52, -9, 9, 18); fill(c, '#ff9ab0', -62, -9, 11, 18);
        c.fillStyle = '#f0d0a0'; c.beginPath(); c.moveTo(22, -9); c.lineTo(46, 0); c.lineTo(22, 9); c.fill();
        c.fillStyle = '#161c3a'; c.beginPath(); c.moveTo(38, -3); c.lineTo(46, 0); c.lineTo(38, 3); c.fill();
        c.restore();
      });
    });
    paint('ministry_poster2', function (c) {
      poster(c, '#a4e8cc', 'IN TRIPLICATE', 'in triplicate', '#24305e', function () {
        ['#ffc4d2', '#ffe58a', '#fffdf4'].forEach(function (col, i) {
          fill(c, 'rgba(0,0,0,0.18)', 34 + i * 11, 36 + i * 7, 40, 50); fill(c, col, 32 + i * 11, 34 + i * 7, 40, 50);
          for (var k = 0; k < 4; k++) fill(c, 'rgba(36,48,94,0.6)', 37 + i * 11, 42 + i * 7 + k * 8, 28 - k * 4, 2);
        });
      });
    });
    paint('ministry_poster3', function (c) {
      poster(c, '#9cd0ff', 'THE CLOCK', 'is not your friend', '#a81e1c', function () {
        disc(c, '#fffdf4', 64, 66, 32); c.strokeStyle = '#161c3a'; c.lineWidth = 5; c.beginPath(); c.arc(64, 66, 32, 0, TAU); c.stroke();
        line(c, '#161c3a', 5, [[64, 66], [56, 86]]); line(c, '#dc3228', 4, [[64, 66], [50, 42]]);
      });
    });

    // forms: a heading, boxes to tick, lines to fill in, a stamp
    var formSheet = function (c, back, title, sub, mark, col) {
      fill(c, back, 0, 0, 128, 128);
      c.strokeStyle = 'rgba(36,48,94,0.8)'; c.lineWidth = 2; c.strokeRect(4, 4, 120, 120);
      words(c, title, 64, 16, 13, '#24305e');
      words(c, sub, 64, 28, 7, 'rgba(36,48,94,0.85)', 'normal');
      for (var y = 40; y < 100; y += 12) {
        fill(c, 'rgba(36,48,94,0.55)', 12, y + 7, 60 + rnd(y) * 40, 1.5);
        c.lineWidth = 1.5; c.strokeRect(106, y, 8, 8);
        if (rnd(y * 3) > 0.55) line(c, '#dc3228', 2, [[107, y + 4], [110, y + 8], [116, y - 2]]);
      }
      words(c, 'SIGN HERE', 34, 112, 8, '#dc3228');
      fill(c, '#24305e', 60, 116, 56, 1.5);
      if (mark) {
        c.save(); c.translate(70, 74); c.rotate(-0.32); c.globalAlpha = 0.86;
        c.strokeStyle = col; c.lineWidth = 4; c.strokeRect(-44, -13, 88, 26); words(c, mark, 0, 1, 17, col);
        c.restore();
      }
    };
    paint('ministry_form0', function (c) { formSheet(c, '#fffdf4', 'PERMISSION TO FINISH', 'form 1 of 1 (at last)', '', ''); });
    paint('ministry_form1', function (c) { formSheet(c, '#fffdf4', 'FORM 7-Q', 'request for a form', 'DENIED', '#dc3228'); });
    paint('ministry_form2', function (c) { formSheet(c, '#ffe58a', 'FORM 7-Q', 'office copy', 'LATE', '#24305e'); });
    paint('ministry_form3', function (c) { formSheet(c, '#ffc4d2', 'FORM 7-Q', 'copy of the copy', 'APPROVED', '#1f7a64'); });
  }

  // =============================================================== helpers
  /* A five-by-seven pixel alphabet, for the letter in the typewriter and the
     board in Reception: each letter as the fewest boxes that make it. */
  var FONT = {
    A: [14, 17, 17, 31, 17, 17, 17], B: [30, 17, 17, 30, 17, 17, 30], C: [14, 17, 16, 16, 16, 17, 14], D: [30, 17, 17, 17, 17, 17, 30],
    E: [31, 16, 16, 30, 16, 16, 31], F: [31, 16, 16, 30, 16, 16, 16], G: [14, 17, 16, 23, 17, 17, 14], H: [17, 17, 17, 31, 17, 17, 17],
    I: [14, 4, 4, 4, 4, 4, 14], J: [7, 2, 2, 2, 2, 18, 12], K: [17, 18, 20, 24, 20, 18, 17], L: [16, 16, 16, 16, 16, 16, 31],
    M: [17, 27, 21, 21, 17, 17, 17], N: [17, 25, 21, 19, 17, 17, 17], O: [14, 17, 17, 17, 17, 17, 14], P: [30, 17, 17, 30, 16, 16, 16],
    Q: [14, 17, 17, 17, 21, 18, 13], R: [30, 17, 17, 30, 20, 18, 17], S: [15, 16, 16, 14, 1, 1, 30], T: [31, 4, 4, 4, 4, 4, 4],
    U: [17, 17, 17, 17, 17, 17, 14], V: [17, 17, 17, 17, 17, 10, 4], W: [17, 17, 17, 21, 21, 21, 10], X: [17, 17, 10, 4, 10, 17, 17],
    Y: [17, 17, 10, 4, 4, 4, 4], Z: [31, 1, 2, 4, 8, 16, 31], '0': [14, 17, 19, 21, 25, 17, 14], '1': [4, 12, 4, 4, 4, 4, 14],
    '2': [14, 17, 1, 2, 4, 8, 31], '3': [31, 2, 4, 2, 1, 17, 14], '4': [2, 6, 10, 18, 31, 2, 2], '5': [31, 16, 30, 1, 1, 17, 14],
    '6': [6, 8, 16, 30, 17, 17, 14], '7': [31, 1, 2, 4, 8, 8, 8], '8': [14, 17, 17, 14, 17, 17, 14], '9': [14, 17, 17, 15, 1, 2, 12],
    '.': [0, 0, 0, 0, 0, 12, 12], ',': [0, 0, 0, 0, 12, 4, 8], '?': [14, 17, 1, 2, 4, 0, 4], ':': [0, 12, 12, 0, 12, 12, 0],
    '!': [4, 4, 4, 4, 4, 0, 4], '-': [0, 0, 0, 31, 0, 0, 0], "'": [12, 4, 8, 0, 0, 0, 0]
  };
  var GLYPHS = {};
  function glyph(ch) {
    if (GLYPHS[ch]) return GLYPHS[ch];
    var rows = FONT[ch], out = [], on = [], x, y;
    for (y = 0; rows && y < 7; y++) { on.push([]); for (x = 0; x < 5; x++) on[y].push((rows[y] >> (4 - x)) & 1); }
    for (y = 0; rows && y < 7; y++) {
      for (x = 0; x < 5; x++) {
        if (!on[y][x]) continue;
        // the bigger of the widest and the tallest box that starts here
        var w = 1, h = 1;
        while (x + w < 5 && on[y][x + w]) w++;
        while (y + h < 7 && on[y + h][x]) h++;
        if (w >= h) h = 1; else w = 1;
        for (var a = 0; a < w; a++) for (var b = 0; b < h; b++) on[y + b][x + a] = 0;
        out.push([x + w / 2 - 2.5, 3.5 - y - h / 2, w, h]);
      }
    }
    return (GLYPHS[ch] = out);
  }
  /* One letter in frame f: its middle at (x, y, z), ``s`` to a pixel. */
  function letter(pen, f, ch, x, y, z, s, col, o, deep) {
    var g = glyph(ch);
    for (var i = 0; i < g.length; i++) pen.part(f, 'box', [x + g[i][0] * s, y + g[i][1] * s, z], [g[i][2] * s, g[i][3] * s, deep || 0.08], col, o);
  }

  var frame, child, hash, point, approach, clamp;
  if (Rigs) {
    frame = Rigs.frame; child = Rigs.child; hash = Rigs.hash; point = Rigs.point; approach = Rigs.approach; clamp = Rigs.clamp;
  }
  var EMPTY = {};
  // how often the bells in Reception have been rung (``by`` which), and when
  var served = { n: 0, at: -99, rang: -99, by: {} };
  function twistOn(ctx) { var tw = ctx && ctx.twist ? ctx.twist() : null; return !!(tw && tw.on); }
  function clocks(ctx) {
    var c = ctx && ctx.clocks ? ctx.clocks() : null, t = Rigs.clock();
    return c && c.ht !== undefined ? c : { ht: t, hc: t, lc: t, bt: t };
  }
  function machine(ctx, look) {
    var list = ((ctx && ctx.extra ? ctx.extra() : null) || EMPTY).machines || [];
    for (var i = 0; i < list.length; i++) if (list[i].look === look) return list[i];
    return null;
  }
  function near(ctx, at, radius, dy) {
    var best = null, bd = radius, list = ctx && ctx.players ? ctx.players() : [];
    for (var i = 0; i < list.length; i++) {
      var q = list[i].pos;
      if (!q || Math.abs(q[1] - at[1]) > (dy || 12)) continue;
      var d = Math.hypot(q[0] - at[0], q[2] - at[2]);
      if (d < bd) { bd = d; best = list[i]; }
    }
    return best;
  }
  function sm(k) { k = k < 0 ? 0 : (k > 1 ? 1 : k); return k * k * (3 - 2 * k); }
  function frac(x) { return x - Math.floor(x); }
  function person(pen, f, o) { var F = global.SkySprintFolk; return F ? F.person(pen, f, o) : null; }
  function sign(text, bg, fg, w, h) { return 't~' + text + '~' + bg + '~' + fg + '~' + (w / h).toFixed(2); }
  /* A sheet of paper in frame f, lying in its x-z plane, bent by ``curl``. */
  function sheet(pen, f, w, d, curl, col, dec) {
    var a = child(f, [0, 0, 0], curl, 0, 0), b = child(f, [0, 0, 0], -curl, 0, 0);
    pen.part(a, 'box', [0, 0, d / 4], [w, 0.05, d / 2], col);
    pen.part(b, 'box', [0, 0, -d / 4], [w, 0.05, d / 2], col);
    if (dec) pen.part(a, 'box', [0, 0.04, d / 4], [w * 0.7, 0.03, d * 0.06], INK);
  }

  // ============================================================== machines
  if (SM) {
    var mod = SM.mod, smooth = SM.smooth, phase = SM.phase;
    var DOWN = 0.12, HELD = 0.95, UP = 1.25, BAR_H = 2.5, BAR_LIFT = 0.25, BAR_T = 1.2;

    /* The typewriter's keyboard: Keys in the rules. */
    SM.register('ministry_keys', {
      clock: 'hammer',
      init: function (m) {
        var s = m.s, rows = {}, zs = [];
        m.n = s.keys.length;
        m.bodies = m.n + 1;
        m.hits = s.keys.map(function () { return []; });
        s.strokes.forEach(function (q) { m.hits[q[1]].push(q[0]); });
        s.keys.forEach(function (q) { if (!rows[q[2]]) zs.push(q[2]); rows[q[2]] = [q[1], q[4]]; });
        zs.sort(function (a, b) { return a - b; });
        m.low = Math.min.apply(null, zs.map(function (z) { return rows[z][0]; }));
        m.mid = (zs[0] + zs[zs.length - 1]) / 2;
        m.bar = zs.map(function (z) {
          var y = rows[z][0] - m.low;
          return [0, z - m.mid, BAR_T, rows[z][1] + 1.4, y + BAR_LIFT, y + BAR_LIFT + BAR_H];
        });
      },
      offset: function (m, k, t) {
        var period = m.s.period, u = mod(t + (m.s.ph || 0), period), deep = 0, hits = m.hits[k];
        for (var i = 0; i < hits.length; i++) {
          var x = mod(u - hits[i], period);
          if (x < UP) deep = Math.max(deep, x < DOWN ? smooth(x / DOWN) : (x < HELD ? 1 : 1 - smooth((x - HELD) / (UP - HELD))));
        }
        return -deep * m.s.dip;
      },
      /* Seconds until key ``k`` is struck again (for the warning). */
      struckIn: function (m, k, t) {
        var period = m.s.period, u = mod(t + (m.s.ph || 0), period), best = 99, hits = m.hits[k];
        for (var i = 0; i < hits.length; i++) best = Math.min(best, mod(hits[i] - u, period));
        return best;
      },
      returning: function (m, t) {
        var v = mod(t + (m.s.ph || 0), m.s.line), a = m.s.sweep[0], b = m.s.sweep[1];
        return a <= v && v <= b ? (v - a) / (b - a) : -1;
      },
      pose: function (m, k, t) {
        if (k < m.n) {
          var q = m.s.keys[k];
          return [q[0], q[1] + this.offset(m, k, t), q[2], 0];
        }
        var f = this.returning(m, t);
        if (f < 0) return null;
        return [m.s.bar[0] + (m.s.bar[1] - m.s.bar[0]) * f, m.low, m.mid, 0];
      },
      shapes: function (m, k) {
        if (k < m.n) return [[0, 0, m.s.keys[k][3], m.s.keys[k][4], -m.s.h, 0]];
        return m.bar;
      },
      draw: function (pen, m, t, ctx) {
        var s = m.s, self = this, far = pen.away([s.keys[0][0] + 30, m.low, m.mid]);
        for (var k = 0; k < m.n; k++) {
          var q = s.keys[k], off = this.offset(m, k, t), soon = this.struckIn(m, k, t), warn = soon < 0.75 ? 1 - soon / 0.75 : 0;
          var f = frame([q[0], q[1] + off, q[2]], 0, 1), w = q[3], d = q[4];
          pen.part(f, 'rbox', [0, -0.55, 0], [w, 1.1, d], warn ? '#ffcdb4' : '#fff0c4');
          pen.part(f, 'box', [0, -1.35, 0], [w - 0.5, 0.6, d - 0.5], warn > 0 ? RED : BRASS, { m: warn > 0 ? 'neon' : 'metal' });
          if (far < 230) pen.part(f, 'box', [0, -5.6, 0], [1.0, 8.0, 1.0], STEEL, { m: 'metal' });
          var ch = s.chars.charAt(k);
          if (far < 190) {
            var word = ch === ' ' ? 'SPACE' : (ch === '<' || ch === '>' ? 'SHIFT' : ch), px = word.length > 1 ? 0.34 : 0.46;
            var face = child(f, [0, 0.03, 0], -PI / 2, 0, 0);
            for (var c = 0; c < word.length; c++) letter(pen, face, word.charAt(c), (c - (word.length - 1) / 2) * px * 6.4, 0, 0, px, warn ? RED : INK, null, 0.06);
          }
        }
        // the carriage return: a stepped brass bar, parked at the right hand
        // end, that lifts, rings, and comes across
        var v = mod(t + (s.ph || 0), s.line), run = this.returning(m, t), x, lift = 0;
        if (run >= 0) x = s.bar[0] + (s.bar[1] - s.bar[0]) * run;
        else {
          var back = v > s.sweep[1] ? (v - s.sweep[1]) / (s.line - s.sweep[1]) : 1;
          x = s.bar[1] + (s.bar[0] + 3 - s.bar[1]) * sm(back);
          lift = v > s.sweep[1] ? Math.sin(back * PI) * 13 + 7 * sm(back) : (v > s.sweep[0] - 0.8 ? 7 * (1 - sm((v - s.sweep[0] + 0.8) / 0.75)) : 7);
        }
        var g = frame([x, m.low + lift, m.mid], 0, 1), hot = v > s.sweep[0] - 0.8 && v < s.sweep[1];
        m.bar.forEach(function (b, i) {
          pen.part(g, 'box', [0, (b[4] + b[5]) / 2, b[1]], [b[2], b[5] - b[4], b[3]], BRASS, { m: 'metal' });
          pen.part(g, 'box', [-0.02, b[5] - 0.35, b[1]], [b[2] + 0.12, 0.7, b[3] + 0.02], hot ? RED : RED_2, { m: hot ? 'neon' : undefined });
          if (i) pen.part(g, 'box', [0, (b[4] + b[5]) / 2 + 0.5, b[1] - b[3] / 2], [b[2] + 0.4, b[5] - b[4] + 1.0, 0.5], BRASS_2, { m: 'metal' });
        });
        // its arm, up over the case to the carriage
        var top = point(g, [0, 5.4, m.bar[0][1] - 3.0]);
        pen.rod(top, [x, m.low + 13 + lift * 0.4, m.mid - 24], 0.9, BRASS_2, { m: 'metal' }, 'box');
        pen.part(g, 'box', [0, 4.6, m.bar[0][1] - 3.0], [1.0, 3.4, 1.0], BRASS_2, { m: 'metal' });
        // the strokes and the bell
        var st = m.st, u = mod(t + (s.ph || 0), s.period), which = -1;
        for (var i = 0; i < s.strokes.length; i++) if (s.strokes[i][0] <= u) which = i; else break;
        if (st.which !== which) {
          st.which = which;
          var key = which >= 0 ? s.keys[s.strokes[which][1]] : null;
          if (key && u - s.strokes[which][0] < 0.3) SM.play(ctx, 'ss_ministry_clack', [key[0], key[1], key[2]], 0.55);
        }
        var bell = Math.floor((t + (s.ph || 0) - s.sweep[0] + 0.8) / s.line);
        if (st.bell !== bell) { if (st.bell !== undefined) SM.play(ctx, 'ss_ministry_bell', [s.bar[0], m.low, m.mid], 0.9); st.bell = bell; }
      },
      heard: function (m, e, msg, ctx) {
        if (e === 'shove' && msg.n === m.n) {
          SM.play(ctx, 'ss_ministry_zip', SM.where(ctx, msg), 0.8);
          if (msg.me && ctx.toast) ctx.toast('Carriage return! Back to the start of the line', 'bad');
        }
      }
    });

    /* The casements: Casement in the rules. */
    var BEADS = [0.9, 2.3, 3.7, 5.0];
    SM.register('ministry_casement', {
      clock: 'hammer',
      init: function (m) { m.bodies = m.s.leaves.length; },
      at: function (m, k, t) { return phase(t, m.s.period, (m.s.ph || 0) + m.s.leaves[k][5]); },
      angle: function (m, k, t) {
        var x = this.at(m, k, t), o = m.s.open, f;
        if (x < o[0]) f = 1 - Math.pow(1 - x / o[0], 2);
        else if (x < o[1]) f = 1;
        else if (x < o[2]) f = 1 - smooth((x - o[1]) / (o[2] - o[1]));
        else f = 0;
        return f * PI / 2;
      },
      pose: function (m, k, t) { var q = m.s.leaves[k]; return [q[0], q[1], q[2], -this.angle(m, k, t)]; },
      shapes: function (m, k) {
        var h = m.s.leaves[k][4];
        return BEADS.map(function (r) { return [-r, 0, 1.3, 1.3, 0, h]; });
      },
      touch: function (m, body, t, dt) {
        var pos = body.pos;
        for (var k = 0; k < m.s.leaves.length; k++) {
          var q = m.s.leaves[k], out = q[2] - pos[2], along = q[0] - pos[0];
          if (!(-1.6 < along && along < q[3] + 1.0 && -0.5 < out && out < q[3] + 1.2 && q[1] - 3.0 < pos[1] && pos[1] < q[1] + q[4])) continue;
          if (this.at(m, k, t) < m.s.open[0] + 0.02) {
            var a = this.angle(m, k, t), far = Math.hypot(along, out);
            if (far < q[3] + 0.8 && Math.abs(Math.atan2(out, along) - a) * far < 2.2) {
              return { knock: [Math.sin(a) * 0.5, -1.0, 27, 12], e: 'opened', n: k };
            }
          }
          return null;
        }
        return null;
      },
      draw: function (pen, m, t, ctx) {
        for (var k = 0; k < m.bodies; k++) {
          var q = m.s.leaves[k], x = this.at(m, k, t), a = this.angle(m, k, t), w = q[3], h = q[4];
          var shake = x > m.s.rattle ? Math.sin(t * 70 + k) * 0.05 * (x - m.s.rattle) / (1 - m.s.rattle) : 0;
          var bounce = x > m.s.open[0] && x < m.s.open[0] + 0.12 ? Math.sin((x - m.s.open[0]) * 90) * 0.06 * (1 - (x - m.s.open[0]) / 0.12) : 0;
          var f = child(frame([q[0], q[1], q[2] - 0.3], 0, 1), [0, 0, 0], 0, -(a + bounce) + shake, 0);
          // the sash, its panes, a brass stay
          pen.part(f, 'box', [-0.25, h / 2, 0], [0.5, h, 0.45], PAPER);
          pen.part(f, 'box', [-w + 0.25, h / 2, 0], [0.5, h, 0.45], PAPER);
          pen.part(f, 'box', [-w / 2, 0.3, 0], [w, 0.6, 0.45], PAPER);
          pen.part(f, 'box', [-w / 2, h - 0.3, 0], [w, 0.6, 0.45], PAPER);
          pen.part(f, 'box', [-w / 2, h / 2, 0], [w, 0.35, 0.4], PAPER);
          pen.part(f, 'box', [-w / 2, h / 2, 0], [0.35, h, 0.4], PAPER);
          pen.part(f, 'box', [-w / 2, h / 2, 0], [w - 0.6, h - 0.8, 0.16], '#bfe8ff', { m: 'glass', a: 0.55 });
          pen.part(f, 'box', [-w + 0.5, h / 2 - 0.4, -0.4], [0.3, 1.0, 0.4], BRASS, { m: 'metal' });
          if (x > m.s.rattle && pen.away(q) < 160) {
            // about to go: the catch jumping, a red light over it
            pen.part(frame([q[0] - w / 2, q[1] + h + 1.0, q[2] - 0.8], 0, 1), 'box', [0, 0, 0], [w + 0.6, 0.35, 0.3], '#ff5a3a', { m: 'neon', a: 0.5 + 0.5 * Math.sin(t * 40) });
          }
          var down = (m.st.open = m.st.open || {}), go = Math.floor((t + (m.s.ph || 0) + q[5]) / m.s.period);
          if (down[k] !== go) { if (down[k] !== undefined) SM.play(ctx, 'ss_ministry_window', q, 0.7); down[k] = go; }
        }
      },
      heard: function (m, e, msg, ctx) { if (e === 'opened' || e === 'shove') SM.play(ctx, 'sm_shove', SM.where(ctx, msg), 0.9); }
    });

    /* The paternoster: Lift in the rules (a mover, and a nudge). */
    var MOVER = SM.KINDS.mover;
    SM.register('ministry_lift', {
      clock: MOVER.clock,
      init: MOVER.init,
      place: MOVER.place,
      pose: MOVER.pose,
      touch: function (m, body, t, dt) {
        var on = body.on;
        if (!on || body.airborne) return null;
        var bits = String(on).split(':');
        if (+bits[0] !== m.id) return null;
        var q = this.pose(m, +bits[1], t), below = null;
        m.s.floors.forEach(function (f) { if (f <= q[1] + 0.4) below = f; });
        if (below === null || q[1] - below < 1.9 || body.pos[0] > m.s.sill + 2.1) return null;
        return { push: [16, 0] };
      },
      draw: function (pen, m, t, ctx) {
        var s = m.s, w = s.size[0], d = s.size[2], h = 11.4;
        for (var k = 0; k < m.bodies; k++) {
          var q = this.pose(m, k, t), f = frame([q[0], q[1], q[2]], 0, 1), up = q[2] > s.shaft;
          if (pen.away(q) > 190) continue;
          pen.part(f, 'box', [0, -0.4, 0], [w, 0.8, d], WOOD, { st: 1 });
          pen.part(f, 'box', [-w / 2 + 0.2, -0.42, 0], [0.5, 0.9, d + 0.1], up ? YELLOW : RED);
          // (three walls of panelling and a lamp: open on your side)
          pen.part(f, 'box', [w / 2 - 0.15, h / 2, 0], [0.3, h, d - 0.2], WOOD_2);
          pen.part(f, 'box', [w / 2 - 0.36, 2.0, 0], [0.16, 3.4, d - 1.4], WOOD);
          pen.part(f, 'box', [0, h - 0.2, 0], [w, 0.4, d], BRASS, { m: 'metal' });
          pen.part(f, 'box', [0.4, h - 0.6, 0], [2.4, 0.4, 2.4], LAMP, { m: 'neon' });
          pen.part(f, 'box', [w / 2 - 0.5, 4.4, 0], [0.4, 0.4, d - 1.6], BRASS, { m: 'metal' });
          // somebody going down who meant to go up
          if (!up && k % 3 === 0 && q[1] > 0 && q[1] < 80) person(pen, child(f, [1.2, 0, 0], 0, -PI / 2, 0), Mannequin_idle(t, k, { hat: 'bowler', hold: 'bag' }));
        }
        // the chains
        for (var z = -1; z <= 1; z += 2) {
          pen.rod([s.pts[0][0] + 3.6, -8, s.shaft + z * 6], [s.pts[0][0] + 3.6, 92, s.shaft + z * 6], 0.35, STEEL, { m: 'metal' }, 'box');
        }
      },
      heard: function (m, e, msg, ctx) { if (e === 'ride' && msg.me) SM.play(ctx, 'ss_ministry_ding', SM.where(ctx, msg), 0.7); }
    });

    /* The paper planes: Plane in the rules (a mover; its look is below). */
    SM.register('ministry_plane', { clock: MOVER.clock, init: MOVER.init, place: MOVER.place, pose: MOVER.pose,
      heard: function (m, e, msg, ctx) { if (e === 'ride' && msg.me) SM.play(ctx, 'ss_ministry_flap', SM.where(ctx, msg), 0.8); } });

    /* Two things to press E at: Desk, Bell and Seal in the rules. */
    var atDesk = function (m, body) {
      var q = m.s.rect, at = body && body.pos;
      return !!at && q[0] <= at[0] && at[0] <= q[1] && q[2] <= at[2] && at[2] <= q[3] && Math.abs(at[1] - m.s.y) < 4;
    };
    var press = function (m, body, ctx, e) {
      if (!atDesk(m, body)) return false;
      var now = Rigs.clock();
      if (now - (m.st.pressed === undefined ? -9 : m.st.pressed) < 0.75) return true;
      m.st.pressed = now;
      ctx.tell(m, e);
      return true;
    };
    var EXCUSES = ['Somebody will be with you shortly. In March.', 'That bell is for emergencies. Please fill in Form 4.', 'The queue has moved! You are still number 7,000,412.',
                   'This counter is closed for the opening of another counter.', 'Your call is important to somebody, somewhere.'];
    SM.register('ministry_bell', {
      clock: 'hazard',
      init: function (m) { m.bodies = 0; served.by[m.id] = served.n = 0; served.at = -99; },
      touch: function () { return null; },
      state: function (m, n) {
        if (served.by[m.id] === n) return;
        served.by[m.id] = n;
        var all = 0;
        for (var id in served.by) all += served.by[id];
        if (all !== served.n) { served.at = all > served.n ? Rigs.clock() : -99; served.n = all; }
      },
      prompt: function (m, body) { return atDesk(m, body) ? 'Press E to ring for service' : ''; },
      use: function (m, body, ctx) { return press(m, body, ctx, 'rang'); },
      draw: function (pen, m, t) {
        if (pen.away(m.s.p) > 90) return;
        var age = t - (m.st.rang === undefined ? -99 : m.st.rang), shake = age < 0.9 ? Math.sin(age * 60) * 0.12 * (1 - age / 0.9) : 0;
        var f = child(frame(m.s.p, 0, 1), [0, 0, 0], shake, 0, shake * 0.7);
        pen.part(f, 'cyl', [0, 0.1, 0], [1.3, 0.2, 1.3], INK_2);
        pen.part(f, 'sph', [0, 0.42, 0], [1.16, 0.84, 1.16], BRASS, { m: 'metal' });
        pen.part(f, 'cyl', [0, age < 0.12 ? 0.84 : 0.94, 0], [0.26, 0.24, 0.26], RED);
        if (age < 0.7) pen.part(f, 'torus', [0, 0.5, 0], [1.4 + age * 5, 0.08, 1.4 + age * 5], '#fff0b0', { m: 'neon', a: 0.6 * (1 - age / 0.7) });
      },
      heard: function (m, e, msg, ctx) {
        m.st.rang = served.rang = Rigs.clock();
        SM.play(ctx, 'ss_ministry_ding', m.s.p, 1);
        if (msg.me && ctx.toast) ctx.toast(EXCUSES[(m.st.k = (m.st.k || 0) + 1) % EXCUSES.length]);
      }
    });
    SM.register('ministry_seal', {
      clock: 'hazard',
      init: function (m) { m.bodies = 0; },
      touch: function () { return null; },
      state: function (m, marks) { m.st.marks = marks; },
      prompt: function (m, body) { return atDesk(m, body) ? 'Home! Press E to stamp the form' : ''; },
      use: function (m, body, ctx) { return press(m, body, ctx, 'stamped'); },
      draw: function (pen, m, t) {
        var words = m.s.words, marks = m.st.marks || [], falls = m.st.falls || [], i;
        if (pen.away([m.s.rect[0], m.s.y, m.s.rect[2]]) > 200) return;
        for (i = 0; i < marks.length; i++) {
          var q = marks[i], word = words[q[3]], ink = word === 'APPROVED' ? '#1f9a5a' : (word === 'DENIED' || word === 'LOST' ? RED : INK);
          pen.part(frame([q[0], m.s.y + 0.1 + i * 0.008, q[1]], q[2] + PI, 1), 'box', [0, 0, 0], [5.0, 1.9, 0.05], '#fffdf4',
                   { rx: -PI / 2, dec: sign(word, '#fffdf4', ink, 5.0, 1.9) });
        }
        // the stamp itself, down and up again
        for (i = 0; i < falls.length; i++) {
          var u = t - falls[i][2];
          if (u < 0 || u > 0.8) continue;
          var y = u < 0.14 ? 16 * (1 - u / 0.14) : (u < 0.34 ? 0 : 20 * sm((u - 0.34) / 0.46)), f = frame([falls[i][0], m.s.y + 0.3 + y, falls[i][1]], falls[i][3] + PI, 1), a = u < 0.5 ? 1 : 1 - (u - 0.5) / 0.3;
          pen.part(f, 'box', [0, 0.3, 0], [5.4, 0.6, 2.4], RED, { a: a });
          pen.part(f, 'box', [0, 0.85, 0], [5.0, 0.5, 2.0], BRASS, { a: a });
          pen.part(f, 'cyl', [0, 2.3, 0], [1.1, 2.6, 1.1], WOOD, { a: a });
          pen.part(f, 'sph', [0, 4.1, 0], [2.0, 1.8, 2.0], WOOD_2, { a: a });
        }
      },
      heard: function (m, e, msg, ctx) {
        var at = ctx.playerPos ? ctx.playerPos(msg.id) : null, now = Rigs.clock();
        if (!at) return;
        m.st.falls = (m.st.falls || []).filter(function (q) { return now - q[2] < 0.8; });
        m.st.falls.push([at[0], at[2], now, ctx.playerYaw ? ctx.playerYaw(msg.id) : 0]);
        SM.play(ctx, 'ss_ministry_stamp', [at[0], at[1], at[2]], msg.me ? 0.9 : 0.4);
      }
    });

    /* The executive toy: Cradle in the rules. */
    SM.register('ministry_cradle', {
      clock: 'hammer',
      init: function (m) { m.bodies = 2; },
      swing: function (m, k, t) {
        var x = phase(t, m.s.period, m.s.ph) - 0.5 * k;
        if (!(x >= 0 && x < 0.5)) return [0, 0];
        return [m.s.amp * Math.sin(2 * PI * x), x < 0.25 ? 1 : -1];
      },
      pose: function (m, k, t) {
        var p = m.s.p, side = k === 0 ? -1 : 1, a = this.swing(m, k, t)[0];
        return [p[0], p[1] - m.s.len * Math.cos(a), p[2] + side * (m.s.off + m.s.len * Math.sin(a)), 0];
      },
      shapes: function (m) { var r = m.s.r; return [[0, 0, r * 1.7, r * 1.7, -r * 0.85, r * 0.85]]; },
      touch: function (m, body, t, dt) {
        var pos = body.pos, r = m.s.r;
        for (var k = 0; k < 2; k++) {
          var g = this.swing(m, k, t);
          if (g[0] < 0.03) continue;
          var q = this.pose(m, k, t);
          if (Math.abs(pos[0] - q[0]) < r + 0.9 && Math.abs(pos[2] - q[2]) < r + 0.7 && pos[1] < q[1] + r && pos[1] + 5.4 > q[1] - r) {
            return { knock: [-0.5, (k === 0 ? -1 : 1) * g[1], 28, 14], e: 'clacked', n: k };
          }
        }
        return null;
      },
      draw: function (pen, m, t, ctx) {
        var p = m.s.p, r = m.s.r, wide = m.s.wide, self = this;
        for (var k = -2; k <= 2; k++) {
          var end = Math.abs(k) === 2, q = end ? this.pose(m, k < 0 ? 0 : 1, t) : [p[0], p[1] - m.s.len, p[2] + k * 4.4];
          for (var s = -1; s <= 1; s += 2) pen.rod([p[0] + s * wide, p[1], p[2] + k * 4.4], [q[0] + s * 0.3, q[1] + r * 0.8, q[2]], 0.14, INK_2, null, 'box');
          if (!end) continue;
          pen.part(frame(q, 0, 1), 'sph', [0, 0, 0], [r * 2, r * 2, r * 2], STEEL, { m: 'metal' });
          pen.part(frame(q, 0, 1), 'cyl', [0, r * 0.9, 0], [1.0, 0.6, 1.0], BRASS, { m: 'metal' });
        }
        var beat = Math.floor((t + (m.s.ph || 0)) / (m.s.period / 2));
        if (m.st.beat !== beat) { if (m.st.beat !== undefined) SM.play(ctx, 'ss_ministry_clink', p, 0.8); m.st.beat = beat; }
      },
      heard: function (m, e, msg, ctx) {
        if (e !== 'clacked') return;
        SM.play(ctx, 'ss_ministry_clink', SM.where(ctx, msg), 1.0);
        if (msg.me && ctx.toast) ctx.toast('Conservation of momentum. Mostly yours.', 'bad');
      }
    });

    /* Returned to sender: Returned in the rules. */
    SM.register('ministry_return', {
      clock: 'hazard',
      touch: function (m, body, t, dt) {
        var p = body.pos;
        for (var i = 0; i < m.s.zones.length; i++) {
          var z = m.s.zones[i];
          if (z[0] <= p[0] && p[0] <= z[1] && z[2] <= p[1] && p[1] <= z[3] && z[4] <= p[2] && p[2] <= z[5]) return { back: true, e: m.s.e };
        }
        return null;
      },
      heard: function (m, e, msg, ctx) {
        if (e === 'shredded') SM.play(ctx, 'ss_ministry_shred', SM.where(ctx, msg), 1.0);
        else SM.play(ctx, 'ss_ministry_thump', SM.where(ctx, msg), 0.8);
        if (msg.me && ctx.toast) ctx.toast(e === 'shredded' ? 'Shredded! Please apply again' : 'Returned to sender', 'bad');
      }
    });

    // --------------------------------------------------- the stock ones' looks
    /* The cliffs' drawers: the front with its card and handle, the sides, and
       a row of files standing in it, tabs up, to run over. */
    SM.look('ministry_drawer', function (pen, m, t, ctx) {
      var s = m.s, D = SM.KINDS.drawers;
      var names = ['A', 'B TO B', 'C', 'NOT C', 'D (LATE)', 'UP'];
      for (var k = 0; k < m.bodies; k++) {
        var at = D.pose(m, k, t), q = s.drawers[k], out = D.out(m, k, t), w = q[3], d = q[4], h = s.h;
        var f = frame([at[0], at[1], at[2]], 0, 1);
        pen.part(f, 'box', [0, -h / 2, d / 2 - 0.35], [w + 0.5, h + 0.2, 0.7], RED);
        pen.part(f, 'box', [0, -h / 2 + 0.55, d / 2 + 0.06], [4.2, 1.2, 0.14], PAPER, { dec: sign(names[k % 6], PAPER, INK, 4.2, 1.2) });
        pen.part(f, 'box', [0, -h / 2 - 0.75, d / 2 + 0.36], [2.6, 0.5, 0.6], BRASS, { m: 'metal' });
        if (out < 0.02) continue;
        pen.part(f, 'box', [-w / 2 + 0.2, -h / 2 - 0.1, -0.35], [0.4, h - 0.2, d - 0.7], TEAL);
        pen.part(f, 'box', [w / 2 - 0.2, -h / 2 - 0.1, -0.35], [0.4, h - 0.2, d - 0.7], TEAL);
        pen.part(f, 'box', [0, -h + 0.3, -0.35], [w - 0.4, 0.4, d - 0.7], TEAL_2);
        for (var i = 0; i < 7; i++) {
          var z = d / 2 - 1.1 - i * 0.74, col = ['#ffd86a', '#ff9ab0', '#8ed0ff', '#a4e8a0', '#fffdf4', '#ffb35a', '#c9a4f4'][(i + k * 2) % 7];
          pen.part(f, 'box', [0, -h / 2 + 0.1, z], [w - 1.0, h - 0.2, 0.6], col);
          pen.part(f, 'box', [-w / 2 + 1.4 + ((i * 1.7) % (w - 3)), 0.12, z], [1.3, 0.34, 0.5], PAPER);
        }
        // the light that says it is coming in again
        var x = phase(t, s.period, (s.ph || 0) + q[5]), shut = s.keys[1][0];
        if (x > shut - 0.14 && x < shut + 0.09) pen.part(f, 'box', [0, 0.1, d / 2 - 0.35], [w + 0.5, 0.14, 0.72], '#ff5a3a', { m: 'neon', a: 0.5 + 0.5 * Math.sin(t * 30) });
      }
    });

    /* The regulations: forms the size of walls, headed, ruled and boxed, the
       ways through cut along the dotted line. */
    SM.look('ministry_forms', {
      draw: function (pen, m, t, ctx) {
        var s = m.s, W = SM.KINDS.walls, tint = [PAPER, '#ffe9a0', '#ffd0dc', '#cfe8ff'];
        for (var k = 0; k < m.bodies; k++) {
          var at = W.pose(m, k, t);
          if (!at) continue;
          var wave = W.wave(m, k, t), n = mod(wave[0], s.cuts.length), cut = s.cuts[n], age = wave[1];
          var drop = age < 0.4 ? (1 - sm(age / 0.4)) * 13 : 0, col = tint[mod(wave[0], 4)];
          var f = frame([at[0], at[1] + drop, at[2]], 0, 1), th = s.th;
          cut.bricks.forEach(function (b, i) {
            var u = (b[0] + b[1]) / 2, v = (b[2] + b[3]) / 2, w = b[1] - b[0], h = b[3] - b[2];
            pen.part(f, 'box', [u, v, 0], [w, h, th], col);
            // the lines to fill in, both sides
            if (w > 2.4) {
              var rows = Math.floor((h - 1.2) / 1.7);
              for (var r = 0; r < rows && r < 7; r++) {
                var y = b[2] + 1.0 + r * 1.7;
                pen.part(f, 'box', [u - w * 0.06, y, 0], [w * (0.5 + 0.28 * hash(n * 7 + i * 3 + r)), 0.14, th + 0.1], INK);
                if (w > 4 && r % 2 === 0) pen.part(f, 'box', [b[1] - 1.0, y + 0.35, 0], [0.8, 0.8, th + 0.08], hash(n + r * 5) > 0.5 ? RED : INK);
              }
            }
          });
          // the heading, right across the top
          var head = (s.heads || [])[n] || '';
          pen.part(f, 'box', [0, s.h - 1.5, 0], [s.w - 1.0, 2.2, th + 0.16], INK);
          if (pen.away(at) < 170) {
            pen.part(f, 'box', [0, s.h - 1.5, 0], [s.w - 1.6, 1.8, th + 0.26], INK, { dec: sign(head, INK, PAPER, s.w - 1.6, 1.8) });
            pen.part(child(f, [0, 0, 0], 0, PI, 0), 'box', [0, s.h - 1.5, 0], [s.w - 1.6, 1.8, th + 0.24], INK, { dec: sign(head, INK, PAPER, s.w - 1.6, 1.8) });
          }
          pen.part(f, 'box', [0, s.h + 0.2, 0], [s.w + 0.2, 0.4, th + 0.3], BRASS, { m: 'metal' });
          // cut here: red dashes round every way through
          cut.holes.forEach(function (h) {
            var v1 = Math.min(h[3], s.h - 2.7), v0 = h[2], w = h[1] - h[0], z = th + 0.2, q;
            for (q = 0; q < Math.floor((v1 - v0) / 1.2); q++) {
              pen.part(f, 'box', [h[0] + 0.12, v0 + 0.6 + q * 1.2, 0], [0.3, 0.7, z], RED, { m: 'neon' });
              pen.part(f, 'box', [h[1] - 0.12, v0 + 0.6 + q * 1.2, 0], [0.3, 0.7, z], RED, { m: 'neon' });
            }
            for (q = 0; q < Math.floor(w / 1.2); q++) {
              if (h[3] < s.h - 0.1) pen.part(f, 'box', [h[0] + 0.6 + q * 1.2, h[3] - 0.12, 0], [0.7, 0.3, z], RED, { m: 'neon' });
              if (v0 > 0.1) pen.part(f, 'box', [h[0] + 0.6 + q * 1.2, v0 + 0.12, 0], [0.7, 0.3, z], RED, { m: 'neon' });
            }
          });
        }
        var w0 = Math.floor((t + (s.ph || 0)) / s.period);
        if (m.st.wave !== w0) { m.st.wave = w0; SM.play(ctx, 'ss_ministry_press', s.a, 0.7); }
      },
      heard: function (m, e, msg, ctx) {
        if (e !== 'shove') return false;
        SM.play(ctx, 'sm_shove', SM.where(ctx, msg), 0.8);
        return true;
      }
    });

    /* The rubber stamps: a red (or a green) foot, the word on every side of the
       block, a turned handle, a rod up to the trolley on the gantry. */
    SM.look('ministry_stamp', {
      draw: function (pen, m, t, ctx) {
        var s = m.s, S = SM.KINDS.stamp, W = s.words || ['DENIED'];
        for (var j = 0; j < m.heads; j++) {
          var h = S.head(m, j, t), x = h[4], n = mod(h[5] + j, W.length), word = W[n], good = word === 'APPROVED';
          var ink = good ? '#1f9a5a' : (word === 'PENDING' ? INK : RED), f = frame([h[0], s.y + h[1], h[2]], 0, 1);
          pen.part(f, 'box', [0, 0.4, 0], [s.w, 0.8, s.d], ink);
          pen.part(f, 'box', [0, 0.8 + 1.4, 0], [s.w - 0.3, 2.8, s.d - 0.3], CREAM);
          pen.part(f, 'box', [0, 3.75, 0], [s.w + 0.2, 0.5, s.d + 0.2], BRASS, { m: 'metal' });
          pen.part(f, 'box', [0, s.th - 0.3, 0], [s.w * 0.7, 0.8, s.d * 0.7], WOOD_2);
          pen.part(f, 'cyl', [0, s.th + 1.9, 0], [2.2, 4.0, 2.2], WOOD);
          pen.part(f, 'cyl', [0, s.th + 0.5, 0], [3.2, 0.8, 3.2], BRASS, { m: 'metal' });
          pen.part(f, 'sph', [0, s.th + 4.6, 0], [4.2, 3.6, 4.2], WOOD);
          for (var q = 0; q < 4; q++) {
            var g = child(f, [0, 0, 0], 0, q * PI / 2, 0);
            pen.part(g, 'box', [0, 2.2, s.d / 2 - 0.1], [s.w - 0.8, 1.9, 0.14], CREAM, { dec: sign(word, CREAM, ink, s.w - 0.8, 1.9) });
          }
          // the rod and its trolley, up on the rails
          var rail = s.y + 19.0;
          pen.rod([h[0], s.y + h[1] + s.th + 6.2, h[2]], [h[0], rail, h[2]], 0.6, STEEL, { m: 'metal' });
          pen.part(frame([h[0], rail + 0.1, h[2]], 0, 1), 'box', [0, 0, 0], [3.4, 1.0, 3.6], RED);
          for (var e = -1; e <= 1; e += 2) pen.part(frame([h[0], rail + 0.4, h[2] + e * 1.2], 0, 1), 'cyl', [0, 0, 0], [1.1, 2.2, 1.1], INK_2, { rz: PI / 2 });
          // where it is coming down: a shadow that closes in, then a frame
          if (x > 0.52) {
            var spot = s.spots[h[3]], k = (x - 0.52) / 0.48, u = frame([spot[0], s.y, spot[1]], 0, 1), w = s.w * (1.5 - 0.5 * k), d = s.d * (1.5 - 0.5 * k);
            pen.part(u, 'box', [0, 0.1, 0], [w, 0.06, d], INK_2, { a: 0.14 + 0.36 * k });
            if (x > 0.66) {
              var a = 0.45 + 0.4 * Math.sin(t * 24);
              pen.part(u, 'box', [0, 0.16, s.d / 2 - 0.2], [s.w, 0.08, 0.4], ink, { m: 'neon', a: a });
              pen.part(u, 'box', [0, 0.16, -s.d / 2 + 0.2], [s.w, 0.08, 0.4], ink, { m: 'neon', a: a });
              pen.part(u, 'box', [s.w / 2 - 0.2, 0.16, 0], [0.4, 0.08, s.d], ink, { m: 'neon', a: a });
              pen.part(u, 'box', [-s.w / 2 + 0.2, 0.16, 0], [0.4, 0.08, s.d], ink, { m: 'neon', a: a });
            }
          } else if (x < 0.22) {
            // the thump: dust going out from under it
            for (var p = 0; p < 8; p++) {
              var ang = p / 8 * TAU, r = s.w * 0.55 + x * 14;
              pen.part(frame([h[0] + Math.cos(ang) * r, s.y + 0.5 + x * 3, h[2] + Math.sin(ang) * r], ang, 1), 'box', [0, 0, 0], [0.9, 0.9, 0.9], '#fff8e0', { a: 0.8 * (1 - x / 0.22) });
            }
          }
          if ((m.st.down = m.st.down || {})[j] !== h[5]) {
            m.st.down[j] = h[5];
            if (x < 0.2) SM.play(ctx, 'ss_ministry_stamp', [h[0], s.y, h[2]], 1.0);
          }
        }
      },
      heard: function (m, e, msg, ctx) {
        if (e !== 'stamped') return false;
        SM.play(ctx, 'sm_splat', SM.where(ctx, msg), 0.9);
        if (msg.me && ctx.toast) ctx.toast('DENIED. Back to your checkpoint', 'bad');
        return true;
      }
    });

    /* The pneumatic tube: envelopes and streaks of air going by. */
    SM.look('ministry_tube', {
      draw: function (pen, m, t) {
        var s = m.s, L = s.cum[s.cum.length - 1], v = SM.p(m, 'v'), i, u, at;
        for (i = 0; i < 26; i++) {
          u = mod(t * v * (0.8 + 0.3 * hash(i)) + hash(i * 3.3) * L, L);
          at = SM.along(s.pts, s.cum, u);
          if (pen.away(at) > 260) continue;
          var b = SM.along(s.pts, s.cum, Math.min(L, u + 2.2)), th = hash(i * 5.7) * TAU + t, rr = 2.6 * hash(i * 2.1);
          var o = [Math.cos(th) * rr, Math.sin(th) * rr, Math.cos(th * 0.7) * rr * 0.5];
          if (i % 3) pen.rod([at[0] + o[0], at[1] + o[1], at[2] + o[2]], [b[0] + o[0], b[1] + o[1], b[2] + o[2]], 0.12, '#ffffff', { a: 0.6 }, 'box');
          else pen.part(child(frame([at[0] + o[0], at[1] + o[1], at[2] + o[2]], t * 5 + i, 1), [0, 0, 0], t * 7 + i, 0, 0), 'box', [0, 0, 0], [1.7, 0.08, 1.2], [PAPER, YELLOW, PINKISH][i % 9 / 3 | 0]);
        }
        // the mouth of it: rings of air going in
        for (i = 0; i < 4; i++) {
          u = frac(t * 1.6 + i / 4);
          at = s.pts[0];
          pen.part(child(frame([at[0], at[1] - 2 + u * 2, at[2] - 7 + u * 7], 0, 1), [0, 0, 0], PI / 2, 0, 0), 'torus', [0, 0, 0], [13 - u * 5, 0.5, 13 - u * 5], '#ffffff', { a: 0.5 * u });
        }
      },
      heard: function (m, e, msg, ctx) {
        if (e !== 'swept') return false;
        SM.play(ctx, 'ss_ministry_thup', SM.where(ctx, msg), msg.me ? 1.0 : 0.6);
        return true;
      }
    });

    /* The shelving that rolls: two blocks of it and a wheel at the gap. */
    SM.look('ministry_shelving', function (pen, m, t, ctx) {
      var s = m.s, at = SM.KINDS.mover.pose(m, 0, t), f = frame([at[0], at[1], at[2]], 0, 1), turn = at[2] * 0.7;
      s.body.forEach(function (b, side) {
        var len = b[3], h = b[5] - b[4], n = 4, dir = side ? -1 : 1;
        for (var i = 0; i < n; i++) {
          var z = b[1] - len / 2 + (i + 0.5) * len / n;
          pen.part(f, 'box', [0, h / 2 + 0.4, z], [b[2] - 0.3, h - 0.8, len / n - 0.1], '#7a5a3a', { dec: 'ministry_shelf' + (1 + (i + side) % 3), dw: true });
        }
        pen.part(f, 'box', [0, 0.25, b[1]], [b[2], 0.5, len], TEAL_2);
        pen.part(f, 'box', [0, h - 0.2, b[1]], [b[2], 0.4, len], TEAL_2);
        // the end of it, at the gap: a painted board, the wheel, a light
        var ze = b[1] - dir * (len / 2 - 0.25);
        pen.part(f, 'box', [0, h / 2, ze], [b[2] + 0.1, h, 0.5], TEAL);
        for (var e = -1; e <= 1; e += 2) {
          var g = child(f, [e * (b[2] / 2 + 0.35), 6.4, ze + dir * 2.2], 0, 0, PI / 2);
          var w = child(g, [0, 0, 0], 0, turn * dir, 0);
          pen.part(w, 'torus', [0, 0, 0], [3.0, 0.8, 3.0], RED, { m: 'metal' });
          pen.part(w, 'box', [0, 0, 0], [2.7, 0.24, 0.24], BRASS, { m: 'metal' });
          pen.part(w, 'box', [0, 0, 0], [0.24, 0.24, 2.7], BRASS, { m: 'metal' });
        }
        pen.part(f, 'box', [0, h + 0.3, ze], [b[2] + 0.2, 0.5, 0.6], '#7ef0b8', { m: 'neon' });
      });
      var go = Math.floor((t + (s.ph || 0)) / (s.period / 2));
      if (m.st.go !== go) { if (m.st.go !== undefined) SM.play(ctx, 'ss_ministry_rumble', at, 0.55); m.st.go = go; }
    });

    /* The tea trolleys: brass and mahogany, cups along the edge, an urn on the
       lower shelf, a bell. */
    SM.look('ministry_trolley', function (pen, m, t, ctx) {
      for (var k = 0; k < m.bodies; k++) {
        var f = SM.frame(m, k, t), rattle = Math.sin(t * 31 + k) * 0.03;
        if (pen.away(f.p) > 180) continue;
        pen.part(f, 'box', [0, -0.25, 0], [4.4, 0.5, 9.0], WOOD, { st: 1 });
        pen.part(f, 'box', [0, -2.9, 0], [4.0, 0.4, 8.6], WOOD);
        for (var a = -1; a <= 1; a += 2) {
          pen.part(f, 'box', [a * 2.15, -0.25, 0], [0.24, 0.7, 9.1], BRASS, { m: 'metal' });
          pen.part(f, 'box', [0, -0.25, a * 4.45], [4.4, 0.7, 0.24], BRASS, { m: 'metal' });
          for (var b = -1; b <= 1; b += 2) {
            pen.part(f, 'box', [a * 1.95, -2.0, b * 4.2], [0.3, 3.2, 0.3], BRASS, { m: 'metal' });
            pen.part(child(f, [a * 1.95, -3.75, b * 3.9], t * 5, 0, 0), 'cyl', [0, 0, 0], [0.8, 0.4, 0.8], INK_2, { rz: PI / 2 });
          }
        }
        pen.part(f, 'cyl', [0, -1.6, 2.2], [2.2, 2.2, 2.2], STEEL, { m: 'metal' });
        pen.part(f, 'box', [0, -1.9, -1.6], [2.8, 1.6, 2.6], PINKISH);
        pen.part(f, 'box', [0, -1.0, -1.6], [2.9, 0.24, 2.7], PAPER);
        for (var c = 0; c < 5; c++) {
          // cups at the edges, rattling
          pen.part(f, 'cyl', [(c % 2 ? 1.7 : -1.7), 0.2 + rattle * (c % 2 ? 1 : -1), -3.4 + c * 1.7], [0.7, 0.4, 0.7], c % 2 ? PAPER : MINT);
        }
        // the bell and the flag on it
        pen.part(f, 'box', [-1.9, 2.4, -4.2], [0.14, 5.0, 0.14], BRASS, { m: 'metal' });
        pen.part(child(f, [-1.9, 4.2, -4.2], 0, Math.sin(t * 5 + k) * 0.25, 0), 'box', [0, 0, -1.2], [0.08, 1.3, 2.4], RED);
        if (pen.away(f.p) < 90) {
          for (var q = 0; q < 3; q++) {
            var u = frac(t * 0.8 + q / 3 + k * 0.3);
            pen.part(f, 'box', [Math.sin(u * 5 + q) * 0.3, -0.4 + u * 2.6, 2.2], [0.3 + u * 0.6, 0.3 + u * 0.6, 0.3 + u * 0.6], '#ffffff', { a: 0.4 * (1 - u) });
          }
        }
      }
    });

    /* The paper planes: folded from a form, stepped out from the nose to the
       tail, the crease underneath. */
    SM.look('ministry_plane', function (pen, m, t, ctx) {
      var tint = [PAPER, '#ffe9a0', '#ffd0dc', '#cfe8ff'];
      for (var k = 0; k < m.bodies; k++) {
        var f = SM.frame(m, k, t), col = tint[k % 4], n = 8;
        if (pen.away(f.p) > 320) continue;
        for (var i = 0; i < n; i++) {
          var z = 6.3 - (i + 0.5) * 12.5 / n, w = 1.6 + (i + 0.8) / n * 10.4;
          pen.part(f, 'box', [0, -0.18 - (i % 2) * 0.02, z], [w, 0.36, 12.5 / n + 0.02], i % 2 ? col : '#ffffff');
          if (i > 1) {
            pen.part(f, 'box', [w * 0.26, 0.02, z], [w * 0.34, 0.05, 0.16], INK);
            pen.part(f, 'box', [-w * 0.26, 0.02, z], [w * 0.34, 0.05, 0.16], INK);
          }
          pen.part(f, 'box', [w / 2 - 0.12, -0.16, z], [0.24, 0.44, 12.5 / n + 0.04], RED);
          pen.part(f, 'box', [-w / 2 + 0.12, -0.16, z], [0.24, 0.44, 12.5 / n + 0.04], RED);
        }
        pen.part(f, 'box', [0, 0.03, 0], [0.3, 0.08, 12.4], '#c8c0a8');
        pen.part(f, 'wedge', [0, -1.2, -0.6], [0.5, 1.8, 10.6], col, { ry: PI });
        // stamped, on the wing
        pen.part(f, 'box', [3.4, 0.05, -3.4], [3.0, 1.5, 0.05], PAPER, { rx: -PI / 2, ry: 0.3, dec: sign('AIR MAIL', PAPER, RED, 3.0, 1.5) });
        // the air off its wing tips
        if (pen.away(f.p) < 150) {
          for (var s = -1; s <= 1; s += 2) {
            for (var q = 0; q < 3; q++) {
              var u = frac(t * 1.4 + q / 3);
              pen.part(f, 'box', [s * 5.6, -0.1, -6.6 - u * 7], [0.12, 0.12, 2.4], '#ffffff', { a: 0.55 * (1 - u) });
            }
          }
        }
      }
    });
  }

  function Mannequin_idle(t, seed, more) {
    var M = global.Mannequin;
    return M ? M.merge(M.idle(t, seed), { t: t, seed: seed }, more) : null;
  }

  // ================================================================= rigs
  if (Rigs) {
    var M = function () { return global.Mannequin; };

    /* A clerk in frame f (their feet at its origin, facing +z), as finely as
       the distance asks: ``down`` 0 to 1 how far their stamp is on its way to
       the desk, ``panic`` 0 to 1.  Seated on a stool with a desk before them. */
    var clerk = function (pen, f, t, seed, down, panic, away) {
      if (away < 34 && M()) {
        var up = 2.75 - 1.15 * down, wave = panic * Math.sin(t * 9 + seed * 3);
        person(pen, f, M().merge({ sit: 'chair', seat: 1.15, t: t, seed: seed, nod: 0.12 + down * 0.1 - panic * 0.2, turn: Math.sin(t * 0.4 + seed * 2.3) * 0.18 + wave * 0.7,
          lean: 0.08 + down * 0.05, aimR: panic > 0.5 ? [-1.1, 3.4 + wave, 0.8] : [-0.7, up, 1.75], aimL: panic > 0.5 ? [1.1, 3.4 - wave, 0.8] : [0.8, 1.6, 1.7],
          hat: hash(seed * 1.7) > 0.72 ? 'visor' : undefined, hatColour: MINT_2, kit: hash(seed * 2.9) > 0.5 ? ['tie'] : ['armband'],
          hold: panic > 0.5 ? undefined : function (p2, h) {
            p2.part(h, 'box', [0, -0.05, 0.1], [0.3, 0.6, 0.3], WOOD);
            p2.part(h, 'box', [0, -0.42, 0.1], [0.8, 0.3, 0.6], RED);
          } }));
        return;
      }
      var sway = panic * Math.sin(t * 9 + seed * 3) * 0.4;
      pen.part(f, 'box', [0, 2.75, 0.05], [2.0, 2.3, 1.1], TOP);
      pen.part(f, 'box', [sway * 0.4, 4.55, 0.15], [1.4, 1.25, 1.35], SKIN);
      if (away > 210) return;
      var y = panic > 0.5 ? 4.9 + sway : 3.9 - down * 0.85, z = panic > 0.5 ? 0.6 : 1.5;
      pen.part(f, 'box', [-1.15, y, z * 0.8], [0.7, 0.7, 1.9], SKIN, { rx: panic > 0.5 ? -1.2 : 0.35 - down * 0.5 });
      if (away > 120) return;
      if (panic < 0.5) pen.part(f, 'box', [-0.95, y - 0.4, 2.4], [0.8, 0.6, 0.7], RED);
      pen.part(f, 'box', [1.1, 3.3, 1.2], [0.7, 0.6, 1.9], SKIN);
      pen.part(f, 'box', [0, 1.7, 0.5], [1.9, 0.9, 2.0], LEGS);
    };
    /* Where in its stroke the whole Ministry's stamp is: up, up, down. */
    var stampBeat = function (t, off) {
      var x = frac(t * 0.92 + (off || 0));
      return x < 0.62 ? 0 : (x < 0.70 ? sm((x - 0.62) / 0.08) : (x < 0.82 ? 1 : 1 - sm((x - 0.82) / 0.18)));
    };

    // -------------------------------------------------------------- Reception
    /* The queue: thirty-odd to a side, winding back and forth.  They shift from
       foot to foot, look at their watches, lean out to see the front; now and
       then a ripple goes down it as if it had moved.  It has not. */
    Rigs.register('ministry_queue', function (spec) {
      var pts = spec.line, n = spec.n || 24, seed = spec.seed || 0, cum = [0], i;
      for (i = 1; i < pts.length; i++) cum.push(cum[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
      var L = cum[cum.length - 1];
      var place = function (s) {
        s = clamp(s, 0, L);
        for (var j = 1; j < pts.length; j++) {
          if (s <= cum[j] || j === pts.length - 1) {
            var f = (s - cum[j - 1]) / Math.max(1e-6, cum[j] - cum[j - 1]), p = pts[j - 1], q = pts[j];
            return [p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f, Math.atan2(p[0] - q[0], p[1] - q[1])];
          }
        }
        return [pts[0][0], pts[0][1], 0];
      };
      return {
        radius: 80,
        draw: function (pen, t, ctx) {
          var hot = twistOn(ctx), rung = served.n, since = t - served.at;
          if (rung && since < 1.1) {
            // whoever was at the front has been dealt with, and filed
            var gone = (rung - 1) % n, e0 = clamp(since / 0.7, 0, 1), z0 = place(0.5 * L / n);
            if (e0 < 1 && M()) person(pen, frame([z0[0], spec.p[1] + e0 * 3, z0[1]], z0[2] + e0 * 12, 1 - e0 * 0.96), Mannequin_idle(t, gone * 3.7 + seed * 11, { la: -2.8, ra: -2.8 }));
            sheet(pen, child(frame([z0[0], spec.p[1] + 2 + since * 9, z0[1]], since * 7, 1), [0, 0, 0], since * 5, 0, 0), 2.0, 2.8, 0.3, PAPER, 1);
          }
          for (var k = 0; k < n; k++) {
            // the ripple: a step forward and, on reflection, a step back; and,
            // once in a long while, a real one
            var w = frac(t * 0.05 - k * 0.012 + seed * 0.3), step = w < 0.04 ? Math.sin(w / 0.04 * PI) * 0.7 : 0;
            var up = rung ? 1 - sm((since - 0.3 - k * 0.05) / 0.5) : 0;
            var q = place((k + 0.5 + up) * L / n - step), s = ((k + rung) % n) * 3.7 + seed * 11, a = pen.away([q[0], spec.p[1], q[1]]);
            var f = frame([q[0], spec.p[1], q[1]], q[2], 1), kind = Math.floor(hash(s) * 9);
            if (a > 70 || !M()) {
              pen.part(f, 'box', [0, 1.2, 0], [1.9, 2.4, 1.0], LEGS);
              pen.part(f, 'box', [0, 3.2, 0], [2.7, 1.9, 1.0], TOP);
              pen.part(f, 'box', [0, 4.75, 0], [1.4, 1.25, 1.35], SKIN);
              continue;
            }
            var o = Mannequin_idle(t, s, {});
            if (kind === 0) o.aimL = [0.5, 1.9 + 0.2 * Math.sin(t * 0.7 + s), 1.3], o.nod = 0.35, o.turn = 0.25;            // a watch
            else if (kind === 1) { o.sway = 0.28 * sm(Math.sin(t * 0.4 + s) * 2); o.turn = -0.2; }                            // trying to see
            else if (kind === 2) { o.aimL = [0.8, 1.7, 1.5]; o.aimR = [-0.8, 1.7, 1.5]; o.nod = 0.3; o.holdL = function (p2, h) { p2.part(h, 'box', [-0.75, 0.35, 0.3], [2.0, 1.5, 0.08], PAPER); p2.part(h, 'box', [-0.75, 0.75, 0.24], [1.6, 0.2, 0.06], INK); }; }
            else if (kind === 3) { o.hat = 'bowler'; o.hold = 'bag'; }
            else if (kind === 4) { o.hat = 'sunhat'; o.hatColour = YELLOW; o.hold = function (p2, h) { p2.part(h, 'box', [0, 0.3, 0.15], [0.7, 1.0, 0.05], [YELLOW, PINKISH, PAPER][k % 3]); }; o.aimR = [-0.9, 1.6, 1.4]; }
            else if (kind === 5) { o.hat = 'cap'; o.hatColour = TEAL; o.kit = ['backpack']; }
            else if (kind === 6) { o.hat = 'tophat'; o.nod = 0.45 + Math.sin(t * 0.5 + s) * 0.08; o.kit = ['tie']; }                                    // asleep on their feet
            else if (kind === 7) { o.kit = ['scarf']; o.hold = 'phone'; o.aimR = [-0.6, 2.3, 1.1]; }
            else { o.hat = 'beret'; o.hatColour = RED; }
            if (hot) { o.la = -2.6 + Math.sin(t * 8 + s) * 0.3; o.ra = -2.6 - Math.sin(t * 8 + s) * 0.3; o.aimL = o.aimR = undefined; o.nod = -0.2; }
            person(pen, f, o);
            if (kind === 6 && k % 2) {
              // here so long there is a cobweb from the hat to the rope
              pen.rod(point(f, [0.6, 6.2, 0]), point(f, [1.8, 3.4, 0.3]), 0.05, '#ffffff', { a: 0.6 }, 'box');
              pen.rod(point(f, [0.2, 6.3, 0]), point(f, [1.8, 2.6, -0.3]), 0.05, '#ffffff', { a: 0.6 }, 'box');
            }
            if (kind === 3 && pen.near) pen.part(f, 'box', [1.5, 0.7, -0.2], [0.7, 1.4, 1.8], MAHOG);
          }
        }
      };
    });
    var MAHOG = '#8a3420';

    /* The revolving door, and the two who went in on Tuesday. */
    Rigs.register('ministry_revolving', function (spec) {
      var r = spec.r || 4, h = spec.h || 10;
      return {
        radius: 40,
        draw: function (pen, t, ctx) {
          var a = t * (twistOn(ctx) ? 3.4 : 1.1), f = frame(spec.p, a, 1), k;
          for (k = 0; k < 4; k++) {
            var g = child(f, [0, 0, 0], 0, k * PI / 2, 0);
            pen.part(g, 'box', [r / 2, h / 2, 0], [r, h - 0.4, 0.14], '#bfe8ff', { m: 'glass', a: 0.4 });
            pen.part(g, 'box', [r - 0.15, h / 2, 0], [0.3, h, 0.36], BRASS, { m: 'metal' });
            pen.part(g, 'box', [r / 2, 0.5, 0], [r, 1.0, 0.3], WOOD);
            pen.part(g, 'box', [r / 2, 3.6, 0.3], [r * 0.6, 0.24, 0.24], BRASS, { m: 'metal' });
          }
          pen.part(f, 'cyl', [0, h / 2, 0], [0.6, h, 0.6], BRASS, { m: 'metal' });
          for (k = 0; k < 2; k++) {
            var b = a + k * PI + 0.75;
            var p = frame([spec.p[0] + Math.sin(b) * 2.3, spec.p[1], spec.p[2] + Math.cos(b) * 2.3], b + PI / 2, 0.95);
            if (M()) person(pen, p, M().merge(M().walk(t * 5 + k * 2, 0.42), { ra: -1.35, rx: 0.1, hat: k ? 'bowler' : 'peaked', hatColour: k ? undefined : RED, kit: k ? ['satchel'] : ['tie'], t: t }));
          }
        }
      };
    });

    /* A mannequin behind a counter, nodding off and starting awake. */
    Rigs.register('ministry_nodder', function (spec) {
      var s = spec.seed || 0;
      return {
        radius: 14,
        draw: function (pen, t, ctx) {
          if (pen.away(spec.p) > 170) return;
          var x = frac(t * 0.11 + s * 0.37), nod = x < 0.7 ? 0.75 * sm(x / 0.7) : (x < 0.76 ? 0.75 * (1 - sm((x - 0.7) / 0.06)) : 0);
          var o = { t: t, seed: s, nod: nod, turn: x > 0.8 ? Math.sin((x - 0.8) * 30) * 0.4 : 0, aimL: [0.7, 1.3, 1.3], aimR: [-0.7, 1.3, 1.3], hat: 'visor', hatColour: TEAL,
                    kit: ['tie'] };
          if (spec.bell && t - served.rang < 1.6) { nod = 0; o.nod = -0.25; o.turn = Math.sin((t - served.rang) * 14) * 0.5; o.aimL = [1.2, 3.6, 0.6]; o.aimR = [-1.2, 3.6, 0.6]; }
          if (twistOn(ctx)) o = { t: t, la: -2.7 + Math.sin(t * 9) * 0.3, ra: -2.7 - Math.sin(t * 9) * 0.3, turn: Math.sin(t * 4), hat: 'visor', hatColour: TEAL };
          else if (spec.mug && M()) { o = M().merge(M().idle(t, s), M().sip(t, s), { t: t, seed: s, hold: 'mug', holdColour: RED, kit: ['tie'] }); }
          if (spec.sit) { o.sit = 'chair'; o.seat = 2.0; }
          person(pen, frame(spec.p, spec.yaw || 0, 1), o);
          if (nod > 0.5 && pen.near && !spec.mug && !twistOn(ctx)) {
            for (var k = 0; k < 3; k++) {
              var u = frac(t * 0.4 + k / 3);
              letter(pen, frame([spec.p[0] + Math.sin(u * 4) * 0.4, spec.p[1] + 5.8 + u * 2.6, spec.p[2] + u * 1.2], spec.yaw || 0, 1), 'Z', 0, 0, 0, 0.09 + u * 0.09, INK, { a: 1 - u });
            }
          }
        }
      };
    });

    /* NOW SERVING 3. */
    Rigs.register('ministry_ticker', function (spec) {
      var W = spec.w || 26, H = spec.h || 5.6, s = H / 9.4, calm = '     YOUR NUMBER IS 7,000,412     PLEASE HAVE YOUR FORM READY     FORM 7 IS OUT OF STOCK',
          rush = '     FIVE TO FIVE!     FIVE TO FIVE!     WE CLOSE AT FIVE!';
      return {
        radius: 60,
        draw: function (pen, t, ctx) {
          var f = frame(spec.p, spec.yaw || 0, 1), hot = twistOn(ctx), no = 3 + served.n % 7, news = t - served.at < 5 && !hot;
          var text = hot ? rush : (news ? (no === 3 ? 'OUT OF NUMBERS' : 'NOW SERVING ' + no) : '     NOW SERVING ' + no + calm);
          // (somebody has been served: it stands still, all in view, and blinks)
          var size = news ? Math.min(s, W / ((text.length + 1) * 6)) : s, adv = 6 * size, cols = W / adv;
          if (news) { if (frac(t * 2.5) > 0.7) text = ' '; while (text.length < cols) text = text.length % 2 ? text + ' ' : ' ' + text; }
          var L = text.length, at = news ? 0 : frac(t * (hot ? 7 : 2.6) / L) * L, col = hot ? '#ff5a3a' : (news ? '#8aff9a' : '#ffd84a');
          for (var k = 0; k < cols + 1; k++) {
            var i = Math.floor(at) + k, x = -W / 2 + (k - frac(at) + 0.5) * adv, ch = text.charAt(i % L);
            if (ch === ' ' || x < -W / 2 + adv * 0.45 || x > W / 2 - adv * 0.45) continue;
            letter(pen, f, ch, x, 0.2, 0, size, col, { m: 'neon' }, 0.12);
          }
          // the little lamps along its bottom edge
          for (var j = 0; j < 13; j++) pen.part(f, 'box', [-W / 2 + (j + 0.5) * W / 13, -H / 2 + 0.3, 0], [0.5, 0.3, 0.12], (Math.floor(t * 4) + j) % 3 ? '#5a3a1a' : col, { m: 'neon' });
        }
      };
    });

    /* A clock on the wall: ``off`` seconds wrong, running at ``rate``. */
    Rigs.register('ministry_clock', function (spec) {
      var r = spec.r || 2.6;
      return {
        radius: 14,
        draw: function (pen, t, ctx) {
          if (pen.away(spec.p) > 260) return;
          var now = (t % 86400) * (spec.rate === undefined ? 1 : spec.rate) * (twistOn(ctx) ? 40 : 1) + (spec.off || 0), f = frame(spec.p, spec.yaw || 0, 1);
          pen.part(f, 'cyl', [0, 0, 0.06], [r * 2, 0.16, r * 2], PAPER, { rx: PI / 2 });
          for (var k = 0; k < 12; k++) { var a = k / 12 * TAU; pen.part(child(f, [0, 0, 0.2], 0, 0, -a), 'box', [0, r * 0.84, 0], [k % 3 ? 0.14 : 0.3, 0.4, 0.06], INK); }
          pen.part(child(f, [0, 0, 0.24], 0, 0, -now / 43200 * TAU), 'box', [0, r * 0.25, 0], [0.34, r * 0.55, 0.08], INK);
          pen.part(child(f, [0, 0, 0.3], 0, 0, -now / 3600 * TAU), 'box', [0, r * 0.36, 0], [0.24, r * 0.78, 0.08], INK);
          pen.part(child(f, [0, 0, 0.36], 0, 0, -Math.floor(now) / 60 * TAU), 'box', [0, r * 0.3, 0], [0.1, r * 0.9, 0.06], RED);
        }
      };
    });

    /* A banner hung from a beam, the seal on it, breathing in the draught. */
    Rigs.register('ministry_banner', function (spec) {
      var w = spec.w || 5, h = spec.h || 9, n = Math.max(5, Math.round(h / 2)), seed = spec.seed || 0, mark = Math.min(n - 2, Math.floor(w * 0.8 / (h / n)) + 1);
      return {
        radius: 24 + h,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 340) return;
          var step = h / n, f = frame(spec.p, spec.yaw || 0, 1);
          pen.part(f, 'box', [0, 0, 0], [w + 1, 0.4, 0.4], BRASS, { m: 'metal' });
          f = child(f, [0, -0.1, 0], 0, 0, 0);
          for (var k = 0; k < n; k++) {
            f = child(f, [0, k ? -step : 0, 0], Math.sin(t * 1.3 + seed - k * 0.8) * 0.045, 0, 0);
            pen.part(f, 'box', [0, -step / 2, 0], [w, step + 0.08, 0.14], k === n - 1 ? BRASS : spec.c || RED);
            pen.part(f, 'box', [w / 2 - 0.25, -step / 2, 0], [0.3, step + 0.08, 0.18], PAPER);
            pen.part(f, 'box', [-w / 2 + 0.25, -step / 2, 0], [0.3, step + 0.08, 0.18], PAPER);
            if (k === mark) for (var e = 0; e < 2; e++) pen.part(child(f, [0, 0, 0], 0, e * PI, 0), 'box', [0, 0, 0.16], [w * 0.74, w * 0.74, 0.05], spec.c || RED, { dec: 'ministry_seal' });
          }
        }
      };
    });

    /* Forms adrift: a few of them turning over in the air of a hall. */
    Rigs.register('ministry_papers', function (spec) {
      var R = spec.r || 30, n = spec.n || 14, seed = spec.seed || 0;
      return {
        radius: R + 20,
        draw: function (pen, t, ctx) {
          var busy = twistOn(ctx) ? 3 : 1;
          for (var i = 0; i < n * (busy > 1 ? 2 : 1); i++) {
            var h1 = hash(i * 3.1 + seed), h2 = hash(i * 5.7 + seed), u = frac(t * 0.03 * (0.6 + h1) * busy + h2);
            var a = i * 2.4 + t * 0.12 * busy, d = R * (0.25 + 0.7 * hash(i * 9.1 + seed));
            var f = frame([spec.p[0] + Math.cos(a) * d + Math.sin(t * 0.9 + i) * 2, spec.p[1] - u * 26 + (busy > 1 ? 16 * Math.sin(u * PI) : 0), spec.p[2] + Math.sin(a) * d], a * 2, 1);
            if (pen.away(f.p) > 260) continue;
            sheet(pen, child(f, [0, 0, 0], Math.sin(t * 1.7 + i) * 0.7, 0, Math.cos(t * 1.3 + i * 2) * 0.6), 1.5, 2.1, 0.22, [PAPER, YELLOW, PAPER, PINKISH][i % 4], pen.near);
          }
        }
      };
    });

    /* A pot plant.  It grows; nobody waters it; it droops; somebody does. */
    Rigs.register('ministry_plant', function (spec) {
      var s = spec.s || 1, seed = spec.seed || 0;
      return {
        radius: 10,
        draw: function (pen, t) {
          var a = pen.away(spec.p);
          if (a > 220) return;
          var x = frac(t * 0.021 + seed * 0.61), g = x < 0.45 ? 0.45 + 0.55 * sm(x / 0.45) : (x < 0.7 ? 1 : (x < 0.92 ? 1 - 0.55 * sm((x - 0.7) / 0.22) : 0.45));
          var dry = x < 0.6 ? 0 : (x < 0.92 ? sm((x - 0.6) / 0.3) : 1 - sm((x - 0.92) / 0.08));
          var col = dry > 0.66 ? '#b89a3a' : (dry > 0.33 ? '#7aa83a' : '#2fae54'), f = frame(spec.p, seed, s), n = a > 90 ? 4 : 7;
          for (var k = 0; k < n; k++) {
            var ang = k / n * TAU, lean = 0.35 + dry * 0.75 + (k % 2) * 0.22 + Math.sin(t * 1.1 + k) * 0.03, h = (2.4 + (k % 3) * 0.6) * g;
            var st = child(child(f, [0, 0, 0], 0, ang, 0), [0, 0, 0.25], lean, 0, 0);
            pen.part(st, 'box', [0, h * 0.4, 0], [0.16, h * 0.8, 0.16], '#2a7a3a');
            var lf = child(st, [0, h * 0.8, 0], 0.5 + dry * 0.9, 0, 0);
            pen.part(lf, 'box', [0, h * 0.24, 0], [0.9 * g + 0.2, h * 0.55, 0.12], col);
          }
          pen.part(f, 'box', [0, 1.7 * g, 0], [0.24, 3.4 * g, 0.24], '#2a7a3a');
          if (dry < 0.2 && x > 0.4) pen.part(f, 'box', [0, 3.6 * g, 0], [0.9, 0.7, 0.9], hash(seed) > 0.5 ? RED : '#ff8ac0');
        }
      };
    });

    /* Lunch, on the terrace: two or three to a table, in no hurry. */
    Rigs.register('ministry_lunch', function (spec) {
      var seed = spec.seed || 0;
      return {
        radius: 24,
        draw: function (pen, t, ctx) {
          if (pen.away(spec.p) > 200 || !M()) return;
          var n = 2 + (seed % 2), hot = twistOn(ctx), f = frame(spec.p, 0, 1), k;
          for (k = 0; k < n; k++) {
            var side = k % 2 ? 1 : -1, x = (k < 2 ? -1.3 : 1.5) + (k % 2) * 0.8, s = seed * 5 + k;
            var g = child(f, [x, 0, side * 3.5], 0, side > 0 ? PI : 0, 0);
            var o = M().merge(M().sip(t, s), { sit: 'chair', seat: 1.6, t: t, seed: s, hold: 'mug', holdColour: [RED, TEAL, INK][k % 3], turn: Math.sin(t * 0.5 + s) * 0.4, kit: ['tie'] });
            if (hot) o = { sit: 'chair', seat: 1.6, t: t, la: -2.7, ra: -2.7, lx: 0.4 + Math.sin(t * 10 + s) * 0.2, rx: 0.4, turn: Math.sin(t * 5 + s) };
            person(pen, g, o);
          }
          pen.part(f, 'box', [-0.6, 3.1, 0.2], [1.6, 0.2, 1.4], MINT);
          pen.part(f, 'box', [-0.6, 3.35, 0.2], [1.1, 0.4, 0.8], '#e8c078');
          pen.part(f, 'box', [1.6, 3.3, -0.6], [0.8, 0.9, 0.8], RED);
          pen.part(f, 'box', [1.6, 3.9, -0.6], [0.6, 0.3, 0.6], PAPER);
        }
      };
    });

    /* The ladder on the end of the cliffs, running along its rail, somebody
       half way up it with a file that has to go somewhere. */
    Rigs.register('ministry_ladder', function (spec) {
      var W = spec.w || 8, H = spec.h || 30;
      return {
        radius: H + 10,
        draw: function (pen, t, ctx) {
          var a = pen.away(spec.p);
          if (a > 280) return;
          var hot = twistOn(ctx) ? 3 : 1, u = t * 0.06 * hot, k = Math.floor(u), f0 = hash(k) * 2 - 1, f1 = hash(k + 1) * 2 - 1, x = (f0 + (f1 - f0) * sm((u - k) / 0.45)) * W;
          var f = child(frame(spec.p, spec.yaw || 0, 1), [x, 0, 0.5], -0.07, 0, 0), i;
          for (i = -1; i <= 1; i += 2) {
            pen.part(f, 'box', [i * 1.5, -H / 2 + 0.6, 0], [0.34, H, 0.4], WOOD);
            pen.part(f, 'cyl', [i * 1.5, 0.2, 0], [1.1, 0.4, 1.1], BRASS, { rx: PI / 2, m: 'metal' });
          }
          for (i = 0; i < H / 1.7; i++) pen.part(f, 'box', [0, -0.8 - i * 1.7, 0], [2.8, 0.26, 0.3], WOOD_2);
          if (a < 130 && M()) {
            var up = -13 - 5 * Math.sin(t * 0.05), reach = (u - k) > 0.5 ? Math.sin((u - k - 0.5) * TAU) : 0;
            person(pen, child(f, [0, up, 0.9], 0, PI, 0), { t: t, ll: -0.5, lk: 0.7, rl: -0.1, aimL: [0.9, 2.6, 1.2], aimR: [-1.5 - reach * 0.6, 2.4 + reach * 0.5, 0.8], turn: -0.5 * reach, hat: 'visor', hatColour: RED, kit: ['satchel'],
              hold: function (p2, h) { p2.part(h, 'box', [0, 0.2, 0.3], [1.2, 1.5, 0.25], YELLOW); p2.part(h, 'box', [0.2, 1.0, 0.3], [0.6, 0.3, 0.2], PAPER); } });
          }
        }
      };
    });

    // ----------------------------------------------------------- the typewriter
    /* The letter it is typing: the sheet standing up out of the platen, the
       carriage going to the left a letter at a time and back at the bell, the
       type bars flying up from their basket. */
    Rigs.register('ministry_typing', function (spec) {
      var W = spec.w || 44, H = spec.h || 46, PX = 0.33, ADV = 2.02, ROW = 5.4;
      return {
        radius: 110,
        draw: function (pen, t, ctx) {
          var m = machine(ctx, 'ministry_keys'), hc = clocks(ctx).hc, f = frame(spec.p, 0, 1), i, k;
          if (!m) return;
          var u = frac((hc + (m.ph || 0)) / m.period) * m.period, ln = Math.floor(u / m.line), v = u - ln * m.line, text = m.lines[ln] || '';
          var typed = 0, first = -1;
          for (i = 0; i < m.strokes.length; i++) {
            if (Math.floor(m.strokes[i][0] / m.line) !== ln) continue;
            if (first < 0) first = i;
            if (m.strokes[i][0] <= u) typed++;
          }
          // where the carriage is: so that the next letter lands in the middle
          var c = typed, lift = 0;
          if (v > m.sweep[0]) { var b = sm((v - m.sweep[0]) / (m.sweep[1] - m.sweep[0])); c = text.length * (1 - b); lift = b; }
          var x = (9.5 - c) * ADV, top = (ln + lift) * ROW;
          var fresh = u < 1.0 ? 1 - sm(u / 1.0) : 0, gone = u > m.period - 0.5 ? sm((u - m.period + 0.5) / 0.5) : 0;
          // the platen and its knobs
          var car = child(f, [x, 9.4, -1.0], 0, 0, 0);
          pen.part(car, 'cyl', [0, 0, 0], [5.6, 56, 5.6], INK_2, { rz: PI / 2 });
          for (k = -1; k <= 1; k += 2) {
            pen.part(car, 'cyl', [k * 29.4, 0, 0], [6.6, 2.4, 6.6], BRASS, { rz: PI / 2, m: 'metal' });
            pen.part(car, 'cyl', [k * 28, 0, 0], [4.0, 1.4, 4.0], BRASS_2, { rz: PI / 2, m: 'metal' });
          }
          pen.part(car, 'box', [0, 3.3, 1.8], [54, 0.4, 0.5], BRASS, { m: 'metal' });
          // the sheet
          var y0 = 10.6 - fresh * 30 + gone * 60, sh = child(car, [0, 0, -1.8], -0.05, 0, 0), a = pen.away([spec.p[0], spec.p[1] + 24, spec.p[2]]);
          pen.part(sh, 'box', [0, y0 - 9.4 + H / 2 - 2, 0], [W, H, 0.3], PAPER);
          pen.part(sh, 'box', [0, y0 - 9.4 + H - 4.6, 0.18], [6.4, 6.4, 0.06], PAPER, { dec: 'ministry_seal' });
          pen.part(sh, 'box', [0, y0 - 9.4 + H - 9.0, 0.18], [30, 1.9, 0.06], PAPER, { dec: sign('OFFICE OF THE MINISTER', PAPER, RED, 30, 1.9) });
          pen.part(sh, 'box', [0, y0 - 9.4 + H - 10.6, 0.2], [W - 6, 0.16, 0.06], RED);
          // what it has typed so far
          for (var r = 0; r <= ln; r++) {
            var line = m.lines[r], show = r < ln ? line.length : Math.min(typed, line.length), y = y0 - 9.4 + (ln - r) * ROW + lift * ROW + 5.2;
            if (y > H - 14) continue;
            for (k = 0; k < show; k++) {
              var ch = line.charAt(k), lx = (k - 9) * ADV;
              if (ch === ' ') continue;
              if (a > 230) pen.part(sh, 'box', [lx, y, 0.2], [1.5, 1.9, 0.08], INK);
              else letter(pen, sh, ch, lx, y, 0.2, PX, r === ln && k === show - 1 && u - m.strokes[first + k][0] < 0.25 ? RED : INK, null, 0.08);
            }
          }
          // the basket: type bars lying in a fan, the last two on their way
          for (k = 0; k < 15; k++) {
            var ang = (k - 7) / 7 * 1.05;
            pen.part(child(f, [Math.sin(ang) * 15, 1.0, 9 + 5 - Math.cos(ang) * 7], -1.15, ang, 0), 'box', [0, 2.6, 0], [0.5, 6.2, 0.3], STEEL, { m: 'metal' });
          }
          for (i = 0; i < m.strokes.length; i++) {
            var age = u - m.strokes[i][0];
            if (age < 0 || age > 0.24) continue;
            var go = age < 0.07 ? age / 0.07 : 1 - (age - 0.07) / 0.17, from = ((i * 7) % 15 - 7) / 7 * 1.05;
            pen.rod([spec.p[0] + Math.sin(from) * 9, spec.p[1] + 1.4, spec.p[2] + 11], [spec.p[0] + Math.sin(from) * 13 * (1 - go), spec.p[1] + 3 + go * 6.6, spec.p[2] + 12.5 - go * 10.4], 0.6, STEEL, { m: 'metal' }, 'box');
          }
          // the ribbon between the spools
          pen.part(f, 'box', [0, 5.4, 3.0], [48, 1.2, 0.16], INK_2);
          pen.part(f, 'box', [0, 4.7, 3.0], [48, 0.5, 0.18], RED);
          // the bell
          var ding = v > m.sweep[0] - 0.8 && v < m.sweep[0] ? Math.sin(t * 60) * 0.25 : 0;
          pen.part(child(f, [30, 6.2, 4.0], 0, 0, ding), 'sph', [0, 0, 0], [3.4, 2.6, 3.4], BRASS, { m: 'metal' });
          if (ding) pen.part(f, 'sph', [30, 6.4, 4.0], [6.6, 6.6, 6.6], LAMP, { m: 'neon', a: 0.3 });
        }
      };
    });

    /* The pool: seven typists, all half a beat behind the big one. */
    Rigs.register('ministry_typists', function (spec) {
      var n = spec.n || 6, pitch = spec.pitch || 7.6;
      return {
        radius: n * pitch + 10,
        draw: function (pen, t, ctx) {
          var hot = twistOn(ctx);
          for (var k = 0; k < n; k++) {
            var p = [spec.p[0], spec.p[1], spec.p[2] + k * pitch], a = pen.away(p);
            if (a > 130) continue;
            var f = frame(p, -PI / 2, 1), rate = hot ? 26 : 15, b = Math.sin(t * rate + k * 2) * 0.12, d = Math.cos(t * rate * 1.13 + k) * 0.12;
            var rest = Math.sin(t * 0.6 + k * 1.9) > 0.82 && !hot;
            if (a > 60 || !M()) { clerk(pen, f, t, k, 0, 0, 100); continue; }
            person(pen, f, M().merge(rest ? M().sip(t, k) : { aimL: [0.5, 1.75 + b, 1.75], aimR: [-0.5, 1.75 + d, 1.75], nod: 0.25 },
              { sit: 'chair', seat: 1.1, t: t, seed: k, hat: k % 3 === 1 ? 'visor' : undefined, hatColour: MINT_2, hold: rest ? 'mug' : undefined, kit: k % 2 ? ['armband'] : ['tie'] }));
            // the little carriage, and the bell at the end of the line
            var x = frac(t * 0.24 + k * 0.31);
            pen.part(f, 'box', [(0.5 - x) * 1.4, 3.75, 3.4], [2.0, 0.3, 0.4], INK_2);
          }
        }
      };
    });

    /* The supervisor, on a very high stool, conducting with a ruler. */
    Rigs.register('ministry_supervisor', function (spec) {
      return {
        radius: 16,
        draw: function (pen, t, ctx) {
          if (pen.away(spec.p) > 140 || !M()) return;
          var hot = twistOn(ctx), beat = Math.sin(t * (hot ? 11 : 5.2));
          person(pen, frame(spec.p, spec.yaw || 0, 1), { sit: 'chair', seat: 1.6, t: t, hat: 'bowler', kit: ['tie'], turn: Math.sin(t * 0.45) * 0.7,
            ra: -1.9 + beat * 0.45, rx: 0.35, aimL: [0.7, 1.4, 1.3], nod: 0.2, hold: function (p2, h) { p2.part(h, 'box', [0, 0.9, 0.3], [0.3, 2.6, 0.08], YELLOW, { rx: 0.3 }); } });
        }
      };
    });

    /* Ceiling fans, ``n`` of them, ``pitch`` apart along ``dir``. */
    Rigs.register('ministry_fans', function (spec) {
      var n = spec.n || 2, pitch = spec.pitch || 20, dir = spec.dir || [1, 0], drop = spec.drop || 1.8;
      return {
        radius: n * pitch / 2 + 12,
        draw: function (pen, t, ctx) {
          var fast = twistOn(ctx) ? 9 : 3.2;
          for (var k = 0; k < n; k++) {
            var o = (k - (n - 1) / 2) * pitch, p = [spec.p[0] + dir[0] * o, spec.p[1], spec.p[2] + dir[1] * o];
            if (pen.away(p) > 130) continue;
            var f = frame(p, 0, 1), g = child(f, [0, -drop, 0], 0, t * fast + k, 0);
            pen.part(f, 'box', [0, -drop / 2, 0], [0.24, drop, 0.24], BRASS_2, { m: 'metal' });
            pen.part(g, 'cyl', [0, 0, 0], [1.4, 0.7, 1.4], BRASS, { m: 'metal' });
            for (var b = 0; b < 4; b++) pen.part(child(g, [0, 0, 0], 0, b * PI / 2, 0), 'box', [2.7, 0, 0], [3.9, 0.12, 1.1], WOOD, { rx: 0.16 });
          }
        }
      };
    });

    // ------------------------------------------------------------ the corridor
    /* The form press: rollers turning, the paper coming down between them, a
       lamp that changes as a form comes out. */
    Rigs.register('ministry_press', function (spec) {
      var w = spec.w || 19;
      return {
        radius: 40,
        draw: function (pen, t, ctx) {
          var f = frame(spec.p, 0, 1), m = machine(ctx, 'ministry_forms'), k;
          var x = m ? frac((clocks(ctx).lc + (m.ph || 0)) / m.period) : frac(t / 2.7), out = x < 0.16;
          for (k = 0; k < 2; k++) {
            var g = child(f, [0, 0.6 + k * 1.9, 0.5 + k * 0.3], (k ? -1 : 1) * t * 6, 0, 0);
            pen.part(g, 'cyl', [0, 0, 0], [1.7, w, 1.7], k ? INK_2 : STEEL, { rz: PI / 2, m: 'metal' });
            pen.part(g, 'box', [0, 0, 0.8], [w, 0.24, 0.24], BRASS, { m: 'metal' });
          }
          for (k = -1; k <= 1; k += 2) {
            pen.part(f, 'box', [k * (w / 2 + 1.7), 3.0, 0.3], [1.6, 1.6, 0.8], out ? '#ff5a3a' : '#7ef0b8', { m: 'neon' });
            pen.part(child(f, [k * (w / 2 + 1.7), -4, 0.5], 0, 0, t * 3 * k), 'cyl', [0, 0, 0], [3.0, 0.6, 3.0], BRASS, { rx: PI / 2, m: 'metal' });
            pen.part(child(f, [k * (w / 2 + 1.7), -4, 0.9], 0, 0, t * 3 * k), 'box', [0, 0, 0], [2.6, 0.5, 0.3], BRASS_2, { m: 'metal' });
          }
        }
      };
    });

    // --------------------------------------------------------------- the ledge
    /* Pigeons on the window ledge: they go up when somebody runs at them, take
       a turn round the tower and come down again. */
    Rigs.register('ministry_pigeons', function (spec, ctx) {
      var F = global.Fauna;
      if (!F) return null;
      var perches = spec.line.map(function (q) { return [q[0], spec.p[1], q[1]]; });
      var flock = F.Flock(spec, ctx, { kind: 'pigeon', mode: 'perch', perches: perches, n: perches.length, r: 26, alt: 16, shy: 8,
                                       centre: [spec.p[0], spec.p[1], spec.p[2] - 16] });
      flock.blocks = true;
      flock.radius = 140;
      return flock;
    });

    /* The window cleaner: a cradle going up and down the north front on two
       ropes, somebody in it going at the glass. */
    Rigs.register('ministry_cleaner', function (spec) {
      var y0 = spec.p[1], y1 = spec.top || 92;
      return {
        radius: 80,
        draw: function (pen, t, ctx) {
          if (pen.away(spec.p) > 300) return;
          var x = frac(t * 0.018), stops = 5, u = (x < 0.5 ? x * 2 : 2 - x * 2) * stops, k = Math.floor(u), y = y0 + (y1 - y0) * (k + sm((u - k - 0.6) / 0.4)) / stops;
          var sway = Math.sin(t * 0.8) * 0.05, f = child(frame([spec.p[0], y, spec.p[2]], spec.yaw || 0, 1), [0, 0, 0], 0, 0, sway * 0.4);
          pen.part(f, 'box', [0, -0.2, 0], [9.0, 0.4, 3.4], WOOD);
          for (var s = -1; s <= 1; s += 2) {
            pen.part(f, 'box', [0, 2.6, s * 1.6], [9.0, 0.3, 0.3], RED);
            pen.part(f, 'box', [0, 1.4, s * 1.6], [9.0, 0.24, 0.24], RED);
            for (var q = -1; q <= 1; q++) pen.part(f, 'box', [q * 4.3, 1.3, s * 1.6], [0.3, 2.8, 0.3], RED);
            pen.rod(point(f, [s * 4.2, 2.7, 0]), point(frame([spec.p[0], 99, spec.p[2]], spec.yaw || 0, 1), [s * 4.2, 0, 1.6]), 0.14, '#e8d8b0', null, 'box');
          }
          pen.part(f, 'box', [3.0, 0.7, 0.4], [1.1, 1.4, 1.1], STEEL, { m: 'metal' });
          pen.part(f, 'box', [3.0, 1.42, 0.4], [0.95, 0.1, 0.95], '#8ad8ff');
          if (M()) {
            var wipe = t * 3.4;
            person(pen, child(f, [-1.0 + Math.sin(t * 0.5) * 1.6, 0, 0.1], 0, 0, 0), M().merge(M().idle(t, 3), { t: t, hat: 'cap', hatColour: TEAL, kit: ['apron'],
              aimR: [-0.8 + Math.sin(wipe) * 0.8, 2.8 + Math.cos(wipe) * 0.6, 1.7], aimL: twistOn(ctx) ? [1.2, 3.4, 0.4] : undefined,
              hold: function (p2, h) { p2.part(h, 'box', [0, 0.1, 0.35], [1.4, 0.3, 0.2], BRASS); p2.part(h, 'box', [0, -0.3, 0.2], [0.2, 0.8, 0.2], WOOD); } }));
          }
        }
      };
    });

    // ---------------------------------------------------------- the Stamp Hall
    /* The shredder: two drums of teeth turning into each other, forms going in
       from the belt, ribbons coming out underneath for the wind to have. */
    Rigs.register('ministry_shredder', function (spec) {
      var w = spec.w || 15, r = spec.r || 2.3, gap = spec.gap || 3.4;
      return {
        radius: 70,
        draw: function (pen, t, ctx) {
          var a = pen.away(spec.p), fast = twistOn(ctx) ? 9 : 5.4, k, s;
          if (a > 330) return;
          for (s = -1; s <= 1; s += 2) {
            var g = child(frame(spec.p, 0, 1), [0, 0, s * gap / 2 + s * 0.1], -s * t * fast, 0, 0);
            pen.part(g, 'cyl', [0, 0, 0], [r * 1.5, w, r * 1.5], '#5a606c', { rz: PI / 2, m: 'metal' });
            var n = a < 90 ? 9 : 5;
            for (k = 0; k < n; k++) {
              var x = (k - (n - 1) / 2) * w / n;
              for (var q = 0; q < 4; q++) pen.part(child(g, [x, 0, 0], q * PI / 2 + k * 0.4, 0, 0), 'box', [0, r * 0.95, 0], [w / n * 0.5, r * 0.62, 0.7], STEEL, { m: 'metal' });
            }
          }
          pen.part(frame(spec.p, 0, 1), 'box', [0, -1.6, 0], [w, 0.4, gap + r], '#ff5a2a', { m: 'neon', a: 0.4 + 0.12 * Math.sin(t * 7) });
          for (k = 0; k < 34; k++) {
            var u = frac(t * 0.34 + hash(k)), x0 = (hash(k * 3.1) - 0.5) * w * 0.9;
            var p = [spec.p[0] + x0 + Math.sin(t * 1.4 + k) * u * 4 - u * 5, spec.p[1] - 3 - u * 34, spec.p[2] + (hash(k * 5.7) - 0.5) * 4 + Math.cos(t + k) * u * 4];
            pen.part(child(frame(p, t * 2 + k, 1), [0, 0, 0], Math.sin(t * 3 + k) * 0.9, 0, 0), 'box', [0, 0, 0], [0.22, 2.4, 0.05], [PAPER, YELLOW, PINKISH, PAPER, SKYBLUE][k % 5], { a: 1 - u * u });
          }
        }
      };
    });

    /* The forms on the belt, coming the other way: blank until a stamp has
       been down on them, and then not. */
    Rigs.register('ministry_forms', function (spec) {
      var L = spec.length || 68, across = spec.across || [-4.4, 4.4], v = spec.v || 6, pitch = 11.4;
      return {
        radius: L / 2 + 30,
        at: [spec.p[0], spec.p[1], spec.p[2] + L / 2],
        draw: function (pen, t, ctx) {
          var n = Math.ceil(L / pitch) + 1;
          for (var c = 0; c < across.length; c++) {
            for (var k = 0; k < n; k++) {
              // (each goes down the belt; ``z`` how far it still has to the shredder)
              var z = L + pitch - frac((t * v / pitch + k + (c ? 0.5 : 0)) / n) * n * pitch;
              if (z < -4 || z > L + 1) continue;
              var born = Math.floor((t * v / pitch + k + (c ? 0.5 : 0)) / n), col = [PAPER, YELLOW, PINKISH, PAPER][(k + c + born) % 4], tip = z < 3 ? (3 - z) * 0.2 : 0;
              // (the right way up for whoever is running at them)
              var f = child(frame([spec.p[0] + across[c], spec.p[1] + 0.08 - tip * 2.4, spec.p[2] + z], PI, 1), [0, 0, 0], tip, 0, 0);
              if (pen.away(f.p) > 260) continue;
              pen.part(f, 'box', [0, 0, 0], [6.6, 0.06, 8.6], col);
              for (var r = 0; r < 5; r++) pen.part(f, 'box', [-0.6, 0.05, -3.2 + r * 1.1], [4.4 - (r % 3) * 0.7, 0.04, 0.16], INK);
              pen.part(f, 'box', [0, 0.05, -3.9], [3.4, 0.05, 0.5], INK);
              // stamped, if it has got as far as the first of them
              if (z < 50) {
                var word = ['DENIED', 'DENIED', 'LATE', 'APPROVED'][(k * 3 + c + born * 5) % 4], ink = word === 'APPROVED' ? '#1f9a5a' : (word === 'LATE' ? INK : RED);
                pen.part(f, 'box', [0.4, 0.07, 1.9], [5.0, 1.9, 0.05], col, { rx: -PI / 2, ry: 0.28, dec: sign(word, '#fffdf4', ink, 5.0, 1.9) });
              }
            }
          }
        }
      };
    });

    /* The clerks at the belt's sides: a dab on the pad, a turn, a dab. */
    Rigs.register('ministry_inkers', function (spec) {
      var n = spec.n || 5, pitch = spec.pitch || 13;
      return {
        radius: n * pitch + 10,
        draw: function (pen, t, ctx) {
          var hot = twistOn(ctx) ? 1 : 0;
          for (var k = 0; k < n; k++) {
            var p = [spec.p[0], spec.p[1], spec.p[2] + k * pitch], a = pen.away(p);
            if (a > 200) continue;
            var f = frame(p, spec.yaw || 0, 1), s = k * 2.3 + (spec.seed || 0), x = frac(t * (hot ? 1.1 : 0.5) + s * 0.3), arm = Math.abs(Math.sin(x * PI));
            if (a > 70 || !M()) { pen.part(f, 'box', [0, 3.2, 0], [2.7, 2.0, 1.0], TOP); pen.part(f, 'box', [0, 1.2, 0], [1.9, 2.4, 1.0], LEGS); pen.part(f, 'box', [0, 4.75, 0], [1.4, 1.25, 1.35], SKIN); continue; }
            person(pen, f, M().merge(M().idle(t, s), { t: t, turn: Math.sin(t * 0.8 + s) * 0.3, aimR: [-0.7 + arm * 1.0, 1.1 + arm * 0.9, 1.6], aimL: hot ? [1.2, 3.5, 0.4] : [0.9, 1.0, 1.4],
              hat: 'visor', hatColour: [RED, TEAL, INK][k % 3], kit: ['apron', 'armband'], hold: function (p2, h) { p2.part(h, 'box', [0, 0, 0.2], [0.34, 0.9, 0.34], WOOD); p2.part(h, 'box', [0, -0.5, 0.2], [0.9, 0.3, 0.7], RED); } }));
          }
        }
      };
    });

    /* Capsules in the pneumatic tube, one after another. */
    Rigs.register('ministry_capsules', function (spec) {
      var pts = spec.way, cum = [0], n = spec.n || 4, i;
      for (i = 1; i < pts.length; i++) cum.push(cum[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1], pts[i][2] - pts[i - 1][2]));
      var L = cum[cum.length - 1];
      var at = function (s) { return SM ? SM.along(pts, cum, s) : pts[0]; };
      return {
        radius: 320,
        draw: function (pen, t, ctx) {
          var v = (spec.v || 50) * 1.15 * (twistOn(ctx) ? 1.5 : 1);
          for (var k = 0; k < n; k++) {
            var s = frac(t * v / (L + 120) + k / n + (spec.seed || 0)) * (L + 120);
            if (s > L - 3) continue;
            var p = at(s), q = at(s + 2.4);
            if (pen.away(p) > 420) continue;
            var yaw = Math.atan2(q[0] - p[0], q[2] - p[2]), pitch = Math.atan2(Math.hypot(q[0] - p[0], q[2] - p[2]), q[1] - p[1]);
            var f = { p: p, r: Rigs.rot(pitch, yaw, 0), s: 1 };
            pen.part(f, 'cyl', [0, 0, 0], [3.4, 5.4, 3.4], [BRASS, RED, TEAL, BRASS][k % 4], { m: 'metal' });
            pen.part(f, 'cyl', [0, 2.9, 0], [3.9, 0.8, 3.9], INK_2);
            pen.part(f, 'cyl', [0, -2.9, 0], [3.9, 0.8, 3.9], INK_2);
            pen.part(f, 'cyl', [0, 0, 0], [3.6, 1.0, 3.6], PAPER);
          }
        }
      };
    });

    // ------------------------------------------------------------- the Archives
    /* The archivist, going along the shelves with a lamp, looking for 1828. */
    Rigs.register('ministry_archivist', function (spec) {
      return {
        radius: 40,
        draw: function (pen, t, ctx) {
          if (!M() || pen.away(spec.p) > 150) return;
          var W = 9, x = frac(t * 0.028), go = x < 0.42 ? sm(x / 0.42) : (x < 0.5 ? 1 : (x < 0.92 ? 1 - sm((x - 0.5) / 0.42) : 0)), back = x >= 0.46 && x < 0.96;
          var moving = (x < 0.42) || (x >= 0.5 && x < 0.92), f = frame([spec.p[0], spec.p[1], spec.p[2] - 22 + go * W * 1.6], back ? PI : 0, 1);
          var o = M().merge(moving ? M().walk(t * 5.4, 0.4) : M().idle(t, 5), { t: t, ra: -1.5, rx: 0.2, hat: 'nightcap' in M().HATS ? 'nightcap' : 'beanie', hatColour: INK, kit: ['scarf'], nod: moving ? 0 : -0.25,
            hold: function (p2, h) {
              p2.part(h, 'box', [0, 0.1, 0.2], [0.14, 0.7, 0.14], BRASS, { m: 'metal' });
              p2.part(h, 'box', [0, -0.6, 0.2], [0.9, 1.1, 0.9], LAMP, { m: 'neon' });
              p2.part(h, 'box', [0, 0.02, 0.2], [1.1, 0.2, 1.1], BRASS_2, { m: 'metal' });
            } });
          var fr = person(pen, f, o);
          if (fr) pen.part(frame(point(f, [-1.3, 3.0, 2.0]), 0, 1), 'sph', [0, 0, 0], [9, 9, 9], LAMP, { m: 'neon', a: 0.1 });
        }
      };
    });

    /* The wheels on the ends of the shelves: somebody was turning this one. */
    Rigs.register('ministry_crank', function (spec) {
      var r = spec.r || 1.5, s = spec.seed || 0;
      return {
        radius: 8,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 90) return;
          var x = frac(t * 0.07 + s * 0.23), a = x < 0.3 ? sm(x / 0.3) * TAU : 0, f = child(frame(spec.p, spec.yaw || 0, 1), [0, 0, 0.3], 0, 0, a);
          pen.part(f, 'torus', [0, 0, 0], [r * 2, 0.7, r * 2], RED, { rx: PI / 2, m: 'metal' });
          for (var k = 0; k < 3; k++) pen.part(child(f, [0, 0, 0], 0, 0, k * TAU / 3), 'box', [0, r * 0.45, 0], [0.24, r * 0.9, 0.24], BRASS, { m: 'metal' });
          pen.part(f, 'box', [0, r * 0.8, 0.4], [0.3, 0.3, 0.8], BRASS, { m: 'metal' });
        }
      };
    });

    /* Mist round the feet of the shelves. */
    Rigs.register('ministry_mist', function (spec) {
      var w = spec.w || 80, d = spec.d || 40, n = spec.n || 12;
      return {
        radius: 70,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 170) return;
          for (var i = 0; i < n; i++) {
            var x = frac(hash(i * 1.7) + t * 0.006 * (1 + hash(i))) - 0.5, z = hash(i * 4.1) - 0.5, a = Math.sin((x + 0.5) * PI);
            pen.part(frame([spec.p[0] + x * w, spec.p[1] + Math.sin(t * 0.3 + i) * 0.4, spec.p[2] + z * d], i, 1), 'sph', [0, 0, 0], [22 + hash(i) * 14, 2.4, 13], '#d8ecff', { a: 0.13 * a });
          }
        }
      };
    });

    /* Snail mail.  All corners, like every animal here. */
    Rigs.register('ministry_snail', function (spec) {
      var W = spec.w || 40;
      return {
        radius: W + 10,
        blocks: true,
        draw: function (pen, t) {
          var u = frac(t * 0.0045), out = u < 0.5, x = out ? u * 2 : 2 - u * 2, p = [spec.p[0] + x * W, spec.p[1], spec.p[2]];
          if (pen.away(p) > 80) return;
          var g = Math.sin(t * 2.2) * 0.12, f = frame(p, out ? PI / 2 : -PI / 2, 1.15);
          pen.part(f, 'box', [0, 0.26, 0.1], [0.9, 0.5, 3.0 + g], '#d8b87a');
          pen.part(f, 'box', [0, 0.62, 1.5 + g * 0.5], [0.7, 0.9, 0.7], '#d8b87a');
          for (var s = -1; s <= 1; s += 2) {
            var e = child(f, [s * 0.22, 1.0, 1.7 + g * 0.5], 0.25 + Math.sin(t * 1.3 + s) * 0.15, 0, s * 0.18);
            pen.part(e, 'box', [0, 0.4, 0], [0.12, 0.8, 0.12], '#d8b87a');
            pen.part(e, 'box', [0, 0.86, 0], [0.24, 0.24, 0.24], INK_2);
          }
          pen.part(f, 'box', [0, 1.35, -0.35], [1.1, 1.8, 1.9], '#a8242a');
          pen.part(f, 'box', [0, 1.45, -0.3], [1.24, 1.2, 1.2], '#d84a3a');
          pen.part(f, 'box', [0, 1.5, -0.28], [1.36, 0.6, 0.6], YELLOW);
          // the letter on its back, first class in 1911
          pen.part(f, 'box', [0, 2.4, -0.35], [1.8, 0.14, 1.3], PAPER);
          pen.part(f, 'box', [0.55, 2.49, -0.02], [0.4, 0.05, 0.4], RED);
          pen.part(f, 'box', [0, 0.03, -3.4], [0.6, 0.04, 4.2], '#e8fff4', { a: 0.4 });
        }
      };
    });

    // ----------------------------------------------------------- the light-well
    /* A row of clerks.  All of them, on every floor, bring their stamps down
       on the same beat -- until it is five to five. */
    Rigs.register('ministry_clerks', function (spec) {
      var n = spec.n || 10, pitch = spec.pitch || 8.4, dir = spec.dir || [1, 0], seed = spec.seed || 0, panic = 0;
      var mid = [spec.p[0] + dir[0] * (n - 1) * pitch / 2, spec.p[1], spec.p[2] + dir[1] * (n - 1) * pitch / 2];
      return {
        radius: n * pitch / 2 + 20,
        at: mid,
        update: function (dt, t, ctx) { panic = approach(panic, twistOn(ctx) ? 1 : 0, 2.5, dt); },
        draw: function (pen, t, ctx) {
          var e = pen.eye;
          if (e) {
            // seen from inside the light-well, in at the great window, or
            // from over the edge of the roof: from anywhere else there is a
            // wall in the way
            var c = spec.at0 || (spec.at0 = ctx && ctx.extra && machine(ctx, 'ministry_plane') ? wellOf(machine(ctx, 'ministry_plane')) : [spec.p[0], spec.p[2]]);
            var dx = Math.abs(e[0] - c[0]), dz = e[2] - c[1], inside = dx < 57 && Math.abs(dz) < 49;
            if (!inside && !(dz >= 48 && dx < 40 + (dz - 48) * 1.2) && e[1] < 101) return;
            if (inside && Math.abs(e[1] - spec.p[1]) > 62) return;
          }
          for (var k = 0; k < n; k++) {
            var p = [spec.p[0] + dir[0] * k * pitch, spec.p[1], spec.p[2] + dir[1] * k * pitch], a = pen.away(p), s = seed + k * 1.31;
            if (a > 260) continue;
            var f = frame(p, spec.yaw || 0, 1), mine = panic > 0.5 ? hash(s) * 0.9 : 0;
            clerk(pen, f, t, s, stampBeat(t * (1 + panic * 0.8), mine), panic * (hash(s * 3.3) > 0.35 ? 1 : 0), a);
            if (panic > 0.3 && a < 120) {
              // their papers going up
              for (var q = 0; q < 2; q++) {
                var u = frac(t * 0.7 + hash(s + q * 3));
                sheet(pen, child(frame([p[0] + Math.sin(t + s + q) * 1.4, p[1] + 4 + u * 7, p[2] + Math.cos(t * 1.3 + s) * 1.4], t * 3 + s, 1), [0, 0, 0], t * 4 + s, 0, 0), 1.0, 1.4, 0.2, PAPER);
              }
            }
          }
          if (panic < 0.3 && spec.floor === 70 && k) {
            var beat = Math.floor(t * 0.92 + 0.3);
            if (this.beat !== beat) { if (this.beat !== undefined && ctx && ctx.sound) ctx.sound('ss_ministry_thousand', mid, 0.35); this.beat = beat; }
          }
        }
      };
    });
    /* The middle of the light-well, from the way the planes go round it. */
    var wellOf = function (m) {
      var lo = [1e9, 1e9], hi = [-1e9, -1e9];
      m.pts.forEach(function (q) { lo[0] = Math.min(lo[0], q[0]); hi[0] = Math.max(hi[0], q[0]); lo[1] = Math.min(lo[1], q[2]); hi[1] = Math.max(hi[1], q[2]); });
      return [(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2];
    };

    /* The small post: capsules up and down the tubes in the light-well's
       corners, each in its own time. */
    Rigs.register('ministry_smallpost', function (spec) {
      var H = spec.h || 60;
      return {
        radius: 90,
        draw: function (pen, t, ctx) {
          if (pen.away([spec.p[0], spec.p[1] + H / 2, spec.p[2]]) > 230) return;
          var fast = twistOn(ctx) ? 2 : 1;
          for (var k = 0; k < 4; k++) {
            var x = spec.p[0] + (k % 2 ? 1 : -1) * spec.dx, z = spec.p[2] + (k < 2 ? 1 : -1) * spec.dz;
            for (var j = 0; j < 3; j++) {
              var u = frac(t * 0.19 * fast * (1 + hash(k * 3 + j) * 0.5) + hash(k * 7 + j * 3)) * 1.8;
              if (u > 1) continue;
              var y = spec.p[1] + 2 + ((k + j) % 2 ? u : 1 - u) * (H - 4), f = frame([x, y, z], 0, 1);
              pen.part(f, 'cyl', [0, 0, 0], [1.1, 2.0, 1.1], [RED, BRASS, TEAL][(k + j) % 3], { m: 'metal' });
              pen.part(f, 'cyl', [0, 1.1, 0], [1.3, 0.35, 1.3], INK_2);
              pen.part(f, 'cyl', [0, -1.1, 0], [1.3, 0.35, 1.3], INK_2);
            }
          }
        }
      };
    });

    /* The mail room: letters into the holes, letters out of the holes. */
    Rigs.register('ministry_sorters', function (spec) {
      var n = spec.n || 6, pitch = spec.pitch || 13;
      return {
        radius: n * pitch / 2 + 16,
        draw: function (pen, t, ctx) {
          var hot = twistOn(ctx) ? 2.4 : 1;
          for (var k = 0; k < n; k++) {
            var p = [spec.p[0] + (k - (n - 1) / 2) * pitch, spec.p[1], spec.p[2]], a = pen.away(p);
            if (a > 120 || !M()) continue;
            var s = k * 1.9 + (spec.seed || 0), x = t * 0.8 * hot + s, i = Math.floor(x), u = x - i, tx = (hash(i + k * 9) - 0.5) * 2.6, ty = 1.6 + hash(i * 3 + k) * 2.6;
            var reach = u < 0.5 ? sm(u * 2) : 1 - sm((u - 0.5) * 2);
            person(pen, frame(p, PI, 1), M().merge(M().idle(t, s), { t: t, aimR: [-0.6 + (tx + 0.6) * reach, 1.0 + (ty - 1.0) * reach, 1.4 + reach * 0.4], aimL: [0.9, 1.2, 1.3], turn: tx * 0.2 * reach,
              hat: 'visor', hatColour: RED, kit: ['satchel'], hold: function (p2, h) { if (u < 0.5) p2.part(h, 'box', [0, 0.1, 0.4], [1.0, 0.7, 0.08], [PAPER, YELLOW, PINKISH][(i + k) % 3]); },
              holdL: function (p2, h) { p2.part(h, 'box', [0, 0.1, 0.3], [1.0, 0.7, 0.5], PAPER); } }));
          }
        }
      };
    });

    /* The paternoster's wheel, behind its little window on Appeals. */
    Rigs.register('ministry_wheel', function (spec) {
      var r = spec.r || 3;
      return {
        radius: 12,
        draw: function (pen, t, ctx) {
          if (pen.away(spec.p) > 110) return;
          var f = child(frame(spec.p, spec.yaw || 0, 1), [0, 0, 0.3], 0, 0, -t * 1.4 * (twistOn(ctx) ? 1.5 : 1));
          pen.part(f, 'torus', [0, 0, 0], [r * 2, 1.2, r * 2], BRASS, { rx: PI / 2, m: 'metal' });
          for (var k = 0; k < 6; k++) pen.part(child(f, [0, 0, 0], 0, 0, k * TAU / 6), 'box', [0, r * 0.45, 0], [0.4, r * 0.9, 0.3], BRASS_2, { m: 'metal' });
          pen.part(f, 'cyl', [0, 0, 0], [1.6, 0.8, 1.6], RED, { rx: PI / 2 });
        }
      };
    });

    // ---------------------------------------------------------------- the roof
    Rigs.register('ministry_flag', function (spec) {
      var w = spec.w || 8, h = spec.h || 5, n = 7, s = spec.seed || 0;
      return {
        radius: 20,
        draw: function (pen, t, ctx) {
          // length hung on length, so that it never comes apart as it flies
          var gust = twistOn(ctx) ? 1.9 : 1, step = w / n, f = child(frame(spec.p, 0.5 + Math.sin(t * 0.2 + s) * 0.25, 1), [0.3, 0, 0], 0, 0, -0.04);
          for (var k = 0; k < n; k++) {
            f = child(f, [k ? step : 0, 0, 0], 0, Math.sin(t * 5 * gust - k * 0.95 + s) * (0.1 + k * 0.035), Math.cos(t * 3.1 * gust - k * 0.7 + s) * 0.025);
            pen.part(f, 'box', [step / 2, 0, 0], [step + 0.1, h, 0.14], spec.c || RED);
            pen.part(f, 'box', [step / 2, h * 0.36, 0], [step + 0.1, h * 0.1, 0.18], PAPER);
            pen.part(f, 'box', [step / 2, -h * 0.36, 0], [step + 0.1, h * 0.1, 0.18], PAPER);
            if (k === 3) for (var e = 0; e < 2; e++) pen.part(child(f, [step / 2, 0, 0], 0, e * PI, 0), 'box', [0, 0, 0.16], [h * 0.56, h * 0.56, 0.05], PAPER, { dec: 'ministry_seal' });
          }
        }
      };
    });

    /* The telephone.  It is for you.  Nobody is going to answer it. */
    Rigs.register('ministry_telephone', function (spec) {
      return {
        radius: 24,
        draw: function (pen, t, ctx) {
          var hot = twistOn(ctx), x = frac(t * 0.18), ring = hot || (x < 0.09 || (x > 0.13 && x < 0.22)), j = ring ? Math.abs(Math.sin(t * 34)) * 0.7 : 0;
          var f = child(frame(spec.p, 0, 1), [0, j, 0], 0, 0, ring ? Math.sin(t * 47) * 0.06 : 0), k;
          pen.part(f, 'box', [0, 1.5, 0], [11.4, 1.3, 1.8], INK_2);
          for (k = -1; k <= 1; k += 2) { pen.part(f, 'box', [k * 5.0, 0.8, 0], [2.6, 1.9, 3.0], INK_2); pen.part(f, 'box', [k * 5.0, -0.1, 0], [2.9, 0.4, 3.3], BRASS, { m: 'metal' }); }
          if (ring && pen.away(spec.p) < 220) {
            for (k = 0; k < 3; k++) {
              var u = frac(t * 2 + k / 3);
              for (var s = -1; s <= 1; s += 2) pen.part(child(frame(spec.p, 0, 1), [s * (7 + u * 5), 3 + u * 3, 0], 0, 0, s * -0.7), 'box', [0, 0, 0], [0.4, 3.0 + u * 2, 0.4], RED, { m: 'neon', a: 0.8 * (1 - u) });
            }
          }
          var slot = Math.floor(t * 0.18);
          if (x < 0.05 && this.rung !== slot) { this.rung = slot; if (ctx && ctx.sound) ctx.sound('ss_ministry_ring', spec.p, 0.6); }
        }
      };
    });

    /* The pen: it waits in its stand; when a racer crosses the line it gets up
       and signs. */
    Rigs.register('ministry_pen', function (spec) {
      var since = -99, rest = spec.rest_p || spec.p;
      return {
        radius: 60,
        event: function (kind, msg, ctx) {
          if (kind === 'cp' && msg && msg.finish) { since = Rigs.clock(); if (ctx && ctx.sound) ctx.sound('ss_ministry_sign', spec.p, 0.9); }
        },
        draw: function (pen, t, ctx) {
          var age = t - since, idle = age > 6, f, k;
          // the stand
          var st = frame(rest, 0, 1);
          pen.part(st, 'box', [0, 0.8, 0], [5.4, 1.6, 5.4], INK_2);
          pen.part(st, 'box', [0, 1.7, 0], [4.6, 0.3, 4.6], BRASS, { m: 'metal' });
          pen.part(st, 'cyl', [0, 2.6, 0], [2.6, 2.0, 2.6], BRASS, { m: 'metal' });
          // the signature so far: loops across the form
          var show = idle ? 1 : Math.min(1, age / 2.6), N = 46, tip = null;
          var at = function (i) {
            var u = i / N, y = Math.sin(u * 25) * (1 - u * 0.55) * 1.7;
            return [spec.p[0] - 1.2 - y - (i > N - 9 ? 1.4 : 0), spec.p[1] + 0.05, spec.p[2] - 7 + u * 13.5 + Math.cos(u * 25) * 0.7];
          };
          for (k = 0; k < Math.floor(N * show); k++) {
            var a = at(k), b = at(k + 1);
            pen.rod(a, b, 0.3, idle ? '#4a5aa0' : INK, null, 'box');
            tip = b;
          }
          if (idle) {
            f = child(st, [0, 2.4, 0], 0.16 + Math.sin(t * 0.7) * 0.01, 0.6, 0.12);
          } else {
            var w = age < 2.6 ? 0 : sm((age - 2.6) / 1.2), h = tip || at(0), home = [rest[0], rest[1] + 2.4, rest[2]];
            var p = [h[0] + (home[0] - h[0]) * w, h[1] + (home[1] - h[1]) * w + Math.sin(w * PI) * 14, h[2] + (home[2] - h[2]) * w];
            f = child(frame(p, 0.6, 1), [0, 0, 0], 0.62 - w * 0.46, 0, 0.35 - w * 0.23);
          }
          // a fountain pen, nib down
          pen.part(f, 'cone', [0, 1.5, 0], [1.5, 3.0, 1.5], BRASS, { rx: PI, m: 'metal' });
          pen.part(f, 'cyl', [0, 3.6, 0], [1.9, 1.6, 1.9], BRASS_2, { m: 'metal' });
          pen.part(f, 'cyl', [0, 9.6, 0], [2.6, 10.6, 2.6], RED_2);
          pen.part(f, 'cyl', [0, 15.2, 0], [2.9, 0.9, 2.9], BRASS, { m: 'metal' });
          pen.part(f, 'cyl', [0, 21.0, 0], [2.8, 11.0, 2.8], RED);
          pen.part(f, 'cyl', [0, 26.8, 0], [2.2, 0.9, 2.2], BRASS, { m: 'metal' });
          pen.part(f, 'box', [0, 21.6, 1.7], [0.6, 9.0, 0.4], BRASS, { m: 'metal' });
        }
      };
    });

    Rigs.register('ministry_lampglow', function (spec) {
      var w = spec.w || 20, h = spec.h || 20, d = spec.d || 8;
      return {
        radius: 40,
        draw: function (pen, t) {
          var f = frame(spec.p, 0, 1);
          for (var k = 0; k < 4; k++) pen.part(f, 'box', [0, -(k + 0.5) * h / 4, k * 1.0], [w * (0.86 + k * 0.12), h / 4, d * (0.9 + k * 0.3)], LAMP, { m: 'neon', a: 0.085 - k * 0.012 });
        }
      };
    });

    Rigs.register('ministry_steam', function (spec) {
      var s = spec.s || 1;
      return {
        radius: 20,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 200) return;
          for (var k = 0; k < 6; k++) {
            var u = frac(t * 0.32 + k / 6), z = (0.5 + u * 1.6) * s;
            pen.part(frame([spec.p[0] + Math.sin(t * 0.8 + k * 2 + u * 3) * u * 1.6 * s, spec.p[1] + u * 7 * s, spec.p[2] + Math.cos(t * 0.6 + k) * u * s], u * 2, 1), 'box', [0, 0, 0], [z, z, z], '#ffffff', { a: 0.34 * (1 - u) });
          }
        }
      };
    });

    /* The Ministry cat, asleep in STILL IN.  Boxes, all of it. */
    Rigs.register('ministry_cat', function (spec) {
      var ORANGE = '#e88a3a', DARK = '#b8641e', WHITE = '#fff4e0';
      return {
        radius: 12,
        blocks: true,
        draw: function (pen, t, ctx) {
          if (pen.away(spec.p) > 170) return;
          var who = near(ctx, spec.p, 9, 10), up = this.up = approach(this.up || 0, who || twistOn(ctx) ? 1 : 0, 3, 0.03), b = Math.sin(t * 1.6) * 0.05;
          var f = frame(spec.p, spec.yaw || 0, 1.35);
          pen.part(f, 'box', [0, 0.75 + b, 0], [1.9, 1.5 + b, 3.2], ORANGE);
          for (var k = -1; k <= 1; k++) pen.part(f, 'box', [0, 0.8 + b, k * 0.95 - 0.2], [1.96, 1.44 + b, 0.3], DARK);
          pen.part(f, 'box', [0, 0.3, 1.3], [1.5, 0.5, 1.3], WHITE);
          var h = child(f, [0.2, 1.0 + up * 0.9, 1.9 - up * 0.1], 0.25 - up * 0.3, who ? Math.atan2(who.pos[0] - spec.p[0], who.pos[2] - spec.p[2]) - (spec.yaw || 0) : 0.4, 0);
          pen.part(h, 'box', [0, 0.35, 0], [1.4, 1.2, 1.2], ORANGE);
          pen.part(h, 'box', [0, 0.1, 0.62], [0.7, 0.5, 0.3], WHITE);
          pen.part(h, 'box', [0, 0.26, 0.78], [0.2, 0.14, 0.1], '#ff8a9a');
          for (var s = -1; s <= 1; s += 2) {
            var tw = Math.sin(t * 0.9 + s) > 0.96 ? Math.sin(t * 40) * 0.3 : 0;
            pen.part(child(h, [s * 0.48, 1.0, -0.1], 0, 0, tw), 'box', [0, 0.12, 0], [0.36, 0.5, 0.24], DARK);
            pen.part(h, 'box', [s * 0.36, 0.45, 0.62], [0.28, 0.06 + up * 0.24, 0.05], INK_2);
          }
          for (k = 0; k < 4; k++) pen.part(child(f, [1.0, 0.24, -1.5], 0, -0.5 - k * 0.42 + Math.sin(t * 1.1) * 0.1 * k, 0), 'box', [0.1, 0, -0.5 - k * 0.75], [0.4, 0.4, 0.9], k % 2 ? DARK : ORANGE);
        }
      };
    });

    /* The Minister: a top hat, a very large chair. */
    Rigs.register('ministry_minister', function (spec) {
      return {
        radius: 14,
        draw: function (pen, t, ctx) {
          if (!M() || pen.away(spec.p) > 260) return;
          var hot = twistOn(ctx), f = frame(spec.p, Math.sin(t * 0.23) * 0.3, 1.5), o;
          if (hot) o = { t: t, la: -2.6 + Math.sin(t * 9) * 0.4, ra: -2.6 - Math.sin(t * 9) * 0.4, turn: Math.sin(t * 6) * 0.6, bob: Math.abs(Math.sin(t * 7)) * 0.5 };
          else {
            var x = frac(t * 0.1);
            o = M().merge(M().idle(t, 1), { aimR: x < 0.5 ? [-0.5 + Math.sin(t * 6) * 0.3, 1.7, 1.6] : [-0.9, 2.5 + Math.sin(t * 3) * 0.1, 0.9], aimL: [0.8, 1.6, 1.5], nod: x < 0.5 ? 0.3 : 0, t: t });
          }
          o.hat = 'tophat'; o.kit = ['tie', 'vest'];
          person(pen, f, o);
        }
      };
    });

    // ----------------------------------------------------------------- the sky
    /* Papers on the wind: a few on an ordinary day; at five to five, all of
       them. */
    Rigs.register('ministry_storm', function (spec) {
      var R = spec.r || 120, n = spec.n || 60, on = 0, spin = 0;
      return {
        radius: R + 100,
        update: function (dt, t, ctx) { on = approach(on, twistOn(ctx) ? 1 : 0, 1.4, dt); spin += dt * (0.1 + on * 0.55); },
        draw: function (pen, t, ctx) {
          var many = Math.round(n * (0.3 + on * 2.9));
          for (var i = 0; i < many; i++) {
            var h1 = hash(i * 1.3), h2 = hash(i * 2.9), h3 = hash(i * 4.7), a = spin * (0.6 + h1 * 0.8) + i * 2.4, d = R * (0.35 + 0.75 * h2);
            var p = [spec.p[0] + Math.cos(a) * d, spec.p[1] + (h3 - 0.45) * 90 + Math.sin(t * 0.7 + i) * 5 + on * Math.sin(spin * 2 + i) * 14, spec.p[2] + Math.sin(a) * d * 0.9];
            if (pen.away(p) > 420) continue;
            var tum = t * (1.2 + on * 3) + i;
            sheet(pen, child(frame(p, -a, 1), [0, 0, 0], Math.sin(tum) * 1.1, 0, Math.cos(tum * 0.8) * 0.9), 2.2, 3.0, 0.24, [PAPER, PAPER, YELLOW, PINKISH, SKYBLUE][i % 5]);
          }
        }
      };
    });

    /* Forms that have learnt to fly: folded into cranes, a flock of them. */
    var crane = function (pen, f, flap, col, s) {
      pen.part(f, 'box', [0, 0, 0], [0.5 * s, 0.7 * s, 2.0 * s], col);
      for (var e = -1; e <= 1; e += 2) {
        var w = child(f, [e * 0.2 * s, 0.25 * s, 0.1 * s], 0, 0, e * flap);
        pen.part(w, 'box', [e * 0.9 * s, 0, 0], [1.7 * s, 0.07, 1.5 * s], col);
        var w2 = child(w, [e * 1.7 * s, 0, 0], 0, 0, e * flap * 0.7);
        pen.part(w2, 'box', [e * 0.7 * s, 0, -0.1 * s], [1.4 * s, 0.07, 1.0 * s], '#ffffff');
        pen.part(w, 'box', [e * 0.9 * s, 0.06, 0.2 * s], [1.0 * s, 0.03, 0.1 * s], INK);
      }
      var n = child(f, [0, 0.3 * s, 0.9 * s], -0.8, 0, 0);
      pen.part(n, 'box', [0, 0, 0.6 * s], [0.18 * s, 0.24 * s, 1.3 * s], col);
      pen.part(child(n, [0, 0, 1.2 * s], 1.3, 0, 0), 'box', [0, 0, 0.3 * s], [0.18 * s, 0.22 * s, 0.7 * s], col);
      pen.part(child(f, [0, 0.2 * s, -0.9 * s], 0.75, 0, 0), 'box', [0, 0, -0.7 * s], [0.3 * s, 0.14 * s, 1.6 * s], col);
    };
    Rigs.register('ministry_birds', function (spec) {
      var R = spec.r || 80, n = spec.n || 8, seed = spec.seed || 0;
      return {
        radius: R + 30,
        blocks: true,
        draw: function (pen, t) {
          var a = t * 0.13 + seed;
          for (var i = 0; i < n; i++) {
            // a vee of them, going round
            var row = Math.ceil(i / 2), side = i % 2 ? 1 : -1, b = a - row * 0.055, d = R + side * row * 3.4;
            var p = [spec.p[0] + Math.cos(b) * d, spec.p[1] + Math.sin(t * 0.4 + seed) * 6 - row * 0.8 + Math.sin(t * 1.7 + i) * 0.6, spec.p[2] + Math.sin(b) * d];
            if (pen.away(p) > 460) continue;
            crane(pen, frame(p, -b, 1), Math.sin(t * 6 + i * 0.7) * 0.55 + 0.12, [PAPER, YELLOW, PINKISH, SKYBLUE][i % 4], 2.0);
          }
        }
      };
    });

    /* A form that folds itself up: flat, in half, in half again, a crane --
       and off it goes. */
    Rigs.register('ministry_folding', function (spec) {
      var seed = spec.seed || 0;
      return {
        radius: 80,
        blocks: true,
        draw: function (pen, t) {
          var x = frac(t * 0.075 + seed * 0.21), col = [PAPER, YELLOW, PINKISH][Math.floor(t * 0.075 + seed * 0.21) % 3], p = spec.p, k;
          if (pen.away(p) > 340) return;
          if (x < 0.55) {
            // drifting, and folding: the halves come up and over
            var a = sm((x - 0.14) / 0.12), b = sm((x - 0.30) / 0.12), c = sm((x - 0.44) / 0.1);
            var f = child(frame([p[0] + Math.sin(t * 0.7) * 3, p[1] + Math.sin(t * 1.1) * 1.2, p[2]], t * 0.4 + seed, 1), [0, 0, 0], 0.4, 0, 0);
            var w = 5.0 * (1 - c * 0.45), d = 7.0 * (1 - c * 0.3);
            for (k = -1; k <= 1; k += 2) {
              var h = child(f, [0, 0, 0], 0, 0, k * a * 1.45);
              var q = child(h, [0, 0, 0], -k * b * 0.0, 0, 0);
              pen.part(q, 'box', [k * w * 0.25, 0, -d * 0.25], [w * 0.5, 0.08, d * 0.5], col);
              pen.part(child(q, [0, 0, 0], b * 2.4, 0, 0), 'box', [k * w * 0.25, 0, d * 0.25], [w * 0.5, 0.08, d * 0.5], '#ffffff');
              if (a < 0.4) for (var r = 0; r < 4; r++) pen.part(q, 'box', [k * w * 0.25, 0.07, -d * 0.42 + r * 0.8], [w * 0.36, 0.03, 0.14], INK);
            }
          } else {
            var u = (x - 0.55) / 0.45, ang = u * 2.6 + seed, rr = 10 + u * u * 70;
            crane(pen, child(frame([p[0] + Math.sin(ang) * rr - Math.sin(seed) * 10, p[1] + u * 44, p[2] + Math.cos(ang) * rr - Math.cos(seed) * 10], ang + PI / 2, 1), [0, 0, 0], -0.25, 0, 0),
                  Math.sin(t * 8) * 0.7 + 0.1, col, 1.7 * Math.min(1, u * 8 + 0.5));
          }
        }
      };
    });

    /* The great clock in the south window.  It is always five to five; when it
       matters it sets off for the hour, and is put back. */
    Rigs.register('ministry_bigclock', function (spec) {
      var r = spec.r || 9, run = 0;
      return {
        radius: 40,
        update: function (dt, t, ctx) { run = approach(run, twistOn(ctx) ? 1 : 0, twistOn(ctx) ? 0.14 : 2.2, dt); },
        draw: function (pen, t, ctx) {
          var f = frame(spec.p, 0, 1), min = 55 + run * 4.9 + (twistOn(ctx) ? Math.sin(t * 20) * 0.12 : 0), sec = Math.floor(t * (1 + run * 3)), k;
          var tick = frac(t * (1 + run * 3)), s = (sec + (tick < 0.12 ? sm(tick / 0.12) : 1) - 1) / 60 * TAU;
          for (k = -1; k <= 0; k++) {
            var z = k * 1.6;                       // (one pair of hands outside, one in)
            pen.part(child(f, [0, 0, z], 0, 0, -(4 + min / 60) / 12 * TAU), 'box', [0, r * 0.26, 0], [1.1, r * 0.68, 0.3], INK);
            pen.part(child(f, [0, 0, z + 0.3], 0, 0, -min / 60 * TAU), 'box', [0, r * 0.4, 0], [0.8, r * 1.02, 0.3], run > 0.02 ? RED : INK);
            pen.part(child(f, [0, 0, z + 0.55], 0, 0, -s), 'box', [0, r * 0.32, 0], [0.3, r * 1.2, 0.2], RED);
          }
          pen.part(f, 'cyl', [0, 0, -0.3], [2.0, 2.6, 2.0], BRASS, { rx: PI / 2, m: 'metal' });
          if (run > 0.02) pen.part(f, 'cyl', [0, 0, -1.2], [23, 0.2, 23], '#ff5a4a', { rx: PI / 2, m: 'neon', a: 0.22 + 0.16 * Math.sin(t * 9) });
          var strike = Math.floor(t);
          if (run > 0.02 && this.s !== strike) { this.s = strike; if (ctx && ctx.sound) ctx.sound('ss_ministry_tock', spec.p, 0.9); }
        }
      };
    });

    /* The alarms: red lamps in every department, that nobody had noticed until
       now. */
    Rigs.register('ministry_alarms', function (spec) {
      var on = 0, at = -9;
      return {
        radius: 4000,
        update: function (dt, t, ctx) { on = approach(on, twistOn(ctx) ? 1 : 0, 4, dt); },
        draw: function (pen, t, ctx) {
          var list = spec.lamps || [];
          for (var k = 0; k < list.length; k++) {
            if (pen.away(list[k]) > 300) continue;
            var f = frame(list[k], t * 5.5 * on + k, 1);
            pen.part(f, 'box', [0, 0.3, 0], [1.8, 0.5, 1.8], INK_2);
            pen.part(f, 'box', [0, -0.5, 0], [1.3, 1.2, 1.3], on > 0.05 ? '#ff3a2a' : '#8a2a22', on > 0.05 ? { m: 'neon' } : null);
            if (on > 0.05) {
              for (var s = 0; s < 2; s++) pen.part(child(f, [0, -0.5, 0], 0.16, s * PI, 0), 'box', [0, 0, 7], [2.8, 1.4, 13], '#ff4a3a', { m: 'neon', a: 0.13 * on });
            }
          }
          if (on > 0.4 && t - at > 1.6) { at = t; if (ctx && ctx.sound2d) ctx.sound2d('ss_ministry_alarm', 0.35); }
        }
      };
    });
  }

  // =============================================================== sounds
  if (GA && GA.register) {
    var reg = GA.register;
    reg('ss_ministry_clack', function (vol) {
      this.noise({ filter: 'bandpass', freq: 2300, dur: 0.035, gain: 0.3 * vol });
      this.tone({ type: 'square', freq: 210, freqEnd: 130, dur: 0.04, gain: 0.05 * vol });
    });
    reg('ss_ministry_bell', function (vol) {
      this.tone({ type: 'triangle', freq: 2093, dur: 0.9, gain: 0.15 * vol });
      this.tone({ type: 'sine', freq: 4186, dur: 0.5, gain: 0.06 * vol });
    });
    reg('ss_ministry_zip', function (vol) {
      this.noise({ filter: 'bandpass', freq: 700, freqEnd: 2600, dur: 0.4, gain: 0.26 * vol });
      this.tone({ type: 'sawtooth', freq: 90, freqEnd: 260, dur: 0.35, gain: 0.05 * vol });
    });
    reg('ss_ministry_window', function (vol) {
      this.noise({ filter: 'lowpass', freq: 900, dur: 0.09, gain: 0.34 * vol });
      this.later(60, function () { this.noise({ filter: 'highpass', freq: 3000, dur: 0.12, gain: 0.1 * vol }); });
    });
    reg('ss_ministry_ding', function (vol) { this.tone({ type: 'sine', freq: 988, dur: 0.6, gain: 0.13 * vol }); this.later(180, function () { this.tone({ type: 'sine', freq: 784, dur: 0.8, gain: 0.12 * vol }); }); });
    reg('ss_ministry_flap', function (vol) { this.noise({ filter: 'bandpass', freq: 1100, freqEnd: 2400, dur: 0.22, gain: 0.24 * vol }); this.later(140, function () { this.noise({ filter: 'bandpass', freq: 1700, freqEnd: 900, dur: 0.3, gain: 0.16 * vol }); }); });
    reg('ss_ministry_clink', function (vol) {
      this.tone({ type: 'triangle', freq: 1720, freqEnd: 1690, dur: 0.14, gain: 0.16 * vol });
      this.tone({ type: 'sine', freq: 2900, dur: 0.08, gain: 0.07 * vol });
    });
    reg('ss_ministry_shred', function (vol) {
      this.noise({ filter: 'bandpass', freq: 1400, freqEnd: 500, dur: 0.8, gain: 0.36 * vol });
      this.tone({ type: 'sawtooth', freq: 110, freqEnd: 70, dur: 0.8, gain: 0.08 * vol });
    });
    reg('ss_ministry_thump', function (vol) { this.noise({ filter: 'lowpass', freq: 380, dur: 0.2, gain: 0.36 * vol }); });
    reg('ss_ministry_stamp', function (vol) {
      this.tone({ type: 'sine', freq: 120, freqEnd: 38, dur: 0.24, gain: 0.42 * vol });
      this.noise({ filter: 'lowpass', freq: 700, dur: 0.09, gain: 0.34 * vol });
      this.later(90, function () { this.noise({ filter: 'bandpass', freq: 1500, dur: 0.05, gain: 0.1 * vol }); });
    });
    reg('ss_ministry_press', function (vol) {
      this.noise({ filter: 'bandpass', freq: 420, freqEnd: 900, dur: 0.42, gain: 0.2 * vol });
      this.later(380, function () { this.tone({ type: 'sine', freq: 90, freqEnd: 60, dur: 0.16, gain: 0.24 * vol }); });
    });
    reg('ss_ministry_thup', function (vol) {
      this.tone({ type: 'sine', freq: 90, freqEnd: 420, dur: 0.16, gain: 0.3 * vol });
      this.noise({ filter: 'bandpass', freq: 500, freqEnd: 1700, dur: 1.3, gain: 0.18 * vol });
    });
    reg('ss_ministry_rumble', function (vol) { this.noise({ filter: 'lowpass', freq: 150, freqEnd: 110, dur: 1.1, gain: 0.26 * vol }); });
    reg('ss_ministry_thousand', function (vol) {
      // two hundred stamps, not quite all at once
      for (var i = 0; i < 6; i++) this.later(i * 14, function () { this.noise({ filter: 'lowpass', freq: 520, dur: 0.05, gain: 0.12 * vol }); });
    });
    reg('ss_ministry_ring', function (vol) {
      for (var i = 0; i < 10; i++) this.later((i < 5 ? 0 : 260) + i * 55, function () { this.tone({ type: 'square', freq: 1320, dur: 0.03, gain: 0.05 * vol }); this.tone({ type: 'square', freq: 1056, dur: 0.03, gain: 0.05 * vol }); });
    });
    reg('ss_ministry_sign', function (vol) {
      for (var i = 0; i < 5; i++) this.later(i * 230, function () { this.noise({ filter: 'highpass', freq: 2400, freqEnd: 4200, dur: 0.2, gain: 0.11 * vol }); });
    });
    reg('ss_ministry_tock', function (vol) { this.tone({ type: 'triangle', freq: 520, freqEnd: 430, dur: 0.07, gain: 0.16 * vol }); this.tone({ type: 'sine', freq: 130, dur: 0.12, gain: 0.16 * vol }); });
    reg('ss_ministry_alarm', function (vol) { this.tone({ type: 'square', freq: 660, freqEnd: 520, dur: 0.5, gain: 0.05 * vol }); });
    reg('ss_twist_deadline', function (vol) {
      // the hour, very nearly
      [0, 420, 840].forEach(function (ms, i) {
        this.later(ms, function () { this.tone({ type: 'triangle', freq: [659, 587, 523][i], dur: 0.7, gain: 0.16 * vol }); this.tone({ type: 'sine', freq: [330, 294, 262][i], dur: 0.9, gain: 0.12 * vol }); });
      }, this);
      this.later(1300, function () { for (var i = 0; i < 9; i++) this.later(i * 90, function () { this.noise({ filter: 'bandpass', freq: 2000, dur: 0.04, gain: 0.16 * vol }); }); });
    });
  }

  // ==== arrival and picture ====
  var Intro = global.AreaIntro;
  if (Intro) {
    Intro.register('ss_ministry', {
      name: 'The Ministry of Paperwork',
      tagline: 'In at Reception, up the filing, through the regulations -- and sign for it before five.',
      accent: RED,
      cues: [[0.5, 'ss_ministry_thup', 0.6], [1.7, 'ss_ministry_stamp', 0.9]],
      shakes: [[1.7, 6, 0.4]],
      tagY: 640, tagAt: 3.2,
      setup: function () { return {}; },
      draw: function (ctx, t) {
        var K = Intro.kit, sky = ctx.createLinearGradient(0, 0, 0, K.VH);
        sky.addColorStop(0, '#2f8ee6'); sky.addColorStop(1, '#d4eefc');
        ctx.fillStyle = sky; ctx.fillRect(0, 0, K.VW, K.VH);
        for (var f = 0; f < 6; f++) { ctx.fillStyle = f % 2 ? CREAM : MINT; ctx.fillRect(1020 + f * 10, 780 - f * 110, 420 - f * 20, 104); }
        ctx.fillStyle = '#ffffff'; ctx.fillRect(0, 830, K.VW, 70);
      },
      title: function (ctx, t, d, run) {
        var S = global.SkySprintScenes || {};
        ctx.save();
        ctx.globalAlpha = run.alpha * Math.min(1, Math.max(0, (t - 1.4) * 4));
        ctx.translate(560, 260); ctx.rotate(-0.06);
        ctx.strokeStyle = RED; ctx.lineWidth = 14; ctx.strokeRect(-500, -110, 1000, 220);
        if (S.titleText) S.titleText(ctx, (run.info.name || 'The Ministry of Paperwork').toUpperCase(), 0, 0, 900, 90, RED, PAPER, 8);
        ctx.restore();
      }
    });
  }
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    Thumbs.registerWorld('ss_ministry', {
      sky: { top: '#2f8ee6', horizon: '#d4eefc', sun: [-0.42, 0.62, 0.52], clouds: 0.7, tint: '#fff6e2' },
      camera: [[30, 20, 40], [0, 9, 0], 50],
      build: function (parts, k) {
        k.box([0, -0.6, 0], [30, 1.2, 14], CREAM, { st: 1 });
        k.box([4, 9, -10], [18, 20, 8], MINT);
        for (var i = 0; i < 3; i++) k.box([-9 + i * 7, 3 + i * 4, -4], [6, 2, 6], RED, { st: 1 });
        k.player(-6, 2, 0.6, { y: 0, anim: 'run', time: 0.3 });
      }
    });
  }
})(window);
