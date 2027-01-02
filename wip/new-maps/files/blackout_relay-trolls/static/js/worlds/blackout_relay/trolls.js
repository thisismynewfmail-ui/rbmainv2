/* The Trolls' Quarrel -- the decals, sounds and moving scenery of the
   Blackout Relay's fjord with two stone trolls in it
   (app/game/maps/relay/trolls.py). */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2;
  var CREAM = '#efe6d0', GOLD = '#f2c23a', TAR = '#3e2c22';
  var TEAM = { red: '#c4281c', blue: '#0d69ac' };
  var TEAM_NEON = { red: '#ff6a54', blue: '#63c0ff' };
  var WOOL = { red: ['#b8332c', '#b02d28', '#c03c32'], blue: ['#2c62ac', '#285aa2', '#346cb6'] };
  var STONE = ['#a4aab4', '#9ca2ae', '#adb2bb', '#a0a7b3'];

  // ================================================================ decals
  /* Most of these are laid over a part's own colour, so they are drawn in
     see-through light and dark; the pictures (a tapestry, an altarpiece)
     bring their own colours. */
  var T = global.Textures;
  if (T && T.registerPainter) {
    var P = function (name, fn) {
      T.registerPainter('trolls_' + name, function (c) { c.clearRect(0, 0, 128, 128); fn(c); });
    };
    var dark = function (a) { return 'rgba(20,12,6,' + a + ')'; };
    var light = function (a) { return 'rgba(255,250,236,' + a + ')'; };
    var rnd = function (seed) {
      var s = (Math.abs(seed * 9301) % 2147483646) + 1;
      return function () { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; };
    };
    var line = function (c, pts, w, col) {
      c.strokeStyle = col; c.lineWidth = w; c.lineCap = 'round'; c.lineJoin = 'round';
      c.beginPath();
      pts.forEach(function (p, i) { c[i ? 'lineTo' : 'moveTo'](p[0], p[1]); });
      c.stroke();
    };
    var disc = function (c, x, y, r, col) { c.fillStyle = col; c.beginPath(); c.arc(x, y, r, 0, TAU); c.fill(); };
    var poly = function (c, pts, col) {
      c.fillStyle = col; c.beginPath();
      pts.forEach(function (p, i) { c[i ? 'lineTo' : 'moveTo'](p[0], p[1]); });
      c.closePath(); c.fill();
    };

    // ------------------------------------------------- rope, wool and hair
    P('rope', function (c) {
      for (var i = -4; i < 9; i++) {
        var x = i * 32;
        line(c, [[x, 132], [x + 66, -4]], 7, 'rgba(80,50,16,0.55)');
        line(c, [[x + 14, 132], [x + 80, -4]], 5, 'rgba(255,240,200,0.42)');
        line(c, [[x + 22, 132], [x + 88, -4]], 2, 'rgba(110,72,28,0.25)');
      }
    });
    // knitting: a grid of stitches; '#' is a cream one
    var knit = function (rows) {
      return function (c) {
        var n = rows.length, m = rows[0].length, w = 128 / m, h = 128 / n;
        c.fillStyle = CREAM;
        for (var y = 0; y < n; y++) for (var x = 0; x < m; x++) if (rows[y].charAt(x) === '#') c.fillRect(x * w, y * h, w + 0.5, h + 0.5);
        c.fillStyle = 'rgba(0,0,0,0.12)';
        for (x = 0; x < m; x++) c.fillRect(x * w, 0, 1, 128);
        c.fillStyle = 'rgba(255,255,255,0.05)';
        for (y = 0; y < n; y += 2) c.fillRect(0, y * h, 128, h);
      };
    };
    P('rose', knit(['.................', '....##.....##....', '...####...####...', '..#####...#####..', '.######...######.',
      '.#######.#######.', '..######.######..', '....####.####....', '.......#.#.......', '....####.####....', '..######.######..',
      '.#######.#######.', '.######...######.', '..#####...#####..', '...####...####...', '....##.....##....', '.................']));
    P('star', knit(['#...............#', '.#.....###.....#.', '..#...#####...#..', '...#.#######.#...', '....#.#####.#....',
      '...#...###...#...', '..##....#....##..', '.####.......####.', '.######.#.######.', '.####.......####.', '..##....#....##..',
      '...#...###...#...', '....#.#####.#....', '...#.#######.#...', '..#...#####...#..', '.#.....###.....#.', '#...............#']));
    P('zigzag', knit(['................', '#.......#.......', '##.....###.....#', '.##...##.##...##', '..##.##...##.##.',
      '...###.....###..', '#...#...#...#...', '##.....###.....#', '.##...##.##...##', '..##.##...##.##.', '...###.....###..', '....#.......#...', '................']));
    P('heart', knit(['................', '..##..##........', '.########...#...', '.########..###..', '.########.#####.', '..######...###..',
      '...####.....#...', '....##..........', '................']));
    // the wool from close to: ribs of little v-shaped stitches
    P('ribs', function (c) {
      for (var x = 0; x < 8; x++) {
        c.fillStyle = x % 2 ? dark(0.16) : light(0.05); c.fillRect(x * 16, 0, 16, 128);
        for (var y = -1; y < 13; y++) {
          line(c, [[x * 16 + 2, y * 10], [x * 16 + 8, y * 10 + 8], [x * 16 + 14, y * 10]], 2.2, dark(0.2));
        }
      }
    });
    P('knit', function (c) {
      for (var y = -1; y < 13; y++) for (var x = 0; x < 10; x++) {
        line(c, [[x * 12.8 + 1.5, y * 10], [x * 12.8 + 6.4, y * 10 + 8], [x * 12.8 + 11.3, y * 10]], 2.6, (x + y) % 2 ? dark(0.17) : dark(0.24));
        line(c, [[x * 12.8 + 2, y * 10 + 3], [x * 12.8 + 6.4, y * 10 + 10]], 1.4, light(0.12));
      }
    });
    P('hair', function (c) {
      var r = rnd(17);
      for (var i = 0; i < 34; i++) {
        var x = r() * 128, w = 2 + r() * 5, b = (r() - 0.5) * 14;
        c.strokeStyle = r() > 0.45 ? dark(0.1 + r() * 0.2) : light(0.1 + r() * 0.16);
        c.lineWidth = w; c.beginPath(); c.moveTo(x, -4);
        c.bezierCurveTo(x + b, 40, x - b, 84, x + b * 0.5, 132); c.stroke();
      }
    });
    P('plait', function (c) {
      for (var y = -1; y < 5; y++) for (var s = 0; s < 2; s++) {
        var y0 = y * 32 + s * 16;
        c.save(); c.translate(s ? 88 : 40, y0 + 16); c.rotate(s ? -0.62 : 0.62);
        c.fillStyle = s ? light(0.16) : dark(0.14);
        c.beginPath(); c.ellipse(0, 0, 46, 13, 0, 0, TAU); c.fill();
        c.strokeStyle = dark(0.42); c.lineWidth = 3; c.stroke();
        for (var k = -2; k <= 2; k++) line(c, [[-36, k * 3.6], [36, k * 3.6]], 1, dark(0.18));
        c.restore();
      }
    });
    P('sole', function (c) {
      c.fillStyle = 'rgba(0,0,0,0.35)';
      for (var y = 0; y < 8; y++) poly(c, [[6, y * 16 + 14], [64, y * 16 + 4], [122, y * 16 + 14], [122, y * 16 + 19], [64, y * 16 + 9], [6, y * 16 + 19]], 'rgba(0,0,0,0.35)');
      for (var j = 0; j < 5; j++) for (var i = 0; i < 5; i++) {
        disc(c, 16 + i * 24, 18 + j * 23, 4.6, '#b8b2a4'); disc(c, 14.6 + i * 24, 16.6 + j * 23, 1.6, 'rgba(255,255,255,0.6)');
      }
    });
    P('sock', function (c) {
      ['#d8402e', '#f2ead8', '#2f8f5a', '#f2ead8', '#e8a82e', '#f2ead8', '#2c62ac', '#f2ead8'].forEach(function (col, i) {
        c.fillStyle = col; c.fillRect(0, i * 16, 128, 16);
      });
      for (var y = -1; y < 13; y++) for (var x = 0; x < 10; x++) line(c, [[x * 12.8 + 1.5, y * 10], [x * 12.8 + 6.4, y * 10 + 8], [x * 12.8 + 11.3, y * 10]], 2, dark(0.14));
    });

    // ----------------------------------------------------- earth and stone
    // a bank of earth: roots and pebbles, the grass hanging over its edge
    P('bank', function (c) {
      var r = rnd(5);
      for (var i = 0; i < 26; i++) {
        var x = r() * 128, y = 40 + r() * 84, w = 5 + r() * 12;
        c.fillStyle = r() > 0.5 ? dark(0.16) : light(0.12);
        c.beginPath(); c.ellipse(x, y, w, w * 0.55, 0, 0, TAU); c.fill();
      }
      for (i = 0; i < 4; i++) { x = 14 + i * 32 + r() * 12; line(c, [[x, 20], [x + 5, 48], [x - 3, 70], [x + 4, 92]], 2.4, dark(0.24)); }
      for (i = 0; i < 16; i++) {
        var h = 16 + r() * 26;
        poly(c, [[i * 8 - 1, 0], [i * 8 + 9, 0], [i * 8 + 5, h]], i % 2 ? 'rgba(40,120,44,0.95)' : 'rgba(62,156,60,0.95)');
      }
    });
    // rock in beds, a crack or two across them, lichen
    P('rock', function (c) {
      var r = rnd(9), y = 0;
      while (y < 128) {
        var h = 7 + r() * 15;
        c.fillStyle = r() > 0.5 ? dark(0.05 + r() * 0.13) : light(0.04 + r() * 0.1);
        c.beginPath(); c.moveTo(0, y); c.lineTo(42, y + 3 - r() * 6); c.lineTo(86, y + 3 - r() * 6); c.lineTo(128, y);
        c.lineTo(128, y + h); c.lineTo(0, y + h); c.fill();
        line(c, [[0, y], [42, y + 3 - r() * 6], [86, y + 3 - r() * 6], [128, y]], 1.6, dark(0.26));
        y += h;
      }
      for (var i = 0; i < 5; i++) {
        var x = r() * 128; y = r() * 100;
        line(c, [[x, y], [x + 6 - r() * 12, y + 12], [x + 4 - r() * 12, y + 26]], 2, dark(0.3));
      }
      for (i = 0; i < 8; i++) disc(c, r() * 128, r() * 128, 2 + r() * 4, r() > 0.5 ? 'rgba(214,190,92,0.35)' : 'rgba(150,176,120,0.4)');
    });
    P('drystone', function (c) {
      var r = rnd(21);
      c.fillStyle = dark(0.42); c.fillRect(0, 0, 128, 128);
      for (var y = 0; y < 8; y++) {
        var x = -r() * 20;
        while (x < 128) {
          var w = 14 + r() * 20, g = 150 + r() * 60;
          c.fillStyle = 'rgb(' + (g | 0) + ',' + ((g * 0.98) | 0) + ',' + ((g * 0.93) | 0) + ')';
          c.beginPath(); c.moveTo(x + 2, y * 16 + 3); c.lineTo(x + w - 3, y * 16 + 1.5); c.lineTo(x + w - 1.5, y * 16 + 13.5);
          c.lineTo(x + 1, y * 16 + 14.5); c.fill();
          c.fillStyle = light(0.25); c.fillRect(x + 3, y * 16 + 3, w - 7, 2.4);
          x += w;
        }
      }
      for (var i = 0; i < 7; i++) disc(c, r() * 128, r() * 128, 3 + r() * 4, 'rgba(92,150,70,0.75)');
    });
    P('piles', function (c) {
      for (var i = 0; i < 6; i++) {
        var g = c.createLinearGradient(i * 21.4, 0, i * 21.4 + 21, 0);
        g.addColorStop(0, dark(0.5)); g.addColorStop(0.35, light(0.18)); g.addColorStop(1, dark(0.4));
        c.fillStyle = g; c.fillRect(i * 21.4, 0, 20, 128);
        c.fillStyle = dark(0.75); c.fillRect(i * 21.4 + 20, 0, 1.6, 128);
      }
      c.fillStyle = 'rgba(40,110,70,0.5)'; c.fillRect(0, 84, 128, 44);
      c.fillStyle = 'rgba(230,236,226,0.7)'; c.fillRect(0, 80, 128, 4);
    });
    P('cave', function (c) {
      var r = rnd(33);
      for (var i = 0; i < 22; i++) {
        var x = r() * 128, y = r() * 128, s = 10 + r() * 24;
        poly(c, [[x, y - s * 0.5], [x + s * 0.6, y - s * 0.1], [x + s * 0.3, y + s * 0.5], [x - s * 0.5, y + s * 0.3]],
          r() > 0.5 ? dark(0.16) : 'rgba(190,180,240,0.13)');
      }
      for (i = 0; i < 9; i++) { x = r() * 128; y = r() * 128; poly(c, [[x, y - 7], [x + 3, y], [x, y + 7], [x - 3, y]], i % 2 ? 'rgba(90,240,220,0.75)' : 'rgba(255,150,230,0.65)'); }
      for (i = 0; i < 5; i++) disc(c, r() * 128, 112 + r() * 14, 9 + r() * 8, 'rgba(70,170,120,0.4)');
    });

    // -------------------------------------------------------------- timber
    P('staves', function (c) {
      var r = rnd(3);
      for (var i = 0; i < 8; i++) {
        c.fillStyle = r() > 0.5 ? dark(0.04 + r() * 0.09) : light(0.03 + r() * 0.07); c.fillRect(i * 16, 0, 16, 128);
        c.fillStyle = dark(0.42); c.fillRect(i * 16 + 14, 0, 2, 128);
        c.fillStyle = light(0.16); c.fillRect(i * 16, 0, 1.6, 128);
        for (var k = 0; k < 3; k++) { var x = i * 16 + 3 + r() * 9, y = r() * 128; line(c, [[x, y], [x + 1, y + 16 + r() * 24]], 1, dark(0.16)); }
        disc(c, i * 16 + 7, 5, 1.4, dark(0.5)); disc(c, i * 16 + 7, 123, 1.4, dark(0.5));
      }
    });
    P('plank', function (c) {
      var r = rnd(7);
      for (var i = 0; i < 6; i++) {
        var y = i * 21.34, x = r() * 90 + 20;
        c.fillStyle = r() > 0.5 ? dark(0.05 + r() * 0.1) : light(0.04 + r() * 0.09); c.fillRect(0, y, 128, 21.4);
        c.fillStyle = dark(0.4); c.fillRect(0, y + 19.6, 128, 1.8); c.fillRect(x, y, 1.8, 20);
        disc(c, x - 4, y + 5, 1.3, dark(0.5)); disc(c, x + 6, y + 5, 1.3, dark(0.5));
        for (var k = 0; k < 4; k++) { var a = r() * 100; line(c, [[a, y + 4 + r() * 12], [a + 20 + r() * 20, y + 4 + r() * 12]], 1, dark(0.14)); }
      }
    });
    P('shingle', function (c) {
      for (var y = 0; y < 5; y++) for (var x = -1; x < 6; x++) {
        var px = x * 25.6 + (y % 2) * 12.8, py = y * 25.6;
        c.fillStyle = (x * 3 + y * 5) % 4 ? light(0.05 + ((x + y * 2) % 3) * 0.04) : dark(0.16);
        c.beginPath(); c.moveTo(px, py); c.lineTo(px + 25.6, py); c.lineTo(px + 25.6, py + 15); c.lineTo(px + 12.8, py + 27); c.lineTo(px, py + 15); c.fill();
        line(c, [[px, py + 15], [px + 12.8, py + 27], [px + 25.6, py + 15]], 2.4, dark(0.55));
      }
    });
    // one course of split shakes, for a long low step of a roof
    P('shakes', function (c) {
      var r = rnd(29);
      for (var i = 0; i < 14; i++) {
        var x = i * 9.143, h = 96 + r() * 26;
        c.fillStyle = r() > 0.5 ? light(0.05 + r() * 0.1) : dark(0.06 + r() * 0.16); c.fillRect(x, 0, 9.143, h);
        c.fillStyle = dark(0.6); c.fillRect(x, h, 9.143, 128 - h); c.fillRect(x + 8.1, 0, 1.4, 128);
      }
      c.fillStyle = dark(0.35); c.fillRect(0, 0, 128, 10);
    });
    var RUNES = [[[0, 0, 0, 1], [0, 0.1, 0.5, 0.35], [0, 0.4, 0.5, 0.65]], [[0, 0, 0, 1], [0, 0, 0.5, 0.4], [0.5, 0.4, 0.5, 1]],
      [[0, 0, 0, 1], [0, 0.25, 0.5, 0.5], [0.5, 0.5, 0, 0.75]], [[0.25, 0, 0.25, 1], [0, 0.35, 0.5, 0.65]],
      [[0, 0, 0, 1], [0, 0, 0.5, 0.25], [0.5, 0.25, 0, 0.5], [0, 0.5, 0.5, 1]], [[0.25, 0, 0.25, 1], [0.25, 0, 0, 0.3], [0.25, 0, 0.5, 0.3]],
      [[0, 0, 0.5, 1], [0.5, 0, 0, 1]], [[0, 0, 0, 1], [0.5, 0, 0.5, 1], [0, 0.3, 0.5, 0.7]], [[0.25, 0, 0.25, 1], [0.25, 0.5, 0, 0.2], [0.25, 0.5, 0.5, 0.2]]];
    var runes = function (c, x, y, n, w, h, lw, col, seed) {
      for (var i = 0; i < n; i++) RUNES[(i * 5 + (seed || 0)) % RUNES.length].forEach(function (s) {
        line(c, [[x + i * w + s[0] * w * 0.9, y + s[1] * h], [x + i * w + s[2] * w * 0.9, y + s[3] * h]], lw, col);
      });
    };
    // a carved band: two snakes plaited together, their eyes at the ends
    P('frieze', function (c) {
      c.fillStyle = dark(0.22); c.fillRect(0, 0, 128, 128);
      for (var s = 0; s < 2; s++) {
        var pts = [];
        for (var x = -4; x <= 132; x += 4) pts.push([x, 64 + Math.sin(x / 128 * TAU * 3 + s * Math.PI) * 34]);
        line(c, pts, 19, dark(0.5)); line(c, pts, 13, s ? '#f4ead0' : '#c8402c'); line(c, pts, 3, s ? '#c8402c' : '#f4ead0');
      }
      c.fillStyle = '#f4ead0'; c.fillRect(0, 4, 128, 7); c.fillRect(0, 117, 128, 7);
    });
    // the carving round an old church door: beasts biting their own tails
    P('portal', function (c) {
      c.fillStyle = dark(0.28); c.fillRect(0, 0, 128, 128);
      for (var s = 0; s < 3; s++) {
        var pts = [];
        for (var y = -4; y <= 132; y += 3) pts.push([64 + Math.sin(y / 128 * TAU * 2 + s * TAU / 3) * 44, y]);
        line(c, pts, 16, dark(0.55)); line(c, pts, 10, ['#e0a848', '#c88a34', '#f0c868'][s]); line(c, pts, 2, dark(0.35));
      }
      [[30, 30], [98, 62], [34, 98]].forEach(function (p) { disc(c, p[0], p[1], 6, '#f0c868'); disc(c, p[0], p[1], 2.4, dark(0.9)); });
    });
    // rose painting: scrolls and flowers, the way chests and ceilings had it
    P('rosemal', function (c) {
      var scroll = function (x, y, r, a, d, col) {
        c.strokeStyle = col; c.lineCap = 'round';
        for (var i = 0; i < 16; i++) { c.lineWidth = 8 - i * 0.42; var t0 = a + d * i * 0.32, t1 = t0 + d * 0.36, k0 = r * (1 - i * 0.055), k1 = r * (1 - (i + 1) * 0.055);
          c.beginPath(); c.moveTo(x + Math.cos(t0) * k0, y + Math.sin(t0) * k0); c.lineTo(x + Math.cos(t1) * k1, y + Math.sin(t1) * k1); c.stroke(); }
      };
      scroll(34, 64, 27, 0.4, 1, '#2f6f8f'); scroll(94, 64, 27, Math.PI - 0.4, -1, '#2f6f8f');
      scroll(34, 64, 18, 3.6, 1, '#c8402c'); scroll(94, 64, 18, Math.PI - 3.6, -1, '#c8402c');
      for (var k = 0; k < 6; k++) disc(c, 64 + Math.cos(k * TAU / 6) * 11, 64 + Math.sin(k * TAU / 6) * 11, 7.5, k % 2 ? '#f4ead0' : '#e8604a');
      disc(c, 64, 64, 6, GOLD);
      [[14, 20], [114, 20], [14, 108], [114, 108]].forEach(function (p) { disc(c, p[0], p[1], 5, '#f4ead0'); disc(c, p[0], p[1], 2, '#c8402c'); });
    });
    // a window with somebody home: small panes, warm light, a cat on the sill
    P('window', function (c) {
      var g = c.createLinearGradient(0, 0, 0, 128);
      g.addColorStop(0, '#ffcf72'); g.addColorStop(1, '#ffeab4');
      c.fillStyle = g; c.fillRect(0, 0, 128, 128);
      c.fillStyle = 'rgba(196,92,48,0.55)'; poly(c, [[0, 0], [38, 0], [16, 70], [0, 128]], 'rgba(200,80,60,0.75)'); poly(c, [[128, 0], [90, 0], [112, 70], [128, 128]], 'rgba(200,80,60,0.75)');
      disc(c, 76, 98, 11, '#6a4a34'); disc(c, 76, 82, 7, '#6a4a34'); poly(c, [[70, 80], [70, 70], [76, 76]], '#6a4a34'); poly(c, [[82, 80], [82, 70], [76, 76]], '#6a4a34');
      c.fillStyle = '#f8f4ea'; c.fillRect(59, 0, 9, 128); c.fillRect(0, 40, 128, 7); c.fillRect(0, 84, 128, 7);
      c.strokeStyle = '#f8f4ea'; c.lineWidth = 10; c.strokeRect(0, 0, 128, 128);
    });
    P('door', function (c) {
      for (var i = 0; i < 5; i++) { c.fillStyle = i % 2 ? '#8a5a34' : '#7c5030'; c.fillRect(i * 25.6, 0, 25.6, 128); c.fillStyle = dark(0.6); c.fillRect(i * 25.6, 0, 2, 128); }
      [24, 96].forEach(function (y) {
        c.fillStyle = '#2e3138'; c.fillRect(0, y, 92, 9); poly(c, [[92, y - 7], [108, y + 4.5], [92, y + 16]], '#2e3138');
        for (var k = 0; k < 4; k++) disc(c, 12 + k * 24, y + 4.5, 2.4, '#8a8f98');
      });
      c.strokeStyle = '#2e3138'; c.lineWidth = 5; c.beginPath(); c.arc(104, 66, 9, 0, TAU); c.stroke();
    });

    P('birch', function (c) {
      var r = rnd(41);
      for (var i = 0; i < 15; i++) { var y = i * 8.6 + r() * 5, x = r() * 90, w = 16 + r() * 60; c.fillStyle = 'rgba(38,38,42,' + (0.6 + r() * 0.35) + ')'; c.fillRect(x, y, w, 1.6 + r() * 3.4); }
      c.fillStyle = 'rgba(180,176,164,0.35)'; c.fillRect(0, 0, 26, 128); c.fillRect(110, 0, 18, 128);
    });
    P('needles', function (c) {
      var r = rnd(43);
      for (var i = 0; i < 26; i++) { var x = r() * 128, y = r() * 100; poly(c, [[x - 7, y], [x + 7, y], [x, y + 20 + r() * 12]], r() > 0.5 ? dark(0.17) : light(0.1)); }
      for (i = 0; i < 12; i++) poly(c, [[i * 11 - 2, 128], [i * 11 + 13, 128], [i * 11 + 5.5, 108]], dark(0.4));
    });
    P('leaves', function (c) {
      var r = rnd(47);
      for (var i = 0; i < 44; i++) { c.save(); c.translate(r() * 128, r() * 128); c.rotate(r() * TAU); c.fillStyle = r() > 0.5 ? light(0.17) : dark(0.17); c.beginPath(); c.ellipse(0, 0, 10, 5, 0, 0, TAU); c.fill(); c.restore(); }
    });
    P('awning', function (c) {
      for (var i = 0; i < 6; i += 2) { c.fillStyle = CREAM; c.fillRect(i * 21.34 + 21.34, 0, 21.34, 128); }
    });

    // ------------------------------------------------------------ pictures
    var troll = function (c, x, y, s, flip, wool, cap) {
      c.save(); c.translate(x, y); c.scale(flip ? -s : s, s);
      poly(c, [[-20, 0], [-16, -26], [8, -30], [14, 0]], wool);                       // the sweater
      poly(c, [[-18, 0], [22, 0], [30, 12], [36, 12], [36, 17], [18, 17], [4, 8], [-14, 14]], '#5a4836');
      line(c, [[4, -22], [34, -16]], 7, wool); disc(c, 36, -16, 4.6, '#a4aab4');
      disc(c, -4, -40, 13, '#a4aab4'); poly(c, [[4, -44], [20, -38], [5, -33]], '#b8a0a0');
      poly(c, [[-19, -44], [10, -46], [-8, -64]], cap); disc(c, 3, -45, 2.6, '#fff'); disc(c, 4, -45, 1.2, '#111');
      c.restore();
    };
    P('tapestry', function (c) {
      c.fillStyle = '#efe2c2'; c.fillRect(0, 0, 128, 128);
      c.fillStyle = '#a8382a'; c.fillRect(0, 0, 128, 15); c.fillRect(0, 113, 128, 15);
      runes(c, 6, 3, 10, 12, 9, 1.8, '#f4e8c8', 2); runes(c, 6, 116, 10, 12, 9, 1.8, '#f4e8c8', 6);
      c.fillStyle = '#7aa8b8'; c.fillRect(0, 94, 128, 19);
      line(c, [[40, 72], [64, 76], [88, 72]], 5, '#b88a40'); disc(c, 64, 77, 6, '#b88a40');
      troll(c, 26, 90, 0.92, false, '#b8332c', '#c8402c'); troll(c, 102, 90, 0.92, true, '#2c62ac', '#2c62ac');
      disc(c, 64, 34, 9, '#e8a82e'); for (var k = 0; k < 10; k++) line(c, [[64 + Math.cos(k * TAU / 10) * 12, 34 + Math.sin(k * TAU / 10) * 12], [64 + Math.cos(k * TAU / 10) * 17, 34 + Math.sin(k * TAU / 10) * 17]], 2.4, '#e8a82e');
      poly(c, [[52, 98], [76, 98], [71, 105], [57, 105]], '#6a4a2a'); line(c, [[64, 98], [64, 86]], 1.5, '#6a4a2a');
    });
    // the round window: the sun that did it, and the two it did it to
    P('sun', function (c) {
      disc(c, 64, 64, 62, '#f4ead0'); disc(c, 64, 64, 56, '#22406a');
      for (var k = 0; k < 16; k++) { var a = k * TAU / 16; poly(c, [[64 + Math.cos(a - 0.09) * 24, 64 + Math.sin(a - 0.09) * 24], [64 + Math.cos(a) * (k % 2 ? 44 : 54), 64 + Math.sin(a) * (k % 2 ? 44 : 54)], [64 + Math.cos(a + 0.09) * 24, 64 + Math.sin(a + 0.09) * 24]], k % 2 ? '#ff9a3a' : '#ffd23a'); }
      disc(c, 64, 64, 25, '#ffd23a'); disc(c, 64, 64, 20, '#ffe88a');
      disc(c, 56, 60, 3, '#7a3a1a'); disc(c, 72, 60, 3, '#7a3a1a');
      c.strokeStyle = '#7a3a1a'; c.lineWidth = 3; c.beginPath(); c.arc(64, 64, 10, 0.4, Math.PI - 0.4); c.stroke();
    });
    P('altar', function (c) {
      c.fillStyle = '#7a2a22'; c.fillRect(0, 0, 128, 128); c.fillStyle = '#f0c040';
      c.fillRect(0, 0, 128, 7); c.fillRect(0, 121, 128, 7); c.fillRect(0, 0, 6, 128); c.fillRect(122, 0, 6, 128); c.fillRect(34, 0, 5, 128); c.fillRect(89, 0, 5, 128);
      c.fillStyle = '#28486a'; c.fillRect(39, 7, 50, 114); disc(c, 64, 34, 14, '#ffd23a');
      for (var k = 0; k < 12; k++) line(c, [[64 + Math.cos(k * TAU / 12) * 16, 34 + Math.sin(k * TAU / 12) * 16], [64 + Math.cos(k * TAU / 12) * 23, 34 + Math.sin(k * TAU / 12) * 23]], 2.4, '#ffd23a');
      c.fillStyle = '#3a7a4a'; c.fillRect(39, 96, 50, 25); troll(c, 52, 106, 0.42, false, '#b8332c', '#c8402c'); troll(c, 77, 106, 0.42, true, '#2c62ac', '#2c62ac');
      [[20, '#efe6d0', '#c8402c'], [108, '#efe6d0', '#2c62ac']].forEach(function (s) {       // a goat saint each side
        disc(c, s[0], 44, 12, '#f0c040'); poly(c, [[s[0] - 9, 104], [s[0] + 9, 104], [s[0] + 6, 58], [s[0] - 6, 58]], s[2]);
        c.fillStyle = s[1]; c.fillRect(s[0] - 5, 38, 10, 16); line(c, [[s[0] - 4, 38], [s[0] - 8, 29]], 2.6, '#8a7a5a'); line(c, [[s[0] + 4, 38], [s[0] + 8, 29]], 2.6, '#8a7a5a');
        poly(c, [[s[0] - 3, 54], [s[0] + 3, 54], [s[0], 62]], s[1]); disc(c, s[0] - 2.4, 44, 1.2, '#111'); disc(c, s[0] + 2.4, 44, 1.2, '#111');
      });
    });
    ['red', 'blue'].forEach(function (team) {
      P('shield_' + team, function (c) {
        var a = team === 'red' ? '#c8382c' : '#2c62ac';
        disc(c, 64, 64, 63, '#4a3224'); disc(c, 64, 64, 57, a);
        for (var k = 0; k < 4; k++) { c.fillStyle = CREAM; c.beginPath(); c.moveTo(64, 64); c.arc(64, 64, 57, k * TAU / 4, k * TAU / 4 + TAU / 8); c.fill(); }
        for (k = 0; k < 12; k++) disc(c, 64 + Math.cos(k * TAU / 12) * 60, 64 + Math.sin(k * TAU / 12) * 60, 2.6, '#c8ccd4');
        disc(c, 64, 64, 17, '#5a606a'); disc(c, 64, 64, 13, '#a8aeb8'); disc(c, 60, 60, 4, '#e8ecf0');
      });
    });
    // stones with something to say
    [1, 2, 3, 4].forEach(function (n) {
      P('rune' + n, function (c) {
        var pts = [];
        for (var k = 0; k <= 34; k++) { var a = Math.PI * 0.8 + k / 34 * Math.PI * 1.4; pts.push([64 + Math.cos(a) * 44, 66 + Math.sin(a) * 50]); }
        line(c, pts, 20, 'rgba(120,30,20,0.4)'); line(c, pts, 15, 'rgba(236,226,200,0.55)');
        for (k = 1; k < 17; k++) {
          var p = pts[k * 2], b = Math.PI * 0.8 + k * 2 / 34 * Math.PI * 1.4;
          c.save(); c.translate(p[0], p[1]); c.rotate(b + Math.PI / 2); runes(c, -3, -6, 1, 8, 12, 2.2, '#a8301e', k * n); c.restore();
        }
        if (n === 1) { line(c, [[46, 96], [64, 58], [82, 96]], 4, '#a8301e'); disc(c, 64, 52, 7, '#a8301e'); }
        if (n === 2) { poly(c, [[40, 84], [88, 84], [78, 98], [50, 98]], '#a8301e'); line(c, [[64, 84], [64, 46]], 4, '#a8301e'); poly(c, [[67, 48], [86, 74], [67, 74]], '#a8301e'); }
        if (n === 3) { for (k = 0; k < 8; k++) line(c, [[64, 72], [64 + Math.cos(k * TAU / 8) * 24, 72 + Math.sin(k * TAU / 8) * 24]], 4, '#a8301e'); }
        if (n === 4) { c.strokeStyle = '#a8301e'; c.lineWidth = 5; for (k = 0; k < 3; k++) { c.beginPath(); c.arc(64 + Math.cos(k * TAU / 3 - 1.57) * 12, 74 + Math.sin(k * TAU / 3 - 1.57) * 12, 13, 0, TAU); c.stroke(); } }
      });
    });
    P('carving', function (c) {                          // on a shin, by a lover with a ladder
      c.strokeStyle = light(0.85); c.fillStyle = light(0.85); c.lineWidth = 5; c.lineJoin = 'round';
      c.beginPath(); c.moveTo(64, 112); c.bezierCurveTo(8, 72, 14, 14, 64, 38); c.bezierCurveTo(114, 14, 120, 72, 64, 112); c.stroke();
      c.font = 'bold 26px Georgia, serif'; c.textAlign = 'center'; c.textBaseline = 'middle';
      c.fillText('J + S', 64, 58); c.font = 'bold 20px Georgia, serif'; c.fillText('1382', 64, 82);
    });
    P('net', function (c) {
      for (var k = -128; k < 256; k += 16) { line(c, [[k, 0], [k + 128, 128]], 1.8, 'rgba(60,70,60,0.85)'); line(c, [[k + 128, 0], [k, 128]], 1.8, 'rgba(60,70,60,0.85)'); }
      c.fillStyle = 'rgba(216,150,60,1)'; c.fillRect(0, 0, 128, 7);
    });
    P('button', function (c) {
      disc(c, 64, 64, 63, '#e8dcc0'); disc(c, 64, 64, 54, '#cdbd98'); disc(c, 64, 64, 49, '#efe4ca');
      [[46, 46], [82, 46], [46, 82], [82, 82]].forEach(function (p) { disc(c, p[0], p[1], 9, '#5a4836'); });
      line(c, [[46, 46], [82, 82]], 6, '#c8402c'); line(c, [[82, 46], [46, 82]], 6, '#c8402c');
    });
    P('watch', function (c) {
      disc(c, 64, 64, 63, '#c8962a'); disc(c, 64, 64, 55, '#f8f2e0');
      c.font = 'bold 15px Georgia, serif'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillStyle = '#3a2a1a';
      ['XII', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI'].forEach(function (s, i) { c.fillText(s, 64 + Math.sin(i * TAU / 12) * 42, 64 - Math.cos(i * TAU / 12) * 42); });
      c.font = 'italic 9px Georgia, serif'; c.fillText('stopped at sunrise', 64, 90);
    });
    P('spots', function (c) {                            // a handkerchief
      for (var y = 0; y < 4; y++) for (var x = 0; x < 4; x++) disc(c, x * 32 + 16 + (y % 2) * 0, y * 32 + 16, 8, light(0.95));
      c.strokeStyle = light(0.95); c.lineWidth = 7; c.strokeRect(3, 3, 122, 122);
    });
    P('cheese', function (c) {
      var r = rnd(12); for (var i = 0; i < 12; i++) disc(c, r() * 128, r() * 128, 5 + r() * 9, 'rgba(150,96,20,0.5)');
    });
    P('furrows', function (c) {
      for (var i = 0; i < 8; i++) { c.fillStyle = dark(0.3); c.fillRect(0, i * 16 + 9, 128, 7); for (var k = 0; k < 9; k++) disc(c, k * 14 + 8 + (i % 2) * 6, i * 16 + 5, 4.6, 'rgba(70,170,60,0.95)'); }
    });
    P('barley', function (c) {
      var r = rnd(8); for (var i = 0; i < 130; i++) { var x = r() * 128, y = r() * 128; line(c, [[x, y + 9], [x + r() * 3, y]], 1.6, r() > 0.5 ? 'rgba(150,104,20,0.5)' : 'rgba(255,236,150,0.75)'); }
    });
  }

  // ================================================================ sounds
  var GA = global.GameAudio;
  if (GA) {
    // two mountains turning their eyes: stone on stone, a long way down
    GA.register('br_trolls_grind', function (vol) {
      this.noise({ filter: 'lowpass', freq: 220, freqEnd: 90, dur: 1.6, gain: 0.16 * vol });
      for (var i = 0; i < 5; i++) this.later(i * 240, function () { this.noise({ filter: 'bandpass', freq: 380, freqEnd: 240, dur: 0.12, gain: 0.05 * vol }); });
    });
    GA.register('br_trolls_grumble', function (vol) {
      this.tone({ type: 'sawtooth', freq: 62, freqEnd: 44, dur: 1.5, gain: 0.12 * vol });
      this.tone({ type: 'triangle', freq: 93, freqEnd: 58, dur: 1.4, gain: 0.08 * vol });
      this.later(900, function () { this.tone({ type: 'sawtooth', freq: 52, freqEnd: 38, dur: 1.4, gain: 0.12 * vol }); });
      this.noise({ filter: 'lowpass', freq: 160, dur: 2.2, gain: 0.12 * vol });
    });
    GA.register('br_trolls_chuckle', function (vol) {
      for (var i = 0; i < 5; i++) (function (k) {
        this.later(k * 230, function () { this.tone({ type: 'sawtooth', freq: 88 - k * 5, freqEnd: 60, dur: 0.17, gain: 0.1 * vol }); });
      }).call(this, i);
    });
    GA.register('br_trolls_bell', function (vol) {
      [196, 392.6, 471, 588].forEach(function (f, i) { this.tone({ type: 'sine', freq: f, dur: 2.8 - i * 0.5, gain: (0.09 - i * 0.017) * vol }); }, this);
      this.tone({ type: 'triangle', freq: 1180, dur: 0.25, gain: 0.02 * vol });
    });
    GA.register('br_trolls_creak', function (vol) {
      this.tone({ type: 'sawtooth', freq: 70, freqEnd: 108, dur: 0.7, gain: 0.022 * vol });
      this.later(420, function () { this.tone({ type: 'sawtooth', freq: 112, freqEnd: 82, dur: 0.6, gain: 0.02 * vol }); });
      this.noise({ filter: 'bandpass', freq: 520, dur: 0.6, gain: 0.018 * vol });
    });
    GA.register('br_trolls_water', function (vol) {
      this.noise({ filter: 'lowpass', freq: 900, freqEnd: 600, dur: 2.2, gain: 0.035 * vol });
      this.noise({ filter: 'highpass', freq: 2400, dur: 1.6, gain: 0.012 * vol });
    });
    GA.register('br_trolls_horn', function (vol) {
      this.tone({ type: 'sawtooth', freq: 146, dur: 1.5, gain: 0.05 * vol });
      this.tone({ type: 'square', freq: 220, dur: 1.5, gain: 0.02 * vol });
      this.noise({ filter: 'bandpass', freq: 1800, dur: 1.5, gain: 0.02 * vol });
    });
    GA.register('br_trolls_snore', function (vol) {
      this.noise({ filter: 'lowpass', freq: 240, freqEnd: 420, dur: 1.4, gain: 0.09 * vol });
      this.tone({ type: 'sawtooth', freq: 54, freqEnd: 74, dur: 1.3, gain: 0.05 * vol });
      this.later(1900, function () { this.noise({ filter: 'bandpass', freq: 1300, freqEnd: 700, dur: 1.0, gain: 0.02 * vol }); });
    });
    GA.register('br_trolls_anvil', function (vol) {
      this.tone({ type: 'sine', freq: 1480, dur: 0.5, gain: 0.04 * vol });
      this.tone({ type: 'sine', freq: 2210, dur: 0.35, gain: 0.025 * vol });
      this.noise({ filter: 'highpass', freq: 3000, dur: 0.05, gain: 0.05 * vol });
    });
    GA.register('br_trolls_toll', function (vol) {
      [104, 92, 118, 84].forEach(function (f, i) { this.later(i * 190, function () { this.tone({ type: 'sawtooth', freq: f, freqEnd: f * 0.85, dur: 0.17, gain: 0.07 * vol }); }); }, this);
    });
    // a fiddle with a drone under it: a turn, a run up, a turn
    GA.register('br_trolls_fiddle', function (vol) {
      this.tone({ type: 'sawtooth', freq: 220, dur: 2.9, gain: 0.012 * vol });
      [440, 494, 523, 494, 440, 392, 440, 587, 523, 494, 523, 440].forEach(function (f, i) {
        this.later(i * 235, function () { this.tone({ type: 'sawtooth', freq: f, freqEnd: f * 1.004, dur: 0.24, gain: 0.02 * vol }); });
      }, this);
    });
    GA.register('br_trolls_squeak', function (vol) {
      this.tone({ type: 'sine', freq: 2400, freqEnd: 3100, dur: 0.07, gain: 0.03 * vol });
      this.later(110, function () { this.tone({ type: 'sine', freq: 2700, freqEnd: 2300, dur: 0.08, gain: 0.03 * vol }); });
    });
    GA.register('br_trolls_puffin', function (vol) {
      this.tone({ type: 'sawtooth', freq: 190, freqEnd: 250, dur: 0.5, gain: 0.025 * vol });
      this.later(480, function () { this.tone({ type: 'sawtooth', freq: 240, freqEnd: 170, dur: 0.6, gain: 0.025 * vol }); });
    });
    GA.register('br_trolls_drip', function (vol) {
      this.tone({ type: 'sine', freq: 900, freqEnd: 1700, dur: 0.08, gain: 0.04 * vol });
    });
    GA.register('br_trolls_neigh', function (vol) {
      this.tone({ type: 'triangle', freq: 620, freqEnd: 240, dur: 0.9, gain: 0.04 * vol });
      this.noise({ filter: 'bandpass', freq: 800, freqEnd: 300, dur: 0.8, gain: 0.03 * vol });
    });
    GA.register('br_trolls_pop', function (vol) {
      this.tone({ type: 'sine', freq: 300, freqEnd: 900, dur: 0.06, gain: 0.05 * vol });
    });
  }

  // ================================================================== rigs
  var Rigs = global.Rigs;
  if (!Rigs) return;
  var child = Rigs.child, point = Rigs.point, clamp = Rigs.clamp, hash = Rigs.hash;
  var wander = Rigs.wander, approach = Rigs.approach, frame = Rigs.frame;
  var smooth = function (k) { k = clamp(k, 0, 1); return k * k * (3 - 2 * k); };
  var lerp = function (a, b, k) { return a + (b - a) * k; };
  var dist = function (a, b) { return Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]); };
  var bx = function (pen, f, at, size, c, o) { pen.part(f, 'box', at, size, c, o); };
  var eyeOf = function (ctx) { var v = ctx.viewer ? ctx.viewer() : null; return v && v.eye ? v.eye : null; };
  var carried = function (ctx) { return (ctx.flagSpots ? ctx.flagSpots() : []).filter(function (f) { return f.state === 'carried' && f.pos; }); };
  var nearest = function (ctx, at, range) {
    var best = null, bd = range;
    (ctx.players ? ctx.players() : []).forEach(function (p) { if (!p.pos) return; var d = dist(p.pos, at); if (d < bd) { bd = d; best = p; } });
    return best;
  };
  /* A sound from ``at`` if somebody is near enough to hear it, and it has
     not been made for ``every`` seconds. */
  var say = function (me, ctx, name, at, vol, every, range) {
    var t = Rigs.clock(), key = name;
    me.said = me.said || {};
    if (!ctx.sound || t - (me.said[key] === undefined ? -1e9 : me.said[key]) < every) return false;
    var e = eyeOf(ctx);
    if (e && dist(e, at) > range) return false;
    me.said[key] = t;
    ctx.sound(name, at, vol);
    return true;
  };
  /* A flat sheet from a to b in the plane x-y, ``w`` wide along z. */
  var sheet = function (pen, a, b, w, thick, c, o) {
    var dx = b[0] - a[0], dy = b[1] - a[1], len = Math.sqrt(dx * dx + dy * dy);
    var f = { p: [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2], r: Rigs.rot(0, 0, Math.atan2(-dx, dy)), s: 1 };
    pen.part(f, 'box', [0, 0, 0], [thick, len + 0.3, w], c, o);
  };
  /* The people: the shared mannequins, through RelayFolk. */
  var person = function (pen, f, o, fine) { return global.Mannequin && global.RelayFolk ? global.RelayFolk.person(pen, f, o, fine) : null; };

  // ----------------------------------------------------------- the trolls
  /* The eyes.  They have been stone since 1382, and they still follow
     whoever is walking off with a flag -- not fast, but they do.  With
     nothing to watch the two of them glare at each other, look down at the
     knot, or at you.  Dust comes off the brow as they move; after a capture
     one of them is pleased and the other is not. */
  Rigs.register('trolls_eyes', function (spec, ctx) {
    var side = spec.side, red = spec.team === 'red', out = -side, gap = spec.gap, s = spec.s || 1.18;
    var me = { radius: 460, at: spec.p, gaze: [out, 0, 0], seen: [out, 0, 0], dustAt: -100, gladAt: -100, crossAt: -100 };
    var brow = spec.brow_p || spec.p;
    me.event = function (kind, msg) {
      var t = Rigs.clock();
      if (kind === 'flag_take') me.dustAt = t;
      if (kind === 'flag_capture' && msg) {
        me.dustAt = t;
        if (msg.team === spec.team) { me.gladAt = t; if (ctx.sound) ctx.sound('br_trolls_chuckle', spec.p, 3); }
        else { me.crossAt = t; if (ctx.sound) ctx.sound('br_trolls_grumble', spec.p, 3); }
      }
    };
    var target = function (t) {
      var c = carried(ctx), best = null;
      c.forEach(function (f) { if (f.team === spec.team) best = f; });
      if (!best && c.length) best = c[0];
      if (best) return [best.pos[0], best.pos[1] + 4, best.pos[2]];
      var slot = Math.floor(t / 9 + (red ? 0 : 0.43)), r = hash(slot * 3.71 + (red ? 1.3 : 9.7)), v = eyeOf(ctx);
      if (v && r < 0.34 && dist(v, spec.p) < 260) return v;
      if (r < 0.52) return [0, 46, spec.p[2]];
      return [-spec.p[0], spec.p[1] - 8, spec.p[2] + wander(t * 0.2, red ? 2 : 6) * 14];
    };
    me.update = function (dt, t) {
      var to = target(t), g = [to[0] - spec.p[0], to[1] - spec.p[1], to[2] - spec.p[2]];
      var fwd = Math.max(20, g[0] * out), ly = clamp(g[1] / fwd, -1.5, 0.8), lz = clamp(g[2] / fwd, -1.25, 1.25);
      var l = Math.hypot(1, ly, lz), want = [out / l, ly / l, lz / l];
      for (var i = 0; i < 3; i++) me.gaze[i] = approach(me.gaze[i], want[i], 1.5, dt);
      var moved = dist(me.gaze, me.seen);
      if (moved > 0.42) {
        me.seen = me.gaze.slice();
        if (t - me.dustAt > 9) me.dustAt = t;
        say(me, ctx, 'br_trolls_grind', spec.p, 1.6, 9, 260);
      }
    };
    me.draw = function (pen, t) {
      var g = me.gaze, yaw = Math.atan2(g[0], g[2]), pitch = -Math.asin(clamp(g[1] / (Math.hypot(g[0], g[1], g[2]) || 1), -1, 1));
      var glad = t - me.gladAt < 9 ? smooth(Math.min((t - me.gladAt) * 2, (9 - (t - me.gladAt)))) : 0;
      var cross = t - me.crossAt < 7 ? 1 : 0;
      var beat = (t + (red ? 0 : 3.7)) % 8.3, shut = beat < 0.7 ? Math.sin(beat / 0.7 * Math.PI) : 0;
      for (var e = -1; e <= 1; e += 2) {
        var at = [spec.p[0], spec.p[1], spec.p[2] + e * gap];
        if (cross) at[1] += Math.sin(t * 38) * 0.2;
        var E = frame(at, 0, s);
        bx(pen, E, [0, 0, 0], [10, 13.6, 9.4], '#f0e8d2'); bx(pen, E, [0, 0, 0], [13.6, 10, 9.5], '#f0e8d2'); bx(pen, E, [0, 0, 0], [10.1, 9.4, 13.6], '#efe6ce');
        var G = child(E, [0, 0, 0], pitch, yaw, 0), iris = red ? '#e09a28' : '#46b05e', rim = red ? '#8a5210' : '#1e6a38';
        bx(pen, G, [0, 0, 7.5], [8.0, 5.6, 1.7], rim); bx(pen, G, [0, 0, 7.5], [5.6, 8.0, 1.72], rim);
        bx(pen, G, [0, 0, 7.9], [6.4, 4.4, 1.7], iris); bx(pen, G, [0, 0, 7.9], [4.4, 6.4, 1.72], iris);
        bx(pen, G, [0, 0, 8.3], [3.2, 4.4, 1.7], '#17131c');
        bx(pen, G, [-1.3, 1.5, 8.7], [1.3, 1.3, 1.3], '#ffffff');
        // the lids, in stone: the upper one slants down to the nose
        var F = child(E, [0, 0, 0], 0, out > 0 ? Math.PI / 2 : -Math.PI / 2, 0), inner = out > 0 ? e : -e;
        var open = 3.4 + (cross ? 2.0 : 0) - glad * 1.2, h = lerp(open, 14.6, shut);
        bx(pen, child(F, [0, 7.9, 0.2], 0, 0, -inner * (0.2 + cross * 0.12 - glad * 0.3)), [0, -h / 2, 0], [16.4, h, 18.2], '#7b828f');
        var low = 1.8 + glad * 4.6;
        bx(pen, F, [0, -7.8 + low / 2, 0.1], [15.8, low, 17.6], '#8d939f');
      }
      // dust off the brow
      var age = t - me.dustAt;
      if (age < 6 && age >= 0) {
        for (var k = 0; k < 22; k++) {
          var u = age - k * 0.13;
          if (u < 0 || u > 3.2) continue;
          var q = [brow[0] + out * hash(k * 2.3) * 6, brow[1] - 13 * u * u, brow[2] + (hash(k * 7.7) - 0.5) * 74];
          bx(pen, frame(q, k + u * 3, 1), [0, 0, 0], [1.2 + hash(k) * 1.6, 1.0 + hash(k + 4), 1.3], '#9aa0aa', { a: 0.95 - u * 0.28 });
        }
      }
    };
    return me;
  });

  /* Dribble: it runs from the corner of the mouth down through the beard,
     over the sweater's front a step at a time, and off the belt into the
     pool beside the church. */
  Rigs.register('trolls_fall', function (spec, ctx) {
    var S = spec.side, z = spec.p[2], me = { radius: 120, at: [spec.p[0], 60, z] };
    var path = [[269, 133], [268.4, 101], [263.6, 100.2], [263.2, 96.4], [259.6, 96], [259.3, 88.4], [255.6, 88], [255.3, 80.4], [251.6, 80],
      [251.3, 72.4], [247.6, 72], [247.3, 60.4], [243.7, 60]];
    for (var i = 1; i <= 7; i++) path.push([243.7 - 15.7 * i / 7, 60 - 46.8 * i * i / 49]);
    path = path.map(function (p) { return [S * p[0], p[1], z]; });
    var at = [0], L = 0;
    for (i = 1; i < path.length; i++) { L += dist(path[i], path[i - 1]); at.push(L); }
    var along = function (d) {
      for (var k = 1; k < path.length; k++) if (d <= at[k]) { var u = (d - at[k - 1]) / (at[k] - at[k - 1]); return [lerp(path[k - 1][0], path[k][0], u), lerp(path[k - 1][1], path[k][1], u), z]; }
      return path[path.length - 1].slice();
    };
    var foot = path[path.length - 1];
    me.update = function () { say(me, ctx, 'br_trolls_water', foot, 1.0, 2.4, 60); };
    me.draw = function (pen, t) {
      for (var k = 1; k < path.length; k++) {
        var w = k < 3 ? 4.6 : (k < 13 ? 6.6 : 6.2 + (k - 13) * 0.35);
        sheet(pen, path[k - 1], path[k], w, 0.5, '#8fd0ea', { a: 0.72 });
      }
      for (k = 0; k < 20; k++) {
        var u = (t * 0.11 + k / 20) % 1, a = along(u * L), b = along(Math.min(L, u * L + 4 + hash(k) * 4)), dz = (hash(k * 3.3) - 0.5) * 4.6;
        a[2] += dz; b[2] += dz;
        sheet(pen, a, b, 0.7 + hash(k * 5.1) * 1.2, 0.8, '#ffffff', { a: 0.8 });
      }
      for (k = 0; k < 9; k++) {
        var p = (t * 1.7 + hash(k * 2.7)) % 1, ang = hash(k * 9.1) * TAU, r = 1 + p * 4.4;
        bx(pen, frame([foot[0] + Math.cos(ang) * r, foot[1] - 0.2 + Math.sin(p * Math.PI) * 2.6, z + Math.sin(ang) * r], ang, 1), [0, 0, 0], [1.1, 0.9, 1.1], '#ffffff', { a: 0.8 * (1 - p) });
      }
      for (k = 0; k < 3; k++) {
        p = (t * 0.16 + k / 3) % 1;
        pen.part(frame([foot[0] - S * p * 7, foot[1] + 1 + p * 9, z + (k - 1) * 4], 0, 1), 'sph', [0, 0, 0], [7 + p * 9, 4 + p * 6, 8 + p * 9], '#ffffff', { a: 0.14 * (1 - p) });
      }
    };
    return me;
  });

  /* A fall straight down a cliff: ``face`` 'z' looks north, 'x' looks in
     along x toward the middle. */
  var cascade = function (pen, t, at, top, w, seed, face, out) {
    var h = top - at[1], X = face === 'x';
    var put = function (u, y, v, su, sy, sv, c, o) {
      bx(pen, frame(X ? [at[0] + out * v, y, at[2] + u] : [at[0] + u, y, at[2] + v], 0, 1), [0, 0, 0], X ? [sv, sy, su] : [su, sy, sv], c, o);
    };
    put(0, at[1] + h / 2, 0.3, w, h, 0.5, '#a9dcf0', { a: 0.62 });
    put(w * 0.06, at[1] + h / 2, 0.8, w * 0.56, h, 0.5, '#dcf3fc', { a: 0.5 });
    for (var k = 0; k < 11; k++) {
      var u = (t * (0.32 + hash(k + seed) * 0.12) + hash(k * 3.7 + seed)) % 1, y = top - h * Math.pow(u, 1.5), len = 5 + u * 12;
      put((hash(k * 7.1 + seed) - 0.5) * w * 0.8, Math.max(at[1] + len / 2, y - len / 2), 1.2, w * (0.06 + hash(k * 1.9) * 0.12), len, 0.5, '#ffffff', { a: 0.85 });
    }
    for (k = 0; k < 8; k++) {
      var p = (t * 1.3 + hash(k * 5.7 + seed)) % 1;
      put((hash(k * 2.9 + seed) - 0.5) * w * 1.4, at[1] + 0.6 + Math.sin(p * Math.PI) * 3.4, 2 + p * 5, 1.6, 1.2, 1.6, '#ffffff', { a: 0.85 * (1 - p) });
    }
    for (k = 0; k < 3; k++) {
      p = (t * 0.11 + k / 3 + hash(seed)) % 1;
      pen.part(frame(X ? [at[0] + out * (4 + p * 12), at[1] + 2 + p * 13, at[2] + (k - 1) * w * 0.4] : [at[0] + (k - 1) * w * 0.4, at[1] + 2 + p * 13, at[2] + 4 + p * 12], 0, 1),
        'sph', [0, 0, 0], [w * 1.2 + p * 12, 6 + p * 9, w * 1.1 + p * 10], '#ffffff', { a: 0.15 * (1 - p) });
    }
  };
  Rigs.register('trolls_sister', function (spec, ctx) {
    var me = { radius: 110, at: [spec.p[0], 40, spec.p[2]] }, foot = [spec.p[0], 1.4, spec.p[2]];
    me.update = function () { say(me, ctx, 'br_trolls_water', foot, 1.1, 2.6, 80); };
    me.draw = function (pen, t) { cascade(pen, t, foot, spec.p[1], spec.w || 6, spec.seed || 0, 'z', 1); };
    return me;
  });
  Rigs.register('trolls_gorgefall', function (spec, ctx) {
    var me = { radius: 90, at: spec.p }, foot = [spec.p[0], spec.p[1] + 1, spec.p[2]];
    me.update = function () { say(me, ctx, 'br_trolls_water', foot, 1.1, 2.5, 70); };
    me.draw = function (pen, t) { cascade(pen, t, foot, spec.top || 60, spec.w || 14, 7 + spec.side, 'x', -spec.side); };
    return me;
  });

  // ------------------------------------------------- weather, sky and sea
  Rigs.register('trolls_mist', function (spec) {
    var a = spec.area, n = spec.n || 8, seed = spec.seed || 0;
    var me = { radius: 230, at: spec.p };
    me.draw = function (pen, t) {
      for (var i = 0; i < n; i++) {
        var u = (hash(i * 3.1 + seed) + t * (0.0016 + hash(i) * 0.0016)) % 1, v = hash(i * 7.9 + seed);
        var x = lerp(a[0], a[1], v) + Math.sin(t * 0.07 + i) * 6, z = lerp(a[2], a[3], u), k = Math.sin(u * Math.PI);
        pen.part(frame([x, 2.6 + Math.sin(t * 0.21 + i * 2) * 0.5, z], i, 1), 'sph', [0, 0, 0], [34 + hash(i * 2) * 26, 3.6, 18 + hash(i * 5) * 14], '#fff4ea', { a: 0.17 * k });
      }
    };
    return me;
  });
  Rigs.register('trolls_clouds', function (spec) {
    var me = { radius: 700, at: spec.p };
    me.draw = function (pen, t) {
      for (var i = 0; i < 9; i++) {
        var u = ((hash(i * 4.3) + t * 0.0011 * (0.7 + hash(i) * 0.6)) % 1), x = -420 + 840 * u, side = i % 2 ? 1 : -1;
        var at = [x, 168 + hash(i * 2.7) * 70, spec.p[2] + side * (120 + hash(i * 6.1) * 190)], f = frame(at, 0, 1.2 + hash(i * 3.9) * 0.8), a = 0.86 * smooth(Math.min(u, 1 - u) * 9);
        bx(pen, f, [0, 0, 0], [34, 6, 16], '#fff2ea', { a: a }); bx(pen, f, [-6, 4.6, 1], [18, 6, 12], '#fff8f4', { a: a });
        bx(pen, f, [9, 3.6, -1], [13, 4, 11], '#fff6f0', { a: a }); bx(pen, f, [1, -3.8, 0], [24, 3, 12], '#f2ccc6', { a: a });
      }
    };
    return me;
  });
  /* The northern lights, going out: they fade as the round runs down and
     the morning comes on. */
  Rigs.register('trolls_aurora', function (spec, ctx) {
    var me = { radius: 900, at: spec.p, k: 0.8 };
    me.draw = function (pen, t) {
      var r = ctx.round ? ctx.round() : {}, left = r.time_left === undefined || !r.length ? 0.75 : clamp(r.time_left / r.length, 0, 1);
      var day = 0.35 + 0.65 * left, cols = ['#46f0a8', '#5ad8f0', '#a878ff'];
      for (var b = 0; b < 3; b++) for (var i = 0; i < 26; i++) {
        var x = -330 + i * 26.4, sway = Math.sin(i * 0.42 + t * 0.21 + b * 2) * 26 + Math.sin(i * 0.17 - t * 0.13 + b) * 34;
        var tall = 58 + Math.sin(i * 0.8 + t * 0.6 + b * 1.7) * 20, a = (0.13 + 0.09 * Math.sin(i * 0.63 - t * 0.9 + b * 2.4)) * day;
        var f = frame([spec.p[0] + x, spec.p[1] + 26 + b * 24 + Math.sin(i * 0.3 + t * 0.17) * 9, spec.p[2] + sway + b * 26], 0, 1);
        bx(pen, f, [0, 0, 0], [26.5, tall, 1.4], cols[b], { a: Math.max(0.02, a), m: 'neon' });
        bx(pen, f, [0, -tall * 0.42, 1], [26.5, tall * 0.16, 1.4], '#d8ffe8', { a: Math.max(0.02, a * 1.3), m: 'neon' });
      }
    };
    return me;
  });
  /* The sun that did it.  It has not said a word about it since -- but
     watch it when somebody scores. */
  Rigs.register('trolls_sun', function (spec, ctx) {
    var me = { radius: 1500, at: spec.p, winkAt: -100 };
    me.event = function (kind) { if (kind === 'flag_capture') me.winkAt = Rigs.clock(); };
    me.draw = function (pen, t) {
      // where the light comes from: up over the mouth of the fjord
      var at = [spec.p[0] + 118, 350, spec.p[2] - 92], z0 = spec.p[2] - 780, d = [-at[0], 60 - at[1], z0 - at[2]];
      var f = { p: at, r: Rigs.rot(-Math.asin(d[1] / Math.hypot(d[0], d[1], d[2])), Math.atan2(d[0], d[2]), 0), s: 1 };
      for (var k = 0; k < 12; k++) {
        var R = child(f, [0, 0, -2], 0, 0, k * TAU / 12 + t * 0.03), l = 15 + 5 * Math.sin(t * 0.7 + k * 1.9);
        bx(pen, R, [0, 45 + l / 2, 0], [k % 2 ? 6 : 9, l, 1], k % 2 ? '#ffe9a8' : '#ffd880', { m: 'neon', a: 0.85 });
      }
      for (k = 0; k < 4; k++) bx(pen, child(f, [0, 0, k * 0.2], 0, 0, k * Math.PI / 8), [0, 0, 0], [62, 62, 1.6], '#fff0b8', { m: 'neon' });
      var age = t - me.winkAt;
      if (age < 7) {
        var a = smooth(Math.min(age * 1.5, 7 - age)), wink = age > 1.5 && age < 2.3;
        bx(pen, f, [-12, 7, 2.4], [6, 9, 1], '#e8963a', { a: a }); bx(pen, f, [12, 7, 2.4], [wink ? 9 : 6, wink ? 2 : 9, 1], '#e8963a', { a: a });
        for (k = -4; k <= 4; k++) bx(pen, f, [k * 4, -11 + k * k * 0.55, 2.4], [4.6, 3, 1], '#e8963a', { a: a });
      }
    };
    return me;
  });
  // the birches' crowns, in the wind, and what the wind has off them
  Rigs.register('trolls_birches', function (spec) {
    var trees = spec.trees || [], R = 60, LEAF = ['#6cc24a', '#8fd04a', '#58b246', '#a4d85a'];
    trees.forEach(function (p) { R = Math.max(R, dist([p[0], spec.p[1], p[2]], spec.p) + 12); });
    var me = { radius: R, at: spec.p };
    me.draw = function (pen, t) {
      for (var i = 0; i < trees.length; i++) {
        var p = trees[i], s = p[3], sd = p[4], far = pen.away([p[0], p[1], p[2]]);
        if (far > 620) continue;
        var g = 0.6 + 0.4 * Math.sin(t * 0.37 + p[0] * 0.03 + p[2] * 0.02), a = Math.sin(t * 1.5 + sd) * 0.05 * g + 0.05 * g, b = Math.sin(t * 1.1 + sd * 1.7) * 0.05 * g;
        var f = child(frame([p[0], p[1] - 3.4 * s, p[2]], sd, s), [0, 0, 0], b, 0, a);
        bx(pen, f, [0, 3.2, 0], [6.4, 3.4, 6.2], LEAF[Math.floor(sd * 3) & 3], { dec: 'trolls_leaves', dw: 1 });
        bx(pen, child(f, [0.4, 5.9, -0.3], b, 0, a * 1.4), [0, 0, 0], [4.9, 3.0, 5.0], LEAF[(Math.floor(sd * 3) + 1) & 3], { dec: 'trolls_leaves', dw: 1 });
        bx(pen, child(f, [-0.3, 8.4, 0.2], b * 1.4, 0, a * 2), [0, 0, 0], [3.0, 2.6, 3.1], LEAF[(Math.floor(sd * 3) + 2) & 3], { dec: 'trolls_leaves', dw: 1 });
        if (far > 150) continue;
        bx(pen, child(f, [2.9, 2.0, 1.4], 0, 0, a * 3), [0, -0.9, 0], [2.0, 2.4, 2.1], LEAF[(Math.floor(sd * 3) + 3) & 3], { dec: 'trolls_leaves', dw: 1 });
        bx(pen, child(f, [-2.6, 2.6, -1.8], 0, 0, a * 3), [0, -1.1, 0], [2.2, 2.7, 2.0], LEAF[Math.floor(sd * 3) & 3], { dec: 'trolls_leaves', dw: 1 });
        if (far > 80) continue;
        for (var k = 0; k < 2; k++) {
          var u = (t * 0.09 + hash(sd + k * 3.3)) % 1, y = p[1] + 2 - u * (p[1] + 2 - 9 * s > 0 ? 11 * s : 8);
          bx(pen, frame([p[0] + 3 + u * 6 + Math.sin(t * 2 + k) * 1.2, y, p[2] + Math.cos(t * 1.7 + sd) * 1.6], t * 2 + k, 1), [0, 0, 0], [0.42, 0.06, 0.34], '#c8e05a', { rx: Math.sin(t * 3 + k) });
        }
      }
    };
    return me;
  });
  Rigs.register('trolls_smoke', function (spec) {
    var seed = spec.seed || 0, me = { radius: 30, at: spec.p };
    me.draw = function (pen, t) {
      if (pen.away(spec.p) > 700) return;
      for (var i = 0; i < 6; i++) {
        var u = (t * 0.085 + i / 6 + hash(seed)) % 1, s = 1.3 + u * 4.6;
        bx(pen, frame([spec.p[0] + u * u * 9 + Math.sin(t * 0.6 + i + seed) * u, spec.p[1] + u * 17, spec.p[2] - u * 3 + Math.cos(t * 0.5 + i) * u], u * 2 + i, 1), [0, 0, 0], [s, s * 0.8, s], '#eceaf2', { a: 0.5 * (1 - u) });
      }
    };
    return me;
  });
  Rigs.register('trolls_steam', function (spec) {
    var s = spec.s || 1, me = { radius: 14, at: spec.p };
    me.draw = function (pen, t) {
      if (pen.away(spec.p) > 160) return;
      for (var i = 0; i < 6; i++) {
        var u = (t * 0.22 + i / 6) % 1;
        pen.part(frame([spec.p[0] + Math.sin(t + i * 2) * u * 1.4, spec.p[1] + u * 4.6, spec.p[2] + Math.cos(t * 0.8 + i) * u * 1.4], 0, s), 'sph', [0, 0, 0], [1 + u * 3, 1 + u * 2, 1 + u * 3], '#ffffff', { a: 0.34 * (1 - u) });
      }
    };
    return me;
  });

  // ------------------------------------------------------------- animals
  Rigs.register('trolls_sheep', function (spec, ctx) {
    return global.Fauna ? global.Fauna.Herd(spec, ctx, { kind: 'sheep', n: spec.n, area: spec.area, y: spec.p[1], margin: 1.4 }) : null;
  });
  Rigs.register('trolls_hens', function (spec, ctx) {
    return global.Fauna ? global.Fauna.Flock(spec, ctx, { kind: 'chicken', mode: 'ground', n: spec.n, area: spec.area, alt: 0 }) : null;
  });
  Rigs.register('trolls_gulls', function (spec, ctx) {
    return global.Fauna ? global.Fauna.Flock(spec, ctx, { kind: 'gull', mode: 'soar', n: spec.n || 6, r: spec.r || 40, alt: 12 }) : null;
  });
  /* Goats on the roofs: they stand on the ridge, chew, and watch whoever
     goes by -- and whoever goes by with a flag, they all watch. */
  Rigs.register('trolls_goats', function (spec, ctx) {
    var F = global.Fauna;
    if (!F) return null;
    var list = (spec.points || []).map(function (p, i) {
      var sd = (spec.seed || 0) * 3.1 + i * 7.7;
      return { p: p, A: F.quad('goat', sd, { horns: true, scale: 1.06 }), S: F.state(p, hash(sd) * TAU, sd), seed: sd };
    });
    var me = { radius: 60, at: spec.p, blocks: true };
    list.forEach(function (g) { me.radius = Math.max(me.radius, dist(g.p, spec.p) + 14); });
    me.update = function (dt, t) {
      var flags = carried(ctx);
      list.forEach(function (g) {
        var look = null, alert = 0, bd = 95;
        flags.forEach(function (f) { var d = dist(f.pos, g.p); if (d < bd) { bd = d; look = [f.pos[0], f.pos[1] + 3, f.pos[2]]; alert = 1; } });
        if (!look) { var who = nearest(ctx, g.p, 34); if (who) { look = [who.pos[0], who.pos[1] + 3, who.pos[2]]; alert = 0.6; } }
        var slot = Math.floor(t / 13 + hash(g.seed)), graze = !look && hash(slot * 1.9 + g.seed) < 0.55 ? 1 : 0;
        var face = look && alert === 1 ? Math.atan2(look[0] - g.p[0], look[2] - g.p[2]) : hash(slot * 0.31 + g.seed) * TAU;
        F.drive(g.A, g.S, g.p, dt, t, { graze: graze, look: look, alert: alert, face: face });
        if (look && hash(Math.floor(t / 5) + g.seed) < 0.3) say(me, ctx, 'fa_baa', g.p, 0.8, 7, 60);
      });
    };
    me.draw = function (pen, t) {
      list.forEach(function (g) { var d = pen.away(g.p); if (d < 250) F.draw(pen, g.A, g.S, t, d < 50 ? 2 : (d < 120 ? 1 : 0)); });
    };
    return me;
  });
  var eagle = function (F, seed, scale) {
    var A = F.bird('crow', seed, { scale: scale });
    A.body = '#5a4230'; A.wing = '#6a4e36'; A.tip = '#3a2a1e'; A.belly = A.breast = '#6a5038'; A.head = '#e8dcc2'; A.beak = '#f0b83a';
    return A;
  };
  Rigs.register('trolls_eagles', function (spec, ctx) {
    var F = global.Fauna, n = spec.n || 2, R = spec.r || 70, list = [];
    if (!F) return null;
    for (var i = 0; i < n; i++) list.push({ A: eagle(F, i + (spec.seed || 0), 4.2), S: {}, i: i });
    var me = { radius: R + 60, at: spec.p, blocks: true };
    me.draw = function (pen, t) {
      list.forEach(function (b) {
        var a = t * (0.13 + b.i * 0.02) + b.i * 2.6 + (spec.seed || 0), r = R * (0.75 + 0.2 * Math.sin(t * 0.11 + b.i));
        F.place(b.A, b.S, [spec.p[0] + Math.cos(a) * r, spec.p[1] + Math.sin(t * 0.17 + b.i * 2) * 14, spec.p[2] + Math.sin(a) * r], t, 'fly',
          { glide: Math.sin(t * 0.31 + b.i * 3) > 0.75 ? 0 : 1 });
        F.draw(pen, b.A, b.S, t, 1);
      });
    };
    return me;
  });
  // the one on the nest does not want company
  Rigs.register('trolls_eagle', function (spec, ctx) {
    var F = global.Fauna;
    if (!F) return null;
    var A = eagle(F, spec.seed || 1, 2.2), S = {}, me = { radius: 16, at: spec.p, blocks: true, up: 0 };
    me.update = function (dt, t) {
      var who = nearest(ctx, spec.p, 15);
      me.up = approach(me.up, who ? 1 : 0, 5, dt);
      me.who = who ? who.pos : null;
      if (who) say(me, ctx, 'fa_caw', spec.p, 1, 3, 60);
    };
    me.draw = function (pen, t) {
      if (pen.away(spec.p) > 210) return;
      var yaw = me.who ? Math.atan2(me.who[0] - spec.p[0], me.who[2] - spec.p[2]) : (spec.seed || 0) + Math.sin(t * 0.2) * 0.6;
      F.place(A, S, spec.p, t, 'stand', { yaw: yaw, look: me.who ? 0 : Math.sin(Math.floor(t / 2.3) * 2.1) * 0.9, spread: me.up * 0.9 });
      F.draw(pen, A, S, t);
    };
    return me;
  });
  /* Puffins, in dinner jackets, on the knuckles.  Come close and they are
     off round the fist and back. */
  Rigs.register('trolls_puffins', function (spec, ctx) {
    var list = (spec.points || []).map(function (p, i) { return { p: p, up: -100, sd: i * 3.7 + (spec.seed || 0), yaw: hash(i * 2.2) * TAU }; });
    var me = { radius: 60, at: spec.p, blocks: true };
    me.update = function (dt, t) {
      list.forEach(function (b) {
        if (t - b.up < 9) return;
        var who = nearest(ctx, b.p, 11);
        if (who) { b.up = t + hash(b.sd) * 0.3; b.a0 = Math.atan2(b.p[2] - who.pos[2], b.p[0] - who.pos[0]); say(me, ctx, 'fa_flap', b.p, 1, 0.8, 60); say(me, ctx, 'br_trolls_puffin', b.p, 1, 5, 60); }
      });
    };
    me.draw = function (pen, t) {
      list.forEach(function (b) {
        if (pen.away(b.p) > 240) return;
        var age = t - b.up, fly = age >= 0 && age < 8, at = b.p, yaw = b.yaw + Math.sin(Math.floor(t / 2.6 + b.sd) * 1.9) * 0.8, tilt = 0, flap = 0;
        if (fly) {
          var u = age / 8, a = b.a0 + u * TAU, r = Math.sin(u * Math.PI) * 26, q = [b.p[0] + Math.cos(a) * r, b.p[1] + Math.sin(u * Math.PI) * 10, b.p[2] + Math.sin(a) * r];
          yaw = Math.atan2(-Math.sin(a) + Math.cos(a) * 0.4 * Math.cos(u * Math.PI), Math.cos(a) + Math.sin(a) * 0.4 * Math.cos(u * Math.PI)); tilt = 1.15; flap = Math.sin(t * 34 + b.sd) * 0.8; at = q;
        }
        var f = child(frame(at, yaw, 1.5), [0, fly ? 0.6 : 0.42, 0], tilt, 0, fly ? 0 : Math.sin(t * 2.3 + b.sd) * 0.05);
        bx(pen, f, [0, 0.75, 0], [1.0, 1.5, 1.05], '#1c1c24'); bx(pen, f, [0, 0.66, 0.2], [0.82, 1.24, 0.72], '#f6f4ee');
        var h = child(f, [0, 1.72, 0.08], -tilt + Math.sin(t * 1.3 + b.sd) * 0.08, Math.sin(Math.floor(t * 0.7 + b.sd) * 2.7) * 0.6, 0);
        bx(pen, h, [0, 0, 0], [0.8, 0.72, 0.82], '#f4f2ec'); bx(pen, h, [0, 0.2, -0.05], [0.84, 0.4, 0.84], '#1c1c24');
        bx(pen, h, [0, -0.06, 0.52], [0.26, 0.6, 0.3], '#4a5a74'); bx(pen, h, [0, -0.06, 0.74], [0.22, 0.48, 0.24], '#ffc23a'); bx(pen, h, [0, -0.08, 0.94], [0.18, 0.36, 0.24], '#ff6a1e');
        for (var s = -1; s <= 1; s += 2) {
          bx(pen, h, [s * 0.41, 0.03, 0.14], [0.04, 0.16, 0.16], '#17131c');
          bx(pen, child(f, [s * 0.5, 1.2, -0.05], 0, 0, s * (fly ? 1.45 + flap : 0.14)), [0, fly ? -0.6 : -0.55, 0], [0.14, fly ? 1.4 : 1.1, 0.72], '#1c1c24');
          if (!fly) bx(pen, f, [s * 0.26, -0.24, 0.16], [0.36, 0.14, 0.56], '#ff6a1e'); else bx(pen, f, [s * 0.24, -0.16, -0.3], [0.2, 0.4, 0.14], '#ff6a1e');
        }
      });
    };
    return me;
  });
  // cod, split and hung up by the tail, turning a little in the wind
  Rigs.register('trolls_cod', function (spec) {
    var racks = spec.racks || [], n = spec.n || 9, me = { radius: 30, at: spec.p, blocks: true };
    me.draw = function (pen, t) {
      if (pen.away(spec.p) > 190) return;
      for (var r = 0; r < racks.length; r++) for (var i = 0; i < n; i++) {
        var q = racks[r], sd = r * 11 + i * 3.3, f = child(frame([q[0] + spec.side * (0.7 + i * 2.15), q[1] + 0.1, q[2]], 0, 1), [0, 0, 0], Math.sin(t * 1.4 + sd) * 0.12, hash(sd) * 0.8 - 0.4 + Math.sin(t * 0.6 + sd) * 0.2, 0);
        var c = i % 3 ? '#d8cca8' : '#c8b88e';
        bx(pen, f, [0, -0.35, 0], [0.9, 0.7, 0.12], '#b8a880'); bx(pen, f, [0, -1.5, 0], [0.8, 1.8, 0.3], c); bx(pen, f, [0, -2.5, 0.02], [0.5, 0.5, 0.24], '#b8a880');
      }
    };
    return me;
  });
  Rigs.register('trolls_butterflies', function (spec) {
    var n = spec.n || 7, R = spec.r || 20, seed = spec.seed || 0, C = ['#ffd23a', '#ffffff', '#ff8a3a', '#7ab8ff'], me = { radius: R + 14, at: spec.p, blocks: true };
    me.draw = function (pen, t) {
      if (pen.away(spec.p) > 130) return;
      for (var i = 0; i < n; i++) {
        var x = spec.p[0] + wander(t * 0.17 + i * 5, i + seed) * R * 1.5, z = spec.p[2] + wander(t * 0.15 + i * 3, i + seed + 9) * R * 1.5, y = spec.p[1] + 3.6 + wander(t * 0.8, i) * 1.8;
        var f = frame([x, y, z], t * 0.6 + i * 2, 1), w = Math.sin(t * 13 + i) * 0.9;
        for (var s = -1; s <= 1; s += 2) bx(pen, child(f, [0, 0, 0], 0, 0, s * w), [s * 0.34, 0, 0], [0.62, 0.05, 0.66], C[i % 4]);
        bx(pen, f, [0, 0, 0], [0.1, 0.12, 0.7], '#2a2420');
      }
    };
    return me;
  });
  // a mouse in the pocket, and its own small hoard
  Rigs.register('trolls_mouse', function (spec, ctx) {
    var me = { radius: 14, at: spec.p, blocks: true, hide: 0 }, S = spec.side;
    me.update = function (dt) {
      var who = nearest(ctx, spec.p, 11);
      if (who && me.hide < 0.2) say(me, ctx, 'br_trolls_squeak', spec.p, 1, 3, 40);
      me.hide = approach(me.hide, who ? 1 : 0, who ? 7 : 1, dt);
    };
    me.draw = function (pen, t) {
      if (pen.away(spec.p) > 90) return;
      var u = (t * 0.09) % 1, run = u < 0.4 ? smooth(u / 0.4) : (u < 0.6 ? 1 : 1 - smooth((u - 0.6) / 0.4)), back = u > 0.6;
      var x = lerp(6.5, -3.5, lerp(run, 0, me.hide)), at = [spec.p[0] + S * x, spec.p[1] + 0.1, spec.p[2] - 0.6 + Math.sin(x) * 0.6], sit = u > 0.42 && u < 0.58 && me.hide < 0.4 ? 1 : 0;
      var f = child(frame(at, (back ? 1 : -1) * S * Math.PI / 2 + (me.hide > 0.4 ? Math.PI : 0), 1.1), [0, 0.5, 0], -sit * 0.9, 0, 0);
      bx(pen, f, [0, 0, 0], [0.8, 0.76, 1.3], '#a89a90', { dec: 'fa_hair', dw: 1 });
      var h = child(f, [0, 0.18, 0.86], sit * 0.8 + Math.sin(t * 6) * 0.05, Math.sin(t * 1.1) * 0.3, 0);
      bx(pen, h, [0, 0, 0], [0.62, 0.58, 0.62], '#a89a90'); bx(pen, h, [0, -0.06, 0.42], [0.3, 0.26, 0.34], '#c8b8ac'); bx(pen, h, [0, 0, 0.62], [0.12, 0.12, 0.1], '#ff8a9a');
      for (var s = -1; s <= 1; s += 2) { bx(pen, h, [s * 0.32, 0.38, -0.1], [0.42, 0.42, 0.08], '#e0b8b0'); bx(pen, h, [s * 0.2, 0.1, 0.32], [0.1, 0.12, 0.06], '#17131c'); bx(pen, f, [s * 0.26, -0.4, 0.4 + Math.sin(t * 18 + s) * 0.14 * (1 - sit)], [0.18, 0.24, 0.26], '#e0b8b0'); }
      var tail = f;
      for (var k = 0; k < 4; k++) { tail = child(tail, [0, 0, k ? -0.5 : -0.62], 0.12, Math.sin(t * 2.4 + k) * 0.3, 0); bx(pen, tail, [0, 0, -0.26], [0.12, 0.12, 0.56], '#e0b8b0'); }
      if (sit) bx(pen, f, [0, 0.15, 0.95], [0.7, 0.7, 0.14], '#f2c23a', { m: 'metal' });
    };
    return me;
  });
  /* Something long, out past the islands. */
  Rigs.register('trolls_serpent', function (spec) {
    var R = spec.r || 80, me = { radius: R + 60, at: spec.p, blocks: true };
    me.draw = function (pen, t) {
      var a0 = t * 0.045, C = '#2f7a6a', D = '#246052';
      var where = function (d) { var a = a0 - d / R; return [spec.p[0] + Math.sin(a) * R * 0.8, spec.p[2] + Math.sin(a * 2) * R * 0.35, a]; };
      for (var i = 0; i < 34; i++) {
        var w = where(16 + i * 4.2), h = Math.sin(i * 0.95 - t * 1.1) * 7 - 1.6 - i * 0.05, w2 = where(16 + i * 4.2 - 1), s = 5.4 - i * 0.1;
        if (h < -5) continue;
        var f = frame([w[0], spec.p[1] + h, w[1]], Math.atan2(w2[0] - w[0], w2[1] - w[1]), 1);
        bx(pen, f, [0, 0, 0], [s, s, 5.6], i % 2 ? C : D); bx(pen, f, [0, s * 0.62, 0], [0.7, s * 0.5, 2.6], '#d8a83a');
      }
      var rear = smooth((Math.sin(t * 0.21) + 0.35) * 1.4), hp = where(0), hq = where(-1), yaw = Math.atan2(hq[0] - hp[0], hq[1] - hp[1]);
      for (var k = 0; k < 6; k++) bx(pen, frame([hp[0] - Math.sin(yaw) * (10 - k * 2), spec.p[1] - 5 + k * 3.6 * rear, hp[1] - Math.cos(yaw) * (10 - k * 2)], yaw, 1), [0, 0, 0], [5, 5.2, 5], k % 2 ? C : D);
      var H = child(frame([hp[0], spec.p[1] - 4 + 21 * rear, hp[1]], yaw, 1.3), [0, 0, 0], 0.1 + Math.sin(t * 0.7) * 0.1, Math.sin(t * 0.4) * 0.6, 0);
      bx(pen, H, [0, 0, 2], [4.6, 4, 7], C); bx(pen, H, [0, -0.6, 6.4], [3.4, 2.4, 3.4], D); bx(pen, H, [0, -2.4 - Math.max(0, Math.sin(t * 0.7)) * 1.2, 5], [3, 0.9, 5], D);
      for (var s2 = -1; s2 <= 1; s2 += 2) { bx(pen, H, [s2 * 1.9, 1.6, 3], [1, 1.2, 1.2], '#ffe04a', { m: 'neon' }); bx(pen, child(H, [s2 * 1.6, 2, -0.6], -0.6, 0, s2 * 0.5), [0, 1.4, 0], [0.6, 3, 0.6], '#e8dcb8'); }
      for (k = 0; k < 5; k++) bx(pen, H, [0, 2.6 - k * 0.5, -1.4 - k * 1.2], [0.5, 2.2, 1], '#d8a83a');
    };
    return me;
  });
  /* The nokk: a white horse that is not one, in the pool under the falls.
     Two lights in the water; if nobody is near it comes up to look. */
  Rigs.register('trolls_nokk', function (spec, ctx) {
    var me = { radius: 40, at: spec.p, blocks: true, up: 0, look: 0 };
    me.update = function (dt, t) {
      var who = nearest(ctx, spec.p, 90), d = who ? dist(who.pos, spec.p) : 1e9;
      var want = d < 24 ? 0 : (Math.sin(t * 0.19) > -0.25 ? 1 : 0.2);
      if (d < 24 && me.up > 0.6) say(me, ctx, 'br_trolls_neigh', spec.p, 1, 6, 60);
      me.up = approach(me.up, want, d < 24 ? 3 : 0.8, dt);
      me.look = approach(me.look, who ? Math.atan2(who.pos[0] - spec.p[0], who.pos[2] - spec.p[2]) : Math.sin(t * 0.1) * 1.4, 1.6, dt);
    };
    me.draw = function (pen, t) {
      if (pen.away(spec.p) > 330) return;
      var y = spec.p[1] - 6.4 + me.up * 6.6, f = child(frame([spec.p[0], y, spec.p[2]], me.look, 1.25), [0, 0, 0], 0, 0, Math.sin(t * 0.8) * 0.05);
      var W = '#e8f2f4', M = '#a8d8d0';
      bx(pen, child(f, [0, 1, -1.4], 0.5, 0, 0), [0, 1.8, 0], [1.7, 5.4, 2.2], W);
      var h = child(f, [0, 5.2, 0.3], 0.35 + Math.sin(t * 0.9) * 0.06, Math.sin(t * 0.5) * 0.2, 0);
      bx(pen, h, [0, 0, 0.4], [1.5, 1.6, 2.2], W); bx(pen, h, [0, -0.3, 2.0], [1.1, 1.1, 1.7], W); bx(pen, h, [0, -0.36, 2.9], [1.0, 0.9, 0.4], '#b8c8cc');
      for (var s = -1; s <= 1; s += 2) {
        bx(pen, h, [s * 0.5, 1.2, -0.3], [0.34, 0.9, 0.4], W);
        bx(pen, h, [s * 0.77, 0.24, 0.8], [0.1, 0.5, 0.56], '#7af8e0', { m: 'neon' });
        bx(pen, frame([spec.p[0] + s * 0.9, spec.p[1] + 0.1, spec.p[2]], me.look, 1), [0, 0, 1], [0.7, 0.08, 0.7], '#7af8e0', { m: 'neon', a: 0.8 * (1 - me.up) + 0.02 });
      }
      for (var k = 0; k < 7; k++) bx(pen, child(f, [0, 5.6 - k * 0.9, -0.9 - k * 0.22], 0.2, 0, Math.sin(t * 1.6 + k) * 0.2), [k % 2 ? 0.5 : -0.5, -0.8, -0.3], [0.7, 2.2, 0.5], M);
      for (k = 0; k < 3; k++) { var u = (t * 0.3 + k / 3) % 1; pen.part(frame([spec.p[0], spec.p[1] + 0.06, spec.p[2]], 0, 1), 'cyl', [0, 0, 0], [4 + u * 13, 0.05, 4 + u * 13], '#e8fbff', { a: 0.26 * (1 - u) }); }
    };
    return me;
  });

  // ------------------------------------------------------ the small trolls
  /* A stallkeeper: a troll of the small sort, two thirds nose.  They track
     whoever is nearest along the counter and do not blink enough. */
  Rigs.register('trolls_keeper', function (spec, ctx) {
    var sd = spec.seed || 0, me = { radius: 12, at: spec.p, blocks: true, look: 0, wave: 0 };
    var skin = ['#8aa878', '#9a90a8', '#b09078', '#7a9aa0'][Math.floor(hash(sd * 2.3) * 4)], dark = ['#74906a', '#847a94', '#98785f', '#66868c'][Math.floor(hash(sd * 2.3) * 4)];
    var coat = ['#8a3a5a', '#3a5a8a', '#5a7a3a', '#8a6a2a', '#6a3a8a'][Math.floor(hash(sd * 5.1) * 5)], hair = ['#e8e0d0', '#c84a2a', '#3a2a22', '#d8a83a'][Math.floor(hash(sd * 7.7) * 4)];
    me.update = function (dt, t) {
      var who = nearest(ctx, spec.p, 26), want = 0;
      if (who) { want = Math.atan2(who.pos[0] - spec.p[0], who.pos[2] - spec.p[2]) - (spec.yaw || 0); while (want > Math.PI) want -= TAU; while (want < -Math.PI) want += TAU; want = clamp(want, -1.2, 1.2); }
      me.look = approach(me.look, want || Math.sin(t * 0.35 + sd) * 0.6, 4, dt);
      me.wave = approach(me.wave, who && dist(who.pos, spec.p) < 13 ? 1 : 0, 5, dt);
    };
    me.draw = function (pen, t) {
      if (pen.away(spec.p) > 170) return;
      var f = frame(spec.p, spec.yaw || 0, 1.12), breathe = Math.sin(t * 1.5 + sd) * 0.06;
      bx(pen, f, [0, 1.5, 0], [2.9, 3.0, 2.0], coat, { dec: 'trolls_knit', dw: 1 }); bx(pen, f, [0, 3.3 + breathe, 0.1], [3.4, 1.4, 2.3], coat, { dec: 'trolls_knit', dw: 1 });
      var h = child(f, [0, 4.4 + breathe, 0.7], 0.12 + Math.sin(t * 0.9 + sd) * 0.06, me.look, Math.sin(t * 0.6 + sd) * 0.08);
      bx(pen, h, [0, 0.4, 0], [2.3, 1.9, 1.9], skin); bx(pen, h, [0, -0.5, 0.2], [2.0, 0.9, 1.7], dark);
      bx(pen, h, [0, 0.45, 1.3], [0.7, 0.8, 1.2], dark); bx(pen, h, [0, 0.12, 2.0], [0.95, 0.95, 0.9], '#c08a86');
      bx(pen, h, [0, -0.55, 1.08], [1.3, 0.18, 0.1], '#3a2a2a'); bx(pen, h, [0.42, -0.36, 1.1], [0.24, 0.34, 0.14], '#f4ecd0');
      var blink = hash(Math.floor(t * 0.6 + sd)) < 0.1;
      for (var s = -1; s <= 1; s += 2) {
        bx(pen, h, [s * 0.66, 0.62, 0.96], [0.5, blink ? 0.1 : 0.46, 0.12], '#ffe04a', { m: 'neon' }); if (!blink) bx(pen, h, [s * 0.62, 0.6, 1.03], [0.18, 0.24, 0.08], '#17131c');
        bx(pen, h, [s * 0.66, 0.98, 0.94], [0.7, 0.2, 0.24], hair, { rz: -s * 0.2 });
        bx(pen, child(h, [s * 1.15, 0.5, -0.1], 0, 0, s * (0.25 + Math.sin(t * 1.9 + sd + s) * 0.08)), [s * 0.6, 0, 0], [1.2, 0.9, 0.24], skin);
      }
      if (spec.hat === 0) { bx(pen, h, [0, 1.6, -0.1], [2.5, 0.7, 2.1], '#d8302a'); bx(pen, h, [0.3, 2.3, -0.4], [1.6, 0.9, 1.4], '#d8302a'); bx(pen, h, [0.9, 2.9, -0.8], [0.8, 0.8, 0.8], '#f2ead8'); }
      else if (spec.hat === 1) { bx(pen, h, [0, 1.5, 0], [3.2, 0.3, 2.8], '#5a3a2a'); bx(pen, h, [0, 2.1, -0.1], [1.8, 1.1, 1.6], '#6a4632'); bx(pen, h, [0.9, 2.6, 0.2], [0.2, 1.8, 0.4], '#e8483a', { rz: -0.4 }); }
      else { bx(pen, h, [0, 1.5, -0.3], [2.4, 0.7, 1.7], hair, { dec: 'trolls_hair', dw: 1 }); for (var k = -1; k <= 1; k++) bx(pen, child(h, [k * 0.6, 1.8, -0.3], Math.sin(t * 2 + k) * 0.08, 0, -k * 0.3), [0, 0.6, 0], [0.4, 1.3, 0.4], hair); }
      for (s = -1; s <= 1; s += 2) {
        var up = s > 0 ? me.wave : 0, arm = child(f, [s * 1.75, 3.4, 0.3], lerp(-1.25, -2.7 + Math.sin(t * 7) * 0.2, up), 0, s * (0.12 + up * 0.3 + (up ? Math.sin(t * 7) * 0.25 : 0)));
        bx(pen, arm, [0, -1.0, 0], [0.8, 2.2, 0.85], coat); bx(pen, arm, [0, -2.3, 0], [0.75, 0.7, 0.8], skin);
      }
    };
    return me;
  });
  /* The young one, asleep under the hall since the night it happened. */
  Rigs.register('trolls_snore', function (spec, ctx) {
    var me = { radius: 34, at: spec.p, stirAt: -100 }, X = spec.p[0], Y = spec.p[1], Z = spec.p[2] - 4;
    me.event = function (kind) { if (kind === 'flag_capture') { me.stirAt = Rigs.clock(); } };
    me.update = function (dt, t) { if ((t % 5.6) < 0.2) say(me, ctx, 'br_trolls_snore', spec.p, 1.6, 4.5, 52); };
    me.draw = function (pen, t) {
      if (pen.away(spec.p) > 200) return;
      var u = (t % 5.6) / 5.6, b = u < 0.4 ? smooth(u / 0.4) : 1 - smooth((u - 0.4) / 0.6), stir = t - me.stirAt < 5, O = function (x, y, z) { return frame([X + x, Y + y, Z + z], 0, 1); };
      bx(pen, O(0, 7.5 + b * 0.55, 2.3), [0, 0, 0], [9.6, 0.7 + b * 1.1, 7.6], '#9a5aaa', { dec: 'trolls_star', dw: 1 });
      bx(pen, O(0, 8.1 + b * 1.1, 2.3), [0, 0, 0], [6.6, 0.6 + b * 0.8, 5.0], '#8a4a9a', { dec: 'trolls_star', dw: 1 });
      // the bubble, and where it goes
      var grow = u < 0.4 ? 0.4 : (u < 0.93 ? 0.4 + smooth((u - 0.4) / 0.53) * 2.2 : 0);
      if (grow > 0) pen.part(O(0.7, 12.4 + grow * 0.5, 11.6), 'sph', [0, 0, 0], [grow, grow, grow], '#d8f4ff', { a: 0.5, m: 'glass' });
      for (var k = 0; k < 3; k++) {
        var p = (t * 0.13 + k / 3) % 1, q = frame([X + 2 + Math.sin(t * 0.8 + k) * 0.8 + p * 3, Y + 11 + p * 6.4, Z + 11], Math.PI, 0.7 + p * 0.9), o = { a: 0.85 * (1 - p) };
        bx(pen, q, [0, 0.5, 0], [1.1, 0.22, 0.2], '#e8f0ff', o); bx(pen, q, [0, -0.5, 0], [1.1, 0.22, 0.2], '#e8f0ff', o); bx(pen, q, [0, 0, 0], [1.25, 0.22, 0.2], '#e8f0ff', { a: 0.85 * (1 - p), rz: -0.75 });
      }
      for (var s = -1; s <= 1; s += 2) {
        if (stir) { bx(pen, O(s * 2.8, 10.3, 11.9), [0, 0, 0], [1.9, 0.3, 1.0], '#fff2c8'); bx(pen, O(s * 2.8 + Math.sin(t * 3) * 0.3, 10.5, 11.9), [0, 0, 0], [0.6, 0.14, 0.6], '#17131c'); }
        if (Math.sin(t * 0.9) > 0.6) bx(pen, O(s * 2.4, 8.6 + Math.sin(t * 9) * 0.12, -11.6), [0, 0, 0], [1.0, 0.7, 1.1], '#7a9a7a');
      }
    };
    return me;
  });
  /* The toll troll, under its bridge, and three goats of three sizes
     talking it over at the end. */
  Rigs.register('trolls_toll', function (spec, ctx) {
    var F = global.Fauna, me = { radius: 40, at: spec.p, blocks: true, out: 0 };
    var goats = F ? (spec.goats || []).map(function (p, i) { var sd = 31 + i * 5; return { p: p, A: F.quad('goat', sd, { horns: true, scale: [0.62, 0.95, 1.5][i], coat: ['#f2ede4', '#c8a87a', '#8a6a4a'][i] }), S: F.state(p, 0, sd) }; }) : [];
    me.update = function (dt, t) {
      var who = nearest(ctx, [spec.p[0], spec.p[1] + 6, spec.p[2]], 17);
      me.out = approach(me.out, who ? 1 : 0, 3, dt); me.who = who ? who.pos : null;
      if (who) say(me, ctx, 'br_trolls_toll', spec.p, 1.2, 7, 50);
      goats.forEach(function (g, i) { F.drive(g.A, g.S, g.p, dt, t, { graze: hash(Math.floor(t / 9) + i) < 0.4 ? 1 : 0, look: me.who || (hash(Math.floor(t / 6) + i) < 0.5 ? [spec.p[0], spec.p[1], spec.p[2]] : null), alert: who ? 0.8 : 0.2, face: spec.p[0] > g.p[0] ? 2.6 : -2.6 }); });
    };
    me.draw = function (pen, t) {
      if (pen.away(spec.p) > 190) return;
      goats.forEach(function (g) { F.draw(pen, g.A, g.S, t, F.lod(pen, g.p)); });
      for (var e = -1; e <= 1; e += 2) {                      // a face at each side of the arch
        var f = child(frame([spec.p[0] + e * (3.2 + me.out * 1.6), spec.p[1] - 1.4 + Math.sin(t * 0.8) * 0.15, spec.p[2] + 0.6], e * Math.PI / 2, 1.25), [0, 0, 0], 0, Math.sin(t * 0.6) * 0.2, 0);
        var bl = (t + e) % 5.3 < 0.16;
        bx(pen, f, [0, 0, -0.6], [3.6, 2.8, 2.0], '#5f7a5a'); bx(pen, f, [0, -0.3, 0.9], [1.0, 1.1, 1.6], '#a07a70'); bx(pen, f, [0, 1.5, -0.6], [3.9, 0.7, 2.2], '#3f5a3a', { dec: 'trolls_hair', dw: 1 });
        for (var s = -1; s <= 1; s += 2) { bx(pen, f, [s * 1.0, 0.5, 0.46], [0.8, bl ? 0.12 : 0.72, 0.14], '#ffe04a', { m: 'neon' }); if (!bl) bx(pen, f, [s * 0.94, 0.48, 0.55], [0.26, 0.4, 0.1], '#17131c'); bx(pen, f, [s * 2.2, 0.3, -0.7], [1.0, 0.8, 0.3], '#5f7a5a', { rz: s * 0.3 }); }
      }
    };
    return me;
  });
  /* The little people of Lower Little, about their business; stand too
     close and there is nobody there but toadstools. */
  Rigs.register('trolls_gnomes', function (spec, ctx) {
    var n = spec.n || 6, L = spec.len || 24, sd = spec.seed || 0, me = { radius: 26, at: spec.p, shy: 0 }, M = global.Mannequin;
    me.update = function (dt, t) { var who = nearest(ctx, spec.p, 21); me.shy = approach(me.shy, who && dist(who.pos, spec.p) < 15 ? 1 : 0, who ? 5 : 1.2, dt); };
    me.draw = function (pen, t) {
      if (!M || pen.away(spec.p) > 120) return;
      for (var i = 0; i < n; i++) {
        var v = 1.1 + hash(i * 3.1) * 0.8, per = L * 2 / v, u = ((t + hash(i * 5.7 + sd) * per) % per) * v, back = u > L, x = back ? 2 * L - u : u;
        var at = [spec.p[0] - L / 2 + x, spec.p[1] - me.shy * 2.4, spec.p[2] + (i % 3) * 1.3 - 1.4 + Math.sin(x * 0.7 + i) * 0.4], c = ['#d8302a', '#2a7ad8', '#3aa84a', '#e8a82a'][i % 4];
        if (me.shy > 0.05) { bx(pen, frame([at[0], spec.p[1], at[2]], 0, 1), [0, 0.5 * me.shy, 0], [0.3, me.shy, 0.3], '#f2ead8'); bx(pen, frame([at[0], spec.p[1], at[2]], 0, 1), [0, 1.0 * me.shy, 0], [1.1 * me.shy, 0.4, 1.1 * me.shy], c); }
        if (me.shy > 0.9) continue;
        (function (c, i) {
          var o = M.merge(M.walk(x / 1.15 * TAU / 1.0, 0.55), { t: t, scale: 0.34,
            hat: function (p2, top) { for (var k = 0; k < 4; k++) bx(p2, top, [0, 0.05 + k * 0.75, -k * 0.12], [1.9 - k * 0.45, 0.85, 1.85 - k * 0.45], c); },
            kit: [function (p2, B, fr) { bx(p2, fr.head, [0, 0.1, 0.72], [1.1, 1.0, 0.3], '#f4f0e6'); bx(p2, fr.head, [0, -0.5, 0.74], [0.7, 0.5, 0.24], '#f4f0e6'); }] });
          if (i % 3 === 0) { o.aimL = [0.6, 1.5, 1.2]; o.aimR = [-0.6, 1.5, 1.2]; o.hold = function (p2, h) { bx(p2, h, [0.6, 0.5, 0.3], [2.2, 1.5, 1.5], '#a9793f', { dec: 'trolls_plank', dw: 1 }); }; }
          person(pen, frame(at, back ? -Math.PI / 2 : Math.PI / 2, 1), o, pen.away(at) < 45);
        })(c, i);
      }
    };
    return me;
  });

  // ----------------------------------------------- the rope, and the score
  /* How far one side is ahead, from what a capture tells: red pulls toward
     -x.  (A new round starts level.) */
  var leadOf = function (me) {
    me.lead = 0; me.shown = 0; me.at0 = -100;
    me.event = function (kind, msg) {
      if (kind === 'flag_capture' && msg && msg.score) { me.lead = (msg.score.red || 0) - (msg.score.blue || 0); me.at0 = Rigs.clock(); }
      if (kind === 'round_start') me.lead = 0;
      if (me.heard) me.heard(kind, msg);
    };
    return me;
  };
  var ropeTop = function (x) { return 44 + 18 * Math.pow(Math.min(1, Math.abs(x) / 88), 1.4); };
  /* The marks on the rope: a ribbon tied round it either side of the hall.
     They give a little toward whoever is winning, and the rope creaks. */
  Rigs.register('trolls_ribbon', function (spec, ctx) {
    var me = leadOf({ radius: 80, at: [spec.side * 46, 46, spec.p[2]] });
    me.heard = function (kind) { if (kind === 'flag_take' || kind === 'flag_capture') if (ctx.sound) ctx.sound('br_trolls_creak', [spec.side * 46, 46, spec.p[2]], 2); };
    me.update = function (dt, t) { me.shown = approach(me.shown, clamp(me.lead, -3, 3), 0.9, dt); };
    me.draw = function (pen, t) {
      var x = spec.side * 46 - me.shown * 7, y = ropeTop(x), z = spec.p[2], c = me.lead > 0 ? '#ff5a48' : (me.lead < 0 ? '#58b8ff' : '#fff4d8'), d = me.lead > 0 ? '#c4281c' : (me.lead < 0 ? '#0d69ac' : '#e8c86a');
      bx(pen, frame([x, y + 0.62, z], 0, 1), [0, 0, 0], [2.6, 0.12, 12.1], c);
      for (var s = -1; s <= 1; s += 2) {
        bx(pen, frame([x, y - 3.2, z + s * 8.36], 0, 1), [0, 0, 0], [2.6, 12.4, 0.24], c); bx(pen, frame([x, y + 2.95, z + s * 7.1], 0, 1), [0, 0, 0], [2.6, 0.24, 2.7], c);
        var f = frame([x, y - 9.0, z + s * 8.5], 0, 1);
        for (var k = 0; k < 6; k++) { f = child(f, [0, k ? -2.2 : 0, 0], Math.sin(t * 1.9 - k * 0.7 + s) * 0.13 + s * 0.03, 0, Math.sin(t * 1.3 - k * 0.6) * 0.12); bx(pen, f, [0, -1.1, 0], [2.5, 2.3, 0.16], k % 2 ? d : c); }
      }
    };
    return me;
  });
  /* The tally over each great door: a brass button on a beam, seven
     notches, a shield at each end. */
  Rigs.register('trolls_tally', function (spec) {
    var me = leadOf({ radius: 30, at: spec.p }), s = spec.side;
    me.update = function (dt) { me.shown = approach(me.shown, clamp(me.lead, -3, 3), 1.6, dt); };
    me.draw = function (pen, t) {
      if (pen.away(spec.p) > 420) return;
      var f = frame(spec.p, s > 0 ? 0 : Math.PI, 1), dir = s > 0 ? 1 : -1, hot = t - me.at0 < 6 ? 0.5 + 0.5 * Math.sin(t * 12) : 0;
      bx(pen, f, [0, 0, 0.3], [37, 1.5, 0.5], '#5a4030', { dec: 'trolls_frieze', dw: 1 });
      for (var k = -3; k <= 3; k++) bx(pen, f, [k * 5 * dir, 0, 0.6], [0.5, 2.0, 0.3], k ? '#f4ead0' : '#f2c23a');
      [-1, 1].forEach(function (e) { var red = e < 0; pen.part(f, 'disc', [e * 18.6 * dir, 0, 0.7], [4.4, 4.4, 0.5], red ? '#c4281c' : '#0d69ac'); pen.part(f, 'disc', [e * 18.6 * dir, 0, 1.0], [1.8, 1.8, 0.4], '#f2c23a', { m: 'metal' }); });
      var x = -me.shown * 5 * dir;
      pen.part(f, 'disc', [x, 0, 0.95], [3.7 + hot * 0.6, 3.7 + hot * 0.6, 0.6], '#f2c23a', { m: hot > 0 ? 'neon' : 'metal' });
      for (var a = -1; a <= 1; a += 2) for (var b = -1; b <= 1; b += 2) bx(pen, f, [x + a * 0.5, b * 0.5, 1.28], [0.44, 0.44, 0.1], '#5a3a1a');
    };
    return me;
  });
  // the fire under the knot, which was a compromise
  Rigs.register('trolls_sparks', function (spec, ctx) {
    var me = { radius: 16, at: spec.p, flare: -100 }, C = ['#ffd23a', '#ff8a2a', '#ff5a1e'];
    me.event = function (kind) { if (kind === 'flag_take' || kind === 'flag_capture') me.flare = Rigs.clock(); };
    me.draw = function (pen, t) {
      if (pen.away(spec.p) > 220) return;
      var hot = t - me.flare < 4 ? 1.6 : 1;
      for (var i = 0; i < 7; i++) {
        var h = (1.5 + Math.sin(t * 7 + i * 2.3) * 0.5 + (i === 0 ? 1 : 0)) * hot, a = i * TAU / 6, r = i ? 1.2 : 0;
        bx(pen, frame([spec.p[0] + Math.cos(a) * r, spec.p[1], spec.p[2] + Math.sin(a) * r], a + t * 0.4, 1), [0, h / 2, 0], [0.9 - (i ? 0.15 : 0), h, 0.9], C[i % 3], { m: 'neon', a: 0.9 });
      }
      for (i = 0; i < 9; i++) {
        var u = (t * 0.45 + hash(i * 3.3)) % 1;
        bx(pen, frame([spec.p[0] + Math.sin(t * 1.3 + i * 4) * (0.6 + u * 1.6), spec.p[1] + 1 + u * 7, spec.p[2] + Math.cos(t * 1.1 + i * 3) * (0.6 + u * 1.6)], t * 3 + i, 1), [0, 0, 0], [0.2, 0.2, 0.2], C[i % 2], { m: 'neon', a: 1 - u });
      }
    };
    return me;
  });
  // the tail of the knot, coming apart a thread at a time
  Rigs.register('trolls_threads', function (spec, ctx) {
    var me = { radius: 14, at: spec.p, cut: -100 };
    me.event = function (kind) { if (kind === 'flag_capture') me.cut = Rigs.clock(); };
    me.update = function (dt, t) { if (hash(Math.floor(t / 11)) < 0.5) say(me, ctx, 'br_trolls_creak', [spec.p[0], spec.p[1] + 18, spec.p[2]], 0.8, 10, 34); };
    me.draw = function (pen, t) {
      if (pen.away(spec.p) > 130) return;
      for (var i = 0; i < 12; i++) {
        var a = i * TAU / 12, r = 1.4 + (i % 3) * 0.8, f = frame([spec.p[0] + Math.cos(a) * r, spec.p[1], spec.p[2] + Math.sin(a) * r], a, 1), n = 3 + (i % 2);
        for (var k = 0; k < n; k++) { f = child(f, [0, k ? -1.0 : 0, 0], Math.sin(t * 1.2 + i + k * 0.7) * 0.09, 0, Math.sin(t * 0.9 + i * 2 + k) * 0.09); bx(pen, f, [0, -0.5, 0], [0.24 - k * 0.04, 1.05, 0.24 - k * 0.04], i % 2 ? '#c8a262' : '#e0c088'); }
      }
      var u = t - me.cut;
      if (u >= 0 && u < 2.4) for (i = 0; i < 5; i++) { var y = spec.p[1] - 3 - 9 * u * u * (0.7 + hash(i) * 0.5); if (y > spec.p[1] - 10) bx(pen, frame([spec.p[0] + (i - 2) * 1.1 + Math.sin(u * 5 + i) * 0.5, y, spec.p[2] + Math.cos(i * 2) * 2], u * 4 + i, 1), [0, 0, 0], [0.2, 1.6, 0.2], '#e0c088', { rz: u * 3 + i }); }
    };
    return me;
  });

  // -------------------------------------------------------------- people
  /* The fiddler on the bench, and the man on the other bench who has heard
     it before. */
  Rigs.register('trolls_fiddler', function (spec, ctx) {
    var me = { radius: 9, at: spec.p }, M = global.Mannequin;
    me.update = function (dt, t) { if ((t % 13) < 0.3) say(me, ctx, 'br_trolls_fiddle', spec.p, 1.2, 12, 46); };
    me.draw = function (pen, t) {
      if (!M || pen.away(spec.p) > 170) return;
      var play = (t % 13) < 9, bow = play ? Math.sin(t * 5.2) + Math.sin(t * 8.1) * 0.4 : 0.6, f = frame(spec.p, spec.yaw || 0, 1);
      var o = { t: t, sit: 'chair', seat: 0, hat: 'bowler', hatColour: '#2a3a2a', band: '#c84a3a', kit: [{ k: 'vest', c: '#a8281e' }, 'neckerchief'], tilt: 0.22, nod: 0.12, sway: Math.sin(t * 2.6) * 0.05,
        aimL: [1.25, 1.75, 1.55], aimR: [-0.2 - bow * 0.35, 1.35 + bow * 0.14, 1.2], rk: play ? Math.sin(t * 5.2) * 0.12 : 0 };
      var fr = person(pen, f, o, true);
      if (!fr) return;
      var v = child(fr.trunk, [0.62, 1.72, 0.92], 0.1, 0.85, -0.16);
      bx(pen, v, [0, 0, 0], [0.72, 0.24, 1.3], '#b8642a'); bx(pen, v, [0, 0.02, 0.02], [0.5, 0.26, 0.9], '#8a4a1e'); bx(pen, v, [0, 0.08, 1.1], [0.16, 0.14, 1.2], '#2a1a12'); bx(pen, v, [0, 0.1, 1.8], [0.24, 0.24, 0.3], '#d8b84a');
      var hp = fr.hand.r.p, to = point(v, [bow * 0.3, 0.2, 0.25]);
      pen.rod([hp[0] + (hp[0] - to[0]) * 0.1, hp[1] + 0.05, hp[2] + (hp[2] - to[2]) * 0.1], [to[0] + (to[0] - hp[0]) * 0.7, to[1] + (to[1] - hp[1]) * 0.5, to[2] + (to[2] - hp[2]) * 0.7], 0.08, '#e8d8b0', null, 'box');
      if (play) for (var k = 0; k < 4; k++) { var u = (t * 0.32 + k / 4) % 1, q = frame([spec.p[0] - 1 + Math.sin(t + k * 2) * 1.2, spec.p[1] + 4.6 + u * 4.4, spec.p[2] - 0.8], 0, 0.9); bx(pen, q, [0, 0, 0], [0.42, 0.3, 0.12], '#ffd23a', { a: 1 - u, m: 'neon' }); bx(pen, q, [0.18, 0.45, 0], [0.09, 0.9, 0.1], '#ffd23a', { a: 1 - u, m: 'neon' }); }
    };
    return me;
  });
  Rigs.register('trolls_sleeper', function (spec) {
    var me = { radius: 9, at: spec.p }, M = global.Mannequin;
    me.draw = function (pen, t) {
      if (!M || pen.away(spec.p) > 150) return;
      var b = Math.sin(t * 1.1) * 0.03;
      person(pen, frame(spec.p, spec.yaw || 0, 1), { t: t, sit: 'chair', seat: 0, lean: -0.24 + b, nod: 0.62 + b * 2, tilt: 0.25, hat: 'akubra', hatColour: '#5a4a3a', la: -0.42, ra: -0.42, kit: [{ k: 'scarf', c: '#2c62ac' }] }, true);
    };
    return me;
  });
  Rigs.register('trolls_smith', function (spec, ctx) {
    var me = { radius: 16, at: spec.p, hit: 0 }, M = global.Mannequin;
    var beat = function (t) { var u = t % 6.4; return u < 4.4 ? (u % 1.1) / 1.1 : -1; };
    me.update = function (dt, t) { var u = beat(t); if (u >= 0.46 && u < 0.6 && t - me.hit > 0.5) { me.hit = t; say(me, ctx, 'br_trolls_anvil', spec.p, 0.8, 0.5, 58); } };
    me.draw = function (pen, t) {
      if (!M || pen.away(spec.p) > 230) return;
      var u = beat(t), lift = u < 0 ? 0.15 : (u < 0.36 ? smooth(u / 0.36) : (u < 0.5 ? 1 - smooth((u - 0.36) / 0.14) : 0));
      var f = frame([spec.p[0], spec.p[1], spec.p[2] - 2.9], 0, 1);
      var o = { t: t, hat: 'bandana', hatColour: '#8a2a22', kit: [{ k: 'apron', c: '#5a3a24' }], lean: 0.22 - lift * 0.2, nod: 0.3, aimL: [0.45, 0.6, 2.2], ra: -0.75 - lift * 1.9, rx: 0.12,
        hold: function (p2, h) { bx(p2, h, [0, 0.0, 0.7], [0.16, 0.16, 1.5], '#7a5230', { rx: -0.2 }); bx(p2, h, [0, 0.15, 1.45], [0.5, 0.8, 0.5], '#5a606a', { rx: -0.2, m: 'metal' }); } };
      person(pen, f, o, true);
      bx(pen, frame([spec.p[0] + 0.4, spec.p[1] + 3.72, spec.p[2]], 0.2, 1), [0, 0, 0], [2.2, 0.22, 0.42], '#ff9a3a', { m: 'neon' });
      var age = t - me.hit;
      if (age < 0.5) for (var k = 0; k < 9; k++) { var a = k * 0.7 + hash(k + Math.floor(me.hit * 3)) * 2, v = 5 + hash(k) * 5; bx(pen, frame([spec.p[0] + Math.cos(a) * v * age, spec.p[1] + 3.8 + v * 0.8 * age - 14 * age * age, spec.p[2] + Math.sin(a) * v * age], a, 1), [0, 0, 0], [0.16, 0.16, 0.3], '#ffe08a', { m: 'neon', a: 1 - age * 1.9 }); }
    };
    return me;
  });
  Rigs.register('trolls_angler', function (spec) {
    var sd = spec.seed || 0, me = { radius: 22, at: spec.p }, M = global.Mannequin;
    me.draw = function (pen, t) {
      if (!M || pen.away(spec.p) > 260) return;
      var f = frame(spec.p, spec.yaw || 0, 1), c = (t + sd * 7) % 23, bite = c > 17 && c < 20 ? Math.sin((c - 17) / 3 * Math.PI) : 0;
      var o = M.merge(M.idle(t, sd), { t: t, sit: 'chair', seat: 0, ll: 0, rl: 0, hat: sd % 2 > 0.5 ? 'bucket' : 'beanie', hatColour: sd % 2 > 0.5 ? '#e8c84a' : '#c8402c', kit: [{ k: 'vest', c: '#e8862a' }], aimL: [0.4, 1.1 + bite * 0.5, 1.7], aimR: [-0.35, 0.8 + bite * 0.6, 1.3], lean: -bite * 0.2, bob: 0 });
      var fr = person(pen, f, o, pen.away(spec.p) < 90);
      if (!fr) return;
      var butt = fr.hand.r.p, tip = point(f, [0, 6.6 + bite * 2.4, 7.4 - bite]), fl = point(f, [0.6 + Math.sin(t * 0.3) * 0.8, 0, 11 - bite * 1.4]);
      fl[1] = 1.45 + Math.sin(t * 1.7 + sd) * 0.12 - bite * 0.5 * Math.abs(Math.sin(t * 9));
      pen.rod(butt, tip, 0.14, '#7a5230', null, 'box'); pen.rod(tip, fl, 0.05, '#f4f4f0', null, 'box');
      bx(pen, frame(fl, 0, 1), [0, 0.1, 0], [0.34, 0.5, 0.34], '#ff4a2a'); bx(pen, frame(fl, 0, 1), [0, -0.12, 0], [0.36, 0.24, 0.36], '#ffffff');
      bx(pen, frame(point(f, [1.9, 0, -0.4]), 0.3, 1), [0, 0.7, 0], [1.2, 1.4, 1.2], '#4a6a8a');
    };
    return me;
  });
  // somebody out beyond the net in a rowing boat, getting nowhere much
  Rigs.register('trolls_boatman', function (spec) {
    var sd = spec.seed || 0, me = { radius: 60, at: spec.p }, M = global.Mannequin;
    me.draw = function (pen, t) {
      var a = t * 0.05 + sd, at = [spec.p[0] + Math.cos(a) * 22, 1.2 + Math.sin(t * 1.1) * 0.15, spec.p[2] + Math.sin(a) * 30], yaw = Math.atan2(-Math.sin(a) * 22, Math.cos(a) * 30);
      var f = child(frame(at, yaw, 1.25), [0, 0, 0], Math.sin(t * 0.9) * 0.03, 0, Math.sin(t * 1.2) * 0.05), st = t * 1.6 + sd, pull = Math.sin(st);
      bx(pen, f, [0, 0.5, 0], [3.6, 0.5, 9], '#7a4e2e'); for (var s = -1; s <= 1; s += 2) { bx(pen, f, [s * 1.9, 1.2, 0], [0.4, 1.6, 9.4], '#f4f1e8'); bx(pen, f, [0, 1.2, s * 4.9], [3.2, 1.7, 0.6], '#c8402c'); }
      if (M) person(pen, child(f, [0, 0.8, 0.4], 0, Math.PI, 0), { t: t, sit: 'chair', seat: 0.6, hat: 'beanie', hatColour: '#2c62ac', lean: pull * 0.35, aimL: [1.0, 1.1, 1.5 + pull * 0.7], aimR: [-1.0, 1.1, 1.5 + pull * 0.7] }, false);
      for (s = -1; s <= 1; s += 2) { var o = child(f, [s * 2.0, 2.1, 0], 0, pull * 0.5 * s, -s * (0.36 + Math.cos(st) * 0.14)); bx(pen, o, [s * 2.8, 0, 0], [6.4, 0.2, 0.24], '#c8a06a'); bx(pen, o, [s * 6.2, 0, 0], [1.6, 0.2, 0.8], '#c8a06a'); }
    };
    return me;
  });
  /* The ferry: it crosses, it toots, it waits, it crosses back. */
  Rigs.register('trolls_ferry', function (spec, ctx) {
    var L = 104, T = 34, W = 11, me = { radius: 140, at: spec.p, tooted: -1 }, M = global.Mannequin;
    var plan = function (t) { var P = 2 * (T + W), u = t % P, n = Math.floor(t / P); if (u < T) return { x: lerp(-L / 2, L / 2, smooth(u / T)), v: 1, d: 1, leg: n * 2 }; if (u < T + W) return { x: L / 2, v: 0, d: 1, leg: n * 2 }; u -= T + W; if (u < T) return { x: lerp(L / 2, -L / 2, smooth(u / T)), v: 1, d: -1, leg: n * 2 + 1 }; return { x: -L / 2, v: 0, d: -1, leg: n * 2 + 1 }; };
    me.update = function (dt, t) { var q = plan(t); if (q.v && me.tooted !== q.leg) { me.tooted = q.leg; say(me, ctx, 'br_trolls_horn', [q.x, 8, spec.p[2]], 2, 12, 320); } };
    me.draw = function (pen, t) {
      var q = plan(t), at = [spec.p[0] + q.x, spec.p[1] + Math.sin(t * 0.9) * 0.18, spec.p[2]], f = child(frame(at, Math.PI / 2, 1), [0, 0, 0], Math.sin(t * 0.8) * 0.012, 0, Math.sin(t * 0.6) * 0.02);
      bx(pen, f, [0, 1.2, 0], [9.4, 3.6, 28], '#1e2a3a'); bx(pen, f, [0, 0, 0], [9.6, 1.2, 28.2], '#a8281e'); bx(pen, f, [0, 3.3, 0], [9.8, 0.6, 28.6], '#f4f1e8');
      for (var e = -1; e <= 1; e += 2) { bx(pen, f, [0, 1.4, e * 15], [6.4, 3.2, 2.4], '#1e2a3a'); bx(pen, f, [0, 1.6, e * 16.9], [3.2, 2.8, 1.8], '#1e2a3a'); bx(pen, f, [0, 9.2, e * 4.6], [4.6, 2.8, 3.4], '#f4f1e8'); bx(pen, f, [0, 9.6, e * 6.36], [4.0, 1.2, 0.14], '#ffe08a', { m: 'neon' }); }
      bx(pen, f, [0, 5.6, 0], [7, 4.2, 17], '#f4f1e8'); bx(pen, f, [0, 7.8, 0], [8.6, 0.4, 19], '#c8a06a');
      for (var k = -3; k <= 3; k++) for (e = -1; e <= 1; e += 2) bx(pen, f, [e * 3.56, 5.8, k * 2.3], [0.14, 1.4, 1.3], '#ffe08a', { m: 'neon' });
      bx(pen, f, [0, 11.4, 0], [2.6, 7, 3], '#e8b83a'); bx(pen, f, [0, 14.2, 0], [2.7, 1.5, 3.1], '#1e1e24'); bx(pen, f, [0, 15.2, 0], [1.9, 0.7, 2.3], '#3a3a40');
      for (k = 0; k < 8; k++) { var u = (t * 0.16 + k / 8) % 1, s = 1.6 + u * 6; bx(pen, frame([at[0] - q.d * q.v * u * 16 + Math.sin(k * 3) * u * 2, at[1] + 16 + u * 15, at[2] + Math.cos(k * 2) * u * 2], k + u, 1), [0, 0, 0], [s, s * 0.8, s], '#d8d4dc', { a: 0.55 * (1 - u) }); }
      if (q.v) for (k = 0; k < 5; k++) { u = (t * 0.6 + k / 5) % 1; for (e = -1; e <= 1; e += 2) bx(pen, frame([at[0] - q.d * (14 + u * 18), spec.p[1] + 0.12, at[2] + e * (2 + u * 7)], 0, 1), [0, 0, 0], [5 * (1 - u) + 1, 0.12, 1.2], '#ffffff', { a: 0.7 * (1 - u) }); }
      if (M) for (k = 0; k < 7; k++) { var side = k % 2 ? 1 : -1; person(pen, child(f, [side * 3.4, 8.0, -8 + k * 2.6], 0, side * Math.PI / 2, 0), M.merge(M.idle(t, k), k % 3 === 0 ? M.wave(t + k, -1) : {}, { t: t, hat: ['sunhat', 'cap', 'beanie', 'boater'][k % 4], hatColour: ['#e8d49a', '#c8402c', '#2f8f5a', '#e8d49a'][k % 4] }), false); }
    };
    return me;
  });

  // ------------------------------------------------- things that go round
  Rigs.register('trolls_wheel', function (spec) {
    var R = spec.r || 7, S = spec.side, me = { radius: 20, at: spec.p };
    me.draw = function (pen, t) {
      if (pen.away(spec.p) > 420) return;
      var f = child(frame(spec.p, 0, 1), [0, 0, 0], 0, 0, S * t * 0.55), n = 10, c = TAU / n;
      for (var k = 0; k < n; k++) {
        var g = child(f, [0, 0, 0], 0, 0, k * c);
        if (k < n / 2) for (var e = -1; e <= 1; e += 2) bx(pen, g, [0, 0, e * 1.0], [0.5, R * 1.9, 0.3], '#5a4030');
        bx(pen, g, [0, R - 0.5, 0], [0.4, 2.2, 2.5], '#7a5836'); for (e = -1; e <= 1; e += 2) bx(pen, child(g, [0, 0, 0], 0, 0, c / 2), [0, R * 0.93, e * 1.25], [R * 0.66, 0.6, 0.26], '#6a4a2e');
        if (Math.cos(k * c + S * t * 0.55) < 0.75) continue;
        bx(pen, g, [0, R + 0.1, 0], [1.2, 0.7, 2.2], '#a9dcf0', { a: 0.8 });
      }
      bx(pen, f, [0, 0, 0], [1.8, 1.8, 3.2], '#3e2c22');
      for (k = 0; k < 7; k++) { var u = (t * 1.2 + k / 7) % 1; bx(pen, frame([spec.p[0] + S * (3.4 - u * 1.2), spec.p[1] + 9.2 - u * 3, spec.p[2] + (hash(k) - 0.5) * 1.6], 0, 1), [0, 0, 0], [0.7, 1.5, 0.8], '#d8f2fc', { a: 0.85 }); u = (t * 0.9 + hash(k * 3)) % 1; bx(pen, frame([spec.p[0] + (hash(k * 5) - 0.5) * R * 1.3, spec.p[1] - R * 0.55 - u * 3.4, spec.p[2] + (hash(k * 7) - 0.5) * 2], 0, 1), [0, 0, 0], [0.3, 0.6, 0.3], '#d8f2fc', { a: 0.85 * (1 - u * 0.5) }); }
    };
    return me;
  });
  Rigs.register('trolls_mill', function (spec) {
    var me = { radius: 12, at: spec.p }, w = spec.w || 6;
    me.draw = function (pen, t) {
      if (pen.away(spec.p) > 110) return;
      var f = frame(spec.p, t * 0.9 * spec.side, 1);
      pen.part(f, 'cyl', [0, 0.8, 0], [w * 0.92, 1.4, w * 0.92], '#b8bec8'); bx(pen, f, [0, 1.6, 0], [w * 0.8, 0.12, 0.3], '#8d939f'); bx(pen, f, [0, 1.6, 0], [0.3, 0.12, w * 0.8], '#8d939f');
      bx(pen, f, [0, 4.4, 0], [0.8, 6.4, 0.8], '#5a4030'); pen.part(f, 'cyl', [0, 5.8, 0], [4.4, 0.7, 4.4], '#7a5836');
      for (var k = 0; k < 10; k++) bx(pen, child(f, [0, 5.8, 0], 0, k * TAU / 10, 0), [0, 0, 2.4], [0.5, 0.8, 0.8], '#5a4030');
      for (k = 0; k < 6; k++) { var u = (t * 1.1 + k / 6) % 1, a = k * 1.05; bx(pen, frame([spec.p[0] + Math.cos(a) * w * 0.52, spec.p[1] + 0.1 - u * 1.6, spec.p[2] + Math.sin(a) * w * 0.52], 0, 1), [0, 0, 0], [0.24, 0.24, 0.24], '#f4ecd8', { a: 1 - u }); }
    };
    return me;
  });
  Rigs.register('trolls_vane', function (spec, ctx) {
    var me = { radius: 14, at: spec.p, crow: -100 };
    me.event = function (kind) { if (kind === 'round_start') { me.crow = Rigs.clock(); if (ctx.sound) ctx.sound('fa_crow', spec.p, 2.4); } };
    me.draw = function (pen, t) {
      var up = t - me.crow < 2.2 ? 1 : 0, f = frame(spec.p, Math.sin(t * 0.23) * 0.9 + Math.sin(t * 0.61) * 0.25 + 0.8, 1.35), G = '#f2c23a', o = { m: 'metal' };
      bx(pen, frame(spec.p, 0, 1), [0, 1, 0], [0.4, 3, 0.4], '#3c4048'); bx(pen, f, [0, 2.6, 0], [0.3, 0.3, 6], G, o); bx(pen, f, [0, 2.6, 3.2], [0.3, 1.2, 0.9], G, o);
      bx(pen, f, [0, 4.1, 0], [0.6, 1.8, 2.4], G, o); bx(pen, child(f, [0, 5, 1.1], up * -0.7, 0, 0), [0, 0.7, 0.2], [0.55, 1.6, 0.9], G, o); bx(pen, child(f, [0, 5, 1.1], up * -0.7, 0, 0), [0, 1.2, 0.9], [0.3, 0.3, 0.6], '#e8862a'); bx(pen, child(f, [0, 5, 1.1], up * -0.7, 0, 0), [0, 1.7, 0.2], [0.3, 0.5, 0.8], '#e8302a');
      for (var k = 0; k < 3; k++) bx(pen, child(f, [0, 4.4, -1.0], 0.5 + k * 0.35, 0, 0), [0, 0.8, -0.5], [0.3, 2.2 - k * 0.3, 0.6], k % 2 ? '#d8a42a' : G, o);
    };
    return me;
  });
  Rigs.register('trolls_beam', function (spec) {
    var me = { radius: 150, at: spec.p };
    me.draw = function (pen, t) {
      for (var e = 0; e < 2; e++) {
        var f = child(frame(spec.p, t * 0.5 + e * Math.PI, 1), [0, 0, 0], 0.03, 0, 0);
        for (var k = 0; k < 4; k++) bx(pen, f, [0, 0, 6 + k * 15 + 7.5], [1.8 + k * 2.4, 1.6 + k * 2.0, 15], '#fff0b0', { a: 0.2 - k * 0.042, m: 'neon' });
        bx(pen, f, [0, 0, 2.4], [2.4, 2.8, 0.5], '#ffffff', { m: 'neon' });
      }
    };
    return me;
  });

  // ------------------------------------------------ things that hang
  Rigs.register('trolls_bell', function (spec, ctx) {
    var me = { radius: 26, at: spec.p, from: -100 };
    var ring = function (t) { me.from = t; };
    me.event = function (kind) { if (kind === 'flag_capture' || kind === 'round_start') ring(Rigs.clock()); };
    me.update = function (dt, t) {
      var age = t - me.from;
      if (age < 9 && Math.floor(age / 1.5) !== me.last) { me.last = Math.floor(age / 1.5); if (ctx.sound) ctx.sound('br_trolls_bell', spec.p, 2.2 - age * 0.14); }
      if (age >= 9) { me.last = -1; if ((t + spec.p[0]) % 61 < 0.1) say(me, ctx, 'br_trolls_bell', spec.p, 0.7, 40, 150); }
    };
    me.draw = function (pen, t) {
      var age = t - me.from, sw = age < 11 ? Math.sin(age * TAU / 3) * 0.85 * Math.min(1, (11 - age) / 3) : Math.sin(t * 0.8) * 0.05;
      var f = child(frame(spec.p, 0, spec.s || 1), [0, 0, 0], sw, 0, 0), B = '#d8a43a', o = { m: 'metal' };
      bx(pen, f, [0, -0.3, 0], [3.0, 0.8, 0.9], '#5a4030'); bx(pen, f, [0, -1.2, 0], [1.6, 1.2, 1.6], B, o); bx(pen, f, [0, -2.4, 0], [2.8, 1.6, 2.8], B, o); bx(pen, f, [0, -3.8, 0], [3.4, 1.5, 3.4], B, o); bx(pen, f, [0, -4.8, 0], [4.3, 0.8, 4.3], '#f0c050', o);
      bx(pen, child(f, [0, -2, 0], -sw * 1.5, 0, 0), [0, -1.8, 0], [0.5, 3.6, 0.5], '#3c4048'); bx(pen, child(f, [0, -2, 0], -sw * 1.5, 0, 0), [0, -3.6, 0], [1, 1, 1], '#3c4048');
      if (age < 9) for (var k = 0; k < 2; k++) { var u = ((age * 0.66 + k * 0.5) % 1); pen.part(frame([spec.p[0], spec.p[1] - 3, spec.p[2]], 0, 1), 'torus', [0, 0, 0], [6 + u * 20, 1, 6 + u * 20], '#ffe8a0', { a: 0.5 * (1 - u), m: 'neon' }); }
    };
    return me;
  });
  Rigs.register('trolls_chandelier', function (spec) {
    var D = spec.drop || 8, me = { radius: 14, at: spec.p };
    me.draw = function (pen, t) {
      if (pen.away(spec.p) > 150) return;
      var f = child(frame(spec.p, 0, 1), [0, 0, 0], Math.sin(t * 0.5) * 0.025, 0, Math.sin(t * 0.43) * 0.025);
      bx(pen, f, [0, -D / 2, 0], [0.2, D, 0.2], '#3c4048');
      for (var k = 0; k < 8; k++) { var g = child(f, [0, -D, 0], 0, k * TAU / 8 + t * 0.03, 0); bx(pen, g, [0, 0, 3.2], [2.7, 0.4, 0.4], '#c8962a', { m: 'metal' }); if (k % 2 === 0) bx(pen, g, [0, 0, 1.6], [0.3, 0.3, 3.2], '#c8962a', { m: 'metal' }); bx(pen, g, [0, 0.7, 3.2], [0.44, 1.1, 0.44], '#f8f4e8'); bx(pen, g, [0, 1.6 + Math.sin(t * 9 + k * 2) * 0.05, 3.2], [0.3, 0.7 + Math.sin(t * 11 + k) * 0.12, 0.3], '#ffb03a', { m: 'neon' }); }
    };
    return me;
  });
  // a ship over the nave, to remind Him about the fishermen
  Rigs.register('trolls_votive', function (spec) {
    var me = { radius: 10, at: spec.p };
    me.draw = function (pen, t) {
      if (pen.away(spec.p) > 130) return;
      var f = child(frame(spec.p, Math.PI / 2 + Math.sin(t * 0.21) * 0.5, 1), [0, -4.6, 0], Math.sin(t * 0.7) * 0.05, 0, Math.sin(t * 0.5) * 0.07);
      pen.rod(spec.p, point(f, [0, 3.2, 0]), 0.08, '#3c4048', null, 'box');
      bx(pen, f, [0, 0, 0], [1.2, 0.8, 4], '#7a4e2e'); bx(pen, f, [0, 0.5, 0], [1.4, 0.24, 4.4], '#f2c23a'); bx(pen, f, [0, 0.5, 2.4], [0.5, 1, 0.9], '#7a4e2e'); bx(pen, f, [0, 0.6, -2.3], [0.8, 1.2, 0.8], '#7a4e2e');
      for (var k = -1; k <= 1; k++) { bx(pen, f, [0, 2, k * 1.4], [0.14, 3, 0.14], '#5a4030'); bx(pen, f, [0, 2.2, k * 1.4 + 0.2], [1.9 - Math.abs(k) * 0.3, 1.5, 0.12], '#f8f4e8'); bx(pen, f, [0, 3.4, k * 1.4 + 0.15], [1.3, 0.8, 0.12], '#f8f4e8'); bx(pen, f, [0, 4, k * 1.4 - 0.3], [0.06, 0.4, 0.7], k ? '#0d69ac' : '#c4281c'); }
    };
    return me;
  });
  Rigs.register('trolls_flame', function (spec) {
    var s = spec.s || 1, me = { radius: 8, at: spec.p };
    me.draw = function (pen, t) {
      if (pen.away(spec.p) > 170) return;
      var f = child(frame(spec.p, 0, s), [0, 0, 0], Math.sin(t * 3.1) * 0.06, 0, Math.sin(t * 2.3) * 0.08), k = 1 + Math.sin(t * 9) * 0.08;
      bx(pen, f, [0, 0, 0], [1.0, 1.4 * k, 1.0], '#ff8a2a', { m: 'neon', a: 0.8 }); bx(pen, f, [0, 0.8 * k, 0], [0.7, 1.3 * k, 0.7], '#ffc23a', { m: 'neon', a: 0.85 }); bx(pen, f, [0, 1.7 * k, 0], [0.36, 0.9 * k, 0.36], '#fff2b0', { m: 'neon' });
    };
    return me;
  });
  // the watch: it stopped, but it has not given up trying
  Rigs.register('trolls_watch', function (spec) {
    var me = { radius: 12, at: spec.p }, S = spec.side;
    me.draw = function (pen, t) {
      if (pen.away(spec.p) > 170) return;
      var f = frame([spec.p[0] - S * 0.1, spec.p[1], spec.p[2]], -S * Math.PI / 2, 1), H = function (a, l, w, c, z) { bx(pen, child(f, [0, 0, z], 0, 0, -a), [0, l / 2 - 0.4, 0], [w, l, 0.12], c); };
      H(4.6 / 12 * TAU, 3.4, 0.6, '#2a1a12', 0.5); H(37 / 60 * TAU, 5.0, 0.4, '#2a1a12', 0.62); H(37.4 / 60 * TAU + Math.abs(Math.sin(t * Math.PI)) * 0.09, 5.4, 0.16, '#c8302a', 0.74); bx(pen, f, [0, 0, 0.6], [0.9, 0.9, 0.5], '#c8962a', { m: 'metal' });
      bx(pen, f, [0, 8.2, 0.2], [1.6, 1.6, 0.8], '#c8962a', { m: 'metal' });
      for (var k = 0; k < 9; k++) bx(pen, f, [k * 0.9 + 0.6, 9.4 + Math.sin(k * 0.8 + t * 0.6) * 0.18 - k * k * 0.05, 0.3], [0.7, k % 2 ? 0.3 : 0.7, 0.3], '#d8a83a', { m: 'metal' });
    };
    return me;
  });
  Rigs.register('trolls_hanky', function (spec) {
    var c = spec.team === 'red' ? '#d8402e' : '#2c62ac', me = { radius: 16, at: spec.p };
    me.draw = function (pen, t) {
      if (pen.away(spec.p) > 170) return;
      for (var i = 0; i < 3; i++) { var f = frame([spec.p[0], spec.p[1], spec.p[2] - 4 + i * 4], Math.PI / 2, 1); for (var k = 0; k < 3; k++) { f = child(f, [0, k ? -4 : 0, 0], Math.sin(t * 0.8 - k * 0.8 + i * 0.7) * 0.11, 0, 0); bx(pen, f, [0, -2, 0], [4.04, 4.1, 0.14], c, { dec: 'trolls_spots' }); bx(pen, f, [0, -2, -0.1], [4.04, 4.1, 0.1], c); } }
    };
    return me;
  });
  /* The rune stones round the flag.  Asleep they are only scratches; when
     the flag has gone they light, and the light runs round. */
  Rigs.register('trolls_runes', function (spec, ctx) {
    var pts = spec.points || [], me = { radius: 30, at: spec.p, on: 0 }, c = TEAM_NEON[spec.team];
    var G = [[[0, 0, 0.3, 3], [0.5, 0.7, 1.1, 0.3], [0.5, -0.2, 1.1, 0.3]], [[0, 0, 0.3, 3], [0.5, 1.1, 1, 0.3], [0.9, 0, 0.3, 2]], [[0, 0, 0.3, 3], [-0.5, 0.9, 1, 0.3], [0.5, 0.9, 1, 0.3]], [[-0.4, 0, 0.3, 3], [0.4, 0, 0.3, 3], [0, 0.3, 1, 0.3]], [[0, 0, 0.3, 3], [0.5, 0.5, 1, 0.3], [-0.5, -0.5, 1, 0.3]]];
    me.update = function (dt) { var away = false; (ctx.flagSpots ? ctx.flagSpots() : []).forEach(function (f) { if (f.team === spec.team && f.state !== 'home') away = true; }); me.on = approach(me.on, away ? 1 : 0, 2, dt); };
    me.draw = function (pen, t) {
      if (pen.away(spec.p) > 180) return;
      for (var i = 0; i < pts.length; i++) {
        var f = frame(pts[i], Math.atan2(spec.p[0] - pts[i][0], spec.p[2] - pts[i][2]) > 0 ? Math.PI / 2 : -Math.PI / 2, 0.95), wave = 0.5 + 0.5 * Math.sin(t * 5 - i * TAU / pts.length), k = lerp(0.28 + 0.1 * Math.sin(t * 0.9 + i), 0.45 + 0.55 * wave, me.on);
        G[i % 5].forEach(function (g) { bx(pen, f, [g[0], g[1] + 0.3, 1.42], [g[2], g[3], 0.12], me.on > 0.4 ? '#ffffff' : c, { m: 'neon', a: k }); });
        if (me.on > 0.05) bx(pen, frame([pts[i][0], spec.p[1] + 0.2 + wave * 9 * me.on, pts[i][2]], t + i, 1), [0, 0, 0], [3.6, 0.2, 3.0], c, { m: 'neon', a: 0.5 * me.on * (1 - wave * 0.6) });
      }
    };
    return me;
  });
  Rigs.register('trolls_crane', function (spec) {
    var D = spec.drop || 7, sd = spec.seed || 0, me = { radius: 16, at: spec.p };
    me.draw = function (pen, t) {
      if (pen.away(spec.p) > 330) return;
      var f = child(frame(spec.p, 0, 1), [0, 0, 0], Math.sin(t * 0.7 + sd) * 0.09, 0, Math.sin(t * 0.9 + sd) * 0.07);
      bx(pen, f, [0, -D / 2, 0], [0.16, D, 0.16], '#c8a262'); var g = child(f, [0, -D, 0], 0, Math.sin(t * 0.33) * 0.8, 0);
      bx(pen, g, [0, -0.3, 0], [0.6, 0.6, 0.6], '#3c4048', { m: 'metal' }); bx(pen, g, [0, -2.4, 0], [3.6, 3.0, 3.6], '#7a9a6a', { dec: 'trolls_net', dw: 1, a: 0.5 }); bx(pen, g, [0, -1, 0], [1.8, 1, 1.8], '#7a9a6a', { dec: 'trolls_net', dw: 1, a: 0.6 });
      for (var k = 0; k < 10; k++) bx(pen, child(g, [(hash(k) - 0.5) * 2, -3.4 + (k % 4) * 0.55, (hash(k * 3) - 0.5) * 2], hash(k * 5), k * 2, 0.4), [0, 0, 0], [0.5, 0.36, 1.7], k % 2 ? '#a8bcc8' : '#8aa4b4', { m: 'metal' });
      var u = (t * 0.8 + sd) % 1; bx(pen, frame([spec.p[0], spec.p[1] - D - 4 - u * u * 8, spec.p[2]], 0, 1), [0, 0, 0], [0.2, 0.5, 0.2], '#a9dcf0', { a: 1 - u });
    };
    return me;
  });
  Rigs.register('trolls_pennant', function (spec) {
    var c = TEAM[spec.team], d = TEAM_NEON[spec.team], sd = spec.seed || 0, me = { radius: 12, at: spec.p };
    me.draw = function (pen, t) {
      if (pen.away(spec.p) > 330) return;
      var f = frame(spec.p, 0.9 + Math.sin(t * 0.3 + sd) * 0.3, 1);
      for (var k = 0; k < 5; k++) { f = child(f, [0, 0, k ? 1.3 : 0.2], 0, Math.sin(t * 5 - k * 0.9 + sd) * 0.3, 0); bx(pen, f, [0, -0.9, 0.65], [0.1, 1.9 - k * 0.32, 1.36], k % 2 ? d : c); }
    };
    return me;
  });
  Rigs.register('trolls_scarecrow', function (spec) {
    var me = { radius: 16, at: spec.p }, F = global.Fauna, A = F ? F.bird('crow', 4, { scale: 1.5 }) : null, S = {};
    me.draw = function (pen, t) {
      if (pen.away(spec.p) > 260) return;
      var f = child(frame(spec.p, -spec.side * Math.PI / 2 + 0.3, 1), [0, 0, 0], Math.sin(t * 1.1) * 0.03, 0, Math.sin(t * 0.8) * 0.04), w = Math.sin(t * 3.1) * 0.13;
      bx(pen, f, [0, 3.2, 0], [0.4, 6.4, 0.4], '#7a5836'); bx(pen, f, [0, 5.0, 0], [7.4, 0.36, 0.36], '#7a5836'); bx(pen, f, [0, 4.5, 0], [2.3, 2.6, 1.3], '#3a5a8a', { dec: 'trolls_knit', dw: 1 }); bx(pen, f, [0, 3.0, 0], [2.5, 0.9, 1.4], '#c8a24a', { dec: 'trolls_barley', dw: 1 });
      for (var s = -1; s <= 1; s += 2) { bx(pen, child(f, [s * 1.9, 5.0, 0], 0, 0, 0), [0, -0.3, 0], [1.8, 1.3, 1.1], '#3a5a8a', { dec: 'trolls_knit', dw: 1 }); bx(pen, child(f, [s * 3.1, 5, 0], w, 0, w * s), [0, -0.8, 0], [0.9, 1.6, 0.4], '#c8a24a', { dec: 'trolls_barley', dw: 1 }); }
      bx(pen, f, [0, 6.8, 0], [1.7, 1.7, 1.6], '#e8d8b0'); bx(pen, f, [0.02, 6.5, 0.82], [0.9, 0.16, 0.1], '#5a3a2a'); for (s = -1; s <= 1; s += 2) bx(pen, f, [s * 0.4, 7.0, 0.82], [0.3, 0.3, 0.1], '#2a2420'); bx(pen, f, [0, 7.7, 0], [3.2, 0.24, 3.0], '#d8a83a'); bx(pen, f, [0, 8.2, 0], [1.7, 0.9, 1.6], '#d8a83a');
      if (A) { var p = point(f, [2.7, 5.2, 0]); F.place(A, S, p, t, 'stand', { yaw: Math.sin(Math.floor(t / 3) * 1.7) * 2, look: Math.sin(Math.floor(t / 1.4) * 2.1), peck: hash(Math.floor(t / 1.1)) < 0.2 ? 1 : 0 }); pen.blocks = true; F.draw(pen, A, S, t); pen.blocks = false; }
    };
    return me;
  });
  // the washing: a line of it between two posts, one item much too big
  Rigs.register('trolls_washing', function (spec) {
    var q = spec.q || spec.p, sd = spec.seed || 0, me = { radius: 16, at: [(spec.p[0] + q[0]) / 2, spec.p[1], (spec.p[2] + q[2]) / 2] };
    me.draw = function (pen, t) {
      if (pen.away(me.at) > 260) return;
      var n = 7, yaw = Math.atan2(q[0] - spec.p[0], q[2] - spec.p[2]), P = function (u) { return [lerp(spec.p[0], q[0], u), lerp(spec.p[1], q[1], u) - Math.sin(u * Math.PI) * 1.1, lerp(spec.p[2], q[2], u)]; };
      for (var i = 0; i < 6; i++) pen.rod(P(i / 6), P((i + 1) / 6), 0.1, '#e8dcc0', null, 'box');
      for (i = 0; i < n; i++) {
        var f = child(frame(P((i + 0.7) / (n + 0.4)), yaw + Math.PI / 2, 1), [0, 0, 0], Math.sin(t * 2.1 + i * 0.8 + sd) * 0.22 + 0.12, 0, 0), k = (i + Math.floor(Math.abs(sd) * 3)) % 4, c = ['#f4f1e8', '#c8402c', '#f2c23a', '#2c62ac', '#f4f1e8', '#2f8f5a', '#ff8ab8'][i];
        if (k === 0) { bx(pen, f, [0, -0.9, 0], [1.3, 1.8, 0.16], c); bx(pen, f, [0, -0.35, 0], [2.2, 0.6, 0.18], c); }
        else if (k === 1) { bx(pen, f, [0, -0.3, 0], [1.3, 0.6, 0.18], c); for (var s = -1; s <= 1; s += 2) bx(pen, f, [s * 0.36, -1.5, 0], [0.54, 2.0, 0.17], c); }
        else if (k === 2) { bx(pen, f, [0, -1.1, 0], [1.8, 2.2, 0.14], c, { dec: 'trolls_rose' }); }
        else { for (s = -1; s <= 1; s += 2) { bx(pen, f, [s * 0.4, -0.6, 0], [0.4, 1.2, 0.18], c); bx(pen, f, [s * 0.4 + 0.12, -1.25, 0], [0.64, 0.34, 0.2], c); } }
      }
    };
    return me;
  });
  Rigs.register('trolls_lanterns', function (spec) {
    var q = spec.q || spec.p, n = spec.n || 6, sd = spec.seed || 0, C = ['#ffb84a', '#ff7ad8', '#46e8d0', '#8a9cff', '#c8ff6a'], me = { radius: 26, at: [(spec.p[0] + q[0]) / 2, spec.p[1], (spec.p[2] + q[2]) / 2] };
    me.draw = function (pen, t) {
      if (pen.away(me.at) > 200) return;
      var P = function (u) { return [lerp(spec.p[0], q[0], u) + Math.sin(t * 0.6 + sd) * 0.3 * Math.sin(u * Math.PI), lerp(spec.p[1], q[1], u) - Math.sin(u * Math.PI) * 1.6, lerp(spec.p[2], q[2], u)]; };
      for (var i = 0; i < 8; i++) pen.rod(P(i / 8), P((i + 1) / 8), 0.12, '#3c3448', null, 'box');
      for (i = 0; i < n; i++) { var f = child(frame(P((i + 0.5) / n), 0, 1), [0, 0, 0], Math.sin(t * 1.1 + i + sd) * 0.1, 0, Math.sin(t * 0.9 + i * 2) * 0.1), c = C[(i + Math.floor(sd)) % 5 < 0 ? 0 : Math.abs(i + Math.floor(sd)) % 5]; bx(pen, f, [0, -0.3, 0], [0.7, 0.3, 0.7], '#3c3448'); bx(pen, f, [0, -1.2, 0], [1.3, 1.5, 1.3], c, { m: 'neon' }); bx(pen, f, [0, -1.2, 0], [1.6, 0.9, 1.6], c, { m: 'neon', a: 0.4 }); bx(pen, f, [0, -2.05, 0], [0.7, 0.24, 0.7], '#3c3448'); }
    };
    return me;
  });
  /* The longship's sail: a sock.  It is dry by now, but nobody has come
     for it. */
  Rigs.register('trolls_socksail', function (spec) {
    var C = ['#d8402e', '#f2ead8', '#2f8f5a', '#f2ead8', '#e8a82e', '#f2ead8', '#2c62ac', '#f2ead8'], me = { radius: 40, at: spec.p };
    me.draw = function (pen, t) {
      var g = 0.5 + 0.5 * Math.sin(t * 0.33), N = 9, h = 1.9;
      for (var r = 0; r < N + 4; r++) {
        var foot = r >= N, u = r / (N + 3), y = spec.p[1] - 0.6 - r * h, belly = Math.sin(Math.min(1, u * 1.1) * Math.PI * 0.8) * (2.2 + g * 2.6), cols = foot ? 5 : 3;
        for (var k = 0; k < cols; k++) {
          var x = -4 + k * 4, wv = Math.sin(t * 2.2 + r * 0.45 + k * 0.7) * 0.35 * u, c = C[(r + (foot && k > 3 ? 1 : 0)) % 8];
          if (foot && r === N && k > 2) continue;
          if (foot && k === 4 && r === N + 3) continue;
          var f = frame([spec.p[0] + x, y - h / 2, spec.p[2] + belly * (1 - Math.abs(x + 0.5) * 0.045) + wv], 0, 1);
          bx(pen, f, [0, 0, 0], [4.04, h + 0.06, 0.4], foot && k > 2 ? '#d8402e' : c, { dec: 'trolls_knit', dw: 1 });
        }
      }
      for (r = -1; r <= 1; r++) bx(pen, frame([spec.p[0] + r * 4, spec.p[1] - 0.2, spec.p[2]], 0, 1), [0, 0, 0], [0.6, 1.6, 0.9], '#c8a06a');       // pegs
      pen.rod([spec.p[0] - 5.8, spec.p[1] - 15, spec.p[2] + 2.6 + g * 2], [spec.p[0] - 13, 5.4, spec.p[2] - 6], 0.14, '#c8a262', null, 'box'); pen.rod([spec.p[0] + 13, spec.p[1] - 21, spec.p[2] + 2.4 + g], [spec.p[0] + 13, 5.4, spec.p[2] - 6], 0.14, '#c8a262', null, 'box');
    };
    return me;
  });
  Rigs.register('trolls_pool', function (spec) {
    var w = spec.w || 12, d = spec.d || 10, sd = spec.seed || 0, me = { radius: 14, at: spec.p, blocks: true };
    me.draw = function (pen, t) {
      if (pen.away(spec.p) > 110) return;
      for (var i = 0; i < 6; i++) {
        var a = t * (0.3 + hash(i) * 0.25) * (i % 2 ? 1 : -1) + i * 2 + sd, x = Math.cos(a) * w * (0.2 + 0.05 * i), z = Math.sin(a) * d * (0.2 + 0.05 * i), f = frame([spec.p[0] + x, spec.p[1] + 0.08, spec.p[2] + z], Math.atan2(-Math.sin(a) * (i % 2 ? 1 : -1), Math.cos(a) * (i % 2 ? 1 : -1)), 1);
        bx(pen, f, [0, 0, 0], [0.5, 0.1, 1.3], i % 3 ? '#ffd23a' : '#ff7ad8', { m: 'neon' }); bx(pen, child(f, [0, 0, -0.7], 0, Math.sin(t * 8 + i) * 0.5, 0), [0, 0, -0.3], [0.6, 0.08, 0.6], i % 3 ? '#ffb02a' : '#ff9ae8', { m: 'neon' });
      }
      for (i = 0; i < 3; i++) { var u = (t * 0.25 + i / 3) % 1; bx(pen, frame([spec.p[0] + (hash(i + Math.floor(t * 0.25 + i / 3)) - 0.5) * w * 0.7, spec.p[1] + 0.05, spec.p[2] + (hash(i * 3 + Math.floor(t * 0.25 + i / 3)) - 0.5) * d * 0.7], 0.78, 1), [0, 0, 0], [0.6 + u * 3, 0.05, 0.6 + u * 3], '#d8fff8', { a: 0.4 * (1 - u) }); }
    };
    return me;
  });
  Rigs.register('trolls_drip', function (spec, ctx) {
    var sd = spec.seed || 0, P = 3.1 + hash(sd) * 2, h = spec.p[1] - spec.floor, me = { radius: 14, at: [spec.p[0], spec.floor, spec.p[2]], last: -1 };
    me.update = function (dt, t) { var n = Math.floor((t + sd) / P); if (n !== me.last) { if (me.last >= 0) say(me, ctx, 'br_trolls_drip', me.at, 0.7, 2.5, 26); me.last = n; } };
    me.draw = function (pen, t) {
      if (pen.away(me.at) > 90) return;
      var u = ((t + sd) % P), fall = 0.16 * Math.sqrt(h), at;
      if (u < fall) { at = spec.p[1] - h * (u / fall) * (u / fall); bx(pen, frame([spec.p[0], at, spec.p[2]], 0, 1), [0, 0, 0], [0.2, 0.5, 0.2], '#a8f0ff'); }
      else if (u < fall + 0.7) { var k = (u - fall) / 0.7; bx(pen, frame([spec.p[0], spec.floor + 0.08, spec.p[2]], 0.78, 1), [0, 0, 0], [0.4 + k * 2.6, 0.05, 0.4 + k * 2.6], '#d8fbff', { a: 0.55 * (1 - k) }); for (var i = 0; i < 4; i++) bx(pen, frame([spec.p[0] + Math.cos(i * 1.57) * k * 1.2, spec.floor + Math.sin(k * Math.PI) * 0.9, spec.p[2] + Math.sin(i * 1.57) * k * 1.2], 0, 1), [0, 0, 0], [0.12, 0.16, 0.12], '#a8f0ff'); }
      bx(pen, frame([spec.p[0], spec.p[1] - 0.1, spec.p[2]], 0, 1), [0, 0, 0], [0.24, 0.3 + 0.4 * (u / P), 0.24], '#a8f0ff');
    };
    return me;
  });
  // --------------------------------------------- everybody getting on with it
  /* One rig for the people of the fjord; ``act`` says what they are at.
     Each act gives the pose, and what to draw round it. */
  var WOOD = '#8a6238', WOOL = { red: '#c8402c', blue: '#2c62ac' };
  var ACTS = {
    sweep: function (M, t, me) {
      var s = Math.sin(t * 2.5);
      return { o: { lean: 0.2, twist: s * 0.26, nod: 0.3, hat: 'sunhat', hatColour: '#e8d49a', kit: [{ k: 'apron', c: '#5a7a9a' }], aimL: [0.35 + s * 0.25, 1.5, 1.2], aimR: [-0.3 + s * 0.4, 0.55, 1.4] },
        after: function (pen, f, fr) {
          var foot = point(f, [s * 1.5 - 0.3, 0.3, 2.9]);
          pen.rod(fr.hand.l.p, foot, 0.16, WOOD, null, 'box'); pen.rod(fr.hand.r.p, foot, 0.16, WOOD, null, 'box');
          bx(pen, child(f, [s * 1.5 - 0.3, 0.3, 2.9], 0, s * 0.3, 0), [0, 0, 0], [1.5, 0.7, 0.5], '#d8b85a');
          for (var k = 0; k < 4; k++) { var u = (t * 0.8 + k / 4) % 1; bx(pen, frame(point(f, [s * 1.2 + (k - 1.5) * 0.5, 0.2 + u * 0.7, 3.6 + u]), k, 1), [0, 0, 0], [0.3, 0.3, 0.3], '#c8b89a', { a: 0.5 * (1 - u) }); }
        } };
    },
    sort: function (M, t) {
      var u = (t * 0.45) % 1, over = smooth(u < 0.5 ? u * 2 : 2 - u * 2), lift = Math.sin(over * Math.PI) * 0.8, x = lerp(-0.9, 1.0, over);
      return { o: { lean: 0.34, nod: 0.25, twist: x * 0.3, hat: 'beanie', hatColour: '#2f8f5a', kit: [{ k: 'apron', c: '#e8862a' }], aimR: [x, 0.5 + lift, 1.5], aimL: [x + 0.5, 0.5 + lift, 1.45] },
        after: function (pen, f, fr) { if (u < 0.5) { var q = { p: fr.hand.r.p, r: f.r, s: 1 }; bx(pen, q, [0.3, 0, 0.2], [1.5, 0.5, 0.34], '#9ab0bc', { rz: Math.sin(t * 20) * 0.1 }); bx(pen, q, [1.15, 0, 0.2], [0.3, 0.7, 0.16], '#7a94a4'); } } };
    },
    net: function (M, t) {
      var u = (t * 0.7) % 1, r = Math.sin(u * Math.PI);
      return { o: { sit: 'chair', seat: 1.2, lean: 0.14, nod: 0.42, hat: 'akubra', hatColour: '#3a4a5a', kit: [{ k: 'vest', c: '#e8862a' }], aimL: [0.6, 0.9, 1.1], aimR: [-0.3 - r * 0.9, 0.9 + r * 0.9, 1.2] },
        after: function (pen, f, fr) {
          bx(pen, f, [0, 0.58, -0.1], [1.7, 1.16, 1.5], WOOD);
          bx(pen, f, [0, 1.7, 1.0], [2.8, 0.12, 1.7], '#6a8a6a', { dec: 'trolls_net', a: -1 }); bx(pen, child(f, [0, 0.9, 2.0], 0.24, 0, 0), [0, 0, 0], [3.2, 1.8, 0.12], '#6a8a6a', { dec: 'trolls_net', a: -1 });
          bx(pen, f, [0.4, 0.14, 3.0], [3.6, 0.28, 2.0], '#5a7a5a'); for (var k = 0; k < 4; k++) bx(pen, f, [-1.2 + k * 0.9, 0.5, 3.0 + (k % 2) * 0.7], [0.5, 0.5, 0.5], k % 2 ? '#ff8a2a' : '#f4f1e8');
          pen.rod(fr.hand.r.p, point(f, [0.2, 1.8, 1.2]), 0.05, '#f4f4f0', null, 'box');
        } };
    },
    carry: function (M, t, me) {
      var L = me.spec.run || 9, T = L / 3.4, u = (t / T + me.sd) % 2, go = u < 1 ? u : 2 - u, flip = u < 1;
      return { at: [0, 0, go * L], turn: flip ? 0 : Math.PI, o: M.merge(M.walk(t * 6.4, 0.75), { lean: -0.08, hat: 'beanie', hatColour: '#e8a82e', kit: [{ k: 'vest', c: '#e8862a' }], aimL: [0.8, 0.9, 1.3], aimR: [-0.8, 0.9, 1.3] }),
        after: function (pen, f, fr) { bx(pen, fr.trunk, [0, 1.25, 1.5], [2.2, 1.2, 1.3], '#a9793f', { dec: 'trolls_plank', dw: 1 }); for (var k = 0; k < 3; k++) bx(pen, fr.trunk, [-0.6 + k * 0.6, 2.0, 1.5], [0.34, 0.5, 1.0], k % 2 ? '#b8c8d0' : '#9ab0bc'); } };
    },
    fork: function (M, t) {
      var u = (t % 3.4) / 3.4, up = u < 0.45 ? smooth(u / 0.45) : (u < 0.6 ? 1 : 1 - smooth((u - 0.6) / 0.4)), full = u > 0.08 && u < 0.56;
      return { o: { lean: 0.5 - up * 0.55, nod: 0.1, twist: 0.2 - up * 0.3, ll: -0.25, rl: 0.2, hat: 'straw', hatColour: '#e8c860', kit: ['neckerchief'], aimL: [0.5, 1.2 + up * 0.9, 1.5], aimR: [-0.4, 0.6 + up * 0.5, 0.8] },
        after: function (pen, f, fr) {
          var a = fr.hand.r.p, b = fr.hand.l.p, d = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], n = Math.hypot(d[0], d[1], d[2]) || 1, tip = [b[0] + d[0] / n * 2.6, b[1] + d[1] / n * 2.6, b[2] + d[2] / n * 2.6], q = { p: tip, r: f.r, s: 1 };
          pen.rod([a[0] - d[0] / n, a[1] - d[1] / n, a[2] - d[2] / n], tip, 0.15, WOOD, null, 'box');
          bx(pen, q, [0, 0, 0], [1.0, 0.14, 0.14], '#8a929a'); for (var k = -1; k <= 1; k++) bx(pen, q, [k * 0.42, 0, 0.45], [0.12, 0.12, 0.9], '#8a929a');
          if (full) { bx(pen, q, [0, 0.45, 0.3], [1.8, 0.9, 1.4], '#d8c050', { dec: 'trolls_barley', dw: 1 }); bx(pen, q, [0.2, 0.95, 0.2], [1.1, 0.4, 0.9], '#e8d060'); }
          if (u > 0.56 && u < 0.85) for (k = 0; k < 4; k++) { var w = (u - 0.56) / 0.29; bx(pen, { p: [tip[0], tip[1], tip[2]], r: f.r, s: 1 }, [(k - 1.5) * 0.5, -w * w * 2.6, 0.6 + k % 2 * 0.3], [0.2, 0.08, 0.7], '#e8d060', { rx: w * 4 + k }); }
        } };
    },
    wave: function (M, t, me) {
      var who = me.who;
      return { face: who, o: M.merge(M.idle(t, me.sd), who ? M.wave(t + me.sd, me.sd % 2 > 1 ? 1 : -1) : {}, { hat: 'beanie', hatColour: me.wool, kit: [{ k: 'scarf', c: me.wool }] }) };
    },
    dangle: function (M, t, me) {
      var k = Math.sin(t * 2.1 + me.sd) * 0.28;
      return { o: { sit: 'chair', seat: 0, lk: 0.1 + k, rk: 0.1 - k, lean: -0.12, nod: 0.3 + Math.sin(t * 0.4 + me.sd) * 0.15, turn: Math.sin(t * 0.3 + me.sd) * 0.5, la: 0.5, ra: 0.5, lx: 0.24, rx: 0.24, hat: me.sd % 2 > 1 ? 'beanie' : 'sunhat', hatColour: me.sd % 2 > 1 ? me.wool : '#e8d49a', kit: ['backpack'] } };
    },
    hang: function (M, t, me) {
      var u = (t % 7) / 7, up = u < 0.72 ? 1 : 0.1, k = Math.sin(t * 3.1) * 0.15;
      up = approach(me.up === undefined ? 1 : me.up, up, 5, 0.016); me.up = up;
      return { o: { lean: (1 - up) * 0.5, nod: -0.4 * up + 0.3 * (1 - up), hat: 'bandana', hatColour: '#e8c84a', kit: [{ k: 'apron', c: '#f2ead8' }], aimL: [0.8, 0.6 + up * 2.6, 0.9 + k], aimR: [-0.7, 0.6 + up * 2.5, 0.9 - k] },
        after: function (pen, f) { bx(pen, f, [1.9, 0.5, 0.6], [1.7, 1.0, 1.3], '#c8a060'); bx(pen, f, [1.9, 1.1, 0.6], [1.4, 0.4, 1.0], '#f4f1e8'); bx(pen, f, [1.6, 1.35, 0.5], [0.7, 0.3, 0.6], me.wool); } };
    },
    talk: function (M, t, me) {
      return { o: M.merge(M.idle(t, me.sd), M.talk(t + me.sd * 3, me.sd, me.sd % 2 > 1 ? 1 : -1), { hat: me.sd % 2 > 1 ? 'bowler' : 'straw', hatColour: me.sd % 2 > 1 ? '#3a3a44' : '#e8c860', kit: [{ k: 'scarf', c: me.wool }] }) };
    },
    /* A scarf for somebody a great deal bigger than themselves. */
    knit: function (M, t, me) {
      var k = Math.sin(t * 7.5), j = Math.cos(t * 7.5);
      return { o: { sit: 'chair', seat: 1.5, lean: 0.06, nod: 0.38, hat: 'pillbox', hatColour: '#8a5aa8', kit: ['sunnies'], aimL: [0.42 + k * 0.08, 1.25 + j * 0.08, 1.25], aimR: [-0.42 + k * 0.08, 1.25 - j * 0.08, 1.25] },
        after: function (pen, f, fr) {
          for (var s = -1; s <= 1; s += 2) bx(pen, child(f, [s * 0.35, 3.0 + s * k * 0.07, 1.5], 0.5, 0, s * 0.7 + k * 0.06 * s), [0, 0.5, 0], [0.1, 1.9, 0.1], '#e8d8b0');
          var C = [me.wool, '#f4f1e8', '#e8a82e'], i;
          for (i = 0; i < 3; i++) bx(pen, f, [0, 2.3 - i * 0.62, 1.55 + i * 0.1], [1.7, 0.64, 0.24], C[i % 3], { dec: 'trolls_knit' });
          for (i = 0; i < 9; i++) bx(pen, f, [Math.sin(i * 0.9) * 0.9, 0.16 + (i % 2) * 0.03, 2.1 + i * 1.1], [1.7, 0.22, 1.16], C[i % 3], { ry: Math.cos(i * 0.9) * 0.4 });
          var b = child(f, [1.7, 0.45, 1.2], t * 0.9, 0, 0); bx(pen, b, [0, 0, 0], [0.9, 0.9, 0.9], me.wool, { dec: 'trolls_rope', dw: 1 });
        } };
    },
    lean: function (M, t, me) {
      return { o: M.merge(M.idle(t * 0.6, me.sd), { lean: 0.34, nod: -0.16, turn: Math.sin(t * 0.23 + me.sd) * 0.6, aimL: [0.9, 1.3, 1.2], aimR: [-0.9, 1.3, 1.2], rl: 0.25, hat: 'boater', hatColour: '#e8d49a', band: me.wool }) };
    },
    /* The bell rope: a long pull when the bells go, a hand on it between. */
    ring: function (M, t, me) {
      var age = t - me.from, pull = age < 9 ? Math.sin(age * TAU / 3) : -0.3 + Math.sin(t * 0.8) * 0.06, y = 2.2 - pull * 0.9;
      return { o: { lean: 0.1 + pull * 0.14, nod: -0.25, bob: age < 9 ? Math.max(0, -pull) * 0.3 : 0, hat: 'beret', hatColour: '#3a3a44', kit: ['tie'], aimL: [0.15, y + 0.5, 0.95], aimR: [-0.15, y, 0.95] },
        after: function (pen, f) { bx(pen, f, [0, 5.0, 1.3], [0.18, 7.6, 0.18], '#e0c088'); bx(pen, f, [0, 3.2 - pull * 0.5, 1.3], [0.42, 1.4, 0.42], me.wool); bx(pen, f, [0.3, 0.14, 1.5], [1.3, 0.26, 1.3], '#e0c088'); } };
    },
    pray: function (M, t, me) {
      return { o: { sit: 'chair', seat: 1.4, lean: 0.12 + Math.sin(t * 0.9) * 0.02, nod: 0.5, aimL: [0.12, 1.35, 1.25], aimR: [-0.12, 1.35, 1.25], kit: [{ k: 'scarf', c: me.wool }] },
        after: function (pen, f) { bx(pen, f, [1.5, 1.66, 0.2], [0.9, 0.5, 0.9], '#3a3a44'); } };
    },
    /* Somebody has come for the sermon and is not going to see the end of it. */
    doze: function (M, t, me) {
      var u = (t + me.sd * 5) % 9, d = u < 7.4 ? Math.min(1, u / 6) : 1 - smooth((u - 7.4) / 0.4);
      return { o: { sit: 'chair', seat: 1.4, lean: 0.04, nod: 0.1 + d * 0.75, tilt: d * 0.3, la: -0.5, ra: -0.5, hat: 'akubra', hatColour: '#5a4a3a' } };
    },
    /* The rope-mender, on both knees, putting a stitch in it. */
    mend: function (M, t, me) {
      var F = global.RelayFolk, u = (t * 0.5) % 1, r = smooth(u < 0.5 ? u * 2 : 2 - u * 2), o = { lean: 0.35, nod: 0.3, hat: 'hardhat', hatColour: '#ffd23a', kit: [{ k: 'vest', c: '#e8862a' }], aimL: [0.5, 0.3, 1.4], aimR: [-0.3 - r * 0.8, 0.5 + r * 1.8, 1.2] };
      if (F) F.kneel(o);
      return { o: o, after: function (pen, f, fr) { var q = { p: fr.hand.r.p, r: f.r, s: 1 }; bx(pen, q, [0, 0, 0.2], [0.14, 0.14, 1.5], '#e8f0f4', { m: 'metal' }); pen.rod(fr.hand.r.p, point(f, [0.2, 0.4, 1.9]), 0.07, '#f4f1e8', null, 'box'); bx(pen, f, [1.9, 0.4, 0.2], [1.3, 0.8, 1.0], '#4a6a8a'); } };
    },
    /* A halling: round and round each other, elbows out, and every so often
       a boot as high as the lamp. */
    dance: function (M, t, me) {
      var k = me.spec.pair || 0, a = t * 1.5 + k * Math.PI, c = (t + k * 4) % 8, j = c < 1.1 ? Math.sin(c / 1.1 * Math.PI) : 0, hop = Math.abs(Math.sin(t * 5.2));
      return { at: [Math.cos(a) * 2.7, 0, Math.sin(a) * 2.7], turn: -a - Math.PI / 2 + (j ? c * 5.7 : 0), o: { bob: j * 2.4 + hop * 0.22, lean: -j * 0.5 + 0.05, rl: -j * 2.3 + Math.sin(t * 5.2) * 0.3, ll: j * 0.5 - Math.sin(t * 5.2) * 0.3, lx: 0.9, rx: 0.9, la: -0.2, ra: -0.2, nod: -0.1, hat: k ? 'straw' : 'bowler', hatColour: k ? '#e8c860' : '#2a3a2a', band: me.wool, kit: [{ k: 'vest', c: me.wool }, 'neckerchief'] } };
    }
  };
  Rigs.register('trolls_folk', function (spec, ctx) {
    var M = global.Mannequin, act = ACTS[spec.act];
    if (!M || !act) return null;
    var me = { radius: 16, at: spec.p, spec: spec, sd: spec.seed || 0, wool: WOOL[spec.team] || '#c8402c', from: -100, yaw: spec.yaw || 0 };
    me.event = function (kind) { if (kind === 'flag_capture' || kind === 'round_start') me.from = Rigs.clock(); };
    me.update = function (dt) {
      var who = spec.act === 'wave' ? nearest(ctx, spec.p, 90) : null, to = spec.yaw || 0;
      me.who = who ? who.pos : null;
      if (who) to = Math.atan2(who.pos[0] - spec.p[0], who.pos[2] - spec.p[2]);
      var d = Rigs.wrap ? Rigs.wrap(to - me.yaw) : Math.atan2(Math.sin(to - me.yaw), Math.cos(to - me.yaw));
      me.yaw += d * Math.min(1, dt * 4);
    };
    me.draw = function (pen, t) {
      var d = pen.away(spec.p);
      if (d > 170) return;
      var a = act(M, t + me.sd * 0.37, me), f = frame(spec.p, me.yaw, 1);
      if (a.at) f = child(f, a.at, 0, a.turn || 0, 0);
      a.o.t = t;
      var fr = person(pen, f, a.o, d < 60);
      if (fr && a.after && d < 120) a.after(pen, f, fr);
    };
    return me;
  });
  /* Moths, in the sweater, where the light comes in. */
  Rigs.register('trolls_moths', function (spec) {
    var n = spec.n || 8, sd = spec.seed || 0, C = ['#e8dcc0', '#c8b890', '#f4f0e0'], me = { radius: 46, at: spec.p, blocks: true };
    me.draw = function (pen, t) {
      if (pen.away(spec.p) > 90) return;
      for (var i = 0; i < n; i++) {
        var x = spec.p[0] + wander(t * 0.19 + i * 4, i + sd) * 24, y = spec.p[1] + wander(t * 0.23 + i * 2, i + sd + 5) * 38, z = spec.p[2] + wander(t * 0.27 + i * 3, i + sd + 9) * 7;
        var f = frame([x, y, z], t * 0.9 + i * 2, 1.2), w = Math.sin(t * 17 + i * 2) * 0.8;
        for (var s = -1; s <= 1; s += 2) { var q = child(f, [0, 0, 0], 0, 0, s * w); bx(pen, q, [s * 0.5, 0, 0.1], [0.9, 0.06, 0.9], C[i % 3]); bx(pen, q, [s * 0.62, 0.02, 0.1], [0.3, 0.07, 0.3], '#8a5a3a'); }
        bx(pen, f, [0, 0, 0], [0.24, 0.26, 1.0], '#a89878'); bx(pen, f, [0, 0.1, 0.6], [0.5, 0.06, 0.3], '#a89878');
      }
    };
    return me;
  });
  /* In the baths, up to the shoulders, with the hat on. */
  Rigs.register('trolls_bather', function (spec) {
    var M = global.Mannequin, sd = spec.seed || 0, me = { radius: 8, at: spec.p };
    me.draw = function (pen, t) {
      if (!M || pen.away(spec.p) > 110) return;
      var f = frame(spec.p, spec.yaw || 0, 1), u = (t + sd * 3) % 11, toes = u < 3 ? Math.sin(u / 3 * Math.PI) : 0;
      person(pen, f, { t: t, sit: 'ground', lean: -0.3 + Math.sin(t * 0.8 + sd) * 0.03, nod: 0.1, turn: Math.sin(t * 0.3 + sd) * 0.5, lx: 1.1, rx: 1.1, la: -0.3, ra: -0.3, hat: sd ? 'beanie' : 'bandana', hatColour: sd ? '#e8a82e' : '#f4f1e8' }, true);
      for (var s = -1; s <= 1; s += 2) bx(pen, f, [s * 0.45, 1.0 + toes * 0.75 + (s > 0 ? Math.sin(t * 6) * 0.1 * toes : 0), 3.1], [0.5, 0.6, 0.3], '#e8d9b8');
      var d = frame([spec.p[0] + Math.sin(t * 0.21 + sd) * 1.6, spec.p[1] + 1.42 + Math.sin(t * 1.9) * 0.06, spec.p[2] + Math.cos(t * 0.17 + sd) * 1.2], t * 0.2, 1);
      if (sd) { bx(pen, d, [0, 0.2, 0], [0.9, 0.5, 1.2], '#ffd23a'); bx(pen, d, [0, 0.7, 0.4], [0.6, 0.6, 0.6], '#ffd23a'); bx(pen, d, [0, 0.62, 0.8], [0.34, 0.16, 0.3], '#ff8a2a'); for (s = -1; s <= 1; s += 2) bx(pen, d, [s * 0.31, 0.78, 0.5], [0.04, 0.14, 0.14], '#1a1a1a'); }
    };
    return me;
  });
  /* The goat lift: a beam, a basket, and a goat who has done this before. */
  Rigs.register('trolls_hoist', function (spec, ctx) {
    var F = global.Fauna, T = 46, top = spec.p[1], me = { radius: 64, at: [spec.p[0], (spec.low + spec.high) / 2, spec.p[2]], blocks: true };
    var sd = spec.seed || 0, A = F ? F.quad('goat', 5 + sd, { horns: true, scale: 0.94 }) : null, S = F ? F.state([spec.p[0], spec.low, spec.p[2]], 0, sd) : null;
    var high = function (t) { var u = ((t / T + sd * 0.27) % 1 + 1) % 1; return u < 0.12 ? 0 : u < 0.44 ? smooth((u - 0.12) / 0.32) : u < 0.62 ? 1 : u < 0.94 ? 1 - smooth((u - 0.62) / 0.32) : 0; };
    me.update = function (dt, t) {
      var y = lerp(spec.low, spec.high, high(t)), at = [spec.p[0], y + 0.5, spec.p[2]];
      if (A) { F.drive(A, S, at, dt, t, { graze: 0, alert: 0.4, look: [spec.p[0] * 0.5, y - 20, spec.p[2]], face: spec.p[0] < 0 ? Math.PI / 2 : -Math.PI / 2 }); }
      if (Math.abs(high(t + 0.2) - high(t)) > 1e-4) say(me, ctx, 'br_trolls_creak', at, 0.8, 7, 60);
    };
    me.draw = function (pen, t) {
      if (pen.away(me.at) > 300) return;
      var y = lerp(spec.low, spec.high, high(t)), x = spec.p[0], z = spec.p[2], sw = Math.sin(t * 0.9) * 0.02 * (top - y) * 0.1, f = frame([x + sw, y, z], 0, 1);
      bx(pen, f, [0, 0.25, 0], [4.4, 0.5, 4.4], '#8a6a48', { dec: 'trolls_plank', dw: 1 });
      for (var s = -1; s <= 1; s += 2) { bx(pen, f, [s * 2.1, 1.1, 0], [0.24, 1.3, 4.4], '#c8a060', { dec: 'trolls_rope' , dw: 1 }); bx(pen, f, [0, 1.1, s * 2.1], [4.0, 1.3, 0.24], '#c8a060', { dec: 'trolls_rope', dw: 1 }); }
      for (var k = 0; k < 4; k++) pen.rod(point(f, [(k % 2 ? 1 : -1) * 2.0, 1.7, (k < 2 ? 1 : -1) * 2.0]), [x + sw, y + 6.4, z], 0.16, '#e0c088', null, 'box');
      bx(pen, frame([x + sw * 0.5, (y + 6.4 + top) / 2, z], 0, 1), [0, 0, 0], [0.3, Math.max(0.2, top - y - 6.4), 0.3], '#e0c088');
      bx(pen, frame([x, top - 0.6, z], 0, 1), [0, 0, 0], [1.3, 1.4, 0.7], '#3c4048', { rz: -y * 0.4 });
      if (A && pen.away([x, y, z]) < 210) F.draw(pen, A, S, t, pen.away([x, y, z]) < 60 ? 2 : 1);
    };
    return me;
  });

  // ==== arrival and picture ====
  var Intro = global.AreaIntro;
  if (Intro && Intro.kit) {
    var K = Intro.kit;
    Intro.register('br_trolls', {
      tagline: 'Whoever pulls hardest keeps the fjord.',
      accent: '#ffb46a',
      cues: [[0.4, 'br_trolls_creak', 0.8], [2.2, 'br_trolls_grind', 0.6], [4.4, 'br_trolls_bell', 0.5]],
      setup: function () { return {}; },
      draw: function (ctx, t) {
        var g = ctx.createLinearGradient(0, 0, 0, K.VH);
        g.addColorStop(0, '#1c2c5a'); g.addColorStop(0.7, '#d88a7a'); g.addColorStop(1, '#ffcf9a');
        ctx.fillStyle = g; ctx.fillRect(0, 0, K.VW, K.VH);
        ctx.fillStyle = '#b8332c'; ctx.fillRect(0, 420, 360, 480);
        ctx.fillStyle = '#2c62ac'; ctx.fillRect(K.VW - 360, 420, 360, 480);
        ctx.fillStyle = '#a4aab4'; ctx.fillRect(60, 180, 260, 250); ctx.fillRect(K.VW - 320, 180, 260, 250);
        ctx.fillStyle = '#d8b474'; ctx.fillRect(300, 540 + Math.sin(t * 9) * 3, K.VW - 600, 34);
      },
      title: function (ctx, t, d, run) {
        ctx.save();
        ctx.globalAlpha = K.clamp(t - 0.6, 0, 1);
        ctx.fillStyle = '#fff4d8'; ctx.textAlign = 'center'; ctx.font = '900 96px Georgia, serif';
        ctx.fillText((run && run.info && run.info.name) || "The Trolls' Quarrel", K.VW / 2, 420);
        ctx.restore();
      }
    });
  }
  if (global.Thumbs && global.Thumbs.registerWorld) {
    global.Thumbs.registerWorld('br_trolls', {
      camera: [[0, 24, 66], [0, 9, 0], 46],
      sky: { top: '#4f80dc', horizon: '#ffc6a2', sun: [0.2, 0.5, 0.86], clouds: 0.4, tint: '#ffe4c8' },
      build: function (parts, k) {
        k.box([0, -1, 0], [170, 2, 60], '#2f8fb8');
        k.box([0, 1, 0], [18, 2, 18], '#50ba50', { st: 1 });
        k.box([0, 6, 0], [9, 8, 9], '#dc9a34'); k.box([0, 11, 0], [11, 2, 12], '#a8281e'); k.box([0, 13, 0], [7, 2, 12], '#a8281e');
        [-1, 1].forEach(function (s) {
          var wool = s < 0 ? '#b8332c' : '#2c62ac';
          k.box([s * 34, 8, 0], [14, 18, 26], wool, { st: 1 }); k.box([s * 35, 23, 0], [12, 12, 13], '#a4aab4');
          k.box([s * 28, 21, 0], [6, 4, 4], '#b8a0a0'); k.box([s * 35, 31, 0], [13, 5, 14], wool);
          k.box([s * 24, 10, 7], [14, 4, 5], wool); k.box([s * 24, 10, -7], [14, 4, 5], wool);
          k.box([s * 29, 24.5, 3.4], [0.6, 2.6, 2.6], '#f4ead0'); k.box([s * 29, 24.5, -3.4], [0.6, 2.6, 2.6], '#f4ead0');
        });
        k.box([0, 9, 0], [44, 2, 2.4], '#d8b474');
      }
    });
  }
})(window);
