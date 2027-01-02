/* The Vanishing Cabinet (app/game/maps/events/whodunit/cabinet.py): what is
   painted on it, everything in it that moves, the Great Shuffle's client
   half, its sounds, its arrival and its picture.

   Every card in the place is printed the same way: ivory, with the rank (and
   the stars round it) cut out of the ink, so that the colour of the card's own
   box shows through -- one painting for all four suits. */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2;
  var RANKS = ['A', '2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K'];
  var SUITS = ['spade', 'heart', 'diamond', 'club'];
  var INK = { spade: '#241f4a', heart: '#c81e3a', diamond: '#e8641e', club: '#0f6a3c' };
  var SIGN = { spade: '\u2660', heart: '\u2665', diamond: '\u2666', club: '\u2663' };
  var GOLD = '#e8b83a',
    GOLD_DARK = '#b08428',
    IVORY = '#f6eed8',
    WHITE = '#fbf8f0',
    JET = '#1c1a26',
    SHEEN = '#2c2a3c',
    CRIMSON = '#b81c34',
    VIOLET = '#5a2f9a',
    NIGHT = '#26337f',
    EMERALD = '#178a52',
    WALNUT = '#6a4028',
    LAMP = '#ffe08a';

  // ============================================================ painters
  var T = global.Textures;
  if (T && T.registerPainter)
    (function () {
      var paint = T.registerPainter;
      function star(ctx, x, y, r, points) {
        points = points || 5;
        ctx.beginPath();
        for (var k = 0; k < points * 2; k++) {
          var a = (k * Math.PI) / points - Math.PI / 2,
            q = k % 2 ? r * 0.42 : r;
          ctx[k ? 'lineTo' : 'moveTo'](x + Math.cos(a) * q, y + Math.sin(a) * q);
        }
        ctx.closePath();
        ctx.fill();
      }
      function suit(ctx, kind, x, y, s) {
        ctx.save();
        ctx.translate(x, y);
        ctx.scale(s, s);
        ctx.beginPath();
        if (kind === 'diamond') {
          ctx.moveTo(0, -1);
          ctx.lineTo(0.72, 0);
          ctx.lineTo(0, 1);
          ctx.lineTo(-0.72, 0);
          ctx.closePath();
          ctx.fill();
        } else if (kind === 'heart' || kind === 'spade') {
          if (kind === 'spade') ctx.scale(1, -1);
          ctx.moveTo(0, 0.9);
          ctx.bezierCurveTo(-1.3, 0, -0.9, -1, -0.35, -0.85);
          ctx.bezierCurveTo(-0.1, -0.8, 0, -0.55, 0, -0.45);
          ctx.bezierCurveTo(0, -0.55, 0.1, -0.8, 0.35, -0.85);
          ctx.bezierCurveTo(0.9, -1, 1.3, 0, 0, 0.9);
          ctx.fill();
          if (kind === 'spade') {
            ctx.beginPath();
            ctx.moveTo(0, 0.1);
            ctx.lineTo(0.42, -1.05);
            ctx.lineTo(-0.42, -1.05);
            ctx.closePath();
            ctx.fill();
          }
        } else {
          [
            [0, -0.5],
            [-0.48, 0.16],
            [0.48, 0.16]
          ].forEach(function (p) {
            ctx.beginPath();
            ctx.arc(p[0], p[1], 0.44, 0, TAU);
            ctx.fill();
          });
          ctx.beginPath();
          ctx.moveTo(0, -0.1);
          ctx.lineTo(0.36, 0.98);
          ctx.lineTo(-0.36, 0.98);
          ctx.closePath();
          ctx.fill();
        }
        ctx.restore();
      }
      function text(ctx, s, x, y, font, c, align) {
        ctx.fillStyle = c;
        ctx.font = font;
        ctx.textAlign = align || 'center';
        ctx.textBaseline = 'middle';
        ctx.fillText(s, x, y);
      }

      // ---- the pack.  A card is seven tenths as wide as it is tall, and its
      // cell is square: everything on it is drawn that much wider
      RANKS.forEach(function (rank, n) {
        paint('cab_c_' + rank, function (ctx) {
          ctx.fillStyle = '#fbf6e8';
          ctx.fillRect(0, 0, 128, 128);
          ctx.save();
          ctx.scale(128 / 90, 1);
          ctx.strokeStyle = 'rgba(60,40,20,0.35)';
          ctx.lineWidth = 1.6;
          ctx.strokeRect(2, 2.4, 86, 123);
          ctx.globalCompositeOperation = 'destination-out';
          ctx.strokeStyle = '#000';
          ctx.lineWidth = 1.6;
          ctx.strokeRect(17, 12, 56, 104);
          [0, Math.PI].forEach(function (turn) {
            ctx.save();
            ctx.translate(45, 64);
            ctx.rotate(turn);
            text(ctx, rank, -36, -50, 'bold 18px Georgia', '#000');
            star(ctx, -36, -35, 5);
            ctx.restore();
          });
          if (n >= 10) {
            // the court: a conjurer, both ways up -- their hat, their collar
            [0, Math.PI].forEach(function (turn) {
              ctx.save();
              ctx.translate(45, 64);
              ctx.rotate(turn);
              if (n === 12) {
                ctx.beginPath();
                ctx.moveTo(-15, -26);
                ctx.lineTo(-18, -46);
                ctx.lineTo(-8, -36);
                ctx.lineTo(0, -49);
                ctx.lineTo(8, -36);
                ctx.lineTo(18, -46);
                ctx.lineTo(15, -26);
                ctx.closePath();
                ctx.fill();
              } else if (n === 11) {
                ctx.fillRect(-14, -30, 28, 4);
                for (var q = -2; q <= 2; q++) {
                  ctx.beginPath();
                  ctx.arc(q * 6.4, -35 - (2 - Math.abs(q)) * 2.6, 3.4, 0, TAU);
                  ctx.fill();
                }
              } else {
                ctx.fillRect(-18, -29, 36, 3.6);
                ctx.fillRect(-11, -48, 22, 20);
              }
              ctx.beginPath();
              ctx.moveTo(-26, 0);
              ctx.lineTo(-13, -14);
              ctx.lineTo(0, -4);
              ctx.lineTo(13, -14);
              ctx.lineTo(26, 0);
              ctx.closePath();
              ctx.fill();
              ctx.restore();
            });
            ctx.globalCompositeOperation = 'source-over';
            ctx.fillStyle = '#fbf6e8';
            ctx.beginPath();
            ctx.arc(45, 64, 11, 0, TAU);
            ctx.fill();
            ctx.globalCompositeOperation = 'destination-out';
            text(ctx, rank, 45, 65, 'bold 19px Georgia', '#000');
          } else {
            text(ctx, rank, 45, n === 9 ? 66 : 67, 'bold ' + (n === 0 ? 66 : n === 9 ? 46 : 60) + 'px Georgia', '#000');
            star(ctx, 45, 26, 7);
            ctx.save();
            ctx.translate(45, 102);
            ctx.rotate(Math.PI);
            star(ctx, 0, 0, 7);
            ctx.restore();
            if (n === 0) {
              [
                [26, 40],
                [64, 40],
                [26, 88],
                [64, 88]
              ].forEach(function (p) {
                star(ctx, p[0], p[1], 4.6);
              });
            }
          }
          ctx.restore();
        });
      });
      // the back of every one of them: gold lattice and stars on crimson
      paint('cab_back', function (ctx) {
        ctx.fillStyle = '#fbf6e8';
        ctx.fillRect(0, 0, 128, 128);
        ctx.fillStyle = CRIMSON;
        ctx.fillRect(9, 6, 110, 116);
        ctx.save();
        ctx.beginPath();
        ctx.rect(9, 6, 110, 116);
        ctx.clip();
        ctx.strokeStyle = '#f0c860';
        ctx.lineWidth = 2;
        for (var k = -128; k < 256; k += 18) {
          ctx.beginPath();
          ctx.moveTo(k, 0);
          ctx.lineTo(k + 128, 128);
          ctx.stroke();
          ctx.beginPath();
          ctx.moveTo(k + 128, 0);
          ctx.lineTo(k, 128);
          ctx.stroke();
        }
        ctx.restore();
        ctx.fillStyle = '#7a1024';
        ctx.beginPath();
        ctx.ellipse(64, 64, 32, 28, 0, 0, TAU);
        ctx.fill();
        ctx.strokeStyle = GOLD;
        ctx.lineWidth = 4;
        ctx.stroke();
        ctx.fillStyle = '#fbe9b0';
        ctx.fillRect(42, 70, 44, 5);
        ctx.fillRect(50, 46, 28, 25);
        ctx.fillStyle = CRIMSON;
        ctx.fillRect(50, 62, 28, 6);
        ctx.strokeStyle = '#f0c860';
        ctx.lineWidth = 3;
        ctx.strokeRect(12, 9, 104, 110);
      });
      paint('cab_joker', function (ctx) {
        ctx.fillStyle = '#fbf6e8';
        ctx.fillRect(0, 0, 128, 128);
        ctx.strokeStyle = 'rgba(60,40,20,0.35)';
        ctx.lineWidth = 2;
        ctx.strokeRect(3, 2.4, 122, 123);
        text(ctx, 'JOKER', 64, 16, 'bold 20px Georgia', CRIMSON);
        ctx.fillStyle = VIOLET;
        ctx.beginPath();
        ctx.moveTo(30, 74);
        ctx.quadraticCurveTo(14, 40, 30, 32);
        ctx.quadraticCurveTo(48, 34, 64, 58);
        ctx.quadraticCurveTo(80, 34, 98, 32);
        ctx.quadraticCurveTo(114, 40, 98, 74);
        ctx.closePath();
        ctx.fill();
        ctx.fillStyle = GOLD;
        [
          [30, 32],
          [98, 32],
          [64, 40]
        ].forEach(function (p) {
          ctx.beginPath();
          ctx.arc(p[0], p[1], 6, 0, TAU);
          ctx.fill();
        });
        ctx.fillStyle = '#e8d9b8';
        ctx.beginPath();
        ctx.ellipse(64, 82, 27, 22, 0, 0, TAU);
        ctx.fill();
        ctx.fillStyle = CRIMSON;
        ctx.beginPath();
        ctx.arc(64, 84, 14, 0, Math.PI);
        ctx.fill();
        ctx.fillStyle = '#241f4a';
        star(ctx, 50, 76, 6);
        star(ctx, 78, 76, 6);
        text(ctx, 'NOT IN THE PACK', 64, 116, 'bold 11px Georgia', '#241f4a');
      });

      // ---- floors, ceilings, walls
      paint('cab_marble', function (ctx) {
        for (var i = 0; i < 2; i++)
          for (var j = 0; j < 2; j++) {
            ctx.fillStyle = (i + j) % 2 ? '#26233a' : '#f8f1de';
            ctx.fillRect(i * 64, j * 64, 64, 64);
            ctx.strokeStyle = (i + j) % 2 ? 'rgba(150,140,210,0.35)' : 'rgba(150,120,90,0.32)';
            ctx.lineWidth = 1.4;
            ctx.beginPath();
            ctx.moveTo(i * 64 + 4, j * 64 + 46);
            ctx.quadraticCurveTo(i * 64 + 30, j * 64 + 14, i * 64 + 60, j * 64 + 26);
            ctx.moveTo(i * 64 + 22, j * 64 + 62);
            ctx.quadraticCurveTo(i * 64 + 36, j * 64 + 40, i * 64 + 62, j * 64 + 50);
            ctx.stroke();
          }
        SUITS.forEach(function (s, k) {
          ctx.fillStyle = k === 1 || k === 2 ? CRIMSON : '#3a3670';
          if (k === 0 || k === 3) {
            ctx.fillStyle = k ? '#e8b83a' : '#e8b83a';
          }
          suit(ctx, s, 32 + (k % 2) * 64, 32 + Math.floor(k / 2) * 64, 13);
        });
        ctx.strokeStyle = GOLD;
        ctx.lineWidth = 2;
        ctx.strokeRect(1, 1, 126, 126);
        ctx.beginPath();
        ctx.moveTo(64, 0);
        ctx.lineTo(64, 128);
        ctx.moveTo(0, 64);
        ctx.lineTo(128, 64);
        ctx.stroke();
      });
      paint('cab_checker', function (ctx) {
        for (var i = 0; i < 4; i++)
          for (var j = 0; j < 4; j++) {
            ctx.fillStyle = (i + j) % 2 ? '#1c8f94' : '#f4f2e4';
            ctx.fillRect(i * 32, j * 32, 32, 32);
          }
        ctx.strokeStyle = 'rgba(20,60,70,0.35)';
        ctx.lineWidth = 1;
        for (i = 0; i <= 4; i++) {
          ctx.beginPath();
          ctx.moveTo(i * 32, 0);
          ctx.lineTo(i * 32, 128);
          ctx.moveTo(0, i * 32);
          ctx.lineTo(128, i * 32);
          ctx.stroke();
        }
      });
      paint('cab_parquet', function (ctx) {
        ctx.fillStyle = '#8a5a30';
        ctx.fillRect(0, 0, 128, 128);
        for (var r = -2; r < 10; r++)
          for (var c = 0; c < 8; c++) {
            ctx.fillStyle = ['#b8803e', '#a4703a', '#c48c48', '#946232'][(r * 3 + c + 8) % 4];
            ctx.save();
            ctx.translate(c * 16 + 8, r * 16 + (c % 2) * 8 + 8);
            ctx.rotate(c % 2 ? 0.785 : -0.785);
            ctx.fillRect(-11, -3.6, 22, 7.2);
            ctx.strokeStyle = 'rgba(50,26,10,0.5)';
            ctx.lineWidth = 1;
            ctx.strokeRect(-11, -3.6, 22, 7.2);
            ctx.restore();
          }
      });
      paint('cab_coffer', function (ctx) {
        ctx.fillStyle = 'rgba(120,90,60,0.28)';
        ctx.fillRect(12, 12, 104, 104);
        ctx.fillStyle = 'rgba(38,51,127,0.92)';
        ctx.fillRect(20, 20, 88, 88);
        ctx.strokeStyle = GOLD;
        ctx.lineWidth = 5;
        ctx.strokeRect(17, 17, 94, 94);
        ctx.strokeStyle = '#fff0b8';
        ctx.lineWidth = 1.4;
        ctx.strokeRect(13, 13, 102, 102);
        ctx.fillStyle = '#ffe08a';
        star(ctx, 64, 64, 25, 8);
        ctx.fillStyle = '#fbf6e8';
        [
          [34, 34],
          [94, 34],
          [34, 94],
          [94, 94]
        ].forEach(function (p) {
          star(ctx, p[0], p[1], 7);
        });
      });
      paint('cab_void', function (ctx) {
        var g = ctx.createRadialGradient(64, 64, 4, 64, 64, 86);
        g.addColorStop(0, '#4a2a8a');
        g.addColorStop(0.45, '#1c1244');
        g.addColorStop(1, '#0a0818');
        ctx.fillStyle = g;
        ctx.fillRect(0, 0, 128, 128);
        ctx.strokeStyle = 'rgba(180,150,255,0.5)';
        ctx.lineWidth = 2;
        for (var k = 0; k < 3; k++) {
          ctx.beginPath();
          for (var a = 0; a < 12; a += 0.2) {
            var r = 4 + a * 5;
            ctx[a ? 'lineTo' : 'moveTo'](64 + Math.cos(a + k * 2.1) * r, 64 + Math.sin(a + k * 2.1) * r);
          }
          ctx.stroke();
        }
        ctx.fillStyle = '#ffffff';
        for (k = 0; k < 26; k++) star(ctx, ((k * 47) % 124) + 2, ((k * 71 + 13) % 124) + 2, 1.4 + (k % 3));
      });
      paint('cab_sky', function (ctx) {
        ctx.fillStyle = '#1c2a78';
        ctx.fillRect(0, 0, 128, 128);
        ctx.strokeStyle = 'rgba(255,224,138,0.6)';
        ctx.lineWidth = 1.4;
        [
          [10, 20, 34, 40, 60, 28, 80, 50],
          [70, 90, 92, 76, 118, 96],
          [16, 100, 40, 84, 50, 110]
        ].forEach(function (l) {
          ctx.beginPath();
          for (var k = 0; k < l.length; k += 2) ctx[k ? 'lineTo' : 'moveTo'](l[k], l[k + 1]);
          ctx.stroke();
          ctx.fillStyle = '#fff4c8';
          for (k = 0; k < l.length; k += 2) star(ctx, l[k], l[k + 1], 5);
        });
        ctx.strokeStyle = GOLD;
        ctx.lineWidth = 3;
        ctx.beginPath();
        ctx.moveTo(0, 64);
        ctx.lineTo(128, 64);
        ctx.stroke();
      });

      // ---- the library
      paint('cab_books', function (ctx) {
        ctx.fillStyle = '#3a2012';
        ctx.fillRect(0, 0, 128, 128);
        var cols = ['#b82a3a', '#2a5ab8', '#1f8a52', '#e8a82a', '#7a3ab0', '#e8642a', '#1c8f94', '#c8b48a', '#4a2a6a'];
        for (var r = 0; r < 4; r++) {
          var x = 3,
            y = 4 + r * 31,
            k = r * 5;
          while (x < 121) {
            var w = 5 + ((k * 7 + r) % 5),
              h = 20 + ((k * 5 + r * 3) % 7);
            if (x + w > 125) break;
            ctx.save();
            ctx.translate(x, y + 27);
            if ((k * 3 + r) % 11 === 4) ctx.rotate(0.16);
            ctx.fillStyle = cols[(k * 4 + r * 2) % cols.length];
            ctx.fillRect(0, -h, w - 0.8, h);
            ctx.fillStyle = 'rgba(255,230,150,0.85)';
            ctx.fillRect(0.6, -h + 4, w - 2, 1.4);
            ctx.fillRect(0.6, -6, w - 2, 1.4);
            ctx.fillStyle = 'rgba(255,255,255,0.16)';
            ctx.fillRect(0, -h, 1.4, h);
            ctx.restore();
            x += w;
            k++;
          }
          ctx.fillStyle = '#8a5630';
          ctx.fillRect(0, y + 27, 128, 4);
          ctx.fillStyle = '#b87a44';
          ctx.fillRect(0, y + 27, 128, 1.2);
        }
      });
      paint('cab_spells', function (ctx) {
        ctx.fillStyle = '#fbf4e0';
        ctx.fillRect(0, 0, 128, 128);
        text(ctx, 'HOW IT', 64, 18, 'bold 17px Georgia', CRIMSON);
        text(ctx, 'IS DONE', 64, 36, 'bold 17px Georgia', CRIMSON);
        ctx.fillStyle = 'rgba(40,30,60,0.6)';
        for (var k = 0; k < 9; k++) ctx.fillRect(12, 50 + k * 8, 104 - ((k * 37) % 34), 2.6);
        ctx.fillStyle = '#1c1a26';
        ctx.fillRect(28, 70, 72, 30);
        text(ctx, 'torn out', 64, 86, 'italic 14px Georgia', '#fbf4e0');
      });

      // ---- the pictures: faceless presidents, the bills of a hundred years
      function sitter(name, back, coat, extra) {
        paint(name, function (ctx) {
          var g = ctx.createRadialGradient(64, 50, 8, 64, 64, 90);
          g.addColorStop(0, back[0]);
          g.addColorStop(1, back[1]);
          ctx.fillStyle = g;
          ctx.fillRect(0, 0, 128, 128);
          ctx.fillStyle = coat;
          ctx.beginPath();
          ctx.moveTo(10, 128);
          ctx.quadraticCurveTo(18, 90, 50, 86);
          ctx.lineTo(78, 86);
          ctx.quadraticCurveTo(110, 90, 118, 128);
          ctx.fill();
          ctx.fillStyle = '#fbf8f0';
          ctx.beginPath();
          ctx.moveTo(52, 86);
          ctx.lineTo(64, 120);
          ctx.lineTo(76, 86);
          ctx.fill();
          ctx.fillStyle = '#e8d9b8';
          ctx.beginPath();
          ctx.ellipse(64, 62, 19, 23, 0, 0, TAU);
          ctx.fill();
          ctx.fillStyle = 'rgba(120,90,60,0.25)';
          ctx.beginPath();
          ctx.ellipse(70, 66, 13, 19, 0, 0, TAU);
          ctx.fill();
          extra(ctx);
        });
      }
      function topper(ctx, y, c) {
        ctx.fillStyle = c || '#17151f';
        ctx.beginPath();
        ctx.ellipse(64, y, 32, 6, 0, 0, TAU);
        ctx.fill();
        ctx.fillRect(43, y - 36, 42, 36);
        ctx.fillStyle = CRIMSON;
        ctx.fillRect(43, y - 9, 42, 6);
      }
      sitter('cab_portrait_a', ['#8a3a4a', '#3a1020'], '#17151f', function (ctx) {
        topper(ctx, 46);
        ctx.strokeStyle = '#2a1a12';
        ctx.lineWidth = 5;
        ctx.lineCap = 'round';
        ctx.beginPath();
        ctx.moveTo(64, 72);
        ctx.quadraticCurveTo(50, 80, 40, 68);
        ctx.moveTo(64, 72);
        ctx.quadraticCurveTo(78, 80, 88, 68);
        ctx.stroke();
        ctx.fillStyle = CRIMSON;
        ctx.beginPath();
        ctx.moveTo(64, 92);
        ctx.lineTo(52, 86);
        ctx.lineTo(52, 98);
        ctx.closePath();
        ctx.moveTo(64, 92);
        ctx.lineTo(76, 86);
        ctx.lineTo(76, 98);
        ctx.closePath();
        ctx.fill();
      });
      sitter('cab_portrait_b', ['#3a6a9a', '#101a3a'], VIOLET, function (ctx) {
        ctx.fillStyle = '#e8b83a';
        ctx.beginPath();
        ctx.moveTo(40, 48);
        ctx.quadraticCurveTo(64, 20, 88, 48);
        ctx.quadraticCurveTo(64, 40, 40, 48);
        ctx.fill();
        ctx.fillStyle = '#c8202a';
        ctx.beginPath();
        ctx.ellipse(64, 40, 5, 7, 0, 0, TAU);
        ctx.fill();
        ctx.strokeStyle = '#f4f8ff';
        ctx.lineWidth = 3;
        ctx.beginPath();
        ctx.moveTo(64, 34);
        ctx.quadraticCurveTo(80, 4, 96, 14);
        ctx.stroke();
        ctx.fillStyle = '#ffffff';
        ctx.beginPath();
        ctx.moveTo(50, 80);
        ctx.quadraticCurveTo(64, 122, 78, 80);
        ctx.fill();
      });
      sitter('cab_portrait_c', ['#2a8a6a', '#0a2a22'], '#8a1a3a', function (ctx) {
        topper(ctx, 44, '#2a2438');
        ctx.fillStyle = '#f4f2ee';
        ctx.fillRect(84, 2, 12, 12);
        ctx.fillRect(86, -4, 3, 9);
        ctx.fillRect(92, -4, 3, 9);
        ctx.strokeStyle = '#1c1a26';
        ctx.lineWidth = 2.4;
        ctx.beginPath();
        ctx.arc(74, 60, 7, 0, TAU);
        ctx.moveTo(81, 62);
        ctx.lineTo(92, 92);
        ctx.stroke();
      });
      // the president who is not in the picture any more
      paint('cab_empty', function (ctx) {
        var g = ctx.createRadialGradient(64, 54, 8, 64, 64, 92);
        g.addColorStop(0, '#a88a5a');
        g.addColorStop(1, '#4a3420');
        ctx.fillStyle = g;
        ctx.fillRect(0, 0, 128, 128);
        ctx.fillStyle = '#7a2a3a';
        ctx.fillRect(34, 40, 60, 66);
        ctx.fillStyle = '#9a3a4a';
        ctx.fillRect(40, 76, 48, 16);
        ctx.fillStyle = '#5a3a20';
        ctx.fillRect(36, 104, 6, 24);
        ctx.fillRect(86, 104, 6, 24);
        ctx.fillStyle = '#17151f';
        ctx.beginPath();
        ctx.ellipse(64, 76, 20, 5, 0, 0, TAU);
        ctx.fill();
        ctx.fillRect(52, 54, 24, 22);
        text(ctx, 'BACK SOON', 64, 119, 'italic bold 12px Georgia', '#ffe08a');
      });
      function bill(name, back, top, line, fn) {
        paint(name, function (ctx) {
          ctx.fillStyle = back;
          ctx.fillRect(0, 0, 128, 128);
          ctx.strokeStyle = '#ffe9b0';
          ctx.lineWidth = 3;
          ctx.strokeRect(4, 4, 120, 120);
          fn(ctx);
          text(ctx, top, 64, 17, 'bold 15px Georgia', '#fff2c8');
          text(ctx, line, 64, 113, 'bold 11px Georgia', '#fff2c8');
        });
      }
      bill('cab_poster_saw', '#c8283c', 'THE GREAT DIVIDE', 'IN HALF, TWICE NIGHTLY', function (ctx) {
        ctx.fillStyle = '#ffd24a';
        ctx.beginPath();
        ctx.arc(64, 62, 38, 0, TAU);
        ctx.fill();
        ctx.fillStyle = '#2a62c8';
        ctx.fillRect(16, 54, 40, 24);
        ctx.fillRect(72, 54, 40, 24);
        ctx.fillStyle = '#e8d9b8';
        ctx.beginPath();
        ctx.arc(14, 62, 9, 0, TAU);
        ctx.fill();
        ctx.fillStyle = '#17151f';
        ctx.fillRect(110, 58, 10, 7);
        ctx.fillRect(110, 68, 10, 7);
        ctx.fillStyle = '#dfe6f2';
        ctx.beginPath();
        ctx.moveTo(58, 34);
        ctx.lineTo(70, 34);
        for (var k = 0; k < 6; k++) {
          ctx.lineTo(70, 42 + k * 8);
          ctx.lineTo(65, 46 + k * 8);
        }
        ctx.lineTo(58, 90);
        ctx.closePath();
        ctx.fill();
        ctx.fillStyle = '#6a4028';
        ctx.fillRect(54, 24, 20, 12);
      });
      bill('cab_poster_vanish', '#3a2a8a', 'NOW YOU SEE IT', 'NOW YOU DO NOT', function (ctx) {
        ctx.fillStyle = '#8a5ae0';
        ctx.beginPath();
        ctx.arc(64, 64, 40, 0, TAU);
        ctx.fill();
        ctx.fillStyle = '#b81c34';
        ctx.fillRect(42, 28, 44, 74);
        ctx.fillStyle = '#0c0a18';
        ctx.fillRect(48, 34, 32, 66);
        ctx.fillStyle = '#ffe08a';
        for (var k = 0; k < 9; k++) star(ctx, 52 + ((k * 17) % 26), 40 + ((k * 23) % 54), 2.6 + (k % 3));
        ctx.fillStyle = '#7a1024';
        ctx.beginPath();
        ctx.moveTo(42, 28);
        ctx.lineTo(26, 36);
        ctx.lineTo(26, 108);
        ctx.lineTo(42, 102);
        ctx.closePath();
        ctx.moveTo(86, 28);
        ctx.lineTo(102, 36);
        ctx.lineTo(102, 108);
        ctx.lineTo(86, 102);
        ctx.closePath();
        ctx.fill();
        ctx.strokeStyle = '#ffffff';
        ctx.setLineDash([3, 4]);
        ctx.lineWidth = 2;
        ctx.beginPath();
        ctx.arc(64, 56, 7, 0, TAU);
        ctx.moveTo(64, 63);
        ctx.lineTo(64, 84);
        ctx.moveTo(54, 72);
        ctx.lineTo(74, 72);
        ctx.stroke();
        ctx.setLineDash([]);
      });
      bill('cab_poster_dove', '#17866a', 'PROFESSOR PIGEON', 'AND HIS UP-HIS-SLEEVES', function (ctx) {
        ctx.fillStyle = '#ffd24a';
        for (var k = 0; k < 12; k++) {
          ctx.save();
          ctx.translate(64, 66);
          ctx.rotate((k * TAU) / 12);
          ctx.beginPath();
          ctx.moveTo(0, 0);
          ctx.lineTo(-7, -46);
          ctx.lineTo(7, -46);
          ctx.fill();
          ctx.restore();
        }
        ctx.fillStyle = '#ffffff';
        ctx.fillRect(50, 52, 30, 18);
        ctx.fillRect(76, 42, 13, 13);
        ctx.fillRect(30, 40, 28, 10);
        ctx.fillRect(22, 32, 18, 10);
        ctx.fillStyle = '#f08a2c';
        ctx.fillRect(89, 47, 7, 5);
        ctx.fillStyle = '#17151f';
        ctx.fillRect(82, 45, 3, 3);
        ctx.fillRect(44, 82, 42, 6);
        ctx.fillRect(52, 88, 26, 14);
      });
      paint('cab_clock', function (ctx) {
        ctx.fillStyle = '#fbf6e8';
        ctx.beginPath();
        ctx.arc(64, 64, 63, 0, TAU);
        ctx.fill();
        ctx.strokeStyle = GOLD;
        ctx.lineWidth = 4;
        ctx.stroke();
        ['Q', 'A', '2', '3', '4', '5', '6', '7', '8', '9', '10', 'J'].forEach(function (r, k) {
          var a = (k * TAU) / 12 - Math.PI / 2;
          text(ctx, r, 64 + Math.cos(a) * 48, 65 + Math.sin(a) * 48, 'bold 18px Georgia', k % 2 ? CRIMSON : '#241f4a');
        });
        ctx.fillStyle = '#e8b83a';
        star(ctx, 64, 64, 14, 8);
      });
      paint('cab_clock13', function (ctx) {
        ctx.fillStyle = '#fbf6e8';
        ctx.fillRect(0, 0, 128, 128);
        ctx.strokeStyle = GOLD;
        ctx.lineWidth = 5;
        ctx.strokeRect(3, 3, 122, 122);
        for (var k = 1; k <= 13; k++) {
          var a = (k * TAU) / 13 - Math.PI / 2;
          text(
            ctx,
            String(k),
            64 + Math.cos(a) * 46,
            65 + Math.sin(a) * 46,
            'bold 17px Georgia',
            k === 13 ? CRIMSON : '#241f4a'
          );
        }
        ctx.strokeStyle = '#241f4a';
        ctx.lineWidth = 6;
        ctx.beginPath();
        ctx.moveTo(64, 64);
        ctx.lineTo(64, 34);
        ctx.stroke();
        ctx.lineWidth = 4;
        ctx.beginPath();
        ctx.moveTo(64, 64);
        ctx.lineTo(64, 24);
        ctx.stroke();
      });
      paint('cab_keys', function (ctx) {
        ctx.fillStyle = '#4a2c1a';
        ctx.fillRect(0, 0, 128, 128);
        for (var i = 0; i < 5; i++)
          for (var j = 0; j < 6; j++) {
            ctx.fillStyle = '#2e1a0e';
            ctx.fillRect(5 + i * 24, 5 + j * 20.4, 21, 17);
            ctx.fillStyle = '#8a5a30';
            ctx.fillRect(5 + i * 24, 20 + j * 20.4, 21, 2);
            if ((i * 3 + j * 5) % 4) {
              ctx.fillStyle = '#e8b83a';
              ctx.beginPath();
              ctx.arc(12 + i * 24, 11 + j * 20.4, 3, 0, TAU);
              ctx.fill();
              ctx.fillRect(11 + i * 24, 12 + j * 20.4, 2, 8);
            } else if ((i + j) % 3 === 0) {
              ctx.fillStyle = '#fbf6e8';
              ctx.fillRect(9 + i * 24, 9 + j * 20.4, 12, 9);
            }
          }
      });
      bill('cab_poster_flea', '#1f7ac0', 'SIGNOR SCRATCH', 'AND HIS PERFORMING FLEAS', function (ctx) {
        ctx.fillStyle = '#ffd24a';
        ctx.beginPath();
        ctx.moveTo(24, 100);
        ctx.lineTo(64, 28);
        ctx.lineTo(104, 100);
        ctx.fill();
        ctx.fillStyle = CRIMSON;
        [
          [34, 82, 48],
          [52, 50, 20]
        ].forEach(function (q) {
          ctx.beginPath();
          ctx.moveTo(q[0], 100);
          ctx.lineTo(64, 28);
          ctx.lineTo(q[0] + 12, 100);
          ctx.fill();
        });
        ctx.beginPath();
        ctx.moveTo(78, 100);
        ctx.lineTo(64, 28);
        ctx.lineTo(90, 100);
        ctx.fill();
        ctx.fillStyle = '#17151f';
        ctx.beginPath();
        ctx.arc(64, 74, 3, 0, TAU);
        ctx.fill();
        ctx.strokeStyle = '#fff2c8';
        ctx.lineWidth = 3;
        ctx.beginPath();
        ctx.arc(64, 74, 16, 0, TAU);
        ctx.moveTo(75, 86);
        ctx.lineTo(92, 102);
        ctx.stroke();
      });
      bill('cab_poster_strong', '#e0602a', 'HERCULINA', 'LIFTS A WHOLE MATCHBOX', function (ctx) {
        ctx.fillStyle = '#fff2c8';
        ctx.beginPath();
        ctx.arc(64, 66, 36, 0, TAU);
        ctx.fill();
        ctx.fillStyle = '#17151f';
        ctx.beginPath();
        ctx.ellipse(64, 80, 13, 11, 0, 0, TAU);
        ctx.fill();
        ctx.beginPath();
        ctx.arc(64, 65, 7, 0, TAU);
        ctx.fill();
        ctx.strokeStyle = '#17151f';
        ctx.lineWidth = 4;
        [
          [-1, 1],
          [1, 1]
        ].forEach(function (q) {
          ctx.beginPath();
          ctx.moveTo(64 + q[0] * 10, 76);
          ctx.lineTo(64 + q[0] * 24, 64);
          ctx.lineTo(64 + q[0] * 20, 46);
          ctx.stroke();
          ctx.beginPath();
          ctx.moveTo(64 + q[0] * 8, 88);
          ctx.lineTo(64 + q[0] * 16, 100);
          ctx.stroke();
        });
        ctx.fillStyle = CRIMSON;
        ctx.fillRect(34, 32, 60, 15);
        ctx.fillStyle = GOLD;
        ctx.fillRect(38, 35, 52, 9);
      });
      paint('cab_help', function (ctx) {
        ctx.fillStyle = '#fbf4e0';
        ctx.fillRect(0, 0, 128, 128);
        ctx.strokeStyle = 'rgba(80,110,180,0.4)';
        ctx.lineWidth = 1.5;
        for (var k = 1; k < 7; k++) {
          ctx.beginPath();
          ctx.moveTo(0, k * 19);
          ctx.lineTo(128, k * 19);
          ctx.stroke();
        }
        text(ctx, 'help', 60, 34, 'italic bold 40px Georgia', '#241f4a');
        text(ctx, 'in here since', 64, 68, 'italic 19px Georgia', '#241f4a');
        text(ctx, '1911', 66, 96, 'italic bold 32px Georgia', CRIMSON);
        text(ctx, '(knock first)', 64, 118, 'italic 13px Georgia', '#241f4a');
      });

      // ---- underneath
      paint('cab_hats', function (ctx) {
        ctx.fillStyle = '#3a2050';
        ctx.fillRect(0, 0, 128, 128);
        var bands = ['#e83a52', '#ffd24a', '#3ad08a', '#4aa8ff', '#ff8ac8', '#c88aff', '#ff9a3a'];
        for (var r = 0; r < 4; r++) {
          for (var c = 0; c < 5; c++) {
            var x = 2 + c * 25,
              y = 4 + r * 32,
              k = (r * 5 + c * 3) % 9;
            if (k === 4) {
              ctx.fillStyle = '#fbf8f0';
              ctx.fillRect(x + 6, y + 9, 13, 18);
              ctx.fillRect(x + 7, y - 1, 4, 12);
              ctx.fillRect(x + 14, y - 1, 4, 12);
              ctx.fillStyle = '#ff9ac0';
              ctx.fillRect(x + 8, y + 1, 2, 8);
              ctx.fillRect(x + 15, y + 1, 2, 8);
              ctx.fillStyle = '#17151f';
              ctx.fillRect(x + 8, y + 14, 2, 3);
              ctx.fillRect(x + 15, y + 14, 2, 3);
            } else {
              ctx.fillStyle = '#14121c';
              ctx.fillRect(x + 4, y + 6 + (k % 3) * 2, 17, 20 - (k % 3) * 2);
              ctx.fillRect(x, y + 23, 25, 4);
              ctx.fillStyle = bands[(r * 3 + c) % 7];
              ctx.fillRect(x + 4, y + 17, 17, 5);
              ctx.fillStyle = 'rgba(255,255,255,0.16)';
              ctx.fillRect(x + 6, y + 8 + (k % 3) * 2, 3, 9);
            }
          }
          ctx.fillStyle = '#8a5a34';
          ctx.fillRect(0, 31 + r * 32, 128, 4);
          ctx.fillStyle = '#d09858';
          ctx.fillRect(0, 31 + r * 32, 128, 1.4);
        }
      });
      function bunny(name, back, hat, line) {
        paint(name, function (ctx) {
          ctx.fillStyle = back;
          ctx.fillRect(0, 0, 128, 128);
          ctx.fillStyle = '#17151f';
          ctx.fillRect(26, 92, 76, 40);
          ctx.fillStyle = '#fbf8f0';
          ctx.fillRect(56, 92, 16, 36);
          ctx.fillStyle = CRIMSON;
          ctx.fillRect(50, 92, 28, 8);
          ctx.fillStyle = '#f4f0e8';
          ctx.fillRect(38, 44, 52, 48);
          ctx.fillRect(44, 8, 13, 38);
          ctx.fillRect(71, 8, 13, 38);
          ctx.fillStyle = '#ffb0c8';
          ctx.fillRect(48, 13, 5, 28);
          ctx.fillRect(75, 13, 5, 28);
          ctx.fillRect(59, 68, 10, 7);
          ctx.fillStyle = '#17151f';
          ctx.fillRect(47, 56, 6, 8);
          ctx.fillRect(75, 56, 6, 8);
          ctx.fillStyle = '#ffffff';
          ctx.fillRect(58, 78, 6, 10);
          ctx.fillRect(65, 78, 6, 10);
          hat(ctx);
          text(ctx, line, 64, 121, 'bold 12px Georgia', '#ffe08a');
        });
      }
      bunny(
        'cab_rabbit_a',
        '#2a6a4a',
        function (ctx) {
          ctx.strokeStyle = GOLD;
          ctx.lineWidth = 3;
          ctx.beginPath();
          ctx.arc(78, 60, 9, 0, TAU);
          ctx.moveTo(87, 62);
          ctx.lineTo(96, 96);
          ctx.stroke();
        },
        'SIR FLOPSWORTH'
      );
      bunny(
        'cab_rabbit_b',
        '#7a2a5a',
        function (ctx) {
          ctx.fillStyle = '#17151f';
          ctx.fillRect(34, 40, 60, 6);
          ctx.fillRect(48, 12, 32, 28);
          ctx.fillStyle = CRIMSON;
          ctx.fillRect(48, 32, 32, 6);
        },
        'WORE THE HAT'
      );
      paint('cab_drain', function (ctx) {
        ctx.fillStyle = '#d4e2ec';
        ctx.fillRect(0, 0, 128, 128);
        for (var i = 0; i < 4; i++)
          for (var j = 0; j < 4; j++) {
            ctx.fillStyle = (i * 3 + j) % 5 ? '#e6f0f6' : '#bcd8e8';
            ctx.fillRect(i * 32 + 1, j * 32 + 1, 30, 30);
          }
        ctx.fillStyle = '#4a5a6a';
        ctx.beginPath();
        ctx.arc(64, 64, 15, 0, TAU);
        ctx.fill();
        ctx.fillStyle = '#1a2430';
        for (i = -2; i <= 2; i++) ctx.fillRect(54, 62 + i * 5, 20, 2.4);
      });
      paint('cab_tally', function (ctx) {
        ctx.strokeStyle = '#fbf8f0';
        ctx.lineWidth = 3;
        for (var r = 0; r < 4; r++)
          for (var c = 0; c < 4; c++) {
            if (r === 3 && c > 1) break;
            var x = 8 + c * 30,
              y = 10 + r * 26;
            for (var k = 0; k < 4; k++) {
              ctx.beginPath();
              ctx.moveTo(x + k * 5, y);
              ctx.lineTo(x + k * 5 - 1, y + 17);
              ctx.stroke();
            }
            ctx.beginPath();
            ctx.moveTo(x - 4, y + 14);
            ctx.lineTo(x + 20, y + 3);
            ctx.stroke();
          }
        text(ctx, 'minutes', 96, 104, 'italic bold 17px Georgia', '#ffe08a');
      });
      paint('cab_cuffs', function (ctx) {
        ctx.fillStyle = '#184a60';
        ctx.fillRect(0, 0, 128, 128);
        for (var k = 0; k < 5; k++) {
          var s = 5 + k * 2.4,
            x = 14 + k * 25;
          ctx.strokeStyle = '#e4ecf4';
          ctx.lineWidth = 2.4 + k * 0.4;
          ctx.beginPath();
          ctx.arc(x, 46, s, 0, TAU);
          ctx.moveTo(x + s * 0.7, 46 + s * 0.7);
          ctx.arc(x, 48 + s * 2.6, s, 0, TAU);
          ctx.stroke();
          ctx.fillStyle = '#ffe08a';
          ctx.fillRect(x - 1.5, 14, 3, 20 - s * 0.6);
        }
        text(ctx, 'FLEA', 14, 112, 'bold 9px Verdana', '#ffe08a');
        text(ctx, 'ELEPHANT', 100, 112, 'bold 9px Verdana', '#ffe08a');
      });
      paint('cab_safes', function (ctx) {
        ctx.fillStyle = '#5a6480';
        ctx.fillRect(0, 0, 128, 128);
        for (var i = 0; i < 4; i++)
          for (var j = 0; j < 6; j++) {
            ctx.fillStyle = (i * 5 + j * 3) % 7 ? '#a8b4cc' : '#e8b83a';
            ctx.fillRect(3 + i * 31, 3 + j * 21, 28, 18);
            ctx.fillStyle = 'rgba(255,255,255,0.3)';
            ctx.fillRect(3 + i * 31, 3 + j * 21, 28, 3);
            ctx.fillStyle = '#26304a';
            ctx.beginPath();
            ctx.arc(11 + i * 31, 13 + j * 21, 3, 0, TAU);
            ctx.fill();
            ctx.fillRect(18 + i * 31, 9 + j * 21, 10, 5);
          }
      });
      paint('cab_flat_moon', function (ctx) {
        ctx.fillStyle = '#fff2c0';
        ctx.beginPath();
        ctx.arc(64, 58, 44, 0, TAU);
        ctx.fill();
        ctx.globalCompositeOperation = 'destination-out';
        ctx.beginPath();
        ctx.arc(84, 48, 38, 0, TAU);
        ctx.fill();
        ctx.globalCompositeOperation = 'source-over';
        ctx.fillStyle = '#17151f';
        ctx.beginPath();
        ctx.arc(40, 52, 4, 0, TAU);
        ctx.fill();
        ctx.strokeStyle = '#17151f';
        ctx.lineWidth = 3;
        ctx.beginPath();
        ctx.arc(46, 70, 9, 0.4, 2.2);
        ctx.stroke();
        ctx.fillStyle = '#ffe08a';
        star(ctx, 92, 50, 9);
        star(ctx, 104, 90, 6);
        star(ctx, 20, 110, 7);
      });
      paint('cab_flat_sea', function (ctx) {
        for (var r = 0; r < 5; r++) {
          ctx.fillStyle = r % 2 ? '#8ad8f0' : '#d8f4ff';
          ctx.beginPath();
          ctx.moveTo(0, 128);
          for (var x = 0; x <= 128; x += 4) ctx.lineTo(x, 28 + r * 21 + Math.sin(x / 8 + r) * 7);
          ctx.lineTo(128, 128);
          ctx.fill();
        }
        ctx.fillStyle = CRIMSON;
        ctx.fillRect(48, 16, 34, 12);
        ctx.fillStyle = '#fbf8f0';
        ctx.beginPath();
        ctx.moveTo(64, 0);
        ctx.lineTo(84, 16);
        ctx.lineTo(64, 16);
        ctx.fill();
      });

      // ---- out of doors
      paint('cab_cobble', function (ctx) {
        ctx.fillStyle = '#3f3d52';
        ctx.fillRect(0, 0, 128, 128);
        for (var r = 0; r < 8; r++)
          for (var c = -1; c < 8; c++) {
            var x = c * 17 + (r % 2) * 8,
              y = r * 16;
            ctx.fillStyle = ['#77738f', '#6a6684', '#858099', '#716d8a'][(r * 5 + c * 3 + 9) % 4];
            ctx.fillRect(x + 1, y + 1, 15, 14);
            ctx.fillStyle = 'rgba(255,255,255,0.13)';
            ctx.fillRect(x + 2, y + 2, 13, 3);
          }
      });
      paint('cab_sash', function (ctx) {
        ctx.fillStyle = '#f6eed8';
        ctx.fillRect(0, 0, 128, 14);
        ctx.fillRect(0, 116, 128, 12);
        ctx.fillRect(0, 0, 17, 128);
        ctx.fillRect(111, 0, 17, 128);
        ctx.fillStyle = 'rgba(170,30,60,0.8)';
        ctx.beginPath();
        ctx.moveTo(17, 14);
        ctx.lineTo(46, 14);
        ctx.quadraticCurveTo(40, 66, 17, 84);
        ctx.closePath();
        ctx.moveTo(111, 14);
        ctx.lineTo(82, 14);
        ctx.quadraticCurveTo(88, 66, 111, 84);
        ctx.closePath();
        ctx.fill();
        ctx.fillStyle = '#f6eed8';
        ctx.fillRect(17, 60, 94, 7);
        ctx.fillRect(61, 14, 6, 102);
      });
      paint('cab_knives', function (ctx) {
        ctx.strokeStyle = 'rgba(251,248,240,0.9)';
        ctx.lineWidth = 2.4;
        ctx.beginPath();
        ctx.arc(64, 26, 12, 0, TAU);
        ctx.moveTo(50, 42);
        ctx.lineTo(78, 42);
        ctx.lineTo(82, 84);
        ctx.lineTo(74, 122);
        ctx.lineTo(54, 122);
        ctx.lineTo(46, 84);
        ctx.closePath();
        ctx.stroke();
        [
          [44, 16, 0.6],
          [86, 18, -0.7],
          [34, 46, 1.2],
          [94, 48, -1.2],
          [32, 78, 1.5],
          [98, 80, -1.6],
          [40, 108, 1.9],
          [90, 110, -1.9],
          [64, 6, 0]
        ].forEach(function (q) {
          ctx.save();
          ctx.translate(q[0], q[1]);
          ctx.rotate(q[2]);
          ctx.fillStyle = '#e4ecf4';
          ctx.fillRect(-2, -2, 4, 13);
          ctx.fillStyle = CRIMSON;
          ctx.fillRect(-2.6, -12, 5.2, 11);
          ctx.restore();
        });
      });
    })();

  // ============================================================ the cards
  /* What the whole script knows of the case: every guest's card (0..51:
     spades, hearts, diamonds, clubs), which one is ours, when a cabinet last
     took somebody, how hard the pack is being shuffled. */
  var Club = { cards: {}, mine: null, flash: {}, storm: 0, known: [] };
  function cardOf(n) {
    return { suit: SUITS[(n / 13) | 0], rank: RANKS[n % 13] };
  }
  function cardText(n) {
    var c = cardOf(n);
    return c.rank + ' ' + SIGN[c.suit];
  }

  // ================================================================ rigs
  var Rigs = global.Rigs,
    W = global.WdRig;
  if (Rigs && W)
    (function () {
      var frame = Rigs.frame,
        child = Rigs.child,
        point = Rigs.point,
        hash = Rigs.hash,
        approach = Rigs.approach;
      var person = W.person,
        flame = W.flame,
        puff = W.puff,
        dist = W.dist,
        mix = W.mix,
        smooth = W.smooth,
        clamp = W.clamp,
        lerp = W.lerp,
        pose = W.pose,
        grip = W.grip,
        HATS = W.HATS,
        WEAR = W.WEAR,
        PROPS = W.PROPS;
      var PI = Math.PI;
      var STARS = ['#ffe08a', '#ff8ac8', '#8ad8ff', '#a8ffb8', '#ffffff'];

      function eyeOf(ctx) {
        var v = ctx.viewer ? ctx.viewer() : null;
        return v && v.eye ? v.eye : null;
      }
      /* Out of sight from here: too far off, or a floor or two away. */
      function hid(pen, p, far, dy) {
        var e = pen.eye;
        return !!e && (Math.abs(p[1] - e[1]) > (dy || 15) || Math.hypot(p[0] - e[0], p[2] - e[2]) > (far || 62));
      }
      function nearest(ctx, p, r) {
        var list = ctx.players ? ctx.players() : [],
          best = null,
          d = r;
        for (var i = 0; i < list.length; i++) {
          var q = dist(list[i].pos, p);
          if (q < d) {
            d = q;
            best = list[i];
          }
        }
        return best;
      }
      function shuffled(ctx) {
        var tw = ctx.twist ? ctx.twist() : null;
        return !!(tw && tw.on);
      }
      function say(ctx, name, p, vol) {
        if (ctx.sound) ctx.sound(name, p, vol);
      }

      // ---- the things a conjurer has
      function card(pen, f, n, h, o) {
        var c = cardOf(n),
          w = h * 0.7;
        pen.part(f, 'box', [0, 0, 0.012 * h], [w, h, 0.02 * h], INK[c.suit], { dec: 'cab_c_' + c.rank });
        if (!o || !o.plain)
          pen.part(child(f, [0, 0, -0.012 * h], 0, PI, 0), 'box', [0, 0, 0], [w, h, 0.02 * h], CRIMSON, {
            dec: 'cab_back'
          });
      }
      function back(pen, f, h) {
        pen.part(f, 'box', [0, 0, 0], [h * 0.7, h, 0.03 * h], CRIMSON, { dec: 'cab_back' });
      }
      function topHat(pen, f, r, h, band, up) {
        var s = up ? -1 : 1;
        pen.part(f, 'cyl', [0, up ? h - 0.05 * h : 0.05 * h, 0], [r * 3, h * 0.09, r * 2.8], SHEEN);
        pen.part(f, 'cyl', [0, h * 0.5, 0], [r * 2, h, r * 2], JET);
        pen.part(
          f,
          'cyl',
          [0, h * (up ? 0.74 : 0.26), 0],
          [r * 2 + 0.08 * r, h * 0.24, r * 2 + 0.08 * r],
          band || CRIMSON
        );
        return s;
      }
      /* A white glove with nobody in it: ``curl`` 0 open .. 1 a fist, the palm
       towards +z, the fingers up. */
      function glove(pen, f, s, curl, side) {
        curl = curl || 0;
        side = side || 1;
        pen.part(f, 'rbox', [0, 0.1 * s, 0], [0.9 * s, 0.95 * s, 0.42 * s], WHITE);
        pen.part(f, 'rbox', [0, -0.52 * s, 0], [0.98 * s, 0.34 * s, 0.56 * s], WHITE);
        for (var k = 0; k < 4; k++) {
          var g = child(f, [(-0.33 + k * 0.22) * s, 0.52 * s, 0], curl * 1.5, 0, (k - 1.5) * -0.06 * (1 - curl));
          pen.part(g, 'rbox', [0, 0.26 * s, 0], [0.2 * s, 0.6 * s, 0.24 * s], WHITE);
        }
        var th = child(f, [side * 0.46 * s, 0.0, 0.04 * s], curl * 0.7, 0, -side * (0.9 - curl * 0.5));
        pen.part(th, 'rbox', [0, 0.24 * s, 0], [0.22 * s, 0.56 * s, 0.24 * s], WHITE);
      }
      var mixed = {};
      function mixHex(a, b, k) {
        k = Math.round(clamp(k, 0, 1) * 16) / 16;
        var key = a + b + k;
        if (mixed[key]) return mixed[key];
        var out = '#';
        for (var i = 1; i < 7; i += 2)
          out += (
            '0' + Math.round(lerp(parseInt(a.substr(i, 2), 16), parseInt(b.substr(i, 2), 16), k)).toString(16)
          ).slice(-2);
        return (mixed[key] = out);
      }
      function star(pen, f, at, s, c, o) {
        pen.part(f, 'star', at, [s, s, s * 0.16], c, mix({ m: 'neon' }, o));
      }
      function sparkle(pen, p, t, n, r, h, cols, seed) {
        for (var i = 0; i < n; i++) {
          var u = (t * 0.45 + hash(i * 3.1 + (seed || 0))) % 1,
            a = hash(i * 7.7 + (seed || 0)) * TAU + t * 0.6;
          var s = 0.34 * Math.sin(u * PI);
          if (s < 0.03) continue;
          pen.part(
            frame(
              [
                p[0] + Math.cos(a) * r * (0.4 + 0.6 * hash(i)),
                p[1] + u * h,
                p[2] + Math.sin(a) * r * (0.4 + 0.6 * hash(i))
              ],
              t * 2 + i,
              1
            ),
            'star',
            [0, 0, 0],
            [s, s, 0.08],
            cols[i % cols.length],
            { m: 'neon' }
          );
        }
      }
      // ---- animals: boxes, all of them
      var WHITE_FUR = '#f8f5ee',
        PINK = '#ffa8c4';
      /* A rabbit ``s`` big sitting at ``f``: hop 0..1 is how far through a hop
       it is, ear a twitch, up 0..1 sat up on its haunches. */
      function rabbit(pen, f, s, t, o) {
        o = o || {};
        var c = o.c || WHITE_FUR,
          hop = o.hop === undefined ? -1 : o.hop,
          up = o.up || 0;
        var g = child(
          f,
          [0, hop >= 0 ? Math.sin(hop * PI) * 0.9 * s : 0, 0],
          hop >= 0 ? (hop - 0.5) * 0.7 : 0,
          0,
          0,
          s
        );
        pen.part(child(g, [0, 0.42, -0.1], -up * 0.9, 0, 0), 'box', [0, 0.1, 0], [0.78, 0.74, 1.12], c);
        pen.part(g, 'box', [0, 0.46, -0.72], [0.3, 0.3, 0.26], '#ffffff');
        for (var k = -1; k <= 1; k += 2) {
          pen.part(g, 'box', [k * 0.34, 0.14, -0.2 - (hop >= 0 ? Math.cos(hop * PI) * 0.25 : 0)], [0.24, 0.28, 0.7], c);
          pen.part(
            g,
            'box',
            [k * 0.2, up ? 0.8 : 0.14, 0.42 + (hop >= 0 ? Math.cos(hop * PI) * 0.2 : 0)],
            [0.18, 0.3, 0.24],
            c
          );
        }
        var h = child(g, [0, 0.92 + up * 0.42, 0.42 - up * 0.2], o.nod || 0, o.look || 0, 0);
        pen.part(h, 'box', [0, 0.1, 0.06], [0.62, 0.56, 0.62], c);
        pen.part(h, 'box', [0, 0.02, 0.38], [0.16, 0.12, 0.06], PINK);
        if (pen.near) {
          for (k = -1; k <= 1; k += 2) {
            pen.part(h, 'box', [k * 0.18, 0.18, 0.38], [0.1, 0.14, 0.04], '#241a24');
            pen.part(h, 'box', [k * 0.06, -0.1, 0.38], [0.1, 0.12, 0.04], '#ffffff');
          }
        }
        for (k = -1; k <= 1; k += 2) {
          var tw = Math.sin(t * 1.7 + k + s * 9) > 0.93 ? 0.35 : 0;
          var e = child(h, [k * 0.17, 0.36, -0.08], -0.12 + (o.ears || 0), 0, k * (-0.12 - tw));
          pen.part(e, 'box', [0, 0.42, 0], [0.2, 0.86, 0.12], c);
          if (pen.near) pen.part(e, 'box', [0, 0.42, 0.07], [0.1, 0.62, 0.03], PINK);
        }
        if (o.hat) topHat(pen, child(h, [0, 0.36, 0.02], 0, 0, 0.12), 0.24, 0.44, CRIMSON);
        return h;
      }
      function dove(pen, f, t, s, fly) {
        var g = child(f, [0, 0, 0], 0, 0, 0, s);
        pen.part(g, 'box', [0, 0.42, 0], [0.5, 0.46, 0.92], '#ffffff');
        pen.part(
          g,
          'box',
          [0, 0.78, 0.46 + (fly ? 0.1 : Math.max(0, Math.sin(t * 5)) * 0.08)],
          [0.32, 0.34, 0.34],
          '#ffffff'
        );
        pen.part(g, 'box', [0, 0.76, 0.7], [0.1, 0.09, 0.16], '#f0a030');
        pen.part(g, 'box', [0, 0.44, -0.66], [0.44, 0.1, 0.5], '#e8ecf4');
        if (fly) {
          var flap = Math.sin(t * 17) * 0.85;
          pen.part(child(g, [0.24, 0.56, 0], 0, 0, flap), 'box', [0.62, 0, -0.04], [1.24, 0.07, 0.62], '#f4f7ff');
          pen.part(child(g, [-0.24, 0.56, 0], 0, 0, -flap), 'box', [-0.62, 0, -0.04], [1.24, 0.07, 0.62], '#f4f7ff');
        } else {
          for (var k = -1; k <= 1; k += 2) {
            pen.part(g, 'box', [k * 0.27, 0.46, -0.06], [0.08, 0.34, 0.76], '#e8ecf4');
            pen.part(g, 'box', [k * 0.12, 0.09, 0.04], [0.06, 0.2, 0.06], '#f0a030');
          }
        }
      }
      function cat(pen, f, t, c, o) {
        o = o || {};
        var eye = t % 4.3 < 0.14 ? 0.03 : 0.12;
        pen.part(f, 'box', [0, 0.7, -0.1], [0.86, 1.3, 1.0], c);
        pen.part(f, 'box', [0, 0.16, 0.42], [0.8, 0.3, 0.5], c);
        var h = child(f, [0, 1.5, 0.18], o.nod || 0, o.look || 0, 0);
        pen.part(h, 'box', [0, 0.16, 0.08], [0.84, 0.7, 0.72], c);
        for (var k = -1; k <= 1; k += 2) {
          pen.part(h, 'box', [k * 0.28, 0.6, 0.02], [0.22, 0.3, 0.14], c);
          pen.part(h, 'box', [k * 0.2, 0.22, 0.45], [0.14, eye, 0.04], '#b8ff4a', { m: 'neon' });
        }
        pen.part(h, 'box', [0, 0.04, 0.46], [0.12, 0.08, 0.05], PINK);
        pen.part(
          child(f, [0, 0.2, -0.56], -0.5 + Math.sin(t * 1.3) * 0.15, Math.sin(t * 1.9) * 0.7, 0),
          'box',
          [0, 0, -0.55],
          [0.18, 0.18, 1.1],
          c
        );
        return h;
      }
      var TOPPER = { hat: 'tophat', hatColour: JET, band: CRIMSON };
      function conjurer(o) {
        return mix({ wear: [WEAR.bowtie('#fbf8f0'), WEAR.waistcoat('#1c1a26')] }, TOPPER, o);
      }

      // ============================================== the cabinets, the cards
      /* What is inside a cabinet: stars going round and down, faster for a
       moment when it has taken somebody. */
      Rigs.register('cabinet_swirl', function (spec) {
        var f0 = frame(spec.p, spec.yaw, 1),
          hot = 0,
          seen = 0;
        return {
          radius: 14,
          update: function (dt) {
            var n = Club.flash[spec.key] || 0;
            if (n !== seen) {
              seen = n;
              hot = 1;
            }
            hot = Math.max(0, hot - dt * 0.9);
          },
          draw: function (pen, t) {
            if (hid(pen, spec.p, 90, 34)) return;
            var spin = t * 0.8 - hot * hot * 9,
              n = pen.near ? 13 : 6;
            for (var i = 0; i < n; i++) {
              var u = (hash(i * 5.3) + t * 0.1 + (1 - hot) * 0.6 * (seen ? 1 : 0)) % 1,
                a = spin + i * 2.4,
                r = 2.3 * (0.35 + 0.65 * u);
              var s = (0.34 + hot * 0.6) * (0.5 + hash(i) * 0.8);
              star(
                pen,
                child(f0, [Math.sin(a) * r, 9.4 * (1 - u), Math.cos(a) * r * 0.62 - 0.2], 0, a, t + i),
                [0, 0, 0],
                s,
                i % 3 ? spec.glow : '#ffffff'
              );
            }
            pen.part(child(f0, [0, 0.1, 0.1], 0, t * 0.5, 0), 'torus', [0, 0, 0], [6.0, 0.3, 4.6], spec.glow, {
              m: 'neon'
            });
            if (hot > 0.05) pen.part(f0, 'box', [0, 5, 0.4], [6, 9.4, 3.8], spec.glow, { m: 'neon', a: 0.45 * hot });
          }
        };
      });

      /* The whole pack going up the well: out of the giant's box at the
       bottom, round and round past every floor, into the hat.  In the
       shuffle they fly wide. */
      Rigs.register('cabinet_deck', function (spec, ctx) {
        var wide = 0,
          lo = spec.p[1] + 6.2,
          hi = spec.top;
        return {
          radius: 90,
          at: [spec.p[0], (lo + hi) / 2, spec.p[2]],
          update: function (dt) {
            wide = approach(wide, shuffled(ctx) ? 1 : 0, 1.6, dt);
          },
          draw: function (pen, t) {
            var eye = pen.eye || spec.p;
            if (Math.hypot(eye[0] - spec.p[0], eye[2] - spec.p[2]) > 40 && eye[1] < 60) return;
            var speed = 0.022 + wide * 0.02;
            for (var k = 0; k < 52; k++) {
              var u = (k / 52 + t * speed) % 1,
                y = lo + (hi - lo) * u;
              if (Math.abs(y - eye[1]) > 46) continue;
              var a = u * TAU * 5.5 + t * 0.12;
              var r =
                spec.r * smooth(u / 0.07) * smooth((1 - u) / 0.05) * (1 + wide * 0.34 * Math.sin(k * 2.3 + t * 3));
              var f = frame(
                [
                  spec.p[0] + Math.sin(a) * r,
                  y + Math.sin(t * 2 + k) * 0.25 * (1 + wide * 4),
                  spec.p[2] + Math.cos(a) * r
                ],
                a,
                1
              );
              card(
                pen,
                child(
                  f,
                  [0, 0, 0],
                  Math.sin(t * 0.9 + k * 1.7) * (0.35 + wide * 2.6),
                  Math.sin(t * 0.7 + k) * 0.5 + wide * t * 4 * (hash(k) - 0.5),
                  (hash(k) - 0.5) * 0.7
                ),
                k,
                2.5
              );
            }
            // stars after them
            if (pen.near) sparkle(pen, [spec.p[0], lo - 1, spec.p[2]], t, 14, 4.4, 26, STARS, 4);
          }
        };
      });

      /* "Is this your card?" -- it is. */
      Rigs.register('cabinet_yourcard', function (spec, ctx) {
        return {
          radius: 14,
          draw: function (pen, t) {
            if (hid(pen, spec.p, 70)) return;
            var c = t % 11,
              turn = c < 1.4 ? smooth(c / 1.4) : c > 8.6 ? 1 - smooth((c - 8.6) / 1.4) : 1;
            var f = frame([spec.p[0], spec.p[1], spec.p[2] + 0.16 + Math.sin(turn * PI) * 1.2], PI * (1 - turn), 1);
            card(pen, f, Club.mine === null ? 26 + 6 : Club.mine, spec.h);
            if (Club.mine !== null && turn > 0.98 && pen.near) {
              var s = cardOf(Club.mine).suit;
              for (var k = -1; k <= 1; k += 2)
                pen.part(
                  child(f, [k * spec.h * 0.23, -k * spec.h * -0.36, 0.14], 0, 0, s === 'spade' ? PI : 0),
                  s === 'club' ? 'shamrock' : s === 'diamond' ? 'box' : 'heart',
                  [0, 0, 0],
                  [0.8, 0.8, 0.1],
                  INK[s],
                  s === 'diamond' ? { rz: PI / 4 } : null
                );
            }
          }
        };
      });

      // ================================================ the hall, the hat check
      Rigs.register('cabinet_crystal', function (spec) {
        return {
          radius: 10,
          draw: function (pen, t) {
            if (hid(pen, spec.p, 60)) return;
            for (var i = 0; i < 7; i++) {
              var a = t * (0.7 + i * 0.13) + i * 2.1,
                e = t * 0.5 + i;
              star(
                pen,
                frame(
                  [
                    spec.p[0] + Math.cos(a) * Math.cos(e) * 1.2,
                    spec.p[1] + Math.sin(e) * 1.1,
                    spec.p[2] + Math.sin(a) * Math.cos(e) * 1.2
                  ],
                  a,
                  1
                ),
                [0, 0, 0],
                0.4,
                STARS[i % 5]
              );
            }
            pen.part(frame(spec.p, 0, 1), 'sph', [0, 0, 0], [4.6, 4.6, 4.6], '#c8a8ff', {
              m: 'neon',
              a: 0.1 + 0.05 * Math.sin(t * 2)
            });
          }
        };
      });

      /* A hat, the wrong way up, that has something in it: a rabbit mostly.
       It comes up, has a look round and goes down again. */
      Rigs.register('cabinet_hatpop', function (spec, ctx) {
        var s = (spec.s || 1) * 1.7,
          seed = spec.seed || 0;
        return {
          radius: 14,
          draw: function (pen, t) {
            if (hid(pen, spec.p, 60)) return;
            var T = 8 + (seed % 3),
              c = (t + seed * 2.7) % T,
              n = Math.floor((t + seed * 2.7) / T);
            var up = smooth((c - 0.6) / 0.5) * (1 - smooth((c - T + 1.4) / 0.4)),
              what = Math.floor(hash(n + seed * 9) * 8);
            if (up <= 0.01) return;
            var f = frame(
              [spec.p[0], spec.p[1] - 1.9 * s + up * 1.7 * s, spec.p[2]],
              spec.yaw + Math.sin(c * 1.1) * 0.7,
              1
            );
            if (what < 5) {
              var h = rabbit(pen, f, s, t, {
                up: 1,
                look: Math.sin(c * 1.7) * 0.8,
                nod: Math.sin(c * 2.9) * 0.15,
                hat: what === 0
              });
              if (what === 1 && pen.near)
                pen.part(child(h, [0, 0, 0.5], 0, 0, 1.4), 'box', [0, 0, 0], [0.16, 0.7, 0.16], '#ff8a2a');
            } else if (what === 5) {
              for (var k = 0; k < 7; k++) {
                var a = k * 0.9;
                pen.rod(
                  point(f, [0, 0.6 * s, 0]),
                  point(f, [Math.cos(a) * 0.5 * s, (1.7 + (k % 3) * 0.2) * s, Math.sin(a) * 0.5 * s]),
                  0.08,
                  '#2a9a4a'
                );
                pen.part(
                  f,
                  'flower',
                  [Math.cos(a) * 0.5 * s, (1.75 + (k % 3) * 0.2) * s, Math.sin(a) * 0.5 * s],
                  [0.6 * s, 0.6 * s, 0.1],
                  ['#ff7ab8', '#ffd24a', '#c88aff', '#ff6a4a'][k % 4],
                  { rx: -0.6 }
                );
              }
            } else if (what === 6) {
              pen.part(
                child(f, [0, 1.4 * s, 0], 0, c * 2, 0),
                'sph',
                [0, 0, 0],
                [1.3 * s, 1.3 * s, 1.3 * s],
                '#17151f'
              );
              for (k = 0; k < 3; k++)
                pen.part(
                  child(f, [0, 1.4 * s, 0], 0, c * 2, 0),
                  'sph',
                  [0.1 * s * (k - 1), 0.34 * s, 0.5 * s],
                  [0.14 * s, 0.14 * s, 0.14 * s],
                  '#4a4a5a'
                );
            } else {
              glove(pen, child(f, [0, 1.5 * s, 0], 0, 0, Math.sin(c * 6) * 0.35), 0.9 * s, 0);
            }
            if (c < 1.3) sparkle(pen, spec.p, t * 2, 8, 1.2 * s, 2.4 * s, STARS, n);
          }
        };
      });

      // ============================================================ the library
      /* Books that fly: a flock of them, their covers for wings, round and
       round the room and up past the gallery. */
      Rigs.register('cabinet_books', function (spec) {
        var cols = ['#c8283c', '#2a62c8', '#1f9a5a', '#e8a82a', '#7a3ab8', '#e8642a', '#1c8f94'];
        return {
          radius: 30,
          draw: function (pen, t) {
            if (hid(pen, spec.p, 58, 18)) return;
            for (var i = 0; i < spec.n; i++) {
              var sp = 0.24 + hash(i) * 0.12,
                a = t * sp * (i % 2 ? 1 : -1) + i * 1.9,
                r = spec.r * (0.45 + 0.4 * hash(i * 3));
              var y = spec.p[1] + Math.sin(t * 0.31 + i * 1.3) * 5.4,
                x = spec.p[0] + Math.cos(a) * r,
                z = spec.p[2] + Math.sin(a) * r * 0.8;
              var glide = Math.sin(t * 0.9 + i * 2) > 0.3 ? 0.25 : 1,
                flap = 0.35 + Math.sin(t * 9 + i) * 0.75 * glide;
              var f = child(frame([x, y, z], i % 2 ? -a : -a + PI, 1), [0, 0, 0], 0.15, 0, 0);
              var c = cols[i % 7];
              for (var k = -1; k <= 1; k += 2) {
                var w = child(f, [k * 0.08, 0, 0], 0, 0, k * flap);
                pen.part(w, 'box', [k * 0.72, 0, 0], [1.4, 0.12, 1.9], c);
                pen.part(w, 'box', [k * 0.66, 0.11, 0], [1.24, 0.12, 1.72], '#fbf4e0');
              }
            }
          }
        };
      });

      /* The case that turns.  It looks like one more bookcase until somebody
       comes up to it: then it swings round on its middle and lets them by. */
      Rigs.register('cabinet_turning', function (spec, ctx) {
        var open = 0,
          was = false;
        return {
          radius: 14,
          update: function (dt) {
            var by = !!nearest(ctx, [spec.p[0], spec.p[1] + 1, spec.p[2]], 9.5);
            if (by !== was) {
              was = by;
              say(ctx, 'wd_creak', spec.p, 0.6);
            }
            open = approach(open, by ? 1 : 0, by ? 5 : 1.6, dt);
          },
          draw: function (pen, t) {
            if (hid(pen, spec.p, 60)) return;
            var f = frame(spec.p, open * PI * 0.5, 1),
              w = spec.w - 0.24,
              h = spec.h - 0.12;
            pen.part(f, 'box', [0, h / 2 + 0.04, 0], [w, h, 0.9], '#472a1a');
            pen.part(f, 'box', [0, h / 2 + 0.1, 0.47], [w - 0.5, h - 0.7, 0.06], '#7a4a2c', { dec: 'cab_books' });
            pen.part(
              child(f, [0, 0, 0], 0, PI, 0),
              'box',
              [0, h / 2 + 0.1, 0.47],
              [w - 0.5, h - 0.7, 0.06],
              '#7a4a2c',
              { dec: 'cab_books' }
            );
            // the one book that is out of line
            pen.part(f, 'box', [0.9, 4.9, 0.62 + (1 - open) * 0.12], [0.34, 1.5, 0.5], '#ffd24a');
          }
        };
      });

      // ========================================================== the card room
      Rigs.register('cabinet_players', function (spec) {
        var seed = spec.seed || 0,
          looks = ['tophat', 'bowler', null, 'boater'];
        return {
          radius: 12,
          draw: function (pen, t) {
            if (hid(pen, spec.p, 58)) return;
            for (var k = 0; k < 4; k++) {
              if ((k + seed) % 4 === 3) continue;
              var a = (k * PI) / 2 + PI,
                ph = t + k * 1.7 + seed * 3;
              // the chair at 0 is on the -z side of the table, looking +z
              var f = frame([spec.p[0] + Math.sin(a) * spec.r, spec.p[1], spec.p[2] + Math.cos(a) * spec.r], a + PI, 1);
              var play = Math.max(0, Math.sin(ph * 0.55)) > 0.96 ? 1 : 0;
              var o = mix(pose('idle', ph, k), {
                sit: 'chair',
                seat: spec.seat,
                aimL: grip(1, 0.35, 1.25),
                aimR: play ? [-0.2, 1.1, 1.9] : grip(-1, -0.45, 1.05),
                holdL: 'x',
                nod: 0.22 + Math.sin(ph * 0.4) * 0.12,
                turn: Math.sin(ph * 0.3) * 0.5,
                hat: looks[(k + seed) % 4],
                hatColour: '#1c1a26',
                t: t
              });
              o.holdL = PROPS.cards;
              person(pen, f, o);
            }
          }
        };
      });

      /* The castle: up it goes, a card at a time; somebody breathes; down it
       comes.  Four storeys of it, and every time the last two cards. */
      Rigs.register('cabinet_castle', function (spec, ctx) {
        var H = 1.36,
          LEAN = 0.32,
          list = [],
          N = 4,
          fell = 0;
        for (var r = 0; r < N; r++) {
          var y = r * H * 0.97,
            m = N - r;
          for (var k = 0; k < m; k++) {
            var x = (k - (m - 1) / 2) * 1.12;
            list.push({ p: [x - 0.24, y + H * 0.47, 0], rz: -LEAN });
            list.push({ p: [x + 0.24, y + H * 0.47, 0], rz: LEAN });
          }
          for (k = 0; k < m - 1; k++) list.push({ p: [(k - (m - 2) / 2) * 1.12, y + H * 0.95, 0], rz: PI / 2 });
        }
        var each = 0.85,
          build = list.length * each,
          T = build + 9;
        return {
          radius: 12,
          draw: function (pen, t) {
            if (hid(pen, spec.p, 58)) return;
            var c = t % T,
              drop = c - build - 5.2,
              f = frame(spec.p, 0.5 + Math.sin(t * 0.05) * 0.2, 1);
            var n = Math.floor(t / T);
            if (drop > 0 && drop < 0.2 && fell !== n) {
              fell = n;
              say(ctx, 'wd_cabinet_riffle', spec.p, 0.7);
            }
            for (var i = 0; i < list.length; i++) {
              var q = list[i],
                u = clamp((c - i * each) / 0.7, 0, 1);
              if (u <= 0) break;
              var e = smooth(u),
                at = q.p,
                rz = q.rz,
                rx = 0,
                ry = 0,
                p = [at[0], at[1] + (1 - e) * 2.2, at[2] + (1 - e) * 3.4];
              if (drop > 0) {
                // from the top down, each its own way
                var d = Math.max(0, drop - (list.length - i) * 0.018),
                  v = hash(i * 4.1) - 0.5,
                  w = hash(i * 2.7) - 0.5;
                p = [
                  at[0] + v * 5 * Math.min(d, 0.6),
                  Math.max(0.05 + i * 0.012, at[1] + 2.2 * d - 13 * d * d),
                  at[2] + w * 5 * Math.min(d, 0.6)
                ];
                var land = p[1] <= 0.06 + i * 0.012 ? 1 : 0;
                rx = land ? PI / 2 : d * 9 * w;
                rz = land ? v * 6 : rz + d * 7 * v;
                if (drop > 3.2) p[1] -= (drop - 3.2) * 0.3;
              } else if (u < 1) ry = (1 - e) * 3;
              var g = child(f, p, rx, ry, 0);
              card(
                pen,
                child(g, [0, 0, 0], 0, PI / 2, 0).r ? child(child(g, [0, 0, 0], 0, 0, rz), [0, 0, 0], 0, PI / 2, 0) : g,
                (i * 11) % 52,
                H
              );
            }
          }
        };
      });

      /* A pack in a pair of gloves with nobody in them: a riffle, a bridge, the
       whole pack from hand to hand like water. */
      function handToHand(pen, f, t, n, gap, h, seed) {
        var c = t % 9,
          wave = c < 6 ? Math.sin((c / 6) * PI) : 0;
        var g = gap * (0.35 + 0.65 * wave);
        glove(pen, child(f, [-g - 0.3, 0.3 + wave * 0.3, 0], 0.1, PI * 0.5, -0.5), h * 1.1, 0.35, 1);
        glove(pen, child(f, [g + 0.3, 0.3 - wave * 0.2, 0], 0.1, -PI * 0.5, 0.5), h * 1.1, 0.35, -1);
        for (var i = 0; i < n; i++) {
          var u = (i / n + t * 0.9 * (wave > 0.05 ? 1 : 0)) % 1,
            x = lerp(-g, g, u),
            y = 0.5 + Math.sin(u * PI) * 1.9 * wave + (1 - wave) * i * 0.012 * h;
          card(
            pen,
            child(f, [x, y, 0], -0.4 + (1 - wave) * -1.1, 0.2, Math.cos(u * PI) * 1.1 * wave),
            (i * 7 + (seed || 0)) % 52,
            h
          );
        }
      }
      Rigs.register('cabinet_selfshuffle', function (spec) {
        return {
          radius: 8,
          draw: function (pen, t) {
            if (hid(pen, spec.p, 50)) return;
            handToHand(pen, frame(spec.p, Math.sin(t * 0.2) * 0.6 + 0.4, 1), t, 20, 1.9, 0.86, 3);
          }
        };
      });

      // ======================================================== the dining room
      /* The thirteenth guest: a cat, in a napkin, who looks at whoever comes in. */
      Rigs.register('cabinet_cat', function (spec, ctx) {
        var look = 0;
        return {
          blocks: true,
          radius: 8,
          update: function (dt) {
            var e = eyeOf(ctx),
              w = 0;
            if (e && dist(e, spec.p) < 26) {
              w = Math.atan2(e[0] - spec.p[0], e[2] - spec.p[2]) - spec.yaw;
              w = clamp(Math.atan2(Math.sin(w), Math.cos(w)), -1.3, 1.3);
            }
            look = approach(look, w, 3, dt);
          },
          draw: function (pen, t) {
            if (hid(pen, spec.p, 58)) return;
            var f = frame(spec.p, spec.yaw, 1.15);
            cat(pen, f, t, '#17151f', { look: look, nod: Math.sin(t * 0.4) * 0.06 });
            pen.part(f, 'box', [0, 1.02, 0.5], [0.72, 0.62, 0.08], '#ffffff');
            pen.part(f, 'box', [0, 1.3, 0.3], [0.92, 0.16, 0.8], '#ffffff');
          }
        };
      });
      /* A silver cover that lifts itself: what was under it last time is not
       what is under it now. */
      Rigs.register('cabinet_cloche', function (spec, ctx) {
        var seed = spec.seed || 0,
          rang = -1;
        return {
          radius: 8,
          draw: function (pen, t) {
            if (hid(pen, spec.p, 58)) return;
            var T = 9.5,
              ph = t + seed * 4.6,
              c = ph % T,
              n = Math.floor(ph / T),
              up = smooth((c - 2) / 0.8) * (1 - smooth((c - 7.2) / 0.7));
            var what = Math.floor(hash(n * 1.7 + seed) * 5),
              f = frame(spec.p, 0, 1);
            if (up > 0.02) {
              if (c > 2 && c < 2.2 && rang !== n) {
                rang = n;
                say(ctx, 'wd_clink', spec.p, 0.35);
              }
              if (what === 0) {
                pen.part(f, 'rbox', [0, 0.4, 0], [1.3, 0.7, 0.9], '#c87a34');
                for (var k = -1; k <= 1; k += 2)
                  pen.part(
                    child(f, [k * 0.5, 0.5, 0.3], 0.6, 0, k * 0.5),
                    'cyl',
                    [0, 0.25, 0],
                    [0.24, 0.6, 0.24],
                    '#d89048'
                  );
              } else if (what === 1) rabbit(pen, f, 0.9, t, { up: 0.7, look: Math.sin(t) * 0.6, nod: 0.1 });
              else if (what === 2) {
                topHat(pen, f, 0.46, 0.8, EMERALD);
              } else if (what === 3) {
                var g = frame([spec.p[0], spec.p[1], spec.p[2]], 0, 0.62);
                pen.part(g, 'hemi', [0, 0.62, 0], [2.1, 1.1, 2.1], '#dfe6f0', { m: 'metal' });
                pen.part(g, 'sph', [0, 1.2, 0], [0.3, 0.3, 0.3], GOLD, { m: 'metal' });
              }
              // (and sometimes: nothing at all)
            }
            var h = child(f, [Math.sin(c * 1.3) * 0.2 * up, up * 2.5, 0], 0, 0, Math.sin(c * 1.9) * 0.12 * up);
            pen.part(h, 'hemi', [0, 0.62, 0], [2.0, 1.15, 2.0], '#dfe6f0', { m: 'metal' });
            pen.part(h, 'cyl', [0, 0.08, 0], [2.1, 0.12, 2.1], '#c8d0dc', { m: 'metal' });
            pen.part(h, 'sph', [0, 1.34, 0], [0.34, 0.34, 0.34], GOLD, { m: 'metal' });
            if (up > 0.2) glove(pen, child(h, [0, 1.95, 0], PI, 0, 0), 0.8, 0.8);
          }
        };
      });
      Rigs.register('cabinet_candles', function (spec) {
        return {
          radius: 24,
          draw: function (pen, t) {
            if (hid(pen, spec.p, 58)) return;
            for (var i = 0; i < spec.n; i++) {
              var p = [
                spec.p[0] + (hash(i * 3.3) - 0.5) * spec.w,
                spec.p[1] + (hash(i * 5.9) - 0.4) * 4 + Math.sin(t * 0.8 + i * 1.9) * 0.35,
                spec.p[2] + (hash(i * 8.1) - 0.5) * spec.d
              ];
              var f = frame(p, 0, 1);
              pen.part(f, 'cyl', [0, 0, 0], [0.34, 1.3, 0.34], '#fbf4e0');
              pen.part(f, 'cyl', [0, -0.62, 0], [0.5, 0.16, 0.5], '#f0e4c0');
              flame(pen, [p[0], p[1] + 0.65, p[2]], 0.9, t, i);
            }
          }
        };
      });
      Rigs.register('cabinet_bluefire', function (spec) {
        return {
          radius: 8,
          draw: function (pen, t) {
            if (hid(pen, spec.p, 58)) return;
            for (var i = 0; i < 9; i++) {
              var k = 0.75 + 0.3 * Math.sin(t * (7 + i) + i * 2.3),
                z = (i - 4) * 0.42;
              pen.part(
                frame([spec.p[0] + (i % 2) * 0.3, spec.p[1], spec.p[2] + z], 0, 1),
                'cone',
                [0, 0.8 * k, 0],
                [0.8, 1.9 * k * (1 - Math.abs(i - 4) * 0.1), 0.7],
                ['#4ab8ff', '#8affea', '#c8a0ff'][i % 3],
                { m: 'neon' }
              );
            }
            sparkle(pen, spec.p, t, 7, 1.4, 3.6, ['#8affea', '#c8e8ff'], 2);
            pen.part(frame(spec.p, 0, 1), 'sph', [-0.6, 1.4, 0], [5, 5, 6], '#5ac8ff', { m: 'neon', a: 0.1 });
          }
        };
      });
      Rigs.register('cabinet_pendulum', function (spec) {
        return {
          radius: 5,
          draw: function (pen, t) {
            if (hid(pen, spec.p, 55)) return;
            var f = child(frame(spec.p, spec.yaw, 1), [0, 0, 0], 0, 0, Math.sin(t * PI) * 0.2);
            pen.part(f, 'box', [0, -spec.len / 2, 0], [0.12, spec.len, 0.06], GOLD, { m: 'metal' });
            pen.part(f, 'heart', [0, -spec.len, 0.04], [0.9, 0.9, 0.16], CRIMSON);
          }
        };
      });

      // ==================================================== the automata
      /* Clockwork goes in ticks: an angle that moves on a little four times a
       second and waits in between. */
      function ticks(t, rate) {
        var u = t * (rate || 4),
          n = Math.floor(u);
        return (n + smooth((u - n) * 2.4)) / (rate || 4);
      }
      function winder(pen, f, t, s) {
        // the key in its back, going round
        pen.part(f, 'cyl', [0, 0, -0.3 * s], [0.16 * s, 0.6 * s, 0.16 * s], GOLD, { m: 'metal', rx: PI / 2 });
        var k = child(f, [0, 0, -0.66 * s], 0, 0, t * 1.4);
        for (var i = -1; i <= 1; i += 2)
          pen.part(k, 'torus', [i * 0.36 * s, 0, 0], [0.8 * s, 0.3 * s, 0.8 * s], GOLD, { m: 'metal', rx: PI / 2 });
      }
      /* A clockwork peacock with a pack of cards for a tail. */
      Rigs.register('cabinet_peacock', function (spec, ctx) {
        var said = -1;
        return {
          radius: 10,
          draw: function (pen, t) {
            if (hid(pen, spec.p, 58)) return;
            var c = t % 15,
              fan = smooth((c - 2) / 1.3) * (1 - smooth((c - 11) / 1.3)),
              n = Math.floor(t / 15);
            if (c > 2 && c < 2.2 && said !== n) {
              said = n;
              say(ctx, 'wd_cabinet_riffle', spec.p, 0.55);
            }
            var f = child(frame(spec.p, ticks(t, 3) * 0.3, 1.25), [0, 0, 0], 0, 0, 0),
              step = Math.sin(ticks(t, 4) * PI);
            var teal = '#12a0a8',
              blue = '#2450c8',
              m = { m: 'metal' };
            for (var k = -1; k <= 1; k += 2) {
              pen.part(f, 'box', [k * 0.42, 0.7, 0.05], [0.16, 1.4, 0.16], GOLD, m);
              pen.part(f, 'box', [k * 0.42, 0.08 + Math.max(0, k * step) * 0.2, 0.3], [0.5, 0.14, 0.9], GOLD, m);
            }
            var b = child(f, [0, 1.9, 0], -0.12 + fan * 0.12, 0, 0);
            pen.part(b, 'box', [0, 0, 0], [1.5, 1.5, 2.2], teal, m);
            pen.part(b, 'box', [0, 0.1, 0.9], [1.2, 1.3, 0.8], blue, m);
            for (k = -1; k <= 1; k += 2) {
              pen.part(b, 'box', [k * 0.8, 0.06, -0.1], [0.16, 1.0, 1.7], GOLD, m);
              pen.part(b, 'cog', [k * 0.92, 0.06, -0.1], [0.9, 0.9, 0.14], CRIMSON, { m: 'metal', ry: PI / 2, rz: 0 });
            }
            var nk = child(b, [0, 0.6, 1.0], 0.15 + Math.sin(ticks(t, 2) * 2.2) * 0.1, 0, 0);
            pen.part(nk, 'box', [0, 0.6, 0], [0.62, 1.6, 0.62], blue, m);
            pen.part(nk, 'box', [0, 0.3, 0], [0.74, 0.16, 0.74], GOLD, m);
            var h = child(nk, [0, 1.5, 0.06], c > 12.6 && c < 14 ? 0.7 : 0, Math.sin(ticks(t, 2) * 1.3) * 0.6, 0);
            pen.part(h, 'box', [0, 0.1, 0.06], [0.72, 0.72, 0.86], teal, m);
            pen.part(h, 'box', [0, 0.02, 0.68], [0.24, 0.22, 0.5], GOLD, m);
            for (k = -1; k <= 1; k += 2)
              pen.part(h, 'box', [k * 0.37, 0.18, 0.2], [0.05, 0.22, 0.22], '#fff2c0', { m: 'neon' });
            for (k = -1; k <= 1; k++) {
              var q = child(h, [0, 0.46, 0], 0, 0, k * 0.34);
              pen.part(q, 'box', [0, 0.3, 0], [0.06, 0.6, 0.06], GOLD, m);
              pen.part(q, 'box', [0, 0.66, 0], [0.2, 0.2, 0.2], [CRIMSON, '#ffe08a', '#8affc0'][k + 1], { m: 'neon' });
            }
            for (k = 0; k < 13; k++) {
              var a = (k - 6) * 0.215 * fan;
              var cf = child(
                child(b, [0, 0.35, -1.0], lerp(-1.45, -0.22, fan), 0, a),
                [0, 2.5, -0.035 * Math.abs(k - 6) - 0.002 * k],
                0,
                0,
                0
              );
              card(pen, cf, (k * 4 + 13) % 52, 2.5);
            }
            winder(pen, child(b, [0, 0.9, -0.2], PI / 2, 0, 0), t, 0.9);
          }
        };
      });
      /* The card player: deals five, turns them up one by one, sweeps them in.
       It has never lost. */
      Rigs.register('cabinet_cardplayer', function (spec) {
        return {
          radius: 9,
          draw: function (pen, t) {
            if (hid(pen, spec.p, 55)) return;
            var f = frame(spec.p, spec.yaw, 1),
              c = t % 12,
              n = Math.floor(t / 12),
              at = clamp(c - 1, 0, 4.99),
              i = Math.floor(at),
              u = at - i;
            var x = (2 - i) * 0.95,
              reachX =
                c < 6.4
                  ? lerp(-0.7, x * 0.72, smooth(u * 2) * (1 - smooth(u * 2 - 1.2)))
                  : lerp(0.9, -0.9, smooth((c - 9.4) / 1));
            var fr = person(
              pen,
              f,
              conjurer({
                hat: HATS.turban,
                hatColour: '#e8b83a',
                t: t,
                aimR: [reachX, 1.0, 1.9],
                aimL: grip(1, 0.9, 0.95),
                nod: 0.18,
                turn: Math.sin(ticks(t, 2) * 1.1) * 0.35
              })
            );
            if (fr) winder(pen, child(fr.trunk, [0, 1.3, -0.56], 0, 0, 0), t, 1);
            for (var k = 0; k < 5; k++) {
              var dealt = smooth((c - 0.4 - k * 0.12) / 0.4),
                up = smooth((c - 1.3 - k) / 0.5),
                away = smooth((c - 9.6 - k * 0.1) / 0.5);
              if (dealt <= 0 || away >= 1) continue;
              var px = lerp(-1.9, (2 - k) * 0.95, dealt) * (1 - away) - 1.9 * away;
              card(
                pen,
                child(f, [px, spec.top + 0.06 + Math.sin(up * PI) * 0.6, 2.9], PI / 2 - up * PI, 0, 0),
                (n * 7 + k * 13 + k) % 52,
                1.15
              );
            }
            for (k = 0; k < 4; k++)
              back(pen, child(f, [-1.9, spec.top + 0.05 + k * 0.05, 2.9], -PI / 2, 0, k * 0.05), 1.1);
          }
        };
      });
      /* The writer: a small automaton who signs for the parcels.  What it is
       writing comes out line by line. */
      Rigs.register('cabinet_writer', function (spec) {
        return {
          radius: 8,
          draw: function (pen, t) {
            if (hid(pen, spec.p, 55)) return;
            var f = frame(spec.p, spec.yaw, 1),
              c = t % 14,
              u = clamp((c - 0.6) / 11, 0, 0.9999) * 4,
              l = Math.floor(u),
              k = u - l,
              off = smooth((c - 12.2) / 1.2);
            var hx = 0.85 - k * 1.5,
              hz = 1.72 + l * 0.24;
            stamps(pen, f);
            var fr = person(
              pen,
              f,
              conjurer({
                sit: 'chair',
                seat: 1.5,
                scale: 0.84,
                hat: HATS.pillbox,
                hatColour: '#c81e3a',
                t: t,
                aimR: [hx, 0.72 + Math.sin(t * 17) * 0.03, hz + Math.sin(t * 13) * 0.05],
                aimL: grip(1, 0.9, 0.78),
                nod: 0.34,
                turn: -hx * 0.18,
                lean: 0.06
              })
            );
            if (fr) {
              winder(pen, child(fr.trunk, [0, 1.3, -0.56], 0, 0, 0), t, 0.9);
              pen.part(
                child(fr.hand.r, [0, 0.1, 0.1], -0.5, 0.3, -0.35),
                'feather',
                [0, 0.7, 0],
                [0.5, 1.7, 0.08],
                '#ffffff'
              );
            }
            var pg = child(f, [off * 2.6, spec.top + 0.05 + Math.sin(off * PI) * 0.5, 2.35], 0, off * 0.9, 0);
            pen.part(pg, 'box', [0, 0, 0], [2.1, 0.04, 1.5], '#fffaf0');
            for (var i = 0; i < 4; i++) {
              var w = i < l ? 1 : i === l ? k : 0;
              if (w > 0.02)
                pen.part(
                  pg,
                  'box',
                  [0.85 - 0.85 * w, 0.03, -0.5 + i * 0.32],
                  [1.7 * w * (i === 3 ? 0.6 : 1), 0.02, 0.08],
                  '#2a2450'
                );
            }
          }
        };
        function stamps(pen, f) {
          pen.part(f, 'cyl', [0, 0.75, -0.1], [1.5, 1.5, 1.5], CRIMSON);
        }
      });
      /* Madame Tik-Tok: the ball clouds, lights, and a card comes out of the
       slot.  It is never good news. */
      Rigs.register('cabinet_fortune', function (spec) {
        return {
          radius: 9,
          draw: function (pen, t) {
            if (hid(pen, spec.p, 55)) return;
            var f = frame(spec.p, spec.yaw, 1),
              c = t % 11,
              lit = smooth((c - 3) / 1.5) * (1 - smooth((c - 8) / 1)),
              a = ticks(t, 5) * 1.6;
            var fr = person(pen, child(f, [0, -2.15, -0.7], 0, 0, 0), {
              hat: HATS.turban,
              hatColour: '#8a2ac8',
              t: t,
              nod: 0.25 + lit * 0.12,
              turn: Math.sin(ticks(t, 2) * 0.9) * 0.4 * (1 - lit),
              tilt: Math.sin(ticks(t, 2) * 0.7) * 0.08,
              aimL: [0.9 + Math.cos(a) * 0.25, 1.2 + Math.sin(a) * 0.3, 1.7],
              aimR: [-0.9 - Math.cos(a + 1) * 0.25, 1.2 + Math.sin(a + 1) * 0.3, 1.7],
              kit: [{ k: 'scarf', c: '#e8b83a' }]
            });
            if (fr) pen.part(fr.head, 'sph', [0, 1.3, 0.72], [0.3, 0.3, 0.16], '#8affc0', { m: 'neon' });
            pen.part(f, 'cyl', [0, 0.1, 0.9], [1.1, 0.24, 1.1], GOLD, { m: 'metal' });
            pen.part(f, 'sph', [0, 0.84, 0.9], [1.3, 1.3, 1.3], mixHex('#5a3a9a', '#a8ffe8', lit), {
              m: 'neon',
              a: 0.75
            });
            if (lit > 0.1) pen.part(f, 'sph', [0, 0.84, 0.9], [2.4, 2.4, 2.0], '#a8ffe8', { m: 'neon', a: 0.16 * lit });
            // the card, out of the slot in the front
            pen.part(f, 'box', [0, -1.3, 2.03], [1.7, 0.3, 0.1], JET);
            pen.part(f, 'box', [0, -1.3, 2.01], [2.1, 0.7, 0.06], GOLD, { m: 'metal' });
            var out = smooth((c - 8) / 1.2) * (1 - smooth((c - 10.4) / 0.4));
            if (out > 0.02)
              card(
                pen,
                child(f, [0, -1.3, 2.05 + out * 0.75], -PI / 2 + 0.25, 0, 0),
                Math.floor(hash(Math.floor(t / 11)) * 52),
                1.5
              );
          }
        };
      });
      /* A whole band in a cupboard: two drums, the cymbals, bells, pipes, and
       all the players are gloves. */
      Rigs.register('cabinet_orchestrion', function (spec, ctx) {
        var last = -1;
        return {
          radius: 12,
          update: function (dt, t) {
            var bar = Math.floor(t / 7);
            if (bar !== last && nearest(ctx, spec.p, 26)) {
              last = bar;
              say(ctx, 'wd_cabinet_band', spec.p, 0.4);
            }
          },
          draw: function (pen, t) {
            if (hid(pen, spec.p, 58)) return;
            var f = frame(spec.p, spec.yaw, 1),
              beat = t * 2.2;
            // the drum and its two gloves
            pen.part(f, 'cyl', [-4.0, 4.1, 0.1], [1.5, 1.2, 1.5], '#2a62c8');
            pen.part(f, 'cyl', [-4.0, 4.74, 0.1], [1.56, 0.12, 1.56], WHITE);
            for (var k = -1; k <= 1; k += 2) {
              var hit = Math.max(0, Math.sin(beat * PI * 2 + (k > 0 ? PI : 0))),
                g = child(f, [-4.0 + k * 0.5, 5.7 + hit * 0.5, 0.7], 0.3 - hit * 0.5, 0, 0);
              pen.part(g, 'rbox', [0, 0, 0], [0.42, 0.42, 0.42], WHITE);
              pen.part(g, 'box', [-k * 0.12, -0.3, -0.45], [0.09, 0.09, 1.2], WALNUT, { rx: 0.7 });
            }
            // the cymbals
            var cl = Math.pow(Math.max(0, Math.cos((beat * PI) / 2)), 6);
            for (k = -1; k <= 1; k += 2) {
              pen.part(f, 'cyl', [3.9 + k * (0.75 - cl * 0.66), 5.0, 0.1], [1.9, 0.12, 1.9], '#ffd24a', {
                m: 'metal',
                rz: PI / 2
              });
              pen.part(f, 'rbox', [3.9 + k * (1.1 - cl * 0.66), 5.0, 0.1], [0.46, 0.46, 0.46], WHITE);
            }
            // a row of bells, each on its own spring
            for (k = 0; k < 7; k++) {
              var ring = Math.pow(Math.max(0, Math.sin(beat * 1.3 + k * 2.1)), 8);
              pen.part(
                child(f, [-2.7 + k * 0.9, 7.9, 0.15], 0, 0, Math.sin(t * 20 + k) * 0.4 * ring),
                'handbell',
                [0, -0.35, 0],
                [0.56, 0.7, 0.56],
                GOLD,
                { m: 'metal' }
              );
            }
            // what drives it: three wheels behind the front
            for (k = 0; k < 3; k++)
              pen.part(
                child(f, [(k - 1) * 3.0, 1.5, 0.96], 0, 0, (k % 2 ? -1 : 1) * t * 0.8 + k * 0.2),
                'cog',
                [0, 0, 0],
                [2.3, 2.3, 0.16],
                [GOLD, '#d8804a', GOLD][k],
                { m: 'metal' }
              );
            // and the tune, going off up into the air
            for (k = 0; k < 5; k++) {
              var u = (t * 0.22 + k / 5) % 1,
                nx = Math.sin(k * 2.4 + t * 0.7) * 3.4,
                ny = 8.6 + u * 4.2,
                s = 0.5 * Math.sin(u * PI);
              if (s < 0.06) continue;
              var nf = child(f, [nx, ny, 1.0 + u * 1.5], 0, 0, Math.sin(t * 2 + k) * 0.3, s * 1.6),
                c = STARS[k % 5];
              pen.part(nf, 'sph', [0, 0, 0], [0.5, 0.36, 0.3], c, { m: 'neon' });
              pen.part(nf, 'box', [0.21, 0.5, 0], [0.09, 1.0, 0.09], c, { m: 'neon' });
              pen.part(nf, 'box', [0.38, 0.92, 0], [0.38, 0.2, 0.09], c, { m: 'neon' });
            }
          }
        };
      });
      /* A wall of wheels, all of them doing something. */
      Rigs.register('cabinet_gears', function (spec) {
        var set = [
          [-3.4, -1.4, 3.2, 1, GOLD],
          [-0.9, 0.35, 2.9, -1, '#d8804a'],
          [1.75, -0.95, 3.0, 1, '#c8d0dc'],
          [3.95, 1.0, 2.9, -1, GOLD],
          [-3.1, 2.05, 2.5, -1, '#c8d0dc'],
          [1.05, 2.45, 1.9, 1, CRIMSON],
          [-1.2, -2.55, 1.7, 1, CRIMSON],
          [4.3, -2.3, 2.0, 1, '#d8804a']
        ];
        return {
          radius: 9,
          draw: function (pen, t) {
            if (hid(pen, spec.p, 55)) return;
            var f = frame(spec.p, spec.yaw, 1),
              tk = ticks(t, 2);
            for (var i = 0; i < set.length; i++) {
              var g = set[i],
                w = child(f, [g[0], g[1], (i % 2) * 0.1], 0, 0, (g[3] * tk * 2.4) / g[2] + i);
              pen.part(w, 'cog', [0, 0, 0], [g[2], g[2], 0.24], g[4], { m: 'metal' });
              pen.part(w, 'cyl', [0, 0, 0.14], [g[2] * 0.3, 0.16, g[2] * 0.3], JET, { rx: PI / 2 });
              if (pen.near) pen.part(w, 'box', [g[2] * 0.22, 0, 0.13], [g[2] * 0.26, 0.14, 0.05], JET);
            }
          }
        };
      });

      // ============================================================ the bar
      /* The invisible man's clothes, having a drink.  Hat, glasses, a collar
       and tie, a coat, gloves, shoes: everything but him. */
      Rigs.register('cabinet_invisible', function (spec, ctx) {
        return {
          radius: 8,
          draw: function (pen, t) {
            if (hid(pen, spec.p, 55)) return;
            var f = frame(spec.p, spec.yaw, 1),
              c = t % 13,
              sip = smooth((c - 2) / 1) * (1 - smooth((c - 4.6) / 1)),
              near = nearest(ctx, spec.p, 9),
              tip = near ? smooth((c - 8) / 0.5) * (1 - smooth((c - 9.4) / 0.5)) : 0;
            var coat = '#c8702a',
              dark = '#9a5420',
              w = child(f, [0, spec.seat + 0.1, 0.0], 0.04 + Math.sin(t * 1.1) * 0.015, 0, 0);
            pen.part(w, 'rbox', [0, 1.05, 0], [2.0, 2.1, 1.1], coat);
            pen.part(w, 'box', [0, 0.1, -0.34], [2.1, 0.5, 0.5], coat);
            pen.part(w, 'box', [0, 1.25, 0.56], [0.7, 1.5, 0.06], '#ffffff');
            for (var k = -1; k <= 1; k += 2) {
              pen.part(w, 'box', [k * 0.42, 1.4, 0.58], [0.3, 1.2, 0.07], dark, { rz: k * -0.2 });
              pen.part(w, 'box', [k * 0.17, 1.95, 0.62], [0.3, 0.24, 0.08], CRIMSON, { rz: k * 0.15 });
              // the trousers, the shoes on the rail of the stool
              pen.part(w, 'rbox', [k * 0.5, 0.02, 0.62], [0.86, 0.86, 1.7], '#3a4a6a');
              pen.part(w, 'rbox', [k * 0.5, -0.95, 1.2], [0.8, 1.5, 0.84], '#3a4a6a');
              pen.part(w, 'rbox', [k * 0.5, -1.75, 1.4], [0.84, 0.34, 1.3], JET);
              pen.part(w, 'box', [k * 0.5, -1.56, 1.25], [0.86, 0.24, 0.9], WHITE);
            }
            pen.part(w, 'rbox', [0, 2.2, 0], [0.86, 0.34, 0.84], '#ffffff'); // the collar, nobody in it
            var h = child(w, [0, 2.3, 0], 0, Math.sin(t * 0.5) * 0.5, 0);
            for (k = -1; k <= 1; k += 2) {
              pen.part(h, 'torus', [k * 0.33, 0.84, 0.72], [0.56, 0.26, 0.56], GOLD, { m: 'metal', rx: PI / 2 });
              pen.part(h, 'cyl', [k * 0.33, 0.84, 0.72], [0.42, 0.04, 0.42], '#2a2a44', { rx: PI / 2, a: 0.75 });
              pen.part(h, 'box', [k * 0.68, 0.86, 0.36], [0.06, 0.06, 0.72], GOLD, { m: 'metal' });
            }
            var hatAt = child(h, [tip * -0.5, 1.45 + tip * 0.9, 0], tip * -0.35, 0, 0.06);
            topHat(pen, hatAt, 0.74, 1.3, CRIMSON);
            // the left arm on the bar, the right with the glass
            limb(pen, w, [1.1, 1.75, 0.1], [1.05, 1.05, 1.9], 0.72, coat);
            glove(pen, child(w, [1.05, 1.06, 2.1], 1.4, 0, 0), 0.6, 0.35, -1);
            var hand = [lerp(-0.95, -0.35, sip), lerp(1.3, 2.75, sip), lerp(1.85, 1.15, sip)];
            if (tip > 0) hand = [lerp(hand[0], -0.95, tip), lerp(hand[1], 3.9 + 0.9, tip), lerp(hand[2], 0.1, tip)];
            limb(pen, w, [-1.1, 1.75, 0.1], hand, 0.72, coat);
            glove(pen, child(w, [hand[0], hand[1], hand[2] + 0.1], tip > 0.3 ? 0 : 0.9, 0, 0), 0.6, 0.7, 1);
            // the glass, and where what was in it goes
            var gp = tip > 0.05 ? [-0.9, 1.3, 2.1] : [hand[0], hand[1] + 0.32, hand[2] + 0.34];
            var gl = child(w, gp, sip * -0.9, 0, 0);
            pen.part(gl, 'cone', [0, 0.36, 0], [0.8, 0.6, 0.8], '#d8f4ff', { m: 'glass', a: 0.5, rx: PI });
            pen.part(gl, 'cyl', [0, -0.1, 0], [0.07, 0.4, 0.07], '#d8f4ff', { m: 'glass', a: 0.7 });
            pen.part(gl, 'cyl', [0, -0.3, 0], [0.5, 0.05, 0.5], '#d8f4ff', { m: 'glass', a: 0.7 });
            if (sip < 0.7) pen.part(gl, 'cone', [0, 0.4, 0], [0.6, 0.4, 0.6], '#5affc8', { m: 'neon', rx: PI });
            if (sip > 0.8)
              for (k = 0; k < 4; k++)
                pen.part(
                  w,
                  'sph',
                  [Math.sin(t * 3 + k) * 0.12, 2.1 - ((t * 0.9 + k * 0.25) % 1) * 1.1, 0.2],
                  [0.13, 0.13, 0.13],
                  '#5affc8',
                  { m: 'neon' }
                );
          }
        };
      });
      /* A sleeve from a shoulder to a hand. */
      function limb(pen, f, a, b, w, c) {
        pen.rod(point(f, a), point(f, b), w * f.s, c, null, 'rlimb');
      }

      /* A card trick in a pair of gloves: the fan opens, one card gets up. */
      Rigs.register('cabinet_fan', function (spec) {
        return {
          radius: 7,
          draw: function (pen, t) {
            if (hid(pen, spec.p, 50)) return;
            var c = (t + spec.seed * 3) % 10,
              n = Math.floor((t + spec.seed * 3) / 10),
              open = smooth(c / 1.1) * (1 - smooth((c - 8.4) / 0.9)),
              pick = smooth((c - 3) / 0.9) * (1 - smooth((c - 7) / 0.9));
            var f = frame(
              [spec.p[0], spec.p[1] + 0.9 + Math.sin(t * 1.1) * 0.08, spec.p[2] + 1.0],
              Math.sin(t * 0.4) * 0.3,
              1
            );
            for (var k = 0; k < 9; k++) {
              var a = (4 - k) * 0.2 * open,
                up = k === 4 ? pick : 0;
              var g = child(
                child(f, [0, -0.55, 0.03 * (4 - k)], 0, 0, a),
                [0, 1.0 + up * 0.95, up * 0.1],
                0,
                up > 0.5 ? (up - 0.5) * 2 * TAU : 0,
                0
              );
              card(pen, g, (n * 11 + k * 5) % 52, 1.5);
            }
            glove(pen, child(f, [0, -0.5, 0.28], 0, 0, 0), 0.85, 0.75, 1);
            glove(
              pen,
              child(f, [-1.5 + pick * 1.1, 0.5 + pick * 1.9, 0.3], 0, 0.3, -0.5 + pick * 0.3),
              0.8,
              0.35 + 0.3 * pick,
              1
            );
          }
        };
      });
      /* The keys of the upright, going down by themselves. */
      Rigs.register('cabinet_pianola', function (spec) {
        return {
          radius: 7,
          draw: function (pen, t) {
            if (hid(pen, spec.p, 46)) return;
            var f = frame(spec.p, spec.yaw, 1),
              b = Math.floor(t * 4);
            for (var k = 0; k < 18; k++) {
              var on = hash(k * 3.1 + b * 1.7) > 0.84,
                dn = on ? 0.1 : 0;
              pen.part(f, 'box', [-2.4 + k * 0.282, 0.06 - dn, 0], [0.25, 0.1, 0.92], on ? '#ffe08a' : WHITE);
              if (k % 7 !== 2 && k % 7 !== 6 && k < 17)
                pen.part(f, 'box', [-2.26 + k * 0.282, 0.14, -0.18], [0.15, 0.12, 0.54], JET);
            }
            // the roll going round in the window over them
            pen.part(f, 'box', [0, 1.0, -0.36], [2.5, 1.1, 0.06], '#fff6dc');
            for (k = 0; k < 14; k++) {
              var u = (k / 14 + t * 0.09) % 1;
              pen.part(
                f,
                'box',
                [-1.05 + hash(k * 7.3) * 2.1, 0.5 + u * 1.0, -0.32],
                [0.16, 0.06 + 0.1 * hash(k), 0.03],
                '#3a2a5a'
              );
            }
            for (k = -1; k <= 1; k += 2)
              pen.part(child(f, [0, 1.0 + k * 0.62, -0.3], t * 1.4, 0, 0), 'cyl', [0, 0, 0], [0.22, 2.7, 0.22], GOLD, {
                rz: PI / 2,
                m: 'metal'
              });
          }
        };
      });

      // ======================================================== the seance
      /* Seven round a table that has opinions.  Every so often it goes up. */
      Rigs.register('cabinet_seance', function (spec, ctx) {
        var n = spec.n,
          hats = ['tophat', null, HATS.cloche, 'bowler', null, HATS.turban, null],
          was = 0;
        function up(t) {
          var c = t % 16;
          return smooth((c - 5) / 1.4) * (1 - smooth((c - 12) / 0.35));
        }
        return {
          radius: 13,
          update: function (dt, t) {
            var k = up(t);
            if (k > 0.02 !== was > 0.02 && nearest(ctx, spec.p, 30))
              say(ctx, k > was ? 'wd_creak' : 'wd_cabinet_thump', spec.p, 0.5);
            was = k;
          },
          draw: function (pen, t) {
            if (hid(pen, spec.p, 58)) return;
            var k = up(t),
              j = k * 1.7 + (k > 0 && k < 1 ? Math.sin(t * 30) * 0.04 : 0),
              rock = k * 0.16;
            var tb = child(
              frame([spec.p[0], spec.p[1] + spec.top + j, spec.p[2]], 0, 1),
              [0, 0, 0],
              Math.sin(t * 2.1) * rock,
              0,
              Math.cos(t * 1.7) * rock
            );
            pen.part(tb, 'cyl', [0, -0.25, 0], [7.4, 0.5, 7.4], '#3a1c6a');
            pen.part(tb, 'cyl', [0, 0.03, 0], [7.5, 0.1, 7.5], GOLD);
            pen.part(tb, 'cyl', [0, 0.07, 0], [7.1, 0.1, 7.1], '#7a3ac8');
            for (var i = 0; i < 8; i++) {
              var a = (i * TAU) / 8;
              pen.part(tb, 'star', [Math.sin(a) * 2.9, 0.14, Math.cos(a) * 2.9], [0.8, 0.8, 0.06], GOLD, {
                rx: -PI / 2,
                m: 'metal'
              });
            }
            // the candle in the middle, the glass that spells things out
            pen.part(tb, 'cyl', [0, 0.6, 0], [0.4, 1.0, 0.4], IVORY);
            flame(pen, point(tb, [0, 1.1, 0]), 1.0 + k * 0.6, t, 2);
            var ga = Math.sin(t * 0.6) * 2 + Math.sin(t * 0.23) * 3;
            pen.part(tb, 'cyl', [Math.sin(ga) * 1.9, 0.36, Math.cos(ga) * 1.9], [0.5, 0.5, 0.5], '#a8ffe8', {
              m: 'glass',
              a: 0.6
            });
            for (i = 0; i < n; i++) {
              a = spec.turn + (i * TAU) / n;
              var f = frame([spec.p[0] + Math.sin(a) * spec.r, spec.p[1], spec.p[2] + Math.cos(a) * spec.r], a + PI, 1),
                scare = k > 0.1 ? 1 : 0;
              person(
                pen,
                f,
                mix(pose('idle', t + i * 2, i), {
                  sit: 'chair',
                  seat: 1.9,
                  t: t,
                  hat: hats[i % 7],
                  hatColour: i % 7 === 2 ? '#c83a8a' : i % 7 === 5 ? '#1c8f94' : '#1c1a26',
                  nod: 0.16 - scare * 0.34,
                  turn: scare * Math.sin(t * 2 + i) * 0.4,
                  lean: 0.08 - scare * 0.14,
                  aimL: scare ? [1.3 + Math.sin(t * 9 + i) * 0.1, 2.9, 1.0] : grip(1, 1.1, 1.1),
                  aimR: scare ? [-1.3, 2.9 + Math.sin(t * 8 + i) * 0.1, 1.0] : grip(-1, -1.1, 1.1)
                })
              );
            }
            if (k > 0.05)
              pen.part(
                frame([spec.p[0], spec.p[1] + 1.6, spec.p[2]], 0, 1),
                'cyl',
                [0, 0, 0],
                [6.4, 2.6, 6.4],
                '#a8ffe8',
                { m: 'neon', a: 0.12 * k }
              );
          }
        };
      });
      /* Chalk, a letter at a time.  Each letter is a few straight strokes on a
       box two wide and four high. */
      var CHALK = {
        A: [0, 0, 1, 4, 1, 4, 2, 0, 0.4, 1.6, 1.6, 1.6],
        B: [0, 0, 0, 4, 0, 4, 1.7, 3.1, 1.7, 3.1, 0, 2.1, 0, 2.1, 1.9, 1, 1.9, 1, 0, 0],
        C: [2, 3.5, 1, 4, 1, 4, 0, 2.8, 0, 2.8, 0, 1.2, 0, 1.2, 1, 0, 1, 0, 2, 0.5],
        D: [0, 0, 0, 4, 0, 4, 2, 2.6, 2, 2.6, 2, 1.2, 2, 1.2, 0, 0],
        E: [2, 4, 0, 4, 0, 4, 0, 0, 0, 0, 2, 0, 0, 2, 1.5, 2],
        H: [0, 0, 0, 4, 2, 0, 2, 4, 0, 2, 2, 2],
        I: [1, 0, 1, 4],
        K: [0, 0, 0, 4, 2, 4, 0, 1.9, 0.5, 2.3, 2, 0],
        L: [0, 4, 0, 0, 0, 0, 2, 0],
        N: [0, 0, 0, 4, 0, 4, 2, 0, 2, 0, 2, 4],
        O: [1, 4, 0, 2.9, 0, 2.9, 0, 1.1, 0, 1.1, 1, 0, 1, 0, 2, 1.1, 2, 1.1, 2, 2.9, 2, 2.9, 1, 4],
        P: [0, 0, 0, 4, 0, 4, 2, 3.1, 2, 3.1, 0, 2],
        R: [0, 0, 0, 4, 0, 4, 2, 3.1, 2, 3.1, 0, 2, 0.6, 2.1, 2, 0],
        S: [2, 3.6, 1, 4, 1, 4, 0, 3, 0, 3, 2, 1.1, 2, 1.1, 1, 0, 1, 0, 0, 0.5],
        T: [1, 0, 1, 4, 0, 4, 2, 4],
        U: [0, 4, 0, 1, 0, 1, 1, 0, 1, 0, 2, 1, 2, 1, 2, 4],
        W: [0, 4, 0.5, 0, 0.5, 0, 1, 2.6, 1, 2.6, 1.5, 0, 1.5, 0, 2, 4],
        Y: [0, 4, 1, 2, 2, 4, 1, 2, 1, 2, 1, 0],
        '?': [0, 3.1, 1, 4, 1, 4, 2, 3, 2, 3, 1, 1.9, 1, 1.9, 1, 1.1, 1, 0.3, 1, 0]
      };
      /* Chalk ``words`` (two lines at most) on a board ``w`` wide, ``u`` of it
       written so far; returns where the chalk is. */
      function chalk(pen, f, words, w, u, c) {
        var lines = words.split('/'),
          total = 0,
          tip = null,
          i,
          j,
          k;
        for (i = 0; i < lines.length; i++)
          for (j = 0; j < lines[i].length; j++) total += (CHALK[lines[i][j]] || []).length / 4;
        var left = total * u;
        for (i = 0; i < lines.length && left > 0; i++) {
          var s = Math.min(0.3, (w * 0.84) / (lines[i].length * 2.8)),
            x = (-(lines[i].length * 2.8 - 0.8) * s) / 2,
            y = lines.length === 1 ? -2 * s : (i ? -5.2 : 0.8) * s;
          for (j = 0; j < lines[i].length && left > 0; j++) {
            var q = CHALK[lines[i][j]] || [];
            for (k = 0; k < q.length && left > 0; k += 4) {
              var d = Math.min(1, left);
              left -= 1;
              var a = [x + (j * 2.8 + q[k]) * s, y + q[k + 1] * s, 0.06],
                b = [
                  x + (j * 2.8 + q[k] + (q[k + 2] - q[k]) * d) * s,
                  y + (q[k + 1] + (q[k + 3] - q[k + 1]) * d) * s,
                  0.06
                ];
              pen.rod(point(f, a), point(f, b), 0.09, c || '#f4fff0', { m: 'neon' }, 'box');
              tip = b;
            }
          }
        }
        return tip;
      }
      Rigs.register('cabinet_slate', function (spec, ctx) {
        var says = ['BEHIND/YOU', 'WHO IS/WHO?', 'COLD/IN HERE', 'NOT/THE CAT', 'PICK/A CARD', 'BOO', 'IT IS/LATE'],
          sent = -1;
        return {
          radius: 7,
          draw: function (pen, t) {
            if (hid(pen, spec.p, 52)) return;
            var T = 11,
              n = Math.floor(t / T),
              c = t % T,
              f = frame(spec.p, spec.yaw, 1);
            var who = shuffled(ctx) ? 'WHO/ARE YOU?' : says[Math.floor(hash(n * 2.3) * says.length)],
              u = clamp((c - 0.8) / 4, 0, 1);
            if (c < 9.6) {
              if (c > 0.8 && c < 1 && sent !== n) {
                sent = n;
                say(ctx, 'wd_cabinet_chalk', spec.p, 0.4);
              }
              var tip = chalk(pen, f, who, spec.w, u);
              var at =
                tip && u < 1 ? [tip[0], tip[1], 0.1] : [spec.w * 0.36, -spec.h * 0.36, 0.3 + 0.05 * Math.sin(t * 2)];
              pen.part(child(f, at, 0.5, 0.2, -0.4), 'cyl', [0, 0.28, 0.14], [0.15, 0.6, 0.15], '#ffffff');
            } else {
              // wiped, by the duster, by nobody
              chalk(pen, f, who, spec.w, 1, mixHex('#22302a', '#f4fff0', 1 - smooth((c - 9.6) / 1.2)));
              pen.part(
                child(f, [Math.sin(c * 9) * spec.w * 0.36, 1.2 - (c - 9.6) * 1.9, 0.24], 0, 0, 0.3),
                'rbox',
                [0, 0, 0],
                [1.2, 0.6, 0.34],
                '#a8704a'
              );
            }
          }
        };
      });
      /* What goes round over their heads: a speaking trumpet, a tambourine, a
       handbell, a violin, and a hand that belongs to none of them. */
      Rigs.register('cabinet_floaters', function (spec) {
        return {
          radius: 12,
          draw: function (pen, t) {
            if (hid(pen, spec.p, 58)) return;
            for (var i = 0; i < 5; i++) {
              var a = t * 0.32 + (i * TAU) / 5,
                p = [
                  spec.p[0] + Math.sin(a) * spec.r,
                  spec.p[1] + Math.sin(t * 0.9 + i * 1.7) * 1.1,
                  spec.p[2] + Math.cos(a) * spec.r
                ];
              var f = child(
                frame(p, a + PI / 2, 1),
                [0, 0, 0],
                Math.sin(t * 1.1 + i) * 0.35,
                0,
                Math.cos(t * 0.8 + i) * 0.3
              );
              if (i === 0) {
                pen.part(f, 'cone', [0, 0, 0.5], [1.4, 2.8, 1.4], GOLD, { m: 'metal', rx: -PI / 2 });
                pen.part(f, 'cyl', [0, 0, 1.96], [0.34, 0.24, 0.34], CRIMSON, { rx: PI / 2 });
              } else if (i === 1) {
                pen.part(f, 'cyl', [0, 0, 0], [2.0, 0.4, 2.0], CRIMSON, { rx: PI / 2 + Math.sin(t * 9) * 0.2 });
                pen.part(f, 'cyl', [0, 0, 0.02], [1.8, 0.46, 1.8], IVORY, { rx: PI / 2 + Math.sin(t * 9) * 0.2 });
                for (var k = 0; k < 6; k++)
                  pen.part(f, 'cyl', [Math.cos(k * 1.05) * 1.05, Math.sin(k * 1.05) * 1.05, 0], [0.3, 0.1, 0.3], GOLD, {
                    m: 'metal',
                    rx: PI / 2
                  });
              } else if (i === 2) {
                var b = child(f, [0, 0.8, 0], 0, 0, Math.sin(t * 7) * 0.5);
                pen.part(b, 'handbell', [0, -0.8, 0], [1.1, 1.4, 1.1], GOLD, { m: 'metal' });
                pen.part(b, 'cyl', [0, 0.1, 0], [0.24, 0.8, 0.24], WALNUT);
              } else if (i === 3) {
                W.violinBody(pen, child(f, [0, 0, -0.8], 0, 0, 0.4), 1.7);
                pen.part(
                  child(f, [Math.sin(t * 4) * 0.5, 0.34, 0.3], 0, PI / 2 - 0.2, 0),
                  'box',
                  [0, 0, 0],
                  [0.08, 0.08, 2.8],
                  '#5a3a24'
                );
              } else glove(pen, child(f, [0, 0, 0], 0.4, 0, 0), 1.3, 0.15 + 0.4 * Math.max(0, Math.sin(t * 3)), 1);
              pen.part(f, 'sph', [0, 0, 0], [3.0, 3.0, 3.0], '#a8ffe8', { m: 'neon', a: 0.07 });
            }
          }
        };
      });
      /* The medium's cabinet: its curtains, and what puts a hand out of them. */
      Rigs.register('cabinet_curtains', function (spec) {
        return {
          radius: 7,
          draw: function (pen, t) {
            if (hid(pen, spec.p, 52)) return;
            var f = frame(spec.p, spec.yaw, 1),
              c = t % 9,
              out = smooth((c - 4) / 0.7) * (1 - smooth((c - 7.4) / 0.4)),
              n = 6;
            for (var k = 0; k < n; k++) {
              var x =
                (k - (n - 1) / 2) * (spec.w / n) * (1 - (k === 2 || k === 3 ? 0 : 0)) +
                (k < 3 ? -1 : 1) * out * (k === 2 || k === 3 ? 0.3 : 0.1);
              pen.part(
                child(
                  f,
                  [x, spec.h / 2, 0.1 + (k % 2) * 0.16],
                  Math.sin(t * 1.2 + k) * 0.016,
                  0,
                  Math.sin(t * 0.9 + k * 1.3) * 0.012
                ),
                'rbox',
                [0, 0, 0],
                [(spec.w / n) * 1.16, spec.h - 0.1, 0.4],
                k % 2 ? '#c82a4a' : '#a01c38'
              );
            }
            pen.part(f, 'box', [0, spec.h - 0.2, 0.24], [spec.w, 0.5, 0.5], GOLD, { m: 'metal' });
            if (out > 0.02) {
              pen.part(f, 'box', [0, 4.4, 0.36], [0.5 * out, 5.4, 0.06], '#a8ffe8', { m: 'neon' });
              limb(pen, f, [0, 4.6, -0.1], [0.3 * out, 4.9, 0.3 + out * 1.0], 0.6, JET);
              glove(pen, child(f, [0.34 * out, 5.1, 0.4 + out * 1.1], 0.3, 0, Math.sin(t * 7) * 0.4), 1.0, 0.1, 1);
            }
          }
        };
      });

      // ================================================ the upside-down parlour
      /* Asleep in an armchair on the ceiling, a newspaper over the face. */
      Rigs.register('cabinet_sleeper', function (spec) {
        return {
          radius: 8,
          draw: function (pen, t) {
            if (hid(pen, spec.p, 55)) return;
            var br = Math.sin(t * 1.3),
              f = child(frame(spec.p, spec.yaw, 1), [0, 0, 0], 0, 0, PI);
            var fr = person(pen, f, {
              sit: 'chair',
              seat: spec.seat,
              lean: -0.3,
              nod: -0.1 + br * 0.03,
              hold: null,
              aimL: [0.4, 0.5, 1.3],
              aimR: [-0.4, 0.5, 1.3],
              t: t
            });
            if (fr) {
              var n = child(fr.head, [0, 0.72, 0.8], -0.25 + br * 0.05, 0, 0);
              for (var k = -1; k <= 1; k += 2) {
                pen.part(child(n, [0, 0, 0], 0, k * 0.28, 0), 'box', [k * 0.72, 0.1, 0], [1.44, 2.0, 0.05], '#f6f2e4');
                for (var i = 0; i < 4; i++)
                  pen.part(
                    child(n, [0, 0, 0], 0, k * 0.28, 0),
                    'box',
                    [k * 0.72, 0.8 - i * 0.42, 0.04],
                    [1.1, 0.14, 0.02],
                    '#5a5468'
                  );
              }
            }
            for (k = 0; k < 3; k++) {
              // (it snores downwards: that is up to them)
              var u = (t * 0.28 + k / 3) % 1,
                s = 0.35 + u * 0.5,
                z = child(
                  f,
                  [0.9 + u * 0.9, 5.2 + u * 2.6, 0.6],
                  0,
                  -spec.yaw + PI,
                  Math.sin(t + k) * 0.2,
                  s * Math.sin(u * PI)
                );
              if (Math.sin(u * PI) < 0.08) continue;
              pen.part(z, 'box', [0, 0.5, 0], [1.1, 0.2, 0.14], WHITE);
              pen.part(z, 'box', [0, -0.5, 0], [1.1, 0.2, 0.14], WHITE);
              pen.part(z, 'box', [0, 0, 0], [1.3, 0.2, 0.14], WHITE, { rz: 0.75 });
            }
          }
        };
      });
      Rigs.register('cabinet_upcat', function (spec) {
        return {
          radius: 6,
          draw: function (pen, t) {
            if (hid(pen, spec.p, 52)) return;
            var f = child(frame(spec.p, 0.5, 1.05), [0, 0, 0], 0, 0, PI),
              br = 1 + Math.sin(t * 1.6) * 0.03;
            pen.part(f, 'box', [0, 0.5, 0], [1.9, 0.95 * br, 1.3], '#ff9a3a');
            for (var k = 0; k < 3; k++)
              pen.part(f, 'box', [-0.5 + k * 0.5, 0.5, 0], [0.18, 0.98 * br, 1.34], '#d8702a');
            pen.part(f, 'box', [1.0, 0.5, 0.5], [0.8, 0.7, 0.76], '#ff9a3a');
            pen.part(f, 'box', [1.2, 0.95, 0.3], [0.2, 0.26, 0.14], '#ff9a3a');
            pen.part(f, 'box', [1.2, 0.95, 0.72], [0.2, 0.26, 0.14], '#ff9a3a');
            // its tail hangs up, or down
            pen.part(
              child(f, [-0.95, 0.4, 0.3], Math.sin(t * 1.1) * 0.25, 0, 0.3 + Math.sin(t * 1.4) * 0.3),
              'box',
              [0, -0.85, 0],
              [0.22, 1.7, 0.22],
              '#ff9a3a'
            );
          }
        };
      });

      // ======================================================== the flea circus
      /* The smallest show on earth.  The performers are not to be seen with
       the naked eye; what they are doing is. */
      Rigs.register('cabinet_fleas', function (spec) {
        return {
          radius: 9,
          draw: function (pen, t) {
            if (hid(pen, spec.p, 48)) return;
            var f = frame(spec.p, 0, 1),
              a = t * 0.55,
              k;
            // the chariot, round and round
            var ch = child(f, [Math.sin(a) * 2.6, 0.02, Math.cos(a) * 2.6], 0, a + PI / 2, 0);
            pen.part(ch, 'box', [0, 0.3, 0], [0.5, 0.36, 0.7], GOLD, { m: 'metal' });
            for (k = -1; k <= 1; k += 2)
              pen.part(child(ch, [k * 0.3, 0.2, 0], t * 4, 0, 0), 'cyl', [0, 0, 0], [0.42, 0.08, 0.42], CRIMSON, {
                rz: PI / 2
              });
            for (k = 0; k < 4; k++) {
              var h = Math.abs(Math.sin(t * 9 + k)) * 0.2;
              pen.part(
                ch,
                'box',
                [((k % 2) - 0.5) * 0.3, 0.12 + h, 0.75 + (k >> 1) * 0.35],
                [0.12, 0.12, 0.16],
                '#2a1a12'
              );
              pen.part(
                ch,
                'box',
                [((k % 2) - 0.5) * 0.3, 0.26 + h, 0.75 + (k >> 1) * 0.35],
                [0.05, 0.14, 0.05],
                [CRIMSON, '#2a62c8'][k % 2]
              );
            }
            // the high wire, somebody on it with a parasol
            for (k = -1; k <= 1; k += 2) {
              pen.part(f, 'cyl', [k * 2.0, 1.1, -1.4], [0.1, 2.2, 0.1], WHITE);
              pen.part(f, 'sph', [k * 2.0, 2.25, -1.4], [0.22, 0.22, 0.22], GOLD, { m: 'metal' });
            }
            var w = Math.sin(t * 0.5) * 1.8,
              wy = 2.15 - (1 - Math.abs(w) / 2) * 0.16;
            pen.rod(point(f, [-2.0, 2.15, -1.4]), point(f, [w, wy, -1.4]), 0.04, '#ffffff');
            pen.rod(point(f, [w, wy, -1.4]), point(f, [2.0, 2.15, -1.4]), 0.04, '#ffffff');
            pen.part(f, 'box', [w, wy + 0.1, -1.4], [0.12, 0.14, 0.1], '#2a1a12');
            pen.part(f, 'cone', [w, wy + 0.56, -1.4], [0.62, 0.22, 0.62], '#ff7ab8');
            pen.part(f, 'cyl', [w, wy + 0.3, -1.4], [0.03, 0.44, 0.03], WHITE);
            // the trapeze: over, and caught
            var s = Math.sin(t * 2.2) * 0.9,
              tr = child(f, [-1.3, 3.0, 0.9], 0, 0, s),
              t2 = child(f, [1.3, 3.0, 0.9], 0, 0, -s);
            [tr, t2].forEach(function (q) {
              pen.part(q, 'box', [-0.2, -0.7, 0], [0.03, 1.4, 0.03], WHITE);
              pen.part(q, 'box', [0.2, -0.7, 0], [0.03, 1.4, 0.03], WHITE);
              pen.part(q, 'box', [0, -1.4, 0], [0.56, 0.07, 0.07], GOLD);
            });
            pen.part(f, 'box', [0, 3.04, 0.9], [4.2, 0.08, 0.08], GOLD, { m: 'metal' });
            for (k = -1; k <= 1; k += 2) pen.part(f, 'cyl', [k * 2.1, 1.5, 0.9], [0.1, 3.1, 0.1], WHITE);
            var c = (t * 2.2) % TAU,
              fly = c > 1.2 && c < 1.95 ? (c - 1.2) / 0.75 : c < 1.2 ? 0 : 1,
              pa = point(tr, [0, -1.55, 0]),
              pb = point(t2, [0, -1.55, 0]),
              fp = [
                lerp(pa[0], pb[0], fly),
                lerp(pa[1], pb[1], fly) + Math.sin(fly * PI) * 0.5,
                lerp(pa[2], pb[2], fly)
              ];
            pen.part(frame(fp, t * 8 * fly, 1), 'box', [0, 0, 0], [0.14, 0.16, 0.12], '#2a1a12');
            // the cannon, and the hoop of fire
            var g = t % 6,
              cn = child(f, [2.9, 0.4, 0.2], 0, -PI / 2, 0);
            pen.part(child(cn, [0, 0, 0], -0.5, 0, 0), 'cyl', [0, 0.0, 0.3], [0.44, 1.0, 0.44], '#2a62c8', {
              rx: PI / 2
            });
            pen.part(cn, 'cyl', [0, -0.16, 0], [0.5, 0.6, 0.5], CRIMSON, { rz: PI / 2 });
            pen.part(f, 'torus', [-0.4, 1.6, 0.2], [1.1, 0.3, 1.1], '#ffae4a', { m: 'neon', rz: PI / 2 });
            if (g < 1) {
              var bx = lerp(2.5, -3.2, g),
                by = 0.7 + Math.sin(g * PI) * 1.2;
              pen.part(f, 'box', [bx, by, 0.2], [0.16, 0.16, 0.16], '#2a1a12');
              pen.part(f, 'sph', [2.4, 0.75, 0.2], [0.9 * (1 - g), 0.9 * (1 - g), 0.9 * (1 - g)], '#e8e4f0', {
                a: 0.6 * (1 - g)
              });
            }
            // and flags all round
            for (k = 0; k < 10; k++) {
              var b = (k * TAU) / 10;
              pen.part(f, 'cyl', [Math.sin(b) * 4.4, 0.7, Math.cos(b) * 4.4], [0.07, 1.4, 0.07], WHITE);
              pen.part(
                child(f, [Math.sin(b) * 4.4, 1.26, Math.cos(b) * 4.4], 0, b + Math.sin(t * 3 + k) * 0.5, 0),
                'box',
                [0.28, 0, 0],
                [0.5, 0.3, 0.04],
                [CRIMSON, '#2a62c8', GOLD][k % 3]
              );
            }
          }
        };
      });
      /* ...and through the glass, one of them as big as a dog, taking a bow. */
      Rigs.register('cabinet_lens', function (spec) {
        return {
          radius: 6,
          draw: function (pen, t) {
            if (hid(pen, spec.p, 52)) return;
            var c = t % 8,
              bow = smooth((c - 5) / 0.5) * (1 - smooth((c - 6.6) / 0.5)),
              hop = c < 4 ? Math.abs(Math.sin(c * PI)) : 0;
            var f = child(
                frame([spec.p[0], spec.p[1] - 1.35 + hop * 0.5, spec.p[2]], Math.sin(t * 0.7) * 0.4, 0.9),
                [0, 0, 0],
                bow * 0.7,
                0,
                0
              ),
              br = '#7a3a1a';
            pen.part(f, 'box', [0, 0.95, -0.1], [0.95, 1.2, 1.0], br);
            for (var k = 0; k < 3; k++) pen.part(f, 'box', [0, 0.6 + k * 0.34, -0.12], [0.99, 0.08, 1.04], '#5a2410');
            var h = child(f, [0, 1.6, 0.16], 0, Math.sin(t * 1.4) * 0.3, 0);
            pen.part(h, 'box', [0, 0.28, 0], [0.84, 0.66, 0.76], br);
            for (k = -1; k <= 1; k += 2) {
              pen.part(h, 'box', [k * 0.22, 0.34, 0.39], [0.2, 0.24, 0.05], '#ffffff');
              pen.part(h, 'box', [k * 0.2, 0.32, 0.42], [0.1, 0.12, 0.04], '#1a1014');
              pen.part(child(f, [k * 0.4, 0.5, 0], 0, 0, k * 0.5), 'box', [0, -0.3, 0.1], [0.16, 0.9, 0.2], '#5a2410');
              pen.part(
                child(f, [k * 0.5, 1.2, 0.2], -0.8 - hop, 0, k * 0.7),
                'box',
                [0, -0.35, 0],
                [0.14, 0.8, 0.14],
                '#5a2410'
              );
            }
            topHat(pen, child(h, [0, 0.6, 0], 0, 0, 0.1), 0.3, 0.55, CRIMSON);
            pen.part(f, 'box', [0, 1.45, 0.42], [0.5, 0.2, 0.1], CRIMSON);
          }
        };
      });

      // ================================================ the workshop, the wardrobe
      /* Somebody rubbing down the biggest wand they have ever been asked for,
       up one side of it and back. */
      Rigs.register('cabinet_polish', function (spec) {
        return {
          radius: 12,
          draw: function (pen, t) {
            if (hid(pen, spec.p, 55)) return;
            var half = spec.len / 2 - 1,
              T = 22,
              u = (t % T) / T,
              go = u < 0.5 ? u * 2 : 2 - u * 2,
              x = lerp(-half, half, smooth(go)),
              moving = Math.abs(go - 0.5) < 0.46;
            var f = child(frame(spec.p, spec.yaw, 1), [x, 0, 0], 0, 0, 0),
              rub = Math.sin(t * 5) * 0.55,
              st = moving ? Math.sin(t * 5) * 0.16 : 0;
            var fr = person(pen, f, {
              hat: HATS.flatcap,
              hatColour: '#8a5a3a',
              kit: [{ k: 'apron', c: '#2aa8a0' }],
              t: t,
              lean: 0.12,
              nod: 0.2,
              spread: 0.08 + Math.abs(st),
              aimR: [-0.6 + rub, 2.1, 1.6],
              aimL: [0.6 + rub, 2.1, 1.6]
            });
            if (fr) {
              pen.part(fr.hand.r, 'rbox', [0, 0, 0.3], [0.9, 0.3, 0.5], '#ffe08a');
              pen.part(fr.hand.l, 'rbox', [0, 0, 0.3], [0.9, 0.3, 0.5], '#ffe08a');
            }
            for (var i = 0; i < 4; i++) {
              var k = (t * 1.3 + i * 0.25) % 1,
                q = child(f, [rub + (i - 1.5) * 0.5, 4.9 + k * 0.9, 1.9], 0, 0, t * 3 + i);
              star(pen, q, [0, 0, 0], 0.5 * Math.sin(k * PI), i % 2 ? '#ffffff' : '#ffe08a');
            }
          }
        };
      });
      /* The lathe: a blank going round, a chisel, what flies off it (they are
       stars by the time they land). */
      Rigs.register('cabinet_lathe', function (spec, ctx) {
        return {
          radius: 9,
          draw: function (pen, t) {
            if (hid(pen, spec.p, 55)) return;
            var f = frame(spec.p, spec.yaw, 1),
              T = 16,
              u = (t % T) / T,
              x = lerp(3.3, -2.9, smooth(u < 0.85 ? u / 0.85 : (1 - u) / 0.15));
            var w = child(f, [0.4, 0, 0], t * 11, 0, 0);
            pen.part(w, 'cyl', [0, 0, 0], [0.8, 7.0, 0.8], '#caa46a', { rz: PI / 2 });
            // (what it has been down already is black and shining)
            var done = 3.5 - (x - 0.4),
              c = lerp(x, 3.9, 0.5);
            if (done > 0.2) pen.part(w, 'cyl', [c - 0.4, 0, 0], [0.6 + 0.26, done, 0.6 + 0.26], JET, { rz: PI / 2 });
            for (var k = -1; k <= 1; k += 2)
              pen.part(w, 'cyl', [k * 3.3, 0, 0], [0.96, 0.3, 0.96], GOLD, { rz: PI / 2, m: 'metal' });
            pen.part(w, 'box', [-3.0, 0.1, 0], [0.5, 0.95, 0.3], IVORY);
            var who = child(f, [x, -4.4, 2.45], 0, PI, 0);
            person(pen, who, {
              hat: HATS.flatcap,
              hatColour: '#3a5a8a',
              kit: [{ k: 'apron', c: '#c8702a' }],
              t: t,
              lean: 0.14,
              nod: 0.3,
              aimR: [-0.35, 2.15 + Math.sin(t * 9) * 0.03, 1.6],
              aimL: [0.5, 2.0, 1.6]
            });
            pen.rod(point(f, [x + 0.3, -0.1, 0.9]), point(f, [x, 0.16, 0.34]), 0.14, '#dfe6f2', { m: 'metal' });
            pen.part(f, 'box', [x, -0.66, 0.7], [1.2, 0.5, 0.9], '#3a6a8a', { m: 'metal' });
            for (k = 0; k < 9; k++) {
              var v = (t * 1.5 + k / 9) % 1,
                a = hash(k * 3.7) * 1.6 - 0.4,
                px = x + (hash(k) - 0.5) * 2 * v,
                py = 0.3 + Math.sin(a) * 3 * v - 5 * v * v,
                pz = 0.5 + Math.cos(a) * 2.4 * v;
              if (k % 2)
                pen.part(child(f, [px, py, pz], t * 7 + k, k, 0), 'box', [0, 0, 0], [0.24, 0.05, 0.16], '#e8c890');
              else star(pen, child(f, [px, py, pz], 0, 0, t * 6 + k), [0, 0, 0], 0.34, '#ffe08a');
            }
          }
        };
      });
      /* The testing range: the wand on its stand lets off a star every few
       seconds.  What happens at the other end is anybody's guess. */
      Rigs.register('cabinet_zap', function (spec, ctx) {
        var A = spec.from_p,
          B = spec.p,
          shot = -1,
          hit = -1;
        var mid = [(A[0] + B[0]) / 2, (A[1] + B[1]) / 2, (A[2] + B[2]) / 2];
        return {
          radius: 14,
          at: mid,
          draw: function (pen, t) {
            if (hid(pen, mid, 55)) return;
            var T = 6.5,
              c = t % T,
              n = Math.floor(t / T),
              col = STARS[n % 5],
              f = frame([A[0], A[1], A[2]], 0, 1);
            pen.part(f, 'cyl', [0, 0.2, 0.9], [0.34, 3.0, 0.34], JET, { rx: PI / 2 - 0.1 });
            pen.part(f, 'cyl', [0, 0.34, 2.3], [0.4, 0.7, 0.4], IVORY, { rx: PI / 2 - 0.1 });
            var tip = [A[0], A[1] + 0.38, A[2] + 2.7];
            if (c < 1.2) {
              var k = c / 1.2;
              star(pen, frame(tip, t * 4, 1), [0, 0, 0], 0.3 + k * 1.1, col);
              pen.part(frame(tip, 0, 1), 'sph', [0, 0, 0], [1.6 * k, 1.6 * k, 1.6 * k], col, { m: 'neon', a: 0.25 });
            } else if (c < 1.75) {
              if (shot !== n) {
                shot = n;
                say(ctx, 'wd_cabinet_zap', tip, 0.5);
              }
              var u = (c - 1.2) / 0.55;
              for (k = 0; k < 7; k++) {
                var v = u - k * 0.05;
                if (v < 0) break;
                star(
                  pen,
                  frame(
                    [lerp(tip[0], B[0], v), lerp(tip[1], B[1], v) + Math.sin(v * PI) * 0.7, lerp(tip[2], B[2], v)],
                    0,
                    1
                  ),
                  [0, 0, 0],
                  1.3 - k * 0.15,
                  k % 2 ? '#ffffff' : col,
                  { rz: t * 9 + k }
                );
              }
            } else if (c < 5.8) {
              var d = c - 1.75,
                what = Math.floor(hash(n * 4.3) * 4),
                g = frame([B[0], B[1], B[2] - 0.2], 0, 1);
              if (d < 0.7)
                for (k = 0; k < 10; k++) {
                  var a = k * 0.63 + n,
                    r = 0.6 + d * 4;
                  star(
                    pen,
                    child(g, [Math.cos(a) * r, Math.sin(a) * r, -0.3], 0, 0, a + d * 6),
                    [0, 0, 0],
                    0.9 * (1 - d / 0.7),
                    k % 2 ? col : '#ffffff'
                  );
                }
              var s = smooth(d / 0.3) * (1 - smooth((d - 3.4) / 0.5));
              if (s > 0.02) {
                if (what === 0)
                  for (k = 0; k < 6; k++) {
                    a = (k - 2.5) * 0.35;
                    pen.rod(
                      point(g, [0, 0, -0.2]),
                      point(g, [Math.sin(a) * 1.5 * s, Math.cos(a) * 1.5 * s, -0.9]),
                      0.09,
                      '#2a9a4a'
                    );
                    pen.part(
                      g,
                      'flower',
                      [Math.sin(a) * 1.6 * s, Math.cos(a) * 1.6 * s, -1.0],
                      [0.9 * s, 0.9 * s, 0.14],
                      ['#ff7ab8', '#ffd24a', '#c88aff'][k % 3],
                      { ry: PI }
                    );
                  }
                else if (what === 1) {
                  var up = Math.min(1, d / 1.4);
                  dove(
                    pen,
                    frame(
                      [B[0] + Math.sin(d * 2.4) * 1.6, B[1] + up * 3.2, B[2] - 1 - Math.cos(d * 2.4) * 1.4],
                      d * 2.4,
                      1
                    ),
                    t,
                    1.3 * s,
                    true
                  );
                } else if (what === 2) {
                  pen.part(
                    child(g, [0, 0.1 + Math.abs(Math.sin(d * 5)) * 0.4, -0.8], 0, PI, 0),
                    'box',
                    [0, 0, 0],
                    [0.01, 0.01, 0.01],
                    WHITE
                  );
                  rabbit(pen, child(frame([B[0], B[1] + 3.9, B[2] - 0.2], PI, 1), [0, 0, 0], 0, 0, 0), 1.0 * s, t, {
                    up: 1,
                    look: Math.sin(d * 3) * 0.6
                  });
                } else {
                  for (k = 0; k < 4; k++)
                    pen.part(
                      child(
                        g,
                        [(k - 1.5) * 0.9, 0.6 + Math.sin(d * 2 + k) * 0.3, -0.8],
                        0,
                        PI,
                        Math.sin(d * 4 + k) * 0.3
                      ),
                      'box',
                      [0, 0, 0],
                      [0.8 * s, 0.9 * s, 0.06],
                      ['#ff5a6a', '#ffd24a', '#5ad08a', '#5a8aff'][k]
                    );
                }
              }
            }
          }
        };
      });
      /* What is in the barrels does not care to stay in them. */
      Rigs.register('cabinet_dust', function (spec) {
        return {
          radius: 5,
          draw: function (pen, t) {
            if (hid(pen, spec.p, 46)) return;
            sparkle(pen, spec.p, t, 7, 1.1, 4.2, [spec.colour, '#ffffff'], spec.seed * 5);
          }
        };
      });
      Rigs.register('cabinet_stirrer', function (spec) {
        return {
          radius: 5,
          draw: function (pen, t) {
            if (hid(pen, spec.p, 46)) return;
            var a = t * 1.9;
            pen.rod(
              [spec.p[0] + Math.cos(a) * 0.5, spec.p[1] - 0.5, spec.p[2] + Math.sin(a) * 0.5],
              [spec.p[0] + Math.cos(a) * 0.95, spec.p[1] + 2.2, spec.p[2] + Math.sin(a) * 0.95],
              0.18,
              WALNUT
            );
            glove(
              pen,
              frame([spec.p[0] + Math.cos(a) * 0.95, spec.p[1] + 2.5, spec.p[2] + Math.sin(a) * 0.95], -a, 1),
              0.8,
              0.9
            );
            for (var i = 0; i < 5; i++) {
              var u = (t * 0.7 + i / 5) % 1,
                s = 0.1 + u * 0.4;
              pen.part(
                frame(
                  [spec.p[0] + Math.sin(i * 2.3) * 0.6, spec.p[1] - 0.1 + u * 1.8, spec.p[2] + Math.cos(i * 2.3) * 0.6],
                  0,
                  1
                ),
                'sph',
                [0, 0, 0],
                [s, s, s],
                '#5affc8',
                { m: 'neon', a: 0.8 * (1 - u) }
              );
            }
          }
        };
      });
      /* A cape out for a walk by itself, with a hat and a pair of gloves. */
      Rigs.register('cabinet_cape', function (spec) {
        return {
          radius: 14,
          draw: function (pen, t) {
            if (hid(pen, spec.p, 58)) return;
            function at(u) {
              return [
                spec.p[0] + Math.sin(u) * spec.r * 1.9,
                spec.p[1] + Math.sin(u * 2.3) * 0.7,
                spec.p[2] + Math.sin(u * 2) * spec.r
              ];
            }
            var u = t * 0.3,
              p = at(u),
              q = at(u + 0.05),
              f = child(frame(p, Math.atan2(q[0] - p[0], q[2] - p[2]), 1), [0, 0, 0], 0.5, 0, Math.sin(t * 0.9) * 0.12);
            for (var k = 0; k < 5; k++) {
              var w = 2.3 + k * 0.36,
                g = child(
                  f,
                  [0, -0.25 - k * 0.72, -0.3 - k * 0.44 + Math.sin(t * 4 - k * 0.9) * 0.16],
                  0.45 + Math.sin(t * 4 - k * 0.9) * 0.2,
                  0,
                  Math.sin(t * 2 - k) * 0.05
                );
              pen.part(g, 'box', [0, 0, 0], [w, 0.84, 0.14], JET);
              pen.part(g, 'box', [0, 0, 0.09], [w - 0.1, 0.84, 0.06], CRIMSON);
            }
            pen.part(f, 'box', [0, 0.3, 0], [1.5, 0.7, 0.6], JET);
            pen.part(f, 'box', [0, 0.1, 0.34], [0.5, 0.3, 0.1], GOLD, { m: 'metal' });
            topHat(pen, child(f, [0, 1.7 + Math.sin(t * 2) * 0.1, 0.1], -0.3, 0, 0.1), 0.74, 1.3, CRIMSON);
            for (k = -1; k <= 1; k += 2)
              glove(pen, child(f, [k * 1.7, -0.3 + Math.sin(t * 2.4 + k) * 0.4, 0.9], 0.9, 0, k * -0.3), 0.72, 0.2, -k);
          }
        };
      });

      // ========================================================== the gallery
      /* A mannequin's head, or its feet, sticking out of something. */
      function headOut(pen, f, t) {
        // (out of the box towards +y of ``f``, its face to +z)
        pen.part(f, 'cyl', [0, 0.2, 0], [0.66, 0.5, 0.62], SKIN);
        pen.part(
          child(f, [0, 0.95, 0], 0, Math.sin(t * 0.9) * 0.4, Math.sin(t * 0.7) * 0.1),
          'rhead',
          [0, 0, 0],
          [1.46, 1.28, 1.4],
          SKIN
        );
      }
      function feetOut(pen, f, t) {
        for (var k = -1; k <= 1; k += 2) {
          var g = child(f, [k * 0.5, 0, 0], Math.sin(t * 2.2 + k) * 0.14, 0, 0);
          pen.part(g, 'rbox', [0, 0.3, 0], [0.9, 0.9, 0.9], '#3a3d42');
          pen.part(g, 'rbox', [0, 0.84, 0.26], [0.92, 0.32, 1.3], JET);
          pen.part(g, 'box', [0, 0.64, 0.05], [0.94, 0.14, 0.9], WHITE);
        }
      }
      var SKIN = '#e8d9b8';
      /* Sawn in half, and both halves well: the boxes come apart, the saw goes
       up, the boxes come together. */
      Rigs.register('cabinet_sawn', function (spec) {
        return {
          radius: 9,
          draw: function (pen, t) {
            if (hid(pen, spec.p, 58)) return;
            var f = frame(spec.p, spec.yaw, 1),
              c = t % 12,
              gap = 0.9 * smooth((c - 3) / 1.2) * (1 - smooth((c - 9.5) / 1.2)),
              saw = 1 - smooth((c - 0.4) / 1) + smooth((c - 2.6) / 0.8),
              y = 3.95;
            for (var k = -1; k <= 1; k += 2) {
              var b = child(f, [k * (2.0 + gap), y, 0], 0, 0, 0);
              pen.part(b, 'box', [0, 0, 0], [3.9, 2.3, 2.3], k < 0 ? '#ff5a9a' : '#5a8aff');
              pen.part(b, 'box', [0, 1.08, 0], [3.96, 0.2, 2.4], GOLD, { m: 'metal' });
              pen.part(b, 'box', [0, -1.08, 0], [3.96, 0.2, 2.4], GOLD, { m: 'metal' });
              pen.part(b, 'box', [-k * 1.96, 0, 0], [0.06, 1.9, 1.9], '#0c0a18');
              for (var i = -1; i <= 1; i += 2)
                pen.part(b, 'star', [i * 0.9, 0, 1.2], [1.0, 1.0, 0.1], GOLD, { m: 'metal' });
            }
            headOut(pen, child(f, [-3.9 - gap, y, 0], 0, 0, PI / 2), t);
            for (k = -1; k <= 1; k += 2)
              glove(
                pen,
                child(child(f, [-3.9 - gap, y, k * 0.8], 0, 0, PI / 2), [0, 0.5, 0], Math.sin(t * 3 + k) * 0.5, 0, 0),
                0.62,
                0.15,
                k
              );
            feetOut(pen, child(f, [3.9 + gap, y, 0], 0, 0, -PI / 2), t);
            var s = child(f, [0, y + 0.4 + saw * 3.2, Math.sin(t * 9) * 0.7 * (1 - saw)], 0, PI / 2, 0);
            pen.part(s, 'box', [0, 0, 0], [5.6, 1.5, 0.08], '#dfe6f2', { m: 'metal' });
            for (k = 0; k < 11; k++)
              pen.part(s, 'tri', [-2.5 + k * 0.5, -0.9, 0], [0.5, 0.4, 0.08], '#dfe6f2', { m: 'metal', rz: PI });
            for (k = -1; k <= 1; k += 2) {
              pen.part(s, 'box', [k * 3.1, 0.1, 0], [0.7, 1.5, 0.3], WALNUT);
              glove(pen, child(s, [k * 3.1, 0.9, 0], PI, 0, 0), 0.7, 0.9);
            }
          }
        };
      });
      /* Head up here, feet down there, and the middle of them out to the side,
       waving. */
      Rigs.register('cabinet_zigzag', function (spec) {
        return {
          radius: 7,
          draw: function (pen, t) {
            if (hid(pen, spec.p, 55)) return;
            var f = frame(spec.p, spec.yaw, 1);
            function hole(x, y, r) {
              pen.part(f, 'cyl', [x, y, 1.62], [r, 0.08, r], '#0c0a18', { rx: PI / 2 });
              pen.part(f, 'torus', [x, y, 1.66], [r * 1.25, 0.4, r * 1.25], GOLD, { rx: PI / 2, m: 'metal' });
            }
            hole(0, 7.5, 1.7);
            hole(2.3, 4.8, 1.4);
            hole(0, 1.5, 1.5);
            pen.part(
              child(f, [0, 7.5, 1.2], 0, Math.sin(t * 0.8) * 0.5, Math.sin(t * 1.1) * 0.12),
              'rhead',
              [0, 0, 0],
              [1.36, 1.2, 1.3],
              SKIN
            );
            var g = child(f, [2.3, 4.8, 1.7], 0.5, 0, Math.sin(t * 4) * 0.6);
            limb(pen, g, [0, -0.3, -0.2], [0, 0.7, 0.4], 0.5, SKIN);
            glove(pen, child(g, [0, 1.0, 0.5], 0, 0, 0), 0.7, 0.1);
            pen.part(
              child(f, [0, 1.1, 1.7], -0.2 - Math.max(0, Math.sin(t * 5)) * 0.35, 0, 0),
              'rbox',
              [0, 0, 0.5],
              [0.8, 0.5, 1.3],
              JET
            );
          }
        };
      });
      /* Chained, padlocked, and somebody is not happy about it. */
      Rigs.register('cabinet_trunk', function (spec, ctx) {
        var sent = -1;
        return {
          radius: 7,
          draw: function (pen, t) {
            if (hid(pen, spec.p, 55)) return;
            var c = t % 7,
              n = Math.floor(t / 7),
              sh = c < 1.3 ? Math.sin(c * 42) * (1.3 - c) * 0.1 : 0,
              hop = c < 1.3 ? Math.abs(Math.sin(c * 14)) * 0.25 * (1.3 - c) : 0,
              peep = smooth((c - 3) / 0.5) * (1 - smooth((c - 5.6) / 0.25));
            if (c < 0.2 && sent !== n) {
              sent = n;
              if (nearest(ctx, spec.p, 24)) say(ctx, 'wd_cabinet_knock', spec.p, 0.5);
            }
            var f = child(frame(spec.p, spec.yaw, 1), [0, hop, 0], 0, sh * 0.5, sh);
            pen.part(f, 'box', [0, 1.35, 0], [4.9, 2.7, 3.0], '#7a3a20');
            var l = child(f, [0, 2.7, -1.5], -peep * 0.22, 0, 0);
            pen.part(l, 'box', [0, 0.45, 1.5], [5.0, 0.9, 3.1], '#8a4a28');
            for (var k = -1; k <= 1; k++) {
              pen.part(f, 'box', [k * 1.9, 1.35, 0], [0.34, 2.74, 3.06], GOLD, { m: 'metal' });
              pen.part(l, 'box', [k * 1.9, 0.45, 1.5], [0.34, 0.96, 3.16], GOLD, { m: 'metal' });
            }
            // the chains across it, the lock
            for (k = -5; k <= 5; k++) {
              pen.part(f, 'torus', [k * 0.42, 1.5 + k * 0.17, 1.62], [0.56, 0.4, 0.4], '#c8d0dc', {
                m: 'metal',
                rx: PI / 2,
                rz: 0.4
              });
              pen.part(f, 'torus', [k * 0.42, 1.5 - k * 0.17, 1.66], [0.56, 0.4, 0.4], '#c8d0dc', {
                m: 'metal',
                rx: PI / 2,
                rz: -0.4
              });
            }
            pen.part(child(f, [0, 1.6, 1.8], 0, 0, sh * 3), 'rbox', [0, -0.3, 0], [0.9, 0.9, 0.4], GOLD, {
              m: 'metal'
            });
            if (peep > 0.05) {
              pen.part(f, 'box', [0, 2.74, 1.46], [4.2, 0.3 * peep, 0.1], '#0c0a18');
              for (k = -1; k <= 1; k += 2) {
                pen.part(f, 'sph', [k * 0.3 + Math.sin(t * 2) * 0.5, 2.86, 1.5], [0.2, 0.26 * peep, 0.1], '#fff2c0', {
                  m: 'neon'
                });
              }
              for (k = 0; k < 4; k++) pen.part(f, 'rbox', [1.0 + k * 0.24, 2.78, 1.62], [0.2, 0.3, 0.5], WHITE);
            }
          }
        };
      });
      /* Five steel rings that are and are not joined. */
      Rigs.register('cabinet_rings', function (spec) {
        return {
          radius: 7,
          draw: function (pen, t) {
            if (hid(pen, spec.p, 55)) return;
            var c = t % 14,
              link = smooth((c - 2) / 1.6) * (1 - smooth((c - 10) / 1.6)),
              f = frame(spec.p, t * 0.35, 1);
            for (var i = 0; i < 5; i++) {
              var a = (i * TAU) / 5,
                x = lerp(Math.cos(a) * 2.1, (i - 2) * 1.25, link),
                y = lerp(Math.sin(a) * 1.9, Math.abs(i - 2) * 0.5 - 0.4, link);
              pen.part(
                child(f, [x, y, lerp(0, 0, link)], t * 0.9 * (1 - link), lerp(t + i, (i % 2 ? 1 : -1) * 0.75, link), 0),
                'torus',
                [0, 0, 0],
                [2.5, 0.7, 2.5],
                ['#dfe6f2', GOLD][i % 2],
                { m: 'metal', rx: PI / 2 }
              );
            }
            glove(pen, child(f, [lerp(-2.6, -4.2, link), -0.6, 0], 0, 0, -0.5), 1.0, 0.6, 1);
            glove(pen, child(f, [lerp(2.6, 4.2, link), -0.6, 0], 0, 0, 0.5), 1.0, 0.6, -1);
          }
        };
      });
      /* The smallest vanishing cabinet in the world.  It works too. */
      Rigs.register('cabinet_tiny', function (spec) {
        return {
          radius: 4,
          draw: function (pen, t) {
            if (hid(pen, spec.p, 30)) return;
            var c = t % 8,
              k = c < 3 ? smooth(c / 3) : c < 5 ? 1 : 1 - smooth((c - 5) / 2.6),
              turn = c < 4 ? 0 : PI,
              s = 0.17;
            var out = k > 0.03 ? 1 : 0;
            if (!out) return;
            person(
              pen,
              frame([spec.p[0] + (c > 4 && c < 5 ? 0 : 0), spec.p[1], spec.p[2] - 0.35 + k * 1.2], turn, s),
              mix(
                c > 3 && c < 4 ? pose('wave', t, 1) : c > 4 && c < 5 ? pose('idle', t, 1) : pose('walk', t * 8, 0.5),
                conjurer({ t: t })
              )
            );
            if (c < 0.6 || c > 7.4) sparkle(pen, [spec.p[0], spec.p[1], spec.p[2] - 0.2], t * 2, 6, 0.4, 1.2, STARS, 1);
          }
        };
      });
      /* They went in on the eleventh of March, 1911.  Three knocks; and they
       would be obliged if somebody would pass this note to the management. */
      Rigs.register('cabinet_knock', function (spec, ctx) {
        var sent = -1;
        return {
          radius: 7,
          draw: function (pen, t) {
            if (hid(pen, spec.p, 46)) return;
            var c = t % 9,
              n = Math.floor(t / 9),
              f = frame(spec.p, spec.yaw, 1),
              i = Math.floor(c / 0.45),
              on = c < 1.35 ? 1 - (c % 0.45) / 0.45 : 0,
              k;
            if (c < 0.2 && sent !== n) {
              sent = n;
              if (nearest(ctx, spec.p, 30)) say(ctx, 'wd_cabinet_knock', spec.p, 0.8);
            }
            if (on > 0)
              for (k = 0; k < 2; k++)
                pen.part(
                  f,
                  'torus',
                  [-1.3, 1.2, 2.2 + k * 0.1],
                  [(1.6 - on) * (1 + k * 0.7), 0.2, (1.6 - on) * (1 + k * 0.7)],
                  '#fff2c0',
                  { m: 'neon', rx: PI / 2, a: on * 0.8 }
                );
            // the bar across the doors jumps; the handles go; fingers over the top
            pen.part(
              child(f, [0, -0.9 + on * 0.12, 2.3], 0, 0, on * 0.03),
              'box',
              [0, 0, 0],
              [4.6, 0.46, 0.2],
              '#6a6a7a',
              { m: 'metal' }
            );
            for (k = -1; k <= 1; k += 2)
              pen.part(
                child(f, [k * 0.6, 0.2, 2.36], 0, 0, Math.sin(t * 11) * 0.5 * (c > 3 && c < 4.4 ? 1 : 0)),
                'box',
                [0, 0, 0],
                [0.2, 0.9, 0.2],
                GOLD,
                { m: 'metal' }
              );
            var g = smooth((c - 4.8) / 0.5) * (1 - smooth((c - 7.8) / 0.4));
            if (g > 0.03) {
              pen.part(f, 'box', [0, 3.0, 2.14], [0.24 + g * 0.2, 2.2, 0.06], '#fff2c0', { m: 'neon' });
              for (k = 0; k < 4; k++)
                pen.part(f, 'rbox', [0.1 + g * 0.16, 3.6 - k * 0.3, 2.2], [0.44 * g, 0.26, 0.3], WHITE);
            }
          }
        };
      });

      // ==================================================== the terrace, the roof
      /* The rope that stands up by itself.  Somebody went up it once: there is
       a hand, now and then, out of the bit of cloud at the top. */
      Rigs.register('cabinet_rope', function (spec) {
        return {
          radius: 30,
          at: [spec.p[0], spec.p[1] + spec.h / 2, spec.p[2]],
          draw: function (pen, t) {
            if (pen.eye && Math.hypot(pen.eye[0] - spec.p[0], pen.eye[2] - spec.p[2]) > 150) return;
            var n = 15,
              p = null,
              h = spec.h * (0.96 + 0.04 * Math.sin(t * 0.7));
            for (var i = 0; i <= n; i++) {
              var u = i / n,
                a = Math.sin(t * 1.1 - u * 5) * 0.55 * u,
                q = [spec.p[0] + a, spec.p[1] + u * h, spec.p[2] + Math.cos(t * 0.9 - u * 4) * 0.45 * u];
              if (p) {
                pen.rod(p, q, 0.42, i % 2 ? '#e8d4a0' : '#d8be84');
                pen.part(frame(q, 0, 1), 'sph', [0, 0, 0], [0.44, 0.44, 0.44], '#d8be84');
              }
              p = q;
            }
            for (i = 0; i < 3; i++)
              pen.part(
                frame(spec.p, i, 1),
                'torus',
                [0, 0.1 + i * 0.24, 0],
                [2.6 - i * 0.5, 0.9, 2.6 - i * 0.5],
                '#d8be84'
              );
            var c = t % 16,
              out = smooth((c - 8) / 0.6) * (1 - smooth((c - 12.5) / 0.6));
            for (i = 0; i < 7; i++) {
              var b = i * 0.9 + t * 0.2,
                s = 2.6 + hash(i) * 1.6;
              pen.part(
                frame([p[0] + Math.cos(b) * 1.7, p[1] + 0.5 + Math.sin(i * 1.7) * 0.7, p[2] + Math.sin(b) * 1.7], 0, 1),
                'sph',
                [0, 0, 0],
                [s, s * 0.7, s],
                '#e8e4ff',
                { a: 0.72 }
              );
            }
            if (out > 0.02) {
              var f = frame([p[0] + 0.5, p[1] - 0.6 - out * 1.1, p[2] + 1.2], 0, 1);
              limb(pen, f, [0, 1.2, 0], [0, 0, 0], 0.8, JET);
              glove(pen, child(f, [0, -0.4, 0], 0, 0, PI + Math.sin(t * 6) * 0.35), 1.1, 0.1);
            }
          }
        };
      });
      /* A bed of wands.  They flower when they feel like it: pop. */
      Rigs.register('cabinet_bouquets', function (spec) {
        var cols = ['#ff6aa8', '#ffd24a', '#c88aff', '#ff7a4a', '#5ad0ff', '#ffffff'],
          nx = Math.max(2, Math.round(spec.w / 1.9)),
          nz = Math.max(1, Math.round(spec.d / 1.9));
        return {
          radius: 9,
          draw: function (pen, t) {
            if (hid(pen, spec.p, 74, 34)) return;
            for (var i = 0; i < nx; i++)
              for (var j = 0; j < nz; j++) {
                var s = i * 7.1 + j * 3.3 + spec.seed * 11,
                  x = spec.p[0] + ((i + 0.5) / nx - 0.5) * spec.w,
                  z = spec.p[2] + ((j + 0.5) / nz - 0.5) * spec.d,
                  T = 9 + hash(s) * 6,
                  c = (t + hash(s * 1.7) * T) % T;
                var open = smooth(c / 0.25) * (1 - smooth((c - T * 0.72) / 0.5)),
                  f = child(
                    frame([x, spec.p[1], z], hash(s) * 6, 1),
                    [0, 0, 0],
                    Math.sin(t * 1.3 + s) * 0.05,
                    0,
                    Math.cos(t * 1.1 + s) * 0.05
                  );
                pen.part(f, 'cyl', [0, 0.8, 0], [0.17, 1.3, 0.17], JET);
                pen.part(f, 'cyl', [0, 1.55, 0], [0.2, 0.3, 0.2], WHITE);
                if (open > 0.02) {
                  var n = pen.near ? 5 : 3,
                    col = cols[Math.floor(hash(s * 2.3) * 6)];
                  for (var k = 0; k < n; k++) {
                    var a = (k * TAU) / n;
                    pen.part(
                      child(
                        f,
                        [Math.cos(a) * 0.42 * open, 1.95 + (k % 2) * 0.25, Math.sin(a) * 0.42 * open],
                        -1.1,
                        PI / 2 - a,
                        0
                      ),
                      'flower',
                      [0, 0, 0],
                      [0.86 * open, 0.86 * open, 0.2],
                      k % 2 ? col : cols[(Math.floor(hash(s * 2.3) * 6) + k) % 6]
                    );
                  }
                  pen.part(f, 'sph', [0, 1.85, 0], [0.8 * open, 0.5 * open, 0.8 * open], '#2aa84a');
                  if (c < 0.5)
                    for (k = 0; k < 4; k++)
                      star(
                        pen,
                        child(f, [Math.cos(k * 1.6) * c * 3, 2 + c * 2, Math.sin(k * 1.6) * c * 3], 0, 0, t * 8),
                        [0, 0, 0],
                        0.5 * (1 - c * 2),
                        '#ffe08a'
                      );
                }
              }
          }
        };
      });
      Rigs.register('cabinet_lanterns', function (spec) {
        var cols = ['#ff7a5a', '#ffd24a', '#8affc0', '#c8a0ff'];
        return {
          radius: 12,
          draw: function (pen, t) {
            if (hid(pen, spec.p, 80, 40)) return;
            for (var i = 0; i < spec.pts.length; i++) {
              var f = child(
                frame(spec.pts[i], 0.4, 1),
                [0, 0, 0],
                Math.sin(t * 1.2 + i) * 0.14,
                0,
                Math.cos(t * 1.0 + i * 2) * 0.14
              );
              pen.part(f, 'cyl', [0, -0.6, 0], [0.06, 1.2, 0.06], GOLD);
              pen.part(f, 'sph', [0, -2.0, 0], [1.8, 1.9, 1.8], cols[i % 4], { m: 'neon' });
              for (var k = -1; k <= 1; k += 2) pen.part(f, 'cyl', [0, -2.0 + k * 0.86, 0], [0.9, 0.2, 0.9], CRIMSON);
              pen.part(f, 'box', [0, -3.3, 0], [0.16, 0.8, 0.16], CRIMSON);
            }
          }
        };
      });
      /* The doves: some on the perches, some round and round the loft, each
       coming off now and then to change places with the next. */
      Rigs.register('cabinet_doves', function (spec) {
        var perch = spec.perch_path;
        return {
          radius: 24,
          at: [spec.p[0], spec.p[1] + 7, spec.p[2]],
          draw: function (pen, t) {
            if (hid(pen, spec.p, 64, 22)) return;
            for (var i = 0; i < spec.n; i++) {
              var T = 26,
                c = (t + (i * T) / spec.n) % T,
                a = t * 0.55 + i * 2.1,
                r = spec.r * (0.62 + 0.3 * hash(i)),
                q = perch[i % perch.length];
              var air = [
                  spec.p[0] + Math.sin(a) * r,
                  spec.p[1] + 9 + Math.sin(t * 0.7 + i) * 1.8,
                  spec.p[2] + Math.cos(a) * r
                ],
                yaw = a + PI / 2;
              if (i < perch.length && c < 15) {
                dove(pen, frame(q, spec.p[2] > q[2] ? 0 : PI, 1), t + i, 1.25, false);
                continue;
              }
              var k = i < perch.length ? smooth((c - 15) / 1.6) * (1 - smooth((c - 24.2) / 1.7)) : 1;
              dove(
                pen,
                frame([lerp(q[0], air[0], k), lerp(q[1], air[1], k), lerp(q[2], air[2], k)], yaw, 1),
                t + i * 0.37,
                1.25,
                true
              );
            }
          }
        };
      });
      /* The knife thrower's wheel, somebody strapped to it, and the knives,
       which come from a pair of gloves. */
      Rigs.register('cabinet_wheel', function (spec, ctx) {
        var said = -1;
        return {
          radius: 16,
          draw: function (pen, t) {
            if (hid(pen, spec.p, 90, 40)) return;
            var spin = t * 0.9,
              f = frame(spec.p, spec.yaw, 1),
              w = child(f, [0, 0, 0.5], 0, 0, spin),
              r = spec.r,
              k;
            pen.part(w, 'cyl', [0, 0, 0], [r * 2, 0.4, r * 2], WHITE, { rx: PI / 2 });
            pen.part(w, 'cyl', [0, 0, 0.06], [r * 1.7, 0.4, r * 1.7], CRIMSON, { rx: PI / 2 });
            pen.part(w, 'cyl', [0, 0, 0.12], [r * 1.2, 0.4, r * 1.2], WHITE, { rx: PI / 2 });
            pen.part(w, 'torus', [0, 0, 0.1], [r * 2.42, 1.2, r * 2.42], GOLD, { rx: PI / 2, m: 'metal' });
            for (k = 0; k < 8; k++)
              star(
                pen,
                child(w, [Math.cos((k * PI) / 4) * r * 0.9, Math.sin((k * PI) / 4) * r * 0.9, 0.34], 0, 0, k),
                [0, 0, 0],
                0.7,
                '#ffe08a'
              );
            person(pen, child(w, [0, -2.9, 0.86], 0, 0, 0), {
              lx: 1.9,
              rx: 1.9,
              spread: 0.42,
              t: t,
              wear: [WEAR.waistcoat('#2a62c8')],
              turn: Math.sin(t * 5) * 0.3
            });
            // a knife every second and a half; each stays in till the wheel has been round a few times
            var T = 1.5,
              n = Math.floor(t / T),
              c = t % T;
            for (k = 0; k < 8; k++) {
              var m = n - k,
                a = hash(m * 3.7) * TAU,
                rr = r * (0.66 + 0.2 * hash(m * 1.9));
              if (k === 0 && c < 0.55) {
                var u = c / 0.55,
                  from = [(hash(m) > 0.5 ? 1 : -1) * 1.2, -0.6, 11.0],
                  land = (n * T + 0.55) * 0.9,
                  la = a + land,
                  to = [Math.cos(la) * rr, Math.sin(la) * rr, 1.3];
                blade(
                  pen,
                  child(
                    f,
                    [
                      lerp(from[0], to[0], u),
                      lerp(from[1], to[1], u) + Math.sin(u * PI) * 1.1,
                      lerp(from[2], to[2], u)
                    ],
                    PI + u * TAU * 2,
                    0,
                    0
                  )
                );
              } else {
                if (k === 0 && said !== n) {
                  said = n;
                  if (nearest(ctx, spec.p, 34)) say(ctx, 'wd_cabinet_thunk', spec.p, 0.4);
                }
                blade(pen, child(w, [Math.cos(a) * rr, Math.sin(a) * rr, 1.0], PI, 0, 0));
              }
            }
            for (k = -1; k <= 1; k += 2) {
              var th = (hash(n + 1) > 0.5 ? 1 : -1) === k ? smooth((c - 1.0) / 0.4) : 0;
              glove(pen, child(f, [k * 1.2, -0.6 + th * 1.2, 11.4 + th * 0.9], -0.3 - th * 0.9, PI, 0), 1.1, 0.5, k);
            }
          }
        };
      });
      function blade(pen, f) {
        pen.part(f, 'box', [0, 0, 0.5], [0.3, 0.07, 1.3], '#eef4ff', { m: 'metal' });
        pen.part(f, 'box', [0, 0, -0.3], [0.46, 0.16, 0.14], GOLD, { m: 'metal' });
        pen.part(f, 'box', [0, 0, -0.66], [0.2, 0.2, 0.6], CRIMSON);
      }
      /* The weather rabbit. */
      Rigs.register('cabinet_vane', function (spec) {
        return {
          radius: 7,
          draw: function (pen, t) {
            if (pen.eye && Math.hypot(pen.eye[0] - spec.p[0], pen.eye[2] - spec.p[2]) > 170) return;
            var f = frame(spec.p, Math.sin(t * 0.21) * 1.4 + Math.sin(t * 0.9) * 0.16, 1),
              m = { m: 'metal' };
            pen.part(f, 'sph', [0, 0.2, 0], [0.8, 0.8, 0.8], GOLD, m);
            pen.part(f, 'box', [0, 0.9, 0], [0.24, 1.4, 0.24], GOLD, m);
            pen.part(f, 'box', [0, 1.5, 0.2], [0.2, 0.2, 6.4], GOLD, m);
            pen.part(f, 'arrow', [0, 1.5, 3.6], [1.5, 1.6, 0.3], CRIMSON, { rx: PI / 2, ry: 0 });
            pen.part(f, 'box', [0, 1.5, -2.9], [0.16, 1.2, 1.2], CRIMSON);
            var b = child(f, [0, 2.9 + Math.abs(Math.sin(t * 1.4)) * 0.3, 0], -0.1, 0, 0);
            pen.part(b, 'box', [0, 0, 0], [0.34, 1.1, 2.0], GOLD, m);
            pen.part(b, 'box', [0, 0.7, 1.2], [0.34, 0.9, 0.9], GOLD, m);
            pen.part(b, 'box', [0, 1.7, 0.95], [0.2, 1.3, 0.3], GOLD, { m: 'metal', rx: -0.4 });
            pen.part(b, 'box', [0, 1.7, 1.2], [0.2, 1.3, 0.3], GOLD, { m: 'metal', rx: -0.2 });
            pen.part(b, 'box', [0, 0.1, -1.1], [0.34, 0.5, 0.4], WHITE);
            pen.part(b, 'box', [0, -0.6, -0.5], [0.3, 0.3, 1.1], GOLD, m);
            pen.part(b, 'box', [0, -0.6, 0.8], [0.3, 0.3, 0.6], GOLD, m);
            for (var k = 0; k < 4; k++)
              pen.part(frame(spec.p, (k * PI) / 2, 1), 'box', [0, -0.9, 1.1], [0.14, 0.14, 2.2], JET);
          }
        };
      });
      /* THE RABBIT.  Somebody the size of a house lives in that hat.  First the
       paws on the brim; then the ears; then, when it is sure, the eyes. */
      Rigs.register('cabinet_rabbit', function (spec, ctx) {
        var up = spec.up,
          sent = -1,
          c0 = '#f8f5ee',
          c1 = '#e8e2d4',
          look = 0;
        return {
          radius: 60,
          at: [spec.p[0], up + 8, spec.p[2]],
          update: function (dt, t) {
            var e = eyeOf(ctx),
              w = 0;
            if (e && Math.hypot(e[0] - spec.p[0], e[2] - spec.p[2]) > 12)
              w = Math.atan2(e[0] - spec.p[0], e[2] - spec.p[2]);
            w = Math.atan2(Math.sin(w - look), Math.cos(w - look));
            look += w * (1 - Math.exp(-0.5 * dt));
          },
          draw: function (pen, t) {
            var T = 38,
              c = t % T,
              n = Math.floor(t / T),
              k;
            // ears by 4, eyes by 8, all the way up by 13; down in a hurry at 31
            var ears = smooth((c - 1.5) / 2.5),
              peep = smooth((c - 6.5) / 1.6),
              tall = smooth((c - 11.5) / 1.8),
              duck = smooth((c - 30.5) / 0.7);
            var y = (-31 + ears * 9 + peep * 5.5 + tall * 10.5) * (1 - duck) - 33 * duck;
            if (duck > 0 && sent !== n) {
              sent = n;
              if (nearest(ctx, [spec.p[0], up, spec.p[2]], 60))
                say(ctx, 'wd_cabinet_thump', [spec.p[0], up, spec.p[2]], 0.9);
            }
            var turn = look + Math.sin(t * 0.37) * 0.5 * tall,
              f = frame([spec.p[0], up + y + Math.sin(t * 1.3) * 0.25, spec.p[2]], turn, 1);
            if (y < -30) return;
            // (drawn from the chin up: the rest of it is in the hat)
            var h = child(
              f,
              [0, 3, 0],
              Math.sin(t * 0.8) * 0.05 + (c > 20 && c < 23 ? Math.sin((c - 20) * 6) * 0.12 : 0),
              0,
              Math.sin(t * 0.5) * 0.07
            );
            pen.part(h, 'box', [0, 4, 0], [17, 13, 15], c0);
            pen.part(h, 'box', [0, 0.4, 5.6], [13, 6.4, 8], c0);
            for (k = -1; k <= 1; k += 2) {
              pen.part(h, 'box', [k * 3.3, 0.2, 9.4], [5.6, 4.6, 1.6], '#ffffff');
              pen.part(h, 'box', [k * 8.3, 2.4, 1.6], [1.2, 6, 8], c1);
              for (var i = 0; i < 3; i++)
                pen.part(
                  child(h, [k * 5.4, 0.8 - i * 1.0, 9.8], 0, k * 0.3, k * (0.16 - i * 0.16)),
                  'box',
                  [k * 3.4, 0, 0],
                  [6.4, 0.16, 0.16],
                  '#8a86a0'
                );
              var bl = (t + 0.7) % 5.3 < 0.16 ? 0.12 : 1;
              pen.part(h, 'box', [k * 4.5, 5.8, 7.6], [3.3, 4.1 * bl, 0.6], '#241a24');
              if (bl === 1) {
                pen.part(h, 'box', [k * 4.5 - 0.7, 6.9, 7.95], [1.1, 1.3, 0.3], '#ffffff', { m: 'neon' });
                pen.part(h, 'box', [k * 4.5 + 0.6, 5.0, 7.95], [0.6, 0.7, 0.3], '#ff9ac0', { m: 'neon' });
              }
              // the ears: one of them has gone over at the top
              var tw = Math.max(0, Math.sin(t * 0.9 + k * 2)) > 0.96 ? 0.12 : 0,
                e = child(h, [k * 4.4, 10, -2], -0.08, 0, k * (-0.1 - tw) + Math.sin(t * 0.7 + k) * 0.03);
              pen.part(e, 'box', [0, 6, 0], [5, 12.6, 2.4], c0);
              pen.part(e, 'box', [0, 6.2, 1.3], [3, 10.4, 0.3], PINK);
              var e2 = child(e, [0, 12, 0], k > 0 ? 1.15 + Math.sin(t * 1.1) * 0.12 : 0.1, 0, 0);
              pen.part(e2, 'box', [0, 3.6, 0], [4.8, 7.6, 2.3], c0);
              pen.part(e2, 'box', [0, 3.2, 1.25], [2.8, 5.8, 0.3], PINK);
            }
            pen.part(h, 'box', [0, 2.9, 9.9], [3.2, 2.0, 1.6], PINK);
            var chew = tall > 0.9 && c < 29 ? Math.abs(Math.sin(t * 7)) * 0.5 : 0;
            for (k = -1; k <= 1; k += 2) pen.part(h, 'box', [k * 0.95, -2.5 - chew, 9.5], [1.7, 2.4, 0.7], '#ffffff');
            // the chest, once it is up; the bow tie it was dressed in for dinner
            pen.part(f, 'box', [0, -10, 0], [18, 18, 14], c0);
            for (k = -1; k <= 1; k += 2)
              pen.part(f, 'box', [k * 3.1, -2.4, 8.0], [5.4, 4.2, 1.6], CRIMSON, { rz: k * 0.2 });
            pen.part(f, 'box', [0, -2.4, 8.5], [2.0, 2.2, 1.6], GOLD, { m: 'metal' });
            // two paws over the edge of the hat
            var paws = smooth((c - 0.4) / 0.9) * (1 - smooth((c - 31) / 0.5)),
              pr = spec.r + 0.9;
            for (k = -1; k <= 1; k += 2) {
              var g = child(
                  frame([spec.p[0], up + 3.2 + (1 - paws) * -9, spec.p[2]], turn + k * 0.5, 1),
                  [0, 0, pr],
                  0,
                  0,
                  0
                ),
                pat = tall > 0.9 && k > 0 && c > 24 && c < 28 ? Math.abs(Math.sin(t * 5)) * 1.8 : 0;
              pen.part(g, 'box', [0, 0.9 + pat, 0.4], [5.6, 2.6, 5.4], c0);
              for (i = -1; i <= 1; i++) pen.part(g, 'box', [i * 1.85, 0.7 + pat, 3.3], [1.7, 2.2, 1.2], '#ffffff');
              pen.part(g, 'box', [0, -3 + pat, -2.6], [5, 9, 4.2], c0);
            }
            // a carrot, for the long stretch in the middle
            if (tall > 0.9 && c < 29) {
              var cr = child(h, [0, -3.0, 13], 1.25, 0, 0.1);
              pen.part(cr, 'carrot', [0, 1.5, 0], [3, 9, 3], '#ff8a2a');
              for (k = -1; k <= 1; k++)
                pen.part(child(cr, [0, 5.6, 0], 0, 0, k * 0.5), 'box', [0, 1.4, 0], [0.8, 3, 0.5], '#3ad05a');
            }
          }
        };
      });

      // ========================================================== the theatre
      /* The pit: nobody in it, and everything playing. */
      Rigs.register('cabinet_orchestra', function (spec) {
        var P = spec.pts;
        return {
          radius: 22,
          draw: function (pen, t) {
            if (hid(pen, spec.p, 62, 26)) return;
            var k,
              f = frame(P[0], 0, 1),
              b = Math.floor(t * 4);
            for (k = 0; k < 14; k++) {
              var on = hash(k * 2.7 + b * 1.3) > 0.8;
              pen.part(
                f,
                'box',
                [-2.1 + k * 0.32, 2.0 - (on ? 0.1 : 0), -0.1],
                [0.28, 0.12, 0.84],
                on ? '#ffe08a' : WHITE
              );
            }
            for (k = -1; k <= 1; k += 2)
              glove(
                pen,
                child(
                  f,
                  [k * 1.0 + Math.sin(t * 1.7 + k) * 0.6, 2.6 + Math.abs(Math.sin(t * 8 + k)) * 0.16, 0.3],
                  PI / 2 + 0.3,
                  PI,
                  0
                ),
                0.7,
                0.5,
                k
              );
            // a violin, a trumpet, a big fiddle, the drum: each over its own chair
            var v = child(frame(P[1], 0.3, 1), [0, 4.2 + Math.sin(t * 1.3) * 0.2, 0], 0.1, 0, 0.25);
            W.violinBody(pen, child(v, [0, 0, 0], -0.2, 0, 0), 1.3);
            pen.part(
              child(v, [Math.sin(t * 5) * 0.8, 0.24, 0.7], 0, PI / 2, 0.1),
              'box',
              [0, 0, 0],
              [0.08, 0.08, 2.8],
              '#5a3a24'
            );
            glove(pen, child(v, [Math.sin(t * 5) * 0.8 - 1.5, 0.3, 0.7], 0, 0, 1.2), 0.62, 0.7);
            glove(pen, child(v, [0.1, 0.1, 2.0], 0.9, 0, 0), 0.62, 0.6);
            var q = child(
              frame(P[2], 0, 1),
              [0, 4.4 + Math.abs(Math.sin(t * 2.2)) * 0.25, 0.4],
              -0.2 - Math.max(0, Math.sin(t * 1.1)) * 0.3,
              0,
              0
            );
            pen.part(q, 'trumpet', [0, 0, 1.5], [1.1, 1.5, 1.1], GOLD, { m: 'metal', rx: PI / 2 });
            pen.part(q, 'cyl', [0, 0, 0.2], [0.18, 2.2, 0.18], GOLD, { m: 'metal', rx: PI / 2 });
            for (k = 0; k < 3; k++)
              pen.part(
                q,
                'cyl',
                [0, 0.26 - (Math.sin(t * 9 + k * 2) > 0 ? 0.1 : 0), 0.1 + k * 0.28],
                [0.14, 0.5, 0.14],
                '#dfe6f2',
                { m: 'metal' }
              );
            glove(pen, child(q, [0, -0.2, 0.3], 0, 0, 0), 0.6, 0.8);
            var c = child(frame(P[3], 0, 1), [0, 2.4, 0.8], -0.25, 0, Math.sin(t * 1.1) * 0.05);
            pen.part(c, 'rbox', [0, 0, 0], [1.5, 2.2, 0.6], '#8a4a1a');
            pen.part(c, 'box', [0, 1.9, 0.05], [0.22, 2.0, 0.2], '#2a1a10');
            pen.part(c, 'box', [0, 0.1, 0.34], [0.5, 1.5, 0.06], '#2a1a10');
            pen.part(c, 'cyl', [0, -1.5, 0], [0.1, 1.0, 0.1], '#c8d0dc');
            pen.part(
              child(c, [Math.sin(t * 2.4) * 0.8, 0.2, 0.5], 0, PI / 2, 0),
              'box',
              [0, 0, 0],
              [0.08, 0.08, 3.0],
              '#5a3a24'
            );
            glove(pen, child(c, [Math.sin(t * 2.4) * 0.8 - 1.5, 0.2, 0.6], 0.4, 0, 0.9), 0.66, 0.7);
            glove(pen, child(c, [0, 2.2 + Math.sin(t * 0.9) * 0.4, 0.3], 0, 0, 0), 0.6, 0.8);
            var d = frame(P[4], 0, 1);
            pen.part(d, 'cyl', [0, 2.6, 0.9], [2.4, 1.2, 2.4], CRIMSON, { rx: PI / 2 });
            pen.part(d, 'cyl', [0, 2.6, 1.5], [2.3, 0.1, 2.3], WHITE, { rx: PI / 2 });
            pen.part(d, 'torus', [0, 2.6, 1.45], [2.9, 0.6, 2.9], GOLD, { rx: PI / 2, m: 'metal' });
            var h = Math.pow(Math.max(0, Math.sin(t * 4.4)), 4);
            pen.rod(point(d, [1.3, 4.0, 2.4]), point(d, [0.2, 2.7, 1.7 + (1 - h) * 0.9]), 0.12, WALNUT);
            pen.part(d, 'sph', [0.2, 2.7, 1.7 + (1 - h) * 0.9], [0.5, 0.5, 0.5], WHITE);
            glove(pen, child(d, [1.4, 4.1, 2.5], 0.3, 0, 0), 0.66, 0.9);
          }
        };
      });
      /* A chandelier that hangs from nothing: and a hoop, to prove it. */
      Rigs.register('cabinet_chandelier', function (spec) {
        return {
          radius: 14,
          draw: function (pen, t) {
            if (hid(pen, spec.p, 80, 30)) return;
            var y = spec.p[1] + Math.sin(t * 0.7) * 0.5,
              f = frame([spec.p[0], y, spec.p[2]], t * 0.12, 1),
              k,
              m = { m: 'metal' };
            pen.part(f, 'sph', [0, 0, 0], [1.9, 1.9, 1.9], GOLD, m);
            pen.part(f, 'cyl', [0, 1.5, 0], [0.5, 1.8, 0.5], GOLD, m);
            pen.part(f, 'cone', [0, -1.5, 0], [1.2, 1.5, 1.2], GOLD, { m: 'metal', rx: PI });
            pen.part(f, 'torus', [0, -0.2, 0], [9.6, 0.8, 9.6], GOLD, m);
            pen.part(f, 'torus', [0, 1.7, 0], [5.4, 0.7, 5.4], GOLD, m);
            for (k = 0; k < 12; k++) {
              var a = (k * TAU) / 12,
                r = k % 3 ? 3.85 : 3.85,
                p = [Math.cos(a) * r, 0.0, Math.sin(a) * r];
              pen.part(f, 'cyl', [p[0], 0.5, p[2]], [0.36, 1.0, 0.36], IVORY);
              flame(pen, point(f, [p[0], 1.0, p[2]]), 1.0, t, k);
              if (k % 2 === 0) {
                pen.rod(point(f, [0, 0.1, 0]), point(f, [p[0], -0.1, p[2]]), 0.16, GOLD, m);
                pen.part(f, 'gem', [p[0], -0.9 + Math.sin(t * 2 + k) * 0.04, p[2]], [0.6, 1.0, 0.6], '#d8f4ff', {
                  m: 'glass',
                  a: 0.8
                });
              }
            }
            for (k = 0; k < 6; k++) {
              a = (k * TAU) / 6 + 0.3;
              pen.part(f, 'cyl', [Math.cos(a) * 2.1, 2.2, Math.sin(a) * 2.1], [0.3, 0.8, 0.3], IVORY);
              flame(pen, point(f, [Math.cos(a) * 2.1, 2.6, Math.sin(a) * 2.1]), 0.8, t, k + 20);
            }
            pen.part(f, 'sph', [0, 0.8, 0], [13, 6, 13], '#ffe08a', { m: 'neon', a: 0.06 });
            // the hoop: down over it, and up again
            var c = t % 12,
              u = c < 9 ? 0 : 0;
            u = Math.sin(t * 0.52);
            pen.part(
              frame([spec.p[0], y + u * 5.2, spec.p[2]], 0, 1),
              'torus',
              [0, 0, 0],
              [14.4, 0.9, 14.4],
              '#dfe6f2',
              m
            );
            for (k = -1; k <= 1; k += 2)
              glove(pen, frame([spec.p[0] + k * 5.9, y + u * 5.2, spec.p[2]], 0, 1), 1.1, 0.9, -k);
          }
        };
      });
      /* The star trap's clock: the lift under the stage and what happens over
       it keep the same time. */
      function trapAt(t) {
        var c = t % 17;
        return {
          c: c,
          n: Math.floor(t / 17),
          rise: smooth((c - 3.0) / 0.55) * (1 - smooth((c - 12.2) / 1.5)),
          flap: smooth((c - 2.9) / 0.12) * (1 - smooth((c - 13.6) / 0.6))
        };
      }
      Rigs.register('cabinet_trap', function (spec, ctx) {
        var said = -1;
        return {
          radius: 14,
          draw: function (pen, t) {
            if (hid(pen, spec.p, 90, 34)) return;
            var q = trapAt(t),
              f = frame(spec.p, 0, 1),
              k,
              c = q.c,
              R = spec.r;
            if (c > 2.9 && c < 3.2 && said !== q.n) {
              said = q.n;
              say(ctx, 'wd_cabinet_trap', spec.p, 0.8);
            }
            // eight leaves, points in the middle, thrown up and back
            for (k = 0; k < 8; k++) {
              var a = (k * TAU) / 8,
                h = child(f, [Math.sin(a) * R, 0.02, Math.cos(a) * R], 0, a, 0),
                l = child(h, [0, 0, 0], q.flap * 1.9, 0, 0);
              pen.part(l, 'tri', [0, 0.05, -R * 0.49], [R * 0.82, R * 0.98, 0.14], k % 2 ? '#c81e3a' : IVORY, {
                rx: -PI / 2
              });
            }
            pen.part(f, 'torus', [0, 0.06, 0], [R * 2.5, 0.5, R * 2.5], GOLD, { m: 'metal' });
            if (q.rise > 0.01) {
              var jump = c > 3 && c < 4.6 ? Math.sin(clamp((c - 3.1) / 1.4, 0, 1) * PI) * 3.4 : 0,
                y = -7.2 * (1 - q.rise) + jump,
                taDa = c < 5.6,
                bow = smooth((c - 7) / 0.6) * (1 - smooth((c - 9) / 0.6));
              var fr = person(
                pen,
                child(f, [0, y, 0], 0, taDa ? (1 - clamp((c - 3.1) / 1.4, 0, 1)) * TAU : 0, 0),
                conjurer({
                  t: t,
                  hat: c < 9.6 ? 'tophat' : null,
                  lean: bow * 0.8,
                  la: taDa ? -2.6 : -0.1,
                  ra: taDa ? -2.6 : bow > 0 ? -1.2 : -0.1,
                  lx: taDa ? 0.6 : 0.2,
                  rx: taDa ? 0.6 : bow * 0.6,
                  ll: jump > 0.5 ? 0.3 : 0,
                  rl: jump > 0.5 ? -0.3 : 0,
                  wear: [WEAR.bowtie('#fbf8f0'), WEAR.waistcoat('#1c1a26'), capeOf('#1c1a26', CRIMSON)]
                })
              );
              if (fr && c > 9.6 && c < 12.4) {
                var hh = child(fr.hand.r, [0, 0, 0.6], 0, 0, 0);
                topHat(pen, child(hh, [0, -0.9, 0], 0, 0, 0), 0.74, 1.1, CRIMSON, true);
                var u = (c - 9.6) * 1.2;
                dove(pen, frame(point(hh, [Math.sin(u * 2) * 1.2, 0.6 + u * 2.2, 0]), u * 2, 1), t, 1, true);
              }
            }
            // smoke: a great deal of it
            if (c > 2.7 && c < 6.4)
              for (k = 0; k < 16; k++) {
                var v = (c - 2.7) * (0.7 + hash(k) * 0.6),
                  b = k * 2.4,
                  s = 1.2 + v * 2.2,
                  al = clamp(1 - v / 3, 0, 1);
                if (al > 0.03)
                  pen.part(
                    frame(
                      [
                        spec.p[0] + Math.cos(b) * (R + v * 1.7),
                        spec.p[1] + 0.6 + hash(k * 3) * 2 + v * 1.1,
                        spec.p[2] + Math.sin(b) * (R + v * 1.7)
                      ],
                      0,
                      1
                    ),
                    'sph',
                    [0, 0, 0],
                    [s, s * 0.8, s],
                    ['#ffffff', '#e8d8ff', '#ffd8e8'][k % 3],
                    { a: 0.66 * al }
                  );
              }
            if (c > 3.1 && c < 4.4)
              for (k = 0; k < 14; k++) {
                v = c - 3.1;
                b = k * 0.45 + 1;
                star(
                  pen,
                  frame(
                    [
                      spec.p[0] + Math.cos(b) * v * 7,
                      spec.p[1] + 3 + Math.sin(k * 1.9) * 2 + v * 6 - v * v * 5,
                      spec.p[2] + Math.sin(b) * v * 7
                    ],
                    0,
                    1
                  ),
                  [0, 0, 0],
                  1.1 * (1 - v / 1.4),
                  STARS[k % 5],
                  { rz: t * 5 }
                );
              }
          }
        };
      });
      /* A cape on a mannequin: three panels, lined. */
      function capeOf(c, lining) {
        return function (pen, fr, B) {
          var T = fr.trunk,
            y = B.neck.y - 0.1;
          pen.part(T, 'box', [0, y, -0.3], [2.3, 0.4, 0.8], c);
          for (var k = 0; k < 3; k++) {
            var g = child(T, [0, y - 0.6 - k * 0.95, -0.72 - k * 0.14], 0.14, 0, 0);
            pen.part(g, 'box', [0, 0, 0], [2.3 + k * 0.4, 1.04, 0.1], c);
            if (lining) pen.part(g, 'box', [0, 0, 0.07], [2.2 + k * 0.4, 1.0, 0.06], lining);
          }
        };
      }
      Rigs.register('cabinet_lift', function (spec) {
        return {
          radius: 9,
          draw: function (pen, t) {
            if (hid(pen, spec.p, 50, 12)) return;
            var q = trapAt(t),
              y = spec.top * 0.72 * q.rise,
              f = frame([spec.p[0], spec.p[1] + y, spec.p[2]], 0, 1),
              k;
            pen.part(f, 'box', [0, 0.25, 0], [6.6, 0.5, 6.6], '#c88a3a');
            pen.part(f, 'box', [0, 0.54, 0], [5.0, 0.1, 5.0], CRIMSON);
            for (k = 0; k < 4; k++) {
              var x = (k % 2 ? 1 : -1) * 3.0,
                z = (k > 1 ? 1 : -1) * 3.0;
              pen.rod(
                [spec.p[0] + x, spec.p[1] + y + 0.4, spec.p[2] + z],
                [spec.p[0] + x, spec.p[1] + spec.top + 0.4, spec.p[2] + z],
                0.14,
                '#e8d4a0'
              );
              pen.part(
                frame([spec.p[0] + x, spec.p[1] + spec.top, spec.p[2] + z], 0, 1),
                'cyl',
                [0, 0, 0],
                [0.9, 0.24, 0.9],
                GOLD,
                { rx: PI / 2, rz: -y, m: 'metal' }
              );
            }
            if (q.rise < 0.06)
              person(
                pen,
                child(f, [0, 0.58 - Math.max(0, smooth((q.c - 2.2) / 0.7)) * 0.3, 0], 0, 0, 0),
                conjurer({
                  t: t,
                  la: -2.4 * smooth((q.c - 2) / 0.6),
                  ra: -2.4 * smooth((q.c - 2) / 0.6),
                  nod: 0.1,
                  wear: [WEAR.bowtie('#fbf8f0'), WEAR.waistcoat('#1c1a26'), capeOf('#1c1a26', CRIMSON)]
                })
              );
          }
        };
      });
      Rigs.register('cabinet_windlass', function (spec) {
        return {
          radius: 9,
          draw: function (pen, t) {
            if (hid(pen, spec.p, 50, 12)) return;
            var q = trapAt(t),
              f = frame(spec.p, spec.yaw, 1),
              a = q.rise * 14 + Math.sin(t * 2) * 0.04;
            var d = child(f, [0, 0.6, 0], a, 0, 0);
            pen.part(d, 'cyl', [0, 0, 0], [1.5, 3.1, 1.5], WALNUT, { rz: PI / 2 });
            for (var k = 0; k < 6; k++)
              pen.part(child(f, [-1.1 + k * 0.44, 0.6, 0], a, 0, 0), 'cyl', [0, 0, 0], [1.66, 0.3, 1.66], '#e8d4a0', {
                rz: PI / 2
              });
            for (k = 0; k < 4; k++) {
              var g = child(d, [2.1, 0, 0], (k * PI) / 2, 0, 0);
              pen.part(g, 'box', [0, 0.8, 0], [0.24, 1.7, 0.24], OAK);
              pen.part(g, 'sph', [0, 1.66, 0], [0.36, 0.36, 0.36], GOLD, { m: 'metal' });
            }
            var go = q.rise > 0.02 && q.rise < 0.98,
              sw = go ? Math.sin(a) * 0.5 : 0;
            person(pen, child(f, [2.2, -3.0, 2.4], 0, PI, 0), {
              hat: HATS.flatcap,
              hatColour: '#2a62c8',
              kit: [{ k: 'neckerchief', c: '#e8b83a' }],
              t: t,
              lean: 0.2 + sw * 0.3,
              aimL: [0.3, 1.9 + sw, 1.6],
              aimR: [-0.3, 1.9 - sw, 1.6],
              nod: 0.1,
              turn: go ? 0 : Math.sin(t * 0.7) * 0.5
            });
          }
        };
      });
      var OAK = '#a8743e';
      /* The lady on the air.  She goes up off the couch, the hoop goes over
       her from end to end, and she comes down again when she is asked to. */
      Rigs.register('cabinet_levitation', function (spec) {
        return {
          radius: 11,
          draw: function (pen, t) {
            if (hid(pen, spec.p, 80, 30)) return;
            var c = t % 20,
              up = smooth((c - 2) / 3.5) * (1 - smooth((c - 15.5) / 3)),
              y = 0.55 + up * (4.6 + Math.sin(t * 1.3) * 0.25),
              f = frame(spec.p, 0, 1);
            // lying along x, head to the right, her face to the ceiling
            var lie = child(
              frame([spec.p[0] - 2.7, spec.p[1] + y, spec.p[2]], -PI / 2, 1),
              [0, 0, 0],
              -PI / 2,
              0,
              Math.sin(t * 0.9) * 0.03 * up
            );
            person(pen, lie, {
              t: t,
              la: -0.14,
              ra: -0.14,
              lx: 0.05,
              rx: 0.05,
              hat: HATS.tiara,
              hatColour: '#ffe08a',
              wear: [WEAR.tutu ? WEAR.tutu('#ff9ac8') : null].filter(Boolean)
            });
            // what she is lying on is a silk, and it hangs down
            for (var k = 0; k < 7; k++)
              pen.part(
                child(f, [-2.4 + k * 0.8, y - 0.62 - (0.5 + up * 0.5), 0], 0, 0, Math.sin(t * 1.4 + k) * 0.03),
                'box',
                [0, 0, 0],
                [0.84, 1.0 + up * 1.0, 2.2 - (k % 2) * 0.1],
                k % 2 ? '#8a5ae0' : '#a87af8'
              );
            var h = clamp((c - 7.5) / 5, 0, 1),
              go = h > 0 && h < 1,
              x = lerp(-5.2, 5.2, smooth(h));
            pen.part(
              child(f, [go ? x : -5.6, go ? y + 0.1 : 2.2, 0], 0, PI / 2, 0),
              'torus',
              [0, 0, 0],
              [5.4, 0.7, 5.4],
              GOLD,
              { m: 'metal', rx: PI / 2 }
            );
            // the one who is doing it
            var hx = go ? x : 0;
            person(
              pen,
              child(f, [clamp(hx * 0.5, -2, 2), -0.9, -3.4], 0, 0, 0),
              conjurer({
                t: t,
                lean: 0.06,
                aimL: go
                  ? [0.9 + (hx - clamp(hx * 0.5, -2, 2)) * 0.5, 2.6, 1.5]
                  : [1.3, 1.6 + up * 1.5 + Math.sin(t * 2) * 0.15, 1.5],
                aimR: [-1.3, 1.6 + up * 1.5 + Math.sin(t * 2 + 1) * 0.15, 1.5],
                nod: 0.1 - up * 0.3,
                wear: [WEAR.bowtie('#fbf8f0'), WEAR.waistcoat('#c81e3a'), capeOf('#1c1a26', '#8a5ae0')]
              })
            );
            if (up > 0.1) sparkle(pen, [spec.p[0], spec.p[1] + 0.3, spec.p[2]], t, 10, 2.8, y, STARS, 7);
          }
        };
      });
      /* The great saw, and a box with somebody in it who has done this every
       night for years. */
      Rigs.register('cabinet_bigsaw', function (spec) {
        return {
          radius: 9,
          draw: function (pen, t) {
            if (hid(pen, spec.p, 80, 30)) return;
            var f = frame(spec.p, 0, 1),
              c = t % 11,
              cut = c < 7 ? 1 - smooth(c / 6) : smooth((c - 8) / 1.4),
              s = Math.sin(t * 5) * (c < 6.4 ? 1 : 0),
              y = 0.6 + cut * 3.0;
            headOut(pen, child(f, [-4.4, 1.1, 0], 0, 0, PI / 2), t);
            feetOut(pen, child(f, [4.4, 1.1, 0], 0, 0, -PI / 2), t * 1.3);
            for (var k = -1; k <= 1; k += 2) {
              glove(pen, child(f, [-4.6, 1.1, k * 1.0], 0, 0, PI / 2), 0.6, 0.2 + 0.2 * Math.sin(t * 3 + k), k);
              pen.part(f, 'star', [k * 2.4, 1.1, 1.34], [1.3, 1.3, 0.1], GOLD, { m: 'metal' });
            }
            var b = child(f, [0, y, s * 1.1], 0, 0, 0);
            pen.part(b, 'box', [0, 0, 0], [0.1, 1.2, 5.6], '#eef4ff', { m: 'metal' });
            for (k = 0; k < 12; k++)
              pen.part(b, 'box', [0, -0.66, -2.5 + k * 0.46], [0.1, 0.26, 0.26], '#eef4ff', { m: 'metal', rx: PI / 4 });
            for (k = -1; k <= 1; k += 2) {
              pen.part(b, 'box', [0, 0.2, k * 3.0], [0.34, 1.5, 0.5], CRIMSON);
            }
            person(
              pen,
              child(f, [0, -2.9, 4.6 + s * 0.3], 0, PI, 0),
              conjurer({
                t: t,
                lean: 0.22 + s * 0.1,
                ll: 0.3,
                rl: -0.3,
                aimL: [0.25, y + 1.0, 1.7],
                aimR: [-0.25, y + 0.9, 1.7],
                hat: 'tophat'
              })
            );
            if (c < 6.4)
              for (k = 0; k < 6; k++) {
                var u = (t * 1.6 + k / 6) % 1;
                pen.part(
                  f,
                  'box',
                  [(hash(k) - 0.5) * 0.8, y - 0.6 - u * 2.2, (hash(k * 3) - 0.5) * 3],
                  [0.14, 0.14, 0.14],
                  '#f0d8a0'
                );
              }
          }
        };
      });
      /* The limes, following whoever they please. */
      Rigs.register('cabinet_limelight', function (spec) {
        var cols = ['#d8ffb0', '#ffc0d0', '#c0e0ff'];
        return {
          radius: 34,
          draw: function (pen, t) {
            if (hid(pen, spec.p, 90, 40)) return;
            for (var i = 0; i < spec.xs_.length; i++) {
              var a = [spec.p[0] + spec.xs_[i], spec.p[1], spec.p[2]],
                u = t * (0.25 + i * 0.05) + i * 2.1;
              var q = [
                spec.p[0] + spec.xs_[i] * 0.5 + Math.sin(u) * 9,
                spec.floor + 0.14 + i * 0.02,
                spec.p[2] - 2 + Math.cos(u * 1.3) * 5.5
              ];
              var d = [a[0] - q[0], a[1] - q[1], a[2] - q[2]],
                len = Math.hypot(d[0], d[1], d[2]);
              var g = {
                p: [(a[0] + q[0]) / 2, (a[1] + q[1]) / 2, (a[2] + q[2]) / 2],
                r: frame([0, 0, 0], Math.atan2(d[0], d[2]), 1).r,
                s: 1
              };
              pen.part(
                child(g, [0, 0, 0], Math.acos(clamp(d[1] / len, -1, 1)), 0, 0),
                'cone',
                [0, 0, 0],
                [6.4, len, 6.4],
                cols[i % 3],
                { m: 'neon', a: 0.085 }
              );
              pen.part(frame(q, 0, 1), 'cyl', [0, 0, 0], [6.6, 0.05, 6.6], cols[i % 3], { m: 'neon', a: 0.3 });
            }
          }
        };
      });
      /* A box as big as a wardrobe.  The handle goes round; the tune gets to
       the place where you know what comes next. */
      Rigs.register('cabinet_jackbox', function (spec, ctx) {
        var said = -1;
        return {
          radius: 9,
          draw: function (pen, t) {
            if (hid(pen, spec.p, 50, 12)) return;
            var T = 15,
              c = t % T,
              n = Math.floor(t / T),
              out = smooth((c - 8) / 0.18) * (1 - smooth((c - 13) / 1)),
              f = frame(spec.p, spec.yaw, 1),
              wob = c > 8 ? Math.sin((c - 8) * 13) * Math.exp(-(c - 8) * 0.9) : 0,
              k;
            if (c > 8 && c < 8.3 && said !== n) {
              said = n;
              say(ctx, 'wd_cabinet_boing', spec.p, 0.7);
            }
            // the handle on the side
            var hd = child(f, [3.5, -2.6, 0], c < 8 ? t * 3 : 8 * 3, 0, 0);
            pen.part(hd, 'box', [0, 0.5, 0], [0.24, 1.2, 0.24], GOLD, { m: 'metal' });
            pen.part(hd, 'cyl', [0.4, 1.0, 0], [0.3, 0.9, 0.3], CRIMSON, { rz: PI / 2 });
            // the lid, thrown back; the spring; the rabbit on the end of it
            var l = child(f, [0, 0.0, -2.9], -out * 1.9, 0, 0);
            pen.part(l, 'box', [0, 0.2, 2.9], [6.0, 0.4, 6.0], CRIMSON);
            for (k = 0; k < 4; k++)
              pen.part(l, 'star', [(k % 2 ? 1 : -1) * 1.6, 0.44, 2.9 + (k > 1 ? 1 : -1) * 1.6], [1.2, 1.2, 0.1], GOLD, {
                rx: -PI / 2,
                m: 'metal'
              });
            if (out > 0.02) {
              var h = 2.5 * out + wob * 0.5;
              for (k = 0; k < 7; k++)
                pen.part(
                  f,
                  'torus',
                  [Math.sin(wob + k) * 0.06, (h * k) / 7, 0],
                  [2.6, 0.9, 2.6],
                  k % 2 ? GOLD : '#dfe6f2',
                  { m: 'metal', rx: 0.1 }
                );
              rabbit(pen, child(f, [0, h - 0.6, 0], wob * 0.14, Math.sin(t * 1.4) * 0.3, wob * 0.2), 2.0, t, {
                up: 1,
                look: Math.sin(t * 2) * 0.5,
                hat: true
              });
            }
          }
        };
      });

      // ============================================================ underneath
      /* Hats that have been left alone too long hop about. */
      Rigs.register('cabinet_hophats', function (spec) {
        var P = spec.pts,
          N = P.length;
        return {
          radius: 34,
          draw: function (pen, t) {
            if (hid(pen, spec.p, 62, 14)) return;
            for (var i = 0; i < 5; i++) {
              var u = t * 0.085 + (i * N) / 5 + i * 0.37,
                s = Math.floor(u),
                k = u - s,
                a = P[(((s * 3 + i) % N) + N) % N],
                b = P[((((s + 1) * 3 + i) % N) + N) % N];
              var d = Math.hypot(b[0] - a[0], b[2] - a[2]),
                hops = Math.max(3, Math.round(d / 2.6)),
                w = clamp((k - 0.25) / 0.75, 0, 1) * hops,
                h = w - Math.floor(w),
                j = w > 0 && w < hops ? Math.sin(h * PI) : 0,
                q = (Math.floor(w) + smooth(h)) / hops;
              var f = child(
                  frame(
                    [lerp(a[0], b[0], q), spec.p[1] + j * 1.5, lerp(a[2], b[2], q)],
                    Math.atan2(b[0] - a[0], b[2] - a[2]),
                    1
                  ),
                  [0, 0, 0],
                  j > 0 ? (h - 0.5) * 0.5 : 0,
                  0,
                  0
                ),
                sq = 1 - (j > 0 ? 0 : 0.1 * Math.abs(Math.sin(t * 3 + i)));
              topHat(pen, f, 0.95, 1.75 * sq, [CRIMSON, GOLD, '#2aa8d8', '#3ad05a', '#ff7ab8'][i]);
              // two feet under the brim: now and then you see them
              if (j > 0.2)
                for (var m = -1; m <= 1; m += 2)
                  pen.part(f, 'box', [m * 0.42, -0.14, 0.2 - (h - 0.5) * 0.9], [0.44, 0.26, 0.9], WHITE_FUR);
            }
          }
        };
      });
      /* The members.  Off to the smoking room, the nursery and the larder, and
       none of them in less of a hurry than the rest. */
      Rigs.register('cabinet_rabbits', function (spec) {
        var P = spec.pts,
          N = P.length,
          cols = [WHITE_FUR, '#c8a888', '#8a8494', WHITE_FUR, '#6a5a58', '#e8d4b8'];
        // (which of the places can be gone to straight from which)
        var ways = [[1], [0, 2, 8, 7], [1, 3, 4], [2], [2, 5], [4, 6], [5, 7], [6, 1], [1, 9], [8]];
        return {
          radius: 40,
          at: [spec.p[0], spec.p[1], spec.p[2] + 8],
          draw: function (pen, t) {
            if (hid(pen, spec.p, 76, 14)) return;
            for (var i = 0; i < spec.n; i++) {
              // each goes up and down a walk of its own: eight legs, there and back
              var at = Math.floor(hash(i * 3.1) * N),
                walk = [at],
                prev = -1;
              for (var j = 0; j < 8; j++) {
                var w = ways[at],
                  nx = w[Math.floor(hash(i * 7 + j * 1.7) * w.length)];
                if (nx === prev && w.length > 1) nx = w[(w.indexOf(nx) + 1) % w.length];
                prev = at;
                at = nx;
                walk.push(at);
              }
              var L = 8,
                u = (t * (0.11 + 0.03 * hash(i)) + i * 2.3) % (2 * L),
                back = u > L,
                v = back ? 2 * L - u : u,
                s = Math.min(L - 1, Math.floor(v)),
                k = v - s,
                a = P[walk[s]],
                b = P[walk[s + 1]];
              if (back) {
                var tmp = a;
                a = b;
                b = tmp;
                k = 1 - k;
              }
              var d = Math.hypot(b[0] - a[0], b[2] - a[2]),
                hops = Math.max(2, Math.round(d / 2.2)),
                g = clamp((k - 0.2) / 0.8, 0, 1) * hops,
                h = g - Math.floor(g),
                moving = g > 0 && g < hops,
                q = (Math.floor(g) + smooth(h)) / hops,
                yaw = Math.atan2(b[0] - a[0], b[2] - a[2]);
              var off = (hash(i * 9) - 0.5) * 2.4,
                p = [lerp(a[0], b[0], q) + Math.cos(yaw) * off, spec.p[1], lerp(a[2], b[2], q) - Math.sin(yaw) * off];
              if (pen.away(p) > 60) continue;
              rabbit(pen, frame(p, yaw, 1), 0.95 + hash(i * 5) * 0.4, t + i * 3, {
                c: cols[i % 6],
                hop: moving ? h : undefined,
                up: moving ? 0 : 0.8 * Math.max(0, Math.sin(t * 0.9 + i)),
                look: moving ? 0 : Math.sin(t * 1.1 + i) * 0.7,
                hat: i % 3 === 0
              });
            }
          }
        };
      });
      /* The tank.  Up to the neck in it, upside down, in chains -- and then
       not in it at all. */
      Rigs.register('cabinet_tank', function (spec) {
        return {
          radius: 9,
          draw: function (pen, t) {
            if (hid(pen, spec.p, 58, 14)) return;
            var c = t % 24,
              inn = c < 17 ? 1 : 0,
              str = Math.sin(t * 2.6) * 0.5 + Math.sin(t * 4.1) * 0.3,
              f = frame(spec.p, 0.4, 1),
              k,
              r = spec.r;
            // the water, and the top of it, moving
            pen.part(
              frame(spec.p, 0, 1),
              'box',
              [0, spec.h * 0.47, 0],
              [r * 1.94, spec.h * 0.94, r * 1.94],
              '#3ab8ff',
              { a: 0.2 }
            );
            for (k = 0; k < 4; k++)
              pen.part(
                frame(spec.p, 0, 1),
                'box',
                [(k - 1.5) * r * 0.48, spec.h * 0.94 + Math.sin(t * 2.2 + k * 1.3) * 0.07, 0],
                [r * 0.48, 0.1, r * 1.94],
                '#c8f0ff',
                { a: 0.6 }
              );
            if (inn) {
              var b = child(f, [0, spec.h - 0.3, 0], 0, Math.sin(t * 0.7) * 0.4, PI + str * 0.05);
              pen.part(frame(spec.p, 0, 1), 'box', [0, spec.h - 0.2, 0], [2.6, 0.5, 1.5], WALNUT);
              person(pen, b, {
                t: t,
                aimL: [0.35 + str * 0.2, 1.3 + str * 0.4, 1.3],
                aimR: [-0.35 + str * 0.2, 1.3 + str * 0.4, 1.3],
                turn: str * 0.6,
                twist: str * 0.25,
                lk: 0.1,
                rk: 0.1,
                wear: [WEAR.waistcoat('#c81e3a')]
              });
              for (k = -1; k <= 1; k++)
                pen.part(
                  child(b, [0, 3.2 + k * 0.5, 0], 0, 0, 0.2 * k),
                  'torus',
                  [0, 0, 0],
                  [2.9, 0.8, 1.9],
                  '#dfe6f2',
                  { m: 'metal' }
                );
            } else {
              // the cuffs, sinking
              var s = (c - 17) / 7;
              pen.part(
                child(f, [0, lerp(spec.h * 0.6, 0.3, Math.min(1, s * 2)), 0], s * 3, 0, 1),
                'torus',
                [-0.4, 0, 0],
                [0.9, 0.5, 0.9],
                '#dfe6f2',
                { m: 'metal' }
              );
              pen.part(
                child(f, [0, lerp(spec.h * 0.6, 0.3, Math.min(1, s * 2)), 0], s * 3, 0, 1),
                'torus',
                [0.5, 0, 0],
                [0.9, 0.5, 0.9],
                '#dfe6f2',
                { m: 'metal' }
              );
            }
            var many = c > 16.4 && c < 18.6 ? 26 : 9;
            for (k = 0; k < many; k++) {
              var u = (t * (0.5 + hash(k) * 0.4) + hash(k * 3)) % 1,
                z = 0.12 + hash(k * 5) * 0.34;
              pen.part(
                frame(
                  [
                    spec.p[0] + (hash(k * 7) - 0.5) * (many > 9 ? 4.6 : 1.8),
                    spec.p[1] + 0.5 + u * (spec.h - 1),
                    spec.p[2] + (hash(k * 11) - 0.5) * (many > 9 ? 4.6 : 1.8)
                  ],
                  0,
                  1
                ),
                'sph',
                [0, 0, 0],
                [z, z, z],
                '#eafcff',
                { a: 0.7 }
              );
            }
          }
        };
      });
      Rigs.register('cabinet_stopwatch', function (spec) {
        return {
          radius: 4,
          draw: function (pen, t) {
            if (hid(pen, spec.p, 55)) return;
            var f = frame(spec.p, spec.yaw, 1),
              k;
            for (k = 0; k < 12; k++)
              pen.part(
                child(f, [0, 0, 0], 0, 0, (k * PI) / 6),
                'box',
                [0, spec.r * 0.86, 0.02],
                [0.12, 0.34, 0.05],
                JET
              );
            pen.part(
              child(f, [0, 0, 0.06], 0, 0, (-ticks(t, 5) * TAU) / 24),
              'box',
              [0, spec.r * 0.34, 0],
              [0.12, spec.r * 1.1, 0.05],
              CRIMSON
            );
            pen.part(
              child(f, [0, 0, 0.1], 0, 0, (-t * TAU) / 240),
              'box',
              [0, spec.r * 0.22, 0],
              [0.18, spec.r * 0.6, 0.05],
              JET
            );
            pen.part(f, 'cyl', [0, 0, 0.12], [0.36, 0.1, 0.36], GOLD, { rx: PI / 2, m: 'metal' });
            pen.part(f, 'cyl', [0, spec.r + 0.7, -0.1], [0.5, 0.7, 0.5], GOLD, { m: 'metal' });
          }
        };
      });
      /* Hung by the heels from the ceiling in a jacket that buckles at the
       back, and getting on nicely. */
      Rigs.register('cabinet_straitjacket', function (spec) {
        return {
          radius: 9,
          at: [spec.p[0], spec.p[1] - 5, spec.p[2]],
          draw: function (pen, t) {
            if (hid(pen, [spec.p[0], spec.p[1] - 8, spec.p[2]], 58, 14)) return;
            var c = t % 18,
              free = smooth((c - 13) / 0.8) * (1 - smooth((c - 17.2) / 0.6)),
              w = (Math.sin(t * 3.7) + Math.sin(t * 5.3) * 0.6) * (1 - free),
              sw = Math.sin(t * 1.15) * 0.16,
              k;
            var r = child(frame(spec.p, 0.6, 1), [0, 0, 0], sw * 0.6, t * 0.3, sw),
              b = child(r, [0, -2.3, 0], 0, 0, PI);
            pen.part(r, 'cyl', [0, -1.1, 0], [0.2, 2.3, 0.2], '#e8d4a0');
            pen.part(r, 'box', [0, -2.3, 0], [2.4, 0.5, 1.5], '#8a5a3a');
            var fr = person(pen, b, {
              t: t,
              twist: w * 0.3,
              sway: w * 0.12,
              lean: w * 0.1,
              turn: w * 0.5,
              aimL: free > 0.1 ? [2.6, 2.6 + Math.sin(t * 6) * 0.4, 0.6] : [-0.9, 1.0 + w * 0.15, 1.1],
              aimR: free > 0.1 ? [-2.6, 2.6 + Math.cos(t * 6) * 0.4, 0.6] : [0.9, 1.25 - w * 0.15, 1.2]
            });
            if (fr && free < 0.5) {
              var T = fr.trunk;
              pen.part(T, 'rbox', [0, 1.05, 0], [2.24, 2.3, 1.3], '#f4ead0');
              for (k = 0; k < 3; k++) {
                pen.part(T, 'box', [0, 0.35 + k * 0.7, 0], [2.3, 0.2, 1.36], '#8a5a3a');
                pen.part(T, 'box', [0.3, 0.35 + k * 0.7, -0.7], [0.4, 0.34, 0.08], GOLD, { m: 'metal' });
              }
              pen.part(T, 'rbox', [0, 1.05, 0.9], [2.0, 0.66, 0.6], '#f4ead0');
              pen.part(T, 'box', [0, 1.05, 1.0], [0.24, 0.72, 0.64], '#8a5a3a');
            } else if (fr) {
              // off it comes
              pen.part(
                child(
                  frame([spec.p[0], spec.p[1] - 9 - (c - 13) * 1.0, spec.p[2] + 1.4], t, 1),
                  [0, 0, 0],
                  t * 0.9,
                  0,
                  0.5
                ),
                'rbox',
                [0, 0, 0],
                [2.2, 2.0, 0.5],
                '#f4ead0'
              );
            }
          }
        };
      });
      /* A chain from the ceiling, a cuff on the end. */
      Rigs.register('cabinet_chain', function (spec) {
        return {
          radius: 10,
          at: [spec.p[0], spec.p[1] - 4, spec.p[2]],
          draw: function (pen, t) {
            if (hid(pen, [spec.p[0], spec.p[1] - 8, spec.p[2]], 50, 14)) return;
            var g = child(
                frame(spec.p, spec.seed, 1),
                [0, 0, 0],
                Math.sin(t * 0.9 + spec.seed) * 0.07,
                0,
                Math.cos(t * 0.8 + spec.seed) * 0.07
              ),
              n = spec.n,
              k;
            for (k = 0; k < n; k++) {
              pen.part(g, 'torus', [0, -0.4, 0], [0.66, 0.5, 0.9], '#aab2c4', {
                m: 'metal',
                rx: PI / 2,
                ry: k % 2 ? PI / 2 : 0
              });
              g = child(
                g,
                [0, -0.62, 0],
                Math.sin(t * 1.3 + k * 0.7 + spec.seed) * 0.035,
                0,
                Math.cos(t * 1.2 + k * 0.6) * 0.035
              );
            }
            if (spec.seed % 2) {
              pen.part(g, 'torus', [0, -0.5, 0], [1.5, 0.8, 1.5], GOLD, { m: 'metal', rx: PI / 2 });
              pen.part(g, 'box', [0, 0, 0], [0.5, 0.4, 0.4], GOLD, { m: 'metal' });
            } else {
              pen.part(g, 'rbox', [0, -0.5, 0], [1.1, 1.0, 0.5], GOLD, { m: 'metal' });
              pen.part(g, 'cyl', [0, -0.5, 0.27], [0.3, 0.06, 0.3], JET, { rx: PI / 2 });
            }
          }
        };
      });
      Rigs.register('cabinet_vaultwheel', function (spec) {
        return {
          radius: 5,
          draw: function (pen, t) {
            if (hid(pen, spec.p, 50)) return;
            var c = t % 12,
              a = smooth((c - 2) / 3) * TAU - smooth((c - 8) / 3) * TAU,
              f = frame(spec.p, spec.yaw, 1),
              w = child(f, [0, 0, 0.5], 0, 0, a),
              k;
            pen.part(f, 'cyl', [0, 0, 0.2], [0.8, 0.8, 0.8], GOLD, { rx: PI / 2, m: 'metal' });
            pen.part(w, 'torus', [0, 0, 0], [3.9, 0.9, 3.9], CRIMSON, { rx: PI / 2 });
            for (k = 0; k < 3; k++)
              pen.part(child(w, [0, 0, 0], 0, 0, (k * PI) / 3), 'box', [0, 0, 0], [3.1, 0.22, 0.2], '#dfe6f2', {
                m: 'metal'
              });
            for (k = 0; k < 8; k++) {
              var b = (k * PI) / 4;
              pen.part(f, 'cyl', [Math.cos(b) * 3.2, Math.sin(b) * 3.2, 0.06], [0.7, 0.3, 0.7], '#dfe6f2', {
                rx: PI / 2,
                m: 'metal'
              });
            }
          }
        };
      });
      /* Find the lady, with cups: three of them as tall as a door, and a ball.
       Watch closely.  It is not under that one. */
      Rigs.register('cabinet_cups', function (spec, ctx) {
        var said = -1,
          swaps = [
            [0, 1],
            [1, 2],
            [0, 2],
            [1, 2],
            [0, 1],
            [0, 2]
          ];
        return {
          radius: 24,
          draw: function (pen, t) {
            if (hid(pen, spec.p, 62, 14)) return;
            var T = 19,
              c = t % T,
              n = Math.floor(t / T),
              where = [0, 1, 2],
              ball = Math.floor(hash(n * 3.3) * 3),
              i,
              k;
            // six changes of place between the third second and the twelfth
            var step = clamp((c - 3) / 1.5, 0, 5.999),
              done = Math.floor(step),
              u = smooth((step - done) * 1.15),
              xs = [],
              zs = [0, 0, 0];
            for (i = 0; i < done; i++) {
              var q = swaps[(i + n) % 6];
              for (k = 0; k < 3; k++) where[k] = where[k] === q[0] ? q[1] : where[k] === q[1] ? q[0] : where[k];
            }
            for (k = 0; k < 3; k++) xs[k] = (where[k] - 1) * 12.5;
            if (c > 3 && c < 12) {
              q = swaps[(done + n) % 6];
              for (k = 0; k < 3; k++) {
                var to = where[k] === q[0] ? q[1] : where[k] === q[1] ? q[0] : where[k];
                if (to !== where[k]) {
                  zs[k] = Math.sin(u * PI) * (to > where[k] ? 1.9 : -1.9);
                  xs[k] = lerp(xs[k], (to - 1) * 12.5, u);
                }
              }
            }
            var last = c > 12 ? 1 : 0;
            if (last) {
              q = swaps[(5 + n) % 6];
              for (k = 0; k < 3; k++) {
                to = where[k] === q[0] ? q[1] : where[k] === q[1] ? q[0] : where[k];
                xs[k] = (to - 1) * 12.5;
              }
            }
            var show = smooth((c - 0.4) / 0.6) * (1 - smooth((c - 2) / 0.6)),
              tell = smooth((c - 14) / 0.7) * (1 - smooth((c - 17.6) / 0.8));
            if (c > 14 && c < 14.3 && said !== n) {
              said = n;
              say(ctx, 'wd_cabinet_tada', spec.p, 0.6);
            }
            for (k = 0; k < 3; k++) {
              var lift = k === ball ? Math.max(show, tell) : tell,
                f = child(
                  frame([spec.p[0] + xs[k], spec.p[1] + lift * 3.4, spec.p[2] + zs[k]], 0, 1),
                  [0, 0, 0],
                  0,
                  0,
                  lift * (k === 1 ? 0.25 : -0.25)
                ),
                h = spec.h;
              pen.part(f, 'cyl', [0, h * 0.24, 0], [4.7, h * 0.48, 4.7], '#e8903a', { m: 'metal' });
              pen.part(f, 'cyl', [0, h * 0.7, 0], [4.1, h * 0.46, 4.1], '#e8903a', { m: 'metal' });
              pen.part(f, 'cyl', [0, h * 0.965, 0], [3.4, h * 0.08, 3.4], '#c8702a', { m: 'metal' });
              pen.part(f, 'cyl', [0, h * 0.05, 0], [5.1, h * 0.1, 5.1], GOLD, { m: 'metal' });
              pen.part(f, 'cyl', [0, h * 0.47, 0], [4.9, h * 0.06, 4.9], GOLD, { m: 'metal' });
              pen.part(f, 'cyl', [0, h * 0.84, 0], [4.3, h * 0.05, 4.3], CRIMSON);
              for (i = -1; i <= 1; i += 2)
                pen.part(f, 'star', [0, h * 0.27, i * 2.42], [1.9, 1.9, 0.14], '#ffe9b8', { m: 'metal' });
              if (zs[k] || lift > 0.05) glove(pen, child(f, [0, h + 0.7, 0], PI, 0, 0), 2.0, 0.55);
              if (lift > 0.04) {
                if (k === ball && !last)
                  pen.part(
                    frame([spec.p[0] + xs[k], spec.p[1] + 1.15, spec.p[2] + zs[k]], 0, 1),
                    'sph',
                    [0, 0, 0],
                    [2.3, 2.3, 2.3],
                    CRIMSON
                  );
                // (what is under them in the end is not the ball)
                else if (last && k === (ball + 1 + (n % 2)) % 3)
                  rabbit(pen, frame([spec.p[0] + xs[k], spec.p[1], spec.p[2] + zs[k]], Math.sin(t) * 0.6, 1), 1.7, t, {
                    up: 1,
                    look: Math.sin(t * 1.7) * 0.6
                  });
                else if (last && k === ball)
                  for (i = 0; i < 3; i++)
                    pen.part(
                      frame(
                        [spec.p[0] + xs[k] + (i - 1) * 1.1, spec.p[1] + 0.6, spec.p[2] + zs[k] + (i % 2) * 0.5],
                        0,
                        1
                      ),
                      'sph',
                      [0, 0, 0],
                      [1.1, 1.1, 1.1],
                      '#ffe08a'
                    );
              }
            }
          }
        };
      });
      /* A pipe that drips, and the ring it makes. */
      Rigs.register('cabinet_drips', function (spec) {
        return {
          radius: 26,
          draw: function (pen, t) {
            if (hid(pen, spec.p, 50, 14)) return;
            for (var k = 0; k < 4; k++) {
              var T = 1.7 + k * 0.31,
                c = (t + k) % T,
                z = spec.p[2] - 16 + k * 9,
                h = spec.p[1] - spec.floor,
                f = Math.min(1, Math.sqrt(h / 14)),
                x = spec.p[0];
              if (c < f)
                pen.part(frame([x, spec.p[1] - 14 * c * c, z], 0, 1), 'sph', [0, 0, 0], [0.16, 0.3, 0.16], '#8ad8ff', {
                  m: 'neon'
                });
              else {
                var u = (c - f) / 0.8;
                if (u < 1)
                  pen.part(
                    frame([x, spec.floor + 0.16, z], 0, 1),
                    'torus',
                    [0, 0, 0],
                    [0.4 + u * 2.4, 0.2, 0.4 + u * 2.4],
                    '#c8f0ff',
                    { a: 0.7 * (1 - u) }
                  );
              }
            }
          }
        };
      });

      /* The paper moon, on two ropes out of the flies, and its passenger. */
      Rigs.register('cabinet_moon', function (spec) {
        return {
          radius: 14,
          at: [spec.p[0], spec.p[1] - spec.len, spec.p[2]],
          draw: function (pen, t) {
            if (hid(pen, [spec.p[0], spec.p[1] - spec.len, spec.p[2]], 90, 34)) return;
            var g = child(frame(spec.p, 0, 1), [0, 0, 0], 0, 0, Math.sin(t * 0.8) * 0.16),
              L = spec.len,
              k;
            for (k = -1; k <= 1; k += 2)
              pen.rod(point(g, [k * 3.4, 0, 0]), point(g, [k * 3.4, -L + 2.2, 0]), 0.12, '#e8d4a0');
            var m = child(g, [0, -L, 0], 0, 0, 0);
            pen.part(m, 'crescent', [0, 0, 0], [5.6, 10.0, 1.1], '#ffe08a', { m: 'neon', rz: PI / 2 });
            pen.part(m, 'crescent', [0, 0, -0.1], [6.2, 10.7, 0.9], GOLD, { m: 'metal', rz: PI / 2 });
            for (k = 0; k < 5; k++) {
              var a = k * 1.3;
              pen.rod(
                point(g, [-7 + k * 3.5, 0, -1]),
                point(g, [-7 + k * 3.5, -4 - 2.4 * hash(k), -1]),
                0.05,
                '#e8d4a0'
              );
              star(
                pen,
                child(g, [-7 + k * 3.5, -4.8 - 2.4 * hash(k), -1], 0, Math.sin(t * 0.7 + a) * 0.9, 0),
                [0, 0, 0],
                1.7,
                STARS[k]
              );
            }
            person(
              pen,
              child(m, [0, -2.6, 0.2], 0, 0, 0),
              mix(pose('wave', t, 1), {
                sit: 'chair',
                seat: 1.5,
                t: t,
                hat: HATS.tiara,
                hatColour: '#ffffff',
                ll: 0,
                turn: Math.sin(t * 0.6) * 0.4
              })
            );
          }
        };
      });
      /* The house is not quite empty tonight: a few in the stalls and the
       circle, who sit up when the trap goes. */
      Rigs.register('cabinet_audience', function (spec) {
        var P = spec.pts,
          hats = ['tophat', HATS.cloche, null, 'bowler', HATS.turban, null, HATS.cloche, 'tophat'],
          cols = ['#1c1a26', '#ff7ab8', '', '#5a3a2a', '#1c8f94', '', '#e8b83a', '#1c1a26'];
        return {
          radius: 34,
          draw: function (pen, t) {
            if (hid(pen, spec.p, 74, 26)) return;
            var q = trapAt(t),
              on = q.c > 3.4 && q.c < 12.5;
            for (var i = 0; i < P.length; i++) {
              if (pen.away(P[i]) > 58) continue;
              var f = frame(P[i], PI, 1),
                jump = on && q.c < 4.2 ? Math.sin(((q.c - 3.4) / 0.8) * PI) * 0.5 : 0;
              person(
                pen,
                child(f, [0, jump, 0], 0, 0, 0),
                mix(
                  pose('idle', t + i * 1.9, i),
                  { sit: 'chair', seat: 1.75, t: t, hat: hats[i % 8], hatColour: cols[i % 8] || undefined },
                  on ? pose('clap', t + i * 0.13, i) : { aimL: grip(1, 0.6, 0.9), aimR: grip(-1, -0.6, 0.9) },
                  { sit: 'chair', seat: 1.75, nod: on ? -0.1 : 0.08, turn: on ? 0 : Math.sin(t * 0.4 + i * 2) * 0.5 }
                )
              );
            }
          }
        };
      });

      // ========================================================== out of doors
      /* Obsidio the Great, in bronze, now and then.  The boots are always
       there. */
      Rigs.register('cabinet_founder', function (spec, ctx) {
        var said = -1;
        return {
          radius: 10,
          at: [spec.p[0], spec.p[1] + 4, spec.p[2]],
          draw: function (pen, t) {
            if (pen.away(spec.p) > 130) return;
            var T = 20,
              c = t % T,
              n = Math.floor(t / T),
              here = c > 2 && c < 12,
              k,
              f = frame([spec.p[0], spec.p[1] + 0.3, spec.p[2] - 0.5], PI, 1.55),
              br = '#c8863a';
            if (here)
              W.statue(
                pen,
                f,
                {
                  skin: br,
                  shirt: '#b0702c',
                  pants: '#9a6026',
                  hat: function (p, h) {
                    p.part(h, 'box', [0, 1.3, 0], [2.0, 0.16, 2.0], '#9a6026', { m: 'metal' });
                    p.part(h, 'box', [0, 2.0, 0], [1.24, 1.4, 1.24], '#b0702c', { m: 'metal' });
                    p.part(h, 'box', [0, 1.55, 0], [1.3, 0.3, 1.3], GOLD, { m: 'metal' });
                  },
                  face: false
                },
                {
                  la: 1.9,
                  lx: 0.5,
                  ra: 0.5,
                  rx: 0.3,
                  hold: function (p, hf, side) {
                    if (side < 0) {
                      p.part(hf, 'box', [0, 0.1, 0.9], [0.14, 0.14, 2.4], '#9a6026', { m: 'metal' });
                      star(p, child(hf, [0, 0.1, 2.3], 0, 0, t), [0, 0, 0], 0.9, '#ffe08a');
                    }
                  }
                }
              );
            var near = Math.min(Math.abs(c - 2), Math.abs(c - 12));
            if (near < 0.1 && said !== n * 2 + (c > 6 ? 1 : 0)) {
              said = n * 2 + (c > 6 ? 1 : 0);
              if (nearest(ctx, spec.p, 40)) say(ctx, 'wd_poof', spec.p, 0.6);
            }
            var d = c > 1.6 && c < 4 ? c - 1.6 : c > 11.6 && c < 14 ? c - 11.6 : -1;
            if (d >= 0)
              for (k = 0; k < 12; k++) {
                var s = (1.6 + d * 1.5) * (0.7 + hash(k) * 0.6),
                  a = k * 2.4;
                pen.part(
                  frame(
                    [
                      spec.p[0] + Math.cos(a) * (0.8 + d),
                      spec.p[1] + 0.8 + k * 0.62 + d,
                      spec.p[2] + Math.sin(a) * (0.8 + d)
                    ],
                    0,
                    1
                  ),
                  'sph',
                  [0, 0, 0],
                  [s, s * 0.8, s],
                  k % 3 ? '#e8e4ff' : '#c8a8ff',
                  { a: 0.72 * (1 - d / 2.4) }
                );
              }
          }
        };
      });
      /* The one on the hat in the park keeps an eye on the square. */
      Rigs.register('cabinet_parkrabbit', function (spec, ctx) {
        var look = 0;
        return {
          radius: 12,
          at: [spec.p[0], spec.p[1] + 3, spec.p[2]],
          update: function (dt) {
            var e = eyeOf(ctx),
              w = e ? Math.atan2(e[0] - spec.p[0], e[2] - spec.p[2]) : 0;
            w = Math.atan2(Math.sin(w - look), Math.cos(w - look));
            look += w * (1 - Math.exp(-1.2 * dt));
          },
          draw: function (pen, t) {
            if (pen.away(spec.p) > 150) return;
            var c = t % 9,
              hop = c < 1.6 ? (c % 0.8) / 0.8 : -1,
              f = frame(spec.p, look, 1);
            var h = rabbit(pen, child(f, [0, 0, 0], 0, 0, 0), 4.2, t, {
              up: hop < 0 ? 0.9 : 0.3,
              hop: hop < 0 ? undefined : hop,
              look: Math.sin(t * 0.9) * 0.3,
              nod: 0.12
            });
            // a monocle and a white tie: one is a member
            pen.part(h, 'torus', [0.2, 0.2, 0.43], [0.34, 0.12, 0.34], GOLD, { m: 'metal', rx: PI / 2 });
            for (var k = -1; k <= 1; k += 2)
              pen.part(h, 'box', [k * 0.14, -0.3, 0.32], [0.26, 0.2, 0.1], CRIMSON, { rz: k * 0.2 });
          }
        };
      });
      /* A cab comes along the far side of the square.  Half way along there is
       a puff of smoke, and no cab; and it comes out of another, further on. */
      Rigs.register('cabinet_vancab', function (spec, ctx) {
        var said = '';
        function cab(pen, f, t, a) {
          var o = a < 1 ? { a: a } : null,
            oo = a < 1 ? { a: a, m: 'neon' } : { m: 'neon' };
          pen.part(f, 'box', [0, 1.6, 0], [5.2, 0.8, 12], JET, o);
          pen.part(f, 'box', [0, 3.6, -1.6], [5, 3.2, 6.6], '#c81e3a', o);
          pen.part(f, 'box', [0, 6.6, -1.6], [5.2, 2.8, 6.8], JET, o);
          pen.part(f, 'box', [0, 8.2, -1.6], [5.6, 0.4, 7.4], '#c81e3a', o);
          pen.part(f, 'box', [0, 3.3, 4.2], [3.4, 2.6, 4.6], '#c81e3a', o);
          pen.part(f, 'box', [0, 3.3, 6.56], [3.2, 2.5, 0.3], GOLD, o);
          for (var s = -1; s <= 1; s += 2) {
            pen.part(f, 'box', [s * 2.64, 6.5, -1.6], [0.08, 2, 5.4], '#ffe9a8', oo);
            pen.part(f, 'sph', [s * 2.0, 3.9, 6.4], [1.2, 1.2, 1.2], '#fff2c0', oo);
            for (var e = -1; e <= 1; e += 2) {
              var w = child(f, [s * 2.7, 1.4, e * 3.9], t * 5, 0, 0);
              pen.part(w, 'cyl', [0, 0, 0], [2.8, 0.6, 2.8], '#26242e', { rz: PI / 2, a: a });
              pen.part(w, 'box', [s * 0.34, 0, 0], [0.1, 2.2, 0.26], GOLD, o);
              pen.part(w, 'box', [s * 0.34, 0, 0], [0.1, 0.26, 2.2], GOLD, o);
            }
            if (a === 1)
              pen.part(f, 'cone', [s * 2.0, 3.2, 13], [5, 12, 5], '#fff2c0', { m: 'neon', a: 0.07, rx: -PI / 2 });
          }
        }
        return {
          radius: 20,
          at: spec.p,
          draw: function (pen, t) {
            if (pen.eye && pen.eye[1] < -1) return;
            var T = 27,
              c = t % T,
              n = Math.floor(t / T),
              H = spec.half,
              v = 11,
              x = -H + c * v,
              gone = -14,
              back = 26,
              k,
              a = 1;
            // it goes in a puff at ``gone`` and is out again at ``back``
            if (x > H + 6) return;
            var px = x < gone ? x : x < back ? null : x;
            if (px !== null)
              cab(
                pen,
                child(
                  frame([spec.p[0] + px, spec.p[1] + Math.abs(Math.sin(t * 9)) * 0.05, spec.p[2]], PI / 2, 1),
                  [0, 0, 0],
                  0,
                  0,
                  0
                ),
                t,
                a
              );
            [gone, back].forEach(function (g, i) {
              var d = (x - g) / v;
              if (d < -0.15 || d > 2.6) return;
              if (d > 0 && d < 0.2 && said !== n + ':' + i) {
                said = n + ':' + i;
                if (nearest(ctx, [spec.p[0] + g, 1, spec.p[2]], 70))
                  say(ctx, 'wd_poof', [spec.p[0] + g, 3, spec.p[2]], 0.5);
              }
              for (k = 0; k < 16; k++) {
                var s = (2.4 + Math.max(0, d) * 2.2) * (0.7 + hash(k) * 0.7),
                  b = k * 2.4,
                  r = 1.5 + Math.max(0, d) * 2.4;
                pen.part(
                  frame(
                    [
                      spec.p[0] + g + Math.cos(b) * r * 1.6,
                      spec.p[1] + 2 + hash(k * 3) * 6 + Math.max(0, d) * 1.4,
                      spec.p[2] + Math.sin(b) * r
                    ],
                    0,
                    1
                  ),
                  'sph',
                  [0, 0, 0],
                  [s, s * 0.8, s],
                  ['#ffffff', '#d8c8ff', '#ffd0e0'][k % 3],
                  { a: 0.75 * (1 - Math.max(0, d) / 2.6) }
                );
              }
              if (d > 0 && d < 1)
                for (k = 0; k < 10; k++)
                  star(
                    pen,
                    frame(
                      [
                        spec.p[0] + g + Math.cos(k * 0.63) * d * 9,
                        spec.p[1] + 5 + Math.sin(k * 1.9) * 3 + d * 4,
                        spec.p[2] + Math.sin(k * 0.63) * d * 7
                      ],
                      0,
                      1
                    ),
                    [0, 0, 0],
                    1.4 * (1 - d),
                    STARS[k % 5],
                    { rz: t * 4 }
                  );
            });
          }
        };
      });
      /* Good evening.  Good evening.  (It is under the hat.) */
      Rigs.register('cabinet_doorman', function (spec, ctx) {
        var tip = 0,
          yaw = spec.yaw;
        return {
          blocks: false,
          radius: 6,
          update: function (dt) {
            var by = nearest(ctx, spec.p, 13);
            tip = approach(tip, by ? 1 : 0, 5, dt);
            if (by) {
              var w = Math.atan2(by.pos[0] - spec.p[0], by.pos[2] - spec.p[2]) - spec.yaw;
              yaw = approach(yaw, spec.yaw + clamp(Math.atan2(Math.sin(w), Math.cos(w)), -1.1, 1.1), 3, dt);
            }
          },
          draw: function (pen, t) {
            if (pen.away(spec.p) > 90) return;
            var f = frame(spec.p, yaw, 1),
              k = smooth(tip);
            var fr = person(
              pen,
              f,
              mix(pose('idle', t, 3), {
                t: t,
                hat: null,
                lean: k * 0.16,
                aimR: k > 0.02 ? [lerp(-1.2, -0.9, k), lerp(0.1, 4.6, k), lerp(0.4, 0.5, k)] : undefined,
                wear: [coat('#c81e3a'), WEAR.bowtie('#fbf8f0')]
              })
            );
            if (!fr) return;
            var top = fr.top || child(fr.head, [0, 1.3, 0], 0, 0, 0);
            topHat(pen, child(top, [k * -0.9, k * 1.5 - 0.02, 0], 0, 0, k * 0.5), 0.76, 1.3, GOLD);
            if (k > 0.15) dove(pen, child(top, [0, 0, 0], 0, Math.sin(t * 0.9) * 0.6, 0), t, 0.9, false);
          }
        };
      });
      /* A long coat with brass buttons. */
      function coat(c) {
        return function (pen, fr, B) {
          var T = fr.trunk,
            P = fr.pelvis;
          pen.part(T, 'rbox', [0, 1.05, 0], [2.14, 2.3, 1.22], c);
          pen.part(P, 'box', [0, -0.4, 0], [2.16, 1.5, 1.24], c);
          for (var k = 0; k < 4; k++)
            for (var s = -1; s <= 1; s += 2)
              pen.part(T, 'sph', [s * 0.36, 0.3 + k * 0.5, 0.62], [0.2, 0.2, 0.1], GOLD, { m: 'metal' });
          for (s = -1; s <= 1; s += 2) pen.part(T, 'box', [s * 1.1, 2.0, 0], [0.7, 0.16, 0.9], GOLD, { m: 'metal' });
        };
      }
      /* Handkerchiefs, corner to corner, and no end to them: the whole line
       keeps coming out of the wall. */
      Rigs.register('cabinet_silks', function (spec) {
        var A = spec.p,
          B = spec.q,
          cols = ['#ff4a5a', '#ffb02a', '#ffe84a', '#3ad06a', '#3aa8ff', '#8a5aff', '#ff6ac8'],
          mid = [(A[0] + B[0]) / 2, (A[1] + B[1]) / 2, (A[2] + B[2]) / 2],
          yaw = Math.atan2(B[0] - A[0], B[2] - A[2]) - PI / 2;
        return {
          radius: 18,
          at: mid,
          draw: function (pen, t) {
            if (pen.away(mid) > 110 || (pen.eye && pen.eye[1] < -1)) return;
            var n = spec.n,
              s = t * 0.5,
              k0 = Math.floor(s),
              L = Math.hypot(B[0] - A[0], B[2] - A[2]) / n,
              prev = null;
            for (var k = 0; k <= n; k++) {
              var u = (k + s - k0) / n;
              if (u > 1) break;
              var p = [lerp(A[0], B[0], u), lerp(A[1], B[1], u) - Math.sin(u * PI) * 2.2, lerp(A[2], B[2], u)],
                f = child(frame(p, yaw, 1), [0, 0, 0], Math.sin(t * 1.7 + k * 0.8) * 0.4, 0, 0);
              pen.part(f, 'box', [0, -0.66, 0], [L * 0.86, 1.3, 0.08], cols[(((k - k0) % 7) + 7) % 7]);
              pen.part(
                child(f, [0, -1.3, 0], Math.sin(t * 2.3 + k) * 0.3, 0, 0),
                'box',
                [0, -0.4, 0],
                [L * 0.7, 0.9, 0.07],
                cols[(((k - k0) % 7) + 7) % 7]
              );
              pen.part(f, 'sph', [L * 0.46, 0, 0], [0.34, 0.34, 0.34], cols[(((k - k0 + 1) % 7) + 7) % 7]);
              if (prev) pen.rod(prev, p, 0.07, '#f6eed8');
              prev = p;
            }
          }
        };
      });
      Rigs.register('cabinet_alleycat', function (spec, ctx) {
        var look = 0;
        return {
          radius: 5,
          update: function (dt) {
            var e = eyeOf(ctx),
              w = e && dist(e, spec.p) < 40 ? Math.atan2(e[0] - spec.p[0], e[2] - spec.p[2]) - spec.yaw : 0;
            look = approach(look, clamp(Math.atan2(Math.sin(w), Math.cos(w)), -1.4, 1.4), 3, dt);
          },
          draw: function (pen, t) {
            if (pen.away(spec.p) > 60) return;
            cat(pen, frame(spec.p, spec.yaw, 1.1), t, '#e8742a', { look: look });
          }
        };
      });
      /* What is left of the tricks: they come up off the grass and go about
       among the stones. */
      Rigs.register('cabinet_ghosts', function (spec) {
        var pale = '#b8f0ff';
        return {
          radius: 30,
          draw: function (pen, t) {
            if (pen.away(spec.p) > 110 || (pen.eye && pen.eye[1] < -1)) return;
            for (var i = 0; i < spec.n; i++) {
              var a = t * (0.11 + i * 0.015) + i * 1.3,
                p = [
                  spec.p[0] + Math.sin(a) * (7 + i),
                  spec.p[1] + 3.2 + Math.sin(t * 0.8 + i) * 0.9,
                  spec.p[2] + Math.cos(a * 0.8) * (22 - i * 2)
                ],
                f = frame(p, a + PI / 2, 1),
                o = { m: 'neon', a: 0.55 },
                k;
              if (i % 5 === 0) {
                pen.part(f, 'box', [0, 0.4, 0], [0.9, 0.8, 1.5], pale, o);
                pen.part(f, 'box', [0, 1.0, 0.7], [0.56, 0.56, 0.56], pale, o);
                pen.part(f, 'box', [0, 1.0, 1.1], [0.2, 0.16, 0.3], '#ffe08a', o);
                for (k = -1; k <= 1; k += 2)
                  pen.part(
                    child(f, [k * 0.45, 0.7, 0], 0, 0, k * Math.sin(t * 6) * 0.6),
                    'box',
                    [k * 0.8, 0, 0],
                    [1.6, 0.08, 0.9],
                    pale,
                    o
                  );
                for (k = 0; k < 7; k++)
                  pen.part(f, 'box', [Math.sin(k * 0.9) * 1.6, 0.5, Math.cos(k * 0.9) * 1.6], [0.1, 3.4, 0.1], pale, o);
                pen.part(f, 'torus', [0, 2.2, 0], [4, 0.4, 4], pale, o);
              } else if (i % 5 === 1)
                for (k = 0; k < 3; k++) {
                  var g = child(
                    f,
                    [(k - 1) * 1.7, Math.sin(t * 2 + k * 2) * 0.5, 0],
                    Math.sin(t + k) * 0.3,
                    t * 0.8 + k,
                    0
                  );
                  pen.part(g, 'box', [0, 0.8, 0], [1.5, 2.1, 0.08], pale, { m: 'neon', a: 0.5 });
                  pen.part(g, 'heart', [0, 0.8, 0], [0.8, 0.8, 0.2], '#ff9ac0', o);
                }
              else if (i % 5 === 2) {
                pen.part(f, 'cyl', [0, 0, 0], [3.0, 0.16, 2.8], pale, o);
                pen.part(f, 'cyl', [0, 0.9, 0], [2, 1.8, 2], pale, o);
                for (k = -1; k <= 1; k += 2)
                  pen.part(f, 'box', [k * 0.4, 2.5, 0], [0.34, 1.6 + 0.2 * Math.sin(t * 3 + k), 0.2], pale, o);
              } else if (i % 5 === 3) {
                pen.part(f, 'egg', [0, 0.8, 0], [1.3, 1.7, 1.3], pale, o);
                for (k = 0; k < 6; k++)
                  pen.part(f, 'box', [Math.sin(t * 2 + k) * 0.6, 0.2 - k * 0.45, 0], [1.1 - k * 0.12, 0.5, 0.1], pale, {
                    m: 'neon',
                    a: 0.5 - k * 0.07,
                    rz: Math.sin(t * 2 + k) * 0.3
                  });
              } else {
                pen.part(f, 'box', [0, 0.9, 0], [1.1, 1.4, 1.1], '#9ad0c0', o);
                for (k = 0; k < 5; k++) {
                  var l = child(f, [0, 1.5, 0], 0, (k * TAU) / 5, 0);
                  pen.part(l, 'box', [0, 0.6, 0.6], [0.4, 0.1, 1.9], '#8affc0', {
                    m: 'neon',
                    a: 0.55,
                    rx: -0.9 + Math.sin(t * 1.4 + k) * 0.1
                  });
                }
              }
              pen.part(f, 'sph', [0, 0.6, 0], [4.4, 4.0, 4.4], pale, { m: 'neon', a: 0.07 });
            }
          }
        };
      });
      /* Fog, lying in the square and the mews: long flat banks of it, going by. */
      Rigs.register('cabinet_fog', function (spec) {
        var P = spec.pts;
        return {
          radius: 120,
          draw: function (pen, t) {
            if (pen.eye && pen.eye[1] < -1) return;
            for (var i = 0; i < P.length; i++) {
              var x = P[i][0] + Math.sin(t * 0.06 + i * 1.7) * 13,
                z = P[i][2] + Math.cos(t * 0.05 + i * 2.3) * 5,
                s = 1 + 0.16 * Math.sin(t * 0.2 + i),
                e = pen.eye;
              // (never a sheet of it right across the eye)
              var near = e ? Math.hypot(e[0] - x, e[2] - z) : 99,
                a = 0.15 * clamp((near - 9) / 16, 0, 1);
              if (a < 0.01) continue;
              pen.part(
                frame([x, P[i][1] + Math.sin(t * 0.3 + i) * 0.3, z], i, 1),
                'sph',
                [0, 0, 0],
                [30 * s, 4.6, 17 * s],
                i % 2 ? '#c8b8ff' : '#e0d4ff',
                { a: a }
              );
              pen.part(
                frame([x + 9, P[i][1] + 1.4, z - 3], i * 2, 1),
                'sph',
                [0, 0, 0],
                [19 * s, 3.4, 12 * s],
                '#d8ccff',
                { a: a * 0.8 }
              );
            }
          }
        };
      });
      /* Two lights on the sky from the theatre's roof: a card's pips go by in
       them, one suit after another. */
      Rigs.register('cabinet_searchlights', function (spec) {
        var P = spec.pts;
        return {
          radius: 160,
          at: [spec.p[0], spec.p[1] + 60, spec.p[2]],
          draw: function (pen, t) {
            if (pen.eye && pen.eye[1] < -1) return;
            for (var i = 0; i < P.length; i++) {
              var f = child(
                  frame(P[i], i * PI, 1),
                  [0, 0, 0],
                  0.42 + Math.sin(t * 0.17 + i * 2) * 0.24,
                  0,
                  Math.sin(t * 0.23 + i * 1.4) * 0.5
                ),
                L = 150;
              pen.part(f, 'cone', [0, L / 2, 0], [20, L, 20], i % 2 ? '#ffe0a8' : '#c8d8ff', {
                m: 'neon',
                a: 0.07,
                rx: PI
              });
              pen.part(f, 'cone', [0, L / 2, 0], [11, L, 11], '#ffffff', { m: 'neon', a: 0.06, rx: PI });
              pen.part(f, 'cyl', [0, 0.4, 0], [3.2, 3.0, 3.2], JET);
              pen.part(f, 'cyl', [0, 2.0, 0], [3.0, 0.3, 3.0], '#fff8e0', { m: 'neon' });
              pen.part(frame(P[i], 0, 1), 'box', [0, -1.2, 0], [3.6, 1.2, 2.6], GOLD_DARK);
            }
          }
        };
      });
      /* The pack that went up the well comes down over the square, the
       garden and the mews: cards, turning over and over, all night. */
      Rigs.register('cabinet_cardfall', function (spec) {
        var area = [spec.pts[0][0], spec.pts[1][0], spec.pts[0][2], spec.pts[1][2]],
          N = spec.n,
          W0 = area[1] - area[0],
          D0 = area[3] - area[2];
        return {
          radius: 150,
          draw: function (pen, t) {
            var e = pen.eye;
            if (!e || e[1] < -1) return;
            var wild = Club.storm;
            for (var i = 0; i < N; i++) {
              var T = 17 + hash(i) * 9,
                u = (t / T + hash(i * 3.7)) % 1,
                n = Math.floor(t / T + hash(i * 3.7));
              var x = area[0] + hash(i * 5.1 + n * 1.3) * W0 + Math.sin(t * 0.8 + i) * 2.4,
                z = area[2] + hash(i * 8.3 + n * 2.1) * D0 + Math.cos(t * 0.7 + i * 2) * 2.4,
                y = spec.p[1] * (1 - u) + 0.5;
              var d = Math.hypot(x - e[0], z - e[2]);
              if (d > 95) continue;
              card(
                pen,
                child(
                  frame([x, y, z], i + t * 0.6, 1),
                  [0, 0, 0],
                  t * (1.1 + hash(i) * (1 + wild)) + i,
                  0,
                  Math.sin(t * 1.3 + i) * 0.7
                ),
                (i * 7 + n) % 52,
                1.5,
                null
              );
            }
          }
        };
      });
      /* Bunting over the square: strings of little cards. */
      Rigs.register('cabinet_bunting', function (spec) {
        var P = spec.pts;
        return {
          radius: 80,
          draw: function (pen, t) {
            if (pen.eye && pen.eye[1] < -1) return;
            for (var s = 0; s + 1 < P.length; s += 2) {
              var A = P[s],
                B = P[s + 1],
                L = Math.hypot(B[0] - A[0], B[2] - A[2]),
                n = Math.round(L / 2.3),
                yaw = Math.atan2(B[0] - A[0], B[2] - A[2]) - PI / 2,
                prev = A,
                m = [(A[0] + B[0]) / 2, A[1], (A[2] + B[2]) / 2];
              if (pen.away(m) > 105) continue;
              for (var k = 1; k <= n; k++) {
                var u = k / n,
                  p = [lerp(A[0], B[0], u), lerp(A[1], B[1], u) - Math.sin(u * PI) * L * 0.07, lerp(A[2], B[2], u)];
                pen.rod(prev, p, 0.09, '#f6eed8');
                if (k < n) {
                  var f = child(frame(p, yaw, 1), [0, 0, 0], Math.sin(t * 1.9 + k * 0.7 + s) * 0.45, 0, 0),
                    su = SUITS[(k + s) % 4];
                  if (k % 2)
                    pen.part(f, 'box', [0, -0.8, 0], [1.1, 1.5, 0.06], INK[su], {
                      dec: 'cab_c_' + RANKS[(k * 5 + s) % 13],
                      dw: 1
                    });
                  else
                    pen.part(
                      f,
                      'tri',
                      [0, -0.66, 0],
                      [1.3, 1.3, 0.08],
                      [CRIMSON, GOLD, '#2a62c8', EMERALD][((k / 2 + s) % 4) | 0],
                      { rz: PI }
                    );
                }
                prev = p;
              }
            }
          }
        };
      });
      // (what the shuffle throws about is drawn with the same hands)
      Club.card = card;
      Club.star = star;
      Club.glove = glove;
      Club.child = child;
      Club.frame = frame;
    })();

  // ============================================================ the twist
  /* THE GREAT SHUFFLE, from the floor.  Everybody has a card pinned to them,
     to be read from close by: it is the only thing the shuffle leaves alone. */
  var PIN = 16;
  if (global.WdTwists)
    global.WdTwists.register('shuffle', function (api) {
      var glimpse = { ids: [], until: 0 },
        flash = 0,
        veil = { c: GOLD, k: 0 },
        pops = [];
      var TELL = {
        red: 'red',
        black: 'black',
        high: 'an eight or better',
        low: 'a seven or under',
        spade: 'a spade',
        heart: 'a heart',
        diamond: 'a diamond',
        club: 'a club'
      };
      var GLOW = { spade: '#b48cff', heart: '#ff8a9a', diamond: '#ffd27a', club: '#8affc0' };
      function ink(n) {
        return ['#b8a8ff', '#ff6a7a', '#ffa04a', '#6ae0a0'][(n / 13) | 0];
      }
      /* A ring of cards going round somebody while their face is changed. */
      function pop(id) {
        pops.push({ id: id, at: api.now() });
      }
      function changed() {
        flash = 1;
        api.people().forEach(function (p) {
          pop(p.me ? 'me' : p.id);
        });
      }
      return {
        text: {
          warn: 'A ROLL ON THE DRUM',
          warnSub: 'The pack is about to be shuffled, and you are in it',
          on: 'THE GREAT SHUFFLE',
          onSub: 'Every face and every name is somebody else’s. Only the cards are true',
          off: 'Everybody is themselves again',
          colour: GOLD,
          chip: 'THE GREAT SHUFFLE',
          warnSound: 'wd_cabinet_roll',
          onSound: 'wd_cabinet_shuffle',
          offSound: 'wd_cabinet_tada'
        },
        reset: function () {
          Club.cards = {};
          Club.mine = null;
          Club.known = [];
          Club.storm = 0;
          glimpse = { ids: [], until: 0 };
          pops = [];
          veil.k = flash = 0;
        },
        state: function (tw) {
          Club.cards = tw.c || {};
          var mine = Club.cards[api.client.myId];
          Club.mine = mine === undefined ? null : mine;
          Club.known = tw.known || [];
        },
        start: function () {
          changed();
        },
        end: function () {
          changed();
        },
        event: function (msg) {
          if (msg.k === 'hint' && msg.hint === 'glimpse')
            glimpse = { ids: msg.ids || [], until: api.now() + (msg['for'] || 6) };
        },
        message: function (msg) {
          if (msg.what === 'cut') {
            changed();
            api.play('wd_cabinet_shuffle', null, 0.9);
            api.arena.banner('THE PACK IS CUT', 'All change!', 'go', 2200);
          } else if (msg.what === 'vanish') {
            Club.flash[msg.a] = (Club.flash[msg.a] || 0) + 1;
            Club.flash[msg.b] = (Club.flash[msg.b] || 0) + 1;
            if (msg.id === api.client.myId) {
              veil.c = GLOW[String(msg.a).split('_')[0]] || GOLD;
              veil.k = 1;
            }
          }
        },
        moved: function (msg) {
          if (msg.fx !== 'cabinet') return false;
          [msg.a, msg.b].forEach(function (at, i) {
            var p = [at[0], at[1] + 2.6, at[2]];
            api.puff(p, { n: 20, colours: ['#ffffff', '#e8d8ff', '#ffe0a8'] });
            api.burst(p, {
              n: 12,
              colours: ['#ffe08a', '#ffffff', '#ff8ac8', '#8ad8ff'],
              kind: 'star',
              m: 'neon',
              size: 0.7,
              speed: 9,
              up: 8,
              life: 1.0
            });
            api.ring(at, { to: 7, colour: '#ffe08a', a: 0.6 });
            api.play('wd_cabinet_vanish', p, i ? 0.9 : 0.7);
          });
          return true;
        },
        hud: function (tw) {
          var out =
            Club.mine === null
              ? ''
              : 'your card: <b style="color:' + ink(Club.mine) + '">' + cardText(Club.mine) + '</b>';
          if (Club.known.length)
            out +=
              (out ? ' &bull; ' : '') +
              'the murderer’s: <b style="color:#ffd27a">' +
              Club.known
                .map(function (k) {
                  return TELL[k] || k;
                })
                .join(', ') +
              '</b>';
          return out;
        },
        nameTag: function (player) {
          var n = Club.cards[player.id];
          if (n === undefined || (api.now() < glimpse.until && glimpse.ids.indexOf(player.id) >= 0)) return null;
          var e = api.eye(),
            p = player.pos;
          if (!p || Math.hypot(p[0] - e[0], p[1] - e[1], p[2] - e[2]) > PIN) return null;
          return { sub: cardText(n) };
        },
        step: function (dt) {
          Club.storm = Math.max(0, Math.min(1, Club.storm + (api.on() ? dt * 1.5 : -dt * 0.8)));
          flash = Math.max(0, flash - dt * 1.6);
          veil.k = Math.max(0, veil.k - dt * 1.9);
          if (veil.k > 0) return { veil: veil.c, veilAlpha: veil.k * 0.85 };
          if (flash > 0) return { veil: '#fff0c8', veilAlpha: flash * flash * 0.5 };
          return Club.storm > 0 ? { ambient: '#ffe8c0' } : null;
        },
        draw: function (renderer, dt, time) {
          if (!Club.card) return;
          var pen = api.pen(renderer),
            e = api.eye(),
            folk = api.people(),
            i,
            k;
          // ---- the cards, all round whoever is looking
          if (Club.storm > 0.01)
            for (i = 0; i < 46; i++) {
              var r = 6 + api.hash(i) * 22,
                a = time * (0.5 + api.hash(i * 3) * 0.7) * (i % 2 ? 1 : -1) + i * 2.4,
                y = ((api.hash(i * 5) * 15 + time * (1.4 + api.hash(i * 7) * 2.2)) % 15) - 6;
              var s = Club.storm * Math.sin(((y + 6) / 15) * Math.PI);
              if (s < 0.05) continue;
              Club.card(
                pen,
                Club.child(
                  Club.frame([e[0] + Math.sin(a) * r, e[1] + y, e[2] + Math.cos(a) * r], a + Math.PI / 2, 1),
                  [0, 0, 0],
                  time * 2.3 + i,
                  0,
                  Math.sin(time * 2 + i) * 0.8
                ),
                (i * 7) % 52,
                1.3 * s
              );
            }
          // ---- a ring of them round everybody who has just been changed
          var now = api.now();
          pops = pops.filter(function (q) {
            return now - q.at < 1.3;
          });
          pops.forEach(function (q) {
            var who = folk.filter(function (p) {
              return q.id === 'me' ? p.me : p.id === q.id;
            })[0];
            if (!who || q.id === 'me' || pen.away(who.p) > 70) return;
            var u = (now - q.at) / 1.3,
              w = Math.sin(u * Math.PI);
            for (k = 0; k < 9; k++) {
              var b = (k * TAU) / 9 + u * 9;
              Club.card(
                pen,
                Club.child(
                  Club.frame(
                    [
                      who.p[0] + Math.sin(b) * (1.3 + w * 1.5),
                      who.p[1] + 0.8 + (k % 3) * 1.7 + u,
                      who.p[2] + Math.cos(b) * (1.3 + w * 1.5)
                    ],
                    b,
                    1
                  ),
                  [0, 0, 0],
                  Math.sin(u * 9 + k) * 0.6,
                  0,
                  0
                ),
                (k * 11) % 52,
                1.3 * w + 0.01
              );
            }
          });
          // ---- everybody's own card, pinned to them
          folk.forEach(function (p) {
            var n = Club.cards[p.id];
            if (p.me || n === undefined || pen.away(p.p) > 26) return;
            Club.card(pen, Club.child(Club.frame(p.p, p.yaw, 1), [0.5, 3.42, 0.6], 0, 0, -0.12), n, 0.72);
          });
        },
        body: function (renderer, b) {
          // the card they carried, face up beside them
          if (!Club.card || !b.tw || b.tw.c === undefined) return false;
          var pen = api.pen(renderer);
          if (pen.away(b.p) < 50) {
            var bob = 0.14 + Math.sin(api.now() * 1.6 + b.id) * 0.06;
            Club.card(
              pen,
              Club.child(
                Club.frame([b.p[0], b.p[1] + bob, b.p[2]], b.yaw, 1),
                [2.5, 0.1, 0.4],
                -Math.PI / 2 + 0.16,
                0,
                0.3
              ),
              b.tw.c,
              1.9
            );
          }
          return false;
        }
      };
    });

  // ============================================================== sounds
  var GA = global.GameAudio;
  if (GA && GA.register)
    (function () {
      function flutter(self, n, ms, gain, from) {
        for (var i = 0; i < n; i++)
          (function (i) {
            self.later(i * ms, function () {
              this.noise({
                filter: 'bandpass',
                freq: (from || 2600) + (i % 5) * 340,
                freqEnd: 1400,
                dur: 0.045,
                gain: gain
              });
            });
          })(i);
      }
      // a pack run through the thumbs
      GA.register('wd_cabinet_riffle', function (vol) {
        flutter(this, 22, 19, 0.13 * vol);
      });
      // a roll on the side drum, getting nearer
      GA.register('wd_cabinet_roll', function (vol) {
        for (var i = 0; i < 64; i++)
          (function (i) {
            this.later(i * 46, function () {
              this.noise({
                filter: 'bandpass',
                freq: 1500,
                freqEnd: 700,
                dur: 0.06,
                gain: (0.03 + (0.11 * i) / 64) * vol
              });
              this.tone({ type: 'triangle', freq: 190, freqEnd: 150, dur: 0.05, gain: (0.01 + (0.03 * i) / 64) * vol });
            });
          }).call(this, i);
      });
      // the cymbal, and fifty-two cards let go at once
      GA.register('wd_cabinet_shuffle', function (vol) {
        this.noise({ filter: 'highpass', freq: 5200, freqEnd: 3000, dur: 1.9, gain: 0.26 * vol });
        this.tone({ type: 'square', freq: 3120, freqEnd: 2900, dur: 1.1, gain: 0.012 * vol });
        this.tone({ type: 'square', freq: 4210, freqEnd: 4000, dur: 0.9, gain: 0.009 * vol });
        flutter(this, 46, 24, 0.09 * vol, 3000);
        [523, 659, 784, 1047, 1319].forEach(function (f, i) {
          this.later(90 + i * 60, function () {
            this.tone({ type: 'triangle', freq: f, dur: 0.34, gain: 0.07 * vol });
          });
        }, this);
      });
      // ta-da
      GA.register('wd_cabinet_tada', function (vol) {
        [
          [392, 523, 659],
          [523, 659, 784, 1047]
        ].forEach(function (c, i) {
          this.later(i * 190, function () {
            c.forEach(function (f) {
              this.tone({ type: 'sawtooth', freq: f, dur: i ? 0.95 : 0.15, gain: 0.03 * vol });
              this.tone({ type: 'triangle', freq: f * 2, dur: i ? 0.8 : 0.12, gain: 0.025 * vol });
            }, this);
            if (i) this.noise({ filter: 'highpass', freq: 6000, freqEnd: 3600, dur: 1.1, gain: 0.1 * vol });
          });
        }, this);
      });
      // in at one and out at the other
      GA.register('wd_cabinet_vanish', function (vol) {
        this.noise({ filter: 'lowpass', freq: 2400, freqEnd: 240, dur: 0.5, gain: 0.3 * vol });
        this.tone({ type: 'sine', freq: 240, freqEnd: 1500, dur: 0.34, gain: 0.12 * vol });
        [1568, 2093, 2637, 3136].forEach(function (f, i) {
          this.later(200 + i * 55, function () {
            this.tone({ type: 'sine', freq: f, dur: 0.4, gain: 0.05 * vol });
          });
        }, this);
      });
      // a fairground bar out of the cupboard with the band in it
      GA.register('wd_cabinet_band', function (vol) {
        var tune = [659, 784, 880, 784, 1047, 880, 784, 659, 698, 880, 988, 880, 784, 698, 659, 523];
        tune.forEach(function (f, i) {
          this.later(i * 210, function () {
            this.tone({ type: 'square', freq: f, dur: 0.19, gain: 0.022 * vol });
            this.tone({ type: 'triangle', freq: f * 2, dur: 0.24, gain: 0.02 * vol });
            if (i % 2 === 0)
              this.tone({ type: 'sawtooth', freq: [131, 165, 131, 196][(i / 4) | 0], dur: 0.16, gain: 0.03 * vol });
            else this.noise({ filter: 'highpass', freq: 5000, freqEnd: 4200, dur: 0.06, gain: 0.04 * vol });
          });
        }, this);
      });
      GA.register('wd_cabinet_thump', function (vol) {
        this.tone({ type: 'sine', freq: 120, freqEnd: 42, dur: 0.4, gain: 0.42 * vol });
        this.noise({ filter: 'lowpass', freq: 500, freqEnd: 90, dur: 0.3, gain: 0.25 * vol });
      });
      GA.register('wd_cabinet_chalk', function (vol) {
        for (var i = 0; i < 12; i++)
          (function (i) {
            this.later(i * 290 + (i % 3) * 60, function () {
              this.noise({
                filter: 'bandpass',
                freq: 3400 + (i % 4) * 300,
                freqEnd: 2600,
                dur: 0.14,
                gain: 0.09 * vol
              });
            });
          }).call(this, i);
      });
      GA.register('wd_cabinet_knock', function (vol) {
        for (var i = 0; i < 3; i++)
          this.later(i * 450, function () {
            this.tone({ type: 'triangle', freq: 210, freqEnd: 120, dur: 0.11, gain: 0.4 * vol });
            this.noise({ filter: 'lowpass', freq: 900, freqEnd: 200, dur: 0.08, gain: 0.3 * vol });
          });
      });
      GA.register('wd_cabinet_zap', function (vol) {
        this.tone({ type: 'sawtooth', freq: 420, freqEnd: 1900, dur: 0.3, gain: 0.05 * vol });
        this.tone({ type: 'sine', freq: 900, freqEnd: 2600, dur: 0.45, gain: 0.08 * vol });
        this.later(560, function () {
          this.noise({ filter: 'bandpass', freq: 2600, freqEnd: 700, dur: 0.35, gain: 0.2 * vol });
        });
      });
      GA.register('wd_cabinet_thunk', function (vol) {
        this.tone({ type: 'triangle', freq: 320, freqEnd: 130, dur: 0.12, gain: 0.3 * vol });
        this.tone({ type: 'sine', freq: 620, freqEnd: 560, dur: 0.35, gain: 0.05 * vol });
      });
      GA.register('wd_cabinet_trap', function (vol) {
        this.noise({ filter: 'lowpass', freq: 1400, freqEnd: 160, dur: 0.7, gain: 0.42 * vol });
        this.tone({ type: 'sine', freq: 160, freqEnd: 46, dur: 0.5, gain: 0.35 * vol });
        this.later(260, function () {
          [523, 784, 1047].forEach(function (f) {
            this.tone({ type: 'sawtooth', freq: f, dur: 0.6, gain: 0.022 * vol });
          }, this);
        });
      });
      GA.register('wd_cabinet_boing', function (vol) {
        for (var i = 0; i < 6; i++)
          (function (i) {
            this.later(i * 95, function () {
              this.tone({
                type: 'triangle',
                freq: 190 + (i % 2) * 190,
                freqEnd: 420 - i * 30,
                dur: 0.1,
                gain: (0.24 - i * 0.03) * vol
              });
            });
          }).call(this, i);
      });
    })();
  // ==== arrival and picture ====
  // (plain stand-ins: a card turned over, a cabinet with its doors open)
  var Intro = global.AreaIntro;
  if (Intro) {
    var K = Intro.kit;
    Intro.register('wd_cabinet', {
      name: 'The Vanishing Cabinet',
      tagline: 'Pick a card. Any card.',
      accent: '#e8b83a',
      cues: [],
      shakes: [],
      tagY: 700,
      tagAt: 3.2,
      setup: function () {
        return {};
      },
      draw: function (ctx, t) {
        ctx.fillStyle = '#161c4a';
        ctx.fillRect(0, 0, K.VW, K.VH);
        var k = Math.cos(Math.min(1, K.seg(t, 0.8, 2.2)) * Math.PI);
        ctx.save();
        ctx.translate(800, 440);
        ctx.scale(Math.abs(k), 1);
        ctx.fillStyle = k > 0 ? '#b81c34' : '#fbf6e8';
        ctx.fillRect(-120, -170, 240, 340);
        ctx.restore();
      },
      title: function (ctx, t, d, run) {
        ctx.globalAlpha = run.alpha * K.seg(t, 2.6, 3.2);
        ctx.fillStyle = '#ffe08a';
        ctx.font = 'bold 84px Georgia';
        ctx.textAlign = 'center';
        ctx.fillText(run.info.name || 'The Vanishing Cabinet', 800, 180);
        ctx.textAlign = 'left';
        ctx.globalAlpha = 1;
      }
    });
  }
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    Thumbs.registerWorld('wd_cabinet', {
      sky: { top: '#1a2168', horizon: '#6a5aa0', sun: [0.42, 0.55, 0.62], clouds: 0.55, tint: '#c8b8ff' },
      camera: [[12, 8, 20], [0, 5, 0], 50],
      build: function (parts, k) {
        k.box([0, -0.5, 0], [60, 1, 60], '#26337f');
        k.box([-3.4, 5.5, 0], [0.4, 11, 5], '#b81c34');
        k.box([3.4, 5.5, 0], [0.4, 11, 5], '#b81c34');
        k.box([0, 5.5, -2.5], [7.2, 11, 0.4], '#84122a');
        k.box([0, 11.2, 0], [7.8, 0.6, 5.8], '#e8b83a');
        k.player(5, 6, -0.4, { anim: 'idle', time: 0.4 });
      }
    });
  }
})(window);
