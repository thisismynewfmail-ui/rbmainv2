/* Parade Night -- Last Light's carnival midnight: its painted surfaces, its
   sounds, its moving scenery, its arrival scene and its world-page picture
   (app/game/maps/lastlight/parade.py builds the place and names the rigs). */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2;

  // ============================================================== painters
  var T = global.Textures;
  if (T && T.registerPainter) {
    var paint = T.registerPainter;
    var rnd = function (seed) {
      var s = seed;
      return function () { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; };
    };

    // ---- light on wet stone: soft pools of colour, one to a colour
    [['gold', 255, 190, 84], ['pink', 255, 70, 170], ['violet', 150, 84, 255], ['green', 60, 240, 130],
     ['cyan', 60, 214, 255], ['amber', 255, 130, 40]].forEach(function (g) {
      paint('parade_glow_' + g[0], function (c) {
        var grad = c.createRadialGradient(64, 64, 2, 64, 64, 63);
        var col = g[1] + ',' + g[2] + ',' + g[3];
        grad.addColorStop(0, 'rgba(' + col + ',0.62)');
        grad.addColorStop(0.35, 'rgba(' + col + ',0.34)');
        grad.addColorStop(0.7, 'rgba(' + col + ',0.10)');
        grad.addColorStop(1, 'rgba(' + col + ',0)');
        c.fillStyle = grad;
        c.fillRect(0, 0, 128, 128);
      });
    });

    // ---- puddles: a piece of that sky lying in the street, with the
    //      floats' lights let down into it in streaks
    [[11, ['#ff4ab0', '#ffc24a', '#a07aff']], [29, ['#3af2a0', '#ffc24a', '#ff6a4a']],
     [47, ['#4ad8ff', '#d47aff', '#ffd86a']]].forEach(function (p, k) {
      paint('parade_puddle' + (k + 1), function (c) {
        var r = rnd(p[0] * 977 + 5), k2;
        function shore(grow) {
          c.beginPath();
          for (var i = 0; i <= 40; i++) {
            var a = i / 40 * TAU;
            var rr = 41 + grow + Math.sin(a * 3 + p[0]) * 8 + Math.sin(a * 5 + p[0] * 2) * 5;
            var x = 64 + Math.cos(a) * rr * 1.25, y = 64 + Math.sin(a) * rr * 0.92;
            if (i) c.lineTo(x, y); else c.moveTo(x, y);
          }
          c.closePath();
        }
        // the stone is dark where it is only wet
        c.fillStyle = 'rgba(40,30,92,0.34)'; shore(7); c.fill();
        c.fillStyle = 'rgba(40,30,92,0.34)'; shore(3.5); c.fill();
        c.save();
        shore(0);
        var sky = c.createLinearGradient(0, 14, 0, 114);
        sky.addColorStop(0, '#b05ad0'); sky.addColorStop(0.45, '#6a48c8'); sky.addColorStop(1, '#3c38b0');
        c.fillStyle = sky; c.fill();
        c.clip();
        for (k2 = 0; k2 < 9; k2++) {
          var sx = 14 + r() * 100, w = 4 + r() * 8, top = 6 + r() * 26, len = 46 + r() * 50, col = p[1][k2 % 3];
          c.fillStyle = col;
          for (var y2 = top; y2 < top + len; y2 += 4) {
            c.globalAlpha = 0.62 * (1 - (y2 - top) / len);
            c.fillRect(sx - w / 2 + Math.sin(y2 * 0.35 + k2) * 2.4, y2, w, 2.9);
          }
        }
        c.globalAlpha = 0.55; c.strokeStyle = '#f0dcff'; c.lineWidth = 1.1;
        for (k2 = 0; k2 < 3; k2++) { c.beginPath(); c.ellipse(40 + k2 * 24, 46 + k2 * 15, 9 + k2 * 3, 3.4 + k2, 0, 0, TAU); c.stroke(); }
        c.restore();
        // and the light catches the near edge of it
        c.globalAlpha = 0.5; c.strokeStyle = '#e8ccff'; c.lineWidth = 1.5; shore(-0.6); c.stroke(); c.globalAlpha = 1;
      });
    });

    // ---- what a parade leaves on the ground: confetti, streamers, beads
    [3, 19].forEach(function (seed, k) {
      paint('parade_litter' + (k + 1), function (c) {
        var r = rnd(seed * 7919), cols = ['#ff4ab0', '#ffc83a', '#2fd87a', '#8a5aff', '#4ad8ff', '#ffffff'];
        for (var i = 0; i < 74; i++) {
          c.save(); c.translate(r() * 128, r() * 128); c.rotate(r() * 6);
          c.fillStyle = cols[i % 6]; c.fillRect(-1.6, -0.9, 3.2 + r() * 1.6, 1.8 + r()); c.restore();
        }
        c.lineWidth = 1.8;
        for (i = 0; i < 4; i++) {
          c.strokeStyle = cols[(i + k) % 5];
          c.beginPath();
          var x = 14 + r() * 100, y = 14 + r() * 100;
          for (var q = 0; q < 34; q++) {
            var a = q * 0.62, rr = 1 + q * 0.34;
            c.lineTo(x + Math.cos(a) * rr + q * 0.5, y + Math.sin(a) * rr);
          }
          c.stroke();
        }
        for (i = 0; i < 3; i++) {
          var bx = 24 + r() * 80, by = 24 + r() * 80, br = 9 + r() * 7;
          c.fillStyle = ['#b06aff', '#ffc83a', '#2fd87a'][i];
          for (q = 0; q < 26; q++) {
            var a2 = q / 26 * TAU;
            c.beginPath(); c.arc(bx + Math.cos(a2) * br * 1.3, by + Math.sin(a2 * 1.0) * br * (0.7 + 0.2 * Math.sin(a2 * 2)), 1.5, 0, TAU); c.fill();
          }
        }
      });
    });

    // ---- iron lace: the rail of a gallery, scrolls and leaves, see-through
    function lace(ink, hi) {
      return function (c) {
        c.strokeStyle = ink; c.lineCap = 'round';
        c.lineWidth = 6; c.strokeRect(1, 1, 126, 126);
        c.lineWidth = 4;
        c.beginPath(); c.ellipse(64, 64, 25, 40, 0, 0, TAU); c.stroke();
        c.beginPath(); c.ellipse(64, 64, 11, 22, 0, 0, TAU); c.stroke();
        for (var sx = 0; sx < 2; sx++) {
          for (var sy = 0; sy < 2; sy++) {
            c.save(); c.translate(sx ? 128 : 0, sy ? 128 : 0); c.scale(sx ? -1 : 1, sy ? -1 : 1);
            c.lineWidth = 3.6;
            c.beginPath(); c.moveTo(3, 60); c.bezierCurveTo(28, 58, 38, 38, 24, 26); c.bezierCurveTo(12, 18, 8, 34, 20, 37); c.stroke();
            c.beginPath(); c.moveTo(60, 3); c.bezierCurveTo(56, 22, 46, 26, 42, 16); c.stroke();
            c.beginPath(); c.moveTo(4, 4); c.lineTo(24, 26); c.stroke();
            c.fillStyle = ink;
            [[14, 12], [36, 46], [47, 26], [10, 47]].forEach(function (q) {
              c.beginPath(); c.ellipse(q[0], q[1], 5.4, 3, 0.8, 0, TAU); c.fill();
            });
            c.restore();
          }
        }
        c.lineWidth = 4;
        c.beginPath(); c.moveTo(64, 0); c.lineTo(64, 24); c.moveTo(64, 104); c.lineTo(64, 128); c.stroke();
        c.fillStyle = hi;
        c.beginPath(); c.arc(64, 64, 5, 0, TAU); c.fill();
        [[64, 24], [64, 104], [39, 64], [89, 64]].forEach(function (q) { c.beginPath(); c.arc(q[0], q[1], 4, 0, TAU); c.fill(); });
      };
    }
    paint('parade_lace_dark', lace('#241c3c', '#3a2e5c'));
    paint('parade_lace_white', lace('#f0e8ff', '#ffd878'));
    paint('parade_lace_gold', lace('#ffc23a', '#fff0b0'));

    // ---- the brackets under a gallery: two scrolls springing from the post
    function bracket(ink) {
      return function (c) {
        c.strokeStyle = ink; c.lineCap = 'round';
        c.lineWidth = 7; c.beginPath(); c.moveTo(0, 4); c.lineTo(128, 4); c.stroke();
        for (var s = 0; s < 2; s++) {
          c.save(); c.translate(64, 0); c.scale(s ? -1 : 1, 1);
          c.lineWidth = 6;
          c.beginPath(); c.moveTo(3, 122); c.bezierCurveTo(6, 60, 26, 22, 62, 8); c.stroke();
          c.lineWidth = 4;
          c.beginPath(); c.arc(17, 26, 11, 0, TAU); c.stroke();
          c.beginPath(); c.arc(12, 60, 7, 0, TAU); c.stroke();
          c.beginPath(); c.arc(38, 15, 5, 0, TAU); c.stroke();
          c.fillStyle = ink;
          c.beginPath(); c.arc(17, 26, 4, 0, TAU); c.fill();
          for (var k = 0; k < 6; k++) { c.beginPath(); c.arc(6 + k * 11, 10, 3, 0, TAU); c.fill(); }
          c.restore();
        }
      };
    }
    paint('parade_bracket_dark', bracket('#241c3c'));
    paint('parade_bracket_white', bracket('#f0e8ff'));

    // ---- shutters: louvres that take the colour of what they are painted on
    paint('parade_louvre', function (c) {
      c.fillStyle = 'rgba(0,0,0,0.42)';
      c.fillRect(0, 0, 6, 128); c.fillRect(122, 0, 6, 128); c.fillRect(0, 0, 128, 5); c.fillRect(0, 123, 128, 5);
      c.fillRect(0, 60, 128, 8);
      for (var y = 9; y < 122; y += 7) {
        if (y > 55 && y < 68) continue;
        c.fillStyle = 'rgba(0,0,0,0.38)'; c.fillRect(12, y, 104, 3);
        c.fillStyle = 'rgba(255,255,255,0.24)'; c.fillRect(12, y + 3, 104, 1.6);
      }
    });

    // ---- windows with a party on behind them
    function windowPane(c, x, y, w, h, top, low, who, seed) {
      var g = c.createLinearGradient(0, y, 0, y + h);
      g.addColorStop(0, top); g.addColorStop(1, low);
      c.fillStyle = g; c.fillRect(x, y, w, h);
      c.fillStyle = 'rgba(40,10,50,0.62)';
      if (who === 1) {        // two of them dancing
        c.beginPath(); c.arc(x + w * 0.36, y + h * 0.52, w * 0.09, 0, TAU); c.fill();
        c.fillRect(x + w * 0.27, y + h * 0.58, w * 0.18, h * 0.42);
        c.beginPath(); c.arc(x + w * 0.62, y + h * 0.56, w * 0.085, 0, TAU); c.fill();
        c.beginPath(); c.moveTo(x + w * 0.62, y + h * 0.6); c.lineTo(x + w * 0.8, y + h); c.lineTo(x + w * 0.46, y + h); c.fill();
        c.fillRect(x + w * 0.4, y + h * 0.62, w * 0.24, h * 0.045);
      } else if (who === 2) { // somebody with a glass, and a hat
        c.beginPath(); c.arc(x + w * 0.5, y + h * 0.55, w * 0.1, 0, TAU); c.fill();
        c.fillRect(x + w * 0.38, y + h * 0.62, w * 0.24, h * 0.38);
        c.fillRect(x + w * 0.36, y + h * 0.47, w * 0.28, h * 0.03); c.fillRect(x + w * 0.42, y + h * 0.38, w * 0.16, h * 0.1);
        c.fillRect(x + w * 0.62, y + h * 0.5, w * 0.05, h * 0.2);
      } else if (who === 3) { // a pair of hands on the glass
        for (var s = 0; s < 2; s++) {
          var hx = x + w * (0.3 + s * 0.4), hy = y + h * 0.6;
          c.fillRect(hx - w * 0.06, hy, w * 0.12, h * 0.1);
          for (var f = 0; f < 4; f++) c.fillRect(hx - w * 0.07 + f * w * 0.038, hy - h * 0.07, w * 0.024, h * 0.08);
        }
      }
      // the curtains, and the bars
      c.fillStyle = 'rgba(255,255,255,0.28)';
      c.beginPath(); c.moveTo(x, y); c.quadraticCurveTo(x + w * 0.28, y + h * 0.4, x + w * 0.04, y + h); c.lineTo(x, y + h); c.fill();
      c.beginPath(); c.moveTo(x + w, y); c.quadraticCurveTo(x + w * 0.72, y + h * 0.4, x + w * 0.96, y + h); c.lineTo(x + w, y + h); c.fill();
      c.strokeStyle = '#f4ecdc'; c.lineWidth = Math.max(2, w * 0.045);
      c.strokeRect(x, y, w, h);
      c.beginPath(); c.moveTo(x + w / 2, y); c.lineTo(x + w / 2, y + h);
      c.moveTo(x, y + h * 0.27); c.lineTo(x + w, y + h * 0.27); c.moveTo(x, y + h * 0.62); c.lineTo(x + w, y + h * 0.62);
      c.lineWidth = Math.max(1.4, w * 0.028); c.stroke();
    }
    paint('parade_win_gold', function (c) { windowPane(c, 3, 3, 122, 122, '#fff0b8', '#ffb04a', 1, 1); });
    paint('parade_win_pink', function (c) { windowPane(c, 3, 3, 122, 122, '#ffd0f0', '#ff5ab0', 2, 2); });
    paint('parade_win_cyan', function (c) { windowPane(c, 3, 3, 122, 122, '#d0fbff', '#3ac0f0', 0, 3); });
    paint('parade_win_green', function (c) { windowPane(c, 3, 3, 122, 122, '#e8ffd0', '#4ad07a', 3, 4); });

    // three windows and their shutters on one sheet: the far side of town
    [['a', ['#ffe8a8', '#ffb04a'], null, ['#ffc8ec', '#ff5ab0'], '#1f6a5a'],
     ['b', null, ['#c8f4ff', '#3ac0f0'], ['#ffe8a8', '#ffb04a'], '#6a2a7a'],
     ['c', ['#ffe8a8', '#ffa03a'], ['#ffe8a8', '#ffb04a'], null, '#2a4a9a']].forEach(function (d) {
      paint('parade_row_' + d[0], function (c) {
        for (var k = 0; k < 3; k++) {
          var x = 10 + k * 41;
          if (d[k + 1]) windowPane(c, x + 5, 10, 17, 108, d[k + 1][0], d[k + 1][1], k === 1 ? 2 : 0, k);
          else { c.fillStyle = '#1c1430'; c.fillRect(x + 5, 10, 17, 108); c.strokeStyle = '#8a7a9a'; c.lineWidth = 2; c.strokeRect(x + 5, 10, 17, 108); }
          c.fillStyle = d[4];
          c.fillRect(x - 5, 8, 9, 112); c.fillRect(x + 23, 8, 9, 112);
          c.fillStyle = 'rgba(0,0,0,0.35)';
          for (var y = 12; y < 118; y += 6) { c.fillRect(x - 4, y, 7, 2); c.fillRect(x + 24, y, 7, 2); }
        }
      });
    });

    // ---- brick: the banquettes' herringbone, and the arcades' courses
    paint('parade_herring', function (c) {
      c.fillStyle = 'rgba(30,10,30,0.42)'; c.fillRect(0, 0, 128, 128);
      var r = rnd(4243);
      for (var row = -1; row < 9; row++) {
        for (var col = -1; col < 9; col++) {
          var x = col * 16, y = row * 16;
          c.fillStyle = 'rgba(' + (r() < 0.5 ? '255,190,170' : '120,40,60') + ',' + (0.10 + r() * 0.16).toFixed(2) + ')';
          if ((row + col) % 2) { c.clearRect(x + 1, y + 1, 30, 14); c.fillRect(x + 1, y + 1, 30, 14); }
          else { c.clearRect(x + 1, y + 1, 14, 14); c.fillRect(x + 1, y + 1, 14, 14); }
        }
      }
    });
    paint('parade_brick', function (c) {
      var r = rnd(911);
      for (var row = 0; row < 8; row++) {
        for (var col = -1; col < 4; col++) {
          var x = col * 36 + (row % 2) * 18, y = row * 16, v = r();
          c.fillStyle = v < 0.4 ? 'rgba(255,200,170,0.20)' : (v < 0.75 ? 'rgba(60,10,30,0.16)' : 'rgba(255,240,220,0.08)');
          c.fillRect(x + 1.5, y + 1.5, 33, 13);
        }
        c.fillStyle = 'rgba(30,10,24,0.55)'; c.fillRect(0, row * 16, 128, 2.4);
        for (col = -1; col < 5; col++) c.fillRect(col * 36 + (row % 2) * 18 - 1.2, row * 16, 2.4, 16);
      }
    });
    // granite kerb and paving: speckle and joints
    paint('parade_flag', function (c) {
      var r = rnd(77);
      for (var i = 0; i < 260; i++) {
        c.fillStyle = r() < 0.5 ? 'rgba(255,255,255,0.10)' : 'rgba(0,0,30,0.14)';
        c.fillRect(r() * 128, r() * 128, 2, 2);
      }
      c.strokeStyle = 'rgba(20,10,50,0.5)'; c.lineWidth = 3;
      c.strokeRect(0, 0, 128, 128);
      c.beginPath(); c.moveTo(0, 64); c.lineTo(128, 64); c.moveTo(44, 0); c.lineTo(44, 64); c.moveTo(88, 64); c.lineTo(88, 128); c.stroke();
    });
    // ---- the den's: a sunburst for its doors, spilt paint, the tool wall
    paint('parade_sun', function (c) {
      c.fillStyle = '#5a1fa8'; c.fillRect(0, 0, 128, 128);
      for (var k = 0; k < 20; k++) {
        c.fillStyle = k % 2 ? '#ffc02e' : '#1fb455';
        c.beginPath(); c.moveTo(64, 74);
        c.arc(64, 74, 110, k / 20 * TAU, (k + 1) / 20 * TAU); c.closePath(); c.fill();
      }
      c.fillStyle = '#ffd86a'; c.beginPath(); c.arc(64, 74, 34, 0, TAU); c.fill();
      c.strokeStyle = '#e0701a'; c.lineWidth = 4; c.stroke();
      c.fillStyle = '#3a1460';
      [[50, 68], [78, 68]].forEach(function (e) { c.beginPath(); c.ellipse(e[0], e[1], 5, 7, 0, 0, TAU); c.fill(); });
      c.strokeStyle = '#3a1460'; c.lineWidth = 4; c.lineCap = 'round';
      c.beginPath(); c.arc(64, 78, 17, 0.25, Math.PI - 0.25); c.stroke();
      c.fillStyle = '#ff5a8a'; [[42, 84], [86, 84]].forEach(function (e) { c.beginPath(); c.arc(e[0], e[1], 6, 0, TAU); c.fill(); });
      c.strokeStyle = '#ffc02e'; c.lineWidth = 8; c.strokeRect(2, 2, 124, 124);
    });
    [[5, '#ff3f9e', '#ffc02e'], [23, '#22c8ea', '#1fb455']].forEach(function (q, k) {
      paint('parade_splat' + (k + 1), function (c) {
        var r = rnd(q[0] * 3571);
        for (var i = 0; i < 26; i++) {
          c.fillStyle = i % 3 ? q[1] : q[2];
          var a = r() * TAU, d = Math.pow(r(), 1.5) * 52, rr = Math.max(1.6, (1 - d / 60) * (6 + r() * 14));
          c.globalAlpha = 0.85;
          c.beginPath(); c.arc(64 + Math.cos(a) * d, 64 + Math.sin(a) * d, rr, 0, TAU); c.fill();
        }
      });
    });
    paint('parade_tools', function (c) {
      c.fillStyle = '#c89a62'; c.fillRect(0, 0, 128, 128);
      c.fillStyle = 'rgba(60,30,10,0.35)';
      for (var x = 6; x < 128; x += 8) for (var y = 6; y < 128; y += 10) c.fillRect(x, y, 1.6, 2.4);
      c.fillStyle = '#5a4030';
      c.fillRect(12, 40, 5, 60); c.fillStyle = '#8a93a8'; c.fillRect(6, 26, 22, 14);        // hammer
      c.fillStyle = '#d8dce8'; c.beginPath(); c.moveTo(40, 24); c.lineTo(58, 24); c.lineTo(50, 104); c.closePath(); c.fill(); // saw
      c.fillStyle = '#e02a3a'; c.fillRect(40, 14, 18, 12);
      c.strokeStyle = '#8a93a8'; c.lineWidth = 5; c.beginPath(); c.arc(78, 38, 10, 0.6, 5.7); c.stroke(); c.fillStyle = '#8a93a8'; c.fillRect(75, 46, 6, 54);
      c.fillStyle = '#ffc02e'; c.fillRect(96, 20, 7, 30); c.fillStyle = '#8a93a8'; c.fillRect(98, 50, 3, 44);
      c.fillStyle = '#2a62e0'; c.fillRect(112, 24, 8, 34); c.fillStyle = '#d8dce8'; c.fillRect(110, 58, 12, 30);
    });
    paint('parade_notices', function (c) {
      c.fillStyle = '#b8854a'; c.fillRect(0, 0, 128, 128);
      var r = rnd(613), words = ['ROLL', 'AT 8', 'NO', 'BABY?', 'GLUE', 'BEADS', 'KING:', 'WHO', 'LOST'];
      for (var k = 0; k < 9; k++) {
        c.save(); c.translate(22 + (k % 3) * 42, 22 + Math.floor(k / 3) * 42); c.rotate((r() - 0.5) * 0.3);
        c.fillStyle = ['#fff8e0', '#ffc8e8', '#c8f4ff', '#e8ffc8', '#ffe08a'][k % 5]; c.fillRect(-17, -16, 34, 33);
        c.fillStyle = '#2a1658'; c.font = 'bold 10px Verdana'; c.textAlign = 'center'; c.fillText(words[k], 0, -3);
        c.fillStyle = 'rgba(42,22,88,0.4)'; c.fillRect(-11, 3, 22, 2); c.fillRect(-11, 8, 16, 2);
        c.fillStyle = '#e02a3a'; c.beginPath(); c.arc(0, -14, 2.6, 0, TAU); c.fill();
        c.restore();
      }
    });

    // ---- what the floats are papered with.  All of these lie over the
    // colour of the panel they are printed on, so one pattern serves them all
    paint('parade_scallop', function (c) {     // feathers and scales, in rows
      for (var row = 0; row < 5; row++) {
        for (var k = -1; k < 5; k++) {
          var x = k * 32 + (row % 2) * 16 + 16, y = row * 26 - 4;
          c.fillStyle = 'rgba(70,20,110,' + (0.10 + row * 0.02) + ')';
          c.beginPath(); c.arc(x, y + 4, 17, 0, Math.PI); c.fill();
          c.fillStyle = 'rgba(255,255,255,0.20)';
          c.beginPath(); c.arc(x, y, 15, 0, Math.PI); c.fill();
          c.strokeStyle = 'rgba(90,30,130,0.42)'; c.lineWidth = 2.2;
          c.beginPath(); c.arc(x, y, 16.5, 0, Math.PI); c.stroke();
          c.lineWidth = 1.2; c.strokeStyle = 'rgba(90,30,130,0.22)';
          c.beginPath(); c.moveTo(x, y); c.lineTo(x, y + 14); c.stroke();
        }
      }
    });
    paint('parade_wave', function (c) {
      for (var r = 0; r < 4; r++) {
        var y0 = 14 + r * 32;
        c.fillStyle = r % 2 ? 'rgba(255,255,255,0.20)' : 'rgba(10,20,90,0.22)';
        c.beginPath(); c.moveTo(0, y0 + 26);
        for (var x = 0; x <= 128; x += 4) c.lineTo(x, y0 + Math.sin(x / 128 * TAU * 2 + r * 1.6) * 8);
        c.lineTo(128, y0 + 26); c.closePath(); c.fill();
        c.strokeStyle = 'rgba(240,252,255,0.75)'; c.lineWidth = 3.4;
        c.beginPath();
        for (x = 0; x <= 128; x += 4) c.lineTo(x, y0 + Math.sin(x / 128 * TAU * 2 + r * 1.6) * 8);
        c.stroke();
      }
    });
    paint('parade_diamond', function (c) {     // a fool's motley
      for (var i = -1; i < 5; i++) {
        for (var j = -1; j < 3; j++) {
          var x = i * 32, y = j * 64;
          c.fillStyle = (i + j) % 2 ? 'rgba(255,255,255,0.30)' : 'rgba(20,0,50,0.34)';
          c.beginPath(); c.moveTo(x + 16, y); c.lineTo(x + 32, y + 32); c.lineTo(x + 16, y + 64); c.lineTo(x, y + 32); c.closePath(); c.fill();
        }
      }
      c.fillStyle = 'rgba(255,214,90,0.95)';
      for (i = 0; i < 5; i++) for (j = 0; j < 5; j++) { c.beginPath(); c.arc(i * 32, j * 32 + (i % 2 ? 0 : 0), 3, 0, TAU); c.fill(); }
    });
    paint('parade_fringe', function (c) {      // foil fringe, hanging
      var r = rnd(331);
      c.fillStyle = 'rgba(255,255,255,0.35)'; c.fillRect(0, 0, 128, 10);
      c.fillStyle = 'rgba(0,0,0,0.30)'; c.fillRect(0, 10, 128, 4);
      for (var x = 0; x < 128; x += 5) {
        var a = r();
        c.fillStyle = a < 0.45 ? 'rgba(255,255,255,' + (0.12 + r() * 0.34).toFixed(2) + ')' : 'rgba(20,0,40,' + (0.10 + r() * 0.28).toFixed(2) + ')';
        c.fillRect(x, 14, 4.4, 106 + r() * 8);
        c.fillStyle = 'rgba(255,255,255,0.45)'; c.fillRect(x + 1, 26 + r() * 70, 2.4, 8);
      }
    });
    paint('parade_foil', function (c) {        // crumpled foil: squares of light
      var r = rnd(97);
      for (var i = 0; i < 8; i++) for (var j = 0; j < 8; j++) {
        var v = r();
        c.fillStyle = v < 0.4 ? 'rgba(255,255,255,' + (0.08 + r() * 0.3).toFixed(2) + ')' : 'rgba(20,0,60,' + (r() * 0.26).toFixed(2) + ')';
        c.beginPath(); c.moveTo(i * 16, j * 16); c.lineTo(i * 16 + 16, j * 16); c.lineTo(i * 16, j * 16 + 16); c.fill();
        c.fillStyle = 'rgba(255,255,255,' + (r() * 0.16).toFixed(2) + ')';
        c.beginPath(); c.moveTo(i * 16 + 16, j * 16); c.lineTo(i * 16 + 16, j * 16 + 16); c.lineTo(i * 16, j * 16 + 16); c.fill();
      }
    });
    paint('parade_curtain', function (c) {     // velvet in folds, gold at the hem
      for (var x = 0; x < 128; x++) {
        var f = Math.sin(x / 128 * TAU * 5);
        c.fillStyle = f > 0 ? 'rgba(255,255,255,' + (f * 0.22).toFixed(3) + ')' : 'rgba(20,0,20,' + (-f * 0.45).toFixed(3) + ')';
        c.fillRect(x, 0, 1.2, 128);
      }
      c.fillStyle = '#ffc02e'; c.fillRect(0, 114, 128, 5);
      for (x = 0; x < 128; x += 6) c.fillRect(x, 119, 3.4, 9);
    });
    paint('parade_check', function (c) {
      c.fillStyle = 'rgba(20,0,50,0.45)';
      for (var i = 0; i < 4; i++) for (var j = 0; j < 4; j++) if ((i + j) % 2) c.fillRect(i * 32, j * 32, 32, 32);
      c.fillStyle = 'rgba(255,255,255,0.18)';
      for (i = 0; i < 4; i++) for (j = 0; j < 4; j++) if (!((i + j) % 2)) c.fillRect(i * 32, j * 32, 32, 32);
    });
    paint('parade_eye', function (c) {         // the eye on a peacock's feather
      c.fillStyle = '#12805a'; c.fillRect(0, 0, 128, 128);
      c.strokeStyle = 'rgba(180,255,120,0.55)'; c.lineWidth = 2;
      for (var k = -9; k <= 9; k++) { c.beginPath(); c.moveTo(64, 128); c.quadraticCurveTo(64 + k * 5, 80, 64 + k * 9, 0); c.stroke(); }
      [['#d8a02a', 54, 56], ['#1fd0b0', 44, 46], ['#2a62ff', 32, 34], ['#141048', 20, 20]].forEach(function (e, i) {
        c.fillStyle = e[0]; c.beginPath(); c.ellipse(64, 58 + i * 3, e[1], e[2], 0, 0, TAU); c.fill();
      });
      c.fillStyle = '#141048'; c.beginPath(); c.moveTo(64, 52); c.lineTo(76, 96); c.lineTo(52, 96); c.fill();
    });
    paint('parade_pleat', function (c) {       // the grooves under a whale's chin
      for (var y = 4; y < 128; y += 21) {
        c.fillStyle = 'rgba(40,60,150,0.34)'; c.fillRect(0, y, 128, 6);
        c.fillStyle = 'rgba(255,255,255,0.45)'; c.fillRect(0, y + 6, 128, 4);
      }
    });
    paint('parade_crumb', function (c) {       // baked, and brushed with butter
      var r = rnd(515);
      for (var i = 0; i < 170; i++) {
        c.fillStyle = r() < 0.5 ? 'rgba(255,220,150,0.30)' : 'rgba(90,40,10,0.30)';
        c.beginPath(); c.ellipse(r() * 128, r() * 128, 2 + r() * 5, 1.4 + r() * 3, r() * 3, 0, TAU); c.fill();
      }
      c.fillStyle = 'rgba(255,235,190,0.22)'; c.fillRect(0, 0, 128, 16);
      c.fillStyle = 'rgba(70,25,5,0.28)'; c.fillRect(0, 108, 128, 20);
    });
    paint('parade_swirl', function (c) {       // cut: a swirl of cinnamon
      c.fillStyle = '#f6d8a0'; c.fillRect(0, 0, 128, 128);
      var r = rnd(66);
      for (var i = 0; i < 120; i++) { c.fillStyle = 'rgba(200,150,80,0.35)'; c.beginPath(); c.arc(r() * 128, r() * 128, 1 + r() * 2.6, 0, TAU); c.fill(); }
      c.strokeStyle = '#a8561e'; c.lineWidth = 8; c.lineCap = 'round';
      c.beginPath();
      for (var a = 0; a < TAU * 3.3; a += 0.12) { var q = 4 + a * 2.7; c.lineTo(64 + Math.cos(a) * q * 1.12, 64 + Math.sin(a) * q); }
      c.stroke();
      c.strokeStyle = 'rgba(255,240,210,0.6)'; c.lineWidth = 2; c.stroke();
    });
    paint('parade_marble', function (c) {      // a dance floor: four squares of it
      for (var i = 0; i < 2; i++) for (var j = 0; j < 2; j++) {
        c.fillStyle = (i + j) % 2 ? '#2c2350' : '#f0e8ff'; c.fillRect(i * 64, j * 64, 64, 64);
        c.strokeStyle = (i + j) % 2 ? 'rgba(160,140,220,0.5)' : 'rgba(120,100,170,0.5)'; c.lineWidth = 1.6;
        c.beginPath(); c.moveTo(i * 64 + 6, j * 64 + 60); c.bezierCurveTo(i * 64 + 20, j * 64 + 30, i * 64 + 40, j * 64 + 44, i * 64 + 58, j * 64 + 6); c.stroke();
      }
    });
    paint('parade_glass', function (c) {       // a looking-glass
      var g = c.createLinearGradient(0, 0, 128, 128);
      g.addColorStop(0, '#e8fbff'); g.addColorStop(0.5, '#a8d8f0'); g.addColorStop(1, '#d8f0ff');
      c.fillStyle = g; c.fillRect(0, 0, 128, 128);
      c.fillStyle = 'rgba(255,255,255,0.7)';
      c.beginPath(); c.moveTo(20, 0); c.lineTo(44, 0); c.lineTo(8, 128); c.lineTo(-16, 128); c.fill();
      c.beginPath(); c.moveTo(60, 0); c.lineTo(68, 0); c.lineTo(32, 128); c.lineTo(24, 128); c.fill();
      c.strokeStyle = '#ffc02e'; c.lineWidth = 9; c.strokeRect(0, 0, 128, 128);
    });
    paint('parade_scroll', function (c) {      // a circus wagon's gilding
      c.strokeStyle = '#ffd04a'; c.lineCap = 'round'; c.lineWidth = 7;
      c.strokeRect(5, 5, 118, 118);
      c.lineWidth = 6;
      for (var s = 0; s < 2; s++) {
        c.save(); c.translate(64, 64); c.scale(s ? -1 : 1, 1);
        c.beginPath(); c.moveTo(2, 34); c.bezierCurveTo(40, 40, 52, 4, 34, -10); c.bezierCurveTo(18, -20, 10, 2, 26, 6); c.stroke();
        c.beginPath(); c.moveTo(2, -34); c.bezierCurveTo(24, -34, 34, -30, 44, -38); c.stroke();
        c.restore();
      }
      c.fillStyle = '#fff0b0';
      c.beginPath(); for (var k = 0; k < 10; k++) { var a = -Math.PI / 2 + k * Math.PI / 5, q = k % 2 ? 7 : 16; c.lineTo(64 + Math.cos(a) * q, 60 + Math.sin(a) * q); } c.fill();
    });
    paint('parade_skull', function (c) {       // the band's crest: a grin in a top hat
      c.fillStyle = '#ffd86a'; c.fillRect(0, 0, 128, 128);
      c.fillStyle = '#1c1030';
      c.fillRect(36, 6, 56, 34); c.fillRect(22, 36, 84, 9); c.fillStyle = '#e0123a'; c.fillRect(36, 28, 56, 8);
      c.fillStyle = '#fffaf0';
      c.beginPath(); c.ellipse(64, 72, 34, 30, 0, 0, TAU); c.fill(); c.fillRect(44, 88, 40, 28);
      c.fillStyle = '#1c1030';
      [[50, 70], [78, 70]].forEach(function (e) { c.beginPath(); c.ellipse(e[0], e[1], 9, 10, 0, 0, TAU); c.fill(); });
      c.beginPath(); c.moveTo(64, 80); c.lineTo(70, 90); c.lineTo(58, 90); c.fill();
      for (var k = 0; k < 6; k++) c.fillRect(46 + k * 7, 98, 2.4, 16);
      c.fillRect(44, 104, 40, 2.4);
      c.fillStyle = '#ff4ab0'; [[50, 66], [78, 66]].forEach(function (e) { c.beginPath(); c.arc(e[0], e[1] + 4, 3, 0, TAU); c.fill(); });
    });
    paint('parade_dentil', function (c) {      // the teeth of a cornice, in its own colour
      for (var k = 0; k < 14; k++) {
        c.fillStyle = 'rgba(30,14,50,0.55)'; c.fillRect(k * 9.15 + 5.6, 26, 3.5, 102);
        c.fillStyle = 'rgba(255,255,255,0.22)'; c.fillRect(k * 9.15, 26, 5.6, 14);
      }
      c.fillStyle = 'rgba(30,14,50,0.42)'; c.fillRect(0, 0, 128, 20);
    });
    paint('parade_keys', function (c) {        // the keys nobody has handed in
      c.fillStyle = '#7a4e30'; c.fillRect(0, 0, 128, 128);
      for (var i = 0; i < 8; i++) for (var j = 0; j < 5; j++) {
        var x = 4 + i * 15.4, y = 5 + j * 24.6;
        c.fillStyle = '#3a2214'; c.fillRect(x, y, 12.4, 20);
        if ((i * 7 + j * 3) % 5) {
          c.fillStyle = '#ffd86a'; c.fillRect(x + 5, y + 4, 2.4, 10); c.beginPath(); c.arc(x + 6.2, y + 5, 2.8, 0, TAU); c.fill(); c.fillRect(x + 6, y + 11, 4, 2);
        } else { c.fillStyle = '#fff4e0'; c.fillRect(x + 2, y + 6, 8.6, 11); }
      }
    });
    // ---- the kings and queens of other years, in oils
    [['#5a1f7a', '#ffd86a', '#2a8a5a', 0], ['#1f4a8a', '#ff8ac0', '#c42b3a', 1], ['#7a2a2a', '#8ae0ff', '#e8a020', 2]].forEach(function (q, k) {
      paint('parade_portrait' + (k + 1), function (c) {
        var g = c.createRadialGradient(64, 50, 8, 64, 64, 90);
        g.addColorStop(0, '#e8c890'); g.addColorStop(1, '#4a2a3a');
        c.fillStyle = g; c.fillRect(0, 0, 128, 128);
        c.fillStyle = q[0]; c.beginPath(); c.moveTo(18, 128); c.quadraticCurveTo(24, 78, 64, 76); c.quadraticCurveTo(104, 78, 110, 128); c.fill();
        c.fillStyle = '#fff4e0'; c.fillRect(48, 76, 32, 10);
        for (var i = 0; i < 6; i++) { c.fillStyle = q[1]; c.beginPath(); c.arc(38 + i * 10.4, 94 + Math.sin(i / 5 * Math.PI) * 14, 4, 0, TAU); c.fill(); }
        c.fillStyle = '#e8d9b8'; c.beginPath(); c.ellipse(64, 54, 17, 21, 0, 0, TAU); c.fill();
        // (nobody's face: a mask on a stick, held up)
        c.fillStyle = q[2]; c.beginPath(); c.ellipse(54, 50, 11, 8, 0.1, 0, TAU); c.ellipse(74, 50, 11, 8, -0.1, 0, TAU); c.fill();
        c.fillStyle = '#1c1030'; c.beginPath(); c.ellipse(55, 50, 4.4, 3, 0, 0, TAU); c.ellipse(73, 50, 4.4, 3, 0, 0, TAU); c.fill();
        c.fillStyle = '#ffc02e'; c.beginPath(); c.moveTo(42, 36); c.lineTo(40, 14); c.lineTo(52, 26); c.lineTo(64, 9); c.lineTo(76, 26); c.lineTo(88, 14); c.lineTo(86, 36); c.closePath(); c.fill();
        c.fillStyle = ['#ff3f9e', '#22c8ea', '#1fb455'][k]; [40, 64, 88].forEach(function (x, j) { c.beginPath(); c.arc(x, j === 1 ? 9 : 14, 3.6, 0, TAU); c.fill(); });
      });
    });
    // the ground floor of a house in the far rows: its door, its shutters
    [['a', '#1f6a5a', '#c42b3a'], ['b', '#7a2a6a', '#1c4a9a'], ['c', '#4a2a8c', '#e8a020']].forEach(function (d) {
      paint('parade_ground_' + d[0], function (c) {
        [[6, 30, 30, 84, d[1]], [48, 12, 32, 116, d[2]], [92, 30, 30, 84, d[1]]].forEach(function (q, k) {
          c.fillStyle = '#f0e4cc'; c.fillRect(q[0] - 3, q[1] - 4, q[2] + 6, q[3] + 6);
          c.fillStyle = q[4]; c.fillRect(q[0], q[1], q[2], q[3]);
          c.fillStyle = 'rgba(0,0,0,0.38)'; c.fillRect(q[0] + q[2] / 2 - 1, q[1], 2, q[3]);
          for (var y = q[1] + 5; y < q[1] + q[3] - 4; y += 7) c.fillRect(q[0] + 2, y, q[2] - 4, 2.6);
          if (k === 1) { c.fillStyle = '#ffe08a'; c.fillRect(q[0], q[1], q[2], 14); c.fillStyle = '#ffc02e'; c.beginPath(); c.arc(q[0] + 20, 76, 2.4, 0, TAU); c.fill(); }
        });
      });
    });
    // letters cut out of a dark board: the colour behind shows through, so a
    // neon sign needs one cell a letter whatever colour it is burning
    'ABCDEFGHIKLMNOPRSTUVWXYZ'.split('').forEach(function (ch) {
      paint('parade_cut_' + ch, function (c) {
        c.fillStyle = '#1a1030'; c.fillRect(0, 0, 128, 128);
        c.globalCompositeOperation = 'destination-out';
        c.fillStyle = '#000'; c.strokeStyle = '#000'; c.lineWidth = 5; c.lineJoin = 'round';
        c.font = '900 118px Georgia, serif'; c.textAlign = 'center'; c.textBaseline = 'middle';
        var w = c.measureText(ch).width, k = Math.min(1, 108 / Math.max(1, w));
        c.save(); c.translate(64, 70); c.scale(k, 1); c.fillText(ch, 0, 0); c.strokeText(ch, 0, 0); c.restore();
        c.globalCompositeOperation = 'source-over';
      });
    });
    paint('parade_damask', function (c) {      // wallpaper: crowns and fleurs, over any colour
      c.fillStyle = 'rgba(255,255,255,0.10)'; for (var x = 0; x < 128; x += 32) c.fillRect(x, 0, 16, 128);
      function bloom(px, py, s, ink) {
        c.save(); c.translate(px, py); c.scale(s, s); c.fillStyle = ink;
        c.beginPath(); c.moveTo(0, -15); c.bezierCurveTo(8, -6, 6, 4, 0, 9); c.bezierCurveTo(-6, 4, -8, -6, 0, -15); c.fill();
        for (var k = -1; k <= 1; k += 2) { c.beginPath(); c.moveTo(k * 2, 6); c.bezierCurveTo(k * 8, 4, k * 15, -3, k * 13, -9); c.bezierCurveTo(k * 18, 0, k * 14, 9, k * 3, 9); c.fill(); }
        c.fillRect(-7, 9, 14, 3); c.beginPath(); c.moveTo(-4, 12); c.lineTo(4, 12); c.lineTo(0, 19); c.fill();
        c.restore();
      }
      bloom(32, 34, 1.15, 'rgba(255,240,200,0.34)'); bloom(96, 34, 1.15, 'rgba(255,240,200,0.34)');
      bloom(0, 96, 1.15, 'rgba(255,240,200,0.34)'); bloom(64, 96, 1.15, 'rgba(255,240,200,0.34)'); bloom(128, 96, 1.15, 'rgba(255,240,200,0.34)');
      c.fillStyle = 'rgba(30,10,50,0.34)'; c.fillRect(0, 0, 128, 4); c.fillRect(0, 112, 128, 3);
    });
    paint('parade_kitchen', function (c) {     // through a serving hatch
      var g = c.createLinearGradient(0, 0, 0, 128); g.addColorStop(0, '#fff6c8'); g.addColorStop(1, '#ffc46a');
      c.fillStyle = g; c.fillRect(0, 0, 128, 128);
      c.fillStyle = 'rgba(90,40,40,0.55)'; c.fillRect(0, 34, 128, 4); c.fillRect(0, 92, 128, 36);
      for (var k = 0; k < 7; k++) { c.fillRect(8 + k * 17, 38, 2, 8); c.beginPath(); c.arc(9 + k * 17, 52, 6, 0, TAU); c.fill(); }
      c.beginPath(); c.arc(40, 66, 9, 0, TAU); c.fill(); c.fillRect(28, 74, 24, 22); c.fillRect(30, 50, 20, 8);
      c.beginPath(); c.arc(86, 68, 8, 0, TAU); c.fill(); c.fillRect(75, 76, 22, 20);
      c.fillStyle = '#c8d0dc'; c.fillRect(100, 78, 20, 14); c.fillStyle = 'rgba(255,255,255,0.7)'; c.beginPath(); c.arc(110, 68, 8, 0, TAU); c.fill();
    });
    paint('parade_buswin', function (c) {      // a coach's windows, some of the band still in
      c.fillStyle = '#1c1430'; c.fillRect(0, 0, 128, 128);
      for (var k = 0; k < 7; k++) {
        var x = 3 + k * 17.8;
        c.fillStyle = ['#ffe8a8', '#bfe8ff', '#ffd0f0', '#ffe8a8', '#bfe8ff', '#ffe8a8', '#ffd0f0'][k]; c.fillRect(x, 10, 14.6, 108);
        if (k % 3 === 1) { c.fillStyle = 'rgba(40,20,60,0.7)'; c.beginPath(); c.ellipse(x + 7, 70, 4, 14, 0, 0, TAU); c.fill(); c.fillRect(x + 2, 82, 10, 36); c.fillRect(x + 3, 44, 8, 14); }
      }
    });
    paint('parade_tomb', function (c) {        // a marble door, names worn off it
      var r = rnd(808);
      c.fillStyle = '#f2ecff'; c.fillRect(0, 0, 128, 128);
      c.strokeStyle = '#b8a8d8'; c.lineWidth = 6; c.strokeRect(6, 6, 116, 116); c.lineWidth = 2; c.strokeRect(15, 15, 98, 98);
      c.fillStyle = '#8a7ab8'; c.fillRect(60, 24, 8, 30); c.fillRect(50, 32, 28, 7);
      for (var k = 0; k < 4; k++) { c.fillStyle = 'rgba(110,90,160,' + (0.75 - k * 0.12) + ')'; var w = 40 + r() * 36; c.fillRect(64 - w / 2, 66 + k * 11, w, 5); }
      c.strokeStyle = 'rgba(120,90,160,0.4)'; c.beginPath(); c.moveTo(20, 100); c.lineTo(48, 80); c.lineTo(52, 60); c.stroke();
    });
    paint('parade_vaults', function (c) {      // a wall of them, four high
      c.fillStyle = '#d8ccf0'; c.fillRect(0, 0, 128, 128);
      for (var i = 0; i < 3; i++) for (var j = 0; j < 3; j++) {
        var x = 5 + i * 42, y = 4 + j * 42;
        c.fillStyle = '#8a78b8'; c.beginPath(); c.moveTo(x, y + 38); c.lineTo(x, y + 14); c.quadraticCurveTo(x + 17, y - 4, x + 34, y + 14); c.lineTo(x + 34, y + 38); c.fill();
        c.fillStyle = (i * 2 + j) % 4 === 1 ? '#1c1030' : '#fbf6ff'; c.fillRect(x + 4, y + 14, 26, 24);
        c.fillStyle = 'rgba(110,90,160,0.7)'; c.fillRect(x + 9, y + 20, 16, 2.4); c.fillRect(x + 11, y + 26, 12, 2.4);
        c.fillStyle = ['#ff5ab0', '#ffc83a', '#8a5aff'][(i + j) % 3]; c.beginPath(); c.arc(x + 7, y + 36, 3.4, 0, TAU); c.fill();
      }
    });
    paint('parade_shell', function (c) {       // crushed shell, raked
      var r = rnd(2025);
      c.fillStyle = 'rgba(226,214,248,0.62)'; c.fillRect(0, 0, 128, 128);
      for (var i = 0; i < 210; i++) {
        c.fillStyle = ['rgba(255,255,255,0.7)', 'rgba(170,150,210,0.55)', 'rgba(255,220,240,0.6)'][i % 3];
        c.beginPath(); c.ellipse(r() * 128, r() * 128, 1.4 + r() * 2.4, 1 + r() * 1.4, r() * 3, 0, TAU); c.fill();
      }
      c.fillStyle = 'rgba(90,70,140,0.35)'; c.fillRect(0, 0, 128, 3); c.fillRect(0, 125, 128, 3);
    });
    // ---- the chapel's glass: a heron, a trumpet, a crown
    [['#2a5ae0', '#4ad8c0'], ['#8a3ae0', '#ff7ab0'], ['#1f9a6a', '#ffd84a']].forEach(function (q, k) {
      paint('parade_stained' + (k + 1), function (c) {
        c.fillStyle = '#2a1c40'; c.fillRect(0, 0, 128, 128);
        var r = rnd(70 + k * 31), cols = [q[0], q[1], '#ffb84a', '#ff5a7a', '#8af0ff', '#c8a0ff'];
        for (var i = 0; i < 6; i++) for (var j = 0; j < 8; j++) {
          c.fillStyle = cols[Math.floor(r() * 6)]; c.globalAlpha = 0.75 + r() * 0.25;
          c.beginPath(); c.moveTo(i * 21.3 + 2, j * 16 + 2); c.lineTo(i * 21.3 + 19.6, j * 16 + 2 + r() * 3); c.lineTo(i * 21.3 + 19.6 - r() * 4, j * 16 + 14); c.lineTo(i * 21.3 + 2, j * 16 + 14); c.fill();
        }
        c.globalAlpha = 1;
        c.fillStyle = '#fff4d0'; c.strokeStyle = '#2a1c40'; c.lineWidth = 3.4;
        c.beginPath();
        if (k === 0) { c.moveTo(38, 112); c.lineTo(52, 70); c.quadraticCurveTo(40, 46, 60, 30); c.lineTo(96, 26); c.lineTo(66, 38); c.quadraticCurveTo(62, 52, 78, 64); c.quadraticCurveTo(92, 78, 74, 88); c.lineTo(62, 88); c.lineTo(60, 112); }
        else if (k === 1) { c.moveTo(20, 58); c.lineTo(80, 58); c.lineTo(108, 34); c.lineTo(108, 94); c.lineTo(80, 70); c.lineTo(20, 70); }
        else { c.moveTo(24, 96); c.lineTo(18, 44); c.lineTo(42, 66); c.lineTo(64, 28); c.lineTo(86, 66); c.lineTo(110, 44); c.lineTo(104, 96); }
        c.closePath(); c.fill(); c.stroke();
        c.lineWidth = 5; c.strokeRect(2, 2, 124, 124); c.beginPath(); c.moveTo(64, 0); c.lineTo(64, 24); c.stroke();
      });
    });
    paint('parade_rose', function (c) {        // the round window over its door
      c.fillStyle = '#5a48a8'; c.fillRect(0, 0, 128, 128);
      for (var ring = 0; ring < 2; ring++) for (var k = 0; k < 12; k++) {
        var a = k / 12 * TAU + ring * 0.26, r0 = ring ? 12 : 34, r1 = ring ? 32 : 58;
        c.fillStyle = [['#ff5a7a', '#ffd84a', '#4ad8ff'], ['#c86aff', '#6affa0', '#ff9a4a']][ring][k % 3];
        c.beginPath(); c.arc(64, 64, r1, a + 0.03, a + 0.49); c.arc(64, 64, r0, a + 0.49, a + 0.03, true); c.closePath(); c.fill();
      }
      c.fillStyle = '#fff4d0'; c.beginPath(); c.arc(64, 64, 10, 0, TAU); c.fill();
    });
    paint('parade_drape', function (c) {       // a dust sheet, hanging in folds
      for (var x = 0; x < 128; x++) {
        var f = Math.sin(x * 0.19) + 0.6 * Math.sin(x * 0.43 + 1);
        c.fillStyle = f > 0 ? 'rgba(255,255,255,' + (f * 0.18).toFixed(3) + ')' : 'rgba(60,40,120,' + (-f * 0.26).toFixed(3) + ')';
        c.fillRect(x, 0, 1.2, 128);
      }
      c.strokeStyle = 'rgba(80,60,140,0.3)'; c.lineWidth = 2;
      for (var k = 0; k < 4; k++) { c.beginPath(); c.moveTo(0, 20 + k * 30); c.quadraticCurveTo(64, 34 + k * 30 + (k % 2) * 10, 128, 18 + k * 30); c.stroke(); }
    });
    paint('parade_track', function (c) {       // sleepers under the setts
      for (var k = 0; k < 8; k++) { c.fillStyle = 'rgba(30,16,60,0.34)'; c.fillRect(k * 16 + 3, 6, 8, 116); c.fillStyle = 'rgba(255,255,255,0.10)'; c.fillRect(k * 16 + 3, 6, 8, 5); }
    });
    paint('parade_path', function (c) {        // the promenade on the levee
      c.fillStyle = 'rgba(214,196,240,0.85)'; c.fillRect(0, 16, 128, 96);
      c.fillStyle = 'rgba(120,100,170,0.6)'; c.fillRect(0, 12, 128, 5); c.fillRect(0, 111, 128, 5);
      for (var k = 0; k < 8; k++) { c.fillStyle = 'rgba(120,100,170,0.35)'; c.fillRect(k * 16, 16, 2, 96); c.fillRect(0, 40 + (k % 3) * 24, 128, 1.6); }
    });
    paint('parade_beadpile', function (c) {    // loose beads round the foot of a heap
      var r = rnd(4711), cols = ['#a050ff', '#2fe070', '#ffd23a', '#ff4ab0', '#4ad8ff'];
      for (var i = 0; i < 230; i++) {
        var a = r() * TAU, d = 34 + r() * 28, x = 64 + Math.cos(a) * d, y = 64 + Math.sin(a) * d, q = 1.8 + r() * 1.6;
        c.fillStyle = cols[i % 5]; c.beginPath(); c.arc(x, y, q, 0, TAU); c.fill();
        c.fillStyle = 'rgba(255,255,255,0.7)'; c.beginPath(); c.arc(x - q * 0.3, y - q * 0.3, q * 0.35, 0, TAU); c.fill();
      }
    });
    paint('parade_board', function (c) {       // tonight's prices
      c.fillStyle = '#0c0820'; c.fillRect(0, 0, 128, 128);
      c.font = 'bold 11px Courier New, monospace'; c.textBaseline = 'middle';
      [['PURPLE', '4.10', 1], ['GREEN', '3.85', 0], ['GOLD', '7.77', 1], ['PEARL', '12.0', 1], ['LONG', '9.50', 0], ['MEDIUM', '2.05', 1], ['BRAINS', '99.9', 1]].forEach(function (q, k) {
        var y = 13 + k * 17;
        c.textAlign = 'left'; c.fillStyle = ['#b070ff', '#4af08a', '#ffd84a', '#ffffff', '#ff7ac0', '#6ae0ff', '#ff4a4a'][k]; c.fillText(q[0], 6, y);
        c.textAlign = 'right'; c.fillStyle = '#ffe8a8'; c.fillText(q[1], 104, y);
        c.fillStyle = q[2] ? '#4af08a' : '#ff5a4a'; c.beginPath();
        if (q[2]) { c.moveTo(114, y - 5); c.lineTo(121, y + 4); c.lineTo(107, y + 4); } else { c.moveTo(114, y + 5); c.lineTo(121, y - 4); c.lineTo(107, y - 4); }
        c.fill();
        c.fillStyle = 'rgba(255,255,255,0.10)'; c.fillRect(4, y + 8, 120, 1);
      });
    });
    paint('parade_flour', function (c) {       // spilt, and walked through
      var r = rnd(1212);
      for (var i = 0; i < 160; i++) { var a = r() * TAU, d = Math.pow(r(), 0.7) * 56; c.fillStyle = 'rgba(255,252,240,' + (0.12 + r() * 0.26).toFixed(2) + ')'; c.beginPath(); c.arc(64 + Math.cos(a) * d, 64 + Math.sin(a) * d * 0.8, 2 + r() * 8, 0, TAU); c.fill(); }
      c.fillStyle = 'rgba(150,100,130,0.6)';
      for (i = 0; i < 5; i++) { c.save(); c.translate(26 + i * 19, 74 - i * 7 + (i % 2) * 12); c.rotate(1.2); c.beginPath(); c.ellipse(0, 0, 3.6, 8, 0, 0, TAU); c.fill(); c.restore(); }
    });
    paint('parade_embers', function (c) {      // the inside of an oven
      var g = c.createLinearGradient(0, 0, 0, 128); g.addColorStop(0, '#5a1408'); g.addColorStop(0.55, '#d8481a'); g.addColorStop(1, '#ffc23a');
      c.fillStyle = g; c.fillRect(0, 0, 128, 128);
      var r = rnd(39);
      for (var i = 0; i < 26; i++) { c.fillStyle = ['#fff0a0', '#ffb02a', '#ff7a1a'][i % 3]; c.beginPath(); c.ellipse(r() * 128, 96 + r() * 30, 5 + r() * 8, 3 + r() * 4, 0, 0, TAU); c.fill(); }
      for (i = 0; i < 6; i++) { var x = 12 + i * 21; c.fillStyle = 'rgba(255,190,60,0.7)'; c.beginPath(); c.moveTo(x - 9, 104); c.quadraticCurveTo(x - 4, 60, x + (i % 2 ? 5 : -5), 38 + (i % 3) * 10); c.quadraticCurveTo(x + 8, 70, x + 9, 104); c.fill(); }
    });
    paint('parade_bars', function (c) {        // a crowd barrier's bars
      c.fillStyle = '#c8d0dc'; for (var k = 0; k < 11; k++) c.fillRect(4 + k * 11.6, 0, 3.6, 128);
      c.fillStyle = '#ffffff'; for (k = 0; k < 11; k++) c.fillRect(4 + k * 11.6, 0, 1.2, 128);
      c.fillStyle = '#7a1c8a'; c.fillRect(34, 34, 60, 48); c.fillStyle = '#ffd86a'; c.font = 'bold 17px Verdana'; c.textAlign = 'center'; c.textBaseline = 'middle';
      c.fillText('KREWE', 64, 50); c.fillText('ONLY', 64, 68);
    });
    paint('parade_ribs', function (c) {        // a dancer's leotard, all bones
      c.fillStyle = 'rgba(250,246,230,0.98)';
      c.fillRect(60, 16, 8, 104);
      for (var k = 0; k < 5; k++) {
        c.lineWidth = 7; c.strokeStyle = 'rgba(250,246,230,0.98)'; c.lineCap = 'round';
        c.beginPath(); c.moveTo(60, 24 + k * 15); c.quadraticCurveTo(30, 22 + k * 15, 24 + k * 2, 36 + k * 15); c.stroke();
        c.beginPath(); c.moveTo(68, 24 + k * 15); c.quadraticCurveTo(98, 22 + k * 15, 104 - k * 2, 36 + k * 15); c.stroke();
      }
      c.beginPath(); c.moveTo(40, 104); c.quadraticCurveTo(64, 122, 88, 104); c.lineTo(80, 122); c.lineTo(48, 122); c.fill();
    });
    paint('parade_motley', function (c) {      // diamonds of two more colours than anybody asked for
      for (var i = -1; i < 5; i++) for (var j = -1; j < 5; j++) {
        c.fillStyle = (i + j) % 2 ? '#1fb455' : '#ffc02e'; c.beginPath();
        c.moveTo(i * 32 + 16, j * 32); c.lineTo(i * 32 + 32, j * 32 + 16); c.lineTo(i * 32 + 16, j * 32 + 32); c.lineTo(i * 32, j * 32 + 16); c.fill();
      }
    });
    paint('parade_tiles', function (c) {       // a bakery's wall: white tiles, a blue one here and there
      for (var i = 0; i < 8; i++) for (var j = 0; j < 4; j++) {
        c.fillStyle = (i * 5 + j * 3) % 11 === 0 ? '#8ac8f0' : ((i + j * 2) % 7 === 0 ? '#ffd0e4' : '#fffaf4');
        c.fillRect(i * 16 + 1, j * 32 + 1.6, 14, 28.8);
        c.fillStyle = 'rgba(255,255,255,0.8)'; c.fillRect(i * 16 + 2, j * 32 + 3, 3, 10);
      }
    });
  }

  // ============================================================== sounds
  var GA = global.GameAudio;
  if (GA) {
    /* The Bona Fide Brass Band: sixteen seconds of a street beat -- bass
       drum, snare, a walking sousaphone, and two horns answering each other
       over the top.  (Two beats a second, which is what the lights, the
       floats and everybody's feet keep time to.) */
    GA.register('ll_parade_band', function (vol) {
      var BPM = 500, C = { C: 261.6, D: 293.7, Eb: 311.1, E: 329.6, F: 349.2, G: 392.0, A: 440.0, Bb: 466.2, B: 493.9, c: 523.3, d: 587.3, e: 659.3, f: 698.5, g: 784.0 };
      var i;
      this.noise({ filter: 'highpass', freq: 5200, dur: 0.06, gain: 0.05 * vol });
      for (i = 0; i < 32; i++) {                          // the drums
        this.later(i * BPM, function () { this.tone({ type: 'sine', freq: 92, freqEnd: 40, dur: 0.2, gain: 0.22 * vol }); });
        this.later(i * BPM + BPM / 2, function () { this.noise({ filter: 'bandpass', freq: 1900, dur: 0.07, gain: 0.07 * vol }); });
        if (i % 4 === 3) this.later(i * BPM + BPM * 0.75, function () { this.noise({ filter: 'bandpass', freq: 2100, dur: 0.05, gain: 0.06 * vol }); });
        if (i % 8 === 7) this.later(i * BPM, function () { this.noise({ filter: 'highpass', freq: 4200, dur: 0.5, gain: 0.05 * vol }); });
      }
      var bass = ['F', 'C', 'F', 'C', 'Bb', 'F', 'C', 'C', 'F', 'C', 'D', 'A', 'Bb', 'C', 'F', 'C'];
      bass.concat(bass).forEach(function (n, k) {
        this.later(k * BPM, function () {
          this.tone({ type: 'triangle', freq: C[n] / 4, dur: 0.3, gain: 0.16 * vol });
          this.tone({ type: 'sawtooth', freq: C[n] / 4, dur: 0.16, gain: 0.03 * vol });
        });
      }, this);
      // the tune: [beat, note, beats]
      var tune = [[0, 'F', 1], [1, 'A', 0.5], [1.5, 'c', 1.5], [3.5, 'c', 0.5], [4, 'd', 0.5], [4.5, 'c', 0.5], [5, 'A', 1], [6, 'G', 1.5],
                  [8, 'F', 1], [9, 'A', 0.5], [9.5, 'c', 1.5], [11.5, 'A', 0.5], [12, 'Bb', 0.5], [12.5, 'A', 0.5], [13, 'G', 0.75], [14, 'F', 1.6]];
      for (var turn = 0; turn < 2; turn++) {
        tune.forEach(function (q) {
          this.later((q[0] + turn * 16) * BPM, function () {
            var f = C[q[1]], d = q[2] * BPM / 1000 * 0.9;
            this.tone({ type: 'sawtooth', freq: f, freqEnd: f * 1.004, dur: d, gain: 0.05 * vol });
            this.tone({ type: 'square', freq: f * (turn ? 1.5 : 1.25), dur: d, gain: 0.018 * vol });
            this.tone({ type: 'sawtooth', freq: f / 2, dur: d * 0.7, gain: 0.025 * vol });
          });
        }, this);
      }
      [[7, 'c'], [7.33, 'd'], [7.66, 'e'], [15.2, 'f'], [15.5, 'e'], [15.75, 'd'], [23, 'c'], [23.5, 'f'], [31, 'g'], [31.5, 'f']].forEach(function (q) {
        this.later(q[0] * BPM, function () { this.tone({ type: 'square', freq: C[q[1]], freqEnd: C[q[1]] * 1.03, dur: 0.2, gain: 0.04 * vol }); });
      }, this);
    });
    GA.register('ll_parade_baby', function (vol) {       // a giggle, as a rubber duck would do it
      [620, 740, 680, 840].forEach(function (f, i) {
        this.later(i * 110, function () { this.tone({ type: 'triangle', freq: f, freqEnd: f * 1.25, dur: 0.09, gain: 0.07 * vol }); });
      }, this);
    });
    GA.register('ll_parade_trolley', function (vol) {    // two on the gong, and the wheels thinking about it
      for (var i = 0; i < 2; i++) {
        this.later(i * 260, function () {
          this.tone({ type: 'triangle', freq: 1175, freqEnd: 1160, dur: 0.7, gain: 0.07 * vol });
          this.tone({ type: 'sine', freq: 2490, dur: 0.35, gain: 0.03 * vol });
        });
      }
    });
    GA.register('ll_parade_boom', function (vol) {       // a shell, across water
      this.tone({ type: 'sine', freq: 78, freqEnd: 30, dur: 0.9, gain: 0.2 * vol });
      this.noise({ filter: 'lowpass', freq: 700, freqEnd: 120, dur: 0.8, gain: 0.12 * vol });
      this.later(420, function () { this.noise({ filter: 'highpass', freq: 3200, dur: 0.9, gain: 0.03 * vol }); });
    });
    GA.register('ll_parade_knock', function (vol) {
      [0, 170, 340, 760].forEach(function (d) {
        this.later(d, function () { this.tone({ type: 'square', freq: 150, freqEnd: 90, dur: 0.07, gain: 0.09 * vol }); this.noise({ filter: 'lowpass', freq: 900, dur: 0.05, gain: 0.05 * vol }); });
      }, this);
    });
    GA.register('ll_parade_chapel', function (vol) {
      for (var i = 0; i < 3; i++) {
        this.later(i * 1250, function () {
          [294, 588, 741, 1176].forEach(function (f, k) { this.tone({ type: 'sine', freq: f, freqEnd: f * 0.995, dur: 1.9 - k * 0.3, gain: (0.09 - k * 0.018) * vol }); }, this);
        });
      }
    });
    GA.register('ll_parade_cheer', function (vol) {      // a street full of people, all at once
      this.noise({ filter: 'bandpass', freq: 700, freqEnd: 1300, dur: 1.6, gain: 0.12 * vol });
      this.noise({ filter: 'bandpass', freq: 1500, freqEnd: 900, dur: 1.9, gain: 0.07 * vol });
      for (var i = 0; i < 7; i++) this.later(i * 170, function () { var f = 500 + (i * 137) % 400; this.tone({ type: 'sawtooth', freq: f, freqEnd: f * 1.4, dur: 0.25, gain: 0.012 * vol }); });
    });
    GA.register('ll_parade_groan', function (vol) {      // and the same street, turning round
      [96, 110, 83].forEach(function (f, i) {
        this.later(i * 180, function () { this.tone({ type: 'sawtooth', freq: f, freqEnd: f * 0.7, dur: 1.4, gain: 0.05 * vol }); });
      }, this);
      this.noise({ filter: 'bandpass', freq: 420, freqEnd: 240, dur: 1.5, gain: 0.06 * vol });
    });
  }

  // ================================================================= rigs
  var base = global.Rigs, Rigs = base && Object.create(base);
  if (Rigs) {
    /* What is in the arcades cannot be seen from the street, nor the street
       from the arcades, but for down a stairwell: no rig is drawn through
       the ground. */
    var buried = function (pen, p) {
      var e = pen.eye;
      if (!e) return false;
      var low = p[1] < -7, under = e[1] < -7;
      return low !== under && Math.hypot(e[0] - p[0], e[2] - p[2]) > (low ? 60 : 40);
    };
    Rigs.register = function (kind, make) {
      base.register(kind, function (spec, ctx) {
        var rig = make(spec, ctx), draw = rig.draw;
        rig.draw = function (pen, t, c) { if (!buried(pen, spec.p)) draw(pen, t, c); };
        return rig;
      });
    };
    var frame = Rigs.frame, child = Rigs.child, point = Rigs.point, rgb = Rigs.rgb;
    var hash = Rigs.hash, wander = Rigs.wander, clamp = Rigs.clamp, approach = Rigs.approach;
    var GOLD = '#ffc02e', PURPLE = '#7a30d8', GREEN = '#1fb455', PINK = '#ff3f9e', CYAN = '#22c8ea', WHITE = '#f6f0ff',
        RED = '#e02a3a', IRON = '#2e2648', PEARL = '#fbf4ff', BLUSH = '#ffb4dc', BLACK = '#1c1830';
    var KREWE = [PURPLE, GREEN, GOLD];
    function lerp(a, b, k) { return a + (b - a) * k; }
    function smooth(k) { k = clamp(k, 0, 1); return k * k * (3 - 2 * k); }

    /* What the whole street knows: when the band was struck up, when a wave
       came or was beaten.  (One place for it, because everything on the
       street keeps time with the band.) */
    var show = { lure: -100, wave: -100, clear: -100, on: 0 };
    var BEAT = 0.5;              // two beats a second, the band's and the street's
    function beat(t) { return t / BEAT; }
    function playing(t) { return t - show.lure < 17; }

    function viewerNear(ctx, p, d) {
      var v = ctx.viewer ? ctx.viewer() : null;
      return !!(v && v.eye && Math.hypot(v.eye[0] - p[0], v.eye[1] - p[1], v.eye[2] - p[2]) < d);
    }

    // ------------------------------------------------------------- bulbs
    var PAL = {
      party: ['#ff4ab0', '#ffd23a', '#3af28a', '#a06aff', '#4ae0ff'],
      gold: ['#ffd86a', '#ffc23a', '#fff0b0'],
      pink: ['#ff5ab8', '#ff9ad8', '#ffe0f4'],
      krewe: ['#a050ff', '#2fe070', '#ffd23a'],
      sea: ['#4ae0ff', '#4a8aff', '#8affe0'],
      swamp: ['#6aff5a', '#d8ff5a', '#2fd87a'],
      fire: ['#ff5a2a', '#ffb03a', '#ff2a5a'],
      jazz: ['#4ab8ff', '#c45aff', '#ff4a8a'],
      warm: ['#ffe0a0']
    };
    /* A string of bulbs along a line of points, running: every third one lit
       in turn, faster while the band plays. */
    Rigs.register('parade_bulbs', function (spec) {
      var pts = spec.points, every = spec.every || 2.4, size = spec.size || 0.5;
      var cols = (PAL[spec.pal] || PAL.party).map(rgb);
      var dim = cols.map(function (c) { return [c[0] * 0.42, c[1] * 0.42, c[2] * 0.42]; });
      var at = [], still = spec.pal === 'warm';
      for (var i = 1; i < pts.length; i++) {
        var a = pts[i - 1], b = pts[i];
        var len = Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]);
        var n = Math.max(1, Math.round(len / every));
        for (var k = 0; k < n; k++) {
          var u = k / n;
          at.push([a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u]);
        }
      }
      var R = 1;
      at.forEach(function (p) { R = Math.max(R, Math.hypot(p[0] - spec.p[0], p[2] - spec.p[2])); });
      return {
        radius: R,
        draw: function (pen, t) {
          var d = pen.away(spec.p) - R;
          if (d > 250) return;
          var step = d > 150 ? 3 : (d > 80 ? 2 : 1), kind = d > 40 ? 'box' : 'sph';
          var tick = Math.floor(t * (playing(t) ? 8 : 4)), r = pen.r, s = size * (1 + (step - 1) * 0.32);
          for (var i = 0; i < at.length; i += step) {
            var p = at[i], c = i % cols.length, on = still || (i + 3000 - tick % 3) % 3 !== 0;
            r.pushRaw(kind, p[0], p[1], p[2], 0, 0, 0, s, s, s, on ? cols[c] : dim[c], 1, 0, on ? 2 : 0, 0, null);
          }
          pen.count += at.length;
        }
      };
    });

    // -------------------------------------------------------- the dragon swan
    /* Her neck: an S of boxes that sways over the street, gold bands round
       it, fins down the back; a head that is a swan's to the eyes and a
       dragon's from there back, looking about, blinking, and now and then
       breathing out a cloud of gold. */
    Rigs.register('parade_swan', function (spec) {
      var CURVE = [[0, 0], [2.6, 4.2], [3.4, 8.6], [2.0, 13.0], [0.4, 17.2], [0.8, 21.4], [3.4, 24.6], [6.6, 25.6]];
      return {
        radius: 45,
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw);
          var sway = Math.sin(t * 0.55), bob = Math.sin(t * 1.1) * 0.5, look = wander(t * 0.7, 3);
          var pts = [], n = CURVE.length, i;
          for (i = 0; i < n; i++) {
            var k = i / (n - 1), q = CURVE[i];
            pts.push([sway * k * k * 4.6 + Math.sin(t * 0.9 - k * 3) * 0.5 * k, q[1] + bob * k, q[0] + Math.sin(t * 0.8 + k * 2) * 0.5 * k]);
          }
          for (i = 0; i < n - 1; i++) {
            var a = pts[i], b = pts[i + 1], w = 6.4 - i * 0.42;
            var dy = b[1] - a[1], dz = b[2] - a[2], dx = b[0] - a[0], len = Math.sqrt(dx * dx + dy * dy + dz * dz);
            var g = child(f, [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2], Math.atan2(dz, dy), 0, -Math.asin(clamp(dx / len, -1, 1)));
            pen.part(g, 'box', [0, 0, 0], [w, len + 1.6, w], i % 2 ? PEARL : '#ffe6f6', { dec: 'parade_scallop', dw: true });
            pen.part(g, 'box', [0, -len / 2, 0], [w + 0.5, 0.7, w + 0.5], GOLD, { m: 'metal' });
            pen.part(g, 'box', [0, 0.4, -w / 2 - 0.9], [0.6, len * 0.8, 2.2], i % 2 ? PINK : CYAN, { rx: 0.35 });
          }
          var top = pts[n - 1];
          var h = child(f, [top[0], top[1], top[2]], 0.22 + bob * 0.06, look * 0.6 + sway * 0.12, sway * -0.08);
          pen.part(h, 'box', [0, 1.0, 1.0], [5.4, 4.8, 6.6], PEARL, { dec: 'parade_scallop', dw: true });
          pen.part(h, 'box', [0, 3.7, 0.2], [4.4, 0.8, 5.0], BLUSH);
          // the bill, and the smile under it
          var gape = 0.10 + Math.max(0, Math.sin(t * 0.7)) * 0.16;
          var cyc = Math.floor(t / 11), u = t - cyc * 11;
          if (u < 2.6) gape = 0.5;
          var up = child(h, [0, 0.8, 4.2], 0.06, 0, 0), lo = child(h, [0, -0.7, 4.0], gape, 0, 0);
          pen.part(up, 'box', [0, 0, 2.8], [3.6, 1.5, 5.6], GOLD);
          pen.part(up, 'box', [0, 0.3, 5.6], [2.6, 1.0, 1.6], '#ff9a1e');
          pen.part(up, 'box', [0, 1.0, 0.7], [3.8, 1.2, 1.4], BLACK);
          pen.part(lo, 'box', [0, -0.2, 2.6], [3.0, 0.8, 5.0], '#ff9a1e');
          pen.part(lo, 'box', [0, 0.25, 2.4], [2.0, 0.2, 3.8], HOTRED);
          // the eyes: they roll
          var blink = (t % 5.3) < 0.18 || ((t + 0.4) % 7.1) < 0.14;
          for (var s = -1; s <= 1; s += 2) {
            pen.part(h, 'box', [s * 2.75, 1.8, 2.2], [0.5, 2.3, 2.3], blink ? '#c85ad8' : '#ffffff');
            if (!blink) pen.part(h, 'box', [s * 3.0, 1.8 + Math.sin(t * 1.9) * 0.45, 2.2 + Math.cos(t * 1.9) * 0.45], [0.3, 1.1, 1.1], '#2a1050');
            pen.part(h, 'box', [s * 2.8, 3.15, 2.2], [0.8, 0.7, 2.7], '#c85ad8', { rx: 0.12 });
            // horns, ears and a pair of dragon's whiskers on the wind
            var horn = child(h, [s * 1.7, 3.6, -1.4], -0.75, 0, -s * 0.35);
            pen.part(horn, 'box', [0, 1.6, 0], [1.0, 3.4, 1.0], GOLD, { m: 'metal' });
            pen.part(child(horn, [0, 3.1, 0], 0.7, 0, 0), 'box', [0, 1.1, 0], [0.7, 2.6, 0.7], GOLD, { m: 'metal' });
            pen.part(child(h, [s * 2.8, 1.4, -1.6], 0, s * (0.7 + Math.sin(t * 2.2) * 0.12), 0), 'box', [0, 0.2, -1.6], [0.4, 2.2, 3.6], PINK);
            var wh = child(h, [s * 1.7, 0.6, 9.0], 0, s * 0.9, 0);
            for (var q = 0; q < 4; q++) {
              pen.part(wh, 'box', [0, Math.sin(t * 2 - q * 0.9) * 0.3 * q, 1.0], [0.26, 0.26, 2.1], CYAN);
              wh = child(wh, [0, Math.sin(t * 2 - q * 0.9) * 0.3 * q, 2.0], -0.1, s * -0.22 + Math.sin(t * 1.6 - q) * 0.12, 0);
            }
          }
          pen.part(h, 'spikecrown', [0, 5.0, 0.2], [3.6, 2.4, 3.6], GOLD, { m: 'metal' });
          pen.part(h, 'box', [0, 4.5, 0.2], [2.0, 1.0, 2.0], RED);
          // the gold she breathes
          if (u < 3.6) {
            var mouth = point(h, [0, 0, 9.6]), dir = Rigs.point(h, [0, -0.6, 19.6]);
            for (i = 0; i < 34; i++) {
              var born = i / 34 * 2.4, age = u - born;
              if (age < 0 || age > 1.5) continue;
              var sp = age / 1.5, j1 = hash(i + cyc * 7) - 0.5, j2 = hash(i * 3.1 + cyc) - 0.5;
              pen.part(frame([lerp(mouth[0], dir[0], sp * 1.5) + j1 * 9 * sp, lerp(mouth[1], dir[1], sp * 1.5) + j2 * 6 * sp - sp * sp * 5,
                              lerp(mouth[2], dir[2], sp * 1.5) + (hash(i * 1.7) - 0.5) * 9 * sp], t * 5 + i), 'box', [0, 0, 0],
                       [0.8, 0.14, 0.6], [GOLD, '#fff0a0', PINK][i % 3], { rx: t * 6 + i, m: 'neon' });
            }
          }
        }
      };
    });
    var HOTRED = '#ff2a6a';

    /* The wings: three rows of feathers a side, long at the back, folding
       and spreading as if she might yet go. */
    Rigs.register('parade_wings', function (spec) {
      var half = spec.half || 11;
      var ROWS = [{ n: 8, l0: 12, l1: 21, w: 3.3, c: [PEARL, '#ffe0f4'], x: 0 },
                  { n: 7, l0: 8.5, l1: 14, w: 3.1, c: [BLUSH, '#ffc8e8'], x: 0.5 },
                  { n: 6, l0: 5, l1: 8, w: 3.0, c: ['#c89aff', CYAN], x: 1.0 }];
      return {
        radius: 40,
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw), beatUp = playing(t) ? Math.sin(t * Math.PI * 2) * 0.16 : 0;
          var open = 0.32 + Math.sin(t * 0.5) * 0.10 + beatUp;
          for (var s = -1; s <= 1; s += 2) {
            for (var r = 0; r < 3; r++) {
              var R = ROWS[r];
              for (var k = 0; k < R.n; k++) {
                var q = k / (R.n - 1), len = lerp(R.l0, R.l1, q);
                var g = child(f, [s * (half + R.x), 0, 9 - k * 2.2], -(0.06 + q * (0.72 + open * 0.25)), 0, -s * (open + q * 0.16 + Math.sin(t * 1.3 - k * 0.5) * 0.03));
                pen.part(g, 'box', [0, len / 2, 0], [0.45, len, R.w], R.c[k % 2], pen.near ? { dec: 'parade_scallop', dw: true } : null);
                pen.part(g, 'box', [s * 0.28, len / 2, 0], [0.12, len * 0.92, 0.4], GOLD);
              }
            }
          }
        }
      };
    });

    // ------------------------------------------------------------ King Folly
    /* His face: eyes that follow whoever is looking (from the outside: from
       behind them you only see out), lids, brows, and the three horns of the
       cap with a bell on each. */
    Rigs.register('parade_folly', function (spec) {
      var HORNS = [{ x: 12, c: PURPLE, dir: 1, tip: 0 }, { x: 0, c: GREEN, dir: 0, tip: 1 }, { x: -12, c: PINK, dir: -1, tip: 0 }];
      return {
        radius: 60,
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw), go = playing(t);
          var e = pen.eye || [0, 0, 0], v = Rigs.local(f, [e[0] - f.p[0], e[1] - f.p[1], e[2] - f.p[2]]);
          var inside = v[2] < 0.6 && v[2] > -21 && Math.abs(v[0]) < 19 && v[1] > 15 && v[1] < 30;
          var blink = (t % 4.7) < 0.2 || ((t + 1.1) % 9.3) < 0.16, wink = (t % 13) < 0.7;
          for (var s = -1; s <= 1; s += 2) {
            var ey = child(f, [s * 8, 22.7, 0], 0, 0, 0);
            var px, py;
            if (go) { px = Math.cos(t * 7) * 1.5; py = Math.sin(t * 7) * 1.4; }
            else {
              var dx = v[0] - s * 8, dy = v[1] - 22.7, dz = Math.max(4, v[2]), m = Math.sqrt(dx * dx + dy * dy + dz * dz);
              px = clamp(dx / m * 2.1, -1.7, 1.7); py = clamp(dy / m * 2.1, -1.6, 1.6);
              if ((t % 17) < 1.6) { px = Math.cos(t * 4) * 1.6; py = Math.sin(t * 4) * 1.5; }
            }
            if (!inside) {
              pen.part(ey, 'box', [0, 0, -0.7], [6.3, 6.1, 0.3], '#e6e0ec', { m: 'neon' });
              pen.part(ey, 'cyl', [px, py, -0.42], [3.5, 0.3, 3.5], s > 0 ? '#22b8e0' : '#2fc060', { rx: Math.PI / 2 });
              pen.part(ey, 'cyl', [px, py, -0.3], [2.0, 0.34, 2.0], '#1a1030', { rx: Math.PI / 2 });
              pen.part(ey, 'box', [px + 0.6, py + 0.7, -0.05], [0.6, 0.6, 0.12], '#ffffff', { m: 'neon' });
            }
            var shut = blink || (wink && s > 0) ? 1 : 0.24 + Math.sin(t * 0.6) * 0.06;
            if (!inside || shut > 0.9) pen.part(ey, 'box', [0, 3.1 - 3.05 * shut, 0.1], [6.5, 6.1 * shut + 0.2, 0.9], '#a050e8');
            pen.part(ey, 'box', [0, 3.05 - 6.1 * shut, 0.5], [6.7, 0.5, 0.7], '#5a1fa0');
            var up = Math.sin(t * 1.1 + s) * 0.5 + (go ? Math.abs(Math.sin(t * Math.PI * 2)) * 1.4 : 0);
            pen.part(child(ey, [0, 5.6 + up, 0.9], 0, 0, -s * (0.12 + Math.sin(t * 0.8) * 0.12)), 'box', [0, 0, 0], [7.4, 1.3, 1.2], '#1fb455');
          }
          for (var h = 0; h < 3; h++) {
            var H = HORNS[h], swing = Math.sin(t * (go ? Math.PI * 2 : 1.3) + h * 1.9) * (go ? 0.10 : 0.045);
            var g = child(f, [H.x, 36.4, -9.5], H.tip ? 0.25 : 0, 0, -H.dir * 0.35);
            for (var k = 0; k < 8; k++) {
              var w = 7.4 - k * 0.72, L = 3.1;
              pen.part(g, 'cyl', [0, L / 2, 0], [w, L + 0.9, w], k % 2 ? H.c : (h === 1 ? '#35d070' : (h ? '#ff70b8' : '#9a58f0')));
              if (k % 2) pen.part(g, 'cyl', [0, L * 0.9, 0], [w + 0.35, 0.5, w + 0.35], GOLD, { m: 'metal' });
              var bend = (k < 2 ? 0.14 : 0.36) + swing * (0.5 + k * 0.18);
              g = child(g, [0, L, 0], H.tip ? bend : 0, 0, -H.dir * bend);
            }
            pen.part(g, 'cyl', [0, 0.6, 0], [1.2, 1.6, 1.2], GOLD, { m: 'metal' });
            pen.part(g, 'sph', [0, 2.8, 0], [4.4, 4.4, 4.4], GOLD, { m: 'metal' });
            pen.part(g, 'box', [0, 3.4, 0], [4.5, 0.4, 0.5], BLACK);
            pen.part(g, 'sph', [0, 4.9, 0], [1.1, 1.1, 1.1], BLACK);
          }
        }
      };
    });

    /* What he has for a brain: a hamster in a wheel, a bulb over it that
       comes on when it has had an idea. */
    Rigs.register('parade_hamster', function (spec) {
      return {
        radius: 8, blocks: true,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 130) return;
          var f = frame(spec.p, spec.yaw), R = 3.3, fast = playing(t) ? 9 : 4.2, a0 = t * fast * 0.45;
          for (var k = 0; k < 14; k++) {
            var a = a0 + k / 14 * TAU, y = Math.cos(a) * R, z = Math.sin(a) * R;
            pen.part(f, 'box', [0, y, z], [2.6, 0.22, 0.7], k % 2 ? '#ffd86a' : '#ff8ac8', { rx: a });
            for (var s = -1; s <= 1; s += 2) pen.part(f, 'box', [s * 1.3, y, z], [0.24, 0.24, 1.55], '#c8d0dc', { rx: a, m: 'metal' });
          }
          for (k = 0; k < 3; k++) for (s = -1; s <= 1; s += 2) pen.part(f, 'box', [s * 1.32, 0, 0], [0.16, R * 2, 0.2], '#8a93a8', { rx: a0 + k * Math.PI / 3 });
          pen.part(f, 'box', [0, 0, 0], [3.4, 0.4, 0.4], IRON);
          var st = t * fast * 3.2, bob = Math.abs(Math.sin(st)) * 0.18, b = child(f, [0, -R + 1.35 + bob, 0.1], -0.08, 0, 0);
          pen.part(b, 'box', [0, 0.1, -0.1], [1.5, 1.35, 2.3], '#e0a050');
          pen.part(b, 'box', [0, -0.28, -0.1], [1.56, 0.6, 2.2], '#fff4e0');
          pen.part(b, 'box', [0, 0.42, 1.35], [1.2, 1.1, 1.0], '#e0a050');
          pen.part(b, 'box', [0, 0.2, 1.9], [0.6, 0.45, 0.3], '#ffd8d0');
          pen.part(b, 'box', [0, 0.36, 2.06], [0.24, 0.2, 0.1], '#ff6a8a');
          for (s = -1; s <= 1; s += 2) {
            pen.part(b, 'box', [s * 0.45, 1.1, 1.2], [0.4, 0.45, 0.2], '#ffb8a8');
            pen.part(b, 'box', [s * 0.52, 0.55, 1.82], [0.12, 0.24, 0.16], '#1a1020');
            pen.part(b, 'box', [s * 0.5, -0.62 + Math.max(0, Math.sin(st + s)) * 0.3, 0.7 + Math.cos(st + s) * 0.35], [0.3, 0.5, 0.34], '#ffd8d0');
            pen.part(b, 'box', [s * 0.5, -0.62 + Math.max(0, Math.sin(st - s)) * 0.3, -0.8 + Math.cos(st - s) * 0.35], [0.34, 0.5, 0.4], '#ffd8d0');
          }
          pen.part(b, 'box', [0, 0.2, -1.4], [0.3, 0.3, 0.5], '#ffd8d0');
          var idea = (t % 8) < 1.4;
          pen.part(f, 'box', [0, R + 2.3, 0], [0.2, 1.4, 0.2], IRON);
          pen.part(f, 'box', [0, R + 1.3, 0], [0.9, 1.1, 0.9], idea ? '#ffe86a' : '#6a6040', idea ? { m: 'neon' } : null);
        }
      };
    });

    /* A pair of gloves on posts, keeping five balls in the air. */
    Rigs.register('parade_juggle', function (spec) {
      return {
        radius: 18,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 260) return;
          var f = frame(spec.p, spec.yaw), n = 5, T = playing(t) ? 1.5 : 2.4;
          for (var i = 0; i < n; i++) {
            var u = (t / T + i / n) % 2, back = u > 1, q = back ? u - 1 : u;
            var x = lerp(-4.6, 4.6, back ? 1 - q : q), y = 1.6 + Math.sin(q * Math.PI) * (back ? 12.5 : 9.5);
            pen.part(f, 'sph', [x, y, back ? 0.7 : -0.7], [2.3, 2.3, 2.3], [RED, GOLD, GREEN, CYAN, PINK][i]);
            pen.part(f, 'sph', [x, y, back ? 0.7 : -0.7], [2.36, 0.6, 2.36], WHITE, { rz: t * 3 + i });
          }
          for (var s = -1; s <= 1; s += 2) {
            var dip = Math.sin(t / T * TAU + (s > 0 ? 0 : Math.PI)) * 0.5;
            var h = child(f, [s * 5.6, 0.7 + dip, 0], 0, 0, s * 0.12);
            pen.part(h, 'box', [0, -0.4, 0], [1.5, 1.6, 1.5], s > 0 ? PURPLE : PINK);
            pen.part(h, 'rbox', [0, 0.7, 0], [2.9, 0.9, 2.7], WHITE);
            for (var k = 0; k < 4; k++) pen.part(h, 'rbox', [-1.1 + k * 0.72, 1.3, 1.2], [0.6, 1.3, 0.6], WHITE, { rx: -0.3 });
            pen.part(h, 'rbox', [-s * 1.6, 1.2, -0.2], [0.6, 1.3, 0.7], WHITE, { rz: s * 0.5 });
          }
        }
      };
    });

    /* His stick: a small gold head of himself on a pole, nodding. */
    Rigs.register('parade_marotte', function (spec) {
      return {
        radius: 14,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 260) return;
          var f = child(frame(spec.p, spec.yaw), [0, 0, 0], Math.sin(t * 0.9) * 0.08, 0, Math.sin(t * 1.3) * 0.14);
          pen.part(f, 'cyl', [0, 4.6, 0], [0.8, 9.4, 0.8], PURPLE);
          for (var k = 0; k < 5; k++) pen.part(f, 'cyl', [0, 0.8 + k * 1.9, 0], [0.92, 0.5, 0.92], GOLD, { m: 'metal' });
          pen.part(f, 'ruffle', [0, 9.4, 0], [4.6, 0.9, 4.6], WHITE);
          var h = child(f, [0, 9.8, 0], Math.sin(t * 2.1) * 0.12, Math.sin(t * 0.7) * 0.7, 0);
          pen.part(h, 'rhead', [0, 1.5, 0], [3.0, 3.0, 2.8], GOLD, { m: 'metal' });
          pen.part(h, 'sph', [0, 1.3, 1.5], [0.8, 0.8, 0.8], RED);
          for (var s = -1; s <= 1; s += 2) {
            var g = child(h, [s * 0.7, 2.7, 0], 0, 0, -s * (0.7 + Math.sin(t * 3 + s) * 0.08));
            pen.part(g, 'cone', [0, 1.4, 0], [1.7, 3.0, 1.7], s > 0 ? GREEN : PINK);
            pen.part(g, 'sph', [0, 3.0, 0], [0.8, 0.8, 0.8], GOLD, { m: 'metal' });
          }
        }
      };
    });

    // --------------------------------------------------- the baby in the cake
    /* Pink plastic, as they always are, and as big as a delivery van: waves,
       kicks, and puts its arms up when somebody finds it. */
    Rigs.register('parade_baby', function (spec, ctx) {
      var st = { near: 0, said: -100 }, P = '#ff9ab4', Q = '#ffb4c8';
      return {
        radius: 14,
        update: function (dt, t, c) {
          var hit = viewerNear(c || ctx, spec.p, 19);
          st.near = approach(st.near, hit ? 1 : 0, 3, dt);
          if (hit && t - st.said > 14 && (c || ctx).sound) { st.said = t; (c || ctx).sound('ll_parade_baby', spec.p, 0.7); }
        },
        draw: function (pen, t) {
          if (pen.away(spec.p) > 300) return;
          var k = Math.max(st.near, playing(t) ? 1 : 0);
          var f = child(frame(spec.p, spec.yaw), [0, Math.abs(Math.sin(t * 3)) * 0.35 * k, 0], 0, 0, Math.sin(t * 1.4) * 0.05);
          pen.part(f, 'sph', [0, 2.6, 0], [6.4, 6.0, 5.4], P);
          pen.part(f, 'sph', [0, 4.6, 0], [5.2, 4.4, 4.4], P);
          for (var s = -1; s <= 1; s += 2) {
            var kick = Math.sin(t * (2 + k * 4) + s * 1.3) * (0.12 + 0.2 * k);
            var leg = child(f, [s * 1.9, 1.5, 1.4], -kick, s * 0.34, 0);
            pen.part(leg, 'capsule', [0, 0, 2.0], [2.5, 4.8, 2.5], Q, { rx: Math.PI / 2 });
            pen.part(leg, 'rbox', [0, 0.7, 4.7], [2.0, 2.6, 1.4], P);
            for (var q = 0; q < 4; q++) pen.part(leg, 'sph', [-0.72 + q * 0.48, 2.0, 4.8], [0.55, 0.55, 0.7], Q);
            var lift = 0.5 + k * 1.7 + Math.sin(t * (1.6 + k * 5) + s) * (0.25 + 0.2 * k);
            var arm = child(f, [s * 2.3, 5.4, 0.3], -0.5 * (1 - k * 0.6), 0, s * lift);
            pen.part(arm, 'capsule', [0, -1.7, 0], [1.8, 4.2, 1.8], Q);
            pen.part(arm, 'sph', [0, -3.8, 0], [2.0, 2.0, 2.0], P);
          }
          var h = child(f, [0, 7.0, 0.2], 0.05 - k * 0.12, Math.sin(t * 0.8) * 0.4, Math.sin(t * 1.1) * 0.12);
          pen.part(h, 'sph', [0, 2.0, 0], [5.4, 5.2, 5.0], Q);
          pen.part(h, 'sph', [-1.4, 1.2, 1.7], [1.5, 1.3, 1.3], '#ff86a8');
          pen.part(h, 'sph', [1.4, 1.2, 1.7], [1.5, 1.3, 1.3], '#ff86a8');
          for (s = -1; s <= 1; s += 2) pen.part(h, 'sph', [s * 2.6, 1.9, 0], [0.9, 1.5, 1.2], P);
          pen.part(h, 'spiral', [0.2, 4.5, 1.2], [1.0, 1.1, 1.0], '#ff7a9e', { rx: 0.6 });
          pen.part(child(h, [0.7, 4.6, -0.4], -0.1, 0, -0.22), 'spikecrown', [0, 0.7, 0], [3.4, 1.9, 3.4], GOLD, { m: 'metal' });
        }
      };
    });

    // -------------------------------------------------- the whale, and hers
    /* (boxes, all of them: she is a beast) */
    Rigs.register('parade_whale', function (spec) {
      var B = '#5a94ff', D = '#3a6ae0', L = '#e8f2ff', half = spec.half || 11;
      return {
        radius: 70, blocks: true,
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw), go = playing(t), i, s, k;
          // the eyes
          var e = pen.eye || [0, 0, 0], v = Rigs.local(f, [e[0] - f.p[0], e[1] - f.p[1], e[2] - f.p[2]]);
          var blink = (t % 6.1) < 0.25;
          for (s = -1; s <= 1; s += 2) {
            var q = child(f, [s * (half + 0.15), 11.4, 21.0], 0, s * Math.PI / 2, 0);
            pen.part(q, 'box', [0, 0, 0], [5.0, 4.6, 0.5], D);
            pen.part(q, 'box', [0, 0, 0.3], [4.2, 3.8, 0.4], blink ? B : '#ffffff', blink ? null : { m: 'neon' });
            if (!blink) {
              var ly = clamp((v[1] - 11.4) * 0.05, -0.7, 0.7), lx = clamp((v[2] - 21) * -0.03 * s, -0.8, 0.8);
              pen.part(q, 'box', [lx, ly, 0.55], [2.2, 2.4, 0.2], '#1a1a4a');
              pen.part(q, 'box', [lx + 0.5, ly + 0.6, 0.68], [0.6, 0.6, 0.1], '#ffffff', { m: 'neon' });
            }
            pen.part(q, 'box', [0, 2.3, 0.4], [5.2, 0.9, 1.0], D, { rz: s * 0.12 });
            // the flippers, over the heads of the street
            var up = 0.42 + Math.sin(t * 0.9 + s * 0.4) * 0.2 + (go ? Math.sin(t * Math.PI * 2) * 0.12 : 0);
            var g = child(f, [s * half, 8.0, 9.0], 0, -s * 0.25, s * up);
            pen.part(g, 'box', [s * 2.6, 0, 0], [5.6, 1.6, 7.4], B);
            g = child(g, [s * 5.2, 0, -0.6], 0, -s * 0.2, s * (up - 0.35) * 0.9);
            pen.part(g, 'box', [s * 2.2, 0, 0], [5.0, 1.2, 6.0], B);
            pen.part(g, 'box', [s * 5.2, 0, -0.6], [2.4, 0.9, 4.2], D);
          }
          // the tail: three lengths of it and the flukes, up over the street
          var wag = Math.sin(t * 0.8), a = child(f, [0, 12.6, -37.0], 0.32 + wag * 0.05, 0, 0);
          var W = [[12, 5.4, 6.5], [9, 4.2, 6], [6.4, 3.4, 5.4]];
          for (i = 0; i < 3; i++) {
            pen.part(a, 'box', [0, 0.2, -W[i][2] / 2], [W[i][0], W[i][1], W[i][2] + 1.2], i % 2 ? D : B);
            pen.part(a, 'box', [0, -W[i][1] / 2, -W[i][2] / 2], [W[i][0] * 0.7, 0.8, W[i][2] + 0.8], L);
            a = child(a, [0, 0.1, -W[i][2]], 0.10 + Math.sin(t * 0.8 - 0.5 - i * 0.5) * 0.16, 0, 0);
          }
          for (s = -1; s <= 1; s += 2) {
            var fl = child(a, [s * 1.5, 0, -1.0], 0, s * 0.55, s * (0.12 + wag * 0.14));
            pen.part(fl, 'box', [s * 4.0, 0, -1.0], [8.6, 1.5, 6.4], B);
            pen.part(fl, 'box', [s * 9.0, 0, -2.4], [4.4, 1.1, 4.4], D);
          }
          // the spout: up, over and down, with a big one now and then
          var cyc = t % 7, big = cyc < 2.2 ? 1 : 0.35, n = pen.away(spec.p) > 200 ? 14 : 34;
          for (i = 0; i < n; i++) {
            var u = (t * 0.7 + i / n) % 1, an = i * 2.39996, rr = u * u * 6.4 * (0.5 + big * 0.5);
            var hh = (4 + 12 * big) * (u * 3.0 - u * u * 3.0) * 1.35;
            pen.part(f, 'box', [2.0 + Math.cos(an) * rr, 18.4 + hh, 17.0 + Math.sin(an) * rr],
                     [1.1 - u * 0.5, 1.5 - u * 0.6, 1.1 - u * 0.5], i % 3 ? '#8af0ff' : '#e8ffff', { a: 0.85 - u * 0.5, m: 'neon' });
          }
          // flying fish along the waves
          for (k = 0; k < 4; k++) {
            var uu = (t * 0.32 + k * 0.27) % 1, sd = k % 2 ? 1 : -1, y = Math.sin(uu * Math.PI) * 5.5 - 0.6;
            if (uu > 0.86) continue;
            var z = -26 + k * 16 + uu * 11, p = child(f, [sd * (half + 1.3), y, z], -Math.cos(uu * Math.PI) * 0.8, 0, 0);
            var c = [GOLD, PINK, '#4af2c0', '#ff8a3a'][k];
            pen.part(p, 'box', [0, 0, 0], [0.7, 1.2, 2.4], c);
            pen.part(p, 'box', [0, 0, -1.6], [0.4, 1.6, 0.8], c);
            pen.part(p, 'box', [0.7, 0.2, 0.2], [1.2, 0.12, 1.0], WHITE, { rz: Math.sin(t * 22) * 0.6 });
            pen.part(p, 'box', [-0.7, 0.2, 0.2], [1.2, 0.12, 1.0], WHITE, { rz: -Math.sin(t * 22) * 0.6 });
          }
        }
      };
    });

    /* Jellyfish for lamps, along the whale's belly. */
    Rigs.register('parade_jellies', function (spec) {
      var spots = spec.spots || [], C = ['#ff8ad8', '#6af0ff', '#b48aff', '#ffd86a', '#7affb0'];
      return {
        radius: 34, blocks: true,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 150) return;
          var f = frame(spec.p, spec.yaw);
          for (var i = 0; i < spots.length; i++) {
            var pulse = Math.sin(t * 1.8 + i * 1.3), y = -2.6 + Math.sin(t * 0.8 + i) * 0.4, c = C[i % 5];
            var g = child(f, [-spots[i][1], y, spots[i][0]], 0, i, 0);
            pen.part(g, 'box', [0, 1.7 - y / 2 - 0.4, 0], [0.12, -y, 0.12], WHITE, { a: 0.7 });
            pen.part(g, 'box', [0, 0.9, 0], [1.8, 0.7, 1.8], c, { a: 0.9, m: 'neon' });
            pen.part(g, 'box', [0, 0.2, 0], [2.7 + pulse * 0.24, 0.9, 2.7 + pulse * 0.24], c, { a: 0.8, m: 'neon' });
            for (var k = 0; k < 4; k++) {
              var tx = (k % 2 - 0.5) * 1.7, tz = (k < 2 ? -0.5 : 0.5) * 1.7;
              for (var q = 0; q < 3; q++) {
                pen.part(g, 'box', [tx + Math.sin(t * 1.8 - q * 0.9 + k) * 0.18 * (q + 1), -0.75 - q * 0.8, tz + Math.cos(t * 1.6 - q + k) * 0.16 * (q + 1)],
                         [0.26, 0.85, 0.26], c, { a: 0.75, m: 'neon' });
              }
            }
          }
        }
      };
    });

    // ------------------------------------------------------ Monsieur Gaston
    Rigs.register('parade_gaston', function (spec) {
      var top = spec.top || 14, G = '#4ed866', D = '#2fae4a';
      return {
        radius: 60, blocks: true,
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw), go = playing(t);
          var e = pen.eye || [0, 0, 0], v = Rigs.local(f, [e[0] - f.p[0], e[1] - f.p[1], e[2] - f.p[2]]);
          var blink = (t % 5.7) < 0.22, s;
          for (s = -1; s <= 1; s += 2) {
            var q = child(f, [s * 5.6, top + 1.8, 28.9], 0, 0, 0);
            var side = child(f, [s * 7.7, top + 1.8, 26.7], 0, s * Math.PI / 2, 0);
            [q, side].forEach(function (g, j) {
              pen.part(g, 'box', [0, 0, 0], [3.0, 2.5, 0.24], blink ? G : '#e8d83a', blink ? null : { m: 'neon' });
              if (!blink) {
                var lx = clamp((j ? (v[2] - 26.7) * -s : (v[0] - s * 5.6)) * 0.03, -0.8, 0.8);
                pen.part(g, 'box', [lx, 0, 0.2], [0.6, 2.2, 0.12], '#141028');
              }
              pen.part(g, 'box', [0, 1.35, 0.2], [3.4, 0.6, 0.8], D);
            });
          }
          // the monocle, on its chain
          pen.blocks = false;
          pen.part(f, 'torus', [5.6 * -1, top + 1.8, 29.5], [4.4, 1.0, 4.4], GOLD, { rx: Math.PI / 2, m: 'metal' });
          for (var k = 0; k < 7; k++) {
            pen.part(f, 'box', [-7.6 - Math.sin(k / 6 * Math.PI) * 0.6 + Math.sin(t * 1.4) * 0.1 * k, top + 0.6 - k * 0.9, 29.4 - k * 0.12], [0.24, 0.5, 0.24], GOLD, { m: 'metal' });
          }
          // the hat: he lifts it to the ladies (and to everybody else)
          var c = t % 9, lift = c < 1.8 ? Math.sin(c / 1.8 * Math.PI) : 0;
          if (go) lift = Math.max(lift, Math.abs(Math.sin(t * Math.PI)) * 0.7);
          var h = child(f, [5.4, top + 3.5 + lift * 4.2, 26.4], lift * 0.5, 0, -0.16 - lift * 0.3);
          pen.part(h, 'cyl', [0, 0.3, 0], [8.2, 0.6, 8.2], '#3a2c6a');
          pen.part(h, 'cyl', [0, 4.4, 0], [5.4, 7.8, 5.4], '#3a2c6a');
          pen.part(h, 'cyl', [0, 1.6, 0], [5.6, 1.8, 5.6], '#ff2a6a');
          pen.part(h, 'cyl', [0, 8.35, 0], [5.6, 0.3, 5.6], '#5a48a0');
          pen.part(h, 'box', [1.0, 3.4, 2.9], [1.6, 2.4, 0.1], '#fff4d0', { rz: 0.2 });
          // the cane under his left hand, tapping
          var tap = go ? Math.abs(Math.sin(t * Math.PI * 2)) * 1.0 : Math.max(0, Math.sin(t * 1.6)) * 0.25;
          var cn = child(f, [12.0, 1.9 + tap, 22.8], 0.06, 0, -0.1);
          pen.part(cn, 'cyl', [0, 4.4, 0], [0.7, 8.8, 0.7], '#5a3420');
          pen.part(cn, 'sph', [0, 9.2, 0], [1.9, 1.9, 1.9], GOLD, { m: 'metal' });
          pen.part(cn, 'cyl', [0, 8.0, 0], [0.9, 0.6, 0.9], GOLD, { m: 'metal' });
          pen.blocks = true;
          // the last yard of his tail will not lie still
          var g = child(f, [0, 0.5, -42.6], 0, Math.sin(t * 1.7) * 0.2, 0);
          for (k = 0; k < 4; k++) {
            var w = 2.2 - k * 0.42;
            pen.part(g, 'box', [0, 0, -0.9], [w, w * 0.6, 2.1], k % 2 ? D : G);
            pen.part(g, 'box', [0, w * 0.4, -0.9], [0.4, 0.5, 1.2], D);
            g = child(g, [0, 0, -1.7], 0.34 + Math.sin(t * 2.4 - k) * 0.18, Math.sin(t * 2.0 - k * 0.7) * 0.4, 0);
          }
        }
      };
    });

    // ---------------------------------------------------------- the peacock
    Rigs.register('parade_peacock', function (spec) {
      var B = '#3a7aff', T2 = '#14c0b0';
      return {
        radius: 30, blocks: true,
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw), g = f, k;
          var step = playing(t) ? Math.sin(t * Math.PI * 2) * 0.10 : Math.sin(t * 1.4) * 0.04;
          var BEND = [-0.30, -0.10, 0.14, 0.22, 0.12];
          for (k = 0; k < 5; k++) {
            var w = 5.0 - k * 0.46;
            g = child(g, [0, k ? 3.1 : 0, 0], BEND[k] + step * (k < 2 ? -1 : 1), 0, Math.sin(t * 0.7 + k * 0.5) * 0.03);
            pen.part(g, 'box', [0, 1.6, 0], [w, 3.9, w], k % 2 ? T2 : B, { dec: 'parade_scallop', dw: true });
          }
          // the head snaps from one thing to the next, as theirs do
          var n = Math.floor(t * 0.7), into = clamp((t * 0.7 - n) * 7, 0, 1), yaw = lerp(hash(n - 1) - 0.5, hash(n) - 0.5, into) * 1.5;
          var h = child(g, [0, 3.4, 0], 0.05, yaw, lerp(hash(n + 8) - 0.5, hash(n + 9) - 0.5, into) * 0.3);
          pen.part(h, 'box', [0, 1.4, 0.4], [3.4, 3.0, 4.2], B, { dec: 'parade_scallop', dw: true });
          pen.part(h, 'box', [0, 1.0, 3.2], [1.4, 0.9, 1.8], GOLD);
          pen.part(h, 'box', [0, 0.5, 2.9], [1.0, 0.5, 1.4], '#ff9a1e');
          var blink = (t % 3.9) < 0.14;
          for (var s = -1; s <= 1; s += 2) {
            pen.part(h, 'box', [s * 1.75, 1.7, 1.0], [0.2, 1.3, 1.9], WHITE, { m: 'neon' });
            pen.part(h, 'box', [s * 1.88, 1.7, 1.1], [0.16, blink ? 0.14 : 0.9, 0.9], '#141028');
            pen.part(h, 'box', [s * 1.75, 2.6, 0.9], [0.4, 0.5, 2.3], '#ff5ab0');
          }
          for (k = 0; k < 5; k++) {
            var c = child(h, [(k - 2) * 0.55, 2.8, -0.4], -0.2 + Math.sin(t * 5 + k) * 0.05, 0, -(k - 2) * 0.26);
            pen.part(c, 'box', [0, 1.5, 0], [0.18, 3.0, 0.18], GOLD);
            pen.part(c, 'box', [0, 3.3, 0], [0.9, 1.0, 0.4], [PINK, T2, GOLD, T2, PINK][k], { m: 'neon' });
          }
        }
      };
    });

    /* Her tail: three ranks of feathers with an eye on every one, lit from
       behind.  It breathes, a shiver runs across it, and when a wave is
       beaten she folds it and throws it open again. */
    Rigs.register('parade_tail', function (spec) {
      var RANK = [{ n: 15, L: 23.5, w: 4.1, z: 0, a: 1.24, v: '#0e9a8a' }, { n: 13, L: 17.5, w: 3.8, z: 0.7, a: 1.12, v: '#1fb46a' },
                  { n: 10, L: 11.5, w: 3.5, z: 1.4, a: 0.98, v: '#2a8ae0' }];
      var st = { clear: -100 };
      return {
        radius: 40, blocks: true,
        event: function (kind) { if (kind === 'cleared' || kind === 'lure') st.clear = Rigs.clock(); },
        draw: function (pen, t) {
          var f = child(frame(spec.p, spec.yaw), [0, 0, 0], -0.10 + Math.sin(t * 0.6) * 0.02, 0, 0);
          var since = t - st.clear, open = 1;
          if (since < 3.2) open = since < 0.9 ? 1 - smooth(since / 0.9) * 0.9 : 0.1 + smooth((since - 0.9) / 0.6) * 0.9;
          var shiver = (t % 12 < 1.6 || (since > 1.4 && since < 4)) ? 1 : 0, far = pen.away(spec.p) > 230;
          for (var r = 0; r < 3; r++) {
            var R = RANK[r];
            for (var k = 0; k < R.n; k++) {
              var q = (k / (R.n - 1)) * 2 - 1;
              var a = q * R.a * open + Math.sin(t * 38 + k * 2.1) * 0.012 * shiver + Math.sin(t * 0.9 + q * 2) * 0.012;
              var g = child(f, [0, 0, R.z], 0, 0, -a);
              pen.part(g, 'box', [0, R.L * 0.42, 0], [0.4, R.L * 0.84, 0.3], '#ffd86a');
              if (!far) pen.part(g, 'box', [0, R.L * 0.6, -0.05], [R.w * 0.66, R.L * 0.42, 0.22], R.v);
              var lit = 0.5 + 0.5 * Math.sin(t * 3.2 - Math.abs(q) * 5 - r * 1.4), on = lit > 0.34 || shiver;
              pen.part(g, 'box', [0, R.L * 0.9, 0.12], [R.w, R.L * 0.24 + 1.0, 0.34], on ? '#c8d8c0' : '#6a8a88', { dec: 'parade_eye', m: on ? 'neon' : '' });
            }
          }
        }
      };
    });

    // ------------------------------------------ the Bona Fide Brass Band
    /* Eight clockwork skeletons.  Between tunes they sag on their jacks and
       tick; strike them up and the jacks go up, the horns blaze, the drum
       major's baton flashes and they give it everything they have got. */
    var BONE = '#f4ead0', HATC = '#3a2c6a';
    function bone(pen, f, y0, y1, w) {
      pen.part(f, 'box', [0, (y0 + y1) / 2, 0], [w, Math.abs(y1 - y0), w], BONE);
      pen.part(f, 'box', [0, y0, 0], [w * 1.9, w * 0.9, w * 1.5], BONE);
    }
    function skeleton(pen, f, t, k, o) {
      // f: at the feet; k 0..1 how much it is playing; o the pose
      var b = Math.abs(Math.sin(beat(t) * Math.PI + o.ph)), droop = 1 - k, near = pen.away(f.p) < 120;
      var hip = child(f, [Math.sin(beat(t) * Math.PI + o.ph) * 0.35 * k, 2.6 - droop * 0.25 - b * 0.3 * k, 0], 0, Math.sin(beat(t) * Math.PI / 2 + o.ph) * 0.2 * k, 0);
      var s;
      for (s = -1; s <= 1; s += 2) {
        var th = child(hip, [s * 0.45, 0, 0], -0.16 - b * 0.24 * k * (s > 0 ? 1 : 0.6) - droop * 0.1, 0, s * 0.08);
        bone(pen, th, 0, -1.25, 0.32);
        var sh = child(th, [0, -1.25, 0], 0.3 + b * 0.4 * k * (s > 0 ? 1 : 0.6) + droop * 0.2, 0, 0);
        bone(pen, sh, 0, -1.2, 0.28);
        pen.part(sh, 'box', [0, -1.35, 0.3], [0.5, 0.26, 1.1], '#1c1030');
      }
      pen.part(hip, 'box', [0, 0.1, 0], [1.4, 0.6, 0.7], BONE);
      var ch = child(hip, [0, 0.4, 0], (o.lean || 0) * k + droop * 0.5, 0, Math.sin(beat(t) * Math.PI + o.ph) * 0.08 * k);
      pen.part(ch, 'box', [0, 1.1, -0.1], [0.34, 2.4, 0.34], BONE);
      for (var r = 0; r < 3; r++) {
        if (near) {
          pen.part(ch, 'box', [0, 1.05 + r * 0.5, 0.42], [1.5 + r * 0.16, 0.24, 0.16], BONE);
          pen.part(ch, 'box', [0.84 + r * 0.07, 1.05 + r * 0.5, 0.1], [0.16, 0.24, 0.8], BONE);
          pen.part(ch, 'box', [-0.84 - r * 0.07, 1.05 + r * 0.5, 0.1], [0.16, 0.24, 0.8], BONE);
        } else pen.part(ch, 'box', [0, 1.05 + r * 0.5, 0.1], [1.7, 0.24, 0.8], BONE);
      }
      pen.part(ch, 'box', [0, 2.4, 0], [2.3, 0.3, 0.4], BONE);
      pen.part(ch, 'box', [0, 2.2, 0.5], [0.9, 0.5, 0.3], [RED, PINK, GOLD, CYAN][o.i % 4]);
      // the head, in a topper with a ribbon of the krewe's
      var h = child(ch, [0, 2.7, 0.1], droop * 0.5 - (o.up || 0) * k + Math.sin(beat(t) * Math.PI * 2 + o.ph) * 0.12 * k, (o.look || 0) + Math.sin(t * 0.9 + o.ph) * 0.2, 0);
      pen.part(h, 'rbox', [0, 0.72, 0.05], [1.5, 1.25, 1.4], BONE);
      pen.part(h, 'box', [0, 0.02 - b * 0.12 * k, 0.24], [1.0, 0.4, 0.96], BONE);
      for (s = -1; s <= 1; s += 2) pen.part(h, 'box', [s * 0.36, 0.78, 0.76], [0.4, 0.44, 0.08], k > 0.3 ? '#ff5ab0' : '#1c1030', k > 0.3 ? { m: 'neon' } : null);
      if (near) pen.part(h, 'box', [0, 0.18, 0.76], [0.8, 0.16, 0.06], '#1c1030');
      var tip = Math.abs(Math.sin(beat(t) * Math.PI / 2 + o.i)) * 0.5 * k;
      var hat = child(h, [0, 1.36 + tip, 0], 0, 0, 0.1);
      pen.part(hat, 'cyl', [0, 0, 0], [2.2, 0.14, 2.2], HATC);
      pen.part(hat, 'cyl', [0, 0.75, 0], [1.4, 1.4, 1.4], HATC);
      pen.part(hat, 'cyl', [0, 0.3, 0], [1.46, 0.4, 1.46], KREWE[o.i % 3]);
      return { chest: ch, head: h, hip: hip };
    }
    function boneArm(pen, ch, s, sw, out, bend) {
      var a = child(ch, [s * 1.15, 2.3, 0], sw, 0, s * out);
      bone(pen, a, 0, -1.2, 0.28);
      var g = child(a, [0, -1.2, 0], bend, 0, 0);
      bone(pen, g, 0, -1.1, 0.24);
      pen.part(g, 'box', [0, -1.35, 0], [0.42, 0.5, 0.42], WHITE);
      return g;
    }
    function hornFlash(pen, f, p, t, k, c) {
      // light out of a bell: a disc in it, and a beam while it is blowing
      if (k < 0.2) return;
      var on = Math.sin(beat(t) * Math.PI * 2) > -0.2;
      if (on) pen.part(f, 'cyl', [p[0], p[1], p[2]], [p[3], 0.1, p[3]], c, { rx: p[4] || Math.PI / 2, m: 'neon' });
    }
    var PLAYERS = [
      function (pen, s, t, k) {                 // the sousaphone, wound round him
        var c = child(s.chest, [0, 1.6, 0], 0, 0, 0);
        pen.part(c, 'torus', [0, 0.2, 0.1], [4.2, 1.7, 4.2], GOLD, { rz: 0.9, rx: 0.2, m: 'metal' });
        pen.part(c, 'cyl', [1.3, 2.4, -0.4], [0.7, 2.6, 0.7], GOLD, { rz: -0.1, m: 'metal' });
        var bl = child(c, [1.4, 3.8, 0.3], 1.2 + Math.sin(beat(t) * Math.PI) * 0.1 * k, 0, 0);
        pen.part(bl, 'trumpet', [0, 0.4, 0], [4.6, 3.0, 4.6], GOLD, { m: 'metal' });
        pen.part(bl, 'cyl', [0, 1.9, 0], [3.6, 0.1, 3.6], k > 0.2 && Math.sin(beat(t) * Math.PI * 2) > 0 ? '#ffe86a' : '#5a3410', k > 0.2 ? { m: 'neon' } : null);
        boneArm(pen, s.chest, 1, -1.0, 0.1, -1.3); boneArm(pen, s.chest, -1, -1.0, 0.1, -1.5);
      },
      function (pen, s, t, k) {                 // the trombone, and its slide
        var sl = (0.5 + 0.5 * Math.sin(beat(t) * Math.PI)) * 2.0 * k;
        var c = child(s.head, [0, 0.1, 0.8], -0.25 * k + 0.5 * (1 - k), 0, 0);
        pen.part(c, 'cyl', [-0.2, 0, 2.0], [0.26, 4.4, 0.26], GOLD, { rx: Math.PI / 2, m: 'metal' });
        pen.part(c, 'box', [0.3, 0, 2.6 + sl], [0.18, 0.18, 4.4], '#fff0b0', { m: 'metal' });
        pen.part(c, 'box', [0.05, 0, 4.8 + sl], [0.7, 0.2, 0.2], '#fff0b0', { m: 'metal' });
        pen.part(c, 'cone', [-0.4, 0.3, 4.6], [2.5, 2.2, 2.5], GOLD, { rx: -Math.PI / 2, m: 'metal' });
        hornFlash(pen, c, [-0.4, 0.3, 5.7, 2.0], t, k, '#ffe86a');
        boneArm(pen, s.chest, 1, -1.5, 0.05, -0.5); boneArm(pen, s.chest, -1, -1.55 - sl * 0.05, 0.0, -0.3 + sl * 0.1);
      },
      function (pen, s, t, k) {                 // the bass drum on his front
        var c = child(s.chest, [0, 0.9, 2.3], 0, 0, 0), hit = Math.sin(beat(t) * Math.PI);
        pen.part(c, 'cyl', [0, 0, 0], [4.6, 2.2, 4.6], RED, { rz: Math.PI / 2 });
        for (var q = -1; q <= 1; q += 2) {
          pen.part(c, 'cyl', [q * 1.12, 0, 0], [4.3, 0.12, 4.3], '#fff4dc', { rz: Math.PI / 2 });
          pen.part(c, 'cyl', [q * 0.95, 0, 0], [4.9, 0.3, 4.9], GOLD, { rz: Math.PI / 2 });
        }
        for (q = -1; q <= 1; q += 2) {
          var g = boneArm(pen, s.chest, q, -0.9, 0.7 + (q * hit > 0 ? 0.5 : 0) * k, -0.6);
          pen.part(g, 'box', [-q * 0.5, -1.7, 0.2], [1.6, 0.2, 0.2], '#c89a62');
          pen.part(g, 'sph', [-q * 1.3, -1.7, 0.2], [0.8, 0.8, 0.8], WHITE);
        }
      },
      function (pen, s, t, k) {                 // the trumpet, up at the sky
        var c = child(s.head, [0, 0.1, 0.8], -0.55 * k + 0.6 * (1 - k), 0, 0);
        pen.part(c, 'cyl', [0, 0, 1.4], [0.3, 2.8, 0.3], GOLD, { rx: Math.PI / 2, m: 'metal' });
        pen.part(c, 'box', [0, -0.3, 1.3], [0.5, 0.5, 1.4], GOLD, { m: 'metal' });
        pen.part(c, 'cone', [0, 0, 3.2], [1.7, 1.6, 1.7], GOLD, { rx: -Math.PI / 2, m: 'metal' });
        hornFlash(pen, c, [0, 0, 4.05, 1.4], t + 0.12, k, '#ffe86a');
        boneArm(pen, s.chest, 1, -1.6, 0.0, -1.0); boneArm(pen, s.chest, -1, -1.6, 0.0, -1.0);
      },
      function (pen, s, t, k) {                 // the clarinet
        var c = child(s.head, [0, 0.05, 0.7], 0.75 - 0.9 * k + Math.sin(beat(t) * Math.PI) * 0.15 * k, 0, 0);
        pen.part(c, 'cyl', [0, 0, 1.7], [0.3, 3.4, 0.3], '#1c1030', { rx: Math.PI / 2 });
        pen.part(c, 'cone', [0, 0, 3.6], [0.9, 0.9, 0.9], '#1c1030', { rx: -Math.PI / 2 });
        for (var q = 0; q < 5; q++) pen.part(c, 'box', [0, 0.18, 0.9 + q * 0.5], [0.2, 0.12, 0.2], '#c8d0dc', { m: 'metal' });
        boneArm(pen, s.chest, 1, -1.2, -0.1, -0.9); boneArm(pen, s.chest, -1, -1.0, -0.1, -0.7);
      },
      function (pen, s, t, k) {                 // the snare
        var c = child(s.hip, [0, 0.7, 1.5], 0.2, 0, 0);
        pen.part(c, 'cyl', [0, 0, 0], [2.5, 1.1, 2.5], CYAN);
        pen.part(c, 'cyl', [0, 0.6, 0], [2.7, 0.18, 2.7], WHITE);
        pen.part(c, 'cyl', [0, -0.56, 0], [2.7, 0.16, 2.7], GOLD);
        for (var q = -1; q <= 1; q += 2) {
          var g = boneArm(pen, s.chest, q, -0.6, 0.25, -1.0 - Math.max(0, Math.sin(beat(t) * Math.PI * 4 + (q > 0 ? 0 : Math.PI))) * 0.6 * k);
          pen.part(g, 'box', [-q * 0.2, -1.5, 0.8], [0.14, 0.14, 1.9], '#c89a62');
        }
      },
      function (pen, s, t, k) {                 // the banjo
        var c = child(s.chest, [0, 0.9, 0.9], 0, 0, 0.5);
        pen.part(c, 'cyl', [-0.4, 0, 0], [2.2, 0.5, 2.2], '#fff4dc', { rx: Math.PI / 2 });
        pen.part(c, 'torus', [-0.4, 0, 0], [2.5, 0.9, 2.5], GOLD, { rx: Math.PI / 2, m: 'metal' });
        pen.part(c, 'box', [2.0, 0, 0], [3.4, 0.4, 0.3], '#7a4e30');
        boneArm(pen, s.chest, 1, -0.9, 0.5, -0.9);
        boneArm(pen, s.chest, -1, -0.5, 0.15, -1.2 + Math.sin(beat(t) * Math.PI * 4) * 0.25 * k);
      },
      function (pen, s, t, k) {                 // the drum major: the baton
        var g = boneArm(pen, s.chest, 1, -0.6 - 1.9 * k, 0.3, -0.5 * k), sp = beat(t) * Math.PI;
        var up = k * Math.max(0, Math.sin(t * Math.PI / 4)) * 5.0;
        var hand = point(g, [0, -1.5, 0]);
        var bt = child(frame([hand[0], hand[1] + up, hand[2]], 0), [0, 0, 0], sp * (k > 0.1 ? 2 : 0.05), sp * 0.3, 0);
        pen.part(bt, 'cyl', [0, 0, 0], [0.24, 4.6, 0.24], '#e8f0ff', { m: 'metal' });
        pen.part(bt, 'sph', [0, 2.4, 0], [0.9, 0.9, 0.9], GOLD, { m: 'metal' });
        pen.part(bt, 'sph', [0, -2.4, 0], [0.6, 0.6, 0.6], PINK, { m: 'neon' });
        if (k > 0.3) pen.part(bt, 'sparkle', [0, 2.4, 0.4], [2.2, 2.2, 0.1], '#ffffff', { m: 'neon' });
        boneArm(pen, s.chest, -1, 0.3, 0.7, -1.4);
        pen.part(s.chest, 'box', [0, 1.6, 0.58], [2.2, 0.36, 0.1], GOLD, { rz: 0.7 });
      }
    ];
    Rigs.register('parade_band', function (spec) {
      var men = spec.men || [], st = { k: 0.0 };
      return {
        radius: 40,
        event: function (kind) {
          if (kind === 'lure') show.lure = Rigs.clock();
          if (kind === 'wave') show.wave = Rigs.clock();
          if (kind === 'cleared') show.clear = Rigs.clock();
        },
        update: function (dt, t, ctx) {
          var on = playing(t) || (ctx && ctx.wave && ctx.wave().lure);
          st.k = approach(st.k, on ? 1 : 0, on ? 2.4 : 1.6, dt);
          show.on = st.k;
        },
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw), k = st.k;
          // a bar of a tune in their sleep, every so often
          var doze = (t % 21) < 4 ? 0.28 : 0.0, kk = Math.max(k, doze);
          for (var i = 0; i < men.length; i++) {
            var lift = 2.2 * smooth(clamp(k * 1.5 - i * 0.05, 0, 1));
            var g = child(f, [-men[i][1], 0.6, men[i][0]], 0, 0, 0);
            pen.part(g, 'cyl', [0, lift / 2, 0], [0.7, lift + 0.1, 0.7], '#c8d0dc', { m: 'metal' });
            pen.part(g, 'cyl', [0, lift, 0], [3.0, 0.24, 3.0], k > 0.2 ? KREWE[(i + Math.floor(beat(t))) % 3] : '#8a7ab0', k > 0.2 ? { m: 'neon' } : null);
            var body = child(g, [0, lift + 0.1, 0], 0, (i > 4 ? 0 : (men[i][1] > 1 ? 0.2 : men[i][1] < -1 ? -0.2 : 0)), 0, 1.06);
            var s = skeleton(pen, body, t, kk, { ph: i * 0.8, i: i, lean: -0.1, up: i === 3 ? 0.3 : 0.12 });
            PLAYERS[i % 8](pen, s, t, kk);
          }
          // the lamps in the sunburst run round it
          if (k > 0.05) {
            for (i = 0; i < 9; i++) {
              var a = (i - 4) / 4 * 1.42, on = (i + Math.floor(t * 8)) % 3 === 0;
              pen.part(f, 'sph', [-Math.sin(a) * 15.8, 1.4 + Math.cos(a) * 15.8, -8.8], [1.2, 1.2, 1.2], on ? '#fff0b0' : '#a07020', on ? { m: 'neon' } : null);
            }
          }
        }
      };
    });

    Rigs.register('parade_crank', function (spec) {
      return {
        radius: 5,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 120) return;
          var f = child(frame(spec.p, spec.yaw), [0, 0, 0], playing(t) ? t * 9 : Math.sin(t * 0.8) * 0.12 + 0.6, 0, 0);
          pen.part(f, 'cyl', [0.4, 0, 0], [0.4, 1.0, 0.4], IRON, { rz: Math.PI / 2 });
          pen.part(f, 'box', [0.9, 0.8, 0], [0.26, 2.0, 0.34], IRON);
          pen.part(f, 'cyl', [1.5, 1.6, 0], [0.5, 1.2, 0.5], RED, { rz: Math.PI / 2 });
        }
      };
    });

    // ------------------------------------------------------- the dance floor
    /* Glass over lights, eight by eight: slow washes of colour, a ring off
       every beat while the band plays, and a flash where anybody falls. */
    Rigs.register('parade_floor', function (spec) {
      var tiles = spec.tiles, C = ['#c03ad8', '#3a5ae8', '#e83a8a', '#2ac0a0', '#e8a02a', '#7a3af0'].map(rgb);
      var hits = [];
      return {
        radius: 50,
        event: function (kind, msg) {
          if (kind === 'kill' && msg && msg.pos && Math.abs(msg.pos[0] - spec.p[0]) < 28 && Math.abs(msg.pos[2] - spec.p[2]) < 28) {
            hits.push([msg.pos[0] - spec.p[0], msg.pos[2] - spec.p[2], Rigs.clock()]);
            if (hits.length > 6) hits.shift();
          }
        },
        draw: function (pen, t) {
          if (pen.away(spec.p) > 420) return;
          var go = show.on, b = beat(t), fr = b - Math.floor(b), n = Math.floor(b), r = pen.r;
          for (var i = 0; i < tiles.length; i++) {
            var q = tiles[i], x = q[0], z = q[1], d = Math.hypot(x, z) / 6;
            var idle = 0.34 + 0.26 * Math.sin(t * 0.8 + x * 0.11 - z * 0.07);
            var ring = Math.max(0, 1 - Math.abs(d - fr * 6.5) * 0.9), chk = ((q[2] + q[3] + n) % 2) ? 0.95 : 0.2;
            var lit = idle * (1 - go) + (chk * 0.6 + ring * 0.8) * go;
            for (var h = 0; h < hits.length; h++) {
              var age = t - hits[h][2];
              if (age < 1.2) lit += Math.max(0, 1 - Math.abs(Math.hypot(x - hits[h][0], z - hits[h][1]) - age * 24) * 0.16) * (1 - age / 1.2);
            }
            var c = C[(q[2] * 2 + q[3] * 3 + (go > 0.5 ? n : Math.floor(t * 0.12))) % 6];
            lit = clamp(lit, 0.12, 1.05);
            r.pushRaw('box', spec.p[0] + x, spec.p[1], spec.p[2] + z, 0, 0, 0, 5.4, 0.1, 5.4, [c[0] * lit, c[1] * lit, c[2] * lit], 1, 0, 2, 0, null);
          }
          pen.count += tiles.length;
        }
      };
    });

    // ----------------------------------------------------- light and flame
    /* Every torch, candle and gas flame in the place. */
    Rigs.register('parade_flames', function (spec) {
      var pts = spec.points, sz = spec.sizes || [];
      return {
        radius: spec.r || 60,
        draw: function (pen, t) {
          for (var i = 0; i < pts.length; i++) {
            var p = pts[i], d = pen.away(p);
            if (d > 260) continue;
            var s = sz[i] || 1, a = Math.sin(t * 11 + i * 2.3) * 0.16, b = Math.sin(t * 17 + i) * 0.12;
            var f = frame(p, 0);
            pen.part(f, 'teardrop', [a * 0.3 * s, (1.0 + b) * s, b * 0.3 * s], [1.2 * s, (2.4 + a * 2) * s, 1.2 * s], '#ff7a1e', { m: 'neon', rz: a, rx: b });
            pen.part(f, 'teardrop', [a * 0.2 * s, 0.75 * s, 0], [0.7 * s, (1.5 + b) * s, 0.7 * s], '#ffd23a', { m: 'neon' });
            if (d < 90) {
              for (var k = 0; k < 2; k++) {
                var u = (t * 0.9 + k * 0.5 + i * 0.37) % 1;
                pen.part(f, 'box', [Math.sin(t * 3 + i + k * 2) * 0.5 * s, (2 + u * 4) * s, Math.cos(t * 2.3 + i * 2) * 0.4 * s], [0.16, 0.16, 0.16], '#ffb03a', { a: 1 - u, m: 'neon' });
              }
            }
          }
        }
      };
    });

    /* The gas lamps: a soft halo round each, and moths that ought to be in bed. */
    Rigs.register('parade_lamps', function (spec) {
      var pts = spec.points;
      return {
        radius: spec.r || 60,
        draw: function (pen, t) {
          for (var i = 0; i < pts.length; i++) {
            var p = pts[i], d = pen.away(p);
            if (d > 240) continue;
            var f = frame(p, 0), fl = 1 + Math.sin(t * 9 + i * 3) * 0.03;
            pen.part(f, 'sph', [0, 0, 0], [3.9 * fl, 3.9 * fl, 3.9 * fl], '#ffcf7a', { a: 0.13, m: 'neon' });
            if (d > 70) continue;
            for (var k = 0; k < 3; k++) {
              var a = t * (2.1 + k * 0.7) + i * 1.7 + k * 2.1, r = 1.7 + Math.sin(t * 1.9 + k + i) * 0.7;
              var m = child(f, [Math.cos(a) * r, Math.sin(t * 2.7 + k * 1.9 + i) * 0.9, Math.sin(a) * r], 0, -a, 0);
              var fw = Math.sin(t * 24 + k) * 0.7;
              pen.part(m, 'box', [0.16, 0, 0], [0.34, 0.03, 0.24], '#e8dcc0', { rz: fw });
              pen.part(m, 'box', [-0.16, 0, 0], [0.34, 0.03, 0.24], '#e8dcc0', { rz: -fw });
            }
          }
        }
      };
    });

    /* Beads: thrown at every tree, lamp and rail, and still swinging. */
    var BEADC = ['#a050ff', '#2fe070', '#ffd23a', '#ff4ab0', '#4ad8ff'];
    Rigs.register('parade_beads', function (spec) {
      var L = spec.strings_path;
      return {
        radius: spec.r || 60,
        draw: function (pen, t) {
          for (var i = 0; i < L.length; i++) {
            var p = L[i], len = spec.lens[i], c = BEADC[spec.cols[i] % 5], d = pen.away(p);
            if (d > 150) continue;
            var sw = Math.sin(t * 1.3 + i * 1.7) * 0.12, sz = Math.cos(t * 1.1 + i) * 0.08;
            if (d > 44) {
              pen.part(child(frame(p, 0), [0, 0, 0], sz, 0, sw), 'box', [0, -len / 2, 0], [0.34, len, 0.34], c);
              continue;
            }
            var f = child(frame(p, i), [0, 0, 0], sz, 0, sw), n = Math.max(4, Math.round(len / 1.1));
            for (var k = 0; k < n; k++) {
              var u = (k + 0.5) / n, w = Math.sin(u * Math.PI) * 0.62;
              pen.part(f, 'sph', [w, -u * len, 0], [0.5, 0.5, 0.5], c, { m: 'metal' });
              pen.part(f, 'sph', [-w, -u * len, 0], [0.5, 0.5, 0.5], c, { m: 'metal' });
            }
            pen.part(f, 'doubloon', [0, -len - 0.4, 0], [1.1, 1.1, 0.16], GOLD, { m: 'metal' });
          }
        }
      };
    });

    /* Paper lanterns on their strings. */
    Rigs.register('parade_paper', function (spec) {
      var pts = spec.points, C = ['#ff8a5a', '#ff5ab0', '#ffd25a', '#6ae0c0', '#a88aff', '#ff6a6a'];
      return {
        radius: spec.r || 60,
        draw: function (pen, t) {
          for (var i = 0; i < pts.length; i++) {
            var p = pts[i], d = pen.away(p);
            if (d > 260) continue;
            var f = child(frame(p, i), [0, 0, 0], Math.sin(t * 1.1 + i) * 0.09, 0, Math.sin(t * 0.9 + i * 2) * 0.09);
            pen.part(f, 'box', [0, -0.9, 0], [0.1, 1.8, 0.1], IRON);
            pen.part(f, 'sph', [0, -3.0, 0], [2.7, 2.6, 2.7], C[i % 6], { m: 'neon' });
            if (d < 120) {
              pen.part(f, 'cyl', [0, -1.7, 0], [1.2, 0.3, 1.2], IRON);
              pen.part(f, 'cyl', [0, -4.3, 0], [1.2, 0.3, 1.2], IRON);
              pen.part(f, 'box', [0, -5.1, 0], [0.3, 1.4, 0.3], GOLD);
            }
          }
        }
      };
    });

    // -------------------------------------------------------- Madame Zizi's
    /* Masks on every wall, and every one of them watching whoever is
       nearest.  Now and then one blinks. */
    var MASKC = ['#ff4ab0', '#ffc83a', '#2fd87a', '#8a5aff', '#4ad8ff', '#ffffff', '#ff7a3a', '#1c1830'];
    Rigs.register('parade_masks', function (spec) {
      var pts = spec.points, sides = spec.sides, TURN = [Math.PI / 2, -Math.PI / 2, Math.PI, 0];
      return {
        radius: 40,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 90) return;
          var e = pen.eye || spec.p;
          for (var i = 0; i < pts.length; i++) {
            var p = pts[i], c = MASKC[(i * 3) % 8], c2 = MASKC[(i * 5 + 2) % 8];
            var f = child(frame(p, TURN[sides[i]]), [0, 0, 0], 0, 0, Math.sin(i * 7.7) * 0.10);
            var v = Rigs.local(f, [e[0] - p[0], e[1] - p[1], e[2] - p[2]]), m = Math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2]) || 1;
            var dx = clamp(v[0] / m * 0.34, -0.26, 0.26), dy = clamp(v[1] / m * 0.3, -0.16, 0.16);
            var kind = i % 4, blink = ((t + i * 1.37) % 6.1) < 0.16;
            if (kind === 3) {             // a long-nosed one
              pen.part(f, 'rbox', [0, 0, 0.12], [2.2, 2.7, 0.5], c);
              pen.part(f, 'cone', [0, -0.3, 1.1], [0.7, 2.2, 0.7], c2, { rx: Math.PI / 2 + 0.24 });
            } else {
              pen.part(f, 'mask', [0, 0, 0.16], [3.2, 1.9, 0.44], c);
              for (var k = 0; k < (kind === 1 ? 5 : 3); k++) {
                var a = (k - (kind === 1 ? 2 : 1)) * 0.42;
                pen.part(child(f, [Math.sin(a) * 0.9, 0.7, 0.02], 0, 0, -a), 'feather', [0, 1.1, 0], [0.66, 2.3, 0.12], k % 2 ? c2 : c);
              }
              if (kind === 2) pen.part(f, 'gem', [0, 0.62, 0.42], [0.5, 0.5, 0.4], c2, { m: 'neon' });
            }
            for (var s = -1; s <= 1; s += 2) {
              pen.part(f, 'sph', [s * 0.62, 0.04, 0.32], [0.86, 0.62, 0.3], '#1c1030');
              if (!blink) {
                pen.part(f, 'sph', [s * 0.62, 0.04, 0.38], [0.72, 0.5, 0.3], '#fffbe8', { m: 'neon' });
                pen.part(f, 'sph', [s * 0.62 + dx, 0.04 + dy, 0.5], [0.3, 0.32, 0.2], '#1c1030');
              }
            }
          }
        }
      };
    });

    // ---------------------------------------------------------- the hotel
    Rigs.register('parade_fountain', function (spec) {
      var R = spec.r || 5, base = spec.base;
      return {
        radius: 14,
        draw: function (pen, t) {
          var d = pen.away(spec.p);
          if (d > 220) return;
          var n = d > 90 ? 18 : 44, H = 5.2 + Math.sin(t * 0.7) * 1.2 + (playing(t) ? 3 * Math.abs(Math.sin(t * Math.PI)) : 0);
          for (var i = 0; i < n; i++) {
            var u = (t * 0.62 + i / n * 3) % 1, a = i * 2.39996, r = u * R * (0.65 + (i % 3) * 0.17);
            var y = spec.p[1] + H * 4 * u * (0.62 - u);
            if (y < base) continue;
            pen.part(frame([spec.p[0] + Math.cos(a) * r, y, spec.p[2] + Math.sin(a) * r], 0), 'sph', [0, 0, 0], [0.42, 0.62, 0.42], i % 4 ? '#9af0ff' : '#ffffff', { a: 0.85, m: 'neon' });
          }
          for (i = 0; i < 4; i++) {
            var q = (t * 0.5 + i / 4) % 1;
            pen.part(frame([spec.p[0] + Math.cos(i * 1.9) * 3.4, base + 0.06, spec.p[2] + Math.sin(i * 1.9) * 3.4], 0), 'torus', [0, 0, 0], [q * 4 + 0.4, 0.3, q * 4 + 0.4], '#d8fbff', { a: 0.6 * (1 - q), m: 'neon' });
          }
        }
      };
    });

    /* A neon sign in letters, one of them on its way out. */
    Rigs.register('parade_sign', function (spec) {
      var text = spec.text || '', W = spec.w || 40, H = spec.h || 4, n = text.length, bad = Math.floor(n * 0.62);
      while (text.charAt(bad) === ' ') bad++;
      return {
        radius: W / 2 + 10,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 420) return;
          var f = frame(spec.p, spec.yaw), step = W / n;
          for (var i = 0; i < n; i++) {
            var ch = text.charAt(i);
            if (ch === ' ') continue;
            var on = i !== bad || (Math.sin(t * 31) + Math.sin(t * 13.7)) > -0.4, wash = 0.5 + 0.5 * Math.sin(t * 2.4 - i * 0.5);
            var c = on ? (wash > 0.5 ? spec.colour : (spec.edge || '#ffffff')) : '#4a2a4a';
            pen.part(f, 'box', [(i + 0.5) * step - W / 2, 0, 0], [step * 0.98, H, 0.24], c, { m: on ? 'neon' : '', dec: 'parade_cut_' + ch });
          }
          for (var s = -1; s <= 1; s += 2) {
            for (var k = 0; k < 26; k++) {
              var o = (k + Math.floor(t * 5) * s) % 3 === 0;
              pen.part(f, 'box', [(k + 0.5) * W / 26 - W / 2, s * (H / 2 + 0.5), 0.05], [0.5, 0.5, 0.3], o ? '#ffe08a' : '#6a4a2a', o ? { m: 'neon' } : null);
            }
          }
        }
      };
    });

    // ----------------------------------------------------- the Blue Crawfish
    /* Up on the club's roof in neon tube: he raises his horn, blows, and the
       notes come out of it one after another. */
    Rigs.register('parade_crawfish', function (spec) {
      var B = '#3ab8ff', H = '#ff8a3a';
      return {
        radius: 24, blocks: true,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 420) return;
          var f = child(frame(spec.p, spec.yaw), [0, 6.2, 0], 0, 0, Math.sin(t * (playing(t) ? Math.PI * 2 : 1.4)) * 0.06, 1.25), N = { m: 'neon' }, k, s;
          pen.part(f, 'box', [0, -4.9, 0.2], [13, 0.7, 3.0], IRON);
          for (k = 0; k < 5; k++) pen.part(f, 'box', [-0.4 + k * 0.35, 1.0 - k * 1.05, 0], [3.4 - k * 0.32, 0.86, 1.4], k % 2 ? '#2a8af0' : B, N);
          for (k = -1; k <= 1; k++) pen.part(f, 'box', [1.7 + k * 1.0, -4.3, 0], [0.9, 1.3, 0.8], B, { m: 'neon', rz: -k * 0.4 });
          pen.part(f, 'box', [-0.6, 2.6, 0], [2.8, 2.4, 1.6], B, N);
          for (s = -1; s <= 1; s += 2) {
            pen.part(f, 'box', [-1.5, 3.9, s * 0.5], [0.3, 0.9, 0.3], B, N);
            pen.part(f, 'box', [-1.6, 4.5, s * 0.5], [0.7, 0.7, 0.6], WHITE, N);
            pen.part(child(f, [-0.6, 3.6, s * 0.4], 0, 0, 0.7 + Math.sin(t * 2 + s) * 0.12), 'box', [0, 2.2, 0], [0.16, 4.4, 0.16], '#8ae0ff', N);
          }
          var lift = 0.5 + 0.5 * Math.sin(t * 1.1), a = child(f, [-1.6, 1.8, 0.6], 0, 0, 0.9 + lift * 0.5);
          pen.part(a, 'box', [0, 1.2, 0], [0.6, 2.6, 0.6], B, N);
          pen.part(a, 'box', [-0.5, 3.0, 0], [0.8, 1.8, 0.8], '#6ad0ff', N);
          pen.part(a, 'box', [0.6, 2.9, 0], [0.7, 1.5, 0.7], '#6ad0ff', N);
          var c2 = child(f, [0.9, 1.6, -0.2], 0, 0, -1.0 + Math.sin(t * 3) * 0.2);
          pen.part(c2, 'box', [0, 1.4, 0], [0.6, 2.8, 0.6], B, N);
          pen.part(c2, 'box', [-0.4, 3.3, 0], [0.8, 1.8, 0.8], '#6ad0ff', N);
          pen.part(c2, 'box', [0.7, 3.1, 0], [0.7, 1.5, 0.7], '#6ad0ff', N);
          var g = child(f, [-2.2, 2.4, 0.4], 0, 0, 0.12 + lift * 0.3);
          pen.part(g, 'box', [-1.8, 0, 0], [3.8, 0.4, 0.4], H, N);
          pen.part(g, 'box', [-1.6, -0.5, 0], [1.6, 0.4, 0.4], H, N);
          pen.part(g, 'box', [-4.0, 0, 0], [0.9, 1.3, 0.9], H, N);
          pen.part(g, 'box', [-4.7, 0, 0], [0.6, 2.1, 1.2], '#ffc07a', N);
          for (k = 0; k < 4; k++) {
            var u = (t * 0.4 + k / 4) % 1, n = child(f, [-7.4 - u * 5, 2.8 + u * 5 + Math.sin(u * 9 + k) * 0.5, 0.4], 0, 0, Math.sin(t * 3 + k) * 0.2);
            var col = ['#ff5ab0', '#ffe06a', '#7affb0', '#c08aff'][k];
            pen.part(n, 'box', [0, 0, 0], [0.9, 0.7, 0.3], col, { a: 1 - u * u, m: 'neon' });
            pen.part(n, 'box', [0.36, 0.9, 0], [0.16, 1.7, 0.2], col, { a: 1 - u * u, m: 'neon' });
            pen.part(n, 'box', [0.66, 1.6, 0], [0.6, 0.3, 0.2], col, { a: 1 - u * u, m: 'neon' });
          }
        }
      };
    });

    /* Stage lights: beams that wander off the singer and are called back. */
    Rigs.register('parade_spots', function (spec) {
      var aims = spec.aims_path, C = ['#ff7ad0', '#7ad8ff', '#ffe08a'];
      return {
        radius: 40,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 130) return;
          for (var i = 0; i < aims.length; i++) {
            var a = aims[i], from = [spec.p[0] + (i - 1) * 6, spec.p[1], spec.p[2]];
            var to = [a[0] + Math.sin(t * 0.7 + i * 2) * 5, a[1], a[2] + Math.cos(t * 0.5 + i) * 2.4];
            pen.part(frame(from, 0), 'cyl', [0, 0.3, 0], [1.5, 1.8, 1.5], IRON);
            pen.part(frame(from, 0), 'box', [0, 1.6, 0], [0.3, 1.4, 0.3], IRON);
            pen.rod(from, to, 2.6, C[i], { a: 0.10, m: 'neon' });
            pen.rod(from, to, 1.2, C[i], { a: 0.12, m: 'neon' });
            pen.part(frame([to[0], a[1] + 0.12, to[2]], 0), 'cyl', [0, 0, 0], [5.4, 0.06, 5.4], C[i], { a: 0.34, m: 'neon' });
          }
        }
      };
    });

    // --------------------------------------------------------- lost property
    Rigs.register('parade_lost_balloon', function (spec) {
      var top = spec.top;
      return {
        radius: 12,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 110) return;
          var x = spec.p[0] + Math.sin(t * 0.23) * 6, z = spec.p[2] + Math.cos(t * 0.19) * 3.4, y = top - 1.9 + Math.sin(t * 1.3) * 0.12;
          var f = frame([x, y, z], t * 0.2);
          pen.part(f, 'balloon', [0, 0, 0], [2.9, 3.5, 2.9], RED);
          pen.part(f, 'cone', [0, -1.9, 0], [0.5, 0.5, 0.5], RED);
          pen.part(f, 'box', [Math.sin(t) * 0.2, -4.4, 0], [0.08, 4.8, 0.08], WHITE);
          pen.part(f, 'box', [Math.sin(t) * 0.4, -7.0, 0], [1.5, 0.9, 0.1], '#fff4d0');
        }
      };
    });

    // ------------------------------------------------------------ Baby Cakes
    /* The belt: rings of cake going by, and a baby dropped in every one. */
    Rigs.register('parade_belt', function (spec) {
      var x0 = spec.x0, x1 = spec.x1, SUG = [PURPLE, GREEN, GOLD];
      return {
        radius: 20,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 110) return;
          var L = x1 - x0, y = spec.p[1], z = spec.p[2], mid = spec.p[0], n = 6;
          for (var i = 0; i < n; i++) {
            var x = x0 + ((t * 1.7 + i * L / n) % L), f = frame([x, y, z], 0), past = x > mid;
            pen.part(f, 'torus', [0, 0.55, 0], [3.0, 2.6, 3.0], '#e0a458');
            if (past) for (var k = 0; k < 6; k++) pen.part(f, 'box', [Math.cos(k * TAU / 6) * 1.05, 0.98, Math.sin(k * TAU / 6) * 1.05], [0.9, 0.14, 0.7], SUG[k % 3], { ry: -k * TAU / 6 });
            if (past) {
              pen.part(f, 'sph', [0, 0.7, 0], [0.7, 0.8, 0.6], '#ff9ab4');
              pen.part(f, 'sph', [0, 1.3, 0], [0.62, 0.62, 0.6], '#ffb4c8');
            }
            var near = x - mid;
            if (near < 0 && near > -1.7) {
              var u = 1 + near / 1.7;
              pen.part(frame([mid, y + 5.0 - u * u * 4.2, z], 0), 'sph', [0, 0, 0], [0.7, 0.8, 0.6], '#ff9ab4', { rz: u * 5 });
              pen.part(frame([mid, y + 5.6 - u * u * 4.2, z], 0), 'sph', [0, 0, 0], [0.62, 0.62, 0.6], '#ffb4c8');
            }
          }
          for (i = 0; i < 14; i++) pen.part(frame([x0 + ((t * 1.7 + i * L / 14) % L), y + 0.02, z], 0), 'box', [0, 0, 0], [0.24, 0.08, 4.3], '#5a5478');
        }
      };
    });
    Rigs.register('parade_whisk', function (spec) {
      var top = spec.top;
      return {
        radius: 14,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 110) return;
          var f = child(frame([spec.p[0] + Math.cos(t * 2.4) * 0.9, spec.p[1], spec.p[2] + Math.sin(t * 2.4) * 0.9], 0), [0, 0, 0], 0, t * 9, 0);
          pen.part(f, 'cyl', [0, (top - spec.p[1]) / 2, 0], [0.5, top - spec.p[1] - 1.6, 0.5], '#c8d0dc', { m: 'metal' });
          for (var k = 0; k < 3; k++) {
            pen.part(f, 'torus', [0, 0.9, 0], [2.4, 0.5, 4.2], '#e8f0f8', { rx: Math.PI / 2, ry: k * Math.PI / 3, m: 'metal' });
          }
        }
      };
    });
    Rigs.register('parade_steam', function (spec) {
      return {
        radius: 10,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 150) return;
          for (var i = 0; i < 6; i++) {
            var u = (t * 0.28 + i / 6) % 1, s = 0.7 + u * 2.4;
            pen.part(frame([spec.p[0] + Math.sin(t * 0.9 + i * 2) * u * 1.6, spec.p[1] + u * 7, spec.p[2] + Math.cos(t * 0.7 + i) * u * 1.2], 0), 'sph', [0, 0, 0], [s, s, s], '#f6eeff', { a: 0.34 * (1 - u) });
          }
        }
      };
    });

    // ------------------------------------------------------ the Bead Exchange
    /* Beads by the ton: three falls of them out of the hoppers, bouncing. */
    Rigs.register('parade_beadfall', function (spec) {
      var H = spec.heads, low = spec.low, cols = spec.cols || [0, 1, 2];
      return {
        radius: 24,
        draw: function (pen, t) {
          var d = pen.away(spec.p);
          if (d > 140) return;
          var n = d > 60 ? 16 : 34;
          for (var h = 0; h < H.length; h++) {
            var p = H[h], c = BEADC[cols[h]];
            for (var i = 0; i < n; i++) {
              var u = (t * 1.15 + i / n * 2 + h * 0.3) % 1, a = i * 2.4, w = 0.5 + u * 0.7;
              var y = p[1] - u * u * (p[1] - low);
              pen.part(frame([p[0] + Math.cos(a) * w, y, p[2] + Math.sin(a) * w], 0), 'sph', [0, 0, 0], [0.62, 0.62, 0.62], c, { m: 'metal' });
            }
            for (i = 0; i < 9; i++) {
              var q = (t * 1.4 + i / 9) % 1, b = i * 2.1 + h;
              pen.part(frame([p[0] + Math.cos(b) * q * 4, low + 4 * q * (1 - q) * 2.6 - q * 1.4, p[2] + Math.sin(b) * q * 4], 0), 'sph', [0, 0, 0], [0.5, 0.5, 0.5], c, { m: 'metal' });
            }
          }
        }
      };
    });

    // ----------------------------------------------------- the confetti works
    /* The great drum: ribs and blades, going round, and the stuff coming off
       it like snow in every colour. */
    var CONF = ['#ff5ab0', '#ffc83a', '#3ae08a', '#8a5aff', '#4ad8ff', '#ff7a3a', '#fff0fa'];
    Rigs.register('parade_drum', function (spec) {
      var R = spec.r || 8, W = spec.w || 15;
      return {
        radius: 30,
        draw: function (pen, t) {
          var d = pen.away(spec.p);
          if (d > 170) return;
          var sp = t * (playing(t) ? 1.7 : 0.8), f = frame(spec.p, spec.yaw), k;
          for (k = 0; k < 16; k++) {
            var a = sp + k / 16 * TAU;
            var g = child(f, [0, 0, 0], 0, 0, a);
            pen.part(g, 'box', [0, R - 0.7, 0], [2 * R * Math.sin(Math.PI / 16) + 0.2, 1.1, W - 1], CONF[k % 7]);
            if (k % 2 === 0) pen.part(g, 'box', [0, R + 0.2, 0], [0.5, 1.2, W - 2], '#e8f0f8', { m: 'metal' });
          }
          for (var s = -1; s <= 1; s += 2) {
            pen.part(f, 'cyl', [0, 0, s * (W / 2 - 0.2)], [R * 1.5, 0.5, R * 1.5], IRON, { rx: Math.PI / 2 });
            pen.part(f, 'torus', [0, 0, s * (W / 2 - 0.3)], [R * 2.06, 2.2, R * 2.06], GOLD, { rx: Math.PI / 2, m: 'metal' });
            for (k = 0; k < 4; k++) pen.part(child(f, [0, 0, s * (W / 2 + 0.2)], 0, 0, sp + k * Math.PI / 4), 'box', [0, 0, 0], [R * 1.94, 0.8, 0.4], '#c8d0dc', { m: 'metal' });
            pen.part(f, 'cyl', [0, 0, s * (W / 2 + 1.6)], [2.4, 3.4, 2.4], '#8a93a8', { rx: Math.PI / 2, m: 'metal' });
          }
          var n = d > 80 ? 24 : 64;
          for (k = 0; k < n; k++) {
            var u = (t * 0.34 + k / n * 3) % 1, h1 = hash(k), h2 = hash(k + 50);
            pen.part(frame([spec.p[0] + R + 1 + u * (4 + h1 * 9) + Math.sin(t * 2 + k) * 0.6, spec.p[1] + 5 - u * (spec.p[1] + 3.6), spec.p[2] + (h2 - 0.5) * W * 1.1], t * 3 + k), 'box',
                     [0, 0, 0], [0.62, 0.05, 0.42], CONF[k % 7], { rx: t * 4 + k });
          }
        }
      };
    });
    /* The silo's split seam, pouring. */
    Rigs.register('parade_split', function (spec) {
      var fall = spec.fall || 20;
      return {
        radius: 30,
        draw: function (pen, t) {
          var d = pen.away(spec.p);
          if (d > 260) return;
          var f = frame(spec.p, spec.yaw), n = d > 110 ? 34 : 90;
          for (var k = 0; k < n; k++) {
            var u = (t * 0.42 + k / n * 5) % 1, h1 = hash(k * 1.3), h2 = hash(k + 31);
            var out = 1 + u * (6 + h2 * 9), y = -u * u * fall * (0.8 + h1 * 0.2);
            pen.part(child(f, [(h1 - 0.5) * (3 + u * 9), y, out], t * 4 + k, k, 0), 'box', [0, 0, 0], [0.95, 0.08, 0.66], CONF[k % 7], u < 0.4 ? { m: 'neon' } : null);
          }
        }
      };
    });

    // ---------------------------------------------------- the flambeaux works
    Rigs.register('parade_jets', function (spec) {
      var n = spec.n || 4, step = spec.step || 3.5;
      return {
        radius: 16,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 140) return;
          var f = frame(spec.p, spec.yaw);
          for (var i = 0; i < n; i++) {
            var on = ((t * 0.55 + i * 0.23) % 1) < 0.62, x = (i - (n - 1) / 2) * step;
            var L = on ? 5.4 + Math.sin(t * 23 + i) * 0.7 : 0.7;
            for (var k = 0; k < 4; k++) {
              var u = (k + 0.5) / 4, w = 0.5 + u * 1.5 * (on ? 1 : 0.3);
              pen.part(f, 'sph', [x + Math.sin(t * 19 + k * 2 + i) * 0.14 * u, u * u * L * 0.25, u * L], [w, w, L / 3.0], k < 1 ? '#8ad8ff' : (k < 3 ? '#ffc23a' : '#ff6a1e'), { a: 0.95 - u * 0.35, m: 'neon' });
            }
          }
        }
      };
    });

    // -------------------------------------------------------- the streetcars
    /* Straps swinging, the poles sparking on the wire, a bell nobody rings. */
    Rigs.register('parade_trolley', function (spec, ctx) {
      var cars = spec.cars_path, wire = spec.wire || 17, st = { rung: -1 };
      return {
        radius: 80,
        update: function (dt, t, c) {
          var n = Math.floor(t / 19);
          if (n !== st.rung) {
            if (st.rung >= 0 && (c || ctx).sound && viewerNear(c || ctx, cars[0], 110)) (c || ctx).sound('ll_parade_trolley', cars[0], 0.7);
            st.rung = n;
          }
        },
        draw: function (pen, t) {
          for (var i = 0; i < cars.length; i++) {
            var p = cars[i];
            if (pen.away(p) > 260) continue;
            var f = frame(p, 0), sway = Math.sin(t * 1.2 + i) * 0.05;
            var a = [p[0] - 6, p[1], p[2]], b = [p[0] - 19, wire + 0.1, p[2] + sway * 6];
            pen.rod(a, b, 0.3, IRON);
            pen.part(frame(b, 0), 'cyl', [0, 0, 0], [0.8, 0.4, 0.8], GOLD, { rx: Math.PI / 2, m: 'metal' });
            var spark = Math.sin(t * 3.1 + i * 2) + Math.sin(t * 7.7) > 1.35;
            if (spark) for (var k = 0; k < 7; k++) {
              var u = (t * 2.2 + k / 7) % 1;
              pen.part(frame([b[0] + (hash(k) - 0.5) * 4 * u, b[1] - u * u * 6, b[2] + (hash(k + 9) - 0.5) * 4 * u], 0), 'box', [0, 0, 0], [0.24, 0.24, 0.24], k % 2 ? '#ffffff' : '#8ad8ff', { m: 'neon' });
            }
            if (pen.away(p) > 80) continue;
            for (var s = -1; s <= 1; s += 2) {
              for (var q = 0; q < 7; q++) {
                var g = child(f, [-15 + q * 5, -4.7, s * 2.4], Math.sin(t * 1.7 + q * 0.5 + i) * 0.16, 0, 0);
                pen.part(g, 'box', [0, -0.8, 0], [0.12, 1.5, 0.12], '#7a4e30');
                pen.part(g, 'torus', [0, -1.8, 0], [0.8, 0.5, 0.8], WHITE, { rx: Math.PI / 2 });
              }
            }
          }
        }
      };
    });

    /* The King's eyes: on the driver, on you, on the driver. */
    Rigs.register('parade_king', function (spec) {
      return {
        radius: 14,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 260) return;
          var f = frame(spec.p, spec.yaw), e = pen.eye || spec.p;
          var v = Rigs.local(f, [e[0] - f.p[0], e[1] - f.p[1], e[2] - f.p[2]]), m = Math.hypot(v[0], v[1], v[2]) || 1;
          var ahead = (t % 9) < 4, x = ahead ? 0 : clamp(v[0] / m, -1, 1) * 0.75, y = ahead ? 0 : clamp(v[1] / m, -1, 1) * 0.5;
          var blink = (t % 4.3) < 0.18;
          for (var s = -1; s <= 1; s += 2) {
            pen.part(f, 'box', [s * 3.3, 0, 0.1], [3.2, 2.5, 0.3], blink ? '#ffcfa0' : '#ffffff', blink ? null : { m: 'neon' });
            if (!blink) {
              pen.part(f, 'cyl', [s * 3.3 + x, y, 0.3], [1.7, 0.2, 1.7], '#3a8ae0', { rx: Math.PI / 2 });
              pen.part(f, 'cyl', [s * 3.3 + x, y, 0.4], [0.9, 0.2, 0.9], '#1c1030', { rx: Math.PI / 2 });
            }
            pen.part(child(f, [s * 3.4, 2.1 + Math.sin(t * 0.9 + s) * 0.3, 0.6], 0, 0, s * -0.2), 'box', [0, 0, 0], [3.8, 0.9, 0.9], '#a8562a');
          }
        }
      };
    });

    // ------------------------------------------------------------- the river
    Rigs.register('parade_river', function (spec) {
      var A = spec.area, C = ['#ff7ac8', '#ffd86a', '#8ae8ff', '#c8a0ff', '#ffffff'];
      return {
        radius: 300,
        draw: function (pen, t) {
          var e = pen.eye || spec.p, y = spec.p[1];
          if (e[2] > A[3] + 190) return;
          for (var i = 0; i < 90; i++) {
            var x = A[0] + ((hash(i) * (A[1] - A[0]) + t * (1.6 + hash(i + 7) * 1.8)) % (A[1] - A[0]));
            if (Math.abs(x - e[0]) > 210) continue;
            var z = lerp(A[2] - 120, A[3], hash(i + 21)), w = 3 + hash(i + 3) * 7, tw = 0.5 + 0.5 * Math.sin(t * (1.4 + hash(i)) + i);
            pen.part(frame([x, y + 0.08, z], 0), 'box', [0, 0, 0], [w, 0.04, 0.3 + tw * 0.3], C[i % 5], { a: 0.2 + 0.5 * tw, m: 'neon' });
          }
          // fog, lying on it in long slow rolls
          for (i = 0; i < 16; i++) {
            var fx = A[0] + ((i * 37.1 + t * 2.2) % (A[1] - A[0])), fz = lerp(A[2], A[3] + 8, hash(i + 40));
            if (Math.abs(fx - e[0]) > 240) continue;
            pen.part(frame([fx, y + 1.4 + Math.sin(t * 0.4 + i) * 0.5, fz], 0), 'sph', [0, 0, 0], [34 + (i % 4) * 7, 4.6, 13], '#d8c8ff', { a: 0.10 });
          }
        }
      };
    });

    /* Fireworks beyond the levee: shells go up off the far bank, burst in the
       krewe's colours, and hang.  Thick and fast when a wave is beaten. */
    Rigs.register('parade_fireworks', function (spec, ctx) {
      var st = { heard: {} };
      var SETS = [['#a86aff', '#ffd23a', '#3af28a'], ['#ff5ab0', '#ffffff', '#ff9ad8'], ['#4ae0ff', '#8affe0', '#ffffff'], ['#ffd23a', '#ff8a3a', '#ff4a6a']];
      function shell(pen, t, slot, n, big) {
        var P = big ? 3.4 : 7.5, cyc = Math.floor((t + slot * 2.17) / P), u = (t + slot * 2.17) - cyc * P, r = hash(cyc * 13 + slot * 7);
        var x = spec.p[0] + (hash(cyc + slot * 3) - 0.5) * 520, z = spec.p[2] - hash(cyc * 5 + slot) * 120, top = 120 + r * 80;
        var rise = 1.5, C = SETS[(cyc + slot) % 4], i;
        if (u < rise) {
          var k = u / rise, yy = top * (1 - (1 - k) * (1 - k));
          for (i = 0; i < 5; i++) pen.part(frame([x, yy - i * 2.6, z], 0), 'box', [0, 0, 0], [1.1 - i * 0.16, 2.4, 1.1 - i * 0.16], '#ffe8b0', { a: 1 - i * 0.18, m: 'neon' });
          return;
        }
        var a = u - rise;
        if (a > 2.7) return;
        var R = 46 * (1 - Math.exp(-a * 2.6)) * (0.8 + r * 0.6), fade = clamp(1.3 - a / 2.1, 0, 1), sz = 2.6 * fade + 0.5, ring = (cyc + slot) % 3 === 0;
        for (i = 0; i < n; i++) {
          var th = i * 2.39996, v = ring ? 0 : 1 - 2 * (i + 0.5) / n, w = Math.sqrt(1 - v * v);
          var px = Math.cos(th) * w * R, py = (ring ? Math.sin(th) * R * 0.3 : v * R) - a * a * 5, pz = Math.sin(th) * w * R;
          pen.part(frame([x + px, top + py, z + pz], 0), 'box', [0, 0, 0], [sz, sz, sz], C[i % 3], { a: fade, m: 'neon' });
        }
        if (a < 0.16) pen.part(frame([x, top, z], 0), 'sph', [0, 0, 0], [36, 36, 36], '#ffffff', { a: 0.5, m: 'neon' });
      }
      return {
        radius: 420,
        update: function (dt, t, c) {
          for (var s = 0; s < 3; s++) {
            var k = Math.floor((t + s * 2.17 - 1.5) / 7.5);
            if (st.heard[s] === undefined) st.heard[s] = k;
            if (st.heard[s] !== k) {
              st.heard[s] = k;
              if ((c || ctx).sound && viewerNear(c || ctx, [spec.p[0], 0, -230], 170)) (c || ctx).sound('ll_parade_boom', [spec.p[0], 10, -250], 0.5);
            }
          }
        },
        draw: function (pen, t) {
          var i;
          for (i = 0; i < 3; i++) shell(pen, t, i, 40, false);
          if (t - show.clear < 11) for (i = 3; i < 8; i++) shell(pen, t, i, 40, true);
        }
      };
    });

    /* The royal barge that was to have brought the Queen, at anchor off the
       pier with every lamp lit and nobody aboard. */
    Rigs.register('parade_barge', function (spec) {
      return {
        radius: 40,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 420) return;
          var f = child(frame([spec.p[0], spec.p[1] + Math.sin(t * 0.8) * 0.4, spec.p[2]], Math.PI / 2 + Math.sin(t * 0.2) * 0.04), [0, 0, 0], Math.sin(t * 0.7) * 0.02, 0, Math.sin(t * 0.9) * 0.03), k, s;
          pen.part(f, 'box', [0, 0.8, 0], [12, 3.0, 40], '#7a30d8');
          pen.part(f, 'box', [0, 2.5, 0], [12.8, 0.6, 41], GOLD);
          pen.part(f, 'box', [0, 1.4, 22], [8, 2.6, 5], '#7a30d8');
          pen.part(child(f, [0, 3.2, 24], -0.5, 0, 0), 'box', [0, 3.4, 0], [2.2, 8, 2.2], GOLD);
          pen.part(f, 'sph', [0, 11.0, 20.6], [4.0, 4.0, 4.0], '#ffe08a', { m: 'neon' });
          for (s = -1; s <= 1; s += 2) for (k = 0; k < 4; k++) pen.part(f, 'cyl', [s * 5.4, 8.0, -14 + k * 8], [0.7, 10.4, 0.7], GOLD, { m: 'metal' });
          for (k = 0; k < 7; k++) pen.part(f, 'box', [0, 13.6 + (k % 2) * 0.1, -16.5 + k * 4.4], [13.4, 0.6, 4.4], k % 2 ? GREEN : '#ffe8b0');
          pen.part(f, 'box', [0, 4.6, -9], [5, 4.4, 4], PINK);
          pen.part(f, 'box', [0, 8.2, -11], [5, 5.0, 0.8], PINK);
          for (k = 0; k < 22; k++) {
            var on = (k + Math.floor(t * 4)) % 3 !== 0;
            for (s = -1; s <= 1; s += 2) pen.part(f, 'box', [s * 6.6, 2.9, -19 + k * 1.82], [0.6, 0.6, 0.6], on ? ['#ffd86a', '#ff8ad0', '#8af0ff'][k % 3] : '#5a3a6a', on ? { m: 'neon' } : null);
          }
        }
      };
    });

    /* A pelican on a post in more beads than it can lift. */
    Rigs.register('parade_pelican', function (spec) {
      return {
        radius: 10, blocks: true,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 170) return;
          var W = '#f4eee4', f = frame(spec.p, 2.6 + Math.sin(t * 0.3) * 0.3), n = Math.floor(t * 0.5), k = clamp((t * 0.5 - n) * 5, 0, 1), s;
          for (s = -1; s <= 1; s += 2) pen.part(f, 'box', [s * 0.42, 0.35, 0], [0.24, 0.8, 0.3], '#ff9a3a');
          pen.part(f, 'box', [0, 1.6, -0.2], [1.8, 1.7, 2.8], W, { rx: -0.16 });
          pen.part(f, 'box', [0, 1.5, -1.8], [1.1, 0.5, 1.0], '#8a8278');
          var flap = (t % 12) < 1.6 ? Math.sin(t * 16) * 0.8 + 0.9 : 0.06;
          for (s = -1; s <= 1; s += 2) pen.part(child(f, [s * 0.95, 2.1, -0.2], 0, 0, s * flap), 'box', [s * (flap > 0.2 ? 1.3 : 0.1), flap > 0.2 ? 0 : -0.5, -0.1], flap > 0.2 ? [2.8, 0.3, 2.0] : [0.3, 1.3, 2.5], '#d8cfc0');
          pen.part(f, 'box', [0, 3.0, 1.0], [0.62, 1.9, 0.62], W, { rx: 0.2 });
          var h = child(f, [0, 4.1, 1.2], 0.1, lerp(hash(n - 1) - 0.5, hash(n) - 0.5, k) * 1.6, 0);
          pen.part(h, 'box', [0, 0, 0], [0.95, 0.95, 1.1], W);
          pen.part(h, 'box', [0, -0.12, 1.9], [0.5, 0.26, 2.9], '#ffb84a');
          pen.part(h, 'box', [0, -0.55, 1.6], [0.62, 0.7 + Math.max(0, Math.sin(t * 0.9)) * 0.3, 2.1], '#ff8a4a');
          for (s = -1; s <= 1; s += 2) pen.part(h, 'box', [s * 0.49, 0.14, 0.2], [0.06, 0.24, 0.24], '#1c1030');
          for (s = 0; s < 3; s++) {
            var c = BEADC[s];
            for (var q = 0; q < 8; q++) {
              var a = q / 8 * TAU, rr = 0.7 + s * 0.16;
              pen.part(f, 'box', [Math.cos(a) * rr, 2.5 - s * 0.28 - Math.max(0, Math.sin(a)) * 0.5, 0.8 + Math.sin(a) * rr], [0.26, 0.26, 0.26], c, { m: 'metal' });
            }
          }
        }
      };
    });

    // ------------------------------------------------------- the upper town
    Rigs.register('parade_knock', function (spec, ctx) {
      var st = { n: -1 };
      return {
        radius: 8,
        update: function (dt, t, c) {
          var n = Math.floor(t / 13);
          if (n !== st.n) { if (st.n >= 0 && (c || ctx).sound && viewerNear(c || ctx, spec.p, 40)) (c || ctx).sound('ll_parade_knock', spec.p, 0.8); st.n = n; }
        },
        draw: function (pen, t) {
          if (pen.away(spec.p) > 100) return;
          var u = t % 13, sh = u < 1.4 ? Math.sin(t * 40) * 0.08 : 0, f = frame([spec.p[0] + sh, spec.p[1], spec.p[2]], spec.yaw);
          pen.part(f, 'box', [0, 6.6, 0.1], [2.6, 0.9, 0.1], u < 7 ? RED : '#2fd87a', { m: 'neon' });
          if (u < 1.4) for (var i = 0; i < 3; i++) pen.part(f, 'box', [-2.2 + i * 2.2, 8.4 + Math.abs(Math.sin(t * 9 + i)) * 0.7, 0.4], [0.26, 1.0, 0.2], GOLD, { rz: (i - 1) * -0.4, m: 'neon' });
        }
      };
    });

    /* A crawfish the size of an omnibus, blown up and straining at its ropes
       over Upper Street, waving both claws at the judges. */
    Rigs.register('parade_claws', function (spec) {
      var ties = spec.ties_path, R = '#ff4a3a', D = '#d82a2a';
      return {
        radius: 40, blocks: true,
        draw: function (pen, t) {
          var y = spec.p[1] + Math.sin(t * 0.5) * 1.6, x = spec.p[0] + Math.sin(t * 0.31) * 3, z = spec.p[2] + Math.cos(t * 0.27) * 2;
          var f = child(frame([x, y, z], spec.yaw + Math.sin(t * 0.21) * 0.22), [0, 0, 0], 0.22 + Math.sin(t * 0.6) * 0.04, 0, Math.sin(t * 0.43) * 0.06), k, s;
          for (k = 0; k < ties.length; k++) pen.rod(ties[k], [x + (k % 2 ? 3 : -3), y - 3, z + (k < 2 ? -4 : 5)], 0.16, WHITE);
          for (k = 0; k < 6; k++) {
            var w = 10.4 - k * 1.1;
            pen.part(f, 'box', [0, -k * 0.35 - (k > 3 ? (k - 3) * 1.1 : 0), -k * 3.5], [w, 6.6 - k * 0.7, 3.8], k % 2 ? D : R);
          }
          for (k = -1; k <= 1; k++) pen.part(child(f, [k * 2.8, -5.0, -20.4], 0.5, k * 0.4, 0), 'box', [0, 0, -1.4], [2.6, 0.9, 4.2], R);
          pen.part(f, 'box', [0, 0.4, 4.0], [9.2, 6.6, 6.4], R);
          pen.part(f, 'box', [0, 0.0, 8.4], [5.6, 4.6, 3.6], D);
          for (s = -1; s <= 1; s += 2) {
            pen.part(f, 'box', [s * 2.5, 4.6, 7.0], [0.9, 2.2, 0.9], D);
            pen.part(f, 'box', [s * 2.5, 6.4, 7.2], [2.4, 2.4, 2.2], '#ffffff', { m: 'neon' });
            pen.part(f, 'box', [s * 2.5 + Math.sin(t * 0.8) * 0.4, 6.4, 8.4], [1.0, 1.2, 0.2], '#1c1030');
            for (k = 0; k < 3; k++) pen.part(child(f, [s * 4.6, -2.0, 3.4 - k * 2.6], 0, 0, s * (-0.9 + Math.sin(t * 1.4 + k) * 0.12)), 'box', [s * 2.2, 0, 0], [4.6, 0.7, 0.7], D);
            var a = child(f, [s * 4.6, 0.6, 7.0], -0.5 + Math.sin(t * 1.5 + s) * 0.24, s * 0.5, 0);
            pen.part(a, 'box', [0, 0, 3.0], [2.0, 2.0, 6.4], D);
            a = child(a, [0, 0, 6.0], -0.5 + Math.sin(t * 1.5 + s + 0.6) * 0.2, 0, 0);
            pen.part(a, 'box', [0, 0, 2.2], [4.2, 3.0, 4.8], R);
            var op = 0.2 + Math.abs(Math.sin(t * 2.2 + s)) * 0.34;
            pen.part(child(a, [s * 1.1, 0, 4.4], 0, s * op, 0), 'box', [0, 0, 2.4], [1.9, 2.4, 5.4], R);
            pen.part(child(a, [-s * 1.1, 0, 4.4], 0, -s * op, 0), 'box', [0, 0, 2.0], [1.5, 2.0, 4.6], D);
            pen.part(child(f, [s * 1.2, 1.6, 10.0], -0.6 + Math.sin(t * 1.1 + s) * 0.1, s * 0.36, 0), 'box', [0, 0, 7], [0.36, 0.36, 14], '#ff8a6a');
          }
          pen.part(f, 'box', [0, 4.0, 2.6], [4.6, 0.7, 4.6], PURPLE);
          pen.part(f, 'box', [0, 6.0, 2.6], [3.2, 3.6, 3.2], PURPLE);
          pen.part(f, 'box', [0, 4.9, 2.6], [3.4, 0.9, 3.4], GOLD);
        }
      };
    });

    /* BIG LULU.  Thirty-eight feet of girl on wires: a skirt you could camp
       in, two arms on ropes, a face like the moon in a paper hat.  She waves,
       she curtsies, and when the band is struck up she dances. */
    Rigs.register('parade_lulu', function (spec) {
      var foot = spec.foot || 7;
      return {
        radius: 60,
        draw: function (pen, t) {
          var go = playing(t), b = t * Math.PI * 2, T0 = go ? 1 : 0, k, s;
          var sw = Math.sin(t * (go ? Math.PI : 0.6)) * (go ? 0.10 : 0.05), hop = go ? Math.abs(Math.sin(t * Math.PI * 2)) * 1.4 : Math.sin(t * 0.8) * 0.4;
          var top = [spec.p[0], spec.p[1], spec.p[2]];
          var f = child(frame([top[0], foot + 14.6 + hop, top[2]], spec.yaw + Math.sin(t * 0.17) * 0.3), [0, 0, 0], 0, 0, sw);
          // legs, striped, in red boots
          for (s = -1; s <= 1; s += 2) {
            var L = child(f, [s * 2.9, 0, 0], Math.sin(t * (go ? Math.PI * 2 : 0.9) + (s > 0 ? 0 : Math.PI)) * (go ? 0.34 : 0.10), 0, 0);
            for (k = 0; k < 5; k++) pen.part(L, 'cyl', [0, -1.2 - k * 2.3, 0], [2.5, 2.35, 2.5], k % 2 ? '#ffffff' : PINK);
            pen.part(L, 'rbox', [0, -13.4, 0.9], [3.3, 2.6, 5.4], RED);
          }
          // the skirt: tiers of paper, swinging
          for (k = 0; k < 5; k++) {
            var w = 9.4 + k * 2.3, g = child(f, [0, 5.4 - k * 2.0, 0], Math.sin(t * 1.5 - k * 0.6) * 0.03 * (1 + T0 * 2), 0, Math.cos(t * 1.3 - k * 0.6) * 0.03 * (1 + T0 * 2));
            pen.part(g, 'sp_taper', [0, 0, 0], [w, 2.7, w], [PURPLE, GREEN, GOLD, PINK, CYAN][k], { rx: 0 });
            pen.part(g, 'ruffle', [0, -1.3, 0], [w * 1.08, 1.1, w * 1.08], '#ffffff');
          }
          // the bodice, the pearls
          var c = child(f, [0, 6.0, 0], 0, Math.sin(t * 0.8) * 0.12, -sw * 0.7);
          pen.part(c, 'rbox', [0, 3.0, 0], [8.0, 7.6, 5.4], PURPLE);
          pen.part(c, 'box', [0, 3.0, 2.75], [2.4, 7.0, 0.2], GOLD);
          for (k = 0; k < 11; k++) { var a = -1.25 + k / 10 * 2.5; pen.part(c, 'sph', [Math.sin(a) * 3.6, 7.0 - Math.cos(a) * 2.6, 2.7], [1.0, 1.0, 1.0], WHITE); }
          // the arms: up on their wires
          for (s = -1; s <= 1; s += 2) {
            var wave = go ? Math.sin(b * 0.5 + (s > 0 ? 0 : Math.PI)) * 0.5 : Math.sin(t * (s > 0 ? 2.1 : 0.7)) * (s > 0 ? 0.34 : 0.12);
            var A = child(c, [s * 4.6, 6.0, 0], 0, 0, s * (s > 0 || go ? 1.9 + wave : 0.9 + wave));
            pen.part(A, 'sph', [0, 0, 0], [3.8, 3.8, 3.8], GOLD);
            pen.part(A, 'cyl', [0, -3.6, 0], [2.3, 7.0, 2.3], '#ffd8b8');
            var B = child(A, [0, -7.2, 0], -0.2, 0, s * (0.5 + wave * 0.8));
            pen.part(B, 'sph', [0, 0, 0], [2.3, 2.3, 2.3], '#e8b890');
            pen.part(B, 'cyl', [0, -3.4, 0], [2.0, 6.6, 2.0], '#ffd8b8');
            pen.part(B, 'cyl', [0, -5.6, 0], [2.5, 1.0, 2.5], GREEN);
            pen.part(B, 'rbox', [0, -8.0, 0], [3.0, 2.6, 1.4], '#ffd8b8');
            for (k = 0; k < 4; k++) pen.part(B, 'rbox', [-1.15 + k * 0.76, -9.9, 0], [0.62, 2.0, 0.8], '#ffd8b8', { rz: (k - 1.5) * 0.1 });
            pen.part(B, 'rbox', [-s * 1.8, -7.6, 0.2], [0.7, 1.9, 0.8], '#ffd8b8', { rz: s * 0.6 });
            var h = point(B, [0, -8.4, 0]);
            pen.rod(h, [top[0] + s * 7, top[1], top[2]], 0.18, WHITE);
          }
          // the head, and it lolls
          var hd = child(c, [0, 8.4, 0], 0.08 + Math.sin(t * 0.5) * 0.08, Math.sin(t * 0.37) * 0.5, -sw * 1.6 + Math.sin(t * 0.7) * 0.14);
          pen.part(hd, 'rhead', [0, 4.6, 0], [10.0, 9.4, 9.2], '#ffd8b8');
          for (s = -1; s <= 1; s += 2) {
            pen.part(hd, 'sph', [s * 5.6, 5.2, -1.0], [4.4, 5.4, 4.8], '#ff7a2a');
            pen.part(hd, 'sph', [s * 6.4, 2.6, -1.0], [3.6, 4.2, 4.0], '#ff9a3a');
            pen.part(hd, 'cyl', [s * 2.4, 5.0, 4.55], [2.5, 0.3, 2.5], '#ffffff', { rx: Math.PI / 2 });
            var bl = (t % 5.1) < 0.2;
            pen.part(hd, 'cyl', [s * 2.4 + Math.sin(t * 0.6) * 0.4, 4.9, 4.75], [bl ? 2.4 : 1.4, 0.24, bl ? 0.3 : 1.5], '#1c1030', { rx: Math.PI / 2 });
            pen.part(hd, 'cyl', [s * 3.5, 2.6, 4.2], [2.1, 0.3, 2.1], '#ff7a9a', { rx: Math.PI / 2, ry: s * 0.2 });
            for (k = 0; k < 3; k++) pen.part(hd, 'box', [s * 2.4 + (k - 1) * 0.8, 6.6, 4.7], [0.22, 0.9, 0.22], '#1c1030', { rz: -(k - 1) * 0.4 });
          }
          pen.part(hd, 'grin', [0, 1.9, 4.6], [4.6, 1.9, 0.5], RED);
          pen.part(hd, 'sph', [0, 3.7, 4.9], [1.2, 1.1, 1.0], '#ffb088');
          pen.part(hd, 'sph', [0, 8.2, -1.0], [10.4, 4.6, 9.4], '#ff7a2a');
          pen.part(child(hd, [1.6, 9.8, 0.6], 0, 0, -0.24), 'cone', [0, 2.6, 0], [6.4, 6.0, 6.4], CYAN);
          pen.part(child(hd, [1.6, 9.8, 0.6], 0, 0, -0.24), 'sph', [0, 5.9, 0], [1.9, 1.9, 1.9], GOLD);
          var crown = point(hd, [0, 9.6, 0]);
          pen.rod(crown, [top[0], top[1], top[2]], 0.24, WHITE);
          pen.part(frame(top, spec.yaw), 'box', [0, 0, 0], [16, 0.9, 0.9], '#7a4e30');
          pen.part(frame(top, spec.yaw + Math.PI / 2), 'box', [0, 0, 0], [7, 0.8, 0.8], '#7a4e30');
        }
      };
    });

    /* The saint: stone, in a party hat, with half the beads in the city. */
    Rigs.register('parade_saint', function (spec) {
      return {
        radius: 14,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 200) return;
          var f = frame(spec.p, spec.yaw), S = '#e6dcf4', k, s;
          pen.part(f, 'sp_taper', [0, 3.0, 0], [4.2, 6.0, 3.6], S);
          pen.part(f, 'rbox', [0, 6.6, 0], [3.2, 3.0, 2.2], S);
          pen.part(f, 'rhead', [0, 9.2, 0], [2.0, 2.0, 1.9], S);
          pen.part(f, 'cone', [0.2, 11.0, 0], [1.8, 2.4, 1.8], PINK, { rz: -0.14 });
          pen.part(f, 'sph', [0.4, 12.2, 0], [0.6, 0.6, 0.6], GOLD);
          for (s = -1; s <= 1; s += 2) {
            pen.part(child(f, [s * 1.6, 7.4, 0], -0.9, 0, s * 0.35), 'capsule', [0, -1.4, 0], [0.9, 3.2, 0.9], S);
            for (k = 0; k < 5; k++) pen.part(child(f, [s * 1.0, 7.4, -1.1], -0.2, 0, -s * (0.35 + k * 0.3)), 'box', [s * 0.4, 2.2 - k * 0.2, 0], [1.0, 4.4 - k * 0.5, 0.3], '#f6f0ff');
          }
          for (k = 0; k < 4; k++) for (s = 0; s < 9; s++) {
            var a = -1.3 + s / 8 * 2.6, r = 1.5 + k * 0.2;
            pen.part(f, 'sph', [Math.sin(a) * r, 7.6 - Math.cos(a) * (1.2 + k * 0.55), 1.2 + Math.sin(t * 0.8 + k) * 0.04], [0.42, 0.42, 0.42], BEADC[k], { m: 'metal' });
          }
        }
      };
    });
    Rigs.register('parade_bell', function (spec, ctx) {
      var st = { at: -100 };
      return {
        radius: 12,
        event: function (kind, msg, c) { if (kind === 'cleared' || kind === 'wave') { st.at = Rigs.clock(); if (c && c.sound) c.sound('ll_parade_chapel', spec.p, 0.8); } },
        draw: function (pen, t) {
          if (pen.away(spec.p) > 260) return;
          var since = t - st.at, amp = since < 14 ? 0.7 * (1 - since / 14) : 0.03, f = child(frame(spec.p, 0), [0, 0, 0], Math.sin(t * 2.6) * amp, 0, 0);
          pen.part(frame(spec.p, 0), 'box', [0, 0.3, 0], [9, 0.8, 0.8], '#7a4e30');
          pen.part(f, 'bell', [0, -2.6, 0], [4.6, 4.6, 4.6], GOLD, { m: 'metal' });
          pen.part(child(f, [0, -1.2, 0], Math.sin(t * 2.6 - 0.8) * amp * 0.6, 0, 0), 'sph', [0, -4.0, 0], [1.2, 1.4, 1.2], IRON);
        }
      };
    });

    /* The second line: St. Odile's own, up and dancing behind a band only
       they can hear, umbrellas going, all round the plots and round again.
       Walk into them and they part like smoke. */
    Rigs.register('parade_ghosts', function (spec) {
      var R = spec.route_path, seg = [], total = 0, i;
      for (i = 0; i < R.length; i++) {
        var a = R[i], b = R[(i + 1) % R.length], L = Math.hypot(b[0] - a[0], b[2] - a[2]);
        seg.push([a, b, L, total]); total += L;
      }
      function at(d) {
        d = ((d % total) + total) % total;
        for (var k = 0; k < seg.length; k++) if (d < seg[k][3] + seg[k][2] || k === seg.length - 1) {
          var s = seg[k], u = (d - s[3]) / s[2];
          return [lerp(s[0][0], s[1][0], u), s[0][1], lerp(s[0][2], s[1][2], u), Math.atan2(s[1][0] - s[0][0], s[1][2] - s[0][2])];
        }
      }
      var UMB = ['#ff8ad8', '#8af0ff', '#ffe08a', '#a8ffb8', '#c8a0ff'];
      return {
        radius: 90,
        draw: function (pen, t) {
          var F = global.LastLightFolk;
          if (!F) return;
          for (var i = 0; i < 11; i++) {
            var q = at(t * 3.0 - i * 6.4), side = i ? (i % 2 ? 1.5 : -1.5) : 0;
            var p = [q[0] + Math.cos(q[3]) * side, q[1] + Math.abs(Math.sin(beat(t) * Math.PI + i)) * 0.35, q[2] - Math.sin(q[3]) * side];
            var d = pen.away(p);
            if (d > 190) continue;
            var fade = clamp((d - 5) / 14, 0, 1) * 0.62;
            if (fade < 0.03) continue;
            var ph = beat(t) * Math.PI + i, f = frame(p, q[3] + Math.sin(ph * 0.5) * 0.35), g = F.ghost(pen, fade);
            var o = { t: t, ll: Math.sin(ph) * 0.55, rl: -Math.sin(ph) * 0.55, lk: Math.max(0, Math.sin(ph)) * 0.8, rk: Math.max(0, -Math.sin(ph)) * 0.8,
                      sway: Math.sin(ph) * 0.12, twist: Math.sin(ph * 0.5) * 0.2, lean: 0.05, hat: ['tophat', 'bowler', 'boater', 'sunhat'][i % 4] };
            if (i % 3 === 0) { o.aimR = [-0.3, 2.0, 1.4]; o.aimL = [0.3, 2.0, 1.6]; }
            else { o.ra = -2.8 + Math.sin(ph) * 0.24; o.rx = 0.2; o.la = -0.6; o.lx = 0.8 + Math.sin(ph) * 0.3; }
            var fr = F.person(g, f, o);
            if (!fr) continue;
            if (i % 3 === 0) {
              g.part(fr.trunk, 'cyl', [0, 2.0, 2.4], [0.3, 3.0, 0.3], '#fff0b0', { rx: Math.PI / 2 });
              g.part(fr.trunk, 'cone', [0, 2.0, 4.3], [1.5, 1.4, 1.5], '#fff0b0', { rx: -Math.PI / 2 });
            } else {
              var h = point(fr.hand.r, [0, 0, 0]), u = child(frame(h, q[3]), [0, 0, 0], Math.sin(ph) * 0.2, 0, Math.cos(ph) * 0.2);
              g.part(u, 'cyl', [0, 1.4, 0], [0.14, 3.2, 0.14], '#ffffff');
              g.part(u, 'cone', [0, 3.2, 0], [4.6, 1.5, 4.6], UMB[i % 5]);
              for (var k = 0; k < 6; k++) g.part(u, 'box', [Math.cos(k * TAU / 6) * 2.1, 2.2, Math.sin(k * TAU / 6) * 2.1], [0.2, 0.7, 0.2], '#ffffff');
            }
          }
        }
      };
    });

    // --------------------------------------------------------- the float yard
    /* Under the sheet marked NEXT YEAR: a green snout, a gold horn and one
       eye, which opens when somebody bends down to look.  (It is due at the
       Renaissance faire.) */
    Rigs.register('parade_nextyear', function (spec) {
      return {
        radius: 24, blocks: true,
        draw: function (pen, t, ctx) {
          var d = pen.away(spec.p);
          if (d > 170) return;
          var f = frame(spec.p, spec.yaw), br = Math.sin(t * 0.9) * 0.12, G = '#3a9a3a', D = '#2a7a2a';
          var h = child(f, [0, 1.6 + br, -1.0], 0.04, 0, 0), near = clamp((26 - d) / 10, 0, 1);
          pen.part(h, 'box', [0, 0, 2.0], [4.8, 2.6, 7.2], G);
          pen.part(h, 'box', [0, 1.4, 4.4], [3.0, 0.8, 1.8], D);
          pen.part(child(h, [0, -1.4, 0.4], 0.06 + near * 0.12, 0, 0), 'box', [0, -0.3, 2.4], [4.2, 0.8, 6.6], D);
          for (var s = -1; s <= 1; s += 2) {
            pen.part(h, 'box', [s * 0.9, 1.7, 5.0], [0.6, 0.5, 0.6], '#1a3a1a');
            pen.part(h, 'box', [s * 2.0, 2.4, 0.2], [1.5, 1.7, 1.8], G);
            var open = near * (((t % 4.1) < 0.2) ? 0.1 : 1);
            pen.part(h, 'box', [s * 2.0, 2.5, 1.2], [1.2, Math.max(0.12, 1.1 * open), 0.2], open > 0.2 ? '#ffe03a' : '#1a3a1a', open > 0.2 ? { m: 'neon' } : null);
            if (open > 0.2) pen.part(h, 'box', [s * 2.0, 2.5, 1.34], [0.34, 1.0 * open, 0.1], '#1a1020');
            for (var k = 0; k < 4; k++) pen.part(h, 'box', [s * 1.9, -1.2, 1.4 + k * 1.3], [0.4, 0.8, 0.5], WHITE);
          }
          pen.part(child(h, [1.4, 2.6, -1.0], -0.6, 0, -0.2), 'box', [0, 1.6, 0], [0.8, 3.4, 0.8], GOLD, { m: 'metal' });
          for (k = 0; k < 4; k++) {
            var u = (t * 0.3 + k / 4) % 1;
            pen.part(frame([spec.p[0] + (k % 2 ? 0.9 : -0.9), spec.p[1] + 3.4 + u * 5, spec.p[2] + 4 + u * 3], 0), 'box', [0, 0, 0], [0.8 + u * 1.6, 0.8 + u * 1.6, 0.8 + u * 1.6], '#d8d0e8', { a: 0.4 * (1 - u) });
          }
        }
      };
    });

    /* Heads on poles, drying.  They turn to see who it is. */
    Rigs.register('parade_heads', function (spec) {
      var pts = spec.points, C = ['#ff8a6a', '#ffd86a', '#8ad8ff', '#c88aff', '#8af0a0', '#ffa0d0'], yaws = [], lift = spec.lift === undefined ? 8.4 : spec.lift;
      return {
        radius: 50,
        update: function (dt, t, ctx) {
          var v = ctx && ctx.viewer ? ctx.viewer() : null, e = v && v.eye;
          for (var i = 0; i < pts.length; i++) {
            var want = e && Math.hypot(e[0] - pts[i][0], e[2] - pts[i][2]) < 70 ? Math.atan2(e[0] - pts[i][0], e[2] - pts[i][2]) : Math.sin(t * 0.2 + i) * 0.8 + i;
            if (spec.face !== undefined) {          // on a shelf, with a wall behind it
              var d = Math.atan2(Math.sin(want - spec.face), Math.cos(want - spec.face));
              want = spec.face + clamp(d, -1.1, 1.1);
            }
            yaws[i] = yaws[i] === undefined ? want : Rigs.approachAngle(yaws[i], want, 1.1 + (i % 3) * 0.4, dt);
          }
        },
        draw: function (pen, t) {
          for (var i = 0; i < pts.length; i++) {
            var p = pts[i];
            if (pen.away(p) > 190) continue;
            var c = C[(i * 5) % 6], f = child(frame([p[0], p[1] + lift, p[2]], yaws[i] || 0), [0, 0, 0], Math.sin(t * 0.9 + i) * 0.06, 0, Math.sin(t * 0.7 + i * 2) * 0.08), k = i % 6, s;
            pen.part(f, 'rhead', [0, 2.2, 0], [4.6, 4.6, 4.3], c);
            for (s = -1; s <= 1; s += 2) {
              pen.part(f, 'cyl', [s * 1.05, 2.6, 2.12], [1.4, 0.2, 1.5], '#ffffff', { rx: Math.PI / 2 });
              pen.part(f, 'cyl', [s * 1.05, 2.5, 2.24], [0.6, 0.2, 0.7], '#1c1030', { rx: Math.PI / 2 });
              pen.part(f, 'sph', [s * 2.4, 2.2, 0], [0.8, 1.4, 1.0], c);
            }
            pen.part(f, 'sph', [0, 1.8, 2.4], [1.0, 1.0, 1.2], k % 2 ? RED : c);
            pen.part(f, k % 3 ? 'grin' : 'cyl', [0, 0.7, 2.1], k % 3 ? [2.4, 0.9, 0.3] : [1.0, 0.2, 1.0], '#7a1c2a', k % 3 ? null : { rx: Math.PI / 2 });
            if (k === 0) { pen.part(f, 'cyl', [0, 4.5, 0], [6.0, 0.3, 6.0], BLACK); pen.part(f, 'cyl', [0, 5.8, 0], [3.8, 2.6, 3.8], BLACK); }
            else if (k === 1) pen.part(f, 'spikecrown', [0, 5.2, 0], [4.4, 2.6, 4.4], GOLD, { m: 'metal' });
            else if (k === 2) { pen.part(f, 'sph', [0, 4.2, -0.4], [5.6, 3.0, 5.0], '#ff7a2a'); }
            else if (k === 3) pen.part(f, 'cone', [0, 6.0, 0], [3.8, 4.6, 3.8], GREEN);
            else if (k === 4) pen.part(f, 'mustache', [0, 1.3, 2.5], [2.8, 0.9, 0.3], '#5a3420');
            else { pen.part(f, 'sph', [-2.0, 4.4, 0], [2.4, 2.4, 2.4], PINK); pen.part(f, 'sph', [2.0, 4.4, 0], [2.4, 2.4, 2.4], PINK); }
          }
        }
      };
    });

    /* A catfish's head on the gantry's hook, going gently round. */
    Rigs.register('parade_hook', function (spec) {
      return {
        radius: 16, blocks: true,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 190) return;
          var f = child(frame(spec.p, t * 0.16), [0, 0, 0], Math.sin(t * 0.8) * 0.05, 0, Math.sin(t * 0.7) * 0.05), s;
          pen.part(f, 'box', [0, -1.6, 0], [0.4, 3.2, 0.4], IRON);
          pen.part(f, 'box', [0, -3.6, 0], [1.2, 0.9, 1.2], GOLD);
          pen.part(f, 'box', [0, -5.4, 0], [5.8, 3.4, 5.4], '#5a8ad8');
          pen.part(f, 'box', [0, -6.0, 3.4], [6.4, 2.2, 2.0], '#7aa8e8');
          pen.part(f, 'box', [0, -7.2, 2.8], [5.6, 0.7, 2.6], '#c8daf4');
          for (s = -1; s <= 1; s += 2) {
            pen.part(f, 'box', [s * 2.6, -4.4, 2.3], [1.4, 1.4, 1.0], '#ffffff', { m: 'neon' });
            pen.part(f, 'box', [s * 2.7, -4.4, 2.86], [0.6, 0.7, 0.2], '#1c1030');
            for (var k = 0; k < 2; k++) pen.part(child(f, [s * 2.8, -6.4 + k, 3.8], 0.3, s * (0.9 + k * 0.4), Math.sin(t * 1.3 + k) * 0.1), 'box', [0, 0, 2.4], [0.24, 0.24, 5.0], '#c8daf4');
          }
        }
      };
    });

    // ------------------------------------------------------- the arcades
    /* The pumps: three great screws turning in their troughs. */
    Rigs.register('parade_screws', function (spec) {
      var top = spec.top || 6, step = spec.step || 9;
      return {
        radius: 34,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 160) return;
          var H = top - spec.p[1];
          for (var i = -1; i <= 1; i++) {
            var f = frame([spec.p[0] + i * step, spec.p[1], spec.p[2]], t * (1.1 + i * 0.12));
            pen.part(f, 'cyl', [0, H / 2, 0], [1.3, H, 1.3], IRON, { m: 'metal' });
            var n = 22;
            for (var k = 0; k < n; k++) {
              var g = child(f, [0, (k + 0.5) / n * H, 0], 0, -k * 0.62, 0);
              pen.part(g, 'box', [1.6, 0, 0], [2.4, 0.4, 1.9], ['#ffc02e', '#ff8a3a'][k % 2], { rx: 0.4, m: 'metal' });
              pen.part(g, 'box', [-1.6, 0, 0], [2.4, 0.4, 1.9], ['#ffc02e', '#ff8a3a'][k % 2], { rx: -0.4, m: 'metal' });
            }
          }
        }
      };
    });

    /* Lanterns afloat on the canals, each on a paper boat, going down with
       the water and starting again. */
    Rigs.register('parade_floaters', function (spec) {
      var runs = spec.runs, C = ['#ffb84a', '#ff7ac8', '#8af0ff', '#c8a0ff', '#a8ffb0'];
      return {
        radius: 240,
        draw: function (pen, t) {
          if (pen.eye && pen.eye[1] > 0) return;
          for (var r = 0; r < runs.length; r++) {
            var q = runs[r], alongX = q[2] - q[0] > q[3] - q[1], L = alongX ? q[2] - q[0] : q[3] - q[1], W = alongX ? q[3] - q[1] : q[2] - q[0];
            var n = Math.max(2, Math.round(L / 9));
            for (var i = 0; i < n; i++) {
              var u = (i / n + t * 0.9 / L + hash(r * 9 + i) * 0.04) % 1, v = (hash(r * 5 + i * 3) - 0.5) * (W - 3.4) + Math.sin(t * 0.5 + i * 2) * 0.5;
              var x = alongX ? q[0] + 1.4 + u * (L - 2.8) : (q[0] + q[2]) / 2 + v, z = alongX ? (q[1] + q[3]) / 2 + v : q[1] + 1.4 + u * (L - 2.8);
              var p = [x, spec.p[1] + Math.sin(t * 1.3 + i * 1.7 + r) * 0.08, z], d = pen.away(p);
              if (d > 130) continue;
              var ends = clamp(Math.min(u, 1 - u) * L / 3, 0, 1), f = child(frame(p, i + Math.sin(t * 0.3 + i)), [0, 0, 0], 0, 0, Math.sin(t * 1.1 + i) * 0.06, ends);
              pen.part(f, 'box', [0, 0.1, 0], [1.7, 0.3, 1.7], WHITE);
              pen.part(f, 'box', [0, 0.95, 0], [1.1, 1.4, 1.1], C[(i + r) % 5], { m: 'neon' });
              pen.part(f, 'box', [0, 1.72, 0], [1.3, 0.16, 1.3], IRON);
              if (d < 60) pen.part(frame([p[0], spec.p[1] - 0.02, p[2]], 0), 'cyl', [0, 0, 0], [5.0, 0.04, 5.0], C[(i + r) % 5], { a: 0.16, m: 'neon' });
            }
          }
        }
      };
    });

    /* Something long that lives in the first canal, in a paper crown. */
    Rigs.register('parade_sewergator', function (spec) {
      var B = spec.beat_path, G = '#4ab05a', D = '#357a42';
      return {
        radius: 30, blocks: true,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 110) return;
          var L = B[1][0] - B[0][0], P = 26, c = t % (P * 2), out = c < P, u = (c % P) / P, x = out ? lerp(B[0][0], B[1][0], smooth(u)) : lerp(B[1][0], B[0][0], smooth(u));
          var turn = clamp(u * 12, 0, 1), yaw = (out ? 1 : -1) * Math.PI / 2 + (out ? 1 : -1) * (1 - turn) * Math.PI;
          var f = frame([x, B[0][1] + Math.sin(t * 0.9) * 0.08, B[0][2] + Math.sin(t * 0.31) * 2.4], yaw), k, s;
          pen.part(f, 'box', [0, 0, 0], [2.4, 1.0, 5.0], G);
          for (k = 0; k < 4; k++) for (s = -1; s <= 1; s += 2) pen.part(f, 'box', [s * 0.6, 0.62, -1.8 + k * 1.2], [0.5, 0.4, 0.7], D);
          var h = child(f, [0, 0.1, 2.4], 0, Math.sin(t * 0.8) * 0.12, 0);
          pen.part(h, 'box', [0, 0.1, 0.8], [1.9, 0.9, 1.7], G);
          pen.part(h, 'box', [0, -0.05, 2.8], [1.3, 0.6, 2.7], G);
          for (s = -1; s <= 1; s += 2) { pen.part(h, 'box', [s * 0.6, 0.75, 0.9], [0.5, 0.5, 0.6], D); pen.part(h, 'box', [s * 0.6, 0.8, 1.24], [0.34, 0.3, 0.1], '#ffe03a', { m: 'neon' }); }
          pen.part(h, 'box', [0, 0.9, 0.3], [1.7, 0.5, 1.4], GOLD);
          for (k = 0; k < 3; k++) pen.part(h, 'box', [(k - 1) * 0.6, 1.36, 0.9], [0.34, 0.6, 0.14], GOLD);
          var tl = child(f, [0, 0, -2.4], 0, 0, 0);
          for (k = 0; k < 5; k++) { tl = child(tl, [0, 0, k ? -1.5 : 0], 0, Math.sin(t * 2.2 - k * 0.8) * 0.26, 0); pen.part(tl, 'box', [0, 0, -0.8], [1.8 - k * 0.32, 0.8 - k * 0.1, 1.8], k % 2 ? D : G); }
        }
      };
    });

    /* Over the Sunken Parade: a ring of lanterns that has gone on turning
       under the vault since the lights went out. */
    Rigs.register('parade_carousel_lights', function (spec) {
      var R = spec.r || 20, C = ['#ff8ad0', '#ffe08a', '#8af0ff', '#b8ffa8', '#c8a0ff'];
      return {
        radius: 40,
        draw: function (pen, t) {
          if (pen.eye && pen.eye[1] > 0 || pen.away(spec.p) > 170) return;
          var top = spec.p[1], k;
          for (k = 0; k < 14; k++) {
            var a = t * 0.12 + k / 14 * TAU, r = k % 2 ? R : R * 0.62, y = top - 3.6 - Math.sin(t * 0.7 + k * 1.3) * 0.9;
            var x = spec.p[0] + Math.cos(a) * r * 1.3, z = spec.p[2] + Math.sin(a) * r * 0.62, f = frame([x, y, z], a);
            pen.part(f, 'box', [0, (top - y) / 2, 0], [0.1, top - y, 0.1], IRON);
            pen.part(f, k % 3 ? 'sph' : 'gem', [0, -1.0, 0], [2.3, 2.3, 2.3], C[k % 5], { m: 'neon' });
          }
          // fish that are only light, going round the pool
          for (k = 0; k < 9; k++) {
            var b = -t * 0.35 - k * 0.7, q = child(frame([spec.p[0] + Math.cos(b) * 27, -20.95, spec.p[2] + Math.sin(b) * 10.6], -b), [0, 0, 0], 0, Math.sin(t * 5 + k) * 0.2, 0);
            pen.part(q, 'box', [0, 0, 0], [0.5, 0.3, 1.7], C[k % 5], { m: 'neon' });
            pen.part(q, 'box', [0, 0, -1.1], [0.8, 0.2, 0.6], C[k % 5], { m: 'neon' });
          }
        }
      };
    });

    // -------------------------------------------------------- over the street
    /* Confetti, out of the cannons on the galleries: always a little, and a
       storm of it when a wave is beaten or the band is on. */
    Rigs.register('parade_confetti', function (spec) {
      var A = spec.area, Y = spec.h || 44, low = spec.low || 0, R = spec.runs || [], tops = spec.tops || [];
      return {
        radius: 160,
        draw: function (pen, t) {
          var e = pen.eye || spec.p;
          if (e[1] < -5 || e[0] < A[0] - 70 || e[0] > A[1] + 70 || e[2] < A[2] - 70 || e[2] > A[3] + 70) return;
          var storm = playing(t) || t - show.clear < 12, n = storm ? 190 : 74, S = 84, r = pen.r;
          for (var i = 0; i < n; i++) {
            var h1 = hash(i * 1.7), h2 = hash(i * 3.3 + 5), h3 = hash(i + 91), v = 3.2 + h3 * 2.6;
            var x = e[0] - S / 2 + ((h1 * S + Math.sin(t * 0.4 + i) * 3 - e[0]) % S + S) % S;
            var z = e[2] - S / 2 + ((h2 * S + Math.cos(t * 0.33 + i * 2) * 3 - e[2]) % S + S) % S;
            var y = low + Y - ((t * v + h3 * Y * 3) % Y);
            if (x < A[0] || x > A[1] || z < A[2] || z > A[3]) continue;
            for (var k = 0; k < R.length; k++) if (y < tops[k] && x > R[k][0] && x < R[k][2] && z > R[k][1] && z < R[k][3]) break;
            if (k < R.length) continue;
            var c = rgb(CONF[i % 7]), sp = t * (2 + h1 * 3) + i;
            r.pushRaw('box', x, y, z, sp, sp * 0.7, 0, i % 9 ? 0.42 : 0.16, 0.04, i % 9 ? 0.3 : 2.4, c, 1, 0, 2, 0, null);
          }
          pen.count += n;
        }
      };
    });

    /* The people who will not come down: up on the balconies, in hats,
       cheering everybody on and throwing the last of the beads. */
    Rigs.register('parade_revellers', function (spec) {
      var spots = spec.points, yaws = spec.yaws, HAT = ['jester', 'tophat', 'cap', 'sunhat', 'boater', 'bowler', 'beret', 'visor'];
      return {
        radius: spec.r || 150,
        draw: function (pen, t) {
          var F = global.LastLightFolk, M = global.Mannequin;
          if (!F || !M) return;
          for (var i = 0; i < spots.length; i++) {
            var p = spots[i], d = pen.away(p);
            if (d > 175) continue;
            var f = frame(p, yaws[i]), mode = i % 4, T = t + i * 1.9, o, hat = HAT[i % 8];
            var cyc = (T % 7) / 7, toss = mode === 2 && cyc < 0.3;
            if (mode === 0) o = M.cheer(T, i);
            else if (mode === 1) o = M.wave(T, i % 2 ? 'l' : 'r');
            else if (mode === 2) o = { ra: toss ? -2.9 + cyc / 0.3 * 2.2 : -0.5 + Math.sin(T * 2) * 0.2, rx: 0.2, la: -0.5, lean: toss ? cyc * 0.6 : 0.05, twist: toss ? 0.3 - cyc : 0 };
            else o = M.clap(T, i);
            o = M.merge ? M.merge(M.idle(T, i), o) : o;
            o.t = t; o.hat = hat === 'jester' ? F.HATS.jester : hat; o.hatColour = MASKC[(i * 3) % 6]; o.band = MASKC[(i * 5 + 1) % 6];
            F.person(pen, f, o);
            if (mode === 2 && cyc > 0.12 && cyc < 0.62) {   // the throw
              var u = (cyc - 0.12) / 0.5, fw = u * (11 + (i % 3) * 5), y = 4.4 + u * 9 - u * u * (9 + p[1]);
              if (p[1] + y > 0.2) {
                var g = child(f, [-1 + Math.sin(i) * 3 * u, y, 1 + fw], T * 7, 0, 0);
                for (var k = 0; k < 9; k++) pen.part(g, 'sph', [Math.cos(k * TAU / 9) * 0.9, Math.sin(k * TAU / 9) * 0.9, 0], [0.42, 0.42, 0.42], BEADC[i % 5], { m: 'metal' });
              }
            }
          }
        }
      };
    });

    /* A parade of one.  Big drum, small flag; it has been round this lamp
       post since a quarter to nine and sees no reason to stop. */
    Rigs.register('parade_loner', function (spec) {
      var R = spec.r || 5;
      return {
        radius: 12,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 170) return;
          var F = global.LastLightFolk;
          if (!F) return;
          var a = -t * 0.55, p = [spec.p[0] + Math.cos(a) * R, spec.p[1], spec.p[2] + Math.sin(a) * R], ph = t * 5.4;
          var f = frame(p, -a + Math.PI), hit = Math.sin(ph);
          var o = { t: t, hat: 'tophat', hatColour: PURPLE, band: GOLD, ll: Math.sin(ph) * 0.62, rl: -Math.sin(ph) * 0.62, lk: Math.max(0, Math.sin(ph)) * 0.9, rk: Math.max(0, -Math.sin(ph)) * 0.9,
                    bob: Math.abs(Math.cos(ph)) * 0.12, aimL: [1.5 + Math.max(0, hit) * 0.5, 0.7, 1.3], aimR: [-1.5 - Math.max(0, -hit) * 0.5, 0.7, 1.3] };
          var fr = F.person(pen, f, o);
          if (!fr) return;
          pen.part(fr.trunk, 'cyl', [0, 0.7, 1.7], [2.8, 1.5, 2.8], RED, { rz: Math.PI / 2 });
          for (var s = -1; s <= 1; s += 2) pen.part(fr.trunk, 'cyl', [s * 0.78, 0.7, 1.7], [2.6, 0.1, 2.6], '#fff4dc', { rz: Math.PI / 2 });
          var fl = child(fr.trunk, [0, 1.6, -0.8], -0.12, 0, 0);
          pen.part(fl, 'cyl', [0, 2.2, 0], [0.16, 5.4, 0.16], GOLD);
          for (var k = 0; k < 4; k++) pen.part(fl, 'box', [0, 4.0, -0.5 - k * 0.8], [0.1, 1.8, 0.84], KREWE[k % 3], { ry: Math.sin(t * 7 - k) * 0.3 });
        }
      };
    });

    /* Banners and washing across the lanes. */
    Rigs.register('parade_lines', function (spec) {
      var L = spec.runs, hs = spec.hs, SHAPE = [[2.2, 2.6], [1.3, 3.2], [2.8, 1.8], [1.8, 2.2]];
      return {
        radius: spec.r || 240,
        draw: function (pen, t) {
          for (var i = 0; i < L.length; i++) {
            var q = L[i], a = [q[0], hs[i], q[1]], b = [q[2], hs[i], q[3]], mid = [(a[0] + b[0]) / 2, a[1], (a[2] + b[2]) / 2];
            if (pen.away(mid) > 170) continue;
            var len = Math.hypot(b[0] - a[0], b[2] - a[2]), yaw = Math.atan2(b[0] - a[0], b[2] - a[2]), n = Math.max(3, Math.floor(len / 3.4)), prev = a;
            for (var k = 1; k <= n; k++) {
              var u = k / n, p = [lerp(a[0], b[0], u), a[1] - Math.sin(u * Math.PI) * 1.5, lerp(a[2], b[2], u)];
              pen.rod(prev, p, 0.1, WHITE, null, 'box');
              var m = [(prev[0] + p[0]) / 2, (prev[1] + p[1]) / 2, (prev[2] + p[2]) / 2], s = SHAPE[(k + i) % 4];
              var g = child(frame(m, yaw), [0, 0, 0], 0, 0, Math.sin(t * 1.9 + k * 0.7 + i) * 0.22);
              if (i % 2) {
                pen.part(g, 'box', [0, -1.2, 0], [0.1, 2.3, 2.6], [PURPLE, GREEN, GOLD][(k + i) % 3]);
                pen.part(g, 'box', [0, -2.9, 0], [0.1, 1.2, 1.3], [PURPLE, GREEN, GOLD][(k + i) % 3]);
              } else {
                pen.part(g, 'box', [0, -s[1] / 2, 0], [0.12, s[1], s[0]], CONF[(k * 3 + i) % 7]);
                if ((k + i) % 4 === 1) pen.part(g, 'box', [0, -s[1] - 0.5, 0.36], [0.12, 1.2, 0.5], CONF[(k * 3 + i) % 7]);
              }
              prev = p;
            }
          }
        }
      };
    });

    /* Old Man Moon: a balloon in a nightcap, moored over the river in front of
       the real one, and very pleased about it. */
    Rigs.register('parade_moon', function (spec) {
      return {
        radius: 80,
        draw: function (pen, t) {
          var f = child(frame([spec.p[0] + Math.sin(t * 0.11) * 4, spec.p[1] + Math.sin(t * 0.23) * 3, spec.p[2]], spec.yaw + Math.sin(t * 0.13) * 0.12), [0, 0, 0], 0.16, 0, Math.sin(t * 0.17) * 0.06);
          var C = '#ffe9a8', N = { m: 'neon' }, k;
          // a crescent, built of rounds along an arc
          for (k = 0; k < 13; k++) {
            var a = -1.45 + k / 12 * 2.9, w = 6 + Math.cos(a) * 17;
            pen.part(f, 'sph', [-Math.cos(a) * 20 + 8, Math.sin(a) * 27, 0], [w, w * 0.96, w * 0.62], C, N);
          }
          pen.part(f, 'cone', [6.5, -1.0, 2.0], [9, 13, 8], '#ffdf8a', { rz: -1.45, m: 'neon' });
          pen.part(f, 'sph', [-6.6, 6.6, 6.6], [4.4, 5.2, 2.6], '#ffffff', N);
          var bl = (t % 6.7) < 0.3;
          pen.part(f, 'sph', [-5.4, 6.4, 7.7], bl ? [4.6, 0.6, 1.4] : [2.0, 2.6, 1.4], '#3a2a78');
          pen.part(f, 'box', [-7.0, 11.4 + Math.sin(t * 0.7) * 0.5, 7.0], [6.4, 1.3, 1.4], '#d8a85a', { rz: 0.24 });
          pen.part(f, 'crescent', [-2.0, -8.6, 7.4], [3.4, 8.6, 2.0], '#e0605a', { rz: 1.3 });
          pen.part(f, 'sph', [-9.6, -3.2, 7.4], [6.0, 5.4, 2.4], '#ffb0a0', N);
          var h = child(f, [-1.0, 25.0, 0], 0, 0, -0.5);
          pen.part(h, 'cyl', [0, 0, 0], [15, 3.4, 11], WHITE);
          for (k = 0; k < 6; k++) {
            pen.part(h, 'cyl', [0, 3.4, 0], [12.4 - k * 1.9, 4.8, 10 - k * 1.5], k % 2 ? '#8a5aff' : PINK);
            h = child(h, [0, 4.3, 0], 0, 0, 0.30 + Math.sin(t * 0.8 + k * 0.6) * 0.06);
          }
          pen.part(h, 'sph', [0, 3.0, 0], [6, 6, 6], GOLD);
          for (k = -1; k <= 1; k += 2) pen.rod(point(f, [k * 6, -26, 0]), [spec.p[0] + k * 40, 0, spec.p[2] + 10], 0.3, WHITE);
        }
      };
    });

    // ------------------------------------------------- what else is about
    /* Pigeons, on the square and along the gutters: up in a clatter when
       anybody comes, a turn or two over the floats, and down again. */
    Rigs.register('parade_pigeons', function (spec, ctx) {
      var rig = global.Fauna.Flock(spec, ctx, { kind: 'pigeon', mode: 'perch', n: spec.n || 6, perches: spec.points, alt: 20 });
      rig.blocks = true;
      return rig;
    });
    Rigs.register('parade_gulls', function (spec, ctx) {
      var rig = global.Fauna.Flock(spec, ctx, { kind: 'gull', mode: 'soar', n: spec.n || 6, r: spec.r || 50 });
      rig.blocks = true;
      return rig;
    });

    /* A small dog in a ruff, having the best night of its life: round and
       round the square, stopping to look at things, and dancing on its hind
       legs while the band plays. */
    Rigs.register('parade_dog', function (spec) {
      var R = spec.route_path, seg = [], total = 0, i;
      for (i = 0; i < R.length; i++) {
        var a = R[i], b = R[(i + 1) % R.length], L = Math.hypot(b[0] - a[0], b[2] - a[2]);
        seg.push([a, b, L, total]); total += L;
      }
      return {
        radius: 90, blocks: true,
        draw: function (pen, t) {
          // trots for nine seconds, has a look round for three
          var V = 7.5, n = Math.floor(t / 12), u = t - n * 12, d = (n * 9 + Math.min(u, 9)) * V, stop = u > 9, go = show.on > 0.4;
          d = d % total;
          var k = 0;
          while (k < seg.length - 1 && d >= seg[k][3] + seg[k][2]) k++;
          var s = seg[k], q = (d - s[3]) / s[2], p = [lerp(s[0][0], s[1][0], q), s[0][1], lerp(s[0][2], s[1][2], q)];
          if (pen.away(p) > 150) return;
          var yaw = Math.atan2(s[1][0] - s[0][0], s[1][2] - s[0][2]), C = '#c8824a', W = '#fff4e4', ph = t * 15;
          var f = child(frame([p[0], p[1] + (stop ? 0 : Math.abs(Math.sin(ph)) * 0.14), p[2]], yaw + (go ? t * 4 : 0)), [0, go ? 0.5 : 0, 0], go ? -1.15 : 0, 0, 0);
          for (i = 0; i < 4; i++) {
            var lx = i % 2 ? 0.34 : -0.34, lz = i < 2 ? 0.66 : -0.66, sw = stop ? 0 : Math.sin(ph + (i === 0 || i === 3 ? 0 : Math.PI)) * 0.7;
            if (go && i < 2) sw = -0.9 + Math.sin(t * 12 + i) * 0.4;
            pen.part(child(f, [lx, 0.95, lz], sw, 0, 0), 'box', [0, -0.45, 0], [0.26, 0.95, 0.28], W);
          }
          pen.part(f, 'box', [0, 1.25, 0], [0.96, 0.86, 1.9], C);
          pen.part(f, 'box', [0, 1.02, 0.1], [0.98, 0.42, 1.5], W);
          pen.part(child(f, [0, 1.6, -0.9], -0.9 + Math.sin(t * (stop ? 22 : 14)) * 0.1, Math.sin(t * (stop ? 22 : 14)) * 0.6, 0), 'box', [0, 0.1, -0.4], [0.2, 0.2, 0.9], C);
          var h = child(f, [0, 1.75, 0.95], stop ? -0.1 : 0.05, stop ? Math.sin(t * 2.4) * 0.9 : 0, stop ? Math.sin(t * 1.3) * 0.3 : 0);
          pen.part(h, 'box', [0, 0.38, 0.1], [0.84, 0.8, 0.82], C);
          pen.part(h, 'box', [0, 0.2, 0.68], [0.46, 0.4, 0.5], W);
          pen.part(h, 'box', [0, 0.34, 0.95], [0.2, 0.16, 0.1], '#1c1030');
          for (var e = -1; e <= 1; e += 2) {
            pen.part(h, 'box', [e * 0.44, 0.62, -0.02], [0.14, 0.6, 0.4], '#8a5230', { rz: e * -0.3 });
            pen.part(h, 'box', [e * 0.22, 0.5, 0.53], [0.12, 0.16, 0.05], '#1c1030');
          }
          for (i = 0; i < 8; i++) { var a2 = i / 8 * TAU; pen.part(f, 'box', [Math.cos(a2) * 0.72, 1.78 + Math.sin(a2) * 0.4, 0.84], [0.5, 0.34, 0.16], KREWE[i % 3], { rz: a2 }); }
        }
      };
    });

    /* Searchlights off the roof of the den, sweeping the sky in the krewe's
       three colours and crossing over the square. */
    Rigs.register('parade_beams', function (spec) {
      var pts = spec.points, C = ['#b07aff', '#5affa0', '#ffe07a'];
      return {
        radius: 200,
        draw: function (pen, t) {
          for (var i = 0; i < pts.length; i++) {
            var p = pts[i], a = Math.sin(t * 0.23 + i * 2.1) * 0.9 + (spec.face || 0), lean = 0.5 + Math.sin(t * 0.31 + i * 1.4) * 0.32, L = 210;
            var q = [p[0] + Math.sin(a) * Math.sin(lean) * L, p[1] + Math.cos(lean) * L, p[2] + Math.cos(a) * Math.sin(lean) * L];
            pen.rod(p, q, 9, C[i % 3], { a: 0.055, m: 'neon' });
            pen.rod(p, q, 4, C[i % 3], { a: 0.075, m: 'neon' });
            var g = child(frame(p, a), [0, 0, 0], lean, 0, 0);
            pen.part(g, 'cyl', [0, 0, 0], [3.4, 3.6, 3.4], IRON, { m: 'metal' });
            pen.part(g, 'cyl', [0, 1.9, 0], [3.0, 0.2, 3.0], C[i % 3], { m: 'neon' });
            pen.part(frame([p[0], p[1] - 2.2, p[2]], a), 'box', [0, 0, 0], [4.4, 1.4, 1.2], IRON);
          }
        }
      };
    });

    /* The mask over the den's doors looks down to see who is coming in. */
    Rigs.register('parade_doormask', function (spec) {
      return {
        radius: 24,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 260) return;
          var f = frame(spec.p, spec.yaw), e = pen.eye || spec.p, v = Rigs.local(f, [e[0] - f.p[0], e[1] - f.p[1], e[2] - f.p[2]]), m = Math.hypot(v[0], v[1], v[2]) || 1;
          var x = clamp(v[0] / m, -1, 1) * 1.1, y = clamp(v[1] / m, -1, 1) * 0.7, bl = (t % 7.3) < 0.24;
          for (var s = -1; s <= 1; s += 2) {
            pen.part(f, 'sph', [s * 5.3, 0.2, 0], [6.6, bl ? 0.7 : 4.0, 1.2], bl ? GOLD : '#fff8e0', { rz: s * 0.14, m: 'neon' });
            if (!bl) {
              pen.part(f, 'sph', [s * 5.3 + x, 0.2 + y, 0.5], [2.5, 2.9, 1.0], '#1fb455');
              pen.part(f, 'sph', [s * 5.3 + x, 0.2 + y, 0.8], [1.3, 1.7, 0.8], '#1c1030');
            }
          }
        }
      };
    });

    /* Steam off the gumbo, and the smell of it, over a manhole or two. */
    Rigs.register('parade_grates', function (spec) {
      var pts = spec.points, C = ['#c8a0ff', '#ff9ad8', '#9ae8ff', '#ffe0a0'];
      return {
        radius: spec.r || 100,
        draw: function (pen, t) {
          for (var i = 0; i < pts.length; i++) {
            var p = pts[i], d = pen.away(p);
            if (d > 120) continue;
            for (var k = 0; k < 5; k++) {
              var u = (t * 0.2 + k / 5 + i * 0.3) % 1, s = 1.4 + u * 4.2;
              pen.part(frame([p[0] + Math.sin(t * 0.6 + i + k) * u * 1.8, p[1] + u * 8.5, p[2] + Math.cos(t * 0.5 + k * 2) * u * 1.4], 0), 'sph', [0, 0, 0], [s, s * 0.9, s], C[i % 4], { a: 0.17 * (1 - u) });
            }
          }
        }
      };
    });

  // ============================================================ the infected
  var Z = global.Zombies;
  if (Z && Z.wardrobe) {
    var D = Z.dress, CLASSIC = D.CLASSIC;
    var shirt = D.shirt, pants = D.pants, hat = D.hat, hair = D.hair;
    global.Zombies.wardrobe('parade', [
      CLASSIC,
      // a feathered dancer: sequins, and a fan of plumes as wide as her arms
      { shirt: shirt('#ff3f9e', '#6fae55', { sleeves: 0.0, weave: 'sequins' }), pants: pants('#ff3f9e', { length: 0.18, weave: 'sequins' }),
        hat: hat([{ t: 'box', p: [0, 0.02, 0.1], s: [1.7, 0.36, 1.6], c: '#ffc02e', m: 'metal' }, { t: 'gem', p: [0, 0.14, 0.94], s: [0.5, 0.5, 0.3], c: '#22c8ea', m: 'neon' },
                  { t: 'feather', p: [0, 1.6, -0.3], s: [0.9, 3.0, 0.16], c: '#ff3f9e' }, { t: 'feather', p: [0.8, 1.45, -0.3], s: [0.86, 2.8, 0.16], c: '#ffc02e', r: [0, 0, -0.42] },
                  { t: 'feather', p: [-0.8, 1.45, -0.3], s: [0.86, 2.8, 0.16], c: '#ffc02e', r: [0, 0, 0.42] }, { t: 'feather', p: [1.5, 1.0, -0.3], s: [0.8, 2.5, 0.16], c: '#7a30d8', r: [0, 0, -0.86] },
                  { t: 'feather', p: [-1.5, 1.0, -0.3], s: [0.8, 2.5, 0.16], c: '#7a30d8', r: [0, 0, 0.86] }]) },
      // a jester, bells and all
      { shirt: shirt('#7a30d8', '#1fb455', { weave: 'parade_motley' }), pants: pants('#7a30d8', { stripe: '#ffc02e' }),
        hat: hat([{ t: 'cyl', p: [0, 0.06, 0], s: [1.72, 0.4, 1.66], c: '#ffc02e' }, { t: 'cone', p: [0.72, 0.86, 0], s: [0.9, 1.7, 0.9], c: '#1fb455', r: [0, 0, -0.75] },
                  { t: 'cone', p: [-0.72, 0.86, 0], s: [0.9, 1.7, 0.9], c: '#7a30d8', r: [0, 0, 0.75] }, { t: 'cone', p: [0, 1.0, -0.2], s: [0.9, 1.8, 0.9], c: '#ff3f9e', r: [-0.2, 0, 0] },
                  { t: 'sph', p: [1.36, 1.44, 0], s: [0.42, 0.42, 0.42], c: '#ffc02e', m: 'metal' }, { t: 'sph', p: [-1.36, 1.44, 0], s: [0.42, 0.42, 0.42], c: '#ffc02e', m: 'metal' },
                  { t: 'ruffle', p: [0, -1.34, 0.05], s: [2.7, 0.44, 2.3], c: '#f6f0ff' }]) },
      // a king of the krewe: ermine, a crown, a beard on a string
      { shirt: shirt('#6a1fb0', '#6a1fb0', { stripe: '#fff4e0', weave: 'sp_tweed' }), pants: pants('#fff4e0', { cuff: '#ffc02e' }),
        hat: hat([{ t: 'spikecrown', p: [0, 0.42, 0], s: [1.8, 1.1, 1.8], c: '#ffc02e', m: 'metal' }, { t: 'sph', p: [0, 0.3, 0], s: [1.3, 0.8, 1.3], c: '#c4182e' },
                  { t: 'beard', p: [0, -1.12, 0.62], s: [1.3, 1.1, 0.4], c: '#f0e8dc' }, { t: 'ruffle', p: [0, -1.5, 0.04], s: [3.0, 0.5, 2.3], c: '#fff8ee' },
                  { t: 'doubloon', p: [0, -2.2, 0.62], s: [0.7, 0.7, 0.12], c: '#ffc02e', m: 'metal' }]) },
      // the skeleton in the leotard
      { shirt: shirt('#1c1830', '#1c1830', { decal: 'parade_ribs' }), pants: pants('#1c1830', { stripe: '#f6f0ff' }),
        hat: hat([{ t: 'flower', p: [0.5, 0.2, 0.55], s: [0.8, 0.8, 0.2], c: '#ff3f9e' }, { t: 'flower', p: [-0.16, 0.34, 0.66], s: [0.9, 0.9, 0.2], c: '#ffc02e' }, { t: 'flower', p: [-0.76, 0.14, 0.5], s: [0.76, 0.76, 0.2], c: '#e02a3a' },
                  { t: 'leaf', p: [0.95, 0.06, 0.3], s: [0.3, 0.8, 0.1], c: '#1fb455', r: [0, 0, -1.2] }, { t: 'leaf', p: [-1.1, 0.02, 0.3], s: [0.3, 0.8, 0.1], c: '#1fb455', r: [0, 0, 1.2] }]) },
      // a brass player out of one of the high-school bands
      { shirt: shirt('#c4182e', '#c4182e', { decal: 'tux', stripe: '#ffc02e' }), pants: pants('#f6f0ff', { stripe: '#c4182e' }),
        hat: hat([{ t: 'cyl', p: [0, 0.6, 0], s: [1.5, 1.3, 1.5], c: '#c4182e' }, { t: 'cyl', p: [0, 0.08, 0], s: [1.62, 0.26, 1.62], c: '#ffc02e' }, { t: 'box', p: [0, 0.02, 0.92], s: [1.3, 0.12, 0.6], c: '#1c1830' },
                  { t: 'feather', p: [0, 1.9, 0.5], s: [0.6, 1.5, 0.16], c: '#f6f0ff' }, { t: 'doubloon', p: [0, 0.66, 0.78], s: [0.7, 0.7, 0.14], c: '#ffc02e', m: 'metal' }]) },
      // somebody who came as a crawfish
      { shirt: shirt('#e83a2a', '#e83a2a', { stripes: 4, stripe: '#b82418' }), pants: pants('#e83a2a', { stripe: '#b82418' }),
        hat: hat([{ t: 'rbox', p: [0, 0.16, -0.12], s: [1.86, 0.9, 1.8], c: '#e83a2a' }, { t: 'box', p: [0.46, 0.9, 0.4], s: [0.2, 0.7, 0.2], c: '#b82418' }, { t: 'box', p: [-0.46, 0.9, 0.4], s: [0.2, 0.7, 0.2], c: '#b82418' },
                  { t: 'sph', p: [0.46, 1.36, 0.42], s: [0.56, 0.56, 0.56], c: '#ffffff' }, { t: 'sph', p: [-0.46, 1.36, 0.42], s: [0.56, 0.56, 0.56], c: '#ffffff' },
                  { t: 'sph', p: [0.46, 1.38, 0.66], s: [0.24, 0.24, 0.16], c: '#1c1830' }, { t: 'sph', p: [-0.46, 1.38, 0.66], s: [0.24, 0.24, 0.16], c: '#1c1830' },
                  { t: 'box', p: [0.34, 1.1, 1.0], s: [0.1, 0.1, 2.2], c: '#ff8a6a', r: [-0.5, 0.3, 0] }, { t: 'box', p: [-0.34, 1.1, 1.0], s: [0.1, 0.1, 2.2], c: '#ff8a6a', r: [-0.5, -0.3, 0] }]) },
      // and somebody down for the weekend, in every bead she caught
      { shirt: shirt('#ffe08a', '#7fb069', { sleeves: 0.25, decal: 'flowers' }), pants: pants('#3f74e0', { length: 0.4, weave: 'denim' }),
        hair: hair([{ p: [0, 0.34, -0.06], s: [1.1, 0.5, 1.08], c: '#e0a050' }, { p: [0, 0.0, -0.5], s: [1.0, 1.0, 0.4], c: '#e0a050' }]),
        hat: hat([{ t: 'box', p: [0, -0.02, 0.8], s: [1.66, 0.14, 1.0], c: '#1fb455' }, { t: 'box', p: [0, 0.04, 0.05], s: [1.7, 0.3, 1.66], c: '#1fb455' }, { t: 'box', p: [0, -0.5, 0.74], s: [1.44, 0.4, 0.14], c: '#ff3f9e' },
                  { t: 'torus', p: [0, -1.62, 0.12], s: [2.0, 1.6, 1.9], c: '#a050ff', r: [0.4, 0, 0], m: 'metal' }, { t: 'torus', p: [0, -1.8, 0.16], s: [2.3, 1.6, 2.1], c: '#ffd23a', r: [0.46, 0, 0], m: 'metal' },
                  { t: 'torus', p: [0, -2.0, 0.2], s: [2.6, 1.6, 2.2], c: '#2fe070', r: [0.52, 0, 0], m: 'metal' }]) }
    ]);

    /* And when the band strikes up they dance.  They cannot help it: hands
       up, hands out, a hip to the left and a hip to the right, two beats a
       second, all the way to the floor.  (Only the look of them: where they
       are is the server's business, and the ones already at your throat keep
       their minds on it.) */
    var plain = Z.build, A = Z.ANIM;
    Z.build = function (z, area, time, dt, deathAge, dummy, fx) {
      var on = area === 'parade' && !deathAge && !dummy && typeof show !== 'undefined' ? show.on : 0;
      if (on < 0.05 || z.kind === 'mite' || (z.anim !== A.WALK && z.anim !== A.RUN && z.anim !== 0)) return plain(z, area, time, dt, deathAge, dummy, fx);
      var t = global.Rigs ? global.Rigs.clock() : time, b = beat(t), n = Math.floor(b), k = b - n, seed = Math.floor((z.seed || 0) * 8);
      var step = (n + seed) % 4, hop = Math.sin(k * Math.PI), side = (n % 2 ? 1 : -1) * Math.sin(k * Math.PI) * 0.62 * on;
      var yaw = z.yaw + ((n + seed) % 2 ? 0.42 : -0.42) * hop * on + (step === 3 ? (k < 0.5 ? 0.5 : -0.5) * on * hop : 0);
      var was = [z.pos, z.yaw, z.anim];
      z.pos = [z.pos[0] + Math.cos(z.yaw) * side, z.pos[1] + hop * 0.55 * on, z.pos[2] - Math.sin(z.yaw) * side];
      z.yaw = yaw;
      if (on > 0.5) z.anim = step < 2 ? A.THROW : (step === 2 ? A.SCREAM : A.RUN);
      try { return plain(z, area, time, dt, deathAge, dummy, fx); } finally { z.pos = was[0]; z.yaw = was[1]; z.anim = was[2]; }
    };
  }
  }

  // ==== arrival and picture ====
  // (placeholders: the film for this place, and its picture, go here)
  var Intro = global.AreaIntro;
  if (Intro) {
    var K = Intro.kit;
    Intro.register('parade', {
      tagline: 'Carnival midnight. The parade has stopped. The infected have not.',
      accent: '#ffb83a',
      cues: [[0.3, 'll_parade_cheer', 0.8], [2.4, 'll_parade_groan', 0.9]],
      setup: function (r) {
        var d = { bits: [] }, C = ['#ff5ab0', '#ffc83a', '#3ae08a', '#8a5aff', '#4ad8ff'];
        for (var i = 0; i < 130; i++) d.bits.push({ x: r() * K.VW, y: r() * K.VH, v: 60 + r() * 120, p: r() * 6, c: C[i % 5], s: 6 + r() * 9 });
        return d;
      },
      draw: function (ctx, t, d) {
        var g = ctx.createLinearGradient(0, 0, 0, K.VH);
        g.addColorStop(0, '#2c1e86'); g.addColorStop(0.7, '#8636a0'); g.addColorStop(1, '#3a1c5a');
        ctx.fillStyle = g; ctx.fillRect(0, 0, K.VW, K.VH);
        d.bits.forEach(function (b) {
          ctx.save(); ctx.translate((b.x + Math.sin(t + b.p) * 20) % K.VW, (b.y + t * b.v) % K.VH); ctx.rotate(t * 3 + b.p);
          ctx.fillStyle = b.c; ctx.fillRect(-b.s / 2, -b.s / 4, b.s, b.s / 2); ctx.restore();
        });
      },
      title: function (ctx, t, d, run) {
        var name = (run.info.name || 'Parade Night').toUpperCase(), k = K.outBack(K.seg(t, 0.4, 1.2));
        if (k <= 0) return;
        ctx.save(); ctx.translate(800, 400); ctx.scale(k, k); ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.font = '900 ' + K.fitSize(ctx, name, '900 #px ' + K.HEAVY, 150, 1300, 0.05) + 'px ' + K.HEAVY;
        ctx.fillStyle = '#1c1030'; ctx.fillText(name, 6, 8); ctx.fillStyle = '#ffd86a'; ctx.fillText(name, 0, 0);
        ctx.restore();
      }
    });
  }
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    Thumbs.registerWorld('ll_parade', {
      camera: [[24, 16, 46], [0, 9, -30], 58],
      sky: { top: '#2c1e86', horizon: '#8636a0', sun: [0.34, 0.5, -0.6], clouds: 0.16, tint: '#ffd6ee' },
      build: function (parts, k) {
        k.box([0, -0.5, -30], [320, 1, 300], '#665e9a', { st: 1 });
        k.box([-14, 11, -34], [26, 22, 18], '#fff4e4');
        k.box([-14, 24, -34], [30, 4, 22], '#ffc02e');
        k.survivor(10, 14, Math.PI, 0, 0);
        k.survivor(18, 16, Math.PI + 0.3, 1, 0);
        k.horde(10, -30, 30, -24, -2, 0.1, 'parade', 10);
      }
    });
  }
})(window);
