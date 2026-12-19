/* Hacienda de las Calaveras (app/game/maps/events/whodunit/hacienda.py): its
   painted surfaces, its moving parts, its arrival and its picture.

   Rigs (all hacienda_*): the patio's fountain, the mariachis in the arcade
   (who strike up for the masquerade), Catrinas strolling, the ofrenda's
   arch of marigolds and the sugar skull on it that watches you, the souls
   drifting home along the petals, the chapel's three bells, the tahona's
   wheel and its mule, the copper stills, the ovens' fires, the horses in
   their stalls and the corral, the windmill, the fireworks' castillo and the
   rockets over the fields, the families' vigil at the graves, the Xolo dog
   that guides the souls, the alebrije in the hayloft, the painted saint
   that is the study's secret door, the nursery's cradle that rocks by
   itself, the carriage's horses, the lid of the founder's sarcophagus and
   strings of papel picado everywhere. */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2;
  var MARIGOLD = '#ff9a1a', PINK = '#e83a8a', BONE = '#f4eee2', INK = '#1a1016', GOLD = '#d8a838';
  var PICADO = ['#e83a8a', '#ff9a1a', '#8a3ad8', '#2ab8e8', '#3ac85a', '#f2d23a'];

  // ============================================================ painters
  var T = global.Textures;
  if (T && T.registerPainter) {
    var paint = T.registerPainter;
    function skull(ctx, x, y, r, deco) {
      ctx.fillStyle = BONE;
      ctx.beginPath(); ctx.arc(x, y - r * 0.15, r, 0, TAU); ctx.fill();
      ctx.fillRect(x - r * 0.55, y + r * 0.4, r * 1.1, r * 0.55);
      ctx.fillStyle = INK;
      ctx.beginPath(); ctx.arc(x - r * 0.38, y - r * 0.1, r * 0.26, 0, TAU); ctx.arc(x + r * 0.38, y - r * 0.1, r * 0.26, 0, TAU); ctx.fill();
      ctx.beginPath(); ctx.moveTo(x, y + r * 0.12); ctx.lineTo(x - r * 0.1, y + r * 0.32); ctx.lineTo(x + r * 0.1, y + r * 0.32); ctx.fill();
      for (var i = -2; i <= 2; i++) ctx.fillRect(x + i * r * 0.2 - 1, y + r * 0.55, 2, r * 0.35);
      if (deco) {
        ctx.fillStyle = MARIGOLD; ctx.beginPath(); ctx.arc(x - r * 0.38, y - r * 0.1, r * 0.1, 0, TAU); ctx.fill();
        ctx.fillStyle = PINK; ctx.beginPath(); ctx.arc(x + r * 0.38, y - r * 0.1, r * 0.1, 0, TAU); ctx.fill();
        ctx.fillStyle = '#3aa8e8'; ctx.beginPath(); ctx.arc(x, y - r * 0.62, r * 0.14, 0, TAU); ctx.fill();
      }
    }
    // terracotta floor tiles, each fired a little differently
    paint('hac_tiles', function (ctx) {
      ctx.fillStyle = '#7a3420'; ctx.fillRect(0, 0, 128, 128);
      for (var i = 0; i < 4; i++) for (var j = 0; j < 4; j++) {
        ctx.fillStyle = ['#c8643e', '#b85a36', '#d0704a', '#c06040'][(i * 3 + j) % 4];
        ctx.fillRect(i * 32 + 2, j * 32 + 2, 28, 28);
      }
    });
    // Talavera: blue flowers on white
    paint('hac_talavera', function (ctx) {
      ctx.fillStyle = '#f4f0e6'; ctx.fillRect(0, 0, 128, 128);
      for (var i = 0; i < 2; i++) for (var j = 0; j < 2; j++) {
        var x = i * 64 + 32, y = j * 64 + 32;
        ctx.strokeStyle = '#c8c0b0'; ctx.lineWidth = 2; ctx.strokeRect(i * 64 + 1, j * 64 + 1, 62, 62);
        ctx.fillStyle = '#1e4a9a';
        for (var k = 0; k < 4; k++) {
          var a = k * Math.PI / 2 + Math.PI / 4;
          ctx.beginPath(); ctx.ellipse(x + Math.cos(a) * 12, y + Math.sin(a) * 12, 10, 5, a, 0, TAU); ctx.fill();
        }
        ctx.fillStyle = '#e8b83a'; ctx.beginPath(); ctx.arc(x, y, 6, 0, TAU); ctx.fill();
        ctx.fillStyle = '#1e4a9a';
        [[-31, -31], [31, -31], [-31, 31], [31, 31]].forEach(function (c) { ctx.beginPath(); ctx.arc(x + c[0], y + c[1], 7, 0, TAU); ctx.fill(); });
      }
    });
    // flagstones, worn
    paint('hac_flags', function (ctx) {
      ctx.fillStyle = '#6a5a48'; ctx.fillRect(0, 0, 128, 128);
      var rows = [[0, 40], [40, 46], [86, 42]];
      rows.forEach(function (r, ri) {
        var x = ri * 17 % 30 - 30;
        while (x < 128) {
          var w = 34 + ((x * 7 + ri * 13) & 15);
          ctx.fillStyle = ['#b8a890', '#a89880', '#c0b098', '#9a8a74'][((x + ri * 5) >> 3) & 3];
          ctx.fillRect(x + 2, r[0] + 2, w - 4, r[1] - 4);
          x += w;
        }
      });
    });
    // a ceiling of pale boards on dark beams
    paint('hac_beams', function (ctx) {
      ctx.fillStyle = '#e8dcc0'; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = '#d8c8a8';
      for (var b = 0; b < 8; b++) ctx.fillRect(b * 16, 0, 1, 128);
      ctx.fillStyle = '#4a2e1a';
      [10, 74].forEach(function (y) { ctx.fillRect(0, y, 128, 20); });
      ctx.fillStyle = '#5a3a22';
      [10, 74].forEach(function (y) { ctx.fillRect(0, y, 128, 4); });
    });
    // the arroyo's bed: sand and pebbles
    paint('hac_gravel', function (ctx) {
      ctx.fillStyle = '#c8a878'; ctx.fillRect(0, 0, 128, 128);
      for (var i = 0; i < 70; i++) {
        var x = (i * 37) % 128, y = (i * 53 + (i >> 2) * 11) % 128;
        ctx.fillStyle = ['#a88a62', '#d8c098', '#8a7a62', '#b89a70'][i % 4];
        ctx.beginPath(); ctx.ellipse(x, y, 2 + (i % 4), 1.5 + (i % 3), i, 0, TAU); ctx.fill();
      }
    });
    // cobbles
    paint('hac_cobbles', function (ctx) {
      ctx.fillStyle = '#5a5044'; ctx.fillRect(0, 0, 128, 128);
      for (var r = 0; r < 8; r++) for (var c = 0; c < 8; c++) {
        ctx.fillStyle = ['#9a8a70', '#8a7a62', '#a89878'][(r + c * 2) % 3];
        ctx.beginPath(); ctx.ellipse(c * 16 + (r % 2) * 8, r * 16 + 8, 7, 6, 0, 0, TAU); ctx.fill();
      }
    });
    // straw on a stable floor
    paint('hac_straw', function (ctx) {
      ctx.fillStyle = '#b89a58'; ctx.fillRect(0, 0, 128, 128);
      ctx.lineWidth = 1.5;
      for (var i = 0; i < 90; i++) {
        var x = (i * 41) % 128, y = (i * 29) % 128, a = (i * 0.7) % TAU;
        ctx.strokeStyle = ['#e8d088', '#c8a85a', '#d8b868'][i % 3];
        ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + Math.cos(a) * 12, y + Math.sin(a) * 12); ctx.stroke();
      }
    });
    // a bale of hay, tied
    paint('hac_hay', function (ctx) {
      ctx.fillStyle = '#d8b868'; ctx.fillRect(0, 0, 128, 128);
      ctx.strokeStyle = '#b8984a'; ctx.lineWidth = 1;
      for (var i = 0; i < 40; i++) { ctx.beginPath(); ctx.moveTo(0, i * 3.2); ctx.lineTo(128, i * 3.2 + (i % 5) - 2); ctx.stroke(); }
      ctx.fillStyle = '#7a5a2a'; ctx.fillRect(36, 0, 4, 128); ctx.fillRect(88, 0, 4, 128);
    });
    // papel picado: a tissue banner, cut out
    paint('hac_picado', function (ctx) {
      for (var i = 0; i < 4; i++) {
        ctx.fillStyle = PICADO[i % PICADO.length]; ctx.fillRect(i * 32, 0, 32, 128);
        ctx.fillStyle = 'rgba(255,255,255,0.0)';
        ctx.globalCompositeOperation = 'destination-out';
        ctx.beginPath(); ctx.arc(i * 32 + 16, 50, 9, 0, TAU); ctx.fill();
        for (var k = 0; k < 4; k++) { ctx.beginPath(); ctx.arc(i * 32 + 6 + k * 7, 100, 2.5, 0, TAU); ctx.fill(); }
        ctx.beginPath(); ctx.moveTo(i * 32 + 16, 20); ctx.lineTo(i * 32 + 22, 30); ctx.lineTo(i * 32 + 10, 30); ctx.fill();
        ctx.globalCompositeOperation = 'source-over';
      }
    });
    // the dead in their photographs, in a row of frames
    paint('hac_photos', function (ctx) {
      ctx.fillStyle = '#e85a8a'; ctx.fillRect(0, 0, 128, 128);
      for (var i = 0; i < 4; i++) {
        var x = 4 + i * 31;
        ctx.fillStyle = '#5a3a24'; ctx.fillRect(x, 24, 27, 80);
        ctx.fillStyle = '#d8c8a0'; ctx.fillRect(x + 3, 28, 21, 72);
        ctx.fillStyle = '#8a7058'; ctx.beginPath(); ctx.ellipse(x + 13.5, 52, 6, 8, 0, 0, TAU); ctx.fill();
        ctx.fillStyle = ['#3a2a1a', '#5a4a3a', '#2a2018', '#4a3a2a'][i];
        ctx.beginPath(); ctx.moveTo(x + 4, 100); ctx.quadraticCurveTo(x + 13.5, 58, x + 23, 100); ctx.fill();
        ctx.fillStyle = MARIGOLD; ctx.beginPath(); ctx.arc(x + 13.5, 18, 5, 0, TAU); ctx.fill();
      }
    });
    // the founder: Don Aurelio Calavera, his moustache, his charro jacket
    paint('hac_founder', function (ctx) {
      ctx.fillStyle = '#2a2018'; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = '#1a1418'; ctx.beginPath(); ctx.moveTo(16, 128); ctx.quadraticCurveTo(64, 70, 112, 128); ctx.fill();
      ctx.fillStyle = '#c8c8c8'; for (var b = 0; b < 4; b++) { ctx.fillRect(44, 92 + b * 8, 4, 4); ctx.fillRect(80, 92 + b * 8, 4, 4); }
      ctx.fillStyle = '#c89a78'; ctx.beginPath(); ctx.ellipse(64, 60, 16, 20, 0, 0, TAU); ctx.fill();
      ctx.fillStyle = '#2a1a12'; ctx.fillRect(48, 66, 32, 5); ctx.fillRect(46, 70, 6, 6); ctx.fillRect(76, 70, 6, 6);
      ctx.fillStyle = '#1a1a1e'; ctx.fillRect(56, 54, 4, 3); ctx.fillRect(68, 54, 4, 3);
      ctx.fillStyle = '#3a2a1a'; ctx.beginPath(); ctx.ellipse(64, 40, 44, 10, 0, 0, TAU); ctx.fill();
      ctx.beginPath(); ctx.ellipse(64, 32, 16, 14, 0, Math.PI, 0); ctx.fill();
      ctx.strokeStyle = GOLD; ctx.lineWidth = 2; ctx.beginPath(); ctx.ellipse(64, 40, 40, 8, 0, 0, TAU); ctx.stroke();
    });
    // a sarape: bright stripes
    paint('hac_sarape', function (ctx) {
      var c = ['#c82a3a', '#f2a81a', '#2a8a5a', '#1a1a2a', '#e85a8a', '#2a5aa8', '#f2e8d0'];
      for (var i = 0; i < 16; i++) { ctx.fillStyle = c[(i * 3) % c.length]; ctx.fillRect(0, i * 8, 128, 8); }
      ctx.fillStyle = '#1a1a2a'; ctx.fillRect(0, 60, 128, 8);
      ctx.fillStyle = '#f2e8d0'; for (var k = 0; k < 8; k++) ctx.fillRect(k * 16 + 4, 62, 8, 4);
    });
    // a retablo: a tin votive painting, the saint in the clouds
    paint('hac_retablo', function (ctx) {
      ctx.fillStyle = '#a8c8d8'; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = '#f2f0ea'; ctx.beginPath(); ctx.ellipse(64, 28, 34, 14, 0, 0, TAU); ctx.fill();
      ctx.fillStyle = '#8a3a2a'; ctx.fillRect(58, 14, 12, 20); ctx.fillStyle = '#e8c8a0'; ctx.beginPath(); ctx.arc(64, 12, 5, 0, TAU); ctx.fill();
      ctx.strokeStyle = GOLD; ctx.lineWidth = 2; ctx.beginPath(); ctx.arc(64, 12, 8, 0, TAU); ctx.stroke();
      ctx.fillStyle = '#7a9a5a'; ctx.fillRect(0, 70, 128, 30);
      ctx.fillStyle = '#5a3a2a'; ctx.fillRect(30, 56, 30, 20); ctx.fillStyle = '#3a2a1a'; ctx.fillRect(70, 62, 10, 14);
      ctx.fillStyle = '#f2ead8'; ctx.fillRect(0, 100, 128, 28);
      ctx.fillStyle = '#3a2a1a'; for (var l = 0; l < 3; l++) ctx.fillRect(8, 106 + l * 7, 112 - l * 20, 2);
    });
    // the Virgin of Guadalupe in her rays
    paint('hac_virgin', function (ctx) {
      ctx.fillStyle = '#2a4a3a'; ctx.fillRect(0, 0, 128, 128);
      ctx.strokeStyle = '#f2c83a'; ctx.lineWidth = 2;
      for (var i = 0; i < 28; i++) {
        var a = i * TAU / 28;
        ctx.beginPath(); ctx.moveTo(64 + Math.cos(a) * 26, 64 + Math.sin(a) * 44); ctx.lineTo(64 + Math.cos(a) * 34, 64 + Math.sin(a) * 58); ctx.stroke();
      }
      ctx.fillStyle = '#f2b83a'; ctx.beginPath(); ctx.ellipse(64, 64, 26, 46, 0, 0, TAU); ctx.fill();
      ctx.fillStyle = '#c86a7a'; ctx.beginPath(); ctx.ellipse(64, 70, 12, 34, 0, 0, TAU); ctx.fill();
      ctx.fillStyle = '#2a7a7a'; ctx.beginPath(); ctx.moveTo(64, 22); ctx.quadraticCurveTo(40, 60, 46, 106); ctx.lineTo(82, 106); ctx.quadraticCurveTo(88, 60, 64, 22); ctx.fill();
      ctx.fillStyle = '#c86a7a'; ctx.beginPath(); ctx.ellipse(64, 74, 7, 28, 0, 0, TAU); ctx.fill();
      ctx.fillStyle = '#f2d23a'; for (var s = 0; s < 8; s++) ctx.fillRect(48 + (s * 5) % 30, 40 + s * 8, 2, 2);
      ctx.fillStyle = '#c8a088'; ctx.beginPath(); ctx.arc(64, 30, 6, 0, TAU); ctx.fill();
      ctx.fillStyle = '#3a2a2a'; ctx.beginPath(); ctx.arc(64, 112, 9, Math.PI, 0); ctx.fill();
    });
    // a saint in a brown habit, a halo
    paint('hac_saint', function (ctx) {
      ctx.fillStyle = '#8a2a2a'; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = GOLD; ctx.beginPath(); ctx.arc(64, 30, 18, 0, TAU); ctx.fill();
      ctx.fillStyle = '#e8c8a0'; ctx.beginPath(); ctx.arc(64, 32, 11, 0, TAU); ctx.fill();
      ctx.fillStyle = '#6a4428'; ctx.beginPath(); ctx.moveTo(64, 44); ctx.lineTo(36, 124); ctx.lineTo(92, 124); ctx.fill();
      ctx.fillStyle = '#f2ead8'; ctx.fillRect(60, 60, 8, 40);
    });
    // a crucifix on dark wood
    paint('hac_crucifix', function (ctx) {
      ctx.fillStyle = '#e8dcc8'; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = '#3a2418'; ctx.fillRect(56, 8, 16, 112); ctx.fillRect(28, 32, 72, 14);
      ctx.fillStyle = '#e8c8a0'; ctx.fillRect(61, 30, 6, 50); ctx.fillRect(36, 36, 56, 5); ctx.beginPath(); ctx.arc(64, 28, 4, 0, TAU); ctx.fill();
    });
    // a map of the hacienda: the house round its patio, the fields, the arroyo
    paint('hac_map', function (ctx) {
      ctx.fillStyle = '#e8d8b0'; ctx.fillRect(0, 0, 128, 128);
      ctx.strokeStyle = '#6a4a2a'; ctx.lineWidth = 2; ctx.strokeRect(4, 4, 120, 120);
      ctx.strokeRect(44, 44, 40, 40); ctx.strokeRect(54, 54, 20, 20);
      ctx.fillStyle = '#7a9a6a'; for (var r = 0; r < 4; r++) for (var c = 0; c < 6; c++) ctx.fillRect(8 + c * 7, 90 + r * 7, 3, 3);
      ctx.strokeStyle = '#4a7aa8'; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(4, 112); ctx.quadraticCurveTo(64, 104, 124, 114); ctx.stroke();
      ctx.fillStyle = '#6a4a2a'; ctx.fillRect(58, 12, 12, 18); ctx.fillRect(62, 6, 4, 8);
      ctx.fillStyle = '#c82a1a'; ctx.beginPath(); ctx.arc(30, 30, 4, 0, TAU); ctx.fill();
    });
    // book spines
    paint('hac_books', function (ctx) {
      ctx.fillStyle = '#2a1a12'; ctx.fillRect(0, 0, 128, 128);
      for (var r = 0; r < 4; r++) {
        var x = 2;
        while (x < 124) {
          var w = 5 + ((x * 3 + r * 7) % 6);
          ctx.fillStyle = ['#7a2a2a', '#2a4a3a', '#5a3a1a', '#2a2a5a', '#8a6a3a'][(x + r) % 5];
          ctx.fillRect(x, r * 32 + 4, w - 1, 26);
          x += w;
        }
      }
    });
    // Talavera plates on a rack
    paint('hac_plates', function (ctx) {
      ctx.fillStyle = '#3a5a8a'; ctx.fillRect(0, 0, 128, 128);
      for (var r = 0; r < 3; r++) for (var c = 0; c < 3; c++) {
        var x = 22 + c * 42, y = 22 + r * 42;
        ctx.fillStyle = '#f4f0e6'; ctx.beginPath(); ctx.arc(x, y, 17, 0, TAU); ctx.fill();
        ctx.strokeStyle = '#1e4a9a'; ctx.lineWidth = 3; ctx.beginPath(); ctx.arc(x, y, 13, 0, TAU); ctx.stroke();
        ctx.fillStyle = (r + c) % 2 ? '#e8b83a' : '#1e4a9a'; ctx.beginPath(); ctx.arc(x, y, 5, 0, TAU); ctx.fill();
      }
    });
    // shelves of clay jars, a string of chiles
    paint('hac_jars', function (ctx) {
      ctx.fillStyle = '#4a2e1a'; ctx.fillRect(0, 0, 128, 128);
      for (var r = 0; r < 3; r++) {
        ctx.fillStyle = '#6a4428'; ctx.fillRect(0, r * 42 + 38, 128, 4);
        for (var c = 0; c < 5; c++) {
          ctx.fillStyle = ['#c8583a', '#e8a83a', '#8a3a2a', '#d8c8a8'][(r + c) % 4];
          ctx.beginPath(); ctx.ellipse(14 + c * 25, r * 42 + 26, 9, 12, 0, 0, TAU); ctx.fill();
        }
      }
    });
    // the grain bins, lettered
    paint('hac_bins', function (ctx) {
      ctx.fillStyle = '#8a6a4a'; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = '#6a4a2a'; for (var p = 0; p < 8; p++) ctx.fillRect(0, p * 16, 128, 2);
      ctx.fillStyle = '#f2e8d0'; ctx.font = 'bold 20px Georgia, serif'; ctx.textAlign = 'center';
      ctx.fillText('MAIZ', 64, 48); ctx.fillText('FRIJOL', 64, 96);
    });
    // the company store's shelves: tins, bottles, bolts of cloth
    paint('hac_shelves', function (ctx) {
      ctx.fillStyle = '#5a3a22'; ctx.fillRect(0, 0, 128, 128);
      for (var r = 0; r < 4; r++) {
        ctx.fillStyle = '#7a5434'; ctx.fillRect(0, r * 32 + 28, 128, 4);
        for (var c = 0; c < 8; c++) {
          ctx.fillStyle = ['#c8a83a', '#2a6a4a', '#c83a2a', '#e8e0c8', '#2a4a8a'][(r * 3 + c) % 5];
          var h = 12 + ((r + c) % 3) * 4;
          ctx.fillRect(4 + c * 15, r * 32 + 28 - h, 11, h);
        }
      }
    });
    // folded linen
    paint('hac_linen', function (ctx) {
      ctx.fillStyle = '#6a4428'; ctx.fillRect(0, 0, 128, 128);
      for (var r = 0; r < 4; r++) for (var c = 0; c < 3; c++) {
        for (var k = 0; k < 4; k++) {
          ctx.fillStyle = ['#f2f0ea', '#e8e0d0', '#f8f4ec', '#d8e0e8'][k];
          ctx.fillRect(6 + c * 41, r * 32 + 6 + k * 5, 36, 5);
        }
      }
    });
    // bolts of cloth
    paint('hac_bolts', function (ctx) {
      ctx.fillStyle = '#6a4428'; ctx.fillRect(0, 0, 128, 128);
      for (var r = 0; r < 3; r++) for (var c = 0; c < 4; c++) {
        ctx.fillStyle = PICADO[(r * 4 + c) % PICADO.length];
        ctx.fillRect(4 + c * 31, r * 42 + 6, 27, 34);
        ctx.fillStyle = 'rgba(0,0,0,0.2)'; ctx.fillRect(4 + c * 31, r * 42 + 30, 27, 3);
      }
    });
    // a headstone: a cross, Q.E.P.D., a name, a year
    paint('hac_grave', function (ctx) {
      ctx.fillStyle = '#c8c0b0'; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = '#5a5248'; ctx.fillRect(58, 10, 12, 36); ctx.fillRect(46, 20, 36, 10);
      ctx.font = 'bold 16px Georgia, serif'; ctx.textAlign = 'center'; ctx.fillText('Q.E.P.D.', 64, 72);
      ctx.font = '12px Georgia, serif'; ctx.fillText('1821 - 1879', 64, 96);
      ctx.fillStyle = MARIGOLD; ctx.beginPath(); ctx.arc(20, 116, 8, 0, TAU); ctx.arc(108, 116, 8, 0, TAU); ctx.fill();
    });
    // a skull in its niche in the ossuary wall
    paint('hac_niche', function (ctx) {
      ctx.fillStyle = '#1a1410'; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = '#3a3028'; ctx.beginPath(); ctx.moveTo(14, 128); ctx.lineTo(14, 44); ctx.arc(64, 44, 50, Math.PI, 0); ctx.lineTo(114, 128); ctx.fill();
      skull(ctx, 64, 74, 26, false);
    });
    // the tahona's ring of crushed agave
    paint('hac_track', function (ctx) {
      ctx.fillStyle = '#8a7a5a'; ctx.fillRect(0, 0, 128, 128);
      ctx.strokeStyle = '#c8a860'; ctx.lineWidth = 22; ctx.beginPath(); ctx.arc(64, 64, 38, 0, TAU); ctx.stroke();
      ctx.strokeStyle = '#e8c878'; ctx.lineWidth = 1.5;
      for (var i = 0; i < 60; i++) {
        var a = i * TAU / 60, r = 30 + (i % 5) * 4;
        ctx.beginPath(); ctx.moveTo(64 + Math.cos(a) * r, 64 + Math.sin(a) * r);
        ctx.lineTo(64 + Math.cos(a + 0.12) * (r + 3), 64 + Math.sin(a + 0.12) * (r + 3)); ctx.stroke();
      }
    });
    // a sugar skull
    paint('hac_sugarskull', function (ctx) {
      ctx.fillStyle = '#f2f0ea'; ctx.fillRect(0, 0, 128, 128);
      skull(ctx, 64, 66, 44, true);
      ctx.fillStyle = PINK; ctx.font = 'bold 14px Georgia, serif'; ctx.textAlign = 'center'; ctx.fillText('ROSA', 64, 20);
    });
  }

  // ================================================================ rigs
  var Rigs = global.Rigs, W = global.WdRig;
  if (Rigs && W) {
    var frame = Rigs.frame, child = Rigs.child;
    var person = W.person, dist = W.dist, mix = W.mix, pose = W.pose, grip = W.grip;
    var HATS = W.HATS, WEAR = W.WEAR, PROPS = W.PROPS;
    var Z0 = frame([0, 0, 0], 0, 1);
    function viewer(ctx) { return ctx.viewer ? ctx.viewer() : null; }
    function viewerNear(ctx, p, r) {
      var v = viewer(ctx);
      return !!(v && v.eye && dist(v.eye, p) < r);
    }
    // the masquerade: 1 while the band strikes up, 2 while the masks are on
    function fiesta(ctx) {
      var tw = ctx.twist ? ctx.twist() : null;
      if (!tw || tw.kind !== 'masks') return 0;
      return tw.on ? 2 : (tw.warn ? 1 : 0);
    }
    function looking(ctx, q, cone) {
      var v = viewer(ctx);
      if (!v || !v.eye || !v.dir) return true;
      var dx = q[0] - v.eye[0], dy = q[1] - v.eye[1], dz = q[2] - v.eye[2];
      var d = Math.sqrt(dx * dx + dy * dy + dz * dz);
      if (d > 90) return false;
      return (dx * v.dir[0] + dy * v.dir[1] + dz * v.dir[2]) / Math.max(d, 0.01) > (cone || 0.5);
    }
    function nearest(ctx, p, r) {
      var best = null, bd = r;
      (ctx.players ? ctx.players() : []).forEach(function (pl) {
        var d = dist(pl.pos, p);
        if (d < bd) { bd = d; best = pl; }
      });
      return best;
    }
    function along(path, u) {
      u = Math.max(0, Math.min(1, u));
      var total = 0, i, lens = [];
      for (i = 1; i < path.length; i++) {
        var l = Math.hypot(path[i][0] - path[i - 1][0], path[i][2] - path[i - 1][2]);
        lens.push(l); total += l;
      }
      var d = u * total;
      for (i = 1; i < path.length; i++) {
        if (d <= lens[i - 1] || i === path.length - 1) {
          var k = lens[i - 1] > 0 ? Math.min(1, d / lens[i - 1]) : 0;
          var a = path[i - 1], b = path[i];
          return [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k,
                  Math.atan2(b[0] - a[0], b[2] - a[2])];
        }
        d -= lens[i - 1];
      }
      return [path[0][0], path[0][1], path[0][2], 0];
    }
    function pathLength(path) {
      var total = 0;
      for (var i = 1; i < path.length; i++) total += Math.hypot(path[i][0] - path[i - 1][0], path[i][2] - path[i - 1][2]);
      return total;
    }
    function wrap(a) { while (a > Math.PI) a -= TAU; while (a < -Math.PI) a += TAU; return a; }
    // the mariachis: the charro's black felt sombrero with its silver, and
    // the big red bow at the throat
    var CHARRO = { hat: HATS.sombrero, hatColour: '#1a1a1e', band: '#d8d8e0', trimMetal: true,
                   wear: [WEAR.bowtie('#c82a3a')] };
    var STRAW = { hat: HATS.sombrero, hatColour: '#d8c898', band: '#8a6a3a' };
    /* A guitar (Mannequin's), or the guitarron -- the same held bigger. */
    function guitarron(pen, fr, colour) {
      var G = child(fr.trunk, [-0.5, 0.8, 1.1], 0, -0.25, 0.05);
      pen.part(G, 'cyl', [-0.35, -0.1, -0.05], [2.3, 0.7, 2.3], colour, { rx: Math.PI / 2 });
      pen.part(G, 'cyl', [0.7, 0, -0.05], [1.7, 0.66, 1.7], colour, { rx: Math.PI / 2 });
      if (pen.near) pen.part(G, 'cyl', [0.15, -0.05, 0.3], [0.6, 0.02, 0.6], '#2a1a12', { rx: Math.PI / 2 });
    }

    /* The patio's fountain: water spilling from the top bowl, the spout. */
    Rigs.register('hacienda_fountain', function (spec, ctx) {
      var p = spec.p, basin = spec.basin, burbled = -99;
      return {
        radius: 70,
        draw: function (pen, t) {
          var n = pen.near ? 8 : 3;
          for (var j = 0; j < 10; j++) {
            var a = j * TAU / 10;
            for (var k = 0; k < n; k++) {
              var u = (t * 0.8 + k / n + j * 0.11) % 1;
              var r = 2.1 + u * 0.4;
              var y = p[1] - 1.9 - u * u * 3.2;
              if (y < basin) continue;
              pen.part(Z0, 'sph', [p[0] + Math.cos(a) * r, y, p[2] + Math.sin(a) * r], [0.22, 0.4, 0.22], '#cfe8ff', { a: 0.7, m: 'glass' });
            }
          }
          for (var s = 0; s < (pen.near ? 6 : 2); s++) {
            var v = (t * 1.1 + s / 6) % 1;
            pen.part(Z0, 'sph', [p[0] + Math.sin(s * 2.3) * 0.3 * v, p[1] + 0.2 + 1.6 * Math.sin(v * Math.PI), p[2] + Math.cos(s * 1.7) * 0.3 * v],
                     [0.26, 0.36, 0.26], '#e8f6ff', { a: 0.75, m: 'glass' });
          }
          pen.part(Z0, 'cyl', [p[0], p[1] - 2.2, p[2]], [3.8, 0.06, 3.8], '#9ad0f0', { a: 0.6, m: 'glass' });
          if (ctx.sound && t - burbled > 3.2 && viewerNear(ctx, p, 20)) { burbled = t; ctx.sound('wd_hac_water', p, 0.35); }
        }
      };
    });

    /* The mariachis along the arcade in their charro suits: violins, a
       trumpet, the vihuela and the big guitarron.  When the masquerade
       comes, they strike up -- and play twice as fast. */
    Rigs.register('hacienda_mariachi', function (spec, ctx) {
      var n = spec.n || 5, gap = spec.gap || 2.6, played = -99;
      var kit = ['violin', 'trumpet', 'guitarron', 'vihuela', 'violin'];
      return {
        radius: 80,
        draw: function (pen, t) {
          var f0 = frame(spec.p, spec.yaw || 0, 1);
          var hot = fiesta(ctx);
          var tempo = hot ? 2.0 : 1.0;
          for (var i = 0; i < n; i++) {
            var off = (i - (n - 1) / 2) * gap;
            var ph = t * tempo + i * 1.3;
            var sway = Math.sin(ph * 2) * (hot ? 0.12 : 0.05);
            var f = child(f0, [off, 0, 0], 0, sway, 0);
            var k = kit[i % kit.length], inst = null, o;
            if (k === 'violin' || k === 'trumpet') {
              inst = W.play(k, ph, i, { solo: k === 'trumpet' && (hot || (t % 16) < 5) });
              o = inst.o;
            } else {
              o = { play: 'guitar', playColour: k === 'guitarron' ? '#a8642a' : '#c8843a' };
            }
            // the weight going from foot to foot in time
            o = mix(o, CHARRO, { t: t, seed: i, ll: Math.sin(ph * 4) * (hot ? 0.12 : 0.04), rl: -Math.sin(ph * 4) * (hot ? 0.12 : 0.04),
                                 bob: hot ? Math.max(0, Math.sin(ph * 8)) * 0.12 : 0 });
            var fr = person(pen, f, o);
            if (!fr) continue;
            if (inst && inst.draw) inst.draw(pen, fr);
            if (k === 'guitarron') guitarron(pen, fr, '#a8642a');
            // in the fiesta a marigold in every hatband
            if (hot && pen.near) pen.part(fr.top, 'sph', [0.82, 0.18, 0.2], [0.5, 0.42, 0.5], MARIGOLD);
          }
          var gapT = hot ? 3.2 : 6.5;
          if (ctx.sound && t - played > gapT && viewerNear(ctx, spec.p, hot ? 140 : 46)) {
            played = t; ctx.sound(hot ? 'wd_hac_mariachi' : 'wd_hac_guitar', spec.p, hot ? 0.9 : 0.5);
          }
        }
      };
    });

    /* La Catrina: a skeleton lady in a long gown and a hat heaped with
       flowers, strolling, pausing to fan herself. */
    Rigs.register('hacienda_catrina', function (spec, ctx) {
      var path = spec.path || [spec.p, spec.p], len = Math.max(1, pathLength(path)), seed = spec.seed || 0;
      var dress = spec.dress || '#7a1a3a';
      // somebody dressed as La Catrina: her great hat heaped with flowers,
      // a boa of the gown's colour, a fan
      var LOOK = { hat: HATS.catrina, hatColour: '#2a1a2a', band: '#3a1a5a', kit: [{ k: 'scarf', c: dress }] };
      var steps = W.strider(len, 0.42);
      function heading(d) {
        var a = along(path, (d - 1.4) / len), b = along(path, (d + 1.4) / len);
        return Math.atan2(b[0] - a[0], b[2] - a[2]);
      }
      return {
        radius: 70,
        at: spec.p,
        draw: function (pen, t) {
          // along her path and back, a pause at each end to turn round
          var cycle = (len / 1.6) * 2 + 8;
          var c = ((t + seed * 11) % cycle) / cycle, u, pause = false, turnK = 0;
          if (c < 0.45) u = c / 0.45;
          else if (c < 0.5) { u = 1; pause = true; turnK = (c - 0.45) / 0.05; }
          else if (c < 0.95) u = 1 - (c - 0.5) / 0.45;
          else { u = 0; pause = true; turnK = (c - 0.95) / 0.05; }
          var back = c >= 0.5 && c < 0.95;
          var q = along(path, u), d = u * len;
          var yaw = heading(d) + (back ? Math.PI : 0);
          if (pause) yaw = heading(d) + (u > 0.5 ? 0 : Math.PI) + Math.PI * W.smooth((turnK - 0.25) / 0.5);
          var hot = fiesta(ctx);
          var f = frame([q[0], q[1], q[2]], yaw, 1);
          var fan = pause || hot;
          var walked = back ? len - d : d;
          var o = mix(pause ? pose('idle', t, seed) : steps(walked), LOOK, { t: t, seed: seed, nod: -0.05,
                      holdL: PROPS.fan, holdColourL: '#1a1a1a' });
          if (fan) {
            // the fan going at her face
            o.aimL = [0.55 + Math.sin(t * 9) * 0.12, 2.5, 1.0]; o.tipL = 0.6;
          } else {
            o.la = (o.la || 0) * 0.5;
          }
          if (hot) { o.twist = Math.sin(t * 2.4) * 0.35; o.turn = Math.sin(t * 2.4) * 0.3; }
          person(pen, f, o);
        }
      };
    });

    /* The ofrenda: an arch of marigolds over the altar, the copal smoking --
       and the great sugar skull on its top tier, whose sockets follow
       whoever comes near. */
    Rigs.register('hacienda_ofrenda', function (spec, ctx) {
      var p = spec.p, look = { yaw: 0 };
      var top = [p[0], p[1] + 6.4, p[2] + 0.5];
      return {
        radius: 50,
        update: function (dt) {
          var pl = nearest(ctx, top, 16), want = 0;
          if (pl) want = Math.max(-1.0, Math.min(1.0, Math.atan2(pl.pos[0] - top[0], pl.pos[2] - top[2])));
          look.yaw += (want - look.yaw) * Math.min(1, dt * 1.8);
        },
        draw: function (pen, t) {
          // the arch
          for (var k = 0; k <= 16; k++) {
            var a = Math.PI * k / 16;
            var x = p[0] - Math.cos(a) * 8.6, y = p[1] + 1.6 + Math.sin(a) * 8.2;
            pen.part(Z0, 'sph', [x, y, p[2] + 4.2], [1.1, 1.1, 1.1], k % 3 ? MARIGOLD : PINK);
          }
          [-8.6, 8.6].forEach(function (dx) {
            pen.part(Z0, 'box', [p[0] + dx, p[1] + 0.8 + 0.8, p[2] + 4.2], [0.3, 1.6, 0.3], '#5a3a24');
          });
          // the skull on the top tier, its gaze
          var f = frame(top, look.yaw, 1);
          pen.part(f, 'box', [0, 0.9, 0], [1.6, 1.4, 1.4], BONE);
          pen.part(f, 'box', [0, 0.3, 0.1], [1.1, 0.5, 1.1], BONE);
          var glow = 0.6 + 0.4 * Math.sin(t * 2);
          [-0.38, 0.38].forEach(function (dx) {
            pen.part(f, 'box', [dx, 1.0, 0.71], [0.42, 0.42, 0.04], INK);
            pen.part(f, 'box', [dx, 1.0, 0.73], [0.14, 0.14, 0.04], fiesta(ctx) ? '#ff4a2a' : '#ffb84a', { m: 'neon', a: glow });
          });
          pen.part(f, 'box', [0, 1.62, 0.71], [0.3, 0.3, 0.04], PINK);
          pen.part(f, 'box', [0, 0.36, 0.56], [0.9, 0.08, 0.04], INK);
          // copal smoke from the incense burner
          for (var s = 0; s < (pen.near ? 6 : 2); s++) {
            var v = (t * 0.25 + s / 6) % 1;
            pen.part(Z0, 'sph', [p[0] - 6 + Math.sin(t + s) * 0.6 * v, p[1] + 1.8 + v * 6, p[2] + 3.0], [0.8 + v * 1.6, 0.8 + v * 1.6, 0.8 + v * 1.6],
                     '#e8e0e8', { a: 0.3 * (1 - v) });
          }
        }
      };
    });

    /* The souls coming home: little lights drifting along the marigold path
       from the cemetery to the ofrenda. */
    Rigs.register('hacienda_souls', function (spec, ctx) {
      var path = spec.path || [spec.p, spec.p], len = Math.max(1, pathLength(path));
      return {
        radius: 120,
        at: spec.p,
        draw: function (pen, t) {
          var n = fiesta(ctx) ? 9 : 5;
          for (var i = 0; i < n; i++) {
            var u = ((t * 2.2 / len) + i / n) % 1;
            var q = along(path, u);
            var bob = Math.sin(t * 2 + i * 1.7) * 0.6;
            var fade = Math.min(1, u * 8, (1 - u) * 8);
            pen.part(Z0, 'sph', [q[0] + Math.sin(t + i) * 0.5, q[1] + 1.4 + bob, q[2] + Math.cos(t * 0.8 + i) * 0.5], [0.5, 0.5, 0.5],
                     '#fff0c0', { m: 'neon', a: 0.85 * fade });
            if (pen.near) pen.part(Z0, 'sph', [q[0], q[1] + 1.4 + bob, q[2]], [1.6, 1.6, 1.6], MARIGOLD, { m: 'neon', a: 0.15 * fade });
          }
        }
      };
    });

    /* The chapel's bells in the openings of the gable: they swing when the
       band strikes up, and toll the hour. */
    Rigs.register('hacienda_bells', function (spec, ctx) {
      var pts = spec.pts || [spec.p], sw = pts.map(function () { return { a: 0, v: 0 }; }), tolled = -99, last = -99;
      return {
        radius: 160,
        update: function (dt) {
          var now = (global.performance ? global.performance.now() : Date.now()) / 1000;
          var drive = fiesta(ctx) === 1 || (now % 90) < 6;
          sw.forEach(function (s, i) {
            s.v += (-s.a * 5 - s.v * (drive ? 0.15 : 1.2)) * dt + (drive ? Math.cos(s.a * 2) * dt * (3.0 + i * 0.4) * Math.sign(s.v || 1) : 0);
            s.a = Math.max(-1.0, Math.min(1.0, s.a + s.v * dt));
          });
          if (drive && now - last > 1.2) {
            last = now;
            if (ctx.sound && viewerNear(ctx, pts[0], 220)) ctx.sound('wd_hac_bell', pts[0], 0.8);
          }
          tolled = drive ? now : tolled;
        },
        draw: function (pen, t) {
          pts.forEach(function (q, i) {
            var f = frame(q, 0, i === 2 ? 0.8 : 1);
            pen.part(f, 'box', [0, 0.4, 0], [3.6, 0.4, 0.5], '#3a2a1a');
            var b = child(f, [0, 0.2, 0], sw[i].a, 0, 0);
            pen.part(b, 'cyl', [0, -0.5, 0], [1.0, 0.6, 1.0], '#7a5a2a', { m: 'metal' });
            pen.part(b, 'cone', [0, -1.8, 0], [2.6, 2.4, 2.6], '#a8782a', { m: 'metal' });
            pen.part(b, 'cyl', [0, -3.0, 0], [3.0, 0.4, 3.0], '#a8782a', { m: 'metal' });
            pen.part(child(b, [0, -1.0, 0], -sw[i].a * 0.6, 0, 0), 'sph', [0, -1.7, 0], [0.5, 0.5, 0.5], '#4a3a2a', { m: 'metal' });
          });
        }
      };
    });

    /* The tahona: the great stone wheel rolling round the pit on its pole,
       the mule pulling, the tahonero walking behind with his switch. */
    Rigs.register('hacienda_tahona', function (spec, ctx) {
      var p = spec.p, r = spec.r || 3.6, ground = -99;
      var MULE = '#5a4a3a';
      return {
        radius: 80,
        draw: function (pen, t) {
          var a = t * 0.35;
          var wc = [p[0] + Math.sin(a) * r, p[1] + 2.4, p[2] + Math.cos(a) * r];
          var hub = frame([p[0], p[1] + 2.4, p[2]], a, 1);
          pen.part(hub, 'box', [0, 0, r + 1.8], [0.4, 0.4, 2 * r + 4.0], '#5a3a24');
          var wf = child(frame(wc, a + Math.PI / 2, 1), [0, 0, 0], 0, 0, 0);
          pen.part(child(wf, [0, 0, 0], -a * r / 2.4, 0, 0), 'cyl', [0, 0, 0], [4.8, 1.4, 4.8], '#8a8478', { rz: Math.PI / 2 });
          // the mule, out at the pole's end, and the man behind
          var mr = r + 3.4;
          var mq = [p[0] + Math.sin(a) * mr, p[1], p[2] + Math.cos(a) * mr];
          var mf = frame(mq, a + Math.PI / 2, 1);
          var step = Math.sin(t * 5);
          pen.part(mf, 'box', [0, 3.0, 0], [1.6, 1.8, 3.8], MULE);
          pen.part(child(mf, [0, 3.6, 1.8], -0.6, 0, 0), 'box', [0, 0.9, 0.2], [0.9, 2.0, 0.9], MULE);
          pen.part(child(mf, [0, 4.8, 2.2], 0.4 + Math.sin(t * 2.5) * 0.1, 0, 0), 'box', [0, 0, 0.6], [0.8, 0.8, 1.8], MULE);
          [-0.4, 0.4].forEach(function (ex) { pen.part(child(mf, [ex, 5.6, 2.0], 0, 0, ex * 0.6), 'box', [0, 0.5, 0], [0.2, 1.1, 0.4], MULE); });
          [[-0.55, 1.2], [0.55, 1.2], [-0.55, -1.3], [0.55, -1.3]].forEach(function (lg, i) {
            pen.part(child(mf, [lg[0], 2.2, lg[1]], step * (i % 2 ? 0.4 : -0.4), 0, 0), 'box', [0, -1.1, 0], [0.4, 2.2, 0.4], '#4a3a2a');
          });
          pen.part(child(mf, [0, 3.4, -1.9], 0.4 + Math.sin(t * 3) * 0.2, 0, 0), 'box', [0, -0.9, 0], [0.2, 1.8, 0.2], '#2a2018');
          // the tahonero walking round behind the mule, the switch raised now
          // and then (his stride matched to the ground: 0.35 rad/s at 7 out)
          var wq = [p[0] + Math.sin(a - 0.5) * mr, p[1], p[2] + Math.cos(a - 0.5) * mr];
          var flick = Math.max(0, Math.sin(t * 0.9)) > 0.8;
          var wo = mix(W.pose('walk', a * mr / 1.9 * Math.PI, 0.42), STRAW, { t: t, kit: [{ k: 'neckerchief', c: '#b82a2a' }],
                       hold: PROPS.switch_, turn: -0.35 });
          wo.ra = flick ? -1.6 + Math.sin(t * 9) * 0.25 : -0.5;
          person(pen, frame(wq, a - 0.5 + Math.PI / 2, 1), wo);
          if (ctx.sound && t - ground > 2.6 && viewerNear(ctx, p, 26)) { ground = t; ctx.sound('wd_hac_grind', p, 0.35); }
        }
      };
    });

    /* A copper still on its furnace: the fire glowing under it, steam from
       the swan neck, tequila dripping from the worm into a jar. */
    Rigs.register('hacienda_still', function (spec, ctx) {
      var p = spec.p, seed = spec.seed || 0;
      return {
        radius: 60,
        draw: function (pen, t) {
          var fl = 0.7 + 0.3 * Math.sin(t * 9 + seed) * Math.sin(t * 5.3 + seed * 2);
          pen.part(Z0, 'box', [p[0], p[1] + 1.0, p[2] + 2.25], [1.6, 1.2, 0.1], '#ff8a2a', { m: 'neon', a: fl });
          var neck = frame([p[0], p[1] + 8.6, p[2]], 0, 1);
          pen.part(child(neck, [0, 0, 0], 0, 0, -1.0), 'cyl', [0, 1.4, 0], [0.5, 2.8, 0.5], '#c87a3a', { m: 'metal' });
          pen.part(Z0, 'cyl', [p[0] + 2.4, p[1] + 7.0, p[2] - 3.6], [0.4, 3.4, 0.4], '#c87a3a', { m: 'metal', rz: 0.6 });
          var d = (t * 1.3 + seed * 0.3) % 1;
          pen.part(Z0, 'sph', [p[0] + 2.8, p[1] + 4.2 - d * 2.0, p[2] - 3.0], [0.2, 0.3, 0.2], '#f2e8c8', { m: 'glass', a: 0.9 });
          for (var s = 0; s < (pen.near ? 5 : 2); s++) {
            var v = (t * 0.35 + s / 5 + seed * 0.2) % 1;
            pen.part(Z0, 'sph', [p[0] - 1.6 + Math.sin(t + s) * 0.4 * v, p[1] + 9.6 + v * 4.0, p[2]], [0.8 + v * 1.5, 0.8 + v * 1.5, 0.8 + v * 1.5],
                     '#e8e8f0', { a: 0.35 * (1 - v) });
          }
        }
      };
    });

    /* The earth oven's mouth: the agave roasting on the coals within. */
    Rigs.register('hacienda_oven', function (spec, ctx) {
      var p = spec.p, seed = spec.seed || 0, crackled = -99;
      return {
        radius: 60,
        draw: function (pen, t) {
          var fl = 0.65 + 0.35 * Math.sin(t * 8 + seed) * Math.sin(t * 3.1 + seed);
          pen.part(Z0, 'box', [p[0], p[1] + 1.3, p[2] - 0.56], [2.2, 1.8, 0.1], '#ff6a1a', { m: 'neon', a: fl });
          pen.part(Z0, 'box', [p[0], p[1] + 1.0, p[2] - 0.6], [1.4, 1.0, 0.1], '#ffd23a', { m: 'neon', a: fl });
          for (var k = 0; k < (pen.near ? 6 : 2); k++) {
            var u = (t * 0.6 + k / 6 + seed * 0.3) % 1;
            pen.part(Z0, 'sph', [p[0] + Math.sin(k * 2.1 + t) * 1.0, p[1] + 2.4 + u * 5.0, p[2] - 0.9 - u * 0.6], [0.18, 0.18, 0.18], '#ffb84a',
                     { m: 'neon', a: 1 - u });
          }
          if (ctx.sound && t - crackled > 2.0 && viewerNear(ctx, p, 18)) { crackled = t; ctx.sound('wd_hac_crackle', p, 0.4); }
        }
      };
    });

    function horse(pen, f, t, seed, graze, walking, coat) {
      var nod = Math.sin(t * 1.3 + seed) * 0.15 + (graze ? 1.0 : 0);
      var step = walking ? Math.sin(t * 5 + seed) : 0;
      pen.part(f, 'box', [0, 4.2, 0], [2.0, 2.2, 5.0], coat);
      var neck = child(f, [0, 5.0, 2.2], -0.7 + nod, Math.sin(t * 0.7 + seed) * 0.3, 0);
      pen.part(neck, 'box', [0, 1.1, 0.3], [1.0, 2.6, 1.2], coat);
      pen.part(neck, 'box', [0, 2.3, 1.2], [0.9, 0.9, 2.2], coat);
      pen.part(neck, 'box', [0, 1.4, -0.35], [0.3, 2.6, 0.5], '#2a1a12');
      [-0.3, 0.3].forEach(function (ex) { pen.part(neck, 'box', [ex, 3.0, 0.4], [0.2, 0.6, 0.3], coat); });
      [[-0.65, 1.8], [0.65, 1.8], [-0.65, -1.9], [0.65, -1.9]].forEach(function (lg, i) {
        pen.part(child(f, [lg[0], 3.2, lg[1]], step * (i % 2 ? 0.45 : -0.45), 0, 0), 'box', [0, -1.6, 0], [0.5, 3.2, 0.5], coat);
      });
      pen.part(child(f, [0, 4.8, -2.5], 0.5, Math.sin(t * 2.2 + seed) * 0.5, 0), 'box', [0, -1.2, -0.2], [0.35, 2.4, 0.35], '#2a1a12');
    }
    /* Horses: heads over their stall doors, or loose in the corral. */
    Rigs.register('hacienda_horses', function (spec, ctx) {
      var pts = spec.pts || [spec.p], seed = spec.seed || 0, neighed = -99;
      var coats = ['#6a3a1a', '#2a2018', '#a87a4a', '#e8e0d0', '#4a3a2a'];
      var herd = pts.map(function (q, i) { return { x: q[0], z: q[2], tx: q[0], tz: q[2], yaw: i, wait: i * 2, walking: false }; });
      var box = spec.box;
      return {
        radius: 90,
        at: spec.p,
        update: function (dt) {
          if (spec.mode !== 'corral' || !box) return;
          herd.forEach(function (h, i) {
            var dx = h.tx - h.x, dz = h.tz - h.z, d = Math.hypot(dx, dz);
            if (h.wait > 0) { h.wait -= dt; h.walking = false; return; }
            if (d < 0.5) {
              h.wait = 4 + ((i * 7 + seed) % 5);
              h.tx = box[0] + 3 + Math.random() * (box[1] - box[0] - 6);
              h.tz = box[2] + 3 + Math.random() * (box[3] - box[2] - 6);
              return;
            }
            h.walking = true;
            h.yaw += wrap(Math.atan2(dx, dz) - h.yaw) * Math.min(1, dt * 2);
            h.x += Math.sin(h.yaw) * dt * 2.2;
            h.z += Math.cos(h.yaw) * dt * 2.2;
          });
        },
        draw: function (pen, t) {
          herd.forEach(function (h, i) {
            var y = pts[i][1];
            var stall = spec.mode !== 'corral';
            var f = frame([h.x, y, h.z], stall ? (spec.face || 0) : h.yaw, 1);
            horse(pen, f, t, seed + i * 1.9, !stall && !h.walking && Math.sin(t * 0.3 + i) > 0, h.walking, coats[(i + seed) % coats.length]);
          });
          if (ctx.sound && t - neighed > 14 && viewerNear(ctx, pts[0], 30)) { neighed = t; ctx.sound('wd_hac_horse', pts[0], 0.5); }
        }
      };
    });

    /* The windmill over the corral's tank, its wheel of blades in the wind. */
    Rigs.register('hacienda_windmill', function (spec) {
      return {
        radius: 120,
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw || 0, 1);
          var hub = child(f, [0, 2.0, 1.0], 0, 0, t * 1.4);
          for (var k = 0; k < 12; k++) {
            pen.part(child(hub, [0, 0, 0], 0, 0, k * TAU / 12), 'box', [0, 2.2, 0], [0.5, 3.4, 0.08], '#c8c8c0', { m: 'metal' });
          }
          pen.part(hub, 'cyl', [0, 0, 0], [0.8, 0.4, 0.8], '#5a5a60', { m: 'metal', rx: Math.PI / 2 });
          pen.part(f, 'box', [0, 2.0, -1.8], [0.2, 0.2, 4.0], '#5a5a60', { m: 'metal' });
          pen.part(f, 'box', [0, 2.4, -3.8], [0.1, 2.2, 2.4], '#c82a1a');
          pen.part(f, 'box', [0, -0.6 + Math.sin(t * 1.4) * 0.4, 0], [0.2, 2.4, 0.2], '#5a5a60', { m: 'metal' });
        }
      };
    });

    /* The castillo: the fireworks tower.  Every so often a fuse runs up it,
       the pinwheels on each tier spin out showers of sparks, and its crown
       spins off into the sky. */
    Rigs.register('hacienda_castillo', function (spec, ctx) {
      var p = spec.p, h = spec.h || 24, banged = -99;
      return {
        radius: 220,
        at: [p[0], p[1] + h / 2, p[2]],
        draw: function (pen, t) {
          var cycle = fiesta(ctx) ? 18 : 36;
          var c = t % cycle;
          for (var tier = 0; tier < 3; tier++) {
            var y = p[1] + 6 + tier * 6;
            var lit = c > tier * 2.0 && c < 10 + tier;
            [-1, 1].forEach(function (side) {
              var wf = frame([p[0] + side * 2.4, y, p[2]], 0, 1);
              var spin = child(wf, [0, 0, 0], 0, 0, (lit ? t * 9 : 0) * side);
              for (var k = 0; k < 6; k++) {
                pen.part(child(spin, [0, 0, 0], 0, 0, k * TAU / 6), 'box', [0, 1.0, 0], [0.16, 2.0, 0.16], '#8a6a3a');
              }
              if (lit) {
                for (var s = 0; s < (pen.near ? 10 : 5); s++) {
                  var u = (t * 2 + s / 10) % 1, a = t * 9 * side + s * 0.63;
                  pen.part(Z0, 'sph', [p[0] + side * 2.4 + Math.cos(a) * (2 + u * 4), y + Math.sin(a) * (2 + u * 4) - u * u * 2, p[2]],
                           [0.3, 0.3, 0.3], PICADO[(s + tier) % PICADO.length], { m: 'neon', a: 1 - u });
                }
              }
            });
          }
          // the crown flies off at the end
          if (c > 9 && c < 15) {
            var k2 = (c - 9) / 6;
            var cy = p[1] + h + k2 * 50;
            var cf = frame([p[0], cy, p[2]], t * 12, 1);
            for (var j = 0; j < 8; j++) pen.part(child(cf, [0, 0, 0], 0, j * TAU / 8, 0), 'box', [0, 0, 1.2], [0.2, 0.2, 2.4], '#ffd23a', { m: 'neon' });
            if (ctx.sound && t - banged > cycle - 2 && viewerNear(ctx, p, 260)) { banged = t; ctx.sound('wd_hac_rocket', [p[0], cy, p[2]], 0.6); }
          }
        }
      };
    });

    /* Rockets from the far fields, bursting over the hacienda. */
    Rigs.register('hacienda_rockets', function (spec, ctx) {
      var p = spec.p, span = spec.span || 100, popped = {};
      return {
        radius: 600,
        at: [p[0], p[1] + 60, p[2]],
        draw: function (pen, t) {
          var n = fiesta(ctx) ? 4 : 2;
          for (var i = 0; i < n; i++) {
            var period = 7 + i * 2.3, ph = (t + i * 3.1) % period, id = Math.floor((t + i * 3.1) / period);
            var x = p[0] + (((id * 37 + i * 53) % 100) / 100 - 0.5) * span;
            var z = p[2] - 20 - ((id * 17 + i * 29) % 60);
            var colour = PICADO[(id + i) % PICADO.length];
            if (ph < 2.0) {
              var u = ph / 2.0;
              pen.part(Z0, 'sph', [x, p[1] + u * 70, z + u * 10], [0.6, 1.4, 0.6], '#fff0c0', { m: 'neon' });
            } else if (ph < 4.2) {
              var v = (ph - 2.0) / 2.2;
              var cy = p[1] + 70 - v * v * 8;
              for (var s = 0; s < 18; s++) {
                var a = s * TAU / 18, b = (s * 0.7) % Math.PI - Math.PI / 2;
                var rr = 4 + v * 14;
                pen.part(Z0, 'sph', [x + Math.cos(a) * Math.cos(b) * rr, cy + Math.sin(b) * rr, z + 10 + Math.sin(a) * Math.cos(b) * rr],
                         [0.9, 0.9, 0.9], colour, { m: 'neon', a: 1 - v });
              }
              var key = i + ':' + id;
              if (!popped[key] && ctx.sound) { popped[key] = true; ctx.sound('wd_hac_rocket', [x, cy, z], 0.5); }
            }
          }
        }
      };
    });

    /* A family's vigil at a grave: kneeling in their rebozos, praying. */
    Rigs.register('hacienda_vigil', function (spec, ctx) {
      var n = spec.n || 2, seed = spec.seed || 0;
      // a woman in her rebozo; a man with his sombrero off, in his hands
      function hatInHand(pen, h) {
        // held by its brim down at his side, on edge
        var g = child(h, [-0.2, -1.6, 0.1], 0, 0, Math.PI / 2);
        HATS.sombrero(pen, g, { hatColour: '#d8c898', band: '#8a6a3a' });
      }
      return {
        radius: 50,
        draw: function (pen, t) {
          var base = frame(spec.p, spec.yaw || 0, 1);
          for (var i = 0; i < n; i++) {
            // kneeling side by side at the grave's foot, the hands together
            var f = child(base, [(i - (n - 1) / 2) * 3.2, 0, 0], 0, (i - (n - 1) / 2) * -0.12, 0);
            var woman = (i + seed) % 2 === 0;
            var o = { t: t, ll: 0, rl: 0, lk: Math.PI / 2, rk: Math.PI / 2, bob: -0.49, lean: 0.08,
                      nod: 0.38 + Math.sin(t * 0.8 + i + seed) * 0.1,
                      aimL: [0.42, 1.42, 1.45], aimR: [-0.42, 1.42, 1.45] };
            if (woman) { o.hat = HATS.rebozo; o.hatColour = ['#3a2a4a', '#2a2a3a'][seed % 2]; }
            else {
              // his hat off, in his right hand at his side; his left hand
              // over his heart
              o.hold = hatInHand; o.kit = [{ k: 'neckerchief', c: '#b82a2a' }];
              o.aimR = null; o.ra = 0.05; o.rx = 0.3; o.aimL = [0.1, 1.35, 1.6];
            }
            person(pen, f, o);
          }
        }
      };
    });

    /* The Xolo, the hairless dog that guides the souls: he trots his round,
       and stops to sit and look at anyone who comes near. */
    Rigs.register('hacienda_xolo', function (spec, ctx) {
      var path = spec.path || [spec.p, spec.p], len = Math.max(1, pathLength(path));
      var st = { u: 0, dir: 1, sit: 0, yaw: 0 }, barked = -99;
      var DOG = '#3a3638';
      return {
        radius: 200,
        at: spec.p,
        update: function (dt) {
          var q = along(path, st.u);
          var pl = nearest(ctx, q, 7);
          if (pl) {
            st.sit = Math.min(1, st.sit + dt * 3);
            st.yaw += wrap(Math.atan2(pl.pos[0] - q[0], pl.pos[2] - q[2]) - st.yaw) * Math.min(1, dt * 4);
            return;
          }
          st.sit = Math.max(0, st.sit - dt * 3);
          if (st.sit > 0) return;
          st.u += st.dir * dt * 3.4 / len;
          if (st.u > 1) { st.u = 1; st.dir = -1; }
          if (st.u < 0) { st.u = 0; st.dir = 1; }
          st.yaw = q[3] + (st.dir < 0 ? Math.PI : 0);
        },
        draw: function (pen, t) {
          var q = along(path, st.u);
          var f = frame([q[0], q[1], q[2]], st.yaw, 1);
          var walk = st.sit > 0 ? 0 : Math.sin(t * 9);
          var sit = st.sit;
          var body = child(f, [0, 1.6 - sit * 0.3, 0], -sit * 0.6, 0, 0);
          pen.part(body, 'box', [0, 0, 0], [0.9, 0.9, 2.4], DOG);
          var head = child(body, [0, 0.7, 1.3], sit * 0.6 - 0.1, 0, 0);
          pen.part(head, 'box', [0, 0.2, 0.3], [0.7, 0.7, 0.9], DOG);
          pen.part(head, 'box', [0, 0.05, 0.85], [0.4, 0.35, 0.5], DOG);
          [-0.25, 0.25].forEach(function (ex) { pen.part(head, 'box', [ex, 0.85, 0.15], [0.18, 0.7, 0.3], DOG); });
          if (pen.near) [-0.18, 0.18].forEach(function (ex) { pen.part(head, 'box', [ex, 0.35, 0.76], [0.12, 0.1, 0.04], '#ffb84a', { m: 'neon' }); });
          [[-0.3, 0.9], [0.3, 0.9], [-0.3, -0.9], [0.3, -0.9]].forEach(function (lg, i) {
            pen.part(child(f, [lg[0], 1.2 - (i > 1 ? sit * 0.6 : 0), lg[1] * (i > 1 ? 1 - sit * 0.4 : 1)], walk * (i % 2 ? 0.6 : -0.6), 0, 0),
                     'box', [0, -0.6, 0], [0.25, 1.2, 0.25], DOG);
          });
          pen.part(child(body, [0, 0.3, -1.2], 0.6, Math.sin(t * (sit ? 12 : 4)) * 0.6, 0), 'box', [0, 0, -0.6], [0.15, 0.15, 1.3], DOG);
          if (sit > 0.9 && ctx.sound && t - barked > 9 && viewerNear(ctx, q, 12)) { barked = t; ctx.sound('wd_hac_bark', q, 0.4); }
        }
      };
    });

    /* The alebrije up in the hayloft: a winged jaguar painted every colour
       there is.  Look at it and it is papier-mache.  Look away... */
    Rigs.register('hacienda_alebrije', function (spec, ctx) {
      var st = { head: 0, wing: 0, want: 0, next: 0 };
      var SPOTS = ['#e83a8a', '#2ab8e8', '#3ac85a', '#f2d23a', '#8a3ad8'];
      return {
        radius: 60,
        update: function (dt) {
          var q = [spec.p[0], spec.p[1] + 2, spec.p[2]];
          if (looking(ctx, q, 0.6)) return;
          st.next -= dt;
          if (st.next < 0) { st.next = 1.5 + Math.random() * 2; st.want = (Math.random() - 0.5) * 2.2; }
          st.head += (st.want - st.head) * Math.min(1, dt * 3);
          st.wing = (st.wing + dt * 4) % TAU;
        },
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw || 0, 1);
          pen.part(f, 'box', [0, 1.6, 0], [1.6, 1.4, 3.6], '#f28a1a');
          for (var k = 0; k < 6; k++) pen.part(f, 'box', [k % 2 ? 0.81 : -0.81, 1.4 + (k % 3) * 0.3, -1.2 + k * 0.45], [0.04, 0.3, 0.3], SPOTS[k % 5]);
          [[-0.5, 1.2], [0.5, 1.2], [-0.5, -1.2], [0.5, -1.2]].forEach(function (lg) {
            pen.part(f, 'box', [lg[0], 0.5, lg[1]], [0.4, 1.0, 0.4], '#2ab8e8');
          });
          var head = child(f, [0, 2.4, 1.9], 0, st.head, 0);
          pen.part(head, 'box', [0, 0.2, 0.4], [1.3, 1.1, 1.1], '#f2d23a');
          pen.part(head, 'box', [0, -0.1, 1.0], [0.8, 0.5, 0.4], '#e83a8a');
          [-0.4, 0.4].forEach(function (ex) {
            pen.part(head, 'box', [ex, 0.45, 0.96], [0.24, 0.24, 0.04], '#3ac85a', { m: 'neon' });
            pen.part(head, 'cone', [ex, 1.0, 0.2], [0.4, 0.6, 0.4], '#8a3ad8');
          });
          var flap = Math.sin(st.wing) * 0.5;
          [-1, 1].forEach(function (side) {
            var w = child(f, [side * 0.8, 2.2, 0], 0, 0, side * (0.4 + flap));
            pen.part(w, 'box', [side * 1.6, 0, 0], [3.2, 0.12, 2.2], side < 0 ? '#2ab8e8' : '#8a3ad8');
            pen.part(w, 'box', [side * 2.4, 0.08, 0.2], [1.2, 0.08, 1.2], '#f2d23a');
          });
          pen.part(child(f, [0, 1.8, -1.8], 0.8, Math.sin(t * 2) * 0.4, 0), 'box', [0, 0, -1.2], [0.25, 0.25, 2.4], '#3ac85a');
        }
      };
    });

    /* The painted saint -- San Judas, patron of lost causes -- in the
       study's wall: come close and it swings in on the hidden stair. */
    Rigs.register('hacienda_secret', function (spec, ctx) {
      var w = spec.w || 5.4, st = { open: 0 }, creaked = 0;
      return {
        radius: 40,
        update: function (dt) {
          var want = nearest(ctx, spec.p, 7) ? 1 : 0;
          if (want && st.open < 0.05 && ctx.sound) ctx.sound('wd_hac_creak', spec.p, 0.6);
          st.open += (want - st.open) * Math.min(1, dt * 2.2);
        },
        draw: function (pen, t) {
          // the hinge on the panel's south edge; it swings in (-x)
          var hinge = frame([spec.p[0] + 0.3, spec.p[1], spec.p[2] + w / 2], 0, 1);
          var leaf = child(hinge, [0, 0, 0], 0, st.open * 1.45, 0);
          pen.part(leaf, 'box', [0, 3.8, -w / 2], [0.4, 7.6, w], '#5a3a22');
          pen.part(leaf, 'box', [0.22, 4.2, -w / 2], [0.06, 5.6, w - 1.2], '#f2e8d0', { dec: 'hac_saint' });
          pen.part(leaf, 'box', [0.24, 7.3, -w / 2], [0.06, 0.5, w], GOLD, { m: 'metal' });
          pen.part(leaf, 'box', [0.24, 0.6, -w / 2], [0.06, 0.5, w], GOLD, { m: 'metal' });
        }
      };
    });

    /* The cradle in the nursery, rocking -- with nobody there to rock it. */
    Rigs.register('hacienda_cradle', function (spec, ctx) {
      return {
        radius: 30,
        draw: function (pen, t) {
          var alone = !nearest(ctx, spec.p, 5);
          var rock = Math.sin(t * (alone ? 2.2 : 1.2)) * (alone ? 0.22 : 0.06);
          var f = child(frame(spec.p, spec.yaw || 0, 1), [0, 0, 0], 0, 0, rock);
          pen.part(f, 'box', [0, 1.4, 0], [2.4, 1.4, 3.6], '#8a5a3a');
          pen.part(f, 'box', [0, 2.15, 0], [2.0, 0.1, 3.2], '#f2e8e0');
          pen.part(f, 'box', [0, 0.25, 0], [3.0, 0.3, 0.4], '#5a3a24');
          pen.part(f, 'box', [0, 2.6, -1.7], [2.4, 1.2, 0.2], '#8a5a3a');
        }
      };
    });

    /* The carriage's horses in their harness, stamping; its lamps lit. */
    Rigs.register('hacienda_carriage', function (spec, ctx) {
      return {
        radius: 80,
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw || 0, 1);
          [-1.4, 1.4].forEach(function (dx, i) {
            horse(pen, child(f, [dx, 0, 7.6], 0, 0, 0), t, 3 + i * 2, false, Math.sin(t * 0.7 + i) > 0.9, ['#2a2018', '#6a3a1a'][i]);
          });
          pen.part(f, 'box', [0, 3.2, 5.0], [0.3, 0.3, 4.8], '#3a2a1a');
          [-2.6, 2.6].forEach(function (dx) {
            pen.part(f, 'box', [dx, 6.2, 4.1], [0.6, 0.8, 0.6], '#ffd890', { m: 'neon', a: 0.8 + 0.2 * Math.sin(t * 7 + dx) });
          });
        }
      };
    });

    /* The founder's sarcophagus: while nobody looks, its lid slides back,
       and bony fingers feel along the edge. */
    Rigs.register('hacienda_lid', function (spec, ctx) {
      var st = { open: 0 }, scraped = 0;
      return {
        radius: 40,
        update: function (dt) {
          var watched = looking(ctx, spec.p, 0.55) && viewerNear(ctx, spec.p, 30);
          var want = watched ? 0 : 1;
          var before = st.open;
          st.open += (want - st.open) * Math.min(1, dt * (watched ? 4 : 0.25));
          if (before < 0.02 && st.open >= 0.02 && ctx.sound) ctx.sound('wd_hac_creak', spec.p, 0.3);
        },
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw || 0, 1);
          pen.part(f, 'box', [0, 0.25, -st.open * 0.9], [3.4, 0.5, 5.2], '#d8d0c0');
          pen.part(f, 'box', [0, 0.52, -st.open * 0.9], [0.4, 0.06, 3.6], '#8a8070');
          pen.part(f, 'box', [0, 0.52, -st.open * 0.9 - 0.6], [1.6, 0.06, 0.4], '#8a8070');
          if (st.open > 0.3) {
            for (var k = 0; k < 4; k++) {
              var curl = Math.sin(t * 3 + k) * 0.3;
              pen.part(child(f, [-0.6 + k * 0.35, 0.05, 2.6 - st.open * 0.9], curl, 0, 0), 'box', [0, 0.25, 0.2], [0.12, 0.5, 0.12], BONE);
            }
          }
        }
      };
    });

    /* A string of papel picado between two points, sagging, fluttering. */
    Rigs.register('hacienda_papel', function (spec) {
      var pts = spec.pts || [spec.p, spec.p];
      var a = pts[0], b = pts[1];
      var len = Math.hypot(b[0] - a[0], b[2] - a[2]);
      var n = Math.max(2, Math.floor(len / 1.7));
      var yaw = Math.atan2(b[0] - a[0], b[2] - a[2]);
      var mid = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2];
      var seed = spec.seed || 0;
      return {
        radius: len / 2 + 40,
        at: mid,
        draw: function (pen, t) {
          var step = pen.near ? 1 : 2;
          for (var i = 0; i <= n; i += step) {
            var u = i / n;
            var sag = Math.sin(u * Math.PI) * Math.min(3.0, len * 0.06);
            var p = [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u - sag, a[2] + (b[2] - a[2]) * u];
            var f = child(frame(p, yaw + Math.PI / 2, 1), [0, 0, 0], Math.sin(t * 3 + i * 0.7 + seed) * 0.35, 0, 0);
            pen.part(f, 'box', [0, -0.8, 0], [1.3, 1.5, 0.04], PICADO[(i + seed) % PICADO.length], { dec: 'hac_picado', a: 0.92 });
          }
          if (pen.near) {
            for (var k = 0; k < 8; k++) {
              var u1 = k / 8, u2 = (k + 1) / 8;
              var s1 = Math.sin(u1 * Math.PI) * Math.min(3.0, len * 0.06), s2 = Math.sin(u2 * Math.PI) * Math.min(3.0, len * 0.06);
              var p1 = [a[0] + (b[0] - a[0]) * u1, a[1] + (b[1] - a[1]) * u1 - s1, a[2] + (b[2] - a[2]) * u1];
              var p2 = [a[0] + (b[0] - a[0]) * u2, a[1] + (b[1] - a[1]) * u2 - s2, a[2] + (b[2] - a[2]) * u2];
              var seg = Math.hypot(p2[0] - p1[0], p2[1] - p1[1], p2[2] - p1[2]);
              var pitch = Math.atan2(p2[1] - p1[1], Math.hypot(p2[0] - p1[0], p2[2] - p1[2]));
              pen.part(frame([(p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2, (p1[2] + p2[2]) / 2], yaw, 1), 'box', [0, 0, 0], [0.06, 0.06, seg],
                       '#2a2a2a', { rx: -pitch });
            }
          }
        }
      };
    });
  }

  // ============================================================== sounds
  var GA = global.GameAudio;
  if (GA && GA.register) {
    GA.register('wd_hac_mariachi', function (vol) {
      // the trumpets' fanfare over the guitarron's thump
      [[0, 523], [180, 659], [360, 784], [540, 1047], [900, 784], [1080, 880], [1260, 1047]].forEach(function (m) {
        this.later(m[0], function () {
          this.tone({ type: 'sawtooth', freq: m[1], dur: 0.2, gain: 0.04 * vol });
          this.tone({ type: 'square', freq: m[1] * 0.75, dur: 0.18, gain: 0.02 * vol });
        });
      }, this);
      [0, 360, 720, 1080].forEach(function (d, i) {
        this.later(d, function () { this.tone({ type: 'triangle', freq: i % 2 ? 98 : 131, dur: 0.3, gain: 0.07 * vol }); });
      }, this);
    });
    GA.register('wd_hac_guitar', function (vol) {
      [196, 247, 294, 392].forEach(function (f, i) {
        this.later(i * 30, function () { this.tone({ type: 'triangle', freq: f, dur: 0.9, gain: 0.03 * vol }); });
      }, this);
      this.later(600, function () { this.tone({ type: 'triangle', freq: 98, dur: 0.6, gain: 0.05 * vol }); });
    });
    GA.register('wd_hac_bell', function (vol) {
      this.tone({ type: 'sine', freq: 392, dur: 2.4, gain: 0.07 * vol });
      this.tone({ type: 'sine', freq: 784, dur: 1.4, gain: 0.03 * vol });
      this.tone({ type: 'sine', freq: 466, dur: 1.8, gain: 0.02 * vol });
    });
    GA.register('wd_hac_rocket', function (vol) {
      this.noise({ filter: 'highpass', freq: 2000, freqEnd: 600, dur: 0.6, gain: 0.04 * vol });
      this.later(600, function () {
        this.noise({ filter: 'lowpass', freq: 600, dur: 0.5, gain: 0.12 * vol });
        this.tone({ type: 'sine', freq: 70, freqEnd: 40, dur: 0.4, gain: 0.08 * vol });
      });
    });
    GA.register('wd_hac_water', function (vol) {
      this.noise({ filter: 'bandpass', freq: 1500, freqEnd: 1200, dur: 2.6, gain: 0.04 * vol });
    });
    GA.register('wd_hac_grind', function (vol) {
      this.noise({ filter: 'lowpass', freq: 220, dur: 1.4, gain: 0.08 * vol });
    });
    GA.register('wd_hac_crackle', function (vol) {
      [0, 90, 230, 300, 520].forEach(function (d) {
        this.later(d, function () { this.noise({ filter: 'highpass', freq: 2500, dur: 0.03, gain: 0.08 * vol }); });
      }, this);
    });
    GA.register('wd_hac_horse', function (vol) {
      this.tone({ type: 'sawtooth', freq: 700, freqEnd: 1100, dur: 0.3, gain: 0.03 * vol });
      this.later(300, function () { this.tone({ type: 'sawtooth', freq: 1000, freqEnd: 500, dur: 0.6, gain: 0.03 * vol }); });
    });
    GA.register('wd_hac_bark', function (vol) {
      [0, 260].forEach(function (d) {
        this.later(d, function () { this.tone({ type: 'square', freq: 420, freqEnd: 260, dur: 0.12, gain: 0.05 * vol }); });
      }, this);
    });
    GA.register('wd_hac_creak', function (vol) {
      this.tone({ type: 'sawtooth', freq: 140, freqEnd: 220, dur: 0.9, gain: 0.03 * vol });
    });
  }

  // ======================================================= arrival scene
  var Intro = global.AreaIntro;
  if (Intro) {
    var K = Intro.kit;
    var VW = K.VW, VH = K.VH, seg = K.seg, lerp = K.lerp, outCubic = K.outCubic, outBack = K.outBack;
    var dot = K.dot, additive = K.additive, roundRect = K.roundRect, fitSize = K.fitSize;
    var between = K.between, rgba = K.rgba, wobble = K.wobble;
    var SERIF = 'Georgia, "Times New Roman", serif';

    function hacienda(ctx, t) {
      // the long white house, its gate, the chapel's bell gable beyond
      ctx.fillStyle = '#3a2a3a';
      ctx.beginPath(); ctx.moveTo(0, 640); ctx.lineTo(260, 560); ctx.lineTo(560, 600); ctx.lineTo(980, 540); ctx.lineTo(1360, 590); ctx.lineTo(VW, 560); ctx.lineTo(VW, VH); ctx.lineTo(0, VH); ctx.fill();
      ctx.fillStyle = '#d8b890'; ctx.fillRect(700, 330, 90, 180);
      ctx.beginPath(); ctx.moveTo(690, 330); ctx.quadraticCurveTo(745, 250, 800, 330); ctx.fill();
      ctx.fillStyle = '#2a1a1a';
      [[714, 350], [752, 350], [733, 300]].forEach(function (b, i) {
        ctx.fillRect(b[0], b[1], 24, 34);
        var sw = Math.sin(t * 4 + i) * 0.3;
        ctx.save(); ctx.translate(b[0] + 12, b[1] + 6); ctx.rotate(sw);
        ctx.fillStyle = '#b8883a'; ctx.beginPath(); ctx.moveTo(-8, 22); ctx.lineTo(-5, 2); ctx.lineTo(5, 2); ctx.lineTo(8, 22); ctx.fill();
        ctx.restore(); ctx.fillStyle = '#2a1a1a';
      });
      ctx.fillStyle = '#e8c8a0'; ctx.fillRect(330, 470, 940, 190);
      ctx.fillStyle = '#c8a07a'; ctx.fillRect(330, 462, 940, 14);
      for (var m = 0; m < 24; m++) ctx.fillRect(334 + m * 39.5, 448, 16, 16);
      ctx.fillStyle = '#b8583a'; ctx.fillRect(330, 640, 940, 20);
      ctx.fillStyle = '#4a2e1a'; ctx.beginPath(); ctx.moveTo(740, 660); ctx.lineTo(740, 560); ctx.quadraticCurveTo(800, 500, 860, 560); ctx.lineTo(860, 660); ctx.fill();
      ctx.fillStyle = rgba('#ffc870', 0.8); ctx.beginPath(); ctx.moveTo(756, 660); ctx.lineTo(756, 566); ctx.quadraticCurveTo(800, 520, 844, 566); ctx.lineTo(844, 660); ctx.fill();
      for (var w = 0; w < 12; w++) {
        if (w === 5 || w === 6) continue;
        ctx.fillStyle = rgba('#ffd890', 0.6 + 0.3 * Math.sin(t * 2 + w));
        ctx.fillRect(380 + w * 76, 510, 22, 34);
        ctx.fillStyle = '#2a5aa8'; ctx.fillRect(372 + w * 76, 508, 8, 38); ctx.fillRect(402 + w * 76, 508, 8, 38);
      }
      ctx.fillStyle = '#4a7a6a';
      for (var a = 0; a < 30; a++) {
        var ax = a * 55 + 20, ay = 700 + (a % 3) * 22;
        for (var l = 0; l < 5; l++) {
          ctx.save(); ctx.translate(ax, ay); ctx.rotate(-1.2 + l * 0.6);
          ctx.fillRect(-3, -30, 6, 30); ctx.restore();
        }
      }
    }
    function picado(ctx, t, y, n, off) {
      ctx.strokeStyle = '#2a2a2a'; ctx.lineWidth = 2;
      ctx.beginPath(); ctx.moveTo(0, y); ctx.quadraticCurveTo(VW / 2, y + 40, VW, y); ctx.stroke();
      for (var i = 0; i < n; i++) {
        var u = (i + 0.5) / n, x = u * VW;
        var yy = y + 4 * 40 * u * (1 - u) / 2 * 1.0 + 2;
        ctx.save(); ctx.translate(x, yy); ctx.rotate(Math.sin(t * 3 + i + off) * 0.12);
        ctx.fillStyle = PICADO[(i + off) % PICADO.length];
        ctx.beginPath(); ctx.moveTo(-30, 0); ctx.lineTo(30, 0); ctx.lineTo(30, 54); ctx.lineTo(18, 64); ctx.lineTo(6, 54); ctx.lineTo(-6, 64);
        ctx.lineTo(-18, 54); ctx.lineTo(-30, 64); ctx.closePath(); ctx.fill();
        ctx.globalCompositeOperation = 'destination-out';
        ctx.beginPath(); ctx.arc(0, 28, 9, 0, TAU); ctx.fill();
        ctx.beginPath(); ctx.arc(-16, 14, 4, 0, TAU); ctx.arc(16, 14, 4, 0, TAU); ctx.fill();
        ctx.globalCompositeOperation = 'source-over';
        ctx.restore();
      }
    }

    Intro.register('wd_hacienda', {
      name: 'Hacienda de las Calaveras',
      tagline: "The Day of the Dead in the agave country: candles on every grave, marigolds on the ofrenda, the mariachis in the patio -- and when they strike up, every face becomes the same painted skull.",
      accent: '#ff9a1a',
      cues: [[0.3, 'wd_hac_guitar', 0.7], [1.5, 'wd_hac_bell', 0.9], [2.4, 'wd_hac_rocket', 0.7], [3.4, 'wd_hac_mariachi', 0.8],
             [4.4, 'wd_sting', 0.5]],
      shakes: [[3.0, 0.25, 3]],
      tagY: 250, tagAt: 4.2,
      setup: function (r) {
        var d = { stars: [], bursts: [], petals: [] };
        for (var i = 0; i < 70; i++) d.stars.push([between(r, 0, VW), between(r, 0, 380), between(r, 0, 6)]);
        for (var k = 0; k < 4; k++) d.bursts.push([between(r, 200, 1400), between(r, 90, 300), 2.2 + k * 0.7, PICADO[k % PICADO.length]]);
        for (var p = 0; p < 40; p++) d.petals.push([between(r, 0, VW), between(r, -200, 900), between(r, 0, 6), between(r, 40, 90)]);
        return d;
      },
      draw: function (ctx, t, d) {
        var g = ctx.createLinearGradient(0, 0, 0, VH * 0.7);
        g.addColorStop(0, '#0e1030'); g.addColorStop(0.65, '#5a2a5a'); g.addColorStop(1, '#e8704a');
        ctx.fillStyle = g; ctx.fillRect(0, 0, VW, VH);
        d.stars.forEach(function (s) { ctx.fillStyle = rgba('#ffffff', 0.4 + 0.4 * Math.sin(t * 2 + s[2])); ctx.fillRect(s[0], s[1], 2, 2); });
        // the fireworks
        d.bursts.forEach(function (b) {
          var a = t - b[2];
          if (a < 0 || a > 1.8) return;
          additive(ctx, function () {
            for (var s = 0; s < 24; s++) {
              var ang = s * TAU / 24, rr = 20 + a * 120;
              dot(ctx, b[3], b[0] + Math.cos(ang) * rr, b[1] + Math.sin(ang) * rr + a * a * 20, 10, 1 - a / 1.8);
            }
          });
        });
        var zoom = 1 + outCubic(seg(t, 0, 4.8)) * 0.2;
        ctx.save();
        ctx.translate(800, 560); ctx.scale(zoom, zoom); ctx.translate(-800, -560);
        hacienda(ctx, t);
        ctx.restore();
        // candlelight along the bottom, petals falling
        additive(ctx, function () {
          for (var c = 0; c < 18; c++) dot(ctx, '#ffb84a', 60 + c * 90, 860 + Math.sin(c) * 10, 22, 0.35 + 0.2 * Math.sin(t * 6 + c));
        });
        d.petals.forEach(function (p) {
          var y = (p[1] + t * p[3]) % 1000;
          ctx.fillStyle = p[2] > 3 ? MARIGOLD : PINK;
          ctx.beginPath(); ctx.ellipse(p[0] + Math.sin(t + p[2]) * 20, y, 6, 3.5, t + p[2], 0, TAU); ctx.fill();
        });
        picado(ctx, t, 78, 14, 0);
        picado(ctx, t, 150, 11, 3);
      },
      title: function (ctx, t, d, run) {
        // the title painted on a sugar skull's brow -- a calavera rising
        var at = 3.1, into = seg(t, at, at + 0.6);
        if (into <= 0) return;
        var k = outBack(into, 1.3);
        ctx.save();
        ctx.translate(800, 640 + (1 - k) * 420);
        ctx.rotate(-0.02 + wobble(t, at + 0.6, 0.03, 8, 3));
        ctx.globalAlpha = run.alpha;
        ctx.fillStyle = '#f4eee2'; roundRect(ctx, -500, -130, 1000, 260, 40); ctx.fill();
        ctx.strokeStyle = MARIGOLD; ctx.lineWidth = 8; roundRect(ctx, -484, -114, 968, 228, 32); ctx.stroke();
        for (var i = 0; i < 26; i++) {
          var a = i * TAU / 26;
          ctx.fillStyle = i % 2 ? PINK : MARIGOLD;
          ctx.beginPath(); ctx.ellipse(Math.cos(a) * 470, Math.sin(a) * 112, 16, 10, a, 0, TAU); ctx.fill();
        }
        ctx.fillStyle = INK;
        [-380, 380].forEach(function (x) {
          ctx.beginPath(); ctx.arc(x, -10, 44, 0, TAU); ctx.fill();
          ctx.fillStyle = x < 0 ? MARIGOLD : PINK; ctx.beginPath(); ctx.arc(x, -10, 14, 0, TAU); ctx.fill(); ctx.fillStyle = INK;
        });
        ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.font = 'italic 22px ' + SERIF; ctx.fillStyle = '#7a3a5a';
        ctx.fillText('Dia de Muertos  ~  Jalisco  ~  1895', 0, -78);
        var name = (run.info.name || 'Hacienda de las Calaveras').toUpperCase();
        var size = fitSize(ctx, name, 'bold #px ' + SERIF, 66, 600, 0.04);
        ctx.font = 'bold ' + size + 'px ' + SERIF;
        ctx.fillStyle = 'rgba(0,0,0,0.12)'; ctx.fillText(name, 3, 6);
        ctx.fillStyle = INK; ctx.fillText(name, 0, 2);
        ctx.strokeStyle = INK; ctx.lineWidth = 3;
        ctx.beginPath(); ctx.moveTo(-140, 70); ctx.quadraticCurveTo(0, 98, 140, 70); ctx.stroke();
        for (var tt = -4; tt <= 4; tt++) { ctx.beginPath(); ctx.moveTo(tt * 30, 74 + (16 - tt * tt) * 0.9); ctx.lineTo(tt * 30, 92 + (16 - tt * tt) * 0.4); ctx.stroke(); }
        ctx.restore();
      }
    });
  }

  // ========================================================= the picture
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    var KNIFE = { data: { parts: [
      { t: 'box', p: [0, 0, -0.1], s: [0.22, 0.28, 0.7], c: '#2a1a12' },
      { t: 'box', p: [0, 0, 0.32], s: [0.5, 0.16, 0.14], c: '#c8a040', m: 'metal' },
      { t: 'wedge', p: [0, 0.04, 1.02], s: [0.08, 0.36, 1.3], c: '#d8dce4', m: 'metal' }] } };
    var REVOLVER = { data: { parts: [
      { t: 'box', p: [0, 0.12, 0.62], s: [0.2, 0.2, 1.3], c: '#5a5e66', m: 'metal' },
      { t: 'cyl', p: [0, 0.14, 0.05], s: [0.46, 0.5, 0.46], c: '#6a6e76', m: 'metal', r: [Math.PI / 2, 0, 0] },
      { t: 'box', p: [0, -0.32, -0.2], s: [0.3, 0.8, 0.42], c: '#5a3a24', r: [-0.35, 0, 0] }] } };
    // a painted calavera over a guest's face, marigolds on the crown
    var CALAVERA = [
      { t: 'box', p: [0, 4.88, 0.64], s: [1.3, 1.3, 0.1], c: '#f4eee2' },
      { t: 'box', p: [-0.38, 4.95, 0.7], s: [0.5, 0.46, 0.06], c: '#1a1016' },
      { t: 'box', p: [0.38, 4.95, 0.7], s: [0.5, 0.46, 0.06], c: '#1a1016' },
      { t: 'box', p: [0, 4.32, 0.7], s: [0.9, 0.06, 0.05], c: '#1a1016' },
      { t: 'sph', p: [-0.5, 5.75, 0], s: [0.42, 0.36, 0.42], c: MARIGOLD },
      { t: 'sph', p: [0, 5.8, 0.1], s: [0.42, 0.36, 0.42], c: PINK },
      { t: 'sph', p: [0.5, 5.75, 0], s: [0.42, 0.36, 0.42], c: MARIGOLD }];
    /* The patio by night in the masquerade: papel picado overhead, the
       fountain, the arcade's arches and lanterns -- three guests in the same
       sugar skull, one with a knife, a body by the fountain, and the
       detective coming through the arch with a revolver. */
    Thumbs.registerWorld('wd_hacienda', {
      sky: { top: '#101432', horizon: '#d8604a', sun: [0.75, 0.04, -0.3], clouds: 0.2, tint: '#ffc0a0' },
      camera: [[18, 10, 20], [-2, 4.5, -4], 50],
      build: function (parts, k) {
        k.box([0, -0.5, 0], [70, 1, 70], '#b8a890', { dec: 'hac_flags', dw: 1 });
        // the fountain
        k.shape('cyl', [0, 0.8, 0], [9, 1.6, 9], '#a89880');
        k.shape('cyl', [0, 1.55, 0], [8.2, 0.1, 8.2], '#3a7aa8', { m: 'glass', a: 0.8 });
        k.shape('cyl', [0, 2.8, 0], [1.4, 2.4, 1.4], '#a89880');
        k.shape('cyl', [0, 4.3, 0], [4.2, 0.6, 4.2], '#a89880');
        // the arcade behind: columns, the wall with its doors and the gallery over
        for (var c = 0; c < 6; c++) {
          k.shape('cyl', [-20 + c * 7, 5.5, -14], [1.2, 11, 1.2], '#e8c8a0');
          k.shape('cyl', [-14, 5.5, -20 + c * 7], [1.2, 11, 1.2], '#e8c8a0');
        }
        k.box([0, 11.6, -17.4], [44, 1.2, 7], '#6a4428');
        k.box([-17.4, 11.6, 0], [7, 1.2, 44], '#6a4428');
        k.box([0, 10, -21], [44, 20, 0.6], '#e8c8a0');
        k.box([-21, 10, 0], [0.6, 20, 44], '#e8c8a0');
        k.box([-3, 3.8, -20.6], [5.4, 7.6, 0.2], '#2a1a12');
        k.box([-20.6, 3.8, 4], [0.2, 7.6, 5.4], '#2a1a12');
        k.box([0, 12.2, -14], [44, 0.6, 1.0], '#4a2e1a');
        k.box([-14, 12.2, 0], [1.0, 0.6, 44], '#4a2e1a');
        for (var l = 0; l < 4; l++) {
          k.box([-10.5 + l * 7, 8.4, -17.4], [0.9, 1.2, 0.9], '#ffc870', { m: 'neon' });
          k.box([-17.4, 8.4, -10.5 + l * 7], [0.9, 1.2, 0.9], '#ffc870', { m: 'neon' });
        }
        // papel picado strung over the patio
        for (var s = 0; s < 3; s++) {
          for (var f = 0; f < 18; f++) {
            var u = f / 17, x = -22 + u * 44, z = -10 + s * 7;
            var y = 16.5 - Math.sin(u * Math.PI) * 1.8 - s * 0.6;
            k.box([x, y, z], [1.4, 1.6, 0.05], PICADO[(f + s * 2) % PICADO.length], { dec: 'hac_picado' });
          }
          k.box([0, 16.4 - s * 0.6, -10 + s * 7], [44, 0.06, 0.06], '#2a2a2a');
        }
        // pots of bougainvillea
        [[-10, 9], [9, -10]].forEach(function (p) {
          k.shape('cyl', [p[0], 1.1, p[1]], [2.6, 2.2, 2.6], '#b8583a');
          k.shape('sph', [p[0], 4.4, p[1]], [3.6, 2.8, 3.6], '#3a6a2a');
          for (var b = 0; b < 5; b++) k.shape('sph', [p[0] + Math.cos(b * 1.3) * 1.2, 4.8, p[1] + Math.sin(b * 1.3) * 1.2], [1, 0.8, 1], '#e85a8a');
        });
        // the masked guests: the murderer among them with the knife
        k.player(-6, 6, 0.8, { anim: 'idle', time: 0.0, holding: KNIFE, wear: CALAVERA });
        k.player(-2, 9, 0.3, { anim: 'idle', time: 0.4, wear: CALAVERA });
        k.player(4.5, 7.5, -0.4, { anim: 'walk', time: 0.2, wear: CALAVERA });
        // the body by the fountain, a marigold on it
        k.attach(5.2, 0.08, -1.0, 2.2, [
          { t: 'box', p: [0, 0.5, 0], s: [2.0, 1.0, 2.6], c: '#1a1a1e' },
          { t: 'box', p: [0, 0.58, 2.1], s: [1.2, 1.1, 1.2], c: '#f5cd30' },
          { t: 'box', p: [1.45, 0.4, 0.4], s: [0.9, 0.8, 2.4], c: '#1a1a1e' },
          { t: 'box', p: [-1.45, 0.4, 0.2], s: [0.9, 0.8, 2.4], c: '#1a1a1e' },
          { t: 'box', p: [0.55, 0.42, -2.55], s: [0.95, 0.85, 2.6], c: '#1a1a1e' },
          { t: 'box', p: [-0.55, 0.42, -2.55], s: [0.95, 0.85, 2.6], c: '#1a1a1e' },
          { t: 'sph', p: [0.2, 1.1, 0.4], s: [0.8, 0.6, 0.8], c: MARIGOLD },
          { t: 'cyl', p: [0.8, 0.03, 1.2], s: [2.4, 0.04, 1.8], c: '#6a0a12' }]);
        // the detective coming out of the arcade
        k.player(-11, -9, 0.9, { anim: 'walk', time: 0.6, holding: REVOLVER,
                                 wear: [{ t: 'sph', p: [0, 5.75, 0], s: [2.3, 1.1, 2.3], c: '#8a6a48' }] });
        // candles along the fountain's rim
        for (var cn = 0; cn < 8; cn++) {
          var a = cn * TAU / 8 + 0.2;
          k.box([Math.cos(a) * 4.2, 1.9, Math.sin(a) * 4.2], [0.3, 0.6, 0.3], '#f2ecd8');
          k.shape('cone', [Math.cos(a) * 4.2, 2.45, Math.sin(a) * 4.2], [0.34, 0.6, 0.34], '#ffb84a', { m: 'neon' });
        }
      }
    });
  }
})(window);
