/* Golem Lane (app/game/maps/events/whodunit/golem.py): what is painted on it,
   what moves in it, the golem itself, its sounds, its arrival and its picture.

   Rigs (all gol_*): the astronomical clock -- its rings, its hands, the
   calendar, the skeleton that rings the bell (and checks his own watch), the
   procession past the two little doors, the cock -- and behind it the works,
   the pendulum, the carousel the figures ride on and the great bell; the
   golem asleep in its attic; every lantern (they swing, and shake when it
   walks); the lamplighter's round; the furnaces that burn all the colours of
   the rainbow, the still, the cauldron, the coffee, the little person in the
   jar, the crocodile; the very small golem doing the dishes; the puppets; the
   glassblower; the mill wheel in the ice and the gears it drives; the
   armillary sphere on the Observatory and its stars; the wind-up galleon; the
   suit of armour that is not empty; the skaters, the fisher, what swims under
   the ice; cats, crows, doves, hens and a dog; flying papers, washing frozen
   stiff, banners, vanes. */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2;
  var CLAY = '#a8674a', CLAY_DARK = '#80492f', CLAY_LIGHT = '#c4825e', BRASS = '#d8a83a', GOLD = '#f4c430',
      IRON = '#2b2d3a', OAK = '#7c5232', TIMBER = '#4c2f20', SNOW = '#dbe6f6', HONEY = '#ffb648', COPPER = '#cc7440',
      STONE = '#b8a88e', CREAM = '#f4e6c2', CHERRY = '#c02c3c', INK = '#2a1810', ICE = '#a4d8f4';
  var OAK_L = '#a87848', VERDI = '#4fae92';
  var RAINBOW = ['#ff7a2a', '#ff2a4a', '#ff9a2a', '#2fdf71', '#3a80ff', '#b04af0'];

  // ============================================================ painters
  var T = global.Textures;
  function dice(seed) {                   // the same throws every time
    var s = (seed * 7919) % 2147483647 || 1;
    return function () { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; };
  }
  /* The word on its brow: no letter of any alphabet, only a sign -- a broken
     ring, two strokes across it, a drop. */
  function glyph(c, x, y, r, colour, w) {
    c.strokeStyle = colour; c.fillStyle = colour; c.lineWidth = w || r * 0.2; c.lineCap = 'round';
    c.beginPath(); c.arc(x, y, r * 0.8, -1.05, Math.PI + 1.05); c.stroke();
    c.beginPath(); c.moveTo(x, y - r * 0.95); c.lineTo(x, y + r * 0.2); c.stroke();
    c.beginPath(); c.moveTo(x - r * 0.42, y - r * 0.02); c.lineTo(x + r * 0.42, y - r * 0.02); c.stroke();
    c.beginPath(); c.arc(x, y + r * 0.42, r * 0.13, 0, TAU); c.fill();
  }
  if (T && T.registerPainter) (function () {
    var S = 128, paint = function (name, fn) { T.registerPainter('gol_' + name, fn); };
    function fill(c, s) { c.fillStyle = s; c.fillRect(0, 0, S, S); }
    function text(c, s, x, y, size, colour, font, align) {
      c.fillStyle = colour || INK; c.font = (font || 'bold') + ' ' + size + 'px Georgia'; c.textAlign = align || 'center';
      c.fillText(s, x, y);
    }
    function line(c, x0, y0, x1, y1) { c.beginPath(); c.moveTo(x0, y0); c.lineTo(x1, y1); c.stroke(); }
    function disc(c, x, y, r, s) { c.fillStyle = s; c.beginPath(); c.arc(x, y, r, 0, TAU); c.fill(); }
    function star(c, x, y, r, s, n, inner) {
      n = n || 5; c.fillStyle = s; c.beginPath();
      for (var i = 0; i < n * 2; i++) {
        var a = i / (n * 2) * TAU - Math.PI / 2, q = i % 2 ? r * (inner || 0.42) : r;
        c[i ? 'lineTo' : 'moveTo'](x + Math.cos(a) * q, y + Math.sin(a) * q);
      }
      c.closePath(); c.fill();
    }
    function round(c, x, y, w, h, r) {
      c.beginPath(); c.moveTo(x + r, y); c.arcTo(x + w, y, x + w, y + h, r); c.arcTo(x + w, y + h, x, y + h, r);
      c.arcTo(x, y + h, x, y, r); c.arcTo(x, y, x + w, y, r); c.closePath();
    }

    // ------------------------------------------------------- underfoot
    paint('cobbles', function (c) {
      var r = dice(3);
      fill(c, 'rgba(38,42,66,0.62)');
      for (var j = -1; j < 9; j++) for (var i = -1; i < 9; i++) {
        var x = i * 15.9 + (j % 2 ? 8 : 0) + 8, y = j * 16 + 8, k = r();
        c.fillStyle = k < 0.33 ? 'rgba(150,158,186,0.95)' : k < 0.66 ? 'rgba(126,134,164,0.95)' : 'rgba(168,172,192,0.95)';
        round(c, x - 7, y - 6.6, 13.6, 13, 4.6); c.fill();
        c.fillStyle = 'rgba(255,255,255,0.18)'; round(c, x - 6, y - 5.8, 11, 4, 2); c.fill();
        if (r() < 0.36) { c.fillStyle = 'rgba(228,238,252,0.9)'; round(c, x - 8.4, y + 5.4, 6 + r() * 9, 3, 1.5); c.fill(); }
      }
    });
    // little stones laid in fans, the way they do it here
    paint('fan', function (c) {
      fill(c, 'rgba(40,44,70,0.6)');
      var r = dice(8);
      function fanAt(cx, cy) {
        for (var ring = 0; ring < 6; ring++) {
          var rad = 60 - ring * 10, n = Math.max(3, Math.round(rad * 0.36));
          for (var k = 0; k < n; k++) {
            var a0 = -Math.PI * 0.5 - 1.15 + 2.3 * k / n, a1 = -Math.PI * 0.5 - 1.15 + 2.3 * (k + 0.84) / n, q = r();
            c.strokeStyle = q < 0.4 ? 'rgba(146,154,184,0.96)' : q < 0.8 ? 'rgba(168,174,198,0.96)' : 'rgba(122,128,160,0.96)';
            c.lineWidth = 8.2;
            c.beginPath(); c.arc(cx, cy, rad - 4, a0, a1); c.stroke();
          }
        }
      }
      [[0, 0], [128, 0], [64, 64], [0, 128], [128, 128], [64, 192], [-64, 64], [192, 64]].forEach(function (p) {
        c.save(); c.beginPath(); c.moveTo(p[0] - 64, p[1] - 0); c.lineTo(p[0] - 64, p[1] - 64); c.lineTo(p[0] + 64, p[1] - 64);
        c.lineTo(p[0] + 64, p[1]); c.closePath(); c.clip(); fanAt(p[0], p[1]); c.restore();
      });
      c.fillStyle = 'rgba(230,238,252,0.55)';
      for (var i = 0; i < 26; i++) c.fillRect(r() * 126, r() * 126, 2 + r() * 5, 1.6);
    });
    paint('flags', function (c) {
      var r = dice(12), rows = [[0, 30], [30, 34], [64, 28], [92, 36]];
      fill(c, 'rgba(48,44,66,0.6)');
      rows.forEach(function (q, j) {
        var x = -((j * 23) % 30);
        while (x < S) {
          var w = 26 + r() * 26, k = r();
          c.fillStyle = k < 0.5 ? 'rgba(255,248,232,0.24)' : 'rgba(255,255,255,0.08)';
          c.clearRect(x + 1.5, q[0] + 1.5, w - 3, q[1] - 3);
          c.fillRect(x + 1.5, q[0] + 1.5, w - 3, q[1] - 3);
          c.fillStyle = 'rgba(255,255,255,0.22)'; c.fillRect(x + 1.5, q[0] + 1.5, w - 3, 2);
          c.fillStyle = 'rgba(30,24,44,0.22)'; c.fillRect(x + 1.5, q[0] + q[1] - 4, w - 3, 2.5);
          x += w;
        }
      });
    });
    paint('snow', function (c) {
      var r = dice(5);
      c.clearRect(0, 0, S, S);
      for (var i = 0; i < 22; i++) {
        c.fillStyle = i % 2 ? 'rgba(255,255,255,0.35)' : 'rgba(120,146,196,0.22)';
        c.beginPath(); c.ellipse(r() * S, r() * S, 10 + r() * 20, 5 + r() * 9, r() * 3, 0, TAU); c.fill();
      }
      c.fillStyle = 'rgba(96,120,176,0.42)';
      for (var k = 0; k < 6; k++) { c.beginPath(); c.ellipse(26 + k * 15, 40 + k * 9 + (k % 2) * 9, 3, 5, 1.0, 0, TAU); c.fill(); }
    });
    paint('icecracks', function (c) {
      var r = dice(21);
      c.clearRect(0, 0, S, S);
      for (var k = 0; k < 9; k++) {
        c.strokeStyle = 'rgba(255,255,255,' + (0.35 + r() * 0.4) + ')'; c.lineWidth = 0.8 + r() * 1.4;
        var x = r() * S, y = r() * S, a = r() * TAU;
        c.beginPath(); c.moveTo(x, y);
        for (var i = 0; i < 6; i++) { a += (r() - 0.5) * 1.3; x += Math.cos(a) * 14; y += Math.sin(a) * 14; c.lineTo(x, y); }
        c.stroke();
      }
      for (k = 0; k < 7; k++) {              // where people have skated
        c.strokeStyle = 'rgba(236,246,255,0.5)'; c.lineWidth = 1;
        c.beginPath(); c.arc(r() * S, r() * S, 20 + r() * 40, r() * 6, r() * 6 + 1.6); c.stroke();
      }
      c.fillStyle = 'rgba(240,248,255,0.7)';
      for (k = 0; k < 4; k++) { c.beginPath(); c.ellipse(r() * S, r() * S, 6 + r() * 12, 3 + r() * 6, r() * 3, 0, TAU); c.fill(); }
    });
    paint('deepice', function (c) {
      var g = c.createLinearGradient(0, 0, 0, S);
      g.addColorStop(0, '#7ad8ff'); g.addColorStop(0.5, '#2a80e8'); g.addColorStop(1, '#1a3aa8');
      fill(c, g);
      var r = dice(9);
      for (var i = 0; i < 16; i++) {
        c.fillStyle = 'rgba(200,244,255,' + (0.12 + r() * 0.3) + ')';
        var x = r() * S; c.beginPath(); c.moveTo(x, 0); c.lineTo(x + 6 + r() * 10, 0); c.lineTo(x + 3, 40 + r() * 88); c.closePath(); c.fill();
      }
    });
    paint('straw', function (c) {
      var r = dice(33);
      fill(c, '#b8944a');
      for (var i = 0; i < 120; i++) {
        c.strokeStyle = ['#e8c878', '#d0a850', '#f4dc98', '#9a7838'][(r() * 4) | 0]; c.lineWidth = 1.6;
        var x = r() * S, y = r() * S, a = r() * TAU; line(c, x, y, x + Math.cos(a) * 16, y + Math.sin(a) * 16);
      }
    });
    paint('clayprint', function (c) {         // a foot as long as your leg
      c.clearRect(0, 0, S, S);
      c.fillStyle = 'rgba(128,73,47,0.85)'; round(c, 30, 26, 68, 92, 26); c.fill();
      c.fillStyle = 'rgba(168,103,74,0.8)'; round(c, 38, 34, 52, 76, 20); c.fill();
      c.fillStyle = 'rgba(128,73,47,0.85)';
      for (var i = 0; i < 4; i++) { round(c, 30 + i * 17.6, 8 + (i === 0 || i === 3 ? 5 : 0), 15, 20, 7); c.fill(); }
      var r = dice(4);
      for (i = 0; i < 16; i++) disc(c, r() * S, r() * S, 1 + r() * 2.6, 'rgba(128,73,47,0.6)');
    });
    paint('chequer', function (c) {
      for (var i = 0; i < 4; i++) for (var j = 0; j < 4; j++) {
        c.fillStyle = (i + j) % 2 ? 'rgba(40,52,74,0.92)' : 'rgba(255,250,236,0.35)'; c.fillRect(i * 32, j * 32, 32, 32);
        c.strokeStyle = (i + j) % 2 ? 'rgba(255,255,255,0.12)' : 'rgba(120,110,120,0.18)'; c.lineWidth = 1;
        line(c, i * 32 + 4, j * 32 + 26, i * 32 + 27, j * 32 + 5);
        c.strokeStyle = 'rgba(20,20,30,0.4)'; c.strokeRect(i * 32 + 0.5, j * 32 + 0.5, 31, 31);
      }
    });
    paint('floortiles', function (c) {
      fill(c, 'rgba(70,30,20,0.55)');
      for (var i = 0; i < 4; i++) for (var j = 0; j < 4; j++) {
        c.fillStyle = ['rgba(222,140,96,0.95)', 'rgba(206,118,78,0.95)', 'rgba(232,156,110,0.95)'][(i * 2 + j) % 3];
        round(c, i * 32 + 1.5, j * 32 + 1.5, 29, 29, 3); c.fill();
        c.fillStyle = 'rgba(246,226,184,0.95)'; c.save(); c.translate(i * 32, j * 32); c.rotate(Math.PI / 4); c.fillRect(-5, -5, 10, 10); c.restore();
      }
    });
    paint('starfloor', function (c) {
      fill(c, 'rgba(30,44,100,0.88)');
      for (var i = 0; i < 2; i++) for (var j = 0; j < 2; j++) {
        c.strokeStyle = 'rgba(216,168,58,0.9)'; c.lineWidth = 2; c.strokeRect(i * 64 + 2, j * 64 + 2, 60, 60);
        star(c, i * 64 + 32, j * 64 + 32, 18, '#f0cc6a', 8, 0.45); star(c, i * 64 + 32, j * 64 + 32, 7, '#fff4d0', 8, 0.5);
        [[9, 9], [55, 9], [9, 55], [55, 55]].forEach(function (p) { star(c, i * 64 + p[0], j * 64 + p[1], 4, '#d8dcf8', 4, 0.3); });
      }
    });
    function border(c, a, b) {
      c.strokeStyle = a; c.lineWidth = 6; c.strokeRect(7, 7, 114, 114); c.strokeStyle = b; c.lineWidth = 2; c.strokeRect(14, 14, 100, 100);
      c.fillStyle = a; for (var i = 0; i < 16; i++) { c.fillRect(i * 8 + 1, 0, 4, 3); c.fillRect(i * 8 + 1, 125, 4, 3); }
    }
    paint('rug', function (c) {
      c.clearRect(0, 0, S, S); border(c, 'rgba(250,214,120,0.95)', 'rgba(30,30,70,0.8)');
      c.fillStyle = 'rgba(24,30,72,0.55)'; c.beginPath(); c.moveTo(64, 20); c.lineTo(108, 64); c.lineTo(64, 108); c.lineTo(20, 64); c.closePath(); c.fill();
      star(c, 64, 64, 26, 'rgba(250,214,120,0.95)', 8, 0.5); star(c, 64, 64, 11, 'rgba(200,60,60,0.95)', 8, 0.5);
      [[30, 30], [98, 30], [30, 98], [98, 98]].forEach(function (p) { star(c, p[0], p[1], 9, 'rgba(250,230,180,0.9)', 4, 0.35); });
    });
    paint('runner', function (c) {
      c.clearRect(0, 0, S, S);
      c.fillStyle = 'rgba(244,196,48,0.95)'; c.fillRect(0, 8, S, 5); c.fillRect(0, 115, S, 5);
      for (var i = 0; i < 4; i++) { star(c, 16 + i * 32, 64, 10, 'rgba(244,196,48,0.75)', 4, 0.3); star(c, 32 + i * 32, 38, 4, 'rgba(255,230,160,0.7)', 4, 0.3); star(c, 32 + i * 32, 90, 4, 'rgba(255,230,160,0.7)', 4, 0.3); }
    });

    // --------------------------------------------------------- walls
    paint('ashlar', function (c) {
      c.clearRect(0, 0, S, S);
      var r = dice(17), h = 25.6;
      for (var j = 0; j < 5; j++) {
        var x = j % 2 ? -18 : 0;
        while (x < S) {
          var w = 32 + (r() < 0.4 ? 10 : 0), k = r();
          c.fillStyle = k < 0.4 ? 'rgba(255,246,226,0.17)' : k < 0.7 ? 'rgba(40,34,62,0.12)' : 'rgba(255,255,255,0.05)';
          c.fillRect(x, j * h, w, h);
          c.fillStyle = 'rgba(255,255,255,0.2)'; c.fillRect(x + 1.5, j * h + 1.5, w - 3, 2);
          c.fillStyle = 'rgba(28,22,48,0.42)'; c.fillRect(x, j * h, 1.6, h);
          x += w;
        }
        c.fillStyle = 'rgba(28,22,48,0.42)'; c.fillRect(0, j * h, S, 1.6);
      }
    });
    paint('bricks', function (c) {
      c.clearRect(0, 0, S, S);
      var r = dice(6);
      for (var j = 0; j < 10; j++) for (var i = -1; i < 5; i++) {
        var x = i * 25.6 + (j % 2 ? 12.8 : 0), y = j * 12.8, k = r();
        c.fillStyle = k < 0.4 ? 'rgba(255,220,190,0.16)' : k < 0.8 ? 'rgba(40,10,20,0.14)' : 'rgba(255,255,255,0.08)';
        c.fillRect(x, y, 25.6, 12.8);
        c.fillStyle = 'rgba(36,20,30,0.45)'; c.fillRect(x, y, 25.6, 1.5); c.fillRect(x, y, 1.5, 12.8);
      }
    });
    paint('rock', function (c) {
      c.clearRect(0, 0, S, S);
      var r = dice(44);
      for (var i = 0; i < 26; i++) {
        var x = r() * S, y = r() * S, w = 20 + r() * 34, h = 8 + r() * 18;
        c.fillStyle = i % 3 ? 'rgba(20,22,50,' + (0.12 + r() * 0.16) + ')' : 'rgba(220,230,255,' + (0.08 + r() * 0.12) + ')';
        c.beginPath(); c.moveTo(x - w / 2, y); c.lineTo(x - w * 0.3, y - h / 2); c.lineTo(x + w * 0.35, y - h * 0.45); c.lineTo(x + w / 2, y + h * 0.1);
        c.lineTo(x + w * 0.2, y + h / 2); c.lineTo(x - w * 0.36, y + h * 0.4); c.closePath(); c.fill();
      }
      c.strokeStyle = 'rgba(16,18,44,0.5)'; c.lineWidth = 1.6;
      for (i = 0; i < 7; i++) { var yy = 10 + i * 18; c.beginPath(); c.moveTo(0, yy); for (var k = 1; k <= 8; k++) c.lineTo(k * 16, yy + (r() - 0.5) * 10); c.stroke(); }
    });
    paint('claywall', function (c) {
      c.clearRect(0, 0, S, S);
      var r = dice(15);
      for (var i = 0; i < 40; i++) {
        c.fillStyle = i % 2 ? 'rgba(255,214,180,0.12)' : 'rgba(60,20,8,0.13)';
        c.beginPath(); c.ellipse(r() * S, r() * S, 8 + r() * 16, 4 + r() * 8, r() * 3, 0, TAU); c.fill();
      }
      c.strokeStyle = 'rgba(66,26,12,0.42)'; c.lineWidth = 2; c.lineCap = 'round';
      for (i = 0; i < 8; i++) {               // where fingers went
        var x = 12 + r() * 100, y = 12 + r() * 90;
        for (var f = 0; f < 4; f++) { c.beginPath(); c.moveTo(x + f * 4.4, y); c.quadraticCurveTo(x + f * 4.4 + 5, y + 8, x + f * 4.4 + 2, y + 17); c.stroke(); }
      }
    });
    paint('timber', function (c) {
      c.clearRect(0, 0, S, S);
      function beam(x0, y0, x1, y1, w) {
        c.strokeStyle = '#3a2214'; c.lineWidth = w + 3; line(c, x0, y0, x1, y1); c.strokeStyle = '#6a4226'; c.lineWidth = w; line(c, x0, y0, x1, y1);
        c.strokeStyle = 'rgba(255,220,170,0.2)'; c.lineWidth = 1; line(c, x0, y0 - w * 0.2, x1, y1 - w * 0.2);
      }
      beam(8, 118, 60, 12, 8); beam(120, 118, 68, 12, 8); beam(0, 66, 128, 66, 7);
      beam(0, 4, 128, 4, 10); beam(0, 124, 128, 124, 10); beam(4, 0, 4, 128, 10); beam(124, 0, 124, 128, 10); beam(64, 0, 64, 128, 8);
    });
    // scratched plaster: diamond points that are only drawn
    paint('sgraf', function (c) {
      var n = 4, q = S / n;
      for (var i = 0; i < n; i++) for (var j = 0; j < n; j++) {
        var x = i * q, y = j * q, m = q / 2, o = 2;
        [['rgba(255,248,226,0.9)', [[o, o], [q - o, o], [m, m]]], ['rgba(110,74,58,0.62)', [[q - o, o], [q - o, q - o], [m, m]]],
         ['rgba(74,46,44,0.78)', [[q - o, q - o], [o, q - o], [m, m]]], ['rgba(236,214,178,0.72)', [[o, q - o], [o, o], [m, m]]]].forEach(function (t) {
          c.fillStyle = t[0]; c.beginPath(); c.moveTo(x + t[1][0][0], y + t[1][0][1]); c.lineTo(x + t[1][1][0], y + t[1][1][1]); c.lineTo(x + t[1][2][0], y + t[1][2][1]); c.fill();
        });
      }
    });
    paint('frieze', function (c) {
      fill(c, '#5a3a38'); c.fillStyle = CREAM; c.fillRect(0, 0, S, 8); c.fillRect(0, 120, S, 8);
      c.strokeStyle = CREAM; c.lineWidth = 4;
      for (var i = 0; i < 2; i++) {
        var x = i * 64 + 32;
        c.beginPath(); c.arc(x, 72, 24, Math.PI, 0); c.stroke(); line(c, x - 24, 72, x - 24, 118); line(c, x + 24, 72, x + 24, 118);
        disc(c, x, 72, 7, CREAM); c.fillStyle = CREAM; c.beginPath(); c.moveTo(x - 12, 118); c.lineTo(x - 7, 82); c.lineTo(x + 7, 82); c.lineTo(x + 12, 118); c.fill();
        line(c, x - 6, 88, x - 17, 78); line(c, x + 6, 88, x + 16, 98);
        star(c, x + 32, 28, 9, CREAM, 6, 0.4); star(c, x, 28, 6, '#e8b87a', 4, 0.4); star(c, x - 32, 28, 9, CREAM, 6, 0.4);
      }
    });
    paint('panel', function (c) {
      c.clearRect(0, 0, S, S);
      for (var i = 0; i < 2; i++) for (var j = 0; j < 2; j++) {
        c.fillStyle = 'rgba(30,14,6,0.38)'; c.fillRect(i * 64 + 7, j * 64 + 7, 50, 50);
        c.fillStyle = 'rgba(255,220,170,0.2)'; c.fillRect(i * 64 + 11, j * 64 + 11, 44, 44);
        c.fillStyle = 'rgba(30,14,6,0.25)'; c.fillRect(i * 64 + 15, j * 64 + 15, 36, 36);
      }
    });
    paint('planks', function (c) {
      c.clearRect(0, 0, S, S);
      var r = dice(2);
      for (var i = 0; i < 6; i++) {
        var y = i * 21.33;
        c.fillStyle = i % 2 ? 'rgba(255,226,180,0.13)' : 'rgba(40,18,6,0.13)'; c.fillRect(0, y, S, 21.33);
        c.fillStyle = 'rgba(30,12,4,0.55)'; c.fillRect(0, y, S, 1.6);
        var x = r() * S; c.fillRect(x, y, 1.6, 21.33);
        c.fillStyle = 'rgba(30,12,4,0.5)'; c.fillRect(x - 5, y + 5, 2, 2); c.fillRect(x + 5, y + 5, 2, 2); c.fillRect(x - 5, y + 15, 2, 2); c.fillRect(x + 5, y + 15, 2, 2);
        c.strokeStyle = 'rgba(40,18,6,0.24)'; c.lineWidth = 1;
        for (var g = 0; g < 3; g++) { var gy = y + 5 + g * 5.4; c.beginPath(); c.moveTo(0, gy); c.bezierCurveTo(40, gy + 3 * r(), 84, gy - 3 * r(), 128, gy); c.stroke(); }
      }
    });
    paint('beams', function (c) {
      fill(c, 'rgba(90,54,30,0.9)');
      for (var b = 0; b < 8; b++) { c.fillStyle = b % 2 ? 'rgba(255,220,170,0.12)' : 'rgba(20,8,2,0.14)'; c.fillRect(b * 16, 0, 16, S); }
      for (var i = 0; i < 3; i++) { c.fillStyle = '#3a2214'; c.fillRect(0, i * 43 + 8, S, 16); c.fillStyle = '#5c3820'; c.fillRect(0, i * 43 + 8, S, 5); }
    });
    paint('crate', function (c) {
      c.clearRect(0, 0, S, S);
      c.fillStyle = 'rgba(40,18,6,0.4)'; for (var i = 1; i < 5; i++) c.fillRect(0, i * 25.6, S, 2);
      c.strokeStyle = 'rgba(70,40,18,0.85)'; c.lineWidth = 13; c.strokeRect(6, 6, 116, 116); line(c, 10, 118, 118, 10);
      c.strokeStyle = 'rgba(255,220,170,0.25)'; c.lineWidth = 2; c.strokeRect(2, 2, 124, 124);
      c.fillStyle = 'rgba(20,10,4,0.8)'; [[8, 8], [116, 8], [8, 116], [116, 116]].forEach(function (p) { c.fillRect(p[0], p[1], 4, 4); });
    });
    paint('barrel', function (c) {
      c.clearRect(0, 0, S, S);
      for (var i = 0; i < 12; i++) { c.fillStyle = i % 2 ? 'rgba(40,18,6,0.24)' : 'rgba(255,220,170,0.1)'; c.fillRect(i * 10.67, 0, 10.67, S); c.fillStyle = 'rgba(30,12,4,0.5)'; c.fillRect(i * 10.67, 0, 1.2, S); }
      [10, 34, 86, 110].forEach(function (y) { c.fillStyle = '#3a3e4c'; c.fillRect(0, y, S, 9); c.fillStyle = 'rgba(255,255,255,0.25)'; c.fillRect(0, y + 1, S, 2); });
    });
    paint('logs', function (c) {
      fill(c, '#3a2214');
      for (var j = 0; j < 4; j++) for (var i = 0; i < 5; i++) {
        var x = i * 27 + (j % 2 ? 13 : 0), y = 16 + j * 32; disc(c, x, y, 14.6, '#7a5232'); disc(c, x, y, 12, '#d8a868'); disc(c, x, y, 8, '#c89252'); disc(c, x, y, 4, '#d8a868');
        c.strokeStyle = 'rgba(90,54,28,0.7)'; c.lineWidth = 1; line(c, x, y, x + 10, y - 5);
      }
    });
    paint('door', function (c) {
      c.clearRect(0, 0, S, S);
      for (var i = 0; i < 5; i++) { c.fillStyle = i % 2 ? 'rgba(0,0,0,0.16)' : 'rgba(255,255,255,0.1)'; c.fillRect(i * 25.6, 0, 25.6, S); c.fillStyle = 'rgba(0,0,0,0.5)'; c.fillRect(i * 25.6, 0, 1.6, S); }
      [22, 96].forEach(function (y) { c.fillStyle = '#23242e'; c.fillRect(0, y, 96, 9); c.beginPath(); c.arc(96, y + 4.5, 9, 0, TAU); c.fill(); for (var k = 0; k < 6; k++) disc(c, 8 + k * 16, y + 4.5, 2, '#8a8e9c'); });
      c.strokeStyle = BRASS; c.lineWidth = 4; c.beginPath(); c.arc(104, 66, 9, 0, TAU); c.stroke(); disc(c, 104, 57, 4, BRASS);
    });
    paint('shutter', function (c) {
      c.clearRect(0, 0, S, S); c.strokeStyle = 'rgba(0,0,0,0.4)'; c.lineWidth = 8; c.strokeRect(4, 4, 120, 120);
      for (var i = 0; i < 9; i++) { c.fillStyle = 'rgba(0,0,0,0.28)'; c.fillRect(12, 12 + i * 12, 104, 4); c.fillStyle = 'rgba(255,255,255,0.2)'; c.fillRect(12, 16 + i * 12, 104, 2); }
      c.fillStyle = 'rgba(255,240,200,0.75)'; c.beginPath(); c.arc(56, 62, 9, 0, TAU); c.arc(72, 62, 9, 0, TAU); c.moveTo(47, 66); c.lineTo(64, 84); c.lineTo(81, 66); c.fill();
    });
    paint('awning', function (c) { c.clearRect(0, 0, S, S); c.fillStyle = 'rgba(248,242,226,0.96)'; for (var i = 0; i < 4; i++) c.fillRect(i * 32 + 16, 0, 16, S); });
    paint('twist', function (c) {
      c.clearRect(0, 0, S, S); c.strokeStyle = 'rgba(150,120,90,0.55)'; c.lineWidth = 7;
      for (var i = -2; i < 10; i++) line(c, 0, i * 16 + 22, 128, i * 16 - 10);
    });
    paint('scales', function (c) {
      c.clearRect(0, 0, S, S);
      for (var j = 0; j < 9; j++) for (var i = 0; i < 9; i++) {
        c.fillStyle = (i + j) % 3 ? 'rgba(0,0,0,0.16)' : 'rgba(255,255,255,0.16)'; c.strokeStyle = 'rgba(10,20,20,0.4)'; c.lineWidth = 1.2;
        c.beginPath(); c.arc(i * 16 + (j % 2 ? 8 : 0), j * 16, 9, 0, Math.PI); c.fill(); c.stroke();
      }
    });
    paint('scroll', function (c) {
      c.clearRect(0, 0, S, S); c.strokeStyle = 'rgba(90,50,10,0.75)'; c.lineWidth = 5; c.lineCap = 'round';
      for (var i = 0; i < 4; i++) {
        var y = 16 + i * 32, s = i % 2 ? 1 : -1;
        c.beginPath(); c.moveTo(64, y - 16); c.bezierCurveTo(64 + s * 60, y - 14, 64 + s * 54, y + 16, 64 + s * 24, y + 6); c.stroke();
        c.beginPath(); c.arc(64 + s * 26, y, 7, 0, 4.6); c.stroke(); disc(c, 64 - s * 26, y, 7, 'rgba(255,248,210,0.7)');
      }
    });
    paint('millstone', function (c) {
      c.clearRect(0, 0, S, S); c.strokeStyle = 'rgba(60,56,60,0.6)'; c.lineWidth = 3;
      for (var i = 0; i < 16; i++) line(c, 64, 64, 64 + Math.cos(i / 16 * TAU) * 90, 64 + Math.sin(i / 16 * TAU) * 90);
    });

    // --------------------------------------------------------- roofs
    function tiles(seed, cover) {
      return function (c) {
        var r = dice(seed), rows = 10, h = S / rows;
        c.clearRect(0, 0, S, S);
        for (var j = 0; j < rows; j++) for (var i = -1; i < 10; i++) {
          var x = i * 14.2 + (j % 2 ? 7.1 : 0), y = j * h, k = r();
          c.fillStyle = k < 0.35 ? 'rgba(255,190,150,0.2)' : k < 0.7 ? 'rgba(40,6,10,0.15)' : 'rgba(255,255,255,0.04)';
          c.beginPath(); c.moveTo(x, y); c.lineTo(x + 14.2, y); c.lineTo(x + 14.2, y + h * 0.7); c.arc(x + 7.1, y + h * 0.7, 7.1, 0, Math.PI); c.closePath(); c.fill();
          c.strokeStyle = 'rgba(40,8,12,0.5)'; c.lineWidth = 1.5; c.beginPath(); c.arc(x + 7.1, y + h * 0.7, 7.1, 0, Math.PI); c.stroke();
        }
        c.fillStyle = 'rgba(224,234,250,0.97)';     // snow: thick at the ridge, slipping
        c.beginPath(); c.moveTo(0, 0); c.lineTo(S, 0); c.lineTo(S, cover);
        for (i = 8; i >= 0; i--) { var dx = i * 16; c.quadraticCurveTo(dx + 8, cover + 8 + r() * 18, dx, cover - 4 + r() * 10); }
        c.closePath(); c.fill();
        for (i = 0; i < 9; i++) { c.beginPath(); c.ellipse(r() * S, cover + 14 + r() * (104 - cover), 5 + r() * 14, 2.6 + r() * 4, 0, 0, TAU); c.fill(); }
        c.fillStyle = 'rgba(224,234,250,0.95)'; c.fillRect(0, 122, S, 6);
      };
    }
    paint('tiles', tiles(5, 50));
    paint('tiles2', tiles(11, 34));
    paint('tiles_flat', function (c) { c.save(); c.translate(0, S); c.rotate(-Math.PI / 2); tiles(7, 40)(c); c.restore(); });

    // ------------------------------------------------------- windows
    function pane(c, back) {
      var g = c.createLinearGradient(0, 0, 0, S);
      g.addColorStop(0, back ? '#3a5288' : '#ffe9a4'); g.addColorStop(0.55, back ? '#2a3c6c' : '#ffc45a'); g.addColorStop(1, back ? '#1c2a52' : '#ff9630');
      fill(c, g);
    }
    function leads(c, dark) {
      c.strokeStyle = dark ? 'rgba(10,16,40,0.75)' : 'rgba(92,44,14,0.62)'; c.lineWidth = 1.8;
      for (var i = -8; i < 17; i++) { line(c, i * 16, 0, i * 16 + 128, 128); line(c, i * 16 + 128, 0, i * 16, 128); }
      c.fillStyle = dark ? '#c8bca4' : '#6a3a1c'; c.fillRect(60, 0, 8, S); c.fillRect(0, 48, S, 7);
      c.strokeStyle = dark ? '#c8bca4' : '#6a3a1c'; c.lineWidth = 8; c.strokeRect(2, 2, 124, 124);
    }
    paint('pane', function (c) { pane(c); leads(c); });
    paint('pane_cat', function (c) {
      pane(c); c.fillStyle = 'rgba(40,16,10,0.88)';
      c.beginPath(); c.ellipse(34, 104, 15, 20, 0, 0, TAU); c.fill(); disc(c, 34, 76, 11, 'rgba(40,16,10,0.88)');
      c.beginPath(); c.moveTo(24, 72); c.lineTo(25, 58); c.lineTo(33, 67); c.lineTo(36, 67); c.lineTo(43, 58); c.lineTo(44, 72); c.fill();
      c.strokeStyle = 'rgba(40,16,10,0.88)'; c.lineWidth = 5; c.beginPath(); c.moveTo(46, 114); c.quadraticCurveTo(62, 116, 58, 98); c.stroke(); leads(c);
    });
    paint('pane_man', function (c) {
      pane(c); c.fillStyle = 'rgba(60,24,14,0.72)';
      disc(c, 90, 58, 12, 'rgba(60,24,14,0.72)'); c.beginPath(); c.moveTo(66, 128); c.lineTo(72, 82); c.quadraticCurveTo(90, 66, 108, 82); c.lineTo(114, 128); c.fill();
      c.fillRect(28, 96, 42, 5); c.beginPath(); c.arc(38, 84, 9, 0, TAU); c.fill(); c.fillRect(35.6, 66, 5, 12); disc(c, 38, 86, 5.6, 'rgba(120,255,160,0.9)');
      c.strokeStyle = 'rgba(60,24,14,0.72)'; c.lineWidth = 7; line(c, 76, 88, 46, 84); leads(c);
    });
    paint('frost', function (c) {
      pane(c, true); var r = dice(19); c.strokeStyle = 'rgba(214,232,255,0.6)'; c.lineWidth = 1.3;
      for (var i = 0; i < 12; i++) {
        var x = r() < 0.5 ? r() * 40 : 88 + r() * 40, y = 128, a = -Math.PI / 2 + (r() - 0.5);
        for (var k = 0; k < 7; k++) { var nx = x + Math.cos(a) * 9, ny = y + Math.sin(a) * 9; line(c, x, y, nx, ny); line(c, nx, ny, nx + Math.cos(a - 0.8) * 6, ny + Math.sin(a - 0.8) * 6); line(c, nx, ny, nx + Math.cos(a + 0.8) * 6, ny + Math.sin(a + 0.8) * 6); x = nx; y = ny; a += (r() - 0.5) * 0.5; }
      }
      leads(c, true);
    });
    paint('lancet', function (c) {
      fill(c, '#7a6e74');
      c.save(); c.beginPath(); c.moveTo(8, 128); c.lineTo(8, 40); c.quadraticCurveTo(12, 12, 64, 2); c.quadraticCurveTo(116, 12, 120, 40); c.lineTo(120, 128); c.closePath(); c.clip();
      pane(c);
      ['#e8483a', '#3a8ae8', '#48c878', '#f0c030'].forEach(function (s, i) { c.globalAlpha = 0.55; c.fillStyle = s; c.fillRect(i % 2 ? 70 : 14, 46 + (i >> 1) * 40, 44, 14); c.globalAlpha = 1; });
      disc(c, 64, 28, 13, '#e8a020'); star(c, 64, 28, 11, '#fff0b0', 6, 0.5);
      c.strokeStyle = 'rgba(92,44,14,0.55)'; c.lineWidth = 1.4; for (var i = 0; i < 9; i++) { line(c, 0, 44 + i * 10, 128, 44 + i * 10); line(c, 8 + i * 14, 40, 8 + i * 14, 128); }
      c.restore(); c.strokeStyle = '#5a5058'; c.lineWidth = 6; line(c, 64, 40, 64, 128); c.beginPath(); c.moveTo(8, 128); c.lineTo(8, 40); c.quadraticCurveTo(12, 12, 64, 2); c.quadraticCurveTo(116, 12, 120, 40); c.lineTo(120, 128); c.stroke();
    });
    function town(seed) {
      return function (c) {
        c.clearRect(0, 0, S, S); var r = dice(seed);
        for (var j = 0; j < 4; j++) for (var i = 0; i < 5; i++) {
          if (r() < 0.42) continue;
          c.fillStyle = ['#ffd27a', '#ffb648', '#ffe8a8', '#ff9a3a'][(r() * 4) | 0]; c.fillRect(8 + i * 24, 10 + j * 30, 11, 16);
          c.fillStyle = 'rgba(70,34,14,0.8)'; c.fillRect(13 + i * 24, 10 + j * 30, 1.6, 16); c.fillRect(8 + i * 24, 17 + j * 30, 11, 1.6);
        }
      };
    }
    paint('town', town(3)); paint('town2', town(8));

    // --------------------------------------------------------- light
    function glow(name, a, b) {
      paint(name, function (c) {
        c.clearRect(0, 0, S, S); var g = c.createRadialGradient(64, 64, 2, 64, 64, 63);
        g.addColorStop(0, a + '0.62)'); g.addColorStop(0.35, a + '0.36)'); g.addColorStop(0.7, b + '0.13)'); g.addColorStop(1, b + '0)');
        c.fillStyle = g; c.fillRect(0, 0, S, S);
      });
    }
    glow('glow', 'rgba(255,196,96,', 'rgba(255,150,60,'); glow('fireglow', 'rgba(255,140,50,', 'rgba(255,80,30,');
    glow('glow_green', 'rgba(70,255,150,', 'rgba(30,190,110,'); glow('glow_blue', 'rgba(90,180,255,', 'rgba(50,110,255,');
    glow('glow_violet', 'rgba(200,110,255,', 'rgba(140,60,230,');

    // ---------------------------------------------------- house signs
    function sign(name, fn) { paint(name, function (c) { fill(c, '#f4e6c2'); c.strokeStyle = '#b8863a'; c.lineWidth = 6; c.strokeRect(4, 4, 120, 120); fn(c); }); }
    sign('key', function (c) { c.strokeStyle = '#c8902a'; c.lineWidth = 9; c.beginPath(); c.arc(64, 34, 16, 0, TAU); c.stroke(); line(c, 64, 50, 64, 108); line(c, 64, 92, 82, 92); line(c, 64, 106, 78, 106); });
    sign('frog', function (c) {
      c.fillStyle = '#3aa84a'; c.beginPath(); c.ellipse(64, 78, 32, 24, 0, 0, TAU); c.fill(); c.beginPath(); c.ellipse(64, 52, 24, 17, 0, 0, TAU); c.fill();
      disc(c, 48, 38, 9, '#3aa84a'); disc(c, 80, 38, 9, '#3aa84a'); disc(c, 48, 37, 5, '#fff'); disc(c, 80, 37, 5, '#fff'); disc(c, 48, 37, 2.6, '#111'); disc(c, 80, 37, 2.6, '#111');
      c.strokeStyle = '#1e6a2a'; c.lineWidth = 3; c.beginPath(); c.arc(64, 50, 13, 0.3, 2.84); c.stroke(); star(c, 64, 21, 10, GOLD, 5, 0.6);
    });
    sign('swan', function (c) {
      c.fillStyle = '#5a9ad8'; c.fillRect(8, 84, 112, 32); c.fillStyle = '#fff'; c.strokeStyle = '#8a8aa0'; c.lineWidth = 2; c.beginPath(); c.ellipse(70, 78, 34, 17, -0.1, 0, TAU); c.fill(); c.stroke();
      c.strokeStyle = '#fff'; c.lineWidth = 11; c.lineCap = 'round'; c.beginPath(); c.moveTo(42, 76); c.bezierCurveTo(22, 56, 50, 46, 38, 30); c.stroke(); c.fillStyle = '#f08a2a'; c.beginPath(); c.moveTo(34, 24); c.lineTo(18, 31); c.lineTo(35, 35); c.fill(); disc(c, 38, 27, 2, '#111');
    });
    sign('hearts', function (c) { [[40, 40, '#d83a4a'], [88, 40, '#d83a4a'], [64, 82, '#f0a020']].forEach(function (h) { c.fillStyle = h[2]; c.beginPath(); c.moveTo(h[0], h[1] + 24); c.bezierCurveTo(h[0] - 36, h[1] - 6, h[0] - 12, h[1] - 28, h[0], h[1] - 8); c.bezierCurveTo(h[0] + 12, h[1] - 28, h[0] + 36, h[1] - 6, h[0], h[1] + 24); c.fill(); }); });
    sign('moon', function (c) { c.fillStyle = '#24386a'; c.fillRect(8, 8, 112, 112); disc(c, 60, 64, 34, '#f4e6a0'); disc(c, 74, 56, 29, '#24386a'); star(c, 88, 40, 9, '#fff4c0'); star(c, 96, 84, 6, '#fff4c0'); star(c, 74, 98, 5, '#fff4c0'); });
    sign('lute', function (c) { c.save(); c.translate(64, 66); c.rotate(0.6); c.fillStyle = '#a85a24'; c.beginPath(); c.ellipse(0, 20, 21, 27, 0, 0, TAU); c.fill(); c.fillStyle = '#5a3018'; c.fillRect(-5, -44, 10, 42); disc(c, 0, 14, 8, '#3a1a0c'); c.strokeStyle = '#f4e6c2'; c.lineWidth = 1.4; for (var i = -1; i < 2; i++) line(c, i * 2.6, -40, i * 3, 38); c.fillRect(-10, -52, 20, 9); c.restore(); });
    sign('ship', function (c) { c.fillStyle = '#4a8ac8'; c.fillRect(8, 90, 112, 28); c.fillStyle = '#8a4a24'; c.beginPath(); c.moveTo(22, 78); c.lineTo(106, 78); c.lineTo(92, 100); c.lineTo(36, 100); c.fill(); c.fillStyle = '#5a3018'; c.fillRect(61, 20, 5, 60); c.fillStyle = '#fff'; c.beginPath(); c.moveTo(68, 24); c.quadraticCurveTo(104, 44, 68, 74); c.fill(); c.beginPath(); c.moveTo(58, 30); c.quadraticCurveTo(28, 48, 58, 74); c.fill(); });
    sign('owl', function (c) { c.fillStyle = '#8a5a34'; c.beginPath(); c.ellipse(64, 72, 29, 38, 0, 0, TAU); c.fill(); c.beginPath(); c.moveTo(38, 48); c.lineTo(34, 22); c.lineTo(54, 38); c.moveTo(90, 48); c.lineTo(94, 22); c.lineTo(74, 38); c.fill(); disc(c, 52, 54, 13, '#f4e6c2'); disc(c, 76, 54, 13, '#f4e6c2'); disc(c, 52, 54, 6, '#1a1008'); disc(c, 76, 54, 6, '#1a1008'); c.fillStyle = '#f0a020'; c.beginPath(); c.moveTo(58, 62); c.lineTo(70, 62); c.lineTo(64, 74); c.fill(); c.fillStyle = '#d8b080'; for (var i = 0; i < 9; i++) c.fillRect(48 + (i % 3) * 12, 80 + ((i / 3) | 0) * 9, 8, 4); });
    sign('star', function (c) { c.fillStyle = '#24386a'; c.fillRect(8, 8, 112, 112); star(c, 64, 64, 48, GOLD, 8, 0.45); star(c, 64, 64, 20, '#fff4c0', 8, 0.5); });
    sign('sun', function (c) { star(c, 64, 64, 54, '#f0a020', 16, 0.62); disc(c, 64, 64, 28, '#ffd24a'); c.strokeStyle = '#a85a10'; c.lineWidth = 3; c.beginPath(); c.arc(64, 68, 12, 0.4, 2.7); c.stroke(); disc(c, 54, 58, 3, '#a85a10'); disc(c, 74, 58, 3, '#a85a10'); });
    sign('suns', function (c) {
      c.fillStyle = '#4a86c8'; c.fillRect(8, 8, 112, 112);
      [[42, 52], [86, 78]].forEach(function (p, i) { star(c, p[0], p[1], 32, i ? '#f08a20' : GOLD, 14, 0.62); disc(c, p[0], p[1], 17, '#ffe07a'); c.strokeStyle = '#a85a10'; c.lineWidth = 2.4; c.beginPath(); c.arc(p[0], p[1] + 2, 7, 0.4, 2.7); c.stroke(); disc(c, p[0] - 6, p[1] - 4, 2, '#a85a10'); disc(c, p[0] + 6, p[1] - 4, 2, '#a85a10'); });
    });
    sign('unicorn', function (c) { c.fillStyle = '#fff'; c.strokeStyle = '#7a6a7a'; c.lineWidth = 2.5; c.beginPath(); c.moveTo(34, 114); c.quadraticCurveTo(40, 64, 60, 46); c.lineTo(66, 32); c.lineTo(76, 46); c.quadraticCurveTo(98, 60, 102, 78); c.lineTo(90, 86); c.lineTo(74, 78); c.quadraticCurveTo(80, 100, 88, 114); c.closePath(); c.fill(); c.stroke(); c.strokeStyle = '#d8a030'; c.lineWidth = 5; line(c, 78, 46, 102, 14); disc(c, 82, 58, 2.6, '#222'); c.fillStyle = '#d86a9a'; c.beginPath(); c.moveTo(60, 44); c.quadraticCurveTo(28, 60, 32, 112); c.quadraticCurveTo(48, 80, 62, 60); c.fill(); });
    sign('ingot', function (c) { c.fillStyle = '#d8a020'; c.beginPath(); c.moveTo(30, 88); c.lineTo(40, 52); c.lineTo(88, 52); c.lineTo(98, 88); c.fill(); c.fillStyle = '#ffe07a'; c.fillRect(42, 44, 44, 10); star(c, 98, 34, 11, '#fff', 4, 0.2); star(c, 28, 40, 7, '#fff', 4, 0.2); });
    sign('retort', function (c) { c.strokeStyle = '#3a6a8a'; c.lineWidth = 4; c.fillStyle = 'rgba(80,220,150,0.8)'; c.beginPath(); c.arc(52, 76, 26, 0, TAU); c.fill(); c.stroke(); c.beginPath(); c.moveTo(56, 50); c.quadraticCurveTo(70, 26, 106, 62); c.stroke(); c.beginPath(); c.moveTo(40, 54); c.quadraticCurveTo(64, 10, 112, 56); c.stroke(); disc(c, 46, 70, 4, '#fff'); disc(c, 58, 82, 3, '#fff'); disc(c, 48, 88, 2.4, '#fff'); });
    sign('cup', function (c) { c.fillStyle = '#5a3018'; c.fillRect(32, 58, 52, 44); c.strokeStyle = '#5a3018'; c.lineWidth = 8; c.beginPath(); c.arc(86, 78, 13, -1.4, 1.4); c.stroke(); c.fillStyle = '#2a120a'; c.fillRect(36, 58, 44, 8); c.strokeStyle = '#9a8a7a'; c.lineWidth = 4; for (var i = 0; i < 3; i++) { c.beginPath(); c.moveTo(42 + i * 14, 50); c.bezierCurveTo(34 + i * 14, 40, 52 + i * 14, 34, 42 + i * 14, 20); c.stroke(); } });
    sign('hand', function (c) { c.fillStyle = CLAY; round(c, 38, 54, 54, 56, 14); c.fill(); for (var i = 0; i < 4; i++) { round(c, 38 + i * 14, 20 + (i === 0 || i === 3 ? 9 : 0), 12, 48, 6); c.fill(); } c.save(); c.translate(34, 82); c.rotate(-0.7); round(c, -8, -26, 13, 36, 6); c.fill(); c.restore(); glyph(c, 65, 82, 15, '#5a2a18', 4); });
    sign('mask', function (c) { c.fillStyle = '#fff'; c.strokeStyle = '#7a1a30'; c.lineWidth = 3; c.beginPath(); c.moveTo(28, 26); c.quadraticCurveTo(64, 14, 100, 26); c.quadraticCurveTo(102, 92, 64, 112); c.quadraticCurveTo(26, 92, 28, 26); c.fill(); c.stroke(); c.fillStyle = '#7a1a30'; c.beginPath(); c.ellipse(48, 54, 9, 6, 0.2, 0, TAU); c.ellipse(80, 54, 9, 6, -0.2, 0, TAU); c.fill(); c.lineWidth = 5; c.beginPath(); c.arc(64, 72, 19, 0.3, 2.84); c.stroke(); disc(c, 40, 72, 6, '#f08a9a'); disc(c, 88, 72, 6, '#f08a9a'); });
    paint('glyph', function (c) { c.clearRect(0, 0, S, S); glyph(c, 64, 66, 46, 'rgba(74,34,20,0.92)', 10); });
    paint('glyph_gold', function (c) { c.clearRect(0, 0, S, S); glyph(c, 64, 66, 44, GOLD, 10); });

    // ------------------------------------------------------- shelves
    function shelves(c, back, n) { fill(c, back); c.fillStyle = '#4c2f20'; for (var i = 0; i <= n; i++) c.fillRect(0, i * (S / n) - 4, S, 7); c.fillRect(0, 0, 5, S); c.fillRect(123, 0, 5, S); }
    paint('books', function (c) {
      shelves(c, '#2a1810', 4); var r = dice(1), cols = ['#a83a2a', '#2a5a8a', '#3a7a4a', '#c8963a', '#6a3a7a', '#8a5a34', '#2a7a7a', '#d8c8a0'];
      for (var j = 0; j < 4; j++) { var x = 6; while (x < 118) { var w = 5 + r() * 7, h = 17 + r() * 9; c.fillStyle = cols[(r() * 8) | 0]; c.fillRect(x, j * 32 + 28 - h, w, h); c.fillStyle = 'rgba(255,220,120,0.75)'; c.fillRect(x, j * 32 + 32 - h, w, 1.6); c.fillRect(x, j * 32 + 22, w, 1.4); x += w + (r() < 0.1 ? 8 : 0.8); } }
    });
    paint('scrolls', function (c) { shelves(c, '#2a1810', 4); var r = dice(14); for (var j = 0; j < 4; j++) for (var i = 0; i < 9; i++) for (var k = 0; k < 2; k++) { if (r() < 0.14) continue; var x = 14 + i * 12.4 + (k ? 6 : 0), y = j * 32 + 22 - k * 9; disc(c, x, y, 5.4, ['#f0e2c0', '#e0cc9c', '#f4ead4'][(r() * 3) | 0]); disc(c, x, y, 2, '#8a6a44'); if (r() < 0.2) disc(c, x, y, 3, '#b8303a'); } });
    paint('jars', function (c) {
      shelves(c, '#3a2a1c', 3); var r = dice(23), cols = ['#c8543a', '#6aa84a', '#e8c040', '#4a8ac8', '#a86ac8', '#e8dcc0', '#d8843a'];
      for (var j = 0; j < 3; j++) for (var i = 0; i < 6; i++) { var x = 8 + i * 19.4, y = j * 42.7 + 12, cc = cols[(r() * 7) | 0]; c.fillStyle = 'rgba(220,240,250,0.8)'; round(c, x, y, 15, 26, 4); c.fill(); c.fillStyle = cc; round(c, x + 1.6, y + 8, 12, 16.6, 3); c.fill(); c.fillStyle = '#8a5a34'; c.fillRect(x + 2, y - 4, 11, 6); c.fillStyle = '#f8f0dc'; c.fillRect(x + 3, y + 12, 9, 7); c.fillStyle = '#5a3a24'; c.fillRect(x + 4, y + 14, 7, 1); c.fillRect(x + 4, y + 16, 5, 1); }
    });
    paint('flasks', function (c) {
      shelves(c, '#1c2438', 3); var r = dice(29), cols = ['#ff4a5a', '#4aff8a', '#4a9aff', '#ffb040', '#c86aff', '#ffef5a', '#4affe8'];
      for (var j = 0; j < 3; j++) for (var i = 0; i < 5; i++) { var x = 18 + i * 23, y = j * 42.7 + 28, cc = cols[(r() * 7) | 0]; c.strokeStyle = 'rgba(230,245,255,0.85)'; c.lineWidth = 1.6; disc(c, x, y, 9, 'rgba(220,240,255,0.35)'); c.save(); c.beginPath(); c.arc(x, y, 8, 0, TAU); c.clip(); c.fillStyle = cc; c.fillRect(x - 9, y - 1, 18, 12); c.restore(); c.beginPath(); c.arc(x, y, 9, 0, TAU); c.stroke(); c.strokeRect(x - 2.6, y - 19, 5.2, 11); c.fillStyle = '#c89a5a'; c.fillRect(x - 3, y - 22, 6, 4); disc(c, x - 3, y + 3, 1.6, '#fff'); }
    });
    paint('glass', function (c) {
      shelves(c, '#4a3020', 3); var cols = ['#ff5a6a', '#5affa0', '#5ab0ff', '#ffc050', '#d080ff', '#ffffff'], r = dice(31);
      for (var j = 0; j < 3; j++) for (var i = 0; i < 6; i++) { var x = 14 + i * 20, y = j * 42.7 + 27, cc = cols[(i + j * 2) % 6]; c.globalAlpha = 0.85; if ((i + j) % 3 === 0) { disc(c, x, y, 9, cc); disc(c, x - 3, y - 3, 2.6, '#fff'); } else if ((i + j) % 3 === 1) { c.fillStyle = cc; c.beginPath(); c.moveTo(x - 8, y - 14); c.lineTo(x + 8, y - 14); c.quadraticCurveTo(x + 6, y, x + 1.6, y + 1); c.lineTo(x + 1.6, y + 8); c.lineTo(x + 7, y + 10); c.lineTo(x - 7, y + 10); c.lineTo(x - 1.6, y + 8); c.lineTo(x - 1.6, y + 1); c.quadraticCurveTo(x - 6, y, x - 8, y - 14); c.fill(); } else { c.fillStyle = cc; c.beginPath(); c.ellipse(x, y + 3, 7, 9, 0, 0, TAU); c.fill(); c.fillRect(x - 2, y - 16, 4, 12); } c.globalAlpha = 1; }
      void r;
    });
    paint('drawers', function (c) { fill(c, '#5a3a22'); for (var j = 0; j < 6; j++) for (var i = 0; i < 5; i++) { var x = i * 25.6, y = j * 21.3; c.fillStyle = (i + j) % 2 ? '#9a6a3e' : '#8a5c34'; c.fillRect(x + 1.6, y + 1.6, 22.4, 18); c.fillStyle = '#f0e4c4'; c.fillRect(x + 6, y + 4, 13.6, 5.6); c.fillStyle = '#5a3a24'; c.fillRect(x + 8, y + 6, 9, 1); disc(c, x + 12.8, y + 14, 2.2, GOLD); } });
    paint('clocks', function (c) {
      fill(c, '#8a5c34'); var r = dice(41);
      for (var j = 0; j < 3; j++) for (var i = 0; i < 3; i++) { var x = 22 + i * 42, y = 22 + j * 42, q = 13 + ((i * 2 + j) % 3) * 3; disc(c, x, y, q + 3, ['#4c2f20', '#d8a83a', '#7a2a3a'][(i + j) % 3]); disc(c, x, y, q, '#f8f0dc'); c.strokeStyle = INK; c.lineWidth = 1.4; for (var k = 0; k < 12; k++) line(c, x + Math.cos(k / 12 * TAU) * (q - 3), y + Math.sin(k / 12 * TAU) * (q - 3), x + Math.cos(k / 12 * TAU) * (q - 1), y + Math.sin(k / 12 * TAU) * (q - 1)); c.lineWidth = 2; var a = r() * TAU, b = r() * TAU; line(c, x, y, x + Math.cos(a) * q * 0.7, y + Math.sin(a) * q * 0.7); line(c, x, y, x + Math.cos(b) * q * 0.45, y + Math.sin(b) * q * 0.45); }
    });
    paint('mugs', function (c) { shelves(c, '#4a3020', 3); for (var j = 0; j < 3; j++) for (var i = 0; i < 5; i++) { var x = 12 + i * 23, y = j * 42.7 + 16, k = (i + j * 2) % 4; c.fillStyle = ['#b8bcc8', '#c87840', '#8aa8c8', '#d8c8a0'][k]; c.fillRect(x, y, 13, 20); c.strokeStyle = c.fillStyle; c.lineWidth = 3; c.beginPath(); c.arc(x + 14, y + 10, 5, -1.4, 1.4); c.stroke(); c.fillStyle = 'rgba(255,255,255,0.35)'; c.fillRect(x + 2, y + 2, 2.4, 16); } });
    paint('masks', function (c) { fill(c, '#7a5232'); [['#f4e6c2', 32, 36, 1], ['#d8544a', 94, 34, -1], ['#6ab88a', 34, 94, -1], ['#8a6ac8', 94, 94, 1]].forEach(function (m) { c.fillStyle = m[0]; c.beginPath(); c.ellipse(m[1], m[2], 21, 26, 0, 0, TAU); c.fill(); disc(c, m[1] - 8, m[2] - 5, 3.6, INK); disc(c, m[1] + 8, m[2] - 5, 3.6, INK); c.strokeStyle = INK; c.lineWidth = 3; c.beginPath(); if (m[3] > 0) c.arc(m[1], m[2] + 6, 9, 0.3, 2.84); else c.arc(m[1], m[2] + 17, 9, 3.5, 5.9); c.stroke(); c.fillStyle = m[0]; c.fillRect(m[1] - 2, m[2] - 2, 4, 9); c.fillStyle = 'rgba(0,0,0,0.2)'; c.fillRect(m[1] - 2, m[2] + 5, 4, 3); }); });
    paint('arms', function (c) {
      fill(c, '#5a3a24'); c.strokeStyle = '#c8ccd8'; c.lineCap = 'round';
      for (var i = 0; i < 5; i++) { c.lineWidth = 4; c.strokeStyle = '#a87848'; line(c, 16 + i * 24, 120, 16 + i * 24, 30); c.fillStyle = '#c8ccd8'; c.beginPath(); c.moveTo(16 + i * 24, 6); c.lineTo(23 + i * 24, 30); c.lineTo(9 + i * 24, 30); c.fill(); if (i % 2) { c.fillRect(16 + i * 24, 32, 11, 13); } }
      c.fillStyle = '#4c2f20'; c.fillRect(0, 56, S, 8); c.fillRect(0, 104, S, 8);
    });
    paint('candles', function (c) { fill(c, '#5a3420'); for (var i = 0; i < 9; i++) { var x = 8 + i * 13.4, h = 40 + (i * 37 % 44); c.fillStyle = ['#f8f0dc', '#e8d090', '#d85a4a', '#f4e6c2'][i % 4]; c.fillRect(x, 116 - h, 9, h); c.fillStyle = '#ffd24a'; c.beginPath(); c.ellipse(x + 4.5, 108 - h, 3, 7, 0, 0, TAU); c.fill(); c.fillStyle = '#fff'; c.beginPath(); c.ellipse(x + 4.5, 110 - h, 1.4, 3.6, 0, 0, TAU); c.fill(); } c.fillStyle = '#3a2214'; c.fillRect(0, 116, S, 12); });
    paint('ginger', function (c) {
      fill(c, '#f0dcb4'); var g = '#a85a28', w = '#fff8ec';
      function man(x, y, s) { c.fillStyle = g; disc(c, x, y - 11 * s, 6 * s, g); c.fillStyle = g; round(c, x - 5 * s, y - 6 * s, 10 * s, 16 * s, 3 * s); c.fill(); c.fillRect(x - 12 * s, y - 4 * s, 24 * s, 5 * s); c.fillRect(x - 6 * s, y + 7 * s, 4.6 * s, 11 * s); c.fillRect(x + 1.4 * s, y + 7 * s, 4.6 * s, 11 * s); disc(c, x, y - 1 * s, 1.4 * s, w); disc(c, x, y + 4 * s, 1.4 * s, w); disc(c, x - 2 * s, y - 12 * s, 1 * s, w); disc(c, x + 2 * s, y - 12 * s, 1 * s, w); }
      man(24, 30, 1.1); man(64, 30, 1.1); man(104, 30, 1.1);
      [[30, 90], [96, 90]].forEach(function (p, i) { c.fillStyle = i ? '#c8384a' : g; c.beginPath(); c.moveTo(p[0], p[1] + 24); c.bezierCurveTo(p[0] - 36, p[1] - 6, p[0] - 12, p[1] - 28, p[0], p[1] - 8); c.bezierCurveTo(p[0] + 12, p[1] - 28, p[0] + 36, p[1] - 6, p[0], p[1] + 24); c.fill(); c.strokeStyle = w; c.lineWidth = 2; c.stroke(); });
      star(c, 63, 88, 14, g, 6, 0.55); star(c, 63, 88, 6, w, 6, 0.5);
    });
    paint('toys', function (c) {
      fill(c, '#e8d0a0'); [['#c83a4a', 22], ['#3a7ac8', 64], ['#3aa05a', 106]].forEach(function (d) { c.fillStyle = d[0]; c.beginPath(); c.moveTo(d[1] - 14, 116); c.lineTo(d[1] - 6, 78); c.lineTo(d[1] + 6, 78); c.lineTo(d[1] + 14, 116); c.fill(); disc(c, d[1], 68, 9, '#e8b890'); c.fillStyle = d[0]; c.beginPath(); c.moveTo(d[1] - 10, 63); c.lineTo(d[1], 42); c.lineTo(d[1] + 10, 63); c.fill(); c.strokeStyle = '#4c2f20'; c.lineWidth = 1; line(c, d[1] - 12, 90, d[1] - 16, 8); line(c, d[1] + 12, 90, d[1] + 16, 8); c.lineWidth = 4; line(c, d[1] - 18, 8, d[1] + 18, 8); });
    });
    paint('shop', function (c) { shelves(c, '#6a4428', 3); var cols = ['#d8543a', '#e8b040', '#4a9a5a', '#5a8ac8', '#d88ab0']; for (var j = 0; j < 3; j++) for (var i = 0; i < 5; i++) { c.fillStyle = cols[(i * 2 + j) % 5]; if ((i + j) % 2) c.fillRect(10 + i * 23, j * 42.7 + 14, 16, 22); else disc(c, 18 + i * 23, j * 42.7 + 27, 9, cols[(i * 2 + j) % 5]); } });

    // ---------------------------------------------- pictures and jokes
    function paper(c, s) { fill(c, s || '#f0e4c4'); c.fillStyle = 'rgba(140,96,48,0.16)'; for (var i = 0; i < 9; i++) c.fillRect((i * 41) % 120, (i * 67) % 120, 10 + i * 2, 6); c.strokeStyle = 'rgba(110,70,30,0.5)'; c.lineWidth = 3; c.strokeRect(2, 2, 124, 124); }
    paint('notice', function (c) { paper(c, '#efe2bf'); text(c, 'NOTICE', 64, 24, 20, '#8a1a24'); text(c, 'WALK.', 64, 54, 25); text(c, 'DO NOT RUN.', 64, 74, 15.5); text(c, 'It means well.', 64, 92, 13, '#5a3a24', 'italic'); glyph(c, 64, 110, 10, '#8a4a2a', 2.6); });
    paint('hours', function (c) { paper(c); text(c, 'HOURS', 64, 26, 20, '#8a1a24'); text(c, 'All of them.', 64, 50, 17); text(c, 'Mended while you', 64, 74, 13); text(c, 'wait (centuries', 64, 90, 13); text(c, 'may vary)', 64, 106, 13); });
    paint('days', function (c) { fill(c, '#26343a'); c.strokeStyle = OAK; c.lineWidth = 8; c.strokeRect(3, 3, 122, 122); text(c, 'DAYS SINCE THE', 64, 32, 13, '#e8f0ea'); text(c, 'LAST EXPLOSION', 64, 48, 13, '#e8f0ea'); text(c, '0', 64, 104, 56, '#ffd24a'); c.strokeStyle = 'rgba(232,240,234,0.7)'; c.lineWidth = 2; line(c, 92, 84, 116, 84); text(c, '1', 104, 80, 18, 'rgba(232,240,234,0.55)'); line(c, 94, 86, 114, 62); });
    paint('nogold', function (c) { fill(c, '#5a3a22'); text(c, 'WE GRIND', 64, 40, 19, '#f4e6c2'); text(c, 'EVERYTHING', 64, 62, 18, '#f4e6c2'); text(c, 'BUT GOLD.', 64, 84, 19, GOLD); text(c, '(we did try)', 64, 106, 13, '#d8b88a', 'italic'); });
    paint('idea', function (c) { paper(c); text(c, 'IDEA: two bits', 64, 26, 14, INK, 'italic'); text(c, 'of glass, one', 64, 43, 14, INK, 'italic'); text(c, 'in front of the', 64, 60, 14, INK, 'italic'); text(c, 'other??', 64, 77, 14, INK, 'italic'); c.strokeStyle = INK; c.lineWidth = 2; c.strokeRect(26, 90, 56, 14); c.beginPath(); c.ellipse(32, 97, 3, 9, 0, 0, TAU); c.stroke(); c.beginPath(); c.ellipse(76, 97, 3, 6, 0, 0, TAU); c.stroke(); disc(c, 104, 98, 5, INK); });
    paint('nearly', function (c) { c.clearRect(0, 0, S, S); text(c, 'NEARLY', 64, 78, 32, '#5a3a08'); c.strokeStyle = '#5a3a08'; c.lineWidth = 4; c.strokeRect(6, 34, 116, 60); });
    paint('recipe', function (c) {
      paper(c); text(c, 'THE BLACK ELIXIR', 64, 20, 12.5, '#8a1a24');
      ['1. Burn the beans.', '2. Grind to dust.', '3. Drown in fire', '    and water.', '4. Drink. You will', '    not sleep till', '    Tuesday.'].forEach(function (s, i) { text(c, s, 10, 38 + i * 12, 11, INK, 'italic', 'left'); });
      c.fillStyle = '#3a1a0c'; c.beginPath(); c.ellipse(106, 40, 9, 6, 0.6, 0, TAU); c.fill(); c.strokeStyle = '#d8a878'; c.lineWidth = 1.6; c.beginPath(); c.arc(106, 40, 5, 0.2, 2.2); c.stroke(); c.strokeStyle = 'rgba(90,40,16,0.4)'; c.lineWidth = 3; c.beginPath(); c.arc(98, 104, 14, 0, TAU); c.stroke();
    });
    paint('formula', function (c) {
      fill(c, '#22383a'); c.strokeStyle = '#e8f0ea'; c.lineWidth = 2; c.beginPath(); c.arc(30, 34, 15, 0, TAU); c.stroke(); disc(c, 30, 34, 2.4, '#e8f0ea'); text(c, '+', 54, 41, 22, '#e8f0ea');
      c.beginPath(); c.arc(76, 30, 9, 0, TAU); c.stroke(); line(c, 76, 39, 76, 54); line(c, 69, 47, 83, 47); c.beginPath(); c.arc(76, 14, 7, 0, Math.PI); c.stroke(); text(c, '=', 100, 41, 22, '#e8f0ea'); text(c, '?', 116, 42, 24, '#ffd24a');
      text(c, 'lead + patience', 64, 76, 13, '#e8f0ea', 'italic'); text(c, '= heavier lead', 64, 92, 13, '#e8f0ea', 'italic'); c.strokeStyle = '#ff9a8a'; line(c, 12, 108, 116, 108); text(c, 'START AGAIN', 64, 122, 11, '#ff9a8a');
    });
    paint('golemplan', function (c) {
      paper(c); c.strokeStyle = '#6a3a22'; c.lineWidth = 2; c.fillStyle = 'rgba(168,103,74,0.45)';
      [[46, 40, 36, 38], [54, 16, 20, 22], [32, 42, 12, 42], [84, 42, 12, 42], [48, 78, 14, 36], [66, 78, 14, 36]].forEach(function (r) { round(c, r[0], r[1], r[2], r[3], 5); c.fill(); c.stroke(); });
      glyph(c, 64, 24, 5, '#8a1a24', 1.6); c.strokeStyle = 'rgba(60,60,120,0.6)'; c.lineWidth = 1; line(c, 104, 14, 104, 114); line(c, 100, 14, 108, 14); line(c, 100, 114, 108, 114); text(c, 'big', 114, 66, 9, '#3a3a7a', 'italic'); text(c, 'be kind', 18, 24, 10, '#8a1a24', 'italic'); line(c, 30, 26, 52, 26);
    });
    paint('gentle', function (c) { fill(c, '#8a2a2a'); c.strokeStyle = GOLD; c.lineWidth = 4; c.strokeRect(8, 8, 112, 112); text(c, 'HOW TO BE', 64, 48, 17, GOLD); text(c, 'GENTLE', 64, 74, 24, GOLD); text(c, 'vol. 1 of 12', 64, 102, 12, '#f0c890', 'italic'); });
    paint('kids', function (c) {
      paper(c, '#fbf4e2'); c.lineCap = 'round'; c.strokeStyle = '#a8562a'; c.lineWidth = 5; c.strokeRect(44, 44, 30, 36); c.strokeRect(50, 22, 18, 18); line(c, 50, 82, 48, 108); line(c, 68, 82, 70, 108); line(c, 44, 50, 24, 62); line(c, 74, 50, 96, 60);
      disc(c, 55, 30, 2, '#222'); disc(c, 63, 30, 2, '#222'); c.lineWidth = 2; c.strokeStyle = '#222'; c.beginPath(); c.arc(59, 32, 5, 0.3, 2.8); c.stroke();
      c.strokeStyle = '#3a6ac8'; c.lineWidth = 3; line(c, 102, 78, 102, 96); line(c, 94, 84, 110, 84); line(c, 102, 96, 96, 108); line(c, 102, 96, 108, 108); disc(c, 102, 72, 6, '#f0c080'); star(c, 22, 24, 11, '#f0b020', 8, 0.5); c.strokeStyle = '#58a848'; line(c, 6, 112, 122, 112); text(c, 'MY FREND', 64, 124, 11, '#c83a6a');
    });
    paint('portrait', function (c) { fill(c, '#3a2a2e'); c.fillStyle = '#1a1418'; c.beginPath(); c.moveTo(20, 128); c.quadraticCurveTo(28, 84, 64, 80); c.quadraticCurveTo(100, 84, 108, 128); c.fill(); c.fillStyle = '#f4f0e6'; c.beginPath(); c.ellipse(64, 84, 32, 11, 0, 0, TAU); c.fill(); c.strokeStyle = '#c8c0b8'; c.lineWidth = 1.4; for (var i = -6; i <= 6; i++) line(c, 64, 82, 64 + i * 5, 94 - Math.abs(i) * 0.8); c.fillStyle = '#d8a884'; c.beginPath(); c.ellipse(64, 56, 19, 25, 0, 0, TAU); c.fill(); c.fillStyle = '#6a3a1c'; c.beginPath(); c.moveTo(48, 64); c.quadraticCurveTo(64, 96, 80, 64); c.quadraticCurveTo(64, 74, 48, 64); c.fill(); c.fillRect(45, 34, 38, 9); c.fillStyle = '#1a1418'; c.fillRect(42, 26, 44, 11); disc(c, 57, 53, 2.6, '#1a1008'); disc(c, 72, 53, 2.6, '#1a1008'); });
    paint('fruitface', function (c) { fill(c, '#1e1a1c'); [[64, 104, 34, '#6a8a3a'], [38, 96, 12, '#a83a5a'], [90, 98, 13, '#d8a03a'], [64, 62, 27, '#e8a85a'], [50, 70, 10, '#d8484a'], [79, 70, 10, '#d8484a'], [64, 64, 8, '#c8783a'], [64, 88, 9, '#8a2a4a']].forEach(function (f) { disc(c, f[0], f[1], f[2], f[3]); disc(c, f[0] - f[2] * 0.3, f[1] - f[2] * 0.3, f[2] * 0.22, 'rgba(255,255,255,0.35)'); }); [[34, 34], [46, 24], [60, 19], [74, 19], [88, 26], [96, 38], [40, 46], [90, 48]].forEach(function (p, i) { disc(c, p[0], p[1], 10, ['#6a3a8a', '#8a4aa8', '#4a8a3a'][i % 3]); }); disc(c, 53, 54, 4, '#2a1a0a'); disc(c, 75, 54, 4, '#2a1a0a'); c.strokeStyle = '#6a2a1a'; c.lineWidth = 3; c.beginPath(); c.arc(64, 74, 10, 0.4, 2.7); c.stroke(); });
    paint('poster', function (c) { fill(c, '#f0dca8'); c.strokeStyle = '#7a1a30'; c.lineWidth = 6; c.strokeRect(5, 5, 118, 118); text(c, 'TONIGHT', 64, 26, 17, '#7a1a30'); text(c, 'THE TRAGEDY OF', 64, 42, 10.5); text(c, 'THE ALCHEMIST', 64, 56, 14, '#1a3a7a'); c.strokeStyle = '#5a3a24'; c.lineWidth = 1; [[40, '#c83a4a'], [86, '#3a7ac8']].forEach(function (d) { line(c, d[0] - 8, 62, d[0] - 8, 86); line(c, d[0] + 8, 62, d[0] + 8, 86); disc(c, d[0], 78, 6, '#e8b890'); c.fillStyle = d[1]; c.beginPath(); c.moveTo(d[0] - 10, 104); c.lineTo(d[0], 82); c.lineTo(d[0] + 10, 104); c.fill(); }); text(c, 'he explodes twice', 64, 117, 10.5, '#7a1a30', 'italic'); });
    paint('scene', function (c) { var g = c.createLinearGradient(0, 0, 0, S); g.addColorStop(0, '#24386a'); g.addColorStop(0.7, '#e88a6a'); fill(c, g); disc(c, 100, 26, 11, '#fff0b8'); c.fillStyle = '#4a3a5a'; [[0, 60, 20, 70], [18, 46, 14, 84], [34, 66, 26, 62], [88, 58, 18, 70], [106, 44, 14, 84]].forEach(function (r) { c.fillRect(r[0], r[1], r[2], r[3]); c.beginPath(); c.moveTo(r[0] - 2, r[1]); c.lineTo(r[0] + r[2] / 2, r[1] - 18); c.lineTo(r[0] + r[2] + 2, r[1]); c.fill(); }); c.fillStyle = '#ffd27a'; for (var i = 0; i < 12; i++) c.fillRect(4 + (i * 29) % 118, 70 + (i * 17) % 44, 5, 7); c.fillStyle = '#e8eef8'; c.fillRect(0, 116, S, 12); });
    paint('tapestry', function (c) { fill(c, '#7a2438'); c.strokeStyle = GOLD; c.lineWidth = 5; c.strokeRect(6, 6, 116, 116); c.fillStyle = '#3a6a4a'; c.fillRect(12, 84, 104, 32); c.fillStyle = '#f4e6c2'; c.beginPath(); c.ellipse(58, 72, 24, 12, 0, 0, TAU); c.fill(); c.fillRect(38, 76, 6, 24); c.fillRect(50, 78, 6, 22); c.fillRect(66, 78, 6, 22); c.fillRect(76, 76, 6, 24); c.beginPath(); c.moveTo(76, 66); c.lineTo(88, 36); c.lineTo(100, 44); c.lineTo(94, 54); c.lineTo(86, 76); c.fill(); c.strokeStyle = GOLD; c.lineWidth = 3; line(c, 92, 36, 102, 14); star(c, 30, 32, 8, GOLD, 8, 0.5); star(c, 60, 24, 5, GOLD, 8, 0.5); disc(c, 24, 90, 5, '#e85a6a'); disc(c, 104, 96, 5, '#e8a03a'); });
    paint('vault', function (c) { fill(c, '#1e3068'); var r = dice(50); for (var i = 0; i < 34; i++) star(c, r() * S, r() * S, 1.6 + r() * 3.4, '#f4d88a', 4, 0.35); c.strokeStyle = '#d8a83a'; c.lineWidth = 5; line(c, 0, 0, S, S); line(c, S, 0, 0, S); c.strokeRect(2, 2, 124, 124); disc(c, 64, 64, 22, '#d8a83a'); disc(c, 64, 64, 18, '#7a2438'); star(c, 64, 64, 15, GOLD, 8, 0.5); });
    paint('globe', function (c) { fill(c, '#5a9ac8'); c.fillStyle = '#d8b46a'; [[24, 40, 16, 22], [40, 78, 9, 18], [70, 46, 20, 26], [98, 40, 14, 14], [108, 86, 11, 8]].forEach(function (e) { c.beginPath(); c.ellipse(e[0], e[1], e[2], e[3], 0.4, 0, TAU); c.fill(); }); c.strokeStyle = 'rgba(255,255,255,0.35)'; c.lineWidth = 1; for (var i = 1; i < 8; i++) { line(c, i * 16, 0, i * 16, S); line(c, 0, i * 16, S, i * 16); } });
    paint('map', function (c) { paper(c); c.strokeStyle = '#4a86b8'; c.lineWidth = 9; c.beginPath(); c.moveTo(82, 0); c.bezierCurveTo(70, 40, 92, 60, 82, 90); c.quadraticCurveTo(70, 112, 20, 118); c.stroke(); c.fillStyle = '#b8503a'; var r = dice(60); for (var i = 0; i < 46; i++) { var x = r() * 66 + 4, y = r() * 90 + 8; c.fillRect(x, y, 5, 4); } c.fillStyle = '#8a7a6a'; c.fillRect(10, 8, 54, 9); star(c, 38, 56, 8, '#c82a3a'); text(c, 'you are here', 38, 74, 9, '#8a1a24', 'italic'); text(c, 'cold', 104, 56, 11, '#4a6a9a', 'italic'); });
    paint('stars_chart', function (c) { fill(c, '#1c2a5a'); c.strokeStyle = 'rgba(244,230,194,0.7)'; c.lineWidth = 1.4; [54, 40, 24].forEach(function (q) { c.beginPath(); c.arc(64, 64, q, 0, TAU); c.stroke(); }); for (var i = 0; i < 12; i++) line(c, 64, 64, 64 + Math.cos(i / 12 * TAU) * 54, 64 + Math.sin(i / 12 * TAU) * 54); var p = [[34, 40], [48, 30], [58, 44], [76, 38], [90, 52], [84, 74], [66, 84]]; c.strokeStyle = GOLD; c.beginPath(); p.forEach(function (q, k) { c[k ? 'lineTo' : 'moveTo'](q[0], q[1]); }); c.stroke(); p.forEach(function (q) { star(c, q[0], q[1], 4.6, '#fff4c0', 5, 0.4); }); disc(c, 64, 64, 5, GOLD); });

    // ------------------------------------------------- the great dial
    paint('astro', function (c) {
      c.clearRect(0, 0, S, S);
      disc(c, 64, 64, 63, '#d8a83a'); disc(c, 64, 64, 60, '#24386a');
      c.save(); c.beginPath(); c.arc(64, 64, 47, 0, TAU); c.clip();      // night below, dawn, the blue day
      fill(c, '#2f62b8'); disc(c, 64, 118, 58, '#c8683a'); disc(c, 64, 122, 50, '#14182e'); c.restore();
      c.strokeStyle = '#f4d88a'; c.lineWidth = 1.6; [47, 34, 21].forEach(function (q) { c.beginPath(); c.arc(64, 64, q, 0, TAU); c.stroke(); });
      for (var i = 0; i < 24; i++) { var a = i / 24 * TAU - Math.PI / 2; c.save(); c.translate(64 + Math.cos(a) * 53.5, 64 + Math.sin(a) * 53.5); c.rotate(a + Math.PI / 2); text(c, ['XII', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI'][i % 12], 0, 3.4, 8.6, '#ffe9a8'); c.restore(); }
      disc(c, 64, 64, 8, '#d8a83a'); disc(c, 64, 64, 5, '#3a7a5a');
    });
    paint('zodiac', function (c) {            // its ring, gilt, a sign in every twelfth
      c.clearRect(0, 0, S, S); c.strokeStyle = '#d8a83a'; c.lineWidth = 17; c.beginPath(); c.arc(64, 64, 53, 0, TAU); c.stroke(); c.strokeStyle = '#6a3a10'; c.lineWidth = 1.6; [45, 61.6].forEach(function (q) { c.beginPath(); c.arc(64, 64, q, 0, TAU); c.stroke(); });
      for (var i = 0; i < 12; i++) { var a = i / 12 * TAU; line(c, 64 + Math.cos(a) * 45, 64 + Math.sin(a) * 45, 64 + Math.cos(a) * 61, 64 + Math.sin(a) * 61); var b = a + TAU / 24, x = 64 + Math.cos(b) * 53, y = 64 + Math.sin(b) * 53; if (i % 3 === 0) star(c, x, y, 5.4, '#5a1a2a', 5, 0.45); else if (i % 3 === 1) { c.beginPath(); c.arc(x, y, 4, 0.6, 5.2); c.stroke(); } else { c.strokeRect(x - 3, y - 3, 6, 6); disc(c, x, y, 1.6, '#5a1a2a'); } }
    });
    paint('calendar', function (c) {
      disc(c, 64, 64, 63, '#d8a83a'); disc(c, 64, 64, 59, '#1e4a3a'); var cols = ['#a8c8e8', '#c8d8e8', '#a8d08a', '#78c06a', '#58b058', '#e8c84a', '#f0b030', '#e8902a', '#c86a2a', '#a8582a', '#8a7a8a', '#b0c0e0'];
      for (var i = 0; i < 12; i++) { var a = (i + 0.5) / 12 * TAU, x = 64 + Math.cos(a) * 45, y = 64 + Math.sin(a) * 45; disc(c, x, y, 11, '#f4d88a'); disc(c, x, y, 9.4, cols[i]); c.fillStyle = '#3a2214'; c.fillRect(x - 1, y - 2, 2, 7); if (i > 1 && i < 10) disc(c, x, y - 3, 4, ['#2a7a3a', '#c84a2a'][i > 6 ? 1 : 0]); else { c.fillRect(x - 4, y - 5, 8, 1.4); c.fillRect(x - 3, y - 2, 6, 1.2); } }
      disc(c, 64, 64, 30, '#f4d88a'); disc(c, 64, 64, 27, '#7a2438'); star(c, 64, 64, 22, GOLD, 12, 0.5); disc(c, 64, 64, 8, '#7a2438');
    });
    paint('clay', function (c) {              // what the golem is made of: thumbed all over, cracked like a field
      fill(c, '#a8674a'); var r = dice(71);
      for (var i = 0; i < 60; i++) { c.fillStyle = i % 2 ? 'rgba(226,160,120,0.2)' : 'rgba(80,36,18,0.17)'; c.beginPath(); c.ellipse(r() * S, r() * S, 6 + r() * 13, 4 + r() * 8, r() * 3, 0, TAU); c.fill(); }
      c.strokeStyle = 'rgba(70,28,14,0.5)'; c.lineWidth = 1.5;
      for (i = 0; i < 9; i++) { var x = r() * S, y = r() * S, a = r() * TAU; c.beginPath(); c.moveTo(x, y); for (var k = 0; k < 5; k++) { a += (r() - 0.5) * 1.5; x += Math.cos(a) * 11; y += Math.sin(a) * 11; c.lineTo(x, y); } c.stroke(); }
    });
    paint('fur', function (c) { c.clearRect(0, 0, S, S); var r = dice(80); c.lineWidth = 1.4; for (var i = 0; i < 260; i++) { c.strokeStyle = i % 2 ? 'rgba(0,0,0,0.16)' : 'rgba(255,255,255,0.13)'; var x = r() * S, y = r() * S; line(c, x, y, x + 1.5, y + 7); } });
    paint('tabby', function (c) { c.clearRect(0, 0, S, S); c.strokeStyle = 'rgba(60,30,10,0.55)'; c.lineWidth = 7; for (var i = 0; i < 7; i++) { c.beginPath(); c.moveTo(i * 20, 0); c.quadraticCurveTo(i * 20 + 9, 40, i * 20 - 3, 76); c.stroke(); } c.fillStyle = 'rgba(255,250,240,0.85)'; c.fillRect(0, 104, S, 24); });
    paint('feathers', function (c) { c.clearRect(0, 0, S, S); for (var j = 0; j < 8; j++) for (var i = 0; i < 9; i++) { c.fillStyle = (i + j) % 2 ? 'rgba(0,0,0,0.18)' : 'rgba(255,255,255,0.16)'; c.beginPath(); c.ellipse(i * 16 + (j % 2 ? 8 : 0), j * 16 + 6, 7, 11, 0, 0, TAU); c.fill(); } });
    paint('banner', function (c) { fill(c, '#b8283a'); c.fillStyle = '#f4e6c2'; c.fillRect(0, 0, S, 64); c.fillStyle = '#b8283a'; for (var i = 0; i < 8; i++) { c.beginPath(); c.moveTo(i * 16, 64); c.lineTo(i * 16 + 8, 52); c.lineTo(i * 16 + 16, 64); c.fill(); } star(c, 64, 32, 21, '#d8a030', 8, 0.5); glyph(c, 64, 96, 21, GOLD, 5); });
    paint('sheet', function (c) { paper(c, '#fbf4e2'); c.strokeStyle = '#4a3a5a'; c.lineWidth = 2; c.beginPath(); c.arc(64, 54, 26, 0, TAU); c.stroke(); for (var i = 0; i < 6; i++) line(c, 64, 54, 64 + Math.cos(i) * 26, 54 + Math.sin(i) * 26); for (i = 0; i < 4; i++) { c.fillStyle = 'rgba(60,40,60,0.55)'; c.fillRect(20, 92 + i * 7, 60 + (i * 23) % 30, 2); } });
  })();

  // ================================================================ rigs
  var Rigs = global.Rigs, W = global.WdRig;
  var frame, child, point, hash;
  function lerp(a, b, k) { return a + (b - a) * k; }
  function clamp(v, a, b) { return v < a ? a : (v > b ? b : v); }
  function smooth(k) { k = clamp(k, 0, 1); return k * k * (3 - 2 * k); }
  function wrap(a) { return Math.atan2(Math.sin(a), Math.cos(a)); }
  // the golem, if it is up and about: {p, yaw, mode}
  function walking(ctx) {
    var tw = ctx && ctx.tw ? ctx.tw() : null;
    return tw && tw.g ? { p: [tw.g[1], tw.g[2], tw.g[3]], yaw: tw.g[4], mode: tw.g[6] || 0 } : null;
  }
  function roused(ctx) { var t = ctx && ctx.twist ? ctx.twist() : null; return t && t.kind === 'golem' ? (t.on ? 2 : t.warn ? 1 : 0) : 0; }
  function viewer(ctx) { return ctx.viewer ? ctx.viewer() : null; }
  function nearest(ctx, p, r) {
    var best = null, bd = r;
    (ctx.players ? ctx.players() : []).forEach(function (q) {
      var d = Math.hypot(q.pos[0] - p[0], q.pos[1] - p[1], q.pos[2] - p[2]);
      if (d < bd) { bd = d; best = q; }
    });
    return best;
  }
  /* How hard the ground is shaking at ``p``: each of the golem's steps, fading with the distance. */
  function tremble(ctx, p, t) {
    var g = walking(ctx);
    if (!g) return 0;
    var d = Math.hypot(g.p[0] - p[0], (g.p[1] - p[1]) * 1.5, g.p[2] - p[2]);
    return d > 46 ? 0 : (1 - d / 46) * (0.6 + 0.4 * Math.sin(t * 9));
  }

  /* The golem itself, eleven units of clay, drawn in frame ``f`` with its feet at the origin and facing +z.
     ``o``: phase, amp (its stride), lean, sit 0..1, kneel 0..1, arm 0..1 (the right one out with somebody in the
     hand), look, nod (the head), lit 0..1 (the word and the eyes), snowy, bird, t, sink 0..1. */
  function drawGolem(pen, f, o) {
    var near = pen.near !== false, C = { dec: 'gol_clay', dw: 1 }, lit = o.lit === undefined ? 1 : o.lit, t = o.t || 0;
    var ph = o.phase || 0, amp = o.amp || 0, sit = o.sit || 0, kn = o.kneel || 0;
    var hip = lerp(4.7, 2.2, Math.max(sit, kn * 0.82)) - Math.abs(Math.sin(ph)) * 0.24 * (amp ? 1 : 0);
    function rb(fr, at, size, col, oo) { pen.part(fr, 'rbox', at, size, col || CLAY, oo || C); }
    // ---- the legs: two joints each, planted in turn
    [-1, 1].forEach(function (s) {
      var sw = Math.sin(ph + (s > 0 ? 0 : Math.PI)) * amp, lift = Math.max(0, Math.cos(ph + (s > 0 ? 0 : Math.PI))) * amp;
      var thigh = -sw * 0.9 - sit * 1.5 - kn * (s > 0 ? 1.45 : 0.1), shin = lift * 1.1 + sit * 1.5 + kn * (s > 0 ? 1.45 : 1.5);
      var L = child(f, [s * 1.45, hip, 0], thigh, 0, s * 0.03);
      rb(L, [0, -1.15, 0], [2.3, 2.9, 2.5]);
      var K = child(L, [0, -2.3, 0], shin, 0, 0);
      rb(K, [0, -1.0, 0.05], [2.1, 2.7, 2.3], CLAY_DARK);
      var F = child(K, [0, -2.05, 0], -thigh - shin, 0, 0);
      rb(F, [0, 0.1, 0.5], [2.5, 0.95, 3.5]);
      if (near) for (var k = 0; k < 3; k++) rb(F, [(k - 1) * 0.78, 0.05, 2.25], [0.68, 0.72, 0.7], CLAY_LIGHT);
    });
    // ---- the trunk
    var P = child(f, [0, hip, 0], (o.lean || 0) + kn * 0.22 + sit * 0.06, Math.sin(ph) * 0.07 * (amp ? 1 : 0), 0);
    rb(P, [0, 0.5, 0], [4.5, 1.8, 2.9], CLAY_DARK);
    var B = child(P, [0, 1.2, 0], 0, -Math.sin(ph) * 0.1 * (amp ? 1 : 0), Math.sin(ph) * 0.03 * (amp ? 1 : 0));
    rb(B, [0, 0.9, 0], [4.9, 2.4, 3.1]);
    rb(B, [0, 2.9, 0.1], [6.1, 2.9, 3.5]);
    rb(B, [0, 4.0, -0.3], [4.6, 1.1, 2.6], CLAY_DARK);
    if (near) {
      pen.part(B, 'box', [0, 2.6, 1.9], [3.4, 2.2, 0.1], CLAY_LIGHT, C);
      // the cracks it has walked into itself, a little light in them
      [[-1.9, 2.0, 0.5], [1.5, 3.4, -0.6], [0.5, 0.8, 0.9]].forEach(function (q) {
        pen.part(B, 'box', [q[0], q[1], 1.88], [0.12, 1.3, 0.08], '#ffb060', { m: 'neon', rz: q[2], a: 0.25 + 0.6 * lit });
      });
    }
    if (o.snowy !== 0) {
      pen.part(B, 'rbox', [-2.2, 4.42, 0], [1.9, 0.4, 2.4], SNOW); pen.part(B, 'rbox', [2.3, 4.42, -0.1], [1.7, 0.34, 2.2], SNOW);
      if (near) pen.part(B, 'rbox', [-1.2, 4.5, -0.9], [1.6, 0.3, 1.0], '#5a8a4a');          // and moss
    }
    // ---- the arms; the right hand is a seat when somebody is in it
    var hands = {};
    [-1, 1].forEach(function (s) {
      var out = s < 0 ? (o.arm || 0) : (o.arm2 || 0), sw = Math.sin(ph + (s > 0 ? Math.PI : 0)) * amp * 0.75;
      var A = child(B, [s * 3.75, 3.6, 0], lerp(-sw - sit * 0.75 - kn * 0.3, -1.02, out), 0, s * lerp(0.1, 0.04, out));
      rb(A, [0, 0.1, 0], [2.1, 2.0, 2.2], CLAY_DARK);
      rb(A, [0, -1.5, 0], [1.75, 2.9, 1.9]);
      var E = child(A, [0, -2.8, 0], lerp(-0.25 - sit * 0.55, -0.62, out), 0, 0);
      rb(E, [0, -1.25, 0], [1.95, 3.0, 2.1]);
      var H = child(E, [0, -2.8, 0], lerp(0, 1.62, out), 0, 0);
      rb(H, [0, -0.4, 0], [2.1, 1.3, 2.2], CLAY_LIGHT);
      if (near) {
        for (var k = 0; k < 3; k++) rb(H, [(k - 1) * 0.66, -1.2, 0.35 + out * 0.2], [0.56, 1.0, 0.8], CLAY_LIGHT);
        rb(H, [-s * 1.05, -0.6, 0.5], [0.55, 0.9, 0.7], CLAY_LIGHT);
      }
      hands[s < 0 ? 'r' : 'l'] = H;
    });
    // ---- the head: a heavy brow, eyes like lamps a long way off, the word
    var N = child(B, [0, 4.5, 0.25], (o.nod || 0) + sit * 0.16, o.look || 0, 0);
    rb(N, [0, 0.0, 0], [1.9, 0.9, 1.9], CLAY_DARK);
    rb(N, [0, 1.35, 0.1], [2.8, 2.5, 2.7]);
    rb(N, [0, 2.15, 1.2], [2.7, 0.62, 0.7], CLAY_DARK);
    rb(N, [0, 1.35, 1.5], [0.62, 1.1, 0.5], CLAY_LIGHT);
    if (near) pen.part(N, 'box', [0, 0.62, 1.46], [1.3, 0.16, 0.08], '#5a2c1a');
    var glow = 0.14 + 0.86 * lit, beat = 0.9 + 0.1 * Math.sin(t * 3);
    [-1, 1].forEach(function (s) {
      pen.part(N, 'box', [s * 0.68, 1.55, 1.44], [0.5, 0.36, 0.1], '#3a1c10');
      if (lit > 0.02) pen.part(N, 'box', [s * 0.68, 1.55, 1.5], [0.32, 0.24, 0.08], '#ffcf7a', { m: 'neon', a: glow * beat });
    });
    pen.part(N, 'box', [0, 2.72, 1.3], [1.5, 0.95, 0.24], CLAY_LIGHT);
    pen.part(N, 'box', [0, 2.72, 1.44], [1.1, 0.9, 0.04], lit > 0.02 ? '#ffe9b0' : '#6a3a24', { m: lit > 0.02 ? 'neon' : undefined, a: 0.35 + 0.63 * lit * beat });
    pen.part(N, 'box', [0, 2.72, 1.48], [0.9, 0.9, 0.02], '#ffffff', { dec: 'gol_glyph', a: -1 });
    if (lit > 0.3) pen.part(N, 'sph', [0, 2.72, 1.5], [3.0, 2.6, 2.0], '#ffcf7a', { m: 'neon', a: 0.13 * lit * beat });
    if (o.snowy !== 0) pen.part(N, 'rbox', [0, 2.72, -0.1], [2.3, 0.34, 2.1], SNOW);
    // ---- the robin that has lived on its shoulder since autumn
    if (o.bird !== 0 && near) {
      var hop = Math.max(0, Math.sin(t * 2.3)) * 0.2 * (Math.sin(t * 0.7) > 0.2 ? 1 : 0), R = child(B, [2.5, 4.7 + hop, 0.5], 0, Math.sin(t * 0.9) * 1.1, 0, 0.62);
      pen.part(R, 'box', [0, 0.5, 0], [0.7, 0.7, 1.0], '#6a4a34'); pen.part(R, 'box', [0, 0.46, 0.42], [0.6, 0.6, 0.3], '#f0662a');
      pen.part(R, 'box', [0, 1.0, 0.36], [0.56, 0.52, 0.56], '#6a4a34'); pen.part(R, 'box', [0, 0.92, 0.66], [0.44, 0.3, 0.1], '#f0662a');
      pen.part(R, 'box', [0, 1.0, 0.76], [0.12, 0.12, 0.2], '#2a2018'); pen.part(R, 'box', [0, 0.6, -0.7], [0.36, 0.1, 0.6], '#5a3c2a');
    }
    return { hands: hands, head: N, body: B };
  }

  if (Rigs && W) (function () {
    frame = Rigs.frame; child = Rigs.child; point = Rigs.point; hash = Rigs.hash;
    var person = W.person, pose = W.pose, mix = W.mix, grip = W.grip, flame = W.flame, puff = W.puff, along = W.along;
    function reg(name, fn) { Rigs.register('gol_' + name, fn); }
    function loud(ctx, name, at, vol) { if (ctx.sound) ctx.sound(name, at, vol); }
    // a hoop of little bars: the rings of an armillary sphere, a wheel's rim
    function hoop(pen, f, r, w, h, colour, n, o) {
      var step = TAU / n, len = 2 * r * Math.sin(step / 2) * 1.06;
      for (var i = 0; i < n; i++) {
        var a = i * step;
        pen.part(f, 'box', [Math.cos(a) * r, Math.sin(a) * r, 0], [w, len, h], colour, { rz: a, m: o && o.m, a: o && o.a });
      }
    }

    // ------------------------------------------------------- who is who
    var H = W.HATS, WR = W.WEAR, PR = W.PROPS, RO = W.ROLES;
    function shade(c, k) { return global.Mannequin ? global.Mannequin.shade(c, k) : c; }
    H.gol_bonnet = function (pen, f, o) {     // a scholar's flat velvet bonnet, a feather to it
      var c = o.hatColour || '#3a2a5a';
      pen.part(f, 'rbox', [0, -0.2, 0], [1.6, 0.34, 1.54], shade(c, -0.15));
      pen.part(f, 'sph', [0, 0.06, -0.04], [2.3, 0.56, 2.2], c, { rx: -0.06 });
      if (o.feather && pen.near !== false) pen.part(f, 'box', [0.8, 0.42, -0.5], [0.16, 0.1, 1.5], o.feather, { rx: 0.5, ry: 0.5 });
    };
    H.gol_hood = function (pen, f, o) {       // a woollen hood, its point hanging
      var c = o.hatColour || '#7a3a2a';
      pen.part(f, 'rbox', [0, -0.36, -0.12], [1.72, 1.1, 1.62], c);
      pen.part(f, 'rbox', [0, -0.52, 0.66], [1.5, 1.24, 0.2], shade(c, -0.25), { a: 0.999 });
      pen.part(f, 'rbox', [0, 0.2, -0.5], [0.9, 0.5, 1.0], c, { rx: -0.5 });
      if (pen.near !== false) pen.part(f, 'box', [0, -0.1, -1.1], [0.4, 0.9, 0.34], shade(c, -0.1), { rx: 0.3 });
    };
    H.gol_tall = function (pen, f, o) {       // a tall felt hat with a buckle
      var c = o.hatColour || '#2a2a36';
      pen.part(f, 'cyl', [0, -0.1, 0], [2.6, 0.12, 2.5], shade(c, -0.1)); pen.part(f, 'cone', [0, 0.72, 0], [1.9, 2.4, 1.84], c);
      pen.part(f, 'cyl', [0, 0.1, 0], [1.56, 0.26, 1.5], o.band || '#8a6a2a');
      if (pen.near !== false) pen.part(f, 'box', [0, 0.1, 0.78], [0.34, 0.26, 0.06], GOLD, { m: 'metal' });
    };
    H.gol_star = function (pen, f, o) {       // what a stargazer wears to be taken seriously
      var c = o.hatColour || '#24386a';
      pen.part(f, 'cone', [0, 0.9, 0], [1.8, 2.5, 1.74], c); pen.part(f, 'cyl', [0, -0.16, 0], [1.9, 0.26, 1.84], GOLD, { m: 'metal' });
      if (pen.near !== false) { pen.part(f, 'star', [0.3, 0.5, 0.56], [0.34, 0.34, 0.08], GOLD, { rx: -0.3 }); pen.part(f, 'star', [-0.3, 0.95, 0.4], [0.26, 0.26, 0.08], GOLD, { rx: -0.3 }); }
    };
    H.gol_helm = function (pen, f) {          // the castle guard's pot with a comb on it
      pen.part(f, 'cyl', [0, -0.16, 0], [2.3, 0.1, 2.5], '#a8b0c0', { m: 'metal' }); pen.part(f, 'sph', [0, 0.0, 0], [1.7, 1.5, 1.7], '#a8b0c0', { m: 'metal' });
      pen.part(f, 'rbox', [0, 0.66, -0.05], [0.12, 0.5, 1.5], '#c8d0dc', { m: 'metal' });
    };
    WR.gol_ruff = function (c) { return function (pen, fr, B) {
      pen.part(fr.trunk, 'cyl', [0, B.neck.y - 0.02, 0], [1.9, 0.22, 1.8], c);
      if (pen.near !== false) for (var k = 0; k < 8; k++) { var a = k / 8 * TAU; pen.part(fr.trunk, 'box', [Math.sin(a) * 0.9, B.neck.y - 0.02, Math.cos(a) * 0.86], [0.3, 0.3, 0.14], shade(c, -0.07), { ry: a }); }
    }; };
    WR.gol_robe = function (c, trim) { return function (pen, fr, B) {
      var d = B.torso[0].size[2];
      pen.part(fr.pelvis, 'rbox', [0, -0.66, 0], [2.3, 2.0, d + 0.5], c); pen.part(fr.pelvis, 'rbox', [0, -1.5, 0], [2.5, 0.3, d + 0.62], trim || shade(c, -0.25));
      pen.part(fr.trunk, 'rbox', [0, 0.95, 0], [2.14, 2.2, d + 0.16], c);
      if (pen.near !== false) { pen.part(fr.trunk, 'box', [0, 0.9, d / 2 + 0.12], [0.3, 2.0, 0.04], trim || shade(c, -0.25)); pen.part(fr.pelvis, 'rbox', [0, 0.26, 0], [2.24, 0.24, d + 0.3], '#5a3a24'); }
      ['l', 'r'].forEach(function (s) { pen.part(fr.arm[s], 'rbox', [0, -0.56, 0], [B.arm.size[0] + 0.16, 1.2, B.arm.size[2] + 0.1], c); });
    }; };
    WR.gol_cloak = function (c) { return function (pen, fr, B, o) {
      var sw = Math.sin((o.t || 0) * 1.3 + (o.seed || 0)) * 0.05;
      var K = child(fr.trunk, [0, 2.0, -0.62], 0.12 + sw, 0, 0);
      pen.part(K, 'rbox', [0, -1.5, 0], [2.5, 3.3, 0.2], c); pen.part(fr.trunk, 'rbox', [0, 1.95, 0], [2.3, 0.36, 1.3], shade(c, 0.1));
    }; };
    PR.gol_candle = function (pen, h, o) { pen.part(h, 'cyl', [0, 0.3, 0.2], [0.3, 1.2, 0.3], '#f4ead0'); flame(pen, point(h, [0, 0.9, 0.2]), 0.8, o.t || 0, o.seed || 1); };
    PR.gol_halberd = function (pen, h) {
      pen.part(h, 'box', [0, 0.9, 0.1], [0.14, 7.4, 0.14], OAK); pen.part(h, 'box', [0, 4.9, 0.1], [0.08, 1.2, 0.3], '#c8ccd8', { m: 'metal' });
      pen.part(h, 'box', [0, 4.1, 0.46], [0.08, 0.9, 0.7], '#c8ccd8', { m: 'metal' }); pen.part(h, 'box', [0, 4.1, -0.24], [0.08, 0.24, 0.5], '#c8ccd8', { m: 'metal' });
    };
    PR.gol_marionette = function (pen, h, o) {
      var t = (o.t || 0), D = child(h, [0, -1.7 + Math.abs(Math.sin(t * 5)) * 0.24, 0.5], 0, Math.sin(t * 2) * 0.6, 0, 0.5);
      pen.part(h, 'box', [0, 0.1, 0.5], [1.0, 0.1, 0.12], OAK); [-0.4, 0.4].forEach(function (x) { pen.part(h, 'box', [x, -0.65, 0.5], [0.02, 1.5, 0.02], '#e8e0d0'); });
      pen.part(D, 'cone', [0, 0.6, 0], [1.3, 1.9, 1.0], CHERRY); pen.part(D, 'sph', [0, 1.9, 0], [0.9, 0.9, 0.9], '#e8b890'); pen.part(D, 'cone', [0, 2.6, 0], [0.9, 0.9, 0.9], '#3a7ac8');
    };
    var folk = {
      baker: { hat: H.maidcap, hatColour: '#f6f4ee', band: '#c85a3a', kit: [{ k: 'apron', c: '#f6f4ee' }] },
      chandler: { hat: H.gol_hood, hatColour: '#3a6a5a', wear: [WR.gol_cloak('#3a6a5a')] },
      lady: { hat: H.gol_hood, hatColour: '#7a2a4a', wear: [WR.gol_robe('#a03a5a', GOLD), WR.gol_ruff('#f6f2ea')] },
      puppeteer: { hat: H.gol_bonnet, hatColour: '#c8742a', feather: '#3a7ac8', wear: [WR.gol_ruff('#f6f2ea')] },
      watchman: { hat: H.gol_tall, hatColour: '#3a3a4a', wear: [WR.gol_cloak('#4a5a8a')] },
      scholar: { hat: H.gol_bonnet, hatColour: '#2a2a3a', wear: [WR.gol_robe('#3a3a5a', '#8a7a5a'), WR.gol_ruff('#f6f2ea')] },
      innkeeper: { hat: H.gol_bonnet, hatColour: '#8a3a2a', kit: [{ k: 'apron', c: '#e8dcc0' }] },
      apothecary: { hat: H.gol_bonnet, hatColour: '#1f4a3a', wear: [WR.gol_robe('#2f7a5a', GOLD), WR.gol_ruff('#f6f2ea')] },
      apprentice: { hat: H.flatcap, hatColour: '#7a5a3a', kit: [{ k: 'apron', c: '#8a6a44' }] },
      clockmaker: { hat: H.gol_bonnet, hatColour: '#5a3a2a', kit: [{ k: 'apron', c: '#6a5040' }], wear: [WR.gol_ruff('#f6f2ea')] },
      alchemist: { hat: H.gol_star, hatColour: '#5a2a6a', wear: [WR.gol_robe('#6a3a8a', GOLD)] },
      coffee: { hat: H.gol_star, hatColour: '#5a3018', wear: [WR.gol_robe('#8a5a34', '#f0dcb0')] },
      stargazer: { hat: H.gol_star, wear: [WR.gol_robe('#24386a', GOLD), WR.gol_ruff('#f6f2ea')] },
      guard: { hat: H.gol_helm, wear: [WR.gol_cloak('#b8283a')] },
      keeper: { hat: H.gol_bonnet, hatColour: '#7a1a2a', feather: '#f4e6c2', wear: [WR.gol_robe('#8a2438', GOLD), WR.gol_ruff('#f6f2ea')] },
      miller: { hat: H.flatcap, hatColour: '#e8e0d0', kit: [{ k: 'apron', c: '#e8e0d0' }] },
      skater: { hat: 'beanie', hatColour: '#c83a4a', kit: [{ k: 'scarf', c: '#f0c030' }] }
    };
    Object.keys(folk).forEach(function (k) { RO['gol_' + k] = folk[k]; });
    function role(name) { return RO['gol_' + name] || {}; }

    // ============================================================ the clock
    /* One show a minute, for fourteen seconds: the bell, the two doors, the
       six of them past, the cock.  Everything here goes by the wall clock. */
    var SHOW = 60, LONG = 14;
    function show(t) { var u = t % SHOW; return u < LONG ? u : -1; }
    var TROUPE = [['#e8c040', 'key'], ['#4a8ad8', 'book'], ['#d8484a', 'sword'], ['#4ab06a', 'flask'], ['#a86ad8', 'star'], ['#e88a3a', 'bread']];
    function figurine(pen, f, k) {            // one of the procession: a painted figure a yard high
      var q = TROUPE[((k % 6) + 6) % 6], c = q[0];
      pen.part(f, 'rbox', [0, 0.9, 0], [1.1, 1.8, 0.9], c); pen.part(f, 'rbox', [0, 1.9, 0], [1.2, 0.8, 0.84], c);
      pen.part(f, 'rbox', [0, 2.66, 0], [0.66, 0.76, 0.66], '#e8c8a0'); pen.part(f, 'cyl', [0, 3.06, 0], [0.9, 0.14, 0.9], GOLD, { m: 'metal' });
      var h = child(f, [0.5, 1.8, 0.5], -0.3, 0, 0);
      if (q[1] === 'sword') pen.part(h, 'box', [0, 0.7, 0], [0.12, 2.0, 0.08], '#d8dce8', { m: 'metal' });
      else if (q[1] === 'book') pen.part(h, 'box', [-0.3, 0, 0.1], [0.8, 0.7, 0.2], '#7a2a2a');
      else if (q[1] === 'flask') pen.part(h, 'sph', [0, 0.1, 0.1], [0.6, 0.7, 0.6], '#5affa0', { m: 'neon' });
      else if (q[1] === 'star') pen.part(h, 'star', [0, 0.3, 0.1], [0.9, 0.9, 0.16], GOLD, { m: 'metal' });
      else if (q[1] === 'key') { pen.part(h, 'box', [0, 0.1, 0.1], [0.14, 1.3, 0.14], BRASS, { m: 'metal' }); pen.part(h, 'box', [0.18, -0.4, 0.1], [0.4, 0.3, 0.12], BRASS, { m: 'metal' }); }
      else pen.part(h, 'rbox', [-0.3, 0, 0.1], [1.0, 0.44, 0.5], '#c8843a');
    }
    reg('clock', function (spec, ctx) {
      var f = frame(spec.p, 0, 1), R = spec.r || 7, cal = spec.cal, doors = spec.doors, led = spec.ledge, last = -1;
      return {
        radius: 40,
        update: function (dt, t) {
          var n = Math.floor(t / SHOW);
          if (last < 0) last = n;
          if (n !== last) { last = n; loud(ctx, 'wd_gol_chime', spec.p, 0.8); }
        },
        draw: function (pen, t) {
          var u = show(t), d = new Date(), hours = d.getHours() + d.getMinutes() / 60, day = -hours / 24 * TAU;
          // the zodiac's ring rides off the middle, the way it does on the real one
          var z = child(f, [0, 0, 1.24], 0, 0, t * 0.035);
          pen.part(z, 'box', [0, -R * 0.2, 0], [R * 1.5, R * 1.5, 0.04], '#ffffff', { dec: 'gol_zodiac', a: -1 });
          // the sun's hand goes round once a day, the moon's a little behind
          var s = child(f, [0, 0, 1.4], 0, 0, day + Math.PI);
          pen.part(s, 'box', [0, R * 0.42, 0], [0.3, R * 1.0, 0.12], GOLD, { m: 'metal' });
          pen.part(s, 'star', [0, R * 0.66, 0.1], [1.9, 1.9, 0.3], '#ffd24a', { m: 'neon', rz: t * 0.3 });
          pen.part(s, 'rbox', [0, R * 0.96, 0], [0.5, 0.9, 0.16], GOLD, { m: 'metal' });
          var m = child(f, [0, 0, 1.5], 0, 0, day + Math.PI + t * 0.006);
          pen.part(m, 'box', [0, R * 0.3, 0], [0.22, R * 0.76, 0.1], '#c8ccd8', { m: 'metal' });
          pen.part(m, 'sph', [0, R * 0.56, 0.1], [1.2, 1.2, 1.2], '#e8ecf8', { m: 'neon' }); pen.part(m, 'sph', [0.24, R * 0.56, 0.24], [1.14, 1.14, 1.14], '#2a3050');
          pen.part(f, 'sph', [0, 0, 1.5], [1.3, 1.3, 0.8], GOLD, { m: 'metal' });
          // the calendar turns under its pointer
          var c = child(f, [cal[0], cal[1], 0.84], 0, 0, t * 0.05);
          pen.part(c, 'box', [0, 0, 0], [cal[2] * 1.9, cal[2] * 1.9, 0.04], '#ffffff', { dec: 'gol_calendar', a: -1 });
          pen.part(f, 'cone', [cal[0], cal[1] + cal[2] * 0.96, 1.0], [0.6, 0.9, 0.24], CHERRY, { rz: Math.PI });
          if (pen.away(spec.p) > 190) return;
          // ---- the ledge: bones at one end with the bell rope, a lutenist at the other,
          // one reading, one who only looks in the mirror
          bones(pen, child(f, [-7.3, led, 1.2], 0, 0.24, 0), t, u);
          standing(pen, child(f, [-3.9, led, 1.2], 0, 0.1, 0), t, 'book');
          standing(pen, child(f, [3.9, led, 1.2], 0, -0.1, 0), t, 'mirror');
          standing(pen, child(f, [7.3, led, 1.2], 0, -0.24, 0), t, 'lute');
          // ---- the little doors, and who comes by them
          var open = u < 0 ? 0 : smooth(Math.min(u / 1.0, (LONG - u) / 1.2));
          [-1, 1].forEach(function (sd) {
            var x = sd * doors[1];
            [-1, 1].forEach(function (lf) {
              var g = child(f, [x + lf * 1.4, doors[0], 0.5], 0, lf * open * 1.9, 0);
              pen.part(g, 'box', [-lf * 0.7, 0, 0], [1.36, 3.9, 0.14], '#2a5a9a'); pen.part(g, 'star', [-lf * 0.7, 0.4, 0.1], [0.8, 0.8, 0.1], GOLD, { m: 'metal' });
            });
            if (open > 0.05) {
              var k = u * 0.5 + (sd > 0 ? 0 : 1), w = k % 1, n = Math.floor(k);
              pen.part(f, 'box', [x, doors[0], 0.34], [2.7, 3.9, 0.04], HONEY, { m: 'neon', a: 0.55 * open });
              figurine(pen, child(f, [x + lerp(1.3, -1.3, w), doors[0] - 1.9, 0.5 + Math.sin(w * Math.PI) * 0.9], 0, lerp(-1.1, 1.1, w), 0, 0.95), n);
            }
          });
          // ---- the cock: gold, and very sure of itself when it is all over
          var crow = u > LONG - 3.2 ? Math.abs(Math.sin((u - LONG) * 7)) : 0, q = child(f, [0, spec.cock, 0.9], -crow * 0.25, 0, 0);
          pen.part(q, 'box', [0, 0.7, 0], [0.9, 1.0, 1.3], GOLD, { m: 'metal' }); pen.part(q, 'box', [0, 1.6, 0.5], [0.6, 1.0, 0.6], GOLD, { m: 'metal' });
          pen.part(q, 'box', [0, 2.2, 0.5], [0.2, 0.4, 0.6], CHERRY); pen.part(q, 'box', [0, 1.6, 0.95], [0.2, 0.18, 0.4], '#e88a2a');
          for (var i = 0; i < 3; i++) pen.part(q, 'box', [0, 1.2 + i * 0.36, -0.9 - i * 0.16], [0.2, 0.3, 1.0], [CHERRY, GOLD, '#2a7a4a'][i], { rx: 0.7 + i * 0.3 });
          [-1, 1].forEach(function (sd) { pen.part(child(q, [sd * 0.46, 1.0, 0], 0, 0, sd * (0.1 + crow * 1.1)), 'box', [sd * 0.1, -0.3, -0.1], [0.14, 0.8, 1.0], BRASS, { m: 'metal' }); });
        }
      };
      function bones(pen, g, t, u) {
        var ring = u >= 0 && u < 5, watch = u >= 5 && u < 11, pull = ring ? Math.sin(t * 6) : 0;
        var b = '#f2ecdc', o = { skin: b, shirt: '#2a2430', pants: '#2a2430', sleeve: '#2a2430', bones: b, hands: b };
        var s = child(g, [0, 0, 0], 0, 0, 0, 0.84);
        W.statue(pen, s, o, { ra: ring ? 2.5 + pull * 0.35 : 0.1, la: watch ? 1.35 : 0.1, nod: watch ? 0.42 : 0, turn: watch ? -0.25 + Math.sin(t * 7) * 0.12 : Math.sin(t * 0.4) * 0.5,
          hold: function (p2, hf, side) { if (side > 0 === !watch) return; if (watch) { p2.part(hf, 'cyl', [0, -0.1, 0.5], [0.8, 0.2, 0.8], GOLD, { m: 'metal', rx: 1.2 }); } } });
        // the rope up to his bell
        pen.part(g, 'bell', [1.4, 5.0 + pull * 0.05, 0], [1.2, 1.2, 1.2], BRASS, { m: 'metal', rz: pull * 0.5 }); pen.part(g, 'box', [1.4, 3.6, 0], [0.06, 2.0, 0.06], '#c8a870', { rz: pull * 0.12 });
      }
      function standing(pen, g, t, what) {
        var c = { book: ['#3a5aa8', '#24386a'], mirror: ['#c83a6a', '#7a1a3a'], lute: ['#3a9a5a', '#1f5a34'] }[what], s = child(g, [0, 0, 0], 0, 0, 0, 0.84);
        var la = what === 'book' ? 1.2 : what === 'mirror' ? 1.9 + Math.sin(t * 0.8) * 0.12 : 1.1, ra = what === 'lute' ? 1.1 + Math.sin(t * 7) * 0.12 : 0.9;
        W.statue(pen, s, { skin: '#e8c8a0', shirt: c[0], pants: c[1], hat: c[1], face: false }, { la: la, ra: ra, lx: what === 'lute' ? 0.4 : 0, rx: 0.1, turn: what === 'mirror' ? 0.5 : Math.sin(t * 0.5) * 0.4, nod: what === 'book' ? 0.4 : 0 });
        if (what === 'book') { pen.part(s, 'box', [0, 3.3, 1.7], [1.5, 0.12, 1.0], '#f4ead0', { rx: 0.5 }); }
        if (what === 'mirror') { pen.part(s, 'cyl', [-1.3, 5.2, 1.7], [1.1, 0.14, 1.1], '#cfe8ff', { m: 'glass', rx: Math.PI / 2, a: 0.95 }); pen.part(s, 'torus', [-1.3, 5.2, 1.7], [1.4, 0.4, 1.4], GOLD, { m: 'metal', rx: Math.PI / 2 }); }
        if (what === 'lute') { pen.part(s, 'sph', [0.2, 3.0, 1.1], [1.5, 1.7, 0.8], '#a85a24'); pen.part(s, 'box', [-1.0, 3.9, 1.2], [1.9, 0.24, 0.2], '#4c2f20', { rz: -0.7 }); }
      }
    });
    /* The works: what the dial is the front of. */
    reg('works', function (spec) {
      var f = frame(spec.p, 0, 1);
      function cog(pen, x, y, z, d, a, c, teeth) { pen.part(f, 'cog', [x, y, z], [d, d, d * 0.9], c, { m: 'metal', rz: a }); pen.part(f, 'cyl', [x, y, z], [d * 0.16, d * 0.34, d * 0.16], IRON, { m: 'metal', rx: Math.PI / 2 }); void teeth; }
      return { radius: 30, draw: function (pen, t) {
        var beat = Math.floor(t) + smooth((t % 1) * 5), a = beat * 0.21;
        cog(pen, 0, 7.0, -1.9, 6.6, a, BRASS); cog(pen, -3.7, 4.1, -1.9, 3.2, -a * 2.06 + 0.2, COPPER); cog(pen, 3.2, 3.9, -1.9, 2.5, -a * 2.6, GOLD);
        cog(pen, 0, 7.0, 1.6, 3.0, a, COPPER); cog(pen, -2.0, 9.2, 1.6, 2.9, -a * 1.03 + 0.15, BRASS); cog(pen, 2.7, 9.0, 1.6, 3.6, -a * 0.83, IRON);
        var sw = Math.sin(t * Math.PI) * 0.16, A = child(f, [3.2, 6.2, -1.0], 0, 0, sw);
        pen.part(A, 'box', [0, 0.2, 0], [2.4, 0.3, 0.3], IRON, { m: 'metal' }); [-1, 1].forEach(function (s) { pen.part(A, 'box', [s * 1.1, -0.4, 0], [0.24, 1.0, 0.3], IRON, { m: 'metal' }); });
        pen.part(f, 'cyl', [-4.7, 5.0, 4.0], [0.5, 9.0, 0.5], BRASS, { m: 'metal', rx: Math.PI / 2 });      // the shaft through to the dial
        pen.part(f, 'cyl', [0, 1.6, 0], [1.7, 4.6, 1.7], OAK, { rx: Math.PI / 2 });
        for (var k = 0; k < 7; k++) pen.part(f, 'torus', [0, 1.6, -1.8 + k * 0.56], [2.2, 1.4, 2.2], '#c8a870', { rx: Math.PI / 2 });
        // a mechanical cricket, for company
        var c = child(f, [1.9, 0.0, 4.4], 0, 2.2 + Math.sin(t * 0.3), 0); pen.part(c, 'box', [0, 0.2, 0], [0.24, 0.2, 0.6], GOLD, { m: 'metal' }); pen.part(c, 'box', [0, 0.36, -0.2 + Math.sin(t * 20) * 0.03], [0.3, 0.08, 0.5], BRASS, { m: 'metal' });
      } };
    });
    reg('pendulum', function (spec) {
      return { radius: 24, draw: function (pen, t) {
        var L = spec.l || 8, a = Math.sin(t * Math.PI * 0.5) * 0.34, f = child(frame(spec.p, 0, 1), [0, 0, 0], 0, 0, a);
        pen.part(f, 'box', [0, -L / 2, 0], [0.3, L, 0.16], BRASS, { m: 'metal' }); pen.part(f, 'cyl', [0, -L, 0], [2.7, 0.6, 2.7], GOLD, { m: 'metal', rx: Math.PI / 2 }); pen.part(f, 'cyl', [0, -L, 0], [1.5, 0.7, 1.5], COPPER, { m: 'metal', rx: Math.PI / 2 });
        [[-5.6, 0.0], [5.4, 0.5]].forEach(function (w) {     // the two weights, going down all week
          var y = ((t * 0.01 + w[1]) % 1) * 5; pen.part(frame(spec.p, 0, 1), 'box', [w[0], -(y + 1.4) / 2, -2.4], [0.1, y + 1.4, 0.1], '#c8a870');
          pen.part(frame(spec.p, 0, 1), 'cyl', [w[0], -y - 2.3, -2.4], [1.3, 1.9, 1.3], IRON, { m: 'metal' });
        });
      } };
    });
    reg('bell', function (spec, ctx) {
      var v = 0, a = 0.05, was = 0;
      return { radius: 24, update: function (dt, t) {
        var r = roused(ctx), push = r === 1 || (r === 2 && !was) ? 1 : 0; was = r;
        if (push && Math.abs(a) < 0.5) v += (v >= 0 ? 1 : -1) * 2.4 * dt; if (!r && Math.abs(a) < 0.03) v += Math.sin(t) * 0.01;
        v += -a * 7 * dt; v *= 1 - 0.14 * dt; a += v * dt;
      }, draw: function (pen) {
        var f = child(frame(spec.p, 0, 1), [0, 0, 0], a, 0, 0);
        pen.part(f, 'box', [0, 0, 0], [3.4, 0.7, 0.8], TIMBER); pen.part(f, 'bell', [0, -2.1, 0], [4.4, 3.8, 4.4], BRASS, { m: 'metal' }); pen.part(f, 'torus', [0, -3.7, 0], [5.6, 1.6, 5.6], '#a87a2a', { m: 'metal' });
        pen.part(child(f, [0, -0.6, 0], -a * 1.7, 0, 0), 'cyl', [0, -1.6, 0], [0.26, 3.2, 0.26], IRON, { m: 'metal' }); pen.part(child(f, [0, -0.6, 0], -a * 1.7, 0, 0), 'sph', [0, -3.4, 0], [1.0, 1.0, 1.0], IRON, { m: 'metal' });
        pen.part(f, 'box', [0, -1.9, 1.98], [1.3, 1.3, 0.04], '#ffffff', { dec: 'gol_glyph', a: -1, rx: -0.12 });
      } };
    });
    reg('carousel', function (spec) {
      return { radius: 14, draw: function (pen, t) {
        var u = show(t), turn = Math.floor(t / SHOW) * 2.2 + (u < 0 ? 0 : 0), a = u < 0 ? turn : turn + u / LONG * TAU, R = spec.r || 2.4, f = child(frame(spec.p, 0, 1), [0, 0, 0], 0, a, 0);
        pen.part(f, 'cyl', [0, 0.5, 0], [R * 2.3, 0.3, R * 2.3], OAK); pen.part(f, 'cyl', [0, 1.6, 0], [0.5, 3.2, 0.5], IRON, { m: 'metal' }); pen.part(f, 'cog', [0, 0.24, 0], [R * 2.0, R * 2.0, 1.6], BRASS, { m: 'metal', rx: Math.PI / 2 });
        for (var k = 0; k < 6; k++) { var b = k / 6 * TAU; figurine(pen, child(f, [Math.sin(b) * R * 0.8, 0.66, Math.cos(b) * R * 0.8], 0, b, 0, 0.72), k); }
      } };
    });

    // ==================================================== the golem at home
    reg('rest', function (spec, ctx) {
      var k = 0, lit = 0;
      return { radius: 24, update: function (dt) {
        var r = roused(ctx); lit = Rigs.approach(lit, r ? 1 : 0, r ? 1.3 : 2.5, dt); k = Rigs.approach(k, r === 1 ? 1 : 0, 1.5, dt);
      }, draw: function (pen, t) {
        if (walking(ctx)) {                    // gone out: the hollow it has worn in the straw
          pen.part(frame(spec.p, spec.yaw, 1), 'box', [0, 0.2, -0.6], [4.4, 0.06, 3.8], '#8a6a30'); return;
        }
        var breathe = Math.sin(t * 0.7) * 0.012, near = nearest(ctx, spec.p, 15), look = 0;
        if (near) look = clamp(wrap(Math.atan2(near.pos[0] - spec.p[0], near.pos[2] - spec.p[2]) - spec.yaw), -0.7, 0.7) * 0.6;
        var f = child(frame(spec.p, spec.yaw, 1), [0, 0, -2.0 * (1 - k)], 0, 0, 0);
        drawGolem(pen, f, { t: t, sit: 1 - smooth(k), lit: 0.1 + lit * 0.9, nod: lerp(0.34, -0.1, smooth(k * 1.3)) + breathe * 4, look: look * (0.4 + lit), lean: breathe, snowy: 0, bird: lit > 0.5 ? 1 : (Math.sin(t * 0.13) > 0 ? 1 : 0) });
      } };
    });

    // ============================================================== light
    reg('lanterns', function (spec, ctx) {
      var pts = spec.pts || [spec.p], mid = [0, 0, 0], reach = 0;
      pts.forEach(function (p) { for (var i = 0; i < 3; i++) mid[i] += p[i] / pts.length; }); pts.forEach(function (p) { reach = Math.max(reach, W.dist(p, mid)); });
      var tint = ['#ffb648', '#ff5a6a', '#5ab0ff', '#7ae87a', '#ffe07a'];
      return { radius: reach + 12, at: mid, draw: function (pen, t) {
        for (var i = 0; i < pts.length; i++) {
          var p = pts[i], far = pen.away(p); if (far > 210) continue;
          var sh = tremble(ctx, p, t), a = Math.sin(t * 1.25 + i * 1.9) * 0.07 + Math.sin(t * 8.3 + i) * 0.34 * sh, b = Math.cos(t * 1.1 + i * 2.3) * 0.05 + Math.cos(t * 7.1 + i * 2) * 0.28 * sh;
          var f = child(frame(p, i * 0.8, spec.small ? 0.72 : 1), [0, 0, 0], a, 0, b), c = spec.small ? tint[(i + (spec.seed || 0)) % 5] : HONEY, fl = 0.9 + 0.1 * Math.sin(t * 11 + i * 5) * Math.sin(t * 6.1 + i);
          pen.part(f, 'box', [0, -0.35, 0], [0.07, 0.7, 0.07], IRON, { m: 'metal' }); pen.part(f, 'box', [0, -1.5, 0], [0.94, 1.3, 0.94], c, { m: 'neon', a: 0.96 * fl });
          pen.part(f, 'cone', [0, -0.66, 0], [1.5, 0.5, 1.5], IRON, { m: 'metal' }); pen.part(f, 'box', [0, -2.2, 0], [1.14, 0.16, 1.14], IRON, { m: 'metal' });
          if (far < 90) { [[-1, -1], [1, -1], [-1, 1], [1, 1]].forEach(function (q) { pen.part(f, 'box', [q[0] * 0.47, -1.5, q[1] * 0.47], [0.1, 1.34, 0.1], IRON, { m: 'metal' }); }); pen.part(f, 'sph', [0, -1.5, 0], [4.4, 4.4, 4.4], c, { m: 'neon', a: 0.085 * fl }); }
        }
      } };
    });
    reg('fires', function (spec) {
      var pts = spec.pts || [spec.p], s = spec.s || 1.5;
      return { radius: 160, draw: function (pen, t) {
        for (var i = 0; i < pts.length; i++) {
          var p = pts[i]; if (pen.away(p) > 120) continue;
          for (var k = 0; k < 5; k++) flame(pen, [p[0] + Math.sin(k * 2.4) * s * 0.34, p[1], p[2] + Math.cos(k * 2.4) * s * 0.34], s * (0.7 + 0.5 * hash(k + i * 7)), t, k * 1.9 + i + (spec.seed || 0));
          if (spec.sparks) for (k = 0; k < 8; k++) { var a = (t * 0.6 + k / 8) % 1, f = frame([p[0] + Math.sin(k * 5 + t) * a * 1.6, p[1] + a * 6.5, p[2] + Math.cos(k * 3 + t * 1.3) * a * 1.6], 0, 1); pen.part(f, 'box', [0, 0, 0], [0.12, 0.12, 0.12], '#ffd27a', { m: 'neon', a: 1 - a }); }
        }
      } };
    });
    reg('furnace', function (spec) {
      var k0 = spec.hue || 0;
      return { radius: 20, draw: function (pen, t) {
        var step = Math.floor(t / 5 + k0), c = RAINBOW[((step % 6) + 6) % 6], f = frame(spec.p, spec.yaw || 0, 1), z = spec.hue ? 0.7 : 1.6;
        for (var k = 0; k < 4; k++) { var h = 1.0 + 0.5 * Math.sin(t * (7 + k) + k * 2); pen.part(f, 'cone', [(k - 1.5) * 0.42, 1.0 + h / 2, z + 0.1 * (k % 2)], [0.5, h, 0.4], c, { m: 'neon' }); }
        pen.part(f, 'cone', [0, 1.5, z + 0.24], [0.5, 1.0, 0.3], '#fff4d0', { m: 'neon' });
        pen.part(f, 'sph', [0, 1.7, z + 0.3], [5.2, 4.6, 3.6], c, { m: 'neon', a: 0.11 + 0.03 * Math.sin(t * 9) });
        for (k = 0; k < 4; k++) { var a = (t * 0.3 + k / 4) % 1; pen.part(f, 'sph', [Math.sin(k * 2 + t) * 0.6, 3.2 + a * 5.5, z + a * 1.2], [0.7 + a * 1.6, 0.6 + a * 1.3, 0.7 + a * 1.6], c, { a: 0.3 * (1 - a) }); }
      } };
    });
    reg('crystals', function (spec) {
      var pts = spec.pts, cols = spec.cols || [];
      return { radius: 40, draw: function (pen, t) {
        for (var i = 0; i < pts.length; i++) {
          var p = pts[i], c = cols[i] || '#7ad0ff', b = 0.5 + 0.5 * Math.sin(t * 0.9 + i * 1.7); if (pen.away(p) > 90) continue;
          pen.part(frame(p, 0, 1), 'sph', [0, 0.6, 0], [7, 7, 7], c, { m: 'neon', a: 0.05 + 0.06 * b });
          for (var k = 0; k < 5; k++) { var a = (t * 0.16 + k * 0.2 + i * 0.13) % 1, w = k * 2.3 + i; pen.part(frame([p[0] + Math.sin(w + a * 3) * 1.8, p[1] - 1 + a * 7, p[2] + Math.cos(w + a * 3) * 1.8], t + k, 1), 'box', [0, 0, 0], [0.16, 0.16, 0.16], c, { m: 'neon', a: Math.sin(a * Math.PI) }); }
        }
      } };
    });
    reg('lamplighter', function (spec) {
      var path = spec.path, lamps = spec.lamps_path || [], len = W.pathLength(path), v = 3.2, rest = 3, T0 = len / v + rest, step = W.strider(len, 0.5);
      // where on the way each lamp is nearest
      var when = lamps.map(function (l) { var best = 0, bd = 1e9; for (var k = 0; k <= 60; k++) { var q = along(path, k / 60), d = Math.hypot(q[0] - l[0], q[2] - l[2]); if (d < bd) { bd = d; best = k / 60 * len / v; } } return best; });
      return { radius: 60, draw: function (pen, t) {
        var c = t % (T0 * 2), d = Math.min(len, c * v), back = c > T0, q;
        if (back) d = len - Math.min(len, (c - T0) * v);
        q = along(path, d / len); var a = along(path, clamp((d - 1.4) / len, 0, 1)), b = along(path, clamp((d + 1.4) / len, 0, 1)), yaw = Math.atan2(b[0] - a[0], b[2] - a[2]) + (back ? Math.PI : 0);
        var moving = back ? c - T0 < len / v : c < len / v, o = moving ? step(d) : pose('idle', t, 3), f = frame([q[0], q[1], q[2]], yaw, 1);
        o = mix(o, role('watchman'), { t: t, aimR: [-0.9, 2.5, 1.3], hold: function (p2, h) { p2.part(h, 'box', [0, 2.3, 0.2], [0.12, 6.4, 0.12], OAK); flame(p2, point(h, [0, 5.5, 0.2]), 0.9, t, 2); } });
        person(pen, f, o);
        // each lamp dips as they come up to it, and is brighter for having been seen to
        lamps.forEach(function (l, i) {
          var due = Math.abs((back ? len / v - (c - T0) : c) - when[i]), k = due < 1.2 ? 0.2 + due * 0.66 : 1, fl = 0.92 + 0.08 * Math.sin(t * 9 + i * 3);
          pen.part(frame(l, 0, 1), 'sph', [0, 0, 0], [6.2, 6.2, 6.2], HONEY, { m: 'neon', a: 0.11 * k * fl }); if (due < 1.0) flame(pen, [l[0], l[1] + 0.5, l[2]], 1.4 - due, t, i);
        });
      } };
    });

    // ======================================================= the laboratories
    // a glass pipe down a line of points, with something bright running in it
    function tube(pen, f, pts, colour, t, n) {
      var w = pts.map(function (p) { return point(f, p); });
      for (var i = 0; i < w.length - 1; i++) pen.rod(w[i], w[i + 1], 0.34, '#d8f0ff', { m: 'glass', a: 0.4 });
      for (i = 0; i < (n || 3); i++) { var q = along(w, (t * 0.22 + i / (n || 3)) % 1); pen.part(frame([q[0], q[1], q[2]], 0, 1), 'sph', [0, 0, 0], [0.3, 0.3, 0.3], colour, { m: 'neon' }); }
    }
    function bubbles(pen, f, r, h, n, colour, t, s) {
      for (var k = 0; k < n; k++) { var a = (t * (0.5 + 0.2 * hash(k)) + k / n) % 1, w = k * 2.4; pen.part(f, 'sph', [Math.sin(w) * r * (0.3 + 0.6 * hash(k * 3)), a * h, Math.cos(w) * r * (0.3 + 0.6 * hash(k * 5))], [s, s, s], colour, { m: 'neon', a: 0.9 * (1 - a * a) }); }
    }
    reg('still', function (spec) {
      return { radius: 22, draw: function (pen, t) {
        var f = frame(spec.p, 0, 1);
        for (var k = 0; k < 4; k++) {
          var a = Math.PI / 4 + k * Math.PI / 2, s = Math.sin(a), c = Math.cos(a), col = RAINBOW[(k + Math.floor(t / 7)) % 6];
          tube(pen, f, [[s * 1.1, 9.3, c * 1.1], [s * 2.4, 9.5, c * 2.4], [s * 3.3, 8.2, c * 3.3], [s * 3.3, 3.5, c * 3.3]], col, t + k, 4);
          pen.part(f, 'sph', [s * 3.3, 2.8, c * 3.3], [1.7, 1.6, 1.7], '#e6f6ff', { m: 'glass', a: 0.38 }); pen.part(f, 'sph', [s * 3.3, 2.62, c * 3.3], [1.4, 1.0, 1.4], col, { m: 'neon', a: 0.95 });
          bubbles(pen, child(f, [s * 3.3, 2.5, c * 3.3], 0, 0, 0), 0.5, 0.9, 3, '#ffffff', t + k * 3, 0.12);
          pen.part(f, 'sph', [s * 3.3, 2.8, c * 3.3], [4, 4, 4], col, { m: 'neon', a: 0.07 });
        }
        // the coil round its copper hat, and the needle that nobody dares read
        for (k = 0; k < 3; k++) hoop(pen, child(f, [0, 8.3 + k * 0.5, 0], Math.PI / 2, 0, 0), 2.3 - k * 0.42, 0.16, 0.16, '#e8a060', 14, { m: 'metal' });
        var g = child(f, [0, 6.6, 2.62], 0, 0, 0); pen.part(g, 'cyl', [0, 0, 0], [1.3, 0.16, 1.3], CREAM, { rx: Math.PI / 2 }); pen.part(child(g, [0, 0, 0.12], 0, 0, -1.1 + Math.sin(t * 9) * 0.07 + Math.sin(t * 0.6) * 0.3), 'box', [0, 0.26, 0], [0.08, 0.54, 0.04], CHERRY);
      } };
    });
    /* Somebody very small in a jar.  They have been waiting all day for a face at the glass. */
    reg('homunculus', function (spec, ctx) {
      return { radius: 9, draw: function (pen, t) {
        if (pen.away(spec.p) > 70) return;
        var near = nearest(ctx, spec.p, 13), yaw = spec.yaw || 0, o;
        if (near) yaw = Math.atan2(near.pos[0] - spec.p[0], near.pos[2] - spec.p[2]);
        var f = frame(spec.p, yaw, 0.37), c = t % 6;
        if (near && c < 3.6) o = mix(pose('wave', t, -1), { bob: Math.abs(Math.sin(t * 6)) * 0.5, nod: -0.25 });
        else if (near) o = { aimL: [0.6, 1.9, 1.4], aimR: [-0.6, 1.9, 1.4], lean: 0.12, nod: -0.3 };            // hands flat on the glass
        else o = { sit: 'ground', seat: 0, aimL: [0.5, 0.9, 1.5], aimR: [-0.5, 0.9, 1.5], nod: 0.5, hold: W.prop('book') };
        person(pen, f, mix(o, { hat: H.gol_bonnet, hatColour: '#2f9a6a', t: t }));
        pen.part(frame(spec.p, 0, 1), 'sph', [0, 1.1, 0], [3.4, 4.0, 3.4], '#a8ffcf', { m: 'neon', a: 0.1 });
        bubbles(pen, frame(spec.p, 0, 1), 0.6, 2.2, 4, '#d8ffe8', t, 0.1);
      } };
    });
    reg('croc', function (spec, ctx) {
      var tail = 0;
      return { radius: 14, blocks: true, update: function (dt) {
        // it only moves its tail when nobody is looking up at it
        var v = viewer(ctx), dx = spec.p[0] - v.eye[0], dy = spec.p[1] - v.eye[1], dz = spec.p[2] - v.eye[2], d = Math.hypot(dx, dy, dz) || 1, seen = (dx * v.dir[0] + dy * v.dir[1] + dz * v.dir[2]) / d;
        tail = Rigs.approach(tail, d < 40 && seen < 0.72 ? 1 : 0, 3, dt);
      }, draw: function (pen, t) {
        var f = child(frame(spec.p, spec.yaw || 0, 1), [0, 0, 0], 0, Math.sin(t * 0.4) * 0.12, Math.sin(t * 0.7) * 0.03), g = '#5f8a44', d = '#466a34', C = { dec: 'gol_scales', dw: 1 };
        pen.part(f, 'box', [0, 0, 0], [1.5, 1.0, 3.2], g, C); pen.part(f, 'box', [0, -0.44, 0], [1.3, 0.24, 3.0], '#d8d08a'); pen.part(f, 'box', [0, 0.06, 1.9], [1.1, 0.8, 0.9], g, C);
        pen.part(f, 'box', [0, 0.14, 2.9], [0.8, 0.34, 1.8], g, C); pen.part(child(f, [0, -0.1, 2.1], 0.14 + Math.max(0, Math.sin(t * 0.9)) * 0.07, 0, 0), 'box', [0, -0.06, 0.8], [0.72, 0.22, 1.7], '#c8c078');
        [-1, 1].forEach(function (s) {
          pen.part(f, 'box', [s * 0.34, 0.56, 1.9], [0.3, 0.3, 0.34], d); pen.part(f, 'box', [s * 0.44, 0.58, 2.06], [0.12, 0.16, 0.1], '#ffe24a', { m: 'neon' });
          for (var k = 0; k < 4; k++) pen.part(f, 'box', [s * 0.34, -0.06, 2.4 + k * 0.36], [0.08, 0.16, 0.1], '#fff8e8');
          [1.0, -1.1].forEach(function (z) { pen.part(f, 'box', [s * 1.0, -0.36, z], [0.9, 0.3, 0.4], d, { rz: s * -0.4 }); pen.part(f, 'box', [s * 1.4, -0.62, z + 0.1], [0.5, 0.14, 0.5], d); });
        });
        for (var i = 0; i < 6; i++) pen.part(f, 'box', [0, 0.6, 1.2 - i * 0.5], [0.3, 0.26, 0.3], d);
        var b = f, sw = Math.sin(t * 3.4) * 0.34 * tail; b = child(b, [0, 0, -1.6], 0, sw * 0.5, 0);
        for (i = 0; i < 4; i++) { var w = 1.1 - i * 0.24; pen.part(b, 'box', [0, 0, -0.44], [w, w * 0.7, 1.0], i % 2 ? g : d, C); b = child(b, [0, 0, -0.84], 0, sw, 0); }
        [1.1, -1.1].forEach(function (z) { var a = point(f, [0, 0.5, z]); pen.rod(a, [a[0], spec.p[1] + 2.2, a[2]], 0.08, IRON, { m: 'metal' }, 'box'); });
      } };
    });
    reg('cauldron', function (spec) {
      return { radius: 14, draw: function (pen, t) {
        var f = frame(spec.p, 0, 1), c = '#52e07a';
        for (var k = 0; k < 6; k++) { var a = (t * 0.7 + hash(k) * 3) % 1, s = 0.2 + a * 0.5; pen.part(f, 'sph', [Math.sin(k * 2.3) * 0.7, 0.05 + a * 0.16, Math.cos(k * 2.9) * 0.7], [s, s, s], '#9dffb8', { m: 'neon', a: a > 0.92 ? 0.3 : 1 }); }
        puff(pen, [spec.p[0], spec.p[1] + 0.3, spec.p[2]], t, { n: 5, rise: 4.6, spread: 0.7, size: 0.9, colour: c, a: 0.26, wind: [0, 0] });
        pen.part(f, 'sph', [0, 0.6, 0], [6, 4.6, 6], c, { m: 'neon', a: 0.08 });
        // the spoon that gets on with it by itself
        var w = t * 1.7, g = child(f, [Math.sin(w) * 0.72, 0.0, Math.cos(w) * 0.72], Math.cos(w) * 0.3, 0, -Math.sin(w) * 0.3); pen.part(g, 'cyl', [0, 1.1, 0], [0.18, 3.2, 0.18], OAK); pen.part(g, 'sph', [0, 2.7, 0], [0.3, 0.3, 0.3], OAK);
      } };
    });
    reg('brew', function (spec) {
      return { radius: 14, draw: function (pen, t) {
        var f = frame(spec.p, 0, 1);
        puff(pen, [spec.p[0], spec.p[1] + 3.4, spec.p[2]], t, { n: 4, rise: 2.0, spread: 0.3, size: 0.5, colour: '#fff6e6', a: 0.5, wind: [0, 0], rate: 0.5 });
        flame(pen, point(f, [-0.5, 0.05, 0]), 0.6, t, 1); flame(pen, point(f, [0.5, 0.05, 0]), 0.6, t, 2);
        pen.rod(point(f, [0.2, 1.0, 0.9]), point(f, [0.3, 1.1, 1.5]), 0.2, COPPER, { m: 'metal' }); pen.rod(point(f, [0.3, 1.1, 1.5]), point(f, [0.3, 0.8, 1.62]), 0.18, COPPER, { m: 'metal' });
        for (var k = 0; k < 3; k++) { var a = (t * 1.6 + k / 3) % 1; pen.part(f, 'sph', [0.3, 0.76 - a * 0.34, 1.62], [0.11, 0.16, 0.11], '#3a1a0c'); }
        pen.part(f, 'sph', [0, 1.1, 1.0], [0.34, 0.34, 0.1], CREAM); pen.part(child(f, [0, 1.1, 1.08], 0, 0, Math.sin(t * 5) * 0.4 - 0.5), 'box', [0, 0.06, 0], [0.04, 0.2, 0.03], CHERRY);
      } };
    });
    /* The very small golem at the sink: it has been told about being gentle, and is practising on the plates. */
    reg('dishes', function (spec, ctx) {
      return { radius: 9, draw: function (pen, t) {
        if (pen.away(spec.p) > 80) return;
        var f = frame(spec.p, spec.yaw || 0, 1), near = nearest(ctx, spec.p, 11), look = 0, c = t % 9;
        pen.part(f, 'box', [0, 0.55, -0.95], [1.5, 1.1, 1.3], OAK_L); pen.part(f, 'box', [0, 1.16, -0.95], [1.7, 0.14, 1.5], OAK);
        if (near && c > 5.5) look = clamp(wrap(Math.atan2(near.pos[0] - spec.p[0], near.pos[2] - spec.p[2]) - (spec.yaw || 0)), -1.3, 1.3);
        var g = child(f, [0, 1.22, -0.95 + Math.abs(Math.sin(t * 4)) * 0.03], 0, 0, 0, 0.235), sc = look ? 0 : Math.sin(t * 7) * 0.14;
        drawGolem(pen, g, { t: t, arm: 0.8 + sc * 0.3, arm2: 0.8 - sc * 0.3, look: look, nod: look ? -0.2 : 0.3, snowy: 0, bird: 0, lit: 0.9 });
        pen.part(f, 'cyl', [0.05 + sc, 3.5, 0.5], [1.1, 0.12, 1.1], '#f4f0e6', { rx: 1.1, rz: sc });       // the plate
        for (var k = 0; k < 7; k++) { var a = (t * 0.25 + k / 7) % 1, w = k * 1.9; pen.part(f, 'sph', [Math.sin(w + t) * 0.5, 3.0 + a * 2.6, 0.95 + Math.cos(w) * 0.6], [0.2 + 0.1 * (k % 3), 0.2 + 0.1 * (k % 3), 0.2 + 0.1 * (k % 3)], ['#dff4ff', '#ffe0f4', '#e0ffe8'][k % 3], { m: 'glass', a: 0.65 * (1 - a) }); }
        for (k = 0; k < 5; k++) pen.part(f, 'cyl', [1.55, 2.9 + k * 0.1, 0.95], [1.0, 0.07, 1.0], k % 2 ? '#f4f0e6' : '#a8c8e8');
      } };
    });
    /* The bookcase that is a door: shut while nobody is by, it swings out of the way for anybody who comes near. */
    reg('bookcase', function (spec, ctx) {
      var k = 0, was = 0;
      return { radius: 16, update: function (dt) {
        var on = nearest(ctx, [spec.p[0], spec.p[1], spec.p[2] + 0.0], 9) ? 1 : 0; if (on !== was) { was = on; if (ctx.sound) ctx.sound('wd_gol_creak', spec.p, 0.5); }
        k = Rigs.approach(k, on, 3.2, dt);
      }, draw: function (pen) {
        var w = spec.w || 5.4, h = spec.h || 8, f = child(frame([spec.p[0], spec.p[1], spec.p[2] - w / 2], 0, 1), [0, 0, 0], 0, smooth(k) * 1.72, 0);
        pen.part(f, 'box', [0.1, h / 2, w / 2], [0.9, h - 0.1, w - 0.1], OAK); pen.part(child(f, [0.57, h / 2, w / 2], 0, Math.PI / 2, 0), 'box', [0, 0, 0], [w - 0.4, h - 0.4, 0.1], '#3a2214', { dec: 'gol_books' });
        pen.part(child(f, [-0.37, h / 2, w / 2], 0, -Math.PI / 2, 0), 'box', [0, 0, 0], [w - 0.4, h - 0.4, 0.06], TIMBER, { dec: 'gol_planks' });
      } };
    });

    // ========================================================== the theatre
    function puppet(pen, f, o) {              // strings, a wooden head, a coat: nobody
      var c = o.c, sway = o.sway || 0, dead = o.dead || 0, g = child(f, [0, lerp(0, -0.3, dead), 0], dead * -1.45, 0, sway);
      pen.part(g, 'cone', [0, 1.1, 0], [1.5, 2.3, 1.2], c); pen.part(g, 'rbox', [0, 1.8, 0], [1.0, 0.8, 0.7], c); pen.part(g, 'sph', [0, 2.55, 0], [0.86, 0.9, 0.86], '#e8c090');
      pen.part(g, 'sph', [0, 2.5, 0.44], [0.16, 0.16, 0.2], o.nose || '#d87a5a');
      [-1, 1].forEach(function (s) {
        pen.part(g, 'box', [s * 0.18, 2.66, 0.4], [0.1, 0.12, 0.06], INK);
        var a = child(g, [s * 0.6, 2.0, 0], -(s < 0 ? o.r || 0.3 : o.l || 0.3), 0, s * 0.25); pen.part(a, 'rbox', [0, -0.45, 0], [0.3, 1.0, 0.3], c); pen.part(a, 'sph', [0, -1.0, 0], [0.34, 0.34, 0.34], '#e8c090'); if (s < 0 && o.hold) o.hold(a);
        pen.part(child(g, [s * 0.3, 0.3, 0], (o.step || 0) * s, 0, 0), 'box', [0, -0.1, 0.1], [0.3, 0.6, 0.5], INK);
      });
      if (o.hat === 'crown') pen.part(g, 'cyl', [0, 3.06, 0], [0.8, 0.34, 0.8], GOLD, { m: 'metal' });
      else if (o.hat === 'tall') pen.part(g, 'cone', [0, 3.4, 0], [1.0, 1.3, 1.0], o.hc || c);
      else if (o.hat === 'brim') { pen.part(g, 'cyl', [0, 2.94, 0], [1.3, 0.1, 1.3], o.hc || INK); pen.part(g, 'cyl', [0, 3.14, 0], [0.8, 0.44, 0.8], o.hc || INK); }
      else if (o.hat === 'bun') { pen.part(g, 'sph', [0, 3.0, -0.16], [0.8, 0.5, 0.7], o.hc || '#a85a24'); }
      if (o.up && !dead) [-0.5, 0.5].forEach(function (x) { pen.part(f, 'box', [x, 2.9 + o.up / 2, 0], [0.03, o.up, 0.03], '#e8e0d0'); });
      return g;
    }
    /* Tonight's tragedy, in twenty-six seconds.  The policeman always points at the same place: whoever is nearest. */
    reg('puppets', function (spec, ctx) {
      var was = -1;
      return { radius: 16, update: function (dt, t) { var c = t % 26, n = c < 8.2 ? 0 : c < 14 ? 1 : 2; if (n !== was) { if (was === 0 && ctx.sound) ctx.sound('wd_gol_puppet', spec.p, 0.5); was = n; } }, draw: function (pen, t) {
        if (pen.away(spec.p) > 90) return;
        var f = frame(spec.p, spec.yaw || 0, 1), c = t % 26, hop = Math.abs(Math.sin(t * 7)) * 0.16;
        function k(a, b) { return smooth((c - a) / (b - a)); }
        var bow = k(21, 22) * (1 - k(24, 25)), off = k(25, 26);
        var king = lerp(3.0, 0.3, k(0, 2)), dead = k(8, 8.5) * (1 - k(20, 20.8)), kv = lerp(king, 1.6, k(20, 21));
        puppet(pen, child(f, [kv + off * 5, 0.1 + (c < 2 ? hop : 0), 0.3], bow * 0.6, -0.5 + k(3, 4) * 0.5, 0, 0.92), { c: '#b8283a', hat: 'crown', dead: dead, up: 5, r: 0.5 + (c > 3 && c < 7 ? Math.sin(t * 5) * 0.5 : 0), step: c < 2 ? Math.sin(t * 9) * 0.6 : 0 });
        // the alchemist comes up behind him, and does it with the candlestick
        var vx = lerp(-4.6, -0.9, k(5, 7.4)); vx = lerp(vx, -3.4, k(9.5, 11)); var hit = k(7.6, 7.95) * (1 - k(8.3, 9));
        puppet(pen, child(f, [vx - off * 5, 0.1 + (c > 5 && c < 7.4 ? hop : 0), -0.3], bow * 0.6, c > 9 && c < 12 ? -1.2 : 1.1 * (1 - bow), 0, 0.92), { c: '#4a2a6a', hat: 'tall', up: 5, r: 0.6 + k(6.8, 7.4) * 2.0 * (1 - k(8.3, 9)) - hit * 1.6, l: 0.4, hold: function (a) { pen.part(a, 'cyl', [0, -1.3, 0.3], [0.12, 1.3, 0.12], GOLD, { m: 'metal', rx: Math.PI / 2 }); } });
        // the lady who finds him, and the watch
        var lx = lerp(5.4, 2.6, k(10, 11.6)); puppet(pen, child(f, [lx + off * 4, 0.1 + (c > 11.6 && c < 14 ? hop * 2 : 0), 0.9], bow * 0.6, -0.9 + bow * 0.9, 0, 0.86), { c: '#3a8ac8', hat: 'bun', up: 5, r: c > 11.6 && c < 15 ? 2.5 : 0.4, l: c > 11.6 && c < 15 ? 2.5 : 0.4 });
        var near = nearest(ctx, spec.p, 22), turn = 0, pt = k(16.5, 17.2) * (1 - k(20.5, 21)); if (near) turn = clamp(wrap(Math.atan2(near.pos[0] - spec.p[0], near.pos[2] - spec.p[2]) - (spec.yaw || 0)), -1.1, 1.1);
        var wx = lerp(-5.4, -1.0, k(12.6, 14.4)); puppet(pen, child(f, [wx - off * 4, 0.1 + (c > 12.6 && c < 14.4 ? hop : 0), 1.0], bow * 0.6 + k(14.6, 15) * 0.4 * (1 - k(16, 16.5)), lerp(0.9, turn, pt) * (1 - bow), 0, 0.92), { c: '#2a7a4a', hat: 'brim', up: 5, r: 0.5 + pt * 1.2, hold: function (a) { if (pt < 0.3) pen.part(a, 'torus', [0, -1.3, 0.1], [0.9, 0.4, 0.9], BRASS, { m: 'metal', rx: Math.PI / 2 }); } });
      } };
    });
    reg('hung', function (spec, ctx) {
      var n = spec.n || 5, L = spec.l || 8, cols = ['#b8283a', '#3a7ac8', '#2a8a5a', '#d8a030', '#7a4ab0', '#c8642a', '#3a3a4a'], hats = ['crown', 'tall', 'bun', 'brim'];
      return { radius: 14, draw: function (pen, t) {
        if (pen.away(spec.p) > 80) return;
        for (var i = 0; i < n; i++) {
          var z = (i - (n - 1) / 2) * L / n, k = i + (spec.seed || 0), p = [spec.p[0], spec.p[1], spec.p[2] + z], near = nearest(ctx, p, 12), yaw = hash(k) * 1.4 - 0.7 + Math.PI / 2;
          if (near && k % 3 === 1) yaw = Math.atan2(near.pos[0] - p[0], near.pos[2] - p[2]);                 // some of them look round
          var s = Math.sin(t * 0.9 + k * 1.7) * 0.06 + tremble(ctx, p, t) * Math.sin(t * 9 + k) * 0.25, f = child(frame(p, yaw, 1), [0, 0, 0], 0, 0, s);
          puppet(pen, child(f, [0, -2.5, 0], 0, 0, 0, 0.62), { c: cols[k % 7], hat: hats[k % 4], hc: cols[(k + 3) % 7], up: 1.0, r: 0.1, l: 0.1, nose: k % 2 ? '#d87a5a' : '#c83a3a' });
        }
      } };
    });

    // ================================================ glass, and the mill
    reg('blower', function (spec) {
      var cols = ['#ff5a6a', '#4affa0', '#5ab0ff', '#ffc050', '#d080ff'];
      return { radius: 22, draw: function (pen, t) {
        var c = t % 16, n = Math.floor(t / 16) % 5, hot = c < 5 || c > 15, yaw = lerp(1.17, -0.5, smooth((c - 5) / 1.0) * (1 - smooth((c - 15) / 1.0))), f = frame(spec.p, yaw, 1);
        var grow = clamp((c - 6) / 7, 0, 1), blow = c > 6 && c < 13, tipD = hot ? 0.1 : 0.62, o = mix(pose('idle', t, 2), role('apprentice'), { t: t });
        // the pipe: from the lips out and down, or level into the fire
        if (hot) { o.aimR = [-0.5, 1.5, 1.7]; o.aimL = [0.5, 1.4, 1.9]; o.lean = 0.14; } else { o.aimR = [-0.2, 2.2, 1.5]; o.aimL = [0.2, 1.7, 1.7]; o.nod = 0.25; o.lean = blow ? 0.1 + Math.sin(t * 2) * 0.05 : 0; }
        person(pen, f, o);
        var g = child(f, [0, hot ? 3.6 : 4.45, hot ? 1.5 : 1.0], tipD, 0, 0); pen.part(g, 'cyl', [0, 0, 1.9], [0.16, 4.0, 0.16], '#9aa0b0', { m: 'metal', rx: Math.PI / 2 });
        var s = hot ? 0.7 : 0.7 + grow * 1.9, glow = hot ? 1 : 1 - grow, e = child(g, [0, 0, 3.9 + s * 0.42], 0, 0, t * 2.4);
        if (c < 14.2 || c > 15) { pen.part(e, 'sph', [0, 0, 0], [s, s, s * 1.15], cols[n], { m: 'glass', a: 0.62 }); if (glow > 0.02) pen.part(e, 'sph', [0, 0, 0], [s * 0.96, s * 0.96, s * 1.1], '#ff8a2a', { m: 'neon', a: 0.95 * glow }); if (glow > 0.3) pen.part(e, 'sph', [0, 0, 0], [s * 3, s * 3, s * 3], '#ff8a2a', { m: 'neon', a: 0.1 }); }
      } };
    });
    reg('baubles', function (spec, ctx) {
      var cols = ['#ff4a5a', '#ffb040', '#4aff9a', '#4aa0ff', '#c86aff', '#fff0b0'];
      return { radius: 16, draw: function (pen, t) {
        if (pen.away(spec.p) > 100) return;
        for (var i = 0; i < 16; i++) {
          var x = (i % 4 - 1.5) * 2.1 + hash(i) * 0.8, z = ((i >> 2) - 1.5) * 2.9 + hash(i * 3) * 0.8, l = 1.2 + hash(i * 7) * 2.8, p = [spec.p[0] + x, spec.p[1], spec.p[2] + z], a = Math.sin(t * 0.8 + i) * 0.03 + tremble(ctx, p, t) * 0.16 * Math.sin(t * 8 + i), f = child(frame(p, t * 0.3 + i, 1), [0, 0, 0], a, 0, a * 0.7), s = 0.8 + hash(i * 11) * 0.7, c = cols[i % 6];
          pen.part(f, 'box', [0, -l / 2, 0], [0.03, l, 0.03], '#d8d0c0'); pen.part(f, 'sph', [0, -l - s * 0.5, 0], [s, s, s], c, { m: 'glass', a: 0.78 }); pen.part(f, 'sph', [0, -l - s * 0.5, 0], [s * 0.5, s * 0.5, s * 0.5], '#ffffff', { m: 'neon', a: 0.35 + 0.35 * Math.sin(t * 2 + i * 2) }); pen.part(f, 'cyl', [0, -l + 0.02, 0], [0.22, 0.16, 0.22], GOLD, { m: 'metal' });
        }
      } };
    });
    reg('wheel', function (spec) {
      return { radius: 26, draw: function (pen, t) {
        var R = spec.r || 7.6, f = child(frame(spec.p, 0, 1), [0, 0, 0], t * 0.34, 0, 0), n = 14;
        pen.part(f, 'cyl', [0, 0, 0], [1.3, 5.6, 1.3], TIMBER, { rz: Math.PI / 2 }); [-1, 1].forEach(function (s) { hoop(pen, child(f, [s * 1.15, 0, 0], 0, Math.PI / 2, 0), R - 0.5, 0.9, 0.3, OAK, n); });
        for (var k = 0; k < n; k++) {
          var g = child(f, [0, 0, 0], k / n * TAU, 0, 0); pen.part(g, 'box', [0, R - 0.7, 0], [2.2, 1.9, 0.24], k % 2 ? OAK_L : OAK); pen.part(g, 'box', [0, R + 0.12, 0.05], [2.2, 0.24, 0.5], SNOW);
          if (k % 2 === 0) [-1, 1].forEach(function (s) { pen.part(g, 'box', [s * 1.1, R * 0.46, 0], [0.3, R * 0.92, 0.5], TIMBER); });
          pen.part(g, 'cone', [0.7 * (k % 2 ? 1 : -1), R - 2.2, 0], [0.3, 1.5, 0.3], ICE, { m: 'glass', a: 0.85, rx: Math.PI });
        }
        // the water it turns in, working under its broken ice
        for (k = 0; k < 6; k++) { var a = (t * 0.5 + k / 6) % 1, q = frame([spec.p[0] + Math.sin(k * 3) * 0.8, 0.12, spec.p[2] - 6.4 + a * 12.8], 0, 1); pen.part(q, 'sph', [0, 0, 0], [1.7, 0.16, 1.2], '#d8f2ff', { a: 0.55 * Math.sin(a * Math.PI) }); }
      } };
    });
    reg('gears', function (spec) {
      return { radius: 24, draw: function (pen, t) {
        var f = frame(spec.p, 0, 1), a = t * 0.34, st = spec.stone || [4.4, 12.3, -2.4];
        // the pit wheel, on edge; the wallower it turns; the shaft up through the floor; the stone
        pen.part(f, 'cyl', [0, 4.6, 0], [0.9, 11.4, 0.9], TIMBER, { rx: Math.PI / 2 }); pen.part(f, 'cyl', [-1.6, 4.6, 0], [0.9, 2.8, 0.9], TIMBER, { rz: Math.PI / 2 });
        pen.part(child(f, [0, 4.6, 0], a, 0, 0), 'cog', [0, 0, 0], [8.0, 8.0, 5.0], OAK, { ry: Math.PI / 2 }); pen.part(child(f, [0.5, 4.6, 0], a, 0, 0), 'cog', [0, 0, 0], [4.6, 4.6, 3.0], BRASS, { m: 'metal', ry: Math.PI / 2 });
        var w = child(f, [st[0], 0, 0], 0, a * 2.0, 0); pen.part(w, 'cyl', [0, 5.0, 0], [0.9, 8.6, 0.9], TIMBER); pen.part(w, 'cog', [0, 7.9, 0], [7.0, 7.0, 4.4], OAK_L, { rx: Math.PI / 2 }); pen.part(w, 'cog', [0, 8.8, 0], [3.6, 3.6, 2.6], IRON, { m: 'metal', rx: Math.PI / 2 });
        var s = child(f, [st[0], 0, st[2] - 0.5], 0, -a * 3.4, 0); pen.part(s, 'cog', [0, 8.8, 0], [2.6, 2.6, 2.6], BRASS, { m: 'metal', rx: Math.PI / 2 });
        var r = child(f, st, 0, a * 3.4, 0); pen.part(r, 'cyl', [0, 0, 0], [5.2, 1.1, 5.2], '#c8c4bc', { dec: 'gol_millstone' }); pen.part(r, 'box', [0, 0.62, 0], [3.6, 0.2, 0.5], IRON, { m: 'metal' }); pen.part(r, 'cyl', [0, 0.9, 0], [0.5, 1.2, 0.5], IRON, { m: 'metal' });
        for (var k = 0; k < 6; k++) { var q = (t * 1.1 + k / 6) % 1; pen.part(f, 'box', [st[0] + Math.sin(k * 4) * 0.2, st[1] + 1.9 - q * 1.2, st[2] + Math.cos(k * 5) * 0.2], [0.16, 0.16, 0.16], '#6a3a1c'); }
        puff(pen, point(f, [st[0] + 2.8, st[1] - 0.6, st[2]]), t, { n: 3, rise: 1.6, spread: 0.6, size: 0.7, colour: '#c8a888', a: 0.3, wind: [0.4, 0] });
        // the hoist's chain, a sack going up and down on it
        var h = (Math.sin(t * 0.35) * 0.5 + 0.5) * 4.6; pen.part(f, 'rbox', [13.0, 10.9 + h, -10.8], [1.9, 2.2, 1.7], '#c8b088'); pen.part(f, 'box', [13.0, 12.1 + h, -10.8], [0.5, 0.3, 0.5], IRON, { m: 'metal' });
      } };
    });

    // ========================================================= the castle
    reg('armillary', function (spec) {
      return { radius: 40, draw: function (pen, t) {
        var R = spec.r || 8, f = frame(spec.p, 0, 1), far = pen.away(spec.p) > 120, n = far ? 14 : 26, B = { m: 'metal' }, G = child(f, [0, 0, 0], 0, 0, 0.41);
        hoop(pen, child(f, [0, 0, 0], Math.PI / 2, 0, 0), R * 1.06, 0.4, 0.9, VERDI, n, B);                          // the horizon, on its four arms
        [[-1, -1], [1, -1], [-1, 1], [1, 1]].forEach(function (s) { pen.rod(point(f, [s[0] * 9.6, -4.6, s[1] * 8.0]), point(f, [s[0] * R * 0.75, -0.2, s[1] * R * 0.75]), 0.6, VERDI, B, 'box'); });
        hoop(pen, child(G, [0, 0, 0], 0, 0, 0), R, 0.36, 0.7, BRASS, n, B);                                            // the meridian, leaning as the world leans
        var S = child(G, [0, 0, 0], 0, t * 0.1, 0);                                                                     // and everything that turns in it
        hoop(pen, child(S, [0, 0, 0], Math.PI / 2, 0, 0), R * 0.94, 0.3, 0.6, GOLD, n, B);
        hoop(pen, child(S, [0, R * 0.38, 0], Math.PI / 2, 0, 0), R * 0.86, 0.22, 0.4, COPPER, n, B); hoop(pen, child(S, [0, -R * 0.38, 0], Math.PI / 2, 0, 0), R * 0.86, 0.22, 0.4, COPPER, n, B);
        hoop(pen, child(S, [0, 0, 0], 0, 0.3, 0), R * 0.94, 0.26, 0.5, BRASS, n, B);
        var E = child(S, [0, 0, 0], Math.PI / 2 + 0.41, 0, 0); hoop(pen, E, R * 0.9, 0.3, 1.5, '#2a4a9a', n);
        for (var k = 0; k < 12; k++) { var a = k / 12 * TAU; pen.part(E, 'star', [Math.cos(a) * R * 0.87, Math.sin(a) * R * 0.87, 0], [0.9, 0.9, 0.3], '#ffe07a', { m: 'neon', ry: Math.PI / 2, rx: 0 }); }
        pen.part(G, 'cyl', [0, 0, 0], [0.22, R * 2, 0.22], IRON, B);
        // the sun on the ecliptic, the planets on their wires, the earth in the middle (they would not hear otherwise)
        var su = t * 0.16, sp = point(E, [Math.cos(su) * R * 0.66, Math.sin(su) * R * 0.66, 0]); pen.part(frame(sp, 0, 1), 'sph', [0, 0, 0], [1.9, 1.9, 1.9], '#ffce4a', { m: 'neon' }); pen.part(frame(sp, 0, 1), 'sph', [0, 0, 0], [4.6, 4.6, 4.6], '#ffce4a', { m: 'neon', a: 0.13 });
        [[0.5, 0.31, 0.6, '#e8d8b0'], [0.4, -0.23, 0.9, '#ff8a5a'], [0.3, 0.52, 0.5, '#9ad0ff'], [0.56, 0.12, 1.1, '#e0b070']].forEach(function (q, i) { var b = t * q[1] + i * 2; pen.part(E, 'sph', [Math.cos(b) * R * q[0], Math.sin(b) * R * q[0], 0], [q[2], q[2], q[2]], q[3]); });
        pen.part(child(G, [0, 0, 0], 0, t * 0.5, 0), 'sph', [0, 0, 0], [2.2, 2.2, 2.2], '#5a9ac8', { dec: 'gol_globe', dw: 1 });
      } };
    });
    /* The stars come out while the lamps are being lit: a few hundred, one constellation nobody else draws, one that falls. */
    reg('stars', function (spec) {
      var S = [], i; for (i = 0; i < 90; i++) { var a = hash(i) * TAU, e = 0.28 + hash(i * 3.3) * 1.0; S.push([Math.sin(a) * Math.cos(e) * 330, Math.sin(e) * 330, Math.cos(a) * Math.cos(e) * 330, 0.8 + hash(i * 7.7) * 1.6]); }
      // the Guardian, over the castle: a great square body, two long arms, one bright star in its brow
      var G = [[0, 10], [-7, 4], [7, 4], [-7, -9], [7, -9], [-13, 2], [13, 2], [-15, -7], [15, -7], [-5, -19], [5, -19], [0, 17]], L = [[11, 0], [0, 1], [0, 2], [1, 3], [2, 4], [3, 4], [1, 5], [2, 6], [5, 7], [6, 8], [3, 9], [4, 10]];
      var gf = null;
      return { radius: 500, draw: function (pen, t) {
        for (i = 0; i < S.length; i++) { var s = S[i], w = s[3] * (0.75 + 0.25 * Math.sin(t * (1 + hash(i)) * 2 + i)); pen.part(frame([spec.p[0] + s[0], spec.p[1] + s[1], spec.p[2] + s[2]], 0, 1), 'box', [0, 0, 0], [w, w, w], i % 5 ? '#e8eeff' : '#ffe8c0', { m: 'neon', a: 0.85, rx: 0.8, ry: 0.8 }); }
        if (!gf) gf = child(frame([spec.p[0] + 40, spec.p[1] + 168, spec.p[2] - 270], 0, 2.5), [0, 0, 0], 0.55, 0, 0.16);
        G.forEach(function (q, k) { var z = (k === 11 ? 1.9 : 1.0) * (0.85 + 0.15 * Math.sin(t * 2.3 + k)); pen.part(gf, 'box', [q[0], q[1], 0], [z, z, z], k === 11 ? '#ffe07a' : '#ffffff', { m: 'neon', rz: 0.8 }); });
        L.forEach(function (q) { pen.rod(point(gf, [G[q[0]][0], G[q[0]][1], 0]), point(gf, [G[q[1]][0], G[q[1]][1], 0]), 0.36, '#a8b8e8', { m: 'neon', a: 0.3 }, 'box'); });
        var c = t % 23; if (c < 1.1) { var d = hash(Math.floor(t / 23)) * 120 - 60, h = child(frame([spec.p[0] + d + c * 130, spec.p[1] + 190 - c * 60, spec.p[2] - 230], 0, 1), [0, 0, 0], 0, 0, -0.43); pen.part(h, 'box', [-9, 0, 0], [22, 0.5, 0.5], '#ffffff', { m: 'neon', a: 0.7 * Math.sin(c / 1.1 * Math.PI) }); }
      } };
    });
    reg('galleon', function (spec, ctx) {
      var was = 0;
      return { radius: 14, update: function (dt, t) { var c = t % 20, f = c > 9 && c < 9.4 ? 1 : 0; if (f && !was) loud(ctx, 'wd_gol_pop', spec.p, 0.5); was = f; }, draw: function (pen, t) {
        if (pen.away(spec.p) > 90) return;
        // it sails the length of the table, turns, fires its guns for the Emperor's supper, and sails back
        var L = (spec.l || 8.4) / 2, c = t % 20, u = c < 8 ? c / 8 : c < 10 ? 1 : c < 18 ? 1 - (c - 10) / 8 : 0, x = lerp(-L, L, smooth(u)), turn = c < 8 ? 0 : c < 10 ? smooth((c - 8) / 2) * Math.PI : c < 18 ? Math.PI : Math.PI + smooth((c - 18) / 2) * Math.PI;
        var f = child(frame([spec.p[0] + x, spec.p[1], spec.p[2]], Math.PI / 2 + turn, 1), [0, 0.1 + Math.sin(t * 2.2) * 0.06, 0], Math.sin(t * 2.2) * 0.06, 0, Math.sin(t * 1.6) * 0.05);
        pen.part(f, 'rbox', [0, 0.5, 0], [0.9, 0.8, 2.8], '#a8743a'); pen.part(f, 'rbox', [0, 1.0, -1.1], [0.8, 0.7, 0.9], CHERRY); pen.part(f, 'box', [0, 0.86, 0], [0.96, 0.1, 2.7], GOLD, { m: 'metal' }); pen.part(f, 'box', [0, 0.9, 1.8], [0.1, 0.1, 1.2], GOLD, { m: 'metal', rx: -0.3 });
        [[0.8, 2.2], [-0.1, 2.7], [-1.0, 1.9]].forEach(function (m, k) { pen.part(f, 'box', [0, 0.8 + m[1] / 2, m[0]], [0.08, m[1], 0.08], TIMBER); pen.part(f, 'rbox', [0, 0.8 + m[1] * 0.62, m[0] + 0.14], [1.5 - k * 0.2, m[1] * 0.5, 0.12], CREAM, { rx: 0.1 }); pen.part(f, 'box', [0, 0.9 + m[1], m[0] - 0.24 + Math.sin(t * 6 + k) * 0.03], [0.04, 0.24, 0.5], [CHERRY, '#3a70e8', CHERRY][k]); });
        for (var k = 0; k < 3; k++) { [-1, 1].forEach(function (s) { pen.part(f, 'cyl', [s * 0.5, 0.6, 0.6 - k * 0.5], [0.14, 0.3, 0.14], BRASS, { m: 'metal', rz: Math.PI / 2 }); }); }
        if (c > 9 && c < 10.6) for (k = 0; k < 3; k++) { var a = (c - 9) / 1.6; pen.part(f, 'sph', [0.7 + a * 1.1, 0.7 + a * 0.5, 0.6 - k * 0.5], [0.2 + a * 0.7, 0.2 + a * 0.6, 0.2 + a * 0.7], '#f0ece4', { a: 0.8 * (1 - a) }); }
        pen.part(f, 'box', [0, 0.16, -1.62], [0.1, 0.5, 0.1], BRASS, { m: 'metal' }); pen.part(child(f, [0, 0.2, -1.76], 0, 0, t * 3), 'box', [0, 0, 0], [0.7, 0.24, 0.08], BRASS, { m: 'metal' });      // its key
      } };
    });
    /* One of the six suits of armour is not empty.  It does its best. */
    reg('knight', function (spec, ctx) {
      var look = 0;
      return { radius: 9, update: function (dt) { var q = nearest(ctx, spec.p, 16), a = 0; if (q) a = clamp(wrap(Math.atan2(q.pos[0] - spec.p[0], q.pos[2] - spec.p[2]) - (spec.yaw || 0)), -1.3, 1.3); look = Rigs.approachAngle(look, a, 2.2, dt); }, draw: function (pen, t) {
        if (pen.away(spec.p) > 60) return;
        var f = child(frame(spec.p, spec.yaw || 0, 1), [0, 4.8, 0], 0, look, 0), sneeze = t % 17 < 0.35 ? Math.sin(t % 17 / 0.35 * Math.PI) : 0;
        var g = child(f, [0, 0, 0], sneeze * 0.3, 0, 0); pen.part(g, 'rbox', [0, 0.0, 0], [1.08, 1.18, 1.08], '#a8b0c0', { m: 'metal' }); pen.part(g, 'box', [0, 0.05, 0.54], [0.84, 0.18, 0.06], '#14161e');
        if (t % 5.3 > 0.16) [-1, 1].forEach(function (s) { pen.part(g, 'box', [s * 0.2, 0.05, 0.58], [0.14, 0.1, 0.03], '#fff4d0', { m: 'neon' }); });
        pen.part(g, 'cone', [0, 0.9, -0.1], [0.3, 0.8, 0.3], CHERRY, { rx: -0.3 });
      } };
    });
    reg('mouse', function (spec, ctx) {
      var k = 0;
      return { radius: 8, blocks: true, update: function (dt) { k = Rigs.approach(k, nearest(ctx, spec.p, 8.5) ? 0 : 1, 7, dt); }, draw: function (pen, t) {
        if (pen.away(spec.p) > 50) return;
        [[-0.4, 0, 0.5], [0.35, 0.1, 2.1], [0.0, -0.5, 4.0]].forEach(function (m, i) {
          var up = k * (Math.sin(t * 0.7 + m[2]) > -0.5 ? 1 : 0), f = child(frame([spec.p[0] + m[0], spec.p[1] - 0.6 + up * 0.55, spec.p[2] + m[1]], Math.sin(t * 0.9 + m[2]) * 0.9, 1), [0, 0, 0], 0, 0, 0, 0.8);
          pen.part(f, 'box', [0, 0.1, 0], [0.44, 0.7, 0.44], '#8a8494'); pen.part(f, 'box', [0, 0.54, 0.1], [0.46, 0.4, 0.5], '#9a94a4'); pen.part(f, 'box', [0, 0.48, 0.42], [0.16, 0.14, 0.14], '#f0a0b0');
          [-1, 1].forEach(function (s) { pen.part(f, 'box', [s * 0.24, 0.84, 0], [0.26, 0.28, 0.08], '#f0a0b0'); pen.part(f, 'box', [s * 0.13, 0.62, 0.36], [0.08, 0.1, 0.04], '#14101a'); });
          if (i === 1) pen.part(f, 'wedge', [0, 0.16, 0.44], [0.3, 0.26, 0.3], '#f4c430');                // and they have found the cheese
        });
      } };
    });
    reg('banner', function (spec, ctx) {
      var w = spec.w || 3, L = spec.l || 9, sd = spec.seed || 0;
      return { radius: 14, draw: function (pen, t) {
        var f = frame(spec.p, spec.yaw || 0, 1), n = 5, g = child(f, [0, 0, 0.3], 0, 0, 0), h = L / n, sh = tremble(ctx, spec.p, t);
        pen.part(f, 'cyl', [0, 0.1, 0.3], [0.24, w + 0.8, 0.24], GOLD, { m: 'metal', rz: Math.PI / 2 });
        for (var i = 0; i < n; i++) { g = child(g, [0, i ? -h : 0, 0], Math.sin(t * 1.5 + sd - i * 0.8) * (0.07 + 0.1 * sh) + (i ? 0 : 0.03), 0, 0); pen.part(g, 'box', [0, -h / 2, 0], [w, h + 0.06, 0.08], ['#b8283a', '#f4e6c2'][i % 2]); if (i === 1 || i === 3) pen.part(g, 'box', [0, -h / 2, 0.07], [h * 0.86, h * 0.86, 0.02], '#ffffff', { dec: i === 1 ? 'gol_glyph' : 'gol_glyph_gold', a: -1 }); }
        [-1, 1].forEach(function (s) { pen.part(g, 'wedge', [s * w * 0.25, -h - 0.5, 0], [0.08, 1.0, w * 0.5], '#b8283a', { rx: Math.PI, ry: s * Math.PI / 2 }); });
      } };
    });

    // ============================================================= the ice
    reg('underice', function (spec) {
      var X = spec.hx || 7, Z = spec.hz || 50;
      return { radius: 90, draw: function (pen, t) {
        for (var i = 0; i < 9; i++) {
          var big = i === 0, u = t * (big ? 0.03 : 0.05 + hash(i) * 0.05) + hash(i * 3) * 9, a = u * TAU, x = Math.sin(a * 1.0 + i) * X * (big ? 0.5 : 0.8), z = Math.sin(a * 0.37 + i * 2) * Z, x2 = Math.sin((a + 0.04) + i) * X * (big ? 0.5 : 0.8), z2 = Math.sin((a + 0.04) * 0.37 + i * 2) * Z, p = [spec.p[0] + x, spec.p[1], spec.p[2] + z];
          if (pen.away(p) > 110) continue;
          var f = frame(p, Math.atan2(x2 - x, z2 - z), big ? 2.6 : 0.8 + hash(i * 5) * 0.5), c = big ? '#1a3458' : ['#c8642a', '#2a5a7a', '#d8a04a'][i % 3], w = Math.sin(t * (big ? 1.4 : 5) + i) * 0.4;
          pen.part(f, 'sph', [0, 0, 0], [0.9, 0.05, 2.4], c, { a: 0.6 }); pen.part(child(f, [0, 0, -1.1], 0, w, 0), 'sph', [0, 0, -0.4], [0.7, 0.05, 1.1], c, { a: 0.55 });
          if (big) [-1, 1].forEach(function (s) { pen.part(f, 'sph', [s * 0.6, 0, 0.4], [0.9, 0.04, 0.5], c, { a: 0.5, ry: s * 0.6 }); });
        }
      } };
    });
    function skate(pen, x, y, z, yaw, phase, t, look) {
      var s = Math.sin(phase), o = mix(pose('walk', phase, 0.5), { lean: 0.34, aimL: [0.5, 0.9, -1.0], aimR: [-0.5, 0.9, -1.0], bob: 0.06, sway: s * 0.12, nod: -0.16 }), f = child(frame([x, y + 0.06, z], yaw, 1), [0, 0, 0], 0, 0, s * 0.07);
      var fr = person(pen, f, mix(o, look, { t: t })); void fr;
    }
    reg('skaters', function (spec) {
      var n = spec.n || 4, rx = spec.rx || 5, rz = spec.rz || 14, looks = [role('skater'), mix(role('skater'), { hatColour: '#3a8a5a', kit: [{ k: 'scarf', c: '#c83a4a' }] }), mix(role('lady'), {}), mix(role('skater'), { hatColour: '#3a5ac8', kit: [{ k: 'scarf', c: '#f4f0e6' }] })];
      return { radius: 30, draw: function (pen, t) {
        for (var i = 0; i < n; i++) {
          var a = t * 0.34 + i * TAU / n + Math.sin(t * 0.21 + i) * 0.3, pir = i === 2 ? smooth((Math.sin(t * 0.23) - 0.72) * 6) : 0;
          skate(pen, spec.p[0] + Math.sin(a) * rx, spec.p[1], spec.p[2] + Math.cos(a) * rz, Math.atan2(Math.cos(a) * rx, -Math.sin(a) * rz) + pir * t * 7, t * 2.6 + i * 1.7, t, looks[i % 4]);
          for (var k = 1; k < 5; k++) { var b = a - k * 0.045; pen.part(frame([spec.p[0] + Math.sin(b) * rx, spec.p[1] + 0.09, spec.p[2] + Math.cos(b) * rz], Math.atan2(Math.cos(b) * rx, -Math.sin(b) * rz), 1), 'box', [Math.sin(t * 2.6 + i * 1.7 - k) * 0.3, 0, 0], [0.08, 0.03, 0.8], '#ffffff', { a: 0.5 - k * 0.1 }); }
        }
      } };
    });
    reg('fisher', function (spec) {
      var h = spec.hole || [0, 0, -2];
      return { radius: 14, draw: function (pen, t) {
        var c = t % 21, bite = c > 15 && c < 17 ? Math.sin(t * 18) * 0.16 : 0, up = smooth((c - 17) / 0.8) * (1 - smooth((c - 20) / 1)), f = frame(spec.p, spec.yaw || 0, 1);
        var o = mix(pose('idle', t, 4), role('watchman'), { sit: 'chair', seat: 1.2, aimR: [-0.2, 1.3 + up * 0.8, 1.6], aimL: [0.3, 1.0 + up * 0.7, 1.5], t: t, nod: 0.3 - up * 0.5 }), fr = person(pen, f, o); if (!fr) return;
        var a = fr.hand.r.p, hole = [spec.p[0] + h[0], spec.p[1], spec.p[2] + h[2]], tip = [lerp(a[0], hole[0], 0.86), a[1] + 1.5 + up * 2.6 + bite, lerp(a[2], hole[2], 0.86)];
        pen.rod(a, tip, 0.1, OAK, null, 'box'); pen.rod(tip, [hole[0], up * 1.6 + 0.1, hole[2]], 0.03, '#f0f0f0', null, 'box');
        if (up > 0.05) { var g = child(frame([hole[0], up * 1.6 - 0.3, hole[2]], t * 3, 1), [0, 0, 0], 0, 0, 0); if (Math.floor(t / 21) % 3 === 2) { pen.part(g, 'rbox', [0, 0, 0], [0.5, 1.0, 0.5], '#5a3a24'); pen.part(g, 'rbox', [0, -0.5, 0.3], [0.5, 0.4, 1.0], '#5a3a24'); } else { pen.part(g, 'sph', [0, 0, 0], [0.34, 1.2, 0.6], '#9ab8c8', { m: 'metal' }); pen.part(g, 'wedge', [0, -0.7, 0], [0.1, 0.4, 0.5], '#7a98a8'); } } else pen.part(frame([hole[0], 0.14 + bite, hole[2]], 0, 1), 'sph', [0, 0, 0], [0.26, 0.3, 0.26], CHERRY);
      } };
    });
    reg('fall', function (spec) {
      return { radius: 40, draw: function (pen, t) {
        for (var k = 0; k < 12; k++) { var a = (t * 0.33 + hash(k)) % 1, x = (hash(k * 3) - 0.5) * 9.6; pen.part(frame([spec.p[0] + x, spec.p[1] + 20 - a * 20, spec.p[2] - 1.9], 0, 1), 'box', [0, 0, 0], [0.3, 2.4, 0.06], '#a8ecff', { m: 'neon', a: 0.5 * Math.sin(a * Math.PI) }); }
        for (k = 0; k < 16; k++) { var b = Math.max(0, Math.sin(t * 1.7 + k * 2.1)), s = b * b * b * 1.1; if (s > 0.05) pen.part(frame([spec.p[0] + (hash(k * 5) - 0.5) * 11, spec.p[1] + hash(k * 7) * 20, spec.p[2] + 0.5 + hash(k) * 0.6], t, 1), 'star', [0, 0, 0], [s, s, 0.1], '#ffffff', { m: 'neon' }); }
      } };
    });
    /* The old stone king on the bridge.  Nobody has ever seen his head move. */
    reg('statue', function (spec, ctx) {
      var yaw = 0;
      return { radius: 14, update: function (dt) {
        var v = viewer(ctx); if (!v) return;
        var dx = spec.p[0] - v.eye[0], dy = spec.p[1] - v.eye[1], dz = spec.p[2] - v.eye[2], d = Math.hypot(dx, dy, dz) || 1, seen = (dx * v.dir[0] + dy * v.dir[1] + dz * v.dir[2]) / d > 0.6;
        if (!seen && d < 60) { var was = yaw; yaw = Rigs.approachAngle(yaw, clamp(wrap(Math.atan2(-dx, -dz) - (spec.yaw || 0)), -1.45, 1.45), 2.4, dt); if (Math.abs(was - yaw) > 0.012 && ctx.sound && Math.random() < dt * 0.9) ctx.sound('wd_gol_stone', spec.p, 0.4); }
      }, draw: function (pen) {
        var f = child(frame(spec.p, spec.yaw || 0, 1), [0, 0, 0], 0, yaw, 0), c = '#9a94a0';
        pen.part(f, 'rbox', [0, 0, 0], [1.2, 1.4, 1.2], c); pen.part(f, 'rbox', [0, -0.5, 0.36], [0.9, 0.7, 0.7], '#8f8c9c'); pen.part(f, 'box', [0, 0.06, 0.68], [0.24, 0.44, 0.2], c); pen.part(f, 'box', [0, 0.32, 0.6], [1.0, 0.16, 0.16], '#8f8c9c');
        [-1, 1].forEach(function (s) { pen.part(f, 'box', [s * 0.28, 0.16, 0.6], [0.24, 0.14, 0.04], '#3a3644'); });
        for (var k = 0; k < 6; k++) { var a = k / 6 * TAU; pen.part(f, 'box', [Math.sin(a) * 0.52, 0.86, Math.cos(a) * 0.52], [0.24, 0.5, 0.16], '#8f8c9c', { ry: a }); } pen.part(f, 'box', [0, 0.72, 0], [1.1, 0.16, 1.1], SNOW);
      } };
    });

    // ============================================================= animals
    function bird(pen, f, c, o) {             // facing +z, its feet at the origin
      var w = o.fly ? Math.sin(o.fly) * 0.9 : 0, k = { dec: 'gol_feathers', dw: 1 };
      var b = child(f, [0, 0.55, 0], o.fly ? 0.15 : o.peck || 0, 0, 0);
      pen.part(b, 'box', [0, 0, 0], [0.6, 0.6, 1.1], c, k); pen.part(b, 'box', [0, 0.02, -0.85], [0.46, 0.14, 0.8], c, k); pen.part(b, 'box', [0, 0.46, 0.56], [0.46, 0.46, 0.5], o.head || c); pen.part(b, 'box', [0, 0.42, 0.94], [0.14, 0.14, 0.34], o.beak || '#3a3a44');
      [-1, 1].forEach(function (s) {
        pen.part(b, 'box', [s * 0.24, 0.54, 0.66], [0.04, 0.1, 0.1], '#f0f0e0');
        if (o.fly) { var g = child(b, [s * 0.3, 0.16, 0], 0, 0, s * w); pen.part(g, 'box', [s * 0.55, 0, 0], [1.1, 0.08, 0.9], c, k); pen.part(child(g, [s * 1.1, 0, 0], 0, 0, s * w * 0.6), 'box', [s * 0.45, 0, -0.1], [0.9, 0.06, 0.66], c); } else { pen.part(b, 'box', [s * 0.33, 0.02, -0.1], [0.1, 0.44, 1.1], c, k); pen.part(f, 'box', [s * 0.16, 0.12, 0.06], [0.08, 0.3, 0.08], '#3a3030'); }
      });
    }
    reg('crows', function (spec, ctx) {
      var pts = spec.pts || [spec.p], B = pts.map(function (p, i) { return { at: i, to: i, k: 1, wait: 3 + i * 2, face: i }; }), far = 0; pts.forEach(function (p) { far = Math.max(far, W.dist(p, spec.p)); });
      return { radius: far + 12, blocks: true, update: function (dt, t) {
        B.forEach(function (b, i) {
          if (b.k < 1) { b.k = Math.min(1, b.k + dt / b.time); if (b.k >= 1) { b.at = b.to; b.wait = 8 + hash(t + i) * 14; } return; }
          b.wait -= dt; var p = pts[b.at], g = walking(ctx), scare = nearest(ctx, p, 9) || (g && Math.hypot(g.p[0] - p[0], g.p[2] - p[2]) < 22);
          if (b.wait < 0 || (scare && b.wait < 7)) { var n = (b.at + 1 + Math.floor(hash(t * 3 + i) * (pts.length - 1))) % pts.length; b.to = n === b.at ? (n + 1) % pts.length : n; b.k = 0; b.time = Math.max(1.6, W.dist(pts[b.at], pts[b.to]) / 15); if (scare && ctx.sound) ctx.sound('wd_gol_caw', p, 0.5); }
        });
      }, draw: function (pen, t) {
        B.forEach(function (b, i) {
          if (b.k < 1) {
            var a = pts[b.at], c = pts[b.to], k = smooth(b.k), lift = Math.sin(b.k * Math.PI) * (5 + W.dist(a, c) * 0.1), side = Math.sin(b.k * Math.PI) * 5; var p = [lerp(a[0], c[0], k) + side, lerp(a[1], c[1], k) + lift, lerp(a[2], c[2], k) + side * 0.5];
            bird(pen, frame(p, Math.atan2(c[0] - a[0], c[2] - a[2]), 1.25), '#23263a', { fly: t * 13 + i });
          } else { var hop = Math.max(0, Math.sin(t * 2.3 + i * 2)) > 0.97 ? 0.3 : 0, look = Math.sin(t * 0.8 + i * 3) * 1.2 + i * 2; bird(pen, frame([pts[b.at][0] + (i % 2) * 1.0, pts[b.at][1] + hop, pts[b.at][2]], look, 1.25), '#23263a', { peck: Math.sin(t * 0.9 + i) > 0.8 ? 0.6 : 0 }); }
        });
      } };
    });
    reg('doves', function (spec, ctx) {
      return { radius: 10, blocks: true, draw: function (pen, t) {
        if (pen.away(spec.p) > 70) return;
        for (var i = 0; i < 4; i++) { var near = nearest(ctx, spec.p, 8), fl = near ? Math.max(0, Math.sin(t * 2 + i * 1.7)) : 0; bird(pen, frame([spec.p[0] + (i - 1.5) * 1.1, spec.p[1] + fl * 0.9, spec.p[2]], Math.sin(t * 0.6 + i * 2) * 0.9 + (i % 2 ? Math.PI : 0), 0.85), ['#f0ece8', '#c8c4d8', '#f6f2ee', '#a8a8c0'][i], { beak: '#e0a070', peck: !fl && Math.sin(t * 2 + i) > 0.6 ? 0.4 : 0, fly: fl > 0.02 ? t * 18 : 0 }); }
      } };
    });
    function cat(pen, f, c, o) {
      var k = o.coat ? { dec: 'gol_tabby', dw: 1 } : { dec: 'gol_fur', dw: 1 }, d = shade(c, -0.18), t = o.t, ph = o.phase || 0, sit = o.sit || 0, B = child(f, [0, lerp(1.0, 0.86, sit), 0], -sit * 0.72, 0, 0);
      pen.part(B, 'box', [0, 0, 0], [0.8, 0.8, 1.9], c, k); if (o.white) pen.part(B, 'box', [0, -0.1, 0.82], [0.64, 0.64, 0.34], '#f6f0e6');
      var H = child(f, [0, lerp(1.62, 2.1, sit), lerp(1.2, 0.62, sit)], o.nod || 0, o.look || 0, 0);
      pen.part(H, 'box', [0, 0, 0], [0.9, 0.78, 0.78], c, k); pen.part(H, 'box', [0, -0.14, 0.44], [0.44, 0.34, 0.2], o.white ? '#f6f0e6' : d); pen.part(H, 'box', [0, -0.02, 0.55], [0.12, 0.1, 0.04], '#e88a8a');
      [-1, 1].forEach(function (s) {
        pen.part(H, 'wedge', [s * 0.3, 0.52, 0], [0.3, 0.34, 0.24], c); pen.part(H, 'box', [s * 0.24, 0.1, 0.4], [0.17, t % 4.3 < 0.14 ? 0.03 : 0.2, 0.04], o.eye || '#a8e04a', { m: 'neon' }); pen.part(H, 'box', [s * 0.24, 0.1, 0.425], [0.05, 0.16, 0.02], '#101018');
        for (var e = 0; e < 2; e++) { var z = e ? 0.66 : -0.66, a = sit ? 0 : Math.sin(ph + (e ? 0 : Math.PI) + (s > 0 ? Math.PI : 0)) * 0.6; var g = child(f, [s * 0.26, sit && !e ? 0.5 : 0.9, sit ? (e ? 0.5 : -0.5) : z], a, 0, 0); pen.part(g, 'box', [0, sit && !e ? -0.3 : -0.44, 0], [0.24, sit && !e ? 0.4 : 0.92, sit && !e ? 0.9 : 0.28], o.socks ? '#f6f0e6' : c); }
      });
      var T = child(f, [0, lerp(1.2, 0.3, sit), lerp(-0.9, -0.9, sit)], lerp(-0.7, 0.1, sit), Math.sin(t * 1.3) * 0.3, 0); for (var i = 0; i < 4; i++) { pen.part(T, 'box', [0, 0, -0.26], [0.2, 0.2, 0.6], i === 3 && o.white ? '#f6f0e6' : c); T = child(T, [0, 0, -0.5], lerp(-0.34, 0, sit), Math.sin(t * 1.6 - i * 0.7) * 0.34, 0); }
    }
    var COATS = [{ c: '#2a2a36', eye: '#ffd24a', white: 1, socks: 1 }, { c: '#d88a3a', coat: 1, eye: '#8ae04a', white: 1 }, { c: '#8a8c9c', coat: 1, eye: '#ffb84a' }, { c: '#f4eee4', eye: '#5ac8ff' }];
    reg('cat', function (spec, ctx) {
      var path = spec.path, len = W.pathLength(path), sd = spec.seed || 0, v = 2.0, legs = path.length - 1, C = COATS[sd % 4], d = hash(sd) * len, dir = 1, sit = 0, rest = 2, pet = 0, mid = along(path, 0.5);
      return { at: [mid[0], mid[1], mid[2]], radius: len / 2 + 6, blocks: true, update: function (dt) {
        var q = along(path, d / len), near = nearest(ctx, q, 6), g = walking(ctx), fast = g && Math.hypot(g.p[0] - q[0], g.p[2] - q[2]) < 16;
        pet = Rigs.approach(pet, near && !fast ? 1 : 0, 4, dt);
        if (rest > 0 && !fast) { rest -= dt; if (near) rest = Math.max(rest, 1.0); } else { d += dir * v * (fast ? 4 : 1) * dt; if (d > len || d < 0) { d = clamp(d, 0, len); dir = -dir; rest = 4 + hash(d + sd) * 6; } if (near && !fast) rest = 2; }
        sit = Rigs.approach(sit, rest > 0 && !fast ? 1 : 0, 5, dt);
      }, draw: function (pen, t) {
        var q = along(path, d / len), a = along(path, clamp((d - 0.6) / len, 0, 1)), b = along(path, clamp((d + 0.6) / len, 0, 1)), yaw = Math.atan2(b[0] - a[0], b[2] - a[2]) + (dir < 0 ? Math.PI : 0), near = nearest(ctx, q, 12), look = Math.sin(t * 0.5 + sd) * 0.6;
        if (near) look = clamp(wrap(Math.atan2(near.pos[0] - q[0], near.pos[2] - q[2]) - yaw), -1.3, 1.3);
        cat(pen, frame([q[0], q[1], q[2]], yaw, 0.92), C.c, { t: t + sd * 3, phase: d * 3.2, sit: sit, look: look, nod: -0.2 * pet, coat: C.coat, white: C.white, socks: C.socks, eye: C.eye });
      } }; void legs;
    });
    reg('catnap', function (spec, ctx) {
      return { radius: 6, blocks: true, draw: function (pen, t) {
        if (pen.away(spec.p) > 60) return;
        var f = frame(spec.p, spec.yaw || 0, 0.95), b = Math.sin(t * 1.6) * 0.04, near = nearest(ctx, spec.p, 7), c = '#d88a3a', k = { dec: 'gol_tabby', dw: 1 };
        pen.part(f, 'box', [0, 0.36 + b / 2, 0], [1.6, 0.72 + b, 1.3], c, k); pen.part(f, 'box', [0.7, 0.3, 0.5], [0.8, 0.5, 0.7], c, k);
        var H = child(f, [0.86, near ? 0.62 : 0.46, 0.66], 0, 0.5, 0); pen.part(H, 'box', [0, 0, 0], [0.8, 0.64, 0.72], c, k); [-1, 1].forEach(function (s) { pen.part(H, 'wedge', [s * 0.26, 0.42, 0], [0.26, 0.28 + (near && s > 0 ? Math.max(0, Math.sin(t * 9)) * 0.06 : 0), 0.2], c); pen.part(H, 'box', [s * 0.2, 0.04, 0.37], [0.2, near && s > 0 ? 0.14 : 0.04, 0.03], near && s > 0 ? '#8ae04a' : '#4a2a14'); }); pen.part(H, 'box', [0, -0.12, 0.38], [0.4, 0.28, 0.16], '#f6f0e6');
        pen.part(f, 'box', [0.1, 0.2, 0.82], [1.5, 0.24, 0.24], c, k); pen.part(f, 'box', [-0.7, 0.2, 0.7], [0.24, 0.24, 0.5], '#f6f0e6');
      } };
    });
    reg('hens', function (spec) {
      var n = spec.n || 4; return { radius: 8, blocks: true, draw: function (pen, t) {
        if (pen.away(spec.p) > 80) return;
        for (var i = 0; i < n; i++) {
          var k = t * 0.14 + i * 1.9, x = spec.p[0] + Math.sin(k) * 2.4 + (i - 1.5) * 0.8, z = spec.p[2] + Math.cos(k * 0.8 + i) * 1.1, yaw = k * 1.1 + i * 2, pk = Math.sin(t * 2.2 + i * 2) > 0.3 ? Math.abs(Math.sin(t * 5 + i)) * 0.9 : 0, c = ['#f4ece0', '#b85a2a', '#3a2a2a', '#d8944a'][i % 4], f = frame([x, spec.p[1], z], yaw, 0.9);
          pen.part(f, 'box', [0, 0.9, 0], [0.8, 0.8, 1.2], c, { dec: 'gol_feathers', dw: 1 }); pen.part(f, 'box', [0, 1.3, -0.6], [0.5, 0.8, 0.24], c, { rx: -0.3 }); var H = child(f, [0, 1.3, 0.5], pk, 0, 0); pen.part(H, 'box', [0, 0.3, 0.1], [0.36, 0.8, 0.36], c); pen.part(H, 'box', [0, 0.78, 0.1], [0.1, 0.24, 0.34], CHERRY); pen.part(H, 'box', [0, 0.5, 0.36], [0.14, 0.12, 0.24], '#f0a030'); pen.part(H, 'box', [0, 0.28, 0.32], [0.14, 0.2, 0.08], CHERRY);
          [-1, 1].forEach(function (s) { pen.part(H, 'box', [s * 0.19, 0.56, 0.18], [0.02, 0.1, 0.1], '#101018'); pen.part(f, 'box', [s * 0.18, 0.26, 0], [0.1, 0.5, 0.1], '#f0a030'); pen.part(f, 'box', [s * 0.42, 0.95, -0.05], [0.08, 0.5, 0.8], shade(c, -0.12)); });
        }
      } };
    });
    reg('dog', function (spec, ctx) {
      var look = 0; return { radius: 8, blocks: true, update: function (dt) { var q = nearest(ctx, spec.p, 16), g = walking(ctx), a = q ? clamp(wrap(Math.atan2(q.pos[0] - spec.p[0], q.pos[2] - spec.p[2]) - (spec.yaw || 0)), -1.3, 1.3) : 0; if (g && Math.hypot(g.p[0] - spec.p[0], g.p[2] - spec.p[2]) < 50) a = clamp(wrap(Math.atan2(g.p[0] - spec.p[0], g.p[2] - spec.p[2]) - (spec.yaw || 0)), -1.5, 1.5); look = Rigs.approachAngle(look, a, 5, dt); }, draw: function (pen, t) {
        if (pen.away(spec.p) > 90) return;
        var f = frame(spec.p, spec.yaw || 0, 1.05), c = '#c8a070', k = { dec: 'gol_fur', dw: 1 }, near = nearest(ctx, spec.p, 10), B = child(f, [0, 1.05, -0.1], -0.62, 0, 0);
        pen.part(B, 'box', [0, 0, 0], [1.0, 1.0, 2.0], c, k); pen.part(f, 'box', [0, 1.5, 0.62], [0.9, 1.1, 0.7], '#f4ece0', k);
        var H = child(f, [0, 2.5, 0.7], -0.05 + Math.sin(t * 2.2) * 0.02, look, near ? Math.sin(t * 0.8) * 0.2 : 0); pen.part(H, 'box', [0, 0, 0], [1.1, 0.96, 1.0], c, k); pen.part(H, 'box', [0, -0.2, 0.7], [0.56, 0.46, 0.6], '#f4ece0'); pen.part(H, 'box', [0, -0.04, 1.02], [0.24, 0.2, 0.1], '#1a1418'); if (near) pen.part(H, 'box', [0.08, -0.46, 0.86], [0.24, 0.06, 0.4], '#f0788a', { rx: 0.5 + Math.sin(t * 9) * 0.1 });
        [-1, 1].forEach(function (s) { pen.part(H, 'box', [s * 0.62, 0.0, -0.05], [0.18, 0.8, 0.5], '#8a6038'); pen.part(H, 'box', [s * 0.28, 0.14, 0.51], [0.14, 0.16, 0.04], '#1a1418'); pen.part(f, 'box', [s * 0.34, 0.7, 0.74], [0.3, 1.4, 0.34], '#f4ece0'); pen.part(f, 'box', [s * 0.5, 0.4, -0.5], [0.4, 0.7, 1.1], c); });
        pen.part(f, 'box', [0, 2.0, 0.66], [1.0, 0.18, 0.86], CHERRY); var T = child(f, [0, 0.5, -0.9], 0.5, Math.sin(t * (near ? 12 : 2)) * (near ? 0.8 : 0.3), 0); pen.part(T, 'box', [0, 0, -0.5], [0.24, 0.24, 1.1], c);
      } };
    });
    reg('carp', function (spec) {
      return { radius: 6, draw: function (pen, t) {
        if (pen.away(spec.p) > 60) return;
        for (var i = 0; i < 5; i++) { var a = t * (0.5 + i * 0.07) * (i % 2 ? -1 : 1) + i * 1.3, r = 0.6 + (i % 3) * 0.44, f = frame([spec.p[0] + Math.sin(a) * r, spec.p[1] + 0.08, spec.p[2] + Math.cos(a) * r], a + (i % 2 ? -Math.PI / 2 : Math.PI / 2), 0.7), c = ['#c8742a', '#8a9a6a', '#e8a04a', '#6a7a8a', '#d85a3a'][i], w = Math.sin(t * 6 + i) * 0.4; pen.part(f, 'sph', [0, 0, 0], [0.6, 0.18, 1.7], c); pen.part(child(f, [0, 0, -0.7], 0, w, 0), 'wedge', [0, 0, -0.3], [0.16, 0.5, 0.5], c, { rz: Math.PI / 2 }); pen.part(f, 'box', [0, 0.1, 0], [0.06, 0.16, 0.7], shade(c, -0.2)); }
        var j = t % 13; if (j < 0.9) { var q = j / 0.9, g = child(frame([spec.p[0] + 0.5, spec.p[1] + 0.1 + Math.sin(q * Math.PI) * 1.7, spec.p[2]], 0.8, 0.8), [0, 0, 0], 1.3 - q * 2.6, 0, 0); pen.part(g, 'sph', [0, 0, 0], [0.5, 0.7, 1.8], '#e8a04a', { m: 'metal' }); for (i = 0; i < 6; i++) pen.part(frame([spec.p[0] + 0.5 + Math.sin(i) * q * 1.4, spec.p[1] + 0.2 + Math.sin(q * Math.PI) * 0.8, spec.p[2] + Math.cos(i * 1.7) * q * 1.4], 0, 1), 'sph', [0, 0, 0], [0.16, 0.2, 0.16], '#d8f2ff', { m: 'glass', a: 0.8 }); }
      } };
    });

    // ============================================= what the wind does here
    reg('vane', function (spec, ctx) {
      var sd = Math.abs(spec.seed || 0) % 3, a = 0.6; return { radius: 8, update: function (dt, t) { a = Rigs.approachAngle(a, 1.1 + Math.sin(t * 0.19 + sd) * 0.9 + Math.sin(t * 1.3) * 0.12 + tremble(ctx, spec.p, t) * Math.sin(t * 7), 2, dt); }, draw: function (pen) {
        var f = child(frame(spec.p, 0, 1), [0, 0, 0], 0, a, 0), M2 = { m: 'metal' };
        pen.part(frame(spec.p, 0, 1), 'cyl', [0, 0, 0], [0.24, 3.4, 0.24], IRON, M2); pen.part(f, 'box', [0, 1.0, 0], [0.16, 0.16, 4.0], GOLD, M2); pen.part(f, 'cone', [0, 1.0, 2.3], [0.7, 0.9, 0.24], GOLD, { m: 'metal', rx: Math.PI / 2 }); pen.part(f, 'box', [0, 1.0, -1.9], [0.1, 0.9, 0.9], GOLD, M2);
        if (sd === 0) { pen.part(f, 'box', [0, 2.0, 0], [0.24, 1.2, 1.6], GOLD, M2); pen.part(f, 'box', [0, 2.9, 0.6], [0.24, 0.9, 0.7], GOLD, M2); pen.part(f, 'box', [0, 3.4, 0.6], [0.2, 0.3, 0.6], CHERRY); pen.part(f, 'box', [0, 2.7, -0.9], [0.2, 1.4, 0.6], GOLD, { m: 'metal', rx: -0.5 }); }
        else if (sd === 1) { pen.part(f, 'sph', [0, 2.0, 0], [0.4, 1.0, 2.6], GOLD, M2); pen.part(f, 'wedge', [0, 2.0, -1.5], [0.2, 1.2, 0.8], GOLD, M2); }
        else { pen.part(f, 'box', [0, 2.4, 0], [0.24, 1.3, 1.1], COPPER, M2); pen.part(f, 'box', [0, 3.3, 0], [0.24, 0.6, 0.6], COPPER, M2); pen.part(f, 'box', [0, 2.6, 0.9], [0.2, 0.3, 0.9], COPPER, M2); pen.part(f, 'box', [0, 1.5, 0.4], [0.2, 0.8, 0.36], COPPER, { m: 'metal', rx: -0.3 }); pen.part(f, 'box', [0, 1.5, -0.3], [0.2, 0.8, 0.36], COPPER, { m: 'metal', rx: 0.3 }); }
      } };
    });
    reg('papers', function (spec) {
      var n = spec.n || 9, R = spec.r || 5, d = ['gol_sheet', 'gol_golemplan', 'gol_stars_chart', 'gol_map', 'gol_idea'];
      return { radius: R + 6, draw: function (pen, t) {
        if (pen.away(spec.p) > 90) return;
        for (var i = 0; i < n; i++) { var k = t * (0.22 + 0.05 * hash(i)) + i * 2.2, r = R * (0.45 + 0.55 * hash(i * 3)), f = child(frame([spec.p[0] + Math.sin(k) * r, spec.p[1] + 1.4 + Math.sin(t * 0.7 + i * 1.9) * 1.5, spec.p[2] + Math.cos(k * 0.83) * r * 1.1], k + 1.4, 1), [0, 0, 0], Math.sin(t * 1.9 + i) * 0.5, 0, Math.sin(t * 1.5 + i * 2) * 0.6); pen.part(f, 'box', [0, 0, 0], [1.3, 1.7, 0.03], '#fbf4e2', { dec: d[i % 5] }); pen.part(f, 'box', [0, 0, -0.03], [1.3, 1.7, 0.03], '#f0e4c4'); }
      } };
    });
    reg('washing', function (spec) {
      return { radius: 8, draw: function (pen, t) {                  // frozen stiff: it swings in one piece
        var f = frame(spec.p, Math.PI / 2, 1), W2 = [[-2.3, '#f4f0e6', 1.5, 2.4, 0], [-0.4, '#c83a4a', 1.3, 1.5, 1], [1.4, '#5a8ac8', 1.6, 1.9, 1], [2.7, '#f0c030', 0.5, 1.1, 2]];
        W2.forEach(function (w, i) { var g = child(f, [w[0], 0, 0], Math.sin(t * 1.3 + i * 0.4) * 0.16, 0, 0); pen.part(g, 'box', [0, -w[3] / 2, 0], [w[2], w[3], 0.1], w[1]); if (w[4] === 1) [-1, 1].forEach(function (s) { pen.part(g, 'box', [s * (w[2] / 2 + 0.3), -0.36, 0], [0.7, 0.5, 0.1], w[1]); }); for (var k = 0; k < 3; k++) pen.part(g, 'cone', [(k - 1) * w[2] * 0.3, -w[3] - 0.26, 0], [0.12, 0.5, 0.12], ICE, { m: 'glass', a: 0.9, rx: Math.PI }); pen.part(g, 'box', [-w[2] * 0.3, 0.04, 0], [0.1, 0.26, 0.16], OAK_L); });
      } };
    });
  })();
})(window);
