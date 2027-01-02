/* Hotel Edelweiss (app/game/maps/events/whodunit/edelweiss.py): what is
   painted on it, what moves in it, the avalanche's client half, its sounds,
   its arrival and its picture.

   Rigs (all edel_*): the biggest cuckoo clock in the Alps up the west tower,
   the carillon's dancers over the front door, the clock that is counting down
   to 1928, bulbs along the eaves, flags, the weathercock; Barry the St
   Bernard asleep by the fire, a model of the hotel whose lamps go out where
   the snow is, cuckoo clocks in the gallery, the tree's candles; waltzing
   couples, the lustre, champagne; the bear that is never where you left it;
   icing for a cake, a dumbwaiter, diners, a parrot, koi, butterflies; a model
   railway, puppets, what goes past under the door of thirteen, the carillon's
   works, an owl; the furnace, the bell-board, bathers, the lion's spout, a
   mangle; curlers, skaters, the sleigh, the funicular's two cars, a ski
   jumper, the falls, somebody large asleep in the ice, a porter with a
   shovel, the chapel's bell, ibex, fireworks -- and the slide itself. */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2;
  var CREAM = '#fff8ea', RED = '#b3243c', PINE = '#1f6b4a', GOLD = '#f0b840', WOOD = '#8a5230', DARK = '#5a3220',
      HONEY = '#d89c58', SNOW = '#fff3ee', COOL = '#dfe0f6', ICE = '#a6e2ff', INK = '#2a1e2a', BLUE = '#2f6ea8';
  var FIR = ['#1e6246', '#27744f', '#17523c'];

  // ============================================================ painters
  var T = global.Textures;
  if (T && T.registerPainter) {
    var paint = T.registerPainter;
    var fill = function (c, col, x, y, w, h) { c.fillStyle = col; c.fillRect(x, y, w, h); };
    var disc = function (c, col, x, y, r) { c.fillStyle = col; c.beginPath(); c.arc(x, y, r, 0, TAU); c.fill(); };
    var ring = function (c, col, x, y, r, w) { c.strokeStyle = col; c.lineWidth = w; c.beginPath(); c.arc(x, y, r, 0, TAU); c.stroke(); };
    var shape = function (c, col, pts) {
      c.fillStyle = col; c.beginPath();
      for (var i = 0; i < pts.length; i++) { if (i) c.lineTo(pts[i][0], pts[i][1]); else c.moveTo(pts[i][0], pts[i][1]); }
      c.closePath(); c.fill();
    };
    var say = function (c, text, x, y, font, col, align) {
      c.font = font; c.fillStyle = col; c.textAlign = align || 'center'; c.textBaseline = 'middle'; c.fillText(text, x, y);
    };
    /* The flower: eight woolly petals, long and short, a cluster of gold. */
    var edelweiss = function (c, x, y, r, petal, heart, edge) {
      for (var i = 0; i < 8; i++) {
        var a = i * TAU / 8 + 0.2, l = r * (i % 2 ? 0.78 : 1);
        c.save(); c.translate(x, y); c.rotate(a);
        c.beginPath(); c.ellipse(l * 0.56, 0, l * 0.46, r * 0.2, 0, 0, TAU);
        c.fillStyle = petal || '#fffdf4'; c.fill();
        if (edge) { c.strokeStyle = edge; c.lineWidth = Math.max(1, r * 0.06); c.stroke(); }
        c.restore();
      }
      for (i = 0; i < 6; i++) disc(c, heart || GOLD, x + Math.cos(i * TAU / 6) * r * 0.17, y + Math.sin(i * TAU / 6) * r * 0.17, r * 0.12);
      disc(c, heart || GOLD, x, y, r * 0.12);
    };
    var heart = function (c, col, x, y, s) {
      c.fillStyle = col; c.beginPath(); c.moveTo(x, y + s);
      c.bezierCurveTo(x - s * 1.7, y - s * 0.1, x - s * 0.8, y - s * 1.2, x, y - s * 0.4);
      c.bezierCurveTo(x + s * 0.8, y - s * 1.2, x + s * 1.7, y - s * 0.1, x, y + s); c.fill();
    };
    var leafy = function (c, col, x0, y0, x1, y1, n, s) {
      // a stem with leaves in pairs
      c.strokeStyle = col; c.lineWidth = 2; c.beginPath(); c.moveTo(x0, y0);
      c.quadraticCurveTo((x0 + x1) / 2 + (y1 - y0) * 0.18, (y0 + y1) / 2 - (x1 - x0) * 0.18, x1, y1); c.stroke();
      for (var i = 1; i <= n; i++) {
        var k = i / (n + 0.6), a = Math.atan2(y1 - y0, x1 - x0);
        for (var d = -1; d <= 1; d += 2) {
          c.save(); c.translate(x0 + (x1 - x0) * k + (y1 - y0) * 0.36 * k * (1 - k), y0 + (y1 - y0) * k - (x1 - x0) * 0.36 * k * (1 - k)); c.rotate(a + d * 0.9);
          c.fillStyle = col; c.beginPath(); c.ellipse(s * 0.8, 0, s, s * 0.36, 0, 0, TAU); c.fill(); c.restore();
        }
      }
    };
    var peak = function (c, sky, near, night) {
      var g = c.createLinearGradient(0, 0, 0, 100);
      g.addColorStop(0, sky[0]); g.addColorStop(1, sky[1]);
      c.fillStyle = g; c.fillRect(0, 0, 128, 128);
      shape(c, '#8a7fa6', [[0, 92], [26, 54], [44, 74], [70, 16], [94, 62], [108, 48], [128, 78], [128, 128], [0, 128]]);
      shape(c, '#ffe6dc', [[70, 16], [56, 44], [62, 40], [66, 52], [72, 42], [78, 54], [84, 46]]);
      shape(c, '#e8e4f8', [[26, 54], [18, 66], [26, 63], [32, 68], [36, 65]]);
      shape(c, near, [[0, 104], [40, 88], [84, 98], [128, 84], [128, 128], [0, 128]]);
      if (night) for (var i = 0; i < 14; i++) fill(c, '#fff', (i * 37) % 128, (i * 23) % 46, 2, 2);
    };

    // ---- carpentry
    paint('edel_rail', function (c) {
      for (var i = 0; i < 4; i++) {
        var x = i * 32;
        fill(c, i % 2 ? 'rgba(90,50,30,0.18)' : 'rgba(255,220,170,0.16)', x, 0, 32, 128);
        fill(c, 'rgba(60,30,18,0.75)', x, 0, 2.4, 128);
        // the sawn-out waist between two boards, and the hole in each
        c.fillStyle = 'rgba(52,26,18,0.86)';
        c.beginPath(); c.moveTo(x, 40); c.quadraticCurveTo(x + 8, 52, x, 64); c.quadraticCurveTo(x + 8, 76, x, 90); c.fill();
        c.beginPath(); c.moveTo(x + 32, 40); c.quadraticCurveTo(x + 24, 52, x + 32, 64); c.quadraticCurveTo(x + 24, 76, x + 32, 90); c.fill();
        if (i % 2) heart(c, 'rgba(52,26,18,0.86)', x + 16, 62, 8);
        else { edelweiss(c, x + 16, 64, 11, 'rgba(52,26,18,0.8)', 'rgba(52,26,18,0.8)'); }
      }
      fill(c, 'rgba(60,30,18,0.55)', 0, 12, 128, 4); fill(c, 'rgba(60,30,18,0.55)', 0, 112, 128, 4);
    });
    paint('edel_rail_gilt', function (c) {
      c.strokeStyle = '#d8a040'; c.lineWidth = 4;
      c.strokeRect(6, 8, 116, 112);
      c.lineWidth = 3;
      for (var i = 0; i < 3; i++) {
        var x = 26 + i * 38;
        c.beginPath(); c.moveTo(x - 14, 14); c.lineTo(x + 14, 114); c.moveTo(x + 14, 14); c.lineTo(x - 14, 114); c.stroke();
        edelweiss(c, x, 64, 13, '#fff8e8', '#d8a040', '#d8a040');
      }
    });
    var shutter = function (body, line, slat) {
      return function (c) {
        fill(c, body, 0, 0, 128, 128);
        c.strokeStyle = line; c.lineWidth = 7; c.strokeRect(6, 4, 116, 120);
        fill(c, line, 0, 42, 128, 6);
        for (var i = 0; i < 9; i++) { fill(c, slat, 14, 54 + i * 8, 100, 4.6); fill(c, 'rgba(0,0,0,0.22)', 14, 58.6 + i * 8, 100, 2); }
        heart(c, RED, 64, 24, 11);
      };
    };
    paint('edel_shutter', shutter('#1f6b4a', '#2f8a62', '#2f8a62'));
    paint('edel_shutter_white', shutter('#f4ead8', '#ffffff', '#fffaf0'));
    paint('edel_chairback', function (c) {
      c.strokeStyle = 'rgba(60,30,18,0.55)'; c.lineWidth = 5; c.strokeRect(8, 8, 112, 112);
      heart(c, 'rgba(52,26,18,0.9)', 64, 58, 24);
      edelweiss(c, 26, 26, 11, CREAM, GOLD); edelweiss(c, 102, 26, 11, CREAM, GOLD);
    });
    paint('edel_scroll', function (c) {
      // painted over a window: two scrolls and a flower between
      for (var s = -1; s <= 1; s += 2) {
        c.save(); c.translate(64, 0); c.scale(s, 1);
        c.strokeStyle = BLUE; c.lineWidth = 7; c.beginPath(); c.moveTo(8, 108); c.bezierCurveTo(34, 20, 60, 30, 56, 70); c.bezierCurveTo(54, 96, 36, 84, 44, 66); c.stroke();
        c.strokeStyle = RED; c.lineWidth = 4; c.beginPath(); c.moveTo(12, 116); c.bezierCurveTo(40, 60, 62, 96, 60, 116); c.stroke();
        c.fillStyle = '#3a8a4a'; c.beginPath(); c.ellipse(24, 40, 5, 16, 0.6, 0, TAU); c.fill();
        c.restore();
      }
      edelweiss(c, 64, 62, 30, '#ffffff', GOLD, '#b8a890');
    });
    paint('edel_bough', function (c) {
      // farmhouse painting: a jug of gentians, carnations and an edelweiss
      leafy(c, '#2f7a4a', 64, 92, 64, 18, 4, 9); leafy(c, '#2f7a4a', 62, 92, 24, 40, 3, 8); leafy(c, '#2f7a4a', 66, 92, 104, 40, 3, 8);
      shape(c, BLUE, [[46, 88], [82, 88], [78, 118], [50, 118]]); fill(c, GOLD, 44, 86, 40, 5); heart(c, CREAM, 64, 102, 7);
      disc(c, RED, 24, 38, 12); disc(c, '#ff8a7a', 24, 38, 6); disc(c, RED, 104, 38, 12); disc(c, '#ff8a7a', 104, 38, 6);
      disc(c, '#3a5ac8', 40, 62, 8); disc(c, '#fff', 40, 62, 3); disc(c, '#3a5ac8', 88, 62, 8); disc(c, '#fff', 88, 62, 3);
      edelweiss(c, 64, 22, 18, '#fffdf4', GOLD, '#c8bca0');
    });

    // ---- floors
    paint('edel_parquet', function (c) {
      fill(c, '#c88a4c', 0, 0, 128, 128);
      var tones = ['#d89c58', '#b87a40', '#cc9050', '#a86c38'];
      for (var i = 0; i < 4; i++) for (var j = 0; j < 4; j++) {
        c.save(); c.translate(i * 32 + 16, j * 32 + 16); c.rotate((i + j) % 2 ? Math.PI / 2 : 0);
        for (var k = 0; k < 4; k++) { fill(c, tones[(i * 3 + j * 5 + k) % 4], -16, -16 + k * 8, 32, 7.2); }
        c.restore();
      }
      shape(c, DARK, [[64, 48], [80, 64], [64, 80], [48, 64]]); shape(c, GOLD, [[64, 54], [74, 64], [64, 74], [54, 64]]);
      c.strokeStyle = 'rgba(60,30,16,0.5)'; c.lineWidth = 2; c.strokeRect(0, 0, 128, 128);
    });
    paint('edel_ballfloor', function (c) {
      fill(c, '#dba964', 0, 0, 128, 128);
      for (var i = 0; i < 16; i++) {
        var a = i * TAU / 16;
        shape(c, i % 2 ? '#a86434' : '#f0c888', [[64, 64], [64 + Math.cos(a) * 90, 64 + Math.sin(a) * 90], [64 + Math.cos(a + TAU / 16) * 90, 64 + Math.sin(a + TAU / 16) * 90]]);
      }
      fill(c, '#8a4c28', 0, 0, 128, 7); fill(c, '#8a4c28', 0, 121, 128, 7); fill(c, '#8a4c28', 0, 0, 7, 128); fill(c, '#8a4c28', 121, 0, 7, 128);
      disc(c, '#8a4c28', 64, 64, 30); disc(c, '#f0c888', 64, 64, 27); edelweiss(c, 64, 64, 25, '#fff4dc', '#c87a3a', '#8a4c28');
    });
    var carpet = function (body, dark, trim) {
      return function (c) {
        fill(c, body, 0, 0, 128, 128);
        c.strokeStyle = dark; c.lineWidth = 5; c.beginPath(); c.moveTo(64, 0); c.lineTo(128, 64); c.lineTo(64, 128); c.lineTo(0, 64); c.closePath(); c.stroke();
        c.strokeStyle = trim; c.lineWidth = 2; c.beginPath(); c.moveTo(64, 9); c.lineTo(119, 64); c.lineTo(64, 119); c.lineTo(9, 64); c.closePath(); c.stroke();
        edelweiss(c, 64, 64, 24, CREAM, GOLD, dark);
        [[0, 0], [128, 0], [0, 128], [128, 128]].forEach(function (p) { edelweiss(c, p[0], p[1], 16, trim, CREAM, dark); });
      };
    };
    paint('edel_carpet', carpet('#a82038', '#74122a', GOLD));
    paint('edel_carpet_green', carpet('#1f6b4a', '#124634', GOLD));
    paint('edel_flags', function (c) {
      fill(c, '#8a7c90', 0, 0, 128, 128);
      [[0, 0, 62, 44], [66, 0, 62, 60], [0, 48, 40, 80], [44, 48, 18, 38], [44, 90, 44, 38], [66, 64, 62, 22], [92, 90, 36, 38]].forEach(function (r, i) {
        fill(c, ['#b0a2b4', '#a698ac', '#bcaebe', '#9c8ea4'][i % 4], r[0] + 1.5, r[1] + 1.5, r[2] - 3, r[3] - 3);
      });
    });
    paint('edel_majolica', function (c) {
      for (var i = 0; i < 2; i++) for (var j = 0; j < 2; j++) {
        var x = i * 64, y = j * 64;
        fill(c, (i + j) % 2 ? '#e8f8f4' : '#bfeae6', x, y, 64, 64);
        ring(c, '#2a9aa8', x + 32, y + 32, 22, 3); edelweiss(c, x + 32, y + 32, 15, '#ffffff', GOLD, '#2a9aa8');
        [[0, 0], [64, 0], [0, 64], [64, 64]].forEach(function (p) { disc(c, '#2a9aa8', x + p[0], y + p[1], 8); });
        c.strokeStyle = '#8accd0'; c.lineWidth = 2; c.strokeRect(x, y, 64, 64);
      }
    });
    paint('edel_kitchen', function (c) {
      for (var i = 0; i < 4; i++) for (var j = 0; j < 4; j++) {
        fill(c, (i + j) % 2 ? '#2f6f92' : '#f8f2e4', i * 32, j * 32, 32, 32);
        if ((i + j) % 2) edelweiss(c, i * 32 + 16, j * 32 + 16, 9, '#8cc4dc', '#f8f2e4'); else disc(c, '#e8dcc4', i * 32 + 16, j * 32 + 16, 3);
      }
      c.strokeStyle = 'rgba(60,50,60,0.35)'; c.lineWidth = 1.4; for (i = 0; i <= 4; i++) { c.beginPath(); c.moveTo(i * 32, 0); c.lineTo(i * 32, 128); c.moveTo(0, i * 32); c.lineTo(128, i * 32); c.stroke(); }
    });
    paint('edel_mosaic', function (c) {
      for (var i = 0; i < 16; i++) for (var j = 0; j < 16; j++) {
        var d = Math.hypot(i - 7.5, j - 7.5), a = Math.atan2(j - 7.5, i - 7.5);
        var petal = d < 6.4 * (0.72 + 0.28 * Math.cos(a * 8)) && d > 1.6;
        fill(c, d < 1.9 ? GOLD : (petal ? '#ffffff' : (d < 7.6 ? ((i + j) % 2 ? '#1f8a98' : '#2aa4b0') : ((i + j) % 2 ? '#7adcd8' : '#9ce8e2'))), i * 8 + 0.5, j * 8 + 0.5, 7, 7);
      }
    });
    paint('edel_stove', function (c) {
      fill(c, '#2a9a78', 0, 0, 128, 128);
      for (var i = 0; i < 3; i++) for (var j = 0; j < 4; j++) {
        var x = i * 42.7, y = j * 32;
        c.strokeStyle = '#1a7458'; c.lineWidth = 3; c.strokeRect(x + 1.5, y + 1.5, 39.7, 29);
        ring(c, '#5ac8a4', x + 21, y + 16, 9, 2.4); edelweiss(c, x + 21, y + 16, 7, '#b8f0dc', GOLD);
        fill(c, 'rgba(255,255,255,0.35)', x + 5, y + 5, 12, 2.4);
      }
    });
    paint('edel_skates', function (c) {
      c.strokeStyle = 'rgba(120,180,220,0.55)'; c.lineWidth = 1.6;
      for (var i = 0; i < 7; i++) {
        c.beginPath(); c.arc(20 + (i * 47) % 100, 24 + (i * 31) % 90, 18 + (i * 13) % 30, i, i + 3.6); c.stroke();
        c.beginPath(); c.arc(24 + (i * 47) % 100, 26 + (i * 31) % 90, 18 + (i * 13) % 30, i, i + 3.4); c.stroke();
      }
    });
    paint('edel_road', function (c) {
      fill(c, '#4ab86a', 0, 0, 128, 128);
      c.strokeStyle = '#5a5668'; c.lineWidth = 16; c.beginPath(); c.arc(64, 64, 40, 0, TAU); c.moveTo(64, 0); c.lineTo(64, 24); c.moveTo(64, 104); c.lineTo(64, 128); c.stroke();
      c.strokeStyle = '#fff'; c.lineWidth = 2; c.setLineDash([7, 6]); c.beginPath(); c.arc(64, 64, 40, 0, TAU); c.stroke(); c.setLineDash([]);
      disc(c, '#3a8ac8', 64, 64, 16); fill(c, RED, 10, 12, 14, 12); shape(c, DARK, [[8, 12], [17, 4], [26, 12]]); fill(c, GOLD, 106, 104, 14, 12); shape(c, DARK, [[104, 104], [113, 96], [122, 104]]);
    });

    // ---- signs and papers
    paint('edel_poster_ball', function (c) {
      fill(c, '#1e2a5a', 0, 0, 128, 128); fill(c, GOLD, 6, 6, 116, 3); fill(c, GOLD, 6, 119, 116, 3);
      for (var i = 0; i < 16; i++) fill(c, '#ffe9b0', (i * 41) % 124, 10 + (i * 29) % 60, 2, 2);
      say(c, 'SILVESTER', 64, 24, 'bold 19px Georgia', '#ffe9b0'); say(c, 'BALL', 64, 46, 'bold 27px Georgia', '#fff');
      // two of them, turning
      shape(c, '#e83a5a', [[72, 66], [88, 102], [60, 102]]); disc(c, '#f0dcc0', 71, 62, 5); fill(c, '#111', 53, 64, 11, 38); disc(c, '#f0dcc0', 58, 59, 5);
      say(c, '31 DEC 1927 - 9 PM', 64, 112, 'bold 10px Georgia', '#ffe9b0');
    });
    paint('edel_poster_closed', function (c) {
      fill(c, '#fff4d8', 0, 0, 128, 128); fill(c, RED, 0, 0, 128, 34);
      say(c, 'THE PASS IS', 64, 11, 'bold 12px Georgia', '#fff'); say(c, 'CLOSED', 64, 25, 'bold 15px Georgia', '#fff');
      shape(c, '#8a7fa6', [[14, 84], [50, 42], [68, 62], [86, 46], [114, 84]]); shape(c, '#fff', [[50, 42], [40, 54], [48, 52], [54, 58], [58, 51]]);
      say(c, 'Nobody in.', 64, 96, 'italic 12px Georgia', INK); say(c, 'Nobody out.', 64, 108, 'italic 12px Georgia', INK); say(c, 'Breakfast at eight.', 64, 120, 'italic 10px Georgia', INK);
    });
    paint('edel_poster_funi', function (c) {
      peak(c, ['#3a6ad8', '#ffd0a0'], '#fff', false);
      c.strokeStyle = '#3a2a2a'; c.lineWidth = 3; c.beginPath(); c.moveTo(0, 116); c.lineTo(128, 34); c.stroke();
      c.save(); c.translate(58, 72); c.rotate(-0.57); fill(c, RED, -16, -12, 32, 14); fill(c, '#ffe9a0', -12, -9, 6, 6); fill(c, '#ffe9a0', -3, -9, 6, 6); fill(c, '#ffe9a0', 6, -9, 6, 6); c.restore();
      fill(c, '#fff4d8', 0, 104, 128, 24); say(c, '13 MINUTES', 64, 111, 'bold 11px Georgia', RED); say(c, 'to the glacier', 64, 121, 'italic 10px Georgia', INK);
    });
    paint('edel_echo', function (c) {
      fill(c, '#164c38', 0, 0, 128, 128); c.strokeStyle = '#ffe9b0'; c.lineWidth = 3; c.strokeRect(5, 5, 118, 118);
      say(c, 'ECHO POINT', 64, 26, 'bold 19px Georgia', '#ffe9b0'); fill(c, '#ffe9b0', 24, 40, 80, 2);
      say(c, 'Please do NOT yodel.', 64, 58, 'bold 12px Georgia', '#fff'); say(c, 'The mountain is trying', 64, 80, 'italic 11.5px Georgia', '#fff'); say(c, 'to sleep.', 64, 95, 'italic 11.5px Georgia', '#fff');
      say(c, '- The Management', 64, 113, '9px Georgia', '#ffe9b0');
    });
    paint('edel_board', function (c) {
      fill(c, '#164c38', 0, 0, 128, 128);
      [['VALLEY', '1928'], ['GLACIER', '1928'], ['ANYWHERE', '1928']].forEach(function (r, i) {
        fill(c, '#0e2e24', 5, 8 + i * 27, 118, 22); say(c, r[0], 10, 20 + i * 27, 'bold 14px monospace', '#ffe9b0', 'left'); say(c, r[1], 118, 20 + i * 27, 'bold 14px monospace', '#ff9a5a', 'right');
      });
      say(c, 'LINE CLOSED - SNOW', 64, 106, 'bold 11px Georgia', '#fff');
    });
    paint('edel_menu', function (c) {
      fill(c, '#2a3a34', 0, 0, 128, 128); c.strokeStyle = 'rgba(255,255,255,0.12)'; c.lineWidth = 5;
      for (var i = 0; i < 4; i++) { c.beginPath(); c.moveTo(10, 30 + i * 26); c.lineTo(118, 22 + i * 28); c.stroke(); }
      say(c, 'Tonight', 64, 17, 'italic bold 18px Georgia', '#ffe9b0');
      ['Soup (yesterday\'s)', 'Trout, blue', 'Boar, cross', 'Cheese, all of it', 'Cake at midnight', 'if anyone is left'].forEach(function (s, k) { say(c, s, 64, 38 + k * 15.5, 'italic 12px Georgia', k === 5 ? '#ff9a8a' : '#fff'); });
    });
    paint('edel_wine', function (c) {
      fill(c, '#7e162c', 0, 0, 128, 128); c.strokeStyle = GOLD; c.lineWidth = 4; c.strokeRect(5, 5, 118, 118);
      say(c, 'GL\u00dcHWEIN', 64, 36, 'bold 22px Georgia', '#ffe9b0'); say(c, 'hot - red - strong', 64, 64, 'italic 12px Georgia', '#fff');
      say(c, 'third mug at your', 64, 88, 'italic 11px Georgia', '#ffc8b0'); say(c, 'own risk', 64, 103, 'italic 11px Georgia', '#ffc8b0');
    });
    paint('edel_score', function (c) {
      fill(c, '#1a3a2e', 0, 0, 128, 128); say(c, 'CURLING', 64, 22, 'bold 20px Georgia', '#ffe9b0');
      say(c, 'GUESTS', 10, 58, 'bold 17px Georgia', '#fff', 'left'); say(c, '3', 112, 58, 'bold 22px Georgia', '#fff', 'right');
      say(c, 'STAFF', 10, 90, 'bold 17px Georgia', '#fff', 'left'); say(c, '41', 116, 90, 'bold 22px Georgia', '#ff9a5a', 'right');
      say(c, 'protest dismissed', 64, 116, 'italic 10px Georgia', '#a8c8b8');
    });
    paint('edel_label', function (c) {
      fill(c, '#f6ead0', 0, 0, 128, 128); shape(c, RED, [[8, 64], [64, 10], [120, 64], [64, 118]]); shape(c, '#fff4d8', [[20, 64], [64, 21], [108, 64], [64, 107]]);
      edelweiss(c, 64, 48, 14, '#ffffff', GOLD, '#8a7a60'); say(c, 'HOTEL', 64, 70, 'bold 11px Georgia', INK); say(c, 'EDELWEISS', 64, 83, 'bold 11px Georgia', INK);
    });
    paint('edel_keys', function (c) {
      fill(c, '#6a3c24', 0, 0, 128, 128);
      for (var i = 0; i < 16; i++) {
        var x = 4 + (i % 4) * 31, y = 4 + Math.floor(i / 4) * 31, n = i + 1;
        fill(c, '#2e1810', x, y, 28, 28); say(c, String(n), x + 14, y + 7, 'bold 9px Georgia', '#ffe9b0');
        if (n === 13) { say(c, '?', x + 14, y + 19, 'bold 14px Georgia', '#ff5a4a'); continue; }
        ring(c, GOLD, x + 11, y + 15, 3, 1.8); fill(c, GOLD, x + 13, y + 14, 9, 2); fill(c, GOLD, x + 19, y + 15, 2, 4);
        if (n % 5 === 2) fill(c, '#fff8ea', x + 4, y + 21, 18, 5);
      }
    });
    paint('edel_register', function (c) {
      fill(c, '#f6ecd6', 0, 0, 128, 128); fill(c, 'rgba(120,80,60,0.35)', 63, 0, 2, 128);
      ['A. Libi', 'R. Herring', 'Mme Vanisht', 'C. Lew', 'N. O. Body', 'I. Witness', 'Miss Direct', 'The Butler'].forEach(function (s, i) {
        say(c, s, i % 2 ? 70 : 6, 16 + Math.floor(i / 2) * 26, 'italic 11px Georgia', '#2a3a7a', 'left'); fill(c, 'rgba(80,60,50,0.3)', i % 2 ? 68 : 4, 24 + Math.floor(i / 2) * 26, 56, 1);
      });
      say(c, 'Room 13: ______', 6, 119, 'italic bold 10px Georgia', RED, 'left');
    });
    paint('edel_page', function (c) {
      fill(c, '#fffdf4', 0, 0, 128, 128); say(c, 'CHAPTER 13', 64, 24, 'bold 14px monospace', INK);
      ['The butler could', 'not have done it,', 'because the butler', 'was'].forEach(function (s, i) { say(c, s, 10, 50 + i * 18, '11px monospace', INK, 'left'); });
    });
    paint('edel_plot', function (c) {
      fill(c, '#c89a60', 0, 0, 128, 128);
      [['WHO?', 8, 8], ['WHERE?', 48, 14], ['WITH WHAT', 86, 6], ['SNOW!', 10, 54], ['the bear??', 50, 60], ['room 13', 88, 50], ['no', 20, 94], ['NO', 58, 98], ['...yes', 92, 92]].forEach(function (k, i) {
        c.save(); c.translate(k[1] + 17, k[2] + 13); c.rotate((i % 3 - 1) * 0.09); fill(c, i % 4 === 3 ? '#ffe08a' : '#fffaf0', -18, -13, 36, 26); say(c, k[0], 0, 0, 'bold 7.4px monospace', INK); disc(c, RED, 0, -11, 2.4); c.restore();
      });
    });
    paint('edel_threads', function (c) {
      fill(c, '#b88a58', 0, 0, 128, 128);
      var pts = [[20, 24], [62, 16], [106, 28], [28, 66], [70, 62], [108, 74], [24, 106], [66, 108], [104, 112]];
      c.strokeStyle = '#d8202a'; c.lineWidth = 1.8;
      [[0, 4], [1, 4], [2, 4], [3, 4], [5, 4], [6, 4], [7, 4], [8, 4], [0, 3], [2, 5], [6, 7]].forEach(function (e) { c.beginPath(); c.moveTo(pts[e[0]][0], pts[e[0]][1]); c.lineTo(pts[e[1]][0], pts[e[1]][1]); c.stroke(); });
      pts.forEach(function (p, i) {
        fill(c, '#f4ead4', p[0] - 11, p[1] - 12, 22, 24); fill(c, i === 4 ? '#2a1e2a' : '#8a7a6a', p[0] - 8, p[1] - 9, 16, 14);
        if (i === 4) say(c, '?', p[0], p[1] - 2, 'bold 14px Georgia', '#fff'); else { disc(c, '#e8d8b8', p[0], p[1] - 4, 3.6); fill(c, '#e8d8b8', p[0] - 5, p[1] + 1, 10, 4); }
        disc(c, '#d8202a', p[0], p[1] - 11, 2.2);
      });
    });
    paint('edel_slides', function (c) {
      fill(c, '#e8dcc0', 0, 0, 128, 128); c.strokeStyle = '#b8a888'; c.lineWidth = 1.4;
      for (var i = 0; i < 7; i++) { c.beginPath(); c.ellipse(64, 16, 12 + i * 12, 8 + i * 9, 0, 0.1, Math.PI - 0.1); c.stroke(); }
      fill(c, '#8a5230', 46, 84, 36, 14); shape(c, RED, [[44, 84], [64, 74], [84, 84]]);
      c.strokeStyle = '#d8202a'; c.lineWidth = 6; [[-1, 30], [1, 98]].forEach(function (a) { c.beginPath(); c.moveTo(64 + a[0] * 6, 24); c.quadraticCurveTo(64 + a[0] * 40, 60, a[1], 108); c.stroke(); shape(c, '#d8202a', [[a[1] - 9, 104], [a[1] + 9, 104], [a[1], 120]]); });
      say(c, 'KEEP OUT OF THE LANES', 64, 122, 'bold 8.5px Georgia', INK);
    });
    paint('edel_sign_danger', function (c) {
      fill(c, '#fff4d8', 0, 0, 128, 128); say(c, 'AVALANCHE DANGER', 64, 14, 'bold 11px Georgia', INK);
      for (var i = 0; i < 5; i++) { c.fillStyle = ['#4ab86a', '#b8d84a', '#f2c830', '#f28a30', '#d8202a'][i]; c.beginPath(); c.moveTo(64, 104); c.arc(64, 104, 72, Math.PI + i * Math.PI / 5, Math.PI + (i + 1) * Math.PI / 5); c.fill(); say(c, String(i + 1), 64 + Math.cos(Math.PI + (i + 0.5) * Math.PI / 5) * 56, 104 + Math.sin(Math.PI + (i + 0.5) * Math.PI / 5) * 56, 'bold 15px Georgia', '#fff'); }
      c.strokeStyle = INK; c.lineWidth = 6; c.beginPath(); c.moveTo(64, 104); c.lineTo(122, 90); c.stroke(); disc(c, INK, 64, 104, 8); say(c, 'yes', 64, 121, 'italic bold 11px Georgia', RED);
    });
    paint('edel_barometer', function (c) {
      fill(c, '#7a4628', 0, 0, 128, 128); disc(c, GOLD, 64, 64, 56); disc(c, '#fff8e8', 64, 64, 48);
      ['FAIR', 'CHANGE', 'SNOW', 'MORE', 'OH NO'].forEach(function (s, i) { var a = Math.PI + i * Math.PI / 4; say(c, s, 64 + Math.cos(a) * 34, 66 + Math.sin(a) * 34, 'bold 8px Georgia', INK); });
      c.strokeStyle = RED; c.lineWidth = 4; c.beginPath(); c.moveTo(64, 66); c.lineTo(104, 74); c.stroke(); disc(c, INK, 64, 66, 5); say(c, 'given up 1911', 64, 92, 'italic 9px Georgia', INK);
    });
    paint('edel_bells', function (c) {
      fill(c, '#5a3220', 0, 0, 128, 128);
      for (var i = 0; i < 10; i++) { var x = 14 + (i % 5) * 25, y = i < 5 ? 10 : 70; fill(c, CREAM, x - 9, y, 18, 13); say(c, String(i + 7), x, y + 7, 'bold 10px Georgia', i === 6 ? RED : INK); }
    });
    paint('edel_gauge', function (c) {
      for (var i = 0; i < 3; i++) { var x = 22 + i * 42; disc(c, '#5a3a20', x, 64, 20); disc(c, '#fff8e8', x, 64, 16); c.strokeStyle = RED; c.lineWidth = 4; c.beginPath(); c.moveTo(x, 64); c.lineTo(x + Math.cos(i * 1.3 - 2.4) * 13, 64 + Math.sin(i * 1.3 - 2.4) * 13); c.stroke(); }
    });
    paint('edel_tun', function (c) {
      fill(c, '#9a6034', 0, 0, 128, 128); for (var i = 0; i < 7; i++) fill(c, i % 2 ? '#8a5230' : '#a86c3c', i * 18.3, 0, 17.4, 128);
      ring(c, '#5a3220', 64, 64, 56, 8); edelweiss(c, 64, 52, 26, '#f0d8a8', GOLD, '#5a3220'); say(c, 'ANNO 1871', 64, 98, 'bold 14px Georgia', '#ffe9b0');
    });
    paint('edel_bottles', function (c) {
      fill(c, '#4a2a1c', 0, 0, 128, 128);
      for (var j = 0; j < 4; j++) { fill(c, '#a86c3c', 0, j * 32, 128, 4); for (var i = 0; i < 6; i++) { if (i === 3 && j === 1) continue; var x = 11 + i * 21.2, y = j * 32 + 18; disc(c, ['#1f5a3a', '#5a1626', '#2f6a2a', '#7a5a20'][(i * 3 + j) % 4], x, y, 9); disc(c, ['#e8c060', '#c8283a', '#e8e0c8'][(i + j) % 3], x, y, 4.4); fill(c, 'rgba(255,255,255,0.4)', x - 5, y - 6, 4, 2); } }
    });

    // ---- pictures
    paint('edel_horn', function (c) { peak(c, ['#4a78e0', '#ffc0a0'], '#2f7a4a', false); });
    paint('edel_lake', function (c) { peak(c, ['#2a3a8a', '#f0a0a8'], '#4a8ac8', true); shape(c, '#6a5a9a', [[0, 104], [40, 96], [84, 101], [128, 95], [128, 112], [0, 112]]); fill(c, '#ffe9a0', 66, 104, 8, 20); });
    paint('edel_easel', function (c) {
      peak(c, ['#6a90f0', '#ffd0b0'], '#fff', false);
      fill(c, INK, 98, 88, 5, 12); disc(c, INK, 100.5, 86, 3); fill(c, '#d8202a', 103, 93, 4, 1.6);
    });
    paint('edel_stag', function (c) {
      fill(c, '#2f5a48', 0, 0, 128, 128); for (var i = 0; i < 5; i++) shape(c, i % 2 ? '#1e4434' : '#264e3e', [[i * 28 - 10, 100], [i * 28 + 8, 20 + (i % 3) * 12], [i * 28 + 26, 100]]);
      fill(c, '#8ab06a', 0, 98, 128, 30); shape(c, '#7a4a2a', [[36, 72], [84, 70], [92, 46], [102, 48], [98, 78], [88, 86], [40, 88]]);
      [42, 52, 78, 86].forEach(function (x) { fill(c, '#6a3c20', x, 84, 5, 24); }); shape(c, '#8a5a34', [[92, 48], [96, 36], [112, 42], [104, 52]]);
      c.strokeStyle = '#e8d8b0'; c.lineWidth = 3; [[96, 36, 84, 12], [90, 24, 78, 22], [100, 36, 108, 10], [104, 24, 116, 20]].forEach(function (l) { c.beginPath(); c.moveTo(l[0], l[1]); c.lineTo(l[2], l[3]); c.stroke(); });
    });
    paint('edel_rope', function (c) {
      // the first party up, and the rope they were all on (count them)
      peak(c, ['#8aa8d8', '#e8dcd0'], '#f4f0f8', false); c.strokeStyle = '#c89a50'; c.lineWidth = 2; c.beginPath(); c.moveTo(14, 104); c.quadraticCurveTo(64, 122, 116, 100); c.stroke();
      for (var i = 0; i < 5; i++) { var x = 16 + i * 24; if (i === 3) continue; fill(c, '#4a3a4a', x - 4, 88, 8, 16); disc(c, '#e8d8b8', x, 84, 4); fill(c, '#3a2a2a', x - 5, 79, 10, 3); }
    });
    var portrait = function (back, coat, hat, thing) {
      return function (c) {
        var g = c.createRadialGradient(64, 54, 8, 64, 64, 84); g.addColorStop(0, back); g.addColorStop(1, '#2a1a1e'); c.fillStyle = g; c.fillRect(0, 0, 128, 128);
        shape(c, coat, [[18, 128], [34, 88], [54, 78], [74, 78], [94, 88], [110, 128]]); shape(c, CREAM, [[56, 80], [72, 80], [64, 104]]); fill(c, '#e8d8b8', 56, 66, 16, 14);
        c.fillStyle = '#e8d8b8'; c.beginPath(); c.ellipse(64, 50, 17, 21, 0, 0, TAU); c.fill(); thing(c); hat(c);
      };
    };
    var tash = function (w) { return function (c) { c.fillStyle = '#e8e4e0'; c.beginPath(); c.moveTo(64, 56); c.bezierCurveTo(64 - w * 0.5, 50, 64 - w, 58, 64 - w * 1.2, 48); c.bezierCurveTo(64 - w, 70, 64 - w * 0.4, 66, 64, 62); c.bezierCurveTo(64 + w * 0.4, 66, 64 + w, 70, 64 + w * 1.2, 48); c.bezierCurveTo(64 + w, 58, 64 + w * 0.5, 50, 64, 56); c.fill(); }; };
    paint('edel_founder', portrait('#9a6a4a', '#1f4a3a', function (c) { fill(c, '#1f4a3a', 40, 26, 48, 7); shape(c, '#1f4a3a', [[46, 28], [50, 8], [70, 4], [84, 28]]); shape(c, CREAM, [[80, 24], [96, 2], [90, 26]]); }, tash(26)));
    paint('edel_portrait_1', portrait('#8a5a7a', '#5a2a6a', function (c) { c.fillStyle = '#3a1a4a'; c.beginPath(); c.ellipse(64, 32, 40, 9, 0, 0, TAU); c.fill(); fill(c, '#3a1a4a', 46, 14, 36, 18); disc(c, RED, 84, 26, 8); disc(c, GOLD, 74, 28, 6); }, function (c) { for (var i = 0; i < 6; i++) disc(c, '#fffdf4', 50 + i * 5.6, 78 + Math.sin(i * 0.62) * 8, 3); }));
    paint('edel_portrait_2', portrait('#4a6a8a', '#22222e', function (c) { fill(c, '#1a1a22', 44, 0, 40, 28); fill(c, '#1a1a22', 34, 27, 60, 5); }, function (c) { ring(c, GOLD, 72, 48, 8, 2); fill(c, GOLD, 79, 52, 1.6, 26); tash(12)(c); }));
    // Barry the First, in uniform
    paint('edel_portrait_3', portrait('#7a5a3a', RED, function (c) { fill(c, GOLD, 44, 92, 40, 3); }, function (c) {
      fill(c, '#a86434', 42, 26, 44, 34); fill(c, '#fff8ea', 57, 26, 14, 44); fill(c, '#5a3220', 34, 30, 12, 28); fill(c, '#5a3220', 82, 30, 12, 28); fill(c, '#fff8ea', 48, 52, 32, 20); fill(c, '#1a1218', 57, 52, 14, 9); fill(c, '#1a1218', 49, 40, 5, 5); fill(c, '#1a1218', 74, 40, 5, 5); fill(c, '#e87a8a', 60, 68, 8, 9);
    }));
    paint('edel_banner', function (c) {
      fill(c, '#a82038', 0, 0, 128, 128); fill(c, GOLD, 0, 0, 128, 6); fill(c, GOLD, 0, 116, 128, 12); shape(c, CREAM, [[24, 26], [104, 26], [104, 66], [64, 106], [24, 66]]); shape(c, BLUE, [[30, 32], [98, 32], [98, 64], [64, 98], [30, 64]]);
      edelweiss(c, 64, 56, 24, '#fff', GOLD);
    });
    paint('edel_sundial', function (c) {
      fill(c, '#f6e4c4', 0, 0, 128, 128); for (var i = 0; i < 16; i++) { var a = i * TAU / 16; shape(c, i % 2 ? '#e8902e' : GOLD, [[64 + Math.cos(a - 0.13) * 34, 64 + Math.sin(a - 0.13) * 34], [64 + Math.cos(a) * (i % 2 ? 50 : 60), 64 + Math.sin(a) * (i % 2 ? 50 : 60)], [64 + Math.cos(a + 0.13) * 34, 64 + Math.sin(a + 0.13) * 34]]); }
      disc(c, GOLD, 64, 64, 34); disc(c, '#ffd878', 64, 64, 28); disc(c, INK, 54, 58, 3); disc(c, INK, 74, 58, 3); c.strokeStyle = INK; c.lineWidth = 3; c.beginPath(); c.arc(64, 66, 13, 0.3, Math.PI - 0.3); c.stroke();
    });
    paint('edel_ceiling', function (c) {
      fill(c, '#fff2d8', 0, 0, 128, 128); disc(c, '#9cc4ec', 64, 64, 62); ring(c, GOLD, 64, 64, 61, 4); ring(c, GOLD, 64, 64, 26, 3);
      for (var i = 0; i < 12; i++) { var a = i * TAU / 12, x = 64 + Math.cos(a) * 43, y = 64 + Math.sin(a) * 43; if (i % 3 === 0) edelweiss(c, x, y, 12, '#fff', GOLD, '#c8b890'); else disc(c, i % 3 === 1 ? '#3a5ac8' : '#e83a5a', x, y, 6); c.fillStyle = '#3a8a4a'; c.beginPath(); c.ellipse(64 + Math.cos(a + 0.26) * 43, 64 + Math.sin(a + 0.26) * 43, 7, 3, a + 1.8, 0, TAU); c.fill(); }
      for (i = 0; i < 16; i++) shape(c, i % 2 ? '#ffe08a' : '#ffc850', [[64, 64], [64 + Math.cos(i * TAU / 16) * 24, 64 + Math.sin(i * TAU / 16) * 24], [64 + Math.cos((i + 1) * TAU / 16) * 24, 64 + Math.sin((i + 1) * TAU / 16) * 24]]);
    });
    paint('edel_night', function (c) {
      var g = c.createLinearGradient(0, 0, 0, 128); g.addColorStop(0, '#141e54'); g.addColorStop(1, '#3a4a94'); c.fillStyle = g; c.fillRect(0, 0, 128, 128);
      for (var i = 0; i < 26; i++) { var s = 1 + i % 3; fill(c, i % 4 ? '#fff' : '#ffe08a', (i * 53) % 126, (i * 31) % 96, s, s); }
      disc(c, '#ffe9b0', 98, 26, 12); disc(c, '#1c2860', 93, 23, 10); shape(c, '#e8e4f8', [[0, 128], [0, 108], [30, 90], [52, 110], [80, 84], [112, 108], [128, 98], [128, 128]]);
    });
    paint('edel_dial', function (c) {
      fill(c, '#5a3220', 0, 0, 128, 128); disc(c, GOLD, 64, 64, 64); disc(c, '#fff8ea', 64, 64, 57);
      ['XII', 'I', 'II', 'III', 'IIII', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI'].forEach(function (s, i) { var a = i * TAU / 12 - Math.PI / 2; c.save(); c.translate(64 + Math.cos(a) * 45, 64 + Math.sin(a) * 45); c.rotate(a + Math.PI / 2); say(c, s, 0, 0, 'bold 14px Georgia', '#3a1e18'); c.restore(); });
      ring(c, RED, 64, 64, 30, 2.4); for (var i = 0; i < 6; i++) edelweiss(c, 64 + Math.cos(i * TAU / 6) * 20, 64 + Math.sin(i * TAU / 6) * 20, 8, '#fff', GOLD, '#8ab0a0');
    });
    paint('edel_quilt', function (c) {
      var cols = [RED, '#fff4e0', PINE, '#ffe08a', BLUE, '#fff4e0'];
      for (var i = 0; i < 4; i++) for (var j = 0; j < 4; j++) { fill(c, cols[(i * 2 + j * 3) % 6], i * 32, j * 32, 32, 32); heart(c, cols[(i * 2 + j * 3 + 3) % 6], i * 32 + 16, j * 32 + 15, 7); }
      c.strokeStyle = 'rgba(255,255,255,0.6)'; c.lineWidth = 1.4; c.setLineDash([4, 3]); for (i = 0; i < 5; i++) { c.beginPath(); c.moveTo(i * 32, 0); c.lineTo(i * 32, 128); c.moveTo(0, i * 32); c.lineTo(128, i * 32); c.stroke(); } c.setLineDash([]);
    });
    paint('edel_dapple', function (c) { for (var i = 0; i < 16; i++) disc(c, 'rgba(90,110,150,0.4)', (i * 47) % 128, (i * 29) % 128, 5 + (i % 3) * 3); });
    paint('edel_glass', function (c) {
      fill(c, '#2a2a38', 0, 0, 128, 128);
      for (var i = 0; i < 12; i++) { var a = i * TAU / 12; shape(c, ['#4a8ae8', '#8ac8ff', '#6a5ae0'][i % 3], [[64 + Math.cos(a + 0.05) * 36, 64 + Math.sin(a + 0.05) * 36], [64 + Math.cos(a + 0.05) * 88, 64 + Math.sin(a + 0.05) * 88], [64 + Math.cos(a + 0.47) * 88, 64 + Math.sin(a + 0.47) * 88], [64 + Math.cos(a + 0.47) * 36, 64 + Math.sin(a + 0.47) * 36]]); }
      disc(c, '#1f6b4a', 64, 64, 34); edelweiss(c, 64, 64, 32, '#fffdf0', '#ffb030', '#2a2a38');
    });
  }

  // ================================================================ rigs
  /* What the slide is doing, for the scenery: when the crack was heard, when
     it struck, when it was over (seconds on the rigs' clock); how far along
     the case is.  The twist's client half keeps it. */
  var AV = { warn: -1e9, warns: 7, on: -1e9, off: -1e9, midnight: -1e9, left: null };
  /* How hard the ground is shaking, 0 to 1. */
  function shaking(t) {
    var a = t - AV.warn, b = t - AV.on;
    if (b >= 0 && b < 9) return b < 3.2 ? 1 : Math.max(0, 1 - (b - 3.2) / 5.8);
    if (a >= 0 && a < AV.warns + 1) return 0.12 + 0.5 * Math.min(1, a / AV.warns);
    return 0;
  }

  var Rigs = global.Rigs, W = global.WdRig;
  if (Rigs && W) {
    var frame = Rigs.frame, child = Rigs.child, hash = Rigs.hash, point = Rigs.point;
    var person = W.person, pose = W.pose, flame = W.flame, along = W.along, dist = W.dist, mix = W.mix, grip = W.grip, HATS = W.HATS, WEAR = W.WEAR;
    W.shade2 = W.shade2 || function (c) { return global.Mannequin && global.Mannequin.shade ? global.Mannequin.shade(c, 0.14) : c; };
    var clamp = W.clamp, smooth = W.smooth, lerp = W.lerp;
    var near = function (ctx, p, r) { var v = ctx.viewer ? ctx.viewer() : null; return !!(v && v.eye && dist(v.eye, p) < r); };
    var players = function (ctx) { return ctx.players ? ctx.players() : []; };
    var nearest = function (ctx, p, r) {
      var best = null, bd = r;
      players(ctx).forEach(function (q) { var d = dist(q.pos, p); if (d < bd) { bd = d; best = q; } });
      return best;
    };
    /* Play a sound at most every ``gap`` seconds, for whoever is in earshot. */
    var caller = function (name, gap, reach, vol) {
      var last = -1e9;
      return function (ctx, p, t) {
        if (!ctx.sound || t - last < gap || !near(ctx, p, reach)) return false;
        last = t; ctx.sound(name, p, vol); return true;
      };
    };
    /* A skirt in three flounces, and the bodice over it: a ball gown. */
    var skirt = function (c, w, h) {
      return function (pen, fr) {
        for (var i = 0; i < 3; i++) pen.part(fr.pelvis, 'cyl', [0, 0.1 - h * (i + 0.5) / 3, 0], [w * (0.66 + i * 0.17), h / 3 + 0.04, w * (0.54 + i * 0.17)], i === 1 ? W.shade2(c) : c);
      };
    };
    var bodice = function (c, sash) {
      return function (pen, fr, B) {
        B.torso.forEach(function (s, i) { if (i < 2) pen.part(fr.trunk, 'box', [0, s.y, 0], [s.size[0] + 0.1, s.size[1] + 0.02, s.size[2] + 0.1], c); });
        pen.part(fr.trunk, 'box', [0, B.torso[1].y - B.torso[1].size[1] / 2 + 0.1, 0], [B.torso[1].size[0] + 0.2, 0.3, B.torso[1].size[2] + 0.2], sash || GOLD);
      };
    };
    var tailcoat = function (c) {
      return function (pen, fr, B) {
        bodice(c, c)(pen, fr, B);
        var z = B.torso[0].size[2] / 2 + 0.07;
        pen.part(fr.trunk, 'box', [0, B.torso[0].y - 0.2, z], [0.62, B.torso[0].size[1] + 0.3, 0.06], '#fffdf6');
        for (var s = -1; s <= 1; s += 2) pen.part(fr.pelvis, 'box', [s * 0.36, -0.9, -B.torso[1].size[2] / 2 - 0.06], [0.56, 2.0, 0.12], c);
      };
    };
    var shawl = function (c) { return function (pen, fr, B) { pen.part(fr.trunk, 'rbox', [0, B.neck.y - 0.34, 0], [2.3, 0.5, 1.5], c); }; };

    // ---------------------------------------------------- the front of the house
    /* The biggest cuckoo clock in the Alps: the real time on its dial, a
       pendulum down the tower, pine cones that climb and drop; every half
       minute the doors fly open and the bird comes out to say so (and, when
       the mountain moves, says it a great deal faster). */
    Rigs.register('edel_cuckoo', function (spec, ctx) {
      var call = caller('wd_edelweiss_cuckoo', 1.1, 120, 0.8), R = spec.r || 4.5;
      return {
        radius: 60,
        draw: function (pen, t) {
          var f = frame(spec.p, 0, 1), now = new Date(t * 1000), m = now.getMinutes() + now.getSeconds() / 60, h = (now.getHours() % 12) + m / 60;
          var hh = child(f, [0, 0, 0.5], 0, 0, -h / 12 * TAU), mm = child(f, [0, 0, 0.62], 0, 0, -m / 60 * TAU);
          pen.part(hh, 'box', [0, R * 0.28, 0], [0.42, R * 0.56, 0.1], INK); pen.part(hh, 'heart', [0, R * 0.6, 0], [1.1, 1.1, 0.12], INK);
          pen.part(mm, 'box', [0, R * 0.38, 0], [0.3, R * 0.76, 0.1], INK); pen.part(mm, 'heart', [0, R * 0.82, 0], [0.8, 0.8, 0.12], INK);
          pen.part(f, 'cyl', [0, 0, 0.7], [0.8, 0.3, 0.8], GOLD, { m: 'metal', rx: Math.PI / 2 });
          var hurry = shaking(t), sw = Math.sin(t * (1.6 + hurry * 6)) * 0.2;
          var pf = child(f, [0, -7.4, 0.9], 0, 0, sw);
          pen.part(pf, 'box', [0, -spec.drop * 0.36, 0], [0.24, spec.drop * 0.72, 0.16], WOOD);
          pen.part(pf, 'leaf', [0, -spec.drop * 0.72, 0.1], [3.6, 5.6, 0.5], PINE); pen.part(pf, 'disc', [0, -spec.drop * 0.72, 0.36], [2.4, 2.4, 0.4], GOLD, { m: 'metal' });
          for (var s = -1; s <= 1; s += 2) {
            var fall = spec.drop * (0.42 + 0.4 * (0.5 + 0.5 * Math.sin(t * 0.05 + s * 1.4)));
            pen.part(f, 'box', [s * 3.0, -7.0 - fall / 2, 0.9], [0.12, fall, 0.12], '#4a4458');
            for (var k = 0; k < 4; k++) pen.part(f, 'cone', [s * 3.0, -7.6 - fall - k * 0.95, 0.9], [1.7 - Math.abs(k - 1) * 0.3, 1.3, 1.7 - Math.abs(k - 1) * 0.3], k % 2 ? '#6a4028' : '#8a5434', { rx: Math.PI });
          }
          // the bird
          var c = hurry > 0.3 ? (t * 1.4) % 1 * 4 : (t + 3) % 30, out = c < 4 ? smooth(c / 0.35) * smooth((4 - c) / 0.35) : 0;
          var d = frame(spec.door_p, 0, 1);
          for (s = -1; s <= 1; s += 2) pen.part(child(d, [s * 2.3, 0, 0.1], 0, -s * out * 2.0, 0), 'box', [-s * 1.12, 0, 0.1], [2.2, 5.0, 0.24], PINE, { dec: 'edel_bough' });
          if (out > 0.02) {
            var beat = Math.max(0, Math.sin(c * Math.PI * 2)), b = child(d, [0, -1.2, -2.0 + out * 4.6], beat * 0.3, 0, 0);
            pen.part(b, 'box', [0, 0, 0], [1.9, 1.8, 3.0], '#4a78c8'); pen.part(b, 'box', [0, -0.3, 1.2], [1.5, 1.2, 0.9], '#fff1d8');
            pen.part(b, 'box', [0, 1.4, 1.5], [1.5, 1.4, 1.5], '#4a78c8'); pen.part(b, 'box', [0, 1.5 + beat * 0.16, 2.6], [0.5, 0.24, 0.9], '#ffb030'); pen.part(b, 'box', [0, 1.24 - beat * 0.2, 2.5], [0.44, 0.2, 0.7], '#e8902a');
            for (s = -1; s <= 1; s += 2) { pen.part(b, 'box', [s * 0.78, 1.7, 1.7], [0.06, 0.34, 0.34], INK); pen.part(child(b, [s * 0.95, 0.4, 0], 0, 0, s * (0.5 + beat * 0.9)), 'box', [s * 0.9, 0, -0.2], [1.8, 0.2, 1.9], '#2f5aa8'); }
            pen.part(b, 'box', [0, 0.5, -2.0], [1.1, 0.24, 1.6], '#2f5aa8');
            if (beat > 0.9) call(ctx, spec.door_p, t);
          }
        }
      };
    });

    /* Over the front door: the carillon.  Doors open, the dancers ride out on
       their rail and round -- an alpine couple, a drummer, a bear on its hind
       legs, a goat, the night watchman -- and in again the other side. */
    Rigs.register('edel_carillon', function (spec, ctx) {
      var chime = caller('wd_edelweiss_chimes', 26, 90, 0.5);
      function rider(pen, f, i, t) {
        var turn = child(f, [0, 0, 0], 0, t * 1.5 + i, 0), hop = Math.abs(Math.sin(t * 3 + i)) * 0.2;
        if (i === 3) {                          // the bear, in a waistcoat
          var b = child(turn, [0, hop, 0], 0, 0, Math.sin(t * 3) * 0.1);
          pen.part(b, 'box', [0, 1.5, 0], [1.5, 1.9, 1.2], '#7a4a2a'); pen.part(b, 'box', [0, 1.5, 0.12], [1.56, 1.0, 1.1], RED); pen.part(b, 'box', [0, 2.9, 0.1], [1.1, 1.0, 1.0], '#7a4a2a'); pen.part(b, 'box', [0, 2.7, 0.72], [0.5, 0.4, 0.4], '#c89a6a');
          for (var s = -1; s <= 1; s += 2) { pen.part(b, 'box', [s * 0.42, 3.5, 0], [0.34, 0.34, 0.24], '#7a4a2a'); pen.part(b, 'box', [s * 0.4, 0.3, 0], [0.5, 0.7, 0.6], '#6a3e22'); pen.part(b, 'box', [s * 0.95, 1.9 + Math.sin(t * 6 + s) * 0.3, 0.3], [0.4, 1.0, 0.5], '#7a4a2a'); }
          return;
        }
        if (i === 4) {                          // the goat
          pen.part(turn, 'box', [0, 1.4 + hop, 0], [0.9, 0.9, 1.7], '#fff4e8'); pen.part(turn, 'box', [0, 2.2 + hop, 0.95], [0.6, 0.7, 0.8], '#fff4e8');
          for (var q = 0; q < 4; q++) pen.part(turn, 'box', [(q % 2 ? 1 : -1) * 0.32, 0.5, (q < 2 ? 1 : -1) * 0.6], [0.22, 1.0, 0.22], '#d8c8b8');
          for (s = -1; s <= 1; s += 2) pen.part(turn, 'box', [s * 0.24, 2.9 + hop, 0.8], [0.14, 0.8, 0.14], '#8a6a4a', { rx: -0.4 });
          return;
        }
        var looks = [{ hat: HATS.flatcap, hatColour: PINE, wear: [WEAR.waistcoat(RED)] }, { hat: 'headband', hatColour: RED, wear: [skirt(PINE, 2.7, 1.8)] },
                     { hat: 'peaked', hatColour: BLUE, band: GOLD, wear: [WEAR.waistcoat(BLUE)] }, null, null, { hat: 'tophat', hatColour: INK, wear: [WEAR.windscarf(RED)] }];
        person(pen, turn, mix(pose('walk', t * 6 + i, 0.4), { la: -1.2 + Math.sin(t * 3 + i) * 0.4, ra: -1.2 - Math.sin(t * 3 + i) * 0.4, scale: 0.72, t: t, bob: hop }, looks[i]));
      }
      return {
        radius: 40,
        draw: function (pen, t) {
          var f = frame(spec.p, 0, 1), w = spec.w / 2, c = (t * 0.075) % 1.35;
          chime(ctx, spec.p, t);
          for (var i = 0; i < 6; i++) {
            var u = c - i * 0.062;
            if (u < 0 || u > 1) continue;
            var x = lerp(-w + 0.6, w - 0.6, u), z = 0.2 + Math.sin(u * Math.PI) * 1.2;
            pen.part(f, 'cyl', [x, 0.12, z], [1.9, 0.24, 1.9], GOLD);
            rider(pen, child(f, [x, 0.24, z], 0, 0, 0), i, t);
          }
        }
      };
    });

    /* The clock that is counting down the year: its hands reach twelve when
       the case runs out, and the 7 over it turns to an 8. */
    Rigs.register('edel_midnight', function (spec, ctx) {
      var R = spec.r || 4.7;
      return {
        radius: 40,
        draw: function (pen, t) {
          var f = frame(spec.p, 0, 1), left = AV.left === null ? 190 - (t % 190) : Math.max(0, AV.left);
          var turned = t - AV.midnight < 24 && t >= AV.midnight;
          if (turned) left = 0;
          pen.part(f, 'disc', [0, 0, 0.1], [R * 2.24, R * 2.24, 0.7], WOOD); pen.part(f, 'disc', [0, 0, 0.3], [R * 2, R * 2, 0.6], '#ffffff', { dec: 'edel_dial' });
          var min = -left / 60 * 4, m = child(f, [0, 0, 0.8], 0, 0, -min / 60 * TAU), h = child(f, [0, 0, 0.68], 0, 0, -(min / 60) / 12 * TAU);
          pen.part(h, 'box', [0, R * 0.27, 0], [0.46, R * 0.54, 0.1], INK); pen.part(m, 'box', [0, R * 0.38, 0], [0.32, R * 0.78, 0.1], RED);
          pen.part(f, 'cyl', [0, 0, 0.9], [0.8, 0.24, 0.8], GOLD, { m: 'metal', rx: Math.PI / 2 });
          // the year in bulbs
          var digits = { 1: [[1, 0], [1, 1], [1, 2], [1, 3], [1, 4], [0, 3]], 9: [[0, 4], [1, 4], [2, 4], [0, 3], [2, 3], [0, 2], [1, 2], [2, 2], [2, 1], [2, 0], [1, 0]],
                         2: [[0, 4], [1, 4], [2, 4], [2, 3], [2, 2], [1, 2], [0, 2], [0, 1], [0, 0], [1, 0], [2, 0]], 7: [[0, 4], [1, 4], [2, 4], [2, 3], [1, 2], [1, 1], [1, 0]],
                         8: [[0, 4], [1, 4], [2, 4], [0, 3], [2, 3], [0, 2], [1, 2], [2, 2], [0, 1], [2, 1], [0, 0], [1, 0], [2, 0]] };
          [1, 9, 2, turned ? 8 : 7].forEach(function (d, i) {
            digits[d].forEach(function (p, k) {
              var lit = turned ? Math.sin(t * 14 + i + k) > -0.5 : Math.sin(t * 2 + k * 0.7 + i) > -0.96;
              pen.part(f, 'box', [-4.05 + i * 2.35 + p[0] * 0.62, R + 1.1 + p[1] * 0.62, 0.42], [0.46, 0.46, 0.34], lit ? '#ffb040' : '#6a4a30', lit ? { m: 'neon' } : null);
            });
          });
        }
      };
    });

    /* Strings of bulbs: spec.runs [[a, b, how many]...]; a slow ripple of
       light, and all of them stutter when the mountain moves. */
    Rigs.register('edel_bulbs', function (spec) {
      var cols = ['#ff9a30', '#ffb048', '#ff7a2c', '#ffa63c'];
      return {
        radius: 1e5,
        draw: function (pen, t) {
          var k = shaking(t);
          for (var r = 0; r < spec.runs.length; r++) {
            var a = spec.runs[r][0], b = spec.runs[r][1], n = spec.runs[r][2];
            if (pen.away([(a[0] + b[0]) / 2, a[1], a[2]]) > 420) continue;
            for (var i = 0; i < n; i++) {
              var u = (i + 0.5) / n, sag = Math.abs(((i % 5) - 2) / 2);
              var lit = k > 0.2 ? Math.sin(t * 23 + i * 2.1) > k * 1.2 - 0.7 : Math.sin(t * 1.4 - i * 0.5) > -0.93;
              pen.r.pushRaw('box', a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u - 0.3 * (1 - sag), a[2] + (b[2] - a[2]) * u, 0, 0, 0, 0.36, 0.44, 0.36,
                            Rigs.rgb(lit ? cols[i % 4] : '#5a4030'), 1, 0, lit ? 2 : 0, 0, null);
            }
          }
        }
      };
    });

    Rigs.register('edel_flags', function (spec) {
      var cols = [[RED, CREAM], [PINE, GOLD], [BLUE, CREAM], [RED, GOLD]];
      return {
        radius: 1e4,
        draw: function (pen, t) {
          spec.pts.forEach(function (p, i) {
            if (pen.away(p) > 320) return;
            var f = frame(p, 0, 1), h = spec.h, c = cols[i % 4], gust = 1 + shaking(t) * 2;
            pen.part(f, 'cyl', [0, h / 2, 0], [0.36, h, 0.36], CREAM); pen.part(f, 'sph', [0, h + 0.3, 0], [0.8, 0.8, 0.8], GOLD, { m: 'metal' });
            var g = child(f, [0.2, h - 2.2, 0], 0, -0.5 + Math.sin(t * 0.4 + i) * 0.2, 0);
            for (var k = 0; k < 6; k++) {
              g = child(g, [k ? 1.05 : 0.5, 0, 0], 0, Math.sin(t * 5 * gust - k * 1.1 + i) * 0.26, 0);
              pen.part(g, 'box', [0, 1.05, 0], [1.08, 2.1, 0.12], c[0]); pen.part(g, 'box', [0, -1.05, 0], [1.08, 2.1, 0.12], c[1]);
            }
          });
        }
      };
    });

    Rigs.register('edel_cock', function (spec) {
      return {
        radius: 30,
        draw: function (pen, t) {
          var f = frame(spec.p, 0, 1), g = child(f, [0, 1.6, 0], 0, Math.sin(t * 0.23) * 1.1 + Math.sin(t * 1.7) * 0.16 + shaking(t) * t * 6, 0);
          pen.part(f, 'cyl', [0, 0, 0], [0.2, 3.4, 0.2], GOLD, { m: 'metal' });
          pen.part(g, 'box', [0, 0, 0], [0.24, 0.24, 4.6], GOLD, { m: 'metal' }); pen.part(g, 'cone', [0, 0, 2.7], [0.9, 1.2, 0.9], GOLD, { m: 'metal', rx: Math.PI / 2 });
          pen.part(g, 'box', [0, 1.1, 0], [0.3, 1.5, 1.9], GOLD, { m: 'metal' }); pen.part(g, 'box', [0, 2.1, 0.9], [0.28, 1.2, 0.7], GOLD, { m: 'metal' }); pen.part(g, 'box', [0, 2.8, 0.8], [0.2, 0.5, 0.9], RED);
          pen.part(g, 'box', [0, 1.9, -1.2], [0.24, 1.7, 0.7], GOLD, { m: 'metal', rx: 0.5 });
        }
      };
    });

    // ---------------------------------------------------------------- the hall
    /* Fires: logs crackling, sparks up the chimney, the light of it on the
       floor. */
    Rigs.register('edel_fires', function (spec, ctx) {
      var crackle = spec.pts.map(function () { return caller('wd_edelweiss_fire', 2.7, 22, 0.4); });
      return {
        radius: 1e4,
        draw: function (pen, t) {
          spec.pts.forEach(function (p, i) {
            if (pen.away(p) > 90) return;
            crackle[i](ctx, p, t);
            var dip = 1 - 0.55 * Math.min(1, shaking(t) * 1.2);
            for (var k = 0; k < 5; k++) flame(pen, [p[0] + Math.sin(k * 2.2) * 0.9, p[1], p[2] + Math.cos(k * 2.9) * 0.6], spec.s * dip * (0.7 + (k % 3) * 0.24), t, k + i * 9);
            for (k = 0; k < 5; k++) {
              var u = (t * 0.6 + k * 0.21 + i) % 1;
              pen.part(frame(p, 0, 1), 'box', [Math.sin(t * 2 + k * 4) * 0.8, 1 + u * 4, Math.cos(t * 1.7 + k) * 0.4], [0.12, 0.12, 0.12], '#ffb040', { m: 'neon', a: 1 - u });
            }
          });
        }
      };
    });

    /* Barry.  A St Bernard with a barrel, asleep; the tail thumps, a hind
       leg runs after something.  Come close and one eye opens and the head
       comes up; in the rumble he is on his feet and barking; and when there
       has been a death in the house he knows, and sits up and howls. */
    Rigs.register('edel_barry', function (spec, ctx) {
      var up = 0, look = 0, howl = -1e9, bark = caller('wd_edelweiss_woof', 1.3, 60, 0.7), cry = caller('wd_edelweiss_howl', 2.6, 400, 0.5), at = spec.p;
      var B = '#fff8ee', R2 = '#a86434', K = '#4a2a1c';
      return {
        radius: 14, blocks: true,
        event: function (kind) { if (kind === 'body') howl = Rigs.clock() + 1.2; },
        update: function (dt, t) {
          var q = nearest(ctx, at, 11), want = shaking(t) > 0.2 || (t > howl && t - howl < 6) ? 1 : (q ? 0.45 : 0);
          up += (want - up) * Math.min(1, dt * 2.4);
          if (q) { var a = Math.atan2(q.pos[0] - at[0], q.pos[2] - at[2]) - spec.yaw; a = Math.atan2(Math.sin(a), Math.cos(a)); look += (clamp(a, -1.1, 1.1) - look) * Math.min(1, dt * 3); } else look *= Math.max(0, 1 - dt * 2);
        },
        draw: function (pen, t) {
          var stand = clamp((up - 0.5) * 2, 0, 1), breath = Math.sin(t * 1.5) * 0.05, f = frame(at, spec.yaw, 1.15);
          var y = lerp(0.95, 2.5, stand), dream = stand < 0.1 && up < 0.2 ? Math.max(0, Math.sin(t * 0.35)) * Math.sin(t * 13) * 0.16 : 0;
          var b = child(f, [0, y, 0], 0, 0, 0);
          pen.part(b, 'box', [0, breath, 0], [2.0, 1.8 + breath, 4.0], R2); pen.part(b, 'box', [0, -0.35, 0.1], [2.06, 1.0, 3.7], B); pen.part(b, 'box', [0, 0.1, 1.75], [2.1, 1.7, 1.0], B); pen.part(b, 'box', [0, 0.92, -0.4], [1.2, 0.14, 2.2], K);
          for (var i = 0; i < 4; i++) {
            var sx = i % 2 ? 1 : -1, fz = i < 2 ? 1.35 : -1.35;
            if (stand > 0.05) pen.part(child(b, [sx * 0.7, -0.6, fz], Math.sin(t * 9 + i) * 0.1 * stand, 0, 0), 'box', [0, -0.8, 0], [0.62, 1.7, 0.7], B);
            else pen.part(child(b, [sx * 1.06, -0.62, fz + (i < 2 ? 0.9 : -0.2)], 0, sx * 0.14, 0), 'box', [0, 0, i === 2 ? dream * 3 : 0], [0.6, 0.5, 1.9], B);
          }
          var tail = child(b, [0, 0.2, -2.0], stand ? -0.7 : 0.35, Math.sin(t * (up > 0.3 ? 11 : 2.2)) * (0.2 + up * 0.5), 0);
          pen.part(tail, 'box', [0, 0, -0.9], [0.5, 0.5, 1.9], R2); pen.part(tail, 'box', [0, 0, -2.0], [0.44, 0.44, 0.7], B);
          var grief = t > howl && t - howl < 6, yap = stand > 0.7 && !grief ? Math.max(0, Math.sin(t * 8)) : 0;
          if (grief && stand > 0.6) cry(ctx, at, t);
          var h = child(b, [0, lerp(-0.2, 1.1, Math.max(up, stand)), 2.3], lerp(0.12, -0.12, up) - yap * 0.2 - (grief ? 0.95 * stand : 0), look * Math.max(up, 0.2), lerp(0.2, 0, up));
          pen.part(h, 'box', [0, 0.2, 0.5], [1.7, 1.5, 1.5], R2); pen.part(h, 'box', [0, 0.3, 0.52], [0.6, 1.52, 1.54], B); pen.part(h, 'box', [0, -0.12, 1.45], [1.2, 0.95, 0.9], B); pen.part(h, 'box', [0, 0.22, 1.95], [0.6, 0.4, 0.2], INK);
          pen.part(h, 'box', [0, -0.66 - yap * 0.22, 1.35], [0.9, 0.24, 0.8], '#e87a8a');
          for (var s = -1; s <= 1; s += 2) {
            pen.part(h, 'box', [s * 0.98, 0.1, 0.4], [0.3, 1.3, 0.9], K);
            if (up > 0.12 || (s > 0 && nearest(ctx, at, 16))) pen.part(h, 'box', [s * 0.5, 0.42, 1.28], [0.24, 0.24, 0.08], INK); else pen.part(h, 'box', [s * 0.5, 0.36, 1.28], [0.34, 0.08, 0.08], INK);
          }
          // the barrel
          pen.part(h, 'box', [0, -1.0, 0.7], [1.3, 0.9, 0.9], WOOD); pen.part(h, 'box', [-0.4, -1.0, 0.7], [0.14, 0.96, 0.96], '#4a4458'); pen.part(h, 'box', [0.4, -1.0, 0.7], [0.14, 0.96, 0.96], '#4a4458'); pen.part(h, 'box', [0, -1.0, 1.17], [0.44, 0.5, 0.05], CREAM); pen.part(h, 'box', [0, -1.0, 1.2], [0.12, 0.36, 0.05], RED); pen.part(h, 'box', [0, -1.0, 1.21], [0.36, 0.12, 0.05], RED);
          if (yap > 0.92) bark(ctx, at, t);
          if (up < 0.1 && pen.near) for (i = 0; i < 3; i++) { var u = (t * 0.32 + i / 3) % 1; pen.part(f, 'box', [1.0 + u * 1.4, 2.2 + u * 3, 2.6], [0.16 + u * 0.4, 0.16 + u * 0.4, 0.06], '#e8f0ff', { a: 0.7 * (1 - u) }); }
        }
      };
    });

    /* The model of the hotel on its table: a lamp at every doorway that can
       be snowed up -- it burns, and it goes white where the snow is. */
    Rigs.register('edel_model', function (spec, ctx) {
      return {
        radius: 8,
        draw: function (pen, t) {
          var K2 = 0.029, f = frame([spec.p[0], spec.p[1], spec.p[2]], spec.yaw || 0, 1);
          function at(x, y, z) { return [x * K2, (y - 0) * K2, (z + 8) * K2]; }
          function bx(x0, x1, y0, y1, z0, z1, c, o) { pen.part(f, 'box', at((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), [(x1 - x0) * K2, (y1 - y0) * K2, (z1 - z0) * K2], c, o); }
          bx(-76, 76, 0, 8, -46, 44, SNOW); bx(-56, 56, 8, 34, -34, 20, '#fff4de'); bx(-56, 56, 34, 50, -34, 20, WOOD);
          pen.part(f, 'wedge', at(0, 64, 9), [118 * K2, 28 * K2, 30 * K2], SNOW); pen.part(f, 'wedge', at(0, 64, -23), [118 * K2, 28 * K2, 30 * K2], SNOW, { ry: Math.PI });
          bx(-70, -56, 8, 78, -34, -20, WOOD); bx(56, 70, 8, 76, -34, -20, '#c8c0d0'); pen.part(f, 'sph', at(63, 82, -27), [16 * K2, 14 * K2, 16 * K2], '#3f9a84'); bx(56, 84, 8, 28, -12, 20, '#d8f4f6', { m: 'glass', a: 0.6 });
          bx(-56, 56, 24, 27, 20, 28, '#c88a50'); bx(-56, 56, 37, 40, 20, 26, '#c88a50'); bx(-46, -38, 24, 34, -50, -34, RED);
          var plugs = (ctx.extra ? ctx.extra().plugs : null) || [];
          for (var i = 0; i < plugs.length; i++) {
            var q = plugs[i], shut = ctx.solid ? ctx.solid(q.key) : 0, m = q.m || [0, 0, 0];
            var pulse = 0.8 + 0.2 * Math.sin(t * 3 + i), s = shut > 0.5 ? 0.42 : 0.24;
            var p = at(m[0], Math.max(12, m[1] + 6), clamp(m[2] + (m[2] > 0 ? 9 : (m[2] < -30 ? -6 : 0)), -46, 44));
            pen.part(f, 'box', [p[0], p[1] + 0.02, p[2]], [s, s, s], shut > 0.5 ? '#f4f8ff' : '#ffb040', { m: 'neon' });
            pen.part(f, 'box', [p[0], p[1] + 0.55, p[2]], [0.05, 1.1, 0.05], shut > 0.5 ? '#cfe0ff' : GOLD);
            if (shut > 0.5) pen.part(f, 'box', [p[0], p[1] + 1.3, p[2]], [0.5 * pulse, 0.34 * pulse, 0.08], RED);
          }
        }
      };
    });

    /* The gallery's cuckoo clocks: big ones, small ones, none of them
       agreeing, the smallest always last. */
    Rigs.register('edel_cuckoos', function (spec, ctx) {
      var call = caller('wd_edelweiss_cuckoo', 6, 26, 0.3);
      return {
        radius: 30,
        draw: function (pen, t) {
          if (!pen.near) return;
          spec.pts.forEach(function (p, i) {
            var s = [1, 0.7, 1.15, 0.8, 1.05, 0.55][i % 6], f = frame(p, Math.PI, s), c = (t + i * 0.55) % 20, out = c < 2.4 ? smooth(c / 0.2) * smooth((2.4 - c) / 0.2) : 0;
            pen.part(f, 'box', [0, 0, 0.3], [1.9, 2.0, 0.6], i % 2 ? WOOD : DARK); pen.part(f, 'wedge', [0, 1.5, 0.3], [1.2, 1.0, 1.3], PINE, { ry: Math.PI / 2 }); pen.part(f, 'wedge', [0, 1.5, 0.3], [1.2, 1.0, 1.3], PINE, { ry: -Math.PI / 2 });
            pen.part(f, 'disc', [0, -0.1, 0.66], [1.3, 1.3, 0.2], '#fff', { dec: 'edel_dial' });
            pen.part(child(f, [0, -1.0, 0.4], 0, 0, Math.sin(t * (2.4 + i * 0.3)) * 0.35), 'box', [0, -0.8, 0], [0.08, 1.6, 0.06], GOLD);
            pen.part(child(f, [0, -1.0, 0.4], 0, 0, Math.sin(t * (2.4 + i * 0.3)) * 0.35), 'disc', [0, -1.6, 0.05], [0.5, 0.5, 0.1], GOLD, { m: 'metal' });
            pen.part(f, 'box', [-0.5, -1.6, 0.4], [0.05, 1.2, 0.05], INK); pen.part(f, 'cone', [-0.5, -2.3, 0.4], [0.3, 0.6, 0.3], DARK); pen.part(f, 'cone', [0.5, -2.0 - Math.sin(t * 0.1) * 0.4, 0.4], [0.3, 0.6, 0.3], DARK);
            if (out > 0.02) { pen.part(f, 'box', [0, 1.15, 0.5 + out * 0.8], [0.4, 0.4, 0.7], ['#4a78c8', RED, GOLD][i % 3]); pen.part(f, 'box', [0, 1.2, 0.95 + out * 0.8], [0.14, 0.12, 0.26], '#ffb030'); }
            if (i === 0 && out > 0.9) call(ctx, p, t);
          });
        }
      };
    });

    Rigs.register('edel_treelights', function (spec) {
      return {
        radius: 50,
        draw: function (pen, t) {
          var f = frame(spec.p, 0, 1), cols = ['#ff9a30', '#ff4a3a', '#ffb850', '#ff9a30', '#ff7ab0'], k = shaking(t);
          for (var i = 0; i < 96; i++) {
            var u = i / 96, a = u * TAU * 9.5, r = spec.r * Math.pow(1 - u, 0.8) + 0.9, on = k > 0.2 ? Math.sin(t * 19 + i) > 0 : Math.sin(t * 2.4 + i * 1.9) > -0.35;
            pen.part(f, 'box', [Math.sin(a) * r, u * spec.h, Math.cos(a) * r], [0.36, 0.46, 0.36], on ? cols[i % 5] : '#3a4a40', on ? { m: 'neon' } : null);
          }
        }
      };
    });

    // ------------------------------------------------------------ the ballroom
    /* A Viennese waltz: couples turning, the ring of them going round the
       champagne the other way.  When the mountain moves they stop, and hold
       on to each other. */
    Rigs.register('edel_waltz', function (spec, ctx) {
      var song = caller('wd_edelweiss_waltz', 8.6, 52, 0.55), gowns = ['#e83a5a', '#4a8ae8', '#f0b840', '#8a4ac8', '#3aa06a', '#ff8ab0', '#f4f0ff'], swing = 0, last = 0;
      return {
        radius: 40,
        update: function (dt, t) { var k = shaking(t); swing += dt * (k > 0.15 ? 0.05 : 1); last = k; },
        draw: function (pen, t) {
          if (pen.away(spec.p) > 150) return;
          if (last < 0.15) song(ctx, spec.p, t);
          for (var i = 0; i < spec.n; i++) {
            var a = swing * 0.26 + i * TAU / spec.n, spin = -swing * 1.9 + i * 1.3, beat = swing * 3.9 + i;
            var p = [spec.p[0] + Math.cos(a) * spec.r, spec.p[1], spec.p[2] + Math.sin(a) * spec.rz];
            var f = frame(p, spin, 1), rise = Math.max(0, Math.sin(beat * 2.09)) * 0.14, step = Math.sin(beat * 3.14) * 0.34;
            var hug = last > 0.15 ? 0.25 : 0;
            person(pen, child(f, [0, 0, -0.95 + hug], 0, 0, 0), { ll: step, rl: -step, bob: rise, aimR: [-0.35, 1.35, 1.5], aimL: hug ? [0.6, 1.5, 1.4] : [2.6, 2.05, 1.1], nod: 0.08, turn: 0.3, lean: 0.03, wear: [tailcoat('#1c1c28'), WEAR.bowtie('#fff')], t: t });
            person(pen, child(f, [0, 0, 0.95 - hug], 0, Math.PI, 0), { ll: -step, rl: step, bob: rise, aimL: [0.9, 1.9, 1.2], aimR: hug ? [-0.6, 1.4, 1.4] : [-2.6, 2.05, 1.1], turn: -0.4, tilt: 0.12, lean: -0.1, hat: HATS.tiara, wear: [bodice(gowns[i % 7], '#fff4dc'), skirt(gowns[i % 7], 3.5 + rise * 2.4, 2.2)], t: t });
          }
        }
      };
    });

    /* The lustre over them: three rings of crystal and candles.  It swings
       when the mountain moves -- a good deal. */
    Rigs.register('edel_lustre', function (spec, ctx) {
      var kick = 0, tink = caller('wd_edelweiss_crystal', 0.8, 60, 0.5);
      return {
        radius: 30,
        update: function (dt, t) { kick = Math.max(kick * Math.exp(-dt * 0.32), shaking(t)); },
        event: function (kind) { if (kind === 'shot' || kind === 'body') kick = Math.min(1, kick + 0.5); },
        draw: function (pen, t) {
          if (kick > 0.35) tink(ctx, spec.p, t);
          var f = child(frame(spec.p, 0, 1), [0, 0, 0], Math.sin(t * 1.9) * (0.012 + 0.36 * kick), 0, Math.cos(t * 1.63) * (0.012 + 0.27 * kick)), d = spec.drop;
          pen.part(f, 'cyl', [0, -d / 2, 0], [0.24, d, 0.24], GOLD, { m: 'metal' });
          [[spec.r, -d + 1.0, 12], [spec.r * 0.68, -d + 2.3, 8], [spec.r * 0.4, -d + 3.4, 6]].forEach(function (g, j) {
            var turn = child(f, [0, g[1], 0], 0, Math.sin(t * 0.3) * 0.2, 0);
            pen.part(turn, 'torus', [0, 0, 0], [g[0] * 2.5, 0.5, g[0] * 2.5], GOLD, { m: 'metal' });
            for (var i = 0; i < g[2]; i++) {
              var a = i * TAU / g[2] + j, x = Math.cos(a) * g[0], z = Math.sin(a) * g[0], gl = 0.55 + 0.45 * Math.sin(t * 3 + i * 1.7 + j);
              pen.part(turn, 'cyl', [x, 0.5, z], [0.26, 0.8, 0.26], CREAM); pen.part(turn, 'cone', [x, 1.16, z], [0.28, 0.6 * (1 - kick * 0.5), 0.28], '#ffa838', { m: 'neon' });
              pen.part(turn, 'box', [x, -0.75, z], [0.26, 0.9, 0.26], '#e8f8ff', { m: 'glass', a: 0.45 + 0.4 * gl, ry: a });
            }
          });
          pen.part(f, 'gem', [0, -d - 0.2, 0], [1.8, 1.8, 1.8], '#e8f8ff', { m: 'glass', a: 0.85 });
          pen.part(f, 'sph', [0, -d + 1.4, 0], [spec.r * 2.7, 5.4, spec.r * 2.7], '#ffc070', { m: 'neon', a: 0.06 });
        }
      };
    });

    /* Bubbles up the tower of glasses, a cork now and then. */
    Rigs.register('edel_fizz', function (spec, ctx) {
      var pop = caller('wd_edelweiss_cork', 11, 40, 0.5);
      return {
        radius: 20,
        draw: function (pen, t) {
          if (!pen.near) return;
          for (var i = 0; i < 26; i++) { var u = (t * (0.35 + hash(i) * 0.4) + hash(i + 9)) % 1, a = hash(i + 3) * TAU, r = 2.8 * (1 - u * 0.85) * hash(i + 5); pen.part(frame(spec.p, 0, 1), 'box', [Math.sin(a) * r, u * spec.h, Math.cos(a) * r], [0.12, 0.12, 0.12], '#fff4c8', { m: 'neon', a: 0.8 * (1 - u) }); }
          var c = t % 11;
          if (c < 1.6) { if (c < 0.2) pop(ctx, spec.p, t); pen.part(frame(spec.p, 0, 1), 'cyl', [2.4 + c * 5, spec.h + c * 9 - c * c * 7, c * 2], [0.4, 0.6, 0.4], '#c89a60', { rx: c * 14 }); }
        }
      };
    });

    // ------------------------------------------------- the other rooms downstairs
    /* The stuffed bear of the smoking room.  It has a tray for visiting cards
       and a fixed expression, and it is never where you left it: look away
       for a while and it has gone to stand somewhere else. */
    Rigs.register('edel_bear', function (spec, ctx) {
      var spots = [spec.p].concat(spec.pts), yaws = [spec.yaw || 0].concat(spec.yaws), at = 0, left = 0;
      return {
        radius: 60, blocks: true,
        update: function (dt, t) {
          var want = Math.floor(t / 41) % spots.length;
          // (a clear while with nobody in the room, before it goes)
          left = near(ctx, spots[at], 27) || near(ctx, spots[want], 27) ? 0 : left + dt;
          if (want !== at && left > 3) at = want;
        },
        draw: function (pen, t) {
          if (pen.away(spots[at]) > 90) return;
          var f = frame(spots[at], yaws[at], 1.25), F = '#6a4026', D2 = '#4e2c1a', M2 = '#c89a6a';
          pen.part(f, 'box', [0, 0.2, 0], [3.0, 0.4, 2.4], DARK);
          for (var s = -1; s <= 1; s += 2) {
            pen.part(f, 'box', [s * 0.72, 1.2, 0], [1.0, 1.7, 1.2], F); pen.part(f, 'box', [s * 0.72, 0.5, 0.3], [1.1, 0.4, 1.6], D2);
            var arm = child(f, [s * 1.25, 4.3, 0.1], s < 0 ? -1.15 : -2.5, 0, s * 0.35);
            pen.part(arm, 'box', [0, -0.9, 0], [0.8, 2.1, 0.9], F); pen.part(arm, 'box', [0, -2.0, 0.1], [0.84, 0.5, 0.96], D2);
            for (var k = -1; k <= 1; k++) pen.part(arm, 'box', [k * 0.24, -2.32, 0.3], [0.12, 0.3, 0.12], '#f0e4c8');
            pen.part(f, 'box', [s * 0.62, 6.5, 0], [0.5, 0.5, 0.3], F); pen.part(f, 'box', [s * 0.34, 5.85, 0.78], [0.2, 0.2, 0.1], INK);
          }
          pen.part(f, 'box', [0, 3.2, 0], [2.3, 2.7, 1.7], F); pen.part(f, 'box', [0, 3.1, 0.82], [1.4, 1.9, 0.14], '#8a5a38');
          pen.part(f, 'box', [0, 5.6, 0.1], [1.7, 1.5, 1.4], F); pen.part(f, 'box', [0, 5.35, 1.0], [0.9, 0.7, 0.7], M2); pen.part(f, 'box', [0, 5.6, 1.4], [0.44, 0.3, 0.14], INK);
          // the tray, and one card on it
          pen.part(f, 'box', [-1.5, 3.7, 1.9], [1.7, 0.1, 1.2], '#c8d0dc', { m: 'metal' }); pen.part(f, 'box', [-1.4, 3.79, 1.9], [0.7, 0.06, 0.44], CREAM);
          if (at) pen.part(f, 'box', [0.1, 7.0, 0.1], [1.1, 0.5, 1.1], RED);      // (it has found a hat)
        }
      };
    });

    /* A confectioner up a pair of steps, putting the last window on a cake. */
    Rigs.register('edel_icer', function (spec) {
      return {
        radius: 14,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 80) return;
          var f = frame(spec.p, spec.yaw, 1), k = Math.sin(t * 0.7) * 0.5, sq = Math.max(0, Math.sin(t * 2.3));
          pen.part(f, 'box', [0, 0.7, 0], [2.2, 1.4, 1.6], HONEY); pen.part(f, 'box', [0, 1.9, 0], [1.8, 1.0, 1.2], HONEY);
          var fr = person(pen, child(f, [0, 2.4, 0], 0, 0, 0), mix(pose('idle', t, 3), W.ROLES.chef, { aimR: [-0.3 + k, 1.3, 1.6], aimL: [0.4 + k, 1.0, 1.4], lean: 0.2, nod: 0.3, t: t }));
          if (fr) { var h = frame(fr.hand.r.p, spec.yaw, 1); pen.part(h, 'cone', [0, 0.1, 0.4], [0.6, 1.1, 0.6], '#fff', { rx: Math.PI / 2 + 0.3 }); if (sq > 0.5) pen.part(h, 'box', [0, -0.1, 1.1], [0.1, 0.1, 0.24], '#ff8ab0'); }
        }
      };
    });

    Rigs.register('edel_dumbwaiter', function (spec) {
      return {
        radius: 12,
        draw: function (pen, t) {
          var c = t % 16, y = c < 5 ? lerp(-1, 1.2, smooth(c / 2)) : lerp(1.2, 6, smooth((c - 5) / 3));
          if (y > spec.h - 0.8 || y < -0.1 || pen.away(spec.p) > 60) return;
          var f = frame(spec.p, -Math.PI / 2, 1);
          pen.part(f, 'box', [0, y, 0.1], [3.0, 0.16, 0.5], WOOD); pen.part(f, 'hemi', [-0.5, y + 0.55, 0.1], [1.5, 0.9, 0.9], '#d8e0ec', { m: 'metal' }); pen.part(f, 'box', [0.9, y + 0.5, 0.1], [0.34, 0.9, 0.34], PINE);
          pen.part(f, 'box', [0, (y + spec.h) / 2, 0.1], [0.08, spec.h - y, 0.08], '#4a4458');
        }
      };
    });

    /* Supper: whoever is still eating it. */
    Rigs.register('edel_diners', function (spec) {
      var folk = [[0, 1, 'lady'], [2, 2, 'gent'], [1, 3, 'none']];
      return {
        radius: 40,
        draw: function (pen, t) {
          spec.pts.forEach(function (p, j) {
            if (pen.away(p) > 80) return;
            folk.forEach(function (who, i) {
              if ((i + j) % 3 === 2 && j) return;
              var a = who[0] * Math.PI / 2, f = frame([p[0] + Math.sin(a) * 3.55, p[1], p[2] + Math.cos(a) * 3.55], a + Math.PI, 1), ph = t + i * 2.1 + j * 1.3;
              var o = (i + j) % 2 ? pose('sip', ph, i, -1) : pose('talk', ph, i, 1);
              person(pen, f, mix(pose('idle', ph, i), W.ROLES[who[2]], o, { sit: 'chair', seat: 2.2, turn: Math.sin(ph * 0.3) * 0.6, hold: (i + j) % 2 ? W.PROPS.coupe : null, t: t }));
            });
          });
        }
      };
    });

    Rigs.register('edel_parrot', function (spec, ctx) {
      var squawk = caller('wd_edelweiss_squawk', 9, 15, 0.5), look = 0, flap = 0;
      return {
        radius: 10, blocks: true,
        update: function (dt) {
          var q = nearest(ctx, spec.p, 13), want = 0;
          if (q) { want = Math.atan2(q.pos[0] - spec.p[0], q.pos[2] - spec.p[2]); flap = Math.min(1, flap + dt * 0.8); } else flap = Math.max(0, flap - dt);
          look += (want - look) * Math.min(1, dt * 4);
        },
        draw: function (pen, t) {
          if (pen.away(spec.p) > 70) return;
          var f = frame(spec.p, 0, 1);
          pen.part(f, 'box', [0, 0.2, 0], [1.6, 0.4, 1.6], GOLD); pen.part(f, 'box', [0, 2.6, 0], [0.2, 4.6, 0.2], GOLD); pen.part(f, 'box', [0, 4.9, 0], [2.0, 0.2, 0.2], WOOD);
          var beat = flap > 0.5 ? Math.max(0, Math.sin(t * 1.1)) * Math.sin(t * 17) : 0, b = child(f, [0, 5.5, 0], 0, look * 0.6, Math.sin(t * 1.3) * 0.08);
          pen.part(b, 'box', [0, 0, 0], [0.7, 1.1, 0.7], '#3ac85a'); pen.part(b, 'box', [0, -0.9, -0.3], [0.4, 1.1, 0.16], '#3a78e8', { rx: 0.3 });
          var h = child(b, [0, 0.85, 0.06], 0, look * 0.4, 0);
          pen.part(h, 'box', [0, 0, 0], [0.62, 0.62, 0.64], '#ff5a4a'); pen.part(h, 'box', [0, -0.06, 0.42], [0.24, 0.34, 0.26], INK); pen.part(h, 'box', [0, 0.46, -0.1], [0.14, 0.44, 0.34], '#ffd23a');
          for (var s = -1; s <= 1; s += 2) { pen.part(child(b, [s * 0.36, 0.34, 0], 0, 0, s * Math.abs(beat) * 1.5), 'box', [s * 0.1, -0.4, 0], [0.16, 0.95, 0.6], '#2aa84a'); pen.part(h, 'box', [s * 0.32, 0.08, 0.14], [0.04, 0.16, 0.16], '#fff'); }
          if (beat > 0.9) squawk(ctx, spec.p, t);
        }
      };
    });

    Rigs.register('edel_koi', function (spec) {
      var cols = [['#ff8a3a', '#fff8f0'], ['#fff8f0', '#e84a2a'], ['#ffd23a', '#ff8a3a'], ['#e84a2a', '#fff8f0']];
      return {
        radius: 16, blocks: true,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 60) return;
          for (var i = 0; i < 4; i++) {
            var a = t * (0.24 + i * 0.03) + i * 1.7, x = Math.sin(a * 2) * spec.rx * 0.8, z = Math.sin(a) * spec.rz, dx = Math.cos(a * 2) * 2 * spec.rx * 0.8, dz = Math.cos(a) * spec.rz;
            var f = frame([spec.p[0] + x, spec.p[1], spec.p[2] + z], Math.atan2(dx, dz), 1), w = Math.sin(t * 6 + i) * 0.4;
            pen.part(f, 'box', [0, 0, 0], [0.34, 0.14, 1.1], cols[i][0]); pen.part(f, 'box', [0, 0.08, 0.2], [0.24, 0.04, 0.4], cols[i][1]); pen.part(child(f, [0, 0, -0.5], 0, w, 0), 'box', [0, 0, -0.3], [0.12, 0.12, 0.6], cols[i][1]);
          }
        }
      };
    });

    Rigs.register('edel_butterflies', function (spec) {
      var cols = ['#4ac8ff', '#ffd23a', '#ff8ab0', '#ff8a3a', '#b88aff'];
      return {
        radius: 24, blocks: true,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 70) return;
          for (var i = 0; i < spec.n; i++) {
            var x = Math.sin(t * 0.31 + i * 2.1) * spec.rx, z = Math.cos(t * 0.23 + i * 1.3) * spec.rz, y = Math.sin(t * 0.9 + i) * 2 + 2 + (i % 3) * 1.6;
            var f = frame([spec.p[0] + x, spec.p[1] + y, spec.p[2] + z], t * 0.3 + i, 1), w = Math.sin(t * 13 + i) * 0.9;
            pen.part(f, 'box', [0, 0, 0], [0.08, 0.08, 0.44], INK);
            for (var s = -1; s <= 1; s += 2) { pen.part(child(f, [0, 0, 0], 0, 0, s * w), 'box', [s * 0.32, 0, 0.06], [0.6, 0.04, 0.6], cols[i % 5]); }
          }
        }
      };
    });

    // --------------------------------------------------------------- upstairs
    Rigs.register('edel_train', function (spec, ctx) {
      var toot = caller('wd_edelweiss_toot', 14, 16, 0.35), R2 = spec.rx, Z2 = spec.rz, len = 4 * (R2 + Z2);
      function on(d) {
        d = ((d % len) + len) % len;
        if (d < 2 * R2) return [-R2 + d, -Z2, Math.PI / 2]; d -= 2 * R2;
        if (d < 2 * Z2) return [R2, -Z2 + d, 0]; d -= 2 * Z2;
        if (d < 2 * R2) return [R2 - d, Z2, -Math.PI / 2]; d -= 2 * R2;
        return [-R2, Z2 - d, Math.PI];
      }
      return {
        radius: 14,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 60) return;
          toot(ctx, spec.p, t);
          for (var i = 0; i < 4; i++) {
            var q = on(t * 3.4 - i * 1.45), f = frame([spec.p[0] + q[0], spec.p[1], spec.p[2] + q[1]], q[2], 1);
            pen.part(f, 'box', [0, 0.16, 0], [0.5, 0.2, 1.24], INK);
            if (!i) { pen.part(f, 'cyl', [0, 0.52, 0.1], [0.46, 0.9, 0.46], PINE, { rx: Math.PI / 2 }); pen.part(f, 'box', [0, 0.64, -0.42], [0.54, 0.72, 0.4], PINE); pen.part(f, 'cyl', [0, 0.95, 0.36], [0.16, 0.5, 0.16], INK); pen.part(f, 'sph', [0, 1.3 + (t * 2 % 1) * 0.8, 0.2], [0.3, 0.3, 0.3], '#f4f4ff', { a: 0.6 }); pen.part(f, 'box', [0, 0.5, 0.6], [0.16, 0.16, 0.06], '#ffd070', { m: 'neon' }); }
            else { pen.part(f, 'box', [0, 0.56, 0], [0.52, 0.6, 1.16], [RED, '#3a78d8', GOLD][i - 1]); pen.part(f, 'box', [0, 0.62, 0], [0.55, 0.2, 0.9], '#ffe9a0', { m: 'neon' }); pen.part(f, 'box', [0, 0.9, 0], [0.58, 0.08, 1.24], CREAM); }
          }
        }
      };
    });

    /* Punch has the crocodile, or the other way about. */
    Rigs.register('edel_puppets', function (spec) {
      return {
        radius: 10,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 50) return;
          var f = frame(spec.p, spec.yaw, 1), bash = Math.max(0, Math.sin(t * 5)), x = Math.sin(t * 0.8) * 0.9;
          var a = child(f, [-1.2 + x, 0.9 + Math.sin(t * 3) * 0.2, 0], 0, 0.5, Math.sin(t * 2) * 0.12), b = child(f, [1.2 + x, 0.8 + Math.sin(t * 3.4 + 1) * 0.24, 0], 0, -0.5, 0);
          pen.part(a, 'box', [0, 0, 0], [0.9, 1.5, 0.6], RED); pen.part(a, 'box', [0, 1.15, 0], [0.8, 0.8, 0.7], '#f0dcc0'); pen.part(a, 'cone', [0, 1.95, -0.1], [0.8, 1.1, 0.8], GOLD); pen.part(a, 'box', [0, 1.1, 0.5], [0.2, 0.3, 0.5], '#f0a890');
          pen.part(child(a, [0.5, 0.5, 0.2], 0, 0, -0.4 - bash * 1.2), 'box', [0.1, 0.6, 0], [0.16, 1.3, 0.16], WOOD);
          pen.part(b, 'box', [0, 0, 0], [0.9, 1.6, 0.6], '#3aa04a'); var jaw = child(b, [0, 1.0, 0.2], -0.2 - (1 - bash) * 0.4, 0, 0);
          pen.part(jaw, 'box', [0, 0.14, 0.8], [0.7, 0.34, 1.7], '#3aa04a'); pen.part(child(b, [0, 0.8, 0.2], 0.2 + (1 - bash) * 0.2, 0, 0), 'box', [0, 0, 0.7], [0.66, 0.26, 1.5], '#2c8a3e'); for (var s = -1; s <= 1; s += 2) pen.part(jaw, 'box', [s * 0.22, 0.42, 0.2], [0.22, 0.26, 0.22], '#fff');
        }
      };
    });

    /* Thirteen: a light under a door that is not a door, and now and then the
       shadow of two feet crossing it.  Knock, and they stop. */
    Rigs.register('edel_thirteen', function (spec, ctx) {
      var hum = caller('wd_edelweiss_gramophone', 7, 12, 0.24);
      return {
        radius: 14,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 40) return;
          hum(ctx, spec.p, t);
          var c = (t * 0.17) % 1, x = c < 0.34 ? lerp(-3.4, 0.2, c / 0.34) : (c < 0.72 ? 0.2 : lerp(0.2, 3.4, (c - 0.72) / 0.28)), walk = c < 0.34 || c >= 0.72, f = frame(spec.p, 0, 1);
          for (var s = -1; s <= 1; s += 2) { var q = x + s * (0.42 + (walk ? Math.sin(t * 6 + s) * 0.14 : 0)); if (Math.abs(q) < 2.4) pen.part(f, 'box', [q, 0.18, 0.03], [0.6, 0.26, 0.06], INK); }
        }
      };
    });

    /* The carillon's works: the pinned drum going round, wheels in wheels. */
    Rigs.register('edel_works', function (spec, ctx) {
      var tick = caller('wd_edelweiss_tick', 1, 22, 0.35);
      return {
        radius: 16,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 80) return;
          tick(ctx, spec.p, t);
          var f = frame(spec.p, 0, 1), a = t * 0.5, d = child(f, [0, 0, 0], a, 0, 0);
          pen.part(d, 'cyl', [0, 0, 0], [3.6, 11.0, 3.6], '#c88a4a', { rz: Math.PI / 2 });
          for (var i = 0; i < 30; i++) { var p = i * 2.4; pen.part(child(d, [-5 + (i * 7 % 11), 0, 0], p, 0, 0), 'box', [0, 1.9, 0], [0.16, 0.5, 0.16], GOLD, { m: 'metal' }); }
          [[6.0, 3.4, 0, 1], [6.0, 2.2, 2.6, -1.55], [-6.0, 2.8, 0, 1], [-6.0, 2.0, -2.2, -1.4]].forEach(function (g) { pen.part(child(f, [g[0] * 0.93, g[2] ? 1.0 : 0, g[2]], 0, Math.PI / 2, 0), 'cog', [0, 0, 0], [g[1], g[1], 0.5], g[1] > 2.5 ? GOLD : '#d8a040', { m: 'metal', rz: a * g[3] * 2 }); });
          // the weight on its chain, and the fly that keeps it all in time
          pen.part(f, 'box', [4.2, 3.2, 2.4], [0.1, 5.0, 0.1], INK); pen.part(child(f, [-4.2, 3.0, 2.0], 0, t * 5, 0), 'box', [0, 0, 0], [2.6, 0.9, 0.1], WOOD);
        }
      };
    });

    Rigs.register('edel_owl', function (spec, ctx) {
      var look = 0, hoot = caller('wd_edelweiss_hoot', 17, 40, 0.4);
      return {
        radius: 8, blocks: true,
        update: function (dt) { var q = nearest(ctx, spec.p, 30), want = q ? Math.atan2(q.pos[0] - spec.p[0], q.pos[2] - spec.p[2]) : Math.sin(Rigs.clock() * 0.2) * 1.4; var d = Math.atan2(Math.sin(want - look), Math.cos(want - look)); look += clamp(d, -dt * 5, dt * 5); },
        draw: function (pen, t) {
          if (pen.away(spec.p) > 70) return;
          hoot(ctx, spec.p, t);
          var f = frame(spec.p, 0, 1), blink = (t % 4.3) < 0.16 ? 0.1 : 1;
          pen.part(f, 'box', [0, 0.95, 0], [1.2, 1.7, 1.0], '#8a6a4a'); pen.part(f, 'box', [0, 0.9, 0.5], [0.8, 1.3, 0.08], '#e0c8a0');
          var h = child(f, [0, 2.1, 0], 0, look, 0);
          pen.part(h, 'box', [0, 0, 0], [1.3, 0.95, 1.05], '#8a6a4a'); pen.part(h, 'box', [0, 0, 0.5], [1.0, 0.7, 0.1], '#f0e0c0'); pen.part(h, 'box', [0, -0.12, 0.62], [0.18, 0.3, 0.2], '#f0a030');
          for (var s = -1; s <= 1; s += 2) { pen.part(h, 'box', [s * 0.28, 0.1, 0.57], [0.34, 0.34 * blink, 0.06], '#ffc830', { m: 'neon' }); pen.part(h, 'box', [s * 0.28, 0.1, 0.61], [0.14, 0.18 * blink, 0.06], INK); pen.part(h, 'box', [s * 0.46, 0.62, 0], [0.24, 0.4, 0.24], '#6a4e34'); }
        }
      };
    });

    // -------------------------------------------------------------- underneath
    /* The furnace: two pistons for the pump, breath through the grate. */
    Rigs.register('edel_furnace', function (spec, ctx) {
      var huff = caller('wd_edelweiss_huff', 1.9, 30, 0.35);
      return {
        radius: 20,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 90) return;
          huff(ctx, spec.p, t);
          var g = spec.pts[0], k = 0.75 + 0.25 * Math.sin(t * 3.3);
          pen.part(frame(g, 0, 1), 'sph', [0.4, 0, 0], [1.6, 4.0 * k, 4.4 * k], '#ff8a3a', { m: 'neon', a: 0.16 });
          for (var i = 0; i < 2; i++) {
            var f = frame([spec.p[0] + 5.2, 0, spec.p[2] - 5.6 - i * 2.2], 0, 1), y = Math.sin(t * 1.65 + i * Math.PI) * 1.1;
            pen.part(f, 'cyl', [0, 1.5, 0], [1.6, 3.0, 1.6], '#5e586e', { m: 'metal' }); pen.part(f, 'cyl', [0, 4.2 + y, 0], [0.44, 3.4, 0.44], '#d8dce8', { m: 'metal' }); pen.part(f, 'box', [0, 5.9 + y, 0], [1.3, 0.5, 1.3], RED);
            pen.part(child(f, [0, 8.6, 0], 0, 0, t * 1.65 + i * Math.PI), 'cog', [0, 0, 0.2], [2.6, 2.6, 0.5], GOLD, { m: 'metal' });
          }
          for (i = 0; i < 4; i++) { var u = (t * 0.5 + i * 0.25) % 1; pen.part(frame([g[0] + u * 1.6, g[1] + 2 + u * 3, g[2] + Math.sin(i * 3) * 1.2], 0, 1), 'box', [0, 0, 0], [0.12, 0.12, 0.12], '#ffb040', { m: 'neon', a: 1 - u }); }
        }
      };
    });

    /* The board of bells: a room wants something.  Thirteen wants something
       more often than the others. */
    Rigs.register('edel_bells', function (spec, ctx) {
      var ting = caller('wd_edelweiss_ting', 2.4, 22, 0.35);
      return {
        radius: 10,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 60) return;
          var slot = Math.floor(t / 5), who = hash(slot) < 0.45 ? 6 : Math.floor(hash(slot + 7) * 10), c = t % 5, sw = c < 2.2 ? Math.sin(t * 24) * (1 - c / 2.2) * 0.7 : 0, all = shaking(t) > 0.5;
          for (var i = 0; i < 10; i++) {
            var x = -3.75 + (i % 5) * 1.88, y = i < 5 ? 0.75 : -0.85, k = all ? Math.sin(t * 21 + i) * 0.6 : (i === who ? sw : 0), f = child(frame(spec.p, 0, 1), [x, y, 0.16], 0, 0, k);
            pen.part(f, 'box', [0, 0.1, 0], [0.08, 0.4, 0.08], GOLD); pen.part(f, 'bell', [0, -0.3, 0.05], [0.56, 0.56, 0.56], GOLD, { m: 'metal' });
          }
          if (all || (c < 0.3 && who >= 0)) ting(ctx, spec.p, t);
        }
      };
    });

    /* Three who will not get out for an avalanche. */
    Rigs.register('edel_bathers', function (spec) {
      return {
        radius: 24,
        draw: function (pen, t) {
          spec.pts.forEach(function (p, i) {
            if (pen.away(p) > 70) return;
            var yaw = [Math.PI / 2, -Math.PI / 2, 0][i], f = frame([p[0], p[1] - 1.4 + Math.sin(t * 0.8 + i) * 0.05, p[2]], yaw, 1);
            person(pen, f, mix(pose('idle', t, i), { sit: 'ground', seat: 0, lean: -0.16, aimL: [1.9, 1.5, 0.3], aimR: [-1.9, 1.5, 0.3], nod: i === 1 ? 0.3 : -0.06, t: t,
              hat: function (pen2, top) { pen2.part(top, 'rbox', [0, 0.06, 0], [1.3, 0.3, 1.2], i === 1 ? '#fff' : '#ff8a7a'); } }));
          });
          for (i = 0; i < 5; i++) { var u = (t * 0.22 + i * 0.2) % 1, g = spec.p; pen.part(frame([g[0] + Math.sin(i * 2.4) * 7, 0.98, g[2] + Math.cos(i * 1.7) * 5], 0, 1), 'torus', [0, 0, 0], [1 + u * 5, 0.06, 1 + u * 5], '#e8ffff', { a: 0.5 * (1 - u) }); }
        }
      };
      var i;
    });

    Rigs.register('edel_spout', function (spec, ctx) {
      var run = caller('wd_edelweiss_water', 2.3, 34, 0.4);
      return {
        radius: 20,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 90) return;
          run(ctx, spec.p, t);
          var a = spec.p, b = spec.pts[0];
          for (var i = 0; i < 12; i++) { var u = (t * 1.5 + i / 12) % 1, y = a[1] - u * u * (a[1] - b[1]); pen.part(frame([a[0] + Math.sin(i * 5) * 0.16, y, lerp(a[2], b[2], Math.sqrt(u))], 0, 1), 'box', [0, 0, 0], [0.9, 0.7 + u * 0.7, 0.34], i % 2 ? '#aef4f4' : '#e8ffff', { m: 'glass', a: 0.6 }); }
          for (i = 0; i < 4; i++) { u = (t * 0.9 + i / 4) % 1; pen.part(frame(b, 0, 1), 'torus', [0, 0.05, 0], [0.6 + u * 4, 0.08, 0.6 + u * 4], '#fff', { a: 0.6 * (1 - u) }); }
        }
      };
    });

    Rigs.register('edel_mangle', function (spec) {
      return {
        radius: 8,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 50) return;
          var f = frame(spec.p, 0, 1), a = t * 1.4;
          [0, 1.05].forEach(function (y, i) { pen.part(child(f, [0, y - 0.4, 0.9], i ? a : -a, 0, 0), 'cyl', [0, 0, 0], [0.9, 4.3, 0.9], i ? '#fff8ea' : '#e8dcc8', { rz: Math.PI / 2 }); pen.part(child(f, [0, y - 0.4, 0.9], i ? a : -a, 0, 0), 'box', [0, 0.45, 0], [4.2, 0.06, 0.2], HONEY); });
          var w = child(f, [2.7, 0.2, 0.9], a, 0, 0); pen.part(w, 'torus', [0, 0, 0], [2.6, 0.5, 2.6], RED, { rz: Math.PI / 2 }); pen.part(w, 'box', [0.3, 1.0, 0], [0.7, 0.2, 0.2], HONEY);
          pen.part(f, 'box', [0, 0.12 - 0.1, 1.9 + Math.sin(t) * 0.05], [3.4, 0.1, 2.2], '#fbfcff');
        }
      };
    });

    // -------------------------------------------------------------- out of doors
    /* A stone sent down the ice, two of them sweeping ahead of it as if it
       mattered, the skip in the house with an opinion. */
    Rigs.register('edel_curlers', function (spec, ctx) {
      var clack = caller('wd_edelweiss_stone', 8, 60, 0.4), tam = function (pen, top) { pen.part(top, 'cyl', [0, 0.06, 0], [1.9, 0.3, 1.9], RED); pen.part(top, 'sph', [0, 0.28, 0], [0.5, 0.4, 0.5], CREAM); };
      function stone(pen, p, c, yaw) { var f = frame(p, yaw, 1); pen.part(f, 'cyl', [0, 0.35, 0], [1.3, 0.7, 1.3], '#8a90a4'); pen.part(f, 'cyl', [0, 0.72, 0], [1.1, 0.1, 1.1], c); pen.part(f, 'box', [0, 0.95, 0], [0.2, 0.3, 0.9], c); }
      return {
        radius: 40,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 190) return;
          var a = spec.pts[1], b = spec.pts[0], c = t % 13, u = c < 1.4 ? 0 : 1 - Math.pow(1 - clamp((c - 1.4) / 7.4, 0, 1), 1.9), n = Math.floor(t / 13);
          var z = lerp(a[2] - 1.2, b[2] + 1.6 * Math.sin(n * 2.1), u), x = a[0] + Math.sin(u * 2.2) * 0.9 * (n % 2 ? 1 : -1);
          stone(pen, [x, a[1], z], n % 2 ? GOLD : RED, u * 5);
          for (var k = 0; k < 4; k++) stone(pen, [b[0] - 1.8 + hash(k + n * 3) * 3.6, b[1], b[2] - 2 + hash(k * 7 + n) * 4], k % 2 ? GOLD : RED, k);
          // whoever threw it, down on one knee until it is well away
          var lunge = smooth((3.4 - c) / 1.2), f0 = frame([a[0], a[1], a[2] + 1.2], Math.PI, 1);
          person(pen, f0, mix(pose('idle', t, 1), lunge > 0.05 ? { bob: -1.0 * lunge, lk: 1.5 * lunge, ll: -1.3 * lunge, rl: 0.9 * lunge, rk: 0.3 * lunge, lean: 0.5 * lunge, aimR: [-0.3, 0.2 * lunge + 0.4, 1.8], nod: -0.4 * lunge } : pose('wave', t, -1), { hat: tam, kit: [{ k: 'scarf', c: PINE }], t: t }));
          for (var s = -1; s <= 1; s += 2) {
            var go = c > 1.6 && c < 8.6, sw = go ? Math.sin(t * 15 + s) : 0, run = go ? Math.sin(t * 9 + s) * 0.5 : 0;
            var f = frame([x + s * 1.9, a[1], z - 2.4 - (s > 0 ? 0.5 : 0)], s > 0 ? -2.3 : 2.3, 1);
            var fr = person(pen, f, { ll: run, rl: -run, lean: 0.42, nod: 0.3, aimL: grip(1, 0.3 + sw * 0.3, 1.0, 0.42), aimR: grip(-1, -0.2 + sw * 0.3, 1.5, 0.42), hat: tam, kit: [{ k: 'scarf', c: s > 0 ? RED : GOLD }], t: t });
            if (fr) W.pole(pen, fr.hand.r.p, fr.hand.l.p, a[1], 'broom');
          }
          person(pen, frame([b[0] + 0.4, b[1], b[2] - 3.6], 0, 1), mix(pose('idle', t, 4), c > 8.6 ? pose('cheer', t, 2) : { aimR: [-0.9, 2.6, 1.0], aimL: [1.6, 1.9 + Math.sin(t * 6) * 0.3, 0.8] }, { hat: 'tophat', hatColour: INK, kit: [{ k: 'scarf', c: RED }], t: t }));
          if (c > 8.4 && c < 8.7) clack(ctx, b, t);
        }
      };
    });

    /* Skaters in a figure of eight.  One of them is learning. */
    Rigs.register('edel_skaters', function (spec) {
      var looks = [{ hat: 'beanie', hatColour: RED, kit: [{ k: 'scarf', c: CREAM }] }, { hat: HATS.cloche, hatColour: PINE, band: GOLD, wear: [skirt('#3a78d8', 2.9, 1.6)] }, { hat: 'tophat', hatColour: INK, wear: [WEAR.windscarf(RED)] },
                   { hat: 'beanie', hatColour: GOLD, wear: [skirt(RED, 2.9, 1.6)] }, { hat: 'bowler', hatColour: DARK, kit: [{ k: 'scarf', c: '#3a78d8' }] }];
      return {
        radius: 40,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 200) return;
          for (var i = 0; i < spec.n; i++) {
            var v = 0.42 - (i === 4 ? 0.14 : i * 0.02), a = t * v + i * 1.26, x = Math.sin(a * 2) * spec.rx * 0.5 + Math.sin(a) * 1.5, z = Math.sin(a) * spec.rz, dx = Math.cos(a * 2) * spec.rx, dz = Math.cos(a) * spec.rz;
            var yaw = Math.atan2(dx, dz), lean = clamp(Math.sin(a * 2) * 0.3, -0.3, 0.3), push = Math.sin(t * 2.6 + i);
            var down = i === 4 ? smooth(Math.sin(t * 0.5) * 6 - 4.6) : 0, f = child(frame([spec.p[0] + x, spec.p[1], spec.p[2] + z], yaw + down * t * 2, 1), [0, 0.16, 0], 0, 0, lean * (1 - down));
            var o = down > 0.5 ? { sit: 'ground', seat: 0, aimL: [2.0, 2.4 + Math.sin(t * 9) * 0.4, 0.6], aimR: [-2.0, 2.4 + Math.cos(t * 9) * 0.4, 0.6], lean: -0.1 } :
              (i === 4 ? { ll: push * 0.3, rl: -push * 0.3, aimL: [2.3, 1.6 + Math.sin(t * 8) * 0.5, 0.4], aimR: [-2.3, 1.6 + Math.cos(t * 7) * 0.5, 0.4], lean: 0.2 + Math.sin(t * 5) * 0.16 } :
               { ll: Math.max(0, push) * 0.9, rl: Math.max(0, -push) * 0.9, spread: 0.1, la: 0.5, ra: 0.5, lean: 0.24, nod: -0.16 });
            var fr = person(pen, f, mix(o, looks[i % 5], { t: t }));
            if (fr && pen.near) ['l', 'r'].forEach(function (s) { pen.part(frame(fr.foot[s].p, yaw, 1), 'box', [0, -0.24, 0.1], [0.12, 0.16, 1.5], '#d8e4f4', { m: 'metal' }); });
          }
        }
      };
    });

    /* The sleigh: round the snow garden behind a grey horse, bells on. */
    Rigs.register('edel_sleigh', function (spec, ctx) {
      var path = spec.path, len = W.pathLength(path), horse = null, st = null, jingle = caller('wd_edelweiss_sleighbells', 2.6, 60, 0.35), last = 0;
      function at(d) { return along(path, (((d % len) + len) % len) / len); }
      function eased(d) { var a = at(d - 2.4), b = at(d), c = at(d + 2.4); return [(a[0] + b[0] + c[0]) / 3, b[1], (a[2] + b[2] + c[2]) / 3]; }
      return {
        radius: 70,
        update: function (dt, t) {
          var F2 = global.Fauna; if (!F2) return;
          if (!horse) { horse = F2.quad('horse', 21, { coat: '#d8d2c8', tack: true }); st = F2.state(eased(t * spec.speed), 0, 3); }
          last = t; F2.drive(horse, st, eased(t * spec.speed), dt, t, {});
        },
        draw: function (pen, t) {
          var d = t * spec.speed, p = eased(d);
          if (pen.away(p) > 320) return;
          if (horse) global.Fauna.draw(pen, horse, st, t, global.Fauna.lod(pen, p));
          var q = eased(d - 7.6), w = eased(d - 6.0), yaw = Math.atan2(w[0] - q[0], w[2] - q[2]), f = frame([q[0], q[1], q[2]], yaw, 1);
          jingle(ctx, p, t);
          for (var s = -1; s <= 1; s += 2) {
            pen.part(f, 'box', [s * 1.4, 0.2, 0], [0.22, 0.3, 5.6], GOLD); pen.part(f, 'box', [s * 1.4, 0.8, 2.9], [0.22, 1.5, 0.3], GOLD, { rx: 0.5 }); pen.part(f, 'box', [s * 1.4, 0.75, -1.4], [0.18, 1.0, 0.18], GOLD); pen.part(f, 'box', [s * 1.4, 0.75, 1.2], [0.18, 1.0, 0.18], GOLD);
            pen.part(f, 'box', [s * 1.7, 2.1, 0], [0.24, 1.8, 4.2], RED); pen.part(f, 'box', [s * 1.72, 2.5, 0], [0.24, 0.2, 4.0], GOLD); pen.part(f, 'box', [s * 1.2, 1.9, 5.6], [0.14, 0.14, 6.4], WOOD); pen.part(f, 'box', [s * 1.8, 3.4, 2.0], [0.5, 0.7, 0.5], '#ffc060', { m: 'neon' });
          }
          pen.part(f, 'box', [0, 1.3, 0], [3.3, 0.3, 4.4], DARK); pen.part(f, 'box', [0, 2.6, -2.1], [3.5, 2.6, 0.4], RED); pen.part(f, 'box', [0, 2.0, 2.2], [3.4, 1.5, 0.3], RED); pen.part(f, 'box', [0, 2.0, -1.1], [3.0, 1.2, 1.5], PINE); pen.part(f, 'box', [0, 2.8, 1.1], [3.0, 0.3, 1.0], WOOD);
          person(pen, child(f, [0, 1.9, 1.0], 0, 0, 0), { sit: 'chair', seat: 1.0, aimL: [0.5, 1.2, 1.5], aimR: [-0.5, 1.2, 1.5], hat: 'tophat', hatColour: INK, kit: [{ k: 'scarf', c: RED }], t: t });
          [-0.8, 0.8].forEach(function (x, i) { person(pen, child(f, [x, 1.5, -1.3], 0, 0, 0), mix(pose('idle', t, i), i ? pose('wave', t, 1) : {}, { sit: 'chair', seat: 1.1, hat: i ? HATS.cloche : 'beanie', hatColour: i ? BLUE : GOLD, t: t })); });
          pen.part(f, 'box', [0, 2.9, -0.3], [3.1, 0.3, 1.8], '#8a5a9a', { rx: 0.16, dec: 'edel_quilt', dw: 1 });
        }
      };
    });

    /* The funicular: two cars on one cable, one up, one down; stepped inside
       to suit the hill.  They stop dead, lamps swinging, when it moves. */
    Rigs.register('edel_cars', function (spec, ctx) {
      var oz = spec.p[2] + 2.0, lo = [spec.low[0], spec.low[1] + oz], hi = [spec.high[0], spec.high[1] + oz], dock = [spec.dock[0], spec.dock[1] + oz], bell = caller('wd_edelweiss_tram', 20, 60, 0.4), held = 0;
      var slope = Math.atan2(hi[0] - lo[0], lo[1] - hi[1]), run = Math.hypot(hi[0] - lo[0], hi[1] - lo[1]), flat = dock[1] - lo[1];
      function place(d) { return d < flat ? [lerp(dock[0], lo[0], d / flat), dock[1] - d, 0] : [lerp(lo[0], hi[0], (d - flat) / run), lerp(lo[1], hi[1], (d - flat) / run), slope]; }
      function car(pen, d, c, t, k) {
        var q = place(d), f = frame([spec.p[0], q[0], q[1]], 0, 1), tilt = clamp(d / flat, 0, 1) * slope;
        if (pen.away(f.p) > 620) return;
        pen.part(child(f, [0, 0.4, 0], tilt, 0, 0), 'box', [0, 0, 0], [6.4, 0.7, 15.0], INK);
        for (var i = -1; i <= 1; i++) {
          var y = -Math.tan(tilt) * i * 4.7, sw = Math.sin(t * 2 + i) * (0.05 + k * 0.5);
          pen.part(f, 'box', [0, 2.4 + y, i * 4.7], [6.6, 2.4, 4.6], c); pen.part(f, 'box', [0, 4.9 + y, i * 4.7], [6.3, 2.6, 4.3], '#ffcf80', { m: 'neon', a: 0.34 });
          for (var s = -1; s <= 1; s += 2) { pen.part(f, 'box', [s * 3.1, 4.9 + y, i * 4.7 - 2.1], [0.4, 2.7, 0.4], CREAM); pen.part(f, 'box', [s * 3.1, 4.9 + y, i * 4.7 + 2.1], [0.4, 2.7, 0.4], CREAM); }
          pen.part(f, 'box', [0, 6.5 + y, i * 4.7], [7.0, 0.6, 5.0], CREAM); pen.part(f, 'box', [0, 6.95 + y, i * 4.7], [6.4, 0.34, 4.5], SNOW);
          pen.part(child(f, [0, 6.2 + y, i * 4.7], sw, 0, 0), 'box', [0, -0.6, 0], [0.7, 0.9, 0.7], '#ffb040', { m: 'neon' });
          if (pen.near) person(pen, child(f, [1.2 * i, 2.5 + y, i * 4.7], 0, 1.4 * i + 1, 0), mix(pose('idle', t, i), { hat: i ? 'bowler' : 'peaked', hatColour: i ? DARK : BLUE, t: t }));
        }
      }
      return {
        radius: 420,
        update: function (dt, t) { if (shaking(t) > 0.15) held += dt; },
        draw: function (pen, t) {
          var T2 = 52, c = (((t - held) % (T2 * 2)) + T2 * 2) % (T2 * 2), total = flat + run, u = c < T2 ? smooth((c - 12) / (T2 - 12)) : 1 - smooth((c - T2 - 12) / (T2 - 12)), k = shaking(t);
          car(pen, u * total, RED, t, k); car(pen, (1 - u) * total, PINE, t, k);
          if (u < 0.01 || u > 0.99) bell(ctx, spec.p, t);
          pen.rod([spec.p[0], lo[0] + 0.9, lo[1]], [spec.p[0], hi[0] + 0.9, hi[1]], 0.16, '#4a4a5a');
        }
      };
    });

    /* The ski jumper: down the run, off the lip, a very long time in the air. */
    Rigs.register('edel_jumper', function (spec) {
      var P2 = spec.pts;
      return {
        radius: 1e4,
        draw: function (pen, t) {
          if (pen.away(P2[2]) > 560) return;
          for (var n = 0; n < 2; n++) {
            var c = (t + n * 7) % 14, p, pitch = 0, o;
            if (c < 2.2) { var k = c / 2.2; k *= k; p = [lerp(P2[0][0], P2[1][0], k), lerp(P2[0][1], P2[1][1], k), lerp(P2[0][2], P2[1][2], k)]; pitch = 0.6; o = { bob: -0.7, ll: -0.8, rl: -0.8, lk: 1.4, rk: 1.4, lean: 1.0, la: 0.9, ra: 0.9, nod: -0.8 }; }
            else if (c < 6.0) { var u = (c - 2.2) / 3.8; p = [lerp(P2[1][0], P2[3][0], u), lerp(P2[1][1], P2[3][1], u) + Math.sin(u * Math.PI) * 15, lerp(P2[1][2], P2[3][2], u)]; pitch = lerp(0.2, 0.55, u); o = { lean: 0.9, la: 0.3 + Math.sin(t * 9) * 0.08, ra: 0.3, ll: 0.1, rl: 0.1, nod: -0.7 }; }
            else if (c < 8.4) { u = (c - 6) / 2.4; p = [lerp(P2[3][0], P2[4][0], u), lerp(P2[3][1], P2[4][1], u), lerp(P2[3][2], P2[4][2], u)]; pitch = 0.4 * (1 - u); o = mix({ bob: -0.5, ll: -0.6, rl: 0.3, lk: 1.0, rk: 0.8 }, pose('cheer', t, n)); }
            else continue;
            var f = child(frame(p, 0, 1.9), [0, 0, 0], pitch, 0, 0);
            person(pen, f, mix(o, { hat: 'beanie', hatColour: n ? GOLD : RED, wear: [WEAR.windscarf(n ? BLUE : RED)], t: t }));
            for (var s = -1; s <= 1; s += 2) pen.part(f, 'box', [s * 0.6, -0.06, 0.6], [0.5, 0.12, 7.0], n ? '#3a78d8' : GOLD, { ry: c > 2.2 && c < 6 ? s * 0.2 : 0 });
          }
        }
      };
    });

    /* A thread of water still finding its way down through the ice. */
    Rigs.register('edel_falls', function (spec, ctx) {
      var drip = caller('wd_edelweiss_drip', 3.1, 40, 0.35);
      return {
        radius: 50,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 200) return;
          drip(ctx, spec.p, t);
          for (var i = 0; i < 16; i++) {
            var u = (t * (0.34 + hash(i) * 0.2) + hash(i + 4)) % 1, x = (hash(i + 8) - 0.5) * spec.w;
            pen.part(frame([spec.p[0] + x, spec.p[1] + spec.h * (1 - u), spec.p[2] + 1.0], 0, 1), 'box', [0, 0, 0], [0.24, 2.6, 0.14], '#e8fbff', { a: 0.6 });
            var g = Math.sin(t * 2.2 + i * 1.9); if (g > 0.6) pen.part(frame([spec.p[0] + (hash(i + 20) - 0.5) * spec.w, spec.p[1] + hash(i + 30) * spec.h, spec.p[2] + 1.2], 0, 1), 'sparkle', [0, 0, 0], [1.5 * g, 1.5 * g, 0.2], '#fff', { m: 'neon' });
          }
        }
      };
    });

    /* Somebody large, asleep in a block of ice: breathing, very slowly.
       Stand close and an eye opens, and follows you. */
    Rigs.register('edel_yeti', function (spec, ctx) {
      var open = 0, look = 0, snore = caller('wd_edelweiss_snore', 5.6, 24, 0.5);
      return {
        radius: 20, blocks: true,
        update: function (dt) { var q = nearest(ctx, spec.p, 12); open += ((q || shaking(Rigs.clock()) > 0.4 ? 1 : 0) - open) * Math.min(1, dt * 1.6); if (q) look += (clamp((q.pos[2] - spec.p[2]) * 0.09, -0.5, 0.5) - look) * Math.min(1, dt * 3); },
        draw: function (pen, t) {
          if (pen.away(spec.p) > 90) return;
          if (open < 0.3) snore(ctx, spec.p, t);
          var f = frame(spec.p, -Math.PI / 2, 1), b = Math.sin(t * 1.12) * 0.12, F2 = '#e8f0ff', F3 = '#c8d8f4', S2 = '#6a9ad8';
          pen.part(f, 'box', [0, 3.2 + b, -0.6], [5.4, 6.0 + b, 3.6], F2); pen.part(f, 'box', [0, 2.6, 1.3], [3.8, 3.8, 0.5], F3);
          for (var s = -1; s <= 1; s += 2) { pen.part(f, 'box', [s * 2.0, 0.9, 1.6], [1.7, 1.8, 2.8], F2); pen.part(f, 'box', [s * 2.0, 0.6, 3.1], [1.7, 1.2, 0.5], S2); pen.part(child(f, [s * 2.7, 5.2, 0], -0.75, 0, s * 0.25), 'box', [0, -1.7, 0], [1.4, 4.0, 1.5], F2); pen.part(f, 'box', [s * 1.3, 2.6, 2.3], [1.3, 1.1, 1.0], S2); }
          var h = child(f, [0, 7.6 + b, 0.5], 0.2 - open * 0.25, 0, 0.12 * (1 - open));
          pen.part(h, 'box', [0, 0, 0], [3.6, 3.2, 3.0], F2); pen.part(h, 'box', [0, -0.3, 1.5], [2.5, 2.0, 0.3], S2); pen.part(h, 'box', [0, 1.75, 0], [1.6, 0.7, 1.6], F2); pen.part(h, 'box', [0, -0.95, 1.7], [1.3, 0.3, 0.14], '#2a3a6a');
          for (s = -1; s <= 1; s += 2) { var o = s < 0 ? open : Math.max(0, open * 1.6 - 0.6); pen.part(h, 'box', [s * 0.62, 0.16, 1.7], [0.7, 0.08 + 0.6 * o, 0.1], o > 0.1 ? '#fff' : '#2a3a6a'); if (o > 0.25) pen.part(h, 'box', [s * 0.62 - look * 0.5, 0.16, 1.77], [0.28, 0.34 * o, 0.1], INK); pen.part(h, 'box', [s * 0.42, -0.72, 1.74], [0.24, 0.34, 0.12], '#fff'); }
        }
      };
    });

    Rigs.register('edel_shoveller', function (spec) {
      return {
        radius: 14,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 150) return;
          var c = (t % 3) / 3, dig = smooth(c / 0.35) * smooth((1 - c) / 0.3), f = frame(spec.p, spec.yaw, 1);
          var fr = person(pen, f, mix(pose('idle', t, 2), W.ROLES.porter, { lean: 0.15 + 0.35 * (1 - dig), nod: 0.3, twist: -0.7 * dig, aimR: grip(-1, 0.1, 1.5, 0.3), aimL: grip(1, 0.5, 0.7 + dig * 0.9, 0.3), t: t }));
          if (fr) shovel(pen, fr, c > 0.25 && c < 0.6);
          for (var i = 0; i < 6; i++) { var u = clamp((c - 0.5) * 2.4 - i * 0.05, 0, 1); if (u > 0 && u < 1) pen.part(f, 'box', [-2.4 - u * 3 - i * 0.2, 3.4 + u * 3 - u * u * 6.4, 1.4 - u], [0.4, 0.34, 0.4], SNOW); }
          for (i = 0; i < 4; i++) pen.part(f, 'box', [-5.6 + (i % 2) * 1.2, 0.5 + Math.floor(i / 2) * 0.7, 0.6 + i * 0.3], [2.4 - i * 0.3, 1.0, 2.0], i % 2 ? SNOW : COOL);
        }
      };
    });
    /* A snow shovel through both hands. */
    function shovel(pen, fr, full) {
      var a = fr.hand.r.p, b = fr.hand.l.p, d = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], l = Math.hypot(d[0], d[1], d[2]) || 1;
      var e = [b[0] + d[0] / l * 2.2, b[1] + d[1] / l * 2.2, b[2] + d[2] / l * 2.2];
      pen.rod([a[0] - d[0] / l * 0.5, a[1] - d[1] / l * 0.5, a[2] - d[2] / l * 0.5], e, 0.14, HONEY);
      var g = frame(e, Math.atan2(d[0], d[2]), 1); pen.part(g, 'box', [0, 0, 0.5], [1.5, 0.12, 1.5], '#9ab0cc', { m: 'metal' }); if (full) pen.part(g, 'box', [0, 0.4, 0.5], [1.3, 0.7, 1.3], SNOW);
    }

    /* The chapel's bell.  It is rung by whoever has hold of the rope; left
       alone it says the hour once in a while. */
    var RUNG = { at: -1e9 };
    Rigs.register('edel_bell', function (spec, ctx) {
      var toll = caller('wd_edelweiss_bell', 1.5, 220, 0.6);
      return {
        radius: 30,
        draw: function (pen, t) {
          var c = Math.min(t - RUNG.at, t % 95), go = c >= 0 && c < 6.4 ? Math.min(1, (6.4 - c) / 3) : 0, a = Math.sin(t * TAU / 1.6) * 0.8 * go, f = child(frame(spec.p, Math.PI / 2, 1), [0, 1.6, 0], 0, 0, a);
          pen.part(f, 'box', [0, 0, 0], [3.2, 0.4, 0.4], DARK); pen.part(f, 'bell', [0, -1.5, 0], [2.6, 2.6, 2.6], GOLD, { m: 'metal' }); pen.part(f, 'sph', [-a * 0.6, -2.7, 0], [0.6, 0.6, 0.6], DARK);
          if (go > 0.3 && Math.abs(a) > 0.55 * go) toll(ctx, spec.p, t);
        }
      };
    });

    /* Ibex on the crags, looking down on all this. */
    Rigs.register('edel_ibex', function (spec) {
      return {
        radius: 80, blocks: true,
        draw: function (pen, t) {
          spec.pts.forEach(function (p, i) {
            if (pen.away(p) > 260) return;
            var hop = Math.max(0, Math.sin(t * 0.37 + i * 2)) > 0.96 ? Math.abs(Math.sin(t * 7)) * 0.7 : 0, f = frame([p[0], p[1] + hop, p[2]], 0.5 - i * 0.6, 1.1), c = ['#8a6a4e', '#7a5a42', '#96765a'][i % 3];
            pen.part(f, 'box', [0, 2.5, 0], [1.3, 1.5, 3.0], c); pen.part(f, 'box', [0, 2.0, 0], [1.2, 0.6, 2.8], '#e8dcc8');
            for (var k = 0; k < 4; k++) pen.part(f, 'box', [(k % 2 ? 1 : -1) * 0.42, 0.95, k < 2 ? 1.15 : -1.15], [0.34, 1.9, 0.36], '#4a3424');
            var h = child(f, [0, 3.5, 1.5], 0.1 + Math.max(0, Math.sin(t * 0.3 + i)) * 0.7, Math.sin(t * 0.5 + i) * 0.5, 0);
            pen.part(h, 'box', [0, 0, 0.1], [0.7, 1.3, 0.8], c); pen.part(h, 'box', [0, 0.75, 0.55], [0.66, 0.66, 1.1], c); pen.part(h, 'box', [0, 0.1, 0.8], [0.3, 0.7, 0.2], '#4a3424');
            for (var s = -1; s <= 1; s += 2) { pen.part(h, 'box', [s * 0.26, 1.5, 0.1], [0.26, 1.1, 0.4], '#c8b08a', { rx: -0.35 }); pen.part(h, 'box', [s * 0.34, 2.3, -0.5], [0.22, 1.0, 0.34], '#b89c74', { rx: -0.9 }); pen.part(h, 'box', [s * 0.4, 2.6, -1.3], [0.18, 0.8, 0.28], '#a88c64', { rx: -1.5 }); }
          });
        }
      };
    });

    /* Fireworks: over the valley now and then, somebody down there cannot
       wait; over the hotel when the year turns. */
    Rigs.register('edel_fireworks', function (spec, ctx) {
      var bang = caller('wd_edelweiss_firework', 0.5, 1e6, 0.5), cols = ['#ff5a4a', '#ffd23a', '#5ac8ff', '#ff8ad0', '#7aea8a', '#ffffff'];
      function shell(pen, p, age, seed, s, n) {
        if (age < 0 || age > 3.2) return;
        if (age < 0.8) { var u = age / 0.8; pen.part(frame([p[0], p[1] - 60 * s * (1 - u) * (1 - u), p[2]], 0, 1), 'box', [0, 0, 0], [0.9 * s, 3.4 * s, 0.9 * s], '#ffe0a0', { m: 'neon' }); return; }
        var k = (age - 0.8) / 2.4, r = 26 * s * (1 - Math.pow(1 - k, 3)), c = cols[seed % 6], c2 = cols[(seed * 3 + 1) % 6];
        for (var i = 0; i < n; i++) { var y = 1 - 2 * (i + 0.5) / n, q = Math.sqrt(1 - y * y), a = i * 2.4; if (k > 0.6 && (i + Math.floor(age * 16)) % 3) continue; pen.part(frame([p[0] + Math.cos(a) * q * r, p[1] + y * r - k * k * 11 * s, p[2] + Math.sin(a) * q * r], a, 1), 'box', [0, 0, 0], [1.3 * s * (1.1 - k), 1.3 * s * (1.1 - k), 1.3 * s * (1.1 - k)], i % 3 ? c : c2, { m: 'neon' }); }
      }
      return {
        radius: 1e5,
        draw: function (pen, t) {
          var c = t % 23; (spec.far || []).forEach(function (p, i) { shell(pen, p, c - 4 - i * 3.2, Math.floor(t / 23) + i, 0.8, 30); });
          var m = t - AV.midnight; if (m < 0 || m > 26) return;
          for (var i = 0; i < 16; i++) { var at = 0.3 + i * 1.35 + hash(i) * 0.5, p = spec.pts[i % spec.pts.length]; shell(pen, [p[0] + (hash(i + 3) - 0.5) * 50, p[1] + (hash(i + 6) - 0.5) * 30, p[2] + (hash(i + 9) - 0.5) * 40], m - at, i, 1, 54); if (m - at > 0.8 && m - at < 0.9) bang(ctx, p, t); }
        }
      };
    });

    /* The slide.  A crack runs across the shoulder of the mountain; the slab
       under it goes; and what comes down the couloir is a wall of powder with
       blocks as big as sheds turning over in front of it.  It breaks on the
       back of the hotel, pours down the lanes either side to the garden, and
       the roof lets go of all it was holding. */
    Rigs.register('edel_avalanche', function (spec) {
      var A = spec.top_p, B = spec.foot_p, tints = ['#ffffff', '#fff1ec', '#e8ebff', '#ffe6de'];
      function way(u) { var bend = Math.sin(u * 2.7) * 26; return [lerp(A[0], B[0], u) + bend, lerp(A[1], B[1], Math.pow(u, 0.82)), lerp(A[2], B[2], u)]; }
      return {
        radius: 1e5,
        draw: function (pen, t) {
          var w = t - AV.warn, W0 = AV.warns, i, u, p, s, on = t - AV.on;
          if (w < 0 || w > W0 + 13) return;
          var ox = B[0] + 6, oz = B[2] + 84;                      // (where the map is on the big one)
          // the crack
          if (w < W0) for (i = 0; i < 16; i++) { if (i > w * 14) break; pen.part(frame([A[0] - 70 + i * 9.4, A[1] + 14 + Math.sin(i * 2.3) * 7, A[2] + 46], 0, 1), 'box', [0, 0, 0], [11, 2.4 + w * 1.6, 3], '#4a4a8a', { rz: Math.sin(i * 1.9) * 0.5 }); }
          var s0 = clamp((w - 0.9) / (W0 - 0.9), 0, 1), front = Math.pow(s0, 1.55);
          if (w > 0.9 && w < W0 + 3) {
            for (i = 0; i < 46; i++) {                            // the blocks in front
              u = front - hash(i) * 0.1 * (0.4 + front); if (u < 0) continue;
              p = way(Math.min(1, u)); s = 4 + hash(i + 5) * 9;
              pen.part(frame([p[0] + (hash(i + 2) - 0.5) * (40 + front * 60), p[1] + 3 + Math.abs(Math.sin(t * 5 + i)) * 8, p[2] + 6], 0, 1), 'box', [0, 0, 0], [s, s * 0.8, s], tints[i % 4], { rx: t * (2 + hash(i) * 3), rz: t * 2 + i });
            }
            var fade = w > W0 ? 1 - (w - W0) / 3 : 1;
            for (i = 0; i < 64; i++) {                            // the cloud behind them
              u = front - hash(i + 40) * 0.42 * front; p = way(Math.max(0, Math.min(1, u))); s = (14 + hash(i + 60) * 26) * (0.5 + front * 0.9);
              pen.part(frame([p[0] + (hash(i + 50) - 0.5) * (30 + front * 90), p[1] + 5 + hash(i + 70) * 22 * (0.4 + front) + Math.sin(t * 2 + i) * 3, p[2]], 0, 1), 'sph', [0, 0, 0], [s, s * 0.8, s], tints[i % 4], { a: 0.86 * fade });
            }
          }
          if (on >= -0.4 && on < 11) {                            // it breaks on the house, and goes round
            var k = clamp((on + 0.4) / 1.2, 0, 1), thin = 1 - clamp((on - 2.5) / 8, 0, 1);
            for (i = 0; i < 46; i++) { s = (9 + hash(i) * 17) * (0.5 + k * 0.7); pen.part(frame([ox + (hash(i + 2) - 0.5) * 190, 16 + hash(i + 4) * 32 * k + on * 0.7, oz - 74 + hash(i + 6) * 36 * k], 0, 1), 'sph', [0, 0, 0], [s, s * 0.7, s], tints[i % 4], { a: 0.7 * thin }); }
            for (i = 0; i < 60; i++) {                            // down the lanes
              var side = i % 2 ? 1 : -1, lane = ox + (side > 0 ? 89.8 : -78.5), v = on / 3.1 - hash(i + 11) * 0.5; if (v < 0 || v > 1.25) continue;
              var z = lerp(-50, 74, Math.min(1, v)), y = z < 36 ? 13.5 : Math.max(0, 13.5 - (z - 36) * 0.52); s = (4 + hash(i + 13) * 8) * (v > 1 ? 1 - (v - 1) * 2.4 : 1);
              if (i % 3) pen.part(frame([lane + (hash(i + 17) - 0.5) * 14, y + s * 0.5 + hash(i + 19) * 6, oz + z], 0, 1), 'sph', [0, 0, 0], [s * 1.6, s * 1.2, s * 1.6], tints[i % 4], { a: 0.75 });
              else pen.part(frame([lane + (hash(i + 17) - 0.5) * 11, y + 2 + Math.abs(Math.sin(t * 7 + i)) * 4, oz + z + 3], 0, 1), 'box', [0, 0, 0], [s * 0.6, s * 0.5, s * 0.6], tints[i % 4], { rx: t * 6 + i, rz: t * 4 });
            }
            for (i = 0; i < 64; i++) {                            // off the roof
              var at = 0.5 + hash(i + 80) * 2.0, a = on - at; if (a < 0 || a > 2.4) continue;
              y = 55 - 31 * a * a; if (y < 13) continue; s = 1.6 + hash(i + 82) * 3.4;
              pen.part(frame([ox + (hash(i + 84) - 0.5) * 116, y, oz + (i % 4 ? 25.6 + a * 3 : -39 - a * 3)], 0, 1), 'box', [0, 0, 0], [s * 1.5, s * 0.7, s], tints[i % 4], { rx: a * 4 + i, rz: i });
            }
          }
        }
      };
    });
  }

  // ============================================================ the twist
  /* The avalanche, as it is seen: see app/game/worlds/area_rules/whodunit/
     edelweiss.py for what it does.  A crack; the whole house humming, plaster
     dust coming down, the cloud growing on the mountain behind; then white at
     every window, the lamps gone, the chandelier swinging; and when the dust
     settles, five doorways full of snow. */
  if (global.WdTwists) global.WdTwists.register('avalanche', function (api) {
    var SNOWS = ['#ffffff', '#fff1ec', '#e4e8fb', '#ffe6de'], LASTS = 30;
    var clock = function () { return global.Rigs ? global.Rigs.clock() : Date.now() / 1000; };
    var byKey = null, swept = {}, diggers = [], phase = '', dust = 0, spade = 0, left = null, leftAt = 0;
    var notes = [], chimed = 0, said = 0;
    function plugs() {
      var list = (api.extra() || {}).plugs || [];
      if (!byKey) { byKey = {}; list.forEach(function (q, i) { q.i = i; byKey[q.key] = q; }); }
      return list;
    }
    /* Is a point under a roof?  (the map's own rectangles, as they stand) */
    var ROOFS = [[-70, 70, -34, 20, 0, 82], [56, 84.6, -12, 20, 13, 34], [-56, 56, -34, 20, 0, 90], [-100, -66, -90, -64, 24, 46], [-47, -39, -64, -34, 24, 38],
                 [52, 104, -98, -58, -1, 31], [88, 96, -60, 2, -1, 12], [56, 100, 2, 10, -1, 12], [100, 121, -14, 14, -1, 34], [-20, 20, -60, -34, -1, 13],
                 [-5, 5, 20, 36, -1, 12], [-104, -87, -16, 18, 12, 30], [-88, -74, 70, 90, -1, 11], [-56, 56, 20, 28, 13, 26], [-112, -96, 50, 62, -1, 12]];
    function indoors(p) {
      var c = api.centre() || [0, 0, 0], x = p[0] - c[0], z = p[2] - c[2];
      for (var i = 0; i < ROOFS.length; i++) { var r = ROOFS[i]; if (x > r[0] && x < r[1] && z > r[2] && z < r[3] && p[1] > r[4] && p[1] < r[5]) return true; }
      return false;
    }
    function since() { return clock() - AV.on; }
    function snowAt(q) { return [q.p[0], q.p[1] + Math.min(4.5, q.h * 0.4), q.p[2]]; }

    return {
      text: { warn: 'THE MOUNTAIN IS MOVING', warnSub: 'Get inside -- and off the lanes either side of the hotel',
              on: 'AVALANCHE', onSub: 'Snow has filled five of the doorways. Hold E to dig one out',
              off: 'The porters have dug everybody out', colour: '#ffc8a0', chip: 'SNOWED IN',
              warnSound: 'wd_edelweiss_crack', onSound: 'wd_edelweiss_roar', offSound: 'wd_edelweiss_horn' },
      reset: function () {
        byKey = null; swept = {}; diggers = []; notes = []; phase = ''; left = null; AV.left = null; chimed = 0;
        AV.warn = AV.on = AV.off = -1e9;
      },
      warn: function (msg) { AV.warn = clock(); AV.warns = (msg && msg['in']) || 7; },
      start: function () { AV.on = clock(); if (AV.on - AV.warn > 20) AV.warn = AV.on - AV.warns; },
      end: function () { AV.off = clock(); diggers = []; },
      state: function (tw) {
        if (tw.l !== undefined) { left = tw.l; leftAt = clock(); }
        // (somebody who came in the middle of it has missed the crack)
        if (api.on() && clock() - AV.on > LASTS + 4) AV.on = clock() - Math.max(9, LASTS - api.left());
      },
      data: function (tw) { diggers = (tw && tw.d) || []; },
      hud: function () {
        if (!api.on()) return '';
        var shut = plugs().filter(function (q) { return api.solid(q.key) > 0.5; });
        if (!shut.length) return 'every way is clear again';
        return 'under snow: <b>' + shut.slice(0, 3).map(function (q) { return api.esc(q.label); }).join('</b>, <b>') + '</b>' + (shut.length > 3 ? ' and ' + (shut.length - 3) + ' more' : '');
      },
      message: function (msg) {
        var q, p = msg.id ? api.playerPos(msg.id) : null, mine = msg.id === api.client.myId;
        if (msg.what === 'swept') {
          swept[msg.id] = { at: clock(), secs: msg.secs || 2 };
          if (mine) { api.arena.banner('CARRIED OFF', 'The lanes are no place to be when it comes down', 'red', 2400); api.play('wd_edelweiss_swept', null, 1); }
          else if (p) api.play('wd_edelweiss_swept', p, 0.7);
        } else if (msg.what === 'dug') {
          plugs(); q = byKey && byKey[msg.key];
          if (!q) return;
          api.play('wd_edelweiss_dug', q.p, 1);
          api.burst(snowAt(q), { n: 34, colours: SNOWS, size: 0.9, speed: 9, up: 7, spread: q.w * 0.3, life: 1.3, floor: Math.min(4.5, q.h * 0.4) });
          api.puff(snowAt(q), { n: 10, colours: SNOWS, size: 2.2, spread: q.w * 0.35, a: 0.5 });
          if (mine) api.client.hud.toast('You have dug ' + api.esc(q.label) + ' out', 'good');
        } else if (msg.what === 'yodel') {
          if (!p) return;
          api.play('wd_edelweiss_yodel', p, 1);
          notes.push({ at: clock(), p: p.slice(), n: msg.n || 1, id: msg.id });
          if (mine && msg.n === 2) api.client.hud.toast('Something shifted, up there');
        } else if (msg.what === 'woken') {
          api.arena.banner('THE MOUNTAIN HEARD THAT', api.esc(api.nameOf(msg.id)) + ' could not leave it alone', 'red', 2600);
        } else if (msg.what === 'ring') {
          if (p) { api.play('wd_edelweiss_ring', p, 1); api.ring([p[0], p[1] + 4, p[2]], { to: 4, colour: '#ffe08a', life: 0.7 }); }
        } else if (msg.what === 'toll') {
          RUNG.at = clock();
        } else if (msg.what === 'pat') {
          if (p) { api.play('wd_edelweiss_woof', p, 0.6); api.burst([p[0], p[1] + 2.6, p[2]], { n: 7, colours: ['#ff6a7a', '#ff9aa8'], kind: 'heart', size: 0.7, speed: 2, up: 5, gravity: -1, drag: 1.2, spin: 2, life: 1.5, spread: 1.2 }); }
        }
      },
      step: function (dt, time) {
        var a = api.coming() ? clock() - AV.warn : -1, b = api.on() ? since() : 1e9, out = null, eye = api.eye();
        if (a >= 0) out = { dark: Math.sin(time * 17) * Math.sin(time * 6.1) > 0.72 ? 0.3 * a / AV.warns : 0 };
        if (b < 1e8) {
          out = { dark: b < 0.35 ? 0.75 : (b < 8 ? 0.62 - 0.3 * (b / 8) + (Math.sin(time * 29) * Math.sin(time * 11) > 0.6 ? -0.28 : 0) : 0.1) };
          if (b < 9 && eye && !indoors(eye)) {
            out.fog = Math.min(1, (9 - b) / 4); out.fogColor = [0.96, 0.92, 0.95]; out.fogFar = 26 + b * 9;
            out.veil = 'radial-gradient(ellipse at center, rgba(255,248,246,0.25) 0%, rgba(255,246,244,0.85) 100%)'; out.veilAlpha = Math.max(0, 0.9 - b / 5);
          }
          var me = swept[api.client.myId];
          if (me && clock() - me.at < me.secs + 0.5) { out.veil = 'radial-gradient(ellipse at center, rgba(255,255,255,0.35) 0%, rgba(255,250,248,0.96) 90%)'; out.veilAlpha = 0.95; }
        }
        return out;
      },
      jolt: function () {
        var k = shaking(clock()); if (k <= 0.01) return null;
        var t = api.now(), me = swept[api.client.myId], big = me && clock() - me.at < me.secs ? 1.7 : 1, h = k * k * 0.42 * big;
        return [Math.sin(t * 31) * h, Math.sin(t * 37 + 1) * h * 0.8, Math.cos(t * 29) * h, Math.sin(t * 23) * h * 0.035];
      },
      // (whoever was out in it is white from head to foot, and it melts slowly)
      avatarParts: function (player, parts) {
        var s = swept[player.id]; if (!s) return parts;
        var k = 1 - (clock() - s.at - s.secs) / 40;
        return k > 0.03 ? api.powder(player, parts, '#fbfcff', Math.min(1, k * 1.25)) : parts;
      },
      solids: { snow: { move: 'rise', secs: 1.15 } },
      /* The snow in a doorway: it bursts in from its own side, tumbling, and
         heaps up; when it is dug out it slumps and is gone. */
      solid: function (renderer, s) {
        if (s.group !== 'snow' || s.k >= 0.998) return false;
        if (s.k <= 0.004) return true;
        plugs(); var q = byKey[s.key]; if (!q) return false;
        var across = q.axis === 'x' ? 2 : 0;
        for (var i = 0; i < s.parts.length; i++) {
          var part = s.parts[i], h = api.hash(i * 1.7 + q.i), p = part.p.slice(), g = part.s.slice(), r = [0, 0, 0], u;
          if (s.on) {
            u = Math.max(0, Math.min(1, s.k * 1.5 - h * 0.5)); u = 1 - (1 - u) * (1 - u) * (1 - u);
            if (u < 0.01) continue;
            p[across] += q.side * (1 - u) * (7 + h * 8); p[1] += (1 - u) * (3 + h * 5); r = [(1 - u) * (3 + h * 4), (1 - u) * h * 5, (1 - u) * 2];
            for (var j = 0; j < 3; j++) g[j] *= 0.35 + 0.65 * u;
          } else {
            u = Math.max(0, Math.min(1, s.k * 1.6 - h * 0.6)); if (u < 0.02) continue;
            p[1] = q.p[1] + (p[1] - q.p[1]) * u; g[1] *= u; g[across] *= 1 + (1 - u) * 0.7; p[across] += (h - 0.5) * (1 - u) * 5;
          }
          renderer.push({ t: part.t, p: p, s: g, r: r, c: part.c, a: part.a, m: part.m });
        }
        return true;
      },
      draw: function (renderer, dt, time) {
        var t = clock(), eye = api.eye(), on = api.on(), b = since(), k = shaking(t), pen = null, i, q;
        // midnight is when the case is closed, whoever closed it
        var now = (api.arena || {}).phase || '';
        if (phase === 'active' && now !== 'active') { AV.midnight = t; api.play('wd_edelweiss_midnight', null, 0.8); }
        phase = now;
        AV.left = now === 'active' && left !== null ? Math.max(0, left - (t - leftAt)) : (t - AV.midnight < 24 ? 0 : null);
        if (now === 'active' && AV.left > 0 && AV.left < 12.2 && Math.ceil(AV.left) !== chimed) { chimed = Math.ceil(AV.left); api.play('wd_edelweiss_stroke', null, 0.35); }
        if (!eye) return;
        // plaster, icicles, whatever was loose
        if (k > 0.25) {
          dust -= dt;
          if (dust <= 0) {
            dust = 0.16;
            var a = time * 7.3, r = 3 + api.hash(Math.floor(time * 9)) * 9, at = [eye[0] + Math.sin(a) * r, eye[1] + 4.2, eye[2] + Math.cos(a) * r];
            api.burst(at, { n: 3, colours: indoors(eye) ? ['#f0e6d6', '#d8c8b8', '#fff8ee'] : SNOWS, size: 0.16, speed: 0.8, up: 0.2, gravity: 11, life: 1.5, floor: 9 });
          }
        }
        // white going by at the windows
        if (on && b < 5) {
          var wins = (api.extra() || {}).windows || [], c = api.centre() || [0, 0, 0];
          for (i = 0; i < wins.length; i++) {
            var w = wins[i], x = w[0] + c[0], z = w[2] + c[2];
            if (Math.abs(x - eye[0]) + Math.abs(z - eye[2]) > 62 || Math.abs(w[1] - eye[1]) > 26) continue;
            for (var j = 0; j < 4; j++) {
              var u = (b * (0.9 + api.hash(i * 4 + j) * 0.7) + api.hash(i * 3 + j * 7)) % 1, hh = 1.6 + api.hash(i + j * 5) * 3, y = w[1] + w[6] * 0.5 + 2 - u * (w[6] + 4), o = 0.9 + j * 0.22;
              var wide = w[5] * (0.5 + api.hash(i * 9 + j) * 0.5), off = (api.hash(i * 2 + j * 3) - 0.5) * (w[5] - wide);
              renderer.pushRaw('box', x + (w[3] ? w[4] * o : off), y, z + (w[3] ? off : w[4] * o), 0, 0, (api.hash(i + j) - 0.5) * 0.5, w[3] ? 0.5 : wide, hh, w[3] ? wide : 0.5, api.rgb(SNOWS[j]), 0.96 * Math.min(1, 5 - b), 0, 0, 0, null);
            }
          }
        }
        // whoever is in it, going down the hill
        Object.keys(swept).forEach(function (id) {
          var s = swept[id], age = t - s.at;
          if (age > s.secs + 45) { delete swept[id]; return; }
          if (age > s.secs + 0.3) return;
          var p = api.playerPos(id) || api.playerPos(+id); if (!p) return;
          for (i = 0; i < 20; i++) {
            var h = api.hash(i * 2.3 + (+id || 0)), ang = time * (3 + h * 5) + i * 1.3, rr = 1.6 + h * 2.6, sz = 0.7 + api.hash(i + 31) * 1.5;
            renderer.pushRaw(i % 3 ? 'sph' : 'box', p[0] + Math.cos(ang) * rr, p[1] + 1.2 + Math.sin(ang * 1.3) * 2, p[2] + Math.sin(ang) * rr, ang, ang * 0.7, 0, sz, sz * 0.8, sz, api.rgb(SNOWS[i % 4]), 0.92, 0, 0, 0, null);
          }
        });
        // snow flying where somebody is digging; the porters at the last of it
        var list = plugs(); spade -= dt;
        if (diggers.length && spade <= 0) {
          spade = 0.34;
          diggers.forEach(function (d) {
            var p = api.playerPos(d[0]), g = list[d[1]]; if (!p || !g) return;
            var m = [p[0] + (g.p[0] - p[0]) * (g.axis === 'x' ? 0.1 : 0.55), p[1] + 2.6, p[2] + (g.p[2] - p[2]) * (g.axis === 'x' ? 0.55 : 0.1)];
            api.burst(m, { n: 8, colours: SNOWS, size: 0.5, speed: 6, up: 8, spread: 1, life: 1.0, floor: 2.6 }); api.play('wd_edelweiss_dig', m, 0.8);
          });
        }
        if (on && api.left() < 8 && global.Rigs && W) {
          list.forEach(function (g, n) {
            if (api.solid(g.key) < 0.5) return;
            var d = Math.abs(g.p[0] - eye[0]) + Math.abs(g.p[2] - eye[2]); if (d > 90 || Math.abs(g.p[1] - eye[1]) > 16) return;
            pen = pen || api.pen(renderer);
            [-1, 1].forEach(function (s) {
              var u2 = s * Math.min(2.2, g.w * 0.28), side = -g.side * 4.3, p = g.axis === 'x' ? [g.p[0] + u2, g.p[1], g.p[2] + side] : [g.p[0] + side, g.p[1], g.p[2] + u2];
              var yaw = Math.atan2(g.axis === 'x' ? 0 : g.side, g.axis === 'x' ? g.side : 0), c2 = ((time * 0.9 + (s > 0 ? 0.5 : 0) + n * 0.3) % 1), dig = Math.sin(c2 * Math.PI);
              W.person(pen, global.Rigs.frame(p, yaw, 1), W.mix(W.pose('idle', time, n + s), W.ROLES.porter, { lean: 0.18 + 0.3 * (1 - dig), nod: 0.3, twist: 0.6 * dig, aimR: W.grip(-1, 0.1, 1.6, 0.3), aimL: W.grip(1, 0.4, 0.7 + dig, 0.3), t: time }));
              if (c2 > 0.45 && c2 < 0.5 && spade <= 0.1) api.burst([p[0], p[1] + 3.4, p[2]], { n: 3, colours: SNOWS, size: 0.5, speed: 5, up: 7, life: 0.9, floor: 3.4 });
            });
          });
        }
        // a yodel, and the mountain's answer
        for (i = notes.length - 1; i >= 0; i--) {
          var nn = notes[i], age2 = t - nn.at;
          if (age2 > 5) { notes.splice(i, 1); continue; }
          if (!nn.back && age2 > 1.5) { nn.back = 1; api.play('wd_edelweiss_echo', null, 0.45 + nn.n * 0.15); }
          for (j = 0; j < 7; j++) {
            u = age2 * 0.55 - j * 0.09; if (u < 0 || u > 1) continue;
            x = nn.p[0] + Math.sin(u * 7 + j) * 1.4; y = nn.p[1] + 6 + u * 10; z = nn.p[2] - u * 9;
            renderer.pushRaw('sph', x, y, z, 0, 0, 0.4, 0.6, 0.45, 0.2, api.rgb('#2a1e2a'), 1 - u, 0, 0, 0, null); renderer.pushRaw('box', x + 0.26, y + 0.75, z, 0, 0, 0, 0.1, 1.5, 0.1, api.rgb('#2a1e2a'), 1 - u, 0, 0, 0, null);
          }
        }
      }
    };
  });

  // ============================================================== sounds
  var GA = global.GameAudio;
  if (GA && GA.register) {
    var snd = function (name, fn) { GA.register('wd_edelweiss_' + name, fn); };
    // the crack across the slab, and the hum after it
    snd('crack', function (v) {
      this.noise({ filter: 'highpass', freq: 2600, freqEnd: 700, dur: 0.12, gain: 0.4 * v }); this.tone({ type: 'triangle', freq: 210, freqEnd: 38, dur: 0.7, gain: 0.34 * v });
      this.later(140, function () { this.noise({ filter: 'lowpass', freq: 900, freqEnd: 120, dur: 0.9, gain: 0.3 * v }); });
      for (var i = 0; i < 5; i++) this.later(700 + i * 1150, function () { this.noise({ filter: 'lowpass', freq: 170, freqEnd: 70, dur: 1.5, gain: 0.26 * v }); this.tone({ type: 'sine', freq: 46, freqEnd: 38, dur: 1.5, gain: 0.16 * v }); });
    });
    snd('roar', function (v) {
      this.noise({ filter: 'lowpass', freq: 1500, freqEnd: 130, dur: 2.8, gain: 0.62 * v }); this.tone({ type: 'sine', freq: 64, freqEnd: 26, dur: 2.4, gain: 0.45 * v });
      this.later(90, function () { this.noise({ filter: 'bandpass', freq: 420, freqEnd: 160, dur: 1.9, gain: 0.5 * v }); this.tone({ type: 'square', freq: 74, freqEnd: 30, dur: 0.5, gain: 0.1 * v }); });
      for (var i = 0; i < 6; i++) this.later(300 + i * 240, function () { this.noise({ filter: 'lowpass', freq: 460, freqEnd: 90, dur: 0.5, gain: 0.26 * v }); });
      // glasses, somewhere
      for (i = 0; i < 7; i++) this.later(500 + i * 130, function () { this.tone({ type: 'sine', freq: 2100 + Math.random() * 1900, dur: 0.16, gain: 0.03 * v }); });
    });
    snd('swept', function (v) { this.noise({ filter: 'bandpass', freq: 900, freqEnd: 240, dur: 1.8, gain: 0.4 * v }); this.tone({ type: 'sine', freq: 620, freqEnd: 120, dur: 1.5, gain: 0.07 * v }); });
    snd('dig', function (v) { this.noise({ filter: 'bandpass', freq: 1500, freqEnd: 600, dur: 0.16, gain: 0.3 * v }); this.later(130, function () { this.noise({ filter: 'lowpass', freq: 800, freqEnd: 200, dur: 0.13, gain: 0.2 * v }); }); });
    snd('dug', function (v) { this.noise({ filter: 'lowpass', freq: 1100, freqEnd: 120, dur: 0.8, gain: 0.5 * v }); this.later(260, function () { this.tone({ type: 'triangle', freq: 523, dur: 0.16, gain: 0.09 * v }); }); this.later(390, function () { this.tone({ type: 'triangle', freq: 784, dur: 0.26, gain: 0.09 * v }); }); });
    // the all-clear, on a long wooden horn
    snd('horn', function (v) {
      [[0, 174.6, 0.55], [480, 261.6, 0.5], [900, 349.2, 0.5], [1320, 440, 1.3]].forEach(function (n) {
        this.later(n[0], function () { this.tone({ type: 'sawtooth', freq: n[1], dur: n[2], gain: 0.05 * v }); this.tone({ type: 'triangle', freq: n[1], dur: n[2] * 1.1, gain: 0.13 * v }); this.tone({ type: 'sine', freq: n[1] / 2, dur: n[2] * 1.1, gain: 0.08 * v }); });
      }, this);
    });
    var yodel = function (v, f, slow) {
      // chest, head, chest: the break is the whole point
      [[0, 1], [150, 1.5], [300, 1], [450, 1.682], [700, 1.5], [950, 2], [1250, 1.682], [1420, 1.26]].forEach(function (n, i) {
        this.later(n[0] * slow, function () { this.tone({ type: i % 2 ? 'sine' : 'triangle', freq: f * n[1] * 0.97, freqEnd: f * n[1], dur: (i > 4 ? 0.42 : 0.2) * slow, gain: (i % 2 ? 0.16 : 0.13) * v }); this.tone({ type: 'sine', freq: f * n[1] * 2.01, dur: 0.14 * slow, gain: 0.03 * v }); });
      }, this);
    };
    snd('yodel', function (v) { yodel.call(this, v, 392, 1); });
    snd('echo', function (v) { yodel.call(this, 0.5 * v, 196, 1.25); this.later(900, function () { yodel.call(this, 0.26 * v, 194, 1.35); this.noise({ filter: 'lowpass', freq: 200, freqEnd: 70, dur: 2, gain: 0.16 * v }); }); });
    snd('ring', function (v) { [0, 170].forEach(function (d) { this.later(d, function () { this.tone({ type: 'sine', freq: 2217, dur: 0.7, gain: 0.13 * v }); this.tone({ type: 'sine', freq: 4450, dur: 0.3, gain: 0.05 * v }); }); }, this); });
    snd('bell', function (v) { this.tone({ type: 'sine', freq: 294, dur: 2.6, gain: 0.2 * v }); this.tone({ type: 'sine', freq: 588, dur: 1.9, gain: 0.1 * v }); this.tone({ type: 'sine', freq: 700, dur: 1.2, gain: 0.07 * v }); this.tone({ type: 'triangle', freq: 1176, dur: 0.5, gain: 0.05 * v }); });
    snd('stroke', function (v) { this.tone({ type: 'sine', freq: 220, dur: 1.6, gain: 0.2 * v }); this.tone({ type: 'sine', freq: 523, dur: 1.1, gain: 0.09 * v }); this.tone({ type: 'triangle', freq: 880, dur: 0.4, gain: 0.05 * v }); });
    snd('midnight', function (v) {
      [392, 494, 587, 784, 988, 1175].forEach(function (f, i) { this.later(i * 110, function () { this.tone({ type: 'triangle', freq: f, dur: 0.7, gain: 0.09 * v }); this.tone({ type: 'sine', freq: f * 2, dur: 0.5, gain: 0.04 * v }); }); }, this);
      this.later(300, function () { this.noise({ filter: 'bandpass', freq: 1400, freqEnd: 900, dur: 1.6, gain: 0.1 * v }); });
    });
    // ---- the house
    snd('cuckoo', function (v) { this.tone({ type: 'sine', freq: 698, dur: 0.22, gain: 0.2 * v }); this.tone({ type: 'triangle', freq: 698, dur: 0.18, gain: 0.05 * v }); this.later(290, function () { this.tone({ type: 'sine', freq: 554, dur: 0.34, gain: 0.2 * v }); this.tone({ type: 'triangle', freq: 554, dur: 0.26, gain: 0.05 * v }); }); });
    snd('chimes', function (v) { [523, 659, 784, 659, 880, 784, 1047, 784, 659, 587, 659, 523].forEach(function (f, i) { this.later(i * 260, function () { this.tone({ type: 'sine', freq: f * 2, dur: 0.7, gain: 0.05 * v }); this.tone({ type: 'sine', freq: f * 4.02, dur: 0.3, gain: 0.018 * v }); }); }, this); });
    snd('fire', function (v) { for (var i = 0; i < 6; i++) this.later(Math.random() * 1900, function () { this.noise({ filter: 'bandpass', freq: 1800 + Math.random() * 2400, dur: 0.04, gain: 0.14 * v }); }); });
    snd('woof', function (v) { [0, 260].forEach(function (d) { this.later(d, function () { this.tone({ type: 'sawtooth', freq: 190, freqEnd: 92, dur: 0.16, gain: 0.16 * v }); this.noise({ filter: 'bandpass', freq: 520, freqEnd: 260, dur: 0.13, gain: 0.24 * v }); }); }, this); });
    snd('howl', function (v) { this.tone({ type: 'triangle', freq: 260, freqEnd: 470, dur: 0.7, gain: 0.12 * v }); this.later(620, function () { this.tone({ type: 'triangle', freq: 470, freqEnd: 300, dur: 1.5, gain: 0.13 * v }); this.tone({ type: 'sine', freq: 940, freqEnd: 600, dur: 1.2, gain: 0.03 * v }); }); });
    /* A waltz of the hotel's own: eight bars, strings on the off beats. */
    snd('waltz', function (v) {
      var beat = 355, bars = [[196, 247, 294], [196, 247, 294], [165, 220, 262], [165, 220, 262], [147, 220, 262], [147, 185, 262], [196, 247, 294], [147, 185, 220]];
      var air = [[0, 587, 2], [2, 659, 1], [3, 784, 2], [5, 740, 1], [6, 659, 2], [8, 523, 1], [9, 659, 3], [12, 440, 1], [13, 494, 1], [14, 523, 1], [15, 587, 2], [17, 494, 1], [18, 392, 2], [20, 494, 1], [21, 587, 1], [22, 740, 1], [23, 880, 1]];
      bars.forEach(function (ch, b) {
        this.later(b * 3 * beat, function () { this.tone({ type: 'triangle', freq: ch[0] / 2, dur: 0.34, gain: 0.1 * v }); });
        [1, 2].forEach(function (k) { this.later((b * 3 + k) * beat, function () { this.tone({ type: 'triangle', freq: ch[1], dur: 0.13, gain: 0.035 * v }); this.tone({ type: 'triangle', freq: ch[2], dur: 0.13, gain: 0.035 * v }); }); }, this);
      }, this);
      air.forEach(function (n) { this.later(n[0] * beat, function () { this.tone({ type: 'sawtooth', freq: n[1], dur: n[2] * beat / 1000 * 0.95, gain: 0.022 * v }); this.tone({ type: 'sine', freq: n[1], dur: n[2] * beat / 1000, gain: 0.05 * v }); }); }, this);
    });
    snd('crystal', function (v) { for (var i = 0; i < 6; i++) this.later(i * 90 + Math.random() * 60, function () { this.tone({ type: 'sine', freq: 2400 + Math.random() * 2600, dur: 0.2, gain: 0.035 * v }); }); });
    snd('cork', function (v) { this.tone({ type: 'sine', freq: 420, freqEnd: 90, dur: 0.08, gain: 0.3 * v }); this.noise({ filter: 'lowpass', freq: 1800, freqEnd: 400, dur: 0.07, gain: 0.3 * v }); this.later(110, function () { this.noise({ filter: 'highpass', freq: 4200, dur: 0.9, gain: 0.05 * v }); }); });
    snd('squawk', function (v) { [0, 190].forEach(function (d) { this.later(d, function () { this.tone({ type: 'sawtooth', freq: 1250, freqEnd: 620, dur: 0.15, gain: 0.08 * v }); this.noise({ filter: 'bandpass', freq: 2200, dur: 0.12, gain: 0.1 * v }); }); }, this); });
    snd('toot', function (v) { [0, 300].forEach(function (d) { this.later(d, function () { this.tone({ type: 'sine', freq: 1108, dur: 0.2, gain: 0.06 * v }); this.tone({ type: 'sine', freq: 1397, dur: 0.2, gain: 0.05 * v }); }); }, this); });
    // (thirteen's gramophone, through a wall, a good deal too slow)
    snd('gramophone', function (v) { [220, 262, 330, 311, 262, 247].forEach(function (f, i) { this.later(i * 900, function () { this.tone({ type: 'triangle', freq: f * 1.01, freqEnd: f * 0.98, dur: 0.85, gain: 0.07 * v }); this.noise({ filter: 'bandpass', freq: 3000, dur: 0.05, gain: 0.03 * v }); }); }, this); });
    snd('tick', function (v) { this.noise({ filter: 'bandpass', freq: 2600, dur: 0.03, gain: 0.18 * v }); this.later(500, function () { this.noise({ filter: 'bandpass', freq: 1700, dur: 0.04, gain: 0.16 * v }); }); });
    snd('hoot', function (v) { [[0, 0.28], [420, 0.16], [620, 0.16], [820, 0.5]].forEach(function (n) { this.later(n[0], function () { this.tone({ type: 'sine', freq: 392, freqEnd: 370, dur: n[1], gain: 0.16 * v }); }); }, this); });
    snd('huff', function (v) { this.noise({ filter: 'lowpass', freq: 520, freqEnd: 160, dur: 0.5, gain: 0.3 * v }); this.later(820, function () { this.noise({ filter: 'bandpass', freq: 800, freqEnd: 300, dur: 0.36, gain: 0.16 * v }); this.tone({ type: 'square', freq: 62, dur: 0.06, gain: 0.05 * v }); }); });
    snd('ting', function (v) { for (var i = 0; i < 5; i++) this.later(i * 75, function () { this.tone({ type: 'sine', freq: 1760 + Math.random() * 60, dur: 0.18, gain: 0.07 * v }); }); });
    snd('water', function (v) { this.noise({ filter: 'bandpass', freq: 760, freqEnd: 700, dur: 2.5, gain: 0.11 * v }); this.noise({ filter: 'lowpass', freq: 300, dur: 2.5, gain: 0.1 * v }); });
    snd('stone', function (v) { this.tone({ type: 'triangle', freq: 330, freqEnd: 240, dur: 0.1, gain: 0.24 * v }); this.noise({ filter: 'bandpass', freq: 1200, dur: 0.05, gain: 0.3 * v }); });
    snd('sleighbells', function (v) { for (var i = 0; i < 8; i++) this.later(i * 300, function () { this.tone({ type: 'sine', freq: 3136 + (Math.random() - 0.5) * 200, dur: 0.08, gain: 0.04 * v }); this.tone({ type: 'sine', freq: 4186, dur: 0.06, gain: 0.025 * v }); }); });
    snd('tram', function (v) { [0, 380].forEach(function (d) { this.later(d, function () { this.tone({ type: 'sine', freq: 1319, dur: 0.6, gain: 0.1 * v }); this.tone({ type: 'sine', freq: 2640, dur: 0.3, gain: 0.04 * v }); }); }, this); });
    snd('drip', function (v) { [0, 640, 1900].forEach(function (d, i) { this.later(d, function () { this.tone({ type: 'sine', freq: 900 + i * 170, freqEnd: 1700 + i * 200, dur: 0.06, gain: 0.1 * v }); }); }, this); });
    snd('snore', function (v) { this.noise({ filter: 'lowpass', freq: 190, freqEnd: 330, dur: 1.9, gain: 0.34 * v }); this.tone({ type: 'sawtooth', freq: 44, freqEnd: 58, dur: 1.7, gain: 0.05 * v }); this.later(2700, function () { this.noise({ filter: 'bandpass', freq: 600, freqEnd: 240, dur: 1.6, gain: 0.14 * v }); }); });
    snd('firework', function (v) { this.noise({ filter: 'lowpass', freq: 700, freqEnd: 90, dur: 0.7, gain: 0.4 * v }); this.tone({ type: 'sine', freq: 90, freqEnd: 34, dur: 0.4, gain: 0.24 * v }); this.later(240, function () { for (var i = 0; i < 9; i++) this.later(i * 46, function () { this.noise({ filter: 'highpass', freq: 3600, dur: 0.03, gain: 0.1 * v }); }); }); });
  }

  // ==== arrival and picture ====
  var Intro = global.AreaIntro;
  if (Intro) {
    var K = Intro.kit, seg = K.seg;
    Intro.register('wd_edelweiss', {
      name: 'Hotel Edelweiss', tagline: 'New Year, 1927. Nobody in, nobody out.', accent: '#ffb48c',
      cues: [[0.3, 'wd_edelweiss_cuckoo', 0.6], [2.2, 'wd_edelweiss_crack', 0.5], [3.4, 'wd_edelweiss_horn', 0.6]],
      shakes: [[2.3, 3, 0.8]],
      tagY: 300, tagAt: 3.6,
      setup: function (r) { return { stars: K.makeStars(r, 80, 0, 380) }; },
      draw: function (ctx, t, d) {
        var g = ctx.createLinearGradient(0, 0, 0, 900);
        g.addColorStop(0, '#3a58b8'); g.addColorStop(1, '#ffc0a0');
        ctx.fillStyle = g; ctx.fillRect(0, 0, K.VW, K.VH);
        K.stars(ctx, d.stars, t, 0.7);
        ctx.fillStyle = '#ffe2dc'; ctx.beginPath(); ctx.moveTo(300, 900); ctx.lineTo(900, 170); ctx.lineTo(1500, 900); ctx.fill();
        ctx.fillStyle = '#5a3220'; ctx.fillRect(520, 560, 560, 300);
        ctx.fillStyle = '#ffb668'; for (var i = 0; i < 18; i++) ctx.fillRect(560 + (i % 6) * 84, 600 + Math.floor(i / 6) * 80, 40, 48);
        ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.moveTo(480, 570); ctx.lineTo(800, 430); ctx.lineTo(1120, 570); ctx.fill(); ctx.fillRect(0, 850, 1600, 50);
      },
      title: function (ctx, t, d, run) {
        ctx.globalAlpha = run.alpha * seg(t, 3.0, 3.6); ctx.fillStyle = '#fff8ea'; ctx.textAlign = 'center';
        ctx.font = 'bold ' + K.fitSize(ctx, run.info.name || '', 'bold #px Georgia', 96, 1300, 0.04) + 'px Georgia';
        ctx.fillText(run.info.name || 'Hotel Edelweiss', 800, 230); ctx.textAlign = 'left'; ctx.globalAlpha = 1;
      }
    });
  }
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    Thumbs.registerWorld('wd_edelweiss', {
      sky: { top: '#3a5ac0', horizon: '#ffc0a4', sun: [0.5, 0.5, 0.5], clouds: 0.3, tint: '#ffe0d0' },
      camera: [[14, 9, 26], [0, 7, 0], 50],
      build: function (parts, k) {
        k.box([0, -0.5, 0], [80, 1, 60], '#fff3ee'); k.box([0, 5, -8], [26, 10, 9], '#8a5230'); k.box([0, 2, -3.3], [26, 4, 0.6], '#fff4de');
        k.shape('wedge', [0, 12.6, -5], [29, 5.4, 6], '#fff8f4'); k.shape('wedge', [0, 12.6, -11], [29, 5.4, 6], '#fff8f4', { ry: Math.PI });
        for (var i = 0; i < 12; i++) k.box([-11 + (i % 6) * 4.4, 4.4 + Math.floor(i / 6) * 3, -3.3], [1.6, 1.8, 0.5], '#ffb668', { m: 'neon' });
        k.box([0, 1.7, -2.9], [3, 3.4, 0.3], '#f4f8ff'); k.player(-4, 4, 2.6, { anim: 'idle', time: 0.3 }); k.player(3, 5, -2.8, { anim: 'run', time: 0.3 });
      }
    });
  }
})(window);
