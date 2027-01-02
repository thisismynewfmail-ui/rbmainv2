/* Whirligig Hill -- Last Light's hill of wind machines: its painted signs,
   its sounds, its moving scenery, its arrival scene and its world-page
   picture (app/game/maps/lastlight/whirligig.py builds the place and names
   the rigs). */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2;

  // ================================================================ painting
  var T = global.Textures;
  if (T && T.registerPainter) {
    var paint = T.registerPainter;
    var seeded = function (seed) {
      var s = (seed * 7919) % 2147483647;
      return function () { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; };
    };

    /* Dry-stone wall, over whatever colour the wall is: courses of flat
       stones, dark in the joints, light along their tops, moss in a few. */
    var stones = function (seed) {
      return function (c) {
        var r = seeded(seed), y = 0, row = 0;
        c.fillStyle = 'rgba(48,36,28,0.62)'; c.fillRect(0, 0, 128, 128);
        while (y < 128) {
          var h = 15 + Math.floor(r() * 12), x = -Math.floor(r() * 26);
          while (x < 128) {
            var w = 18 + Math.floor(r() * 30), k = r();
            c.clearRect(x + 1.5, y + 1.5, w - 3, h - 3);
            c.fillStyle = k < 0.33 ? 'rgba(255,240,214,0.20)' : (k < 0.62 ? 'rgba(60,44,36,0.20)' : 'rgba(128,120,120,0.16)');
            c.fillRect(x + 1.5, y + 1.5, w - 3, h - 3);
            c.fillStyle = 'rgba(255,248,226,0.34)'; c.fillRect(x + 3, y + 2, w - 7, 2.4);
            c.fillStyle = 'rgba(40,28,22,0.32)'; c.fillRect(x + 3, y + h - 5, w - 6, 3);
            if (r() < 0.16) { c.fillStyle = 'rgba(110,142,52,0.55)'; c.fillRect(x + 3, y + 2, w * 0.6, 4 + r() * 4); }
            x += w;
          }
          y += h; row++;
        }
      };
    };
    paint('whirligig_stones', stones(3));
    paint('whirligig_stones2', stones(11));

    /* The bank round the farm, cut through: turf roots at the top, bands of
       clay and gravel, a stone or two. */
    paint('whirligig_strata', function (c) {
      var r = seeded(5);
      for (var k = 0; k < 7; k++) {
        var y = 14 + k * 17 + r() * 5;
        c.fillStyle = k % 2 ? 'rgba(255,226,176,0.18)' : 'rgba(40,24,16,0.24)';
        c.beginPath(); c.moveTo(0, y);
        for (var x = 0; x <= 128; x += 16) c.lineTo(x, y + Math.sin(x * 0.1 + k) * 3);
        c.lineTo(128, y + 9); c.lineTo(0, y + 9); c.closePath(); c.fill();
      }
      for (k = 0; k < 16; k++) {
        c.fillStyle = k % 3 ? 'rgba(214,196,164,0.5)' : 'rgba(60,44,34,0.5)';
        c.fillRect(r() * 120, 24 + r() * 96, 5 + r() * 8, 3 + r() * 4);
      }
      c.fillStyle = 'rgba(70,96,34,0.9)'; c.fillRect(0, 0, 128, 7);
      for (k = 0; k < 40; k++) c.fillRect(r() * 128, 5, 1.6, 4 + r() * 13);
    });

    /* Upright boards: joints, nail heads, weather. */
    paint('whirligig_boards', function (c) {
      var r = seeded(9);
      for (var k = 0; k < 8; k++) {
        c.fillStyle = r() < 0.5 ? 'rgba(255,220,190,' + (0.03 + r() * 0.07) + ')' : 'rgba(30,4,2,' + (0.03 + r() * 0.1) + ')';
        c.fillRect(k * 16, 0, 16, 128);
        c.fillStyle = 'rgba(30,6,4,0.5)'; c.fillRect(k * 16, 0, 1.8, 128);
        c.fillStyle = 'rgba(255,214,190,0.16)'; c.fillRect(k * 16 + 1.8, 0, 1.2, 128);
        c.fillStyle = 'rgba(20,10,8,0.5)';
        c.fillRect(k * 16 + 4, 12, 1.8, 1.8); c.fillRect(k * 16 + 11, 12, 1.8, 1.8);
        c.fillRect(k * 16 + 4, 112, 1.8, 1.8); c.fillRect(k * 16 + 11, 112, 1.8, 1.8);
      }
    });

    /* Barn quilts: squares painted big enough to read from the road. */
    var quilt = function (pal, fn) {
      return function (c) {
        c.fillStyle = pal[0]; c.fillRect(0, 0, 128, 128);
        fn(c, pal);
        c.strokeStyle = pal[1]; c.lineWidth = 7; c.strokeRect(3.5, 3.5, 121, 121);
      };
    };
    var tri = function (c, col, pts) {
      c.fillStyle = col; c.beginPath(); c.moveTo(pts[0], pts[1]); c.lineTo(pts[2], pts[3]); c.lineTo(pts[4], pts[5]);
      c.closePath(); c.fill();
    };
    paint('whirligig_quilt1', quilt(['#f2ead8', '#1f5f9a', '#ffb02e', '#c4322a'], function (c, p) {   // a pinwheel
      for (var i = 0; i < 2; i++) for (var j = 0; j < 2; j++) {
        c.save(); c.translate(36 + i * 56, 36 + j * 56);
        for (var q = 0; q < 4; q++) {
          c.rotate(Math.PI / 2);
          tri(c, p[1 + (q % 2) * 2], [0, 0, 26, 0, 26, 26]);
          tri(c, p[2], [0, 0, 26, 0, 0, -26]);
        }
        c.restore();
      }
    }));
    paint('whirligig_quilt2', quilt(['#ffb02e', '#8a2a5a', '#f2ead8', '#2f7f86'], function (c, p) {   // a star
      c.save(); c.translate(64, 64);
      for (var q = 0; q < 8; q++) {
        c.rotate(Math.PI / 4);
        tri(c, q % 2 ? p[1] : p[3], [0, 0, 18, -22, 0, -54]);
        tri(c, q % 2 ? p[2] : p[1], [0, 0, -18, -22, 0, -54]);
      }
      c.restore();
    }));

    // ---- road signs, on a bare steel plate: the plate shows at the corners
    var diamond = function (c, fill, rim) {
      c.save(); c.translate(64, 64); c.rotate(Math.PI / 4);
      c.fillStyle = rim; c.fillRect(-43, -43, 86, 86);
      c.fillStyle = fill; c.fillRect(-39, -39, 78, 78);
      c.restore();
    };
    var word = function (c, s, x, y, size, col, squeeze) {
      c.save(); c.translate(x, y); c.scale(squeeze || 1, 1);
      c.font = '900 ' + size + 'px Arial, Helvetica, sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle';
      c.fillStyle = col; c.fillText(s, 0, 0); c.restore();
    };
    var octagon = function (c, r, col) {
      c.fillStyle = col; c.beginPath();
      for (var k = 0; k < 8; k++) { var a = (k + 0.5) * TAU / 8; c.lineTo(64 + Math.cos(a) * r, 64 + Math.sin(a) * r); }
      c.closePath(); c.fill();
    };
    var bolts = function (c) {
      c.fillStyle = 'rgba(40,44,52,0.75)';
      c.fillRect(61, 7, 6, 6); c.fillRect(61, 115, 6, 6);
    };
    paint('whirligig_s_stop', function (c) {
      octagon(c, 62, '#f6f2ee'); octagon(c, 57, '#c8201c'); word(c, 'STOP', 64, 66, 40, '#ffffff', 0.92); bolts(c);
    });
    paint('whirligig_go', function (c) {
      octagon(c, 63, '#f6f2ee'); octagon(c, 58, '#c8201c');
      word(c, 'GO ON', 64, 48, 33, '#ffffff', 0.94); word(c, 'THEN', 64, 83, 36, '#ffffff', 0.94);
    });
    paint('whirligig_s_yield', function (c) {
      tri(c, '#c8201c', [4, 14, 124, 14, 64, 122]); tri(c, '#f8f6f0', [27, 27, 101, 27, 64, 94]);
      word(c, 'YIELD', 64, 42, 20, '#c8201c');
    });
    paint('whirligig_s_deer', function (c) {
      diamond(c, '#f2b81e', '#26221a'); c.fillStyle = '#26221a';
      c.save(); c.translate(64, 66); c.rotate(-0.3);
      c.fillRect(-20, -8, 36, 15); c.fillRect(12, -26, 8, 22); c.fillRect(14, -31, 18, 10);
      c.fillRect(-32, 0, 16, 5); c.fillRect(-34, 0, 5, 12); c.fillRect(12, 2, 16, 5); c.fillRect(24, 2, 5, 14);
      c.fillRect(-24, -14, 8, 8); c.fillRect(17, -40, 3, 11); c.fillRect(25, -40, 3, 11); c.fillRect(12, -40, 8, 3); c.fillRect(25, -40, 9, 3);
      c.restore();
    });
    paint('whirligig_s_curve', function (c) {
      diamond(c, '#f2b81e', '#26221a'); c.strokeStyle = '#26221a'; c.lineWidth = 10;
      c.beginPath(); c.moveTo(48, 98); c.lineTo(48, 76); c.quadraticCurveTo(48, 58, 66, 58); c.quadraticCurveTo(80, 58, 80, 46); c.stroke();
      tri(c, '#26221a', [64, 48, 96, 48, 80, 24]);
    });
    paint('whirligig_s_slow', function (c) { diamond(c, '#f0762a', '#26221a'); word(c, 'SLOW', 64, 66, 30, '#26221a'); });
    paint('whirligig_s_nou', function (c) {
      c.fillStyle = '#f8f6f0'; c.fillRect(4, 4, 120, 120);
      c.strokeStyle = '#16181c'; c.lineWidth = 11; c.beginPath(); c.moveTo(46, 94); c.lineTo(46, 58); c.arc(62, 58, 16, Math.PI, 0); c.lineTo(78, 74); c.stroke();
      tri(c, '#16181c', [62, 72, 94, 72, 78, 94]);
      c.strokeStyle = '#c8201c'; c.lineWidth = 11; c.beginPath(); c.arc(64, 64, 50, 0, TAU); c.moveTo(29, 29); c.lineTo(99, 99); c.stroke();
    });
    paint('whirligig_s_route', function (c) {
      c.fillStyle = '#16181c'; c.fillRect(2, 2, 124, 124); c.fillStyle = '#f8f6f0';
      c.beginPath(); c.moveTo(20, 22); c.quadraticCurveTo(40, 30, 64, 14); c.quadraticCurveTo(88, 30, 108, 22);
      c.quadraticCurveTo(122, 60, 104, 92); c.quadraticCurveTo(86, 108, 64, 118); c.quadraticCurveTo(42, 108, 24, 92); c.quadraticCurveTo(6, 60, 20, 22);
      c.fill(); word(c, '9', 64, 70, 74, '#16181c');
    });
    paint('whirligig_s_arrow', function (c) {
      c.fillStyle = '#f2b81e'; c.fillRect(2, 2, 124, 124); c.fillStyle = '#16181c'; c.fillRect(14, 50, 58, 28);
      tri(c, '#16181c', [68, 22, 68, 106, 116, 64]);
    });
    /* Chevrons, end to end round a parapet. */
    paint('whirligig_chevron', function (c) {
      c.fillStyle = '#f2b01e'; c.fillRect(0, 0, 128, 128);
      c.fillStyle = '#1c1c20';
      for (var k = -1; k < 3; k++) {
        c.beginPath(); c.moveTo(k * 64, 0); c.lineTo(k * 64 + 32, 0); c.lineTo(k * 64 + 64, 64); c.lineTo(k * 64 + 32, 128);
        c.lineTo(k * 64, 128); c.lineTo(k * 64 + 32, 64); c.closePath(); c.fill();
      }
    });
    /* A reflector: a button of cut plastic, lit from in front. */
    var jewel = function (c, x, y, rx, ry, col) {
      c.save(); c.translate(x, y); c.scale(rx, ry);
      c.fillStyle = 'rgba(20,20,26,0.85)'; c.beginPath(); c.arc(0, 0, 1.08, 0, TAU); c.fill();
      c.fillStyle = col; c.beginPath(); c.arc(0, 0, 0.92, 0, TAU); c.fill();
      c.fillStyle = 'rgba(255,255,255,0.34)';
      c.beginPath(); c.arc(-0.2, -0.24, 0.5, 0, TAU); c.fill();
      c.fillStyle = 'rgba(255,255,255,0.85)'; c.beginPath(); c.arc(-0.28, -0.32, 0.18, 0, TAU); c.fill();
      c.fillStyle = 'rgba(0,0,0,0.16)'; c.beginPath(); c.arc(0.16, 0.24, 0.5, 0, Math.PI); c.fill();
      c.restore();
    };
    var GEMS = ['#ff3a2c', '#ffae2a', '#f6faff', '#2ee07e', '#4aa8ff'];
    paint('whirligig_jewels', function (c) {
      var r = seeded(21);
      for (var i = 0; i < 6; i++) for (var j = 0; j < 6; j++) jewel(c, 10.7 + i * 21.3, 10.7 + j * 21.3, 8.6, 8.6, GEMS[Math.floor(r() * 5)]);
    });
    /* The same on a sail: rows of them, squeezed for a blade three times as
       long as it is wide (tile3), and for a square one (tile1). */
    paint('whirligig_tile3', function (c) {
      for (var i = 0; i < 6; i++) for (var j = 0; j < 2; j++) {
        jewel(c, 12 + i * 20.8, 36 + j * 56, 6.6, 19.8, GEMS[[0, 1, 2, 1, 0, 3][(i + j * 3) % 6]]);
      }
    });
    paint('whirligig_tile1', function (c) {
      for (var i = 0; i < 3; i++) for (var j = 0; j < 3; j++) jewel(c, 22 + i * 42, 22 + j * 42, 15, 15, GEMS[(i + j * 2) % 4]);
    });
    /* Corrugated iron, going at the edges. */
    paint('whirligig_tin', function (c) {
      var r = seeded(33);
      for (var k = 0; k < 16; k++) {
        c.fillStyle = 'rgba(255,240,220,0.16)'; c.fillRect(k * 8, 0, 3, 128);
        c.fillStyle = 'rgba(30,16,10,0.26)'; c.fillRect(k * 8 + 4, 0, 3, 128);
      }
      for (k = 0; k < 14; k++) {
        c.fillStyle = 'rgba(196,96,40,' + (0.12 + r() * 0.24) + ')';
        var x = Math.floor(r() * 16) * 8, h = 14 + r() * 44;
        c.fillRect(x, 128 - h, 8 + Math.floor(r() * 2) * 8, h); if (k % 3 === 0) c.fillRect(x, 0, 8, h * 0.5);
      }
    });
    /* A picket fence, the gaps clear (drawn as a sticker). */
    paint('whirligig_picket', function (c) {
      c.fillStyle = '#d8d0bc'; c.fillRect(0, 40, 128, 10); c.fillRect(0, 88, 128, 10);
      for (var k = 0; k < 7; k++) {
        var x = 3 + k * 18.3;
        c.fillStyle = '#fbf6ea'; c.fillRect(x, 16, 11, 112);
        c.beginPath(); c.moveTo(x, 16); c.lineTo(x + 5.5, 4); c.lineTo(x + 11, 16); c.fill();
        c.fillStyle = 'rgba(120,104,80,0.28)'; c.fillRect(x + 8.5, 16, 2.5, 112);
      }
    });
    /* The plan of the Great Louella, white on blue. */
    paint('whirligig_plan', function (c) {
      c.fillStyle = '#234680'; c.fillRect(0, 0, 128, 128);
      c.strokeStyle = 'rgba(190,220,255,0.22)'; c.lineWidth = 1;
      for (var k = 0; k <= 16; k++) { c.beginPath(); c.moveTo(k * 8, 0); c.lineTo(k * 8, 128); c.moveTo(0, k * 8); c.lineTo(128, k * 8); c.stroke(); }
      c.strokeStyle = '#eaf4ff'; c.lineWidth = 1.6;
      [34, 28, 11, 4].forEach(function (rr) { c.beginPath(); c.ellipse(52, 44, rr * 0.8, rr, 0, 0, TAU); c.stroke(); });
      for (k = 0; k < 16; k++) {
        var a = k * TAU / 16; c.beginPath(); c.moveTo(52 + Math.cos(a) * 9, 44 + Math.sin(a) * 11); c.lineTo(52 + Math.cos(a) * 27, 44 + Math.sin(a) * 34); c.stroke();
      }
      c.strokeRect(50, 78, 4, 34); c.strokeRect(34, 104, 36, 12);
      c.beginPath(); c.moveTo(92, 10); c.lineTo(92, 78); c.moveTo(88, 10); c.lineTo(96, 10); c.moveTo(88, 78); c.lineTo(96, 78); c.stroke();
      word(c, '118 FT', 107, 44, 9, '#eaf4ff', 0.9); word(c, 'LOUELLA', 100, 100, 13, '#eaf4ff', 0.9); word(c, '1 OF 1', 100, 114, 9, '#eaf4ff');
    });
    /* Louella, from memory: a hat, a scarf, a good deal of sky. */
    paint('whirligig_louella', function (c) {
      c.fillStyle = '#b8863a'; c.fillRect(0, 0, 128, 128); c.fillStyle = '#7ac0e0'; c.fillRect(9, 8, 110, 112);
      c.fillStyle = '#f6f2e8'; c.fillRect(16, 26, 30, 8); c.fillRect(24, 20, 16, 8); c.fillRect(88, 40, 26, 7);
      c.fillStyle = '#7da53c'; c.fillRect(9, 96, 110, 24);
      c.fillStyle = '#d8362c'; c.fillRect(42, 82, 44, 38); c.fillStyle = '#e8d0b0'; c.fillRect(50, 46, 28, 34); c.fillRect(58, 78, 12, 8);
      c.fillStyle = '#6a4a2a'; c.fillRect(46, 44, 7, 34); c.fillRect(75, 44, 7, 34);
      c.fillStyle = '#f2b632'; c.fillRect(34, 40, 60, 7); c.fillRect(48, 26, 32, 15); c.fillStyle = '#2f9a9e'; c.fillRect(48, 35, 32, 5);
      c.fillStyle = '#2f9a9e'; c.fillRect(56, 80, 40, 7); c.fillRect(92, 74, 20, 7); c.fillRect(108, 68, 11, 7);
    });
    /* A post-and-rail fence made of what there was (a sticker too). */
    paint('whirligig_rail', function (c) {
      c.fillStyle = '#8a6038'; c.fillRect(0, 26, 128, 14); c.fillRect(0, 74, 128, 14);
      c.fillStyle = '#b98a58'; c.fillRect(0, 26, 128, 4); c.fillRect(0, 74, 128, 4);
      c.fillStyle = '#6e4a2a'; c.fillRect(4, 6, 12, 122); c.fillRect(66, 6, 12, 122);
      c.fillStyle = '#a87c4e'; c.fillRect(4, 6, 4, 122); c.fillRect(66, 6, 4, 122);
      jewel(c, 10, 18, 5, 8, GEMS[0]); jewel(c, 72, 18, 5, 8, GEMS[1]);
    });
    /* Pool tiles. */
    paint('whirligig_tiles', function (c) {
      c.strokeStyle = 'rgba(240,255,255,0.55)'; c.lineWidth = 2;
      for (var k = 0; k <= 8; k++) { c.beginPath(); c.moveTo(k * 16, 0); c.lineTo(k * 16, 128); c.moveTo(0, k * 16); c.lineTo(128, k * 16); c.stroke(); }
      c.fillStyle = 'rgba(20,80,130,0.5)'; for (k = 0; k < 8; k++) c.fillRect(k * 16 + 1, 17 + (k % 2) * 16, 14, 14);
    });
    /* Hub caps, sixteen to a sheet. */
    var caps = function (seed) {
      return function (c) {
        var r = seeded(seed);
        for (var i = 0; i < 4; i++) for (var j = 0; j < 4; j++) {
          var x = 16 + i * 32, y = 16 + j * 32, k = Math.floor(r() * 5);
          c.fillStyle = 'rgba(16,18,26,0.6)'; c.beginPath(); c.arc(x + 1, y + 1.5, 15, 0, TAU); c.fill();
          c.fillStyle = ['#d8dce2', '#c0c6ce', '#e8e2d2', '#aab2bc', '#ccd4dc'][k]; c.beginPath(); c.arc(x, y, 14, 0, TAU); c.fill();
          c.strokeStyle = 'rgba(60,66,78,0.65)'; c.lineWidth = 1.6;
          c.beginPath(); c.arc(x, y, 10.5, 0, TAU); c.stroke();
          if (k === 0 || k === 3) for (var q = 0; q < 12; q++) {
            var a = q * TAU / 12; c.beginPath(); c.moveTo(x + Math.cos(a) * 5.5, y + Math.sin(a) * 5.5); c.lineTo(x + Math.cos(a) * 10, y + Math.sin(a) * 10); c.stroke();
          }
          if (k === 1) { c.fillStyle = 'rgba(60,66,78,0.6)'; for (q = 0; q < 5; q++) { a = q * TAU / 5; c.beginPath(); c.arc(x + Math.cos(a) * 7.4, y + Math.sin(a) * 7.4, 2, 0, TAU); c.fill(); } }
          c.fillStyle = GEMS[Math.floor(r() * 5)]; c.beginPath(); c.arc(x, y, 4.4, 0, TAU); c.fill();
          c.fillStyle = 'rgba(255,255,255,0.75)'; c.beginPath(); c.ellipse(x - 5, y - 7, 5, 2.2, -0.6, 0, TAU); c.fill();
        }
      };
    };
    paint('whirligig_caps', caps(5));
    /* A corn crib: slats, and the cobs behind them. */
    paint('whirligig_crib', function (c) {
      var r = seeded(8);
      for (var y = 0; y < 128; y += 16) {
        c.fillStyle = '#5a3a18'; c.fillRect(0, y + 9, 128, 7);
        for (var x = -4; x < 128; x += 9) {
          c.fillStyle = ['#f6c83a', '#e8b02a', '#ffd85a'][Math.floor(r() * 3)];
          c.fillRect(x + r() * 3, y + 9.5, 7.6, 6);
        }
        c.fillStyle = 'rgba(255,236,200,0.25)'; c.fillRect(0, y, 128, 2); c.fillStyle = 'rgba(40,20,8,0.4)'; c.fillRect(0, y + 8, 128, 1.6);
      }
    });
    /* Standing corn: stalks and long leaves, a cob here and there. */
    var stalks = function (c, seed, clear) {
      var r = seeded(seed);
      if (!clear) { c.fillStyle = 'rgba(20,34,8,0.55)'; c.fillRect(0, 0, 128, 128); }
      for (var k = 0; k < 15; k++) {
        var x = 4 + k * 8.6 + r() * 3, g = r();
        c.strokeStyle = g < 0.5 ? '#86a83a' : '#6e9230'; c.lineWidth = 3.2;
        c.beginPath(); c.moveTo(x, 128); c.lineTo(x + (r() - 0.5) * 4, clear ? 26 + r() * 20 : 0); c.stroke();
        for (var q = 0; q < (clear ? 3 : 5); q++) {
          var y = (clear ? 48 : 14) + q * 25 + r() * 10, s = r() < 0.5 ? -1 : 1, l = 12 + r() * 12;
          c.strokeStyle = ['#9cbc48', '#7ea23a', '#b4c85a'][Math.floor(r() * 3)]; c.lineWidth = 3.4;
          c.beginPath(); c.moveTo(x, y); c.quadraticCurveTo(x + s * l * 0.6, y - 14, x + s * l, y + 5); c.stroke();
        }
        if (!clear && r() < 0.4) { y = 40 + r() * 40; c.fillStyle = '#f2c83a'; c.fillRect(x - 3, y, 6, 15); c.fillStyle = '#a8c050'; c.fillRect(x - 3.6, y + 8, 7.2, 10); }
        if (clear) {
          c.strokeStyle = '#d8b25a'; c.lineWidth = 2.2;
          for (q = -2; q <= 2; q++) { c.beginPath(); c.moveTo(x, 42); c.lineTo(x + q * 4.2, 8 + Math.abs(q) * 6 + r() * 8); c.stroke(); }
        }
      }
    };
    paint('whirligig_corn', function (c) { stalks(c, 13, false); });
    paint('whirligig_tassels', function (c) { stalks(c, 29, true); });
    /* The ends of bottles, laid in mortar with the light behind them. */
    var glass = function (seed, cols) {
      return function (c) {
        var r = seeded(seed);
        c.fillStyle = '#2c2630'; c.fillRect(0, 0, 128, 128);
        for (var j = 0; j < 6; j++) for (var i = 0; i < 6; i++) {
          var x = 11 + i * 21.2 + (j % 2) * 3 - 1.5, y = 11 + j * 21.2, rr = 7.6 + r() * 2, k = Math.floor(r() * cols.length);
          c.fillStyle = 'rgba(120,108,110,0.5)'; c.beginPath(); c.arc(x, y, rr + 1.8, 0, TAU); c.fill();
          c.fillStyle = cols[k]; c.beginPath(); c.arc(x, y, rr, 0, TAU); c.fill();
          c.strokeStyle = 'rgba(255,255,255,0.32)'; c.lineWidth = 1.6; c.beginPath(); c.arc(x, y, rr * 0.62, 0, TAU); c.stroke();
          c.fillStyle = 'rgba(255,255,255,0.55)'; c.beginPath(); c.arc(x - rr * 0.35, y - rr * 0.4, rr * 0.26, 0, TAU); c.fill();
          c.fillStyle = 'rgba(0,0,0,0.18)'; c.beginPath(); c.arc(x + 1, y + 2, rr * 0.9, 0.2, Math.PI - 0.2); c.fill();
        }
      };
    };
    paint('whirligig_glass1', glass(3, ['#2f7ae0', '#3ab0f0', '#2fd0a8', '#6a6af0', '#48c8e8']));
    paint('whirligig_glass2', glass(7, ['#f0962a', '#e85a2a', '#f8c83a', '#c83a3a', '#e87a3a']));
    paint('whirligig_glass3', glass(11, ['#3ac070', '#a8d83a', '#f0e8c0', '#3aa0c0', '#e84a7a', '#f0b83a']));
    /* Long grass and wild flowers, cut out (stickers: the gaps are clear). */
    var blades = function (seed, cols, bloom) {
      return function (c) {
        var r = seeded(seed), k, x, h;
        for (k = 0; k < 64; k++) {
          x = r() * 128; h = 44 + r() * 80; c.fillStyle = cols[Math.floor(r() * cols.length)];
          var lean = (r() - 0.35) * 26;
          c.beginPath(); c.moveTo(x - 2.6, 128); c.quadraticCurveTo(x, 128 - h * 0.6, x + lean, 128 - h); c.quadraticCurveTo(x + 3, 128 - h * 0.5, x + 2.6, 128); c.fill();
        }
        if (bloom) for (k = 0; k < 11; k++) {
          x = 8 + k * 11 + r() * 5; h = 20 + r() * 52;
          c.strokeStyle = '#6a8a2e'; c.lineWidth = 2; c.beginPath(); c.moveTo(x, 128); c.lineTo(x, h); c.stroke();
          bloom(c, x, h, r);
        } else for (k = 0; k < 14; k++) {
          x = r() * 122; h = 8 + r() * 26; c.fillStyle = '#d8c878'; c.fillRect(x, h, 3.4, 15 + r() * 8); c.fillRect(x + 1, h + 12, 1.4, 60);
        }
      };
    };
    paint('whirligig_grass', blades(41, ['#8ab03e', '#a4bc4a', '#7a9c34', '#b8b458', '#94aa42']));
    paint('whirligig_poppies', blades(43, ['#7ea23a', '#94b044', '#6e9230'], function (c, x, y, r) {
      c.fillStyle = r() < 0.75 ? '#e83a2a' : '#f0762a';
      c.fillRect(x - 6, y - 4, 12, 9); c.fillRect(x - 4, y - 7, 8, 14); c.fillStyle = '#2a1a1a'; c.fillRect(x - 2, y - 2, 4, 4);
    }));
    paint('whirligig_daisies', blades(47, ['#7ea23a', '#94b044', '#a8b84a'], function (c, x, y, r) {
      c.fillStyle = r() < 0.6 ? '#fbf6e8' : '#f2c83a';
      c.fillRect(x - 6, y - 2, 12, 4); c.fillRect(x - 2, y - 6, 4, 12); c.fillRect(x - 4.4, y - 4.4, 8.8, 8.8);
      c.fillStyle = '#e8a020'; c.fillRect(x - 2.2, y - 2.2, 4.4, 4.4);
    }));
    /* The board at the foot of the Long Stair. */
    paint('whirligig_guide', function (c) {
      c.fillStyle = '#26221e'; c.fillRect(0, 0, 128, 128);
      var rows = [['HEAVEN', '#f6f0e2'], ['FLYERS', '#7ac0e0'], ['RACES', '#f2b632'], ['BELLS', '#e8742a'], ['BEASTS', '#8ac04a'], ['BARNYARD', '#e87a6a']];
      rows.forEach(function (w, k) {
        c.fillStyle = 'rgba(255,255,255,0.08)'; c.fillRect(34 - k * 5.4, 25 + k * 16.4, 60 + k * 10.8, 14);
        word(c, w[0], 64, 32.4 + k * 16.4, 13, w[1], 0.92);
      });
      word(c, 'LOUELLA', 64, 13, 15, '#ffd84a', 0.94);
    });
    /* A cow, all the way round. */
    paint('whirligig_cow', function (c) {
      var r = seeded(19); c.fillStyle = '#26221f';
      for (var k = 0; k < 9; k++) {
        var x = r() * 118, y = r() * 118, w = 18 + r() * 26, h = 14 + r() * 24;
        c.fillRect(x, y, w, h); c.fillRect(x - 6, y + 5, w + 12, h - 10); c.fillRect(x + 5, y - 5, w - 10, h + 10);
      }
    });
    /* A poster, from when people paid. */
    var poster = function (bg, ink, lines, fn) {
      return function (c) {
        c.fillStyle = bg; c.fillRect(0, 0, 128, 128); c.strokeStyle = ink; c.lineWidth = 4; c.strokeRect(5, 5, 118, 118);
        fn(c);
        lines.forEach(function (l) { word(c, l[0], 64, l[1], l[2], ink, l[3] || 0.9); });
      };
    };
    paint('whirligig_poster1', poster('#f2dca0', '#a8241c', [['SHE TURNS', 64, 22], ['10 CENTS', 112, 15]], function (c) {
      c.save(); c.translate(64, 62);
      for (var k = 0; k < 12; k++) { c.rotate(TAU / 12); c.fillStyle = k % 2 ? '#d8362c' : '#2f9a9e'; c.fillRect(7, -5, 30, 10); }
      c.fillStyle = '#26221e'; c.beginPath(); c.arc(0, 0, 8, 0, TAU); c.fill(); c.restore();
      c.fillStyle = 'rgba(242,220,160,0.92)'; c.fillRect(8, 52, 112, 24);
    }));
  }

  // ================================================================ sounds
  var GA = global.GameAudio;
  if (GA) {
    /* The brake let go: the ratchet runs out, the pipes draw breath, the
       bells come in from the bottom, and then every bicycle horn there is. */
    GA.register('ll_whirligig_louella', function (vol) {
      for (var i = 0; i < 9; i++) {
        this.later(i * i * 9, function () { this.tone({ type: 'square', freq: 190, freqEnd: 90, dur: 0.06, gain: 0.08 * vol }); });
      }
      this.later(500, function () {
        [131, 196, 262, 330, 392].forEach(function (f, k) {
          this.tone({ type: 'triangle', freq: f * 0.86, freqEnd: f, dur: 3.6, gain: (0.05 - k * 0.006) * vol });
        }, this);
        this.noise({ filter: 'bandpass', freq: 700, freqEnd: 2200, dur: 3.4, gain: 0.06 * vol });
      });
      [523, 659, 784, 1047, 784, 1047, 1319, 1047, 1319, 1568].forEach(function (f, k) {
        this.later(900 + k * 230, function () {
          this.tone({ type: 'sine', freq: f, dur: 1.4, gain: 0.05 * vol });
          this.tone({ type: 'sine', freq: f * 2.76, dur: 0.5, gain: 0.018 * vol });
        });
      }, this);
      for (i = 0; i < 14; i++) {
        this.later(1700 + (i * 173) % 1900, function () {
          var f = [349, 392, 440, 494, 330][(vol * 1000 + i * 7) % 5 | 0] || 392;
          this.tone({ type: 'square', freq: f, freqEnd: f * 0.92, dur: 0.16, gain: 0.03 * vol });
          this.tone({ type: 'sawtooth', freq: f * 1.5, freqEnd: f * 1.36, dur: 0.14, gain: 0.018 * vol });
        });
      }
    });
    GA.register('ll_whirligig_gust', function (vol) {
      this.noise({ filter: 'bandpass', freq: 320, freqEnd: 780, dur: 1.5, gain: 0.07 * vol });
      this.later(1200, function () { this.noise({ filter: 'bandpass', freq: 780, freqEnd: 300, dur: 1.7, gain: 0.06 * vol }); });
    });
    GA.register('ll_whirligig_creak', function (vol) {
      this.tone({ type: 'sawtooth', freq: 240, freqEnd: 190, dur: 0.34, gain: 0.022 * vol });
      this.later(380, function () { this.tone({ type: 'sawtooth', freq: 200, freqEnd: 262, dur: 0.3, gain: 0.02 * vol }); });
    });
    GA.register('ll_whirligig_clack', function (vol) {
      for (var i = 0; i < 4; i++) {
        this.later(i * 120, function () { this.noise({ filter: 'bandpass', freq: 1500, freqEnd: 800, dur: 0.045, gain: 0.07 * vol }); });
      }
    });
    GA.register('ll_whirligig_chimes', function (vol) {
      [1047, 1319, 1568, 1175, 1760].forEach(function (f, k) {
        this.later((k * 137) % 520, function () { this.tone({ type: 'sine', freq: f, dur: 1.1, gain: 0.018 * vol }); });
      }, this);
    });
    GA.register('ll_whirligig_bell', function (vol) {
      [[294, 0.08, 2.8], [588, 0.04, 2.0], [811, 0.03, 1.5], [1180, 0.02, 0.9]].forEach(function (p) {
        this.tone({ type: 'sine', freq: p[0], dur: p[2], gain: p[1] * vol });
      }, this);
    });
    GA.register('ll_whirligig_kick', function (vol) {
      this.tone({ type: 'triangle', freq: 210, freqEnd: 70, dur: 0.16, gain: 0.12 * vol });
      this.later(90, function () { this.tone({ type: 'sine', freq: 420, freqEnd: 900, dur: 0.24, gain: 0.03 * vol }); });
    });
    GA.register('ll_whirligig_horn', function (vol) {
      this.tone({ type: 'square', freq: 392, freqEnd: 350, dur: 0.2, gain: 0.05 * vol });
      this.later(230, function () { this.tone({ type: 'square', freq: 370, freqEnd: 320, dur: 0.26, gain: 0.05 * vol }); });
    });
    GA.register('ll_whirligig_band', function (vol) {
      // two bars of something in three-four, on wood and wind
      [[0, 196], [230, 294], [460, 294], [700, 175], [930, 262], [1160, 262], [1400, 196], [1630, 294], [1860, 247]].forEach(function (n, k) {
        this.later(n[0], function () {
          this.tone({ type: k % 3 ? 'triangle' : 'sawtooth', freq: n[1], dur: 0.17, gain: (k % 3 ? 0.03 : 0.022) * vol });
          if (k % 3) this.noise({ filter: 'highpass', freq: 3200, dur: 0.04, gain: 0.02 * vol });
          else this.tone({ type: 'sine', freq: n[1] / 2, freqEnd: n[1] / 2.4, dur: 0.2, gain: 0.05 * vol });
        });
      }, this);
    });
    GA.register('ll_whirligig_bark', function (vol) {
      for (var i = 0; i < 2; i++) {
        this.later(i * 240, function () {
          this.tone({ type: 'sawtooth', freq: 420, freqEnd: 210, dur: 0.11, gain: 0.06 * vol });
          this.noise({ filter: 'bandpass', freq: 900, freqEnd: 500, dur: 0.1, gain: 0.05 * vol });
        });
      }
    });
    GA.register('ll_whirligig_works', function (vol) {
      this.tone({ type: 'sawtooth', freq: 58, dur: 1.5, gain: 0.02 * vol });
      for (var i = 0; i < 5; i++) {
        this.later(i * 290, function () { this.noise({ filter: 'lowpass', freq: 520, freqEnd: 200, dur: 0.08, gain: 0.07 * vol }); });
      }
    });
    GA.register('ll_whirligig_moo', function (vol) {
      this.tone({ type: 'sawtooth', freq: 130, freqEnd: 165, dur: 0.5, gain: 0.05 * vol });
      this.later(480, function () { this.tone({ type: 'sawtooth', freq: 165, freqEnd: 105, dur: 0.9, gain: 0.05 * vol }); });
    });
  }

  // ================================================================= rigs
  var Rigs = global.Rigs;
  if (Rigs) {
    var frame = Rigs.frame, child = Rigs.child, point = Rigs.point, rgb = Rigs.rgb;
    var hash = Rigs.hash, clamp = Rigs.clamp, wander = Rigs.wander;
    var approach = Rigs.approach, approachAngle = Rigs.approachAngle;
    var sin = Math.sin, cos = Math.cos, PI = Math.PI;
    var RED = '#d8362c', CREAM = '#f4e8cc', YELLOW = '#f2b632', TEAL = '#2f9a9e', BLUE = '#2f6ad0', ORANGE = '#e8742a',
        GREEN = '#3a9a4a', WHITE = '#f6f2e8', PINK = '#ee7f9c', BLACK = '#26242a', WOODY = '#8a5f38', SKIN = '#d8b48a', STEELY = '#aab0b8';
    var WINDWARD = Math.PI + 0.25, JEWEL = ['#ff3b2e', '#ffb02e', '#f4f8ff', '#2ee07e', '#3aa4ff'];

    // ---------------------------------------------------------- the wind
    /* One wind for the whole hill: a steady blow with gusts in it.  ``turn``
       is how far it has wound a wheel by now -- the gusts integrated, so a
       wheel speeds up and slows down and never jumps -- and it reaches the
       top of the hill a moment after the bottom (``late``).  When the brake
       comes off the Great Louella everything goes with her. */
    var GUSTS = [[0.34, 0.211, 1.1], [0.26, 0.477, 2.9], [0.16, 0.93, 0.4], [0.18, 0.071, 4.2]];
    var W = { at: -1, extra: 0, lure: -1e9, spin: 0, ox: 0, oz: 0 };
    function wind(t) {
      if (t === W.at) return;
      var dt = W.at < 0 ? 0 : clamp(t - W.at, 0, 0.1), u = t - W.lure;
      W.at = t;
      W.spin = u < 0 ? 0 : (u < 2.5 ? u / 2.5 : (u < 16 ? 1 : Math.max(0, 1 - (u - 16) / 7)));
      W.extra += W.spin * 4.2 * dt;
    }
    function late(p) { return ((p[0] - W.ox) * 0.25 + (p[2] - W.oz) * 0.97 + 280) / 62; }
    function turn(t, by) {
      wind(t);
      var u = t - (by || 0), v = 0.9 * u;
      for (var i = 0; i < 4; i++) v -= GUSTS[i][0] / GUSTS[i][1] * cos(GUSTS[i][1] * u + GUSTS[i][2]);
      return v + W.extra;
    }
    function force(t, by) {                 // 0 (a lull) .. about 1.8, and more for the lure
      var u = t - (by || 0), v = 0.9;
      for (var i = 0; i < 4; i++) v += GUSTS[i][0] * sin(GUSTS[i][1] * u + GUSTS[i][2]);
      return Math.max(0.05, v) + W.spin * 1.5;
    }

    // --------------------------------------------------------- the lights
    /* What lands on the reflectors.  Cars go by on the interstate and the
       light of each goes over the hill from one side to the other; the
       storm lights all of it at once; and a reflector gives back most to
       whoever is looking straight at it. */
    var CARS = 9, L = { at: -1, x: [], flash: 0, eye: null, dir: null, n: 0, next: 0 };
    function strike(n) {                    // the storm keeps its own diary: strike n, if there is one
      if (hash(n * 1.71) > 0.74) return null;
      return { at: n * 8 + hash(n + 0.31) * 5.4, power: 0.55 + hash(n + 0.77) * 0.45, a: hash(n + 0.13), n: n };
    }
    function flashAt(t) {
      var n = Math.floor(t / 8), best = 0;
      for (var k = n - 1; k <= n; k++) {
        var s = strike(k);
        if (!s) continue;
        var u = t - s.at;
        if (u < 0 || u > 1.1) continue;
        var v = u < 0.07 ? 1 : (u < 0.15 ? 0.2 : (u < 0.26 ? 0.9 : Math.max(0, 0.9 - (u - 0.26) * 1.6)));
        best = Math.max(best, v * s.power);
      }
      return best;
    }
    function carX(i, t) {
      var T = 24 + hash(i * 3.7) * 16, way = i % 2 ? 1 : -1;
      var u = (t / T + hash(i * 9.1)) % 1;
      return { x: way * (u * 1240 - 620), way: way, big: hash(i * 5.3) > 0.7 };
    }
    function light(t, ctx) {
      if (t === L.at) return;
      L.at = t;
      for (var i = 0; i < CARS; i++) L.x[i] = carX(i, t);
      L.flash = flashAt(t);
      var v = ctx && ctx.viewer ? ctx.viewer() : null;
      L.eye = v && v.eye ? v.eye : null;
      L.dir = v && v.dir ? v.dir : null;
    }
    /* How brightly what is at ``p`` shines back: 0 dull .. 1 and over. */
    function lit(p, t) {
      var x = p[0] - W.ox, g = L.flash * 0.95;
      for (var i = 0; i < CARS; i++) {
        var c = L.x[i];
        if (!c || c.x > 330 || c.x < -330) continue;
        var d = (x - c.x) / (c.big ? 34 : 24);
        if (d > 3 || d < -3) continue;
        g += Math.exp(-d * d) * (c.big ? 0.95 : 0.7);
      }
      if (L.eye && L.dir) {
        var vx = p[0] - L.eye[0], vy = p[1] - L.eye[1], vz = p[2] - L.eye[2];
        var m = Math.sqrt(vx * vx + vy * vy + vz * vz) || 1;
        var q = (vx * L.dir[0] + vy * L.dir[1] + vz * L.dir[2]) / m;
        if (q > 0.93) g += clamp((q - 0.93) / 0.06, 0, 1) * clamp(1.5 - m / 230, 0, 1) * 0.6;
      }
      if (W.spin > 0) g += W.spin * (0.5 + 0.5 * sin(t * 11 - (x + p[1] * 2) * 0.09));
      return Math.min(1.35, g + 0.2);
    }

    /* Is whoever is looking under the hill?  (The scrap valley is as low, and
       open to the sky.) */
    function buried(e) {
      if (!e || e[1] > -1.5) return false;
      var x = e[0] - W.ox, z = e[2] - W.oz;
      return !(x > -274 && x < -174 && z > -72 && z < 178);
    }
    /* Not worth drawing: under ground, or wholly behind the viewer. */
    function unseen(pen, p, r) {
      var e = pen.eye, d = L.dir;
      if (!e) return false;
      if (buried(e)) return true;
      return !!d && (p[0] - e[0]) * d[0] + (p[1] - e[1]) * d[1] + (p[2] - e[2]) * d[2] < -r;
    }

    // ------------------------------------------------------------ drawing
    var MAT = { metal: 1, neon: 2, glass: 3 };
    function dec(name) { return name && global.Textures && Textures.decal ? Textures.decal(name) : null; }
    /* A part in the world, no frames about it: a wheel is a hundred of
       these a second and they had better be cheap. */
    function raw(pen, kind, x, y, z, rx, ry, rz, sx, sy, sz, c, g, m, d, a) {
      pen.r.pushRaw(kind, x, y, z, rx, ry, rz, sx, sy, sz, rgb(c), a === undefined ? 1 : a, 0,
                    m ? MAT[m] : (g > 0.5 ? 2 : 0), g > 1 ? 1 : (g || 0), d || null, !!d);
      pen.count++;
    }
    /* A wheel of sails with its middle at ``h`` (world), looking ``yaw``,
       wound to ``a``: o.n sails from o.r0 to o.r1, o.w wide, set at o.p,
       painted o.c in turn and tiled; o.rim a rim; ``g`` the light on it. */
    function sails(pen, h, yaw, a, o, g) {
      var sy = sin(yaw), cy = cos(yaw), n = o.n, mid = (o.r0 + o.r1) / 2, len = o.r1 - o.r0;
      var sp = sin(o.p || 0), cp = cos(o.p || 0), d = dec(o.d === undefined ? 'whirligig_tile3' : o.d), k, b, cb, sb;
      for (k = 0; k < n; k++) {
        b = a + k * TAU / n; cb = cos(b); sb = sin(b);
        raw(pen, o.t || 'box', h[0] + cb * mid * cy, h[1] + sb * mid, h[2] - cb * mid * sy,
            Math.asin(cb * sp), yaw + Math.atan2(sb * sp, cp), Math.atan2(sb, cb * cp),
            len, o.w, o.th || 0.24, o.c[k % o.c.length], g * (0.72 + 0.28 * sin(b * 2 + a)), 0, d);
      }
      if (o.rim) hoop(pen, h, yaw, a, o.rim, o.rimn || n, o.rimc || '#c8ccd0', g * 0.5, 0.5);
      if (o.hub !== 0) {
        raw(pen, 'cyl', h[0] + sy * 0.2, h[1], h[2] + cy * 0.2, PI / 2, yaw, 0, o.r0 * 1.7 + 0.8, 0.8, o.r0 * 1.7 + 0.8, o.hubc || YELLOW, g * 0.6);
      }
    }
    /* A thin rim, in straight pieces. */
    function hoop(pen, h, yaw, a, r, n, c, g, w, m) {
      if (n > 9 && pen.away(h) > 170) n = n >> 1;
      var sy = sin(yaw), cy = cos(yaw), len = 2 * r * Math.tan(PI / n) + 0.12;
      for (var k = 0; k < n; k++) {
        var b = a + (k + 0.5) * TAU / n, cb = cos(b) * r;
        raw(pen, 'box', h[0] + cb * cy, h[1] + sin(b) * r, h[2] - cb * sy, 0, yaw, b + PI / 2, len, w, w, c, g, m);
      }
    }
    /* A bicycle wheel (or any small one): a tyre, two spokes that show it
       turning, a jewel on the rim.  ``f`` its frame, turning about x. */
    function wheelie(pen, f, r, a, c, g) {
      pen.part(f, 'torus', [0, 0, 0], [r * 2, r * 0.9, r * 2], c || BLACK, { rz: PI / 2 });
      var q = child(f, [0, 0, 0], a, 0, 0);
      pen.part(q, 'box', [0, 0, 0], [0.12, r * 1.7, 0.16], '#d8dce2');
      if (pen.near) pen.part(q, 'box', [0, 0, 0], [0.12, 0.16, r * 1.7], '#d8dce2');
      if (pen.near) pen.part(q, 'box', [0, r * 0.62, 0], [0.3, 0.5, 0.5], JEWEL[g > 0.4 ? 2 : 1], { m: 'neon' });
    }
    /* A wooden person, as he made them: a block for a body, a knob for a
       head and no face; arms and legs on bolts.  ``o``: c coat, l legs, h
       hat (o.hat: 'brim', 'cap', 'top', 'scarf', 'bun'), la/ra/ll/rl how the
       limbs swing, lk/rk the knees, lean, nod, sit; ``f`` at the feet, facing +z. */
    function doll(pen, f, o) {
      var hip = o.sit ? (o.seat || 0) : 3.0;
      var b = child(f, [0, hip, 0], o.lean || 0, o.twist || 0, o.sway || 0);
      pen.part(b, 'box', [0, 1.75, 0], [2.3, 3.5, 1.4], o.c || RED);
      if (pen.near) {
        pen.part(b, 'box', [0, 0.3, 0], [2.4, 0.5, 1.5], o.belt || WOODY);
        pen.part(b, 'box', [0, 2.2, 0.72], [0.3, 0.3, 0.1], YELLOW, { m: 'neon' });
      }
      var h = child(b, [0, 3.6, 0], o.nod || 0, o.look || 0, 0);
      pen.part(h, 'box', [0, 0.95, 0], [1.6, 1.7, 1.5], o.skin || SKIN);
      var hc = o.h || BLUE;
      if (o.hat === 'top') {
        pen.part(h, 'box', [0, 1.85, 0], [2.3, 0.2, 2.2], hc); pen.part(h, 'box', [0, 2.8, 0], [1.5, 1.8, 1.4], hc);
      } else if (o.hat === 'cap') {
        pen.part(h, 'box', [0, 2.0, 0], [1.75, 0.7, 1.65], hc); pen.part(h, 'box', [0, 1.75, 1.1], [1.4, 0.18, 0.8], hc);
      } else if (o.hat === 'scarf') {
        pen.part(h, 'box', [0, 1.45, -0.1], [1.8, 1.0, 1.6], hc); pen.part(h, 'box', [0, 0.2, -1.0], [0.8, 0.9, 0.4], hc);
      } else if (o.hat === 'bun') {
        pen.part(h, 'box', [0, 1.7, -0.1], [1.8, 0.7, 1.7], hc); pen.part(h, 'box', [0, 2.3, -0.5], [0.8, 0.8, 0.8], hc);
      } else {
        pen.part(h, 'box', [0, 1.85, 0], [2.8, 0.2, 2.7], hc); pen.part(h, 'box', [0, 2.35, 0], [1.6, 0.9, 1.5], hc);
      }
      var arms = {}, legs = [[1, o.ll, o.lk], [-1, o.rl, o.rk]], s, k;
      for (s = -1; s <= 1; s += 2) {
        var A = child(b, [s * 1.5, 3.1, 0], s > 0 ? (o.la || 0) : (o.ra || 0), 0, s * (s > 0 ? (o.lx || 0.06) : (o.rx || 0.06)));
        pen.part(A, 'box', [0, -1.3, 0], [0.75, 2.9, 0.8], o.sleeve || o.c || RED);
        if (pen.near) pen.part(A, 'box', [0, -2.95, 0], [0.7, 0.6, 0.75], o.skin || SKIN);
        arms[s > 0 ? 'l' : 'r'] = A;
      }
      if (!o.skirt) {
        for (k = 0; k < 2; k++) {
          var Q = child(b, [legs[k][0] * 0.6, 0, 0], (legs[k][1] || 0) - (o.lean || 0), 0, 0);
          if (legs[k][2] && pen.near) {
            pen.part(Q, 'box', [0, -0.8, 0], [0.95, 1.7, 1.0], o.l || BLUE);
            var K = child(Q, [0, -1.55, 0], legs[k][2], 0, 0);
            pen.part(K, 'box', [0, -0.75, 0], [0.85, 1.6, 0.9], o.l || BLUE);
            pen.part(K, 'box', [0, -1.45, 0.25], [0.95, 0.4, 1.4], BLACK);
          } else {
            pen.part(Q, 'box', [0, -1.45, 0], [0.95, 3.0, 1.0], o.l || BLUE);
            if (pen.near) pen.part(Q, 'box', [0, -2.8, 0.25], [1.0, 0.45, 1.5], BLACK);
          }
        }
      } else {
        pen.part(b, 'box', [0, -1.2, 0], [2.9, 2.8, 2.0], o.l || BLUE);
      }
      return { b: b, h: h, arm: arms };
    }
    /* A star of light, square on to whoever is looking. */
    function sparkle(pen, x, y, z, s, c, a) {
      var e = pen.eye;
      if (!e || a < 0.05) return;
      var yaw = Math.atan2(e[0] - x, e[2] - z);
      var pitch = -Math.atan2(e[1] - y, Math.hypot(e[0] - x, e[2] - z));
      raw(pen, 'sparkle', x + sin(yaw) * 0.6, y, z + cos(yaw) * 0.6, pitch, yaw, 0, s, s, 0.06, c, 1, 'neon', null, Math.min(0.95, a));
    }
    function nearby(ctx, p, d) {
      var v = ctx && ctx.viewer ? ctx.viewer() : null;
      return !!(v && v.eye && Math.hypot(v.eye[0] - p[0], v.eye[1] - p[1], v.eye[2] - p[2]) < d);
    }
    /* A noise now and then, for whoever is by: at most one every ``every``. */
    function murmur(st, t, ctx, p, d, name, vol, every) {
      if (!ctx.sound || t < (st.next || 0)) return;
      st.next = t + every * (0.7 + hash(t * 0.37 + p[0]) * 0.6);
      if (nearby(ctx, p, d)) ctx.sound(name, p, vol);
    }
    /* Every machine on the hill is one of these: ``make(spec, st)`` gives
       draw(pen, f, a, t, g, st) -- f its frame at the top of the post (into the
       wind), a how far the wind has wound it, g the light on it. */
    function machine(make) {
      return function (spec) {
        var p = spec.p, by = late(p), st = {}, o = make(spec, st), seed = spec.seed || 0;
        var rig = {
          radius: o.radius || 30,
          draw: function (pen, t) {
            if (unseen(pen, p, rig.radius)) return;
            pen.near = pen.away(p) < 95;
            var g = lit([p[0], p[1] + 3, p[2]], t);
            var yaw = (spec.yaw || 0) + (o.veer === undefined ? 0.1 : o.veer) * sin(t * 0.23 + seed) * Math.min(1.4, force(t, by));
            o.draw(pen, frame(p, yaw), turn(t, by) * (o.gear || 1) + seed, t, g, st);
            if (g > 0.55 && pen.away(p) > 40) {
              sparkle(pen, p[0] + (hash(seed + 1) - 0.5) * 6, p[1] + 2 + hash(seed + 2) * 6, p[2], 3 + g * 3.4, JEWEL[seed % 4], g - 0.35);
            }
          }
        };
        if (o.update) rig.update = function (dt, t, ctx) { o.update(dt, t, ctx, st, p); };
        return rig;
      };
    }

    function head(f) { return Math.atan2(f.r[2], f.r[8]); }
    /* The propeller that drives the clever ones, out on a boom at x (its
       axle turns a crank, the crank does the rest), and a fin to balance it. */
    function drive(pen, f, a, g, x, y, r, c, fin) {
      sails(pen, point(f, [x, y, 1.0]), head(f), a, { n: 4, r0: 0.8, r1: r, w: r * 0.36, p: 0.34, c: c, hubc: YELLOW }, g);
      pen.part(f, 'box', [x * 0.5, y, 0], [Math.abs(x), 0.4, 0.4], WOODY);
      if (fin) pen.part(f, 'box', [fin, y + 1.2, 0], [4.6, 3.4, 0.3], c[0], { dec: 'whirligig_tile1', dw: 1, m: g > 0.5 ? 'neon' : '' });
    }

    /* The plain ones: a wheel or two on an axle and a tail to turn it. */
    Rigs.register('whirligig_spin', machine(function (spec) {
      var c = spec.c || [RED, CREAM], r = spec.r || 8, s = spec.style || 0, flip = [c[1], c[0]];
      var tiny = r < 4;
      return {
        radius: r + 14, veer: 0.16, gear: s === 1 ? 1.5 : (tiny ? 2.2 : 1.15),
        draw: function (pen, f, a, t, g) {
          var yaw = head(f), h = point(f, [0, 0.4, r * 0.22]);
          pen.part(f, 'box', [0, 0.4, -r * 0.1], [0.5, 0.5, r * 0.9], WOODY);
          if (s !== 4) {
            pen.part(f, 'box', [0, 0.6, -r * 0.8], [0.3, r * 0.46, r * 0.5], c[0], { dec: tiny ? null : 'whirligig_tile1', dw: 1, m: g > 0.5 ? 'neon' : '' });
            pen.part(f, 'box', [0, 0.6 + r * 0.27, -r * 0.95], [0.34, r * 0.16, r * 0.3], c[1]);
          }
          if (s === 0) {
            sails(pen, h, yaw, a, { n: 4, r0: r * 0.14, r1: r, w: r * 0.36, p: 0.3, c: c }, g);
          } else if (s === 1) {
            sails(pen, h, yaw, a, { n: 14, r0: r * 0.28, r1: r, w: r * 0.24, p: 0.5, c: c, rim: r * 1.03, rimn: 14, rimc: c[0], hub: 0 }, g);
            hoop(pen, h, yaw, a, r * 0.3, 8, c[1], g, 0.5);
            raw(pen, 'disc', h[0] + sin(yaw) * 0.5, h[1], h[2] + cos(yaw) * 0.5, 0, yaw, a, r * 0.42, r * 0.42, 0.5, YELLOW, g, 0, dec('whirligig_tile1'));
          } else if (s === 2) {
            sails(pen, h, yaw, a, { n: 8, r0: r * 0.1, r1: r, w: r * 0.4, p: 0.75, c: c }, g);
            raw(pen, 'star', h[0] + sin(yaw), h[1], h[2] + cos(yaw), 0, yaw, -a, r * 0.5, r * 0.48, 0.5, YELLOW, 0.6 + g, 'neon');
          } else if (s === 3) {
            sails(pen, h, yaw, a, { n: 6, r0: r * 0.16, r1: r, w: r * 0.32, p: 0.3, c: c }, g);
            sails(pen, point(f, [0, 0.4, r * 0.22 + 1.5]), yaw, -a * 1.7, { n: 6, r0: r * 0.1, r1: r * 0.55, w: r * 0.2, p: -0.3, c: flip }, g);
          } else if (s === 4) {
            // a sunflower: petals, a face of seeds, two leaves that wave
            for (var k = 0; k < 12; k++) {
              var b = a + k * TAU / 12, m = r * 0.66;
              raw(pen, 'leaf', h[0] + cos(b) * m * cos(yaw), h[1] + sin(b) * m, h[2] - cos(b) * m * sin(yaw), 0, yaw, b - PI / 2,
                  r * 0.42, r * 0.74, 0.4, k % 2 ? c[0] : '#ffd24a', 0.25 + g);
            }
            raw(pen, 'disc', h[0] + sin(yaw) * 0.3, h[1], h[2] + cos(yaw) * 0.3, 0, yaw, -a * 0.4, r * 0.8, r * 0.8, 0.9, '#6a3f22', g * 0.8, 0, dec('whirligig_jewels'));
            for (k = -1; k <= 1; k += 2) {
              pen.part(child(f, [0, -r * 0.62, 0], 0, 0, k * (1.0 + sin(t * 2.1 + k) * 0.18)), 'leaf', [0, r * 0.32, 0], [r * 0.3, r * 0.66, 0.5], '#4f9a3a');
            }
          } else if (s === 5) {
            // five bicycle wheels going round a sixth
            for (k = 0; k < 5; k++) {
              var q = a * 0.6 + k * TAU / 5, F = child(f, [cos(q) * r * 0.66, 0.4 + sin(q) * r * 0.66, r * 0.22], 0, PI / 2, 0);
              wheelie(pen, F, r * 0.32, a * 2.6, k % 2 ? c[0] : c[1], g);
              pen.rod(point(f, [0, 0.4, r * 0.22]), F.p, 0.3, STEELY, null, 'box');
            }
            sails(pen, point(f, [0, 0.4, r * 0.34]), yaw, -a * 1.3, { n: 5, r0: 0.5, r1: r * 0.42, w: r * 0.16, p: 0.4, c: flip }, g);
          } else {
            // cups: what the weather people have
            for (k = 0; k < 3; k++) {
              var A = child(f, [0, 0.8, 0], 0, a * 2 + k * TAU / 3, 0);
              pen.part(A, 'box', [r * 0.45, 0, 0], [r * 0.9, 0.16, 0.16], STEELY);
              pen.part(A, 'hemi', [r * 0.95, 0, 0], [r * 0.5, r * 0.3, r * 0.5], c[k % 2], { rx: PI / 2 });
            }
          }
        }
      };
    }));

    // ================================================= the first terrace: the barnyard
    /* Two sawyers and a log they have been at since 1963. */
    Rigs.register('whirligig_sawyers', machine(function () {
      return {
        radius: 26, gear: 1.25,
        draw: function (pen, f, a, t, g) {
          var s = sin(a) * 1.5, lo = 0.12 * cos(a);
          pen.part(f, 'box', [0, 0.3, 0], [18, 0.6, 3.6], TEAL);
          pen.part(f, 'box', [0, 3.2, 0], [4.8, 2.1, 2.1], '#7a5232');
          pen.part(f, 'box', [0, 3.2, 0], [4.9, 1.5, 1.5], '#d8b078');
          pen.part(f, 'box', [-1.7, 1.4, 0], [0.7, 1.9, 2.4], WOODY); pen.part(f, 'box', [1.7, 1.4, 0], [0.7, 1.9, 2.4], WOODY);
          pen.part(f, 'box', [s, 4.7 + lo, 0], [10.6, 1.1, 0.14], '#dfe4ea', { m: g > 0.5 ? 'neon' : 'metal' });
          pen.part(f, 'box', [s + 5.3, 5.2 + lo, 0], [0.4, 1.8, 0.4], RED); pen.part(f, 'box', [s - 5.3, 5.2 + lo, 0], [0.4, 1.8, 0.4], RED);
          for (var k = -1; k <= 1; k += 2) {
            var in_ = -k * s * 0.1;
            doll(pen, child(f, [k * 7.0, 0.6, 0], 0, -k * PI / 2, 0), { c: k < 0 ? RED : YELLOW, l: k < 0 ? '#2f4a7a' : '#5a4632', h: k < 0 ? BLACK : GREEN,
              hat: k < 0 ? 'brim' : 'cap', lean: 0.14 + in_, la: -1.36 + in_ * 1.5, ra: -1.36 + in_ * 1.5, ll: -0.3, rl: 0.34 });
          }
          if (pen.near) for (k = 0; k < 5; k++) {
            var u = (a * 0.5 + k / 5) % 1;
            pen.part(f, 'box', [s * 0.2 + (k - 2) * 0.18, 4.0 - u * 3.4, (k % 2 ? 1 : -1) * (1.1 + u * 0.8)], [0.2, 0.2, 0.2], '#f0d8a0');
          }
          drive(pen, f, a, g, 13.2, 1.6, 4.6, [RED, CREAM], -11.2);
        }
      };
    }));

    /* The mule says no: every turn of the wheel, and the farmer never learns. */
    Rigs.register('whirligig_mule', machine(function () {
      return {
        radius: 26, gear: 0.8,
        update: function (dt, t, ctx, st, p) {
          var k = st.k || 0;
          if (k > 0.9 && !st.hit) { st.hit = true; if (nearby(ctx, p, 60)) ctx.sound('ll_whirligig_kick', p, 0.7); }
          if (k < 0.3) st.hit = false;
        },
        draw: function (pen, f, a, t, g, st) {
          var k = Math.pow(Math.max(0, sin(a)), 5), fly = Math.pow(Math.max(0, sin(a - 0.42)), 2.2), GREY = '#8a7a70';
          st.k = k;
          pen.part(f, 'box', [0, 0.3, 0], [18, 0.6, 4.2], ORANGE);
          var b = child(f, [6.2, 3.3, 0], 0, 0, -k * 0.55);
          pen.part(b, 'box', [-2.6, 1.6, 0], [6.6, 2.9, 2.5], GREY);
          pen.part(b, 'box', [-2.2, 3.1, 0], [2.4, 0.3, 2.7], RED, { dec: 'whirligig_tile1', dw: 1 });
          pen.part(f, 'box', [5.8, 1.8, 0.8], [0.8, 3.2, 0.8], GREY); pen.part(f, 'box', [6.2, 1.8, -0.8], [0.8, 3.2, 0.8], '#7a6a60');
          for (var s = -1; s <= 1; s += 2) {
            var L1 = child(b, [-5.3, 0.6, s * 0.8], 0, 0, -k * 1.35 + k * 0.55);
            pen.part(L1, 'box', [0, -1.6, 0], [0.8, 3.3, 0.8], s > 0 ? GREY : '#7a6a60'); pen.part(L1, 'box', [0, -3.1, 0], [1.0, 0.5, 1.0], BLACK);
          }
          var n = child(b, [0.6, 2.6, 0], 0, 0, -0.5 + k * 0.7);
          pen.part(n, 'box', [0, 1.3, 0], [1.6, 3.2, 1.5], GREY); pen.part(n, 'box', [-0.9, 1.6, 0], [0.4, 3.0, 0.5], BLACK);
          pen.part(n, 'box', [1.2, 2.8, 0], [3.2, 1.4, 1.4], GREY); pen.part(n, 'box', [2.7, 2.6, 0], [0.8, 1.2, 1.45], '#d8c8b8');
          for (s = -1; s <= 1; s += 2) pen.part(child(n, [0, 3.4, s * 0.45], s * 0.2, 0, 0.3 + sin(t * 3 + s) * 0.16 - k * 0.8), 'box', [0, 1.0, 0], [0.5, 2.2, 0.4], '#7a6a60');
          pen.part(child(b, [-5.9, 2.6, 0], 0, 0, 0.6 - k * 1.3 + sin(t * 2.4) * 0.12), 'box', [0, -1.3, 0], [0.35, 2.6, 0.35], BLACK);
          doll(pen, child(f, [-4.4 - fly * 1.6, 0.6 + fly * 3.4, 0], -fly * 0.9, PI / 2, 0), { c: BLUE, l: '#5a4632', h: '#c8a050', lean: 0.24 * (1 - fly),
            la: -1.1 - fly * 1.7, ra: -1.0 - fly * 1.9, ll: -fly * 0.9, rl: fly * 0.4, lx: 0.1 + fly * 0.5, rx: 0.1 + fly * 0.5 });
          drive(pen, f, a * 1.6, g, -12.6, 1.4, 4.4, [YELLOW, BLUE], 11.6);
        }
      };
    }));

    /* Supper: five hens round a dish, each getting there just after the last. */
    Rigs.register('whirligig_hens', machine(function () {
      return {
        radius: 18, gear: 1.7, veer: 0.05,
        update: function (dt, t, ctx, st, p) { murmur(st, t, ctx, p, 34, 'll_whirligig_clack', 0.5, 2.2); },
        draw: function (pen, f, a, t, g) {
          pen.part(f, 'cyl', [0, 0.3, 0], [11.6, 0.6, 11.6], YELLOW); pen.part(f, 'cyl', [0, 0.62, 0], [10.4, 0.1, 10.4], RED);
          pen.part(f, 'cyl', [0, 0.95, 0], [3.4, 0.6, 3.4], TEAL);
          for (var i = 0; i < 5; i++) {
            var th = i * TAU / 5 + 0.3, H = child(f, [sin(th) * 4.4, 0.7, cos(th) * 4.4], 0, th + PI, 0), c = [WHITE, '#b8602e', '#3a3430', WHITE, '#d8a03a'][i];
            var q = Math.pow(Math.max(0, sin(a + i * 1.257)), 2);
            pen.part(H, 'box', [0, 1.9, -0.2], [1.7, 1.7, 2.4], c, { dec: 'fa_feather', dw: 1 });
            pen.part(H, 'box', [0, 2.9, -1.5], [0.5, 1.8, 0.9], c, { rx: -0.4 });
            pen.part(H, 'box', [0, 0.6, 0], [0.9, 1.1, 0.4], YELLOW);
            var N = child(H, [0, 2.5, 0.8], 0.12 + q * 1.25, 0, 0);
            pen.part(N, 'box', [0, 0.9, 0.1], [0.8, 2.0, 0.8], c); pen.part(N, 'box', [0, 1.9, 0.3], [0.95, 0.85, 1.0], c);
            pen.part(N, 'box', [0, 2.5, 0.25], [0.25, 0.6, 0.8], RED); pen.part(N, 'box', [0, 1.8, 1.05], [0.4, 0.3, 0.7], ORANGE);
          }
          // the weight on its string that does it all
          var w = [sin(a) * 2.2, -4.6, cos(a) * 2.2];
          pen.rod(point(f, [0, 0, 0]), point(f, w), 0.12, CREAM, null, 'box');
          pen.part(f, 'box', w, [1.5, 1.5, 1.5], RED, { dec: 'whirligig_tile1', dw: 1, m: g > 0.4 ? 'neon' : '' });
          sails(pen, point(f, [0, -2.6, 2.2]), head(f), a * 0.8, { n: 6, r0: 0.6, r1: 3.8, w: 1.4, p: 0.4, c: [TEAL, CREAM] }, g);
        }
      };
    }));

    /* Patience: the milking, the tail, the hat. */
    Rigs.register('whirligig_milking', machine(function () {
      return {
        radius: 26, gear: 1.2,
        update: function (dt, t, ctx, st, p) { murmur(st, t, ctx, p, 40, 'fa_moo', 0.35, 24); },
        draw: function (pen, f, a, t, g) {
          var flick = Math.pow(Math.max(0, sin(a * 0.33)), 8), C = '#f6f0e6', o = { dec: 'whirligig_cow', dw: 1 };
          pen.part(f, 'box', [0, 0.3, 0], [18, 0.6, 5.2], GREEN);
          pen.part(f, 'box', [2.6, 4.8, 0], [7.2, 3.4, 3.0], C, o);
          pen.part(f, 'box', [0.6, 3.0, 0], [1.8, 0.9, 1.6], PINK);
          for (var k = 0; k < 4; k++) {
            pen.part(f, 'box', [(k < 2 ? -0.4 : 5.4), 1.9, k % 2 ? 1.0 : -1.0], [0.85, 2.7, 0.85], C, o);
            pen.part(f, 'box', [(k < 2 ? -0.4 : 5.4), 0.8, k % 2 ? 1.0 : -1.0], [0.95, 0.5, 0.95], BLACK);
          }
          var H = child(f, [6.6, 6.0, 0], 0, sin(a * 0.33) * 0.5, sin(a * 0.5) * 0.1);
          pen.part(H, 'box', [0.9, 0.4, 0], [2.6, 2.0, 1.8], C, o); pen.part(H, 'box', [2.3, 0.0, 0], [0.9, 1.3, 1.9], PINK);
          for (k = -1; k <= 1; k += 2) {
            pen.part(H, 'box', [0.1, 1.7, k * 0.7], [0.35, 1.1, 0.35], CREAM); pen.part(H, 'box', [0, 0.9, k * 1.4], [0.8, 0.4, 1.0], C);
          }
          pen.part(H, 'box', [0.2, -1.1, 0], [0.9, 0.9, 0.9], YELLOW, { m: 'metal' });
          var T1 = child(f, [-1.1, 6.2, 0], 0, 0, -0.35 - flick * 1.5 + sin(t * 1.7) * 0.12);
          pen.part(T1, 'box', [0, -1.7, 0], [0.3, 3.4, 0.3], C); pen.part(T1, 'box', [0, -3.5, 0], [0.7, 0.9, 0.7], BLACK);
          pen.part(f, 'box', [-4.6, 1.3, 0], [1.8, 1.4, 1.8], WOODY);
          doll(pen, child(f, [-4.6, 0.6, 0], 0, PI / 2, 0), { c: PINK, l: BLUE, h: WHITE, hat: 'scarf', sit: 1, seat: 1.4, ll: -1.3, rl: -1.3, lk: 1.2, rk: 1.2,
            lean: 0.12 - flick * 0.4, nod: -flick * 0.7, la: -1.15 + sin(a * 2) * 0.24, ra: -1.15 - sin(a * 2) * 0.24 });
          pen.part(f, 'cyl', [-0.9, 1.3, 0], [1.7, 1.6, 1.7], STEELY, { m: 'metal' }); pen.part(f, 'cyl', [-0.9, 2.05, 0], [1.4, 0.12, 1.4], WHITE);
          drive(pen, f, a, g, 12.8, 1.4, 4.4, [BLUE, WHITE], -11.0);
        }
      };
    }));

    /* Monday: the washing, going round faster than it will dry. */
    Rigs.register('whirligig_washday', machine(function () {
      var CLOTH = [RED, WHITE, BLUE, YELLOW, PINK, WHITE, TEAL, ORANGE];
      return {
        radius: 26, gear: 0.7, veer: 0,
        draw: function (pen, f, a, t, g) {
          pen.part(f, 'box', [0, 0.3, 0], [6.4, 0.6, 5.0], TEAL);
          doll(pen, child(f, [0.4, 0.6, 1.4], 0, sin(a * 0.4) * 0.5, 0), { c: PINK, l: '#7a4aa0', h: WHITE, hat: 'bun', skirt: 1, la: -2.5 + sin(a) * 0.25, ra: -2.2 - sin(a) * 0.25,
            lx: 0.25, rx: 0.25, nod: -0.35 });
          pen.part(f, 'box', [-2.2, 1.3, 1.0], [2.4, 1.4, 1.8], '#c89a5a');
          pen.part(f, 'box', [0, 5.2, -0.8], [0.7, 10.4, 0.7], CREAM);
          var A = child(f, [0, 10.6, -0.8], 0, a, 0), fl = 0.25 + force(t, 2) * 0.42, k, th;
          for (k = 0; k < 4; k++) {
            th = k * TAU / 4;
            pen.part(child(A, [0, 0, 0], 0, th, 0), 'box', [4.4, 0, 0], [8.8, 0.4, 0.4], RED);
          }
          for (k = 0; k < 8; k++) {
            th = k * TAU / 8 + 0.39;
            var G = child(child(A, [cos(th) * 7.6, -0.1, -sin(th) * 7.6], 0, th, 0), [0, 0, 0], 0, 0, fl + sin(t * 5 + k) * 0.12), c = CLOTH[k];
            pen.part(child(A, [0, 0, 0], 0, th, 0), 'box', [7.6, 0.05, 0], [0.12, 0.12, 6.4], CREAM);
            if (k % 4 === 0) {                              // long johns
              pen.part(G, 'box', [0, -1.0, 0], [0.24, 1.8, 2.0], c);
              for (var s = -1; s <= 1; s += 2) { pen.part(G, 'box', [0, -3.0, s * 0.55], [0.24, 2.6, 0.8], c); pen.part(G, 'box', [0, -1.2, s * 1.35], [0.24, 2.4, 0.6], c); }
            } else if (k % 4 === 1) {                       // a sheet
              pen.part(G, 'box', [0, -2.0, 0], [0.16, 4.0, 3.8], c);
            } else if (k % 4 === 2) {                       // a shirt
              pen.part(G, 'box', [0, -1.5, 0], [0.24, 2.8, 2.0], c);
              for (s = -1; s <= 1; s += 2) pen.part(child(G, [0, -0.6, s * 1.0], s * 0.5, 0, 0), 'box', [0, -0.7, s * 0.3], [0.24, 1.8, 0.8], c);
            } else {                                        // a frock
              pen.part(G, 'box', [0, -1.0, 0], [0.24, 1.8, 1.6], c); pen.part(G, 'box', [0, -2.8, 0], [0.3, 2.0, 2.8], c);
            }
          }
          sails(pen, point(f, [0, 12.4, 0.2]), head(f), a * 2, { n: 4, r0: 0.4, r1: 2.8, w: 1.0, p: 0.4, c: [YELLOW, RED] }, g);
        }
      };
    }));

    /* The Sheriff of Harrow, who has been known to shoot at the weather. */
    Rigs.register('whirligig_sheriff', machine(function () {
      return {
        radius: 24, gear: 1.1, veer: 0.2,
        draw: function (pen, f, a, t, g) {
          pen.part(f, 'box', [0, 0.3, 0], [5, 0.6, 5], '#5a4632');
          var b = child(f, [0, 0.6, 0], 0, 0, 0, 1.55);
          var d = doll(pen, b, { c: '#a8763a', l: '#3a4a6a', h: '#7a4a24', la: a * 1.5, ra: -a * 1.5, belt: BLACK, sleeve: WHITE, lx: 0.12, rx: 0.12, look: sin(t * 0.4) * 0.5 });
          for (var s in d.arm) {
            pen.part(d.arm[s], 'box', [0, -4.6, 0], [0.24, 3.2, 1.9], s === 'l' ? RED : YELLOW, { dec: 'whirligig_tile1', dw: 1, m: g > 0.45 ? 'neon' : '' });
            pen.part(d.arm[s], 'box', [0, -3.5, 0.6], [0.35, 0.45, 1.5], BLACK, { m: 'metal' });
          }
          pen.part(d.b, 'box', [0, 1.9, 0.02], [2.5, 2.6, 1.5], '#5a3a24');
          pen.part(d.b, 'star', [0.62, 2.5, 0.84], [1.0, 1.0, 0.2], '#ffd84a', { m: 'neon' });
          pen.part(d.b, 'box', [0, 3.35, 0.74], [1.3, 0.5, 0.24], RED);
          pen.part(d.b, 'box', [1.2, -0.3, 0.2], [0.5, 1.2, 0.9], '#5a3a24'); pen.part(d.b, 'box', [-1.2, -0.3, 0.2], [0.5, 1.2, 0.9], '#5a3a24');
          pen.part(d.h, 'box', [0, 1.98, 0], [3.4, 0.2, 3.2], '#7a4a24');
        }
      };
    }));

    // ================================================ the second terrace: the menagerie
    /* Nobody believed him, so he built it: an elephant with the wind up him. */
    Rigs.register('whirligig_elephant', machine(function () {
      var C = '#93a4bc', D = '#7e8fa8';
      return {
        radius: 28, gear: 0.9,
        update: function (dt, t, ctx, st, p) { murmur(st, t, ctx, p, 46, 'fa_trumpet', 0.3, 34); },
        draw: function (pen, f, a, t, g) {
          var up = 0.5 + 0.5 * sin(a * 0.5), k, s;
          pen.part(f, 'box', [0, 0.8, 0], [13.5, 1.6, 6.4], RED); pen.part(f, 'box', [0, 0.8, 0], [13.6, 0.6, 6.5], YELLOW);
          pen.part(f, 'box', [-0.6, 7.2, 0], [8.0, 5.0, 4.6], C);
          for (k = 0; k < 4; k++) {
            var lift = k === 2 ? Math.max(0, sin(a * 0.5)) * 0.6 : 0;
            var Q = child(f, [k < 2 ? -3.4 : 2.2, 5.2, k % 2 ? 1.4 : -1.4], 0, 0, lift);
            pen.part(Q, 'box', [0, -1.9, 0], [1.7, 3.9, 1.7], k % 2 ? C : D); pen.part(Q, 'box', [0, -3.4, 0], [1.9, 0.6, 1.9], D);
          }
          pen.part(f, 'box', [-0.8, 9.9, 0], [4.8, 0.4, 5.0], RED, { dec: 'whirligig_tile1', dw: 1, m: g > 0.5 ? 'neon' : '' });
          pen.part(f, 'box', [-0.8, 8.0, 0], [4.8, 3.2, 4.9], '#b0262e', { dec: 'whirligig_tile1', dw: 1, m: g > 0.5 ? 'neon' : '' });
          var H = child(f, [4.6, 8.8, 0], 0, 0, sin(a * 0.5) * 0.12);
          pen.part(H, 'box', [0.6, 0, 0], [3.4, 3.8, 3.4], C);
          for (s = -1; s <= 1; s += 2) {
            pen.part(child(H, [-0.4, 0.8, s * 1.7], s * (0.35 + sin(a * 1.4) * 0.45), 0, 0), 'box', [-0.6, -0.6, s * 1.6], [0.5, 4.0, 3.4], D);
            pen.part(H, 'box', [2.4, -1.5, s * 1.0], [2.2, 0.5, 0.5], CREAM);
          }
          var T1 = child(H, [2.2, -0.6, 0], 0, 0, -0.1 + up * 0.5);
          for (k = 0; k < 5; k++) {
            pen.part(T1, 'box', [0, -0.8, 0], [1.25 - k * 0.16, 1.8, 1.25 - k * 0.16], k % 2 ? D : C);
            T1 = child(T1, [0, -1.55, 0], 0, 0, 0.12 + up * 0.52);
          }
          // what comes out of it
          for (k = 0; k < 5; k++) {
            var u = (t * 0.9 + k / 5) % 1, q = point(T1, [0.2, 0, 0]);
            if (up > 0.6) raw(pen, 'box', q[0] + f.r[0] * u * 5, q[1] + u * 4 - u * u * 7, q[2] + f.r[6] * u * 5, t * 3, k, 0, 0.6, 0.6, 0.6, '#7ad8ff', 1, 'neon');
          }
          doll(pen, child(f, [-1.0, 10.1, 0], 0, 0.3, 0, 0.8), { c: YELLOW, l: RED, h: GREEN, hat: 'top', sit: 1, seat: 0.4, ll: -1.2, rl: -1.2, la: -2.9 + sin(t * 4) * 0.4, ra: -0.4 });
          pen.part(child(f, [-4.6, 8.8, 0], 0, 0, -0.4 + sin(t * 2) * 0.2), 'box', [0, -1.4, 0], [0.35, 2.8, 0.35], D);
          sails(pen, point(f, [-7.8, 6.4, 0.8]), head(f), a * 1.6, { n: 4, r0: 0.6, r1: 4.2, w: 1.7, p: 0.34, c: [YELLOW, RED] }, g);
          pen.part(f, 'box', [-6.0, 6.4, 0], [3.4, 0.4, 0.4], WOODY);
        }
      };
    }));

    Rigs.register('whirligig_flamingos', machine(function () {
      return {
        radius: 24, gear: 0.9,
        draw: function (pen, f, a, t, g) {
          pen.part(f, 'box', [0, 0.3, 0], [18, 0.6, 3.4], TEAL);
          for (var i = 0; i < 3; i++) {
            var x = (i - 1) * 6.4, d = Math.pow(Math.max(0, sin(a + i * 2.1)), 1.5), c = [PINK, '#ff9ab0', '#f06a8a'][i];
            pen.part(f, 'box', [x, 3.0, 0], [0.4, 5.0, 0.4], '#e88a5a');
            pen.part(child(f, [x - 0.3, 5.2, 0.5], 0, 0, 0.9), 'box', [0, -1.0, 0], [0.4, 2.2, 0.4], '#e88a5a');
            var B = child(f, [x, 6.2, 0], 0, 0, -d * 0.35);
            pen.part(B, 'box', [-0.3, 0.2, 0], [3.6, 2.0, 1.9], c, { dec: 'fa_feather', dw: 1 }); pen.part(B, 'box', [-2.4, 0.6, 0], [1.2, 0.9, 1.0], BLACK);
            var N = child(B, [1.4, 0.8, 0], 0, 0, -0.2 - d * 1.5);
            pen.part(N, 'box', [0, 1.4, 0], [0.7, 3.0, 0.7], c);
            N = child(N, [0, 2.8, 0], 0, 0, -0.5 - d * 0.6);
            pen.part(N, 'box', [0, 0.9, 0], [0.65, 2.0, 0.65], c);
            N = child(N, [0, 1.8, 0], 0, 0, 0.9);
            pen.part(N, 'box', [0.4, 0.2, 0], [1.4, 1.0, 0.95], c); pen.part(N, 'box', [1.5, 0.0, 0], [1.0, 0.6, 0.6], BLACK);
            sails(pen, point(B, [-0.4, 0.6, 1.3]), head(f), a * 1.9 + i, { n: 3, r0: 0.3, r1: 2.9, w: 1.2, p: 0.45, c: ['#ffc0d0', c], hubc: WHITE }, g);
          }
        }
      };
    }));

    /* The Long Pike (it is the family name, and he could never leave it
       alone): thirty feet of fish that swims, and the one in front of it. */
    Rigs.register('whirligig_pike', machine(function () {
      var H = [2.4, 3.3, 3.8, 4.0, 3.9, 3.6, 3.1, 2.5, 1.8, 1.2];
      return {
        radius: 34, gear: 1.0, veer: 0.18,
        draw: function (pen, f, a, t, g) {
          var m = g > 0.45 ? 'neon' : '';
          pen.part(f, 'box', [0, 0.5, 0], [2.0, 1.0, 2.0], YELLOW);
          function at(i) { return sin(a * 1.3 - i * 0.62) * (0.35 + i * 0.24); }
          for (var i = 0; i < 10; i++) {
            var z0 = at(i), z1 = at(i + 1), x = 13 - i * 3.0, yaw = Math.atan2(z1 - z0, 3.0);
            var S = child(f, [x, 3.4, (z0 + z1) / 2], 0, yaw, 0);
            pen.part(S, 'box', [0, 0, 0], [3.2, H[i], 1.5], i % 2 ? '#5fa04a' : '#7ab852', { dec: 'whirligig_tile1', dw: 1, m: m });
            pen.part(S, 'box', [0, H[i] * 0.36, 0], [3.25, H[i] * 0.34, 1.6], '#2f6a3a');
            pen.part(S, 'box', [0, -H[i] * 0.42, 0], [3.25, H[i] * 0.2, 1.55], '#f0e8b0');
            if (i === 7) { pen.part(S, 'box', [0, 2.6, 0], [2.6, 2.6, 0.4], RED, { rz: 0.3 }); pen.part(S, 'box', [0, -2.4, 0], [2.4, 2.2, 0.4], RED, { rz: -0.3 }); }
            if (i === 3) for (var s = -1; s <= 1; s += 2) pen.part(child(S, [0, -1.0, s * 0.8], s * (0.9 + sin(a * 2) * 0.3), 0, 0.3), 'box', [0, -1.0, 0], [2.0, 2.2, 0.3], RED);
          }
          var F = child(f, [14.6, 3.4, at(0)], 0, Math.atan2(at(1) - at(0), 3) * 0.6, 0), gape = 0.1 + 0.32 * Math.max(0, sin(a * 0.7));
          pen.part(F, 'box', [1.2, 0.6, 0], [4.8, 1.3, 1.5], '#5fa04a'); pen.part(F, 'box', [1.6, 1.0, 0], [4.0, 0.7, 1.55], '#2f6a3a');
          var J = child(F, [-0.8, -0.2, 0], 0, 0, -gape);
          pen.part(J, 'box', [2.0, -0.4, 0], [4.6, 0.8, 1.4], '#f0e8b0');
          for (i = 0; i < 4; i++) pen.part(J, 'box', [1.2 + i * 0.95, 0.2, 0], [0.3, 0.6, 1.0], WHITE);
          for (s = -1; s <= 1; s += 2) pen.part(F, 'cyl', [0.2, 0.9, s * 0.82], [1.0, 0.3, 1.0], '#ffd84a', { m: 'neon', rx: PI / 2 });
          var T1 = child(f, [-16.4, 3.4, at(10)], 0, sin(a * 1.3 - 6.6) * 0.6, 0);
          pen.part(T1, 'box', [-1.6, 1.4, 0], [3.4, 2.6, 0.4], RED, { rz: -0.5, dec: 'whirligig_tile1', dw: 1, m: m });
          pen.part(T1, 'box', [-1.6, -1.4, 0], [3.4, 2.6, 0.4], RED, { rz: 0.5, dec: 'whirligig_tile1', dw: 1, m: m });
          // the one it has been after all this time
          var y = 4.4 + sin(a * 2.1) * 0.7;
          pen.rod(point(f, [2, 6.0, 0]), point(f, [21.5, y + 0.9, 0]), 0.14, STEELY, null, 'box');
          var M = child(f, [21.5, y, 0], 0, sin(a * 3) * 0.4, 0);
          pen.part(M, 'box', [0, 0, 0], [2.2, 1.3, 0.7], '#ffd24a', { m: 'neon' }); pen.part(M, 'box', [-1.5, 0, 0], [1.0, 1.4, 0.3], ORANGE);
        }
      };
    }));

    Rigs.register('whirligig_giraffe', machine(function () {
      var C = '#f0c060', o = { dec: 'fa_giraffe', dw: 1 };
      return {
        radius: 32, gear: 0.6, veer: 0.06,
        draw: function (pen, f, a, t, g) {
          pen.part(f, 'box', [0, 0.3, 0], [11, 0.6, 5], GREEN);
          pen.part(f, 'box', [-1.0, 8.0, 0], [6.0, 3.4, 2.8], C, o);
          for (var k = 0; k < 4; k++) pen.part(f, 'box', [k < 2 ? -3.4 : 1.4, 3.6, k % 2 ? 0.9 : -0.9], [0.9, 6.2, 0.9], C, o);
          var N = child(f, [1.6, 9.2, 0], 0, 0, -0.42 + sin(a) * 0.1);
          for (k = 0; k < 4; k++) {
            pen.part(N, 'box', [0, 1.6, 0], [1.7 - k * 0.14, 3.5, 1.6 - k * 0.14], C, o);
            pen.part(N, 'box', [-1.0, 1.6, 0], [0.4, 3.3, 0.6], '#8a5a2e');
            N = child(N, [0, 3.2, 0], 0, 0, sin(a - k * 0.5) * 0.09 + 0.05);
          }
          N = child(N, [0, 0, 0], 0, 0, 0.4 + sin(a * 1.0) * 0.2);
          pen.part(N, 'box', [0.8, 0.5, 0], [3.0, 1.5, 1.5], C, o); pen.part(N, 'box', [2.4, 0.3, 0], [0.9, 1.1, 1.4], '#e8d8b0');
          for (k = -1; k <= 1; k += 2) { pen.part(N, 'box', [-0.2, 1.8, k * 0.45], [0.3, 1.2, 0.3], '#8a5a2e'); pen.part(N, 'box', [-0.5, 1.0, k * 1.2], [0.5, 0.5, 1.0], C); }
          pen.part(child(f, [-4.0, 9.0, 0], 0, 0, -0.3 + sin(t * 2.2) * 0.2), 'box', [0, -1.6, 0], [0.3, 3.2, 0.3], '#8a5a2e');
          // the leaves it cannot quite reach
          var h = point(f, [11.0, 24.6, 0]);
          pen.rod(point(f, [4.8, 0.5, 0]), h, 0.4, WOODY, null, 'box');
          for (k = 0; k < 9; k++) {
            var b = a * 2.4 + k * TAU / 9;
            raw(pen, 'leaf', h[0] + cos(b) * 2.6 * cos(head(f)), h[1] + sin(b) * 2.6, h[2] - cos(b) * 2.6 * sin(head(f)), 0, head(f), b - PI / 2, 1.7, 3.6, 0.6,
                k % 2 ? '#4fae3a' : '#8ad04a', 0.2 + g);
          }
        }
      };
    }));

    /* Going nowhere fast: three ducks after each other's tails. */
    Rigs.register('whirligig_ducks', machine(function () {
      return {
        radius: 24, gear: 0.8, veer: 0,
        update: function (dt, t, ctx, st, p) { murmur(st, t, ctx, p, 40, 'fa_quack', 0.35, 15); },
        draw: function (pen, f, a, t, g) {
          pen.part(f, 'box', [0, 0.6, 0], [1.8, 1.2, 1.8], RED);
          for (var i = 0; i < 3; i++) {
            var A = child(f, [0, 1.0, 0], 0, a * 0.7 + i * TAU / 3, 0);
            pen.part(A, 'box', [4.0, 0, 0], [8.0, 0.4, 0.4], WOODY);
            var D = child(A, [8.4, 0.8 + sin(a * 1.4 + i * 2) * 0.5, 0], sin(a * 1.4 + i * 2) * 0.1, 0, 0), c = [WHITE, '#8a6a48', '#c8b070'][i];
            pen.part(D, 'box', [0, 0, -0.3], [2.2, 2.0, 4.4], c, { dec: 'fa_feather', dw: 1 }); pen.part(D, 'box', [0, 0.8, -2.9], [1.4, 0.6, 1.6], c, { rx: 0.4 });
            pen.part(D, 'box', [0, 1.0, 2.4], [1.0, 1.0, 2.2], i ? WHITE : c, { rx: -0.5 });
            pen.part(D, 'box', [0, 2.0, 3.6], [1.5, 1.4, 1.7], i === 1 ? '#2f8a5a' : c); pen.part(D, 'box', [0, 1.7, 4.9], [1.0, 0.4, 1.3], ORANGE);
            for (var s = -1; s <= 1; s += 2) {
              var w = child(D, [s * 1.4, 0.7, 0.2], a * 5 * s, 0, 0);
              pen.part(w, 'box', [0, 0, 0], [0.24, 7.2, 1.5], i === 1 ? '#2f6ad0' : RED, { dec: 'whirligig_tile1', dw: 1, m: g > 0.45 ? 'neon' : '', ry: 0.3 });
              pen.part(D, 'box', [s * 1.2, 0.7, 0.2], [0.6, 0.6, 0.6], YELLOW);
            }
          }
        }
      };
    }));

    // ==================================================== the third terrace: bells
    /* The dinner bells: eight of them on a wheel, hanging plumb whatever it
       does, one for every farm that used to be on the road. */
    Rigs.register('whirligig_bells', machine(function () {
      return {
        radius: 24, gear: 0.7,
        update: function (dt, t, ctx, st, p) { murmur(st, t, ctx, p, 55, 'll_whirligig_chimes', 0.6, 5); },
        draw: function (pen, f, a, t, g) {
          var h = point(f, [0, 0.6, 1.6]), yaw = head(f), R = 8.2;
          pen.part(f, 'box', [0, 0.6, 0], [0.7, 0.7, 3.4], WOODY);
          hoop(pen, h, yaw, a, R, 16, RED, g, 0.6);
          hoop(pen, h, yaw, -a * 1.6, R * 0.46, 8, YELLOW, g, 0.45);
          for (var k = 0; k < 8; k++) {
            var b = a + k * TAU / 8, x = cos(b) * R, y = sin(b) * R;
            raw(pen, 'box', h[0] + x * 0.5 * cos(yaw), h[1] + y * 0.5, h[2] - x * 0.5 * sin(yaw), 0, yaw, b, R, 0.36, 0.36, k % 2 ? CREAM : TEAL, g);
            var B = child(f, [x, 0.6 + y, 1.9], 0, 0, sin(t * 4.4 + k * 1.3) * 0.32), s = 1.9 + (k % 3) * 0.45;
            pen.part(B, 'bell', [0, -s * 0.62, 0], [s, s * 1.05, s], ['#e8b83a', '#d89a3a', '#c8ccd0'][k % 3], { m: g > 0.6 ? 'neon' : 'metal' });
            pen.part(B, 'box', [0, -s * 1.2, 0], [0.34, 0.5, 0.34], BLACK);
          }
          sails(pen, point(f, [0, 0.6, 2.6]), yaw, a * 1.8, { n: 5, r0: 0.6, r1: 3.6, w: 1.4, p: 0.36, c: [BLUE, YELLOW] }, g);
          pen.part(f, 'box', [0, 1.0, -4.4], [0.3, 4.0, 4.4], TEAL, { dec: 'whirligig_tile1', dw: 1, m: g > 0.5 ? 'neon' : '' });
          pen.part(f, 'box', [0, 0.6, -2.0], [0.4, 0.4, 3.0], WOODY);
        }
      };
    }));

    /* In case: eleven umbrellas, left on trains. */
    Rigs.register('whirligig_umbrellas', machine(function () {
      var C = [RED, YELLOW, TEAL, PINK, BLUE, ORANGE, GREEN];
      function brolly(pen, f, s, c) {
        for (var k = 0; k < 4; k++) pen.part(child(f, [0, 0, 0], 0, k * PI / 4, 0), 'box', [0, 0, 0], [s * 2, 0.24, s * 0.82], k % 2 ? c : CREAM, null);
        pen.part(f, 'cone', [0, 0.45, 0], [s * 1.9, 0.9, s * 1.9], c); pen.part(f, 'box', [0, -s * 0.8, 0], [0.18, s * 1.7, 0.18], WOODY);
        if (pen.near) { pen.part(f, 'box', [0.24, -s * 1.65, 0], [0.6, 0.2, 0.2], WOODY); pen.part(f, 'box', [0, 1.1, 0], [0.2, 0.7, 0.2], YELLOW); }
      }
      return {
        radius: 24, gear: 0.9, veer: 0,
        draw: function (pen, f, a, t) {
          pen.part(f, 'box', [0, 3.0, 0], [0.8, 6.0, 0.8], WOODY);
          for (var tier = 0; tier < 2; tier++) {
            var n = tier ? 3 : 4, y = tier ? 6.4 : 2.0, r = tier ? 4.6 : 7.4, A = child(f, [0, y, 0], 0, tier ? -a * 1.4 : a, 0);
            for (var k = 0; k < n; k++) {
              var Q = child(A, [0, 0, 0], 0, k * TAU / n, 0);
              pen.part(Q, 'box', [r / 2, 0, 0], [r, 0.35, 0.35], tier ? YELLOW : TEAL);
              brolly(pen, child(Q, [r, 0.8, 0], (tier ? -1 : 1) * (1.15 + sin(t * 2 + k) * 0.08), 0, -0.25), tier ? 1.8 : 2.4, C[(k + tier * 4) % 7]);
            }
          }
          brolly(pen, child(f, [0, 8.4, 0], 0.1, a * 2, 0.1), 2.4, RED);
        }
      };
    }));

    // =================================================== the fourth terrace: the races
    /* A rider and a bicycle: ``f`` on the ground under it, facing +z. */
    function cyclist(pen, f, w, o, g) {
      wheelie(pen, child(f, [0, 1.7, 2.5], 0, 0, 0), 1.7, w, BLACK, g); wheelie(pen, child(f, [0, 1.7, -2.5], 0, 0, 0), 1.7, w, BLACK, g);
      function bar(y0, z0, y1, z1) {
        var dy = y1 - y0, dz = z1 - z0, l = Math.sqrt(dy * dy + dz * dz);
        pen.part(child(f, [0, (y0 + y1) / 2, (z0 + z1) / 2], Math.atan2(dz, dy), 0, 0), 'box', [0, 0, 0], [0.3, l, 0.3], o.f);
      }
      bar(1.7, -2.5, 3.9, -0.9); bar(3.7, -0.8, 3.9, 1.7); bar(1.7, 2.5, 4.9, 1.5);
      if (pen.near) { bar(1.6, -0.2, 3.9, -0.9); bar(1.6, -0.2, 3.7, 1.7); pen.part(f, 'box', [0, 4.2, -1.0], [0.8, 0.35, 1.3], BLACK); pen.part(f, 'box', [0, 5.0, 1.5], [2.2, 0.25, 0.25], STEELY); }
      pen.part(f, 'box', [0, 4.2, 2.1], [0.7, 0.7, 0.5], '#fff0b0', { m: 'neon' }); pen.part(f, 'box', [0, 2.9, -4.1], [0.5, 0.5, 0.3], '#ff3b2e', { m: 'neon' });
      var c = w * 0.5, s = sin(c) * 0.62;
      doll(pen, child(f, [0, 0, -0.9], 0, 0, 0, 0.92), { c: o.c, l: o.l, h: o.h, hat: o.hat, sit: 1, seat: 4.6, lean: 0.42, nod: -0.3, la: -1.45, ra: -1.45,
        ll: -0.85 + s, rl: -0.85 - s, lk: 0.95 - s * 0.9, rk: 0.95 + s * 0.9 });
      if (o.tail) pen.part(child(f, [0, 7.0, -1.4], 0.2 + sin(w * 0.7) * 0.2, 0, 0), 'box', [0, 0, -1.7], [0.7, 0.24, 3.4], o.tail);
    }
    /* Home before dark: four of them, round and round, and none has caught
       the one in front. */
    Rigs.register('whirligig_bicycles', machine(function () {
      var WHO = [{ f: RED, c: YELLOW, l: BLUE, h: RED, hat: 'cap', tail: WHITE }, { f: TEAL, c: PINK, l: '#5a4a8a', h: WHITE, hat: 'scarf' },
                 { f: YELLOW, c: '#3a4a6a', l: '#4a4038', h: BLACK, hat: 'top' }, { f: BLUE, c: GREEN, l: '#6a4a2a', h: ORANGE, hat: 'bun', tail: ORANGE }];
      return {
        radius: 30, gear: 0.42, veer: 0,
        draw: function (pen, f, a, t, g) {
          pen.part(f, 'cyl', [0, 0.8, 0], [4.6, 1.6, 4.6], RED); pen.part(f, 'cyl', [0, 1.9, 0], [3.0, 0.8, 3.0], YELLOW);
          for (var k = 0; k < 4; k++) {
            var A = child(f, [0, 0.6, 0], 0, a + k * TAU / 4, 0);
            pen.part(A, 'box', [5.6, -0.2, 0], [11.2, 0.5, 0.7], CREAM); pen.part(A, 'box', [11.2, -0.3, 0], [2.4, 0.5, 8.4], WOODY);
            if (pen.away(f.p) < 230) cyclist(pen, child(A, [11.2, sin(a * 6 + k * 2) * 0.1, 0], 0, PI, 0), a * 7, WHO[k], g);
            pen.part(A, 'box', [6.0, 4.0, 0], [0.24, 3.0, 3.0], [YELLOW, RED, TEAL, PINK][k], { dec: 'whirligig_tile1', dw: 1, m: g > 0.45 ? 'neon' : '', ry: 0.6 });
            pen.part(A, 'box', [6.0, 1.6, 0], [0.3, 3.4, 0.3], WOODY);
          }
        }
      };
    }));

    /* The 3.30 at Harrow: four horses on four cams, neck and neck since the
       spring of 1958. */
    Rigs.register('whirligig_horses', machine(function () {
      var COAT = ['#6a4428', '#d8d0c0', '#3a302c', '#a8683a'], SILK = [[RED, WHITE], [BLUE, YELLOW], [GREEN, WHITE], [YELLOW, BLACK]];
      return {
        radius: 32, gear: 1.0, veer: 0.06,
        draw: function (pen, f, a, t, g) {
          pen.part(f, 'box', [0, 0.3, 0], [24, 0.6, 12.4], GREEN);
          for (var i = 0; i < 4; i++) {
            var z = 4.4 - i * 2.9, x = sin(a * 0.31 + i * 1.7) * 4.2 + sin(a * 0.13 + i * 2.6) * 2.4, c = COAT[i], q = a * 2.6 + i * 1.3;
            pen.part(f, 'box', [0, 0.72, z], [23, 0.24, 0.5], CREAM);
            var B = child(f, [x, 4.4 + Math.abs(sin(q)) * 0.5, z], 0, 0, sin(q) * 0.13);
            pen.part(f, 'box', [x, 2.0, z], [0.35, 3.2, 0.35], STEELY);
            pen.part(B, 'box', [0, 0, 0], [5.4, 2.2, 1.6], c);
            for (var k = 0; k < 4; k++) {
              var fr = k < 2 ? 1 : -1, s = sin(q + (k % 2) * 0.5 + (fr < 0 ? 2.6 : 0)) * 0.85;
              pen.part(child(B, [fr * 2.1, -0.8, k % 2 ? 0.5 : -0.5], 0, 0, s), 'box', [0, -1.2, 0], [0.6, 2.6, 0.6], c);
            }
            var N = child(B, [2.3, 0.7, 0], 0, 0, -0.85 + sin(q) * 0.14);
            pen.part(N, 'box', [0, 1.2, 0], [1.3, 2.8, 1.0], c); pen.part(N, 'box', [-0.75, 1.3, 0], [0.4, 2.7, 0.4], BLACK);
            pen.part(N, 'box', [0.9, 2.6, 0], [2.3, 1.1, 1.0], c, { rz: 0.4 });
            pen.part(child(B, [-2.7, 0.8, 0], 0, 0, 0.5 + sin(q) * 0.2), 'box', [-0.9, 0, 0], [2.0, 0.5, 0.4], BLACK);
            pen.part(B, 'box', [0, 1.2, 0], [1.8, 0.35, 1.8], SILK[i][1]);
            pen.part(B, 'box', [0.3, 2.3, 0], [1.2, 1.9, 1.3], SILK[i][0], { rz: -0.5 }); pen.part(B, 'box', [1.3, 3.5, 0], [1.1, 1.1, 1.1], SKIN);
            pen.part(B, 'box', [1.4, 4.1, 0], [1.3, 0.5, 1.2], SILK[i][1]); pen.part(B, 'box', [1.8, 2.2, 0], [1.6, 0.4, 1.5], SILK[i][0]);
          }
          // the winning post
          pen.part(f, 'box', [10.6, 4.4, 0], [0.5, 8.2, 0.5], WHITE); pen.part(f, 'cyl', [10.6, 9.4, 0], [2.6, 0.5, 2.6], RED, { rx: PI / 2 });
          drive(pen, f, a, g, -15.0, 1.4, 4.8, [YELLOW, GREEN], 0);
        }
      };
    }));

    Rigs.register('whirligig_rowers', machine(function () {
      return {
        radius: 28, gear: 0.9, veer: 0.12,
        draw: function (pen, f, a, t, g) {
          var c = sin(a), dip = cos(a) > 0 ? -0.34 : 0.16;
          var B = child(f, [0, 1.6, 0], sin(a * 0.5) * 0.05, 0, sin(a * 0.5 + 1) * 0.05);
          pen.part(B, 'box', [0, 0, 0], [18, 1.4, 2.6], RED); pen.part(B, 'box', [0, 0.85, 0], [17, 0.3, 3.0], CREAM);
          pen.part(B, 'box', [10.4, 0.5, 0], [4.4, 1.2, 1.4], RED, { rz: 0.24 }); pen.part(B, 'box', [-10.0, 0.4, 0], [3.4, 1.2, 1.6], RED, { rz: -0.2 });
          for (var i = 0; i < 4; i++) {
            var x = 5.6 - i * 3.7, D = child(B, [x, 1.0, 0], 0, 0, c * 0.38);
            pen.part(D, 'box', [0, 1.5, 0], [1.3, 2.8, 1.9], i % 2 ? WHITE : BLUE); pen.part(D, 'box', [0, 3.6, 0], [1.4, 1.4, 1.3], SKIN);
            pen.part(D, 'box', [0, 4.4, 0], [2.2, 0.3, 2.0], '#e8d49a'); pen.part(D, 'box', [0.0, 4.7, 0], [1.2, 0.5, 1.1], i % 2 ? RED : BLUE);
            for (var s = -1; s <= 1; s += 2) {
              var O = child(B, [x + 0.8, 1.6, s * 1.3], s * dip, -s * c * 0.55, 0);
              pen.part(O, 'box', [0, 0, s * 3.6], [0.24, 0.24, 9.4], WOODY);
              pen.part(O, 'box', [0, 0, s * 8.6], [1.4, 0.24, 2.4], i % 2 ? YELLOW : RED, { m: g > 0.45 ? 'neon' : '' });
            }
          }
          // the one who does the shouting
          doll(pen, child(B, [-8.0, 0.9, 0], 0, PI / 2, 0, 0.72), { c: YELLOW, l: BLACK, h: BLUE, hat: 'cap', sit: 1, seat: 0.4, ll: -1.3, rl: -1.3, la: -2.1 + c * 0.5, ra: -2.1 + c * 0.5, lean: c * 0.2 });
          sails(pen, point(f, [13.4, 2.6, 1.0]), head(f), a * 1.7, { n: 4, r0: 0.5, r1: 3.8, w: 1.5, p: 0.34, c: [CREAM, BLUE] }, g);
        }
      };
    }));

    Rigs.register('whirligig_pennyfarthing', machine(function () {
      return {
        radius: 24, gear: 1.2, veer: 0.14,
        draw: function (pen, f, a, t, g) {
          pen.part(f, 'box', [0, 0.3, 0], [15, 0.6, 3.0], TEAL);
          var y = 6.4, h = point(f, [2.0, y, 0]), yaw = head(f), R = 5.6;
          hoop(pen, h, yaw, -a, R, 18, BLACK, 0.1, 0.55); hoop(pen, h, yaw, -a, R - 0.5, 18, STEELY, g, 0.24);
          for (var k = 0; k < 6; k++) raw(pen, 'box', h[0], h[1], h[2], 0, yaw, -a + k * PI / 6, R * 1.9, 0.14, 0.14, '#d8dce2', g);
          for (k = 0; k < 6; k++) {
            var b = -a + k * TAU / 6 + 0.26, x = cos(b) * R * 0.74;
            raw(pen, 'box', h[0] + x * cos(yaw), h[1] + sin(b) * R * 0.74, h[2] - x * sin(yaw), 0, yaw, b, 1.5, 0.6, 0.4, JEWEL[k % 4], 0.4 + g, g > 0.3 ? 'neon' : '');
          }
          hoop(pen, point(f, [-5.4, 2.4, 0]), yaw, -a * 3.2, 1.6, 10, BLACK, 0.1, 0.5);
          pen.rod(point(f, [1.7, 12.6, 0]), point(f, [-2.6, 8.8, 0]), 0.4, RED, null, 'box'); pen.rod(point(f, [-2.6, 8.8, 0]), point(f, [-5.4, 2.4, 0]), 0.4, RED, null, 'box');
          pen.part(f, 'box', [1.8, 12.9, 0], [0.4, 0.4, 3.0], STEELY);
          var s = sin(a) * 0.6;
          doll(pen, child(f, [0.0, 12.0, 0], 0, PI / 2, 0), { c: '#4a3a5a', l: '#d8d0c0', h: BLACK, hat: 'top', sit: 1, seat: 0.8, lean: 0.12, la: -1.1, ra: -1.1,
            ll: -0.75 + s, rl: -0.75 - s, lk: 0.7 - s * 0.8, rk: 0.7 + s * 0.8 });
          sails(pen, point(f, [-9.0, 7.6, 0.8]), yaw, a * 1.4, { n: 5, r0: 0.6, r1: 4.0, w: 1.5, p: 0.36, c: [RED, YELLOW] }, g);
          pen.part(f, 'box', [-5.6, 7.6, 0], [7.0, 0.35, 0.35], WOODY);
        }
      };
    }));

    // ================================================== the fifth terrace: the flyers
    /* Louella learns to fly: a biplane on the end of a boom. */
    Rigs.register('whirligig_biplane', machine(function () {
      return {
        radius: 30, gear: 0.34, veer: 0,
        draw: function (pen, f, a, t, g) {
          var A = child(f, [0, 0.6, 0], 0, a, 0), m = g > 0.45 ? 'neon' : '';
          pen.part(f, 'cyl', [0, 0.6, 0], [2.6, 1.2, 2.6], YELLOW);
          pen.part(A, 'box', [4.4, 0.6, 0], [9.4, 0.5, 0.5], WOODY, { rz: 0.1 }); pen.part(A, 'box', [-3.4, 0.3, 0], [5.0, 0.5, 0.5], WOODY); pen.part(A, 'box', [-6.0, 0.2, 0], [2.4, 2.4, 2.4], STEELY, { m: 'metal' });
          var P = child(A, [9.4, 2.6 + sin(a * 2.7) * 0.8, 0], sin(a * 2.7 + 1.3) * 0.12, PI, 0.34 + sin(a * 1.9) * 0.08);
          pen.part(P, 'box', [0, 0, -0.6], [2.0, 2.2, 8.4], RED); pen.part(P, 'box', [0, 0.1, 3.4], [2.2, 2.4, 1.2], YELLOW);
          pen.part(P, 'box', [0, 0, -5.6], [1.2, 1.4, 2.4], RED);
          pen.part(P, 'box', [0, -0.7, 1.2], [15.0, 0.3, 2.8], YELLOW, { dec: 'whirligig_tile3', dw: 1, m: m });
          pen.part(P, 'box', [0, 3.0, 1.6], [16.0, 0.3, 2.8], RED, { dec: 'whirligig_tile3', dw: 1, m: m });
          for (var s = -1; s <= 1; s += 2) {
            pen.part(P, 'box', [s * 5.4, 1.2, 2.0], [0.24, 3.6, 0.24], WOODY); pen.part(P, 'box', [s * 5.4, 1.2, 0.8], [0.24, 3.6, 0.24], WOODY); pen.part(P, 'box', [s * 0.8, 2.0, 1.6], [0.24, 1.8, 0.24], WOODY);
            pen.part(P, 'cyl', [s * 1.4, -2.3, 1.8], [1.6, 0.5, 1.6], BLACK, { rz: PI / 2 });
          }
          pen.part(P, 'box', [0, 0.4, -6.4], [6.0, 0.24, 1.8], YELLOW); pen.part(P, 'box', [0, 1.7, -6.6], [0.24, 2.6, 1.8], TEAL, { dec: 'whirligig_tile1', dw: 1, m: m });
          var q = child(P, [0, 0.1, 4.2], 0, 0, t * 17);
          pen.part(q, 'box', [0, 0, 0], [6.0, 0.7, 0.24], WOODY); pen.part(P, 'box', [0, 0.1, 4.4], [0.8, 0.8, 0.8], YELLOW);
          pen.part(P, 'box', [0, 1.9, -1.2], [1.5, 1.5, 1.4], SKIN); pen.part(P, 'box', [0, 2.5, -1.3], [1.7, 0.8, 1.6], '#7a4a24');
          pen.part(P, 'box', [0, 2.1, -0.4], [1.5, 0.5, 0.2], '#9fe0ff', { m: 'neon' });
          var S = child(P, [0, 1.3, -1.9], 0.1, 0, 0);
          for (var k = 0; k < 4; k++) { S = child(S, [0, 0, -1.2], sin(t * 7 - k * 1.1) * 0.24, sin(t * 5 - k) * 0.24, 0); pen.part(S, 'box', [0, 0, -0.5], [0.9, 0.2, 1.3], k % 2 ? CREAM : TEAL); }
        }
      };
    }));

    /* South: five geese who have been leaving for years. */
    Rigs.register('whirligig_geese', machine(function () {
      return {
        radius: 28, gear: 1.0, veer: 0.24,
        draw: function (pen, f, a, t, g) {
          pen.part(f, 'box', [0, 0.4, 0], [1.6, 0.8, 1.6], TEAL);
          for (var i = 0; i < 5; i++) {
            var s = i === 0 ? 0 : (i % 2 ? 1 : -1), k = Math.ceil(i / 2), x = s * k * 5.2, z = 5 - k * 4.4;
            var y = 2.4 + sin(a * 1.6 - k * 0.9) * 0.8, G = child(f, [x, y, z], 0, 0, 0), w = sin(a * 1.6 - k * 0.9 + 1.2);
            pen.rod(point(f, [0, 0.4, 0]), G.p, 0.26, WOODY, null, 'box');
            pen.part(G, 'box', [0, 0, -0.6], [1.7, 1.6, 4.0], '#a89a88', { dec: 'fa_feather', dw: 1 }); pen.part(G, 'box', [0, -0.3, -2.9], [1.2, 0.7, 1.2], WHITE);
            pen.part(G, 'box', [0, 0.4, 2.4], [0.7, 0.7, 3.2], '#2a2624', { rx: -0.16 }); pen.part(G, 'box', [0, 0.7, 4.2], [0.9, 0.9, 1.4], '#2a2624');
            pen.part(G, 'box', [0, 0.55, 3.8], [0.96, 0.4, 0.8], WHITE); pen.part(G, 'box', [0, 0.6, 5.2], [0.5, 0.35, 0.8], ORANGE);
            for (var q = -1; q <= 1; q += 2) {
              var W1 = child(G, [q * 0.7, 0.5, 0.2], 0, 0, q * (0.12 + w * 0.5));
              pen.part(W1, 'box', [q * 1.9, 0, 0], [3.8, 0.3, 2.2], '#8a7c6c', { dec: 'whirligig_tile1', dw: 1, m: g > 0.45 ? 'neon' : '' });
              pen.part(child(W1, [q * 3.7, 0, 0], 0, 0, q * w * 0.42), 'box', [q * 1.2, 0, -0.2], [2.6, 0.24, 1.6], '#5a5048');
            }
          }
          pen.part(f, 'box', [0, 1.4, -8.4], [0.3, 3.4, 3.4], RED, { dec: 'whirligig_tile1', dw: 1, m: g > 0.5 ? 'neon' : '' }); pen.part(f, 'box', [0, 0.6, -4.0], [0.4, 0.4, 7.4], WOODY);
        }
      };
    }));

    /* Up: a rocket that winds itself to the top of its mast, thinks about
       it, and comes down in its own time. */
    Rigs.register('whirligig_rocket', machine(function (spec) {
      return {
        radius: 40, gear: 1.0, veer: 0,
        draw: function (pen, f, a, t, g) {
          var u = (t * 0.075 + 0.2) % 1, k = u < 0.55 ? u / 0.55 : (u < 0.68 ? 1 : 1 - (u - 0.68) / 0.32), y = -15 + 26 * k * k * (3 - 2 * k), up = u < 0.55;
          pen.part(f, 'cyl', [0, 8.0, 0], [0.7, 16.0, 0.7], STEELY, { m: 'metal' });
          pen.part(f, 'star', [0, 16.8, 0], [3.0, 2.9, 0.5], '#ffd84a', { m: 'neon', ry: a * 0.5 });
          var R = child(f, [0, y, 0], 0, a * 0.8, 0), m = g > 0.45 ? 'neon' : '';
          pen.part(R, 'cyl', [0, 0, 0], [4.4, 9.0, 4.4], WHITE); pen.part(R, 'cone', [0, 6.6, 0], [4.4, 4.4, 4.4], RED);
          for (var q = 0; q < 6; q++) pen.part(child(R, [0, -3.6 + q * 1.4, 0], 0, q * 0.7, 0), 'box', [0, 0, 2.1], [2.6, 0.9, 0.4], RED, null);
          for (q = 0; q < 4; q++) {
            var F = child(R, [0, 0, 0], 0, q * PI / 2, 0);
            pen.part(F, 'box', [3.0, -4.0, 0], [2.4, 4.4, 0.4], [RED, YELLOW, RED, YELLOW][q], { dec: 'whirligig_tile1', dw: 1, m: m });
            pen.part(F, 'cyl', [0, 2.4, 2.2], [1.4, 0.3, 1.4], q % 2 ? '#ffd84a' : '#7ad8ff', { m: 'neon', rx: PI / 2 });
          }
          if (up && k > 0.02) for (q = 0; q < 5; q++) {
            var v = (t * 3 + q / 5) % 1;
            pen.part(R, 'box', [sin(q * 2.2) * 0.8, -5.0 - v * 6, cos(q * 2.2) * 0.8], [2.0 - v * 1.5, 1.6, 2.0 - v * 1.5], v < 0.4 ? '#ffe08a' : ORANGE, { m: 'neon', a: 1 - v });
          }
        }
      };
    }));

    Rigs.register('whirligig_balloon', machine(function () {
      var C = [RED, YELLOW, TEAL, CREAM];
      return {
        radius: 26, gear: 0.8, veer: 0.1,
        draw: function (pen, f, a, t, g) {
          var B = child(f, [0, 1.0 + sin(a * 0.8) * 0.3, 0], sin(a * 0.6) * 0.06, 0, cos(a * 0.5) * 0.06), k;
          for (k = 0; k < 8; k++) pen.part(child(B, [0, 11.6, 0], 0, a + k * TAU / 8, 0), 'leaf', [0, 0, 3.4], [5.4, 11.6, 1.2], C[k % 4], { ry: PI / 2, m: g > 0.6 ? 'neon' : '' });
          pen.part(B, 'cyl', [0, 11.6, 0], [2.0, 11.0, 2.0], ORANGE); pen.part(B, 'cyl', [0, 17.6, 0], [2.6, 0.7, 2.6], YELLOW);
          for (k = 0; k < 4; k++) pen.rod(point(B, [k < 2 ? 1.6 : -1.6, 3.4, k % 2 ? 1.6 : -1.6]), point(B, [k < 2 ? 1.0 : -1.0, 6.4, k % 2 ? 1.0 : -1.0]), 0.16, WOODY, null, 'box');
          pen.part(B, 'box', [0, 5.4, 0], [0.8, 1.6, 0.8], '#ffd08a', { m: 'neon' });
          doll(pen, child(B, [0, 0.4, 0], 0, 0.3, 0, 0.8), { c: BLUE, l: BLACK, h: '#7a4a24', la: -2.6 + sin(t * 3.4) * 0.4, ra: -0.2, nod: 0.2 });
          pen.part(B, 'box', [0, 1.6, 1.6], [3.6, 3.0, 0.35], '#c89a5a'); pen.part(B, 'box', [0, 1.6, -1.6], [3.6, 3.0, 0.35], '#c89a5a');
          pen.part(B, 'box', [1.6, 1.6, 0], [0.35, 3.0, 3.0], '#b0824a'); pen.part(B, 'box', [-1.6, 1.6, 0], [0.35, 3.0, 3.0], '#b0824a');
          for (k = 0; k < 4; k++) pen.part(B, 'box', [k < 2 ? 2.1 : -2.1, 1.4, k % 2 ? 1 : -1], [0.7, 1.2, 0.9], '#d8c8a0');
        }
      };
    }));

    // ================================================= the sixth terrace: the heavens
    /* Good morning: three angels, three trumpets. */
    Rigs.register('whirligig_angels', machine(function () {
      return {
        radius: 28, gear: 0.4, veer: 0,
        update: function (dt, t, ctx, st, p) { murmur(st, t, ctx, p, 45, 'll_whirligig_chimes', 0.45, 9); },
        draw: function (pen, f, a, t, g) {
          pen.part(f, 'cyl', [0, 0.7, 0], [3.0, 1.4, 3.0], '#ffd84a', { m: 'metal' });
          for (var i = 0; i < 3; i++) {
            var A = child(f, [0, 1.2, 0], 0, a + i * TAU / 3, 0), w = sin(t * 2.4 + i * 2);
            pen.part(A, 'box', [4.0, 0.4, 0], [8.0, 0.4, 0.4], '#ffd84a');
            var G = child(A, [8.6, 1.8 + sin(a * 2 + i * 2) * 0.6, 0], -0.7, PI, 0), c = [WHITE, '#ffe0e8', '#dff0ff'][i];
            pen.part(G, 'box', [0, 0, 0], [2.2, 3.4, 1.5], c); pen.part(G, 'box', [0, -2.8, -0.1], [3.0, 2.8, 1.8], c); pen.part(G, 'box', [0, -4.3, -0.1], [3.4, 0.5, 2.0], '#ffd84a');
            var H = child(G, [0, 1.9, 0], 0.5, 0, 0);
            pen.part(H, 'box', [0, 0.9, 0], [1.6, 1.6, 1.5], SKIN); pen.part(H, 'box', [0, 1.6, -0.2], [1.9, 0.8, 1.9], ['#8a5a2a', '#e8b83a', '#3a2a22'][i]);
            pen.part(H, 'torus', [0, 2.7, 0], [2.4, 1.4, 2.4], '#ffe66a', { m: 'neon' });
            pen.part(H, 'box', [0, 0.6, 2.2], [0.4, 0.4, 3.2], '#ffd84a', { m: 'metal' }); pen.part(H, 'cone', [0, 0.6, 4.1], [1.7, 1.4, 1.7], '#ffd84a', { rx: -PI / 2, m: 'metal' });
            for (var s = -1; s <= 1; s += 2) {
              pen.part(G, 'box', [s * 1.4, 0.7, 1.0], [0.7, 0.7, 2.4], c);
              var Q = child(G, [s * 0.7, 0.8, -0.8], 0, -s * (0.35 + w * 0.42), 0);
              pen.part(Q, 'box', [s * 2.6, 0.9, 0], [5.0, 2.6, 0.3], WHITE, { dec: 'whirligig_tile3', dw: 1, m: g > 0.4 ? 'neon' : '' });
              pen.part(Q, 'box', [s * 2.0, -0.9, 0], [3.4, 1.6, 0.3], '#f0e8d8');
            }
          }
          sails(pen, point(f, [0, 4.4, 0]), head(f) , a * 3, { n: 8, r0: 0.8, r1: 3.8, w: 1.1, p: 0.4, c: ['#ffd84a', WHITE] }, g);
        }
      };
    }));

    /* Hey diddle: she clears it every time. */
    Rigs.register('whirligig_mooncow', machine(function () {
      return {
        radius: 32, gear: 0.55, veer: 0.12,
        update: function (dt, t, ctx, st, p) { murmur(st, t, ctx, p, 60, 'll_whirligig_moo', 0.4, 17); },
        draw: function (pen, f, a, t, g) {
          var o = { dec: 'whirligig_cow', dw: 1 }, C = '#f6f0e6';
          pen.part(f, 'crescent', [1.0, 5.4, 0], [6.6, 12.0, 1.4], '#ffe27a', { m: 'neon' });
          pen.part(f, 'box', [0.4, 0.2, 0], [5.0, 0.8, 2.6], BLUE);
          for (var k = 0; k < 6; k++) pen.part(f, 'star', [cos(k * 1.05 + 0.4) * 9.6, 5.4 + sin(k * 1.05 + 0.4) * 8.6, -0.8], [1.5, 1.45, 0.4], k % 2 ? '#ffffff' : '#ffd84a', { m: 'neon', rz: a + k });
          pen.part(f, 'box', [0, 5.4, -1.0], [19.0, 0.24, 0.24], WOODY, { rz: 0.4 }); pen.part(f, 'box', [0, 5.4, -1.0], [19.0, 0.24, 0.24], WOODY, { rz: -0.64 });
          var b = -a, R = 9.4, A = child(f, [0, 5.4, 1.8], 0, 0, b);
          pen.part(A, 'box', [0, 0, -0.6], [R * 2, 0.4, 0.4], WOODY);
          var B = child(A, [0, R, 0], 0, 0, 0);
          A = child(f, [cos(b) * R, 5.4 + sin(b) * R, 1.8], 0, 0, b - PI / 2);
          pen.part(A, 'box', [0, 0, 0], [5.6, 2.8, 2.4], C, o); pen.part(A, 'box', [-0.8, -1.6, 0], [1.4, 0.8, 1.2], PINK);
          for (k = 0; k < 4; k++) pen.part(child(A, [k < 2 ? 2.2 : -2.2, -1.2, k % 2 ? 0.8 : -0.8], 0, 0, (k < 2 ? 1 : -1) * (0.8 + sin(a * 4 + k) * 0.2)), 'box', [0, -1.1, 0], [0.7, 2.6, 0.7], C, o);
          var H = child(A, [3.2, 1.2, 0], 0, 0, 0.3 + sin(a * 3) * 0.12);
          pen.part(H, 'box', [0.7, 0.3, 0], [2.2, 1.7, 1.6], C, o); pen.part(H, 'box', [1.9, 0, 0], [0.7, 1.1, 1.7], PINK); pen.part(H, 'box', [0, 1.4, 0], [0.3, 0.9, 1.6], CREAM);
          pen.part(child(A, [-2.8, 1.0, 0], 0, 0, 0.9 + sin(t * 5) * 0.4), 'box', [-1.2, 0, 0], [2.6, 0.3, 0.3], C); pen.part(A, 'box', [2.6, 0.2, 0], [0.5, 1.2, 1.0], YELLOW, { m: 'metal' });
          // the dish and the spoon, at the other end of the arm and glad of it
          A = child(f, [-cos(b) * R, 5.4 - sin(b) * R, 1.8], 0, 0, sin(a * 2) * 0.4);
          pen.part(A, 'cyl', [0.9, 0, 0], [3.0, 0.4, 3.0], '#8ad0f0', { rx: PI / 2 }); pen.part(A, 'cyl', [0.9, 0, 0.2], [1.9, 0.3, 1.9], WHITE, { rx: PI / 2 });
          pen.part(A, 'cyl', [-1.6, 1.2, 0], [1.6, 0.35, 1.6], '#dfe4ea', { rx: PI / 2, m: 'metal' }); pen.part(A, 'box', [-1.6, -1.0, 0], [0.45, 3.4, 0.35], '#dfe4ea', { m: 'metal' });
          sails(pen, point(f, [0, 5.4, 3.0]), head(f), a * 3, { n: 4, r0: 0.4, r1: 2.8, w: 1.1, p: 0.4, c: [RED, WHITE] }, g);
        }
      };
    }));

    /* Not to scale. */
    Rigs.register('whirligig_orrery', machine(function () {
      var P = [[4.6, 1.3, '#c8a078', 2.6], [6.8, 1.9, '#4aa0e0', 1.7], [9.2, 1.6, '#e0603a', 1.2], [12.2, 3.0, '#e8c890', 0.7]];
      return {
        radius: 28, gear: 0.5, veer: 0,
        draw: function (pen, f, a, t, g) {
          pen.part(f, 'sph', [0, 3.4, 0], [4.6, 4.6, 4.6], '#ffd24a', { m: 'neon' });
          pen.part(f, 'box', [0, 0.8, 0], [0.8, 1.8, 0.8], '#ffd84a');
          for (var k = 0; k < 8; k++) pen.part(child(f, [0, 3.4, 0], 0, 0, a * 1.4 + k * TAU / 8), 'box', [3.4, 0, 0], [1.9, 0.5, 0.4], ORANGE, { m: 'neon' });
          for (var i = 0; i < 4; i++) {
            var q = P[i], A = child(f, [0, 3.4 - i * 0.55, 0], 0, a * q[3] * 1.6 + i * 1.7, 0);
            pen.part(A, 'box', [q[0] / 2, 0, 0], [q[0], 0.2, 0.2], '#ffd84a'); pen.part(A, 'box', [q[0], 0.6, 0], [0.2, 1.4, 0.2], '#ffd84a');
            pen.part(A, 'sph', [q[0], 1.6, 0], [q[1], q[1], q[1]], q[2], { m: g > 0.6 ? 'neon' : '' });
            if (i === 3) pen.part(A, 'ring', [q[0], 1.6, 0], [6.0, 0.9, 6.0], '#f4e8cc', { rx: 0.4, m: g > 0.5 ? 'neon' : '' });
            if (i === 1) pen.part(child(A, [q[0], 1.6, 0], 0, a * 6, 0), 'box', [1.8, 0.3, 0], [0.6, 0.6, 0.6], WHITE);
          }
          // a comet that is late for something
          var C = child(f, [0, 6.6, 0], 0.3, -a * 2.2, 0);
          pen.part(C, 'box', [9.0, 0, 0], [1.4, 1.4, 1.4], '#dff4ff', { m: 'neon', rx: t }); for (k = 1; k < 5; k++) pen.part(child(C, [0, 0, 0], 0, k * 0.13, 0), 'box', [9.0, 0, 0], [0.8 - k * 0.12, 0.8 - k * 0.12, 1.3], '#8ad8ff', { m: 'neon', a: 1 - k * 0.2 });
          pen.rod(point(f, [0, 5.4, 0]), point(C, [9, 0, 0]), 0.14, STEELY, null, 'box');
        }
      };
    }));

    // ================================================================ the Long Man
    /* The Long Man: his arms go round like a mill's, and have been taken
       for waving from as far off as Harrow. */
    Rigs.register('whirligig_longman', function (spec) {
      var p = spec.p, by = late(p), R = spec.reach || 7;
      return {
        radius: 60,
        draw: function (pen, t) {
          if (unseen(pen, p, 30)) return;
          var f = frame(p, spec.yaw || 0), a = turn(t, by) * 0.62, g = lit(p, t);
          for (var s = -1; s <= 1; s += 2) {
            var A = child(f, [s * (R - 0.9), 0, 0], s * a, 0, 0);
            pen.part(A, 'cyl', [0, 0, 0], [3.4, 1.8, 3.4], '#b0262e', { rz: PI / 2 });
            for (var k = -1; k <= 1; k += 2) {
              var B = child(A, [s * 0.9, 0, 0], k > 0 ? 0 : PI, 0, s * 0.03);
              pen.part(B, 'box', [0, 4.4, 0], [2.4, 7.4, 2.6], RED);
              pen.part(B, 'box', [0, 12.4, 0], [0.7, 9.4, 4.8], k * s > 0 ? YELLOW : CREAM, { dec: 'whirligig_tile1', dw: 1, m: g > 0.4 ? 'neon' : '' });
              pen.part(B, 'box', [0, 17.6, 0], [1.6, 1.8, 3.0], SKIN);
              var q = point(B, [0, 14, 0]);
              if (g > 0.5) sparkle(pen, q[0], q[1], q[2], 5 + g * 3, JEWEL[(k + 1) + (s > 0 ? 1 : 0)], g - 0.3);
            }
          }
        }
      };
    });

    // ========================================================== the Great Louella
    /* A hundred and eighteen feet from the lawn to the star.  The big wheel
       takes the wind on sixteen sails, a pinwheel at the tip of each; the
       small one inside it goes the other way; under them a ring of sails
       and bells turns over the heads of whoever is on the deck.  The brake
       off, she goes round until the light runs off the ends of her. */
    Rigs.register('whirligig_louella', function (spec) {
      var p = spec.p, by = late(p), st = {};
      var SAIL = [RED, CREAM, TEAL, CREAM, YELLOW, CREAM, BLUE, CREAM];
      return {
        radius: 300,
        event: function (kind) { if (kind === 'lure') W.lure = Rigs.clock(); },
        update: function (dt, t, ctx) {
          wind(t);
          murmur(st, t, ctx, p, 70, 'll_whirligig_creak', 0.7, 6);
          if (W.spin > 0.3 && t > (st.horn || 0)) { st.horn = t + 0.9 + hash(t) * 0.8; if (ctx.sound) ctx.sound(hash(t * 3) > 0.5 ? 'll_whirligig_horn' : 'll_whirligig_chimes', p, 0.8); }
        },
        draw: function (pen, t) {
          if (unseen(pen, [p[0], p[1] + 40, p[2]], 60)) return;
          var yaw = WINDWARD + 0.06 * sin(t * 0.17), a = turn(t, by) * 0.42, g = Math.max(0.28, lit([p[0], p[1] + 53, p[2]], t));
          var f = frame(p, yaw), h = point(f, [0, 53, 4.6]), R = 32, k, b, x, sy = sin(yaw), cy = cos(yaw), d1 = dec('whirligig_tile1'), hot = W.spin;
          pen.part(f, 'box', [0, 53, 1.6], [3.0, 3.0, 6.4], '#b0262e'); pen.part(f, 'box', [0, 53, -8.0], [1.2, 1.2, 14], WOODY);
          // the tail that turns her, with her name on it
          pen.part(f, 'box', [0, 54, -18.6], [0.6, 11.0, 10.0], RED, { dec: 'whirligig_tile1', dw: 1, m: g > 0.45 ? 'neon' : '' });
          pen.part(f, 'box', [0, 60.4, -20.0], [0.7, 2.4, 8.0], YELLOW); pen.part(f, 'box', [0, 47.6, -20.0], [0.7, 2.4, 8.0], YELLOW);
          // the great wheel: sails in pairs of boards, cloth between, a rim, lamps
          for (k = 0; k < 16; k++) {
            b = a + k * TAU / 16; var cb = cos(b), sb = sin(b), gg = Math.min(1.3, g * (0.7 + 0.3 * sin(b * 3)) + hot * Math.max(0, sin(t * 16 - k * 1.2)));
            x = cb * 21; raw(pen, 'box', h[0] + x * cy, h[1] + sb * 21, h[2] - x * sy, Math.asin(cb * 0.26), yaw + Math.atan2(sb * 0.26, 0.966), Math.atan2(sb, cb * 0.966), 21, 5.0, 0.34, SAIL[k % 8], gg, 0, dec('whirligig_tile3'));
            x = cb * 15.6; raw(pen, 'box', h[0] + x * cy - sy * 0.4, h[1] + sb * 15.6, h[2] - x * sy - cy * 0.4, 0, yaw, b, 32, 0.6, 0.6, WOODY, 0.1);
            // the lamp at the end of it, and the pinwheel
            x = cb * (R + 1.0); var y = sb * (R + 1.0), on = hot > 0.05 ? sin(t * 14 - k * 1.57) > 0 : ((k + Math.floor(t * 1.6)) % 4 === 0);
            raw(pen, 'box', h[0] + x * cy + sy * 0.6, h[1] + y, h[2] - x * sy + cy * 0.6, 0, yaw, b, 1.3, 1.3, 1.3, on ? '#fff6d0' : JEWEL[k % 4], on ? 1.2 : 0.5, 'neon');
            if (k % 2 === 0) for (var q = 0; q < 4; q++) {
              var c2 = a * 6 + q * PI / 2, X = x + cos(c2) * 1.9, Y = y + sin(c2) * 1.9;
              raw(pen, 'box', h[0] + X * cy + sy * 1.6, h[1] + Y, h[2] - X * sy + cy * 1.6, 0, yaw, c2, 3.4, 1.5, 0.2, q % 2 ? YELLOW : PINK, g);
            }
          }
          hoop(pen, h, yaw, a, R - 1.4, 32, YELLOW, g, 0.8); hoop(pen, h, yaw, a, 10.6, 16, RED, g, 0.7);
          // the one that goes the other way
          var h2 = point(f, [0, 53, 6.6]);
          sails(pen, h2, yaw, -a * 2.3, { n: 8, r0: 2.4, r1: 12.6, w: 3.4, p: -0.34, c: [YELLOW, BLUE], hub: 0 }, g);
          raw(pen, 'disc', h2[0] + sy * 0.8, h2[1], h2[2] + cy * 0.8, 0, yaw, -a, 6.4, 6.4, 1.0, '#ffd84a', 0.6 + g, 0, dec('whirligig_jewels'));
          raw(pen, 'star', h2[0] + sy * 2.2, h2[1], h2[2] + cy * 2.2, 0, yaw, a * 3, 4.0, 3.8, 0.8, RED, 0.6 + g, 'neon');
          // the merry-go-round: overhead, the other way about
          var c = turn(t, by) * 0.5, F = frame([p[0], p[1] + 14.6, p[2]], c), lift = clamp(0.16 + force(t, by) * 0.1 + hot * 0.4, 0, 0.9);
          for (k = 0; k < 12; k++) {
            var A = child(F, [0, 0, 0], 0, k * TAU / 12, 0), col = [RED, CREAM, TEAL, CREAM, YELLOW, CREAM][k % 6];
            pen.part(A, 'box', [13.0, 0, 0], [26, 0.6, 0.6], WOODY); pen.part(A, 'box', [26.4, 0.3, 0], [1.0, 1.4, 13.9], k % 2 ? RED : YELLOW);
            pen.part(A, 'box', [15.0, 1.6, 0], [22.0, 0.3, 4.4], col, { rz: -0.14 });
            var S = child(A, [25.4, -0.4, 0], 0, 0, lift);
            if (k % 3 === 0) {
              pen.part(S, 'box', [0, -1.6, 0], [0.2, 3.2, 0.2], STEELY); pen.part(S, 'bell', [0, -4.4, 0], [3.4, 3.4, 3.4], '#e8b83a', { m: hot > 0.1 || g > 0.6 ? 'neon' : 'metal' });
            } else {
              pen.part(S, 'box', [0, -3.4, 0], [0.4, 6.4, 5.4], [TEAL, PINK, BLUE, ORANGE][k % 4], { dec: 'whirligig_tile1', dw: 1, m: g > 0.42 ? 'neon' : '' });
            }
            var lampOn = hot > 0.05 ? (k + Math.floor(t * 12)) % 3 === 0 : (k + Math.floor(t * 2)) % 3 === 0;
            pen.part(A, 'box', [27.2, 0.3, 0], [0.8, 0.9, 0.9], lampOn ? '#fff6d0' : '#ffb02e', { m: 'neon' });
          }
          // the stripes climb the mast, and there is a star on top
          for (k = 0; k < 14; k++) {
            var z = (k * 4.6 + c * 3.2) % 64;
            if (z < 0) z += 64;
            pen.part(frame([p[0], p[1] + 2 + z, p[2]], z * 0.5 + c * 1.2), 'box', [0, 0, 1.55], [2.6, 0.9, 0.8], k % 2 ? '#ffd84a' : RED, { m: hot > 0.1 ? 'neon' : '' });
          }
          var T1 = frame([p[0], p[1] + 68, p[2]], c * 1.6);
          pen.part(T1, 'star', [0, 1.6, 0], [6.4, 6.1, 1.0], '#ffe27a', { m: 'neon' }); pen.part(T1, 'box', [0, -1.6, 0], [0.7, 2.6, 0.7], STEELY);
          sparkle(pen, p[0], p[1] + 69.6, p[2], 9 + 3 * sin(t * 3) + hot * 8, '#fff4c0', 0.5 + 0.3 * sin(t * 2.3));
          if (g > 0.6 || hot > 0.05) for (k = 0; k < 8; k++) {
            b = a + (k + 0.5) * TAU / 8 + (hot > 0.05 ? Math.floor(t * 9) * 0.39 : 0); x = cos(b) * (18 + (k % 3) * 6);
            sparkle(pen, h[0] + x * cy, h[1] + sin(b) * (18 + (k % 3) * 6), h[2] - x * sy, 7 + g * 4, JEWEL[k % 5], Math.min(0.9, g - 0.3 + hot));
          }
        }
      };
    });

    /* The brake: a lever as long as a man, hard over, until it is not. */
    Rigs.register('whirligig_brake', function (spec) {
      var p = spec.p, st = { k: 0 };
      return {
        radius: 20,
        update: function (dt, t) { st.k = approach(st.k, W.spin > 0.02 && t - W.lure < 17 ? 1 : 0, W.spin > 0.02 ? 7 : 1.2, dt); },
        draw: function (pen, t) {
          var f = frame(p, PI), L1 = child(f, [0, 0, 0], 0.62 - st.k * 1.3 + (st.k > 0.5 ? sin(t * 40) * 0.02 : 0), 0, 0);
          pen.part(L1, 'box', [0, 2.6, 0], [0.7, 5.6, 0.7], '#b0262e', { m: 'metal' }); pen.part(L1, 'box', [0, 5.6, 0], [1.7, 0.8, 0.8], '#ffd84a', { m: 'neon' });
          for (var k = 0; k < 5; k++) pen.part(child(f, [0, 0, 0], 0.62 - k * 0.32, 0, 0), 'box', [0.8, 2.6, 0], [0.24, 0.5, 0.6], STEELY, { m: 'metal' });
          pen.part(f, 'cyl', [0, 0, 0], [1.6, 2.4, 1.6], STEELY, { rz: PI / 2, m: 'metal' });
        }
      };
    });

    // ============================================================= under the hill
    /* What is below ground is only drawn for whoever is down there with it
       (or looking down one of the stairs). */
    function below(pen, y, far, p) {
      var e = pen.eye;
      return !e || (e[1] < y && (e[1] > -1.5 || buried(e))) || (p && pen.away(p) < far);
    }
    /* A toothed wheel seen face on: hub at world ``h``, its axle along
       ``yaw``: a rim, spokes, teeth, all turning together. */
    function gear(pen, h, yaw, a, r, teeth, c, thick, spokes, c2) {
      var sy = sin(yaw), cy = cos(yaw), k, b, x;
      hoop(pen, h, yaw, a, r * 0.86, Math.max(10, Math.round(teeth / 2)), c, 0.1, r * 0.2 + 0.4, 'metal');
      for (k = 0; k < teeth; k++) {
        b = a + k * TAU / teeth; x = cos(b) * r;
        raw(pen, 'box', h[0] + x * cy, h[1] + sin(b) * r, h[2] - x * sy, 0, yaw, b, r * 0.22, TAU * r / teeth * 0.48, thick, c2 || c, 0.1, 'metal');
      }
      for (k = 0; k < spokes; k++) raw(pen, 'box', h[0], h[1], h[2], 0, yaw, a + k * PI / spokes, r * 1.6, r * 0.13 + 0.2, thick * 0.6, c, 0.1, 'metal');
      raw(pen, 'cyl', h[0], h[1], h[2], PI / 2, yaw, 0, r * 0.42, thick * 1.5, r * 0.42, YELLOW, 0.2);
      for (k = 0; k < 3; k++) { b = a + k * TAU / 3 + 0.4; x = cos(b) * r * 0.55; raw(pen, 'cyl', h[0] + x * cy + sy * thick * 0.6, h[1] + sin(b) * r * 0.55, h[2] - x * sy + cy * thick * 0.6, PI / 2, yaw, 0, 0.8, 0.3, 0.8, JEWEL[k], 1, 'neon'); }
    }
    /* A pulley on the line shaft (its axle along z) and the belt down off it. */
    function pulley(pen, x, y, z, r, a, c, to) {
      var h = [x, y, z], k;
      hoop(pen, h, 0, a, r, 10, c, 0.15, 0.7);
      for (k = 0; k < 2; k++) raw(pen, 'box', x, y, z, 0, 0, a + k * PI / 2, r * 1.9, 0.4, 0.4, STEELY, 0.1, 'metal');
      if (!to) return;
      var dx = to[0] - x, dy = to[1] - y, l = Math.sqrt(dx * dx + dy * dy), ang = Math.atan2(dy, dx);
      for (k = -1; k <= 1; k += 2) {
        raw(pen, 'box', x + dx / 2 - sin(ang) * k * r * 0.9, y + dy / 2 + cos(ang) * k * r * 0.9, z, 0, 0, ang + k * (to[2] - r) / l * -0.9, l, 0.2, 0.9, '#5a4030', 0);
        for (var q = 0; q < 3; q++) {
          var u = ((a * r * k / l) % 1 + 1 + q / 3) % 1;
          raw(pen, 'box', x + dx * u - sin(ang) * k * (r * (1 - u) + to[2] * u) * 0.98, y + dy * u + cos(ang) * k * (r * (1 - u) + to[2] * u) * 0.98, z, 0, 0, ang, 0.7, 0.24, 0.94, CREAM, 0.2);
        }
      }
    }
    Rigs.register('whirligig_shaft', function (spec) {
      var p = spec.p, x = p[0], y = p[1], z0 = spec.z0, z1 = spec.z1, st = {};
      return {
        radius: 110,
        update: function (dt, t, ctx) { var v = ctx.viewer ? ctx.viewer() : null; if (v && v.eye && v.eye[1] < 0 && Math.abs(v.eye[0] - x) < 16) murmur(st, t, ctx, [x, y, clamp(v.eye[2], z0, z1)], 60, 'll_whirligig_works', 0.5, 1.5); },
        draw: function (pen, t) {
          if (!below(pen, 1, 0)) return;
          var a = turn(t, 0) * 1.7, k, z;
          for (z = z0; z < z1 - 1; z += 10) {
            raw(pen, 'box', x, y, z + 5, 0, 0, a, 1.0, 1.0, 9.6, '#c8ccd2', 0.1, 'metal');
            raw(pen, 'cyl', x, y, z + 5, PI / 2, 0, 0, 2.0, 1.2, 2.0, k % 2 ? RED : '#8a9096', 0.1);
            raw(pen, 'box', x + cos(a) * 0.95, y + sin(a) * 0.95, z + 5, 0, 0, a, 0.5, 0.5, 1.3, YELLOW, 0.8, 'neon');
            k = (k || 0) + 1;
          }
          var P = spec.pulleys || [];
          for (k = 0; k < P.length; k++) {
            var q = P[k];
            pulley(pen, x, y, p[2] + q[0], q[1], a, [RED, TEAL, YELLOW, BLUE][k % 4], [x + q[2], q[3], q[4]]);
            var m = [x + q[2], q[3], p[2] + q[0]], b = a * q[1] / q[4];
            hoop(pen, m, 0, b, q[4], 8, STEELY, 0.1, 0.6, 'metal');
            // what each belt drives: a saw, a fan of polished tins, a wheel of pictures
            if (k % 3 === 0) { for (var s = 0; s < 12; s++) { var c = b * 1.0 + s * TAU / 12; raw(pen, 'box', m[0] + cos(c) * 2.6, m[1] + sin(c) * 2.6, m[2] - 2.2, 0, 0, c + 0.5, 0.9, 0.7, 0.2, '#dfe4ea', 0.2, 'metal'); } raw(pen, 'cyl', m[0], m[1], m[2] - 2.2, PI / 2, 0, 0, 5.0, 0.2, 5.0, '#c8ccd2', 0.1, 'metal'); }
            else if (k % 3 === 1) sails(pen, [m[0], m[1], m[2] - 2.4], 0, b, { n: 8, r0: 0.6, r1: 3.2, w: 1.4, p: 0.5, c: [JEWEL[1], JEWEL[0]], d: 'whirligig_tile1' }, 0.5);
            else { raw(pen, 'cyl', m[0], m[1], m[2] - 2.2, PI / 2, 0, 0, 5.4, 0.5, 5.4, BLUE, 0.1); for (s = 0; s < 6; s++) { c = b * 0.4 + s * TAU / 6; raw(pen, 'box', m[0] + cos(c) * 2.0, m[1] + sin(c) * 2.0, m[2] - 2.5, 0, 0, 0, 1.0, 1.3, 0.2, [CREAM, YELLOW, PINK][s % 3], 0.5); } }
            raw(pen, 'box', m[0], m[1], m[2] - 1.0, 0, 0, b, 0.6, 0.6, 3.4, '#c8ccd2', 0.1, 'metal');
          }
          // the belt down to the flywheel in the cellar
          if (spec.fly) pulley(pen, x, y, z0 + 4, 2.4, a, RED, null);
        }
      };
    });

    /* The flywheel, twenty one feet across in its pit, and the governor that
       has an opinion about how fast it goes. */
    Rigs.register('whirligig_flywheel', function (spec) {
      var p = spec.p;
      return {
        radius: 34,
        draw: function (pen, t) {
          if (!below(pen, 3, 0)) return;
          var a = turn(t, 0) * 0.62, w = force(t, 0), k, b, h = p;
          hoop(pen, h, 0, a, 7.5, 20, RED, 0.12, 1.7); hoop(pen, h, 0, a, 6.4, 20, YELLOW, 0.2, 0.5);
          for (k = 0; k < 3; k++) raw(pen, 'box', h[0], h[1], h[2], 0, 0, a + k * PI / 3, 14.0, 1.1, 1.0, '#8a2a22', 0.1);
          for (k = 0; k < 10; k++) { b = a + (k + 0.5) * TAU / 10; raw(pen, 'cyl', h[0] + cos(b) * 7.5, h[1] + sin(b) * 7.5, h[2] + 0.95, PI / 2, 0, 0, 1.2, 0.3, 1.2, JEWEL[k % 4], 1, 'neon'); }
          raw(pen, 'cyl', h[0], h[1], h[2], PI / 2, 0, 0, 3.6, 3.2, 3.6, STEELY, 0.1, 'metal');
          raw(pen, 'cyl', h[0], h[1], h[2], PI / 2, 0, 0, 1.4, 7.6, 1.4, '#6f767d', 0.1, 'metal');
          // the governor on the end of the pit's rail
          var G = frame([p[0] - 14.6, p[1] - 0.6, p[2] + 6.4], a * 5), out = clamp(0.35 + w * 0.42, 0.3, 1.25);
          pen.part(G, 'cyl', [0, 1.6, 0], [0.5, 6.4, 0.5], STEELY, { m: 'metal' });
          for (k = 0; k < 2; k++) {
            var A = child(child(G, [0, 4.4, 0], 0, k * PI, 0), [0, 0, 0], 0, 0, out);
            pen.part(A, 'box', [0, -1.6, 0], [0.24, 3.2, 0.24], '#dfe4ea', { m: 'metal' }); pen.part(A, 'sph', [0, -3.4, 0], [1.5, 1.5, 1.5], '#e8b83a', { m: 'metal' });
          }
          pen.part(G, 'cyl', [0, 1.0 + out * 1.4, 0], [1.3, 0.8, 1.3], RED);
        }
      };
    });

    /* The heart: the great wheels on the walls, the bevels at the foot of the
       shaft, its collars going up into the dark; a pendulum for no reason
       but that it was there. */
    Rigs.register('whirligig_heart', function (spec) {
      var p = spec.p, x = p[0], y = p[1], z = p[2], st = {};
      return {
        radius: 80,
        update: function (dt, t, ctx) { murmur(st, t, ctx, [x, y + 6, z], 44, 'll_whirligig_works', 0.7, 1.7); },
        draw: function (pen, t) {
          var e = pen.eye;
          if (e && !(Math.abs(e[0] - x) < 34 && Math.abs(e[2] - z) < 36) && !below(pen, 1, 0)) return;
          var a = turn(t, 0) * 0.5, k, b;
          // on the east wall: twenty three teeth to fourteen, to nineteen
          if (!e || e[1] < y + 44) {
            gear(pen, [x + 24.6, y + 12.0, z - 12.0], -PI / 2, a, 9.4, 24, '#b0482e', 1.8, 3, '#c85a36');
            gear(pen, [x + 24.6, y + 13.4, z + 3.6], -PI / 2, -a * 24 / 15, 5.9, 15, '#2f8a8e', 1.8, 2, '#3aa4a8');
            gear(pen, [x + 24.6, y + 22.6, z + 12.6], -PI / 2, a * 24 / 19 + 0.1, 7.4, 19, '#d8a02e', 1.8, 3, '#f0b83a');
            // and on the west, over the belt way's mouth
            gear(pen, [x - 24.6, y + 20.6, z - 9.0], PI / 2, a * 0.8, 10.6, 28, '#3a62a8', 1.8, 4, '#4a78c8');
            gear(pen, [x - 24.6, y + 21.4, z + 9.2], PI / 2, -a * 0.8 * 28 / 18 + 0.1, 6.9, 18, '#b0482e', 1.8, 3, '#c85a36');
            // the bevels at the foot of the shaft: the tunnel's wheel, the shaft's crown
            gear(pen, [x - 3, y + 9.4, z - 5.0], 0, turn(t, 0) * 1.7, 3.0, 12, '#8a9096', 1.2, 2, '#b8bec6');
          }
          for (k = 0; k < 16; k++) {
            b = a * 1.1 + k * TAU / 16;
            raw(pen, 'box', x + cos(b) * 5.2, y + 5.8, z - sin(b) * 5.2, 0, b, 0, 1.4, 1.2, 0.9, k % 4 ? '#b8bec6' : YELLOW, k % 4 ? 0.1 : 0.7, k % 4 ? 'metal' : 'neon');
          }
          raw(pen, 'cyl', x, y + 5.7, z, 0, a, 0, 9.4, 0.8, 9.4, '#6f767d', 0.1, 'metal');
          // collars and arms all the way up
          for (k = 0; k < 9; k++) {
            var Y = y + 15 + k * 5.6; b = a * 1.1 + k * 0.7;
            raw(pen, 'cyl', x, Y, z, 0, 0, 0, 4.0, 0.9, 4.0, k % 2 ? RED : TEAL, 0.2);
            raw(pen, 'box', x, Y, z, 0, b, 0, 9.4, 0.5, 0.5, YELLOW, 0.3);
            for (var s = -1; s <= 1; s += 2) raw(pen, 'box', x + cos(b) * 4.8 * s, Y, z - sin(b) * 4.8 * s, 0, b, 0, 0.9, 1.0, 0.9, JEWEL[(k + (s > 0 ? 1 : 0)) % 5], 1, 'neon');
          }
          // the pendulum
          var L1 = child(frame([x - 17, y + 34.6, z + 23.6], 0), [0, 0, 0], 0, 0, sin(t * 1.25) * 0.24);
          pen.part(L1, 'box', [0, -10, 0], [0.4, 20, 0.4], STEELY, { m: 'metal' }); pen.part(L1, 'cyl', [0, -21, 0], [5.4, 1.2, 5.4], '#e8b83a', { rx: PI / 2, m: 'metal' });
          pen.part(L1, 'disc', [0, -21, -0.66], [4.2, 4.2, 0.2], '#2a2e3a', { dec: 'whirligig_jewels', ry: PI });
        }
      };
    });

    /* The hall of spare heads.  They have been there for years with nothing
       to look at. */
    Rigs.register('whirligig_heads', function (spec) {
      var pts = spec.points || [], HAIR = ['#6a4a2a', '#e8b83a', '#2a2622', '#b8482a', '#d8d0c8'], SK = [SKIN, '#e8c8a0', '#b88a5a', '#8a5f3e', '#f0d8b8'], yaws = [];
      return {
        radius: 60,
        draw: function (pen, t, ctx) {
          var e = pen.eye, dt = 0.016;
          if (e && Math.hypot(e[0] - spec.p[0], e[1] - spec.p[1], e[2] - spec.p[2]) > 62) return;
          for (var i = 0; i < pts.length; i++) {
            var q = pts[i], out = q[0] < spec.p[0] ? PI / 2 : -PI / 2, want = 0;
            if (pen.away(q) > 46) continue;
            if (e) { want = Math.atan2(e[0] - q[0], e[2] - q[2]) - out; while (want > PI) want -= TAU; while (want < -PI) want += TAU; want = clamp(want, -1.25, 1.25); }
            yaws[i] = approach(yaws[i] || 0, want, 2.2 + (i % 5) * 0.6, dt);
            var s = 0.8 + (i * 7 % 5) * 0.09, H = child(frame(q, out + yaws[i], s), [0, 0, 0], 0.05 * sin(t * 1.3 + i), 0, 0.06 * sin(t + i * 2)), c = SK[i * 3 % 5], k = i % 9;
            pen.part(H, 'cyl', [0, 0.3, 0], [0.7, 0.7, 0.7], WOODY); pen.part(H, 'box', [0, 1.5, 0], [1.7, 1.9, 1.6], c);
            if (k === 0) { pen.part(H, 'box', [0, 2.55, 0], [3.0, 0.2, 2.8], '#7a4a24'); pen.part(H, 'box', [0, 3.1, 0], [1.7, 1.0, 1.6], '#7a4a24'); }
            else if (k === 1) { pen.part(H, 'box', [0, 2.6, -0.1], [1.9, 0.7, 1.8], HAIR[1]); pen.part(H, 'box', [0, 1.6, -0.9], [2.0, 2.2, 0.5], HAIR[1]); }
            else if (k === 2) { pen.part(H, 'box', [0, 2.55, 0], [1.9, 0.6, 1.8], RED); pen.part(H, 'box', [0, 2.3, 1.2], [1.6, 0.2, 0.9], RED); }
            else if (k === 3) { pen.part(H, 'box', [0, 2.6, 0], [2.3, 0.2, 2.2], BLACK); pen.part(H, 'box', [0, 3.6, 0], [1.6, 1.9, 1.5], BLACK); }
            else if (k === 4) { pen.part(H, 'box', [0, 2.2, -0.1], [2.0, 1.1, 1.8], WHITE); pen.part(H, 'box', [0, 0.7, 0.4], [1.2, 0.3, 1.2], WHITE); }
            else if (k === 5) { pen.part(H, 'box', [0, 2.6, 0], [1.8, 0.5, 1.7], HAIR[3]); pen.part(H, 'box', [0, 3.3, -0.4], [1.0, 1.0, 1.0], HAIR[3]); }
            else if (k === 6) { pen.part(H, 'box', [0, 2.7, 0], [0.5, 1.1, 2.0], HAIR[4]); }
            else if (k === 7) { pen.part(H, 'torus', [0, 3.2, 0], [2.2, 1.0, 2.2], '#ffe66a', { m: 'neon' }); }
            else { pen.part(H, 'box', [0, 2.6, 0], [1.9, 0.6, 1.8], TEAL); pen.part(H, 'box', [0, 0.9, 0.75], [1.5, 0.9, 0.5], HAIR[2]); }
          }
        }
      };
    });

    /* The belt way: what is good enough goes by on it, into the hill. */
    Rigs.register('whirligig_belt', function (spec) {
      var p = spec.p, x0 = spec.x0, x1 = spec.x1, y = p[1], z = p[2], n = 22, L1 = x1 - x0;
      return {
        radius: 100,
        draw: function (pen, t) {
          if (!below(pen, 2, 70, [x0, y, z])) return;
          var go = turn(t, 0) * 1.1, k;
          for (k = 0; k < 26; k++) {
            var rx = x0 + (k + 0.5) * L1 / 26;
            if (Math.abs(rx - (pen.eye ? pen.eye[0] : rx)) > 90) continue;
            raw(pen, 'box', x0 + (((k / 26) * L1 + go) % L1 + L1) % L1, y + 0.08, z, 0, 0, 0, 0.5, 0.2, 2.6, k % 2 ? CREAM : '#8a7a68', 0.1);
          }
          for (k = 0; k < n; k++) {
            var u = ((k / n * L1 + go) % L1 + L1) % L1, X = x0 + u, h = hash(k * 3.3), s = k % 7;
            if (pen.eye && Math.abs(X - pen.eye[0]) > 80) continue;
            var F = frame([X, y + 0.2, z + (hash(k) - 0.5) * 0.8], h * 6);
            if (s === 0) { pen.part(F, 'torus', [0, 1.7, 0], [3.4, 1.4, 3.4], BLACK, { rx: PI / 2 }); pen.part(F, 'box', [0, 1.7, 0], [2.8, 0.14, 0.14], STEELY, { rz: h * 3 }); }
            else if (s === 1) pen.part(F, 'cyl', [0, 0.9, 0], [2.6, 0.5, 2.6], '#d8dce2', { rx: 1.2, m: 'metal' });
            else if (s === 2) pen.part(F, 'box', [0, 1.2, 0], [2.6, 2.6, 0.2], '#c8ccd2', { dec: 'whirligig_s_' + ['stop', 'yield', 'deer', 'curve'][k % 4], rx: -0.4 });
            else if (s === 3) { pen.part(F, 'box', [0, 1.0, 0], [1.6, 2.0, 1.4], '#f4f0e6'); pen.part(F, 'box', [0, 2.1, 0], [1.7, 0.2, 1.5], '#9ad0c8'); }
            else if (s === 4) { pen.part(F, 'box', [0, 1.4, 0], [0.4, 3.6, 0.9], RED, { rz: 1.1 }); pen.part(F, 'box', [0, 1.4, 0], [0.4, 3.6, 0.9], YELLOW, { rz: -0.5 }); }
            else if (s === 5) pen.part(F, 'cog', [0, 1.4, 0], [2.8, 2.8, 0.6], '#b0482e', { m: 'metal', rx: -0.3 });
            else { pen.part(F, 'box', [0, 0.8, 0], [2.2, 1.6, 1.6], [TEAL, ORANGE, PINK][k % 3]); pen.part(F, 'cyl', [0.7, 1.9, 0], [0.5, 0.8, 0.5], '#d8dce2', { m: 'metal' }); }
          }
        }
      };
    });

    // ================================================================ the farm
    /* The barn: the fire in the forge and what flies off the anvil, the lathe
       and its belt, three small ones trying themselves out over the well, a
       crate on the hoist. */
    Rigs.register('whirligig_workshop', function (spec) {
      var p = spec.p, fire = spec.fire_p, lathe = spec.lathe_p, anvil = spec.anvil_p, hoist = spec.hoist_p, st = {};
      function lift(pen, t) {
        // the hoist over the yard: whatever was going up when he stopped
        var S = child(frame(hoist, 0), [0, 0, 0], sin(t * 0.83) * 0.05, sin(t * 0.21) * 0.8, sin(t * 1.07 + 1) * 0.07 * force(t, 0));
        pen.part(S, 'box', [0, -1.4, 0], [0.16, 2.8, 0.16], CREAM); pen.part(S, 'box', [0, -2.8, 0], [0.7, 0.9, 0.5], STEELY, { m: 'metal' });
        pen.part(S, 'box', [0, -5.2, 0], [3.6, 3.4, 3.0], '#c89a5a'); pen.part(S, 'box', [0, -5.2, 0], [3.7, 0.4, 3.1], WOODY); pen.part(S, 'box', [0.6, -3.2, 0], [0.4, 1.8, 1.0], RED, { rz: 0.4 }); pen.part(S, 'box', [-0.8, -3.2, 0.3], [0.4, 2.0, 1.0], YELLOW, { rz: -0.3 });
      }
      return {
        radius: 80,
        update: function (dt, t, ctx) { murmur(st, t, ctx, lathe, 34, 'll_whirligig_works', 0.4, 2.0); },
        draw: function (pen, t) {
          var k, u, a = turn(t, 0) * 0.8;
          if (buried(pen.eye) && pen.away(p) > 60) return;
          if (pen.away(p) < 75) for (k = 0; k < 9; k++) {
            u = (t * (1.1 + hash(k) * 0.7) + hash(k * 3)) % 1;
            raw(pen, 'box', fire[0] + (hash(k * 7) - 0.5) * 4.2, fire[1] + 0.2 + u * 3.0, fire[2] + (hash(k * 5) - 0.5) * 2.4, 0, t * 2 + k, 0, 1.3 * (1 - u * 0.7), 1.2, 1.3 * (1 - u * 0.7), u < 0.35 ? '#ffe08a' : (u < 0.7 ? '#ff9a3a' : '#e84a1a'), 1, 'neon');
          }
          if (pen.away(p) > 75) { lift(pen, t); return; }
          for (k = 0; k < 5; k++) raw(pen, 'box', fire[0] - 1.8 + k * 0.9, fire[1] + 0.14, fire[2] + (k % 2 - 0.5), 0, k, 0, 1.2, 0.5, 1.0, k % 2 ? '#ff6a2a' : '#5a2418', k % 2, k % 2 ? 'neon' : '');
          // the hammer that goes by itself off the shaft, and its sparks
          var beat = (t * 1.3) % 1, up = beat < 0.7 ? beat / 0.7 : 1 - (beat - 0.7) / 0.3, H = child(frame(anvil, -0.6), [0, 0.4, -3.4], -0.05 - up * 0.75, 0, 0);
          pen.part(H, 'box', [0, 0, 1.7], [0.4, 0.4, 4.2], WOODY); pen.part(H, 'box', [0, 0, 3.5], [1.0, 1.4, 0.9], STEELY, { m: 'metal' });
          raw(pen, 'box', anvil[0], anvil[1] + 0.25, anvil[2], 0, 0.6, 0, 2.2, 0.3, 0.5, '#ff8a3a', 1, 'neon');
          if (beat > 0.96 || beat < 0.28) for (k = 0; k < 7; k++) { u = (beat + 0.04) % 1; raw(pen, 'box', anvil[0] + sin(k * 2.4) * u * 9, anvil[1] + 0.6 + u * 6 - u * u * 16, anvil[2] + cos(k * 2.4) * u * 9, 0, 0, 0, 0.2, 0.2, 0.2, '#ffd86a', 1, 'neon', null, 1 - u * 2.6); }
          // the lathe
          raw(pen, 'cyl', lathe[0], lathe[1], lathe[2], a * 4, 0, PI / 2, 0.9, 4.0, 0.9, '#d8a868', 0.1); raw(pen, 'box', lathe[0] + 0.4, lathe[1], lathe[2], a * 4, 0, 0, 0.9, 1.15, 1.15, '#c8905a', 0.1);
          hoop(pen, [lathe[0] - 3.0, lathe[1], lathe[2]], PI / 2, a * 4, 1.1, 8, RED, 0.2, 0.5);
          for (k = -1; k <= 1; k += 2) raw(pen, 'box', lathe[0] - 3.0, lathe[1] + 3.6, lathe[2] + k * 1.0, 0, 0, 0, 0.6, 7.2, 0.16, '#5a4030', 0);
          // three on strings over the well in the loft
          for (k = 0; k < 3; k++) {
            var X = p[0] + [-5.4, 5.0, 0.6][k], Z = p[2] + [-4.0, 3.4, 7.0][k], Y = p[1] - [4.4, 7.4, 3.2][k];
            raw(pen, 'box', X, (Y + p[1]) / 2, Z, 0, 0, 0, 0.1, p[1] - Y, 0.1, CREAM, 0.1);
            var F = child(frame([X, Y - 0.6, Z], t * 0.24 + k * 2 + sin(t * 0.7 + k) * 0.4), [0, 0, 0], sin(t * 0.9 + k) * 0.06, 0, 0);
            pen.part(F, 'box', [0, 0, -0.4], [0.9, 1.0, 3.4], [YELLOW, TEAL, PINK][k]); pen.part(F, 'box', [0, 0.5, -2.1], [0.2, 1.4, 1.1], RED);
            sails(pen, point(F, [0, 0, 1.5]), head(F), a * 5 + k, { n: 4, r0: 0.3, r1: 2.1, w: 0.8, p: 0.4, c: [RED, CREAM] }, 0.3);
          }
          lift(pen, t);
        }
      };
    });

    /* The rooster on the barn: gilded, two-dimensional, never wrong. */
    Rigs.register('whirligig_rooster', function (spec) {
      return {
        radius: 40,
        draw: function (pen, t) {
          if (unseen(pen, spec.p, 10)) return;
          var f = frame(spec.p, WINDWARD + sin(t * 0.19) * 0.7 + sin(t * 1.3) * 0.06), G = '#ffd05a', m = { m: lit(spec.p, t) > 0.5 ? 'neon' : 'metal' };
          pen.part(f, 'box', [0, 0, 0], [0.4, 0.4, 9.0], G, m); pen.part(f, 'cone', [0, 0, 5.0], [1.6, 1.8, 1.6], RED, { rx: PI / 2 });
          pen.part(f, 'box', [0, 2.0, 0.2], [0.4, 2.4, 3.4], G, m); pen.part(f, 'box', [0, 3.6, 1.6], [0.4, 2.6, 1.3], G, m); pen.part(f, 'box', [0, 5.0, 2.0], [0.4, 1.3, 1.6], G, m);
          pen.part(f, 'box', [0, 5.9, 1.9], [0.44, 0.7, 1.5], RED); pen.part(f, 'box', [0, 4.0, 2.7], [0.44, 0.9, 0.5], RED); pen.part(f, 'box', [0, 4.9, 3.1], [0.4, 0.5, 0.8], ORANGE);
          for (var k = 0; k < 4; k++) pen.part(child(f, [0, 2.4, -1.2], -0.3 + k * 0.36, 0, 0), 'box', [0, 1.6, -0.6], [0.34, 3.6, 0.8], [G, TEAL, RED, G][k], m);
          pen.part(f, 'box', [0, 0.6, 0.2], [0.3, 1.0, 0.5], ORANGE);
          var c = frame([spec.p[0], spec.p[1] - 1.6, spec.p[2]], 0);
          pen.part(c, 'box', [0, 0, 0], [5.4, 0.2, 0.2], '#d8b04a'); pen.part(c, 'box', [0, 0, 0], [0.2, 0.2, 5.4], '#d8b04a');
        }
      };
    });

    /* The dog.  Nobody made it wear the hat. */
    Rigs.register('whirligig_dog', function (spec) {
      var W1 = spec.walk_path || [spec.p], n = W1.length, st = { x: W1[0][0], z: W1[0][2], y: W1[0][1], yaw: 0, k: 1, step: 0, sit: 0, heed: 0, go: 0 };
      return {
        radius: 220, blocks: true,
        update: function (dt, t, ctx) {
          // it makes its rounds; if somebody comes near it sits and looks up at them
          var who = null, best = 15, list = ctx.players ? ctx.players() : [], i;
          for (i = 0; i < list.length; i++) { var q = list[i].pos, d = q ? Math.hypot(q[0] - st.x, q[2] - st.z) : 99; if (d < best && Math.abs(q[1] - st.y) < 6) { best = d; who = q; } }
          var bad = ctx.zombies ? ctx.zombies() : [], run = false;
          for (i = 0; i < bad.length; i++) { var b = bad[i].pos; if (b && Math.hypot(b[0] - st.x, b[2] - st.z) < 22) run = true; }
          var to = W1[st.k], dx = to[0] - st.x, dz = to[2] - st.z, m = Math.hypot(dx, dz), sp = run ? 15 : (who ? 0 : 6.5);
          if (m < 1.5) { st.k = (st.k + 1) % n; return; }
          st.sit = approach(st.sit, who && !run ? 1 : 0, 5, dt); st.go = approach(st.go, sp, 5, dt);
          st.x += dx / m * st.go * dt; st.z += dz / m * st.go * dt; st.y += (to[1] - st.y) * Math.min(1, st.go * dt / Math.max(1, m)); st.step += st.go * dt * 1.5;
          st.yaw = approachAngle(st.yaw, who && !run ? Math.atan2(who[0] - st.x, who[2] - st.z) : Math.atan2(dx, dz), 6, dt);
          if ((who || run) && t > (st.bark || 0)) { st.bark = t + 7 + hash(t) * 9; if (ctx.sound) ctx.sound('ll_whirligig_bark', [st.x, st.y, st.z], 0.6); }
        },
        draw: function (pen, t) {
          if (buried(pen.eye) || pen.away([st.x, st.y, st.z]) > 190) return;
          var s = st.sit, f = frame([st.x, st.y, st.z], st.yaw, 1.15), C = '#d8a868', D = '#8a5a34', B = child(f, [0, 1.9 - s * 0.35, 0], -s * 0.5, 0, 0), k;
          pen.part(B, 'box', [0, 0, 0], [1.2, 1.2, 2.8], C); pen.part(B, 'box', [0, 0.36, -0.5], [1.24, 0.7, 1.5], D);
          for (k = 0; k < 4; k++) {
            var fr = k < 2, sw = sin(st.step + (k === 0 || k === 3 ? 0 : PI)) * 0.6 * (1 - s) * Math.min(1, st.go / 4);
            pen.part(child(B, [k % 2 ? 0.4 : -0.4, -0.4, fr ? 1.0 : -1.0], sw + (fr ? s * 0.5 : -s * 1.0), 0, 0), 'box', [0, -0.8, 0], [0.42, 1.6, 0.42], C);
          }
          pen.part(child(B, [0, 0.4, -1.4], -0.7, sin(t * (9 + s * 6)) * 0.6, 0), 'box', [0, 0.7, -0.1], [0.32, 1.6, 0.32], D);
          var H = child(B, [0, 0.7, 1.4], s * 0.5 - 0.1, sin(t * 0.7) * 0.2, sin(t * 0.9) * 0.1);
          pen.part(H, 'box', [0, 0.5, 0.2], [1.25, 1.2, 1.25], C); pen.part(H, 'box', [0, 0.24, 1.1], [0.75, 0.65, 0.9], '#f0dcb8'); pen.part(H, 'box', [0, 0.5, 1.6], [0.4, 0.3, 0.2], BLACK);
          for (k = -1; k <= 1; k += 2) { pen.part(H, 'box', [k * 0.72, 0.4, 0], [0.24, 1.1, 0.7], D); pen.part(H, 'box', [k * 0.32, 0.72, 0.84], [0.18, 0.22, 0.06], BLACK); }
          if (s > 0.5) pen.part(H, 'box', [0, -0.12, 1.3], [0.36, 0.5, 0.14], PINK);
          pen.part(H, 'box', [0, 1.2, 0.1], [1.3, 0.3, 1.2], RED); pen.part(H, 'box', [0, 1.6, 0.1], [0.4, 0.7, 0.4], YELLOW);
          var q = child(H, [0, 2.0, 0.1], 0.2, t * 9 * force(t, 0), 0);
          pen.part(q, 'box', [0, 0, 0], [3.4, 0.1, 0.7], TEAL); pen.part(q, 'box', [0, 0, 0], [0.7, 0.12, 3.4], YELLOW);
        }
      };
    });

    /* The ball in the Shining Room, and what it throws round the walls. */
    Rigs.register('whirligig_ball', function (spec) {
      var p = spec.p, R = spec.room || [18, 16, 13];
      return {
        radius: 40,
        draw: function (pen, t) {
          if (pen.away(p) > 90) return;
          var a = t * 0.5, k;
          for (k = 0; k < 6; k++) raw(pen, 'box', p[0], p[1] + (k - 2.5) * 0.62, p[2], 0, a + k * 0.5, 0, 3.6 - Math.abs(k - 2.5) * 0.7, 0.6, 3.6 - Math.abs(k - 2.5) * 0.7, k % 2 ? '#e8ecf4' : '#a8b0c0', 0.4, 0, dec('whirligig_jewels'));
          for (k = 0; k < 44; k++) {                       // spots of coloured light, going round
            var th = a * (k % 2 ? 1 : -0.7) + k * 2.4, up = -0.8 + (k % 11) * 0.15, dx = cos(th), dz = sin(th), hx = R[0] / 2 - 0.25, hz = R[1] / 2 - 0.25;
            var s = Math.min(hx / Math.max(1e-3, Math.abs(dx)), hz / Math.max(1e-3, Math.abs(dz))), y = p[1] + up * s, side = hx / Math.max(1e-3, Math.abs(dx)) < hz / Math.max(1e-3, Math.abs(dz));
            if (y < p[1] - R[2] + 3.2 || y > p[1] + 2.6) continue;
            raw(pen, 'box', p[0] + dx * s, y, p[2] + dz * s, 0, 0, 0, side ? 0.08 : 1.3, 1.3, side ? 1.3 : 0.08, JEWEL[k % 5], 1, 'neon', null, 0.75);
          }
        }
      };
    });

    /* The chapel: the window that goes round, the colours it lays on the
       floor, the bell that rings when it is asked by the wind. */
    Rigs.register('whirligig_chapel', function (spec) {
      var p = spec.p, bell = spec.bell_p, st = { ring: -99 };
      return {
        radius: 90,
        update: function (dt, t, ctx) {
          if (force(t, 3) > 1.45 && t - st.ring > 9) { st.ring = t; if (nearby(ctx, bell, 150) && ctx.sound) ctx.sound('ll_whirligig_bell', bell, 0.9); }
          murmur(st, t, ctx, p, 40, 'll_whirligig_chimes', 0.4, 6);
        },
        draw: function (pen, t) {
          if (unseen(pen, p, 70) || pen.away(p) > 260) return;
          var a = turn(t, 3) * 0.16, k, G = ['#3a8aff', '#ffb02e', '#e84a7a', '#2ee0a0', '#8a6aff', '#ff7a3a'], yaw = -PI / 2;
          raw(pen, 'disc', p[0], p[1], p[2], 0, yaw, 0, 13.0, 13.0, 0.4, '#2a2430', 0);
          for (k = 0; k < 12; k++) {
            var b = a + k * TAU / 12, c = cos(b) * 4.2;
            raw(pen, 'box', p[0] + sin(yaw) * 0.3, p[1] + sin(b) * 4.2, p[2] - c * sin(yaw), 0, yaw, b, 3.0, 1.7, 0.2, G[k % 6], 1, 'neon');
            b = -a * 1.7 + k * TAU / 12; if (k % 2) continue;
            c = cos(b) * 1.7; raw(pen, 'box', p[0] + sin(yaw) * 0.4, p[1] + sin(b) * 1.7, p[2] - c * sin(yaw), 0, yaw, b, 1.4, 1.0, 0.2, G[(k + 3) % 6], 1, 'neon');
          }
          hoop(pen, [p[0] - 0.3, p[1], p[2]], yaw, a, 6.1, 16, '#e8e0d0', 0.3, 0.6);
          // and on the floor
          if (pen.away(p) < 70) for (k = 0; k < 9; k++) {
            b = a * 1.0 + k * TAU / 9; raw(pen, 'box', p[0] - 24 + cos(b) * 7.4, p[1] - 9.55, p[2] + sin(b) * 6.0, 0, -b, 0, 3.0, 0.06, 1.9, G[k % 6], 1, 'neon', null, 0.34);
          }
          var u = t - st.ring, sw = u < 9 ? sin(u * 3.1) * 0.75 * (1 - u / 9) : 0, B = child(frame(bell, 0), [0, 0, 0], 0, 0, sw + sin(t * 1.4) * 0.04);
          pen.part(B, 'box', [0, -0.5, 0], [0.6, 1.2, 0.6], STEELY); pen.part(B, 'cyl', [0, -2.6, 0], [4.2, 3.2, 4.2], '#c8622e', { m: 'metal' }); pen.part(B, 'hemi', [0, -0.7, 0], [4.2, 1.2, 4.2], '#c8622e', { m: 'metal' });
          pen.part(B, 'cyl', [0, -4.3, 0], [4.8, 0.5, 4.8], '#e8b83a', { m: 'metal' }); pen.part(child(B, [0, -2.0, 0], 0, 0, -sw * 0.7), 'box', [0, -2.0, 0], [0.5, 4.0, 0.5], BLACK);
        }
      };
    });

    /* The little one by her stone: it has never been known to stop. */
    Rigs.register('whirligig_little', function (spec) {
      return {
        radius: 14,
        draw: function (pen, t) {
          if (unseen(pen, spec.p, 6) || pen.away(spec.p) > 90) return;
          var f = frame(spec.p, WINDWARD), h = point(f, [0, 2.6, 0.4]), a = turn(t, 3) * 3.4 + t * 1.2;
          pen.part(f, 'box', [0, 1.2, 0], [0.24, 2.8, 0.24], CREAM);
          for (var k = 0; k < 6; k++) { var b = a + k * TAU / 6; raw(pen, 'leaf', h[0] + cos(b) * 0.95 * cos(head(f)), h[1] + sin(b) * 0.95, h[2] - cos(b) * 0.95 * sin(head(f)), 0, head(f), b - PI / 2, 0.8, 1.5, 0.16, k % 2 ? YELLOW : RED, 0.6); }
          raw(pen, 'cyl', h[0], h[1], h[2], PI / 2, head(f), 0, 0.6, 0.4, 0.6, WHITE, 0.6);
        }
      };
    });

    /* Hub caps in the tunnel, the loose ones. */
    Rigs.register('whirligig_caps', function (spec) {
      var pts = spec.points || [];
      return {
        radius: 60,
        draw: function (pen, t) {
          for (var i = 0; i < pts.length; i++) {
            var q = pts[i];
            if (pen.away(q) > 95 || buried(pen.eye)) continue;
            var a = turn(t, 1) * (1 + hash(i) * 1.6) * (i % 2 ? 1 : -1), yaw = q[2] < spec.p[2] ? 0 : PI, k, r = 1.7;
            raw(pen, 'disc', q[0], q[1], q[2], 0, yaw, a, r * 2, r * 2, 0.5, '#e4e8ee', 0.25, 'metal');
            for (k = 0; k < 5; k++) { var b = a + k * TAU / 5; raw(pen, 'box', q[0] + cos(b) * r * 0.55 * cos(yaw), q[1] + sin(b) * r * 0.55, q[2] + 0.3 * cos(yaw), 0, yaw, b, r * 0.8, 0.3, 0.12, '#5a6270', 0); }
            raw(pen, 'cyl', q[0], q[1], q[2] + 0.36 * cos(yaw), PI / 2, 0, 0, 0.9, 0.2, 0.9, JEWEL[i % 5], 1, 'neon');
          }
        }
      };
    });

    /* The Breeze Inn's sign: an arrow of bulbs that has somewhere to be, a
       star that turns, and half of VACANCY. */
    Rigs.register('whirligig_inn', function (spec) {
      var p = spec.p;
      return {
        radius: 60,
        draw: function (pen, t) {
          if (unseen(pen, p, 40)) return;
          var k, s, on, f = frame(p, 0);
          for (s = -1; s <= 1; s += 2) for (k = 0; k < 16; k++) {
            on = (k + Math.floor(t * 9)) % 4 < 2; var u = k / 15, x = -13.6 + u * 27.2;
            pen.part(f, 'box', [x, 5.0 + 0.0, s * 0.95], [0.8, 0.8, 0.4], on ? '#fff0b0' : '#b06a2a', { m: 'neon' });
            pen.part(f, 'box', [x, -5.0, s * 0.95], [0.8, 0.8, 0.4], on ? '#b06a2a' : '#fff0b0', { m: 'neon' });
          }
          for (k = 0; k < 7; k++) { on = (k + Math.floor(t * 9)) % 7 < 3; pen.part(f, 'box', [17.0 + k * 1.3 - (k > 4 ? 0 : 0), 6.6 - k * 2.0, 0], [1.4, 1.4, 1.0], on ? '#ff5a7a' : '#5a1a2a', { m: 'neon' }); }
          pen.part(f, 'box', [23.4, -7.0, 0], [4.6, 1.2, 1.0], '#ff5a7a', { m: 'neon', rz: 0 }); pen.part(f, 'box', [25.2, -5.2, 0], [1.2, 4.6, 1.0], '#ff5a7a', { m: 'neon' });
          var S = child(f, [-12.0, 9.4, 0], 0, t * 0.9, 0);
          pen.part(S, 'star', [0, 0, 0], [7.0, 6.7, 0.9], '#ffd84a', { m: 'neon', rz: sin(t * 2) * 0.1 }); pen.part(S, 'star', [0, 0, 0], [4.0, 3.8, 1.3], '#ff5a7a', { m: 'neon' }); pen.part(f, 'box', [-12.0, 5.8, 0], [0.6, 2.4, 0.6], STEELY);
          var buzz = sin(t * 31) > -0.6 && hash(Math.floor(t * 3)) > 0.18;
          for (k = 0; k < 7; k++) if (k !== 3) pen.part(f, 'box', [-5.4 + k * 1.8, -7.6, 0], [1.2, 1.7, 0.5], buzz || k % 2 ? '#4ae0e0' : '#1a4a4a', { m: 'neon' });
          pen.part(f, 'box', [0, -7.6, 0], [14.0, 2.6, 0.3], BLACK);
        }
      };
    });

    /* Merle's: the drum on the pole goes round, and the fellow out front is
       very pleased to see you. */
    Rigs.register('whirligig_gas', function (spec) {
      var p = spec.p, tube = spec.tube_p;
      return {
        radius: 60,
        draw: function (pen, t) {
          if (unseen(pen, p, 40)) return;
          var f = frame(p, t * 0.6), k;
          for (k = 0; k < 4; k++) pen.part(child(f, [0, 0, 0], 0, k * PI / 2, 0), 'box', [0, 0, 4.2], [8.2, 5.4, 0.4], k % 2 ? RED : CREAM, { dec: k % 2 ? 't~GAS~#d8362c~#ffe9a8~1.60' : 't~PIE~#f4e8cc~#b0221a~1.60', m: 'neon' });
          pen.part(f, 'box', [0, 3.0, 0], [8.8, 0.6, 8.8], YELLOW); pen.part(f, 'box', [0, -3.0, 0], [8.8, 0.6, 8.8], YELLOW);
          // the tube man
          var w = force(t, -1), F = child(frame(tube, sin(t * 0.7) * 0.7), [0, 1.0, 0], 0, 0, 0), C = [RED, ORANGE], puff = 0.72 + 0.28 * sin(t * 2.7) * sin(t * 1.9);
          pen.part(frame(tube, 0), 'box', [0, 0.6, 0], [4.0, 1.2, 4.0], BLACK); pen.part(frame(tube, 0), 'cyl', [0, 1.3, 0], [2.6, 0.4, 2.6], STEELY);
          for (k = 0; k < 9; k++) {
            F = child(F, [0, k ? 1.7 * puff : 0.6, 0], sin(t * 3.3 - k * 0.7) * 0.17 * w + 0.05, 0, sin(t * 2.6 - k * 0.62) * 0.2 * w);
            pen.part(F, 'box', [0, 0.8, 0], [2.1, 1.9, 2.1], C[k % 2]);
            if (k === 5) for (var s = -1; s <= 1; s += 2) {
              var A = child(F, [s * 1.0, 0.9, 0], 0, 0, s * (-0.5 + sin(t * 4.1 + s) * 0.8));
              for (var q = 0; q < 4; q++) { pen.part(A, 'box', [s * 0.8, 0, 0], [1.8, 0.9, 0.9], C[q % 2]); A = child(A, [s * 1.6, 0, 0], sin(t * 5 - q) * 0.3, 0, sin(t * 6.1 - q * 1.1 + s) * 0.55); }
              for (q = -1; q <= 1; q++) pen.part(A, 'box', [s * 0.6, q * 0.3, 0], [1.2, 0.2, 0.2], YELLOW);
            }
          }
          for (k = 0; k < 6; k++) pen.part(child(F, [0, 1.8, 0], sin(t * 7 + k) * 0.5, k, 0.6), 'box', [0, 0.9, 0], [0.24, 2.0, 0.24], YELLOW);
        }
      };
    });

    /* The wheels along the top of the arch. */
    Rigs.register('whirligig_arch', function (spec) {
      return {
        radius: 40,
        draw: function (pen, t) {
          if (unseen(pen, spec.p, 20)) return;
          var a = turn(t, 0) * 1.6, g = lit(spec.p, t), k;
          for (k = 0; k < 5; k++) {
            var r = [2.0, 2.6, 3.6, 2.6, 2.0][k], x = spec.p[0] + [-10.4, -6.0, 0, 6.0, 10.4][k], h = [x, spec.p[1] + r, spec.p[2]], q;
            hoop(pen, h, PI, a * 3 / r * (k % 2 ? -1 : 1), r, 12, [RED, YELLOW, TEAL, YELLOW, RED][k], 0.2, 0.42);
            for (q = 0; q < (pen.away(h) < 130 ? 4 : 2); q++) raw(pen, 'box', h[0], h[1], h[2], 0, PI, a * 3 / r * (k % 2 ? -1 : 1) + q * PI / 4, r * 1.9, 0.12, 0.12, '#dfe4ea', g);
            raw(pen, 'box', h[0], h[1], h[2] - 0.3, 0, 0, a, 0.8, 0.8, 0.3, JEWEL[k], 1, 'neon');
          }
        }
      };
    });

    /* The wind pump: the wheel, the vane, the rod up and down, the water
       coming in fits. */
    Rigs.register('whirligig_pump', function (spec) {
      var p = spec.p, foot = spec.foot_p, st = {};
      return {
        radius: 60,
        update: function (dt, t, ctx) { murmur(st, t, ctx, p, 60, 'll_whirligig_creak', 0.6, 5); },
        draw: function (pen, t) {
          if (unseen(pen, p, 50)) return;
          var f = frame(p, WINDWARD + sin(t * 0.13) * 0.4), a = turn(t, 2), g = lit(p, t), h = point(f, [0, 0, 3.0]), k;
          pen.part(f, 'box', [0, 0, 0], [1.6, 1.8, 5.0], STEELY, { m: 'metal' });
          sails(pen, h, head(f), a, { n: 18, r0: 3.0, r1: 9.4, w: 1.9, p: 0.55, c: ['#d8dce2', '#d8dce2', RED], hub: 0, rim: 9.5, rimn: 18, rimc: '#c8ccd0', d: 'whirligig_tile3' }, g);
          hoop(pen, h, head(f), a, 3.0, 9, '#c8ccd0', 0.2, 0.4, 'metal');
          pen.part(f, 'box', [0, 0, -5.6], [0.5, 0.5, 7.0], STEELY, { m: 'metal' }); pen.part(f, 'box', [0, 0.4, -10.4], [0.3, 5.4, 5.6], RED, { dec: 't~PIKE~#d8362c~#ffe9a8~1.04', ry: PI / 2 }); pen.part(f, 'box', [0, 0.4, -10.4], [0.34, 5.6, 5.8], RED);
          var s = sin(a) * 1.2;
          raw(pen, 'box', foot[0], (foot[1] + 9 + p[1]) / 2 + s * 0.5, foot[2], 0, 0, 0, 0.3, p[1] - foot[1] - 10, 0.3, '#c8ccd0', 0.1, 'metal');
          for (k = 0; k < 6; k++) { var u = (t * 1.6 + k / 6) % 1; if (sin(a - u * 1.2) > -0.2) raw(pen, 'box', foot[0] + 5.0 + u * 2.4, foot[1] + 3.8 - u * u * 1.0 + u * 0.2, foot[2] - 5.0 - u * 2.0, 0, 0.7, 0, 0.5, 0.5, 0.7, '#9fd8f0', 0.6); }
          for (k = 0; k < 3; k++) { u = (t * 0.5 + k / 3) % 1; raw(pen, 'cyl', foot[0] + 8.4, foot[1] + 3.2, foot[2] - 7.6, 0, 0, 0, 1 + u * 4.6, 0.05, 1 + u * 4.6, '#dff2fa', 0.5, 0, null, 0.5 * (1 - u)); }
        }
      };
    });

    /* The magnet crane in the valley, still picking things up. */
    Rigs.register('whirligig_crane', function (spec) {
      var p = spec.p, st = {};
      return {
        radius: 60,
        update: function (dt, t, ctx) { murmur(st, t, ctx, p, 60, 'll_whirligig_creak', 0.7, 7); },
        draw: function (pen, t) {
          if (unseen(pen, p, 50)) return;
          var c = (t / 26) % 1, k = c < 0.12 ? 0 : (c < 0.45 ? (c - 0.12) / 0.33 : (c < 0.58 ? 1 : 1 - (c - 0.58) / 0.42)), e = k * k * (3 - 2 * k), yaw = spec.from + (spec.to - spec.from) * e;
          var low = c < 0.12 ? sin(c / 0.12 * PI) : (c > 0.45 && c < 0.58 ? sin((c - 0.45) / 0.13 * PI) : 0), has = c > 0.06 && c < 0.515, f = frame(p, yaw);
          pen.part(f, 'box', [0, 1.6, -1.0], [5.4, 4.0, 6.0], '#f2b01e'); pen.part(f, 'box', [0, 2.4, 2.1], [4.6, 2.0, 0.2], '#9fe0ff', { m: 'neon' });
          pen.part(f, 'box', [0, 2.0, -6.4], [4.6, 3.4, 3.6], STEELY, { m: 'metal' });
          pen.part(f, 'box', [0, 3.4, 13.0], [1.6, 1.6, 26.0], '#f2b01e'); for (var q = 0; q < 6; q++) pen.part(f, 'box', [0, 3.4, 3 + q * 4.2], [1.7, 0.4, 1.7], BLACK);
          var tip = point(f, [0, 2.6, 24.6]), len = 11.5 + low * 12.0, S = child(frame(tip, yaw), [0, 0, 0], sin(t * 1.1) * 0.05 * force(t, 0), 0, sin(t * 0.9 + 1) * 0.07);
          pen.part(S, 'box', [0, -len / 2, 0], [0.24, len, 0.24], BLACK); pen.part(S, 'cyl', [0, -len, 0], [5.0, 1.4, 5.0], RED, { m: 'metal' }); pen.part(S, 'cyl', [0, -len - 0.8, 0], [4.2, 0.4, 4.2], '#ffb02e', { m: has ? 'neon' : '' });
          if (has) { pen.part(S, 'box', [0, -len - 2.6, 0], [6.6, 3.0, 5.0], '#3a6a9a', { m: 'metal' }); pen.part(S, 'torus', [2.6, -len - 1.6, 2.8], [3.0, 1.2, 3.0], BLACK, { rx: 1.2 }); pen.part(S, 'box', [-2.4, -len - 4.6, 0.4], [0.4, 2.2, 0.4], STEELY, { rz: sin(t * 2) * 0.2 }); }
        }
      };
    });

    /* The scarecrow: a wind machine in somebody's second best jacket. */
    Rigs.register('whirligig_scarecrow', function (spec) {
      var p = spec.p, st = {};
      return {
        radius: 40,
        draw: function (pen, t) {
          if (unseen(pen, p, 14)) return;
          var g = lit(p, t), f = frame(p, WINDWARD + sin(t * 0.3) * 0.5), a = turn(t, 1);
          pen.part(f, 'box', [0, 3.0, 0], [0.8, 6.0, 0.8], WOODY);
          var d = doll(pen, child(f, [0, 2.4, 0], 0, 0, 0, 1.25), { c: '#5a6a4a', l: '#6a4a2a', h: '#3a302a', skin: '#e0c070', la: a * 1.3, ra: -a * 1.3, lx: 0.16, rx: 0.16, look: sin(t * 0.5) * 0.9, nod: 0.12, ll: 0.05, rl: -0.05 });
          for (var s in d.arm) { pen.part(d.arm[s], 'box', [0, -4.4, 0], [0.24, 3.0, 2.0], s === 'l' ? YELLOW : ORANGE, { dec: 'whirligig_tile1', dw: 1, m: g > 0.4 ? 'neon' : '' }); }
          pen.part(d.b, 'box', [0.5, 1.4, 0.76], [0.8, 0.8, 0.1], RED); pen.part(d.b, 'box', [-0.6, 0.8, 0.76], [0.7, 0.7, 0.1], YELLOW);
          for (var k = 0; k < 5; k++) pen.part(d.h, 'box', [(k - 2) * 0.4, 0.0, 0.1], [0.2, 0.8, 0.9], '#e8c84a');
        }
      };
    });

    /* The tops of the corn, going over in the wind a band at a time. */
    Rigs.register('whirligig_corn', function (spec) {
      var pts = spec.tops_path || [];
      return {
        radius: spec.radius || 80,
        draw: function (pen, t) {
          if (unseen(pen, spec.p, 75) || pen.away(spec.p) > 330) return;
          var d = dec('whirligig_tassels'), c = rgb('#8aa83a'), thin = pen.away(spec.p) > 170;
          for (var i = 0; i < pts.length; i++) {
            var q = pts[i], w = force(t, (q[0] * 0.35 + q[2]) / 26), b = 0.06 + w * 0.2 + sin(t * 3.1 + i) * 0.03 * w;
            // two printed cut-outs to a stretch, leaning down wind
            for (var k = 0; k < (thin ? 1 : 2); k++) {
              var h = 4.6 + (i * 7 % 5) * 0.24, z = q[2] + (k ? 0.55 : -0.55);
              pen.r.pushRaw('box', q[0] + (k ? 0.7 : 0), q[1] + h * 0.46 * cos(b), z + h * 0.46 * sin(b), b, 0, 0, 8.4, h, 0.08, c, -1, 0, 0, 0.12, d, true);
              pen.count++;
            }
          }
        }
      };
    });

    Rigs.register('whirligig_pads', function (spec) {
      var pts = spec.points || [];
      return {
        radius: 60,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 200) return;
          for (var i = 0; i < pts.length; i++) {
            var q = pts[i], x = q[0] + sin(t * 0.4 + i) * 0.8, z = q[2] + cos(t * 0.33 + i * 2) * 0.8;
            raw(pen, 'box', x, q[1], z, 0, i, 0, 2.7, 0.12, 2.3, i % 2 ? '#3f8a3a' : '#55a044', 0.1);
            if (i % 2) { raw(pen, 'box', x, q[1] + 0.35, z, 0, t * 0.1 + i, 0, 1.0, 0.7, 1.0, '#ffd0e0', 0.3); raw(pen, 'box', x, q[1] + 0.75, z, 0, i, 0, 0.5, 0.4, 0.5, YELLOW, 0.6); }
          }
        }
      };
    });

    /* A string of lamps from post to post, swinging. */
    Rigs.register('whirligig_festoon', function (spec) {
      var P = spec.points || [];
      return {
        radius: spec.radius || 90,
        draw: function (pen, t) {
          if (unseen(pen, spec.points[0], 130) || pen.away(spec.p) > 260) return;
          for (var i = 0; i + 1 < P.length; i++) {
            var a = P[i], b = P[i + 1], last = null, n = pen.away(a) < 80 ? 6 : 3, sag = 1.5 + 0.2 * sin(t * 0.7 + i), sway = sin(t * 1.9 + i) * 0.5 * force(t, 1);
            for (var k = 0; k <= n; k++) {
              var u = k / n, bow = sin(u * PI), q = [a[0] + (b[0] - a[0]) * u + sway * bow * 0.7, a[1] + (b[1] - a[1]) * u - sag * bow, a[2] + (b[2] - a[2]) * u + sway * bow * 0.3];
              if (last) pen.rod(last, q, 0.09, BLACK, null, 'box');
              if (k && k < n) raw(pen, 'box', q[0], q[1] - 0.45, q[2], 0, 0, sway * 0.3, 0.55, 0.7, 0.55, W.spin > 0.05 && (k + i + Math.floor(t * 8)) % 2 ? '#fff6d8' : JEWEL[(k + i) % 5], 1, 'neon');
              last = q;
            }
          }
        }
      };
    });

    /* Smaller things: the swing in the oak, the wash on the line, smoke out
       of the chimneys, and the one that is resting. */
    Rigs.register('whirligig_swing', function (spec) {
      return {
        radius: 16,
        draw: function (pen, t) {
          if (unseen(pen, spec.p, 14) || pen.away(spec.p) > 170) return;
          var f = child(frame(spec.p, 0.3), [0, 0, 0], sin(t * 1.25) * (0.1 + 0.16 * force(t, 1)), 0, 0);
          pen.part(f, 'box', [0, -4.0, 0], [0.14, 8.0, 0.14], CREAM); pen.part(f, 'torus', [0, -8.8, 0], [3.0, 2.2, 3.0], BLACK, { rx: PI / 2 });
        }
      };
    });
    Rigs.register('whirligig_wash', function (spec) {
      var a = spec.p, b = spec.q, C = [WHITE, '#8ac0e0', RED, WHITE, YELLOW, '#5a4a8a', PINK];
      return {
        radius: 24,
        draw: function (pen, t) {
          if (unseen(pen, a, 24) || pen.away(a) > 200) return;
          var last = null, n = 7;
          for (var k = 0; k <= n; k++) {
            var u = k / n, q = [a[0] + (b[0] - a[0]) * u, a[1] - sin(u * PI) * 0.8, a[2] + (b[2] - a[2]) * u];
            if (last) {
              pen.rod(last, q, 0.1, CREAM, null, 'box');
              var w = force(t, 1), H = child(frame([(last[0] + q[0]) / 2, (last[1] + q[1]) / 2, (last[2] + q[2]) / 2], PI / 2), [0, 0, 0], -0.25 - w * 0.42 + sin(t * 4 + k) * 0.14, 0, 0), L1 = [3.6, 2.4, 2.8, 4.0, 2.2, 3.0, 2.6][k - 1];
              pen.part(H, 'box', [0, -L1 / 2, 0], [2.3, L1, 0.1], C[k - 1]); pen.part(child(H, [0, -L1, 0], sin(t * 6 + k) * 0.5 * w - 0.2, 0, 0), 'box', [0, -0.45, 0], [2.2, 0.9, 0.1], C[k - 1]);
            }
            last = q;
          }
        }
      };
    });
    Rigs.register('whirligig_smoke', function (spec) {
      var pts = spec.points || [];
      return {
        radius: 320,
        draw: function (pen, t) {
          if (buried(pen.eye)) return;
          for (var i = 0; i < pts.length; i++) {
            var p = pts[i];
            if (pen.away(p) > 340) continue;
            for (var k = 0; k < 7; k++) {
              var u = (t * 0.17 + k / 7 + i * 0.4) % 1, s = 1.4 + u * 5, w = 0.6 + force(t, 1) * 0.5;
              raw(pen, 'box', p[0] + u * u * 9 * w, p[1] + u * 13, p[2] + u * u * 26 * w, u * 2, u * 3 + k, 0, s, s, s, '#c8bcb4', 0.1, 0, null, 0.42 * (1 - u));
            }
          }
        }
      };
    });
    Rigs.register('whirligig_resting', machine(function () {
      return {
        radius: 16, gear: 1, veer: 0,
        draw: function (pen, f, a, t, g) {
          // now and then it thinks about it
          var u = t % 11, k = u < 2.4 ? sin(u / 2.4 * PI) * 0.7 : 0, q = 0.5 + k * k * 1.1 + (u < 2.4 ? 0 : 0);
          pen.part(f, 'box', [0, 0.5, 0.4], [0.5, 0.5, 2.0], WOODY);
          sails(pen, point(f, [0, 0.5, 1.4]), head(f), q, { n: 3, r0: 0.6, r1: 4.6, w: 1.7, p: 0.3, c: ['#b8a48a', '#9aa89a', '#c09a80'], hubc: '#a08a5a' }, g * 0.6);
          pen.part(child(f, [0, 0.5, -0.6], 0, 0, 0.5), 'box', [0, -1.6, -0.6], [0.24, 2.6, 2.2], '#a8988a');
        }
      };
    }));

    // ================================================================ the band
    /* The band on the headland: a drum, a slide trombone, a fiddle, a double
       bass, and one with a stick who is in charge.  They keep time with the
       wind, so it is a waltz until it is not. */
    Rigs.register('whirligig_band', function (spec) {
      var p = spec.p, st = {};
      return {
        radius: 60,
        update: function (dt, t, ctx) { murmur(st, t, ctx, p, 75, 'll_whirligig_band', 0.8, 3.4); },
        draw: function (pen, t) {
          if (unseen(pen, p, 30)) return;
          var a = turn(t, 1) * 2.1, f = frame(p, 0), g = lit(p, t), k;
          pen.near = pen.away(p) < 110;
          function stand(x, z, yaw, c) { var F = child(f, [x, 0, z], 0, yaw, 0); pen.part(F, 'cyl', [0, 0.5, 0], [4.4, 1.0, 4.4], c); return child(F, [0, 1.0, 0], 0, 0, 0, 1.3); }
          // the drum
          var F = stand(-11.0, 0, 0.35, RED), b = Math.pow(Math.max(0, sin(a)), 3);
          doll(pen, F, { c: BLUE, l: BLACK, h: RED, hat: 'top', la: -1.1 - b * 0.7, ra: -1.8 + Math.pow(Math.max(0, sin(a * 2)), 3) * 0.8, lx: 0.3, rx: 0.3 });
          pen.part(F, 'cyl', [0, 3.4, 2.2], [4.6, 1.9, 4.6], CREAM, { rx: PI / 2 }); pen.part(F, 'cyl', [0, 3.4, 2.2], [4.8, 1.2, 4.8], RED, { rx: PI / 2 }); pen.part(F, 'disc', [0, 3.4, 3.2], [3.0 + b * 0.5, 3.0 + b * 0.5, 0.14], YELLOW, { dec: 'whirligig_tile1', m: g > 0.4 ? 'neon' : '' });
          // the trombone
          F = stand(-5.2, 1.8, 0.16, TEAL); var s = 0.5 + 0.5 * sin(a * 0.5);
          doll(pen, F, { c: YELLOW, l: '#5a4632', h: BLACK, hat: 'brim', la: -1.55, ra: -1.45 - s * 0.1, nod: -0.2, lean: -0.06 });
          pen.part(F, 'box', [-0.7, 6.4, 2.6 + s * 1.7], [0.3, 0.3, 5.6], '#ffd05a', { m: 'metal' }); pen.part(F, 'box', [-0.7, 5.9, 5.4 + s * 1.7], [0.3, 1.2, 0.3], '#ffd05a', { m: 'metal' }); pen.part(F, 'box', [-0.7, 5.4, 2.6 + s * 1.7], [0.3, 0.3, 5.6], '#ffd05a', { m: 'metal' });
          pen.part(F, 'cone', [0.5, 6.4, 3.6], [2.4, 2.2, 2.4], '#ffd05a', { rx: -PI / 2, m: 'metal' });
          // in charge
          F = stand(0.8, 6.2, PI, YELLOW);
          doll(pen, F, { c: '#2a2630', l: BLACK, h: BLACK, hat: 'top', la: -2.0 + sin(a) * 0.6, ra: -2.2 + sin(a + 0.6) * 0.8, lx: 0.3 + 0.3 * sin(a * 0.5), rx: 0.3 + 0.3 * cos(a * 0.5), look: sin(a * 0.25) * 0.5 });
          // the fiddle
          F = stand(6.0, 1.8, -0.16, ORANGE); var bow = sin(a * 1.5);
          doll(pen, F, { c: GREEN, l: '#4a3a2a', h: '#c8a050', la: -1.5, lx: 0.35, ra: -1.35, rx: 0.5 + bow * 0.18, nod: 0.12, sway: bow * 0.05 });
          pen.part(F, 'box', [1.3, 6.4, 1.5], [1.2, 0.5, 2.4], '#a8502a', { ry: 0.4 }); pen.part(F, 'box', [2.1, 6.4, 3.3], [0.3, 0.3, 2.4], BLACK, { ry: 0.4 }); pen.part(F, 'box', [0.6 + bow * 1.2, 6.9, 2.0], [4.4, 0.16, 0.16], CREAM, { ry: -0.3 });
          // the bass
          F = stand(11.8, 0, -0.35, BLUE);
          doll(pen, F, { c: PINK, l: BLUE, h: WHITE, hat: 'bun', la: -1.7, ra: -1.0 + sin(a * 2) * 0.2, lx: 0.2, rx: 0.2, twist: sin(a) * 0.12 });
          var Bs = child(F, [0.4, 0, 1.9], -0.1, sin(a) * 0.2, 0);
          pen.part(Bs, 'box', [0, 2.2, 0], [3.0, 2.6, 1.0], '#8a4a24'); pen.part(Bs, 'box', [0, 4.2, 0], [2.3, 1.8, 0.9], '#8a4a24'); pen.part(Bs, 'box', [0, 6.6, 0.2], [0.5, 4.4, 0.4], BLACK); pen.part(Bs, 'box', [0, 3.0, 0.56], [0.2, 4.0, 0.1], CREAM); pen.part(Bs, 'box', [0, 8.9, 0.2], [0.8, 0.8, 0.8], '#8a4a24');
          // notes, for as long as they last
          for (k = 0; k < 5; k++) { var u = (t * 0.22 + k / 5) % 1; pen.part(frame([p[0] - 8 + k * 4 + sin(t + k) * 1.4, p[1] + 9 + u * 9, p[2] + 1 + u * 5], sin(t + k)), 'box', [0, 0, 0], [0.8, 0.7, 0.2], JEWEL[k], { m: 'neon', a: 1 - u }); pen.part(frame([p[0] - 8 + k * 4 + sin(t + k) * 1.4, p[1] + 9 + u * 9, p[2] + 1 + u * 5], sin(t + k)), 'box', [0.35, 0.9, 0], [0.16, 1.7, 0.16], JEWEL[k], { m: 'neon', a: 1 - u }); }
        }
      };
    });

    // ================================================================= the weather
    function mixc(a, b, k) {
      var x = parseInt(a.slice(1), 16), y = parseInt(b.slice(1), 16), out = 0;
      for (var s = 16; s >= 0; s -= 8) out |= Math.round(((x >> s) & 255) + (((y >> s) & 255) - ((x >> s) & 255)) * k) << s;
      return '#' + ('000000' + out.toString(16)).slice(-6);
    }
    /* What is coming.  A twister a mile off, walking up and down behind the
       county with a good part of it already in the air; the wheel of cloud it
       hangs from, turning over the hill; and the lightning, which the whole
       hill answers. */
    Rigs.register('whirligig_storm', function (spec) {
      var ox = spec.p[0], oz = spec.p[2], st = { told: -1 }, SHADE = [], i;
      W.ox = ox; W.oz = oz;
      for (i = 0; i < 26; i++) SHADE.push(mixc('#a08c88', '#50567a', Math.pow(i / 25, 0.8)));
      var BITS = ['#8a3a30', '#c8b898', '#5a4a3a', '#d8d0c0', '#7a8a4a', '#8a3a30', '#a8a8a4'];
      function foot(t) { var th = PI / 2 + 1.05 * sin(t * 0.0135 + 0.6); return [ox + cos(th) * 455, 27, oz + 70 + sin(th) * 385]; }
      return {
        radius: 5000,
        update: function (dt, t, ctx) {
          light(t, ctx); wind(t);
          var n = Math.floor(t / 8), s = strike(n);
          if (s && t > s.at + 0.5 + s.power && st.told !== n) { st.told = n; if (ctx.sound && ctx.viewer) { var v = ctx.viewer(); if (v && v.eye) ctx.sound('ll_thunder', v.eye, 0.32 * s.power); } }
          if (t > (st.gust || 0) && force(t, 0) > 1.35) { st.gust = t + 13; v = ctx.viewer ? ctx.viewer() : null; if (v && v.eye && ctx.sound) ctx.sound('ll_whirligig_gust', v.eye, v.eye[1] < 0 ? 0.25 : 0.7); }
        },
        draw: function (pen, t) {
          light(t, null); 
          var e = pen.eye;
          if (buried(e)) return;
          var F = foot(t), fl = L.flash, top = 262, k, u, b, r, x, z;
          function lean(u) { return [sin(u * 4.6 + t * 0.55) * 20 * u, cos(u * 3.8 + t * 0.47) * 15 * u]; }
          for (k = 0; k < 26; k++) {
            u = k / 25; r = 7 + 62 * Math.pow(u, 2.3) + (k < 3 ? (3 - k) * 6 : 0) + sin(t * 2.1 - k * 0.8) * (1 + u * 3);
            var q = lean(u), y = F[1] + (top - F[1]) * u, c = SHADE[k];
            b = t * (3.4 - 2.4 * u) + u * 5;
            raw(pen, 'box', F[0] + q[0], y, F[2] + q[1], 0, b, 0, r * 2, 10.4, r * 1.5, c, 0.2 + fl * 0.6);
            raw(pen, 'box', F[0] + q[0], y + 0.6, F[2] + q[1], 0, b + 0.9, 0, r * 1.8, 9.6, r * 1.7, SHADE[Math.min(25, k + 2)], 0.2 + fl * 0.6);
          }
          // what it has picked up so far
          for (k = 0; k < 26; k++) {
            u = hash(k * 3.1); r = 16 + u * 44; b = t * (2.3 - u * 1.1) + k * 2.4; y = F[1] + 4 + hash(k * 5.7) * 74 + sin(t * 1.3 + k) * 6;
            var s = 2.4 + hash(k * 7.3) * 5;
            raw(pen, 'box', F[0] + cos(b) * r, y, F[2] + sin(b) * r, t * 2 + k, b, t * 1.7, s, s * 0.5, s * 1.3, BITS[k % 7], fl * 0.5);
          }
          // the roof of somebody's barn; and a cow, who has seen this film
          b = t * 1.15; pen.part(child(frame([F[0] + cos(b) * 52, F[1] + 62, F[2] + sin(b) * 52], -b), [0, 0, 0], 0.5, 0, t * 0.8), 'box', [0, 0, 0], [22, 2, 15], '#a83a30');
          b = -t * 0.0 + t * 0.92 + 2.4;
          var C = child(frame([F[0] + cos(b) * 60, F[1] + 88 + sin(t * 0.6) * 12, F[2] + sin(b) * 60], -b, 3.0), [0, 0, 0], sin(t * 0.7) * 0.6, 0, t * 0.5), o = { dec: 'whirligig_cow', dw: 1 };
          pen.part(C, 'box', [0, 0, 0], [5.4, 2.8, 2.4], '#f6f0e6', o); pen.part(C, 'box', [3.4, 1.4, 0], [2.0, 1.7, 1.6], '#f6f0e6', o); pen.part(C, 'box', [4.5, 1.1, 0], [0.7, 1.1, 1.7], PINK);
          for (k = 0; k < 4; k++) pen.part(C, 'box', [k < 2 ? 2.0 : -2.0, -2.2, k % 2 ? 0.8 : -0.8], [0.7, 2.2, 0.7], '#f6f0e6');
          // the wheel of cloud
          for (k = 0; k < 40; k++) {
            var ring = k % 4, n = 10; u = Math.floor(k / 4) / n; r = 70 + ring * 74; b = u * TAU + ring * 0.42 + t * (0.05 - ring * 0.008);
            x = F[0] * 0.0 + (F[0] + (ox - F[0]) * ring * 0.16) + cos(b) * r; z = (F[2] + (oz - F[2]) * ring * 0.16) + sin(b) * r;
            var near = clamp(1 - Math.hypot(x - F[0], z - F[2]) / 330, 0, 1), hot = fl * (0.35 + 0.65 * hash(k + Math.floor(t * 9)));
            raw(pen, 'box', x, top + 6 + ring * 15 + hash(k) * 9, z, 0, -b, 0, 74 + ring * 26, 17 + hash(k * 3) * 10, TAU * r / n * 0.86, mixc('#7c7c9a', '#4c5274', near), 0.3 + hot * 0.7);
          }
          // the lightning
          for (k = Math.floor(t / 8) - 1; k <= Math.floor(t / 8); k++) {
            s = strike(k);
            if (!s || t < s.at || t > s.at + 0.42) continue;
            var th = 0.5 + s.a * 2.1, R = 330 + hash(k + 0.5) * 170, gx = ox + cos(th) * R * 1.12, gz = oz + 60 + sin(th) * R, last = [gx + (hash(k) - 0.5) * 90, top + 4, gz + (hash(k + 1) - 0.5) * 60], from = last, A = 1 - (t - s.at) / 0.42;
            for (i = 1; i <= 9; i++) {
              u = i / 9; var to = i === 9 ? [gx, 18, gz] : [from[0] + (gx - from[0]) * u + (hash(k * 9 + i) - 0.5) * 46, from[1] + (18 - from[1]) * u, from[2] + (gz - from[2]) * u + (hash(k * 7 + i) - 0.5) * 30];
              pen.rod(last, to, 2.6, '#f4f6ff', { m: 'neon', a: A > 0.98 ? 1 : A }, 'box'); pen.rod(last, to, 8, '#9ab4ff', { m: 'neon', a: 0.24 * A }, 'box');
              if (i === 3 || i === 5) { var br = [to[0] + (hash(k + i * 3) - 0.5) * 120, to[1] - 62, to[2] + (hash(k + i * 5) - 0.5) * 40]; pen.rod(to, br, 1.4, '#e8ecff', { m: 'neon', a: 0.8 * A }, 'box'); }
              last = to;
            }
          }
          // and the whole sky, for a moment (a ball seen from the inside)
          if (fl > 0.04 && e) raw(pen, 'sph', e[0], e[1], e[2], 0, 0, 0, -1720, 1720, 1720, '#c4d0ff', 1, 'neon', null, 0.26 * fl);
        }
      };
    });

    /* What the wind has in it: leaves, feed bills, a hat.  It goes past
       whoever is looking, and not through anybody's parlour. */
    Rigs.register('whirligig_gale', function (spec) {
      var N = 72, ROOMS = spec.runs || [], TOPS = spec.tops || [], C = ['#d8742a', '#e8a83a', '#b8482a', '#c8b04a', '#a85a2a', '#f0e8d0', '#e8dcc0'];
      function wrap(v, w) { return v - Math.floor(v / w) * w; }
      return {
        radius: 5000,
        draw: function (pen, t) {
          var e = pen.eye;
          if (!e || buried(e)) return;
          var d = turn(t, 0) * 19, gx = 0.25, gz = 0.97, w = force(t, 0);
          for (var i = 0; i < N; i++) {
            var s = 0.75 + hash(i * 3.3) * 0.6, x = e[0] - 52 + wrap(hash(i) * 104 + gx * d * s + sin(t * 0.9 + i) * 3 - e[0] + 52, 104), z = e[2] - 52 + wrap(hash(i * 1.7) * 104 + gz * d * s - e[2] + 52, 104);
            var y = e[1] - 7 + wrap(hash(i * 2.3) * 32 + sin(t * 1.4 * s + i * 2) * 3 + t * 0.6, 32), hid = false;
            for (var k = 0; k < ROOMS.length; k++) { var r = ROOMS[k]; if (x > r[0] && x < r[2] && z > r[1] && z < r[3] && y < TOPS[k]) { hid = true; break; } }
            if (hid) continue;
            var paper = i % 9 === 0, a = t * (3 + hash(i) * 4) * (0.6 + w * 0.4) + i;
            if (i === 7) { raw(pen, 'box', x, y, z, a * 0.4, a * 0.3, 0, 1.9, 0.16, 1.9, '#3a3430', 0); raw(pen, 'box', x, y + 0.35, z, a * 0.4, a * 0.3, 0, 1.0, 0.7, 1.0, '#3a3430', 0); continue; }
            raw(pen, 'box', x, y, z, a, a * 0.7, a * 0.3, paper ? 1.5 : 0.7, 0.05, paper ? 1.1 : 0.55, paper ? '#f6f0e0' : C[i % 7], 0.25);
          }
        }
      };
    });

    /* The interstate: people going somewhere else, and the light that comes
       off them on to the hill. */
    Rigs.register('whirligig_traffic', function (spec) {
      var p = spec.p, PAINT = ['#c8ccd2', '#8a3a30', '#3a5a8a', '#e8d8b0', '#4a6a5a', '#d8742a', '#2a2a30', '#8ab0c0', '#a89a8a'];
      return {
        radius: 5000,
        draw: function (pen, t) {
          light(t, null);
          if (buried(pen.eye)) return;
          for (var i = 0; i < CARS; i++) {
            var c = L.x[i];
            if (!c || pen.away([p[0] + c.x, p[1], p[2] - 320]) > 640 || unseen(pen, [p[0] + c.x, p[1], p[2] - 320], 40)) continue;
            var z = c.way > 0 ? [-303, -316][i % 4 >> 1] : [-332, -345][i % 4 >> 1], f = frame([p[0] + c.x, p[1], p[2] + z], c.way > 0 ? PI / 2 : -PI / 2), y0 = 0;
            if (c.big) {
              pen.part(f, 'box', [0, 7.0, -13], [8.0, 11.0, 34], PAINT[i]); pen.part(f, 'box', [0, 4.8, 9], [7.6, 7.0, 8], PAINT[(i + 3) % 9]); pen.part(f, 'box', [0, 6.6, 13.1], [6.8, 2.8, 0.3], '#2a3440'); pen.part(f, 'box', [0, 1.2, -8], [7.0, 1.6, 40], '#1b1d20');
              for (var k = 0; k < 5; k++) pen.part(f, 'box', [-3.2 + k * 1.6, 12.8, 3.8], [0.5, 0.4, 0.5], '#ffb02e', { m: 'neon' });
            } else {
              pen.part(f, 'box', [0, 2.2, 0], [5.4, 2.6, 12.6], PAINT[i]); pen.part(f, 'box', [0, 4.3, -0.8], [4.8, 1.8, 6.4], '#2a3440'); pen.part(f, 'box', [0, 5.3, -0.8], [4.6, 0.3, 5.6], PAINT[i]);
            }
            var nose = c.big ? 13.2 : 6.4, tail = c.big ? -30.2 : -6.4;
            for (var s = -1; s <= 1; s += 2) {
              pen.part(f, 'box', [s * 1.9, 2.4, nose], [1.2, 1.0, 0.3], '#fff6d8', { m: 'neon' }); pen.part(f, 'box', [s * 1.9, 2.4, tail], [1.2, 0.8, 0.3], '#ff3b2e', { m: 'neon' });
              pen.part(f, 'box', [s * 2.2, 2.2, nose + 30], [4.4, 2.6, 60], '#fff2c0', { m: 'neon', a: 0.08 });
            }
          }
        }
      };
    });

    /* The reflectors that do not move: a glint off each as the light goes by. */
    Rigs.register('whirligig_glints', function (spec) {
      var pts = spec.points || [], cols = spec.cols || [];
      return {
        radius: 5000,
        draw: function (pen, t) {
          var e = pen.eye;
          if (buried(e)) return;
          for (var i = 0; i < pts.length; i++) {
            var q = pts[i], d = pen.away(q);
            if (d > 300 || d < 12) continue;
            var g = lit(q, t) * (0.7 + 0.3 * sin(t * 7 + i * 2.1));
            if (g > 0.5) sparkle(pen, q[0], q[1], q[2], 1.6 + g * 2.6, JEWEL[cols[i] || 0], g - 0.25);
          }
        }
      };
    });

    /* Starlings, a few hundred feet of them, going to bed; the hill does not
       always let them. */
    Rigs.register('whirligig_starlings', function (spec) {
      var p = spec.p, N = 54, st = { up: -99 };
      return {
        radius: 5000,
        event: function (kind) { if (kind === 'lure' || kind === 'blast' || kind === 'roar') st.up = Rigs.clock(); },
        draw: function (pen, t) {
          if (buried(pen.eye)) return;
          var u = t - st.up, out = 1 + (u < 9 && u > 0 ? 1.5 * Math.exp(-u * 0.45) * Math.min(1, u * 3) : 0) + L.flash * 0.25, s = t * 0.16;
          var C = [p[0] + sin(s * 1.3) * 92, p[1] + sin(s * 2.1) * 17, p[2] + cos(s) * 78], far = pen.away(C) > 170;
          for (var i = 0; i < N; i++) {
            var a = i * 2.39996 + t * 0.55, r = (6 + 25 * Math.sqrt(i / N)) * out * (0.75 + 0.35 * sin(t * 0.43 + i * 0.11)), w = i * 0.19 + t * 0.7;
            var x = C[0] + cos(a) * r * (1.2 + 0.7 * sin(t * 0.31)), y = C[1] + sin(w) * r * 0.42, z = C[2] + sin(a) * r * (1.1 - 0.5 * sin(t * 0.27));
            var yaw = -a - PI * 0.0, f = sin(t * 13 + i * 1.9) * 0.75;
            for (var k = -1; k <= 1; k += 2) raw(pen, 'box', x + cos(yaw) * k * 0.7, y + Math.abs(f) * 0.25, z - sin(yaw) * k * 0.7, 0, yaw, k * f, 1.5, 0.12, 0.75, '#1e1c24', 0);
            if (!far) raw(pen, 'box', x, y, z, 0, yaw, 0, 0.45, 0.42, 1.5, '#2a2832', 0);
          }
        }
      };
    });
  }

  // ================================================================ the clothes
  /* What the infected had on: farmhands, people who had come to look at the
     art, the man with the tow truck, a biker, the county's inspector, a lady
     from the church and somebody who had been following the storm. */
  if (global.Zombies && Zombies.wardrobe && Zombies.dress) {
    var D = Zombies.dress, CLASSIC = D.CLASSIC;
    var shirt = D.shirt, pants = D.pants, hat = D.hat, hair = D.hair;
    Zombies.wardrobe('whirligig', [
      CLASSIC,
      // a farmhand: dungarees over a red check shirt, a straw hat
      { shirt: shirt('#b8382e', '#b8382e', { weave: 'flannel' }), pants: pants('#3f63a8', { weave: 'denim', cuff: '#5a4a38' }),
        hat: hat([{ t: 'cyl', p: [0, 0.02, 0], s: [2.7, 0.14, 2.6], c: '#e0c070' }, { t: 'cyl', p: [0, 0.4, 0], s: [1.5, 0.7, 1.45], c: '#e8ca7c' }, { t: 'cyl', p: [0, 0.16, 0], s: [1.56, 0.2, 1.5], c: '#b8382e' },
          { t: 'box', p: [0, -2.25, 0.56], s: [1.3, 1.1, 0.1], c: '#3f63a8' }, { t: 'box', p: [0.52, -1.55, 0.56], s: [0.24, 0.7, 0.1], c: '#3f63a8' }, { t: 'box', p: [-0.52, -1.55, 0.56], s: [0.24, 0.7, 0.1], c: '#3f63a8' },
          { t: 'box', p: [0.42, -1.86, 0.64], s: [0.16, 0.16, 0.06], c: '#e8c83a', m: 'metal' }, { t: 'box', p: [-0.42, -1.86, 0.64], s: [0.16, 0.16, 0.06], c: '#e8c83a', m: 'metal' }]) },
      // come to look at the art: a black roll-neck, a beret, round red glasses
      { shirt: shirt('#1e1e24', '#1e1e24', { weave: 'knit' }), pants: pants('#c8b088', { length: 0.8 }),
        hat: hat([{ t: 'cyl', p: [0.12, 0.12, -0.05], s: [1.9, 0.34, 1.8], c: '#8a2a5a' }, { t: 'box', p: [0.12, 0.34, -0.05], s: [0.16, 0.2, 0.16], c: '#8a2a5a' },
          { t: 'cyl', p: [0.33, -0.56, 0.74], s: [0.56, 0.08, 0.56], c: '#e8402e', r: [1.571, 0, 0] }, { t: 'cyl', p: [-0.33, -0.56, 0.74], s: [0.56, 0.08, 0.56], c: '#e8402e', r: [1.571, 0, 0] },
          { t: 'box', p: [0.0, -2.2, 0.62], s: [0.5, 0.7, 0.1], c: '#f4e8cc' }, { t: 'box', p: [0.0, -2.2, 0.68], s: [0.3, 0.3, 0.06], c: '#2f9a9e' }]) },
      // the tow truck: greasy blue overalls, a cap, MERLE on the pocket
      { shirt: shirt('#4a6a8a', '#4a6a8a', { sleeves: 0.5, weave: 'canvas' }), pants: pants('#4a6a8a', { cuff: '#1e1e22', weave: 'canvas' }),
        hat: hat([{ t: 'cyl', p: [0, 0.06, 0], s: [1.62, 0.6, 1.56], c: '#e8742a' }, { t: 'box', p: [0, -0.12, 1.0], s: [1.4, 0.12, 0.8], c: '#26242a' }, { t: 'box', p: [0, 0.1, 0.8], s: [0.7, 0.36, 0.06], c: '#f4e8cc' },
          { t: 'box', p: [0.46, -1.72, 0.58], s: [0.62, 0.26, 0.06], c: '#f4e8cc' }, { t: 'box', p: [-0.3, -2.3, 0.57], s: [0.8, 0.5, 0.05], c: '#2a2a2e' }]) },
      // a biker: leathers, a red bandanna, a reflector off the back of it
      { shirt: shirt('#1c1a1e', '#d8d0c8', { sleeves: 0.3, weave: 'leather' }), pants: pants('#24262e', { cuff: '#16161a', weave: 'leather' }),
        hat: hat([{ t: 'box', p: [0, -0.06, 0], s: [1.6, 0.36, 1.54], c: '#c8302a' }, { t: 'box', p: [0.3, -0.12, -0.84], s: [0.3, 0.6, 0.12], c: '#c8302a', r: [0.4, 0, 0.3] },
          { t: 'box', p: [0, -1.02, 0.72], s: [1.0, 0.62, 0.3], c: '#6a4a2e' }, { t: 'box', p: [0, -1.44, 0.72], s: [0.6, 0.4, 0.26], c: '#6a4a2e' },
          { t: 'cyl', p: [0.42, -1.9, 0.58], s: [0.44, 0.1, 0.44], c: '#ff3b2e', r: [1.571, 0, 0], m: 'neon' }]) },
      // from the county, about the permits: a tweed jacket, a tie, a clipboard
      { shirt: shirt('#8a7a5a', '#8a7a5a', { weave: 'sp_tweed' }), pants: pants('#4a4438'),
        hat: hat([{ t: 'box', p: [0, -1.66, 0.58], s: [0.5, 0.3, 0.06], c: '#f2ece0' }, { t: 'box', p: [0, -2.1, 0.6], s: [0.24, 1.0, 0.06], c: '#2f6a4a' },
          { t: 'box', p: [0.5, -2.36, 0.72], s: [0.9, 1.1, 0.1], c: '#8a5f38', r: [0.2, 0, 0.1] }, { t: 'box', p: [0.5, -2.36, 0.79], s: [0.74, 0.86, 0.05], c: '#f8f4ea', r: [0.2, 0, 0.1] },
          { t: 'box', p: [0.34, -0.56, 0.74], s: [0.5, 0.3, 0.05], c: '#16181c' }, { t: 'box', p: [-0.34, -0.56, 0.74], s: [0.5, 0.3, 0.05], c: '#16181c' }]),
        hair: hair([{ t: 'box', p: [0.56, 0.1, -0.1], s: [0.06, 0.5, 0.9], c: '#6a6258' }, { t: 'box', p: [-0.56, 0.1, -0.1], s: [0.06, 0.5, 0.9], c: '#6a6258' }]) },
      // from the church, with the pies: a lilac frock, a hat with fruit on it
      { shirt: shirt('#b89ad8', '#b89ad8', { sleeves: 0.6, decal: 'flowers' }), pants: pants('#a888cc', { length: 0.9 }),
        hat: hat([{ t: 'cyl', p: [0, 0.04, 0], s: [2.3, 0.12, 2.2], c: '#f4ecf8' }, { t: 'cyl', p: [0, 0.32, 0], s: [1.4, 0.5, 1.34], c: '#f4ecf8' }, { t: 'box', p: [0.6, 0.34, 0.5], s: [0.44, 0.4, 0.44], c: '#d8362c' },
          { t: 'box', p: [0.2, 0.36, 0.78], s: [0.36, 0.34, 0.36], c: '#f2b632' }, { t: 'box', p: [0.86, 0.3, 0.12], s: [0.34, 0.32, 0.34], c: '#7ab03a' }, { t: 'box', p: [0, -1.62, 0.56], s: [0.8, 0.18, 0.08], c: '#f6f2e8' }]) },
      // after the storm: a yellow slicker, goggles pushed up, a lens on a strap
      { shirt: shirt('#f2c02e', '#f2c02e', { stripe: '#d8dce2' }), pants: pants('#5a6a5a', { cuff: '#2a2a2e' }),
        hat: hat([{ t: 'box', p: [0, 0.0, 0.0], s: [1.62, 0.24, 1.56], c: '#26242a' }, { t: 'cyl', p: [0.36, 0.06, 0.82], s: [0.62, 0.2, 0.62], c: '#7ad8ff', r: [1.571, 0, 0], m: 'glass' },
          { t: 'cyl', p: [-0.36, 0.06, 0.82], s: [0.62, 0.2, 0.62], c: '#7ad8ff', r: [1.571, 0, 0], m: 'glass' }, { t: 'box', p: [0, -2.3, 0.74], s: [0.9, 0.6, 0.4], c: '#1e1e22' },
          { t: 'cyl', p: [0, -2.3, 1.06], s: [0.46, 0.4, 0.46], c: '#3a3a42', r: [1.571, 0, 0] }, { t: 'box', p: [0.4, -1.7, 0.6], s: [0.1, 0.9, 0.05], c: '#1e1e22', r: [0, 0, 0.5] }]) }
    ]);
  }

  // ==== arrival and picture ====
  /* (short stand-ins until the real ones are made) */
  var Intro = global.AreaIntro;
  if (Intro) {
    Intro.register('whirligig', {
      tagline: 'A storm is getting up, and the hill has started to dance.',
      accent: '#ffb02e',
      cues: [[0.4, 'll_whirligig_gust', 0.8], [1.6, 'll_whirligig_chimes', 0.8], [2.8, 'll_whirligig_louella', 0.6]],
      setup: function (r) {
        var d = { eyes: [] };
        for (var i = 0; i < 150; i++) {
          var u = r(), x = 800 + (r() - 0.5) * 1300 * (1 - u * 0.8);
          d.eyes.push({ x: x, y: 760 - u * 430, c: ['#ff3b2e', '#ffb02e', '#f4f8ff', '#2ee07e'][i % 4], p: r() * 6, s: 4 + r() * 6 });
        }
        return d;
      },
      draw: function (ctx, t, d) {
        var g = ctx.createLinearGradient(0, 0, 0, 900);
        g.addColorStop(0, '#232a40'); g.addColorStop(0.7, '#8a5a4a'); g.addColorStop(1, '#e08a4c');
        ctx.fillStyle = g; ctx.fillRect(0, 0, 1600, 900);
        ctx.fillStyle = '#15171f';
        for (var k = 0; k < 7; k++) ctx.fillRect(800 - 700 + k * 86, 780 - k * 62, 1400 - k * 172, 200);
        var beam = (t * 420) % 2000 - 200;
        d.eyes.forEach(function (e) {
          var lit = Math.exp(-Math.pow((e.x - beam) / 130, 2));
          ctx.globalAlpha = 0.12 + 0.88 * lit; ctx.fillStyle = e.c;
          ctx.save(); ctx.translate(e.x, e.y); ctx.rotate(t * 2 + e.p);
          ctx.fillRect(-e.s * 2.4, -e.s / 2, e.s * 4.8, e.s); ctx.fillRect(-e.s / 2, -e.s * 2.4, e.s, e.s * 4.8); ctx.restore();
        });
        ctx.globalAlpha = 1;
      }
    });
  }
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    Thumbs.registerWorld('ll_whirligig', {
      camera: [[0, 16, 64], [0, 22, -20], 56],
      sky: { top: '#39425f', horizon: '#e08a4c', sun: [-0.72, 0.36, -0.42], clouds: 0.9, tint: '#8d93ab' },
      build: function (parts, k) {
        for (var i = 0; i < 6; i++) k.box([0, i * 5, -40 - i * 4], [150 - i * 22, 10, 80 - i * 9], i % 2 ? '#7da53c' : '#8cb048', { st: 1 });
        k.box([0, 48, -62], [2, 44, 2], '#f4e8cc');
        for (i = 0; i < 12; i++) k.box([Math.cos(i * 0.5236) * 12, 66 + Math.sin(i * 0.5236) * 12, -59], [18, 4, 0.6], ['#d8362c', '#f4e8cc', '#2f9a9e'][i % 3], { r: [0, 0, i * 0.5236] });
        k.survivor(-6, 26, Math.PI, 0, 0);
        k.survivor(6, 28, Math.PI + 0.2, 1, 0);
        k.horde(0, 0, -40, 40, 2, 0.1, 'whirligig', 9);
      }
    });
  }
})(window);
