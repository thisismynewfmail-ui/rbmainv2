/* Doctor Morrow's Volcano (app/game/maps/events/whodunit/lair.py): its
   painted surfaces, its moving parts, its twist's client half. */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2;
  var WHITE = '#f6f2ea', TEAL = '#12a39c', TEAL_DARK = '#0b6e70', ORANGE = '#f57c1f', CORAL = '#ff5a3c',
      YELLOW = '#ffc52e', STEEL = '#c3ccd4', DARK = '#23252c', PINK = '#ff8fb0', WALNUT = '#8c5a34';

  // ============================================================ painters
  var T = global.Textures;
  if (T && T.registerPainter) {
    var paint = T.registerPainter;
    // (the same speckle every time: a little generator of its own)
    var dice = function (seed) {
      var s = seed;
      return function () { s = (s * 16807) % 2147483647; return s / 2147483647; };
    };
    var fill = function (ctx, c) { ctx.fillStyle = c; ctx.fillRect(0, 0, 128, 128); };
    var disc = function (ctx, x, y, r, c) { ctx.fillStyle = c; ctx.beginPath(); ctx.arc(x, y, r, 0, TAU); ctx.fill(); };
    var ring = function (ctx, x, y, r, w, c) {
      ctx.strokeStyle = c; ctx.lineWidth = w; ctx.beginPath(); ctx.arc(x, y, r, 0, TAU); ctx.stroke();
    };
    var word = function (ctx, text, x, y, size, c, font) {
      ctx.fillStyle = c; ctx.font = 'bold ' + size + 'px ' + (font || 'Verdana, sans-serif');
      ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(text, x, y);
    };
    var poly = function (ctx, pts, c) {
      ctx.fillStyle = c; ctx.beginPath(); ctx.moveTo(pts[0], pts[1]);
      for (var i = 2; i < pts.length; i += 2) ctx.lineTo(pts[i], pts[i + 1]);
      ctx.closePath(); ctx.fill();
    };

    // ---- floors
    paint('lair_terrazzo', function (ctx) {
      fill(ctx, '#f3ece0');
      var r = dice(66), cols = ['#12a39c', '#f57c1f', '#3b4350', '#ff8f6a', '#b9b2a6', '#ffc52e', '#7fb8b4'];
      for (var i = 0; i < 95; i++) {
        var x = r() * 128, y = r() * 128, s = 2 + r() * 5, a = r() * 6;
        ctx.save(); ctx.translate(x, y); ctx.rotate(a);
        poly(ctx, [-s, -s * 0.4, s * 0.3, -s * 0.8, s, s * 0.2, -s * 0.2, s * 0.7], cols[(r() * cols.length) | 0]);
        ctx.restore();
      }
      ctx.strokeStyle = '#c8a24a'; ctx.lineWidth = 2; ctx.strokeRect(0, 0, 128, 128);
    });
    paint('lair_plate', function (ctx) {
      fill(ctx, '#96a2ad');
      for (var i = 0; i < 8; i++) for (var j = 0; j < 8; j++) {
        ctx.save(); ctx.translate(8 + i * 16, 8 + j * 16); ctx.rotate((i + j) % 2 ? 0.78 : -0.78);
        ctx.fillStyle = '#6f7a86'; ctx.fillRect(-6, -1, 12, 4);
        ctx.fillStyle = '#bcc6cf'; ctx.fillRect(-6, -2, 12, 3);
        ctx.restore();
      }
      ctx.strokeStyle = '#5b6570'; ctx.lineWidth = 2; ctx.strokeRect(0, 0, 128, 128);
    });
    paint('lair_hex', function (ctx) {
      fill(ctx, '#12a39c');
      var r = 14.22, h = 128 / 10;
      for (var j = -1; j <= 10; j++) for (var i = -1; i <= 3; i++) {
        var x = i * r * 3 + (j % 2 ? r * 1.5 : 0), y = j * h;
        var k0 = ((j + 10) % 10) * 5 + ((i + 3) % 3) * 7;
        ctx.fillStyle = k0 % 6 === 0 ? '#8fe3da' : (k0 % 5 === 0 ? '#cfeee9' : '#f2faf8');
        ctx.beginPath();
        for (var k = 0; k < 6; k++) ctx.lineTo(x + Math.cos(k * TAU / 6) * (r - 1.2), y + Math.sin(k * TAU / 6) * (r - 1.2));
        ctx.closePath(); ctx.fill();
      }
    });
    var checks = function (a, b) {
      return function (ctx) {
        for (var i = 0; i < 4; i++) for (var j = 0; j < 4; j++) {
          ctx.fillStyle = (i + j) % 2 ? a : b; ctx.fillRect(i * 32, j * 32, 32, 32);
          ctx.fillStyle = 'rgba(255,255,255,0.12)'; ctx.fillRect(i * 32, j * 32, 32, 2); ctx.fillRect(i * 32, j * 32, 2, 32);
        }
      };
    };
    paint('lair_checko', checks('#f57c1f', '#fbeed6'));
    paint('lair_checkb', checks('#2b2e38', '#f3eee4'));
    paint('lair_check', function (ctx) {
      for (var i = 0; i < 16; i++) for (var j = 0; j < 2; j++) {
        ctx.fillStyle = (i + j) % 2 ? DARK : WHITE; ctx.fillRect(i * 8, j * 64, 8, 64);
      }
    });
    paint('lair_shag', function (ctx) {
      fill(ctx, '#f4eee2');
      var r = dice(7), cols = ['#ffffff', '#e6dcc9', '#fbf6ec', '#d9ccb4'];
      for (var i = 0; i < 520; i++) {
        var x = r() * 128, y = r() * 128, a = r() * TAU;
        ctx.strokeStyle = cols[(r() * 4) | 0]; ctx.lineWidth = 1.6; ctx.beginPath(); ctx.moveTo(x, y);
        ctx.lineTo(x + Math.cos(a) * 6, y + Math.sin(a) * 6); ctx.stroke();
      }
    });
    paint('lair_grid', function (ctx) {
      fill(ctx, '#2c3340');
      ctx.strokeStyle = 'rgba(18,163,156,0.85)'; ctx.lineWidth = 2;
      for (var i = 0; i <= 4; i++) {
        ctx.beginPath(); ctx.moveTo(i * 32, 0); ctx.lineTo(i * 32, 128); ctx.stroke();
        ctx.beginPath(); ctx.moveTo(0, i * 32); ctx.lineTo(128, i * 32); ctx.stroke();
      }
      for (var k = 0; k < 25; k++) disc(ctx, (k % 5) * 32, ((k / 5) | 0) * 32, 3.4, '#ffb14a');
    });
    paint('lair_dots', function (ctx) {
      fill(ctx, '#3a2246');
      [[32, 32, '#ff5fa2'], [96, 32, '#ff9a3c'], [32, 96, '#ffc52e'], [96, 96, '#8a5ad8']].forEach(function (p) {
        disc(ctx, p[0], p[1], 27, p[2]); disc(ctx, p[0], p[1], 19, '#3a2246'); disc(ctx, p[0], p[1], 11, p[2]);
      });
    });
    paint('lair_parquet', function (ctx) {
      var cols = ['#c98a54', '#b87843', '#d79a62', '#a96b3a'];
      fill(ctx, '#a96b3a');
      for (var j = -1; j < 9; j++) for (var i = -1; i < 5; i++) {
        var x = i * 32 + (j % 2) * 16, y = j * 16;
        ctx.fillStyle = cols[(i * 3 + j + 8) % 4];
        poly(ctx, [x, y, x + 16, y + 16, x + 16, y + 30, x, y + 14], cols[(i * 3 + j + 8) % 4]);
        poly(ctx, [x + 32, y, x + 16, y + 16, x + 16, y + 30, x + 32, y + 14], cols[(i + j * 2 + 9) % 4]);
      }
      ctx.strokeStyle = 'rgba(70,35,15,0.35)'; ctx.lineWidth = 1;
      for (var q = 0; q <= 8; q++) { ctx.beginPath(); ctx.moveTo(q * 16, 0); ctx.lineTo(q * 16, 128); ctx.stroke(); }
    });
    paint('lair_plan', function (ctx) {
      fill(ctx, '#e8e6df');
      ctx.strokeStyle = 'rgba(47,111,196,0.35)'; ctx.lineWidth = 1;
      for (var i = 0; i <= 8; i++) {
        ctx.beginPath(); ctx.moveTo(i * 16, 0); ctx.lineTo(i * 16, 128); ctx.moveTo(0, i * 16); ctx.lineTo(128, i * 16); ctx.stroke();
      }
      ctx.strokeStyle = '#2f6fc4'; ctx.lineWidth = 3; ctx.strokeRect(1, 1, 126, 126);
      ring(ctx, 64, 64, 24, 2, '#2f6fc4');
      ctx.beginPath(); ctx.moveTo(64, 30); ctx.lineTo(64, 98); ctx.moveTo(30, 64); ctx.lineTo(98, 64); ctx.stroke();
    });
    paint('lair_aqua', function (ctx) {
      fill(ctx, '#e9fbf8');
      var r = dice(12), cols = ['#7fe4dc', '#bff0ea', '#45c9c4', '#dff8f5', '#ffffff', '#93dfe8'];
      for (var i = 0; i < 12; i++) for (var j = 0; j < 12; j++) {
        ctx.fillStyle = cols[(r() * cols.length) | 0]; ctx.fillRect(i * 10.67 + 1, j * 10.67 + 1, 9, 9);
      }
    });
    paint('lair_paws', function (ctx) {
      fill(ctx, '#fff0ee');
      [[34, 38, -0.3], [94, 94, 0.3], [100, 24, 0.1], [28, 104, 0.4]].forEach(function (p) {
        ctx.save(); ctx.translate(p[0], p[1]); ctx.rotate(p[2]);
        ctx.fillStyle = '#ff9db8';
        ctx.fillRect(-8, -2, 16, 13);
        [[-12, -11], [-4, -16], [5, -16], [13, -11]].forEach(function (q) { ctx.fillRect(q[0] - 3, q[1] - 3, 6, 8); });
        ctx.restore();
      });
    });
    paint('lair_deck', function (ctx) {
      var cols = ['#c08a58', '#b27c4b', '#cb9865', '#a87242'];
      for (var i = 0; i < 8; i++) {
        ctx.fillStyle = cols[i % 4]; ctx.fillRect(0, i * 16, 128, 16);
        ctx.fillStyle = 'rgba(60,30,12,0.55)'; ctx.fillRect(0, i * 16, 128, 1.6);
        ctx.fillRect(((i * 47) % 110) + 8, i * 16, 1.6, 16);
        disc(ctx, ((i * 47) % 110) + 4, i * 16 + 8, 1.2, '#5a3820'); disc(ctx, ((i * 47) % 110) + 14, i * 16 + 8, 1.2, '#5a3820');
      }
    });
    paint('lair_paving', function (ctx) {
      fill(ctx, '#b9a88c');
      var cols = ['#e8d6b4', '#d8b98e', '#f0c79a', '#cbb9a4', '#e6a77c', '#dccfb8'];
      [[2, 2, 40, 4, 34, 32, 4, 36], [46, 3, 88, 2, 84, 26, 66, 38, 40, 30], [92, 3, 126, 2, 126, 38, 88, 30],
       [3, 40, 34, 37, 42, 62, 26, 82, 2, 74], [38, 36, 66, 42, 72, 70, 48, 72, 46, 60], [70, 40, 86, 30, 126, 42, 122, 70, 76, 72],
       [2, 79, 25, 86, 30, 108, 2, 126], [30, 82, 47, 77, 76, 76, 70, 106, 35, 106], [80, 76, 124, 74, 126, 100, 92, 112, 75, 104],
       [6, 126, 32, 111, 68, 110, 64, 126], [68, 126, 73, 109, 91, 116, 126, 104, 126, 126]].forEach(function (p, i) {
        poly(ctx, p, cols[i % cols.length]);
      });
    });
    paint('lair_sand', function (ctx) {
      fill(ctx, '#f2dcab');
      ctx.strokeStyle = 'rgba(200,160,100,0.55)'; ctx.lineWidth = 3;
      for (var j = 0; j < 9; j++) {
        ctx.beginPath();
        for (var x = 0; x <= 128; x += 8) ctx.lineTo(x, j * 15 + 5 + Math.sin(x * 0.098 + j * 1.7) * 3.4);
        ctx.stroke();
      }
      var r = dice(5);
      for (var i = 0; i < 40; i++) { ctx.fillStyle = r() < 0.5 ? '#fff6dc' : '#d8b478'; ctx.fillRect(r() * 126, r() * 126, 2, 2); }
    });
    // ---- the stripes along the ring, a colour to a floor
    var band = function (ground, a, b, c) {
      return function (ctx) {
        fill(ctx, ground);
        ctx.fillStyle = a; ctx.fillRect(0, 8, 128, 32);
        ctx.fillStyle = b; ctx.fillRect(0, 48, 128, 32);
        ctx.fillStyle = c; ctx.fillRect(0, 88, 128, 32);
      };
    };
    paint('lair_band1', band('#fbe3c0', '#f57c1f', '#ffc52e', '#c4551a'));
    paint('lair_band2', band('#dff3ee', '#12a39c', '#7fe4dc', '#0b6e70'));
    paint('lair_band3', band('#ffe0d2', '#ff5a3c', '#ff8fb0', '#8e2f4f'));
    // ---- a trapdoor: two leaves, and somebody finding out
    paint('lair_hatch', function (ctx) {
      fill(ctx, '#ffc52e');
      ctx.save(); ctx.beginPath(); ctx.rect(0, 0, 128, 128); ctx.clip();
      ctx.fillStyle = DARK;
      for (var i = -9; i < 18; i++) poly(ctx, [i * 16, 128, i * 16 + 8, 128, i * 16 + 72, 0, i * 16 + 64, 0].map(function (v) { return v; }), DARK);
      ctx.restore();
      ctx.fillStyle = '#e8edf1'; ctx.fillRect(15, 15, 98, 98);
      ctx.fillStyle = '#c3ccd4'; ctx.fillRect(15, 15, 98, 5); ctx.fillRect(15, 15, 5, 98);
      ctx.fillStyle = '#3b4350'; ctx.fillRect(62.6, 15, 2.8, 98);
      // the figure, arms up, and the way they are going
      ctx.fillStyle = CORAL;
      disc(ctx, 40, 44, 7, CORAL); ctx.fillRect(35, 52, 10, 20);
      poly(ctx, [35, 54, 24, 36, 28, 33, 40, 52], CORAL); poly(ctx, [45, 54, 56, 36, 52, 33, 40, 52], CORAL);
      poly(ctx, [35, 70, 28, 88, 34, 90, 41, 72], CORAL); poly(ctx, [45, 70, 52, 88, 46, 90, 39, 72], CORAL);
      poly(ctx, [80, 34, 98, 34, 98, 66, 107, 66, 89, 92, 71, 66, 80, 66], CORAL);
      [[21, 21], [107, 21], [21, 107], [107, 107]].forEach(function (p) { disc(ctx, p[0], p[1], 2.6, '#6f7a86'); });
    });

    // ---- instruments
    paint('lair_buttons', function (ctx) {
      fill(ctx, '#2a2f3a');
      var r = dice(31), cols = ['#ff5a3c', '#ffc52e', '#7fe4dc', '#f6f2ea', '#7be04a', '#f57c1f'];
      for (var j = 0; j < 4; j++) for (var i = 0; i < 9; i++) {
        var c = cols[(r() * cols.length) | 0], x = 9 + i * 13.6, y = 16 + j * 31;
        if ((i + j * 2) % 5 === 0) { ctx.fillStyle = '#0e1318'; ctx.fillRect(x - 5, y - 10, 10, 20); ctx.fillStyle = c; ctx.fillRect(x - 3, y - 8 + r() * 10, 6, 6); }
        else if (j % 2) { ctx.fillStyle = c; ctx.fillRect(x - 4, y - 6, 8, 12); }
        else { disc(ctx, x, y, 4.6, c); disc(ctx, x - 1, y - 1.4, 1.6, 'rgba(255,255,255,0.7)'); }
      }
    });
    var scope = function (draw) {
      return function (ctx) {
        fill(ctx, '#0b2a30'); ctx.strokeStyle = 'rgba(127,228,220,0.35)'; ctx.lineWidth = 1;
        for (var i = 1; i < 6; i++) { ctx.beginPath(); ctx.moveTo(i * 21, 0); ctx.lineTo(i * 21, 128); ctx.moveTo(0, i * 21); ctx.lineTo(128, i * 21); ctx.stroke(); }
        ctx.strokeStyle = '#7fffd8'; ctx.lineWidth = 5; ctx.lineJoin = 'round'; draw(ctx);
        ctx.strokeStyle = '#dfe6ea'; ctx.lineWidth = 8; ctx.strokeRect(0, 0, 128, 128);
      };
    };
    paint('lair_scope1', scope(function (ctx) {
      ctx.beginPath(); for (var x = 8; x <= 120; x += 4) ctx.lineTo(x, 64 + Math.sin(x * 0.14) * 30); ctx.stroke();
    }));
    paint('lair_scope2', scope(function (ctx) {
      ctx.beginPath(); ctx.moveTo(8, 74); [[36, 74], [44, 40], [54, 104], [64, 24], [74, 88], [82, 74], [120, 74]].forEach(function (p) { ctx.lineTo(p[0], p[1]); }); ctx.stroke();
    }));
    var tape = function (flip) {
      return function (ctx) {
        fill(ctx, '#2a323d');
        ctx.fillStyle = '#e8edf1'; ctx.fillRect(8, 6, 112, 62);
        [[38, 34], [90, 34]].forEach(function (p, i) {
          disc(ctx, p[0], p[1], 21, '#3b4350'); disc(ctx, p[0], p[1], 17, flip ? '#f57c1f' : '#12a39c'); disc(ctx, p[0], p[1], 7, '#e8edf1');
          for (var k = 0; k < 3; k++) { var a = k * TAU / 3 + i + (flip ? 0.6 : 0); disc(ctx, p[0] + Math.cos(a) * 11.5, p[1] + Math.sin(a) * 11.5, 3, '#2a323d'); }
        });
        ctx.fillStyle = '#6a4a32'; ctx.fillRect(38, 53, 52, 3);
        var cols = ['#ff5a3c', '#ffc52e', '#7be04a', '#7fe4dc'];
        for (var j = 0; j < 4; j++) for (var i = 0; i < 9; i++) {
          ctx.fillStyle = (i * 3 + j * 5 + (flip ? 1 : 0)) % 4 ? '#454f5e' : cols[(i + j) % 4]; ctx.fillRect(12 + i * 12, 76 + j * 12, 8, 7);
        }
      };
    };
    paint('lair_tape', tape(false));
    // ---- the house crest: the cat, of course
    var cat = function (ctx, x, y, s, fur, line) {
      ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
      poly(ctx, [-26, -8, -24, -34, -6, -20, 6, -20, 24, -34, 26, -8, 24, 14, 12, 24, -12, 24, -24, 14], fur);
      poly(ctx, [-22, -14, -21, -27, -11, -19], PINK); poly(ctx, [22, -14, 21, -27, 11, -19], PINK);
      ctx.fillStyle = '#2fb7e8'; ctx.fillRect(-15, -5, 9, 8); ctx.fillRect(6, -5, 9, 8);
      ctx.fillStyle = '#16181d'; ctx.fillRect(-12, -5, 3, 8); ctx.fillRect(9, -5, 3, 8);
      poly(ctx, [-4, 7, 4, 7, 0, 12], PINK);
      ctx.strokeStyle = line; ctx.lineWidth = 1.6;
      [[-8, 10, -30, 5], [-8, 13, -30, 14], [8, 10, 30, 5], [8, 13, 30, 14]].forEach(function (l) { ctx.beginPath(); ctx.moveTo(l[0], l[1]); ctx.lineTo(l[2], l[3]); ctx.stroke(); });
      ctx.beginPath(); ctx.moveTo(0, 12); ctx.lineTo(-5, 17); ctx.moveTo(0, 12); ctx.lineTo(5, 17); ctx.stroke();
      ctx.restore();
    };
    paint('lair_crest', function (ctx) {
      disc(ctx, 64, 64, 62, TEAL_DARK); disc(ctx, 64, 64, 57, ORANGE); disc(ctx, 64, 64, 50, TEAL);
      cat(ctx, 64, 62, 1.25, '#fbf7ee', '#3b4350');
      word(ctx, 'MORROW', 64, 106, 13, WHITE);
    });
    paint('lair_formula', function (ctx) {
      fill(ctx, '#1f5a4c'); ctx.strokeStyle = '#8c5a34'; ctx.lineWidth = 6; ctx.strokeRect(0, 0, 128, 128);
      ctx.textAlign = 'left'; ctx.fillStyle = '#e9f7ee'; ctx.font = 'italic bold 17px Georgia, serif';
      ctx.fillText('E = m(eow)\u00b2', 12, 30); ctx.font = 'bold 13px Georgia, serif';
      ctx.fillText('cake \u00f7 40 guests', 12, 54); ctx.fillText('= 9\u00b0 a slice', 12, 72);
      ctx.fillStyle = '#ffd27a'; ctx.fillText('(cat: 90\u00b0)', 12, 92);
      ctx.strokeStyle = '#e9f7ee'; ctx.lineWidth = 2; ctx.beginPath(); ctx.arc(98, 88, 22, 0, TAU); ctx.moveTo(98, 88); ctx.lineTo(98, 66); ctx.moveTo(98, 88); ctx.lineTo(120, 88); ctx.stroke();
    });
    var locker = function (n) {
      return function (ctx) {
        for (var k = 0; k < 2; k++) {
          var x = k * 64;
          ctx.fillStyle = n === 1 ? '#f98f3a' : '#22b3ab'; ctx.fillRect(x + 2, 1, 60, 126);
          ctx.fillStyle = 'rgba(0,0,0,0.28)'; for (var j = 0; j < 4; j++) { ctx.fillRect(x + 14, 9 + j * 5, 36, 2.4); ctx.fillRect(x + 14, 102 + j * 5, 36, 2.4); }
          disc(ctx, x + 32, 46, 11, WHITE); word(ctx, String(n === 1 ? 7 + k * 34 : 39 + k * 2), x + 32, 47, 11, '#23252c');
          ctx.fillStyle = '#dfe6ea'; ctx.fillRect(x + 50, 58, 5, 14);
        }
      };
    };
    paint('lair_locker1', locker(1)); paint('lair_locker2', locker(2));
    paint('lair_mirror', function (ctx) {
      var g = ctx.createLinearGradient(0, 0, 128, 128);
      g.addColorStop(0, '#dff6fa'); g.addColorStop(0.5, '#a9dde6'); g.addColorStop(1, '#e9fbff'); ctx.fillStyle = g; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = 'rgba(255,255,255,0.7)'; poly(ctx, [14, 128, 44, 0, 58, 0, 28, 128], 'rgba(255,255,255,0.6)'); poly(ctx, [70, 128, 100, 0, 106, 0, 76, 128], 'rgba(255,255,255,0.5)');
      ctx.fillStyle = '#5a3a24'; [[26, 60], [66, 92], [98, 48]].forEach(function (p) { ctx.save(); ctx.translate(p[0], p[1]); ctx.beginPath(); ctx.ellipse(-6, 0, 7, 3, 0.3, 0, TAU); ctx.ellipse(6, 0, 7, 3, -0.3, 0, TAU); ctx.fill(); ctx.restore(); });
    });
    // ---- the floors' numbers
    var numeral = function (n, a, b, c) {
      return function (ctx) {
        fill(ctx, WHITE);
        disc(ctx, 64, 64, 62, a); disc(ctx, 64, 64, 51, b); disc(ctx, 64, 64, 40, c);
        word(ctx, String(n), 64, 69, 74, WHITE, 'Arial Black, Verdana, sans-serif');
      };
    };
    paint('lair_num1', numeral(1, '#ffc52e', '#f57c1f', '#c4551a'));
    paint('lair_num2', numeral(2, '#7fe4dc', '#12a39c', '#0b6e70'));
    paint('lair_num3', numeral(3, '#ff8fb0', '#ff5a3c', '#8e2f4f'));
    var brolly = function (a, b) {
      return function (ctx) { for (var k = 0; k < 8; k++) { ctx.fillStyle = k % 2 ? a : b; ctx.fillRect(k * 16, 0, 16, 128); } };
    };
    paint('lair_brolly1', brolly('#f57c1f', '#f6f2ea')); paint('lair_brolly2', brolly('#12a39c', '#f6f2ea'));

    // ---- carpets
    paint('lair_circles', function (ctx) {
      fill(ctx, '#d8322e');
      [[0, 0], [128, 0], [0, 128], [128, 128], [64, 64]].forEach(function (p, i) {
        var o = i === 4;
        disc(ctx, p[0], p[1], 44, o ? '#ff8a3c' : '#8e2f4f'); disc(ctx, p[0], p[1], 34, '#d8322e');
        disc(ctx, p[0], p[1], 25, o ? '#ffc52e' : '#ff8a3c'); disc(ctx, p[0], p[1], 14, o ? '#8e2f4f' : '#ffc52e');
      });
    });
    paint('lair_rug', function (ctx) {
      fill(ctx, '#f57c1f');
      ctx.fillStyle = '#c4551a'; ctx.fillRect(0, 0, 128, 10); ctx.fillRect(0, 118, 128, 10); ctx.fillRect(0, 0, 10, 128); ctx.fillRect(118, 0, 10, 128);
      for (var i = 0; i < 4; i++) for (var j = 0; j < 4; j++) {
        var x = 26 + i * 25.4, y = 26 + j * 25.4;
        ctx.save(); ctx.translate(x, y); ctx.rotate(0.785); ctx.fillStyle = (i + j) % 2 ? '#ffc52e' : '#ff5a3c'; ctx.fillRect(-7, -7, 14, 14);
        ctx.fillStyle = '#8e2f4f'; ctx.fillRect(-3, -3, 6, 6); ctx.restore();
      }
    });
    // ---- pictures
    paint('lair_circle', function (ctx) {
      fill(ctx, '#f6f2ea');
      [[34, 38, 30, '#f57c1f'], [90, 34, 22, '#12a39c'], [88, 88, 34, '#ff5a3c'], [32, 96, 24, '#ffc52e']].forEach(function (p) {
        disc(ctx, p[0], p[1], p[2], p[3]); disc(ctx, p[0], p[1], p[2] * 0.66, '#f6f2ea'); disc(ctx, p[0], p[1], p[2] * 0.4, p[3]);
      });
    });
    paint('lair_catframe', function (ctx) {
      var g = ctx.createLinearGradient(0, 0, 0, 128); g.addColorStop(0, '#0b6e70'); g.addColorStop(1, '#12a39c');
      ctx.fillStyle = g; ctx.fillRect(0, 0, 128, 128);
      poly(ctx, [22, 128, 30, 84, 98, 84, 106, 128], '#fbf7ee');
      cat(ctx, 64, 60, 1.5, '#fbf7ee', '#5a6470');
      ctx.fillStyle = '#ffc52e'; ctx.fillRect(40, 96, 48, 7); disc(ctx, 64, 104, 6, '#ffc52e');
    });
    paint('lair_doctor', function (ctx) {
      fill(ctx, '#3a2246'); disc(ctx, 64, 60, 52, '#8e2f4f');
      // no face at all: a bald head, a collar, two places for the eyes
      poly(ctx, [18, 128, 34, 94, 94, 94, 110, 128], '#23252c'); ctx.fillStyle = '#23252c'; ctx.fillRect(44, 78, 40, 22);
      ctx.fillStyle = '#e2b996'; ctx.beginPath(); ctx.ellipse(64, 48, 25, 33, 0, 0, TAU); ctx.fill();
      ctx.fillStyle = '#c99c7a'; ctx.fillRect(60, 48, 8, 13); ctx.fillRect(50, 70, 28, 3);
      ctx.fillStyle = '#2a1a20'; ctx.fillRect(44, 39, 14, 9); ctx.fillRect(70, 39, 14, 9);
      ring(ctx, 77, 44, 11, 2.6, '#ffc52e'); ctx.strokeStyle = '#ffc52e'; ctx.lineWidth = 1.6; ctx.beginPath(); ctx.moveTo(86, 50); ctx.lineTo(92, 96); ctx.stroke();
      cat(ctx, 98, 106, 0.52, '#fbf7ee', '#5a6470');
      ctx.strokeStyle = '#ffc52e'; ctx.lineWidth = 5; ctx.strokeRect(2, 2, 124, 124);
    });
    paint('lair_sunburst', function (ctx) {
      fill(ctx, '#f3e2c0');
      for (var k = 0; k < 24; k++) {
        var a = k * TAU / 24, w = 0.075, r = k % 2 ? 62 : 48;
        poly(ctx, [64 + Math.cos(a - w) * 16, 64 + Math.sin(a - w) * 16, 64 + Math.cos(a) * r, 64 + Math.sin(a) * r, 64 + Math.cos(a + w) * 16, 64 + Math.sin(a + w) * 16],
             ['#f57c1f', '#c4551a', '#ffc52e', '#8c5a34'][k % 4]);
      }
      disc(ctx, 64, 64, 18, '#8c5a34'); disc(ctx, 64, 64, 12, '#ffc52e');
    });
    paint('lair_swimmers', function (ctx) {
      fill(ctx, '#7fe4dc');
      for (var j = 0; j < 7; j++) { ctx.strokeStyle = j % 2 ? '#dffcfa' : '#45c9c4'; ctx.lineWidth = 4; ctx.beginPath(); for (var x = 0; x <= 128; x += 6) ctx.lineTo(x, 12 + j * 18 + Math.sin(x * 0.16 + j) * 4); ctx.stroke(); }
      [[28, 44, '#f57c1f'], [66, 66, '#ff5a3c'], [104, 40, '#ffc52e'], [44, 98, '#8e2f4f']].forEach(function (p) {
        disc(ctx, p[0], p[1], 7, '#e2b996'); ctx.fillStyle = p[2]; ctx.fillRect(p[0] - 8, p[1] - 9, 16, 5); ctx.fillStyle = '#e2b996'; ctx.fillRect(p[0] + 6, p[1] + 2, 20, 5); ctx.fillRect(p[0] - 22, p[1] - 3, 16, 5);
      });
      poly(ctx, [84, 104, 96, 84, 104, 104], '#6f7a86');
    });
    paint('lair_tashes', function (ctx) {
      fill(ctx, '#f6f2ea');
      var cols = ['#23252c', '#8c5a34', '#c4551a', '#5a6470', '#23252c', '#8e2f4f'];
      for (var k = 0; k < 6; k++) {
        var x = 23 + (k % 3) * 41, y = 34 + ((k / 3) | 0) * 60;
        ctx.strokeStyle = '#ffc52e'; ctx.lineWidth = 3; ctx.strokeRect(x - 18, y - 24, 36, 48);
        ctx.fillStyle = cols[k]; ctx.beginPath();
        if (k === 0) { ctx.ellipse(x - 7, y, 8, 4, 0.3, 0, TAU); ctx.ellipse(x + 7, y, 8, 4, -0.3, 0, TAU); }
        else if (k === 1) { ctx.moveTo(x, y - 4); ctx.quadraticCurveTo(x - 12, y + 6, x - 15, y - 8); ctx.quadraticCurveTo(x - 10, y, x, y + 3); ctx.quadraticCurveTo(x + 10, y, x + 15, y - 8); ctx.quadraticCurveTo(x + 12, y + 6, x, y - 4); }
        else if (k === 2) { ctx.rect(x - 14, y - 3, 28, 5); ctx.rect(x - 14, y - 3, 5, 18); ctx.rect(x + 9, y - 3, 5, 18); }
        else if (k === 3) { ctx.rect(x - 4, y - 4, 8, 7); }
        else if (k === 4) { ctx.rect(x - 13, y - 1, 26, 2.4); }
        else { ctx.ellipse(x, y, 14, 9, 0, 0, Math.PI, true); ctx.ellipse(x - 12, y + 3, 5, 9, 0, 0, TAU); ctx.ellipse(x + 12, y + 3, 5, 9, 0, 0, TAU); }
        ctx.fill();
      }
    });
    paint('lair_mice', function (ctx) {
      fill(ctx, '#ffe3ea');
      [[30, 40, 1], [84, 34, -1], [58, 88, 1]].forEach(function (p) {
        ctx.save(); ctx.translate(p[0], p[1]); ctx.scale(p[2], 1);
        ctx.fillStyle = '#8a929c'; ctx.beginPath(); ctx.ellipse(0, 0, 20, 12, 0, 0, TAU); ctx.fill(); disc(ctx, 14, -9, 7, '#8a929c'); disc(ctx, 14, -9, 4, PINK);
        disc(ctx, 14, -1, 2, '#16181d'); disc(ctx, 21, 2, 2.4, PINK); ctx.strokeStyle = PINK; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(-19, 2); ctx.quadraticCurveTo(-34, 6, -30, -12); ctx.stroke(); ctx.restore();
      });
      word(ctx, 'WANTED', 64, 117, 15, '#c2486e');
    });
    // ---- plans: blue, like all the best ones
    var plan = function (title, draw) {
      return function (ctx) {
        fill(ctx, '#1f4fa0'); ctx.strokeStyle = 'rgba(255,255,255,0.16)'; ctx.lineWidth = 1;
        for (var i = 1; i < 10; i++) { ctx.beginPath(); ctx.moveTo(i * 13, 0); ctx.lineTo(i * 13, 128); ctx.moveTo(0, i * 13); ctx.lineTo(128, i * 13); ctx.stroke(); }
        ctx.strokeStyle = '#f2f8ff'; ctx.lineWidth = 2.4; ctx.lineJoin = 'round'; draw(ctx);
        ctx.fillStyle = '#f2f8ff'; ctx.fillRect(0, 106, 128, 22); word(ctx, title, 64, 117.5, 11, '#1f4fa0');
      };
    };
    var line = function (ctx, pts, close) { ctx.beginPath(); ctx.moveTo(pts[0], pts[1]); for (var i = 2; i < pts.length; i += 2) ctx.lineTo(pts[i], pts[i + 1]); if (close) ctx.closePath(); ctx.stroke(); };
    paint('lair_plan1', plan('2: THE OPERA (FLIES)', function (ctx) {
      line(ctx, [18, 76, 18, 44, 40, 44, 40, 30, 88, 30, 88, 44, 110, 44, 110, 76], true); ctx.beginPath(); ctx.arc(64, 30, 18, Math.PI, 0); ctx.stroke();
      for (var k = 0; k < 6; k++) line(ctx, [30 + k * 14, 76, 30 + k * 14, 54]);
      [30, 64, 98].forEach(function (x) { line(ctx, [x - 7, 76, x - 10, 86, x + 10, 86, x + 7, 76]); line(ctx, [x - 5, 88, x, 102, x + 5, 88]); });
    }));
    paint('lair_plan2', plan('3: THE AURORA (WALKS)', function (ctx) {
      line(ctx, [10, 46, 118, 46, 104, 66, 22, 66], true); line(ctx, [30, 46, 30, 36, 94, 36, 94, 46]);
      [42, 60, 78].forEach(function (x) { line(ctx, [x, 36, x + 2, 18, x + 12, 18, x + 12, 36]); });
      [34, 56, 78, 98].forEach(function (x, i) { line(ctx, [x, 66, x - 6 + i * 3, 82, x + 2, 98, x + 12, 98]); });
    }));
    paint('lair_plan3', plan('4: THE MOON, BUT NEARER', function (ctx) {
      ctx.beginPath(); ctx.arc(82, 42, 28, 0, TAU); ctx.stroke(); [[74, 34, 6], [92, 48, 8], [80, 58, 4]].forEach(function (c) { ctx.beginPath(); ctx.arc(c[0], c[1], c[2], 0, TAU); ctx.stroke(); });
      line(ctx, [56, 54, 22, 88]); line(ctx, [60, 60, 26, 94]); ctx.beginPath(); ctx.arc(18, 98, 8, 0, TAU); ctx.stroke(); line(ctx, [40, 70, 30, 62]); line(ctx, [40, 70, 48, 80]);
    }));
    paint('lair_moonbase', function (ctx) {
      fill(ctx, '#101a34'); var r = dice(9);
      for (var i = 0; i < 40; i++) { ctx.fillStyle = '#e8f0ff'; ctx.fillRect(r() * 128, r() * 74, 1.6, 1.6); }
      disc(ctx, 98, 26, 15, '#4aa8d8'); poly(ctx, [90, 20, 100, 16, 104, 26, 94, 30], '#5cb85a');
      ctx.fillStyle = '#c9ccd2'; ctx.beginPath(); ctx.ellipse(64, 122, 96, 42, 0, 0, TAU); ctx.fill();
      [[26, 92, 15], [62, 86, 20], [98, 94, 12]].forEach(function (d) { ctx.fillStyle = WHITE; ctx.beginPath(); ctx.arc(d[0], d[1], d[2], Math.PI, 0); ctx.fill(); ctx.fillStyle = ORANGE; ctx.fillRect(d[0] - d[2], d[1] - 3, d[2] * 2, 3); ctx.fillStyle = '#ffe6ae'; ctx.fillRect(d[0] - 3, d[1] - d[2] * 0.6, 6, 5); });
      cat(ctx, 62, 72, 0.24, '#fbf7ee', '#5a6470');
    });
    // ---- machines
    paint('lair_gauge', function (ctx) {
      disc(ctx, 64, 64, 63, '#3b4350'); disc(ctx, 64, 64, 55, WHITE);
      ctx.lineWidth = 9; ctx.strokeStyle = '#5cb85a'; ctx.beginPath(); ctx.arc(64, 64, 43, 2.4, 4.2); ctx.stroke(); ctx.strokeStyle = '#ffc52e'; ctx.beginPath(); ctx.arc(64, 64, 43, 4.2, 5.5); ctx.stroke();
      ctx.strokeStyle = '#d8322e'; ctx.beginPath(); ctx.arc(64, 64, 43, 5.5, 7.0); ctx.stroke();
      word(ctx, 'LAVA', 64, 92, 14, '#23252c'); ctx.strokeStyle = '#23252c'; ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(64, 64); ctx.lineTo(96, 48); ctx.stroke(); disc(ctx, 64, 64, 7, '#23252c');
    });
    paint('lair_dial', function (ctx) {
      fill(ctx, WHITE); ctx.save(); ctx.translate(64, 84);
      ['SUN', 'RAIN', 'SNOW', 'FROGS'].forEach(function (t, i) {
        var a = -2.75 + i * 0.79; ctx.fillStyle = ['#ffc52e', '#2fb7e8', '#c3ccd4', '#5cb85a'][i]; ctx.beginPath(); ctx.moveTo(0, 0); ctx.arc(0, 0, 58, a - 0.38, a + 0.38); ctx.closePath(); ctx.fill();
        ctx.save(); ctx.rotate(a + Math.PI / 2); word(ctx, t, 0, -46, 11, '#23252c'); ctx.restore();
      });
      ctx.rotate(-0.38); ctx.fillStyle = '#d8322e'; ctx.fillRect(-2.6, -50, 5.2, 52); ctx.restore(); disc(ctx, 64, 84, 8, '#23252c'); word(ctx, 'WEATHER', 64, 112, 15, TEAL_DARK);
    });
    paint('lair_testcard', function (ctx) {
      ['#f6f2ea', '#ffc52e', '#7fe4dc', '#5cb85a', '#ff8fb0', '#ff5a3c', '#2f6fc4'].forEach(function (c, i) { ctx.fillStyle = c; ctx.fillRect(i * 18.3, 0, 18.4, 128); });
      disc(ctx, 64, 60, 36, '#23252c'); cat(ctx, 64, 60, 0.95, '#fbf7ee', '#5a6470'); ctx.fillStyle = '#23252c'; ctx.fillRect(0, 108, 128, 20); word(ctx, 'PLEASE STAND BY', 64, 118, 12, WHITE);
    });
    paint('lair_vending', function (ctx) {
      fill(ctx, '#f6f2ea'); ctx.fillStyle = '#23252c'; ctx.fillRect(8, 26, 84, 78); word(ctx, 'DISGUISES 10c', 64, 13, 14, '#d8322e');
      for (var j = 0; j < 3; j++) for (var i = 0; i < 4; i++) {
        var x = 19 + i * 21, y = 39 + j * 25; ctx.fillStyle = '#4a5260'; ctx.fillRect(x - 9, y - 10, 18, 21); ctx.fillStyle = ['#8c5a34', '#23252c', '#ffc52e', '#ff5a3c'][(i + j) % 4];
        if ((i + j) % 3 === 0) { ctx.beginPath(); ctx.ellipse(x - 4, y, 5, 2.6, 0.3, 0, TAU); ctx.ellipse(x + 4, y, 5, 2.6, -0.3, 0, TAU); ctx.fill(); }
        else if ((i + j) % 3 === 1) { ring(ctx, x - 4, y, 3.4, 2, '#dfe6ea'); ring(ctx, x + 4, y, 3.4, 2, '#dfe6ea'); } else { ctx.beginPath(); ctx.arc(x, y + 2, 7, Math.PI, 0); ctx.fill(); ctx.fillRect(x - 9, y + 2, 18, 2); }
      }
      for (var k = 0; k < 6; k++) disc(ctx, 109, 34 + k * 11, 4, k % 2 ? '#12a39c' : '#f57c1f'); ctx.fillStyle = '#6f7a86'; ctx.fillRect(12, 110, 76, 12);
    });
    paint('lair_menu', function (ctx) {
      fill(ctx, '#1f3a34'); word(ctx, 'TODAY', 64, 15, 17, '#ffc52e'); ctx.fillStyle = '#f2f6ea'; ctx.textAlign = 'left'; ctx.font = 'bold 12px Verdana, sans-serif';
      ['shark fin soup', 'fish fingers', 'volcano curry', 'world domi-', '  nation pizza', 'milk (cat only)'].forEach(function (t, i) { ctx.fillText(t, 10, 38 + i * 15); });
      ctx.strokeStyle = '#ff5a3c'; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(8, 35); ctx.lineTo(112, 32); ctx.stroke(); ctx.strokeStyle = '#8c5a34'; ctx.lineWidth = 5; ctx.strokeRect(0, 0, 128, 128);
    });
    paint('lair_bottles', function (ctx) {
      fill(ctx, '#5f3a22'); var cols = ['#5cb85a', '#f57c1f', '#ff5a3c', '#7fe4dc', '#ffc52e', '#8a5ad8', '#f6f2ea'];
      for (var j = 0; j < 3; j++) { ctx.fillStyle = '#dff6fa'; ctx.fillRect(3, 40 + j * 42, 122, 3); for (var i = 0; i < 9; i++) { var h = 20 + ((i * 7 + j * 3) % 4) * 4, x = 7 + i * 13.4; ctx.fillStyle = cols[(i * 2 + j) % 7]; ctx.fillRect(x, 40 + j * 42 - h, 9, h); ctx.fillRect(x + 3, 34 + j * 42 - h, 3, 7); ctx.fillStyle = 'rgba(255,255,255,0.7)'; ctx.fillRect(x + 1, 28 + j * 42 - h * 0.4, 7, 5); } }
    });
    paint('lair_target', function (ctx) {
      fill(ctx, '#efe2c8'); ctx.fillStyle = '#23252c'; disc(ctx, 64, 34, 17, '#23252c'); poly(ctx, [24, 128, 30, 66, 48, 54, 80, 54, 98, 66, 104, 128], '#23252c'); ctx.fillRect(40, 14, 48, 6); ctx.fillRect(48, 2, 32, 14);
      [30, 20, 10].forEach(function (r, i) { ring(ctx, 64, 88, r, 4, i % 2 ? WHITE : CORAL); }); [[58, 82], [71, 92], [96, 30], [110, 60]].forEach(function (p) { disc(ctx, p[0], p[1], 3, '#efe2c8'); ring(ctx, p[0], p[1], 3.4, 1.4, '#8c5a34'); });
    });
    paint('lair_sauna', function (ctx) {
      for (var i = 0; i < 8; i++) { ctx.fillStyle = i % 2 ? '#a96b3a' : '#bd7c48'; ctx.fillRect(i * 16, 0, 16, 128); }
      ctx.fillStyle = '#dff6fa'; ctx.fillRect(34, 26, 60, 50); ctx.strokeStyle = '#ffffff'; ctx.lineWidth = 5; for (var k = 0; k < 3; k++) { ctx.beginPath(); for (var y = 32; y < 72; y += 3) ctx.lineTo(48 + k * 16 + Math.sin(y * 0.25 + k) * 4, y); ctx.stroke(); }
      word(ctx, 'STEAM', 64, 96, 18, '#f6f2ea'); ctx.fillStyle = '#5f3a22'; ctx.fillRect(104, 60, 8, 22);
    });
    paint('lair_hut', function (ctx) {
      fill(ctx, WHITE); ctx.fillStyle = '#2a5a70'; ctx.fillRect(8, 20, 66, 44); ctx.fillStyle = '#7fd0dc'; ctx.fillRect(12, 24, 58, 36); ctx.fillStyle = TEAL; ctx.fillRect(84, 26, 36, 102); disc(ctx, 114, 80, 3, YELLOW);
      ctx.fillStyle = ORANGE; ctx.fillRect(0, 0, 128, 14); word(ctx, 'ARRIVALS', 64, 8, 11, WHITE); word(ctx, 'NO', 40, 84, 20, '#d8322e'); word(ctx, 'PARACHUTES', 41, 104, 10, '#d8322e');
    });
    paint('lair_helipad', function (ctx) {
      fill(ctx, '#59616c'); ring(ctx, 64, 64, 57, 6, YELLOW); ring(ctx, 64, 64, 46, 2, WHITE); word(ctx, 'M', 64, 68, 70, WHITE, 'Arial Black, Verdana, sans-serif');
      for (var k = 0; k < 4; k++) { ctx.save(); ctx.translate(64, 64); ctx.rotate(k * TAU / 4 + TAU / 8); poly(ctx, [70, -7, 84, 0, 70, 7], YELLOW); ctx.restore(); }
    });
    paint('lair_cloth', function (ctx) {
      fill(ctx, '#1f8a50'); ctx.strokeStyle = '#e9f7ee'; ctx.lineWidth = 1.6;
      for (var i = 0; i < 12; i++) for (var j = 0; j < 3; j++) { ctx.strokeRect(8 + i * 9.3, 14 + j * 24, 9.3, 24); disc(ctx, 12.6 + i * 9.3, 26 + j * 24, 3.4, (i + j) % 2 ? '#d8322e' : '#16181d'); }
      ['RED', 'BLACK', 'CAT'].forEach(function (t, i) { ctx.strokeRect(8 + i * 37.2, 90, 37.2, 26); word(ctx, t, 26.6 + i * 37.2, 104, 11, i === 0 ? '#ff8a7a' : (i === 1 ? '#16181d' : '#ffc52e')); });
    });
    paint('lair_routes', function (ctx) {
      fill(ctx, WHITE); word(ctx, 'THE LOOP', 64, 13, 15, TEAL_DARK); ctx.lineWidth = 7; ctx.strokeStyle = ORANGE; ctx.lineJoin = 'round'; ctx.strokeRect(24, 34, 80, 66);
      [[64, 100, 'CENTRAL'], [24, 58, 'LOUNGE'], [64, 34, 'ROCKET'], [104, 58, 'BOARD']].forEach(function (p, i) { disc(ctx, p[0], p[1], 7, '#23252c'); disc(ctx, p[0], p[1], 4, WHITE); word(ctx, p[2], p[0], p[1] + (i === 2 ? -12 : 15), 9, '#23252c'); });
      word(ctx, 'GOES ROUND', 64, 66, 9, '#6f7a86');
    });
    // the world, squared off the way the big board shows it
    paint('lair_world', function (ctx) {
      fill(ctx, '#0e2f3a'); ctx.strokeStyle = 'rgba(127,228,220,0.22)'; ctx.lineWidth = 1;
      for (var i = 1; i < 12; i++) { ctx.beginPath(); ctx.moveTo(i * 10.7, 0); ctx.lineTo(i * 10.7, 128); ctx.stroke(); } for (var j = 1; j < 6; j++) { ctx.beginPath(); ctx.moveTo(0, j * 21.3); ctx.lineTo(128, j * 21.3); ctx.stroke(); }
      var land = ['................................', '..xxxxxxx..xx.....xx.xxxxxxxx...', '.xxxxxxxx.xx...xxxxxxxxxxxxxxxx.', '..xxxxxxx......xxxxxxxxxxxxxxx..', '...xxxxxx.....xxx.xxxxxxxxxxx...',
                  '....xxxx......x..xxxxxxxxxx.x...', '.....xx.......xxxxxxxxxxxx......', '......xx......xxxxxx..xx.xx.....', '.......xxx....xxxxxxx.x...x.....', '........xxxx...xxxxxx.....xxx...', '........xxxxx...xxxx.......x.x..',
                  '........xxxx....xxxx......xxx...', '........xxx.....xxx.x....xxxxx..', '........xxx......xx......xxxxx..', '........xx.................x....', '........x....................x..'];
      ctx.fillStyle = '#2fae9e'; land.forEach(function (row, r) { for (var c = 0; c < 32; c++) if (row.charAt(c) === 'x') ctx.fillRect(c * 4 + 0.4, r * 8 + 0.6, 3.3, 6.8); });
    });
  }

  // ================================================================ rigs
  var Rigs = global.Rigs, W = global.WdRig;
  if (Rigs && W) {
    var frame = Rigs.frame, child = Rigs.child, point = Rigs.point, hash = Rigs.hash;
    var person = W.person, mix = W.mix, pose = W.pose, grip = W.grip, smooth = W.smooth, clamp = W.clamp;
    var HATS = W.HATS, WEAR = W.WEAR, PROPS = W.PROPS, ROLES = W.ROLES;
    var NEON = { m: 'neon' }, METAL = { m: 'metal' }, PI = Math.PI;
    /* The mountain is all floors and walls: nobody in the casino can see the
       laundry.  What stands in a room is drawn for whoever is on its floor,
       in the throat beside it, or looking in from the terraces; the lip, the
       grotto and the beach for whoever could see those.  (WIDE: things that
       show from more than one floor, or that go a long way.) */
    var home = null, WIDE = {};
    'shark fish bubbles kelp monorail plume sea skiers heli lamps screen countdown worldtime'.split(' ').forEach(function (k) { WIDE['lair_' + k] = 1; });
    var hidden = function (p, e) {
      if (!home || !e) return false;
      var x = Math.abs(p[0] - home[0]), y = p[1], z = p[2] - home[1];
      var ex = Math.abs(e[0] - home[0]), ey = e[1], ez = e[2] - home[1];
      var open = ey > 42 || ez > 46.5 || ez < -69 || ex > 67, throat = ex < 31 && ez > -35 && ez < 27;
      if (y < -1.5) return z < 47 ? !(ey < 1 || throat || (ez > 46.5 && ey < 8)) : !(ey < 1 || ez > 18 || ey > 42);
      if (y > 42.9) return !(ey > 30 || ez > 46.5 || throat);
      if (z > 46.5) return !(ez > 8 || ey < 0 || ey > 42);
      if (x < 30.5 && z > -34.5 && z < 26.5) return open && !(ey > 42 && ex < 60);
      if (open) return !(ez > 46.5 && z > 17 && Math.abs(ey - y) < 24);
      return throat ? Math.abs(ey - y) > 24 : y - ey > 8.9 || ey - y > 16;
    };
    var reg = function (kind, factory) {
      Rigs.register(kind, WIDE[kind] ? factory : function (spec, ctx) {
        var rig = factory(spec, ctx), draw = rig.draw;
        rig.draw = function (pen, t, c) { if (!hidden(spec.p, pen.eye)) draw.call(rig, pen, t, c); };
        return rig;
      });
    };
    // the trapdoors' hour, or its warning
    var alarm = function (ctx) { var tw = ctx && ctx.twist ? ctx.twist() : null; return !!(tw && tw.kind === 'trapdoors' && (tw.on || tw.warn)); };
    var nearest = function (ctx, p, r) {
      var best = null, d0 = r, list = ctx && ctx.players ? ctx.players() : [];
      for (var i = 0; i < list.length; i++) {
        var q = list[i].pos || list[i].p;
        if (!q) continue;
        var d = Math.hypot(q[0] - p[0], q[1] - p[1], q[2] - p[2]);
        if (d < d0) { d0 = d; best = q; }
      }
      return best;
    };
    var eyeOf = function (ctx) { var v = ctx && ctx.viewer ? ctx.viewer() : null; return v && v.eye ? v.eye : null; };

    // the world's own people at work (wd_npc), seen from where they can be seen
    reg('lair_npc', function (spec, ctx) {
      var own = {};
      for (var k in spec) own[k] = spec[k];
      own.kind = 'wd_npc';
      return Rigs.build({ markers: { extra: { rigs: [own] } } }, ctx)[0];
    });

    // ---- the staff: a hard hat and a vest in the house colours
    var HENCH = [
      { hat: 'hardhat', hatColour: '#f57c1f', kit: [{ k: 'vest', c: '#f57c1f' }] },
      { hat: 'hardhat', hatColour: '#12a39c', kit: [{ k: 'vest', c: '#12a39c' }] },
      { hat: 'cap', hatColour: '#f57c1f', kit: [{ k: 'vest', c: '#f57c1f' }] },
      { hat: 'hardhat', hatColour: '#ffc52e', kit: [{ k: 'vest', c: '#ffc52e' }] },
      { hat: HATS.headset, kit: [{ k: 'vest', c: '#12a39c' }] }];
    // the heads of department, and anybody with a chip on the table
    var CHIEFS = [
      { hat: 'bowler', hatColour: '#23252c', kit: [{ k: 'tie', c: '#d8322e' }] }, { hat: 'tophat', hatColour: '#3a2246', wear: [WEAR.bowtie('#ffc52e')] },
      { hat: HATS.fez, hatColour: '#8e2f4f', wear: [WEAR.waistcoat('#c8a040')] }, { hat: 'beret', hatColour: '#12a39c', kit: [{ k: 'scarf', c: '#f57c1f' }] },
      { hat: 'peaked', hatColour: '#3b4350', band: '#d8322e', kit: [{ k: 'tie', c: '#23252c' }] }, { hat: HATS.cloche, hatColour: '#ff5a3c', band: '#ffc52e', wear: [WEAR.pearls] },
      { hat: HATS.fedora, hatColour: '#f6f2ea', kit: [{ k: 'tie', c: '#12a39c' }] }, { hat: HATS.turban, hatColour: '#ffc52e', kit: [{ k: 'lanyard', c: '#d8322e' }] },
      { hat: HATS.diving, hatColour: '#c89a3a' }];
    /* Somebody sat at something ``top`` high, on a seat ``seat`` high. */
    var seated = function (pen, spec, t, look, act) {
      var ph = t + (spec.seed || 0) * 2.3, seat = spec.seat || 1.6, top = spec.top || 3.0;
      var sy = top - (seat + 0.51) + 0.14, lean = 0.1, o;
      if (act === 'type') {
        o = { lean: lean, nod: 0.42 + Math.sin(ph * 0.9) * 0.1, aimL: grip(1, 0.34, sy + Math.max(0, Math.sin(ph * 13)) * 0.12, lean), aimR: grip(-1, -0.34, sy + Math.max(0, Math.sin(ph * 13 + 2)) * 0.12, lean) };
      } else if (act === 'phone') {
        o = { nod: 0.1, turn: 0.3 + Math.sin(ph * 0.7) * 0.3, aimR: [-0.55, 2.7, 0.55], hold: 'phone', aimL: grip(1, 0.5 + Math.sin(ph * 2.1) * 0.2, sy + 0.5 + Math.max(0, Math.sin(ph * 3.3)) * 0.5) };
      } else if (act === 'write') {
        o = { lean: 0.16, nod: 0.5, aimL: grip(1, 0.5, sy, 0.16), aimR: grip(-1, -0.25 + Math.sin(ph * 2.3) * 0.14, sy + Math.abs(Math.sin(ph * 9)) * 0.04, 0.16) };
      } else if (act === 'eat') {
        var e = smooth(Math.sin(ph * 1.3) * 1.6 - 0.3);
        o = { lean: 0.12, nod: 0.35 - e * 0.2, aimL: grip(1, 0.55, sy, 0.12), aimR: [-0.2 - 0.1 * e, sy + 0.15 + e * (2.5 - sy), 1.45 - e * 0.35], hold: PROPS.spoon, tip: 1.2 };
      } else if (act === 'chips') {
        o = { lean: 0.12, nod: 0.3, turn: Math.sin(ph * 0.5) * 0.4, aimL: grip(1, 0.5, sy, 0.12), aimR: grip(-1, -0.4, sy + 0.1 + Math.max(0, Math.sin(ph * 1.7)) * 0.3, 0.12) };
      } else if (act === 'up') {
        o = { nod: -0.1, aimR: [-0.9, 3.4, 0.5], aimL: grip(1, 0.5, sy) };
      } else {
        o = { nod: 0.06 + Math.sin(ph * 0.8) * 0.08, turn: Math.sin(ph * 0.33) * 0.7, aimL: grip(1, 0.55, sy), aimR: grip(-1, -0.45, sy + Math.max(0, Math.sin(ph * 7)) * (Math.sin(ph * 0.6) > 0.3 ? 0.14 : 0)) };
      }
      o = mix(pose('idle', ph, spec.seed || 0), o, look, { sit: 'chair', seat: seat, t: t, seed: spec.seed || 0 });
      return person(pen, frame(spec.p, spec.yaw || 0, 1), o);
    };
    reg('lair_crew', function (spec, ctx) {
      return { radius: 20, draw: function (pen, t) {
        // (in the trapdoors' hour everybody lifts their feet and types faster)
        seated(pen, spec, alarm(ctx) ? t * 1.7 : t, HENCH[(spec.seed || 0) % HENCH.length], spec.act);
      } };
    });
    reg('lair_diner', function (spec) {
      return { radius: 20, draw: function (pen, t) { seated(pen, spec, t, HENCH[(spec.seed || 0) % 4], (spec.seed % 4) ? 'eat' : 'look'); } };
    });
    reg('lair_chief', function (spec, ctx) {
      var acts = ['look', 'write', 'look', 'phone', 'look', 'chips'];
      return { radius: 20, draw: function (pen, t) {
        var k = Math.floor((t + spec.seed * 7) / 9);
        seated(pen, spec, t, CHIEFS[spec.seed % CHIEFS.length], alarm(ctx) ? 'up' : acts[Math.floor(hash(k + spec.seed) * acts.length)]);
      } };
    });
    reg('lair_gambler', function (spec) {
      return { radius: 20, draw: function (pen, t) { seated(pen, spec, t, CHIEFS[(spec.seed + 1) % CHIEFS.length], 'chips'); } };
    });
    reg('lair_croupier', function (spec) {
      var look = { hat: 'visor', hatColour: '#1f8a50', wear: [WEAR.bowtie('#d8322e'), WEAR.waistcoat('#23252c')] };
      return { radius: 20, draw: function (pen, t) {
        var ph = t + spec.seed * 1.9, sy = (spec.top || 3) - 2.0 + 0.16, sweep = Math.sin(ph * 0.9);
        person(pen, frame(spec.p, spec.yaw || 0, 1), mix(pose('idle', ph, spec.seed), look, {
          lean: 0.18, nod: 0.35, twist: sweep * 0.3, aimL: grip(1, 0.55 + sweep * 0.3, sy, 0.18), aimR: grip(-1, -0.4 + sweep * 0.4, sy + 0.1, 0.18), t: t }));
      } };
    });

    // ------------------------------------------------- numbers on a board
    var SEG = ['1110111', '0010010', '1011101', '1011011', '0111010', '1101011', '1101111', '1010010', '1111111', '1111011'];
    /* A digit in seven bars, ``h`` high, on a frame facing +z. */
    var digit = function (pen, f, x, y, h, n, c, dim) {
      var w = h * 0.52, s = h * 0.11, on = n < 0 ? '0001000' : SEG[n], q = h / 4;
      var at = [[0, h / 2, 1], [-w / 2, q, 0], [w / 2, q, 0], [0, 0, 1], [-w / 2, -q, 0], [w / 2, -q, 0], [0, -h / 2, 1]];
      for (var i = 0; i < 7; i++) {
        var lit = on.charAt(i) === '1';
        if (!lit && !dim) continue;
        pen.part(f, 'box', [x + at[i][0], y + at[i][1], 0], at[i][2] ? [w - s * 0.5, s, 0.1] : [s, h / 2 - s * 0.6, 0.1], lit ? c : dim, lit ? NEON : null);
      }
    };
    /* LAUNCH IN: it has never got past eight. */
    reg('lair_countdown', function (spec, ctx) {
      return { radius: 30, draw: function (pen, t) {
        var c = t % 62, n = c < 52 ? 60 - Math.floor(c) : 8, hold = c >= 52, f = frame(spec.p, 0, 1);
        if (alarm(ctx)) { for (var k = -1; k <= 1; k++) digit(pen, f, k * 1.8, 0, 3.2, Math.sin(t * 9) > 0 ? 8 : -1, '#ff2a1a', '#3a0c0c'); return; }
        if (hold && Math.sin(t * 8) < -0.2) return;
        digit(pen, f, -1.8, 0, 3.2, 0, '#ff3a2a', '#3a0c0c'); digit(pen, f, 0, 0, 3.2, Math.floor(n / 10), '#ff3a2a', '#3a0c0c'); digit(pen, f, 1.8, 0, 3.2, n % 10, '#ff3a2a', '#3a0c0c');
      } };
    });
    /* WORLD DOMINATION TIME: nearly. */
    reg('lair_worldtime', function (spec) {
      return { radius: 30, draw: function (pen, t) {
        var f = frame(spec.p, 0, 1), c = '#ffc52e', d = '#2e2410', m = 55 + Math.floor((t / 12) % 5);
        digit(pen, f, -2.25, 0, 2.3, 1, c, d); digit(pen, f, -0.85, 0, 2.3, 1, c, d); digit(pen, f, 0.85, 0, 2.3, 5, c, d); digit(pen, f, 2.25, 0, 2.3, m % 10, c, d);
        if (t % 1 < 0.5) { pen.part(f, 'box', [0, 0.5, 0], [0.26, 0.26, 0.1], c, NEON); pen.part(f, 'box', [0, -0.5, 0], [0.26, 0.26, 0.1], c, NEON); }
      } };
    });

    // ----------------------------------------------------------- the cat
    /* The cat, from boxes: white, long in the fur, a collar of somebody
       else's diamonds.  ``big`` draws the head alone, for a screen. */
    var FUR = '#fbf7ee', FUR2 = '#eee4d4';
    var catHead = function (pen, f, t, look, seed, hot) {
      var blink = (t * 0.37 + seed * 0.31) % 1 < 0.035, purr = Math.sin(t * 26) * 0.006;
      pen.part(f, 'box', [0, purr, 0], [1.5, 1.2, 1.1], FUR);
      pen.part(f, 'box', [-0.82, -0.18, -0.05], [0.32, 0.7, 0.8], FUR2); pen.part(f, 'box', [0.82, -0.18, -0.05], [0.32, 0.7, 0.8], FUR2);
      for (var s = -1; s <= 1; s += 2) {
        var ear = child(f, [s * 0.5, 0.62, -0.05], 0, 0, -s * (0.16 + 0.1 * Math.max(0, Math.sin(t * 1.9 + s + seed)) * (Math.sin(t * 0.6) > 0.4 ? 1 : 0)));
        pen.part(ear, 'box', [0, 0.2, 0], [0.5, 0.44, 0.24], FUR); pen.part(ear, 'box', [0, 0.5, 0], [0.26, 0.3, 0.2], FUR); pen.part(ear, 'box', [0, 0.18, 0.13], [0.26, 0.34, 0.03], PINK);
        pen.part(f, 'box', [s * 0.38, 0.1, 0.56], [0.42, blink ? 0.06 : 0.34, 0.05], hot ? '#ff3a2a' : '#35b9f0', hot ? NEON : null);
        if (!blink) pen.part(f, 'box', [s * 0.38 + look[0] * 0.1, 0.1 + look[1] * 0.06, 0.59], [0.1, 0.32, 0.04], '#16181d');
        if (pen.near) for (var w = 0; w < 3; w++) pen.part(f, 'box', [s * 0.86, -0.22 - w * 0.1, 0.6], [0.8, 0.03, 0.03], '#d8dee4', { rz: s * (0.16 - w * 0.16) });
      }
      pen.part(f, 'box', [0, -0.3, 0.62], [0.62, 0.36, 0.3], FUR); pen.part(f, 'box', [0, -0.14, 0.78], [0.2, 0.14, 0.06], PINK);
    };
    var gaze = function (f, eye) {
      if (!eye) return [0, 0];
      var l = Rigs.local(f, [eye[0] - f.p[0], eye[1] - f.p[1], eye[2] - f.p[2]]), d = Math.hypot(l[0], l[1], l[2]) || 1;
      return [clamp(l[0] / d * 1.6, -1, 1), clamp(l[1] / d * 1.6, -1, 1)];
    };
    reg('lair_cat', function (spec, ctx) {
      var S = spec.s || 1, seed = spec.seed || 0;
      return { radius: 14, blocks: true, draw: function (pen, t) {
        var f = frame(spec.p, spec.yaw || 0, S), e = eyeOf(ctx), hot = alarm(ctx), k, tail;
        if (spec.pose === 'sleep') {
          var b = Math.sin(t * 1.5 + seed) * 0.05;
          pen.part(f, 'box', [0, 0.7 + b * 0.5, 0], [3.0, 1.4 + b, 2.2], FUR); pen.part(f, 'box', [-0.9, 0.6, 0.5], [1.4, 1.2, 1.6], FUR2);
          tail = child(f, [-1.5, 0.35, 0.2], 0, 0.3, 0);
          for (k = 0; k < 5; k++) pen.part(tail, 'box', [0.1 + k * 0.52, 0, 1.0 + Math.sin(k * 0.6) * 0.3], [0.6, 0.44, 0.44], k % 2 ? FUR2 : FUR);
          catHead(pen, child(f, [1.5, 0.9, 0.75], 0.25, 0.5, 0.1), 0.012 * 2.7 - seed * 0.838, [0, 0], seed, false);
          for (k = 0; k < 3; k++) { var z = (t * 0.28 + k / 3) % 1; pen.part(frame([spec.p[0] + 2.4 * S + Math.sin(t + k) * 0.3, spec.p[1] + (2.6 + z * 3) * S, spec.p[2] + 0.8], 0, S), 'box', [0, 0, 0], [0.5 * z + 0.1, 0.1, 0.1], '#ffffff', { a: 1 - z }); }
          return;
        }
        // sitting: a pear of fur, paws together, the tail with opinions
        pen.part(f, 'box', [0, 0.75, -0.1], [1.9, 1.5, 1.7], FUR); pen.part(f, 'box', [0, 1.7, 0.05], [1.4, 1.0, 1.2], FUR); pen.part(f, 'box', [0, 1.3, 0.7], [0.9, 1.4, 0.4], FUR2);
        pen.part(f, 'box', [-0.36, 0.16, 0.86], [0.44, 0.32, 0.7], FUR); pen.part(f, 'box', [0.36, 0.16, 0.86], [0.44, 0.32, 0.7], FUR);
        pen.part(f, 'box', [0, 2.16, 0.12], [1.24, 0.2, 1.1], '#8e2f4f'); for (k = -1; k <= 1; k++) pen.part(f, 'box', [k * 0.3, 2.14, 0.7], [0.2, 0.2, 0.08], '#dff8ff', NEON);
        tail = child(f, [0.5, 0.2, -0.9], 0, 0, 0);
        for (k = 0; k < 5; k++) tail = child((pen.part(tail, 'box', [0.24, 0, 0], [0.56, 0.4, 0.4], k === 4 ? FUR2 : FUR), tail), [0.5, 0, 0], 0, -0.5 + Math.sin(t * (hot ? 7 : 2) + k * 0.7) * (k > 2 ? 0.5 : 0.12), k > 2 ? Math.sin(t * 2.2) * 0.3 : 0);
        var H = child(f, [0, 2.75, 0.25], 0, 0, 0), g = gaze(H, e);
        catHead(pen, child(H, [0, 0, 0], -g[1] * 0.3, g[0] * 0.8, Math.sin(t * 0.5 + seed) * 0.05), t, g, seed, hot);
      } };
    });

    // ------------------------------------------------------ the big screen
    /* Three channels: the world, the rocket, the cat.  When the floors open
       there is only one. */
    reg('lair_screen', function (spec, ctx) {
      var w = spec.w, h = spec.h;
      return { radius: 60, draw: function (pen, t) {
        var f = frame(spec.p, 0, 1), hot = alarm(ctx), ch = hot ? 2 : Math.floor(t / 15) % 3, c = t % 15, k, x, y;
        pen.part(f, 'box', [0, 0, -0.06], [w, h, 0.05], hot ? '#5a0d14' : (ch === 2 ? '#0b6e70' : '#0c2733'));
        if (!hot && c < 0.35) { for (k = 0; k < 9; k++) pen.part(f, 'box', [0, (hash(k + Math.floor(t * 20)) - 0.5) * h, 0.03], [w, 0.7, 0.04], '#dff6fa', { m: 'neon', a: 0.5 }); return; }
        if (ch === 0) {
          pen.part(f, 'box', [0, 0, 0], [w * 0.94, h * 0.94, 0.05], '#0e2f3a', { dec: 'lair_world' });
          for (k = 0; k < 11; k++) {
            x = (hash(k * 3.1) - 0.5) * w * 0.8; y = (hash(k * 5.7) - 0.35) * h * 0.62; var on = (t * 1.4 + k * 0.37) % 1;
            pen.part(f, 'box', [x, y, 0.06], [0.6, 0.6, 0.05], k % 3 ? '#ff5a3c' : '#ffc52e', NEON); pen.part(f, 'box', [x, y, 0.05], [0.6 + on * 3, 0.6 + on * 3, 0.03], '#ff5a3c', { m: 'neon', a: 0.5 * (1 - on) });
          }
          x = ((t * 0.12) % 1 - 0.5) * w * 0.94; pen.part(f, 'box', [x, 0, 0.07], [0.3, h * 0.94, 0.04], '#7fffd8', { m: 'neon', a: 0.7 }); pen.part(f, 'box', [x - 1.4, 0, 0.065], [2.6, h * 0.94, 0.03], '#7fffd8', { m: 'neon', a: 0.14 });
        } else if (ch === 1) {
          // the rocket, and how it is feeling
          var r = child(f, [-w * 0.3, -1, 0], 0, 0, 0);
          pen.part(r, 'box', [0, 0, 0], [3.4, 11, 0.06], '#f6f2ea'); pen.part(r, 'box', [0, 6.2, 0], [2.4, 1.6, 0.06], '#f57c1f'); pen.part(r, 'box', [0, 7.4, 0], [1.2, 1.0, 0.06], '#f57c1f');
          pen.part(r, 'box', [-2.4, -4, 0], [1.6, 3.6, 0.06], '#f57c1f'); pen.part(r, 'box', [2.4, -4, 0], [1.6, 3.6, 0.06], '#f57c1f'); pen.part(r, 'box', [0, 2.6, 0.04], [1.5, 1.5, 0.05], '#7fe4dc', NEON);
          for (k = 0; k < 3; k++) { y = (t * 2 + k * 0.8) % 2.4; pen.part(r, 'box', [(k - 1) * 1.1, -6.2 - y, 0], [0.7, 1.0, 0.05], '#ffc52e', { m: 'neon', a: 1 - y / 2.4 }); }
          for (k = 0; k < 14; k++) { var q = 1.2 + Math.abs(Math.sin(t * 1.3 + k * 0.9) + Math.sin(t * 2.9 + k * 1.7)) * 3; pen.part(f, 'box', [-w * 0.06 + k * 1.5, -h * 0.4 + q / 2, 0], [1.1, q, 0.05], k % 3 === 0 ? '#ff5a3c' : (k % 3 === 1 ? '#ffc52e' : '#5cd6c8'), NEON); }
          for (k = 0; k < 26; k++) pen.part(f, 'box', [-w * 0.06 + k * 0.8, h * 0.22 + Math.sin(k * 0.55 - t * 3) * 2.2 * (k % 9 < 2 ? 1.5 : 0.7), 0], [0.6, 0.34, 0.05], '#7fffd8', NEON);
        } else {
          for (k = 0; k < 8; k++) pen.part(f, 'box', [0, 0, -0.02], [w * 1.3, 1.5, 0.02], hot ? '#a81c22' : '#12a39c', { rz: k * PI / 8 + t * (hot ? 0.5 : 0.12) });
          var g = gaze(f, eyeOf(ctx));
          flatCat(pen, f, t, g, hot);
        }
        for (k = 0; k < 4; k++) pen.part(f, 'box', [0, ((t * 0.3 + k / 4) % 1 - 0.5) * h, 0.3], [w, 0.5, 0.02], '#ffffff', { a: 0.04 });
      } };
    });
    /* The cat's head on a screen: the same boxes, one thickness. */
    var flatCat = function (pen, f, t, g, hot) {
      var s = 6.4, blink = (t * 0.3) % 1 < 0.04, y0 = -0.8 + Math.sin(t * 1.1) * 0.3, q, sx, z = 0.06;
      var b = function (x, y, w, h, c, dz, o) { pen.part(f, 'box', [x * s, y * s + y0, z + (dz || 0)], [w * s, h * s, 0.05], c, o); };
      b(0, 0, 1.7, 1.3, FUR); b(-0.95, -0.2, 0.3, 0.8, FUR2); b(0.95, -0.2, 0.3, 0.8, FUR2); b(0, -0.74, 1.3, 0.24, FUR2);
      for (sx = -1; sx <= 1; sx += 2) {
        b(sx * 0.58, 0.8, 0.5, 0.4, FUR, 0.0, { rz: -sx * 0.2 }); b(sx * 0.66, 1.06, 0.26, 0.28, FUR, 0.0, { rz: -sx * 0.2 }); b(sx * 0.6, 0.8, 0.24, 0.34, PINK, 0.06, { rz: -sx * 0.2 });
        b(sx * 0.4, 0.14, 0.46, blink ? 0.07 : 0.4, hot ? '#ffc52e' : '#35b9f0', 0.06, NEON); if (!blink) b(sx * 0.4 + g[0] * 0.13, 0.14 + g[1] * 0.06, 0.1, 0.38, '#16181d', 0.12);
        for (q = 0; q < 3; q++) b(sx * 1.05, -0.26 - q * 0.12, 0.8, 0.03, '#f6f2ea', 0.12, { rz: sx * (0.16 - q * 0.16) });
      }
      b(0, -0.34, 0.66, 0.36, '#ffffff', 0.06); b(0, -0.2, 0.22, 0.14, PINK, 0.12); b(-0.08, -0.4, 0.2, 0.04, '#5a6470', 0.12, { rz: 0.5 }); b(0.08, -0.4, 0.2, 0.04, '#5a6470', 0.12, { rz: -0.5 });
    };

    // --------------------------------------------------------- the aquarium
    /* The shark: boxes, bending as it swims, round and over the passage. */
    reg('lair_shark', function (spec, ctx) {
      var dir = spec.back ? -1 : 1, seed = spec.seed || 0, S = spec.s || 1;
      var top = '#5f7f96', side = '#7c9cb2', belly = '#eef4f6';
      return { radius: 30, blocks: true, draw: function (pen, t) {
        var a = (t * 0.24 + seed * 1.3) * dir, x = spec.p[0] + Math.sin(a) * spec.rx, z = spec.p[2] + Math.cos(a) * spec.rz, y = spec.p[1] + Math.sin(t * 0.31 + seed) * 2.6;
        var hd = Math.atan2(Math.cos(a) * spec.rx * dir, -Math.sin(a) * spec.rz * dir), bend = function (k) { return Math.sin(t * 2.6 - k * 0.8 + seed) * 0.16 - 0.09 * dir; };
        var B = child(frame([x, y, z], hd, S), [0, 0, 0], Math.cos(t * 0.31 + seed) * -0.1, 0, -0.14 * dir);
        // the head, forward of the middle
        var H = child(B, [0, 0, 2.2], 0, -bend(-1), 0), jaw = 0.1 + 0.16 * Math.max(0, Math.sin(t * 0.7 + seed));
        pen.part(B, 'box', [0, 0.3, 0.6], [2.2, 1.5, 3.4], side); pen.part(B, 'box', [0, 0.95, 0.5], [1.7, 0.5, 3.2], top); pen.part(B, 'box', [0, -0.62, 0.6], [1.9, 0.5, 3.3], belly);
        pen.part(H, 'box', [0, 0.35, 0.9], [1.9, 1.2, 2.0], side); pen.part(H, 'box', [0, 0.5, 2.3], [1.3, 0.8, 1.2], side); pen.part(H, 'box', [0, 0.86, 1.3], [1.4, 0.34, 2.4], top);
        var J = child(H, [0, -0.25, 0.4], jaw, 0, 0); pen.part(J, 'box', [0, -0.16, 0.9], [1.5, 0.36, 1.9], belly); pen.part(H, 'box', [0, -0.2, 2.0], [1.16, 0.2, 1.3], '#ffffff'); pen.part(J, 'box', [0, 0.1, 1.2], [1.2, 0.18, 1.2], '#ffffff');
        for (var s = -1; s <= 1; s += 2) {
          pen.part(H, 'box', [s * 0.98, 0.5, 1.5], [0.06, 0.3, 0.3], '#16181d'); for (var g = 0; g < 3; g++) pen.part(B, 'box', [s * 1.12, 0.2, 1.9 - g * 0.3], [0.04, 0.7, 0.1], '#4a6478');
          pen.part(child(B, [s * 1.1, -0.3, 1.0], 0, s * 0.5, -s * (0.5 + Math.sin(t * 1.1 + seed) * 0.1)), 'box', [s * 0.9, 0, 0], [1.9, 0.18, 1.0], top);
        }
        pen.part(child(B, [0, 1.15, 0.3], -0.5, 0, 0), 'box', [0, 0.6, 0], [0.2, 1.5, 1.0], top);
        var T = child(B, [0, 0.25, -1.1], 0, bend(0), 0); pen.part(T, 'box', [0, 0, -0.9], [1.6, 1.2, 1.9], side); pen.part(T, 'box', [0, 0.55, -0.9], [1.2, 0.34, 1.9], top); pen.part(T, 'box', [0, -0.55, -0.9], [1.3, 0.3, 1.8], belly);
        T = child(T, [0, 0.05, -1.8], 0, bend(1) * 1.6, 0); pen.part(T, 'box', [0, 0, -0.8], [0.8, 0.8, 1.7], side);
        T = child(T, [0, 0.05, -1.6], 0, bend(2) * 2.2, 0); pen.part(T, 'box', [0, 0.7, -0.5], [0.16, 1.6, 0.7], top, { rx: 0.5 }); pen.part(T, 'box', [0, -0.5, -0.4], [0.16, 1.1, 0.6], top, { rx: -0.5 });
      } };
    });
    reg('lair_fish', function (spec) {
      var n = spec.n || 8, seed = spec.seed || 0, c = spec.c || '#f57c1f';
      return { radius: 20, blocks: true, draw: function (pen, t) {
        for (var i = 0; i < n; i++) {
          var a = t * 0.5 + seed + hash(i + seed) * 1.5, r = 0.75 + hash(i * 3 + seed) * 0.4, x = spec.p[0] + Math.sin(a) * spec.rx * r, z = spec.p[2] + Math.cos(a) * spec.rz * r;
          var f = frame([x, spec.p[1] + Math.sin(t * 0.8 + i) * 0.7 + (hash(i * 7) - 0.5) * 3, z], Math.atan2(Math.cos(a) * spec.rx, -Math.sin(a) * spec.rz), 1);
          pen.part(f, 'box', [0, 0, 0], [0.3, 0.7, 1.1], c); pen.part(f, 'box', [0, 0, 0.1], [0.32, 0.72, 0.24], '#f6f2ea'); pen.part(child(f, [0, 0, -0.55], 0, Math.sin(t * 11 + i) * 0.5, 0), 'box', [0, 0, -0.25], [0.1, 0.7, 0.5], c);
        }
      } };
    });
    reg('lair_bubbles', function (spec) {
      return { radius: 20, draw: function (pen, t) {
        for (var i = 0; i < 12; i++) {
          var u = (t * 0.16 + i / 12 + hash(i + spec.seed) * 0.1) % 1, s = 0.16 + hash(i * 3.7) * 0.34;
          pen.part(frame([spec.p[0] + Math.sin(t * 1.4 + i * 2) * 0.5, spec.p[1] + u * spec.h, spec.p[2] + Math.cos(t * 1.1 + i) * 0.5], 0, 1), 'sph', [0, 0, 0], [s, s, s], '#e9fdff', { m: 'glass', a: 0.6 });
        }
      } };
    });
    reg('lair_kelp', function (spec) {
      return { radius: 30, draw: function (pen, t) {
        spec.pts.forEach(function (p, i) {
          var f = frame(p, hash(i) * 6, 1), n = 5 + (i % 3) * 2;
          for (var k = 0; k < n; k++) { f = child(f, [0, k ? 1.7 : 0, 0], Math.sin(t * 0.8 + i + k * 0.5) * 0.1, 0, Math.cos(t * 0.7 + i * 2 + k * 0.6) * 0.12); pen.part(f, 'box', [0, 0.85, 0], [0.7 - k * 0.04, 1.75, 0.14], k % 2 ? '#2f9a5a' : '#3fb86a'); if (pen.near && k % 2) pen.part(f, 'box', [0.5, 0.9, 0], [0.7, 0.4, 0.1], '#5cc87a', { rz: 0.5 }); }
        });
      } };
    });

    // --------------------------------------------------------------- the lab
    /* The laser: a gun on the gantry, its beam going round the cake. */
    reg('lair_laser', function (spec, ctx) {
      return { radius: 24, draw: function (pen, t) {
        var a = t * 0.32, x = spec.p[0], z = spec.p[2], tx = x + Math.sin(a) * 0.8, tz = z + Math.cos(a) * 0.8, ty = spec.p[1] - 0.05;
        var gx = x + Math.sin(a) * 0.5, gz = z + Math.cos(a) * 0.3, gy = spec.p[1] + 4.2;
        var g = frame([gx, gy, gz], a, 1);
        pen.part(g, 'cyl', [0, 0.6, 0], [1.1, 1.2, 1.1], '#f6f2ea'); pen.part(g, 'cyl', [0, -0.3, 0], [0.7, 1.0, 0.7], '#c3ccd4', METAL); pen.part(g, 'torus', [0, -0.5, 0], [1.3, 0.5, 1.3], '#f57c1f', METAL); pen.part(g, 'torus', [0, -0.9, 0], [1.0, 0.4, 1.0], '#f57c1f', METAL); pen.part(g, 'cone', [0, -1.2, 0], [0.5, 0.7, 0.5], '#ff3a2a', { m: 'neon', rx: PI });
        pen.rod([gx, gy - 1.4, gz], [tx, ty, tz], 0.12 + 0.03 * Math.sin(t * 40), '#ff3a2a', NEON); pen.rod([gx, gy - 1.4, gz], [tx, ty, tz], 0.4, '#ff6a4a', { m: 'neon', a: 0.18 });
        pen.part(frame([tx, ty, tz], t * 9, 1), 'sparkle', [0, 0.1, 0], [1.0 + 0.4 * Math.sin(t * 23), 1.0, 0.2], '#fff2b8', NEON);
        W.puff(pen, [tx, ty, tz], t, { n: 3, rise: 2.4, spread: 0.4, size: 0.5, a: 0.35 });
      } };
    });
    reg('lair_arc', function (spec, ctx) {
      var heard = 0;
      return { radius: 20, draw: function (pen, t) {
        var c = t % 5.2, a = spec.p, b = spec.q, k;
        for (k = 0; k < 4; k++) { var q = k < 2 ? a : b, an = hash(Math.floor(t * 10) + k) * 6.3; pen.rod(q, [q[0] + Math.sin(an) * 2.2, q[1] + 1.2 + Math.cos(an * 2), q[2] + Math.cos(an) * 2.2], 0.07, '#bfeaff', NEON); }
        if (c > 1.5) return;
        if (t - heard > 2 && ctx.sound) { heard = t; ctx.sound('wd_lair_zap', a, 0.5); }
        var n = 9, last = a, s = Math.floor(t * 14);
        for (k = 1; k <= n; k++) {
          var u = k / n, j = k < n ? 1 : 0, p = [a[0] + (b[0] - a[0]) * u + (hash(s + k) - 0.5) * 2.2 * j, a[1] + (b[1] - a[1]) * u + (hash(s * 3 + k) - 0.4) * 2.6 * j, a[2] + (b[2] - a[2]) * u];
          pen.rod(last, p, 0.16, '#eafaff', NEON); pen.rod(last, p, 0.5, '#6fd0ff', { m: 'neon', a: 0.25 }); last = p;
        }
      } };
    });
    reg('lair_still', function (spec) {
      return { radius: 14, draw: function (pen, t) {
        var f = frame(spec.p, 0, 1); pen.part(f, 'sph', [0, 1.0, 0], [2.0, 2.0, 2.0], '#7be04a', { m: 'glass', a: 0.7 }); pen.part(f, 'cyl', [0, 2.3, 0], [0.5, 1.2, 0.5], '#e8fbff', { m: 'glass', a: 0.6 });
        pen.part(f, 'spiral', [1.6, 1.9, 0], [1.1, 2.6, 1.1], '#dff6fa', { m: 'glass', a: 0.8, ry: t * 0.4 }); pen.part(f, 'cyl', [3.0, 0.7, 0], [1.1, 1.4, 1.1], '#e8fbff', { m: 'glass', a: 0.5 });
        pen.part(f, 'cyl', [3.0, 0.3 + 0.3 * ((t * 0.07) % 1), 0], [0.9, 0.5, 0.9], '#ff5a3c', { m: 'neon', a: 0.9 });
        for (var k = 0; k < 5; k++) { var u = (t * 0.7 + k * 0.2) % 1; pen.part(f, 'sph', [Math.sin(k * 2.4) * 0.5, 0.5 + u * 1.2, Math.cos(k * 2.4) * 0.5], [0.22, 0.22, 0.22], '#eaffd8', { m: 'neon', a: 0.8 }); }
        pen.part(f, 'sph', [2.0 + ((t * 0.5) % 1) * 1.0, 2.9 - ((t * 0.5) % 1) * 1.6, 0], [0.16, 0.2, 0.16], '#ff5a3c', NEON);
      } };
    });

    // ------------------------------------------------- lockers and kitchens
    /* Jumpsuits back from the wash, going round on a rail. */
    reg('lair_jumpsuits', function (spec) {
      var loop = spec.pts.concat([spec.pts[0]]), len = W.pathLength(loop);
      return { radius: 30, draw: function (pen, t) {
        for (var i = 0; i < 12; i++) {
          var q = W.along(loop, ((t * 1.3 / len + i / 12) % 1)), c = ['#f57c1f', '#12a39c', '#ffc52e'][i % 3], f = child(frame([q[0], q[1], q[2]], q[3] + PI / 2, 1), [0, 0, 0], 0, 0, Math.sin(t * 1.7 + i) * 0.07);
          pen.part(f, 'cyl', [0, -0.25, 0], [0.08, 0.5, 0.08], '#c3ccd4', METAL); pen.part(f, 'box', [0, -0.52, 0], [1.7, 0.1, 0.12], '#c3ccd4', METAL);
          pen.part(f, 'rbox', [0, -1.45, 0], [1.9, 1.8, 0.6], c); pen.part(f, 'rbox', [-1.12, -1.35, 0], [0.5, 1.6, 0.5], c, { rz: -0.14 }); pen.part(f, 'rbox', [1.12, -1.35, 0], [0.5, 1.6, 0.5], c, { rz: 0.14 });
          pen.part(f, 'rbox', [-0.48, -3.2, 0], [0.84, 2.0, 0.56], c); pen.part(f, 'rbox', [0.48, -3.2, 0], [0.84, 2.0, 0.56], c); pen.part(f, 'box', [0, -2.3, 0.02], [1.94, 0.22, 0.64], '#3b4350');
          if (pen.near) pen.part(f, 'cyl', [0.45, -1.1, 0.31], [0.5, 0.05, 0.5], '#f6f2ea', { rx: PI / 2 });
        }
      } };
    });
    reg('lair_trays', function (spec) {
      var c = ['#f57c1f', '#12a39c', '#ffc52e'];
      return { radius: 14, draw: function (pen, t) {
        for (var i = 0; i < 5; i++) {
          var u = (t * 0.06 + i / 5) % 1, f = frame([spec.p[0] - spec.w / 2 + 1 + u * (spec.w - 2), spec.p[1], spec.p[2]], 0, Math.min(1, u * 8, (1 - u) * 8));
          pen.part(f, 'rbox', [0, 0.1, 0], [1.5, 0.14, 1.7], c[i % 3]); pen.part(f, 'cyl', [0, 0.2, -0.2], [1.0, 0.1, 1.0], '#f6f2ea'); pen.part(f, 'sph', [0, 0.34, -0.2], [0.7, 0.4, 0.7], i % 2 ? '#7be04a' : '#e8a050'); pen.part(f, 'cyl', [0.5, 0.35, 0.55], [0.3, 0.4, 0.3], '#ff5a3c');
        }
      } };
    });

    // -------------------------------------------------------------- the plant
    reg('lair_lava', function (spec) {
      var w = spec.w, h = spec.h;
      return { radius: 40, draw: function (pen, t) {
        var f = frame(spec.p, 0, 1), i, n = 16;
        for (i = 0; i < n; i++) {
          var x = (i + 0.5) / n * w - w / 2, sp = 0.5 + hash(i) * 0.7, k;
          for (k = 0; k < 3; k++) { var u = (t * sp * 0.3 + k / 3 + hash(i * 3)) % 1, l = 1.4 + hash(i + k * 5) * 2.2; pen.part(f, 'rbox', [x + Math.sin(t * 0.6 + i) * 0.2, h * (1 - u), (i % 3) * 0.3], [w / n * (0.7 + hash(i + k) * 0.5), l, 0.5], ['#ffd24a', '#ff7a2a', '#ff4a20'][(i + k) % 3], { m: 'neon', a: Math.min(1, u * 6, (1 - u) * 6) * 0.95 }); }
        }
        for (i = 0; i < 6; i++) { var b = (t * 0.23 + hash(i * 9)) % 1, s = 1.4 + hash(i) * 1.6; pen.part(f, 'sph', [(hash(i * 5 + Math.floor(t * 0.23 + hash(i * 9))) - 0.5) * w * 0.9, 0.4 + b * 0.9, 0.9], [s * b, s * b * 0.8, 0.8], '#ffd24a', { m: 'neon', a: b < 0.9 ? 0.95 : 0.2 }); }
      } };
    });
    reg('lair_flywheel', function (spec) {
      var r = spec.r || 4;
      return { radius: 14, draw: function (pen, t) {
        var f = child(frame(spec.p, 0, 1), [0, 0, 0], 0, 0, PI / 2), a = child(f, [0, 0, 0], 0, t * 2.4, 0), k;
        pen.part(a, 'torus', [0, 0, 0], [r * 2.3, 4.0, r * 2.3], '#3b4350', METAL); pen.part(a, 'torus', [0, 0.3, 0], [r * 1.9, 1.6, r * 1.9], '#ffc52e', METAL); pen.part(a, 'cyl', [0, 0, 0], [1.9, 1.3, 1.9], '#f57c1f');
        for (k = 0; k < 6; k++) pen.part(child(a, [0, 0, 0], 0, k * PI / 3, 0), 'box', [r * 0.48, 0, 0], [r * 0.9, 0.34, 0.5], k % 2 ? '#c3ccd4' : '#f57c1f', METAL);
        var cr = [spec.p[0] - 0.9, spec.p[1] + Math.cos(t * 2.4) * 2.0, spec.p[2] + Math.sin(t * 2.4) * 2.0], pz = spec.p[2] - 0.0;
        pen.rod(cr, [spec.p[0] - 0.9, 1.0 + Math.cos(t * 2.4) * 0.6, pz - 4.0 + Math.sin(t * 2.4) * 0.5], 0.4, '#c3ccd4', METAL); pen.part(frame(cr, 0, 1), 'cyl', [0, 0, 0], [0.8, 0.5, 0.8], '#ffc52e', { m: 'metal', rz: PI / 2 });
        pen.part(frame([spec.p[0] - 0.9, 0.9, pz - 4.0], 0, 1), 'box', [0, 0, 0], [1.2, 1.8, 1.4], '#12a39c');
      } };
    });
    reg('lair_valve', function (spec) {
      return { radius: 10, draw: function (pen, t) {
        var c = (t * 0.2 + spec.seed * 0.37) % 1, a = Math.floor(t * 0.2 + spec.seed * 0.37) * 2.4 + smooth(c * 3) * 2.4, f = child(frame(spec.p, spec.yaw || 0, spec.r || 1), [0, 0, 0], PI / 2, 0, 0), g = child(f, [0, 0, 0], 0, a, 0);
        pen.part(g, 'torus', [0, 0, 0], [2.3, 1.1, 2.3], '#d8322e', METAL); for (var k = 0; k < 3; k++) pen.part(child(g, [0, 0, 0], 0, k * PI / 3, 0), 'box', [0, 0, 0], [1.7, 0.14, 0.18], '#d8322e', METAL); pen.part(f, 'cyl', [0, -0.2, 0], [0.3, 0.5, 0.3], '#3b4350');
      } };
    });

    // -------------------------------------------------------------- reception
    /* A present that is ticking.  Every so often it gets it over with. */
    reg('lair_gift', function (spec, ctx) {
      return { radius: 10, draw: function (pen, t) {
        var c = t % 13, out = c > 10 ? Math.max(0, Math.sin((c - 10) / 3 * PI)) : 0, beat = Math.pow(Math.max(0, Math.sin(t * PI * 2)), 8), f = frame(spec.p, 0, 1);
        var lid = child(f, [0, 0.06 + beat * 0.06 * (1 - out), -1.1], -out * 1.5, 0, 0); pen.part(lid, 'box', [0, 0.16, 1.1], [2.4, 0.34, 2.4], '#ffc52e'); pen.part(lid, 'box', [0, 0.18, 1.1], [0.4, 0.38, 2.44], '#f57c1f'); pen.part(lid, 'bowtie', [0, 0.6, 1.1], [1.5, 0.9, 0.5], '#f57c1f');
        if (out > 0.02) { for (var k = 0; k < 6; k++) pen.part(f, 'torus', [Math.sin(t * 9 + k) * 0.06, k * 0.5 * out, 0], [1.1, 0.5, 1.1], '#c3ccd4', METAL); pen.part(child(f, [0, 3.1 * out, 0], 0.3, t * 1.2, Math.sin(t * 6) * 0.3), 'rbox', [0, 0.5, 0], [1.3, 1.3, 1.5], '#fbf7ee'); pen.part(child(f, [0, 3.1 * out, 0], 0.3, t * 1.2, Math.sin(t * 6) * 0.3), 'box', [0, 0.5, 0.77], [0.6, 0.5, 0.06], PINK); }
      } };
    });
    reg('lair_scanner', function (spec, ctx) {
      var last = 0;
      return { radius: 16, draw: function (pen, t) {
        var f = frame(spec.p, 0, 1), y = spec.h * (0.5 + 0.46 * Math.sin(t * 1.6)), who = nearest(ctx, [spec.p[0], spec.p[1], spec.p[2]], 4.4), c = who ? '#ff3a2a' : '#5cf0a0';
        pen.part(f, 'box', [0, y, 0], [spec.w, 0.14, 0.5], c, NEON); pen.part(f, 'box', [0, y, 0], [spec.w, 0.9, 0.3], c, { m: 'neon', a: 0.16 });
        for (var s = -1; s <= 1; s += 2) pen.part(f, 'sph', [s * 4.2, spec.h + 2.1, 0.5], [0.9, 0.9, 0.9], who && Math.sin(t * 16) > 0 ? '#ffffff' : c, NEON);
        if (who && t - last > 1.6 && ctx.sound) { last = t; ctx.sound('wd_lair_beep', spec.p, 0.5); }
      } };
    });
    reg('lair_flash', function (spec) {
      return { radius: 10, draw: function (pen, t) { var c = t % 7, k = c < 0.16 || (c > 0.6 && c < 0.72) ? 1 : 0; pen.part(frame(spec.p, 0, 1), 'box', [0, 0, 0], [1.6, 0.7, 0.2], k ? '#ffffff' : '#8a949c', k ? NEON : null); if (k) pen.part(frame(spec.p, 0, 1), 'sph', [0, 0, -0.6], [7, 6, 5], '#ffffff', { m: 'neon', a: 0.3 }); } };
    });
    reg('lair_slides', function (spec, ctx) {
      var S = ['lair_swimmers', 'lair_moonbase', 'lair_mice', 'lair_plan2', 'lair_catframe', 'lair_testcard'];
      return { radius: 24, draw: function (pen, t) {
        var k = Math.floor(t / 5), c = t % 5, f = frame(spec.p, spec.yaw || 0, 1), slip = c < 0.25 ? (0.25 - c) * 4 : 0;
        pen.part(f, 'box', [0, 0, 0], [spec.w, spec.h, 0.06], '#fff6e0', NEON); if (c > 0.12) pen.part(f, 'box', [0, slip * spec.h, 0.05], [spec.w - 0.6, spec.h - 0.5, 0.05], '#ffffff', { dec: alarm(ctx) ? 'lair_catframe' : S[k % S.length] });
        pen.part(child(f, [0, -2.2, 6.0], PI / 2 - 0.2, 0, 0), 'cone', [0, 0, 0], [spec.w * 0.9, 11.4, spec.h * 0.8], '#fff6e0', { m: 'neon', a: 0.05 });
      } };
    });

    // --------------------------------------------------------------- fires
    var flames = function (pen, p, t, s, n, r, hue) {
      for (var i = 0; i < n; i++) {
        var a = i * 2.4, rr = r * (0.3 + 0.7 * hash(i)), k = 0.7 + 0.3 * Math.sin(t * (7 + i) + i * 2), h = s * (1.1 + hash(i * 3) * 1.1) * k;
        pen.part(frame([p[0] + Math.sin(a) * rr, p[1], p[2] + Math.cos(a) * rr], t * 0.3 + i, 1), 'cone', [Math.sin(t * 5 + i) * 0.08, h / 2, 0], [s * 0.7, h, s * 0.7], i % 3 === 0 ? '#ffd24a' : (i % 3 === 1 ? '#ff8a2a' : (hue || '#ff5a2a')), { m: 'neon', a: 0.9 });
      }
      if (pen.near) for (i = 0; i < 4; i++) { var u = (t * 0.6 + i * 0.25) % 1; pen.part(frame([p[0] + Math.sin(i * 2 + t) * r * 0.7, p[1] + u * s * 4, p[2] + Math.cos(i * 3 + t) * r * 0.7], 0, 1), 'box', [0, 0, 0], [0.12, 0.12, 0.12], '#ffd24a', { m: 'neon', a: 1 - u }); }
    };
    reg('lair_fire', function (spec) { return { radius: 14, draw: function (pen, t) { flames(pen, spec.p, t, spec.s || 1.3, 9, 1.7); } }; });
    reg('lair_torch', function (spec) { return { radius: 14, draw: function (pen, t) { flames(pen, spec.p, t + spec.seed, 1.0, 5, 0.5); } }; });
    /* The hearth in the west wall: two slabs of brick that slide apart for
       whoever comes close enough to doubt it, a fire that is only light. */
    reg('lair_hearth', function (spec, ctx) {
      var open = 0;
      return { radius: 20, update: function (dt) { var w = nearest(ctx, [spec.p[0], spec.p[1], spec.p[2]], 8.5) ? 1 : 0; open = Rigs.approach(open, w, 3.2, dt); }, draw: function (pen, t) {
        var f = frame(spec.p, spec.yaw || 0, 1), w = spec.w, s, k, j;
        for (s = -1; s <= 1; s += 2) {
          var g = child(f, [s * (w * 0.25 + open * w * 0.47), 4.2, -0.5], 0, 0, 0), ww = w * 0.5 * (1 - open * 0.9);
          if (ww > 0.1) { pen.part(g, 'box', [0, 0, 0], [ww, 8.4, 0.5], '#6a3a34'); for (k = 0; k < 7; k++) pen.part(g, 'box', [0, -3.6 + k * 1.2, 0.27], [ww - 0.1, 0.1, 0.04], '#8e5a4c'); for (j = 0; j < 3; j++) pen.part(g, 'box', [(j - 1) * ww * 0.3, -3.0 + j * 2.4, 0.28], [0.1, 1.1, 0.04], '#8e5a4c'); }
          flames(pen, point(f, [s * (w * 0.2 + open * w * 0.24), 0.1, 0.5]), t + s, 1.2 - open * 0.5, 5, 0.8);
        }
        pen.part(f, 'box', [0, 0.08, 0.5], [w, 0.12, 1.4], '#ff8a3a', { m: 'neon', a: 0.35 });
      } };
    });
    reg('lair_record', function (spec) {
      return { radius: 10, draw: function (pen, t) {
        var f = frame(spec.p, t * 3.4, 1); pen.part(f, 'cyl', [0, 0, 0], [1.7, 0.08, 1.7], '#16181d'); pen.part(f, 'cyl', [0, 0.05, 0], [0.6, 0.05, 0.6], '#f57c1f'); pen.part(f, 'box', [0.5, 0.05, 0], [0.5, 0.05, 0.1], '#5a6470'); pen.part(frame(spec.p, 0.5, 1), 'box', [0.9, 0.16, -0.2], [0.1, 0.1, 1.4], '#c3ccd4', METAL);
        for (var k = 0; k < 3; k++) { var u = (t * 0.25 + k / 3) % 1; pen.part(frame([spec.p[0] + Math.sin(t + k * 2) * 0.7, spec.p[1] + 1 + u * 4, spec.p[2]], 0, 1), 'sph', [0, 0, 0], [0.34, 0.26, 0.2], ['#f57c1f', '#12a39c', '#ff8fb0'][k], { a: 1 - u }); pen.part(frame([spec.p[0] + Math.sin(t + k * 2) * 0.7, spec.p[1] + 1 + u * 4, spec.p[2]], 0, 1), 'box', [0.15, 0.4, 0], [0.06, 0.8, 0.06], ['#f57c1f', '#12a39c', '#ff8fb0'][k], { a: 1 - u }); }
      } };
    });

    // ---------------------------------------------------- the conference hall
    /* Number Six raises a hand.  Number Six goes up, and, in due course,
       comes down again. */
    reg('lair_ejector', function (spec, ctx) {
      var heard = 0;
      return { radius: 40, draw: function (pen, t) {
        var n = Math.floor(t / 24), c = t - n * 24, y = 0, fly = c > 13 && c < 23, tilt = 0;
        if (c > 13 && c < 14.2) { var u = (c - 13) / 1.2; y = 19 * (1 - (1 - u) * (1 - u)); tilt = u * 0.5; } else if (c >= 14.2 && c < 23) { var d = (c - 14.2) / 8.8; y = 19 * (1 - d); tilt = Math.sin(t * 1.6) * 0.2 * (1 - d) ; }
        if (c > 13 && t - heard > 15 && ctx.sound) { heard = t; ctx.sound('wd_lair_boing', spec.p, 0.8); }
        var f = child(frame([spec.p[0], spec.p[1] + y, spec.p[2]], spec.yaw || 0, 1), [0, 0, 0], tilt * 0.4, 0, tilt), o = '#e8502a', k;
        pen.part(f, 'cyl', [0, 0.1, 0], [1.9, 0.18, 1.9], '#c3ccd4', METAL); pen.part(f, 'cyl', [0, 0.8, 0], [0.4, 1.2, 0.4], '#c3ccd4', METAL); pen.part(f, 'rbox', [0, 1.62, 0], [2.3, 0.55, 2.2], o); pen.part(f, 'rbox', [0, 3.6, -0.95], [2.3, 3.6, 0.5], o);
        pen.part(f, 'box', [0, 4.4, -1.24], [1.1, 1.1, 0.1], '#f6f2ea'); digit(pen, child(f, [0, 4.4, -1.32], 0, PI, 0), 0, 0, 0.8, 6, '#23252c');
        var look = CHIEFS[(n * 5 + 2) % 8], sy = spec.top - spec.seat - 0.37, up = smooth((c - 9) * 1.4) * (c < 13 ? 1 : 0);
        person(pen, f, mix(pose('idle', t, 6), look, fly ? { aimL: [1.6, 2.6, 0.4], aimR: [-1.6, 2.6, 0.4], nod: -0.2 } : { aimL: grip(1, 0.5, sy), aimR: up > 0.05 ? [-0.9, 1.2 + up * 2.3, 0.7] : grip(-1, -0.45, sy), nod: 0.05 }, { sit: 'chair', seat: spec.seat, t: t }));
        if (c > 11.6 && c < 13) pen.part(frame(spec.p, 0, 1), 'cyl', [0, 0.1, 0], [3.0, 0.1, 3.0], '#ff3a2a', { m: 'neon', a: Math.sin(t * 20) > 0 ? 0.9 : 0.2 });
        if (c >= 14 && c < 23.2) { var open = smooth((c - 14) * 2) * smooth((23.2 - c) * 1.5), P = child(f, [0, 9.4, 0], 0, 0, 0); pen.part(P, 'hemi', [0, 0, 0], [7 * open + 0.3, 3.0 * open + 0.2, 7 * open + 0.3], '#f57c1f'); pen.part(P, 'torus', [0, -1.4 * open, 0], [7.4 * open + 0.3, 0.6, 7.4 * open + 0.3], '#f6f2ea'); for (k = 0; k < 4; k++) { var a = k * PI / 2 + 0.78; pen.rod(point(P, [Math.sin(a) * 3.2 * open, -1.4 * open, Math.cos(a) * 3.2 * open]), point(f, [Math.sin(a) * 0.8, 4.4, Math.cos(a) * 0.5 - 0.5]), 0.05, '#f6f2ea'); } }
        if (c > 12.9 && c < 15) W.puff(pen, spec.p, t, { n: 8, rise: 5, spread: 2.2, size: 1.8, a: 0.6 * (1 - (c - 12.9) / 2.1) });
        if (!fly) pen.part(frame(spec.p, 0, 1), 'torus', [0, 0.05, 0], [3.4, 0.3, 3.4], '#ffc52e', NEON);
      } };
    });
    reg('lair_map', function (spec, ctx) {
      var w = spec.w, h = spec.h, C = []; for (var i = 0; i < 16; i++) C.push([(hash(i * 2.7) - 0.5) * w * 0.84, (hash(i * 4.1) - 0.32) * h * 0.66]);
      return { radius: 50, draw: function (pen, t) {
        var f = frame(spec.p, 0, 1), hot = alarm(ctx), k;
        for (k = 0; k < C.length; k++) { var on = Math.sin(t * (1.2 + hash(k)) + k) > -0.3, c = hot ? '#ff3a2a' : ['#ff5a3c', '#ffc52e', '#7fffd8'][k % 3], r = (t * 0.7 + k * 0.19) % 1; pen.part(f, 'cyl', [C[k][0], C[k][1], 0.04], [0.5, 0.06, 0.5], on ? c : '#3a4a50', { m: on ? 'neon' : undefined, rx: PI / 2 }); pen.part(f, 'torus', [C[k][0], C[k][1], 0.05], [0.6 + r * 2.4, 0.2, 0.6 + r * 2.4], c, { m: 'neon', a: 0.8 * (1 - r), rx: PI / 2 }); }
        // what is on its way from where to where
        for (k = 0; k < 4; k++) { var a = C[(k * 3 + Math.floor(t / 8)) % 16], b = C[(k * 5 + 7 + Math.floor(t / 8)) % 16], u = (t % 8) / 8; for (var j = 0; j < 9; j++) { var v = j / 9; if (v > u) break; pen.part(f, 'box', [a[0] + (b[0] - a[0]) * v, a[1] + (b[1] - a[1]) * v + Math.sin(v * PI) * 1.5, 0.07], [0.3, 0.14, 0.05], '#ffe6ae', NEON); } }
        var q = Math.floor(t / 4), m = smooth((t % 4) * 0.9), A = C[q % 16], B = C[(q + 5) % 16], x = A[0] + (B[0] - A[0]) * m, y = A[1] + (B[1] - A[1]) * m;
        pen.part(f, 'box', [x, 0, 0.09], [0.1, h, 0.04], '#ff5a3c', { m: 'neon', a: 0.7 }); pen.part(f, 'box', [0, y, 0.09], [w, 0.1, 0.04], '#ff5a3c', { m: 'neon', a: 0.7 }); pen.part(f, 'torus', [x, y, 0.1], [2.4, 0.5, 2.4], '#ff5a3c', { m: 'neon', rx: PI / 2 });
      } };
    });
    /* The portrait's eyes. */
    reg('lair_eyes', function (spec, ctx) {
      return { radius: 30, draw: function (pen, t) { var f = frame(spec.p, spec.yaw || 0, 1), g = gaze(f, eyeOf(ctx)); for (var s = -1; s <= 1; s += 2) pen.part(f, 'cyl', [s * 1.32 + g[0] * 0.42, g[1] * 0.2, 0], [0.56, 0.06, 0.56], alarm(ctx) ? '#ff3a2a' : '#ffe6ae', { m: 'neon', rx: PI / 2 }); } };
    });

    // --------------------------------------------------------------- gadgets
    reg('lair_gadget', function (spec) {
      return { radius: 8, draw: function (pen, t) {
        var f = frame([spec.p[0], spec.p[1] + Math.sin(t * 1.3 + spec.seed) * 0.12, spec.p[2]], t * 0.8 + spec.seed, 1), k;
        if (spec.what === 'pen') { var g = child(f, [0, 0.2, 0], 0, 0, 0.9); pen.part(g, 'cyl', [0, 0, 0], [0.4, 2.2, 0.4], '#23252c'); pen.part(g, 'cyl', [0, 0.5, 0], [0.44, 0.24, 0.44], '#ffc52e', METAL); pen.part(g, 'cone', [0, -1.35, 0], [0.36, 0.6, 0.36], '#ffc52e', { m: 'metal', rx: PI }); pen.part(g, 'cyl', [0, 1.25, 0], [0.18, 0.4, 0.18], '#ff3a2a', NEON); k = (t * 2) % 1; pen.part(g, 'sparkle', [0, 1.6, 0], [1.1 * k, 1.1 * k, 0.1], '#ffe6ae', { m: 'neon', a: 1 - k }); }
        else if (spec.what === 'bowler') { var b = child(f, [0, 0, 0], 0.2, t * 5, 0); pen.part(b, 'hemi', [0, 0.4, 0], [1.7, 1.2, 1.7], '#23252c'); pen.part(b, 'cyl', [0, -0.1, 0], [2.9, 0.1, 2.7], '#23252c'); pen.part(b, 'torus', [0, -0.1, 0], [3.4, 0.24, 3.2], '#dfe6ea', METAL); pen.part(b, 'cyl', [0, 0.06, 0], [1.74, 0.26, 1.74], '#d8322e'); }
        else if (spec.what === 'shoe') { pen.part(f, 'rbox', [0, -0.3, 0.2], [0.9, 0.7, 2.3], '#5f3a22'); pen.part(f, 'rbox', [0, 0.2, -0.5], [0.86, 0.8, 1.0], '#5f3a22'); pen.part(f, 'box', [0, -0.72, 0.1], [0.96, 0.16, 2.4], '#23252c'); pen.part(f, 'cyl', [0, 0.08, 0.55], [0.7, 0.12, 0.7], '#f6f2ea'); for (k = 0; k < 8; k++) pen.part(f, 'sph', [Math.sin(k * 0.785) * 0.24, 0.15, 0.55 + Math.cos(k * 0.785) * 0.24], [0.1, 0.06, 0.1], '#23252c'); pen.part(f, 'cyl', [0.2, 1.1, -0.8], [0.05, 1.3, 0.05], '#dfe6ea', METAL); k = (t * 1.5) % 1; pen.part(f, 'torus', [0.2, 1.8, -0.8], [0.5 + k * 1.6, 0.2, 0.5 + k * 1.6], '#7fffd8', { m: 'neon', a: 1 - k }); }
        else { var p = child(f, [0, 0, 0], 0, 0, 0.5); pen.part(p, 'rbox', [0, -0.2, 0], [1.0, 2.2, 0.5], '#f6f2ea'); pen.part(p, 'box', [0, -0.2, 0], [1.02, 0.6, 0.52], '#d8322e'); pen.part(p, 'cyl', [0, 1.1, 0], [0.5, 0.5, 0.5], '#d8322e'); pen.rod(point(p, [0, 1.35, 0]), point(p, [0.3 + Math.sin(t * 2) * 0.1, 2.0, 0]), 0.06, '#8c5a34'); pen.part(frame(point(p, [0.3 + Math.sin(t * 2) * 0.1, 2.0, 0]), t * 8, 1), 'sparkle', [0, 0, 0], [0.9, 0.9, 0.1], '#ffc52e', NEON); }
      } };
    });
    reg('lair_targets', function (spec) {
      return { radius: 24, draw: function (pen, t) {
        spec.lanes.forEach(function (x, i) {
          var c = (t * 0.16 + i * 0.37) % 1, u = c < 0.5 ? c * 2 : 2 - c * 2, z = spec.p[2] + spec.near + (spec.far - spec.near) * smooth(u), f = child(frame([spec.p[0] + x, spec.p[1] + 9.0, z], 0, 1), [0, 0, 0], Math.sin(t * 3 + i) * 0.06, 0, 0);
          pen.part(f, 'box', [0, -4.4, 0], [2.2, 4.4, 0.12], '#ffffff', { dec: 'lair_target' }); pen.rod(point(f, [-0.7, -2.2, 0]), [spec.p[0] + x - 0.7, spec.p[1] + 12.6, z], 0.06, '#c3ccd4'); pen.rod(point(f, [0.7, -2.2, 0]), [spec.p[0] + x + 0.7, spec.p[1] + 12.6, z], 0.06, '#c3ccd4');
          pen.part(frame([spec.p[0] + x, spec.p[1] + 12.7, spec.p[2] + (spec.near + spec.far) / 2], 0, 1), 'box', [0, 0, 0], [0.2, 0.2, spec.near - spec.far + 1], '#3b4350');
        });
      } };
    });
    reg('lair_jetpack', function (spec) {
      return { radius: 20, draw: function (pen, t) {
        var h = 2.6 + Math.sin(t * 0.9) * 1.2 + Math.sin(t * 2.3) * 0.3, f = child(frame([spec.p[0] + Math.sin(t * 0.7) * 1.1, spec.p[1] + h, spec.p[2] + Math.cos(t * 0.53) * 0.9], Math.sin(t * 0.23) * 1.2, 1), [0, 0, 0], 0.14 + Math.sin(t * 1.1) * 0.1, 0, Math.sin(t * 1.7) * 0.14), s;
        person(pen, f, mix(pose('idle', t, 3), { hat: 'hardhat', hatColour: '#ffc52e', kit: [{ k: 'vest', c: '#f57c1f' }], aimL: [1.3, 0.9 + Math.sin(t * 3) * 0.5, 0.9], aimR: [-1.3, 0.9 - Math.sin(t * 3.4) * 0.5, 0.9], ll: 0.2 + Math.sin(t * 4) * 0.2, rl: -0.1 + Math.sin(t * 4 + 2) * 0.2, lk: 0.5, rk: 0.4 }));
        for (s = -1; s <= 1; s += 2) { pen.part(f, 'cyl', [s * 0.5, 3.2, -0.9], [0.8, 2.0, 0.8], '#c3ccd4', METAL); pen.part(f, 'cone', [s * 0.5, 4.5, -0.9], [0.8, 0.6, 0.8], '#f57c1f'); pen.part(f, 'cone', [s * 0.5, 2.0 - 0.6, -0.9], [0.7, 1.6 + Math.sin(t * 31 + s) * 0.5, 0.7], '#ffc52e', { m: 'neon', rx: PI }); pen.part(f, 'cone', [s * 0.5, 1.8, -0.9], [0.4, 0.9, 0.4], '#ffffff', { m: 'neon', rx: PI }); }
        W.puff(pen, [spec.p[0], spec.p[1], spec.p[2]], t, { n: 6, rise: 1.6, spread: 3.2, size: 1.4, a: 0.4, rate: 0.6 }); pen.rod([spec.p[0], spec.p[1], spec.p[2]], point(f, [0, 2, 0]), 0.07, '#8c5a34');
      } };
    });

    // --------------------------------------------------------- the Twist Club
    var HUES = ['#ff5fa2', '#ffc52e', '#12d0c0', '#8a5ad8', '#ff7a2a', '#5cf0a0'];
    reg('lair_floor', function (spec, ctx) {
      return { radius: 20, draw: function (pen, t) {
        var b = Math.floor(t * 2.2), w = spec.w / spec.nx, d = spec.d / spec.nz, f = frame(spec.p, 0, 1), hot = alarm(ctx), fresh = 1 - (t * 2.2 % 1);
        for (var i = 0; i < spec.nx; i++) for (var j = 0; j < spec.nz; j++) {
          var k = (Math.floor(b / 8) % 3 === 0 ? i + j + b : (Math.floor(b / 8) % 3 === 1 ? Math.max(Math.abs(i - 4), Math.abs(j - 2.5) + 0.5 | 0) + b : Math.floor(hash(i * 7 + j * 13 + b) * 6))) % 6;
          pen.part(f, 'box', [(i + 0.5) * w - spec.w / 2, 0.03 + 0.01 * ((i + j) % 2), (j + 0.5) * d - spec.d / 2], [w - 0.16, 0.06, d - 0.16], hot ? ((i + j + b) % 2 ? '#d8322e' : '#5a0d14') : HUES[k], { m: 'neon', a: 0.72 + 0.27 * fresh });
        }
      } };
    });
    reg('lair_mirrorball', function (spec) {
      return { radius: 40, draw: function (pen, t) {
        var f = frame(spec.p, t * 0.5, 1), i; pen.part(f, 'sph', [0, 0, 0], [2.6, 2.6, 2.6], '#dfe6ea', METAL);
        for (i = 0; i < 30; i++) { var y = (i % 5 - 2) * 0.5, a = i * 1.047 + (i % 5) * 0.4, r = Math.sqrt(Math.max(0.05, 1.69 - y * y)); pen.part(child(f, [Math.sin(a) * r, y, Math.cos(a) * r], 0, a, 0), 'box', [0, 0, 0], [0.3, 0.3, 0.06], (i + Math.floor(t * 3)) % 4 ? '#f6fbff' : HUES[i % 6], NEON); }
        for (i = 0; i < 18; i++) { var an = t * 0.5 + i * 0.349 * 2, rr = 8 + (i % 4) * 4; pen.part(frame([spec.p[0] + Math.sin(an) * rr * 1.3, spec.p[1] - 10.0 + 0.0, spec.p[2] + Math.cos(an) * rr * 0.56], an, 1), 'cyl', [0, 0, 0], [1.3, 0.04, 0.9], HUES[i % 6], { m: 'neon', a: 0.35 }); }
      } };
    });
    /* Everybody is doing the twist. */
    reg('lair_dancer', function (spec, ctx) {
      var look = [CHIEFS[5], HENCH[0], CHIEFS[3], HENCH[1], CHIEFS[1]][spec.seed % 5];
      return { radius: 14, draw: function (pen, t) {
        var ph = t * 6.9 + spec.seed, s = Math.sin(ph), low = 0.5 + 0.5 * Math.sin(t * 0.6 + spec.seed * 1.7);
        person(pen, frame(spec.p, (spec.yaw || 0) + Math.sin(t * 0.37 + spec.seed) * 1.4, 1), mix(look, { twist: s * 0.55, sway: -s * 0.1, lean: 0.06 - low * 0.16, bob: -0.1 - low * 0.55, ll: -0.35 - low * 0.5, rl: -0.35 - low * 0.5, lk: 0.7 + low * 1.0, rk: 0.7 + low * 1.0, spread: 0.16, aimL: [1.1 - s * 0.5, 1.2, 1.3 + s * 0.4], aimR: [-1.1 - s * 0.5, 1.2, 1.3 - s * 0.4], nod: Math.sin(ph * 2) * 0.1, turn: -s * 0.3, t: t }));
      } };
    });

    // ------------------------------------------------------- the third floor
    /* The model of the volcano, and in it a rocket that does go up. */
    reg('lair_model', function (spec) {
      return { radius: 14, draw: function (pen, t) {
        var c = t % 14, h = c < 8 ? 0 : (c < 11 ? Math.pow((c - 8) / 3, 2) * 6.5 : 6.5 * (1 - smooth((c - 11) / 3))), f = frame([spec.p[0], spec.p[1] + h, spec.p[2]], 0, 1), k;
        pen.part(f, 'cyl', [0, 1.7, 0], [0.9, 2.6, 0.9], '#f6f2ea'); pen.part(f, 'cyl', [0, 1.2, 0], [0.94, 0.3, 0.94], '#f57c1f'); pen.part(f, 'hemi', [0, 3.4, 0], [0.9, 0.9, 0.9], '#f6f2ea'); pen.part(f, 'cone', [-0.26, 3.9, 0], [0.26, 0.4, 0.2], '#f6f2ea'); pen.part(f, 'cone', [0.26, 3.9, 0], [0.26, 0.4, 0.2], '#f6f2ea'); for (k = 0; k < 4; k++) pen.part(child(f, [0, 0.5, 0], 0, k * PI / 2, 0), 'box', [0.6, 0, 0], [0.5, 1.0, 0.1], '#f57c1f');
        if (c > 7.6 && c < 11.2) { pen.part(f, 'cone', [0, -0.5, 0], [0.7, 1.4, 0.7], '#ffc52e', { m: 'neon', rx: PI }); W.puff(pen, [spec.p[0], spec.p[1] + 0.4, spec.p[2]], t, { n: 6, rise: 1.6, spread: 1.6, size: 0.9, a: 0.5, rate: 0.8 }); }
        for (k = 0; k < 3; k++) { var a = t * 0.9 - k * 0.24; pen.part(frame([spec.p[0] + Math.sin(a) * 3.0, spec.p[1] + 2.75, spec.p[2] + Math.cos(a) * 2.6], a + PI / 2, 1), 'rbox', [0, 0, 0], [0.34, 0.36, 0.66], k ? '#f6f2ea' : '#f57c1f'); }
        for (k = 0; k < 6; k++) pen.part(frame([spec.p[0] + (k - 2.5) * 1.1, spec.p[1] + 0.9 + (k % 3) * 0.95, spec.p[2] + 4.4 - (k % 3) * 0.66], 0, 1), 'box', [0, 0, 0], [0.24, 0.24, 0.1], Math.sin(t * 2 + k) > -0.4 ? '#ffe6ae' : '#5a4a3a', NEON);
      } };
    });
    /* Overhead in Phase Two: what will fly there, on strings. */
    reg('lair_mobile', function (spec) {
      return { radius: 20, draw: function (pen, t) {
        var top = frame(spec.p, t * 0.12, 1), k; pen.part(top, 'cyl', [0, -0.9, 0], [0.1, 1.8, 0.1], '#c3ccd4', METAL);
        for (k = 0; k < 5; k++) {
          var arm = child(top, [0, -1.8, 0], 0, k * TAU / 5, Math.sin(t * 0.5 + k) * 0.06), L = 7.5 + (k % 2) * 2.5; pen.part(arm, 'box', [L / 2, 0, 0], [L, 0.08, 0.08], '#c3ccd4', METAL);
          var d = 1.4 + (k % 3) * 0.6, e = child(arm, [L, -d, 0], 0, -t * 0.4 + k, 0); pen.part(arm, 'box', [L, -d / 2, 0], [0.04, d, 0.04], '#dfe6ea');
          if (k === 0) { pen.part(e, 'sph', [0, -1.1, 0], [2.4, 2.4, 2.4], '#e8d8a8'); pen.part(e, 'torus', [0, -1.1, 0], [4.6, 0.5, 4.6], '#f57c1f', { rx: 0.35 }); }
          else if (k === 1) { pen.part(e, 'cyl', [0, -0.6, 0], [0.8, 2.4, 0.8], '#f6f2ea', { rx: PI / 2 }); pen.part(e, 'cone', [0, -0.6, 1.6], [0.8, 0.9, 0.8], '#ff5a3c', { rx: PI / 2 }); pen.part(e, 'box', [0, -0.6, -0.8], [2.4, 0.1, 0.8], '#ff5a3c'); }
          else if (k === 2) { pen.part(e, 'sph', [0, -0.8, 0], [1.8, 1.8, 1.8], '#c9ccd2'); pen.part(e, 'cyl', [0.5, -0.5, 0.65], [0.5, 0.1, 0.5], '#9aa0aa', { rx: 1.2 }); }
          else if (k === 3) { pen.part(e, 'sph', [0, -0.5, 0], [0.9, 0.9, 0.9], '#dfe6ea', METAL); for (var j = 0; j < 4; j++) pen.part(child(e, [0, -0.5, 0], 0.6, j * PI / 2, 0), 'cyl', [0, 0, -1.0], [0.06, 1.8, 0.06], '#dfe6ea', { m: 'metal', rx: PI / 2 }); }
          else { pen.part(e, 'hemi', [0, -0.5, 0], [1.2, 0.7, 1.2], '#7fe4dc', { m: 'glass', a: 0.8 }); pen.part(e, 'cyl', [0, -0.9, 0], [2.6, 0.3, 2.6], '#12a39c', METAL); for (j = 0; j < 6; j++) pen.part(e, 'sph', [Math.sin(j * 1.05 + t) * 1.1, -1.05, Math.cos(j * 1.05 + t) * 1.1], [0.26, 0.2, 0.26], '#ffc52e', NEON); }
        }
      } };
    });
    /* The bedroom's sunset: a lamp, a slot, a boat on a string. */
    reg('lair_sun', function (spec) {
      return { radius: 30, draw: function (pen, t) {
        var f = frame(spec.p, spec.yaw || 0, 1), r = spec.r, k;
        for (k = 0; k < 6; k++) { var y = -((t * 0.16 + k) % 6) * r / 6, hw = Math.sqrt(Math.max(0, r * r - y * y)); pen.part(f, 'box', [0, y - 0.2, 0.02], [hw * 2, 0.16 + (-y / r) * 0.6, 0.05], '#ff6a3a', NEON); }
        var x = ((t * 0.045) % 1 - 0.5) * r * 1.5, b = child(f, [x, -r * 0.34, 0.12], 0, 0, Math.sin(t * 0.9) * 0.05); pen.part(b, 'box', [0, 0, 0], [1.5, 0.3, 0.05], '#8e2f4f'); pen.part(b, 'box', [0.1, 0.9, 0], [0.08, 1.5, 0.05], '#8e2f4f'); pen.part(b, 'tri', [0.5, 0.95, 0], [0.8, 1.3, 0.2], '#f6f2ea');
        for (k = 0; k < 3; k++) { var u = ((t * 0.06 + k * 0.31) % 1 - 0.5) * r * 1.3, w = Math.sin(t * 5 + k) * 0.3; var g = child(f, [u, r * 0.42 + k * 0.5, 0.12], 0, 0, 0); pen.part(g, 'box', [-0.3, 0, 0], [0.66, 0.1, 0.04], '#8e2f4f', { rz: 0.3 + w }); pen.part(g, 'box', [0.3, 0, 0], [0.66, 0.1, 0.04], '#8e2f4f', { rz: -0.3 - w }); }
      } };
    });
    reg('lair_beads', function (spec, ctx) {
      var part = 0;
      return { radius: 16, update: function (dt) { part = Rigs.approach(part, nearest(ctx, [spec.p[0], spec.p[1] - 8, spec.p[2]], 5) ? 1 : 0, 4, dt); }, draw: function (pen, t) {
        var f = frame(spec.p, spec.yaw || 0, 1), n = 13, cols = ['#ffc52e', '#ff5a3c', '#12a39c', '#ff8fb0'];
        for (var i = 0; i < n; i++) { var u = (i + 0.5) / n - 0.5, s = u < 0 ? -1 : 1, x = u * spec.w + s * part * (spec.w * 0.5 - Math.abs(u) * spec.w) * 0.7, g = child(f, [x, 0, 0], 0, 0, Math.sin(t * 1.2 + i * 0.7) * 0.02 + s * part * 0.05); pen.part(g, 'box', [0, -spec.h / 2, 0], [0.04, spec.h, 0.04], '#f6f2ea'); for (var k = 0; k < 7; k++) pen.part(g, 'box', [0, -0.6 - k * spec.h / 7.2, 0], [0.24, 0.5, 0.24], cols[(i + k) % 4]); }
      } };
    });
    reg('lair_pool', function (spec) {
      return { radius: 30, draw: function (pen, t) {
        for (var i = 0; i < 16; i++) { var x = (hash(i * 1.7) - 0.5) * (spec.w - 3), z = (hash(i * 2.9) - 0.5) * (spec.d - 2), u = (t * 0.3 + hash(i)) % 1; pen.part(frame([spec.p[0] + x + Math.sin(t * 0.5 + i) * 0.8, spec.p[1], spec.p[2] + z], 0.3 * Math.sin(i), 1), 'box', [0, 0, 0], [2.6 * Math.sin(u * PI), 0.03, 0.14], '#ffffff', { m: 'neon', a: 0.6 * Math.sin(u * PI) }); }
      } };
    });
    /* Doctor Morrow, at the organ.  No face, as ever; a cape. */
    reg('lair_organist', function (spec, ctx) {
      var look = { kit: [{ k: 'scarf', c: '#23252c' }] };
      return { radius: 20, draw: function (pen, t) {
        var f = frame(spec.p, spec.yaw || 0, 1), sy = spec.top - spec.seat - 0.37, big = Math.max(0, Math.sin(t * 0.45)) * (t % 14 > 9 ? 1 : 0), fast = alarm(ctx) ? 17 : 10;
        pen.part(f, 'box', [0, spec.seat - 0.14, -0.1], [3.6, 0.28, 1.5], '#8e2f4f'); pen.part(f, 'box', [0, (spec.seat - 0.28) / 2, -0.1], [3.0, spec.seat - 0.28, 1.0], '#3a2246');
        var fr = person(pen, f, mix(pose('idle', t, 1), look, { sit: 'chair', seat: spec.seat, lean: 0.16 + Math.sin(t * 1.7) * 0.06 - big * 0.3, nod: 0.3 - big * 0.6, sway: Math.sin(t * 1.1) * 0.1, aimL: grip(1, 0.5 + Math.sin(t * 2.1) * 0.5, sy + Math.max(0, Math.sin(t * fast)) * 0.16 + big * 2.0, 0.1), aimR: grip(-1, -0.5 + Math.sin(t * 1.7 + 1) * 0.5, sy + Math.max(0, Math.cos(t * fast)) * 0.16, 0.1), t: t }));
        if (fr) { pen.part(fr.trunk, 'cape', [0, 0.35, -0.95], [3.0, 3.5, 1.3], '#8e2f4f', { rx: 0.1 + Math.sin(t * 1.3) * 0.05 }); pen.part(fr.trunk, 'rbox', [0, 1.95, -0.1], [2.2, 0.5, 1.3], '#ffc52e'); pen.part(fr.head, 'torus', [0.34, 0.8, 0.74], [0.8, 0.3, 0.8], '#ffc52e', { m: 'metal', rx: PI / 2 }); }
      } };
    });
    reg('lair_pipes', function (spec, ctx) {
      var heard = 0;
      return { radius: 40, draw: function (pen, t) {
        var beat = Math.floor(t * 3.2), k;
        for (k = -spec.n; k <= spec.n; k++) { var on = hash(beat * 1.3 + k * 7.1) > 0.72, h = -Math.abs(k) * 0.62 + (Math.abs(k) > 5 ? -0.7 : 0) + (Math.abs(k) > 6 ? -0.7 : 0), q = (t * 3.2) % 1; if (!on) continue; var at = [spec.p[0] + k * spec.gap, spec.p[1] + h + 0.4, spec.p[2]]; pen.part(frame(at, 0, 1), 'sph', [0, 0.5 + q * 2.4, 0], [0.9 + q * 1.6, 0.8 + q * 1.3, 0.9 + q * 1.6], '#f6f2ea', { a: 0.55 * (1 - q) }); pen.part(frame(at, 0, 1), 'cyl', [0, 0, 0], [1.2, 0.16, 1.2], '#ffb3d9', NEON); }
        if (t - heard > 9 && ctx.sound) { heard = t; ctx.sound('wd_lair_organ', spec.p, 0.5); }
      } };
    });
    reg('lair_dangle', function (spec) { return { radius: 10, draw: function (pen, t) { var f = child(frame(spec.p, 0, 1), [0, 0, 0], Math.sin(t * 1.9) * 0.35, 0, Math.sin(t * 1.4) * 0.3); pen.part(f, 'box', [0, -1.0, 0], [0.05, 2.0, 0.05], '#f6f2ea'); pen.part(f, 'rbox', [0, -2.2, 0], [0.5, 0.5, 0.8], '#8a929c'); pen.part(f, 'box', [-0.2, -1.95, 0.3], [0.2, 0.24, 0.06], PINK); pen.part(f, 'box', [0.2, -1.95, 0.3], [0.2, 0.24, 0.06], PINK); pen.part(f, 'box', [0, -2.3, -0.8], [0.07, 0.07, 0.9], PINK); } }; });
    /* A clockwork mouse on its rounds (the key turns; it stops to think). */
    reg('lair_mouse', function (spec) {
      var loop = spec.pts.concat([spec.pts[0]]), len = W.pathLength(loop);
      return { radius: 30, blocks: true, draw: function (pen, t) {
        var k = Math.floor(t / 5), c = t % 5, d = (k * 3.4 + Math.min(c, 3.4)) * 6.0, run = c < 3.4, q = W.along(loop, (d / len) % 1), f = child(frame([q[0], q[1], q[2]], q[3], 1), [0, 0.06 * Math.abs(Math.sin(t * 20)) * (run ? 1 : 0), 0], 0, run ? 0 : Math.sin(t * 3) * 0.5, 0), s;
        pen.part(f, 'box', [0, 0.7, 0], [1.1, 1.0, 2.0], '#8a929c'); pen.part(f, 'box', [0, 0.6, 1.2], [0.8, 0.7, 0.6], '#9aa2ac'); pen.part(f, 'box', [0, 0.56, 1.56], [0.24, 0.24, 0.2], PINK);
        for (s = -1; s <= 1; s += 2) { pen.part(f, 'box', [s * 0.45, 1.3, 0.8], [0.5, 0.6, 0.14], '#8a929c'); pen.part(f, 'box', [s * 0.45, 1.3, 0.88], [0.3, 0.4, 0.04], PINK); pen.part(f, 'box', [s * 0.3, 0.8, 1.52], [0.14, 0.16, 0.06], '#16181d'); pen.part(f, 'box', [s * 0.5, 0.2, 0.6], [0.2, 0.4, 0.4], '#3b4350'); pen.part(f, 'box', [s * 0.5, 0.2, -0.6], [0.2, 0.4, 0.4], '#3b4350'); }
        pen.part(f, 'box', [0, 0.5, -1.6], [0.14, 0.14, 1.4], PINK, { ry: Math.sin(t * 6) * 0.3 }); var key = child(f, [0, 1.3, -0.3], 0, t * (run ? 6 : 1), 0); pen.part(key, 'box', [0, 0.2, 0], [0.12, 0.5, 0.12], '#ffc52e'); pen.part(key, 'box', [0, 0.62, 0], [1.0, 0.5, 0.12], '#ffc52e');
      } };
    });
    var jets = function (pen, p, t, n, up, out, c, drop) {
      for (var i = 0; i < n; i++) { var u = (t * 0.9 + i / n + (i % 3) * 0.11) % 1, a = (i % 6) * TAU / 6 + 0.3, r = u * out, y = up * 4 * u * (1 - u) - drop * u * u; pen.part(frame([p[0] + Math.sin(a) * r, p[1] + y, p[2] + Math.cos(a) * r], 0, 1), 'sph', [0, 0, 0], [0.34, 0.42, 0.34], c, { m: 'glass', a: 0.85 }); }
    };
    reg('lair_milk', function (spec) { return { radius: 14, draw: function (pen, t) { jets(pen, spec.p, t, 24, 1.1, 2.1, '#ffffff', 3.4); pen.part(frame(spec.p, 0, 1), 'sph', [0, -0.3, 0], [2.6, 0.5, 2.6], '#ffffff'); } }; });
    reg('lair_fountain', function (spec) {
      return { radius: 20, draw: function (pen, t) {
        for (var i = 0; i < 16; i++) { var u = (t * 0.8 + i / 16) % 1; pen.part(frame([spec.p[0] + Math.sin(i * 3) * 0.12, spec.p[1] - 0.3 + 1.6 * u - 5.6 * u * u, spec.p[2] + 1.2 + u * 3.6], 0, 1), 'sph', [0, 0, 0], [0.3 + u * 0.16, 0.4, 0.3 + u * 0.16], '#dffcff', { m: 'glass', a: 0.85 }); }
        for (i = 0; i < 3; i++) { u = (t * 0.6 + i / 3) % 1; pen.part(frame([spec.p[0], spec.p[1] - 4.36, spec.p[2] + 4.3], 0, 1), 'torus', [0, 0, 0], [u * 4, 0.2, u * 4], '#ffffff', { m: 'neon', a: 0.6 * (1 - u) }); }
      } };
    });
    reg('lair_shrinkray', function (spec) {
      return { radius: 30, draw: function (pen, t) {
        var k = Math.floor(t / 7), c = t % 7, a0 = k * 1.9, a = a0 + 1.9 * smooth(c - 5.4), f = child(frame(spec.p, a, 1), [0, 0.3 + Math.sin(t) * 0.06, 0], -0.12, 0, 0), i;
        pen.part(f, 'rbox', [0, 0, -0.6], [1.4, 1.5, 2.2], '#f57c1f'); pen.part(f, 'cyl', [0, 0, 1.3], [0.8, 2.2, 0.8], '#dfe6ea', { m: 'metal', rx: PI / 2 }); for (i = 0; i < 3; i++) pen.part(f, 'torus', [0, 0, 0.9 + i * 0.6], [2.4 - i * 0.5, 0.7, 2.4 - i * 0.5], '#12a39c', { m: 'metal', rx: PI / 2 }); pen.part(f, 'sph', [0, 0, 2.6], [0.7, 0.7, 0.7], '#7fffd8', NEON); pen.part(f, 'sph', [0, 1.0, -0.8], [0.9, 0.9, 0.9], '#ff8fb0', { m: 'glass', a: 0.85 }); pen.part(f, 'rbox', [0, -0.9, -1.0], [0.5, 1.0, 0.7], '#3b4350');
        if (c > 1 && c < 4) for (i = 0; i < 5; i++) { var u = ((t * 1.1 + i / 5) % 1); pen.part(f, 'torus', [0, 0, 2.8 + u * 9], [3.2 * (1 - u) + 0.3, 0.4, 3.2 * (1 - u) + 0.3], '#7fffd8', { m: 'neon', a: 0.7 * (1 - u), rx: PI / 2 }); }
      } };
    });

    // --------------------------------------------------------- the south face
    reg('lair_flamingos', function (spec) {
      return { radius: 30, blocks: true, draw: function (pen, t) {
        spec.pts.forEach(function (p, i) {
          var f = frame(p, hash(i + 2) * 6 + Math.sin(t * 0.13 + i) * 0.6, 1.1), dip = smooth(Math.sin(t * 0.5 + i * 2.1) * 2 - 0.6), k;
          pen.part(f, 'box', [0, 1.7, 0], [0.14, 3.4, 0.14], '#ff9ab0'); pen.part(f, 'box', [0.34, 2.6, -0.2], [0.14, 1.5, 0.14], '#ff9ab0', { rx: 0.9 }); pen.part(f, 'box', [0, 3.9, -0.1], [1.2, 1.1, 2.0], '#ff8aa8'); pen.part(f, 'box', [0, 4.1, -1.2], [0.9, 0.5, 0.7], '#ff6f95'); pen.part(f, 'box', [-0.62, 3.95, -0.1], [0.14, 0.8, 1.6], '#ff6f95'); pen.part(f, 'box', [0.62, 3.95, -0.1], [0.14, 0.8, 1.6], '#ff6f95');
          var n = child(f, [0, 4.2, 0.8], 0.5 + dip * 1.5, 0, 0); pen.part(n, 'box', [0, 0.7, 0], [0.34, 1.5, 0.34], '#ff8aa8'); n = child(n, [0, 1.4, 0], -0.9 + dip * 0.5, 0, 0); pen.part(n, 'box', [0, 0.6, 0], [0.3, 1.3, 0.3], '#ff8aa8'); n = child(n, [0, 1.3, 0], 0.5 - dip * 0.2, Math.sin(t * 0.7 + i) * 0.5, 0); pen.part(n, 'box', [0, 0.1, 0.1], [0.46, 0.5, 0.7], '#ff9ab0'); pen.part(n, 'box', [0, 0.0, 0.6], [0.26, 0.24, 0.5], '#f6f2ea'); pen.part(n, 'box', [0, -0.14, 0.9], [0.24, 0.34, 0.24], '#16181d'); for (k = -1; k <= 1; k += 2) pen.part(n, 'box', [k * 0.24, 0.2, 0.2], [0.04, 0.1, 0.1], '#16181d');
        });
      } };
    });
    // ---- the monorail: the same clock for everybody, so the platform knows
    var loopOf = function (spec) {
      var X = spec.rx, N = spec.rn, S = spec.rs, r = spec.r, q = r * PI / 2, A = 2 * (X - r), B = S - N - 2 * r, L = 2 * A + 2 * B + 4 * q;
      /* A point ``s`` along it from the middle of the platform, westward. */
      var at = function (s) {
        s = ((s % L) + L) % L; var h = A / 2, u;
        if (s < h) return [-s, S, -PI / 2]; s -= h;
        if (s < q) { u = s / q * PI / 2; return [-X + r - Math.sin(u) * r, S - r + Math.cos(u) * r, -PI / 2 - u]; } s -= q;
        if (s < B) return [-X, S - r - s, PI]; s -= B;
        if (s < q) { u = s / q * PI / 2; return [-X + r - Math.cos(u) * r, N + r - Math.sin(u) * r, PI - u]; } s -= q;
        if (s < A) return [-X + r + s, N, PI / 2]; s -= A;
        if (s < q) { u = s / q * PI / 2; return [X - r + Math.sin(u) * r, N + r - Math.cos(u) * r, PI / 2 - u]; } s -= q;
        if (s < B) return [X, N + r + s, 0]; s -= B;
        if (s < q) { u = s / q * PI / 2; return [X - r + Math.cos(u) * r, S - r + Math.sin(u) * r, -u]; } s -= q;
        return [X - r - s, S, -PI / 2];
      };
      return { L: L, at: at };
    };
    var TRAIN = { run: 23, stop: 7 };
    /* How far round a train is at ``t``: out of the station, round, in again. */
    var trainAt = function (t, L, k) {
      var P = TRAIN.run + TRAIN.stop, n = (t + k * P / 2) / P, c = (n - Math.floor(n)) * P; if (c < TRAIN.stop) return 0;
      var u = (c - TRAIN.stop) / TRAIN.run, e = 0.12, v = 1 / (1 - e); return L * (u < e ? v * u * u / (2 * e) : (u > 1 - e ? 1 - v * (1 - u) * (1 - u) / (2 * e) : v * (u - e / 2)));
    };
    reg('lair_monorail', function (spec, ctx) {
      var loop = loopOf(spec), heard = [0, 0];
      return { radius: 110, draw: function (pen, t) {
        for (var k = 0; k < 2; k++) {
          var s = trainAt(t, loop.L, k), e = eyeOf(ctx), mid = null;
          for (var c = -1; c <= 1; c++) {
            var q = loop.at(s - c * 9.6), p = [spec.p[0] + q[0], spec.p[1], spec.p[2] + q[1]]; if (c === 0) mid = p;
            if (pen.away(p) > 420) continue;
            var f = child(frame(p, q[2], 1), [0, 0, 0], 0, 0, Math.sin(t * 2.1 + c) * 0.012), near = pen.away(p) < 90, j, w;
            pen.part(f, 'rbox', [0, -2.55, 0], [3.3, 3.1, 9.0], '#f6f2ea'); pen.part(f, 'rbox', [0, -3.5, 0], [3.4, 0.9, 9.06], k ? '#12a39c' : '#f57c1f'); pen.part(f, 'rbox', [0, -1.16, 0], [2.6, 0.5, 8.0], '#c3ccd4', METAL);
            for (w = -1; w <= 1; w += 2) { pen.part(f, 'box', [w * 1.66, -2.2, 0], [0.08, 1.2, 7.4], '#2a5a70', { m: 'glass', a: 0.92 }); if (near) for (j = -1; j <= 1; j++) pen.part(f, 'box', [w * 1.7, -2.2, j * 2.5], [0.1, 1.3, 0.24], '#f6f2ea'); pen.part(f, 'box', [0, -0.5, w * 2.8], [0.9, 0.9, 1.5], '#3b4350'); pen.part(f, 'cyl', [0, 0.1, w * 2.8], [1.1, 0.5, 1.1], '#23252c', { rz: PI / 2 }); }
            if (near) for (j = 0; j < 3; j++) { var h = child(f, [(j % 2 ? 0.7 : -0.7), -2.4, (j - 1) * 2.4], 0, Math.sin(t * 0.7 + j + c) * 0.6, 0); pen.part(h, 'rhead', [0, 0.1, 0], [0.9, 0.86, 0.9], '#e8d9b8'); pen.part(h, 'hemi', [0, 0.66, 0], [1.1, 0.5, 1.1], ['#f57c1f', '#12a39c', '#ffc52e'][(j + c + 3) % 3]); }
            if (c === -1) { pen.part(f, 'rbox', [0, -2.7, 4.7], [2.9, 2.5, 1.2], '#f6f2ea'); pen.part(f, 'box', [0, -2.2, 5.26], [2.3, 1.0, 0.12], '#2a5a70', { m: 'glass', a: 0.95 }); pen.part(f, 'cyl', [-0.9, -3.4, 5.2], [0.5, 0.2, 0.5], '#ffe6ae', { m: 'neon', rx: PI / 2 }); pen.part(f, 'cyl', [0.9, -3.4, 5.2], [0.5, 0.2, 0.5], '#ffe6ae', { m: 'neon', rx: PI / 2 }); }
            if (c === 1) { pen.part(f, 'rbox', [0, -2.7, -4.7], [2.9, 2.5, 1.2], '#f6f2ea'); pen.part(f, 'box', [0, -3.3, -5.3], [2.0, 0.3, 0.12], '#ff3a2a', NEON); }
          }
          if (e && mid && Math.hypot(mid[0] - e[0], mid[1] - e[1], mid[2] - e[2]) < 26 && t - heard[k] > 9 && ctx.sound) { heard[k] = t; ctx.sound('wd_lair_train', mid, 0.7); }
        }
      } };
    });
    reg('lair_passenger', function (spec) {
      var loop = null;
      return { radius: 20, draw: function (pen, t) {
        loop = loop || { L: 1 }; var here = trainAt(t, 1, 0) === 0 || trainAt(t, 1, 1) === 0, o = here ? pose('wave', t, -1) : mix(pose('idle', t, 2), { ra: 0.04, rx: 0.2, hold: PROPS.suitcase, turn: Math.sin(t * 0.8) * 0.9 });
        person(pen, frame(spec.p, spec.yaw || 0, 1), mix(o, CHIEFS[6], { t: t }));
        pen.part(frame([spec.p[0] + 1.8, spec.p[1], spec.p[2]], 0.2, 1), 'rbox', [0, 0.9, 0], [0.7, 1.8, 2.2], '#8e2f4f'); pen.part(frame([spec.p[0] + 1.8, spec.p[1], spec.p[2]], 0.2, 1), 'box', [0, 1.9, 0], [0.16, 0.3, 0.9], '#5f3a22');
      } };
    });
    reg('lair_launch', function (spec) {
      return { radius: 30, draw: function (pen, t) {
        var f = child(frame([spec.p[0], spec.p[1] + Math.sin(t * 1.1) * 0.16, spec.p[2]], spec.yaw || 0, 1), [0, 0, 0], Math.sin(t * 0.9) * 0.02, 0, Math.sin(t * 1.3) * 0.025), s;
        pen.part(f, 'rbox', [0, 0.0, -0.4], [6.0, 3.0, 13.4], '#f6f2ea'); pen.part(f, 'rbox', [0, 0.7, -0.4], [6.3, 0.5, 13.7], '#f57c1f'); pen.part(f, 'rbox', [0, 0.3, 7.0], [4.2, 2.2, 3.4], '#f6f2ea'); pen.part(f, 'box', [0, 1.56, -0.8], [5.0, 0.12, 9.0], '#c08a58');
        pen.part(f, 'rbox', [0, 2.5, 1.2], [5.0, 1.9, 3.4], '#f6f2ea'); pen.part(f, 'box', [0, 2.9, 2.96], [4.4, 1.2, 0.14], '#9fe0e4', { m: 'glass', a: 0.7 }); for (s = -1; s <= 1; s += 2) pen.part(f, 'rbox', [s * 1.4, 2.0, -3.4], [1.9, 1.0, 2.2], '#ff5a3c');
        pen.part(f, 'cyl', [0, 3.2, -6.0], [0.14, 4.0, 0.14], '#c3ccd4', METAL); for (s = 0; s < 4; s++) pen.part(f, 'box', [0.5 + s * 0.7, 4.5 + Math.sin(t * 5 - s) * 0.12, -6.0 + Math.sin(t * 4 - s * 0.9) * 0.2], [0.72, 1.3, 0.06], s % 2 ? '#12a39c' : '#ffc52e');
      } };
    });
    reg('lair_buoy', function (spec) { return { radius: 12, draw: function (pen, t) { var f = child(frame([spec.p[0], spec.p[1] + Math.sin(t * 1.3 + spec.seed) * 0.3, spec.p[2]], 0, 1), [0, 0, 0], Math.sin(t * 1.1 + spec.seed) * 0.12, 0, Math.cos(t * 0.9 + spec.seed) * 0.12); pen.part(f, 'sph', [0, 0.2, 0], [2.4, 2.0, 2.4], '#ff7a2a'); pen.part(f, 'cyl', [0, 1.5, 0], [0.5, 1.4, 0.5], '#f6f2ea'); pen.part(f, 'sph', [0, 2.4, 0], [0.7, 0.7, 0.7], Math.sin(t * 2.4 - spec.seed * 0.6) > 0.5 ? '#fff6d0' : '#a8402a', NEON); } }; });

    // --------------------------------------------------------------- the lip
    reg('lair_palm', function (spec) {
      var n = 9, S = spec.s || 1, seed = spec.seed || 0;
      return { radius: 14, draw: function (pen, t) {
        var d = pen.away(spec.p), m = d < 50 ? n : 7, base = frame(spec.p, seed, S), g = 0.5 + 0.5 * Math.sin(t * 0.4 + spec.p[0] * 0.03);
        for (var k = 0; k < m; k++) {
          var c = k % 2 ? '#3fa650' : '#58c060', f = child(base, [0, 0.1, 0], -0.5 + (k % 3) * 0.22 + Math.sin(t * 1.3 + k + seed) * 0.05 * (1 + g), k * TAU / m, 0);
          pen.part(f, 'box', [0, 0, 1.5], [1.0, 0.1, 3.0], c); f = child(f, [0, 0, 2.9], 0.5 + Math.sin(t * 1.7 + k * 1.3) * 0.07, 0, 0); pen.part(f, 'box', [0, 0, d < 50 ? 1.4 : 2.0], [1.3, 0.1, d < 50 ? 2.8 : 4.0], c);
          if (d < 50) { f = child(f, [0, 0, 2.7], 0.55 + Math.sin(t * 2.1 + k * 1.7) * 0.1 * (1 + g), 0, 0); pen.part(f, 'box', [0, 0, 1.1], [0.9, 0.1, 2.3], k % 2 ? '#2b8044' : '#3fa650'); }
        }
        if (d < 80) for (k = 0; k < 3; k++) pen.part(base, 'sph', [Math.sin(k * 2.1) * 0.7, -0.5, Math.cos(k * 2.1) * 0.7], [0.9, 0.9, 0.9], '#8c5a34');
      } };
    });
    reg('lair_roulette', function (spec) {
      return { radius: 16, draw: function (pen, t) {
        var k = Math.floor(t / 16), c = t % 16, f = frame(spec.p, t * 0.8, 1), i, a = -t * 2.4 - 20 * (1 - Math.exp(-c * 0.35)), r = c < 9 ? 1.56 : 1.56 - 0.6 * smooth((c - 9) * 0.6);
        pen.part(f, 'cyl', [0, 0.06, 0], [3.5, 0.14, 3.5], '#8c5a34'); for (i = 0; i < 18; i++) pen.part(child(f, [0, 0.15, 0], 0, i * TAU / 18, 0), 'box', [0, 0, 1.16], [0.38, 0.06, 0.56], i === 0 ? '#1f8a50' : (i % 2 ? '#d8322e' : '#16181d')); pen.part(f, 'cyl', [0, 0.16, 0], [1.7, 0.1, 1.7], '#a96b3a'); pen.part(f, 'cone', [0, 0.5, 0], [0.5, 0.7, 0.5], '#ffc52e', METAL); for (i = 0; i < 4; i++) pen.part(child(f, [0, 0.5, 0], 0, i * PI / 2, 0), 'cyl', [0, 0, 0.3], [0.1, 0.6, 0.1], '#ffc52e', { m: 'metal', rx: PI / 2 });
        if (c > 10) a = -(k * 16 + 10) * 2.4 - 19.4 + (t - k * 16 - 10) * 0.8; pen.part(frame([spec.p[0] + Math.sin(a) * r, spec.p[1] + 0.26, spec.p[2] + Math.cos(a) * r], 0, 1), 'sph', [0, 0, 0], [0.22, 0.22, 0.22], '#ffffff');
      } };
    });
    reg('lair_bandits', function (spec) {
      var S = ['#ff5a3c', '#ffc52e', '#12a39c', '#8a5ad8', '#5cb85a'];
      return { radius: 24, draw: function (pen, t) {
        for (var m = 0; m < 5; m++) {
          var f = child(frame(spec.p, spec.yaw || 0, 1), [(m - 2) * spec.gap * -1 + 1.6, 0, 0], 0, 0, 0), k = Math.floor((t + m * 2.7) / 8), c = (t + m * 2.7) % 8, r;
          if (m > 4) continue;
          for (r = 0; r < 3; r++) { var spin = c < 1.5 + r * 0.7, q = spin ? Math.floor(t * 14 + r * 3) : k * 7 + r * (m === 2 && k % 3 === 0 ? 0 : 3); pen.part(f, 'rbox', [(r - 1) * 0.62, spin ? ((t * 14) % 1 - 0.5) * 0.3 : 0, 0.02], [0.5, 0.8, 0.12], S[(q + 50) % 5], NEON); }
          var arm = child(f, [-1.5, -1.0, -0.6], c < 0.7 ? -1.1 * Math.sin(c / 0.7 * PI) : 0, 0, 0); pen.part(arm, 'cyl', [0, 0.9, 0], [0.2, 1.8, 0.2], '#c3ccd4', METAL); pen.part(arm, 'sph', [0, 1.9, 0], [0.6, 0.6, 0.6], '#ff3a2a');
          if (m === 2 && k % 3 === 0 && c > 3.2 && c < 6) for (r = 0; r < 8; r++) { var u = (t * 1.5 + r / 8) % 1; pen.part(f, 'cyl', [Math.sin(r * 2) * u, -1.6 - u * 2.4, 1.0 + u], [0.4, 0.1, 0.4], '#ffc52e', { m: 'metal', rx: t * 5 + r }); }
          pen.part(f, 'sph', [0, 2.9, 0], [0.7, 0.6, 0.7], Math.sin(t * 6 + m) > 0 ? '#fff6d0' : S[m], NEON);
        }
      } };
    });
    /* The barman: a thing of steel that has only ever learnt one drink. */
    reg('lair_robot', function (spec, ctx) {
      return { radius: 20, draw: function (pen, t) {
        var c = t % 11, x = Math.sin(t * 0.29) * 3.4, f = frame([spec.p[0] + x, spec.p[1], spec.p[2]], spec.yaw || 0, 1), sh = c < 4 ? Math.sin(t * 24) * 0.3 : 0, s, e = eyeOf(ctx);
        pen.part(f, 'rbox', [0, 0.5, 0], [2.4, 1.0, 1.9], '#3b4350'); for (s = -1; s <= 1; s += 2) pen.part(f, 'cyl', [s * 1.1, 0.5, 0], [1.1, 0.4, 1.1], '#16181d', { rz: PI / 2 });
        pen.part(f, 'cyl', [0, 2.3, 0], [2.1, 2.8, 2.1], '#dfe6ea', METAL); pen.part(f, 'cyl', [0, 3.3, 0], [2.16, 0.3, 2.16], '#f57c1f'); pen.part(f, 'box', [0, 2.3, 1.02], [1.0, 1.0, 0.12], '#12a39c'); for (s = 0; s < 3; s++) pen.part(f, 'cyl', [-0.3 + s * 0.3, 2.3, 1.1], [0.2, 0.08, 0.2], Math.sin(t * 4 + s * 2) > 0 ? '#ffc52e' : '#5a4a20', { m: 'neon', rx: PI / 2 });
        var H = child(f, [0, 4.3, 0], 0, e ? gaze(f, e)[0] * 0.9 : Math.sin(t) * 0.5, sh * 0.2); pen.part(H, 'hemi', [0, 0.1, 0], [1.9, 1.5, 1.9], '#dfe6ea', METAL); pen.part(H, 'box', [0, 0.1, 0.86], [1.3, 0.4, 0.2], '#16181d'); for (s = -1; s <= 1; s += 2) pen.part(H, 'sph', [s * 0.34, 0.1, 0.96], [0.26, 0.26, 0.14], alarm(ctx) ? '#ff3a2a' : '#7fffd8', NEON); pen.part(H, 'cyl', [0, 1.1, 0], [0.08, 0.7, 0.08], '#c3ccd4', METAL); pen.part(H, 'bowtie', [0, -0.66, 1.0], [0.9, 0.5, 0.3], '#d8322e');
        var R = child(f, [-1.2, 3.4, 0.2], -1.5 - (c < 4 ? 0.9 : (c < 6.5 ? 0.1 : 0)), 0, 0), L = child(f, [1.2, 3.4, 0.2], -1.2, 0, 0); pen.part(R, 'cyl', [0, -1.1, 0], [0.4, 2.2, 0.4], '#c3ccd4', METAL); pen.part(L, 'cyl', [0, -1.0, 0], [0.4, 2.0, 0.4], '#c3ccd4', METAL);
        var q = child(R, [0, -2.3, 0], c > 4 && c < 6.5 ? 2.2 : 1.5, 0, sh); pen.part(q, 'cyl', [0, 0, 0], [0.7, 1.3, 0.7], '#dfe6ea', METAL); pen.part(q, 'cone', [0, 0.9, 0], [0.6, 0.5, 0.6], '#f57c1f'); var g = point(L, [0, -2.1, 0]); pen.part(frame([g[0], g[1] + 0.3, g[2]], 0, 1), 'cone', [0, 0, 0], [0.9, 0.7, 0.9], '#dffcff', { m: 'glass', a: 0.6, rx: PI }); if (c > 4.6) pen.part(frame([g[0], g[1] + 0.44, g[2]], 0, 1), 'cyl', [0, 0, 0], [0.66, 0.12, 0.66], '#ff8a3c', NEON);
      } };
    });
    reg('lair_strings', function (spec) {
      var cols = ['#ffc52e', '#ff5a3c', '#12d0c0', '#ff8fb0', '#f6f2ea'];
      return { radius: 60, draw: function (pen, t) {
        for (var k = 0; k < spec.pts.length - 1; k++) {
          var a = spec.pts[k], b = spec.pts[k + 1], len = Math.hypot(b[0] - a[0], b[2] - a[2]), n = Math.max(4, Math.round(len / 2.4)), last = a;
          for (var i = 1; i <= n; i++) { var u = i / n, p = [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u - Math.sin(u * PI) * len * 0.09, a[2] + (b[2] - a[2]) * u + Math.sin(t * 0.9 + k + u * 3) * 0.3 * Math.sin(u * PI)]; pen.rod(last, p, 0.07, '#3b4350'); if (i < n) pen.part(frame(p, 0, 1), 'sph', [0, -0.4, 0], [0.56, 0.7, 0.56], cols[(i + k) % 5], { m: 'neon', a: 0.75 + 0.24 * Math.sin(t * 2 + i) }); last = p; }
        }
      } };
    });
    /* The cat's own volcano, and the cat's own rocket, which is punctual. */
    reg('lair_catvolcano', function (spec) {
      return { radius: 24, draw: function (pen, t) {
        var c = t % 22, u = (c - 14) / 7, y = c < 14 ? 0 : (u < 0.35 ? Math.pow(u / 0.35, 1.6) * 9 : 9 - 9 * smooth((u - 0.35) / 0.65)), f = frame([spec.p[0], spec.p[1] - 0.6 + Math.max(0, y), spec.p[2]], 0, 1), k; if (c >= 21) f.p[1] = spec.p[1] - 0.6;
        pen.part(f, 'cyl', [0, 0.9, 0], [1.1, 1.8, 1.1], '#f6f2ea'); pen.part(f, 'cyl', [0, 0.8, 0], [1.14, 0.3, 1.14], '#ff8fb0'); pen.part(f, 'hemi', [0, 2.2, 0], [1.1, 0.9, 1.1], '#f6f2ea'); pen.part(f, 'cone', [-0.34, 2.7, 0], [0.36, 0.5, 0.3], '#f6f2ea'); pen.part(f, 'cone', [0.34, 2.7, 0], [0.36, 0.5, 0.3], '#f6f2ea'); for (k = 0; k < 3; k++) pen.part(child(f, [0, 0.3, 0], 0, k * TAU / 3, 0), 'box', [0.7, 0, 0], [0.5, 0.9, 0.1], '#ff8fb0');
        if (c > 13.4 && u < 0.35) { pen.part(f, 'cone', [0, -0.5, 0], [0.8, 1.3, 0.8], '#ffc52e', { m: 'neon', rx: PI }); W.puff(pen, spec.p, t, { n: 7, rise: 3, spread: 2.6, size: 1.3, a: 0.5, rate: 0.8 }); } if (u > 0.35 && c < 21) { pen.part(f, 'hemi', [0, 4.6, 0], [3.0, 1.3, 3.0], '#ff8fb0'); pen.rod(point(f, [-1.2, 4.2, 0]), point(f, [0, 2.6, 0]), 0.04, '#f6f2ea'); pen.rod(point(f, [1.2, 4.2, 0]), point(f, [0, 2.6, 0]), 0.04, '#f6f2ea'); }
        W.puff(pen, [spec.p[0], spec.p[1], spec.p[2]], t, { n: 5, rise: 6, spread: 1.0, size: 1.1, a: 0.4, rate: 0.2 });
      } };
    });
    reg('lair_raincloud', function (spec) {
      return { radius: 20, draw: function (pen, t) {
        var x = spec.p[0], y = spec.p[1], z = spec.p[2], i; for (i = 0; i < 7; i++) pen.part(frame([x + (i - 3) * 1.1 + Math.sin(t * 0.4) * 0.5, y + spec.h + Math.sin(i * 1.9) * 0.6, z + Math.cos(i * 2.3) * 0.9], 0, 1), 'sph', [0, 0, 0], [2.8, 2.0, 2.4], i % 2 ? '#6f7a90' : '#8a94a8');
        for (i = 0; i < 26; i++) { var u = (t * 1.3 + hash(i)) % 1, dx = (hash(i * 3) - 0.5) * 7, dz = (hash(i * 7) - 0.5) * 4.4, floor = Math.hypot(dx, dz) < 2.2 ? 7.0 : 0.2; pen.part(frame([x + dx, y + spec.h - 1 - u * (spec.h - 1 - floor), z + dz], 0, 1), 'box', [0, 0, 0], [0.06, 0.8, 0.06], '#9fd8ff', { a: 0.7 }); }
        if (t % 9 < 0.14) pen.part(frame([x + 1, y + spec.h - 2, z], 0, 1), 'bolt', [0, 0, 0], [1.6, 3.6, 0.3], '#fff6a8', NEON);
        var f = frame(spec.p, Math.sin(t * 0.2) * 0.8, 1), fr = person(pen, f, mix(pose('idle', t, 5), HENCH[1], { aimR: [-0.3, 2.5, 1.2], turn: Math.sin(t * 0.6) * 0.5, t: t })); if (fr) { var h = fr.hand.r.p; pen.rod(h, [h[0], y + 6.9, h[2]], 0.12, '#5f3a22'); pen.part(frame([h[0], y + 6.7, h[2]], t * 0.3, 1), 'cone', [0, 0, 0], [5.0, 1.5, 5.0], '#ffffff', { dec: 'lair_brolly1', dw: 1 }); }
      } };
    });
    reg('lair_hammock', function (spec) {
      return { radius: 20, draw: function (pen, t) {
        var w = spec.w, sw = Math.sin(t * 0.9) * 0.16, f = child(frame(spec.p, 0, 1), [0, 0, 0], sw, 0, 0), k, n = 7, last = null; for (k = 0; k <= n; k++) { var u = k / n - 0.5, p = [u * (w - 2), -2.4 * (1 - 4 * u * u), 0]; if (last) { var m = [(p[0] + last[0]) / 2, (p[1] + last[1]) / 2, 0]; pen.part(f, 'box', m, [(w - 2) / n + 0.16, 0.12, 2.6 * (1 - Math.abs(u) * 0.8)], k % 2 ? '#f57c1f' : '#f6f2ea', { rz: Math.atan2(p[1] - last[1], p[0] - last[0]) }); } last = p; }
        pen.rod(point(f, [-(w - 2) / 2, 0, 0]), [spec.p[0] - w / 2, spec.p[1] + 1.4, spec.p[2]], 0.1, '#e8d9b0'); pen.rod(point(f, [(w - 2) / 2, 0, 0]), [spec.p[0] + w / 2, spec.p[1] + 1.4, spec.p[2]], 0.1, '#e8d9b0');
        person(pen, child(f, [2.2, -1.96 + Math.sin(t * 1.3) * 0.03, 0], 0, 0, PI / 2), mix(HENCH[0], { ll: 0.05, rl: -0.2, aimL: [0.9, 1.9, 0.9], aimR: [-0.6, 1.2, 0.9], nod: 0.2, turn: 0.4 })); k = (t * 0.25) % 1; pen.part(frame([spec.p[0] - 3.2, spec.p[1] + k * 3, spec.p[2]], 0, 1), 'box', [0, 0, 0], [0.5 * k + 0.1, 0.1, 0.1], '#ffffff', { a: 1 - k });
      } };
    });
    /* It hovers.  Once a minute it goes round the mountain to be sure. */
    reg('lair_heli', function (spec, ctx) {
      var heard = 0;
      return { radius: 260, draw: function (pen, t) {
        var c = t % 64, x = spec.p[0], y = spec.p[1] + spec.h, z = spec.p[2], yaw = -0.5, bank = 0, lap = c > 34;
        if (lap) { var u = smooth((c - 34) / 30), a = u * TAU, R = 92; x += (Math.sin(a + 1.9) - Math.sin(1.9)) * R * 0.9; z += (Math.cos(a + 1.9) - Math.cos(1.9)) * R; y += Math.sin(u * PI) * 16; yaw = a + 1.9 + PI / 2; bank = -0.3 * Math.sin(u * PI); yaw = -0.5 + (yaw - 3.47 + 0.5) * smooth(Math.min(1, u * 9)) * 1; if (u > 0.9) yaw = yaw + (TAU - 0.5 - yaw) * smooth((u - 0.9) * 10); }
        x += Math.sin(t * 0.7) * 0.8; y += Math.sin(t * 0.9) * 0.7; var f = child(frame([x, y, z], yaw, 1), [0, 0, 0], lap ? 0.16 : Math.sin(t * 0.8) * 0.04, 0, bank + Math.sin(t * 1.1) * 0.03), k, s;
        pen.part(f, 'rbox', [0, 0, 0.6], [4.4, 4.2, 6.6], '#f57c1f'); pen.part(f, 'rbox', [0, 0.3, 3.4], [3.8, 3.0, 2.6], '#9fe0e4', { m: 'glass', a: 0.75 }); pen.part(f, 'rbox', [0, -1.5, 0.8], [4.5, 1.0, 6.8], '#f6f2ea'); pen.part(f, 'rbox', [0, 0.9, -5.6], [1.2, 1.3, 7.6], '#f57c1f'); pen.part(f, 'box', [0, 2.2, -9.0], [0.3, 3.0, 1.6], '#f6f2ea'); pen.part(f, 'box', [0, 1.0, -8.8], [3.4, 0.2, 1.2], '#f6f2ea');
        pen.part(child(f, [0.5, 2.0, -9.2], t * 31, 0, 0), 'box', [0, 0, 0], [0.1, 3.4, 0.3], '#23252c', { a: 0.7 }); pen.part(f, 'cyl', [0, 2.7, 0.4], [0.7, 1.6, 0.7], '#3b4350', METAL); var r = child(f, [0, 3.5, 0.4], 0, t * 19, 0); for (k = 0; k < 2; k++) pen.part(child(r, [0, 0, 0], 0, k * PI / 2, 0), 'box', [0, 0, 0], [18.4, 0.12, 0.7], '#23252c', { a: 0.6 }); pen.part(f, 'cyl', [0, 3.5, 0.4], [18.6, 0.04, 18.6], '#dfe6ea', { a: 0.1 });
        for (s = -1; s <= 1; s += 2) { pen.part(f, 'cyl', [s * 1.9, -2.9, 0.6], [0.3, 7.4, 0.3], '#c3ccd4', { m: 'metal', rx: PI / 2 }); pen.part(f, 'cyl', [s * 1.7, -2.4, 2.2], [0.2, 1.2, 0.2], '#c3ccd4', METAL); pen.part(f, 'cyl', [s * 1.7, -2.4, -1.0], [0.2, 1.2, 0.2], '#c3ccd4', METAL); pen.part(f, 'box', [s * 2.24, 0.2, 0.2], [0.06, 1.6, 1.8], '#ffffff', { dec: 'lair_crest', ry: s * PI / 2 }); }
        pen.part(f, 'sph', [0, -2.1, 2.6], [0.6, 0.5, 0.6], Math.sin(t * 7) > 0 ? '#ff3a2a' : '#5a1a14', NEON);
        // whoever drew the winch
        var top = point(f, [0, -2.2, -0.6]), hang = [top[0] - Math.sin(yaw) * (lap ? 2.4 : 0) + Math.sin(t * 1.2) * 0.7, top[1] - 4.4, top[2] - Math.cos(yaw) * (lap ? 2.4 : 0) + Math.cos(t * 1.0) * 0.6]; pen.rod(top, hang, 0.1, '#e8d9b0');
        person(pen, child(frame([hang[0], hang[1] - 4.8, hang[2]], t * 0.4, 1), [0, 0, 0], 0, 0, Math.sin(t * 1.2) * 0.14), mix(HENCH[2], { aimR: [-0.3, 3.9, 0.2], aimL: [1.5, 1.2 + Math.sin(t * 3) * 0.6, 0.7], ll: Math.sin(t * 3.4) * 0.5, rl: -Math.sin(t * 3.4) * 0.5, lk: 0.4, rk: 0.4 }));
        var e = eyeOf(ctx); if (e && Math.hypot(e[0] - x, e[1] - y, e[2] - z) < 60 && t - heard > 2.4 && ctx.sound) { heard = t; ctx.sound('wd_lair_rotor', [x, y, z], 0.35); }
      } };
    });
    reg('lair_windsock', function (spec) { return { radius: 14, draw: function (pen, t) { var f = frame(spec.p, 0.9 + Math.sin(t * 0.3) * 0.4, 1); for (var k = 0; k < 5; k++) { f = child(f, [0, 0, k ? 1.0 : 0], (k ? 0.1 : 0.1) + Math.sin(t * 5 - k) * 0.06, Math.sin(t * 3 - k * 0.8) * 0.1, 0); pen.part(f, 'cyl', [0, 0, 0.5], [1.5 - k * 0.2, 1.02, 1.5 - k * 0.2], k % 2 ? '#f6f2ea' : '#f57c1f', { rx: PI / 2 }); } } }; });
    reg('lair_radar', function (spec) {
      return { radius: 30, draw: function (pen, t) {
        var f = frame(spec.p, t * 0.7, 1), d = child(f, [0, 2.6, 0], 0.9 + Math.sin(t * 0.3) * 0.2, 0, 0); pen.part(f, 'rbox', [0, 0.9, 0], [2.0, 2.2, 2.0], '#f57c1f'); pen.part(d, 'bowl', [0, 1.4, 0], [11, 3.0, 11], '#f6f2ea'); pen.part(d, 'torus', [0, 2.7, 0], [12.2, 1.4, 12.2], '#12a39c'); pen.part(d, 'cyl', [0, 3.4, 0], [0.2, 4.2, 0.2], '#c3ccd4', METAL); pen.part(d, 'sph', [0, 5.5, 0], [0.9, 0.9, 0.9], '#ff3a2a', NEON); for (var k = 0; k < 3; k++) pen.rod(point(d, [Math.sin(k * 2.1) * 4.4, 2.6, Math.cos(k * 2.1) * 4.4]), point(d, [0, 5.3, 0]), 0.12, '#c3ccd4', METAL);
        for (k = 0; k < 3; k++) { var u = (t * 0.6 + k / 3) % 1; pen.part(d, 'torus', [0, 6 + u * 9, 0], [2 + u * 8, 0.5, 2 + u * 8], '#7fffd8', { m: 'neon', a: 0.4 * (1 - u) }); }
      } };
    });
    reg('lair_weather', function (spec, ctx) {
      var heard = 0;
      return { radius: 40, draw: function (pen, t) {
        var c = t % 8, k, p = spec.p; pen.part(frame(p, 0, 1), 'sph', [0, 0, 0], [3.2 + Math.sin(t * 9) * 0.3, 3.2, 3.2], '#9fe8ff', { m: 'neon', a: 0.25 }); for (k = 0; k < 5; k++) pen.part(frame([p[0] + (k - 2) * 2.6, p[1] + 13 + Math.sin(k * 2 + t * 0.3) * 0.6, p[2] + Math.cos(k * 1.7) * 1.6], 0, 1), 'sph', [0, 0, 0], [5, 2.6, 4], '#7a8098', { a: 0.9 });
        if (c < 0.5) { if (t - heard > 3 && ctx.sound) { heard = t; ctx.sound('wd_lair_zap', p, 0.7); } var last = p, s = Math.floor(t * 18); for (k = 1; k <= 7; k++) { var q = [p[0] + (hash(s + k) - 0.5) * 3, p[1] + k * 1.8, p[2] + (hash(s * 2 + k) - 0.5) * 3]; pen.rod(last, q, 0.24, '#f4fcff', NEON); last = q; } }
      } };
    });

    // ---------------------------------------------------------- the grotto
    /* The Guppy, riding at her pier: what the guests see of her. */
    reg('lair_sub', function (spec, ctx) {
      return { radius: 40, draw: function (pen, t) {
        var f = child(frame([spec.p[0], spec.p[1] + Math.sin(t * 0.8) * 0.12, spec.p[2]], 0, 1), [0, 0, 0], Math.sin(t * 0.6) * 0.012, 0, Math.sin(t * 0.5) * 0.008), k, s;
        pen.part(f, 'capsule', [0, -0.4, 0], [6.6, spec.len, 6.6], '#12a39c', { rz: PI / 2 });
        pen.part(f, 'cyl', [0, -0.4, 0], [6.72, 20, 6.72], '#0b6e70', { rz: PI / 2, a: 0.999 });
        pen.part(f, 'box', [0, -0.3, 0], [22, 0.5, 6.8], '#f6f2ea');
        pen.part(f, 'rbox', [0.4, 4.6, 0], [7.4, 5.0, 3.6], '#f57c1f');
        pen.part(f, 'rbox', [0.4, 7.2, 0], [6.0, 0.5, 3.0], '#f6f2ea');
        for (s = -1; s <= 1; s += 2) {
          // a shark's grin, painted on by somebody with time to spare
          for (k = 0; k < 5; k++) pen.part(f, 'tri', [13.4 - k * 1.1, -1.3, s * (2.6 + k * 0.13)], [1.0, 1.1, 0.2], '#f6f2ea', { rz: PI, ry: s * 0.12 });
          pen.part(f, 'cyl', [12.0, 1.3, s * 2.4], [1.3, 0.3, 1.3], '#f6f2ea', { rx: PI / 2 });
          pen.part(f, 'cyl', [12.2, 1.3, s * 2.58], [0.6, 0.2, 0.6], '#16181d', { rx: PI / 2 });
          for (k = 0; k < 4; k++) {
            pen.part(f, 'torus', [5.6 - k * 4.2, 0.5, s * 3.16], [2.1, 0.7, 2.1], '#c3ccd4', { m: 'metal', rx: PI / 2 });
            pen.part(f, 'cyl', [5.6 - k * 4.2, 0.5, s * 3.14], [1.4, 0.3, 1.4], Math.sin(t * 0.7 + k) > -0.6 ? '#ffe6ae' : '#5a7a80', { m: 'neon', rx: PI / 2 });
          }
          pen.part(f, 'box', [-13.0, -0.4, s * 2.9], [3.0, 0.3, 2.6], '#f57c1f');
        }
        pen.part(f, 'box', [-13.6, 2.0, 0], [2.6, 4.0, 0.4], '#f57c1f');
        var prop = child(f, [-16.6, -0.4, 0], t * 1.6, 0, 0);
        for (k = 0; k < 4; k++) pen.part(child(prop, [0, 0, 0], k * PI / 2, 0, 0), 'box', [0, 1.1, 0], [0.16, 2.2, 0.8], '#ffc52e', METAL);
        // the periscope has a look round
        var ps = child(f, [1.6, 7.4, 0], 0, Math.sin(t * 0.37) * 2.4, 0), up = 1.6 + Math.sin(t * 0.23) * 1.0;
        pen.part(ps, 'cyl', [0, up / 2, 0], [0.5, up, 0.5], '#c3ccd4', METAL);
        pen.part(ps, 'cyl', [0, up, 0.4], [0.6, 1.2, 0.6], '#c3ccd4', { m: 'metal', rx: PI / 2 });
        pen.part(ps, 'cyl', [0, up, 1.02], [0.5, 0.08, 0.5], alarm(ctx) ? '#ff3a2a' : '#7fffd8', { m: 'neon', rx: PI / 2 });
        pen.part(f, 'cyl', [-1.6, 8.6, 0], [0.1, 2.8, 0.1], '#c3ccd4', METAL);
        pen.part(f, 'box', [-2.3, 9.5 + Math.sin(t * 4) * 0.05, 0], [1.4, 0.9, 0.05], '#ffffff', { dec: 'lair_crest' });
      } };
    });
    /* The light in the water, and what it does on the rock overhead. */
    reg('lair_glitter', function (spec) {
      var n = 110, P = [];
      for (var i = 0; i < n; i++) P.push([spec.p[0] + (hash(i * 1.9) - 0.5) * spec.w, spec.p[2] + (hash(i * 3.7) - 0.5) * spec.d, hash(i * 5.3) * 9, 0.8 + hash(i * 2.1) * 1.8]);
      return { radius: 110, draw: function (pen, t) {
        for (var i = 0; i < n; i++) {
          var q = P[i], k = Math.sin(t * q[3] + q[2]);
          if (k > 0.1) {
            pen.part(frame([q[0] + Math.sin(t * 0.3 + i) * 0.8, spec.p[1] + 0.03, q[1]], q[2], 1), 'box', [0, 0, 0], [2.4 * k, 0.03, 0.16], '#eafffd', { m: 'neon', a: 0.75 * k });
          }
          if (i % 3 === 0) {
            k = 0.5 + 0.5 * Math.sin(t * 0.7 + q[2]);
            pen.part(frame([q[0] + Math.sin(t * 0.21 + i) * 2.4, -1.66, q[1] + Math.cos(t * 0.17 + i) * 2.0], q[2] + t * 0.05, 1), 'torus', [0, 0, 0],
                     [4.6 + k * 3, 0.16, 2.6 + k * 2], '#7ffcf0', { m: 'neon', a: 0.13 + 0.14 * k });
          }
        }
      } };
    });
    /* The jury.  They were hired for the swimming gala; nobody has told
       them it was called off.  Every splash gets three marks out of ten. */
    reg('lair_jury', function (spec) {
      var marks = null, at = -99;
      return {
        radius: 30,
        event: function (kind, msg) { if (kind === 'tw' && msg && msg.what === 'splash' && msg.s) { marks = msg.s; at = Rigs.clock(); } },
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw || 0, 1), on = marks && t - at > 0.9 && t - at < 5.4, k;
          var looks = [{ hat: HATS.fedora, hatColour: '#f6f2ea', kit: [{ k: 'tie', c: '#d8322e' }] }, { hat: HATS.cloche, hatColour: '#ffc52e', band: '#d8322e', wear: [WEAR.pearls] },
                       { hat: 'peaked', hatColour: '#12a39c', band: '#f6f2ea', kit: [{ k: 'sunnies', c: '#16181d' }] }];
          for (k = 0; k < 3; k++) {
            var g = child(f, [(k - 1) * 3.3, 0, 0], 0, 0, 0), up = on ? smooth((t - at - 0.9 - k * 0.22) * 4) * smooth((5.4 - t + at) * 3) : 0;
            pen.part(g, 'cyl', [0, 0.1, 0], [1.6, 0.2, 1.6], '#f6f2ea'); pen.part(g, 'cyl', [0, 0.8, 0], [0.4, 1.2, 0.4], '#f6f2ea');
            pen.part(g, 'rbox', [0, 1.4, 0], [2.0, 0.5, 2.0], ['#f57c1f', '#12a39c', '#ff5a3c'][k]); pen.part(g, 'rbox', [0, 2.6, -0.9], [2.0, 2.2, 0.4], '#f6f2ea');
            var idle = pose(k === 1 ? 'sip' : 'idle', t, k + 2, -1);
            person(pen, g, mix(idle, looks[k], up > 0.02 ? { aimL: [0.5, 1.2 + up * 2.0, 1.2], aimR: [-0.5, 1.2 + up * 2.0, 1.2], nod: -0.1 } : { turn: Math.sin(t * 0.5 + k) * 0.6 }, { sit: 'chair', seat: 1.6, t: t }));
            if (up > 0.02) {
              var c = child(g, [0, 3.5 + up * 2.6, 1.3], -0.08, 0, Math.sin(t * 3 + k) * 0.03), m = marks[k] || 0;
              pen.part(c, 'rbox', [0, 0, 0], [2.7, 2.0, 0.14], '#f6f2ea');
              digit(pen, child(c, [0, 0, 0.1], 0, 0, 0), -0.56, 0, 1.3, Math.floor(m / 10), '#d8322e');
              digit(pen, child(c, [0, 0, 0.1], 0, 0, 0), 0.66, 0, 1.3, m % 10, '#d8322e');
              pen.part(c, 'box', [0.06, -0.62, 0.1], [0.18, 0.18, 0.08], '#d8322e', NEON);
            }
          }
          // a parasol over the three of them, indoors, underground
          pen.part(f, 'cyl', [4.9, 3.6, -0.6], [0.2, 7.2, 0.2], '#c3ccd4', METAL);
          pen.part(child(f, [3.2, 7.2, -0.3], 0, 0, 0.14), 'cone', [0, 0.4, 0], [8.4, 1.7, 7.0], '#ffffff', { dec: 'lair_brolly2', dw: 1 });
        }
      };
    });

    // ------------------------------------------------- the throat of it all
    /* MORROW I: what it breathes, and the look on its face. */
    reg('lair_rocket', function (spec, ctx) {
      var bob = [[-9.5, -9.5], [9.5, -9.5], [-9.5, 9.5], [9.5, 9.5]];
      home = [spec.p[0], spec.p[2] + 4];
      return { radius: 90, draw: function (pen, t) {
        var x = spec.p[0], y = spec.p[1], z = spec.p[2], k, s, hot = alarm(ctx);
        for (k = 0; k < 4; k++) W.puff(pen, [x + bob[k][0] * 0.62, y + 0.4, z + bob[k][1] * 0.62], t, { n: 5, rise: 4.5, spread: 1.8, size: 1.5, a: 0.5, rate: 0.5, seed: k, wind: [bob[k][0] * 0.12, bob[k][1] * 0.12] });
        for (k = 0; k < 2; k++) if ((t * 0.2 + k * 0.5) % 1 < 0.45) W.puff(pen, [x + (k ? 7.6 : -7.6), y + 25.4, z], t, { n: 6, rise: 2.4, spread: 0.9, size: 1.3, a: 0.6, rate: 1.1, seed: k + 5, wind: [k ? 5 : -5, 0] });
        pen.part(frame([x, y + 2.7, z], 0, 1), 'cyl', [0, 0, 0], [7.2 + Math.sin(t * 7) * 0.4, 0.1, 7.2], hot ? '#ffe08a' : '#ff8a3a', { m: 'neon', a: 0.55 });
        // the lamps up its sides
        for (k = 0; k < 8; k++) { var a = k * PI / 4; pen.part(frame([x + Math.sin(a) * 7.66, y + 27.2, z + Math.cos(a) * 7.66], a, 1), 'box', [0, 0, 0], [0.5, 0.5, 0.2], (Math.floor(t * 4) + k) % 4 ? '#5a2a1e' : (hot ? '#ff3a2a' : '#ffc52e'), NEON); }
        // umbilicals from the top gallery, swinging a little
        for (s = -1; s <= 1; s += 2) for (k = 0; k < 2; k++) {
          var A = [x + s * 21.8, spec.p[1] + 28.3, z - 6 + k * 12], B = [x + s * 7.3, y + 22.5, z - 1.4 + k * 2.8], last = A;
          for (var i = 1; i <= 7; i++) { var u = i / 7, q = [A[0] + (B[0] - A[0]) * u, A[1] + (B[1] - A[1]) * u - Math.sin(u * PI) * (3.2 + k), A[2] + (B[2] - A[2]) * u + Math.sin(t * 0.8 + k + s) * Math.sin(u * PI) * 0.5]; pen.rod(last, q, 0.5, (i + k) % 2 ? '#f57c1f' : '#f6f2ea'); last = q; }
        }
        // ---- the face: eyes that know where you are, a pink nose, whiskers
        var ey = spec.eyes, e = eyeOf(ctx), blink = (t * 0.19) % 1 < 0.03, f = frame([x, ey, z], 0, 1), g = gaze(f, e);
        for (s = -1; s <= 1; s += 2) {
          var E = child(f, [s * 3.1, 0, 5.75], -0.34, s * 0.42, 0);
          pen.part(E, 'cyl', [0, 0, 0], [3.5, 0.5, 3.5], '#23252c', { rx: PI / 2 });
          if (blink) pen.part(E, 'box', [0, 0, 0.3], [3.0, 0.3, 0.1], '#f6f2ea');
          else {
            pen.part(E, 'cyl', [0, 0, 0.16], [3.0, 0.4, 3.0], hot ? '#ff3a2a' : '#39d6e8', { m: 'neon', rx: PI / 2 });
            pen.part(E, 'box', [g[0] * 0.8, g[1] * 0.5, 0.4], [0.6, 2.3, 0.12], '#16181d'); pen.part(E, 'cyl', [g[0] * 0.8 - 0.6, 0.7, 0.44], [0.6, 0.1, 0.6], '#ffffff', { m: 'neon', rx: PI / 2 });
          }
          for (k = 0; k < 3; k++) pen.part(child(f, [s * 2.6, -3.0 - k * 0.55, 6.6 - k * 0.0], 0, -s * 0.35, s * (0.14 - k * 0.14) + Math.sin(t * 1.3 + k) * 0.02), 'cyl', [s * 3.4, 0, 0], [0.16, 6.6, 0.16], '#c3ccd4', { m: 'metal', rz: PI / 2 });
        }
        pen.part(f, 'sph', [0, -2.6, 7.2], [1.9, 1.2, 1.0], PINK); pen.part(f, 'box', [-0.5, -3.7, 7.36], [1.2, 0.18, 0.2], '#8e2f4f', { rz: 0.5 }); pen.part(f, 'box', [0.5, -3.7, 7.36], [1.2, 0.18, 0.2], '#8e2f4f', { rz: -0.5 });
      } };
    });
    /* The lava in the lava lamps: going up, thinking better of it. */
    reg('lair_lamps', function (spec) {
      var span = spec.hi - spec.lo;
      return { radius: 90, draw: function (pen, t) {
        spec.pts.forEach(function (p, j) {
          for (var i = 0; i < 7; i++) {
            var u = (t * (0.016 + hash(i + j * 7) * 0.012) + hash(i * 3 + j)) % 2, v = u < 1 ? smooth(u) : 1 - smooth(u - 1), s = 1.9 + hash(i * 5 + j) * 1.5, sq = 1 + Math.sin(t * 0.8 + i * 2 + j) * 0.18;
            var x = p[0] + Math.sin(t * 0.23 + i * 1.7) * (4.4 - s) * 0.34, z = p[2] + Math.cos(t * 0.19 + i * 2.3) * (4.4 - s) * 0.34, y = spec.lo + 1 + v * (span - 3);
            pen.part(frame([x, y, z], 0, 1), 'sph', [0, 0, 0], [s / sq, s * sq * 1.3, s / sq], i % 3 ? '#ff5a2a' : '#ff8a2a', NEON);
          }
          pen.part(frame([p[0], spec.lo + 0.9, p[2]], 0, 1), 'sph', [0, 0, 0], [4.2, 2.6 + Math.sin(t + j) * 0.3, 4.2], '#ff4a1e', NEON);
          pen.part(frame([p[0], spec.hi - 0.9, p[2]], 0, 1), 'sph', [0, 0, 0], [4.0, 1.8, 4.0], '#ff6a2a', NEON);
        });
      } };
    });
    /* The patrol: in step, always, whatever is going on. */
    reg('lair_patrol', function (spec) {
      var loop = spec.pts.concat([spec.pts[0]]), len = W.pathLength(loop);
      return { radius: 60, draw: function (pen, t) {
        var d = t * spec.speed, back = spec.speed < 0;
        for (var i = 0; i < spec.n; i++) {
          var q = W.along(loop, (((d + i * 3.6) / len) % 1 + 1) % 1);
          if (pen.away(q) > 130) continue;
          person(pen, frame([q[0], q[1], q[2]], q[3] + (back ? PI : 0), 1), mix(pose('walk', Math.abs(d) / 1.9 * PI, 0.62), HENCH[i % 2 ? 1 : 0], i === (back ? 0 : spec.n - 1) ? { aimR: [-0.5, 2.6, 0.8] } : null, { t: t, seed: i }));
        }
      } };
    });

    // ------------------------------------------------------------- the sea
    /* The sun on the water, two yachts who have not been invited. */
    reg('lair_sea', function (spec) {
      var n = 64, P = [];
      for (var i = 0; i < n; i++) { var d = 20 + Math.pow(hash(i * 1.3), 1.5) * 620; P.push([-0.54 * d + (hash(i * 2.7) - 0.5) * (16 + d * 0.3), 0.84 * d, 4 + d * 0.035, hash(i * 4.1) * 7]); }
      return { radius: 900, draw: function (pen, t) {
        var x = spec.p[0], y = spec.p[1], z = spec.p[2], k;
        for (var i = 0; i < n; i++) { k = Math.sin(t * (0.9 + (i % 5) * 0.22) + P[i][3]); if (k > -0.2) pen.part(frame([x + P[i][0] + Math.sin(t * 0.2 + i) * 2, y + 0.06, z - 70 + P[i][1]], 0, 1), 'box', [0, 0, 0], [P[i][2] * (1 + k), 0.05, 0.5 + P[i][2] * 0.05], i % 4 ? '#ffd9a0' : '#fff6e0', { m: 'neon', a: 0.35 + 0.4 * k }); }
        for (k = 0; k < 2; k++) {
          var u = ((t * (0.006 + k * 0.003) + k * 0.43) % 1), f = child(frame([x + (k ? 320 - u * 640 : u * 700 - 350), y + 0.6 + Math.sin(t + k) * 0.3, z + 90 + k * 110], k ? -PI / 2 : PI / 2, 2.0 + k), [0, 0, 0], 0, 0, Math.sin(t * 0.7 + k) * 0.06);
          pen.part(f, 'rbox', [0, 0.6, 0], [3, 1.6, 11], '#f6f2ea'); pen.part(f, 'box', [0, 7.6, 0], [0.24, 13, 0.24], '#8c5a34'); pen.part(f, 'tri', [0, 7.4, -2.4], [5.0, 12, 0.3], k ? '#f57c1f' : '#ffffff', { ry: PI / 2 }); pen.part(f, 'tri', [0, 5.6, 2.2], [3.6, 8.6, 0.3], k ? '#ffffff' : '#12a39c', { ry: PI / 2 });
        }
      } };
    });
    /* Four on skis behind a launch, one of them on the others' shoulders. */
    reg('lair_skiers', function (spec) {
      return { radius: 260, draw: function (pen, t) {
        var R = function (a) { return [spec.p[0] + Math.sin(a) * 150, spec.p[1], spec.p[2] + Math.cos(a) * 42]; }, a0 = t * 0.17, B = R(a0), C = R(a0 + 0.01), yaw = Math.atan2(C[0] - B[0], C[2] - B[2]), k;
        var f = child(frame([B[0], B[1] + 0.9 + Math.abs(Math.sin(t * 5)) * 0.3, B[2]], yaw, 1.3), [0, 0, 0], -0.12, 0, 0);
        pen.part(f, 'rbox', [0, 0.4, 0], [3.6, 1.7, 9.6], '#ff5a3c'); pen.part(f, 'rbox', [0, 0.9, 0], [3.8, 0.4, 9.8], '#f6f2ea'); pen.part(f, 'box', [0, 1.9, 1.4], [3.0, 1.0, 0.2], '#9fe0e4', { m: 'glass', a: 0.7 }); person(pen, child(f, [0, -0.6, 0.2], 0, 0, 0), mix({ aimL: [0.5, 1.2, 1.4], aimR: [-0.5, 1.2, 1.4], t: t }, HENCH[2]));
        var S = R(a0 - 0.15), D = R(a0 - 0.14), y2 = Math.atan2(D[0] - S[0], D[2] - S[2]), g = frame([S[0], S[1] + 0.5 + Math.sin(t * 4) * 0.15, S[2]], y2, 1.3);
        for (k = -1; k <= 1; k++) { var h = child(g, [k * 2.9, 0, 0], 0.16, 0, Math.sin(t * 2 + k) * 0.05); pen.part(h, 'rbox', [-0.5, 0.1, 0.5], [0.5, 0.16, 4.2], '#ffc52e'); pen.part(h, 'rbox', [0.5, 0.1, 0.5], [0.5, 0.16, 4.2], '#ffc52e'); person(pen, h, mix(HENCH[(k + 1) % 2], { aimL: [0.3, 1.5, 1.7], aimR: [-0.3, 1.5, 1.7], lk: 0.4, rk: 0.4, ll: -0.3, rl: -0.3, bob: -0.14, t: t })); pen.rod(point(h, [0, 3.5, 1.9]), point(f, [0, 1.6, -4.6]), 0.07, '#f6f2ea'); }
        person(pen, child(g, [0, 4.5, -0.1], 0.1, 0, Math.sin(t * 1.9) * 0.08), mix(CHIEFS[5], { aimL: [1.9, 3.0, 0.2], aimR: [-0.6, 3.6, 0.2], hold: 'flag', holdColour: '#f57c1f', spread: 0.3, t: t }));
        for (k = 1; k < 16; k++) { var w = R(a0 - 0.012 * k), s = 1.6 + k * 0.5; pen.part(frame([w[0] + Math.sin(k * 7 + t) * 0.6, w[1] + 0.1, w[2]], k, 1), 'box', [0, 0, 0], [s, 0.08, s * 0.7], '#ffffff', { a: 0.6 * (1 - k / 16) }); }
      } };
    });
    /* A volcano has to look as if it means it. */
    reg('lair_plume', function (spec) {
      return { radius: 120, draw: function (pen, t) {
        for (var i = 0; i < 9; i++) { var u = (t * 0.035 + i / 9) % 1, s = 7 + u * 20; pen.part(frame([spec.p[0] + u * 34 + Math.sin(i * 2.3 + spec.seed) * 4, spec.p[1] + u * 64, spec.p[2] - u * 18 + Math.cos(i * 1.9) * 4], 0, 1), 'sph', [0, 0, 0], [s, s * 0.8, s], i % 2 ? '#b89aa8' : '#d8b0a8', { a: 0.34 * (1 - u) * Math.min(1, u * 8) }); }
        pen.part(frame(spec.p, 0, 1), 'sph', [0, -2, 0], [12, 5 + Math.sin(t * 2) * 0.6, 12], '#ff6a2a', { m: 'neon', a: 0.7 });
        for (i = 0; i < 5; i++) { var v = (t * 0.4 + i * 0.2) % 1, a = i * 1.9 + Math.floor(t * 0.4 + i * 0.2); pen.part(frame([spec.p[0] + Math.sin(a) * v * 14, spec.p[1] + 26 * v - 34 * v * v, spec.p[2] + Math.cos(a) * v * 14], t * 4, 1), 'box', [0, 0, 0], [1.1, 1.1, 1.1], '#ffb03a', NEON); }
      } };
    });
  }

  // ======================================================= the trapdoors
  /* The client's half of app/game/worlds/area_rules/whodunit/lair.py: the
     lamps round a hatch that is about to go, the hole, the way down, the
     splash, and what the jury thought of it. */
  if (global.WdTwists) global.WdTwists.register('trapdoors', function (api) {
    var blink = {}, open = {}, hatches = [], down = null, land = 0, dark = 0, lights = -99, marks = null;
    var esc = function (s) { return api.esc(s); };
    function list() {
      if (!hatches.length) {
        hatches = (api.extra().hatches || []).slice().sort(function (a, b) { return a.key < b.key ? -1 : 1; });
      }
      return hatches;
    }
    function at(key) { var h = list(); for (var i = 0; i < h.length; i++) if (h[i].key === key) return h[i].p; return null; }
    function mine(id) { return String(id) === String(api.client.myId); }
    function num(m) { return Math.floor(m / 10) + '.' + (m % 10); }
    var flap = { move: 'flap', axis: 'x', secs: 0.28 };
    return {
      text: { warn: 'DOCTOR MORROW IS BORED', warnSub: 'Mind the striped panels: when one blinks, it is about to open',
              on: 'GOODBYE, AGENT...', onSub: 'The trapdoors are opening. A red button (E) opens a whole room\'s',
              off: 'The floor is a floor again', colour: '#ff9a4a', chip: 'TRAPDOORS',
              warnSound: 'wd_lair_purr', onSound: 'wd_lair_alarm', offSound: 'wd_lair_purr' },
      reset: function () { blink = {}; open = {}; hatches = []; down = null; marks = null; lights = -99; },
      end: function () { blink = {}; open = {}; },
      data: function (tw) {
        var h = list(), now = api.now(), i, seen = {};
        ((tw && tw.b) || []).forEach(function (k) { if (h[k]) { seen[h[k].key] = 1; if (!blink[h[k].key]) blink[h[k].key] = now; } });
        for (i in blink) if (!seen[i]) delete blink[i];
        open = {};
        ((tw && tw.o) || []).forEach(function (k) { if (h[k]) open[h[k].key] = 1; });
      },
      message: function (msg) {
        var me = api.eye(), p;
        if (msg.what === 'blink') {
          (msg.keys || []).forEach(function (k) { var q = at(k); if (q && Math.hypot(q[0] - me[0], q[1] + 5 - me[1], q[2] - me[2]) < 46) api.play('wd_lair_beep', q, 0.9); });
        } else if (msg.what === 'open') {
          (msg.keys || []).forEach(function (k) {
            var q = at(k); if (!q) return;
            api.play('wd_lair_hatch', q, 0.8);
            if (Math.hypot(q[0] - me[0], q[1] - me[1], q[2] - me[2]) < 70) api.burst([q[0], q[1] + 0.3, q[2]], { n: 10, colours: ['#ffc52e', '#f6f2ea'], size: 0.22, speed: 9, up: 7, m: 'metal', floor: 0.3 });
          });
        } else if (msg.what === 'drop') {
          p = api.playerPos(msg.id) || at(msg.key);
          api.play('wd_lair_whistle', p, 1);
          if (mine(msg.id)) {
            down = api.now();
            api.arena.banner('GOODBYE, AGENT ' + esc(String(api.nameOf(msg.id) || '').toUpperCase()), 'Doctor Morrow thanks you for coming', 'area', 2200);
          }
        } else if (msg.what === 'splash') {
          api.play('wd_lair_splash', msg.p, Math.min(1.2, 0.5 + (msg.h || 20) / 50));
          var big = Math.min(1.6, 0.6 + (msg.h || 20) / 40);
          api.burst([msg.p[0], msg.p[1] + 0.2, msg.p[2]], { n: Math.round(34 * big), colours: ['#eafffd', '#7ff0ea', '#ffffff'], size: 0.5, speed: 9 * big, up: 17 * big, life: 1.3, gravity: 34, kind: 'sph', m: 'glass', a: 0.85, floor: 0.2, spin: 0 });
          api.burst([msg.p[0], msg.p[1] + 0.2, msg.p[2]], { n: 12, colours: ['#ffffff'], size: 0.7, speed: 3, up: 26 * big, life: 1.0, gravity: 40, kind: 'sph', m: 'glass', a: 0.8, floor: 0.2, spin: 0 });
          [5, 10, 16].forEach(function (r, i) { api.ring([msg.p[0], msg.p[1] + 0.05, msg.p[2]], { to: r * big, life: 0.9 + i * 0.5, colour: '#eafffd', a: 0.8 }); });
          if (mine(msg.id)) {
            down = null; land = api.now();
            marks = { s: msg.s || [], at: api.now() };
            var total = marks.s.reduce(function (a, b) { return a + b; }, 0);
            setTimeout(function () {
              if (!marks) return;
              api.arena.banner('THE JURY: ' + marks.s.map(num).join(' &nbsp; '), total > 250 ? 'A round of applause' : (total > 165 ? 'Knees together next time' : 'They have seen worse. Not today'), total > 200 ? 'go' : 'area', 3000);
              if (total > 200) api.play('wd_applause', null, 0.7);
            }, 900);
          }
        } else if (msg.what === 'button') {
          api.arena.banner('SOMEBODY HAS PRESSED THE BUTTON', 'The floor of ' + esc(msg.where || 'a room') + ' is opening', 'red', 2400);
          api.play('wd_lair_button', null, 0.8);
        } else if (msg.what === 'noted') {
          api.arena.banner('YOUR SUGGESTION HAS BEEN NOTED', '', 'area', 1600);
        } else if (msg.what === 'lights') {
          lights = api.now();
          if (msg.p && Math.hypot(msg.p[0] - me[0], (msg.p[1] - me[1]) * 1.5, msg.p[2] - me[2]) < 60) {
            api.arena.banner('SELF-DESTRUCT IN 008', '', 'red', 1500); api.play('wd_lair_alarm', msg.p, 0.7);
            setTimeout(function () { api.arena.banner('SORRY. THAT WAS THE LIGHTS', 'The label has always been right', 'area', 2400); }, 1700);
          } else lights = -99;
        }
      },
      step: function (dt) {
        var since = api.now() - lights, off = since > 0.2 && since < 1.9 ? 0.85 : 0;
        dark += ((api.on() ? 0.1 : 0) - dark) * Math.min(1, dt * 3);
        if (!api.on() && !off) return dark > 0.01 ? { dark: dark } : null;
        // the beacons going round: a red wash, never enough to hide anybody
        return { dark: Math.max(dark, off), veil: off ? '#05060c' : 'radial-gradient(ellipse at center, rgba(255,40,20,0) 45%, rgba(255,40,20,0.5) 100%)',
                 veilAlpha: off ? 0.5 : 0.22 + 0.16 * Math.sin(api.now() * 5) };
      },
      draw: function (renderer, dt, time) {
        var h = list(), me = api.eye(), red = api.rgb('#ff3a1e'), amber = api.rgb('#ffc52e'), aqua = api.rgb('#7ffcf0'), i, k;
        for (i = 0; i < h.length; i++) {
          var key = h[i].key, p = h[i].p, b = blink[key], o = open[key], x = p[0], y = p[1], z = p[2];
          if (Math.hypot(x - me[0], y - me[1], z - me[2]) > 120) continue;
          if (b) {
            var beat = Math.sin((api.now() - b) * 24) > 0;
            renderer.pushRaw('box', x, y + 0.1, z, 0, 0, 0, 6.0, 0.05, 6.0, beat ? red : amber, beat ? 0.62 : 0.3, 0, 2, 0, null);
            for (k = 0; k < 4; k++) {
              var sx = k & 1 ? 3.25 : -3.25, sz = k & 2 ? 3.25 : -3.25;
              renderer.pushRaw('box', x + sx, y + 0.3, z + sz, 0, 0, 0, 0.62, 0.5, 0.62, beat ? red : amber, 1, 0, 2, 0, null);
              renderer.pushRaw('box', x + sx, y + 2.6, z + sz, 0, 0, 0, 0.3, 4.6, 0.3, red, beat ? 0.34 : 0.12, 0, 2, 0, null);
            }
            // rails of light, so that it reads from across a room
            for (k = 0; k < 2; k++) {
              renderer.pushRaw('box', x + (k ? 3.25 : -3.25), y + 1.3, z, 0, 0, 0, 0.14, 2.2, 6.4, red, beat ? 0.26 : 0.08, 0, 2, 0, null);
              renderer.pushRaw('box', x, y + 1.3, z + (k ? 3.25 : -3.25), 0, 0, 0, 6.4, 2.2, 0.14, red, beat ? 0.26 : 0.08, 0, 2, 0, null);
            }
          } else if (o) {
            // the light of the pool coming up the shaft
            renderer.pushRaw('box', x, y - 2.2, z, 0, 0, 0, 5.7, 4.0, 5.7, aqua, 0.16, 0, 2, 0, null);
            for (k = 0; k < 2; k++) {
              renderer.pushRaw('box', x + (k ? 3.25 : -3.25), y + 0.12, z, 0, 0, 0, 0.5, 0.16, 7.0, red, 0.95, 0, 2, 0, null);
              renderer.pushRaw('box', x, y + 0.12, z + (k ? 3.25 : -3.25), 0, 0, 0, 6.0, 0.16, 0.5, red, 0.95, 0, 2, 0, null);
            }
          }
        }
        // on the way down: the shaft going past
        var vel = api.client.local && api.client.local.vel;
        if (vel && vel[1] < -26) {
          for (i = 0; i < 16; i++) {
            var a = i * 2.399, r = 1.7 + (i % 3) * 0.5, u = (time * 2.4 + i * 0.137) % 1;
            renderer.pushRaw('box', me[0] + Math.sin(a) * r, me[1] - 9 + u * 18, me[2] + Math.cos(a) * r, 0, 0, 0, 0.06, 2.8, 0.06, aqua, 0.5, 0, 2, 0, null);
          }
        }
      },
      prompt: function () {
        var me = api.client.local && api.client.local.pos, key, p;
        if (!me) return '';
        for (key in blink) { p = at(key); if (p && Math.abs(me[0] - p[0]) < 4 && Math.abs(me[2] - p[2]) < 4 && Math.abs(me[1] - p[1]) < 3) return '<b style="color:#ff6a4a">GET OFF THE STRIPES!</b>'; }
        return '';
      },
      jolt: function () {
        var k = api.now() - land;
        if (k > 0.5) return null;
        return [0, -0.9 * Math.exp(-7 * k) * Math.cos(k * 20), 0, 0];
      },
      hud: function (tw) { return tw.out ? '<b>' + tw.out + '</b> out through the floor' : ''; },
      solids: { con: flap, lou: flap, cas: flap, gan: { move: 'flap', axis: 'z', secs: 0.28 }, ctl: flap, lab: flap, cnt: flap, rec: flap }
    };
  });

  // ============================================================== sounds
  var GA = global.GameAudio;
  if (GA && GA.register) {
    GA.register('wd_lair_alarm', function (vol) {
      // two notes, twice, the second a little flat: it was put in by a cousin
      [0, 420, 840, 1260].forEach(function (d, i) {
        this.later(d, function () {
          this.tone({ type: 'square', freq: i % 2 ? 415 : 622, dur: 0.36, gain: 0.045 * vol });
          this.tone({ type: 'sawtooth', freq: i % 2 ? 208 : 311, dur: 0.36, gain: 0.03 * vol });
        });
      }, this);
    });
    GA.register('wd_lair_purr', function (vol) {
      for (var i = 0; i < 22; i++) {
        this.later(i * 62, function () { this.noise({ filter: 'lowpass', freq: 240, freqEnd: 120, dur: 0.045, gain: 0.2 * vol }); });
      }
      this.tone({ type: 'sine', freq: 62, freqEnd: 54, dur: 1.4, gain: 0.05 * vol });
    });
    GA.register('wd_lair_beep', function (vol) {
      [0, 180, 360, 520, 650, 760].forEach(function (d) {
        this.later(d, function () { this.tone({ type: 'square', freq: 1180, dur: 0.07, gain: 0.035 * vol }); });
      }, this);
    });
    GA.register('wd_lair_hatch', function (vol) {
      // a bolt, then two leaves of steel against the shaft
      this.noise({ filter: 'highpass', freq: 2600, dur: 0.05, gain: 0.16 * vol });
      this.later(70, function () {
        this.noise({ filter: 'lowpass', freq: 900, freqEnd: 140, dur: 0.3, gain: 0.34 * vol });
        this.tone({ type: 'triangle', freq: 170, freqEnd: 70, dur: 0.4, gain: 0.12 * vol });
      });
    });
    GA.register('wd_lair_whistle', function (vol) {
      // what it always sounds like when somebody goes down a hole
      this.tone({ type: 'sine', freq: 1500, freqEnd: 260, dur: 1.15, gain: 0.07 * vol });
      this.tone({ type: 'triangle', freq: 1510, freqEnd: 262, dur: 1.15, gain: 0.02 * vol });
    });
    GA.register('wd_lair_splash', function (vol) {
      this.noise({ filter: 'lowpass', freq: 2400, freqEnd: 260, dur: 0.6, gain: 0.38 * vol });
      this.tone({ type: 'sine', freq: 120, freqEnd: 48, dur: 0.3, gain: 0.2 * vol });
      [260, 380, 520, 700].forEach(function (d, i) {
        this.later(d, function () { this.tone({ type: 'sine', freq: 520 + i * 130, freqEnd: 900 + i * 160, dur: 0.07, gain: 0.03 * vol }); });
      }, this);
    });
    GA.register('wd_lair_button', function (vol) {
      this.noise({ filter: 'bandpass', freq: 1400, dur: 0.05, gain: 0.25 * vol });
      this.later(90, function () { this.tone({ type: 'sawtooth', freq: 150, dur: 0.5, gain: 0.06 * vol }); });
    });
    GA.register('wd_lair_zap', function (vol) {
      for (var i = 0; i < 7; i++) this.later(i * 48, function () { this.noise({ filter: 'bandpass', freq: 2400 + Math.random() * 2600, dur: 0.05, gain: 0.12 * vol }); });
      this.tone({ type: 'sawtooth', freq: 98, freqEnd: 110, dur: 0.4, gain: 0.03 * vol });
    });
    GA.register('wd_lair_boing', function (vol) {
      this.tone({ type: 'triangle', freq: 130, freqEnd: 560, dur: 0.34, gain: 0.14 * vol });
      this.later(240, function () { this.tone({ type: 'triangle', freq: 560, freqEnd: 180, dur: 0.5, gain: 0.06 * vol }); });
    });
    GA.register('wd_lair_train', function (vol) {
      // a hum going by under the ceiling, and two notes for the doors
      this.noise({ filter: 'bandpass', freq: 420, freqEnd: 250, dur: 2.0, gain: 0.07 * vol });
      this.tone({ type: 'sine', freq: 220, freqEnd: 185, dur: 2.0, gain: 0.03 * vol });
      this.later(1500, function () { this.tone({ type: 'sine', freq: 784, dur: 0.3, gain: 0.03 * vol }); });
      this.later(1750, function () { this.tone({ type: 'sine', freq: 622, dur: 0.5, gain: 0.03 * vol }); });
    });
    GA.register('wd_lair_organ', function (vol) {
      // a bar of something grave, in D minor, made up on the spot
      [[0, 147], [0, 220], [420, 262], [700, 247], [980, 220], [1260, 208], [1540, 220], [1540, 147], [1540, 349]].forEach(function (n) {
        this.later(n[0], function () {
          this.tone({ type: 'square', freq: n[1], dur: 0.62, gain: 0.014 * vol });
          this.tone({ type: 'sine', freq: n[1] * 2, dur: 0.62, gain: 0.018 * vol });
        });
      }, this);
    });
    GA.register('wd_lair_rotor', function (vol) {
      for (var i = 0; i < 20; i++) this.later(i * 115, function () { this.noise({ filter: 'lowpass', freq: 260, freqEnd: 90, dur: 0.07, gain: 0.16 * vol }); });
    });
  }

  // ==== arrival and picture ====
  var Intro = global.AreaIntro;
  if (Intro) {
    var K = Intro.kit, seg = K.seg;
    Intro.register('wd_lair', {
      name: "Doctor Morrow's Volcano", tagline: 'A housewarming, 1966. Mind the floor.', accent: '#f57c1f',
      cues: [[0.5, 'wd_lair_purr', 0.8], [2.4, 'wd_lair_hatch', 0.8]], shakes: [[2.4, 4, 0.3]], tagY: 800, tagAt: 3.4,
      setup: function () { return {}; },
      draw: function (ctx, t) {
        ctx.fillStyle = '#f57c1f'; ctx.fillRect(0, 0, K.VW, K.VH);
        ctx.fillStyle = '#ffc52e'; ctx.beginPath(); ctx.arc(800, 430, 300 * K.outCubic(seg(t, 0, 1.2)), 0, TAU); ctx.fill();
        ctx.fillStyle = '#5e3b48'; ctx.beginPath(); ctx.moveTo(200, 900); ctx.lineTo(640, 360); ctx.lineTo(960, 360); ctx.lineTo(1400, 900); ctx.fill();
        ctx.fillStyle = '#12a39c'; ctx.fillRect(0, 820, K.VW, 80);
      },
      title: function (ctx, t, d, run) {
        ctx.globalAlpha = run.alpha * seg(t, 2.4, 3.0); ctx.fillStyle = '#f6f2ea'; ctx.textAlign = 'center';
        ctx.font = 'bold ' + K.fitSize(ctx, run.info.name || '', 'bold #px Verdana', 92, 1400, 0.04) + 'px Verdana';
        ctx.fillText(run.info.name || "Doctor Morrow's Volcano", 800, 230); ctx.textAlign = 'left'; ctx.globalAlpha = 1;
      }
    });
  }
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    Thumbs.registerWorld('wd_lair', {
      sky: { top: '#6d72c6', horizon: '#ffac78', sun: [-0.5, 0.4, 0.78], clouds: 0.5, tint: '#ffdcb8' },
      camera: [[18, 12, 22], [0, 5, 0], 50],
      build: function (parts, k) {
        k.box([0, -0.5, 0], [70, 1, 70], '#3fd0c4'); k.box([-8, 1, -6], [12, 3, 12], '#6a424c'); k.box([8, 1, -6], [12, 3, 12], '#74494f');
        k.shape('cyl', [0, 7, -6], [6, 12, 6], '#f6f2ea'); k.shape('hemi', [0, 15, -6], [6, 5, 6], '#f6f2ea');
        k.shape('cone', [-1.7, 18, -6], [1.8, 2.4, 1.4], '#f6f2ea'); k.shape('cone', [1.7, 18, -6], [1.8, 2.4, 1.4], '#f6f2ea');
        k.player(-6, 6, 0.8, { anim: 'run', time: 0.3 }); k.player(6, 7, -2.4, { anim: 'idle', time: 0.4 });
      }
    });
  }
})(window);
