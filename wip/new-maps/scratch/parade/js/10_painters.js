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

    // ---- puddles with the floats' lights lying in them, streaked
    [[11, ['#ff4ab0', '#ffc24a', '#8a5aff']], [29, ['#3af2a0', '#ffc24a', '#ff5a3a']],
     [47, ['#4ad8ff', '#c45aff', '#ffd86a']]].forEach(function (p, k) {
      paint('parade_puddle' + (k + 1), function (c) {
        var r = rnd(p[0] * 977 + 5), k2;
        c.save();
        c.beginPath();
        for (var i = 0; i <= 26; i++) {
          var a = i / 26 * TAU;
          var rr = 44 + Math.sin(a * 3 + p[0]) * 8 + Math.sin(a * 5 + p[0] * 2) * 5;
          var x = 64 + Math.cos(a) * rr * 1.25, y = 64 + Math.sin(a) * rr * 0.92;
          if (i) c.lineTo(x, y); else c.moveTo(x, y);
        }
        c.closePath();
        c.fillStyle = 'rgba(22,16,48,0.86)';
        c.fill();
        c.clip();
        for (k2 = 0; k2 < 11; k2++) {
          var sx = 10 + r() * 108, w = 3 + r() * 8, top = 8 + r() * 30, len = 50 + r() * 60;
          var col = p[1][k2 % 3];
          var g2 = c.createLinearGradient(0, top, 0, top + len);
          g2.addColorStop(0, col); g2.addColorStop(1, 'rgba(0,0,0,0)');
          c.globalAlpha = 0.75;
          c.fillStyle = g2;
          for (var y2 = top; y2 < top + len; y2 += 5) c.fillRect(sx - w / 2 + Math.sin(y2 * 0.35 + k2) * 2.6, y2, w, 3.6);
        }
        c.globalAlpha = 0.5;
        c.strokeStyle = '#d8c8ff'; c.lineWidth = 1.2;
        for (k2 = 0; k2 < 3; k2++) { c.beginPath(); c.ellipse(40 + k2 * 24, 44 + k2 * 17, 9 + k2 * 3, 4 + k2, 0, 0, TAU); c.stroke(); }
        c.restore();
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
//@@PAINTERS_MORE@@
  }

