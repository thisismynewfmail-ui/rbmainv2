/* Rang Mahal (app/game/maps/events/whodunit/rangmahal.py): what is painted on
   its walls, everything that moves in it, Holi's client half, its arrival and
   its picture.

   Rigs (all rangmahal_*):
     river        the water down the water-stair, the tiers and the falls; in
                  Holi it runs in the six colours, and takes a while to clear
     lotus        the fountain in the pool, its jets coloured on Holi
     works        the dye engine behind the waterfall: the great wheel, the
                  vats, their valves, the pipes
     rain         the Monsoon Pavilion's curtain, and the stone balls that roll
                  on its roof for thunder
     elephant     the painted elephants: swaying, fanning, and on Holi spraying
     peacock      peacocks about the garden, a tail opened now and then
     throne       the mechanical tail behind the Durbar's throne
     monkeys      the thieves on the kitchen roof, and the one in the car
     swan         the Maharaja's silver motor car
     train        the silver train that brings the sweets round the table
     dancers      a ring of them before the Music Pavilion, skirts out
     drummers, musicians, swing, washing, punkah, kites, pigeons, dove, fish,
     lotuses, boats, sweets, stills, garlands, mirrors, sundial, guard,
     portrait, flags, crowd, motes, stains, farside */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2;
  // the six colours of the day, in the rules' order
  var SIX = ['#ff7f11', '#ff2d87', '#ffd21c', '#2fc24b', '#1697e6', '#9436e0'];
  var SIX_NAMES = ['saffron', 'gulal pink', 'turmeric', 'parrot green', 'peacock blue', 'jamun purple'];
  var ROSE = '#ffa094', ROSE_DEEP = '#e8706a', ROSE_PALE = '#ffcfc2', WHITE = '#fffaf0', MARBLE = '#fff6e8';
  var GOLD = '#f0b832', BRASS = '#d8a23a', TEAL = '#1f9a96', TEAL_DARK = '#12605f', INDIGO = '#2a4fae';
  var CRIMSON = '#b81f3a', LEAF = '#3fa24a', LEAF_DARK = '#2b7a3c', MAROON = '#6e1626';

  // ============================================================ painters
  var T = global.Textures;
  if (T && T.registerPainter) {
    var paint = function (name, fn) { T.registerPainter('rangmahal_' + name, fn); };
    var rnd = function (seed) {
      var s = seed;
      return function () { s = (s * 16807 + 11) % 2147483647; return s / 2147483647; };
    };
    var fill = function (ctx, c) { ctx.fillStyle = c; ctx.fillRect(0, 0, 128, 128); };
    var disc = function (ctx, x, y, r, c) { ctx.fillStyle = c; ctx.beginPath(); ctx.arc(x, y, r, 0, TAU); ctx.fill(); };
    var line = function (ctx, pts, w, c, close) {
      ctx.strokeStyle = c; ctx.lineWidth = w; ctx.lineJoin = 'round'; ctx.lineCap = 'round'; ctx.beginPath();
      pts.forEach(function (p, i) { ctx[i ? 'lineTo' : 'moveTo'](p[0], p[1]); });
      if (close) ctx.closePath();
      ctx.stroke();
    };
    var poly = function (ctx, pts, c) {
      ctx.fillStyle = c; ctx.beginPath();
      pts.forEach(function (p, i) { ctx[i ? 'lineTo' : 'moveTo'](p[0], p[1]); });
      ctx.closePath(); ctx.fill();
    };
    var petal = function (ctx, x, y, a, len, w, c) {
      ctx.save(); ctx.translate(x, y); ctx.rotate(a); ctx.fillStyle = c; ctx.beginPath();
      ctx.moveTo(0, 0); ctx.quadraticCurveTo(w, -len * 0.55, 0, -len); ctx.quadraticCurveTo(-w, -len * 0.55, 0, 0);
      ctx.fill(); ctx.restore();
    };
    var flower = function (ctx, x, y, r, n, c, mid) {
      for (var k = 0; k < n; k++) petal(ctx, x, y, k * TAU / n, r, r * 0.55, c);
      disc(ctx, x, y, r * 0.26, mid || GOLD);
    };
    var star8 = function (ctx, x, y, r, inner, c, stroke, w) {
      ctx.beginPath();
      for (var k = 0; k < 16; k++) {
        var a = k * Math.PI / 8 - Math.PI / 2, q = k % 2 ? r * inner : r;
        ctx[k ? 'lineTo' : 'moveTo'](x + Math.cos(a) * q, y + Math.sin(a) * q);
      }
      ctx.closePath();
      if (c) { ctx.fillStyle = c; ctx.fill(); }
      if (stroke) { ctx.strokeStyle = stroke; ctx.lineWidth = w || 2; ctx.stroke(); }
    };

    // ---- a cusped arch: the stone over an opening, the opening cut out
    // (rangmahal.py CUSPS is the stepped stone behind it)
    var cuspPath = function (ctx, dy) {
      var P = [[0, 130], [12.8, 79], [28, 46], [46, 22], [64, 3]];
      var Q = [[-7, 88], [7.6, 56], [26, 26], [50, 5]];
      dy = dy || 0;
      ctx.beginPath(); ctx.moveTo(P[0][0], P[0][1] + dy);
      for (var i = 0; i < 4; i++) ctx.quadraticCurveTo(Q[i][0], Q[i][1] + dy, P[i + 1][0], P[i + 1][1] + dy);
      for (i = 3; i >= 0; i--) ctx.quadraticCurveTo(128 - Q[i][0], Q[i][1] + dy, 128 - P[i][0], P[i][1] + dy);
    };
    var cusped = function (name, stone, edge, thin, bloom, leafC, heart) {
      paint(name, function (ctx) {
        fill(ctx, stone);
        // a spray of flowers in each spandrel
        [1, -1].forEach(function (s) {
          ctx.save();
          if (s < 0) { ctx.translate(128, 0); ctx.scale(-1, 1); }
          ctx.strokeStyle = leafC; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(4, 62);
          ctx.quadraticCurveTo(4, 30, 14, 20); ctx.quadraticCurveTo(24, 10, 40, 8); ctx.stroke();
          petal(ctx, 6, 46, 0.9, 10, 4, leafC); petal(ctx, 26, 11, 2.2, 9, 4, leafC); petal(ctx, 34, 8, 1.2, 9, 4, leafC);
          flower(ctx, 14, 20, 9, 8, bloom, heart); flower(ctx, 38, 7, 5, 6, bloom, heart);
          ctx.restore();
        });
        ctx.lineJoin = 'round';
        cuspPath(ctx); ctx.strokeStyle = thin; ctx.lineWidth = 19; ctx.stroke();
        cuspPath(ctx); ctx.strokeStyle = stone; ctx.lineWidth = 15; ctx.stroke();
        cuspPath(ctx); ctx.strokeStyle = edge; ctx.lineWidth = 11; ctx.stroke();
        ctx.globalCompositeOperation = 'destination-out';
        cuspPath(ctx); ctx.lineTo(0, 130); ctx.fillStyle = '#000'; ctx.fill();
        ctx.globalCompositeOperation = 'source-over';
      });
    };
    cusped('cusp_rose', ROSE, WHITE, WHITE, WHITE, WHITE, CRIMSON);
    cusped('cusp_pale', ROSE_PALE, WHITE, ROSE_DEEP, CRIMSON, LEAF, GOLD);
    cusped('cusp_marble', MARBLE, GOLD, TEAL, CRIMSON, LEAF, GOLD);
    cusped('cusp_gold', CRIMSON, GOLD, GOLD, GOLD, GOLD, WHITE);
    cusped('cusp_blue', INDIGO, WHITE, '#7cc0ea', '#ffd21c', '#7cc0ea', WHITE);

    // ---- stone lace: a lattice of eight-pointed stars, only air between
    var lace = function (name, face, shade, fn) {
      paint(name, function (ctx) {
        ctx.lineJoin = 'round';
        [[1.6, 1.8, shade], [0, 0, face]].forEach(function (o) {
          ctx.save(); ctx.translate(o[0], o[1]); ctx.strokeStyle = o[2]; fn(ctx); ctx.restore();
        });
      });
    };
    lace('jali', '#fbf6ee', '#c9b8b2', function (ctx) {
      ctx.lineWidth = 5;
      for (var i = -1; i <= 4; i++) {
        for (var j = -1; j <= 4; j++) {
          var x = i * 32 + 16, y = j * 32 + 16;
          star8(ctx, x, y, 13.5, 0.68, null, ctx.strokeStyle, 4.2);
          ctx.beginPath(); ctx.moveTo(x + 13, y); ctx.lineTo(x + 19, y); ctx.moveTo(x, y + 13); ctx.lineTo(x, y + 19); ctx.stroke();
          ctx.beginPath(); ctx.moveTo(x + 16, y + 8); ctx.lineTo(x + 24, y + 16); ctx.lineTo(x + 16, y + 24); ctx.lineTo(x + 8, y + 16);
          ctx.closePath(); ctx.stroke();
        }
      }
    });
    lace('jali_rose', ROSE_PALE, '#c4807c', function (ctx) {
      ctx.lineWidth = 5;
      for (var i = -1; i <= 4; i++) {
        for (var j = -1; j <= 5; j++) {
          var x = i * 32 + (j % 2 ? 16 : 0), y = j * 27.7;
          ctx.beginPath();
          for (var k = 0; k < 6; k++) { var a = k * TAU / 6 + Math.PI / 6; ctx[k ? 'lineTo' : 'moveTo'](x + Math.cos(a) * 18.4, y + Math.sin(a) * 18.4); }
          ctx.closePath(); ctx.stroke();
          ctx.beginPath(); ctx.arc(x, y, 7, 0, TAU); ctx.stroke();
        }
      }
    });
    // ---- the row of leaves along every parapet
    paint('crest', function (ctx) {
      for (var k = 0; k < 4; k++) {
        var x = k * 32;
        [[0, WHITE], [3.4, ROSE]].forEach(function (o) {
          var i = o[0];
          ctx.fillStyle = o[1]; ctx.beginPath(); ctx.moveTo(x + 2 + i, 116);
          ctx.bezierCurveTo(x - 2 + i, 70, x + 9 + i * 0.4, 56, x + 16, 14 + i * 2.6);
          ctx.bezierCurveTo(x + 23 - i * 0.4, 56, x + 34 - i, 70, x + 30 - i, 116); ctx.closePath(); ctx.fill();
        });
        flower(ctx, x + 16, 84, 9, 6, WHITE, CRIMSON);
        ctx.fillStyle = WHITE; ctx.fillRect(x + 15, 90, 2, 24);
      }
      ctx.fillStyle = WHITE; ctx.fillRect(0, 112, 128, 16);
      ctx.fillStyle = ROSE_DEEP; ctx.fillRect(0, 118, 128, 4);
    });
    // ---- a marble rail pierced in stars (what is cut through is shade)
    paint('pierced', function (ctx) {
      for (var i = 0; i < 4; i++) {
        for (var j = 0; j < 2; j++) {
          var x = i * 32 + 16, y = j * 58 + 35;
          star8(ctx, x, y, 13, 0.62, '#6a6a86');
          star8(ctx, x + 0.8, y + 1.4, 11, 0.62, '#8a8aa8');
          disc(ctx, x, y, 3, WHITE);
        }
      }
      for (i = 0; i <= 4; i++) { ctx.save(); ctx.translate(i * 32, 64); ctx.rotate(Math.PI / 4); ctx.fillStyle = '#6a6a86'; ctx.fillRect(-4.5, -4.5, 9, 9); ctx.restore(); }
      ctx.strokeStyle = GOLD; ctx.lineWidth = 3; ctx.strokeRect(1.5, 6, 125, 116);
    });
    // ---- the painted band over an arcade: lotuses, buds and leaves
    paint('frieze', function (ctx) {
      fill(ctx, TEAL_DARK);
      ctx.fillStyle = GOLD; ctx.fillRect(0, 0, 128, 10); ctx.fillRect(0, 118, 128, 10);
      for (var k = 0; k < 4; k++) {
        var x = k * 32 + 16;
        for (var p = -2; p <= 2; p++) petal(ctx, x, 104, p * 0.42, 78 - Math.abs(p) * 8, 13, p % 2 ? '#ff8ab0' : '#ffd6e0');
        petal(ctx, x, 104, 0, 56, 8, WHITE); disc(ctx, x, 104, 6, GOLD);
        petal(ctx, x + 16, 112, 0, 60, 9, '#5cc85c'); disc(ctx, x + 16, 44, 5, '#ffd21c');
      }
    });
    // ---- the white-line paintings of a pink town: a vase of flowers in an arch
    paint('vase', function (ctx) {
      ctx.strokeStyle = WHITE; ctx.lineWidth = 3.4;
      ctx.beginPath(); ctx.moveTo(10, 124); ctx.lineTo(10, 40); ctx.quadraticCurveTo(12, 24, 28, 22); ctx.quadraticCurveTo(36, 8, 64, 5);
      ctx.quadraticCurveTo(92, 8, 100, 22); ctx.quadraticCurveTo(116, 24, 118, 40); ctx.lineTo(118, 124); ctx.closePath(); ctx.stroke();
      ctx.lineWidth = 1.2; ctx.strokeRect(4, 2, 120, 124);
      poly(ctx, [[50, 118], [78, 118], [74, 112], [82, 98], [74, 88], [54, 88], [46, 98], [54, 112]], WHITE);
      ctx.fillStyle = TEAL; ctx.fillRect(50, 97, 28, 4);
      [[64, 34, 0], [44, 46, 1], [84, 46, 2], [34, 66, 3], [94, 66, 4], [54, 62, 5], [75, 62, 0]].forEach(function (f) {
        ctx.strokeStyle = '#2f8a3a'; ctx.lineWidth = 2.2; ctx.beginPath(); ctx.moveTo(64, 88); ctx.quadraticCurveTo(f[0], 80, f[0], f[1]); ctx.stroke();
      });
      [[50, 76, -1.2], [78, 76, 1.2], [40, 78, -1.7], [88, 78, 1.7], [60, 50, -0.6], [69, 50, 0.6]].forEach(function (l) { petal(ctx, l[0], l[1], l[2], 14, 5, LEAF); });
      [[64, 32, 12, CRIMSON], [44, 45, 9, '#ff7f11'], [84, 45, 9, '#ff2d87'], [33, 65, 8, '#ffd21c'], [95, 65, 8, '#ffd21c'], [54, 60, 7, WHITE], [75, 60, 7, WHITE]]
        .forEach(function (f) { flower(ctx, f[0], f[1], f[2], 8, WHITE, GOLD); flower(ctx, f[0], f[1], f[2] * 0.8, 8, f[3], GOLD); });
    });
    // ---- a blind arch, shaded as if it went back into the wall
    paint('niche', function (ctx) {
      var shape = function (i) {
        ctx.beginPath(); ctx.moveTo(18 + i, 122 - i * 0.6); ctx.lineTo(18 + i, 52); ctx.quadraticCurveTo(20 + i, 38, 32 + i * 0.6, 36);
        ctx.quadraticCurveTo(40, 20 + i, 64, 10 + i); ctx.quadraticCurveTo(88, 20 + i, 96 - i * 0.6, 36); ctx.quadraticCurveTo(108 - i, 38, 110 - i, 52);
        ctx.lineTo(110 - i, 122 - i * 0.6); ctx.closePath();
      };
      ctx.strokeStyle = WHITE; ctx.lineWidth = 2; ctx.strokeRect(4, 3, 120, 122);
      shape(0); ctx.fillStyle = WHITE; ctx.fill();
      shape(5); var g = ctx.createLinearGradient(0, 10, 0, 122); g.addColorStop(0, '#b0504e'); g.addColorStop(0.5, '#d9807a'); g.addColorStop(1, '#e8968e');
      ctx.fillStyle = g; ctx.fill();
      for (var k = 0; k < 3; k++) {
        var y = 116 - k * 26;
        ctx.fillStyle = WHITE; ctx.fillRect(28, y, 72, 2.4);
        [40, 64, 88].forEach(function (x, i) { flower(ctx, x, y - 11, 8 - k, 6, (i + k) % 2 ? '#ffd9a0' : WHITE, CRIMSON); });
      }
      flower(ctx, 14, 16, 7, 6, WHITE, CRIMSON); flower(ctx, 114, 16, 7, 6, WHITE, CRIMSON);
    });
    // ---- a dome's ribs, its lotus skirt
    paint('ribs', function (ctx) {
      fill(ctx, '#fffaf2');
      for (var k = 0; k < 16; k++) {
        ctx.fillStyle = k % 2 ? 'rgba(217,150,150,0.30)' : 'rgba(255,255,255,0.0)'; ctx.fillRect(k * 8, 0, 8, 128);
        ctx.fillStyle = k % 4 ? '#e6cfc4' : GOLD; ctx.fillRect(k * 8, 0, 1.5, 128);
        petal(ctx, k * 8 + 4, 128, 0, 30, 5, k % 2 ? ROSE_DEEP : GOLD);
      }
      ctx.fillStyle = GOLD; ctx.fillRect(0, 122, 128, 6);
    });

    // ---- floors
    paint('inlay', function (ctx) {
      fill(ctx, '#f8f4ec');
      ctx.strokeStyle = 'rgba(150,150,175,0.30)'; ctx.lineWidth = 1;
      for (var v = 0; v < 5; v++) { ctx.beginPath(); ctx.moveTo(v * 30, 0); ctx.quadraticCurveTo(v * 26 + 24, 60, v * 32 - 8, 128); ctx.stroke(); }
      star8(ctx, 64, 64, 46, 0.72, '#e9e2d6', TEAL, 2.4);
      star8(ctx, 64, 64, 30, 0.6, '#f8f4ec', GOLD, 2.4);
      flower(ctx, 64, 64, 18, 8, '#e06a62', GOLD);
      [[0, 0], [128, 0], [0, 128], [128, 128]].forEach(function (c) { star8(ctx, c[0], c[1], 22, 0.6, '#efe0c4', TEAL, 2); flower(ctx, c[0], c[1], 11, 8, INDIGO, GOLD); });
      ctx.strokeStyle = GOLD; ctx.lineWidth = 1.6; ctx.strokeRect(0.8, 0.8, 126.4, 126.4);
    });
    paint('star', function (ctx) {
      fill(ctx, '#f6f8fc');
      [[64, 64], [0, 0], [128, 0], [0, 128], [128, 128]].forEach(function (c, i) {
        star8(ctx, c[0], c[1], 44, 0.72, i ? '#2f7fd0' : INDIGO); star8(ctx, c[0], c[1], 32, 0.62, '#f6f8fc');
        star8(ctx, c[0], c[1], 22, 0.6, '#ffd21c'); disc(ctx, c[0], c[1], 7, INDIGO);
      });
      [[64, 0], [0, 64], [128, 64], [64, 128]].forEach(function (c) { ctx.save(); ctx.translate(c[0], c[1]); ctx.rotate(Math.PI / 4); ctx.fillStyle = '#1fa8a0'; ctx.fillRect(-9, -9, 18, 18); ctx.fillStyle = '#f6f8fc'; ctx.fillRect(-4, -4, 8, 8); ctx.restore(); });
    });
    paint('check', function (ctx) {
      fill(ctx, '#f7ece2');
      for (var i = -1; i < 5; i++) for (var j = -1; j < 5; j++) {
        if ((i + j) % 2) continue;
        ctx.save(); ctx.translate(i * 32 + 16, j * 32 + 16); ctx.rotate(Math.PI / 4); ctx.fillStyle = (i * 3 + j) % 4 ? '#dd8f88' : '#c96a68'; ctx.fillRect(-15, -15, 30, 30);
        ctx.strokeStyle = '#fdf8f0'; ctx.lineWidth = 1.6; ctx.strokeRect(-10, -10, 20, 20); ctx.restore();
      }
    });
    paint('ashlar', function (ctx) {
      fill(ctx, '#c98a56');
      var r = rnd(7);
      for (var y = 0; y < 5; y++) for (var x = -1; x < 4; x++) {
        ctx.fillStyle = ['#dca066', '#d2955c', '#e2ab74', '#d69a62'][(r() * 4) | 0];
        ctx.fillRect(x * 42 + (y % 2) * 21 + 1.5, y * 25.6 + 1.5, 39, 22.6);
      }
      ctx.fillStyle = 'rgba(255,240,215,0.25)'; for (y = 0; y < 5; y++) ctx.fillRect(0, y * 25.6 + 1.5, 128, 2);
    });
    paint('tile', function (ctx) {          // blue pottery
      for (var i = 0; i < 2; i++) for (var j = 0; j < 2; j++) {
        ctx.save(); ctx.translate(i * 64, j * 64);
        ctx.fillStyle = (i + j) % 2 ? '#eef6fb' : '#ffffff'; ctx.fillRect(1, 1, 62, 62);
        for (var k = 0; k < 4; k++) { ctx.save(); ctx.translate(32, 32); ctx.rotate(k * Math.PI / 2); petal(ctx, 0, -10, 0, 18, 6, '#1f9ab8'); petal(ctx, 16, -16, 0.78, 12, 5, '#2a4fae'); ctx.restore(); }
        flower(ctx, 32, 32, 14, 8, INDIGO, '#ffd21c');
        [[1, 1], [63, 1], [1, 63], [63, 63]].forEach(function (c) { disc(ctx, c[0], c[1], 8, '#2a4fae'); disc(ctx, c[0], c[1], 4, '#ffd21c'); });
        ctx.restore();
      }
      ctx.strokeStyle = 'rgba(80,110,150,0.4)'; ctx.lineWidth = 1.4; ctx.strokeRect(0, 0, 64, 64); ctx.strokeRect(64, 64, 64, 64);
    });
    // ---- mirrors: a mosaic of them in white plaster, and a star for ceilings
    paint('mirror', function (ctx) {
      fill(ctx, '#f3ead8');
      var r = rnd(33), C = ['#dfeefa', '#b8d4ec', '#8fb4d8', '#ffffff', '#cfe0f0', '#f6d98a', '#f4b8c8', '#a8e0dc'];
      for (var y = 0; y < 8; y++) for (var x = 0; x < 8; x++) {
        var cx = x * 16 + 8, cy = y * 16 + 8, c = C[(r() * C.length) | 0];
        if ((x + y) % 2) { poly(ctx, [[cx, cy - 7.4], [cx + 7.4, cy], [cx, cy + 7.4], [cx - 7.4, cy]], c); poly(ctx, [[cx, cy - 7.4], [cx + 7.4, cy], [cx, cy]], 'rgba(255,255,255,0.65)'); }
        else { disc(ctx, cx, cy, 5.4, c); disc(ctx, cx - 1.6, cy - 1.8, 1.9, '#ffffff'); }
      }
      ctx.strokeStyle = GOLD; ctx.lineWidth = 2; ctx.strokeRect(1, 1, 126, 126);
    });
    paint('mirrorstar', function (ctx) {
      fill(ctx, '#2a3f86');
      for (var k = 0; k < 24; k++) petal(ctx, 64, 64, k * TAU / 24, 62, 7, k % 2 ? '#cfe4f8' : '#f6d98a');
      for (k = 0; k < 16; k++) petal(ctx, 64, 64, k * TAU / 16, 42, 7, k % 2 ? '#ffffff' : '#e87a9a');
      for (k = 0; k < 8; k++) petal(ctx, 64, 64, k * TAU / 8, 24, 6, '#dfeefa');
      disc(ctx, 64, 64, 7, GOLD);
      [[10, 10], [118, 10], [10, 118], [118, 118]].forEach(function (c) { flower(ctx, c[0], c[1], 14, 8, '#dfeefa', GOLD); });
    });
    paint('night', function (ctx) {          // a ceiling painted as the night
      fill(ctx, '#1d3f8f');
      var r = rnd(91);
      for (var i = 0; i < 40; i++) star8(ctx, r() * 128, r() * 128, 2 + r() * 4, 0.4, r() < 0.7 ? '#ffe28a' : '#ffffff');
      ctx.strokeStyle = GOLD; ctx.lineWidth = 4; ctx.strokeRect(2, 2, 124, 124);
      flower(ctx, 64, 64, 20, 12, GOLD, '#fff4c8');
    });
    paint('rosette', function (ctx) {        // a ceiling of lotuses in coffers
      fill(ctx, '#f8e4d0');
      [[32, 32], [96, 32], [32, 96], [96, 96]].forEach(function (c, i) {
        ctx.fillStyle = i % 3 ? TEAL : CRIMSON; ctx.fillRect(c[0] - 27, c[1] - 27, 54, 54);
        flower(ctx, c[0], c[1], 24, 12, WHITE, GOLD); flower(ctx, c[0], c[1], 15, 8, '#ff9ab4', GOLD);
      });
      ctx.strokeStyle = GOLD; ctx.lineWidth = 2.5; ctx.strokeRect(1, 1, 126, 126); line(ctx, [[64, 0], [64, 128]], 2.5, GOLD); line(ctx, [[0, 64], [128, 64]], 2.5, GOLD);
    });
    // ---- cloth
    paint('carpet', function (ctx) {
      fill(ctx, '#8e1830');
      ctx.strokeStyle = GOLD; ctx.lineWidth = 5; ctx.strokeRect(5, 5, 118, 118); ctx.strokeStyle = TEAL; ctx.lineWidth = 6; ctx.strokeRect(13, 13, 102, 102);
      for (var k = 0; k < 10; k++) { flower(ctx, 13 + k * 11.3, 13, 5, 6, '#ffd9a0', CRIMSON); flower(ctx, 13 + k * 11.3, 115, 5, 6, '#ffd9a0', CRIMSON); }
      for (var i = 0; i < 4; i++) for (var j = 0; j < 4; j++) flower(ctx, 34 + i * 20, 34 + j * 20, 8, 8, (i + j) % 2 ? '#f6c84a' : '#ff8a9a', WHITE);
    });
    paint('stripes', function (ctx) {        // an awning: white stripes over whatever cloth it is
      ctx.fillStyle = 'rgba(255,252,244,0.96)';
      for (var k = 0; k < 4; k++) ctx.fillRect(k * 32 + 16, 0, 16, 128);
      ctx.fillStyle = 'rgba(240,184,50,1)'; ctx.fillRect(0, 118, 128, 10);
    });
    paint('bandhani', function (ctx) {       // tie-dye: rings of little dots
      ctx.fillStyle = 'rgba(255,248,232,0.95)';
      for (var i = 0; i < 2; i++) for (var j = 0; j < 2; j++) {
        var x = i * 64 + 32, y = j * 64 + 32;
        [[6, 6], [14, 12], [23, 18]].forEach(function (q) { for (var k = 0; k < q[1]; k++) { var a = k * TAU / q[1]; ctx.fillRect(x + Math.cos(a) * q[0] - 1.6, y + Math.sin(a) * q[0] - 1.6, 3.2, 3.2); } });
      }
      ctx.fillStyle = GOLD; ctx.fillRect(0, 0, 128, 7); ctx.fillRect(0, 121, 128, 7);
    });
    // ---- pictures
    paint('peacock', function (ctx) {
      fill(ctx, '#f6e6c4'); ctx.strokeStyle = GOLD; ctx.lineWidth = 6; ctx.strokeRect(3, 3, 122, 122);
      for (var k = -5; k <= 5; k++) {
        var a = k * 0.24;
        petal(ctx, 64, 96, a, 78, 9, k % 2 ? '#1f8a5a' : '#2aa86a');
        var x = 64 + Math.sin(a) * 66, y = 96 - Math.cos(a) * 66;
        disc(ctx, x, y, 6.5, GOLD); disc(ctx, x, y, 4.6, '#1697e6'); disc(ctx, x, y, 2.4, '#1a2a6a');
      }
      ctx.fillStyle = '#1b55b8'; ctx.beginPath(); ctx.ellipse(64, 98, 13, 18, 0, 0, TAU); ctx.fill();
      ctx.beginPath(); ctx.moveTo(58, 92); ctx.quadraticCurveTo(54, 66, 64, 56); ctx.quadraticCurveTo(74, 66, 70, 92); ctx.fill();
      disc(ctx, 64, 54, 7, '#1b55b8'); disc(ctx, 66, 52, 1.6, '#ffffff'); poly(ctx, [[70, 53], [78, 56], [70, 57]], '#e8a030');
      [-1, 0, 1].forEach(function (s) { line(ctx, [[64, 47], [64 + s * 6, 36]], 1.6, '#1b55b8'); disc(ctx, 64 + s * 6, 36, 2.2, GOLD); });
      line(ctx, [[60, 114], [60, 122]], 2, '#8a5a30'); line(ctx, [[68, 114], [68, 122]], 2, '#8a5a30');
    });
    paint('procession', function (ctx) {     // elephants nose to tail
      fill(ctx, '#f8dcb0'); ctx.fillStyle = '#e2a860'; ctx.fillRect(0, 100, 128, 28); ctx.fillStyle = CRIMSON; ctx.fillRect(0, 0, 128, 8); ctx.fillRect(0, 120, 128, 8);
      [[4, SIX[1]], [68, SIX[4]]].forEach(function (e) {
        var x = e[0];
        ctx.fillStyle = '#8a8c98'; ctx.fillRect(x + 8, 50, 38, 34); ctx.fillRect(x + 8, 80, 9, 24); ctx.fillRect(x + 34, 80, 9, 24); ctx.fillRect(x + 42, 46, 16, 22);
        ctx.fillRect(x + 54, 60, 5, 34); ctx.fillStyle = '#767886'; ctx.fillRect(x + 40, 50, 9, 18);
        ctx.fillStyle = e[1]; ctx.fillRect(x + 12, 46, 26, 26); ctx.fillStyle = GOLD; ctx.fillRect(x + 12, 68, 26, 4); ctx.fillRect(x + 44, 46, 13, 4);
        poly(ctx, [[x + 12, 46], [x + 14, 26], [x + 36, 26], [x + 38, 46]], GOLD); poly(ctx, [[x + 10, 28], [x + 25, 12], [x + 40, 28]], CRIMSON);
        ctx.fillStyle = WHITE; ctx.fillRect(x + 55, 66, 8, 3);
      });
    });
    var portrait = function (name, bg, coat, turban, plume, extra) {
      paint(name, function (ctx) {
        fill(ctx, bg); ctx.fillStyle = 'rgba(255,255,255,0.10)'; ctx.fillRect(12, 0, 16, 100); ctx.fillRect(100, 0, 16, 100);
        poly(ctx, [[14, 128], [24, 96], [50, 84], [78, 84], [104, 96], [114, 128]], coat);
        ctx.fillStyle = '#c98a5c'; ctx.beginPath(); ctx.ellipse(64, 58, 19, 25, 0, 0, TAU); ctx.fill(); ctx.fillRect(56, 76, 16, 12);
        if (extra !== 'lady') { ctx.fillStyle = turban; ctx.beginPath(); ctx.ellipse(64, 34, 27, 17, -0.08, 0, TAU); ctx.fill(); ctx.fillStyle = 'rgba(0,0,0,0.16)'; for (var k = 0; k < 4; k++) { ctx.beginPath(); ctx.ellipse(64, 34 + k * 3.4 - 5, 26, 7, -0.25, 0.2, 2.9); ctx.fill(); } }
        else { ctx.fillStyle = turban; ctx.beginPath(); ctx.moveTo(34, 118); ctx.quadraticCurveTo(28, 30, 64, 24); ctx.quadraticCurveTo(100, 30, 94, 118); ctx.lineTo(82, 100); ctx.quadraticCurveTo(90, 44, 64, 38); ctx.quadraticCurveTo(38, 44, 46, 100); ctx.closePath(); ctx.fill(); }
        disc(ctx, 64, extra === 'lady' ? 40 : 32, 4.5, plume); line(ctx, [[64, 30], [70, 10]], 3, '#ffffff'); 
        ctx.fillStyle = '#2a1a14'; ctx.fillRect(52, 54, 8, 3.4); ctx.fillRect(68, 54, 8, 3.4); ctx.fillRect(51, 48, 10, 2.4); ctx.fillRect(67, 48, 10, 2.4);
        ctx.strokeStyle = '#a8683e'; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(64, 56); ctx.lineTo(61, 67); ctx.lineTo(66, 68); ctx.stroke();
        ctx.strokeStyle = '#8a2a2a'; ctx.beginPath(); ctx.arc(64, 70, 6, 0.4, 2.7); ctx.stroke();
        for (var p = 0; p < 9; p++) disc(ctx, 40 + p * 6, 92 + Math.sin(p / 8 * Math.PI) * 12, 2.6, '#fdf8f0');
        disc(ctx, 64, 107, 4.6, plume);
        if (extra === 'tache') { ctx.fillStyle = '#2a1a14'; ctx.beginPath(); ctx.moveTo(64, 68); ctx.quadraticCurveTo(50, 62, 38, 72); ctx.quadraticCurveTo(50, 76, 64, 71); ctx.quadraticCurveTo(78, 76, 90, 72); ctx.quadraticCurveTo(78, 62, 64, 68); ctx.fill(); }
      });
    };
    portrait('king', '#2f5a4a', '#e8c860', CRIMSON, '#35c84a', 'tache');
    portrait('grandfather', '#5a2a3a', '#f4f0e8', '#ff7f11', '#1697e6', 'tache');
    portrait('queen', '#274a7a', '#b81f6a', '#ff2d87', GOLD, 'lady');
    portrait('stern', '#6a4a2a', '#2a4fae', '#ffd21c', CRIMSON, '');
    paint('lace_screen', function (ctx) {    // a carved sandal-wood screen
      fill(ctx, '#7a4a28');
      for (var i = 0; i < 4; i++) for (var j = 0; j < 4; j++) { star8(ctx, i * 32 + 16, j * 32 + 16, 14, 0.6, '#3a2014'); star8(ctx, i * 32 + 16, j * 32 + 16, 9, 0.6, '#c08048'); }
      ctx.strokeStyle = GOLD; ctx.lineWidth = 4; ctx.strokeRect(2, 2, 124, 124);
    });
    paint('door', function (ctx) {           // a studded palace door
      fill(ctx, '#7a4524');
      for (var i = 0; i < 4; i++) for (var j = 0; j < 6; j++) {
        ctx.fillStyle = '#5e3318'; ctx.fillRect(i * 32 + 3, j * 21.3 + 3, 26, 15.3); ctx.fillStyle = '#8f5730'; ctx.fillRect(i * 32 + 6, j * 21.3 + 5, 20, 11);
        poly(ctx, [[i * 32 + 16, j * 21.3 + 3], [i * 32 + 21, j * 21.3 + 10], [i * 32 + 16, j * 21.3 + 17], [i * 32 + 11, j * 21.3 + 10]], GOLD);
      }
      ctx.strokeStyle = GOLD; ctx.lineWidth = 4; ctx.strokeRect(2, 2, 124, 124);
    });
    paint('kingdom', function (ctx) {        // the map on the Map Room's wall
      fill(ctx, '#f0dcae'); ctx.strokeStyle = '#8a5a30'; ctx.lineWidth = 3; ctx.strokeRect(3, 3, 122, 122);
      ctx.strokeStyle = '#3a8ac0'; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(70, 6); ctx.quadraticCurveTo(50, 40, 66, 62); ctx.quadraticCurveTo(80, 84, 56, 122); ctx.stroke();
      ctx.fillStyle = '#7cc0ea'; ctx.beginPath(); ctx.ellipse(60, 92, 16, 9, 0.3, 0, TAU); ctx.fill();
      [[20, 30], [32, 24], [44, 32], [94, 26], [106, 34], [98, 44]].forEach(function (m) { poly(ctx, [[m[0] - 8, m[1] + 8], [m[0], m[1] - 6], [m[0] + 8, m[1] + 8]], '#c08a50'); });
      line(ctx, [[8, 70], [30, 66], [64, 62], [96, 74], [120, 70]], 1.8, CRIMSON); poly(ctx, [[60, 68], [60, 52], [64, 46], [68, 52], [68, 68]], '#e0605c');
      ctx.fillStyle = '#5a3520'; ctx.font = 'bold 9px Georgia'; ctx.textAlign = 'center'; ctx.fillText('RANG MAHAL', 64, 80); ctx.font = '8px Georgia'; ctx.fillText('here be tigers', 98, 58); ctx.fillText('dunes', 24, 90);
      ctx.fillText('(one tiger)', 98, 66); star8(ctx, 106, 106, 12, 0.4, null, '#8a5a30', 1.6);
    });
    paint('hours', function (ctx) {          // the scale on the observatory's arcs
      fill(ctx, '#f8f2e4'); ctx.fillStyle = '#3a3a42';
      for (var k = 0; k <= 32; k++) { var h = k % 8 ? (k % 4 ? 18 : 34) : 60; ctx.fillRect(k * 4 - 0.7, 0, 1.6, h); }
      ctx.font = 'bold 26px Georgia'; ctx.textAlign = 'center'; ctx.fillText('VI', 22, 92); ctx.fillText('IX', 64, 92); ctx.fillText('XII', 104, 92);
      ctx.fillStyle = CRIMSON; ctx.fillRect(0, 108, 128, 6);
    });
    paint('hills', function (ctx) {          // the Aravallis: ribs of rock and thorn, over whatever colour the hill is
      var r = rnd(5);
      for (var i = 0; i < 34; i++) { ctx.fillStyle = ['rgba(120,70,40,0.28)', 'rgba(255,225,190,0.26)', 'rgba(110,60,40,0.22)', 'rgba(110,120,50,0.42)'][(r() * 4) | 0]; var x = r() * 128, y = r() * 128; ctx.fillRect(x, y, 6 + r() * 22, 4 + r() * 9); }
    });
    paint('house', function (ctx) {          // a house in the town: windows, a string course
      ctx.fillStyle = 'rgba(255,250,240,0.95)'; ctx.fillRect(0, 0, 128, 6); ctx.fillRect(0, 62, 128, 4);
      for (var i = 0; i < 3; i++) for (var j = 0; j < 2; j++) {
        var x = 12 + i * 40, y = 18 + j * 58;
        ctx.fillStyle = 'rgba(255,250,240,0.95)'; ctx.beginPath(); ctx.moveTo(x, y + 34); ctx.lineTo(x, y + 10); ctx.quadraticCurveTo(x + 12, y - 8, x + 24, y + 10); ctx.lineTo(x + 24, y + 34); ctx.fill();
        ctx.fillStyle = (i + j) % 2 ? '#4a6a8a' : TEAL_DARK; ctx.beginPath(); ctx.moveTo(x + 4, y + 31); ctx.lineTo(x + 4, y + 12); ctx.quadraticCurveTo(x + 12, y - 1, x + 20, y + 12); ctx.lineTo(x + 20, y + 31); ctx.fill();
      }
    });
    paint('rangoli', function (ctx) {        // a quarter of a great flower, its heart at the bottom right
      fill(ctx, '#f6e2c0');
      ctx.save(); ctx.translate(128, 128);
      [[122, SIX[1]], [114, WHITE], [108, SIX[0]]].forEach(function (c) { disc(ctx, 0, 0, c[0], c[1]); });
      for (var k = 0; k <= 8; k++) { petal(ctx, 0, 0, -k * Math.PI / 16, 106, 17, k % 2 ? SIX[4] : SIX[2]); petal(ctx, 0, 0, -k * Math.PI / 16, 92, 9, k % 2 ? WHITE : SIX[1]); }
      disc(ctx, 0, 0, 60, WHITE); disc(ctx, 0, 0, 55, SIX[3]);
      for (k = 0; k <= 6; k++) { petal(ctx, 0, 0, -k * Math.PI / 12, 52, 12, k % 2 ? SIX[5] : SIX[1]); petal(ctx, 0, 0, -k * Math.PI / 12, 40, 6, WHITE); }
      disc(ctx, 0, 0, 22, SIX[2]); disc(ctx, 0, 0, 12, CRIMSON);
      for (k = 0; k < 12; k++) { var a = Math.PI + k / 11 * Math.PI / 2; disc(ctx, Math.cos(a) * 118, Math.sin(a) * 118, 3, SIX[k % 6]); }
      ctx.restore(); flower(ctx, 18, 18, 14, 8, SIX[5], SIX[2]);
    });
    paint('clouds', function (ctx) {         // the Monsoon Pavilion's: clouds and rain
      fill(ctx, INDIGO); ctx.fillStyle = '#dfeaf6'; ctx.fillRect(0, 0, 128, 7); ctx.fillRect(0, 121, 128, 7);
      [[20, 52], [84, 62]].forEach(function (c) {
        [[0, 0, 15], [17, -7, 19], [35, 1, 14], [17, 7, 15]].forEach(function (q) { disc(ctx, c[0] + q[0], c[1] + q[1], q[2], WHITE); });
        for (var k = 0; k < 6; k++) line(ctx, [[c[0] + k * 8 - 4, c[1] + 24], [c[0] + k * 8 - 8, c[1] + 42]], 2.4, '#7cc0ea');
      });
    });
    paint('swan', function (ctx) {           // the maker's poster
      fill(ctx, '#f8ecd0'); ctx.strokeStyle = CRIMSON; ctx.lineWidth = 5; ctx.strokeRect(4, 4, 120, 120);
      ctx.fillStyle = '#c8ccd8'; ctx.beginPath(); ctx.ellipse(70, 70, 40, 17, 0, 0, TAU); ctx.fill(); ctx.lineWidth = 9; ctx.strokeStyle = '#c8ccd8'; ctx.beginPath(); ctx.moveTo(36, 66); ctx.quadraticCurveTo(16, 50, 28, 30); ctx.stroke();
      disc(ctx, 30, 28, 7, '#c8ccd8'); poly(ctx, [[24, 27], [12, 31], [24, 32]], '#e87a2a'); disc(ctx, 50, 86, 10, '#2a2a30'); disc(ctx, 94, 86, 10, '#2a2a30'); disc(ctx, 50, 86, 5, GOLD); disc(ctx, 94, 86, 5, GOLD);
      ctx.fillStyle = MAROON; ctx.font = 'bold 13px Georgia'; ctx.textAlign = 'center'; ctx.fillText('THE SWAN', 72, 22); ctx.font = '9px Georgia'; ctx.fillText('it does not swim.', 66, 108); ctx.fillText('he has tried.', 66, 118);
    });
    paint('beds', function (ctx) {           // a bed of flowers from above
      fill(ctx, '#2f8a3c'); var r = rnd(17);
      for (var i = 0; i < 70; i++) { ctx.fillStyle = ['#46a84e', '#267032', '#5cc05c'][(r() * 3) | 0]; ctx.fillRect(r() * 124, r() * 124, 5, 5); }
    });
    // ---- light and stains: cut-outs that lie on the floors and walls
    paint('sun', function (ctx) {            // sun through a cusped arch
      ctx.fillStyle = 'rgba(255,240,190,0.62)'; cuspPath(ctx, 0); ctx.lineTo(0, 130); ctx.fill();
      ctx.globalCompositeOperation = 'destination-out'; var g = ctx.createLinearGradient(0, 60, 0, 128); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(0,0,0,0.25)'); ctx.fillStyle = g; ctx.fillRect(0, 0, 128, 128);
      ctx.globalCompositeOperation = 'source-over';
    });
    paint('sunlace', function (ctx) {        // sun through stone lace
      ctx.fillStyle = 'rgba(255,238,180,0.66)';
      for (var i = 0; i < 6; i++) for (var j = 0; j < 6; j++) star8(ctx, i * 21.3 + 10.6, j * 21.3 + 10.6, 9, 0.66, 'rgba(255,238,180,0.66)');
    });
    paint('shade', function (ctx) {          // the shade at a wall's foot
      var g = ctx.createLinearGradient(0, 0, 0, 128); g.addColorStop(0, 'rgba(60,40,90,0.42)'); g.addColorStop(0.5, 'rgba(60,40,90,0.14)'); g.addColorStop(1, 'rgba(60,40,90,0)');
      ctx.fillStyle = g; ctx.fillRect(0, 0, 128, 128);
    });
    SIX.forEach(function (c, k) {
      paint('splash' + k, function (ctx) {   // powder where somebody was hit
        var r = rnd(101 + k * 13); ctx.fillStyle = c;
        ctx.globalAlpha = 0.86; ctx.beginPath();
        for (var a = 0; a < 26; a++) { var q = 26 + r() * 22; ctx[a ? 'lineTo' : 'moveTo'](64 + Math.cos(a / 26 * TAU) * q, 64 + Math.sin(a / 26 * TAU) * q); }
        ctx.closePath(); ctx.fill();
        for (a = 0; a < 46; a++) { var b = r() * TAU, d = 34 + r() * 28; ctx.globalAlpha = 0.5 + r() * 0.45; disc(ctx, 64 + Math.cos(b) * d, 64 + Math.sin(b) * d, 1.2 + r() * 4.4, c); }
        ctx.globalAlpha = 1;
      });
      paint('hand' + k, function (ctx) {     // a hand, printed
        ctx.fillStyle = c; ctx.strokeStyle = c; ctx.lineCap = 'round'; ctx.globalAlpha = 0.95;
        ctx.beginPath(); ctx.ellipse(64, 84, 23, 25, 0, 0, TAU); ctx.fill();
        [[47, 66, 38, 34, 11], [58, 60, 55, 20, 12], [70, 60, 73, 18, 12], [82, 66, 91, 32, 11], [84, 92, 108, 72, 13]].forEach(function (f) { ctx.lineWidth = f[4]; ctx.beginPath(); ctx.moveTo(f[0], f[1]); ctx.lineTo(f[2], f[3]); ctx.stroke(); });
        ctx.globalCompositeOperation = 'destination-out'; ctx.lineWidth = 2; ctx.strokeStyle = 'rgba(0,0,0,0.7)';
        [[[46, 78], [62, 92], [84, 84]], [[48, 90], [64, 100], [80, 96]], [[56, 68], [58, 84], [52, 98]]].forEach(function (l) { ctx.beginPath(); ctx.moveTo(l[0][0], l[0][1]); ctx.quadraticCurveTo(l[1][0], l[1][1], l[2][0], l[2][1]); ctx.stroke(); });
        ctx.globalCompositeOperation = 'source-over'; ctx.globalAlpha = 1;
      });
    });
    paint('petals', function (ctx) {         // marigolds strewn about
      var r = rnd(61);
      for (var i = 0; i < 46; i++) { var x = 8 + r() * 112, y = 8 + r() * 112; petal(ctx, x, y, r() * TAU, 7 + r() * 5, 4, ['#ff9a1a', '#ffc21c', '#ff6a1a', '#ff5a9a'][(r() * 4) | 0]); }
      flower(ctx, 40, 50, 9, 10, '#ff9a1a', '#ff6a1a'); flower(ctx, 88, 84, 10, 10, '#ffc21c', '#ff8a1a'); flower(ctx, 92, 34, 7, 10, '#ff6a1a', '#ffc21c');
    });
    paint('ripple', function (ctx) {         // light on water
      ctx.strokeStyle = 'rgba(255,255,255,0.62)'; ctx.lineWidth = 2.2; var r = rnd(23);
      for (var i = 0; i < 15; i++) { var x = r() * 110, y = r() * 124, l = 12 + r() * 26; ctx.beginPath(); ctx.moveTo(x, y); ctx.quadraticCurveTo(x + l / 2, y - 5, x + l, y); ctx.stroke(); }
    });
    // ---- what an elephant wears
    paint('brow', function (ctx) {
      fill(ctx, '#8d8f9c');
      poly(ctx, [[20, 0], [108, 0], [96, 60], [64, 112], [32, 60]], CRIMSON); line(ctx, [[20, 0], [32, 60], [64, 112], [96, 60], [108, 0]], 6, GOLD);
      flower(ctx, 64, 34, 22, 10, '#ffd21c', CRIMSON); flower(ctx, 64, 34, 12, 8, WHITE, GOLD); flower(ctx, 38, 14, 9, 8, WHITE, GOLD); flower(ctx, 90, 14, 9, 8, WHITE, GOLD); flower(ctx, 64, 78, 11, 8, '#35c84a', GOLD);
      [[12, 70, 1], [116, 70, 4], [18, 100, 2], [110, 100, 3]].forEach(function (d) { for (var k = 0; k < 6; k++) disc(ctx, d[0] + Math.cos(k) * 7, d[1] + Math.sin(k) * 7, 2.6, SIX[d[2]]); });
    });
    paint('hide', function (ctx) {           // chalked flowers and dots on grey
      var r = rnd(77);
      for (var i = 0; i < 9; i++) flower(ctx, 14 + r() * 100, 14 + r() * 100, 9 + r() * 5, 8, SIX[(r() * 6) | 0], WHITE);
      for (i = 0; i < 60; i++) disc(ctx, r() * 128, r() * 128, 1.6, i % 2 ? WHITE : SIX[i % 6]);
    });
    paint('jhul', function (ctx) {           // the cloth on its back
      fill(ctx, '#a81834'); ctx.fillStyle = GOLD; ctx.fillRect(0, 0, 128, 7); ctx.fillRect(0, 108, 128, 20); ctx.fillStyle = TEAL; ctx.fillRect(0, 96, 128, 10);
      for (var k = 0; k < 8; k++) { petal(ctx, 8 + k * 16, 126, 0, 16, 6, CRIMSON); flower(ctx, 8 + k * 16, 101, 5, 6, '#ffd21c', CRIMSON); }
      for (var i = 0; i < 4; i++) for (var j = 0; j < 3; j++) flower(ctx, 16 + i * 32, 24 + j * 26, 10, 8, (i + j) % 2 ? GOLD : '#ff9ab4', WHITE);
    });
  }
  if (T && T.registerPainter) {
    // ---- under the lake: a wall of little tiles, and what swims on it
    var mosaic = function (ctx, a, b, seed) {
      var r = rnd(seed);
      fill(ctx, a);
      for (var i = 0; i < 16; i++) for (var j = 0; j < 16; j++) { ctx.globalAlpha = r() * 0.5; ctx.fillStyle = r() > 0.5 ? b : '#ffffff'; ctx.fillRect(i * 8 + 0.6, j * 8 + 0.6, 6.8, 6.8); }
      ctx.globalAlpha = 1;
    };
    var swim = function (ctx, x, y, s, c, fin, left) {
      ctx.save(); ctx.translate(x, y); ctx.scale(left ? -s : s, s);
      poly(ctx, [[-15, 0], [-27, -10], [-23, 0], [-27, 10]], fin); poly(ctx, [[-4, -8], [4, -16], [9, -6]], fin); poly(ctx, [[-4, 8], [2, 14], [7, 6]], fin);
      ctx.fillStyle = c; ctx.beginPath(); ctx.ellipse(0, 0, 18, 9.5, 0, 0, TAU); ctx.fill();
      for (var k = 0; k < 4; k++) line(ctx, [[-9 + k * 5, -6], [-6 + k * 5, 0], [-9 + k * 5, 6]], 1.4, 'rgba(255,255,255,0.7)');
      disc(ctx, 11, -2.5, 2.4, '#ffffff'); disc(ctx, 11.6, -2.5, 1.2, '#1a2a4a');
      ctx.restore();
    };
    var edge = function (ctx, c, d) { ctx.strokeStyle = c; ctx.lineWidth = 5; ctx.strokeRect(2.5, 2.5, 123, 123); ctx.strokeStyle = d; ctx.lineWidth = 2; ctx.strokeRect(7, 7, 114, 114); };
    paint('fishes', function (ctx) {
      mosaic(ctx, '#1f8fa8', '#7fe0e8', 5);
      [[30, 128, 24, 70], [96, 128, 104, 60]].forEach(function (s) { ctx.strokeStyle = '#1f7a4a'; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(s[0], s[1]); ctx.quadraticCurveTo(s[0] + 10, 100, s[2], s[3]); ctx.stroke(); petal(ctx, s[2] + 3, 104, 0.9, 20, 7, '#2f9a5a'); });
      swim(ctx, 48, 34, 1.05, '#ff8a2a', '#ffd21c'); swim(ctx, 84, 70, 1.25, '#ff4f92', '#ffffff', true); swim(ctx, 40, 98, 0.9, '#ffd21c', '#ff7a2a');
      [[70, 20], [76, 34], [20, 60], [108, 44], [70, 104]].forEach(function (p) { ctx.strokeStyle = '#ffffff'; ctx.lineWidth = 1.4; ctx.beginPath(); ctx.arc(p[0], p[1], 3.4, 0, TAU); ctx.stroke(); });
      edge(ctx, GOLD, '#fffaf0');
    });
    paint('pond', function (ctx) {
      mosaic(ctx, '#2a6fb8', '#8fd0f4', 9);
      [[30, 44], [94, 30], [66, 78]].forEach(function (p, i) { ctx.fillStyle = i % 2 ? '#3fae5a' : '#2f9a4a'; ctx.beginPath(); ctx.ellipse(p[0], p[1] + 12, 24, 9, 0, 0.3, TAU - 0.1); ctx.lineTo(p[0], p[1] + 12); ctx.fill(); });
      [[30, 46], [94, 32], [66, 80]].forEach(function (p, i) { for (var k = -3; k <= 3; k++) petal(ctx, p[0], p[1] + 8, k * 0.42, 26 - Math.abs(k) * 2, 7, k % 2 ? '#ffd0e0' : '#ff7ab0'); disc(ctx, p[0], p[1] + 5, 4, GOLD); });
      for (var k = 0; k < 5; k++) line(ctx, [[8, 104 + k * 5], [34, 101 + k * 5], [64, 106 + k * 5], [96, 101 + k * 5], [120, 105 + k * 5]], 1.6, 'rgba(255,255,255,0.55)');
      edge(ctx, GOLD, '#fffaf0');
    });
    // ---- fish scales, sea green to blue, for the walls round the column
    paint('scales', function (ctx) {
      fill(ctx, '#1f8fa0');
      var c = ['#2aa8b4', '#1f86b0', '#35bfae', '#2a72b4', '#58d0c0'], r = rnd(3);
      for (var j = 0; j <= 8; j++) for (var i = -1; i <= 8; i++) {
        var x = i * 16 + (j % 2 ? 8 : 0) + 8, y = j * 16;
        ctx.beginPath(); ctx.arc(x, y, 9.4, 0, Math.PI); ctx.closePath(); ctx.fillStyle = c[(r() * 5) | 0]; ctx.fill(); ctx.strokeStyle = 'rgba(255,244,200,0.75)'; ctx.lineWidth = 1.3; ctx.stroke();
      }
    });
    // ---- a niche of bottles, in every colour there is
    paint('bottles', function (ctx) {
      ctx.fillStyle = '#7a3a24'; ctx.beginPath(); ctx.moveTo(10, 126); ctx.lineTo(10, 50); ctx.quadraticCurveTo(12, 26, 36, 22); ctx.quadraticCurveTo(54, 18, 64, 4); ctx.quadraticCurveTo(74, 18, 92, 22); ctx.quadraticCurveTo(116, 26, 118, 50); ctx.lineTo(118, 126); ctx.closePath(); ctx.fill();
      ctx.strokeStyle = WHITE; ctx.lineWidth = 4; ctx.stroke();
      var r = rnd(17);
      [56, 90, 122].forEach(function (y, row) {
        ctx.fillStyle = '#f4e0c0'; ctx.fillRect(13, y, 102, 3.5);
        for (var i = 0; i < 7; i++) {
          var x = 20 + i * 13.6, h = 14 + r() * 8, c = SIX[(i * 5 + row * 2) % 6];
          if (row === 0 && (i === 0 || i === 6)) continue;
          ctx.fillStyle = c; ctx.beginPath(); ctx.ellipse(x + 4, y - h * 0.34, 5.2, h * 0.36, 0, 0, TAU); ctx.fill(); ctx.fillRect(x + 2.2, y - h, 3.6, h * 0.5);
          ctx.fillStyle = GOLD; ctx.fillRect(x + 1.6, y - h - 2.4, 4.8, 3); ctx.fillStyle = 'rgba(255,255,255,0.6)'; ctx.fillRect(x + 1.4, y - h * 0.5, 1.6, h * 0.3);
        }
      });
    });
    // ---- a parapet's face: a row of little blind arches, a flower in each
    paint('blind', function (ctx) {
      for (var k = 0; k < 5; k++) {
        var x = 12.8 + k * 25.6;
        ctx.beginPath(); ctx.moveTo(x - 9, 112); ctx.lineTo(x - 9, 58); ctx.quadraticCurveTo(x - 8, 34, x, 18); ctx.quadraticCurveTo(x + 8, 34, x + 9, 58); ctx.lineTo(x + 9, 112); ctx.closePath();
        ctx.fillStyle = 'rgba(216,96,92,0.55)'; ctx.fill(); ctx.strokeStyle = WHITE; ctx.lineWidth = 2.4; ctx.stroke();
        ctx.save(); ctx.translate(x, 76); ctx.scale(0.42, 1); flower(ctx, 0, 0, 15, 8, WHITE, CRIMSON); ctx.restore();
      }
      ctx.fillStyle = WHITE; ctx.fillRect(0, 118, 128, 5); ctx.fillRect(0, 5, 128, 4);
    });
    // ---- straw on a stable floor
    paint('straw', function (ctx) {
      var r = rnd(23);
      for (var k = 0; k < 150; k++) { var x = r() * 128, y = r() * 128, a = r() * TAU, l = 6 + r() * 12; line(ctx, [[x, y], [x + Math.cos(a) * l, y + Math.sin(a) * l]], 1.6, ['#f0c84a', '#d8a838', '#fff0a8'][k % 3]); }
    });
    // ---- a wall painted with a garden: cypresses, birds, a stream
    paint('grove', function (ctx) {
      ctx.fillStyle = '#fff2dc'; ctx.fillRect(4, 4, 120, 120);
      ctx.fillStyle = '#8fd0a0'; ctx.fillRect(8, 92, 112, 28);
      [22, 64, 106].forEach(function (x, i) { ctx.fillStyle = i % 2 ? '#2f8a4a' : '#246a3a'; ctx.beginPath(); ctx.ellipse(x, 62, 9, 36, 0, 0, TAU); ctx.fill(); ctx.fillStyle = '#7a4a2a'; ctx.fillRect(x - 2, 96, 4, 8); });
      [43, 85].forEach(function (x, i) { ctx.strokeStyle = '#8a5a34'; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(x, 104); ctx.quadraticCurveTo(x + 4, 76, x, 56); ctx.stroke(); for (var k = 0; k < 7; k++) flower(ctx, x + Math.cos(k * 0.9) * 13, 54 + Math.sin(k * 0.9) * 13, 6, 6, [SIX[1], SIX[0]][i], GOLD); });
      for (var k = 0; k < 3; k++) line(ctx, [[8, 110 + k * 4], [40, 107 + k * 4], [72, 111 + k * 4], [120, 107 + k * 4]], 2, '#58b8e0');
      poly(ctx, [[50, 26], [62, 20], [60, 28], [70, 30], [58, 33]], SIX[4]); poly(ctx, [[92, 18], [80, 14], [83, 21], [74, 24], [86, 26]], SIX[5]);
      edge(ctx, CRIMSON, GOLD);
    });
  }

  // ================================================================ Holi
  /* What the whole place knows of the festival: how far the colours are in
     (0 to 1), how many times it has come round this case, how long it has been
     going.  The twist's client half (below) keeps it; the scenery reads it. */
  var Holi = { on: false, level: 0, n: 0, age: 0, warn: false };

  var Rigs = global.Rigs, W = global.WdRig;
  if (Rigs && W) {
    var frame = Rigs.frame, child = Rigs.child, point = Rigs.point, hash = Rigs.hash;
    var person = W.person, pose = W.pose, mix = W.mix, grip = W.grip, HATS = W.HATS, WEAR = W.WEAR, PROPS = W.PROPS;
    var Z0 = frame([0, 0, 0], 0, 1);
    var clamp = Rigs.clamp;
    var lerp = function (a, b, k) { return a + (b - a) * k; };
    var smooth = function (k) { k = clamp(k, 0, 1); return k * k * (3 - 2 * k); };
    var frac = function (x) { return x - Math.floor(x); };
    // one colour on its way to another, in twelve steps (so few are ever made)
    var blends = {};
    var blend = function (a, b, k) {
      k = Math.round(clamp(k, 0, 1) * 12);
      if (!k) return a;
      var key = a + b + k;
      if (blends[key]) return blends[key];
      var x = parseInt(a.slice(1), 16), y = parseInt(b.slice(1), 16), out = 0;
      for (var s = 16; s >= 0; s -= 8) out |= Math.round(((x >> s) & 255) + (((y >> s) & 255) - ((x >> s) & 255)) * k / 12) << s;
      return (blends[key] = '#' + ((1 << 24) | out).toString(16).slice(1));
    };
    var near = function (ctx, p, r) {
      var v = ctx.viewer ? ctx.viewer() : null;
      return !!(v && v.eye && Math.hypot(v.eye[0] - p[0], v.eye[1] - p[1], v.eye[2] - p[2]) < r);
    };
    /* How far away each kind is worth drawing and how near its small parts
       are, and where it is: 'o' out under the sky (so not to be seen from the
       cool rooms, but from the pool), 'u' down in them. */
    var REACH = {
      river: [280, 120, 'o'], lotus: [150, 70, 'o'], works: [80, 60, ''], rain: [260, 70, 'o'], elephant: [300, 90, 'o'], peacock: [150, 60, 'o'],
      throne: [80, 60, ''], monkeys: [150, 80, 'o'], swan: [70, 60, 'o'], train: [46, 46, ''], dancers: [230, 110, 'o'], musician: [130, 60, 'o'],
      drummer: [170, 70, 'o'], swing: [200, 70, 'o'], washing: [200, 80, 'o'], punkah: [46, 46, ''], bed: [46, 46, ''], kite: [320, 120, 'o'],
      pigeons: [260, 120, 'o'], dove: [320, 320, 'o'], fish: [70, 70, ''], column: [60, 50, ''], koi: [60, 46, ''], lotuses: [150, 60, 'o'], tank: [60, 60, 'u'],
      parrots: [140, 90, 'o'], butterflies: [150, 80, 'o'], barge: [240, 120, 'o'], boats: [260, 110, 'o'], sweets: [44, 40, ''], stills: [60, 44, 'u'],
      garlands: [220, 76, 'o'], mirrors: [44, 40, ''], sundial: [150, 90, 'o'], guard: [90, 60, 'o'], portrait: [40, 40, ''], crowd: [220, 120, 'o'],
      shafts: [130, 90, 'u'], flames: [999, 999, ''], falcons: [110, 60, 'o'], bath: [40, 40, ''], glints: [40, 40, ''], puppets: [34, 30, ''], banners: [420, 200, 'o'], hookah: [30, 30, ''], farside: [900, 400, 'o'], stains: [260, 200, '']
    };
    var HOME = [0, 0];                     // the middle of the map, in the world
    /* The palace is thirty high: from the ground on one side of it nobody sees
       what goes on on the other.  Its sides, its court and its wings, and who
       sees what from which (through the porches and down the hall, a little). */
    var SEEN = { n: 'n c w e N', w: 'w W n s', e: 'e E n s', s: 's S w e W E', c: 'c n S W E N', W: 'W w c N', E: 'E e c N', S: 'S s c W E', N: 'N n c w e W E' };
    var side = function (x, z) {
      return z < -36 ? 'n' : x < -64 ? 'w' : x > 64 ? 'e' : z > 58 ? 's' : z > 36 ? 'S' : x < -42 ? (z < -13 ? 'N' : 'W') : x > 42 ? (z < -13 ? 'N' : 'E') : 'c';
    };
    var behind = function (e, p) {
      if (e[1] > 30 || p[1] > 30) return false;
      var ex = e[0] - HOME[0], ez = e[2] - HOME[1], x = p[0] - HOME[0], z = p[2] - HOME[1], a = side(ex, ez), b = side(x, z);
      if (SEEN[a].indexOf(b) >= 0) return false;
      if ((a === 'c' || a === 'W' || a === 'E') && (b === 'w' || b === 'e')) return Math.abs(ez) > 14 || Math.abs(z) > 30;
      if ((a === 'c' || a === 'S') && b === 's' || a === 'S' && b === 'n') return Math.abs(ex) > 16 || Math.abs(x) > 44;
      return true;
    };
    var reg = function (name, fn) {
      var far = REACH[name][0], fine = REACH[name][1], where = REACH[name][2];
      Rigs.register('rangmahal_' + name, function (spec, ctx) {
        var rig = fn(spec, ctx), draw = rig.draw;
        rig.draw = function (pen, t, c) {
          var e = pen.eye, d = pen.away(rig.at);
          if (d > far) return;
          if (e && where) {
            var low = e[1] < -4.2, well = Math.abs(e[0] - HOME[0]) < 24 && Math.abs(e[2] - HOME[1]) < 20;
            if (where === 'u' ? !low : low && !well) return;
            if (where === 'o' && !low && behind(e, rig.at)) return;
          }
          pen.near = d < fine;
          draw(pen, t, c);
        };
        return rig;
      });
    };
    /* Everybody is in their best whites with a bright sash, and by the end of
       the day nobody is: a dab of powder in the morning, more at every Holi. */
    var SPOTS = [[0.25, 1.25, 1], [-0.3, 0.9, -1], [-0.35, 0.75, 1], [0.3, 1.5, -1], [0.1, 1.9, 1], [0.0, 0.5, -1]];
    var whites = function (c, seed, top) {
      return [WEAR.waistcoat(top || '#fffaf0'), function (pen, fr) {
        pen.part(fr.pelvis, 'rbox', [0, 0.2, 0], [2.1, 0.42, 1.18], c);
        if (!pen.near) return;
        pen.part(fr.pelvis, 'box', [0.72, -0.5, 0.58], [0.36, 1.2, 0.08], c, { rz: 0.08 });
        for (var i = 0, n = 2 + Math.min(4, Math.round(Holi.n * 1.3 + Holi.level)); i < n && i < 6; i++) {
          var q = SPOTS[i], k = Math.floor(hash(seed * 7.3 + i * 3.1) * 6), s = 1.2 + hash(seed + i) * 0.7;
          pen.part(fr.trunk, 'box', [q[0], q[1], q[2] * (0.64 + i * 0.012)], [s, s, 0.02], '#ffffff', { a: -1, dec: 'rangmahal_splash' + k, ry: q[2] < 0 ? Math.PI : 0 });
        }
      }];
    };
    // (the pictures' own switch: an event can call Holi up with no game round it)
    var called = function (kind, msg) { if (kind === 'rangmahal_holi') { Holi.level = msg.level; Holi.n = msg.n || 0; Holi.age = msg.age || 0; Holi.on = msg.level > 0.5; } };

    // =========================================================== the river
    /* From the spring to the pool: glints on the still water, a sheet on every
       step and over every fall, foam where it lands; down the ghats, out into
       the lake.  On Holi the six colours come down it behind one front. */
    reg('river', function (spec) {
      var X = spec.p[0], Z = spec.p[2] + 20, f = frame([X, 0, Z], 0, 1);
      HOME = [X, Z];
      // [z from, z to, its face, how far down the stream it begins]
      var still = [[-90, -46, 11.6, 0], [-36, -28, 5.6, 56], [-27.7, -23, 2.6, 66], [-22.7, -16, -0.26, 74]];
      var falls = [[-27.86, 5.56, 2.6, 64], [-22.86, 2.56, -0.28, 72], [-15.9, -0.3, -11.5, 81]];
      return {
        radius: 150, event: called,
        draw: function (pen, t) {
          var L = Holi.level, front = Holi.on ? Holi.age * 26 : 999, i, k, z;
          var tint = function (i, base, s0) { return front > s0 ? blend(base, SIX[(i % 6 + 6) % 6], L * 0.9) : base; };
          still.forEach(function (q, qi) {
            var len = q[1] - q[0];
            if (L > 0.03 && front > q[3]) {
              var got = Math.min(len, front - q[3]);
              for (i = 0; i < 6; i++) pen.part(f, 'box', [-3.33 + i * 1.333, q[2] + 0.04, q[0] + got / 2], [1.34, 0.03, got], SIX[i], { a: 0.8 * L });
            }
            var n = pen.near ? Math.round(len * 0.7) : 5;
            for (k = 0; k < n; k++) {
              z = q[0] + frac(t * (0.10 + hash(k + qi * 9) * 0.05) * 6 / Math.max(6, len) * 2 + hash(k * 3 + qi)) * len;
              pen.part(f, 'box', [(hash(k * 7 + qi) - 0.5) * 7, q[2] + 0.07, z], [0.16, 0.02, 1.2 + hash(k) * 1.4], '#ffffff', { a: 0.5 });
            }
          });
          // the water-stair: eight sheets, a white lip to each, scalloped
          for (k = 0; k < 8; k++) {
            var top = 11 - 0.75 * (k + 1), z0 = -46 + 1.25 * k;
            for (i = 0; i < 6; i++) {
              var x = -3.33 + i * 1.333, c = tint(i, '#c2ecf6', 46 + k * 1.3);
              pen.part(f, 'box', [x, top + 0.07, z0 + 0.62], [1.32, 0.05, 1.26], c, { a: 0.62 + 0.25 * L });
              pen.part(f, 'box', [x, top + 0.42 + 0.04 * Math.sin(t * 9 + i + k), z0 + 0.03], [1.32, 0.76, 0.06], c, { a: 0.7 });
              if (pen.near) {
                var b = 0.5 + 0.5 * Math.sin(t * 7 + i * 1.9 + k * 2.3);
                pen.part(f, 'box', [x, top + 0.13, z0 + 0.3 + b * 0.24], [1.0, 0.16 + b * 0.12, 0.3], blend('#ffffff', c, 0.35), { a: 0.85 });
              }
            }
          }
          falls.forEach(function (q, qi) {
            var h = q[1] - q[2], n = 8;
            for (i = 0; i < n; i++) {
              var x = -3.5 + i, c = tint(i, '#bfe9f5', q[3]);
              pen.part(f, 'box', [x, q[2] + h / 2, q[0]], [1.0, h, 0.07], c, { a: qi === 2 ? 0.56 + 0.2 * L : 0.66 });
              var m = pen.near ? (qi === 2 ? 5 : 2) : (qi === 2 ? 2 : 1);
              for (k = 0; k < m; k++) {
                var u = frac(t * 1.5 * (0.8 + hash(i) * 0.5) * 3 / Math.max(3, h) + k / m + hash(i * 5 + qi));
                pen.part(f, 'box', [x + (hash(i * 3 + k) - 0.5) * 0.7, q[1] - u * h, q[0] + 0.08], [0.22, 0.6 + h * 0.10, 0.05], '#ffffff', { a: 0.72 });
              }
              var a = 0.5 + 0.5 * Math.sin(t * 6 + i * 2.7);
              pen.part(f, 'box', [x, q[2] + 0.12 + a * 0.2, q[0] + 0.5 + a * 0.4], [1.2, 0.3 + a * 0.5, 0.9], blend('#ffffff', c, 0.3), { a: 0.55 });
            }
          });
          if (pen.near) {
            // spray hanging at the foot of the great fall
            for (k = 0; k < 7; k++) {
              var v = frac(t * 0.3 + k / 7);
              pen.part(f, 'sph', [-3.6 + k * 1.2, -11 + v * 3.4, -14.6 + v * 1.6], [1.6 + v * 2, 1.2 + v, 1.6 + v * 2], tint(k, '#ffffff', 81), { a: 0.24 * (1 - v) });
            }
          }
          // colour spreading in the pool
          if (L > 0.03 && front > 84) {
            var g = Math.min(1, (front - 84) / 220);
            for (i = 0; i < 6; i++) {
              var an = i * TAU / 6 + t * 0.12;
              pen.part(f, 'cyl', [Math.cos(an) * 6.2 * g, -11.46 + i * 0.012, Math.sin(an) * 6.2 * g - 3 * (1 - g)], [9 * g, 0.02, 9 * g], SIX[i], { a: 0.62 * L });
            }
          }
          // out of the terrace's foot, down the ghats, into the lake
          for (k = 0; k < 5; k++) {
            var y = 6 - 1.5333 * (k + 1), zz = 66 + 2.3333 * k;
            for (i = 0; i < 3; i++) {
              c = tint(i * 2 + (k % 2), '#c2ecf6', 120);
              pen.part(f, 'box', [-1.3 + i * 1.3, y + 0.06, zz + 1.17], [1.28, 0.05, 2.34], c, { a: 0.72 });
              pen.part(f, 'box', [-1.3 + i * 1.3, y + 0.78, zz + 0.04], [1.28, 1.5, 0.06], c, { a: 0.72 });
            }
          }
          if (L > 0.03 && front > 130) {
            var s = Math.min(1, (front - 130) / 260);
            for (i = 0; i < 9; i++) {
              var r = (8 + hash(i) * 9) * s, ph = i * 2.4 + t * 0.03;
              pen.part(f, 'cyl', [Math.sin(ph) * 16 * s, -1.26 + i * 0.008, 81 + (0.3 + hash(i * 3)) * 26 * s], [r * 2, 0.012, r * 1.5], SIX[i % 6], { a: 0.5 * L });
            }
          }
        }
      };
    });

    /* The lotus in the pool: a jet off the top, arches of drops from bowl to
       bowl; six colours and twice as high when the drums call. */
    reg('lotus', function (spec) {
      var p = spec.p;
      return {
        radius: 40, event: called,
        draw: function (pen, t) {
          var L = Holi.level, f = frame(p, 0, 1), i, k, n = pen.near ? 6 : 3;
          for (i = 0; i < 12; i++) {
            var a = i * TAU / 12, c = blend('#d8f4ff', SIX[i % 6], L), up = 1 + L * 1.3;
            for (k = 0; k < n; k++) {
              var u = frac(t * 0.75 + k / n + i * 0.37), r = 0.5 + u * (2.6 + L * 3.4), y = 17.4 + 7.2 * up * u - 11.6 * up * u * u;
              if (y > 13.0 || r > 2.9) pen.part(f, 'box', [Math.cos(a) * r, Math.max(y, 8), Math.sin(a) * r], [0.26 + L * 0.2, 0.42, 0.26 + L * 0.2], c, { a: 0.86 });
              u = frac(t * 0.8 + k / n + i * 0.61); r = 3.1 + u * 1.9; y = 13.0 + 1.6 * u - 7.4 * u * u;
              pen.part(f, 'box', [Math.cos(a) * r, y, Math.sin(a) * r], [0.24, 0.46, 0.24], c, { a: 0.8 });
              u = frac(t * 0.7 + k / n + i * 0.23); r = 4.8 + u * 2.2; y = 7.5 + 1.2 * u - 9.6 * u * u;
              pen.part(f, 'box', [Math.cos(a + 0.26) * r, y, Math.sin(a + 0.26) * r], [0.24, 0.5, 0.24], c, { a: 0.8 });
            }
            if (pen.near) {
              var g = frac(t * 0.7 + i / 12);
              pen.part(f, 'torus', [Math.cos(a) * 7.2, -0.48, Math.sin(a) * 7.2], [0.6 + g * 3, 0.03, 0.6 + g * 3], '#ffffff', { a: 0.6 * (1 - g) });
            }
          }
        }
      };
    });

    /* The dye engine: the great wheel turning under the river, buckets up one
       side and down the other; its cranks; six vats simmering, a cock on each
       pipe spinning open. */
    reg('works', function (spec) {
      var p = spec.p, cx = p[0], cz = p[2] + 53, floor = spec.f, turn = 0, knock = -99;
      return {
        radius: 60, event: called,
        update: function (dt) { turn += dt * (0.32 + 1.5 * Holi.level); },
        draw: function (pen, t, ctx) {
          var L = Holi.level, w = child(frame(p, 0, 1), [0, 0, 0], turn, 0, 0), k, R = 7.2;
          pen.part(w, 'cyl', [0, 0, 0], [1.1, 9.4, 1.1], '#3a3a42', { m: 'metal', rz: Math.PI / 2 });
          for (k = 0; k < 16; k++) {
            var a = k * TAU / 16, s = child(w, [0, 0, 0], a, 0, 0), odd = k % 2;
            [-1.45, 1.45].forEach(function (x) { pen.part(s, 'box', [x, R, 0], [0.34, 0.7, 2.94], odd ? '#8a5630' : '#a86c3e'); });
            if (!odd) { pen.part(s, 'box', [-1.3, R / 2, 0], [0.3, R, 0.42], '#7a4826'); pen.part(s, 'box', [1.3, R / 2, 0], [0.3, R, 0.42], '#7a4826'); }
            pen.part(s, 'box', [0, R - 0.25, 0.3], [2.6, 0.9, 0.16], '#c08048', { rx: 0.4 });
            pen.part(s, 'box', [0, R + 0.1, -0.3], [2.5, 0.5, 0.6], blend('#8fdcec', SIX[k % 6], L), { a: 0.85 });
          }
          // the cranks, and the pump rods they drive
          [-1, 1].forEach(function (sd) {
            var c = child(frame([p[0] + sd * 4.9, p[1], p[2]], 0, 1), [0, 0, 0], turn, 0, 0);
            pen.part(c, 'box', [0, 0.9, 0], [0.4, 2.6, 0.7], BRASS, { m: 'metal' });
            var pin = point(c, [sd * 0.4, 1.9, 0]);
            pen.rod(pin, [p[0] + sd * 5.3, floor + 1.6, p[2] + 1.6], 0.3, '#8a8e96', { m: 'metal' });
          });
          (spec.vats || []).forEach(function (v, i) {
            var x = cx + v[0], z = cz + v[1], side = v[0] > 0 ? 1 : -1, y = floor + 4.05;
            for (k = 0; k < (pen.near ? 5 : 2); k++) {
              var u = frac(t * (0.7 + L) + k * 0.23 + i * 0.4), an = k * 2.4 + Math.floor(t * (0.7 + L) + k * 0.23 + i * 0.4) * 1.7, r = 0.5 + hash(k + i * 5) * 1.6;
              pen.part(Z0, 'sph', [x + Math.cos(an) * r, y + 0.1 + u * 0.25, z + Math.sin(an) * r], [0.9 * u + 0.1, 0.7 * u, 0.9 * u + 0.1], blend(SIX[i], '#ffffff', 0.2), { a: 0.95 });
            }
            if (pen.near) for (k = 0; k < 3; k++) { var q = frac(t * 0.22 + k / 3 + i * 0.17); pen.part(Z0, 'sph', [x + Math.sin(t + k * 2) * 0.7, y + 0.6 + q * 4, z], [1.4 + q * 2, 1 + q, 1.4 + q * 2], blend(SIX[i], '#ffffff', 0.55), { a: 0.26 * (1 - q) }); }
            var vf = child(frame([x - side * 4.2, floor + 8.6, z], 0, 1), [0, 0, 0.62], 0, 0, t * (0.1 + 3.4 * L) * side);
            pen.part(vf, 'torus', [0, 0, 0], [2.2, 0.9, 2.2], CRIMSON, { rx: Math.PI / 2 });
            pen.part(vf, 'box', [0, 0, 0], [1.7, 0.2, 0.16], CRIMSON); pen.part(vf, 'box', [0, 0, 0], [0.2, 1.7, 0.16], CRIMSON);
          });
          var beat = Math.floor(turn / (TAU / 4));
          if (beat !== knock) { knock = beat; if (ctx.sound && near(ctx, p, 34)) ctx.sound('wd_rangmahal_wheel', p, 0.5); }
        }
      };
    });

    /* The Monsoon Pavilion: water off all four eaves for ever, rings on the
       pool, stone balls rolled round its roof for thunder.  Colours on Holi. */
    reg('rain', function (spec) {
      var p = spec.p, E = 10.9, base = spec.w, grumble = -99;
      return {
        radius: 60, event: called,
        draw: function (pen, t, ctx) {
          var L = Holi.level, h = p[1] + 0.2 - base, n = pen.near ? 27 : 13, i, s, k;
          for (s = 0; s < 4; s++) {
            var f = frame([p[0], p[1] + 0.2, p[2]], s * Math.PI / 2, 1);
            pen.part(f, 'box', [0, -h / 2, E], [2 * E, h, 0.05], blend('#d4f0fb', SIX[(s * 2 + 1) % 6], L * 0.7), { a: 0.12 + 0.1 * L });
            for (i = 0; i < n; i++) {
              var x = -E + (i + 0.5) * 2 * E / n, c = blend('#e4f7ff', SIX[(i + s) % 6], L);
              for (k = 0; k < (pen.near ? 3 : 2); k++) {
                var u = frac(t * 1.25 + k / 3 + hash(i * 7 + s * 31));
                pen.part(f, 'box', [x + Math.sin(i * 9.1) * 0.12, -u * u * h * 0.96 - 0.1, E + 0.05], [0.09, 1.0 + u * 1.7, 0.09], c, { a: 0.75 });
              }
              if (pen.near && i % 2) {
                var g = frac(t * 1.4 + hash(i * 3 + s));
                pen.part(f, 'torus', [x, -h + 0.06, E + hash(i) * 0.6], [0.4 + g * 2, 0.02, 0.4 + g * 2], '#ffffff', { a: 0.6 * (1 - g) });
              }
            }
          }
          // the stones: eight of them, round the channel, turning as they go
          for (k = 0; k < 8; k++) {
            var d = frac(t * 0.035 + k * 0.021 + (k > 3 ? 0.5 : 0)) * 4, leg = Math.floor(d), q = (d - leg) * 2 - 1, r = 8.1, at;
            at = leg === 0 ? [q * r, -r] : leg === 1 ? [r, q * r] : leg === 2 ? [-q * r, r] : [-r, -q * r];
            pen.part(child(frame([p[0] + at[0], p[1] + 1.55, p[2] + at[1]], 0, 1), [0, 0, 0], leg % 2 ? d * 9 : 0, 0, leg % 2 ? 0 : -d * 9), 'sph', [0, 0, 0], [1.7, 1.7, 1.7], k % 2 ? '#b8b4c4' : '#9a96aa');
          }
          if (t - grumble > 9 && ctx.sound && near(ctx, p, 42)) { grumble = t; ctx.sound('wd_rangmahal_stones', p, 0.7); }
        }
      };
    });

    // ======================================================== the elephants
    /* Three of them, painted for the day: weight from foot to foot, ears
       fanning, a trunk that goes looking for sugar cane.  On Holi up it goes. */
    reg('elephant', function (spec, ctx) {
      var K = spec.k || 0, GREY = '#9496a4', DARK = '#7e808e', trumpeted = false;
      return {
        radius: 40, blocks: true, event: called,
        draw: function (pen, t) {
          var L = Holi.level, ph = t * 0.6 + K * 2.1, f = frame(spec.p, spec.yaw || 0, 1), sway = Math.sin(ph) * 0.022;
          [[-1.35, 2.3], [1.35, 2.3], [-1.35, -2.3], [1.35, -2.3]].forEach(function (l, i) {
            var lift = Math.max(0, Math.sin(ph * 0.7 + i * 1.6) - 0.86) * 2.2;
            var g = child(f, [l[0], 5.2, l[1]], -lift * 0.8, 0, 0);
            pen.part(g, 'box', [0, -2.5 + lift * 0.4, 0], [1.4, 5.4, 1.6], GREY, { dec: 'rangmahal_hide', dw: 1 });
            pen.part(g, 'box', [0, -3.9 + lift * 0.4, 0], [1.56, 0.4, 1.76], GOLD, { m: 'metal' });
            for (var n = -1; n < 2; n++) pen.part(g, 'box', [n * 0.42, -4.95 + lift * 0.4, 0.84], [0.32, 0.36, 0.12], '#f4ead8');
          });
          var b = child(f, [Math.sin(ph) * 0.12, 0, 0], 0, 0, sway);
          pen.part(b, 'box', [0, 7.1, 0], [4.3, 4.2, 7.2], GREY, { dec: 'rangmahal_hide', dw: 1 });
          pen.part(b, 'box', [0, 8.0, -0.1], [4.56, 3.5, 4.8], '#a81834', { dec: 'rangmahal_jhul', dw: 1 });
          pen.part(b, 'box', [0, 9.4, -0.1], [3.4, 0.6, 5.6], '#a81834', { dec: 'rangmahal_jhul', dw: 1 });
          for (var q = 0; q < 6; q++) pen.part(b, 'box', [q % 2 ? 2.36 : -2.36, 6.05 + Math.sin(t * 2 + q) * 0.04, -2.0 + Math.floor(q / 2) * 1.9], [0.12, 0.6, 0.3], GOLD, { m: 'metal' });
          var tl = child(b, [0, 8.4, -3.6], 0.25, 0, Math.sin(t * 1.3 + K) * 0.3);
          pen.part(tl, 'box', [0, -1.7, 0], [0.3, 3.4, 0.3], DARK); pen.part(tl, 'box', [0, -3.6, 0], [0.5, 0.7, 0.4], '#3a3036');
          // the head: brow painted, ears going, eyes, tusks ringed with gold
          var h = child(b, [0, 8.6, 3.5], 0.06 + Math.sin(ph * 0.9) * 0.05 - L * 0.22, Math.sin(ph * 0.45) * 0.2, 0);
          pen.part(h, 'box', [0, 0.1, 1.2], [3.3, 3.5, 2.9], GREY);
          pen.part(h, 'box', [0, 0.35, 2.68], [2.9, 3.0, 0.1], GREY, { dec: 'rangmahal_brow' });
          pen.part(h, 'box', [0, 2.05, 1.1], [2.3, 0.8, 2.0], GREY, { dec: 'rangmahal_hide', dw: 1 });
          pen.part(h, 'box', [0, 2.6, 1.3], [1.2, 0.36, 1.2], GOLD, { m: 'metal' });
          [-1, 1].forEach(function (s) {
            var e = child(h, [s * 1.65, 0.7, 0.6], 0, s * (0.55 + 0.4 * Math.max(0, Math.sin(t * 1.9 + K)) + L * 0.3), 0);
            pen.part(e, 'box', [s * 1.4, -0.4, 0], [2.8, 3.4, 0.28], DARK, { dec: 'rangmahal_hide', dw: 1 });
            pen.part(e, 'box', [s * 1.6, -2.3, 0], [1.6, 0.6, 0.26], DARK);
            pen.part(h, 'box', [s * 1.67, 0.5, 2.0], [0.1, 0.36, 0.46], '#1a1214'); pen.part(h, 'box', [s * 1.72, 0.58, 2.1], [0.06, 0.12, 0.14], '#ffffff');
            var tk = child(h, [s * 0.95, -1.2, 2.5], -0.5, s * 0.1, 0);
            pen.part(tk, 'box', [0, 0, 1.2], [0.46, 0.46, 2.6], '#fff4dc'); pen.part(tk, 'box', [0, 0, 0.9], [0.56, 0.56, 0.3], GOLD, { m: 'metal' }); pen.part(tk, 'box', [0, 0, 2.2], [0.54, 0.54, 0.24], GOLD, { m: 'metal' });
          });
          // the trunk: seven bones, hanging and curling, or up and blowing
          var g2 = child(h, [0, -0.9, 2.6], 0.34 - L * 2.0, Math.sin(t * 0.7 + K) * 0.12 * (1 - L), 0), tip = null;
          for (var m = 0; m < 7; m++) {
            var wd = 1.25 - m * 0.12;
            pen.part(g2, 'box', [0, -0.48, 0], [wd, 1.08, wd], m % 2 ? DARK : GREY);
            if (m === 1 || m === 3) pen.part(g2, 'box', [0, -0.3, 0], [wd + 0.1, 0.22, wd + 0.1], SIX[(K * 2 + m) % 6]);
            tip = point(g2, [0, -1.0, 0]);
            var curl = m < 3 ? -0.10 : -0.26 - 0.22 * Math.max(0, Math.sin(t * 0.8 + K * 1.3 + m * 0.3));
            g2 = child(g2, [0, -0.96, 0], lerp(curl, -0.13, L), Math.sin(t * 1.1 + m * 0.5 + K) * 0.05, 0);
          }
          if (L > 0.25) {
            // colour, from the trunk, over everybody
            var yaw = (spec.yaw || 0) + Math.sin(ph * 0.45) * 0.2, fx = Math.sin(yaw), fz = Math.cos(yaw);
            for (q = 0; q < (pen.near ? 34 : 14); q++) {
              var u = frac(t * 0.62 + q / 34), sp = 13 + hash(q) * 6, side = (hash(q * 5) - 0.5) * 9;
              pen.part(Z0, 'box', [tip[0] + (fx * sp + fz * side) * u, tip[1] + 13 * u - 24 * u * u, tip[2] + (fz * sp - fx * side) * u],
                       [0.3 + u * 1.3, 0.3 + u * 1.1, 0.3 + u * 1.3], SIX[(K * 2 + (q % 2)) % 6], { a: 0.85 * (1 - u * 0.7) * L });
            }
            if (!trumpeted && L > 0.8) { trumpeted = true; if (ctx.sound && near(ctx, spec.p, 90)) ctx.sound('fa_trumpet', spec.p, 0.8); }
          } else trumpeted = false;
          if (K === 0) {
            // a howdah, and somebody asleep in it
            pen.part(b, 'box', [0, 10.1, -0.4], [3.6, 0.5, 3.4], GOLD, { m: 'metal' });
            [[-1.6, -1.9], [1.6, -1.9], [-1.6, 1.1], [1.6, 1.1]].forEach(function (c) { pen.part(b, 'box', [c[0], 12.0, c[1]], [0.22, 3.6, 0.22], GOLD, { m: 'metal' }); });
            pen.part(b, 'box', [0, 13.9, -0.4], [4.2, 0.4, 4.2], SIX[1]); pen.part(b, 'box', [0, 14.3, -0.4], [2.8, 0.5, 2.8], SIX[2]); pen.part(b, 'box', [0, 14.9, -0.4], [0.7, 0.8, 0.7], GOLD, { m: 'metal' });
          }
        }
      };
    });

    /* A peacock about the lawns: a few steps, a peck, and now and then the
       whole tail, turned slowly for everyone to see. */
    reg('peacock', function (spec) {
      var K = spec.k || 0;
      return {
        radius: 24, blocks: true, event: called,
        draw: function (pen, t) {
          var cyc = 26, c = (t + K * 7.3) % cyc, open = smooth((c - 12) / 1.4) * (1 - smooth((c - 22) / 1.6)), walk = c < 10 ? c / 10 : (c > 24 ? 1 : 1);
          open = Math.max(open, Holi.level);
          var yaw = (spec.yaw || 0) + Math.sin(t * 0.11 + K) * 1.2 + open * Math.sin(t * 0.5) * 0.5;
          var a = Math.floor((t + K * 7.3) / cyc), r0 = (hash(a + K) - 0.5) * 7, r1 = (hash(a + 1 + K) - 0.5) * 7, x = lerp(r0, r1, smooth(walk)), step = c < 10 ? t * 7 : 0;
          var f = frame([spec.p[0] + x, spec.p[1], spec.p[2] + x * 0.4], c < 10 ? (r1 > r0 ? 1.2 : -1.9) : yaw, 1.05);
          [-0.24, 0.24].forEach(function (s, i) { var g = child(f, [s, 1.5, 0], Math.sin(step + i * Math.PI) * 0.45, 0, 0); pen.part(g, 'box', [0, -0.75, 0], [0.12, 1.5, 0.12], '#8a6a4a'); pen.part(g, 'box', [0, -1.45, 0.14], [0.3, 0.1, 0.5], '#8a6a4a'); });
          pen.part(f, 'box', [0, 2.0, 0], [1.1, 1.1, 2.0], '#1b55c8'); pen.part(f, 'box', [0, 2.2, -0.7], [0.9, 0.8, 1.2], '#1a8a5a');
          var peck = c > 10.4 && c < 11.8 ? Math.abs(Math.sin((c - 10.4) * 4.5)) : 0, n = child(f, [0, 2.4, 0.8], 0.1 + peck * 1.7, 0, 0);
          pen.part(n, 'box', [0, 0.8, 0], [0.44, 1.9, 0.44], '#1b55c8'); pen.part(n, 'box', [0, 1.9, 0.1], [0.56, 0.56, 0.7], '#1b55c8'); pen.part(n, 'box', [0, 1.84, 0.56], [0.18, 0.16, 0.36], '#e8c060');
          pen.part(n, 'box', [0.29, 1.98, 0.2], [0.03, 0.12, 0.12], '#ffffff'); pen.part(n, 'box', [-0.29, 1.98, 0.2], [0.03, 0.12, 0.12], '#ffffff');
          for (var k = -1; k < 2; k++) { pen.part(n, 'box', [k * 0.16, 2.4, 0], [0.05, 0.5, 0.05], '#1b55c8'); pen.part(n, 'box', [k * 0.18, 2.7, 0], [0.14, 0.14, 0.14], GOLD); }
          var tf = child(f, [0, 2.2, -1.1], lerp(-1.75, -0.18, open), 0, 0), N = pen.near ? 11 : 7;
          for (k = 0; k < N; k++) {
            var s = (k - (N - 1) / 2) / ((N - 1) / 2), q = child(tf, [0, 0, -k * 0.012], 0, 0, -s * (0.10 + 1.35 * open)), len = 4.6 - Math.abs(s) * 0.7;
            pen.part(q, 'box', [0, len / 2, 0], [0.5, len, 0.07], k % 2 ? '#1f9a5c' : '#27b26c');
            pen.part(q, 'box', [0, len, 0.05], [0.74, 0.8, 0.06], GOLD); pen.part(q, 'box', [0, len, 0.1], [0.52, 0.56, 0.05], '#1697e6'); pen.part(q, 'box', [0, len, 0.14], [0.26, 0.28, 0.04], '#1a2a6a');
          }
        }
      };
    });

    /* The peacock behind the throne: enamel and clockwork, thirteen feathers
       of it.  Shut, ticking, a glance over its shoulder; open for Holi. */
    reg('throne', function (spec, ctx) {
      var o = 0, whirred = false;
      return {
        radius: 30, event: called,
        update: function (dt, t) { var idle = (t % 38) > 30 ? 0.55 : 0.06; o = Rigs.approach(o, Math.max(idle, Holi.level > 0.1 ? 1 : 0), 1.6, dt); },
        draw: function (pen, t) {
          var f = frame(spec.p, Math.PI / 2, 1), N = 13, k;
          for (k = 0; k < N; k++) {
            var s = (k - 6) / 6, q = child(f, [0, 0, -0.5 - (k % 2) * 0.09], 0, 0, -s * (0.05 + 0.80 * o) + Math.sin(t * 1.7 + k) * 0.006), len = 8.6 - Math.abs(s) * 0.9;
            pen.part(q, 'box', [0, len / 2, 0], [1.0, len, 0.1], k % 2 ? '#138a6a' : '#1fae7a', { m: 'metal' });
            pen.part(q, 'box', [0, len, 0.07], [1.5, 1.7, 0.08], GOLD, { m: 'metal' }); pen.part(q, 'box', [0, len, 0.13], [1.06, 1.2, 0.07], '#1697e6', { m: 'metal' });
            pen.part(q, 'box', [0, len, 0.19], [0.5, 0.6, 0.06], Holi.level > 0.2 ? SIX[(k + Math.floor(t * 3)) % 6] : '#2a1a6a', { m: Holi.level > 0.2 ? 'neon' : '' });
          }
          pen.part(f, 'cyl', [0, 0, -0.1], [2.6, 0.5, 2.6], GOLD, { m: 'metal', rx: Math.PI / 2 });
          var n = child(f, [0, 0.6, 0.4], 0.1 + Math.sin(t * 0.9) * 0.05, Math.sin(t * 0.37) * 0.8, 0);
          pen.part(n, 'box', [0, 1.0, 0], [0.8, 2.4, 0.8], '#1b55c8', { m: 'metal' }); pen.part(n, 'box', [0, 2.4, 0.15], [1.0, 0.9, 1.2], '#1b55c8', { m: 'metal' });
          pen.part(n, 'box', [0, 2.3, 0.95], [0.3, 0.26, 0.6], GOLD, { m: 'metal' });
          [-1, 1].forEach(function (s) { pen.part(n, 'box', [s * 0.52, 2.55, 0.3], [0.06, 0.24, 0.24], '#ff4a4a', { m: 'neon' }); });
          for (k = -1; k < 2; k++) { pen.part(n, 'box', [k * 0.26, 3.2, 0], [0.07, 0.8, 0.07], GOLD, { m: 'metal' }); pen.part(n, 'box', [k * 0.3, 3.7, 0], [0.24, 0.24, 0.24], SIX[4], { m: 'neon' }); }
          var on = Holi.level > 0.1;
          if (on && !whirred && ctx.sound && near(ctx, spec.p, 40)) ctx.sound('wd_rangmahal_clockwork', spec.p, 0.8);
          whirred = on;
        }
      };
    });

    // ========================================================= the monkeys
    /* A langur in blocks: o = {run, sit, reach, loot, goggles, tail}. */
    var monkey = function (pen, f, t, o) {
      var FUR = '#a89a86', FACE = '#2e2428', run = o.run || 0, st = Math.sin(t * 13) * run;
      var b = child(f, [0, (o.sit ? 0.75 : 1.15) + Math.abs(st) * 0.4, 0], o.sit ? -0.5 : 0.25 + st * 0.12, 0, 0);
      pen.part(b, 'box', [0, 0, 0], [0.84, 0.86, 1.4], FUR);
      var h = child(b, [0, 0.62, 0.86], o.sit ? 0.5 : -0.1, Math.sin(t * 1.3 + (o.seed || 0)) * 0.6 * (1 - run), 0);
      pen.part(h, 'box', [0, 0.1, 0], [0.8, 0.78, 0.72], FUR); pen.part(h, 'box', [0, 0.02, 0.38], [0.6, 0.56, 0.1], FACE); pen.part(h, 'box', [0, -0.12, 0.5], [0.34, 0.26, 0.2], FACE);
      [-1, 1].forEach(function (s) {
        pen.part(h, 'box', [s * 0.46, 0.14, 0], [0.12, 0.3, 0.24], FACE); pen.part(h, 'box', [s * 0.15, 0.12, 0.45], [0.12, 0.12, 0.04], '#ffcf6a');
        if (o.goggles) pen.part(h, 'box', [s * 0.17, 0.12, 0.5], [0.28, 0.28, 0.08], '#9fd8ff', { m: 'glass', a: 0.75 });
        var fa = child(b, [s * 0.4, -0.1, 0.5], (o.reach ? -1.4 - Math.sin(t * 2) * 0.2 : (o.sit ? -0.9 : 0.1)) + s * st * 0.9, 0, 0); pen.part(fa, 'box', [0, -0.55, 0], [0.24, 1.1, 0.26], FUR); pen.part(fa, 'box', [0, -1.15, 0.05], [0.26, 0.2, 0.36], FACE);
        var bl = child(b, [s * 0.4, -0.2, -0.5], (o.sit ? -1.3 : 0.1) - s * st * 0.9, 0, 0); pen.part(bl, 'box', [0, -0.5, 0], [0.28, 1.0, 0.32], FUR);
      });
      if (o.goggles) { pen.part(h, 'box', [0, 0.5, 0], [0.9, 0.26, 0.82], '#6a3a1e'); pen.part(h, 'box', [0, 0.36, 0.5], [0.8, 0.1, 0.3], '#6a3a1e'); }
      var tl = child(b, [0, 0.3, -0.7], -0.9, 0, 0);
      for (var k = 0; k < 5; k++) { pen.part(tl, 'box', [0, 0.36, 0], [0.18, 0.78, 0.18], FUR); tl = child(tl, [0, 0.72, 0], 0.34 + Math.sin(t * 2 + k * 0.6 + (o.seed || 0)) * 0.16, 0, Math.sin(t * 1.4 + k) * 0.1); }
      if (o.loot) pen.part(b, 'box', [0, o.sit ? -0.2 : 0.7, o.sit ? 1.3 : 0.1], [0.6, 0.6, 0.6], '#ffa21c');
    };
    /* The sweet thieves: along the parapet over the kitchen, down for a laddu,
       back with it; one who only sits and eats what the others bring. */
    reg('monkeys', function (spec, ctx) {
      var A = spec.path[0], B = spec.path[1], chat = -99;
      return {
        radius: 60, blocks: true,
        draw: function (pen, t) {
          for (var i = 0; i < 3; i++) {
            var c = ((t + i * 5.1) % 17) / 17, u = c < 0.42 ? c / 0.42 : (c < 0.5 ? 1 : (c < 0.92 ? 1 - (c - 0.5) / 0.42 : 0)), going = c < 0.42, still = (c >= 0.42 && c < 0.5) || c > 0.92;
            var z = lerp(A[2], B[2], u), hop = still ? 0 : Math.abs(Math.sin(u * 40)) * 0.8;
            monkey(pen, frame([A[0], A[1] + hop, z], going ? 0 : Math.PI, 1), t + i, { run: still ? 0 : 1, loot: !going, seed: i * 2 });
          }
          var q = spec.q;
          monkey(pen, frame([q[0], q[1], q[2]], -1.2, 1.05), t, { sit: 1, loot: 1, seed: 7 });
          monkey(pen, frame([q[0] - 1.0, q[1] + 3.1, q[2] - 6.4], -2.0, 0.9), t + 3, { sit: 1, reach: 1, seed: 9 });
          if (t - chat > 11 && ctx.sound && near(ctx, q, 30)) { chat = t; ctx.sound('wd_rangmahal_chatter', q, 0.5); }
        }
      };
    });

    /* The Swan: one motor car, silver, with a neck.  Nobody has ever got the
       monkey out of the driving seat. */
    reg('swan', function (spec, ctx) {
      var honk = -99, S = '#dfe4ee', S2 = '#c2c8d6';
      return {
        radius: 40, event: called,
        draw: function (pen, t) {
          var v = Math.sin(t * 31) * 0.03, f = child(frame(spec.p, spec.yaw || 0, 1), [0, v, 0], 0, 0, v * 0.3), i, k;
          pen.part(f, 'box', [0, 1.5, -0.4], [3.6, 0.8, 13.4], S2, { m: 'metal' });
          pen.part(f, 'rbox', [0, 3.0, 4.2], [3.6, 3.0, 5.2], S, { m: 'metal' }); pen.part(f, 'rbox', [0, 2.6, -1.4], [4.0, 2.2, 6.6], S, { m: 'metal' });
          pen.part(f, 'box', [0, 3.1, -1.6], [3.2, 0.5, 5.4], CRIMSON); pen.part(f, 'box', [0, 4.2, -0.4], [3.0, 2.0, 0.6], CRIMSON); pen.part(f, 'box', [0, 4.2, -4.2], [3.0, 2.2, 0.6], CRIMSON);
          pen.part(f, 'box', [0, 4.9, 1.7], [3.2, 1.7, 0.1], '#cfeeff', { m: 'glass', a: 0.5 }); pen.part(f, 'box', [0, 5.8, 1.7], [3.4, 0.14, 0.2], GOLD, { m: 'metal' });
          // wings for mudguards, feather on feather; a tail of them behind
          [-1, 1].forEach(function (s) {
            for (i = 0; i < 5; i++) pen.part(child(f, [s * (2.15 + i * 0.07), 3.5 - i * 0.42, -0.6 - i * 0.9], -0.24 - i * 0.05 + Math.sin(t * 3 + i) * 0.02, 0, 0), 'box', [0, 0, 0], [0.24, 1.0, 5.6 - i * 0.5], i % 2 ? S2 : S, { m: 'metal' });
            [4.4, -4.6].forEach(function (z) {
              var w = child(f, [s * 2.1, 1.6, z], t * 2.0, 0, 0);
              pen.part(w, 'cyl', [0, 0, 0], [3.2, 0.6, 3.2], '#26262e', { rz: Math.PI / 2 }); pen.part(w, 'cyl', [s * 0.06, 0, 0], [2.3, 0.62, 2.3], GOLD, { m: 'metal', rz: Math.PI / 2 });
              for (k = 0; k < 3; k++) pen.part(child(w, [s * 0.36, 0, 0], k * Math.PI / 3, 0, 0), 'box', [0, 0, 0], [0.08, 2.2, 0.24], CRIMSON);
            });
            pen.part(f, 'cyl', [s * 1.2, 3.3, 6.9], [1.0, 0.5, 1.0], GOLD, { m: 'metal', rx: Math.PI / 2 }); pen.part(f, 'cyl', [s * 1.2, 3.3, 7.17], [0.8, 0.06, 0.8], '#fff2b8', { m: 'neon', rx: Math.PI / 2 });
          });
          for (i = -2; i <= 2; i++) pen.part(child(f, [i * 0.6, 3.0, -6.0], 0.9, i * 0.16, 0), 'box', [0, 1.4, 0], [0.7, 3.0, 0.2], i % 2 ? S2 : S, { m: 'metal' });
          var n = child(f, [0, 4.0, 5.6], 0.75, 0, 0);
          for (i = 0; i < 6; i++) { pen.part(n, 'rbox', [0, 0.55, 0], [1.2 - i * 0.05, 1.5, 1.2 - i * 0.05], S, { m: 'metal' }); n = child(n, [0, 1.12, 0], i < 3 ? -0.42 : 0.42, Math.sin(t * 0.8) * 0.05, 0); }
          pen.part(n, 'rbox', [0, 0.4, 0.3], [1.3, 1.2, 1.8], S, { m: 'metal' }); pen.part(n, 'box', [0, 0.25, 1.6], [0.62, 0.4, 1.2], '#ff8a2a'); pen.part(n, 'box', [0, 0.72, 1.12], [0.8, 0.5, 0.3], '#2a2a30');
          [-1, 1].forEach(function (s) { pen.part(n, 'box', [s * 0.68, 0.6, 0.6], [0.06, 0.34, 0.34], '#40d0ff', { m: 'neon' }); });
          var beak = point(n, [0, 0.2, 2.3]);
          for (i = 0; i < 5; i++) { var u = frac(t * 0.5 + i / 5); pen.part(Z0, 'sph', [beak[0] - u * 2.4, beak[1] + u * 2.6, beak[2]], [0.5 + u * 1.7, 0.4 + u * 1.4, 0.5 + u * 1.7], blend('#ffffff', SIX[i], Holi.level), { a: 0.5 * (1 - u) }); }
          for (i = 0; i < 4; i++) { u = frac(t * 1.1 + i / 4); pen.part(f, 'sph', [1.3, 1.0 + u * 0.6, -7.4 - u * 2.6], [0.4 + u, 0.3 + u * 0.8, 0.4 + u], '#8a8a92', { a: 0.4 * (1 - u) }); }
          pen.part(f, 'torus', [0.7, 4.4, 1.0], [1.6, 0.6, 1.6], '#2a1a14', { rx: 1.0 }); pen.part(f, 'cone', [2.0, 4.3, 1.2], [0.7, 1.2, 0.7], BRASS, { m: 'metal', rx: Math.PI / 2 });
          pen.blocks = true; monkey(pen, child(f, [0.7, 3.4, -0.1], 0, 0, 0, 1.05), t, { sit: 1, reach: 1, goggles: 1, seed: 3 }); pen.blocks = false;
          if (t - honk > 17 && ctx.sound && near(ctx, spec.p, 34)) { honk = t; ctx.sound('wd_rangmahal_honk', spec.p, 0.7); }
        }
      };
    });

    /* The silver train: round and round the table's edge with the sweets, the
       pickles and the powder, stopping for whoever lifts their glass. */
    reg('train', function (spec, ctx) {
      var hw = spec.w, hd = spec.d, R = 1.3, straightX = 2 * (hw - R), straightZ = 2 * (hd - R), arc = R * Math.PI / 2, len = 2 * straightX + 2 * straightZ + 4 * arc, toot = -99;
      var at = function (s) {           // a point on the track: [x, z, heading]
        s = ((s % len) + len) % len;
        var legs = [[straightZ, 0], [arc, 1], [straightX, 2], [arc, 3], [straightZ, 4], [arc, 5], [straightX, 6], [arc, 7]];
        for (var i = 0; i < 8; i++) {
          if (s <= legs[i][0] || i === 7) {
            var side = i >> 1, yaw = side * Math.PI / 2, u, x, z;
            if (i % 2 === 0) { u = s - legs[i][0] / 2; x = side % 2 ? 0 : hw; z = side % 2 ? hd : 0; if (side === 0) return [hw, u, 0]; if (side === 1) return [-u, hd, -Math.PI / 2]; if (side === 2) return [-hw, -u, Math.PI]; return [u, -hd, Math.PI / 2]; }
            u = s / R; var c = [[hw - R, hd - R], [-hw + R, hd - R], [-hw + R, -hd + R], [hw - R, -hd + R]][side], a0 = side * Math.PI / 2 + u;
            return [c[0] + Math.cos(a0) * R, c[1] + Math.sin(a0) * R, -a0];
          }
          s -= legs[i][0];
        }
        return [0, 0, 0];
      };
      return {
        radius: 24, event: called,
        draw: function (pen, t) {
          var f = frame(spec.p, 0, 1), k, i, S = '#e4e8f0';
          for (k = 0; k < 56; k++) { var q = at(k * len / 56); pen.part(child(f, [q[0], 0.05, q[1]], 0, q[2], 0), 'box', [0, 0, 0], [0.9, 0.05, 0.16], '#8a5630'); if (pen.near) { pen.part(child(f, [q[0], 0.1, q[1]], 0, q[2], 0), 'box', [0.28, 0, 0], [0.07, 0.07, 1.06], S, { m: 'metal' }); pen.part(child(f, [q[0], 0.1, q[1]], 0, q[2], 0), 'box', [-0.28, 0, 0], [0.07, 0.07, 1.06], S, { m: 'metal' }); } }
          var cyc = 13, c = t % cyc, run = Math.floor(t / cyc) * 21 + smooth(Math.min(1, c / 9.5)) * 21, moving = c < 9.5;
          for (i = 0; i < 6; i++) {
            q = at(run - i * 1.72); var g = child(f, [q[0], 0.14, q[1]], 0, q[2], 0);
            pen.part(g, 'box', [0, 0.24, 0], [0.72, 0.16, 1.46], i ? GOLD : CRIMSON, { m: 'metal' });
            [[-0.34, 0.45], [0.34, 0.45], [-0.34, -0.45], [0.34, -0.45]].forEach(function (w) { pen.part(g, 'cyl', [w[0], 0.16, w[1]], [0.34, 0.08, 0.34], '#8a8e9a', { m: 'metal', rz: Math.PI / 2 }); });
            if (!i) {
              pen.part(g, 'cyl', [0, 0.66, 0.2], [0.62, 1.0, 0.62], S, { m: 'metal', rx: Math.PI / 2 }); pen.part(g, 'cyl', [0, 1.12, 0.5], [0.2, 0.5, 0.2], GOLD, { m: 'metal' }); pen.part(g, 'box', [0, 0.8, -0.5], [0.76, 0.96, 0.44], S, { m: 'metal' }); pen.part(g, 'box', [0, 1.32, -0.5], [0.9, 0.1, 0.6], CRIMSON);
              if (moving) for (k = 0; k < 4; k++) { var u = frac(t * 1.4 + k / 4), ch = point(g, [0, 1.4 + u * 1.5, 0.5 - u * 1.4]); pen.part(Z0, 'sph', ch, [0.24 + u * 0.7, 0.2 + u * 0.5, 0.24 + u * 0.7], blend('#ffffff', SIX[k], Holi.level), { a: 0.7 * (1 - u) }); }
            } else {
              pen.part(g, 'box', [0, 0.5, 0], [0.76, 0.4, 1.3], S, { m: 'metal' });
              if (i % 2) pen.part(g, 'cone', [0, 0.94, 0], [0.7, 0.5, 1.1], SIX[i % 6]); else for (k = 0; k < 3; k++) pen.part(g, 'cyl', [0, 0.94, -0.4 + k * 0.4], [0.24, 0.6, 0.24], ['#c83a2a', '#f2c84a', '#3aa85a'][k], { m: 'glass', a: 0.85 });
            }
          }
          if (c < 0.3 && t - toot > 5 && ctx.sound && near(ctx, spec.p, 30)) { toot = t; ctx.sound('wd_rangmahal_toot', spec.p, 0.6); }
        }
      };
    });

    /* The oil lamps and the candles, all over the palace. */
    reg('flames', function (spec) {
      var P = spec.pts || [];
      return {
        radius: 200,
        draw: function (pen, t) {
          for (var i = 0; i < P.length; i++) {
            var d = pen.away(P[i]);
            if (d < 46) W.flame(pen, P[i], 0.8, t, i * 1.7); else if (d < 120 && i % 2 === 0) pen.part(Z0, 'box', P[i], [0.2, 0.4, 0.2], '#ffb84a', { m: 'neon' });
          }
        }
      };
    });

    // ======================================================= people at play
    var PROP = {
      stick: function (pen, h) { pen.part(h, 'cyl', [0, 0.45, 0.1], [0.13, 1.7, 0.13], '#ffd21c'); pen.part(h, 'cyl', [0, 1.1, 0.1], [0.17, 0.3, 0.17], CRIMSON); },
      beater: function (pen, h) { pen.part(h, 'cyl', [0, 0.1, 0.55], [0.12, 1.2, 0.12], '#e8d0a0', { rx: 1.2 }); pen.part(h, 'sph', [0, 0.32, 1.1], [0.32, 0.32, 0.32], CRIMSON); },
      spear: function (pen, h) { pen.part(h, 'cyl', [0, 1.2, 0.1], [0.14, 9.0, 0.14], '#6a4024'); pen.part(h, 'cone', [0, 6.1, 0.1], [0.5, 1.2, 0.5], '#dfe4ee', { m: 'metal' }); }
    };
    // a wide skirt that flies out as its wearer spins, and a veil behind
    var skirt = function (c, c2, fly, dusty) {
      return function (pen, fr) {
        var p = fr.pelvis;
        [[1.9, 0.1, 0.5], [2.6, -0.42, 0.6], [3.4, -0.96, 0.6], [4.1, -1.46, 0.46]].forEach(function (s, i) {
          var w = s[0] * (1 + fly * 0.16 * (i + 1));
          pen.part(p, 'cyl', [0, s[1] + fly * 0.14 * i, 0], [w, s[2], w], i === 3 ? c2 : c, pen.near && i ? { dec: 'rangmahal_bandhani', dw: 1 } : null);
        });
        if (dusty > 0.1) pen.part(p, 'cyl', [0, -0.4, 0], [3.0 * (1 + fly * 0.3), 0.3, 3.0 * (1 + fly * 0.3)], dusty > 0.6 ? SIX[1] : SIX[2], { a: 0.6 });
        var T = fr.trunk;
        pen.part(T, 'box', [0, 1.1, -0.72], [1.9, 2.7, 0.08], c2, { a: 0.86, rx: 0.16 + fly * 0.4 });
      };
    };
    /* The ring before the musicians: seven of them, sticks clacking, skirts
       out; faster, and every colour at once, when Holi is called. */
    reg('dancers', function (spec) {
      var N = spec.n || 7, R = spec.r || 6, turn = 0, spin = 0;
      return {
        radius: 30, event: called,
        update: function (dt) { turn += dt * (0.32 + 0.5 * Holi.level); spin += dt * (1.5 + 2.6 * Holi.level); },
        draw: function (pen, t) {
          for (var i = 0; i < N; i++) {
            var a = -turn + i * TAU / N, L = Holi.level, r = R + Math.sin(t * 1.4 + i) * 0.5, beat = t * (3.1 + L * 2) + i * Math.PI;
            var clack = Math.sin(beat), up = Math.abs(Math.cos(beat * 0.5));
            var f = frame([spec.p[0] + Math.cos(a) * r, spec.p[1], spec.p[2] + Math.sin(a) * r], spin + i * 1.3, 0.97);
            person(pen, f, {
              t: t, bob: up * 0.22, ll: clack * 0.22, rl: -clack * 0.22, lean: 0.04, nod: -0.05, tilt: Math.sin(beat * 0.5) * 0.12,
              la: -1.7 - clack * 0.7, lx: 0.5, ra: -1.7 + clack * 0.7, rx: 0.5, hold: PROP.stick, holdL: PROP.stick,
              hat: HATS.tiara, hatColour: GOLD, wear: whites(GOLD, i, SIX[(i + 2) % 6]).concat([skirt(SIX[i % 6], SIX[(i + 2) % 6], 0.35 + 0.4 * up + L * 0.4, L)])
            });
          }
        }
      };
    });

    /* The Music Pavilion's four: sitar, tabla, tanpura and the harmonium. */
    reg('musician', function (spec) {
      var K = spec.k || 0;
      return {
        radius: 20, event: called,
        draw: function (pen, t) {
          var q = 1 + Holi.level * 0.8, ph = t * q + K * 1.7, f = frame(spec.p, spec.yaw || 0, 1);
          pen.part(f, 'box', [0, 0.12, 0.3], [3.4, 0.24, 3.0], SIX[(K * 2 + 1) % 6], { dec: 'rangmahal_bandhani', dw: 1 });
          var o = mix(pose('idle', ph, K), { sit: 'ground', seat: 0.24, hat: HATS.turban, hatColour: SIX[(K + 2) % 6], t: t, wear: whites(SIX[(K * 2 + 1) % 6], K + 20) });
          if (K === 0 || K === 2) {
            var pl = Math.sin(ph * (K ? 1.1 : 5.6)) * 0.12;
            o.aimL = [0.95, 1.9 + Math.sin(ph * 0.9) * (K ? 0.05 : 0.35), 1.25]; o.aimR = [-0.55, 0.85 + pl, 1.3]; o.nod = 0.2 + Math.sin(ph * 1.2) * 0.08; o.tilt = -0.14;
            person(pen, f, o);
            var g = child(f, [-0.5, 1.15, 1.35], 0, 0, -0.72);
            pen.part(g, 'sph', [0, 0, 0], [1.5, 1.6, 1.1], '#a8622e'); pen.part(g, 'box', [0, 0.1, 0.5], [1.0, 1.0, 0.16], '#c8803e');
            pen.part(g, 'box', [0, 2.3, 0.2], [0.34, 3.9, 0.24], '#7a4426'); if (!K) pen.part(g, 'sph', [0, 3.7, -0.1], [0.8, 0.8, 0.7], '#a8622e');
            if (pen.near) for (var s = 0; s < 5; s++) pen.part(g, 'box', [0.2, 1.4 + s * 0.6, 0.3], [0.3, 0.06, 0.1], GOLD, { m: 'metal' });
          } else if (K === 1) {
            var l = Math.max(0, Math.sin(ph * 8)), r = Math.max(0, Math.sin(ph * 8 + 2.4));
            o.aimL = [0.62, 0.86 + l * 0.3, 1.5]; o.aimR = [-0.62, 0.86 + r * 0.3, 1.5]; o.nod = 0.3 + l * 0.08;
            person(pen, f, o);
            [[0.72, 1.35, '#c8ccd8'], [-0.72, 1.05, '#8a4a26']].forEach(function (d) { pen.part(f, 'cyl', [d[0], 0.75, 1.9], [d[1], 1.1, d[1]], d[2], d[0] > 0 ? { m: 'metal' } : null); pen.part(f, 'cyl', [d[0], 1.33, 1.9], [d[1] * 0.96, 0.1, d[1] * 0.96], '#fff4dc'); pen.part(f, 'cyl', [d[0], 1.39, 1.9], [d[1] * 0.4, 0.06, d[1] * 0.4], '#2a2024'); });
          } else {
            o.aimR = [-0.4 + Math.sin(ph * 4) * 0.25, 0.95, 1.5]; o.aimL = [0.9, 1.35 + Math.sin(ph * 2) * 0.14, 1.5]; o.nod = 0.12;
            person(pen, f, o);
            pen.part(f, 'box', [0, 0.75, 1.9], [2.6, 1.0, 1.2], '#7a4426'); pen.part(f, 'box', [0, 1.29, 1.6], [2.3, 0.1, 0.5], '#fff4dc'); pen.part(child(f, [0, 1.25, 2.4], -0.3 - Math.sin(ph * 2) * 0.16, 0, 0), 'box', [0, 0.45, 0], [2.4, 1.1, 0.2], CRIMSON);
          }
        }
      };
    });

    /* The drummers with their great dhols: a slow heartbeat all day, a storm
       of it when they call Holi. */
    reg('drummer', function (spec, ctx) {
      var K = spec.k || 0, beatNo = -1;
      return {
        radius: 26, event: called,
        draw: function (pen, t) {
          var fast = Holi.on || Holi.warn, b = t * (fast ? 5.2 : 1.35) + K * 0.02, l = Math.max(0, Math.sin(b * Math.PI)), r = Math.max(0, Math.sin(b * Math.PI + Math.PI));
          var f = child(frame(spec.p, spec.yaw || 0, 1), [0, 0, 0], 0, Math.sin(t * (fast ? 2.4 : 0.7) + K) * (fast ? 0.35 : 0.1), 0);
          person(pen, f, {
            t: t, bob: fast ? Math.abs(Math.sin(b * Math.PI)) * 0.34 : 0, ll: fast ? l * 0.3 : 0, rl: fast ? r * 0.3 : 0, lean: fast ? -0.08 : 0.04, nod: fast ? -0.15 + l * 0.2 : 0.1,
            aimL: grip(1, 1.5, 0.75 + l * 0.7), aimR: grip(-1, -1.5, 0.75 + r * 0.7), hold: PROP.beater, holdL: PROP.beater,
            hat: HATS.turban, hatColour: SIX[(K * 2 + 1) % 6], kit: [{ k: 'scarf', c: SIX[(K * 2) % 6] }], wear: whites(SIX[(K * 2 + 3) % 6], K + 30)
          });
          pen.part(f, 'cyl', [0, 2.5, 1.55], [1.7, 2.5, 1.7], '#a84a26', { rz: Math.PI / 2 });
          [-1.2, 1.2].forEach(function (x) { pen.part(f, 'cyl', [x, 2.5, 1.55], [1.86, 0.16, 1.86], '#fff4dc', { rz: Math.PI / 2 }); pen.part(f, 'cyl', [x * 0.9, 2.5, 1.55], [1.9, 0.14, 1.9], GOLD, { m: 'metal', rz: Math.PI / 2 }); });
          pen.rod(point(f, [-1.0, 3.2, 1.3]), point(f, [0.6, 4.2, 0.5]), 0.14, CRIMSON); pen.rod(point(f, [1.0, 3.2, 1.3]), point(f, [-0.6, 4.2, 0.5]), 0.14, CRIMSON);
          var n = Math.floor(b);
          if (n !== beatNo) { beatNo = n; if (K < 2 && ctx.sound && (fast ? K === n % 2 : K === 0 && n % 2 === 0) && near(ctx, spec.p, fast ? 160 : 44)) ctx.sound('wd_rangmahal_dhol', spec.p, fast ? 0.9 : 0.35); }
        }
      };
    });

    /* The swings under the banyan: two to a seat, marigolds up the ropes. */
    reg('swing', function (spec) {
      var K = spec.k || 0;
      return {
        radius: 26,
        draw: function (pen, t) {
          var a = Math.sin(t * 1.02 + K * 1.9) * 0.56, f = child(frame(spec.p, 0, 1), [0, 0, 0], a, 0, 0), D = 11.6, i, s;
          [-2.5, 2.5].forEach(function (x) {
            [-0.6, 0.6].forEach(function (z) { pen.part(f, 'box', [x, -D / 2, z], [0.12, D, 0.12], '#e8d0a0'); });
            if (pen.near) for (i = 0; i < 9; i++) pen.part(f, 'box', [x, -1.0 - i * 1.2, 0.6], [0.42, 0.42, 0.42], i % 2 ? '#ff9a1a' : '#ffd21c');
          });
          pen.part(f, 'box', [0, -D, 0], [5.6, 0.3, 1.9], CRIMSON); pen.part(f, 'box', [0, -D + 0.18, 0], [5.2, 0.14, 1.7], GOLD);
          for (s = 0; s < 2; s++) {
            var g = child(f, [s ? 1.2 : -1.2, -D - 1.55, 0.1], 0, 0, 0);
            person(pen, g, { t: t, sit: 'chair', seat: 1.86, lean: -a * 0.5, nod: a * 0.3, lk: 0.2, aimL: s ? [1.25, 2.3, 0.4] : [0.5, 1.0, 1.4], aimR: s ? [-0.5, 1.0, 1.4] : [-1.25, 2.3, 0.4],
                             hat: s ? HATS.turban : HATS.rebozo, hatColour: SIX[(K * 2 + s * 3) % 6], wear: whites(SIX[(K + 4) % 6], K * 2 + s + 40, s ? '' : SIX[(K * 2 + 4) % 6]).concat(s ? [] : [function (p2, fr) { p2.part(fr.pelvis, 'cyl', [0, -0.1, 0.9], [2.4, 0.8, 2.6], SIX[(K + 4) % 6]); }]) });
          }
        }
      };
    });

    /* The palace's best whites on the line.  They start the case white. */
    reg('washing', function (spec) {
      var xs = spec.xs || [], X0 = spec.p[0] + 100;
      return {
        radius: 40, event: called,
        draw: function (pen, t) {
          for (var s = 0; s < xs.length - 1; s++) for (var l = 0; l < 3; l++) {
            var z = spec.p[2] - 5.2 + l * 5.2, a = X0 + xs[s] , b = X0 + xs[s + 1], y = spec.p[1];
            pen.rod([a, y, z], [b, y, z], 0.07, '#8a7a68');
            for (var c = 0; c < 4; c++) {
              var x = lerp(a, b, (c + 0.62) / 4.24), w = 2.9, id = s * 12 + l * 4 + c, f = frame([x, y, z], 0, 1), sw = 0.12 + Math.sin(t * 1.5 + id) * 0.16;
              for (var k = 0; k < 3; k++) {
                f = child(f, [0, k ? -1.5 : 0, 0], k ? Math.sin(t * 2.3 + id * 1.3 - k * 0.9) * 0.22 : sw, 0, 0);
                pen.part(f, 'box', [0, -0.75, 0], [w, 1.54, 0.06], id % 7 === 3 ? '#fff0b8' : '#ffffff');
                if (Holi.n && hash(id * 3 + k) < Holi.n * 0.3) pen.part(f, 'box', [(hash(id + k) - 0.5) * 1.2, -0.75, 0.05], [1.6, 1.6, 0.02], '#ffffff', { a: -1, dec: 'rangmahal_splash' + (id + k) % 6 });
              }
            }
          }
        }
      };
    });

    /* A punkah: a cloth fan the width of the room, and on the other end of its
       cord somebody who has nearly nodded off. */
    reg('punkah', function (spec) {
      var seat = spec.seat_p, w = spec.w || 8;
      return {
        radius: 40,
        draw: function (pen, t) {
          var pull = Math.sin(t * 1.3 + spec.p[0]), f = frame(spec.p, spec.yaw || 0, 1);
          [-w * 0.36, w * 0.36].forEach(function (x) { pen.part(f, 'box', [x, -0.8, 0], [0.08, 1.6, 0.08], GOLD, { m: 'metal' }); });
          var g = child(f, [0, -1.6, 0], pull * 0.42, 0, 0);
          pen.part(g, 'cyl', [0, 0, 0], [0.34, w + 0.6, 0.34], GOLD, { m: 'metal', rz: Math.PI / 2 });
          pen.part(g, 'box', [0, -1.4, 0], [w, 2.6, 0.1], CRIMSON, { dec: 'rangmahal_jhul', dw: 1 });
          pen.part(child(g, [0, -2.7, 0], pull * 0.3, 0, 0), 'box', [0, -0.3, 0], [w, 0.6, 0.08], GOLD);
          if (!seat) return;
          var to = [seat[0], seat[1], seat[2]], yaw = Math.atan2(spec.p[0] - to[0], spec.p[2] - to[2]), q = frame(to, yaw, 1), nod = 0.35 + 0.25 * Math.sin(t * 0.31);
          var fr = person(pen, q, { t: t, sit: 'ground', seat: 0, lean: -0.1 - pull * 0.08, nod: nod, aimR: [-0.3, 1.5 - pull * 0.3, 1.5 - pull * 0.25], aimL: [0.6, 0.4, 0.9], hat: HATS.turban, hatColour: SIX[(Math.abs(Math.round(to[0])) + 1) % 6], wear: whites(SIX[Math.abs(Math.round(to[2])) % 6], to[0]) });
          pen.part(q, 'box', [0, 0.06, 0.6], [2.8, 0.1, 3.4], SIX[4]);
          var hand = fr ? fr.hand.r.p : point(q, [-0.4, 2.4, 1.4]);
          pen.rod(hand, point(g, [0, -0.2, 0]), 0.06, '#f4ead8');
        }
      };
    });

    /* Beds hung on rods, swaying: the Maharani's in silver, two in the cool. */
    reg('bed', function (spec) {
      return {
        radius: 24,
        draw: function (pen, t) {
          var w = spec.w, d = spec.d, D = spec.drop, a = Math.sin(t * 0.9 + spec.p[2]) * 0.045, f = child(frame(spec.p, 0, 1), [0, 0, 0], 0, 0, a), M = spec.silver ? '#dfe4ee' : BRASS;
          [[-1, -1], [1, -1], [-1, 1], [1, 1]].forEach(function (c) { pen.part(f, 'box', [c[0] * w * 0.46, -D / 2, c[1] * d * 0.44], [0.14, D, 0.14], M, { m: 'metal' }); });
          pen.part(f, 'box', [0, -D, 0], [w, 0.5, d], M, { m: 'metal' }); pen.part(f, 'box', [0, -D + 0.55, 0], [w - 0.3, 0.7, d - 0.3], spec.silver ? '#ff9ac0' : '#eef4ff', { dec: 'rangmahal_bandhani', dw: 1 });
          if (spec.silver) { [-1, 1].forEach(function (s) { pen.part(f, 'cyl', [s * (w / 2 - 0.6), -D + 1.4, 0], [1.0, d - 0.8, 1.0], TEAL, { rx: Math.PI / 2 }); }); pen.part(f, 'box', [0, -D - 0.34, 0], [w + 0.3, 0.14, d + 0.3], GOLD, { m: 'metal' }); }
          else pen.part(f, 'cyl', [0, -D + 1.3, d / 2 - 0.8], [0.9, w - 0.5, 0.9], SIX[4], { rz: Math.PI / 2 });
        }
      };
    });

    /* Kites off the Kite Terrace: each with somebody leaning back on the
       string.  On Holi there is powder in their tails. */
    reg('kite', function (spec) {
      var K = spec.k || 0;
      return {
        radius: 130, event: called,
        draw: function (pen, t) {
          var p = spec.p, a = -2.2 + K * 0.42 + Math.sin(t * 0.13 + K) * 0.3, R = 52 + K * 9 + Math.sin(t * 0.21 + K * 2) * 8, H = 34 + K * 7 + Math.sin(t * 0.5 + K) * 5;
          var q = [p[0] + Math.sin(a) * R, p[1] + H, p[2] + Math.cos(a) * R], yaw = Math.atan2(q[0] - p[0], q[2] - p[2]), tug = Math.sin(t * 3.1 + K * 2);
          var f = frame(p, yaw, 1), fr = person(pen, f, { t: t, lean: -0.16 + tug * 0.04, nod: -0.4, aimR: [-0.25, 2.5 + tug * 0.25, 1.4], aimL: [0.3, 1.9 - tug * 0.2, 1.5], ll: 0.12, rl: -0.16, hat: HATS.turban, hatColour: SIX[(K * 2 + 1) % 6], wear: whites(SIX[(K * 2 + 4) % 6], K + 50) });
          var hand = fr ? fr.hand.r.p : point(f, [0, 4.4, 1.4]), mid = [lerp(hand[0], q[0], 0.5), lerp(hand[1], q[1], 0.5) - 5, lerp(hand[2], q[2], 0.5)];
          pen.rod(hand, mid, 0.05, '#ffffff', { a: 0.7 }); pen.rod(mid, q, 0.05, '#ffffff', { a: 0.7 });
          pen.part(f, 'cyl', [0.9, 0.5, 1.4], [0.9, 0.5, 0.9], WHITE, { rz: Math.PI / 2 });
          var g = child(frame(q, yaw + Math.PI, 1), [0, 0, 0], 0.5 + tug * 0.1, Math.sin(t * 0.9 + K) * 0.3, Math.PI / 4 + Math.sin(t * 1.3 + K) * 0.3);
          pen.part(g, 'box', [0, 0, 0], [4.4, 4.4, 0.1], SIX[K % 6]); pen.part(g, 'box', [1.1, 1.1, 0.07], [2.1, 2.1, 0.05], SIX[(K + 2) % 6]); pen.part(g, 'box', [-1.1, -1.1, 0.07], [2.1, 2.1, 0.05], WHITE);
          for (var i = 1; i < 7; i++) {
            var tail = [q[0] + Math.sin(t * 2.2 - i * 0.6 + K) * i * 0.45, q[1] - 2.6 - i * 1.3, q[2] + Math.cos(t * 1.7 - i * 0.5) * i * 0.35];
            pen.part(Z0, 'box', tail, [0.8, 0.5, 0.2], SIX[(K + i) % 6]);
            if (Holi.level > 0.1) pen.part(Z0, 'sph', [tail[0], tail[1] - i * 0.8, tail[2]], [2 + i, 2 + i, 2 + i], SIX[(K + i) % 6], { a: 0.34 * Holi.level * (1 - i / 8) });
          }
        }
      };
    });

    // ======================================================== wings and fins
    var bird = function (pen, p, yaw, flap, c, wing, s, roll) {
      var f = child(frame(p, yaw, s || 1), [0, 0, 0], 0, 0, roll || 0);
      pen.part(f, 'box', [0, 0, 0], [0.42, 0.4, 1.15], c); pen.part(f, 'box', [0, 0.18, 0.66], [0.34, 0.34, 0.4], c); pen.part(f, 'box', [0, 0.02, -0.8], [0.5, 0.08, 0.6], wing);
      if (flap === null) { pen.part(f, 'box', [0, 0.14, -0.12], [0.6, 0.2, 0.9], wing); return; }
      pen.part(child(f, [0.18, 0.12, 0], 0, 0, flap), 'box', [0.7, 0, 0], [1.4, 0.07, 0.72], wing); pen.part(child(f, [-0.18, 0.12, 0], 0, 0, -flap), 'box', [-0.7, 0, 0], [1.4, 0.07, 0.72], wing);
    };
    /* The Pigeon Terrace: strutting, pecking -- and all up at once, round the
       domes, when the drums start. */
    reg('pigeons', function (spec, ctx) {
      var N = spec.n || 20, air = 0, clapped = false;
      return {
        radius: 100, blocks: true, event: called,
        update: function (dt, t) { var up = Holi.warn || (Holi.on && Holi.age < 14) || (t % 61) < 9; air = Rigs.approach(air, up ? 1 : 0, up ? 1.6 : 0.5, dt); },
        draw: function (pen, t) {
          for (var i = 0; i < N; i++) {
            var hx = spec.p[0] + (hash(i) - 0.5) * 17, hz = spec.p[2] + (hash(i * 3.3) - 0.5) * 34, k = smooth(clamp(air * 1.7 - hash(i * 7) * 0.7, 0, 1));
            var step = Math.floor(t * 0.4 + i), x0 = hx + (hash(step + i) - 0.5) * 3, z0 = hz + (hash(step * 2 + i) - 0.5) * 3, C = i % 5 ? '#8f94a6' : '#f4f2ee', Wg = i % 5 ? '#6f7488' : '#e2dfe6';
            if (k < 0.02) { if (pen.away([x0, spec.p[1], z0]) < 150) bird(pen, [x0, spec.p[1] + 0.42 - (Math.sin(t * 5 + i * 2) > 0.6 ? 0.12 : 0), z0], hash(step + i * 5) * TAU, null, C, Wg, 1); continue; }
            var a = t * (0.75 + hash(i) * 0.15) + i * 0.22, r = 26 + hash(i * 5) * 16, x1 = 6 + Math.cos(a) * r + (spec.p[0] - 52), z1 = 30 + Math.sin(a) * r + (spec.p[2] - 22), y1 = spec.p[1] + 15 + hash(i * 9) * 14 + Math.sin(t + i) * 2;
            bird(pen, [lerp(x0, x1, k), lerp(spec.p[1] + 0.4, y1, k), lerp(z0, z1, k)], -a, Math.sin(t * 15 + i * 2) * 0.8, C, Wg, 1.1, 0.3 * k);
          }
          var up = air > 0.3;
          if (up && !clapped && ctx.sound && near(ctx, spec.p, 90)) ctx.sound('wd_rangmahal_wings', spec.p, 0.7);
          clapped = up;
        }
      };
    });

    /* One white dove.  Everything else in the palace will be six colours by
       tonight.  Not the dove. */
    reg('dove', function (spec) {
      var P = spec.path || [spec.p], n = P.length;
      return {
        radius: 220, at: spec.p, blocks: true,
        draw: function (pen, t) {
          var leg = 19, i = Math.floor(t / leg), c = (t % leg) / leg, a = P[i % n], b = P[(i + 1) % n], k = smooth((c - 0.62) / 0.38);
          if (k <= 0) { pen.part(frame(a, i * 1.3, 1), 'box', [0, 0.1, 0], [0.5, 0.2, 0.5], GOLD, { a: 0.01 }); bird(pen, [a[0], a[1] + 0.5 + Math.sin(t * 2) * 0.02, a[2]], i * 1.3 + Math.sin(t * 0.7) * 0.4, null, '#ffffff', '#ffffff', 1.3); return; }
          var p = [lerp(a[0], b[0], k), lerp(a[1], b[1], k) + Math.sin(k * Math.PI) * 9, lerp(a[2], b[2], k)];
          bird(pen, p, Math.atan2(b[0] - a[0], b[2] - a[2]), Math.sin(t * 13) * 0.75, '#ffffff', '#ffffff', 1.3);
        }
      };
    });

    var fish = function (pen, p, yaw, c, fin, s, t) {
      var f = frame(p, yaw, s), w = Math.sin(t * 7);
      pen.part(f, 'box', [0, 0, 0], [0.5, 0.8, 1.5], c); pen.part(f, 'box', [0, 0, 0.9], [0.4, 0.56, 0.4], c); pen.part(f, 'box', [0, 0.5, -0.1], [0.1, 0.36, 0.8], fin);
      pen.part(child(f, [0, 0, -0.75], 0, w * 0.5, 0), 'box', [0, 0, -0.42], [0.12, 0.9, 0.8], fin);
      [-1, 1].forEach(function (d) { pen.part(child(f, [d * 0.25, -0.2, 0.3], 0, 0, d * (0.6 + w * 0.3)), 'box', [d * 0.3, 0, 0], [0.6, 0.06, 0.4], fin); pen.part(f, 'box', [d * 0.22, 0.12, 0.95], [0.06, 0.16, 0.16], '#1a1a22'); });
    };
    var FISH = [['#ff8a2a', '#ffd21c'], ['#ffd21c', '#ff5a2a'], ['#ff5a8a', '#ffffff'], ['#40b8f0', '#ffd21c'], ['#f4f4f8', '#ff7a2a'], ['#8a5ae0', '#ff9ac0']];
    /* Over the glass road: the lake's fish going about their business over the
       heads of the guests. */
    reg('fish', function (spec) {
      return {
        radius: 70, blocks: true,
        draw: function (pen, t) {
          for (var i = 0; i < 15; i++) {
            var k = i < 11 ? 0 : 1, sp = 0.03 + hash(i) * 0.03, u = frac(t * sp + hash(i * 3)), side = i % 2 ? 1 : -1, y = -2.45 + Math.sin(t * 0.8 + i) * 0.35, x, z, yaw;
            if (!k) { x = Math.sin(t * 0.4 + i * 1.7) * 5.4; z = spec.p[2] - 16 + (side > 0 ? u : 1 - u) * 33; yaw = side > 0 ? 0 : Math.PI; yaw += Math.cos(t * 0.4 + i * 1.7) * 0.5 * side; }
            else { z = spec.p[2] + 11 + Math.sin(t * 0.5 + i) * 4; x = -7 - (side > 0 ? u : 1 - u) * 24; yaw = side > 0 ? -Math.PI / 2 : Math.PI / 2; }
            fish(pen, [spec.p[0] + x, y, z], yaw, FISH[i % 6][0], FISH[i % 6][1], 0.8 + hash(i * 7) * 0.7, t + i);
          }
        }
      };
    });
    /* The Column of Fish, round which the stair climbs. */
    reg('column', function (spec) {
      var H = spec.h;
      return {
        radius: 30, blocks: false,
        draw: function (pen, t) {
          pen.blocks = true;
          for (var i = 0; i < 16; i++) {
            var a = t * (0.35 + hash(i) * 0.3) * (i % 3 ? 1 : -1) + i, r = 0.9 + hash(i * 3) * 1.1, y = frac(hash(i * 5) + t * 0.008 * (i % 2 ? 1 : -1)) * (H - 2) + 1;
            fish(pen, [spec.p[0] + Math.cos(a) * r, spec.p[1] + y, spec.p[2] + Math.sin(a) * r], i % 3 ? -a : Math.PI - a, FISH[i % 6][0], FISH[i % 6][1], 0.5 + hash(i) * 0.35, t + i);
          }
          pen.blocks = false;
          for (i = 0; i < 18; i++) { var u = frac(t * 0.13 + i / 18); pen.part(Z0, 'sph', [spec.p[0] + Math.sin(i * 2.4 + t) * 1.7, spec.p[1] + u * H, spec.p[2] + Math.cos(i * 1.7) * 1.7], [0.22 + u * 0.2, 0.22 + u * 0.2, 0.22 + u * 0.2], '#ffffff', { a: 0.5 }); }
          for (i = 0; i < 4; i++) pen.part(Z0, 'box', [spec.p[0] + (i % 2 ? 1.6 : -1.6), spec.p[1] + 1.8, spec.p[2] + (i > 1 ? 1.6 : -1.6)], [0.3, 3.4 + Math.sin(t + i) * 0.3, 0.1], '#2f9a4a', { rz: Math.sin(t * 0.8 + i) * 0.12 });
        }
      };
    });
    /* Carp in the pools. */
    reg('koi', function (spec) {
      return {
        radius: 34, blocks: true,
        draw: function (pen, t) {
          if (!pen.near) return;
          for (var i = 0; i < (spec.n || 6); i++) {
            var a = t * (0.13 + hash(i) * 0.1) * (i % 2 ? 1 : -1) + i * 1.9, q = spec.keep ? spec.keep + 1.6 + hash(i * 3) * (spec.w - spec.keep - 2.2) : 1, x, z, yaw;
            if (spec.keep) { var c = Math.cos(a), s = Math.sin(a), m = q / Math.max(Math.abs(c), Math.abs(s)); x = c * m; z = s * m; yaw = Math.atan2(-s, c) * 1 + (i % 2 ? 0 : Math.PI); }
            else { x = Math.sin(a * 2.1) * spec.w; z = Math.sin(a) * spec.d; yaw = Math.cos(a) * (i % 2 ? 1 : -1) > 0 ? 0 : Math.PI; }
            fish(pen, [spec.p[0] + x, spec.p[1], spec.p[2] + z], yaw, FISH[(i * 2 + 1) % 6][0], FISH[(i * 2 + 1) % 6][1], 0.62 + hash(i) * 0.3, t + i);
          }
        }
      };
    });
    /* Lotuses on their pads, opening and shutting, a dragonfly to each few. */
    var lotuses = function (spec) {
      var P = spec.pts || [];
      return {
        radius: 150,
        draw: function (pen, t) {
          P.forEach(function (q, i) {
            if (pen.away(q) > 110) return;
            var f = frame([q[0], q[1] + 0.05 + Math.sin(t * 0.9 + i) * 0.03, q[2]], i * 1.3, 1 + hash(i) * 0.4), o = 0.35 + 0.65 * smooth(0.5 + 0.7 * Math.sin(t * 0.22 + i * 1.1)), k;
            pen.part(f, 'cyl', [1.2, 0, 0.4], [2.6, 0.06, 2.6], '#2f9a4a'); pen.part(f, 'cyl', [-1.1, 0.01, 0.8], [2.0, 0.06, 2.0], '#45b45c'); pen.part(f, 'cyl', [0.1, 0.02, -1.2], [2.2, 0.06, 2.2], '#37a552');
            for (k = 0; k < 8; k++) { var g = child(f, [0, 0.1, 0], 0, k * TAU / 8, 0); pen.part(child(g, [0, 0, 0.12], 0.25 + o * 0.95, 0, 0), 'box', [0, 0.62, 0], [0.5, 1.2, 0.1], k % 2 ? '#ff8ab8' : '#ffd0e0'); }
            pen.part(f, 'box', [0, 0.34, 0], [0.4, 0.44, 0.4], GOLD);
            if (i % 3 === 0 && pen.near) { var a = t * 1.7 + i, d = frame([q[0] + Math.cos(a) * 1.8, q[1] + 2.0 + Math.sin(t * 3) * 0.3, q[2] + Math.sin(a) * 1.8], -a, 1); pen.part(d, 'box', [0, 0, 0], [0.1, 0.1, 1.0], SIX[4]); pen.part(d, 'box', [0, 0.06, 0.2], [1.5, 0.03, 0.26], '#ffffff', { a: 0.55 }); }
          });
        }
      };
    };
    reg('lotuses', lotuses);
    reg('tank', lotuses);                 // (the Water Hall's)
    reg('parrots', function (spec) {
      return {
        radius: 60, blocks: true,
        draw: function (pen, t) {
          for (var i = 0; i < (spec.n || 5); i++) {
            var c = (t + i * 4.3) % 23, a = t * 0.9 + i, r = 9 + hash(i) * 9, sat = c > 12;
            if (sat) { bird(pen, [spec.p[0] + (hash(i) - 0.5) * 22, spec.p[1] + 1.4 + (i % 2) * 2.8, spec.p[2] + 12.2 * (i % 2 ? 1 : -1)], i + Math.sin(t + i) * 0.5, null, '#3fd04a', '#2aa83a', 1.0); continue; }
            bird(pen, [spec.p[0] + 6 + Math.cos(a) * r, spec.p[1] - 4 + Math.sin(t * 0.7 + i) * 3, spec.p[2] + Math.sin(a) * r], -a, Math.sin(t * 19 + i) * 0.7, '#3fd04a', i % 2 ? '#2aa83a' : '#ff4a5a', 1.0, 0.25);
          }
        }
      };
    });
    /* The falcons on their perches, hooded, each thinking of something. */
    reg('falcons', function (spec) {
      var P = spec.pts || [];
      return {
        radius: 30, blocks: true,
        draw: function (pen, t) {
          P.forEach(function (q, i) {
            var c = (t + i * 7.7) % 19, stretch = c > 15 ? Math.sin((c - 15) / 4 * Math.PI) : 0, f = frame(q, Math.PI + Math.sin(t * 0.3 + i) * 0.3, 1.25), B = ['#8a6a4a', '#d8d4cc', '#6a5a5a'][i % 3], W2 = ['#5a4230', '#a8a49c', '#3a3238'][i % 3];
            pen.part(f, 'box', [0, 0.95, 0], [0.72, 1.3, 0.66], B); pen.part(f, 'box', [0, 0.95, 0.34], [0.56, 1.0, 0.06], '#f4ead8'); pen.part(f, 'box', [0, 0.1, -0.5], [0.44, 0.9, 0.16], W2, { rx: 0.5 });
            [-0.16, 0.16].forEach(function (x) { pen.part(f, 'box', [x, 0.16, 0.06], [0.14, 0.32, 0.2], GOLD); });
            [-1, 1].forEach(function (s) { var w = child(f, [s * 0.38, 1.5, 0], 0, 0, s * stretch * (1.5 + 0.2 * Math.sin(t * 16))); pen.part(w, 'box', [s * 0.06, -0.62, -0.06], [0.16, 1.4, 0.62], W2); });
            var h = child(f, [0, 1.72, 0.06], 0.1 * Math.sin(t * 2 + i), Math.sin(t * 0.7 + i * 2) * 0.7, 0);
            pen.part(h, 'box', [0, 0.24, 0], [0.56, 0.5, 0.56], SIX[[1, 3, 4][i % 3]]); pen.part(h, 'box', [0, 0.16, 0.34], [0.16, 0.18, 0.2], '#4a4038'); pen.part(h, 'box', [0, 0.62, 0], [0.1, 0.36, 0.1], GOLD); pen.part(h, 'box', [0, 0.84, 0], [0.22, 0.14, 0.22], SIX[2]);
          });
        }
      };
    });
    /* The rose bath: petals going round on the water, steam over it. */
    reg('bath', function (spec) {
      return {
        radius: 16, event: called,
        draw: function (pen, t) {
          for (var i = 0; i < 34; i++) {
            var a = t * (0.05 + hash(i) * 0.05) + i * 2.4, r = 0.25 + 0.7 * hash(i * 3);
            pen.part(frame([spec.p[0] + Math.cos(a) * r * spec.w, spec.p[1] + 0.05 + (i % 3) * 0.012, spec.p[2] + Math.sin(a) * r * spec.d], a * 2 + i, 1), 'box', [0, 0, 0], [0.62, 0.03, 0.46], ['#ff5a90', '#ffffff', '#ffb0c8', '#e03070'][i % 4]);
          }
          W.puff(pen, spec.p, t, { n: 7, rise: 6, spread: 3.0, size: 2.2, colour: '#ffffff', a: 0.2 });
        }
      };
    });
    /* Gold that knows it is being looked at. */
    reg('glints', function (spec) {
      var P = spec.pts || [];
      return {
        radius: 24,
        draw: function (pen, t) {
          P.forEach(function (q, j) {
            for (var i = 0; i < 4; i++) {
              var n = Math.floor(t * 0.7 + i * 0.25 + j * 0.4), a = Math.sin(frac(t * 0.7 + i * 0.25 + j * 0.4) * Math.PI), s = a * 0.8;
              if (s > 0.1) pen.part(frame([q[0] + (hash(n + i * 7) - 0.5) * 2.2, q[1] + hash(n * 3 + i) * 1.1, q[2] + (hash(n * 5 + i) - 0.5) * 3.4], -Math.PI / 2, 1), 'sparkle', [0, 0, 0], [s, s, 0.08], i % 3 ? '#fff6c8' : SIX[(n + j) % 6], { m: 'neon' });
            }
          });
        }
      };
    });
    reg('butterflies', function (spec) {
      var P = spec.pts || [];
      return {
        radius: 120, blocks: true,
        draw: function (pen, t) {
          P.forEach(function (q, j) {
            if (pen.away(q) > 90) return;
            for (var i = 0; i < 4; i++) {
              var a = t * (0.5 + hash(i + j) * 0.4) + i * 1.8, f = frame([q[0] + Math.cos(a) * (4 + i), q[1] + Math.sin(t * 1.3 + i * 2) * 1.4, q[2] + Math.sin(a * 1.3) * (3 + i)], -a, 1), w = Math.sin(t * 11 + i) * 1.0;
              pen.part(child(f, [0, 0, 0], 0, 0, w), 'box', [0.3, 0, 0], [0.6, 0.04, 0.6], SIX[(i + j) % 6]); pen.part(child(f, [0, 0, 0], 0, 0, -w), 'box', [-0.3, 0, 0], [0.6, 0.04, 0.6], SIX[(i + j) % 6]);
            }
          });
        }
      };
    });

    // ============================================================ the lake
    reg('barge', function (spec) {              // the peacock barge, at its mooring
      return {
        radius: 60,
        draw: function (pen, t) {
          var f = child(frame([spec.p[0], spec.p[1] + Math.sin(t * 0.8) * 0.1, spec.p[2]], spec.yaw || 0, 1), [0, 0, 0], Math.sin(t * 0.7) * 0.015, 0, Math.sin(t * 0.9) * 0.03), i, k;
          pen.part(f, 'box', [0, 0.5, 0], [5.6, 1.9, 17], '#1b55b8'); pen.part(f, 'box', [0, 1.5, 0], [6.0, 0.34, 17.4], GOLD, { m: 'metal' }); pen.part(f, 'box', [0, 0.6, 9.4], [4.0, 1.7, 2.4], '#1b55b8'); pen.part(f, 'box', [0, 0.7, 11.0], [2.4, 1.5, 1.4], '#1b55b8');
          for (i = -3; i <= 3; i++) [-1, 1].forEach(function (s) { pen.part(f, 'box', [s * 2.86, 0.7, i * 2.3], [0.12, 1.0, 1.0], SIX[(i + 9) % 6]); });
          var n = child(f, [0, 1.6, 10.6], 0.3, 0, 0);
          for (i = 0; i < 4; i++) { pen.part(n, 'box', [0, 0.6, 0], [1.1, 1.5, 1.1], '#1b55b8'); n = child(n, [0, 1.15, 0], -0.16, 0, 0); }
          pen.part(n, 'box', [0, 0.4, 0.3], [1.3, 1.2, 1.6], '#1b55b8'); pen.part(n, 'box', [0, 0.3, 1.4], [0.4, 0.4, 0.8], GOLD); [-1, 1].forEach(function (s) { pen.part(n, 'box', [s * 0.68, 0.6, 0.6], [0.06, 0.3, 0.3], '#ffffff'); });
          for (k = -1; k < 2; k++) pen.part(n, 'box', [k * 0.36, 1.6, 0], [0.12, 1.2, 0.12], GOLD);
          for (k = -3; k <= 3; k++) pen.part(child(f, [0, 1.6, -8.4], -0.5, 0, k * 0.2), 'box', [0, 2.2, 0], [1.1, 4.4, 0.14], k % 2 ? '#1f9a5c' : '#27b26c');
          [[-2.2, -4], [2.2, -4], [-2.2, 3], [2.2, 3]].forEach(function (c) { pen.part(f, 'cyl', [c[0], 4.0, c[1]], [0.24, 5.0, 0.24], GOLD, { m: 'metal' }); });
          pen.part(f, 'box', [0, 6.7, -0.5], [6.0, 0.4, 8.6], CRIMSON, { dec: 'rangmahal_jhul', dw: 1 }); pen.part(f, 'box', [0, 7.2, -0.5], [4.0, 0.7, 6.0], GOLD, { m: 'metal' });
          pen.part(f, 'box', [0, 2.1, -2.6], [4.4, 0.9, 2.4], CRIMSON); [-1.2, 1.2].forEach(function (x) { pen.part(f, 'rbox', [x, 2.9, -3.2], [1.6, 1.1, 0.9], SIX[2]); });
          pen.rod(point(f, [2.6, 1.6, 7.0]), [spec.p[0] + 8.6, 1.4, spec.p[2] + 0.4], 0.12, '#c8a878');
        }
      };
    });
    reg('boats', function (spec) {              // two rowers, and lamps set floating
      var LOOK = [SIX[0], SIX[3]];
      return {
        radius: 190,
        draw: function (pen, t) {
          for (var i = 0; i < 2; i++) {
            var u = Math.sin(t * 0.035 + i * 2.4), dir = Math.cos(t * 0.035 + i * 2.4) > 0 ? 1 : -1, x = spec.p[0] + u * spec.span / 2, z = spec.p[2] - i * 13, st = Math.sin(t * 2.1 + i);
            if (x < spec.p[0] - 44 && i === 1) z += 20;
            var f = frame([x, spec.p[1] + Math.sin(t + i) * 0.07, z], dir > 0 ? Math.PI / 2 : -Math.PI / 2, 1);
            pen.part(f, 'box', [0, 0.3, 0], [2.6, 1.1, 8.4], i ? TEAL : '#c84a2a'); pen.part(f, 'box', [0, 0.95, 0], [2.9, 0.2, 8.7], WHITE); pen.part(f, 'box', [0, 0.9, 4.6], [1.2, 1.4, 1.0], i ? TEAL : '#c84a2a');
            person(pen, child(f, [0, 0.0, -0.6], 0, Math.PI, 0), { t: t, sit: 'chair', seat: 0.9, lean: -st * 0.26, aimL: [0.6, 1.0, 1.2 + st * 0.4], aimR: [-0.6, 1.0, 1.2 + st * 0.4], hat: HATS.turban, hatColour: LOOK[i], wear: whites(LOOK[1 - i], i + 60) });
            [-1, 1].forEach(function (s) { pen.rod(point(f, [s * 0.7, 1.9, -1.9 - st * 0.5]), point(f, [s * 4.4, -0.1 + Math.max(0, Math.cos(t * 2.1 + i)) * 0.7, -1.2 + st * 1.7]), 0.14, '#a87c50'); });
          }
          for (i = 0; i < 9; i++) {
            var q = [spec.p[0] - 34 + i * 9.4 + Math.sin(t * 0.09 + i) * 4, spec.p[1] + 0.12 + Math.sin(t * 1.1 + i) * 0.04, spec.p[2] - 24 + (i * 37 % 16) + Math.cos(t * 0.07 + i * 2) * 3];
            pen.part(frame(q, i, 1), 'box', [0, 0, 0], [0.9, 0.24, 0.9], '#c8643a'); if (pen.near) W.flame(pen, [q[0], q[1] + 0.1, q[2]], 0.7, t, i); else pen.part(frame(q, 0, 1), 'box', [0, 0.4, 0], [0.24, 0.5, 0.24], '#ffb84a', { m: 'neon' });
          }
        }
      };
    });

    // ========================================================== the kitchens
    reg('sweets', function (spec) {
      var P = spec.pts || [];
      return {
        radius: 22,
        draw: function (pen, t) {
          P.forEach(function (q, j) {
            var f = frame(q, 0, 1), k;
            pen.part(f, 'cyl', [0, 0.02, 0], [2.9, 0.08, 2.9], ['#ffb020', '#fff0c8', '#e88a20'][j]);
            for (k = 0; k < 7; k++) { var u = frac(t * 1.3 + k * 0.29 + j * 0.1), a = k * 2.3 + j; pen.part(f, 'sph', [Math.cos(a) * (0.3 + hash(k) * 0.9), 0.06 + u * 0.12, Math.sin(a) * (0.3 + hash(k) * 0.9)], [0.14 + u * 0.36, 0.1 + u * 0.2, 0.14 + u * 0.36], ['#ffd880', '#ffffff', '#ffc060'][j], { a: 0.9 }); }
            if (j === 0) for (k = 0; k < 4; k++) pen.part(f, 'torus', [Math.cos(t * 0.5 + k * 1.57) * 0.8, 0.14, Math.sin(t * 0.5 + k * 1.57) * 0.8], [0.95, 0.5, 0.95], '#ff8a1a');
            if (j === 2) for (k = 0; k < 6; k++) pen.part(f, 'box', [Math.cos(t * 0.4 + k) * 0.9, 0.16 + Math.sin(t * 3 + k) * 0.05, Math.sin(t * 0.4 + k) * 0.9], [0.42, 0.36, 0.42], '#7a3a1a');
            W.puff(pen, [q[0], q[1] + 0.4, q[2]], t, { n: 5, rise: 6, spread: 0.7, size: 1.1, colour: '#ffffff', a: 0.26, seed: j });
            if (pen.near) for (k = 0; k < 3; k++) pen.part(f, 'cone', [1.72, -2.9 + 0.2 * Math.sin(t * 11 + k), -0.5 + k * 0.5], [0.4, 0.9 + 0.3 * Math.sin(t * 13 + k * 2), 0.4], k % 2 ? '#ffd23a' : '#ff8a2a', { m: 'neon' });
          });
        }
      };
    });
    reg('stills', function (spec) {             // rose water: fire, steam, drip; petals down the chute
      var P = spec.pts || [], c = spec.chute_p;
      return {
        radius: 60,
        draw: function (pen, t) {
          P.forEach(function (q, j) {
            for (var k = 0; k < 3; k++) pen.part(Z0, 'cone', [q[0] - 2.75, q[1] + 0.7 + 0.1 * Math.sin(t * 9 + k), q[2] - 0.5 + k * 0.5], [0.34, 0.9 + 0.3 * Math.sin(t * 12 + k * 2 + j), 0.34], k % 2 ? '#ffd23a' : '#ff8a2a', { m: 'neon' });
            var u = frac(t * 0.8 + j * 0.3); pen.part(Z0, 'sph', [q[0] - 4.9, q[1] + 2.7 - u * u * 0.4, q[2]], [0.2, 0.3, 0.2], '#ffc0d8'); pen.part(Z0, 'cyl', [q[0] - 4.9, q[1] + 2.84, q[2]], [2.2, 0.06, 2.2], '#ff9ac0');
            W.puff(pen, [q[0], q[1] + 8.4, q[2]], t, { n: 4, rise: 3.6, spread: 0.9, size: 1.0, colour: '#ffe0ec', a: 0.3, seed: j });
          });
          if (c) for (var i = 0; i < (pen.near ? 26 : 9); i++) {
            var v = frac(t * 0.32 + hash(i)), y = c[1] - v * (c[1] - P[0][1] - 3.0);
            pen.part(frame([c[0] + Math.sin(t * 1.7 + i * 2) * (0.5 + v * 2.2), y, c[2] + Math.cos(t * 1.3 + i) * (0.5 + v * 2.2)], t * 2 + i, 1), 'box', [0, 0, 0], [0.5, 0.08, 0.36], i % 3 ? '#ff5a90' : '#ffb0c8', { rx: t * 3 + i });
          }
        }
      };
    });

    // =========================================================== the finery
    /* Marigolds from gallery to gallery right across the court, and little
       flags among them. */
    reg('garlands', function (spec) {
      var X = spec.p[0], Z = spec.p[2];
      return {
        radius: 70,
        draw: function (pen, t) {
          (spec.runs || []).forEach(function (r, j) {
            var N = pen.near ? 34 : 18;
            for (var i = 0; i <= N; i++) {
              var u = i / N, s = Math.sin(u * Math.PI), y = lerp(r[1], r[4], u) - s * 5.4 + Math.sin(t * 1.4 + i * 0.5 + j) * 0.22 * s, x = X + lerp(r[0], r[3], u), z = Z + lerp(r[2], r[5], u) + Math.sin(t * 0.9 + j + u * 3) * 0.7 * s;
              pen.part(frame([x, y, z], i, 1), 'box', [0, 0, 0], [0.8, 0.8, 0.8], i % 2 ? '#ff9a1a' : '#ffd21c');
              if (i % 3 === 1) { var f = child(frame([x, y - 0.3, z], 0, 1), [0, 0, 0], Math.sin(t * 2.4 + i) * 0.4, 0, 0); pen.part(f, 'box', [0, -0.95, 0], [1.2, 1.5, 0.05], SIX[(i + j * 2) % 6]); pen.part(f, 'box', [0, -1.8, 0], [0.6, 0.4, 0.05], SIX[(i + j * 2) % 6]); }
            }
          });
        }
      };
    });
    /* A thousand mirrors and four lamps: glints that wander the walls. */
    reg('mirrors', function (spec) {
      return {
        radius: 30, event: called,
        draw: function (pen, t) {
          var w = spec.w, d = spec.d, h = spec.h, N = pen.near ? 70 : 16;
          for (var i = 0; i < N; i++) {
            var a = Math.pow(Math.max(0, Math.sin(t * (0.9 + hash(i)) + i * 2.6)), 6); if (a < 0.05) continue;
            var s = i % 4, u = hash(i * 3) * 2 - 1, y = 0.8 + hash(i * 7) * (h - 1), p = s === 0 ? [-w + 0.25, y, u * d] : s === 1 ? [w - 0.25, y, u * d] : s === 2 ? [u * w, y, -d + 0.25] : [u * w, y, d - 0.25];
            var f = frame([spec.p[0] + p[0], spec.p[1] + p[1], spec.p[2] + p[2]], s < 2 ? Math.PI / 2 : 0, 0.3 + a * 0.9);
            pen.part(f, 'sparkle', [0, 0, 0], [1, 1, 0.1], Holi.level > 0.2 ? SIX[i % 6] : (i % 3 ? '#ffffff' : '#ffe6a0'), { m: 'neon' });
          }
          for (i = 0; i < 9; i++) {          // spots of light going round the floor
            var b = t * 0.16 + i * 0.7, r = 5 + (i % 3) * 2.6;
            pen.part(Z0, 'cyl', [spec.p[0] + Math.cos(b) * r, spec.p[1] + 0.09, spec.p[2] + Math.sin(b * 1.0) * r * 0.86], [0.9, 0.02, 0.9], Holi.level > 0.2 ? SIX[i % 6] : '#fff2c0', { m: 'neon', a: 0.5 });
          }
        }
      };
    });
    /* The shadow of the great stair, on the arc where the hour is: the only
       clock in the palace that is right. */
    reg('sundial', function (spec) {
      return {
        radius: 40,
        draw: function (pen) {
          var d = new Date(), h = d.getHours() + d.getMinutes() / 60, night = h < 6 || h >= 18, hh = night ? (h >= 18 ? h - 12 : h + 12) : h, k = (hh - 12) / 6, s = k < 0 ? -1 : 1, a = Math.abs(k) * Math.PI / 2;
          var x = s * (spec.w + 2.2 + 15 * Math.sin(a)), y = 0.8 + 13 * (1 - Math.cos(a)), f = frame(spec.p, 0, 1), c = night ? '#4a5ac8' : '#5a4a6a';
          pen.part(f, 'box', [x, y + 0.42, 0], [0.8, 0.5, 5.9], c, { a: 0.72 });
          pen.part(f, 'box', [s * (spec.w + (Math.abs(x) - spec.w) / 2), y * 0.5 + 0.2, 3.06], [Math.max(0.4, Math.abs(x) - spec.w), 0.3, 0.06], c, { a: 0.5 });
          pen.part(f, 'cone', [x, y + 1.6, 3.2], [0.7, 1.0, 0.7], night ? '#cfd8ff' : GOLD, { m: 'neon', rx: Math.PI });
        }
      };
    });
    /* A very serious guard, dusted pink from turban to toe.  Do not smile. */
    reg('guard', function (spec, ctx) {
      var P = '#ff5aa0', P2 = '#ff86ba', sn = -99;
      var dust = function (pen, fr, B) {
        pen.part(fr.trunk, 'rbox', [0, 0.92, 0], [2.12, 2.5, 1.18], P); pen.part(fr.pelvis, 'rbox', [0, 0.06, 0], [2.04, 0.5, 1.14], P2);
        [-1, 1].forEach(function (s) { pen.part(fr.pelvis, 'rbox', [s * 0.52, -1.0, 0], [1.08, 2.02, 1.1], P2); });
        ['l', 'r'].forEach(function (s) { pen.part(fr.arm[s], 'rbox', [0, -0.9, 0], [0.9, 2.1, 1.04], P); });
        pen.part(fr.head, 'rhead', [0, B.head.y, 0], [B.head.size[0] + 0.08, B.head.size[1] + 0.06, B.head.size[2] + 0.08], P2);
      };
      return {
        radius: 20,
        draw: function (pen, t) {
          var c = t % 27, up = c > 24 ? smooth((c - 24) / 1.2) : 0, a = c > 25.3 ? 1 - smooth((c - 25.3) / 0.9) : 1, k = up * a;
          person(pen, frame(spec.p, spec.yaw || 0, 1), { t: t, nod: -0.42 * k + (c > 25.2 && c < 25.6 ? 0.5 : 0), lean: -0.1 * k, aimR: [-1.5, 1.5, 0.9], hold: PROP.spear, hat: HATS.turban, hatColour: P, wear: [dust] });
          if (c > 25.2 && c < 26.4) for (var i = 0; i < 9; i++) { var u = (c - 25.2) / 1.2, h = hash(i) - 0.5, f = frame(spec.p, spec.yaw || 0, 1); pen.part(f, 'sph', [h * 2.4 * u, 4.9 + hash(i * 3) * u, 1.0 + u * (2 + hash(i * 5) * 2)], [0.4 + u, 0.4 + u, 0.4 + u], i % 2 ? P : P2, { a: 0.7 * (1 - u) }); }
          if (c > 25.2 && c < 25.6 && t - sn > 5 && ctx.sound && near(ctx, spec.p, 26)) { sn = t; ctx.sound('wd_rangmahal_sneeze', spec.p, 0.8); }
        }
      };
    });
    /* The great-uncle nobody liked.  Somebody has given him a moustache, in
       powder; it is a different colour every time you look. */
    reg('portrait', function (spec) {
      return {
        radius: 24, event: called,
        draw: function (pen, t) {
          var k = Math.floor(t / (Holi.level > 0.3 ? 0.8 : 9)) % 6, f = frame(spec.p, Math.PI, 1);
          [-1, 1].forEach(function (s) { pen.part(f, 'box', [s * 0.62, -0.42, 0.04 + s * 0.012], [1.3, 1.5, 0.02], '#ffffff', { a: -1, dec: 'rangmahal_hand' + k, rz: s * 1.25 }); });
        }
      };
    });
    /* The household along the parapets, with their pockets full. */
    reg('crowd', function (spec) {
      var P = spec.pts || [], HAT = [HATS.turban, HATS.rebozo, HATS.turban, HATS.kufi, HATS.rebozo];
      return {
        radius: 90, event: called,
        draw: function (pen, t) {
          P.forEach(function (q, i) {
            if (pen.away(q) > 170) return;
            var yaw = Math.atan2(-(q[0] - spec.p[0]), -(q[2] - spec.p[2])), L = Holi.level, f = frame(q, yaw, 1), ph = t * 1.6 + i * 1.9;
            person(pen, f, mix(L > 0.2 ? pose('cheer', t, i) : (Math.sin(t * 0.3 + i * 2) > 0.3 ? pose('wave', t, i % 2 ? -1 : 1) : pose('idle', t, i)), { t: t, hat: HAT[i % 5], hatColour: SIX[(i * 5 + 1) % 6], kit: i % 2 ? [{ k: 'scarf', c: SIX[(i + 3) % 6] }] : null, wear: whites(SIX[(i * 2 + 3) % 6], i + 70, i % 3 === 1 ? SIX[(i + 4) % 6] : '') }));
            if (L > 0.2) for (var k = 0; k < 4; k++) {
              var u = frac(ph * 0.5 + k * 0.04), n = Math.floor(ph * 0.5 + k * 0.04), c = SIX[(n + i) % 6];
              pen.part(f, 'sph', [(hash(k + n) - 0.5) * 3 * u, 6.4 + 5 * u - 13 * u * u, 1.2 + u * 9], [0.7 + u * 3.4, 0.7 + u * 2.6, 0.7 + u * 3.4], c, { a: 0.6 * (1 - u) * L });
            }
          });
        }
      };
    });
    /* Daylight down the wells of the cool rooms, dust turning in it. */
    reg('shafts', function (spec) {
      var P = spec.pts || [], F = spec.f;
      return {
        radius: 100, event: called,
        draw: function (pen, t) {
          P.forEach(function (q, j) {
            if (pen.away(q) > 110) return;
            var h = q[1] - F, m = [q[0], F + h / 2, q[2]];
            [[5.6, 0.05], [4.0, 0.05], [2.4, 0.06]].forEach(function (s, i) { pen.part(frame(m, 0, 1), 'box', [i * 0.2, 0, -i * 0.2], [s[0], h, s[0]], blend('#fff4d0', SIX[(j + i) % 6], Holi.level * 0.8), { a: s[1] + 0.015 * Math.sin(t + j), m: 'neon' }); });
            pen.part(frame([q[0], F + 0.09, q[2]], 0, 1), 'box', [0, 0, 0], [6.2, 0.02, 6.2], '#fff4d0', { a: 0.3, m: 'neon' });
            if (pen.near) for (var i = 0; i < 9; i++) { var u = frac(t * 0.05 + hash(i + j * 9)); pen.part(Z0, 'box', [q[0] + Math.sin(t * 0.4 + i * 2) * 2.4, F + u * h, q[2] + Math.cos(t * 0.3 + i) * 2.4], [0.1, 0.1, 0.1], '#ffffff', { m: 'neon', a: 0.7 }); }
          });
        }
      };
    });
    reg('puppets', function (spec) {            // string puppets, jerking about by themselves
      return {
        radius: 14,
        draw: function (pen, t) {
          for (var i = 0; i < 2; i++) {
            var s = i ? 1 : -1, ph = t * 3.4 + i * 1.3, y = 1.9 + Math.abs(Math.sin(ph)) * 0.5, f = frame([spec.p[0] + s * 1.1 + Math.sin(t * 0.8 + i) * 0.4, spec.p[1] + y, spec.p[2]], Math.sin(ph * 0.5) * 1.2, 1), c = SIX[i ? 1 : 3];
            pen.part(f, 'cyl', [0, -0.3, 0], [1.5, 1.6, 1.5], c, { dec: 'rangmahal_bandhani', dw: 1 }); pen.part(f, 'box', [0, 0.9, 0], [0.8, 0.9, 0.5], SIX[i ? 2 : 0]); pen.part(f, 'rbox', [0, 1.7, 0], [0.7, 0.8, 0.66], '#c98a5c'); pen.part(f, 'box', [0, 2.2, 0], [0.84, 0.34, 0.8], i ? GOLD : CRIMSON);
            [-1, 1].forEach(function (d) { var a = child(f, [d * 0.45, 1.25, 0], -1.4 - Math.sin(ph + d) * 0.9, 0, 0); pen.part(a, 'box', [0, -0.5, 0], [0.22, 1.0, 0.22], '#c98a5c'); pen.rod(point(a, [0, -1.0, 0]), [spec.p[0] + s * 1.1 + d * 0.4, spec.p[1] + 7.2, spec.p[2] + 0.6], 0.03, '#ffffff'); });
            pen.rod(point(f, [0, 2.3, 0]), [spec.p[0] + s * 1.1, spec.p[1] + 7.2, spec.p[2] + 0.6], 0.03, '#ffffff');
          }
        }
      };
    });
    reg('banners', function (spec) {            // the state's pennants on the domes
      var P = spec.pts || [];
      return {
        radius: 260,
        draw: function (pen, t) {
          P.forEach(function (q, i) {
            pen.rod(q, [q[0], q[1] + 5.4, q[2]], 0.18, GOLD, { m: 'metal' });
            var f = frame([q[0], q[1] + 4.4, q[2]], 0.9 + Math.sin(t * 0.3 + i) * 0.2, 1);
            for (var k = 0; k < 5; k++) { f = child(f, [0, 0, k ? 1.3 : 0.1], 0, Math.sin(t * 3.2 - k * 0.9 + i) * 0.26, 0); pen.part(f, 'box', [0, 0, 0.65], [0.08, 2.0 - k * 0.32, 1.32], SIX[(i * 2 + (k > 1 ? 1 : 0)) % 6]); }
          });
        }
      };
    });
    reg('hookah', function (spec) {
      return {
        radius: 14,
        draw: function (pen, t) {
          var f = frame(spec.p, 0, 1);
          pen.part(f, 'cyl', [0, 0.6, 0], [1.3, 1.2, 1.3], SIX[4], { m: 'glass', a: 0.85 }); pen.part(f, 'cyl', [0, 2.0, 0], [0.3, 2.0, 0.3], BRASS, { m: 'metal' }); pen.part(f, 'cyl', [0, 3.1, 0], [0.8, 0.4, 0.8], BRASS, { m: 'metal' }); pen.part(f, 'cyl', [0, 3.34, 0], [0.5, 0.1, 0.5], '#ff6a2a', { m: 'neon' });
          W.puff(pen, [spec.p[0], spec.p[1] + 3.5, spec.p[2]], t, { n: 4, rise: 4, spread: 0.6, size: 0.5, colour: '#f0e8f4', a: 0.4 });
        }
      };
    });
    /* The far shore: the Maharaja's train going by along it, a string of
       camels under the hills. */
    reg('farside', function (spec, ctx) {
      var X = spec.p[0], Z = spec.p[2] - 330;
      return {
        radius: 500, blocks: false,
        draw: function (pen, t) {
          var x = X - 330 + ((t * 11) % 720), i, z = Z + 352;
          for (i = 0; i < 7; i++) {
            var q = [x - i * 15, 3.0, z]; if (q[0] < X - 260 || q[0] > X + 260) continue;
            pen.part(frame(q, 0, 1), 'box', [0, 2.6, 0], [i ? 14 : 12, i ? 6 : 5, 5], i ? (i % 2 ? CRIMSON : '#8a1a30') : '#2a4a3a'); pen.part(frame(q, 0, 1), 'box', [0, 6.0, 0], [i ? 14.4 : 5, 0.8, 5.6], i ? WHITE : GOLD);
            if (i) for (var w = -1; w < 2; w++) pen.part(frame(q, 0, 1), 'box', [w * 4, 3.4, -2.56], [2.4, 2.2, 0.1], '#ffe6a8', { m: 'neon' });
          }
          for (i = 0; i < 8; i++) { var u = frac(t * 0.3 + i / 8); if (x > X - 260 && x < X + 260) pen.part(Z0, 'sph', [x + 3 - u * 34, 11 + u * 16, z], [4 + u * 12, 3 + u * 9, 4 + u * 12], '#ffffff', { a: 0.5 * (1 - u) }); }
          pen.blocks = true;
          for (i = 0; i < 6; i++) {
            var cx = X - 226, cz = Z - 100 + ((t * 1.7 + i * 11) % 190), st = Math.sin(t * 2.2 + i), f = frame([cx, 0, cz], 0, 1.5);
            pen.part(f, 'box', [0, 5.4, 0], [1.8, 1.9, 4.2], '#d0a068'); pen.part(f, 'box', [0, 6.9, -0.1], [1.3, 1.3, 1.6], '#c89458'); pen.part(f, 'box', [0, 6.6, 2.6], [0.8, 2.8, 0.8], '#d0a068', { rx: 0.4 }); pen.part(f, 'box', [0, 8.0, 3.5], [0.8, 0.8, 1.5], '#d0a068'); pen.part(f, 'box', [0, 6.5, 0], [2.1, 1.0, 2.2], SIX[i % 6]);
            [[-0.6, 1.5, 1], [0.6, 1.5, -1], [-0.6, -1.5, -1], [0.6, -1.5, 1]].forEach(function (l) { pen.part(child(f, [l[0], 4.6, l[1]], st * 0.3 * l[2], 0, 0), 'box', [0, -2.3, 0], [0.45, 4.6, 0.45], '#c89458'); });
          }
          pen.blocks = false;
        }
      };
    });
    /* The palace getting less white: at every Holi a third more of the
       splashes, each arriving with a little spread. */
    reg('stains', function (spec) {
      var P = spec.pts || [], S = spec.s, F = spec.f, C = spec.c, shown = 0;
      return {
        radius: 160, event: called,
        update: function (dt) { var want = Math.min(1, Holi.n / 3 - (Holi.on ? (1 - Math.min(1, Holi.age / 16)) / 3 : 0)); shown = want < shown - 0.01 ? want : Math.min(want, shown + dt * 0.06); if (Holi.n === 0) shown = 0; if (Holi.level > 0 && !dt) shown = want; },
        draw: function (pen) {
          var n = shown * P.length;
          for (var i = 0; i < P.length && i < n; i++) {
            var q = P[i]; if (pen.away(q) > 130) continue;
            var g = Math.min(1, (n - i) * 0.5), s = S[i] * (0.4 + 0.6 * g), o = { a: -1, dec: 'rangmahal_splash' + C[i] }, f = F[i], lift = 0.1 + (i % 7) * 0.006;
            if (f === 0) { o.rx = -Math.PI / 2; pen.part(frame([q[0], q[1] + lift, q[2]], i * 1.7, 1), 'box', [0, 0, 0], [s, s, 0.02], '#ffffff', o); }
            else pen.part(frame(q, f === 1 ? Math.PI / 2 : (f === 2 ? -Math.PI / 2 : Math.PI), 1), 'box', [0, 0, (i % 5) * 0.012], [s, s, 0.02], '#ffffff', o);
          }
        }
      };
    });
  }

  // ================================================================ Holi
  /* The client's half of the day (the rules: app/game/worlds/area_rules/
     whodunit/rangmahal.py).  Everybody is dusted in the colour they wear, the
     clouds go up where the rules say, a body shows its handprint. */
  if (global.WdTwists) global.WdTwists.register('powder', function (api) {
    var colours = {}, clouds = [], prints = [], specks = null, inside = null, sighted = { ids: [], until: 0 };
    var PAPER = '#fffaf2';
    function hue(id) { var c = colours[id]; return c === undefined ? -1 : c; }
    function named(c) { return '<b style="color:' + SIX[c] + '">' + SIX_NAMES[c] + '</b>'; }
    function wearers(c) { return api.people().filter(function (w) { return hue(w.id) === c; }).length; }
    /* The cloud a look from ``a`` to ``b`` goes through, if it does. */
    function through(a, b) {
      var t = api.now(), dx = b[0] - a[0], dz = b[2] - a[2], span = dx * dx + dz * dz || 1e-6;
      for (var i = 0; i < clouds.length; i++) {
        var c = clouds[i];
        if (t - c.at < 0.3 || t - c.at > c.s * 0.9) continue;
        var k = Math.max(0, Math.min(1, ((c.p[0] - a[0]) * dx + (c.p[2] - a[2]) * dz) / span));
        var x = a[0] + dx * k - c.p[0], z = a[2] + dz * k - c.p[2], y = a[1] + (b[1] - a[1]) * k - c.p[1];
        if (x * x + z * z < c.r * c.r * 0.7 && y > -3 && y < 8) return c;
      }
      return null;
    }
    function splashed(c) {                 // on your own face
      specks = { c: c, at: api.now(), n: specks ? specks.n + 1 : 1 };
    }
    /* One cloud: a jet of it out of the ground, a rolling heap of it in the
       air, settling. */
    function puffs(pen, c, t) {
      var age = t - c.at, k = age / c.s, open = smooth(age / 0.8), fade = k > 0.7 ? 1 - (k - 0.7) / 0.3 : 1, far = pen.away(c.p) > 70;
      var n = far ? 9 : 17, hex = SIX[c.c], pale = blend(hex, '#ffffff', 0.34), R = c.r * (0.3 + 0.7 * open), i;
      for (i = 0; i < n; i++) {
        var a = i * 2.4 + c.i, rr = R * Math.sqrt((i + 0.4) / n) * 0.78, h = hash(i * 3 + c.i), s = c.r * (0.52 + 0.34 * hash(i + c.i * 7)) * (0.5 + 0.5 * open) * (1 + k * 0.25);
        pen.part(Z0, 'sph', [c.p[0] + Math.cos(a + t * 0.12) * rr, c.p[1] + 1.3 + h * 4.6 * open - k * 1.3 + Math.sin(t * 0.9 + i) * 0.25, c.p[2] + Math.sin(a + t * 0.12) * rr],
                 [s, s * 0.74, s], i % 3 ? hex : pale, { a: 0.4 * fade * Math.min(1, age * 4) });
      }
      if (age < 1.3) {                     // going up
        for (i = 0; i < 9; i++) {
          var u = Math.min(1, age / 1.3), v = 7 + hash(i + c.i) * 9;
          pen.part(Z0, 'sph', [c.p[0] + (hash(i * 5 + c.i) - 0.5) * 5 * u, c.p[1] + v * u * (1.5 - u), c.p[2] + (hash(i * 9 + c.i) - 0.5) * 5 * u], [1.5 + u * 2, 2.2 + u * 2, 1.5 + u * 2], i % 2 ? hex : pale, { a: 0.7 * (1 - u) });
        }
      }
      for (i = 0; i < (far ? 5 : 14); i++) {   // grains of it coming down
        var q = frac(t * 0.4 + hash(i * 11 + c.i)), b = hash(i * 13 + c.i) * TAU, r2 = R * (0.3 + 0.8 * hash(i * 17 + c.i));
        pen.part(Z0, 'box', [c.p[0] + Math.cos(b) * r2, c.p[1] + (1 - q) * 6.5 * open, c.p[2] + Math.sin(b) * r2], [0.2, 0.2, 0.2], hex, { a: 0.9 * fade, rx: t * 3 + i });
      }
      pen.part(Z0, 'cyl', [c.p[0], c.p[1] + 0.09, c.p[2]], [R * 1.9, 0.02, R * 1.9], hex, { a: 0.3 * fade });
    }
    return {
      text: { warn: 'LISTEN -- DRUMS', warnSub: 'They are about to call Holi: whoever stands in a cloud comes out its colour',
              on: 'HOLI HAI!', onSub: 'Powder over the courts -- nobody sees ten steps through it', off: 'The powder is settling. Look who is what now.',
              colour: '#ff5aa0', chip: 'HOLI', warnSound: 'wd_rangmahal_call', onSound: 'wd_rangmahal_holi', offSound: 'wd_rangmahal_over' },
      map: function () { Holi.on = false; Holi.level = 0; Holi.n = 0; Holi.age = 0; clouds = []; colours = {}; prints = []; },
      reset: function () { clouds = []; colours = {}; prints = []; specks = null; inside = null; Holi.n = 0; Holi.on = false; sighted = { ids: [], until: 0 }; },
      end: function () { clouds.forEach(function (c) { c.s = Math.min(c.s, api.now() - c.at + 2.4); }); },
      state: function (tw) {
        if (tw.c) colours = tw.c;
        if (tw.n !== undefined) Holi.n = tw.n;
        prints = tw.pr || [];
      },
      event: function (msg) {
        if (msg.k === 'hint' && msg.hint === 'glimpse') sighted = { ids: msg.ids || [], until: api.now() + (msg['for'] || 6) };
      },
      message: function (msg) {
        var me = msg.id === api.client.myId, p = msg.id ? api.playerPos(msg.id) : null, toast = function (html, kind) { api.client.hud.toast(html, kind || ''); };
        if (msg.what === 'dealt') {
          colours[api.client.myId] = msg.c;
          toast('Today you wear ' + named(msg.c) + '. A knife leaves a handprint in the colour of the hand.');
          splashed(msg.c);
        } else if (msg.what === 'cloud') {
          if (clouds.length > 26) clouds.shift();
          clouds.push({ i: msg.i, p: msg.p, r: msg.r, c: msg.c, s: msg.s || 7, at: api.now() });
          api.play('wd_rangmahal_puff', msg.p, 0.9);
        } else if (msg.what === 'dust') {
          colours[msg.id] = msg.c;
          if (p) api.burst([p[0], p[1] + 3.2, p[2]], { n: 12, colours: [SIX[msg.c], blend(SIX[msg.c], '#ffffff', 0.4)], speed: 5, up: 4, size: 0.7, grow: 1.3, gravity: 5, drag: 1.5, kind: 'sph', a: 0.7, life: 0.9, floor: 3.2 });
          if (me) { splashed(msg.c); toast('You are ' + named(msg.c) + ' now'); api.play('wd_rangmahal_puff', p, 0.8); }
        } else if (msg.what === 'dipped') {
          toast(api.esc(api.nameOf(msg.id)) + ' has dipped their hands: ' + named(msg.c) + ', and not ' + named(msg.was) + ' any more');
        } else if (msg.what === 'throw') {
          if (p) api.burst([p[0], p[1] + 4, p[2]], { n: 10, colours: [SIX[msg.c]], speed: 9, up: 5, size: 0.5, grow: 2, gravity: 9, kind: 'sph', a: 0.7, life: 0.7, floor: 4 });
          api.play('wd_rangmahal_throw', p, 0.8);
        } else if (msg.what === 'print') {
          var n = wearers(msg.c);
          api.arena.banner('A HANDPRINT IN ' + named(msg.c).toUpperCase().replace('<B STYLE="COLOR:', '<b style="color:').replace('</B>', '</b>'),
                           'On ' + api.esc(msg.name) + (msg.where ? ', in ' + api.esc(msg.where) : '') + '. ' +
                           (n === 0 ? 'Nobody wears it now.' : n === 1 ? 'One guest wears it now.' : n + ' guests wear it now.'), 'area', 4200);
          api.play('wd_rangmahal_print', null, 0.9);
        } else if (msg.what === 'redhanded') {
          toast((me ? 'You' : api.esc(api.nameOf(msg.id))) + ' caught them red-handed: the hands were still ' + named(msg.c), 'good');
        }
      },
      step: function (dt) {
        var on = api.on(), eye = api.eye(), t = api.now();
        Holi.on = on; Holi.warn = !!api.coming();
        Holi.age = on ? Holi.age + dt : 0;
        Holi.level = clamp(Holi.level + dt * (on ? 0.7 : -0.16), 0, 1);      // (the river runs on in colour a while)
        clouds = clouds.filter(function (c) { return t - c.at < c.s; });
        inside = clouds.length && api.inPlay() ? through(eye, eye) : null;
        if (on) api.footfalls(dt, function (f) {
          var c = hue(f.id);
          if (c >= 0) api.burst(f.p, { n: f.run ? 3 : 1, colours: [SIX[c]], speed: 2, up: 1.6, size: 0.5, grow: 1.6, gravity: 1, drag: 1.5, kind: 'sph', a: 0.5, life: 0.8, floor: 0 });
        });
        if (!inside) return null;
        var rgb = api.rgb(blend(SIX[inside.c], '#ffffff', 0.25)), css = Math.round(rgb[0] * 255) + ',' + Math.round(rgb[1] * 255) + ',' + Math.round(rgb[2] * 255);
        return { fog: 1, fogColor: rgb, fogFar: 15, veil: 'radial-gradient(ellipse at center, rgba(' + css + ',0.10) 15%, rgba(' + css + ',0.72) 100%)', veilAlpha: 1 };
      },
      draw: function (renderer) {
        var t = api.now(), pen = api.pen(renderer);
        if (pen) clouds.forEach(function (c) { puffs(pen, c, t); });
        // powder in your eyes: it runs off in a couple of seconds
        if (!specks) return;
        var age = t - specks.at;
        if (age > 3) { specks = null; return; }
        var g = api.sketch(), w = g.canvas.width, h = g.canvas.height, a = Math.min(1, (3 - age) / 1.6) * 0.62;
        g.fillStyle = SIX[specks.c];
        for (var i = 0; i < 15; i++) {
          var u = hash(i * 3 + specks.n), v = hash(i * 7 + specks.n), side = i % 4, x = side === 0 ? u * 0.12 : side === 1 ? 1 - u * 0.12 : v, y = side < 2 ? v : side === 2 ? u * 0.13 : 1 - u * 0.11, r = (0.02 + 0.05 * hash(i * 11 + specks.n)) * h;
          g.globalAlpha = a * (0.5 + 0.5 * hash(i));
          g.beginPath(); g.arc(x * w, y * h + age * age * 6, r, 0, TAU); g.fill();
          for (var k = 0; k < 4; k++) { g.beginPath(); g.arc(x * w + Math.cos(k * 1.7 + i) * r * 1.5, y * h + Math.sin(k * 1.7 + i) * r * 1.4 + age * age * 6, r * 0.24, 0, TAU); g.fill(); }
        }
        g.globalAlpha = 1;
      },
      hud: function (tw) {
        var html = '', mine = hue(api.client.myId);
        if (mine >= 0 && api.inPlay()) html = 'you wear ' + named(mine);
        var seen = {};
        (tw.pr || []).forEach(function (r) { seen[r[0]] = (seen[r[0]] || 0) + 1; });
        var list = Object.keys(seen).map(function (c) {
          return '<span style="display:inline-block;width:9px;height:9px;border-radius:5px;margin:0 3px 0 5px;background:' + SIX[c] + '"></span>' + named(c) + (seen[c] > 1 ? ' x' + seen[c] : '');
        }).join('');
        return html + (list ? (html ? ' &bull; ' : '') + 'handprints:' + list : '');
      },
      nameTag: function (player) {
        if (api.now() < sighted.until && sighted.ids.indexOf(player.id) >= 0) return null;     // (the case file's own)
        var c = hue(player.id), eye = api.eye();
        if (!api.arena || api.arena.phase !== 'active') return null;
        if (clouds.length && player.pos) {
          var q = [player.pos[0], player.pos[1] + 3, player.pos[2]];
          if (Math.hypot(q[0] - eye[0], q[1] - eye[1], q[2] - eye[2]) > 10 && through(eye, q)) return { hide: true };
        }
        return c < 0 ? null : { colour: blend(SIX[c], '#ffffff', 0.3), sub: SIX_NAMES[c] };
      },
      /* Festival whites, and the colour all over them: thickest on the chest
         and the hands. */
      avatarParts: function (player, parts) {
        var c = hue(player.id);
        if (c < 0) return parts;
        var hex = SIX[c], id = parseInt(player.id, 10) || 0, y0 = player.pos ? player.pos[1] : 0, out = [];
        for (var i = 0; i < parts.length; i++) {
          var part = parts[i], copy = {}, y = part.p ? part.p[1] - y0 : 3, h = api.hash(i * 3.7 + id * 1.3);
          for (var key in part) copy[key] = part[key];
          copy.c = api.mix(api.mix(part.c || '#ffffff', PAPER, 0.3), hex, y > 4.3 ? (h > 0.5 ? 0.55 : 0.2) : (y > 1.9 ? 0.86 : (h > 0.4 ? 0.62 : 0.3)));
          out.push(copy);
        }
        out.muzzle = parts.muzzle;
        return out;
      },
      /* A body: powder all round it, and on its back a hand. */
      body: function (renderer, b) {
        var c = b.tw ? b.tw.c : undefined, pen = api.pen(renderer);
        if (c === undefined || !pen) return false;
        var f = frame(b.p, b.yaw, 1), glow = 0.5 + 0.5 * Math.sin(api.now() * 2.4);
        pen.part(f, 'box', [0.2, 0.065, -0.3], [8.4, 8.4, 0.02], '#ffffff', { a: -1, dec: 'rangmahal_splash' + c, rx: -Math.PI / 2 });
        pen.part(f, 'box', [0, 1.07, 0.1], [1.96, 2.3, 0.02], '#ffffff', { a: -1, dec: 'rangmahal_hand' + c, rx: -Math.PI / 2 });
        pen.part(f, 'box', [0, 1.04, 0.1], [1.9, 0.05, 2.5], '#fffaf2');
        // and over it, for whoever is near enough to look, the same hand held up
        var away = pen.away(b.p);
        if (away < 46) {
          var eye = api.eye(), s = 2.3 + 0.16 * glow;
          pen.part(frame([b.p[0], b.p[1] + 4.3 + 0.18 * glow, b.p[2]], Math.atan2(eye[0] - b.p[0], eye[2] - b.p[2]), 1), 'box', [0, 0, 0], [s, s, 0.02], '#ffffff', { a: -1, dec: 'rangmahal_hand' + c });
        }
        return false;
      }
    };
  });

  // ============================================================== sounds
  var GA = global.GameAudio;
  if (GA && GA.register) {
    var sounds = function (name, fn) { GA.register('wd_rangmahal_' + name, fn); };
    // the great drum: the deep side, and the slap of the other after it
    sounds('dhol', function (vol) {
      this.tone({ type: 'sine', freq: 118, freqEnd: 58, dur: 0.3, gain: 0.34 * vol });
      this.noise({ filter: 'lowpass', freq: 520, freqEnd: 120, dur: 0.1, gain: 0.2 * vol });
      this.later(95, function () { this.tone({ type: 'triangle', freq: 330, freqEnd: 250, dur: 0.07, gain: 0.12 * vol }); this.noise({ filter: 'bandpass', freq: 2100, dur: 0.04, gain: 0.1 * vol }); });
    });
    // a conch from the gate, and the drums starting far off
    sounds('call', function (vol) {
      var self = this;
      [[196, 0, 1.1], [294, 620, 1.5]].forEach(function (n) {
        self.later(n[1], function () {
          this.tone({ type: 'sawtooth', freq: n[0] * 0.97, freqEnd: n[0], dur: n[2], gain: 0.05 * vol });
          this.tone({ type: 'sine', freq: n[0] * 2, freqEnd: n[0] * 2.01, dur: n[2], gain: 0.05 * vol });
          this.noise({ filter: 'bandpass', freq: n[0] * 4, dur: n[2] * 0.7, gain: 0.02 * vol });
        });
      });
      [1300, 1560, 1690, 1950, 2080].forEach(function (ms, i) { self.later(ms, function () { this.tone({ type: 'sine', freq: 112, freqEnd: 60, dur: 0.2, gain: (0.12 + i * 0.03) * vol }); }); });
    });
    // all of them at once, bells, and everybody shouting
    sounds('holi', function (vol) {
      var self = this;
      for (var i = 0; i < 18; i++) (function (i) {
        self.later(i * 105, function () {
          var deep = i % 3 === 0;
          this.tone({ type: deep ? 'sine' : 'triangle', freq: deep ? 124 : 300 + (i % 2) * 60, freqEnd: deep ? 56 : 240, dur: deep ? 0.24 : 0.07, gain: (deep ? 0.3 : 0.1) * vol });
        });
      })(i);
      [1047, 1319, 1568, 2093].forEach(function (f, i) { self.later(200 + i * 160, function () { this.tone({ type: 'sine', freq: f, dur: 0.6, gain: 0.05 * vol }); this.tone({ type: 'sine', freq: f * 2.76, dur: 0.25, gain: 0.02 * vol }); }); });
      this.noise({ filter: 'bandpass', freq: 700, freqEnd: 1300, dur: 1.0, gain: 0.13 * vol });
    });
    sounds('over', function (vol) {
      var self = this;
      [1568, 1319, 1175, 1047, 784].forEach(function (f, i) { self.later(i * 190, function () { this.tone({ type: 'sine', freq: f, dur: 0.7, gain: 0.06 * vol }); this.tone({ type: 'sine', freq: f * 2.76, dur: 0.2, gain: 0.02 * vol }); }); });
    });
    sounds('puff', function (vol) { this.noise({ filter: 'lowpass', freq: 1500, freqEnd: 180, dur: 0.45, gain: 0.2 * vol }); this.tone({ type: 'sine', freq: 150, freqEnd: 60, dur: 0.16, gain: 0.1 * vol }); });
    sounds('throw', function (vol) { this.noise({ filter: 'bandpass', freq: 900, freqEnd: 2400, dur: 0.18, gain: 0.16 * vol }); this.later(140, function () { this.noise({ filter: 'lowpass', freq: 1400, freqEnd: 200, dur: 0.3, gain: 0.16 * vol }); }); });
    // a flat hand on stone, and one low string
    sounds('print', function (vol) {
      this.noise({ filter: 'bandpass', freq: 1400, freqEnd: 500, dur: 0.1, gain: 0.34 * vol });
      this.tone({ type: 'sawtooth', freq: 73, dur: 1.5, gain: 0.07 * vol }); this.tone({ type: 'sine', freq: 146.5, dur: 1.7, gain: 0.08 * vol });
      this.later(260, function () { this.tone({ type: 'sine', freq: 174.6, dur: 1.3, gain: 0.07 * vol }); });
    });
    // ---- the palace's own
    sounds('wheel', function (vol) { this.tone({ type: 'sawtooth', freq: 74, freqEnd: 96, dur: 0.35, gain: 0.05 * vol }); this.noise({ filter: 'lowpass', freq: 800, freqEnd: 260, dur: 0.7, gain: 0.13 * vol }); });
    sounds('stones', function (vol) {          // thunder, rolled by hand
      var self = this;
      for (var i = 0; i < 7; i++) (function (i) { self.later(i * 210 + (i % 2) * 60, function () { this.noise({ filter: 'lowpass', freq: 190 - i * 14, freqEnd: 60, dur: 0.5, gain: (0.24 - i * 0.02) * vol }); }); })(i);
    });
    sounds('clockwork', function (vol) { var self = this; for (var i = 0; i < 12; i++) (function (i) { self.later(i * 55, function () { this.tone({ type: 'square', freq: 1500 + (i % 3) * 190, dur: 0.018, gain: 0.05 * vol }); }); })(i); this.later(700, function () { this.tone({ type: 'sine', freq: 880, dur: 0.5, gain: 0.06 * vol }); }); });
    sounds('chatter', function (vol) { var self = this; for (var i = 0; i < 6; i++) (function (i) { self.later(i * 80, function () { this.tone({ type: 'square', freq: 980 + (i * 37 % 5) * 130, freqEnd: 700, dur: 0.05, gain: 0.04 * vol }); }); })(i); });
    sounds('honk', function (vol) { this.tone({ type: 'sawtooth', freq: 310, freqEnd: 260, dur: 0.22, gain: 0.08 * vol }); this.later(260, function () { this.tone({ type: 'sawtooth', freq: 360, freqEnd: 240, dur: 0.4, gain: 0.08 * vol }); }); });
    sounds('toot', function (vol) { this.tone({ type: 'sine', freq: 1760, dur: 0.14, gain: 0.05 * vol }); this.later(190, function () { this.tone({ type: 'sine', freq: 1760, freqEnd: 1720, dur: 0.3, gain: 0.05 * vol }); this.noise({ filter: 'highpass', freq: 4000, dur: 0.2, gain: 0.02 * vol }); }); });
    sounds('sneeze', function (vol) { this.noise({ filter: 'bandpass', freq: 800, freqEnd: 1700, dur: 0.35, gain: 0.05 * vol }); this.later(420, function () { this.noise({ filter: 'bandpass', freq: 2600, freqEnd: 500, dur: 0.24, gain: 0.3 * vol }); this.tone({ type: 'sawtooth', freq: 320, freqEnd: 120, dur: 0.18, gain: 0.08 * vol }); }); });
    sounds('wings', function (vol) { var self = this; for (var i = 0; i < 9; i++) (function (i) { self.later(i * 62, function () { this.noise({ filter: 'bandpass', freq: 700 + (i % 3) * 200, freqEnd: 320, dur: 0.07, gain: (0.16 - i * 0.012) * vol }); }); })(i); });
  }


  // ==== arrival and picture ====
  // (short: the pictures are made by somebody else)
  var Intro = global.AreaIntro;
  if (Intro) {
    var K = Intro.kit, seg = K.seg;
    Intro.register('wd_rangmahal', {
      name: 'Rang Mahal', tagline: 'Everybody is a colour today. So is the murderer.', accent: '#ff2d87',
      cues: [], shakes: [], tagY: 560, tagAt: 3.4,
      setup: function () { return {}; },
      draw: function (ctx, t) {
        ctx.fillStyle = '#fdf8f0'; ctx.fillRect(0, 0, K.VW, K.VH);
        SIX.forEach(function (c, i) {
          var r = 420 * K.outBack(seg(t, 1.2 + i * 0.35, 2.0 + i * 0.35), 1.1);
          ctx.fillStyle = K.rgba(c, 0.85); ctx.beginPath(); ctx.arc(200 + i * 240, 450 + Math.sin(i * 2.1) * 180, Math.max(0, r), 0, TAU); ctx.fill();
        });
      },
      title: function (ctx, t, d, run) {
        ctx.globalAlpha = run.alpha * seg(t, 3.0, 3.6); ctx.fillStyle = '#6e1626'; ctx.textAlign = 'center';
        ctx.font = 'bold 130px Georgia'; ctx.fillText(run.info.name || 'Rang Mahal', 800, 470); ctx.textAlign = 'left'; ctx.globalAlpha = 1;
      }
    });
  }
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    Thumbs.registerWorld('wd_rangmahal', {
      sky: { top: '#3f8ce6', horizon: '#ffe4cc', sun: [-0.52, 0.72, 0.46], clouds: 0.4, tint: '#fff3de' },
      camera: [[16, 9, 20], [0, 5, 0], 50],
      build: function (parts, k) {
        k.box([0, -0.5, 0], [60, 1, 60], MARBLE); k.box([0, 5, -9], [40, 10, 2], ROSE); k.box([0, 10.4, -9], [42, 0.8, 4], WHITE);
        SIX.forEach(function (c, i) { k.shape('cone', [-9 + i * 3.6, 1, -4], [3, 2, 3], c); });
        k.player(-4, 4, 0.8, { anim: 'run', time: 0.3 }); k.player(4, 5, -2.4, { anim: 'idle', time: 0.4 });
      }
    });
  }
})(window);
