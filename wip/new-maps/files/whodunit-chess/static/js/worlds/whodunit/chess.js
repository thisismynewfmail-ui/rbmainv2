/* Chateau d'Echecs (app/game/maps/events/whodunit/chess.py): what is painted
   on it, what moves in it, the castling's client half, its arrival and its
   picture.

   Decals (all chess_*): marble, ebony and grey floors in checks, parquet,
   cobbles; the counts in silhouette (one looks left, one looks right); the
   rose windows and the stair's great window; the two dials of the double
   clock; tapestries, crests, banners; shelves of books, bottles, plates,
   wine; the problem itself, "mate in two"; the postcards of forty games.

   Rigs (all chess_*): see each. */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2;
  var IVORY = '#fff5df', IVORY_SHADE = '#e5d6b6', EBONY = '#433d4d', EBONY_SHADE = '#2e2a36', JET = '#1c1a22';
  var SILVER = '#c6cedb', GILT = '#e0b84e', SCARLET = '#d01f2e', SNOW = '#fffdf8', WARM = '#ffd48a';

  // ============================================================ painters
  var T = global.Textures;
  if (T && T.registerPainter) {
    var paint = T.registerPainter;
    var fill = function (ctx, c) { ctx.fillStyle = c; ctx.fillRect(0, 0, 128, 128); };
    var rnd = function (seed) { var s = seed; return function () { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; }; };
    var oval = function (ctx, x, y, rx, ry, c) { ctx.fillStyle = c; ctx.beginPath(); ctx.ellipse(x, y, rx, ry, 0, 0, TAU); ctx.fill(); };
    var words = function (ctx, text, x, y, size, c, font) {
      ctx.fillStyle = c; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.font = 'bold ' + size + 'px ' + (font || 'Georgia, serif'); ctx.fillText(text, x, y);
    };
    /* A chessman's outline, standing on (x, y), h tall. */
    var man = function (ctx, kind, x, y, h, c) {
      var u = h / 100;
      ctx.save(); ctx.translate(x, y); ctx.scale(u, u); ctx.fillStyle = c;
      ctx.beginPath(); ctx.moveTo(-26, 0); ctx.lineTo(26, 0); ctx.lineTo(24, -9); ctx.lineTo(16, -14);
      if (kind === 'knight') {
        ctx.lineTo(13, -36); ctx.lineTo(22, -52); ctx.lineTo(24, -70); ctx.lineTo(14, -88); ctx.lineTo(4, -96); ctx.lineTo(0, -86);
        ctx.lineTo(-14, -78); ctx.lineTo(-30, -58); ctx.lineTo(-26, -48); ctx.lineTo(-12, -54); ctx.lineTo(-4, -50); ctx.lineTo(-16, -32); ctx.lineTo(-16, -14);
      } else {
        ctx.lineTo(8, -56); ctx.lineTo(-8, -56); ctx.lineTo(-16, -14);
      }
      ctx.lineTo(-24, -9); ctx.closePath(); ctx.fill();
      if (kind === 'pawn') { oval(ctx, 0, -66, 15, 15, c); ctx.fillRect(-15, -56, 30, 5); }
      if (kind === 'rook') { ctx.fillRect(-13, -60, 26, 50); ctx.fillRect(-20, -78, 40, 18); for (var i = 0; i < 3; i++) ctx.fillRect(-20 + i * 15, -90, 10, 14); }
      if (kind === 'bishop') { ctx.fillRect(-15, -58, 30, 5); oval(ctx, 0, -74, 13, 18, c); oval(ctx, 0, -95, 4.5, 4.5, c); }
      if (kind === 'queen' || kind === 'king') {
        ctx.fillRect(-16, -60, 32, 5);
        ctx.beginPath(); ctx.moveTo(-9, -58); ctx.lineTo(9, -58); ctx.lineTo(19, -84); ctx.lineTo(-19, -84); ctx.closePath(); ctx.fill();
        if (kind === 'king') { ctx.fillRect(-2.6, -104, 5.2, 22); ctx.fillRect(-8, -98, 16, 5); }
        else { for (var q = -2; q <= 2; q++) oval(ctx, q * 8.6, -88, 4, 4, c); oval(ctx, 0, -94, 4.6, 4.6, c); }
      }
      ctx.restore();
    };
    var squares = function (ctx, n, a, b) {
      var s = 128 / n;
      for (var i = 0; i < n; i++) for (var j = 0; j < n; j++) { ctx.fillStyle = (i + j) % 2 ? b : a; ctx.fillRect(i * s, j * s, s + 0.5, s + 0.5); }
    };
    var veins = function (ctx, seed, n, c) {
      var r = rnd(seed);
      ctx.strokeStyle = c; ctx.lineWidth = 1;
      for (var i = 0; i < n; i++) {
        var x = r() * 128, y = r() * 128;
        ctx.beginPath(); ctx.moveTo(x, y);
        for (var k = 0; k < 4; k++) { x += (r() - 0.35) * 26; y += (r() - 0.35) * 26; ctx.lineTo(x, y); }
        ctx.stroke();
      }
    };
    var marble = function (a, b, vein, inlay, seed) {
      return function (ctx) {
        squares(ctx, 4, a, b); veins(ctx, seed, 14, vein);
        ctx.fillStyle = inlay;
        for (var i = 0; i <= 4; i++) for (var j = 0; j <= 4; j++) {
          ctx.save(); ctx.translate(i * 32, j * 32); ctx.rotate(Math.PI / 4); ctx.fillRect(-3, -3, 6, 6); ctx.restore();
        }
      };
    };
    paint('chess_floor_w', marble('#fff4de', '#d8cdbb', 'rgba(120,110,130,0.28)', '#8fa4c8', 5));
    paint('chess_floor_b', marble('#756d8c', '#3a3548', 'rgba(205,205,240,0.2)', '#aab2c6', 9));
    paint('chess_floor_g', marble('#c8c0bc', '#958f98', 'rgba(60,60,80,0.22)', '#d6d6de', 13));
    // checks over whatever colour the part is
    paint('chess_check', function (ctx) {
      ctx.clearRect(0, 0, 128, 128); squares(ctx, 4, 'rgba(255,255,255,0.4)', 'rgba(22,20,34,0.42)');
    });
    paint('chess_frieze', function (ctx) {                 // ten by two, between two gilt lines
      for (var i = 0; i < 10; i++) for (var j = 0; j < 2; j++) { ctx.fillStyle = (i + j) % 2 ? '#3a3446' : '#fff6ee'; ctx.fillRect(i * 12.8, 8 + j * 56, 13.2, 56.5); }
      ctx.fillStyle = GILT; ctx.fillRect(0, 0, 128, 9); ctx.fillRect(0, 119, 128, 9);
    });
    paint('chess_board', function (ctx) {
      fill(ctx, '#5a3422'); ctx.save(); ctx.translate(8, 8); ctx.scale(112 / 128, 112 / 128); squares(ctx, 8, '#fbf1da', '#4a4152'); ctx.restore();
      ctx.strokeStyle = GILT; ctx.lineWidth = 2; ctx.strokeRect(5, 5, 118, 118);
    });
    paint('chess_parquet', function (ctx) {
      ctx.clearRect(0, 0, 128, 128);
      var r = rnd(21);
      for (var i = 0; i < 4; i++) for (var j = 0; j < 4; j++) for (var k = 0; k < 4; k++) {
        var v = r();
        ctx.fillStyle = v > 0.5 ? 'rgba(255,240,205,' + (v - 0.5) * 0.4 + ')' : 'rgba(50,24,8,' + (0.5 - v) * 0.5 + ')';
        if ((i + j) % 2) ctx.fillRect(i * 32, j * 32 + k * 8, 32, 8); else ctx.fillRect(i * 32 + k * 8, j * 32, 8, 32);
        ctx.fillStyle = 'rgba(40,18,6,0.34)';
        if ((i + j) % 2) ctx.fillRect(i * 32, j * 32 + k * 8, 32, 1); else ctx.fillRect(i * 32 + k * 8, j * 32, 1, 32);
      }
      ctx.strokeStyle = 'rgba(40,18,6,0.45)'; ctx.lineWidth = 1.5;
      for (var g = 0; g <= 4; g++) { ctx.beginPath(); ctx.moveTo(g * 32, 0); ctx.lineTo(g * 32, 128); ctx.moveTo(0, g * 32); ctx.lineTo(128, g * 32); ctx.stroke(); }
    });
    paint('chess_cobble', function (ctx) {
      ctx.clearRect(0, 0, 128, 128); fill(ctx, 'rgba(40,38,52,0.42)');
      var r = rnd(33);
      for (var row = 0; row < 8; row++) for (var c = -1; c < 8; c++) {
        ctx.fillStyle = 'rgba(' + (r() > 0.5 ? '255,255,255,' : '120,120,150,') + (0.18 + r() * 0.4) + ')';
        ctx.beginPath(); ctx.ellipse(c * 18 + (row % 2) * 9 + 9, row * 16 + 8, 8, 6.6, 0, 0, TAU); ctx.fill();
      }
    });
    paint('chess_terra', function (ctx) {
      fill(ctx, '#f2e6cc');
      for (var i = 0; i < 4; i++) for (var j = 0; j < 4; j++) {
        ctx.fillStyle = (i + j) % 2 ? '#cf7f52' : '#dba06e'; ctx.fillRect(i * 32 + 1.5, j * 32 + 1.5, 29, 29);
        ctx.fillStyle = '#f2e6cc'; ctx.beginPath(); ctx.moveTo(i * 32 + 16, j * 32 + 9); ctx.lineTo(i * 32 + 23, j * 32 + 16);
        ctx.lineTo(i * 32 + 16, j * 32 + 23); ctx.lineTo(i * 32 + 9, j * 32 + 16); ctx.fill();
      }
    });
    // ---- the counts, cut in paper: 0 and 2 look right, 1 and 3 look left
    [0, 1, 2, 3].forEach(function (k) {
      paint('chess_count' + k, function (ctx) {
        var dark = k > 1;
        fill(ctx, dark ? '#2e3a52' : '#d9e4ea');
        oval(ctx, 64, 64, 54, 60, dark ? '#46587a' : '#fbf4e2');
        ctx.save();
        if (k % 2) { ctx.translate(128, 0); ctx.scale(-1, 1); }
        ctx.fillStyle = dark ? '#f6eeda' : '#24202c';
        // shoulders, the neck, a face in profile with its nose, the wig's queue or a tall hat
        ctx.beginPath(); ctx.moveTo(18, 124); ctx.quadraticCurveTo(24, 92, 52, 88); ctx.lineTo(54, 76);
        ctx.quadraticCurveTo(36, 66, 38, 46); ctx.quadraticCurveTo(42, 24, 66, 24); ctx.quadraticCurveTo(84, 26, 85, 42);
        ctx.lineTo(94, 56); ctx.lineTo(86, 60); ctx.lineTo(88, 66); ctx.lineTo(84, 69); ctx.lineTo(85, 76); ctx.quadraticCurveTo(78, 82, 70, 80);
        ctx.lineTo(72, 88); ctx.quadraticCurveTo(100, 92, 106, 124); ctx.closePath(); ctx.fill();
        if (k < 2) { ctx.fillRect(30, 40, 12, 26); ctx.beginPath(); ctx.moveTo(36, 62); ctx.lineTo(22, 86); ctx.lineTo(34, 88); ctx.lineTo(44, 66); ctx.fill(); }
        else { ctx.fillRect(30, 26, 62, 5); ctx.fillRect(42, 2, 40, 26); }
        ctx.fillStyle = dark ? '#8fa2c4' : '#c8a24e'; ctx.fillRect(58, 88, 14, 5);
        man(ctx, ['king', 'queen', 'bishop', 'rook'][k], 30, 122, 20, dark ? '#46587a' : '#fbf4e2');
        ctx.restore();
        ctx.strokeStyle = GILT; ctx.lineWidth = 3; ctx.beginPath(); ctx.ellipse(64, 64, 55, 61, 0, 0, TAU); ctx.stroke();
      });
    });
    // ---- stained glass: a rose of eight, and what is in the middle of it
    var rose = function (cols, heart, kind, ground) {
      return function (ctx) {
        fill(ctx, ground);
        for (var ring = 0; ring < 3; ring++) {
          var n = [16, 8, 8][ring], r0 = [62, 45, 27][ring], r1 = [46, 28, 14][ring];
          for (var i = 0; i < n; i++) {
            var a = i / n * TAU + (ring === 1 ? TAU / 16 : 0), b = a + TAU / n;
            ctx.fillStyle = cols[(i + ring) % cols.length];
            ctx.beginPath(); ctx.arc(64, 64, r0, a + 0.03, b - 0.03); ctx.arc(64, 64, r1, b - 0.05, a + 0.05, true); ctx.closePath(); ctx.fill();
          }
        }
        oval(ctx, 64, 64, 13, 13, heart);
        man(ctx, kind, 64, 75, 23, '#2a2638');
        ctx.fillStyle = cols[1];
        [[8, 8], [120, 8], [8, 120], [120, 120]].forEach(function (c) { ctx.beginPath(); ctx.arc(c[0], c[1], 9, 0, TAU); ctx.fill(); });
        ctx.strokeStyle = '#2a2638'; ctx.lineWidth = 2.4;
        [62, 45, 27, 13].forEach(function (r) { ctx.beginPath(); ctx.arc(64, 64, r, 0, TAU); ctx.stroke(); });
        for (var k = 0; k < 16; k++) { ctx.beginPath(); ctx.moveTo(64 + Math.cos(k * TAU / 16) * 45, 64 + Math.sin(k * TAU / 16) * 45); ctx.lineTo(64 + Math.cos(k * TAU / 16) * 62, 64 + Math.sin(k * TAU / 16) * 62); ctx.stroke(); }
      };
    };
    paint('chess_rose', rose(['#2f7fe0', '#ffc94a', '#38b27a', '#8a5ae0'], '#fff3c4', 'bishop', '#1f3a6a'));
    paint('chess_rose_w', rose(['#7fc4ff', '#ffe08a', '#d8efff', '#ffc94a'], '#ffffff', 'king', '#dfe9f6'));
    paint('chess_rose_b', rose(['#7a4ad8', '#c9d3ea', '#4a5ad0', '#e6b8ff'], '#f0e6ff', 'king', '#2a2140'));
    paint('chess_window', function (ctx) {
      fill(ctx, '#e9f2fb');
      for (var i = 0; i < 8; i++) for (var j = 0; j < 8; j++) {
        var edge = i === 0 || j === 0 || i === 7 || j === 7;
        ctx.fillStyle = (i + j) % 2 ? (edge ? '#3a8ae0' : '#bfe0ff') : (edge ? '#ffd35a' : '#fffaf0');
        ctx.fillRect(i * 16 + 0.8, j * 16 + 0.8, 14.4, 14.4);
      }
      ctx.save(); ctx.beginPath(); ctx.rect(0, 0, 64, 128); ctx.clip(); man(ctx, 'queen', 64, 112, 96, '#fff3cf'); ctx.restore();
      ctx.save(); ctx.beginPath(); ctx.rect(64, 0, 64, 128); ctx.clip(); man(ctx, 'queen', 64, 112, 96, '#3a3350'); ctx.restore();
      ctx.strokeStyle = '#3a3a4e'; ctx.lineWidth = 1.4;
      for (var g = 0; g <= 8; g++) { ctx.beginPath(); ctx.moveTo(g * 16, 0); ctx.lineTo(g * 16, 128); ctx.moveTo(0, g * 16); ctx.lineTo(128, g * 16); ctx.stroke(); }
    });
    // ---- the two dials of the clock over the gate
    var dial = function (face, ink, name) {
      return function (ctx) {
        fill(ctx, face); oval(ctx, 64, 64, 62, 62, face);
        ctx.strokeStyle = ink; ctx.lineWidth = 3; ctx.beginPath(); ctx.arc(64, 64, 59, 0, TAU); ctx.stroke();
        ctx.lineWidth = 1; ctx.beginPath(); ctx.arc(64, 64, 41, 0, TAU); ctx.stroke();
        var R = ['XII', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI'];
        for (var i = 0; i < 60; i++) {
          var a = i / 60 * TAU; ctx.lineWidth = i % 5 ? 1 : 3;
          ctx.beginPath(); ctx.moveTo(64 + Math.sin(a) * 55, 64 - Math.cos(a) * 55); ctx.lineTo(64 + Math.sin(a) * 58.5, 64 - Math.cos(a) * 58.5); ctx.stroke();
        }
        R.forEach(function (n, k) {
          var b = k / 12 * TAU;
          ctx.save(); ctx.translate(64 + Math.sin(b) * 48, 64 - Math.cos(b) * 48); ctx.rotate(b); words(ctx, n, 0, 0, 12, ink); ctx.restore();
        });
        words(ctx, name, 64, 86, 10, ink);
      };
    };
    paint('chess_dial_w', dial('#fff8e6', '#241f2c', 'BLANC'));
    paint('chess_dial_b', dial('#2a2633', '#f4e7bf', 'NOIR'));
    // ---- cloth
    paint('chess_tapestry_w', function (ctx) {
      fill(ctx, '#274b7c'); ctx.fillStyle = '#e9d9a8'; ctx.fillRect(6, 6, 116, 116); fill2(ctx, 10, 10, 108, 108, '#3f6ea6');
      for (var i = 0; i < 8; i++) for (var j = 0; j < 3; j++) { ctx.fillStyle = (i + j) % 2 ? '#8fb4dc' : '#cfe0f2'; ctx.beginPath(); ctx.moveTo(10 + i * 13.5, 82 + j * 12); ctx.lineTo(23.5 + i * 13.5, 82 + j * 12); ctx.lineTo(23.5 + i * 13.5, 94 + j * 12); ctx.lineTo(10 + i * 13.5, 94 + j * 12); ctx.fill(); }
      ctx.fillStyle = '#f2dc96'; ctx.beginPath(); ctx.arc(96, 30, 9, 0, TAU); ctx.fill();
      man(ctx, 'knight', 40, 88, 52, '#fdf6e2'); man(ctx, 'knight', 84, 102, 40, '#241f34'); man(ctx, 'rook', 106, 84, 26, '#fdf6e2');
      man(ctx, 'pawn', 62, 112, 20, '#fdf6e2'); man(ctx, 'pawn', 22, 112, 20, '#241f34');
    });
    function fill2(ctx, x, y, w, h, c) { ctx.fillStyle = c; ctx.fillRect(x, y, w, h); }
    var crest = function (a, b, ink) {
      return function (ctx) {
        fill(ctx, a);
        ctx.save(); ctx.beginPath(); ctx.moveTo(22, 14); ctx.lineTo(106, 14); ctx.lineTo(106, 62); ctx.quadraticCurveTo(102, 92, 64, 108); ctx.quadraticCurveTo(26, 92, 22, 62); ctx.closePath();
        ctx.clip(); fill2(ctx, 22, 14, 42, 50, b); fill2(ctx, 64, 14, 42, 50, ink); fill2(ctx, 22, 64, 42, 50, ink); fill2(ctx, 64, 64, 42, 50, b);
        man(ctx, 'rook', 43, 58, 34, ink); man(ctx, 'knight', 85, 58, 36, b); man(ctx, 'bishop', 49, 98, 28, b); man(ctx, 'king', 79, 98, 28, ink); ctx.restore();
        ctx.strokeStyle = GILT; ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(22, 14); ctx.lineTo(106, 14); ctx.lineTo(106, 62); ctx.quadraticCurveTo(102, 92, 64, 108); ctx.quadraticCurveTo(26, 92, 22, 62); ctx.closePath(); ctx.stroke();
        words(ctx, "J'ADOUBE", 64, 119, 13, b);
      };
    };
    paint('chess_crest_w', crest('#4a78b0', '#fff8e6', '#2a2633'));
    paint('chess_crest_b', crest('#322e3b', '#e9e4f2', '#6a5a9a'));
    var banner = function (a, b, ink) {
      return function (ctx) {
        fill(ctx, a); ctx.fillStyle = b; ctx.fillRect(0, 0, 10, 128); ctx.fillRect(118, 0, 10, 128); ctx.fillRect(0, 0, 128, 8);
        squares4(ctx, 14, 92, 100, 25, ink, b); man(ctx, 'king', 64, 84, 68, ink);
      };
    };
    function squares4(ctx, x, y, w, h, a, b) { var s = w / 8; for (var i = 0; i < 8; i++) for (var j = 0; j < 2; j++) { ctx.fillStyle = (i + j) % 2 ? a : b; ctx.fillRect(x + i * s, y + j * h / 2, s, h / 2); } }
    paint('chess_banner_w', banner('#fff8e6', GILT, '#3a3346'));
    paint('chess_banner_b', banner('#3a3446', SILVER, '#f0ead8'));
    // hung three times as long as they are wide, so drawn squashed
    var tall = function (a, b, ink, other) {
      return function (ctx) {
        ctx.save(); ctx.scale(1, 1 / 3);
        fill2(ctx, 0, 0, 128, 384, a); fill2(ctx, 0, 0, 10, 384, b); fill2(ctx, 118, 0, 10, 384, b); fill2(ctx, 0, 0, 128, 12, b);
        for (var i = 0; i < 6; i++) for (var j = 0; j < 2; j++) { fill2(ctx, 16 + i * 16, 24 + j * 16, 16, 16, (i + j) % 2 ? ink : other); fill2(ctx, 16 + i * 16, 330 + j * 16, 16, 16, (i + j) % 2 ? other : ink); }
        man(ctx, 'king', 64, 196, 122, ink); man(ctx, 'rook', 38, 306, 70, ink); man(ctx, 'knight', 88, 306, 74, ink);
        fill2(ctx, 16, 208, 96, 5, b); ctx.restore();
      };
    };
    paint('chess_tall_r', tall(SCARLET, GILT, '#fff3de', '#3a2030'));
    paint('chess_tall_w', tall('#fff8ee', GILT, '#3a3346', '#c9d4ea'));
    paint('chess_tall_b', tall('#3a3446', SILVER, '#fff3de', '#6a5f84'));
    paint('chess_ermine', function (ctx) {
      ctx.clearRect(0, 0, 128, 128); ctx.fillStyle = '#1c1a22';
      for (var i = 0; i < 4; i++) for (var j = 0; j < 4; j++) {
        var x = i * 32 + (j % 2 ? 24 : 8), y = j * 32 + 14;
        ctx.beginPath(); ctx.moveTo(x, y - 8); ctx.quadraticCurveTo(x + 5, y + 4, x + 3, y + 9); ctx.lineTo(x - 3, y + 9); ctx.quadraticCurveTo(x - 5, y + 4, x, y - 8); ctx.fill();
        [-5, 0, 5].forEach(function (d) { oval(ctx, x + d, y - 10 - (d ? 0 : 3), 1.6, 1.6, '#1c1a22'); });
      }
    });
    paint('chess_velvet', function (ctx) {
      ctx.clearRect(0, 0, 128, 128);
      for (var i = 0; i < 3; i++) for (var j = 0; j < 3; j++) {
        man(ctx, (i + j) % 2 ? 'queen' : 'pawn', 22 + i * 43 + (j % 2) * 20, 40 + j * 42, 34, 'rgba(255,225,255,0.24)');
      }
      ctx.strokeStyle = 'rgba(255,225,255,0.18)'; ctx.lineWidth = 2;
      for (var k = -2; k < 5; k++) { ctx.beginPath(); ctx.moveTo(k * 43, 0); ctx.lineTo(k * 43 + 128, 128); ctx.moveTo(k * 43 + 128, 0); ctx.lineTo(k * 43, 128); ctx.stroke(); }
    });
    paint('chess_music', function (ctx) {
      fill(ctx, '#fffaf0'); ctx.strokeStyle = '#5a5464'; ctx.lineWidth = 1;
      for (var s = 0; s < 4; s++) for (var l = 0; l < 5; l++) { ctx.beginPath(); ctx.moveTo(8, 14 + s * 29 + l * 4); ctx.lineTo(120, 14 + s * 29 + l * 4); ctx.stroke(); }
      var r = rnd(3); ctx.fillStyle = '#1c1a22';
      for (s = 0; s < 4; s++) for (var n = 0; n < 9; n++) { var y = 14 + s * 29 + r() * 16, x = 18 + n * 12; oval(ctx, x, y, 3, 2.2, '#1c1a22'); ctx.fillRect(x + 2, y - 12, 1.4, 12); }
    });
    // ---- shelves
    var shelf = function (rows, back, draw) {
      return function (ctx) {
        fill(ctx, back); var h = 128 / rows, r = rnd(rows * 17 + back.length + draw.length * 5);
        for (var k = 0; k < rows; k++) { draw(ctx, r, k, k * h, h); fill2(ctx, 0, (k + 1) * h - 4, 128, 4, '#6a4a30'); fill2(ctx, 0, (k + 1) * h - 4, 128, 1, 'rgba(255,240,210,0.35)'); }
      };
    };
    paint('chess_books', shelf(3, '#1f1a22', function (ctx, r, k, y, h) {
      var x = 2, C = ['#7a5230', '#2f5a4a', '#3a4a7a', '#8a7440', '#5a3a62', '#50505e', '#a8824a', '#2f6a6a'];
      while (x < 122) {
        var w = 6 + r() * 7, t = h - 10 - r() * 8, c = C[Math.floor(r() * C.length)];
        fill2(ctx, x, y + h - 4 - t, w - 1, t, c); fill2(ctx, x, y + h - 4 - t, 1.4, t, 'rgba(255,255,255,0.2)');
        fill2(ctx, x + 1, y + h - 4 - t * 0.8, w - 3, 2, '#e6c873'); fill2(ctx, x + 1, y + h - 4 - t * 0.3, w - 3, 2, '#e6c873'); x += w;
      }
    }));
    paint('chess_bottles', shelf(3, '#22303a', function (ctx, r, k, y, h) {
      var C = ['#5ae08a', '#5ac8e8', '#a87ae8', '#e8b04a', '#e8f0f4', '#3a8a6a'];
      for (var i = 0; i < 8; i++) {
        var c = C[Math.floor(r() * C.length)], x = 5 + i * 15.4, t = 14 + r() * 12;
        fill2(ctx, x + 3.5, y + h - 4 - t - 7, 4, 8, c); ctx.fillStyle = c; ctx.beginPath(); ctx.ellipse(x + 5.5, y + h - 4 - t / 2, 6, t / 2, 0, 0, TAU); ctx.fill();
        fill2(ctx, x + 1.5, y + h - 4 - t * 0.62, 8, 5, '#f6eeda'); fill2(ctx, x + 3, y + h - 4 - t - 9, 5, 3, '#7a5230');
        fill2(ctx, x + 2, y + h - 4 - t * 0.86, 1.6, t * 0.5, 'rgba(255,255,255,0.5)');
      }
    }));
    paint('chess_plates', shelf(3, '#f7fafd', function (ctx, r, k, y, h) {
      for (var i = 0; i < 4; i++) {
        var x = 16 + i * 32, c = y + h - 21;
        oval(ctx, x, c, 14, 14, '#2f68b8'); oval(ctx, x, c, 12, 12, '#ffffff'); oval(ctx, x, c, 8.6, 8.6, '#dbe8f8');
        man(ctx, ['king', 'queen', 'bishop', 'knight', 'rook', 'pawn'][(i + k * 2) % 6], x, c + 7, 14, '#2f68b8');
      }
    }));
    paint('chess_wine', function (ctx) {
      fill(ctx, '#2a1a14'); ctx.strokeStyle = '#8a5a34'; ctx.lineWidth = 5;
      for (var k = -3; k < 6; k++) { ctx.beginPath(); ctx.moveTo(k * 32, 0); ctx.lineTo(k * 32 + 128, 128); ctx.moveTo(k * 32 + 128, 0); ctx.lineTo(k * 32, 128); ctx.stroke(); }
      for (var i = 0; i < 9; i++) for (var j = 0; j < 9; j++) {
        if ((i + j) % 2 === 0) continue;
        oval(ctx, i * 16, j * 16, 6, 6, '#2f5a44'); oval(ctx, i * 16, j * 16, 3.6, 3.6, (i * 3 + j) % 4 ? '#e2c069' : '#f2f2f6');
      }
    });
    paint('chess_tools', function (ctx) {
      fill(ctx, '#a87e4a'); ctx.fillStyle = 'rgba(60,30,10,0.4)';
      for (var i = 0; i < 12; i++) for (var j = 0; j < 12; j++) ctx.fillRect(i * 11 + 4, j * 11 + 4, 2, 2);
      [[18, 14, 40], [36, 14, 54], [54, 14, 46], [72, 14, 60]].forEach(function (t) { fill2(ctx, t[0] - 2, t[1] + t[2] * 0.45, 4, t[2] * 0.55, '#c8ccd8'); fill2(ctx, t[0] - 4, t[1], 8, t[2] * 0.5, '#6a3a20'); });
      ctx.strokeStyle = '#c8ccd8'; ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(90, 20); ctx.lineTo(118, 64); ctx.stroke(); fill2(ctx, 84, 10, 16, 14, '#6a3a20');
      man(ctx, 'knight', 30, 120, 34, '#6a4a28'); man(ctx, 'pawn', 62, 120, 28, '#6a4a28'); man(ctx, 'rook', 96, 120, 34, '#6a4a28');
    });
    paint('chess_gears', function (ctx) {
      fill(ctx, '#3a2a20');
      [[34, 36, 24, 12, '#d8b04a'], [82, 46, 30, 16, '#b87a3a'], [40, 92, 28, 14, '#c8ccd8'], [98, 100, 20, 10, '#d8b04a'], [70, 84, 12, 8, '#8a6a30']].forEach(function (g) {
        ctx.fillStyle = g[4];
        for (var k = 0; k < g[3]; k++) { ctx.save(); ctx.translate(g[0], g[1]); ctx.rotate(k / g[3] * TAU); ctx.fillRect(-2.6, -g[2] - 3, 5.2, 8); ctx.restore(); }
        oval(ctx, g[0], g[1], g[2], g[2], g[4]); oval(ctx, g[0], g[1], g[2] * 0.72, g[2] * 0.72, 'rgba(30,18,10,0.35)'); oval(ctx, g[0], g[1], g[2] * 0.2, g[2] * 0.2, '#2a1a10');
      });
    });
    // ---- the problem: the position on the great Board, white to move
    paint('chess_problem', function (ctx) {
      fill(ctx, '#f7eed6'); words(ctx, 'WHITE TO MOVE', 64, 8, 9, '#2a2230'); words(ctx, 'MATE IN TWO', 64, 121, 10, '#2a2230');
      var s = 12.6, x0 = 13.6, y0 = 14;
      for (var i = 0; i < 8; i++) for (var j = 0; j < 8; j++) { ctx.fillStyle = (i + j) % 2 ? '#a99a86' : '#fffaf0'; ctx.fillRect(x0 + i * s, y0 + j * s, s, s); }
      ctx.strokeStyle = '#2a2230'; ctx.lineWidth = 1.6; ctx.strokeRect(x0, y0, s * 8, s * 8);
      var W = 'Kc1 Rd1 Qb3 Bg5 Pa2 Pb2 Pc2 Pe4 Pf2 Pg2 Ph2', B = 'Ke8 Qe6 Rh8 Bf8 Nd7 Pa7 Pe5 Pf7 Pg7 Ph7', K = { K: 'king', Q: 'queen', R: 'rook', B: 'bishop', N: 'knight', P: 'pawn' };
      [[W, '#fffdf6', '#2a2230'], [B, '#2a2230', '#2a2230']].forEach(function (side) {
        side[0].split(' ').forEach(function (m) {
          var x = x0 + ('abcdefgh'.indexOf(m[1]) + 0.5) * s, y = y0 + (8 - m[2] + 0.92) * s;
          man(ctx, K[m[0]], x, y + 0.4, 12.4, side[2]); if (side[1] !== side[2]) man(ctx, K[m[0]], x, y - 0.7, 9.6, side[1]);
        });
      });
    });
    paint('chess_postcards', function (ctx) {
      fill(ctx, '#8a6a48'); var r = rnd(77), pins = [];
      for (var i = 0; i < 5; i++) for (var j = 0; j < 5; j++) {
        var x = 4 + i * 25 + r() * 4, y = 4 + j * 25 + r() * 4;
        ctx.save(); ctx.translate(x + 10, y + 8); ctx.rotate((r() - 0.5) * 0.3); fill2(ctx, -10, -7, 20, 14, ['#fff8e6', '#e8f0f8', '#f6e6c8'][Math.floor(r() * 3)]);
        ctx.fillStyle = '#5a5464'; for (var l = 0; l < 3; l++) ctx.fillRect(-8, -4 + l * 4, 9 + r() * 3, 1); fill2(ctx, 4, -5, 4.4, 5, ['#4a8ac8', '#4aa86a', '#8a5ac8'][Math.floor(r() * 3)]); ctx.restore(); pins.push([x + 10, y + 3]);
      }
      ctx.strokeStyle = SCARLET; ctx.lineWidth = 1.6; ctx.beginPath();
      [0, 6, 13, 7, 21, 16, 9, 18, 24, 11, 3].forEach(function (p, k) { if (k) ctx.lineTo(pins[p][0], pins[p][1]); else ctx.moveTo(pins[p][0], pins[p][1]); }); ctx.stroke();
      pins.forEach(function (p) { oval(ctx, p[0], p[1], 1.8, 1.8, SCARLET); });
    });
    paint('chess_keys', function (ctx) {
      fill(ctx, '#6a4a30'); ctx.strokeStyle = GILT; ctx.lineWidth = 2.4;
      for (var i = 0; i < 4; i++) for (var j = 0; j < 3; j++) {
        var x = 18 + i * 30, y = 14 + j * 40; words(ctx, 'abcd'[i] + (j + 1), x, y, 9, '#f6eeda');
        if (i === 2 && j === 1) continue;                      // (somebody has that one)
        ctx.beginPath(); ctx.arc(x, y + 12, 4.4, 0, TAU); ctx.moveTo(x, y + 16.4); ctx.lineTo(x, y + 30); ctx.moveTo(x, y + 29); ctx.lineTo(x + 5, y + 29); ctx.moveTo(x, y + 25); ctx.lineTo(x + 4, y + 25); ctx.stroke();
      }
    });
    paint('chess_bells', function (ctx) {
      fill(ctx, '#e8dcc0'); ctx.strokeStyle = '#8a6a30'; ctx.lineWidth = 2;
      for (var j = 0; j < 4; j++) {
        fill2(ctx, 4, j * 32 + 3, 120, 3, '#6a4a30');
        for (var i = 0; i < 6; i++) {
          var x = 14 + i * 20, y = j * 32 + 6;
          ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x, y + 5); ctx.stroke();
          ctx.fillStyle = GILT; ctx.beginPath(); ctx.moveTo(x - 6, y + 15); ctx.quadraticCurveTo(x - 4, y + 5, x, y + 5); ctx.quadraticCurveTo(x + 4, y + 5, x + 6, y + 15); ctx.fill();
          words(ctx, 'abcdefgh'[i] + (8 - j * 2), x, y + 21, 7, '#2a2230');
        }
      }
    });
    paint('chess_harness', function (ctx) {
      fill(ctx, '#c8a878'); ctx.strokeStyle = '#4a2c1a'; ctx.lineWidth = 6;
      [[34, 46, 22], [92, 46, 22]].forEach(function (c) { ctx.beginPath(); ctx.ellipse(c[0], c[1], 16, c[2] + 6, 0, 0, TAU); ctx.stroke(); });
      ctx.lineWidth = 3; ctx.strokeStyle = '#2a1a12';
      for (var k = 0; k < 4; k++) { ctx.beginPath(); ctx.moveTo(16 + k * 32, 82); ctx.quadraticCurveTo(24 + k * 32, 124, 34 + k * 32, 84); ctx.stroke(); }
      for (k = 0; k < 7; k++) oval(ctx, 12 + k * 17, 82, 3, 3, GILT); fill2(ctx, 0, 6, 128, 5, '#6a4a30');
    });
  }

  // ================================================================ rigs
  var Rigs = global.Rigs, W = global.WdRig;
  if (Rigs && W) {
    var frame = Rigs.frame, child = Rigs.child, hash = Rigs.hash, point = Rigs.point;
    var person = W.person, mix = W.mix, pose = W.pose, grip = W.grip, smooth = W.smooth, clamp = W.clamp;
    var HATS = W.HATS, WEAR = W.WEAR, PROPS = W.PROPS;
    var Z0 = frame([0, 0, 0], 0, 1);
    var reg = Rigs.register;

    var viewer = function (ctx) { return ctx.viewer ? ctx.viewer() : null; };
    var viewerAt = function (ctx, p) { var v = viewer(ctx); return v && v.eye ? W.dist(v.eye, p) : 1e9; };
    var castling = function (ctx) { var tw = ctx.twist ? ctx.twist() : null; return tw && tw.kind === 'castling' ? (tw.on ? 1 : (tw.warn ? 0.5 : 0)) : 0; };
    var nearest = function (ctx, p, r) {
      var best = null, bd = r;
      (ctx.players ? ctx.players() : []).forEach(function (pl) { var d = W.dist(pl.pos, p); if (d < bd) { bd = d; best = pl; } });
      return best;
    };
    /* A sound every ``every`` seconds while somebody is within ``r`` of p. */
    var chime = function (ctx, st, t, p, r, every, name, vol) {
      if (!ctx.sound || t - (st.rang || -99) < every || viewerAt(ctx, p) > r) return;
      st.rang = t; ctx.sound(name, p, vol);
    };
    var mid = function (pts) {
      var m = [0, 0, 0]; pts.forEach(function (q) { for (var i = 0; i < 3; i++) m[i] += q[i] / pts.length; }); return m;
    };
    var spread = function (pts, m) { var r = 0; pts.forEach(function (q) { r = Math.max(r, W.dist(q, m)); }); return r; };

    /* One small chessman (a table's, the Automaton's), ``h`` tall, in a frame. */
    var little = function (pen, f, kind, h, main, trim) {
      var w = h * 0.42;
      pen.part(f, 'cyl', [0, h * 0.06, 0], [w, h * 0.12, w], main);
      if (kind === 'knight') {
        pen.part(f, 'box', [0, h * 0.36, -w * 0.05], [w * 0.42, h * 0.5, w * 0.5], main);
        pen.part(f, 'box', [0, h * 0.72, w * 0.14], [w * 0.4, h * 0.3, w * 0.8], main);
        pen.part(f, 'box', [0, h * 0.92, -w * 0.16], [w * 0.3, h * 0.14, w * 0.2], main);
        return;
      }
      pen.part(f, 'cyl', [0, h * 0.34, 0], [w * 0.5, h * 0.48, w * 0.5], main);
      pen.part(f, 'cyl', [0, h * 0.58, 0], [w * 0.66, h * 0.05, w * 0.66], trim || main);
      if (kind === 'pawn') pen.part(f, 'sph', [0, h * 0.78, 0], [w * 0.8, h * 0.38, w * 0.8], main);
      else if (kind === 'rook') pen.part(f, 'cyl', [0, h * 0.76, 0], [w * 0.86, h * 0.34, w * 0.86], main);
      else if (kind === 'bishop') pen.part(f, 'teardrop', [0, h * 0.8, 0], [w * 0.66, h * 0.44, w * 0.66], main);
      else {
        pen.part(f, 'flare', [0, h * 0.75, 0], [w * 0.86, h * 0.3, w * 0.86], main);
        if (kind === 'king') { pen.part(f, 'box', [0, h * 0.99, 0], [w * 0.12, h * 0.18, w * 0.12], trim || main); pen.part(f, 'box', [0, h * 1.0, 0], [w * 0.36, h * 0.05, w * 0.12], trim || main); }
        else pen.part(f, 'sph', [0, h * 0.94, 0], [w * 0.3, h * 0.12, w * 0.3], trim || main);
      }
    };

    /* The great double clock over the gate.  White's dial and Black's, on both
       faces; only the side to move has its hands turning, and the plunger on
       the roof of whoever has just moved is down.  When it is struck, both
       run wild.  Behind the dials: the train of wheels, the pendulum. */
    reg('chess_clock', function (spec, ctx) {
      var p = spec.p, dx = spec.dx, dz = spec.dz, R = spec.r, st = { wild: 0, turn: 0, a: [0, 0] }, tick = { rang: 0 };
      return {
        radius: 60,
        update: function (dt) { st.wild += ((castling(ctx) === 1 ? 1 : 0) - st.wild) * Math.min(1, dt * 1.6); st.a[0] += dt * st.wild * 9; st.a[1] -= dt * st.wild * 7; },
        draw: function (pen, t) {
          var period = 15, n = Math.floor(t / period), side = n % 2, into = t % period;
          var full = Math.floor(n / 2) * period;
          var run = [full + (side === 0 ? into : period), full + (side === 1 ? into : 0)];
          for (var k = 0; k < 2; k++) {
            var beat = Math.floor(run[k]) + smooth(((run[k] % 1) - 0.8) / 0.2);     // (the hand jumps on the second)
            var m = beat / 60 * TAU + st.a[k], h = beat / 720 * TAU + 5.2 + k * 0.4 + st.a[k] / 12, ink = k ? '#f4e7bf' : '#241f2c';
            for (var s = -1; s <= 1; s += 2) {
              var f = frame([p[0] + (k ? dx : -dx), p[1], p[2] + s * dz], s > 0 ? 0 : Math.PI, 1);
              pen.part(child(f, [0, 0, 0.06], 0, 0, -h), 'box', [0, R * 0.24, 0], [0.62, R * 0.54, 0.1], ink);
              pen.part(child(f, [0, 0, 0.2], 0, 0, -m), 'box', [0, R * 0.36, 0], [0.36, R * 0.82, 0.1], ink);
              pen.part(child(f, [0, 0, 0.32], 0, 0, -m), 'box', [0, R * 0.7, 0], [0.8, 0.8, 0.08], SCARLET, { rz: Math.PI / 4 });
              pen.part(f, 'cyl', [0, 0, 0.3], [1.0, 0.3, 1.0], GILT, { m: 'metal', rx: Math.PI / 2 });
              // the flag by the twelve: up as the time runs out
              var up = 0.4 + 0.9 * (into / period) * (side === k ? 1 : 0) + st.wild * 0.4;
              pen.part(child(f, [-1.0, R * 0.8, 0.12], 0, 0, -up), 'box', [0.8, 0, 0], [1.6, 0.44, 0.1], SCARLET);
            }
            // the plunger: down for whoever has just moved
            var down = side === k ? 0 : 1;
            var press = side === k ? 1 - smooth(into / 0.35) : smooth(into / 0.2);
            var py = spec.roof + 2.5 - (down ? press : press) * 1.3 - st.wild * (0.5 + 0.5 * Math.sin(t * 9 + k * 3)) * 0.9;
            var pf = frame([p[0] + (k ? dx : -dx), py, p[2]], 0, 1);
            pen.part(pf, 'cyl', [0, 0.6, 0], [4.8, 2.4, 4.8], k ? '#3a3546' : '#fff3d8');
            pen.part(pf, 'cyl', [0, 1.9, 0], [5.6, 0.5, 5.6], GILT, { m: 'metal' });
            pen.part(pf, 'cyl', [0, 2.2, 0], [4.6, 0.2, 4.6], k ? '#2a2632' : SNOW);
          }
          if (!pen.near || viewerAt(ctx, p) > 60) return;
          // the works: each wheel drives the next the other way
          var y0 = spec.floor, a = Math.floor(t) + smooth(((t % 1) - 0.75) / 0.25), sp = 0.26 * (1 + st.wild * 5);
          if (st.wild > 0.05) a = t;
          [[-7.4, 6.4, 0, 7.0, 1], [-2.6, 9.0, 0.5, 4.6, -1.5], [2.0, 6.6, 0, 5.6, 1.25], [7.4, 6.2, 0.5, 7.4, -0.95], [-10.8, 9.6, 0.9, 3.4, -2], [10.8, 9.8, 0.9, 3.6, 1.9], [0, 3.4, 0.9, 3.2, -2.1]].forEach(function (g, i) {
            var gf = child(frame([p[0] + g[0], y0 + g[1], p[2] + g[2]], 0, 1), [0, 0, 0], 0, 0, a * sp * g[4]);
            pen.part(gf, 'cog', [0, 0, 0], [g[3], g[3], 0.7], i % 3 === 1 ? '#c87a3a' : GILT, { m: 'metal' });
            for (var q = 0; q < 3; q++) pen.part(gf, 'box', [0, 0, 0], [g[3] * 0.62, 0.34, 0.9], '#8a6a30', { rz: q * Math.PI / 3 });
            pen.part(gf, 'cyl', [0, 0, 0], [0.9, 1.6, 0.9], SILVER, { m: 'metal', rx: Math.PI / 2 });
          });
          var sw = Math.sin(t * Math.PI) * 0.2, top = [p[0], y0 + 10.4, p[2] - 2.6], pd = child(frame(top, 0, 1), [0, 0, 0], 0, 0, sw);
          pen.part(pd, 'box', [0, -4.0, 0], [0.26, 8.0, 0.14], GILT, { m: 'metal' });
          pen.part(pd, 'cyl', [0, -8.2, 0], [2.6, 0.5, 2.6], GILT, { m: 'metal', rx: Math.PI / 2 });
          little(pen, child(pd, [0, -9.0, 0.34], 0, 0, 0), 'king', 1.7, '#fff3d8', GILT);
          for (var wt = -1; wt <= 1; wt += 2) {
            var wy = y0 + 2.6 + 3.2 * (0.5 + 0.5 * Math.sin(t * 0.05 * wt + 1));
            pen.rod([p[0] + wt * 4.8, y0 + 10.6, p[2] + 2.8], [p[0] + wt * 4.8, wy + 2.2, p[2] + 2.8], 0.1, '#8a8e9a', { m: 'metal' });
            little(pen, frame([p[0] + wt * 4.8, wy, p[2] + 2.8], 0, 1), wt < 0 ? 'queen' : 'king', 2.6, wt < 0 ? '#fff3d8' : '#3a3546', SILVER);
          }
          chime(ctx, tick, t, [p[0], y0 + 4, p[2]], 34, 1.0, 'wd_chess_tick', 0.5);
        }
      };
    });

    /* Black swans on the stretch of moat they keep from freezing: red bills. */
    reg('chess_swans', function (spec, ctx) {
      var F = global.Fauna, p = spec.p;
      if (!F) return null;
      var hx = spec.half_x, hz = spec.half_z, half = Math.ceil((spec.n || 4) / 2), flocks = [];
      for (var k = 0; k < half; k++) {
        var z = p[2] + ((k + 0.5) / half - 0.5) * hz * 2, r = hz / half * 0.8;
        var fl = F.Flock(mix(spec, { seed: k * 7 + 1 }), ctx, { kind: 'swan', mode: 'swim', n: 2, area: [p[0] - hx, p[0] + hx, z - r, z + r], y: p[1], water: p[1], shy: 5,
                                                              look: function (i) { return { scale: i ? 1.5 : 1.75 }; } });
        fl.birds.forEach(function (b) { mix2(b.A, { body: '#24212c', wing: '#1a1822', tip: '#f0f0ee', belly: '#2a2732', head: '#24212c', breast: '#2a2732', beak: SCARLET }); });
        flocks.push(fl);
      }
      return { blocks: true, radius: hz + 30, update: function (dt, t, c) { flocks.forEach(function (f) { f.update(dt, t, c); }); },
               event: function (kind, msg) { flocks.forEach(function (f) { f.event(kind, msg); }); },
               draw: function (pen, t) {
                 flocks.forEach(function (f) { f.draw(pen, t); });
                 if (!pen.near) return;
                 for (var i = 0; i < 6; i++) { var u = (t * 0.3 + hash(i)) % 1, q = [p[0] + (hash(i + 9) - 0.5) * hx * 1.8, p[1] + 0.05, p[2] + (hash(i + 5) - 0.5) * hz * 1.9]; pen.part(Z0, 'box', q, [0.6 + u * 2.4, 0.02, 0.6 + u * 2.4], '#eaf8ff', { a: 0.35 * (1 - u) }); }
               } };
    });
    function mix2(a, b) { for (var k in b) a[k] = b[k]; return a; }

    /* A white peacock: it struts, and now and then it shows. */
    reg('chess_peacocks', function (spec, ctx) {
      var path = spec.path, len = W.pathLength(path), seed = spec.seed || 0, m = mid(path), cry = {};
      return {
        blocks: true, radius: spread(path, m) + 20, at: m,
        draw: function (pen, t) {
          var cyc = 26, tt = t + seed * 11, c = tt % cyc, walk = 15, n = Math.floor(tt / cyc);
          var d = (n * walk + Math.min(c, walk)) * 1.7, u = (d / len) % 2, back = u > 1;
          var q = W.along(path, back ? 2 - u : u), moving = c < walk;
          var show = moving ? 0 : smooth(Math.min((c - walk) / 1.2, (cyc - c) / 1.0));
          var f = frame([q[0], q[1], q[2]], q[3] + (back ? Math.PI : 0) + show * Math.sin(t * 0.8) * 0.5, 1.15);
          var st = moving ? Math.sin(d * 3.4) : 0, C = '#ffffff', S = '#e4ebf6';
          for (var s = -1; s <= 1; s += 2) { pen.part(child(f, [s * 0.32, 1.4, 0], s * st * 0.5, 0, 0), 'box', [0, -0.7, 0], [0.14, 1.4, 0.14], '#c8b8a0'); }
          pen.part(f, 'box', [0, 1.9, 0], [1.1, 1.1, 2.0], C); pen.part(f, 'box', [0, 2.2, 0.8], [0.9, 1.0, 0.8], S);
          var nk = child(f, [0, 2.6, 1.0], 0.14 - show * 0.2 + st * 0.08, Math.sin(t * 0.9 + seed) * 0.4 * (1 - show), 0);
          pen.part(nk, 'box', [0, 0.8, 0], [0.42, 1.7, 0.42], C); pen.part(nk, 'box', [0, 1.8, 0.14], [0.5, 0.5, 0.7], C); pen.part(nk, 'box', [0, 1.74, 0.6], [0.18, 0.16, 0.36], '#e8c890');
          for (var e = -1; e <= 1; e += 2) pen.part(nk, 'box', [e * 0.27, 1.88, 0.26], [0.04, 0.12, 0.12], '#1c1a22');
          for (var k = -1; k <= 1; k++) pen.part(child(nk, [0, 2.0, 0], -0.2, 0, k * 0.3), 'box', [0, 0.36, 0], [0.08, 0.6, 0.08], S);
          var root = [0, 2.2, -0.9];
          for (var i = -5; i <= 5; i++) {
            var fan = child(f, root, -1.62 + show * 1.42 + Math.sin(t * 13 + i) * 0.02 * show, 0, i * (0.035 + show * 0.225));
            pen.part(fan, 'box', [0, 2.3, 0], [0.42, 4.6, 0.08], i % 2 ? C : S);
            pen.part(fan, 'box', [0, 4.4, 0.05], [0.62, 0.62, 0.08], '#cfdcf4'); pen.part(fan, 'box', [0, 4.4, 0.1], [0.3, 0.3, 0.08], '#8fb2e4');
          }
          if (!moving) chime(ctx, cry, t, q, 46, 24, 'wd_chess_peacock', 0.35);
        }
      };
    });

    /* Living chess in the ballroom: four of White's people and four of
       Black's, one square to a bar, all in step; every eight bars the couples
       castle.  One waistcoat is scarlet.  Three play for them on the dais. */
    reg('chess_dance', function (spec, ctx) {
      var p = spec.p, heard = {}, bar = 1.6;
      var LINES = [[3.6, -3.6], [2.4, -2.4], [1.2, -1.2], [1.2, -1.2], [-1.2, 1.2], [-2.4, 2.4], [-3.6, 3.6], [-3.6, 3.6]];
      function at(n, k, white) { var m = ((n % 16) + 16) % 16, b = m > 7; var r = LINES[b ? m - 8 : m][white ? 0 : 1] * (b ? -1 : 1); return [(k - 1.5) * 4.8, r * 2]; }
      return {
        radius: 40,
        draw: function (pen, t) {
          if (viewerAt(ctx, p) > 110) return;
          var tt = t * (castling(ctx) === 1 ? 1.7 : 1), n = Math.floor(tt / bar), u = smooth((tt / bar - n) / 0.55);
          for (var k = 0; k < 4; k++) for (var c = 0; c < 2; c++) {
            var a = at(n, k, !c), b = at(n + 1, k, !c), pass = (b[1] - a[1]) * (a[1]) < 0 ? 1 : 0;
            var x = a[0] + (b[0] - a[0]) * u + pass * Math.sin(u * Math.PI) * (c ? 1.2 : -1.2), z = a[1] + (b[1] - a[1]) * u, still = a[1] === b[1];
            var other = at(n, k, !!c), face = Math.atan2(0, other[1] - a[1] || (c ? 1 : -1));
            if (pass && u > 0.5) face += Math.PI;
            var f = frame([p[0] + x, p[1] + Math.sin(u * Math.PI) * (still ? 0 : 0.22), p[2] + z], face, 1);
            var bow = still ? Math.sin(u * Math.PI) * 0.6 : 0;
            var o = mix(pose('walk', (n + u) * Math.PI, still ? 0 : 0.42), { t: t, seed: k + c * 4, lean: 0.04 + bow, nod: bow * 0.5, aimL: grip(1, 0.7, 1.9 + (pass ? 0.8 : 0)), aimR: grip(-1, -0.9, 1.0),
                                                                            wear: [WEAR.waistcoat(k === 2 && c ? SCARLET : (c ? '#2a2632' : '#fffaf0')), WEAR.bowtie(c ? '#fffaf0' : '#2a2632')] });
            if (k % 2) mix2(o, { hat: c ? HATS.cloche : HATS.tiara, hatColour: c ? '#2a2632' : '#f2f6ff', band: SILVER, wear: o.wear.concat([WEAR.tutu(c ? '#4a4458' : '#f6f2ff')]) });
            else mix2(o, { hat: HATS.pillbox, hatColour: c ? '#2a2632' : '#fffaf0', band: GILT });
            person(pen, f, o);
          }
          ['violin', 'cello', 'horn'].forEach(function (thing, i) {
            var mf = frame([p[0] - 15.4, p[1] + 0.94, p[2] - 5.6 + i * 3.6], Math.PI / 2, 1), pl = W.play(thing, t * (tt / t), i);
            var fr = person(pen, mf, mix(pl.o, { t: t, seed: i, wear: [WEAR.bowtie('#1c1a22')] }));
            if (fr && pl.draw) pl.draw(pen, fr);
          });
          chime(ctx, heard, t, p, 40, 6.4, 'wd_chess_waltz', 0.6);
        }
      };
    });

    /* The Automaton: porcelain, brass and a taste for sacrifices.  It plays
       both sides of its own board until somebody sits down (hold E). */
    reg('chess_automaton', function (spec, ctx) {
      var p = spec.p, st = { bow: 0, look: 0 }, S = 0.29, whirr = {};
      var MEN = [['king', 0], ['queen', 0], ['rook', 0], ['bishop', 0], ['pawn', 0], ['pawn', 0], ['king', 1], ['queen', 1], ['knight', 1], ['rook', 1], ['pawn', 1], ['pawn', 1]];
      function sq(i, n) { var h = Math.floor(hash(i * 5.3 + n * 1.7) * 64); return [(h % 8 - 3.5) * S, (Math.floor(h / 8) - 3.5) * S]; }
      return {
        radius: 24,
        event: function (kind, msg) { if (kind === 'tw' && msg && msg.what === 'machine') st.bow = 3.2; },
        update: function (dt) {
          st.bow = Math.max(0, st.bow - dt);
          var pl = nearest(ctx, p, 16), want = pl ? clamp(Math.atan2(pl.pos[0] - p[0], pl.pos[2] - p[2]), -1.2, 1.2) : 0;
          st.look += (want - st.look) * Math.min(1, dt * 1.6);
        },
        draw: function (pen, t) {
          if (viewerAt(ctx, p) > 90) return;
          var period = 5, n = Math.floor(t / period), u = (t % period) / period, who = n % MEN.length;
          var f = frame(p, 0, 1), by = spec.top, bz = spec.dz;
          var go = smooth((u - 0.2) / 0.16), lift = Math.sin(clamp((u - 0.2) / 0.3, 0, 1) * Math.PI);
          var A = [0, 0], B = [0, 0];
          MEN.forEach(function (m, i) {
            var last = Math.floor((n - i) / MEN.length) , a = sq(i, last - (who === i ? 1 : 0)), b = sq(i, last), k = who === i ? go : 1;
            if (who === i) { A = a; B = b; }
            little(pen, child(f, [a[0] + (b[0] - a[0]) * k, by + (who === i ? lift * 0.5 : 0), bz + a[1] + (b[1] - a[1]) * k], 0, 0, 0), m[0], { king: 0.8, queen: 0.74, rook: 0.52, bishop: 0.62, knight: 0.56, pawn: 0.44 }[m[0]],
                   m[1] ? '#2f2a3a' : '#fff6e2', m[1] ? SILVER : GILT);
          });
          var hx = A[0] + (B[0] - A[0]) * go, hz = A[1] + (B[1] - A[1]) * go, reach = smooth(u / 0.18) * (1 - smooth((u - 0.52) / 0.2));
          var nod = st.bow > 0 ? Math.sin((3.2 - st.bow) * 5) * 0.3 : 0, right = who % 2 === 0;
          var dress = function (sx, on) { return on ? { a: -1.15 + hz * 0.5, x: sx * hx * 0.5 } : { a: -0.62, x: 0.1 }; };
          var L = dress(1, !right && reach > 0.3), Rr = dress(-1, right && reach > 0.3);
          W.statue(pen, child(f, [0, 0.62, -1.0], 0, 0, 0), { skin: '#fffaf2', shirt: '#4a7ab8', sleeve: '#4a7ab8', pants: '#2f2a3a', hands: '#fffaf2', eyes: '#2a4a7a', mouth: '#c89a9a', tie: GILT,
                                          hat: function (pn, h) { pn.part(h, 'cyl', [0, 1.34, 0], [1.3, 0.34, 1.3], GILT, { m: 'metal' }); for (var c = 0; c < 6; c++) pn.part(h, 'box', [Math.cos(c * TAU / 6) * 0.55, 1.66, Math.sin(c * TAU / 6) * 0.55], [0.22, 0.4, 0.22], GILT, { m: 'metal' }); } },
                   { la: L.a * -1, ra: Rr.a * -1, lx: L.x, rx: Rr.x, lean: 0.12 + reach * 0.1, nod: 0.22 + nod, turn: st.look * (1 - reach) });
          pen.part(f, 'disc', [0, 2.2, 0.62], [0.9, 0.9, 0.2], GILT, { m: 'metal', rz: t * 1.2 });       // the key turning in its waistcoat
          chime(ctx, whirr, t, p, 22, period, 'wd_chess_ratchet', 0.4);
        }
      };
    });

    /* Scarlet pennons on the four rooks, streaming on the same wind. */
    reg('chess_flags', function (spec) {
      var pts = spec.pts;
      return {
        radius: 200, at: mid(pts),
        draw: function (pen, t) {
          pts.forEach(function (q, i) {
            pen.part(Z0, 'cyl', [q[0], q[1] + 7, q[2]], [0.5, 14, 0.5], SILVER, { m: 'metal' });
            pen.part(Z0, 'sph', [q[0], q[1] + 14.3, q[2]], [1.1, 1.1, 1.1], GILT, { m: 'metal' });
            var f = frame([q[0], q[1] + 11.6, q[2]], 2.6 + Math.sin(t * 0.3 + i) * 0.12, 1), n = 7;
            for (var k = 0; k < n; k++) {
              var a = Math.sin(t * 5 - k * 0.85 + i) * (0.12 + k * 0.05), h = 4.2 * (1 - k / n * 0.86);
              pen.part(f, 'box', [0.2, -a * 0.2 - k * 0.06, 0], [0.12, h, 1.52], k === 1 || k === 2 ? (q[0] < 0 ? '#fff6e2' : '#2f2a3a') : SCARLET);
              f = child(f, [0, 0, 0.74], 0, a * 0.5, 0); f = child(f, [0, 0, 0.74], 0, 0, 0);
            }
          });
        }
      };
    });

    /* Sun on ice: a glint here, a glint there. */
    reg('chess_glints', function (spec) {
      var pts = spec.pts;
      return {
        radius: 220, at: mid(pts),
        draw: function (pen, t) {
          pts.forEach(function (q, i) {
            if (pen.away(q) > 150) return;
            for (var k = 0; k < 5; k++) {
              var life = (t * 0.55 + hash(i * 7 + k)) % 1, n = Math.floor(t * 0.55 + hash(i * 7 + k));
              var s = Math.max(0, Math.sin(life * Math.PI * 4)) * (life < 0.25 ? 1 : 0) * 1.1;
              if (s < 0.05) continue;
              var x = q[0] + (hash(n * 3.1 + k + i) - 0.5) * 22, z = q[2] + (hash(n * 5.7 + k * 2 + i) - 0.5) * 22;
              if (q[1] > 5) { x = q[0] + (hash(n + k) - 0.5) * 4; z = q[2] + (hash(n + k * 3) - 0.5) * 4; }
              pen.part(Z0, 'box', [x, q[1] + 0.3, z], [s * 1.5, 0.09, 0.09], '#ffffff', { m: 'neon' }); pen.part(Z0, 'box', [x, q[1] + 0.3, z], [0.09, s * 1.5, 0.09], '#ffffff', { m: 'neon' });
              pen.part(Z0, 'box', [x, q[1] + 0.3, z], [0.09, 0.09, s * 1.5], '#ffffff', { m: 'neon' });
            }
          });
        }
      };
    });

    /* A fire in a grate, ``w`` wide. */
    reg('chess_fire', function (spec, ctx) {
      var w = spec.w || 3, st = {};
      return {
        radius: 20,
        draw: function (pen, t) {
          if (viewerAt(ctx, spec.p) > 90) return;
          var f = frame(spec.p, spec.yaw || 0, 1);
          for (var k = 0; k < 7; k++) {
            var h = (0.9 + 0.7 * Math.abs(Math.sin(t * (5 + k) + k * 2.1))) * (1.3 - Math.abs(k - 3) * 0.2);
            pen.part(f, 'cone', [(k - 3) / 7 * w, h / 2, (k % 2) * 0.2], [w * 0.24, h, 0.5], ['#ff7a2a', '#ffb03a', '#ffe07a'][k % 3], { m: 'neon' });
          }
          pen.part(f, 'sph', [0, 0.8, 0.6], [w * 1.7, 3.2, 3.2], '#ff9a3a', { m: 'neon', a: 0.13 + 0.03 * Math.sin(t * 11) });
          for (var e = 0; e < 4; e++) { var u = (t * 0.7 + e / 4) % 1; pen.part(f, 'box', [Math.sin(e * 9 + t) * w * 0.3, 1 + u * 3, 0.3], [0.1, 0.1, 0.1], '#ffd07a', { m: 'neon', a: 1 - u }); }
          chime(ctx, st, t, spec.p, 16, 3.4, 'wd_chess_crackle', 0.4);
        }
      };
    });

    /* The stables: the count's four knights, and two that pull the coach. */
    reg('chess_horses', function (spec, ctx) {
      var F = global.Fauna, pts = spec.pts, ways = spec.ways, herd = [], st = {};
      if (!F) return null;
      pts.forEach(function (q, i) {
        var white = i % 2 === 0;
        herd.push({ A: F.quad('horse', 3 + i, { coat: white ? '#f4f0e8' : '#332c30', scale: 1.05 }), S: F.state(q, ways[i], i), q: q });
        herd[i].A.dec = white && i % 4 === 0 ? 'fa_dapple' : null; herd[i].A.mane = white ? '#d8d4d0' : '#1c181c'; herd[i].A.points = false;
        herd[i].A.muzzle = white ? '#c8b8b0' : '#5a4c4c';
      });
      return {
        blocks: true, radius: 60, at: mid(pts),
        update: function (dt, t) {
          herd.forEach(function (h, i) {
            var step = Math.sin(t * 0.13 + i * 1.9), q = [h.q[0] + step * 0.5, h.q[1], h.q[2] + Math.cos(t * 0.11 + i) * 0.4], pl = nearest(ctx, h.q, 15);
            F.drive(h.A, h.S, q, dt, t, { face: ways[i] + Math.sin(t * 0.21 + i * 2) * 0.18, look: pl ? pl.pos : null, graze: false });
          });
        },
        draw: function (pen, t) {
          if (viewerAt(ctx, mid(pts)) > 130) return;
          herd.forEach(function (h, i) {
            F.draw(pen, h.A, h.S, t, F.lod(pen, h.q));
            var u = (t * 0.4 + i * 0.37) % 1, n = [h.q[0] + Math.sin(ways[i]) * (4.4 + u * 1.6), 6.2 - u * 0.4, h.q[2] + Math.cos(ways[i]) * (4.4 + u * 1.6)];
            pen.part(Z0, 'box', n, [0.4 + u, 0.4 + u, 0.4 + u], '#ffffff', { a: 0.34 * (1 - u) });
          });
          chime(ctx, st, t, mid(pts), 34, 11, 'fa_snort', 0.5);
        }
      };
    });

    /* Ravens keep the black side's roofs, white doves the white side's. */
    reg('chess_ravens', function (spec, ctx) {
      return global.Fauna ? mix2(global.Fauna.Flock(spec, ctx, { kind: 'crow', perches: spec.pts, centre: mid(spec.pts), n: spec.n, r: 26, alt: 16, shy: 12, restless: 0.12, look: function () { return { scale: 1.35 }; } }), { blocks: true, radius: 160 }) : null;
    });
    reg('chess_doves', function (spec, ctx) {
      if (!global.Fauna) return null;
      var fl = global.Fauna.Flock(spec, ctx, { kind: 'pigeon', perches: spec.pts, centre: mid(spec.pts), n: spec.n, r: 24, alt: 12, shy: 10, restless: 0.16, look: function () { return { scale: 1.25 }; } });
      fl.birds.forEach(function (b) { mix2(b.A, { body: '#ffffff', wing: '#f2f6ff', tip: '#dfe8f8', belly: '#ffffff', head: '#ffffff', neck: '#eaf0fa', breast: '#ffffff' }); });
      return mix2(fl, { blocks: true, radius: 160 });
    });

    /* The library's ladder rolls along its rail with the librarian on it. */
    reg('chess_ladder', function (spec, ctx) {
      var p = spec.p, st = {};
      return {
        radius: 24,
        draw: function (pen, t) {
          if (viewerAt(ctx, p) > 90) return;
          var c = (t % 28) / 28, roll = c < 0.36 ? smooth(c / 0.36) : (c < 0.5 ? 1 : (c < 0.86 ? 1 - smooth((c - 0.5) / 0.36) : 0));
          var x = p[0] + (roll * 2 - 1) * spec.run, rolling = (c < 0.36 || (c >= 0.5 && c < 0.86));
          var foot = [x, p[1], p[2] + 2.0], top = [x, p[1] + spec.h, p[2] + 0.2];
          for (var s = -1; s <= 1; s += 2) pen.rod([foot[0] + s * 0.8, foot[1] + 0.3, foot[2]], [top[0] + s * 0.8, top[1] + 0.8, top[2]], 0.22, '#8a5a34', null, 'box');
          for (var r = 1; r < 9; r++) { var k = r / 9; pen.part(Z0, 'box', [x, foot[1] + 0.3 + (spec.h + 0.5) * k, foot[2] - 1.8 * k], [1.6, 0.16, 0.2], '#a87444'); }
          for (s = -1; s <= 1; s += 2) pen.part(Z0, 'cyl', [x + s * 0.8, p[1] + 0.3, foot[2]], [0.6, 0.24, 0.6], GILT, { m: 'metal', rz: Math.PI / 2, rx: x * 1.4 });
          pen.part(Z0, 'box', [p[0], top[1] + 0.7, top[2] - 0.1], [spec.run * 2 + 3, 0.16, 0.16], GILT, { m: 'metal' });
          var up = 0.36, y = p[1] + 0.3 + (spec.h + 0.5) * up, lean = Math.sin(t * 0.7) * 0.2;
          person(pen, frame([x, y, foot[2] - 1.8 * up + 0.75], Math.PI, 1), mix(W.ROLES.storekeeper, { t: t, seed: 3, hatColour: '#4a3a7a', aimR: grip(-1, -0.6, 2.5), aimL: rolling ? grip(1, 0.6, 2.4) : grip(1, 0.9, 2.9 + lean),
                                                                          holdL: rolling ? null : PROPS.book, nod: rolling ? 0.1 : -0.2, lean: 0.12, ll: 0.3, rl: -0.05, lk: 0.5 }));
          if (rolling) chime(ctx, st, t, [x, p[1], p[2]], 24, 2.6, 'wd_chess_roll', 0.4);
        }
      };
    });

    /* The organ and its organist; the pipes breathe. */
    reg('chess_organ', function (spec, ctx) {
      var p = spec.p, st = {};
      return {
        radius: 24,
        draw: function (pen, t) {
          if (viewerAt(ctx, p) > 80) return;
          var f = frame(p, spec.yaw, 1);
          pen.part(f, 'box', [0, 1.2, -1.2], [3.0, 0.24, 1.2], '#8a6438'); pen.part(f, 'box', [0, 0.6, -1.2], [2.4, 1.1, 0.8], '#6a4a28');
          person(pen, child(f, [0, 0, -1.2], 0, 0, 0), { t: t, seed: 9, sit: 'chair', seat: 1.35, lean: 0.12 + Math.sin(t * 0.9) * 0.06, nod: 0.2 + Math.sin(t * 1.8) * 0.12, hat: HATS.kufi, hatColour: '#fffaf0', kit: [{ k: 'neckerchief', c: '#fffaf0' }],
                                        aimL: grip(1, 0.7 + Math.sin(t * 1.3) * 0.5, 0.86 + Math.max(0, Math.sin(t * 5)) * 0.14, 0.12), aimR: grip(-1, -0.7 + Math.sin(t * 1.7) * 0.5, 0.86 + Math.max(0, Math.cos(t * 6)) * 0.14, 0.12) });
          for (var k = 0; k < 9; k++) {
            var on = Math.sin(t * 2.2 + k * 2.4) > 0.55 ? 1 : 0, u = (t * 1.4 + k * 0.3) % 1;
            if (on) pen.part(Z0, 'sph', [p[0] - 3.2, p[1] + 7.0 + 4.6 * (1 - Math.abs(k - 4) / 4) + u * 1.6, p[2] - 2.2 + k * 0.54], [0.3 + u * 0.7, 0.3 + u * 0.7, 0.3 + u * 0.7], '#ffffff', { a: 0.4 * (1 - u) });
          }
          chime(ctx, st, t, p, 44, 7.2, 'wd_chess_organ', 0.55);
        }
      };
    });

    /* The chapel's light: from the rose, and only ever on the diagonals. */
    reg('chess_shafts', function (spec) {
      var p = spec.p, q = spec.q, COLS = ['#ffd45a', '#4aa0ff', '#5ad89a', '#b07aff'];
      return {
        radius: 40,
        draw: function (pen, t) {
          if (pen.away(p) > 90) return;
          var S = 2.05;
          for (var i = -4; i <= 4; i++) for (var d = -1; d <= 1; d += 2) {
            if (i === 0 && d > 0) continue;
            var glow = 0.34 + 0.2 * Math.sin(t * 0.8 - Math.abs(i) * 0.7);
            pen.part(Z0, 'box', [p[0] + i * S, p[1] + 0.12, p[2] + i * d * S], [S * 0.94, 0.03, S * 0.94], COLS[(i + 8 + (d > 0 ? 1 : 0)) % 4], { m: 'neon', a: glow });
          }
          for (var k = 0; k < 4; k++) {
            var e = [p[0] + (k - 1.5) * 3.2 + 1.5, p[1] + 0.2, p[2] + (k % 2 ? 1 : -1) * (Math.abs(k - 1.5) * 3.4)], a = [q[0], q[1] + (k % 2 ? 1.6 : -1.2), q[2] + (k - 1.5) * 1.8];
            pen.rod(a, e, 1.7, COLS[k], { m: 'neon', a: 0.07 + 0.025 * Math.sin(t * 0.7 + k) }, 'box');
          }
          for (var m = 0; m < 14; m++) {
            var u = (t * 0.05 + hash(m)) % 1;
            pen.part(Z0, 'box', [q[0] + (p[0] + 3 - q[0]) * u + Math.sin(t * 0.4 + m) * 0.8, q[1] + (p[1] - q[1]) * u + Math.sin(t * 0.7 + m * 2), q[2] + (hash(m + 3) - 0.5) * 9 * u], [0.1, 0.1, 0.1], '#fff6d8', { m: 'neon', a: 0.8 * Math.sin(u * Math.PI) });
          }
        }
      };
    });

    /* The chapel's cat.  It is called the Bishop: it goes diagonally, and
       only diagonally, and it stays on its own colour. */
    reg('chess_cat', function (spec, ctx) {
      var path = spec.path, n = path.length, st = {};
      return {
        blocks: true, radius: 24, at: mid(path),
        draw: function (pen, t) {
          if (viewerAt(ctx, mid(path)) > 90) return;
          var leg = 4.2, k = Math.floor(t / leg), u = (t % leg) / leg, m = k % (2 * n - 2), i = m < n - 1 ? m : 2 * n - 2 - m, j = m < n - 1 ? m + 1 : 2 * n - 3 - m;
          var a = path[i], b = path[j], go = smooth(u / 0.55), q = [a[0] + (b[0] - a[0]) * go, a[1], a[2] + (b[2] - a[2]) * go], moving = u < 0.55;
          var f = frame(q, Math.atan2(b[0] - a[0], b[2] - a[2]), 1), w = moving ? Math.sin(t * 11) : 0, B = '#1f1c26', V = '#fffaf0', sit = moving ? 0 : smooth((u - 0.6) / 0.1);
          var bd = child(f, [0, 0.95, 0], -sit * 0.55, 0, 0);
          pen.part(bd, 'box', [0, 0, 0], [0.74, 0.66, 1.7], B); pen.part(bd, 'box', [0, -0.12, 0.62], [0.6, 0.5, 0.5], V);
          var h = child(bd, [0, 0.46, 0.95], sit * 0.5, sit * Math.sin(t * 1.1) * 0.7, 0);
          pen.part(h, 'box', [0, 0.1, 0.1], [0.66, 0.56, 0.56], B); pen.part(h, 'box', [0, -0.02, 0.4], [0.34, 0.24, 0.1], V);
          for (var s = -1; s <= 1; s += 2) {
            pen.part(h, 'wedge', [s * 0.2, 0.5, 0.06], [0.2, 0.28, 0.16], B); pen.part(h, 'box', [s * 0.16, 0.16, 0.39], [0.1, 0.08, 0.04], '#8af04a', { m: 'neon' });
            pen.part(child(f, [s * 0.24, 0.7, 0.6], w * s * 0.5, 0, 0), 'box', [0, -0.35, 0], [0.18, 0.7, 0.18], V);
            pen.part(child(f, [s * 0.24, 0.7, -0.6], -w * s * 0.5 - sit * 1.1, 0, 0), 'box', [0, -0.35, 0], [0.18, 0.7, 0.18], B);
          }
          pen.part(child(bd, [0, 0.1, -0.8], 0.9 + Math.sin(t * 2) * 0.3, Math.sin(t * 1.6) * 0.5, 0), 'box', [0, 0, -0.6], [0.15, 0.15, 1.3], B);
          pen.part(bd, 'box', [0, 0.28, 0.86], [0.6, 0.12, 0.2], '#8a5ad0');                      // its collar: a bishop's purple
          chime(ctx, st, t, q, 12, 13, 'wd_chess_mew', 0.35);
        }
      };
    });

    /* Skaters on the moat, all the way round and back: a white scarf, a black
       scarf, and one who has only just learned. */
    reg('chess_skaters', function (spec, ctx) {
      var path = spec.path, len = W.pathLength(path), m = mid(path), st = {};
      var WHO = [{ d: 0, off: -1.7, c: '#fffaf0', hat: 'bobble', hc: '#8ab4e0' }, { d: 0.6, off: 1.7, c: '#2a2632', hat: HATS.cloche, hc: '#4a4458' }, { d: len * 0.55, off: 0, c: '#3a8a5a', hat: 'bobble', hc: '#e0b84e', wild: 1 }];
      return {
        radius: 200, at: m,
        draw: function (pen, t) {
          WHO.forEach(function (w, i) {
            var s = ((t * (w.wild ? 6.4 : 9.6) + w.d) % (2 * len)), back = s > len, d = back ? 2 * len - s : s;
            var a = W.along(path, clamp(d - 3, 0, len) / len), b = W.along(path, clamp(d + 3, 0, len) / len), q = W.along(path, d / len);
            if (pen.away(q) > 260) return;
            var yaw = Math.atan2(b[0] - a[0], b[2] - a[2]) + (back ? Math.PI : 0), sw = Math.sin(t * 3.1 + i * 0.2), side = w.off * (back ? -1 : 1);
            var f = frame([q[0] + Math.cos(yaw) * (side + sw * 0.5), q[1], q[2] - Math.sin(yaw) * (side + sw * 0.5)], yaw + sw * 0.14, 1);
            var o = { t: t, seed: i, hat: w.hat, hatColour: w.hc, wear: [WEAR.windscarf(w.c)], lean: 0.26, sway: sw * 0.12, ll: sw * 0.5, rl: -sw * 0.5, lk: Math.max(0, -sw) * 0.7, rk: Math.max(0, sw) * 0.7, la: 0.5, ra: 0.5, nod: -0.12 };
            if (w.wild) mix2(o, { lean: Math.sin(t * 2.3) * 0.3, aimL: [2.2, 2.2 + Math.sin(t * 7), 0.6], aimR: [-2.2, 2.2 + Math.cos(t * 6), 0.6], la: undefined, ra: undefined });
            var fr = person(pen, f, o);
            if (fr && pen.near) for (var k = -1; k <= 1; k += 2) pen.part(child(f, [k * 0.45, 0, k * sw * 0.9], 0, 0, 0), 'box', [0, 0.1, 0.1], [0.1, 0.2, 1.5], SILVER, { m: 'metal' });
            chime(ctx, st, t, q, 24, 1.05, 'wd_chess_skate', 0.35);
          });
        }
      };
    });

    /* The eight pawns on the north roof are chimneys. */
    reg('chess_smoke', function (spec) {
      var pts = spec.pts;
      return { radius: 90, at: mid(pts), draw: function (pen, t) { pts.forEach(function (q, i) { W.puff(pen, q, t, { n: pen.near ? 5 : 3, rise: 15, spread: 1.8, size: 1.7, colour: '#f4f6fb', a: 0.42, wind: [-0.7, -0.3], rate: 0.2, seed: i * 0.7 }); }); } };
    });

    /* A weathervane that is a knight, and moves like one: two and one. */
    reg('chess_vane', function (spec) {
      var p = spec.p;
      return {
        radius: 40,
        draw: function (pen, t) {
          var c = t / 3.2, n = Math.floor(c), u = smooth((c - n) / 0.3), seq = [2, 1, -2, 1, 2, -1, -2, -1], a = 0;
          for (var k = 0; k < n % 8; k++) a += seq[k];
          a = (a + seq[n % 8] * u) * Math.PI / 4 + 0.6;
          pen.part(Z0, 'cyl', [p[0], p[1] + 6, p[2]], [0.4, 12, 0.4], '#3a3a48', { m: 'metal' });
          for (var s = 0; s < 4; s++) pen.part(frame([p[0], p[1] + 9.4, p[2]], s * Math.PI / 2, 1), 'box', [0, 0, 1.4], [0.16, 0.16, 2.8], GILT, { m: 'metal' });
          var f = child(frame([p[0], p[1] + 12.4, p[2]], a, 1), [0, 0, 0], 0, 0, 0), G = GILT, M = { m: 'metal' };
          pen.part(f, 'box', [0, 0, 0], [0.3, 0.4, 5.4], G, M); pen.part(f, 'box', [0, 1.0, 0.1], [0.34, 1.8, 1.3], G, M); pen.part(f, 'box', [0, 2.3, 0.4], [0.36, 1.2, 1.5], G, M);
          pen.part(f, 'box', [0, 2.1, 1.4], [0.34, 0.8, 1.0], G, M); pen.part(f, 'box', [0, 3.1, 0.0], [0.3, 0.6, 0.4], G, M); pen.part(f, 'wedge', [0, 0, 2.9], [0.3, 1.0, 0.8], SCARLET);
          pen.part(f, 'box', [0, 0, -2.8], [0.2, 1.4, 1.0], G, M);
        }
      };
    });

    /* The Blois train, far off over the viaduct, right on time every time. */
    reg('chess_train', function (spec, ctx) {
      var p = spec.p, st = {};
      return {
        radius: 700,
        draw: function (pen, t) {
          var every = 74, u = (t % every) / 40;
          if (u > 1) return;
          var dir = Math.floor(t / every) % 2 ? -1 : 1, x = p[0] + dir * (u * 2 - 1) * 430, y = 62.0;
          for (var k = 0; k < 7; k++) {
            var cx = x - dir * k * 11.4;
            if (k === 0) {
              pen.part(Z0, 'box', [cx, y + 3.4, p[2]], [10, 3.6, 3.6], '#2f5a4a'); pen.part(Z0, 'box', [cx - dir * 3.4, y + 5.8, p[2]], [3.2, 4.4, 4.4], '#264a3e'); pen.part(Z0, 'cyl', [cx + dir * 3.4, y + 6.6, p[2]], [1.3, 3.4, 1.3], '#1c1a22');
              W.puff(pen, [cx + dir * 3.4, y + 8.6, p[2]], t, { n: 9, rise: 16, spread: 3, size: 4.6, colour: '#ffffff', a: 0.7, wind: [-dir * 3.2, 0], rate: 0.5 });
            } else { pen.part(Z0, 'box', [cx, y + 3.6, p[2]], [10.4, 4.4, 4.2], k % 2 ? '#fff0d0' : '#4a4358'); pen.part(Z0, 'box', [cx, y + 4.2, p[2]], [9.2, 1.3, 4.3], '#ffdf8a', { m: 'neon' }); pen.part(Z0, 'box', [cx, y + 6.1, p[2]], [10.8, 0.7, 4.6], '#f4f8ff'); }
            pen.part(Z0, 'box', [cx, y + 0.9, p[2]], [9, 1.4, 3.0], '#2a2632');
          }
          if (ctx.sound2d && u < 0.05 && !(t - (st.rang || -99) < 30)) { st.rang = t; ctx.sound2d('wd_chess_whistle', 0.18); }
        }
      };
    });

    /* A race of balloons, chequered, going round on the wind. */
    reg('chess_balloon', function (spec) {
      var p = spec.p, seed = spec.seed || 0, R = spec.r, a0 = seed * 1.3;
      return {
        radius: R + 60,
        draw: function (pen, t) {
          var a = t * 0.012 + a0, q = [p[0] + Math.cos(a) * R, p[1] + Math.sin(t * 0.17 + seed) * 5, p[2] + Math.sin(a) * R];
          var f = child(frame(q, -a, 1), [0, 0, 0], Math.sin(t * 0.5) * 0.03, 0, Math.cos(t * 0.4) * 0.03);
          pen.part(f, 'sph', [0, 16, 0], [23, 25, 23], seed ? '#4a4358' : '#fff3da', { dec: 'chess_board', dw: 1 });
          pen.part(f, 'cone', [0, 4.6, 0], [13, 8, 13], seed ? '#fff3da' : '#4a4358', { rx: Math.PI });
          pen.part(f, 'cyl', [0, 17.4, 0], [23.4, 1.6, 23.4], SCARLET);
          for (var k = 0; k < 4; k++) { var c = k * TAU / 4 + 0.785; pen.rod(point(f, [Math.cos(c) * 3.4, 2.4, Math.sin(c) * 3.4]), point(f, [Math.cos(c) * 1.8, -4.4, Math.sin(c) * 1.8]), 0.16, '#6a5a48'); }
          pen.part(f, 'box', [0, -5.8, 0], [4.2, 3.0, 4.2], '#b8864a', { dec: 'wicker', dw: 1 }); pen.part(f, 'box', [0, -4.2, 0], [4.6, 0.5, 4.6], '#8a5a34');
          var burn = Math.sin(t * 0.7 + seed) > 0.4 ? 1 : 0.25;
          pen.part(f, 'cone', [0, 0.4 * burn, 0], [1.3, 4.0 * burn, 1.3], '#ffb03a', { m: 'neon' });
          if (pen.away(q) < 240) person(pen, child(f, [0, -6.6, 0], 0, Math.sin(t * 0.2) * 1.2, 0), mix(pose('wave', t, -1), { t: t, seed: seed, hat: HATS.aviator, wear: [WEAR.windscarf('#fffaf0')] }));
        }
      };
    });

    /* The orangery's scarlet macaw, who knows one word of French. */
    reg('chess_parrot', function (spec, ctx) {
      var p = spec.p, st = {};
      return {
        blocks: true, radius: 14,
        draw: function (pen, t) {
          if (viewerAt(ctx, p) > 80) return;
          var side = Math.sin(t * 0.5) * 0.8, hop = Math.max(0, Math.sin(t * 5)) * (Math.abs(Math.cos(t * 0.5)) > 0.6 ? 0.1 : 0), pl = nearest(ctx, p, 18);
          var f = frame([p[0] + side, p[1] + hop, p[2]], pl ? Math.atan2(pl.pos[0] - p[0], pl.pos[2] - p[2]) : 0.4, 1.25), flap = Math.sin(t * 0.37) > 0.86 ? Math.abs(Math.sin(t * 16)) : 0;
          var b = child(f, [0, 0.9, 0], -0.3, 0, 0);
          pen.part(b, 'box', [0, 0, 0], [0.7, 1.3, 0.7], SCARLET); pen.part(b, 'box', [0, -0.3, -0.7], [0.36, 0.2, 1.9], '#2a6ad0', { rx: 0.7 });
          for (var s = -1; s <= 1; s += 2) { var w = child(b, [s * 0.38, 0.4, 0], 0, 0, s * flap * 1.4); pen.part(w, 'box', [s * 0.06, -0.5, 0], [0.14, 1.2, 0.6], '#2a6ad0'); pen.part(w, 'box', [s * 0.08, -0.16, 0], [0.16, 0.4, 0.62], '#f2c83a'); }
          var h = child(b, [0, 0.8, 0.1], 0.3 + Math.sin(t * 1.3) * 0.2, Math.sin(t * 0.8) * 0.6, Math.sin(t * 0.6) * 0.3);
          pen.part(h, 'box', [0, 0.2, 0], [0.62, 0.62, 0.62], SCARLET); pen.part(h, 'box', [0, 0.16, 0.36], [0.44, 0.36, 0.14], '#fffaf0'); pen.part(h, 'box', [0, 0.06, 0.52], [0.26, 0.4, 0.3], '#2a2632');
          for (s = -1; s <= 1; s += 2) pen.part(h, 'box', [s * 0.33, 0.28, 0.16], [0.04, 0.12, 0.12], '#1c1a22');
          chime(ctx, st, t, p, 26, 9.5, 'wd_chess_parrot', 0.45);
        }
      };
    });

    /* The orangery's basin: the one bit of water that is not ice. */
    reg('chess_basin', function (spec, ctx) {
      var p = spec.p, st = {};
      return {
        radius: 14,
        draw: function (pen, t) {
          if (viewerAt(ctx, p) > 80) return;
          for (var j = 0; j < 8; j++) for (var k = 0; k < 4; k++) {
            var u = (t * 0.9 + k / 4 + j * 0.13) % 1, a = j * TAU / 8;
            pen.part(Z0, 'box', [p[0] + Math.cos(a) * (0.9 + u * 0.8), p[1] + 3.5 - u * u * 2.3, p[2] + Math.sin(a) * (0.9 + u * 0.8)], [0.18, 0.34, 0.18], '#dff6ff', { a: 0.75, m: 'glass' });
          }
          for (k = 0; k < 3; k++) { var v = (t * 0.6 + k / 3) % 1; pen.part(Z0, 'cyl', [p[0], p[1] + 1.13, p[2]], [1.6 + v * 3.6, 0.02, 1.6 + v * 1.6], '#ffffff', { a: 0.4 * (1 - v) }); }
          chime(ctx, st, t, p, 24, 3.0, 'wd_chess_water', 0.3);
        }
      };
    });

    /* The kitchen's dumb waiter: something under a cover goes up. */
    reg('chess_waiter', function (spec, ctx) {
      var p = spec.p, st = {};
      return {
        radius: 14,
        draw: function (pen, t) {
          if (viewerAt(ctx, p) > 80) return;
          var c = (t % 16) / 16, k = c < 0.35 ? smooth(c / 0.35) : (c < 0.55 ? 1 : (c < 0.9 ? 1 - smooth((c - 0.55) / 0.35) : 0)), y = p[1] + k * (spec.top - p[1] - 0.4), full = c < 0.45;
          for (var s = -1; s <= 1; s += 2) pen.rod([p[0] + s * 1.0, p[1], p[2] + 0.4], [p[0] + s * 1.0, spec.top, p[2] + 0.4], 0.1, '#c8b890');
          pen.part(Z0, 'box', [p[0], y + 0.1, p[2]], [2.4, 0.2, 1.8], '#a87444');
          if (y < spec.top - 1.8) { pen.part(Z0, 'cyl', [p[0], y + 0.26, p[2]], [1.6, 0.1, 1.6], SILVER, { m: 'metal' }); if (full) { pen.part(Z0, 'hemi', [p[0], y + 0.66, p[2]], [1.3, 0.7, 1.3], '#eef2fa', { m: 'metal' }); pen.part(Z0, 'sph', [p[0], y + 1.1, p[2]], [0.2, 0.2, 0.2], GILT, { m: 'metal' }); } }
          if (Math.abs(c - 0.36) < 0.02) chime(ctx, st, t, p, 26, 6, 'wd_clink', 0.5);
        }
      };
    });

    /* The bell-board in the pawns' hall: a square rings when there is a guest
       standing on it, and every one of them when somebody is castled. */
    reg('chess_bells', function (spec, ctx) {
      var p = spec.p, st = { shake: 0 }, r = {};
      return {
        radius: 14,
        event: function (kind, msg) { if (kind === 'tw' && msg && msg.what === 'castled') st.shake = 1.6; },
        update: function (dt) { st.shake = Math.max(0, st.shake - dt); },
        draw: function (pen, t) {
          if (viewerAt(ctx, p) > 60) return;
          var f = frame(p, spec.yaw, 1), idle = Math.floor(t / 7) % 8;
          for (var k = 0; k < 8; k++) {
            var ring = st.shake > 0 ? 1 : (idle === k && t % 7 < 1.2 ? 1 : 0), a = ring * Math.sin(t * 26 + k) * 0.5;
            var b = child(f, [(k - 3.5) * 0.62, 2.9, 0.34], 0, 0, a);
            pen.part(b, 'bell', [0, -0.34, 0], [0.46, 0.5, 0.46], GILT, { m: 'metal' }); pen.part(b, 'sph', [0, -0.62, 0], [0.12, 0.12, 0.12], '#6a4a28');
          }
          if (st.shake > 0) chime(ctx, r, t, p, 40, 1.2, 'wd_chess_bells', 0.5);
        }
      };
    });

    /* Snow lets go of a roof, now here, now there. */
    reg('chess_falls', function (spec, ctx) {
      var pts = spec.pts, st = {};
      return {
        radius: 220, at: mid(pts),
        draw: function (pen, t) {
          pts.forEach(function (q, i) {
            var every = 19 + i * 2.7, c = (t + i * 6.1) % every;
            if (c > 2.4 || pen.away(q) > 170) return;
            var out = q[0] < -55 ? 1 : (q[0] > 55 ? -1 : 0), oz = out ? 0 : 1, fall = Math.min(c * c * 16, q[1] - 1.6), hit = fall >= q[1] - 1.7;
            for (var k = 0; k < 9; k++) {
              var x = q[0] + out * (8.6 + hash(k) * 1.4) + (out ? 0 : (hash(k + 4) - 0.5) * 7), z = q[2] + oz * (1 + hash(k) * 1.4) + (out ? (hash(k + 4) - 0.5) * 7 : 0);
              if (!hit) pen.part(Z0, 'box', [x, q[1] - fall - hash(k + 8) * 1.6, z], [1 + hash(k), 0.6 + hash(k + 1) * 0.6, 1 + hash(k + 2)], '#ffffff', { ry: k + t });
              else { var s = (c - Math.sqrt((q[1] - 1.7) / 16)); pen.part(Z0, 'sph', [x + (hash(k) - 0.5) * s * 6, 2.2 + s * 2, z + (hash(k + 6) - 0.5) * s * 6], [1.4 + s * 3, 1.2 + s * 2, 1.4 + s * 3], '#ffffff', { a: Math.max(0, 0.5 - s * 0.4) }); }
            }
            if (hit) chime(ctx, st, t, q, 60, 3, 'wd_chess_snow', 0.4);
          });
        }
      };
    });

    /* The music room's metronome.  It is a chess clock at heart: it never stops. */
    reg('chess_metronome', function (spec, ctx) {
      var p = spec.p, st = {};
      return {
        radius: 8,
        draw: function (pen, t) {
          if (viewerAt(ctx, p) > 50) return;
          var f = frame(p, spec.yaw, 1), a = Math.sin(t * Math.PI * (castling(ctx) === 1 ? 2 : 1)) * 0.5;
          pen.part(f, 'wedge', [0, 0.5, 0.12], [0.8, 1.0, 0.3], '#6a3a20'); pen.part(f, 'box', [0, 0.5, 0], [0.8, 1.0, 0.3], '#7a4a28');
          var n = child(f, [0, 0.2, 0.3], 0, 0, a); pen.part(n, 'box', [0, 0.55, 0], [0.07, 1.1, 0.05], GILT, { m: 'metal' }); pen.part(n, 'box', [0, 0.75, 0], [0.24, 0.2, 0.1], GILT, { m: 'metal' });
          chime(ctx, st, t, p, 14, 1.0, 'wd_chess_tick', 0.4);
        }
      };
    });

    /* The suits of armour in the tilting hall.  They turn their heads. */
    reg('chess_visors', function (spec, ctx) {
      var pts = spec.pts, ways = spec.ways, look = ways.map(function () { return 0; }), st = {};
      return {
        radius: 24, at: mid(pts),
        update: function (dt) {
          pts.forEach(function (q, i) {
            var pl = nearest(ctx, q, 15), want = 0;
            if (pl) { want = W.wrap(Math.atan2(pl.pos[0] - q[0], pl.pos[2] - q[2]) - ways[i]); want = clamp(want, -1.5, 1.5); }
            if (Math.abs(want - look[i]) > 0.7 && ctx.sound && !(st.t > 0)) { st.t = 5; ctx.sound('wd_creak', q, 0.35); }
            look[i] += (want - look[i]) * Math.min(1, dt * 0.9);
          });
          st.t = Math.max(0, (st.t || 0) - dt);
        },
        draw: function (pen, t) {
          if (viewerAt(ctx, mid(pts)) > 70) return;
          pts.forEach(function (q, i) {
            var h = child(frame([q[0], q[1] + 4.96, q[2]], ways[i], 1), [0, 0, 0], 0, look[i], 0);
            pen.part(h, 'box', [0, 0.5, 0], [1.24, 1.3, 1.24], '#c4ccd8', { m: 'metal' }); pen.part(h, 'box', [0, 0.62, 0.64], [0.96, 0.14, 0.06], JET);
            pen.part(child(h, [0, 0.52, 0.5], -Math.max(0, Math.sin(t * 0.5 + i * 2)) * 0.5, 0, 0), 'box', [0, -0.24, 0.16], [1.1, 0.56, 0.2], '#dfe5ee', { m: 'metal' });
            pen.part(h, 'box', [0, 1.3, -0.2], [0.24, 0.6, 0.8], '#fffaf0');
            for (var s = -1; s <= 1; s += 2) pen.part(h, 'box', [s * 0.22, 0.62, 0.68], [0.12, 0.07, 0.03], '#8fd8ff', { m: 'neon' });
          });
        }
      };
    });

    /* The carver at the lathe: a pawn comes out of a stick of boxwood. */
    reg('chess_carver', function (spec, ctx) {
      var st = {};
      return {
        radius: 14,
        draw: function (pen, t) {
          if (viewerAt(ctx, spec.p) > 70) return;
          var f = frame(spec.p, spec.yaw, 1), c = (t % 14) / 14, spin = t * 30, work = child(f, [0, 3.9, 2.3], 0, 0, 0);
          for (var s = -1; s <= 1; s += 2) pen.part(work, 'box', [s * 1.7, -0.2, 0], [0.5, 1.0, 0.8], '#5a6072', { m: 'metal' });
          var sp = child(work, [0, 0.1, 0], spin, 0, 0);
          for (var k = 0; k < 6; k++) { var w = [0.8, 0.7, 0.42, 0.34, 0.5, 0.7][k], r = 0.8 + (w - 0.8) * smooth((c * 7 - k)); pen.part(sp, 'box', [-1.1 + k * 0.44, 0, 0], [0.42, r, r], '#e8c080'); }
          var x = -1.1 + clamp(c * 7, 0, 5.4) * 0.44;
          person(pen, f, mix(W.ROLES.worker, { t: t, seed: 4, hatColour: '#7a5a3a', lean: 0.2, nod: 0.4, aimR: grip(-1, x - 0.1, 1.75, 0.2), aimL: grip(1, x + 0.35, 1.7, 0.2), hold: PROPS.chisel }));
          for (k = 0; k < 5; k++) { var u = (t * 1.7 + k / 5) % 1; pen.part(work, 'box', [x + (hash(k) - 0.5) * 0.4, 0.4 + u * 0.8 - u * u * 2.6, -0.3 - u * 1.2], [0.24, 0.05, 0.12], '#ffe4b0', { rx: t * 9 + k, a: 1 - u * 0.5 }); }
          chime(ctx, st, t, spec.p, 16, 2.4, 'wd_chess_lathe', 0.35);
        }
      };
    });

    /* Somebody is fishing through the ice, and has been since New Year. */
    reg('chess_angler', function (spec, ctx) {
      var p = spec.p, st = {};
      return {
        radius: 14,
        draw: function (pen, t) {
          if (pen.away(p) > 160) return;
          var f = frame(p, spec.yaw, 1), c = t % 21, bite = c > 15 ? Math.sin(t * 16) * (c < 19 ? 1 : 0) : 0, up = c > 17.4 ? smooth((c - 17.4) / 0.7) * (1 - smooth((c - 20) / 0.6)) : 0;
          pen.part(f, 'cyl', [0, 0.05, 4.6], [2.6, 0.1, 2.6], '#1d4668'); pen.part(f, 'torus', [0, 0.1, 4.6], [3.4, 0.9, 3.4], '#ffffff');
          pen.part(f, 'box', [0, 0.7, -0.2], [2.0, 1.4, 1.5], '#8a5a34'); pen.part(f, 'cyl', [2.2, 0.6, 0.8], [1.2, 1.2, 1.2], SILVER, { m: 'metal' });
          var fr = person(pen, f, { t: t, seed: 2, sit: 'chair', seat: 1.4, lean: 0.1 - up * 0.3, nod: 0.3 - up * 0.4, hat: 'bobble', hatColour: '#4a6a9a', kit: [{ k: 'scarf', c: '#e0b84e' }], aimR: grip(-1, -0.2, 1.1 + bite * 0.12 + up * 0.8), aimL: grip(1, 0.2, 0.9 + bite * 0.12 + up * 0.8) });
          if (!fr) return;
          var hand = fr.hand.r.p, tip = point(f, [0, 3.6 + up * 2.6 - bite * 0.2, 4.4]);
          pen.rod(hand, tip, 0.11, '#6a4a28'); var end = point(f, [0, 0.1 + up * 3.4, 4.6]); pen.rod(tip, end, 0.03, '#f4f8ff');
          if (up > 0.05) { var q = child(frame(end, t * 3, 1), [0, -0.5, 0], 0, 0, Math.sin(t * 20) * 0.5); pen.part(q, 'box', [0, 0, 0], [0.26, 1.1, 0.5], '#7ab0d8'); pen.part(q, 'box', [0, -0.7, 0], [0.12, 0.4, 0.7], '#5a90c0'); }
          if (c > 17.4 && c < 17.7) chime(ctx, st, t, p, 40, 8, 'wd_chess_water', 0.5);
        }
      };
    });
  }

  // =========================================================== castling
  /* The clock is struck: every few seconds two guests change places, and the
     pieces on the Board play the count's last game on.  The rules are in
     app/game/worlds/area_rules/whodunit/chess.py. */
  if (global.WdTwists) global.WdTwists.register('castling', function (api) {
    var mine = 0, flash = 0, pair = null, glide = null, fell = 0, thud = 0, spots = [], soon = 0;
    var IVORY = '#fff3d8', EBONY = '#2f2a3a', LIT = '#ffd75e';
    function clamp01(v) { return Math.max(0, Math.min(1, v)); }
    function ease(k) { k = clamp01(k); return k * k * (3 - 2 * k); }
    function quad(renderer, x, y, z, w, d, colour, a) { renderer.pushRaw('box', x, y, z, 0, 0, 0, w, 0.04, d, api.rgb(colour), a, 0, 2, 0, null); }

    /* A square of light on the floor: the one you are about to leave. */
    function square(renderer, p, k, t) {
      var half = 3.0 - 0.3 * Math.sin(t * 9);
      for (var s = -1; s <= 1; s += 2) {
        quad(renderer, p[0] + s * half, p[1] + 0.16, p[2], 0.3, half * 2 + 0.3, LIT, 0.95 * k);
        quad(renderer, p[0], p[1] + 0.16, p[2] + s * half, half * 2 + 0.3, 0.3, LIT, 0.95 * k);
      }
      for (var i = 0; i < 9; i++) quad(renderer, p[0] + (i % 3 - 1) * 1.9, p[1] + 0.12, p[2] + (Math.floor(i / 3) - 1) * 1.9, 1.86, 1.86, i % 2 ? EBONY : IVORY, 0.5 * k);
      for (i = 0; i < 12; i++) {
        var u = (t * 0.9 + api.hash(i)) % 1, a = i * 0.5236;
        renderer.pushRaw('box', p[0] + Math.cos(a) * half, p[1] + 0.2 + u * 6.4, p[2] + Math.sin(a) * half, 0, t * 2 + i, 0, 0.34, 0.34, 0.34, api.rgb(i % 2 ? LIT : '#ffffff'), k * (1 - u), 0, 2, 0, null);
      }
    }

    /* Where somebody went, or came: a square of little squares, flying. */
    function poof(p) {
      var at = [p[0], p[1] + 2.4, p[2]];
      api.burst(at, { n: 26, colours: [IVORY, EBONY, IVORY, EBONY, LIT], size: 0.52, speed: 9, up: 9, life: 1.1, gravity: 15, floor: p[1], spin: 9 });
      api.puff(at, { n: 5, colour: '#f2ecff', size: 2.0, life: 0.9 });
      api.ring(p, { from: 1, to: 8, colour: LIT, life: 0.7 });
      spots.push({ p: p.slice(), at: api.now() });
      if (spots.length > 8) spots.shift();
    }

    function moveOf(n) { var all = api.extra().moves || []; return all[n] || null; }
    function at(g, now) {
      var k = ease((now - g.t0) / g.secs), m = g.m, u = clamp01((now - g.t0) / g.secs);
      return [m.a[0] + (m.b[0] - m.a[0]) * k, m.a[1] + (m.b[1] - m.a[1]) * k + m.hop * 4 * u * (1 - u), m.a[2] + (m.b[2] - m.a[2]) * k];
    }

    return {
      text: { warn: 'THE GREAT CLOCK IS STRUCK', warnSub: 'Castling in a moment: mind who turns up beside you',
              on: 'CASTLING!', onSub: 'Every few seconds two guests change places, wherever they are',
              off: 'The clock has stopped. Everybody stays where they are.', colour: LIT, chip: 'CASTLING',
              warnSound: 'wd_chess_strike', onSound: 'wd_chess_castle', offSound: 'wd_chess_stop' },
      reset: function () { mine = 0; flash = 0; pair = null; glide = null; fell = 0; thud = 0; spots = []; },
      end: function () { mine = 0; },
      message: function (msg) {
        var now = api.now();
        if (msg.what === 'castle') {
          mine = now + msg.secs; soon = msg.secs;
          api.play('wd_chess_soon', null, 0.9);
        } else if (msg.what === 'castled') {
          pair = { a: msg.a, b: msg.b, until: now + 9 };
          var me = api.client.myId, other = msg.a === me ? msg.b : (msg.b === me ? msg.a : 0);
          if (other) { mine = 0; flash = now; api.arena.banner('CASTLED', 'You and ' + api.esc(api.nameOf(other)) + ' have changed places', 'area', 1900); }
        } else if (msg.what === 'move') {
          var m = moveOf(msg.n);
          if (m) { glide = { m: m, t0: now, secs: m.secs, landed: 0 }; api.play(m.hop ? 'wd_chess_leap' : 'wd_chess_slide', m.a, 1); }
        } else if (msg.what === 'landed') {
          var l = moveOf(msg.n);
          if (!l) return;
          if (glide) glide.landed = now;
          thud = now;
          api.play('wd_chess_thud', l.b, 1);
          api.ring(l.b, { from: 4, to: 22, colour: '#ffffff', life: 1.1 });
          api.burst([l.b[0], l.b[1] + 0.6, l.b[2]], { n: 30, colours: ['#ffffff', '#eef4ff', '#dfe8f8'], size: 0.9, speed: 15, up: 6, life: 1.2, gravity: 14, floor: l.b[1] });
          api.client.hud.toast('On the Board: ' + api.esc(l.say));
        } else if (msg.what === 'mate') {
          fell = now;
          api.play('wd_chess_mate', null, 0.7);
        } else if (msg.what === 'struck') {
          api.client.hud.toast(api.esc(api.nameOf(msg.id) || 'Somebody') + ' has struck the great clock');
        } else if (msg.what === 'card') {
          api.play('wd_clink', null, 0.6);
          api.arena.banner(api.esc(msg.reply), msg.word ? 'The Automaton slides you a card: ' + api.esc(msg.word) : 'The Automaton waits', 'go', 3200);
        }
      },
      moved: function (msg) {
        if (msg.fx !== 'castle') return false;
        poof(msg.a);
        api.play('wd_chess_swap', msg.a, 0.9);
        return true;
      },
      step: function () {
        var now = api.now(), k = flash ? 1 - (now - flash) / 0.45 : 0;
        return k > 0 ? { veil: IVORY, veilAlpha: 0.75 * k } : null;
      },
      draw: function (renderer, dt, t) {
        var now = api.now(), i;
        if (mine > now && api.inPlay()) square(renderer, api.client.local.pos, 1 - (mine - now) / (soon + 0.4), t);
        // where they changed places the floor keeps the squares a moment
        for (i = spots.length - 1; i >= 0; i--) {
          var s = spots[i], u = (now - s.at) / 2.4;
          if (u >= 1) { spots.splice(i, 1); continue; }
          for (var q = 0; q < 9; q++) quad(renderer, s.p[0] + (q % 3 - 1) * 1.9, s.p[1] + 0.12, s.p[2] + (Math.floor(q / 3) - 1) * 1.9, 1.84, 1.84, q % 2 ? EBONY : IVORY, 0.5 * (1 - u));
        }
        var board = api.extra().board;
        if (!board) return;
        // the squares of the Board take it in turns to light up while it lasts
        if (api.on()) {
          var beat = Math.floor(t * 1.6), part = t * 1.6 - beat;
          for (i = 0; i < 10; i++) {
            var h = Math.floor(api.hash(beat * 7.3 + i * 3.1) * 64), f = h % 8, r = Math.floor(h / 8);
            quad(renderer, board[0][0] + r * board[1], board[2][r] + 0.16, board[0][2] + f * board[1], board[1] - 0.6, board[1] - 0.6, LIT, 0.42 * Math.sin(part * Math.PI));
          }
        }
        if (glide) {
          // ...and the way the great piece is going, square by square
          var m = glide.m, g = at(glide, now), go = clamp01((now - glide.t0) / glide.secs);
          if (go < 1) {
            var n = Math.max(1, Math.round(Math.hypot(m.b[0] - m.a[0], m.b[2] - m.a[2]) / board[1]));
            for (i = 0; i <= n; i++) {
              var x = m.a[0] + (m.b[0] - m.a[0]) * i / n, z = m.a[2] + (m.b[2] - m.a[2]) * i / n, rank = Math.max(0, Math.min(7, Math.round((x - board[0][0]) / board[1])));
              if (m.hop && i > 0 && i < n) continue;
              quad(renderer, x, board[2][rank] + 0.2, z, board[1] - 0.3, board[1] - 0.3, '#ff5a3a', 0.3 + 0.16 * Math.sin(t * 8 - i));
            }
            if (!m.hop) for (i = 0; i < 6; i++) {             // snow off its foot
              var v = (t * 1.7 + api.hash(i)) % 1, sd = i % 2 ? 1 : -1;
              renderer.pushRaw('sph', g[0] + (api.hash(i + 3) - 0.5) * 7, g[1] + 0.6 + v * 1.8, g[2] + sd * (4.6 + v * 3), 0, 0, 0, 1 + v * 2, 0.8 + v, 1 + v * 2, api.rgb('#ffffff'), 0.5 * (1 - v), 0, 0, 0, null);
            }
          } else if (now - glide.t0 > glide.secs + 3) glide = null;
        }
      },
      jolt: function () {
        var now = api.now(), me = api.client.local.pos, k = 0;
        if (glide && now - glide.t0 < glide.secs && !glide.m.hop) { var g = at(glide, now); k = 0.05 * clamp01(1 - Math.hypot(g[0] - me[0], g[2] - me[2]) / 46); }
        if (glide && thud && now - thud < 0.5) k = Math.max(k, 0.22 * (1 - (now - thud) / 0.5) * clamp01(1.2 - Math.hypot(glide.m.b[0] - me[0], glide.m.b[2] - me[2]) / 90));
        return k > 0.002 ? [0, Math.sin(now * 47) * k, 0, 0] : null;
      },
      hud: function () {
        if (!pair || api.now() > pair.until) return '';
        return '<b>' + api.esc(api.nameOf(pair.a)) + '</b> &harr; <b>' + api.esc(api.nameOf(pair.b)) + '</b>';
      },
      prompt: function () { return mine > api.now() ? '<b>You are about to be castled</b>' : ''; },
      /* The great pieces: what goes is drawn on its way, what comes is not
         drawn until it has got there; a king that falls over falls over. */
      solid: function (renderer, s, dt) {
        var now = api.now(), i, part;
        if (glide && (s.key === glide.m.from || s.key === glide.m.to)) {
          var away = now - glide.t0 < glide.secs || (!api.solid(glide.m.to) && now - glide.t0 < glide.secs + 1);
          if (s.key === glide.m.to) return away;
          if (!away || s.on) return false;
          var g = at(glide, now), d = [g[0] - glide.m.a[0], g[1] - glide.m.a[1], g[2] - glide.m.a[2]];
          for (i = 0; i < s.parts.length; i++) { part = s.parts[i]; if (part.a === undefined || part.a > 0.9) renderer.push(part, d); }
          return true;
        }
        if (fell && (s.key === 'bk_e8' || s.key === 'bk_down')) {
          var u = (now - fell) / 1.0;
          if (s.key === 'bk_down') return u < 1;
          if (u >= 1 || s.on) return false;
          var a = Math.PI / 2 * u * u, c = Math.cos(a), sn = Math.sin(a), box = s.boxes[0];
          var px = box[0][0], py = box[0][1];
          for (i = 0; i < s.parts.length; i++) {
            part = s.parts[i];
            if (part.a !== undefined && part.a < 0.9) continue;
            var x = part.p[0] - px, y = part.p[1] - py, turned = {};
            for (var k in part) turned[k] = part[k];
            turned.p = [px + x * c - y * sn, py + x * sn + y * c, part.p[2]];
            turned.r = [0, 0, a];
            renderer.push(turned);
          }
          return true;
        }
        return false;
      },
      solids: { wq_b8: { move: 'fade', secs: 0.5 }, wq_box: { move: 'fade', secs: 0.8 } }
    };
  });

  // ============================================================== sounds
  var GA = global.GameAudio;
  if (GA && GA.register) {
    var sound = function (name, fn) { GA.register('wd_chess_' + name, fn); };
    /* [delay in ms, pitch, length] notes of one instrument. */
    var tune = function (type, gain, notes) {
      return function (vol) {
        var self = this;
        notes.forEach(function (n) { var play = function () { self.tone({ type: type, freq: n[1], freqEnd: n[3] || n[1], dur: n[2], gain: gain * vol }); }; if (n[0]) self.later(n[0], play); else play(); });
      };
    };
    sound('tick', function (vol) { this.tone({ type: 'square', freq: 1900, freqEnd: 900, dur: 0.03, gain: 0.05 * vol }); this.noise({ filter: 'highpass', freq: 3000, dur: 0.02, gain: 0.08 * vol }); });
    sound('strike', function (vol) {                       // a plunger, then the bell of a clock the size of a house
      var self = this;
      this.noise({ filter: 'lowpass', freq: 900, freqEnd: 120, dur: 0.16, gain: 0.4 * vol });
      [0, 900, 1800].forEach(function (d) { self.later(d + 120, function () { [196, 392, 523, 784].forEach(function (f, i) { self.tone({ type: 'sine', freq: f, freqEnd: f * 0.996, dur: 1.9 - i * 0.3, gain: 0.13 / (i + 1) * vol }); }); }); });
    });
    sound('castle', tune('triangle', 0.16, [[0, 523, 0.16], [110, 659, 0.16], [220, 784, 0.16], [330, 1047, 0.5], [330, 784, 0.5], [330, 262, 0.6]]));
    sound('stop', tune('triangle', 0.14, [[0, 784, 0.16], [140, 523, 0.5]]));
    sound('soon', tune('square', 0.05, [[0, 880, 0.07], [250, 880, 0.07], [500, 988, 0.07], [750, 1047, 0.07], [950, 1175, 0.07], [1120, 1319, 0.06], [1270, 1568, 0.06], [1390, 1760, 0.05]]));
    sound('swap', function (vol) { this.noise({ filter: 'bandpass', freq: 500, freqEnd: 3600, dur: 0.24, gain: 0.3 * vol }); this.tone({ type: 'sine', freq: 220, freqEnd: 1760, dur: 0.2, gain: 0.14 * vol }); this.later(170, function () { this.tone({ type: 'sine', freq: 1760, freqEnd: 330, dur: 0.26, gain: 0.12 * vol }); }); });
    sound('slide', function (vol) { var self = this; for (var i = 0; i < 9; i++) self.later(i * 460, function () { self.noise({ filter: 'lowpass', freq: 260, freqEnd: 110, dur: 0.6, gain: 0.34 * vol }); self.tone({ type: 'sawtooth', freq: 46, freqEnd: 41, dur: 0.5, gain: 0.06 * vol }); }); });
    sound('leap', function (vol) { this.tone({ type: 'sine', freq: 110, freqEnd: 440, dur: 0.7, gain: 0.18 * vol }); this.noise({ filter: 'bandpass', freq: 300, freqEnd: 1500, dur: 0.9, gain: 0.2 * vol }); });
    sound('thud', function (vol) { this.tone({ type: 'sine', freq: 88, freqEnd: 30, dur: 0.7, gain: 0.4 * vol }); this.noise({ filter: 'lowpass', freq: 420, freqEnd: 60, dur: 0.5, gain: 0.45 * vol }); });
    sound('mate', function (vol) { var self = this; tune('triangle', 0.16, [[0, 392, 0.3], [260, 370, 0.3], [520, 349, 0.3], [780, 294, 1.1], [780, 220, 1.1], [780, 147, 1.2]]).call(this, vol); this.later(950, function () { self.tone({ type: 'sine', freq: 70, freqEnd: 26, dur: 1.0, gain: 0.34 * vol }); self.noise({ filter: 'lowpass', freq: 320, freqEnd: 50, dur: 0.9, gain: 0.36 * vol }); }); });
    sound('waltz', tune('triangle', 0.06, [[0, 196, 0.4], [420, 494, 0.16], [840, 587, 0.16], [1260, 220, 0.4], [1680, 523, 0.16], [2100, 659, 0.16], [2520, 196, 0.4], [2940, 494, 0.16], [3360, 784, 0.3], [3780, 147, 0.4], [4200, 440, 0.16], [4620, 740, 0.3],
                                            [0, 784, 0.7], [1260, 880, 0.4], [1680, 784, 0.3], [2520, 988, 0.9], [3780, 880, 0.9]]));
    sound('organ', tune('square', 0.022, [[0, 131, 1.9], [0, 262, 0.9], [0, 330, 0.9], [0, 392, 0.9], [900, 294, 0.9], [900, 349, 0.9], [900, 440, 0.9], [1800, 98, 2.4], [1800, 247, 1.2], [1800, 294, 1.2], [1800, 392, 1.2], [3000, 262, 1.9], [3000, 330, 1.9], [3000, 523, 1.9]]));
    sound('ratchet', function (vol) { var self = this; for (var i = 0; i < 7; i++) self.later(i * 62, function () { self.tone({ type: 'square', freq: 700 + 60 * Math.sin(vol * 9), freqEnd: 300, dur: 0.02, gain: 0.05 * vol }); }); this.later(620, function () { self.tone({ type: 'sine', freq: 300, freqEnd: 180, dur: 0.06, gain: 0.12 * vol }); }); });
    sound('crackle', function (vol) { var self = this; [0, 130, 210, 420, 690, 820, 1100].forEach(function (d, i) { self.later(d, function () { self.noise({ filter: 'bandpass', freq: 1400 + (i * 733) % 1900, dur: 0.03, gain: (0.1 + 0.05 * (i % 3)) * vol }); }); }); });
    sound('peacock', function (vol) { var self = this; [0, 420, 840].forEach(function (d) { self.later(d, function () { self.tone({ type: 'sawtooth', freq: 620, freqEnd: 940, dur: 0.16, gain: 0.07 * vol }); self.later(150, function () { self.tone({ type: 'sawtooth', freq: 940, freqEnd: 560, dur: 0.22, gain: 0.07 * vol }); }); }); }); });
    sound('mew', function (vol) { this.tone({ type: 'sawtooth', freq: 620, freqEnd: 860, dur: 0.14, gain: 0.04 * vol }); this.later(130, function () { this.tone({ type: 'sawtooth', freq: 860, freqEnd: 480, dur: 0.3, gain: 0.05 * vol }); }); });
    sound('parrot', function (vol) { var self = this; [[0, 1500, 900], [190, 1100, 1700], [420, 1900, 800]].forEach(function (n) { self.later(n[0], function () { self.tone({ type: 'sawtooth', freq: n[1], freqEnd: n[2], dur: 0.15, gain: 0.07 * vol }); self.noise({ filter: 'bandpass', freq: 2200, dur: 0.1, gain: 0.06 * vol }); }); }); });
    sound('skate', function (vol) { this.noise({ filter: 'highpass', freq: 2600, freqEnd: 5200, dur: 0.34, gain: 0.1 * vol }); });
    sound('snow', function (vol) { this.noise({ filter: 'lowpass', freq: 700, freqEnd: 90, dur: 0.8, gain: 0.34 * vol }); });
    sound('water', function (vol) { var self = this; for (var i = 0; i < 6; i++) self.later(i * 210 + (i % 2) * 70, function () { self.tone({ type: 'sine', freq: 900 + (i * 217) % 700, freqEnd: 1500 + (i * 131) % 500, dur: 0.06, gain: 0.035 * vol }); }); });
    sound('bells', function (vol) { var self = this; for (var i = 0; i < 9; i++) self.later(i * 74, function () { self.tone({ type: 'sine', freq: 1568 + (i % 3) * 420, dur: 0.16, gain: 0.07 * vol }); }); });
    sound('roll', function (vol) { this.noise({ filter: 'lowpass', freq: 420, freqEnd: 300, dur: 1.3, gain: 0.14 * vol }); this.tone({ type: 'triangle', freq: 180, freqEnd: 210, dur: 0.9, gain: 0.02 * vol }); });
    sound('lathe', function (vol) { this.tone({ type: 'sawtooth', freq: 210, freqEnd: 232, dur: 1.6, gain: 0.025 * vol }); this.noise({ filter: 'bandpass', freq: 2600, freqEnd: 1900, dur: 1.3, gain: 0.05 * vol }); });
    sound('whistle', function (vol) { var self = this; [587, 740, 880].forEach(function (f) { self.tone({ type: 'triangle', freq: f, freqEnd: f * 0.97, dur: 1.2, gain: 0.07 * vol }); }); this.later(1400, function () { [587, 740, 880].forEach(function (f) { self.tone({ type: 'triangle', freq: f, freqEnd: f * 0.95, dur: 1.9, gain: 0.07 * vol }); }); }); });
  }

  // ==== arrival and picture ====
  var Intro = global.AreaIntro;
  if (Intro) {
    var K = Intro.kit;
    Intro.register('wd_chess', {
      name: "Chateau d'Echecs", tagline: 'The Loire, January 1911. White to move, and mate in two.', accent: SCARLET,
      cues: [[0.5, 'wd_chess_strike', 0.8], [3.0, 'wd_chess_castle', 0.8]], shakes: [[3.0, 3, 0.3]], tagY: 300, tagAt: 3.8,
      setup: function () { return {}; },
      draw: function (ctx, t) {
        ctx.fillStyle = '#9cc4ee'; ctx.fillRect(0, 0, K.VW, K.VH);
        for (var r = 0; r < 4; r++) for (var c = 0; c < 8; c++) {
          ctx.fillStyle = (r + c) % 2 ? '#2f2a3a' : '#fff3d8';
          ctx.fillRect(c * 200, 900 - (4 - r) * 90 * K.outCubic(K.seg(t, 0.2 + r * 0.2, 1.2 + r * 0.2)), 200, 92);
        }
      },
      title: function (ctx, t, d, run) {
        var name = run.info.name || "Chateau d'Echecs";
        ctx.globalAlpha = run.alpha * K.seg(t, 2.6, 3.2); ctx.fillStyle = '#fffaf0'; ctx.textAlign = 'center';
        ctx.font = 'bold ' + K.fitSize(ctx, name, 'bold #px Georgia', 96, 1300, 0.04) + 'px Georgia';
        ctx.fillText(name, 800, 230); ctx.textAlign = 'left'; ctx.globalAlpha = 1;
      }
    });
  }
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    Thumbs.registerWorld('wd_chess', {
      sky: { top: '#3d82e2', horizon: '#e2edfb', sun: [0.55, 0.66, 0.51], clouds: 0.4, tint: '#ffffff' },
      camera: [[16, 9, 18], [0, 4, 0], 50],
      build: function (parts, k) {
        for (var i = 0; i < 64; i++) k.box([(i % 8 - 3.5) * 5, -0.5, (Math.floor(i / 8) - 3.5) * 5], [5, 1, 5], (i + Math.floor(i / 8)) % 2 ? '#4a4358' : '#fff6e6');
        k.shape('cyl', [-5, 4, -5], [4, 8, 4], '#fff3d8'); k.shape('sph', [-5, 9.4, -5], [4.4, 4.4, 4.4], '#fff3d8');
        k.player(-2, 4, 0.9, { anim: 'idle', time: 0.3 }); k.player(6, 2, -2.2, { anim: 'run', time: 0.4 });
      }
    });
  }
})(window);
