/* Plunder Bay -- Rub-a-Dub Bay (app/game/maps/events/plunder_bay/bathtub.py). */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2;
  function hash(n) { var x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); }
  function clamp(v, lo, hi) { return v < lo ? lo : (v > hi ? hi : v); }
  function lerp(a, b, k) { return a + (b - a) * k; }
  function ease(k) { k = clamp(k, 0, 1); return k * k * (3 - 2 * k); }

  // ============================================================== the paints
  /* What is painted on things.  A painter fills a 128 x 128 cell; whatever
     it leaves clear shows the colour of the thing itself. */
  var T = global.Textures, C = 128;
  function rrect(c, x, y, w, h, r) {
    c.beginPath(); c.moveTo(x + r, y); c.arcTo(x + w, y, x + w, y + h, r); c.arcTo(x + w, y + h, x, y + h, r);
    c.arcTo(x, y + h, x, y, r); c.arcTo(x, y, x + w, y, r); c.closePath();
  }
  function disc(c, x, y, r, col) { c.fillStyle = col; c.beginPath(); c.arc(x, y, r, 0, TAU); c.fill(); }
  function line(c, pts, w, col) {
    c.strokeStyle = col; c.lineWidth = w; c.lineCap = 'round'; c.lineJoin = 'round';
    c.beginPath(); c.moveTo(pts[0], pts[1]);
    for (var i = 2; i < pts.length; i += 2) c.lineTo(pts[i], pts[i + 1]);
    c.stroke();
  }
  function star(c, x, y, r, col) {
    c.fillStyle = col; c.beginPath();
    for (var k = 0; k < 10; k++) { var a = -Math.PI / 2 + k * Math.PI / 5, q = k % 2 ? r * 0.45 : r; c.lineTo(x + Math.cos(a) * q, y + Math.sin(a) * q); }
    c.closePath(); c.fill();
  }
  if (T && T.registerPainter) {
    var paint = T.registerPainter;

    // two tiles by two, glazed, in their grout
    paint('bathtub_tile', function (c) {
      c.fillStyle = '#f2fbf7'; c.fillRect(0, 0, C, C);
      for (var i = 0; i < 2; i++) {
        for (var j = 0; j < 2; j++) {
          var x = 2.5 + i * 64, y = 2.5 + j * 64;
          c.fillStyle = (i + j) % 2 ? '#74d2ba' : '#86dcc6'; rrect(c, x, y, 59, 59, 5); c.fill();
          c.fillStyle = 'rgba(255,255,255,0.4)'; c.fillRect(x + 5, y + 4, 49, 4); c.fillRect(x + 4, y + 5, 4, 36);
          c.fillStyle = 'rgba(10,90,80,0.16)'; c.fillRect(x + 6, y + 51, 48, 5); c.fillRect(x + 51, y + 10, 5, 44);
        }
      }
    });
    // one tile with something painted on it, in the blue of old Dutch tiles
    var blueTile = function (name, body) {
      paint(name, function (c) {
        c.fillStyle = '#fdfcf4'; c.fillRect(0, 0, C, C);
        c.strokeStyle = '#2f62a8'; c.lineWidth = 3; rrect(c, 9, 9, 110, 110, 6); c.stroke();
        [[12, 12], [116, 12], [12, 116], [116, 116]].forEach(function (q) { disc(c, q[0], q[1], 9, '#2f62a8'); });
        body(c);
        for (var w = 0; w < 3; w++) {
          c.strokeStyle = 'rgba(47,98,168,0.7)'; c.lineWidth = 3;
          c.beginPath(); c.moveTo(24 + w * 28, 104); c.quadraticCurveTo(31 + w * 28, 96, 38 + w * 28, 104); c.stroke();
        }
      });
    };
    blueTile('bathtub_fish1', function (c) {
      c.fillStyle = '#3a72bc'; c.beginPath(); c.ellipse(60, 60, 32, 19, 0, 0, TAU); c.fill();
      c.beginPath(); c.moveTo(84, 60); c.lineTo(108, 42); c.lineTo(108, 78); c.closePath(); c.fill();
      c.lineWidth = 3; c.strokeStyle = '#bcd8f2';
      for (var k = 0; k < 4; k++) { c.beginPath(); c.arc(56 + k * 9, 60, 10, -1.1, 1.1); c.stroke(); }
      disc(c, 40, 55, 5, '#ffffff'); disc(c, 39, 55, 2.4, '#1a3a6a');
    });
    blueTile('bathtub_fish2', function (c) {
      c.fillStyle = '#3a72bc'; c.beginPath(); c.moveTo(28, 74); c.lineTo(100, 74); c.lineTo(88, 92); c.lineTo(40, 92); c.closePath(); c.fill();
      c.fillRect(62, 24, 4, 50); c.fillStyle = '#7aaede';
      c.beginPath(); c.moveTo(60, 28); c.quadraticCurveTo(36, 48, 34, 70); c.lineTo(60, 70); c.fill();
      c.beginPath(); c.moveTo(69, 28); c.quadraticCurveTo(94, 46, 96, 70); c.lineTo(69, 70); c.fill();
    });
    blueTile('bathtub_fish3', function (c) {
      c.fillStyle = '#3a72bc'; c.beginPath(); c.moveTo(22, 70); c.quadraticCurveTo(30, 44, 62, 46); c.quadraticCurveTo(92, 48, 94, 66);
      c.lineTo(110, 50); c.lineTo(112, 74); c.lineTo(94, 80); c.quadraticCurveTo(60, 96, 32, 84); c.closePath(); c.fill();
      disc(c, 40, 64, 3.4, '#e8f2fb');
      c.strokeStyle = '#7aaede'; c.lineWidth = 4; c.beginPath(); c.moveTo(50, 44); c.quadraticCurveTo(46, 24, 34, 28); c.moveTo(50, 44); c.quadraticCurveTo(54, 24, 68, 28); c.stroke();
    });
    // the border over the tiles: a run of waves, curling (it is stretched
    // seven times as wide as it is high)
    paint('bathtub_waves', function (c) {
      c.fillStyle = '#eaf8f6'; c.fillRect(0, 0, C, C);
      c.fillStyle = '#2f7fc8'; c.fillRect(0, 0, C, 12); c.fillRect(0, 116, C, 12);
      for (var k = 0; k < 8; k++) {
        var x = k * 16;
        c.fillStyle = '#2f9cd8'; c.beginPath(); c.moveTo(x, 112); c.quadraticCurveTo(x + 2, 30, x + 10, 24); c.quadraticCurveTo(x + 17, 34, x + 12, 62);
        c.quadraticCurveTo(x + 11, 44, x + 8, 50); c.quadraticCurveTo(x + 7, 96, x + 16, 112); c.closePath(); c.fill();
      }
    });
    // the wallpaper: small ships and stars on cream, a wave under each row
    paint('bathtub_paper', function (c) {
      c.fillStyle = '#fdeccb'; c.fillRect(0, 0, C, C);
      c.fillStyle = 'rgba(232,178,104,0.22)'; for (var s = 0; s < 4; s++) c.fillRect(s * 32, 0, 16, C);
      function boat(x, y, col) {
        c.fillStyle = col; c.beginPath(); c.moveTo(x - 17, y); c.lineTo(x + 17, y); c.lineTo(x + 11, y + 9); c.lineTo(x - 11, y + 9); c.fill();
        c.fillRect(x - 1, y - 24, 2, 24);
        c.beginPath(); c.moveTo(x - 3, y - 23); c.lineTo(x - 15, y - 3); c.lineTo(x - 3, y - 3); c.fill();
        c.beginPath(); c.moveTo(x + 3, y - 20); c.lineTo(x + 13, y - 3); c.lineTo(x + 3, y - 3); c.fill();
      }
      boat(32, 42, '#2f86d8'); boat(96, 106, '#ee5a48'); star(c, 96, 26, 9, '#f6b030'); star(c, 32, 92, 9, '#f6b030');
      star(c, 64, 62, 4, '#ee5a48'); star(c, 4, 62, 4, '#2f86d8'); star(c, 124, 62, 4, '#2f86d8');
      c.strokeStyle = 'rgba(47,134,216,0.7)'; c.lineWidth = 2.5;
      [58, 122].forEach(function (y) {
        for (var w = 0; w < 6; w++) { c.beginPath(); c.arc(11 + w * 21.4, y - 4, 10.7, 0.25, Math.PI - 0.25); c.stroke(); }
      });
    });
    // the no-slip daisies on the bottom
    [['#ff6fb0', '#ffd52e'], ['#ffb02e', '#ff6a3c'], ['#ff5a5a', '#fff0b0']].forEach(function (q, n) {
      paint('bathtub_daisy' + n, function (c) {
        c.clearRect(0, 0, C, C);
        for (var k = 0; k < 8; k++) {
          c.save(); c.translate(64, 64); c.rotate(k * TAU / 8);
          c.fillStyle = q[0]; c.beginPath(); c.ellipse(0, -38, 15, 24, 0, 0, TAU); c.fill();
          c.fillStyle = 'rgba(255,255,255,0.35)'; c.beginPath(); c.ellipse(-4, -44, 4, 13, 0.1, 0, TAU); c.fill();
          c.restore();
        }
        disc(c, 64, 64, 19, q[1]);
      });
    });
    // light rippling over the bottom, seen through the water
    paint('bathtub_ripple', function (c) {
      c.clearRect(0, 0, C, C);
      var pts = [];
      for (var i = 0; i < 26; i++) pts.push([hash(i * 5.1 + 3) * C, hash(i * 9.3 + 1) * C]);
      // the borders between scattered spots: a net of light, the same at every edge
      var N = 64, s = C / N;
      for (var y = 0; y < N; y++) {
        for (var x = 0; x < N; x++) {
          var a = 1e9, b = 1e9, px = (x + 0.5) * s, py = (y + 0.5) * s;
          for (i = 0; i < pts.length; i++) {
            var dx = Math.abs(pts[i][0] - px), dy = Math.abs(pts[i][1] - py);
            dx = Math.min(dx, C - dx); dy = Math.min(dy, C - dy);
            var d = Math.sqrt(dx * dx + dy * dy);
            if (d < a) { b = a; a = d; } else if (d < b) b = d;
          }
          var k = clamp(1 - (b - a) / 3.4, 0, 1);
          if (k > 0.05) { c.fillStyle = 'rgba(255,255,255,' + (0.62 * k * k).toFixed(3) + ')'; c.fillRect(x * s, y * s, s + 0.5, s + 0.5); }
        }
      }
    });
    // a loofah's tangle of fibres
    paint('bathtub_loofah', function (c) {
      c.clearRect(0, 0, C, C);
      for (var i = 0; i < 90; i++) {
        var x = hash(i * 2.1) * C, y = hash(i * 6.3) * C, a = (hash(i * 4.7) - 0.5) * 1.6 + (i % 2 ? 0.8 : -0.8), l = 16 + hash(i) * 26;
        c.strokeStyle = i % 3 ? 'rgba(120,80,20,0.30)' : 'rgba(255,248,210,0.55)'; c.lineWidth = 1.6 + hash(i * 8) * 1.6;
        c.beginPath(); c.moveTo(x - Math.cos(a) * l, y - Math.sin(a) * l); c.quadraticCurveTo(x + 6, y - 6, x + Math.cos(a) * l, y + Math.sin(a) * l); c.stroke();
      }
    });
    // the pores of a sponge
    paint('bathtub_pores', function (c) {
      c.clearRect(0, 0, C, C);
      for (var i = 0; i < 40; i++) {
        var x = hash(i * 3.1) * C, y = hash(i * 7.7 + 2) * C, r = 2.4 + hash(i * 1.9) * hash(i * 5.3) * 12;
        [[0, 0], [C, 0], [-C, 0], [0, C], [0, -C]].forEach(function (o) {
          c.fillStyle = 'rgba(255,255,255,0.28)'; c.beginPath(); c.ellipse(x + o[0], y + o[1] + 1.8, r + 1.2, r * 0.8 + 1, 0, 0, TAU); c.fill();
          c.fillStyle = 'rgba(50,24,0,0.36)'; c.beginPath(); c.ellipse(x + o[0], y + o[1], r, r * 0.78, 0, 0, TAU); c.fill();
          c.fillStyle = 'rgba(30,12,0,0.34)'; c.beginPath(); c.ellipse(x + o[0], y + o[1] - r * 0.2, r * 0.66, r * 0.46, 0, 0, TAU); c.fill();
        });
      }
    });
    // the mirror, steamed up, a face drawn on it with a finger
    var steam = function (c, a) {
      c.fillStyle = 'rgba(232,240,240,' + a + ')'; c.fillRect(0, 0, C, C);
      for (var k = 0; k < 26; k++) disc(c, hash(k * 2.3) * C, hash(k * 4.1 + 1) * C, 8 + hash(k) * 16, 'rgba(255,255,255,0.10)');
    };
    paint('bathtub_smiley', function (c) {
      c.fillStyle = '#a9cbd4'; c.fillRect(0, 0, C, C); steam(c, 0.82);
      var ink = '#6fa3b4';
      c.strokeStyle = ink; c.lineWidth = 6; c.lineCap = 'round';
      c.beginPath(); c.arc(64, 60, 38, 0.2, TAU + 0.1); c.stroke();
      disc(c, 50, 50, 5.5, ink); disc(c, 78, 50, 5.5, ink);
      c.beginPath(); c.arc(64, 60, 22, 0.35, Math.PI - 0.35); c.stroke();
      c.lineWidth = 2.5; [[44, 74, 116], [64, 98, 124], [82, 76, 108], [96, 72, 98]].forEach(function (d) { line(c, [d[0], d[1], d[0], d[2]], 2.5, 'rgba(111,163,180,0.7)'); });
    });
    // what a finger draws on the steamed-up screen: only the lines are there
    var finger = function (name, body) {
      paint(name, function (c) { c.clearRect(0, 0, C, C); body(c, 'rgba(205,140,96,0.75)'); });
    };
    finger('bathtub_smile2', function (c, ink) {
      line(c, [64, 14, 64, 14], 9, ink);
      c.strokeStyle = ink; c.lineWidth = 6; c.beginPath(); c.arc(64, 62, 44, 0, TAU); c.stroke();
      line(c, [46, 48, 46, 58], 8, ink); line(c, [82, 48, 82, 58], 8, ink);
      c.lineWidth = 6; c.beginPath(); c.arc(64, 64, 26, 0.3, Math.PI - 0.3); c.stroke();
      line(c, [50, 90, 50, 122], 3, ink); line(c, [80, 88, 80, 112], 3, ink);
    });
    finger('bathtub_noughts', function (c, ink) {
      [[44, 10, 44, 118], [84, 10, 84, 118], [8, 46, 120, 46], [8, 84, 120, 84]].forEach(function (l) { line(c, l, 5, ink); });
      [[24, 26], [64, 64], [104, 102]].forEach(function (q) { line(c, [q[0] - 10, q[1] - 10, q[0] + 10, q[1] + 10], 5, ink); line(c, [q[0] + 10, q[1] - 10, q[0] - 10, q[1] + 10], 5, ink); });
      [[64, 26], [104, 64], [24, 102]].forEach(function (q) { c.strokeStyle = ink; c.lineWidth = 5; c.beginPath(); c.arc(q[0], q[1], 11, 0, TAU); c.stroke(); });
      line(c, [10, 12, 118, 116], 4, ink);
    });
    finger('bathtub_steamship', function (c, ink) {
      line(c, [20, 82, 108, 82, 94, 106, 34, 106, 20, 82], 5, ink); line(c, [64, 82, 64, 20], 5, ink);
      line(c, [60, 26, 34, 72, 60, 72], 5, ink); line(c, [69, 24, 100, 72, 69, 72], 5, ink);
      for (var k = 0; k < 4; k++) { c.strokeStyle = ink; c.lineWidth = 4; c.beginPath(); c.arc(22 + k * 28, 116, 12, Math.PI + 0.3, TAU - 0.3); c.stroke(); }
    });
    finger('bathtub_steamfish', function (c, ink) {
      c.strokeStyle = ink; c.lineWidth = 6; c.beginPath(); c.moveTo(14, 64); c.quadraticCurveTo(54, 20, 96, 64); c.lineTo(118, 42); c.lineTo(118, 86); c.lineTo(96, 64);
      c.quadraticCurveTo(54, 108, 14, 64); c.stroke(); disc(c, 38, 56, 5, ink);
      [[20, 34, 6], [30, 20, 4], [16, 14, 3]].forEach(function (q) { c.lineWidth = 3; c.beginPath(); c.arc(q[0], q[1], q[2], 0, TAU); c.stroke(); });
    });
    finger('bathtub_hearts', function (c, ink) {
      function heart(x, y, s) { c.strokeStyle = ink; c.lineWidth = 5; c.beginPath(); c.moveTo(x, y + s); c.bezierCurveTo(x - s * 1.6, y - s * 0.2, x - s * 0.7, y - s * 1.2, x, y - s * 0.3); c.bezierCurveTo(x + s * 0.7, y - s * 1.2, x + s * 1.6, y - s * 0.2, x, y + s); c.stroke(); }
      heart(46, 50, 26); heart(94, 84, 17); heart(28, 102, 10);
      line(c, [18, 78, 78, 24], 4, ink); line(c, [78, 24, 66, 24], 4, ink); line(c, [78, 24, 78, 36], 4, ink);
    });
    // SOAP, pressed into the top of it and nearly worn away
    paint('bathtub_soap', function (c) {
      c.clearRect(0, 0, C, C);
      c.save(); c.scale(1, 2.6); c.font = 'bold 46px Verdana, sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle';
      c.fillStyle = 'rgba(255,255,255,0.55)'; c.fillText('SOAP', 65, 26.4); c.fillStyle = 'rgba(70,20,70,0.34)'; c.fillText('SOAP', 64, 25);
      c.restore();
    });
    // the clock's face
    paint('bathtub_clock', function (c) {
      c.fillStyle = '#fbfbf6'; c.fillRect(0, 0, C, C);
      for (var k = 0; k < 12; k++) {
        var a = k * TAU / 12, big = k % 3 === 0;
        c.save(); c.translate(64 + Math.sin(a) * 54, 64 - Math.cos(a) * 54); c.rotate(a);
        c.fillStyle = big ? '#f0483c' : '#2a4a6a'; c.fillRect(-2.5, -6, 5, big ? 14 : 9); c.restore();
      }
      c.fillStyle = '#2a4a6a'; c.font = 'bold 13px Verdana, sans-serif'; c.textAlign = 'center'; c.fillText('BATH', 64, 44); c.fillText('O\'CLOCK', 64, 94);
    });
    // the crews' crests on their towels
    paint('bathtub_skull', function (c) {
      c.clearRect(0, 0, C, C);
      c.save(); c.translate(64, 74);
      [0.7, -0.7].forEach(function (a) {
        c.save(); c.rotate(a); c.fillStyle = '#fff6e2'; rrect(c, -56, -6, 112, 12, 6); c.fill();
        [-54, 54].forEach(function (x) { disc(c, x, -7, 9, '#fff6e2'); disc(c, x, 7, 9, '#fff6e2'); }); c.restore();
      });
      c.restore();
      c.fillStyle = '#fff6e2'; c.beginPath(); c.ellipse(64, 50, 34, 31, 0, 0, TAU); c.fill(); rrect(c, 44, 66, 40, 26, 8); c.fill();
      c.fillStyle = '#c4241f'; c.beginPath(); c.ellipse(51, 53, 9, 10, 0, 0, TAU); c.fill(); c.beginPath(); c.ellipse(77, 53, 9, 10, 0, 0, TAU); c.fill();
      c.beginPath(); c.moveTo(64, 61); c.lineTo(58, 72); c.lineTo(70, 72); c.closePath(); c.fill();
      for (var k = 0; k < 4; k++) c.fillRect(49 + k * 9, 80, 3, 12);
      // a shower cap on it
      c.fillStyle = '#ffd52e'; c.beginPath(); c.arc(64, 38, 35, Math.PI, TAU); c.closePath(); c.fill();
      for (var q = 0; q < 8; q++) disc(c, 33 + q * 9, 39, 6, q % 2 ? '#ffd52e' : '#fff0a0');
    });
    paint('bathtub_marlin', function (c) {
      c.clearRect(0, 0, C, C);
      c.fillStyle = '#fff6e2'; c.beginPath(); c.moveTo(6, 44); c.lineTo(42, 52); c.quadraticCurveTo(76, 34, 102, 74); c.lineTo(122, 60); c.quadraticCurveTo(112, 84, 118, 104);
      c.quadraticCurveTo(104, 92, 94, 88); c.quadraticCurveTo(64, 96, 42, 66); c.lineTo(6, 48); c.closePath(); c.fill();
      c.beginPath(); c.moveTo(50, 48); c.quadraticCurveTo(58, 14, 90, 24); c.quadraticCurveTo(80, 40, 88, 54); c.closePath(); c.fill();
      c.beginPath(); c.moveTo(58, 82); c.lineTo(48, 108); c.lineTo(76, 90); c.closePath(); c.fill();
      disc(c, 48, 57, 4, '#1f6fd8'); c.strokeStyle = '#1f6fd8'; c.lineWidth = 3;
      for (var k = 0; k < 3; k++) { c.beginPath(); c.arc(62 + k * 11, 68, 12, -0.8, 0.8); c.stroke(); }
      for (var w = 0; w < 4; w++) { c.strokeStyle = '#ffd24a'; c.lineWidth = 4; c.beginPath(); c.arc(20 + w * 28, 120, 14, Math.PI + 0.35, TAU - 0.35); c.stroke(); }
    });
    // what somebody drew on the side of the bath with bath crayons
    var crayon = function (name, body) {
      paint(name, function (c) {
        c.clearRect(0, 0, C, C);
        body(function (pts, w, col) {
          for (var k = 0; k < 2; k++) line(c, pts.map(function (v, i) { return v + (hash(i * 3.7 + k * 9 + v) - 0.5) * 2.4; }), w * (k ? 0.6 : 1), col);
        }, function (x, y, rx, ry, w, col, fill) {
          c.strokeStyle = col; c.lineWidth = w; c.beginPath(); c.ellipse(x, y, rx, ry, 0.05, 0, TAU);
          if (fill) { c.fillStyle = fill; c.fill(); } c.stroke();
          c.lineWidth = w * 0.5; c.beginPath(); c.ellipse(x + 1, y - 1, rx * 0.97, ry * 1.03, -0.05, 0, TAU); c.stroke();
        }, c);
      });
    };
    crayon('bathtub_cray1', function (l, o, c) {
      // a sun, a ship, a man on it with a hook
      o(106, 20, 14, 14, 5, '#ff9a24', 'rgba(255,213,46,0.7)');
      for (var k = 0; k < 8; k++) { var a = k * TAU / 8; l([106 + Math.cos(a) * 19, 20 + Math.sin(a) * 19, 106 + Math.cos(a) * 26, 20 + Math.sin(a) * 26], 4, '#ff9a24'); }
      l([14, 82, 100, 82, 86, 106, 30, 106, 14, 82], 6, '#8a4a22'); l([54, 82, 54, 24], 5, '#8a4a22');
      l([54, 28, 84, 40, 54, 52, 54, 28], 5, '#f0483c'); o(28, 62, 7, 7, 4, '#2a2a3a'); l([28, 69, 28, 82], 4, '#2a2a3a'); l([18, 72, 40, 70, 42, 64], 4, '#2a2a3a');
      l([4, 116, 24, 110, 44, 118, 66, 110, 88, 118, 110, 110, 124, 116], 6, '#2f86e8');
    });
    crayon('bathtub_cray2', function (l, o) {
      // an octopus, eight arms, more or less
      o(64, 42, 28, 26, 6, '#a05ae0', 'rgba(160,90,224,0.35)'); o(54, 40, 5, 7, 4, '#2a2a3a'); o(75, 40, 5, 7, 4, '#2a2a3a');
      l([54, 56, 64, 61, 75, 55], 4, '#2a2a3a');
      for (var k = 0; k < 8; k++) { var x = 38 + k * 7.4, d = k < 4 ? -1 : 1; l([x, 64, x + d * 8, 82, x + d * 2, 98, x + d * (14 + k % 3 * 4), 114], 5, k % 2 ? '#a05ae0' : '#c86af0'); }
    });
    crayon('bathtub_cray3', function (l, o, c) {
      // a whale, blowing, and a very small person very pleased about it
      l([12, 72, 24, 50, 58, 44, 88, 58, 104, 48, 118, 38, 114, 62, 100, 74, 70, 92, 32, 92, 12, 72], 6, '#2f86e8'); o(32, 66, 3, 4, 4, '#2a2a3a');
      l([20, 80, 40, 84, 54, 78], 4, '#2a2a3a'); l([52, 42, 48, 20, 36, 16], 4, '#4ac0f0'); l([54, 42, 58, 20, 70, 14], 4, '#4ac0f0');
      o(84, 34, 5, 5, 4, '#f0483c'); l([84, 39, 84, 54], 4, '#f0483c'); l([72, 34, 84, 44, 96, 32], 4, '#f0483c');
      l([6, 106, 30, 100, 56, 108, 84, 100, 120, 108], 5, '#3fbf5a');
    });
    crayon('bathtub_cray4', function (l, o) {
      // the King of the Bath
      o(66, 82, 42, 24, 6, '#ffb800', 'rgba(255,220,46,0.6)'); o(48, 48, 22, 20, 6, '#ffb800', 'rgba(255,220,46,0.6)');
      l([28, 48, 8, 52, 28, 58], 6, '#ff7a14'); o(42, 44, 3, 4, 5, '#2a2a3a');
      l([30, 28, 28, 8, 40, 18, 48, 4, 56, 18, 68, 8, 66, 28, 30, 28], 5, '#e8a010');
      l([4, 110, 30, 104, 60, 112, 90, 104, 124, 112], 6, '#2f86e8');
    });
    // a duck's feathers, moulded in rubber: rows of scallops, each lit along its edge
    paint('bathtub_feather', function (c) {
      c.clearRect(0, 0, C, C);
      for (var y = 0; y < 5; y++) {
        for (var x = -1; x < 5; x++) {
          var px = x * 32 + (y % 2 ? 16 : 0) + 16, py = y * 32 - 8;
          c.fillStyle = (x + y) % 2 ? 'rgba(255,255,255,0.13)' : 'rgba(255,150,0,0.10)';
          c.beginPath(); c.moveTo(px - 16, py); c.quadraticCurveTo(px - 16, py + 27, px, py + 30); c.quadraticCurveTo(px + 16, py + 27, px + 16, py); c.closePath(); c.fill();
          c.lineCap = 'round'; c.strokeStyle = 'rgba(200,96,0,0.30)'; c.lineWidth = 3;
          c.beginPath(); c.moveTo(px - 15, py + 10); c.quadraticCurveTo(px - 12, py + 27, px, py + 30); c.quadraticCurveTo(px + 12, py + 27, px + 15, py + 10); c.stroke();
          c.strokeStyle = 'rgba(255,255,255,0.42)'; c.lineWidth = 2;
          c.beginPath(); c.moveTo(px - 12, py + 12); c.quadraticCurveTo(px - 9, py + 24, px, py + 26.5); c.stroke();
        }
      }
    });
    // a bank of foam: bubbles crowding against each other, light all through it
    paint('bathtub_foam', function (c) {
      c.clearRect(0, 0, C, C);
      for (var i = 0; i < 70; i++) {
        var x = hash(i * 3.7) * C, y = hash(i * 8.3 + 5) * C, r = 3 + hash(i * 2.9) * hash(i * 7.1) * 16;
        [[0, 0], [C, 0], [-C, 0], [0, C], [0, -C]].forEach(function (o) {
          c.strokeStyle = 'rgba(140,206,236,0.34)'; c.lineWidth = 1.5; c.beginPath(); c.arc(x + o[0], y + o[1], r, 0, TAU); c.stroke();
          c.fillStyle = i % 3 ? 'rgba(214,240,255,0.16)' : 'rgba(255,214,240,0.16)'; c.fill();
          c.strokeStyle = 'rgba(255,255,255,0.95)'; c.lineWidth = 1.8; c.beginPath(); c.arc(x + o[0], y + o[1], r * 0.68, 3.5, 4.7); c.stroke();
        });
      }
    });
    // towelling: rows of little loops
    paint('bathtub_terry', function (c) {
      c.clearRect(0, 0, C, C);
      for (var y = 0; y < 16; y++) {
        for (var x = 0; x < 16; x++) {
          var px = x * 8 + (y % 2 ? 4 : 0), py = y * 8 + 4, k = hash(x * 3.3 + y * 7.9);
          c.strokeStyle = k > 0.5 ? 'rgba(255,255,255,0.32)' : 'rgba(40,10,30,0.17)'; c.lineWidth = 2;
          c.beginPath(); c.arc(px, py, 3, Math.PI * 0.9, Math.PI * 2.1); c.stroke();
        }
      }
    });
    // the label on the shampoo
    paint('bathtub_shampoo', function (c) {
      c.fillStyle = '#fff8ea'; c.fillRect(0, 0, C, C);
      c.strokeStyle = '#1f3a6a'; c.lineWidth = 4; rrect(c, 5, 5, 118, 118, 14); c.stroke();
      c.fillStyle = '#e8432e'; c.fillRect(8, 16, 112, 24);
      c.fillStyle = '#fff8ea'; c.font = 'bold 19px Verdana, sans-serif'; c.textAlign = 'center'; c.fillText('SEA DOG', 64, 35);
      c.fillStyle = '#1f3a6a'; c.font = 'bold 15px Verdana, sans-serif'; c.fillText('SHAMPOO', 64, 58);
      // a lighthouse with a head of lather
      c.fillStyle = '#e8432e'; c.beginPath(); c.moveTo(54, 108); c.lineTo(58, 78); c.lineTo(70, 78); c.lineTo(74, 108); c.closePath(); c.fill();
      c.fillStyle = '#ffffff'; c.fillRect(56, 88, 16, 7); c.fillStyle = '#ffd52e'; c.fillRect(58, 70, 12, 8);
      [[56, 68, 7], [64, 64, 9], [73, 68, 7]].forEach(function (q) { disc(c, q[0], q[1], q[2], '#8ad8f0'); disc(c, q[0] - 1, q[1] - 1, q[2] - 2, '#ffffff'); });
      c.fillStyle = 'rgba(255,213,46,0.6)'; c.beginPath(); c.moveTo(58, 72); c.lineTo(14, 62); c.lineTo(14, 84); c.closePath(); c.fill();
      c.beginPath(); c.moveTo(70, 72); c.lineTo(114, 62); c.lineTo(114, 84); c.closePath(); c.fill();
      c.fillStyle = '#1f3a6a'; c.font = 'bold 8px Verdana, sans-serif'; c.fillText('FOR SALTY SCALPS', 64, 118);
    });
    // the submarine's dials
    paint('bathtub_gauges', function (c) {
      c.fillStyle = '#8a98a6'; c.fillRect(0, 0, C, C);
      [[34, 34, 26, 'DEEP'], [94, 34, 26, 'WET'], [34, 94, 26, 'SOAP'], [94, 94, 26, 'TEA']].forEach(function (q, n) {
        disc(c, q[0], q[1], q[2], '#e8b84a'); disc(c, q[0], q[1], q[2] - 4, '#fffdf2');
        for (var k = 0; k < 9; k++) { var a = 2.4 + k * 0.56; line(c, [q[0] + Math.cos(a) * 16, q[1] + Math.sin(a) * 16, q[0] + Math.cos(a) * 20, q[1] + Math.sin(a) * 20], 2, k > 6 ? '#e8432e' : '#2a3a4a'); }
        var b = 2.6 + n * 1.3; line(c, [q[0], q[1], q[0] + Math.cos(b) * 15, q[1] + Math.sin(b) * 15], 3, '#e8432e'); disc(c, q[0], q[1], 3, '#2a3a4a');
        c.fillStyle = '#2a3a4a'; c.font = 'bold 9px Verdana, sans-serif'; c.textAlign = 'center'; c.fillText(q[3], q[0], q[1] + 14);
      });
    });

    /* The book's two pages, each painted as one picture 256 across and cut
       into the four squares it is printed in. */
    var page = function (name, draw) {
      for (var j = 0; j < 2; j++) {
        for (var i = 0; i < 2; i++) {
          (function (i, j) {
            paint('bathtub_' + name + j + i, function (c) { c.save(); c.translate(-i * C, -j * C); draw(c); c.restore(); });
          })(i, j);
        }
      }
    };
    page('map', function (c) {
      // the chart of the bath, as whoever is in it would draw it
      c.fillStyle = '#fbeccb'; c.fillRect(0, 0, 256, 256);
      c.strokeStyle = '#8a5a2a'; c.lineWidth = 5; rrect(c, 8, 8, 240, 240, 20); c.stroke(); c.lineWidth = 2; rrect(c, 15, 15, 226, 226, 15); c.stroke();
      for (var w = 0; w < 26; w++) {
        var wx = 26 + hash(w * 3.1) * 200, wy = 50 + hash(w * 7.7) * 180;
        c.strokeStyle = 'rgba(58,150,200,0.55)'; c.lineWidth = 2; c.beginPath(); c.arc(wx, wy, 6, Math.PI + 0.4, TAU - 0.4); c.stroke(); c.beginPath(); c.arc(wx + 11, wy, 6, Math.PI + 0.4, TAU - 0.4); c.stroke();
      }
      function isle(pts, col) { c.fillStyle = col; c.strokeStyle = '#8a5a2a'; c.lineWidth = 3; c.beginPath(); c.moveTo(pts[0], pts[1]); for (var k = 2; k < pts.length; k += 4) c.quadraticCurveTo(pts[k], pts[k + 1], pts[k + 2], pts[k + 3]); c.closePath(); c.fill(); c.stroke(); }
      isle([96, 118, 100, 82, 138, 88, 176, 92, 170, 126, 166, 158, 128, 152, 92, 150, 96, 118], '#ffd84a');           // the duck
      disc(c, 128, 104, 15, '#ffe27a'); c.strokeStyle = '#8a5a2a'; c.lineWidth = 3; c.beginPath(); c.arc(128, 104, 15, 0, TAU); c.stroke();
      c.fillStyle = '#ff8a24'; c.beginPath(); c.moveTo(120, 114); c.lineTo(136, 114); c.lineTo(128, 128); c.closePath(); c.fill(); disc(c, 122, 101, 2.5, '#2a2018'); disc(c, 134, 101, 2.5, '#2a2018');
      isle([44, 74, 50, 50, 76, 56, 92, 66, 84, 84, 62, 98, 44, 74], '#ff9ac8'); isle([174, 66, 190, 48, 210, 60, 220, 78, 198, 90, 176, 88, 174, 66], '#9af0c8');
      isle([30, 178, 40, 152, 66, 164, 80, 184, 60, 204, 30, 208, 30, 178], '#ffb84a');
      c.strokeStyle = '#c8321e'; c.lineWidth = 4; c.setLineDash([8, 7]); c.beginPath(); c.moveTo(26, 128); c.quadraticCurveTo(60, 110, 92, 126); c.moveTo(150, 152); c.quadraticCurveTo(196, 160, 172, 188); c.quadraticCurveTo(160, 204, 164, 170); c.stroke(); c.setLineDash([]);
      line(c, [150, 160, 176, 186], 8, '#d8241e'); line(c, [176, 160, 150, 186], 8, '#d8241e');
      // the monster in the corner, the rose, the title
      c.strokeStyle = '#3a8a5a'; c.lineWidth = 8; c.beginPath(); c.moveTo(196, 214); c.quadraticCurveTo(202, 184, 214, 208); c.quadraticCurveTo(224, 228, 232, 200); c.stroke(); disc(c, 232, 196, 7, '#3a8a5a'); disc(c, 234, 194, 2, '#ffffff');
      star(c, 46, 228, 14, '#c8321e'); c.fillStyle = '#8a5a2a'; c.font = 'bold 13px Georgia, serif'; c.textAlign = 'center'; c.fillText('N', 46, 211);
      c.fillStyle = '#7a2a1a'; c.font = 'bold 22px Georgia, serif'; c.fillText('HERE BE SUDS', 128, 40);
      c.font = 'italic bold 12px Georgia, serif'; c.fillText('ye King of ye Bath', 134, 172 + 34); c.fillText('Mt. Soapmore', 68, 112);
    });
    page('tale', function (c) {
      // the story so far, and what Gran wrote in the front
      c.fillStyle = '#fdf7e6'; c.fillRect(0, 0, 256, 256);
      c.fillStyle = '#c8321e'; c.font = 'bold 30px Georgia, serif'; c.textAlign = 'left'; c.fillText('O', 24, 54);
      c.fillStyle = '#4a3a2a'; c.font = 'bold 13px Georgia, serif';
      ['nce there was a pirate who', 'had not washed since the'].forEach(function (s, k) { c.fillText(s, 50, 40 + k * 16); });
      ['Tuesday before last. The sea', 'itself had begun to complain.', '"Very well," said he, and he', 'took the soap, and he took', 'the duck; and that was the', 'last dry day they ever had.'].forEach(function (s, k) { c.fillText(s, 24, 76 + k * 16); });
      // the picture: him, the soap, a face like thunder
      c.fillStyle = '#bfe8f4'; rrect(c, 146, 172, 92, 66, 8); c.fill(); c.strokeStyle = '#8a5a2a'; c.lineWidth = 3; c.stroke();
      for (var k = 0; k < 7; k++) disc(c, 154 + k * 13, 226 - (k % 2) * 4, 10, '#ffffff');
      disc(c, 192, 200, 14, '#f2b892'); c.fillStyle = '#22242c'; c.beginPath(); c.moveTo(170, 192); c.quadraticCurveTo(192, 168, 214, 192); c.closePath(); c.fill();
      line(c, [184, 197, 190, 200], 3, '#22242c'); line(c, [202, 197, 196, 200], 3, '#22242c'); line(c, [186, 209, 192, 206, 199, 209], 3, '#22242c');
      c.fillStyle = '#ff9ac8'; rrect(c, 210, 204, 20, 12, 5); c.fill();
      // and across the bottom, in biro, a kiss as big as they could make it
      c.fillStyle = '#3a6ac8'; c.font = 'italic bold 16px Georgia, serif'; c.textAlign = 'center';
      c.save(); c.translate(76, 222); c.rotate(-0.08); c.fillText('Happy Bathday!', 0, 0); c.restore();
      c.save(); c.translate(44, 186); c.rotate(-0.08); c.fillText('love, Gran', 0, 0); c.restore();
      line(c, [81, 162, 105, 184], 6, '#3a6ac8'); line(c, [105, 161, 82, 185], 6, '#3a6ac8');
    });
  }

  // ================================================================== rigs
  var Rigs = global.Rigs;
  /* The bubbles as the twist's client half (below) has them, for the scenery:
     is the tap running, and since when. */
  var TUB = global.PBTub = global.PBTub || { on: false, since: -99, off: -99 };
  /* How hard the tap is running, 0..1: it opens and closes over a second or
     two (``t`` is the rigs' clock). */
  function flow(ctx, t) {
    var tw = ctx && ctx.twist ? ctx.twist() : null, on = TUB.on || !!(tw && tw.on && tw.kind === 'bubbles');
    if (on !== TUB.was) { TUB.flip = TUB.was === undefined ? -99 : t; TUB.was = on; }
    var k = ease((t - TUB.flip) / 1.6);
    return on ? k : 1 - k;
  }

  if (Rigs) {
    var frame = Rigs.frame, child = Rigs.child, point = Rigs.point;
    var CHROME = '#d6e2ea', DARK = '#93a6b4', PALE = '#eef5f9', BRASS = '#eab443';
    var TOYS = ['#f0483c', '#ff9a24', '#ffd52e', '#3fbf5a', '#2f9cf0', '#a05ae0', '#ff6fb0'];
    var players = function (ctx) { return ctx && ctx.players ? ctx.players() : []; };
    var near = function (ctx, p, r) {
      var v = ctx && ctx.viewer ? ctx.viewer() : null;
      return !!(v && v.eye && Math.hypot(v.eye[0] - p[0], v.eye[1] - p[1], v.eye[2] - p[2]) < r);
    };
    var nearest = function (ctx, p, r) {
      var best = null, bd = r;
      players(ctx).forEach(function (pl) {
        var d = Math.hypot(pl.pos[0] - p[0], pl.pos[2] - p[2]);
        if (d < bd) { bd = d; best = pl; }
      });
      return best;
    };
    var say = function (ctx, name, at, vol) { if (ctx && ctx.sound) ctx.sound(name, at, vol); };
    var wrapA = function (a) { while (a > Math.PI) a -= TAU; while (a < -Math.PI) a += TAU; return a; };

    // ------------------------------------------------------------- the water works
    /* The tap: its two wheels, spinning open and shut; a drip that swells and
       falls and rings on the water; and, when it runs, the whole torrent of it
       down into the plughole. */
    Rigs.register('bathtub_tap', function (spec, ctx) {
      var p = spec.p, turn = 0, last = null, dripped = -1, roar = -99, H = p[1] + 1;
      return {
        radius: 80,
        update: function (dt, t) {
          var k = flow(ctx, t);
          turn += dt * (k > 0.02 && k < 0.98 ? 5.5 : 0);
          var n = Math.floor(t / 3.1);
          if (k < 0.05 && n !== dripped && t / 3.1 - n > 0.62) {
            dripped = n;
            if (near(ctx, [p[0], 0, p[2]], 90)) say(ctx, 'pb_bathtub_drip', [p[0], 0, p[2]], 0.5);
          }
          if (k > 0.3 && t - roar > 1.9) { roar = t; if (near(ctx, p, 170)) say(ctx, 'pb_bathtub_run', [p[0], 0, p[2]], 0.55 * k); }
          last = t;
        },
        draw: function (pen, t) {
          var k = flow(ctx, t);
          // the wheels, hot and cold
          [-1, 1].forEach(function (s) {
            var hub = [p[0] + s * 26, p[1] + 19.4, p[2] - 39.4];
            var f = child(frame(hub, 0, 1), [0, 0, 0], 0, 0, s * turn + 0.3);
            pen.part(f, 'cyl', [0, 0, -1.6], [3.2, 5.0, 3.2], DARK, { rx: Math.PI / 2, m: 'metal' });
            pen.part(f, 'torus', [0, 0, 1.2], [13.4, 5.2, 13.4], CHROME, { rx: Math.PI / 2, m: 'metal' });
            for (var q = 0; q < 2; q++) pen.part(f, 'box', [0, 0, 1.1], [1.3, 12.4, 1.1], CHROME, { rz: q * Math.PI / 2, m: 'metal' });
            for (q = 0; q < 4; q++) {
              var a = q * Math.PI / 2;
              pen.part(f, 'sph', [Math.cos(a) * 7.6, Math.sin(a) * 7.6, 1.2], [2.6, 2.6, 2.6], PALE, { m: 'metal' });
            }
            pen.part(f, 'cyl', [0, 0, 1.9], [5.0, 1.6, 5.0], s < 0 ? '#f0383c' : '#2f86f0', { rx: Math.PI / 2 });
            pen.part(frame([hub[0], hub[1], hub[2] + 2.76], 0, 1), 'box', [0, 0, 0], [3.0, 3.0, 0.1], s < 0 ? '#f0383c' : '#2f86f0',
                     { dec: s < 0 ? 't~H~#f0383c~#ffffff~1.00' : 't~C~#2f86f0~#ffffff~1.00' });
          });
          if (k > 0.01) {
            // the torrent: a clear column, ropes of white twisting down it
            var W = 6.4 * k;
            pen.part(frame([p[0], p[1] - H / 2 - 1.6, p[2]], t * 2, 1), 'cyl', [0, 0, 0], [W, H + 3, W], '#7adcf4', { a: 0.62 });
            pen.part(frame([p[0], p[1] - H / 2 - 1.6, p[2]], -t * 3, 1), 'cyl', [0, 0, 0], [W * 0.62, H + 3, W * 0.62], '#e8fbff', { a: 0.6 });
            for (var i = 0; i < 20; i++) {
              var u = (t * 1.9 + i / 20) % 1, an = i * 2.4 + t * 1.5, r = W * 0.42;
              pen.part(frame([p[0] + Math.cos(an) * r, p[1] - u * (H + 2), p[2] + Math.sin(an) * r], an, 1), 'box', [0, 0, 0],
                       [0.7, 5.5, 0.7], '#ffffff', { a: 0.8 });
            }
            // where it lands: a churn of foam, spray thrown up out of it
            for (i = 0; i < 16; i++) {
              var b = i * TAU / 16 + t * 0.7, rr = (5.2 + 1.8 * Math.sin(t * 5 + i * 1.7)) * (0.5 + 0.5 * k), sz = 3.4 + 1.2 * Math.sin(t * 6 + i);
              pen.part(frame([p[0] + Math.cos(b) * rr, 0.2 + Math.sin(t * 7 + i) * 0.6, p[2] + Math.sin(b) * rr], 0, 1), 'sph', [0, 0, 0],
                       [sz, sz * 0.8, sz], i % 3 ? '#ffffff' : '#dff6ff', { a: 0.9 });
            }
            for (i = 0; i < 14; i++) {
              var v = (t * 1.4 + i / 14) % 1, c = i * 2.399, d = 4 + v * 13 * k;
              pen.part(frame([p[0] + Math.cos(c) * d, 1 + Math.sin(v * Math.PI) * 9 * k, p[2] + Math.sin(c) * d], 0, 1), 'sph', [0, 0, 0],
                       [1.1, 1.1, 1.1], '#eafaff', { a: 0.8 * (1 - v) });
            }
            for (i = 0; i < 3; i++) {
              var g = (t * 0.5 + i / 3) % 1, R = 10 + g * 46;
              pen.part(frame([p[0], -0.86, p[2]], 0, 1), 'torus', [0, 0, 0], [R, 0.7, R], '#ffffff', { a: 0.55 * (1 - g) * k });
            }
            return;
          }
          // a drip: it hangs, it falls, it rings
          var q2 = t / 3.1, w = q2 - Math.floor(q2);
          if (w < 0.45) {
            var s2 = 0.5 + 1.7 * ease(w / 0.45);
            pen.part(frame([p[0], p[1] - s2 * 0.4, p[2]], 0, 1), 'sph', [0, 0, 0], [s2, s2 * 1.35, s2], '#9ae8fa', { a: 0.85 });
          } else if (w < 0.62) {
            var f2 = (w - 0.45) / 0.17;
            pen.part(frame([p[0], p[1] - f2 * f2 * H, p[2]], 0, 1), 'sph', [0, 0, 0], [1.8, 3.2, 1.8], '#9ae8fa', { a: 0.85 });
          }
          if (w > 0.62) {
            var e = (w - 0.62) / 0.38;
            for (i = 0; i < 3; i++) {
              var R2 = (e * 26 - i * 5);
              if (R2 > 0.6) pen.part(frame([p[0], -0.84, p[2]], 0, 1), 'torus', [0, 0, 0], [R2, 0.5, R2], '#ffffff', { a: 0.7 * (1 - e) });
            }
            if (e < 0.35) pen.part(frame([p[0], -0.4 + Math.sin(e / 0.35 * Math.PI) * 3.4, p[2]], 0, 1), 'sph', [0, 0, 0], [1.2, 1.8, 1.2], '#dff8ff', { a: 0.9 });
          }
        }
      };
    });

    /* The plughole: the water going round it, and under the tub the falls it
       makes into the sump. */
    Rigs.register('bathtub_drain', function (spec, ctx) {
      var x = spec.p[0], z = spec.p[2], y = spec.p[1], R = 8, low = spec.low || -18, at = -99;
      return {
        radius: 60,
        update: function (dt, t) {
          if (t - at > 2.4 && near(ctx, [x, low + 4, z], 34)) { at = t; say(ctx, 'pb_bathtub_falls', [x, low, z], 0.5); }
        },
        draw: function (pen, t) {
          // arms of white winding in to the middle
          for (var a = 0; a < 4; a++) {
            for (var i = 0; i < 9; i++) {
              var u = (i + (t * 1.1) % 1) / 9, r = R * 1.7 * (1 - u) + 1.2, an = a * TAU / 4 + u * 3.4 - t * 1.5;
              pen.part(frame([x + Math.cos(an) * r, y + 0.12 - u * 0.12, z + Math.sin(an) * r], -an - 0.35, 1), 'box', [0, 0, 0],
                       [0.8 + (1 - u) * 0.7, 0.1, 3.4 * (1 - u) + 1.2], '#ffffff', { a: 0.75 * Math.min(1, u * 5) });
            }
          }
          pen.part(frame([x, y + 0.05, z], 0, 1), 'cyl', [0, 0, 0], [5.4, 0.1, 5.4], '#0a4a6a', { a: 0.55 });
          // the falls: sheets round the throat, ropes of spray, the churn
          var k = 0.55 + 0.45 * flow(ctx, t), top = -4.4, h = top - low;
          for (i = 0; i < 12; i++) {
            var b = i * TAU / 12, rr = 5.4 + Math.sin(t * 2 + i) * 0.3;
            pen.part(frame([x + Math.cos(b) * rr, low + h / 2, z + Math.sin(b) * rr], -b, 1), 'box', [0, 0, 0], [0.4, h, 3.0], i % 2 ? '#8ae4f6' : '#c8f4ff', { a: 0.42 * k });
            var v = (t * 1.6 + i * 0.37) % 1;
            pen.part(frame([x + Math.cos(b) * (rr + 0.4), top - v * h, z + Math.sin(b) * (rr + 0.4)], -b, 1), 'box', [0, 0, 0], [0.5, 3.4, 0.9], '#ffffff', { a: 0.75 * k });
          }
          for (i = 0; i < 14; i++) {
            var c = i * TAU / 14 + t * 0.4, s = 2.0 + Math.sin(t * 5 + i * 1.3) * 0.8;
            pen.part(frame([x + Math.cos(c) * 6.0, low + 0.1, z + Math.sin(c) * 6.0], 0, 1), 'sph', [0, 0, 0], [s, s * 0.8, s], '#ffffff', { a: 0.85 });
          }
          for (i = 0; i < 2; i++) {
            var g = (t * 0.5 + i / 2) % 1, Q = 13 + g * 14;
            pen.part(frame([x, low + 0.06, z], 0, 1), 'torus', [0, 0, 0], [Q, 0.5, Q], '#ffffff', { a: 0.5 * (1 - g) });
          }
        }
      };
    });

    /* Foam: nothing much until the tap runs, and then banks of it swelling up
       over the shallows. */
    Rigs.register('bathtub_foam', function (spec, ctx) {
      var spots = spec.spots || [];
      return {
        radius: 190, at: spec.p,
        draw: function (pen, t) {
          var k = flow(ctx, t);
          for (var i = 0; i < spots.length; i++) {
            var s = spots[i], n = 5, big = 0.55 + k * 1.9;
            if (pen.away([s[0], s[1], s[2]]) > 260) continue;
            for (var j = 0; j < n; j++) {
              var a = j * 2.4 + i, r = (j ? 2.2 + (j % 3) * 1.1 : 0) * big, h = hash(i * 7 + j);
              var sz = (0.9 + h * 1.0) * (1 + k * 3.4);
              pen.part(frame([s[0] + Math.cos(a) * r + Math.sin(t * 0.4 + i) * 0.5, s[1] + 0.1 + Math.sin(t * 1.1 + i + j) * 0.12, s[2] + Math.sin(a) * r], 0, 1),
                       'sph', [0, 0, 0], [sz * 1.25, sz * 0.8, sz * 1.25], (i + j) % 4 === 0 ? '#ffeaf6' : ((i + j) % 4 === 1 ? '#e6f8ff' : '#ffffff'));
            }
          }
        }
      };
    });

    /* Little bubbles always on their way up from somewhere, pearly, each going
       out with a wink. */
    Rigs.register('bathtub_motes', function (spec, ctx) {
      var n = spec.n || 60, x0 = spec.p[0], z0 = spec.p[2], rx = spec.rx || 160, rz = spec.rz || 116;
      return {
        radius: 220,
        draw: function (pen, t) {
          var many = n * (1 + flow(ctx, t));
          for (var i = 0; i < many; i++) {
            var life = 9 + hash(i * 3.3) * 8, u = (t / life + hash(i * 1.7)) % 1, turn = Math.floor(t / life + hash(i * 1.7));
            var x = x0 + (hash(i * 5.1 + turn * 0.7) - 0.5) * 2 * rx, z = z0 + (hash(i * 9.7 + turn * 1.3) - 0.5) * 2 * rz;
            var p = [x + Math.sin(t * 0.8 + i) * 1.6, -0.6 + u * (26 + hash(i) * 30), z + Math.cos(t * 0.7 + i * 2) * 1.6];
            if (pen.away(p) > 170) continue;
            var s = (0.6 + hash(i * 2.2) * 1.5) * Math.min(1, u * 9), a = u > 0.97 ? (1 - u) / 0.03 : 1;
            bubble(pen, p, s, t, i, a * 0.8);
          }
        }
      };
    });
    /* One bubble: a skin of thin colour, a rim, two glints. */
    function bubble(pen, p, s, t, i, a) {
      var f = frame(p, 0, 1), hue = ['#ffb0e4', '#a8f0ff', '#c8b8ff', '#b8ffd8'][i % 4];
      pen.part(f, 'sph', [0, 0, 0], [s, s, s], hue, { a: 0.22 * a, m: 'glass' });
      pen.part(f, 'sph', [-s * 0.2, s * 0.24, s * 0.2], [s * 0.24, s * 0.18, s * 0.24], '#ffffff', { a: 0.9 * a, m: 'neon' });
      if (s > 1.2) pen.part(f, 'sph', [s * 0.24, -s * 0.22, s * 0.1], [s * 0.14, s * 0.1, s * 0.14], '#ffffff', { a: 0.6 * a, m: 'neon' });
    }

    /* Bath bombs fizzing: froth at the water's edge, colour coming off it. */
    Rigs.register('bathtub_fizz', function (spec) {
      var cols = spec.colours || ['#ff9ad0', '#ffe27a', '#8ad8ff'], r = spec.r || 9;
      return {
        radius: 40,
        draw: function (pen, t) {
          if (!pen.near) return;
          for (var i = 0; i < 18; i++) {
            var u = (t * (0.35 + hash(i) * 0.3) + hash(i * 3)) % 1, a = i * 2.4, rr = r * (0.75 + hash(i * 5) * 0.35), s = 0.6 + hash(i * 7) * 1.1;
            pen.part(frame([spec.p[0] + Math.cos(a) * rr, spec.p[1] + u * 4.5, spec.p[2] + Math.sin(a) * rr], 0, 1), 'sph', [0, 0, 0],
                     [s, s, s], i % 2 ? '#ffffff' : cols[i % 3], { a: 0.85 * (1 - u) });
          }
          for (i = 0; i < 4; i++) {
            var g = (t * 0.12 + i / 4) % 1, R = r * 2 + g * 17;
            pen.part(frame([spec.p[0], spec.p[1] - 0.02 * i, spec.p[2]], i, 1), 'cyl', [0, 0, 0], [R, 0.06, R], cols[i % 3], { a: 0.32 * (1 - g) });
          }
        }
      };
    });

    /* Steam: big soft slow puffs. */
    Rigs.register('bathtub_steam', function (spec) {
      var n = spec.n || 6, w = spec.w || 10, h = spec.h || 26, seed = spec.seed || 0;
      return {
        radius: w + h,
        draw: function (pen, t) {
          for (var i = 0; i < n; i++) {
            var u = (t * 0.07 * (spec.fast || 1) + i / n + seed * 0.17) % 1, s = (3 + u * 9) * (spec.s || 1);
            pen.part(frame([spec.p[0] + Math.sin(i * 2.4 + seed) * w * 0.5 + Math.sin(t * 0.4 + i) * 1.6, spec.p[1] + u * h, spec.p[2] + Math.cos(i * 1.9 + seed) * w * 0.5], 0, 1),
                     'sph', [0, 0, 0], [s * 1.3, s, s * 1.3], '#ffffff', { a: 0.2 * Math.sin(u * Math.PI) });
          }
        }
      };
    });

    // ----------------------------------------------------------- somebody enormous
    /* The toes: still for a while, then a wiggle runs along them, a nail in the
       crew's colour on each. */
    Rigs.register('bathtub_toes', function (spec, ctx) {
      var toes = spec.toes || [], last = -99;
      return {
        radius: 40,
        draw: function (pen, t) {
          var w = (t + (spec.seed || 0) * 6.5) % 17, sk = '#f7bea2';
          if (w < 3 && t - last > 10) { last = t; if (near(ctx, spec.p, 50)) say(ctx, 'pb_bathtub_wiggle', spec.p, 0.4); }
          toes.forEach(function (q, i) {
            // [x, top, z of the tip, width]
            var u = w - i * 0.16, lift = u > 0 && u < 2.4 ? Math.max(0, Math.sin(u * 7.8)) * 1.3 * (1 - u / 2.4) : 0;
            var f = child(frame([q[0], q[1] - 1.2, q[2] + 5], 0, 1), [0, 0, 0], lift * 0.16, 0, 0);
            pen.part(f, 'box', [0, 0.2, -5.2], [q[3] + 0.24, 2.6, 8.6], sk);
            pen.part(f, 'box', [0, 1.62, -7.4], [q[3] * 0.66, 0.34, 3.4], spec.nail || '#3f9cf0');
            pen.part(f, 'box', [0, 1.8, -7.9], [q[3] * 0.4, 0.06, 1.6], '#ffffff', { a: 0.6 });
          });
        }
      };
    });

    /* The snorkel: a breath let go every few seconds, a tune hummed under the
       foam now and again. */
    Rigs.register('bathtub_snorkel', function (spec, ctx) {
      var hum = -99, puff = -1;
      return {
        radius: 60,
        update: function (dt, t) {
          if (t - hum > 23 && near(ctx, spec.p, 130)) { hum = t; say(ctx, 'pb_bathtub_hum', [spec.p[0], 20, spec.p[2]], 0.6); }
          var n = Math.floor(t / 5.2);
          if (n !== puff) { puff = n; if (near(ctx, spec.p, 80)) say(ctx, 'pb_bathtub_puff', spec.p, 0.4); }
        },
        draw: function (pen, t) {
          var u = (t / 5.2) % 1;
          for (var i = 0; i < 7; i++) {
            var v = u * 1.9 - i * 0.09;
            if (v < 0 || v > 1) continue;
            var s = 2.2 + v * 9;
            pen.part(frame([spec.p[0] + Math.sin(i * 1.9) * v * 4 + v * v * 7, spec.p[1] + v * 21, spec.p[2] + Math.cos(i * 2.3) * v * 3], 0, 1), 'sph', [0, 0, 0],
                     [s, s * 0.85, s], '#ffffff', { a: 0.55 * (1 - v) });
          }
        }
      };
    });

    /* Every so often an arm comes up out of the foam with a toy seaplane in its
       hand, and flies it round the bay, with the noise. */
    Rigs.register('bathtub_hand', function (spec, ctx) {
      var S = [spec.p[0], spec.p[1], spec.p[2]], CYCLE = 58, AIR = 21, buzz = -99, SK = '#f7bea2', SH = '#eaa588';
      var C = spec.c_p || [S[0] + 14, 74, S[2] - 56];
      function where(u) {
        // up out of the foam, twice round, down again
        var a = -Math.PI / 2 + ease((u - 0.12) / 0.76) * TAU * 2, k = Math.min(ease(u / 0.12), ease((1 - u) / 0.12));
        var fly = [C[0] + Math.cos(a) * 46, C[1] + Math.sin(a * 1.5) * 8, C[2] + Math.sin(a) * 34];
        return [lerp(S[0] + 6, fly[0], k), lerp(S[1] - 4, fly[1], k), lerp(S[2] - 6, fly[2], k)];
      }
      return {
        radius: 130, at: [S[0], 60, S[2] - 40],
        update: function (dt, t) {
          var u = (t % CYCLE) / AIR;
          if (u < 1 && u > 0.05 && t - buzz > 1.5) { buzz = t; var p = where(u); if (near(ctx, p, 150)) say(ctx, 'pb_bathtub_plane', p, 0.45); }
        },
        draw: function (pen, t) {
          var u = (t % CYCLE) / AIR;
          if (u >= 1) return;
          var p = where(u), q = where(Math.min(1, u + 0.012)), o = where(Math.max(0, u - 0.012));
          var hd = Math.atan2(q[0] - o[0], q[2] - o[2]);
          var bank = clamp(wrapA(Math.atan2(q[0] - p[0], q[2] - p[2]) - Math.atan2(p[0] - o[0], p[2] - o[2])) * 9, -0.6, 0.6);
          if (u < 0.08 || u > 0.92) { hd = Math.PI; bank = 0; }
          var f = child(frame(p, hd, 1), [0, 0, 0], u < 0.12 ? -0.5 : (u > 0.88 ? 0.5 : Math.sin(t * 1.3) * 0.08), 0, bank);
          // the plane: red and cream, its floats, its propeller going
          pen.part(f, 'box', [0, 0, 0], [4.4, 4.4, 15], '#f0383c'); pen.part(f, 'box', [0, 0.2, 8.6], [3.6, 3.6, 2.6], '#ffd52e');
          pen.part(f, 'box', [0, 0.4, -10], [2.6, 2.6, 6], '#f0383c'); pen.part(f, 'box', [0, 2.9, 2.4], [2.6, 1.8, 3.6], '#8ae4ff', { a: 0.75 });
          pen.part(f, 'box', [0, 2.2, 1.6], [27, 0.9, 5.4], '#fff2d8'); pen.part(f, 'box', [0, 2.68, 1.6], [4.4, 0.12, 5.4], '#f0383c');
          [-1, 1].forEach(function (s) {
            pen.part(f, 'box', [s * 10.4, 2.7, 1.6], [3.6, 0.12, 5.4], '#f0383c');
            pen.part(f, 'box', [s * 4.2, -5.2, 1.6], [2.4, 2.2, 13], '#ffd52e'); pen.part(f, 'box', [s * 4.2, -4.6, 8.8], [2.0, 1.4, 1.6], '#ffd52e');
            pen.rod(point(f, [s * 1.8, -1.8, 4]), point(f, [s * 4.2, -4.4, 4]), 0.5, '#5a6a76'); pen.rod(point(f, [s * 1.8, -1.8, -2]), point(f, [s * 4.2, -4.4, -2]), 0.5, '#5a6a76');
          });
          pen.part(f, 'box', [0, 1.4, -12.2], [10, 0.7, 3], '#fff2d8'); pen.part(f, 'box', [0, 3.6, -12.6], [0.7, 5, 3], '#fff2d8');
          pen.part(f, 'box', [0, 0.2, 10.3], [9.4, 0.9, 0.3], '#5a3a22', { rz: t * 31 }); pen.part(f, 'cyl', [0, 0.2, 10.2], [9.6, 0.1, 9.6], '#ffffff', { rx: Math.PI / 2, a: 0.22 });
          // the hand, closed over it from behind
          var h = child(f, [0, 3.4, -4.6], 0.1, 0, 0);
          pen.part(h, 'box', [0, 3.0, -1.6], [8.4, 4.6, 8.4], SK);
          for (var i = 0; i < 4; i++) {
            var fx = -3.3 + i * 2.2;
            pen.part(h, 'box', [fx, 3.4, 4.0], [2.0, 2.6, 4.6], SK, { rx: 0.35 }); pen.part(h, 'box', [fx + (fx < 0 ? -0.5 : 0.5), 0.6, 6.4], [1.8, 4.4, 2.0], SH, { rx: -0.2 });
          }
          pen.part(h, 'box', [-4.6, 0.2, 0.4], [2.2, 6.4, 2.6], SK, { rz: -0.25 });
          // the arm back to the foam: two long bones and an elbow in the air
          var w = point(h, [0, 3.2, -5.4]), dx = w[0] - S[0], dy = w[1] - S[1], dz = w[2] - S[2], D = Math.max(1, Math.hypot(dx, dy, dz));
          var L1 = Math.max(46, D * 0.52), L2 = Math.max(48, D * 0.52), A = (L1 * L1 - L2 * L2 + D * D) / (2 * D), B = Math.sqrt(Math.max(1, L1 * L1 - A * A));
          var ux = dx / D, uy = dy / D, uz = dz / D, px = -uy * ux, py = 1 - uy * uy, pz = -uy * uz, pl = Math.hypot(px, py, pz) || 1;
          var E = [S[0] + ux * A + (px / pl) * B, S[1] + uy * A + (py / pl) * B, S[2] + uz * A + (pz / pl) * B];
          pen.rod(S, E, 9.4, SK, null, 'box'); pen.rod(E, w, 7.4, SK, null, 'box');
          pen.part(frame(E, Math.atan2(dx, dz), 1), 'box', [0, 0, 0], [9.8, 9.2, 9.8], SH);
          // water running off it
          for (i = 0; i < 10; i++) {
            var v = (t * 0.9 + i / 10) % 1, m = i % 2 ? E : w, n = i % 2 ? S : E, e = hash(i * 3 + Math.floor(t * 0.9 + i / 10));
            var from = [lerp(m[0], n[0], e), lerp(m[1], n[1], e) - 5, lerp(m[2], n[2], e)];
            pen.part(frame([from[0], from[1] - v * v * 40, from[2]], 0, 1), 'sph', [0, 0, 0], [0.8, 1.6, 0.8], '#a8ecfa', { a: 0.8 * (1 - v) });
          }
        }
      };
    });

    // ------------------------------------------------------------- beasts and toys
    /* The cat on the window sill, a good deal bigger than a galleon: a ginger
       tabby all of boxes.  Her tail hangs down over the tiles and thinks its own
       thoughts; she watches the toy plane, or whoever is nearest, and when there
       are bubbles she cannot help herself. */
    Rigs.register('bathtub_cat', function (spec, ctx) {
      var FUR = '#f59a38', LIGHT = '#ffdcae', DARK = '#c86a1c', look = 0, lift = 0, purr = -99, seed = spec.seed || 0;
      function stripes(pen, f, y0, n, w, d, step) {
        for (var i = 0; i < n; i++) pen.part(f, 'box', [0, y0 + i * step, 0], [w + 0.16, step * 0.32, d + 0.16], DARK);
      }
      return {
        radius: 60, blocks: true,
        update: function (dt, t) {
          var who = nearest(ctx, spec.p, 260), cyc = t % 58, want = Math.sin(t * 0.21 + seed) * 0.5;
          if (cyc < 21) want = Math.sin(t * 0.55) * 0.7;
          else if (who) want = clamp(wrapA(Math.atan2(who.pos[0] - spec.p[0], who.pos[2] - spec.p[2])), -1.0, 1.0);
          look = Rigs.approach(look, want, 1.8, dt);
          lift = Rigs.approach(lift, flow(ctx, t) > 0.5 && Math.sin(t * 0.9) > 0.1 ? 1 : 0, 3, dt);
          if (t - purr > 7 && near(ctx, spec.p, 42)) { purr = t; say(ctx, 'pb_bathtub_purr', spec.p, 0.5); }
        },
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw || 0, spec.s || 1), br = Math.sin(t * 1.4) * 0.25;
          // haunches, the back up to the shoulders, a white shirt front
          pen.part(f, 'box', [0, 6.2, -2.0], [17 + br, 12.4, 13], FUR);
          pen.part(f, 'box', [-7.4, 4.4, 2.2], [5.4, 8.8, 9.4], FUR); pen.part(f, 'box', [7.4, 4.4, 2.2], [5.4, 8.8, 9.4], FUR);
          pen.part(f, 'box', [-7.6, 1.3, 7.4], [4.6, 2.6, 5.4], LIGHT); pen.part(f, 'box', [7.6, 1.3, 7.4], [4.6, 2.6, 5.4], LIGHT);
          var g = child(f, [0, 12, -1.0], 0.12, 0, 0);
          pen.part(g, 'box', [0, 4.4, 0], [13.4 + br, 10.4, 10.4], FUR); pen.part(g, 'box', [0, 3.4, 4.6], [7.4, 11.4, 2.0], LIGHT);
          for (var i = 0; i < 3; i++) pen.part(g, 'box', [0, 1.6 + i * 3.2, -0.6], [13.7 + br, 1.0, 9.6], DARK);
          for (i = 0; i < 3; i++) pen.part(f, 'box', [0, 3.4 + i * 3.3, -2.8], [17.3 + br, 1.1, 11.8], DARK);
          // forelegs: one lifts to bat at what goes by
          [-1, 1].forEach(function (s) {
            var up = s > 0 ? lift : 0, bat = up * (1.35 + Math.sin(t * 9) * 0.35);
            var l = child(f, [s * 3.7, 12.2, 5.0], -bat, 0, 0);
            pen.part(l, 'box', [0, -5.4, 0], [4.2, 12.4, 4.4], FUR); pen.part(l, 'box', [0, -8.0, 0], [4.36, 1.0, 4.56], DARK); pen.part(l, 'box', [0, -5.4, 0], [4.36, 1.0, 4.56], DARK);
            pen.part(l, 'box', [0, -11.2, 0.9], [4.6, 2.4, 6.0], LIGHT);
          });
          // the head: cheeks, muzzle, nose, eyes that blink slowly, ears that twitch
          var h = child(f, [0, 21.6, 2.6], -0.05 - lift * 0.12, look, Math.sin(t * 0.5) * 0.06);
          pen.part(h, 'box', [0, 4.6, 0.6], [14.4, 10.8, 11], FUR); pen.part(h, 'box', [0, 2.0, 1.4], [16.2, 5.2, 9], FUR);
          pen.part(h, 'box', [0, 1.7, 6.6], [6.8, 4.4, 2.6], LIGHT); pen.part(h, 'box', [0, 3.5, 8.0], [2.0, 1.2, 0.8], '#ff7a9a');
          pen.part(h, 'box', [0, 1.4, 7.96], [0.4, 2.4, 0.3], '#7a3a1a');
          for (i = -1; i <= 1; i++) pen.part(h, 'box', [i * 2.6, 9.4, 1.4], [1.1, 1.4, 9.8], DARK);
          var blink = (t + seed) % 6.3 < 0.28 ? 0.12 : ((t + seed) % 19 > 16 ? 0.3 : 1);
          [-1, 1].forEach(function (s) {
            pen.part(h, 'box', [s * 3.7, 5.6, 6.14], [3.6, 3.4, 0.3], '#7a3a1a');
            pen.part(h, 'box', [s * 3.7, 5.6, 6.3], [3.0, 2.8 * blink, 0.3], '#b8f05a', { m: 'neon' });
            pen.part(h, 'box', [s * 3.7 + look * 0.5, 5.6, 6.5], [0.9, 2.6 * blink, 0.2], '#101418');
            var tw = Math.sin(t * 0.7 + s * 2 + seed) > 0.93 ? Math.sin(t * 24) * 0.25 : 0, e = child(h, [s * 5.0, 10.0, 0.2], 0, 0, -s * 0.2 + tw);
            pen.part(e, 'box', [0, 1.6, 0], [4.6, 3.6, 2.6], FUR); pen.part(e, 'box', [0, 4.2, 0], [2.8, 2.2, 2.2], FUR); pen.part(e, 'box', [0, 2.0, 1.2], [2.6, 3.0, 0.5], '#ffb0b8');
            for (var w = 0; w < 3; w++) pen.part(h, 'box', [s * 7.6, 1.0 + w * 1.1, 6.6], [7.6, 0.18, 0.18], '#fff8ea', { rz: s * (w - 1) * 0.16 });
          });
          // the tail, over the edge
          var q = child(f, [-7.0, 1.6, 4.6], 0, 0.15, 0), sw = t * 1.1;
          for (i = 0; i < 9; i++) {
            pen.part(q, 'box', [0, 0, 2.0], [3.3 - i * 0.12, 3.3 - i * 0.12, 4.6], i % 2 ? DARK : (i > 7 ? LIGHT : FUR));
            var bend = i === 0 ? 0.35 : (i === 1 ? 0.62 : (i === 2 ? 0.55 : -0.03 + (i > 6 ? -0.35 : 0)));
            q = child(q, [0, 0, 4.0], bend, i > 1 ? Math.sin(sw - i * 0.5) * 0.17 : 0, 0);
          }
        }
      };
    });

    /* Rubber ducklings in convoy, all square, in line astern round a loop, and
       the last of them, who has a patch over one eye, a little behind. */
    function duckling(pen, f, t, k, patch, cap) {
      var Y = '#ffd626', nod = Math.sin(t * 2.2 + k) * 0.08;
      pen.part(f, 'box', [0, 1.0, 0], [3.0, 2.0, 4.0], Y); pen.part(f, 'box', [0, 1.9, -0.2], [2.4, 0.7, 3.0], '#ffe14a');
      pen.part(f, 'box', [0, 2.1, -2.2], [1.4, 0.9, 1.0], Y, { rx: 0.5 });
      [-1, 1].forEach(function (s) { pen.part(f, 'box', [s * 1.62, 1.3, -0.2], [0.36, 1.1, 2.2], '#ffc414', { rx: Math.sin(t * 3 + k) * 0.06 }); });
      var h = child(f, [0, 2.0, 1.2], nod, Math.sin(t * 0.9 + k * 2) * 0.3, 0);
      pen.part(h, 'box', [0, 1.3, 0.2], [2.2, 2.2, 2.2], '#ffdc30'); pen.part(h, 'box', [0, 1.0, 1.7], [1.5, 0.6, 1.2], '#ff8a1e');
      pen.part(h, 'box', [0.62, 1.7, 1.34], [0.44, 0.6, 0.1], '#16161e');
      if (patch) { pen.part(h, 'box', [-0.62, 1.7, 1.36], [0.9, 0.86, 0.14], '#1c1c26'); pen.part(h, 'box', [0, 2.16, 0.2], [2.28, 0.2, 2.28], '#1c1c26'); }
      else pen.part(h, 'box', [-0.62, 1.7, 1.34], [0.44, 0.6, 0.1], '#16161e');
      if (cap) { pen.part(h, 'box', [0, 2.6, 0.2], [2.7, 0.3, 2.7], cap); pen.part(h, 'box', [0, 3.0, 0.1], [1.6, 0.7, 1.6], cap); }
    }
    Rigs.register('bathtub_convoy', function (spec) {
      var c = spec.p, rx = spec.rx || 15, rz = spec.rz || 14, n = spec.n || 5, way = spec.way || 1, seed = spec.seed || 0;
      return {
        radius: rx + 20, blocks: true,
        draw: function (pen, t) {
          for (var k = 0; k < n; k++) {
            var late = k === n - 1 ? 0.18 + Math.sin(t * 0.3) * 0.08 : 0, a = way * (t * 0.16 - k * 0.34 - late) + seed;
            var p = [c[0] + Math.cos(a) * rx, c[1] - 0.35 + Math.sin(t * 1.9 + k * 1.3) * 0.18, c[2] + Math.sin(a) * rz];
            var yaw = Math.atan2(-Math.sin(a) * rx * way, Math.cos(a) * rz * way), s = k === 0 ? 1.45 : 0.95;
            duckling(pen, child(frame(p, yaw, s), [0, 0, 0], Math.sin(t * 1.9 + k) * 0.06, 0, Math.sin(t * 1.5 + k * 2) * 0.07), t, k, k === n - 1, k === 0 ? '#2f6ad8' : null);
            for (var w = 1; w < 4; w++) {
              var b = a - way * w * 0.11;
              pen.part(frame([c[0] + Math.cos(b) * rx, c[1] + 0.06, c[2] + Math.sin(b) * rz], yaw, 1), 'box', [0, 0, 0], [1.4 + w * 0.9, 0.08, 0.5], '#ffffff', { a: 0.55 - w * 0.13 });
            }
          }
        }
      };
    });

    /* Half a walnut shell, a match for a mast, a stamp for a sail -- and a very
       small captain with six legs and a glass to his eye. */
    Rigs.register('bathtub_walnut', function (spec) {
      var c = spec.p, r = spec.r || 6, seed = spec.seed || 0;
      return {
        radius: 24, blocks: true,
        draw: function (pen, t) {
          if (!pen.near) return;
          var a = t * 0.13 + seed, p = [c[0] + Math.cos(a) * r, c[1] + Math.sin(t * 1.7 + seed) * 0.16, c[2] + Math.sin(a) * r];
          var f = child(frame(p, -a, 1), [0, 0, 0], Math.sin(t * 1.7) * 0.07, 0, Math.sin(t * 1.3 + 1) * 0.09);
          pen.part(f, 'box', [0, 0.2, 0], [3.4, 1.2, 4.6], '#a8702e'); pen.part(f, 'box', [0, 0.3, 2.6], [2.2, 1.0, 1.0], '#a8702e'); pen.part(f, 'box', [0, 0.3, -2.6], [2.2, 1.0, 1.0], '#a8702e');
          pen.part(f, 'box', [0, 0.9, 0], [3.7, 0.3, 4.9], '#8a5620'); pen.part(f, 'box', [0, 0.84, 0], [2.8, 0.34, 4.0], '#c88e48');
          pen.part(f, 'box', [0, 3.6, -0.6], [0.24, 5.6, 0.24], '#f0d29a'); pen.part(f, 'box', [0, 6.5, -0.6], [0.44, 0.5, 0.44], '#e8432e');
          pen.part(f, 'box', [0.1, 4.0, -0.4], [3.2, 2.8, 0.1], '#8ad0f0', { ry: 0.3 + Math.sin(t) * 0.1 }); pen.part(f, 'box', [0.1, 4.0, -0.34], [2.4, 2.0, 0.1], '#ffffff', { ry: 0.3 + Math.sin(t) * 0.1 });
          // the captain
          var h = child(f, [0, 1.6, 1.5], 0, Math.sin(t * 0.4 + seed) * 0.8, 0), K = '#3a2430';
          pen.part(h, 'box', [0, 0.3, -0.9], [0.8, 0.7, 1.0], K); pen.part(h, 'box', [0, 0.4, 0], [0.56, 0.6, 0.6], K);
          pen.part(h, 'box', [0, 0.95, 0.4], [0.8, 0.76, 0.7], K); pen.part(h, 'box', [0.24, 1.0, 0.76], [0.16, 0.2, 0.06], '#ffffff'); pen.part(h, 'box', [-0.24, 1.0, 0.76], [0.16, 0.2, 0.06], '#ffffff');
          pen.part(h, 'box', [0, 1.42, 0.36], [1.3, 0.16, 0.9], '#1f2a5a'); pen.part(h, 'box', [0, 1.62, 0.36], [0.7, 0.34, 0.6], '#1f2a5a'); pen.part(h, 'box', [0, 1.62, 0.7], [0.3, 0.24, 0.06], '#ffd52e');
          for (var i = 0; i < 6; i++) { var s = i % 2 ? 1 : -1, z = -0.4 + Math.floor(i / 2) * 0.36; pen.part(h, 'box', [s * 0.52, 0.05, z], [0.7, 0.1, 0.1], K, { rz: -s * 0.5 }); }
          pen.part(h, 'box', [0.3, 1.0, 1.3], [0.2, 0.2, 1.1], '#eab443', { rx: -0.06, m: 'metal' });
          for (i = 0; i < 2; i++) pen.part(h, 'box', [(i ? 1 : -1) * 0.24, 1.9, 0.6], [0.06, 0.6, 0.06], K, { rz: (i ? -1 : 1) * 0.3 });
        }
      };
    });

    /* The whale's spout. */
    Rigs.register('bathtub_squirt', function (spec, ctx) {
      var last = -1;
      return {
        radius: 40,
        draw: function (pen, t) {
          var w = (t + 2) % 8.4, n = Math.floor((t + 2) / 8.4);
          if (w > 2.6) return;
          if (n !== last) { last = n; if (near(ctx, spec.p, 60)) say(ctx, 'pb_bathtub_squirt', spec.p, 0.5); }
          var k = Math.min(1, w / 0.3) * Math.min(1, (2.6 - w) / 0.4), H = 12 * k;
          pen.part(frame([spec.p[0], spec.p[1] + H / 2, spec.p[2]], 0, 1), 'box', [0, 0, 0], [1.0, H, 1.0], '#c8f4ff', { a: 0.8 });
          for (var i = 0; i < 16; i++) {
            var u = (t * 1.3 + i / 16) % 1, a = i * 2.4, d = u * 6.5;
            pen.part(frame([spec.p[0] + Math.cos(a) * d, spec.p[1] + H + Math.sin(u * Math.PI) * 3 - u * u * 9, spec.p[2] + Math.sin(a) * d], 0, 1), 'box', [0, 0, 0], [0.7, 1.1, 0.7], '#dff8ff', { a: k * (1 - u * 0.7) });
          }
        }
      };
    });

    /* The bath thermometer, a fish standing on its tail: the red goes up in it
       when the tap is running. */
    Rigs.register('bathtub_thermo', function (spec, ctx) {
      return {
        radius: 30, blocks: true,
        draw: function (pen, t) {
          if (!pen.near) return;
          var f = child(frame([spec.p[0], spec.p[1] + Math.sin(t * 1.2 + spec.p[2]) * 0.4, spec.p[2]], spec.yaw || 0, 1), [0, 0, 0], Math.sin(t * 0.9) * 0.09, 0, Math.sin(t * 1.1 + 1) * 0.11);
          var O = '#ff8a2a', L = '#ffd0a0';
          pen.part(f, 'box', [0, 2.6, 0], [5.2, 9.6, 3.0], O); pen.part(f, 'box', [0, 8.2, 0], [3.8, 2.2, 2.8], O); pen.part(f, 'box', [0, -3.4, 0], [6.2, 2.4, 1.4], O); pen.part(f, 'box', [0, -2.0, 0], [2.6, 1.6, 1.8], O);
          pen.part(f, 'box', [3.4, 3.4, 0], [1.8, 5.0, 1.0], '#e8641a'); pen.part(f, 'box', [-3.2, 2.0, 0], [1.4, 2.4, 1.0], '#e8641a');
          pen.part(f, 'box', [0, 9.6, 0.4], [1.8, 0.9, 1.6], '#e8641a');
          [-1, 1].forEach(function (s) { pen.part(f, 'box', [s * 1.96, 8.2, 0.4], [0.2, 1.0, 1.0], '#ffffff'); pen.part(f, 'box', [s * 2.08, 8.2, 0.5], [0.12, 0.6, 0.5], '#101418'); });
          pen.part(f, 'box', [0, 2.4, 1.54], [1.7, 8.2, 0.16], '#ffffff');
          var k = 0.34 + 0.52 * flow(ctx, t) + Math.sin(t * 0.7) * 0.02;
          pen.part(f, 'box', [0, -1.5 + 7.6 * k / 2, 1.66], [0.6, 7.6 * k, 0.12], '#e8242c'); pen.part(f, 'box', [0, -1.7, 1.68], [1.2, 1.2, 0.14], '#e8242c');
          for (var i = 0; i < 7; i++) pen.part(f, 'box', [0.62, -0.2 + i, 1.66], [i % 3 ? 0.34 : 0.6, 0.1, 0.1], '#2a3a4a');
        }
      };
    });

    /* Glow-fish let loose: a shoal going round and round. */
    Rigs.register('bathtub_glowfish', function (spec) {
      var n = spec.n || 6, r = spec.r || 7, cols = ['#4af0e0', '#ff7ac0', '#ffe04a', '#8aff6a'];
      return {
        radius: r + 10, blocks: true,
        draw: function (pen, t) {
          if (!pen.near) return;
          for (var i = 0; i < n; i++) {
            var a = (t * (0.35 + (i % 3) * 0.09) + i * TAU / n) * (i % 2 ? 1 : -1), rr = r * (0.7 + 0.3 * Math.sin(t * 0.5 + i));
            var p = [spec.p[0] + Math.cos(a) * rr, spec.p[1] + Math.sin(t * 0.9 + i * 1.7) * 1.2, spec.p[2] + Math.sin(a) * rr];
            var yaw = Math.atan2(-Math.sin(a), Math.cos(a)) + (i % 2 ? 0 : Math.PI), f = frame(p, yaw, 0.8), c = cols[i % 4], w = Math.sin(t * 9 + i * 2);
            pen.part(f, 'box', [0, 0, 0], [0.7, 1.4, 2.2], c, { m: 'neon' }); pen.part(child(f, [0, 0, -1.1], 0, w * 0.5, 0), 'box', [0, 0, -0.5], [0.24, 1.5, 1.0], c, { m: 'neon' });
            pen.part(f, 'box', [0, 0.9, 0], [0.2, 0.6, 1.0], c); pen.part(f, 'box', [0.37, 0.2, 0.7], [0.06, 0.34, 0.34], '#101418'); pen.part(f, 'box', [-0.37, 0.2, 0.7], [0.06, 0.34, 0.34], '#101418');
          }
        }
      };
    });

    /* The Clog, in its corner behind the bars: all the hair that ever went down
       the plughole, and two eyes in it. */
    Rigs.register('bathtub_clog', function (spec, ctx) {
      var awake = 0, told = -99, HAIR = ['#4a3426', '#5e4432', '#3a2a20', '#7a5a3e'];
      return {
        radius: 24, blocks: true,
        update: function (dt, t) {
          var who = nearest(ctx, spec.p, 13);
          awake = Rigs.approach(awake, who ? 1 : 0, 3, dt);
          if (who && awake > 0.6 && t - told > 9) { told = t; say(ctx, 'pb_bathtub_clog', spec.p, 0.7); }
        },
        draw: function (pen, t) {
          if (!pen.near) return;
          var f = frame(spec.p, 0, 1), br = Math.sin(t * 1.1) * 0.3, up = awake * 1.6;
          pen.part(f, 'box', [0, 2.2 + up * 0.4, 0], [7.0 + br, 4.4 + up, 4.2], HAIR[0]); pen.part(f, 'box', [0, 5.0 + up, -0.1], [5.0, 2.6, 3.4], HAIR[2]);
          for (var i = 0; i < 26; i++) {
            var a = hash(i * 3) * 7 - 3.5, y = 0.6 + hash(i * 5) * (5.4 + up), l = 1.8 + hash(i * 7) * 2.6;
            pen.part(f, 'box', [a, y, 1.9 + hash(i) * 0.4], [0.4, l, 0.4], HAIR[i % 4], { rx: 0.5 + Math.sin(t * 1.3 + i) * 0.2, rz: (hash(i * 9) - 0.5) * 1.6 });
          }
          var open = (t % 4.1 < 0.16 ? 0.1 : 1) * (0.35 + 0.65 * awake), who = nearest(ctx, spec.p, 30), dx = who ? clamp((who.pos[0] - spec.p[0]) * 0.05, -0.4, 0.4) : Math.sin(t * 0.7) * 0.3;
          [-1, 1].forEach(function (s) {
            pen.part(f, 'box', [s * 1.4, 4.0 + up, 2.5], [1.7, 1.7 * open, 0.4], '#f4ffb0', { m: 'neon' });
            pen.part(f, 'box', [s * 1.4 + dx, 4.0 + up, 2.74], [0.6, 1.1 * open, 0.2], '#141414');
          });
          // an arm through the bars, for whoever comes too close
          if (awake > 0.05) {
            var g = child(f, [2.6, 2.6, 2.0], 0.1, -0.35 + Math.sin(t * 2.4) * 0.3, 0);
            pen.part(g, 'box', [0, 0, 1.9 * awake], [0.9, 0.9, 4.2 * awake], HAIR[1]);
            for (i = -1; i <= 1; i++) pen.part(g, 'box', [i * 0.5, Math.sin(t * 5 + i) * 0.2, 4.4 * awake], [0.3, 0.3, 1.2], HAIR[3], { ry: i * 0.3 });
          }
        }
      };
    });

    /* A spider with a long way to go: down out of the end of the tap on a
       thread, up it again a bit at a time -- and every time the tap runs, back
       to the beginning. */
    Rigs.register('bathtub_spider', function (spec, ctx) {
      var up = 0.2, wet = 0;
      return {
        radius: 50, blocks: true,
        update: function (dt, t) {
          if (flow(ctx, t) > 0.2) { wet = 1; up = Math.max(0, up - dt * 1.6); }
          else { wet = Rigs.approach(wet, 0, 0.4, dt); if (Math.sin(t * 1.7) > -0.3) up = Math.min(1, up + dt * 0.022); }
          if (up >= 1) up = 0.02;
        },
        draw: function (pen, t) {
          var top = spec.p[1], low = spec.low || 0.4, y = low + (top - low) * up, x = spec.p[0] + Math.sin(t * 0.9) * 0.6 * (1 - up) + wet * 9, z = spec.p[2];
          if (!wet || wet < 0.3) pen.rod([spec.p[0], top, z], [x, y + 0.8, z], 0.08, '#ffffff', { a: 0.7 }, 'box');
          if (!pen.near) return;
          var f = child(frame([x, y, z], Math.sin(t * 0.5) * 0.8, 1.5), [0, 0, 0], wet * 3.0, 0, 0), K = '#3a2a4a';
          pen.part(f, 'box', [0, 0, -0.5], [1.3, 1.2, 1.4], K); pen.part(f, 'box', [0, 0.1, 0.6], [0.9, 0.8, 0.8], '#5a3f70'); pen.part(f, 'box', [0, 0.64, -0.5], [0.7, 0.1, 0.9], '#ff7ac0');
          pen.part(f, 'box', [0.22, 0.24, 1.02], [0.24, 0.3, 0.06], '#ffffff'); pen.part(f, 'box', [-0.22, 0.24, 1.02], [0.24, 0.3, 0.06], '#ffffff');
          // boots
          for (var i = 0; i < 8; i++) {
            var s = i % 2 ? 1 : -1, k = Math.floor(i / 2), a = Math.sin(t * 7 + i * 1.3) * 0.25;
            var l = child(f, [s * 0.5, 0.1, 0.5 - k * 0.42], 0, 0, s * (0.55 + a));
            pen.part(l, 'box', [s * 0.7, 0, 0], [1.4, 0.16, 0.16], K); pen.part(child(l, [s * 1.4, 0, 0], 0, 0, -s * 1.5), 'box', [s * 0.55, 0, 0], [1.2, 0.14, 0.14], K);
          }
        }
      };
    });

    // ----------------------------------------------------------------- machinery
    /* The duck's works: the flywheels going round, the rods driving them, the
       fire breathing in the firebox, the screw turning under its tail, and a puff
       out of the top of the tail for each stroke. */
    Rigs.register('bathtub_works', function (spec, ctx) {
      var chuff = -1;
      return {
        radius: 60,
        draw: function (pen, t) {
          var P = spec.p, a = t * 2.1;
          for (var i = 0; i < 6; i++) {
            var u = (t * 0.33 + i / 6) % 1, s = 2 + u * 7;
            pen.part(frame([P[0] + Math.sin(i * 2) * u * 3, P[1] + 29 + u * 17, P[2] - 45 - u * 5], 0, 1), 'sph', [0, 0, 0], [s, s * 0.85, s], '#ffffff', { a: 0.5 * (1 - u) });
          }
          var scr = child(frame([P[0], P[1] + 2, P[2] - 45.6], 0, 1), [0, 0, 0], 0, 0, a * 0.8);
          for (i = 0; i < 3; i++) pen.part(child(scr, [0, 0, 0], 0, 0, i * TAU / 3), 'box', [0, 3.0, 0], [2.6, 5.4, 0.6], BRASS, { ry: 0.5, m: 'metal' });
          pen.part(scr, 'sph', [0, 0, -0.4], [2.6, 2.6, 2.6], BRASS, { m: 'metal' });
          if (pen.away([P[0], P[1], P[2]]) > 90) return;
          var n = Math.floor(a / Math.PI);
          if (n !== chuff) { chuff = n; if (near(ctx, P, 34)) say(ctx, 'pb_bathtub_chuff', P, 0.4); }
          [-1, 1].forEach(function (s) {
            var hub = [P[0] + s * 14.2, P[1] + 6, P[2] - 13], f = child(frame(hub, 0, 1), [0, 0, 0], s * a, 0, 0);
            pen.part(f, 'torus', [0, 0, 0], [10.4, 5.0, 10.4], '#e8432e', { rz: Math.PI / 2 }); pen.part(f, 'cyl', [0, 0, 0], [2.6, 2.2, 2.6], BRASS, { rz: Math.PI / 2, m: 'metal' });
            for (var q = 0; q < 3; q++) pen.part(f, 'box', [0, 0, 0], [0.7, 9.4, 0.9], '#ffd52e', { rx: q * Math.PI / 3 });
            var pin = point(f, [-s * 1.3, 2.8, 0]), slide = P[2] - 25.4 + Math.cos(s * a) * 2.8 * s;
            pen.rod(pin, [pin[0], P[1] + 6, slide], 0.7, CHROME, { m: 'metal' }, 'box');
            pen.part(frame([pin[0], P[1] + 6, slide - 1.8], 0, 1), 'cyl', [0, 0, 0], [1.0, 4.4, 1.0], PALE, { rx: Math.PI / 2, m: 'metal' });
            pen.part(frame([pin[0], P[1] + 6, P[2] - 30.4], 0, 1), 'cyl', [0, 0, 0], [3.4, 5.0, 3.4], '#c26a34', { rx: Math.PI / 2, m: 'metal' });
          });
          var gl = 0.65 + 0.35 * Math.sin(t * 7) * Math.sin(t * 3.1);
          for (i = 0; i < 5; i++) {
            var fh = 1.0 + 0.9 * Math.abs(Math.sin(t * 6 + i * 1.7));
            pen.part(frame([P[0] - 1.3 + i * 0.65, P[1] + 1.0 + fh / 2, P[2] - 21.2], 0, 1), 'flame', [0, 0, 0], [0.9, fh, 0.6], i % 2 ? '#ffd04a' : '#ff7ac0', { m: 'neon' });
          }
          pen.part(frame([P[0], P[1] + 0.4, P[2] - 18.4], 0, 1), 'cyl', [0, 0, 0], [9, 0.05, 6], '#ffb04a', { a: 0.25 * gl, m: 'neon' });
        }
      };
    });

    /* A clockwork key, turning a click at a time. */
    Rigs.register('bathtub_key', function (spec, ctx) {
      var S = spec.s || 1, lay = spec.lie, col = spec.colour || BRASS, last = -1;
      return {
        radius: 30,
        draw: function (pen, t) {
          var n = Math.floor(t * 1.6), k = ease(clamp((t * 1.6 - n) * 2.2, 0, 1)), a = (n + k) * 0.52;
          if (n !== last) { last = n; if (near(ctx, spec.p, 26)) say(ctx, 'pb_bathtub_click', spec.p, 0.3); }
          var f = child(frame(spec.p, spec.yaw || 0, S), [0, 0, 0], 0, 0, lay ? -Math.PI / 2 : 0), g = child(f, [0, 0, 0], 0, a, 0);
          pen.part(g, 'cyl', [0, 0.7, 0], [2.4, 1.6, 2.4], col, { m: 'metal' });
          [-1, 1].forEach(function (s) {
            pen.part(g, 'torus', [s * 3.5, 4.2, 0], [7.0, 4.2, 7.0], col, { rx: Math.PI / 2, m: 'metal' });
            pen.part(g, 'box', [s * 1.0, 2.4, 0], [1.6, 3.2, 1.0], col, { rz: -s * 0.5, m: 'metal' });
          });
          pen.part(g, 'box', [0, 3.0, 0], [2.0, 4.0, 1.1], col, { m: 'metal' });
        }
      };
    });

    /* The King of the Bath blinks, and now and then takes a long look down his
       bill at somebody. */
    Rigs.register('bathtub_lids', function (spec, ctx) {
      var shut = 0;
      return {
        radius: 40,
        draw: function (pen, t) {
          var u = (t + 1.3) % 7.1, k = u < 0.32 ? Math.sin(u / 0.32 * Math.PI) : (u > 3.4 && u < 3.66 ? Math.sin((u - 3.4) / 0.26 * Math.PI) : 0);
          if ((t % 41) > 36) k = Math.max(k, 0.42);
          if (k < 0.02) return;
          [-1, 1].forEach(function (s) {
            pen.part(frame([spec.p[0] + s * 12, spec.p[1] + 4.1 - 4.1 * k, spec.p[2] + 0.36], 0, 1), 'box', [0, 0, 0], [8.0, 8.2 * k, 0.5], '#ffca14');
            pen.part(frame([spec.p[0] + s * 12, spec.p[1] + 4.1 - 8.2 * k, spec.p[2] + 0.5], 0, 1), 'box', [0, 0, 0], [8.4, 0.7, 0.6], '#d88a08');
          });
        }
      };
    });

    /* The pump on top of the shampoo, going round with a lamp in its spout. */
    Rigs.register('bathtub_beacon', function (spec) {
      return {
        radius: 130,
        draw: function (pen, t) {
          var a = t * 0.7 * (spec.way || 1), f = frame(spec.p, a, 1), c = spec.colour || '#ffffff';
          pen.part(f, 'cyl', [0, 0.6, 0], [7.4, 2.4, 7.4], '#fbfbf6'); pen.part(f, 'box', [0, 2.6, 2.6], [4.2, 2.6, 11.0], '#fbfbf6'); pen.part(f, 'box', [0, 1.4, 8.4], [3.0, 2.4, 2.2], '#fbfbf6');
          pen.part(f, 'box', [0, 2.6, 8.3], [3.0, 1.8, 0.6], '#fff6b0', { m: 'neon' }); pen.part(f, 'box', [0, 3.98, 1.0], [4.3, 0.24, 6.0], c);
          [[0, 1], [Math.PI, 0.6]].forEach(function (q) {
            var g = child(f, [0, 2.8, 0], 0.09, q[0], 0);
            for (var i = 0; i < 3; i++) pen.part(g, 'box', [0, 0, 12 + i * 21], [3.4 + i * 5.2, 2.2 + i * 2.4, 21], '#fff4b8', { a: (0.24 - i * 0.065) * q[1], m: 'neon' });
          });
          // the gel in the bottle: bubbles sauntering up through it
          for (var k = 0; k < 9; k++) {
            var u = (t * 0.06 * (1 + (k % 3) * 0.4) + k / 9) % 1, s = 0.8 + (k % 3) * 0.6;
            pen.part(frame([spec.p[0] + Math.sin(k * 2.4) * 7.4, spec.p[1] - 53 + u * 38, spec.p[2] + Math.cos(k * 1.9) * 7.0], 0, 1), 'sph', [0, 0, 0], [s, s, s], '#ffffff', { a: 0.5 });
          }
        }
      };
    });

    /* Candle flames. */
    Rigs.register('bathtub_flames', function (spec) {
      return {
        radius: 40, at: spec.p,
        draw: function (pen, t) {
          (spec.lamps || []).forEach(function (q, i) {
            var w = Math.sin(t * 6.1 + i * 2) * 0.1 + Math.sin(t * 13 + i) * 0.06, h = 4.2 + Math.sin(t * 9 + i * 3) * 0.5, f = child(frame(q, 0, 1), [0, 0, 0], w, 0, w * 0.7);
            pen.part(f, 'teardrop', [0, h * 0.5, 0], [2.4, h, 2.4], '#ffb02e', { m: 'neon' }); pen.part(f, 'teardrop', [0, h * 0.36, 0], [1.4, h * 0.6, 1.4], '#fff4b8', { m: 'neon' });
            pen.part(f, 'sph', [0, h * 0.5, 0], [8 + w * 8, 9, 8 + w * 8], '#ffd88a', { a: 0.13, m: 'neon' });
          });
        }
      };
    });

    /* The clock on the wall tells the time: yours. */
    Rigs.register('bathtub_hands', function (spec) {
      return {
        radius: 30,
        draw: function (pen, t) {
          var d = new Date(t * 1000), s = d.getSeconds() + (t % 1), m = d.getMinutes() + s / 60, h = (d.getHours() % 12) + m / 60;
          [[h / 12, 6.6, 1.5, '#2a4a6a', 0.1], [m / 60, 9.6, 1.0, '#2a4a6a', 0.3], [Math.floor(s) / 60 + ease(clamp((s % 1) * 5, 0, 1)) / 60 - 1 / 60, 10.4, 0.4, '#f0383c', 0.5]].forEach(function (q) {
            var f = child(frame(spec.p, 0, 1), [0, 0, q[4]], 0, 0, -q[0] * TAU);
            pen.part(f, 'box', [0, q[1] / 2 - 0.8, 0], [q[2], q[1], 0.16], q[3]);
          });
          pen.part(frame(spec.p, 0, 1), 'cyl', [0, 0, 0.6], [1.8, 0.3, 1.8], '#f0383c', { rx: Math.PI / 2 });
        }
      };
    });

    /* Wet glass: drops gathering and running down it. */
    Rigs.register('bathtub_runs', function (spec) {
      var w = spec.w || 60, h = spec.h || 40, n = spec.n || 14, face = spec.face || 1;
      return {
        radius: w,
        draw: function (pen, t) {
          for (var i = 0; i < n; i++) {
            var T0 = 7 + hash(i * 3) * 9, u = (t / T0 + hash(i * 7)) % 1, k = Math.floor(t / T0 + hash(i * 7)), v = u < 0.4 ? 0 : Math.pow((u - 0.4) / 0.6, 1.6);
            var x = spec.p[0] + (hash(i * 5 + k) - 0.5) * w, y = spec.p[1] + h * (0.5 - 0.4 * hash(i * 9 + k)), s = Math.min(1, u * 5) * (0.8 + hash(i) * 0.7), len = v * h * 0.6;
            pen.part(frame([x, y - len, spec.p[2] + face * 0.1], 0, 1), 'sph', [0, 0, 0], [s, s * 1.5, 0.3], '#c8eef6', { a: 0.85 });
            if (len > 0.5) pen.part(frame([x, y - len / 2, spec.p[2] + face * 0.06], 0, 1), 'box', [0, 0, 0], [s * 0.45, len, 0.1], '#a8d8e4', { a: 0.4 * (1 - u) + 0.15 });
          }
        }
      };
    });

    /* The wash, hung out along the duck's back: shirts, a sock, long johns, a
       very small flannel. */
    Rigs.register('bathtub_washing', function (spec) {
      var a = spec.p, b = spec.q, seed = spec.seed || 0, span = Math.hypot(b[0] - a[0], b[2] - a[2]), yaw = Math.atan2(b[0] - a[0], b[2] - a[2]);
      return {
        radius: span / 2 + 20,
        draw: function (pen, t) {
          if (!pen.near) return;
          var n = Math.max(3, Math.round(span / 4.2)), prev = null, sag = span * 0.07;
          for (var i = 0; i <= n; i++) {
            var u = i / n, p = [lerp(a[0], b[0], u), lerp(a[1], b[1], u) - Math.sin(u * Math.PI) * sag, lerp(a[2], b[2], u)];
            if (prev) pen.rod(prev, p, 0.1, '#f4ead0');
            prev = p;
            if (i === 0 || i === n) continue;
            var f = child(frame(p, yaw - Math.PI / 2, 1), [0, 0, 0], Math.sin(t * 2.3 + i * 1.1 + seed) * 0.22 + 0.1, 0, 0), c = TOYS[(i * 3 + seed) % 7], k = (i + seed) % 4;
            pen.part(f, 'box', [-0.7, 0.05, 0], [0.16, 0.5, 0.3], '#f0d29a'); pen.part(f, 'box', [0.7, 0.05, 0], [0.16, 0.5, 0.3], '#f0d29a');
            if (k === 0) { pen.part(f, 'box', [0, -1.5, 0], [2.2, 2.8, 0.14], c); pen.part(f, 'box', [-1.5, -0.6, 0], [1.2, 0.9, 0.14], c, { rz: 0.4 }); pen.part(f, 'box', [1.5, -0.6, 0], [1.2, 0.9, 0.14], c, { rz: -0.4 }); for (var q = 0; q < 3; q++) pen.part(f, 'box', [0, -0.7 - q * 0.9, 0.02], [2.24, 0.34, 0.14], '#fff6e2'); }
            else if (k === 1) { pen.part(f, 'box', [0, -1.1, 0], [0.9, 2.2, 0.14], c); pen.part(f, 'box', [0.4, -2.3, 0], [1.7, 0.8, 0.14], c); pen.part(f, 'box', [0, -0.2, 0.02], [0.94, 0.4, 0.14], '#fff6e2'); }
            else if (k === 2) { pen.part(f, 'box', [0, -0.7, 0], [2.0, 1.4, 0.14], '#fff6e2'); pen.part(f, 'box', [-0.55, -2.4, 0], [0.8, 2.4, 0.14], '#fff6e2'); pen.part(f, 'box', [0.55, -2.4, 0], [0.8, 2.4, 0.14], '#fff6e2'); pen.part(f, 'box', [0.3, -0.5, 0.06], [0.5, 0.5, 0.14], '#ff6f9e'); }
            else { pen.part(f, 'box', [0, -1.1, 0], [2.4, 2.1, 0.12], c); pen.part(f, 'box', [0, -1.1, 0.02], [1.7, 0.4, 0.12], '#fff6e2'); }
          }
        }
      };
    });

    /* A flag on a stick, rippling: a duck on it, or a crew's colours. */
    Rigs.register('bathtub_flag', function (spec) {
      var W = spec.w || 6, H = spec.h || 4, n = 7, seed = spec.seed || 0;
      return {
        radius: 24,
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw || 0.6, 1);
          for (var i = 0; i < n; i++) {
            var u = (i + 0.5) / n, w = Math.sin(t * 5 - u * 5 + seed) * u * 0.9;
            pen.part(f, 'box', [0.2 + u * W, -H / 2 - u * 0.3, w], [W / n + 0.06, H, 0.12], i % 2 ? spec.colour : (spec.colour2 || spec.colour), { ry: Math.cos(t * 5 - u * 5 + seed) * -0.35 });
          }
        }
      };
    });

    // ------------------------------------------------------------------- people
    /* Everybody who lives in the bath is one of the map's mannequins (static/js/
       game/mannequin.js), in Plunder Bay's hats (PBFolk).  The map gives each
       their spot and their job (``spots``: [x, y, z, yaw, job, a point to work
       at...]); what they do is here, a job to a function. */
    var person = function (pen, f, o) { var M = global.Mannequin; return M && o ? M.draw(pen, f, o) : null; };
    var dress = function (look) {
      var o = {}, F = global.PBFolk;
      for (var k in look) if (look.hasOwnProperty(k)) o[k] = look[k];
      if (typeof o.hat === 'string' && F && F.HATS[o.hat]) o.hat = F.HATS[o.hat];
      return o;
    };
    var aimAt = function (f, o, p) { var F = global.PBFolk; return F ? F.toTrunk(F.trunk(f, o), p) : [0, 0, 1]; };
    /* A shower cap, frill and all: this bay's own hat. */
    var showerCap = function (c) {
      return function (pen, f) {
        pen.part(f, 'sph', [0, -0.24, -0.04], [1.96, 1.5, 1.9], c);
        for (var k = 0; k < 9; k++) { var a = k * TAU / 9; pen.part(f, 'sph', [Math.cos(a) * 0.86, -0.5, Math.sin(a) * 0.84], [0.5, 0.36, 0.5], '#ffffff'); }
      };
    };
    var at = function (q, k) { return [q[k], q[k + 1], q[k + 2]]; };
    var JOBS = {
      // shovelling bath salts into the firebox: dig, swing, throw
      stoker: function (pen, f, t, k, q, M) {
        var u = (t * 0.55 + k * 0.37) % 1, dig = u < 0.4 ? Math.sin(u / 0.4 * Math.PI) : 0, go = u > 0.4 && u < 0.75 ? Math.sin((u - 0.4) / 0.35 * Math.PI) : 0;
        var o = M.merge(dress({ hat: 'bandana', hatColour: k % 2 ? '#f0383c' : '#2f6ad8', kit: ['neckerchief'] }),
                        { t: t, lean: 0.2 + dig * 0.35, twist: -0.5 * dig + 0.55 * go, spread: 0.14, nod: 0.2 });
        o.aimR = [-0.35, 1.0 + go * 0.8, 1.3]; o.aimL = [0.5, 0.3 - dig * 0.5 + go, 1.9];
        var fr = person(pen, f, o);
        if (!fr) return;
        var a = fr.hand.r.p, b = fr.hand.l.p, d = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], l = Math.hypot(d[0], d[1], d[2]) || 1;
        var tip = [b[0] + d[0] / l * 1.8, b[1] + d[1] / l * 1.8, b[2] + d[2] / l * 1.8];
        pen.rod(a, tip, 0.18, '#c68a48');
        pen.part(frame(tip, 0, 1), 'box', [0, -0.05, 0], [1.0, 0.24, 1.1], '#93a6b4', { m: 'metal' });
        if (u > 0.2 && u < 0.62) for (var i = 0; i < 3; i++) pen.part(frame(tip, i, 1), 'box', [(i - 1) * 0.3, 0.3, 0], [0.4, 0.4, 0.4], i % 2 ? '#ffc4e4' : '#ff9ad0');
      },
      // at the wheel between the duck's eyes
      helm: function (pen, f, t, k, q, M) {
        var hub = at(q, 5), a = Math.sin(t * 0.5) * 1.1, w = child(frame(hub, q[3], 1), [0, 0, 0], 0, 0, a);
        pen.part(w, 'torus', [0, 0, 0], [4.2, 1.6, 4.2], '#a86a32', { rx: Math.PI / 2 });
        for (var i = 0; i < 4; i++) pen.part(w, 'box', [0, 0, 0], [0.24, 5.4, 0.24], '#c68a48', { rz: i * Math.PI / 4 });
        pen.part(w, 'cyl', [0, 0, 0], [0.9, 0.5, 0.9], BRASS, { rx: Math.PI / 2, m: 'metal' });
        var o = M.merge(dress({ hat: 'tricorn', band: '#eab443', kit: [{ k: 'scarf', c: '#ffd626' }] }), M.idle(t, k), { t: t, spread: 0.1 });
        var g1 = point(w, [Math.cos(0.5) * 2.1, Math.sin(0.5) * 2.1, 0]), g2 = point(w, [-Math.cos(0.5) * 2.1, Math.sin(0.5) * 2.1, 0]);
        var la = aimAt(f, o, g1), ra = aimAt(f, o, g2);
        if (la[0] < ra[0]) { var x = la; la = ra; ra = x; }
        o.aimL = la; o.aimR = ra;
        person(pen, f, o);
      },
      // up on a lookout with a glass, sweeping the bay
      lookout: function (pen, f, t, k, q, M) {
        var g = child(f, [0, 0, 0], 0, Math.sin(t * 0.23 + k) * 1.5, 0);
        var o = M.merge(dress({ hat: k % 2 ? 'tricorn' : 'sou' }), { t: t, seed: k, aimR: [-0.12, 2.76, 1.4], aimL: [0.12, 2.74, 1.4], spread: 0.08, nod: -0.04 });
        var fr = person(pen, g, o);
        if (fr) { pen.rod(point(fr.trunk, [-0.02, 2.74, 0.78]), point(fr.trunk, [-0.1, 2.84, 2.4]), 0.26, BRASS, { m: 'metal' }); pen.rod(point(fr.trunk, [-0.02, 2.74, 0.72]), point(fr.trunk, [-0.05, 2.78, 1.3]), 0.38, '#7a4a28'); }
      },
      // fishing in the plughole, sat on the edge, a bite now and then
      fisher: function (pen, f, t, k, q, M) {
        var bite = (t + k * 5) % 13 < 1.6 ? Math.sin(((t + k * 5) % 13) / 1.6 * Math.PI) : 0, F = global.PBFolk;
        var o = M.merge(dress({ hat: k % 2 ? 'straw' : 'sou' }), { t: t, seed: k, sit: 'chair', seat: 0.0, lean: 0.08 - bite * 0.3, nod: 0.14 });
        if (F) o = M.merge(o, { lk: 0.0, rk: 0.0, ll: 0.5, rl: 0.5 });
        o.aimR = [-0.2, 1.2 + bite * 0.5, 1.4]; o.aimL = [0.25, 0.8 + bite * 0.4, 1.2];
        var fr = person(pen, f, o);
        if (!fr) return;
        var h = fr.hand.r.p, tip = point(f, [0, 5.4 + bite * 2.2, 5.6 - bite * 1.4]);
        pen.rod(h, tip, 0.12, '#c68a48');
        var fl = point(f, [0, spec0(q) + Math.sin(t * 2 + k) * 0.1 - bite * 0.3, 7.6]);
        pen.rod(tip, fl, 0.04, '#ffffff', { a: 0.8 }); pen.part(frame(fl, 0, 1), 'sph', [0, 0, 0], [0.7, 0.7, 0.7], '#f0383c');
      },
      // flat out on the flannel under a parasol
      sunbather: function (pen, f, t, k, q, M) {
        var lie = child(f, [0, 0.62, 0], -Math.PI / 2, 0, 0);
        var o = M.merge(dress({ hat: k % 2 ? 'straw' : null, kit: ['sunnies'] }), { la: -2.6, lx: 0.5, ra: 0.1, rx: 0.3, ll: 0.02, rl: k % 3 === 0 ? -0.5 : 0, rk: k % 3 === 0 ? 1.0 : 0, nod: -0.12 + Math.sin(t * 1.2 + k) * 0.03 });
        pen.part(f, 'box', [0, 0.06, -2.9], [3.0, 0.12, 6.6], TOYS[(k * 2) % 7]); pen.part(f, 'box', [0, 0.09, -2.9], [3.02, 0.1, 1.0], '#fff6e2');
        person(pen, lie, o);
        if (Math.sin(t * 0.31 + k) > 0.4) for (var i = 0; i < 2; i++) { var u = (t * 0.4 + i * 0.5) % 1; pen.part(frame(point(f, [0.6, 1.6 + u * 2.6, -4.6]), Math.sin(t + i) * 0.4, 1), 'box', [0, 0, 0], [0.5, 0.12, 0.1], '#ffffff', { a: 1 - u }); }
      },
      // round and round the copper with a paddle
      soaper: function (pen, f, t, k, q, M) {
        var pot = at(q, 5), a = t * 1.5 + k, end = [pot[0] + Math.cos(a) * 1.4, pot[1] - 0.6, pot[2] + Math.sin(a) * 1.4];
        var o = M.merge(dress({ hat: 'bonnet', hatColour: k % 2 ? '#ffb0d8' : '#b0f0d8', kit: [{ k: 'apron', c: '#fff6e2' }] }), { t: t, lean: 0.24, spread: 0.1, nod: 0.2, twist: Math.sin(a) * 0.12 });
        var grip = [f.p[0] + (end[0] - f.p[0]) * 0.42, pot[1] + 1.7, f.p[2] + (end[2] - f.p[2]) * 0.42];
        o.aimR = aimAt(f, o, grip); o.aimL = aimAt(f, o, [grip[0], grip[1] - 0.7, grip[2]]);
        person(pen, f, o);
        var d = [grip[0] - end[0], grip[1] - end[1], grip[2] - end[2]], l = Math.hypot(d[0], d[1], d[2]) || 1;
        pen.rod(end, [grip[0] + d[0] / l * 1.2, grip[1] + d[1] / l * 1.2, grip[2] + d[2] / l * 1.2], 0.2, '#c68a48');
        for (var i = 0; i < 6; i++) { var u = (t * 0.7 + i / 6) % 1, b = i * 2.4, s = 0.4 + (i % 3) * 0.3; pen.part(frame([pot[0] + Math.cos(b) * 1.7, pot[1] + u * 3.4, pot[2] + Math.sin(b) * 1.7], 0, 1), 'sph', [0, 0, 0], [s, s, s], '#ffffff', { a: 0.6 * (1 - u) }); }
      },
      // putting the last touches to Mount Soapmore
      sculptor: function (pen, f, t, k, q, M) {
        var u = (t * 1.5 + k * 0.4) % 1, up = u < 0.2 ? 0 : Math.sin((u - 0.2) / 0.8 * Math.PI);
        var o = M.merge(dress({ hat: 'flatcap', hatColour: '#5a6a8a', kit: [{ k: 'apron', c: '#c8a070' }] }), { t: t, spread: 0.1, nod: 0.05, turn: Math.sin(t * 0.3 + k) * 0.2 });
        o.aimL = [0.3, 1.9, 1.5]; o.aimR = [-0.5 - up * 0.7, 2.0 + up * 0.7, 1.5 - up * 1.1];
        var fr = person(pen, f, o);
        if (!fr) return;
        pen.part(fr.hand.l, 'box', [-0.1, 0.1, 0.5], [0.16, 0.16, 1.1], '#93a6b4', { m: 'metal' });
        pen.part(fr.hand.r, 'box', [0, 0.1, 0.5], [0.14, 0.14, 1.2], '#c68a48'); pen.part(fr.hand.r, 'box', [0, 0.1, 1.0], [0.8, 0.5, 0.5], '#93a6b4', { m: 'metal' });
        if (u < 0.3) for (var i = 0; i < 4; i++) pen.part(frame(point(f, [0.2 + (hash(i) - 0.5), 3.9 - u * 5 * (1 + hash(i * 3)), 2.0 + u * 2 * hash(i * 5)]), i, 1), 'box', [0, 0, 0], [0.26, 0.2, 0.26], q[5] || '#ffd4e8', { a: 1 - u * 3 });
      },
      // cards on an upturned bottle cap, and somebody is cheating
      cards: function (pen, f, t, k, q, M) {
        var play = (t * 0.4 + k * 0.33) % 1 < 0.14, o = M.merge(dress({ hat: ['tricorn', 'bandana', 'flatcap', 'straw'][k % 4], hatColour: ['#3a2a4a', '#f0383c', '#4a5a6a', undefined][k % 4] }), M.idle(t, k), { t: t, sit: 'ground', lean: 0.06, nod: 0.12 + Math.sin(t * 0.5 + k) * 0.1, turn: Math.sin(t * 0.37 + k * 2) * 0.45 });
        o.aimL = [0.3, 1.1, 1.3]; o.aimR = play ? [-0.2, 0.7, 1.9] : [-0.3, 1.2, 1.2];
        var fr = person(pen, f, o);
        if (fr) for (var i = 0; i < 3; i++) pen.part(fr.hand.l, 'box', [-0.2 + i * 0.16, 0.3, 0.12], [0.5, 0.74, 0.04], i % 2 ? '#ffffff' : '#ffd0d8', { rz: 0.3 - i * 0.3 });
      },
      // behind the bar, polishing the same mug
      barkeep: function (pen, f, t, k, q, M) {
        var o = M.merge(dress({ hat: 'bowler', kit: [{ k: 'apron', c: '#fff6e2' }, 'tie'] }), M.idle(t, k), { t: t, turn: Math.sin(t * 0.4 + k) * 0.5 });
        o.aimL = [0.25, 1.4, 1.2]; o.aimR = [-0.05 + Math.sin(t * 5) * 0.12, 1.45 + Math.cos(t * 5) * 0.08, 1.35];
        var fr = person(pen, f, o);
        if (fr) { pen.part(fr.hand.l, 'cyl', [-0.1, 0.24, 0.2], [0.7, 0.8, 0.7], '#ffd52e'); pen.part(fr.hand.r, 'box', [0.1, 0.2, 0.1], [0.6, 0.24, 0.5], '#ffffff'); }
      },
      // on a stool with a mug of something hot
      drinker: function (pen, f, t, k, q, M) {
        var o = M.merge(dress({ hat: ['tricorn', 'sou', 'bandana'][k % 3], hatColour: ['#4a2a2a', '#ffd52e', '#2f9cf0'][k % 3] }), M.idle(t, k), { t: t, sit: 'chair', seat: 2.4, hold: 'mug', holdColour: TOYS[k % 7] });
        o = M.merge(o, k % 2 ? M.sip(t, k, -1) : M.merge(M.sip(t, k, -1), M.talk(t, k, 1)));
        person(pen, f, o);
      },
      // two of the crew in the cocoa, up to their armpits
      cocoa: function (pen, f, t, k, q, M) {
        var o = M.merge({ hat: showerCap(k % 2 ? '#ffd52e' : '#ff8ac4') }, { t: t, la: -1.1, lx: 1.15, ra: -1.1, rx: 1.15, nod: -0.22 + Math.sin(t * 0.8 + k) * 0.05, turn: Math.sin(t * 0.3 + k * 2) * 0.5, lean: -0.1 });
        if (k % 2 && Math.sin(t * 0.5) > 0.2) o = M.merge(o, M.wave(t, -1));
        person(pen, child(f, [0, -3.2 + Math.sin(t * 1.1 + k) * 0.08, 0], 0, 0, 0), o);
      },
      // swabbing the duck
      swabber: function (pen, f, t, k, q, M) {
        var s = Math.sin(t * 2.0 + k), F = global.PBFolk, d = Math.sin(t * 0.22 + k) * 5, dir = Math.cos(t * 0.22 + k);
        var g = child(f, [d, 0, 0], 0, 0, 0), o = M.merge(dress({ hat: 'bandana', hatColour: TOYS[(k * 3 + 4) % 7] }), F ? F.walk(d, 0.2) : {}, { t: t, lean: 0.2, nod: 0.25, twist: s * 0.2 });
        var foot = point(g, [s * 1.6, 0.16, 3.1]);
        o.aimR = aimAt(g, o, [lerp(point(g, [0, 4.0, 0.7])[0], foot[0], 0.18), g.p[1] + 3.6, lerp(point(g, [0, 4.0, 0.7])[2], foot[2], 0.18)]);
        o.aimL = aimAt(g, o, [lerp(g.p[0], foot[0], 0.45), g.p[1] + 2.5, lerp(g.p[2], foot[2], 0.45)]);
        var fr = person(pen, g, o);
        if (!fr) return;
        pen.rod(point(g, [-0.3, 4.6, 0.4]), foot, 0.16, '#f0d29a');
        for (var i = 0; i < 5; i++) pen.part(frame(foot, i * 1.2, 1), 'box', [0, 0.06, 0.4], [0.24, 0.22, 1.1], '#fff6e2');
        void dir;
      },
      // blowing bubbles off a hoop, for nobody in particular
      blower: function (pen, f, t, k, q, M) {
        var u = (t + k * 2) % 5.4, puff = u < 1.6;
        var o = M.merge(dress({ hat: k % 2 ? 'boater' : 'cap', hatColour: '#2f9cf0', scale: 0.86 }), M.idle(t, k), { t: t, nod: puff ? -0.05 : 0.1 });
        o.aimR = puff ? [-0.15, 2.5, 1.7] : [-0.6, 1.2, 1.4]; o.aimL = [0.5, 0.9, 1.1];
        var fr = person(pen, f, o);
        if (!fr) return;
        pen.part(fr.hand.r, 'box', [0, 0.35, 0.1], [0.1, 0.9, 0.1], '#ff6fb0'); pen.part(fr.hand.r, 'torus', [0, 1.1, 0.1], [1.0, 0.5, 1.0], '#ff6fb0', { rx: Math.PI / 2 });
        pen.part(fr.hand.l, 'cyl', [0, 0.3, 0.1], [0.6, 0.9, 0.6], '#8aecc4');
        for (var i = 0; i < 6; i++) {
          var v = (u - i * 0.22) / 3.6;
          if (v < 0 || v > 1) continue;
          var s = 0.6 + hash(i + Math.floor((t + k * 2) / 5.4) * 7) * 1.1, p = point(f, [Math.sin(i * 2.1) * v * 3, 4.6 + v * 6, 2.0 + v * 8]);
          bubble(pen, p, s * Math.min(1, v * 6 + 0.3), t, i, v > 0.9 ? (1 - v) * 10 : 1);
        }
      }
    };
    /* how far below a fisher's seat their float lies */
    function spec0(q) { return q[5] === undefined ? -2.4 : q[5]; }
    Rigs.register('bathtub_folk', function (spec) {
      var spots = spec.spots || [];
      return {
        radius: spec.r || 200, at: spec.p,
        draw: function (pen, t) {
          var M = global.Mannequin;
          if (!M) return;
          var was = pen.near;
          for (var i = 0; i < spots.length; i++) {
            var q = spots[i], job = JOBS[q[4]], d = pen.away([q[0], q[1], q[2]]);
            if (!job || d > 230) continue;
            pen.near = d < 90;
            job(pen, frame([q[0], q[1], q[2]], q[3], 1), t, i + (spec.seed || 0), q, M);
          }
          pen.near = was;
        }
      };
    });

    /* Skiers on the Foam Alps: down a run of ``path`` points, round again. */
    Rigs.register('bathtub_skiers', function (spec) {
      var runs = spec.runs || [];
      return {
        radius: 70, at: spec.p,
        draw: function (pen, t) {
          var M = global.Mannequin;
          if (!M || !pen.near) return;
          runs.forEach(function (run, r) {
            var n = run.length - 1, T0 = n * 0.62, u = ((t + r * 3.3) % (T0 + 3)) / T0;
            if (u >= 1) return;
            var x = u * n, i = Math.min(n - 1, Math.floor(x)), v = x - i, a = run[i], b = run[i + 1], c = run[Math.min(n, i + 2)];
            var p = [lerp(a[0], b[0], v), Math.max(lerp(a[1], b[1], v), b[1] + (a[1] - b[1]) * (1 - v)) + 0.1, lerp(a[2], b[2], v)];
            var y0 = Math.atan2(b[0] - a[0], b[2] - a[2]), y1 = Math.atan2(c[0] - b[0], c[2] - b[2]), yaw = i + 1 < n ? y0 + wrapA(y1 - y0) * ease(v) : y0;
            var lean = clamp(wrapA(y1 - y0) * Math.sin(v * Math.PI) * 0.7, -0.4, 0.4), f = child(frame(p, yaw, 0.92), [0, 0, 0], 0.08, 0, -lean);
            [-0.52, 0.52].forEach(function (s) { pen.part(f, 'box', [s, 0.08, 0.2], [0.44, 0.14, 5.0], TOYS[(r * 2) % 7]); pen.part(f, 'box', [s, 0.3, 2.7], [0.44, 0.14, 0.7], TOYS[(r * 2) % 7], { rx: -0.7 }); });
            var o = M.merge({ hat: 'beanie', hatColour: TOYS[(r * 2 + 1) % 7], kit: [{ k: 'scarf', c: TOYS[(r * 3 + 2) % 7] }] }, { t: t, lean: 0.42, ll: -0.3, rl: -0.3, lk: 0.55, rk: 0.55, bob: -0.2, nod: -0.3 });
            o.aimL = [1.0, 0.9, 1.1]; o.aimR = [-1.0, 0.9, 1.1];
            var fr = person(pen, child(f, [0, 0.12, 0], 0, 0, 0), o);
            if (fr) ['l', 'r'].forEach(function (h) { pen.rod(fr.hand[h].p, point(f, [(h === 'l' ? 1 : -1) * 1.5, 0.3, -1.6]), 0.1, '#5a6a76'); });
            for (var k = 0; k < 4; k++) { var w = (t * 3 + k / 4) % 1; pen.part(frame(point(f, [(hash(k) - 0.5) * 2, 0.4 + w, -2.4 - w * 2]), 0, 1), 'sph', [0, 0, 0], [0.8 + w, 0.7, 0.8 + w], '#ffffff', { a: 0.8 * (1 - w) }); }
          });
        }
      };
    });
  }

  // =============================================================== the bubbles
  /* The twist's client half (the rules: app/game/worlds/area_rules/plunder_bay/
     bathtub.py).  Each bubble is a creature of the snapshots (code 20); who or
     what is in it comes as tw.b.  In one of them your own body floats here --
     up at RISE to the ceiling, steered by the keys at a stroll -- until you
     jump out of it, somebody bursts it, or it is worn out. */
  var EXT = global.PBTwists = global.PBTwists || { kinds: {}, register: function (kind, def) { this.kinds[kind] = def; } };
  var BR = 4.2, RISE = 7.0, CEILING = 50.0, STEER = 0.62;
  var mine = { id: 0, since: 0, until: 0, jump: false, sent: 0 };
  var LOOTS = ['', 'pouch', 'bar', 'gem', 'chest'];

  var veil = null;
  function veilNode() {
    if (veil || !global.document || !global.document.body) return veil;
    veil = global.document.createElement('div');
    veil.style.cssText = 'position:fixed;inset:-6vmax;pointer-events:none;z-index:4;opacity:0;transition:opacity 0.35s;border-radius:50%;' +
      'box-shadow:inset 0 0 9vmax 3vmax rgba(255,150,220,0.40),inset 0 0 16vmax 5vmax rgba(120,230,255,0.34),inset 0 0 26vmax 8vmax rgba(190,170,255,0.24);' +
      'background:radial-gradient(ellipse at 28% 20%,rgba(255,255,255,0.34) 0,rgba(255,255,255,0) 13%),radial-gradient(ellipse at 74% 84%,rgba(255,255,255,0.2) 0,rgba(255,255,255,0) 10%);';
    global.document.body.appendChild(veil);
    return veil;
  }
  function setVeil(on) {
    var node = on ? veilNode() : veil;
    if (node) node.style.opacity = on ? '1' : '0';
  }

  function inside(api, id) {
    var b = (((api.ax() || {}).tw) || {}).b || [];
    for (var i = 0; i < b.length; i++) if (b[i][0] === id) return b[i];
    return null;
  }
  function leave() { mine.id = 0; setVeil(false); }

  /* One great bubble: a pearly skin with bands of colour sliding round it,
     its rim, its highlights, a wobble all the time. */
  function drawBubble(api, r, x, y, z, s, t, id, ring) {
    var w1 = 1 + Math.sin(t * 2.3 + id) * 0.035, w2 = 1 - Math.sin(t * 2.3 + id) * 0.035, D = BR * 2 * s;
    api.put(r, 'sph', x, y, z, 0, 0, 0, D * w1, D * w2, D * w1, '#c8f2ff', 0.16, 3, 0);
    var bands = [['#ff9ae0', 0.0], ['#9affd8', 2.1], ['#a8b8ff', 4.2]];
    for (var i = 0; i < 3; i++) {
      var a = t * 0.5 + bands[i][1] + id;
      api.put(r, 'torus', x, y + Math.sin(a) * D * 0.12, z, 0.5 + Math.sin(a * 0.7) * 0.5, a, 0, D * 0.93, D * 0.28, D * 0.93, bands[i][0], 0.2, 2, 0.6);
    }
    api.put(r, 'sph', x, y, z, 0, 0, 0, D * 0.99 * w2, D * 0.99 * w1, D * 0.99 * w2, ring || '#fff4ff', ring ? 0.13 : 0.08, 3, 0);
    // a window's worth of light on its shoulder, a smaller one opposite
    var yaw = 0.7;
    api.put(r, 'box', x - Math.sin(yaw) * D * 0.3, y + D * 0.3, z + Math.cos(yaw) * D * 0.24, -0.6, -yaw, 0.5, D * 0.15, D * 0.2, 0.06, '#ffffff', 0.85, 2, 1);
    api.put(r, 'box', x + D * 0.27, y - D * 0.29, z + D * 0.2, 0.6, 0.8, 0.4, D * 0.08, D * 0.1, 0.06, '#ffffff', 0.5, 2, 1);
    if (ring) api.put(r, 'torus', x, y - D * 0.36, z, 0, t, 0, D * 0.7, 0.9, D * 0.7, ring, 0.6, 2, 1);
  }

  EXT.register('bubbles', {
    text: { warn: 'THE TAP IS RUNNING', warnSub: 'Somebody wants more hot. Mind the suds...',
            on: 'BUBBLES!', onSub: 'Step into one and float away with your loot -- shoot theirs down',
            off: 'The tap squeaks shut and the suds go down', colour: '#7ad8f0', chip: 'BUBBLES' },
    npcKinds: { 20: 'tub_bubble' },
    map: function () { leave(); },
    reset: function () { leave(); TUB.on = false; mine.seen = {}; },
    message: function (msg, api) {
      if (msg.k !== 'tw_bubbles') return;
      var me = api.client.myId, t = api.now(), parts = api.particles(), i;
      if (msg.s === 'on') { TUB.on = true; TUB.since = t; }
      else if (msg.s === 'off') { TUB.on = false; TUB.off = t; }
      else if (msg.s === 'in') {
        if (msg.who === me) {
          mine.id = msg.id; mine.since = t; mine.until = t + (msg.t || 15); mine.jump = true; mine.sent = 0;
          setVeil(true);
          api.client.audio.play('pb_bathtub_board', { volume: 0.8 });
          api.banner(api.carrying() ? 'FLOATING HOME!' : 'UP YOU GO!', 'Steer with the usual keys -- jump, or E, to burst it', 'good', 2200);
        } else {
          var bp = api.playerPos(msg.who);
          if (bp) api.playAt('pb_bathtub_board', bp, 0.6);
        }
      } else if (msg.s === 'pop') {
        if (msg.p) {
          api.playAt('pb_bathtub_pop', msg.p, 1);
          if (parts) {
            for (i = 0; i < 22; i++) {
              var a = i * 2.399, e = Math.acos(1 - 2 * ((i + 0.5) / 22)), d = [Math.sin(e) * Math.cos(a), Math.cos(e), Math.sin(e) * Math.sin(a)];
              parts.spawn({ p: [msg.p[0] + d[0] * 3.6, msg.p[1] + d[1] * 3.6, msg.p[2] + d[2] * 3.6], v: [d[0] * 9, d[1] * 9 + 2, d[2] * 9], life: 0.7, size: 0.55, grow: -0.3,
                gravity: -24, blend: 'normal', shape: 'spark', colors: ['#ffffff', '#a8f0ff', '#ffb0e4'] });
            }
          }
        }
        if (msg.who === me) {
          leave();
          if (msg.by && msg.by !== me) {
            api.banner('BURST!', api.esc(api.nameOf(msg.by)) + ' popped your bubble' + (msg.lost ? ' -- and there goes your ' + (msg.lost === 'gem' ? 'jewel' : msg.lost) : ''), 'bad', 2200);
            api.shake(0.5, 0.4);
          }
        } else if (msg.by === me && msg.who && api.teamOf(msg.who) !== api.myTeam()) {
          api.banner('BUBBLE BURST!', api.esc(api.nameOf(msg.who)) + (msg.lost ? ' has dropped it -- get it!' : ' comes down with a bump'), 'good', 2000);
        } else if (msg.by === me && msg.loot) {
          api.toast(msg.how === 'touch' ? 'Out of the bubble and into your arms!' : 'You shot down a bubble with treasure in it!', 'good');
        }
      } else if (msg.s === 'home') {
        if (msg.who === me) api.banner('FLOATED HOME!', 'Over everybody\'s heads and into the hold -- a feat', 'good', 2400);
        else if (api.teamOf(msg.who) === api.myTeam()) api.toast(api.esc(api.nameOf(msg.who)) + ' floated a load home!', 'good');
      }
    },
    drawNpc: function (r, n, id, time, t, api) {
      if (n.kind !== 'tub_bubble') return false;
      if (n.gone || n.state === 'gone') return true;                    // it went with a pop
      var b = inside(api, id), who = b ? b[1] : 0, loot = b ? LOOTS[b[2]] : '';
      var s = n.state === 'rise' ? ease((t - n.born) / 1.4) : 1, p = n.p, y = p[1] + BR;
      if (n.state === 'rise') y = lerp(api.waterLevel() + 0.4, y, s);
      if (who) {
        var at = who === api.client.myId ? api.myPos() : api.playerPos(who);
        if (at) { p = at; y = at[1] + 2.7; }
      }
      var team = who ? api.teamOf(who) : '';
      if (who === api.client.myId && !api.client.thirdPerson) {
        // from inside: its skin sliding past, a ring round your feet
        for (var i = 0; i < 9; i++) {
          var a = i * 0.7 + time * 0.35, e = Math.sin(time * 0.5 + i * 1.7) * 0.9;
          api.put(r, 'box', p[0] + Math.cos(a) * Math.cos(e) * 3.9, y + Math.sin(e) * 3.9, p[2] + Math.sin(a) * Math.cos(e) * 3.9, -e, -a + Math.PI / 2, 0,
                  1.7, 0.24, 0.05, ['#ffb0e4', '#a8f0ff', '#c8b8ff'][i % 3], 0.4, 2, 1);
        }
        api.put(r, 'torus', p[0], y - 3.0, p[2], 0, time, 0, 5.4, 0.5, 5.4, '#c8f4ff', 0.6, 2, 1);
        return true;
      }
      drawBubble(api, r, p[0], y, p[2], Math.max(0.06, s), time, id % 7, team ? (team === 'red' ? '#ff7a6a' : '#6ab8ff') : null);
      if (loot) {
        api.drawLoot(r, loot, p[0], y - 1.0 + Math.sin(time * 1.7 + id) * 0.4, p[2], time * 1.1, 1.35, id, time);
        api.put(r, 'cyl', p[0], y - 14, p[2], 0, 0, 0, 0.9, 20, 0.9, '#ffe08a', 0.12, 2, 1);
      }
      if (n.state === 'rise') api.put(r, 'torus', p[0], api.waterLevel() + 0.1, p[2], 0, time, 0, 4 + s * 7, 0.8, 4 + s * 7, '#ffffff', 0.8 * (1 - s * 0.5), 2, 0.6);
      return true;
    },
    draw: function (r, dt, time, api) {
      // (somebody who joins while it is running hears of it from the round's own state)
      var tw = api.twist();
      TUB.on = !!(tw && tw.on && tw.kind === 'bubbles');
      if (mine.id && (!api.inPlay() || api.now() > mine.until + 1.5)) leave();
    },
    downText: function () { return { title: 'POP!', sub: '', sound: 'pb_bathtub_pop' }; },
    gravityScale: function () { return mine.id ? 0 : 1; },
    moveScale: function (api) {
      if (mine.id) return STEER;
      return TUB.on && api.depthAt(api.myPos()) > 0.4 ? 0.88 : 1;
    },
    afterStep: function (local, result, dt, api) {
      if (!mine.id) return;
      var keys = api.client.keys || {}, t = api.now();
      // up to the ceiling and there it hangs, bobbing
      var room = CEILING - local.pos[1];
      local.vel[1] = room > 0.4 ? Math.min(RISE, 1.5 + room * 1.2, 2 + (t - mine.since) * 9) : Math.sin(t * 1.7) * 0.5;
      local.grounded = false;
      if (result) result.grounded = false;
      // a fresh press of the jump key (not the one that got you in) bursts it
      if (!keys.jump) mine.jump = false;
      else if (!mine.jump && t - mine.sent > 0.3) {
        mine.jump = true; mine.sent = t;
        api.client.net.send({ t: 'act', k: 'use' });
      }
    },
    use: function () { return !!mine.id; },
    prompt: function (api) {
      if (mine.id) return 'IN A BUBBLE -- steer it; JUMP or E bursts it (' + Math.max(0, Math.ceil(mine.until - api.now())) + 's)';
      if (!TUB.on) return '';
      var me = api.myPos(), best = 1e9, loot = false, npcs = api.npcs();
      Object.keys(npcs).forEach(function (id) {
        var n = npcs[id];
        if (n.kind !== 'tub_bubble' || n.gone || n.state !== 'float') return;
        var d = Math.hypot(n.p[0] - me[0], n.p[1] + BR - me[1] - 2.7, n.p[2] - me[2]);
        if (d < best) { best = d; var b = inside(api, parseInt(id, 10)); loot = !!(b && b[2]); }
      });
      if (best < 16) return loot ? 'TREASURE IN A BUBBLE -- jump into it' : 'STEP INTO THE BUBBLE to float away' + (api.carrying() ? ' with your load' : '');
      return '';
    }
  });

  // ================================================================== sounds
  var GA = global.GameAudio;
  if (GA && GA.register) {
    GA.register('pb_twist_bubbles', function (vol) {
      // a tap squeaking open, the pipes knocking, the water arriving
      [0, 170, 330].forEach(function (ms, i) { this.later(ms, function () { this.tone({ type: 'sawtooth', freq: 900 + i * 260, freqEnd: 1500 + i * 220, dur: 0.14, gain: 0.03 * vol }); }); }, this);
      [420, 540].forEach(function (ms) { this.later(ms, function () { this.tone({ type: 'square', freq: 130, freqEnd: 90, dur: 0.09, gain: 0.09 * vol }); }); }, this);
      this.later(640, function () { this.noise({ filter: 'bandpass', freq: 500, freqEnd: 1500, dur: 2.2, gain: 0.35 * vol }); });
      [900, 1050, 1180, 1330, 1450].forEach(function (ms, i) { this.later(ms, function () { this.tone({ type: 'sine', freq: 420 + i * 110, freqEnd: 760 + i * 150, dur: 0.12, gain: 0.07 * vol }); }); }, this);
    });
    GA.register('pb_bathtub_run', function (vol) { this.noise({ filter: 'lowpass', freq: 1500, freqEnd: 1100, dur: 2.1, gain: 0.3 * vol }); this.noise({ filter: 'bandpass', freq: 420, freqEnd: 360, dur: 2.0, gain: 0.2 * vol }); });
    GA.register('pb_bathtub_falls', function (vol) { this.noise({ filter: 'lowpass', freq: 900, freqEnd: 700, dur: 2.6, gain: 0.2 * vol }); });
    GA.register('pb_bathtub_drip', function (vol) { this.tone({ type: 'sine', freq: 900, freqEnd: 1900, dur: 0.07, gain: 0.16 * vol }); this.later(70, function () { this.tone({ type: 'sine', freq: 620, freqEnd: 1100, dur: 0.12, gain: 0.09 * vol }); }); });
    GA.register('pb_bathtub_board', function (vol) { this.tone({ type: 'sine', freq: 240, freqEnd: 760, dur: 0.4, gain: 0.16 * vol }); this.later(120, function () { this.tone({ type: 'sine', freq: 480, freqEnd: 1180, dur: 0.36, gain: 0.08 * vol }); }); });
    GA.register('pb_bathtub_pop', function (vol) { this.tone({ type: 'sine', freq: 1300, freqEnd: 240, dur: 0.07, gain: 0.3 * vol }); this.noise({ filter: 'highpass', freq: 2600, dur: 0.06, gain: 0.2 * vol }); this.later(60, function () { this.noise({ filter: 'bandpass', freq: 3600, freqEnd: 2200, dur: 0.2, gain: 0.07 * vol }); }); });
    GA.register('pb_bathtub_hum', function (vol) {
      // somebody humming with their head under water, no tune anybody knows
      [[262, 0.42], [330, 0.4], [294, 0.4], [392, 0.7], [349, 0.36], [294, 0.36], [330, 0.8]].reduce(function (at, n) {
        this.later(at * 1000, function () { this.tone({ type: 'sine', freq: n[0] * 0.5, freqEnd: n[0] * 0.5 * 1.01, dur: n[1], gain: 0.13 * vol }); this.tone({ type: 'triangle', freq: n[0], freqEnd: n[0], dur: n[1] * 0.9, gain: 0.03 * vol }); });
        return at + n[1] + 0.05;
      }.bind(this), 0);
    });
    GA.register('pb_bathtub_puff', function (vol) { this.noise({ filter: 'bandpass', freq: 700, freqEnd: 300, dur: 0.7, gain: 0.2 * vol }); });
    GA.register('pb_bathtub_wiggle', function (vol) { [0, 130, 260, 390].forEach(function (ms, i) { this.later(ms, function () { this.tone({ type: 'sine', freq: 180 + i * 30, freqEnd: 330 + i * 30, dur: 0.12, gain: 0.08 * vol }); }); }, this); });
    GA.register('pb_bathtub_plane', function (vol) { this.tone({ type: 'sawtooth', freq: 96, freqEnd: 128, dur: 0.8, gain: 0.06 * vol }); this.tone({ type: 'square', freq: 48, freqEnd: 64, dur: 0.8, gain: 0.04 * vol }); this.later(780, function () { this.tone({ type: 'sawtooth', freq: 128, freqEnd: 98, dur: 0.8, gain: 0.06 * vol }); }); });
    GA.register('pb_bathtub_purr', function (vol) { for (var i = 0; i < 26; i++) { (function (k) { this.later(k * 46, function () { this.tone({ type: 'triangle', freq: k < 13 ? 58 : 50, dur: 0.035, gain: 0.12 * vol }); }); }).call(this, i); } });
    GA.register('pb_bathtub_squirt', function (vol) { this.noise({ filter: 'highpass', freq: 1200, freqEnd: 2600, dur: 1.6, gain: 0.12 * vol }); this.tone({ type: 'sine', freq: 300, freqEnd: 900, dur: 0.2, gain: 0.06 * vol }); });
    GA.register('pb_bathtub_chuff', function (vol) { this.noise({ filter: 'lowpass', freq: 700, freqEnd: 180, dur: 0.22, gain: 0.22 * vol }); this.tone({ type: 'sine', freq: 80, freqEnd: 50, dur: 0.14, gain: 0.12 * vol }); });
    GA.register('pb_bathtub_click', function (vol) { this.noise({ filter: 'bandpass', freq: 2400, dur: 0.03, gain: 0.2 * vol }); this.tone({ type: 'square', freq: 320, freqEnd: 240, dur: 0.03, gain: 0.05 * vol }); });
    GA.register('pb_bathtub_clog', function (vol) { this.tone({ type: 'sawtooth', freq: 90, freqEnd: 46, dur: 0.9, gain: 0.1 * vol }); this.noise({ filter: 'lowpass', freq: 400, freqEnd: 120, dur: 1.1, gain: 0.25 * vol }); [300, 480, 700].forEach(function (ms) { this.later(ms, function () { this.tone({ type: 'sine', freq: 160, freqEnd: 420, dur: 0.1, gain: 0.08 * vol }); }); }, this); });
  }

  // ==== arrival and picture ====
  var Intro = global.AreaIntro;
  if (Intro) {
    var K = Intro.kit, VW = K.VW, VH = K.VH;
    Intro.register('pb_bathtub', {
      name: 'Rub-a-Dub Bay',
      tagline: 'The seven seas in somebody\'s bathtub. Step into a bubble and float your treasure home.',
      accent: '#7ad8f0',
      cues: [[0.3, 'pb_bathtub_drip', 0.6], [1.2, 'pb_twist_bubbles', 0.7], [3.0, 'pb_bathtub_pop', 0.6]],
      tagY: 650, tagAt: 3.2,
      setup: function () { return {}; },
      draw: function (ctx, t) {
        var g = ctx.createLinearGradient(0, 0, 0, VH);
        g.addColorStop(0, '#8fdcc6'); g.addColorStop(0.55, '#f7fbfc'); g.addColorStop(0.56, '#1fa8d4'); g.addColorStop(1, '#0a74a8');
        ctx.fillStyle = g; ctx.fillRect(0, 0, VW, VH);
        for (var i = 0; i < 40; i++) {
          var u = (t * 0.2 + hash(i)) % 1, r = 12 + hash(i * 3) * 40;
          ctx.strokeStyle = 'rgba(255,255,255,0.8)'; ctx.lineWidth = 3; ctx.beginPath(); ctx.arc(hash(i * 7) * VW, VH * 0.95 - u * VH * 0.9, r, 0, TAU); ctx.stroke();
        }
      },
      title: function (ctx, t, d, run) {
        if (t < 1.6) return;
        ctx.save(); ctx.globalAlpha = run.alpha; ctx.textAlign = 'center'; ctx.fillStyle = '#ffd52e'; ctx.font = 'bold 92px ' + K.HEAVY;
        ctx.fillText(run.info.name || 'Rub-a-Dub Bay', VW / 2, 250); ctx.restore();
      }
    });
  }
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    Thumbs.registerWorld('pb_bathtub', {
      sky: { top: '#fff1e0', horizon: '#f8dcc2', sun: [0.3, 0.66, 0.69], clouds: 0.6, tint: '#fff6e6' },
      camera: [[0, 12, 40], [0, 9, 0], 48],
      build: function (parts, k) {
        k.box([0, -1, 0], [300, 1, 300], '#1fa8d4');
        k.box([0, 6, 0], [16, 9, 22], '#ffca14'); k.box([0, 16, 4], [12, 12, 12], '#ffd626'); k.box([0, 14, 12], [6, 2, 6], '#ff7a14');
        [-1, 1].forEach(function (s) { k.box([s * 3, 18, 10.2], [2.4, 2.4, 0.4], '#1a1a24'); });
        k.box([0, 40, -60], [300, 100, 2], '#8fdcc6');
      }
    });
  }
})(window);
