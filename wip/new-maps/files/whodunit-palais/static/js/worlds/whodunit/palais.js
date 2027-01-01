/* The Palais des Illusions (app/game/maps/events/whodunit/palais.py): its
   mirrors, which are real ones; what moves in it, in front of the glass and
   behind it; its phantoms' client half; its arrival and its picture. */
(function (global) {
  'use strict';
  var Rigs = global.Rigs, W = global.WdRig;
  var GOLD = '#e8b83a', GOLD_DARK = '#a87c1e', ABSINTHE = '#7ac84a', ABSINTHE_DARK = '#2f7a4a', VIOLET = '#7a4ac8';
  var CRIMSON = '#a81e34', CREAM = '#f2e4c4', TEAL = '#1f8a8a', IRON = '#1f4a3c', BRASS = '#d8a83c', LAMP = '#fff0b8';
  var INK = '#1a1628', ROSE = '#e87aa0';
  var TAU = Math.PI * 2;

  // ============================================================ painters
  var T = global.Textures;
  if (T && T.registerPainter) (function () {
    var paint = T.registerPainter;
    function fill(c, col, x, y, w, h) { c.fillStyle = col; c.fillRect(x || 0, y || 0, w || 128, h || 128); }
    function curve(c, col, w, pts) {
      c.strokeStyle = col; c.lineWidth = w; c.lineCap = 'round'; c.beginPath();
      c.moveTo(pts[0], pts[1]);
      for (var i = 2; i < pts.length; i += 6) c.bezierCurveTo(pts[i], pts[i + 1], pts[i + 2], pts[i + 3], pts[i + 4], pts[i + 5]);
      c.stroke();
    }
    function disc(c, col, x, y, r, r2) { c.fillStyle = col; c.beginPath(); c.ellipse(x, y, r, r2 || r, 0, 0, TAU); c.fill(); }
    function poly(c, col, pts) {
      c.fillStyle = col; c.beginPath(); c.moveTo(pts[0], pts[1]);
      for (var i = 2; i < pts.length; i += 2) c.lineTo(pts[i], pts[i + 1]);
      c.closePath(); c.fill();
    }
    function star(c, col, x, y, r, r2, n, turn) {
      var p = [];
      for (var i = 0; i < n * 2; i++) {
        var a = i * Math.PI / n + (turn || 0), q = i % 2 ? r2 : r;
        p.push(x + Math.sin(a) * q, y - Math.cos(a) * q);
      }
      poly(c, col, p);
    }
    function words(c, text, y, size, col, w) {
      c.fillStyle = col; c.textAlign = 'center'; c.textBaseline = 'middle';
      for (var s = size; s > 6; s--) { c.font = 'bold ' + s + 'px Georgia, serif'; if (c.measureText(text).width <= (w || 116)) break; }
      c.fillText(text, 64, y);
    }

    // ---- floors and ceilings: lilies and whiplash, ice, stars
    paint('pal_lilies', function (c) {
      fill(c, '#efe6da');
      c.strokeStyle = '#cdbfae'; c.lineWidth = 2; c.strokeRect(1, 1, 126, 126);
      for (var k = 0; k < 4; k++) {
        c.save(); c.translate(64, 64); c.rotate(k * Math.PI / 2); c.translate(-64, -64);
        curve(c, '#7fb0a2', 4, [64, 64, 64, 34, 92, 38, 94, 14, 96, 4, 80, 2, 78, 14]);
        curve(c, '#c8a04a', 2.4, [64, 60, 44, 40, 40, 24, 20, 20]);
        disc(c, '#a8cdb8', 100, 28, 13, 9); disc(c, '#efe6da', 104, 24, 4, 3);
        disc(c, '#e0a0b0', 20, 20, 6); disc(c, '#f6e2c0', 20, 20, 2.6);
        c.restore();
      }
      star(c, '#c8a04a', 64, 64, 15, 6, 8); disc(c, '#7fb0a2', 64, 64, 5);
    });
    paint('pal_ice', function (c) {
      fill(c, '#e2f2f8');
      var g = c.createLinearGradient(0, 0, 128, 128); g.addColorStop(0, 'rgba(120,190,225,0.5)'); g.addColorStop(0.5, 'rgba(255,255,255,0)');
      g.addColorStop(1, 'rgba(120,190,225,0.42)'); c.fillStyle = g; c.fillRect(0, 0, 128, 128);
      star(c, 'rgba(110,180,215,0.6)', 64, 64, 46, 12, 6); star(c, '#ffffff', 64, 64, 30, 8, 6, 0.52); disc(c, '#8ac8e4', 64, 64, 6);
      c.strokeStyle = '#a4d2e6'; c.lineWidth = 3; c.strokeRect(1.5, 1.5, 125, 125);
    });
    paint('pal_star', function (c) {
      c.clearRect(0, 0, 128, 128);
      c.strokeStyle = 'rgba(60,30,120,0.55)'; c.lineWidth = 5; c.strokeRect(8, 8, 112, 112);
      star(c, 'rgba(70,40,140,0.75)', 64, 64, 44, 17, 8); star(c, 'rgba(255,255,255,0.8)', 64, 64, 26, 10, 8, Math.PI / 8);
      disc(c, 'rgba(232,184,58,0.95)', 64, 64, 7);
      [[18, 18], [110, 18], [18, 110], [110, 110]].forEach(function (p) { disc(c, 'rgba(232,184,58,0.9)', p[0], p[1], 5); });
    });
    paint('pal_stars', function (c) {
      fill(c, '#1c1650');
      var s = 7; function r() { s = (s * 16807) % 2147483647; return s / 2147483647; }
      for (var i = 0; i < 46; i++) { var b = r(); disc(c, b > 0.75 ? '#ffe8a0' : '#c8ccff', r() * 128, r() * 128, 0.5 + b * 1.3); }
      star(c, '#ffd86a', 30, 38, 10, 3, 4); star(c, '#fff4c8', 96, 88, 13, 4, 4); star(c, '#ffd86a', 92, 24, 6, 2, 4);
      disc(c, '#ffe8a0', 34, 98, 11); disc(c, '#1c1650', 39, 95, 10);
    });
    paint('pal_grille', function (c) {
      fill(c, '#5a8a52');
      for (var i = 0; i < 4; i++) for (var j = 0; j < 4; j++) {
        c.strokeStyle = '#2f5a34'; c.lineWidth = 3; c.beginPath(); c.arc(16 + i * 32, 16 + j * 32, 12, 0, TAU); c.stroke();
        disc(c, '#e8c860', 16 + i * 32, 16 + j * 32, 3);
      }
      c.strokeStyle = '#2f5a34'; c.lineWidth = 2;
      for (i = 0; i <= 4; i++) { c.beginPath(); c.moveTo(i * 32, 0); c.lineTo(i * 32, 128); c.moveTo(0, i * 32); c.lineTo(128, i * 32); c.stroke(); }
    });
    paint('pal_zellij', function (c) {
      fill(c, '#1d5fb8');
      for (var i = 0; i < 3; i++) for (var j = 0; j < 3; j++) {
        var x = 21 + i * 43, y = 21 + j * 43;
        star(c, '#f4ead0', x, y, 20, 12, 8); star(c, '#12a0a0', x, y, 13, 7, 8, Math.PI / 8); disc(c, GOLD, x, y, 3.6);
      }
    });

    // ---- what the walls are hung with: tall panels, drawn ``k`` times as
    // high as they are wide (so that on the wall a circle is one)
    function tall(name, k, fn) { paint(name, function (c) { c.save(); c.scale(1, 1 / k); fn(c, 128 * k); c.restore(); }); }
    function both(c, fn) { fn(c); c.save(); c.translate(128, 0); c.scale(-1, 1); fn(c); c.restore(); }
    function frame_(c, H, col, w, at) { c.strokeStyle = col; c.lineWidth = w; c.strokeRect(at, at, 128 - 2 * at, H - 2 * at); }
    function bloom(c, x, y, r, n, petal, heart, from, to) {          // a flower of ``n`` petals, or part of one
      from = from === undefined ? 0 : from; to = to === undefined ? TAU : to;
      for (var i = 0; i < n; i++) {
        var a = from + (to - from) * (n > 1 && to - from < 6 ? i / (n - 1) : i / n);
        c.save(); c.translate(x, y); c.rotate(a); c.fillStyle = petal; c.beginPath(); c.ellipse(0, -r * 0.62, r * 0.26, r * 0.62, 0, 0, TAU); c.fill();
        c.strokeStyle = 'rgba(60,30,60,0.22)'; c.lineWidth = 1; c.stroke(); c.restore();
      }
      disc(c, heart, x, y, r * 0.3);
    }
    function rose(c, x, y, r, a, b) { disc(c, a, x, y, r); c.strokeStyle = b; c.lineWidth = r * 0.22; for (var i = 0; i < 3; i++) { c.beginPath(); c.arc(x, y, r * (0.78 - i * 0.26), i * 2.1, i * 2.1 + 4.2); c.stroke(); } }
    function sprig(c, x, y, a, l, col) { c.save(); c.translate(x, y); c.rotate(a); c.fillStyle = col; c.beginPath(); c.moveTo(0, 0); c.quadraticCurveTo(l * 0.36, -l * 0.5, 0, -l); c.quadraticCurveTo(-l * 0.36, -l * 0.5, 0, 0); c.fill(); c.restore(); }
    tall('pal_w_lily', 2.1, function (c, H) {
      var g = c.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#2aa49c'); g.addColorStop(1, '#136068'); c.fillStyle = g; c.fillRect(0, 0, 128, H);
      frame_(c, H, '#0e4a52', 6, 3); frame_(c, H, '#e8b83a', 2.4, 9);
      both(c, function () {
        curve(c, '#e8b83a', 4, [63, H - 16, 62, H - 90, 20, H - 96, 20, H - 156, 20, H - 196, 52, H - 200, 52, H - 172, 52, H - 156, 36, H - 156, 36, H - 168]);
        curve(c, '#a8d86a', 3, [60, H - 16, 50, H - 60, 22, H - 52, 18, H - 30]);
        curve(c, '#f6dc8a', 2, [64, H - 60, 62, H - 130, 46, H - 150, 62, 96]);
        sprig(c, 20, H - 120, -0.5, 34, '#7ac84a'); sprig(c, 26, H - 92, -1.2, 26, '#4aa85a'); sprig(c, 18, H - 30, -0.9, 20, '#7ac84a');
        disc(c, '#f8f0e0', 20, 30, 7); disc(c, '#e87aa0', 20, 30, 3.4);
      });
      bloom(c, 64, 92, 46, 9, '#fbeef0', '#f2c84a', -1.5, 1.5); bloom(c, 64, 92, 32, 6, '#f2b0c4', '#f2c84a', -1.15, 1.15);
      bloom(c, 64, H - 150, 20, 7, '#fff6e0', '#e8b83a', -1.5, 1.5);
      star(c, '#e8b83a', 64, 26, 10, 4, 8);
    });
    tall('pal_w_frost', 2.0, function (c, H) {
      var g = c.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#dff4fc'); g.addColorStop(0.55, '#9ed2ea'); g.addColorStop(1, '#6eb0d4'); c.fillStyle = g; c.fillRect(0, 0, 128, H);
      function frond(x, y, a, l, n) {
        var x2 = x + Math.sin(a) * l, y2 = y - Math.cos(a) * l; c.strokeStyle = 'rgba(255,255,255,0.92)'; c.lineWidth = 0.7 + n * 0.8;
        c.beginPath(); c.moveTo(x, y); c.quadraticCurveTo(x + Math.sin(a - 0.3) * l * 0.5, y - Math.cos(a - 0.3) * l * 0.5, x2, y2); c.stroke();
        if (n > 0) for (var k = 1; k < 7; k++) { var u = k / 7; frond(x + (x2 - x) * u, y + (y2 - y) * u, a + 0.85, l * 0.34 * (1.1 - u), n - 2); frond(x + (x2 - x) * u, y + (y2 - y) * u, a - 0.85, l * 0.34 * (1.1 - u), n - 2); }
      }
      both(c, function () { frond(4, H - 4, 0.28, 150, 3); frond(4, H - 4, 0.95, 74, 2); frond(2, H - 120, 0.5, 84, 2); frond(6, 6, 2.5, 46, 2); });
      [[64, 60, 20], [30, 96, 9], [98, 110, 9], [64, 140, 11]].forEach(function (q) { star(c, '#ffffff', q[0], q[1], q[2], q[2] * 0.2, 6); star(c, '#ffffff', q[0], q[1], q[2] * 0.6, q[2] * 0.16, 6, 0.52); });
      frame_(c, H, '#4a92bc', 5, 2.5); frame_(c, H, '#f4fdff', 2, 8);
    });
    tall('pal_w_damask', 1.7, function (c, H) {
      fill(c, '#a01c36', 0, 0, 128, H);
      [[64, H * 0.25], [0, H * 0.5], [128, H * 0.5], [64, H * 0.75], [0, 0], [128, 0], [0, H], [128, H]].forEach(function (q) {
        c.save(); c.translate(q[0], q[1]);
        c.strokeStyle = '#c83a50'; c.lineWidth = 3; c.beginPath(); c.moveTo(0, -H * 0.24); c.bezierCurveTo(40, -H * 0.16, 52, -14, 32, 20); c.bezierCurveTo(22, H * 0.15, 6, H * 0.2, 0, H * 0.24);
        c.bezierCurveTo(-6, H * 0.2, -22, H * 0.15, -32, 20); c.bezierCurveTo(-52, -14, -40, -H * 0.16, 0, -H * 0.24); c.stroke();
        for (var i = 0; i < 5; i++) sprig(c, 0, 20, (i - 2) * 0.55, 42, i % 2 ? '#7a1028' : '#c83a50');
        for (i = 0; i < 3; i++) sprig(c, 0, 16, Math.PI + (i - 1) * 0.6, 26, '#7a1028');
        disc(c, '#e8b83a', 0, 18, 4.4); disc(c, '#e8b83a', 0, -34, 2.6);
        c.restore();
      });
      frame_(c, H, '#5a0c1c', 6, 3); frame_(c, H, '#e8b83a', 2.2, 8);
    });
    tall('pal_w_cafe', 1.5, function (c, H) {
      fill(c, '#d8583e', 0, 0, 128, H); frame_(c, H, '#7a2418', 6, 3); frame_(c, H, '#f6c86a', 2.4, 9);
      c.save(); c.beginPath(); c.ellipse(64, H * 0.48, 44, 62, 0, 0, TAU); c.fillStyle = '#fbe9c4'; c.fill(); c.strokeStyle = '#e8b83a'; c.lineWidth = 5; c.stroke(); c.restore();
      fill(c, '#3a6a3a', 42, H * 0.48 - 34, 13, 62); fill(c, '#3a6a3a', 45.5, H * 0.48 - 50, 6, 18); fill(c, '#f2e0b0', 42, H * 0.48 - 8, 13, 18);
      c.fillStyle = '#8ad84a'; c.beginPath(); c.moveTo(66, H * 0.48 - 8); c.lineTo(94, H * 0.48 - 8); c.lineTo(84, H * 0.48 + 14); c.lineTo(76, H * 0.48 + 14); c.closePath(); c.fill();
      c.strokeStyle = '#9ab0b8'; c.lineWidth = 2; c.beginPath(); c.moveTo(64, H * 0.48 - 22); c.lineTo(76, H * 0.48 + 14); c.moveTo(96, H * 0.48 - 22); c.lineTo(84, H * 0.48 + 14); c.moveTo(80, H * 0.48 + 14); c.lineTo(80, H * 0.48 + 28); c.moveTo(70, H * 0.48 + 28); c.lineTo(90, H * 0.48 + 28); c.stroke();
      c.strokeStyle = '#8a949c'; c.lineWidth = 2.6; c.beginPath(); c.moveTo(58, H * 0.48 - 23); c.lineTo(102, H * 0.48 - 23); c.stroke(); fill(c, '#ffffff', 76, H * 0.48 - 31, 9, 7);
      both(c, function () {
        curve(c, '#5a7a2a', 3.4, [14, H - 14, 8, H - 60, 30, H - 50, 20, H - 90, 10, H - 130, 16, 60, 24, 22]);
        for (var i = 0; i < 5; i++) sprig(c, 14 + (i % 2) * 8, H - 26 - i * 30, i % 2 ? 0.9 : -0.9, 17, i % 2 ? '#7ac84a' : '#4a8a3a');
        for (i = 0; i < 9; i++) disc(c, i % 2 ? '#6a2a7a' : '#8a3a9a', 30 + (i % 3) * 7 + Math.floor(i / 3) * 3, 22 + Math.floor(i / 3) * 7, 4);
      });
    });
    tall('pal_w_wood', 1.6, function (c, H) {
      fill(c, '#7a4a2a', 0, 0, 128, H); var i;
      for (i = 0; i < 26; i++) { c.strokeStyle = i % 2 ? 'rgba(50,24,10,0.35)' : 'rgba(220,160,100,0.18)'; c.lineWidth = 1 + (i % 3); c.beginPath(); c.moveTo(i * 5, 0); c.bezierCurveTo(i * 5 + 7, H * 0.3, i * 5 - 6, H * 0.6, i * 5 + 3, H); c.stroke(); }
      fill(c, 'rgba(40,18,8,0.55)', 14, 14, 100, H - 28); fill(c, '#8f5a34', 19, 19, 90, H - 38); c.strokeStyle = '#d8a86a'; c.lineWidth = 2; c.strokeRect(19, 19, 90, H - 38);
      both(c, function () { curve(c, '#e8c88a', 3, [64, H - 34, 62, H - 90, 30, H - 84, 30, H - 120, 30, H - 146, 54, H - 146, 52, H - 126]); sprig(c, 32, H - 110, -0.6, 22, '#c8863a'); sprig(c, 50, H - 70, 0.7, 20, '#c8863a'); });
      star(c, '#e8c88a', 64, 62, 24, 9, 8); star(c, '#5a2e16', 64, 62, 14, 5, 8, 0.39); disc(c, '#e8c88a', 64, 62, 4);
    });
    tall('pal_w_rose', 1.6, function (c, H) {
      for (var i = 0; i < 8; i++) fill(c, i % 2 ? '#f8d4de' : '#f2b6c8', i * 16, 0, 16.5, H);
      for (i = 0; i < 4; i++) for (var j = 0; j < 5; j++) if (j > 0) rose(c, 24 + i * 32 - (j % 2) * 16, 34 + j * 36, 4.6, '#e0587e', '#f8a8be');
      both(c, function () {
        curve(c, '#5a9a5a', 3, [4, 20, 20, 58, 46, 62, 64, 40]);
        [[10, 30, 7], [22, 45, 8], [38, 53, 8], [53, 49, 7]].forEach(function (q, k) { sprig(c, q[0], q[1], k - 2, 15, '#6ab06a'); rose(c, q[0], q[1], q[2], k % 2 ? '#fff0f2' : '#d83a66', k % 2 ? '#f0a0b6' : '#8a1a3a'); });
        curve(c, '#8a5ac8', 5, [64, 26, 40, 4, 28, 24, 58, 28]); curve(c, '#8a5ac8', 4, [62, 28, 50, 50, 56, 62, 46, 78]);
      });
      disc(c, '#6a3aa8', 64, 27, 6); frame_(c, H, '#c87a94', 4, 2);
    });
    tall('pal_w_night', 2.0, function (c, H) {
      fill(c, '#221250', 0, 0, 128, H); var hues = ['#ff4a7a', '#ffb03a', '#4ae07a', '#3ac8f0', '#8a5aff', '#d84af0'], k, r;
      [[64, H * 0.3, 58], [64, H * 0.76, 44]].forEach(function (q) {
        for (r = 3; r > 0; r--) for (k = 0; k < 12; k++) {
          var a = k * TAU / 12 + r * 0.26, R = q[2] * r / 3, w = 0.25;
          poly(c, hues[(k + r) % 6], [q[0] + Math.sin(a) * R * 0.4, q[1] - Math.cos(a) * R * 0.4, q[0] + Math.sin(a - w) * R * 0.78, q[1] - Math.cos(a - w) * R * 0.78, q[0] + Math.sin(a) * R, q[1] - Math.cos(a) * R, q[0] + Math.sin(a + w) * R * 0.78, q[1] - Math.cos(a + w) * R * 0.78]);
        }
        star(c, '#fff4c8', q[0], q[1], q[2] * 0.24, q[2] * 0.1, 12); c.strokeStyle = '#e8b83a'; c.lineWidth = 2.4; c.beginPath(); c.arc(q[0], q[1], q[2] + 1, 0, TAU); c.stroke();
      });
      for (k = 0; k < 30; k++) disc(c, '#ffe8a8', (k * 53) % 128, (k * 97) % H, 1 + (k % 3) * 0.4);
      frame_(c, H, '#e8b83a', 3, 3);
    });
    tall('pal_w_circus', 1.6, function (c, H) {
      for (var i = 0; i < 6; i++) fill(c, i % 2 ? '#fbf2d4' : '#6ab83e', i * 21.4, 0, 21.8, H);
      for (i = 0; i < 7; i++) { poly(c, i % 2 ? '#a81e34' : '#1f8a8a', [i * 18.3, 0, (i + 1) * 18.3, 0, (i + 0.5) * 18.3, 24]); poly(c, i % 2 ? '#1f8a8a' : '#a81e34', [i * 18.3, H, (i + 1) * 18.3, H, (i + 0.5) * 18.3, H - 24]); }
      var y = H * 0.5; disc(c, '#7a1424', 64, y, 45, 47); disc(c, '#fff6e6', 64, y, 40, 42);
      poly(c, '#a81e34', [24, y - 18, 8, y - 54, 46, y - 40]); poly(c, '#1f8a8a', [104, y - 18, 120, y - 54, 82, y - 40]); poly(c, '#e8b83a', [40, y - 36, 64, y - 74, 88, y - 36]);
      disc(c, '#e8b83a', 8, y - 54, 6); disc(c, '#e8b83a', 120, y - 54, 6); disc(c, '#fff6e6', 64, y - 75, 6);
      poly(c, INK, [36, y - 14, 46, y - 24, 56, y - 14, 46, y - 7]); poly(c, INK, [72, y - 14, 82, y - 24, 92, y - 14, 82, y - 7]);
      c.fillStyle = '#a81e34'; c.beginPath(); c.moveTo(34, y + 8); c.quadraticCurveTo(64, y + 24, 94, y + 8); c.quadraticCurveTo(64, y + 52, 34, y + 8); c.fill();
      c.fillStyle = '#ffffff'; c.beginPath(); c.moveTo(40, y + 12); c.quadraticCurveTo(64, y + 24, 88, y + 12); c.quadraticCurveTo(64, y + 32, 40, y + 12); c.fill();
      disc(c, '#e83a4a', 64, y - 1, 7); disc(c, 'rgba(232,90,110,0.5)', 38, y + 4, 6); disc(c, 'rgba(232,90,110,0.5)', 90, y + 4, 6);
    });
    tall('pal_w_velvet', 1.6, function (c, H) {
      for (var x = 0; x < 128; x++) { var v = 0.5 + 0.5 * Math.sin(x * 0.42) + 0.22 * Math.sin(x * 0.17 + 1); c.fillStyle = 'rgb(' + Math.round(56 + v * 52) + ',' + Math.round(22 + v * 26) + ',' + Math.round(96 + v * 62) + ')'; c.fillRect(x, 0, 1.4, H); }
      both(c, function () {
        c.fillStyle = '#5a2a8a'; c.beginPath(); c.moveTo(0, 0); c.lineTo(64, 0); c.lineTo(64, 20); c.quadraticCurveTo(34, 76, 0, 34); c.fill();
        for (var i = 0; i < 4; i++) curve(c, i % 2 ? '#7a44b0' : '#43206c', 3, [0, 8 + i * 7, 20, 30 + i * 10, 48, 24 + i * 8, 64, 2 + i * 5]);
        curve(c, '#e8b83a', 4, [0, 35, 32, 78, 50, 46, 64, 21]);
        for (i = 0; i < 9; i++) { var u = i / 9, bx = 64 * u, by = 35 + Math.sin(u * Math.PI) * 20 - u * 12; fill(c, i % 2 ? '#f6d87a' : '#c8902a', bx, by, 5, 9); }
      });
      disc(c, '#e8b83a', 64, 24, 7); fill(c, '#e8b83a', 60, 28, 8, 20); fill(c, '#c8902a', 58, 46, 12, 14);
      fill(c, '#a87c1e', 0, H - 12, 128, 12); for (x = 0; x < 16; x++) fill(c, x % 2 ? '#f6d87a' : '#c8902a', x * 8, H - 12, 8, 12);
    });
    tall('pal_w_trellis', 2.0, function (c, H) {
      fill(c, '#eef8e0', 0, 0, 128, H); c.strokeStyle = '#8ac89a'; c.lineWidth = 4; var i;
      for (i = -8; i < 12; i++) { c.beginPath(); c.moveTo(i * 26, 0); c.lineTo(i * 26 + H, H); c.moveTo(i * 26 + 128, 0); c.lineTo(i * 26 + 128 - H, H); c.stroke(); }
      both(c, function () {
        curve(c, '#4a7a3a', 4.4, [10, H, 30, H - 70, -4, H - 110, 18, H - 160, 34, H - 200, 10, 60, 40, 24]); curve(c, '#4a7a3a', 3, [18, H - 160, 44, H - 170, 52, H - 130, 62, H - 150]);
        for (i = 0; i < 11; i++) { var y = H - 10 - i * 21, x = 12 + Math.sin(i * 1.3) * 9; sprig(c, x, y, i % 2 ? 1.0 : -0.9, 20, ['#3aa04a', '#5ab84a', '#2f8a3a'][i % 3]); sprig(c, x + 4, y - 8, i % 2 ? -0.4 : 0.5, 16, '#7ac84a'); }
        [[16, H - 60], [26, H - 128], [12, H - 196], [34, 40], [50, H - 150]].forEach(function (q, k) { rose(c, q[0], q[1], 8 - (k % 2) * 1.4, ['#e8506e', '#ffc04a', '#fff4f0'][k % 3], ['#a81e44', '#d88a1a', '#f0b0c0'][k % 3]); });
      });
      frame_(c, H, '#2f7a4a', 5, 2.5);
    });
    paint('pal_w_brick', function (c) {
      fill(c, '#7a3424'); var i, j;
      for (j = 0; j < 16; j++) for (i = -1; i < 5; i++) {
        var x = i * 32 + (j % 2) * 16 + 1, band = j === 4 || j === 5, k = (i * 7 + j * 13 + 40) % 5;
        fill(c, band ? (j === 4 ? '#f2e4c4' : '#2f7a4a') : ['#b85a3e', '#a84c34', '#c06648', '#ae5238', '#b45c44'][k], x, j * 8 + 0.8, 30.4, 6.6); fill(c, 'rgba(255,255,255,0.20)', x, j * 8 + 0.8, 30.4, 1.4);
      }
    });
    paint('pal_w_tile', function (c) {                                // a passage under a street: white tiles, bevelled, a green line
      fill(c, '#d4cfc0'); for (var j = 0; j < 10; j++) for (var i = -1; i < 4; i++) {
        var x = i * 36 + (j % 2) * 18 + 1, y = j * 13 + 0.6, g = j === 2 || j === 7;
        fill(c, g ? '#2f8a5a' : '#fbf8ee', x, y, 34, 11.4); fill(c, g ? '#5ac08a' : '#ffffff', x, y, 34, 2.4); fill(c, 'rgba(90,80,60,0.20)', x, y + 9, 34, 2.4);
      }
    });
    paint('pal_w_fan', function (c) {
      fill(c, '#f4e8cc'); c.strokeStyle = '#d8c49a'; c.lineWidth = 4; c.strokeRect(4, 4, 120, 120);
      for (var k = 0; k < 11; k++) { var a = (k - 5) * 0.27; c.save(); c.translate(64, 108); c.rotate(a); c.fillStyle = k % 2 ? '#e8b83a' : '#c8902a'; c.beginPath(); c.moveTo(-3, -16); c.lineTo(-9, -84); c.quadraticCurveTo(0, -98, 9, -84); c.lineTo(3, -16); c.fill(); disc(c, '#fff4cc', 0, -80, 4); c.restore(); }
      disc(c, '#a87c1e', 64, 106, 17); disc(c, '#f6d87a', 64, 106, 10); star(c, '#a81e34', 64, 106, 8, 3, 8);
      both(c, function () { curve(c, '#7a9a5a', 3, [4, 118, 24, 96, 20, 70, 8, 52]); [[10, 108], [19, 92], [19, 74]].forEach(function (q, i) { sprig(c, q[0], q[1], i % 2 ? 1 : -0.8, 13, '#8aae6a'); }); });
    });
    tall('pal_garland', 0.42, function (c, H) {                        // in plaster and gilt, under a window
      fill(c, '#ead8b0', 0, 0, 128, H); frame_(c, H, '#b8965a', 3, 1.5); frame_(c, H, '#fff6dc', 1.4, 4.4);
      both(c, function () {
        curve(c, '#c8902a', 7, [8, 12, 18, 46, 46, 46, 64, 20]); curve(c, '#f2cc5a', 3, [8, 11, 18, 43, 46, 43, 64, 18]);
        for (var i = 0; i < 6; i++) { var u = (i + 0.5) / 6, x = 8 + 56 * u, y = 12 + Math.sin(u * 2.7) * 24; disc(c, i % 2 ? '#a81e34' : '#2f8a5a', x, y, 3.4); disc(c, '#fff0c0', x - 1, y - 1, 1); }
        curve(c, '#c8902a', 2.6, [8, 12, 4, 20, 12, 30, 6, 44]);
      });
      star(c, '#e8b83a', 64, 20, 13, 6, 8); disc(c, '#7a1a2a', 64, 20, 5); disc(c, '#e8b83a', 8, 11, 4.6); disc(c, '#e8b83a', 120, 11, 4.6);
    });
    // laid over whatever colour the ceiling is: a moulding, a rose of plaster
    paint('pal_coffer', function (c) {
      c.clearRect(0, 0, 128, 128);
      c.strokeStyle = 'rgba(70,40,20,0.30)'; c.lineWidth = 7; c.strokeRect(12, 12, 104, 104); c.strokeStyle = 'rgba(255,246,214,0.85)'; c.lineWidth = 3; c.strokeRect(9, 9, 110, 110); c.strokeStyle = 'rgba(214,160,50,0.9)'; c.lineWidth = 2; c.strokeRect(18, 18, 92, 92);
      for (var k = 0; k < 4; k++) { c.save(); c.translate(64, 64); c.rotate(k * Math.PI / 2); curve(c, 'rgba(214,160,50,0.9)', 2.6, [0, -26, 4, -40, 24, -28, 30, -38]); curve(c, 'rgba(214,160,50,0.9)', 2.6, [0, -26, -4, -40, -24, -28, -30, -38]); disc(c, 'rgba(255,246,214,0.9)', 38, -38, 4.6); c.restore(); }
      bloom(c, 64, 64, 27, 12, 'rgba(255,246,214,0.9)', 'rgba(214,160,50,1)'); bloom(c, 64, 64, 15, 8, 'rgba(232,184,58,0.95)', 'rgba(168,124,30,1)');
    });
    paint('pal_horn', function (c) {                                   // down a phonograph's throat
      var g = c.createRadialGradient(64, 64, 4, 64, 64, 64); g.addColorStop(0, '#120a06'); g.addColorStop(0.24, '#2a160a'); g.addColorStop(0.5, 'rgba(70,36,10,0.72)'); g.addColorStop(0.8, 'rgba(120,70,10,0.16)'); g.addColorStop(1, 'rgba(255,240,190,0.35)');
      c.clearRect(0, 0, 128, 128);
      for (var k = 0; k < 11; k++) { c.save(); c.translate(64, 64); c.rotate(k * TAU / 11); c.fillStyle = 'rgba(255,244,200,0.34)'; c.beginPath(); c.moveTo(0, -12); c.quadraticCurveTo(18, -46, 8, -64); c.lineTo(-2, -64); c.quadraticCurveTo(2, -40, 0, -12); c.fill();
        c.strokeStyle = 'rgba(70,36,8,0.55)'; c.lineWidth = 2.4; c.beginPath(); c.moveTo(0, -10); c.quadraticCurveTo(-4, -40, -2, -64); c.stroke(); c.restore(); }
      c.fillStyle = g; c.fillRect(0, 0, 128, 128);
    });

    // ---- the bills on the walls (the dancers' legs are real: palais_cancan)
    function bill(c, sky, frame_) { fill(c, sky); c.strokeStyle = frame_; c.lineWidth = 5; c.strokeRect(4, 4, 120, 120); }
    paint('pal_cancan', function (c) {
      bill(c, '#f2c84a', '#8a1a24');
      disc(c, '#f8e4a0', 64, 60, 50);
      for (var k = 0; k < 9; k++) disc(c, '#fff6d8', 12 + k * 13, 18, 3.4);
      words(c, 'CAN-CAN', 34, 20, '#8a1a24');
      fill(c, '#8a1a24', 8, 104, 112, 16); words(c, 'CE SOIR ET TOUS LES SOIRS', 112, 9, '#ffe8b0', 106);
    });
    paint('pal_verte', function (c) {
      bill(c, '#123a24', '#7ac84a');
      var g = c.createRadialGradient(64, 54, 6, 64, 54, 56); g.addColorStop(0, '#c8ff8a'); g.addColorStop(0.5, '#4aa84a'); g.addColorStop(1, 'rgba(18,58,36,0)');
      c.fillStyle = g; c.fillRect(6, 6, 116, 116);
      disc(c, 'rgba(230,255,210,0.85)', 44, 50, 18, 10); disc(c, 'rgba(230,255,210,0.85)', 84, 50, 18, 10);
      disc(c, 'rgba(230,255,210,0.7)', 48, 68, 12, 7); disc(c, 'rgba(230,255,210,0.7)', 80, 68, 12, 7);
      poly(c, '#eaffd0', [58, 46, 70, 46, 74, 86, 54, 86]); disc(c, '#f8e8d0', 64, 38, 8); disc(c, '#e8b83a', 64, 33, 8, 4);
      words(c, 'LA FEE VERTE', 98, 16, '#eaffb0'); words(c, 'un verre, et on la voit', 113, 9, '#a8e88a');
    });
    paint('pal_wheel', function (c) {
      bill(c, '#1a2a6a', '#e8b83a');
      c.strokeStyle = '#f2c84a'; c.lineWidth = 3; c.beginPath(); c.arc(64, 52, 34, 0, TAU); c.stroke();
      for (var k = 0; k < 12; k++) {
        var a = k * TAU / 12; c.lineWidth = 1.4; c.beginPath(); c.moveTo(64, 52); c.lineTo(64 + Math.cos(a) * 34, 52 + Math.sin(a) * 34); c.stroke();
        fill(c, k % 2 ? '#e8503a' : '#f8f0d8', 60 + Math.cos(a) * 34, 49 + Math.sin(a) * 34, 8, 8);
      }
      poly(c, '#c8963a', [64, 52, 44, 96, 50, 96]); poly(c, '#c8963a', [64, 52, 84, 96, 78, 96]);
      words(c, 'LA GRANDE ROUE', 104, 14, '#ffe8a0'); words(c, 'on tourne', 116, 9, '#c8d0ff');
    });
    paint('pal_balloon', function (c) {
      bill(c, '#f6b86a', '#7a2a4a');
      disc(c, '#fbe0a8', 64, 118, 90, 36);
      disc(c, '#c8322a', 64, 46, 32, 34);
      [-20, 0, 20].forEach(function (x) { disc(c, '#fff2d0', 64 + x, 46, 5, 33 - Math.abs(x) * 0.4); });
      c.strokeStyle = '#5a2a1a'; c.lineWidth = 1.6;
      [-14, -5, 5, 14].forEach(function (x) { c.beginPath(); c.moveTo(64 + x, 76); c.lineTo(64 + x * 0.6, 92); c.stroke(); });
      fill(c, '#7a4a24', 55, 92, 18, 9);
      words(c, 'BALLON CAPTIF', 110, 14, '#7a1a2a');
    });
    paint('pal_electra', function (c) {
      bill(c, '#2a1450', '#ff8ad0');
      var cols = ['#ff6ab0', '#ffb04a', '#ffe86a', '#6affc0', '#6ab0ff', '#c06aff'];
      for (var s = -1; s <= 1; s += 2) for (var k = 0; k < 6; k++) {
        curve(c, cols[k], 7, [64, 62, 64 + s * (20 + k * 5), 50 - k * 7, 64 + s * (48 - k), 20 + k * 13, 64 + s * (18 + k * 6), 92 - k * 3]);
      }
      disc(c, '#fbe8d0', 64, 44, 6); poly(c, '#fff6e8', [59, 50, 69, 50, 72, 88, 56, 88]); star(c, '#fff4a8', 64, 34, 7, 2.4, 5);
      words(c, 'LA BELLE ELECTRA', 108, 13, '#ffd8f0');
    });
    paint('pal_bills', function (c) {
      fill(c, '#e8dcc0'); c.translate(128, 0); c.scale(-1, 1);      // (round a column a print comes out the wrong way about)
      [['#c83a2a', 'BAL', 0, 0], ['#1f6a8a', 'JEUDI', 43, 0], ['#e8a83a', 'FOIRE', 86, 0], ['#3a8a4a', 'MIROIRS', 0, 64], ['#7a3a8a', '1900', 43, 64], ['#2a2a3a', 'PERDU: 1 REFLET', 86, 64]].forEach(function (q) {
        fill(c, q[0], q[2] + 2, q[3] + 2, 39, 60);
        c.fillStyle = '#fff2d0'; c.textAlign = 'center'; c.textBaseline = 'middle';
        var lines = q[1].split(' '); for (var i = 0; i < lines.length; i++) {
          for (var s = 16; s > 6; s--) { c.font = 'bold ' + s + 'px Georgia, serif'; if (c.measureText(lines[i]).width < 35) break; }
          c.fillText(lines[i], q[2] + 21, q[3] + 32 + (i - (lines.length - 1) / 2) * 13);
        }
      });
    });
    // ---- the houses round about: five floors, somebody up on most of them
    [0, 1, 2].forEach(function (n) {
      paint('pal_house_' + n, function (c) {
        fill(c, ['#c8b492', '#bca888', '#d2c2a2'][n]); var LIT = ['#ffd884', '#ffc06a', '#fff0b8', '#ffb060'];
        for (var j = 0; j < 5; j++) {
          var y = 6 + j * 24.4; fill(c, 'rgba(70,52,40,0.55)', 0, y + 20.4, 128, 2); fill(c, 'rgba(255,244,214,0.55)', 0, y + 18.6, 128, 1.8);
          for (var i = 0; i < 5; i++) {
            var x = 6.5 + i * 25, k = (i * 7 + j * 13 + n * 29 + i * j * 3) % 11, on = k > 3;
            fill(c, '#8a7458', x - 1.8, y - 0.6, 18.6, 19); fill(c, on ? LIT[k % 4] : '#2c3050', x, y + 1, 15, 17);
            if (on && k % 3 === 0) { disc(c, 'rgba(60,30,30,0.75)', x + 5, y + 10, 2.2, 2.6); fill(c, 'rgba(60,30,30,0.75)', x + 2.4, y + 12, 5.4, 6); }
            if (on && k % 4 === 1) { poly(c, '#c84a5a', [x, y + 1, x + 6, y + 1, x + 1.6, y + 18, x, y + 18]); poly(c, '#c84a5a', [x + 15, y + 1, x + 9, y + 1, x + 13.4, y + 18, x + 15, y + 18]); }
            fill(c, '#6a5640', x + 7, y + 1, 1.2, 17); fill(c, '#6a5640', x, y + 7, 15, 1.2);
            fill(c, '#1f2430', x - 2, y + 13.6, 19, 1); for (var b = 0; b < 7; b++) fill(c, '#1f2430', x - 1.6 + b * 2.9, y + 13.6, 0.9, 5.4);
          }
        }
      });
    });
    // ---- the flats in the court
    paint('pal_moon', function (c) {
      fill(c, '#1a2a6a'); for (var k = 0; k < 22; k++) disc(c, '#fff4c8', (k * 47) % 128, (k * 71) % 128, 1 + (k % 3) * 0.5);
      disc(c, '#fbe8a8', 64, 66, 40); disc(c, '#1a2a6a', 84, 58, 34);
      disc(c, INK, 47, 58, 3.4); curve(c, INK, 3, [34, 84, 44, 92, 52, 90, 56, 84]); disc(c, '#f0b8a0', 40, 74, 5);
    });
    paint('pal_waves', function (c) {
      fill(c, '#8ad0f0');
      for (var j = 0; j < 5; j++) for (var i = -1; i < 5; i++) {
        var x = i * 32 + (j % 2) * 16, y = 44 + j * 20;
        disc(c, ['#2a8ac8', '#1f6aa8'][j % 2], x + 16, y + 14, 20, 18); curve(c, '#ffffff', 3, [x, y + 6, x + 8, y - 8, x + 24, y - 6, x + 26, y + 6]);
      }
      poly(c, '#c83a2a', [58, 34, 92, 34, 84, 46, 64, 46]); poly(c, '#fff8e0', [74, 32, 74, 8, 92, 30]);
    });
    paint('pal_castle', function (c) {
      fill(c, '#f0a87a'); disc(c, '#ffe0a0', 96, 34, 16);
      fill(c, '#5a3a7a', 20, 52, 88, 76); fill(c, '#6a4a8c', 12, 36, 22, 92); fill(c, '#6a4a8c', 94, 36, 22, 92); fill(c, '#7a5a9c', 50, 26, 28, 102);
      poly(c, '#c83a5a', [8, 36, 23, 8, 38, 36]); poly(c, '#c83a5a', [90, 36, 105, 8, 120, 36]); poly(c, '#c83a5a', [46, 26, 64, 0, 82, 26]);
      [[60, 48], [18, 58], [100, 58], [40, 74], [82, 74]].forEach(function (p) { fill(c, '#ffe08a', p[0], p[1], 8, 14); }); fill(c, '#2a1a3a', 54, 100, 20, 28);
    });
    // ---- a face no bigger than a stamp: the detective from the opera
    paint('pal_stamp', function (c) {
      fill(c, '#fbf4e2'); for (var k = 0; k < 9; k++) { [[k * 16, 0], [k * 16, 128], [0, k * 16], [128, k * 16]].forEach(function (p) { disc(c, '#a87c1e', p[0], p[1], 4.4); }); }
      fill(c, '#3a6a8a', 14, 14, 100, 100);
      disc(c, '#e8c8a0', 62, 62, 20, 24); fill(c, '#5a4a3a', 34, 36, 56, 9); disc(c, '#5a4a3a', 62, 34, 24, 14); disc(c, '#5a4a3a', 42, 46, 9, 6); disc(c, '#5a4a3a', 84, 46, 9, 6);
      poly(c, '#5a4a3a', [36, 114, 46, 86, 80, 86, 92, 114]); curve(c, '#4a2a14', 5, [72, 72, 82, 76, 92, 78, 92, 66]); disc(c, '#4a2a14', 92, 64, 5);
      c.fillStyle = '#ffffff'; c.font = 'bold 13px Georgia'; c.textAlign = 'left'; c.fillText('10 c', 18, 28);
    });
    // ---- the balloon's gores
    paint('pal_gores', function (c) {
      for (var k = 0; k < 8; k++) fill(c, k % 2 ? '#fbecc8' : '#c8322a', k * 16, 0, 16.5, 128);
      fill(c, '#e8b83a', 0, 58, 128, 12); fill(c, '#1f6a4a', 0, 61, 128, 6);
      for (k = 0; k < 8; k++) star(c, '#fff4c8', 8 + k * 16, 64, 5, 2, 5);
    });
    paint('pal_tail', function (c) {                 // a peacock's feather
      fill(c, '#1f6a3a'); for (var k = 0; k < 14; k++) { curve(c, k % 2 ? '#3aa04a' : '#7ac84a', 2, [64, 128, 64 + (k - 7) * 6, 90, 64 + (k - 7) * 10, 50, 64 + (k - 7) * 12, 0]); }
      disc(c, '#c8963a', 64, 34, 30, 34); disc(c, '#2ad0c0', 64, 36, 21, 24); disc(c, '#2a2ac8', 64, 40, 11, 13);
    });
  })();
  if (!Rigs || !W) return;

  var frame = Rigs.frame, child = Rigs.child, point = Rigs.point, hash = Rigs.hash, rgb = Rigs.rgb;
  function lerp(a, b, k) { return a + (b - a) * k; }
  function clamp(v, a, b) { return v < a ? a : (v > b ? b : v); }
  function smooth(k) { k = clamp(k, 0, 1); return k * k * (3 - 2 * k); }
  /* 0..1 round and round every ``n`` seconds. */
  function turn(t, n, at) { var k = (t / n + (at || 0)) % 1; return k < 0 ? k + 1 : k; }
  function phantoms(ctx) { var tw = ctx.twist && ctx.twist(); return !!(tw && tw.on && tw.kind === 'phantoms'); }
  function hue(k, s, l) {                                    // a colour of the wheel, as three numbers
    k = ((k % 1) + 1) % 1;
    function f(n) { var h = (n + k * 12) % 12; return l - s * Math.min(l, 1 - l) * Math.max(-1, Math.min(h - 3, 9 - h, 1)); }
    return [f(0), f(8), f(4)];
  }
  // ================================================== the looking glasses
  /* Every mirror in the palace really is one.  A pane's reflection is the
     room drawn again as it looks from behind the glass -- the eye turned
     over in the mirror's plane, everything on this side of it clipped to the
     pane -- into a picture of its own, which the pane then shows; a mirror
     seen in a mirror is the same done twice.  The engine draws the frame as
     it always does: this only hangs the pictures first (Glass.on() wraps the
     one renderer's render(), and does nothing on any frame that no pane
     asked for).

     A room's glass is one rig (``palais_glass``): its panes, where the eye
     has to be for them to be worth a picture, and the part of the palace
     they can show.  Whatever is not worth one this frame is plain silver.

     Beside the pictures there are three sets of things to draw that the rest
     of the frame knows nothing of:
       only    what is in the glass and nowhere else (the ball that goes on in
               there when the hall is empty)
       self    you: your own body is never drawn when you look out of it, but
               a mirror would not be one without it
       ghosts  what has *no* reflection (the phantoms): drawn in the room, and
               left out of every glass */
  var Glass = (function () {
    var G = global.GLX, M = G && G.mat, R = global.Renderer;
    if (!M || !R || !R.Batch) return null;
    var DEEP = [1, 0.72, 0.5];           // how much smaller a mirror's mirror's picture is
    var WORTH = [1, 0.62, 0.34];         // and how much less it is worth

    var VERT = [
      'precision highp float;',
      'attribute vec3 aPos;',
      'attribute vec2 aUV;',
      'uniform mat4 uViewProj;',
      'varying vec2 vUV;',
      'varying vec3 vWorld;',
      'void main() { vUV = aUV; vWorld = aPos; gl_Position = uViewProj * vec4(aPos, 1.0); }'
    ].join('\n');
    var FRAG = [
      'precision highp float;',
      'varying vec2 vUV;',
      'varying vec3 vWorld;',
      'uniform sampler2D uTex;',
      'uniform mat4 uTexVP;',             // where a point of the pane is in the picture
      'uniform vec2 uShare;',             // the part of the picture that was drawn
      'uniform vec4 uKind;',              // mode, has a picture, opacity, its own number
      'uniform vec3 uO; uniform vec3 uR; uniform vec3 uU;',   // the pane: a corner, two edges
      'uniform vec2 uSize;',
      'uniform vec3 uTint;',
      'uniform vec3 uFar;',               // what the far end of a glass with no picture fades to
      'uniform vec3 uEye;',
      'uniform float uTime;',
      'uniform float uFlare;',
      'uniform vec4 uDrops[4];',          // rings spreading in the glass: where, and how old
      'float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }',
      'float noise(vec2 p) {',
      '  vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);',
      '  return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y);',
      '}',
      'vec3 look(vec2 p) {',
      '  vec4 c = uTexVP * vec4(uO + uR * p.x + uU * p.y, 1.0);',
      '  vec2 q = clamp(c.xy / max(c.w, 0.001) * 0.5 + 0.5, 0.002, 0.998);',
      '  return texture2D(uTex, q * uShare).rgb;',
      '}',
      'void main() {',
      '  float mode = uKind.x;',
      '  vec2 p = vUV;',
      '  vec2 rim = min(p, 1.0 - p) * uSize;',
      '  float edge = min(rim.x, rim.y);',
      '  float shine = 0.0;',
      '  for (int i = 0; i < 4; i++) {',
      '    if (uDrops[i].w <= 0.0) continue;',
      '    vec3 to = vWorld - uDrops[i].xyz;',
      '    float d = length(to), age = uDrops[i].w;',
      '    float wave = sin(d * 3.2 - age * 13.0) * exp(-d * 0.32) * exp(-age * 1.5) * step(d, age * 14.0);',
      '    p += vec2(dot(to, uR) / dot(uR, uR), dot(to, uU) / dot(uU, uU)) * wave * 0.35;',
      '    shine += wave * 0.22;',
      '  }',
      '  vec3 c;',
      '  float a = uKind.z;',
      '  if (mode > 6.5 && mode < 7.5) {',            // the cinematograph: brown, scratched, flickering
      '    vec2 q = p + vec2(sin(uTime * 31.0) * 0.0015, floor(fract(uTime * 0.7) * 1.02) * 0.02);',
      '    vec3 t = uKind.y > 0.5 ? texture2D(uTex, q * uShare).rgb : vec3(0.35);',
      '    float g = dot(t, vec3(0.34, 0.5, 0.16));',
      '    g = smoothstep(0.02, 0.86, g) * (0.92 + 0.08 * sin(uTime * 47.0));',
      '    g += (hash(floor(p * uSize * 9.0) + floor(uTime * 18.0)) - 0.5) * 0.12;',
      '    float line = hash(vec2(floor(uTime * 9.0), 3.0));',
      '    g += smoothstep(0.004, 0.0, abs(p.x - line)) * 0.35;',
      '    vec2 v = p - 0.5;',
      '    g *= smoothstep(0.62, 0.36, length(v * vec2(0.86, 1.0)));',
      '    c = mix(vec3(0.09, 0.06, 0.05), vec3(1.0, 0.93, 0.76), g);',
      '  } else if (mode > 7.5 && mode < 8.5) {',      // the camera obscura: a round picture on a table
      '    vec2 v = p - 0.5;',
      '    float r = length(v);',
      '    if (r > 0.5) discard;',
      '    vec3 t = uKind.y > 0.5 ? texture2D(uTex, p * uShare).rgb : vec3(0.45, 0.42, 0.36);',
      '    c = t * vec3(1.02, 0.98, 0.86) * smoothstep(0.52, 0.34, r) + vec3(0.06, 0.05, 0.03);',
      '  } else if (uKind.y > 0.5) {',
      '    if (mode < 0.5) {',                         // a good glass, bevelled round the edge
      '      if (edge < 0.4) { p += sign(0.5 - p) * vec2(step(rim.x, 0.4), step(rim.y, 0.4)) * 0.22 / uSize; shine += 0.045; }',
      '    } else if (mode < 1.5) {',                  // waves
      '      p.x += 0.075 * sin(p.y * 11.0 + uTime * 0.6); p.y += 0.03 * sin(p.x * 8.0 - uTime * 0.4);',
      '    } else if (mode < 2.5) {',                  // stout
      '      p.x = 0.5 + (p.x - 0.5) * (0.42 + 0.5 * pow(abs(p.y - 0.42) * 1.5, 2.0));',
      '    } else if (mode < 3.5) {',                  // tall and thin
      '      p.x = 0.5 + (p.x - 0.5) * 2.1; p.y = 0.1 + (p.y - 0.1) * 0.8;',
      '    } else if (mode < 4.5) {',                  // upside down
      '      p.y = 1.0 - p.y;',
      '    } else if (mode < 5.5) {',                  // pinched in the middle
      '      p.x = 0.5 + (p.x - 0.5) * (2.3 - 1.7 * abs(p.y - 0.5) * 2.0);',
      '    } else if (mode < 6.5) {',                  // the kaleidoscope: eight-fold, turning
      '      vec2 v = (p - 0.5) * 2.0;',
      '      float r = length(v);',
      '      if (r > 1.0) discard;',
      '      float n = 6.2831853 / 10.0, t = atan(v.y, v.x) + uTime * 0.05;',
      '      t = abs(mod(t, n * 2.0) - n) + uTime * 0.11;',
      '      v = vec2(cos(t), sin(t)) * (r * 0.62 + 0.1);',
      '      p = 0.5 + v * 0.6 + vec2(sin(uTime * 0.13), cos(uTime * 0.17)) * 0.16;',
      '      shine += 0.10 * smoothstep(0.03, 0.0, abs(mod(atan((vUV.y - 0.5), (vUV.x - 0.5)) + uTime * 0.05, n) - n * 0.5) * r);',
      '    } else if (mode > 8.6) {',                  // wet stone (9), the river (10)
      '      float big = mode - 9.0;',
      '      vec2 w = vWorld.xz;',
      '      vec2 k = vec2(noise(w * vec2(0.35, 0.9) + uTime * vec2(0.3, 0.9) * (0.3 + big)),',
      '                    noise(w * vec2(0.9, 0.35) - uTime * vec2(0.8, 0.4) * (0.3 + big))) - 0.5;',
      '      vec4 q = uTexVP * vec4(vWorld, 1.0);',
      '      vec2 s = q.xy / max(q.w, 0.001) * 0.5 + 0.5;',
      '      s += k * vec2(0.018, 0.05) * (0.45 + big * 1.6);',
      '      c = texture2D(uTex, clamp(s, 0.002, 0.998) * uShare).rgb;',
      '      vec3 to = normalize(uEye - vWorld);',
      '      float f = pow(1.0 - clamp(abs(to.y), 0.0, 1.0), 2.6 - big);',
      '      float pool = smoothstep(0.36, 0.62, noise(w * 0.11) * 0.7 + noise(w * 0.31) * 0.3);',
      '      a = big > 0.5 ? 0.35 + 0.5 * f : (0.1 + 0.62 * f) * (0.35 + 0.65 * pool) * a;',
      '      a *= smoothstep(0.0, 1.5, edge);',
      '      gl_FragColor = vec4(c * uTint, a);',
      '      return;',
      '    }',
      '    c = look(p);',
      '  } else {',
      '    if (mode > 8.6) discard;',
      '    float g = 0.10 + 0.05 * sin((vWorld.x + vWorld.z) * 0.8 + vWorld.y * 1.1);',
      '    c = mix(uFar * 1.7, vec3(0.62, 0.70, 0.84), g + 0.16 * vUV.y);',
      '    vec2 q = vec2(p.x * uSize.x, (p.y - 0.5) * uSize.y);',    // two rows of lamps, far off and dim
      '    for (int i = 0; i < 2; i++) {',
      '      float k = 1.0 + float(i) * 0.8, w = 3.7 / k;',
      '      vec2 s = vec2(mod(q.x + float(i) * 1.3, w) - w * 0.5, q.y - 3.9 / k);',
      '      c += vec3(1.0, 0.92, 0.7) * smoothstep(0.42 / k, 0.02, length(s)) * (0.5 / k);',
      '    }',
      '    if (mode > 5.5 && mode < 6.5 && length(vUV - 0.5) > 0.5) discard;',
      '  }',
      '  if (mode < 6.0) c = c * uTint + 0.012;',
      '  c += shine * vec3(0.9, 0.96, 1.0);',
      '  if (uFlare > 0.0) {',
      '    float band = fract((vWorld.x + vWorld.z) * 0.021 + vWorld.y * 0.034 - uTime * 0.55);',
      '    c = mix(c, vec3(1.0, 0.99, 0.95), uFlare * (0.18 + 0.8 * smoothstep(0.16, 0.0, abs(band - 0.5))));',
      '  }',
      '  gl_FragColor = vec4(c, a);',
      '}'
    ].join('\n');

    // ------------------------------------------------------------- matrices
    /* The mirror in the plane n.x = d, as a matrix. */
    function flip(n, d) {
      var x = n[0], y = n[1], z = n[2], o = new Float32Array(16);
      o[0] = 1 - 2 * x * x; o[1] = -2 * x * y; o[2] = -2 * x * z;
      o[4] = -2 * x * y; o[5] = 1 - 2 * y * y; o[6] = -2 * y * z;
      o[8] = -2 * x * z; o[9] = -2 * y * z; o[10] = 1 - 2 * z * z;
      o[12] = 2 * d * x; o[13] = 2 * d * y; o[14] = 2 * d * z; o[15] = 1;
      return o;
    }
    function over(p, n, d) {
      var k = 2 * (p[0] * n[0] + p[1] * n[1] + p[2] * n[2] - d);
      return [p[0] - k * n[0], p[1] - k * n[1], p[2] - k * n[2]];
    }
    /* ``proj`` with its near plane laid on the glass (n.x = d, what is on the
       n side of it kept), for the view ``V``: nothing between the turned-over
       eye and the pane is ever drawn. */
    function clipped(proj, V, n, d) {
      var c = [V[0] * n[0] + V[4] * n[1] + V[8] * n[2], V[1] * n[0] + V[5] * n[1] + V[9] * n[2],
               V[2] * n[0] + V[6] * n[1] + V[10] * n[2]];
      var w = -(d + c[0] * V[12] + c[1] * V[13] + c[2] * V[14]);
      var out = new Float32Array(proj);
      if (w > -0.02) return out;                       // (the eye is in the glass itself)
      var q = [((c[0] > 0 ? 1 : (c[0] < 0 ? -1 : 0)) + proj[8]) / proj[0],
               ((c[1] > 0 ? 1 : (c[1] < 0 ? -1 : 0)) + proj[9]) / proj[5], -1, (1 + proj[10]) / proj[14]];
      var k = 2 / (c[0] * q[0] + c[1] * q[1] + c[2] * q[2] + w * q[3]);
      out[2] = c[0] * k; out[6] = c[1] * k; out[10] = c[2] * k + 1; out[14] = w * k;
      return out;
    }
    /* The pane's window on the screen, [x0, y0, x1, y1] in -1..1, or null
       when none of it is in view. */
    var poly = [], next = [];
    function windowOf(VP, corners, box) {
      var i, n = 0;
      for (i = 0; i < 4; i++) {
        var p = corners[i];
        poly[i] = [VP[0] * p[0] + VP[4] * p[1] + VP[8] * p[2] + VP[12], VP[1] * p[0] + VP[5] * p[1] + VP[9] * p[2] + VP[13],
                   VP[3] * p[0] + VP[7] * p[1] + VP[11] * p[2] + VP[15]];
      }
      for (i = 0; i < 4; i++) {
        var a = poly[i], b = poly[(i + 1) % 4], ia = a[2] > 0.05, ib = b[2] > 0.05;
        if (ia) next[n++] = a;
        if (ia !== ib) {
          var k = (0.05 - a[2]) / (b[2] - a[2]);
          next[n++] = [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, 0.05];
        }
      }
      if (!n) return null;
      var x0 = 9, y0 = 9, x1 = -9, y1 = -9;
      for (i = 0; i < n; i++) {
        var x = next[i][0] / next[i][2], y = next[i][1] / next[i][2];
        if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y;
      }
      x0 = Math.max(x0, box[0]); y0 = Math.max(y0, box[1]); x1 = Math.min(x1, box[2]); y1 = Math.min(y1, box[3]);
      return x1 - x0 > 0.004 && y1 - y0 > 0.004 ? [x0, y0, x1, y1] : null;
    }
    /* Does the line from a to b on the floor plan get past the walls
       ([x0, x1, z0, z1, y0, y1] each) that are as high as ``y``? */
    function open(ax, az, bx, bz, y, walls) {
      var dx = bx - ax, dz = bz - az;
      for (var i = 0; i < walls.length; i++) {
        var w = walls[i], lo = 0.0, hi = 0.985, t0, t1;
        if (y < w[4] || y > w[5]) continue;
        if (Math.abs(dx) < 1e-6) { if (ax < w[0] || ax > w[1]) continue; }
        else {
          t0 = (w[0] - ax) / dx; t1 = (w[1] - ax) / dx;
          lo = Math.max(lo, Math.min(t0, t1)); hi = Math.min(hi, Math.max(t0, t1));
        }
        if (Math.abs(dz) < 1e-6) { if (az < w[2] || az > w[3]) continue; }
        else {
          t0 = (w[2] - az) / dz; t1 = (w[3] - az) / dz;
          lo = Math.max(lo, Math.min(t0, t1)); hi = Math.min(hi, Math.max(t0, t1));
        }
        if (lo < hi) return false;
      }
      return true;
    }

    // ------------------------------------------------------- things to draw
    /* Batches of our own, filled the way the renderer's are (a Rigs.Pen can
       draw into them) and drawn when we say. */
    function Pile(r, tag) { this.r = r; this.tag = tag; this.solid = {}; this.clear = {}; }
    Pile.prototype.batch = function (kind, alpha) {
      var from = alpha !== undefined && alpha < 0.999 ? this.clear : this.solid;
      if (!this.r.meshes[kind] || kind === 'quad') kind = 'box';
      return from[kind] || (from[kind] = new R.Batch(this.r.gl, this.r.meshes[kind], this.r.program));
    };
    Pile.prototype.pushRaw = function (kind, px, py, pz, rx, ry, rz, sx, sy, sz, col, alpha, studs, mat, glow, dec, wrap) {
      return this.batch(kind, alpha).add(px, py, pz, rx, ry, rz, sx, sy, sz, col, alpha, studs, mat, glow, dec, wrap);
    };
    Pile.prototype.push = function (part) {
      this.batch(part.t || 'box', part.a);
      return this.r.addPart(part.a !== undefined && part.a < 0.999 ? this.clear : this.solid, part);
    };
    Pile.prototype.queueTag = function () { this.r.queueTag.apply(this.r, arguments); };
    Pile.prototype.dropTag = function () { this.r.dropTag.apply(this.r, arguments); };
    Pile.prototype.empty = function () {
      var k;
      for (k in this.solid) this.solid[k].reset();
      for (k in this.clear) this.clear[k].reset();
    };
    /* ``base`` (a renderer's own batches) with these sets' beside them. */
    function together(base, sets, which) {
      var out = {}, k;
      for (k in base) out[k] = base[k];
      for (var i = 0; i < sets.length; i++) {
        if (!sets[i]) continue;
        for (k in sets[i][which]) out[sets[i].tag + k] = sets[i][which][k];
      }
      return out;
    }

    // ------------------------------------------------------------ a system
    function System(r) {
      var gl = this.gl = r.gl;
      this.r = r;
      this.groups = [];                  // the rooms' glass that asked for this frame
      this.known = {};                   // each room's, by its name
      this.lights = null;
      this.stamp = -1;
      this.sets = { only: new Pile(r, 'o_'), self: new Pile(r, 's_'), late: new Pile(r, 'l_'), other: new Pile(r, 'x_'),
                    ghosts: new Pile(r, 'g_') };
      this.program = G.compile(gl, VERT, FRAG, 'looking glass');
      this.quad = gl.createBuffer();
      this.data = new Float32Array(30);
      this.pool = [];
      this.w = this.h = 0;
      this.budget = 7;                   // what the pictures of one frame may cost (System.price)
      this.pace = 16;
      this.beat = 0;
      this.drops = [];
      this.flare = 0;
      this.failed = !this.program;
      var self = this, plain = r.render;
      r.render = function () {
        if (!self.groups.length && !self.lights && !self.busy()) { plain.call(r); return; }
        try { self.frame(); } catch (err) {
          self.failed = true;
          if (global.console) console.error('looking glass:', err);
          self.restore();
          plain.call(r);
        }
        self.groups.length = 0;
        self.lights = null;
      };
    }
    System.prototype.busy = function () {
      var g = this.sets.ghosts;
      for (var k in g.solid) if (g.solid[k].count) return true;
      return false;
    };
    /* A new frame has begun since anything was put in the sets: empty them. */
    System.prototype.fresh = function () {
      if (this.stamp === this.r.time) return;
      this.stamp = this.r.time;
      for (var k in this.sets) this.sets[k].empty();
      this.groups.length = 0;
      this.lights = null;
    };
    System.prototype.restore = function () {
      var k = this.kept, r = this.r, gl = this.gl;
      if (k) {
        r.viewProj = k.vp; r.invViewProj = k.ivp; r.eye = k.eye; r.staticBatches = k.st; r.transparent = k.tr;
        r.dynamic = k.dy; r.dynamicGlass = k.dg;
        this.kept = null;
      }
      gl.bindFramebuffer(gl.FRAMEBUFFER, null);
      gl.disable(gl.SCISSOR_TEST);
      gl.frontFace(gl.CCW);
      gl.depthMask(true);
      gl.disable(gl.BLEND);
    };
    /* The pictures' size: the canvas's, no wider than 1600. */
    System.prototype.fit = function () {
      var gl = this.gl, k = Math.min(1, 1600 / this.r.width) * (this.budget < 3 ? 0.7 : 1);
      var w = Math.max(64, Math.round(this.r.width * k)), h = Math.max(64, Math.round(this.r.height * k));
      if (w === this.w && h === this.h) return;
      this.w = w; this.h = h;
      this.pool.forEach(function (t) { gl.deleteTexture(t.tex); gl.deleteFramebuffer(t.fbo); });
      this.pool = [];
      if (this.depth) gl.deleteRenderbuffer(this.depth);
      if (this.many) { gl.deleteRenderbuffer(this.many.c); gl.deleteFramebuffer(this.many.f); this.many = null; }
      this.depth = gl.createRenderbuffer();
      gl.bindRenderbuffer(gl.RENDERBUFFER, this.depth);
      var n = gl.__version === 2 && gl.renderbufferStorageMultisample ? Math.min(4, gl.getParameter(gl.MAX_SAMPLES) || 0) : 0;
      if (n > 1) {
        gl.renderbufferStorageMultisample(gl.RENDERBUFFER, n, gl.DEPTH_COMPONENT24 || gl.DEPTH_COMPONENT16, w, h);
        var m = this.many = { f: gl.createFramebuffer(), c: gl.createRenderbuffer() };
        gl.bindRenderbuffer(gl.RENDERBUFFER, m.c);
        gl.renderbufferStorageMultisample(gl.RENDERBUFFER, n, gl.RGBA8, w, h);
        gl.bindFramebuffer(gl.FRAMEBUFFER, m.f);
        gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.RENDERBUFFER, m.c);
        gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, this.depth);
      } else {
        gl.renderbufferStorage(gl.RENDERBUFFER, gl.DEPTH_COMPONENT16, w, h);
      }
      gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    };
    System.prototype.picture = function (i) {
      if (this.pool[i]) return this.pool[i];
      var gl = this.gl, t = { tex: gl.createTexture(), fbo: gl.createFramebuffer() };
      gl.activeTexture(gl.TEXTURE0);
      gl.bindTexture(gl.TEXTURE_2D, t.tex);
      gl.texImage2D(gl.TEXTURE_2D, 0, this.many ? gl.RGBA8 : gl.RGBA, this.w, this.h, 0, gl.RGBA, gl.UNSIGNED_BYTE, null);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
      gl.bindFramebuffer(gl.FRAMEBUFFER, t.fbo);
      gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t.tex, 0);
      if (!this.many) gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, this.depth);
      gl.bindFramebuffer(gl.FRAMEBUFFER, null);
      this.pool[i] = t;
      return t;
    };

    // ------------------------------------------------------- what to draw
    /* The part of the static palace one room's glass can show, in batches of
       its own (a picture of the maze has no need of the river). */
    System.prototype.scenery = function (g) {
      var r = this.r, parts = r.staticParts || [];
      if (g.scenery && g.scenery.of === parts) return g.scenery;
      var old = g.scenery, set = new Pile(r, 'st_'), boxes = g.show;
      if (old && old.set) for (var o in old.set.solid) this.gl.deleteBuffer(old.set.solid[o].buffer);
      for (var i = 0; i < parts.length; i++) {
        var q = parts[i], h = q.s, wide = Math.max(h[0], h[1], h[2]) * 0.5;
        var hx = q.r ? Math.max(wide, Math.hypot(h[0], h[2]) * 0.5) : h[0] * 0.5, hy = q.r ? hx : h[1] * 0.5,
            hz = q.r ? hx : h[2] * 0.5;
        for (var b = 0; b < boxes.length; b++) {
          var s = boxes[b];
          if (q.p[0] + hx > s[0] && q.p[0] - hx < s[1] && q.p[2] + hz > s[2] && q.p[2] - hz < s[3] &&
              q.p[1] + hy > s[4] && q.p[1] - hy < s[5]) { set.push(q); break; }
        }
      }
      var n = 0, k;
      for (k in set.solid) n += set.solid[k].count;
      for (k in set.clear) n += set.clear[k].count;
      return (g.scenery = { of: parts, solid: set.solid, clear: set.clear, set: set, n: n });
    };
    function within(p, boxes) {
      for (var i = 0; i < boxes.length; i++) {
        var b = boxes[i];
        if (p[0] > b[0] && p[0] < b[1] && p[2] > b[2] && p[2] < b[3] && p[1] > b[4] && p[1] < b[5]) return true;
      }
      return false;
    }
    /* Every pane seen from ``node`` that faces the eye, by its plane: the
       pictures it would need, and what each is worth. */
    System.prototype.seen = function (node, g) {
      var out = [];
      for (var i = 0; i < g.planes.length; i++) {
        var pl = g.planes[i], n = pl.n, e = node.eye;
        if (pl === node.plane || (node.depth && (pl.thru || pl.feed || pl.flat))) continue;
        var side = e[0] * n[0] + e[1] * n[1] + e[2] * n[2] - pl.d;
        if (side < 0.03) continue;
        var win = null, area = 0;
        for (var j = 0; j < pl.panes.length; j++) {
          var pane = pl.panes[j], w = windowOf(node.VP, pane.c, node.box);
          if (!w) continue;
          if (g.walls && !this.clearTo(node, pane, g.walls)) continue;
          area += (w[2] - w[0]) * (w[3] - w[1]) * 0.25;
          if (!win) win = w;
          else win = [Math.min(win[0], w[0]), Math.min(win[1], w[1]), Math.max(win[2], w[2]), Math.max(win[3], w[3])];
        }
        if (win && area > (node.depth ? 0.012 : 0.0025)) {
          if (pl.wide) {                                 // a glass that shows more than is straight behind it
            var mx = (win[2] - win[0]) * 0.75, my = (win[3] - win[1]) * 0.4;
            win = [Math.max(-1, win[0] - mx), Math.max(-1, win[1] - my), Math.min(1, win[2] + mx), Math.min(1, win[3] + my)];
          }
          out.push({ plane: pl, g: g, parent: node, box: win, worth: area * WORTH[node.depth] * (pl.worth || 1) });
        }
      }
      return out;
    };
    System.prototype.clearTo = function (node, pane, walls) {
      var e = node.eye;
      for (var s = 0; s < 3; s++) {
        var k = 0.08 + s * 0.42;
        var x = pane.c[0][0] + (pane.c[1][0] - pane.c[0][0]) * k + pane.n[0] * 0.05;
        var z = pane.c[0][2] + (pane.c[1][2] - pane.c[0][2]) * k + pane.n[2] * 0.05;
        var ax = e[0], az = e[2];
        if (node.plane) {
          // from the glass it is seen in, not from the eye behind that
          var n = node.plane.n, a = ax * n[0] + az * n[2] - node.plane.d, b = x * n[0] + z * n[2] - node.plane.d;
          if (b < 0.02) continue;
          var u = -a / (b - a) + 0.002;
          ax += (x - ax) * u; az += (z - az) * u;
        }
        if (open(ax, az, x, z, e[1], walls)) return true;
      }
      return false;
    };
    /* What a picture costs, near enough: one of a small room is half of one
       of the whole quay, and one the size of a door less than either. */
    System.prototype.price = function (g, node) {
      var s = g.scenery, n = s && s.n !== undefined ? s.n : 1500, b = node.box;
      return 0.3 + n / 3200 + 0.25 * (b[2] - b[0]) * (b[3] - b[1]) * 0.25;
    };
    /* The pictures worth drawing this frame: the best first, each opening up
       what is seen in it, until there have been enough. */
    System.prototype.choose = function (root) {
      var self = this, wanted = [], nodes = [], i;
      this.groups.forEach(function (g) {
        if (within(root.eye, g.eyes)) wanted = wanted.concat(self.seen(root, g));
      });
      var spent = 0;
      while (spent < this.budget && nodes.length < 18 && wanted.length) {
        var best = 0;
        for (i = 1; i < wanted.length; i++) if (wanted[i].worth > wanted[best].worth) best = i;
        var w = wanted.splice(best, 1)[0], pl = w.plane, up = w.parent;
        var node = { plane: pl, g: w.g, parent: up, depth: up.depth + 1, box: w.box, index: nodes.length, kids: {} };
        if (pl.feed) {
          var f = pl.feed;
          node.V = M.lookAt(new Float32Array(16), f.eye, f.at, f.up || [0, 1, 0]);
          node.P = M.perspective(new Float32Array(16), f.fov * M.toRad, f.aspect, 0.5, 400);
          node.VP = M.multiply(new Float32Array(16), node.P, node.V);
          node.eye = f.eye;
          node.box = [-1, -1, 1, 1];
          node.flip = false;
          node.share = f.share || 0.5;
        } else {
          var turn = pl.thru ? null : flip(pl.n, pl.d);
          node.V = turn ? M.multiply(new Float32Array(16), up.V, turn) : up.V;
          node.flip = turn ? !up.flip : up.flip;
          node.eye = turn ? over(up.eye, pl.n, pl.d) : up.eye;
          node.P = clipped(this.r.proj, node.V, pl.thru ? [-pl.n[0], -pl.n[1], -pl.n[2]] : pl.n, pl.thru ? -pl.d : pl.d);
          node.VP = M.multiply(new Float32Array(16), node.P, node.V);
          node.share = DEEP[Math.min(2, up.depth)];
        }
        up.kids[pl.key] = node;
        nodes.push(node);
        spent += this.price(w.g, node);
        if (node.depth < 3 && !pl.flat && !pl.feed) wanted = wanted.concat(this.seen(node, w.g));
      }
      return nodes;
    };

    // ------------------------------------------------------------ the panes
    System.prototype.ready = function (VP, eye) {
      var gl = this.gl, p = this.program, d = [], i;
      gl.useProgram(p);
      gl.uniformMatrix4fv(p.uniforms.uViewProj, false, VP);
      gl.uniformMatrix4fv(p.uniforms.uTexVP, false, VP);
      gl.uniform1i(p.uniforms.uTex, 0);
      gl.uniform3fv(p.uniforms.uEye, eye);
      gl.uniform1f(p.uniforms.uTime, this.now % 3600);
      gl.uniform1f(p.uniforms.uFlare, this.flare);
      for (i = 0; i < 4; i++) {
        var q = this.drops[i];
        d = d.concat(q ? [q.p[0], q.p[1], q.p[2], q.age] : [0, 0, 0, 0]);
      }
      gl.uniform4fv(p.uniforms.uDrops, d);
      gl.activeTexture(gl.TEXTURE0);
      gl.bindBuffer(gl.ARRAY_BUFFER, this.quad);
      gl.enableVertexAttribArray(p.attribs.aPos);
      gl.vertexAttribDivisor(p.attribs.aPos, 0);
      gl.enableVertexAttribArray(p.attribs.aUV);
      gl.vertexAttribDivisor(p.attribs.aUV, 0);
      gl.enable(gl.CULL_FACE);
      gl.cullFace(gl.BACK);
    };
    var CORNERS = [0, 1, 2, 0, 2, 3], AT = [[0, 0], [1, 0], [1, 1], [0, 1]];
    System.prototype.pane = function (pane, pl, node) {
      var gl = this.gl, p = this.program, d = this.data, c = pane.c, k = 0;
      for (var i = 0; i < 6; i++) {
        var j = CORNERS[i];
        d[k++] = c[j][0]; d[k++] = c[j][1]; d[k++] = c[j][2]; d[k++] = AT[j][0]; d[k++] = AT[j][1];
      }
      gl.bufferData(gl.ARRAY_BUFFER, d, gl.DYNAMIC_DRAW);
      gl.vertexAttribPointer(p.attribs.aPos, 3, gl.FLOAT, false, 20, 0);
      gl.vertexAttribPointer(p.attribs.aUV, 2, gl.FLOAT, false, 20, 12);
      gl.bindTexture(gl.TEXTURE_2D, node ? this.picture(node.index).tex : this.r.atlas);
      gl.uniform2f(p.uniforms.uShare, node ? node.shareX : 1, node ? node.shareY : 1);
      gl.uniform4f(p.uniforms.uKind, pl.mode, node ? 1 : 0, pane.a === undefined ? 1 : pane.a, pane.seed || 0);
      gl.uniform3f(p.uniforms.uO, c[0][0], c[0][1], c[0][2]);
      gl.uniform3f(p.uniforms.uR, c[1][0] - c[0][0], c[1][1] - c[0][1], c[1][2] - c[0][2]);
      gl.uniform3f(p.uniforms.uU, c[3][0] - c[0][0], c[3][1] - c[0][1], c[3][2] - c[0][2]);
      gl.uniform2f(p.uniforms.uSize, pane.w, pane.h);
      gl.uniform3fv(p.uniforms.uTint, pl.tint);
      gl.uniform3fv(p.uniforms.uFar, pl.far);
      gl.drawArrays(gl.TRIANGLES, 0, 6);
    };
    /* Every pane there is, as the eye in ``node`` sees it: a picture where
       one was drawn, silver where not.  ``wet`` ones are laid over the
       finished floor instead. */
    System.prototype.panes = function (node, groups, wet) {
      var gl = this.gl, r = this.r, any = false, self = this;
      groups.forEach(function (g) {
        for (var i = 0; i < g.planes.length; i++) {
          var pl = g.planes[i], n = pl.n, e = node.eye;
          if (!!pl.flat !== !!wet || pl === node.plane) continue;
          if (e[0] * n[0] + e[1] * n[1] + e[2] * n[2] - pl.d < 0.01) continue;
          var kid = node.kids[pl.key];
          if (wet && !kid) continue;
          for (var j = 0; j < pl.panes.length; j++) {
            if (!windowOf(node.VP, pl.panes[j].c, node.box)) continue;
            if (!any) {
              any = true;
              self.ready(node.VP, node.eye);
              gl.frontFace(node.flip ? gl.CW : gl.CCW);
              gl.enable(gl.DEPTH_TEST);
              if (wet) { gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA); gl.depthMask(false); }
              else { gl.disable(gl.BLEND); gl.depthMask(true); }
            }
            self.pane(pl.panes[j], pl, kid);
          }
        }
      });
      if (any) { gl.depthMask(true); gl.disable(gl.BLEND); gl.frontFace(gl.CCW); }
      return r;
    };

    // ------------------------------------------------------------ the frame
    /* What is in your hand is drawn a foot from the eye: hide it while the
       pictures are drawn (your body is in them, holding it properly). */
    System.prototype.hands = function (hide) {
      var r = this.r, e = r.eye, f = r.forward, rt = r.right, u = r.up, saved = [], sets = [r.dynamic, r.dynamicGlass];
      if (!hide) {
        (this.hidden || []).forEach(function (s) { s[0].data.set(s[2], s[1]); s[0].dirty = true; });
        this.hidden = null;
        return;
      }
      for (var s = 0; s < 2; s++) {
        for (var k in sets[s]) {
          var b = sets[s][k], d = b.data;
          for (var i = 0; i < b.count; i++) {
            var o = i * R.STRIDE, x = d[o + 12] - e[0], y = d[o + 13] - e[1], z = d[o + 14] - e[2];
            if (x * x + y * y + z * z > 22) continue;
            var ahead = x * f[0] + y * f[1] + z * f[2], side = x * rt[0] + z * rt[2], up = x * u[0] + y * u[1] + z * u[2];
            if (ahead < 0.9 || ahead > 4.4 || side < -0.2 || side > 2.2 || up > 0.4 || up < -2.4) continue;
            saved.push([b, o, d.slice(o, o + 12)]);
            for (var q = 0; q < 12; q++) d[o + q] = 0;
            b.dirty = true;
          }
        }
      }
      this.hidden = saved;
    };
    System.prototype.frame = function () {
      var r = this.r;
      var now = this.now = Rigs.clock();
      this.tempo();
      this.drops = this.drops.filter(function (q) { q.age = now - q.at; return q.age > 0 && q.age < 3.2; }).slice(-4);
      var sun = r.sunColor, sky = r.skyAmbient, ground = r.groundAmbient;
      if (this.lights) this.lights(r);
      var root = { eye: r.eye, V: r.view, VP: r.viewProj, box: [-1, -1, 1, 1], depth: 0, flip: false, kids: {} };
      var nodes = this.failed ? [] : this.choose(root);
      var ghosts = this.sets.ghosts, stats = [r.stats.instances, r.stats.draws];
      if (nodes.length) {
        this.fit();
        if (this.look) this.look(this, nodes);          // your own body, for the glass
        var first = !this.third;
        if (first) this.hands(true);
        this.kept = { vp: r.viewProj, ivp: r.invViewProj, eye: r.eye, st: r.staticBatches, tr: r.transparent,
                      dy: r.dynamic, dg: r.dynamicGlass };
        for (var i = nodes.length - 1; i >= 0; i--) this.draw(nodes[i], first);
        this.restore();
        if (first) this.hands(false);
      }
      r.stats.instances = stats[0]; r.stats.draws = stats[1];
      // ---- and now the frame itself: the glass hung first, the room before it
      r.clear();
      if (!r.transparentBackground) r.drawSky();
      if (!this.failed) this.panes(root, this.groups, false);
      var dy = r.dynamic, dg = r.dynamicGlass;
      r.dynamic = together(dy, [ghosts], 'solid');
      r.dynamicGlass = together(dg, [ghosts], 'clear');
      r.drawScene();
      r.dynamic = dy; r.dynamicGlass = dg;
      if (!this.failed) this.panes(root, this.groups, true);
      r.drawTags();
      r.sunColor = sun; r.skyAmbient = sky; r.groundAmbient = ground;
    };
    System.prototype.draw = function (node, first) {
      var r = this.r, gl = this.gl, k = this.kept, pl = node.plane, sets = this.sets, g = node.g;
      var w = Math.max(16, Math.round(this.w * node.share)), h = Math.max(16, Math.round(this.h * node.share));
      var shown = (pl.feed && pl.feed.show && this.known[pl.feed.show]) || g;
      var pic = this.picture(node.index), st = this.scenery(shown);
      node.shareX = w / this.w; node.shareY = h / this.h;
      gl.bindFramebuffer(gl.FRAMEBUFFER, this.many ? this.many.f : pic.fbo);
      gl.viewport(0, 0, w, h);
      var b = node.box;
      var x0 = Math.max(0, Math.floor((b[0] * 0.5 + 0.5) * w) - 3), y0 = Math.max(0, Math.floor((b[1] * 0.5 + 0.5) * h) - 3);
      var x1 = Math.min(w, Math.ceil((b[2] * 0.5 + 0.5) * w) + 3), y1 = Math.min(h, Math.ceil((b[3] * 0.5 + 0.5) * h) + 3);
      gl.enable(gl.SCISSOR_TEST);
      gl.scissor(x0, y0, x1 - x0, y1 - y0);
      var c = shown.dark || r.fogColor;
      gl.clearColor(c[0], c[1], c[2], 1);
      gl.depthMask(true);
      gl.enable(gl.DEPTH_TEST);
      gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
      r.viewProj = node.VP;
      r.eye = node.eye;
      if (shown.sky) {
        var plain = M.multiply(new Float32Array(16), pl.feed ? node.P : r.proj, node.V);
        r.invViewProj = M.invert(new Float32Array(16), plain) || k.ivp;
        gl.frontFace(gl.CCW);
        r.drawSky();
      }
      this.panes(node, [shown], false);
      var body = first ? [sets.self, null, sets.late, sets.other][pl.who || 0] : null;
      var extra = pl.feed ? [body] : [sets.only, body];
      r.staticBatches = st.solid;
      r.transparent = st.clear;
      r.dynamic = together(k.dy, extra, 'solid');
      r.dynamicGlass = together(k.dg, extra, 'clear');
      gl.frontFace(node.flip ? gl.CW : gl.CCW);
      r.drawScene();
      gl.frontFace(gl.CCW);
      if (this.many) {
        gl.bindFramebuffer(gl.READ_FRAMEBUFFER, this.many.f);
        gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER, pic.fbo);
        gl.blitFramebuffer(x0, y0, x1, y1, x0, y0, x1, y1, gl.COLOR_BUFFER_BIT, gl.NEAREST);
      }
      gl.disable(gl.SCISSOR_TEST);
    };
    /* Fewer pictures on a machine that cannot keep up, more on one that can. */
    System.prototype.tempo = function () {
      var at = global.performance ? performance.now() : 0, gap = at - (this.last || at);
      this.last = at;
      if (!this.live) return;
      if (gap > 0 && gap < 250) this.pace += (gap - this.pace) * 0.05;
      if (++this.beat < 50) return;
      this.beat = 0;
      if (this.pace > 27) this.budget = Math.max(1, this.budget - 1.5);
      else if (this.pace < 18.5) this.budget = Math.min(11, this.budget + 1);
    };

    // ------------------------------------------------------------ outwards
    /* The panes of a room, sorted into planes: a picture serves every pane
       that lies in the same one.  ``rows``: [x, y, z (the middle), yaw it
       looks, w, h, mode, who, seed]; yaw 'up' lies flat. */
    function planes(rows, o) {
      var by = {}, list = [];
      rows.forEach(function (q) {
        var up = q[3] === 'up', yaw = up ? 0 : q[3], n = up ? [0, 1, 0] : [Math.sin(yaw), 0, Math.cos(yaw)];
        var rt = up ? [1, 0, 0] : [Math.cos(yaw), 0, -Math.sin(yaw)], u = up ? [0, 0, -1] : [0, 1, 0];
        var w = q[4] / 2, h = q[5] / 2, c = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(function (k) {
          return [q[0] + rt[0] * w * k[0] + u[0] * h * k[1], q[1] + rt[1] * w * k[0] + u[1] * h * k[1],
                  q[2] + rt[2] * w * k[0] + u[2] * h * k[1]];
        });
        var d = n[0] * q[0] + n[1] * q[1] + n[2] * q[2], mode = q[6] || 0, who = q[7] || 0;
        var key = [o.g, n[0].toFixed(3), n[1].toFixed(3), n[2].toFixed(3), d.toFixed(2), mode, who].join();
        var pl = by[key];
        if (!pl) {
          pl = by[key] = { key: key, n: n, d: d, mode: mode, who: who, panes: [], flat: mode > 8.6, thru: mode === 6 && !!o.thru,
                           tint: mode === 10 ? [0.55, 0.68, 0.95] : (mode === 9 ? [0.85, 0.85, 1.0] : [0.93, 0.97, 0.96]), far: o.far,
                           wide: mode > 0 && mode < 6, worth: mode > 8.6 ? 0.5 : (mode === 7 || mode === 8 ? 3 : 1) };
          list.push(pl);
        }
        pl.panes.push({ c: c, n: n, w: q[4], h: q[5], seed: q[8] || 0 });
      });
      return list;
    }
    return {
      of: function (r) {
        if (!r) return null;
        if (!r.palaisGlass) {
          r.palaisGlass = new System(r);
          r.palaisGlass.live = !!(global.gameClient && global.gameClient.renderer === r);
          if (!r.palaisGlass.live) r.palaisGlass.budget = 11;
        }
        r.palaisGlass.fresh();
        return r.palaisGlass;
      },
      planes: planes, within: within
    };
  })();

  /* A rig that is drawn only when the eye is somewhere it can be seen from:
     in one of ``see`` (boxes), in none of ``hide``.  (The engine draws
     whatever is within a few hundred units, walls or no walls, and here every
     mirror draws it again.) */
  function moves(kind, make) {
    Rigs.register(kind, function (spec, ctx) {
      var rig = make(spec, ctx), draw = rig && rig.draw;
      if (draw && (spec.see || spec.hide)) rig.draw = function (pen, t, c) {
        var e = pen.eye;
        if (e && Glass && ((spec.see && !Glass.within(e, spec.see)) || (spec.hide && Glass.within(e, spec.hide)))) return;
        draw.call(rig, pen, t, c);
      };
      return rig;
    });
  }
  /* The same for one of the world's own kinds (``of``). */
  moves('palais_in', function (spec, ctx) {
    var q = {}, k;
    for (k in spec) q[k] = spec[k];
    q.kind = spec.of;
    return Rigs.build({ markers: { extra: { rigs: [q] } } }, ctx)[0] || null;
  });

  // ---------------------------------------------- the glass, room by room
  Rigs.register('palais_glass', function (spec) {
    if (!Glass) return null;
    var far = spec.dark ? rgb(spec.dark) : [0.12, 0.10, 0.2];
    var g = { id: spec.g, eyes: spec.eyes, show: spec.show || [], sky: !!spec.sky, walls: spec.walls && spec.walls.length ? spec.walls : null,
              dark: spec.dark ? far : null, planes: Glass.planes(spec.panes, { g: spec.g, thru: spec.thru, far: far }) };
    if (spec.feed) g.planes.forEach(function (pl) { pl.feed = spec.feed; });
    return {
      radius: 1e6,
      draw: function (pen) {
        var S = Glass.of(pen.r);
        if (!S) return;
        S.known[g.id] = g;
        S.groups.push(g);
        S.look = myself;
      }
    };
  });

  /* Your own body, for the glass: standing where you are; as you were a
     second ago, for a mirror that is late; as somebody else, for the one that
     is mistaken.  Nothing when it is in the room to be seen already. */
  function myself(S, nodes) {
    var c = global.gameClient, A = global.Avatar;
    S.third = true;
    if (!c || c.renderer !== S.r || !c.local || !c.myId || !A) return;
    var ar = c.arena, me = c.local;
    if (c.thirdPerson || !me.alive || (ar && (ar.forcesThird() || ar.camera()))) return;
    S.third = false;
    var m = S.mine || (S.mine = { self: {}, late: {}, other: {}, was: [], at: S.now });
    var dt = clamp(S.now - m.at, 0, 0.1);
    m.at = S.now;
    m.was.push({ at: S.now, p: me.pos.slice(), yaw: me.yaw, pitch: me.pitch, anim: me.anim });
    while (m.was.length > 2 && m.was[1].at < S.now - 1.1) m.was.shift();
    function body(set, memory, avatar, holding, id, q) {
      var parts = A.build(avatar, { position: q.p, yaw: q.yaw, pitch: q.pitch, time: c.time, holding: holding,
                                    pose: A.smoothPose(memory, q.anim, c.time, 0, avatar, dt) });
      if (ar) parts = ar.avatarParts({ id: id, pos: q.p, yaw: q.yaw, team: c.myTeam, avatar: avatar, alive: true }, parts, id === c.myId);
      for (var i = 0; i < parts.length; i++) set.push(parts[i]);
    }
    var here = m.was[m.was.length - 1], want = {};
    nodes.forEach(function (n) { want[n.plane.who || 0] = true; });
    if (want[0]) body(S.sets.self, m.self, c.avatar, c.currentWeapon(), c.myId, here);
    if (want[2]) body(S.sets.late, m.late, c.avatar, c.currentWeapon(), c.myId, m.was[0]);
    if (want[3]) {
      var ids = Object.keys(c.players).filter(function (id) { return c.players[id].avatar; }).sort();
      var who = ids.length ? c.players[ids[(c.myId * 7 + 3) % ids.length]] : null;
      body(S.sets.other, m.other, who ? who.avatar : c.avatar, null, who ? who.id : c.myId, here);
    }
  }

  /* The light in each room: the lamps are what they are, but the room they
     are in gives everything in it a colour (``zones``: where, and what
     colour; "scene" the Hexagon's own, "tiles" and "water" theirs). */
  var SCENES = [[0.84, 1.0, 0.74], [1.0, 0.86, 0.62], [0.78, 0.94, 1.1]];
  Rigs.register('palais_light', function (spec) {
    var at = null, k = 0, col = [1, 1, 1], last = 0, was = [0, 0, 0];
    function shade(t, name) {
      if (name === 'scene') {
        var s = sceneAt(t), o = [0, 0, 0];
        for (var i = 0; i < 3; i++) for (var j = 0; j < 3; j++) o[j] += SCENES[i][j] * s.w[i];
        return o.map(function (v) { return v * (0.45 + 0.55 * s.lit); });
      }
      if (name === 'tiles') return hue(t * 0.04, 0.55, 0.78);
      if (name === 'water') return hue(t * 0.05 + 0.5, 0.6, 0.76);
      return rgb(name);
    }
    return {
      radius: 1e6,
      draw: function (pen, t) {
        var S = Glass && Glass.of(pen.r);
        if (!S) return;
        S.lights = function (r) {
          var e = r.eye, z = null, dt = clamp(t - last, 0, 0.2);
          // (put somewhere else at once: the light does not ease after you)
          if (Math.abs(t - last) > 1 || Math.hypot(e[0] - was[0], e[1] - was[1], e[2] - was[2]) > 9) dt = 9;
          last = t; was = e;
          for (var i = 0; i < spec.zones.length && !z; i++) if (Glass.within(e, [spec.zones[i]])) z = spec.zones[i];
          var want = z ? shade(t, z[6]) : at, ease = Math.min(1, dt * 4);
          if (want) for (i = 0; i < 3; i++) col[i] += (want[i] - col[i]) * (k < 0.02 ? 1 : ease);
          k += ((z ? 1 : 0) - k) * ease;
          at = want;
          if (k < 0.01) return;
          var c = col, sun = r.sunColor, sky = r.skyAmbient, ground = r.groundAmbient;
          r.sunColor = [0, 1, 2].map(function (i) { return lerp(sun[i], (sun[i] * 0.45 + c[i] * 0.55) * 0.98, k); });
          r.skyAmbient = [0, 1, 2].map(function (i) { return lerp(sky[i], 0.10 + c[i] * 0.36, k); });
          r.groundAmbient = [0, 1, 2].map(function (i) { return lerp(ground[i], 0.05 + c[i] * 0.38, k); });
        };
      }
    };
  });

  /* What the Hexagon's lamps are showing: which scene, how much of each
     (``w``), how far round the drums have come (``turn``, thirds of a turn)
     and how bright it is (it goes dark while they move). */
  var STAY = 28, MOVE = 3.4;
  function sceneAt(t) {
    var n = Math.floor(t / STAY), u = t - n * STAY, k = u > STAY - MOVE ? smooth((u - STAY + MOVE) / MOVE) : 0;
    var a = ((n % 3) + 3) % 3, w = [0, 0, 0];
    w[a] = 1 - k; w[(a + 1) % 3] = k;
    return { scene: a, w: w, turn: n + k, lit: 1 - Math.sin(k * Math.PI) * 0.85, k: k };
  }

  // ================================================================ rigs
  function neon(pen, f, at, s, c, a, kind) { pen.part(f, kind || 'box', at, s, c, a === undefined ? { m: 'neon' } : { m: 'neon', a: a }); }
  /* A lamp straight into the batch, its colour three numbers (a wave of them
     never makes a string a frame). */
  function bulb(pen, p, s, c, k, yaw) {
    pen.r.pushRaw('box', p[0], p[1], p[2], 0, yaw || 0, 0, s, s, s, [c[0] * k, c[1] * k, c[2] * k], 1, 0, 2, 0, null);
  }
  /* A thin hoop lying level: ``n`` short bars, not a tyre. */
  function hoop(pen, f, y, r, w, h, c, n, o) {
    for (var k = 0; k < n; k++) {
      var a = k * TAU / n;
      pen.part(child(f, [Math.sin(a) * r, y, Math.cos(a) * r], 0, a, 0), 'box', [0, 0, 0], [TAU * r / n * 1.03, h, w], c, o);
    }
  }
  function near(ctx, p, r) {
    var v = ctx.viewer && ctx.viewer();
    return !!(v && v.eye && Math.hypot(v.eye[0] - p[0], v.eye[1] - p[1], v.eye[2] - p[2]) < r);
  }
  /* Something heard now and then by whoever is near: every ``n`` seconds. */
  function chime(ctx, p, n, r, sound, vol, seed) {
    var last = -1;
    return function (t) {
      var k = Math.floor((t + (seed || 0)) / n);
      if (k === last) return;
      var first = last < 0;
      last = k;
      if (!first && ctx.sound && near(ctx, p, r)) ctx.sound(sound, p, vol);
    };
  }

  // ---------------------------------------------------------- the Hexagon
  /* The drums in the corners turn a third of the way round, the lamps go
     down and come up another colour, and the hall is a jungle, the Alhambra
     or a palace of ice: flats on the drums, the rest let down out of the
     dome.  In the mirrors it goes on for ever. */
  moves('palais_hall', function (spec, ctx) {
    var P = spec.p, H = spec.h, TOP = spec.top, R = spec.r, turned = -1;
    var BULB = [[0.75, 1.0, 0.45], [1.0, 0.82, 0.38], [0.72, 0.92, 1.0]];
    function flat(pen, f, kind) {              // one side of a drum: its picture stands out from it
      var i;
      if (kind === 0) {
        pen.part(f, 'box', [0, H / 2, 0], [3.7, H, 0.24], '#1f5a34');
        for (i = 0; i < 5; i++) {
          var s = i % 2 ? 1 : -1, y = 2.6 + i * 3.9;
          pen.part(f, 'box', [s * 0.5, y, 0.2], [0.5, 3.6, 0.3], '#6a4a2a', { rz: s * 0.12 });
          pen.part(f, 'leaf', [s * 1.2, y + 1.2, 0.5], [1.7, 4.4, 0.5], i % 2 ? '#3aa04a' : '#7ac84a', { rz: -s * 0.7, rx: 0.3 });
          pen.part(f, 'leaf', [-s * 1.1, y + 2.6, 0.6], [1.5, 3.8, 0.5], '#2f8a3a', { rz: s * 0.8, rx: 0.35 });
          if (pen.near) pen.part(f, 'sph', [s * 0.9, y + 0.2, 0.8], [0.9, 0.9, 0.7], ['#ff5a8a', '#ffb03a', '#c06aff'][i % 3]);
        }
      } else if (kind === 1) {
        pen.part(f, 'box', [0, H / 2, 0], [3.7, H, 0.24], '#8a2a24');
        for (i = 0; i < 4; i++) {
          var h = 2.4 + i * 4.9;
          pen.part(f, 'box', [0, h, 0.18], [2.3, 3.4, 0.2], '#2a1a3a');
          pen.part(f, 'cyl', [0, h + 1.7, 0.2], [2.9, 0.24, 2.9], GOLD, { rx: Math.PI / 2, m: 'metal' });
          pen.part(f, 'cyl', [0, h + 1.7, 0.27], [2.2, 0.24, 2.2], '#2a1a3a', { rx: Math.PI / 2 });
          neon(pen, f, [0, h + 0.9, 0.5], [0.7, 0.9, 0.5], i % 2 ? '#ffb84a' : '#ff7a4a');
          pen.part(f, 'box', [-1.5, h, 0.2], [0.36, 4.2, 0.3], GOLD, { m: 'metal' });
          pen.part(f, 'box', [1.5, h, 0.2], [0.36, 4.2, 0.3], GOLD, { m: 'metal' });
        }
      } else {
        pen.part(f, 'box', [0, H / 2, 0], [3.7, H, 0.24], '#a8dcf4');
        for (i = 0; i < 7; i++) {
          var x = -1.5 + (i % 4) * 1.0, l = 3 + hash(i) * 6;
          pen.part(f, 'cone', [x, H - l / 2 - (i > 3 ? 6 : 0), 0.4], [0.9, l, 0.7], '#e8fbff', { rx: Math.PI, m: 'glass', a: 0.86 });
          if (pen.near) neon(pen, f, [x, 1.2 + i * 2.6, 0.24], [0.5, 0.5, 0.2], '#ffffff', 0.8);
        }
        pen.part(f, 'cone', [-0.8, 2.6, 0.5], [1.4, 5.2, 0.9], '#d8f6ff', { m: 'glass', a: 0.86 });
        pen.part(f, 'cone', [0.9, 1.8, 0.5], [1.2, 3.6, 0.9], '#c8f0ff', { m: 'glass', a: 0.86 });
      }
    }
    return {
      radius: 60,
      update: function (dt) {},
      draw: function (pen, t) {
        var s = sceneAt(t), ph = phantoms(ctx), i, j, a, w, near_ = pen.near;
        if (s.k > 0 && turned !== Math.floor(s.turn)) {
          turned = Math.floor(s.turn);
          if (ctx.sound && near(ctx, P, 60)) ctx.sound('wd_palais_drums', P, 0.7);
        }
        spec.pts.forEach(function (q, n) {
          var home = Math.atan2(P[0] - q[0], P[2] - q[2]);
          for (var k = 0; k < 3; k++) {
            var f = frame([q[0], q[1] + 1.2, q[2]], home + (k - s.turn) * TAU / 3 + 0, 1);
            if (near_ || k === 0) flat(pen, child(f, [0, 0, 1.12], 0, 0, 0), k);
          }
          var cap = frame([q[0], q[1] + 1.2 + H, q[2]], home - s.turn * TAU / 3, 1);
          pen.part(cap, 'cyl', [0, 0.1, 0], [4.8, 0.5, 4.8], GOLD, { m: 'metal' });
          for (k = 0; k < 6; k++) bulb(pen, point(cap, [Math.sin(k * TAU / 6) * 2.4, 0.2, Math.cos(k * TAU / 6) * 2.4]), 0.45, BULB[s.scene], 0.5 + s.lit * 0.6);
        });
        // ---- let down out of the dome
        w = s.w[0];
        if (w > 0.02) {
          var up = (1 - w) * 18;
          for (i = 0; i < 24; i++) {
            a = i * TAU / 24 + 0.1;
            var r = R - 2.6 - (i % 3) * 2.0, face = Math.min(Math.abs(Math.sin(a)), Math.abs(Math.cos(a))) < 0.42, h = TOP - (face ? 1.5 : 6) - (i % 4) * (face ? 0.6 : 2.2) + up, sway = Math.sin(t * 0.8 + i) * 0.06;
            var lf = frame([P[0] + Math.sin(a) * r, P[1] + h, P[2] + Math.cos(a) * r], a, 1);
            pen.part(lf, 'leaf', [0, -2.2, 0], [2.8, 6.4, 0.7], i % 2 ? '#3aa04a' : '#2f7a3a', { rx: Math.PI + 0.5 + sway, rz: (i % 2 ? 0.4 : -0.4) });
            if (i % 3 === 0 && !face) {
              var len = 5 + hash(i) * 6;
              pen.part(lf, 'cyl', [0.6, -len / 2, 0], [0.16, len, 0.16], '#4a7a2a', { rz: sway });
              pen.part(lf, 'sph', [0.6 + sway * len, -len, 0], [1.1, 0.9, 1.1], ['#ff5a8a', '#ffb03a', '#c06aff', '#ff7a4a'][i % 4]);
            }
          }
          for (i = 0; i < 4; i++) {            // parrots
            a = t * 0.5 + i * TAU / 4; var br = 11 + Math.sin(t * 0.3 + i) * 3;
            parrot(pen, [P[0] + Math.sin(a) * br, P[1] + 15 + Math.sin(t * 0.9 + i * 2) * 2.4 + up, P[2] + Math.cos(a) * br], a + Math.PI / 2, t, i);
          }
        }
        w = s.w[1];
        if (w > 0.02) {
          up = (1 - w) * 20;
          for (i = 0; i < 18; i++) {
            a = i * TAU / 18; r = i % 3 === 0 ? 6.5 : (i % 3 === 1 ? 12 : 17); h = 14 + (i % 3) * 2.4 + Math.sin(i * 7) * 1.4 + up;
            var x = P[0] + Math.sin(a) * r, z = P[2] + Math.cos(a) * r, y = P[1] + h;
            pen.part(frame([x, y, z], 0, 1), 'cyl', [0, (TOP + 6 - h + up) / 2, 0], [0.1, TOP + 6 - h + up, 0.1], '#c8963a', { m: 'metal' });
            var lg = frame([x, y, z], t * 0.25 + i, 1);
            neon(pen, lg, [0, -0.7, 0], [1.2, 1.5, 1.2], ['#ffb84a', '#ff6a3a', '#ffe08a', '#3ad8c0'][i % 4]);
            pen.part(lg, 'cone', [0, 0.45, 0], [1.6, 0.9, 1.6], GOLD, { m: 'metal' });
            if (near_) pen.part(lg, 'cone', [0, -1.8, 0], [1.3, 0.8, 1.3], GOLD, { m: 'metal', rx: Math.PI });
          }
        }
        w = s.w[2];
        if (w > 0.02) {
          up = (1 - w) * 18;
          for (i = 0; i < 30; i++) {
            a = i * TAU / 30; r = R - 1.6 - (i % 2) * 2.2; var l = 3.4 + hash(i * 3) * 5.5;
            pen.part(frame([P[0] + Math.sin(a) * r, P[1] + TOP - 6 + up - l / 2, P[2] + Math.cos(a) * r], a, 1), 'cone', [0, 0, 0], [1.2, l, 1.2],
                     i % 3 ? '#d8f6ff' : '#a8e4ff', { rx: Math.PI, m: 'glass', a: 0.85 });
          }
          for (i = 0; i < 70; i++) {            // snow
            var u = turn(t, 9 + hash(i) * 5, hash(i * 5)), sx = (hash(i * 2) - 0.5) * 34 + Math.sin(t * 0.7 + i) * 0.8, sz = (hash(i * 7) - 0.5) * 34;
            if (Math.hypot(sx, sz) > R - 2) continue;
            pen.r.pushRaw('box', P[0] + sx, P[1] + (1 - u) * 24, P[2] + sz, t + i, i, 0, 0.26, 0.26, 0.26, [1, 1, 1], 0.95 * w, 0, 2, 0, null);
          }
          for (i = 0; i < 9; i++) {             // the northern lights, under the dome
            var au = frame([P[0] + (i - 4) * 4.2, P[1] + TOP + 5 + Math.sin(t * 0.5 + i * 0.7) * 1.8, P[2] + Math.sin(t * 0.33 + i * 0.6) * 5], 0.3 * Math.sin(t * 0.2 + i), 1);
            neon(pen, au, [0, 0, 0], [0.5, 7, 11], ['#5affc0', '#5ac8ff', '#b06aff'][i % 3], 0.2 * w);
          }
        }
        // ---- the lamps along the ribs of the dome and round its foot: a wave
        // runs up them; they flare when the glass sings
        var c = BULB[s.scene], d = BULB[(s.scene + 1) % 3], mix = s.k > 0.5 ? d : c, b;
        for (i = 0; i < 6; i++) {
          a = i * TAU / 6 + TAU / 12;
          for (j = 0; j < 9; j++) {
            var v = j / 8, rr = (R / 0.866 - 1.4) * (1 - v * v * 0.72), yy = TOP + 3.4 + v * 15.6;
            b = ph ? 1.2 : (0.35 + 0.75 * Math.max(0, Math.sin(t * 2.4 - j * 0.6 + i))) * s.lit + 0.12;
            bulb(pen, [P[0] + Math.sin(a) * rr, P[1] + yy, P[2] + Math.cos(a) * rr], 0.75, ph ? [1, 1, 0.96] : mix, b, a);
          }
        }
        for (i = 0; i < 48; i++) {
          a = i * TAU / 48;
          var cr = (R - 1.2) / Math.cos(((a + TAU / 12) % (TAU / 6)) - TAU / 12);
          b = ph ? 1.2 : (0.4 + 0.7 * (Math.sin(t * 3 + i * 0.785) > 0 ? 1 : 0)) * s.lit + 0.1;
          bulb(pen, [P[0] + Math.sin(a) * cr, P[1] + H + 1.7, P[2] + Math.cos(a) * cr], 0.6, ph ? [1, 1, 0.96] : mix, b, a);
        }
      }
    };
  });
  function parrot(pen, p, yaw, t, i) {
    var f = frame(p, yaw, 1), k = Math.sin(t * 9 + i) * 0.8, c = ['#e83a3a', '#3a8ae8', '#f2c83a', '#3ac86a'][i % 4], d = ['#f2c83a', '#f2c83a', '#e83a3a', '#e83a8a'][i % 4];
    pen.part(f, 'box', [0, 0, 0], [0.7, 0.8, 1.7], c);
    pen.part(f, 'box', [0, 0.5, 0.9], [0.66, 0.7, 0.7], c); pen.part(f, 'box', [0, 0.4, 1.35], [0.3, 0.34, 0.34], '#2a2a2a');
    pen.part(f, 'box', [0, -0.1, -1.5], [0.44, 0.16, 1.6], d);
    pen.part(child(f, [0.3, 0.2, 0], 0, 0, -k), 'box', [0.9, 0, 0], [1.8, 0.12, 1.0], d);
    pen.part(child(f, [-0.3, 0.2, 0], 0, 0, k), 'box', [-0.9, 0, 0], [1.8, 0.12, 1.0], d);
  }

  /* The ball that goes on in the glass.  Couples waltz round the Hexagon in
     every mirror of it, and there is nobody on the floor.  While phantoms are
     out, the floor in the glass is as empty as the one in front of it. */
  moves('palais_ball', function (spec, ctx) {
    var P = spec.p, gowns = ['#c8324a', '#3a6ac8', '#e8b83a', '#8a3ac8', '#2a9a7a', '#f2f0ea', '#e8709a'];
    var LADY = { hat: W.HATS.tiara, wear: [W.WEAR.pearls] }, GENT = { hat: 'tophat', hatColour: '#1a1a22', wear: [W.WEAR.bowtie('#f4f4f4')] };
    return {
      radius: 60,
      draw: function (pen, t) {
        var S = Glass && Glass.of(pen.r), eye = pen.eye;
        if (!S || phantoms(ctx) || !eye || Math.hypot(eye[0] - P[0], eye[2] - P[2]) > 44 || eye[1] < P[1] - 1) return;
        var glass = new Rigs.Pen(S.sets.only);
        glass.near = true; glass.eye = eye;
        for (var i = 0; i < spec.n; i++) {
          var a = t * 0.24 + i * TAU / spec.n, r = spec.r + (i % 2 ? 2.4 : -1.6), step = Math.abs(Math.sin(t * 2.6 + i));
          var c = frame([P[0] + Math.sin(a) * r, P[1] + 0.16 + step * 0.12, P[2] + Math.cos(a) * r], t * 1.3 + i * 1.1, 1);
          var sway = Math.sin(t * 2.6 + i) * 0.06;
          var g = child(c, [0, 0, 0.95], 0, Math.PI, 0), l = child(c, [0, 0, -0.95], 0, 0, 0);
          W.person(glass, g, W.mix(GENT, { aimL: [1.7, 1.9, 0.5], aimR: [-0.7, 1.2, 1.4], sway: sway, ll: sway * 3, rl: -sway * 3, t: t }));
          W.person(glass, l, W.mix(LADY, { aimR: [-1.7, 1.9, 0.5], aimL: [0.6, 2.0, 1.4], sway: -sway, nod: -0.12, t: t }));
          glass.part(l, 'cone', [0, 1.35, 0], [4.0, 2.9, 4.0], gowns[i % gowns.length]);
          glass.part(l, 'cyl', [0, 0.14, 0], [4.1, 0.28, 4.1], gowns[i % gowns.length]);
        }
      }
    };
  });

  /* A visitor in the maze's mirrors who is not in the maze. */
  moves('palais_visitor', function (spec) {
    var path = spec.path, long = W.pathLength(path);
    return {
      radius: 80,
      draw: function (pen, t) {
        var S = Glass && Glass.of(pen.r), e = pen.eye;
        if (!S || !e || Math.hypot(e[0] - spec.p[0], e[2] - spec.p[2]) > 46 || e[1] < spec.p[1] - 1 || e[1] > spec.p[1] + 13) return;
        var glass = new Rigs.Pen(S.sets.only), q = W.along(path, turn(t, long / 2.6)), f = child(frame([q[0], q[1], q[2]], q[3], 1.5), [0, 0, 0], 0, 0, Math.sin(t * 6) * 0.13);
        glass.near = true;
        glass.part(f, 'box', [0, 1.25, 0], [1.5, 2.1, 1.3], '#22242e'); glass.part(f, 'box', [0, 1.15, 0.62], [1.1, 1.8, 0.2], '#f6f4ee');
        glass.part(f, 'box', [0, 2.7, 0.05], [1.2, 0.95, 1.1], '#22242e'); glass.part(f, 'box', [0, 2.6, 0.56], [0.9, 0.6, 0.12], '#f6f4ee');
        glass.part(f, 'box', [0, 2.55, 0.85], [0.36, 0.24, 0.6], '#ffa02a');
        [-1, 1].forEach(function (s) {
          glass.part(f, 'box', [s * 0.26, 2.78, 0.64], [0.14, 0.18, 0.05], '#1a1a1a');
          glass.part(child(f, [s * 0.78, 1.95, 0], 0, 0, s * (0.35 + Math.sin(t * 6 + s) * 0.15)), 'box', [0, -0.7, 0], [0.2, 1.5, 0.8], '#22242e');
          glass.part(child(f, [s * 0.4, 0.12, 0.1], Math.max(0, Math.sin(t * 6 + s * 1.57)) * -0.5, 0, 0), 'box', [0, 0, 0.15], [0.6, 0.2, 0.9], '#ffa02a');
        });
        glass.part(f, 'cyl', [0, 3.35, 0], [1.1, 0.5, 1.1], '#8a1a24'); glass.part(f, 'cyl', [0, 3.14, 0], [1.5, 0.12, 1.5], '#1a1a22');
      }
    };
  });

  // ---------------------------------------------------- lamps by the hundred
  moves('palais_chandelier', function (spec, ctx) {
    var c = rgb(spec.colour || '#fff0b8'), metal = spec.metal || GOLD, n = spec.rings, R = spec.r, D = spec.drop, seed = spec.seed || 0;
    return {
      radius: R + 12,
      draw: function (pen, t) {
        var f = frame(spec.p, t * 0.06 + seed, 1), i, k, ph = phantoms(ctx);
        if (!spec.flat) { pen.part(f, 'cyl', [0, -D / 2, 0], [0.24, D, 0.24], metal, { m: 'metal' }); pen.part(f, 'sph', [0, -D * 0.62, 0], [1.5, 1.9, 1.5], metal, { m: 'metal' }); }
        for (i = 0; i < n; i++) {
          var r = R * (1 - i * 0.62 / Math.max(1, n - 1)), y = -D + i * D * 0.2, m = 8 + (n - 1 - i) * 4;
          hoop(pen, f, y, r, 0.36, 0.34, metal, 14 - i * 2, { m: 'metal' });
          for (k = 0; k < m; k++) {
            var a = k * TAU / m, b = ph ? 1.25 : 0.62 + 0.45 * Math.sin(t * 3 - k * TAU / m * 2 + i * 1.4);
            var q = point(f, [Math.sin(a) * r, y + 0.58, Math.cos(a) * r]);
            pen.r.pushRaw('teardrop', q[0], q[1], q[2], 0, a, 0, 0.42, 0.8, 0.42, [c[0] * b, c[1] * b, c[2] * b], 1, 0, 2, 0, null);
          }
          if (!pen.near) continue;
          for (k = 0; k < m; k += 2) pen.part(f, 'gem', [Math.sin(k * TAU / m + 0.2) * r, y - 0.7, Math.cos(k * TAU / m + 0.2) * r], [0.4, 0.8, 0.4], '#e8f8ff', { m: 'glass', a: 0.75 });
          for (k = 0; k < 4; k++) pen.rod(point(f, [Math.sin(k * TAU / 4) * r, y, Math.cos(k * TAU / 4) * r]), point(f, [0, y + D * 0.3, 0]), 0.1, metal, { m: 'metal' });
        }
        if (!spec.flat) pen.part(f, 'gem', [0, -D - 1.1, 0], [1.3, 2.2, 1.3], '#f4fbff', { m: 'glass', a: 0.8 });
      }
    };
  });

  /* The Rose Room's floor: tiles that light up under whoever crosses them,
     and a ring that goes out from the middle when nobody does. */
  moves('palais_tiles', function (spec, ctx) {
    var tw = spec.w / spec.nx, td = spec.d / spec.nz;
    return {
      radius: 30,
      draw: function (pen, t) {
        if (!pen.near) return;
        var who = ctx.players ? ctx.players() : [], ring = turn(t, 5) * 26;
        for (var i = 0; i < spec.nx; i++) for (var j = 0; j < spec.nz; j++) {
          var x = spec.p[0] + (i + 0.5) * tw - spec.w / 2, z = spec.p[2] + (j + 0.5) * td - spec.d / 2, b = 0;
          var d = Math.hypot(x - spec.p[0], z - spec.p[2]);
          b = Math.max(0, 1 - Math.abs(d - ring) / 2.4) * 0.5;
          for (var q = 0; q < who.length; q++) {
            var p = who[q].pos;
            if (Math.abs(p[1] - spec.p[1]) < 3) b = Math.max(b, 1 - Math.hypot(p[0] - x, p[2] - z) / 4.2);
          }
          if (b < 0.05) continue;
          pen.r.pushRaw('box', x, spec.p[1] + 0.03, z, 0, 0, 0, tw - 0.3, 0.05, td - 0.3, hue(d * 0.05 - t * 0.1, 0.9, 0.7), Math.min(0.9, b), 0, 2, 0, null);
        }
      }
    };
  });

  moves('palais_glint', function (spec) {
    return {
      radius: 60,
      draw: function (pen, t) {
        for (var i = 0; i < spec.pts.length; i++) {
          var k = turn(t, 3.4, i * 0.37);
          if (k > 0.3) continue;
          var s = Math.sin(k / 0.3 * Math.PI) * 1.7, f = frame([spec.pts[i][0] + (hash(i) - 0.5) * 2, spec.pts[i][1] + (hash(i + 9) - 0.5) * 2.4, spec.pts[i][2]], t, 1);
          neon(pen, f, [0, 0, 0], [0.12, s, 0.12], '#ffffff'); neon(pen, f, [0, 0, 0], [s, 0.12, 0.12], '#ffffff'); neon(pen, f, [0, 0, 0], [0.12, 0.12, s], '#ffffff');
        }
      }
    };
  });

  // --------------------------------------------- the posters, the phonograph
  /* Four dancers in front of their own bill, kicking. */
  moves('palais_cancan', function (spec) {
    var skirts = ['#c8324a', '#f4f0e4', '#3a6ac8', '#e8a83a'];
    return {
      radius: 14,
      draw: function (pen, t) {
        var f = frame(spec.p, spec.yaw, 1), beat = t * 5.2 + (spec.seed || 0);
        pen.part(f, 'box', [0, -2.75, 0.5], [5.6, 0.2, 1.2], CRIMSON);
        for (var i = 0; i < 4; i++) {
          var k = Math.sin(beat + (i % 2) * Math.PI), leg = Math.max(0, k), d = child(f, [(i - 1.5) * 1.36, -2.62 + Math.abs(Math.cos(beat)) * 0.12, 0.62], 0, Math.sin(beat * 0.5) * 0.3, 0, 0.44);
          W.person(pen, d, { ll: i % 2 ? -leg * 1.9 : 0, rl: i % 2 ? 0 : -leg * 1.9, aimL: [1.9, 0.6 + leg, 0.8], aimR: [-1.9, 0.6 + leg, 0.8], lean: -leg * 0.12, t: t,
                             hat: W.HATS.catrina, hatColour: skirts[i], band: '#ffffff' });
          pen.part(d, 'cone', [0, 1.5 + leg * 0.5, -0.1], [4.4, 2.2, 3.8], skirts[i], { rx: leg * 0.4 });
          pen.part(d, 'cyl', [0, 0.62 + leg * 0.6, -0.05], [4.5, 0.34, 3.9], '#ffffff', { rx: leg * 0.4 });
        }
        for (i = 0; i < 9; i++) bulb(pen, point(f, [-2.6 + i * 0.65, -2.98, 1.0]), 0.3, [1, 0.9, 0.6], 0.55 + 0.5 * (((i + Math.floor(t * 6)) % 3) === 0 ? 1 : 0));
      }
    };
  });

  moves('palais_phono', function (spec, ctx) {
    var sing = chime(ctx, spec.p, 16, 34, 'wd_palais_waltz', 0.5, 3);
    return {
      radius: 30,
      update: function () {},
      draw: function (pen, t) {
        sing(t);
        var f = frame(spec.p, 0, 1), play = turn(t + 3, 16) * 16, on = play < 9;
        // the cylinder on its mandrel, the needle's carriage along it
        var c = child(f, [0, 5.0, 0], on ? t * 2.4 : 0, 0, 0);
        pen.part(c, 'cyl', [0, 0, 0], [2.3, 4.6, 2.3], '#3a2a4a', { rz: Math.PI / 2 });
        for (var i = 0; i < 8; i++) pen.part(c, 'box', [-2.0 + i * 0.57, 0, 0], [0.08, 2.34, 0.5], BRASS, { m: 'metal' });
        pen.part(f, 'cyl', [0, 5.0, 0], [0.5, 7.4, 0.5], BRASS, { rz: Math.PI / 2, m: 'metal' });
        var x = on ? -1.9 + play / 9 * 3.8 : -1.9;
        pen.part(f, 'box', [x, 6.4, 0.4], [0.8, 0.5, 1.6], GOLD, { m: 'metal' });
        var cr = child(f, [4.0, 5.0, 0], on ? t * 2.4 : 0, 0, 0);
        pen.part(cr, 'box', [0.2, 0.8, 0], [0.2, 1.8, 0.3], BRASS, { m: 'metal' }); pen.part(cr, 'cyl', [0.6, 1.6, 0], [0.4, 1.0, 0.4], '#6a3a1a', { rz: Math.PI / 2 });
        if (!on) return;
        for (i = 0; i < 7; i++) {                   // what comes out of the horn
          var k = turn(t, 3.2, i / 7), q = spec.q, n = frame([q[0] + k * 8, q[1] + k * 2.2 + Math.sin(t * 1.7 + i) * 0.4, q[2] + Math.sin(t * 0.9 + i * 2.1) * (0.6 + k * 4)], 0.9 + Math.sin(t + i) * 0.5, 0.7 + k * 0.5);
          var col = ['#ffd86a', '#ff8ad0', '#7affd0', '#8ab8ff'][i % 4], al = 1 - k * k;
          pen.part(n, 'sph', [0, 0, 0], [0.8, 0.6, 0.5], col, { m: 'neon', a: al }); pen.part(n, 'box', [0.34, 0.9, 0], [0.12, 1.8, 0.12], col, { m: 'neon', a: al });
          if (i % 2) pen.part(n, 'box', [0.62, 1.62, 0], [0.6, 0.34, 0.12], col, { m: 'neon', a: al, rz: -0.4 });
        }
      }
    };
  });

  /* A mannequin in a glass case, wound up to laugh. */
  moves('palais_laugher', function (spec, ctx) {
    var ha = chime(ctx, spec.p, 22, 20, 'wd_palais_laugh', 0.45, 5);
    return {
      radius: 20,
      draw: function (pen, t) {
        ha(t);
        var u = turn(t + 5, 22) * 22, on = u < 6 ? Math.sin(u / 6 * Math.PI) : 0.06, k = Math.sin(t * 13) * on;
        W.person(pen, frame(spec.p, spec.yaw, 0.82), { sit: 'chair', seat: 1.1, lean: 0.12 + k * 0.22 * 0.6 - on * 0.15, nod: -0.1 - on * 0.3 + k * 0.2, sway: Math.sin(t * 2.1) * 0.1 * on,
                 aimL: [0.5, 0.9 + k * 0.2, 0.9], aimR: [-0.5, 0.9 - k * 0.2, 0.9], hat: 'boater', wear: [W.WEAR.bowtie('#ffd23a')], kit: [{ k: 'neckerchief', c: '#e83a3a' }], t: t });
        pen.part(frame(spec.p, spec.yaw, 0.82), 'box', [0, 0.55, -0.1], [2.2, 1.1, 1.6], '#3a6ac8');
      }
    };
  });

  // ---------------------------------------------------------- the theatre
  /* La Belle Electra: a small white figure on the ends of whose wands two
     hundred yards of silk go round, and every lamp in the place on them. */
  moves('palais_silk', function (spec) {
    return {
      radius: 34,
      draw: function (pen, t) {
        var f = frame(spec.p, Math.sin(t * 0.23) * 0.7, 1), i, j;
        var sw = Math.sin(t * 1.7), up = 0.5 + 0.5 * Math.sin(t * 0.61);
        W.person(pen, f, { aimL: [1.6, 2.1 + sw * 0.7 + up, 0.7], aimR: [-1.6, 2.1 - sw * 0.7 + up, 0.7], lean: -0.08 + sw * 0.06, twist: sw * 0.25, nod: -0.2, t: t });
        pen.part(f, 'cone', [0, 1.4, 0], [4.4, 3.0, 4.4], '#fff6f0');
        for (var s = -1; s <= 1; s += 2) {
          for (i = 0; i < 11; i++) {
            var a = i / 10 * 2.7 - 0.55 + Math.sin(t * 1.7 + s * 1.2) * 0.45;
            for (j = 1; j < 5; j++) {
              var r = 1.5 + j * 1.35 + Math.sin(t * 2.6 - j * 0.9 + i * 0.7) * 0.5, dep = Math.sin(t * 2.1 - j * 0.7 + i * 0.55 + s) * (0.5 + j * 0.5);
              var c = hue(t * 0.09 + i * 0.035 + j * 0.07 + (s > 0 ? 0.33 : 0), 0.85, 0.66);
              var p = point(f, [s * Math.sin(a + 0.4) * r, 3.7 + up - Math.cos(a + 0.4) * r * 0.82, dep]);
              pen.r.pushRaw('box', p[0], p[1], p[2], dep * 0.25, Math.sin(t * 0.23) * 0.7 + s * dep * 0.3, s * (a - 1.1), 1.75, 1.3, 0.12, c, 0.82 - j * 0.06, 0, 2, 0, null);
            }
          }
        }
        for (i = 0; i < 4; i++) {                    // the coloured lamps under the glass of the stage
          var cc = hue(t * 0.09 + i * 0.25, 0.8, 0.7), b = point(frame(spec.p, 0, 1), [(i - 1.5) * 4.6, 0.12, 2.6]);
          pen.r.pushRaw('cyl', b[0], b[1], b[2], 0, 0, 0, 1.5, 0.16, 1.5, cc, 1, 0, 2, 0, null);
          pen.rod(b, point(f, [(i - 1.5) * 0.9, 5, 0]), 1.6, '#ffffff', { m: 'neon', a: 0.05 });
        }
      }
    };
  });

  moves('palais_beam', function (spec, ctx) {
    var whirr = chime(ctx, spec.p, 7, 18, 'wd_palais_reel', 0.3);
    return {
      radius: 50,
      draw: function (pen, t) {
        whirr(t);
        var a = spec.p, q = spec.q, i, n = 16, fl = 0.8 + 0.2 * Math.sin(t * 37) * Math.sin(t * 23);
        for (i = 0; i < n; i++) {
          var u = (i + 0.5) / n, p = [lerp(a[0], q[0], u), lerp(a[1], q[1], u), lerp(a[2], q[2], u)];
          pen.r.pushRaw('box', p[0], p[1], p[2], 0.13, 0, 0, 0.5 + spec.w * u * 0.96, 0.4 + spec.h * u * 0.96, Math.abs(q[2] - a[2]) / n, [1, 0.96, 0.82], 0.022 * fl, 0, 2, 0, null);
        }
        if (pen.near) for (i = 0; i < 26; i++) {    // dust
          u = turn(t, 14 + hash(i) * 9, hash(i * 3)); var w = u * 0.44;
          bulb(pen, [lerp(a[0], q[0], u) + (hash(i) - 0.5) * spec.w * w * 2 + Math.sin(t + i) * 0.3, lerp(a[1], q[1], u) + (hash(i + 5) - 0.5) * spec.h * w * 2, lerp(a[2], q[2], u)], 0.1, [1, 0.97, 0.85], 0.9);
        }
        var R = frame([a[0], a[1] + 1.9, a[2] + 2.0], 0, 1);
        [-1, 1].forEach(function (s) {
          var rf = child(R, [0, s > 0 ? 1.0 : -0.2, s * 1.1], t * 3, 0, 0);
          pen.part(rf, 'cyl', [1.15, 0, 0], [2.0, 0.2, 2.0], '#8a8e96', { rz: Math.PI / 2, m: 'metal' });
          for (var k = 0; k < 3; k++) pen.part(child(rf, [1.27, 0, 0], k * TAU / 3, 0, 0), 'box', [0, 0.55, 0], [0.06, 0.5, 0.5], '#2a2a30');
        });
      }
    };
  });

  /* The house: they are watching themselves, and now and then they clap. */
  moves('palais_house', function (spec) {
    var hats = ['tophat', W.HATS.cloche, 'bowler', W.HATS.fedora, null, W.HATS.catrina, 'boater'], cols = ['#1a1a22', '#6a2a4a', '#3a2a1a', '#2a4a6a', '#1a1a22', '#4a1a5a', '#e8d8a8'];
    return {
      radius: 30,
      draw: function (pen, t) {
        spec.seats.forEach(function (p, i) {
          if (hash(i * 3.1) > 0.52) return;
          var k = i % 7, o = W.mix(turn(t, 19) < 0.2 ? W.pose('clap', t, i) : W.pose('idle', t, i), { sit: 'chair', seat: 0, nod: -0.16, hatColour: cols[k], t: t, seed: i });
          if (hats[k]) o.hat = hats[k];
          W.person(pen, frame(p, Math.PI, 0.94), o);
        });
      }
    };
  });

  // ------------------------------------------------------ the winter garden
  /* The silver swan: a clockwork the size of a boat, on a river of twisting
     glass.  It looks about, preens, sees a fish, and has it. */
  moves('palais_swan', function (spec, ctx) {
    var ting = chime(ctx, spec.p, 30, 30, 'wd_palais_swan', 0.5);
    var SILVER = '#d4dae4', DARK = '#9aa4b4';
    return {
      blocks: true,
      radius: 24,
      draw: function (pen, t) {
        ting(t);
        var f = frame(spec.p, spec.yaw + Math.sin(t * 0.17) * 0.3, 1), u = turn(t, 30) * 30, i;
        for (i = 0; i < 9; i++) {                     // the river: rods of glass, turning
          var g = child(frame(spec.p, 0, 1), [-3.4 + i * 0.85, -0.1, 0], 0, 0, t * (i % 2 ? 1.1 : -1.1) + i);
          pen.part(g, 'box', [0, 0, 0], [0.5, 0.5, 11.6], i % 2 ? '#8ae0ff' : '#c8f4ff', { m: 'glass', a: 0.5 });
        }
        for (i = 0; i < 3; i++) {                     // little silver fish between them
          var fz = Math.sin(t * 0.5 + i * 2.1) * 4.6, fx = (i - 1) * 2.4, fd = Math.cos(t * 0.5 + i * 2.1) > 0 ? 0 : Math.PI;
          var ff = frame([spec.p[0] + fx, spec.p[1] + 0.3, spec.p[2] + fz], fd, 1);
          pen.part(ff, 'box', [0, 0, 0], [0.16, 0.3, 0.8], '#e8f0f8', { m: 'metal' }); pen.part(child(ff, [0, 0, -0.45], 0, Math.sin(t * 9 + i) * 0.5, 0), 'box', [0, 0, -0.16], [0.08, 0.4, 0.34], DARK, { m: 'metal' });
        }
        pen.part(f, 'box', [0, 1.3, 0], [2.6, 1.9, 4.2], SILVER, { m: 'metal' }); pen.part(f, 'box', [0, 1.2, 2.3], [2.0, 1.5, 1.0], SILVER, { m: 'metal' });
        pen.part(child(f, [0, 1.9, -2.1], 0.7, 0, 0), 'box', [0, 0, -0.6], [1.5, 0.4, 1.7], DARK, { m: 'metal' });
        [-1, 1].forEach(function (s) {
          var lift = 0.1 + Math.max(0, Math.sin(t * 0.7)) * 0.16;
          for (var k = 0; k < 3; k++) pen.part(child(f, [s * 1.35, 2.0 - k * 0.42, -0.2], 0.1, s * 0.12, -s * lift), 'box', [s * 0.1, 0, -0.4 - k * 0.35], [0.28, 0.6, 3.4 - k * 0.5], k % 2 ? DARK : SILVER, { m: 'metal' });
        });
        // the neck: six joints that bend to look, to preen, to fish
        var preen = smooth((u - 6) / 2) * (1 - smooth((u - 11) / 2)), dip = smooth((u - 17) / 1.6) * (1 - smooth((u - 20) / 1.4)), look = Math.sin(t * 0.8) * (1 - preen) * (1 - dip);
        var n = child(f, [0, 1.7, 2.5], 0.62 + dip * 0.5, 0, 0), S = [-0.42, -0.5, -0.36, 0.02, 0.42, 0.62];
        for (i = 0; i < 7; i++) {
          pen.part(n, 'box', [0, 0.42, 0], [0.86 - i * 0.05, 0.96, 0.86 - i * 0.05], i % 2 ? DARK : SILVER, { m: 'metal' });
          if (i < 6) n = child(n, [0, 0.82, 0], S[i] + dip * (i < 3 ? 0.42 : 0.12) - preen * 0.1, look * 0.12 + preen * 0.5, 0);
        }
        n = child(n, [0, 0.8, 0.1], 0.35 + dip * 0.5, 0, 0);
        pen.part(n, 'box', [0, 0.2, 0.3], [0.8, 0.8, 1.2], SILVER, { m: 'metal' }); pen.part(n, 'box', [0, 0.08, 1.15], [0.4, 0.26, 0.8], '#e8963a', { m: 'metal' });
        pen.part(n, 'box', [0, 0.3, 0.88], [0.6, 0.3, 0.12], '#1a1a22');
        if (u > 19 && u < 23) pen.part(n, 'box', [0, 0.02, 1.5], [0.9, 0.26, 0.22], '#e8f0f8', { m: 'metal', rz: Math.sin(t * 20) * 0.2 });
      }
    };
  });

  moves('palais_parrots', function (spec) {
    return {
      blocks: true,
      radius: 34,
      draw: function (pen, t) {
        for (var i = 0; i < spec.n; i++) {
          var a = t * (0.34 + i * 0.04) + i * TAU / spec.n, r = spec.r * (0.6 + 0.4 * Math.sin(t * 0.2 + i * 2));
          parrot(pen, [spec.p[0] + Math.sin(a) * r, spec.p[1] + Math.sin(t * 0.7 + i * 1.7) * 3, spec.p[2] + Math.cos(a) * r], a + Math.PI / 2, t, i);
        }
      }
    };
  });

  /* The peacock on the terrace: a walk, a stop, and then the tail. */
  moves('palais_peacock', function (spec, ctx) {
    var path = spec.path, long = W.pathLength(path), cry = chime(ctx, spec.p, 34, 40, 'wd_palais_peacock', 0.4, 9);
    return {
      blocks: true,
      radius: 30,
      draw: function (pen, t) {
        cry(t);
        var u = turn(t, 34) * 34, walk = u < 20 ? u / 20 : 1, open = smooth((u - 21) / 1.8) * (1 - smooth((u - 31) / 1.6));
        var there = Math.floor(t / 34) % 2, q = W.along(path, there ? 1 - walk : walk), going = u < 20 ? 1 : 0, yaw = q[3] + (there ? Math.PI : 0);
        var step = t * 7 * going, f = frame([q[0], q[1], q[2]], yaw + open * Math.sin(t * 1.1) * 0.5, 1), k, i, bob = going * Math.abs(Math.sin(step)) * 0.1;
        [-1, 1].forEach(function (s) {
          var l = child(f, [s * 0.35, 1.5, 0], Math.sin(step + (s > 0 ? Math.PI : 0)) * 0.55 * going, 0, 0);
          pen.part(l, 'box', [0, -0.75, 0], [0.16, 1.5, 0.16], '#8a7a5a'); pen.part(l, 'box', [0, -1.44, 0.2], [0.4, 0.1, 0.6], '#8a7a5a');
        });
        var b = child(f, [0, 2.0 + bob, 0], 0, 0, 0);
        pen.part(b, 'box', [0, 0, 0], [1.2, 1.2, 2.2], '#1f4ad0'); pen.part(b, 'box', [0, 0.1, 1.0], [0.9, 1.1, 0.7], '#2a6af0');
        pen.part(b, 'box', [0, 1.1, 1.3], [0.5, 1.9, 0.5], '#2a6af0'); pen.part(b, 'box', [0, 2.2, 1.4 + (going ? Math.sin(step * 2) * 0.1 : 0)], [0.62, 0.6, 0.8], '#2a6af0');
        pen.part(b, 'box', [0, 2.12, 1.95], [0.24, 0.2, 0.4], '#d8c8a0');
        for (i = -1; i <= 1; i++) { pen.part(b, 'box', [i * 0.16, 2.75, 1.3], [0.06, 0.6, 0.06], '#1f8a8a', { rz: -i * 0.3 }); neon(pen, b, [i * 0.3, 3.08, 1.3], [0.16, 0.16, 0.16], '#2ad0c0'); }
        for (i = 0; i < 13; i++) {                    // the train: folded behind, or a fan taller than you
          k = (i - 6) / 6;
          var tf = child(b, [0, 0.3, -1.0], lerp(-1.75, -0.12, open), 0, 0), ff = child(tf, [0, 0, -Math.abs(k) * 0.12], 0, 0, -k * lerp(0.1, 1.45, open));
          pen.part(ff, 'box', [0, 2.7, 0], [lerp(0.4, 1.15, open), 5.2, 0.1], i % 2 ? '#2f8a3a' : '#3aa04a', { dec: 'pal_tail' });
        }
      }
    };
  });

  // -------------------------------------------------------- the Machine Hall
  moves('palais_dynamo', function (spec, ctx) {
    var hum = spec.side < 0 ? chime(ctx, spec.p, 3.4, 40, 'wd_palais_hum', 0.35) : null;
    return {
      radius: 26,
      draw: function (pen, t) {
        if (hum) hum(t);
        var ph = phantoms(ctx), w = t * (ph ? 9 : 4.2) * spec.side, f = frame(spec.p, 0, 1), i, a;
        pen.part(f, 'cyl', [0, 0, 0.2], [0.9, 17.4, 0.9], '#c8ccd4', { rx: Math.PI / 2, m: 'metal' });
        var A = child(f, [0, 0, -3.4], 0, 0, w);           // the armature, wound with copper
        pen.part(A, 'cyl', [0, 0, 0], [6.2, 3.0, 6.2], '#6a3a2a', { rx: Math.PI / 2 });
        for (i = 0; i < 10; i++) { a = i * TAU / 10; pen.part(child(A, [0, 0, 0], 0, 0, a), 'box', [0, 3.05, 0], [0.9, 0.34, 3.2], i % 2 ? '#e88a4a' : '#c8683a', { m: 'metal' }); }
        var B = child(f, [0, 0, 4.2], 0, 0, w);            // the great wheel
        for (i = 0; i < 18; i++) { a = i * TAU / 18; pen.part(child(B, [0, 0, 0], 0, 0, a), 'box', [0, 5.6, 0], [2.1, 0.8, 1.2], i % 3 ? '#2f7a4a' : GOLD, i % 3 ? null : { m: 'metal' }); }
        for (i = 0; i < 6; i++) pen.part(child(B, [0, 0, 0], 0, 0, i * TAU / 6), 'box', [0, 2.7, 0], [0.6, 5.2, 0.6], '#2f7a4a');
        pen.part(B, 'cyl', [0, 0, 0], [1.9, 1.5, 1.9], GOLD, { rx: Math.PI / 2, m: 'metal' });
        // the brushes spit, the field glows
        var g = 0.10 + 0.05 * Math.sin(t * 11);
        neon(pen, f, [0, 0, -3.4], [10.4, 10.4, 4.6], ph ? '#ffffff' : '#a87aff', g, 'sph');
        for (i = 0; i < 5; i++) {
          var k = Math.floor(t * 14) + i * 31 + spec.seed * 7, s = hash(k);
          if (s < 0.5) continue;
          a = hash(k + 1) * TAU;
          var p0 = point(f, [Math.sin(a) * 3.2, Math.cos(a) * 3.2, -1.8]), p1 = point(f, [Math.sin(a + 0.3) * 4.6, Math.cos(a + 0.3) * 4.6, -1.4 + hash(k + 2)]);
          pen.rod(p0, p1, 0.13, i % 2 ? '#e8d8ff' : '#8ab8ff', { m: 'neon' }, 'box');
        }
      }
    };
  });

  moves('palais_engine', function (spec, ctx) {
    var chuff = chime(ctx, spec.p, 1.5, 26, 'wd_palais_chuff', 0.22);
    return {
      radius: 30,
      draw: function (pen, t) {
        chuff(t);
        var f = frame(spec.p, 0, 1), w = t * 4.2, i;
        var c = child(f, [1.9, 3.8, -5.0], w, 0, 0);          // the crank, the rod, the crosshead
        pen.part(c, 'cyl', [0, 0, 0], [6.6, 0.6, 6.6], '#2f7a4a', { rz: Math.PI / 2 });
        pen.part(c, 'cyl', [0, 0, 0], [6.0, 0.7, 6.0], '#1f4a3c', { rz: Math.PI / 2 });
        for (i = 0; i < 4; i++) pen.part(child(c, [0, 0, 0], i * TAU / 4, 0, 0), 'box', [0, 1.5, 0], [0.8, 2.8, 0.5], GOLD, { m: 'metal' });
        var pin = point(c, [-0.7, 0, 1.7]), zc = Math.cos(w) * 1.7, yc = -Math.sin(w) * 1.7, cross = point(f, [1.2, 3.8, -5.0 + zc + Math.sqrt(Math.max(0, 25 - yc * yc))]);
        pen.rod(pin, cross, 0.6, '#c8ccd4', { m: 'metal' }, 'box');
        pen.rod(cross, point(f, [1.2, 3.8, 3.2]), 0.4, '#e8ecf4', { m: 'metal' });
        pen.part(frame(cross, 0, 1), 'box', [0, 0, 0], [1.0, 1.4, 1.0], BRASS, { m: 'metal' });
        // the governor: two brass balls flung out by going round
        var g = child(f, [0, 7.6, 6.0], 0, t * 5, 0);
        pen.part(g, 'cyl', [0, 0.9, 0], [0.24, 2.8, 0.24], BRASS, { m: 'metal' });
        [-1, 1].forEach(function (s) { pen.rod(point(g, [0, 2.2, 0]), point(g, [s * 1.4, 0.9, 0]), 0.14, BRASS, { m: 'metal' }); pen.part(g, 'sph', [s * 1.4, 0.9, 0], [0.8, 0.8, 0.8], GOLD, { m: 'metal' }); });
        W.puff(pen, point(f, [0, 6.2, 9.4]), t, { n: 4, rise: 3, spread: 0.6, size: 0.8, a: 0.4, rate: 0.9 });
        var fire = 0.6 + 0.4 * Math.sin(t * 9) * Math.sin(t * 5.3);
        neon(pen, f, [2.2, 2.2, 15.6], [0.3, 1.8, 1.8], '#ffb84a', 0.5 + 0.4 * fire);
      }
    };
  });

  moves('palais_gauges', function (spec, ctx) {
    return {
      radius: 20,
      draw: function (pen, t) {
        if (!pen.near) return;
        var ph = phantoms(ctx);
        for (var i = 0; i < spec.n; i++) {
          var a = Math.sin(t * (1.2 + hash(i)) + i) * 0.5 + (ph ? Math.sin(t * 31 + i) * 0.8 : 0) - 0.4;
          var f = child(frame([spec.p[0] + (i - (spec.n - 1) / 2) * spec.step, spec.p[1] - 0.1, spec.p[2]], 0, 1), [0, 0, 0], 0, 0, a);
          pen.part(f, 'box', [0, 0.26, 0], [0.08, 0.6, 0.06], '#c8202a');
        }
      }
    };
  });

  // ----------------------------------------------------- the grotto, the water
  function robed(pen, f, c, skin) {                     // a figure cut in stone: no face, no hands to speak of
    pen.part(f, 'box', [0, 1.0, 0], [2.4, 2.0, 1.9], c); pen.part(f, 'box', [0, 2.7, 0], [1.8, 1.6, 1.4], c);
    pen.part(f, 'box', [0, 4.2, 0], [1.9, 1.6, 1.1], c); pen.part(f, 'box', [0, 5.6, 0], [1.0, 1.0, 1.0], skin);
  }
  moves('palais_fairy', function (spec, ctx) {
    var zap = chime(ctx, spec.p, 2.6, 34, 'wd_palais_zap', 0.3);
    return {
      radius: 30,
      draw: function (pen, t) {
        zap(t);
        var f = frame(spec.p, spec.yaw, 0.9), i, col = hue(t * 0.05, 0.7, 0.72);
        robed(pen, f, '#f0f4ff', '#ffe8d8');
        pen.part(child(f, [1.1, 4.8, 0], 0, 0, -2.5), 'box', [0, -1.1, 0], [0.5, 2.4, 0.5], '#ffe8d8');
        pen.part(child(f, [-1.1, 4.8, 0], 0, 0, 0.7), 'box', [0, -1.0, 0], [0.5, 2.2, 0.5], '#ffe8d8');
        [-1, 1].forEach(function (s) {                    // wings of glass
          var k = s * (0.5 + Math.sin(t * 1.6) * 0.14);
          pen.part(child(f, [s * 0.5, 4.4, -0.6], 0, k, 0), 'leaf', [s * 1.7, 1.0, 0], [2.4, 4.6, 0.2], '#c8f4ff', { m: 'glass', a: 0.6, rz: -s * 0.8 });
          pen.part(child(f, [s * 0.5, 3.6, -0.6], 0, k, 0), 'leaf', [s * 1.4, -0.7, 0], [1.8, 3.4, 0.2], '#e8d8ff', { m: 'glass', a: 0.6, rz: -s * 2.1 });
        });
        var star = point(f, [2.5, 7.1, 0]), sf = frame(star, t * 0.8, 1), b = 1 + 0.25 * Math.sin(t * 7);
        pen.rod(point(f, [2.4, 6.4, 0]), star, 0.14, GOLD, { m: 'metal' });
        pen.r.pushRaw('star', star[0], star[1], star[2], 0, t * 0.8, 0, 1.5 * b, 1.5 * b, 0.4, [1, 0.97, 0.75], 1, 0, 2, 0, null);
        neon(pen, sf, [0, 0, 0], [3.4 * b, 3.4 * b, 3.4 * b], '#fff0a8', 0.16, 'sph');
        for (i = 0; i < 12; i++) { var a = i * TAU / 12 + t * 0.7; bulb(pen, point(f, [Math.sin(a) * 1.5, 6.7 + Math.cos(a) * 1.5, -0.5]), 0.26, i % 2 ? [1, 0.95, 0.7] : col, 0.6 + 0.6 * Math.max(0, Math.sin(t * 6 - i))); }
        // every so often a bolt goes from the star to the roof, crooked
        var u = turn(t, 2.6) * 2.6;
        if (u < 0.36) {
          var n = Math.floor(t * 22), p = star, to = [star[0] + (hash(Math.floor(t / 2.6)) - 0.5) * 20, 8.6, star[2] + (hash(Math.floor(t / 2.6) + 3) - 0.5) * 16];
          for (i = 1; i <= 6; i++) {
            var q = i === 6 ? to : [lerp(star[0], to[0], i / 6) + (hash(n + i) - 0.5) * 1.8, lerp(star[1], to[1], i / 6) + (hash(n + i * 3) - 0.5) * 0.8, lerp(star[2], to[2], i / 6) + (hash(n + i * 5) - 0.5) * 1.8];
            pen.rod(p, q, 0.16, '#e0f0ff', { m: 'neon' }, 'box');
            p = q;
          }
        }
      }
    };
  });

  /* The green fairy, over a glass somebody left. */
  moves('palais_verte', function (spec) {
    return {
      radius: 14,
      draw: function (pen, t) {
        var f = frame([spec.p[0] + Math.sin(t * 1.3) * 1.4, spec.p[1] + Math.sin(t * 2.3) * 0.7, spec.p[2] + Math.cos(t * 0.9) * 1.2], t * 0.8, 0.5), k = Math.sin(t * 30) * 0.6;
        neon(pen, f, [0, 0, 0], [3.2, 3.2, 3.2], '#8aff5a', 0.18, 'sph');
        pen.part(f, 'box', [0, 0, 0], [0.4, 1.1, 0.3], '#c8ff9a', { m: 'neon' }); pen.part(f, 'box', [0, 0.8, 0], [0.4, 0.4, 0.4], '#f8ffe0', { m: 'neon' });
        [-1, 1].forEach(function (s) { pen.part(child(f, [s * 0.2, 0.3, -0.1], 0, s * k, s * -0.5), 'leaf', [s * 0.7, 0.3, 0], [0.9, 1.6, 0.1], '#d8ffb8', { m: 'glass', a: 0.6 }); });
        for (var i = 0; i < 5; i++) { var u = turn(t, 1.6, i / 5); bulb(pen, [f.p[0] + Math.sin(i * 9) * 0.4, f.p[1] - u * 1.6, f.p[2] + Math.cos(i * 7) * 0.4], 0.12 * (1 - u) + 0.03, [0.6, 1, 0.4], 1); }
      }
    };
  });

  /* Falling water in coloured light: a sheet of it over the grotto's mouth
     (``sheet``), or what runs off a step. */
  moves('palais_falls', function (spec, ctx) {
    var n = spec.sheet ? 22 : Math.max(5, Math.round(spec.w / 2.2)), roar = spec.sheet ? chime(ctx, [spec.p[0], 4, spec.p[2]], 2.2, 46, 'wd_palais_water', 0.22) : null, seed = spec.seed || 0;
    return {
      radius: spec.w / 2 + 14,
      draw: function (pen, t) {
        if (roar) roar(t);
        var w = spec.w / n, H = spec.h, x0 = spec.p[0] - spec.w / 2, y = spec.p[1], z = spec.p[2], base = t * 0.05 + seed * 0.13;
        for (var i = 0; i < n; i++) {
          var c = hue(base + i / n * 0.35, 0.75, 0.74), x = x0 + (i + 0.5) * w, g = Math.sin(t * 1.4 + i * 1.7) * 0.12;
          pen.r.pushRaw('box', x, y - H / 2, z + g * 0.3, 0, 0, 0, w * 0.98, H, 0.14, c, spec.sheet ? 0.34 : 0.4, 0, 2, 0, null);
          for (var k = 0; k < (spec.sheet ? 3 : 1); k++) {      // the bright runs in it, coming down
            var u = turn(t, 0.9 + hash(i * 7 + k) * 0.5, hash(i * 3 + k * 11)), l = H * 0.24;
            pen.r.pushRaw('box', x + (hash(i + k * 5) - 0.5) * w * 0.6, y - l / 2 - u * (H - l), z + 0.12, 0, 0, 0, w * 0.22, l, 0.1, [0.92, 0.98, 1], 0.55 * (1 - u * 0.4), 0, 2, 0, null);
          }
          if (pen.near) {
            u = turn(t, 0.6, hash(i * 13));
            pen.r.pushRaw('sph', x, y - H + 0.2 + u * 0.5, z + 0.3 + u * 0.7, 0, 0, 0, 0.5 + u, 0.4 + u * 0.4, 0.5 + u, [0.95, 0.99, 1], 0.34 * (1 - u), 0, 2, 0, null);
          }
        }
      }
    };
  });

  moves('palais_jets', function (spec) {
    var n = spec.n, R = spec.ring || 0;
    function jet(pen, x, y, z, h, out, a, t, c) {
      for (var i = 0; i < 9; i++) {
        var u = turn(t, 1.25, i / 9), d = out * u, yy = y + 4 * h * u * (1 - u);
        pen.r.pushRaw('box', x + Math.sin(a) * d, yy, z + Math.cos(a) * d, u * 5, a, 0, 0.42 - u * 0.12, 0.7, 0.42 - u * 0.12, c, 0.8, 0, 2, 0, null);
      }
    }
    return {
      radius: 26,
      draw: function (pen, t) {
        for (var i = 0; i < n; i++) {
          var h = spec.h * (0.62 + 0.38 * Math.sin(t * 0.8 + i * 1.3 + (spec.seed || 0)));
          jet(pen, spec.p[0] + (i - (n - 1) / 2) * (spec.step || 0), spec.p[1], spec.p[2], h, 0.9, t + i, t + i * 0.3, hue(t * 0.06 + i * 0.18, 0.7, 0.76));
        }
        if (R) for (i = 0; i < 10; i++) {
          var a = i * TAU / 10;
          jet(pen, spec.p[0] + Math.sin(a) * R, spec.p[1] - 3, spec.p[2] + Math.cos(a) * R, 3.4 + Math.sin(t * 1.1 + i * 0.63) * 1.4, -R * 0.62, a, t + i * 0.1, hue(t * 0.06 + i * 0.1, 0.7, 0.76));
        }
      }
    };
  });
  // --------------------------------------------- more of what goes by itself
  /* The foyer's peacock: gilt and enamel, clockwork, on a stand that turns.
     Every so often it remembers what it is and puts up its tail: fifteen
     feathers of electric lamps, lighting from the root out. */
  moves('palais_paon', function (spec, ctx) {
    var whirr = chime(ctx, spec.p, 24, 30, 'wd_palais_paon', 0.5, 0.6), BLUE = '#1f5ad8', GREEN = '#1f8a5a';
    return {
      blocks: true,
      radius: 26,
      draw: function (pen, t) {
        whirr(t);
        var u = turn(t, 24) * 24, open = smooth((u - 1) / 2.4) * (1 - smooth((u - 17) / 2.6)), i, k, j, ph = phantoms(ctx);
        var f = frame(spec.p, t * 0.17, 1), tick = Math.round(Math.sin(t * 0.9) * 5) / 5, peck = Math.max(0, Math.sin(t * 0.6)) * (1 - open);
        pen.part(f, 'box', [0, 0.16, 0], [2.6, 0.32, 2.6], GOLD, { m: 'metal' });
        [-1, 1].forEach(function (s) { pen.part(f, 'box', [s * 0.42, 1.05, 0.1], [0.2, 1.6, 0.2], GOLD_DARK, { m: 'metal' }); pen.part(f, 'box', [s * 0.42, 0.38, 0.34], [0.5, 0.12, 0.8], GOLD_DARK, { m: 'metal' }); });
        var b = child(f, [0, 2.4, 0], -0.12 - open * 0.1, 0, 0);
        pen.part(b, 'box', [0, 0, 0], [1.5, 1.4, 2.6], BLUE); pen.part(b, 'box', [0, 0.05, 1.1], [1.2, 1.3, 0.9], '#2a72ff'); pen.part(b, 'box', [0, 0.02, 0], [1.56, 0.18, 2.66], GOLD, { m: 'metal' });
        pen.part(child(b, [0.8, 0.1, -0.1], 0, 0, 0.1), 'box', [0, 0, -0.2], [0.16, 0.9, 1.9], GREEN); pen.part(child(b, [-0.8, 0.1, -0.1], 0, 0, -0.1), 'box', [0, 0, -0.2], [0.16, 0.9, 1.9], GREEN);
        var n = child(b, [0, 0.5, 1.3], -0.15 + peck * 0.7, tick * 0.25, 0);
        for (i = 0; i < 4; i++) { pen.part(n, 'box', [0, 0.36, 0], [0.66 - i * 0.05, 0.7, 0.66 - i * 0.05], i % 2 ? '#2a72ff' : BLUE); if (i < 3) n = child(n, [0, 0.66, 0], 0.06 + peck * 0.12, tick * 0.12, 0); }
        n = child(n, [0, 0.78, 0.1], 0.1 + peck * 0.5, tick * 0.35, 0);
        pen.part(n, 'box', [0, 0.2, 0.1], [0.72, 0.66, 0.9], BLUE); pen.part(n, 'box', [0, 0.1, 0.72], [0.28, 0.24, 0.5], GOLD, { m: 'metal' });
        pen.part(n, 'box', [0, 0.24, 0.2], [0.78, 0.2, 0.3], '#f4f8ff');
        for (i = -2; i <= 2; i++) { var cr = child(n, [i * 0.12, 0.5, -0.05], 0, 0, -i * 0.26); pen.part(cr, 'box', [0, 0.36, 0], [0.06, 0.7, 0.06], GOLD, { m: 'metal' }); neon(pen, cr, [0, 0.78, 0], [0.2, 0.24, 0.2], '#4affe0'); }
        // ---- the train
        var w = lerp(0.42, 1.18, open);
        for (i = 0; i < 15; i++) {
          k = (i - 7) / 7;
          var tf = child(b, [0, 0.35, -1.15], lerp(-1.66, 0.04, open), 0, 0), ff = child(tf, [0, 0, -Math.abs(k) * 0.16 - (i % 2) * 0.1], 0, 0, -k * lerp(0.07, 1.5, open));
          pen.part(ff, 'box', [0, 2.9, 0], [w, 5.2, 0.09], i % 2 ? '#1f8a5a' : '#2aa46a', { dec: 'pal_tail' });
          pen.part(ff, 'box', [0, 2.7, 0.07], [0.12, 5.2, 0.08], GOLD, { m: 'metal' });
          var run = ph ? 1 : Math.max(0, Math.min(1, (u - 2.4) * 2.4 - 0.5)) * (u < 17.4 ? 1 : Math.max(0, 1 - (u - 17.4) * 1.5));
          for (j = 0; j < 5; j++) {
            var lit = ph ? 1.2 : (run > j / 5 ? 0.55 + 0.6 * Math.max(0, Math.sin(t * 5 - j * 0.9 + Math.abs(k) * 4)) : 0.16);
            bulb(pen, point(ff, [0, 1.3 + j * 0.86, 0.16]), 0.3, j % 2 ? [1, 0.93, 0.62] : [0.5, 1, 0.8], lit);
          }
          var eye = ph ? 1.2 : 0.35 + 0.75 * run * (0.7 + 0.3 * Math.sin(t * 3 + i)), e = point(ff, [0, 5.55, 0.1]);
          var ce = open > 0.5 ? hue(0.45 + 0.08 * Math.sin(t * 0.7 + i * 0.4), 0.85, 0.6) : [0.16, 0.8, 0.74];
          pen.r.pushRaw('box', e[0], e[1], e[2], 0, f.yaw || 0, 0, 0.66, 0.66, 0.66, [ce[0] * eye, ce[1] * eye, ce[2] * eye], 1, 0, 2, 0, null);
          pen.part(ff, 'box', [0, 5.5, 0], [w * 1.06, 1.3, 0.16], GOLD, { m: 'metal' });
        }
      }
    };
  });

  /* Gas: flambeaux in their bowls. */
  moves('palais_torch', function (spec) {
    return {
      radius: 90,
      draw: function (pen, t) {
        for (var i = 0; i < spec.pts.length; i++) {
          var p = spec.pts[i], a = Math.sin(t * 7 + i * 2) * 0.12 + Math.sin(t * 17 + i) * 0.05, h = 1 + 0.16 * Math.sin(t * 11 + i * 3) * Math.sin(t * 5.1);
          pen.r.pushRaw('flame', p[0], p[1] + 1.35 * h, p[2], 0, t * 0.7 + i, a, 1.9, 3.3 * h, 1.0, [1, 0.45, 0.12], 0.9, 0, 2, 0, null);
          pen.r.pushRaw('flame', p[0], p[1] + 1.05 * h, p[2], 0, -t * 0.9 + i, -a, 1.3, 2.4 * h, 0.9, [1, 0.76, 0.25], 0.95, 0, 2, 0, null);
          pen.r.pushRaw('flame', p[0], p[1] + 0.7 * h, p[2], 0, t * 1.3 + i, a, 0.7, 1.4 * h, 0.6, [1, 0.97, 0.8], 1, 0, 2, 0, null);
          if (pen.near) for (var k = 0; k < 5; k++) { var u = turn(t, 1.9, k / 5 + i * 0.3); bulb(pen, [p[0] + Math.sin(k * 5 + t) * (0.3 + u), p[1] + 1.6 + u * 5, p[2] + Math.cos(k * 3 + t) * (0.3 + u)], 0.16 * (1 - u), [1, 0.7, 0.3], 1); }
        }
      }
    };
  });

  /* The Machine Hall's hoist, up and down its rail with a crate of lamps. */
  moves('palais_hoist', function (spec, ctx) {
    var clank = chime(ctx, spec.p, 9, 34, 'wd_palais_hoist', 0.3, 2);
    return {
      radius: 60,
      draw: function (pen, t) {
        clank(t);
        var a = spec.p, q = spec.q, u = 0.5 - 0.5 * Math.cos(t * 0.13), v = Math.sin(t * 0.13), p = [lerp(a[0], q[0], u), a[1], lerp(a[2], q[2], u)], sw = Math.sin(t * 1.9) * 0.05 + v * 0.05;
        var f = frame(p, 0, 1), load = child(f, [0, -0.5, 0], sw, 0, 0), L = spec.drop;
        pen.part(f, 'box', [0, 0, 0], [1.6, 0.9, 2.6], '#c8a02a', { m: 'metal' });
        for (var s = -1; s <= 1; s += 2) pen.part(child(f, [s * 0.9, 0.1, 0.8], t * 2, 0, 0), 'box', [0, 0, 0], [0.24, 0.8, 0.8], '#2a3a3a', { m: 'metal' });
        pen.part(load, 'box', [0, -L / 2, 0], [0.12, L, 0.12], '#c8ccd4', { m: 'metal' }); pen.part(load, 'box', [0, -L + 0.1, 0], [0.5, 0.9, 0.3], GOLD_DARK, { m: 'metal' });
        pen.part(load, 'box', [0, -L - 1.7, 0], [3.0, 2.0, 3.0], '#a8743a', { dec: 'planks' }); pen.part(load, 'box', [0, -L - 0.68, 0], [3.2, 0.2, 3.2], '#6a4424');
        for (s = 0; s < 5; s++) bulb(pen, point(load, [(s % 3 - 1) * 0.9, -L - 0.42, (s > 2 ? 0.7 : -0.6)]), 0.55, [1, 0.94, 0.7], 0.5 + 0.5 * Math.max(0, Math.sin(t * 2 + s * 1.9)));
        for (s = -1; s <= 1; s += 2) { pen.rod(point(load, [0, -L - 0.2, 0]), point(load, [s * 1.4, -L - 0.7, s * 1.4]), 0.08, '#c8ccd4', null, 'box'); pen.rod(point(load, [0, -L - 0.2, 0]), point(load, [-s * 1.4, -L - 0.7, s * 1.4]), 0.08, '#c8ccd4', null, 'box'); }
      }
    };
  });

  /* Butterflies, under the glass of the Winter Garden. */
  moves('palais_butterflies', function (spec) {
    var cols = [['#ff9a3a', '#5a2a14'], ['#3a8aff', '#1a2a5a'], ['#ffe05a', '#8a5a14'], ['#ff6ab0', '#6a1a4a'], ['#8affd0', '#1f5a4a']];
    return {
      blocks: true,
      radius: 30,
      draw: function (pen, t) {
        if (!pen.near) return;
        for (var i = 0; i < spec.n; i++) {
          var a = t * (0.25 + hash(i) * 0.3) + i * 2.1, r = 2 + hash(i * 3) * 2.6, h = spec.pts[i % spec.pts.length], c = cols[i % 5];
          var rest = turn(t, 17, hash(i * 7)) < 0.3, x = h[0] + (rest ? 0.4 : Math.sin(a) * r), y = h[1] + (rest ? 0.3 : 1.6 + Math.sin(t * 1.7 + i) * 0.9), z = h[2] + (rest ? 0 : Math.cos(a * 1.3) * r);
          var f = frame([x, y, z], a + Math.PI / 2, 0.8), k = rest ? 1.2 + Math.sin(t * 1.4 + i) * 0.24 : Math.sin(t * 15 + i) * 1.0;
          pen.part(f, 'box', [0, 0, 0], [0.1, 0.12, 0.62], c[1]);
          [-1, 1].forEach(function (s) {
            var w = child(f, [s * 0.05, 0.04, 0], 0, 0, s * k);
            pen.part(w, 'box', [s * 0.36, 0, 0.16], [0.66, 0.04, 0.5], c[0]); pen.part(w, 'box', [s * 0.28, 0, -0.24], [0.5, 0.04, 0.4], c[0]); pen.part(w, 'box', [s * 0.5, 0.01, 0.2], [0.22, 0.05, 0.24], c[1]);
          });
        }
      }
    };
  });

  /* Koi in the grotto's two lit pools. */
  moves('palais_koi', function (spec) {
    var cols = ['#ff7a2a', '#fff4e8', '#ffb83a', '#f24a3a'];
    return {
      blocks: true,
      radius: 20,
      draw: function (pen, t) {
        spec.pts.forEach(function (p, q) {
          for (var i = 0; i < 4; i++) {
            var a = t * (0.34 + i * 0.05) * (q ? -1 : 1) + i * 1.57, rx = 2.2 + (i % 2) * 1.2, rz = 2.8 + (i % 2) * 1.2, wag = Math.sin(t * 7 + i * 2) * 0.35;
            var yaw = Math.atan2(Math.cos(a) * rx * (q ? -1 : 1), -Math.sin(a) * rz * (q ? -1 : 1));
            var f = frame([p[0] + Math.sin(a) * rx, p[1], p[2] + Math.cos(a) * rz], yaw, 1);
            pen.part(f, 'box', [0, 0, 0.1], [0.5, 0.34, 1.3], cols[i]); pen.part(f, 'box', [0, 0.1, 0.34], [0.52, 0.2, 0.4], cols[(i + 1) % 4]);
            pen.part(child(f, [0, 0, -0.55], 0, wag, 0), 'box', [0, 0, -0.34], [0.12, 0.34, 0.7], cols[i]);
            pen.part(f, 'box', [0.34, 0, 0.2], [0.4, 0.06, 0.3], cols[(i + 1) % 4]); pen.part(f, 'box', [-0.34, 0, 0.2], [0.4, 0.06, 0.3], cols[(i + 1) % 4]);
          }
        });
      }
    };
  });

  /* The glass owl.  Its head is always turned to you. */
  moves('palais_owl', function (spec, ctx) {
    var yaw = null;
    return {
      blocks: true,
      radius: 34,
      draw: function (pen, t) {
        var e = pen.eye || spec.p, want = Math.atan2(e[0] - spec.p[0], e[2] - spec.p[2]);
        if (yaw === null) yaw = want;
        var d = Math.atan2(Math.sin(want - yaw), Math.cos(want - yaw)); yaw += clamp(d, -0.09, 0.09);
        var f = frame(spec.p, yaw, 1), blink = turn(t, 5.3) < 0.03 ? 0.1 : 1;
        pen.part(f, 'box', [0, 0.65, 0], [1.9, 1.3, 1.5], '#d8f8ff', { m: 'glass', a: 0.75 });
        [-1, 1].forEach(function (s) {
          pen.part(f, 'box', [s * 0.6, 1.5, 0], [0.4, 0.5, 0.4], '#d8f8ff', { m: 'glass', a: 0.75 });
          neon(pen, f, [s * 0.45, 0.72, 0.78], [0.56, 0.56 * blink, 0.1], '#ffd23a'); pen.part(f, 'box', [s * 0.45, 0.72, 0.84], [0.24, 0.3 * blink, 0.08], '#1a1a22');
        });
        pen.part(f, 'box', [0, 0.42, 0.86], [0.26, 0.34, 0.3], '#e8a83a');
      }
    };
  });

  /* Half a grapefruit, three storeys high, going round. */
  moves('palais_fruit', function (spec) {
    return {
      radius: 110,
      draw: function (pen, t) {
        var w = t * 0.16, P = spec.p, i, a;
        for (i = 0; i < 10; i++) {
          a = w + i * TAU / 10;
          pen.r.pushRaw('box', P[0], P[1] + Math.cos(a) * 3.75, P[2] + Math.sin(a) * 3.75, a, 0, 0, 0.3, 6.5, 0.5, [1, 0.94, 0.78], 1, 0, 0, 0, null);
          a += TAU / 20;
          for (var k = 0; k < 2; k++) pen.r.pushRaw('box', P[0] - 0.04, P[1] + Math.cos(a) * (3.4 + k * 1.9), P[2] + Math.sin(a) * (3.4 + k * 1.9), a, 0, 0, 0.3, 1.3, 0.7 + k * 0.5, k ? [1, 0.62, 0.52] : [1, 0.55, 0.46], 1, 0, 0, 0, null);
        }
        pen.r.pushRaw('box', P[0] + 0.06, P[1], P[2], w, 0, 0, 0.36, 1.5, 1.5, [1, 0.94, 0.78], 1, 0, 0, 0, null);
      }
    };
  });

  /* The dressing rooms' fans, and nobody holding them. */
  moves('palais_fans', function (spec) {
    var cols = ['#e84c72', '#fff2e6', '#804cd8', '#f2c04c', '#33a6a6'];
    return {
      radius: 24,
      draw: function (pen, t) {
        if (!pen.near) return;
        for (var i = 0; i < spec.pts.length; i++) {
          var k = 0.25 + 0.75 * smooth(0.5 + 0.9 * Math.sin(t * 0.9 + i * 1.2)), f = child(frame(spec.pts[i], spec.yaw, 1), [0, 0, 0], 0, 0, Math.sin(t * 5 + i) * 0.16 * k), n = 7;
          for (var j = 0; j < n; j++) {
            var g = child(f, [0, 0, j * 0.012], 0, 0, -(j - 3) * 0.34 * k);
            pen.part(g, 'box', [0, 1.15, 0], [0.5, 1.7, 0.03], cols[(i + (j % 2)) % 5]);
          }
          pen.part(f, 'box', [0, 0.1, 0.06], [0.24, 0.5, 0.1], GOLD, { m: 'metal' });
        }
      }
    };
  });


  // ========================================================= out of doors
  /* The night's weather: fireworks over the river, and then, every few
     minutes, a shower -- how hard, 0 to 1. */
  var DAY = 250;
  function shower(t) { var u = turn(t, DAY) * DAY; return smooth((u - 150) / 8) * (1 - smooth((u - 196) / 10)); }

  /* The Fairy on the roof: the star over her head, the fan of light behind
     her that runs out and back in waves, two long beams across the clouds. */
  moves('palais_crest', function (spec, ctx) {
    var P = spec.p;
    return {
      radius: 120,
      draw: function (pen, t) {
        var i, j, ph = phantoms(ctx), b = 1 + 0.2 * Math.sin(t * 5);
        pen.r.pushRaw('star', P[0], P[1] + 1.6, P[2], 0, t * 0.7, 0, 3.4 * b, 3.4 * b, 0.8, [1, 0.97, 0.72], 1, 0, 2, 0, null);
        neon(pen, frame([P[0], P[1] + 1.6, P[2]], 0, 1), [0, 0, 0], [7 * b, 7 * b, 7 * b], '#fff0a8', 0.16, 'sph');
        for (i = 0; i < 19; i++) {
          var a = (i - 9) * 0.165;
          for (j = 0; j < 7; j++) {
            var r = 5.4 + j * 1.75, k = ph ? 1 : Math.max(0.16, Math.sin(t * 2.2 - j * 0.7 + Math.abs(i - 9) * 0.16));
            var c = ph ? [1, 1, 1] : hue(0.11 + 0.10 * Math.sin(t * 0.13 + j * 0.2) + (i % 2 ? 0.33 : 0), 0.85, 0.66);
            pen.r.pushRaw('box', P[0] + Math.sin(a) * r, P[1] - 5.2 + Math.cos(a) * r, P[2] - 1.0, 0, 0, -a, 0.5 + j * 0.10, 1.25, 0.3, [c[0] * k, c[1] * k, c[2] * k], 1, 0, 2, 0, null);
          }
        }
        for (i = -1; i <= 1; i += 2) {
          var yaw = t * 0.13 * i + i, f = child(frame([P[0] + i * 12, P[1] - 18, P[2] - 6], yaw, 1), [0, 0, 0], 0.62 + 0.12 * Math.sin(t * 0.2 + i), 0, 0);
          neon(pen, f, [0, 95, 0], [7, 190, 7], '#e8f0ff', 0.055, 'cyl'); neon(pen, f, [0, 95, 0], [3, 190, 3], '#ffffff', 0.06, 'cyl');
        }
      }
    };
  });

  /* The Moving Pavement: two decks of slats going by, the slow and the fast,
     and everybody riding them.  When it rains the umbrellas go up. */
  moves('palais_pavement', function (spec, ctx) {
    var x0 = spec.x0, x1 = spec.x1, L = x1 - x0, P = spec.p, rumble = null;
    var HAT = ['tophat', W.HATS.cloche, 'boater', 'bowler', W.HATS.catrina, W.HATS.fedora, 'tophat'], COL = ['#1a1a22', '#6a2a4a', '#e8d8a8', '#3a2a1a', '#2a3a6a', '#4a4a52', '#5a1a2a'];
    var decks = [{ z: -3.0, y: 1.0, w: 5.0, v: 3.2, n: 8 }, { z: 2.5, y: 1.9, w: 5.6, v: 6.4, n: 9 }];
    function umbrella(pen, h, o) {
      pen.part(h, 'cyl', [0, 1.7, 0.05], [0.1, 3.8, 0.1], '#2a1a12');
      pen.part(h, 'cone', [0, 3.5, 0.05], [4.6, 1.3, 4.6], o.propColour || '#1a1a22');
    }
    return {
      radius: L / 2 + 20,
      draw: function (pen, t) {
        var e = pen.eye || P, wet = shower(t) > 0.12;
        if (Math.abs(e[2] - P[2]) > 170) return;
        decks.forEach(function (d, q) {
          var y = P[1] + d.y, z = P[2] + d.z, off = (t * d.v) % 4, i;
          for (var x = x0 + off; x < x1; x += 4) {
            if (Math.abs(x - e[0]) > 90) continue;
            pen.r.pushRaw('box', x, y + 0.03, z, 0, 0, 0, 0.34, 0.06, d.w - 0.4, q ? [0.86, 0.66, 0.36] : [0.72, 0.52, 0.30], 1, 0, 0, 0, null);
          }
          off = (t * d.v) % 16;
          for (x = x0 + off; x < x1; x += 16) {          // the posts you hold on to
            pen.r.pushRaw('cyl', x, y + 1.7, z - d.w / 2 + 0.7, 0, 0, 0, 0.22, 3.4, 0.22, [0.12, 0.36, 0.28], 1, 0, 1, 0, null);
            pen.r.pushRaw('sph', x, y + 3.6, z - d.w / 2 + 0.7, 0, 0, 0, 0.6, 0.6, 0.6, [0.94, 0.76, 0.28], 1, 0, 1, 0, null);
          }
          for (i = 0; i < d.n; i++) {
            var px = x0 + ((t * d.v + (i + hash(i + q * 9) * 0.6) * L / d.n) % L), g = Math.min(1, (px - x0) / 3, (x1 - px) / 3);
            if (g < 0.98 || Math.hypot(px - e[0], z - e[2]) > 150) continue;       // (on and off at the stations)
            var k = (i * 3 + q * 2) % 7, act = (i + q) % 4, f = frame([px, y + 0.06, z + (hash(i * 5 + q) - 0.5) * 2.4], act === 0 ? Math.PI / 2 : (act === 1 ? Math.PI : (act === 2 ? 0 : Math.PI * 0.75)), 1);
            var o = W.mix(act === 3 ? W.pose('talk', t, i) : W.pose('idle', t, i + q * 5), { hat: HAT[k], hatColour: COL[k], t: t, seed: i });
            if (wet) { o.aimR = [-0.35, 2.0, 1.2]; o.hold = umbrella; o.propColour = ['#1a1a22', '#8a1a2a', '#2a4a7a', '#e8c04a'][(i + q) % 4]; }
            else if (act === 1) o.hold = 'camera';
            W.person(pen, f, o);
          }
        });
      }
    };
  });

  moves('palais_boats', function (spec) {
    return {
      radius: 400,
      draw: function (pen, t) {
        for (var b = 0; b < 3; b++) {
          var dir = b % 2 ? -1 : 1, S = spec.span, u = turn(t, 74 + b * 13, b * 0.37), x = spec.p[0] + dir * (u * 2 - 1) * S, z = spec.p[2] + (b - 1) * 26;
          var f = child(frame([x, spec.p[1] + Math.sin(t * 0.9 + b) * 0.16, z], dir > 0 ? Math.PI / 2 : -Math.PI / 2, 1), [0, 0, 0], Math.sin(t * 0.7 + b) * 0.012, 0, 0);
          pen.part(f, 'box', [0, 0.9, 0], [7, 2.2, 34], ['#f2ead8', '#1f4a3c', '#8a1a2a'][b]); pen.part(f, 'wedge', [0, 0.9, 19.4], [7, 2.2, 5], ['#f2ead8', '#1f4a3c', '#8a1a2a'][b]);
          pen.part(f, 'box', [0, 2.1, 0], [7.4, 0.3, 34.4], GOLD, { m: 'metal' });
          pen.part(f, 'box', [0, 3.7, -1], [5.4, 3.0, 25], '#e8dcc0'); neon(pen, f, [2.75, 3.8, -1], [0.1, 1.5, 23], '#ffd884'); neon(pen, f, [-2.75, 3.8, -1], [0.1, 1.5, 23], '#ffd884');
          pen.part(f, 'box', [0, 5.4, -1], [6.4, 0.4, 27], ['#8a1a2a', '#e8b83a', '#1f4a3c'][b]);
          for (var i = 0; i < 13; i++) { bulb(pen, point(f, [3.3, 6.0 + Math.sin(i * 1.57) * 0.3, -13 + i * 2.05]), 0.6, i % 2 ? [1, 0.6, 0.4] : [1, 0.92, 0.6], 0.8 + 0.3 * Math.sin(t * 3 + i)); bulb(pen, point(f, [-3.3, 6.0 + Math.sin(i * 1.57) * 0.3, -13 + i * 2.05]), 0.6, i % 2 ? [1, 0.6, 0.4] : [1, 0.92, 0.6], 0.8 + 0.3 * Math.sin(t * 3 + i)); }
          pen.part(f, 'cyl', [0, 7.4, 6], [1.3, 3.8, 1.3], '#1a1a22'); W.puff(pen, point(f, [0, 9.4, 6]), t, { n: 5, rise: 7, size: 1.6, a: 0.3, rate: 0.3, seed: b });
          for (i = 1; i < 7; i++) pen.r.pushRaw('box', x - dir * (16 + i * 4), spec.p[1] + 0.13, z, 0, 0, 0, 2.4, 0.05, 4 + i * 1.8, [0.72, 0.82, 1], 0.3 - i * 0.04, 0, 0, 0, null);
        }
      }
    };
  });

  /* The Great Wheel, beyond the garden wall: forty carriages, all lit. */
  moves('palais_wheel', function (spec) {
    return {
      radius: 700,
      draw: function (pen, t) {
        var R = spec.r, c = [spec.p[0], spec.p[1] + R + 9, spec.p[2]], F = frame(c, spec.yaw, 1), w = t * 0.05, i, a, s;
        for (s = -1; s <= 1; s += 2) {
          for (i = 0; i < 2; i++) pen.rod(point(F, [(i ? 1 : -1) * 26, -R - 9, s * 9]), point(F, [0, 0, s * 5]), 2.6, '#8a5a3a', null, 'box');
        }
        pen.part(F, 'cyl', [0, 0, 0], [6, 14, 6], GOLD, { rx: Math.PI / 2, m: 'metal' });
        for (i = 0; i < 24; i++) {
          a = w + i * TAU / 24; var a2 = w + (i + 1) * TAU / 24;
          for (s = -1; s <= 1; s += 2) pen.rod(point(F, [Math.sin(a) * R, Math.cos(a) * R, s * 4]), point(F, [Math.sin(a2) * R, Math.cos(a2) * R, s * 4]), 1.3, '#c8784a', null, 'box');
          if (i % 2 === 0) pen.rod(point(F, [Math.sin(a) * R, Math.cos(a) * R, 0]), point(F, [0, 0, 0]), 0.45, '#d8a878', null, 'box');
          var g = frame(point(F, [Math.sin(a) * R, Math.cos(a) * R - 2.6, 0]), spec.yaw, 1);
          pen.part(g, 'box', [0, 0, 0], [5.4, 4.4, 10], i % 2 ? '#a81e34' : '#f2ead8'); neon(pen, g, [0, 0.3, 0], [5.6, 1.7, 8.6], '#ffd884'); pen.part(g, 'box', [0, 2.6, 0], [6, 0.7, 10.6], GOLD, { m: 'metal' });
          bulb(pen, point(F, [Math.sin(a + TAU / 48) * R, Math.cos(a + TAU / 48) * R, 5]), 1.7, i % 3 ? [1, 0.93, 0.62] : [0.6, 1, 0.75], 0.5 + 0.6 * Math.max(0, Math.sin(t * 2 - i * 0.5)));
        }
      }
    };
  });

  /* The captive balloon, over its deck on the roof: it strains, it leans, it
     comes back. */
  moves('palais_balloon', function (spec) {
    return {
      radius: 60,
      draw: function (pen, t) {
        var P = spec.p, lift = 9.5 + Math.sin(t * 0.31) * 1.5, sx = Math.sin(t * 0.23) * 1.7, sz = Math.cos(t * 0.19) * 1.4;
        var b = child(frame([P[0] + sx, P[1] + lift, P[2] + sz], t * 0.02, 1), [0, 0, 0], sz * 0.03, 0, -sx * 0.03), i, a;
        pen.part(b, 'sph', [0, 19.5, 0], [22, 23, 22], '#c8322a', { dec: 'pal_gores', dw: 1 });
        pen.part(b, 'cone', [0, 8.4, 0], [9, 5, 9], '#e8b83a', { rx: Math.PI }); pen.part(b, 'torus', [0, 16.5, 0], [27.0, 2.2, 27.0], GOLD, { m: 'metal' });
        for (i = 0; i < 8; i++) { a = i * TAU / 8; pen.rod(point(b, [Math.sin(a) * 10.6, 16.6, Math.cos(a) * 10.6]), point(b, [Math.sin(a) * 1.9, 3.1, Math.cos(a) * 1.9]), 0.14, '#6a4a2a', null, 'box'); }
        pen.part(b, 'rbox', [0, 1.5, 0], [4.6, 2.8, 4.6], '#a8743a', { dec: 'wicker', dw: 1 }); pen.part(b, 'torus', [0, 2.95, 0], [5.8, 1.4, 5.8], '#5a3a1a');
        for (i = 0; i < 4; i++) { a = i * TAU / 4 + 0.4; pen.part(b, 'box', [Math.sin(a) * 2.7, 1.2, Math.cos(a) * 2.7], [0.8, 1.3, 0.8], '#c8b48a'); }
        W.person(pen, child(b, [-0.8, 0.3, 0.4], 0, Math.sin(t * 0.3), 0), W.mix(W.pose('wave', t, -1), { hat: 'tophat', t: t }));
        W.person(pen, child(b, [0.9, 0.3, -0.3], 0, 2 + Math.sin(t * 0.2), 0), W.mix(W.pose('idle', t, 2), { hat: W.HATS.catrina, hatColour: '#4a1a5a', hold: 'binoculars', t: t }));
        for (i = 0; i < 4; i++) { a = i * TAU / 4 + TAU / 16; pen.rod([P[0] + Math.sin(a) * 9.2, P[1] + 0.9, P[2] + Math.cos(a) * 9.2], point(b, [Math.sin(a) * 2.2, 0.6, Math.cos(a) * 2.2]), 0.16, '#d8c8a0', null, 'box'); }
        for (i = 0; i < 16; i++) { a = i * TAU / 16; bulb(pen, point(b, [Math.sin(a) * 10.9, 16.5, Math.cos(a) * 10.9]), 0.6, [1, 0.94, 0.66], 0.5 + 0.6 * (((i + Math.floor(t * 4)) % 4) === 0 ? 1 : 0)); }
      }
    };
  });

  /* The sky over the river: shells going up and opening, the tower's beam;
     and then the shower, which puts them out. */
  moves('palais_sky', function (spec, ctx) {
    var P = spec.p, inside = spec.inside || [], drops = [], bangs = -1;
    for (var i = 0; i < 150; i++) drops.push([(hash(i) - 0.5) * 76, hash(i * 3), (hash(i * 7) - 0.5) * 76, 0.8 + hash(i * 11) * 0.5]);
    function burst(pen, t, n) {
      var every = 1.7, at = n * every, u = t - at;
      if (u < 0 || u > 4.6) return;
      var x = P[0] + (hash(n) - 0.5) * 260, z = P[2] + (hash(n + 0.5) - 0.3) * 90, h = 70 + hash(n * 1.7) * 52, k, a, b;
      if (u < 1.3) { k = u / 1.3; for (var s = 0; s < 4; s++) bulb(pen, [x + Math.sin(k * 9) * 0.6, P[1] + h * (1 - (1 - k) * (1 - k)) - s * 2.2, z], 1.3 - s * 0.26, [1, 0.8, 0.5], 1 - s * 0.2); return; }
      k = (u - 1.3) / 3.3;
      var c = hue(hash(n * 2.3), 0.95, 0.66), c2 = hash(n * 5.1) > 0.5 ? [1, 1, 0.9] : hue(hash(n * 2.3) + 0.4, 0.95, 0.7), r = (13 + hash(n * 3.7) * 17) * (1 - Math.pow(1 - Math.min(1, k * 1.5), 3)), m = 46, kind = Math.floor(hash(n * 7.7) * 3);
      for (var i = 0; i < m; i++) {
        var v = (i + 0.5) / m, y = kind === 1 ? 0.12 * Math.sin(i * 2.4) : 1 - 2 * v, q = Math.sqrt(Math.max(0, 1 - y * y)), g = i * 2.39996, f = (kind === 2 && i % 2 ? 0.55 : 1) * r;
        a = Math.max(0, 1 - k) * (k > 0.55 ? 0.5 + 0.5 * Math.sin(t * 40 + i * 3) : 1);
        b = kind === 2 && i % 2 ? c2 : c;
        pen.r.pushRaw('box', x + Math.cos(g) * q * f, P[1] + h + y * f - k * k * 13, z + Math.sin(g) * q * f, k * 4, g, 0, 1.25, 1.25, 1.25, b, Math.min(0.998, a + 0.02), 0, 2, 0, null);
      }
      if (k < 0.12) pen.r.pushRaw('sph', x, P[1] + h, z, 0, 0, 0, 26, 26, 26, c, 0.22 * (1 - k / 0.12), 0, 2, 0, null);
    }
    return {
      radius: 1e6,
      draw: function (pen, t) {
        var wet = shower(t), e = pen.eye || P, i;
        var m = spec.moon;
        pen.r.pushRaw('sph', m[0], m[1], m[2], 0, 0, 0, 46, 46, 46, [1, 0.97, 0.84], 1, 0, 2, 0, null);
        pen.r.pushRaw('sph', m[0] - 9, m[1] + 6, m[2] - 19, 0, 0, 0, 10, 10, 6, [0.9, 0.85, 0.68], 1, 0, 2, 0, null);
        pen.r.pushRaw('sph', m[0] + 7, m[1] - 6, m[2] - 20, 0, 0, 0, 8, 8, 5, [0.9, 0.85, 0.68], 1, 0, 2, 0, null);
        pen.r.pushRaw('sph', m[0] + 3, m[1] + 12, m[2] - 18, 0, 0, 0, 6, 6, 4, [0.92, 0.87, 0.7], 1, 0, 2, 0, null);
        if (e[1] > -5.5 && (e[2] > 20 + P[2] - 190 || e[1] > 34)) {
          if (wet < 0.1) {
            var n = Math.floor(t / 1.7);
            for (i = 0; i < 3; i++) burst(pen, t, n - i);
            var pop = Math.floor((t - 1.3) / 1.7);
            if (pop !== bangs) { if (bangs >= 0 && ctx.sound) { var d = Math.hypot(e[0] - P[0], e[2] - P[2]); if (d < 190) ctx.sound('wd_palais_bang', e, 0.16 + hash(pop) * 0.12); } bangs = pop; }
          }
          var f = child(frame(spec.tower, t * 0.21, 1), [0, 0, 0], 1.42, 0, 0);
          neon(pen, f, [0, 140, 0], [15, 280, 15], '#fff8d8', 0.05, 'cyl'); neon(pen, f, [0, 140, 0], [5, 280, 5], '#ffffff', 0.07, 'cyl');
        }
        if (wet < 0.03) return;
        for (i = 0; i < drops.length * wet; i++) {
          var q = drops[i], x = e[0] + ((q[0] - e[0] * 0.999) % 76 + 114) % 76 - 38, z = e[2] + ((q[2] - e[2] * 0.999) % 76 + 114) % 76 - 38, y = e[1] + 26 - turn(t, 0.62 / q[3], q[1]) * 44, dry = false;
          for (var j = 0; j < inside.length && !dry; j++) { var r = inside[j]; dry = x > r[0] && x < r[1] && z > r[2] && z < r[3] && y > r[4] && y < r[5]; }
          if (!dry) pen.r.pushRaw('box', x, y, z, 0.1, 0, 0.05, 0.07, 2.6, 0.07, [0.74, 0.82, 1], 0.34, 0, 2, 0, null);
        }
      }
    };
  });

  /* The balloon seller, holding on. */
  moves('palais_sellers', function (spec) {
    return {
      radius: 20,
      draw: function (pen, t) {
        var f = frame(spec.p, Math.PI + Math.sin(t * 0.3) * 0.4, 1), fr = W.person(pen, f, W.mix(W.pose('idle', t, spec.seed), { hat: W.HATS.flatcap, kit: [{ k: 'neckerchief', c: '#c8282a' }], aimR: [-0.6, 3.0, 0.7], t: t }));
        var h = fr ? fr.hand.r.p : point(f, [-0.8, 5, 0.6]);
        for (var i = 0; i < 9; i++) {
          var a = i * 2.4, r = 0.7 + (i % 3) * 0.75, p = [h[0] + Math.sin(a) * r + Math.sin(t * 0.9 + i) * 0.3, h[1] + 4.6 + (i % 4) * 1.1 + Math.sin(t * 1.3 + i) * 0.2, h[2] + Math.cos(a) * r];
          pen.part(frame(p, 0, 1), 'sph', [0, 0, 0], [1.5, 1.8, 1.5], ['#e83a3a', '#ffd23a', '#3a8ae8', '#5ac84a', '#e87ab8', '#ff9a3a'][i % 6]);
          pen.rod(h, [p[0], p[1] - 0.9, p[2]], 0.05, '#e8e0d0', null, 'box');
        }
      }
    };
  });

  /* Strings of flags of nowhere across the street, two points at a time. */
  moves('palais_flags', function (spec) {
    var cols = ['#e83a4a', '#ffd23a', '#1f8a8a', '#f4f0e4', '#7a4ac8', '#7ac84a', '#ff9a3a'];
    return {
      radius: 80,
      draw: function (pen, t) {
        for (var s = 0; s + 1 < spec.pts.length; s += 2) {
          var a = spec.pts[s], b = spec.pts[s + 1], n = 13, last = a;
          for (var i = 0; i <= n; i++) {
            var u = i / n, p = [lerp(a[0], b[0], u), lerp(a[1], b[1], u) - Math.sin(u * Math.PI) * 2.2, lerp(a[2], b[2], u) + Math.sin(t * 1.3 + i * 0.4) * 0.12];
            if (i) pen.rod(last, p, 0.07, '#e8e0d0', null, 'box');
            if (i > 0 && i < n) pen.part(child(frame(p, 0, 1), [0, 0, 0], Math.sin(t * 3 + i * 0.9) * 0.4, 0, 0), 'box', [0, -0.62, 0], [0.95, 1.2, 0.05], cols[(i + s) % cols.length]);
            last = p;
          }
        }
      }
    };
  });

  /* A glassblower: the pipe turned, the breath, and the thing on the end of
     it growing from orange to whatever colour it is going to be. */
  moves('palais_blower', function (spec) {
    var cols = ['#7ac84a', '#5ac8ff', '#ff6a8a', '#ffd23a', '#b07aff'];
    return {
      radius: 16,
      draw: function (pen, t) {
        var u = turn(t + spec.seed * 4, 12), n = Math.floor((t + spec.seed * 4) / 12), f = frame(spec.p, spec.yaw, 1), k = smooth(u * 1.6), up = Math.sin(t * 0.9) * 0.1;
        var fr = W.person(pen, f, W.mix(W.pose('idle', t, spec.seed), { hat: W.HATS.flatcap, kit: [{ k: 'apron', c: '#6a4a2a' }], aimL: [0.25, 1.5 + up, 1.7], aimR: [-0.25, 2.2 + up, 1.3], nod: 0.1, lean: 0.08, t: t }));
        var h = fr ? point(fr.trunk, [0, 2.5, 0.7]) : point(f, [0, 4.4, 0.8]), e = point(f, [0, 2.7 + up, 5.2]);
        pen.rod(h, e, 0.16, '#b8bcc4', { m: 'metal' });
        var g = child(frame(e, spec.yaw, 1), [0, 0, 0.5], 0, 0, t * 3), s = 0.7 + k * 1.9 * (0.9 + 0.1 * Math.sin(t * 2)), c = rgb(cols[(n + spec.seed) % 5]), hot = 1 - smooth((u - 0.45) * 3);
        pen.r.pushRaw('sph', g.p[0], g.p[1], g.p[2], 0, 0, 0, s, s * (1 - 0.14 * Math.sin(t * 2)), s * 1.1, [lerp(c[0], 1, hot), lerp(c[1], 0.55, hot), lerp(c[2], 0.12, hot)], 0.72 + 0.27 * hot, 0, hot > 0.4 ? 2 : 3, 0, null);
        if (hot > 0.2) neon(pen, g, [0, 0, 0], [s * 1.7, s * 1.7, s * 1.7], '#ff9a3a', 0.16 * hot, 'sph');
      }
    };
  });

  /* On the director's wall: the maze, and a lamp for everybody lost in it.
     It does not say who.  (A phantom does not light one.) */
  moves('palais_plan', function (spec, ctx) {
    var x0 = spec.area[0], x1 = spec.area[1], z0 = spec.area[2], z1 = spec.area[3], w = spec.w, h = spec.h;
    return {
      radius: 20,
      draw: function (pen, t) {
        if (!pen.near) return;
        var f = frame(spec.p, spec.yaw, 1);
        function at(x, z) { return [(0.5 - (z - z0) / (z1 - z0)) * w, (0.5 - (x1 - x) / (x1 - x0)) * -h, 0]; }
        for (var i = 0; i < spec.lines.length; i++) {
          var l = spec.lines[i], a = at(l[0], l[1]), b = at(l[2], l[3]), up = Math.abs(a[0] - b[0]) < 0.01;
          neon(pen, f, [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0.02], [up ? 0.07 : Math.abs(a[0] - b[0]) + 0.07, up ? Math.abs(a[1] - b[1]) + 0.07 : 0.07, 0.04], l[4] ? '#8ae8ff' : '#ffd86a', 0.95);
        }
        (ctx.players ? ctx.players() : []).forEach(function (q) {
          var p = q.pos;
          if (p[0] < x0 || p[0] > x1 || p[2] < z0 || p[2] > z1 || p[1] < spec.floor - 2 || p[1] > spec.floor + 11) return;
          var c = at(p[0], p[2]), k = 0.3 + 0.08 * Math.sin(t * 6);
          neon(pen, f, [c[0], c[1], 0.1], [k, k, 0.12], '#ff5a4a');
        });
      }
    };
  });

  // ============================================================== sounds
  var GA = global.GameAudio;
  if (GA && GA.register) {
    GA.register('wd_palais_drums', function (vol) {      // the scene shifting: a clank, a long rumble, the lamps' chord
      this.noise({ filter: 'lowpass', freq: 420, freqEnd: 90, dur: 0.3, gain: 0.3 * vol });
      this.noise({ filter: 'lowpass', freq: 180, freqEnd: 120, dur: 2.6, gain: 0.16 * vol });
      for (var i = 0; i < 8; i++) this.later(200 + i * 290, function () { this.noise({ filter: 'bandpass', freq: 900, dur: 0.05, gain: 0.1 * vol }); });
      this.later(2700, function () { [392, 494, 587, 784].forEach(function (f, k) { this.later(k * 80, function () { this.tone({ type: 'triangle', freq: f, dur: 1.4, gain: 0.05 * vol }); }); }, this); });
    });
    GA.register('wd_palais_sing', function (vol) {       // every glass in the house at once
      [1318, 1568, 2093, 2637, 3136].forEach(function (f, i) {
        this.later(i * 130, function () { this.tone({ type: 'sine', freq: f, freqEnd: f * 1.012, dur: 2.4 - i * 0.2, gain: 0.05 * vol }); this.tone({ type: 'sine', freq: f * 1.006, dur: 2.2 - i * 0.2, gain: 0.035 * vol }); });
      }, this);
    });
    GA.register('wd_palais_flare', function (vol) {      // the lamps go white
      this.tone({ type: 'sawtooth', freq: 110, freqEnd: 220, dur: 0.5, gain: 0.05 * vol });
      this.noise({ filter: 'highpass', freq: 2400, freqEnd: 6000, dur: 0.9, gain: 0.12 * vol });
      this.later(260, function () { [1568, 2093, 3136].forEach(function (f) { this.tone({ type: 'sine', freq: f, dur: 1.8, gain: 0.05 * vol }); }, this); });
    });
    GA.register('wd_palais_crash', function (vol) {      // somebody who was not there, in pieces
      this.noise({ filter: 'highpass', freq: 2600, dur: 0.5, gain: 0.34 * vol });
      this.noise({ filter: 'bandpass', freq: 900, freqEnd: 300, dur: 0.25, gain: 0.2 * vol });
      for (var i = 0; i < 12; i++) this.later(40 + i * 62 + Math.random() * 40, function () { this.tone({ type: 'triangle', freq: 1700 + Math.random() * 3200, dur: 0.16, gain: 0.05 * vol }); });
    });
    GA.register('wd_palais_step', function (vol) {       // out of the glass: a drop falling into it backwards
      this.tone({ type: 'sine', freq: 620, freqEnd: 1480, dur: 0.22, gain: 0.08 * vol });
      this.later(150, function () { this.tone({ type: 'sine', freq: 1900, dur: 0.7, gain: 0.03 * vol }); });
    });
    GA.register('wd_palais_waltz', function (vol) {      // a cylinder's worth of waltz, through a horn
      var tune = [[0, 392], [1, 523], [2, 523], [3, 659], [4, 587], [5, 523], [6, 440], [7, 523], [8, 523], [9, 494], [11, 392], [12, 392], [13, 494], [14, 494], [15, 698], [16, 659], [17, 587], [18, 523]];
      this.noise({ filter: 'bandpass', freq: 3000, dur: 8.6, gain: 0.012 * vol });
      tune.forEach(function (n) { this.later(n[0] * 440, function () { this.tone({ type: 'square', freq: n[1], dur: 0.4, gain: 0.014 * vol }); this.tone({ type: 'triangle', freq: n[1] * 2, dur: 0.34, gain: 0.018 * vol }); }); }, this);
      for (var i = 0; i < 6; i++) this.later(i * 3 * 440, function () { this.tone({ type: 'triangle', freq: i % 2 ? 98 : 131, dur: 0.5, gain: 0.035 * vol }); });
    });
    GA.register('wd_palais_laugh', function (vol) {
      for (var i = 0; i < 13; i++) (function (k, self) { self.later(k * 190 + (k > 6 ? 300 : 0), function () { this.tone({ type: 'sawtooth', freq: 250 - (k % 7) * 14, freqEnd: 190 - (k % 7) * 10, dur: 0.13, gain: 0.04 * vol }); this.noise({ filter: 'bandpass', freq: 900, dur: 0.08, gain: 0.05 * vol }); }); })(i, this);
    });
    GA.register('wd_palais_swan', function (vol) {       // a music box, slowly
      [784, 988, 1175, 1568, 1175, 988, 880, 1047, 1319, 1760].forEach(function (f, i) { this.later(i * 360, function () { this.tone({ type: 'sine', freq: f, dur: 1.1, gain: 0.05 * vol }); this.tone({ type: 'sine', freq: f * 3, dur: 0.3, gain: 0.012 * vol }); }); }, this);
    });
    GA.register('wd_palais_peacock', function (vol) {
      [0, 620].forEach(function (d) { this.later(d, function () { this.tone({ type: 'sawtooth', freq: 520, freqEnd: 980, dur: 0.22, gain: 0.05 * vol }); this.later(210, function () { this.tone({ type: 'sawtooth', freq: 980, freqEnd: 560, dur: 0.34, gain: 0.05 * vol }); }); }); }, this);
    });
    GA.register('wd_palais_paon', function (vol) {       // a spring let go, a comb of steel
      for (var i = 0; i < 16; i++) this.later(i * 70, function () { this.noise({ filter: 'bandpass', freq: 2100, dur: 0.02, gain: 0.05 * vol }); });
      [659, 784, 988, 1175, 1319, 1568, 1976].forEach(function (f, i) { this.later(900 + i * 150, function () { this.tone({ type: 'triangle', freq: f, dur: 1.0, gain: 0.04 * vol }); }); }, this);
    });
    GA.register('wd_palais_hoist', function (vol) { for (var i = 0; i < 5; i++) this.later(i * 230, function () { this.tone({ type: 'square', freq: 190 + (i % 2) * 40, dur: 0.05, gain: 0.03 * vol }); this.noise({ filter: 'bandpass', freq: 1500, dur: 0.05, gain: 0.07 * vol }); }); });
    GA.register('wd_palais_reel', function (vol) { for (var i = 0; i < 22; i++) this.later(i * 62, function () { this.noise({ filter: 'bandpass', freq: 2600, dur: 0.02, gain: 0.07 * vol }); }); });
    GA.register('wd_palais_hum', function (vol) {
      this.tone({ type: 'sawtooth', freq: 55, dur: 3.5, gain: 0.03 * vol }); this.tone({ type: 'triangle', freq: 110, freqEnd: 111, dur: 3.5, gain: 0.04 * vol });
    });
    GA.register('wd_palais_chuff', function (vol) { this.noise({ filter: 'bandpass', freq: 700, freqEnd: 320, dur: 0.26, gain: 0.16 * vol }); this.later(380, function () { this.noise({ filter: 'bandpass', freq: 560, freqEnd: 260, dur: 0.2, gain: 0.1 * vol }); }); });
    GA.register('wd_palais_zap', function (vol) { this.noise({ filter: 'highpass', freq: 3200, dur: 0.24, gain: 0.12 * vol }); this.tone({ type: 'sawtooth', freq: 1400, freqEnd: 180, dur: 0.2, gain: 0.04 * vol }); });
    GA.register('wd_palais_water', function (vol) { this.noise({ filter: 'bandpass', freq: 1400, freqEnd: 1200, dur: 2.3, gain: 0.06 * vol }); });
    GA.register('wd_palais_bang', function (vol) { this.noise({ filter: 'lowpass', freq: 300, freqEnd: 60, dur: 0.7, gain: 0.5 * vol }); this.later(260, function () { this.noise({ filter: 'highpass', freq: 3600, dur: 0.6, gain: 0.08 * vol }); }); });
  }

  // ============================================================ the twist
  /* The phantoms (app/game/worlds/area_rules/whodunit/palais.py).  They are
     drawn exactly as the guests they look like, into a pile the glass knows
     nothing of: no shadow under them, nothing of them in any mirror; close to,
     a shimmer runs up them, and now and then the name over their head is for a
     blink the wrong way round. */
  if (global.WdTwists) global.WdTwists.register('phantoms', function (api) {
    var doubles = api.doubles(), flash = 0, ring = [], penguin = null;
    function glass() { return Glass && api.client.renderer ? Glass.of(api.client.renderer) : null; }
    function drop(p, after) { ring.push({ p: p, at: Rigs.clock() + (after || 0) }); }
    function shards(p, o) {
      api.burst([p[0], p[1] + 3, p[2]], W.mix({ n: 46, colours: ['#e8f6ff', '#bcd8ec', '#ffffff', '#9ac8e8'], speed: 13, up: 9, life: 1.7, size: 0.75, kind: 'wedge', m: 'glass', a: 0.82, spread: 1.6, floor: 3 }, o));
      api.ring(p, { to: 15, colour: '#dff0ff', life: 0.8 });
    }
    /* The Moving Pavement takes you with it. */
    function ride(dt) {
      var me = api.client.local, ph = api.client.physics, decks = api.extra().decks || [];
      if (!me || !me.alive || !me.grounded || !ph || api.arena.phase !== 'active' || me.pos[1] > 6) return;
      for (var i = 0; i < decks.length; i++) {
        var d = decks[i];
        if (me.pos[0] < d[0] || me.pos[0] > d[1] || me.pos[2] < d[2] || me.pos[2] > d[3] || Math.abs(me.pos[1] - d[4]) > 0.4) continue;
        var body = { pos: me.pos.slice(), vel: [d[5], 0, 0], grounded: true };
        ph.move(body, Math.min(0.05, dt));
        if (Math.abs(body.pos[1] - me.pos[1]) < 2.2) me.pos = body.pos;
        return;
      }
    }
    function waddle(renderer, m, time) {
      var pen = api.pen(renderer), f = child(frame(m.p, m.yaw, 1.6), [0, 0, 0], 0, 0, m.moving ? Math.sin(m.walked * 1.6) * 0.14 : 0);
      if (!pen) return;
      pen.part(f, 'box', [0, 1.25, 0], [1.5, 2.1, 1.3], '#22242e'); pen.part(f, 'box', [0, 1.15, 0.62], [1.1, 1.8, 0.2], '#f6f4ee');
      pen.part(f, 'box', [0, 2.7, 0.05], [1.2, 0.95, 1.1], '#22242e'); pen.part(f, 'box', [0, 2.6, 0.56], [0.9, 0.6, 0.12], '#f6f4ee'); pen.part(f, 'box', [0, 2.55, 0.85], [0.36, 0.24, 0.6], '#ffa02a');
      [-1, 1].forEach(function (s) {
        pen.part(f, 'box', [s * 0.26, 2.78, 0.64], [0.14, 0.18, 0.05], '#1a1a1a');
        pen.part(child(f, [s * 0.78, 1.95, 0], 0, 0, s * 0.35), 'box', [0, -0.7, 0], [0.2, 1.5, 0.8], '#22242e');
        pen.part(child(f, [s * 0.4, 0.12, 0.1], Math.max(0, Math.sin(m.walked * 1.6 + s * 1.57)) * -0.5, 0, 0), 'box', [0, 0, 0.15], [0.6, 0.2, 0.9], '#ffa02a');
      });
    }
    return {
      text: { warn: 'THE GLASS IS SINGING', warnSub: 'Every lamp in the palace is flaring. Keep away from the mirrors',
              on: 'PHANTOMS', onSub: 'Not everybody you see is here -- a phantom has no shadow, and no reflection',
              off: 'The mirrors are only mirrors again', colour: '#d8c8ff', chip: 'PHANTOMS',
              warnSound: 'wd_palais_sing', onSound: 'wd_palais_flare', offSound: 'wd_palais_sing' },
      reset: function () { doubles.sync([]); flash = 0; ring = []; penguin = null; },
      start: function () { flash = api.now() + 1.3; },
      end: function () { ring = []; },
      data: function (tw) {
        var rows = tw && tw.d ? tw.d : [];
        doubles.sync(rows);
      },
      hud: function (tw) { return tw.n ? '<b style="color:#d8c8ff">' + (tw.n | 0) + '</b> about' : ''; },
      message: function (msg) {
        var me = api.eye(), i;
        if (msg.what === 'ripple') {
          for (i = 0; i < msg.at.length; i++) for (var k = 0; k < 3; k++) drop(msg.at[i], k * 1.5);
        } else if (msg.what === 'out') {
          for (i = 0; i < msg.at.length; i++) drop(msg.at[i]);
          if (msg.at.length) { msg.at.sort(function (a, b) { return Math.hypot(a[0] - me[0], a[2] - me[2]) - Math.hypot(b[0] - me[0], b[2] - me[2]); }); api.play('wd_palais_step', msg.at[0], 1); }
        } else if (msg.what === 'shatter') {
          shards(msg.p);
          api.play('wd_palais_crash', msg.p, 1);
          api.arena.banner('A PHANTOM SHATTERS', (msg.where ? 'In ' + api.esc(msg.where) : 'Somewhere in the palace') +
                           (msg.how === 'shot' ? ' -- shot. Nobody was there' : ' -- and it was done with a knife'), msg.how === 'shot' ? 'area' : 'red', 3400);
        } else if (msg.what === 'gone') {
          for (i = 0; i < msg.at.length; i++) {
            api.burst([msg.at[i][0], msg.at[i][1] + 3, msg.at[i][2]], { n: 16, colours: ['#fff4d8', '#e8dcff', '#ffffff'], speed: 2.4, up: 5, life: 1.4, size: 0.22, gravity: -3, m: 'neon', spread: 1.6 });
          }
        }
      },
      step: function (dt, time) {
        var S = glass(), now = api.now(), k = 0;
        ride(dt);
        if (api.coming && api.coming()) k = 0.28 * Math.max(0, Math.sin(time * 9)) * (0.6 + 0.4 * Math.sin(time * 23));
        if (flash > now) k = Math.max(k, (flash - now) / 1.3);
        if (S) {
          S.flare = k;
          var t = Rigs.clock();
          ring = ring.filter(function (q) { return t - q.at < 3.2; });
          S.drops = ring.slice().sort(function (a, b) {
            var e = api.eye();
            return Math.hypot(a.p[0] - e[0], a.p[1] - e[1], a.p[2] - e[2]) - Math.hypot(b.p[0] - e[0], b.p[1] - e[1], b.p[2] - e[2]);
          }).slice(0, 4).map(function (q) { return { p: q.p, at: q.at }; });
        }
        return k > 0.01 ? { veil: 'radial-gradient(ellipse at center, rgba(255,252,240,0.25) 0%, rgba(255,250,235,0.9) 100%)', veilAlpha: Math.min(1, k) } : null;
      },
      draw: function (renderer, dt, time) {
        var S = glass(), pile = S ? S.sets.ghosts : renderer, eye = api.eye();
        doubles.draw(pile, dt, time, { shadow: false });
        doubles.each(function (m) {
          if (m.more[0] === -1) waddle(pile, m, time);
          // close to, there is something wrong with the air round them
          if (Math.hypot(m.p[0] - eye[0], m.p[1] - eye[1], m.p[2] - eye[2]) > 18) return;
          for (var i = 0; i < 5; i++) {
            var u = turn(time, 1.3, i / 5 + m.id * 0.31), a = i * 2.5 + time * 0.8;
            pile.pushRaw('box', m.p[0] + Math.sin(a) * 1.7, m.p[1] + 0.4 + u * 5.6, m.p[2] + Math.cos(a) * 1.7, time * 3 + i, a, 0, 0.16, 0.16, 0.16, [1, 1, 1], 0.9 * (1 - u), 0, 2, 0, null);
          }
        });
      },
      avatarParts: function (player, parts) {
        if (!player.double) return parts;
        var e = api.eye(), d = Math.hypot(player.pos[0] - e[0], player.pos[1] - e[1], player.pos[2] - e[2]);
        if (d > 16) return parts;
        // a band of light runs up through them, every other second
        var y = player.pos[1] + turn(Rigs.clock(), 1.9, player.double * 0.37) * 9 - 1.4, out = parts.map(function (q) {
          var k = q.p ? Math.max(0, 1 - Math.abs(q.p[1] - y) / 1.3) : 0;
          return k > 0.08 ? api.tint([q], '#f4fbff', k * 0.8)[0] : q;
        });
        out.muzzle = parts.muzzle;
        return out;
      },
      nameTag: function (player) {
        if (!player || !player.double) return null;
        if (turn(Rigs.clock(), 4.6, player.double * 0.29) > 0.065) return null;
        return { name: String(player.name || '').split('').reverse().join(''), colour: '#ffffff', sub: '' };
      }
    };
  });

  // ==== arrival and picture ====
  var Intro = global.AreaIntro;
  if (Intro) {
    var K = Intro.kit, seg = K.seg;
    Intro.register('wd_palais', {
      name: 'Palais des Illusions', tagline: 'Paris, 1900: not everybody in the glass is you.', accent: '#ffd86a',
      cues: [[0.4, 'wd_palais_sing', 0.6], [2.8, 'wd_palais_crash', 0.7]], shakes: [[2.8, 6, 0.4]], tagY: 700, tagAt: 3.8,
      setup: function (r) { return { stars: K.makeStars(r, 90, 0, 520) }; },
      draw: function (ctx, t, d) {
        ctx.fillStyle = '#141034'; ctx.fillRect(0, 0, K.VW, K.VH);
        K.stars(ctx, d.stars, t, 0.8);
        ctx.fillStyle = '#e8b83a'; ctx.beginPath(); ctx.ellipse(800, 420, 250, 310, 0, 0, 6.2832); ctx.fill();
        ctx.fillStyle = '#bcd8ec'; ctx.beginPath(); ctx.ellipse(800, 420, 214, 272, 0, 0, 6.2832); ctx.fill();
      },
      title: function (ctx, t, d, run) {
        ctx.globalAlpha = run.alpha * seg(t, 3.0, 3.6);
        ctx.fillStyle = '#fff0b8'; ctx.textAlign = 'center';
        ctx.font = 'bold ' + K.fitSize(ctx, run.info.name || '', 'bold #px Georgia', 96, 1300, 0.04) + 'px Georgia';
        ctx.fillText(run.info.name || 'Palais des Illusions', 800, 820);
        ctx.textAlign = 'left'; ctx.globalAlpha = 1;
      }
    });
  }
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    Thumbs.registerWorld('wd_palais', {
      sky: { top: '#0c1236', horizon: '#4a3a68', sun: [-0.35, 0.62, 0.5], clouds: 0.45, tint: '#ffd8b0' },
      camera: [[13, 8, 18], [0, 6, 0], 50],
      build: function (parts, k) {
        k.box([0, -0.5, 0], [60, 1, 60], '#3a2a6a');
        k.box([0, 8, -6], [13, 17, 0.6], '#e8b83a', { m: 'metal' }); k.box([0, 8, -5.6], [11, 15, 0.3], '#bcd8ec', { m: 'glass' });
        k.player(-4, 2, 2.6, { anim: 'idle', time: 0.4 }); k.player(4, 5, 3.4, { anim: 'run', time: 0.3 });
      }
    });
  }
})(window);
